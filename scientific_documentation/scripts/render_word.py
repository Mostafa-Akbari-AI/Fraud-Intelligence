"""Render with an owned Word instance; never interact with the user's open documents."""
from pathlib import Path
import json
import win32com.client
OUT=Path(__file__).resolve().parents[1]
def main():
 import sys
 stem=sys.argv[1] if len(sys.argv)>1 else 'Fraud_Intelligence_Scientific_Report'
 app=win32com.client.DispatchEx('Word.Application');app.Visible=False;app.DisplayAlerts=0
 try:
  d=app.Documents.Open(str(OUT/(stem+'.docx')),ReadOnly=False,AddToRecentFiles=False)
  try:
   d.Fields.Update()
   for toc in d.TablesOfContents:toc.Update()
   d.Repaginate()
   for toc in d.TablesOfContents:toc.UpdatePageNumbers()
   d.Save();pages=d.ComputeStatistics(2)
   d.ExportAsFixedFormat(OutputFileName=str(OUT/(stem+'.pdf')),ExportFormat=17,OpenAfterExport=False,CreateBookmarks=1,DocStructureTags=True,IncludeDocProps=False)
  finally:d.Close(False)
 finally:app.Quit()
 (OUT/('qa/'+stem+'_render.json')).write_text(json.dumps({'renderer':'Microsoft Word 16 COM, isolated instance','pages':pages,'canonical_renderer':'Attempted; LibreOffice missing, see canonical_renderer.log','fallback':'Actual editable DOCX exported with updated native contents and page fields'},indent=2),encoding='utf8');print('Rendered',pages,'pages')
if __name__=='__main__':main()

