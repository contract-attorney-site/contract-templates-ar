#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يقيس عناصر محددة في صفحة منشورة على عرض معين ويرجّع JSON (ألوان، أبعاد، تداخل)."""
import argparse, html as htmlmod, json, os, re, subprocess, sys

ROOT = '/downloads/site'
PROBE = """<script>window.addEventListener('load',function(){setTimeout(function(){
var out={};
function cs(sel){var el=document.querySelector(sel);if(!el)return null;var c=getComputedStyle(el);var r=el.getBoundingClientRect();return {color:c.color,bg:c.backgroundColor,bgimg:c.backgroundImage.slice(0,60),font:c.fontSize,w:Math.round(r.width),h:Math.round(r.height),x:Math.round(r.x),y:Math.round(r.y)}};
out.header=cs('header.top');out.logo=cs('header.top .logo');out.brand=cs('header.top .logo b, header.top .logo strong, header.top .logo span');out.nav=cs('header.top nav');
var links=[].slice.call(document.querySelectorAll('header.top nav a')).map(function(a){var r=a.getBoundingClientRect();return {t:a.textContent.trim().slice(0,18),x:Math.round(r.x),y:Math.round(r.y),w:Math.round(r.width)}});
out.links=links;
out.overlaps=[];for(var i=0;i<links.length;i++)for(var j=i+1;j<links.length;j++){var a=links[i],b=links[j];if(a.x<b.x+b.w&&b.x<a.x+a.w&&a.y<b.y+b.h&&b.y<a.y+a.h)out.overlaps.push(a.t+' ~ '+b.t)}
out.empties=[].slice.call(document.querySelectorAll('div,span,section')).filter(function(el){return el.children.length===0&&!el.textContent.trim()&&el.getBoundingClientRect().height>20&&el.getBoundingClientRect().width>20}).map(function(el){var r=el.getBoundingClientRect();return (el.id||el.className||el.tagName)+':'+Math.round(r.width)+'x'+Math.round(r.height)}).slice(0,8);
var pre=document.createElement('pre');pre.id='__probe';pre.textContent=JSON.stringify(out);document.documentElement.appendChild(pre);},600)});</script>"""

ap = argparse.ArgumentParser()
ap.add_argument('--page', required=True)
ap.add_argument('--width', type=int, default=1280)
ap.add_argument('--shot', default=None)
a = ap.parse_args()

src = os.path.join(ROOT, a.page)
dst = '/tmp/probe_' + os.path.basename(a.page)
h = open(src, encoding='utf-8').read().replace('</head>', PROBE + '\n</head>', 1)
open(dst, 'w', encoding='utf-8').write(h)

# لازم الصفحة تشوف الأصول: نستخدم جذر مؤقت فيه روابط رمزية
root = '/tmp/probe_root'
if not os.path.isdir(root):
    os.makedirs(root)
    for name in os.listdir(ROOT):
        if name in ('.git', 'build', 'node_modules') or name.endswith('.html'):
            continue
        try:
            os.symlink(os.path.join(ROOT, name), os.path.join(root, name))
        except FileExistsError:
            pass
open(os.path.join(root, os.path.basename(a.page)), 'w', encoding='utf-8').write(h)

cmd = ['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu',
       f'--window-size={a.width},900', '--hide-scrollbars', '--virtual-time-budget=4000', '--dump-dom',
       'file://' + os.path.join(root, os.path.basename(a.page))]
out = subprocess.run(cmd, capture_output=True, text=True, timeout=90).stdout
m = re.search(r'<pre id="__probe">(.*?)</pre>', out, re.S)
print(json.dumps(json.loads(htmlmod.unescape(m.group(1))), ensure_ascii=False, indent=1) if m else 'مفيش نتيجة')
if a.shot:
    subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu',
                    f'--window-size={a.width},900', '--hide-scrollbars', '--virtual-time-budget=4000',
                    '--screenshot=' + a.shot, 'file://' + os.path.join(root, os.path.basename(a.page))],
                   capture_output=True, timeout=90)
    print('سكرين:', a.shot, file=sys.stderr)
