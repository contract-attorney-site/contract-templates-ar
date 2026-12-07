#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""إخفاء الصفحات الناقصة: شيل كروتها من الكتالوج والرئيسية، وشيلها من الـsitemap، وحط noindex عليها."""
import os, re

# الصفحات المعروضة تُشتق من حالة الموقع نفسه، لا من قائمة مكتوبة بالإيد:
# كل صفحة مربوطة بكارت في الكتالوج وملفها موجود وفيه نص عقد كامل تبقى ظاهرة.


def published_pages(root, cards):
    keep = []
    for card in cards:
        m = re.search(r'<a class="thumb" href="([^"#?]+)"', card)
        if not m:
            continue
        href = m.group(1)
        p = os.path.join(root, href)
        if not os.path.exists(p):
            continue
        s = open(p, encoding='utf-8').read()
        if 'id="contract-fulltext"' in s and len(s) > 8000:
            keep.append(href)
    return tuple(keep)
log = []

def main():
    root = os.getcwd()
    hidden = []
    for name in ('catalog.html', 'index.html'):
        p = os.path.join(root, name)
        if not os.path.exists(p):
            continue
        c = open(p, encoding='utf-8').read()
        cards = re.findall(r'<article class="card[^"]*"[^>]*>.*?</article>', c, flags=re.S)
        KEEP = published_pages(root, cards)
        keep = [x for x in cards if any(k in x for k in KEEP)]
        drop = [x for x in cards if not any(k in x for k in KEEP)]
        if len(keep) < 1:
            log.append('%s: kept=%d skip' % (name, len(keep)))
            continue
        for card in drop:
            m = re.search(r'<a class="thumb" href="([^"]+)"', card)
            if m and m.group(1) not in hidden:
                hidden.append(m.group(1))
            c = c.replace(card, '')
        c = re.sub(r'\n{3,}', '\n\n', c)
        open(p, 'w', encoding='utf-8').write(c)
        log.append('%s: kept=1 removed=%d' % (name, len(drop)))

    sm_path = os.path.join(root, 'sitemap.xml')
    if os.path.exists(sm_path):
        sm = open(sm_path, encoding='utf-8').read()
        before = sm.count('<loc>')
        for h in hidden:
            sm = re.sub(r'\s*<url>\s*<loc>[^<]*%s</loc>.*?</url>' % re.escape(h), '', sm, flags=re.S)
        open(sm_path, 'w', encoding='utf-8').write(sm)
        log.append('sitemap %d -> %d' % (before, sm.count('<loc>')))

    tagged = 0
    for h in hidden:
        p = os.path.join(root, h)
        if not os.path.exists(p):
            continue
        s = open(p, encoding='utf-8').read()
        if 'name="robots"' in s:
            s = re.sub(r'<meta name="robots"[^>]*>', '<meta name="robots" content="noindex,nofollow">', s, count=1)
        elif '</head>' in s:
            s = s.replace('</head>', '<meta name="robots" content="noindex,nofollow">\n</head>', 1)
        else:
            continue
        open(p, 'w', encoding='utf-8').write(s)
        tagged += 1
    log.append('noindex pages=%d' % tagged)
    print('\n'.join(log))
    print('HIDE OK')

if __name__ == '__main__':
    main()
