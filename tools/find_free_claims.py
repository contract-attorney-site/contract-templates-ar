import re, glob, os

files = [p for p in glob.glob('**/*.html', recursive=True)
         if not p.startswith(('en/', 'build/', 'baseline/'))]

print('== مجاني بالكامل ==')
for p in files:
    s = open(p, encoding='utf-8').read()
    for m in re.finditer('مجاني بالكامل', s):
        a = max(0, m.start() - 80); b = min(len(s), m.end() + 110)
        print(p, '|', re.sub(r'\s+', ' ', s[a:b]))
print()
print('== custom block (index/catalog) ==')
for p in ('index.html', 'catalog.html'):
    s = open(p, encoding='utf-8').read()
    m = re.search('عقد مكتوب خصيصًا لحالتك', s)
    if m:
        a = max(0, m.start() - 60); b = min(len(s), m.end() + 260)
        print(p, '|', re.sub(r'\s+', ' ', s[a:b]))
