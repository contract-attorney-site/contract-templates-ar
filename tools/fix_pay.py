#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تنظيف ادعاءات الدفع من الموقع: الموقع مجاني بالكامل.

يشيل: بلوكات JSON-LD التي تحمل رابط متجر دفع، وسوم product:*، وبلوكات class="price"
و class="paym"، وخطوة الدفع في «طريقك إلى عقدك»، وأي ذكر لباي بال أو البطاقة.
يترك روابط الصفحات القانونية في الفوتر كما هي.
"""
import os, re, glob

ROOT = os.getcwd()
UNAVAIL = 'غير متاح مؤقتًا'
APPROVED = ('social-media-management.html', 'free-work.html', 'full-time.html', 'nda-mutual.html',
            'marketing-services.html', 'residential-lease.html', 'commercial-lease.html')
SENT_NEW = 'الملف متاح للتحميل مباشرة بدون تسجيل حساب.'
OLD_SENTS = [
    'تُسلَّم ملفات Word و PDF بعد استلام العقد، و.',
    'تُسلَّم ملفات Word و PDF عند إتاحة النموذج على صفحته.',
]
log = []


def strip_blocks(s, cls):
    n = 0
    pat = re.compile(r'<div class="%s"[^>]*>.*?</div>\s*' % cls, re.S)
    while True:
        s2, k = pat.subn('', s)
        if not k:
            return s, n
        s, n = s2, n + k


def clean(s):
    counts = {}
    # 1) JSON-LD يحمل رابط دفع
    def ld(m):
        blk = m.group(0)
        if re.search(r'payhip|"offers"|priceCurrency', blk, re.I):
            counts['ld'] = counts.get('ld', 0) + 1
            return ''
        return blk
    s = re.sub(r'<script type="application/ld\+json">.*?</script>\s*', ld, s, flags=re.S)
    # 2) وسوم المنتج والسعر
    s, k = re.subn(r'<meta property="product:[^"]*"[^>]*>\s*', '', s)
    if k:
        counts['meta'] = k
    # 3) بلوكات السعر والدفع
    s, k1 = strip_blocks(s, 'price')
    s, k2 = strip_blocks(s, 'paym')
    if k1:
        counts['price'] = k1
    if k2:
        counts['paym'] = k2
    # 4) خطوة الدفع في «طريقك إلى عقدك»
    for old in ('<li><em>2</em><b></b><span>بالبطاقة أو PayPal</span></li>',
                '<li><em>2</em><b></b><span>بالبطاقة أو باي بال</span></li>'):
        if old in s:
            s = s.replace(old, '<li><em>2</em><b>افتح صفحة النموذج</b><span>النص كامل على صفحته</span></li>')
            counts['step'] = counts.get('step', 0) + 1
    # 5) ألفاظ الدفع
    for pat in ['بالبطاقة أو PayPal', 'بالبطاقة أو باي بال', 'بالكارد أو باي بال', 'باي بال',
                'PayPal', 'Paypal', 'paypal', 'payhip', 'Payhip']:
        if pat in s:
            counts['word'] = counts.get('word', 0) + s.count(pat)
            s = s.replace(pat, '')
    # 6) الجملة المقطوعة ← النص المعتمد
    for old in OLD_SENTS:
        if old in s:
            counts['sent'] = counts.get('sent', 0) + s.count(old)
            s = s.replace(old, SENT_NEW)
    s = re.sub(r'تُسلَّم ملفات Word و PDF بعد استلام العقد، و\.', SENT_NEW, s)
    # 7) قسم «السعر والدفع» في صفحات الخدمة المخصّصة
    s, k = re.subn(r'\s*<section class="sec2">\s*<h2>السعر والدفع</h2>.*?</section>', '', s, flags=re.S)
    if k:
        counts['pricing_section'] = counts.get('pricing_section', 0) + k
    # 8) «التحميل: متوقف مؤقتًا»
    s, k = re.subn(r'<div class="paym"[^>]*>.*?</div>', '', s, flags=re.S)
    s, k2 = re.subn(r'<span>\s*متوقف مؤقتًا\s*</span>', '<span>يُحمَّل من صفحة النموذج</span>', s)
    if k2:
        counts['paused'] = counts.get('paused', 0) + k2

    # 9) section.buyhow «تعليمات الشراء»
    s, k = re.subn(r'<section class="buyhow"[^>]*>\s*<h2>\s*تعليمات الشراء\s*</h2>.*?</section>\s*', '', s, flags=re.S)
    if k:
        counts['buyhow'] = counts.get('buyhow', 0) + k
    # 10) خطوة الدفع من قائمة «طريقك إلى عقدك» + إعادة الترقيم
    s, k = re.subn(r'<li><em>\d+</em><b>\s*(?:افتح صفحة النموذج)?\s*</b><span>[^<]*(?:بالبطاقة|PayPal|النموذج كامل على صفحته|النص كامل على صفحته)[^<]*</span></li>', '', s)
    if k:
        counts['path_step'] = counts.get('path_step', 0) + k
    def renum(m):
        body = m.group(0)
        n = [0]
        def one(mm):
            n[0] += 1
            return '<em>%d</em>' % n[0]
        return re.sub(r'<em>\d+</em>', one, body)
    s = re.sub(r'<div class="path">.*?</div>', renum, s, flags=re.S)
    # 11) سطر «، بدون تسجيل حساب»
    s, k = re.subn(r'<p class="paynote"([^>]*)>\s*،\s*بدون تسجيل حساب\s*</p>',
                   r'<p class="paynote"\1>بدون تسجيل حساب</p>', s)
    if k:
        counts['paynote'] = counts.get('paynote', 0) + k
    # 12) روابط مطلقة
    s, k = re.subn(r'href="(files/[^"]+)"', r'href="/\1"', s)
    if k:
        counts['abs_files'] = counts.get('abs_files', 0) + k
    s, k = re.subn(r'href="(assets/[^"]+)"', r'href="/\1"', s)
    # 13) سكربت payhip
    s, k = re.subn(r'<script[^>]*payhip[^>]*></script>\s*', '', s)
    if k:
        counts['payhip_js'] = counts.get('payhip_js', 0) + k
    return s, counts


def clean_unavailable(s):
    """صفحة «غير متاح مؤقتًا»: لا وعد بتحميل ولا معاينة ولا خطوة تحميل."""
    if UNAVAIL not in s:
        return s, 0
    n = 0
    NEW = ('النص الكامل لهذا النموذج قيد الإعداد وسيُنشر قريبًا. '
           'لو محتاج صيغة معدّلة الآن، اطلبها عبر واتساب.')
    OLD = 'الملف متاح للتحميل مباشرة بدون تسجيل حساب'
    if OLD in s:
        n += s.count(OLD)
        s = s.replace(OLD, NEW)
    s, k = re.subn(r'<h2>\s*معاينة النموذج\s*</h2>\s*<p>[^<]*النص الكامل بعد التحميل[^<]*</p>\s*', '', s)
    n += k
    s, k = re.subn(r'<li><em>\d+</em><b>\s*حمّل الملفات\s*</b><span>[^<]*</span></li>', '', s)
    n += k
    s = re.sub(r'href="(files/[^"]+)"', r'href="/\1"', s)
    s = re.sub(r'href="(assets/[^"]+)"', r'href="/\1"', s)
    def renum(m):
        body = m.group(0); c = [0]
        def one(mm):
            c[0] += 1; return '<em>%d</em>' % c[0]
        return re.sub(r'<em>\d+</em>', one, body)
    s = re.sub(r'<div class="path">.*?</div>', renum, s, flags=re.S)
    return s, n


def main():
    total = {}
    changed = 0
    for f in glob.glob('**/*.html', recursive=True):
        if os.path.basename(f) in APPROVED:
            continue
        p = os.path.join(ROOT, f)
        s = open(p, encoding='utf-8', errors='ignore').read()
        s2, c = clean(s)
        s2, ku = clean_unavailable(s2)
        if ku:
            c['unavailable_promise'] = c.get('unavailable_promise', 0) + ku
        if s2 != s:
            open(p, 'w', encoding='utf-8').write(s2)
            changed += 1
            for k, v in c.items():
                total[k] = total.get(k, 0) + v
    log.append('files changed=%d' % changed)
    for k in sorted(total):
        log.append('%s=%d' % (k, total[k]))
    print('\n'.join(log))
    print('PAY FIX OK')


if __name__ == '__main__':
    main()
