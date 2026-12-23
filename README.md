# 🚀 Beyond Our Solar System — Kepler AI Explorer

<p align="center">
  <strong>An End-to-End Machine Learning Project Using Real NASA Kepler Mission Data</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/Machine%20Learning-scikit--learn-orange?logo=scikitlearn&logoColor=white" />
  <img src="https://img.shields.io/badge/Data-NASA%20Kepler-0B3D91?logo=nasa&logoColor=white" />
  <img src="https://img.shields.io/badge/Interface-Streamlit-FF4B4B?logo=streamlit&logoColor=white" />
  <img src="https://img.shields.io/badge/Visualization-Three.js-black?logo=threedotjs&logoColor=white" />
  <img src="https://img.shields.io/badge/Status-Completed-success" />
</p>

---

## 🌌 Project Overview

The discovery of exoplanets is one of the most fascinating challenges in modern astronomy.

NASA's Kepler Space Telescope detects potential exoplanets by observing periodic decreases in stellar brightness using the **transit method**.

However, a decrease in brightness does not necessarily indicate the presence of a planet. Other astronomical phenomena, including eclipsing binary stars, can produce similar observational signals.

**Kepler AI Explorer** investigates how supervised machine learning can assist in distinguishing between these signals.

The project combines real astronomical data, machine learning, scientific analysis, web scraping, and interactive 3D visualization into one complete application.

---

## 🚀 Explore the Project

| Resource | Link |
|---|---|
| 🌍 Live Application | [Launch Kepler AI Explorer](https://kepler-exoplanet-detection-kib3mdzdjyerjeph2ghlxb.streamlit.app/) |
| 📓 Google Colab | [Open ML Notebook]([COLAB_URL](https://colab.research.google.com/drive/1AKE1jwVS9pDTX1hBSNNGQSn4dmoX8_6j)) |

---

## 📑 Table of Contents

- [Academic Information](#-academic-information)
- [Classification Problem](#-classification-problem)
- [Dataset](#-dataset)
- [Scientific Features](#-scientific-features)
- [Machine Learning Methodology](#-machine-learning-methodology)
- [Model Performance](#-model-performance)
- [Kepler AI Explorer](#-kepler-ai-explorer)
- [Web Scraping](#-web-scraping)
- [University Requirements](#-university-requirements-covered)
- [Technologies](#-technologies)
- [Installation](#-installation-and-execution)
- [Scientific Integrity](#-scientific-integrity)
- [Limitations and Future Improvements](#-limitations-and-future-improvements)
- [References](#-references)

---

## 🎓 Academic Information

| Field | Information |
|---|---|
| **University** | [French University In Armenia] |
| **Faculty** | Applied Mathematics and Computer Science |
| **Course** | Machine Learning Algorithms |
| **Academic Year** | Third Year, 2026–2027 |
| **Supervisor** | Varazdat Avetisyan,PhD ||Varujan Baghdasaryan
| **Authors** | [Arman Ter-Stepanyan] and [Gegham Kirakosyan] |

---

## 🔭 Classification Problem

The model predicts three Kepler catalog classifications:

| Classification | Description |
|---|---|
| 🟢 **Confirmed** | A scientifically confirmed exoplanet. |
| 🟡 **Candidate** | A potential exoplanet requiring further investigation. |
| 🔴 **False Positive** | A misleading signal attributed to a nonplanetary cause. |

The objective is to develop a machine learning system capable of identifying patterns in astronomical measurements and predicting the corresponding catalog classification.

---

## 📊 Dataset

The dataset comes from the **NASA Exoplanet Archive**, specifically the Kepler Q1–Q17 DR25 KOI table.

### Dataset Statistics

| Characteristic | Value |
|---|---:|
| Kepler Objects of Interest | **8,054** |
| Original Columns | 153 |
| Unique Host Stars | 6,923 |
| Selected Features | 8 |
| Classification Classes | 3 |
| Training Observations | 6,441 |
| Testing Observations | 1,613 |

### Class Distribution

| Class | Observations |
|---|---:|
| Confirmed | 2,731 |
| Candidate | 1,358 |
| False Positive | 3,965 |
| **Total** | **8,054** |

---

## 🪐 Scientific Features

Eight scientifically motivated astronomical features were selected for classification.

| Feature | Description | Unit |
|---|---|---|
| Orbital Period | Time between recurring transits | Days |
| Transit Duration | Length of a transit | Hours |
| Transit Depth | Decrease in stellar brightness | ppm |
| Impact Parameter | Position of the transit relative to the stellar center | Dimensionless |
| Signal-to-Noise Ratio | Detectability of the transit signal | Dimensionless |
| Stellar Temperature | Effective temperature of the host star | Kelvin |
| Stellar Radius | Radius of the host star | Solar radii |
| Kepler Magnitude | Apparent stellar brightness | mag |

---

## 🧠 Machine Learning Methodology

The project implements a complete supervised machine learning pipeline.

### Workflow

1. NASA data acquisition and provenance verification.
2. Data cleaning and exploratory data analysis.
3. Scientifically motivated feature selection.
4. Missing-value treatment using median imputation.
5. Group-stratified splitting by host star.
6. Training and comparison of four classifiers and a baseline.
7. Grouped cross-validation using macro F1.
8. Independent held-out test evaluation.
9. Feature importance and model interpretation.
10. Model serialization using Joblib.
11. Interactive deployment through Streamlit.

### Data Leakage Prevention

Preprocessing is performed inside scikit-learn pipelines to prevent validation and testing data from influencing training.

Observations are grouped by host star, ensuring that the same host star does not appear in both training and testing datasets.

---

## 🏆 Model Performance

Five approaches were evaluated using the real NASA dataset.

### Model Comparison

| Model | CV Macro F1 | Test Accuracy | Test Macro F1 |
|---|---:|---:|---:|
| 🥇 **Random Forest** | **74.65%** | **79.60%** | **75.15%** |
| Decision Tree | 69.32% | 73.16% | 69.81% |
| RBF SVM | 57.96% | 61.31% | 57.58% |
| Logistic Regression | 53.29% | 56.73% | 52.82% |
| Majority Baseline | 21.99% | 49.23% | 21.99% |

### Why Random Forest?

Random Forest was selected because it achieved the highest mean macro F1 score during grouped cross-validation.

Its main advantages include:

- **Nonlinear learning:** Captures complex relationships between astronomical features.
- **Feature interactions:** Identifies combinations of measurements that influence classification.
- **Ensemble learning:** Combines multiple randomized decision trees.
- **Reduced variance:** Aggregating predictions helps improve generalization.
- **Balanced classification:** Uses class weighting to account for differences in class distribution.

### Random Forest Configuration

| Parameter | Value |
|---|---:|
| Number of Trees | 160 |
| Maximum Depth | 16 |
| Minimum Samples per Leaf | 3 |
| Class Weighting | balanced_subsample |

The selected trained pipeline is serialized using Joblib:

```text
outputs/best_model.joblib
```

---

## 🌠 Kepler AI Explorer

The interactive application combines astronomical education with real machine learning predictions.

### Application Features

**Interactive 3D Space Exploration**
- Cinematic 3D space environment powered by Three.js.
- Interactive planetary systems.
- Zoomable and explorable astronomical scenes.

**Astronomical Simulations**
- Confirmed, Candidate and False Positive scenarios.
- Planetary transit simulations.
- Stellar eclipse simulations.
- Telescope observation visualizations.
- Light-curve representations.

**Scientific Feature Exploration**
- Interactive explanations of all eight astronomical features.
- Visual explanations of orbital and stellar measurements.
- Feature-based exploration of astronomical observations.

**Real Machine Learning Predictions**
- Predictions generated by the trained Random Forest pipeline.
- Class probability visualization.
- Real Random Forest decision paths.
- Model performance comparisons.
- Manual prediction interface.

The application demonstrates how astronomical observations become numerical features and how machine learning uses those features to predict catalog classifications.

> **Scientific note:** Visual simulations are educational representations, not actual photographs or reconstructed surfaces of distant exoplanets.

---

## 🌐 Web Scraping

The project also includes a separate HTML web scraping component.

### Technologies

| Technology | Purpose |
|---|---|
| Requests | Retrieval of HTML content |
| BeautifulSoup | HTML parsing and information extraction |
| Pandas | Data organization and storage |

### Extracted Information

The scraper collects:

- Eight scientific feature definitions.
- Seventeen discovery records.
- Information from four planetary systems.

### Planetary Systems

- Kepler-10
- Kepler-22
- Kepler-62
- Kepler-90

The extracted information is validated, cleaned and stored separately from the machine learning training dataset.

Source URLs and retrieval timestamps are retained for traceability.

---

## 📚 University Requirements Covered

### Part I — Data Science

- [x] Real NASA data acquisition.
- [x] Data provenance and SHA-256 verification.
- [x] Data cleaning.
- [x] Missing-value analysis.
- [x] Exploratory data analysis.
- [x] Scientific feature selection.
- [x] Distribution analysis.
- [x] Spearman correlations.

### Part II — Machine Learning

- [x] Supervised multiclass classification.
- [x] Four machine learning classifiers.
- [x] Majority baseline.
- [x] Grouped cross-validation.
- [x] Independent test evaluation.
- [x] Confusion matrices and classification reports.
- [x] Permutation feature importance.
- [x] Trained model serialization.

### Additional Implementation

- [x] HTML web scraping.
- [x] Google Colab notebook.
- [x] Streamlit web application.
- [x] Interactive 3D scientific visualizations.
- [x] Technical report and presentation.

---

## 🛠️ Technologies

### Programming and Data Science

- Python
- Pandas
- NumPy
- scikit-learn
- Joblib

### Web Scraping

- Requests
- BeautifulSoup

### Application and Visualization

- Streamlit
- Three.js
- JavaScript
- HTML
- CSS

---

## 💻 Installation and Execution

### 1. Clone the Repository

```bash
git clone YOUR_REPOSITORY_URL
cd YOUR_REPOSITORY_NAME
```

### 2. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 3. Launch the Application

```bash
python -m streamlit run app.py
```

### 4. Reproduce the Machine Learning Workflow

```bash
python run_project.py --data-file data/kepler_dr25_raw.csv
```

For additional setup instructions, consult:

```text
START_HERE.md
```

---

## 🔬 Scientific Integrity

Scientific reliability and reproducibility are important parts of this project.

The following measures were implemented:

- Identifiers, target labels, vetting flags and other potentially leak-prone fields are excluded from predictive features.
- Observations are grouped by host star to prevent host overlap between training and testing datasets.
- Preprocessing is performed within scikit-learn pipelines.
- Model selection is based on training-only grouped cross-validation.
- The final test dataset remains independent of model selection.
- NASA data provenance and SHA-256 verification are retained.

**Important:** Synthetic data and results inside the `preview/` directory are exclusively for software testing. They are not NASA research results and are excluded from real model evaluation.

---

## 🚧 Limitations and Future Improvements

### Current Limitations

- The model uses catalog measurements rather than raw light curves.
- Astronomical measurements contain uncertainty and noise.
- Different astronomical phenomena can produce overlapping signals.
- Machine learning probabilities do not establish scientific confirmation.
- External validation on other telescope missions would be valuable.

### Future Improvements

- Integration of additional scientific features.
- Raw light-curve analysis.
- Improved probability calibration.
- Evaluation using data from additional telescope missions.
- Further development of interactive astronomical visualizations.

---

## 📖 References

1. [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)
2. [Kepler Objects of Interest Documentation](https://exoplanetarchive.ipac.caltech.edu/docs/Kepler_KOI_docs.html)
3. [NASA TAP Service](https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html)
4. [NASA KOI Column Definitions](https://exoplanetarchive.ipac.caltech.edu/docs/API_kepcandidate_columns.html)
5. Thompson et al. (2018), *Planetary Candidates Observed by Kepler*.
6. [Scikit-learn Documentation](https://scikit-learn.org/stable/user_guide.html)

---

## 🌌 Conclusion

**Kepler AI Explorer** demonstrates how machine learning can assist astronomical classification while providing an interactive educational experience.

By combining real NASA data, supervised learning, scientific feature analysis, HTML web scraping and interactive 3D visualization, the project connects several important areas:

- Astronomy
- Applied Mathematics
- Data Science
- Machine Learning
- Software Engineering

Developed as a third-year university Machine Learning Algorithms project.

---

<p align="center">
  <strong>🚀 Beyond Our Solar System</strong>
  <br/>
  <em>Exploring distant worlds through data and artificial intelligence.</em>
</p>
