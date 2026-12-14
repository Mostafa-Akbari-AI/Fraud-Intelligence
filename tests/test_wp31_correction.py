"""WP3.1 regression coverage of the actual integrated runtime."""
from pathlib import Path
import sys,json,hashlib,copy,os
import numpy as np,pandas as pd,pytest
A=Path(__file__).resolve().parents[1];sys.path.insert(0,str(A))
import backend as b
from api import app
from fastapi.testclient import TestClient
from calibration import apply_calibration
from risk_assessment import classify_levels
from src.pipeline import FraudFeaturePipeline,MODEL_FEATURES
from src.behavioral_features import BEHAVIORAL_FEATURES

def config():return json.loads((A/'feature_groups.json').read_text(encoding='utf8'))
@pytest.fixture
def raw(tmp_path,monkeypatch):
 monkeypatch.setattr(b,'DB',tmp_path/'history.sqlite3');monkeypatch.delenv('FRAUD_HISTORY_CONTEXT',raising=False)
 return pd.read_csv(A/'data/samples/sample_transactions.csv',dtype={'cc_num':str,'zip':str}).iloc[0].to_dict()
def test_authoritative_feature_groups():
 c=config();assert c['groups']['full']==MODEL_FEATURES;assert c['groups']['behavioral']==BEHAVIORAL_FEATURES;assert len(BEHAVIORAL_FEATURES)==14;assert set(c['groups']['per_card_history'])|set(c['groups']['group_history'])==set(BEHAVIORAL_FEATURES)
 for name,n in [('Full',31),('NoGeo',22),('NoTemporal',29),('NoBehavior',17)]:assert c['variants'][name]['count']==n and len(c['variants'][name]['features'])==n
 assert not set(BEHAVIORAL_FEATURES)&set(c['variants']['NoBehavior']['features'])
def test_active_registry_excludes_obsolete():
 import model_loader
 assert list(model_loader.VARIANTS)==['operational'];m=b.model();meta=__import__('model_loader').load_metadata();assert list(m.feature_names_in_)==config()['variants'][meta['candidate']]['features']
 with pytest.raises(ValueError):model_loader.load_model('no_behavior')
def test_model_metadata_feature_cache_guard(monkeypatch):
 import model_loader
 meta=model_loader.load_metadata();m=b.model();bad=copy.deepcopy(meta);bad['features']=list(reversed(meta['features']))
 with pytest.raises(ValueError):model_loader.validate_model(m,bad)
 monkeypatch.setattr(model_loader,'sha256_file',lambda p:'0'*64)
 with pytest.raises(ValueError):model_loader.load_model()
def test_frozen_calibration_operator_and_risk_boundaries():
 policy,cal=b.bindings();t=policy['threshold'];q=np.array([np.nextafter(t,0),t,np.nextafter(t,1)])
 assert (q>=t).tolist()==[False,True,True];assert classify_levels(q)==['Medium','High','High']
 raw=np.array([.01,.5,.99]);actual=apply_calibration(raw,cal)
 if cal['method']=='platt':
  from scipy.special import expit,logit
  assert np.allclose(actual,expit(cal['coefficient']*logit(raw)+cal['intercept']),atol=1e-12)
 elif cal['method']=='identity':assert np.array_equal(actual,raw)
 else:assert np.allclose(actual,np.interp(raw,cal['x'],cal['y']),atol=1e-12)
 assert len(actual)==3 and np.isfinite(actual).all()
def test_cold_context_native_portable_service_api_and_shap(raw):
 from model_loader import load_metadata
 import joblib
 pipeline=FraudFeaturePipeline();f=pipeline.transform_single(raw);names=b.OPERATIONAL_FEATURES();native=joblib.load(b.WP2/'models/selected.joblib');p=float(native.predict_proba(f[names])[0,1]);portable=float(b.model().predict_proba(f[names])[0,1]);assert abs(p-portable)<=1e-7
 with TestClient(app) as c:
  response=c.post('/api/v1/predict',json=raw);assert response.status_code==201;r=response.json();assert abs(r['raw_probability']-p)<=1e-7;assert abs(r['calibrated_probability']-float(apply_calibration(np.array([p]),b.bindings()[1])[0]))<=1e-12;assert r['history_context']['status']=='cold_start';assert r['history_context']['prior_records']==0
  e=c.get('/api/v1/transactions/'+raw['trans_num']+'/explanation');assert e.status_code==200;v=e.json();assert set(v['all_feature_contributions'])==set(names);assert v['additivity_error']<=2e-5;assert v['causal'] is False
  again=c.post('/api/v1/predict',json=raw);assert again.json()['identical_retry'];changed=dict(raw,amt=raw['amt']+1);assert c.post('/api/v1/predict',json=changed).status_code==409
  assert c.get('/api/v1/schema').json()['features']==names
  assert c.get('/health').json()['model']==b.bindings()[0]['model_id']
def test_scientific_card_notation_rejected_not_silently_rounded(raw):
 raw['cc_num']='6.59725E+15'
 with TestClient(app) as c:assert c.post('/api/v1/predict',json=raw).status_code==422
 raw['cc_num']=6.59725e15
 with TestClient(app) as c:assert c.post('/api/v1/predict',json=raw).status_code==422
@pytest.mark.parametrize('bad',[{}, {'amt':True}, {'amt':float('inf')}])
def test_invalid_inputs_not_persisted(raw,bad):
 if not bad:raw.pop('merchant')
 else:raw.update(bad)
 with pytest.raises((ValueError,TypeError)):b.analyze(raw)
 assert b.summary()['total']==0

def test_past_only_history_and_same_timestamp(raw,tmp_path,monkeypatch):
 target_time=pd.Timestamp(raw['trans_date_trans_time']);rows=[]
 for identifier,seconds,amount in [('past',-60,10.),('simultaneous',0,999999.),('future',60,999999.)]:
  rows.append({'trans_num':identifier,'cc_num':raw['cc_num'],'trans_date_trans_time':target_time+pd.Timedelta(seconds=seconds),'amt':amount,'category':raw['category'],'job':raw['job']})
 path=tmp_path/'causal.parquet';pd.DataFrame(rows).to_parquet(path,index=False);monkeypatch.setenv('FRAUD_HISTORY_CONTEXT',str(path));pipeline,info=b.feature_pipeline(raw,[]);f=pipeline.transform_single(raw);assert f.amt_mean_prev_30d.iloc[0]==10.;assert f.tx_count_prev_1h.iloc[0]==1;assert f.amt_to_category_ratio.iloc[0]==raw['amt']/10.;assert info['prior_records']==1
 result=b.analyze(raw);assert result['history_available'];assert result['history_context']['status']=='provided_history_context';assert not result['history_context']['coverage_verified']

def test_stale_model_retry_requires_explicit_migration(raw):
 b.analyze(raw)
 with b.connection() as c:
  r=json.loads(c.execute('select result from transactions').fetchone()[0]);r['model_identity']='earlier-model';c.execute('update transactions set result=?',(json.dumps(r),));c.commit()
 with pytest.raises(b.ModelHistoryMismatch):b.analyze(raw)
 c=TestClient(app);response=c.get('/api/v1/transactions');assert response.status_code==503 and 'different model release' in response.json()['detail']

def test_batch_chronology_conflicts_and_partial_commit(raw):
 later=dict(raw,trans_num='later',trans_date_trans_time=str(pd.Timestamp(raw['trans_date_trans_time'])+pd.Timedelta(minutes=1)));invalid=dict(raw,trans_num='invalid',amt=-1)
 result=b.process_batch([later,raw,invalid]);assert result['success_count']==2 and result['failure_count']==1 and result['partial_success'];assert [r['input_row'] for r in result['results']]==[1,2,3]
 retry=b.process_batch([raw,dict(raw,amt=raw['amt']+1)]);assert retry['success_count']==1 and retry['failure_count']==1


def test_fractional_seconds_rejected_for_second_resolution_pipeline(raw):
 raw['trans_date_trans_time']=str(pd.Timestamp(raw['trans_date_trans_time'])+pd.Timedelta(microseconds=1))
 with pytest.raises(ValueError,match='whole-second'):b.analyze(raw)

def test_partial_context_discloses_unknown_card(raw,tmp_path,monkeypatch):
 other={'trans_num':'other_card','cc_num':'999999999999','trans_date_trans_time':pd.Timestamp(raw['trans_date_trans_time'])-pd.Timedelta(seconds=1),'amt':10.,'category':raw['category'],'job':raw['job']}
 path=tmp_path/'partial.parquet';pd.DataFrame([other]).to_parquet(path,index=False);monkeypatch.setenv('FRAUD_HISTORY_CONTEXT',str(path));r=b.analyze(raw);assert r['history_context']['prior_card_records']==0;assert any('No preceding records match this card identifier' in text for text in r['warnings'])
