#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مقارنة نص صفحة العقد بنص ملف الـWord (كلمة بكلمة).

    python3 tools/word_page_diff.py                # كل الكروت في الكتالوج
    python3 tools/word_page_diff.py nda-mutual ...  # صفحات محددة
    python3 tools/word_page_diff.py --json > report.json

الطريقة: استخراج نص document.xml بالترتيب (فقرات وجداول)، واستخراج #contract-fulltext
من الصفحة، وتطبيع الاثنين (تشكيل، تطويل، أرقام، مسافات)، وبعدين diff على مستوى الكلمة.
"""
import re, os, sys, json, zipfile, difflib, unicodedata
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'

def docx_blocks(path):
    with zipfile.ZipFile(path) as z:
        xml = z.read('word/document.xml')
    root = ET.fromstring(xml)
    body = root.find(W+'body')
    out = []
    for el in body:
        if el.tag == W+'p':
            t = ''.join(n.text or '' for n in el.iter(W+'t'))
            out.append(('p', t))
        elif el.tag == W+'tbl':
            for tr in el.findall(W+'tr'):
                cells = []
                for tc in tr.findall(W+'tc'):
                    ct = ' '.join(''.join(n.text or '' for n in p.iter(W+'t'))
                                  for p in tc.findall(W+'p'))
                    cells.append(ct.strip())
                out.append(('tr', ' | '.join(cells)))
    return out

def page_blocks(src):
    # حدود القياس: ديف العقد نفسه (قفلة متوازنة)، مش لحد </main> — عشان بلوكات
    # التنقل اللي الموقع بيضيفها بعد العقد (زي «نماذج مرتبطه») متتحسبش نص عقد.
    m = re.search(r'<div[^>]*id="contract-fulltext"[^>]*>', src)
    if not m:
        return []
    i = m.end()
    depth = 1
    chunk = src[i:]
    for t in re.finditer(r'<div\b|</div>', src[i:]):
        depth += 1 if t.group(0) != '</div>' else -1
        if depth == 0:
            chunk = src[i:i + t.start()]
            break
    blocks = []
    tag = re.compile(r'<(table|p|h[1-6])\b', re.I)
    i = 0
    while True:
        mm = tag.search(chunk, i)
        if not mm:
            break
        kind = mm.group(1).lower()
        start = mm.start()
        if kind == 'table':
            depth, j = 0, start
            while True:
                t = re.compile(r'</?table\b', re.I).search(chunk, j)
                if not t:
                    j = len(chunk); break
                depth += 1 if t.group(0)[1] != '/' else -1
                j = t.end()
                if depth == 0:
                    break
            seg = chunk[start:j]
            for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', seg, re.S):
                cells = [re.sub(r'<[^>]+>', ' ', c).strip() for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', tr, re.S)]
                blocks.append(('tr', ' | '.join(cells)))
            i = j
        else:
            close = '</%s>' % kind
            end = chunk.find(close, start)
            if end < 0:
                break
            seg = chunk[start:end]
            i = end + len(close)
            if re.search(r'class="[^"]*(copy-note|ft-hint)[^"]*"', seg):
                continue
            blocks.append(('p', re.sub(r'<[^>]+>', ' ', seg).strip()))
    return [(k, re.sub(r'\s+', ' ', t).strip()) for k, t in blocks if t.strip()]

AR_DIGITS = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
def norm(s):
    s = unicodedata.normalize('NFKC', s)
    s = re.sub(r'[\u064B-\u0652\u0670\u0640]', '', s)   # تشكيل + تطويل
    s = s.translate(AR_DIGITS)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه')
    s = re.sub(r'[^\w\s|]', ' ', s)
    s = re.sub(r'\s+', ' ', s)
    return s.strip()

def words(blocks):
    return norm(' '.join(t for _, t in blocks)).split()

def compare(slug):
    src = open(os.path.join(ROOT, slug+'.html'), encoding='utf-8', errors='ignore').read()
    m = re.search(r'href="(/files/[^"?]+\.docx)', src)
    if not m:
        return {'slug': slug, 'error': 'مفيش ملف Word مربوط'}
    docx = os.path.join(ROOT, m.group(1).lstrip('/'))
    if not os.path.exists(docx):
        return {'slug': slug, 'error': 'الملف مش موجود: '+m.group(1)}
    a, b = words(docx_blocks(docx)), words(page_blocks(src))
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    missing, extra = [], []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag in ('replace', 'delete'):
            missing.append(' '.join(a[i1:i2]))
        if tag in ('replace', 'insert'):
            extra.append(' '.join(b[j1:j2]))
    return {'slug': slug, 'word_ratio': round(sm.ratio(), 4),
            'words_docx': len(a), 'words_page': len(b),
            'missing': [x for x in missing if x][:12],
            'extra': [x for x in extra if x][:12],
            'missing_n': sum(len(x.split()) for x in missing if x),
            'extra_n': sum(len(x.split()) for x in extra if x)}

def catalog_slugs():
    src = open(os.path.join(ROOT, 'catalog.html'), encoding='utf-8').read()
    return re.findall(r'data-i="([^"]+)"', src)

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    slugs = args or catalog_slugs()
    rows = [compare(s) for s in slugs]
    if '--json' in sys.argv:
        print(json.dumps(rows, ensure_ascii=False, indent=1))
    else:
        bad = [r for r in rows if r.get('error') or r['word_ratio'] < 0.999]
        print('checked %d, clean %d, need review %d' % (len(rows), len(rows)-len(bad), len(bad)))
        for r in sorted(bad, key=lambda x: x.get('word_ratio', 0))[:15]:
            print(r['slug'], r.get('word_ratio'), 'ناقص:', r.get('missing_n'), 'زايد:', r.get('extra_n'), r.get('error',''))
