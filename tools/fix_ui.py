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
    s, n = OFF.subn(DL_PAGE, s); log.append('cta: %d' % n)
    s, k = re.subn(r'<p class="lede">.*?</p>', '<p class="lede">%s</p>' % DESC, s, count=1, flags=re.S)
    log.append('lede: %d' % k)
    s, k = re.subn(r'name="description" content="[^"]*"', 'name="description" content="%s"' % DESC, s, count=1)
    log.append('meta: %d' % k)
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

def main():
    root = os.getcwd()
    page = os.path.join(root, SLUG + '.html')
    fix_page(page)
    fix_catalog(os.path.join(root, 'catalog.html'))
    ensure_home(root)
    print('\n'.join(log))
    pg = open(page, encoding='utf-8').read()
    counts = {b: pg.count(b) for b in ('PDF', '20 عامًا', 'محامي عقود', 'السعودية', 'التحميل متوقف', 'بعد استلام العقد')}
    print('page counts:', counts)
    assert counts['التحميل متوقف'] == 0
    assert pg.count('id="contract-fulltext"') == 1, 'contract block not exactly one'
    assert pg.count('<h3>المادة') == 15, 'article count in page != 15'
    assert pg.count('يخضع هذا العقد') == 1, 'governing-law clause duplicated'
    for f in ('catalog.html', 'index.html'):
        p = os.path.join(root, f)
        if not os.path.exists(p):
            continue
        c = open(p, encoding='utf-8').read()
        i = c.find(GRID) + len(GRID)
        assert c[i:i + 600].find('href="%s.html"' % SLUG) >= 0, f + ': social card not first'
        print(f, 'counts:', {b: c.count(b) for b in ('PDF', 'محامي عقود', 'بعد استلام العقد')})
    print('UI CHECKS OK')

if __name__ == '__main__':
    main()
