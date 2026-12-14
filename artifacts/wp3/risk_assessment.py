import time
import numpy as np,pandas as pd
from functools import lru_cache
from context import ROOT,WP2,read,sha
from model_loader import load_model,load_metadata
from predict import predict_proba_dataframe,validate_ids
from calibration import apply_calibration

def bindings():
 policy=read('decision_policy.json');meta=load_metadata();cal=read('calibrator.json')
 if policy['model_sha256']!=meta['model_sha256'] or cal['model_sha256']!=meta['model_sha256'] or policy['preprocessing_sha256']!=meta['preprocessing_sha256'] or cal['preprocessing_sha256']!=meta['preprocessing_sha256'] or sha(ROOT/'calibrator.json')!=policy['calibration_sha256']:raise ValueError('Model/calibrator/policy fingerprint mismatch')
 if policy['positive_class']!=1 or policy['operator']!='>=' or policy['score_domain']!='calibrated_probability':raise ValueError('Unsupported policy semantics')
 if sha(ROOT/'decision_policy.json')!=read('evaluation_metadata.json')['policy_sha256']:raise ValueError('Decision policy fingerprint mismatch')
 levels=read('risk_levels.json');t=policy['threshold']
 if levels['boundaries']!=[t/2,t,(t+1)/2] or levels['levels']!=['Low','Medium','High','Critical']:raise ValueError('Risk-level boundaries do not match frozen policy')
 return policy,cal
@lru_cache(maxsize=1)
def model():return load_model()
def classify_levels(p):
 levels=read('risk_levels.json');return np.asarray(levels['levels'])[np.searchsorted(levels['boundaries'],p,side='right')].tolist()
def _responses(ids,p):
 policy,cal=bindings();q=apply_calibration(p,cal);levels=classify_levels(q)
 return [dict(transaction_id=str(t),raw_probability=float(a),calibrated_probability=float(b),risk_score=float(100*b),predicted_class=int(b>=policy['threshold']),risk_level=l,decision_threshold=policy['threshold'],model_identity=policy['model_sha256'],calibration_identity=policy['calibration_sha256'],policy_version=policy['policy_version'],validation_status='validated',warnings=['Synthetic benchmark; score bands are not a real-world guarantee']) for t,a,b,l in zip(ids,p,q,levels)]
def assess_risk(processed_features):
 if not isinstance(processed_features,pd.DataFrame) or 'transaction_id' not in processed_features:raise ValueError('DataFrame with transaction_id is required')
 validate_ids(processed_features.transaction_id);bindings();p=predict_proba_dataframe(processed_features.loc[:,model().config['features']],model=model())
 return _responses(processed_features.transaction_id,p)
def assess_raw(transactions,history=None):
 from predict import predict_raw_dataframe
 bindings();raw=predict_raw_dataframe(transactions,history,model=model())
 return _responses(raw.transaction_id,raw.fraud_probability.to_numpy())
