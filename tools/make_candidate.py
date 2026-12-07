#!/usr/bin/env python3
"""Build candidate/<slug>.html from the root page: noindex, absolute links, clean share block, no ad slots."""
import re, sys, os

def build(slug, name):
    src = slug + '.html'
    s = open(src, encoding='utf-8').read()
    url = 'https://arabiccontracts.com/candidate/%s.html' % slug
    enc = url.replace('https://', 'https%3A%2F%2F').replace('/', '%2F')
    def fix_share(m):
        b = m.group(0)
        b = re.sub(r'https%3A%2F%2Farabiccontracts\.com%2F[^"&]*', enc, b)
        b = re.sub(r'https://arabiccontracts\.com/[^"]*', url, b)
        return b
    s = re.sub(r'<div class="share wrap".*?</div>', fix_share, s, flags=re.S)
    s = re.sub(r'<div class="ad-slot"[^>]*></div>', '', s)
    s = re.sub(r'<script[^>]*(adsbygoogle|googlesyndication)[^>]*></script>', '', s)
    if 'name="robots"' in s:
        s = re.sub(r'<meta name="robots"[^>]*>', '<meta name="robots" content="noindex,nofollow">', s, count=1)
    else:
        s = s.replace('</head>', '<meta name="robots" content="noindex,nofollow">\n</head>', 1)
    s = re.sub(r'<link rel="canonical"[^>]*>', '<link rel="canonical" href="%s">' % url, s, count=1)
    def absu(m):
        a, v = m.group(1), m.group(2)
        if v.startswith(('http', '//', '#', 'mailto:', 'tel:', 'data:', '/')) or v.startswith('{{'):
            return m.group(0)
        return '%s="/%s"' % (a, v)
    s = re.sub(r'(href|src)="([^"]+)"', absu, s)
    os.makedirs('candidate', exist_ok=True)
    out = 'candidate/%s.html' % slug
    open(out, 'w', encoding='utf-8').write(s)
    print(out, len(s))

if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else '')
