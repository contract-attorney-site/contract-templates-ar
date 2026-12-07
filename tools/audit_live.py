import json,re,subprocess,urllib.parse
from concurrent.futures import ThreadPoolExecutor
BASE="https://arabiccontracts.com"
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
st=json.load(open(os.path.join(ROOT,".gate","state.json")))
pages=st["pages"]
def curl(u,timeout=20):
    p=subprocess.run(["curl","-sS","-L","-m",str(timeout),"-A","Mozilla/5.0","-o","-","-w","\n@@%{http_code}",u],capture_output=True)
    out=p.stdout.decode("utf-8","ignore")
    if "\n@@" in out:
        b,c=out.rsplit("\n@@",1); return b,int(c or 0)
    return out,0
def one(item):
    k,v=item; url=v["url"]
    html,code=curl(url)
    og=None; tag=False
    m=re.search(r'<meta[^>]+property=["\']og:image["\'][^>]*>',html or "")
    if m:
        tag=True
        cm=re.search(r'content=["\']([^"\']+)["\']',m.group(0)); og=cm.group(1) if cm else None
    links=set()
    for h in set(re.findall(r'href="([^"#][^"]*)"',html or "")):
        if h.startswith(("mailto:","tel:","javascript:","data:","//")) or "/cdn-cgi/" in h: continue
        u=urllib.parse.urljoin(url,h).split("#")[0]
        if urllib.parse.urlparse(u).netloc.replace("www.","")!="arabiccontracts.com": continue
        links.add(u)
    return {"key":k,"url":url,"page_code":code,"tag":tag,"og":og,"links":sorted(links)}
with ThreadPoolExecutor(24) as ex: rows=list(ex.map(one,pages.items()))
print("pages",len(rows),"page_code!=200:",[r["key"] for r in rows if r["page_code"]!=200][:10])
uniq=sorted({u for r in rows for u in r["links"]})
ogurls={}
for r in rows:
    if r["og"]:
        c=r["og"]; ogurls[r["key"]]=c if c.startswith("http") else BASE+(c if c.startswith("/") else "/"+c)
targets=sorted(set(uniq)|set(ogurls.values()))
with ThreadPoolExecutor(24) as ex: codes=dict(zip(targets,ex.map(lambda u:curl(u)[1],targets)))
bad={u:c for u,c in codes.items() if c!=200 and c not in (429,503)}
ogb={"no_tag":[],"generic":[],"broken":[],"ok":[]}
for r in rows:
    k=r["key"]
    if not r["tag"] or not r["og"]: ogb["no_tag"].append(k); continue
    u=ogurls[k]
    if re.sub(r"[?#].*$","",u).rstrip("/").endswith(("og.jpg","og.png")) and codes.get(u)==200:
        ogb["generic"].append(k)
    elif codes.get(u)!=200 or codes.get(u,0) in (429,503):
        ogb["broken"].append((k,codes.get(u),u))
    else: ogb["ok"].append(k)
linkfails=[{"item":"٦-اللينكات","page":r["key"],"url":r["url"],"detail":"لينك داخلي بيرجع %s: %s"%(bad[u],u)}
           for r in rows for u in r["links"] if u in bad]
print("OG:",{k:len(v) for k,v in ogb.items()})
print("no_tag:",ogb["no_tag"][:6])
print("broken og:",ogb["broken"][:6])
print("bad links unique:",len(bad)); [print(" ",c,u) for u,c in list(bad.items())[:10]]
print("link fails pages:",len({f['page'] for f in linkfails}),"entries:",len(linkfails))
named={k:{"og":ogurls.get(k),"code":codes.get(ogurls.get(k,"")) if k in ogurls else None} for k in ("terms/index","nda","rent","index","agency-contract","commercial-lease")}
print("NAMED:",json.dumps(named,ensure_ascii=False))
json.dump({"rows":rows,"ogb":ogb,"linkfails":linkfails,"bad":bad,"codes":codes},open(os.path.join(ROOT,".gate","audit_live.json"),"w"),ensure_ascii=False,indent=1)
