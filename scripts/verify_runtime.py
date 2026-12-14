from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import backend
policy,cal=backend.bindings();model=backend.model()
assert policy['operator']=='>=' and len(model.config['features'])==len(backend.OPERATIONAL_FEATURES())
print('Verified',policy['model_id'],cal['method'],'threshold',policy['threshold'])
