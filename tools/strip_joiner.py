#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يشيل حرف الوصل غير المرئي U+2060 من كل صفحات الموقع. آمن لو الحرف مش موجود."""
import glob, os

JOINER = '\u2060'


def main():
    total = 0
    for path in sorted(glob.glob('*.html') + glob.glob('en/*.html') + glob.glob('*/*.html')):
        if path.startswith(('assets/', 'files/')):
            continue
        s = open(path, encoding='utf-8').read()
        n = s.count(JOINER)
        if not n:
            continue
        open(path, 'w', encoding='utf-8').write(s.replace(JOINER, ''))
        total += n
        print('%-44s -%d' % (path, n))
    print('total removed: %d' % total)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
