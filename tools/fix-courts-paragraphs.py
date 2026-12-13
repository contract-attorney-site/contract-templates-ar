#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Remove the old courts/jurisdiction paragraph that survives on pages which
already carry the unified dispute clause (marker: unified:dispute:v1).

Rule (owner-approved): a page that carries the unified arbitration clause must
carry no old courts/jurisdiction wording. The old wording sits inside a general
clauses sub-paragraph (e.g. "١٥-٥ المحاكم: ...") or inside a clause that is only
that paragraph.

Actions per page:
  * drop the <p> that carries the old courts wording;
  * if its <div class="art"> container is left empty, drop the container too;
  * close the numbering hole: inside the same clause (segment between two
    headings) every later member of the same series (A-B) is decremented by the
    number of removed members before it, so the series stays 1..n. Skipped for a
    series the page references elsewhere ("البند A-B", "الفقرة A-B", "(A-B)").

Usage: --dry (default) | --write | --check
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARKER = 'unified:dispute:v1'
OLD = re.compile(r'المعمول به في دولة|محاكم دولة|تختص محاكم|اختصت محاكم')
P_RE = re.compile(r'<p\b[^>]*>.*?</p>', re.S)
HEAD_RE = re.compile(r'<h[23][^>]*>')
NUM_RE = re.compile(r'^\s*([٠-٩]+)\s*[-–]\s*([٠-٩]+)')
AR = '٠١٢٣٤٥٦٧٨٩'


def ar2int(s):
    return int(''.join(str(AR.index(c)) for c in s))


def int2ar(n):
    return ''.join(AR[int(d)] for d in str(n))


def plain(html):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', html)).strip()


def segments(t):
    """split into (start, end) segments delimited by headings."""
    pos = [m.start() for m in HEAD_RE.finditer(t)]
    bounds = [0] + pos + [len(t)]
    return [(bounds[i], bounds[i + 1]) for i in range(len(bounds) - 1)]


def process(path):
    t = open(path, encoding='utf-8', errors='replace').read()
    if MARKER not in t:
        return None
    removed = divs = renum = 0
    out = []
    cursor = 0
    for st, en in segments(t):
        seg = t[st:en]
        removed_nums = {}
        while True:
            m = next((p for p in P_RE.finditer(seg) if OLD.search(p.group(0))), None)
            if m is None:
                break
            ps, pe = m.start(), m.end()
            if seg[pe:pe + 1] == '\n':
                pe += 1
            nm = NUM_RE.match(plain(m.group(0)))
            if nm:
                removed_nums.setdefault(nm.group(1), []).append(ar2int(nm.group(2)))
            seg = seg[:ps] + seg[pe:]
            removed += 1
        # drop containers left empty
        def drop(m):
            nonlocal divs
            if re.match(r'^<div class="art"[^>]*>\s*</div>\s*$', m.group(0)):
                divs += 1
                return ''
            return m.group(0)
        seg = re.sub(r'<div class="art"[^>]*>\s*</div>\s*', drop, seg)
        # close numbering holes
        if removed_nums:
            plainseg = plain(seg)
            subs = []
            for p in P_RE.finditer(seg):
                nm = NUM_RE.match(plain(p.group(0)))
                if not nm or nm.group(1) not in removed_nums:
                    continue
                n = ar2int(nm.group(2))
                shift = sum(1 for r in removed_nums[nm.group(1)] if r < n)
                if not shift:
                    continue
                ref = '%s-%s' % (nm.group(1), nm.group(2))
                if re.search(r'(البند|الفقرة|بند|فقرة)\s*' + re.escape(ref), plainseg) or ('(' + ref + ')') in plainseg:
                    continue
                newnum = '%s-%s' % (nm.group(1), int2ar(n - shift))
                head = p.group(0)
                head2 = re.sub(re.escape(nm.group(1)) + r'\s*[-–]\s*[٠-٩]+',
                               lambda mm: newnum, head, count=1)
                if head2 != head:
                    subs.append((p.start(), p.end(), head2))
                    renum += 1
            for s0, e0, new in reversed(subs):
                seg = seg[:s0] + new + seg[e0:]
        out.append(seg)
        cursor = en
    new = ''.join(out)
    return {'text': new, 'removed': removed, 'divs': divs, 'renum': renum, 'changed': new != t}


def main():
    mode = 'dry'
    for m in ('--dry', '--write', '--check'):
        if m in sys.argv:
            mode = m.strip('-')
    files = sorted(glob.glob(os.path.join(ROOT, '*.html')))
    tot = {'pages': 0, 'removed': 0, 'divs': 0, 'renum': 0}
    left = []
    for f in files:
        r = process(f)
        if r is None:
            continue
        tot['pages'] += 1
        tot['removed'] += r['removed']
        tot['divs'] += r['divs']
        tot['renum'] += r['renum']
        if mode == 'write' and r['changed']:
            open(f, 'w', encoding='utf-8').write(r['text'])
        if OLD.search(r['text']):
            left.append(os.path.basename(f))
    print('pages with marker touched: %d' % tot['pages'])
    print('paragraphs removed:        %d' % tot['removed'])
    print('empty containers dropped:  %d' % tot['divs'])
    print('sub-numbers decremented:   %d' % tot['renum'])
    print('old courts wording left:   %d %s' % (len(left), left[:10]))
    return 0 if not left else 1


if __name__ == '__main__':
    sys.exit(main())
