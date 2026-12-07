#!/usr/bin/env python3
"""يبني من src/<slug>.json :
   - ملف Word في files/<slug>.docx
   - بلوك نص العقد الكامل داخل <slug>.html
مصدر واحد: نفس الـJSON يغذي الصفحة والملف، بما في ذلك الجداول.
"""
import json, os, re, sys, html as H
sys.path.insert(0, os.path.dirname(__file__))
from make_docx import build as build_docx

ROOT = os.getcwd()
SRC = os.path.join(ROOT, 'src')
FILES = os.path.join(ROOT, 'files')
NOTE = 'النسخ ممنوع. لتحميل النموذج استخدم زرار التحميل.'

CSS = ('<style id="contract-fulltext-css">'
 '.ft-hint{display:block;font-size:12.5px;color:#6b7280;margin:10px 0 6px;line-height:1.7}'
 '.ft-scroll{overflow-x:auto;-webkit-overflow-scrolling:touch;margin:10px 0 14px}'
 '.ft-scroll .ft-table{margin:0;min-width:720px;table-layout:auto;word-break:normal;overflow-wrap:normal}'
 '#contract-fulltext{background:#fff;border:1px solid #e2ddd3;border-radius:12px;'
 'padding:22px 20px;margin:26px auto;max-width:75ch;text-align:right;'
 '-webkit-user-select:none;-moz-user-select:none;user-select:none;line-height:2}'
 '#contract-fulltext h2{font-size:22px;margin:0 0 6px;font-weight:800}'
 '.fulltext-h{max-width:75ch;margin:34px auto 0;text-align:right;font-size:22px}'
 '#contract-fulltext .art{margin:20px 0 0}'
 '#contract-fulltext .art h3{font-size:16px;margin:0 0 6px;font-weight:800;color:#12203a}'
 '#contract-fulltext .art p{margin:0 0 8px;font-size:16px;color:#1c1c1c}'
 '#contract-fulltext table.ft-table{width:100%;border-collapse:collapse;margin:10px 0 14px;'
 'font-size:15px;line-height:1.8}'
 '#contract-fulltext table.ft-table th,#contract-fulltext table.ft-table td{'
 'border:1px solid #ddd;padding:8px 10px;text-align:right;vertical-align:top}'
 '#contract-fulltext table.ft-table th{background:#f6f2ea;font-weight:800}'
 '@media(max-width:520px){#contract-fulltext table.ft-table{table-layout:fixed;font-size:13px}'
 '#contract-fulltext table.ft-table th,#contract-fulltext table.ft-table td{padding:5px 4px;'
 'word-break:break-word;overflow-wrap:anywhere}}'
 '#contract-fulltext .copy-note{margin-top:18px;padding-top:12px;border-top:1px solid #eee;'
 'font-size:13px;color:#8a6d3b;font-weight:700}'
 '</style>')

GUARD = ('<script>(function(){var b=document.getElementById("contract-fulltext");if(!b)return;'
 '["copy","cut","contextmenu","dragstart","selectstart"].forEach(function(t){'
 'b.addEventListener(t,function(e){e.preventDefault();return false})});'
 'document.addEventListener("keydown",function(e){var k=(e.key||"").toLowerCase();'
 'if((e.ctrlKey||e.metaKey)&&(k==="c"||k==="x"||k==="u"||k==="s"||k==="a")){'
 'var t=e.target;if(b.contains(t)||t===document.body){e.preventDefault()}}})})();</script>')

AR_ORD = ['الأولى','الثانية','الثالثة','الرابعة','الخامسة','السادسة','السابعة','الثامنة','التاسعة','العاشرة',
          'الحادية عشرة','الثانية عشرة','الثالثة عشرة','الرابعة عشرة','الخامسة عشرة','السادسة عشرة',
          'السابعة عشرة','الثامنة عشرة','التاسعة عشرة','العشرون','الحادية والعشرون','الثانية والعشرون']
def ARABIC_NUM(i):
    return AR_ORD[i-1] if i <= len(AR_ORD) else str(i)

def table_html(rows):
    if not rows:
        return ''
    head = rows[0]
    body = rows[1:]
    out = ['<table class="ft-table" dir="rtl">']
    ne = [c for c in head if str(c).strip()]
    if len(ne) == 1 and len(head) > 1:
        out.append('<thead><tr><th colspan="%d">%s</th></tr></thead>' % (len(head), H.escape(str(ne[0]))))
    else:
        out.append('<thead><tr>' + ''.join('<th>%s</th>' % H.escape(str(c)) for c in head) + '</tr></thead>')
    if body:
        out.append('<tbody>')
        for r in body:
            out.append('<tr>' + ''.join('<td>%s</td>' % H.escape(str(c)) for c in r) + '</tr>')
        out.append('</tbody>')
    out.append('</table>')
    return '\n'.join(out)

def block(d):
    out = ['<div id="contract-fulltext" dir="rtl">', '<h2>%s</h2>' % H.escape(d['title'])]
    n = 0
    for b in d.get('blocks', []):
        if 'h' in b:
            _h = str(b['h']).strip()
            if _h.startswith('البند'):
                n += 1
                # المرساة لازم تتولد مع القسم، وإلا كل لينكات الفهرس بتضغط على لا شيء
                out.append('<div class="art" id="ft-sec-%d"><h3>%s</h3></div>' % (n, H.escape(b['h'])))
            else:
                out.append('<div class="art"><h3>%s</h3></div>' % H.escape(b['h']))
        elif 'table' in b:
            _t = table_html(b['table'])
            _cols = len([c for c in b['table'][0]]) if b['table'] else 0
            if _cols >= 4:
                out.append('<p class="ft-hint">اسحب الجدول أفقيًا لعرض بقية الأعمدة</p><div class="ft-scroll">' + _t + '</div>')
            else:
                out.append(_t)
        elif 'p' in b:
            out.append('<p>%s</p>' % H.escape(b['p']))
    out.append('</div>')
    return '\n'.join(out)


def _span(s, start=0):
    import re as _re
    i = s.find('<div id="contract-fulltext"', start)
    if i < 0:
        return None
    j = i; depth = 0
    while True:
        no = s.find('<div', j + 1); nc = s.find('</div>', j + 1)
        if nc < 0:
            return (i, len(s))
        if no != -1 and no < nc:
            depth += 1; j = no
        else:
            if depth == 0:
                return (i, nc + 6)
            depth -= 1; j = nc


def replace_block(s, blk):
    sp = _span(s, 0)
    while sp:
        s = s[:sp[0]] + s[sp[1]:]
        sp = _span(s, 0)
    anchor = s.find('<p class="rights"')
    if anchor < 0:
        anchor = s.find('</main>')
    if anchor < 0:
        return s + blk
    return s[:anchor] + blk + '\n' + s[anchor:]

def inject(page_path, blk):
    s = open(page_path, encoding='utf-8').read()
    s2 = replace_block(s, blk)
    if s2 != s:
        open(page_path, 'w', encoding='utf-8').write(s2)
        return
    s = re.sub(r'<style id="contract-fulltext-css">.*?</style>', '', s, flags=re.S)
    s = re.sub(r'<h2 class="fulltext-h">.*?</h2>', '', s, flags=re.S)
    s = re.sub(r'<style id="contract-fulltext-css">.*?</style>', '', s, flags=re.S)
    while True:
        s2 = re.sub(r'<div id="contract-fulltext".*?<p class="copy-note">.*?</p>', '', s, count=1, flags=re.S)
        if s2 == s:
            break
        s = s2
    s = re.sub(r'<script>\(function\(\)\{var b=document\.getElementById\("contract-fulltext"\).*?</script>', '', s, flags=re.S)
    anchor = re.search(r'<section[^>]*>(?:(?!</section>).)*?كيف تستلم النموذج', s, flags=re.S)
    ins = CSS + '<h2 class="fulltext-h">نص العقد الكامل</h2>' + blk + GUARD
    # حدود الإدراج ثابتة: سطرين فاضيين قبل وبعد، مش سطر جديد كل تشغيل
    body = ins.strip('\n')
    if anchor:
        head = s[:anchor.start()].rstrip('\n')
        s = head + '\n\n' + body + '\n\n' + s[anchor.start():]
    elif '</main>' in s:
        s = s.replace('</main>', '\n\n' + body + '\n\n</main>', 1)
    else:
        s = s.replace('</body>', '\n\n' + body + '\n\n</body>', 1)
    open(page_path, 'w', encoding='utf-8').write(s)

def set_hash(page_path, slug, digest):
    s = open(page_path, encoding='utf-8').read()
    s = re.sub(r'<p class="file-hash">.*?</p>', '', s, flags=re.S)
    line = ('<p class="file-hash">\u0628\u0635\u0645\u0629 \u0645\u0644\u0641 Word '
            '(SHA-256): <code>%s</code></p>' % digest)
    s = s.replace('<a class="cta" href="files/%s.docx"' % slug, line + '\n<a class="cta" href="files/%s.docx"' % slug, 1)
    open(page_path, 'w', encoding='utf-8').write(s)


def _measure_pages(docx_path):
    import subprocess, tempfile, glob, re as _re
    try:
        out = tempfile.mkdtemp()
        subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', out, docx_path],
                       check=True, capture_output=True, timeout=180)
        pdf = glob.glob(os.path.join(out, '*.pdf'))[0]
        r = subprocess.run(['pdfinfo', pdf], capture_output=True, text=True, timeout=60)
        m = _re.search(r'Pages:\s+(\d+)', r.stdout)
        return int(m.group(1)) if m else None
    except Exception:
        return None


def strip_hash(page_path):
    import re as _re
    s = open(page_path, encoding='utf-8').read()
    s2 = _re.sub(r'\n?<p class="file-hash">.*?</p>', '', s, flags=_re.S)
    s2 = _re.sub(r'\s*<p class="trust-line">[^<]*</p>', '', s2)
    if s2 != s:
        open(page_path, 'w', encoding='utf-8').write(s2)


def sync_sections(page_path, d):
    """قائمة «أقسام النموذج» تتزامن مع ترتيب العناوين في المستند نفسه."""
    import re as _re, html as _h
    s = open(page_path, encoding='utf-8').read()
    heads = [str(b['h']).strip() for b in d.get('blocks', []) if 'h' in b]
    if not heads:
        return 0
    items = ''.join('<li>%s</li>' % _h.escape(x) for x in heads)
    m = _re.search(r'<ul class="clauses">[\s\S]*?</ul>', s)
    if not m:
        return 0
    s = s[:m.start()] + '<ul class="clauses">' + items + '</ul>' + s[m.end():]
    open(page_path, 'w', encoding='utf-8').write(s)
    return len(heads)


def refresh_copy(page_path, d, docx_path):
    """Rewrite the page's own description from the built file: counts and page total only."""
    import re as _re
    s = open(page_path, encoding='utf-8').read()
    arts = sum(1 for b in d.get('blocks', []) if 'p' in b and _re.match(r'^\d+-\d+', str(b['p']).strip()))
    secs = sum(1 for b in d.get('blocks', []) if 'h' in b)
    pages = _measure_pages(docx_path)
    if pages is None:
        m = _re.search(r'العقد (\d+) صفحات', s)
        pages = int(m.group(1)) if m else ''
    name = d['title']
    lede = ('%s — النص كامل على هذه الصفحة للقراءة والاسترشاد، وليس استشارة قانونية.' % name)
    s = _re.sub(r'<p class="lede">.*?</p>', '<p class="lede">%s</p>' % lede, s, count=1, flags=_re.S)
    s = _re.sub(r'name="description" content="[^"]*"', 'name="description" content="%s"' % lede, s, count=1)
    s = _re.sub(r'property="og:description" content="[^"]*"', 'property="og:description" content="%s"' % lede, s, count=1)
    s = _re.sub(r'<div class="price"><small>.*?</small></div>',
                '<div class="price"><small>ملف Word واحد قابل للتعديل &middot; العقد %s صفحات</small></div>' % pages,
                s, count=1, flags=_re.S)
    s = _re.sub(r'<p class="assure">.*?</p>',
                '<p class="assure">يُسلَّم ملف Word من صفحة العقد، والنماذج إرشادية وليست استشارة قانونية.</p>',
                s, count=1, flags=_re.S)
    s = _re.sub(r'\(صفحة 1 من \d+\)', '(صفحة 1 من %s)' % pages, s)
    open(page_path, 'w', encoding='utf-8').write(s)
    return arts, secs, pages



TRUST_SVG = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2l2.9 1.6 3.3-.2 1 3.2 2.6 2-1.4 3 .4 3.3-3.1 1.2L16 19.6l-3.2-.8-2.9 1.6-2.2-2.5-3.2-.9.4-3.3L2.6 11l2.6-2 1-3.2 3.3.2z" opacity=".18"/><path d="M10.6 15.4l-2.9-2.9 1.3-1.3 1.6 1.6 4.4-4.4 1.3 1.3z"/></svg>')
TRUST_LINE = ('<p class="trust-line">' + TRUST_SVG +
              'مُعدّ بمعايير صياغة عربية واضحة، ويمكن تعديله قبل الاستخدام.</p>')
PAYNOTE = ('<p class="paynote" style="font-size:16px; font-weight:700; margin-top:12px">'
           'مجانًا وبدون تسجيل حساب</p>')
ASSURE = ('<p class="assure">يُسلَّم ملف Word من صفحة العقد، '
          'والنماذج إرشادية وليست استشارة قانونية.</p>')


def _dspan(s, i):
    """span of the <div> starting at index i, nesting-aware"""
    j = i; depth = 0
    while True:
        no = s.find('<div', j + 1); nc = s.find('</div>', j + 1)
        if nc < 0:
            return (i, len(s))
        if no != -1 and no < nc:
            depth += 1; j = no
        else:
            if depth == 0:
                return (i, nc + 6)
            depth -= 1; j = nc


def ensure_hero(page_path):
    """كل صفحة عقد لازم يبقى فيها هيرو بنفس بنية legal-fees:
    hero > .wrap (h1 + lede + trust-line + paynote + assure) + .preview-col، والتحميل بعده."""
    s = open(page_path, encoding='utf-8').read()
    if 'class="hero"' in s:
        return False
    mh = re.search(r'<h1>.*?</h1>', s, flags=re.S)
    if not mh:
        return False
    mp = re.search(r'<div class="preview-col">', s)
    if not mp or mp.start() < mh.end():
        return False
    h1 = mh.group(0)
    ml = re.search(r'<p class="(?:lede|lead)">.*?</p>', s[:mp.start()], flags=re.S)
    lede = ml.group(0) if ml else ''
    if lede:
        lede = lede.replace('class="lead"', 'class="lede"', 1)
    md = re.search(r'<div class="dlwrap"[^>]*>', s[:mp.start()])
    dl = ''
    if md:
        a, b = _dspan(s, md.start())
        dl = s[a:b]
    pa, pb = _dspan(s, mp.start())
    preview = s[pa:pb]
    hero = ('<div class="hero">\n <div class="wrap">\n ' + h1 +
            ('\n ' + lede if lede else '') + '\n ' + TRUST_LINE + '\n' + PAYNOTE +
            '\n ' + ASSURE + '\n </div>\n ' + preview + '\n </div>')
    head_end = pb
    tail = s[head_end:]
    new = s[:mh.start()] + hero + ('\n' + dl if dl else '') + tail
    if new == s:
        return False
    open(page_path, 'w', encoding='utf-8').write(new)
    return True


def ensure_hero_copy(page_path):
    """سطر الثقة و«مجانًا» وسطر الإرشاد: يتضافوا للهيرو لو ناقصين، إضافة بس من غير أي مساس بنص موجود."""
    s = open(page_path, encoding='utf-8').read()
    if 'class="hero"' not in s:
        return False
    mh = re.search(r'<h1>.*?</h1>', s, flags=re.S)
    if not mh:
        return False
    ml = re.search(r'<p class="(?:lede|lead)">.*?</p>', s[mh.end():], flags=re.S)
    pos = mh.end() + (ml.end() if ml else 0)
    block = ''
    for marker, html in (('class="trust-line"', TRUST_LINE),
                         ('class="paynote"', PAYNOTE),
                         ('class="assure"', ASSURE)):
        if marker not in s:
            block += '\n ' + html
    if not block:
        return False
    open(page_path, 'w', encoding='utf-8').write(s[:pos] + block + s[pos:])
    return True


def ensure_sitemap(slug):
    """كل صفحة عقد لازم تبقى في sitemap.xml، وإلا جوجل مش هيعرفها."""
    import datetime
    p = os.path.join(ROOT, 'sitemap.xml')
    if not os.path.exists(p):
        return False
    s = open(p, encoding='utf-8').read()
    url = 'https://arabiccontracts.com/%s.html' % slug
    if url in s:
        return False
    entry = ('<url><loc>%s</loc><lastmod>%s</lastmod></url>'
             % (url, datetime.date.today().strftime('%Y-%m-%d')))
    if '</urlset>' in s:
        s = s.replace('</urlset>', entry + '</urlset>', 1)
    else:
        s = s + entry
    open(p, 'w', encoding='utf-8').write(s)
    return True


ADS = ('<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js'
       '?client=ca-pub-7169278292124775" crossorigin="anonymous"></script>')

ADSLOT = '<div class="ad-slot" data-slot="page-bottom"></div>'

def ensure_ads(page_path):
    """كل صفحة عقد لازم يطلع فيها كود أدسنس + مكان الإعلان، وإلا الصفحة بتفضل من غير إعلانات."""
    s = open(page_path, encoding='utf-8').read()
    changed = False
    if 'class="ad-slot"' not in s and '</main>' in s:
        s = s.replace('</main>', ADSLOT + '\n</main>', 1)
        changed = True
    if 'ca-pub-' not in s:
        if '</head>' in s:
            s = s.replace('</head>', ADS + '\n</head>', 1)
        else:
            s = ADS + '\n' + s
        changed = True
    if changed:
        open(page_path, 'w', encoding='utf-8').write(s)
    return changed

def main():
    os.makedirs(FILES, exist_ok=True)
    for f in sorted(os.listdir(SRC)):
        if not f.endswith('.json') or f.startswith('_'):
            continue
        slug = f[:-5]
        d = json.load(open(os.path.join(SRC, f), encoding='utf-8'))
        docx_path = os.path.join(FILES, slug + '.docx')
        _fv0 = d.get('file_version')
        _ver = os.path.join(FILES, '%s-%s.docx' % (slug, _fv0)) if _fv0 else None
        if _ver and os.path.exists(_ver):
            # الملف المعتمد بيتنسخ بايت-بايت: إعادة الحفظ بتضغط صورة الغلاف وتغيّر البصمة
            import shutil as _shc
            _shc.copyfile(_ver, docx_path)
            _json_total = None
        elif d.get('total_pages'):
            build_docx(os.path.join(SRC, f), docx_path, total_pages=d['total_pages'])
        elif not (_ver and os.path.exists(_ver)):
            build_docx(os.path.join(SRC, f), docx_path)
            _pg = _measure_pages(docx_path)
            if _pg:
                build_docx(os.path.join(SRC, f), docx_path, total_pages=_pg - 1)
        _fv = d.get('file_version')
        if _fv:
            import shutil as _sh
            _sh.copyfile(docx_path, os.path.join(FILES, '%s-%s.docx' % (slug, _fv)))
        import hashlib
        digest = hashlib.sha256(open(docx_path, 'rb').read()).hexdigest()
        page = os.path.join(ROOT, slug + '.html')
        if os.path.exists(page):
            inject(page, block(d))
            if ensure_hero(page):
                print('hero added', slug)
            if slug in ('nda-mutual', 'legal-fees-contract', 'cleaning-services-contract') and ensure_hero_copy(page):
                print('hero copy added', slug)
            if ensure_ads(page):
                print('ads added', slug)
            strip_hash(page)
            a_, s_, p_ = refresh_copy(page, d, docx_path)
            print('copy', slug, 'articles', a_, 'sections', s_, 'pages', p_)
            if ensure_sitemap(slug):
                print('sitemap added', slug)
            print('page', slug)
        else:
            print('no page for', slug)

if __name__ == '__main__':
    main()
