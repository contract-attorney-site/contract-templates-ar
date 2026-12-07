#!/usr/bin/env python3
"""يوحّد روابط الهيدر: يضيف «المقالات» لأي هيدر ناقصها، بنفس الترتيب."""
import glob, re
pages=[p for p in glob.glob('*.html')+glob.glob('*/*.html') if not p.startswith(('tools/','.git'))]
ART='<a href="articles/index.html">المقالات</a>'
added=[]; skipped=[]
for p in pages:
    h=open(p,encoding='utf-8').read()
    if 'مش منشور' in h: skipped.append(p); continue
    m=re.search(r'<nav[^>]*>.*?</nav>', h, re.S)
    if not m: skipped.append(p); continue
    nav=m.group(0)
    if 'articles/index.html' in nav: continue
    new=nav.replace('<a href="index.html#faq">', ART+'<a href="index.html#faq">',1)
    if new==nav:
        new=nav.replace('</nav>', ART+'</nav>',1)
    h=h.replace(nav,new,1); open(p,'w',encoding='utf-8').write(h); added.append(p)
print('صفحات اتضافلها لينك المقالات:', len(added))
print('اتخطّت:', len(skipped))
