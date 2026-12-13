#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Rewrite the unified dispute clause and definitions block from the module text.

Used for the no-arbitration batch: the clause becomes six court-based items and
the definitions block loses the arbitration entry. Only the paragraphs that
follow each marker are replaced; the heading, the ids and every other clause
stay untouched.

Usage: --dry (default) | --write | --check
"""
import glob
import importlib.util
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location('u', os.path.join(ROOT, 'tools', 'unified-clauses.py'))
U = importlib.util.module_from_spec(spec)
spec.loader.exec_module(U)

P_RE = re.compile(r'<p\b[^>]*>.*?</p>', re.S)
OLD_ITEMS = 8
OLD_DEFS = 12


def replace_run(t, marker, items, take=None):
    i = t.find(marker)
    if i < 0:
        return None, 'no-marker'
    j = i + len(marker)
    # the run of <p> right after the marker
    run = []
    pos = j
    while True:
        m = P_RE.match(t, pos) or P_RE.search(r'\A', t[pos:]) if False else None
        m = re.compile(r'\s*(<p\b[^>]*>.*?</p>)', re.S).match(t, pos)
        if not m:
            break
        run.append(m)
        pos = m.end()
        if take is not None and len(run) >= take:
            break
    if not run:
        return None, 'no-paragraphs'
    first, last = run[0].start(), run[-1].end()
    new = '\n' + '\n'.join('<p>%s</p>' % x for x in items) + '\n'
    return t[:first] + new + t[last:], 'ok'


def process(path):
    t = open(path, encoding='utf-8', errors='replace').read()
    if U.M_DISPUTE not in t and U.M_DEFS not in t:
        return None
    changed = False
    if U.M_DISPUTE in t:
        new, why = replace_run(t, U.M_DISPUTE, U.DISPUTE_BODY, take=OLD_ITEMS)
        if new is None:
            return {'file': os.path.basename(path), 'state': why, 'changed': False}
        t, changed = new, new != t
    if U.M_DEFS in t:
        items = [U.DEFS_INTRO] + ['• %s: %s' % (a, b) for a, b in U.DEFS]
        new, why = replace_run(t, U.M_DEFS, items, take=OLD_DEFS)
        if new is None:
            return {'file': os.path.basename(path), 'state': why, 'changed': False}
        t, changed = new, (new != t) or changed
    return {'file': os.path.basename(path), 'text': t, 'state': 'rewritten', 'changed': changed}


def main():
    mode = 'dry'
    for x in ('--dry', '--write', '--check'):
        if x in sys.argv:
            mode = x.strip('-')
    files = sorted(glob.glob(os.path.join(ROOT, '*.html')))
    n = ch = 0
    bad = []
    left_clause = left_defs = 0
    for f in files:
        r = process(f)
        if r is None:
            continue
        n += 1
        if r['state'] != 'rewritten':
            bad.append((r['file'], r['state']))
            continue
        if r['changed']:
            ch += 1
            if mode == 'write':
                open(f, 'w', encoding='utf-8').write(r['text'])
        txt = r['text']
        i = txt.find(U.M_DISPUTE)
        if i >= 0:
            seg = txt[i:i + 6000]
            if 'تحكيم' in seg:
                left_clause += 1
        j = txt.find(U.M_DEFS)
        if j >= 0 and 'تحكيم' in txt[j:j + 6000].split(U.M_DEFS)[1][:5000]:
            left_defs += 1
    print('pages with a marker: %d | changed: %d | problems: %d %s' % (n, ch, len(bad), bad[:5]))
    print('pages where the dispute clause still says التحكيم: %d' % left_clause)
    print('pages where the definitions block still says التحكيم: %d' % left_defs)
    return 0 if not bad and not left_clause and not left_defs else 1


if __name__ == '__main__':
    sys.exit(main())
