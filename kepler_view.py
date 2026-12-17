"""Read-only bridge between Explorer, the DR25 snapshot and fitted estimators."""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
from streamlit.components.v1 import declare_component

IDS = ('K01074.01', 'K00914.01', 'K06088.01')
component = declare_component('kepler_explorer', path=str(Path(__file__).parent / 'explorer'))


def trace(pipeline, row):
    fields = list(pipeline.feature_names_in_)
    x = pipeline[:-1].transform(row)
    forest = pipeline[-1]
    # sklearn trees compare float32 observations to double precision thresholds.
    values = x.astype(np.float32)[0]
    outputs = np.array([tree.predict_proba(x)[0] for tree in forest.estimators_])
    scores = pipeline.predict_proba(row)[0]
    np.testing.assert_allclose(outputs.mean(axis=0), scores, atol=1e-12)
    paths = []
    for index, tree in enumerate(forest.estimators_[:3]):
        t = tree.tree_
        steps = []
        node = 0
        while t.children_left[node] != -1:
            j = t.feature[node]
            left = values[j] <= t.threshold[node]
            nxt = int(t.children_left[node] if left else t.children_right[node])
            steps.append(dict(node=node, low=int(t.children_left[node]), high=int(t.children_right[node]), field=fields[j], value=float(values[j]),
                              threshold=float(t.threshold[node]), left=bool(left), child=nxt))
            node = nxt
        assert node == tree.apply(x)[0]
        paths.append(dict(steps=steps, leaf=node, scores=outputs[index].tolist()))
    return dict(label=str(pipeline.predict(row)[0]), scores=dict(zip(pipeline.classes_, scores.tolist())),
                processed=x[0].tolist(), paths=paths, outputs=outputs.tolist())


def build(root, pipeline):
    out = root / 'outputs'
    fields = list(pipeline.feature_names_in_)
    observations = pd.read_csv(out/'modeling_input.csv', index_col='kepoi_name')
    raw = pd.read_csv(root/'data/kepler_dr25_raw.csv')
    catalog = raw.set_index('kepoi_name')
    held = pd.read_csv(out/'holdout_predictions.csv', index_col='kepoi_name')
    objects = []
    for koi in IDS:
        info, record = catalog.loc[koi], observations.loc[koi]
        assert info.koi_disposition == record.koi_disposition == held.loc[koi,'true_disposition']
        row = observations.loc[[koi], fields]
        np.testing.assert_allclose(row.values[0], info[fields].astype(float).values)
        result = trace(pipeline, row)
        assert result['label'] == held.loc[koi,'predicted_disposition']
        objects.append(dict(koi=koi, host=f'KIC {int(record.kepid)}',
                            name=info.kepler_name if pd.notna(info.kepler_name) else koi,
                            actual=record.koi_disposition, features=row.iloc[0].to_dict(),
                            radius=float(info.koi_prad) if koi == IDS[0] else None, **result))
    metrics = pd.read_csv(out/'holdout_metrics.csv').merge(pd.read_csv(out/'cv_model_selection.csv'))
    models = metrics.to_dict('records')
    for m in models:
        slug = m['model'].lower().replace(' ', '_')
        matrix = pd.read_csv(out/f'confusion_{slug}.csv', index_col=0)
        m.update(matrix=matrix.values.tolist(), labels=matrix.columns.tolist())
    forest = pipeline[-1]
    return dict(objects=objects, fields=fields, shape=list(raw.shape),
                summary=json.loads((out/'model_summary.json').read_text()),
                missing=observations[fields].isna().sum().to_dict(),
                models=models, bootstrap=forest.bootstrap, candidates=forest.estimators_[0].max_features_,
                importance=pd.read_csv(out/'feature_importance.csv').to_dict('records'))


@st.cache_data(show_spinner=False)
def cached(root, _pipeline):
    return build(root, _pipeline)


def render(root, pipeline):
    data = cached(root, pipeline)
    event = component(data=data, result=st.session_state.get('analysis'), key='orbit', default=None)
    if event and event != st.session_state.get('last_orbit_event') and event['koi'] in IDS:
        # The browser supplies only an ID and request number. Never use slider values.
        obj = data['objects'][IDS.index(event['koi'])]
        row = pd.DataFrame([obj['features']], columns=data['fields'])
        scores = pipeline.predict_proba(row)[0]
        st.session_state.analysis = dict(**event, label=str(pipeline.predict(row)[0]),
                                         scores=dict(zip(pipeline.classes_, scores.tolist())),
                                         actual=obj['actual'])
        st.session_state.last_orbit_event = event
        st.rerun()
