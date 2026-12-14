"""Recover submitted-case identities and compare causal features without using labels for selection."""
from pathlib import Path
import sys,json,time
import numpy as np,pandas as pd
W=Path(__file__).resolve().parents[1];R=W.parent;D=R/'wp1_source/Fraud_Intelligence_Data_Engineering_Final';sys.path.insert(0,str(D))
from src.pipeline import FraudFeaturePipeline,MODEL_FEATURES
from src.behavioral_features import TransactionHistoryState
cases=[
['e9989706afb4b7b0b346fd8b69fe6146','10/8/2020 22:32','6.59725E+15','fraud_Hickle Group','shopping_pos',798.05,'M','Whittemore','IA','50598',43.0261,-94.4064,912,'Optometrist','5/16/1968',43.062934,-94.974793],
['f81258ae7af8711cb75156ca356015ed','12/5/2020 22:09','4.29274E+18','fraud_Hills-Boyer','personal_care',21.28,'M','Great Mills','MD','20634',38.2674,-76.4954,5927,'Art therapist','6/9/1973',37.429174,-77.079914],
['6736d580fbae1911b7f3117b1daedbc7','6/30/2020 23:16','5.71844E+11','fraud_Haley, Jewess and Bechtelar','shopping_pos',917.97,'F','Louisville','KY','40202',38.2507,-85.7476,736284,'Engineering geologist','4/2/1952',37.6226,-85.912793],
['c2a4a1fc199b9e710c6959b9d2f7a4f1','7/20/2020 3:05','3.75534E+14','fraud_Swift, Bradtke and Marquardt','grocery_net',8.39,'M','Doe Hill','VA','24433',38.4207,-79.4629,99,'Dance movement psychotherapist','3/28/1986',38.424982,-79.419165],
['562c70063fd7a6e9f17835c941379742','9/27/2020 3:14','6.59394E+15','fraud_Mohr-Bayer','shopping_net',1030.02,'F','Azusa','CA','91702',34.1248,-117.9031,59705,'Civil Service fast streamer','6/23/1983',33.782994,-118.279099]]
columns=['trans_num','trans_date_trans_time','cc_num','merchant','category','amt','gender','city','state','zip','lat','long','city_pop','job','dob','merch_lat','merch_long'];raws=[dict(zip(columns,z)) for z in cases]
# Minimal causal ledger consists solely of actually available identifiers, timestamps, amounts, category and job.
parts=[];source={};offset=0
for split in ['train','val','test']:
 meta=pd.read_parquet(D/f'prepared_data/{split}_metadata.parquet');x=pd.read_parquet(D/f'prepared_data/X_{split}.parquet');p=pd.DataFrame({'trans_num':meta.trans_num,'cc_num':meta.cc_num.astype(str),'trans_date_trans_time':meta.trans_date_trans_time,'amt':meta.amt,'category':x.category,'job':x.job});parts.append(p)
 for i,raw in enumerate(raws):
  found=np.flatnonzero(meta.trans_num.to_numpy()==raw['trans_num'])
  if len(found):source[i]=(split,int(found[0]),meta.iloc[found[0]],x.iloc[found[0]])
ledger=pd.concat(parts,ignore_index=True);results=[];features=[]
for i,raw in enumerate(raws):
 if i not in source:results.append({'case':i+1,'status':'ID_NOT_FOUND'});continue
 split,index,m,offline=source[i];corrected=dict(raw);corrected['cc_num']=str(m.cc_num);corrected['trans_date_trans_time']=str(m.trans_date_trans_time);corrected['dob']=str(pd.to_datetime(raw['dob'],format='%m/%d/%Y').date())
 previous=ledger[ledger.trans_date_trans_time<pd.Timestamp(m.trans_date_trans_time)]
 # Irrelevant cards need not occupy state; their category/job records still contribute global totals.
 target_card=str(m.cc_num);target_category=str(corrected['category']);target_job=str(corrected['job']);needed=previous[(previous.cc_num==target_card)|(previous.category==target_category)|(previous.job==target_job)]
 state=TransactionHistoryState().ingest_dataframe(needed);full=FraudFeaturePipeline(state).transform_single(corrected);cold=FraudFeaturePipeline().transform_single(corrected);diff=[]
 for name in MODEL_FEATURES:
  a=offline[name];b=full[name].iloc[0]
  same=(pd.isna(a) and pd.isna(b)) or (isinstance(a,str) and a==b) or (not isinstance(a,str) and np.isclose(float(a),float(b),rtol=1e-10,atol=1e-8,equal_nan=True))
  if not same:diff.append({'feature':name,'offline':str(a),'live_complete':str(b)})
 cold_diffs=[f for f in MODEL_FEATURES if not ((pd.isna(offline[f]) and pd.isna(cold[f].iloc[0])) or str(offline[f])==str(cold[f].iloc[0]) or (not isinstance(offline[f],str) and np.isclose(float(offline[f]),float(cold[f].iloc[0]),rtol=1e-10,atol=1e-8,equal_nan=True)))]
 results.append({'case':i+1,'split':split,'row_index':index,'provided_card_scientific_notation':True,'exact_card_recovered_by_id':True,'provided_minute_matches':pd.to_datetime(raw['trans_date_trans_time'],format='%m/%d/%Y %H:%M')==pd.Timestamp(m.trans_date_trans_time).floor('min'),'original_timestamp_seconds':int(pd.Timestamp(m.trans_date_trans_time).second),'complete_history_rows':len(previous),'relevant_causal_records':len(needed),'feature_mismatches_complete':diff,'cold_start_different_features':cold_diffs,'note':'Canonical identifier/timestamp reconstruction is a separate diagnostic, not proof of actual original API payload; original per-case UI scores and risk mapping unavailable.'})
 features.append({'case':i+1,'raw_pasted':raw,'canonical_reconstruction':corrected,'offline':{k:(None if pd.isna(v) else v.item() if hasattr(v,'item') else v) for k,v in offline.items()},'complete_live':json.loads(full.to_json(orient='records'))[0],'cold_live':json.loads(cold.to_json(orient='records'))[0]})
 print('CASE',i+1,'complete mismatches',diff,'cold features differing',len(cold_diffs),flush=True)
(W/'audit/reported_cases_feature_audit.json').write_text(json.dumps(results,indent=2),encoding='utf8');(W/'audit/private_reported_cases.json').write_text(json.dumps(features,indent=2),encoding='utf8');print('Feature-only investigation complete; no labels or model outputs used for selection.',flush=True)
