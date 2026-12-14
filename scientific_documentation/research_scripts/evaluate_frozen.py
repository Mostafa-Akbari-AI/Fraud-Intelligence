"""Frozen release evaluation. No fitting, calibration choice or threshold selection."""
from pathlib import Path
import sys,json,time,hashlib,importlib.util
import numpy as np,pandas as pd,joblib
from scipy.special import expit,logit
W=Path(__file__).resolve().parents[1];R=W.parent;OUT=W/'research';A=W/'application';P=A/'artifacts/wp3/reference/wp2';sys.path.insert(0,str(W/'scripts'))
from select_model import metrics,apply
from sklearn.metrics import average_precision_score,roc_auc_score

def js(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 freeze=js(OUT/'operational_freeze.json');assert freeze['status']=='FROZEN';selection=js(OUT/'final_selection.json');md=js(P/'model_metadata.json');cal=js(A/'artifacts/wp3/calibrator.json');policy=js(A/'artifacts/wp3/decision_policy.json');assert sha(OUT/'final_selection.json')==freeze['selection_sha256']
 spec=importlib.util.spec_from_file_location('portable_eval',P/'portable_runtime.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);model=m.PortableModel(P/md['model_file'],js(P/md['preprocessing_file']));native=joblib.load(P/'models/selected.joblib')
 # First access to full historical Test by the final operational-selection workflow occurs after freeze.
 DATA=R/'wp3/reference/wp2';x=pd.read_parquet(DATA/'prepared_data/X_test.parquet');y=pd.read_parquet(DATA/'prepared_data/y_test.parquet').is_fraud.to_numpy();meta=pd.read_parquet(DATA/'upstream_pipeline/Fraud_Intelligence_Data_Engineering_Final/prepared_data/test_metadata.parquet');p=model.predict_proba(x[md['features']])[:,1];pn=native.predict_proba(x[md['features']])[:,1];assert np.array_equal(p,pn);q=apply(p,cal);result=metrics(y,q,policy['threshold']);np.save(OUT/'final_test_raw.npy',p);np.save(OUT/'final_test_calibrated.npy',q)
 rows=[dict(split='historical_test',domain='calibrated',model=md['model_name'],**result)]
 roles=js(OUT/'roles.json');yv=pd.read_parquet(DATA/'prepared_data/y_val.parquet').is_fraud.to_numpy();pv=np.load(OUT/f"{selection['selected']}_calibrated_val.npy");ev=np.array(roles['candidate_selection']);rows.append(dict(split='development_selection',domain='calibrated',model=md['model_name'],**metrics(yv[ev],pv[ev],policy['threshold'])))
 pd.DataFrame(rows).to_csv(OUT/'evaluation_metrics.csv',index=False);pd.DataFrame(rows).to_csv(A/'artifacts/wp3/evaluation_metrics.csv',index=False)
 # Comparable previous release uses the same canonical labels/population, only after final freeze.
 oldraw=np.load(R/'wp2/native_reference/full_test.npy').astype(float);oldcal=js(R/'Fraud_Intelligence_UI_Final/artifacts/wp3/calibrator.json');oldpolicy=js(R/'Fraud_Intelligence_UI_Final/artifacts/wp3/decision_policy.json');old=metrics(y,apply(oldraw,oldcal),oldpolicy['threshold']);comparison={'population':len(y),'same_labels':True,'previous':old,'corrective':result,'selection_note':'Post-freeze descriptive Test comparison only; not a model-selection input'}
 # Seven-day moving-block bootstrap on frozen Test; predictions and threshold remain fixed.
 dates=pd.to_datetime(meta.trans_date_trans_time).dt.floor('D').to_numpy();unique=np.unique(dates);rng=np.random.default_rng(42);boot=[]
 for iteration in range(200):
  draw=[]
  while len(draw)<len(unique):
   start=int(rng.integers(0,len(unique)));draw.extend(list(unique[(start+np.arange(7))%len(unique)]))
  ids=np.concatenate([np.flatnonzero(dates==day) for day in draw[:len(unique)]]);yy=y[ids]
  if len(np.unique(yy))<2:continue
  mm=metrics(yy,q[ids],policy['threshold']);boot.append(mm)
 ci={k:{'lower_95':float(np.quantile([r[k] for r in boot],.025)),'upper_95':float(np.quantile([r[k] for r in boot],.975))} for k in ['AP','ROC_AUC','Accuracy','Balanced_Accuracy','Precision','Recall','F1','Specificity','MCC','Cost','Alert_Rate','Brier','Log_Loss','ECE']}
 # Native and portable timing is local single-process CPU wall time; do not imply production throughput.
 latency=[]
 allrows=pd.read_parquet(DATA/'prepared_data/X_val.parquet')
 for name in ['Full','NoGeo','NoTemporal','NoBehavior']:
  stem={'Full':'full','NoGeo':'no_geographic','NoTemporal':'no_temporal'}.get(name);path=OUT/'NoBehavior.joblib' if name=='NoBehavior' else R/f'wp3/experimental_models/{stem}.joblib';n=joblib.load(path);f=allrows.loc[:99,list(n.feature_names_in_)];n.predict_proba(f);times=[]
  for _ in range(20):
   start=time.perf_counter();n.predict_proba(f);times.append(time.perf_counter()-start)
  latency.append({'model':name,'rows_per_batch':len(f),'repeats':20,'batch_median_ms':float(np.median(times)*1000),'batch_p95_ms':float(np.quantile(times,.95)*1000),'per_row_amortized_median_ms':float(np.median(times)*1000/len(f)),'scope':'Local CPU native pipeline inference including preprocessing; not service latency'})
 pd.DataFrame(latency).to_csv(OUT/'inference_latency.csv',index=False)
 (OUT/'historical_test_evaluation.json').write_text(json.dumps({'status':'PASS','freeze':freeze,'metrics':result,'native_portable_parity':{'rows':len(y),'mismatches':int(np.count_nonzero(p!=pn)),'max_abs_error':float(np.max(abs(p-pn)))},'confidence_intervals':{'method':'200 moving seven-day block bootstrap replicates, seed42, percentile95%; fixed model/calibration/threshold; descriptive historically observed synthetic Test','replicates':len(boot),'values':ci},'previous_release_comparison':comparison,'raw_score_sha256':sha(OUT/'final_test_raw.npy'),'calibrated_score_sha256':sha(OUT/'final_test_calibrated.npy'),'test_sha256':sha(DATA/'prepared_data/X_test.parquet'),'test_labels_sha256':sha(DATA/'prepared_data/y_test.parquet')},indent=2),encoding='utf8');print(json.dumps(result,indent=2),flush=True)
if __name__=='__main__':main()
