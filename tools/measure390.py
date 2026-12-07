#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يقيس عرض الصفحة على ٣٩٠ فعليًا: الصفحة تُحمَّل داخل iframe بعرض ٣٩٠."""
import subprocess, re, sys, json

WRAP = """<!doctype html><html><head><meta charset="utf-8"><style>html,body{margin:0;padding:0}iframe{width:390px;height:900px;border:0}</style></head>
<body><iframe id="f" src="FILE"></iframe>
<script>
document.getElementById('f').addEventListener('load', function(){
  try{
    var d = this.contentDocument, w = this.contentWindow;
    var vw = 390, bad = [], all = d.querySelectorAll('body *');
    for (var i=0;i<all.length;i++){
      var e=all[i], r=e.getBoundingClientRect();
      if (e.closest('.ft-scroll')) continue;
      if (e.classList && e.classList.contains('skip')) continue;
      if (r.width > vw + 1 || r.right > vw + 1){
        var cls=(e.className&&e.className.toString)?e.className.toString().slice(0,24):'';
        bad.push(e.tagName.toLowerCase()+'.'+cls+'['+Math.round(r.width)+'/'+Math.round(r.right)+']');
      }
    }
    var sc = d.querySelectorAll('.ft-scroll'), scrollable = 0, scmax = 0;
    for (var j=0;j<sc.length;j++){ if (sc[j].scrollWidth > sc[j].clientWidth + 1) { scrollable++; scmax = Math.max(scmax, sc[j].scrollWidth); } }
    document.title='M|'+d.documentElement.scrollWidth+'|'+d.body.scrollWidth+'|'+w.innerWidth+'|'+bad.length+'|'+bad.slice(0,5).join(' ')+' ~ft-scroll='+sc.length+' قابلة_للسحب='+scrollable+' أقصى_داخلي='+scmax;
  }catch(err){ document.title='ERR|'+err.message; }
});
</script></body></html>"""

for page in sys.argv[1:]:
    open('/tmp/wrap.html','w',encoding='utf-8').write(WRAP.replace('FILE','file:///tmp/live4/'+page))
    r = subprocess.run(['/usr/bin/google-chrome','--headless','--disable-gpu','--no-sandbox',
                        '--allow-file-access-from-files','--window-size=1200,1000',
                        '--virtual-time-budget=6000','--dump-dom','file:///tmp/wrap.html'],
                       capture_output=True, text=True)
    m = re.search(r'<title>([^<]*)</title>', r.stdout)
    t = m.group(1) if m else 'NO MEASURE'
    if t.startswith('M|'):
        p = t[2:].split('|')
        print('%-32s scrollW=%-4s vw=%-4s متجاوز_بره_الحاوية=%-3s %s' % (page, p[0], p[2], p[3], p[4][:200] if len(p)>4 else ''))
    else:
        print('%-34s %s' % (page, t[:120]))
