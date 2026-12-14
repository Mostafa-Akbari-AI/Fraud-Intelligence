import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {Workbook,SpreadsheetFile} from '@oai/artifact-tool';
const out=path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const data=JSON.parse(await fs.readFile(path.join(out,'evidence/research_data.json'),'utf8'));
const evidence=JSON.parse(await fs.readFile(path.join(out,'evidence/EVIDENCE_REGISTRY.json'),'utf8'));
const QA=path.join(out,'qa');await fs.mkdir(QA,{recursive:true});
function fillSheet(wb,name,title,headers,values,widths,source){
 const s=wb.worksheets.add(name);s.showGridLines=false;
 s.getRange('A1').values=[[title]];s.getRange('A1').format.font={name:'Arial',size:14,bold:true,color:'#132A46'};
 s.getRange('A3').values=[[source]];s.getRange('A3').format.font={name:'Arial',size:10,color:'#50637C'};
 s.getRangeByIndexes(4,0,1,headers.length).values=[headers];s.getRangeByIndexes(5,0,values.length,headers.length).values=values;
 const used=s.getRangeByIndexes(4,0,values.length+1,headers.length);used.format.font={name:'Arial',size:10,color:'#172B45'};used.format.wrapText=true;used.format.verticalAlignment='center';
 const head=s.getRangeByIndexes(4,0,1,headers.length);head.format.fill='#17385D';head.format.font={name:'Arial',size:10,bold:true,color:'#FFFFFF'};head.format.rowHeight=35;head.format.horizontalAlignment='center';
 widths.forEach((w,i)=>s.getRangeByIndexes(0,i,values.length+5,1).format.columnWidth=w);
 values.forEach((row,r)=>{const lines=Math.max(...row.map((v,i)=>Math.ceil(String(v??'').length/(widths[i]*.9))));s.getRangeByIndexes(r+5,0,1,headers.length).format.rowHeight=Math.min(160,Math.max(42,lines*14+12));if(r%2)s.getRangeByIndexes(r+5,0,1,headers.length).format.fill='#F1F5FB'});
 s.freezePanes.freezeRows(5);s.freezePanes.freezeColumns(2);return s;
}
async function exportChecked(wb,name,previews){
 wb.recalculate();
 const found=await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!',options:{useRegex:true,maxResults:20},maxChars:1500});
 console.log(name,'error scan',found.ndjson);
 for(const [sheet,range,suffix]of previews){const png=await wb.render({sheetName:sheet,range,scale:1.4,format:'png'});await fs.writeFile(path.join(QA,name+'_'+suffix+'.png'),new Uint8Array(await png.arrayBuffer()))}
 await (await SpreadsheetFile.exportXlsx(wb)).save(path.join(out,name+'.xlsx'));
}
const features=Workbook.create();
const values=data.features.map(f=>[f.index,f.feature,f.type,f.group,f.description,f.definition,f.history,f.source_cold_start,f.operational_handling,f.source]);
const s=fillSheet(features,'Features','Operational feature dictionary',['Index','Feature','Data type','Feature group','Meaning','Definition or rule','Historical information','Source cold-start note','Current NoGeo22 handling','Evidence'],values,[8,31,14,26,44,49,40,44,52,34],'31 original features; authoritative WP1 equations; fitted NoGeo22 handling and selected flags.');
s.getRange('A6:A36').setNumberFormat('0');
await exportChecked(features,'FEATURE_DICTIONARY',[['Features','A1:F11','definitions'],['Features','G5:J11','handling']]);
const tasks=Workbook.create();const vals=data.tasks.map(t=>[t.task,t.work_package,t.assigned_member,t.requirement,t.status,t.evidence,t.verification,t.remaining,t.source]);
const t=fillSheet(tasks,'Tasks','Task to evidence matrix',['Task','Work package','Assigned member','Internal requirement','Verified task status','Source evidence','Verification method','Remaining qualification','Source registry'],vals,[11,15,19,37,27,60,52,62,42],'Original internal28 assignments; current scope-specific evidence. Six historical model/study qualifications remain.');
t.getRange('A2').values=[['READY']];t.getRange('B2').formulas=[['=COUNTIF(E6:E33,"READY")']];t.getRange('D2').values=[['CONDITIONAL']];t.getRange('E2').formulas=[['=COUNTIF(E6:E33,"CONDITIONALLY READY")']];t.getRange('H2').values=[['TOTAL']];t.getRange('I2').formulas=[['=COUNTA(A6:A33)']];t.getRange('E6:E33').conditionalFormats.add('containsText',{text:'CONDITIONALLY READY',format:{fill:'#FFF1D9',font:{color:'#805512'}}});
tasks.recalculate();const before=[t.getRange('B2').values[0][0],t.getRange('E2').values[0][0],t.getRange('I2').values[0][0]];if(JSON.stringify(before)!=='[22,6,28]')throw Error('Task totals mismatch '+JSON.stringify(before));
t.getRange('E6').values=[['CONDITIONALLY READY']];tasks.recalculate();if(t.getRange('B2').values[0][0]!==21||t.getRange('E2').values[0][0]!==7)throw Error('Task count did not recalculate');t.getRange('E6').values=[['READY']];tasks.recalculate();
const check=await tasks.inspect({kind:'table',range:'Tasks!A1:E8',include:'values,formulas',tableMaxRows:8,tableMaxCols:5,maxChars:1800});console.log(check.ndjson);
const phase=data.corrective_items.map(t=>[t.item,t.requirement,t.status,t.evidence,t.qualification]);fillSheet(tasks,'WP3.1','Corrective release acceptance',['Item','Requirement','Status','Executed evidence','Qualification'],phase,[10,43,20,65,75],'Corrective F01-F16 requirements are separate from the original28 assignments.');
await exportChecked(tasks,'TASK_TO_EVIDENCE_MATRIX',[['Tasks','A1:E12','tasks'],['Tasks','F5:I10','traceability'],['WP3.1','A1:E13','correction']]);
await fs.writeFile(path.join(QA,'workbook_verification.json'),JSON.stringify({status:'PASS',feature_rows:data.features.length,task_rows:data.tasks.length,ready:22,conditional:6,recalculation_test:'PASS; changed D01 status then restored; totals updated 22/6 to 21/7 and back',rendered_ranges:5},null,2));
