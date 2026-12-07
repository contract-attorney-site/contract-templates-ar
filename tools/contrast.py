import sys,os,json,subprocess,threading,functools,http.server,re
PORT=8901
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',PORT),functools.partial(H,directory='/tmp/live3'))
srv.daemon_threads=True
threading.Thread(target=srv.serve_forever,daemon=True).start()
page=sys.argv[1]; w=int(sys.argv[2]) if len(sys.argv)>2 else 390
JS=r"""
<script>setTimeout(function(){
function lum(c){var m=c.match(/[\d.]+/g);if(!m)return null;var v=m.slice(0,3).map(function(x){x=parseFloat(x)/255;return x<=0.03928?x/12.92:Math.pow((x+0.055)/1.055,2.4)});return 0.2126*v[0]+0.7152*v[1]+0.0722*v[2]}
function effbg(el){var e=el;while(e){var b=getComputedStyle(e).backgroundColor;if(b&&b!=='rgba(0, 0, 0, 0)'&&b!=='transparent'){var m=b.match(/[\d.]+/g);if(!(m&&m.length>3&&parseFloat(m[3])===0))return b}e=e.parentElement}return 'rgb(255,255,255)'}
var out=[];
document.querySelectorAll('h2,h3,p,li').forEach(function(el){
  if(el.closest('#contract-fulltext'))return;
  if(!el.textContent.trim())return;
  var st=getComputedStyle(el),c=st.color,b=effbg(el),L1=lum(c),L2=lum(b);
  if(L1===null||L2===null)return;
  var r=(Math.max(L1,L2)+0.05)/(Math.min(L1,L2)+0.05);
  if(r<4.5)out.push({tag:el.tagName,txt:el.textContent.trim().slice(0,40),color:c,bg:b,ratio:Math.round(r*100)/100});
});
var m=document.createElement('div');m.id='MEAS';m.textContent=JSON.stringify(out);
document.body.appendChild(m)},2200)</script>
"""
open('/tmp/live3/_c.html','w',encoding='utf-8').write('<!doctype html><html><head><meta charset="utf-8"><style>html,body{margin:0}iframe{border:0;display:block}</style></head><body><iframe id="f" src="/%s" style="width:%dpx;height:1400px"></iframe>%s</body></html>'%(page,w,JS))
out=subprocess.run(['google-chrome-stable','--headless','--no-sandbox','--disable-gpu','--virtual-time-budget=6000','--dump-dom','http://127.0.0.1:%d/_c.html'%PORT],capture_output=True,text=True).stdout
mm=re.search(r'id="MEAS">(.*?)</div>',out,re.S)
data=json.loads(mm.group(1)) if mm else []
print(page,'width',w,'low-contrast nodes:',len(data))
seen=set()
for d in data:
    k=(d['tag'],d['txt'][:25])
    if k in seen: continue
    seen.add(k); print(' ',d['tag'],d['ratio'],d['color'],'on',d['bg'],'|',d['txt'])
srv.shutdown()
