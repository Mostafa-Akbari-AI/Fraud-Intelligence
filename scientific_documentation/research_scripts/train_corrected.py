"""WP3.1 controlled correction. Test data is never read by this script."""
from pathlib import Path
import json,hashlib,time,ast,struct,sys
import numpy as np,pandas as pd,joblib
from importlib.metadata import version
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder
from xgboost import XGBClassifier
W=Path(__file__).resolve().parents[1];R=W.parent;OLD=R/'wp3';DATA=OLD/'reference/wp2';OUT=W/'research';OUT.mkdir(exist_ok=True)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def js(p):return json.loads(p.read_text(encoding='utf-8-sig'))
# Use exactly the recorded semantic fingerprint algorithm without importing modules that write files.
src=(DATA/'dataset_validation.py').read_text(encoding='utf8');node=next(n for n in ast.parse(src).body if isinstance(n,ast.FunctionDef) and n.name=='fingerprint');exec(compile(ast.Module(body=[node],type_ignores=[]),'<verified semantic fingerprint>','exec'))
config=js(W/'feature_groups.json');x=pd.read_parquet(DATA/'prepared_data/X_train.parquet');y=pd.read_parquet(DATA/'prepared_data/y_train.parquet').is_fraud;v=pd.read_parquet(DATA/'prepared_data/X_val.parquet');yv=pd.read_parquet(DATA/'prepared_data/y_val.parquet').is_fraud;meta=pd.read_parquet(DATA/'upstream_pipeline/Fraud_Intelligence_Data_Engineering_Final/prepared_data/val_metadata.parquet');order=np.argsort(meta.trans_date_trans_time.to_numpy(),kind='stable');a=len(v)//3;b=2*len(v)//3
params=js(DATA/'best_params.json');params.update(objective='binary:logistic',eval_metric='aucpr',early_stopping_rounds=60,tree_method='hist',n_jobs=4)
# Prespecified before obtaining corrected outputs; development roles follow the shared stopping third.
remaining=order[a:];chunks=np.array_split(remaining,4);roles=dict(stopping=order[:a].tolist(),calibration_fit=chunks[0].tolist(),calibration_selection=chunks[1].tolist(),threshold_selection=chunks[2].tolist(),candidate_selection=chunks[3].tolist(),r07_threshold=order[a:b].tolist(),r07_evaluation=order[b:].tolist())
protocol={'version':'WP3.1','cost':'8*FN+FP','cost_units':'hypothetical','recall_target':.90,'threshold_rule':'Among unique score cutoffs satisfying recall >= .90 on threshold_selection, minimize 8FN+FP; ties prefer higher threshold; operator >=','calibration_rule':'Fit identity/Platt/isotonic on calibration_fit; select smallest Brier on calibration_selection, ties identity then Platt then isotonic; no refit','candidate_rule':'Among candidates with recall >= .90 on candidate_selection, minimize cost; tie fewer features, then greater AP. If none meets target, report failure of target and prefer highest recall, then minimum cost; no selection-population threshold retuning.','uncertainty':'Paired seven-day moving-block bootstrap, 500 replicates, seed 42, percentile 95% intervals; descriptive four chronological selection slices; a single historical development population does not establish universal superiority.','candidates':['Full','NoGeo','NoTemporal','NoBehavior'],'roles':{k:{'rows':len(z),'positive_labels':int(yv.iloc[z].sum()),'first':str(meta.trans_date_trans_time.iloc[z].min()),'last':str(meta.trans_date_trans_time.iloc[z].max()),'index_sha256':hashlib.sha256(np.asarray(z,dtype='<i8').tobytes()).hexdigest()} for k,z in roles.items()},'historical_qualifications':'Hyperparameters previously used broader Validation; development and historical Test previously observed; no pristine external holdout claim.','historical_test_not_used_for_selection':True,'params':params}
(W/'research/selection_protocol.json').write_text(json.dumps(protocol,indent=2),encoding='utf8');(OUT/'roles.json').write_text(json.dumps(roles),encoding='utf8')
# Reconstruct training/stopping/membership identity before any model reuse.
trainmeta=pd.read_parquet(DATA/'upstream_pipeline/Fraud_Intelligence_Data_Engineering_Final/prepared_data/train_metadata.parquet');cantrain=pd.DataFrame({'transaction_id':trainmeta.trans_num,'amount':trainmeta.amt,'y_true':y});canval=pd.DataFrame({'transaction_id':meta.trans_num,'amount':meta.amt,'y_true':yv})
dataid={'train':fingerprint(x),'labels':fingerprint(y.to_frame()),'validation':fingerprint(v.iloc[order[:a]]),'validation_labels':fingerprint(yv.iloc[order[:a]].to_frame()),'membership':fingerprint(cantrain),'validation_membership':fingerprint(canval.iloc[order[:a]])}
md=js(DATA/'model_metadata.json');reuse=[]
for name,stem in [('Full','full'),('NoGeo','no_geographic'),('NoTemporal','no_temporal')]:
 record=js(OLD/f'experimental_models/{stem}.json');identity=record['identity'];source=OLD/f'experimental_models/{stem}.joblib';expected=config['variants'][name]['features']
 assert identity['data']==dataid,(name,'data mismatch');assert identity['ordered_features']==expected;assert identity['hyperparameters']==params;assert identity['implementation_sha256']==sha(OLD/'ablation_study.py');assert sha(source)==record['model_sha256'];assert all(version(k)==val for k,val in identity['versions'].items()),(name,'version mismatch')
 model=joblib.load(source);assert list(model.feature_names_in_)==expected;assert int(model.named_steps['classifier'].best_iteration)==record['best_iteration'];assert hashlib.sha256(joblib.hash(model.named_steps['preprocessor']).encode()).hexdigest()==record['fitted_preprocessing_sha256']
 pred=model.predict_proba(v[expected])[:,1];saved=np.load(OLD/f'experimental_models/{stem}_val.npy');assert np.array_equal(pred,saved),(name,'prediction mismatch')
 np.save(OUT/f'{name}_val.npy',pred);reuse.append({'candidate':name,'action':'REUSED','source':str(source),'model_sha256':sha(source),'source_prediction_sha256':sha(OLD/f'experimental_models/{stem}_val.npy'),'schema_dtypes':{f:str(x[f].dtype) for f in expected},'best_iteration':record['best_iteration'],'training_seconds':record['training_seconds'],'checks':'data/stopping/membership fingerprints; ordered schema; parameters; versions; training source hash; fitted preprocessor hash; full Validation prediction vector exact match'})
 print('REUSE VERIFIED',name,flush=True)
(OUT/'reuse_validation.json').write_text(json.dumps(reuse,indent=2),encoding='utf8')
features=config['variants']['NoBehavior']['features'];assert len(features)==17 and not set(features)&set(config['groups']['behavioral'])
num=[f for f in features if f in md['numeric_features']];cat=[f for f in features if f in md['categorical_features']]
identity={'data':dataid,'ordered_features':features,'dtypes':{f:str(x[f].dtype) for f in features},'params':params,'source_sha256':sha(Path(__file__)),'feature_group_sha256':sha(W/'feature_groups.json'),'versions':{k:version(k) for k in ['numpy','pandas','scikit-learn','xgboost','joblib']}}
out=OUT/'NoBehavior.joblib';recordpath=OUT/'NoBehavior.json'
if out.exists() and recordpath.exists() and js(recordpath)['identity']==identity and sha(out)==js(recordpath)['model_sha256']:
 print('Reusing completed corrected training with exact identity',flush=True);model=joblib.load(out)
else:
 pre=ColumnTransformer([('numeric',SimpleImputer(strategy='median'),num),('categorical',Pipeline([('imputer',SimpleImputer(strategy='constant',fill_value='__MISSING__')),('encoder',OneHotEncoder(handle_unknown='ignore',dtype=np.float32))]),cat)],sparse_threshold=1.)
 started=time.perf_counter();tr=pre.fit_transform(x[features]);va=pre.transform(v.iloc[order[:a]][features]);clf=XGBClassifier(**params);print('TRAINING CORRECTED NoBehavior17',tr.shape,'versions',identity['versions'],flush=True);clf.fit(tr,y,eval_set=[(va,yv.iloc[order[:a]])],verbose=100);model=Pipeline([('preprocessor',pre),('classifier',clf)]);elapsed=time.perf_counter()-started;joblib.dump(model,out)
 record={'identity':identity,'model_sha256':sha(out),'best_iteration':int(clf.best_iteration),'training_seconds':elapsed,'fitted_preprocessing_sha256':hashlib.sha256(joblib.hash(pre).encode()).hexdigest()};recordpath.write_text(json.dumps(record,indent=2),encoding='utf8')
np.save(OUT/'NoBehavior_val.npy',model.predict_proba(v[features])[:,1]);assert len(model.feature_names_in_)==17
print('CORRECTED TRAINING COMPLETE',json.dumps(js(recordpath),indent=2),flush=True)
