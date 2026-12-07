#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يضمن CSS السحب الأفقي في كل صفحة فيها .ft-scroll + يمنع تجاوز الصفحة أفقيًا."""
import glob, os, json

os.chdir('/tmp/live4')
STYLE_ID = 'ft-scroll-fix'
CSS = ('<style id="%s">'
       '.ft-scroll{overflow-x:auto;-webkit-overflow-scrolling:touch;margin:10px 0 14px;max-width:100%%}'
       '.ft-scroll .ft-table{min-width:720px;width:auto;table-layout:auto;word-break:normal;overflow-wrap:normal;margin:0}'
       '.ft-scroll .ft-table th,.ft-scroll .ft-table td{min-width:110px}'
       '@media(max-width:520px){#contract-fulltext table.ft-table{table-layout:auto}}'
       'html,body{overflow-x:hidden}'
       '</style>' % STYLE_ID)

done = []
for f in glob.glob('**/*.html', recursive=True):
    s = open(f, encoding='utf-8', errors='ignore').read()
    if 'class="ft-scroll"' not in s or STYLE_ID in s:
        continue
    if '</head>' not in s:
        continue
    s = s.replace('</head>', CSS + '\n</head>', 1)
    open(f, 'w', encoding='utf-8').write(s)
    done.append(f)
print(json.dumps({'injected': len(done), 'files': done[:10]}, ensure_ascii=False))
