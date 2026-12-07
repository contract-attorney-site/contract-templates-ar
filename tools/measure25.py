#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يقيس لكل نموذج: عناصر الـWord مقابل عناصر الصفحة + عدد الجداول."""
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


def docx_stats(path):
    body = ET.fromstring(zipfile.ZipFile(path).read('word/document.xml')).find(W + 'body')
    p = t = r = 0
    for ch in list(body):
        if ch.tag == W + 'p':
            if re.sub(r'\s+', '', ''.join(x.text or '' for x in ch.iter(W + 't'))):
                p += 1
        elif ch.tag == W + 'tbl':
            t += 1
            r += len(ch.findall(W + 'tr'))
    return p, t, r


def page_stats(path):
    s = open(path, encoding='utf-8').read()
    i = s.find('<div id="contract-fulltext"')
    if i < 0:
        return None
    j = s.find('</main>', i)
    seg = s[i:j if j > 0 else len(s)]
    p = len(re.findall(r'<p[ >]', seg)) + len(re.findall(r'<h3', seg))
    t = len(re.findall(r'<table', seg))
    r = len(re.findall(r'<tr>', seg))
    return p, t, r


for group, slugs in (('A', A), ('B', B)):
    print('=== موجة', group)
    for slug in slugs:
        d = 'files/%s.docx' % slug
        h = slug + '.html'
        if not (os.path.exists(d) and os.path.exists(h)):
            print('%-32s مفقود' % slug)
            continue
        dp, dt, dr = docx_stats(d)
        ps = page_stats(h)
        if not ps:
            print('%-32s مفيش marker' % slug)
            continue
        pp, pt, pr = ps
        flag = 'الملف أكبر' if (dp + dr) > (pp + pr) else ('الصفحة أكبر' if (pp + pr) > (dp + dr) else 'متساوي')
        print('%-32s Word: %3d فقرة %2d جدول %3d صف (مجموع %3d) | الصفحة: %3d فقرة %2d جدول %3d صف (مجموع %3d) | %s'
              % (slug, dp, dt, dr, dp + dr, pp, pt, pr, pp + pr, flag))
