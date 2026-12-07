#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import urllib.request, re, time
UA = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121 Safari/537.36'}
time.sleep(60)
for p in ['job-offer-letter.html', 'articles/franchise-contract-essentials.html', 'annual-leave-request.html']:
    try:
        b = urllib.request.urlopen(urllib.request.Request('https://arabiccontracts.com/%s?cb=601' % p, headers=UA), timeout=25).read().decode('utf-8', 'ignore')
        print(p, '| ft-scroll-fix', ('ft-scroll-fix' in b), '| قابلتين', b.count('قابلتين'),
              '| الصيغة السليمة', b.count('نماذج بصيغة Word قابلة للتعديل'))
    except Exception as e:
        print(p, 'ERR', e)
