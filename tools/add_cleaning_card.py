#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""كارت عقد خدمات نظافة + إعادة بناء index.html من الكتالوج."""
import os, re
C='<article class="card" data-i="cleaning-services-contract" data-k="brief" data-cat="خدمات" data-syn="عقد خدمات نظافة" data-s="عقد خدمات نظافة — قابل للتعديل، ومتاح بصيغة Word، للاسترشاد وليس استشارة قانونية." data-added="2026-12-07"><a class="thumb" href="cleaning-services-contract.html"><img src="assets/preview/cleaning-services-contract-cover-v2.webp?v=2" alt="غلاف عقد خدمات نظافة" width="620" height="877" loading="lazy"></a><span class="tag">متاح الآن</span><h3>عقد خدمات نظافة</h3><p class="cd"><span>نطاق الخدمات والموقع، الأجر والدفع، الجدول والتنفيذ، العمالة والمواد والمعدات، الجودة والمعالجة، الأضرار والممتلكات، ومدة العقد والإنهاء — Word.</span></p><div class="row"><a class="cta" href="/files/cleaning-services-contract-v2.docx" download="عقد خدمات نظافة.docx">تحميل Word</a><a class="dlink" href="cleaning-services-contract.html">استكشف التفاصيل</a></div></article>'
p='catalog.html'
if os.path.exists(p):
    s=open(p,encoding='utf-8').read()
    if 'data-i="cleaning-services-contract"' not in s:
        m=re.search(r'<article class="card"[^>]*data-i="marketing-services".*?</article>',s,re.S)
        s=s[:m.end()]+C+s[m.end():] if m else s.replace('<div class="grid" id="grid">','<div class="grid" id="grid">'+C,1)
        open(p,'w',encoding='utf-8').write(s)
    s=open(p,encoding='utf-8').read()
    open('index.html','w',encoding='utf-8').write(re.sub(r'<link rel="canonical" href="[^"]*">','<link rel="canonical" href="https://arabiccontracts.com/">',s,count=1))
    print('cards',s.count('data-i="'))
