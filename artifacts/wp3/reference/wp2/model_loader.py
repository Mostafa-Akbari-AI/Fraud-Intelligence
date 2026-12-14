"""Strict loader for verified portable artifacts. Original joblib files are archival."""
from pathlib import Path
import hashlib,json
from importlib.metadata import version
import numpy as np
from portable_runtime import PortableModel
ROOT=Path(__file__).resolve().parent
VARIANTS={'operational':'model_metadata.json'}
def sha256_file(path):
 h=hashlib.sha256()
 with open(path,'rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def load_metadata(variant='operational'):
 if variant not in VARIANTS:raise ValueError('Unknown model variant')
 return json.loads((ROOT/VARIANTS[variant]).read_text(encoding='utf8'))
def checked_path(name):
 p=Path(name)
 if p.is_absolute() or not (ROOT/p).resolve().is_relative_to(ROOT):raise ValueError('Artifact path must remain inside package')
 return ROOT/p

def validate_model(model,meta):
 if not isinstance(model,PortableModel):raise TypeError('Expected verified PortableModel')
 c=model.config
 for key in ['features','feature_types','positive_class','model_version','numeric_features','categorical_features']:
  if c[key]!=meta[key]:raise ValueError('Model/metadata mismatch: '+key)
 contract=json.loads((ROOT.parents[3]/'feature_groups.json').read_text(encoding='utf8'));candidate=meta['candidate'];expected=contract['variants'][candidate]['features']
 if c['features']!=expected:raise ValueError('Authoritative feature group mismatch')
 if meta['feature_count']!=len(c['features']) or len(set(c['features']))!=len(c['features']):raise ValueError('Invalid feature count')
 if list(model.feature_names_in_)!=meta['features'] or list(model.classes_)!=[0,1] or meta['positive_class']!=1:raise ValueError('Invalid schema or positive class')
 if set(meta['feature_types'])!=set(meta['features']):raise ValueError('Incomplete feature types')
 if set(c['numeric_features'])|set(c['categorical_features'])!=set(c['features']) or set(c['numeric_features'])&set(c['categorical_features']):raise ValueError('Invalid feature partition')
 if any(meta['feature_types'][f]!='numeric' for f in c['numeric_features']) or any(meta['feature_types'][f]!='categorical' for f in c['categorical_features']):raise ValueError('Feature type mismatch')
 if c['source_model_sha256']!=meta['original_model_sha256']:raise ValueError('Source model fingerprint mismatch')
 if c['format_version']!=1 or c['classes']!=[0,1] or c['numeric_strategy']!='median' or c['categorical_strategy']!='constant' or c['handle_unknown']!='ignore' or c['missing_values']!='NaN' or c['sparse_format']!='csr' or c['output_dtype']!='float64':raise ValueError('Unsupported preprocessing configuration')
 if len(c['numeric_statistics'])!=len(c['numeric_features']) or not np.isfinite(c['numeric_statistics']).all():raise ValueError('Invalid numerical imputation state')
 if len(c['categories'])!=len(c['categorical_features']) or len(c['categorical_statistics'])!=len(c['categories']):raise ValueError('Invalid categorical state')
 if any(len(set(v))!=len(v) or not all(isinstance(s,str) for s in v) for v in c['categories']):raise ValueError('Invalid categorical mappings')
 if c['transformed_feature_count']!=len(c['numeric_features'])+sum(map(len,c['categories'])):raise ValueError('Invalid transformed feature count')
 if c['iteration_range']!=meta['iteration_range']:raise ValueError('Iteration range mismatch')

def load_model(variant='operational'):
 meta=load_metadata(variant)
 for lib,required in meta['runtime_library_versions'].items():
  actual=version(lib)
  if actual!=required:raise RuntimeError(f'{lib}: expected {required}, found {actual}')
 for key,hash_key in [('model_file','model_sha256'),('preprocessing_file','preprocessing_sha256'),('original_model_file','original_model_sha256')]:
  if sha256_file(checked_path(meta[key]))!=meta[hash_key]:raise ValueError('SHA-256 mismatch: '+key)
 c=json.loads(checked_path(meta['preprocessing_file']).read_text(encoding='utf8'))
 if c['variant']!=variant:raise ValueError('Model variant mismatch')
 model=PortableModel(checked_path(meta['model_file']),c);validate_model(model,meta)
 return model
