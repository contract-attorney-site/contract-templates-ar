#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""توليد معاينة الكارت من أول صفحة فيها نص فعلي في ملف الـWord.

    python3 tools/make_preview.py purchase-order quotation ...
    python3 tools/make_preview.py --blanks        # كل الكروت اللي معاينتها غلاف فاضي

القاعدة (طلب المالك ٧ ديسمبر ٨:٢٦ م): أي صفحة نصها أقل من 200 حرف تترفض كمعاينة،
والمعاينة تتولد من أول صفحة فيها نص فعلي — يعني الغلاف الكحلي بيتخطى.
المقاس ٣٩٠×٢٦٠، القص ١٢ بكسل فوق أول سطر.
"""
import os, json, re, sys, subprocess, tempfile, shutil
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_SPEC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'preview_spec.json')
try:
    _S = json.load(open(_SPEC, encoding='utf-8'))
except Exception:
    _S = {}
MIN_CHARS = _S.get('min_chars', 500)
MAX_FLAT = _S.get('max_single_colour_share', 0.90)
SCAN_PAGES = _S.get('scan_pages', 5)
W, H = 390, 260
DPI = 150
CACHE = '/tmp/preview-pdf'

def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)

def to_pdf(docx):
    os.makedirs(CACHE, exist_ok=True)
    base = os.path.splitext(os.path.basename(docx))[0]
    pdf = os.path.join(CACHE, base + '.pdf')
    if not os.path.exists(pdf) or os.path.getmtime(pdf) < os.path.getmtime(docx):
        sh(['libreoffice', '--headless', '--convert-to', 'pdf', '--outdir', CACHE, docx])
    if not os.path.exists(pdf):
        raise RuntimeError('فشل تحويل ' + docx)
    return pdf

def page_chars(pdf, n):
    out = sh(['pdftotext', '-f', str(n), '-l', str(n), pdf, '-']).stdout
    return len(re.sub(r'\s+', '', out))

def is_flat(png):
    """صفحة لون واحد (غلاف) = تترفض"""
    from PIL import Image as I
    im = I.open(png).convert('RGB').resize((60, 40))
    cols = im.getcolors(60*40); cols.sort(reverse=True)
    return cols[0][0] / (60*40) > MAX_FLAT

def first_content_page(pdf, maxp=5):
    info = sh(['pdfinfo', pdf]).stdout
    total = int(re.search(r'Pages:\s+(\d+)', info).group(1)) if re.search(r'Pages:\s+(\d+)', info) else 1
    for n in range(1, min(total, maxp) + 1):
        if page_chars(pdf, n) < MIN_CHARS:
            continue
        probe = render(pdf, n, os.path.join(tempfile.gettempdir(), 'probe-%d' % n))
        if is_flat(probe + '.png'):
            continue
        return n
    return None

def render(pdf, page, out_png):
    sh(['pdftoppm', '-r', str(DPI), '-f', str(page), '-l', str(page), '-png', '-singlefile', pdf, out_png])
    return out_png

def fullpage(img_path, out_path):
    im = Image.open(img_path).convert('RGB')
    w = 620
    h = int(im.height * w / im.width)
    im.resize((w, h), Image.LANCZOS).save(out_path, 'WEBP', quality=82, method=6)
    return out_path

def crop(img_path, out_path):
    im = Image.open(img_path).convert('RGB')
    w, h = im.size
    px = im.load()
    top = 0
    for y in range(h):
        row_nonwhite = 0
        for x in range(0, w, 3):
            r, g, b = px[x, y]
            if r < 245 or g < 245 or b < 245:
                row_nonwhite += 1
        if row_nonwhite > 4:
            top = max(0, y - 12)
            break
    box_h = int(w * H / W)
    if top + box_h > h:
        top = max(0, h - box_h)
    im2 = im.crop((0, top, w, top + box_h)).resize((W, H), Image.LANCZOS)
    im2.save(out_path, 'WEBP', quality=82, method=6)
    return out_path

def slug_docx(slug):
    src = open(os.path.join(ROOT, slug + '.html'), encoding='utf-8', errors='ignore').read()
    m = re.search(r'href="(/files/[^"?]+\.docx)', src)
    return m.group(1).lstrip('/') if m else None

def make(slug, verbose=True):
    rel = slug_docx(slug)
    if not rel:
        return (slug, 'مفيش ملف Word')
    docx = os.path.join(ROOT, rel)
    pdf = to_pdf(docx)
    page = first_content_page(pdf)
    if not page:
        return (slug, 'كل الصفحات أقل من %d حرف' % MIN_CHARS)
    png = render(pdf, page, os.path.join(tempfile.gettempdir(), 'pv-' + slug))
    out = os.path.join(ROOT, 'assets', 'preview', slug + '-page1-v4.webp')
    fullpage(png + '.png', out)
    return (slug, 'صفحة %d -> %s' % (page, os.path.relpath(out, ROOT)))

def blanks():
    import glob
    from PIL import ImageStat
    res = []
    for p in glob.glob(os.path.join(ROOT, 'assets', 'preview', '*-page1*.webp')):
        im = Image.open(p).convert('RGB')
        small = im.resize((60, 40))
        cols = small.getcolors(60 * 40)
        cols.sort(reverse=True)
        if cols[0][0] / (60 * 40) > 0.6:
            slug = re.sub(r'-page1(-v\d+)?\.webp$', '', os.path.basename(p))
            res.append(slug)
    return sorted(set(res))

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if '--blanks' in sys.argv:
        args = blanks()
    print('targets:', len(args))
    for s in args:
        try:
            print(*make(s))
        except Exception as e:
            print(s, 'ERROR', e)
