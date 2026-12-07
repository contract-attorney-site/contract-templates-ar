#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يخلي أي جدول أوسع من مساحة النص بأكتر من ٢٪ بعرض ١٠٠٪ من مساحة النص (tblW pct 5000).
الجداول اللي فرقها ≤ ٢٪ (ضجيج) مايتلمسوش.

    python3 tools/fix_docx_table_widths.py --one files/x.docx
    python3 tools/fix_docx_table_widths.py --dry-run
    python3 tools/fix_docx_table_widths.py
"""
import zipfile, glob, re, sys, os, shutil

BACKUP = '/downloads/docx-backup-tblw-20261207'
TOL = 0.02


def text_width(doc):
    sec = re.findall(r'<w:sectPr.*?</w:sectPr>', doc, re.S)[-1]
    w = int(re.search(r'<w:pgSz w:w="(\d+)"', sec).group(1))
    m = re.search(r'<w:pgMar[^/]*/>', sec).group(0)
    return w - int(re.search(r'w:left="(\d+)"', m).group(1)) - int(re.search(r'w:right="(\d+)"', m).group(1))


def table_width(t):
    g = re.findall(r'<w:gridCol w:w="(\d+)"', t)
    tw = sum(int(x) for x in g) if g else 0
    d = re.search(r'<w:tblW[^/]*/>', t)
    if d and 'dxa' in d.group(0):
        tw = max(tw, int(re.search(r'w:w="(\d+)"', d.group(0)).group(1)))
    return tw


def text_of(path):
    z = zipfile.ZipFile(path); out = []
    for n in ['word/document.xml'] + sorted(x for x in z.namelist() if re.match(r'word/footer\d*\.xml', x)):
        out.append(''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', z.read(n).decode('utf-8'))))
    return '\n'.join(out)


def fix(path, dry=False):
    import docx
    from docx.oxml.ns import qn
    z = zipfile.ZipFile(path); doc_xml = z.read('word/document.xml').decode('utf-8'); z.close()
    tw = text_width(doc_xml)
    limit = tw * (1 + TOL)
    d = docx.Document(path)
    changed = 0
    for tbl in d.element.body.iter(qn('w:tbl')):
        grid = tbl.find(qn('w:tblGrid'))
        cols = [int(c.get(qn('w:w'))) for c in grid.findall(qn('w:gridCol'))] if grid is not None else []
        tw_tbl = sum(cols)
        tblPr = tbl.find(qn('w:tblPr'))
        if tblPr is None:
            continue
        all_w = tblPr.findall(qn('w:tblW'))
        for w in all_w:
            if w.get(qn('w:type')) == 'dxa':
                tw_tbl = max(tw_tbl, int(w.get(qn('w:w')) or 0))
        if tw_tbl <= limit:
            continue
        if not all_w:
            w = tblPr.makeelement(qn('w:tblW'), {})
            tblPr.insert(0, w)
            all_w = [w]
        for w in all_w:
            w.set(qn('w:type'), 'pct')
            w.set(qn('w:w'), '5000')
        changed += 1
    # استثناءات خصائص الجدول داخل الصفوف (w:tblPrEx) — بتفرض عرض أوسع من النص
    for ex in d.element.body.iter(qn('w:tblPrEx')):
        w = ex.find(qn('w:tblW'))
        if w is None:
            continue
        if w.get(qn('w:type')) == 'dxa' and int(w.get(qn('w:w')) or 0) > limit:
            w.set(qn('w:type'), 'pct')
            w.set(qn('w:w'), '5000')
            changed += 1
    if not changed:
        return 'no-wide-table'
    if dry:
        return f'would-fix({changed})'
    before = text_of(path)
    d.save(path)
    if text_of(path) != before:
        shutil.copy(f'{BACKUP}/{os.path.basename(path)}', path)
        return 'text-mismatch-reverted'
    return f'fixed({changed})'


def main():
    a = sys.argv[1:]; dry = '--dry-run' in a
    if '--one' in a:
        p = a[a.index('--one') + 1]
        print(os.path.basename(p), '→', fix(p, dry)); return
    stats = {}
    for f in sorted(glob.glob('files/*.docx')):
        r = fix(f, dry)
        stats[r] = stats.get(r, 0) + 1
    print('نتيجة عرض الجداول:', dict(sorted(stats.items(), key=lambda kv: -kv[1])))


if __name__ == '__main__':
    main()
