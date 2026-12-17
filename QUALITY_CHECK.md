# Verification record

- [x] Data source schema and mandatory features checked.
- [x] Cleaning rejects conflicting duplicate KOI IDs rather than silently dropping them.
- [x] Missing physical quantities and negative/invalid values handled intentionally.
- [x] Train/test host separation verified via assertion and unit test.
- [x] Label-related fields excluded from model features.
- [x] Scaling and imputation fitted only inside sklearn Pipelines.
- [x] Five classifier configurations, a majority baseline and grouped training CV included.
- [x] Winner selected by training CV, then evaluated on holdout.
- [x] Word and PowerPoint dynamically built from the same validated results files.
- [x] Synthetic code smoke test executed with outputs clearly watermarked as synthetic.
- [x] Notebook code cells executed sequentially in synthetic mode without errors.
- [x] Word report rendered and inspected (9 pages).
- [x] Experimental preview PowerPoint rendered and inspected (16 slides).
- [x] Methodology-only overview PowerPoint rendered and inspected (11 slides).
- [ ] End-to-end results validated on the actual NASA DR25 CSV (archive inaccessible in this workspace).
- [ ] User verified final real-data figures and report assertions after first live run.

See README.md for exact real-data execution steps.
