"""Artificial data for unit tests and demonstration only. NOT scientific observations."""
import numpy as np
import pandas as pd
from .core import LABELS, FEATURES, SEED


def make_synthetic(n=480):
    rng=np.random.default_rng(SEED)
    # Two KOIs per host sometimes, so host-group splitting is genuinely exercised.
    host_num=np.arange(n)//2 + 1000000
    labels=np.array(LABELS)[(host_num % 3)]
    rng.shuffle(labels)  # groups are mixed, avoiding artificial group/class determinism
    nclass=np.array([LABELS.index(x) for x in labels])
    period=np.exp(rng.normal(2.2+0.2*nclass,1.1,n))
    duration=np.exp(rng.normal(1.4-0.05*nclass,0.4,n))
    depth=np.exp(rng.normal(5.0+0.55*(nclass==2),1.0,n))
    impact=np.clip(rng.normal(.4+ .18*(nclass==2),.25,n),0,2)
    snr=np.exp(rng.normal(2.5-0.4*(nclass==2),.6,n))
    steff=rng.normal(5600,750,n)
    srad=np.exp(rng.normal(.1,.3,n))
    mag=rng.normal(14,.8,n)
    prad=np.sqrt(depth/1e6)*srad*109.2
    df=pd.DataFrame({'kepid':host_num,'kepoi_name':[f'SYNTHETIC-{k:05d}' for k in range(n)],
                     'koi_disposition':labels,'koi_period':period,'koi_duration':duration,
                     'koi_depth':depth,'koi_impact':impact,'koi_model_snr':snr,
                     'koi_steff':steff,'koi_srad':srad,'koi_kepmag':mag,'koi_prad':prad})
    df['koi_pdisposition']=np.where(nclass==2,'FALSE POSITIVE','CANDIDATE')
    for c in ['koi_fpflag_nt','koi_fpflag_ss','koi_fpflag_co','koi_fpflag_ec']:
        df[c]=(nclass==2).astype(int)
    for c in FEATURES:
        ix=rng.choice(n,size=int(n*.03),replace=False)
        df.loc[ix,c]=np.nan
    return df
