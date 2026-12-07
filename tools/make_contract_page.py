#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build a contract page from a template + the contract JSON. No copying of any other contract page.
Every field (canonical, og, alt, TOC, FAQ, JSON-LD, share links, download) comes from the JSON data."""
import json, os, re, sys, html as H

SITE = 'https://arabiccontracts.com'

HEAD = """<!doctype html><html lang="ar" dir="rtl"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title_tag}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="index,follow">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article"><meta property="og:locale" content="ar_AR">
<meta property="og:site_name" content="عقود عربية">
<meta property="og:title" content="{title_tag}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{ogimg}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title_tag}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{ogimg}">
<link rel="stylesheet" href="style.css?v=20261204m">
<link rel="stylesheet" href="/assets/mobile-fixes-v2.css?v=24">
<script type="application/ld+json">{ldjson}</script>
</head><body>
<header>
 <div class="wrap bar"><button class="menu-btn" type="button" aria-label="القائمة" aria-expanded="false" aria-controls="sitenav"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 6h18M3 12h18M3 18h18"/></svg></button>
 <div class="brand"><span class="badge">عقود عربية</span></div>
 <nav class="nav"><a href="index.html#catalog">العقود المتاحة</a><a href="index.html#how">كيف يعمل</a><a href="index.html#custom">صياغة مخصصة</a><a href="articles/index.html">المقالات</a><a href="index.html#faq">الأسئلة الشائعة</a><span class="langsw-cur" lang="ar">العربية</span> &middot; <a class="langsw" href="/en/" hreflang="en" lang="en">English</a></nav>
 </div>
</header>
<main class="wrap">
<nav class="crumbs" aria-label="مسار التصفح"><a href="index.html">المتجر</a> / <span>{name}</span></nav>
<h1>{name}</h1>
<p class="lead">{lead}</p>
<div class="dlwrap" style="margin:22px 0;text-align:center"><a class="cta2" id="dlBtn" href="files/{slug}-{ver}.docx" style="display:inline-block;padding:12px 22px;border-radius:8px;background:#D8B95C;color:#12203A;font-weight:700;text-decoration:none">تحميل Word</a></div>
<h2 class="fulltext-h">بنود العقد</h2>
<ol class="toc">{toc}</ol>
<h2 class="fulltext-h">النص الكامل</h2>
<div id="contract-fulltext"></div>
<h2 class="fulltext-h">أسئلة متكررة</h2>
<div class="faq">{faq}</div>
<div class="share wrap" data-url="{url}" data-title="{share_title}"><a class="sh-wa" href="https://wa.me/?text={share_enc}" target="_blank" rel="noopener">واتساب</a><a class="sh-tg" href="https://t.me/share/url?url={url_enc}&text={share_enc}" target="_blank" rel="noopener">تليجرام</a><a class="sh-x" href="https://twitter.com/intent/tweet?url={url_enc}&text={share_enc}" target="_blank" rel="noopener">إكس</a><a class="sh-fb" href="https://www.facebook.com/sharer/sharer.php?u={url_enc}" target="_blank" rel="noopener">فيسبوك</a><a class="sh-cp" href="#" role="button">نسخ الرابط</a></div>
</main>
<footer>
 <div class="wrap">عقود عربية، نماذج وصياغة العقود · <a href="index.html">المتجر</a> · <a href="/privacy/">الخصوصية</a> · <a href="/cookies/">الكوكيز</a> · <a href="/disclaimer/">إخلاء المسؤولية</a> · <a href="/terms/">الشروط</a> · <a href="/refund/">الاسترجاع والتسليم</a> · <a href="/contact/">اتصل بنا</a></div>
</footer>
</body></html>"""

def headings(d):
    out=[]
    for b in d["blocks"]:
        h=b.get("h")
        if h and not h.startswith("التمهيد"):
            out.append(re.sub(r'^البند\s+\S+\s*[-–]\s*','',h).strip())
    return out

def counts(d):
    secs=0; items=0
    for b in d["blocks"]:
        if "table" in b: continue
        t=(b.get("h") or b.get("p") or "").strip()
        if b.get("h"):
            if not t.startswith("التمهيد"): secs+=1
        elif re.match(r'^\d+-\d+',t): items+=1
    return secs,items

def build(slug, meta):
    d=json.load(open(os.path.join('src',slug+'.json'),encoding='utf-8'))
    name=meta['name']; ver=meta.get('ver','v1')
    secs,items=counts(d); hs=headings(d)
    url='%s/%s.html'%(SITE,slug)
    desc=meta['desc']
    toc="".join('<li><a href="#ft-sec-%d">%s</a></li>'%(i+1,H.escape(h)) for i,h in enumerate(hs))
    faq_items=[("كم بندًا في النموذج؟","يتضمن النموذج %d بندًا في %d قسمًا: %s."%(items,secs,"، ".join(hs[:6]))),
               ("هل النص كامل على الصفحة؟","نعم، النص الكامل معروض على هذه الصفحة، وملف Word جاهز للتعديل بالاسم الذي تختاره."),
               ("هل الموقع مجاني؟","كل العقود والنماذج على الموقع متاحة بالكامل الآن، ولا يوجد دفع ولا بوابة دفع.")]
    faq="".join('<div class="qa"><h3>%s</h3><p>%s</p></div>'%(H.escape(q),H.escape(a)) for q,a in faq_items)
    ld={"@context":"https://schema.org","@graph":[
      {"@type":"WebPage","@id":url,"url":url,"name":meta['title_tag'],"description":desc,"inLanguage":"ar"},
      {"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"المتجر","item":SITE+"/index.html"},{"@type":"ListItem","position":2,"name":name,"item":url}]},
      {"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in faq_items]}]}
    share_title=meta['share']
    from urllib.parse import quote
    html=HEAD.format(title_tag=H.escape(meta['title_tag']),desc=H.escape(desc),url=url,
        ogimg=SITE+meta['og'],ldjson=json.dumps(ld,ensure_ascii=False),name=H.escape(name),
        lead=H.escape(meta['lead']),slug=slug,ver=ver,toc=toc,faq=faq,
        share_title=H.escape(share_title),share_enc=quote(share_title+" "+url),url_enc=quote(url))
    open(slug+'.html','w',encoding='utf-8').write(html)
    print('built',slug+'.html',len(html),'secs',secs,'items',items)

if __name__=='__main__':
    slug=sys.argv[1]; meta=json.load(open(sys.argv[2],encoding='utf-8'))
    build(slug,meta)
