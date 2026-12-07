#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بقايا بيع: og:type=product، سطر «لا يُرَد» وسياسة الاسترجاع، ووعد «تصلك الملفات»."""
import os, re, glob

APPROVED = ('social-media-management.html', 'free-work.html', 'full-time.html', 'nda-mutual.html',
            'marketing-services.html', 'residential-lease.html', 'commercial-lease.html')
NEW_SENT = ('النص الكامل لهذا النموذج قيد الإعداد وسيُنشر قريبًا. '
            'لو محتاج صيغة معدّلة الآن، اطلبها عبر واتساب.')
log = []
og = refund = assure = cta = sent = 0

for f in glob.glob('**/*.html', recursive=True):
    p = os.path.join(os.getcwd(), f)
    s = open(p, encoding='utf-8', errors='ignore').read()
    orig = s
    s, k = re.subn(r'<meta property="og:type" content="product"', '<meta property="og:type" content="article"', s)
    og += k
    if os.path.basename(f) not in APPROVED:
        s, k = re.subn(r'\s*<p class="refund-line"[^>]*>.*?</p>', '', s, flags=re.S)
        refund += k
        s, k = re.subn(r'<span class="cta" aria-disabled="true"[^>]*></span>\s*', '', s)
        cta += k
        s, k = re.subn(r'تصلك ملفات Word و PDF من صفحة المنتج، بدون تسجيل حساب\.',
                       'مجانًا وبدون تسجيل حساب.', s)
        k2 = 0
        s, k2 = re.subn(r'تصلك ملفات Word و PDF من صفحة المنتج، والنماذج إرشادية وليست استشارة قانونية\.',
                        'مجانًا وبدون تسجيل حساب. والنماذج إرشادية وليست استشارة قانونية.', s)
        s, k3 = re.subn(r'تصلك ملفات Word و PDF من صفحة المنتج\.', 'مجانًا وبدون تسجيل حساب.', s)
        k += k2 + k3
        assure += k
    if f in ('marketing-contract.html', 'nda.html', 'rent.html', 'accounting-services-contract.html'):
        if 'الملف متاح للتحميل مباشرة بدون تسجيل حساب' in s:
            s = s.replace('الملف متاح للتحميل مباشرة بدون تسجيل حساب', NEW_SENT)
            sent += 1
    if s != orig:
        open(p, 'w', encoding='utf-8').write(s)

log.append('og:type fixed=%d' % og)
log.append('refund-line removed=%d' % refund)
log.append('empty cta removed=%d' % cta)
log.append('assure rewritten=%d' % assure)
log.append('promise replaced=%d' % sent)
print('\n'.join(log))
print('SALE FIX OK')
