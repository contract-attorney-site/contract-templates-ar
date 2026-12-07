import re, glob, os, collections

ROOT = '/downloads/site'
NEEDLE = 'محامي عقود'

files = []
for p in glob.glob(ROOT + '/**/*', recursive=True):
    if os.path.isdir(p):
        continue
    rel = os.path.relpath(p, ROOT)
    if rel.startswith(('en/', 'build/', 'baseline/', '.git/', '__pycache__/', 'files/')):
        continue
    if rel.endswith(('.docx', '.pdf', '.png', '.jpg', '.jpeg', '.webp', '.ico', '.woff', '.woff2', '.ttf')):
        continue
    files.append(rel)

by_ext = collections.Counter()
hits = collections.Counter()
samples = collections.defaultdict(list)
ctx = collections.Counter()

for rel in files:
    try:
        s = open(os.path.join(ROOT, rel), encoding='utf-8').read()
    except UnicodeDecodeError:
        continue
    n = s.count(NEEDLE)
    if not n:
        continue
    hits[rel] = n
    by_ext[os.path.splitext(rel)[1] or '(none)'] += n
    for m in re.finditer(re.escape(NEEDLE), s):
        a = max(0, m.start() - 70); b = min(len(s), m.end() + 70)
        snip = re.sub(r'\s+', ' ', s[a:b])
        if '<title>' in s[max(0, m.start()-200):m.start()]:
            k = 'TITLE'
        elif 'class="logo"' in snip or '<i>§</i>' in snip:
            k = 'LOGO'
        elif '<footer' in s[max(0, m.start()-400):m.start()] and 'footer' in s[max(0,m.start()-400):m.start()].split('<footer')[-1]:
            k = 'FOOTER?'
        elif 'application/ld+json' in snip:
            k = 'SCHEMA'
        elif 'alt="' in snip:
            k = 'ALT'
        elif 'content="' in snip:
            k = 'META'
        else:
            k = 'BODY'
        ctx[k] += 1
        if len(samples[k]) < 5:
            samples[k].append((rel, snip))

print('files with the name:', len(hits), '| total occurrences:', sum(hits.values()))
print('by extension:', dict(by_ext))
print('\ncontext buckets:', dict(ctx))
for k, v in samples.items():
    print('\n==', k)
    for rel, snip in v:
        print('  ', rel, '|', snip[:190])
