#!/usr/bin/env python3
import json, os, sys
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

NAVY = RGBColor(0x12, 0x20, 0x3A)
GOLD = RGBColor(0xB0, 0x8D, 0x3F)
NAVY_HEX = '12203A'
GOLD_HEX = 'B08D3F'


def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement('w:shd')
    sh.set(qn('w:val'), 'clear'); sh.set(qn('w:color'), 'auto'); sh.set(qn('w:fill'), hexcolor)
    try:
        tcPr.insert_element_before(sh, 'w:noWrap', 'w:tcMar', 'w:vAlign', 'w:hideMark')
    except Exception:
        tcPr.append(sh)


def bottom_gold_border(p):
    pPr = p._p.get_or_add_pPr()
    bdr = OxmlElement('w:pBdr')
    b = OxmlElement('w:bottom')
    b.set(qn('w:val'), 'single'); b.set(qn('w:sz'), '8'); b.set(qn('w:space'), '4'); b.set(qn('w:color'), GOLD_HEX)
    bdr.append(b)
    try:
        pPr.insert_element_before(bdr, 'w:shd', 'w:tabs', 'w:suppressAutoHyphens', 'w:kinsoku',
                                  'w:wordWrap', 'w:overflowPunct', 'w:topLinePunct', 'w:autoSpaceDE',
                                  'w:autoSpaceDN', 'w:bidi', 'w:adjustRightInd', 'w:snapToGrid',
                                  'w:spacing', 'w:ind', 'w:contextualSpacing', 'w:mirrorIndents',
                                  'w:suppressOverlap', 'w:jc', 'w:textDirection', 'w:textAlignment',
                                  'w:textboxTightWrap', 'w:outlineLvl', 'w:divId', 'w:cnfStyle',
                                  'w:rPr', 'w:sectPr', 'w:pPrChange')
    except Exception:
        pPr.append(bdr)


def header_title(section, title):
    """Small navy running head with a thin gold rule under it, on every page but the cover."""
    h = section.header
    p = h.paragraphs[0] if h.paragraphs else h.add_paragraph()
    for r in list(p.runs):
        r._r.getparent().remove(r._r)
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    pPr = p._p.get_or_add_pPr()
    if pPr.find(qn('w:bidi')) is None:
        pPr.append(OxmlElement('w:bidi'))
    run = p.add_run(title)
    run.font.size = Pt(8.5); run.font.name = FONT; run.font.color.rgb = RGBColor(0x5B, 0x64, 0x77)
    run.font.rtl = True
    bdr = OxmlElement('w:pBdr'); b = OxmlElement('w:bottom')
    b.set(qn('w:val'), 'single'); b.set(qn('w:sz'), '6'); b.set(qn('w:space'), '2'); b.set(qn('w:color'), GOLD_HEX)
    bdr.append(b); pPr.append(bdr)


def footer_page_numbers(section):
    f = section.footer
    p = f.paragraphs[0] if f.paragraphs else f.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    lead = p.add_run('\u0635\u0641\u062d\u0629 ')
    lead.font.size = Pt(9); lead.font.name = FONT; lead.font.color.rgb = NAVY
    fld = OxmlElement('w:fldSimple'); fld.set(qn('w:instr'), ' PAGE ')
    inner = OxmlElement('w:r'); t = OxmlElement('w:t'); t.text = '1'
    inner.append(t); fld.append(inner); p._p.append(fld)



FONT = "Arial"
AR_ORD = ['الأولى','الثانية','الثالثة','الرابعة','الخامسة','السادسة','السابعة','الثامنة','التاسعة','العاشرة',
          'الحادية عشرة','الثانية عشرة','الثالثة عشرة','الرابعة عشرة','الخامسة عشرة','السادسة عشرة',
          'السابعة عشرة','الثامنة عشرة','التاسعة عشرة','العشرون','الحادية والعشرون','الثانية والعشرون',
          'الثالثة والعشرون','الرابعة والعشرون','الخامسة والعشرون']

def ar_num(i):
    return AR_ORD[i-1] if i <= len(AR_ORD) else str(i)

def rtl(p):
    pPr = p._p.get_or_add_pPr()
    if pPr.find(qn('w:bidi')) is None:
        pPr.insert_element_before(OxmlElement('w:bidi'), 'w:adjustRightInd', 'w:snapToGrid', 'w:spacing',
                                  'w:ind', 'w:contextualSpacing', 'w:mirrorIndents', 'w:suppressOverlap',
                                  'w:jc', 'w:textDirection', 'w:textAlignment', 'w:textboxTightWrap',
                                  'w:outlineLvl', 'w:divId', 'w:cnfStyle', 'w:rPr', 'w:sectPr', 'w:pPrChange')
    if p.alignment is None:
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    for r in p.runs:
        r.font.rtl = True
        r.font.name = FONT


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
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    tblPr = t._tbl.tblPr
    tblPr.append(OxmlElement('w:bidiVisual'))
    borders = OxmlElement('w:tblBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        el = OxmlElement('w:' + edge)
        el.set(qn('w:val'), 'single'); el.set(qn('w:sz'), '8')
        el.set(qn('w:space'), '0'); el.set(qn('w:color'), GOLD_HEX)
        borders.append(el)
    tblPr.append(borders)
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
            if ri == 0:
                shade(cell, NAVY_HEX)
                r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(3)
    return t


def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement('w:shd')
    sh.set(qn('w:val'), 'clear'); sh.set(qn('w:color'), 'auto'); sh.set(qn('w:fill'), hexcolor)
    try:
        tcPr.insert_element_before(sh, 'w:noWrap', 'w:tcMar', 'w:vAlign', 'w:hideMark')
    except Exception:
        tcPr.append(sh)

def borders(table, color='D8B95C', sz=18):
    tblPr = table._tbl.tblPr
    b = OxmlElement('w:tblBorders')
    for edge in ('top', 'left', 'bottom', 'right'):
        e = OxmlElement('w:' + edge)
        e.set(qn('w:val'), 'single'); e.set(qn('w:sz'), str(sz))
        e.set(qn('w:space'), '0'); e.set(qn('w:color'), color)
        b.append(e)
    tblPr.append(b)

def para_shade(p, fill='0A234C'):
    pPr = p._p.get_or_add_pPr()
    sh = OxmlElement('w:shd')
    sh.set(qn('w:val'), 'clear'); sh.set(qn('w:color'), 'auto'); sh.set(qn('w:fill'), fill)
    pPr.append(sh)
    b = OxmlElement('w:pBdr')
    for edge in ('top', 'left', 'bottom', 'right'):
        e = OxmlElement('w:' + edge)
        e.set(qn('w:val'), 'single'); e.set(qn('w:sz'), '18')
        e.set(qn('w:space'), '8'); e.set(qn('w:color'), 'D8B95C')
        b.append(e)
    pPr.append(b)

def cover_page(doc, d):
    p1 = doc.add_paragraph()
    p1.paragraph_format.space_before = Pt(230)
    p1.paragraph_format.space_after = Pt(0)
    r = p1.add_run(d['title'])
    r.bold = True; r.font.size = Pt(26); r.font.name = FONT
    r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    para_shade(p1)
    rtl(p1)
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2 = doc.add_paragraph()
    p2.paragraph_format.space_before = Pt(0)
    p2.paragraph_format.space_after = Pt(240)
    r2 = p2.add_run(d.get('subtitle', ''))
    r2.font.size = Pt(12); r2.font.name = FONT
    r2.font.color.rgb = RGBColor(0xD8, 0xB9, 0x5C)
    para_shade(p2)
    rtl(p2)
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_page_break()

def heading(doc, text, size=14):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = True; r.font.size = Pt(size); r.font.name = FONT
    r.font.color.rgb = RGBColor(0x12, 0x20, 0x3A)
    p.style = doc.styles['Heading 2']
    p.paragraph_format.space_before = Pt(10); p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    rtl(p)
    bottom_gold_border(p)
    return p

def build(src, out):
    d = json.load(open(src, encoding='utf-8'))
    slug = os.path.splitext(os.path.basename(src))[0]
    cover_img = os.path.join('assets', 'preview', '%s-cover-v2.png' % slug)
    if not os.path.exists(cover_img):
        w = os.path.join('assets', 'preview', '%s-cover-v2.webp' % slug)
        if os.path.exists(w):
            try:
                from PIL import Image
                cover_img = os.path.join('/tmp', '%s-cover.png' % slug)
                Image.open(w).convert('RGB').save(cover_img)
            except Exception:
                cover_img = w
    doc = Document()
    try:  # H2STYLE navy headings
        _h2 = doc.styles['Heading 2']
        _h2.font.color.rgb = NAVY
        _h2.font.name = FONT
        _h1 = doc.styles['Heading 1']
        _h1.font.color.rgb = NAVY
        _h1.font.name = FONT
    except Exception:
        pass
    for sec in doc.sections:
        sec.page_width = Cm(21.0); sec.page_height = Cm(29.7)
        sec.top_margin = Cm(2.2); sec.bottom_margin = Cm(2.2)
        sec.left_margin = Cm(2.2); sec.right_margin = Cm(2.2)
        try:
            sec.different_first_page_header_footer = True
        except Exception:
            pass
        _sectPr = sec._sectPr
        _pg = OxmlElement('w:pgNumType'); _pg.set(qn('w:start'), '0')
        _sectPr.append(_pg)
        footer_page_numbers(sec)
        header_title(sec, d['title'])
    if os.path.exists(cover_img):
        from docx.shared import Cm as _Cm
        doc.add_picture(cover_img, width=_Cm(16.5))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    else:
        cover_page(doc, d)
    p = doc.add_paragraph()
    r = p.add_run(d['title'])
    r.bold = True; r.font.size = Pt(22); r.font.name = FONT
    r.font.color.rgb = NAVY
    p.style = doc.styles['Normal']
    r.font.rtl = True
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.page_break_before = True
    p.paragraph_format.space_after = Pt(14)
    bottom_gold_border(p)
    for b in d.get('blocks', []):
        if 'h' in b:
            heading(doc, b['h'], size=14)
        elif 'table' in b:
            add_table(doc, b['table'])
            add(doc, '', space_after=4)
        elif 'p' in b:
            add(doc, b['p'], space_after=4)
    doc.save(out)
    print("saved", out)

if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2])
