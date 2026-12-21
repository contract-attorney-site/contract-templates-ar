#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""إلغاء التحكيم من بنود العقود المنشورة — أمر المالك (تنفيذ ٢١ ديسمبر ٢٠٢٦).

الطريقة: تعديل جراحى على الفقرة نفسها فقط، من غير لمس أى كلام تانى فى البند.
  • صفحة فيها البند الموحّد (unified:dispute:v1): فقرة المحاكم/الاختصاص القديمة
    اللى فيها «تحكيم» بتتشال كلها (البند الموحّد بيغطيها) والترقيم بيتقفل.
  • صفحة مفيهاش البند الموحّد: شرط التحكيم بس بيتشال من الفقرة، والبند يفضل زى ما هو.

    python3 tools/fix-arbitration.py --dry | --write | --check
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARKER = 'unified:dispute:v1'
ARB = 'تحكيم'
EXCLUDE = {'commercial-arbitration-agreement.html'}  # نموذج التحكيم نفسه — قرار المالك: ما يُلمسش

P_RE = re.compile(r'<p\b[^>]*>.*?</p>', re.S)
HEAD_RE = re.compile(r'<h[23][^>]*>')
NUM_RE = re.compile(r'^\s*([٠-٩]+)\s*[-–]\s*([٠-٩]+)')
COURTS_RE = re.compile(r'المحاكم\s*:|تختص محاكم|اختصت محاكم')
AR = '٠١٢٣٤٥٦٧٨٩'

RULES = [
    (re.compile(r'،?\s*ما لم يتفق [^<.]{1,20} على (?:ال)?تحكيم[^<.]*?(?=\.)'), ''),
    (re.compile(r'،?\s*ويبقى لكل طرف حقه في اللجوء إلى (?:ال)?تحكيم[^<.]*?(?=\.)'), ''),
    (re.compile(r'،?\s*ويُعرض النزاع على (?:ال)?تحكيم[^<.]*?(?=\.)'), ''),
    (re.compile(r'،?\s*مع مراعاة ضرورة الحصول على موافقة الوزير المختص[^<.]*(?:ال)?تحكيم[^<.]*?(?=\.)'), ''),
    (re.compile(r'إلى (?:ال)?تحكيم أو إلى المحكمة المختصة'), 'إلى المحكمة المختصة'),
    (re.compile(r'،?\s*أو إلى (?:ال)?تحكيم[^<.]*?(?=\.)'), ''),
    (re.compile(r'الجهة القضائية أو التحكيمية المختصة'), 'الجهة القضائية المختصة'),
    (re.compile(r'إجراء قضائي أو تحكيمي'), 'إجراء قضائي'),
    (re.compile(r'قضائية أو إدارية أو تحكيمية'), 'قضائية أو إدارية'),
    (re.compile(r'القضاء أو (?:ال)?تحكيم'), 'القضاء'),
    (re.compile(r'التسوية الودية أو (?:ال)?تحكيم[^<.]*?(?=\.)'), 'التسوية الودية'),
    (re.compile(r'الصلح أو (?:ال)?تحكيم'), 'الصلح'),
]


def ar2int(s):
    return int(''.join(str(AR.index(c)) for c in s))


def int2ar(n):
    return ''.join(AR[int(d)] for d in str(n))


def plain(h):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', h)).strip()


def region(t):
    i = t.find('id="contract-fulltext"')
    if i < 0:
        return None
    ends = [t.find(x, i) for x in ('id="related-contracts"', '<!--related-contracts:start-->',
                                   '<h2>نماذج مرتبطة', '<h2>عقود ذات صلة', '<h2>نماذج مشابهة')]
    ends = [e for e in ends if e > 0]
    return (i, min(ends) if ends else len(t))


def process(path):
    t = open(path, encoding='utf-8', errors='replace').read()
    r = region(t)
    if r is None or ARB not in t[r[0]:r[1]]:
        return None
    st, en = r
    body = t[st:en]
    has_marker = MARKER in t
    removed = renum = 0
    edits = []          # (start, end, new) in body coords
    gone = {}           # series -> removed sub-numbers (whole-paragraph removals)

    for p in P_RE.finditer(body):
        raw = p.group(0)
        if ARB not in raw:
            continue
        txt = plain(raw)
        if has_marker and COURTS_RE.search(txt):
            nm = NUM_RE.match(txt)
            if nm:
                gone.setdefault(nm.group(1), []).append(ar2int(nm.group(2)))
            s, e = p.start(), p.end()
            if body[e:e + 1] == '\n':
                e += 1
            edits.append((s, e, ''))
            removed += 1
            continue
        new = raw
        for rx, rep in RULES:
            new = rx.sub(rep, new)
        if new != raw:
            edits.append((p.start(), p.end(), new))
            removed += 1

    # حذف حاويات art الفاضية الناتجة عن الحذف الكامل
    if has_marker:
        for m in list(re.finditer(r'<div class="art"[^>]*>\s*</div>\s*', body)):
            edits.append((m.start(), m.end(), ''))

    for s, e, new in sorted(edits, reverse=True):
        body = body[:s] + new + body[e:]

    # قفل فراغ الترقيم بعد الحذف الكامل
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
                renum += 1
        for a, b, np_ in reversed(subs):
            body = body[:a] + np_ + body[b:]

    newt = t[:st] + body + t[en:]
    left = body.count(ARB)
    return {'text': newt, 'removed': removed, 'renum': renum, 'left': left,
            'marker': has_marker, 'changed': newt != t}


def main():
    mode = 'dry'
    for m in ('--dry', '--write', '--check'):
        if m in sys.argv:
            mode = m.strip('-')
    pages = 0
    tot = {'removed': 0, 'renum': 0, 'left': 0}
    leftovers = []
    only = [a for a in sys.argv[1:] if a.endswith('.html')]
    files = ([os.path.join(ROOT, a) for a in only] if only
             else sorted(glob.glob(os.path.join(ROOT, '*.html'))))
    for f in files:
        if os.path.basename(f) in EXCLUDE:
            continue
        r = process(f)
        if r is None:
            continue
        pages += 1
        tot['removed'] += r['removed']
        tot['renum'] += r['renum']
        tot['left'] += r['left']
        if r['left']:
            leftovers.append((os.path.basename(f), r['left']))
        if mode == 'write' and r['changed']:
            open(f, 'w', encoding='utf-8').write(r['text'])
    print('صفحات فيها «تحكيم» جوه المتن: %d | فقرات اتعدلت: %d | ترقيم اتقفل: %d | «تحكيم» فاضل: %d'
          % (pages, tot['removed'], tot['renum'], tot['left']))
    for b, n in leftovers:
        print('  فاضل:', b, n)
    if mode == 'check':
        return 1 if tot['left'] else 0
    return 0


if __name__ == '__main__':
    sys.exit(main())
