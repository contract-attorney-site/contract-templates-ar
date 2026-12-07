#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة قبل الدفع: كل صفحة عقد لازم يكون فيها رابط /files/ واحد على الأقل،
وزر ظاهر مقاسه ≥150×40 وخلفيته غير شفافة، والملف المربوط موجود في files/.

القياس حقيقي داخل متصفح بعرض 390 (نفس عرض الموبايل)، مش مجرد وجود <a class="cta">.
"""
import os, re, sys, json, subprocess, threading, functools, http.server

PAGES = [
    ('social-media-management.html', 'social-media-management'),
    ('full-time.html', 'full-time'),
    ('free-work.html', 'free-work'),
    ('nda-mutual.html', 'nda-mutual'),
    ('marketing-services.html', 'marketing-services'),
    ('residential-lease.html', 'residential-lease'),
    ('commercial-lease.html', 'commercial-lease'),
    ('partnership-contract.html', 'partnership-contract'),
    ('agency-contract.html', 'agency-contract'),
    ('property-sale-contract.html', 'property-sale-contract'),
    ('legal-fees-contract.html', 'legal-fees-contract'),
    ('en/legal-fees-contract.html', 'en/legal-fees-contract'),
    ('en/cleaning-services-contract.html', 'en/cleaning-services-contract'),
    ('en/nda-mutual.html', 'en/nda-mutual'),
]
CHROME = os.environ.get('CHROME_BIN') or 'google-chrome-stable'
WIDTH = int(sys.argv[1]) if len(sys.argv) > 1 else 390

WRAP = """<!doctype html><html><head><meta charset="utf-8"><style>html,body{margin:0}iframe{border:0;display:block}</style></head>
<body><iframe id="f" src="%s" style="width:%dpx;height:900px"></iframe>
<script>setTimeout(function(){var f=document.getElementById('f'),d=f.contentDocument;
var as=[].slice.call(d.querySelectorAll('a[href^="/files/"]')),bw=0,bh=0,bg='',href='';
as.forEach(function(a){var r=a.getBoundingClientRect(),s=getComputedStyle(a);
 if(r.width*r.height>=bw*bh){bw=r.width;bh=r.height;bg=s.backgroundColor;href=a.getAttribute('href')}});
var m=document.createElement('div');m.id='MEAS';
m.textContent=JSON.stringify({n:as.length,w:Math.round(bw),h:Math.round(bh),bg:bg,href:href,sw:d.documentElement.scrollWidth});
document.body.appendChild(m)},2600)</script></body></html>"""


class Server(http.server.ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True

    def handle_error(self, request, client_address):
        pass


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve(root):
    handler = functools.partial(Quiet, directory=root)
    httpd = Server(('127.0.0.1', 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def measure(root, page, port):
    wrap = os.path.join(root, '.gate-frame.html')
    open(wrap, 'w', encoding='utf-8').write(WRAP % (page, WIDTH))
    try:
        out = subprocess.run([CHROME, '--headless=new', '--no-sandbox', '--disable-gpu',
                              '--hide-scrollbars', '--user-data-dir=/tmp/gateprof',
                              '--virtual-time-budget=8000', '--window-size=520,900',
                              '--dump-dom', 'http://127.0.0.1:%d/.gate-frame.html' % port],
                             capture_output=True, text=True, timeout=90).stdout
    finally:
        if os.path.exists(wrap):
            os.remove(wrap)
    m = re.search(r'id="MEAS">(\{.*?\})</div>', out, re.S)
    if not m:
        return None
    return json.loads(m.group(1))


def main():
    root = os.getcwd()
    httpd = serve(root)
    port = httpd.server_address[1]
    rows, fails = [], []
    try:
        for page, slug in PAGES:
            if not os.path.exists(os.path.join(root, page)):
                rows.append((page, 'MISSING', '-', '-', 'FAIL page missing'))
                fails.append(page)
                continue
            r = measure(root, page, port)
            if r is None:
                rows.append((page, '-', '-', '-', 'FAIL no measurement'))
                fails.append(page)
                continue
            fname = r['href'].replace('/files/', '') if r['href'].startswith('/files/') else ''
            file_ok = bool(fname) and os.path.exists(os.path.join(root, 'files', fname))
            bg = (r['bg'] or '').replace(' ', '')
            bg_ok = bg not in ('', 'transparent', 'rgba(0,0,0,0)')
            ok = r['n'] >= 1 and r['w'] >= 150 and r['h'] >= 40 and bg_ok and file_ok and r['sw'] <= WIDTH
            note = 'OK'
            if not ok:
                fails.append(page)
                note = 'FAIL'
                if r['n'] < 1:
                    note += ' no /files/ link'
                if r['w'] < 150 or r['h'] < 40:
                    note += ' button too small'
                if not bg_ok:
                    note += ' transparent bg'
                if not file_ok:
                    note += ' file missing (%s)' % (fname or 'no href')
                if r['sw'] > WIDTH:
                    note += ' overflow=%d' % r['sw']
            rows.append((page, str(r['n']), '%dx%d' % (r['w'], r['h']), bg or '-', note))
    finally:
        httpd.shutdown()
    print('width %d' % WIDTH)
    print('%-30s %-6s %-9s %-18s %s' % ('page', 'links', 'button', 'background', 'result'))
    for row in rows:
        print('%-30s %-6s %-9s %-18s %s' % row)
    print(('GATE FAIL: ' + ', '.join(fails)) if fails else 'GATE OK: %d/%d @%dpx' % (len(PAGES) - len(fails), len(PAGES), WIDTH))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
