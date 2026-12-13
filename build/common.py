# -*- coding: utf-8 -*-
import os, re, json, hashlib, subprocess, html, urllib.parse
ROOT = '/tmp/site'
MASTER = open(os.path.join(ROOT, 'work-at-height-permit.html'), encoding='utf-8').read()
I_BODY = MASTER.index('<body>')
I_MAIN = MASTER.index('<main class="wrap">') + len('<main class="wrap">')
I_END = MASTER.index('</main>')
HEAD = MASTER[:I_BODY]
HEADER = MASTER[I_BODY:I_MAIN]
FOOT = MASTER[I_END:]
M_SLUG = 'work-at-height-permit'
M_TITLE = 'تصريح عمل على ارتفاع'
M_DESC = 'تصريح للأعمال التي تُنفذ على ارتفاع، يحدد وسيلة الوصول وحالة السقالة أو الرافعة ومعدات الوقاية من السقوط وإقرار العاملين قبل البدء.'
M_DOCX = 'b7f3cdd1'
M_PDF = 'df94a3e9'

def sha8(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()[:8]

def esc(s):
    return html.escape(s, quote=True)

# ---------- ألوان ----------
def lum(hexc):
    r, g, b = [int(hexc[i:i+2], 16)/255 for i in (1, 3, 5)]
    f = lambda c: c/12.92 if c <= 0.03928 else ((c+0.055)/1.055)**2.4
    return 0.2126*f(r)+0.7152*f(g)+0.0722*f(b)

def ratio(a, b='#FFFFFF'):
    la, lb = lum(a), lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi+0.05)/(lo+0.05)

def darken_until(hexc, target=4.6):
    c = hexc
    for _ in range(40):
        if ratio(c) >= target:
            return c
        r, g, b = [int(c[i:i+2], 16) for i in (1, 3, 5)]
        r, g, b = [max(0, int(v*0.94)) for v in (r, g, b)]
        c = '#%02X%02X%02X' % (r, g, b)
    return c

# ---------- أيقونات ----------
ICONS = {
 'heart':'<path d="M12 20s-7-4.4-7-9.3A4.2 4.2 0 0 1 12 7a4.2 4.2 0 0 1 7 3.7C19 15.6 12 20 12 20z"/>',
 'star':'<path d="M12 4l2.4 4.9 5.4.8-3.9 3.8.9 5.4-4.8-2.5-4.8 2.5.9-5.4L4.2 9.7l5.4-.8z"/>',
 'briefcase':'<rect x="3" y="7" width="18" height="12" rx="2"/><path d="M8 7V5h8v2"/>',
 'store':'<path d="M4 9h16v10a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1z"/><path d="M4 9l2-4h12l2 4"/>',
 'cap':'<path d="M3 9l9-4 9 4-9 4z"/><path d="M7 11v4c0 1.7 2.2 3 5 3s5-1.3 5-3v-4"/>',
 'rings':'<circle cx="9" cy="13" r="4"/><circle cx="15" cy="13" r="4"/>',
 'plane':'<path d="M2 12l19-8-8 19-2.5-7.5z"/>',
 'crescent':'<path d="M17 12a6 6 0 1 1-6-6 5 5 0 0 0 6 6z"/>',
 'flag':'<path d="M6 21V4h9l-1 3 1 3H6"/>',
 'trophy':'<path d="M8 4h8v4a4 4 0 0 1-8 0z"/><path d="M8 5H5v2a3 3 0 0 0 3 3"/><path d="M16 5h3v2a3 3 0 0 1-3 3"/><path d="M10 14h4l1 4H9z"/>',
 'handshake':'<path d="M3 13l4-4 5 5 5-5 4 4"/><path d="M7 15l3 3 2-2 2 2 3-3"/>',
 'chat':'<path d="M4 6h16v9H9l-5 4z"/>',
 'building':'<path d="M5 20V6l7-3 7 3v14"/><path d="M9 9h2M13 9h2M9 13h2M13 13h2"/>',
 'users':'<circle cx="9" cy="9" r="3"/><path d="M4 20c0-3 2.2-5 5-5s5 2 5 5"/><circle cx="17" cy="10" r="2.4"/><path d="M15 20c0-2.3 1.4-3.8 3.5-3.8S22 17.7 22 20"/>',
 'door':'<path d="M6 21V4h9v17"/><path d="M15 12h.01"/>',
 'badge':'<circle cx="12" cy="9" r="5"/><path d="M9 14l-1 6 4-2 4 2-1-6"/>',
 'lantern':'<path d="M9 4h6"/><path d="M10 4v2h4V4"/><path d="M8 8h8v8a4 4 0 0 1-8 0z"/><path d="M12 20v2"/>',
 'medal':'<circle cx="12" cy="15" r="4"/><path d="M9 11L7 3h10l-2 8"/>',
 'seal':'<circle cx="12" cy="12" r="8"/><path d="M12 8v8M8.5 12h7"/>',
}

def icon(name, cls=''):
    return '<svg viewBox="0 0 24 24" aria-hidden="true" class="%s">%s</svg>' % (cls, ICONS[name])

# ---------- docx ----------
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

PPR_SUCC = ('w:adjustRightInd','w:snapToGrid','w:spacing','w:ind','w:contextualSpacing',
            'w:mirrorIndents','w:suppressOverlap','w:jc','w:textDirection','w:textAlignment',
            'w:textboxTightWrap','w:outlineLvl','w:divId','w:cnfStyle','w:rPr','w:sectPr','w:pPrChange')

def _bidi(p):
    pPr = p._p.get_or_add_pPr()
    if pPr.find(qn('w:bidi')) is not None:
        return
    e = OxmlElement('w:bidi')
    for tag in PPR_SUCC:
        n = pPr.find(qn(tag))
        if n is not None:
            n.addprevious(e)
            return
    pPr.append(e)

def _run_rtl(run):
    rPr = run._element.get_or_add_rPr()
    if rPr.find(qn('w:rtl')) is not None:
        return
    e = OxmlElement('w:rtl')
    for tag in ('w:cs','w:em','w:lang','w:eastAsianLayout','w:specVanish','w:oMath'):
        n = rPr.find(qn(tag))
        if n is not None:
            n.addprevious(e)
            return
    rPr.append(e)

def doc_setup(doc, landscape=False):
    st = doc.styles['Normal']
    st.font.name = 'Noto Naskh Arabic'
    st.font.size = Pt(12.5)
    rPr = st.element.get_or_add_rPr()
    rf = rPr.find(qn('w:rFonts'))
    if rf is None:
        rf = OxmlElement('w:rFonts'); rPr.append(rf)
    for a in ('w:ascii', 'w:hAnsi', 'w:cs'):
        rf.set(qn(a), 'Noto Naskh Arabic')
    sec = doc.sections[0]
    if landscape:
        sec.orientation = WD_ORIENT.LANDSCAPE
        sec.page_width, sec.page_height = Cm(29.7), Cm(21)
        sec.left_margin = sec.right_margin = Cm(1.8)
        sec.top_margin = sec.bottom_margin = Cm(1.4)
    else:
        sec.page_width, sec.page_height = Cm(21), Cm(29.7)
        sec.left_margin = sec.right_margin = Cm(2.2)
        sec.top_margin = Cm(2.0); sec.bottom_margin = Cm(2.0)
    return sec

def add_par(doc, text, size=12.5, bold=False, align='right', color=None, space_after=8, line=1.7):
    p = doc.add_paragraph()
    # فى فقرة bidi، jc=left تعنى «بداية السطر» = يمين الشاشة، وjc=right تعنى آخره
    p.alignment = {'right': WD_ALIGN_PARAGRAPH.LEFT, 'center': WD_ALIGN_PARAGRAPH.CENTER,
                   'just': WD_ALIGN_PARAGRAPH.JUSTIFY, 'left': WD_ALIGN_PARAGRAPH.RIGHT}[align]
    _bidi(p)
    pf = p.paragraph_format
    pf.space_after = Pt(space_after); pf.line_spacing = line
    r = p.add_run(text)
    r.font.size = Pt(size); r.bold = bold
    if color:
        r.font.color.rgb = RGBColor.from_string(color)
    _run_rtl(r)
    return p

def add_title(doc, text, size=17):
    p = add_par(doc, text, size=size, bold=True, align='center', color='12263A', space_after=14)
    pPr = p._p.get_or_add_pPr()
    pbdr = OxmlElement('w:pBdr'); b = OxmlElement('w:bottom')
    b.set(qn('w:val'), 'single'); b.set(qn('w:sz'), '8'); b.set(qn('w:space'), '6'); b.set(qn('w:color'), 'B08D57')
    pbdr.append(b); pPr.append(pbdr)
    return p

def add_table(doc, rows, header=True, widths=None):
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = 'Table Grid'
    t.alignment = 2
    for i, row in enumerate(rows):
        for j, cell in enumerate(row):
            c = t.cell(i, j)
            c.text = ''
            p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.RIGHT; _bidi(p)
            r = p.add_run(cell); r.font.size = Pt(11.5); _run_rtl(r)
            if header and i == 0:
                r.bold = True
                tcPr = c._tc.get_or_add_tcPr()
                sh = OxmlElement('w:shd'); sh.set(qn('w:fill'), 'F6F2EA'); sh.set(qn('w:val'), 'clear')
                tcPr.append(sh)
    if widths:
        for j, w in enumerate(widths):
            for row in t.rows:
                row.cells[j].width = Cm(w)
    return t

def to_pdf(docx_path, outdir):
    subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', outdir, docx_path],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)
    return docx_path[:-5] + '.pdf'

def make_preview(pdf_path, out_webp, w=620, h=876, dpi=150):
    base = pdf_path[:-4]
    subprocess.run(['pdftoppm', '-r', str(dpi), '-f', '1', '-l', '1', '-png', pdf_path, base],
                   check=True, timeout=120)
    png = base + '-1.png'
    from PIL import Image
    im = Image.open(png).convert('RGB')
    im = im.resize((w, h), Image.LANCZOS)
    im.save(out_webp, 'WEBP', quality=84, method=6)
    os.remove(png)
    return out_webp

def make_og(preview_webp, out_jpg, title, accent, w=1200, h=630):
    from PIL import Image, ImageDraw, ImageFont
    canvas = Image.new('RGB', (w, h), '#FAF6EE')
    d = ImageDraw.Draw(canvas)
    d.rectangle([0, 0, w, 10], fill=accent)
    doc = Image.open(preview_webp).convert('RGB')
    dh = h - 120
    dw = int(doc.width * dh / doc.height)
    doc = doc.resize((dw, dh), Image.LANCZOS)
    x = w - dw - 60
    canvas.paste(doc, (x, 70))
    d.rectangle([x - 3, 70, x - 1, 70 + dh], fill='#E4D9BE')
    fpath = '/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf'
    if not os.path.exists(fpath):
        fpath = '/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf'
    f_brand = ImageFont.truetype(fpath, 30)
    f_title = ImageFont.truetype(fpath, 52)
    left = 64
    d.text((left, 90), 'محامي عقود', font=f_brand, fill=accent)
    lat = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    d.text((left, 140), 'arabiccontracts.com', font=ImageFont.truetype(lat, 22), fill='#8C8577')
    words = title.split()
    lines, cur = [], ''
    for wd in words:
        t = (cur + ' ' + wd).strip()
        if d.textlength(t, font=f_title) > (x - left - 50) and cur:
            lines.append(cur); cur = wd
        else:
            cur = t
    lines.append(cur)
    y = 240
    for ln in lines[:4]:
        d.text((left, y), ln, font=f_title, fill='#12263A')
        y += 72
    canvas.save(out_jpg, 'JPEG', quality=88, optimize=True)
    return out_jpg

# ---------- الصفحة ----------
def page_shell(slug, h1, title_tag, desc, og_name, body, theme_css='', extra_css=''):
    head = HEAD
    head = head.replace(M_SLUG, slug)
    head = head.replace(urllib.parse.quote('https://arabiccontracts.com/' + M_SLUG + '.html', safe=''),
                        urllib.parse.quote('https://arabiccontracts.com/' + slug + '.html', safe=''))
    head = head.replace(M_TITLE, h1)
    head = head.replace(M_DESC, esc(desc))
    head = head.replace('نموذج ' + h1 + ' | محامي عقود', title_tag)
    head = head.replace('https://arabiccontracts.com/og/' + slug + '-og.jpg', 'https://arabiccontracts.com/og/' + og_name)
    head = head.replace('</head>', extra_css + '</head>')
    foot = FOOT.replace(M_SLUG, slug)
    foot = foot.replace(urllib.parse.quote(M_TITLE, safe=''), urllib.parse.quote(h1, safe=''))
    foot = foot.replace(urllib.parse.quote('https://arabiccontracts.com/' + M_SLUG + '.html', safe=''),
                        urllib.parse.quote('https://arabiccontracts.com/' + slug + '.html', safe=''))
    return head + HEADER + body + foot

def letters_css_link():
    h = sha8(os.path.join(ROOT, 'assets/letters.css'))
    return '<link rel="stylesheet" href="/assets/letters.css?v=%s">' % h
