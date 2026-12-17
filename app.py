"""Local inference with the saved Kepler classifier."""
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
MEANINGS = {
    'CONFIRMED': 'These measurements resemble signals from objects catalogued as confirmed planets.',
    'CANDIDATE': 'These measurements resemble signals from objects awaiting a definitive classification.',
    'FALSE POSITIVE': 'These measurements resemble signals that mimicked a planetary transit.'
}


@st.cache_resource
def load_pipeline():
    return joblib.load(ROOT / 'outputs/best_model.joblib')


st.set_page_config(page_title='Kepler AI Explorer', layout='wide')
section = st.radio('Section', ['Kepler AI Explorer', 'Manual prediction'], horizontal=True, label_visibility='collapsed')
if section == 'Kepler AI Explorer':
    from kepler_view import render
    render(ROOT, load_pipeline())
    st.stop()
st.title('Kepler object classifier')
st.write('Enter transit and stellar measurements. Defaults are the training medians.')
pipeline = load_pipeline()
dictionary = pd.read_csv(ROOT / 'data/feature_dictionary.csv').set_index('feature')
features = list(pipeline.feature_names_in_)
with st.form('measurements'):
    columns = st.columns(2)
    values = []
    for index, feature in enumerate(features):
        metadata = dictionary.loc[feature]
        values.append(columns[index % 2].number_input(
            metadata.label, value=float(pipeline.named_steps['imputer'].statistics_[index]),
            help=metadata.description, key=feature, format='%.6f'))
    submitted = st.form_submit_button('Predict', type='primary')

if submitted:
    row = pd.DataFrame([values], columns=features, dtype=float)
    if row.isna().all(axis=None) or np.isinf(row.to_numpy()).any():
        st.error('Enter at least one finite measurement.')
    else:
        label = pipeline.predict(row)[0]
        scores = pd.Series(pipeline.predict_proba(row)[0], index=pipeline.classes_)
        st.subheader(label.title())
        st.write(MEANINGS[label])
        st.caption('The scores estimate catalog membership. Confirming a planet requires independent evidence.')
        for name, value in scores.sort_values(ascending=False).items():
            st.progress(float(value), text=f'{name.title()} · {value:.2%}')
