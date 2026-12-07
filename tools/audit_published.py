#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""فحص كل صفحات HTML المنشورة (مش build/) على مقاسين: 390 و1280.
بيركّب نسخة مؤقتة من كل صفحة فيها سكربت قياس، يشغّل Chrome headless، ويقرأ النتيجة من الـDOM.
بيطلّع CSV: صفحة | العيب | التفاصيل | المقاس
الاستخدام: python3 tools/audit_published.py [--limit N]
"""
import argparse, csv, glob, html as htmlmod, json, os, re, shutil, subprocess, sys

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
var pre=document.createElement('pre');pre.id='__audit';pre.textContent=JSON.stringify(r);document.documentElement.appendChild(pre);},700)});</script>"""

ap = argparse.ArgumentParser()
ap.add_argument('--limit', type=int, default=0)
args = ap.parse_args()

pages = sorted(p for p in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True)
               if '/build/' not in p and '/.git/' not in p and '/node_modules/' not in p)
pages = [os.path.relpath(p, ROOT) for p in pages]
if args.limit:
    pages = pages[:args.limit]

if os.path.isdir(TMP):
    shutil.rmtree(TMP)
root = os.path.join(TMP, 'root')
os.makedirs(root)

# اربط كل حاجة مش HTML بالجذر المؤقت (أصول، ستايل، ملفات)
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
            os.symlink(os.path.join(src, sub), os.path.join(dst, sub))
    elif not name.endswith('.html'):
        os.symlink(src, dst)

rows = []
for rel in pages:
    src = os.path.join(ROOT, rel)
    dst = os.path.join(root, rel)
    os.makedirs(os.path.dirname(dst) or root, exist_ok=True)
    h = open(src, encoding='utf-8').read()
    h = h.replace('</head>', INJECT + '\n</head>', 1) if '</head>' in h else INJECT + h
    open(dst, 'w', encoding='utf-8').write(h)

    for size in (390, 1280):
        cmd = [CHROME, '--headless=new', '--no-sandbox', '--disable-gpu',
               f'--window-size={size},900', '--hide-scrollbars',
               '--virtual-time-budget=5000', '--dump-dom', 'file://' + dst]
        try:
            out = subprocess.run(cmd, capture_output=True, text=True, timeout=60).stdout
        except Exception as e:
            rows.append((rel, 'فشل تشغيل المتصفح', str(e)[:80], size)); continue
        m = re.search(r'<pre id="__audit">(.*?)</pre>', out, re.S)
        if not m:
            rows.append((rel, 'السكربت ماشتغلش', 'مفيش نتيجة قياس', size)); continue
        try:
            r = json.loads(htmlmod.unescape(m.group(1)))
        except Exception as e:
            rows.append((rel, 'نتيجة غير مقروءة', str(e)[:60], size)); continue
        if r.get('overflow', 0) > 0:
            rows.append((rel, 'تجاوز أفقي', f"{r['overflow']}px زيادة عن عرض الشاشة", size))
        for b in r.get('broken', []):
            rows.append((rel, 'صورة مكسورة', b, size))
        for e in r.get('errs', []):
            rows.append((rel, 'خطأ JS', e[:120], size))
        for e in r.get('empty', []):
            rows.append((rel, 'عنصر فاضي', repr(e), size))
        for w in r.get('wide', []):
            rows.append((rel, 'عنصر أوسع من حاويته', w, size))
        if r.get('words', 0) < 200 and not rel.startswith('en/'):
            rows.append((rel, 'نص أقل من 200 كلمة', f"{r['words']} كلمة", size))
    print('.', end='', flush=True)

with open(OUT_CSV, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['صفحة', 'العيب', 'التفاصيل', 'المقاس'])
    w.writerows(rows)

print(f'\nصفحات: {len(pages)} | بنود: {len(rows)} | CSV: {OUT_CSV}')
from collections import Counter
for k, v in Counter(r[1] for r in rows).most_common():
    print(f'  {k}: {v}')
