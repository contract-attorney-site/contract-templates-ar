#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""دمج سايت ماب بطبقتين: قايمة الزيب (sitemap-add.txt) + الملفات الفعلية على الديسك.

ليه طبقتين: القايمة لوحدها بتطلع ناقصة (v17: ٨١ سطر لـ٥٨ شرحًا، وv22: ١٢٨ صف لـ١٣٠ صفحة)،
والملفات لوحدها مش بتعرف ترتيب ولا lastmod. فبناخد اتحاد الاتنين، وبنبلّغ عن أي صفحة
على الديسك مش في السايت ماب النهائي — تحذير، مش صمت.

الاستخدام:
    python3 tools/sitemap_merge.py --check                 # تقرير بس
    python3 tools/sitemap_merge.py --add-file X --apply    # يضيف من القايمة اللي ملفها موجود
"""
import argparse
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = ('templates', '_build', 'src', 'node_modules', '.git', 'files', 'assets')
SITE = 'https://arabiccontracts.com/'


def disk_pages():
    out = set()
    for p in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True):
        rel = os.path.relpath(p, ROOT).replace(os.sep, '/')
        if rel.split('/')[0] in SKIP_DIRS:
            continue
        if rel.endswith('index.html') and rel != 'index.html':
            out.add(rel[:-len('index.html')])
        else:
            out.add(rel)
    return out


def read_locs(path):
    txt = open(path, encoding='utf-8', errors='ignore').read()
    return [u.strip() for u in re.findall(r'<loc>(.*?)</loc>', txt)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--sitemap', default=os.path.join(ROOT, 'sitemap.xml'))
    ap.add_argument('--add-file', default=None, help='ملف قايمة من الزيب (سطور <loc> أو روابط)')
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--lastmod', default='')
    a = ap.parse_args()

    sm = open(a.sitemap, encoding='utf-8').read()
    have = set(read_locs(a.sitemap))
    disk = disk_pages()
    disk_urls = {SITE + d for d in disk}

    add = []
    if a.add_file:
        raw = open(a.add_file, encoding='utf-8', errors='ignore').read()
        for line in raw.splitlines():
            m = re.search(r'<loc>(.*?)</loc>', line) or re.search(r'(https?://\S+|\S+\.html)', line)
            if not m:
                continue
            u = m.group(1).strip()
            if not u.startswith('http'):
                u = SITE + u.lstrip('/')
            add.append(u)
        add = list(dict.fromkeys(add))
        on_disk = [u for u in add if u in disk_urls or u.rstrip('/') + '/index.html' in disk_urls or u == SITE]
        new = [u for u in on_disk if u not in have]
        print('قايمة الزيب: %d رابط | منها على الديسك: %d | جديدة على السايت ماب: %d'
              % (len(add), len(on_disk), len(new)))
        off = [u for u in add if u not in on_disk]
        if off:
            print('تحذير: %d رابط في القايمة مش موجود على الديسك (اتخطى):' % len(off))
            for u in off[:10]:
                print('  -', u)
    else:
        new = []

    missing = sorted(u for u in disk_urls if u not in have and u not in new)
    print('سايت ماب حالي: %d رابط | صفحات على الديسك: %d' % (len(have), len(disk)))
    print('صفحات على الديسك مش في السايت ماب: %d' % len(missing))
    for u in missing[:15]:
        print('  !', u)
    if len(missing) > 15:
        print('  ... و%d غيرهم' % (len(missing) - 15))

    if a.apply and new:
        lm = ('<lastmod>%s</lastmod>' % a.lastmod) if a.lastmod else ''
        block = ''.join('<url><loc>%s</loc>%s</url>\n' % (u, lm) for u in new)
        sm = sm.replace('</urlset>', block + '</urlset>')
        open(a.sitemap, 'w', encoding='utf-8').write(sm)
        print('اتضاف %d رابط | السايت ماب بقى %d' % (len(new), len(read_locs(a.sitemap))))
    elif new:
        print('(dry run — استخدم --apply للكتابة)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
