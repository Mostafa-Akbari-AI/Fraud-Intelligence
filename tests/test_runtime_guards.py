import pytest
import backend as b

def test_model_hash_guard(monkeypatch):
 import model_loader
 monkeypatch.setattr(model_loader,'sha256_file',lambda path:'0'*64)
 with pytest.raises(ValueError):model_loader.load_model()

def test_version_guard(monkeypatch):
 import model_loader
 monkeypatch.setattr(model_loader,'version',lambda name:'invalid')
 with pytest.raises(RuntimeError):model_loader.load_model()

def test_typed_numeric_boolean(tmp_path):
 from api import app
 from fastapi.testclient import TestClient
 b.DB=tmp_path/'boolean.sqlite3'
 raw=b.pd.read_csv(b.ROOT/'data/samples/sample_transactions.csv',dtype={'cc_num':str,'zip':str}).iloc[0].to_dict();raw['amt']=True
 assert TestClient(app).post('/api/v1/predict',json=raw).status_code==422
