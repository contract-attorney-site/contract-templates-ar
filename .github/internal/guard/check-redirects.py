#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Redirect gate for arabiccontracts.com.

Two modes:

  python3 check-redirects.py            # offline: repo-side integrity, runs in pre-push
  python3 check-redirects.py --live     # after deploy: repo paths vs what the site serves

Offline checks (any failure = exit 1):
  UNREGISTERED   a page carries a meta-refresh to a target that is not in redirects.json
  STALE_ENTRY    redirects.json lists a source whose file is gone or no longer redirects there
  TARGET_MISSING a redirect target does not exist in the repo
  CHAIN          a redirect target is itself a redirect
  SELF           a redirect points at itself
  CANON_MISMATCH a redirect stub's canonical disagrees with its final target
  CANON_MISSING  a redirect stub has no canonical tag

Live checks (--live, any failure = exit 1):
  LIVE_UNREGISTERED  the site redirects a path that redirects.json does not list
  LIVE_404           a redirect target answers 404 on the site
  LIVE_CHAIN         the site redirects twice for one path
  LIVE_MISSING       a repo page answers 404 on the site
"""
import json, os, re, sys, urllib.request, concurrent.futures as cf

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
MAP = os.path.join(ROOT, '.github', 'internal', 'guard', 'redirects.json')
REF = re.compile(r'http-equiv="refresh"[^>]*url=([^"\'>]+)', re.I)
CANON = re.compile(r'<link[^>]*rel="canonical"[^>]*href="([^"]+)"', re.I)
BASE = 'https://store.arabiccontracts.com'


def pages():
    out = []
    for dp, dn, fns in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in {'.git', 'node_modules', 'cdn-cgi'}]
        for fn in fns:
            if fn.endswith('.html'):
                out.append(os.path.relpath(os.path.join(dp, fn), ROOT))
    return sorted(out)


def url_of(p):
    return '/' + p.replace(os.sep, '/')


def resolve(target):
    """Repo-relative file that serves `target`, or None."""
    t = target.split('?')[0].replace(BASE, '').lstrip('/')
    if t == '':
        t = 'index.html'
    cand = [t, t + '.html', os.path.join(t, 'index.html')]
    for c in cand:
        f = os.path.join(ROOT, c)
        if os.path.isfile(f):
            return c
    return None


def offline(data):
    problems = []
    red = dict(data.get('file_redirects', {}))
    path_red = data.get('path_redirects', {})
    host_red = data.get('host_redirects', {})
    for src, tgt in host_red.items():
        if not os.path.isfile(os.path.join(ROOT, src.lstrip('/'))):
            problems.append(('HOST_SRC_GONE', src, 'no file at this path any more'))
        if resolve(tgt) is None:
            problems.append(('TARGET_MISSING', src, tgt))
    for src, tgt in path_red.items():
        if os.path.isfile(os.path.join(ROOT, src.lstrip('/'))):
            problems.append(('SHADOWED_RULE', src, 'a real file exists at this path'))
        r = resolve(tgt)
        if r is None:
            problems.append(('TARGET_MISSING', src, tgt))
        elif r in red or r in path_red:
            problems.append(('CHAIN', src, '%s -> %s' % (tgt, r)))
    for src, tgt in red.items():
        f = os.path.join(ROOT, src.lstrip('/'))
        if not os.path.isfile(f):
            problems.append(('STALE_ENTRY', src, 'file gone'))
            continue
        m = REF.search(open(f, encoding='utf-8', errors='ignore').read())
        if not m:
            problems.append(('STALE_ENTRY', src, 'file no longer redirects'))
            continue
        declared = m.group(1).strip().replace(BASE, '')
        declared = declared if declared.startswith('/') else '/' + declared
        if declared != tgt:
            problems.append(('STALE_ENTRY', src, 'file redirects to %s, map says %s' % (declared, tgt)))
        if tgt == src:
            problems.append(('SELF', src, tgt))
        cm = CANON.search(open(f, encoding='utf-8', errors='ignore').read())
        if not cm:
            problems.append(('CANON_MISSING', src, 'redirect stub has no canonical'))
        else:
            canon = cm.group(1).strip().replace(BASE, '')
            canon = canon if canon.startswith('/') else '/' + canon
            if canon != tgt:
                problems.append(('CANON_MISMATCH', src, 'canonical %s, redirect target %s' % (canon, tgt)))
        r = resolve(tgt)
        if r is None:
            problems.append(('TARGET_MISSING', src, tgt))
        elif r in red:
            problems.append(('CHAIN', src, '%s -> %s' % (tgt, r)))
    for p in pages():
        f = os.path.join(ROOT, p)
        m = REF.search(open(f, encoding='utf-8', errors='ignore').read())
        if not m:
            continue
        u = url_of(p)
        if u not in red:
            problems.append(('UNREGISTERED', u, m.group(1).strip()))
    return problems


def fetch(u):
    req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 redirect-gate'})
    try:
        r = urllib.request.urlopen(req, timeout=20)
        return r.geturl(), r.getcode()
    except urllib.error.HTTPError as e:
        return u, e.code
    except Exception:
        return u, 0


def live(data):
    problems = []
    red = dict(data.get('file_redirects', {}))
    red.update(data.get('path_redirects', {}))
    red.update(data.get('host_redirects', {}))
    todo = pages()
    with cf.ThreadPoolExecutor(max_workers=24) as ex:
        res = dict(ex.map(lambda p: (p, fetch(BASE + url_of(p) + '?cb=gate')), todo))
    for p in todo:
        final, code = res[p]
        u = url_of(p)
        if code == 404:
            problems.append(('LIVE_MISSING', u, 'repo page answers 404'))
            continue
        if code == 0:
            problems.append(('LIVE_ERR', u, 'no response'))
            continue
        if u not in final:
            if u not in red:
                problems.append(('LIVE_UNREGISTERED', u, final.replace(BASE, '')))
            elif red[u] not in final:
                problems.append(('LIVE_CHAIN', u, final.replace(BASE, '')))
    for src, tgt in red.items():
        r = resolve(tgt)
        if r is None:
            continue
        _, code = fetch(BASE + url_of(r) + '?cb=gate')
        if code == 404:
            problems.append(('LIVE_404', src, tgt))
    return problems


def main():
    data = json.load(open(MAP, encoding='utf-8'))
    red = dict(data.get('file_redirects', {}))
    red.update(data.get('path_redirects', {}))
    red.update(data.get('host_redirects', {}))
    mode = 'live' if '--live' in sys.argv else 'offline'
    problems = offline(data) if mode == 'offline' else live(data)
    for kind, a, b in problems:
        print('%-18s %-52s %s' % (kind, a, b))
    print('%s: %d redirects, %d pages, %d problem(s)' % (mode, len(red), len(pages()), len(problems)))
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
