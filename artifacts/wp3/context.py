from pathlib import Path
import os,sys,json,hashlib
ROOT=Path(__file__).resolve().parent
WP2=(ROOT/os.environ.get('FRAUD_WP2_DIR','reference/wp2')).resolve()
if not WP2.is_dir():raise FileNotFoundError('Extract verified WP2 at reference/wp2 or set FRAUD_WP2_DIR relative to WP3')
sys.path.insert(0,str(WP2))
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def save(name,value):
 p=ROOT/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(value,indent=2,allow_nan=False),encoding='utf8')
def read(name):return json.loads((ROOT/name).read_text(encoding='utf-8-sig'))

# Reject pre-imported modules from an unrelated application or obsolete model runtime.
import importlib
for _name in ['model_loader','predict','portable_runtime']:
 _module=importlib.import_module(_name)
 if Path(_module.__file__).resolve().parent!=WP2:raise ImportError('Module collision: '+_name+' must resolve inside the explicit verified WP2 directory')
