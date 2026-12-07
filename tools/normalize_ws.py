#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يوحّد الأسطر الفاضية المتكررة (٣ أو أكتر) لسطرين. مفيش أي تغيير مرئي، والهدف إن
إعادة البناء تطلّع نفس البايتات بالظبط بدل ما تضيف سطر فاضي كل مرة."""
import glob, re

RE = re.compile(r'\n{3,}')


def main():
    total = 0
    for path in sorted(glob.glob('*.html') + glob.glob('en/*.html')):
        s = open(path, encoding='utf-8').read()
        out = RE.sub('\n\n', s)
        if out != s:
            open(path, 'w', encoding='utf-8').write(out)
            total += 1
    print('normalised pages: %d' % total)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
