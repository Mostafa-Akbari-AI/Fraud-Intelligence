"""Update scientific labels without replacing frontend structure or styling."""
from pathlib import Path
import json
W=Path(__file__).resolve().parents[1];A=W/'application'
p=A/'backend.py';s=p.read_text(encoding='utf8').replace('history_available=bool(history)','history_available=bool(context_info[\'prior_records\'])');s=s.replace(" state=TransactionHistoryState().ingest_dataframe(context)"," relevant=context[(context.cc_num==raw['cc_num'])|(context.category==raw['category'])|(context.job==raw['job'])] if rows else context\n state=TransactionHistoryState().ingest_dataframe(relevant)")
s=s.replace("'prior_card_records':card_rows,'coverage_verified'","'prior_card_records':card_rows,'relevant_records':len(relevant),'coverage_verified'");p.write_text(s,encoding='utf8')
p=A/'frontend/app.js';s=p.read_text(encoding='utf8').replace('async function performance(alive){','async function performance(alive,context){').replace('await performance(alive);','await performance(alive,context);')
s=s.replace('Historical benchmark · frozen calibrated XGBoost Full','Historical benchmark · frozen ${esc(context.policy.model_id)}')
s=s.replace('Historical Test recall was 89.23%;','Historical Test recall was ${pct(m.Recall)};')
s=s.replace("const r=await api('ui/research');if(!alive())return;","const [r,metrics]=await Promise.all([api('ui/research'),api('evaluation/metrics')]);const m=metrics.find(x=>x.split==='historical_test'&&x.domain==='calibrated');if(!alive())return;")
s=s.replace('WP2 applies immutable fitted preprocessing and XGBoost Full. WP3 applies saved Platt calibration','WP2 applies saved preprocessing and ${esc(context.policy.model_id)} with ${context.features} selected inputs. WP3 applies saved ${esc(context.policy.calibration_method)} calibration')
s=s.replace("['Transaction input','Data validation','31 features','XGBoost Full','Platt calibration'","['Transaction input','Data validation',context.features+' selected features',context.policy.model_id,context.policy.calibration_method+' calibration'")
s=s.replace('Historical Test recall: 89.23%.','Historical Test recall: ${pct(m.Recall)}.')
s=s.replace('<strong>Platt scaling</strong>','<strong>${esc(context.policy.calibration_method)}</strong>')
s=s.replace('The per-card-history ablation retains two history-derived contextual ratios. No new training or model selection occurred.','The corrected NoBehavior ablation removes all 14 WP1 behavioral features and has 17 inputs. The earlier 19-feature variant is superseded and excluded from official comparisons. WP3.1 retrained only the affected condition, then selected calibration, decision policy and operational candidate on development data.')
s=s.replace('not to the Platt-calibrated probability','not to the calibrated probability').replace('XGBoost, Platt calibration, decision policy','XGBoost, saved calibration, decision policy')
s=s.replace('This demo workflow accepted 36 rows with 12 identical retries and five genuine review flags in the recorded test.','The demo contains 36 records; current scores and flags are computed with the WP3.1 release. Earlier demonstration counts belong to the historical release.')
s=s.replace('not a new model-selection exercise.','corrected WP3.1 feature groups; separate from operational selection.').replace('Original verified WP3','Verified WP3.1').replace('original benchmark labels.','historically observed benchmark labels.').replace('Historical alert budgets','Development alert budgets')
s=s.replace('Original WP3 experiments','WP3.1 corrected experiments').replace('original WP3 experiments','WP3.1 corrected experiments')
p.write_text(s,encoding='utf8')
p=A/'streamlit_app.py';s=p.read_text(encoding='utf8').replace('Original WP3 historical evaluation; synthetic Sparkov benchmark','WP3.1 frozen historical evaluation; synthetic Sparkov benchmark');p.write_text(s,encoding='utf8')
# Avoid conflating six disjoint Base attributes with the 17 static/current inputs used by R06.
p=A/'artifacts/wp3/reference/wp2/upstream_pipeline/Fraud_Intelligence_Data_Engineering_Final/src/pipeline.py';s=p.read_text(encoding='utf8').replace("'Base':_contract['groups']['static_current']","'Base':[f for f in _contract['groups']['static_current'] if f not in _contract['groups']['geographic']+_contract['groups']['temporal']]");p.write_text(s,encoding='utf8')
print('Updated only model/calibration/experiment text and history-context semantics; style and page navigation unchanged.')
