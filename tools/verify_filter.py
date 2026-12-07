import subprocess, re, html, json, os, sys

ROOT = '/downloads/site'
root = '/tmp/verify_root'
page = sys.argv[1] if len(sys.argv) > 1 else 'index.html'

JS = """<script>window.addEventListener('load',function(){setTimeout(function(){
var out={chips:[]};
var cards=[].slice.call(document.querySelectorAll('.card[data-cat]'));
out.cards=cards.length;
var chips=[].slice.call(document.querySelectorAll('.chip[data-c]'));
chips.forEach(function(b){
  b.click();
  var vis=cards.filter(function(c){return !c.hidden && c.offsetParent!==null}).length;
  out.chips.push({label:b.textContent.trim(),data:b.getAttribute('data-c'),visible:vis});
});
if(chips[0])chips[0].click();
var pre=document.createElement('pre');pre.id='__v';pre.textContent=JSON.stringify(out);document.documentElement.appendChild(pre);
},900)});</script>"""

os.makedirs(root, exist_ok=True)
if not os.path.islink(os.path.join(root, 'style.css')):
    for name in os.listdir(ROOT):
        if name in ('.git', 'build', 'node_modules') or name.endswith('.html'):
            continue
        try:
            os.symlink(os.path.join(ROOT, name), os.path.join(root, name))
        except FileExistsError:
            pass

h = open(os.path.join(ROOT, page), encoding='utf-8').read().replace('</head>', JS + '\n</head>', 1)
open(os.path.join(root, page), 'w', encoding='utf-8').write(h)
o = subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu',
                    '--window-size=1280,900', '--virtual-time-budget=6000', '--dump-dom',
                    'file://' + os.path.join(root, page)], capture_output=True, text=True, timeout=110).stdout
m = re.search(r'<pre id="__v">(.*?)</pre>', o, re.S)
if not m:
    print('مفيش نتيجة')
    sys.exit(1)
d = json.loads(html.unescape(m.group(1)))
print('كروت في الصفحة:', d['cards'])
for c in d['chips']:
    num = re.search(r'\((\d+)\)', c['label'])
    num = int(num.group(1)) if num else None
    ok = 'مطابق' if num == c['visible'] else 'مختلف'
    print(f"  {c['label']:28} | ظاهر بعد الدوس: {c['visible']:3} | {ok}")
