# Kepler AI Explorer · Three signals, one classifier

From the extracted Kepler_Exoplanet_ML_Project folder, run Python 3.12 with the versions in requirements.txt. The saved pipeline needs scikit-learn 1.8.0. Install once with `python -m pip install -r requirements.txt` and launch with `python -m streamlit run app.py`. Keep the terminal open. WebGL2 with hardware acceleration is recommended. No new dependencies, online models, keys or remote assets are required. The existing manual prediction form remains in the top selector.

## Two-person rehearsal

1. Presenter A opens Space Explorer. Ask “If a star gets dimmer every few days, what passed in front of it?” Select the three cases in turn. Use Cinematic for a slow pan, drag to take control, and scroll to zoom. Reset camera restores the opening framing. Click the object or its label to enter Feature Lab.
2. Switch to Telescope. Replay Depth, trace the white dot and toggle Noise. Duration measures the width of one event. Period measures time between events. Show Impact near the edge and reduce SNR. Ask whether strong evidence for a dip proves a planet exists.
3. Open Compare Systems. Two signals with depths above 1% have different labels. Read the Candidate column and invite Presenter B to explain its unexpected prediction.
4. Presenter B opens Inside the ML Model. Read the split sizes, choose Tree 1, pause by dragging the step slider, then advance to a leaf. Repeat for Tree 2. Point to all 160 columns and their average. Select a global importance bar to revisit its science.
5. In Model Comparison explain why training-only grouped validation selected the forest. Select the baseline and contrast the rows for Candidate. Return to the candidate in Feature Lab, change the hypothetical depth, press Analyze with AI and show the unchanged measured input. Finish with the separate Manual prediction form.

## Three held-out objects

| DR25 object | What to explain | Forest result at verification |
|---|---|---|
| Kepler-762 b · K01074.01 · KIC 10272640 | A confirmed planet blocks a small fraction of the star. Its fitted 12.05 Earth radii are context only. | Confirmed 41.39%, correct despite a narrow margin |
| K00914.01 · KIC 8552202 | A 581.6 ppm dip repeats roughly every 3.89 days. The dashed orbit illustrates a hypothesis. Candidate is the label in this snapshot. | Confirmed 87.33%, incorrect against DR25 |
| K06088.01 · KIC 11756821 | The target shares an aperture with a nearby eclipsing binary. Light from that pair changes while the target stays steady in the illustration. | False Positive 49.26%, correct |

Evidence for the contaminating source comes from Abdul-Masih et al. (2016), [Kepler Eclipsing Binary Stars VIII, Table 1](https://doi.org/10.3847/0004-6256/151/4/101). The authors associate target 11756821 with true source 11756823. The DR25 record also has the stellar-eclipse flag and secondary and odd/even diagnostics. Flags and outside evidence are excluded from the predictor. The paper identifies a source on the sky. Distances along the line of sight, masses, orbital solutions and individual binary temperatures are not inferred here. The light curve uses the target's DR25 fitted depth, not a re-extracted binary depth. Results refer to this catalog snapshot and these illustrative cases cannot estimate general accuracy.

## Scientific assumptions

All visual geometry, rotation, atmospheric rims, surface colors and 3D times are artistic. The telescope shows a schematic silhouette alongside unresolved flux. It does not display Kepler images or raw recorded photometry. The main view and the telescope have independent clocks. Only the telescope drawing and its curve are synchronized.

In the two planet-like lessons, a uniform disk at constant projected speed hides an area computed from the intersection of circles. At full overlap the illustrative radius ratio is the square root of fractional depth. In the blended lesson, an assumed radius ratio of 0.45 and a diluted variable flux fraction reproduce the fitted maximum dip. The pair's light is added to constant target light. The lesson shows one eclipse and omits secondary events, limb darkening and detailed orbital dynamics. Duration sets the speed. Changing impact shortens the crossing at fixed speed. The diagram varies one concept at a time. The impact, size and period fits do not prove the existence of a planet. SNR controls synthetic scatter for intuition, not a calibrated noise distribution. The graph rescales vertically to keep shallow dips visible. Compare the printed flux minima rather than pixel heights.

## Eight lessons using Kepler-762 b as the example

| Field and DR25 measurement | What to show and say |
|---|---|
| koi_period · 3.770551475 days | A repeating dip gives us the period. One second in this diagram represents a day. Increase the slider and watch the planet take longer to finish one lap. |
| koi_duration · 3.8077 hours | Count from first contact to last contact within one dip. Each transit hour takes one second here. Compare this crossing time with the days between dips. |
| koi_depth · 12,440 ppm | The dip is 1.244% of the normal light. As the disk crosses, follow the moving dot down the idealized curve. A larger blocked area causes a deeper dip. |
| koi_impact · 0.053 stellar radii | At closest approach the projected centers are only 5.3% of a stellar radius apart. Move the slider toward 1 to see a shorter, grazing path at fixed crossing speed. The path and curve use a normalized time axis. |
| koi_model_snr · 100.8, dimensionless | Compare the blue transit with simulated gold samples. Lower the ratio toward 1. Random-looking scatter makes the dip harder to recognize. Strong signals can also come from eclipses. |
| koi_steff · 6,322 K | Compare the approximate tint with the Sun. Colors and spectra help astronomers estimate effective temperature and characterize the host. |
| koi_srad · 1.075 solar radii | Compare the same planet crossing two stars. For a small central transit, depth is roughly the squared ratio of planet radius to star radius. Doubling the stellar radius quarters the fractional loss. |
| koi_kepmag · 15.439 mag | Lower magnitude means more received light. Moving from 15 to 10 magnitudes multiplies flux by 100. The number shows the flux ratio while the glow compresses its visual range. |

## How the ML demonstration works

The saved raw table has 8,054 rows and 153 columns. Exact duplicates, missing IDs and invalid target labels removed zero rows. Invalid numerical inputs become missing. The eight preselected columns omit IDs, target, vetting flags and derived planet radius. Training used stratified grouping by host, reserving one of five folds (1,613 rows, 1,388 hosts). The remaining 6,441 rows (5,535 hosts) supported grouped three-fold validation. Training-fold medians fill missing values. SVM and logistic regression also standardize. The forest uses original measurement units. All three demonstration rows are complete.

Streamlit loads the saved pipeline and caches a small payload. Python reads the source and modeling tables, checks holdout membership and field order, applies the fitted median imputer and computes genuine probabilities. The iframe receives these records once for comparison and local experiments. Analyze sends an identifier and request number. Python selects the original eight fields and repeats inference. Neither the browser's diagrams nor the true class can enter that row.

The first three fitted trees supply exact thresholds and children. The tree comparison uses float32 input as in scikit-learn. Hover the rounded observation for its full comparison value. Go left on equality. A leaf reports its weighted class distribution. The forest trains 160 bootstrap trees with per-bootstrap class balancing, depth limited to 16 and at least three samples per leaf. The default square-root subset is two of eight features per split, with more considered if needed to find a valid partition. Randomness reduces correlation between trees. Each column shows one probability vector in pipeline class order. The largest mean class probability wins. Trees do not simply cast hard votes. These are statistical scores, not physical confirmation.

Local paths explain particular decisions in three trees. The global chart ranks archived mean changes in test macro F1 after shuffling. Bar length shows magnitude and the signed number shows direction. The small negative magnitude result is near zero. Neither interpretation implies causality.

Model Comparison reads the saved grouped CV means and standard deviations and test metrics. Training CV macro F1 selected the forest at 74.65% versus 69.32% for the decision tree. Test accuracy was 79.60% and test macro F1 was 75.15%. Select each row to see its limitations and test confusion matrix. Rows are actual, columns predicted. Precision uses the column total, recall the row total. The training-majority baseline predicts only False Positive. Timings are omitted because none were recorded in these results.

## Changes relative to the single-system backup

| File | Change |
|---|---|
| kepler_view.py | Validates three held-out rows, caches paths, probabilities, metrics and global importance, refreshes inference by object ID. |
| explorer/index.html | Adds navigation, scenario controls, reports and shared display area. |
| explorer/main.js | Coordinates views, scenario selection, inference requests and catalog comparisons. |
| explorer/sky.js | Adds a procedural dust band, colored star glints and multi-scale moving stellar granulation. |
| explorer/space.js | Adds a dashed orbit, temperature tints, prominences, a planetary vortex, a two-star reveal, smoother approach and adaptive resolution. |
| explorer/lessons.js | Adds per-object controls, eclipse dilution, shared telescope physics, flux minima, timers and measurement references. |
| explorer/style.css | Adapts panels, comparison tables, telescope and tree controls to available width. |
| explorer/reports.js (new) | Builds comparison tables, interactive paths, ensemble strip, importance links and model details. |
| tests/test_explorer.py (new) | Compares predictions, paths, probabilities, matrices and evaluation metrics with the saved artifacts. |
| START_HERE.md | Updates launch and navigation guidance. |
| EXPLORER.md | This demonstration and verification guide. |

The standalone slides, report and notebook retain the original study. The interactive additions live in the application. No model training, data download, scraper edit or dependency change was needed.

## Verification and performance limits

Six Python tests passed with one test-runner deprecation warning. The demo checks match the three source records against the fitted input table and holdout labels. The nine displayed paths agree with scikit-learn decision_path and tree leaf probabilities. All 1,613 saved forest predictions matched. The four algorithms and baseline reproduced their test matrices, accuracy, balanced accuracy, macro precision, recall, F1 and weighted F1. The CV values were checked against the archived table without rerunning validation.

A local Streamlit walkthrough in headless Chromium with software WebGL exercised all three scenarios, camera drag, zoom, cinematic and reset, all 24 object-feature combinations, restore and replay, telescope noise, Analyze after slider edits, all nine tree paths, importance links, the comparison views and manual prediction. The width check included a 390-pixel viewport. No physical phone or presentation laptop was benchmarked.

One renderer reuses fixed meshes, materials, a point cloud and a small noise texture. The inactive geometry stays allocated and hidden so switching systems adds no new renderer. 3D rendering pauses outside the scene. Lesson drawing is capped around 30 fps. Rendering reduces pixel density during sustained slow frames. The software renderer averaged about 67 ms per animation frame over a short 16-frame sample after switches. Browser-reported JS heap was about 20.5 MB before and after nine switches. This coarse reading excludes GPU memory and cannot rule out long-term leaks. Check hardware acceleration and rehearse on your laptop. Expensive volumetric effects and full-screen bloom are omitted.

If using the optional small update archive, extract it beside an existing copy of the previous single-system Final release. Merge the matching project directory and replace the changed files. Keep the original ZIP as a backup. The complete release works by itself.
