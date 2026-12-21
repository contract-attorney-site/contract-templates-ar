#!/usr/bin/env python3
"""إزالة بلوك «تعريفات» المحقون بسكربت unified-clauses.py (البلوك غير موجود فى ملف الوورد)."""
import re, sys, glob

MARK = '<!-- unified:definitions:v1 -->'

def div_span(t, i):
    """حدود الـdiv المحيط بالموضع i مع مطابقة العمق."""
    start = t.rfind('<div', 0, i)
    if start < 0: return None
    depth = 0
    for m in re.finditer(r'<div\b|</div>', t[start:]):
        if m.group(0) == '</div>':
            depth -= 1
            if depth == 0: return (start, start + m.end())
        else:
            depth += 1
    return None

def strip_block(t):
    i = t.find(MARK)
    if i < 0: return t, None
    sp = div_span(t, i)
    if sp:
        start, end = sp
        if t.find('<h3', start, i) >= 0:   # الـdiv هو غلاف بلوك التعريفات نفسه
            while end < len(t) and t[end] == '\n': end += 1
            return t[:start] + t[end:], 'div'
    # بلوك بلا غلاف: <h3>تعريفات</h3> + العلامة + الفقرات
    h = t.rfind('<h3', 0, i)
    if h < 0: return t, None
    m = re.search(r'<h3|</section>|<div class="art"|</main>', t[i + len(MARK):])
    end = i + len(MARK) + (m.start() if m else 0)
    return t[:h] + t[end:], 'bare'

if __name__ == '__main__':
    write = '--write' in sys.argv
    n = 0; kinds = {}
    for p in sorted(glob.glob('**/*.html', recursive=True)):
        t = open(p, encoding='utf-8').read()
        if MARK not in t: continue
        new, kind = strip_block(t)
        if kind is None or MARK in new:
            print('SKIP', p); continue
        if write: open(p, 'w', encoding='utf-8').write(new)
        n += 1; kinds[kind] = kinds.get(kind, 0) + 1
    print(('كتب: ' if write else 'معاينة: ') + str(n), kinds)
