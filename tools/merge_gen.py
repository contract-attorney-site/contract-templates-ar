#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""دمج جيل جديد (من المرفق) + الجدولين المفقودين من النسخة الحية → JSON واحد
ثم بناء Word + الصفحة من نفس الـJSON (مصدر واحد).
"""
import os, re, sys, json, zipfile
import xml.etree.ElementTree as ET

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
ROOT = '/tmp/live4'


def ptext(p):
    return re.sub(r'\s+', ' ', ''.join(t.text or '' for t in p.iter(W + 't'))).strip()


def blocks_of(path):
    body = ET.fromstring(zipfile.ZipFile(path).read('word/document.xml')).find(W + 'body')
    out = []
    for ch in list(body):
        if ch.tag == W + 'p':
            t = ptext(ch)
            if t:
                out.append(('P', t))
        elif ch.tag == W + 'tbl':
            rows = []
            for tr in ch.findall(W + 'tr'):
                cells = []
                for tc in tr.findall(W + 'tc'):
                    cells.append(re.sub(r'\s+', ' ', ' '.join(ptext(p) for p in tc.findall(W + 'p'))).strip())
                if any(cells):
                    rows.append(cells)
            if rows:
                out.append(('T', rows))
    return out


HEAD = re.compile(r'^([٠-٩0-9]+)\s*\.\s*\S')


def to_json_blocks(items):
    out = []
    for k, v in items:
        if k == 'T':
            out.append({'table': v})
        elif HEAD.match(v) and len(v) < 80:
            out.append({'h': v})
        else:
            out.append({'p': v})
    return out


def merge(slug, new_path, out_json):
    new = blocks_of(new_path)
    old = blocks_of(os.path.join(ROOT, 'files', slug + '.docx'))
    old_tables = [v for k, v in old if k == 'T']
    num_tbl = next((t for t in old_tables if any('رقم النموذج' in c for r in t for c in r)), None)
    att_tbl = next((t for t in old_tables if any('المرفق' in c for r in t for c in r)), None)
    att_head = next((v for k, v in old if k == 'P' and 'المرفقات' in v and len(v) < 40), None)
    assert num_tbl and att_tbl and att_head, 'missing pieces'

    title = new[0][1]
    body = new[1:]
    out = [{'p': title}]
    # جدول رقم النموذج أول المستند (زي النسخة الحية)
    out.append({'table': num_tbl})
    inserted_att = False
    for k, v in body:
        if k == 'P' and HEAD.match(v) and ('الاعتماد' in v or 'العلم' in v) and not inserted_att:
            out.append({'h': att_head})
            out.append({'table': att_tbl})
            out.append({'h': re.sub(r'^[٠-٩0-9]+', lambda m: '٥' if m.group(0) == '٤' else m.group(0), v)})
            inserted_att = True
            continue
        if k == 'T':
            out.append({'table': v})
        elif HEAD.match(v) and len(v) < 80:
            out.append({'h': v})
        else:
            out.append({'p': v})
    assert inserted_att, 'attachments not inserted'
    d = {'title': title, 'blocks': out}
    json.dump(d, open(out_json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    np = sum(1 for b in out if 'p' in b)
    nh = sum(1 for b in out if 'h' in b)
    nt = sum(1 for b in out if 'table' in b)
    nr = sum(len(b['table']) for b in out if 'table' in b)
    print('%-32s paragraphs %d | headings %d | tables %d | rows %d | p+rows %d'
          % (slug, np, nh, nt, nr, np + nr))


if __name__ == '__main__':
    os.chdir(ROOT)
    for slug, newp in [('non-compete-declaration', '/downloads/non-compete-declaration-newer-gen-b28a9f64.docx'),
                       ('contract-termination-notice', '/downloads/contract-termination-notice-newer-gen-83ab1d50.docx')]:
        merge(slug, newp, os.path.join(ROOT, 'src', slug + '.json'))
