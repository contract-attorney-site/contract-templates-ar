#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""أدوات روابط التحميل: توحيد الهاش على sha256 + حاجز طرق التحميل اللي بتتخطى البوابة."""
import os, re, hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def unify_v(path, root=None):
    """يعيد حساب ?v= لكل لينك /files/ من الملف نفسه (sha256 أول ٨ حروف)."""
    root = root or ROOT
    h = open(path, encoding='utf-8').read()

    def rep(m):
        fn = m.group(1)
        p = os.path.join(root, 'files', fn)
        if not os.path.exists(p):
            return m.group(0)
        return '/files/%s?v=%s' % (fn, hashlib.sha256(open(p, 'rb').read()).hexdigest()[:8])

    h2 = re.sub(r'/files/([^"\'?\s]+)\?v=([0-9a-f]+)', rep, h)
    if h2 != h:
        open(path, 'w', encoding='utf-8').write(h2)
        return True
    return False


def file_hash(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()[:8]


DL_HREF = re.compile(r'/files/([^"\'?\s]+)\?v=([0-9a-f]{8})')


def bypass_downloads(html, slug):
    """أي طريق تحميل في الصفحة مش على شكل /files/<نفس الـslug>.docx|pdf?v=sha256[8] = فشل."""
    fails = []
    # عناصر التحميل: زر ft-dl-btn، أو أي رابط جوه بلوك egy-dl
    blocks = re.findall(r'<div[^>]*class="[^"]*egy-dl[^"]*"[^>]*>(.*?)</div>', html, re.S)
    hrefs = []
    for b in blocks:
        hrefs += re.findall(r'href="([^"]+)"', b)
    for m in re.finditer(r'<a[^>]*class="[^"]*ft-dl-btn[^"]*"[^>]*>', html):
        hm = re.search(r'href="([^"]+)"', m.group(0))
        if hm:
            hrefs.append(hm.group(1))
    for href in hrefs:
        mm = DL_HREF.fullmatch(href)
        if not mm:
            fails.append('طريق تحميل بيتخطى البوابة: %s' % href[:90])
            continue
        fn, _ = mm.groups()
        if not fn.startswith(slug + '.'):
            fails.append('لينك تحميل لعقد تاني: %s' % href[:90])
    return fails
