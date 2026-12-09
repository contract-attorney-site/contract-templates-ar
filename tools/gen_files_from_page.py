#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""توليد ملف التحميل (docx + pdf) من نص الصفحة النهائي.

التنسيق المطلوب لحاجز tools/word_link_gate.py:
  • أول بلوك في الـdocx = عنوان الصفحة (<h1>) — الحاجز بيشيله من المقارنة.
  • باقي البلوكات = نص #contract-fulltext بالحرف (بلا بلوكات copy-note/ft-hint).
  • مفيش غلاف نصي (كلمات زيادة = فشل).
"""
import re, os, sys, json, hashlib
ROOT = os.environ.get('SITE_ROOT', '/tmp/w57')
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import make_docx as M
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH


def container(html):
    m = re.search(r'<div[^>]*id="contract-fulltext"[^>]*>', html)
    if not m:
        return None
    i, depth, chunk = m.end(), 1, html[m.end():]
    for t in re.finditer(r'<div\b|</div>', html[i:]):
        depth += 1 if t.group(0) != '</div>' else -1
        if depth == 0:
            return html[i:i + t.start()]
    return html[i:]


def page_title(html):
    h1 = re.search(r'<h1[^>]*>(.*?)</h1>', html, re.S)
    if h1:
        t = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', h1.group(1))).strip()
        if t:
            return t
    tt = re.search(r'<title[^>]*>(.*?)</title>', html, re.S)
    if tt:
        return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', tt.group(1))).split('|')[0].strip()
    return ''


def blocks_of(chunk):
    out, pos = [], 0
    pat = re.compile(r'<(table|p|h[1-6])\b[^>]*>', re.I)
    while True:
        mm = pat.search(chunk, pos)
        if not mm:
            break
        kind = mm.group(1).lower()
        if kind == 'table':
            d, end = 0, None
            for t in re.finditer(r'</?table\b', chunk[mm.start():], re.I):
                d += 1 if t.group(0)[1] != '/' else -1
                if d == 0:
                    end = mm.start() + t.end(); break
            if end is None:
                break
            seg = chunk[mm.start():end]
            rows = []
            for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', seg, re.S):
                cells = [re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', c)).strip()
                         for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', tr, re.S)]
                rows.append(cells)
            if rows:
                out.append({'table': rows})
            pos = end
        else:
            close = '</%s>' % kind
            end = chunk.find(close, mm.end())
            if end < 0:
                break
            seg = chunk[mm.start():end + len(close)]
            pos = end + len(close)
            if re.search(r'class="[^"]*(copy-note|ft-hint)[^"]*"', seg):
                continue
            txt = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', chunk[mm.end():end])).strip()
            if txt:
                out.append({'h': txt} if kind[0] == 'h' else {'p': txt})
    return out


def cover_img(slug):
    for ext in ('png', 'webp'):
        p = os.path.join('assets', 'preview', '%s-cover-v2.%s' % (slug, ext))
        if os.path.exists(p):
            if ext == 'webp':
                try:
                    from PIL import Image
                    q = '/tmp/cv-%s.png' % slug
                    Image.open(p).convert('RGB').save(q)
                    return q
                except Exception:
                    return None
            return p
    return None


def build(slug, out):
    html = open(slug + '.html', encoding='utf-8').read()
    ch = container(html)
    if ch is None:
        raise SystemExit('no container: ' + slug)
    title, blocks = page_title(html), blocks_of(ch)
    # ملاحظة: مبنشيلش عنوان أول بلوك — الحاجز بيشيل أول بلوك من الملف لو طابق <h1>،
    # فأي عنوان جوه المتن لازم يفضل في الملف وإلا الحاجز يشوفه ناقص.
    doc = Document()
    try:
        for nm in ('Heading 1', 'Heading 2'):
            st = doc.styles[nm]
            st.font.color.rgb = M.NAVY; st.font.name = M.FONT
    except Exception:
        pass
    ci = cover_img(slug)
    if ci:
        doc.add_picture(ci, width=Cm(21.0), height=Cm(29.7))
        _cp = doc.paragraphs[-1]
        _cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _pf = _cp.paragraph_format
        _pf.space_before = Pt(0); _pf.space_after = Pt(0); _pf.line_spacing = 1.0
        _pf.left_indent = Cm(0); _pf.right_indent = Cm(0); _pf.first_line_indent = Cm(0)
        from docx.oxml import parse_xml
        _inline = doc.inline_shapes[-1]._inline
        _xml = _inline.xml
        _xml = _xml.replace('<wp:inline ', '<wp:anchor distT="0" distB="0" distL="0" distR="0" simplePos="0" relativeHeight="1" behindDoc="1" locked="0" layoutInCell="1" allowOverlap="1" ', 1)
        _xml = _xml.replace('</wp:inline>', '</wp:anchor>', 1)
        _xml = _xml.replace('<wp:extent', '<wp:simplePos x="0" y="0"/><wp:positionH relativeFrom="page"><wp:posOffset>0</wp:posOffset></wp:positionH><wp:positionV relativeFrom="page"><wp:posOffset>0</wp:posOffset></wp:positionV><wp:extent', 1)
        _xml = _xml.replace('/><wp:docPr', '/><wp:wrapNone/><wp:docPr', 1)
        _anchor = parse_xml(_xml)
        _inline.getparent().replace(_inline, _anchor)
        sec1 = doc.sections[0]
        sec1.page_width = Cm(21.0); sec1.page_height = Cm(29.7)
        for a in ('top_margin', 'bottom_margin', 'left_margin', 'right_margin',
                  'header_distance', 'footer_distance'):
            setattr(sec1, a, Cm(0))
        sec2 = doc.add_section(WD_SECTION.NEW_PAGE)
    else:
        sec2 = doc.sections[0]
    sec2.page_width = Cm(21.0); sec2.page_height = Cm(29.7)
    sec2.top_margin = Cm(2.2); sec2.bottom_margin = Cm(2.2)
    sec2.left_margin = Cm(2.2); sec2.right_margin = Cm(2.2)
    sec2.header.is_linked_to_previous = False
    sec2.footer.is_linked_to_previous = False
    if title:
        M.header_title(sec2, title)
    M.footer_page_numbers(sec2)
    if title:
        p = doc.add_paragraph()
        r = p.add_run(title)
        r.bold = True; r.font.size = Pt(20); r.font.name = M.FONT
        r.font.color.rgb = M.NAVY; r.font.rtl = True
        p.style = doc.styles['Normal']
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(14)
        p.paragraph_format.keep_with_next = True
        M.bottom_gold_border(p)
    for b in blocks:
        if 'h' in b:
            M.heading(doc, b['h'], size=14)
        elif 'table' in b:
            M.add_table(doc, b['table'])
            M.add(doc, '', space_after=4)
        else:
            M.add(doc, b['p'], space_after=4)
    doc.save(out)
    M._deterministic_zip(out)
    return title, len(blocks)


def sha8(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()[:8]


if __name__ == '__main__':
    for slug in sys.argv[1:]:
        out = os.path.join('files', slug + '.docx')
        t, n = build(slug, out)
        print(slug, '|', t, '| blocks', n, '| sha', sha8(out))
