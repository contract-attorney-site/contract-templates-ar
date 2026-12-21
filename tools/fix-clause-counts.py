#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مطابقة رقم البنود فى العنوان والنصوص بعدد البنود الفعلى فى الصفحة.

العدد بيتحسب من الصفحة نفسها (عناوين «البند …» جوه #contract-fulltext)،
مش من أى مصدر خارجى. كل ذكر للعدد («(١٥ بند)» · «١٥ بندًا» · «15 بندًا»)
بيتطابق مع العدد الفعلى، وبنفس شكل الأرقام اللى كان مكتوب بيها.

    python3 tools/fix-clause-counts.py --dry | --write
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = ['fixed-term-employment.html', 'full-time.html', 'angel-investor.html',
         'legal-fees-contract.html', 'agency-contract.html', 'free-work.html']
AR = '٠١٢٣٤٥٦٧٨٩'


def ar(n):
    return ''.join(AR[int(d)] for d in str(n))


def count_clauses(t):
    i = t.find('id="contract-fulltext"')
    if i < 0:
        return 0
    seg = t[i:]
    n = 0
    for m in re.finditer(r'<h3[^>]*>(.*?)</h3>', seg, re.S):
        p = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', m.group(1))).strip()
        if re.match(r'^(البند\s|[٠-٩]+\s*[\.\-])', p):
            n += 1
    return n


def main():
    mode = 'dry'
    for m in ('--dry', '--write'):
        if m in sys.argv:
            mode = m.strip('-')
    for f in FILES:
        path = os.path.join(ROOT, f)
        t = open(path, encoding='utf-8', errors='replace').read()
        actual = count_clauses(t)
        changes = []

        def rep(m):
            raw = m.group(1)
            tail = m.group(2)
            cur = int(raw.translate(str.maketrans(AR, '0123456789')))
            if cur == actual:
                return m.group(0)
            new = ar(actual) if raw[0] in AR else str(actual)
            changes.append((m.group(0), new + tail))
            return new + tail

        newt = re.sub(r'([٠-٩]+|\d+)(\s*بند(?:ًا|اً)?(?![ا-ي]))', rep, t)
        print('##', f, '| البنود الفعلية:', actual, '| تعديلات:', len(changes))
        for a, b in changes:
            print('   ', a, '->', b)
        if mode == 'write' and newt != t:
            open(path, 'w', encoding='utf-8').write(newt)
    return 0


if __name__ == '__main__':
    sys.exit(main())
