#!/usr/bin/env python3
"""يولّد sitemap-images.xml — خريطة صور لصفحات الهبوط الأساسية.

    python3 tools/image-sitemap.py

بيقرأ الصور الحقيقية من الصفحات نفسها (`<img src>` لملف موجود في الريبو، وله alt غير فاضي)،
ومش بيعتمد على قائمة أسماء ملفات — عشان ما نعلنش لصور مش ظاهرة للزائر.

الصفحات: الرئيسية + صفحات الكتالوج + أول ٥٠ نموذجًا في catalog-priority/catalog-index.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://arabiccontracts.com'
OUT = os.path.join(ROOT, 'sitemap-images.xml')


def page_url(rel):
    if rel == 'index.html':
        return BASE + '/'
    if rel.endswith('/index.html'):
        return BASE + '/' + rel[:-len('index.html')]
    return BASE + '/' + rel


def target_pages():
    pages = ['index.html', 'all-templates.html', 'namadhij/index.html']
    cat = json.load(open(os.path.join(ROOT, 'catalog-index.json'), encoding='utf-8'))
    for e in cat[:50]:
        pages.append(e[0] + '.html')
    return [p for p in pages if os.path.isfile(os.path.join(ROOT, p))]


def images_for(rel):
    s = open(os.path.join(ROOT, rel), encoding='utf-8', errors='surrogateescape').read()
    title = re.search(r'<title[^>]*>(.*?)</title>', s, re.S)
    title = re.sub(r'\s+', ' ', title.group(1)).strip() if title else ''
    out = []
    for tag in re.findall(r'<img\b[^>]*>', s, re.I):
        src = re.search(r'src=["\']([^"\']+)["\']', tag, re.I)
        alt = re.search(r'alt=["\']([^"\']*)["\']', tag, re.I)
        if not src or not alt:
            continue
        src = src.group(1).strip()
        alt = alt.group(1).strip()
        if not src or not alt or src.startswith(('http://', 'https://', 'data:')):
            continue
        local = src.split('?')[0].lstrip('/')
        if not os.path.isfile(os.path.join(ROOT, local)):
            continue
        out.append((BASE + '/' + local, alt))
    return title, out


def esc(t):
    return (t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;'))


def main():
    rows = []
    total = 0
    for rel in target_pages():
        title, imgs = images_for(rel)
        if not imgs:
            continue
        total += len(imgs)
        rows.append((page_url(rel), title, imgs))

    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
             '        xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">']
    for url, title, imgs in rows:
        lines.append('  <url>')
        lines.append(f'    <loc>{esc(url)}</loc>')
        for loc, alt in imgs:
            lines.append('    <image:image>')
            lines.append(f'      <image:loc>{esc(loc)}</image:loc>')
            if title:
                lines.append(f'      <image:title>{esc(title)}</image:title>')
            lines.append(f'      <image:caption>{esc(alt)}</image:caption>')
            lines.append('    </image:image>')
        lines.append('  </url>')
    lines.append('</urlset>')
    open(OUT, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    print(f'sitemap-images.xml: {len(rows)} صفحة · {total} صورة')
    for url, title, imgs in rows:
        print(f'  {url.replace(BASE, "") or "/"} → {len(imgs)} صورة')
    return 0


if __name__ == '__main__':
    sys.exit(main())
