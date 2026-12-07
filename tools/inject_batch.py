#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os, re, hashlib, shutil

ZIP = '/downloads/batch1'
REPO = '/tmp/live4'
SLUGS = ['contract-termination-notice', 'written-warning', 'final-warning-letter', 'verbal-warning-record',
         'disciplinary-penalty-decision', 'work-abandonment-notice', 'lateness-notice',
         'experience-certificate', 'salary-certificate', 'resignation-request']

def find_block(s, marker='<div id="contract-fulltext"'):
    i = s.find(marker)
    if i < 0:
        return None, None
    j = i; depth = 0
    while True:
        nxt_open = s.find('<div', j); nxt_close = s.find('</div>', j)
        if nxt_close == -1:
            return None, None
        if nxt_open != -1 and nxt_open < nxt_close:
            depth += 1; j = nxt_open + 4
        else:
            depth -= 1; j = nxt_close + 6
            if depth == 0:
                return i, j

def wrap_tables(blk):
    # 1) فك أي تغليف ft-scroll موجود (ومنه المتداخل)
    prev = None
    while prev != blk:
        prev = blk
        blk = re.sub(r'<div class="ft-scroll">\s*(<table\b.*?</table>)\s*</div>', r'\1', blk, flags=re.S)
    # 2) تغليف كل جدول مرة واحدة، وإضافة ft-wide للجداول العريضة
    def repl(m):
        attrs, body = m.group(2), m.group(3)
        attrs = attrs.replace(' ft-wide', '')
        wide = any(len(re.findall(r'<t[dh]\b', row)) >= 4
                   for row in re.findall(r'<tr\b.*?</tr>', body, flags=re.S))
        cls = 'ft-table ft-wide' if wide else 'ft-table'
        return '<div class="ft-scroll"><table class="%s"%s>%s</table></div>' % (cls, attrs, body)
    return re.sub(r'<table class="ft-table([^"]*)"([^>]*)>(.*?)</table>', repl, blk, flags=re.S)

def counts(t):
    return (len(re.findall(r'<h[23]\b', t)), t.count('<table'), len(re.findall(r'<tr\b', t)),
            len(re.findall(r'<p\b', t)), len(re.findall(r'<t[dh]\b', t)))

for slug in SLUGS:
    new_html = open(os.path.join(ZIP, slug, slug + '.html'), encoding='utf-8').read().strip()
    new_html = wrap_tables(new_html)
    page = os.path.join(REPO, slug + '.html')
    s = open(page, encoding='utf-8').read()
    a, b = find_block(s)
    if a is None:
        print(slug, 'مفيش #contract-fulltext'); continue
    old = s[a:b]
    s2 = s[:a] + new_html + s[b:]
    src = os.path.join(ZIP, slug, slug + '.docx')
    dst = os.path.join(REPO, 'files', slug + '.docx')
    shutil.copyfile(src, dst)
    h = hashlib.sha256(open(dst, 'rb').read()).hexdigest()[:8]
    s2 = re.sub(r'(href="/files/%s\.docx)(\?v=[0-9a-f]{8})?"' % re.escape(slug), r'\1?v=%s"' % h, s2)
    open(page, 'w', encoding='utf-8').write(s2)
    print('%-32s قبل=%s بعد=%s divs %d/%d v=%s' % (slug, counts(old), counts(new_html),
          s2.count('<div'), s2.count('</div>'), h))
