import subprocess, re, html, json

# 1) انسخ قواعد المحاذاة المضافة آخر style.css إلى home-ds.css (اللي بيستخدمه الرئيسية والكتالوج)
s = open('style.css', encoding='utf-8').read()
i = s.find('/* 2026-12-07: محاذاة نص الكروت')
tail = s[i:] if i > 0 else ''
h = open('home-ds.css', encoding='utf-8').read()
if 'محاذاة نص الكروت' not in h:
    open('home-ds.css', 'w', encoding='utf-8').write(h + '\n' + tail)
print('اتنسخ', len(tail), 'حرف إلى home-ds.css')

# 2) قياس
JS = """<script>window.addEventListener('load',function(){setTimeout(function(){
var s=document.querySelector('.stat2');var out={stat2:s?getComputedStyle(s).textAlign:null};
var cards=[].slice.call(document.querySelectorAll('.card'));
out.centered=cards.filter(function(c){var t=c.querySelector('h3,p');return t&&getComputedStyle(t).textAlign==='center'}).length;
out.cards=cards.length;var pop=document.querySelector('.popular ul');out.pop=pop?pop.children.length:0;
var pre=document.createElement('pre');pre.id='__z';pre.textContent=JSON.stringify(out);document.documentElement.appendChild(pre)},700)});</script>"""
h2 = open('index.html', encoding='utf-8').read().replace('</head>', JS + '\n</head>', 1)
open('/tmp/probe_root/index.html', 'w', encoding='utf-8').write(h2)
o = subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu',
                    '--window-size=1280,900', '--virtual-time-budget=4000', '--dump-dom',
                    'file:///tmp/probe_root/index.html'], capture_output=True, text=True, timeout=90).stdout
m = re.search(r'<pre id="__z">(.*?)</pre>', o, re.S)
print(json.dumps(json.loads(html.unescape(m.group(1))), ensure_ascii=False) if m else 'مفيش')
