#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import urllib.request, re, hashlib, time
UA = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121 Safari/537.36'}
time.sleep(65)
SAMPLES = [('experience-certificate', 5), ('salary-certificate', 5), ('job-offer-letter', 6),
           ('occasion-leave-request', 6), ('vacancy-announcement', 6)]
for slug, want in SAMPLES:
    try:
        b = urllib.request.urlopen(urllib.request.Request('https://arabiccontracts.com/%s.html?cb=505' % slug, headers=UA), timeout=25).read().decode('utf-8', 'ignore')
        d = urllib.request.urlopen(urllib.request.Request('https://arabiccontracts.com/files/%s.docx?cb=505' % slug, headers=UA), timeout=25).read()
        local = hashlib.sha256(open('/tmp/live4/files/%s.docx' % slug, 'rb').read()).hexdigest()
        print('%-32s جداول %d/%d | docx %s' % (slug, b.count('<table'), want, 'مطابق' if hashlib.sha256(d).hexdigest() == local else 'مختلف'))
    except Exception as e:
        print(slug, 'ERR', e)
