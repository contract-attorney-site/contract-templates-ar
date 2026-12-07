#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يقيس على ٣٩٠ لكل صفحات النماذج: سكرول أفقي (١٣٥)، أقل حجم خط جدول (١٣٧)، عرض العمود الأول (١٣٤)."""
import subprocess, json, sys, glob, os, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROME = 'google-chrome'
BATCH = int(sys.argv[1]) if len(sys.argv) > 1 else 30


def wrap(files):
    return """<!doctype html><html><head><meta charset="utf-8"><style>iframe{width:390px;height:900px;border:0}</style></head>
<body><div id="host"></div><pre id="out"></pre><script>
var files=%s, i=0, res={};
function next(){
  if(i>=files.length){document.getElementById('out').textContent=JSON.stringify(res);return;}
  var name=files[i];
  var f=document.createElement('iframe'); f.width=390; f.height=900;
  document.getElementById('host').appendChild(f);
  f.addEventListener('load', function(){
    try{
      var d=f.contentDocument, w=390, over=[];
      var all=d.querySelectorAll('body *');
      for(var k=0;k<all.length;k++){var e=all[k];
        if(e.closest('.ft-scroll'))continue;
        var r=e.getBoundingClientRect();
        if(r.width>w+1||r.right>w+1){var c=(e.className&&e.className.toString)?e.className.toString().slice(0,20):'';
          over.push(e.tagName.toLowerCase()+'.'+c+'['+Math.round(r.width)+']');}
      }
      var ft=d.querySelector('#contract-fulltext');
      var minf=99, col=null;
      if(ft){
        var tds=ft.querySelectorAll('td,th');
        for(var j=0;j<tds.length;j++){var fs=parseFloat(getComputedStyle(tds[j]).fontSize);if(fs<minf)minf=fs;}
        var t=ft.querySelector('table');
        if(t){var tw=t.getBoundingClientRect().width, c0=t.querySelector('tr td, tr th');
          if(c0&&tw>0) col=Math.round(c0.getBoundingClientRect().width/tw*100);}
      }
      res[name]={overflow:over.slice(0,5), overflow_n:over.length, min_font:minf, col1_pct:col};
    }catch(err){res[name]={error:String(err).slice(0,60)};}
    i++; setTimeout(next, 30);
  });
  f.src=name;
}
next();
</script></body></html>""" % (json.dumps(files),)


def main():
    pages = [p for p in sorted(glob.glob(os.path.join(ROOT, '*.html')))
             if 'id="contract-fulltext"' in open(p, encoding='utf-8').read()]
    out = {}
    for s in range(0, len(pages), BATCH):
        chunk = pages[s:s + BATCH]
        files = ['file://' + p for p in chunk]
        html = wrap(files)
        with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False, encoding='utf-8') as fh:
            fh.write(html); path = fh.name
        try:
            r = subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--no-sandbox',
                                '--virtual-time-budget=25000', '--dump-dom', 'file://' + path],
                               capture_output=True, text=True, timeout=180)
            m = r.stdout.split('<pre id="out">')[-1].split('</pre>')[0]
            out.update(json.loads(m or '{}'))
        except Exception as e:
            print('batch fail', s, e)
        os.unlink(path)
    json.dump(out, open('/tmp/a390.json', 'w'), ensure_ascii=False)
    bad_ov = [k for k, v in out.items() if v.get('overflow_n')]
    small = [k for k, v in out.items() if v.get('min_font', 99) < 14]
    narrow = [k for k, v in out.items() if v.get('col1_pct') is not None and v['col1_pct'] < 40]
    print('صفحات مقاسة: %d | سكرول أفقي: %d | خط جدول <14px: %d | عمود أول <40%%: %d' %
          (len(out), len(bad_ov), len(small), len(narrow)))
    for k in bad_ov[:5]:
        print('  سكرول:', k, out[k]['overflow'][:2])
    for k in small[:5]:
        print('  خط:', k, out[k]['min_font'])
    for k in narrow[:5]:
        print('  عمود:', k, out[k]['col1_pct'])


if __name__ == '__main__':
    main()
