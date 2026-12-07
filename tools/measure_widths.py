#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import subprocess, re, sys

WRAP = """<!doctype html><html><head><meta charset="utf-8"><style>html,body{margin:0}iframe{border:0}</style></head>
<body><iframe id="f" src="FILE" width="W" height="1000"></iframe>
<script>
document.getElementById('f').addEventListener('load', function(){
  try{
    var d=this.contentDocument, w=this.contentWindow, vw=W, bad=[];
    var all=d.querySelectorAll('body *');
    for (var i=0;i<all.length;i++){
      var e=all[i], r=e.getBoundingClientRect();
      if (e.closest('.ft-scroll')) continue;
      if (e.classList && e.classList.contains('skip')) continue;
      if (r.width > vw + 1 || r.right > vw + 1){
        var cls=(e.className&&e.className.toString)?e.className.toString().slice(0,20):'';
        bad.push(e.tagName.toLowerCase()+'.'+cls);
      }
    }
    document.title='W|'+d.documentElement.scrollWidth+'|'+vw+'|'+bad.length+'|'+bad.slice(0,3).join(',');
  }catch(err){ document.title='ERR|'+err.message; }
});
</script></body></html>"""

page = sys.argv[1]
for width in (390, 768, 1280):
    open('/tmp/w.html','w',encoding='utf-8').write(WRAP.replace('FILE','file:///tmp/live4/'+page).replace('W',str(width)))
    r = subprocess.run(['/usr/bin/google-chrome','--headless','--disable-gpu','--no-sandbox',
                        '--allow-file-access-from-files','--window-size=1400,1200',
                        '--virtual-time-budget=5000','--dump-dom','file:///tmp/w.html'],
                       capture_output=True, text=True)
    m = re.search(r'<title>([^<]*)</title>', r.stdout)
    t = m.group(1) if m else 'NO'
    if t.startswith('W|'):
        p = t[2:].split('|')
        print('  %-34s %4d -> scrollW=%-5s متجاوز=%-3s %s' % (page, width, p[0], p[2], p[3][:80] if len(p)>3 else ''))
    else:
        print('  %-34s %4d -> %s' % (page, width, t[:80]))
