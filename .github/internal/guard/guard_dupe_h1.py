#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""guard_dupe_h1.py — no two self-canonical, indexable pages share an <h1>

Why: two pages with the same <h1>, each canonical to itself and neither
noindex, is two pages telling a search engine they are the main copy of the
same thing. Nothing on either page looks wrong; only a comparison sees it.
It caught 14 such groups that no other gate looked at.

Consolidation is fine: a page that points its canonical elsewhere, or carries
noindex, is a deliberate alias and is not counted.

  python3 .github/internal/guard/guard_dupe_h1.py           # exit 1 on any group
  python3 .github/internal/guard/guard_dupe_h1.py --list    # just print them
"""
import os, re, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
BASE = 'arabiccontracts.com/'


def walk():
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d != '.git']
        for n in files:
            if n.endswith('.html'):
                yield os.path.join(base, n)


def main():
    groups = collections.defaultdict(list)
    pages = 0
    for p in walk():
        s = open(p, encoding='utf-8', errors='replace').read()
        m = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
        if not m:
            continue
        pages += 1
        h1 = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', m.group(1))).strip()
        if not h1:
            continue
        can = re.search(r'<link[^>]+rel=["\']canonical["\'][^>]*href=["\']([^"\']+)', s, re.I)
        rel = os.path.relpath(p, ROOT).replace(os.sep, '/')
        canpath = can.group(1).split(BASE)[-1] if can else None
        noindex = bool(re.search(r'<meta[^>]+name=["\']robots["\'][^>]*noindex', s, re.I))
        if canpath == rel and not noindex:
            groups[h1].append(rel)
    dupes = {k: v for k, v in groups.items() if len(v) > 1}
    print('pages with h1=%d duplicate self-canonical groups=%d' % (pages, len(dupes)))
    for k, v in sorted(dupes.items(), key=lambda x: -len(x[1])):
        print('  DUPLICATE "%s" -> %s' % (k[:60], ', '.join(sorted(v))))
    if '--list' in sys.argv:
        return 0
    if dupes:
        print('FAIL: %d group(s) of self-canonical indexable pages sharing one <h1>' % len(dupes))
        return 1
    print('OK: no two self-canonical indexable pages share an <h1>')
    return 0


if __name__ == '__main__':
    sys.exit(main())
