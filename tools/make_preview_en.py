#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""معاينات الصفحات الإنجليزية: الغلاف + أول صفحة داخلية، مرسومة من ملف Word الإنجليزي نفسه.
بيتخطى أي عقد ملفه مش موجود، وبيعيد التوليد لو الصور قديمة.
"""
import os, glob, subprocess

SLUGS = ['legal-fees-contract', 'cleaning-services-contract', 'nda-mutual']
W, H = 460, 650
TMP = '/tmp/en_preview'


def run(cmd):
    subprocess.run(cmd, check=True, capture_output=True)


def main():
    from PIL import Image
    os.makedirs('assets/preview', exist_ok=True)
    os.makedirs(TMP, exist_ok=True)
    for slug in SLUGS:
        docx = os.path.join('files', 'en', slug + '.docx')
        if not os.path.exists(docx):
            print('skip %s: no word file' % slug)
            continue
        for f in glob.glob(os.path.join(TMP, slug + '*')):
            os.remove(f)
        run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', TMP, docx])
        pdf = os.path.join(TMP, slug + '.pdf')
        if not os.path.exists(pdf):
            print('skip %s: pdf failed' % slug)
            continue
        run(['pdftoppm', '-f', '1', '-l', '2', '-r', '120', '-png', pdf, os.path.join(TMP, slug)])
        pages = sorted(glob.glob(os.path.join(TMP, slug + '-*.png')))[:2]
        for i, p in enumerate(pages):
            im = Image.open(p).convert('RGB')
            h = int(round(im.height * W / im.width))
            im = im.resize((W, h), Image.LANCZOS)
            if h > H:
                im = im.crop((0, 0, W, H))
            out = os.path.join('assets', 'preview', 'en-%s-%s-v1.webp' % (slug, 'cover' if i == 0 else 'page1'))
            im.save(out, 'WEBP', quality=68, method=6)
            print('%s %d bytes' % (out, os.path.getsize(out)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
