#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يلف جداول ٤ أعمدة فأكثر في .ft-scroll ويضيف ft-wide (min-width 720) — في كل الصفحات."""
import re, glob, os, json

os.chdir('/tmp/live4')
STYLE_ID = 'ft-wide-fix'
CSS = ('<style id="%s">'
       '.ft-scroll{overflow-x:auto;-webkit-overflow-scrolling:touch;margin:10px 0 14px;max-width:100%%}'
       '.ft-table.ft-wide{min-width:720px;width:auto;table-layout:auto;word-break:normal;overflow-wrap:normal}'
       '.ft-table.ft-wide th,.ft-table.ft-wide td{min-width:110px}'
       '@media(max-width:520px){.ft-table.ft-wide{table-layout:auto}}'
       'html,body{overflow-x:hidden}'
       '</style>' % STYLE_ID)

wrapped = 0
pages = 0
for f in glob.glob('**/*.html', recursive=True):
    if f.startswith(('tools/', 'src/')):
        continue
    s = open(f, encoding='utf-8', errors='ignore').read()
    if '<table' not in s:
        continue
    o = s

    def fix(m):
        global wrapped
        tbl = m.group(0)
        first_row = re.search(r'<tr[^>]*>([\s\S]*?)</tr>', tbl)
        if not first_row:
            return tbl
        cells = re.findall(r'<t[dh][^>]*>', first_row.group(1))
        if len(cells) < 4:
            return tbl
        if 'ft-wide' not in tbl:
            tbl = tbl.replace('<table class="ft-table"', '<table class="ft-table ft-wide"', 1)
            if 'ft-wide' not in tbl:
                tbl = re.sub(r'<table([^>]*)>', r'<table\1 class="ft-table ft-wide">', tbl, count=1)
        if '<div class="ft-scroll">' not in tbl:
            tbl = '<div class="ft-scroll">' + tbl + '</div>'
        wrapped += 1
        return tbl

    s = re.sub(r'<table[\s\S]*?</table>', fix, s)
    if STYLE_ID not in s:
        s = s.replace('</head>', CSS + '\n</head>', 1)
    if s != o:
        open(f, 'w', encoding='utf-8').write(s)
        pages += 1

print(json.dumps({'wide_tables_wrapped': wrapped, 'pages_touched': pages}, ensure_ascii=False))
