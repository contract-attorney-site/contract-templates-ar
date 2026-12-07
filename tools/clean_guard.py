#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""خطوة التنضيف: تشيل أي حارس طباعة/نسخ من أي صفحة قبل الدفع."""
import re, sys, glob

PAT = [
    (r'\s*[.#a-zA-Z0-9_\-\[\]="\' >,:()]*\{[^{}]*user-select\s*:\s*none[^{}]*\}', ''),
    (r'\s*[.#a-zA-Z0-9_\-\[\]="\' >,:()]*\{[^{}]*pointer-events\s*:\s*none[^{}]*\}', ''),
    (r'\s*<[^>]*(id|class)="[^"]*(print-protect|blur-protect|read-guard)[^"]*"[^>]*>', ''),
    (r'\s*oncontextmenu\s*=\s*"[^"]*"', ''),
    (r'\s*oncopy\s*=\s*"[^"]*"', ''),
    (r'\s*oncut\s*=\s*"[^"]*"', ''),
    (r'\s*onselectstart\s*=\s*"[^"]*"', ''),
]

def clean(path):
    s = open(path, encoding='utf-8').read()
    o = s
    for pat, rep in PAT:
        s = re.sub(pat, rep, s, flags=re.I)
    if s != o:
        open(path, 'w', encoding='utf-8').write(s)
        return True
    return False

if __name__ == '__main__':
    files = sys.argv[1:] or [p for p in glob.glob('**/*.html', recursive=True)
                             if not p.startswith(('en/', 'build/', 'baseline/'))]
    n = 0
    for f in files:
        if clean(f):
            n += 1
    print('خطوة التنضيف: %d صفحة اتنضفت من %d' % (n, len(files)))
