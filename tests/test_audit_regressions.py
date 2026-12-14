import json
import numpy as np,pandas as pd,pytest
import backend as b
from fastapi.testclient import TestClient
from api import app

def sample():return pd.read_csv(b.ROOT/'data/samples/sample_transactions.csv',dtype={'cc_num':str,'zip':str}).iloc[0].to_dict()
def test_mixed_timestamp_batch(tmp_path):
 b.DB=tmp_path/'mixed.sqlite3';a=sample();a.update(trans_num='early',trans_date_trans_time='2020-1-1 01:00:00');c=dict(a,trans_num='later',trans_date_trans_time='2020-01-02 01:00:00')
 result=b.process_batch([c,a]);assert result['success_count']==2;assert result['failure_count']==0;assert not result['partial_success'];assert result['results'][0]['result']['transaction_id']=='later'
@pytest.mark.parametrize('body',[b'',b'amt,amt\n1,2',b'amt\n1',b'a,b\n1',b'\xff'])
def test_malformed_csv(body):
 with pytest.raises(ValueError):b.parse_csv(body)
def test_partial_success_and_retry_history(tmp_path):
 b.DB=tmp_path/'partial.sqlite3';a=sample();bad=dict(a,trans_num='bad',amt=float('nan'));result=b.process_batch([bad,a,a]);assert result['success_count']==2 and result['failure_count']==1 and result['partial_success'];assert b.summary()['total']==1
 result=b.process_batch([a]);assert result['results'][0]['result']['identical_retry'];assert b.summary()['total']==1

def test_api_response_and_failures(tmp_path):
 b.DB=tmp_path/'typed.sqlite3';client=TestClient(app);spec=client.get('/openapi.json').json();assert 'Assessment' in spec['components']['schemas']
 assert client.post('/api/v1/predict/batch',content=b'',headers={'Content-Type':'text/csv'}).status_code==422
 assert client.post('/api/v1/predict/batch',json=['bad']).status_code==422
 assert client.post('/api/v1/predict/batch',json=[sample()]*201).status_code==422

def test_single_batch_causal_features():
 from src.pipeline import FraudFeaturePipeline
 raw=json.loads((b.ROOT/'data/samples/reference_raw.json').read_text());history=pd.DataFrame(raw['history']);tx=pd.DataFrame(raw['transactions']);batch=FraudFeaturePipeline().transform_batch(tx,history)
 for i,t in enumerate(raw['transactions']):
  eligible=tx[pd.to_datetime(tx.trans_date_trans_time)<pd.Timestamp(t['trans_date_trans_time'])];h=pd.concat([history,eligible],ignore_index=True);single=FraudFeaturePipeline().fit_history(h).transform_single(t)
  for name in batch:
   a=batch.iloc[i][name];v=single.iloc[0][name]
   if isinstance(a,(int,float,np.number)):assert (pd.isna(a) and pd.isna(v)) or np.isclose(a,v,rtol=1e-9,atol=1e-9),name
   else:assert (pd.isna(a) and pd.isna(v)) or a==v
  from predict import predict_proba_dataframe
  np.testing.assert_allclose(predict_proba_dataframe(single[b.OPERATIONAL_FEATURES()]),predict_proba_dataframe(batch.iloc[[i]][b.OPERATIONAL_FEATURES()]),atol=1e-7,rtol=0)

def test_threshold_equality_and_calibration_once():
 from risk_assessment import _responses,classify_levels
 from calibration import apply_calibration
 policy,cal=b.bindings();p=np.array([.01,.5,.99]);response=_responses(['a','b','c'],p);np.testing.assert_array_equal([r['calibrated_probability'] for r in response],apply_calibration(p,cal));assert classify_levels([policy['threshold']])==['High']


def test_incompatible_database_is_clear(tmp_path):
 import sqlite3
 b.DB=tmp_path/'wrong.sqlite3'
 with sqlite3.connect(b.DB) as c:c.execute('CREATE TABLE transactions(id TEXT)')
 client=TestClient(app);response=client.post('/api/v1/predict',json=sample());assert response.status_code==503;assert response.json()['error']=='STORAGE_UNAVAILABLE'

def test_database_rollback_after_bad_coordinates(tmp_path):
 b.DB=tmp_path/'rollback.sqlite3';raw=sample();bad=dict(raw,lat=999)
 with pytest.raises(ValueError):b.analyze(bad)
 assert b.summary()['total']==0
 assert b.analyze(raw)['processing_status']=='stored'
