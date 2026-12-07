#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يعدد كل جداول #contract-fulltext على ٣٩٠: عرض الجدول وأقل عرض خلية."""
import subprocess, re, sys

WRAP = """<!doctype html><html><head><meta charset="utf-8"><style>html,body{margin:0}iframe{width:390px;height:1200px;border:0}</style></head>
<body><iframe id="f" src="FILE"></iframe>
<script>
document.getElementById('f').addEventListener('load', function(){
  try{
    var d=this.contentDocument, out=[];
    var ts=d.querySelectorAll('#contract-fulltext table, main table');
    for(var i=0;i<ts.length;i++){
      var t=ts[i], r=t.getBoundingClientRect();
      var head=t.querySelector('thead'), first=head?head.querySelector('tr'):t.querySelector('tr');
      var cells=first?first.children:[], minw=99999, n=cells.length;
      for(var j=0;j<cells.length;j++){ minw=Math.min(minw, Math.round(cells[j].getBoundingClientRect().width)); }
      var sc=t.closest('.ft-scroll');
      out.push((i+1)+':w'+Math.round(r.width)+'/c'+n+'/min'+minw+(sc?'/scroll':'/NO-SCROLL')+(t.classList.contains('ft-wide')?'/wide':''));
    }
    document.title='T|'+d.documentElement.scrollWidth+'|'+out.join(' ');
  }catch(e){ document.title='ERR|'+e.message; }
});
</script></body></html>"""

for page in sys.argv[1:]:
    open('/tmp/wrap2.html','w',encoding='utf-8').write(WRAP.replace('FILE','file:///tmp/live4/'+page))
    r = subprocess.run(['/usr/bin/google-chrome','--headless','--disable-gpu','--no-sandbox',
                        '--allow-file-access-from-files','--window-size=1200,1200',
                        '--virtual-time-budget=6000','--dump-dom','file:///tmp/wrap2.html'],
                       capture_output=True, text=True)
    m = re.search(r'<title>([^<]*)</title>', r.stdout)
    print('%-34s %s' % (page, (m.group(1) if m else 'NO')[:230]))
