#!/usr/bin/env python3
"""Convert an approved contract .docx into the blocks JSON used by build_pages/make_docx."""
import json, sys, re, os
import docx
from docx.table import Table
from docx.text.paragraph import Paragraph


def iter_block_items(parent):
    body = parent.element.body
    for child in body.iterchildren():
        tag = child.tag.split('}')[-1]
        if tag == 'p':
            yield Paragraph(child, parent)
        elif tag == 'tbl':
            yield Table(child, parent)


def clean(t):
    t = (t or '').replace('\u00a0', ' ')
    return re.sub(r'[ \t]+', ' ', t).strip()


def table_rows(tb):
    rows = []
    for r in tb.rows:
        cells = []
        for c in r.cells:
            v = clean(c.text)
            if not cells or cells[-1] != v:
                cells.append(v)
        rows.append(cells)
    w = max((len(r) for r in rows), default=0)
    for r in rows:
        while len(r) < w:
            r.append('')
    return rows


HEAD_RE = re.compile(r'^(البند|المادة|الفصل|التمهيد|المقدمة)\b')


def convert(path):
    d = docx.Document(path)
    blocks = []
    title = None
    for item in iter_block_items(d):
        if isinstance(item, Table):
            rows = table_rows(item)
            if rows:
                blocks.append({'table': rows})
            continue
        txt = clean(item.text)
        if not txt:
            continue
        style = (item.style.name or '')
        if title is None:
            title = txt
            continue
        if style.startswith('Heading') or (HEAD_RE.match(txt) and len(txt) < 110):
            blocks.append({'h': txt})
        else:
            blocks.append({'p': txt})
    return {'title': title or '', 'blocks': blocks}


def stats(doc):
    words = 0
    tables = heads = paras = 0
    text = []
    for b in doc['blocks']:
        if 'table' in b:
            tables += 1
            for r in b['table']:
                text.extend(r)
        elif 'h' in b:
            heads += 1
            text.append(b['h'])
        else:
            paras += 1
            text.append(b['p'])
    words = sum(len(x.split()) for x in text) + len(doc['title'].split())
    joined = ' '.join(text)
    return {'paras': paras, 'heads': heads, 'tables': tables, 'words': words,
            'saudi': joined.count('السعودية'), 'riyadh': joined.count('الرياض'),
            'pdf': joined.count('PDF')}


if __name__ == '__main__':
    src, out = sys.argv[1], sys.argv[2]
    doc = convert(src)
    json.dump(doc, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(stats(doc), ensure_ascii=False), os.path.getsize(out))
