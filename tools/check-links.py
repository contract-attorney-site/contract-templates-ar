#!/usr/bin/env python3
"""Gate: a contract name must never link to a list page.

Rule (owner, 13 Dec 2026): no contract name on the site without its own page
behind it. If a link's text is a contract name that exists as a catalog card,
the link must point at that card's page, not at a list page
(/catalog.html, /all-templates.html, /which-contract.html, /all-pages.html,
/namadhij/...).

Exit 1 on any violation. Also prints, as a warning, how many contract-name
links still point at a list page with no matching catalog card (those need a
page or removal; they are not auto-decided here).
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIST = ('/catalog.html', '/all-templates.html', '/which-contract.html',
        '/all-pages.html', '/namadhij/')


def norm(t):
    t = re.sub(r'<[^>]+>', ' ', t)
    t = t.replace('&nbsp;', ' ').replace('&amp;', '&').replace('&middot;', ' ')
    t = re.sub(r'[\u064B-\u0652\u0670\u0640]', '', t)
    for a, b in (('أ', 'ا'), ('إ', 'ا'), ('آ', 'ا'), ('ى', 'ي'),
                 ('ة', 'ه'), ('ؤ', 'و'), ('ئ', 'ي')):
        t = t.replace(a, b)
    t = re.sub(r'[^\w\u0600-\u06FF ]+', ' ', t)
    return re.sub(r'\s+', ' ', t).strip()


def main():
    os.chdir(ROOT)
    cards = {}
    for f in sorted(glob.glob('catalog*.html')):
        s = open(f, encoding='utf-8', errors='ignore').read()
        for m in re.finditer(r'<article class="card"[^>]*data-i="([^"]+)"[^>]*>(.*?)</article>', s, re.S):
            h3 = re.search(r'<h3>(.*?)</h3>', m.group(2), re.S)
            if h3:
                cards[norm(h3.group(1))] = m.group(1)
    if not cards:
        print('check-links: no catalog cards found', file=sys.stderr)
        return 1

    violations = []
    unresolved = 0
    for f in glob.glob('**/*.html', recursive=True):
        if f.startswith(('.git', 'node_modules')):
            continue
        s = open(f, encoding='utf-8', errors='ignore').read()
        if not any(p in s for p in LIST):
            continue
        for m in re.finditer(r'<li[^>]*>\s*<a\b[^>]*href="([^"]+)"[^>]*>(.*?)</a>\s*</li>', s, re.S):
            href, inner = m.group(1), m.group(2)
            if not any(href.startswith(p) for p in LIST):
                continue
            slug = cards.get(norm(inner))
            if slug:
                violations.append('%s: "%s" links to %s, its page is /%s.html'
                                  % (f, re.sub(r'<[^>]+>', ' ', inner).strip()[:50], href, slug))
            else:
                unresolved += 1

    if violations:
        print('check-links: FAILED (%d)' % len(violations))
        for v in violations[:40]:
            print('  - ' + v)
        return 1

    print('check-links: OK — no contract name links to a list page when its own page exists')
    if unresolved:
        print('  warning: %d contract-name links still point at a list page with no matching catalog card' % unresolved)
    return 0


if __name__ == '__main__':
    sys.exit(main())
