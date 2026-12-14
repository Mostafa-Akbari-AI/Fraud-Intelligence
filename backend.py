"""Local-only transaction service. SQLite write locks make scoring/history atomic."""
from pathlib import Path
import os,sys,json,sqlite3,time,hashlib,csv,io,logging
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlparse,parse_qs,unquote
import pandas as pd
from contextlib import closing
ROOT=Path(__file__).resolve().parent
WP3=ROOT/'artifacts/wp3'
sys.path.insert(0,str(WP3))
from risk_assessment import assess_risk,bindings,model
from explainability import explain_transaction
from context import WP2
sys.path.insert(0,str(WP2/'upstream_pipeline/Fraud_Intelligence_Data_Engineering_Final'))
from src.pipeline import FraudFeaturePipeline,MODEL_FEATURES
from src.data_cleaning import REQUIRED_RAW_COLUMNS
OPERATIONAL_FEATURES=lambda: model().config['features']
DB=Path(os.environ.get('FRAUD_DB',str(ROOT/'data/transactions.sqlite3')))
class ModelHistoryMismatch(sqlite3.DatabaseError):pass

def connection():
 DB.parent.mkdir(parents=True,exist_ok=True)
 c=sqlite3.connect(DB,timeout=60);c.execute('CREATE TABLE IF NOT EXISTS transactions(id TEXT PRIMARY KEY, timestamp TEXT NOT NULL, raw TEXT NOT NULL, result TEXT NOT NULL, features TEXT NOT NULL)')
 columns=[row[1] for row in c.execute('PRAGMA table_info(transactions)')]
 if columns!=['id','timestamp','raw','result','features']:
  c.close();raise sqlite3.DatabaseError('Unsupported transaction schema; migrate a backup explicitly')
 identities=[row[0] for row in c.execute("SELECT DISTINCT json_extract(result,'$.model_identity') FROM transactions")]
 if identities and any(identity!=bindings()[0]['model_sha256'] for identity in identities):
  c.close();raise ModelHistoryMismatch('History belongs to a different model release. Use a new isolated workspace or explicit migration; existing history is not deleted.')
 c.execute('PRAGMA user_version=1');return c
def validate(raw):
 missing=[k for k in REQUIRED_RAW_COLUMNS if k not in raw or raw[k] is None or raw[k]=='']
 if missing:raise ValueError('Missing required fields: '+', '.join(missing))
 for k in ['trans_num','merchant','category','gender','city','state','job']:
  if not isinstance(raw[k],str) or not raw[k].strip() or raw[k]!=raw[k].strip():raise ValueError(k+' must be a nonempty unpadded string')
 for k in ['amt','lat','long','merch_lat','merch_long','city_pop']:
  if isinstance(raw[k],bool):raise ValueError(k+' must be numeric')
  v=float(raw[k])
  if not __import__('math').isfinite(v):raise ValueError(k+' must be finite')
  raw[k]=v
 if raw['amt']<0 or raw['city_pop']<0 or raw['city_pop']%1:raise ValueError('Amount/population invalid')
 for k in ['trans_date_trans_time','dob']:
  t=pd.Timestamp(raw[k])
  if pd.isna(t) or t.tzinfo is not None:raise ValueError(k+' requires a valid timezone-naive date')
  if k=='trans_date_trans_time' and (t.microsecond or t.nanosecond):raise ValueError('Use whole-second dataset timestamps to preserve causal context')
  raw[k]=str(t)
 if pd.Timestamp(raw['dob'])>pd.Timestamp(raw['trans_date_trans_time']):raise ValueError('Birth date is after transaction')
 if not isinstance(raw['cc_num'],str) or not raw['cc_num'].isdigit():raise ValueError('cc_num must preserve all digits as text; scientific notation is invalid and lost spreadsheet precision cannot be recovered')
 raw['zip']=str(raw['zip'])
 return {k:raw[k] for k in REQUIRED_RAW_COLUMNS}
def feature_pipeline(raw,history):
 """Use genuine optional history context; never infer context coverage from a fraud label."""
 from src.behavioral_features import TransactionHistoryState
 context_file=os.environ.get('FRAUD_HISTORY_CONTEXT')
 context=pd.DataFrame()
 if context_file:
  path=Path(context_file)
  context=pd.read_parquet(path) if path.suffix=='.parquet' else pd.read_csv(path,dtype={'cc_num':str,'trans_num':str})
  needed=['trans_num','cc_num','trans_date_trans_time','amt','category','job']
  if set(context.columns)!=set(needed):raise ValueError('History context must contain exactly six causal ledger columns, without labels')
  context=context[needed].copy();context['trans_date_trans_time']=pd.to_datetime(context.trans_date_trans_time,errors='raise')
  if context.trans_date_trans_time.dt.tz is not None:raise ValueError('History context must use dataset naive wall clock')
  if (context.trans_date_trans_time.dt.microsecond!=0).any() or (context.trans_date_trans_time.dt.nanosecond!=0).any():raise ValueError('History context must use whole-second dataset timestamps')
  if context.trans_num.duplicated().any():raise ValueError('Duplicate IDs in history context')
  if not context.cc_num.map(lambda v:isinstance(v,str) and v.isdigit()).all():raise ValueError('History card identifiers must preserve digit strings')
  if not context['amt'].map(lambda x:__import__('math').isfinite(float(x)) and float(x)>=0).all():raise ValueError('Invalid history amount')
  context=context[context.trans_date_trans_time<pd.Timestamp(raw['trans_date_trans_time'])]
 stored=pd.DataFrame(history)
 if len(stored):
  stored=stored[['trans_num','cc_num','trans_date_trans_time','amt','category','job']].copy();stored['trans_date_trans_time']=pd.to_datetime(stored.trans_date_trans_time)
  if len(context):
   overlap=context.merge(stored,on='trans_num',suffixes=('_context','_stored'))
   for name in ['cc_num','trans_date_trans_time','amt','category','job']:
    if len(overlap) and not (overlap[name+'_context']==overlap[name+'_stored']).all():raise ValueError('Conflicting history context and stored record')
  context=pd.concat([context,stored],ignore_index=True).drop_duplicates('trans_num')
 if len(context):context=context[context.trans_date_trans_time<pd.Timestamp(raw['trans_date_trans_time'])]
 rows=len(context);card_rows=int((context.cc_num==raw['cc_num']).sum()) if rows else 0
 status='cold_start' if rows==0 else 'provided_history_context' if context_file else 'partial_local_history'
 message=('Cold start: no preceding transactions are available. History-derived inputs use the saved missing-value handling; this is not a replay of the original dataset context.' if not rows else 'Historical context is limited to the supplied/stored preceding records; completeness is not guaranteed. Missing card or group baselines use saved preprocessing.')
 relevant=context[(context.cc_num==raw['cc_num'])|(context.category==raw['category'])|(context.job==raw['job'])] if rows else context
 if rows and not card_rows:message+=' No preceding records match this card identifier; card-level history is unavailable. Verify that every identifier digit was preserved.'
 state=TransactionHistoryState().ingest_dataframe(relevant)
 return FraudFeaturePipeline(state),{'status':status,'prior_records':rows,'prior_card_records':card_rows,'relevant_records':len(relevant),'coverage_verified':False,'message':message}

def analyze(raw):
 raw=validate(dict(raw));canonical=json.dumps(raw,sort_keys=True,allow_nan=False)
 c=connection()
 try:
  c.execute('BEGIN IMMEDIATE')
  old=c.execute('SELECT raw,result FROM transactions WHERE id=?',(raw['trans_num'],)).fetchone()
  if old:
   if old[0]!=canonical:raise FileExistsError('Transaction ID conflicts with stored content')
   result=json.loads(old[1])
   if result.get('model_identity')!=bindings()[0]['model_sha256']:raise FileExistsError('Stored assessment belongs to an earlier model release; use a new isolated database or explicit migration')
   result['identical_retry']=True;c.rollback();return result
  # Global category/job ratios require all prior records, not only this card.
  history=[json.loads(r[0]) for r in c.execute('SELECT raw FROM transactions ORDER BY timestamp,id')]
  if history and raw['trans_date_trans_time']<max(r['trans_date_trans_time'] for r in history):raise ValueError('Out-of-order transaction; submit chronological batches to preserve history')
  pipe,context_info=feature_pipeline(raw,history)
  f=pipe.transform_single(raw);f.insert(0,'transaction_id',raw['trans_num'])
  started=time.perf_counter();result=assess_risk(f)[0];result['inference_ms']=(time.perf_counter()-started)*1000
  result['history_context']=context_info
  result['warnings'].append(context_info['message'])
  result['temporal_context']={'is_weekend':pd.Timestamp(raw['trans_date_trans_time']).dayofweek>=5,'is_night':pd.Timestamp(raw['trans_date_trans_time']).hour<6}
  result.update(amount=raw['amt'],timestamp=raw['trans_date_trans_time'],identical_retry=False,model_version=bindings()[0]['model_version'],explanation_available=True,processing_status='stored',history_available=bool(context_info['prior_records']))
  feature_json=f.drop(columns='transaction_id').to_json(orient='records',double_precision=15)
  c.execute('INSERT INTO transactions VALUES(?,?,?,?,?)',(raw['trans_num'],raw['trans_date_trans_time'],canonical,json.dumps(result),feature_json));c.commit();return result
 except Exception:c.rollback();raise
 finally:c.close()
def rows(query='',risk='',limit=100,offset=0):
 with closing(connection()) as c:
  found=[json.loads(r[0]) for r in c.execute("SELECT result FROM transactions WHERE id LIKE ? AND (?='' OR json_extract(result,'$.risk_level')=?) ORDER BY timestamp DESC,id LIMIT ? OFFSET ?",('%'+query+'%',risk,risk,min(1000,max(1,limit)),max(0,offset)))]
 return found
def explanation(identifier):
 with closing(connection()) as c:r=c.execute('SELECT features FROM transactions WHERE id=?',(identifier,)).fetchone()
 if not r:raise KeyError('Transaction not found')
 f=pd.DataFrame(json.loads(r[0]));f=f[MODEL_FEATURES];f.insert(0,'transaction_id',identifier)
 # Restore the categorical null semantics after JSON round trip.
 from src.pipeline import enforce_feature_schema
 checked=enforce_feature_schema(f.drop(columns='transaction_id'));checked.insert(0,'transaction_id',identifier)
 result=explain_transaction(checked)
 result['feature_values']=json.loads(checked.drop(columns='transaction_id').to_json(orient='records'))[0]
 return result
def summary():
 with closing(connection()) as c:
  values=[json.loads(r[0]) for r in c.execute('SELECT result FROM transactions')]
 return dict(unflagged=sum(not r['predicted_class'] for r in values),high_risk=sum(r['risk_level'] in ['High','Critical'] for r in values),total=len(values),flagged=sum(r['predicted_class'] for r in values),amount=sum(r['amount'] for r in values),flagged_amount=sum(r['amount'] for r in values if r['predicted_class']),risk_distribution={k:sum(r['risk_level']==k for r in values) for k in ['Low','Medium','High','Critical']},timeline={d:sum(r['timestamp'][:10]==d for r in values) for d in sorted({r['timestamp'][:10] for r in values})},source='Stored operational model predictions; not confirmed fraud')

def process_batch(records):
 """Validate before chronological ordering; commit per valid row, preserve input indexes."""
 if not isinstance(records,list) or not 1<=len(records)<=200:raise ValueError('Batch must contain 1..200 rows')
 prepared=[];results=[]
 for index,record in enumerate(records):
  if not isinstance(record,dict):raise ValueError('Every batch row must be an object')
  try:prepared.append((index,validate(dict(record))))
  except (ValueError,TypeError,KeyError) as e:results.append({'input_row':index+1,'transaction_id':record.get('trans_num'),'error':str(e)})
 for index,record in sorted(prepared,key=lambda pair:(pd.Timestamp(pair[1]['trans_date_trans_time']),pair[0])):
  try:results.append({'input_row':index+1,'result':analyze(record)})
  except (ValueError,TypeError,FileExistsError) as e:results.append({'input_row':index+1,'transaction_id':record.get('trans_num'),'error':str(e)})
 results.sort(key=lambda row:row['input_row']);success=sum('result' in row for row in results);failure=len(results)-success
 return {'results':results,'partial_success':bool(success and failure),'success_count':success,'failure_count':failure}

def parse_csv(body):
 if not body or not body.strip():raise ValueError('CSV is empty')
 try:
  reader=csv.DictReader(io.StringIO(body.decode('utf-8-sig')))
  if not reader.fieldnames or len(reader.fieldnames)!=len(set(reader.fieldnames)):raise ValueError('CSV headers missing or duplicated')
  missing=set(REQUIRED_RAW_COLUMNS)-set(reader.fieldnames)
  if missing:raise ValueError('CSV missing required columns: '+', '.join(sorted(missing)))
  records=[]
  for row in reader:
   if None in row or any(v is None for v in row.values()):raise ValueError('CSV row width does not match header')
   records.append(row)
   if len(records)>200:raise ValueError('Batch maximum is 200 rows')
  if not records:raise ValueError('CSV has no transaction rows')
  return records
 except UnicodeError as e:raise ValueError('CSV must be UTF-8') from e

class Handler(BaseHTTPRequestHandler):
 def respond(self,value,status=200,kind='application/json'):
  data=json.dumps(value,allow_nan=False).encode() if kind=='application/json' else value if isinstance(value,bytes) else value.encode()
  self.send_response(status);self.send_header('Content-Type',kind);self.send_header('Content-Length',str(len(data)));self.send_header('X-Content-Type-Options','nosniff');self.end_headers();self.wfile.write(data)
 def do_GET(self):
  try:
   u=urlparse(self.path);p=unquote(u.path);q=parse_qs(u.query)
   if p=='/health':return self.respond(dict(status='ok',model=bindings()[0]['model_id'],threshold=bindings()[0]['threshold']))
   if p=='/api/v1/schema':return self.respond(dict(required=REQUIRED_RAW_COLUMNS,features=MODEL_FEATURES,timezone='dataset naive wall clock',batch_limit=200))
   if p=='/api/v1/model/info':return self.respond(bindings()[0])
   if p=='/api/v1/dashboard/summary' or p=='/api/v1/analytics':return self.respond(summary())
   if p=='/api/v1/demo':return self.respond(pd.read_csv(ROOT/'data/samples/sample_transactions.csv',dtype={'cc_num':str,'zip':str}).to_dict('records'))
   if p=='/api/v1/template':return self.respond(','.join(REQUIRED_RAW_COLUMNS)+'\n',kind='text/csv')
   if p=='/api/v1/evaluation/metrics':return self.respond(pd.read_csv(W3/'evaluation_metrics.csv').to_dict('records'))
   if p=='/api/v1/reports':return self.respond([x.name for x in WP3.glob('*.csv')])
   if p=='/api/v1/export':
    out=io.StringIO()
    with closing(connection()) as c:items=[json.loads(r[0]) for r in c.execute('SELECT result FROM transactions ORDER BY timestamp,id')]
    if items:
     w=csv.DictWriter(out,fieldnames=items[0].keys());w.writeheader()
     for item in items:w.writerow({k:('\"'+v if isinstance(v,str) and v.startswith(('=','+','-','@')) else v) for k,v in item.items()})
    return self.respond(out.getvalue(),kind='text/csv')
   if p=='/api/v1/transactions':return self.respond(rows(q.get('search',[''])[0],q.get('risk',[''])[0],int(q.get('limit',[100])[0]),int(q.get('offset',[0])[0])))
   if p.startswith('/api/v1/transactions/'):
    identifier=p.split('/')[4]
    if p.endswith('/explanation'):return self.respond(explanation(identifier))
    with closing(connection()) as c:r=c.execute('SELECT result FROM transactions WHERE id=?',(identifier,)).fetchone()
    if not r:raise KeyError('Transaction not found')
    return self.respond(json.loads(r[0]))
   file=(ROOT/'frontend'/p.lstrip('/')).resolve() if p!='/' else ROOT/'frontend/index.html'
   if not file.is_relative_to(ROOT/'frontend') or not file.is_file():raise KeyError('Not found')
   import mimetypes
   return self.respond(file.read_bytes(),kind=mimetypes.guess_type(file)[0] or 'application/octet-stream')
  except KeyError as e:self.respond({'error':str(e)},404)
  except (ValueError,TypeError) as e:self.respond({'error':str(e)},422)
  except Exception:logging.exception('GET failed');self.respond({'error':'Internal error; see server log'},500)
 def do_POST(self):
  try:
   length=int(self.headers.get('Content-Length','0'))
   if length<=0 or length>2_000_000:return self.respond({'error':'Body must be 1..2000000 bytes'},413)
   body=self.rfile.read(length);p=urlparse(self.path).path
   if p=='/api/v1/predict':return self.respond(analyze(json.loads(body)),201)
   if p=='/api/v1/predict/batch':
    records=parse_csv(body) if 'text/csv' in self.headers.get('Content-Type','') else json.loads(body)
    return self.respond(process_batch(records))
   raise KeyError('Not found')
  except FileExistsError as e:self.respond({'error':str(e)},409)
  except (ValueError,TypeError) as e:self.respond({'error':str(e)},422)
  except KeyError as e:self.respond({'error':str(e)},404)
  except Exception:logging.exception('Prediction failed');self.respond({'error':'Prediction failed; nothing registered'},500)
W3=WP3
if __name__=='__main__':
 logging.basicConfig(level=logging.INFO);t=time.perf_counter();bindings();model();connection().close();logging.info('Ready in %.3fs',time.perf_counter()-t)
 ThreadingHTTPServer(('127.0.0.1',int(os.environ.get('PORT','8000'))),Handler).serve_forever()
