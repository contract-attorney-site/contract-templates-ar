import os,re,sys,posixpath,hashlib,shutil

STORE=sys.argv[1]; SITE=sys.argv[2]
DOM=re.compile(r'(?:https?:)?//store\.arabiccontracts\.com')
def sp(p): return os.path.join(SITE,p.lstrip('/'))
def st(p): return os.path.join(STORE,p.lstrip('/'))
def md5(p):
    try: return hashlib.md5(open(p,'rb').read()).hexdigest()
    except: return None
ASSET=('.css','.js','.woff','.woff2','.ttf','.png','.jpg','.jpeg','.webp','.svg','.ico','.pdf','.docx','.doc','.zip','.mp4','.gif')

site_pages=[]
for root,d,fs in os.walk(SITE):
    if '/.git' in root: continue
    for f in fs:
        if f.endswith('.html'): site_pages.append(os.path.join(root,f))

# 1) seeds = store URLs referenced by the existing site
seeds=set()
for f in site_pages:
    try: h=open(f,encoding='utf-8',errors='replace').read()
    except: continue
    for m in re.finditer(r'https?://store\.arabiccontracts\.com(/[^"\'<>\s)]*)',h):
        u=m.group(1).split('?')[0].split('#')[0] or '/'
        seeds.add(u)

seen=set(); q=list(seeds); pages=set(); assets={}
while q:
    p=q.pop(0)
    if p in seen: continue
    seen.add(p)
    if p in ('/',''): p='/index.html'
    rel=p.lstrip('/'); f=st(p)
    if os.path.isdir(f): f=os.path.join(f,'index.html'); rel=rel.rstrip('/')+'/index.html'
    if not os.path.isfile(f): continue
    if os.path.isfile(sp(p)): continue
    pages.add(p)
    h=DOM.sub('',open(f,encoding='utf-8',errors='replace').read())
    for m in re.finditer(r'(?:href|src)="([^"]+)"',h):
        u=m.group(1)
        if u.startswith(('http','//','#','mailto:','tel:','data:','javascript:')): continue
        u=u.split('?')[0].split('#')[0]
        if not u: continue
        if u.lower().endswith(ASSET):
            tgt='/'+posixpath.normpath(posixpath.join(posixpath.dirname(rel),u)).lstrip('./')
            sf=st(tgt)
            if not os.path.isfile(sf): continue
            if os.path.isfile(sp(tgt)) and md5(sf)==md5(sp(tgt)): continue
            assets[tgt]='/store-assets'+tgt
            continue
        tgt='/'+posixpath.normpath(posixpath.join(posixpath.dirname(rel),u)).lstrip('./')
        if tgt.endswith('/') or os.path.isdir(st(tgt)): tgt=tgt.rstrip('/')+'/index.html'
        if not os.path.isfile(sp(tgt)) and os.path.isfile(st(tgt)): q.append(tgt)

# 2) write imported pages
for p in sorted(pages):
    if p in ('/',''): p='/index.html'
    rel=p.lstrip('/'); src=st(p)
    if os.path.isdir(src): src=os.path.join(src,'index.html'); rel=rel.rstrip('/')+'/index.html'
    if os.path.isdir(sp(p)): continue
    dst=sp(p)
    d=os.path.dirname(dst)
    if d: os.makedirs(d,exist_ok=True)
    h=DOM.sub('',open(src,encoding='utf-8',errors='replace').read())
    def fix(mm):
        attr,u=mm.group(1),mm.group(2)
        base=u.split('?')[0].split('#')[0]
        if not base or base.startswith(('http','//','#','mailto:','tel:','data:','javascript:')): return mm.group(0)
        tgt='/'+posixpath.normpath(posixpath.join(posixpath.dirname(rel),base)).lstrip('./')
        if tgt in assets:
            return f'{attr}="{assets[tgt]}{u[len(base):]}"'
        return mm.group(0)
    h=re.sub(r'(href|src)="([^"]+)"',fix,h)
    h=re.sub(r'<img(?![^>]*\bsrc=)([^>]*)>', lambda m: '<img src="data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7" width="1" height="1"'+m.group(1)+'>', h)
    open(dst,'w',encoding='utf-8').write(h)

# 3) isolate assets
for tgt,newp in assets.items():
    d=sp(newp); os.makedirs(os.path.dirname(d),exist_ok=True)
    shutil.copy2(st(tgt),d)

# 4) strip the dead domain from every existing site page (hrefs, canonical, og:url, schema)
changed=0
for f in site_pages:
    try: h=open(f,encoding='utf-8',errors='replace').read()
    except: continue
    if 'store.arabiccontracts.com' not in h: continue
    n=DOM.sub('',h).replace('store.arabiccontracts.com','arabiccontracts.com')
    if n!=h:
        open(f,'w',encoding='utf-8').write(n); changed+=1

# 5) non-HTML files: swap the dead domain for the root domain
for root,d,fs in os.walk(SITE):
    if '/.git' in root: continue
    for f in fs:
        if not f.endswith(('.txt','.xml','.json','.webmanifest')): continue
        fp=os.path.join(root,f)
        try: h=open(fp,encoding='utf-8',errors='replace').read()
        except: continue
        if 'store.arabiccontracts.com' not in h: continue
        n=h.replace('https://store.arabiccontracts.com','https://arabiccontracts.com').replace('http://store.arabiccontracts.com','https://arabiccontracts.com').replace('store.arabiccontracts.com','arabiccontracts.com')
        open(fp,'w',encoding='utf-8').write(n)

# 6) 404.html: drop the redirect-to-store block (target is dead)
f404=os.path.join(SITE,'404.html')
if os.path.isfile(f404):
    h=open(f404,encoding='utf-8',errors='replace').read()
    n=re.sub(r'if\s*\(\s*looksStore\s*\)\s*\{[^}]*\}', '/* removed: store subdomain retired */', h)
    if n!=h: open(f404,'w',encoding='utf-8').write(n)

print(f"pages={len(pages)} assets={len(assets)} seeds={len(seeds)} site_pages_rewritten={changed}")
