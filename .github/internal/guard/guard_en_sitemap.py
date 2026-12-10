#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""guard_en_sitemap.py — sitemap <-> tree, and no sitemap entry that contradicts its own canonical

Why: a page that exists but is not in the sitemap is invisible to search engines
and nothing on the page looks wrong. The reverse (a sitemap entry with no page)
sends a crawler to a 404. Both are silent without this check, so it compares the
tree with the sitemap, not a list of either.

URLs are normalised: /en/x/index.html and /en/x/ are the same page.

The root sitemap.xml is checked too, with three rules that a page-count comparison
cannot see:
  1. every <loc> resolves to a file in the tree (a 404 for a crawler otherwise);
  2. no <loc> whose page declares a canonical pointing at a different URL — a page
     that has been consolidated must leave the sitemap, or the sitemap keeps
     advertising a page the page itself disowns;
  3. no duplicate <loc>;
  4. no <loc> whose page carries <meta name="robots" content="noindex">. A page
     that has been consolidated or retired is often noindexed rather than
     deleted, and a sitemap that keeps submitting it asks Google to index a page
     that refuses to be indexed.
Rules 2 and 4 are the ones that matter: after a consolidation the page count is
still right, so only the URL checks catch it.

  python3 .github/internal/guard/guard_en_sitemap.py          # exit 1 on any gap
  python3 .github/internal/guard/guard_en_sitemap.py --list   # just print the gaps
"""
import html, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
SITEMAPS = ['sitemap-en.xml', 'en/sitemap.xml']
ROOT_SITEMAP = 'sitemap.xml'
BASE = 'https://arabiccontracts.com/'
NOINDEX = re.compile(r'<meta[^>]+name=["\']robots["\'][^>]*noindex', re.I)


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


def loc_to_file(url):
    """Map a loc back to the file that serves it, or None when it is outside the site."""
    if not url.startswith(BASE):
        return None
    rel = url[len(BASE):]
    if rel == '' or rel.endswith('/'):
        rel += 'index.html'
    return os.path.join(ROOT, rel)


CANON = re.compile(r'<link[^>]+rel=["\']canonical["\'][^>]*>', re.I)
HREF = re.compile(r'href=["\']([^"\']+)["\']', re.I)


def canonical_of(path):
    try:
        h = open(path, encoding='utf-8', errors='ignore').read()
    except OSError:
        return None
    m = CANON.search(h)
    if not m:
        return None
    h2 = HREF.search(m.group(0))
    return norm(html.unescape(h2.group(1))) if h2 else None


def check_root():
    """Four rules on the root sitemap: 200-able, canonical agrees, no duplicates, not noindex."""
    p = os.path.join(ROOT, ROOT_SITEMAP)
    if not os.path.exists(p):
        print('FAIL: missing sitemap ' + ROOT_SITEMAP)
        return 1
    raw = re.findall(r'<loc>\s*([^<\s]+)\s*</loc>', open(p, encoding='utf-8').read())
    locs = [norm(x) for x in raw]
    seen, dups = set(), []
    for u in locs:
        if u in seen:
            dups.append(u)
        seen.add(u)
    nofile, mismatch, blocked = [], [], []
    for u in sorted(seen):
        f = loc_to_file(u)
        if f is None or not os.path.exists(f):
            nofile.append(u)
            continue
        if NOINDEX.search(open(f, encoding='utf-8', errors='ignore').read(8000)):
            blocked.append(u)
        c = canonical_of(f)
        if c and c != u:
            mismatch.append('%s -> %s' % (u, c))
    print('%s: locs=%d unique=%d duplicate=%d no_file=%d canonical_elsewhere=%d noindex=%d'
          % (ROOT_SITEMAP, len(locs), len(seen), len(dups), len(nofile), len(mismatch), len(blocked)))
    for u in dups:
        print('  DUPLICATE ' + u)
    for u in nofile:
        print('  NO-FILE   ' + u)
    for u in mismatch:
        print('  CANONICAL ' + u)
    for u in blocked:
        print('  NOINDEX   ' + u)
    return len(dups) + len(nofile) + len(mismatch) + len(blocked)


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
    bad += check_root()
    if '--list' in sys.argv:
        return 0
    if bad:
        print('FAIL: %d gap(s) between /en/ pages and the sitemaps' % bad)
        return 1
    print('OK: every /en/ page is in both sitemaps, every sitemap entry has a page, '
          'and the root sitemap has no 404, no duplicate and no page that disowns its own URL')
    return 0


if __name__ == '__main__':
    sys.exit(main())
