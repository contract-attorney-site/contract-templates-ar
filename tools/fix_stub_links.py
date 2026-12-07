#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json, glob, re, os, difflib

os.chdir('/tmp/live4')
d = json.load(open('/tmp/delete354.json'))
stubs = set(d['placeholders'] + d['product_no_docx'] + ['apartment.html', 'employment-contract.html'])
live = [f for f in glob.glob('**/*.html', recursive=True)
        if not f.startswith(('tools/', 'src/')) and f not in stubs]
live_bases = {f[:-5].split('/')[-1]: f for f in live}

def target(slug):
    base = slug[:-5]
    for cand in (base + '-contract', base[:-9] if base.endswith('-contract') else base,
                 base[:-1] if base.endswith('s') else base + 's'):
        if cand in live_bases:
            return '/' + live_bases[cand]
    m = difflib.get_close_matches(base, list(live_bases), n=1, cutoff=0.88)
    if m:
        return '/' + live_bases[m[0]]
    return '/catalog.html'

MAP = {s: target(s) for s in stubs}
pat = re.compile(r'href=["\']([^"\']+?\.html)(\?[^"\']*)?(#[^"\']*)?["\']')
cnt = {'links': 0, 'pages': 0}
for f in live:
    s = open(f, encoding='utf-8', errors='ignore').read()
    o = s
    def repl(m):
        h, q, anc = m.group(1), m.group(2) or '', m.group(3) or ''
        rel = h.lstrip('/') if h.startswith('/') else os.path.normpath(os.path.join(os.path.dirname(f), h))
        if rel in MAP:
            cnt['links'] += 1
            return 'href="%s%s%s"' % (MAP[rel], q, anc)
        return m.group(0)
    s = pat.sub(repl, s)
    if s != o:
        open(f, 'w', encoding='utf-8').write(s)
        cnt['pages'] += 1
print({'links_repointed': cnt['links'], 'pages_changed': cnt['pages'],
       'mapped_to_live': sum(1 for v in MAP.values() if v != '/catalog.html'),
       'mapped_to_catalog': sum(1 for v in MAP.values() if v == '/catalog.html')})
json.dump(MAP, open('/tmp/stub_map.json', 'w'), ensure_ascii=False, indent=1)
