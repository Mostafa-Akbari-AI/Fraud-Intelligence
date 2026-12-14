"""Assemble current app documentation and a self-contained research handoff."""
from pathlib import Path
import json,shutil,csv,hashlib
W=Path(__file__).resolve().parents[1];A=W/'application';D=W/'documentation';R=W.parent
def put(path,text):path.parent.mkdir(parents=True,exist_ok=True);path.write_text(text,encoding='utf8')
# Keep scientific materials at app root with explicit local image/evidence paths.
for path in D.glob('*.md'):
 if path.name=='README.md':continue
 text=path.read_text(encoding='utf8').replace('](figures/','](frontend/figures/').replace('](diagrams/','](docs/diagrams/').replace('](evidence/','](docs/science_evidence/')
 put(A/path.name,text)
for name in ['SCIENTIFIC_CLAIMS_REGISTRY.csv','FIGURE_INVENTORY.csv','REFERENCES_VERIFICATION.csv','CORRECTIVE_ACCEPTANCE_MATRIX.csv','references.bib','FEATURE_DICTIONARY.xlsx','TASK_TO_EVIDENCE_MATRIX.xlsx']:
 shutil.copyfile(D/name,A/name)
for name in ['Fraud_Intelligence_Scientific_Report.pdf','Fraud_Intelligence_Executive_Summary.pdf','Fraud_Intelligence_Project_Brief.pdf','Fraud_Intelligence_Final_Model_Selection_Report.pdf']:
 assert (D/name).is_file();shutil.copyfile(D/name,A/name)
shutil.copytree(D/'diagrams',A/'docs/diagrams',dirs_exist_ok=True);shutil.copytree(D/'evidence',A/'docs/science_evidence',dirs_exist_ok=True)
shutil.copyfile(D/'figures/development_calibration_methods.png',A/'frontend/figures/development_calibration_methods.png')
shutil.copytree(D/'figures',A/'frontend/figures',dirs_exist_ok=True)
inventory=list(csv.DictReader((D/'FIGURE_INVENTORY.csv').open()))
for row in inventory:
 for key in ['png','svg','pdf']:row[key]=row[key].replace('figures/','frontend/figures/').replace('diagrams/','docs/diagrams/')
with (A/'FIGURE_INVENTORY.csv').open('w',newline='',encoding='utf8') as f:w=csv.DictWriter(f,fieldnames=inventory[0]);w.writeheader();w.writerows(inventory)
for root,prefix in [(A,'frontend/'),(D,'')]:
 path=root/'CALIBRATION_AND_DECISION_POLICY.md'
 if '## Saved development reliability comparison' not in path.read_text(encoding='utf8'):
  with path.open('a',encoding='utf8') as f:f.write('\n## Saved development reliability comparison\n\n![Three methods on the identical method-selection block]('+prefix+'figures/development_calibration_methods.png)\n\nSaved identity, Platt and isotonic transformations; identical 43223-row method-selection block; no refitting.\n')
put(A/'docs/PROJECT_OVERVIEW.md','# Current project overview\n\nSee [README](../README.md) and [scientific report](../Fraud_Intelligence_Scientific_Report.pdf). WP3.1 corrects the complete behavioral ablation and selects NoGeo22 with its own frozen calibrated policy. Original Avisa frontend preserved.\n')
put(A/'docs/RESEARCH_REPRODUCTION.md','''# Research reproduction

Application startup never fits models or downloads datasets. The separate scientific documentation ZIP includes corrected17 native/portable/preprocessing artifacts, saved predictions, training log/configuration, selection program, frozen identities and current result tables. Full research replay requires the original hash-identified prepared-data snapshots and valid reused checkpoints preserved in the original WP1/WP2/WP3 archives. The archive is not a reconstruction of missing original raw CSVs. See [reproducibility report](../REPRODUCIBILITY_REPORT.md) and [source provenance](../SOURCE_PROVENANCE.json). The obsolete restore_research.py helper is not part of this release.
''')
put(A/'docs/JUDGES_QA.md','''# Research questions

Why17? WP1 defines14 behavioral features including two group-history ratios. Removing all14 from31 leaves17. Why NoGeo? The development fallback selected it with the highest recall and a small cost advantage when none reached90%; paired differences remain uncertain. Why can labelled fraud score low? Cold/partial history changes inputs and the classifier still makes genuine false negatives. The small personal-care case remains one. Is Test independent? No, it had been historically observed. Does SHAP prove fraud? No, it explains raw model margin. What changed visually? Scientific information and history/decision semantics; Avisa's layouts, navigation and base styles remain preserved. See the [selection report](../Fraud_Intelligence_Final_Model_Selection_Report.pdf) and [limits](../SCIENTIFIC_LIMITATIONS.md).
''')
put(A/'COMPETITION_DEMO_GUIDE.md','''# Local demonstration guide

Run setup.bat, then start_demo.bat. Open http://127.0.0.1:8001. Confirm the new isolated history and selected NoGeo model identity. Use the supplied sample CSV and inspect successes, partial errors, risk flags and actual SHAP dialog. Explain cold/partial-history warnings and the hypothetical nature of costs. Visit saved historical performance and current research comparisons. Use start_streamlit.bat for the companion interface. Stop launchers with Ctrl+C. A demonstration does not replace benchmark evaluation or competition participant/organizer review. No slides or video are included.
''')
for name,target in [('DEMO_CHECKLIST.md','COMPETITION_DEMO_GUIDE.md'),('COMPETITION_DEMO_SCRIPT.md','COMPETITION_DEMO_GUIDE.md'),('OFFICIAL_REQUIREMENTS.md','COMPETITION_COMPLIANCE.md'),('SCIENTIFIC_LIMITATIONS.md','SCIENTIFIC_LIMITATIONS.md'),('SYSTEM_ARCHITECTURE.md','SYSTEM_ARCHITECTURE.md'),('TEAM_CONTRIBUTIONS.md','TEAM_CONTRIBUTIONS.md')]:put(A/'docs'/name,'# Current document\n\nSee [current '+target+'](../'+target+'). Prior documents are preserved in the separate historical audit archive.\n')
put(A/'docs/LICENSING_CHECKLIST.md','# Rights review\n\nSee [third-party notices](../THIRD_PARTY_NOTICES.md) and [dataset provenance](../DATASET_AND_PROVENANCE.md). Dataset licensing and contributor/participant rights require review before redistribution. Generator MIT is not evidence of downstream data rights.\n')
rows=[{'id':'C01','issue':'Incomplete NoBehavior definition','resolution':'Remove all14 WP1 behavioral inputs; actually fit17','status':'VERIFIED'},{'id':'C02','issue':'Model binding and calibration','resolution':'Select controlled NoGeo22 on development and fit its own Platt/policy; coherent hashes','status':'VERIFIED'},{'id':'C03','issue':'Missing live history provenance','resolution':'Disclose cold/partial/provided context; strict past-only ledger; precise identifier validation','status':'VERIFIED'},{'id':'C04','issue':'Historical model database mismatch','resolution':'Reject mixed model histories without deletion; explicit separate workspace/migration','status':'VERIFIED'},{'id':'C05','issue':'Five original live results','resolution':'Separate reported and reconstructed evidence; one genuine complete-context miss; unknown original payloads','status':'QUALIFIED'},{'id':'C06','issue':'90% later development recall target','resolution':'None attained target; prespecified fallback and uncertainty disclosed','status':'QUALIFIED'},{'id':'C07','issue':'Fresh extraction and current regression','resolution':'Actual setup,three launchers,59 tests,native/portable/API/SHAP verified','status':'VERIFIED'}]
with (A/'INTEGRATION_FINDINGS.csv').open('w',newline='',encoding='utf8') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
provenance={'original_source_inventory':'docs/science_evidence/originals_verification.json','original_files_preserved':1639,'original_archive_fingerprints':'See SOURCE_INVENTORY.csv in scientific documentation ZIP','shared_contract':'feature_groups.json','frozen_identity':'docs/science_evidence/E10_operational_freeze.json','note':'Original release and corrected release are distinct; current app registry has one selected NoGeo22 checkpoint. Superseded19 is excluded and preserved separately.'}
freeze=[x for x in (D/'evidence').glob('*operational_freeze.json')];provenance['frozen_identity']='docs/science_evidence/'+freeze[0].name
put(A/'SOURCE_PROVENANCE.json',json.dumps(provenance,indent=2))
put(D/'README.md','''# Fraud Intelligence scientific documentation WP3.1 v2

Start with Fraud_Intelligence_Scientific_Report.pdf (editable DOCX and Markdown included), the final model-selection report, executive summary and one-page brief. The shared feature_groups.json defines all31 original and14 behavioral inputs, exact order/dtypes and valid variants. FEATURE_DICTIONARY.xlsx contains31 definitions and current selected-model handling. TASK_TO_EVIDENCE_MATRIX.xlsx separates the original28 assignments from corrective F01-F16 acceptance. Quantitative claims, sources, figures and reference verification have dedicated registries.

research/ preserves the actual corrected17 model, fitted preprocessing, portable export, validation predictions, training record/log and current four-candidate/calibration/selection/frozen Test outputs. research_scripts/ contains executed research and diagnosis source; private raw cases/context are deliberately omitted, so those original-user replays require the locally retained private fixtures. Training/reselection require the preserved original prepared-data/checkpoint directory layout and pinned environment. No complete raw CSV regeneration or independent cohort is claimed. The application ZIP runs without research datasets.

figures/ and diagrams/ contain300dpi PNG, SVG and vector PDF exports. evidence/ contains actual current execution/frozen records and sanitized identifier/SHAP traces. qa/ contains render, workbook and visual-review records. No original19 model or official current19 result row is included. Those files remain only in the separate historical audit ZIP and untouched original releases.

The final model is NoGeo22 + independently fitted Platt with q >=0.08557672005586488. None reached90% later development recall, so the prespecified fallback selected NoGeo; paired differences remain uncertain. Historical Test had been observed before this phase. Original sources and Avisa's frontend foundation are preserved. No public publication or deployment occurred. Dataset rights and participant/organizer review remain qualified.
''')
shutil.copyfile(W/'feature_groups.json',D/'feature_groups.json')
shutil.copytree(W/'research',D/'research',dirs_exist_ok=True)
shutil.copytree(W/'scripts',D/'research_scripts',dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__'))
for name in ['Fraud_Intelligence_Ablation_Correction_Report.md','Fraud_Intelligence_Live_Inference_Audit.md','Fraud_Intelligence_Final_Summary_FA.md']:
 shutil.copyfile(W/name,D/name);shutil.copyfile(W/name,A/name)
put(W/'historical_audit/SUPERSEDED.md','''# Superseded historical evidence only

The original NoBehavior19 ablation removed12 per-card features while incorrectly retaining amt_to_category_ratio and amt_to_job_ratio. It does not isolate absence of the full WP1 behavioral group. These original weights, predictions and R06/R07 results are retained unchanged for audit and are excluded from active runtime and official current comparisons. WP3.1 actually trained the corrected17-feature model. This separate archive also preserves prior application documents, which describe earlier releases and must not be used as current operational policy.
''')
print('Assembled current application documents and research documentation source')
