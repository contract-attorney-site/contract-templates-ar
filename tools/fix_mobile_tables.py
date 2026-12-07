#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يجعل min-width للجداول داخل .ft-scroll فقط + يلف كل الجداول في .ft-scroll.
الهدف: scrollWidth الصفحة على ٣٩٠ = ٣٩٠، وصفر عنصر أوسع من الشاشة."""
import re, glob, os

os.chdir('/tmp/live4')

CANON_CSS = (
    '<style id="ft-scroll-fix">'
    '.ft-scroll{overflow-x:auto;-webkit-overflow-scrolling:touch;margin:10px 0 14px;max-width:100%;display:block}'
    '.ft-scroll table.ft-table{margin:0;max-width:none}'
    '.ft-scroll table.ft-table.ft-wide{min-width:720px;width:auto;table-layout:auto;word-break:normal;overflow-wrap:normal}'
    '.ft-scroll table.ft-table.ft-wide th,.ft-scroll table.ft-table.ft-wide td{min-width:110px}'
    '.ft-hint{display:none}'
    '@media(max-width:640px){.ft-hint{display:block;font-size:12.5px;color:#6b7280;margin:10px 0 6px;line-height:1.7}}'
    '</style>'
)

stats = {'pages': 0, 'tables_wrapped': 0, 'ft_wide_added': 0, 'css_blocks_rewritten': 0, 'stray_rules_removed': 0}


def strip_unscoped_minwidth(css):
    """يحذف أي تصريح min-width:720px من قاعدة سلوكها مش .ft-scroll"""
    removed = 0

    def rule(m):
        nonlocal removed
        sel, body = m.group(1), m.group(2)
        if 'min-width:720px' in body and '.ft-scroll' not in sel:
            body2 = re.sub(r'(?<![\w-])min-width:720px;?', '', body)
            removed += 1
            return sel + '{' + body2 + '}'
        return m.group(0)

    out = re.sub(r'([^{}]+)\{([^{}]*)\}', rule, css)
    # حذف قاعدة صارت فارغة
    out = re.sub(r'[^{}]+\{\s*\}', '', out)
    return out, removed


def wrap_tables(s):
    added = 0
    wide = 0
    pos = 0
    inserts = []
    for m in re.finditer(r'<table\b', s):
        start = m.start()
        end = s.find('</table>', start)
        if end == -1:
            continue
        end += len('</table>')
        before = s[max(0, start - 200):start]
        if 'class="ft-scroll"' in before.split('>')[-2] if before.count('>') else False:
            pass
        in_scroll = bool(re.search(r'<div[^>]*class="[^"]*ft-scroll[^"]*"[^>]*>\s*$', before))
        # عدد الأعمدة
        head = s[start:end]
        row = re.search(r'<tr[^>]*>(.*?)</tr>', head, re.S)
        cols = len(re.findall(r'<t[hd]\b', row.group(1))) if row else 0
        need_wide = cols >= 4
        if need_wide:
            tag_m = re.match(r'<table\b[^>]*>', head)
            tag = tag_m.group(0)
            if 'ft-wide' not in tag:
                if 'class="' in tag:
                    new_tag = tag.replace('class="', 'class="ft-wide ', 1)
                else:
                    new_tag = tag.replace('<table', '<table class="ft-wide"', 1)
                s = s[:start] + new_tag + s[start + len(tag):]
                end += len(new_tag) - len(tag)
                head = s[start:end]
                wide += 1
        if not in_scroll:
            inserts.append((start, end))
    for start, end in reversed(inserts):
        s = s[:start] + '<div class="ft-scroll">' + s[start:end] + '</div>' + s[end:]
        added += 1
    return s, added, wide


for f in glob.glob('**/*.html', recursive=True):
    if f.startswith(('tools/', 'src/')):
        continue
    s0 = open(f, encoding='utf-8', errors='ignore').read()
    if '<table' not in s0 and 'ft-scroll' not in s0:
        continue
    s = s0
    # ١) كتلة الستايل الموحّدة
    if '<style id="ft-wide-fix">' in s:
        s = re.sub(r'<style id="ft-wide-fix">.*?</style>', '', s, flags=re.S)
    if '<style id="ft-scroll-fix">' in s:
        s = re.sub(r'<style id="ft-scroll-fix">.*?</style>', CANON_CSS, s, flags=re.S)
        stats['css_blocks_rewritten'] += 1
    elif '<table' in s:
        s = s.replace('</head>', CANON_CSS + '</head>', 1)
        stats['css_blocks_rewritten'] += 1
    # ٢) أي min-width:720px بره .ft-scroll في أي كتلة ستايل تانية
    def fix_block(m):
        css, rem = strip_unscoped_minwidth(m.group(2))
        stats['stray_rules_removed'] += rem
        return m.group(1) + css + '</style>'
    s = re.sub(r'(<style[^>]*>)(.*?)</style>', fix_block, s, flags=re.S)
    # ٣) لف الجداول
    if '<table' in s:
        s, added, wide = wrap_tables(s)
        stats['tables_wrapped'] += added
        stats['ft_wide_added'] += wide
    if s != s0:
        open(f, 'w', encoding='utf-8').write(s)
        stats['pages'] += 1

print(stats)
