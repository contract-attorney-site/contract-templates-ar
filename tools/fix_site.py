#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""إصلاحات موقعية: جملة مقطوعة، ذكر الدفع، صفحات غير متاحة في الـsitemap، صفحات مكررة."""
import os, re, sys

ROOT = os.getcwd()
UNAVAILABLE = 'غير متاح مؤقتًا'
TRUNC = 'تُسلَّم ملفات Word و PDF بعد استلام العقد، و.'
TRUNC_NEW = 'تُسلَّم ملفات Word و PDF عند إتاحة النموذج على صفحته.'
DUPS = {
    'residential-lease-contract.html': 'residential-lease.html',
    'full-time-employment-contract.html': 'full-time.html',
    'marketing-ads-contract.html': 'marketing-services.html',
    'mutual-nda-agreement.html': 'nda-mutual.html',
    'partner.html': 'partnership-contract.html',
}
APPROVED = ('social-media-management.html', 'free-work.html', 'full-time.html', 'nda-mutual.html',
            'marketing-services.html', 'residential-lease.html', 'commercial-lease.html')
log = []


def pages():
    for f in sorted(os.listdir(ROOT)):
        if f.endswith('.html') and os.path.isfile(os.path.join(ROOT, f)):
            yield f


def fix_sentence(s):
    n = s.count(TRUNC)
    if n:
        s = s.replace(TRUNC, TRUNC_NEW)
    # بقايا الجملة المقطوعة بصيغ قريبة
    s = re.sub(r'تُسلَّم ملفات Word و PDF بعد استلام العقد، و\.', TRUNC_NEW, s)
    return s, n


def fix_payment(s):
    n = 0
    # خطوة الدفع في «طريقك إلى عقدك»
    if '<b></b><span>بالبطاقة أو PayPal</span>' in s:
        s = s.replace('<b></b><span>بالبطاقة أو PayPal</span>',
                      '<b>افتح صفحة النموذج</b><span>النموذج كامل على صفحته</span>')
        n += 1
    for pat in ['بالبطاقة أو PayPal', 'بالبطاقة أو باي بال', 'بالكارد أو باي بال',
                'بالبطاقة أو Paypal', 'باي بال', 'PayPal', 'Paypal', 'paypal']:
        if pat in s:
            n += s.count(pat)
            s = s.replace(pat, '')
    return s, n


def add_noindex(s):
    if 'name="robots"' in s:
        return re.sub(r'<meta name="robots"[^>]*>',
                      '<meta name="robots" content="noindex,nofollow">', s, count=1)
    if '</head>' in s:
        return s.replace('</head>', '<meta name="robots" content="noindex,nofollow">\n</head>', 1)
    return s


def add_canonical(s, target):
    url = 'https://arabiccontracts.com/' + target
    if 'rel="canonical"' in s:
        s = re.sub(r'<link rel="canonical"[^>]*>', '<link rel="canonical" href="%s">' % url, s, count=1)
    else:
        s = s.replace('</head>', '<link rel="canonical" href="%s">\n</head>' % url, 1)
    return s


def main():
    sent_pages = pay_pages = unavail = 0
    pay_total = 0
    hidden = []
    for f in pages():
        if f in APPROVED:
            continue
        p = os.path.join(ROOT, f)
        s = open(p, encoding='utf-8').read()
        orig = s
        s, n1 = fix_sentence(s)
        s, n2 = fix_payment(s)
        if n1:
            sent_pages += 1
        if n2:
            pay_pages += 1
            pay_total += n2
        if UNAVAILABLE in s:
            unavail += 1
            hidden.append(f)
            s = add_noindex(s)
        if f in DUPS:
            s = add_canonical(s, DUPS[f])
            s = add_noindex(s)
            if f not in hidden:
                hidden.append(f)
        if s != orig:
            open(p, 'w', encoding='utf-8').write(s)

    log.append('sentence pages=%d' % sent_pages)
    log.append('payment pages=%d mentions=%d' % (pay_pages, pay_total))
    log.append('unavailable pages=%d' % unavail)

    sm_path = os.path.join(ROOT, 'sitemap.xml')
    if os.path.exists(sm_path):
        sm = open(sm_path, encoding='utf-8').read()
        before = sm.count('<loc>')
        for h in hidden:
            sm = re.sub(r'\s*<url>\s*<loc>[^<]*/%s</loc>.*?</url>' % re.escape(h), '', sm, flags=re.S)
        open(sm_path, 'w', encoding='utf-8').write(sm)
        log.append('sitemap %d -> %d' % (before, sm.count('<loc>')))
    log.append('duplicates=%d' % len(DUPS))
    print('\n'.join(log))
    print('SITE FIX OK')


if __name__ == '__main__':
    main()
