#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import urllib.request, re, time
UA = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121 Safari/537.36'}
time.sleep(55)
for p in ['nda.html', 'construction-supervision-contract.html', 'land-lease.html', 'accounting-services-contract.html']:
    try:
        b = urllib.request.urlopen(urllib.request.Request('https://arabiccontracts.com/%s?cb=401' % p, headers=UA), timeout=25).read().decode('utf-8', 'ignore')
        print(p, '| PDF', b.count('PDF'), '| تشتري', b.count('تشتري'), '| جداول', b.count('<table'), '| Word', b.count('Word'))
    except Exception as e:
        print(p, 'ERR', e)
