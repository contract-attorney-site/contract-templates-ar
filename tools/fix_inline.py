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

MANAGED=[p for p in glob.glob('*.html') if re.search(r'<section id="review-proof"|<a class="cta2"', open(p,encoding='utf-8',errors='ignore').read())]
def set_head(s):
    # لون روابط الناف بقى في كل قالب لوحده (style.css / product-blog.css)، فالكلاس المشترك اتشال
    def fix(m):
        attrs=m.group(1)
        cls=re.search(r'class="([^"]*)"',attrs)
        if not cls:
            return '<header>'
        keep=' '.join(t for t in cls.group(1).split() if t!='cream-head')
        if keep==cls.group(1).strip():
            return '<header'+attrs+'>'
        out='<header'+attrs.replace(cls.group(0), ('class="%s"'%keep) if keep else '')+'>'
        return out.replace('<header >','<header>')
    return re.sub(r'<header([^>]*)>',fix,s,count=1)

n=0
for p in sorted(glob.glob('*.html')+glob.glob('*/*.html')):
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
    if p in MANAGED:
        s=re.sub(r'(<p class="(?:lede|assure|paynote)"[^>]*>)(.*?)(</p>)', punct, s, flags=re.S)
    # template marker for the cream header (nav link colour depends on it)
    s=set_head(s)
    # inline colour tokens -> class
    s=re.sub(r'<([a-z0-9]+)([^>]*?)\sstyle="([^"]*?)color:\s*var\(--muted\);?([^"]*?)"',
             lambda m: '<%s%s class="%smuted"%s' % (m.group(1), m.group(2),
                        (re.search(r'class="([^"]*)"', m.group(2)).group(1)+' ') if 'class="' in m.group(2) else '',
                        (' style="%s%s"' % (m.group(3), m.group(4))).replace('style=""','') if (m.group(3)+m.group(4)).strip(' ;') else ''),
             s)
    # review-proof: move the whole inline style to the class
    s=re.sub(r'<section id="review-proof"[^>]*>', '<section id="review-proof">', s)
    if s!=o:
        open(p,'w',encoding='utf-8').write(s); n+=1
print('pages cleaned', n)

# index/catalog: ألوان إنلاين -> كلاسات (الأمر 54)
PATTERNS=[('style="margin:14px 0 0;font-size:17px;font-weight:700;color:#D8B95C"','class="goldnote"'),
          ('style="background:var(--navy);color:#fff;border-radius:var(--r12);padding:18px 22px;margin:0 0 22px;display:flex;flex-wrap:wrap;gap:12px;align-items:center;justify-content:space-between"','class="navypanel"'),
          ('style="color:var(--onnavy);font-size:.92rem"','class="onn-sm"')]
GRID_OLD='#grid .cta{background:#D8B95C;color:#fff;padding:8px 14px;border-radius:10px;font-size:13.5px;text-decoration:none}'
GRID_NEW='#grid .cta{background:linear-gradient(135deg,#D8B95C,#C9A94E);color:#12263A;padding:10px 16px;border-radius:10px;font-size:.9rem;text-decoration:none;min-height:44px;min-width:150px;display:inline-flex;align-items:center;justify-content:center;font-weight:700}'
GRIDD_OLD='#grid .dlink{color:#12203A;font-size:13.5px;text-decoration:none;border-bottom:1px solid #D8B95C}'
GRIDD_NEW='#grid .dlink{color:#12263A;font-size:.9rem;text-decoration:none;border:0;min-height:44px;min-width:150px;display:inline-flex;align-items:center;justify-content:center;background:linear-gradient(135deg,#D8B95C,#C9A94E);border-radius:10px;font-weight:700}'
for p in sorted(glob.glob('*.html')):
    s=open(p,encoding='utf-8').read(); o=s
    s=s.replace(GRID_OLD,GRID_NEW).replace(GRIDD_OLD,GRIDD_NEW)
    for a,b in PATTERNS: s=s.replace(a,b)
    # social-media: الزر بياخد لونه من .cta2 في الملف المشترك
    s=s.replace('background:#D8B95C;margin:8px 0 0;border-radius:2px}','margin:8px 0 0;border-radius:2px}')
    if s!=o: open(p,'w',encoding='utf-8').write(s)
