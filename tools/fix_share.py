#!/usr/bin/env python3
"""Rewrite each page's share block so it shares THAT page, not a fixed old URL."""
import glob, os, re, urllib.parse

def fix(path):
    s = open(path, encoding='utf-8').read()
    m = re.search(r'<div class="share wrap".*?</div>', s, re.S)
    if not m:
        return False
    blk = m.group(0)
    slug = os.path.basename(path)
    url = 'https://arabiccontracts.com/' + slug
    enc = urllib.parse.quote(url, safe='')
    # page title from <title> or first h1
    t = re.search(r'<title>(.*?)</title>', s, re.S)
    title = re.sub(r'\s+', ' ', t.group(1)).strip() if t else ''
    title = title.split('|')[0].split('—')[0].strip()
    tenc = urllib.parse.quote(title, safe='')
    new = blk
    new = re.sub(r'https%3A%2F%2Farabiccontracts\.com%2F[^"&]*', enc, new)
    new = re.sub(r'https://arabiccontracts\.com/[^"&]*\.html', url, new)
    new = re.sub(r'(text=)[^"&]*(&amp;text=)', lambda mm: mm.group(1) + tenc + mm.group(2), new)
    new = re.sub(r'(\?text=)[^"&]*(&amp;|")', lambda mm: mm.group(1) + tenc + mm.group(2), new)
    new = re.sub(r'(https://wa\.me/\?text=)[^"]*', lambda mm: mm.group(1) + tenc + '%20' + enc, new)
    new = re.sub(r"(navigator\.clipboard\.writeText\(')[^']*(')", lambda mm: mm.group(1) + url + mm.group(2), new)
    if new != blk:
        s = s.replace(blk, new)
        open(path, 'w', encoding='utf-8').write(s)
        return True
    return False

n = 0
for p in sorted(glob.glob('*.html') + glob.glob('*/*.html') + glob.glob('*/*/*.html')):
    try:
        if fix(p):
            n += 1
    except Exception as e:
        print('ERR', p, e)
print('share fixed', n)
