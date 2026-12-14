"""Rasterize every delivered PDF page and create visual-review contact sheets."""
from pathlib import Path
import json,fitz
from PIL import Image,ImageOps,ImageDraw
W=Path(__file__).resolve().parents[1];D=W/'documentation';Q=D/'qa/pdf';Q.mkdir(parents=True,exist_ok=True)
records=[];groups={}
for path in sorted(D.rglob('*.pdf')):
 if 'qa' in path.relative_to(D).parts:continue
 doc=fitz.open(path);pages=[];texts=[]
 for i,page in enumerate(doc):
  pix=page.get_pixmap(matrix=fitz.Matrix(1.35,1.35),alpha=False);im=Image.frombytes('RGB',[pix.width,pix.height],pix.samples);out=Q/(path.stem+f'_{i+1:02}.png');im.save(out);pages.append(out);texts.append({'page':i+1,'words':len(page.get_text().split()),'first':page.get_text()[:100],'last':page.get_text()[-160:]})
 records.append({'file':path.relative_to(D).as_posix(),'pages':len(doc),'page_text':texts})
 group=path.stem if path.parent==D else 'standalone_figures'
 groups.setdefault(group,[]).extend(pages)
for group,pages in groups.items():
 n=2 if group!='standalone_figures' else 4
 for start in range(0,len(pages),n):
  subset=pages[start:start+n];columns=2;cw=850;ch=1210 if n==2 else 600
  sheet=Image.new('RGB',(cw*columns,ch*((len(subset)+1)//2)),(224,227,233));draw=ImageDraw.Draw(sheet)
  for j,path in enumerate(subset):
   im=Image.open(path);im.thumbnail((cw-16,ch-35));x=(j%2)*cw+(cw-im.width)//2;y=(j//2)*ch+30;sheet.paste(im,(x,y));draw.text(((j%2)*cw+10,(j//2)*ch+8),path.stem,fill='black')
  sheet.save(Q/(group+f'_contact_{start//n+1:02}.png'))
(D/'qa/pdf_inspection.json').write_text(json.dumps({'files':records,'total_pages':sum(r['pages'] for r in records),'rasterized_all_pages':True,'visual_review':'Contact sheets and individual pages reviewed separately; rendering alone is not a layout pass.'},indent=2))
print([(r['file'],r['pages']) for r in records if '/' not in r['file']]);print('Total PDFs',len(records),'pages',sum(r['pages'] for r in records))
