#!/usr/bin/env python3
"""مصدر واحد لرقم عدد النماذج على الموقع.

الرقم بيتحسب من كروت الكتالوج نفسها (data-i الفريد في catalog.html وcatalog-N.html)،
وبعدها بيتكتب في كل مكان بيعرض الرقم:
  - عنوان الكتالوج   <span id="catcount">(N)</span>
  - شريحة «الكل (N)» في الرئيسية وصفحات الكتالوج
  - <span class="libcount">(N)</span>
  - سطر «... من N» داخل #shown
  - فقرة الهيرو <p class="ac-count">…</p>

بيتشغّل بعد أي إضافة/حذف صفحات نماذج وقبل الدفع:  python3 tools/counts.py
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
DIGITS = r'[0-9\u0660-\u0669][0-9\u0660-\u0669,٬]*'


def to_int(s):
    return int(s.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')).replace(',', '').replace('٬', ''))


def catalog_total():
    slugs = set()
    pages = sorted(glob.glob(os.path.join(ROOT, 'catalog*.html')))
    for p in pages:
        s = open(p, encoding='utf-8').read()
        slugs.update(re.findall(r'data-i="([^"]+)"', s))
    return len(slugs), len(pages)


def main():
    total, npages = catalog_total()
    if total == 0:
        print('counts: no catalog cards found — aborting')
        return 1
    ar = str(total).translate(AR)

    main_pages = [os.path.join(ROOT, 'index.html')] + sorted(glob.glob(os.path.join(ROOT, 'catalog*.html')))
    names = {os.path.basename(p) for p in main_pages}
    other_pages = [p for p in glob.glob(os.path.join(ROOT, '*.html'))
                   if os.path.basename(p) not in names and not os.path.basename(p).startswith('_')]
    targets = main_pages + other_pages

    old_numbers = set()
    changed = []
    for p in targets:
        base = os.path.basename(p)
        s = open(p, encoding='utf-8').read()
        orig = s

        # 1) عنوان الكتالوج
        def cat(m):
            old_numbers.add(to_int(m.group(1)))
            return 'id="catcount">(%d)<' % total
        s = re.sub(r'id="catcount">\((' + DIGITS + r')\)<', cat, s)

        # 2) شريحة «الكل (N)» — الرئيسية وصفحات الكتالوج فقط
        if base == 'index.html' or base.startswith('catalog'):
            def allchip(m):
                old_numbers.add(to_int(m.group(1)))
                return 'الكل (%s)' % ar
            s = re.sub(r'الكل \((' + DIGITS + r')\)', allchip, s)

        # 3) libcount
        def lib(m):
            old_numbers.add(to_int(m.group(1)))
            return 'class="libcount">(%s)<' % ar
        s = re.sub(r'class="libcount">\((' + DIGITS + r')\)<', lib, s)

        # 4) «… من N» داخل #shown
        def shown(m):
            old_numbers.add(to_int(m.group(2)))
            return m.group(1) + 'من ' + str(total)
        s = re.sub(r'(id="shown"[^>]*>)(?:[^<]*?)من (' + DIGITS + r')', shown, s)

        # 5) فقرة الهيرو
        def herocount(m):
            if m.group(1):
                old_numbers.add(to_int(m.group(1)))
            return '<p class="ac-count">%s نموذج مجاني — تحميل فوري بدون تسجيل</p>' % ar
        s = re.sub(r'<p class="ac-count">\s*(?:(' + DIGITS + r')[^<]*)?</p>', herocount, s)

        if s != orig:
            open(p, 'w', encoding='utf-8').write(s)
            changed.append(os.path.relpath(p, ROOT))

    old = sorted(n for n in old_numbers if n != total)
    print('counts: catalog cards = %d (in %d catalog pages)' % (total, npages))
    print('counts: previous number(s) seen = %s' % (', '.join(map(str, old)) or '—'))
    print('counts: files updated = %d' % len(changed))
    for f in changed:
        print('  ·', f)
    return 0


if __name__ == '__main__':
    sys.exit(main())
