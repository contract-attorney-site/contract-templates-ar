import os,re,sys,posixpath,hashlib,shutil
STORE=sys.argv[1]; SITE=sys.argv[2]
def sp(p): return os.path.join(SITE,p.lstrip('/'))
def st(p): return os.path.join(STORE,p.lstrip('/'))
def md5(p):
    try: return hashlib.md5(open(p,'rb').read()).hexdigest()
    except: return None
ASSET=('.css','.js','.woff','.woff2','.ttf','.png','.jpg','.jpeg','.webp','.svg','.ico','.pdf','.docx','.doc','.zip','.mp4','.gif')
seeds=set()
for root,d,fs in os.walk(SITE):
    if '/.git' in root: continue
    for f in fs:
        if not f.endswith('.html'): continue
        try: h=open(os.path.join(root,f),encoding='utf-8',errors='replace').read()
        except: continue
        for m in re.finditer(r'https?://store\.arabiccontracts\.com(/[^"\'<>\s)]*)',h):
            u=m.group(1).split('?')[0].split('#')[0] or '/'
            seeds.add(u)
seen=set(); q=list(seeds); pages=set(); assets={}   # assets: path -> newpath
while q:
    p=q.pop(0)
    if p in seen: continue
    seen.add(p)
    if p in ('/',''):
        p='/index.html'
    rel=p.lstrip('/')
    f=st(p)
    if os.path.isdir(f): f=os.path.join(f,'index.html'); rel=rel.rstrip('/')+'/index.html'
    if not os.path.isfile(f): continue
    if os.path.isfile(sp(p)): continue
    pages.add(p)
    h=open(f,encoding='utf-8',errors='replace').read()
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
# write pages
for p in sorted(pages):
    if p in ('/',''):
        p='/index.html'
    rel=p.lstrip('/'); src=st(p)
    if os.path.isdir(sp(p)): continue
    if os.path.isdir(src): src=os.path.join(src,'index.html'); rel=rel.rstrip('/')+'/index.html'
    dst=sp(p)
    os.makedirs(os.path.dirname(dst),exist_ok=True) if os.path.dirname(dst) else None
    h=open(src,encoding='utf-8',errors='replace').read()
    def fix(mm):
        attr,u=mm.group(1),mm.group(2)
        base=u.split('?')[0].split('#')[0]
        if not base or base.startswith(('http','//','#','mailto:','tel:','data:','javascript:')): return mm.group(0)
        tgt='/'+posixpath.normpath(posixpath.join(posixpath.dirname(rel),base)).lstrip('./')
        if tgt in assets:
            rest=u[len(base):]
            return f'{attr}="{assets[tgt]}{rest}"'
        return mm.group(0)
    h=re.sub(r'(href|src)="([^"]+)"',fix,h)
    # سكربت المعاينة <img id="lbimg"> بدون src: نفس إصلاح الموقع (data-URI شفاف)
    h=re.sub(r'<img(?![^>]*\bsrc=)([^>]*)>', lambda m: '<img src="data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7" width="1" height="1"'+m.group(1)+'>', h)
    open(dst,'w',encoding='utf-8').write(h)
# write assets
for tgt,newp in assets.items():
    d=sp(newp); os.makedirs(os.path.dirname(d),exist_ok=True)
    shutil.copy2(st(tgt),d)
print(f"pages={len(pages)} assets={len(assets)} seeds={len(seeds)}")
