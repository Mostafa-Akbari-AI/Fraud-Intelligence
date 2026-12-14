"""Remove superseded material only from the isolated corrective application."""
from pathlib import Path
import shutil,json,zipfile,hashlib
W=Path(__file__).resolve().parents[1];A=(W/'application').resolve();P=A/'artifacts/wp3/reference/wp2';B=A/'artifacts/wp3'
def remove(p):
 p=p.resolve();assert p.is_relative_to(A) and p!=A,p
 if p.is_dir():shutil.rmtree(p)
 elif p.exists():p.unlink()
old_docs=[p for p in A.iterdir() if p.is_file() and p.suffix.lower() in ['.md','.pdf','.json'] and p.name!='feature_groups.json']
with zipfile.ZipFile(W/'historical_audit/application_documents_before_v2.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in old_docs:z.write(p,p.name)
for p in old_docs:remove(p)
# Preserve only original frontend foundation evidence required by regression tests.
css_sha=hashlib.sha256((A/'frontend/style.css').read_bytes()).hexdigest();original=(A/'audit/ui/original_frontend/index.html').read_bytes();remove(A/'audit');(A/'audit/ui/original_frontend').mkdir(parents=True);(A/'audit/ui/original_frontend/index.html').write_bytes(original);(A/'audit/ui/baseline_fingerprints.json').write_text(json.dumps({'files':{'frontend/style.css':css_sha},'scope':'Original frontend foundation only; scientific runtime superseded by WP3.1'},indent=2),encoding='utf8')
for name in ['research','reports']:remove(A/name)
keep_scripts={'verify_runtime.py','ui_acceptance.py'}
for p in (A/'scripts').iterdir():
 if p.name not in keep_scripts:remove(p)
# Runtime modules plus current scientific tables. No old training registry or ablation script remains active.
keep_b={'reference','context.py','calibration.py','evaluation.py','risk_assessment.py','explainability.py','calibrator.json','decision_policy.json','risk_levels.json','evaluation_metadata.json','evaluation_metrics.csv','selection_protocol.json','ablation_results.csv','innovation_results.csv','model_comparison.csv','shap_global_importance.csv','alert_budget_results.csv'}
for p in B.iterdir():
 if p.name not in keep_b:remove(p)
keep_p={'model_loader.py','predict.py','portable_runtime.py','model_metadata.json','models','upstream_pipeline'}
for p in P.iterdir():
 if p.name not in keep_p:remove(p)
for p in (P/'models').iterdir():
 if p.name not in {'selected.joblib','portable'}:remove(p)
for p in (P/'models/portable').iterdir():
 if p.name not in {'selected.ubj','selected_preprocessing.json'}:remove(p)
up=P/'upstream_pipeline/Fraud_Intelligence_Data_Engineering_Final'
for p in up.iterdir():
 if p.name!='src':remove(p)
for p in (A/'frontend/figures').glob('*.png'):
 if p.stem not in {q.stem for q in (W/'documentation/figures').glob('*.png')}:remove(p)
# Final current model comparison records exact checkpoint identity and adds latency to R07 results.
import pandas as pd
research=W/'research';lat=pd.read_csv(research/'inference_latency.csv');ab=pd.read_csv(research/'ablation_results.csv').merge(lat,on='model',how='left');ab.to_csv(research/'ablation_results.csv',index=False);ab.to_csv(B/'ablation_results.csv',index=False)
comparison=pd.read_csv(research/'operational_candidate_comparison.csv');comparison['source']='WP3.1 controlled checkpoint and independently fitted candidate calibration; development selection';comparison.to_csv(research/'operational_candidate_comparison.csv',index=False);comparison.to_csv(B/'model_comparison.csv',index=False)
# Current schema, model and feature count are backend metadata; no styling or navigation changes.
policy=json.loads((B/'decision_policy.json').read_text(encoding='utf8'));md=json.loads((P/'model_metadata.json').read_text(encoding='utf8'))
p=A/'frontend/index.html';s=p.read_text(encoding='utf8').replace('XGBoost Full / 31 features',policy['model_id']+' / '+str(md['feature_count'])+' features');p.write_text(s,encoding='utf8')
p=A/'frontend/app.js';s=p.read_text(encoding='utf8').replace('Review candidate · prepare genuine prior context','Review candidate · prepare sample context').replace('Prepare this candidate’s genuine benchmark history.','Prepare this candidate’s available sample history.').replace('Prior supplied synthetic rows are scored and stored through real inference.','Prior supplied synthetic rows are scored and stored through real inference. This sample history is partial, not the complete original dataset context.');p.write_text(s,encoding='utf8')
p=A/'backend.py';s=p.read_text(encoding='utf8').replace('cc_num must be a digit string to avoid identifier precision loss','cc_num must preserve all digits as text; scientific notation is invalid and lost spreadsheet precision cannot be recovered');p.write_text(s,encoding='utf8')
p=A/'pyproject.toml';s=p.read_text(encoding='utf8').replace('version="1.0.0"','version="3.1.0"');p.write_text(s,encoding='utf8')
print('Pruned obsolete artifacts from corrective application only; native selected checkpoint and portable bundle retained.')
