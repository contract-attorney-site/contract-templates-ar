#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""فاحص اللينكات والصور على مستوى الموقع كله — يتشغّل مع كل دفعة.

    python3 tools/site_links_check.py            # تقرير، و exit 1 لو فيه عيب
    python3 tools/site_links_check.py --report   # تقرير بس، من غير فشل

بيفحص تلات حاجات:
  ١. لينك داخلي بيوصل ملف أو صفحة مش موجودة (404).
  ٢. لينك داخلي بيوصل صفحة بديلة («النموذج ده مش منشور»).
  ٣. صورة مكسورة: img/src · source/srcset · url() في ملفات CSS.

مستثنى: tools/ · incoming/ · templates/ · src/ · /cdn-cgi/.
"""
import os
import re
import sys
import glob
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = ('tools/', 'incoming/', 'templates/', 'src/')
HOSTS = ('arabiccontracts.com', 'www.arabiccontracts.com')
STUB_MARK = 'مش منشور'


def html_files():
    out = []
    for f in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True):
        rel = os.path.relpath(f, ROOT).replace(os.sep, '/')
        if rel.startswith(SKIP_DIRS):
            continue
        out.append(rel)
    return sorted(out)


def target_of(page, href):
    if not href:
        return None
    h = href.strip()
    if not h or h.startswith(('#', 'mailto:', 'tel:', 'javascript:', 'data:', 'whatsapp:', 'sms:', '//')):
        return None
    if h.startswith(('http://', 'https://')):
        u = urllib.parse.urlparse(h)
        if u.netloc.lower() not in HOSTS:
            return None
        path = u.path or '/'
    else:
        path = h.split('?')[0].split('#')[0]
    if path.startswith('/cdn-cgi/'):
        return None
    path = urllib.parse.unquote(path)
    rel = path.lstrip('/') if path.startswith('/') else os.path.join(os.path.dirname(page), path)
    rel = os.path.normpath(rel)
    if rel in ('.', '') or path.endswith('/'):
        rel = os.path.join(rel, 'index.html')
    return rel


def main():
    report_only = '--report' in sys.argv
    pages = html_files()
    stubs = set()
    for p in pages:
        s = open(os.path.join(ROOT, p), encoding='utf-8', errors='ignore').read()
        if STUB_MARK in s:
            stubs.add(p)

    broken, stub_links, broken_img = {}, {}, {}

    for p in pages:
        s = open(os.path.join(ROOT, p), encoding='utf-8', errors='ignore').read()
        for m in re.finditer(r'<a\b[^>]*href="([^"]*)"', s):
            t = target_of(p, m.group(1))
            if t is None:
                continue
            if not os.path.exists(os.path.join(ROOT, t)):
                broken.setdefault(t, set()).add(p)
            elif t in stubs and t != p:
                stub_links.setdefault(t, set()).add(p)
        for m in re.finditer(r'<(?:img|source)\b[^>]*\b(?:src|srcset)="([^"]*)"', s):
            raw = m.group(1)
            parts = raw.split(',') if 'srcset' in m.group(0) else [raw]
            for part in parts:
                u = part.strip().split(' ')[0]
                if not u:
                    continue
                t = target_of(p, u)
                if t is not None and not os.path.exists(os.path.join(ROOT, t)):
                    broken_img.setdefault(t, set()).add(p)

    for css in glob.glob(os.path.join(ROOT, 'assets', '*.css')) + glob.glob(os.path.join(ROOT, '*.css')):
        base = os.path.relpath(os.path.dirname(css), ROOT).replace(os.sep, '/')
        s = open(css, encoding='utf-8', errors='ignore').read()
        for m in re.finditer(r'url\(\s*["\']?([^"\')]+)["\']?\s*\)', s):
            u = m.group(1).strip()
            if u.startswith(('data:', 'http://', 'https://', '//')):
                continue
            u = u.split('?')[0].split('#')[0].lstrip('/')
            rel = os.path.normpath(os.path.join(base, u))
            if not os.path.exists(os.path.join(ROOT, rel)):
                broken_img.setdefault(rel, set()).add(os.path.relpath(css, ROOT))

    def show(title, d):
        print('%s: %d' % (title, len(d)))
        for t, srcs in sorted(d.items())[:10]:
            print('   %s  <-  %d صفحة (مثال: %s)' % (t, len(srcs), sorted(srcs)[0]))

    print('صفحات HTML مفحوصة: %d | صفحات بديلة: %d' % (len(pages), len(stubs)))
    show('لينكات داخلية رايحة 404', broken)
    show('لينكات رايحة صفحة بديلة', stub_links)
    show('صور مكسورة', broken_img)
    bad = len(broken) + len(stub_links) + len(broken_img)
    if bad:
        print('⛔ فيه %d عيب في اللينكات/الصور.' % bad)
        return 0 if report_only else 1
    print('✅ اللينكات والصور سليمة.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
