#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تحويل ٥ صفحات قديمة مطابقة حرفيًا لعنوان المنتج إلى صفحة المنتج نفسها."""
import os, re
M = {
 'c63-c16-partnership-agreement.html': 'partnership-contract.html',
 'c72-w08-cleaning-services.html': 'cleaning-services-contract.html',
 'f72-w32-annual-performance-review.html': 'performance-appraisal.html',
 'f72-w38-maintenance-request.html': 'maintenance-request.html',
 'f72-w48-goods-receipt.html': 'goods-receipt-note.html',
}
TPL = '''<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<title>النموذج ده بقى على صفحة تانية — عقود عربية</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,follow">
<link rel="canonical" href="https://arabiccontracts.com/{t}">
<meta http-equiv="refresh" content="0;url=/{t}">
<style>body{{font-family:system-ui,-apple-system,"Segoe UI",Tahoma,sans-serif;background:#faf8f3;color:#0a234c;margin:0;padding:40px 20px;text-align:center;line-height:1.8}}a{{color:#0a234c}}</style>
</head>
<body>
<p>النموذج ده بقى على صفحة المنتج.</p>
<p><a href="/{t}">{name}</a></p>
</body>
</html>
'''
for a, t in M.items():
    s = open(t, encoding='utf-8').read()
    assert 'http-equiv="refresh"' not in s, t + ' صفحة تحويل!'
    m = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
    name = re.sub(r'<[^>]+>', '', m.group(1)).strip() if m else t
    open(a, 'w', encoding='utf-8').write(TPL.format(t=t, name=name))
    print('%-42s -> %-34s %s' % (a, t, name))
