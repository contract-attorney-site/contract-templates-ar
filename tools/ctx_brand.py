import re, glob, os, collections

NEEDLE = 'محامي عقود'
files = []
for p in glob.glob('**/*', recursive=True):
    if os.path.isdir(p):
        continue
    if p.startswith(('en/', 'build/', 'baseline/', '.git/', '__pycache__/', 'files/')):
        continue
    if p.endswith(('.docx', '.pdf', '.png', '.jpg', '.jpeg', '.webp', '.ico', '.woff', '.woff2', '.ttf')):
        continue
    files.append(p)

ctx = collections.Counter()
for rel in files:
    try:
        s = open(rel, encoding='utf-8').read()
    except UnicodeDecodeError:
        continue
    for m in re.finditer(re.escape(NEEDLE), s):
        a = max(0, m.start() - 45); b = min(len(s), m.end() + 45)
        ctx[re.sub(r'\s+', ' ', s[a:b])] += 1

print('distinct contexts:', len(ctx), '| total:', sum(ctx.values()))
for snip, n in ctx.most_common(70):
    print(n, '|', snip)
