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


def div_close(t, i):
    j = t.rfind('<div', 0, i)
    depth = 0
    for m in re.finditer(r'<div\b|</div>', t[j:]):
        depth += 1 if m.group(0) == '<div' else -1
        if depth == 0:
            return j + m.start()
    return -1


CL = re.compile(r'<(h[2-4]|p)\b[^>]*id="clause-[0-9]+"[^>]*>.*?</\1>', re.S)


def close_offenders():
    """صفحات #contract-fulltext بيقفل فيها قبل آخر بند — عيب تركيب حقيقى."""
    import glob as _glob
    out = []
    for f in sorted(_glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True)):
        t = open(f, encoding='utf-8', errors='replace').read()
        ft = t.find('id="contract-fulltext"')
        if ft < 0:
            continue
        c = div_close(t, ft)
        last = None
        for m in CL.finditer(t, ft):
            last = m.end()
        if c < 0 or (last and last > c):
            out.append(os.path.relpath(f, ROOT).replace(os.sep, '/'))
    return out


def main():
    rows = [l for l in subprocess.run(['git', '-C', ROOT, 'status', '--porcelain'],
                                      capture_output=True, text=True).stdout.splitlines()
            if l.endswith('.html')]
    # الصفحات المحذوفة مش موجودة على الديسك: تتخطى بدل ما الفحص يقع بـFileNotFoundError
    changed = [l[3:] for l in rows
               if not l.startswith('D') and os.path.exists(os.path.join(ROOT, l[3:]))]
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
    # بوابة مطلقة: أى صفحة #contract-fulltext بيقفل فيها قبل آخر بند = فشل،
    # حتى لو العيب قديم ومش من تعديلنا. القايمة فيها العيوب القديمة المعروفة بس.
    allow_path = os.path.join(ROOT, 'tools', 'html-close-allowlist.txt')
    allow = set()
    if os.path.exists(allow_path):
        allow = {l.strip() for l in open(allow_path, encoding='utf-8') if l.strip() and not l.startswith('#')}
    off = close_offenders()
    new_off = [f for f in off if f not in allow]
    known = [f for f in off if f in allow]
    print('صفحات متغيّرة: %d | صفحات بخطأ تركيب جديد: %d | fulltext بيقفل بدرى: %d (منهم %d قديم مسجّل)'
          % (len(changed), len(worse), len(off), len(known)))
    for f in new_off[:10]:
        print('   FULLTEXT-CLOSE', f)
    if new_off:
        worse.append(('fulltext-close', 0, len(new_off), new_off[:3]))
    for w in worse[:10]:
        print('  ', w[0], 'قبل:', w[1], 'بعد:', w[2], w[3])
    if worse:
        print('FAIL: فيه خطأ تركيب HTML جديد مقابل %s' % BASE)
        return 1
    print('OK: صفر خطأ تركيب جديد مقابل %s' % BASE)
    return 0


if __name__ == '__main__':
    sys.exit(main())
