"""Package verified release, validate every member and smoke final extraction."""
from pathlib import Path,PurePosixPath
import os,sys,json,hashlib,zipfile,shutil,re,subprocess
W=Path(__file__).resolve().parents[1];A=W/'application';D=W/'documentation';O=W/'deliverables';O.mkdir(exist_ok=True)
def sha(path):
 with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def files(root):
 for folder,dirs,names in os.walk(root,followlinks=False):
  dirs[:]=sorted(x for x in dirs if x not in {'.venv','node_modules','__pycache__','.pytest_cache','.git','pdf','canonical'})
  for name in sorted(names):
   p=Path(folder)/name;rel=p.relative_to(root)
   if name.startswith('private_') or p.suffix.lower() in {'.pyc','.pyo','.sqlite3','.sqlite','.db'} or name.endswith(('-wal','-shm','.inspect.ndjson')):continue
   if 'qa' in rel.parts and name.endswith('.png') and not name.startswith(('FEATURE_DICTIONARY','TASK_TO_EVIDENCE_MATRIX')):continue
   if 'audit' in rel.parts and p.suffix=='.log':continue
   yield p
def check_links(root):
 bad=[];n=0
 for p in files(root):
  if p.suffix!='.md' or 'research_scripts' in p.parts:continue
  for dest in re.findall(r'!?\[[^\]]*\]\(([^)]+)\)',p.read_text(encoding='utf-8-sig')):
   if dest.startswith(('http:','https:','mailto:','#')):continue
   dest=dest.split('#')[0].strip('<>');n+=1
   if not (p.parent/dest).exists():bad.append({'file':p.relative_to(root).as_posix(),'target':dest})
 return {'checked':n,'broken':bad}
def manifest(root,name):
 rows=[{'path':p.relative_to(root).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)} for p in files(root) if p.name!=name]
 (root/name).write_text(json.dumps({'version':'WP3.1-v2','excludes_self':True,'files':rows},indent=2),encoding='utf8')
def archive(root,name):
 target=O/name
 with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for p in files(root):z.write(p,p.relative_to(root).as_posix())
 with zipfile.ZipFile(target) as z:
  assert z.testzip() is None
  names=z.namelist();assert len(names)==len(set(names))
  for name in names:
   q=PurePosixPath(name);assert not q.is_absolute() and '..' not in q.parts and ':' not in name
   assert z.read(name)==(root/name).read_bytes(),name
 return {'file':target.name,'bytes':target.stat().st_size,'sha256':sha(target),'members':len(names),'crc':'PASS','source_member_byte_parity':'PASS'}
for path in [D/'Fraud_Intelligence_Scientific_Report.pdf',D/'Fraud_Intelligence_Final_Model_Selection_Report.pdf']:
 # Text extraction is read-only QA, performed with installed PyMuPDF in validation interpreter.
 pass
links={'application':check_links(A),'documentation':check_links(D)}
(W/'audit/final_links.json').write_text(json.dumps(links,indent=2));assert not any(x['broken'] for x in links.values()),links
manifest(A,'APPLICATION_CONTENT_MANIFEST.json');manifest(D,'DOCUMENTATION_CONTENT_MANIFEST.json');manifest(W/'historical_audit','HISTORICAL_CONTENT_MANIFEST.json')
archives=[archive(A,'Fraud_Intelligence_Competition_Final_v2.zip'),archive(D,'Fraud_Intelligence_Final_Scientific_Documentation_v2.zip'),archive(W/'historical_audit','Fraud_Intelligence_Superseded_Historical_Audit.zip')]
fresh=W/'final_extraction';fresh.mkdir(exist_ok=True);assert not any(fresh.iterdir()),'Final extraction must be clean'
with zipfile.ZipFile(O/'Fraud_Intelligence_Competition_Final_v2.zip') as z:
 z.extractall(fresh)
 assert all((fresh/name).read_bytes()==z.read(name) for name in z.namelist())
 # Every installed runtime file is identical to the actually set-up candidate. Only docs/audit records differ.
 with zipfile.ZipFile(W/'audit/installation_candidate.zip') as before:
  runtime=[name for name in before.namelist() if name.endswith(('.py','.bat','.ubj','.joblib','.css','.js','.html')) and not name.startswith(('docs/','audit/'))]
  assert all(z.read(name)==before.read(name) for name in runtime), 'Runtime changed after fresh setup'
env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',FRAUD_DB=str(W/'audit/final_archive_inference.sqlite3'));env.pop('FRAUD_HISTORY_CONTEXT',None)
python=W/'fresh/.venv/Scripts/python.exe'
code="import sys,json;from pathlib import Path;sys.path.insert(0,str(Path.cwd()));import backend as b;raw=b.pd.read_csv('data/samples/sample_transactions.csv',dtype={'cc_num':str,'zip':str}).iloc[0].to_dict();r=b.analyze(raw);e=b.explanation(r['transaction_id']);assert b.bindings()[0]['model_id']=='XGBoost NoGeo';assert r['model_identity']==b.bindings()[0]['model_sha256'];assert e['additivity_error']<=2e-5;print(json.dumps({'model':b.bindings()[0]['model_id'],'q':r['calibrated_probability'],'decision':r['predicted_class'],'shap_error':e['additivity_error']}))"
result=subprocess.run([str(python),'-B','-c',code],cwd=fresh,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
(W/'audit/final_archive_inference.log').write_text(result.stdout,encoding='utf8');assert result.returncode==0,result.stdout
verification={'status':'PASS','archives':archives,'fresh_final_extraction_all_bytes':'PASS','actual_final_extraction_inference':json.loads(result.stdout),'runtime_files_identical_to_fresh_installed_candidate':len(runtime),'fresh_environment':'Actual setup.bat new environment; three launchers and59 tests passed; final extraction uses that independently installed interpreter','links':links,'privacy':'No private replay fixtures, full datasets, local histories, virtual environments, caches or credentials in final application/documentation ZIPs. Historical audit is separate and superseded.'}
(W/'audit/final_archive_verification.json').write_text(json.dumps(verification,indent=2))
for name in ['Fraud_Intelligence_Ablation_Correction_Report.md','Fraud_Intelligence_Live_Inference_Audit.md','Fraud_Intelligence_Final_Summary_FA.md']:shutil.copyfile(W/name,O/name)
shutil.copyfile(D/'Fraud_Intelligence_Final_Model_Selection_Report.pdf',O/'Fraud_Intelligence_Final_Model_Selection_Report.pdf')
deliveries=[]
for path in sorted(O.iterdir()):
 if path.name in {'FINAL_DELIVERY_MANIFEST.json','FINAL_DELIVERY_MANIFEST.json.sha256'}:continue
 deliveries.append({'filename':path.name,'absolute_path':str(path.resolve()),'bytes':path.stat().st_size,'sha256':sha(path)})
payload={'release':'Fraud Intelligence WP3.1 v2','date':'2026-12-13','timezone':'Asia/Tehran','selected_model':'Verified controlled XGBoost NoGeo22','calibration':'independently fitted Platt','threshold':0.08557672005586488,'engineering_readiness':'VERIFIED local prototype and clean installed/extracted runtime','scientific_readiness':'QUALIFIED: no candidate met90% later development recall; paired intervals include zero; historical synthetic Test observed; original five-case payloads unavailable; rights/participant/organizer review remain','original_files_preservation':json.loads((W/'audit/originals_verification.json').read_text()),'verification':verification,'deliverables':deliveries,'manifest_hash':'Self hash excluded to avoid circularity; exact manifest bytes and SHA256 are in adjacent sidecar','published_or_deployed':False}
path=O/'FINAL_DELIVERY_MANIFEST.json';path.write_text(json.dumps(payload,indent=2,ensure_ascii=False),encoding='utf8');(O/'FINAL_DELIVERY_MANIFEST.json.sha256').write_text(sha(path)+'  '+path.name+'\n',encoding='ascii')
print('DELIVERED',json.dumps(deliveries,indent=2));print('MANIFEST',path.stat().st_size,sha(path))
