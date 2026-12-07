#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import subprocess, re, sys, glob, json

pages = [f for f in glob.glob('**/*.html', recursive=True) if not f.startswith(('tools/','src/'))]
if '--tables' in sys.argv:
    pages = [f for f in pages if '<table' in open(f, encoding='utf-8', errors='ignore').read()]
pages.sort()
out = {}
BATCH = 6
for i in range(0, len(pages), BATCH):
    chunk = pages[i:i+BATCH]
    frames = ''.join('<iframe src="file:///tmp/live4/%s" width="390" height="800"></iframe>' % p for p in chunk)
    js = """
<script>
var files = %s;
var done = 0, res = {};
function check(){
  var fs = document.querySelectorAll('iframe');
  for (var k=0;k<fs.length;k++){
    var f = fs[k]; if (f.dataset.done) continue;
    try{
      var d = f.contentDocument; if (!d || !d.body) continue;
      var vw = 390, bad = 0;
      var all = d.querySelectorAll('body *');
      for (var i=0;i<all.length;i++){
        var e=all[i], r=e.getBoundingClientRect();
        if (e.closest('.ft-scroll')) continue;
        if (e.classList && e.classList.contains('skip')) continue;
        if (r.width > vw+1 || r.right > vw+1) bad++;
      }
      res[files[k]] = d.documentElement.scrollWidth + '/' + bad;
      f.dataset.done = 1; done++;
    }catch(err){ res[files[k]] = 'ERR'; f.dataset.done = 1; done++; }
  }
  if (done === fs.length){ document.title = 'S|' + JSON.stringify(res); }
}
setInterval(check, 300);
</script>""" % json.dumps(chunk, ensure_ascii=False)
    html = '<!doctype html><html><head><meta charset="utf-8"><style>html,body{margin:0}iframe{border:0;display:block}</style></head><body>' + frames + js + '</body></html>'
    open('/tmp/sweep.html','w',encoding='utf-8').write(html)
    r = subprocess.run(['/usr/bin/google-chrome','--headless','--disable-gpu','--no-sandbox',
                        '--allow-file-access-from-files','--window-size=1400,1000',
                        '--virtual-time-budget=15000','--dump-dom','file:///tmp/sweep.html'],
                       capture_output=True, text=True)
    m = re.search(r'<title>S\|(\{.*?\})</title>', r.stdout, re.S)
    if not m:
        for p in chunk: out[p] = 'NO'
        continue
    try:
        out.update(json.loads(m.group(1)))
    except Exception:
        for p in chunk: out[p] = 'PARSE'
bad = [k for k,v in out.items() if str(v) in ('NO','ERR','PARSE')]
over = {k:v for k,v in out.items() if '/' in str(v) and int(str(v).split('/')[0]) > 391}
nonzero = {k:v for k,v in out.items() if '/' in str(v) and int(str(v).split('/')[1]) > 0}
print('صفحات مقاسة:', len(out))
print('فشل القياس:', len(bad), bad[:5])
print('scrollWidth>391:', len(over), list(over.items())[:8])
print('عناصر متجاوزة بره الحاوية:', len(nonzero), list(nonzero.items())[:8])
