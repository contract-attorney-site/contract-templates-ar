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
    """يلف كل جدول في .ft-scroll ويضيف ft-wide لجداول ٤ أعمدة+ (بالعمل من الآخر للأول)."""
    spans = []
    for m in re.finditer(r'<table\b', s):
        start = m.start()
        close = s.find('</table>', start)
        if close == -1:
            continue
        spans.append((start, close + len('</table>')))
    added = 0
    wide = 0
    for start, end in reversed(spans):
        head = s[start:end]
        cols = 0
        for row in re.findall(r'<tr[^>]*>(.*?)</tr>', head, re.S):
            n = 0
            for cell in re.findall(r'<t[hd]\b[^>]*>', row):
                m_span = re.search(r'colspan="(\d+)"', cell)
                n += int(m_span.group(1)) if m_span else 1
            cols = max(cols, n)
        before = s[max(0, start - 200):start]
        in_scroll = bool(re.search(r'<div[^>]*class="[^"]*ft-scroll[^"]*"[^>]*>\s*$', before))
        if cols >= 4:
            tag_m = re.match(r'<table\b[^>]*>', head)
            if tag_m:
                tag = tag_m.group(0)
                if 'ft-wide' not in tag:
                    new_tag = (tag.replace('class="', 'class="ft-wide ', 1) if 'class="' in tag
                               else tag.replace('<table', '<table class="ft-wide"', 1))
                    s = s[:start] + new_tag + s[start + len(tag):]
                    end += len(new_tag) - len(tag)
                    wide += 1
        if not in_scroll:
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
