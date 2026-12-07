#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يصلح JSON-LD: فواصل زايدة، ويضيف offers لكل Product (المتجر مجاني)."""
import re, json, glob, sys

BLOCK = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)', re.S)
OFFER = {"@type": "Offer", "price": "0", "priceCurrency": "EGP",
         "availability": "https://schema.org/InStock"}

def clean(raw):
    return re.sub(r',\s*}', ' }', raw)

def add_offers(node, changed):
    if isinstance(node, dict):
        if node.get('@type') == 'Product' and 'offers' not in node:
            o = dict(OFFER); o['url'] = node.get('url', '')
            node['offers'] = o; changed[0] += 1
        for v in node.values():
            add_offers(v, changed)
    elif isinstance(node, list):
        for v in node:
            add_offers(v, changed)

fixed = prods = 0
for p in sorted(glob.glob('*.html') + glob.glob('*/*.html')):
    s = open(p, encoding='utf-8').read(); o = s
    def repl(m):
        global fixed, prods
        raw = m.group(2)
        was_ok = True
        try:
            data = json.loads(raw)
        except Exception:
            was_ok = False
            try:
                data = json.loads(clean(raw))
            except Exception as e:
                print('UNFIXABLE', p, e, file=sys.stderr); return m.group(0)
            fixed += 1
        ch = [0]; add_offers(data, ch)
        prods += ch[0]
        if was_ok and ch[0] == 0:
            return m.group(0)
        return m.group(1) + json.dumps(data, ensure_ascii=False) + m.group(3)
    s = BLOCK.sub(repl, s)
    if s != o:
        open(p, 'w', encoding='utf-8').write(s)
print('ld+json fixed blocks', fixed, 'offers added', prods)
