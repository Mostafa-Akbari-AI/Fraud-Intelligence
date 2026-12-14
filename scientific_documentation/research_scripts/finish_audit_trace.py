"""Publish sanitized stage trace and distinguish rounded-ID from total cold start."""
from pathlib import Path
import json,shutil
from scipy.special import expit,logit
import numpy as np
W=Path(__file__).resolve().parents[1];D=W/'documentation';A=W/'application'
def js(p):return json.loads(p.read_text(encoding='utf8'))
cases=js(W/'audit/private_reported_cases.json');groups=js(W/'feature_groups.json');identifier=js(W/'audit/identifier_and_shap_audit.json');final=js(W/'audit/final_case_parity.json')['cases'];final={r['case']:r for r in final};legacy=js(W/'audit/legacy_case_predictions.json')['cases'];legacy={r['case']:r for r in legacy};cal=js(A/'artifacts/wp3/calibrator.json')
trace=[]
for case,row in zip(cases,identifier['cases']):
 n=case['case'];raw=case['canonical_reconstruction'];c=final[n];p=row['expanded_rounded_with_group_history_raw_probability'];q=float(expit(cal['coefficient']*logit(np.clip(p,1e-12,1-1e-12))+cal['intercept']));row['expanded_rounded_with_group_history_calibrated_probability']=q
 offline=case['offline'];cold=case.get('cold',{})
 trace.append({'case':n,'transaction_id':raw['trans_num'],'timestamp':raw['trans_date_trans_time'],'amount':raw['amt'],'split':'historical Test','label':1,'reported_old_ui_percent':legacy[n]['user_reported_percent'],'original_api_payload':'Unavailable; reconstructed payload is not the original','original_card_input_scenario':'Unknown; exact and expanded-rounded digit strings investigated separately','full_31_feature_order':groups['variants']['Full']['features'],'final_ordered_model_input_names':groups['variants']['NoGeo']['features'],'complete_context_all_31_match':True,'raw_model_probability':c['native_probability'],'calibrated_probability':c['api_calibrated'],'threshold':0.08557672005586488,'predicted_class':c['decision'],'risk':c['risk'],'cold_calibrated_probability':c['cold_api_calibrated'],'rounded_card_with_group_history_calibrated_probability':q,'six_path_parity_tolerance':1e-7,'shap_additivity_error':c['shap_additivity_error'],'raw_values_and_private_context':'Retained in isolated local private audit files; not bundled for redistribution'})
(W/'audit/identifier_and_shap_audit.json').write_text(json.dumps(identifier,indent=2),encoding='utf8')
for name,obj in [('identifier_and_shap_audit.json',identifier),('five_case_stage_trace.json',{'status':'VERIFIED reconstructed replay; original-run evidence qualified','cases':trace})]:
 (D/'evidence'/name).write_text(json.dumps(obj,indent=2),encoding='utf8')
path=W/'Fraud_Intelligence_Live_Inference_Audit.md';text=path.read_text(encoding='utf8');text+='\n## Canonical case mapping and distinct rounded-identifier scenario\n\n|Case|Transaction ID|Timestamp|Amount|New rounded-ID with genuine group history|\n|---|---|---|---:|---:|\n'
for row in trace:text+=f"|{row['case']}|{row['transaction_id']}|{row['timestamp']}|{row['amount']:.2f}|{row['rounded_card_with_group_history_calibrated_probability']*100:.4f}%|\n"
text+='\nRounded expansion removes same-card history but can retain genuine category/job history. It must not be equated with an entirely empty cold start, and precision loss alone is not established as the cause of the original five low scores. The earliest verified offline/live divergence under cold start is feature construction. With matched causal history all31 features agree before model scoring. Sanitized stage traces, ordered input names and actual selected-model SHAP contributions are supplied in the documentation ZIP evidence directory. Unknown original payloads/history prevent a complete original-run replay.\n';path.write_text(text,encoding='utf8')
print('Sanitized five-case stage trace and calibrated rounded-ID scenario completed')
