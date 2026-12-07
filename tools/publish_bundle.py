#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""حزمة النشر: كل اللي هيتنشر من main لآخر كوميت + فحص إن مفيش خطوة يدوية بعد الدفع."""
import subprocess, os, collections, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = sys.argv[1] if len(sys.argv) > 1 else 'origin/main'


def sh(*a):
    return subprocess.run(a, cwd=ROOT, capture_output=True, text=True).stdout


def main():
    if not sh('git', 'rev-parse', '--verify', BASE).strip():
        BASE2 = 'main'
    else:
        BASE2 = BASE
    files = [l for l in sh('git', 'diff', '--name-only', '%s..HEAD' % BASE2).split('\n') if l]
    if not files:
        print('مفيش فرق عن %s' % BASE2); return
    size = 0
    by_dir = collections.Counter()
    for f in files:
        p = os.path.join(ROOT, f)
        if os.path.exists(p):
            size += os.path.getsize(p)
        by_dir[f.split('/')[0] if '/' in f else '(جذر الموقع)'] += 1
    commits = sh('git', 'rev-list', '--count', '%s..HEAD' % BASE2).strip()
    print('كوميتات مستنية: %s | ملفات متغيرة: %d | حجمها: %.1f ميجا' % (commits, len(files), size / 1048576))
    for d, n in by_dir.most_common():
        print('  %-22s %d ملف' % (d, n))
    # فحص: مفيش ملف محتاج توليد بعد الدفع
    checks = []
    gen_missing = []
    import re, glob
    for f in files:
        if not f.endswith('.html'):
            continue
        h = open(os.path.join(ROOT, f), encoding='utf-8').read()
        m = re.search(r'og:image["\'][^>]*?content=["\']([^"\']+)', h)
        if m:
            rel = m.group(1).replace('https://arabiccontracts.com/', '').lstrip('/').split('?')[0]
            if not os.path.exists(os.path.join(ROOT, rel)):
                gen_missing.append((f, rel))
    checks.append(('كل صور og المشارة موجودة', not gen_missing, gen_missing[:3]))
    # ملفات مرجعية أساسية
    for need in ('index.html', 'catalog.html', 'sitemap.xml', '404.html'):
        checks.append(('%s موجود' % need, os.path.exists(os.path.join(ROOT, need)), ''))
    # مفيش مسار مطلق بيشاور على ملف مش موجود
    broken = []
    for f in files:
        if not f.endswith('.html'):
            continue
        h = open(os.path.join(ROOT, f), encoding='utf-8').read()
        for m in re.finditer(r'href="(/[^"#?]+)"', h):
            p = m.group(1).lstrip('/')
            if p and not os.path.exists(os.path.join(ROOT, p)) and not os.path.exists(os.path.join(ROOT, p + '.html')) and not os.path.exists(os.path.join(ROOT, p, 'index.html')):
                broken.append((f, m.group(1)))
    checks.append(('مفيش لينك داخلي مكسور', len(broken) == 0, broken[:3]))
    print('--- فحص قبل الدفع ---')
    ok = True
    for name, passed, detail in checks:
        print(('  OK  ' if passed else '  FAIL') + ' ' + name + ('' if passed else ' :: %s' % (detail,)))
        ok = ok and passed
    print('النتيجة: %s' % ('جاهزة للدفع بأمر واحد' if ok else 'فيه حاجة محتاجة تصلح قبل الدفع'))
    open('/tmp/publish_bundle.txt', 'w').write('\n'.join(['%s\t%d\t%.1f' % (BASE2, len(files), size / 1048576)]))
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
