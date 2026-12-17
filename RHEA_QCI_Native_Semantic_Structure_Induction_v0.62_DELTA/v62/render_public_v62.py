"""Render the public Markdown report as a readable, printable five-section PDF."""
from pathlib import Path
import re,html,sys
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak,KeepTogether

pdfmetrics.registerFont(TTFont('DejaVu','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('DejaVuBold','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
pdfmetrics.registerFontFamily('DejaVu',normal='DejaVu',bold='DejaVuBold')
NAVY=colors.HexColor('#142B3B'); TEAL=colors.HexColor('#087B79'); GRAY=colors.HexColor('#516472'); LIGHT=colors.HexColor('#EDF5F5')
styles={
 'title':ParagraphStyle('title',fontName='DejaVuBold',fontSize=26,leading=32,textColor=NAVY,spaceAfter=15),
 'heading':ParagraphStyle('heading',fontName='DejaVuBold',fontSize=15,leading=19,textColor=TEAL,spaceBefore=11,spaceAfter=8,keepWithNext=True),
 'body':ParagraphStyle('body',fontName='DejaVu',fontSize=10.2,leading=14.2,textColor=NAVY,spaceAfter=8),
 'table':ParagraphStyle('table',fontName='DejaVu',fontSize=8.4,leading=11.7,textColor=NAVY,spaceAfter=0),
 'th':ParagraphStyle('th',fontName='DejaVuBold',fontSize=8.4,leading=11.7,textColor=colors.white),
 'kicker':ParagraphStyle('kicker',fontName='DejaVuBold',fontSize=10.2,leading=14,textColor=TEAL,spaceAfter=13),
}

def markup(text):
    x=html.escape(text.replace('—',' - ').replace('–','-'))
    x=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',x)
    x=re.sub(r'`([^`]+)`',r'<font face="DejaVuBold">\1</font>',x)
    return x

def p(text,style='body'):return Paragraph(markup(text),styles[style])

def frame(canvas,doc):
    w,h=letter;canvas.setFillColor(TEAL);canvas.rect(0,h-8,w,8,fill=1,stroke=0)
    canvas.setFont('DejaVuBold',8);canvas.setFillColor(NAVY);canvas.drawString(49,h-34,'ZADIEN LABS  /  RHEA-QCI RESEARCH')
    canvas.setFont('DejaVu',8);canvas.setFillColor(GRAY);canvas.drawRightString(w-49,h-34,'DECEMBER 2026  |  v0.62')
    canvas.setStrokeColor(colors.HexColor('#B9CDD2'));canvas.line(49,43,w-49,43)
    canvas.setFont('DejaVu',8);canvas.drawString(49,28,'Experimental research  |  Candidate not promoted');canvas.drawRightString(w-49,28,f'{doc.page}')

def main():
    src=Path(sys.argv[1]);dest=Path(sys.argv[2]);lines=src.read_text().splitlines();story=[];i=0
    breaks={'Measured results: final frozen candidate'}
    while i<len(lines):
        s=lines[i].strip()
        if not s:i+=1;continue
        if s.startswith('# '):story+=[Spacer(1,13),p(s[2:],'title')];i+=1;continue
        if s.startswith('## '):
            title=s[3:]
            if title in breaks:story.append(PageBreak())
            story.append(p(title,'heading'));i+=1;continue
        if s.startswith('|'):
            cells=[]
            while i<len(lines) and lines[i].strip().startswith('|'):
                row=[x.strip() for x in lines[i].strip().strip('|').split('|')];i+=1
                if all(re.fullmatch(r'[: -]+',x) for x in row):continue
                cells.append(row)
            widths=[90,242,182] if len(cells[0])==3 else [205,81,81,147]
            data=[[p(c,'th' if j==0 else 'table') for c in row] for j,row in enumerate(cells)]
            t=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
            t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),NAVY),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,LIGHT]),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('LINEBELOW',(0,0),(-1,0),1,TEAL),('LINEBELOW',(0,-1),(-1,-1),0.5,colors.HexColor('#B9CDD2'))]))
            story+=[Spacer(1,4),t,Spacer(1,10)];continue
        para=[s];i+=1
        while i<len(lines) and lines[i].strip() and not lines[i].startswith(('#','|')):
            para.append(lines[i].strip());i+=1
        story.append(p(' '.join(para)))
    doc=SimpleDocTemplate(str(dest),pagesize=letter,rightMargin=49,leftMargin=49,topMargin=52,bottomMargin=56,title='RHEA-QCI Public Research Progress Report - v0.62',author='Zadien Labs',subject='Native semantic structure induction and decision integrity')
    doc.build(story,onFirstPage=frame,onLaterPages=frame)
if __name__=='__main__':main()
