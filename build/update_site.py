# -*- coding: utf-8 -*-
import sys, os, re, json, glob
sys.path.insert(0, '/tmp/site/build')
import build_certs as _BC
from common import ROOT, sha8, esc
import data_thanks as T, data_occasions as O, data_certs as C
from build_letters import CAT_SLUG, CAT_NAME
ITEMS = T.THANKS + O.OCCASIONS + C.CERTS
OLD_TOTAL, NEW_TOTAL = '1223', str(1223 + len(ITEMS))

def card_html(l):
    slug = l['slug']
    ph = sha8(os.path.join(ROOT, 'assets/preview', slug + '-page1-v4.webp'))
    dh = sha8(os.path.join(ROOT, 'files', slug + '.docx'))
    w, h = (900, 636) if slug.startswith('certificate-') else (620, 876)
    return ('<article class="card" data-kind="form" data-i="%s" data-k="brief" data-cat="%s" data-fine="%s" '
            'data-syn="نموذج %s" data-s="%s — %s" data-added="2026-12-13">'
            '<a class="thumb" href="%s.html"><img src="assets/preview/%s-page1-v4.webp?v=%s" sizes="(max-width:640px) 45vw, 160px" '
            'alt="معاينة %s" width="%d" height="%d" loading="lazy" decoding="async"></a>'
            '<span class="tag">%s</span><h3>%s</h3><span class="kind k-form">نموذج</span><p class="cd">%s</p>'
            '<div class="row"><button type="button" class="ac-btn ac-btn--sm ac-btn--secondary fav-btn" data-fav="%s" aria-pressed="false">'
            '<span class="fav-ic" aria-hidden="true">♡</span><span class="fav-txt">المفضلة</span></button>'
            '<a class="dlink" href="%s.html">استكشف التفاصيل ←</a>'
            '<a class="ac-btn ac-btn--sm ac-btn--secondary dl-mini" href="/files/%s.docx?v=%s" download>تحميل Word</a></div></article>'
            % (slug, CAT_NAME, l['fine'], l['h1'], l['h1'], l['card_desc'], slug, slug, ph, l['h1'], w, h,
               l['fine'], l['h1'], l['card_desc'], slug, slug, slug, dh))

def main():
    # 1) كروت الكتالوج
    p = os.path.join(ROOT, 'catalog-21.html')
    s = open(p, encoding='utf-8').read()
    last = s.rindex('</article>') + len('</article>')
    add = ''.join(card_html(l) for l in ITEMS if 'data-i="%s"' % l['slug'] not in s)
    s = s[:last] + add + s[last:]
    open(p, 'w', encoding='utf-8').write(s)

    # 2) catalog-index.json
    ip = os.path.join(ROOT, 'catalog-index.json')
    idx = json.load(open(ip, encoding='utf-8'))
    have = {r[0] for r in idx}
    for l in ITEMS:
        if l['slug'] in have:
            continue
        ph0 = sha8(os.path.join(ROOT, 'assets/preview', l['slug'] + '-page1-v4.webp'))
        w0, h0 = (900, 636) if l['slug'].startswith('certificate-') else (620, 876)
        idx.append([l['slug'], l['h1'], l['fine'], 'form', l['card_desc'],
                    sha8(os.path.join(ROOT, 'files', l['slug'] + '.docx')),
                    l['h1'], CAT_NAME, l['fine'], '',
                    ['assets/preview/%s-page1-v4.webp?v=%s' % (l['slug'], ph0),
                     'معاينة ' + l['h1'], w0, h0]])
    idx.sort(key=lambda r: r[0])
    json.dump(idx, open(ip, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('catalog-index rows', len(idx))

    # 3) assets/cards.json
    cp = os.path.join(ROOT, 'assets/cards.json')
    cards = json.load(open(cp, encoding='utf-8'))
    have = {c['s'] for c in cards}
    for l in ITEMS:
        if l['slug'] not in have:
            cards.append({'s': l['slug'], 't': l['h1'], 'd': l['card_desc'], 'c': CAT_NAME, 'k': 'form'})
    json.dump(cards, open(cp, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('cards.json', len(cards))

    # 4) index.html
    hp = os.path.join(ROOT, 'index.html')
    h = open(hp, encoding='utf-8').read()
    chip_new = '<button class="chip" data-c="%s">%s (%d)</button>' % (CAT_NAME, CAT_NAME, len(ITEMS))
    if 'data-c="%s"' % CAT_NAME not in h:
        i = h.rindex('</button>', 0, h.index('class="chips"') + 4000) if False else None
        m = list(re.finditer(r'<button class="chip[^"]*" data-c="[^"]+">[^<]*</button>', h))[-1]
        h = h[:m.end()] + chip_new + h[m.end():]
    h = h.replace('الكل (%s)' % OLD_TOTAL, 'الكل (%s)' % NEW_TOTAL)
    h = h.replace('class="libcount">(%s)' % OLD_TOTAL, 'class="libcount">(%s)' % NEW_TOTAL)
    nav_new = '<a href="/namadhij/%s/"><b>%s</b><span>%d</span></a>' % (CAT_SLUG, CAT_NAME, len(ITEMS))
    if '/namadhij/%s/' % CAT_SLUG not in h:
        anchor = '<a href="/namadhij/wills-estates/">'
        h = h.replace(anchor, nav_new + anchor, 1)
    h = h.replace('كل الـ١٥ تصنيفًا', 'كل الـ١٦ تصنيفًا')
    h = h.replace('<span>١٥ تصنيفًا</span>', '<span>١٦ تصنيفًا</span>')
    open(hp, 'w', encoding='utf-8').write(h)

    # 5) catalog.html chip
    kp = os.path.join(ROOT, 'catalog.html')
    k = open(kp, encoding='utf-8').read()
    if 'data-th="%s"' % CAT_NAME not in k:
        m = list(re.finditer(r'<button class="chip[^"]*" data-th="[^"]+">[^<]*</button>', k))[-1]
        k = k[:m.end()] + '<button class="chip" data-th="%s">%s</button>' % (CAT_NAME, CAT_NAME) + k[m.end():]
        open(kp, 'w', encoding='utf-8').write(k)

    # 6) CAT_MAP فى بوابة الأعداد
    gp = os.path.join(ROOT, 'tools/check-counts.py')
    g = open(gp, encoding='utf-8').read()
    if "'thanks-congrats'" not in g:
        g = g.replace("    'wills-estates': 'وصايا وتركات',",
                      "    'wills-estates': 'وصايا وتركات',\n    'thanks-congrats': 'خطابات الشكر والتهنئة',")
        open(gp, 'w', encoding='utf-8').write(g)

    # 7) الإجمالى فى كل الصفحات
    n = 0
    for f in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True):
        if '/.git' in f:
            continue
        t = open(f, encoding='utf-8', errors='ignore').read()
        if OLD_TOTAL in t or '١٢٢٣' in t:
            t2 = t.replace(OLD_TOTAL, NEW_TOTAL).replace('١٢٢٣', '١٢٥١')
            open(f, 'w', encoding='utf-8').write(t2)
            n += 1
    print('total replaced in', n, 'files ->', NEW_TOTAL)

    # 8) توكن catalog-index.json فى سكربت البحث
    jp = os.path.join(ROOT, 'assets/catalog-search.js')
    j = open(jp, encoding='utf-8').read()
    nh = sha8(ip)
    j = re.sub(r'catalog-index\.json\?v=[0-9a-f]{8}', 'catalog-index.json?v=' + nh, j)
    open(jp, 'w', encoding='utf-8').write(j)
    print('catalog-index token', nh)

if __name__ == '__main__':
    main()
