#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""دفع دفعات جاهزة: صفحات + وورد + معاينات + توكن الكاش + sitemap.

    python3 tools/publish_batches.py <zip>... --loose slug1,slug2,...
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
DL = '/downloads'


def token(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()[:8]


def place(slug, html_src, docx_src, previews, out):
    shutil.copy(html_src, os.path.join(ROOT, slug + '.html'))
    shutil.copy(docx_src, os.path.join(ROOT, 'files', slug + '.docx'))
    n = 0
    for p in previews:
        base = os.path.basename(p)
        if base.startswith(slug):
            shutil.copy(p, os.path.join(ROOT, 'assets', 'preview', base))
            n += 1
    out.append((slug, token(os.path.join(ROOT, 'files', slug + '.docx')), n))


def main():
    zips = [a for a in sys.argv[1:] if a.endswith('.zip')]
    loose = []
    for a in sys.argv[1:]:
        if a.startswith('--loose='):
            loose = [s for s in a.split('=', 1)[1].split(',') if s]
    out = []
    for z in zips:
        d = tempfile.mkdtemp()
        with zipfile.ZipFile(z if os.path.isabs(z) else os.path.join(DL, z)) as zf:
            zf.extractall(d)
        for h in glob.glob(os.path.join(d, '**', '*.html'), recursive=True):
            slug = os.path.basename(h)[:-5]
            dx = os.path.join(d, 'files', slug + '.docx')
            if not os.path.exists(dx):
                dx2 = glob.glob(os.path.join(d, '**', slug + '*.docx'), recursive=True)
                if not dx2:
                    print('MISSING DOCX', slug)
                    continue
                dx = dx2[0]
            pv = glob.glob(os.path.join(d, '**', slug + '-page1-v4.webp'), recursive=True)
            place(slug, h, dx, pv, out)
        shutil.rmtree(d)
    for slug in loose:
        h = sorted(glob.glob(os.path.join(DL, slug + '-*.html')))
        dx = sorted(glob.glob(os.path.join(DL, slug + '-*.docx')))
        if not h or not dx:
            print('MISSING LOOSE', slug)
            continue
        place(slug, h[0], dx[0], glob.glob(os.path.join(DL, 'assets', 'preview', slug + '*')), out)

    subprocess.run(['python3', 'tools/post_batch_fix.py'], cwd=ROOT, capture_output=True, text=True)
    # خطوة التنضيف: أي حارس طباعة/نسخ يتشال قبل الدفع
    subprocess.run(['python3', 'tools/clean_guard.py'], cwd=ROOT, capture_output=True, text=True)

    # توكن الكاش في رابط الوورد، وتوكن للمعاينة لو الصورة جديدة على الحيّ
    for slug, tok, nprev in out:
        p = os.path.join(ROOT, slug + '.html')
        t = open(p, encoding='utf-8').read()
        t2 = re.sub(r'(files/%s\.docx\?v=)[0-9a-f]*' % re.escape(slug), r'\g<1>' + tok, t)
        pv = os.path.join(ROOT, 'assets', 'preview', slug + '-page1-v4.webp')
        if os.path.exists(pv):
            ptok = token(pv)
            t2 = re.sub(r'(assets/preview/%s-page1-v4\.webp)(\?v=[0-9a-f]*)?' % re.escape(slug),
                        r'\g<1>?v=' + ptok, t2)
        if t2 != t:
            open(p, 'w', encoding='utf-8').write(t2)

    # sitemap
    sm = open(os.path.join(ROOT, 'sitemap.xml'), encoding='utf-8').read()
    add = ''
    for slug, _, _ in out:
        u = 'https://arabiccontracts.com/%s.html' % slug
        if u in sm:
            continue
        add += '<url><loc>%s</loc><lastmod>2026-12-07</lastmod></url>\n' % u
    if add:
        open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8').write(
            sm.replace('</urlset>', add + '</urlset>'))
    print('pages placed: %d | sitemap added: %d | sitemap total: %d'
          % (len(out), add.count('<loc>'), open(os.path.join(ROOT, 'sitemap.xml'), encoding='utf-8').read().count('<loc>')))

    # فحص محلي: كل صفحة جديدة صورتها المعاينة موجودة وملف الوورد موجود
    bad = []
    for slug, tok, nprev in out:
        t = open(os.path.join(ROOT, slug + '.html'), encoding='utf-8').read()
        m = re.search(r'assets/preview/([a-z0-9.\-]+\.webp)', t)
        if not m or not os.path.exists(os.path.join(ROOT, 'assets', 'preview', m.group(1))):
            bad.append((slug, m.group(1) if m else 'no-preview-ref'))
        if not os.path.exists(os.path.join(ROOT, 'files', slug + '.docx')):
            bad.append((slug, 'no-docx'))
    print('local check: %d ok, %d problems' % (len(out) - len(bad), len(bad)))
    for b in bad:
        print('  PROBLEM', b)
    for slug, tok, nprev in out:
        print('  %-40s tok=%s previews=%d' % (slug, tok, nprev))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
