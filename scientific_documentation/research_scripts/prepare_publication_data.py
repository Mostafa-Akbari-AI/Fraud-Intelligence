"""Prepare genuine final curve/TreeSHAP data; no fitting or policy changes."""
from pathlib import Path
import sys,json,hashlib
import numpy as np,pandas as pd,xgboost as xgb
from sklearn.metrics import precision_recall_curve,roc_curve
from sklearn.calibration import calibration_curve
W=Path(__file__).resolve().parents[1];R=W.parent;A=W/'application';sys.path.insert(0,str(A));import backend as b
sys.path.insert(0,str(W/'scripts'));from select_model import apply
OUT=W/'research';DATA=R/'wp3/reference/wp2';y=pd.read_parquet(DATA/'prepared_data/y_test.parquet').is_fraud.to_numpy();q=np.load(OUT/'final_test_calibrated.npy');raw=np.load(OUT/'final_test_raw.npy');x=pd.read_parquet(DATA/'prepared_data/X_test.parquet');meta=pd.read_parquet(DATA/'upstream_pipeline/Fraud_Intelligence_Data_Engineering_Final/prepared_data/test_metadata.parquet');policy,cal=b.bindings();t=policy['threshold'];pr,re,_=precision_recall_curve(y,q,drop_intermediate=True);fpr,tpr,_=roc_curve(y,q);data={'precision':pr.tolist(),'recall':re.tolist(),'fpr':fpr.tolist(),'tpr':tpr.tolist(),'threshold':t,'model':policy['model_id'],'calibration':cal['method'],'reliability':[]}
for name,p in [('Raw',raw),(cal['method'],q)]:
 frac,mean=calibration_curve(y,p,n_bins=10,strategy='uniform');data['reliability'].append({'name':name,'mean':mean.tolist(),'fraction':frac.tolist()})
pred=q>=t;outcomes=np.where((y==1)&pred,'TP',np.where((y==0)&~pred,'TN',np.where(y==0,'FP','FN')));samples=[];local=[]
for outcome in ['TP','TN','FP','FN']:
 indices=np.flatnonzero(outcomes==outcome);samples.extend(pd.Series(indices).sample(min(30,len(indices)),random_state=42).tolist());local.append((outcome,int(indices[np.argmin(meta.trans_num.iloc[indices].to_numpy())])))
from explainability import contributions
names,vals,base,margin,error=contributions(x.iloc[samples]);weights=np.array([np.sum(outcomes==outcomes[i])/sum(outcomes[samples]==outcomes[i]) for i in samples]);importance=np.average(abs(vals),axis=0,weights=weights);data['shap']={'names':names,'contributions':vals.tolist(),'base':base.tolist(),'margin':margin.tolist(),'weighted_importance':importance.tolist(),'max_additivity_error':float(error.max()),'sample_count':len(samples),'sample_membership_sha256':hashlib.sha256('\n'.join(meta.trans_num.iloc[samples]).encode()).hexdigest(),'weighting':'Population outcome stratum count / sampled stratum count; beeswarm points unweighted','locals':[]}
for outcome,i in local:
 ns,vs,bs,ms,es=contributions(x.iloc[[i]]);data['shap']['locals'].append({'outcome':outcome,'contributions':vs[0].tolist(),'base':float(bs[0]),'margin':float(ms[0]),'additivity_error':float(es[0]),'raw_probability':float(raw[i]),'calibrated_probability':float(q[i])})
importance_table=pd.DataFrame({'feature':names,'mean_absolute_margin_shap':importance,'estimator':'Outcome-stratified 120-row sample with population weights'}).sort_values('mean_absolute_margin_shap',ascending=False);importance_table.to_csv(OUT/'shap_global_importance.csv',index=False);importance_table.to_csv(A/'artifacts/wp3/shap_global_importance.csv',index=False)
roles=json.loads((OUT/'roles.json').read_text(encoding='utf8'));ev=np.array(roles['candidate_selection']);selected=json.loads((OUT/'final_selection.json').read_text(encoding='utf8'))['selected'];pv=np.load(OUT/f'{selected}_calibrated_val.npy')[ev];yv=pd.read_parquet(DATA/'prepared_data/y_val.parquet').is_fraud.to_numpy()[ev];vm=pd.read_parquet(DATA/'upstream_pipeline/Fraud_Intelligence_Data_Engineering_Final/prepared_data/val_metadata.parquet').trans_num.to_numpy()[ev];order=np.lexsort((vm,-pv));budgets=[]
for budget in [.005,.01,.015,.02,.05]:
 k=int(np.floor(len(ev)*budget));tp=int(yv[order[:k]].sum());budgets.append({'split':'development_candidate_selection','budget':budget,'reviewed':k,'captured':tp,'precision':tp/k,'recall':tp/yv.sum(),'population':len(ev),'positives':int(yv.sum())})
pd.DataFrame(budgets).to_csv(OUT/'alert_budget_results.csv',index=False);pd.DataFrame(budgets).to_csv(A/'artifacts/wp3/alert_budget_results.csv',index=False);data['budgets']=budgets
(OUT/'publication_data.json').write_text(json.dumps(data,separators=(',',':')),encoding='utf8');print('Prepared exact curves, 120-row SHAP sample, four genuine waterfall cases and development review budgets.')
