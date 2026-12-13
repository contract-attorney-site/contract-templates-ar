#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Close #contract-fulltext after its last clause instead of one clause early.

On six pages the contract body's closing </div> sits before the final clause
(force majeure), so that clause — and the related-contracts box after it — are
outside the contract body. The dispute clause then cannot be placed in the body
in the right order.

The fix moves that one </div> to just before <section id="related-contracts">,
so the body ends after its last clause. Nothing else moves: the page keeps the
same content in the same order.

Usage: --dry (default) | --write
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import glob


def offenders():
    out = []
    for f in sorted(glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True)):
        t = open(f, encoding='utf-8', errors='replace').read()
        ft = t.find('id="contract-fulltext"')
        if ft < 0:
            continue
        close = div_close(t, ft)
        last = None
        for m in re.finditer(r'<(h[2-4]|p)\b[^>]*id="clause-[0-9]+"[^>]*>.*?</\1>', t[ft:], re.S):
            last = ft + m.end()
        if close < 0 or (last and last > close):
            out.append(f)
    return out


def div_close(t, i):
    j = t.rfind('<div', 0, i)
    depth = 0
    for m in re.finditer(r'<div\b|</div>', t[j:]):
        depth += 1 if m.group(0) == '<div' else -1
        if depth == 0:
            return j + m.start()
    return -1


def text_of(t):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', t)).strip()


def fix(t):
    ft = t.find('id="contract-fulltext"')
    close = div_close(t, ft)
    rs = t.find('<section id="related-contracts"')
    if close < 0:
        # المتن مش مقفول خالص: لو الصفحة ناقصة </div> واحدة بس، القفلة مكانها
        # قبل بلوك «عقود ذات صلة» مباشرة — بعد آخر بند.
        bal = t.count('<div') - t.count('</div>')
        relstart = t.find('<!--related-contracts:start-->')
        if bal < 1 or relstart < 0 or rs < 0:
            return None, 'unclosed balance=%s relstart=%s' % (bal, relstart)
        stack = []
        for m in re.finditer(r'<div\b[^>]*>|</div>', t):
            if m.group(0).startswith('</'):
                if stack:
                    stack.pop()
            else:
                stack.append(m.group(0))
        if not stack or 'contract-fulltext' not in stack[-1]:
            return None, 'fulltext-not-innermost-open'
        t3 = t[:relstart] + '</div>\n' + t[relstart:]
        if text_of(t) != text_of(t3):
            return None, 'text-changed'
        if t3.count('<div') - t3.count('</div>') != bal - 1:
            return None, 'balance-not-reduced-by-one'
        c3 = div_close(t3, t3.find('id="contract-fulltext"'))
        if c3 < 0 or c3 > t3.find('<section id="related-contracts"'):
            return None, 'close-after-section'
        return t3, 'inserted-close'
    if close < 0 or rs < 0 or rs < close:
        return None, 'layout-unexpected close=%s rs=%s' % (close, rs)
    if not t.startswith('</div>', close):
        return None, 'no-div-at-close'
    if '<section' in t[close:rs]:
        return None, 'section-between'
    t2 = t[:close] + t[close + len('</div>'):]
    rs2 = t2.find('<section id="related-contracts"')
    t3 = t2[:rs2] + '</div>' + t2[rs2:]
    if text_of(t) != text_of(t3):
        return None, 'text-changed'
    if t.count('<div') != t3.count('<div') or t.count('</div>') != t3.count('</div>'):
        return None, 'div-count-changed'
    if div_close(t3, t3.find('id="contract-fulltext"')) > rs2:
        return None, 'close-after-section'
    return t3, 'moved-close'


def main():
    mode = 'write' if '--write' in sys.argv else 'dry'
    for p in offenders():
        f = os.path.relpath(p, ROOT)
        t = open(p, encoding='utf-8', errors='replace').read()
        new, why = fix(t)
        print('%-34s %s' % (f, why))
        if new and mode == 'write':
            open(p, 'w', encoding='utf-8').write(new)
    return 0


if __name__ == '__main__':
    sys.exit(main())
