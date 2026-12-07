#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import glob, os, re, json, html, unicodedata
from difflib import SequenceMatcher
import docx

os.chdir('/tmp/live4')
AR_DIAC = re.compile(r'[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed]')

def norm_words(t):
    t = html.unescape(t)
    t = AR_DIAC.sub('', t)
    t = t.replace('\u0640', '')
    t = unicodedata.normalize('NFKC', t)
    t = re.sub(r'[«»"\'’‘“”\(\)\[\]\{\}،,؛;:\.\!\?؟\-–—/\\|]', ' ', t)
    t = re.sub(r'\s+', ' ', t)
    return [w for w in t.split(' ') if w]

def page_text(f):
    s = open(f, encoding='utf-8', errors='ignore').read()
    m = re.search(r'id="contract-fulltext"[^>]*>(.*?)</section>', s, re.S) or \
        re.search(r'id="contract-fulltext"[^>]*>(.*?)</main>', s, re.S)
    body = m.group(1) if m else ''
    body = re.sub(r'<script.*?</script>|<style.*?</style>', '', body, flags=re.S)
    body = re.sub(r'<[^>]+>', ' ', body)
    txt = ' '.join(norm_words(body))
    for stop in ('اسحب الجدول', 'جميع الحقوق محفوظة', 'نص العقد الكامل', 'عقود ذات صلة'):
        i = txt.find(stop)
        if i > 0:
            txt = txt[:i]
    return txt.split()

def docx_text(p):
    d = docx.Document(p)
    out = [para.text for para in d.paragraphs]
    for t in d.tables:
        for row in t.rows:
            prev = None
            for c in row.cells:
                if c.text.strip() and c.text.strip() != prev:
                    out.append(c.text)
                prev = c.text.strip()
    words = norm_words(' '.join(out))
    out2 = []
    run = 0
    for w in words:
        if out2 and w == out2[-1]:
            run += 1
            if run >= 2:
                continue
        else:
            run = 0
        out2.append(w)
    return out2

rows = []
for f in sorted(glob.glob('**/*.html', recursive=True)):
    if f.startswith(('tools/', 'src/')):
        continue
    slug = os.path.basename(f)[:-5]
    w = 'files/' + slug + '.docx'
    if not os.path.exists(w):
        continue
    pt = page_text(f)
    if not pt:
        rows.append((f, 'مفيش نص عقد على الصفحة', 0, 0.0)); continue
    dt = docx_text(w)
    r = SequenceMatcher(None, pt, dt).ratio()
    rows.append((f, 'مطابق' if pt == dt else 'مختلف', len(pt), round(r * 100, 1)))

ok = [r for r in rows if r[1] == 'مطابق']
bad = [r for r in rows if r[1] != 'مطابق']
print('نماذج فيها صفحة + Word:', len(rows), '| مطابق كلمة بكلمة:', len(ok), '| مختلف:', len(bad))
for r in sorted(bad, key=lambda x: -x[3])[:15]:
    print('  %-46s %-22s كلمات=%-5d تشابه=%s%%' % (r[0], r[1], r[2], r[3]))
json.dump([{'page': r[0], 'state': r[1], 'words': r[2], 'sim': r[3]} for r in rows], open('/tmp/word_match.json', 'w'), ensure_ascii=False, indent=1)
