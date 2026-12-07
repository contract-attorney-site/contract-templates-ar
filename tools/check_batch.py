#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import re,os,sys,json,docx
REPO='/tmp/live4'; os.chdir(REPO)
slugs=sys.argv[1:]
wm={r['page']:r for r in json.load(open('/tmp/word_match.json'))}
cat=open('catalog.html',encoding='utf-8').read()
sm=open('sitemap.xml',encoding='utf-8').read()
ok=0
for s in slugs:
    p=s+'.html'
    if not os.path.exists(p): print('%-34s مفيش صفحة'%s); continue
    t=open(p,encoding='utf-8').read()
    r=wm.get(p,{})
    match = r.get('state')=='مطابق'
    btn=t.find('/files/%s.docx'%s); body=t.find('<div id="contract-fulltext"')
    btnok = 0<=btn<body
    incat = ('href="%s.html"'%s) in cat
    insm  = ('/%s.html'%s) in sm
    d=docx.Document('files/%s.docx'%s)
    dn=[x.text.strip() for x in d.paragraphs if re.match(r'^[\d\u0660-\u0669]+-[\d\u0660-\u0669]+',x.text.strip())]
    blk=t[t.find('<div id="contract-fulltext"'):]
    pn=re.findall(r'<p>([\d\u0660-\u0669]+-[\d\u0660-\u0669]+)',blk)
    numsok = len(dn)==len(pn)
    allok = match and btnok and incat and insm and numsok
    ok+= 1 if allok else 0
    print('%-34s مطابق=%-5s بنود=%-2d/%-2d زر_فوق=%-5s كتالوج=%-5s خريطة=%-5s %s'%(
        s,match,len(pn),len(dn),btnok,incat,insm,'عدّى' if allok else 'لأ'))
print('عدّى %d من %d'%(ok,len(slugs)))
