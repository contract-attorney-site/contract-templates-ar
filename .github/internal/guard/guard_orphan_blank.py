#!/usr/bin/env python3
"""Guard: refuse a deploy when a contract clause ends on a dangling preposition + blank.

Usage:  python3 guard_orphan_blank.py <site-root>
Exit 0 = clean, 1 = violations (prints page + clause tail), 2 = usage error.

Rule (owner-approved class, from 0d62db1566 / 88206e11d3):
  a block inside #contract-fulltext that
    - starts with a clause number  (e.g. 9-2 or ٩-٢)
    - ends with a run of dots
    - whose last word before the dots is a preposition/measure that needs a unit after it
  is a truncated clause. Fix by restoring the unit, never by deleting the blank.

Deliberately NOT flagged: form fields ("والمقيم في ........", "بموجب ........",
"من ........ وحتى ........") because they do not start with a clause number.
"""
import os, re, sys, html

# حروف/وحدات زمنية بتحتاج وحدة بعدها. مقصورة على الزمن عن قصد:
# 'عن' و'على' و'إلى' و'في' و'بموجب' بيقفلوا فراغات تعبئة مشروعة في الخطابات
# (مثال: «نعتذر إليكم عن ......»)، فمش داخلين هنا. اتشالوا في 130.
UNIT = ['لا تقل عن', 'في مدة', 'بمدة', 'لمدة', 'مدة', 'خلال', 'بعد', 'قبل']
CLAUSE = re.compile(r'^[\s(]*[0-9\u0660-\u0669]{1,2}\s*[-\u2013]\s*[0-9\u0660-\u0669]{1,2}')
END = re.compile(r'([^\s.]{1,40})\s*\.{3,}\s*$')
BLOCK = re.compile(r'</(?:p|li|td|h2|h3|h4|div)>|<br\s*/?>', re.I)


def region(h):
    i = h.find('id="contract-fulltext"')
    if i < 0:
        return None
    seg = h[h.find('>', i) + 1:]
    j = seg.find('</main>')
    if j > 0:
        seg = seg[:j]
    return re.sub(r'<(script|style|svg)[^>]*>.*?</\1>', ' ', seg, flags=re.S | re.I)


def check_file(path):
    try:
        h = open(path, encoding='utf-8', errors='replace').read()
    except OSError:
        return []
    seg = region(h)
    if seg is None:
        return []
    bad = []
    for block in BLOCK.split(seg):
        if not block:
            continue
        t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', block))).strip()
        if len(t) < 20 or not CLAUSE.match(t):
            continue
        m = END.search(t)
        if not m:
            continue
        # آخر جزء قبل النقط، بمسافة تسمح بالوحدات المركبة زى «لا تقل عن»
        prev = re.sub(r'[.\s]+$', '', t)
        if any(prev.endswith(u) for u in UNIT):
            bad.append(t[-140:])
    return bad


def load_baseline():
    import json, os
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'known-issues.json')
    if not os.path.exists(p):
        return set(), set()
    d = json.load(open(p, encoding='utf-8'))
    awaiting = set((x['page'], x['text']) for x in d.get('cut_clause', []))
    accepted = set((x['page'], x['text']) for x in d.get('accepted_placeholders', []))
    return awaiting, accepted


def main():
    if len(sys.argv) != 2:
        print('usage: guard_orphan_blank.py <site-root>', file=sys.stderr)
        return 2
    root = sys.argv[1]
    awaiting, accepted = load_baseline()
    hits = 0
    new = 0
    for dirpath, _, files in os.walk(root):
        for f in files:
            if not f.endswith('.html'):
                continue
            p = os.path.join(dirpath, f)
            rel = os.path.relpath(p, root)
            for t in check_file(p):
                hits += 1
                if (rel, t) in accepted:
                    print('ACCEPTED (blank also in the Word file)  %s :: %s' % (rel, t))
                elif (rel, t) in awaiting:
                    print('KNOWN/awaiting owner  %s :: %s' % (rel, t))
                else:
                    new += 1
                    print('NEW TRUNCATED %s :: %s' % (rel, t))
    print('truncated-clause violations: %d (new: %d, known: %d)' % (hits, new, hits - new), file=sys.stderr)
    return 1 if new else 0


if __name__ == '__main__':
    sys.exit(main())
