#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import re, sys, zipfile
import xml.etree.ElementTree as ET
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
slug = sys.argv[1]
s = open('/tmp/live4/%s.html' % slug, encoding='utf-8').read()
i = s.find('<div id="contract-fulltext"')
j = s.find('</main>', i)
seg = s[i:j if j > 0 else len(s)]
pg = []
for m in re.finditer(r'<p([^>]*)>(.*?)</p>|<h3[^>]*>(.*?)</h3>', seg, re.S):
    if m.group(1) is not None:
        cls = m.group(1)
        if 'ft-hint' in cls:
            continue
        pg.append('P:' + re.sub('<[^>]+>', '', m.group(2)).strip()[:60])
    else:
        pg.append('H:' + re.sub('<[^>]+>', '', m.group(3)).strip()[:60])
body = ET.fromstring(zipfile.ZipFile('/tmp/live4/files/%s.docx' % slug).read('word/document.xml')).find(W + 'body')
dx = [re.sub(r'\s+', ' ', ''.join(x.text or '' for x in ch.iter(W + 't'))).strip() for ch in list(body) if ch.tag == W + 'p']
dx = [d for d in dx if d]
print('--- الصفحة', len(pg))
for x in pg:
    print('  ', x)
print('--- Word', len(dx))
for x in dx:
    print('  ', x[:60])
