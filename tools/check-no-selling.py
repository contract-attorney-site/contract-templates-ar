#!/usr/bin/env python3
"""بوابة: ممنوع أي أثر للبيع أو السعر أو اسم المالك على الموقع.

السبب (١٦ ديسمبر): الموقع مجاني بالكامل بأمر المالك، واسمه ممنوع يظهر.
أي نص فيه Payhip أو سعر بالدولار أو «اشترِ» أو اسمه = الدفع يتوقف.
"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
BAD = [
    (re.compile(r'payhip', re.I), 'Payhip'),
    (re.compile(r'دولار'), 'دولار'),
    (re.compile(r'\$\s?\d'), 'سعر بالدولار'),
    (re.compile(r'اشترِ\s+عبر'), 'اشترِ عبر'),
    (re.compile(r'buy\s+now', re.I), 'Buy now'),
    (re.compile(r'عبد\s?العزيز'), 'اسم المالك'),
    (re.compile(r'abdelaziz', re.I), 'اسم المالك (لاتيني)'),
]
hits = []
for p in ROOT.rglob('*'):
    if '.git' in p.parts or not p.is_file():
        continue
    if p.suffix.lower() not in ('.html', '.txt', '.xml', '.json'):
        continue
    try:
        s = p.read_text(encoding='utf-8', errors='surrogateescape')
    except Exception:
        continue
    for rx, label in BAD:
        for m in rx.finditer(s):
            hits.append((str(p.relative_to(ROOT)), label, s[max(0, m.start()-30):m.start()+30].replace('\n', ' ')))
            break
if hits:
    print('آثار بيع/سعر/اسم مالك: %d ملف' % len(hits))
    for h in hits[:12]:
        print('  %s | %s | …%s…' % h)
    sys.exit(1)
print('no-selling: صفر أثر لبيع أو سعر أو اسم مالك')
