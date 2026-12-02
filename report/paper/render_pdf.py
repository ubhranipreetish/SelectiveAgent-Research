import re
from portfolio_figures import figures
from html import escape
from urllib.parse import urljoin
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Preformatted

root=Path.cwd()
source=root/'report/paper/integrated-report.md'
out=source.with_suffix('.pdf')
styles=getSampleStyleSheet()
styles.add(ParagraphStyle('PaperTitle',fontName='Times-Bold',fontSize=25,leading=28,spaceAfter=10,textColor=colors.HexColor('#17283A'),keepWithNext=True))
styles.add(ParagraphStyle('Section',fontName='Times-Bold',fontSize=15,leading=18,spaceBefore=14,spaceAfter=5,textColor=colors.HexColor('#17283A'),keepWithNext=True))
styles.add(ParagraphStyle('Subsection',parent=styles['Section'],fontSize=12,leading=14,spaceBefore=9))
styles.add(ParagraphStyle('Body',fontName='Times-Roman',fontSize=11,leading=15,spaceAfter=6))
styles.add(ParagraphStyle('TableBody',parent=styles['Body'],fontSize=9,leading=11,spaceAfter=0))
styles.add(ParagraphStyle('Caption',fontName='Helvetica',fontSize=8,leading=11,spaceAfter=13,textColor=colors.HexColor('#496174')))
styles['Code'].fontSize=8
styles['Code'].leading=10

def inline(line):
    links = []
    def mark_link(match):
        label, target = match.groups()
        base = "https://github.com/ubhranipreetish/SelectiveAgent-Research/blob/v1.3-research-portfolio/report/paper/"
        links.append((label, urljoin(base, target)))
        return f"LINKMARK{len(links)-1}ENDMARK"

    line = re.sub(r'!?\[([^\]]+)\]\(([^)]+)\)', mark_link, line)
    line = escape(line.replace('→', ' to ').replace('−', '–').replace('≥', '>='))
    for index, (label, target) in enumerate(links):
        line = line.replace(f"LINKMARK{index}ENDMARK",
                            f'<a href="{escape(target, quote=True)}" color="#315d73">{escape(label)}</a>')
    line=re.sub(r'\*\*([^*]+)\*\*',r'<b>\1</b>',line)
    line=re.sub(r'`([^`]+)`',r'<font name="Courier">\1</font>',line)
    return line

story=[]
charts = dict(figures())
lines=source.read_text().splitlines()
i=0
while i<len(lines):
    line=lines[i]
    if not line.strip():
        i+=1
        continue
    if line.startswith('# '):
        story.extend([Paragraph('SELECTIVEAGENT / INTEGRATED RESEARCH REPORT',styles['Caption']),Paragraph(inline(line[2:]),styles['PaperTitle']),Spacer(1,5)])
    elif line.startswith('!['):
        caption, path = re.fullmatch(r'!\[([^\]]+)\]\(([^)]+)\)', line).groups()
        story.extend([charts[Path(path).stem], Paragraph(inline(caption), styles['Caption'])])
    elif line.startswith(('## ','### ')):
        story.append(Paragraph(inline(line.split(' ',1)[1]),styles['Section' if line.startswith('## ') else 'Subsection']))
    elif line.startswith('|`'):
        story.append(Paragraph(inline(line),styles['Body']))
    elif line.startswith('|'):
        cells=[]
        while i<len(lines) and lines[i].startswith('|'):
            row=[col.strip() for col in lines[i].strip('|').split('|')]
            if not all(re.fullmatch('[-: ]+',col) for col in row):
                cells.append([Paragraph(inline(col),styles['TableBody']) for col in row])
            i+=1
        widths=[max(7,min(31,max(len(c.getPlainText()) for c in col))) for col in zip(*cells)]
        table=Table(cells,colWidths=[480*w/sum(widths) for w in widths],repeatRows=1,hAlign='LEFT')
        table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e8eff4')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f5f8fa')]),('VALIGN',(0,0),(-1,-1),'TOP'),('BOTTOMPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),6),('LINEBELOW',(0,0),(-1,0),.5,colors.HexColor('#9eb3c3'))]))
        story.extend([table,Spacer(1,8)])
        continue
    elif line.startswith('```'):
        code=[]
        i+=1
        while i<len(lines) and not lines[i].startswith('```'):
            code.append(lines[i])
            i+=1
        story.append(Preformatted('\n'.join(code),styles['Code'],maxLineLength=80))
    else:
        story.append(Paragraph(inline(line.replace('- ','• ',1) if line.startswith('- ') else line),styles['Body']))
    i+=1

story.append(Paragraph("Evidence in the release archive", styles["Subsection"]))
for label, path in (
    ("Phase I sealed results", "analysis/tables/sealed-summary.json"),
    ("Phase II oracle diagnosis", "analysis/tables/phase-i-diagnosis.json"),
    ("Phase III anonymized paired results", "analysis/tables/phase-iii-paired.tsv"),
    ("Phase IV compatibility audit", "docs/PHASE_IV_FEASIBILITY.md"),
    ("Claim ledger", "report/appendices/integrated-claims.tsv"),
):
    story.append(Paragraph(inline(f"{label} · `{path}`"), styles["Caption"]))

def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor('#b4c3cc'))
    canvas.line(57,44,A4[0]-57,44)
    canvas.setFont('Helvetica',8)
    canvas.setFillColor(colors.HexColor('#496174'))
    canvas.drawString(57,30,'SelectiveAgent  /  Exploratory research')
    canvas.drawRightString(A4[0]-57,30,str(doc.page))
    canvas.restoreState()

doc=SimpleDocTemplate(str(out),pagesize=A4, leftMargin=57,rightMargin=57,topMargin=56,bottomMargin=56,title='SelectiveAgent: Investigating Autonomous Agent Reliability Under Evidence Shift',author='Preetish Ubhrani')
doc.build(story,onFirstPage=footer,onLaterPages=footer)
