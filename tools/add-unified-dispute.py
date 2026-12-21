#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""إضافة البند الموحّد «القانون الواجب التطبيق وتسوية المنازعات» لعقد ناقصه.

بيشيل فقرة المحاكم/الاختصاص القديمة (اللى فيها ذكر التحكيم) ويقفل فراغ الترقيم،
وبعدين يضيف البند الموحّد في آخر البنود بنفس نص tools/unified-clauses.py (DISPUTE_BODY)،
ويحدّث عدد البنود في العنوان والنصوص من الصفحة نفسها، ويضيف سطر في فهرس البنود.

    python3 tools/add-unified-dispute.py --dry | --write
"""
import importlib.util
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location('uc', os.path.join(ROOT, 'tools/unified-clauses.py'))
uc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(uc)

MARKER = '<!-- unified:dispute:v1 -->'
ARB = 'تحكيم'
COURTS = re.compile(r'المحاكم\s*:|تختص محاكم')
P_RE = re.compile(r'<p\b[^>]*>.*?</p>', re.S)
NUM_RE = re.compile(r'^\s*([٠-٩]+)\s*[-–]\s*([٠-٩]+)')
AR = '٠١٢٣٤٥٦٧٨٩'
FILES = sys.argv[2:] if len(sys.argv) > 2 else []


def ar2int(s):
    return int(''.join(str(AR.index(c)) for c in s))


def int2ar(n):
    return ''.join(AR[int(d)] for d in str(n))


def plain(h):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', h)).strip()


def count_clauses(t):
    i = t.find('id="contract-fulltext"')
    if i < 0:
        return 0
    n = 0
    for m in re.finditer(r'<h3[^>]*>(.*?)</h3>', t[i:], re.S):
        if re.match(r'^(البند\s|[٠-٩]+\s*[\.\-])', plain(m.group(1))):
            n += 1
    return n


def process(f):
    path = os.path.join(ROOT, f)
    t = open(path, encoding='utf-8', errors='replace').read()
    if MARKER in t:
        return None, 'already-has-unified'
    st = t.find('id="contract-fulltext"')
    if st < 0:
        return None, 'no-fulltext'
    ends = [t.find(x, st) for x in ('id="related-contracts"', '<!--related-contracts:start-->',
                                    '<section class="ac-sign"', '<div class="ac-sign"')]
    ends = [e for e in ends if e > 0]
    en = min(ends) if ends else len(t)
    body = t[st:en]
    removed = []

    # ١) شيل فقرة المحاكم القديمة + اقفل فراغ الترقيم
    gone = {}
    while True:
        m = next((p for p in P_RE.finditer(body)
                  if ARB in p.group(0) and COURTS.search(plain(p.group(0)))), None)
        if m is None:
            break
        nm = NUM_RE.match(plain(m.group(0)))
        if nm:
            gone.setdefault(nm.group(1), []).append(ar2int(nm.group(2)))
        removed.append(plain(m.group(0)))
        body = body[:m.start()] + body[m.end():]
    if gone:
        pl = plain(body)
        subs = []
        for p in P_RE.finditer(body):
            nm = NUM_RE.match(plain(p.group(0)))
            if not nm or nm.group(1) not in gone:
                continue
            n = ar2int(nm.group(2))
            shift = sum(1 for x in gone[nm.group(1)] if x < n)
            if not shift:
                continue
            ref = '%s-%s' % (nm.group(1), nm.group(2))
            if re.search(r'(البند|الفقرة|بند|فقرة)\s*' + re.escape(ref), pl) or ('(' + ref + ')') in pl:
                continue
            newn = '%s-%s' % (nm.group(1), int2ar(n - shift))
            h = p.group(0)
            h2 = re.sub(re.escape(nm.group(1)) + r'\s*[-–]\s*[٠-٩]+', lambda mm: newn, h, count=1)
            if h2 != h:
                subs.append((p.start(), p.end(), h2))
        for a, b, np_ in reversed(subs):
            body = body[:a] + np_ + body[b:]

    # ٢) ضيف البند الموحّد في آخر البنود
    hs = [(m.start(), m.end(), plain(m.group(1))) for m in
          re.finditer(r'<h3[^>]*>(.*?)</h3>', body, re.S)]
    nums = [uc.heading_no(x[2]) for x in hs if uc.heading_no(x[2])]
    nxt = (max(nums) if nums else 0) + 1
    label = 'البند %s: %s' % (uc.ORD[nxt - 1], uc.DISPUTE_TITLE)
    new_id = 'sec-%d' % (nxt + 1)
    block = ('\n<h3 id="%s">%s</h3>\n%s\n' % (new_id, label, uc.body_html(uc.DISPUTE_BODY, MARKER)))
    body = body.rstrip('\n') + '\n' + block
    newt = t[:st] + body + t[en:]

    # ٣) فهرس البنود
    ul = re.search(r'<ul class="clauses">', newt)
    if ul:
        item = '<li><a href="#%s">%s</a></li>\n' % (new_id, label)
        j = newt.find('</ul>', ul.start())
        newt = newt[:j] + item + newt[j:]

    # ٤) عدد البنود من الصفحة
    actual = count_clauses(newt)
    newt = re.sub(r'([٠-٩]+|\d+)(\s*بند(?:ًا|اً)?(?![ا-ي]))',
                  lambda m: (int2ar(actual) if m.group(1)[0] in AR else str(actual)) + m.group(2)
                  if int(m.group(1).translate(str.maketrans(AR, '0123456789'))) != actual else m.group(0),
                  newt)
    return {'text': newt, 'removed': removed, 'count': actual, 'label': label}, 'ok'


def main():
    mode = '--write' if '--write' in sys.argv else 'dry'
    for f in FILES:
        r, why = process(f)
        if r is None:
            print('%-40s SKIP %s' % (f, why))
            continue
        print('%-40s %s | بنود: %d | فقرات متشالة: %d | %s' % (f, why, r['count'], len(r['removed']), r['label']))
        for x in r['removed']:
            print('      - ', x[:110])
        if mode == '--write':
            open(os.path.join(ROOT, f), 'w', encoding='utf-8').write(r['text'])
    return 0


if __name__ == '__main__':
    sys.exit(main())
