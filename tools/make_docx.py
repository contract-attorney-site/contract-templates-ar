#!/usr/bin/env python3
import json, os, sys
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.text.paragraph import Paragraph

NAVY = RGBColor(0x12, 0x20, 0x3A)
GOLD = RGBColor(0xB0, 0x8D, 0x3F)
NAVY_HEX = '12203A'
GOLD_HEX = 'B08D3F'
FONT = 'Amiri'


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


def footer_page_numbers(section, total_pages=None):
    f = section.footer
    p = f.paragraphs[0] if f.paragraphs else f.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _pPr = p._p.get_or_add_pPr()
    if _pPr.find(qn('w:bidi')) is None:
        _pPr.append(OxmlElement('w:bidi'))
    def _run(t):
        r = p.add_run(t); r.font.size = Pt(9); r.font.name = FONT; r.font.color.rgb = NAVY; r.font.rtl = True
    def _fld_simple(instr):
        fld = OxmlElement('w:fldSimple'); fld.set(qn('w:instr'), instr)
        run = OxmlElement('w:r'); t = OxmlElement('w:t'); t.text = '1'; run.append(t); fld.append(run)
        p._p.append(fld)

    def _fld(instr):
        r1 = OxmlElement('w:r'); fc = OxmlElement('w:fldChar'); fc.set(qn('w:fldCharType'), 'begin'); r1.append(fc)
        r2 = OxmlElement('w:r'); it = OxmlElement('w:instrText'); it.set(qn('xml:space'), 'preserve'); it.text = ' %s ' % instr.strip(); r2.append(it)
        r3 = OxmlElement('w:r'); fs = OxmlElement('w:fldChar'); fs.set(qn('w:fldCharType'), 'separate'); r3.append(fs)
        r4 = OxmlElement('w:r'); t = OxmlElement('w:t'); t.text = '1'; r4.append(t)
        r5 = OxmlElement('w:r'); fe = OxmlElement('w:fldChar'); fe.set(qn('w:fldCharType'), 'end'); r5.append(fe)
        for _r in (r1, r2, r3, r4, r5):
            p._p.append(_r)
    _run('صفحة ')
    _fld_simple(' PAGE ')
    _run(' من ')
    _fld_simple(' NUMPAGES ')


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


def add(doc, text, bold=False, size=12.5, space_after=8, align='right'):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = bold; r.font.size = Pt(size); r.font.name = FONT
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.45
    p.paragraph_format.keep_together = True
    rtl(p)
    if align == 'center':
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    else:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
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
        rowobj = t.add_row(); cells = rowobj.cells
        nonempty = [c for c in row if str(c).strip()]
        if len(nonempty) == 1 and str(row[0]).strip() and cols > 1:
            merged = cells[0]
            for c in cells[1:]:
                merged = merged.merge(c)
            cells = [merged] + [None] * (cols - 1)
        for ci in range(cols):
            txt = row[ci] if ci < len(row) else ''
            cell = cells[ci]
            if cell is None:
                continue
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
    p.style = doc.styles['Normal']
    p.paragraph_format.space_before = Pt(10); p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    rtl(p)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Cm(0)
    p.paragraph_format.right_indent = Cm(0)
    p.paragraph_format.first_line_indent = Cm(0)
    bottom_gold_border(p)
    return p


def _deterministic_zip(path):
    """Rewrite the .docx zip with fixed timestamps and a stable entry order so the bytes are reproducible."""
    import zipfile, shutil
    tmp = path + '.tmpzip'
    with zipfile.ZipFile(path, 'r') as zin:
        names = sorted(zin.namelist())
        with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
            for n in names:
                zi = zipfile.ZipInfo(n, date_time=(1980, 1, 1, 0, 0, 0))
                zi.compress_type = zipfile.ZIP_DEFLATED
                zi.external_attr = 0o600 << 16
                zout.writestr(zi, zin.read(n))
    shutil.move(tmp, path)

def build(src, out, total_pages=None):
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
    if os.path.exists(cover_img):
        from docx.shared import Cm as _Cm
        doc.add_picture(cover_img, width=_Cm(21.0), height=_Cm(29.7))
        _cp = doc.paragraphs[-1]
        _cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _pf = _cp.paragraph_format
        _pf.space_before = Pt(0); _pf.space_after = Pt(0)
        _pf.line_spacing = 1.0
        _pf.left_indent = _Cm(0); _pf.right_indent = _Cm(0)
        _pf.first_line_indent = _Cm(0)
        # full-bleed: rewrite the inline picture as a page-anchored floating image at 0,0
        from docx.oxml import parse_xml
        _inline = doc.inline_shapes[-1]._inline
        _xml = _inline.xml
        _xml = _xml.replace('<wp:inline ', '<wp:anchor distT="0" distB="0" distL="0" distR="0" simplePos="0" relativeHeight="1" behindDoc="1" locked="0" layoutInCell="1" allowOverlap="1" ', 1)
        _xml = _xml.replace('</wp:inline>', '</wp:anchor>', 1)
        _xml = _xml.replace('<wp:extent', '<wp:simplePos x="0" y="0"/><wp:positionH relativeFrom="page"><wp:posOffset>0</wp:posOffset></wp:positionH><wp:positionV relativeFrom="page"><wp:posOffset>0</wp:posOffset></wp:positionV><wp:extent', 1)
        _xml = _xml.replace('/><wp:docPr', '/><wp:wrapNone/><wp:docPr', 1)
        _anchor = parse_xml(_xml)
        _inline.getparent().replace(_inline, _anchor)
    else:
        cover_page(doc, d)

    def _page(sec):
        sec.page_width = Cm(21.0); sec.page_height = Cm(29.7)
        sec.top_margin = Cm(2.2); sec.bottom_margin = Cm(2.2)
        sec.left_margin = Cm(2.2); sec.right_margin = Cm(2.2)

    sec1 = doc.sections[0]
    _page(sec1)
    sec1.top_margin = Cm(0); sec1.bottom_margin = Cm(0)
    sec1.left_margin = Cm(0); sec1.right_margin = Cm(0)
    sec1.header_distance = Cm(0); sec1.footer_distance = Cm(0)
    sec1.footer.is_linked_to_previous = False
    sec1.header.is_linked_to_previous = False
    for _p in list(sec1.footer.paragraphs):
        for _r in list(_p.runs):
            _r._r.getparent().remove(_r._r)

    sec2 = doc.add_section(WD_SECTION.NEW_PAGE)
    _page(sec2)
    sec2.header.is_linked_to_previous = False
    sec2.footer.is_linked_to_previous = False
    footer_page_numbers(sec2, total_pages)

    p = doc.add_paragraph()
    r = p.add_run(d['title'])
    r.bold = True; r.font.size = Pt(20); r.font.name = FONT
    r.font.color.rgb = NAVY
    p.style = doc.styles['Normal']
    r.font.rtl = True
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(14)
    p.paragraph_format.keep_with_next = True
    bottom_gold_border(p)
    for b in d.get('blocks', []):
        if 'h' in b:
            heading(doc, b['h'], size=14)
        elif 'table' in b:
            add_table(doc, b['table'])
            add(doc, '', space_after=4)
        elif 'p' in b:
            add(doc, b['p'], space_after=4)
    # guard: never emit the title twice (cover/header already carries it)
    _bps = [ch for ch in doc.element.body.iterchildren() if ch.tag.endswith('}p')]
    _seen = []
    for _ch in _bps:
        _t = ' '.join(Paragraph(_ch, doc).text.split())
        if not _t:
            continue
        if _t == d.get('title', '') and _t in _seen:
            _ch.getparent().remove(_ch)
            continue
        _seen.append(_t)
    doc.save(out)
    print("saved", out)

if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2])
    _deterministic_zip(out)

