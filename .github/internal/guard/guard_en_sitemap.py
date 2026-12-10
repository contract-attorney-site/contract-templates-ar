#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""guard_en_sitemap.py — every /en/ page must be in sitemap-en.xml, and vice versa

Why: a page that exists but is not in the sitemap is invisible to search engines
and nothing on the page looks wrong. The reverse (a sitemap entry with no page)
sends a crawler to a 404. Both are silent without this check, so it compares the
tree with the sitemap, not a list of either.

URLs are normalised: /en/x/index.html and /en/x/ are the same page.

  python3 .github/internal/guard/guard_en_sitemap.py          # exit 1 on any gap
  python3 .github/internal/guard/guard_en_sitemap.py --list   # just print the gaps
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
SITEMAPS = ['sitemap-en.xml', 'en/sitemap.xml']
BASE = 'https://arabiccontracts.com/'


def norm(url):
    u = url.strip()
    if u.endswith('/index.html'):
        u = u[:-len('index.html')]
    return u


def pages():
    out = set()
    for base, dirs, files in os.walk(os.path.join(ROOT, 'en')):
        dirs[:] = [d for d in dirs if not d.startswith('.')]
        for n in files:
            if n.endswith('.html'):
                rel = os.path.relpath(os.path.join(base, n), ROOT).replace(os.sep, '/')
                out.add(norm(BASE + rel))
    return out


def main():
    live = pages()
    bad = 0
    for name in SITEMAPS:
        p = os.path.join(ROOT, name)
        if not os.path.exists(p):
            print('FAIL: missing sitemap ' + name)
            bad += 1
            continue
        locs = {norm(x) for x in re.findall(r'<loc>([^<]+)</loc>', open(p, encoding='utf-8').read())}
        missing = sorted(live - locs)
        extra = sorted(locs - live)
        print('%s: locs=%d pages=%d missing_from_sitemap=%d in_sitemap_no_page=%d'
              % (name, len(locs), len(live), len(missing), len(extra)))
        for m in missing:
            print('  MISSING ' + m)
        for m in extra:
            print('  NO-PAGE ' + m)
        bad += len(missing) + len(extra)
    if '--list' in sys.argv:
        return 0
    if bad:
        print('FAIL: %d gap(s) between /en/ pages and the sitemaps' % bad)
        return 1
    print('OK: every /en/ page is in both sitemaps, and every sitemap entry has a page')
    return 0


if __name__ == '__main__':
    sys.exit(main())
