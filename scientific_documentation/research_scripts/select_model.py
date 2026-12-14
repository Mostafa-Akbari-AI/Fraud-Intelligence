"""Development-only model/calibration selection. Historical Test is inaccessible here."""
from pathlib import Path
import json,hashlib,time
import numpy as np,pandas as pd,joblib
from scipy.special import expit,logit
from sklearn.linear_model import LogisticRegression
from sklearn.isotonic import IsotonicRegression
from sklearn.metrics import average_precision_score,roc_auc_score,confusion_matrix,precision_score,recall_score,f1_score,accuracy_score,balanced_accuracy_score,brier_score_loss,log_loss,matthews_corrcoef
W=Path(__file__).resolve().parents[1];R=W.parent;OUT=W/'research';BASE=R/'wp3/reference/wp2'
def js(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def apply(p,c):
 if c['method']=='identity':return np.asarray(p,dtype=float)
 if c['method']=='platt':return expit(c['coefficient']*logit(np.clip(p,1e-12,1-1e-12))+c['intercept'])
 return np.interp(p,c['x'],c['y'])
def ece(y,p):
 b=np.minimum((np.asarray(p)*10).astype(int),9);return float(sum(np.mean(b==i)*abs(np.mean(np.asarray(y)[b==i])-np.mean(np.asarray(p)[b==i])) for i in range(10) if np.any(b==i)))
def metrics(y,p,t):
 y=np.asarray(y);p=np.asarray(p);pred=p>=t;tn,fp,fn,tp=map(int,confusion_matrix(y,pred,labels=[0,1]).ravel());n=len(y)
 return dict(AP=float(average_precision_score(y,p)),ROC_AUC=float(roc_auc_score(y,p)),Accuracy=float(accuracy_score(y,pred)),Balanced_Accuracy=float(balanced_accuracy_score(y,pred)),Precision=float(precision_score(y,pred,zero_division=0)),Recall=float(recall_score(y,pred)),F1=float(f1_score(y,pred)),Specificity=tn/(tn+fp),MCC=float(matthews_corrcoef(y,pred)),Brier=float(brier_score_loss(y,p)),Log_Loss=float(log_loss(y,p,labels=[0,1])),ECE=ece(y,p),TN=tn,FP=fp,FN=fn,TP=tp,Cost=8*fn+fp,Alerts=tp+fp,Alert_Rate=(tp+fp)/n,Population=n,threshold=float(t))
def sweep(y,p):
 y=np.asarray(y);p=np.asarray(p);order=np.argsort(-p,kind='stable');s=p[order];ends=np.r_[np.flatnonzero(s[:-1]!=s[1:]),len(s)-1];tp=np.r_[0,np.cumsum(y[order])[ends]].astype(int);alerts=np.r_[0,ends+1];fp=alerts-tp;fn=y.sum()-tp;return pd.DataFrame(dict(threshold=np.r_[np.nextafter(s[0],np.inf),s[ends]],Recall=tp/y.sum(),Cost=8*fn+fp,TP=tp,FP=fp,FN=fn))
def threshold(y,p,constrained=True):
 d=sweep(y,p)
 if constrained:d=d[d.Recall>=.9]
 return float(d.sort_values(['Cost','threshold'],ascending=[True,False]).iloc[0].threshold)
def main():
 assert (OUT/'NoBehavior_val.npy').exists(),'Corrected training must complete first'
 roles=js(OUT/'roles.json');y=pd.read_parquet(BASE/'prepared_data/y_val.parquet').is_fraud.to_numpy();meta=pd.read_parquet(BASE/'upstream_pipeline/Fraud_Intelligence_Data_Engineering_Final/prepared_data/val_metadata.parquet');groups=js(W/'feature_groups.json');rows=[];calrows=[];abl=[];innov=[];frozen={}
 for name in ['Full','NoGeo','NoTemporal','NoBehavior']:
  raw=np.load(OUT/f'{name}_val.npy').astype(float);fit=np.array(roles['calibration_fit']);sel=np.array(roles['calibration_selection']);tune=np.array(roles['threshold_selection']);evaluate=np.array(roles['candidate_selection'])
  lr=LogisticRegression(C=1e6,solver='lbfgs',max_iter=1000,random_state=42).fit(logit(np.clip(raw[fit],1e-12,1-1e-12)).reshape(-1,1),y[fit]);iso=IsotonicRegression(out_of_bounds='clip').fit(raw[fit],y[fit]);candidates=[{'method':'identity'},{'method':'platt','coefficient':float(lr.coef_[0,0]),'intercept':float(lr.intercept_[0])},{'method':'isotonic','x':iso.X_thresholds_.tolist(),'y':iso.y_thresholds_.tolist()}]
  scored=[]
  for c in candidates:
   q=apply(raw,c);m=metrics(y[sel],q[sel],.5);calrows.append(dict(model=name,method=c['method'],population='calibration_selection',**m));scored.append((m['Brier'],['identity','platt','isotonic'].index(c['method']),c))
  c=min(scored,key=lambda x:(x[0],x[1]))[2];q=apply(raw,c);t=threshold(y[tune],q[tune]);m=metrics(y[evaluate],q[evaluate],t);row=dict(model=name,feature_count=groups['variants'][name]['count'],calibration=c['method'],**m);rows.append(row);frozen[name]={'calibrator':c,'threshold':t,'selection_metrics':m,'feature_count':row['feature_count']};np.save(OUT/f'{name}_calibrated_val.npy',q);(OUT/f'{name}_calibration_candidates.json').write_text(json.dumps(candidates,indent=2),encoding='utf8');sweep(y[tune],q[tune]).to_csv(OUT/f'{name}_threshold_curve.csv',index=False)
  rt=np.array(roles['r07_threshold']);re=np.array(roles['r07_evaluation']);at=threshold(y[rt],raw[rt],constrained=False);am=metrics(y[re],raw[re],at)
  record=js(OUT/'NoBehavior.json') if name=='NoBehavior' else next(r for r in js(OUT/'reuse_validation.json') if r['candidate']==name);abl.append(dict(model=name,protocol='controlled-v1-corrected',feature_count=groups['variants'][name]['count'],features=json.dumps(groups['variants'][name]['features']),training_seconds=record['training_seconds'],best_iteration=record['best_iteration'],**am))
  if name in ['Full','NoBehavior']:
   for optimized,it in [(False,.5),(True,at)]:innov.append(dict(state=('Base17' if name=='NoBehavior' else 'Full31')+(' cost selected' if optimized else ' fixed 0.5'),feature_model=name,feature_count=groups['variants'][name]['count'],**metrics(y[re],raw[re],it)))
 feasible=[r for r in rows if r['Recall']>=.9]
 chosen=sorted(feasible,key=lambda r:(r['Cost'],r['feature_count'],-r['AP']))[0] if feasible else sorted(rows,key=lambda r:(-r['Recall'],r['Cost'],r['feature_count']))[0]
 selected=chosen['model'];selection={'selected':selected,'recall_target_met':bool(feasible),'reason':'Prespecified development-only constrained cost rule; statistical uncertainty reported separately; no historical Test read','candidates':frozen,'selection_protocol_sha256':sha(OUT/'selection_protocol.json'),'selection_source_sha256':sha(Path(__file__)),'status':'FROZEN_BEFORE_HISTORICAL_TEST_EVALUATION'}
 # Paired moving seven-day block bootstrap on identical candidate-selection rows.
 ev=np.array(roles['candidate_selection']);times=pd.to_datetime(meta.trans_date_trans_time.iloc[ev]);days=times.dt.floor('D').to_numpy();unique=np.unique(days);rng=np.random.default_rng(42);boot=[]
 for iteration in range(500):
  draw=[]
  while len(draw)<len(unique):
   start=int(rng.integers(0,len(unique)));draw.extend(list(unique[(start+np.arange(7))%len(unique)]))
  inds=np.concatenate([np.flatnonzero(days==day) for day in draw[:len(unique)]])
  yy=y[ev][inds]
  if len(np.unique(yy))<2:continue
  rr={}
  for n in ['Full','NoGeo']:
   qq=np.load(OUT/f'{n}_calibrated_val.npy',mmap_mode='r')[ev][inds];z=frozen[n];rr[n]=metrics(yy,qq,z['threshold'])
  boot.append({k:rr['NoGeo'][k]-rr['Full'][k] for k in ['AP','Recall','Precision','F1','Cost','Alert_Rate']})
 intervals={k:{'difference':'NoGeo minus Full','lower_95':float(np.quantile([r[k] for r in boot],.025)),'upper_95':float(np.quantile([r[k] for r in boot],.975))} for k in boot[0]};selection['paired_block_bootstrap']={'replicates':len(boot),'block_days':7,'seed':42,'intervals':intervals,'interpretation':'Descriptive dependent-data uncertainty on historical development; not independent prospective proof'}
 slices=[]
 for ids in np.array_split(ev,4):
  for name in frozen:slices.append(dict(model=name,first=str(meta.trans_date_trans_time.iloc[ids].min()),last=str(meta.trans_date_trans_time.iloc[ids].max()),**metrics(y[ids],np.load(OUT/f'{name}_calibrated_val.npy',mmap_mode='r')[ids],frozen[name]['threshold'])))
 pd.DataFrame(rows).to_csv(OUT/'operational_candidate_comparison.csv',index=False);pd.DataFrame(calrows).to_csv(OUT/'calibration_comparison.csv',index=False);pd.DataFrame(abl).to_csv(OUT/'ablation_results.csv',index=False);pd.DataFrame(innov).to_csv(OUT/'innovation_results.csv',index=False);pd.DataFrame(slices).to_csv(OUT/'temporal_robustness.csv',index=False);(OUT/'final_selection.json').write_text(json.dumps(selection,indent=2),encoding='utf8');print(json.dumps(selection,indent=2),flush=True)
if __name__=='__main__':main()
