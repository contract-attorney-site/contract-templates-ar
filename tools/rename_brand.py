import re, glob, os, collections

ROOT = '.'
NEEDLE = 'محامي عقود'

# ordered rules: most specific first, catch-all last
RULES = [
    # home page title / social title
    ('عقود ونماذج إدارية جاهزة | محامي عقود', 'عقود ونماذج إدارية جاهزة | محامي عقود'),
    # logo, both markup shapes
    ('<b>عقود ونماذج إدارية</b><small>محامي عقود</small>', '<b>عقود ونماذج إدارية</b><small>محامي عقود</small>'),
    ('<span>عقود ونماذج إدارية | محامي عقود</span>', '<span>عقود ونماذج إدارية | محامي عقود</span>'),
    # placeholder / moved page titles
    ('النموذج ده مش منشور — محامي عقود', 'النموذج ده مش منشور — محامي عقود'),
    ('النموذج ده بقى على صفحة تانية — محامي عقود', 'النموذج ده بقى على صفحة تانية — محامي عقود'),
    # structured data
    ('"brand": {"@type": "Brand", "name": "محامي عقود"}', '"brand": {"@type": "Brand", "name": "محامي عقود"}'),
    ('"jobTitle": "محامي عقود"', '"jobTitle": "محامي عقود"'),
    ('"name": "عقود ونماذج إدارية | محامي عقود"', '"name": "عقود ونماذج إدارية | محامي عقود"'),
    ('"name": "عقود ونماذج إدارية"', '"name": "عقود ونماذج إدارية"'),
    # meta
    ('content="عقود ونماذج إدارية"', 'content="عقود ونماذج إدارية"'),
    # footer
    ('© عقود ونماذج إدارية.', '© عقود ونماذج إدارية.'),
    ('&copy; عقود ونماذج إدارية.', '&copy; عقود ونماذج إدارية.'),
    ('عقود ونماذج إدارية، نماذج وصياغة العقود', 'عقود ونماذج إدارية، نماذج وصياغة العقود'),
    ('الموقع الرئيسي: عقود ونماذج إدارية', 'الموقع الرئيسي: عقود ونماذج إدارية'),
    # descriptive copy
    ('عقود ونماذج إدارية جاهزة', 'عقود ونماذج إدارية جاهزة'),
    ('متجر عقود ونماذج إدارية', 'متجر عقود ونماذج إدارية'),
    ('من نحن — محامي عقود', 'من نحن — محامي عقود'),
    ('<b>محامي عقود</b>', '<b>محامي عقود</b>'),
    ('إخلاء مسؤولية محامي عقود', 'إخلاء مسؤولية محامي عقود'),
    ('«عقود ونماذج إدارية»', '«عقود ونماذج إدارية»'),
    ('alt="عقود ونماذج إدارية - ', 'alt="عقود ونماذج إدارية - '),
    ('عقود ونماذج إدارية', 'عقود ونماذج إدارية'),
    # title / og suffix on every inner page
    (' | محامي عقود', ' | محامي عقود'),
    ('— محامي عقود', '— محامي عقود'),
]

files = []
for p in glob.glob('**/*', recursive=True):
    if os.path.isdir(p):
        continue
    if p.startswith(('en/', 'build/', 'baseline/', '.git/', '__pycache__/', 'files/')):
        continue
    if p.endswith(('.docx', '.pdf', '.png', '.jpg', '.jpeg', '.webp', '.ico', '.woff', '.woff2', '.ttf')):
        continue
    files.append(p)

counts = collections.Counter()
changed = 0
leftover = collections.Counter()
leftover_samples = []
for rel in files:
    try:
        s = open(rel, encoding='utf-8').read()
    except UnicodeDecodeError:
        continue
    o = s
    for old, new in RULES:
        n = s.count(old)
        if n:
            s = s.replace(old, new)
            counts[old] += n
    # catch-all for anything the rules did not cover
    n = s.count(NEEDLE)
    if n:
        s = s.replace(NEEDLE, 'محامي عقود')
        counts['CATCH-ALL'] += n
    if s != o:
        open(rel, 'w', encoding='utf-8').write(s)
        changed += 1
    for m in re.finditer(re.escape(NEEDLE), s):
        leftover[rel] += 1
        if len(leftover_samples) < 5:
            a = max(0, m.start() - 50); b = min(len(s), m.end() + 50)
            leftover_samples.append((rel, re.sub(r'\s+', ' ', s[a:b])))

print('files changed:', changed)
for k, v in counts.most_common():
    print(f'  {v:5d}  {k[:70]}')
print('LEFT OVER:', sum(leftover.values()), dict(leftover), leftover_samples)
