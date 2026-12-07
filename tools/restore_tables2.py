#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""نفس الفكرة لكن بحدود البلوك نفسه (مش لحد </main>) — عشان مفيش قسم يتمسح."""
import os, re, sys, zipfile, subprocess
import xml.etree.ElementTree as ET

ROOT = '/tmp/live4'
os.chdir(ROOT)
sys.path.insert(0, 'tools')
import build_pages as bp
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
HEAD = re.compile(r'^(البند|[٠-٩]+\.)')
SLUGS = ['construction-supervision-contract', 'contracting-contract', 'engineering-consultancy-contract',
         'land-lease', 'operation-maintenance-contract', 'property-management-contract', 'property-partition-contract']

# ارجع للأصل الأول
subprocess.run(['git', 'checkout', '--'] + [s + '.html' for s in SLUGS], cwd=ROOT)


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


def span(s, start):
    """نهاية <div> بداية من start مع مراعاة التداخل."""
    i = s.find('<div', start)
    depth = 0
    j = i
    while True:
        o = s.find('<div', j + 1)
        c = s.find('</div>', j + 1)
        if c < 0:
            return len(s)
        if 0 <= o < c:
            depth += 1
            j = o
        else:
            if depth == 0:
                return c + len('</div>')
            depth -= 1
            j = c


for slug in SLUGS:
    docx, page = 'files/%s.docx' % slug, slug + '.html'
    if not (os.path.exists(docx) and os.path.exists(page)):
        print(slug, 'مفقود')
        continue
    bl = docx_blocks(docx)
    title = bl[0][1] if bl and bl[0][0] == 'P' else slug
    blocks = []
    for k, v in bl:
        if k == 'T':
            blocks.append({'table': v})
        elif HEAD.match(v) and len(v) < 90:
            blocks.append({'h': v})
        else:
            blocks.append({'p': v})
    html = bp.block({'title': title, 'blocks': blocks})
    s = open(page, encoding='utf-8').read()
    i = s.find('<div id="contract-fulltext"')
    if i < 0:
        print(slug, 'مفيش marker')
        continue
    e = span(s, i)
    s = s[:i] + html + s[e:]
    open(page, 'w', encoding='utf-8').write(s)
    h = open(page, encoding='utf-8').read()
    print('%-38s Word %d جدول | الصفحة %d | ملف التحميل %s | روابط %d'
          % (slug, sum(1 for k, _ in bl if k == 'T'), h.count('<table'),
             '/files/%s.docx' % slug in h, len(set(re.findall(r'href="/([a-z0-9\-]+)\.html"', h)))))
