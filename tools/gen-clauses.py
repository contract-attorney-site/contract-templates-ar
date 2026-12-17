#!/usr/bin/env python3
"""مولّد v3: يهد قسم البنود كله ويبنيه من ملف الوورد حرفيًا (العنوان + كل بند + كل فقرة).

الاستخدام: python3 tools/gen-clauses.py <page.html> [--write]
"""
import re, sys, os, docx

STOP = ('تحريراً', 'التوقيعات', 'التوقيع', 'توقيع الطرف')
HEADW = re.compile(r'^(?:البند\s+[^\n]{2,80}|[\u0660-\u0669]+\.\s+[^\n]{2,80})$')
BOUND = ('<section', '<footer', '</main', '<div class="relmodels', '<nav', '<aside')


def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def norm(t):
    t = re.sub(r'<[^>]+>', ' ', t)
    for a, b in (('&nbsp;', ' '), ('&amp;', '&'), ('&quot;', '"'), ('&#39;', "'"), ('&lt;', '<'), ('&gt;', '>')):
        t = t.replace(a, b)
    t = re.sub(r'\s+', ' ', t)
    t = re.sub(r'[\u25c6:\uff1a]', '-', t)
    t = re.sub(r'\s*-\s*', '-', t)
    return t.strip()


def word_blocks(docx_path):
    ps = [re.sub(r'\s+', ' ', q.text).strip() for q in docx.Document(docx_path).paragraphs if q.text.strip()]
    if not ps:
        return None
    title = ps[0]
    pre, clauses, cur = [], [], None
    for t in ps[1:]:
        if t.startswith(STOP):
            break
        if HEADW.match(t) and len(t) < 120:
            cur = {'head': t, 'paras': []}
            clauses.append(cur)
        elif cur is None:
            pre.append(t)
        else:
            cur['paras'].append(t)
    if not clauses:
        return None
    return title, pre, clauses


def find_region(html, word_title, first_clause):
    start = None
    for pat in (r'<h2[^>]*id="sec-1"[^>]*>', r'<h3[^>]*id="sec-1"[^>]*>'):
        m = re.search(pat, html)
        if m:
            start = m.start()
            break
    if start is None:
        # أول عنوان بند في الصفحة يطابق أول بند في الملف
        k = norm(first_clause).rstrip(':')
        for m in re.finditer(r'<h[23][^>]*>(.*?)</h[23]>', html, re.S):
            if norm(m.group(1)).rstrip(':') == k:
                start = m.start()
                break
    if start is None:
        return None
    nxt = len(html)
    for b in BOUND:
        j = html.find(b, start)
        if 0 < j < nxt:
            nxt = j
    # ارجع لآخر فقرة/عنوان قبل الحد
    last_p = html.rfind('</p>', start, nxt)
    last_h = html.rfind('</h3>', start, nxt)
    end = max(last_p + 4 if last_p > 0 else 0, last_h + 5 if last_h > 0 else 0)
    if end <= start:
        end = nxt
    return start, end


def build(word):
    title, pre, clauses = word
    out = ['<h2 id="sec-1">%s</h2>' % esc(title)]
    toc = ['<li><a href="#sec-1">%s</a></li>' % esc(title)]
    for p in pre:
        out.append('<p>%s</p>' % esc(p))
    for i, c in enumerate(clauses, start=2):
        out.append('<h3 id="sec-%d">%s</h3>' % (i, esc(c['head'])))
        toc.append('<li><a href="#sec-%d">%s</a></li>' % (i, esc(c['head'].rstrip(':'))))
        for p in c['paras']:
            out.append('<p>%s</p>' % esc(p))
    return '\n'.join(out), '\n'.join(toc)


def rewrite(html, docx_path):
    word = word_blocks(docx_path)
    if not word:
        return None, 'no word clauses'
    reg = find_region(html, word[0], word[2][0]['head'])
    if not reg:
        return None, 'no clause anchor'
    s, e = reg
    body_html, toc_html = build(word)
    new = body_html + '\n '
    # الفهرس
    ti = html.find('<h2>بنود العقد</h2>')
    if ti >= 0:
        ul_s = html.find('<ul class="clauses">', ti)
        ul_e = html.find('</ul>', ul_s)
        if ul_s >= 0 and ul_e >= 0:
            html = html[:ul_s] + '<ul class="clauses">\n' + toc_html + '\n</ul>' + html[ul_e + 5:]
            # أعد حساب الموضع بعد تعديل الفهرس
            reg2 = find_region(html, word[0], word[2][0]['head'])
            if reg2:
                s, e = reg2
    html = html[:s] + new + html[e:]
    return html, 'clauses %d' % len(word[2])


if __name__ == '__main__':
    page = sys.argv[1]
    write = '--write' in sys.argv
    d = 'files/%s.docx' % page[:-5]
    if not os.path.exists(d):
        print('NO DOCX', page)
        raise SystemExit(2)
    html = open(page, encoding='utf-8').read()
    out, note = rewrite(html, d)
    if out is None:
        print('SKIP', page, note)
        raise SystemExit(3)
    print(page, note, '| bytes', len(html), '->', len(out))
    if write:
        open(page, 'w', encoding='utf-8').write(out)
