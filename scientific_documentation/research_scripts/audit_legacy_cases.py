"""Legacy-release engineering replay of the five user-reported cases; no model selection."""
from pathlib import Path
import sys,json,os,tempfile
from decimal import Decimal
import numpy as np,pandas as pd
W=Path(__file__).resolve().parents[1];R=W.parent;A=R/'Fraud_Intelligence_UI_Final';os.environ['FRAUD_DB']=str(W/'audit/legacy_case_replay.sqlite3');sys.path.insert(0,str(A))
import backend as b
from api import app
from fastapi.testclient import TestClient
from src.pipeline import enforce_feature_schema
from scipy.special import expit
cases=json.loads((W/'audit/private_reported_cases.json').read_text(encoding='utf8'));observed={1:1.74,2:10.85,3:3.04,4:4.16,5:.03};labels=pd.read_parquet(R/'wp1_source/Fraud_Intelligence_Data_Engineering_Final/prepared_data/y_test.parquet').is_fraud;aud=json.loads((W/'audit/reported_cases_feature_audit.json').read_text(encoding='utf8'));history_columns=json.loads((W/'feature_groups.json').read_text(encoding='utf8'))['groups']['per_card_history'];out=[]
def predict(feat):
 f=enforce_feature_schema(pd.DataFrame([feat]));f.insert(0,'transaction_id','diagnostic');r=b.assess_risk(f)[0];e=b.explain_transaction(f);return {'raw_probability':r['raw_probability'],'calibrated_probability':r['calibrated_probability'],'risk_level':r['risk_level'],'predicted_class':r['predicted_class'],'threshold':r['decision_threshold'],'shap_additivity_error':e['additivity_error']}
with TestClient(app) as client:
 for case,info in zip(cases,aud):
  i=case['case'];raw=case['canonical_reconstruction'];b.DB=W/f'audit/legacy_case_{i}.sqlite3';full=predict(case['offline']);cold=predict(case['cold_live']);altered=dict(case['offline'])
  for name in history_columns:altered[name]=case['cold_live'][name]
  rounded=predict(altered);literal=dict(raw,cc_num=case['raw_pasted']['cc_num']);literal_response=client.post('/api/v1/predict',json=literal);assert literal_response.status_code==422
  expanded=dict(raw,cc_num=str(int(Decimal(case['raw_pasted']['cc_num']))));expanded_response=client.post('/api/v1/predict',json=expanded);assert expanded_response.status_code==201
  # Separate empty DB for the full-ID cold-start reconstruction.
  b.DB=W/f'audit/legacy_exact_case_{i}.sqlite3';resp=client.post('/api/v1/predict',json=raw);assert resp.status_code==201;result=resp.json();assert abs(result['calibrated_probability']-cold['calibrated_probability'])<1e-12
  out.append({'case':i,'user_reported_percent':observed[i],'user_reported_risk':'Medium' if i==2 else 'Low','user_reported_decision':'Below threshold','dataset_label':int(labels.iloc[info['row_index']]),'offline_complete':full,'canonical_cold':cold,'rounded_card_with_group_history':rounded,'scientific_literal_api_status':literal_response.status_code,'expanded_rounded_card_api_status':expanded_response.status_code,'canonical_api_percent':100*result['calibrated_probability'],'canonical_cold_matches_reported_rounded_percent':round(100*result['calibrated_probability'],2)==observed[i],'evidence_limit':'Original API payload/card digits and original DB/history not provided. UI values are user-provided transcription; reconstructions are separately labelled.'})
  print('CASE',i,'label',out[-1]['dataset_label'],'reported',observed[i],'offline',100*full['calibrated_probability'],'cold',100*cold['calibrated_probability'],'matches',out[-1]['canonical_cold_matches_reported_rounded_percent'],flush=True)
 # A separate chronological batch with only these five records is another reconstruction.
 b.DB=W/'audit/legacy_five_only_batch.sqlite3';response=client.post('/api/v1/predict/batch',json=[c['canonical_reconstruction'] for c in cases]);assert response.status_code==200
 batch=[{'transaction_id':r['result']['transaction_id'],'calibrated_probability':r['result']['calibrated_probability'],'risk_level':r['result']['risk_level']} for r in response.json()['results']]
(W/'audit/legacy_case_predictions.json').write_text(json.dumps({'cases':out,'five_only_chronological_batch':batch,'selection_use':'Engineering diagnosis only; outputs are not used in candidate/calibration/threshold selection.'},indent=2),encoding='utf8')
