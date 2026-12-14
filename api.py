"""Typed HTTP adapter over the integrated transaction service."""
from pathlib import Path
from contextlib import asynccontextmanager
import csv,io,json
from typing import Annotated
from fastapi import FastAPI,HTTPException,Request
from fastapi.responses import FileResponse,Response
from fastapi.staticfiles import StaticFiles
from pydantic import create_model,ConfigDict,field_validator,BaseModel
from typing import Any,Literal
import sqlite3
from fastapi.responses import JSONResponse
import backend as b
fields={name:(str if name not in ['amt','lat','long','merch_lat','merch_long','city_pop'] else float,...) for name in b.REQUIRED_RAW_COLUMNS}
def reject_boolean(cls,value):
 if isinstance(value,bool):raise ValueError('Numeric fields cannot be boolean')
 return value
RawTransaction=create_model('RawTransaction',__config__=ConfigDict(extra='forbid'),__validators__={'numeric_bool':field_validator('amt','lat','long','merch_lat','merch_long','city_pop',mode='before')(reject_boolean)},**fields)
class Assessment(BaseModel):
 model_config=ConfigDict(extra='allow')
 transaction_id:str
 raw_probability:float
 calibrated_probability:float
 risk_score:float
 predicted_class:Literal[0,1]
 risk_level:Literal['Low','Medium','High','Critical']
 decision_threshold:float
 model_identity:str
 calibration_identity:str
 policy_version:str
 warnings:list[str]
 timestamp:str
 amount:float
 processing_status:str
class BatchResponse(BaseModel):
 results:list[dict[str,Any]]
 partial_success:bool
 success_count:int
 failure_count:int
@asynccontextmanager
async def lifespan(app):
 b.bindings();b.model();b.connection().close()
 yield
app=FastAPI(lifespan=lifespan,title='Fraud Intelligence local research API',version='3.1.0')
@app.exception_handler(sqlite3.Error)
async def storage_error(request,error):return JSONResponse(status_code=503,content={'error':'STORAGE_UNAVAILABLE','detail':str(error) if isinstance(error,b.ModelHistoryMismatch) else 'Storage operation failed; no success is implied'})
@app.exception_handler(FileNotFoundError)
async def artifact_error(request,error):return JSONResponse(status_code=503,content={'error':'ARTIFACT_UNAVAILABLE','detail':'Required artifact missing; no substitute model is used'})
def call(function,*args,**kwargs):
 try:return function(*args,**kwargs)
 except FileExistsError as e:raise HTTPException(409,str(e)) from e
 except KeyError as e:raise HTTPException(404,str(e)) from e
 except (ValueError,TypeError) as e:raise HTTPException(422,str(e)) from e
@app.get('/health')
def health():return {'status':'ok','model':b.bindings()[0]['model_id'],'threshold':b.bindings()[0]['threshold']}
@app.get('/api/v1/model/info')
def info():return b.bindings()[0]
@app.get('/api/v1/schema')
def schema():return {'required':b.REQUIRED_RAW_COLUMNS,'features':b.OPERATIONAL_FEATURES(),'engineered_features':b.MODEL_FEATURES,'timezone':'dataset naive wall clock','batch_limit':200}
@app.get('/api/v1/demo')
def demo():return b.pd.read_csv(b.ROOT/'data/samples/sample_transactions.csv',dtype={'cc_num':str,'zip':str}).to_dict('records')
@app.post('/api/v1/predict',status_code=201,response_model=Assessment)
def predict(transaction:RawTransaction):return call(b.analyze,transaction.model_dump())
@app.post('/api/v1/predict/batch',response_model=BatchResponse)
async def batch(request:Request):
 body=bytearray()
 async for chunk in request.stream():
  body.extend(chunk)
  if len(body)>2000000:raise HTTPException(413,'Maximum 2 MB')
 body=bytes(body)
 try:records=b.parse_csv(body) if 'text/csv' in request.headers.get('content-type','') else json.loads(body)
 except (ValueError,UnicodeError) as e:raise HTTPException(422,str(e)) from e
 return call(b.process_batch,records)
@app.get('/api/v1/transactions')
def history(search:str='',risk:str='',limit:int=100,offset:int=0):return b.rows(search,risk,limit,offset)
@app.get('/api/v1/transactions/{identifier}/explanation')
def explanation(identifier:str):return call(b.explanation,identifier)
@app.get('/api/v1/transactions/{identifier}')
def detail(identifier:str):
 with b.closing(b.connection()) as c:record=c.execute('SELECT result FROM transactions WHERE id=?',(identifier,)).fetchone()
 if not record:raise HTTPException(404,'Transaction not found')
 return json.loads(record[0])
@app.get('/api/v1/dashboard/summary')
def dashboard():return b.summary()
@app.get('/api/v1/evaluation/metrics')
def evaluation():return b.pd.read_csv(b.WP3/'evaluation_metrics.csv').to_dict('records')
@app.get('/api/v1/template')
def template():return Response(','.join(b.REQUIRED_RAW_COLUMNS)+'\n',media_type='text/csv')
@app.get('/api/v1/export')
def export():
 with b.closing(b.connection()) as c:items=[json.loads(r[0]) for r in c.execute('SELECT result FROM transactions ORDER BY timestamp,id')]
 out=io.StringIO()
 if items:
  writer=csv.DictWriter(out,fieldnames=list(items[0]));writer.writeheader()
  for item in items:writer.writerow({k:("'"+v if isinstance(v,str) and v.startswith(('=','+','-','@')) else v) for k,v in item.items()})
 return Response(out.getvalue(),media_type='text/csv',headers={'Content-Disposition':'attachment; filename=transactions.csv'})
@app.get('/api/v1/sample.csv')
def sample_csv():return FileResponse(b.ROOT/'data/samples/sample_transactions.csv',media_type='text/csv',filename='demo_transactions.csv')
import ui_service as ui
@app.get('/api/v1/ui/context')
def ui_context():return ui.context()
@app.get('/api/v1/ui/history')
def ui_history(search:str='',risk:str='',decision:str='',start:str='',end:str='',sort:str='timestamp',direction:str='desc',limit:int=25,offset:int=0):
 return call(ui.history,search,risk,decision,start,end,sort,direction,limit,offset)
@app.get('/api/v1/ui/analytics')
def ui_analytics():return ui.analytics()
@app.get('/api/v1/ui/research')
def ui_research():return ui.research()
app.mount('/',StaticFiles(directory=b.ROOT/'frontend',html=True),name='frontend')
