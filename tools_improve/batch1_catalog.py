#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Batch 1 — catalog page: compact header, chunked grid, unique card descriptions, footer fix.

Edits the published HTML directly (no rebuild). Idempotent-ish: run on a clean copy.
"""
import re, json, sys, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(ROOT, "catalog.html")

BOIL = ('التمهيد', 'وثائق العقد', 'التعريفات', 'تفسير', 'أحكام عامة', 'اللغة', 'النسخ',
        'الإشعارات', 'القوة القاهرة', 'تسوية المنازعات', 'التحكيم', 'النظام الواجب',
        'أحكام ختامية', 'التوقيعات', 'سريان العقد')


def strip_tags(t):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', t)).strip()


def norm_heading(x):
    x = re.sub(r'^(البند\s*([٠-٩0-9]+|الأول|الثاني|الثالث|الرابع|الخامس|السادس|السابع|الثامن|التاسع|العاشر|الأخير)\s*[◆•\-–]?\s*|[٠-٩0-9]+\s*[\.\-]\s*)', '', x)
    x = x.replace('◆', '').replace('•', '')
    return x.strip(' :：-◆•')


def headings(page_path):
    try:
        t = open(page_path, encoding='utf-8').read()
    except OSError:
        return []
    m = re.search(r'id="contract-fulltext"(.*?)(?:</main>|<footer)', t, re.S)
    seg = m.group(1) if m else t
    hs = [strip_tags(x) for x in re.findall(r'<h3[^>]*>(.*?)</h3>', seg, re.S)]
    if not hs:
        hs = [strip_tags(x) for x in re.findall(r'<h2[^>]*>(.*?)</h2>', seg, re.S)]
    out = []
    for x in hs:
        y = norm_heading(x)
        if not y or len(y) > 42 or any(b in y for b in BOIL) or y in out:
            continue
        out.append(y)
    return out


def card_desc(title, cid):
    """Short, unique card line: the real clause titles of that template (title already shown in <h3>)."""
    hs = headings(os.path.join(ROOT, cid + '.html'))
    if hs:
        picked, total = [], 0
        for x in hs[:4]:
            if picked and total + len(x) > 58:
                break
            picked.append(x)
            total += len(x)
        return 'يشمل: ' + '، '.join(picked) + '.'
    return 'النص كامل على صفحته للقراءة، وملف Word للتعديل مجانًا.' 


NEW_HEAD = '''<section id="cathead"><div class="wrap">
<nav class="crumbs" aria-label="مسار التنقل"><a href="index.html">المتجر</a> <span aria-hidden="true">/</span> كل النماذج</nav>
<h1>كل النماذج <span class="catcount" id="catcount"></span></h1>
<p class="catsub">نص كل نموذج كامل على صفحته للقراءة قبل التحميل، وملف Word قابل للتعديل مجانًا وبدون تسجيل حساب.</p>
<div class="search"><input id="q" type="search" placeholder="ابحث باسم العقد أو بكلمة من موضوعه…" aria-label="ابحث عن نموذج عقد"></div>
</div></section>
<style id="cathead-css">
#cathead{background:#fff;border-bottom:1px solid #EDEAE2;padding:14px 0 10px}
#cathead .crumbs{font-size:13px;color:#6B6B6B;margin:0 0 6px}
#cathead .crumbs a{color:#12263A;text-decoration:none;font-weight:700}
#cathead h1{font-size:24px;line-height:1.35;margin:0 0 6px;color:#12263A;font-weight:800}
#cathead .catcount{font-size:15px;color:#8A8A8A;font-weight:600}
#cathead .catsub{margin:0 0 10px;font-size:14px;line-height:1.7;color:#5A5A5A}
#cathead .search input{width:100%;padding:11px 14px;border:1px solid #DEDAD0;border-radius:10px;font-size:15px;background:#fff}
@media(max-width:560px){#cathead{padding:10px 0 8px}#cathead h1{font-size:21px}#cathead .catsub{font-size:13px}}
header .bn{display:flex!important;flex-direction:column!important;align-items:flex-start!important;line-height:1.25!important}
header .bn small{display:block!important;margin-top:2px!important;font-size:11px!important}
@media(max-width:430px){header .bn b{font-size:15px!important}header .bn small{font-size:10px!important}}
#grid .card .cd{-webkit-line-clamp:3!important;display:-webkit-box!important;-webkit-box-orient:vertical!important;overflow:hidden!important;min-height:0!important}
</style>
'''

MORE_HTML = '''<style id="more-css">
.morewrap{text-align:center;margin:26px 0 8px}
.morebtn{background:#12263A;color:#fff;border:0;border-radius:10px;padding:14px 26px;font-size:16px;font-weight:800;min-height:48px;cursor:pointer;font-family:inherit}
.morebtn:hover{background:#0a234c}
.morebtn[hidden]{display:none}
.morenote{margin:10px 0 0;font-size:13.5px;color:#6B6B6B}
</style>
'''

ENGINE = '''<script id="cat-engine">(function(){
var g=document.getElementById('grid');if(!g)return;
var cards=[].slice.call(g.querySelectorAll('.card'));
var q=document.getElementById('q'),sort=document.getElementById('sort'),
    desc=document.getElementById('catdesc'),none=document.getElementById('none'),
    cnt=document.getElementById('catcount'),more=document.getElementById('more'),
    shown=document.getElementById('shown'),
    chips=[].slice.call(document.querySelectorAll('.chip[data-c]'));
var cur='الكل',STEP=24,limit=STEP;
if(cnt)cnt.textContent='('+cards.length+')';
chips.forEach(function(b){var k=b.getAttribute('data-c');var n=0;
cards.forEach(function(c){if(k==='الكل'||c.getAttribute('data-cat')===k)n++;});
b.textContent=k+' ('+n+')';});
function apply(){
var term=(q&&q.value||'').trim().toLowerCase(),vis=0,shownN=0;
cards.forEach(function(c){
  var ok=(cur==='الكل'||c.getAttribute('data-cat')===cur);
  if(ok&&term){var hay=((c.getAttribute('data-syn')||'')+' '+(c.getAttribute('data-s')||'')+' '+(c.querySelector('h3')||{}).textContent).toLowerCase();ok=hay.indexOf(term)>-1;}
  if(ok){vis++;if(shownN<limit){c.hidden=false;shownN++;}else{c.hidden=true;}}
  else{c.hidden=true;}
});
if(desc){desc.textContent=(cur==='الكل'?'كل النماذج':cur)+' — '+vis+' نموذج';desc.hidden=(cur==='الكل'&&!(q&&q.value));}
if(none)none.hidden=vis>0;
if(more){more.hidden=shownN>=vis;more.textContent='شوف المزيد ('+(vis-shownN)+' متبقي)';}
if(shown)shown.textContent=shownN&&vis?'ظاهر '+shownN+' من '+vis:'';}
chips.forEach(function(b){b.addEventListener('click',function(){
chips.forEach(function(x){x.classList.remove('on')});b.classList.add('on');cur=b.getAttribute('data-c');limit=STEP;apply();});});
if(q)q.addEventListener('input',function(){limit=STEP;apply();});
if(more)more.addEventListener('click',function(){limit+=STEP;apply();});
if(sort)sort.addEventListener('change',function(){var v=sort.value,a=cards.slice();
a.sort(function(x,y){var nx=x.getAttribute('data-syn')||'',ny=y.getAttribute('data-syn')||'';
if(v==='a')return nx.localeCompare(ny,'ar');if(v==='z')return ny.localeCompare(nx,'ar');return 0;});
if(v==='n')a.reverse();a.forEach(function(c){g.appendChild(c)});limit=STEP;apply();});
apply();})();</script>'''


def main():
    h = open(F, encoding='utf-8').read()
    orig_len = len(h)

    # ---- 1) compact header replaces search bar + hero + steps + stats + custom section
    start = h.index('<div class="wrap" id="topsearch">')
    end = h.index('<main id="main" class="wrap">')
    removed = end - start
    h = h[:start] + NEW_HEAD + h[end:]

    # ---- 2) cards: unique description + real tag
    def fix_card(m):
        block = m.group(0)
        cid = re.search(r'data-i="([^"]+)"', block).group(1)
        title = strip_tags(re.search(r'<h3>(.*?)</h3>', block, re.S).group(1))
        cat = re.search(r'data-cat="([^"]*)"', block).group(1)
        d = card_desc(title, cid)
        d_attr = (title + ' — ' + d).replace('"', '&quot;')
        block = re.sub(r'<p class="cd">.*?</p>', '<p class="cd">' + d + '</p>', block, flags=re.S)
        block = re.sub(r'data-s="[^"]*"', 'data-s="' + d_attr + '"', block, count=1)
        block = re.sub(r'<span class="tag">[^<]*</span>', '<span class="tag">' + cat + '</span>', block, count=1)
        return block

    h, ncards = re.subn(r'<article class="card".*?</article>', fix_card, h, flags=re.S)

    # ---- 3) footer: broken email placeholder + dangling sentence
    h = re.sub(r'<p>الدعم والتواصل: <a href="/cdn-cgi/l/email-protection[^"]*">.*?</a></p>',
               '<p>الدعم والتواصل: <a href="https://wa.me/201094475294">راسلنا على واتساب</a></p>', h, flags=re.S)
    h = h.replace('© عقود عربية. النماذج إرشادية وليست استشارة قانونية. يقدّم المتجر ،  ',
                  '© عقود عربية. النماذج إرشادية وليست استشارة قانونية، ويقدّم المتجر نماذج جاهزة للتحميل.')

    # ---- 3b) broken Cloudflare email link + placeholder text in the FAQ block
    h = re.sub(r'<a href="/cdn-cgi/l/email-protection[^"]*">.*?</a>',
               '<a href="https://wa.me/201094475294">راسلنا على واتساب</a>', h, flags=re.S)
    h = h.replace('النماذج العربية تشير إلى أنظمة دولة ................. ما لم يُذكر خلاف ذلك.',
                  'النماذج العربية مكتوبة بصياغة عامة، ما لم يُذكر خلاف ذلك.')
    h = h.replace('والتعديل مسؤولية المشتري', 'والتعديل مسؤولية المستخدم')

    # ---- 4) reuse the page's existing (hidden) load-more button instead of adding a second one
    old_btn = '<button id="more" class="btn gold" type="button" style="display:none;margin:16px auto">عرض المزيد</button>'
    assert old_btn in h, 'load-more button not found'
    h = h.replace(old_btn, '<button id="more" class="morebtn" type="button" hidden>شوف المزيد من النماذج</button><p class="morenote" id="shown"></p>' + MORE_HTML)

    # ---- 4b) owner brand decision (Dec 7)
    h = h.replace('كل النماذج — 187 عقدًا ونموذجًا جاهزًا للتحميل | عقود عربية',
                  'كل النماذج — 187 عقدًا ونموذجًا جاهزًا للتحميل | محامي عقود')
    h = h.replace('"name": "عقود عربية | متجر نماذج العقود"', '"name": "عقود ونماذج إدارية | محامي عقود"')
    h = h.replace('"name": "عقود عربية"', '"name": "محامي عقود"')
    h = h.replace('<b>عقود عربية</b><small>متجر نماذج العقود</small>', '<b>عقود ونماذج إدارية</b><small>محامي عقود</small>')
    h = h.replace('© عقود عربية.', '© عقود ونماذج إدارية.')
    h = h.replace('content="عقود عربية"><link rel="apple-touch-icon"', 'content="عقود ونماذج إدارية"><link rel="apple-touch-icon"')
    h = h.replace('من نحن — عقود عربية', 'من نحن — عقود ونماذج إدارية')
    h = h.replace('<b>عقود عربية</b>: نماذج عقود واتفاقيات جاهزة', '<b>عقود ونماذج إدارية</b>: نماذج عقود واتفاقيات جاهزة')
    h = h.replace('الموقع الرئيسي: عقود عربية', 'الموقع الرئيسي: عقود ونماذج إدارية')

    # ---- 5) chunked engine replaces the old one
    h, neng = re.subn(r'<script id="cat-engine">.*?</script>', ENGINE, h, flags=re.S)
    assert neng == 1, 'engine not replaced'

    # ---- 6) last-word CSS override (the page stacks style blocks; the last one wins)
    tail = """<style id="cat-tail">
#grid .card .cd,.card .cd{-webkit-line-clamp:3!important;font-size:12.5px!important;line-height:1.65!important;color:#5A5A5A!important;min-height:0!important;margin:0 12px 10px!important}
#grid .card .tag{position:static!important;align-self:flex-start!important;margin:10px 12px 0!important;background:#F1EDE3!important;color:#12263A!important;font-size:11.5px!important;font-weight:700!important;padding:3px 9px!important;border-radius:999px!important}
</style>
"""
    h = h.replace('</body>', tail + '</body>', 1)

    open(F, 'w', encoding='utf-8').write(h)
    print(f'cards patched: {ncards}')
    print(f'removed bytes (hero/steps/stats/custom): {removed}')
    print(f'file: {orig_len} -> {len(h)}')


if __name__ == '__main__':
    main()
