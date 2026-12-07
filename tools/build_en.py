#!/usr/bin/env python3
"""Build the English store under /en/ from en/src/<slug>.json:
   - en/<slug>.html  (full protected text, hero, TOC, FAQ, JSON-LD, adsense)
   - en/catalog.html (cards for the English contracts that exist)
   - en/sitemap.xml
   - hreflang on the matching Arabic page
"""
import json, os, re, glob, html as H, datetime, hashlib

ROOT = os.getcwd()
SRC = os.path.join(ROOT, 'en', 'src')
BASE = 'https://arabiccontracts.com'
ADS = ('<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js'
       '?client=ca-pub-7169278292124775" crossorigin="anonymous"></script>')
ADSLOT = '<div class="ad-slot" data-slot="page-bottom"></div>'
CSS = ('<link rel="stylesheet" href="/style.css?v=20261207b">\n'
       '<link rel="stylesheet" href="/assets/mobile-fixes-v2.css?v=27">\n'
       '<link rel="stylesheet" href="/assets/en-store.css?v=1">')

TRUST = ('<p class="trust-line"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2l2.9 1.6 3.3-.2 1 3.2 '
         '2.6 2-1.4 3 .4 3.3-3.1 1.2L16 19.6l-3.2-.8-2.9 1.6-2.2-2.5-3.2-.9.4-3.3L2.6 11l2.6-2 1-3.2 3.3.2z" '
         'opacity=".18"/><path d="M10.6 15.4l-2.9-2.9 1.3-1.3 1.6 1.6 4.4-4.4 1.3 1.3z"/></svg>'
         'Drafted to clear Arabic drafting standards, and editable before use.</p>')
PAYNOTE = '<p class="paynote">Free of charge and no account needed</p>'
ASSURE = '<p class="assure">The Word file is delivered from the contract page; the templates are for guidance and are not legal advice.</p>'

HEADER = '''<header>
 <div class="wrap bar">
  <button class="menu-btn" type="button" aria-label="Menu" aria-expanded="false" aria-controls="sitenav"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 6h18M3 12h18M3 18h18"/></svg></button>
  <div class="brand"><span class="badge">Arabic Contracts</span></div>
  <nav class="nav" id="sitenav"><a href="/en/">Home</a><a href="/en/catalog.html">All contracts</a><a href="/en/#how">How it works</a><a href="/en/#faq">FAQ</a><a class="langsw" href="%(ar_href)s" hreflang="ar" lang="ar">العربية</a></nav>
 </div>
</header>'''

FOOTER = '''<footer>
 <div class="wrap">
  <p class="rights">Arabic Contracts | free Word contract templates. Templates are for guidance and are not legal advice.</p>
  <p><a href="/en/privacy/">Privacy</a> &middot; <a href="/en/terms/">Terms</a> &middot; <a href="/en/disclaimer/">Disclaimer</a> &middot; <a href="/en/cookies/">Cookies</a></p>
 </div>
</footer>'''


def esc(t):
    return H.escape(str(t))


def toc_items(blocks):
    out = []
    n = 0
    for b in blocks:
        if 'h' in b and str(b['h']).strip().startswith('Clause'):
            n += 1
            out.append((n, b['h']))
    return out


def table_html(rows):
    if not rows:
        return ''
    cols = max(len(r) for r in rows)
    head = rows[0]
    body = rows[1:]
    ne = [c for c in head if str(c).strip()]
    out = ['<table class="ft-table" dir="ltr">']
    if len(ne) == 1 and len(head) > 1:
        out.append('<thead><tr><th colspan="%d">%s</th></tr></thead>' % (cols, esc(ne[0])))
    else:
        out.append('<thead><tr>' + ''.join('<th>%s</th>' % esc(c) for c in head) + '</tr></thead>')
    if body:
        out.append('<tbody>')
        for r in body:
            out.append('<tr>' + ''.join('<td>%s</td>' % esc(c) for c in r) + '</tr>')
        out.append('</tbody>')
    out.append('</table>')
    return '\n'.join(out)


def body_html(d):
    out = ['<div id="contract-fulltext" dir="ltr">', '<h2>%s</h2>' % esc(d['title'])]
    n = 0
    for b in d.get('blocks', []):
        if 'h' in b:
            h = str(b['h']).strip()
            if h.startswith('Clause'):
                n += 1
                out.append('<div class="art" id="ft-sec-%d"><h3>%s</h3></div>' % (n, esc(b['h'])))
            else:
                out.append('<div class="art"><h3>%s</h3></div>' % esc(b['h']))
        elif 'table' in b:
            out.append(table_html(b['table']))
        elif 'p' in b:
            out.append('<p>%s</p>' % esc(b['p']))
    out.append('</div>')
    return '\n'.join(out)


def faq_html(d, nclauses):
    t = d['title']
    return ('<h2 class="fulltext-h">Frequently asked questions</h2>\n<div class="faq">'
            '<div class="qa"><h3>How many clauses does the template have?</h3><p>The template contains %d numbered clauses, '
            'and the full text is shown on this page.</p></div>'
            '<div class="qa"><h3>Is the full text on this page?</h3><p>Yes. The complete text is displayed here, and the Word file '
            'is ready to edit.</p></div>'
            '<div class="qa"><h3>Is the site free?</h3><p>Every template on this site is available in full at no charge. '
            'There is no payment and no account.</p></div>'
            '<div class="qa"><h3>Is this legal advice?</h3><p>No. %s is a template for guidance only and does not replace advice '
            'from a qualified lawyer.</p></div></div>') % (nclauses, esc(t))


def share_html(slug, title):
    u = '%s/en/%s.html' % (BASE, slug)
    t = '%s | free Word template' % title
    import urllib.parse as up
    q = up.quote
    return ('<div class="share wrap" data-url="%s" data-title="%s">'
            '<a class="sh-wa" href="https://wa.me/?text=%s" target="_blank" rel="noopener">WhatsApp</a>'
            '<a class="sh-tg" href="https://t.me/share/url?url=%s&text=%s" target="_blank" rel="noopener">Telegram</a>'
            '<a class="sh-x" href="https://twitter.com/intent/tweet?url=%s&text=%s" target="_blank" rel="noopener">X</a>'
            '<a class="sh-fb" href="https://www.facebook.com/sharer/sharer.php?u=%s" target="_blank" rel="noopener">Facebook</a>'
            '<a class="sh-cp" href="#" role="button">Copy link</a></div>') % (u, esc(t), q(t + ' ' + u), q(u), q(t), q(u), q(t), q(u))


def ldjson(d, slug, nclauses):
    u = '%s/en/%s.html' % (BASE, slug)
    obj = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE + "/en/"},
                {"@type": "ListItem", "position": 2, "name": "All contracts", "item": BASE + "/en/catalog.html"},
                {"@type": "ListItem", "position": 3, "name": d['title'], "item": u}]},
            {"@type": "DigitalDocument", "name": d['title'], "description": d.get('meta_description', ''),
             "url": u, "inLanguage": "en", "isAccessibleForFree": True,
             "encodingFormat": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
             "publisher": {"@type": "Organization", "name": "Arabic Contracts", "url": BASE + "/en/"},
             "about": "Contract template with %d numbered clauses" % nclauses},
            {"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": "How many clauses does the template have?",
                 "acceptedAnswer": {"@type": "Answer", "text": "The template contains %d numbered clauses." % nclauses}},
                {"@type": "Question", "name": "Is the site free?",
                 "acceptedAnswer": {"@type": "Answer", "text": "Every template is available in full at no charge, with no payment and no account."}}]}
        ]}
    return '<script type="application/ld+json">%s</script>' % json.dumps(obj, ensure_ascii=False)


def page(d, slug):
    title = d['title']
    desc = d.get('meta_description') or title
    note = d.get('note_line', '')
    tocs = toc_items(d['blocks'])
    canon = '%s/en/%s.html' % (BASE, slug)
    ar = '%s/%s.html' % (BASE, slug)
    head = ['<!doctype html><html lang="en" dir="ltr"><head>',
            '<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
            '<title>%s | Free Word Template | Arabic Contracts</title>' % esc(title),
            '<meta name="description" content="%s">' % esc(desc),
            '<link rel="canonical" href="%s">' % canon,
            '<link rel="alternate" hreflang="en" href="%s">' % canon,
            '<link rel="alternate" hreflang="ar" href="%s">' % ar,
            '<link rel="alternate" hreflang="x-default" href="%s">' % ar,
            '<meta property="og:type" content="article">',
            '<meta property="og:title" content="%s">' % esc(title),
            '<meta property="og:description" content="%s">' % esc(desc),
            '<meta property="og:url" content="%s">' % canon,
            '<meta property="og:locale" content="en">',
            '<meta property="og:locale:alternate" content="ar">',
            CSS, ADS, '</head><body>']
    hdr = HEADER % {'ar_href': '/' + slug + '.html'}
    prev = ('<div class="preview-col"><div class="preview" id="preview"><div class="label">Template preview</div>'
            '<div class="shots">'
            '<a class="shot-a" href="/assets/preview/en-%(s)s-cover-v1.webp" target="_blank" rel="noopener">'
            '<img src="/assets/preview/en-%(s)s-cover-v1.webp?v=1" width="460" height="650" alt="%(t)s cover page" loading="lazy"></a>'
            '<a class="shot-a" href="/assets/preview/en-%(s)s-page1-v1.webp" target="_blank" rel="noopener">'
            '<img src="/assets/preview/en-%(s)s-page1-v1.webp?v=1" width="460" height="650" alt="%(t)s first inner page" loading="lazy"></a>'
            '<a class="allpages" href="/assets/preview/en-%(s)s-page1-v1.webp" target="_blank" rel="noopener">Enlarge preview</a>'
            '</div></div></div>' % {'s': slug, 't': esc(title)})
    hero = ('<main class="wrap">\n<nav class="crumbs" aria-label="Breadcrumb"><a href="/en/" class="muted">Store</a> / '
            '<a href="/en/catalog.html" class="muted">Contracts</a> / <span>%s</span></nav>\n'
            '<div class="hero"><div class="wrap"><div class="hero-text"><h1>%s</h1><p class="lede">%s</p>%s%s%s</div>%s</div></div>\n'
            % (esc(title), esc(title), esc(desc), TRUST, PAYNOTE, ASSURE, prev))
    dl = ('<div class="dlwrap"><a class="cta2" id="dlBtn" href="/files/en/%s.docx" download="%s.docx">Download the Word file</a></div>\n'
          % (slug, esc(title)))
    toc = '<h2 class="fulltext-h">Clauses</h2>\n<ol class="toc">%s</ol>\n' % ''.join(
        '<li><a href="#ft-sec-%d">%s</a></li>' % (n, esc(h)) for n, h in tocs)
    note_p = '<p class="en-note">%s</p>' % esc(note) if note else ''
    full = '<h2 class="fulltext-h">Full text</h2>\n' + body_html(d)
    parts = head + [hdr, hero, note_p, dl, toc, full, faq_html(d, len(tocs)), share_html(slug, title),
                    ADSLOT, ldjson(d, slug, len(tocs)), FOOTER, '</body></html>']
    return '\n'.join(p for p in parts if p)


def catalog(pages):
    cards = []
    for d, slug in pages:
        cards.append(
            '<article class="en-card"><a class="en-cover" href="/en/%s.html" aria-label="%s">'
            '<svg viewBox="0 0 24 24" aria-hidden="true" class="en-ic"><path d="M6 2h8l4 4v16H6z" fill="none" stroke="currentColor" stroke-width="1.6"/>'
            '<path d="M14 2v4h4M9 12h6M9 16h6" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>'
            '<span>Free Word template</span></a>'
            '<span class="en-tag">Available now</span><h3>%s</h3><p class="en-cd">%s</p>'
            '<div class="en-row"><a class="cta2" href="/files/en/%s.docx" download="%s.docx">Download Word</a>'
            '<a class="en-more" href="/en/%s.html">Read the full text</a></div></article>'
            % (slug, esc(d['title']), esc(d['title']), esc(d.get('meta_description', '')), slug, esc(d['title']), slug))
    u = BASE + '/en/catalog.html'
    head = ['<!doctype html><html lang="en" dir="ltr"><head>',
            '<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
            '<title>All contract templates | free Word files | Arabic Contracts</title>',
            '<meta name="description" content="Every contract template in the English store, each with the full text on its page and a free Word file to download.">',
            '<link rel="canonical" href="%s">' % u,
            '<link rel="alternate" hreflang="en" href="%s">' % u,
            '<link rel="alternate" hreflang="ar" href="%s/catalog.html">' % BASE,
            '<script type="application/ld+json">{"@context":"https://schema.org","@type":"CollectionPage","name":"All contract templates","url":"%s","inLanguage":"en","isPartOf":{"@type":"WebSite","name":"Arabic Contracts","url":"%s/"},"mainEntity":{"@type":"ItemList","numberOfItems":%d,"itemListElement":[%s]}}</script>'
            % (u, BASE, len(pages), ','.join('{"@type":"ListItem","position":%d,"name":"%s","url":"%s/en/%s.html"}' % (i + 1, esc(d['title']), BASE, sl) for i, (d, sl) in enumerate(pages))),
            '<script type="application/ld+json">{"@context":"https://schema.org","@type":"Organization","name":"Arabic Contracts","url":"%s/"}</script>' % BASE,
            CSS, ADS, '</head><body>']
    body = [HEADER % {'ar_href': '/catalog.html'}, '<main class="wrap">',
            '<nav class="crumbs" aria-label="Breadcrumb"><a href="/en/" class="muted">Store</a> / <span>Contracts</span></nav>',
            '<div class="hero"><div class="wrap"><h1>All contract templates</h1>'
            '<p class="lede">Contract templates, each with its full text on the page and a free Word file.</p>%s%s%s</div></div>'
            % (TRUST, PAYNOTE, ASSURE),
            '<h2 class="fulltext-h">Contracts</h2>',
            '<div class="grid" id="grid">%s</div>' % '\n'.join(cards),
            ADSLOT, FOOTER, '</body></html>']
    return '\n'.join(head + body)


def sitemap(pages):
    today = datetime.date.today().strftime('%Y-%m-%d')
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    out.append('<url><loc>%s/en/</loc><lastmod>%s</lastmod></url>' % (BASE, today))
    out.append('<url><loc>%s/en/catalog.html</loc><lastmod>%s</lastmod>'
               '<xhtml:link rel="alternate" hreflang="en" href="%s/en/catalog.html"/>'
               '<xhtml:link rel="alternate" hreflang="ar" href="%s/catalog.html"/>'
               '<xhtml:link rel="alternate" hreflang="x-default" href="%s/catalog.html"/></url>'
               % (BASE, today, BASE, BASE, BASE))
    for d, s in pages:
        out.append('<url><loc>%s/en/%s.html</loc><lastmod>%s</lastmod>'
                   '<xhtml:link rel="alternate" hreflang="en" href="%s/en/%s.html"/>'
                   '<xhtml:link rel="alternate" hreflang="ar" href="%s/%s.html"/>'
                   '<xhtml:link rel="alternate" hreflang="x-default" href="%s/%s.html"/></url>'
                   % (BASE, s, today, BASE, s, BASE, s, BASE, s))
    out.append('</urlset>')
    return '\n'.join(out)


def hreflang_ar(slug):
    """Add the English alternate to the Arabic page, once."""
    p = os.path.join(ROOT, slug + '.html')
    if not os.path.exists(p):
        return False
    s = open(p, encoding='utf-8').read()
    if 'rel="alternate" hreflang="en"' in s:
        return False
    ar = '%s/%s.html' % (BASE, slug)
    en = '%s/en/%s.html' % (BASE, slug)
    add = ('<link rel="alternate" hreflang="ar" href="%s">\n'
           '<link rel="alternate" hreflang="en" href="%s">\n'
           '<link rel="alternate" hreflang="x-default" href="%s">\n') % (ar, en, ar)
    s = s.replace('</head>', add + '</head>', 1)
    open(p, 'w', encoding='utf-8').write(s)
    return True


def main():
    pages = []
    for f in sorted(glob.glob(os.path.join(SRC, '*.json'))):
        slug = os.path.basename(f)[:-5]
        d = json.load(open(f, encoding='utf-8'))
        html = page(d, slug)
        out = os.path.join(ROOT, 'en', slug + '.html')
        open(out, 'w', encoding='utf-8').write(html)
        print('page', slug, len(html))
        if hreflang_ar(slug):
            print('hreflang added', slug)
        pages.append((d, slug))
    open(os.path.join(ROOT, 'en', 'catalog.html'), 'w', encoding='utf-8').write(catalog(pages))
    print('catalog cards', len(pages))
    open(os.path.join(ROOT, 'en', 'sitemap.xml'), 'w', encoding='utf-8').write(sitemap(pages))
    print('sitemap urls', 2 + len(pages))


if __name__ == '__main__':
    main()
