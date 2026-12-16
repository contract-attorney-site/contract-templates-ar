#!/usr/bin/env python3
"""فحص أسعار على النطاقات المجانية الحية (مش في الريبو).

السبب (١٦ ديسمبر): contract-attorney.net فيه «٥٠ دولار» و«٢٥ دولار» على الرئيسية،
ومحدش كان بيفحصه لأن فحص الأسعار كان على ملفات الريبو بس.

    python3 tools/check-free-domains.py          # فحص
    python3 tools/check-free-domains.py --strict # exit 1 لو لقى سعر

ملاحظة: شبكة، مش جزء من pre-push (البوابة لازم تفضل سريعة ومستقلة عن الشبكة).
"""
import re, sys, urllib.request

PAGES = [
    'https://www.contract-attorney.net/ar',
    'https://arabiccontracts.com/',
]
BAD = [(re.compile(r'دولار'), 'دولار'), (re.compile(r'\$\s?\d'), 'علامة دولار + رقم'), (re.compile(r'Payhip', re.I), 'Payhip')]

def fetch(u):
    req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (compatible; price-check/1.0)'})
    return urllib.request.urlopen(req, timeout=25).read().decode('utf-8', 'ignore')

hits = []
for u in PAGES:
    try:
        h = fetch(u)
    except Exception as e:
        hits.append((u, 'FETCH-FAIL', str(e)[:60]))
        continue
    for rx, label in BAD:
        n = len(rx.findall(h))
        if n:
            hits.append((u, label, n))
if hits:
    print('أسعار/آثار بيع على نطاقات مجانية:')
    for u, label, n in hits:
        print('  %s | %s | %s' % (u, label, n))
    sys.exit(1 if '--strict' in sys.argv else 0)
print('free-domains: صفر سعر على الصفحات المفحوصة')
