import unittest,tempfile,threading,json,urllib.request,urllib.error,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import backend as b
class HTTP(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();b.DB=Path(self.temp.name)/'http.sqlite3'
  self.server=b.ThreadingHTTPServer(('127.0.0.1',0),b.Handler);self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start();self.url='http://127.0.0.1:'+str(self.server.server_address[1])
 def tearDown(self):self.server.shutdown();self.server.server_close();self.thread.join();self.temp.cleanup()
 def request(self,path,body=None,content='application/json'):
  req=urllib.request.Request(self.url+path,data=None if body is None else body.encode(),headers={'Content-Type':content})
  try:
   with urllib.request.urlopen(req) as r:return r.status,r.read()
  except urllib.error.HTTPError as e:return e.code,e.read()
 def test_health_schema_model(self):
  for path in ['/health','/api/v1/schema','/api/v1/model/info']:
   status,body=self.request(path);self.assertEqual(status,200);self.assertTrue(json.loads(body))
 def test_batch_csv_and_export(self):
  csv=(b.ROOT/'data/samples/sample_transactions.csv').read_text();status,body=self.request('/api/v1/predict/batch',csv,'text/csv');self.assertEqual(status,200);results=json.loads(body)['results'];self.assertEqual(len(results),len(b.pd.read_csv(b.ROOT/'data/samples/sample_transactions.csv')));self.assertTrue(all('result' in r for r in results));self.assertEqual(self.request('/api/v1/export')[0],200)
 def test_bad_input_status(self):
  self.assertEqual(self.request('/api/v1/predict','{}')[0],422)
 def test_evaluation_and_frontend(self):
  for path in ['/','/app.js','/style.css','/api/v1/evaluation/metrics','/figures/historical_test_pr.png']:
   self.assertEqual(self.request(path)[0],200)
 def test_unknown_transaction(self):self.assertEqual(self.request('/api/v1/transactions/missing')[0],404)
if __name__=='__main__':unittest.main()
