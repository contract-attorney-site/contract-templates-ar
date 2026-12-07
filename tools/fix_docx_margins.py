#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يوحّد هوامش جسم المستند على 1247 twip (2.2 سم) في كل ملفات files/*.docx.

- بيغيّر top/right/bottom/left في آخر sectPr (جسم المستند) بس.
- قسم الغلاف (أول sectPr، هوامشه صفر) مايتلمسش.
- header/footer/gutter زي ما هما.
- بيتأكد إن النص متطابق قبل وبعد، وأي ملف مش متطابق = يترجع من النسخة الاحتياطية.

    python3 tools/fix_docx_margins.py --one files/x.docx   # ملف واحد
    python3 tools/fix_docx_margins.py                      # كل الملفات
    python3 tools/fix_docx_margins.py --dry-run
"""
import zipfile, glob, re, sys, os, shutil

TARGET = 1247
BACKUP = '/downloads/docx-backup-margins-20261207'


def text_of(path):
    z = zipfile.ZipFile(path)
    out = []
    for n in ['word/document.xml'] + sorted(x for x in z.namelist() if re.match(r'word/footer\d*\.xml', x)):
        out.append(''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', z.read(n).decode('utf-8'))))
    return '\n'.join(out)


def fix(path, dry=False):
    z = zipfile.ZipFile(path)
    names = z.namelist()
    data = {n: z.read(n) for n in names}
    z.close()
    doc = data['word/document.xml'].decode('utf-8')
    secs = list(re.finditer(r'<w:sectPr.*?</w:sectPr>', doc, re.S))
    if not secs:
        return 'no-sect'
    s = secs[-1]
    block = s.group(0)
    m = re.search(r'<w:pgMar[^/]*/>', block)
    if not m:
        return 'no-pgmar'
    old = m.group(0)
    new = old
    for side in ('top', 'right', 'bottom', 'left'):
        new = re.sub(rf'w:{side}="\d+"', f'w:{side}="{TARGET}"', new)
    if new == old:
        return 'already'
    before = text_of(path)
    doc2 = doc[:s.start()] + block.replace(old, new) + doc[s.end():]
    data['word/document.xml'] = doc2.encode('utf-8')
    if dry:
        return 'would-fix'
    tmp = path + '.tmp'
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as out:
        for n in names:
            out.writestr(n, data[n])
    os.replace(tmp, path)
    after = text_of(path)
    if before != after:
        shutil.copy(f'{BACKUP}/{os.path.basename(path)}', path)
        return 'text-mismatch-reverted'
    return 'fixed'


def main():
    args = sys.argv[1:]
    dry = '--dry-run' in args
    if '--one' in args:
        p = args[args.index('--one') + 1]
        print(os.path.basename(p), '→', fix(p, dry))
        return
    stats = {}
    for f in sorted(glob.glob('files/*.docx')):
        r = fix(f, dry)
        stats[r] = stats.get(r, 0) + 1
    print('نتيجة الهوامش:', stats)


if __name__ == '__main__':
    main()
