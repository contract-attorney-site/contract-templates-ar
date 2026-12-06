#!/usr/bin/env python3
import json, sys
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

FONT = "Arial"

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
        add(doc, para, space_after=8)
    for i, art in enumerate(d.get('articles', []), 1):
        add(doc, "المادة (%d): %s" % (i, art['title']), bold=True, size=13, space_after=4)
        for cl in art['clauses']:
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

