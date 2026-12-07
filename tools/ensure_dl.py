#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يضمن زر تحميل Word ظاهر على كل صفحة عقد، خارج بلوك #contract-fulltext.

السبب: build_pages يعيد بناء #contract-fulltext من src/*.json في كل مرة، فأي زر
داخلها يضيع عند أول بناء تالٍ. الزر هنا يُدرج قبل <h2 class="fulltext-h"> (خارج
البلوك)، ويُصلح لو كانت الحاوية موجودة وفاضية أو الزر ناقص.
"""
import os, re, sys

BTN = ('<div class="dlwrap" style="margin:22px 0;text-align:center">'
       '<a class="cta2" href="/files/%s" download="%s">تحميل ملف Word</a></div>')

# أي زر تحميل قديم بشريط style فيه ألوان: يتشال منه الستايل (الألوان من .cta2 في المشترك)
CTA_STYLE = re.compile(r'(<a class="cta2")\s+style="[^"]*"')

PAGES = {
    'social-media-management.html': ('social-media-management', 'عقد إدارة حسابات التواصل الاجتماعي'),
    'full-time.html': ('full-time', 'عقد عمل بدوام كامل'),
    'free-work.html': ('free-work', 'عقد عمل حر'),
    'nda-mutual.html': ('nda-mutual', 'اتفاقية عدم إفصاح متبادلة'),
    'marketing-services.html': ('marketing-services', 'عقد خدمات تسويقية'),
    'residential-lease.html': ('residential-lease', 'عقد إيجار سكني'),
    'commercial-lease.html': ('commercial-lease', 'عقد إيجار تجاري'),
    'partnership-contract.html': ('partnership-contract', 'عقد شراكة'),
    'agency-contract.html': ('agency-contract', 'عقد وكالة خاصة'),
    'property-sale-contract.html': ('property-sale-contract', 'عقد بيع عقار'),
    'legal-fees-contract.html': ('legal-fees-contract', 'عقد أتعاب محاماة'),
}

DLWRAP_RE = re.compile(r'<div class="dlwrap"[^>]*>.*?</div>', re.S)


def strip_cta_style(s):
    return CTA_STYLE.sub(r'\1', s)


def fulltext_span(s):
    i = s.find('<div id="contract-fulltext"')
    if i < 0:
        return None
    j, depth = i, 0
    while True:
        no = s.find('<div', j + 1)
        nc = s.find('</div>', j + 1)
        if nc < 0:
            return (i, len(s))
        if no != -1 and no < nc:
            depth += 1
            j = no
        else:
            if depth == 0:
                return (i, nc + 6)
            depth -= 1
            j = nc


log = []
for page, (slug, title) in PAGES.items():
    if not os.path.exists(page):
        log.append('%s: MISSING PAGE' % page)
        continue
    s = open(page, encoding='utf-8').read()
    link_re = r'href="/files/%s[^"]*\.docx"' % re.escape(slug)
    existing = sorted([f for f in os.listdir('files') if f.startswith(slug) and f.endswith('.docx')],
                      key=lambda f: (('-v' not in f), f)) if os.path.isdir('files') else []
    target = existing[-1] if existing else slug + '.docx'
    link = '/files/' + target
    btn = BTN % (target, title + '.docx')

    # 1) زر أو حاوية داخل بلوك النص الكامل؟ تُشال، لأن البناء التالي يمسح البلوك كله.
    span = fulltext_span(s)
    moved = False
    if span:
        inside = s[span[0]:span[1]]
        if re.search(link_re, inside) or 'class="dlwrap"' in inside:
            s = s[:span[0]] + DLWRAP_RE.sub('', inside) + s[span[1]:]
            moved = True
            span = fulltext_span(s)

    # 2) زر سليم برّه البلوك؟
    outside = (s[:span[0]] + s[span[1]:]) if span else s
    good = re.search(r'<a class="cta2"[^>]*' + link_re, outside)
    if good:
        s2 = strip_cta_style(s)
        if s2 != s:
            open(page, 'w', encoding='utf-8').write(s2)
            log.append('%s: button OK + inline colour stripped' % page)
            continue
        if moved:
            open(page, 'w', encoding='utf-8').write(s)
            log.append('%s: moved out of fulltext' % page)
        else:
            log.append('%s: button OK' % page)
        continue

    # 3) أي بقايا حاوية فارغة أو زر قديم برّه البلوك تُشال قبل الإدراج
    if span:
        head, tail = s[:span[0]], s[span[1]:]
        head = DLWRAP_RE.sub('', head)
        tail = DLWRAP_RE.sub('', tail)
        s = head + s[span[0]:span[1]] + tail

    anchor = s.find('<h2 class="fulltext-h">')
    if anchor < 0:
        anchor = s.find('</main>')
    if anchor < 0:
        log.append('%s: NO ANCHOR' % page)
        continue
    s = s[:anchor] + btn + '\n' + s[anchor:]
    open(page, 'w', encoding='utf-8').write(s)
    log.append('%s: button %s' % (page, 'restored' if moved else 'added'))

print('\n'.join(log))
bad = [l for l in log if 'MISSING' in l or 'NO ANCHOR' in l]
print('DL FAIL' if bad else 'DL OK')
sys.exit(1 if bad else 0)
