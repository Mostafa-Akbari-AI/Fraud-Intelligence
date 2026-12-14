"""Assemble readable current release material; never edit original submissions."""
from pathlib import Path
import json,shutil,hashlib,zipfile
W=Path(__file__).resolve().parents[1];A=W/'application';D=W/'documentation';R=W.parent
readme='''# Fraud Intelligence WP3.1 v2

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
'''
(A/'README.md').write_text(readme,encoding='utf8')
(A/'.env.example').write_text('# Optional process environment settings; this file is documentation, not auto-loaded.\nFRAUD_PORT=8000\nFRAUD_STREAMLIT_PORT=8501\n# FRAUD_DB=C:/path/to/new-history.sqlite3\n# FRAUD_HISTORY_CONTEXT=C:/path/to/causal-context.parquet\n',encoding='utf8')
(A/'UI_CHANGELOG.md').write_text('''# Preserved frontend and corrective changes

Avisa's original interface remains the foundation: wordmark, seven navigation views, main layouts, cards, forms, charts, CSV flow and explanation dialog. Original style.css and refinements.css are byte-identical to the verified foundation.

WP3.1 changes update current model labels and metrics, select 22 fitted inputs after the existing 31-feature pipeline, expose cold/partial/provided-history warnings, validate precise identifiers and whole-second timestamps, and keep score/risk/decision presentation driven by the backend policy. Old-model database histories are rejected without deletion. These changes do not replace the frontend design. Executed responsive/browser evidence is in audit/ui/browser_verification.json.
''',encoding='utf8')
(A/'GITHUB_GUIDE.md').write_text('''# Local repository handoff

Use the extracted application root as the repository root. Read README.md and run setup.bat and run_tests.bat. The included GitHub Actions workflow installs Python 3.12, verifies runtime bindings and runs current tests. That remote workflow has not been executed in this session. Keep .gitignore and do not commit .venv, local databases, histories, credentials or private replay fixtures. Review model/data/third-party rights and assistance disclosures before any public push. No repository was created, pushed or published by this release task.
''',encoding='utf8')
(A/'THIRD_PARTY_NOTICES.md').write_text('''# Third-party and source notices

Runtime dependencies and pinned versions are listed in requirements.txt and requirements-lock.txt. Their packages retain their upstream licences and notices. This file does not replace those licences or grant new rights. The synthetic transaction data is associated with Sparkov/Kaggle; a generator's MIT licence does not establish a downstream dataset licence. Exact raw-source revision/seed/CSV hashes and independently confirmed downstream licence remain unavailable. Prepared datasets and private cases are excluded from this application ZIP. Team code, artwork and model redistribution require the team's rights review. Academic and dataset references, URLs and verification qualifications are in the scientific documentation. No claim of regulatory certification is made.
''',encoding='utf8')
def included(p):
 rel=p.relative_to(A)
 return p.is_file() and not any(x in {'.venv','__pycache__','.pytest_cache','node_modules','.git'} for x in rel.parts) and not p.name.startswith('private_') and p.suffix.lower() not in {'.sqlite3','.sqlite','.db','.pyc','.pyo'} and not p.name.endswith(('-wal','-shm'))
def candidate():
 path=W/'audit/installation_candidate.zip'
 with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
  for p in sorted(A.rglob('*')):
   if included(p):z.write(p,p.relative_to(A).as_posix())
 with zipfile.ZipFile(path) as z:
  assert z.testzip() is None
  target=W/'fresh';target.mkdir(exist_ok=True)
  assert not any(target.iterdir()),'Fresh target must start empty'
  z.extractall(target)
  assert all((target/i.filename).read_bytes()==z.read(i) for i in z.infolist())
 print('Fresh installation candidate extracted and all member bytes verified',path.stat().st_size)
if __name__=='__main__':candidate()
