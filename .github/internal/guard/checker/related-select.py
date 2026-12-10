#!/usr/bin/env python3
"""اختيار ٣ عقود ذات صلة من catalog-index.json.
الحقول: 0=slug · 1=العنوان · 2=نوع · 3=kind · 4=وصف · 5=hash · 6=عنوان مُطبَّع · 7=تصنيف(١٥) · 8=تصنيف فرعى(٣٦)
الترتيب: نفس التصنيف الفرعى (٨) وبعدها التصنيف (٧) وبعدها النوع (٢)،
وفى كل مستوى: الأقرب بعدد الكلمات المشتركة فى العنوان، بعدين ترتيب الفهرس.
مستبعد: الصفحة نفسها، والتكرار.
"""
import json, re
STOP = {'عقد','نموذج','إقرار','كشف','طلب','خطاب','اتفاقية','اتفاق','صيغة','مذكرة','محضر'}

def toks(t):
    return {w for w in re.findall(r'[\u0600-\u06FF]{3,}', t) if w not in STOP}

def pick3(slug, idx):
    by = {i[0]: i for i in idx}
    if slug not in by:
        return []
    me = by[slug]; mt = toks(me[1]); out = []; seen = {slug}
    for field in (8, 7, 2):
        cands = [i for i in idx if i[0] not in seen and i[field] == me[field]]
        cands.sort(key=lambda i: (-len(mt & toks(i[1])), idx.index(i)))
        for i in cands:
            out.append(i); seen.add(i[0])
            if len(out) == 3:
                return out
    return out

SEC = ('margin:26px 0 8px;padding:12px 16px;border:1px solid #DEDAD0!important;'
       'border-radius:12px!important;background:#fff!important;color:#0f1c33!important')
H2 = ('font-size:15px!important;line-height:1.5!important;margin:0 0 8px!important;'
      'color:#0f1c33!important;font-weight:700!important')
UL = ('display:flex!important;flex-wrap:wrap!important;gap:8px 18px!important;'
      'list-style:none!important;margin:0!important;padding:0!important')
A = 'color:#826536!important;font-weight:600;text-decoration:none!important;background:transparent!important'


def block_html(slug, idx, prefix='', heading='عقود ذات صلة'):
    """The block must be fully inline: the page sits on a dark hero, and any
    inherited colour makes it unreadable. No inherit, no var()."""
    picks = pick3(slug, idx)
    lis = ''.join(
        '<li><a href="%s%s.html" style="%s">%s</a></li>' % (prefix, i[0], A, i[1])
        for i in picks)
    return ('<!--related-contracts:start--><section id="related-contracts" aria-labelledby="related-h" '
            'style="%s"><h2 id="related-h" style="%s">%s</h2><ul style="%s">%s</ul></section>'
            '<!--related-contracts:end-->' % (SEC, H2, heading, UL, lis))

if __name__ == '__main__':
    import sys
    idx = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'catalog-index.json', encoding='utf-8'))
    for s in sys.argv[2:]:
        print(s, '->', [(i[0], i[1]) for i in pick3(s, idx)])
