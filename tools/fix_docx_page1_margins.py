#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يوحّد هوامش الصفحة الأولى (أول sectPr) على 1247 twip للملفات اللي صفحتها الأولى
فيها نص عقد حقيقي (>500 حرف قبل أول فاصل قسم). الأغلفة (عنوان بس) مايتلمسوش.

    python3 tools/fix_docx_page1_margins.py --one files/x.docx
    python3 tools/fix_docx_page1_margins.py --dry-run
    python3 tools/fix_docx_page1_margins.py
"""
import zipfile, glob, re, sys, os, shutil

TARGET = 1247
BACKUP = '/downloads/docx-backup-page1-20261207'
MIN_CHARS = 500


def text_of(path):
    z = zipfile.ZipFile(path)
    out = []
    for n in ['word/document.xml'] + sorted(x for x in z.namelist() if re.match(r'word/footer\d*\.xml', x)):
        out.append(''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', z.read(n).decode('utf-8'))))
    return '\n'.join(out)


def fix(path, dry=False):
    z = zipfile.ZipFile(path); names = z.namelist(); data = {n: z.read(n) for n in names}; z.close()
    doc = data['word/document.xml'].decode('utf-8')
    secs = list(re.finditer(r'<w:sectPr.*?</w:sectPr>', doc, re.S))
    if len(secs) < 2:
        return 'single-section'
    first = secs[0]
    pre = ''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', doc[:first.start()]))
    if len(pre) <= MIN_CHARS:
        return 'cover-page'
    block = first.group(0)
    m = re.search(r'<w:pgMar[^/]*/>', block)
    if not m:
        return 'no-pgmar'
    old = m.group(0); new = old
    for side in ('top', 'right', 'bottom', 'left'):
        new = re.sub(rf'w:{side}="\d+"', f'w:{side}="{TARGET}"', new)
    if new == old:
        return 'already'
    before = text_of(path)
    doc2 = doc[:first.start()] + block.replace(old, new) + doc[first.end():]
    data['word/document.xml'] = doc2.encode('utf-8')
    if dry:
        return 'would-fix'
    tmp = path + '.tmp'
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as out:
        for n in names:
            out.writestr(n, data[n])
    os.replace(tmp, path)
    if text_of(path) != before:
        shutil.copy(f'{BACKUP}/{os.path.basename(path)}', path)
        return 'text-mismatch-reverted'
    return 'fixed'


def main():
    a = sys.argv[1:]
    dry = '--dry-run' in a
    if '--one' in a:
        p = a[a.index('--one') + 1]
        print(os.path.basename(p), '→', fix(p, dry)); return
    stats = {}
    for f in sorted(glob.glob('files/*.docx')):
        r = fix(f, dry); stats[r] = stats.get(r, 0) + 1
    print('نتيجة هوامش الصفحة الأولى:', stats)


if __name__ == '__main__':
    main()
