"""Build the editable scientific report and the matching Markdown source."""
from pathlib import Path
import json,csv,re,os
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image
from report_content import content
OUT=Path(__file__).resolve().parents[1]
NAVY='17385D';LIGHT='F1F5FB';GRAY='D9D9D9'
def field(p,instruction):
 r=p.add_run();a=OxmlElement('w:fldChar');a.set(qn('w:fldCharType'),'begin');r._r.append(a);t=OxmlElement('w:instrText');t.set(qn('xml:space'),'preserve');t.text=instruction;r._r.append(t);b=OxmlElement('w:fldChar');b.set(qn('w:fldCharType'),'end');r._r.append(b)
def link(p,text,url):
 rel=p.part.relate_to(url,'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink',is_external=True);h=OxmlElement('w:hyperlink');h.set(qn('r:id'),rel);r=OxmlElement('w:r');pr=OxmlElement('w:rPr');color=OxmlElement('w:color');color.set(qn('w:val'),'245EA2');pr.append(color);r.append(pr);t=OxmlElement('w:t');t.text=text;r.append(t);h.append(r);p._p.append(h)
def table(doc,item,number):
 cap=doc.add_paragraph(f'Table {number}. '+item['title'],style='Caption');cap.paragraph_format.keep_with_next=True
 t=doc.add_table(rows=1,cols=len(item['headers']));t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
 widths=item.get('widths') or [6.3/len(item['headers'])]*len(item['headers']);scale=6.7/sum(widths);widths=[x*scale for x in widths]
 for i,(cell,h) in enumerate(zip(t.rows[0].cells,item['headers'])):cell.text=str(h);cell.width=Inches(widths[i])
 repeat=OxmlElement('w:tblHeader');t.rows[0]._tr.get_or_add_trPr().append(repeat)
 for row in item['rows']:
  cells=t.add_row().cells
  for i,(cell,value) in enumerate(zip(cells,row)):cell.text=str(value);cell.width=Inches(widths[i])
 for ri,row in enumerate(t.rows):
  for ci,cell in enumerate(row.cells):
   cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER;tcpr=cell._tc.get_or_add_tcPr();shading=OxmlElement('w:shd');shading.set(qn('w:fill'),NAVY if ri==0 else ('FFFFFF' if ri%2 else LIGHT));tcpr.append(shading)
   margins=OxmlElement('w:tcMar')
   for edge in ['top','left','bottom','right']:
    el=OxmlElement('w:'+edge);el.set(qn('w:w'),'70');el.set(qn('w:type'),'dxa');margins.append(el)
   tcpr.append(margins);borders=OxmlElement('w:tcBorders')
   for edge in ['top','left','bottom','right']:
    el=OxmlElement('w:'+edge);el.set(qn('w:val'),'single');el.set(qn('w:sz'),'4');el.set(qn('w:color'),GRAY);borders.append(el)
   tcpr.append(borders)
   for p in cell.paragraphs:
    p.paragraph_format.space_before=Pt(0);p.paragraph_format.space_after=Pt(1);p.paragraph_format.line_spacing=1.03
    if ri==0 or (ci>0 and len(cell.text)<24):p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    for r in p.runs:r.font.name='Arial';r.font.size=Pt(9.2);r.font.bold=ri==0;r.font.color.rgb=RGBColor.from_string('FFFFFF' if ri==0 else '142335')
 doc.add_paragraph().paragraph_format.space_after=Pt(1)
def build():
 pages=content();selection=os.environ.get('REPORT_SELECTION')=='1';stem='Fraud_Intelligence_Final_Model_Selection_Report' if selection else 'Fraud_Intelligence_Scientific_Report'
 if selection:pages=[pages[i-1] for i in [1,8,10,11,12,13,14,15,16,17,20,24,27,29,30]]
 doc=Document();sec=doc.sections[0];sec.page_width=Inches(8.2677);sec.page_height=Inches(11.6929);sec.top_margin=Inches(.7);sec.bottom_margin=Inches(.68);sec.left_margin=Inches(.78);sec.right_margin=Inches(.78);sec.header_distance=Inches(.28);sec.footer_distance=Inches(.3)
 styles=doc.styles
 for name in ['Normal','Title','Subtitle','Heading 1','Heading 2','Caption']:
  st=styles[name];st.font.name='Arial';st.font.color.rgb=RGBColor(0,0,0)
 styles['Normal'].font.size=Pt(10.2);styles['Normal'].paragraph_format.line_spacing=1.1;styles['Normal'].paragraph_format.space_after=Pt(7)
 title_ppr=styles['Title']._element.get_or_add_pPr();border=title_ppr.find(qn('w:pBdr'));title_ppr.remove(border) if border is not None else None
 styles['Title'].font.size=Pt(29);styles['Title'].font.bold=True;styles['Title'].paragraph_format.space_after=Pt(18)
 styles['Subtitle'].font.size=Pt(17);styles['Subtitle'].paragraph_format.space_after=Pt(18)
 styles['Heading 1'].font.size=Pt(17);styles['Heading 1'].font.bold=True;styles['Heading 1'].paragraph_format.space_before=Pt(0);styles['Heading 1'].paragraph_format.space_after=Pt(11)
 styles['Heading 2'].font.size=Pt(11.5);styles['Heading 2'].font.bold=True;styles['Heading 2'].paragraph_format.space_before=Pt(9);styles['Heading 2'].paragraph_format.space_after=Pt(6)
 styles['Caption'].font.size=Pt(8.7);styles['Caption'].font.italic=False;styles['Caption'].font.color.rgb=RGBColor.from_string('354C69');styles['Caption'].paragraph_format.space_after=Pt(10)
 for name in ['TOC 1','TOC 2']:
  if name in styles:styles[name].font.name='Arial';styles[name].font.size=Pt(10);styles[name].paragraph_format.space_after=Pt(3)
 sec.header.paragraphs[0].text='FRAUD INTELLIGENCE  /  SCIENTIFIC REPORT'
 for r in sec.header.paragraphs[0].runs:r.font.name='Arial';r.font.size=Pt(8);r.font.color.rgb=RGBColor(0,0,0)
 foot=sec.footer.paragraphs[0];foot.paragraph_format.tab_stops.add_tab_stop(Inches(5.7));foot.add_run('WP3.1  v2   13 December 2026\t');field(foot,' PAGE ');foot.add_run(' / ');field(foot,' NUMPAGES ')
 for r in foot.runs:r.font.size=Pt(8);r.font.name='Arial'
 doc.core_properties.author='Fraud Intelligence team';doc.core_properties.title='Fraud Intelligence Scientific Report';doc.core_properties.subject='Evidence-driven synthetic transaction fraud research and local prototype';doc.core_properties.comments='AI-assisted documentation for team and mentor review. Corrective model selection and actual verification; original releases preserved.'
 doc.add_paragraph('Fraud Intelligence',style='Title');doc.add_paragraph('Corrected behavioral ablation and calibrated NoGeo risk aware decision support',style='Subtitle');doc.add_paragraph('iWISE 2026\nAI and Web Programming Challenge 13')
 doc.add_paragraph('Mostafa\nRaha\nRadmehr\nAvisa')
 doc.add_paragraph(('Final model selection report' if selection else 'Scientific documentation')+' WP3.1 v2\n13 December 2026')
 doc.add_paragraph('Prepared for registered participants and mentor review. This report documents a working local prototype and reproduced benchmark results with explicit scientific and publication limitations.')
 doc.add_paragraph('Operational configuration',style='Heading 2');doc.add_paragraph('XGBoost NoGeo with 22 selected features\nIndependently fitted Platt calibration\nFrozen decision q >= 0.08557672005586488')
 doc.add_paragraph('WP3.1 trained the corrected 17-feature NoBehavior model, selected the operational candidate and policy on development data, and validated the integrated runtime. Original sources/releases and Avisa’s frontend foundation are preserved. No public publishing, deployment, slides or video production occurred.')
 doc.add_page_break();doc.add_paragraph('Contents',style='Title');toc=doc.add_paragraph();field(toc,' TOC \\o "1-1" \\h \\z \\u ');doc.add_paragraph('Current scientific sources are indexed in evidence/EVIDENCE_REGISTRY.json. Quantitative values and populations are recorded in SCIENTIFIC_CLAIMS_REGISTRY.csv. External literature is cited numerically and listed in the references and references.bib.')
 markdown=['# Fraud Intelligence','', '## Explainable machine learning for synthetic transaction fraud detection and risk aware decision support','', 'iWISE 2026, AI and Web Programming Challenge 13. Team: Mostafa, Raha, Radmehr, Avisa. WP3.1  v2, 13 December 2026.','', 'Evidence registry: [source artifacts](evidence/EVIDENCE_REGISTRY.json). Quantitative claims: [registry](SCIENTIFIC_CLAIMS_REGISTRY.csv).','']
 fig=0;tab=0;figmap=[]
 for page in pages:
  doc.add_page_break();doc.add_paragraph(page['title'],style='Heading 1');markdown += ['## '+page['title'],'']
  for b in page['blocks']:
   if b['type']=='p':doc.add_paragraph(b['text']);markdown += [b['text'],'']
   elif b['type']=='h2':doc.add_paragraph(b['text'],style='Heading 2');markdown += ['### '+b['text'],'']
   elif b['type']=='table':
    tab+=1;table(doc,b,tab);markdown += [f"Table {tab}. {b['title']}",'','| '+' | '.join(map(str,b['headers']))+' |','|'+'---|'*len(b['headers'])]+['| '+' | '.join(str(v).replace('|','/') for v in row)+' |' for row in b['rows']]+['']
   elif b['type']=='figure':
    fig+=1;path=OUT/b['file'];assert path.is_file(),path;im=Image.open(path);w=b.get('width',6.3);maxh=b.get('height')
    if maxh:w=min(w,maxh*im.width/im.height)
    p=doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.keep_with_next=True;p.add_run().add_picture(str(path),width=Inches(w));doc.add_paragraph(f"Figure {fig}. {b['caption']}",style='Caption');markdown += [f"![Figure {fig}]({b['file']})",'',f"Figure {fig}. {b['caption']}",''];figmap.append({'report_number':fig,'file':b['file'],'caption':b['caption'],'section':page['title']})
   elif b['type']=='reference':
    p=doc.add_paragraph(b['text']);p.paragraph_format.space_after=Pt(8)
    for r in p.runs:r.font.size=Pt(9)
    p.add_run(' ');link(p,'Verified source',b['url']);markdown += [b['text']+' [Verified source]('+b['url']+').','']
 doc.save(OUT/(stem+'.docx'));(OUT/(stem+'.md')).write_text('\n'.join(markdown),encoding='utf8');(OUT/('evidence/selection_report_content.json' if selection else 'evidence/report_content.json')).write_text(json.dumps(pages,indent=2),encoding='utf8')
 with (OUT/('evidence/SELECTION_REPORT_FIGURES.csv' if selection else 'evidence/REPORT_FIGURES.csv')).open('w',newline='',encoding='utf8') as f:w=csv.DictWriter(f,fieldnames=figmap[0]);w.writeheader();w.writerows(figmap)
 print('Authored',len(pages),'sections;',fig,'numbered figures;',tab,'numbered tables;',sum(len(b.get('text','').split()) for p in pages for b in p['blocks']),'prose words')
if __name__=='__main__':build()
