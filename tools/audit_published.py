#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""فحص كل صفحات HTML المنشورة (مش build/) على 390 و1280.
بيشتغل على دفعات: --start/--count، و--workers خيوط متوازية، وبيضيف النتائج على CSV.
الاستخدام: python3 tools/audit_published.py --start 0 --count 60
           python3 tools/audit_published.py --reset   (يمسح CSV ويبدأ من الأول)
"""
import argparse, csv, glob, html as htmlmod, json, os, re, shutil, subprocess
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = '/tmp/audit'
OUT_CSV = os.path.join(ROOT, 'AUDIT-PUBLISHED.csv')
CHROME = 'google-chrome'

INJECT = """<script>window.__errs=[];window.addEventListener('error',function(e){window.__errs.push(String((e&&e.message)||e))});window.addEventListener('unhandledrejection',function(e){window.__errs.push('rejection:'+String(e.reason))});(function(){var _ce=console.error;console.error=function(){window.__errs.push([].slice.call(arguments).join(' ').slice(0,200));_ce.apply(console,arguments)}})();
window.addEventListener('load',function(){setTimeout(function(){var r={};
r.w=window.innerWidth;r.overflow=Math.max(0,document.documentElement.scrollWidth-window.innerWidth);
r.words=((document.body&&document.body.innerText)||'').trim().split(/\\s+/).filter(Boolean).length;
r.broken=[].slice.call(document.images).filter(function(i){return i.complete&&i.naturalWidth===0}).map(function(i){return (i.currentSrc||i.src||'').slice(-70)});
r.errs=(window.__errs||[]).slice(0,6);
r.empty=[];[].slice.call(document.querySelectorAll('body *')).forEach(function(el){if(el.children.length)return;var t=(el.textContent||'').trim();if(t==='()'||t==='—'||t==='-'){r.empty.push(t)}});
r.wide=[];[].slice.call(document.querySelectorAll('main *, body > *')).forEach(function(el){var p=el.parentElement;if(!p)return;var cs=getComputedStyle(el);if(cs.display==='none'||cs.visibility==='hidden'||cs.position==='fixed')return;if(cs.webkitLineClamp&&cs.webkitLineClamp!=='none')return;if(cs.textOverflow==='ellipsis')return;var pw=p.clientWidth,ow=el.scrollWidth;if(pw>0&&ow>pw+8){r.wide.push(((el.className||el.tagName)+'').slice(0,36)+':'+ow+'>'+pw)}});
r.wide=r.wide.slice(0,5);r.empty=r.empty.slice(0,5);
var pre=document.createElement('pre');pre.id='__audit';pre.textContent=JSON.stringify(r);document.documentElement.appendChild(pre);},400)});</script>"""

ap = argparse.ArgumentParser()
ap.add_argument('--start', type=int, default=0)
ap.add_argument('--count', type=int, default=0)
ap.add_argument('--workers', type=int, default=6)
ap.add_argument('--reset', action='store_true')
args = ap.parse_args()

pages = sorted(os.path.relpath(p, ROOT) for p in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True)
               if '/build/' not in p and '/.git/' not in p and '/node_modules/' not in p)
pages = pages[args.start:]
if args.count:
    pages = pages[:args.count]

root = os.path.join(TMP, 'root')
if not os.path.isdir(root):
    os.makedirs(root)
    for name in os.listdir(ROOT):
        if name in ('.git', 'build', 'node_modules'):
            continue
        src = os.path.join(ROOT, name)
        dst = os.path.join(root, name)
        if os.path.isdir(src):
            os.makedirs(dst, exist_ok=True)
            for sub in os.listdir(src):
                if sub.endswith('.html'):
                    continue
                try:
                    os.symlink(os.path.join(src, sub), os.path.join(dst, sub))
                except FileExistsError:
                    pass
        elif not name.endswith('.html'):
            try:
                os.symlink(src, dst)
            except FileExistsError:
                pass


def check(rel):
    out_rows = []
    src = os.path.join(ROOT, rel)
    dst = os.path.join(root, rel)
    os.makedirs(os.path.dirname(dst) or root, exist_ok=True)
    h = open(src, encoding='utf-8').read()
    h = h.replace('</head>', INJECT + '\n</head>', 1) if '</head>' in h else INJECT + h
    open(dst, 'w', encoding='utf-8').write(h)
    for size in (390, 1280):
        cmd = [CHROME, '--headless=new', '--no-sandbox', '--disable-gpu',
               f'--window-size={size},900', '--hide-scrollbars',
               '--virtual-time-budget=3000', '--dump-dom', 'file://' + dst]
        try:
            out = subprocess.run(cmd, capture_output=True, text=True, timeout=90).stdout
        except Exception as e:
            out_rows.append((rel, 'فشل تشغيل المتصفح', str(e)[:80], size)); continue
        m = re.search(r'<pre id="__audit">(.*?)</pre>', out, re.S)
        if not m:
            out_rows.append((rel, 'السكربت ماشتغلش', 'مفيش نتيجة قياس', size)); continue
        try:
            r = json.loads(htmlmod.unescape(m.group(1)))
        except Exception as e:
            out_rows.append((rel, 'نتيجة غير مقروءة', str(e)[:60], size)); continue
        if r.get('overflow', 0) > 0:
            out_rows.append((rel, 'تجاوز أفقي', f"{r['overflow']}px زيادة", size))
        for b in r.get('broken', []):
            out_rows.append((rel, 'صورة مكسورة', b, size))
        for e in r.get('errs', []):
            out_rows.append((rel, 'خطأ JS', e[:120], size))
        for e in r.get('empty', []):
            out_rows.append((rel, 'عنصر فاضي', repr(e), size))
        for w in r.get('wide', []):
            out_rows.append((rel, 'عنصر أوسع من حاويته', w, size))
        if r.get('words', 0) < 200 and not rel.startswith('en/'):
            out_rows.append((rel, 'نص أقل من 200 كلمة', f"{r['words']} كلمة", size))
    return out_rows


if args.reset and os.path.exists(OUT_CSV):
    os.remove(OUT_CSV)
new_file = not os.path.exists(OUT_CSV)

all_rows = []
with ThreadPoolExecutor(max_workers=args.workers) as ex:
    for res in ex.map(check, pages):
        all_rows.extend(res)

with open(OUT_CSV, 'a', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    if new_file:
        w.writerow(['صفحة', 'العيب', 'التفاصيل', 'المقاس'])
    w.writerows(all_rows)

print(f'دفعة: {len(pages)} صفحة (start={args.start}) | بنود: {len(all_rows)}')
from collections import Counter
for k, v in Counter(r[1] for r in all_rows).most_common():
    print(f'  {k}: {v}')
