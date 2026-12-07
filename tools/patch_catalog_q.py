#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يرجّع قراءة q من الرابط + قاعدة إخفاء الكارت المخفي (الدفعات بترجعهم لورا)."""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
n = 0
for p in ('catalog.html', 'index.html'):
    f = os.path.join(ROOT, p)
    if not os.path.exists(f):
        continue
    s = open(f, encoding='utf-8').read(); o = s
    if 'URLSearchParams' not in s and 'id="cat-engine"' in s:
        s = s.replace("apply();})();</script>",
                      "apply();\n"
                      "try{var qp=new URLSearchParams(location.search).get('q');"
                      "if(qp&&q){q.value=qp;limit=cards.length;apply();}}catch(e){}\n"
                      "})();</script>", 1)
    if '.card[hidden]' not in s:
        s = s.replace('</style>', '.card[hidden]{display:none!important}\n</style>', 1)
    if s != o:
        open(f, 'w', encoding='utf-8').write(s); n += 1
print('catalog patches:', n)
