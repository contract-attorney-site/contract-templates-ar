#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import zipfile, re, sys
import xml.etree.ElementTree as ET
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
for slug in sys.argv[1:]:
    body = ET.fromstring(zipfile.ZipFile('/tmp/live4/files/%s.docx' % slug).read('word/document.xml')).find(W + 'body')
    ps = [re.sub(r'\s+', ' ', ''.join(x.text or '' for x in ch.iter(W + 't'))).strip() for ch in list(body) if ch.tag == W + 'p']
    heads = [p for p in ps if p.startswith('البند')]
    print('==', slug, 'clauses', len(heads))
    for h in heads:
        print('  ', h[:72])
