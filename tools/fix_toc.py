#!/usr/bin/env python3
"""Rebuild the 'بنود العقد' index (ul.clauses) from the page's own البند headings."""
import re, sys, os

def topic(h):
    parts = re.split(r'[◆•:|\u2022]', h)
    return re.sub(r'<[^>]+>', '', parts[-1]).strip()

def fix(path):
    s = open(path, encoding='utf-8').read()
    m = re.search(r'(<ul[^>]*class="[^"]*clauses[^"]*"[^>]*>)(.*?)(</ul>)', s, re.S)
    if not m:
        print('no clauses list in', path); return False
    heads = [re.sub('<[^>]+>', '', x).strip()
             for x in re.findall(r'<h3[^>]*>(.*?)</h3>', s, re.S)]
    items = [topic(h) for h in heads if h.startswith('البند ')]
    if not items:
        print('no section headings in', path); return False
    inner = ''.join('<li>%s</li>' % t for t in items)
    s = s[:m.start(2)] + inner + s[m.end(2):]
    open(path, 'w', encoding='utf-8').write(s)
    print('%s: %d بنود' % (path, len(items)))
    return True

for p in sys.argv[1:]:
    if os.path.exists(p):
        fix(p)
    else:
        print('skip (missing):', p)
