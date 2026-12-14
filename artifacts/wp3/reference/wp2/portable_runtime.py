"""Portable fitted preprocessing and XGBoost inference; never loads pickle."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy import sparse
import xgboost as xgb

class FrozenPreprocessor:
 def __init__(self,config):
  self.config=config
  self.maps=[{v:i for i,v in enumerate(values)} for values in config['categories']]
 def transform(self,data):
  c=self.config
  a=data[c['numeric_features']].to_numpy(dtype=np.float64,na_value=np.nan,copy=True)
  rows,cols=np.where(np.isnan(a));a[rows,cols]=np.asarray(c['numeric_statistics'])[cols]
  blocks=[sparse.csr_matrix(a)]  # Preserve original sparse-zero-as-absent semantics.
  for name,mapping,fill,values in zip(c['categorical_features'],self.maps,c['categorical_statistics'],c['categories']):
   vals=data[name].to_numpy(dtype=object,copy=True)
   codes=np.fromiter((mapping.get(fill if isinstance(v,(float,np.floating)) and np.isnan(v) else v,-1) for v in vals),dtype=np.int64,count=len(vals))
   good=codes>=0;rows=np.flatnonzero(good)
   blocks.append(sparse.csr_matrix((np.ones(len(rows),dtype=c['onehot_dtype']),(rows,codes[good])),shape=(len(vals),len(values))))
  return sparse.hstack(blocks,format='csr',dtype=np.float64)

class PortableModel:
 def __init__(self,booster_path,config):
  self.config=config;self.feature_names_in_=np.array(config['features'],dtype=object)
  self.n_features_in_=len(self.feature_names_in_);self.classes_=np.array([0,1])
  self.preprocessor=FrozenPreprocessor(config)
  self.booster=xgb.Booster();self.booster.load_model(booster_path);self.booster.set_param({'nthread':4})
  expected_end=int(self.booster.attr('best_iteration'))+1 if self.booster.attr('best_iteration') is not None else 0
  if config['iteration_range']!=[0,expected_end]:raise ValueError('Booster iteration range mismatch')
  if self.booster.num_features()!=config['transformed_feature_count']:raise ValueError('Booster feature count mismatch')
  if json.loads(self.booster.save_config())['learner']['objective']['name']!='binary:logistic':raise ValueError('Unexpected booster objective')
 def predict_proba(self,data):
  if list(data.columns)!=list(self.feature_names_in_):raise ValueError('Input feature names/order mismatch')
  matrix=self.preprocessor.transform(data)
  p=self.booster.predict(xgb.DMatrix(matrix,missing=np.nan,nthread=4),iteration_range=tuple(self.config['iteration_range']))
  return np.column_stack([1-p,p])
