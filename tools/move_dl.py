#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import glob, re

pages = [f for f in glob.glob('**/*.html', recursive=True) if not f.startswith(('tools/', 'src/'))]
moved = 0
skipped = []
for f in pages:
    s = open(f, encoding='utf-8', errors='ignore').read()
    m = re.search(r'<div class="dlwrap"[^>]*>\s*<a\b.*?</a>\s*</div>', s, re.S)
    if not m:
        continue
    block = m.group(0)
    rest = s[:m.start()] + s[m.end():]
    lede = re.search(r'<p class="lede">.*?</p>', rest, re.S)
    if lede:
        pos = lede.end()
    else:
        h1 = re.search(r'</h1>', rest)
        if h1:
            pos = h1.end()
        else:
            main = re.search(r'<main\b', rest)
            start = main.start() if main else 0
            h2 = re.search(r'<h2\b', rest[start:])
            if not h2:
                skipped.append(f); continue
            pos = start + h2.start()
    new = rest[:pos] + block + '\n' + rest[pos:]
    if new != s:
        open(f, 'w', encoding='utf-8').write(new)
        moved += 1
print({'moved': moved, 'skipped': len(skipped), 'examples': skipped[:5]})
