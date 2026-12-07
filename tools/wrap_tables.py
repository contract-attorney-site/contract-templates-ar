#!/usr/bin/env python3
"""يلفّ جداول النماذج في .ft-scroll عشان الكلمة العربية ماتتكسرش على الموبايل.

- يضيف CSS الخاص بـ .ft-scroll لو مش موجود.
- يلفّ أي <table class="ft-table"> مش ملفوف.
- مايغيّرش أي نص: بس div حوالين الجدول + قواعد CSS.
- آمن لو اتنفّذ أكتر من مرة.
"""
import re, sys, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSS = ('.ft-scroll{overflow-x:auto;-webkit-overflow-scrolling:touch;margin:10px 0 14px}\n'
       '.ft-scroll>table.ft-table{margin:0}\n'
       '@media(max-width:640px){.ft-scroll>table.ft-table{min-width:720px;table-layout:auto;'
       'word-break:normal;overflow-wrap:normal;white-space:normal}}\n')


def ensure_css(s):
    if '.ft-scroll{overflow-x:auto' in s:
        return s, False
    i = s.find('</style>')
    if i < 0:
        return s, False
    return s[:i] + CSS + s[i:], True


def wrap_tables(s):
    n = 0
    out = []
    pos = 0
    for m in re.finditer(r'<table\b[^>]*>[\s\S]*?</table>', s):
        pre = s[max(0, m.start() - 60):m.start()]
        if 'ft-scroll' in pre:
            continue
        out.append(s[pos:m.start()])
        out.append('<div class="ft-scroll">' + m.group(0) + '</div>')
        pos = m.end()
        n += 1
    out.append(s[pos:])
    return ''.join(out), n


def main(paths):
    total = 0
    for p in paths:
        full = p if os.path.isabs(p) else os.path.join(ROOT, p)
        s = open(full, encoding='utf-8').read()
        o = s
        s, css = ensure_css(s)
        s, n = wrap_tables(s)
        if s != o:
            open(full, 'w', encoding='utf-8').write(s)
        print('%-42s css=%-5s tables=%d' % (os.path.basename(p), css, n))
        total += n
    print('total tables wrapped:', total)


if __name__ == '__main__':
    main(sys.argv[1:])
