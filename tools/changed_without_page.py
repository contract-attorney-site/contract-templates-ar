#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بند 196: تقرير بأي ملف Word اتغيّر من غير ما تتغيّر صفحته (آخر N يوم، الافتراضي 7)."""
import subprocess, re, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
days = sys.argv[1] if len(sys.argv) > 1 else '7'
log = subprocess.run(['git', 'log', f'--since={days} days ago', '--name-only',
                      '--pretty=format:%h %ad %s', '--date=short'],
                     capture_output=True, text=True).stdout
commits = []; cur = None
for line in log.splitlines():
    if re.match(r'^[0-9a-f]{7,} \d{4}-\d{2}-\d{2}', line):
        cur = {'line': line, 'files': []}; commits.append(cur)
    elif line.strip() and cur is not None:
        cur['files'].append(line.strip())
flag = []
for c in commits:
    docx = {f for f in c['files'] if f.startswith('files/') and f.endswith('.docx')}
    html = {f for f in c['files'] if f.endswith('.html')}
    for d in sorted(docx):
        slug = os.path.basename(d)[:-5]
        if f'{slug}.html' not in html:
            flag.append((c['line'], d, 'Word اتغيّر والصفحة لأ'))
print(f'كوميتات آخر {days} يوم:', len(commits), '| حالات تحتاج مراجعة:', len(flag))
for f in flag[:25]:
    print('   ', f[0][:70], '|', f[1], '|', f[2])
