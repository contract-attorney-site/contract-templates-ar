#!/usr/bin/env python3
"""يضيف لـ catalog-index.json صفحات العقود المنشورة اللى ناقصة من الفهرس.

المشكلة: الفاحص بيعرّف «صفحة منتج» من catalog-index.json. الفهرس كان فيه ١١٣٦ عنصر،
والسايت ماب فيه ١٢٦٠ صفحة جذر، منهم ٨٨ صفحة عندها /files/<slug>.docx وبره الفهرس —
يعنى قواعد NO_DOCX و NO_PDF و THIN_CONTRACT و ARTICLE_NO_IN_BODY عمرها ما اشتغلت عليهم.

الاستخدام (من جذر الشيك أوت):
    python3 .github/internal/guard/checker/add_missing_catalog_pages.py

ملاحظة: الحقول المشتقة (الاسم العربي، التصنيف، الاسم المطبَّع) بتتاخد من ميتاداتا الصفحة
نفسها. لو فيه مصدر رسمى للكتالوج، الأحسن يتولّد منه ويبقى السكربت ده حل مؤقت.
"""
import hashlib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
INDEX = os.path.join(HERE, 'catalog-index.json')
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
AR = str.maketrans({'أ': 'ا', 'إ': 'ا', 'آ': 'ا', 'ة': 'ه', 'ى': 'ي', 'ئ': 'ي', 'ؤ': 'و'})


def norm_ar(x):
    return re.sub(r'\s+', ' ', re.sub(r'[\u064B-\u0652]', '', x).translate(AR)).strip()


def main():
    idx = json.load(open(INDEX, encoding='utf-8'))
    have = {r[0] for r in idx}
    sm = open(os.path.join(ROOT, 'sitemap.xml'), encoding='utf-8').read()
    pages = [u.rsplit('/', 1)[1][:-5] for u in re.findall(r'<loc>\s*([^<\s]+)\s*</loc>', sm)
             if re.fullmatch(r'https://arabiccontracts\.com/[a-z0-9\-]+\.html', u)]
    add = []
    for s in sorted(pages):
        if s in have:
            continue
        docx = os.path.join(ROOT, 'files', s + '.docx')
        if not os.path.exists(docx):
            continue          # صفحات أدوات/أدلة، مش نماذج — مش من شغل الفهرس
        h = open(os.path.join(ROOT, s + '.html'), encoding='utf-8', errors='replace').read()
        t = re.search(r'<title[^>]*>(.*?)</title>', h, re.S)
        title = re.sub(r'\s*\|\s*محامي عقود\s*$', '', t.group(1)).strip() if t else s
        d = re.search(r'name="description" content="([^"]*)"', h)
        bc = re.search(r'"@type"\s*:\s*"BreadcrumbList".*?\]', h, re.S)
        cat = ''
        if bc:
            items = re.findall(r'"name"\s*:\s*"([^"]+)"', bc.group(0))
            if len(items) >= 2:
                cat = items[-1]
        add.append([s, title, cat, 'form' if 'k-form' in h else 'contract',
                    d.group(1).strip() if d else '',
                    hashlib.sha256(open(docx, 'rb').read()).hexdigest()[:8],
                    norm_ar(title), cat, cat])
    if not add:
        print('مفيش حاجة تتضاف — الفهرس كامل')
        return
    out = sorted(idx + add, key=lambda r: r[0])
    open(INDEX, 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, separators=(',', ':')))
    print('اتضاف %d عنصر: %d -> %d' % (len(add), len(idx), len(out)))
    for r in add:
        print('  ' + r[0])


if __name__ == '__main__':
    main()
