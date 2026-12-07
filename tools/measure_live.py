import subprocess, re, html, json, sys

URL = sys.argv[1] if len(sys.argv) > 1 else 'https://arabiccontracts.com/catalog.html'
WIDTH = int(sys.argv[2]) if len(sys.argv) > 2 else 390
SHOT = sys.argv[3] if len(sys.argv) > 3 else '/downloads/catalog-390-live.png'

WRAP = """<!doctype html><html><head><meta charset="utf-8"><style>body{margin:0;background:#999}
iframe{width:%dpx;height:2600px;border:0;display:block;background:#fff}</style></head><body>
<iframe id="f" src="%s"></iframe>
<script>
document.getElementById('f').addEventListener('load', function(){
 setTimeout(function(){
  var w=document.getElementById('f').contentWindow, d=w.document;
  var cards=[].slice.call(d.querySelectorAll('#grid .card'));
  var vis=cards.filter(function(c){var r=c.getBoundingClientRect();return r.height>0&&c.offsetParent!==null&&!c.hasAttribute('hidden')});
  var first=cards[0];
  var more=d.querySelector('#more');
  var out={
    viewport:w.innerWidth,
    total_cards:cards.length,
    visible_cards:vis.length,
    first_card_height:first?Math.round(first.getBoundingClientRect().height):null,
    first_card_top:first?Math.round(first.getBoundingClientRect().top+w.scrollY):null,
    more_button_text:more?more.textContent.trim().slice(0,60):null,
    more_visible:more?getComputedStyle(more).display!=='none':false,
    counter:(d.querySelector('.shown-count')||{}).textContent||null,
    header_height:Math.round((d.querySelector('header.top')||d.querySelector('header')||{getBoundingClientRect:function(){return{height:0}}}).getBoundingClientRect().height),
    english_in_nav:/English/i.test((d.querySelector('nav')||{textContent:''}).textContent),
    english_anywhere:/\\bEnglish\\b/.test(d.body.innerText),
    langsw_nodes:d.querySelectorAll('.langsw').length,
    doc_height:Math.round(d.documentElement.scrollHeight)
  };
  var pre=document.createElement('pre');pre.id='__q';pre.textContent=JSON.stringify(out);
  document.body.appendChild(pre);
 },2500);
});
</script></body></html>""" % (WIDTH, URL)

open('/tmp/measure.html', 'w', encoding='utf-8').write(WRAP)
o = subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu',
                    '--allow-file-access-from-files', '--hide-scrollbars',
                    '--window-size=430,2600', '--virtual-time-budget=15000', '--dump-dom',
                    'file:///tmp/measure.html'], capture_output=True, text=True, timeout=120).stdout
m = re.search(r'<pre id="__q">(.*?)</pre>', o, re.S)
print(json.dumps(json.loads(html.unescape(m.group(1))) if m else 'NO DATA', ensure_ascii=False, indent=1))

subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu',
                '--allow-file-access-from-files', '--hide-scrollbars',
                '--window-size=430,900', '--virtual-time-budget=15000',
                '--screenshot=' + SHOT, 'file:///tmp/measure.html'], capture_output=True, timeout=120)
print('shot:', SHOT)
