#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""hreflang: يربط صفحة العقد العربية بنسختها الإنجليزية.
بيشتغل بس على العقود اللي ليها نسخة إنجليزية موجودة فعلًا، ولو الملف مش موجود بيتخطاه.
آمن يتنفذ كذا مرة: بيشيل الوسوم القديمة قبل ما يحطها.
"""
import os, re

BASE = 'https://arabiccontracts.com'
SLUGS = ['legal-fees-contract', 'cleaning-services-contract', 'nda-mutual']
TAGS = re.compile(r'[ \t]*<link rel="alternate" hreflang="(?:ar|en|x-default)"[^>]*>\s*\n?')


def block(slug):
    ar = '%s/%s.html' % (BASE, slug)
    en = '%s/en/%s.html' % (BASE, slug)
    return ('<link rel="alternate" hreflang="ar" href="%s">\n'
            '<link rel="alternate" hreflang="en" href="%s">\n'
            '<link rel="alternate" hreflang="x-default" href="%s">\n' % (ar, en, ar))


def patch(path, slug):
    if not os.path.exists(path):
        return 'missing'
    s = open(path, encoding='utf-8').read()
    if '</head>' not in s:
        return 'no head'
    body = TAGS.sub('', s)
    if body.count('</head>') != 1:
        return 'odd head count'
    out = body.replace('</head>', block(slug) + '</head>', 1)
    if out == s:
        return 'unchanged'
    open(path, 'w', encoding='utf-8').write(out)
    return 'patched'


def main():
    for slug in SLUGS:
        if not os.path.exists('en/%s.html' % slug):
            print('skip %s: no english page' % slug)
            continue
        print('%-30s %s' % (slug, patch(slug + '.html', slug)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
