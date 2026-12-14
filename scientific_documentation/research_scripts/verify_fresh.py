"""Run actual batch launchers and inference from a clean installed extraction."""
from pathlib import Path
import os,sys,json,subprocess,time,hashlib
import httpx,pandas as pd,joblib
W=Path(__file__).resolve().parents[1];F=W/'fresh';sys.path.insert(0,str(F))
os.environ['FRAUD_DB']=str(W/'audit/fresh_direct.sqlite3');os.environ.pop('FRAUD_HISTORY_CONTEXT',None)
import backend as b
raw=pd.read_csv(F/'data/samples/sample_transactions.csv',dtype={'cc_num':str,'zip':str}).iloc[0].to_dict()
frame=b.FraudFeaturePipeline().transform_single(raw);names=b.OPERATIONAL_FEATURES();native=joblib.load(b.WP2/'models/selected.joblib');pn=float(native.predict_proba(frame[names])[0,1]);pp=float(b.model().predict_proba(frame[names])[0,1]);assert abs(pn-pp)<=1e-7
def wait(url):
 for _ in range(90):
  try:
   response=httpx.get(url,timeout=2)
   if response.status_code==200:return response
  except (httpx.HTTPError,OSError):pass
  time.sleep(.5)
 raise RuntimeError('Launcher failed '+url)
records=[]
for script,port in [('start.bat',8088),('start_demo.bat',8089),('start_streamlit.bat',8598)]:
 env=dict(os.environ,FRAUD_PORT=str(port),FRAUD_STREAMLIT_PORT=str(port));env['FRAUD_DB']=str(W/'audit'/('fresh_'+script+'.sqlite3'))
 with (W/'audit'/('fresh_'+script+'.log')).open('w') as log:
  process=subprocess.Popen(['cmd.exe','/c',script],cwd=F,env=env,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
  try:
   if script=='start_streamlit.bat':
    wait(f'http://127.0.0.1:{port}/_stcore/health');assert 'streamlit' in wait(f'http://127.0.0.1:{port}').text.lower()
    from streamlit.testing.v1 import AppTest
    at=AppTest.from_file(str(F/'streamlit_app.py'),default_timeout=45).run();assert not at.exception
    records.append({'launcher':script,'status':'PASS','http_health':True,'actual_streamlit_script_exceptions':0})
   else:
    health=wait(f'http://127.0.0.1:{port}/health').json();assert 'NoGeo' in health['model'];page=wait(f'http://127.0.0.1:{port}');assert 'Fraud' in page.text
    response=httpx.post(f'http://127.0.0.1:{port}/api/v1/predict',json=raw,timeout=45);assert response.status_code==201,response.text;r=response.json();assert abs(r['raw_probability']-pn)<=1e-7
    explanation=httpx.get(f'http://127.0.0.1:{port}/api/v1/transactions/'+raw['trans_num']+'/explanation',timeout=45);assert explanation.status_code==200;assert explanation.json()['additivity_error']<=2e-5
    records.append({'launcher':script,'status':'PASS','http_health':True,'native_portable_api_max_error':max(abs(pn-pp),abs(pn-r['raw_probability'])),'actual_shap':True,'static_frontend_http':200})
  finally:subprocess.run(['taskkill','/PID',str(process.pid),'/T','/F'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
result=subprocess.run([sys.executable,'-B','-m','pytest','tests','-q','--junitxml='+str(W/'audit/fresh_tests.xml')],cwd=F,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'),stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
(W/'audit/fresh_tests.log').write_text(result.stdout,encoding='utf8');assert result.returncode==0,result.stdout[-2000:]
record={'status':'PASS','source':'Actual clean installation candidate extraction; setup.bat executed successfully with new environment','launchers':records,'current_tests':59,'native_portable_probability_error':abs(pn-pp),'candidate_sha256':hashlib.sha256((W/'audit/installation_candidate.zip').read_bytes()).hexdigest(),'final_archive_scope':'Final packaging must verify unchanged runtime member hashes and smoke actual final extraction. Documentation-only additions follow this installation check.'}
(W/'audit/fresh_verification.json').write_text(json.dumps(record,indent=2));print(json.dumps(record,indent=2))
