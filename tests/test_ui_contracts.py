import json,hashlib
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
import backend as b
import ui_service as ui
from api import app

@pytest.fixture
def store(tmp_path,monkeypatch):
 monkeypatch.setattr(b,'DB',tmp_path/'ui.sqlite3')
 rows=b.pd.read_csv(b.ROOT/'data/samples/sample_transactions.csv',dtype={'cc_num':str,'zip':str}).to_dict('records')
 result=b.process_batch(rows);assert result['success_count']==36
 return [row['result'] for row in result['results']]

def test_aggregate_counts_match_actual_store(store):
 s=b.summary();a=ui.analytics()
 assert s['total']==36 and s['flagged']==sum(r['predicted_class'] for r in store)
 assert sum(a['score_distribution'])==36==sum(a['amount_distribution'])
 assert sum(a['flagged_timeline'].values())==s['flagged']
 assert s['flagged_amount']==pytest.approx(sum(r['amount'] for r in store if r['predicted_class']))

def test_history_filters_and_global_sort(store):
 r=ui.history(decision='1',sort='amount',direction='asc',limit=3)
 expected=sorted([r for r in store if r['predicted_class']],key=lambda r:(r['amount'],r['transaction_id']))
 assert r['total']==len(expected);assert [x['transaction_id'] for x in r['items']]==[x['transaction_id'] for x in expected[:3]]
 assert ui.history(start='2020-01-01',end='2020-01-02')['total']==0
 assert ui.history(search='ui_demo_',risk='Critical')['total']==sum(x['risk_level']=='Critical' and x['transaction_id'].startswith('ui_demo_') for x in store)

def test_history_pagination_has_no_loss(store):
 allrows=ui.history(limit=100)['items'];pages=ui.history(limit=25)['items']+ui.history(limit=25,offset=25)['items']
 assert [r['transaction_id'] for r in allrows]==[r['transaction_id'] for r in pages]

@pytest.mark.parametrize('kwargs',[{'sort':'amount; DROP TABLE transactions'},{'direction':'bad'},{'decision':'confirmed'},{'start':'not-a-date'}])
def test_presentation_rejects_invalid_queries(store,kwargs):
 with pytest.raises(ValueError):ui.history(**kwargs)
 assert b.summary()['total']==36

def test_context_and_research_preserve_policy(monkeypatch):
 monkeypatch.setenv('FRAUD_DEMO','1');c=ui.context();assert c['features']==len(b.OPERATIONAL_FEATURES()) and c['policy']['threshold']==b.bindings()[0]['threshold'] and c['policy']['operator']=='>='
 assert c['mode']=='Demonstration workspace';assert c['risk_bands']==json.loads((b.WP3/'risk_levels.json').read_text())
 assert len(ui.research()['ablations'])==4

def test_presentation_api_empty_and_query_failure(tmp_path,monkeypatch):
 monkeypatch.setattr(b,'DB',tmp_path/'empty.sqlite3');client=TestClient(app)
 assert client.get('/api/v1/ui/history').json()['total']==0
 assert client.get('/api/v1/ui/history?sort=bad').status_code==422
 assert client.get('/api/v1/ui/analytics').json()['score_distribution']==[0]*10

def test_current_operational_bundle_bound_to_metadata():
 from model_loader import load_metadata
 md=load_metadata();policy,cal=b.bindings();assert policy['model_sha256']==md['model_sha256']==hashlib.sha256((b.WP2/md['model_file']).read_bytes()).hexdigest()
 assert cal['preprocessing_sha256']==hashlib.sha256((b.WP2/md['preprocessing_file']).read_bytes()).hexdigest()
 assert md['features']==json.loads((b.ROOT/'feature_groups.json').read_text())['variants'][md['candidate']]['features']

def test_original_frontend_foundation_preserved():
 baseline=json.loads((b.ROOT/'audit/ui/baseline_fingerprints.json').read_text())['files']
 assert hashlib.sha256((b.ROOT/'frontend/style.css').read_bytes()).hexdigest()==baseline['frontend/style.css']
 original=(b.ROOT/'audit/ui/original_frontend/index.html').read_text(encoding='utf8')
 current=(b.ROOT/'frontend/index.html').read_text(encoding='utf8')
 import re
 assert re.search(r'<div class="logo">.*?</div>',original).group()==re.search(r'<div class="logo">.*?</div>',current).group()
 for marker in ['class="heading"','id="nav"','id="content"','id="detail"','id="explanation"','href="/api/v1/export"']:
  assert marker in current
 assert 'refinements.css' in current
