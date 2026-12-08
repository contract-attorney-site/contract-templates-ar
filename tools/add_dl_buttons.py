#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""قسم الصيغ المصرية: ينسخ docx/pdf الواصلة من /downloads إلى files/ ويضيف زري التحميل (Word + PDF) خارج #contract-fulltext. زر لكل ملف موجود فقط."""
import glob,re,os,json,hashlib,shutil,collections
S=set(d['slug'] for f in glob.glob('/tmp/forms_batch*.json') for d in json.load(open(f)))
got=collections.defaultdict(dict)
for f in sorted(glob.glob('/downloads/*.docx')+glob.glob('/downloads/*.pdf'),key=os.path.getmtime):
    m=re.match(r'(.+)-([0-9a-f]{8})\.(docx|pdf)$',os.path.basename(f))
    if m and m.group(1) in S: got[m.group(1)][m.group(3)]=f   # الأحدث يكسب
sha=lambda p:hashlib.sha256(open(p,'rb').read()).hexdigest()[:8]
done=[]
for sl,v in got.items():
    page=sl+'.html'; h=open(page,encoding='utf-8').read()
    h=re.sub(r'<div class="egy-dl".*?</div>\s*','',h,flags=re.S)
    btns=[]
    for ext,label,bd,col in (('docx','تحميل ملف Word','#2b579a','#1d3f73'),('pdf','تحميل PDF','#d32f2f','#a31515')):
        if ext in v:
            dst='files/%s.%s'%(sl,ext); shutil.copyfile(v[ext],dst)
            btns.append('<a href="/%s?v=%s" download style="display:inline-flex;align-items:center;padding:8px 14px;border:1px solid %s;border-radius:8px;text-decoration:none;color:%s;font-weight:700;background:#fff">%s</a>'%(dst,sha(dst),bd,col,label))
    blk='<div class="egy-dl" style="display:flex;gap:10px;flex-wrap:wrap;align-items:center;max-width:56rem;margin:16px auto;padding:0 16px">'+''.join(btns)+'</div>\n'
    a='<div id="contract-fulltext"'; assert h.count(a)==1,sl
    open(page,'w',encoding='utf-8').write(h.replace(a,blk+a,1)); done.append(sl)
print(len(done),'صفحات')
