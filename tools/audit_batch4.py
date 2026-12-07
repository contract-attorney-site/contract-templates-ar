#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""فحص بنية الجداول في صفحات النماذج (الدفعة ٤: 121-160).

    python3 tools/audit_batch4.py            # ملخص
    python3 tools/audit_batch4.py --json     # تفاصيل لكل صفحة
"""
import os, re, sys, json, zipfile, glob
import xml.etree.ElementTree as ET
from bs4 import BeautifulSoup

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'


def docx_counts(path):
    with zipfile.ZipFile(path) as z:
        xml = z.read('word/document.xml')
    root = ET.fromstring(xml)
    body = root.find(W + 'body')
    tbls = body.findall('.//' + W + 'tbl')
    rows = sum(len(t.findall(W + 'tr')) for t in tbls)
    cells = 0
    empty = 0
    for t in tbls:
        for tc in t.iter(W + 'tc'):
            cells += 1
            txt = ''.join(n.text or '' for n in tc.iter(W + 't')).strip()
            if not txt:
                empty += 1
    title_tbl = 0
    for t in tbls:
        trs = t.findall(W + 'tr')
        if len(trs) == 1 and len(trs[0].findall(W + 'tc')) == 1:
            title_tbl += 1
    return {'tables': len(tbls), 'rows': rows, 'cells': cells, 'empty': empty,
            'title_tables': title_tbl}


def page_info(path):
    html = open(path, encoding='utf-8').read()
    soup = BeautifulSoup(html, 'html.parser')
    ft = soup.find(id='contract-fulltext')
    out = {'tables': 0, 'rows': 0, 'cells': 0, 'empty': 0,
           'no_thead': [], 'th_no_scope': 0, 'th_total': 0,
           'no_caption': 0, 'nested': 0, 'br_runs': 0,
           'pseudo_heading': 0, 'dash_lists': 0, 'short_spaces': 0,
           'sig_rows': 0, 'tables_in_ft': 0}
    if ft is None:
        return out
    # <br><br> متسلسل
    out['br_runs'] = len(re.findall(r'<br\s*/?>\s*<br', html))
    # قوائم بشرطات يدوية
    out['dash_lists'] = len(re.findall(r'<p>\s*[-–•*]\s', html))
    # عناوين فرعية جوه <p> (سطر قصير كله <b>)
    for p in ft.find_all('p'):
        b = p.find(['b', 'strong'])
        if b and len(p.get_text(strip=True)) < 70 and b.get_text(strip=True) == p.get_text(strip=True):
            out['pseudo_heading'] += 1
    for t in ft.find_all('table'):
        out['tables'] += 1
        if t.find('table'):
            out['nested'] += 1
        ths = t.find_all('th')
        out['th_total'] += len(ths)
        out['th_no_scope'] += sum(1 for th in ths if not th.get('scope'))
        if not t.find('thead'):
            first_tr = t.find('tr')
            has_th = bool(first_tr and first_tr.find('th'))
            out['no_thead'].append('real' if has_th else 'inventory')
        if not t.find('caption'):
            out['no_caption'] += 1
        rows = t.find_all('tr')
        out['rows'] += len(rows)
        for tr in rows:
            cells = tr.find_all(['td', 'th'])
            out['cells'] += len(cells)
            txts = [c.get_text(' ', strip=True) for c in cells]
            if txts and all(not x for x in txts):
                pass
            out['empty'] += sum(1 for c, x in zip(cells, txts) if not x and not c.find('input'))
            row_txt = ' '.join(txts)
            if 'التوقيع' in row_txt and ('الاسم' in row_txt or 'اسم' in row_txt):
                out['sig_rows'] += 1
    # مساحات كتابة قصيرة (أقل من ٦ نقاط/شرطات)
    for cell in ft.find_all(['td', 'th']):
        txt = cell.get_text(strip=True)
        if txt and re.fullmatch(r'[._\-–\s]+', txt) and len(txt.strip(' ._-–')) == 0:
            if len(re.sub(r'\s', '', txt)) < 6:
                out['short_spaces'] += 1
    return out


def main():
    pages = sorted(glob.glob(os.path.join(ROOT, '*.html')))
    rows, fails = [], {}
    tot = {'no_thead': 0, 'th_no_scope': 0, 'no_caption': 0, 'nested': 0,
           'br_runs': 0, 'pseudo_heading': 0, 'dash_lists': 0, 'short_spaces': 0,
           'table_mismatch': 0, 'row_mismatch': 0, 'empty_mismatch': 0, 'pages': 0}
    for p in pages:
        base = os.path.basename(p)[:-5]
        html = open(p, encoding='utf-8').read()
        if 'id="contract-fulltext"' not in html:
            continue
        tot['pages'] += 1
        pi = page_info(p)
        dc = docx_counts(os.path.join(ROOT, 'files', base + '.docx')) if os.path.exists(os.path.join(ROOT, 'files', base + '.docx')) else None
        f = []
        if dc:
            # فروق معروفة موثقة (AUDIT-BATCH4.md): جدول عنوان 1×1 في الورد ≡ h2 في الصفحة،
            # وصف توقيع إضافي في الصفحة. المعيار: صفر محتوى ضايع.
            if pi['tables'] != dc['tables'] - dc.get('title_tables', 0):
                f.append('جداول: صفحة %d / وورد %d' % (pi['tables'], dc['tables'])); tot['table_mismatch'] += 1
            if pi['rows'] != dc['rows']:
                f.append('صفوف: صفحة %d / وورد %d' % (pi['rows'], dc['rows'])); tot['row_mismatch'] += 1
            if pi['empty'] != dc['empty']:
                f.append('خلايا فاضية: صفحة %d / وورد %d' % (pi['empty'], dc['empty'])); tot['empty_mismatch'] += 1
        real_thead = [t for t in pi['no_thead'] if t != 'inventory']
        if real_thead:
            f.append('جدول بلا thead: %d' % len(real_thead)); tot['no_thead'] += len(real_thead)
        if pi['th_no_scope']:
            f.append('th بلا scope: %d' % pi['th_no_scope']); tot['th_no_scope'] += pi['th_no_scope']
        if pi['no_caption']:
            f.append('جدول بلا caption: %d' % pi['no_caption']); tot['no_caption'] += pi['no_caption']
        if pi['nested']:
            f.append('جدول جوه جدول: %d' % pi['nested']); tot['nested'] += pi['nested']
        if pi['br_runs']:
            f.append('<br><br>: %d' % pi['br_runs']); tot['br_runs'] += pi['br_runs']
        if pi['pseudo_heading']:
            f.append('عنوان جوه p: %d' % pi['pseudo_heading']); tot['pseudo_heading'] += pi['pseudo_heading']
        if pi['dash_lists']:
            f.append('قائمة بشرطات: %d' % pi['dash_lists']); tot['dash_lists'] += pi['dash_lists']
        if pi['short_spaces']:
            f.append('مساحة كتابة قصيرة: %d' % pi['short_spaces']); tot['short_spaces'] += pi['short_spaces']
        if f:
            fails[base] = f
        rows.append({'page': base, 'page_counts': pi, 'docx': dc, 'fails': f})
    if '--json' in sys.argv:
        print(json.dumps({'totals': tot, 'pages': rows}, ensure_ascii=False, indent=1))
        return
    print('صفحات نماذج: %d | صفحات فيها ملاحظة: %d' % (tot['pages'], len(fails)))
    print('جداول مختلفة عن الـWord: %d | صفوف مختلفة: %d | خلايا فاضية مختلفة: %d' %
          (tot['table_mismatch'], tot['row_mismatch'], tot['empty_mismatch']))
    print('بلا thead: %d | th بلا scope: %d | بلا caption: %d | جدول جوه جدول: %d' %
          (tot['no_thead'], tot['th_no_scope'], tot['no_caption'], tot['nested']))
    print('<br><br>: %d | عنوان جوه p: %d | قوائم بشرطات: %d | مساحات قصيرة: %d' %
          (tot['br_runs'], tot['pseudo_heading'], tot['dash_lists'], tot['short_spaces']))
    for k, v in list(fails.items())[:12]:
        print('  -', k, '::', ' | '.join(v[:4]))


if __name__ == '__main__':
    main()
