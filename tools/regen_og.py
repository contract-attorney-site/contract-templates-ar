#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني صورة og لكل صفحة عندها og:image، بورقة من معاينة الصفحة نفسها أو أقرب مستند."""
import os, re, glob, json, sys, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
spec = importlib.util.spec_from_file_location('og', os.path.join(HERE, 'make_og.py'))
og = importlib.util.module_from_spec(spec); spec.loader.exec_module(og)

NO_PAPER = {'404', 'not-fit'}
TAG_OVERRIDE = {'404': 'اطلب نموذجًا مخصصًا', 'not-fit': 'اطلب نموذجًا مخصصًا'}

FALL = {
 'nda': 'nda-mutual', 'mutual-nda-agreement': 'nda-mutual', 'mulhaq': 'nda-mutual',
 'mou': 'partnership-contract', 'partner': 'partnership-contract',
 'tpl-digital-marketing': 'social-media-management',
 'custom-contract': 'legal-fees-contract', 'custom-contract-order': 'legal-fees-contract',
 'custom-contract-received': 'legal-fees-contract', 'index': 'legal-fees-contract',
 'catalog': 'legal-fees-contract', 'sale': 'legal-fees-contract',
 'commission': 'legal-fees-contract', 'not-fit': 'legal-fees-contract', '404': 'legal-fees-contract',
 'services': 'legal-services-contract', 'freelance': 'legal-services-contract',
 'rent': 'residential-lease', 'broker': 'brokerage-contract',
}

def own_preview(base, en=False):
    pre = 'en-' if en else ''
    for v in ('v4', 'v3', 'v2', 'v1'):
        g = sorted(glob.glob(os.path.join(ROOT, 'assets/preview/%s%s-page1-%s*.webp' % (pre, base, v))))
        if g:
            return g[0]
    return None

def main(pages=None):
    cat = {}
    p = '/tmp/cat.json'
    if os.path.exists(p):
        cat = json.load(open(p))
    done, failed, fallback, noprev = [], [], [], []
    files = pages or sorted(glob.glob(os.path.join(ROOT, '*.html')))
    for page in files:
        page = page if os.path.isabs(page) else os.path.join(ROOT, page)
        base = os.path.basename(page)[:-5]
        t = open(page, encoding='utf-8').read()
        m = re.search(r'og:image["\'][^>]*?content=["\']([^"\']+)', t)
        if not m:
            continue
        url = m.group(1); out = os.path.join(ROOT, url.replace('https://arabiccontracts.com/', ''))
        title = re.search(r'<title>([^<]+)', t).group(1)
        pv = None if base in NO_PAPER else own_preview(base); fb = False
        if pv is None and base not in NO_PAPER and base in FALL:
            pv = own_preview(FALL[base]); fb = pv is not None
        if pv is None:
            c = cat.get(base)
            if c:
                for s, cc in cat.items():
                    if cc == c and s != base:
                        p2 = own_preview(s)
                        if p2:
                            pv, fb = p2, True; break
        if pv is None:
            noprev.append(base)
        try:
            info = og.build(out, title, tag=TAG_OVERRIDE.get(base), preview=pv)
            done.append(base)
            if fb:
                fallback.append({'page': base, 'used': os.path.basename(pv)})
        except Exception as e:
            failed.append({'page': base, 'error': str(e)[:160]})
    res = {'generated': len(done), 'failed': len(failed), 'failed_list': failed,
           'fallback': len(fallback), 'fallback_list': fallback, 'no_preview': noprev}
    print(json.dumps(res, ensure_ascii=False, indent=1))
    return res

if __name__ == '__main__':
    main(sys.argv[1:] or None)
