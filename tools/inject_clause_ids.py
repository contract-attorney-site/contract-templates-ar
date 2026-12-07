#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""id="clause-N" لعناوين h3 جوّه نص العقد + فهرس «أقسام النموذج» من نفس العناوين.
مش بيغيّر أي كلمة في نص العقد — بس بيضيف ids ويبني الفهرس من النص الحالي."""
import glob, re, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def div_span(s):
    m = re.search(r'<div[^>]*id="contract-fulltext"[^>]*>', s)
    if not m:
        return None
    i = m.end(); d = 1
    for t in re.finditer(r'<div\b|</div>', s[i:]):
        d += 1 if t.group(0) != '</div>' else -1
        if d == 0:
            return (m.start(), i + t.end())
    return None


def text(s):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s)).strip()


def main():
    n = 0
    for p in sorted(glob.glob(os.path.join(ROOT, '*.html'))):
        s = open(p, encoding='utf-8').read()
        sp = div_span(s)
        if not sp:
            continue
        chunk = s[sp[0]:sp[1]]
        before = text(chunk)
        heads = list(re.finditer(r'<h3([^>]*)>(.*?)</h3>', chunk, re.S))
        if not heads:
            continue
        new_chunk = chunk
        titles = []
        for k, m in enumerate(heads, 1):
            attr, inner = m.group(1), m.group(2)
            t = text(inner)
            titles.append(t)
            attr2 = re.sub(r'\sid="[^"]*"', '', attr)
            new_chunk = new_chunk.replace(m.group(0), '<h3%s id="clause-%d">%s</h3>' % (attr2, k, inner), 1)
        # الفهرس
        ul = re.search(r'(<ul class="clauses">)(.*?)(</ul>)', s, re.S)
        if ul:
            items = ''.join('<li><a href="#clause-%d">%s</a></li>' % (k, t) for k, t in enumerate(titles, 1))
            s = s[:ul.start()] + ul.group(1) + items + ul.group(3) + s[ul.end():]
            sp = div_span(s)
        s = s[:sp[0]] + new_chunk + s[sp[1]:]
        after = text(new_chunk)
        if before != after:
            print('TEXT CHANGED, skipped:', os.path.basename(p))
            continue
        open(p, 'w', encoding='utf-8').write(s)
        n += 1
    print('pages with clause ids:', n)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
