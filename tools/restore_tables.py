#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يرجّع الجداول المكسورة: يبني نص الصفحة من الـWord نفسه (مصدر واحد) فعدد الجداول يطابق."""
import os, re, sys, json, zipfile
import xml.etree.ElementTree as ET

ROOT = '/tmp/live4'
os.chdir(ROOT)
sys.path.insert(0, 'tools')
import build_pages as bp
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
HEAD = re.compile(r'^(البند|[٠-٩]+\.)')

SLUGS = ['construction-supervision-contract', 'contracting-contract', 'engineering-consultancy-contract',
         'land-lease', 'operation-maintenance-contract', 'property-management-contract', 'property-partition-contract']


def docx_blocks(path):
    body = ET.fromstring(zipfile.ZipFile(path).read('word/document.xml')).find(W + 'body')
    out = []
    for ch in list(body):
        if ch.tag == W + 'p':
            t = re.sub(r'\s+', ' ', ''.join(x.text or '' for x in ch.iter(W + 't'))).strip()
            if t:
                out.append(('P', t))
        elif ch.tag == W + 'tbl':
            rows = []
            for tr in ch.findall(W + 'tr'):
                cells = [re.sub(r'\s+', ' ', ''.join(x.text or '' for x in tc.iter(W + 't'))).strip()
                         for tc in tr.findall(W + 'tc')]
                if any(cells):
                    rows.append(cells)
            if rows:
                out.append(('T', rows))
    return out


for slug in SLUGS:
    docx = 'files/%s.docx' % slug
    page = slug + '.html'
    if not (os.path.exists(docx) and os.path.exists(page)):
        print(slug, 'مفقود')
        continue
    bl = docx_blocks(docx)
    n_tables_docx = sum(1 for k, _ in bl if k == 'T')
    title = bl[0][1] if bl and bl[0][0] == 'P' else slug
    blocks = []
    for k, v in bl:
        if k == 'T':
            blocks.append({'table': v})
        elif HEAD.match(v) and len(v) < 90:
            blocks.append({'h': v})
        else:
            blocks.append({'p': v})
    d = {'title': title, 'blocks': blocks}
    html = bp.block(d)
    s = open(page, encoding='utf-8').read()
    i = s.find('<div id="contract-fulltext"')
    if i < 0:
        print(slug, 'مفيش marker')
        continue
    j = s.find('</main>', i)
    if j < 0:
        j = len(s)
    s = s[:i] + html + s[j:]
    open(page, 'w', encoding='utf-8').write(s)
    n_page = open(page, encoding='utf-8').read().count('<table')
    print('%-38s Word %d جدول | الصفحة %d جدول' % (slug, n_tables_docx, n_page))
