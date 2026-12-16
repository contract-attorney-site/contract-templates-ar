#!/usr/bin/env python3
"""يفشل لو أي لينك في بلوك «نماذج مشابهة» بيشاور على صفحة مش موجودة أو ستَب تحويل.

السبب: أول نسخة من البلوك (١٦ ديسمبر) اختارت الجيران من catalog-index.json قبل ما
تستبعد الستَب، فطلع ٢٩٩ بلوك فيهم لينكات لصفحات ٣٠١.
"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAT = re.compile(r'<!--related-models:start-->(.*?)<!--related-models:end-->', re.S)
HREF = re.compile(r'href="/([^"#?]+\.html)"')

bad = []
blocks = 0
for p in ROOT.rglob('*.html'):
    if '.git' in str(p):
        continue
    try:
        h = p.read_text(encoding='utf-8', errors='surrogateescape')
    except Exception:
        continue
    for m in PAT.finditer(h):
        blocks += 1
        for u in HREF.findall(m.group(1)):
            t = ROOT / u
            if not t.exists():
                bad.append((str(p.relative_to(ROOT)), u, 'missing'))
            elif 'http-equiv="refresh"' in t.read_text(encoding='utf-8', errors='surrogateescape'):
                bad.append((str(p.relative_to(ROOT)), u, 'stub'))
if bad:
    print('بلوك «نماذج مشابهة» فيه لينكات ميتة: %d' % len(bad))
    for b in bad[:10]:
        print('  %s -> /%s (%s)' % b)
    sys.exit(1)
print('related-models: %d بلوك، كل اللينكات بتوصل لصفحة حقيقية' % blocks)
