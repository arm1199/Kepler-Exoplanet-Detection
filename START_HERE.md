# Kepler exam project

Open outputs/Presentation.pptx for the real-data slides and outputs/Technical_Report.docx for the report. Study notebooks/Full_Project.ipynb alongside DEFENSE_GUIDE.md. The legacy preview directory contains synthetic examples.

From the extracted project directory use Python 3.12 and install the requirements. Use scikit-learn 1.8.0 for the bundled saved models.

    python -m pip install -r requirements.txt
    streamlit run app.py

Open the local address Streamlit prints. The app loads the saved pipeline once. To reproduce training, use the bundled unmodified NASA CSV and run the notebook top to bottom or run:

    python run_project.py
    python -m pytest -q

To refresh the feature dictionary, supplementary planet discoveries and extraction statistics:

    python scrape.py

The download used NASA TAP with query SELECT * FROM q1_q17_dr25_koi and CSV format. Its checksum appears in outputs/provenance.json. The downloader in core.py requests only the columns needed for analysis. Compare checksums only for identical query and serialization.

Use the Predict button after entering measurements. The app runs on localhost and uses the bundled model and feature labels offline. No account or API key is required.

## Demonstrate HTML scraping

Run `python scrape.py` with internet access. Open `data/planet_discoveries.csv` to inspect planet names, host stars, discovery methods and years, references and any archive notes. The sample covers four selected Kepler systems. Each record carries its source and UTC retrieval time. In `data/scrape_statistics.csv`, scanned counts selected HTML rows, invalid counts rows without a usable identity or expected layout, duplicates counts repeated identities, and missing_optional counts empty optional cells among saved rows. Missing years and absent notes stay blank. A failed fetch or layout check stops the refresh before output publication.

During the defense, open one source URL and trace a planet from the Architecture & Discovery Information table to its CSV row. Host names come from the preceding star row. Notes are matched by object name. The scraper reads rendered document markup with Requests and BeautifulSoup. The separate TAP download supplies the original ML observations. The training code never reads planet_discoveries.csv.

## Kepler AI Explorer

From the extracted Kepler_Exoplanet_ML_Project folder, use Python 3.12 and run

    python -m pip install -r requirements.txt
    python -m streamlit run app.py

Install packages before going offline. Open the local URL in a WebGL2-capable browser. Keep this terminal open. The application serves the bundled graphics and data locally. The manual form is under Manual prediction. See EXPLORER.md for the live presentation script, architecture and file list. The bundled model is already trained.

Choose Confirmed, Candidate or False Positive. Telescope shows the simulated observer view. Feature Lab has eight experiments and Analyze with AI. Compare Systems shows the actual records. Inside the ML Model traces three fitted trees and all 160 probability vectors. Model Comparison opens the archived evaluation. See EXPLORER.md for the two-presenter walkthrough. The demo requires no retraining or scraping.

To check the existing artifacts without fitting, run `python -m pytest -q`. The Explorer tests assume the bundled snapshot and saved model files are still present.
