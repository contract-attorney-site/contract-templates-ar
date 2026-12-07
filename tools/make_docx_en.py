#!/usr/bin/env python3
"""English contract Word file: same JSON shape as the Arabic source, LTR layout."""
import json, os, sys
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

NAVY = RGBColor(0x12, 0x20, 0x3A)
GOLD = RGBColor(0xB0, 0x8D, 0x3F)
GREY = RGBColor(0x5B, 0x64, 0x77)
NAVY_HEX = '12203A'
GOLD_HEX = 'B08D3F'
CREAM_HEX = 'F6F2EA'
BODY = 'Calibri'
HEAD = 'Georgia'


def shade_cell(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement('w:shd')
    sh.set(qn('w:val'), 'clear'); sh.set(qn('w:color'), 'auto'); sh.set(qn('w:fill'), hexcolor)
    tcPr.append(sh)


def bottom_border(p, color=GOLD_HEX, sz='8'):
    pPr = p._p.get_or_add_pPr()
    bdr = OxmlElement('w:pBdr')
    b = OxmlElement('w:bottom')
    b.set(qn('w:val'), 'single'); b.set(qn('w:sz'), sz); b.set(qn('w:space'), '4'); b.set(qn('w:color'), color)
    bdr.append(b)
    pPr.append(bdr)


def field(p, instr, placeholder='1'):
    r1 = OxmlElement('w:r'); fc = OxmlElement('w:fldChar'); fc.set(qn('w:fldCharType'), 'begin'); r1.append(fc)
    r2 = OxmlElement('w:r'); it = OxmlElement('w:instrText'); it.set(qn('xml:space'), 'preserve')
    it.text = ' %s ' % instr.strip(); r2.append(it)
    r3 = OxmlElement('w:r'); fs = OxmlElement('w:fldChar'); fs.set(qn('w:fldCharType'), 'separate'); r3.append(fs)
    r4 = OxmlElement('w:r'); t = OxmlElement('w:t'); t.text = placeholder; r4.append(t)
    r5 = OxmlElement('w:r'); fe = OxmlElement('w:fldChar'); fe.set(qn('w:fldCharType'), 'end'); r5.append(fe)
    for r in (r1, r2, r3, r4, r5):
        p._p.append(r)


def run_font(r, size, name=BODY, bold=False, color=NAVY):
    r.font.size = Pt(size); r.font.name = name; r.bold = bold; r.font.color.rgb = color


def add_p(doc, text, size=11.5, bold=False, align='justify', space_after=7, color=NAVY, name=BODY):
    p = doc.add_paragraph()
    r = p.add_run(text)
    run_font(r, size, name, bold, color)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.35
    p.paragraph_format.keep_together = True
    p.alignment = {'justify': WD_ALIGN_PARAGRAPH.JUSTIFY, 'left': WD_ALIGN_PARAGRAPH.LEFT,
                   'center': WD_ALIGN_PARAGRAPH.CENTER}[align]
    return p


def add_h(doc, text):
    p = doc.add_paragraph()
    r = p.add_run(text)
    run_font(r, 13, HEAD, True, NAVY)
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.keep_with_next = True
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    bottom_border(p, GOLD_HEX, '6')
    return p


def add_table(doc, rows):
    if not rows:
        return
    cols = max(len(r) for r in rows)
    t = doc.add_table(rows=0, cols=cols)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    tblPr = t._tbl.tblPr
    borders = OxmlElement('w:tblBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        el = OxmlElement('w:' + edge)
        el.set(qn('w:val'), 'single'); el.set(qn('w:sz'), '6')
        el.set(qn('w:space'), '0'); el.set(qn('w:color'), GOLD_HEX)
        borders.append(el)
    tblPr.append(borders)
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        filled = [c for c in row if str(c).strip()]
        for ci in range(cols):
            cell = cells[ci]
            txt = str(row[ci]) if ci < len(row) else ''
            cell.text = ''
            p = cell.paragraphs[0]
            r = p.add_run(txt)
            run_font(r, 10, BODY, ri == 0, NAVY)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_after = Pt(1)
            if ri == 0:
                shade_cell(cell, CREAM_HEX)
        if len(filled) == 1 and len(row) > 1:
            a = cells[0]
            for ci in range(1, cols):
                a = a.merge(cells[ci])
            # الدمج بيجمع فقرات الخلايا الفاضية فيطول الصف: نشيل الفاضي
            for para in list(a.paragraphs)[1:]:
                if not para.text.strip():
                    para._p.getparent().remove(para._p)
    return t


def cover(doc, title, note):
    t = doc.add_table(rows=1, cols=1)
    cell = t.rows[0].cells[0]
    shade_cell(cell, NAVY_HEX)
    cell.text = ''
    p1 = cell.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1.paragraph_format.space_before = Pt(120)
    r = p1.add_run(title)
    run_font(r, 30, HEAD, True, RGBColor(0xE3, 0xBF, 0x55))
    p2 = cell.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_after = Pt(120)
    doc.add_paragraph()
    add_p(doc, note, size=9.5, align='center', color=GREY)
    doc.add_page_break()


def build(json_path, out_path):
    d = json.load(open(json_path, encoding='utf-8'))
    title = d['title']
    note = d.get('note_line', '')
    doc = Document()
    st = doc.styles['Normal']
    st.font.name = BODY
    st.font.size = Pt(11.5)
    sec = doc.sections[0]
    sec.page_height = Cm(29.7); sec.page_width = Cm(21.0)
    sec.top_margin = Cm(2.2); sec.bottom_margin = Cm(2.0)
    sec.left_margin = Cm(2.2); sec.right_margin = Cm(2.2)
    sec.different_first_page_header_footer = True

    # running head + page numbers, from the second page on
    hp = sec.header.paragraphs[0]
    hr = hp.add_run(title)
    run_font(hr, 8.5, BODY, False, GREY)
    hp.alignment = WD_ALIGN_PARAGRAPH.LEFT
    bottom_border(hp, GOLD_HEX, '6')
    fp = sec.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = fp.add_run('Page '); run_font(r1, 9, BODY, False, NAVY)
    field(fp, 'PAGE')
    r2 = fp.add_run(' of '); run_font(r2, 9, BODY, False, NAVY)
    field(fp, 'NUMPAGES')
    pgNum = OxmlElement('w:pgNumType'); pgNum.set(qn('w:start'), '0')
    sec._sectPr.append(pgNum)

    cover(doc, title, note)
    for b in d.get('blocks', []):
        if 'h' in b:
            add_h(doc, b['h'])
        elif 'table' in b:
            add_table(doc, b['table'])
        elif 'p' in b:
            add_p(doc, b['p'])
    if note:
        add_p(doc, note, size=9, align='center', color=GREY)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    doc.save(out_path)
    return out_path


if __name__ == '__main__':
    print(build(sys.argv[1], sys.argv[2]))
