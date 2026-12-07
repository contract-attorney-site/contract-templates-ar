#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""إصلاحات ميكانيكية دفعة واحدة: روابط مكسورة · عدّاد · hreflang · robots · soft-404."""
import re, os, glob, json, sys

ROOT = '/tmp/live4'
os.chdir(ROOT)
report = {}

# ---------- ١) روابط مكسورة ----------
fixed_links = 0
for f in ['request.html', 'thanks.html']:
    if not os.path.exists(f):
        continue
    s = open(f, encoding='utf-8').read()
    o = s
    s = s.replace('href="/about.html"', 'href="/contact/"')
    s = s.replace('href="/disclosure.html"', 'href="/disclaimer/"')
    s = s.replace("href='about.html'", 'href="/contact/"').replace("href='disclosure.html'", 'href="/disclaimer/"')
    if s != o:
        open(f, 'w', encoding='utf-8').write(s)
        fixed_links += 1
report['broken_links_pages'] = fixed_links

# ---------- ٣) عدّاد GoatCounter ----------
src = open('catalog.html', encoding='utf-8').read()
m = re.search(r'(<script[^>]*data-goatcounter[^>]*>\s*</script>)', src)
gc_tag = m.group(1) if m else '<script data-goatcounter="https://mashroo1.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>'
gc_added = []
for f in ['cleaning-services-contract.html', 'en/catalog.html', 'en/cleaning-services-contract.html',
          'en/legal-fees-contract.html', 'en/nda-mutual.html', 'nda.html', 'rent.html',
          'request.html', 'which-contract.html']:
    if not os.path.exists(f):
        continue
    s = open(f, encoding='utf-8').read()
    if 'goatcounter' in s:
        continue
    s = s.replace('</body>', gc_tag + '\n</body>', 1)
    open(f, 'w', encoding='utf-8').write(s)
    gc_added.append(f)
report['goatcounter_added'] = len(gc_added)

# ---------- ٤) hreflang ----------
EN_CAT = 'https://arabiccontracts.com/en/catalog.html'
AR_CAT = 'https://arabiccontracts.com/catalog.html'
s = open('catalog.html', encoding='utf-8').read()
s = re.sub(r'<link rel="alternate" hreflang="en" href="[^"]*">',
           '<link rel="alternate" hreflang="en" href="%s">' % EN_CAT, s)
s = re.sub(r'<link rel="alternate" hreflang="ar" href="[^"]*">',
           '<link rel="alternate" hreflang="ar" href="%s">' % AR_CAT, s)
s = re.sub(r'<link rel="alternate" hreflang="x-default" href="[^"]*">',
           '<link rel="alternate" hreflang="x-default" href="%s">' % AR_CAT, s)
open('catalog.html', 'w', encoding='utf-8').write(s)
s = open('en/catalog.html', encoding='utf-8').read()
if 'x-default' not in s:
    s = s.replace('<link rel="alternate" hreflang="ar" href="%s">' % AR_CAT,
                  '<link rel="alternate" hreflang="ar" href="%s">\n<link rel="alternate" hreflang="x-default" href="%s">' % (AR_CAT, AR_CAT))
    open('en/catalog.html', 'w', encoding='utf-8').write(s)
report['hreflang'] = 'catalog + en/catalog'

# ---------- ٥) noindex,nofollow → noindex,follow ----------
n_follow = 0
for f in glob.glob('**/*.html', recursive=True):
    if f.startswith(('tools/', 'src/', 'node_modules/')):
        continue
    s = open(f, encoding='utf-8', errors='ignore').read()
    if not re.search(r'noindex\s*,\s*nofollow', s):
        continue
    n2 = re.sub(r'noindex\s*,\s*nofollow', 'noindex,follow', s)
    if n2 != s:
        open(f, 'w', encoding='utf-8').write(n2)
        n_follow += 1
report['noindex_follow'] = n_follow

# ---------- ٧) soft-404 ----------
canon = {}
for f in glob.glob('*.html'):
    s = open(f, encoding='utf-8').read()
    mm = re.search(r'<link rel="canonical" href="https://arabiccontracts\.com/([a-z0-9\-]+)\.html"', s)
    if mm:
        canon[f[:-5]] = mm.group(1)


def pick(slug, keys):
    for k in keys:
        if k in canon and k != slug:
            return k
    for k in sorted(canon):
        if any(x in k for x in keys) and k != slug:
            return k
    return None


SOFT = {
    'c72-w14-business-sale': ['business-sale', 'business-sale-contract', 'sale-of-business'],
    'tpl-software-dev': ['software-development', 'software-development-contract'],
    'web-development': ['web-development-contract', 'website-development'],
}
soft_done = {}
for slug, keys in SOFT.items():
    tgt = pick(slug, keys)
    if not tgt:
        soft_done[slug] = 'مفيش هدف'
        continue
    stub = ('<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">'
            '<title>تحويل</title>'
            '<meta name="robots" content="noindex,follow">'
            '<link rel="canonical" href="https://arabiccontracts.com/%s.html">'
            '<meta http-equiv="refresh" content="0;url=/%s.html">'
            '</head><body><p>النموذج اتنقل: <a href="/%s.html">%s</a></p></body></html>'
            % (tgt, tgt, tgt, tgt))
    open(slug + '.html', 'w', encoding='utf-8').write(stub)
    soft_done[slug] = tgt
report['soft404_redirect'] = soft_done

DEL = ['letters-pack.html', 'resignation-letters-pack.html', 'm66-m01-employment-contract-review-pack.html']
deleted = []
for f in DEL:
    if os.path.exists(f):
        os.remove(f)
        deleted.append(f)
report['deleted'] = deleted

print(json.dumps(report, ensure_ascii=False, indent=1))
