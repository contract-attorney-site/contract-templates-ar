#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""دفعة لقسم HR: python3 tools/section_batch.py TAG PAGES_DIR XLSX  (بعد build_forms بنفس المتغيرات). يضيف بطاقات + عدّاد + sitemap ثم يعيد الفهرس."""
import json,html,re,sys,os,subprocess
TAG,=sys.argv[1:2]
CAT="نماذج الموارد البشرية والإدارية"
D=json.load(open('/tmp/hr_%s.json'%TAG,encoding='utf-8'))
for d in D:
    old=d['sub']; d['cat']='التوظيف والاختيار' if old=='التوظيف والتعاقد' else old; d['sub']='التوظيف والتعاقد' if old=='التوظيف والتعاقد' else 'النماذج'
json.dump(D,open('/tmp/hr_%s.json'%TAG,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
def card(d):
    t=html.escape(d['title']); ds=html.escape(d['desc'],quote=True); sl=d['slug']
    return ('<article class="card" data-kind="form" data-i="%s" data-k="brief" data-cat="%s" data-syn="%s" data-s="%s — %s" data-added="2026-12-08"><span class="tag">%s</span><h3>%s</h3><span class="kind k-form">نموذج</span><p class="cd">%s</p><div class="row"><button type="button" class="ac-btn ac-btn--sm ac-btn--secondary fav-btn" data-fav="%s" aria-pressed="false"><span class="fav-ic" aria-hidden="true">♡</span><span class="fav-txt">المفضلة</span></button><a class="dlink" href="%s.html">استكشف التفاصيل ←</a></div></article>'%(sl,CAT,t,t,ds,CAT,t,ds,sl,sl))
c0=open('catalog.html',encoding='utf-8').read()
O=int(re.search(r'<title>كل النماذج — (\d+)',c0).group(1)); C=int(re.search(re.escape(CAT)+r' \((\d+)\)</button>',c0).group(1)); n=len(D); N=O+n
for f in ['catalog.html','index.html']:
    s=open(f,encoding='utf-8').read(); a='<article class="card" data-kind="form" data-i="contractor-delay-notice"'; assert s.count(a)==1
    old='%s (%d)</button>'%(CAT,C); assert s.count(old)==1
    s=s.replace(a,''.join(card(d) for d in D)+a,1).replace(old,'%s (%d)</button>'%(CAT,C+n)).replace('(%d)'%O,'(%d)'%N).replace('>%d<'%O,'>%d<'%N).replace('%d عقدًا'%O,'%d عقدًا'%N).replace('"numberOfItems": %d'%O,'"numberOfItems": %d'%N)
    open(f,'w',encoding='utf-8').write(s)
s=open('all-templates.html',encoding='utf-8').read(); open('all-templates.html','w',encoding='utf-8').write(s.replace('(%d)'%O,'(%d)'%N).replace('%d نموذجًا'%O,'%d نموذجًا'%N))
sm=open('sitemap.xml',encoding='utf-8').read(); add=''.join('<url><loc>https://arabiccontracts.com/%s.html</loc><lastmod>2026-12-08</lastmod><changefreq>monthly</changefreq><priority>0.7</priority></url>\n'%d['slug'] for d in D)
open('sitemap.xml','w',encoding='utf-8').write(sm.replace('</urlset>',add+'</urlset>'))
print(n,O,N,C+n)
