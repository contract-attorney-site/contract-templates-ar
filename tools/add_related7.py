#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import re, os, sys
sys.path.insert(0, '/tmp/live4/tools')
os.chdir('/tmp/live4')
import build_sitemap as bs

REL = {
 'construction-supervision-contract': ['contracting-contract', 'engineering-consultancy-contract'],
 'contracting-contract': ['construction-supervision-contract', 'engineering-consultancy-contract'],
 'engineering-consultancy-contract': ['contracting-contract', 'construction-supervision-contract'],
 'land-lease': ['property-partition-contract', 'property-management-contract'],
 'operation-maintenance-contract': ['property-management-contract', 'maintenance-contract'],
 'property-management-contract': ['operation-maintenance-contract', 'land-lease'],
 'property-partition-contract': ['land-lease', 'property-sale-contract'],
}


def title_of(slug):
    p = slug + '.html'
    if not os.path.exists(p):
        return slug
    h = re.search(r'<h1[^>]*>(.*?)</h1>', open(p, encoding='utf-8').read(), re.S)
    return re.sub('<[^>]+>', '', h.group(1)).strip() if h else slug


for slug, rel in REL.items():
    p = slug + '.html'
    s = open(p, encoding='utf-8').read()
    if 'class="related"' in s:
        print(slug, 'عنده related')
        continue
    items = ''.join('<li><a href="/%s.html">%s</a></li>' % (r, title_of(r)) for r in rel if os.path.exists(r + '.html'))
    if not items:
        print(slug, 'مفيش أهداف')
        continue
    blk = '<section class="related"><h2>نماذج ذات صلة</h2><ul class="clauses">%s</ul></section>\n' % items
    i = s.find('<div id="contract-fulltext"')
    s = s[:i] + blk + s[i:]
    open(p, 'w', encoding='utf-8').write(s)
    n = len(set(re.findall(r'href="/([a-z0-9\-]+)\.html"', s)))
    print('%-38s روابط داخلية %d' % (slug, n))
