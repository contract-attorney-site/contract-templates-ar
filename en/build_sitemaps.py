#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_sitemaps.py — one source of truth for the three sitemaps.

The site serves three sitemap files that must never disagree:

  sitemap.xml       every page on the site (Arabic + English + the rest)
  en/sitemap.xml    only the /en/ pages, the same URLs as sitemap.xml
  sitemap-en.xml    byte-identical to en/sitemap.xml

All three are derived from the page tree by this one script, so a URL cannot be
in one and missing from another. robots.txt advertises sitemap.xml only.

  python3 en/build_sitemaps.py --check   # report drift, change nothing (exit 1 on drift)
  python3 en/build_sitemaps.py --sync    # write all three + robots.txt + checker baseline

--sync is the only command needed after new English pages land: it adds the new
/en/ pages to sitemap.xml and regenerates the two English sitemaps from the
result, then points the checker baseline at the new count so the live sweep
does not read a correct publish as drift.

Pages that are meta-refresh redirect stubs, and pages whose canonical points at
a different URL, are deliberately left out: a sitemap must not advertise either.
"""
import datetime
import html
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://arabiccontracts.com/'
ROOT_SITEMAP = os.path.join(ROOT, 'sitemap.xml')
EN_SITEMAPS = ['en/sitemap.xml', 'sitemap-en.xml']
ROBOTS = os.path.join(ROOT, 'robots.txt')
BASELINE = os.path.join(ROOT, '.github', 'internal', 'guard', 'checker', 'baseline.json')
TODAY = datetime.date.today().isoformat()

# --- lastmod: the date a page's own content last changed -------------------
# A commit that only swaps an asset key (?v=xxxxxxxx) is not a content change,
# so it must not move a page's lastmod. Git history is read once per run.
_KEY = re.compile(r'\?v=[0-9a-f]{6,}|\b[0-9a-f]{8}\b')
_GIT_DATES = None


def _git(*args):
    return subprocess.run(('git',) + args, cwd=ROOT, capture_output=True, text=True).stdout


def _plain(line):
    return re.sub(r'\s+', ' ', _KEY.sub('', line)).strip()


def git_dates():
    """{path relative to ROOT: 'YYYY-MM-DD'} for every tracked page, else {}.

    The newest commit that changed the file's content, key-only churn ignored;
    a file whose content never changed since it was added keeps its add date.
    """
    global _GIT_DATES
    if _GIT_DATES is not None:
        return _GIT_DATES
    _GIT_DATES = {}
    log = _git('log', '--format=%H|%cs').strip()
    if not log:
        return _GIT_DATES
    for row in log.split('\n'):
        sha, _, date = row.partition('|')
        diff = _git('diff', '-U0', '--no-renames', sha + '^', sha, '--', '*.html')
        cur, minus, plus = None, [], []

        def flush():
            if (cur and cur not in _GIT_DATES
                    and [_plain(x) for x in minus] != [_plain(x) for x in plus]):
                _GIT_DATES[cur] = date

        for line in diff.split('\n'):
            if line.startswith('diff --git'):
                flush()
                cur, minus, plus = None, [], []
            elif line.startswith('+++ b/'):
                cur = line[6:].strip()
            elif line.startswith('+++') or line.startswith('---'):
                continue
            elif line.startswith('+'):
                plus.append(line[1:])
            elif line.startswith('-'):
                minus.append(line[1:])
        flush()
    date = None
    for line in _git('log', '--format=C|%cs', '--diff-filter=A', '--no-renames', '--name-only').split('\n'):
        if line.startswith('C|'):
            date = line[2:]
        elif line.strip() and date:
            _GIT_DATES.setdefault(line.strip(), date)
    return _GIT_DATES


def sitemap_path(url):
    rel = url[len(BASE):] if url.startswith(BASE) else url
    if rel in ('', '/'):
        return 'index.html'
    if rel.endswith('/'):
        return rel.lstrip('/') + 'index.html'
    return rel.lstrip('/')


def git_date(url):
    """The last content-change date for a sitemap URL, or None when unknown."""
    return git_dates().get(sitemap_path(url)) or None


def refresh_root_lastmods():
    """Point every <url> in sitemap.xml at its real git date, adding one if absent."""
    if not git_dates():
        return
    raw = open(ROOT_SITEMAP, encoding='utf-8').read()

    def fix(m):
        blk = m.group(0)
        loc = LOC.search(blk)
        d = git_date(norm(loc.group(1))) if loc else None
        if not d:
            return blk
        blk = re.sub(r'<lastmod>[^<]*</lastmod>', '', blk)
        return blk.replace('</loc>', '</loc><lastmod>%s</lastmod>' % d, 1)

    new = re.sub(r'<url>.*?</url>', fix, raw, flags=re.S)
    if new != raw:
        open(ROOT_SITEMAP, 'w', encoding='utf-8').write(new)
        print('sitemap.xml: lastmod refreshed from git history')

CANON = re.compile(r'<link[^>]+rel=["\']canonical["\'][^>]*>', re.I)
HREF = re.compile(r'href=["\']([^"\']+)["\']', re.I)
REFRESH = re.compile(r'http-equiv=["\']?refresh', re.I)
NOINDEX = re.compile(r'<meta[^>]+name=["\']robots["\'][^>]*noindex', re.I)
ALT = re.compile(r'<link[^>]+hreflang=["\']([^"\']+)["\'][^>]*>', re.I)
LOC = re.compile(r'<loc>\s*([^<\s]+)\s*</loc>')


def norm(u):
    u = u.strip()
    return u[:-len('index.html')] if u.endswith('/index.html') else u


def page_url(rel):
    return norm(BASE + rel.replace(os.sep, '/'))


def skip_reason(path):
    try:
        head = open(path, encoding='utf-8', errors='ignore').read(4000)
    except OSError:
        return 'unreadable'
    if REFRESH.search(head):
        return 'redirect-stub'
    if NOINDEX.search(head):
        return 'noindex'
    m = CANON.search(head)
    if m:
        h = HREF.search(m.group(0))
        if h:
            c = norm(html.unescape(h.group(1)))
            if c and c != page_url(os.path.relpath(path, ROOT)):
                return 'canonical-elsewhere'
    return None


SKIP_DIRS = {'.git', 'node_modules', 'assets', 'files', 'og', 'src'}
SKIP_PREFIX = ('en/src/',)


def walk_all():
    """Every HTML page on the site, not just /en/: the sitemap covers the whole tree."""
    out = {}
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if not d.startswith('.') and d not in SKIP_DIRS]
        for n in files:
            if not n.endswith('.html'):
                continue
            p = os.path.join(base, n)
            rel = os.path.relpath(p, ROOT).replace(os.sep, '/')
            if rel.startswith(SKIP_PREFIX):
                continue
            out[page_url(rel)] = skip_reason(p)
    return out


def root_locs():
    return [norm(x) for x in LOC.findall(open(ROOT_SITEMAP, encoding='utf-8').read())]


def alternates(url):
    """(ar, x-default) for an /en/ URL, read from the page itself when it says."""
    rel = url[len(BASE):]
    p = os.path.join(ROOT, rel)
    if os.path.isdir(p):
        p = os.path.join(p, 'index.html')
    if not os.path.exists(p):
        return None
    head = open(p, encoding='utf-8', errors='ignore').read(8000)
    found = {}
    for m in ALT.finditer(head):
        lang = m.group(1).lower()
        h = HREF.search(m.group(0))
        if h:
            found[lang] = norm(html.unescape(h.group(1)))
    ar = found.get('ar')
    if not ar:
        cand = norm(BASE + rel[len('en/'):]) if rel.startswith('en/') else None
        if cand:
            disk = cand[len(BASE):]
            if os.path.exists(os.path.join(ROOT, disk)) or os.path.exists(
                    os.path.join(ROOT, disk, 'index.html')):
                ar = cand
    if not ar:
        return None
    return ar, found.get('x-default', ar)


def en_entry(url, lastmod, indent=''):
    alts = alternates(url)
    s = indent + '<url><loc>%s</loc>' % url
    if lastmod:
        s += '<lastmod>%s</lastmod>' % lastmod
    if alts:
        ar, xd = alts
        s += ('<xhtml:link rel="alternate" hreflang="en" href="%s"/>'
              '<xhtml:link rel="alternate" hreflang="ar" href="%s"/>'
              '<xhtml:link rel="alternate" hreflang="x-default" href="%s"/>' % (url, ar, xd))
    return s + '</url>'


def old_entries():
    """URL order and lastmod of the English sitemaps as they stand, so a rebuild
    keeps the existing order and only appends what is new."""
    order, lastmod, indent = [], {}, {}
    for rel in EN_SITEMAPS:
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p):
            continue
        raw = open(p, encoding='utf-8').read()
        for m in re.finditer(r'([ \t]*)<url>.*?</url>', raw, re.S):
            blk = m.group(0)
            loc = LOC.search(blk)
            if not loc:
                continue
            u = norm(loc.group(1))
            if u not in lastmod:
                order.append(u)
                lastmod[u] = None
                indent[u] = m.group(1)
            lm = re.search(r'<lastmod>\s*([^<]+?)\s*</lastmod>', blk)
            if lm and not lastmod[u]:
                lastmod[u] = lm.group(1)
    return order, lastmod, indent


def write_en_sitemaps(en_urls):
    known, lastmods, indents = old_entries()
    keep = set(en_urls)
    ordered = [u for u in known if u in keep]
    ordered += sorted(u for u in en_urls if u not in set(ordered))
    body = '\n'.join(en_entry(u, git_date(u) or lastmods.get(u), indents.get(u, ''))
                     for u in ordered)
    doc = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
           'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + body + '\n</urlset>\n')
    for rel in EN_SITEMAPS:
        p = os.path.join(ROOT, rel)
        os.makedirs(os.path.dirname(p) or ROOT, exist_ok=True)
        open(p, 'w', encoding='utf-8').write(doc)
    return len(ordered)


def sync():
    pages = walk_all()
    wanted = sorted(u for u, why in pages.items() if why is None)
    locs = set(root_locs())
    missing = [u for u in wanted if u not in locs]
    if missing:
        raw = open(ROOT_SITEMAP, encoding='utf-8').read()
        block = '\n'.join('  <url><loc>%s</loc><lastmod>%s</lastmod></url>'
                          % (u, git_date(u) or TODAY) for u in missing)
        raw = raw.replace('</urlset>', block + '\n</urlset>', 1)
        open(ROOT_SITEMAP, 'w', encoding='utf-8').write(raw)
        print('sitemap.xml: added %d page(s)' % len(missing))
    else:
        print('sitemap.xml: already lists every page')

    stale = sorted(set(root_locs()) - set(wanted))
    if stale:
        raw = open(ROOT_SITEMAP, encoding='utf-8').read()
        for u in stale:
            raw = re.sub(r'[ \t]*<url>(?:(?!</url>).)*?<loc>\s*%s\s*</loc>.*?</url>\s*\n?'
                         % re.escape(u), '', raw, flags=re.S)
            print('sitemap.xml: dropped %s (no longer a live indexable page)' % u)
        open(ROOT_SITEMAP, 'w', encoding='utf-8').write(raw)

    refresh_root_lastmods()

    en_urls = [u for u in root_locs() if u.startswith(BASE + 'en/')]
    n = write_en_sitemaps(en_urls)
    print('%s + %s: %d /en/ urls each' % (EN_SITEMAPS[0], EN_SITEMAPS[1], n))

    txt = open(ROBOTS, encoding='utf-8').read()
    lines = [l for l in txt.split('\n')
             if l.strip().lower() != 'sitemap: https://arabiccontracts.com/sitemap-en.xml']
    open(ROBOTS, 'w', encoding='utf-8').write('\n'.join(lines))

    total = len(set(root_locs()))
    if os.path.exists(BASELINE):
        b = json.load(open(BASELINE, encoding='utf-8'))
        if b.get('sitemap_urls') != total:
            b['sitemap_urls'] = total
            json.dump(b, open(BASELINE, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            print('baseline.json: sitemap_urls -> %d' % total)
    return check()


def check():
    pages = walk_all()
    wanted = {u for u, why in pages.items() if why is None}
    locs = root_locs()
    locs_set = set(locs)
    en_root = [u for u in locs if u.startswith(BASE + 'en/')]
    missing = sorted(wanted - locs_set)
    bad = 0
    print('sitemap.xml: locs=%d  /en/=%d  unique=%d  duplicates=%d'
          % (len(locs), len(en_root), len(locs_set), len(locs) - len(locs_set)))
    print('tree: %d pages, %d sitemap-eligible, %d excluded (stub / noindex / canonical elsewhere)'
          % (len(pages), len(wanted), len(pages) - len(wanted)))
    print('missing from sitemap.xml: %d' % len(missing))
    for m in missing[:20]:
        print('  MISSING ' + m)
    bad += len(missing)

    root_en = sorted(set(en_root))
    for rel in EN_SITEMAPS:
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p):
            print('%s: MISSING FILE' % rel)
            bad += 1
            continue
        got = [norm(x) for x in LOC.findall(open(p, encoding='utf-8').read())]
        only_here = sorted(set(got) - set(root_en))
        only_root = sorted(set(root_en) - set(got))
        print('%s: locs=%d  unique=%d  not-in-sitemap.xml=%d  missing-from-here=%d'
              % (rel, len(got), len(set(got)), len(only_here), len(only_root)))
        for u in only_here[:10]:
            print('  ONLY-HERE ' + u)
        for u in only_root[:10]:
            print('  MISSING-HERE ' + u)
        bad += len(only_here) + len(only_root)
    a = os.path.join(ROOT, EN_SITEMAPS[0])
    b = os.path.join(ROOT, EN_SITEMAPS[1])
    if os.path.exists(a) and os.path.exists(b):
        same = open(a, 'rb').read() == open(b, 'rb').read()
        print('the two English sitemaps byte-identical: %s' % ('yes' if same else 'NO'))
        bad += 0 if same else 1

    rl = [l.strip() for l in open(ROBOTS, encoding='utf-8').read().split('\n')
          if l.strip().lower().startswith('sitemap:')]
    print('robots.txt sitemap lines: %d -> %s' % (len(rl), ' | '.join(rl)))
    if len(rl) != 1 or 'sitemap.xml' not in rl[0].lower() or 'sitemap-en' in rl[0].lower():
        bad += 1

    if os.path.exists(BASELINE):
        b = json.load(open(BASELINE, encoding='utf-8'))
        print('baseline.json sitemap_urls=%s (live sitemap will be %d)'
              % (b.get('sitemap_urls'), len(locs_set)))
        if b.get('sitemap_urls') != len(locs_set):
            bad += 1
    print('OK' if not bad else 'DRIFT: %d problem(s)' % bad)
    return 1 if bad else 0


if __name__ == '__main__':
    if '--sync' in sys.argv:
        sys.exit(sync())
    sys.exit(check())
