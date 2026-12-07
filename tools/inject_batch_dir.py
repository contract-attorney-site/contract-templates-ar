#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""حقن دفعة: يستبدل #contract-fulltext بنص الدفعة، يبدّل ملف Word، ويحدّث ?v="""
import os, re, sys, hashlib, shutil
def find_block(s, marker='<div id="contract-fulltext"'):
    i=s.find(marker)
    if i<0: return None,None
    j=i; d=0
    while True:
        o=s.find('<div',j); c=s.find('</div>',j)
        if c==-1: return None,None
        if o!=-1 and o<c: d+=1; j=o+4
        else:
            d-=1; j=c+6
            if d==0: return i,j
def wrap_tables(blk):
    prev=None
    while prev!=blk:
        prev=blk
        blk=re.sub(r'<div class="ft-scroll">\s*(<table\b.*?</table>)\s*</div>', r'\1', blk, flags=re.S)
    def repl(m):
        attrs, body = m.group(2), m.group(3)
        attrs=attrs.replace(' ft-wide','')
        wide=any(len(re.findall(r'<t[dh]\b',row))>=4 for row in re.findall(r'<tr\b.*?</tr>',body,flags=re.S))
        cls='ft-table ft-wide' if wide else 'ft-table'
        return '<div class="ft-scroll"><table class="%s"%s>%s</table></div>'%(cls,attrs,body)
    return re.sub(r'<table class="ft-table([^"]*)"([^>]*)>(.*?)</table>', repl, blk, flags=re.S)
BASE=sys.argv[1]; REPO='/tmp/live4'
slugs=[d for d in sorted(os.listdir(BASE)) if os.path.isdir(os.path.join(BASE,d))]
for slug in slugs:
    hp=os.path.join(BASE,slug,slug+'.html'); dp=os.path.join(BASE,slug,slug+'.docx')
    if not (os.path.exists(hp) and os.path.exists(dp)): print(slug,'ناقص'); continue
    new=wrap_tables(open(hp,encoding='utf-8').read().strip())
    page=os.path.join(REPO,slug+'.html')
    if not os.path.exists(page): print(slug,'مفيش صفحة'); continue
    s=open(page,encoding='utf-8').read()
    a,b=find_block(s)
    if a is None: print(slug,'مفيش #contract-fulltext'); continue
    s2=s[:a]+new+s[b:]
    dst=os.path.join(REPO,'files',slug+'.docx')
    shutil.copyfile(dp,dst)
    h=hashlib.sha256(open(dst,'rb').read()).hexdigest()[:8]
    s2=re.sub(r'(href="/files/%s\.docx)(\?v=[0-9a-f]{8})?"'%re.escape(slug), r'\1?v=%s"'%h, s2)
    open(page,'w',encoding='utf-8').write(s2)
    print('%-36s v=%s'%(slug,h))
