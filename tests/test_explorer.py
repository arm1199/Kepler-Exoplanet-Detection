"""Run with python -m pytest -q from the project root. Never refits models."""
from pathlib import Path
import joblib
import pandas as pd
import numpy as np
from sklearn import metrics
from kepler_view import build

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'outputs'


def test_demo_data_and_paths():
    pipe = joblib.load(OUT/'best_model.joblib')
    data = build(ROOT, pipe)
    assert {obj['actual'] for obj in data['objects']} == set(pipe.classes_)
    for obj in data['objects']:
        row = pd.DataFrame([obj['features']], columns=data['fields'])
        x = pipe[:-1].transform(row)
        np.testing.assert_allclose(x[0], obj['processed'])
        for tree, path in zip(pipe[-1].estimators_, obj['paths']):
            nodes = tree.decision_path(x).indices.tolist()
            assert nodes == [s['node'] for s in path['steps']] + [path['leaf']]
            for s in path['steps']:
                assert s['threshold'] == tree.tree_.threshold[s['node']]
                assert s['field'] == data['fields'][tree.tree_.feature[s['node']]]
            np.testing.assert_allclose(tree.predict_proba(x)[0], path['scores'])
        np.testing.assert_allclose(np.mean(obj['outputs'], axis=0), list(obj['scores'].values()))


def test_saved_evaluation():
    pipe = joblib.load(OUT/'best_model.joblib')
    d = build(ROOT, pipe)
    held = pd.read_csv(OUT/'holdout_predictions.csv', index_col='kepoi_name')
    frame = pd.read_csv(OUT/'modeling_input.csv', index_col='kepoi_name')
    x = frame.loc[held.index, d['fields']]
    y = held.true_disposition
    assert not set(frame.loc[held.index,'kepid']) & set(frame.drop(held.index).kepid)
    assert (pipe.predict(x) == held.predicted_disposition).all()
    cv = pd.read_csv(OUT/'cv_model_selection.csv').set_index('model')
    for m in d['models']:
        model = joblib.load(OUT/(m['model'].lower().replace(' ', '_')+'.joblib'))
        pred = model.predict(x)
        np.testing.assert_array_equal(metrics.confusion_matrix(y, pred, labels=m['labels']), m['matrix'])
        p,r,f,_ = metrics.precision_recall_fscore_support(y, pred, average='macro', zero_division=0)
        actual = [p, r, f, metrics.accuracy_score(y,pred), metrics.f1_score(y,pred,average='weighted'),
                  metrics.balanced_accuracy_score(y,pred)]
        keys = ['macro_precision','macro_recall','test_macro_f1','test_accuracy','test_weighted_f1','test_balanced_accuracy']
        np.testing.assert_allclose(actual, [m[k] for k in keys])
        for key in cv.columns:
            assert m[key] == cv.loc[m['model'],key]
