#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Batch 4: 34 thin zero-impression pages under /legal/, /de/, /packs/, /books/."""
import os, re, json, glob, subprocess, sys, csv

SEL = json.loads(r'''[["de/sections/contracting.html", "de/index.html"], ["legal/brief/index.html", "legal/index.html"], ["books/coloring/coloring-animals.html", "books/index.html"], ["books/coloring/coloring-vehicles.html", "books/index.html"], ["books/coloring/coloring-dinosaurs.html", "books/index.html"], ["de/sections/property.html", "de/index.html"], ["de/sections/tech.html", "de/index.html"], ["books/index.html", "books/index.html"], ["books/coloring/index.html", "books/index.html"], ["de/sections/employment.html", "de/index.html"], ["packs/index.html", "packs/index.html"], ["packs/legal-notice.html", "packs/index.html"], ["legal/faq/index.html", "legal/index.html"], ["de/sections/companies.html", "de/index.html"], ["de/sections/trade.html", "de/index.html"], ["de/index.html", "de/index.html"], ["packs/checklists.html", "packs/index.html"], ["packs/guide-commercial-registration.html", "packs/index.html"], ["packs/guide-contract-documentation.html", "packs/index.html"], ["packs/guide-vat-registration.html", "packs/index.html"], ["de/sections/leases.html", "de/index.html"], ["legal/s-social-media-management-contract/index.html", "legal/index.html"], ["legal/t-cleaning/index.html", "legal/index.html"], ["legal/t-training/index.html", "legal/index.html"], ["legal/s-website-development-contract/index.html", "legal/index.html"], ["legal/s-brokerage-contracts/index.html", "legal/index.html"], ["legal/t-maintenance/index.html", "legal/index.html"], ["legal/s-supply-contracts/index.html", "legal/index.html"], ["legal/s-website-app-contracts/index.html", "legal/index.html"], ["legal/s-management-contracts/index.html", "legal/index.html"], ["legal/library/index.html", "legal/index.html"], ["legal/s-contracts-commercial/index.html", "legal/index.html"], ["legal/c-agreements/index.html", "legal/index.html"], ["legal/s-mou-companies/index.html", "legal/index.html"]]''')
def read(p): return open(p, encoding='utf-8', errors='surrogateescape').read()
def write(p, s): open(p, 'w', encoding='utf-8', errors='surrogateescape').write(s)

removals = []
for a, b in SEL:
    if os.path.exists(a):
        os.remove(a)
        removals.append((a, b))

m = {'/' + a: '/' + b for a, b in removals}
n = 0
for f in glob.glob('**/*.html', recursive=True):
    if f.startswith(('tools/', 'build/')):
        continue
    s = read(f); o = s
    for x, y in m.items():
        s = s.replace('href="%s"' % x, 'href="%s"' % y)
    if s != o:
        write(f, s); n += 1

# rebuild the redirect map, re-pointing stubs whose target we removed
rp = '.github/internal/guard/redirects.json'
red = json.load(open(rp, encoding='utf-8'))
fr = {}
for f in glob.glob('**/*.html', recursive=True):
    if f.startswith(('tools/', 'build/')):
        continue
    h = read(f)[:4000]
    if 'http-equiv="refresh"' not in h:
        continue
    mm = re.search(r'http-equiv="refresh" content="0;\s*url=([^"]+)"', h, re.I)
    if mm:
        t = mm.group(1).strip().replace('https://arabiccontracts.com', '')
        fr['/' + f] = t if t.startswith('/') else '/' + t
for k, v in list(fr.items()):
    if v in m:
        fr[k] = m[v]
red['file_redirects'] = fr
red['_count'] = len(fr) + len(red.get('path_redirects', {})) + len(red.get('host_redirects', {}))
json.dump(red, open(rp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for k, v in fr.items():
    src = k.lstrip('/')
    if not os.path.exists(src):
        continue
    s = read(src)
    if 'http-equiv="refresh"' not in s[:4000]:
        continue
    s2 = re.sub(r'(http-equiv="refresh" content="0;\s*url=)[^"]+', lambda mm: mm.group(1) + v, s, count=1)
    s2 = re.sub(r'(<link rel="canonical" href=")[^"]*(")', lambda mm: mm.group(1) + 'https://arabiccontracts.com' + v + mm.group(2), s2, count=1)
    if s2 != s:
        write(src, s2)

with open('/tmp/removals4.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['old_url', 'new_url'])
    for a, b in removals:
        w.writerow(['https://arabiccontracts.com/' + a, 'https://arabiccontracts.com/' + b])

subprocess.run([sys.executable, 'tools/sitemap.py'], check=False)
print('removed', len(removals), 'relinked', n)
