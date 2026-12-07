#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Batch 2 — home page: 24 curated cards instead of 187, unique card copy, cleaner blocks.

Runs on top of batch 1 (catalog.html already patched). Edits published HTML directly.
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from batch1_catalog import headings, card_desc, strip_tags  # noqa: E402

F = os.path.join(ROOT, 'index.html')
CAT = os.path.join(ROOT, 'catalog.html')
KEEP = 24


def main():
    h = open(F, encoding='utf-8').read()
    total = len(re.findall(r'<article class="card"', open(CAT, encoding='utf-8').read()))

    # ---- 1) keep the first KEEP cards, drop the rest (the full catalogue lives on catalog.html)
    blocks = list(re.finditer(r'<article class="card".*?</article>', h, re.S))
    assert len(blocks) >= KEEP
    dropped = blocks[KEEP:]
    if dropped:
        h = h[:dropped[0].start()] + h[dropped[-1].end():]

    # ---- 2) unique description + real tag on the kept cards
    def fix_card(m):
        block = m.group(0)
        cid = re.search(r'data-i="([^"]+)"', block).group(1)
        title = strip_tags(re.search(r'<h3>(.*?)</h3>', block, re.S).group(1))
        cat = re.search(r'data-cat="([^"]*)"', block).group(1)
        d = card_desc(title, cid)
        block = re.sub(r'<p class="cd">.*?</p>', '<p class="cd">' + d + '</p>', block, flags=re.S)
        block = re.sub(r'data-s="[^"]*"', 'data-s="' + (title + ' — ' + d).replace('"', '&quot;') + '"', block, count=1)
        block = re.sub(r'<span class="tag">[^<]*</span>', '<span class="tag">' + cat + '</span>', block, count=1)
        return block

    h = re.sub(r'<article class="card".*?</article>', fix_card, h, flags=re.S)

    # ---- 3) chips / sort / running count belong to the full catalogue, not to 24 cards
    h = re.sub(r'<div class="chips">.*?</div>\s*(?=<p id="catdesc")', '', h, flags=re.S)
    h = re.sub(r'<p id="catdesc"[^>]*></p>\s*', '', h)
    h = re.sub(r'<div class="sortbar">.*?</div>\s*(?=<div class="allmodels")', '', h, flags=re.S)

    # ---- 4) the one CTA under the grid carries the real total
    h = h.replace('<div class="allmodels"><a class="cta2" href="catalog.html">شوف كل النماذج</a></div><button id="more"',
                  '<div class="allmodels"><a class="cta2" href="catalog.html">شوف كل النماذج (' + str(total) + ') ←</a></div><button id="more"')

    # ---- 5) broken Cloudflare email links -> WhatsApp
    h = re.sub(r'<a href="/cdn-cgi/l/email-protection[^"]*">.*?</a>',
               '<a href="https://wa.me/201094475294">راسلنا على واتساب</a>', h, flags=re.S)

    # ---- 6) duplicate class attribute on the free banner
    h = h.replace('<p class="freebanner" class="goldnote">', '<p class="freebanner goldnote">')

    # ---- 7) search on the home page covers the 24 picked cards only: say so
    h = h.replace('placeholder="ابحث عن نموذج عقد…"', 'placeholder="ابحث في النماذج المختارة…"')
    h = h.replace('<a class="btn gold" href="#custom">اطلب هذا النموذج</a>',
                  '<a class="btn gold" href="catalog.html">شوف كل النماذج (' + str(total) + ')</a>')

    # ---- 8) shorter steps block text stays; last-word CSS so the 3-line card copy wins
    tail = """<style id="home-tail">
#grid .card .cd,.card .cd{-webkit-line-clamp:3!important;font-size:12.5px!important;line-height:1.65!important;color:#5A5A5A!important;min-height:0!important;margin:0 12px 10px!important}
#grid .card .tag{position:static!important;align-self:flex-start!important;margin:10px 12px 0!important;background:#F1EDE3!important;color:#12263A!important;font-size:11.5px!important;font-weight:700!important;padding:3px 9px!important;border-radius:999px!important}
.allmodels .cta2{font-weight:800}
header .bn{display:flex!important;flex-direction:column!important;align-items:flex-start!important;line-height:1.25!important}
header .bn small{display:block!important;margin-top:2px!important;font-size:11px!important}
@media(max-width:430px){header .bn b{font-size:15px!important}header .bn small{font-size:10px!important}}
</style>
"""
    h = h.replace('</body>', tail + '</body>', 1)

    open(F, 'w', encoding='utf-8').write(h)
    print('cards kept:', KEEP, 'of', len(blocks), '| total in catalogue:', total)
    print('bytes:', len(h))


if __name__ == '__main__':
    main()
