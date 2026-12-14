"""Exact booster TreeSHAP in raw-margin units, aggregated to input features."""
import numpy as np,pandas as pd,xgboost as xgb
from scipy.special import expit
from context import ROOT,read
from risk_assessment import model,assess_risk,bindings
from predict import validate_features,validate_ids

def contributions(features):
 m=model();checked=validate_features(features.loc[:,m.config['features']]);matrix=m.preprocessor.transform(checked);dm=xgb.DMatrix(matrix,nthread=4);iteration=tuple(m.config['iteration_range']);values=m.booster.predict(dm,pred_contribs=True,approx_contribs=False,iteration_range=iteration);margin=m.booster.predict(dm,output_margin=True,iteration_range=iteration)
 error=np.abs(values.sum(axis=1)-margin)
 if not np.allclose(values.sum(axis=1),margin,atol=2e-5,rtol=2e-6):raise ValueError('TreeSHAP additivity failed')
 c=m.config;names=c['numeric_features']+c['categorical_features'];aggregated=np.zeros((len(features),len(names)));num=len(c['numeric_features']);aggregated[:,:num]=values[:,:num];offset=num
 for j,categories in enumerate(c['categories']):
  aggregated[:,num+j]=values[:,offset:offset+len(categories)].sum(axis=1);offset+=len(categories)
 if offset!=values.shape[1]-1:raise ValueError('Transformed feature mapping mismatch')
 if not np.allclose(expit(margin),m.predict_proba(checked)[:,1],atol=2e-7,rtol=0):raise ValueError('Margin/probability mismatch')
 return names,aggregated,values[:,-1],margin,error

def explain_transaction(processed_features):
 if not isinstance(processed_features,pd.DataFrame) or len(processed_features)!=1 or 'transaction_id' not in processed_features:raise ValueError('One row with transaction_id required')
 assessment=assess_risk(processed_features)[0];f=processed_features.drop(columns='transaction_id');names,values,base,margin,error=contributions(f);order=np.argsort(-abs(values[0]))
 return dict(**assessment,explanation_domain='raw XGBoost log-odds margin; not calibrated probability',causal=False,base_margin=float(base[0]),raw_margin=float(margin[0]),additivity_error=float(error[0]),top_contributing_features=[{'feature':names[i],'margin_contribution':float(values[0,i])} for i in order[:10]],all_feature_contributions={name:float(v) for name,v in zip(names,values[0])})
