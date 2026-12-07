#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يرجّع حجب الطباعة على صفحات العقود بس (اللي فيها #contract-fulltext):
- عند الطباعة: نص العقد مايظهرش، وتظهر رسالة قصيرة بدله.
- تعتيم عند فقدان التركيز، مع رجوع تلقائي بالتركيز أو اللمس أو الضغط.
الكتالوج والرئيسية والمقالات والسياسات مايتلمسوش.
"""
import glob

PRINT_CSS = '''<style id="print-protect">
@media print{
  #contract-fulltext, .fulltext-h, #preview, .sticky-bar, .wafloat{display:none!important}
  body::before{content:"نص العقد محمي — للقراءة على الموقع فقط: arabiccontracts.com";display:block;font:16px/1.9 Tahoma,sans-serif;color:#12203A;text-align:center;padding:40px 20px}
}
</style>'''

BLUR_JS = '''<script id="blur-protect">(function(){
var b=document.body;if(!b)return;
function on(){b.classList.add('blurred')}
function off(){b.classList.remove('blurred')}
document.addEventListener('visibilitychange',function(){document.hidden?on():off()});
window.addEventListener('blur',on);window.addEventListener('focus',off);
document.addEventListener('click',off,true);
document.addEventListener('touchstart',off,{capture:true,passive:true});
document.addEventListener('keydown',off);
})();</script>'''

n_print = n_js = 0
for f in glob.glob('*.html'):
    h = open(f, encoding='utf-8').read()
    if 'id="contract-fulltext"' not in h:
        continue
    new = h
    if 'print-protect' not in new:
        new = new.replace('</head>', PRINT_CSS + '\n</head>', 1)
        n_print += 1
    if 'blur-protect' not in new:
        new = new.replace('</body>', BLUR_JS + '\n</body>', 1)
        n_js += 1
    if new != h:
        open(f, 'w', encoding='utf-8').write(new)
print('صفحات اتضافلها حجب الطباعة:', n_print, '| صفحات اتضافلها سكربت التعتيم:', n_js)
