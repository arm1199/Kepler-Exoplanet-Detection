"""Reproducible NASA Kepler KOI project: analysis and leakage-aware modeling.

The pipeline NEVER presents generated demo observations as actual NASA observations.
"""
from __future__ import annotations

import hashlib
import json
import warnings
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode

import joblib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests
import seaborn as sns
from sklearn.base import clone
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, balanced_accuracy_score, classification_report,
                             confusion_matrix, f1_score, precision_score, recall_score)
from sklearn.model_selection import StratifiedGroupKFold, cross_validate
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

SEED = 42
LABELS = ['CONFIRMED', 'CANDIDATE', 'FALSE POSITIVE']
TABLE = 'q1_q17_dr25_koi'
SOURCE = 'NASA Exoplanet Archive, Kepler Q1-Q17 DR25 KOI table'
# Physical/photometric predictors only; no disposition flags, vetting scores or object identifiers.
FEATURES = ['koi_period', 'koi_duration', 'koi_depth', 'koi_impact',
            'koi_model_snr', 'koi_steff', 'koi_srad', 'koi_kepmag']
DERIVED_FIT = ['koi_prad']  # analysis only, exclude primary model: derived from transit/starlight fit
LEAKAGE = ['koi_pdisposition', 'koi_fpflag_nt', 'koi_fpflag_ss', 'koi_fpflag_co',
           'koi_fpflag_ec', 'koi_score', 'koi_disposition', 'kepid', 'kepoi_name']
QUERY_COLUMNS = ['kepid', 'kepoi_name', 'koi_disposition', 'koi_pdisposition',
                 *FEATURES, *DERIVED_FIT, 'koi_fpflag_nt', 'koi_fpflag_ss',
                 'koi_fpflag_co', 'koi_fpflag_ec']
REQUIRED = ['kepid', 'kepoi_name', 'koi_disposition', *FEATURES]
UNITS = {
    'koi_period':'days', 'koi_duration':'hours', 'koi_depth':'ppm',
    'koi_impact':'stellar radii', 'koi_model_snr':'dimensionless',
    'koi_steff':'K', 'koi_srad':'solar radii', 'koi_kepmag':'magnitude',
    'koi_prad':'Earth radii'
}
DESCRIPTION = {
    'koi_period':'Time between orbital transits',
    'koi_duration':'Length of a transit',
    'koi_depth':'Fractional brightness loss in parts per million',
    'koi_impact':'Projected distance between transit track and star center, in stellar radii',
    'koi_model_snr':'Transit model signal-to-noise ratio',
    'koi_steff':'Effective temperature of host star',
    'koi_srad':'Radius of host star',
    'koi_kepmag':'Apparent brightness in Kepler band (lower = brighter)',
    'koi_prad':'Radius inferred from transit model; not an independent direct observation'
}


def nasa_url():
    query = 'SELECT ' + ','.join(QUERY_COLUMNS) + ' FROM ' + TABLE
    return 'https://exoplanetarchive.ipac.caltech.edu/TAP/sync?' + urlencode({'query':query, 'format':'csv'})


def download_nasa(path: Path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    response = requests.get(nasa_url(), timeout=180, headers={'User-Agent':'Kepler-University-EDA/1.0'})
    response.raise_for_status()
    if '<html' in response.text[:500].lower() or '<?xml' in response.text[:500].lower():
        raise ValueError('NASA returned HTML/XML instead of CSV; please retry later.')
    from io import StringIO
    df = pd.read_csv(StringIO(response.text), comment='#', low_memory=False)
    validate_schema(df)
    df.to_csv(path, index=False)
    return df


def validate_schema(df):
    missing = sorted(set(REQUIRED)-set(df.columns))
    if missing:
        raise ValueError(f'Missing NASA schema columns: {missing}')
    if df.empty:
        raise ValueError('Dataset is empty')
    if not set(df['koi_disposition'].dropna().unique()).intersection(LABELS):
        raise ValueError('No recognized NASA KOI labels')


def clean_data(raw):
    validate_schema(raw)
    df = raw.copy()
    before = len(df)
    duplicate_exact = int(df.duplicated().sum())
    df = df.drop_duplicates().copy()
    missing_name = int(df['kepoi_name'].isna().sum())
    df = df.dropna(subset=['kepoi_name']).copy()
    if df['kepoi_name'].duplicated().any():
        raise ValueError('Conflicting duplicate KOI IDs: resolve before analysis')
    bad_label = int((~df['koi_disposition'].isin(LABELS)).sum())
    df = df[df['koi_disposition'].isin(LABELS)].copy()
    for feature in [*FEATURES,*DERIVED_FIT]:
        if feature not in df:
            df[feature] = np.nan
        df[feature] = pd.to_numeric(df[feature], errors='coerce').replace([np.inf,-np.inf], np.nan)
    positive = ['koi_period','koi_duration','koi_depth','koi_model_snr','koi_steff','koi_srad','koi_prad']
    for feature in positive:
        df.loc[df[feature].le(0), feature] = np.nan
    df.loc[df['koi_impact'].lt(0), 'koi_impact'] = np.nan
    # Negative magnitude is valid (brighter sources). Nonnegative impact can exceed 1 in grazing fits.
    # Keep extreme but physically possible values; robust tests are applied during EDA.
    df['log10_period'] = np.log10(df['koi_period'].where(df['koi_period'].gt(0)))
    df['log10_depth'] = np.log10(df['koi_depth'].where(df['koi_depth'].gt(0)))
    df['depth_percent'] = df['koi_depth']/10000
    if len(df) < 60:
        raise ValueError('Too few usable records for training/evaluation; need >=60')
    if df['koi_disposition'].nunique() < 3:
        raise ValueError('All three catalog labels must be present for this three-class project')
    log = {'raw_rows': before,'exact_duplicates_removed':duplicate_exact,
           'missing_id_removed':missing_name,'unrecognized_labels_removed':bad_label,
           'clean_rows':len(df),'unique_host_stars':df['kepid'].nunique(dropna=True)}
    return df.reset_index(drop=True), log


def group_ids(clean):
    """Missing host IDs each get independent KOI group; known hosts stay together."""
    ids = pd.to_numeric(clean['kepid'], errors='coerce')
    return np.array([f'host:{int(h)}' if pd.notna(h) else f'unknown:{n}'
                     for h,n in zip(ids, clean['kepoi_name'])])


def figures(clean, dest):
    dest = Path(dest); dest.mkdir(parents=True,exist_ok=True)
    sns.set_theme(style='whitegrid', palette='deep')
    plt.rcParams.update({'axes.titlesize':14,'figure.dpi':120})
    fig, ax = plt.subplots(figsize=(9,5))
    count = clean['koi_disposition'].value_counts().reindex(LABELS,fill_value=0)
    ax.bar(LABELS,count.values,color=['#50b2bd','#caa86e','#e07878'])
    ax.set(title='Catalog class distribution',ylabel='Number of Kepler Objects of Interest')
    for idx,n in enumerate(count.values): ax.text(idx,n+max(1,count.max()*.012),str(n),ha='center')
    ax.set_ylim(0,max(count.values)*1.16)
    fig.tight_layout(); fig.savefig(dest/'01_classes.png',dpi=160);plt.close(fig)

    fig, axs = plt.subplots(1,2,figsize=(12,4.6))
    missing = clean[[*FEATURES,*DERIVED_FIT]].isna().mean().mul(100).sort_values()
    axs[0].barh(missing.index, missing.values, color='#50b2bd')
    axs[0].set(xlabel='Missing values (%)',title='Missingness by measurement')
    a=clean.dropna(subset=['koi_period'])
    for k,color in zip(LABELS,['#50b2bd','#caa86e','#e07878']):
        values = a.loc[a.koi_disposition.eq(k),'koi_period']
        if len(values):axs[1].hist(np.log10(values),bins=36,alpha=.5,label=k,color=color,density=True)
    axs[1].set(xlabel='log10(orbital period in days)',ylabel='Density',title='Orbital-period distribution')
    axs[1].legend(fontsize=8)
    fig.tight_layout();fig.savefig(dest/'02_quality_period.png',dpi=160);plt.close(fig)

    fig,axs=plt.subplots(1,2,figsize=(12,4.8))
    sub=clean.loc[clean.koi_depth.gt(0)&clean.koi_prad.gt(0),['koi_depth','koi_prad','koi_disposition']]
    if len(sub):
        for cls,c in zip(LABELS,['#50b2bd','#caa86e','#e07878']):
            s=sub[sub.koi_disposition.eq(cls)]
            axs[0].scatter(s.koi_prad,s.koi_depth,s=8,alpha=.26,label=cls,color=c)
        axs[0].set(xscale='log',yscale='log',xlabel='Fitted planet radius (Earth radii)',ylabel='Transit depth (ppm)',title='Radius versus depth')
        axs[0].legend(fontsize=8)
    corr=clean[[*FEATURES,'koi_prad']].corr(method='spearman',min_periods=20)
    sns.heatmap(corr,ax=axs[1],cmap='RdBu_r',vmin=-1,vmax=1,center=0,annot=True,fmt='.1f',annot_kws={'size':7})
    axs[1].set_title('Spearman rank correlations')
    fig.tight_layout();fig.savefig(dest/'03_radius_correlations.png',dpi=160);plt.close(fig)
    # Group-based distributions: a second univariate look at measured signal strength.
    fig,axs=plt.subplots(1,2,figsize=(12,4.7))
    for ax,column,label in [(axs[0],'koi_prad','Fitted radius (Earth radii)'),
                            (axs[1],'koi_model_snr','Model signal-to-noise ratio')]:
        subsets=[np.log10(clean.loc[clean['koi_disposition'].eq(cls) & clean[column].gt(0),column].dropna())
                 for cls in LABELS]
        subsets=[x if len(x) else np.array([np.nan]) for x in subsets]
        ax.boxplot(subsets,tick_labels=LABELS,showfliers=False,patch_artist=True,
                   boxprops={'facecolor':'#8DBFCA'},medianprops={'color':'#17293B'})
        ax.tick_params(axis='x',labelrotation=12)
        ax.set(ylabel='log10('+label+')',title=label+' by class')
    fig.tight_layout();fig.savefig(dest/'eda_04_group_boxplots.png',dpi=160);plt.close(fig)
    miss_group=clean.groupby('koi_disposition')[[*FEATURES,*DERIVED_FIT]].apply(lambda v:v.isna().mean().mul(100))
    fig,ax=plt.subplots(figsize=(10,3.7))
    sns.heatmap(miss_group.reindex(LABELS),annot=True,fmt='.1f',cmap='YlGnBu',ax=ax,
                cbar_kws={'label':'Percent missing'})
    ax.set(title='Missingness by class (%)',xlabel='Measurement',ylabel='Archive disposition')
    ax.tick_params(axis='x',labelrotation=35)
    fig.tight_layout();fig.savefig(dest/'eda_05_missingness_by_class.png',dpi=160);plt.close(fig)
    miss_group.to_csv(dest/'missingness_by_class.csv')
    return count,missing,corr


def models():
    return {
        'Majority baseline': Pipeline([('imputer',SimpleImputer(strategy='median')),('model',DummyClassifier(strategy='most_frequent'))]),
        'Logistic regression': Pipeline([('imputer',SimpleImputer(strategy='median')),('scale',StandardScaler()),('model',LogisticRegression(max_iter=1200,class_weight='balanced',random_state=SEED))]),
        'Decision tree': Pipeline([('imputer',SimpleImputer(strategy='median')),('model',DecisionTreeClassifier(max_depth=7,min_samples_leaf=8,class_weight='balanced',random_state=SEED))]),
        'Random forest': Pipeline([('imputer',SimpleImputer(strategy='median')),('model',RandomForestClassifier(n_estimators=160,max_depth=16,min_samples_leaf=3,class_weight='balanced_subsample',random_state=SEED,n_jobs=-1))]),
        'RBF support vector machine': Pipeline([('imputer',SimpleImputer(strategy='median')),('scale',StandardScaler()),('model',SVC(C=2.0,kernel='rbf',class_weight='balanced',random_state=SEED))]),
    }


def train_and_evaluate(clean, dest, fast=False):
    dest=Path(dest);dest.mkdir(parents=True,exist_ok=True)
    X=clean[FEATURES].copy()
    y=clean['koi_disposition'].copy()
    groups=group_ids(clean)
    assert not any(x in FEATURES for x in LEAKAGE)
    splitter=StratifiedGroupKFold(n_splits=5,shuffle=True,random_state=SEED)
    train_idx,test_idx=next(splitter.split(X,y,groups))
    tr_groups,te_groups=set(groups[train_idx]),set(groups[test_idx])
    assert not tr_groups.intersection(te_groups), 'Host-star train/test leakage'
    Xtrain,Xtest=X.iloc[train_idx],X.iloc[test_idx]
    ytrain,ytest=y.iloc[train_idx],y.iloc[test_idx]
    inner_groups=groups[train_idx]
    if ytrain.value_counts().min()<3:
        raise ValueError('Class too small for threefold stratified cross-validation')
    cv=StratifiedGroupKFold(n_splits=3,shuffle=True,random_state=SEED+1)
    rows=[]
    fit_models=models()
    if fast:
        fit_models.pop('RBF support vector machine')
        fit_models['Random forest'].named_steps['model'].set_params(n_estimators=30)
    for name, pipe in fit_models.items():
        with warnings.catch_warnings():
            warnings.simplefilter('ignore',category=UserWarning)
            scores=cross_validate(pipe,Xtrain,ytrain,groups=inner_groups,cv=cv,
                                  scoring={'macro_f1':'f1_macro','balanced_acc':'balanced_accuracy'},
                                  n_jobs=1,error_score='raise')
        rows.append({'model':name,'cv_macro_f1_mean':float(scores['test_macro_f1'].mean()),
                     'cv_macro_f1_std':float(scores['test_macro_f1'].std()),
                     'cv_balanced_acc_mean':float(scores['test_balanced_acc'].mean())})
    results=pd.DataFrame(rows).sort_values('cv_macro_f1_mean',ascending=False)
    results.to_csv(dest/'cv_model_selection.csv',index=False)
    best_name=results.iloc[0]['model']
    all_test=[];trained={}
    for name, pipe in fit_models.items():
        m=clone(pipe).fit(Xtrain,ytrain)
        trained[name]=m
        prediction=m.predict(Xtest)
        slug = name.lower().replace(' ', '_')
        joblib.dump(m, dest / f'{slug}.joblib', compress=3)
        matrix = confusion_matrix(ytest, prediction, labels=LABELS)
        pd.DataFrame(matrix, index=LABELS, columns=LABELS).to_csv(dest / f'confusion_{slug}.csv')
        all_test.append({'model':name, 'selected_by_train_cv': bool(name==best_name),
                         'macro_precision':precision_score(ytest,prediction,average='macro',zero_division=0),
                         'macro_recall':recall_score(ytest,prediction,average='macro',zero_division=0),
                         'test_accuracy':accuracy_score(ytest,prediction),
                         'test_balanced_accuracy':balanced_accuracy_score(ytest,prediction),
                         'test_macro_f1':f1_score(ytest,prediction,average='macro',labels=LABELS,zero_division=0),
                         'test_weighted_f1':f1_score(ytest,prediction,average='weighted',zero_division=0)})
    test_df=pd.DataFrame(all_test).sort_values('test_macro_f1',ascending=False)
    test_df.to_csv(dest/'holdout_metrics.csv',index=False)
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    for axis, name in zip(axes.flat, (key for key in trained if key != 'Majority baseline')):
        slug = name.lower().replace(' ', '_')
        matrix = pd.read_csv(dest / f'confusion_{slug}.csv', index_col=0)
        sns.heatmap(matrix, annot=True, fmt='d', cmap='Blues', ax=axis, cbar=False)
        axis.set(title=name, xlabel='Predicted', ylabel='Actual')
    fig.tight_layout()
    fig.savefig(dest / 'all_confusions.png', dpi=130)
    plt.close(fig)
    winner=trained[best_name]
    y_pred=winner.predict(Xtest)
    pd.DataFrame(classification_report(ytest,y_pred,labels=LABELS,output_dict=True,zero_division=0)).T.to_csv(dest/'classification_report.csv')
    conf=confusion_matrix(ytest,y_pred,labels=LABELS)
    pd.DataFrame(conf,index=LABELS,columns=LABELS).to_csv(dest/'confusion_matrix.csv')
    fig,ax=plt.subplots(figsize=(7.8,5.7))
    sns.heatmap(conf,annot=True,fmt='d',cmap='Blues',xticklabels=LABELS,yticklabels=LABELS,ax=ax)
    ax.set(title=f'Untouched test set · {best_name}',xlabel='Predicted class',ylabel='True catalog class')
    fig.tight_layout();fig.savefig(dest/'04_confusion_matrix.png',dpi=160);plt.close(fig)
    sorted_cv=results.sort_values('cv_macro_f1_mean')
    fig,ax=plt.subplots(figsize=(9,4.6))
    ax.barh(sorted_cv['model'],sorted_cv['cv_macro_f1_mean'],xerr=sorted_cv['cv_macro_f1_std'],color='#50b2bd')
    ax.set(xlim=(0,1),xlabel='Mean macro F1 over grouped training folds',title='Model selection uses training folds only')
    fig.tight_layout();fig.savefig(dest/'05_cv_comparison.png',dpi=160);plt.close(fig)
    # Interpretation only, never used to reselect a model.
    perm=permutation_importance(winner,Xtest,ytest,scoring='f1_macro',n_repeats=5,
                                random_state=SEED,n_jobs=1)
    imp=pd.DataFrame({'feature':FEATURES,'mean_macro_f1_decrease':perm.importances_mean,
                      'std':perm.importances_std}).sort_values('mean_macro_f1_decrease',ascending=False)
    imp.to_csv(dest/'feature_importance.csv',index=False)
    fig,ax=plt.subplots(figsize=(9,4.4))
    p=imp.sort_values('mean_macro_f1_decrease')
    ax.barh(p.feature,p.mean_macro_f1_decrease,xerr=p['std'],color='#caa86e')
    ax.set(title=f'Permutation importance of selected model ({best_name})',xlabel='Decrease in macro F1 when feature shuffled')
    fig.tight_layout();fig.savefig(dest/'06_feature_importance.png',dpi=160);plt.close(fig)
    predictions=pd.DataFrame({'kepoi_name':clean.iloc[test_idx]['kepoi_name'].values,
                              'true_disposition':ytest.values,'predicted_disposition':y_pred})
    predictions.to_csv(dest/'holdout_predictions.csv',index=False)
    predictions.loc[predictions['true_disposition'] != predictions['predicted_disposition']].head(30).to_csv(dest/'example_errors.csv',index=False)
    joblib.dump(winner,dest/'best_model.joblib')
    info={'selected_model':best_name,'selection_basis':'Highest training-only grouped 3-fold mean macro F1',
          'split_method':'5-fold StratifiedGroupKFold first fold; grouped 3-fold CV on remaining training hosts',
          'train_rows':len(train_idx),'test_rows':len(test_idx),
          'train_hosts':len(tr_groups),'test_hosts':len(te_groups),
          'test_label_counts':ytest.value_counts().to_dict(),
          'selected_test_macro_f1':float(f1_score(ytest,y_pred,labels=LABELS,average='macro',zero_division=0)),
          'selected_test_accuracy':float(accuracy_score(ytest,y_pred)),
          'features':FEATURES}
    (dest/'model_summary.json').write_text(json.dumps(info,indent=2))
    return info,results,test_df,imp


def run(dataset=None, dest='outputs', demo=False, fast=False):
    dest=Path(dest);dest.mkdir(parents=True,exist_ok=True)
    if demo:
        from .demo import make_synthetic
        raw=make_synthetic(480)
        origin='SYNTHETIC_DEMO_NOT_NASA'
        src_path=None
    else:
        src_path=Path(dataset) if dataset else Path('data/kepler_dr25_raw.csv')
        if not src_path.exists():
            if dataset:
                raise FileNotFoundError(f'Data file not found: {src_path}')
            print('Downloading Kepler Q1-Q17 DR25 from NASA TAP...')
            try:download_nasa(src_path)
            except Exception as exc:
                raise RuntimeError('Cannot get NASA data from here. Run with internet access or provide official CSV via --data-file. Synthetic demo is --demo and is NOT real results.') from exc
        raw=pd.read_csv(src_path,comment='#',low_memory=False)
        origin=SOURCE
    clean,log=clean_data(raw)
    clean.to_csv(dest/'cleaned_eda.csv',index=False)
    clean[['kepid','kepoi_name','koi_disposition',*FEATURES]].to_csv(dest/'modeling_input.csv',index=False)
    counts,missing,corr=figures(clean,dest)
    pd.DataFrame({'count':counts,'percent':100*counts/len(clean)}).to_csv(dest/'class_distribution.csv')
    pd.DataFrame({'missing_pct':missing}).to_csv(dest/'missingness.csv')
    corr.to_csv(dest/'spearman_correlation.csv')
    clean.groupby('koi_disposition')[[*FEATURES,*DERIVED_FIT]].median().to_csv(dest/'median_by_class.csv')
    model_info,cv_df,test_df,imp=train_and_evaluate(clean,dest,fast=fast)
    provenance={'data_mode':'SYNTHETIC_DEMO_NOT_NASA' if demo else 'REAL_NASA_CSV',
                'source':origin,'original_table':TABLE,'created_utc':datetime.now(timezone.utc).isoformat(),
                'row_count_raw':int(len(raw)), 'row_count_clean':int(len(clean)),
                'raw_file_sha256': hashlib.sha256(src_path.read_bytes()).hexdigest() if src_path else None,
                'project_download_query':nasa_url() if not demo else None,
                'features':FEATURES,'cleaning':log}
    (dest/'provenance.json').write_text(json.dumps(provenance,indent=2))
    (dest/'complete_results.json').write_text(json.dumps({'provenance':provenance,'model':model_info},indent=2))
    print(('SYNTHETIC DEMO ONLY' if demo else 'NASA DATA')+' | best model:',model_info['selected_model'])
    print('Train:',model_info['train_rows'],'Test:',model_info['test_rows'],'Holdout macro F1:',round(model_info['selected_test_macro_f1'],3))
    print('Results saved at',dest)
    return {'provenance':provenance,'model':model_info,'cv':cv_df,'test':test_df,'importance':imp}
