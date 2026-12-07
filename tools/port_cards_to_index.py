#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ينقل شبكة الكروت الـ187 وشريط الشرائح الخمسة من catalog.html إلى index.html،
وينسخ سكربت الفلترة بتاع الكتالوج (اللي بيحسب الأرقام من الكروت) للرئيسية.
"""
import re

CAT = open('catalog.html', encoding='utf-8').read()
IDX = open('index.html', encoding='utf-8').read()


def block(src, start_pat):
    """يرجّع (start, end) لعنصر div بالمطابقة العميقة."""
    m = re.search(start_pat, src)
    if not m:
        return None
    i = m.start()
    depth = 0
    pos = i
    while True:
        nxt = re.search(r'<div\b|</div>', src[pos:])
        if not nxt:
            return None
        tag = nxt.group(0)
        abs_pos = pos + nxt.start()
        if tag == '</div>':
            depth -= 1
            if depth == 0:
                return (i, abs_pos + len('</div>'))
        else:
            depth += 1
        pos = abs_pos + len(tag)


# 1) شبكة الكروت
gcat = block(CAT, r'<div class="grid" id="grid">')
gidx = block(IDX, r'<div class="grid" id="grid">')
print('شبكة الكتالوج:', bool(gcat), '| شبكة الرئيسية:', bool(gidx))
if not (gcat and gidx):
    raise SystemExit('مفيش شبكة')
grid_html = CAT[gcat[0]:gcat[1]]
print('كروت في الشبكة المنقولة:', len(re.findall(r'<article class="card', grid_html)))
IDX = IDX[:gidx[0]] + grid_html + IDX[gidx[1]:]

# 2) شريط الشرائح
chips_cat = re.search(r'<div class="chips"[^>]*>.*?</div>', CAT, re.S)
chips_idx = re.search(r'<div class="chips"[^>]*>.*?</div>', IDX, re.S)
print('شرائح الكتالوج:', bool(chips_cat), '| شرائح الرئيسية:', bool(chips_idx))
if chips_cat and chips_idx:
    IDX = IDX[:chips_idx.start()] + chips_cat.group(0) + IDX[chips_idx.end():]

# 3) سكربت الفلترة من الكتالوج (اللي بيحسب الأرقام)
scripts_cat = re.findall(r'<script>(.*?)</script>', CAT, re.S)
filter_cat = [s for s in scripts_cat if 'var cur' in s]
scripts_idx = re.findall(r'<script>(.*?)</script>', IDX, re.S)
filter_idx = [s for s in scripts_idx if 'var cur' in s]
print('سكربت فلتر كتالوج:', len(filter_cat), '| سكربت فلتر رئيسية:', len(filter_idx))
if filter_cat and filter_idx:
    IDX = IDX.replace('<script>' + filter_idx[0] + '</script>', '<script>' + filter_cat[0] + '</script>', 1)

open('index.html', 'w', encoding='utf-8').write(IDX)
print('كروت في index.html بعد النقل:', len(re.findall(r'<article class="card', IDX)))
