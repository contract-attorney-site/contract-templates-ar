#!/usr/bin/env python3
"""مولّد قسم البنود (v2): بيستبدل نص كل بند في الصفحة بنص الوورد حرفيًا،
من غير ما يلمس أي غلاف أو بنية حوالين البنود.

الاستخدام: python3 tools/gen-clauses.py <page.html> [--write]
"""
import re, sys, os, docx

STOP = ('تحريراً', 'التوقيعات', 'التوقيع', 'توقيع الطرف')
WORD_HEAD = re.compile(r'^(?:البند\s+[^\n]{2,80}|[\u0660-\u0669]+\.\s+[^\n]{2,80})$')


def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def norm(t):
    t = re.sub(r'<[^>]+>', ' ', t)
    t = t.replace('&nbsp;', ' ').replace('&amp;', '&').replace('&quot;', '"').replace('&#39;', "'")
    t = t.replace('&lt;', '<').replace('&gt;', '>')
    return re.sub(r'\s+', ' ', t).strip()


def key(t):
    t = norm(t)
    t = re.sub(r'[\u064B-\u0652]', '', t)
    t = re.sub(r'[:：◆\-\u2013\u2014]', ' ', t)
    return re.sub(r'\s+', ' ', t).strip()


def ordkey(t):
    t = key(t)
    m = re.match(r'^(?:البند\s+)?(\S+(?:\s\S+)?)', t)
    return m.group(1) if m else t


def word_clauses(docx_path):
    ps = [re.sub(r'\s+', ' ', q.text).strip() for q in docx.Document(docx_path).paragraphs if q.text.strip()]
    out = []
    cur = None
    started = False
    for t in ps:
        if t.startswith(STOP):
            break
        if WORD_HEAD.match(t) and len(t) < 120:
            started = True
            cur = {'head': t, 'paras': []}
            out.append(cur)
            continue
        if not started:
            continue
        if cur is not None:
            cur['paras'].append(t)
    return out


def page_heads(html):
    return [(m.start(), m.end(), m.group(1)) for m in re.finditer(r'<h3[^>]*>(.*?)</h3>', html, re.S)]


import re

def drop_extra(html, word_keys):
    """يحذف كل بند في الصفحة مالوش مقابل في ملف الوورد (عنوان + فقراته + سطره في الفهرس)."""
    removed = []
    while True:
        heads = [(m.start(), m.end(), m.group(0), m.group(2), m.group(1)) for m in
                 re.finditer(r'<h3([^>]*)>(.*?)</h3>', html, re.S)]
        target = None
        for s, e, whole, inner, attrs in heads:
            inner = re.sub(r'<[^>]+>', '', inner)
            k = key(inner)
            if not re.search(r'القانون|تسوية المنازعات|الاختصاص', k):
                continue
            if k in word_keys:
                continue
            target = (s, e, whole, inner, attrs)
            break
        if target is None:
            break
        s, e, whole, inner, attrs = target
        nxt = len(html)
        for pat in ('<h3', '<section', '<footer', '</main', '<div class="relmodels'):
            j = html.find(pat, e)
            if 0 < j < nxt:
                nxt = j
        last = html.rfind('</p>', e, nxt)
        end = last + 4 if last > 0 else nxt
        html = html[:s] + html[end:]
        mid = re.search(r'id="([^"]+)"', attrs)
        if mid:
            html = re.sub(r'<li>\s*<a href="#%s">.*?</a>\s*</li>\s*' % re.escape(mid.group(1)), '', html, flags=re.S)
        removed.append(inner.strip()[:60])
    return html, removed


import re

ORD = ['الأول', 'الثاني', 'الثالث', 'الرابع', 'الخامس', 'السادس', 'السابع', 'الثامن', 'التاسع', 'العاشر',
       'الحادي عشر', 'الثاني عشر', 'الثالث عشر', 'الرابع عشر', 'الخامس عشر', 'السادس عشر', 'السابع عشر',
       'الثامن عشر', 'التاسع عشر', 'العشرون', 'الحادي والعشرون', 'الثاني والعشرون', 'الثالث والعشرون',
       'الرابع والعشرون', 'الخامس والعشرون', 'السادس والعشرون', 'السابع والعشرون', 'الثامن والعشرون',
       'التاسع والعشرون', 'الثلاثون']
DIG = '٠١٢٣٤٥٦٧٨٩'


def to_dig(n):
    return ''.join(DIG[int(d)] for d in str(n))


def renumber(html):
    """يرقّم عناوين البنود تسلسليًا من ١، ويحدّث سطور الفهرس بنفس الأرقام."""
    out = html
    # numeric style: "<h3 id="sec-N">١. العنوان</h3>"
    n = [0]

    def fix_num(m):
        n[0] += 1
        head, title = m.group(1), m.group(2)
        new = re.sub(r'^[٠-٩]+\.\s*', to_dig(n[0]) + '. ', title, count=1)
        return '<h3%s>%s</h3>' % (head, new)

    out = re.sub(r'<h3([^>]*)>\s*([٠-٩]+\.\s*[^<]+)</h3>', fix_num, out)
    if n[0]:
        # TOC: keep in the same order as the h3s, renumber the visible text
        k = [0]

        def fix_li(m):
            k[0] += 1
            return '<a href="%s">%s</a>' % (m.group(1), re.sub(r'^[٠-٩]+\.\s*', to_dig(k[0]) + '. ', m.group(2), count=1))
        out = re.sub(r'<a href="(#[^"]+)">([٠-٩]+\.\s*[^<]+)</a>', fix_li, out)
        return out
    # ordinal style: "البند الأول: العنوان"
    n2 = [0]

    def fix_ord(m):
        n2[0] += 1
        head, title = m.group(1), m.group(2)
        new = re.sub(r'^البند\s+[^:：◆]+', 'البند ' + ORD[min(n2[0], 30) - 1], title, count=1)
        return '<h3%s>%s</h3>' % (head, new)

    out = re.sub(r'<h3([^>]*)>\s*(البند\s+[^:：◆]+[:：◆][^<]+)</h3>', fix_ord, out)
    return out


def rewrite(html, docx_path):
    wc = word_clauses(docx_path)
    if not wc:
        return None, 'no word clauses'
    heads = page_heads(html)
    if not heads:
        return None, 'no page h3'
    # index page heads by key
    idx = {}
    oidx = {}
    for i, (s, e, t) in enumerate(heads):
        idx.setdefault(key(t), i)
        oidx.setdefault(ordkey(t), i)
    pairs = []
    used = set()
    for c in wc:
        i = idx.get(key(c['head']))
        if i is None or i in used:
            cand = oidx.get(ordkey(c['head']))
            if cand is not None:
                ph = heads[cand][2]
                laww = bool(re.search(r'القانون|تسوية المنازعات|الاختصاص', key(c['head'])))
                lawp = bool(re.search(r'القانون|تسوية المنازعات|الاختصاص', key(ph)))
                if laww != lawp:
                    cand = None
            i = cand if cand is not None and cand not in used else None
        if i is not None and i not in used:
            used.add(i)
            pairs.append((i, c))
    if len(pairs) < max(1, len(wc) - 1):
        return None, 'headings unmatched %d/%d' % (len(pairs), len(wc))
    changed = 0
    # apply from the end so offsets stay valid
    for i, c in reversed(pairs):
        s, e, t = heads[i]
        region_end = heads[i + 1][0] if i + 1 < len(heads) else len(html)
        for pat in ('<footer', '<section', '</main', '<div class="relmodels', '<nav'):
            j = html.find(pat, e)
            if 0 < j < region_end:
                region_end = j
        region = html[e:region_end]
        new = '\n'.join('<p>%s</p>' % esc(p) for p in c['paras'])
        ps = re.search(r'<p[ >]', region)
        if ps:
            last = region.rfind('</p>')
            if last < 0:
                continue
            region_new = region[:ps.start()] + new + region[last + 4:]
        else:
            region_new = '\n' + new + region
        region_new = region_new.replace('<!-- unified:dispute:v1 -->', '').replace('<!-- unified:definitions:v1 -->', '')
        if region_new != region:
            changed += 1
        html = html[:e] + region_new + html[region_end:]
    wkeys = {key(c['head']) for c in wc}
    html, dropped = drop_extra(html, wkeys)
    if dropped:
        html = renumber(html)
    return html, 'clauses %d/%d changed %d dropped %d %s' % (len(pairs), len(wc), changed, len(dropped), dropped[:2])


if __name__ == '__main__':
    page = sys.argv[1]
    write = '--write' in sys.argv
    d = 'files/%s.docx' % page[:-5]
    if not os.path.exists(d):
        print('NO DOCX', page); raise SystemExit(2)
    html = open(page, encoding='utf-8').read()
    out, note = rewrite(html, d)
    if out is None:
        print('SKIP', page, note); raise SystemExit(3)
    print(page, note, '| bytes', len(html), '->', len(out))
    if write:
        open(page, 'w', encoding='utf-8').write(out)
