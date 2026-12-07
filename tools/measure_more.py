import subprocess, re, html, json

WRAP = """<!doctype html><html><head><meta charset="utf-8"><style>body{margin:0}iframe{width:390px;height:2400px;border:0;display:block}</style></head><body>
<iframe id="f" src="file:///downloads/site/catalog.html"></iframe>
<script>
document.getElementById('f').addEventListener('load', function(){
 setTimeout(function(){
  var w=document.getElementById('f').contentWindow, d=w.document, out=[];
  [].slice.call(d.querySelectorAll('button,a,div,p,span')).forEach(function(el){
    var t=(el.textContent||'').trim();
    if(t.indexOf('شوف المزيد')>-1 || t.indexOf('متبقي')>-1 || /ظاهر\\s*\\d+/.test(t)){
      if(t.length>80) return;
      var cs=getComputedStyle(el), r=el.getBoundingClientRect();
      out.push({tag:el.tagName, cls:(el.className||'').toString().slice(0,40), id:el.id,
                text:t.slice(0,50), display:cs.display, visibility:cs.visibility, opacity:cs.opacity,
                h:Math.round(r.height), w:Math.round(r.width), top:Math.round(r.top+w.scrollY)});
    }
  });
  var pre=document.createElement('pre');pre.id='__q';pre.textContent=JSON.stringify(out,null,1);
  document.body.appendChild(pre);
 },2500);
});
</script></body></html>"""

open('/tmp/measure2.html', 'w', encoding='utf-8').write(WRAP)
o = subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu',
                    '--allow-file-access-from-files', '--hide-scrollbars',
                    '--window-size=430,2400', '--virtual-time-budget=15000', '--dump-dom',
                    'file:///tmp/measure2.html'], capture_output=True, text=True, timeout=120).stdout
m = re.search(r'<pre id="__q">(.*?)</pre>', o, re.S)
print(html.unescape(m.group(1))[:3000] if m else "NO DATA")
