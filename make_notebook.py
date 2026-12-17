from pathlib import Path
import nbformat as n
R=Path(__file__).parent
cells=[]
def md(s):cells.append(n.v4.new_markdown_cell(s))
def py(s):cells.append(n.v4.new_code_cell(s))
md('''# 🌌 Beyond Our Solar System
## NASA Kepler Exoplanet Candidate Classification — Complete University ML Project

**Course:** Algorithms and Programming Languages (2026–2027)  
**Source:** NASA Exoplanet Archive, Kepler Q1–Q17 DR25 (`q1_q17_dr25_koi`)  
**Scientific task:** Predict the catalog disposition of a Kepler Object of Interest (KOI): **CONFIRMED / CANDIDATE / FALSE POSITIVE**.

**Critical scientific distinction:** The algorithms learn patterns associated with existing NASA archive dispositions. They do **not** independently discover planets, and a CANDIDATE is not verified to be a planet.

**Notebook coverage:** Part I (acquisition, cleaning, analysis) + Part II (supervised ML, grouped CV, model comparison, evaluation and interpretation).  
**Outputs:** `outputs/` charts, CSV tables, model, reproducibility manifest, technical report and PowerPoint presentation.''')
md('''## How to run this notebook

1. Download and extract the **full project ZIP**. Keep `exoplanet_ml/`, `requirements.txt`, and `run_project.py` together.
2. In that extracted folder, open `notebooks/Full_Project.ipynb` with Jupyter Notebook or VS Code. Install dependencies: `pip install -r requirements.txt`.
3. Set `DATA_MODE = "NASA"` and run every cell. It attempts to download the official Kepler DR25 table on the first run and caches it under `data/`.
4. The bundled NASA CSV supports offline training. You may also run `DATA_MODE = "SYNTHETIC_TEST"` to test the software. **These numbers are not scientific results and are not for submission.**
5. The DOCX and PPTX are generated from the same run and share the same data-provenance status. All artifacts from synthetic runs are labeled accordingly.

In Colab, upload and unzip the full project ZIP, then navigate into the project folder. Uploading the notebook alone will not work because it imports the reusable project package.''')
py('''from pathlib import Path
import sys, os
ROOT = Path.cwd().resolve()
if not (ROOT / 'exoplanet_ml').exists():
    if (ROOT.parent / 'exoplanet_ml').exists(): ROOT = ROOT.parent
    elif (ROOT / 'Kepler_Exoplanet_ML_Project' / 'exoplanet_ml').exists(): ROOT = ROOT / 'Kepler_Exoplanet_ML_Project'
if not (ROOT / 'exoplanet_ml').exists():
    raise FileNotFoundError('Extract the full project ZIP and run this notebook from its project directory.')
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))
print('Project root:', ROOT)
''')
py('''# Change this to "SYNTHETIC_TEST" for an OFFLINE software smoke test ONLY.
DATA_MODE = "NASA"  # "NASA" | "SYNTHETIC_TEST"
OUTPUT_DIR = Path('outputs') if DATA_MODE == 'NASA' else Path('preview')
assert DATA_MODE in ('NASA','SYNTHETIC_TEST')
print('Mode:',DATA_MODE, '| output folder:',OUTPUT_DIR)
''')
md('''---
# PART I — Data Collection, Understanding, Cleaning & EDA

## 1. Why Kepler measures starlight
Kepler identifies periodic reductions in the observed flux of stars. A small, orbiting body can block a fraction of the starlight, producing a transit-like dip. Eclipsing binaries and instrumental effects can mimic this pattern. The dataset contains **fitted signal measurements and stellar properties**, not raw light curves.

- **Orbital period:** interval between successive transits (days).
- **Transit duration:** time a signal stays in transit (hours).
- **Transit depth:** fractional brightness reduction (parts per million, ppm).
- **Signal-to-noise ratio:** fitted transit signal relative to noise.
- **Stellar temperature/radius:** properties of the star, needed to interpret transit measurements.

For an idealized small opaque disk and uniform star: `depth fraction ≈ (planet radius / star radius)^2`. Actual fits require additional effects.''')
md('''## 2. NASA provenance and reproducibility

The project requests selected columns from the official Kepler Q1–Q17 DR25 KOI table through the [NASA TAP service](https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html). The exact query, UTC retrieval time, and SHA-256 file checksum are recorded in `provenance.json`. The original DR25 catalog is intentionally preferred over NASA's *cumulative* table because the cumulative release mixes different catalog/vetting vintages. The labels still incorporate archival vetting and follow-up information; they are not independent ground truth.''')
py('''from exoplanet_ml.core import (FEATURES, DERIVED_FIT, LEAKAGE, LABELS, UNITS, DESCRIPTION,
                                TABLE, nasa_url, validate_schema, clean_data, figures, group_ids,
                                models, run)
import pandas as pd
from IPython.display import display, Image, Markdown
print('NASA table:', TABLE)
print('TAP data URL:', nasa_url())
display(pd.DataFrame([{'measurement':k,'unit':UNITS[k],'meaning':DESCRIPTION[k]} for k in FEATURES + DERIVED_FIT]))
''')
md('''## 3. Execute the reproducible pipeline

This calls a **single tested Python implementation** for the data audit, EDA, ML experiments, and result exports. The following cells then inspect and interpret the generated artifacts. Keeping a shared implementation prevents inconsistencies between command-line and notebook runs.

**Note:** This call fits ML models as well; the presentation below separates Part I and Part II outputs for teaching clarity.''')
py('''result = run(dest=OUTPUT_DIR, demo=(DATA_MODE=='SYNTHETIC_TEST'), fast=False)
''')
md('''## 4. Inspect data structure and cleaning decisions

We remove exact duplicate records, reject repeated KOI identifiers with conflicting information, remove records lacking meaningful disposition labels, convert invalid nonpositive physical quantities to missing values, and retain positive astronomical outliers. We do **not** fill missing predictors in the global cleaned table: that must happen inside training folds to prevent leakage.''')
py('''clean = pd.read_csv(OUTPUT_DIR/'cleaned_eda.csv')
prov = result['provenance']
display(clean.head(5))
print('Rows x columns:', clean.shape)
print('Unique hosts:',clean.kepid.nunique())
display(pd.DataFrame([prov['cleaning']]).T.rename(columns={0:'value'}))
''')
md('''## 5. Archive disposition distribution

Class balance is important because accuracy alone may reward a classifier that mostly predicts the largest group. **Macro F1** will therefore be our main evaluation metric: it gives the same weight to each class.''')
py('''display(pd.read_csv(OUTPUT_DIR/'class_distribution.csv'))
display(Image(filename=str(OUTPUT_DIR/'01_classes.png')))
''')
md('''## 6. Missingness and orbital periods

Missingness may vary across fitted measurements and across catalog objects. A logarithmic horizontal axis allows us to see orbital periods ranging across several orders of magnitude. Negative or zero periods are not physically meaningful; positive extreme periods are not simply deleted.''')
py('''display(pd.read_csv(OUTPUT_DIR/'missingness.csv').head(12))
display(Image(filename=str(OUTPUT_DIR/'02_quality_period.png')))
''')
md('''## 7. Radius versus depth and correlations

The estimated planetary radius depends in part on the transit depth and host-star radius. Correlation between them is therefore physically expected and is **not evidence that two completely independent sensors measured the same property**. We use the fitted radius in Part I to teach this relationship, but leave it out of the *primary* ML predictors for a more conservative feature design.

Spearman correlation compares ranks and is relatively robust to scale differences. Correlation does not prove causation.''')
py('''display(Image(filename=str(OUTPUT_DIR/'03_radius_correlations.png')))
display(pd.read_csv(OUTPUT_DIR/'spearman_correlation.csv',index_col=0).round(2))
''')
md('''## 7b. Class-by-class distributions and missingness

Boxplots show the median and interquartile spread of log-transformed fitted planetary radius and SNR for the three classes; we hide displayed outlier points so the main boxes remain readable, **without deleting any records**. Another heatmap checks whether incomplete features occur disproportionately in different catalog groups.''')
py('''display(Image(filename=str(OUTPUT_DIR/'eda_04_group_boxplots.png')))
display(Image(filename=str(OUTPUT_DIR/'eda_05_missingness_by_class.png')))
display(pd.read_csv(OUTPUT_DIR/'missingness_by_class.csv',index_col=0).round(2))
''')
md('''## 8. Group-based descriptive comparisons

We compare median astronomical measurements by catalog disposition. This is descriptive analysis only; don't infer that observed group differences are causal or that a candidate has been confirmed.''')
py('''display(pd.read_csv(OUTPUT_DIR/'median_by_class.csv',index_col=0).round(2))
''')
md('''## Part I conclusion (evidence-based)

The dataset now has an auditable provenance, explicit duplicate/invalid-value decisions, a missingness profile, descriptive class comparisons, and several visualization types. Importantly, the cleaned dataset is exported while **fold-specific imputation** is delayed until Part II. Our analysis is not a survey of all planets: Kepler detection geometry and astronomical follow-up introduce selection biases.

We should discuss any unusual observations after inspecting the actual NASA-generated figures; the notebook intentionally avoids claiming a particular numeric relationship before executing on the real catalog.''')
md('''---
# PART II — Classification, Evaluation & Model Selection

## 9. Define the ML problem and avoid label leakage

**Supervised multi-class classification:** the model predicts one of `CONFIRMED / CANDIDATE / FALSE POSITIVE` from eight physical/photometric features.

Never use the target `koi_disposition`, vetting flags (`koi_fpflag_*`), preliminary disposition (`koi_pdisposition`), scores, or object/host identifiers as predictor columns. These can create artificial accuracy.

This is a classification of archived *dispositions*, not an independent physical confirmation of exoplanets.''')
py('''print('Predictors (8):', FEATURES)
print('Target: koi_disposition')
print('Explicitly excluded target/diagnostic/ID fields:',LEAKAGE)
assert not set(FEATURES)&set(LEAKAGE)
''')
md('''## 10. Split by the HOST STAR rather than random rows

A single star (`kepid`) can have several KOIs. If we randomly split rows, some measurements of the same star could appear in both training and testing subsets. We instead create disjoint **host-star groups**, then use stratified group splits. These reduce (but do not eliminate) the risk of optimistic performance.

The first fold of a 5-fold `StratifiedGroupKFold` forms a fixed holdout. The remaining training stars are used for grouped 3-fold cross-validation. Because groups constrain the partitioning, class proportions may not be perfectly equal.''')
py('''from sklearn.model_selection import StratifiedGroupKFold
host_groups = group_ids(clean)
outer = StratifiedGroupKFold(n_splits=5,shuffle=True,random_state=42)
ix_train,ix_test = next(outer.split(clean[FEATURES],clean.koi_disposition,host_groups))
assert set(host_groups[ix_train]).isdisjoint(set(host_groups[ix_test]))
print('Train rows:',len(ix_train), '| test rows:',len(ix_test))
print('Shared host-star groups:',len(set(host_groups[ix_train])&set(host_groups[ix_test])))
display(pd.DataFrame({'train':clean.iloc[ix_train].koi_disposition.value_counts(),
                      'test':clean.iloc[ix_test].koi_disposition.value_counts()}).fillna(0).astype(int))
''')
md('''## 11. Why these five models?

- **Majority baseline:** a deliberately simple reference point.
- **Logistic regression:** interpretable linear decision boundaries, trained on scaled inputs.
- **Decision tree:** easy-to-visualize rules, but prone to overfitting.
- **Random forest:** ensemble of trees capturing nonlinear relationships.
- **RBF SVM:** flexible nonlinear decision boundaries, sensitive to feature scales.

Every pipeline includes a median imputer, and scale-sensitive models have a standardizer. Importantly, these preprocessing steps are **fitted only on training folds** during cross-validation.''')
py('''for name, estimator in models().items():
    print(f'{name:28s}', ' → '.join(estimator.named_steps))
''')
md('''## 12. Model comparison: select by training cross-validation

We choose the model with the highest average **macro F1 on grouped training folds**, **not** by looking at holdout accuracy. Standard deviations describe differences across these particular folds and are not 95% confidence intervals.''')
py('''cv = pd.read_csv(OUTPUT_DIR/'cv_model_selection.csv')
display(cv.round(3))
display(Image(filename=str(OUTPUT_DIR/'05_cv_comparison.png')))
''')
md('''## 13. Generalization evaluation on untouched test hosts

We report accuracy, balanced accuracy, macro F1 and weighted F1 for every candidate model. The model selected by training CV is the single primary result; testing additional models here is a transparent benchmark, **not permission to reselect the winner based on holdout results**.''')
py('''test_metrics=pd.read_csv(OUTPUT_DIR/'holdout_metrics.csv')
display(test_metrics.round(3))
display(Image(filename=str(OUTPUT_DIR/'04_confusion_matrix.png')))
print('Selected by training CV:', result['model']['selected_model'])
print('Holdout macro F1:', round(result['model']['selected_test_macro_f1'],4))
''')
md('''## 14. Interpret model predictions

The confusion matrix shows which types of archival signals are mistaken for one another. Permutation importance measures how much macro F1 changes after shuffling one predictor while keeping others fixed. It is a model-sensitivity measure, **not** a measure of causal importance.''')
py('''display(Image(filename=str(OUTPUT_DIR/'06_feature_importance.png')))
display(pd.read_csv(OUTPUT_DIR/'feature_importance.csv').round(3))
display(pd.read_csv(OUTPUT_DIR/'classification_report.csv').round(3))
''')
md('''## 15. Practical interpretation and scientific limitations

**What this model can do:** estimate which NASA KOI disposition label is consistent with the available fitted transit and stellar measurements.

**What it cannot do:** independently prove a planet is real, avoid all catalog selection bias, or reliably assign calibrated physical exoplanet probabilities.

**Main limitations:** archival-label uncertainty (especially CANDIDATE), non-independent fit-derived features, Kepler-only selection effects, a fixed train/test split, and possible differences between training and future telescope observations.

**Future work:** repeated outer host-star splits, calibrated models, independently verified labels, raw Kepler light-curve experiments, and external-validation data.''')
md('''## 16. Generate report and oral presentation

Both outputs are generated from these **same evidence-backed files**, including the run provenance. Synthetic-test outputs carry prominent warnings and are not a university submission.''')
py('''from exoplanet_ml.deliverables import build_report, build_slides
report_path=build_report(OUTPUT_DIR)
slides_path=build_slides(OUTPUT_DIR)
print('Technical report:',report_path)
print('Presentation:',slides_path)
print('Run provenance:',OUTPUT_DIR/'provenance.json')
''')
md('''## 17. Final quality gates before university submission

- [ ] The provenance indicates `REAL_NASA_CSV`, not `SYNTHETIC_DEMO_NOT_NASA`.
- [ ] The raw CSV is preserved, with an SHA-256 checksum and query.
- [ ] Every code cell completes without exceptions.
- [ ] Plots and results are based on the actual NASA data rather than simulated data.
- [ ] No class label, flags, scores or identifiers are included among predictors.
- [ ] Host-star IDs do not overlap between training and test.
- [ ] The selected model was chosen before inspecting the holdout results.
- [ ] The student can explain *why* each preprocessing, metric and modeling choice was made.
- [ ] The generated Word report and slides have been reviewed for scientific accuracy.

### Authoritative sources

1. NASA Exoplanet Archive: [KOI tables](https://exoplanetarchive.ipac.caltech.edu/docs/Kepler_KOI_docs.html).
2. NASA Exoplanet Archive: [TAP instructions](https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html).
3. NASA Exoplanet Archive: [KOI column meanings](https://exoplanetarchive.ipac.caltech.edu/docs/API_kepcandidate_columns.html).
4. Thompson et al. (2018), *Planetary Candidates Observed by Kepler*, ApJS 235, 38.
5. [scikit-learn](https://scikit-learn.org/stable/) documentation for Pipelines, StratifiedGroupKFold, and metrics.''')
md('## Supplementary HTML scraping and model comparison\nRun `python scrape.py` to refresh the data dictionary. BeautifulSoup reads labeled cells from NASA’s HTML rows. The training CSV comes from a separate TAP query. Only numeric observations enter the classifiers.')
py("""display(pd.read_csv('data/feature_dictionary.csv'))
display(Image(filename=str(OUTPUT_DIR/'all_confusions.png')))""")
md('## Interactive prediction\nRun `streamlit run app.py` from the project folder. Streamlit passes the eight inputs in training order through the saved pipeline. The classifier returns the archive class and its model scores.')
nb=n.v4.new_notebook(cells=cells,metadata={'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'language_info':{'name':'python'}})
n.validate(nb)
out=R/'notebooks'/'Full_Project.ipynb'
n.write(nb,out)
print('Notebook cells:',len(cells),'path:',out)
