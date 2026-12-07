#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""الدفعة ٤: caption مخفي لكل جدول + thead للجداول اللي أول صف فيها رؤوس.
    python3 tools/fix_tables_a11y.py [--dry]
"""
import re, os, sys, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRY = '--dry' in sys.argv


def clean(s):
    s = re.sub(r'<[^>]+>', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s[:90]


def process(html):
    i = html.find('id="contract-fulltext"')
    if i < 0:
        return html, 0, 0
    start = html.rfind('<', 0, i)
    end = html.find('</div>', i)
    # آخر نقطة إغلاق للبلوك: نستخدم نهاية الملف لو مش لاقي
    region = html[start:]
    caps = theads = 0
    out = []
    pos = 0
    for m in re.finditer(r'<table\b[^>]*>', region):
        tag = m.group(0)
        out.append(region[pos:m.end()])
        pos = m.end()
        # العنوان السابق
        head = ''
        for hm in re.finditer(r'<h[23]\b[^>]*>(.*?)</h[23]>', region[:m.start()], re.S):
            head = clean(hm.group(1))
        # أول صف
        row_m = re.match(r'\s*(<tr\b.*?</tr>)', region[pos:], re.S)
        row = row_m.group(1) if row_m else ''
        if '<caption' not in region[pos:pos + 400]:
            cap = head or 'جدول بيانات'
            out.append('<caption class="sr-only">%s</caption>' % cap)
            caps += 1
        if row and '<th' in row and not re.match(r'\s*<thead', region[pos:]):
            out.append('<thead>')
            out.append(row)
            out.append('</thead>')
            pos += row_m.end()
            theads += 1
    out.append(region[pos:])
    return html[:start] + ''.join(out), caps, theads


def main():
    tc = tt = 0
    changed = 0
    for f in sorted(glob.glob(os.path.join(ROOT, '*.html'))):
        html = open(f, encoding='utf-8').read()
        if 'id="contract-fulltext"' not in html:
            continue
        new, c, t = process(html)
        if c or t:
            changed += 1
            tc += c; tt += t
            if not DRY:
                open(f, 'w', encoding='utf-8').write(new)
    print('caption اتضاف: %d | thead اتضاف: %d | صفحات اتعدلت: %d%s' %
          (tc, tt, changed, ' (تجربة بدون كتابة)' if DRY else ''))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
