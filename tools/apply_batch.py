#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تطبيق دفعة بالـslug: يحفظ نص العقد الحالي، ينضّف الحارس، يحدّث التوكنات.

    python3 tools/apply_batch.py <zip> [<zip>...]
"""
import glob
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def div_span(s):
    m = re.search(r'<div[^>]*id="contract-fulltext"[^>]*>', s)
    if not m:
        return None
    i = m.end()
    d = 1
    for t in re.finditer(r'<div\b|</div>', s[i:]):
        d += 1 if t.group(0) != '</div>' else -1
        if d == 0:
            return (m.start(), i + t.end())
    return None


def body_text(html):
    sp = div_span(html)
    if not sp:
        return None
    chunk = html[sp[0]:sp[1]]
    t = re.sub(r'<[^>]+>', ' ', chunk)
    t = re.sub(r'[\u064B-\u0652\u0670\u0640]', '', t)
    return re.sub(r'\s+', ' ', t).strip()


def tok(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:8]


def main():
    pages = 0
    kept = 0
    prevs = 0
    docxs = 0
    slugs = []
    for z in sys.argv[1:]:
        d = tempfile.mkdtemp()
        with zipfile.ZipFile(z) as zf:
            zf.extractall(d)
        for f in glob.glob(os.path.join(d, '**', '*.html'), recursive=True):
            slug = os.path.basename(f)[:-5]
            new = open(f, encoding='utf-8').read()
            cur_path = os.path.join(ROOT, slug + '.html')
            if os.path.exists(cur_path):
                cur = open(cur_path, encoding='utf-8').read()
                sc, sn = div_span(cur), div_span(new)
                if sc and sn and cur[sc[0]:sc[1]] != new[sn[0]:sn[1]]:
                    # نفس النص؟ ناخد الماركب الجديد (ids، كلاسات) ونحافظ على النص
                    if body_text(cur) == body_text(new):
                        kept += 1  # نص العقد متطابق، الماركب الجديد مقبول
                    else:
                        new = new[:sn[0]] + cur[sc[0]:sc[1]] + new[sn[1]:]
                        kept += 1
            open(cur_path, 'w', encoding='utf-8').write(new)
            pages += 1
            slugs.append(slug)
        for p in glob.glob(os.path.join(d, '**', '*.docx'), recursive=True):
            slug = os.path.basename(p)[:-5]
            if re.search(r'-[0-9a-f]{8}$', slug):
                slug = slug[:-9]
            shutil.copy(p, os.path.join(ROOT, 'files', slug + '.docx'))
            docxs += 1
        for p in glob.glob(os.path.join(d, '**', 'assets', 'preview', '*.webp'), recursive=True):
            shutil.copy(p, os.path.join(ROOT, 'assets', 'preview', os.path.basename(p)))
            prevs += 1
        shutil.rmtree(d)

    # توكنات: الوورد + المعاينة
    for slug in slugs:
        p = os.path.join(ROOT, slug + '.html')
        if not os.path.exists(p):
            continue
        s = open(p, encoding='utf-8').read()
        o = s
        dx = os.path.join(ROOT, 'files', slug + '.docx')
        if os.path.exists(dx):
            s = re.sub(r'(files/%s\.docx\?v=)[0-9a-f]*' % re.escape(slug), r'\g<1>' + tok(dx), s)
        for kind in ('page1-v4', 'cover-v2'):
            pv = os.path.join(ROOT, 'assets', 'preview', '%s-%s.webp' % (slug, kind))
            if os.path.exists(pv):
                s = re.sub(r'(assets/preview/%s-%s\.webp)(\?v=[0-9a-f]*)?' % (re.escape(slug), kind),
                           r'\g<1>?v=' + tok(pv), s)
        if s != o:
            open(p, 'w', encoding='utf-8').write(s)

    subprocess.run(['python3', 'tools/post_batch_fix.py'], cwd=ROOT, capture_output=True, text=True)
    r = subprocess.run(['python3', 'tools/clean_guard.py'], cwd=ROOT, capture_output=True, text=True)
    # إصلاحات لازم تفضل شغالة بعد كل دفعة (الدفعات بترجع نسخ أقدم)
    for script in ('tools/fix_text_defects.py', 'tools/patch_catalog_q.py', 'tools/inject_clause_ids.py'):
        subprocess.run(['python3', script], cwd=ROOT, capture_output=True, text=True)
    print('pages %d | contract body kept %d | docx %d | previews %d' % (pages, kept, docxs, prevs))
    print(r.stdout.strip())
    guard = subprocess.run(['bash', '-c', 'grep -l "user-select:none" *.html | wc -l'],
                           cwd=ROOT, capture_output=True, text=True).stdout.strip()
    print('pages with user-select:none now:', guard)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
