#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""توكن الـ?v= لملفات CSS = أول ٨ حروف من sha256 الملف.

كل مرة الـCSS يتغيّر، التوكن بيتغيّر لوحده، فالـCDN والمتصفح بيجيبوا النسخة
الجديدة من غير ما حد يفتكر يزوّد رقم.

    python3 tools/refresh_css_hashes.py          # يعرض اللي هيتغير
    python3 tools/refresh_css_hashes.py --apply  # يكتب
"""
import hashlib
import os
import re
import sys
import glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = ('tools/', 'incoming/', 'templates/', 'src/')

PAT = re.compile(r'(assets/([A-Za-z0-9._-]+\.css))\?v=([A-Za-z0-9._-]*)')


def sha8(path):
    with open(path, 'rb') as fh:
        return hashlib.sha256(fh.read()).hexdigest()[:8]


def main():
    apply = '--apply' in sys.argv
    hashes = {}
    for css in glob.glob(os.path.join(ROOT, 'assets', '*.css')):
        hashes[os.path.basename(css)] = sha8(css)

    files = []
    for f in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True):
        rel = os.path.relpath(f, ROOT).replace(os.sep, '/')
        if rel.startswith(SKIP_DIRS):
            continue
        files.append((f, rel))

    changed = {}
    for f, rel in files:
        src = open(f, encoding='utf-8').read()
        out = src

        def rep(m):
            name = m.group(2)
            new = hashes.get(name)
            if not new:
                return m.group(0)
            return '%s?v=%s' % (m.group(1), new)

        out = PAT.sub(rep, out)
        if out != src:
            changed[rel] = len(PAT.findall(src))
            if apply:
                open(f, 'w', encoding='utf-8').write(out)

    print('ملفات CSS:', len(hashes))
    for k in sorted(hashes):
        print('  %-28s %s' % (k, hashes[k]))
    print('صفحات هتتغير: %d' % len(changed))
    if not apply and changed:
        for rel in sorted(changed)[:10]:
            print('   ', rel)
        print('(تشغيل بدون --apply: مفيش كتابة)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
