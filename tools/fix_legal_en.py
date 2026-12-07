#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""English legal pages: no country mention, no email as text (WhatsApp button only), no payment claims."""
import re

WA = '<a href="https://wa.me/201094475294">message us on WhatsApp</a>'
pages = ['en/terms/index.html', 'en/privacy/index.html', 'en/refund/index.html',
         'en/cookies/index.html', 'en/disclaimer/index.html']

for f in pages:
    h = open(f, encoding='utf-8').read()
    before = h

    # 1) الدولة
    h = h.replace('The store is operated by a lawyer admitted to the Egyptian Bar Association.',
                  'The store is operated by a practising lawyer.')
    # 2) البريد كنص → واتساب
    h = re.sub(r'write to <a href="mailto:contractstore2027@outlook\.com">contractstore2027@outlook\.com</a>', 'contact us on WhatsApp', h)
    h = re.sub(r'<a href="mailto:contractstore2027@outlook\.com">contractstore2027@outlook\.com</a>', WA, h)
    h = h.replace('write to contractstore2027@outlook.com', 'message us on WhatsApp')
    h = h.replace('Write to contractstore2027@outlook.com', 'Message us on WhatsApp')
    h = h.replace('Questions: contractstore2027@outlook.com', 'Questions: ' + WA)
    h = h.replace('For support: contractstore2027@outlook.com', 'For support: ' + WA)
    h = h.replace('write to contractstore2027@outlook.com', 'message us on WhatsApp')
    # 3) استرداد مقابل مبلغ غير موجود
    h = h.replace('and we will look into it and refund anything taken in error in full.',
                  'and we will look into it and send you a correct copy.')
    if h != before:
        open(f, 'w', encoding='utf-8').write(h)
    t = ' '.join(re.sub(r'<[^>]+>', ' ', re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', h, flags=re.S)).split())
    print(f, '| words:', len(t.split()),
          '| Egypt:', t.count('Egypt'), '| email:', t.count('contractstore2027'),
          '| refund-claim:', t.count('refund anything'))
