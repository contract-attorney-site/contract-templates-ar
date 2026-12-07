#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يوحّد الـ25 نموذج على المحتوى الأحدث: موجة A من الـWord، موجة B من الصفحة."""
import os, re, sys, json, zipfile, subprocess
import xml.etree.ElementTree as ET

ROOT = '/tmp/live4'
os.chdir(ROOT)
sys.path.insert(0, 'tools')
import build_pages as bp
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
HEAD = re.compile(r'^(البند|[٠-٩]+\.|أولًا|ثانيًا|ثالثًا|رابعًا|خامسًا|سادسًا|سابعًا|ثامنًا|تاسعًا|عاشرًا)')

A = ['annual-leave-request', 'sick-leave-request', 'written-warning', 'experience-certificate',
     'salary-certificate', 'job-offer-letter', 'resignation-request', 'final-warning-letter',
     'attendance-sheet', 'end-of-service-settlement']
B = ['unpaid-leave-request', 'occasion-leave-request', 'hajj-leave-request', 'exam-leave-request',
     'remote-work-request', 'employee-investigation-minutes', 'investigation-summon',
     'disciplinary-penalty-decision', 'performance-appraisal', 'probation-evaluation',
     'interview-evaluation', 'reference-check-form', 'candidates-shortlist', 'hiring-approval',
     'vacancy-announcement']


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


def page_blocks(path):
    s = open(path, encoding='utf-8').read()
    i = s.find('<div id="contract-fulltext"')
    j = s.find('</main>', i)
    seg = s[i:j if j > 0 else len(s)]
    seg = seg[seg.find('>') + 1:]
    out = []
    for m in re.finditer(r'<h2[^>]*>(.*?)</h2>|<h3[^>]*>(.*?)</h3>|<table[^>]*>([\s\S]*?)</table>|<p[^>]*>(.*?)</p>', seg, re.S):
        if m.group(1) is not None:
            continue  # عنوان الصفحة مش جزء من المستند
        if m.group(2) is not None:
            out.append(('H', re.sub('<[^>]+>', '', m.group(2)).strip()))
        elif m.group(3) is not None:
            rows = []
            for tr in re.findall(r'<tr[^>]*>([\s\S]*?)</tr>', m.group(3)):
                cells = [re.sub('<[^>]+>', '', c).strip() for c in re.findall(r'<t[dh][^>]*>([\s\S]*?)</t[dh]>', tr)]
                if any(cells):
                    rows.append(cells)
            if rows:
                out.append(('T', rows))
        else:
            if 'ft-hint' in (m.group(0)[:60]):
                continue
            t = re.sub('<[^>]+>', '', m.group(4)).strip()
            if t:
                out.append(('P', t))
    return out


def span(s, start):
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


def to_json(blocks, title):
    out = []
    for k, v in blocks:
        if k == 'T':
            out.append({'table': v})
        elif k == 'H':
            out.append({'h': v})
        elif HEAD.match(v) and len(v) < 90:
            out.append({'h': v})
        else:
            out.append({'p': v})
    return {'title': title, 'blocks': out}


def title_of(slug):
    h = re.search(r'<h1[^>]*>(.*?)</h1>', open(slug + '.html', encoding='utf-8').read(), re.S)
    return re.sub('<[^>]+>', '', h.group(1)).strip() if h else slug


def apply(slug, direction):
    docx, page = 'files/%s.docx' % slug, slug + '.html'
    if direction == 'A':                      # الـWord أحدث → الصفحة تتبني منه
        bl = docx_blocks(docx)
        title = bl[0][1] if bl and bl[0][0] == 'P' else title_of(slug)
        d = to_json(bl, title)
        html = bp.block(d)
        s = open(page, encoding='utf-8').read()
        i = s.find('<div id="contract-fulltext"')
        e = span(s, i)
        s = s[:i] + html + s[e:]
        open(page, 'w', encoding='utf-8').write(s)
        bp.sync_sections(page, d)
        return sum(1 for b in d['blocks'] if 'table' in b)
    else:                                     # الصفحة أحدث → الـWord يتبني منها
        bl = page_blocks(page)
        d = to_json(bl, title_of(slug))
        json.dump(d, open('/tmp/_b.json', 'w', encoding='utf-8'), ensure_ascii=False)
        bp.build_docx('/tmp/_b.json', docx)
        return sum(1 for b in d['blocks'] if 'table' in b)


if __name__ == '__main__':
    only = sys.argv[1:] or None
    for direction, slugs in (('A', A), ('B', B)):
        for slug in slugs:
            if only and slug not in only:
                continue
            if not (os.path.exists('files/%s.docx' % slug) and os.path.exists(slug + '.html')):
                print(slug, 'مفقود')
                continue
            try:
                nt = apply(slug, direction)
                dp, dt, dr = (lambda p: (p[0], p[1], p[2]))(
                    (lambda b: (sum(1 for k, _ in b if k == 'P'), sum(1 for k, _ in b if k == 'T'),
                                sum(len(v) for k, v in b if k == 'T')))(docx_blocks('files/%s.docx' % slug)))
                s = open(slug + '.html', encoding='utf-8').read()
                i = s.find('<div id="contract-fulltext"')
                j = s.find('</main>', i)
                seg = s[i:j if j > 0 else len(s)]
                pp = len(re.findall(r'<p[ >]', seg)) + len(re.findall(r'<h3', seg))
                pt = len(re.findall(r'<table', seg))
                pr = len(re.findall(r'<tr>', seg))
                print('%-32s %s | Word: %d فقرة %d جدول %d صف | الصفحة: %d فقرة %d جدول %d صف | %s'
                      % (slug, direction, dp, dt, dr, pp, pt, pr, 'مطابق' if (dp == pp and dt == pt and dr == pr) else 'فرق'))
            except Exception as e:
                print(slug, 'ERR', e)
