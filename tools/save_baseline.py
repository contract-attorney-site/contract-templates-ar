import json,re,subprocess,hashlib,os,time,importlib.util
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ThreadPoolExecutor
BASE="https://arabiccontracts.com"
spec=importlib.util.spec_from_file_location("wpd", os.path.join(ROOT,"tools","word_page_diff.py"))
w=importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
st=json.load(open(os.path.join(ROOT,".gate","state.json")))
stamp=time.strftime("%Y%m%d-%H%M")
out=os.path.join(ROOT,"baseline",stamp); os.makedirs(out,exist_ok=True)
def curl(u,t=25):
    p=subprocess.run(["curl","-sS","-L","-m",str(t),"-A","Mozilla/5.0","-o","-","-w","\n@@%{http_code}",u],capture_output=True)
    o=p.stdout.decode("utf-8","ignore")
    if "\n@@" in o:
        b,c=o.rsplit("\n@@",1); return b,int(c or 0)
    return o,0
def one(item):
    k,v=item; html,code=curl(v["url"])
    text=" ".join(t for _,t in w.page_blocks(html)) if "#contract-fulltext" in html else ""
    return k,{"url":v["url"],"code":code,"bytes":len(html),"sha":hashlib.sha256(html.encode()).hexdigest()[:16],
              "text_sha":hashlib.sha256(w.norm(text).encode()).hexdigest()[:16],"text_words":len(w.norm(text).split()),
              "cards":len(re.findall(r'<article class="card"',html))}
with ThreadPoolExecutor(20) as ex: rows=dict(ex.map(one,st["pages"].items()))
json.dump({"stamp":stamp,"pages":rows},open(out+"/index.json","w"),ensure_ascii=False,indent=1)
print("baseline saved:",out,len(rows),"pages")
