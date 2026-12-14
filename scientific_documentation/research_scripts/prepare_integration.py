"""Targeted integration changes; retain Avisa's styles, structure and navigation."""
from pathlib import Path
import json,shutil
W=Path(__file__).resolve().parents[1];A=W/'application';P=A/'artifacts/wp3/reference/wp2'
# There is one active model binding; historical 19-feature artifacts remain outside application.
p=P/'model_loader.py';s=p.read_text(encoding='utf8').replace("VARIANTS={'full':'model_metadata.json','no_behavior':'model_metadata_no_behavior.json'}","VARIANTS={'operational':'model_metadata.json'}").replace("variant='full'","variant='operational'")
s=s.replace("if meta['feature_count']!=len(c['features'])", "contract=json.loads((ROOT.parents[3]/'feature_groups.json').read_text(encoding='utf8'));candidate=meta['candidate'];expected=contract['variants'][candidate]['features']\n if c['features']!=expected:raise ValueError('Authoritative feature group mismatch')\n if meta['feature_count']!=len(c['features'])")
p.write_text(s,encoding='utf8')
p=P/'predict.py';s=p.read_text(encoding='utf8').replace("variant='full'","variant='operational'").replace("choices=['full','no_behavior'],default='full'","choices=['operational'],default='operational'");p.write_text(s,encoding='utf8')
# Full 31-feature engineering stays intact; explicit selection applies at the fitted-model boundary.
p=A/'artifacts/wp3/risk_assessment.py';s=p.read_text(encoding='utf8').replace("p=predict_proba_dataframe(processed_features.drop(columns='transaction_id'),model=model())","p=predict_proba_dataframe(processed_features.loc[:,model().config['features']],model=model())")
p.write_text(s,encoding='utf8')
p=A/'artifacts/wp3/explainability.py';s=p.read_text(encoding='utf8').replace("checked=validate_features(features)","checked=validate_features(features.loc[:,m.config['features']])")
p.write_text(s,encoding='utf8')
p=A/'backend.py';s=p.read_text(encoding='utf8')
s=s.replace("DB=Path(os.environ.get", "OPERATIONAL_FEATURES=lambda: model().config['features']\nDB=Path(os.environ.get",1)
s=s.replace("  pipe=FraudFeaturePipeline().fit_history(pd.DataFrame(history))", "  pipe,context_info=feature_pipeline(raw,history)")
s=s.replace("  if not history:result['warnings'].append('Cold start: no stored history; missing baselines use frozen model imputation')", "  result['history_context']=context_info\n  result['warnings'].append(context_info['message'])")
s=s.replace("model='XGBoost Full'","model=bindings()[0]['model_id']")
# The immutable result hash prevents returning an earlier model's assessment as current.
s=s.replace("   result=json.loads(old[1]);result['identical_retry']=True", "   result=json.loads(old[1])\n   if result.get('model_identity')!=bindings()[0]['model_sha256']:raise FileExistsError('Stored assessment belongs to an earlier model release; use a new isolated database or explicit migration')\n   result['identical_retry']=True")
insert='''\ndef feature_pipeline(raw,history):
 """Use genuine optional history context; never infer context coverage from a fraud label."""
 from src.behavioral_features import TransactionHistoryState
 context_file=os.environ.get('FRAUD_HISTORY_CONTEXT')
 context=pd.DataFrame()
 if context_file:
  path=Path(context_file)
  context=pd.read_parquet(path) if path.suffix=='.parquet' else pd.read_csv(path,dtype={'cc_num':str,'trans_num':str})
  needed=['trans_num','cc_num','trans_date_trans_time','amt','category','job']
  if set(context.columns)!=set(needed):raise ValueError('History context must contain exactly six causal ledger columns, without labels')
  context=context[needed].copy();context['trans_date_trans_time']=pd.to_datetime(context.trans_date_trans_time,errors='raise')
  if context.trans_date_trans_time.dt.tz is not None:raise ValueError('History context must use dataset naive wall clock')
  if context.trans_num.duplicated().any():raise ValueError('Duplicate IDs in history context')
  if not context.cc_num.map(lambda v:isinstance(v,str) and v.isdigit()).all():raise ValueError('History card identifiers must preserve digit strings')
  if not context['amt'].map(lambda x:__import__('math').isfinite(float(x)) and float(x)>=0).all():raise ValueError('Invalid history amount')
  context=context[context.trans_date_trans_time<pd.Timestamp(raw['trans_date_trans_time'])]
 stored=pd.DataFrame(history)
 if len(stored):
  stored=stored[['trans_num','cc_num','trans_date_trans_time','amt','category','job']].copy();stored['trans_date_trans_time']=pd.to_datetime(stored.trans_date_trans_time)
  if len(context):
   overlap=context.merge(stored,on='trans_num',suffixes=('_context','_stored'))
   for name in ['cc_num','trans_date_trans_time','amt','category','job']:
    if len(overlap) and not (overlap[name+'_context']==overlap[name+'_stored']).all():raise ValueError('Conflicting history context and stored record')
  context=pd.concat([context,stored],ignore_index=True).drop_duplicates('trans_num')
 if len(context):context=context[context.trans_date_trans_time<pd.Timestamp(raw['trans_date_trans_time'])]
 rows=len(context);card_rows=int((context.cc_num==raw['cc_num']).sum()) if rows else 0
 status='cold_start' if rows==0 else 'provided_history_context' if context_file else 'partial_local_history'
 message=('Cold start: no preceding transactions are available. History-derived inputs use the saved missing-value handling; this is not a replay of the original dataset context.' if not rows else 'Historical context is limited to the supplied/stored preceding records; completeness is not guaranteed. Missing card or group baselines use saved preprocessing.')
 state=TransactionHistoryState().ingest_dataframe(context)
 return FraudFeaturePipeline(state),{'status':status,'prior_records':rows,'prior_card_records':card_rows,'coverage_verified':False,'message':message}
'''
s=s.replace('\ndef analyze(raw):',insert+'\ndef analyze(raw):');p.write_text(s,encoding='utf8')
p=A/'ui_service.py';s=p.read_text(encoding='utf8').replace("'features':len(b.MODEL_FEATURES)","'features':len(b.OPERATIONAL_FEATURES())").replace("'version':'2.0.0-ui.1'","'version':'3.1.0-corrective'");p.write_text(s,encoding='utf8')
p=A/'api.py';s=p.read_text(encoding='utf8').replace("'model':'XGBoost Full'","'model':b.bindings()[0]['model_id']").replace("'features':b.MODEL_FEATURES","'features':b.OPERATIONAL_FEATURES(),'engineered_features':b.MODEL_FEATURES");p.write_text(s,encoding='utf8')
# Bind the application-side WP1 grouping directly to the single authoritative release contract.
p=P/'upstream_pipeline/Fraud_Intelligence_Data_Engineering_Final/src/pipeline.py';s=p.read_text(encoding='utf8');s+='''\n# WP3.1 release contract is shared with model loading and research, while original WP1 sources remain unchanged.\n_contract_file=next((parent/'feature_groups.json' for parent in Path(__file__).resolve().parents if (parent/'feature_groups.json').is_file()),None)\nif _contract_file is not None:\n import json as _contract_json\n _contract=_contract_json.loads(_contract_file.read_text(encoding='utf8'))\n if MODEL_FEATURES!=_contract['groups']['full'] or BEHAVIORAL_FEATURES!=_contract['groups']['behavioral']:raise ValueError('WP1 release feature contract mismatch')\n ABLATION_GROUPS={'Base':_contract['groups']['static_current'],'Temporal':_contract['groups']['temporal'],'Geographic':_contract['groups']['geographic'],'Behavioral':_contract['groups']['behavioral']}\n''';p.write_text(s,encoding='utf8')
shutil.copyfile(W/'feature_groups.json',A/'feature_groups.json')
print('Targeted backend/schema bindings prepared; original frontend files untouched.')
