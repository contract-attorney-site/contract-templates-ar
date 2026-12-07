import re, glob, os

ROOT = '/downloads/site'
files = []
for p in glob.glob(ROOT + '/**/*.html', recursive=True):
    rel = os.path.relpath(p, ROOT)
    if rel.startswith(('en/', 'build/', 'baseline/')):
        continue
    files.append(p)

# the language switcher: current-language label + English link (any order), plus surrounding space
span = r'<span\b[^>]*class="[^"]*langsw-cur[^"]*"[^>]*>.*?</span>'
anchor = r'<a\b[^>]*class="[^"]*langsw[^"]*"[^>]*>.*?</a>'
pat_pair = re.compile(r'(?:' + span + r'\s*' + anchor + r'|' + anchor + r'\s*' + span + r')', re.S)
pat_span = re.compile(span, re.S)
pat_anchor = re.compile(anchor, re.S)
pat_alt = re.compile(r'[ \t]*<link\b[^>]*hreflang="en"[^>]*>\s*\n?', re.S)

changed = 0
tot = {'pair': 0, 'span': 0, 'anchor': 0, 'alt': 0}
for p in files:
    s = open(p, encoding='utf-8').read()
    o = s
    s, n1 = pat_pair.subn('', s)
    s, n2 = pat_span.subn('', s)
    s, n3 = pat_anchor.subn('', s)
    s, n4 = pat_alt.subn('', s)
    if s != o:
        open(p, 'w', encoding='utf-8').write(s)
        changed += 1
    tot['pair'] += n1; tot['span'] += n2; tot['anchor'] += n3; tot['alt'] += n4

print('files changed:', changed)
print(tot)

# verify: nothing left pointing at the English store
left_a = left_s = left_alt = 0
left_examples = []
for p in files:
    s = open(p, encoding='utf-8').read()
    left_a += len(pat_anchor.findall(s))
    left_s += len(pat_span.findall(s))
    left_alt += len(pat_alt.findall(s))
    for m in re.finditer(r'href="([^"]*(?:/en/|en/index\.html|en\.arabiccontracts\.com)[^"]*)"', s):
        if len(left_examples) < 5:
            left_examples.append((os.path.relpath(p, ROOT), m.group(1)))
print('left anchors:', left_a, 'left spans:', left_s, 'left hreflang links:', left_alt)
print('left hrefs:', left_examples)
