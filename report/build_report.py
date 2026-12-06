"""Renderiza relatorio.md como um relatório acadêmico em PDF."""
from pathlib import Path
import re
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle,
)


ROOT = Path(__file__).resolve().parent
LEFT = TOP = 3 * cm
RIGHT = BOTTOM = 2 * cm
CONTENT_WIDTH = A4[0] - LEFT - RIGHT - 12

BODY = ParagraphStyle(
    'Body', fontName='Times-Roman', fontSize=12, leading=18,
    alignment=TA_JUSTIFY, firstLineIndent=1.25 * cm, spaceAfter=4,
)
COVER = ParagraphStyle(
    'Cover', fontName='Times-Roman', fontSize=12, leading=18,
    alignment=TA_CENTER,
)
COVER_TITLE = ParagraphStyle(
    'CoverTitle', parent=COVER, fontName='Times-Bold', fontSize=17,
    leading=22, spaceAfter=12,
)
HEADING = ParagraphStyle(
    'Heading', fontName='Times-Bold', fontSize=12, leading=16,
    spaceBefore=15, spaceAfter=7, keepWithNext=True,
)
REFERENCE_HEADING = ParagraphStyle('ReferenceHeading', parent=HEADING, alignment=TA_CENTER)
SUBHEADING = ParagraphStyle(
    'Subheading', parent=HEADING, spaceBefore=11, spaceAfter=5,
)
REFERENCE = ParagraphStyle(
    'Reference', fontName='Times-Roman', fontSize=12, leading=12,
    spaceAfter=12,
)
CELL = ParagraphStyle('Cell', fontName='Times-Roman', fontSize=9, leading=11)
CELL_HEADER = ParagraphStyle('CellHeader', parent=CELL, fontName='Times-Bold')


def paragraph(text, style):
    text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', escape(text))
    return Paragraph(text, style)


def cover(title, subtitle, group, authors, date):
    first_authors, last_author = authors.rstrip('.').rsplit(' e ', 1)
    names = first_authors.split(', ') + [last_author]
    group_name, program, _ = group.strip('*').split(' | ')
    topic, course = subtitle.strip('*').split(' | ')
    return [
        paragraph('UNIVERSIDADE DE SÃO PAULO', COVER),
        paragraph('Instituto de Ciências Matemáticas e de Computação', COVER),
        paragraph(program, COVER),
        Spacer(1, 1.8 * cm),
        paragraph(group_name, COVER),
        *(paragraph(name, COVER) for name in names),
        Spacer(1, 3.0 * cm),
        paragraph(title.removeprefix('# '), COVER_TITLE),
        paragraph(topic, COVER),
        Spacer(1, .5 * cm),
        paragraph(course, COVER),
        Spacer(1, 5.8 * cm),
        paragraph('São Carlos', COVER),
        paragraph(date, COVER),
        PageBreak(),
    ]


def table(lines):
    rows = []
    for line in lines:
        if re.fullmatch(r'[| :\-]+', line):
            continue
        style = CELL_HEADER if not rows else CELL
        rows.append([paragraph(cell.strip(), style) for cell in line.strip('|').split('|')])
    columns = len(rows[0])
    weights = [1] * columns
    if columns == 3:
        weights = [1, 2.4, 2.4]
    widths = [CONTENT_WIDTH * weight / sum(weights) for weight in weights]
    result = Table(rows, colWidths=widths, repeatRows=1, hAlign='LEFT')
    result.setStyle(TableStyle([
        ('LINEABOVE', (0, 0), (-1, 0), .6, colors.black),
        ('LINEBELOW', (0, 0), (-1, 0), .6, colors.black),
        ('LINEBELOW', (0, -1), (-1, -1), .6, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 4),
        ('RIGHTPADDING', (0, 0), (-1, -1), 4),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    return result


def page_number(canvas, document):
    if document.page > 1:
        canvas.setFont('Times-Roman', 10)
        canvas.drawRightString(A4[0] - RIGHT, A4[1] - 2 * cm, str(document.page - 1))


def build():
    lines = [line.strip() for line in (ROOT / 'relatorio.md').read_text(encoding='utf-8').splitlines() if line.strip()]
    date = re.fullmatch(r'\d{2}/\d{2}/\d{4}', lines[4])
    story = cover(*lines[:4], date=date[0] if date else '2026')
    body = iter(lines[5:] if date else lines[4:])
    line = next(body, None)
    while line is not None:
        if line.startswith('|'):
            table_lines = []
            while line is not None and line.startswith('|'):
                table_lines.append(line)
                line = next(body, None)
            story.extend([Spacer(1, 5), table(table_lines), Spacer(1, 7)])
            continue
        if line.startswith('## '):
            story.append(paragraph(line[3:], HEADING))
        elif line == '### Referências':
            story.extend([PageBreak(), paragraph('Referências', REFERENCE_HEADING)])
            story.extend(paragraph(reference, REFERENCE) for reference in body)
            break
        elif line.startswith('### '):
            story.append(paragraph(line[4:], SUBHEADING))
        else:
            story.append(paragraph(line, BODY))
        line = next(body, None)

    document = SimpleDocTemplate(
        str(ROOT / 'relatorio.pdf'), pagesize=A4,
        leftMargin=LEFT, rightMargin=RIGHT, topMargin=TOP, bottomMargin=BOTTOM,
        title='Otimização de armazenamento de recursos em jogos de sobrevivência',
        author='Grupo 7 - SME 0110',
    )
    document.build(story, onLaterPages=page_number)


if __name__ == '__main__':
    build()
