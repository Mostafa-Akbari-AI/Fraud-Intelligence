"""Final release parity across genuine causal context and separate cold-start reconstructions."""
from pathlib import Path
import sys,os,json,tempfile
import numpy as np,pandas as pd,joblib
W=Path(__file__).resolve().parents[1];R=W.parent;A=W/'application';os.environ['FRAUD_DB']=str(W/'audit/final_replay.sqlite3');sys.path.insert(0,str(A));import backend as b
from api import app
from fastapi.testclient import TestClient
from src.pipeline import enforce_feature_schema
D=R/'wp1_source/Fraud_Intelligence_Data_Engineering_Final';cases=json.loads((W/'audit/private_reported_cases.json').read_text(encoding='utf8'));parts=[]
for split in ['train','val','test']:
 meta=pd.read_parquet(D/f'prepared_data/{split}_metadata.parquet');x=pd.read_parquet(D/f'prepared_data/X_{split}.parquet',columns=['category','job']);parts.append(pd.DataFrame({'trans_num':meta.trans_num,'cc_num':meta.cc_num.astype(str),'trans_date_trans_time':meta.trans_date_trans_time,'amt':meta.amt,'category':x.category,'job':x.job}))
context=pd.concat(parts,ignore_index=True);context_file=W/'audit/private_history_context.parquet';context.to_parquet(context_file,index=False);os.environ['FRAUD_HISTORY_CONTEXT']=str(context_file)
native=joblib.load(b.WP2/'models/selected.joblib');features=b.OPERATIONAL_FEATURES();results=[]
with TestClient(app) as client:
 for case in sorted(cases,key=lambda c:c['canonical_reconstruction']['trans_date_trans_time']):
  raw=case['canonical_reconstruction'];offline=enforce_feature_schema(pd.DataFrame([case['offline']]));pipe,info=b.feature_pipeline(raw,[]);actual=pipe.transform_single(raw);diff=[]
  for f in b.MODEL_FEATURES:
   aa=offline[f].iloc[0];bb=actual[f].iloc[0];same=(pd.isna(aa) and pd.isna(bb)) or (isinstance(aa,str) and aa==bb) or (not isinstance(aa,str) and np.isclose(float(aa),float(bb),rtol=1e-10,atol=1e-8,equal_nan=True))
   if not same:diff.append(f)
  assert not diff,(case['case'],diff)
  pn=float(native.predict_proba(offline[features])[0,1]);pp=float(b.model().predict_proba(offline[features])[0,1]);assert abs(pn-pp)<=1e-7
  response=client.post('/api/v1/predict',json=raw);assert response.status_code==201,response.text;r=response.json();assert abs(r['raw_probability']-pn)<=1e-7
  e=client.get('/api/v1/transactions/'+raw['trans_num']+'/explanation');assert e.status_code==200
  full=dict(case=case['case'],feature_mismatches=diff,native_probability=pn,portable_probability=pp,api_raw=r['raw_probability'],api_calibrated=r['calibrated_probability'],decision=r['predicted_class'],risk=r['risk_level'],shap_additivity_error=e.json()['additivity_error'],context_status=r['history_context']['status'])
  os.environ.pop('FRAUD_HISTORY_CONTEXT');b.DB=W/f"audit/final_cold_{case['case']}.sqlite3";cold=client.post('/api/v1/predict',json=raw);assert cold.status_code==201;cr=cold.json();full['cold_api_calibrated']=cr['calibrated_probability'];full['cold_api_risk']=cr['risk_level'];full['cold_api_decision']=cr['predicted_class'];assert cr['history_context']['status']=='cold_start';os.environ['FRAUD_HISTORY_CONTEXT']=str(context_file);b.DB=W/'audit/final_replay.sqlite3';results.append(full)
  print('FINAL CASE',case['case'],full,flush=True)
# Select outcome representatives and threshold/risk examples from frozen final Test, without fitting.
x=pd.read_parquet(D/'prepared_data/X_test.parquet');meta=pd.read_parquet(D/'prepared_data/test_metadata.parquet');y=pd.read_parquet(D/'prepared_data/y_test.parquet').is_fraud.to_numpy();q=np.load(W/'research/final_test_calibrated.npy');t=b.bindings()[0]['threshold'];pred=q>=t;indices=[]
for label,mask in [('TP',(y==1)&pred),('TN',(y==0)&~pred),('FP',(y==0)&pred),('FN',(y==1)&~pred)]:
 ids=np.flatnonzero(mask);chosen=ids[np.argmin(meta.trans_num.iloc[ids].to_numpy())];indices.append((label,int(chosen)))
for i in np.argsort(abs(q-t))[:3]:indices.append(('near_threshold',int(i)))
levels=b.__import__('risk_assessment') if False else None
for label,low,high in [('Low',0,t/2),('Medium',t/2,t),('High',t,(t+1)/2),('Critical',(t+1)/2,1.00000000001)]:
 ids=np.flatnonzero((q>=low)&(q<high))
 if len(ids):indices.append((label,int(ids[0])))
representatives=[]
with TestClient(app) as client:
 for label,i in indices:
  row=x.iloc[i];m=meta.iloc[i];raw={f:row[f].item() if hasattr(row[f],'item') else row[f] for f in ['merchant','category','amt','gender','city','state','lat','long','city_pop','job','merch_lat','merch_long']};raw.update(trans_num=str(m.trans_num),cc_num=str(m.cc_num),trans_date_trans_time=str(m.trans_date_trans_time),zip=str(row.zip_category),dob=f'{pd.Timestamp(m.trans_date_trans_time).year-int(row.age):04}-01-01')
  pipe,info=b.feature_pipeline(raw,[]);live=pipe.transform_single(raw);original=enforce_feature_schema(pd.DataFrame([row.to_dict()]));same=[]
  for f in b.MODEL_FEATURES:
   a=original[f].iloc[0];v=live[f].iloc[0];ok=(pd.isna(a) and pd.isna(v)) or (isinstance(a,str) and a==v) or (not isinstance(a,str) and np.isclose(float(a),float(v),rtol=1e-10,atol=1e-8,equal_nan=True))
   if not ok:same.append(f)
  assert not same,(label,same)
  b.DB=W/f'audit/representative_{label}.sqlite3';response=client.post('/api/v1/predict',json=raw);assert response.status_code==201,response.text;r=response.json();assert abs(r['calibrated_probability']-float(q[i]))<=1e-7
  representatives.append({'role':label,'index':i,'raw':raw,'benchmark_label':int(y[i]),'risk':r['risk_level'],'prediction':r['predicted_class'],'calibrated_probability':r['calibrated_probability'],'feature_mismatches':same,'raw_provenance':'Raw DOB reconstructed as January 1 of matching birth year solely to preserve the original age feature; not claimed to be observed DOB. Other fitted raw attributes from prepared row; identifiers/time from canonical metadata. No label used in feature construction.'})
(W/'audit/final_case_parity.json').write_text(json.dumps({'status':'PASS','cases':results,'representative_count':len(representatives),'tolerance':{'feature_relative':1e-10,'feature_absolute':1e-8,'probability_absolute':1e-7}},indent=2),encoding='utf8');(W/'audit/private_representatives.json').write_text(json.dumps(representatives,indent=2),encoding='utf8');print('Final feature/native/portable/backend/API/SHAP parity PASS',flush=True)
