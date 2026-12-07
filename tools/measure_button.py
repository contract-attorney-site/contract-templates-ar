#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import subprocess, re, sys
WRAP = """<!doctype html><html><head><meta charset="utf-8"><style>html,body{margin:0}iframe{width:390px;height:900px;border:0}</style></head>
<body><iframe id="f" src="FILE"></iframe>
<script>
document.getElementById('f').addEventListener('load', function(){
  var d=this.contentDocument, w=this.contentWindow;
  var a=d.querySelector('.dlwrap a');
  if(!a){ document.title='B|NONE'; return; }
  var r=a.getBoundingClientRect();
  var top=Math.round(r.top + (w.pageYOffset||d.documentElement.scrollTop));
  var h2=d.querySelector('main h2');
  var h2top = h2? Math.round(h2.getBoundingClientRect().top + (w.pageYOffset||0)) : -1;
  document.title='B|top='+top+'|h='+Math.round(r.height)+'|h2='+h2top+'|page='+Math.round(d.documentElement.scrollHeight);
});
</script></body></html>"""
for page in sys.argv[1:]:
    open('/tmp/b.html','w',encoding='utf-8').write(WRAP.replace('FILE','file:///tmp/live4/'+page))
    r=subprocess.run(['/usr/bin/google-chrome','--headless','--disable-gpu','--no-sandbox','--allow-file-access-from-files','--window-size=1200,1000','--virtual-time-budget=5000','--dump-dom','file:///tmp/b.html'],capture_output=True,text=True)
    m=re.search(r'<title>([^<]*)</title>',r.stdout)
    print('%-40s %s'%(page,(m.group(1) if m else 'NO')))
