#!/usr/bin/env python3
"""مزامنة sitemap.xml مع الصفحات المنشورة فعليًا.

- يضيف أي صفحة منشورة غايبة (بـ lastmod = تاريخ آخر كوميت للملف).
- يصلّح lastmod لأي رابط موجود لو غلط.
- يشيل أي رابط صفحته مش موجودة أو عليها noindex.
- مايلمسش ترتيب الروابط الموجودة.
"""
import os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://arabiccontracts.com/'
SM = os.path.join(ROOT, 'sitemap.xml')

SKIP_DIRS = {'.git', 'node_modules', 'tools', 'src', 'files', 'og', 'assets', 'en/src', 'incoming'}
SKIP_FILES = {'404.html', 'offline.html'}


def published_pages():
    out = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        rel = os.path.relpath(dirpath, ROOT)
        if rel != '.' and any(rel == d or rel.startswith(d + '/') for d in SKIP_DIRS):
            dirnames[:] = []
            continue
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith('.')]
        for fn in sorted(filenames):
            if not fn.endswith('.html') or fn in SKIP_FILES:
                continue
            p = os.path.join(dirpath, fn)
            try:
                s = open(p, encoding='utf-8').read()
            except Exception:
                continue
            if 'noindex' in s:
                continue
            relp = os.path.relpath(p, ROOT).replace(os.sep, '/')
            if relp == 'index.html':
                url = BASE
            elif fn == 'index.html':
                url = BASE + relp[:-len('index.html')]
            else:
                url = BASE + relp
            out.append((url, relp, p))
    return out


def last_commit_date(path):
    try:
        r = subprocess.run(['git', 'log', '-1', '--format=%ad', '--date=short', '--', path],
                           cwd=ROOT, capture_output=True, text=True, timeout=20)
        d = r.stdout.strip()
        return d or None
    except Exception:
        return None


def main():
    s = open(SM, encoding='utf-8').read()
    have = re.findall(r'<loc>(.*?)</loc>', s)
    have_set = set(have)
    pages = published_pages()
    live_urls = {u for u, _, _ in pages}
    date_of = {u: last_commit_date(rel) for u, rel, _ in pages}

    added, fixed, removed = [], [], []
    for url, rel, _ in pages:
        if url in have_set:
            continue
        d = date_of.get(url) or '2026-12-07'
        block = '  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>\n  </url>\n' % (url, d)
        s = s.replace('</urlset>', block + '</urlset>')
        added.append(url)

    for url in have:
        if url not in live_urls:
            s = re.sub(r'\s*<url>\s*<loc>%s</loc>.*?</url>' % re.escape(url), '', s, flags=re.S)
            removed.append(url)
            continue
        d = date_of.get(url)
        if not d:
            continue
        pat = re.compile(r'(<loc>%s</loc>\s*<lastmod>)([^<]*)(</lastmod>)' % re.escape(url))
        m = pat.search(s)
        if m and m.group(2) != d:
            s = s[:m.start()] + m.group(1) + d + m.group(3) + s[m.end():]
            fixed.append(url)

    open(SM, 'w', encoding='utf-8').write(s)
    print('added %d | lastmod fixed %d | removed %d | total %d'
          % (len(added), len(fixed), len(removed), len(re.findall(r'<loc>', s))))
    for u in added:
        print('  +', u)
    for u in removed:
        print('  -', u)


if __name__ == '__main__':
    main()
