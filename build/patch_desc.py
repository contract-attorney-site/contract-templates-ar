# -*- coding: utf-8 -*-
import re
ADD = {
 "thank-you-letter-supplier":" ويُحفظ في ملف المورد.",
 "thank-you-letter-partner":" ويوثق ما أُنجز بينكما بالتاريخ.",
 "thank-you-letter-after-interview":" ويترك انطباعًا مهنيًا بعد المقابلة.",
 "thank-you-letter-external-body":" ويحفظ العلاقة مع الجهة في المراجعات القادمة.",
 "thank-you-letter-team":" ويوزع التقدير على أدوار الفريق كله.",
 "thank-you-letter-employee-departure":" ويوثق سنوات العمل في الملف.",
 "congratulations-letter-new-business":" ويبارك الخطوة ويؤكد استعدادك للتعاون.",
 "congratulations-letter-wedding":" وتصلح للإرسال أو للطباعة في المناسبة.",
 "congratulations-letter-newborn":" ويصلح للإرسال أو للطباعة في المناسبة.",
 "congratulations-letter-eid-al-fitr":" وتصلح للإرسال الجماعي أو الطباعة.",
 "congratulations-letter-eid-al-adha":" وتصلح للإرسال الجماعي أو الطباعة.",
 "congratulations-letter-national-day":" وتصلح للإرسال إلى الجهات والشركاء.",
 "congratulations-letter-ramadan":" وتصلح للإرسال الجماعي إلى العملاء.",
 "congratulations-letter-success":" ويصلح للنجاح الدراسي أو نتيجة عمل.",
 "congratulations-letter-new-partnership":" ويثبت استعدادك للتعاون بعد التوقيع.",
 "congratulations-letter-new-position":" وتصلح للإرسال إلى الجهة أو الزميل.",
 "congratulations-letter-company-anniversary":" وتصلح للإرسال إلى إدارة الجهة.",
}
for fn in ('data_thanks.py','data_occasions.py'):
    p='/tmp/site/build/'+fn
    s=open(p,encoding='utf-8').read()
    for slug,add in ADD.items():
        # find the dict block for slug and append to meta_desc line
        m=re.search(r'(slug="%s".*?meta_desc=")([^"]*)(")'%re.escape(slug), s, re.S)
        if not m: continue
        s=s[:m.start(2)]+m.group(2)+add+s[m.end(2):]
    s=s.replace('"thank-you-letter-referral"','"thank-you-letter-external-body"')
    open(p,'w',encoding='utf-8').write(s)
print('patched')
