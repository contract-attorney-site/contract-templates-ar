import glob,re,subprocess,datetime
ROOT='https://arabiccontracts.com'
EXD=('en/','templates/','files/','.github/','assets/','og/','node_modules/')
EXF=set(['404.html','googled47c16d407e5e39e.html'])
def lm(p):
    o=subprocess.run(['git','log','-1','--format=%cs','--',p],capture_output=True,text=True).stdout.strip()
    return o or datetime.date.today().isoformat()
urls=[]; sk=[0,0]
for f in sorted(glob.glob('**/*.html',recursive=True)):
    if f.startswith(EXD) or f in EXF: continue
    t=open(f,encoding='utf-8',errors='ignore').read()
    if re.search('http-equiv=.refresh',t,re.I): sk[0]+=1; continue
    if re.search('name=.robots.[^>]*noindex',t,re.I): sk[1]+=1; continue
    loc=ROOT+'/'+f[:-10] if f.endswith('index.html') else ROOT+'/'+f
    urls.append((loc,lm(f)))
urls.sort()
out=['<?xml version="1.0" encoding="UTF-8"?>','<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for u,d in urls: out.append('<url><loc>'+u+'</loc><lastmod>'+d+'</lastmod></url>')
out.append('</urlset>')
open('sitemap.xml','w',encoding='utf-8').write('\n'.join(out)+'\n')
print('urls',len(urls),'skip_redirect',sk[0],'skip_noindex',sk[1])
