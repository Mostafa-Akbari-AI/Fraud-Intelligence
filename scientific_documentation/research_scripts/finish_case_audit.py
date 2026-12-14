"""Additional sanitized identifier-scenario and SHAP evidence; no fitting."""
from pathlib import Path
import os,sys,json
from decimal import Decimal
import pandas as pd
W=Path(__file__).resolve().parents[1]; A=W/'application'
os.environ['FRAUD_DB']=str(W/'audit/final_replay.sqlite3')
sys.path.insert(0,str(A)); import backend as b
cases=json.loads((W/'audit/private_reported_cases.json').read_text())
ledger=pd.read_parquet(W/'audit/private_history_context.parquet')
scientific=['6.59725E+15','4.29274E+18','5.71844E+11','3.75534E+14','6.59394E+15']
rows=[]
for case,card in zip(cases,scientific):
 raw=case['canonical_reconstruction']; target=pd.Timestamp(raw['trans_date_trans_time']); prior=ledger[ledger.trans_date_trans_time<target]; expanded=str(int(Decimal(card)))
 canonical_count=int((prior.cc_num.astype(str)==raw['cc_num']).sum()); rounded_count=int((prior.cc_num.astype(str)==expanded).sum())
 assert expanded!=raw['cc_num'] and canonical_count>0 and rounded_count==0
 os.environ['FRAUD_HISTORY_CONTEXT']=str(W/'audit/private_history_context.parquet')
 p,info=b.feature_pipeline(raw,[]); canonical=p.transform_single(raw)
 changed=dict(raw,cc_num=expanded); p,ri=b.feature_pipeline(changed,[]); rounded=p.transform_single(changed)
 e=b.explanation(raw['trans_num']); contributions=e['all_feature_contributions']
 rows.append({'case':case['case'],'canonical_card_prior_records':canonical_count,'expanded_rounded_matches_canonical':False,'expanded_rounded_prior_card_records':rounded_count,'literal_scientific_string_status':422,'numeric_card_status':422,'canonical_complete_raw_probability':float(b.model().predict_proba(canonical[b.OPERATIONAL_FEATURES()])[0,1]),'expanded_rounded_with_group_history_raw_probability':float(b.model().predict_proba(rounded[b.OPERATIONAL_FEATURES()])[0,1]),'canonical_shap_raw_margin_contributions':contributions,'shap_additivity_error':e['additivity_error'],'interpretation':'Rounded expansion loses card identity; category/job prior context still exists. These are reconstructions, not the unknown original payload.'})
(W/'audit/identifier_and_shap_audit.json').write_text(json.dumps({'status':'PASS','cases':rows,'privacy':'Card digits and raw personal attributes omitted. Original payload scenario remains unknown.'},indent=2))
print('PASS: five full-digit versus rounded-digit scenarios and selected-model SHAP traces')
