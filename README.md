# Fraud Intelligence WP3.1 v2

Local fraud-review prototype with Avisa's preserved frontend and a companion Streamlit application. The selected model is the verified controlled **XGBoost NoGeo22**, with independently fitted Platt calibration and frozen review decision **q >= 0.08557672005586488**. Only the corrected NoBehavior17 classifier was retrained.

## Install and run on Windows

Extract the ZIP to a writable folder. Install 64-bit Python 3.12 and make `python` available on PATH. Internet access is needed to install the pinned packages. From the extracted folder run:

```bat
setup.bat
start.bat
```

Open http://127.0.0.1:8000. `start_demo.bat` starts an isolated demonstration history on port 8001. `start_streamlit.bat` starts the companion at http://127.0.0.1:8501. Each start script runs until stopped with Ctrl+C. `FRAUD_PORT` and `FRAUD_STREAMLIT_PORT` override the ports. `run_tests.bat` runs the application tests. For browser development checks install requirements-dev.txt in the same environment.

## Inputs and causal history

The original 17-field raw transaction form is preserved. The pipeline derives all 31 WP1 features, then selects the fitted 22 NoGeo inputs. The form still collects geographic fields. NoGeo does not eliminate geographic collection or all geographic proxies.

Keep card identifiers as exact digit strings. Never convert rounded scientific notation into a presumed original identifier. Timestamp inputs use whole-second naive dataset time; explicit timezone and subsecond inputs are rejected. CSV examples are in data/samples. Batch rows process chronologically; successful rows commit independently and errors remain visible. Identical retries return the stored result; changed content with the same transaction ID is a conflict.

An empty database is a cold start. Local records provide partial context. For controlled historical replay, set `FRAUD_HISTORY_CONTEXT` to a trusted CSV or Parquet with exactly these columns: trans_num, cc_num, trans_date_trans_time, amt, category, job. Preserve card strings in the source file. Do not provide labels. Only strictly earlier records contribute; equal-time and future records are excluded. The response exposes context counts and warnings. Providing a file does not establish its completeness.

Set `FRAUD_DB` to a writable SQLite path for a separate workspace. A database containing results from an earlier model release is rejected with a clear message. Preserve it and select a new path or perform an explicitly reviewed migration. The application never deletes old history automatically. No histories or private replay data are distributed in this release.

## Scores and limitations

The backend applies calibration once, reports positive-class q, and uses the frozen >= policy. Medium can be below the review threshold. High and Critical are flagged. SHAP contributions explain raw model log-odds and do not add to calibrated probability or prove fraud.

Historical Test (555,719 rows): AP 0.937043, precision 0.773682, recall 0.910023, F1 0.836332; TN 553003, FP 571, FN 193, TP 1952. Cost 8FN+FP = 2115 is hypothetical. No candidate reached 90% recall on the later development selection block. NoGeo was selected under the prespecified fallback; paired differences versus Full were uncertain. This historically observed synthetic benchmark is not an independent bank validation. See the scientific documentation and model-selection report for populations, confidence intervals, limitations, licensing qualifications and reproducibility.

## Repository and contribution history

Mostafa: original WP1. Raha: original WP2. Radmehr: original WP3. Avisa: original WP4/frontend. WP3.1 correction, integration, investigation and documentation include Codex assistance. Original submissions and releases remain separate and unchanged. Superseded19 artifacts are only in the separate historical audit, never an active official comparator. The selected model, calibrator, policy and schema are hash bound. No dataset download or retraining is required for application startup.

The release is prepared for local review. Nothing has been published or deployed. Review third-party rights and participant/organizer requirements before redistribution or submission.
