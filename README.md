# Supervisor Varazdat Avettisyan

# Beyond Our Solar System — A Kepler Exoplanet ML Project

**Complete end-to-end third-year university machine learning project** using NASA's Kepler Q1–Q17 DR25 KOI table.

## ⚠ Data integrity first

The source data cannot be downloaded in every computing environment. **The included `preview/` folder was generated from explicitly synthetic records to verify that the project code, reports, plots and slide generation work. Its metrics are NOT NASA research results and must not be submitted as such.**

The official NASA snapshot and real outputs are included. See START_HERE.md for training, HTML scraping and Streamlit launch instructions.

## Start here

1. Unzip this project.
2. Open a terminal inside this exact folder.
3. Install the dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```
4. Run the entire project (NASA download → EDA → ML comparison → DOCX + PPTX):

   ```bash
   python run_project.py
   ```
5. Find your presentation and report in `outputs/Presentation.pptx` and `outputs/Technical_Report.docx`.
6. Open `notebooks/Full_Project.ipynb` for a structured, teachable Jupyter explanation of the same pipeline.

**To use a downloaded NASA data file:**

```bash
python run_project.py --data-file data/kepler_dr25_raw.csv
```

**To test the code offline WITHOUT real NASA results:**

```bash
python run_project.py --demo --fast --output-dir preview
```

The demo is intentionally segregated from real outputs and visibly marked. It exists exclusively for testing—not for scientific conclusions.

## Google Colab

1. Upload the project ZIP to Colab (Files panel), unzip: `!unzip -q Kepler_Exoplanet_ML_Project.zip`.
2. Set working directory to extracted project: `%cd /content/Kepler_Exoplanet_ML_Project`.
3. Install dependencies: `!pip -q install -r requirements.txt`.
4. Run `!python run_project.py`.
5. Download `outputs/Presentation.pptx` and `outputs/Technical_Report.docx`, or zip the `outputs` folder for download.

Depending on the platform, Google Colab can mount Drive to keep your project files. Live NASA archive access depends on the service and internet connection.

## University requirements covered

**Part I: Data**
- Original NASA source query, provenance SHA-256 and raw-file retention
- Label definitions, feature dictionary, units and data-quality audit
- Duplicate/invalid-value treatment, missingness inspection, descriptive transformations
- EDA graphs, distribution analysis, group statistics, Spearman correlations
- Export of cleaned modeling input without global imputation

**Part II: ML**
- Three-class prediction of catalog disposition
- Leak-prone vetting outputs, IDs and target excluded from predictors
- Group-stratified holdout with **no same-host overlap**
- Median imputation inside cross-validation pipelines; scaling only for relevant models
- Majority baseline, logistic regression, decision tree, random forest, RBF SVM
- Grouped training-only CV using macro F1 to choose best model
- Independent held-out model evaluation: accuracy, balanced accuracy, macro F1, weighted F1
- Confusion matrix, classification report and permutation feature importance
- Saved `best_model.joblib` and example holdout predictions
- DOCX technical report, PPTX oral presentation and full Jupyter notebook

## Files

```text
Kepler_Exoplanet_ML_Project/
├── README.md
├── requirements.txt
├── run_project.py
├── make_notebook.py
├── notebooks/Full_Project.ipynb
├── exoplanet_ml/
│   ├── core.py           # dataset, EDA, modeling, evaluation, provenance
│   ├── demo.py           # SYNTHETIC demonstration data; never NASA
│   └── deliverables.py   # DOCX and PPTX generation from run outputs
├── tests/test_pipeline.py
├── preview/               # synthetic-only, for testing and layout review
├── data/                  # NASA CSV after download; bundled official snapshot
└── outputs/               # populated after real-data run
```

## Important scientific choices

- **Meaning of classification:** CANDIDATE is not equivalent to confirmed planet; model predictions are statements about archive disposition, not physical certainty.
- **Uniform catalog:** the Q1–Q17 DR25 table was chosen to avoid mixing multiple releases via the cumulative catalog. It still has intrinsic follow-up/vetting biases.
- **Leakage:** `koi_disposition`, `koi_pdisposition`, `koi_fpflag_*`, scores, and identifying keys are not predictive features. Fitted radius is studied in EDA but omitted from the conservative main model.
- **Group split:** multiple KOIs can orbit the same host; holdout groups are host IDs.
- **Preprocessing:** imputation and model scaling are fitted inside sklearn Pipelines so cross-validation does not learn statistics from held-out folds.
- **Selection:** select winner by mean grouped cross-validated training macro F1; do not use test accuracy to choose winners.
- **Reproducibility:** `provenance.json` contains SHA-256 checksum for the raw CSV and NASA TAP query.

## Known limitations

The dataset consists of selected, catalog-fitted parameters, not raw photometric sequences. Kepler's sensitivity is nonuniform, archival classes are not perfect ground truth, and a grouped internal holdout is not a substitute for external validation on a different telescope mission. Classifier probabilities (if calculated later) would not be calibrated probabilities that an object is a real exoplanet.

## References

- NASA Exoplanet Archive, Kepler Objects of Interest: https://exoplanetarchive.ipac.caltech.edu/docs/Kepler_KOI_docs.html
- NASA Exoplanet Archive TAP: https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html
- NASA KOI column definitions: https://exoplanetarchive.ipac.caltech.edu/docs/API_kepcandidate_columns.html
- Thompson et al. (2018), Planetary Candidates Observed by Kepler (ApJS, 235, 38)
- scikit-learn User Guide: https://scikit-learn.org/stable/user_guide.html

## How to defend the project

Read `DEFENSE_GUIDE.md`: it explains each major methodological decision, terms, expected professor questions and limitations.
# Kepler-Exoplanet-Detection
