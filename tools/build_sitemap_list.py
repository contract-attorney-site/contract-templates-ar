#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بناء sitemap.xml من قايمة الكتالوج المعتمدة (catalog_urls.txt)."""
import os,re,sys,subprocess
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE='https://arabiccontracts.com/'
LIST='/downloads/catalog_urls-40d530d6.txt'
def head(src):
    i=src.find('</head>'); return src[:i] if i>0 else src
def lastmod(rel):
    out=subprocess.run(['git','log','-1','--format=%cs','--',rel],cwd=ROOT,capture_output=True,text=True).stdout.strip()
    return out or '2026-12-07'
urls=[]; dropped=[]; fixed=[]
for line in open(LIST,encoding='utf-8'):
    line=line.strip()
    if not line: continue
    rel=line.replace(BASE,'')
    path=os.path.join(ROOT,rel)
    if not os.path.exists(path):
        alt=os.path.join(ROOT,'articles',rel)
        if os.path.exists(alt):
            fixed.append((rel,'articles/'+rel)); path=alt; rel='articles/'+rel
        else:
            dropped.append((rel,'ملف مش موجود')); continue
    src=open(path,encoding='utf-8',errors='ignore').read(); h=head(src)
    if re.search(r'<meta\s+name="robots"[^>]*noindex',h,re.I): dropped.append((rel,'noindex')); continue
    if 'http-equiv="refresh"' in h: dropped.append((rel,'صفحة تحويل')); continue
    m=re.search(r'<link\s+rel="canonical"\s+href="([^"]+)"',h)
    if not m: dropped.append((rel,'مفيش canonical')); continue
    can=m.group(1).strip(); url=BASE+rel
    if can.rstrip('/')!=url.rstrip('/'): dropped.append((rel,'canonical='+can)); continue
    urls.append((url,rel))
urls.sort()
body=['<?xml version="1.0" encoding="UTF-8"?>','<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for u,rel in urls: body.append('<url><loc>%s</loc><lastmod>%s</lastmod></url>'%(u,lastmod(rel)))
body.append('</urlset>')
xml='\n'.join(body)+'\n'
print('قايمة الكتالوج: %d | في الخريطة: %d | مشطوب: %d | مسارات مصحّحة: %d'%(sum(1 for _ in open(LIST) if _.strip()),len(urls),len(dropped),len(fixed)))
for f in fixed: print('   صحّحت:',f[0],'->',f[1])
for d in dropped: print('   مشطوب:',d[0],'—',d[1])
if '--dry' not in sys.argv:
    open(os.path.join(ROOT,'sitemap.xml'),'w',encoding='utf-8').write(xml); print('اتكتب sitemap.xml')
