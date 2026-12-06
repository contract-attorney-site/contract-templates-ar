#!/usr/bin/env python3
import json, sys
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

FONT = "Arial"
AR_ORD = ['الأولى','الثانية','الثالثة','الرابعة','الخامسة','السادسة','السابعة','الثامنة','التاسعة','العاشرة',
          'الحادية عشرة','الثانية عشرة','الثالثة عشرة','الرابعة عشرة','الخامسة عشرة','السادسة عشرة',
          'السابعة عشرة','الثامنة عشرة','التاسعة عشرة','العشرون','الحادية والعشرون','الثانية والعشرون',
          'الثالثة والعشرون','الرابعة والعشرون','الخامسة والعشرون']

def ar_num(i):
    return AR_ORD[i-1] if i <= len(AR_ORD) else str(i)

def rtl(p):
    pPr = p._p.get_or_add_pPr()
    pPr.append(OxmlElement('w:bidi'))
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    for r in p.runs:
        rPr = r._element.get_or_add_rPr()
        rPr.append(OxmlElement('w:rtl'))
        rf = OxmlElement('w:rFonts')
        rf.set(qn('w:cs'), FONT); rf.set(qn('w:ascii'), FONT); rf.set(qn('w:hAnsi'), FONT)
        rPr.append(rf)

def add(doc, text, bold=False, size=12, space_after=6, align='right'):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = bold; r.font.size = Pt(size); r.font.name = FONT
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.5
    rtl(p)
    if align == 'center':
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return p

def add_table(doc, rows, size=11):
    if not rows:
        return
    cols = max(len(r) for r in rows)
    t = doc.add_table(rows=0, cols=cols)
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    tblPr = t._tbl.tblPr
    tblPr.append(OxmlElement('w:bidiVisual'))
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for ci in range(cols):
            txt = row[ci] if ci < len(row) else ''
            cell = cells[ci]
            p = cell.paragraphs[0]
            r = p.add_run(txt)
            r.bold = (ri == 0)
            r.font.size = Pt(size); r.font.name = FONT
            rtl(p)
    return t

def build(src, out):
    d = json.load(open(src, encoding='utf-8'))
    doc = Document()
    for s in doc.sections:
        s.top_margin = Cm(2.2); s.bottom_margin = Cm(2.2)
        s.left_margin = Cm(2.2); s.right_margin = Cm(2.2)
    add(doc, d['title'], bold=True, size=18, space_after=4, align='center')
    if d.get('subtitle'):
        add(doc, d['subtitle'], size=11, space_after=14, align='center')
    for para in d.get('preamble', []):
        if isinstance(para, dict) and 'table' in para:
            add_table(doc, para['table'])
        else:
            add(doc, para, space_after=8)
    for i, art in enumerate(d.get('articles', []), 1):
        add(doc, "المادة %s – %s" % (ar_num(i), art['title']), bold=True, size=13, space_after=4)
        for cl in art['clauses']:
            if isinstance(cl, dict) and 'table' in cl:
                add_table(doc, cl['table'])
            else:
                add(doc, cl, space_after=4)
    if d.get('signatures'):
        add(doc, "التوقيعات", bold=True, size=13, space_after=6)
        for line in d['signatures']:
            add(doc, line, space_after=4)
    if d.get('disclaimer'):
        add(doc, d['disclaimer'], size=10, space_after=0)
    doc.save(out)
    print("saved", out)

if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2])
