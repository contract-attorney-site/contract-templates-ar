#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import zipfile, re
import xml.etree.ElementTree as ET
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
for f in ['/tmp/live4/files/occasion-leave-request.docx', '/tmp/live4/files/vacancy-announcement.docx']:
    body = ET.fromstring(zipfile.ZipFile(f).read('word/document.xml')).find(W + 'body')
    ps = [re.sub(r'\s+', ' ', ''.join(x.text or '' for x in ch.iter(W + 't'))).strip() for ch in list(body) if ch.tag == W + 'p']
    ps = [p for p in ps if p]
    print(f, '| أول:', ps[0][:40], '| آخر:', ps[-1][:70], '| عدد:', len(ps))
