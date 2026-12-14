#!/usr/bin/env python3
"""Fail if a page carries the contract action bar (.ac-actions--v2) without a .hero wrapper.

Why: the action bar's secondary buttons are styled for the dark hero (white text on
rgba(255,255,255,.07)). A page that renders the bar on the cream page background makes those
buttons invisible - measured 1.06:1 on shop-partnership-contract and car-rental-contract before
the dark-on-light fallback existed. A page can return 200 and pass every other gate while the
buttons are unreadable, so this guard keeps the gap from growing.

  python3 .github/internal/guard/guard_hero_required.py    # exit 1 on a new page without .hero
"""
import os, sys

NEEDLE = 'ac-actions--v2'
HERO = 'class="hero"'
# The two pages that already shipped without .hero; they get a dark-on-light fallback in
# assets/contract-design.css. Remove an entry once the page gains a real .hero wrapper.
KNOWN = {
    'shop-partnership-contract.html',
    'car-rental-contract.html',
}


def main():
    root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
    bad, known = [], []
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d != '.git']
        for name in sorted(files):
            if not name.endswith('.html'):
                continue
            path = os.path.join(base, name)
            with open(path, encoding='utf-8', errors='replace') as fh:
                src = fh.read()
            if NEEDLE not in src or HERO in src:
                continue
            rel = os.path.relpath(path, root).replace(os.sep, '/')
            (known if rel in KNOWN else bad).append(rel)
    print('hero_required: %d known, %d new gap(s)' % (len(known), len(bad)))
    for p in known:
        print('  KNOWN %s (dark-on-light fallback in contract-design.css)' % p)
    for p in bad:
        print('  GAP %s uses .ac-actions--v2 without a .hero wrapper' % p)
    if bad:
        print('FAIL: %d page(s) would render the action bar on a light background' % len(bad))
        return 1
    print('OK: every page with the action bar has a .hero wrapper or a known fallback')
    return 0


if __name__ == '__main__':
    sys.exit(main())
