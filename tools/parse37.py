#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import re, os, sys
sys.path.insert(0, '/tmp/live4/tools')
os.chdir('/tmp/live4')
import build_sitemap as bs

raw = open('/downloads/crawled37-3b9ae67f.txt', encoding='utf-8', errors='ignore').read()
urls = re.findall(r'(?:https?:)?//([a-z.]*arabiccontracts\.com)(/[^\s"\'<>]*)', raw)
cards = bs.catalog_slugs()
order = {s: i for i, s in enumerate(cards)}
rows = []
for host, path in urls:
    path = path.split('?')[0]
    p = path.strip('/')
    slug = p[:-5] if p.endswith('.html') else p
    rows.append((slug, host, order.get(slug), os.path.exists('files/%s.docx' % slug), os.path.exists(slug + '.html')))
rows = list(dict.fromkeys(rows))
inrepo = [r for r in rows if r[1] == 'arabiccontracts.com']
print('عدد', len(rows), '| الأساسي', len(inrepo), '| clauses', len(rows) - len(inrepo))
for r in sorted(inrepo, key=lambda r: (r[2] if r[2] is not None else 999, not r[3])):
    print('%-44s catalog:%-5s docx:%-5s page:%s' % (r[0], r[2], r[3], r[4]))
