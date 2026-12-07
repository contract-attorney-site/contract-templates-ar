#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""og لكل صفحة في الـsitemap، بنوعين:
  - صفحة فيها نموذج (فيها files/<slug>.docx و #contract-fulltext): صورة بغلاف ورق النموذج نفسه.
  - صفحة موقع (سياسة، مقال، فهرس، صفحة اختيار): عنوان + سطر مناسب للصفحة، مفيش ورقة عقد
    ومفيش «نموذج وورد جاهز للتعديل».
بيكتب tools/og_manifest.json عشان check_og.sh يتأكد إن كل صفحة صورتها هي المتوقعة بالنوع الصح.
"""
import os, re, json, glob, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
spec = importlib.util.spec_from_file_location('og', os.path.join(HERE, 'make_og.py'))
og = importlib.util.module_from_spec(spec); spec.loader.exec_module(og)

# سطر تحت العنوان لكل صفحة موقع (مش نموذج)
SITE_TAG = {
    '': '١٨٧ نموذج عقد مجاني بالكامل',
    'index': '١٨٧ نموذج عقد مجاني بالكامل',
    'catalog': '١٨٧ نموذج عقد جاهز للتحميل',
    'articles': 'مقالات تشرح العقود',
    'terms': 'القواعد التي تحكم استخدام الموقع',
    'privacy': 'كيف نتعامل مع بياناتك',
    'cookies': 'ملفات الارتباط على الموقع',
    'disclaimer': 'حدود المسؤولية',
    'refund': 'الاسترجاع والاستبدال',
    'contact': 'تواصل معنا',
    'which-contract': 'دليل اختيار النموذج',
    'request': 'اطلب نموذجك',
    'custom-contract': 'نموذج مخصص لاحتياجك',
    'custom-contract-order': 'طلب نموذج مخصص',
    'nda': 'اختار النموذج المناسب',
    'rent': 'اختار النموذج المناسب',
    'not-fit': 'اطلب نموذجًا مخصصًا',
}
SITE_TAG_EN = {
    'en': '187 free Word templates',
    'catalog': '187 Word templates',
    'terms': 'How the site may be used',
    'privacy': 'How we handle your data',
    'cookies': 'Cookies on this site',
    'disclaimer': 'Limits of our liability',
    'refund': 'Refunds and returns',
}
ARTICLE_TAG = 'مقال عن العقود'

# صفحات نموذج ملهاش معاينة خاصة: بتاخد ورقة من أقرب مستند (نفس قاعدة regen_og.py)
FALL = {
    'nda': 'nda-mutual', 'mutual-nda-agreement': 'nda-mutual', 'mulhaq': 'nda-mutual',
    'mou': 'partnership-contract', 'partner': 'partnership-contract',
    'tpl-digital-marketing': 'social-media-management',
    'custom-contract': 'legal-fees-contract', 'custom-contract-order': 'legal-fees-contract',
    'custom-contract-received': 'legal-fees-contract', 'catalog': 'legal-fees-contract',
    'sale': 'legal-fees-contract', 'commission': 'legal-fees-contract',
    'services': 'legal-services-contract', 'freelance': 'legal-services-contract',
    'rent': 'residential-lease', 'broker': 'brokerage-contract',
}
NO_PAPER = {'404', 'not-fit'}
TAG_OVERRIDE = {'404': 'اطلب نموذجًا مخصصًا', 'not-fit': 'اطلب نموذجًا مخصصًا'}


def tofile(u):
    p = u.replace('https://arabiccontracts.com/', '').split('?')[0]
    if p == '':
        return 'index.html'
    if p.endswith('/'):
        return p + 'index.html'
    if os.path.exists(os.path.join(ROOT, p)):
        return p
    if os.path.exists(os.path.join(ROOT, p + '.html')):
        return p + '.html'
    return p


def slug_of(page):
    parts = page.split('/'); base = parts[-1][:-5]
    en = page.startswith('en/')
    if base == 'index':
        if len(parts) == 1:
            return 'home'
        return ('en-' + parts[-2]) if en else parts[-2]
    return ('en-' + base) if en else base


def classify(page, html):
    base = os.path.basename(page)[:-5]
    return 'template' if (os.path.exists(os.path.join(ROOT, 'files', base + '.docx'))
                          and 'id="contract-fulltext"' in html) else 'site'


def site_tag(page):
    base = os.path.basename(page)[:-5]
    en = page.startswith('en/')
    if en:
        if page == 'en/index.html':
            return SITE_TAG_EN['en']
        if base == 'index':
            return SITE_TAG_EN.get(page.split('/')[-2], 'Free Word contract templates')
        return SITE_TAG_EN.get(base, 'Free Word contract templates')
    if base == 'index' and page != 'index.html':
        return SITE_TAG.get(page.split('/')[0], '')
    if page == 'index.html':
        return SITE_TAG['index']
    if page.startswith('articles/') and base != 'index':
        return ARTICLE_TAG
    return SITE_TAG.get(base, 'عقود ونماذج إدارية جاهزة للتعديل')


def preview_slug(slug):
    for v in ('v4', 'v3', 'v2', 'v1'):
        g = sorted(glob.glob(os.path.join(ROOT, 'assets/preview/%s-page1-%s*.webp' % (slug, v))))
        if g:
            return g[0]
    return None


def own_preview(page):
    base = os.path.basename(page)[:-5]
    pre = 'en-' if page.startswith('en/') else ''
    for v in ('v4', 'v3', 'v2', 'v1'):
        g = sorted(glob.glob(os.path.join(ROOT, 'assets/preview/%s%s-page1-%s*.webp' % (pre, base, v))))
        if g:
            return g[0]
    return None


def main(only=None):
    urls = re.findall(r'<loc>([^<]+)</loc>', open(os.path.join(ROOT, 'sitemap.xml'), encoding='utf-8').read())
    manifest, failed, counts = {}, [], {'template': 0, 'site': 0}
    for u in urls:
        page = tofile(u)
        if not os.path.exists(os.path.join(ROOT, page)):
            failed.append((u, 'الصفحة مش موجودة')); continue
        html = open(os.path.join(ROOT, page), encoding='utf-8').read()
        kind = classify(page, html)
        if only and kind != only:
            continue
        m = re.search(r'og:image["\'][^>]*?content=["\']([^"\']+)', html)
        if not m:
            failed.append((u, 'مفيش وسم og:image')); continue
        rel = m.group(1).strip().replace('https://arabiccontracts.com/', '').lstrip('/')
        out = os.path.join(ROOT, rel)
        title = re.search(r'<title>([^<]+)', html).group(1)
        en = page.startswith('en/')
        try:
            if kind == 'template':
                base = os.path.basename(page)[:-5]
                pv = None if base in NO_PAPER else own_preview(page)
                if pv is None and base in FALL:
                    pv = preview_slug(FALL[base])
                og.build(out, title, tag=TAG_OVERRIDE.get(base), preview=pv, lang='en' if en else 'ar')
            else:
                if page == 'index.html':
                    title = 'محامي عقود جاهزة للتعديل'
                elif page == 'catalog.html':
                    title = 'كتالوج النماذج'
                elif page == 'en/catalog.html':
                    title = 'Catalogue'
                og.build_plain(out, title, site_tag(page), lang='en' if en else 'ar')
        except Exception as e:
            failed.append((u, str(e)[:90])); continue
        manifest[u] = {'file': rel, 'kind': kind}
        counts[kind] += 1
    json.dump(manifest, open(os.path.join(HERE, 'og_manifest.json'), 'w'), ensure_ascii=False, indent=1, sort_keys=True)
    print('نماذج: %d | صفحات موقع: %d | فشل: %d' % (counts['template'], counts['site'], len(failed)))
    for f in failed[:10]:
        print('  FAIL', f[0], '::', f[1])
    return 0 if not failed else 1


if __name__ == '__main__':
    import sys
    raise SystemExit(main(sys.argv[1] if len(sys.argv) > 1 else None))
