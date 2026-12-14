from pathlib import Path
import argparse,json,sys
import numpy as np
import pandas as pd
from model_loader import load_model,load_metadata,validate_model
ROOT=Path(__file__).resolve().parent

def validate_ids(ids):
 if ids.isna().any() or not ids.map(lambda v:isinstance(v,str) and bool(v.strip()) and v==v.strip()).all() or ids.duplicated().any():raise ValueError('Missing, duplicate, or invalid transaction_id')

def validate_threshold(threshold):
 if isinstance(threshold,bool):raise ValueError('Threshold must be numeric, not boolean')
 t=float(threshold)
 if not np.isfinite(t) or not 0<=t<=1:raise ValueError('Threshold must be finite and in [0,1]')
 return t

def validate_features(data,variant='operational',metadata=None):
 if not isinstance(data,pd.DataFrame):raise TypeError('data must be a pandas DataFrame')
 md=metadata or load_metadata(variant);expected=md['features']
 if data.columns.duplicated().any():raise ValueError('Duplicate columns')
 missing=[c for c in expected if c not in data];extra=[c for c in data if c not in expected]
 if missing or extra:raise ValueError(f'Feature schema mismatch; missing={missing}, extra={extra}')
 out=data.loc[:,expected].copy()
 for col,kind in md['feature_types'].items():
  if kind=='numeric':
   if not pd.api.types.is_numeric_dtype(out[col]) or pd.api.types.is_bool_dtype(out[col]):raise TypeError(f'Feature {col} must be numeric')
   if np.isinf(out[col].to_numpy(dtype=float,na_value=np.nan)).any():raise ValueError(f'Infinite value in {col}')
  elif kind=='categorical':
   if not out[col].map(lambda v:isinstance(v,str) or v is None or (isinstance(v,(float,np.floating)) and np.isnan(v))).all():raise TypeError(f'Feature {col} must contain strings, None, or NaN')
  else:raise ValueError('Unknown feature type')
 return out

def predict_proba_dataframe(data,model=None,variant='operational'):
 model=load_model(variant) if model is None else model;validate_model(model,load_metadata(variant));checked=validate_features(data,variant)
 if not len(checked):return np.array([],dtype=np.float32)
 matrix=np.asarray(model.predict_proba(checked))
 if matrix.shape!=(len(data),2) or not np.isfinite(matrix).all() or ((matrix<0)|(matrix>1)).any() or not np.allclose(matrix.sum(axis=1),1,atol=1e-7,rtol=0):raise ValueError('Invalid probability matrix')
 return matrix[:,1]

def predict_raw_dataframe(transactions,history=None,variant='operational',model=None):
 if 'trans_num' not in transactions:raise ValueError('trans_num is required')
 validate_ids(transactions.trans_num)
 if history is not None and len(history):
  if 'trans_num' not in history:raise ValueError('History trans_num is required')
  validate_ids(history.trans_num)
  if set(transactions.trans_num)&set(history.trans_num):raise ValueError('Target/history transaction overlap')
 sys.path.insert(0,str(ROOT/'upstream_pipeline/Fraud_Intelligence_Data_Engineering_Final'))
 from src.pipeline import FraudFeaturePipeline
 features=FraudFeaturePipeline().transform_batch(transactions,history)
 md=load_metadata(variant);p=predict_proba_dataframe(features[md['features']],model,variant)
 return pd.DataFrame({'transaction_id':transactions.trans_num.to_numpy(),'fraud_probability':p})

def predict(input_file,output_file,variant='operational',threshold=None):
 t=validate_threshold(threshold) if threshold is not None else None
 inp=Path(input_file);df=pd.read_parquet(inp) if inp.suffix.lower()=='.parquet' else pd.read_csv(inp,dtype={'transaction_id':'string'})
 if 'transaction_id' not in df:raise ValueError('transaction_id is required')
 validate_ids(df.transaction_id)
 p=predict_proba_dataframe(df.drop(columns=['transaction_id']),variant=variant)
 out=pd.DataFrame({'transaction_id':df.transaction_id,'fraud_probability':p})
 if t is not None:out['prediction']=(p.astype(float)>=t).astype(int);out['threshold']=t
 out.to_csv(output_file,index=False);return out
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--input',required=True);ap.add_argument('--output',required=True);ap.add_argument('--variant',choices=['operational'],default='operational');ap.add_argument('--threshold',type=float)
 a=ap.parse_args();predict(a.input,a.output,a.variant,a.threshold)
