# Oral defense guide — Kepler exoplanet classification

## A clear 30-second explanation

"The Kepler telescope searched for planets by detecting periodic dips in star brightness. Some dips are genuine planet transits; others are false positives. I use NASA's Kepler DR25 archive of transit-like signals, investigate the data quality and astrophysical features, then compare five supervised machine-learning approaches to predict the archive disposition. I keep host stars separated during evaluation to avoid overly optimistic scores and choose the final model on training cross-validation."

## Terms to understand

- **Kepler Object of Interest (KOI):** catalog entry for a vetted transit-like periodic signal, not necessarily a planet.
- **Light curve:** time series of measured stellar brightness.
- **Transit depth:** reduction in brightness, expressed in parts per million (ppm).
- **Orbital period:** time between transits, approximately one full revolution in the transit geometry.
- **Transit duration:** how long the star is dimmed during a crossing.
- **SNR:** signal-to-noise ratio; not a proof of planetary status.
- **Host-star temperature:** effective surface temperature in kelvin.
- **Host-star radius:** star size, commonly measured in solar radii.
- **Fitted planet radius:** estimated radius inferred with transit depth and stellar parameters; not independent of them.
- **EDA:** Exploratory Data Analysis: distributions, relationships, missingness, atypical observations.
- **Imputation:** filling unknown input values using values learned on training data only.
- **Cross-validation:** multiple train/validation divisions to compare models without accessing the final test set.
- **Macro F1:** average of per-class F1 scores; gives each of three dispositions equal weight.
- **Confusion matrix:** table of correct and incorrect predicted classes.
- **Leakage:** information about test set, same-star data, or target labels enters training and inflates performance.

## Questions professors are likely to ask

**Q: Why not simply use CNN on Kepler light-curve images?**  
A: This assignment emphasizes tabular preprocessing and comparison of foundational classifiers. Our data are archived fitted parameters, not raw pixel/time series. CNN on light curves is a future extension.

**Q: Why not use `koi_fpflag_*`?**  
A: These are pipeline flags specifically indicating false-positive vetting outcomes, which are close proxies for the target labels. Using them could make test scores misleadingly high.

**Q: Why hold out entire stars?**  
A: Multiple KOIs share a host star and its stellar properties; letting one host occur in both training and testing can make evaluation overly optimistic.

**Q: Why choose macro F1 over accuracy?**  
A: If categories differ in frequency, accuracy might look strong while a minority class is ignored. Macro F1 averages the F1 of the three labels equally.

**Q: Why use imputation *inside* the pipeline?**  
A: Preprocessing parameters must not be computed using validation or test records. The sklearn Pipeline fits imputation separately inside every cross-validation fold.

**Q: Does CONFIRMED mean a confirmed planet was directly seen by Kepler?**  
A: No. Kepler commonly detects transit-like signals. Confirmation can depend on archival vetting and other observations.

**Q: Which model is best?**  
A: The model with highest grouped training CV macro F1. The holdout performance measures how well that preselected model generalizes; it does not choose a different model.

**Q: Why don't the test results prove new planets exist?**  
A: We are predicting already archived labels, not obtaining independent astronomical evidence or observing new unvetted light curves.

**Q: Is `koi_prad` an independent sensor measurement?**  
A: No, it's a fitted physical estimate affected by transit properties and stellar radius. We discuss it in EDA and omit it from primary predictors.

**Q: What could be improved?**  
A: Multiple outer grouped splits, external validation, raw light-curve models, calibration, data collection from TESS and Kepler completeness assessments.

## Five-minute oral presentation structure

1. 0:00–0:40 — Transits and scientific motivation.
2. 0:40–1:20 — NASA DR25 KOI dataset and the three labels.
3. 1:20–2:10 — Cleaning, class distribution, physical relationships and plots.
4. 2:10–3:05 — Predictors, five models and why grouping by star matters.
5. 3:05–4:15 — Training CV comparison, untouched test metrics and confusion matrix.
6. 4:15–5:00 — Interpretation, limits and conclusion.

## Academic integrity gate

**Do not present `preview/` synthetic demo performance as actual experimental results.** Once you run against real DR25 data, the new report and slides under `outputs/` contain the real values; confirm provenance.json says `REAL_NASA_CSV`.

## Rehearse the actual experiment

**What is one row?** One Kepler Object of Interest. Multiple rows can share the same star. Grouping all rows of one star together simulates prediction for a previously unseen host. Of 8,054 objects, 6,441 went to training and 1,613 to testing.

**Show the two acquisition paths.** Open scrape.py. Requests retrieves the feature definitions and four system overview pages with timeouts. BeautifulSoup reads the row ID, display label and scientific description. Pandas verifies exactly one record per predictor and exports eight supplementary rows. The app uses those labels. Separately, NASA TAP provides the observations as structured CSV. Scraping adds interpretability without changing the training matrix.

**Why a forest?** A single tree repeatedly splits measurements at thresholds. Different trees in the forest see bootstrap samples and random subsets of features at each split. Averaging their class estimates reduces sensitivity to a particular training sample and permits nonlinear interactions. The forest costs more computation and is harder to trace than one tree. Its grouped CV macro F1 was 0.747 versus 0.693 for the tree. This experiment supports that choice for these settings. It does not isolate which mechanism caused the difference. Logistic regression uses linear decision scores. The RBF SVM allows nonlinear boundaries, but its performance depends on scaling and kernel settings.

**Why macro F1?** Each class counts equally even though false positives are more frequent. Precision asks how often a predicted class is correct. Recall asks how many actual members of that class we recovered. F1 combines these two numbers per class, then macro averaging gives each class equal weight.

**Which errors matter?** Of 272 candidates, the forest correctly recognized 159, assigned 43 to confirmed and 70 to false positive. Read across the candidate row of the matrix. A candidate is an unresolved catalog status, so transit measurements alone may give an incomplete picture.

**Which measurement mattered most?** Shuffling transit signal-to-noise reduced the forest's test macro F1 by about 0.176 on average. Permutation importance describes sensitivity of this fitted model. It cannot establish a causal relationship.

**Show the inference path.** In app.py Streamlit creates eight labeled number inputs. Pandas builds a one-row table in training order. The saved scikit-learn pipeline fills missing entries using training medians and predicts the catalog class. Its class probabilities are model estimates. Independent observations are needed to confirm a planet.

**Code reading order.** Start with scrape.py, then follow run_project.py into core.run, clean_data, figures, models and train_and_evaluate. Trace one observation through the host split, preprocessing and prediction. Finish in app.predict. For a metric cross-check, add the three diagonal counts of the forest confusion matrix and divide by 1,613.
