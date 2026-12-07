#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مطابقة نص الصفحة مع ملف الورد، بترتيب المستند، وبعد استبعاد تغليف الصفحة
(تلميح السحب، عنوان «نص العقد الكامل»، التذييل، نماذج ذات صلة، التنبيه)."""
import glob, os, re, json, html, sys, unicodedata
from difflib import SequenceMatcher
from collections import Counter
import docx
from docx.table import Table
from docx.text.paragraph import Paragraph

os.chdir('/tmp/live4')
AR_DIAC = re.compile(r'[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed]')
PAGE_ONLY = ('اسحب الجدول', 'نص العقد الكامل', 'جميع الحقوق محفوظة', 'نماذج ذات صلة',
             'نماذج إرشادية وليست استشارة قانونية', 'عقود ذات صلة')

def norm_words(t):
    t = html.unescape(t)
    t = AR_DIAC.sub('', t)
    t = t.replace('\u0640', '')
    t = unicodedata.normalize('NFKC', t)
    t = re.sub(r'[«»"\'’‘“”\(\)\[\]\{\}،,؛;:\.\!\?؟\-–—/\\|]', ' ', t)
    t = re.sub(r'\s+', ' ', t)
    return [w for w in t.split(' ') if w]

def div_block(s):
    i = s.find('<div id="contract-fulltext"')
    if i < 0:
        return None
    j = i; d = 0
    while True:
        o = s.find('<div', j); c = s.find('</div>', j)
        if c == -1:
            return None
        if o != -1 and o < c:
            d += 1; j = o + 4
        else:
            d -= 1; j = c + 6
            if d == 0:
                return s[i:j]

def page_text(f):
    s = open(f, encoding='utf-8', errors='ignore').read()
    blk = div_block(s)
    if not blk:
        return []
    blk = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', blk, flags=re.S)
    blk = re.sub(r'<(?:p|div) class="dlwrap"[^>]*>.*?</(?:p|div)>', ' ', blk, flags=re.S)
    blk = re.sub(r'<h2[^>]*class="fulltext-h"[^>]*>.*?</h2>', ' ', blk, flags=re.S)
    blk = re.sub(r'<(?:p|div|h[1-6]|tr|li|table|thead|tbody)[^>]*>', '\n', blk)
    blk = re.sub(r'<[^>]+>', '\n', blk)
    lines = [' '.join(norm_words(x)) for x in blk.split('\n')]
    lines = [l for l in lines if l and not any(p in l for p in PAGE_ONLY)]
    # عنوان الصفحة <h2> مكرر قبل العنوان نفسه في المستند: النسخة الأولى تغليف صفحة
    if len(lines) >= 2 and lines[0] == lines[1]:
        lines = lines[1:]
    return ' '.join(lines).split()

def docx_text(p):
    d = docx.Document(p)
    lines = []
    body = d.element.body
    for child in body.iterchildren():
        tag = child.tag.split('}')[-1]
        if tag == 'p':
            lines.append(Paragraph(child, d).text)
        elif tag == 'tbl':
            t = Table(child, d)
            for row in t.rows:
                seen = set()
                for c in row.cells:
                    key = id(c._tc)
                    if key in seen:
                        continue
                    seen.add(key)
                    if c.text.strip():
                        lines.append(c.text)
    words = []
    for l in lines:
        txt = ' '.join(norm_words(l))
        if any(p in txt for p in PAGE_ONLY):
            continue
        words += txt.split()
    return words

def first_diff(a, b):
    n = min(len(a), len(b))
    for i in range(n):
        if a[i] != b[i]:
            return i
    return n if len(a) != len(b) else -1

rows = []
for f in sorted(glob.glob('**/*.html', recursive=True)):
    if f.startswith(('tools/', 'src/')):
        continue
    slug = os.path.basename(f)[:-5]
    w = ('files/en/' if f.startswith('en/') else 'files/') + slug + '.docx'
    if not os.path.exists(w):
        continue
    pt = page_text(f)
    if not pt:
        rows.append({'page': f, 'state': 'مفيش نص عقد على الصفحة', 'page_words': 0, 'docx_words': 0, 'sim': 0.0, 'diff_at': -1})
        continue
    dt = docx_text(w)
    r = SequenceMatcher(None, pt, dt).ratio()
    state = 'مطابق' if pt == dt else ('نفس الكلمات بترتيب مختلف' if Counter(pt) == Counter(dt) else 'مختلف')
    rows.append({'page': f, 'state': state,
                 'page_words': len(pt), 'docx_words': len(dt),
                 'sim': round(r * 100, 1), 'diff_at': first_diff(pt, dt),
                 'page_ctx': ' '.join(pt[max(0, first_diff(pt, dt) - 6):first_diff(pt, dt) + 8]) if pt != dt else '',
                 'docx_ctx': ' '.join(dt[max(0, first_diff(pt, dt) - 6):first_diff(pt, dt) + 8]) if pt != dt else ''})

ok = [r for r in rows if r['state'] == 'مطابق']
bad = [r for r in rows if r['state'] != 'مطابق']
print('نماذج فيها صفحة + Word:', len(rows), '| مطابق كلمة بكلمة:', len(ok), '| مختلف:', len(bad))
for r in bad:
    print('  %-44s %-24s صفحة=%-5d ورد=%-5d تشابه=%s%% أول اختلاف=@%s' %
          (r['page'], r['state'], r['page_words'], r['docx_words'], r['sim'], r['diff_at']))
json.dump(rows, open('/tmp/word_match.json', 'w'), ensure_ascii=False, indent=1)
