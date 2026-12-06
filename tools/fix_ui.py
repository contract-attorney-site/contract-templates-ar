#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""عقد إدارة الحسابات: زرار تحميل شغال، الوصف المعتمد، بلا أرقام/بلد، وترتيب الكتالوج."""
import os, re

SLUG = 'social-media-management'
FILE = 'files/%s.docx' % SLUG
URL = 'https://arabiccontracts.com/%s.html' % SLUG
DESC = 'عقد إدارة حسابات التواصل الاجتماعي — قابل للتعديل، ومتاح بصيغة Word، للاسترشاد وليس استشارة قانونية.'
DL_PAGE = '<a class="cta" href="%s" download="%s.docx">تحميل العقد (Word)</a>' % (FILE, SLUG)
DL_CARD = '<a class="cta" href="%s" download="%s.docx">تحميل Word</a>' % (FILE, SLUG)
OFF = re.compile(r'<span class="cta off"[^>]*>(?:\s|التحميل متوقف مؤقتًا)*</span>')
GRID = '<div class="grid" id="grid">'
TOP = ['social-media-management.html', 'full-time-employment-contract.html']
log = []

def card_block(s, href):
    idx = s.find('href="%s"' % href)
    if idx < 0:
        return None
    st = s.rfind('<article', 0, idx)
    en = s.find('</article>', idx)
    if st < 0 or en < 0:
        return None
    return st, en + len('</article>')

def fix_page(path):
    s = open(path, encoding='utf-8').read()
    s = strip_download_and_preview(s)
    s = clean_chrome(s)
    s = arabic_download_names(s)
    s = protect(s)
    s, n = OFF.subn(DL_PAGE, s); log.append('cta: %d' % n)
    # الوصف (lede + meta) يتكتب من بيانات الملف في build_pages.py — مش هنا
    # قسم «الأنظمة التي تحكم العقد» كان نسخة مكررة من بند «التسوية والقانون الحاكم»:
    # يتشال من الصفحة فقط، وبند العقد يفضل كامل في نص الصفحة وفي ملف Word.
    s, k = re.subn(r'<section class="seo-more law">.*?</section>\s*', '', s, count=1, flags=re.S)
    log.append('duplicate law-section removed from page: %d' % k)
    s, k = re.subn(r'<div class="card"><h3>1\. الطلب</h3><p>.*?</p></div>',
                   '<div class="card"><h3>1. الاختيار</h3><p>اختر النموذج المناسب من الكتالوج.</p></div>', s, count=1, flags=re.S)
    s, k2 = re.subn(r'<div class="card"><h3>2\. التحميل</h3><p>.*?</p></div>',
                    '<div class="card"><h3>2. التحميل</h3><p>اضغط زرار التحميل ونزّل ملف Word فورًا.</p></div>', s, count=1, flags=re.S)
    log.append('steps: %d/%d' % (k, k2))
    s = s.replace('التحميل متوقف مؤقتًا، بدون تسجيل حساب', 'تحميل مباشر بدون تسجيل حساب')
    s = re.sub(r'>\s*، بدون تسجيل حساب<', '>تحميل مباشر بدون تسجيل حساب<', s)
    # PDF: لا يوجد ملف PDF على الموقع — الاكتفاء بـWord
    s = s.replace('Word و PDF', 'Word').replace('و PDF', '').replace('PDF و', '')
    s = s.replace('ملفّان Word', 'ملف Word').replace('بصيغتي Word', 'بصيغة Word')
    s = re.sub(r'\s*PDF\s*', ' ', s)
    # ادعاء الخبرة/الرقم
    s = re.sub(r'<p class="trust-line">.*?</p>',
               '<p class="trust-line">صياغة عربية واضحة، جاهزة للتعديل على بياناتك.</p>', s, count=1, flags=re.S)
    s = s.replace('محامي عقود', 'عقود عربية')
    if 'id="smm-fix"' not in s:
        st = ('<style id="smm-fix">.hero h1{overflow-wrap:anywhere;word-break:break-word;max-width:100%}'
              '@media(max-width:700px){.cta-row a.cta{display:inline-flex !important}.cta-row .save{max-width:42px}'
              '.wa{bottom:96px !important}}'
              '</style>\n</head>')
        s = s.replace('</head>', st, 1)
    s = re.sub(r'\s*·\s*العقد\s*\d+\s*صفحات?', '', s)
    s = re.sub(r',\s*"offers":\s*\{[^{}]*\}', '', s)
    s = re.sub(r'<meta property="product:currency"[^>]*>', '', s)
    s = s.replace('https://payhip.com/b/kO46l', URL)
    open(path, 'w', encoding='utf-8').write(s)

def fix_catalog(path):
    s = open(path, encoding='utf-8').read()
    if GRID not in s:
        log.append('%s: no grid' % path); return
    b = card_block(s, SLUG + '.html')
    if not b:
        log.append('%s: card missing' % path); return
    card = s[b[0]:b[1]]
    card = OFF.sub(DL_CARD, card)
    card = re.sub(r'data-s="[^"]*"', 'data-s="%s"' % DESC, card, count=1)
    s = s[:b[0]] + card + s[b[1]:]
    blocks = []
    for href in TOP:
        bb = card_block(s, href)
        if not bb:
            log.append('%s: missing %s' % (path, href)); continue
        blocks.append(s[bb[0]:bb[1]])
        s = s[:bb[0]] + s[bb[1]:]
    if not blocks:
        return
    p = s.find(GRID) + len(GRID)
    if s[p:p + len(blocks[0])].strip() == blocks[0].strip():
        log.append('%s: order ok' % path)
    else:
        s = s[:p] + ''.join(blocks) + s[p:]
        log.append('%s: moved %d' % (path, len(blocks)))
    s = s.replace('Word و PDF', 'Word').replace('و PDF', '').replace('PDF و', '')
    s = re.sub(r'\s*PDF\s*', ' ', s)
    s = re.sub(r'تُسلَّم ملفات Word\s*بعد استلام العقد', 'تحميل مباشر بصيغة Word، بدون تسجيل حساب', s)
    s = s.replace('محامي عقود', 'عقود عربية')
    if 'id="smm-fix"' not in s:
        s = s.replace('</head>', '<style id="smm-fix">@media(max-width:700px){.wa{bottom:96px !important}}</style>\n</head>', 1)
    open(path, 'w', encoding='utf-8').write(s)

def ensure_home(root):
    cat = open(os.path.join(root, 'catalog.html'), encoding='utf-8').read()
    cat2 = re.sub(r'<link rel="canonical" href="[^"]*">',
                  '<link rel="canonical" href="https://arabiccontracts.com/catalog.html">', cat, count=1)
    open(os.path.join(root, 'catalog.html'), 'w', encoding='utf-8').write(cat2)
    home = re.sub(r'<link rel="canonical" href="[^"]*">',
                  '<link rel="canonical" href="https://arabiccontracts.com/">', cat, count=1)
    open(os.path.join(root, 'index.html'), 'w', encoding='utf-8').write(home)
    log.append('home rebuilt from catalog: %d bytes' % len(home))


LB_CSS = """
<style id="lb-fix">
.lightbox{display:none;position:fixed;inset:0;z-index:99999;background:#060e1c;overflow-y:auto;overscroll-behavior:contain;-webkit-overflow-scrolling:touch;padding:56px 16px 32px;text-align:center}
.lightbox.on{display:block}
.lightbox img{display:block;width:min(92vw,820px);height:auto;margin:0 auto;border-radius:10px;background:#fff;box-shadow:0 24px 70px rgba(0,0,0,.65)}
.lbclose{position:fixed;top:12px;left:12px;width:46px;height:46px;border:0;border-radius:50%;background:#fff;color:#12203A;font-size:26px;line-height:44px;cursor:pointer;z-index:100000;box-shadow:0 8px 22px rgba(0,0,0,.4);padding:0}
body.lbopen{overflow:hidden}
@media(max-width:700px){.lightbox{padding:52px 4vw 28px}.lightbox img{width:92vw;border-radius:8px}.lbclose{top:8px;left:8px;width:42px;height:42px;line-height:40px;font-size:24px}}
</style>
"""

LB_HTML = '<div class="lightbox" id="lb" role="dialog" aria-modal="true" aria-label="\u0645\u0639\u0627\u064a\u0646\u0629 \u0645\u0643\u0628\u0631\u0629" onclick="if(event.target===this)closeLb()"><button class="lbclose" type="button" aria-label="\u0625\u063a\u0644\u0627\u0642" onclick="closeLb()">\u00d7</button><img id="lbimg" alt="\u0645\u0639\u0627\u064a\u0646\u0629 \u0645\u0643\u0628\u0631\u0629"></div>'

LB_JS = """<script id="lb-fix-js">
function zoom(el){var lb=document.getElementById('lb');var im=document.getElementById('lbimg');if(!lb||!im)return;im.src=el.src;lb.classList.add('on');document.body.classList.add('lbopen');lb.scrollTop=0;return false;}
function closeLb(){var lb=document.getElementById('lb');if(lb)lb.classList.remove('on');document.body.classList.remove('lbopen');}
document.addEventListener('keydown',function(e){if(e.key==='Escape'||e.keyCode===27)closeLb();});
</script>"""


def fix_lightbox(s):
    import re as _re
    s = _re.sub(r'<style id="lb-fix">.*?</style>', '', s, flags=_re.S)
    s = _re.sub(r'<script id="lb-fix-js">.*?</script>', '', s, flags=_re.S)
    s = s.replace('</head>', LB_CSS + '\n</head>', 1)
    s = _re.sub(r'<div class="lightbox" id="lb"[^>]*>.*?</div>', LB_HTML, s, flags=_re.S)
    s = _re.sub(r'function zoom\(el\)\{[^}]*\}', '', s)
    s = s.replace('</body>', LB_JS + '\n</body>', 1)
    return s



REORDER = True


def reorder_sections(s):
    """Contract text first, then FAQ, then related contracts, then footer."""
    import re as _re
    m_faq = _re.search(r'<section>\s*<h2>\u0623\u0633\u0626\u0644\u0629 \u0645\u062a\u0643\u0631\u0631\u0629</h2>.*?</section>', s, _re.S)
    m_rel = _re.search(r'<section class="seo-more related-contracts">.*?</section>', s, _re.S)
    if not (m_faq and m_rel):
        return s
    faq = m_faq.group(0)
    rel = m_rel.group(0)
    s = s.replace(faq, '', 1).replace(rel, '', 1)
    i = s.find('<footer>')
    if i < 0:
        return s
    s = s[:i] + faq + '\n' + rel + '\n' + s[i:]
    return s



AR_NAME = {'social-media-management': '\u0639\u0642\u062f \u0625\u062f\u0627\u0631\u0629 \u062d\u0633\u0627\u0628\u0627\u062a \u0627\u0644\u062a\u0648\u0627\u0635\u0644 \u0627\u0644\u0627\u062c\u062a\u0645\u0627\u0639\u064a'}


def arabic_download_name(s):
    """Rule 25: the downloaded Word file carries the contract's Arabic name."""
    import re as _re
    name = AR_NAME.get(SLUG)
    if not name:
        return s
    want = 'download="%s.docx"' % name
    s = _re.sub(r'download="[^"]*\.docx"', want, s)
    # download link intentionally removed: nothing to rename
    return s


def main():
    root = os.getcwd()
    page = os.path.join(root, SLUG + '.html')
    fix_page(page)
    t = open(page, encoding='utf-8').read()
    t2 = fix_lightbox(t)
    t3 = reorder_sections(t2)
    assert t3.find('\u0623\u0633\u0626\u0644\u0629 \u0645\u062a\u0643\u0631\u0631\u0629') > t3.find('id="contract-fulltext"'), 'faq not after contract text'
    t2 = arabic_download_name(t3)
    assert t2 != t or 'lb-fix' in t, 'lightbox fix not applied'
    open(page, 'w', encoding='utf-8').write(t2)
    fix_catalog(os.path.join(root, 'catalog.html'))
    ensure_home(root)
    print('\n'.join(log))
    pg = open(page, encoding='utf-8').read()
    counts = {b: pg.count(b) for b in ('PDF', '20 عامًا', 'محامي عقود', 'السعودية', 'التحميل متوقف', 'بعد استلام العقد')}
    print('page counts:', counts)
    assert counts['التحميل متوقف'] == 0
    assert pg.count('id="contract-fulltext"') == 1, 'contract block not exactly one'
    for f in ('catalog.html', 'index.html'):
        p = os.path.join(root, f)
        if not os.path.exists(p):
            continue
        c = open(p, encoding='utf-8').read()
        i = c.find(GRID) + len(GRID)
        assert c[i:i + 600].find('href="%s.html"' % SLUG) >= 0, f + ': social card not first'
        print(f, 'counts:', {b: c.count(b) for b in ('PDF', 'محامي عقود', 'بعد استلام العقد')})
    print('UI CHECKS OK')



PROTECT_CSS = """
<style id="read-protect">
*{ -webkit-user-select:none; -moz-user-select:none; -ms-user-select:none; user-select:none;
   -webkit-touch-callout:none; -webkit-user-drag:none; }
img{-webkit-user-drag:none;pointer-events:none}
input,textarea{ -webkit-user-select:text; user-select:text; }
#wm{position:fixed;inset:0;pointer-events:none;z-index:3;opacity:.05;
 background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='320' height='200'><text x='0' y='100' font-size='20' fill='%2312203A' font-family='Arial' transform='rotate(-24 160 100)'>arabiccontracts.com</text></svg>");
 background-repeat:repeat;}
body.blurred main, body.blurred article { filter: blur(7px); transition: filter .12s; }
@media print { body{display:none!important} html:after{content:"النص محمي — يمكنك القراءة على الموقع فقط";display:block;font:20px Arial;padding:40px;text-align:center} }
</style>
"""

PROTECT_JS = """
<script id="read-guard">
(function(){
 document.addEventListener('copy',function(e){e.preventDefault();});
 document.addEventListener('cut',function(e){e.preventDefault();});
 document.addEventListener('contextmenu',function(e){e.preventDefault();});
 document.addEventListener('dragstart',function(e){e.preventDefault();});
 document.addEventListener('keydown',function(e){
   var k=(e.key||'').toLowerCase();
   if((e.ctrlKey||e.metaKey)&&(k==='p'||k==='s'||k==='u'||k==='c'||k==='a')){e.preventDefault();}
 });
 document.addEventListener('visibilitychange',function(){document.body.classList.toggle('blurred',document.hidden);});
 window.addEventListener('blur',function(){document.body.classList.add('blurred');});
 window.addEventListener('focus',function(){document.body.classList.remove('blurred');});
 if(!document.getElementById('wm')){var d=document.createElement('div');d.id='wm';document.body.appendChild(d);}
})();
</script>
"""

def strip_download_and_preview(s):
    s = re.sub(r'<a class="cta[^"]*"[^>]*>.*?</a>', '', s, flags=re.S)
    s = re.sub(r'<a[^>]*href="#preview"[^>]*>.*?</a>', '', s, flags=re.S)
    s = re.sub(r'<div class="preview-col">.*?</div>\s*</div>\s*</div>', '', s, count=1, flags=re.S)
    s = re.sub(r'<div class="preview"[^>]*>.*?</div>\s*</div>', '', s, count=1, flags=re.S)
    s = re.sub(r'<div class="price">.*?</div>', '', s, flags=re.S)
    s = re.sub(r'<p class="assure">.*?</p>', '', s, flags=re.S)
    s = re.sub(r'<p class="file-hash">.*?</p>', '', s, flags=re.S)
    s = re.sub(r'<p class="trust-line">.*?</p>', '', s, flags=re.S)
    s = s.replace('ملف Word', 'نص العقد').replace('Word', '').replace('PDF', '')
    return s

FAQ_FIX = [
 ('نعم، الملف قابل للتعديل، والتعديل مسؤوليتك بعد التحميل.',
  'نعم، يمكنك الاسترشاد بالنص وتعديله بما يناسب حالتك، والتعديل مسؤوليتك.'),
 ('هل أستطيع تعديل البنود؟', 'هل أستطيع تعديل البنود عند الاستخدام؟'),
 ('للحصول على النموذج استخدم زرار التحميل.', 'النص كامل على هذه الصفحة، ويمكنك التواصل معنا عبر واتساب لأي استفسار.'),
 ('والتعديل مسؤوليتك بعد التحميل.', 'والتعديل مسؤوليتك.'),
]

def clean_chrome(s):
    for a, b in FAQ_FIX:
        s = s.replace(a, b)
    s = re.sub(r'<script>\(function\(\)\{var b=document\.getElementById\("cont.*?</script>', '', s, flags=re.S)
    s = re.sub(r'<div[^>]*role="dialog".*?</div>\s*</div>', '', s, count=1, flags=re.S)
    s = re.sub(r'<p class="copy-note">[^<]*</p>', '', s)
    s = re.sub(r'<[^>]*class="copy-note"[^>]*>.*?</[a-z]+>', '', s, flags=re.S)
    s = re.sub(r'<p[^>]*>\s*تحميل مباشر بدون تسجيل حساب\s*</p>', '', s)
    s = re.sub(r'<[^>]*class="lightbox"[^>]*>.*?</div>', '', s, count=1, flags=re.S)
    s = re.sub(r'<style id="lb-fix">.*?</style>', '', s, flags=re.S)
    s = re.sub(r'\s*onclick="zoom\([^)]*\);?return false;"', '', s)
    s = re.sub(r'\s*onclick="zoom\(this\)"', '', s)
    s = re.sub(r'<a class="allpages".*?</a>', '', s, flags=re.S)
    return s


def arabic_download_names(s):
    """أمر 42: اسم ملف التحميل = عنوان العقد العربي بالظبط."""
    def card(m):
        block = m.group(0)
        h = re.search(r'<h3>(.*?)</h3>', block, re.S)
        if not h:
            return block
        title = re.sub(r'<[^>]+>', '', h.group(1)).strip()
        block = re.sub(r'download="[^"]*"', 'download="%s.docx"' % title, block)
        return block
    return re.sub(r'<article class="card".*?</article>', card, s, flags=re.S)

COPY = '<p class="rights">جميع الحقوق محفوظة — arabiccontracts.com — يُمنع النسخ أو إعادة النشر.</p>'

def add_rights(s):
    if 'class="rights"' in s:
        return s
    return s.replace('</main>', COPY + '\n</main>', 1) if '</main>' in s else s + COPY

def protect(s):
    s = add_rights(s)
    s = re.sub(r'<style id="read-protect">.*?</style>', '', s, flags=re.S)
    s = re.sub(r'<script id="read-guard">.*?</script>', '', s, flags=re.S)
    s = s.replace('</head>', PROTECT_CSS + '</head>', 1)
    s = s.replace('</body>', PROTECT_JS + '</body>', 1)
    return s


if __name__ == '__main__':
    main()