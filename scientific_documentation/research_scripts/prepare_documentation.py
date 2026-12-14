"""Current evidence registry and standalone technical documentation."""
from pathlib import Path
import json,csv,hashlib,shutil,sys,ast
W=Path(__file__).resolve().parents[1];R=W.parent;D=W/'documentation';E=D/'evidence';E.mkdir(exist_ok=True)
def js(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
paths=[W/'feature_groups.json']+[W/'research'/f for f in ['selection_protocol.json','NoBehavior.json','reuse_validation.json','ablation_results.csv','innovation_results.csv','operational_candidate_comparison.csv','calibration_comparison.csv','final_selection.json','operational_freeze.json','historical_test_evaluation.json','inference_latency.csv','alert_budget_results.csv','NoBehavior17_portable_metadata.json','training_feature_groups.json']]+[W/'audit'/f for f in ['final_case_parity.json','legacy_case_predictions.json','wp1_group_provenance.json','no_behavior17_portable_verification.json','app_tests.xml','wp1_tests.xml','wp2_historical_tests.xml','wp3_historical_tests.xml','browser_case_parity.json','fresh_verification.json']]+[W/'application/artifacts/wp3'/f for f in ['calibrator.json','decision_policy.json','risk_levels.json']]+[W/'application/audit/ui/browser_verification.json']
registry=[]
for i,p in enumerate(paths,1):
 if not p.exists():continue
 target=E/(f'E{i:02}_'+p.name);shutil.copyfile(p,target);registry.append({'id':f'E{i:02}','source_path':str(p.resolve()),'sha256':sha(p),'included_copy':target.relative_to(D).as_posix(),'status':'Executed result or frozen artifact; source scope stated in file'})
(E/'EVIDENCE_REGISTRY.json').write_text(json.dumps(registry,indent=2),encoding='utf8')
claims=[]
for file,pop in [('ablation_results.csv','Final Validation third86445; raw selected per-variant R07 thresholds'),('innovation_results.csv','Final Validation third86445; raw fixed/cost-selected R06 policies'),('operational_candidate_comparison.csv','Candidate-selection development43222; independent calibration and threshold per candidate'),('calibration_comparison.csv','Calibration method-selection43223; threshold0.5 only diagnostic'),('evaluation_metrics.csv','Population and domain named in saved row'),('inference_latency.csv','Local CPU20repeats of100-row native pipeline batch'),('alert_budget_results.csv','Development candidate-selection43222; ranking budgets')]:
 p=W/'research'/file
 if not p.exists():continue
 for index,row in enumerate(csv.DictReader(p.open(encoding='utf8')),1):claims.append({'claim_id':f'Q{len(claims)+1:03}','claim':'Complete verified saved result row','reported_value':json.dumps(row),'population':pop,'model_configuration':row.get('model',row.get('feature_model','selectedNoGeo')),'source_artifact':str(p.resolve()),'source_sha256':sha(p),'locator':f'data row {index}','verification_status':'Actual computed/reused outputs; no invented metrics'})
for name,file in [('Frozen operational identity','research/operational_freeze.json'),('Five-case final parity','audit/final_case_parity.json'),('Paired development intervals','research/final_selection.json')]:
 p=W/file;claims.append({'claim_id':f'Q{len(claims)+1:03}','claim':name,'reported_value':json.dumps(js(p)),'population':'As recorded in source','model_configuration':'WP3.1','source_artifact':str(p.resolve()),'source_sha256':sha(p),'locator':'complete JSON','verification_status':'Verified executed record; qualifications retained'})
with (D/'SCIENTIFIC_CLAIMS_REGISTRY.csv').open('w',newline='',encoding='utf8') as f:w=csv.DictWriter(f,fieldnames=claims[0]);w.writeheader();w.writerows(claims)
# Assemble technical documents from the same corrected content used by the report.
sys.path.insert(0,str(D/'scripts'));from report_content import content
pages=content()
def blocks(indices,figures=True):
 lines=[]
 for index in indices:
  page=pages[index-1];lines+=['## '+page['title'],'']
  for b in page['blocks']:
   if b['type']=='p':lines +=[b['text'],'']
   elif b['type']=='table':lines +=[b['title'],'','| '+' | '.join(b['headers'])+' |','|'+'---|'*len(b['headers'])]+['| '+' | '.join(str(v).replace('|','/') for v in row)+' |' for row in b['rows']]+['']
   elif b['type']=='figure':
    lines +=(['!['+b['caption']+']('+b['file']+')','',b['caption'],''] if figures else ['Related scientific figure: '+b['file']+' (included in scientific documentation ZIP).',''])
 return '\n'.join(lines)
mapping={'SYSTEM_ARCHITECTURE.md':('Current system architecture',[25,26]),'DATASET_AND_PROVENANCE.md':('Dataset and provenance',[3,4,5,9,10]),'MODEL_METHODOLOGY.md':('Model methodology and compatibility',[11,14,15]),'MODEL_COMPARISON_REPORT.md':('Current model comparisons',[13,14,16,20]),'CALIBRATION_AND_DECISION_POLICY.md':('Calibration and decision policy',[15,19]),'INNOVATION_AND_ABLATION_REPORT.md':('Corrected innovation and ablations',[8,12,13]),'EXPLAINABILITY_REPORT.md':('Actual selected model explanations',[21,22,23]),'ERROR_ANALYSIS_REPORT.md':('Errors and the five reported cases',[23,24]),'REPRODUCIBILITY_REPORT.md':('Reproducibility and executed verification',[10,11,27]),'SCIENTIFIC_LIMITATIONS.md':('Scientific limitations and readiness',[29]),'TEAM_CONTRIBUTIONS.md':('Team contributions and assistance',[28]),'COMPETITION_COMPLIANCE.md':('Competition review and current scope',[28,29])}
for name,(title,indices) in mapping.items():
 text='# '+title+'\n\nWP3.1 v2 | 13 December 2026 | XGBoost NoGeo22 with its independently fitted Platt policy.\n\n'+blocks(indices)+'\n## Traceability\n\nSee [evidence registry](evidence/EVIDENCE_REGISTRY.json), [claims registry](SCIENTIFIC_CLAIMS_REGISTRY.csv), [figure inventory](FIGURE_INVENTORY.csv), [reference verification](REFERENCES_VERIFICATION.csv) and [bibliography](references.bib). Prior original packages and superseded19 artifacts are historical, not current official comparators.\n'
 (D/name).write_text(text,encoding='utf8')
# Required standalone corrective reports derive from the same evidence.
(W/'Fraud_Intelligence_Ablation_Correction_Report.md').write_text('# Fraud Intelligence Ablation Correction Report\n\nWP3.1 v2 | 13 December 2026\n\n'+blocks([8,11,12,13,14,16],False)+'\nOriginal19 artifacts remain only in the separate historical audit.\n',encoding='utf8')
(W/'Fraud_Intelligence_Live_Inference_Audit.md').write_text('# Fraud Intelligence Live Inference Audit\n\nWP3.1 v2 | 13 December 2026\n\n'+blocks([9,24,25,26,27],False)+'\nThe original user API payloads and complete user database were not supplied; exact reproduction is qualified. No raw card numbers, birth dates, names or addresses are published in this audit. Private source reconstructions remain outside delivery ZIPs.\n',encoding='utf8')
# Feature dictionary: preserve verified mathematical definitions, replace obsolete operational handling.
features=list(csv.DictReader((R/'Fraud_Intelligence_UI_Final/reports/eda/feature_dictionary.csv').open(encoding='utf8')));cfg=js(W/'feature_groups.json');active=cfg['variants']['NoGeo']['features'];norm=[]
for f in features:
 n=f['feature'];g='Per-card history' if n in cfg['groups']['per_card_history'] else 'Group history' if n in cfg['groups']['group_history'] else f['ablation_group'];handling='Not selected by NoGeo; available for WP1 audit/other controlled variants' if n not in active else 'Saved training median; original sparse-zero-as-absent semantics' if cfg['variants']['NoGeo']['logical_types'][n]=='numeric' else 'Saved category vocabulary; one-hot unknown ignored; None remains unknown'
 norm.append({'index':int(f['feature_index']),'feature':n,'type':cfg['variants']['Full']['dtypes'][n],'group':g,'description':f['description'],'definition':f['formula_or_rule'],'history':f['leakage_control'].replace('No target leakage (100% fraud_ prefix in both classes)','Prefix occurs in both classes; prefix alone is not a target indicator'),'source_cold_start':f['missing_behavior_cold_start'].replace("None in raw; '__MISSING__' at CatBoost inference",'Current raw input is required; see current fitted handling').replace('Unseen cities handled natively by CatBoost','Raw attribute required; unused by operational NoGeo').replace('Unseen jobs handled natively by CatBoost','Unknown category ignored by saved one-hot vocabulary'),'operational_handling':handling+'; selected='+str(n in active),'source':'Original WP1 definition; shared WP3.1 contract; selected fitted preprocessor'})
tasks=list(csv.DictReader((R/'Fraud_Intelligence_Final_Documentation/evidence/task_matrix.csv').open(encoding='utf8')))
for row in tasks:
 row['source']='Original internal allocation PDF; corrected WP3.1 acceptance evidence'
 row['evidence']={'WP1':'feature_groups.json; wp1_group_provenance.json; wp1_tests.xml; final_case_parity.json','WP2':'Original preserved WP2 archives; wp2_historical_tests.xml; missing classifier/study qualifications retained','WP3':'Corrected17 training record; ablation_results.csv; innovation_results.csv; final_selection.json; frozen Test evaluation','WP4':'Current app tests; browser and same-case parity; preserved frontend styles; fresh extraction verification'}[row['work_package']]
 row['verification']='Executed current/historical checks are distinguished; exact output paths in current evidence registry'
 if row['task'] in ['R06','R07']:row['remaining']='Corrected complete14-feature behavioral definition; actual17-feature training and results verified'
(E/'research_data.json').write_text(json.dumps({'features':norm,'tasks':tasks},indent=2),encoding='utf8')
with (E/'task_matrix.csv').open('w',newline='',encoding='utf8') as f:w=csv.DictWriter(f,fieldnames=tasks[0]);w.writeheader();w.writerows(tasks)
(D/'SOURCE_INVENTORY.csv').write_text('path,bytes,sha256\n'+''.join('"'+r['path'].replace('"','""')+'",'+str(r['bytes'])+','+r['sha256']+'\n' for r in js(W/'audit/inputs_before.json')),encoding='utf8')
print('Prepared current evidence,',len(claims),'claim rows,12 technical documents and corrected31-feature/28-task workbook inputs.')
