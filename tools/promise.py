#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مصدر واحد لجملة الوعد. أي صيغة أو تكرار يُطوى إلى CANON."""
import re, glob, os, sys

os.chdir('/tmp/live4')
CANON = 'نماذج بصيغة Word قابلة للتعديل'

# الطي فقط: لا استبدال لصيغ أخرى (كلها صفر فعلًا، والاستبدال يكسر نحو الجملة)
VARIANTS = []


def normalize(s):
    changed = 0
    for _ in range(6):
        before = s
        for v in VARIANTS:
            if v != CANON and v in s:
                s = s.replace(v, CANON)
        # طي أي تكرار للجملة نفسها بفاصلة أو بمسافة
        s = re.sub(re.escape(CANON) + r'\s*[،,]\s*' + re.escape(CANON), CANON, s)
        s = re.sub(re.escape(CANON) + r'\s+' + re.escape(CANON), CANON, s)
        s = re.sub(r'(قابلة للتعديل)\s*[،,]\s*\1', r'\1', s)
        s = re.sub(r'(قابلة للتعديل)\s+\1', r'\1', s)
        if s == before:
            break
        changed += 1
    return s, changed


def main(write=False):
    pages = 0
    dup_before = 0
    for f in glob.glob('**/*.html', recursive=True):
        if f.startswith(('tools/', 'src/')):
            continue
        s0 = open(f, encoding='utf-8', errors='ignore').read()
        if CANON not in s0:
            continue
        if re.search(re.escape(CANON) + r'\s*[،,]\s*' + re.escape(CANON), s0):
            dup_before += 1
        s, ch = normalize(s0)
        if s != s0:
            pages += 1
            if write:
                open(f, 'w', encoding='utf-8').write(s)
    print({'pages_with_dup_before': dup_before, 'pages_changed': pages, 'written': write})


if __name__ == '__main__':
    main('--write' in sys.argv)
