#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""guard_en_dlbar.py — every /en/ page that links a /files/ download must load dl-track.js

Why: dl-track.js builds the download bar from `a[href*="/files/"]`. A page that
links a file but does not load the script has files and no bar, and nothing on
the page looks broken, so it is invisible without this check.

A frozen list of pages is what let 21 pages slip through twice: the list was
built once, pages were generated later, and nothing re-checked. This gate checks
the tree, not a list.

  python3 .github/internal/guard/guard_en_dlbar.py           # exit 1 on any offender
  python3 .github/internal/guard/guard_en_dlbar.py --list    # just print them
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
LINK = re.compile(r'<a\b[^>]*href="[^"]*/files/[^"]*\.(?:docx|pdf)')
TRACK = 'dl-track.js'


def pages():
    for base, dirs, files in os.walk(os.path.join(ROOT, 'en')):
        dirs[:] = [d for d in dirs if not d.startswith('.')]
        for n in files:
            if n.endswith('.html'):
                yield os.path.join(base, n)


def main():
    bad = []
    total = 0
    for p in sorted(pages()):
        total += 1
        s = open(p, encoding='utf-8', errors='replace').read()
        if LINK.search(s) and TRACK not in s:
            bad.append(os.path.relpath(p, ROOT).replace(os.sep, '/'))
    print('en pages=%d with-file-link-without-track=%d' % (total, len(bad)))
    for b in bad:
        print('  MISSING ' + b)
    if '--list' in sys.argv:
        return 0
    if bad:
        print('FAIL: %d page(s) link a /files/ download but never load %s' % (len(bad), TRACK))
        return 1
    print('OK: every /en/ page with a file link loads ' + TRACK)
    return 0


if __name__ == '__main__':
    sys.exit(main())
