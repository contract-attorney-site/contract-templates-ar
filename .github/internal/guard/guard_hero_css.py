#!/usr/bin/env python3
"""Fail if a page uses .hero.doc-grid but does not load /en/en.css.

Why: the hero-dark repair lives inside en/en.css and wins only because en.css
loads last and its selector carries `body`. A page that copies the hero markup
without loading en.css renders broken at >=980px and returns 200, so nothing
looks wrong in any count. Today the gap is zero; this guard keeps it zero.

  python3 .github/internal/guard/guard_hero_css.py     # exit 1 on a new gap
"""
import os, sys

NEEDLE = 'doc-grid'
CSS = '/en/en.css'


def main():
    root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
    bad = []
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d != '.git']
        for name in sorted(files):
            if not name.endswith('.html'):
                continue
            path = os.path.join(base, name)
            with open(path, encoding='utf-8', errors='replace') as fh:
                src = fh.read()
            if NEEDLE in src and CSS not in src:
                bad.append(os.path.relpath(path, root).replace(os.sep, '/'))
    print('hero_css_gap=%d' % len(bad))
    for p in bad:
        print('  GAP %s uses .hero.doc-grid but does not load %s' % (p, CSS))
    if bad:
        print('FAIL: %d page(s) would render the hero broken at >=980px' % len(bad))
        return 1
    print('OK: every page with .hero.doc-grid loads %s' % CSS)
    return 0


if __name__ == '__main__':
    sys.exit(main())
