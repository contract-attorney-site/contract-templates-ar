import re, os, json

ROOT = '/downloads/site'
BASE = 'https://arabiccontracts.com'

# /en/ path -> Arabic counterpart ('' means the Arabic home page)
MAP = {
    'en/index.html': '',
    'en/catalog.html': 'catalog.html',
    'en/cleaning-services-contract.html': 'cleaning-services-contract.html',
    'en/legal-fees-contract.html': 'legal-fees-contract.html',
    'en/nda-mutual.html': 'nda-mutual.html',
    'en/terms/index.html': 'terms/',
    'en/privacy/index.html': 'privacy/',
    'en/refund/index.html': 'refund/',
    'en/cookies/index.html': 'cookies/',
    'en/disclaimer/index.html': 'disclaimer/',
}

def target_url(dest):
    return BASE + '/' + dest

report = []
for rel, dest in MAP.items():
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        report.append((rel, 'MISSING FILE', ''))
        continue
    # the Arabic counterpart must exist before we point at it
    ar_rel = dest or 'index.html'
    if ar_rel.endswith('/'):
        ar_rel += 'index.html'
    ar_exists = os.path.exists(os.path.join(ROOT, ar_rel))
    s = open(p, encoding='utf-8').read()
    url = target_url(dest)
    tags = ('<meta http-equiv="refresh" content="0; url=%s">'
            '<link rel="canonical" href="%s">'
            '<meta name="robots" content="noindex,follow">' % (url, url))
    # drop any previous canonical / robots / refresh so the tags are not duplicated
    s = re.sub(r'<link\b[^>]*rel="canonical"[^>]*>', '', s, flags=re.I)
    s = re.sub(r'<meta\b[^>]*name="robots"[^>]*>', '', s, flags=re.I)
    s = re.sub(r'<meta\b[^>]*http-equiv="refresh"[^>]*>', '', s, flags=re.I)
    if '<head>' in s:
        s = s.replace('<head>', '<head>' + tags, 1)
    else:
        s = re.sub(r'(<head\b[^>]*>)', r'\1' + tags, s, count=1, flags=re.I)
    open(p, 'w', encoding='utf-8').write(s)
    report.append((rel, 'ok' if ar_exists else 'AR PAGE MISSING', url))

for r in report:
    print(r)
print()
for rel in MAP:
    s = open(os.path.join(ROOT, rel), encoding='utf-8').read()
    m = re.search(r'<head>.{0,400}', s, re.S)
    print('--', rel)
    print('  ', re.sub(r'\s+', ' ', m.group(0))[:320] if m else 'NO HEAD')
