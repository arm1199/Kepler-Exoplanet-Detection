import numpy as np
import pytest
from sklearn.model_selection import StratifiedGroupKFold
from exoplanet_ml.core import FEATURES,LEAKAGE,clean_data,group_ids,models
from exoplanet_ml.demo import make_synthetic


def test_data_cleaning_and_schema():
    x=make_synthetic(120)
    clean,log=clean_data(x)
    assert len(clean)==120
    assert clean['koi_disposition'].nunique()==3
    assert all(f in clean for f in FEATURES)
    assert clean.kepoi_name.is_unique


def test_no_predictor_label_leakage():
    assert not set(FEATURES).intersection(LEAKAGE)
    assert 'koi_prad' not in FEATURES
    assert 'koi_pdisposition' not in FEATURES
    assert all('imputer' in m.named_steps for m in models().values())


def test_host_groups_cannot_cross_split():
    x,_=clean_data(make_synthetic(240))
    group=group_ids(x)
    i,j=next(StratifiedGroupKFold(n_splits=5,shuffle=True,random_state=42).split(x[FEATURES],x.koi_disposition,group))
    assert not set(group[i]).intersection(group[j])


def test_ambiguous_duplicate_ids_fail_loudly():
    x=make_synthetic(100)
    dup=x.iloc[[0]].copy(); dup.loc[dup.index[0],'koi_period']=123456
    x=pd_concat(x,dup)
    with pytest.raises(ValueError,match='duplicate'):
        clean_data(x)


def pd_concat(a,b):
    import pandas as pd
    return pd.concat([a,b],ignore_index=True)
