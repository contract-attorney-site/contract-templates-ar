#!/usr/bin/env python3
"""بوابة تركيب HTML: كل صفحة اتغيّرت لازم تكون **مساوية أو أحسن** من نسختها فى main.

    python3 tools/check-html-parse.py            # يقارن مع origin/main
    python3 tools/check-html-parse.py <base-ref> # مرجع تانى

مش فحص مطلق: صفحات الموقع القديمة فيها أخطاء أصلاً، فالمقياس هو **صفر خطأ جديد**.
"""
import os, re, sys, subprocess
from lxml import etree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else 'origin/main'


def errors_of(text):
    parser = etree.HTMLParser(recover=True)
    out = []
    try:
        etree.fromstring(text.encode('utf-8'), parser)
    except Exception as e:
        out.append(str(e)[:80])
    for e in parser.error_log:
        msg = e.message
        if 'Unexpected end tag' in msg or 'Opening and ending tag mismatch' in msg or 'unclosed' in msg.lower():
            out.append('%s @%d' % (msg[:90], e.line))
    return out


def main():
    changed = [l[3:] for l in subprocess.run(['git', '-C', ROOT, 'status', '--porcelain'],
                                             capture_output=True, text=True).stdout.splitlines()
               if l.endswith('.html')]
    if not changed:
        print('مفيش صفحات متغيّرة — البوابة مالهاش شغل')
        return 0
    worse = []
    for f in changed:
        old = subprocess.run(['git', '-C', ROOT, 'show', '%s:%s' % (BASE, f)],
                             capture_output=True, text=True).stdout
        new = open(os.path.join(ROOT, f), encoding='utf-8', errors='replace').read()
        eo, en = errors_of(old), errors_of(new)
        if len(en) > len(eo):
            worse.append((f, len(eo), len(en), en[:2]))
    print('صفحات متغيّرة: %d | صفحات بخطأ تركيب جديد: %d' % (len(changed), len(worse)))
    for w in worse[:10]:
        print('  ', w[0], 'قبل:', w[1], 'بعد:', w[2], w[3])
    if worse:
        print('FAIL: فيه خطأ تركيب HTML جديد مقابل %s' % BASE)
        return 1
    print('OK: صفر خطأ تركيب جديد مقابل %s' % BASE)
    return 0


if __name__ == '__main__':
    sys.exit(main())
