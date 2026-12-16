#!/usr/bin/env python3
"""يفحص sitemap.xml نفسه: كل لينك فيه لازم يكون صفحة قابلة للفهرسة فعلًا.

    python3 tools/check-sitemap-indexability.py

القاعدة (قرار ٥٧٠): مفيش لينك يدخل الخريطة إلا لو صفحته:
  • موجودة في الريبو وبتفتح 200 (مش محذوفة ومش لينك ميت)،
  • مش ستَب تحويل (مسجّلة فى .github/internal/guard/redirects.json)،
  • مفيهاش <meta name="robots" content="noindex...">،
  • الـ canonical بتاعها (لو موجود) بيشاور على نفسها، مش على صفحة تانية.

الفرق عن `tools/sitemap.py --check`: ده بيقارن الملف المتولّد بالملف الموجود،
والفحص ده بيتحقق من قواعد الفهرسة على الملف الموجود نفسه — فبيمسك الليد
اليدوي والانحدار فى منطق التوليد، وكمان بيمسك اللينك المكرر.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://arabiccontracts.com'
SITEMAP = os.path.join(ROOT, 'sitemap.xml')


def stubs():
    p = os.path.join(ROOT, '.github/internal/guard/redirects.json')
    try:
        d = json.load(open(p, encoding='utf-8'))
    except Exception:
        return set()
    return {k.lstrip('/') for k in d.get('file_redirects', {})}


def rel_for(url):
    path = url[len(BASE):].lstrip('/')
    if path == '':
        return 'index.html'
    if path.endswith('/'):
        return path + 'index.html'
    return path


def main():
    if not os.path.exists(SITEMAP):
        print('FAIL: sitemap.xml مش موجود')
        return 1
    xml = open(SITEMAP, encoding='utf-8', errors='replace').read()
    locs = re.findall(r'<loc>\s*([^<\s]+)\s*</loc>', xml)
    skip = stubs()
    bad = []
    seen = set()

    for url in locs:
        if url in seen:
            bad.append(f'{url} — لينك مكرر في الخريطة')
            continue
        seen.add(url)
        if not url.startswith(BASE + '/'):
            bad.append(f'{url} — مش على النطاق الأساسي')
            continue
        rel = rel_for(url)
        full = os.path.join(ROOT, rel)
        if not os.path.isfile(full):
            bad.append(f'{url} — الملف {rel} مش موجود')
            continue
        if rel in skip:
            bad.append(f'{url} — ستَب تحويل (redirects.json)، المفروض مش في الخريطة')
            continue
        s = open(full, encoding='utf-8', errors='replace').read()
        if '<html' not in s.lower():
            bad.append(f'{url} — مش صفحة HTML')
            continue
        if re.search(r'<meta[^>]+name=["\']robots["\'][^>]*noindex', s, re.I):
            bad.append(f'{url} — الصفحة noindex، المفروض مش في الخريطة')
            continue
        m = re.search(r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']+)["\']', s, re.I)
        if m:
            own = url.rstrip('/')
            can = m.group(1).strip().rstrip('/')
            if can and can != own:
                bad.append(f'{url} — الـ canonical بيشاور على {can}')

    if bad:
        print(f'FAIL: {len(bad)} لينك في sitemap.xml مخالف لقاعدة الفهرسة (من {len(locs)}):')
        for b in bad[:40]:
            print('  •', b)
        if len(bad) > 40:
            print(f'  … و{len(bad) - 40} كمان')
        return 1

    print(f'OK: {len(locs)} لينك في sitemap.xml، كلهم صفحات قابلة للفهرسة (مش noindex ومش canonical لصفحة تانية ومش ستَب)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
