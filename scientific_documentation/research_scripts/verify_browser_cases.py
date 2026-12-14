"""Same historical/reconstructed cases through actual custom UI and Streamlit execution."""
from pathlib import Path
import sys,os,json,time,subprocess,urllib.request
from playwright.sync_api import sync_playwright
W=Path(__file__).resolve().parents[1];A=W/'application';OUT=W/'audit';BASE='http://127.0.0.1:8087'
reported=json.loads((OUT/'private_reported_cases.json').read_text(encoding='utf8'));parity=json.loads((OUT/'final_case_parity.json').read_text(encoding='utf8'));expected={r['case']:r for r in parity['cases']};fixtures=[]
for c in reported:fixtures.append({'role':'reported_'+str(c['case']),'raw':c['canonical_reconstruction'],'probability':expected[c['case']]['api_calibrated'],'prediction':expected[c['case']]['decision']})
for c in json.loads((OUT/'private_representatives.json').read_text(encoding='utf8')):fixtures.append({'role':c['role'],'raw':c['raw'],'probability':c['calibrated_probability'],'prediction':c['prediction']})
fixtures.sort(key=lambda c:(c['raw']['trans_date_trans_time'],c['raw']['trans_num']));env=os.environ.copy();env['PYTHONDONTWRITEBYTECODE']='1';env['FRAUD_DB']=str(OUT/'browser_case_parity.sqlite3');env['FRAUD_HISTORY_CONTEXT']=str(OUT/'private_history_context.parquet');report={'status':'RUNNING','custom_ui':[],'streamlit':[],'errors':[],'probability_tolerance':1e-7,'note':'Canonical reconstructions are distinguished from unavailable original API payloads; representative DOB reconstruction is documented separately.'};log=(OUT/'browser_case_service.log').open('w',encoding='utf8');proc=subprocess.Popen([sys.executable,'-B','-m','uvicorn','api:app','--host','127.0.0.1','--port','8087'],cwd=A,env=env,stdout=log,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
try:
 for _ in range(120):
  try:
   if urllib.request.urlopen(BASE+'/health',timeout=1).status==200:break
  except OSError:time.sleep(.4)
 else:raise RuntimeError('Case browser service failed')
 with sync_playwright() as pw:
  browser=pw.chromium.launch(headless=True,executable_path='C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe');p=browser.new_page(viewport={'width':1440,'height':1000});p.on('pageerror',lambda e:report['errors'].append(str(e)));p.goto(BASE);p.locator('#content[aria-busy="false"]').wait_for();p.locator('nav').get_by_role('button',name='Analyze transaction',exact=True).click();p.locator('#form').wait_for()
  for f in fixtures:
   for name,value in f['raw'].items():p.locator('[name="'+name+'"]').fill(str(value).replace(' ','T') if name=='trans_date_trans_time' else str(value))
   p.locator('#form button[type=submit]').click();p.get_by_role('heading',name='Analysis complete',exact=True).or_(p.get_by_role('heading',name='Identical retry · saved result',exact=True)).wait_for(timeout=90000);response=p.request.get(BASE+'/api/v1/transactions/'+f['raw']['trans_num']).json();assert abs(response['calibrated_probability']-f['probability'])<=1e-7
   assert p.locator('#result').inner_text().find(f"{100*f['probability']:.2f}%")>=0;assert response['predicted_class']==f['prediction'];report['custom_ui'].append({'role':f['role'],'calibrated_probability':response['calibrated_probability'],'display_matches_backend':True,'prediction':response['predicted_class']});print('UI parity',f['role'],flush=True)
  assert not report['errors'];browser.close()
 # Execute the actual Streamlit script with its testing runner for the identical fixture payloads.
 os.environ['FRAUD_DB']=env['FRAUD_DB'];os.environ['FRAUD_HISTORY_CONTEXT']=env['FRAUD_HISTORY_CONTEXT'];sys.path.insert(0,str(A))
 from streamlit.testing.v1 import AppTest
 at=AppTest.from_file(str(A/'streamlit_app.py'),default_timeout=90).run();at.sidebar.radio[0].set_value('Fraud Detection').run();assert not len(at.exception)
 for f in fixtures:
  at.text_area[0].set_value(json.dumps(f['raw'])).run();next(v for v in at.button if v.label=='Analyze').click().run();assert not len(at.exception);items=at.get('json');assert items,[(x.value) for x in at.error];r=json.loads(items[0].value);assert abs(r['calibrated_probability']-f['probability'])<=1e-7;assert r['predicted_class']==f['prediction'];report['streamlit'].append({'role':f['role'],'calibrated_probability':r['calibrated_probability'],'matches_native_portable_api_ui':True});print('Streamlit parity',f['role'],flush=True)
 report['status']='PASS'
except Exception as e:report.update(status='FAIL',error=str(e));raise
finally:
 proc.terminate();proc.wait(timeout=20);log.close();(OUT/'browser_case_parity.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print('All six inference paths verified for',len(fixtures),'fixtures',flush=True)
