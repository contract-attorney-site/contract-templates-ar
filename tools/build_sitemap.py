#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بناء sitemap.xml آليًا من الكتالوج والصفحات المنشورة (قاعدة ١٥).

قواعد الدخول:
  ١. الصفحة موجودة ومش 404/offline.
  ٢. مفيش noindex عليها.
  ٣. canonical بتاعها بيشاور على نفسها (أي رابط canonical مش نفسه بيتشال).
  ٤. المنتجات تُقرأ من كروت الكتالوج، والباقي (مقالات/قانونية/en) بالمسح.

    python3 tools/build_sitemap.py            # يكتب sitemap.xml
    python3 tools/build_sitemap.py --dry      # يعرض الأرقام بس
"""
import os
import re
import sys
import glob
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://arabiccontracts.com/'
SKIP_DIRS = {'.git', 'node_modules', 'tools', 'src', 'files', 'og', 'assets', 'incoming', '__pycache__'}
SKIP_FILES = {'404.html', 'offline.html', 'catalog.html', 'latest.html', 'all-templates.html'}


def head(src):
    i = src.find('</head>')
    return src[:i] if i > 0 else src


def canon_url(rel):
    """الرابط المعلن: index.html → عنوان المجلد (وroot → /)."""
    if rel == 'index.html':
        return BASE
    if rel.endswith('/index.html'):
        return BASE + rel[:-len('index.html')]
    return BASE + rel


def eligible(path):
    rel = os.path.relpath(path, ROOT).replace(os.sep, '/')
    if os.path.basename(rel) in SKIP_FILES:
        return None
    src = open(path, encoding='utf-8', errors='ignore').read()
    h = head(src)
    if re.search(r'<meta\s+name="robots"[^>]*noindex', h, re.I):
        return None
    m = re.search(r'<link\s+rel="canonical"\s+href="([^"]+)"', h)
    if not m:
        return None                      # مفيش canonical = مش جاهزة للإعلان
    url = canon_url(rel)
    can = m.group(1).strip()
    # تطبيع: index.html → / ، وشيل السلاش الأخير للمقارنة
    if can.endswith('/index.html'):
        can = can[:-len('index.html')]
    if can.rstrip('/') != url.rstrip('/') and can != url:
        return None                      # canonical مش لنفسها = تتشال
    return url


def catalog_slugs():
    p = os.path.join(ROOT, 'catalog.html')
    if not os.path.exists(p):
        return []
    c = open(p, encoding='utf-8').read()
    slugs = re.findall(r'<article[^>]*>[\s\S]*?href="/?([a-z0-9\-]+)\.html"', c)
    if not slugs:
        slugs = re.findall(r'href="/([a-z0-9\-]+)\.html"', c)
    return list(dict.fromkeys(slugs))


def lastmod(rel):
    try:
        out = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', rel],
                             cwd=ROOT, capture_output=True, text=True).stdout.strip()
        return out or '2026-12-07'
    except Exception:
        return '2026-12-07'


def main():
    dry = '--dry' in sys.argv
    urls, dropped, missing = [], [], []
    seen = set()

    prods = catalog_slugs()
    for s in prods:
        p = os.path.join(ROOT, s + '.html')
        if not os.path.exists(p):
            missing.append(s)
            continue
        u = eligible(p)
        if not u:
            dropped.append(s)
            continue
        if u not in seen:
            seen.add(u)
            urls.append(u)

    # بقية الصفحات: مقالات + en + قانونية + الرئيسية والكتالوج
    for p in glob.glob(os.path.join(ROOT, '*.html')) + \
             glob.glob(os.path.join(ROOT, 'articles', '*.html')) + \
             glob.glob(os.path.join(ROOT, 'en', '*.html')) + \
             glob.glob(os.path.join(ROOT, '*/index.html')) + \
             glob.glob(os.path.join(ROOT, 'en', '*', 'index.html')) + \
             glob.glob(os.path.join(ROOT, 'articles', '*', 'index.html')):
        u = eligible(p)
        if not u:
            continue
        if u not in seen:
            seen.add(u)
            urls.append(u)

    urls.sort()
    body = ['<?xml version="1.0" encoding="UTF-8"?>',
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        rel = u.replace(BASE, '')
        if not rel or rel.endswith('/'):
            rel = (rel or '') + 'index.html'
        body.append('<url><loc>%s</loc><lastmod>%s</lastmod></url>' % (u, lastmod(rel)))
    body.append('</urlset>')
    xml = "\n".join(body) + "\n"

    print('منتجات الكتالوج: %d | معلنة: %d | مشطوبة (canonical/noindex): %d | ملفات ناقصة: %d'
          % (len(prods), len(prods) - len(dropped) - len(missing), len(dropped), len(missing)))
    print('إجمالي روابط الخريطة: %d' % len(urls))
    if dropped:
        print('مشطوبة:', ', '.join(dropped[:20]))
    if not dry:
        open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8').write(xml)
        print('اتكتب sitemap.xml')


if __name__ == '__main__':
    main()
