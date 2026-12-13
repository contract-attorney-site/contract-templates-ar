#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Move the unified dispute clause from inside #related-contracts into
#contract-fulltext (owner decision, 13 Dec 2026).

Why: on pages where the clause landed inside the "related contracts" block the
reader meets the dispute clause after the related-links box, and on some pages
the related box's `color` rule overrides the hero's light text (1.25:1).

Rules:
  * targeted DOM move, never a page copy;
  * the block = the clause heading + the marker + its paragraphs, nothing else;
  * sanity check before touching a page: it must have #contract-fulltext and a
    single marker, otherwise skip and report;
  * after the move, re-read the file and assert the marker is inside
    #contract-fulltext and outside #related-contracts; otherwise restore.

Usage: --dry (default) | --write | --check
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARKER = 'unified:dispute:v1'
REL_START = '<!--related-contracts:start-->'
REL_END = '<!--related-contracts:end-->'
HEAD = re.compile(r'<(h[2-4]|p)\b[^>]*>.*?</\1>', re.S)


def div_close(t, i):
    """index of the </div> that closes the <div ...> containing position i."""
    j = t.rfind('<div', 0, i)
    depth = 0
    for m in re.finditer(r'<div\b|</div>', t[j:]):
        depth += 1 if m.group(0) == '<div' else -1
        if depth == 0:
            return j + m.start()
    return -1


def block_span(t):
    """(start, end) of the clause block that carries the marker."""
    m = t.find(MARKER)
    if m < 0:
        return None
    heads = list(HEAD.finditer(t, 0, m))
    start = heads[-1].start() if heads else m
    # end: first structural boundary after the marker
    cands = []
    for pat in (r'</section>', r'<h2\b', r'<h3\b', r'<h4\b'):
        mm = re.search(pat, t[m:])
        if mm:
            cands.append(m + mm.start())
    rend = t.find(REL_END, m)
    if rend != -1:
        cands.append(rend)
    end = min(cands) if cands else len(t)
    while end > m and t[end - 1] in ' \t\r\n':
        end -= 1
    return start, end


def inside_related(t):
    m = t.find(MARKER)
    r = t.find('id="related-contracts"')
    return m >= 0 and r >= 0 and m > r


AR = '٠١٢٣٤٥٦٧٨٩'
ORD = ['الأول','الثاني','الثالث','الرابع','الخامس','السادس','السابع','الثامن','التاسع','العاشر',
       'الحادي عشر','الثاني عشر','الثالث عشر','الرابع عشر','الخامس عشر','السادس عشر','السابع عشر',
       'الثامن عشر','التاسع عشر','العشرون','الحادي والعشرون','الثاني والعشرون','الثالث والعشرون',
       'الرابع والعشرون','الخامس والعشرون','السادس والعشرون','السابع والعشرون','الثامن والعشرون',
       'التاسع والعشرون','الثلاثون','الحادي والثلاثون','الثاني والثلاثون','الثالث والثلاثون']
CLAUSE = re.compile(r'<(h[2-4]|p)\b[^>]*id="clause-[0-9]+"[^>]*>(.*?)</\1>', re.S)


def clause_no(text):
    txt = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', text)).strip()
    m = re.match(r'^\s*البند\s+([^\s:◆•\-–]+(?:\s+[^\s:◆•\-–]+)?)', txt)
    if m:
        w = m.group(1).strip()
        if w in ORD:
            return ORD.index(w) + 1
        d = ''.join(c for c in w if c in AR)
        if d:
            return int(''.join(str(AR.index(c)) for c in d))
    m = re.match(r'^\s*([٠-٩]+)\s*[\.\-]', txt)
    if m:
        return int(''.join(str(AR.index(c)) for c in m.group(1)))
    return None


def insert_point(t, block):
    ft = t.find('id="contract-fulltext"')
    hm = HEAD.search(block)
    mine = clause_no(hm.group(0)) if hm else None
    if mine is not None:
        for m in CLAUSE.finditer(t, ft):
            n = clause_no(m.group(2))
            if n is None or n <= mine:
                continue
            pos = m.start()
            back = t.rfind('<div', 0, pos)
            if back > ft:
                prev = None
                for x in CLAUSE.finditer(t, ft, m.start()):
                    prev = x
                if prev is None or back > prev.end():
                    pos = back
            return pos, 'before-clause-%s' % n
    close = div_close(t, ft)
    rel = t.find(REL_START)
    if rel < 0:
        rel = t.rfind('<section', 0, t.find('id="related-contracts"'))
    last = None
    for m in CLAUSE.finditer(t, ft):
        last = m.end()
    if close < 0:
        return rel, 'before-related'
    if last is not None and last > close:
        return rel, 'before-related-after-early-close'
    return close, 'before-fulltext-close'


def move(t):
    span = block_span(t)
    if not span:
        return None, 'no-marker'
    s, e = span
    block = t[s:e]
    if MARKER not in block or '<p' not in block:
        return None, 'bad-block'
    ft = t.find('id="contract-fulltext"')
    if ft < 0:
        return None, 'no-fulltext'
    if not (ft < s):
        return None, 'block-before-fulltext'
    close = div_close(t, ft)
    if close < 0 or close < ft:
        # الصفحة فيها #contract-fulltext من غير </div> مطابق (خلل قديم فى الماركب).
        # الإدراج الآمن ساعتها: قبل بداية بلوك «عقود ذات صلة» نفسه.
        close = t.find(REL_START)
        if close < 0:
            close = t.rfind('<section', 0, t.find('id="related-contracts"'))
        if close < 0:
            return None, 'no-insert-point'
    if close > s:
        return None, 'block-already-inside-fulltext'
    # remove the block, then insert it before the fulltext closing div
    t2 = t[:s] + t[e:]
    close2, why3 = insert_point(t2, block)
    if close2 < 0:
        return None, 'no-insert-point'
    lead = '' if block.startswith('\n') else '\n'
    t3 = t2[:close2] + lead + block.strip('\n') + '\n' + t2[close2:]
    return t3, 'moved'


def verify(t):
    m = t.find(MARKER)
    if m < 0:
        return False, 'marker-lost'
    ft = t.find('id="contract-fulltext"')
    close = div_close(t, ft) if ft >= 0 else -1
    if close < 0:
        close = t.find(REL_START)
    if close < 0:
        close = len(t)
    if ft < 0 or not (ft < m < close):
        return False, 'not-in-fulltext'
    if inside_related(t):
        return False, 'still-in-related'
    return True, 'ok'


def main():
    mode = 'dry'
    for x in ('--dry', '--write', '--check'):
        if x in sys.argv:
            mode = x.strip('-')
    files = sorted(glob.glob(os.path.join(ROOT, '*.html')))
    todo, skipped, failed = [], [], []
    for f in files:
        t = open(f, encoding='utf-8', errors='replace').read()
        if MARKER not in t or not inside_related(t):
            continue
        todo.append(f)
        if t.count(MARKER) != 1:
            skipped.append((os.path.basename(f), 'marker-count=%d' % t.count(MARKER)))
            continue
        ft = t.find('id="contract-fulltext"')
        cl = div_close(t, ft) if ft >= 0 else -1
        lastend = None
        for m in CLAUSE.finditer(t, ft):
            lastend = m.end()
        if cl > 0 and lastend and lastend > cl:
            skipped.append((os.path.basename(f), 'fulltext-closes-before-last-clause'))
            continue
        new, why = move(t)
        if new is None:
            skipped.append((os.path.basename(f), why))
            continue
        ok, why2 = verify(new)
        if not ok:
            failed.append((os.path.basename(f), why2))
            continue
        if mode == 'write':
            open(f, 'w', encoding='utf-8').write(new)
    print('pages with the clause inside #related-contracts: %d' % len(todo))
    print('skipped: %d %s' % (len(skipped), skipped[:5]))
    print('failed verification: %d %s' % (len(failed), failed[:5]))
    if mode == 'check':
        left = []
        for f in files:
            t = open(f, encoding='utf-8', errors='replace').read()
            if MARKER in t and inside_related(t):
                left.append(os.path.basename(f))
        print('still inside related after check: %d %s' % (len(left), left[:5]))
        return 0 if not left else 1
    return 0 if not (skipped or failed) else 1


if __name__ == '__main__':
    sys.exit(main())
