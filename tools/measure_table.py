#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يقيس عرض جدول ft-scroll وأعمدته على ٣٩٠ عبر Chrome headless."""
import subprocess, re, sys, os

import sys
src = '/tmp/live4/' + (sys.argv[1] if len(sys.argv) > 1 else 'job-offer-letter.html')
s = open(src, encoding='utf-8').read()
probe = """<script>
window.addEventListener('load', function(){
  var t=document.querySelector('.ft-scroll table');
  var out='NONE';
  if(t){var ths=t.querySelectorAll('thead th');var w=[];for(var i=0;i<ths.length;i++){w.push(Math.round(ths[i].getBoundingClientRect().width));}
  out='TABLE='+Math.round(t.getBoundingClientRect().width)+' COLS='+w.join(',')+' SCROLLW='+document.documentElement.scrollWidth+' INNER='+window.innerWidth;}
  document.title='MEASURE|'+out;
});
</script>"""
s = s.replace('</body>', probe + '</body>')
open('/tmp/probe.html', 'w', encoding='utf-8').write(s)
r = subprocess.run(['/usr/bin/google-chrome', '--headless', '--disable-gpu', '--no-sandbox',
                    '--window-size=390,900', '--virtual-time-budget=4000', '--dump-dom',
                    'file:///tmp/probe.html'], capture_output=True, text=True)
m = re.search(r'MEASURE\|([^<]*)', r.stdout)
print(m.group(1) if m else 'NO MEASURE')
