#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""حزمة النشر: كل اللي هيتنشر من main لآخر كوميت + فحص إن مفيش خطوة يدوية بعد الدفع."""
import subprocess, os, collections, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = sys.argv[1] if len(sys.argv) > 1 else 'origin/main'


def sh(*a):
    return subprocess.run(a, cwd=ROOT, capture_output=True, text=True).stdout


def main():
    # المرجع البعيد لازم يتحدّث الأول. من غير fetch، origin/main بيبقى قديم، والأداة
    # بتقول «مفيش فرق» وفيه كوميتات مش مدفوعة. ولما origin/main مايكونش موجود، المقارنة
    # بـ main المحلي بتبقى بلا معنى (main المحلي = HEAD بعد الكوميت) — فبتطلع صفر دايمًا.
    sh('git', 'fetch', '--quiet', 'origin')
    if not sh('git', 'rev-parse', '--verify', BASE).strip():
        if sh('git', 'rev-parse', '--verify', 'origin/main').strip():
            BASE2 = 'origin/main'
            print('تحذير: %s مش موجود — بقارن بـ origin/main بعد fetch.' % BASE)
        else:
            BASE2 = 'main'
            print('تحذير: مفيش origin/main في الشجرة دي. المقارنة بـ main المحلي مش دليل على إن مفيش شغل مش مدفوع — استخدم push الأول أو حدّد مرجع.')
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

    # فحص صارم على كل صفحات الشجرة (مش المتغيّرة بس): تلويث نص العقد ممنوع
    def container_inner(h):
        i = h.find('id="contract-fulltext"')
        if i < 0:
            return None
        j = h.find('>', i) + 1
        depth = 1
        k = j
        while depth > 0 and k < len(h):
            nxt_open = h.find('<div', k)
            nxt_close = h.find('</div>', k)
            if nxt_close < 0:
                return h[j:]
            if nxt_open >= 0 and nxt_open < nxt_close:
                depth += 1
                k = nxt_open + 4
            else:
                depth -= 1
                k = nxt_close + 6
        return h[j:k]

    all_pages = [q for q in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True)
                 if '/.git/' not in q and '/tools/' not in q]
    rights_bad, heading_bad = [], []
    for q in all_pages:
        h = open(q, encoding='utf-8').read()
        if 'class="rights"' in h or 'يُمنع النسخ أو إعادة النشر' in h:
            rights_bad.append(os.path.relpath(q, ROOT))
        inner = container_inner(h)
        if inner and 'نص العقد الكامل' in inner:
            heading_bad.append(os.path.relpath(q, ROOT))
    checks.append(('صفر سطر حقوق في كل الصفحات (%d صفحة)' % len(all_pages), not rights_bad, rights_bad[:3]))
    checks.append(('صفر عنوان «نص العقد الكامل» جوه حاوية العقد', not heading_bad, heading_bad[:3]))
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
