#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
p = '/tmp/live4/src/intros/_crawled37_batch2.json'
d = json.load(open(p, encoding='utf-8'))
d['articles/consulting-contract-essentials'].append("ولو الاستشارة بتمس قرارًا ماليًا كبيرًا، اطلب في العقد رأيًا مكتوبًا منفصلًا، لأن الرأي الشفهي مش قابل للرجوع إليه بعد شهور.")
d['articles/custom-contract-drafting-when'].append("واحسب وقت المراجعة ضمن الخطة: الصياغة الخاصة بتحتاج جولة تعليقات على الأقل قبل التوقيع، مش تسليمًا نهائيًا من أول مرة.")
json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for k, v in d.items():
    print('%-55s %3d' % (k, len(' '.join(v).split())))
