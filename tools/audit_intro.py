#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يجمع مادة التمهيد لكل صفحة من الـWord بتاعها: الأقسام، الحقول، فقرات الإرشاد، أقرب نموذج."""
import sys, re, os, json, zipfile
import xml.etree.ElementTree as ET

ROOT = '/tmp/live4'
os.chdir(ROOT)
sys.path.insert(0, 'tools')
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'


def blocks(path):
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
                rows.append([re.sub(r'\s+', ' ', ''.join(x.text or '' for x in tc.iter(W + 't'))).strip()
                             for tc in tr.findall(W + 'tc')])
            out.append(('T', rows))
    return out


def main():
    import build_sitemap as bs
    cards = bs.catalog_slugs()
    out = []
    for s in cards:
        p = 'files/%s.docx' % s
        if not os.path.exists(p) or not os.path.exists(s + '.html'):
            continue
        b = blocks(p)
        src = open(s + '.html', encoding='utf-8').read()
        m = re.search(r'<main[^>]*>([\s\S]*?)</main>', src)
        bw = len(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', m.group(1))).split()) if m else 0
        heads = [v for k, v in b if k == 'P' and re.match(r'^[٠-٩]+\.', v) and len(v) < 80]
        guides = [v for k, v in b if k == 'P' and re.match(r'^(يُ|تُ)', v)]
        fields = []
        for k, v in b:
            if k == 'T':
                for r in v:
                    if r and r[0] and len(r[0]) < 45:
                        fields.append(r[0])
        out.append({'slug': s, 'words': bw, 'heads': heads, 'nfields': len(dict.fromkeys(fields)),
                    'guides': len(guides), 'guide_sample': guides[:2]})
    out.sort(key=lambda x: x['words'])
    print(json.dumps({'count': len(out), 'items': out[:14]}, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
