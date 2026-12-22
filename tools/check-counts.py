#!/usr/bin/env python3
"""Gate: every category number shown on the site must match the catalog data.

Source of truth = the catalog pages (catalog.html, catalog-2..21.html).
Each card carries data-i (unique slug) and data-cat (its category).

Checks
  1. every <a href="/namadhij/<cat>/"> in index.html that shows a number must
     equal the number of unique catalog cards whose data-cat maps to <cat>;
  2. the total shown in the home chip (الكل (N)) and in .libcount must equal
     the number of unique cards;
  3. a category with no catalog cards must not show a number at all.

Exit 1 with a readable diff when anything is off.
"""
import re
import sys
import glob
import os
import collections

AR_DIGITS = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# namadhij folder -> catalog data-cat value
CAT_MAP = {
    'work': None,
    'property': None,
    'commercial': None,
    'personal': None,
    'rental': 'عقارات وإيجارات',
    'employment': 'عمل وتوظيف',
    'powers-of-attorney': 'توثيق ووكالات وإقرارات',
    'requests-certificates': 'طلبات ومعاينات وإفادات',
    'wages-leave': 'أجور وإجازات وجزاءات',
    'companies-trade': 'شركات وتجارة',
    'sale-gifts': 'بيع وهبات',
    'mortgage-guarantee': 'رهن وضمان وتمويل',
    'services-consulting': 'خدمات واستشارات',
    'contracting': 'مقاولات وإنشاءات',
    'insurance-travel-training': 'تأمين وسفر وتدريب',
    'custody-notices': 'عهد وإخطارات وتسويات',
    'admin-minutes-tech': 'إدارة ومحاضر وتقنية',
    'employee-file': 'ملف الموظف ولوائحه',
    'wills-estates': 'وصايا وتركات',
    'thanks-congrats': 'خطابات الشكر والتهنئة',
    # categories with no catalog cards: no number may be shown
    'resignation': None,
    'partnership': None,
}


def catalog_cards():
    cards = {}
    files = sorted(glob.glob(os.path.join(ROOT, 'catalog*.html')))
    for f in files:
        s = open(f, encoding='utf-8', errors='ignore').read()
        for m in re.finditer(r'<article class="card"[^>]*>', s):
            tag = m.group(0)
            slug = re.search(r'data-i="([^"]+)"', tag)
            cat = re.search(r'data-cat="([^"]+)"', tag)
            if slug:
                cards[slug.group(1)] = cat.group(1) if cat else ''
    return cards


def main():
    cards = catalog_cards()
    if not cards:
        print('check-counts: no catalog cards found', file=sys.stderr)
        return 1
    per_cat = collections.Counter(cards.values())
    total = len(cards)
    errors = []

    home = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()

    # 1. per-category numbers in the nav
    for m in re.finditer(r'<a href="/namadhij/([a-z-]+)/"><b>([^<]+)</b>(?:<span>(\d+)</span>)?</a>', home):
        folder, name, shown = m.group(1), m.group(2), m.group(3)
        if folder not in CAT_MAP:
            errors.append('unknown category folder in nav: %s' % folder)
            continue
        data_cat = CAT_MAP[folder]
        real = per_cat.get(data_cat, 0) if data_cat else 0
        if data_cat is None:
            if shown is not None:
                errors.append('%s (%s): shows %s but has no catalog cards' % (folder, name, shown))
            continue
        if shown is None:
            errors.append('%s (%s): no number shown, expected %d' % (folder, name, real))
        elif int(shown) != real:
            errors.append('%s (%s): shows %s, catalog has %d' % (folder, name, shown, real))

    # 1b. the category count shown to the reader must equal the categories shown
    shown_cats = len(re.findall(r'<a href="/namadhij/[a-z-]+/"><b>', home))
    for pat, label in ((r'<span>(\d+) تصنيفًا</span>', 'hero facts line'),
                       (r'<summary>كل الـ(\d+) تصنيفًا</summary>', 'category nav summary')):
        for m in re.finditer(pat, home):
            n = int(m.group(1).translate(AR_DIGITS))
            if n != shown_cats:
                errors.append('%s shows %d categories, the nav shows %d' % (label, n, shown_cats))

    # 1c. chips must be the same categories with the same numbers, and the total
    #     must equal the catalog cards and the rows of catalog-index.json
    idx_path = os.path.join(ROOT, 'catalog-index.json')
    if os.path.exists(idx_path):
        import json as _json
        idx = _json.load(open(idx_path, encoding='utf-8'))
        if len(idx) != total:
            errors.append('catalog-index.json has %d rows, catalog has %d cards' % (len(idx), total))
        idx_per = collections.Counter(r[7] for r in idx)
        for cat, n in idx_per.items():
            if per_cat.get(cat, 0) != n:
                errors.append('catalog-index "%s" = %d, catalog cards = %d' % (cat, n, per_cat.get(cat, 0)))
    chips = re.findall(r'<button class="chip[^"]*" data-c="([^"]+)">([^<]*)</button>', home)
    for c, label in chips:
        mnum = re.search(r'\((\d+)\)', label)
        if not mnum:
            continue
        n = int(mnum.group(1))
        if c == 'الكل':
            if n != total:
                errors.append('chip "الكل (%d)" but catalog has %d cards' % (n, total))
            continue
        if per_cat.get(c, 0) != n:
            errors.append('chip "%s" shows %d, catalog has %d' % (c, n, per_cat.get(c, 0)))
    shown_cats_chips = {c for c, _ in chips if c != 'الكل'}
    if len(shown_cats_chips) != len(per_cat):
        errors.append('chips show %d categories, catalog has %d' % (len(shown_cats_chips), len(per_cat)))

    # 2. totals
    for m in re.finditer(r'الكل \((\d+)\)', home):
        if int(m.group(1)) != total:
            errors.append('home chip "الكل (%s)": catalog has %d' % (m.group(1), total))
    for m in re.finditer(r'class="libcount">\((\d+)\)', home):
        if int(m.group(1)) != total:
            errors.append('home .libcount (%s): catalog has %d' % (m.group(1), total))

    # 3. every data-cat value in the catalog must be a known category
    known = {v for v in CAT_MAP.values() if v}
    for cat in per_cat:
        if cat not in known:
            errors.append('catalog uses data-cat "%s" which no nav category maps to' % cat)

    if errors:
        print('check-counts: FAILED (%d)' % len(errors))
        for e in errors:
            print('  - ' + e)
        print('\ncatalog total = %d, categories = %d' % (total, len(per_cat)))
        return 1

    print('check-counts: OK — %d cards, %d categories, all shown numbers match' % (total, len(per_cat)))
    for cat, n in per_cat.most_common():
        print('  %-32s %d' % (cat, n))
    return 0


if __name__ == '__main__':
    sys.exit(main())
