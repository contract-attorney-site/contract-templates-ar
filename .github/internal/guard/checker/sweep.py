#!/usr/bin/env python3
"""مسح أسبوعى على اللايف — يمسك الانحراف بعد النشر.
يقيس: عدد صفحات السايت ماب · عدد كروت الكتالوج (لازم ١١٣٦ = ١٨٧ عقد + ٩٤٩ نموذج) ·
ملفات docx لكل منتج (لازم كلهم 200) · صفحات رجعت مش 200.
الاستخدام: python3 sweep.py [--baseline baseline.json] [--save]
"""
import argparse, json, os, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
BASE='https://arabiccontracts.com/'
UA={'User-Agent':'Mozilla/5.0'}
def get(u, n=None):
    r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30)
    return r.status, r.read(n).decode('utf-8','replace')
def head(u):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,method='HEAD',headers=UA),timeout=20)
        return r.status, int(r.headers.get('Content-Length') or 0)
    except Exception as e:
        return 0, 0
def measure():
    st,sm=get(BASE+'sitemap.xml')
    urls=re.findall(r'<loc>([^<]+)</loc>',sm)
    st,idx=get(BASE+'catalog-index.json')
    items=json.loads(idx)
    m={'sitemap_urls':len(urls),'catalog_items':len(items),
       'contracts':sum(1 for i in items if i[3]=='contract'),'forms':sum(1 for i in items if i[3]!='contract')}
    pages=['catalog.html']+['catalog-%d.html'%i for i in range(2,20)]
    cards=0; missing=[]
    for p in pages:
        try:
            st,h=get(BASE+p+'?cb=sw%d'%len(p))
            cards+=len(re.findall(r'data-i="',h))
        except Exception:
            missing.append(p)
    m['catalog_cards']=cards; m['catalog_pages_missing']=missing
    slugs=[i[0] for i in items]
    def chk(s):
        st,sz=head(BASE+'files/%s.docx'%s)
        return s,st,sz
    bad=[]
    with ThreadPoolExecutor(max_workers=32) as ex:
        for s,st,sz in ex.map(chk,slugs):
            if st!=200 or sz==0: bad.append([s,st,sz])
    m['docx_ok']=len(slugs)-len(bad); m['docx_bad']=bad[:20]; m['docx_bad_count']=len(bad)
    return m
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--baseline',default='baseline.json'); ap.add_argument('--save',action='store_true')
    a=ap.parse_args()
    m=measure()
    print(json.dumps(m,ensure_ascii=False,indent=1)[:900])
    drift=[]
    if os.path.exists(a.baseline):
        b=json.load(open(a.baseline))
        for k in ('sitemap_urls','catalog_items','contracts','forms','catalog_cards','docx_ok'):
            if k in b and b[k]!=m.get(k): drift.append('%s: %s → %s'%(k,b[k],m.get(k)))
        if m['docx_bad_count']: drift.append('docx مش 200: %d'%m['docx_bad_count'])
        if m['catalog_pages_missing']: drift.append('صفحات كتالوج مش راجعة: %s'%m['catalog_pages_missing'])
    print('\nDRIFT:', drift if drift else 'مفيش')
    if a.save: json.dump(m,open(a.baseline,'w'),ensure_ascii=False,indent=1); print('baseline saved')
    sys.exit(1 if drift else 0)
if __name__=='__main__': main()
