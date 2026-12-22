#!/usr/bin/env python3
"""Ads gate: every page loads the Adsterra loader, and every ad-asset URL
carries the key of the file that is on disk right now.

Why this exists (owner, 2026-12-15): commit d955da9 changed adsterra-auto.js
without rekeying, so 3297 pages kept `?v=51942b55` while the file hashed to
`22a635ca`. Every page still returned 200 and looked fine, but a returning
visitor kept the old script from their own cache and the ad slot ran stale.
Nothing in the repo caught it by name until the pre-push rekey gate happened
to fail for everyone.

What it fails on
  1. a page that carries no `adsterra-auto.js` at all (the loader is missing,
     so the page shows no ad and nothing says so);
  2. any `adsterra-auto.js?v=…` / `adsterra-fix.css?v=…` whose key is not the
     first 8 hex of the sha256 of the file on disk (stale or made-up key);
  3. any ad asset loaded with no `?v=` at all.

Scope: every .html file under the root, minus files that are not pages (no
`<html>` — the ownership-verification files). They have no ad slot by design.

Run from the repo root:

    python3 tools/check-ads.py            # check the repo
    python3 tools/check-ads.py <dir>      # check another tree (fixtures)

Exit 0 = clean, 1 = at least one problem (printed, at most 20).
"""
import hashlib
import os
import re
import sys

ASSETS = {
    'adsterra-auto.js': 'adsterra-auto.js',
    'adsterra-fix.css': os.path.join('assets', 'adsterra-fix.css'),
}
LOADER = 'adsterra-auto.js'
MAX_REPORT = 20


def digest(root, rel):
    try:
        with open(os.path.join(root, rel), 'rb') as fh:
            return hashlib.sha256(fh.read()).hexdigest()[:8]
    except OSError:
        return None


def pages(root):
    for base, dirs, names in os.walk(root):
        dirs[:] = [d for d in dirs if d != '.git']
        for name in sorted(names):
            if name.endswith('.html'):
                yield os.path.join(base, name)


def main(argv):
    root = os.path.abspath(argv[1]) if len(argv) > 1 else os.path.abspath(
        os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))

    keys = {name: digest(root, rel) for name, rel in ASSETS.items()}
    missing_asset = [n for n, k in keys.items() if k is None]
    if missing_asset:
        print('check-ads: FAIL — asset file missing from the tree: '
              + ', '.join(missing_asset))
        return 1

    problems = []
    checked = 0
    for path in pages(root):
        if 'http-equiv="refresh"' in open(path,encoding='utf-8',errors='ignore').read():
            continue  # صفحة تحويل — مفيش إعلانات فيها
        with open(path, encoding='utf-8', errors='replace') as fh:
            html = fh.read()
        if '<html' not in html:
            continue  # ownership-verification file, not a page
        checked += 1
        rel = os.path.relpath(path, root)
        if LOADER not in html:
            problems.append('%s: no %s' % (rel, LOADER))
            continue
        for name in ASSETS:
            for found in re.finditer(
                    re.escape(name) + r'(?:\?v=([0-9a-f]{6,40}))?', html):
                key = found.group(1)
                if key is None:
                    problems.append('%s: %s loaded with no ?v=' % (rel, name))
                elif key != keys[name]:
                    problems.append('%s: %s?v=%s (stale, want %s)'
                                    % (rel, name, key, keys[name]))

    if problems:
        for line in problems[:MAX_REPORT]:
            print('  ' + line)
        if len(problems) > MAX_REPORT:
            print('  ... and %d more' % (len(problems) - MAX_REPORT))
        print('check-ads: FAIL — %d problem(s) on %d page(s) checked'
              % (len(problems), checked))
        return 1

    print('check-ads: OK — %d pages, %s keyed %s, %s keyed %s'
          % (checked, 'adsterra-auto.js', keys['adsterra-auto.js'],
             'adsterra-fix.css', keys['adsterra-fix.css']))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
