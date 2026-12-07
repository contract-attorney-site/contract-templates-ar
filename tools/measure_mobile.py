#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يقيس تجاوز العرض على ٣٩٠ عبر Chrome headless لكل صفحة معطاة."""
import subprocess, re, sys, os

PROBE = """<script>
window.addEventListener('load', function(){
  var vw = window.innerWidth, bad = [], all = document.querySelectorAll('body *');
  for (var i=0;i<all.length;i++){
    var e = all[i], r = e.getBoundingClientRect();
    if (r.width > vw + 1 || r.right > vw + 1) {
      var cls = (e.className && e.className.toString) ? e.className.toString().slice(0,28) : '';
      bad.push(e.tagName.toLowerCase() + '.' + cls + '(' + Math.round(r.width) + '/' + Math.round(r.right) + ')');
    }
  }
  var wide = document.querySelectorAll('.ft-scroll table.ft-wide').length;
  var ws = document.querySelectorAll('.ft-scroll').length;
  document.title = 'M|' + document.documentElement.scrollWidth + '|' + document.body.scrollWidth + '|' + vw + '|' + bad.length + '|' + wide + '|' + ws + '|' + bad.slice(0,4).join(' , ');
});
</script>"""

for page in sys.argv[1:]:
    s = open('/tmp/live4/' + page, encoding='utf-8').read()
    s = s.replace('</body>', PROBE + '</body>')
    open('/tmp/probe2.html', 'w', encoding='utf-8').write(s)
    r = subprocess.run(['/usr/bin/google-chrome', '--headless', '--disable-gpu', '--no-sandbox',
                        '--window-size=390,900', '--virtual-time-budget=5000', '--dump-dom',
                        'file:///tmp/probe2.html'], capture_output=True, text=True)
    m = re.search(r'<title>M\|([^<]*)</title>', r.stdout)
    if not m:
        print(page, 'NO MEASURE')
        continue
    parts = m.group(1).split('|')
    print('%-34s scrollW=%s bodyW=%s vw=%s متجاوز=%s ft-wide=%s ft-scroll=%s  %s'
          % (page, parts[0], parts[1], parts[2], parts[3], parts[4], parts[5], parts[6][:150] if len(parts) > 6 else ''))
