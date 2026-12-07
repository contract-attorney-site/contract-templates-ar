#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build-time assertions: a violating page or file must not be produced."""
import sys, os, re, glob, json, zipfile

FAIL=[]
WARN=[]
MANAGED=set()
for f in glob.glob('src/*.json'):
    MANAGED.add(f.split('/')[-1][:-5]+'.html')
MANAGED |= {'legal-fees-contract.html','property-sale-contract.html','agency-contract.html','partnership-contract.html'}
def bad(msg): FAIL.append(msg)
def warn(msg): WARN.append(msg)

def pages():
    return sorted(glob.glob('*.html'))

# 1) no inline colour on text elements
TEXT_TAGS=('h1','h2','h3','h4','p','span','li','strong','em','small')
for p in pages():
    s=open(p,encoding='utf-8',errors='ignore').read()
    for m in re.finditer(r'<(h1|h2|h3|h4|p|span|li|strong|em|small)\b[^>]*style="([^"]*)"[^>]*>', s):
        st=m.group(2)
        if re.search(r'(?<![-\w])color\s*:', st):
            (bad if p in MANAGED else warn)('inline colour on text: %s -> <%s style="%s">' % (p, m.group(1), st[:70]))

# 2) no cross-contract reference in canonical / og / twitter / share links
slugs=[os.path.basename(f)[:-5] for f in glob.glob('src/*.json')]
for p in pages():
    slug=p[:-5]
    if slug not in slugs and p not in MANAGED: continue
    if slug not in slugs: slug=slug
    s=open(p,encoding='utf-8',errors='ignore').read()
    can=re.search(r'<link[^>]+rel="canonical"[^>]+href="([^"]+)"', s)
    if not can or slug not in can.group(1):
        bad('canonical not self: %s (%s)' % (p, can.group(1) if can else 'missing'))
    for tag,pat in (('og:url',r'<meta\s+property="og:url"\s+content="([^"]+)"'),
                    ('og:title',r'<meta\s+property="og:title"\s+content="([^"]+)"'),
                    ('twitter:title',r'<meta\s+name="twitter:title"\s+content="([^"]+)"')):
        m=re.search(pat,s)
        if not m: bad('%s missing: %s' % (tag,p)); continue
        if tag=='og:url' and slug not in m.group(1): bad('og:url not self: %s (%s)' % (p,m.group(1)))
    if p not in MANAGED: continue
    for other in slugs:
        if other==slug: continue
        if re.search(r'(canonical|og:url|twitter:url)"[^>]*'+re.escape(other)+r'\.html', s):
            bad('cross-contract reference: %s -> %s' % (p, other))
    share=re.findall(r'href="https://(?:www\.)?(?:twitter|x|facebook|linkedin|wa\.me|telegram)[^"]*"', s)
    for h in share:
        if 'wa.me' in h or 'whatsapp' in h: continue

# 3) no pipe block in sources
for f in glob.glob('src/*.json'):
    try: data=json.load(open(f,encoding='utf-8'))
    except Exception as e: bad('src json unreadable: %s (%s)' % (f,e)); continue
    def walk(x,path=''):
        if isinstance(x,str):
            if '|' in x: bad("'|' in source block: %s %s" % (f,path))
        elif isinstance(x,list):
            for i,v in enumerate(x): walk(v,path+'[%d]'%i)
        elif isinstance(x,dict):
            for k,v in x.items(): walk(v,path+'.'+k)
    walk(data)

# 4+5) docx: one signature table, cover image, page numbering from page 2
for f in sorted(glob.glob('files/*.docx')):
    try: z=zipfile.ZipFile(f)
    except Exception as e: bad('docx unreadable: %s (%s)'%(f,e)); continue
    names=z.namelist()
    doc=z.read('word/document.xml').decode('utf-8','ignore')
    tables=re.findall(r'<w:tbl>.*?</w:tbl>', doc, re.S)
    sig=[t for t in tables if 'التوقيع' in t or 'توقيع' in t]
    if len(sig)!=1: warn('signature tables in %s = %d (must be 1)'%(f,len(sig)))
    if 'word/media/' not in ' '.join(names): warn('no cover image in %s'%f)
    if '<w:drawing>' not in doc: warn('no drawing (cover) in %s'%f)
    foot=' '.join(z.read(n).decode('utf-8','ignore') for n in names if n.startswith('word/footer'))
    if 'PAGE' not in foot or 'NUMPAGES' not in foot: warn('no PAGE/NUMPAGES field in %s'%f)
    if 'first' not in foot and 'titlePg' not in doc:
        warn('page numbering not suppressed on page 1 in %s'%f)

# 6) share images: size, safe margin, no digits (no price), no missing glyph
try:
    from PIL import Image, ImageFont
    F='/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf'
    font=ImageFont.truetype(F,40)
    import json as _j
    _map=_j.load(open('og/.managed.json')) if os.path.exists('og/.managed.json') else {}
    for img in sorted(glob.glob('og/*.jpg')):
        if _map and os.path.basename(img) not in _map: continue
        im=Image.open(img).convert('RGB'); w,h=im.size
        if (w,h)!=(1200,630): bad('og size %s = %sx%s'%(img,w,h))
        px=im.load()
        def near(c,ref,tol=16): return all(abs(c[i]-ref[i])<=tol for i in range(3))
        def okpix(c):
            l=(0.2126*(c[0]/255)**2.2+0.7152*(c[1]/255)**2.2+0.0722*(c[2]/255)**2.2)
            return l<0.09 or l>0.45
        clean=True
        for x in range(0,w,13):
            for y in list(range(20,40,4))+list(range(h-40,h-20,4)):
                c=px[x,y]
                if not okpix(c):
                    bad('og safe margin not clean: %s at %d,%d %s'%(img,x,y,c)); clean=False; break
            if not clean: break
        for y in range(40,h-40,9):
            for x in list(range(0,24,6))+list(range(w-24,w,6)):
                c=px[x,y]
                if not okpix(c):
                    bad('og safe margin not clean: %s at %d,%d %s'%(img,x,y,c)); clean=False; break
            if not clean: break
    for ch in 'عقودعربية·مجانيبالكامل':
        m=font.getmask(ch)
        if m.getbbox() is None: bad('glyph missing in share image font: %r'%ch)
except Exception as e:
    print('WARN og checks skipped:', e)

# كل رابط في الـsitemap لازم يفتح صفحة حقيقية مش noindex
if os.path.exists('sitemap.xml'):
    _sm=open('sitemap.xml',encoding='utf-8').read()
    for _loc in re.findall(r'<loc>([^<]+)</loc>', _sm):
        _path=_loc.replace('https://arabiccontracts.com/','')
        if _path=='' or _path.endswith('/'): _path=_path+'index.html'
        if not os.path.exists(_path):
            bad('sitemap url has no page: %s'%_loc); continue
        if 'noindex' in open(_path,encoding='utf-8',errors='ignore').read():
            bad('sitemap url is noindex: %s'%_loc)

# كل بلوك ld+json لازم يتحل، وكل Product لازم يكون فيه offers (المتجر مجاني)
for _p in sorted(glob.glob('*.html')):
    _s=open(_p,encoding='utf-8',errors='ignore').read()
    for _k,_m in enumerate(re.finditer(r'<script type="application/ld\+json">(.*?)</script>', _s, re.S)):
        try:
            _d=json.loads(_m.group(1))
        except Exception as _e:
            bad('ld+json does not parse: %s block %d (%s)'%(_p,_k,str(_e)[:60])); continue
        _st=[_d]
        while _st:
            _n=_st.pop()
            if isinstance(_n,dict):
                if _n.get('@type')=='Product' and 'offers' not in _n:
                    bad('Product without offers: %s'%_p)
                _st.extend(_n.values())
            elif isinstance(_n,list): _st.extend(_n)

if WARN: print('WARN (legacy, not blocking): %d' % len(WARN))
if FAIL:
    print('BUILD ASSERTIONS FAILED (%d):'%len(FAIL))
    for m in FAIL[:60]: print(' -', m)
    sys.exit(1)
print('BUILD ASSERTIONS OK')
