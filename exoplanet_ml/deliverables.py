"""Build fully populated Word and PowerPoint deliverables from pipeline outputs.

Synthetic-run artifacts are conspicuously watermarked to prevent accidental academic submission.
"""
from __future__ import annotations
import json
from pathlib import Path
import pandas as pd
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from pptx import Presentation
from pptx.util import Inches as PI,Pt as PP
from pptx.dml.color import RGBColor as PRGB
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

DARK='101E32'; TEAL='168E9E'; GOLD='DBB46A'; MUTED='5B6B7D'

def load(dest):
    d=Path(dest)
    return d,json.loads((d/'complete_results.json').read_text()),pd.read_csv(d/'cv_model_selection.csv'),pd.read_csv(d/'holdout_metrics.csv'),pd.read_csv(d/'feature_importance.csv')

def safe(v,digits=3):
    try:return f'{float(v):.{digits}f}'
    except:return str(v)

def add_table_doc(doc,headers,rows):
    table=doc.add_table(rows=1,cols=len(headers))
    table.style='Light Shading Accent 1'
    for cell,v in zip(table.rows[0].cells,headers): cell.text=str(v)
    for row in rows:
        for cell,v in zip(table.add_row().cells,row): cell.text=str(v)
    return table

def add_img(doc,p,caption,width=6.15):
    if p.exists():
        doc.add_picture(str(p),width=Inches(width))
        a=doc.add_paragraph(caption)
        a.style='Caption'

def build_report(dest):
    d,all_data,cv,test,imp=load(dest)
    prov=all_data['provenance'];model=all_data['model']
    demo=prov['data_mode'].startswith('SYNTHETIC')
    doc=Document()
    section=doc.sections[0]
    section.top_margin=Inches(.82);section.bottom_margin=Inches(.78)
    section.left_margin=Inches(.94);section.right_margin=Inches(.88)
    styles=doc.styles
    styles['Normal'].font.name='Aptos';styles['Normal'].font.size=Pt(10.5)
    styles['Normal'].paragraph_format.space_after=Pt(7)
    for name,size in [('Title',27),('Heading 1',16),('Heading 2',12)]:
        styles[name].font.name='Aptos Display';styles[name].font.size=Pt(size)
        styles[name].font.color.rgb=RGBColor(20,67,88)
    header=section.header.paragraphs[0]
    header.text='KEPLER  /  EXOPLANET CLASSIFICATION'
    header.style='Caption'
    footer=section.footer.paragraphs[0]
    footer.text='University machine learning project  •  NASA Kepler Q1–Q17 DR25'
    footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
    doc.add_heading('BEYOND OUR SOLAR SYSTEM',0)
    p=doc.add_paragraph('Exoplanet candidate classification from NASA Kepler transit measurements')
    p.style='Subtitle'
    p=doc.add_paragraph('TECHNICAL REPORT   |   Data Analysis + Machine Learning')
    p.runs[0].bold=True
    doc.add_paragraph('Course: Algorithms and Programming Languages  •  Academic year 2026–2027')
    doc.add_paragraph('Prepared for university project presentation. Student name: ____________________')
    doc.add_paragraph('Generated from reproducible pipeline outputs.')
    if demo:
        t=doc.add_paragraph('DEMONSTRATION ONLY — SYNTHETIC DATA, NOT NASA RESULTS. DO NOT SUBMIT AS FINAL SCIENTIFIC FINDINGS.')
        t.runs[0].bold=True;t.runs[0].font.color.rgb=RGBColor(170,35,35)
    else:
        t=doc.add_paragraph('OBSERVATIONS: Official NASA DR25 CSV supplied or downloaded. Confirm data provenance before final submission.')
        t.runs[0].bold=True
    doc.add_paragraph('')
    doc.add_heading('Executive summary',1)
    doc.add_paragraph('This study investigates whether physical and photometric measurements of Kepler Objects of Interest (KOIs) can be used to predict the NASA archive disposition: CONFIRMED, CANDIDATE, or FALSE POSITIVE. Part I audits and explores data; Part II evaluates five classification approaches while separating objects associated with the same host star across training and test partitions.')
    doc.add_paragraph(f"Records: {prov['row_count_raw']:,} raw / {prov['row_count_clean']:,} cleaned. Model selected by grouped training cross-validation: {model['selected_model']}. Held-out macro F1: {safe(model['selected_test_macro_f1'])}; accuracy: {safe(model['selected_test_accuracy'])}." + (' These numbers refer ONLY to artificial test data.' if demo else ' These numbers derive from the supplied NASA dataset; see provenance and limitations.'))
    doc.add_heading('1  Problem and motivation',1)
    doc.add_paragraph('Kepler searches for periodic, transit-like reductions in stellar brightness. Planetary transits, eclipsing binaries, and observational artifacts can generate visually similar signatures. The goal is to learn associations between tabulated transit and stellar measurements and archival classifications—not to discover a new planet or independently prove a candidate is planetary.')
    doc.add_heading('2  Questions and objectives',1)
    for s in ['What is the quality, structure and class balance of the KOI catalog?',
              'Which transit/stellar measurements vary across disposition groups?',
              'How well can a simple majority baseline and four supervised classifiers predict the three catalog dispositions?',
              'Which model performs best on training-only grouped cross-validation and how does it generalize to previously unseen host stars?']:
        doc.add_paragraph(s,style='List Bullet')
    doc.add_heading('3  Dataset, definitions and provenance',1)
    doc.add_paragraph('Official source: NASA Exoplanet Archive, q1_q17_dr25_koi, Q1–Q17 Data Release 25. Each observation is a Kepler Object of Interest (transit-like signal); the target variable is koi_disposition. A host star (kepid) may have more than one KOI. The Kepler catalog is not a random sample of all existing planets: detection and follow-up selection effects apply.')
    doc.add_paragraph(f"Source label: {prov['source']}. Run timestamp UTC: {prov['created_utc']}. Raw CSV SHA-256: {prov['raw_file_sha256'] or 'not applicable for synthetic demonstration'}. Query is available in provenance.json; source snapshot should be preserved for reproducibility.")
    add_table_doc(doc,['Variable','Unit','Meaning / intended use'],[
        ('koi_period','days','Estimated orbital period'),('koi_duration','hours','Transit duration'),
        ('koi_depth','ppm','Brightness decrease'),('koi_impact','stellar radii','Transit geometry'),
        ('koi_model_snr','—','Signal-to-noise ratio'),('koi_steff','K','Host effective temperature'),
        ('koi_srad','solar radii','Host radius'),('koi_kepmag','magnitude','Kepler-band magnitude'),
        ('koi_prad','Earth radii','Fitted radius used for EDA only')])
    doc.add_heading('4  Data understanding and preprocessing',1)
    cl=prov['cleaning']
    doc.add_paragraph(f"Original rows {cl['raw_rows']:,}; exact duplicate rows removed {cl['exact_duplicates_removed']:,}; missing object IDs removed {cl['missing_id_removed']:,}; invalid/unknown target classes excluded {cl['unrecognized_labels_removed']:,}; cleaned rows {cl['clean_rows']:,}. Nonphysical zero or negative measurements are converted to missing for variables requiring strictly positive values. Unusual positive values are retained for inspection rather than automatically deleted.")
    doc.add_paragraph('Missing-data imputation occurs inside each sklearn Pipeline. During cross-validation, imputers and scalers are fitted separately on the training fold only; the held-out host-star partition is never used to fit preprocessing parameters. The outcome, disposition pipeline flags, vetting scores and KOI/host identifiers are explicitly excluded from the predictors. The fitted planet radius is restricted to EDA because it is a dependent derived measurement.')
    doc.add_heading('5  Exploratory data analysis',1)
    doc.add_paragraph('EDA covers univariate class balance, missingness, logarithmic orbital-period distributions, transit-depth/radius relationships, and rank-based multivariate associations. Logarithmic axes help visualize physical ranges spanning several orders of magnitude. Correlation is descriptive, not causal.')
    add_img(doc,d/'01_classes.png','Figure 1. Distribution of three Kepler dispositions.',width=5.9)
    add_img(doc,d/'02_quality_period.png','Figure 2. Missingness and orbital-period distribution.',width=6.25)
    add_img(doc,d/'03_radius_correlations.png','Figure 3. Fitted radius/depth relationship and Spearman correlations.',width=6.25)
    add_img(doc,d/'eda_04_group_boxplots.png','Figure 4. Distribution of log-fitted radius and transit SNR by archival class; extreme plotted points hidden but retained in data.',width=6.2)
    add_img(doc,d/'eda_05_missingness_by_class.png','Figure 5. Percentage of missing measurements by catalog class.',width=6.15)
    count=pd.read_csv(d/'class_distribution.csv',index_col=0)
    add_table_doc(doc,['Disposition','Count','Share'],[(i,int(r['count']),f"{r['percent']:.1f}%") for i,r in count.iterrows()])
    doc.add_heading('6  Supervised learning design',1)
    doc.add_paragraph('Target: three-class koi_disposition. Predictors: orbital period, duration, depth, impact parameter, transit SNR, stellar temperature, stellar radius, and Kepler magnitude. This is archival-label reproduction from fitted/catalog values, not direct light-curve classification. The three categories are not equivalent to three equally verified physical states: CANDIDATE remains uncertain.')
    doc.add_paragraph('The holdout set is the first split of a 5-fold StratifiedGroupKFold (seed 42); the groups are host-star identifiers, ensuring no host appears in both partitions. The remaining training objects are assessed with grouped 3-fold cross-validation (seed 43). Imputation and scaling occur inside fold-fitted pipelines.')
    doc.add_paragraph('Compared approaches: majority-class DummyClassifier, class-weighted multinomial logistic regression, pruned decision tree, random forest and RBF support vector classifier. Highest mean grouped-training macro F1 selects the final model; the untouched holdout provides the generalization estimate. Standard deviations across three folds indicate instability, not confidence intervals.')
    doc.add_heading('7  Training-only selection and test results',1)
    add_table_doc(doc,['Model','CV macro F1 mean','CV std'],[(r['model'],safe(r['cv_macro_f1_mean']),safe(r['cv_macro_f1_std'])) for _,r in cv.iterrows()])
    add_img(doc,d/'05_cv_comparison.png','Figure 6. Model selection using training-host cross-validation.',width=6.25)
    add_table_doc(doc,['Model','Accuracy','Balanced accuracy','Macro F1'],[(r['model'],safe(r['test_accuracy']),safe(r['test_balanced_accuracy']),safe(r['test_macro_f1'])) for _,r in test.iterrows()])
    doc.add_paragraph(f"Preselected model: {model['selected_model']}. The holdout contains {model['test_rows']:,} KOIs from {model['test_hosts']:,} unique host groups. The training set contains {model['train_rows']:,} KOIs from {model['train_hosts']:,} host groups.")
    doc.add_paragraph('Macro F1 weighs each disposition equally even if the catalog is imbalanced; accuracy is also reported, but can conceal minority-class errors. Balanced accuracy and class-specific precision/recall are available in the saved CSV files. The test data were not used to select model hyperparameters or choose the winning algorithm.')
    add_img(doc,d/'04_confusion_matrix.png','Figure 7. Held-out confusion matrix for the CV-selected model.',width=5.9)
    doc.add_heading('8  Interpretation',1)
    doc.add_paragraph('Permutation importance measures the decrease in holdout macro F1 when one feature is shuffled. It helps investigate model sensitivity and should not be interpreted as causal influence. Features that correlate can share predictive information and produce reduced individual permutation importance.')
    add_img(doc,d/'06_feature_importance.png','Figure 8. Permutation importance for the preselected model.',width=6.15)
    add_table_doc(doc,['Feature','Mean drop in macro F1'],[(r['feature'],safe(r['mean_macro_f1_decrease'])) for _,r in imp.head(6).iterrows()])
    doc.add_heading('9  Limitations and threats to validity',1)
    for s in [
        'Archive dispositions are not perfect ground truth; CANDIDATE does not mean confirmed planet.',
        'Catalog values are fitted summary measurements, not original time-series light curves; this analysis cannot claim to identify previously unknown exoplanets.',
        'Kepler detection efficiency, brightness, orbital inclination and vetting introduce selection effects; performance may not generalize to other missions.',
        'The test set is group-separated by stellar host, but the model still learns from data curated by the same archive.',
        'Derived parameters can be highly correlated; the primary model deliberately excludes fitted planetary radius.',
        'A single fixed holdout provides one point estimate, not a full uncertainty distribution; grouped resampling on different splits would be a useful extension.'
    ]: doc.add_paragraph(s,style='List Bullet')
    doc.add_heading('10  Conclusion and future work',1)
    doc.add_paragraph(f"The reproducible pipeline selected {model['selected_model']} using only grouped training cross-validation and then evaluated it on distinct host stars. The resulting macro F1 is {safe(model['selected_test_macro_f1'])}." + (' This is a programmatic smoke-test result on SYNTHETIC observations, and therefore has no scientific evidential meaning.' if demo else ' This is performance on this specified Kepler DR25 snapshot, not proof of general astrophysical applicability.'))
    doc.add_paragraph('Next steps: run repeated outer group splits to estimate variability, compare against other Kepler data releases, investigate light-curve-level learning, use calibrated probabilities, and obtain independent astrophysical validation before any claim about a particular object.')
    doc.add_heading('11  Reproducibility',1)
    doc.add_paragraph('Install the requirements and run `python run_project.py`. The script downloads NASA DR25 data if no cached CSV is present, then exports provenance, class and missingness summaries, plots, cross-validation scores, holdout metrics, selected pipeline, predictions and this report/deck. `python run_project.py --demo --fast --output-dir preview` is a TEST ONLY. The original raw CSV and provenance should be kept with final scientific submission.')
    doc.add_heading('12  References',1)
    for ref in [
        'NASA Exoplanet Archive. Kepler KOI Q1–Q17 DR25 delivery, q1_q17_dr25_koi. https://exoplanetarchive.ipac.caltech.edu/docs/Kepler_KOI_docs.html',
        'NASA Exoplanet Archive. TAP API documentation. https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html',
        'NASA Exoplanet Archive. Kepler Object of Interest column descriptions. https://exoplanetarchive.ipac.caltech.edu/docs/API_kepcandidate_columns.html',
        'Thompson, S. E. et al. (2018). Planetary Candidates Observed by Kepler. The Astrophysical Journal Supplement Series, 235, 38. DOI:10.3847/1538-4365/aab4f9',
        'scikit-learn documentation. Model selection, group-aware validation and pipelines. https://scikit-learn.org/stable/'
    ]: doc.add_paragraph(ref,style='List Bullet')
    output=d/'Technical_Report.docx'
    doc.save(output)
    return output


def build_slides(dest):
    d,res,cv,test,imp=load(dest)
    prov=res['provenance'];m=res['model'];demo=prov['data_mode'].startswith('SYNTHETIC')
    prs=Presentation();prs.slide_width=PI(13.333);prs.slide_height=PI(7.5)
    def textbox(s,x,y,w,h,text,size=18,color='EAF0F6',bold=False):
        tf=s.shapes.add_textbox(PI(x),PI(y),PI(w),PI(h)).text_frame
        tf.word_wrap=True
        p=tf.paragraphs[0]
        p.text=text;p.font.size=PP(size);p.font.name='Aptos';p.font.bold=bold
        p.font.color.rgb=PRGB.from_string(color)
        return tf
    def base(title,kicker='NASA KEPLER  /  MACHINE LEARNING'):
        slide=prs.slides.add_slide(prs.slide_layouts[6]);
        bg=slide.background.fill;bg.solid();bg.fore_color.rgb=PRGB.from_string(DARK)
        sh=slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,PI(.65),PI(.52),PI(.09),PI(.65))
        sh.fill.solid();sh.fill.fore_color.rgb=PRGB.from_string(TEAL);sh.line.fill.background()
        textbox(slide,.95,.43,11.5,.27,kicker,11,'7EC9CE',True)
        textbox(slide,.95,.93,11.7,.74,title,28,'F4F6FA',True)
        line=slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,PI(.92),PI(1.8),PI(11.5),PI(.014))
        line.fill.solid();line.fill.fore_color.rgb=PRGB.from_string('325065');line.line.fill.background()
        textbox(slide,.92,7.08,10,.18,'Exoplanet classification  •  Algorithms and Programming Languages',9,'8198AE')
        textbox(slide,12.2,7.04,.45,.2,f'{len(prs.slides):02d}',10,'8198AE')
        if demo:
            textbox(slide,8.65,.45,4,.4,'SYNTHETIC DEMO — NOT NASA',12,'FF9E98',True)
        return slide
    def bullet(slide,items,x=1.05,y=2.2,w=11,fs=19,dy=.75):
        for i,item in enumerate(items):textbox(slide,x,y+i*dy,w,.65,'•  '+item,fs,'E4EDF3')
    def add_image(slide,name,x=1.05,y=2,w=11,h=4.65):
        path=d/name
        if path.exists():
            from PIL import Image
            with Image.open(path) as im: rw,rh=im.size
            scale=min(w/rw,h/rh)
            aw=rw*scale;ah=rh*scale
            slide.shapes.add_picture(str(path),PI(x+(w-aw)/2),PI(y+(h-ah)/2),width=PI(aw),height=PI(ah))
    s=base('Beyond Our Solar System','UNIVERSITY ML PROJECT   |   2026–2027')
    textbox(s,1.05,2.2,10.8,1.6,'Can we distinguish exoplanet signals from false positives using Kepler measurements?',30,'FFFFFF',True)
    textbox(s,1.07,4.53,10.8,.8,'Data acquisition  →  EDA  →  group-aware ML  →  honest evaluation',21,'7EC9CE')
    s=base('The scientific question')
    bullet(s,['Kepler detects repeated drops in a star’s light, not planets directly.',
              'Other sources—including eclipsing binary stars—can mimic transits.',
              'We predict archive labels, not independent physical confirmation.'],fs=21,dy=1.05)
    s=base('What a Kepler observation contains')
    entries=[('PERIOD','Days between transits'),('DEPTH','Brightness drop in ppm'),
             ('DURATION','Hours spent crossing star'),('SNR','Signal compared with noise'),
             ('STELLAR TEMP','Estimated host-star temperature'),('STELLAR RADIUS','Estimated star size')]
    for i,(h,b) in enumerate(entries):
        x=1.05+(i%3)*4.05;y=2.12+(i//3)*1.82
        shape=s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,PI(x),PI(y),PI(3.65),PI(1.45))
        shape.fill.solid();shape.fill.fore_color.rgb=PRGB.from_string('1C3448');shape.line.color.rgb=PRGB.from_string('37536B')
        textbox(s,x+.2,y+.23,3.2,.34,h,16,'7EC9CE',True)
        textbox(s,x+.2,y+.71,3.24,.57,b,15,'EAF0F6')
    s=base('Part I · Data quality and EDA')
    bullet(s,[f"{prov['row_count_raw']:,} original KOI rows → {prov['row_count_clean']:,} cleaned",
              'Missingness, invalid values and duplicates audited',
              'Distributions, group comparisons and Spearman correlations'],fs=21,dy=1.12)
    s=base('Catalog disposition breakdown')
    add_image(s,'01_classes.png',1.05,2,11.2,4.7)
    s=base('Data characteristics')
    add_image(s,'02_quality_period.png',.8,1.93,11.8,4.83)
    s=base('Science behind the measurements')
    add_image(s,'03_radius_correlations.png',.8,1.93,11.8,4.83)
    s=base('Do groups differ in signal strength?')
    add_image(s,'eda_04_group_boxplots.png',.8,1.93,11.8,4.83)
    s=base('Preventing overoptimistic accuracy')
    bullet(s,['Remove vetting flags, disposition score and identifiers from predictors.',
              'Split by host star: related KOIs cannot cross train/test boundary.',
              'Fit imputation and scaling using training folds only.',
              'Select models on grouped CV, then evaluate untouched holdout.'],fs=20,dy=.94)
    s=base('Part II · Algorithms compared')
    bullet(s,['Majority-class baseline', 'Logistic regression', 'Decision tree',
              'Random forest','RBF support vector machine'],fs=21,dy=.73)
    s=base('Choose by training-only macro F1')
    add_image(s,'05_cv_comparison.png',.8,2,11.75,4.65)
    s=base('One untouched host-separated test')
    textbox(s,1.05,2.25,4.1,.56,'PRESELECTED MODEL',16,'7EC9CE',True)
    textbox(s,1.05,2.84,10,.66,m['selected_model'],25,'FFFFFF',True)
    textbox(s,1.05,4.0,4.4,.5,'TEST MACRO F1',16,'B3C3D2',True)
    textbox(s,1.05,4.51,3.5,.9,safe(m['selected_test_macro_f1']),41,'FFCB81',True)
    textbox(s,6.35,4.0,4.4,.5,'TEST ACCURACY',16,'B3C3D2',True)
    textbox(s,6.35,4.51,3.5,.9,safe(m['selected_test_accuracy']),41,'FFCB81',True)
    textbox(s,1.07,6.0,10.3,.4,f"{m['test_rows']} test KOIs  |  {m['test_hosts']} distinct test host groups",16,'AABDD0')
    s=base('Where does the model make mistakes?')
    add_image(s,'04_confusion_matrix.png',1.1,1.94,11.1,4.88)
    s=base('Which measurements matter?')
    add_image(s,'06_feature_importance.png',1.0,2.0,11.4,4.76)
    s=base('Limitations & future work')
    bullet(s,['CANDIDATE is an uncertain archive class, not verified ground truth.',
              'Kepler catalog data have discovery and follow-up selection biases.',
              'Our features are fitted metadata, not original light curves.',
              'Next: repeated group validation and independent-mission testing.'],fs=20,dy=.96)
    s=base('Conclusion')
    textbox(s,1.05,2.35,11,1.4,'A reproducible, leakage-aware machine learning workflow for NASA Kepler KOIs.',28,'FFFFFF',True)
    textbox(s,1.05,4.35,11,1.3,'From astronomical measurements to defensible classification results.',23,'7EC9CE')
    if demo:
        textbox(s,1.05,5.9,10,.43,'Replace this preview by running the pipeline on official NASA DR25 before submission.',15,'FF9E98',True)
    dest_file=d/'Presentation.pptx';prs.save(dest_file);return dest_file
