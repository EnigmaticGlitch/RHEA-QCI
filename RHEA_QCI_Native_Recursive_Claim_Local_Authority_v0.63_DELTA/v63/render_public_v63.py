from pathlib import Path
import re,html
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak,KeepTogether
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
P=Path(__file__).resolve().parent
fontroot=Path('/usr/share/fonts/truetype/dejavu')
for name,f in [('Body','DejaVuSans.ttf'),('BodyBold','DejaVuSans-Bold.ttf')]:
 pdfmetrics.registerFont(TTFont(name,str(fontroot/f)))
pdfmetrics.registerFontFamily('Body',normal='Body',bold='BodyBold',italic='Body',boldItalic='BodyBold')
NAVY=colors.HexColor('#142D42'); TEAL=colors.HexColor('#146C78'); INK=colors.HexColor('#182B38'); GREY=colors.HexColor('#536573')
body=ParagraphStyle('p',fontName='Body',fontSize=10.1,leading=15.1,textColor=INK,spaceAfter=10)
title=ParagraphStyle('title',fontName='BodyBold',fontSize=26,leading=30,textColor=NAVY,spaceAfter=9)
subtitle=ParagraphStyle('sub',fontName='Body',fontSize=17,leading=22,textColor=TEAL,spaceAfter=14)
h=ParagraphStyle('heading',fontName='BodyBold',fontSize=16.1,leading=20.5,textColor=NAVY,spaceBefore=11,spaceAfter=9,keepWithNext=True)
cell=ParagraphStyle('table',fontName='Body',fontSize=8.9,leading=12.6,textColor=INK)
th=ParagraphStyle('tablehead',parent=cell,fontName='BodyBold',textColor=colors.white)
call=ParagraphStyle('call',fontName='BodyBold',fontSize=11.1,leading=16,textColor=TEAL,spaceAfter=12)
def markup(s):
 s=html.escape(s.replace('–','-').replace('—',' - ').replace('→',' to '))
 return re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',s)
def footer(canvas,doc):
 w,hh=letter
 canvas.setFillColor(TEAL);canvas.rect(0,hh-9,w,9,fill=1,stroke=0)
 canvas.setStrokeColor(colors.HexColor('#CDD8DE'));canvas.line(47,43,w-47,43)
 canvas.setFont('Body',8);canvas.setFillColor(GREY)
 canvas.drawString(47,28,'ZADIEN LABS  /  RHEA-QCI  /  RESEARCH v0.63')
 canvas.drawRightString(w-47,28,f'{doc.page}')
doc=SimpleDocTemplate(str(P/'PUBLIC_PROGRESS_REPORT_v63.pdf'),pagesize=letter,rightMargin=47,leftMargin=47,topMargin=44,bottomMargin=54,title='RHEA-QCI public research progress v0.63',author='Zadien Labs | Paul M. Roe research program')
flow=[];lines=(P/'PUBLIC_PROGRESS_REPORT_v63.md').read_text().splitlines()
i=0
while i<len(lines):
 line=lines[i].strip();i+=1
 if not line:continue
 if line.startswith('# '):flow.append(Paragraph(markup(line[2:]),title));continue
 if line.startswith('## '):flow.append(Paragraph(markup(line[3:]),subtitle));continue
 if line.startswith('### '):
  hd=line[4:]
  if hd in ('New measured results','The remaining obstacle'):flow.append(PageBreak())
  flow.append(Paragraph(markup(hd),h));continue
 if line.startswith('|'):
  tab=[line]
  while i<len(lines) and lines[i].startswith('|'):tab.append(lines[i]);i+=1
  rows=[]
  for k,entry in enumerate(tab):
   parts=[v.strip() for v in entry.strip('|').split('|')]
   if k==1:continue
   rows.append([Paragraph(markup(v),th if k==0 else cell) for v in parts])
  widths=[103,415] if len(rows[0])==2 else [280,79,79,80]
  t=Table(rows,colWidths=widths,repeatRows=1,hAlign='LEFT')
  t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),NAVY),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#EEF4F5')]),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),('LINEBELOW',(0,0),(-1,0),1,TEAL)]))
  flow.extend([t,Spacer(1,13)]);continue
 flow.append(Paragraph(markup(line),call if line.startswith('**Research candidate') or line.startswith('**60 additional') else body))
doc.build(flow,onFirstPage=footer,onLaterPages=footer)
