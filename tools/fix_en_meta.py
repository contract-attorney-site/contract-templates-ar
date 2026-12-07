import re, os

ROOT = '/downloads/site'

# 1) sitemap.xml: drop /en/ URLs (they now redirect; a sitemap must not list redirects)
p = ROOT + '/sitemap.xml'
s = open(p, encoding='utf-8').read()
before = s.count('<url>')
s2 = re.sub(r'<url><loc>https://arabiccontracts\.com/en/[^<]*</loc><lastmod>[^<]*</lastmod></url>\s*', '', s)
open(p, 'w', encoding='utf-8').write(s2)
print('sitemap urls before/after:', before, s2.count('<url>'))

# 2) robots.txt: point at the main sitemap, not the English one
p = ROOT + '/robots.txt'
s = open(p, encoding='utf-8').read()
print('--- robots.txt before ---'); print(s)
s2 = re.sub(r'Sitemap:\s*https://arabiccontracts\.com/en/sitemap\.xml',
            'Sitemap: https://arabiccontracts.com/sitemap.xml', s)
open(p, 'w', encoding='utf-8').write(s2)
print('--- robots.txt after ---'); print(s2)

# 3) llms.txt: drop the "English version of the store" link
p = ROOT + '/llms.txt'
s = open(p, encoding='utf-8').read()
line_before = [l for l in s.split('\n') if 'en.arabiccontracts.com' in l]
s2 = re.sub(r'\s*\|\s*\[النسخة الإنجليزية من المتجر\]\(https://en\.arabiccontracts\.com/\)', '', s)
s2 = re.sub(r'\[النسخة الإنجليزية من المتجر\]\(https://en\.arabiccontracts\.com/\)\s*\|\s*', '', s2)
open(p, 'w', encoding='utf-8').write(s2)
print('llms.txt line before:', line_before)
print('llms.txt line after:', [l for l in s2.split('\n') if 'contract-attorney.net' in l])

# report any remaining mention of the English store in the files we serve
import glob
hits = []
for f in ['sitemap.xml', 'llms.txt', 'robots.txt']:
    t = open(ROOT + '/' + f, encoding='utf-8').read()
    for m in re.finditer(r'[^\n]*en\.arabiccontracts\.com[^\n]*|[^\n]*/en/[^\n]*', t):
        hits.append((f, m.group(0)[:120]))
print('remaining mentions:', hits)
