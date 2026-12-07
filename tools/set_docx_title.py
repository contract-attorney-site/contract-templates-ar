#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يضبط خاصية Title في docProps/core.xml لكل ملف وورد، ويتأكد إن نص الملف ما اتغيرش حرف بحرف."""
import os, re, sys, glob, shutil, zipfile, tempfile
import docx

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKUP = '/downloads/docx-backup-title-20261207'
CORE = 'docProps/core.xml'


def full_text(path):
    d = docx.Document(path)
    parts = [p.text for p in d.paragraphs]
    for t in d.tables:
        for row in t.rows:
            for c in row.cells:
                parts.append(c.text)
    return '\n'.join(parts)


def page_title(slug):
    p = os.path.join(ROOT, slug + '.html')
    if not os.path.exists(p):
        return None
    h = open(p, encoding='utf-8').read()
    m = re.search(r'<title>([^<]+)', h)
    if not m:
        return None
    return re.split(r'\s*\|\s*', m.group(1))[0].strip()


def set_title(path, title):
    tmp = path + '.tmp'
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == CORE:
                s = data.decode('utf-8')
                esc = (title.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;'))
                if '<dc:title>' in s:
                    s = re.sub(r'<dc:title>.*?</dc:title>', '<dc:title>%s</dc:title>' % esc, s, flags=re.S)
                elif '<dc:title/>' in s:
                    s = s.replace('<dc:title/>', '<dc:title>%s</dc:title>' % esc)
                else:
                    s = re.sub(r'(<cp:coreProperties[^>]*>)', r'\1<dc:title>%s</dc:title>' % esc, s, count=1)
                data = s.encode('utf-8')
            zout.writestr(item, data)
    os.replace(tmp, path)


def main():
    files = sorted(glob.glob(os.path.join(ROOT, 'files', '*.docx')))
    changed = reverted = same_text = 0
    problems = []
    for f in files:
        slug = os.path.basename(f)[:-5]
        title = page_title(slug) or slug
        bak = os.path.join(BACKUP, os.path.basename(f))
        if not os.path.exists(bak):
            problems.append((slug, 'مفيش نسخة احتياطية')); continue
        before = full_text(f)
        try:
            set_title(f, title)
            after = full_text(f)
        except Exception as e:
            shutil.copy2(bak, f)
            reverted += 1
            problems.append((slug, 'خطأ: %s' % str(e)[:50])); continue
        if after == before:
            same_text += 1; changed += 1
        else:
            shutil.copy2(bak, f)
            reverted += 1
            problems.append((slug, 'النص اتغير'))
    now = len(glob.glob(os.path.join(ROOT, 'files', '*.docx')))
    print('ملفات: %d | اتعدلت: %d | رجعت: %d | النص متطابق في: %d من %d' %
          (now, changed, reverted, same_text, len(files)))
    for p in problems[:8]:
        print('  !', p)
    return 0 if (reverted == 0 and now == 187) else 1


if __name__ == '__main__':
    raise SystemExit(main())
