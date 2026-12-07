import subprocess, re, html, json, os, sys

ROOT = '/downloads/site'
root = '/tmp/align_root'

JS = """<script>window.addEventListener('load',function(){setTimeout(function(){
var cards=[].slice.call(document.querySelectorAll('.card')).slice(0,40);
var bad=[],checked=0;
cards.forEach(function(c){
  var h=c.querySelector('h3'); if(!h) return;
  var base=Math.round(h.getBoundingClientRect().right);
  [].slice.call(c.querySelectorAll('p,span,a.btn,button,.tag,.cd,.row')).forEach(function(el){
    var cs=getComputedStyle(el); if(cs.display==='none'||el.getBoundingClientRect().width===0) return;
    checked++;
    var r=Math.round(el.getBoundingClientRect().right);
    var d=Math.abs(r-base);
    if(d>1 && !el.classList.contains('thumb')) bad.push({t:(el.className||el.tagName).toString().slice(0,24),right:r,base:base,d:d});
  });
});
var pre=document.createElement('pre');pre.id='__a';
pre.textContent=JSON.stringify({cards:cards.length,checked:checked,bad:bad.slice(0,12),badCount:bad.length,inner:window.innerWidth});
document.documentElement.appendChild(pre);},900)});</script>"""

os.makedirs(root, exist_ok=True)
if not os.path.islink(os.path.join(root, 'style.css')):
    for name in os.listdir(ROOT):
        if name in ('.git', 'build', 'node_modules') or name.endswith('.html'):
            continue
        try:
            os.symlink(os.path.join(ROOT, name), os.path.join(root, name))
        except FileExistsError:
            pass


def run(page, width, frame=False):
    h = open(os.path.join(ROOT, page), encoding='utf-8').read().replace('</head>', JS + '\n</head>', 1)
    target = os.path.join(root, page)
    open(target, 'w', encoding='utf-8').write(h)
    if frame:
        wrap = '/tmp/align_frame.html'
        open(wrap, 'w', encoding='utf-8').write(
            '<!doctype html><meta charset="utf-8"><style>body{margin:0}iframe{border:0;width:%dpx;height:3000px;display:block}</style><iframe id="f" src="file://%s"></iframe><script>document.getElementById("f").addEventListener("load",function(){setTimeout(function(){var d=document.getElementById("f").contentDocument;var cards=[].slice.call(d.querySelectorAll(".card")).slice(0,40);var bad=[],checked=0;cards.forEach(function(c){var h=c.querySelector("h3");if(!h)return;var base=Math.round(h.getBoundingClientRect().right);[].slice.call(c.querySelectorAll("p,span,a.btn,button,.tag,.cd,.row")).forEach(function(el){var cs=d.defaultView.getComputedStyle(el);if(cs.display==="none"||el.getBoundingClientRect().width===0)return;checked++;var r=Math.round(el.getBoundingClientRect().right);if(Math.abs(r-base)>1&&!el.classList.contains("thumb"))bad.push({t:(el.className||el.tagName).toString().slice(0,24),right:r,base:base,d:Math.abs(r-base)})})});var pre=document.createElement("pre");pre.id="__a";pre.textContent=JSON.stringify({cards:cards.length,checked:checked,bad:bad.slice(0,12),badCount:bad.length,inner:window.innerWidth});document.documentElement.appendChild(pre)},900)})</script>' % (width, target))
        url = 'file://' + wrap
        win = (width + 110, 1200)
    else:
        url = 'file://' + target
        win = (width, 900)
    o = subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu',
                        '--window-size=%d,%d' % win, '--virtual-time-budget=6000', '--dump-dom', url],
                       capture_output=True, text=True, timeout=110).stdout
    m = re.search(r'<pre id="__a">(.*?)</pre>', o, re.S)
    if not m:
        return None
    return json.loads(html.unescape(m.group(1)))


for page in sys.argv[1:] or ['index.html']:
    for w in (390, 768, 1280):
        d = run(page, w, frame=(w < 500))
        if not d:
            print(f'{page} @{w}: مفيش نتيجة')
            continue
        print(f"{page} @{w}px | كروت مفحوصة: {d['cards']} | عناصر: {d['checked']} | عناصر بمحاذاة مختلفة: {d['badCount']}")
        for b in d['bad'][:5]:
            print('   ', b)
