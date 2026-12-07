#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تنضيف تاني للصفحات القانونية العربية: النقل خارج البلد، FormSubmit، مشتريات، فراغات مكسورة."""
import re

def text(h):
    h = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', h, flags=re.S)
    return ' '.join(re.sub(r'<[^>]+>', ' ', h).split())

# ---------------------------------------------------------------- privacy
f = 'privacy/index.html'
h = open(f, encoding='utf-8').read()
h = h.replace('ولا نجمع إلا أقل ما يلزم لتشغيل المتجر وتسليم مشترياتك.',
              'ولا نجمع إلا أقل ما يلزم لتشغيل المتجر والرد على استفساراتك.')
# قسم النقل خارج البلد: نشيل ذكر الدولة والخدمات اللي اتشالت
h = re.sub(r'<h2>النقل خارج[^<]*</h2>.*?</p>',
           '<h2>الخدمات الخارجية</h2><p>يعمل الموقع على استضافة صفحات ثابتة، ويستخدم عدّاد زيارات مجهول لا يعرّف هوية الزائر، وخطوطًا من مزوّد خارجي، ومساحات إعلانية من Google عند تفعيلها. لا يوجد في الموقع فورم يرسل بياناتك إلى خدمة خارجية، ولا تُرسل بياناتك إلى غير هذه الخدمات.</p>',
           h, flags=re.S)
# أي بقايا: استبدال عام
h = h.replace('FormSubmit لاستقبال نموذج العقد المخصص، و', '')
h = re.sub(r'«»', '—', h)
h = re.sub(r'\s+،', '،', h)
open(f, 'w', encoding='utf-8').write(h)
t = text(h)
print(f, '| كلمات:', len(t.split()), '| FormSubmit:', t.count('FormSubmit'), '| مصر:', t.count('مصر'), '| مشترياتك:', t.count('مشترياتك'), '| «»:', t.count('«»'))

# ---------------------------------------------------------------- refund / disclaimer
for f in ('refund/index.html', 'disclaimer/index.html', 'terms/index.html', 'cookies/index.html'):
    h = open(f, encoding='utf-8').read()
    h2 = re.sub(r'\s+،', '،', h)
    if h2 != h:
        open(f, 'w', encoding='utf-8').write(h2)
    t = text(h2)
    print(f, '| كلمات:', len(t.split()), '| فراغ مكسور:', t.count(' ،'), '| مصر:', t.count('مصر'), '| الدفع:', t.count('الدفع'))
