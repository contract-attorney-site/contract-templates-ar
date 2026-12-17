#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gate: no arbitration wording inside a dispute clause or a definitions block.

Scans every page that carries <!-- unified:dispute:v1 --> or
<!-- unified:definitions:v1 --> and reads the paragraphs that belong to that
block — from the marker up to the next heading — then fails if the word
«تحكيم» appears there.

    python3 tools/check-no-arbitration.py
"""
import glob
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARKERS = ['<!-- unified:dispute:v1 -->', '<!-- unified:definitions:v1 -->']
P = re.compile(r'\s*(<p\b[^>]*>.*?</p>)', re.S)
HEAD = re.compile(r'<h[1-4]\b|<div class="art"', re.S)


def block_paragraphs(t, marker):
    i = t.find(marker)
    if i < 0:
        return []
    pos = i + len(marker)
    out = []
    while True:
        h = HEAD.search(t, pos)
        limit = h.start() if h else len(t)
        m = P.match(t, pos)
        if not m or m.end() > limit:
            break
        out.append(m.group(1))
        pos = m.end()
    return out


def changed_html(base=None):
    base = base or os.environ.get('GATE_BASE') or 'HEAD~1'
    out = subprocess.run(['git', 'diff', '--name-only', base, 'HEAD'],
                         cwd=ROOT, capture_output=True, text=True).stdout
    return sorted(os.path.join(ROOT, f) for f in out.split()
                  if f.endswith('.html') and os.path.exists(os.path.join(ROOT, f)))


def main():
    scoped = '--changed' in sys.argv
    files = changed_html() if scoped else sorted(glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True))
    bad = []
    checked = 0
    for f in files:
        t = open(f, encoding='utf-8', errors='replace').read()
        if not any(m in t for m in MARKERS):
            continue
        checked += 1
        for marker in MARKERS:
            for p in block_paragraphs(t, marker):
                if 'تحكيم' in p:
                    bad.append((os.path.relpath(f, ROOT).replace(os.sep, '/'),
                                'clause' if 'dispute' in marker else 'definitions',
                                re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', p))[:60]))
    print('صفحات فيها بلوك موحّد: %d | فقرات فيها «تحكيم»: %d' % (checked, len(bad)))
    for b in bad[:10]:
        print('  ', b)
    if bad:
        print('FAIL: ممنوع أى إشارة للتحكيم جوه بند المنازعات أو بلوك التعريفات')
        return 1
    print('OK: صفر «تحكيم» فى بنود المنازعات وبلوكات التعريفات')
    return 0


if __name__ == '__main__':
    sys.exit(main())
