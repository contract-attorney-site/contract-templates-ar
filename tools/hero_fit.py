#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""قياس فعلي بالبكسل: أقل مسافة بين آخر حرف في أي سطر داخل صندوق الهيرو وحد الصندوق الذهبي.
الحد الذهبي مرسوم بـ outline-offset:-14px، فحد الصندوق = مستطيل .hero ناقص 14px.
الاستخدام: python3 tools/hero_fit.py en/legal-fees-contract.html 390 [16]
"""
import sys, os, re, json, subprocess, threading, functools, http.server

CHROME = os.environ.get('CHROME_BIN') or 'google-chrome-stable'
INSET = 14

WRAP = """<!doctype html><html><head><meta charset="utf-8"><style>html,body{margin:0}iframe{border:0;display:block}</style></head>
<body><iframe id="f" src="/%s" style="width:%dpx;height:1200px"></iframe>
<script>setTimeout(function(){var f=document.getElementById('f'),d=f.contentDocument,out=[];
[].forEach.call(d.querySelectorAll('.hero'),function(h){
 var hr=h.getBoundingClientRect(),box={l:hr.left+%d,r:hr.right-%d,t:hr.top+%d,b:hr.bottom-%d};
 [].forEach.call(h.querySelectorAll('h1,p,li,a,span'),function(el){
  if(!el.textContent.trim())return;
  var rg=d.createRange();rg.selectNodeContents(el);
  var rects=[].slice.call(rg.getClientRects()).filter(function(r){return r.width>0&&r.height>0});
  if(!rects.length)return;
  var mr=Math.max.apply(null,rects.map(function(r){return r.right}));
  var ml=Math.min.apply(null,rects.map(function(r){return r.left}));
  out.push({tag:el.tagName,cls:el.className||'',txt:el.textContent.trim().slice(0,34),
            right:Math.round((box.r-mr)*10)/10,left:Math.round((ml-box.l)*10)/10});
 });});
var m=document.createElement('div');m.id='MEAS';m.textContent=JSON.stringify(out);
document.body.appendChild(m)},2500)</script></body></html>"""


def main():
    page = sys.argv[1]
    width = int(sys.argv[2]) if len(sys.argv) > 2 else 390
    need = float(sys.argv[3]) if len(sys.argv) > 3 else 16.0
    root = os.getcwd()

    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=root))
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    port = srv.server_address[1]
    open(os.path.join(root, '.fit.html'), 'w', encoding='utf-8').write(
        WRAP % (page, width, INSET, INSET, INSET, INSET))
    try:
        out = subprocess.run([CHROME, '--headless=new', '--no-sandbox', '--disable-gpu',
                              '--hide-scrollbars', '--user-data-dir=/tmp/fitprof',
                              '--virtual-time-budget=8000', '--window-size=%d,1200' % (width + 40),
                              '--dump-dom', 'http://127.0.0.1:%d/.fit.html' % port],
                             capture_output=True, text=True, timeout=120).stdout
    finally:
        p = os.path.join(root, '.fit.html')
        if os.path.exists(p):
            os.remove(p)
        srv.shutdown()
    m = re.search(r'id="MEAS">(\[.*?\])</div>', out, re.S)
    rows = json.loads(m.group(1)) if m else []
    if not rows:
        print('NO MEASUREMENT', page)
        return 2
    worst = min(min(r['right'], r['left']) for r in rows)
    for r in sorted(rows, key=lambda r: min(r['right'], r['left'])):
        print('%-4s %-28s right=%6.1f left=%6.1f  %s' % (r['tag'], r['cls'][:28], r['right'], r['left'], r['txt']))
    print('%s @%dpx  worst clearance %.1fpx  %s' % (page, width, worst, 'OK' if worst >= need else 'FAIL <%.0fpx' % need))
    return 0 if worst >= need else 1


if __name__ == '__main__':
    raise SystemExit(main())
