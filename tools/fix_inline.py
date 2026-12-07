#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Move presentation colours off inline styles into CSS classes (same values)."""
import re, glob, os
CSS_ADD = """
/* colours that used to be inline (same values) */
.cta2{display:inline-block;padding:12px 22px;border-radius:8px;background:#D8B95C;color:#12203A;font-weight:700;text-decoration:none}
#review-proof{margin:26px 0;padding:16px 18px;border:1px solid #D8B95C;border-radius:10px;background:#FBF8F1}
.paynote{color:#F3E3B0!important}
"""
css='assets/mobile-fixes-v2.css'
s=open(css,encoding='utf-8').read()
if 'colours that used to be inline' not in s:
    open(css,'a',encoding='utf-8').write(CSS_ADD)

PAGES=[p for p in glob.glob('*.html') if re.search(r'<section id="review-proof"|<a class="cta2"', open(p,encoding='utf-8',errors='ignore').read())]
n=0
for p in PAGES:
    s=open(p,encoding='utf-8').read(); o=s
    # cta2: drop presentation props from inline style, keep the class
    def cta(m):
        st=m.group(1)
        st=re.sub(r'(display|padding|border-radius|background|color|font-weight|text-decoration)\s*:[^;"]*;?', '', st)
        st=re.sub(r'^\s*;|;\s*$', '', st.strip())
        return 'class="cta2"' + ((' style="%s"' % st) if st.strip() else '')
    s=re.sub(r'class="cta2" style="([^"]*)"', cta, s)
    # typography: keep the full stop attached to the last word in hero lines
    def punct(m):
        inner=m.group(2).replace(' .', '&nbsp;.')
        inner=re.sub(r'(\S)\.(?=\s*$)', '\\1\u2060.', inner)
        return m.group(1)+inner+m.group(3)
    s=re.sub(r'(<p class="(?:lede|assure|paynote)"[^>]*>)(.*?)(</p>)', punct, s, flags=re.S)
    # review-proof: move the whole inline style to the class
    s=re.sub(r'<section id="review-proof"[^>]*>', '<section id="review-proof">', s)
    if s!=o:
        open(p,'w',encoding='utf-8').write(s); n+=1
print('pages cleaned', n, 'of', len(PAGES))
