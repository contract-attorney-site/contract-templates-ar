#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تحقق نهائي: بنود الملف = بنود الصفحة (بدون عنوان المستند وسطر الحقوق)، والجداول متساوية."""
import os, re, sys, zipfile
import xml.etree.ElementTree as ET

ROOT = '/tmp/live4'
os.chdir(ROOT)
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
A = ['annual-leave-request', 'sick-leave-request', 'written-warning', 'experience-certificate',
     'salary-certificate', 'job-offer-letter', 'resignation-request', 'final-warning-letter',
     'attendance-sheet', 'end-of-service-settlement']
B = ['unpaid-leave-request', 'occasion-leave-request', 'hajj-leave-request', 'exam-leave-request',
     'remote-work-request', 'employee-investigation-minutes', 'investigation-summon',
     'disciplinary-penalty-decision', 'performance-appraisal', 'probation-evaluation',
     'interview-evaluation', 'reference-check-form', 'candidates-shortlist', 'hiring-approval',
     'vacancy-announcement']


def norm(t):
    return re.sub(r'\s+', ' ', t).strip()


def docx_items(path):
    body = ET.fromstring(zipfile.ZipFile(path).read('word/document.xml')).find(W + 'body')
    items, tables, rows = [], 0, 0
    for ch in list(body):
        if ch.tag == W + 'p':
            t = norm(''.join(x.text or '' for x in ch.iter(W + 't')))
            if t:
                items.append(t)
        elif ch.tag == W + 'tbl':
            tables += 1
            rows += len(ch.findall(W + 'tr'))
    return items, tables, rows


def page_items(path):
    s = open(path, encoding='utf-8').read()
    i = s.find('<div id="contract-fulltext"')
    j = s.find('</main>', i)
    seg = s[i:j if j > 0 else len(s)]
    items = []
    for m in re.finditer(r'<p([^>]*)>(.*?)</p>|<h3[^>]*>(.*?)</h3>', seg, re.S):
        if m.group(1) is not None:
            if 'ft-hint' in m.group(1):
                continue
            t = norm(re.sub('<[^>]+>', '', m.group(2)))
        else:
            t = norm(re.sub('<[^>]+>', '', m.group(3)))
        if t:
            items.append(t)
    return items, len(re.findall(r'<table', seg)), len(re.findall(r'<tr>', seg))


def clean(items):
    out = []
    for t in items:
        if 'جميع الحقوق محفوظة' in t:
            continue
        out.append(t)
    if out:
        out = out[1:]          # عنوان المستند
    return out


bad = []
for group, slugs in (('A', A), ('B', B)):
    print('=== موجة', group)
    for slug in slugs:
        d, h = 'files/%s.docx' % slug, slug + '.html'
        di, dt, dr = docx_items(d)
        pi, pt, pr = page_items(h)
        dc = clean(di)
        pc = [x for x in pi if 'جميع الحقوق محفوظة' not in x]
        if pc and di and pc[0].strip() == di[0].strip():
            pc = pc[1:]
        same_items = dc == pc
        same_tables = (dt == pt and dr == pr)
        if not (same_items and same_tables):
            bad.append(slug)
        print('%-32s بنود Word %2d / الصفحة %2d %s | جداول %d/%d صفوف %d/%d %s'
              % (slug, len(dc), len(pc), '✓' if same_items else '✗', dt, pt, dr, pr, '✓' if same_tables else '✗'))
print('غير مطابق:', len(bad), bad)
