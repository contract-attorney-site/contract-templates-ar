#!/usr/bin/env python3
"""Build the English store under /en/ so it mirrors the Arabic store.

Content lives in en/src/<slug>.json (one file per translated template, same
block format the Arabic pages are built from). The plan (which templates the
English store carries, in which order) lives in en/_build/plan.json, and the
category taxonomy in en/_build/taxonomy.json.

Outputs: en/index.html, en/catalog.html, en/all-templates.html,
en/<slug>.html for every translated template, en/sitemap.xml.

Run from the repo root:  python3 en/_build/build_en_store.py
Add --hreflang to also write the en alternate link into the Arabic page.
"""
import json, os, re, glob, html, sys, datetime, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
EN = os.path.dirname(HERE)
ROOT = os.path.dirname(EN)
BASE = 'https://arabiccontracts.com'
TODAY = datetime.date.today().isoformat()

PLAN = json.load(open(os.path.join(HERE, 'plan.json'), encoding='utf-8'))
TAX = json.load(open(os.path.join(HERE, 'taxonomy.json'), encoding='utf-8'))
CHIPS = TAX['chips']
KINDS = {k['key']: k for k in TAX['kinds']}
PLAN_BY_SLUG = {p['slug']: p for p in PLAN}
TRANSLATED = set()

FONT_LINK = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
             '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
             '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Source+Serif+4:opsz,wght@8..60,400;8..60,600;8..60,700&display=swap" rel="stylesheet">')

COMMON_HEAD = ('<meta charset="utf-8">'
               '<meta name="viewport" content="width=device-width,initial-scale=1">'
               '<meta name="theme-color" content="#12263A">'
               '<link rel="icon" href="/icon-192.png" type="image/png">'
               '<link rel="apple-touch-icon" href="/icon-192.png">'
               + FONT_LINK +
               '<link rel="stylesheet" href="/fonts.css">'
               '<link rel="stylesheet" href="/assets/mobile-fixes-v2.css?v=cc2cd0c6">')

EN_CSS = '<link rel="stylesheet" href="/en/en.css?v=1">'


def arabic_css(relpath):
    """Design CSS lifted from the matching Arabic page: its stylesheet links and
    inline <style> blocks in the same order, so an English page is built on the
    identical design system. Nothing here changes the Arabic page."""
    p = os.path.join(ROOT, relpath)
    s = open(p, encoding='utf-8').read()
    head = s[:s.find('</head>')]
    # links live in <head>; the card/detail refinements sit in <style> blocks near the
    # end of <body>, so collect both and keep document order
    parts = re.findall(r'<link rel="stylesheet"[^>]*>|<style[^>]*>.*?</style>', s, re.S)
    out = []
    for part in parts:
        if part.startswith('<link'):
            # fonts.css and mobile-fixes are already in COMMON_HEAD; do not link them twice
            if re.search(r'href="[^"]*(fonts\.css|mobile-fixes-v2\.css)', part):
                continue
            # the Arabic pages use paths relative to the repo root; /en/ needs them absolute
            part = re.sub(r'href="(?!https?:|/)([^"]+)"', r'href="/\1"', part)
        out.append(part)
    return ''.join(out)

SCRIPTS = ('<script defer src="/assets/mobile-menu.js?v=b29f2811"></script>'
           '<script defer src="/assets/wa-float.js?v=cb581848"></script>'
           '<script defer src="/en/en.js?v=1"></script>')

WA_FLOAT = ('<a class="wafloat" href="https://wa.me/201094475294" aria-label="Contact us on WhatsApp" '
            'title="Contact us on WhatsApp"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15L2 22l5.2-1.4A10 10 0 1 0 12 2zm5.5 12.4c-.3-.2-1.7-.9-2-1s-.5-.1-.7.2-.8 1-.9 1.2-.3.2-.6.1a7.9 7.9 0 0 1-2.3-1.4 8.6 8.6 0 0 1-1.6-2c-.2-.3 0-.5.1-.6l.5-.6.3-.5v-.5l-.9-2.1c-.2-.5-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4a3.1 3.1 0 0 0-1 2.3 5.4 5.4 0 0 0 1.1 2.9 12 12 0 0 0 4.6 4.1 15 15 0 0 0 1.5.6 3.7 3.7 0 0 0 1.7.1 2.8 2.8 0 0 0 1.8-1.3 2.2 2.2 0 0 0 .2-1.3c-.1-.1-.3-.2-.6-.3z"/></svg></a>')

MENU_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 6h18M3 12h18M3 18h18"/></svg>'

DISCLAIMER_NOTE = ('This site offers ready-to-use templates and general educational content. '
                   'It is not legal advice or a legal opinion on any particular matter.')


def esc(t):
    return html.escape(str(t), quote=True)


def q(s):
    return urllib.parse.quote_plus(s)


def header(ar_href):
    return ('<header class="top"><div class="wrap bar">'
            '<button class="menu-btn" type="button" aria-label="Menu" aria-expanded="false" aria-controls="sitenav">' + MENU_SVG + '</button>'
            '<a class="logo" href="/en/"><i>&#167;</i><span class="bn"><b>Arabic Contracts</b><small>Contract templates store</small></span></a>'
            '<nav class="nav" id="sitenav">'
            '<a href="/en/catalog.html">Templates</a>'
            '<a href="/en/all-templates.html">A&ndash;Z list</a>'
            '<a href="/en/#how">How it works</a>'
            '<a href="/en/#custom">Custom drafting</a>'
            '<a href="/en/about/">About</a>'
            '<a class="langsw" href="' + ar_href + '" hreflang="ar" lang="ar">العربية</a>'
            '</nav></div></header>')


def footer():
    return ('<footer><p class="legal-note">' + DISCLAIMER_NOTE + '</p>'
            '<div class="wrap">'
            '<p>&copy; 2026 Arabic Contracts. All rights reserved.</p>'
            '<p>Support: <a href="https://wa.me/201094475294" rel="noopener" aria-label="Contact us on WhatsApp">WhatsApp</a></p>'
            '<p>Follow on X: <a href="https://x.com/1contractstore" rel="noopener">x.com/1contractstore</a></p>'
            '<p><a href="/en/about/">About</a> &middot; <a href="/en/contact/">Contact</a> &middot; '
            '<a href="/en/disclaimer/">Disclaimer</a> &middot; <a href="/en/terms/">Terms</a> &middot; '
            '<a href="/en/privacy/">Privacy</a> &middot; <a href="/en/cookies/">Cookies</a> &middot; '
            '<a href="/en/refund/">Refund policy</a> &middot; <a href="/en/all-templates.html">All templates A&ndash;Z</a> &middot; '
            '<a href="https://arabiccontracts.com/">Arabic store</a></p>'
            '</div></footer>' + WA_FLOAT)


def load_content():
    out = {}
    for f in sorted(glob.glob(os.path.join(EN, 'src', '*.json'))):
        d = json.load(open(f, encoding='utf-8'))
        out[d['slug']] = d
    return out


def toc_of(d):
    items = []
    n = 0
    title = (d.get('title') or '').strip().lower()
    for b in d['blocks']:
        h = b.get('h')
        if not h:
            continue
        h = h.strip()
        if h.lower() == title:
            # the document title is not a clause; counting it shifted every number by one
            continue
        if h.lower().startswith('clause'):
            n += 1
            items.append((n, h))
    return items


def clause_summary(d, limit=6):
    names = []
    for _, h in toc_of(d):
        name = re.sub(r'^Clause\s+\S+\s*[-\u2013\u2014:]\s*', '', h)
        if name and name.lower() != 'preamble':
            names.append(name)
    return names[:limit]


def card_desc(d):
    # same shape as the Arabic cards: the title, then what the reader gets
    return ('%s. The full text is on the page, ready to copy and edit with your own details.'
            % d['title'])


def blocks_html(d):
    out = ['<div id="contract-fulltext" dir="ltr">', '<h2>%s</h2>' % esc(d['title'])]
    n = 0
    for b in d['blocks']:
        if 'h' in b:
            h = str(b['h']).strip()
            if h.lower() == str(d['title']).strip().lower():
                # the sheet already carries the document title above
                continue
            if h.lower().startswith('clause'):
                n += 1
                out.append('<div class="art" id="clause-%d"><h3>%s</h3></div>' % (n, esc(h)))
            else:
                out.append('<div class="art"><h3>%s</h3></div>' % esc(h))
        elif 'table' in b:
            rows = b['table']
            if not rows:
                continue
            cols = max(len(r) for r in rows)
            head, body = rows[0], rows[1:]
            t = ['<div class="ft-scroll"><table class="ft-table" dir="ltr">']
            nonempty = [c for c in head if str(c).strip()]
            if len(nonempty) == 1 and len(head) > 1:
                t.append('<thead><tr><th colspan="%d">%s</th></tr></thead>' % (cols, esc(nonempty[0])))
            else:
                t.append('<thead><tr>' + ''.join('<th>%s</th>' % esc(c) for c in head) + '</tr></thead>')
            if body:
                t.append('<tbody>')
                for r in body:
                    cells = list(r) + [''] * (cols - len(r))
                    t.append('<tr>' + ''.join('<td>%s</td>' % esc(c) for c in cells) + '</tr>')
                t.append('</tbody>')
            t.append('</table></div><p class="ft-hint">Swipe the table sideways to see the other columns</p>')
            out.append(''.join(t))
        elif 'p' in b:
            out.append('<p>%s</p>' % esc(b['p']))
    out.append('</div>')
    return '\n'.join(out)


def default_faq(d):
    names = clause_summary(d, 8)
    return [
        ('What does the template cover?',
         'The template has %d clauses, covering %s.' % (len(toc_of(d)), ', '.join(n.lower() for n in names))),
        ('Is the full text on this page?', 'Yes. The complete text is on this page, ready to copy with your own details filled in.'),
        ('Is it free?', 'Yes. Every template on this site is free, with no payment and no account.'),
        ('Is this legal advice?', 'No. The templates are for guidance and do not replace advice from a lawyer on your facts.'),
    ]


def product_page(d):
    slug = d['slug']
    plan = PLAN_BY_SLUG.get(slug, {})
    kind = d.get('kind', plan.get('kind', 'contract'))
    kind_label = KINDS.get(kind, KINDS['contract'])['en']
    title = d['title']
    desc = d.get('meta_description') or card_desc(d)
    en_url = '%s/en/%s.html' % (BASE, slug)
    ar_url = '%s/%s.html' % (BASE, slug)
    lede = d.get('lede') or ('%s. The full text is on this page for reading and reference. It is not legal advice.' % title)
    toc = toc_of(d)
    def toc_label(h):
        # the badge already shows the clause number
        return re.sub(r'^Clause\s+\S+\s*[-\u2013\u2014:]\s*', '', h)
    toc_html = ''.join(('<li><a href="#clause-%d">%s</a></li>' % (n, esc(toc_label(h)))) if n else ('<li><a href="#preamble">%s</a></li>' % esc(toc_label(h))) for n, h in toc)
    wa_share = 'https://wa.me/?text=' + q('%s \u2014 %s' % (title, en_url))
    faq = d.get('faq') or default_faq(d)
    faq_html = ''.join('<details><summary>%s</summary><p>%s</p></details>' % (esc(a), esc(b)) for a, b in faq)
    rel = [r for r in (d.get('related') or []) if r['slug'] in TRANSLATED]
    rel_html = ''.join('<li><a href="/en/%s.html">%s</a></li>' % (r['slug'], esc(r['title'])) for r in rel)
    if not rel_html:
        rel_html = '<li><a href="/en/catalog.html">Every template available in English</a></li>'
    jsonld = json.dumps([{
        "@context": "https://schema.org", "@type": "Article",
        "headline": title, "description": desc, "inLanguage": "en", "url": en_url,
        "isPartOf": {"@type": "WebSite", "name": "Arabic Contracts", "url": BASE + "/en/"},
        "publisher": {"@type": "Organization", "name": "Arabic Contracts", "url": BASE + "/en/"}
    }, {
        "@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": a, "acceptedAnswer": {"@type": "Answer", "text": b}} for a, b in faq]
    }], ensure_ascii=False)

    head = ('<!doctype html><html lang="en" dir="ltr"><head>' + COMMON_HEAD +
            '<title>%s | free contract template | Arabic Contracts</title>' % esc(title) +
            '<meta name="description" content="%s">' % esc(desc) +
            '<link rel="canonical" href="%s">' % en_url +
            '<link rel="alternate" hreflang="en" href="%s">' % en_url +
            '<link rel="alternate" hreflang="ar" href="%s">' % ar_url +
            '<link rel="alternate" hreflang="x-default" href="%s">' % ar_url +
            '<meta property="og:title" content="%s">' % esc(title) +
            '<meta property="og:description" content="%s">' % esc(desc) +
            '<meta property="og:type" content="article">' +
            '<meta property="og:url" content="%s">' % en_url +
            '<meta property="og:locale" content="en_US">' +
            '<meta name="twitter:card" content="summary">' +
            arabic_css(d['slug'] + '.html') + EN_CSS +
            '<script type="application/ld+json">%s</script>' % jsonld +
            '</head><body>')

    b = ['<a class="skip" href="#main">Skip to content</a>', header(ar_url)]
    b.append('<main class="wrap" id="main">')
    b.append('<div class="crumbs"><a href="/en/" class="muted">Store</a> <span>/</span> <a href="/en/catalog.html" class="muted">Templates</a> <span>/</span> %s</div>' % esc(title))
    b.append('<div class="hero"><div>')
    b.append('<h1>%s</h1>' % esc(title))
    b.append('<div class="ac-actions" role="group" aria-label="Template tools">'
             '<button type="button" class="ac-btn ac-btn--primary ac-btn--sm" data-copy-text="1">Copy the text</button>'
             '<a class="ac-btn ac-btn--secondary ac-btn--sm" href="%s" target="_blank" rel="noopener">Share on WhatsApp</a>'
             '<button type="button" class="ac-btn ac-btn--secondary ac-btn--sm" data-print="1">Print</button>'
             '<a class="ac-btn ac-btn--ghost ac-btn--sm" href="/en/catalog.html">Back to the list</a></div>' % esc(wa_share))
    b.append('<span class="kind k-%s">%s</span>' % (kind, esc(kind_label)))
    b.append('<p class="lede">%s</p>' % esc(lede))
    b.append('<p class="b7-free">Free, with no account and no email. The full text is on this page and editable with your own details.</p>')
    b.append('<p class="license">This template is for personal use only. Selling it, copying it or republishing it in any form is not allowed. All rights reserved. arabiccontracts.com</p>')
    b.append('<p class="trust-line">Drafted to clear English drafting standards, and editable before use.</p>')
    b.append('<p class="assure">The full text of the contract is published on this page. Templates are for guidance and are not legal advice.</p>')
    b.append('</div><section><h2>Contract clauses</h2><ul class="clauses">%s</ul></section></div>' % toc_html)
    b.append('<div class="note"><p style="margin:6px 0 0">Templates are for guidance and are not legal advice. For a contract drafted on your own facts: <a href="/en/#custom">custom drafting</a>.</p></div>')
    b.append('<p class="copy-note">Full text on the page, ready to copy and edit with your own details.</p>')
    b.append('<section id="review-proof"><h2 style="margin:0 0 8px">Editorial review</h2><p style="margin:0">This agreement was reviewed for language and drafting before publication, its clauses were corrected against the review notes, and it was then reviewed again and approved. The text published here is the approved text itself.</p></section>')
    b.append(blocks_html(d))
    b.append('<section id="seo-depth"><h2>When to use it</h2><p>%s</p><h2>Common mistakes</h2><p>%s</p><h2>Related templates</h2><ul>%s</ul></section>'
             % (esc(d.get('when', '')), esc(d.get('mistakes', '')), rel_html))
    b.append('<div class="share wrap"><b>Share this page:</b>'
             '<a href="%s" target="_blank" rel="noopener">WhatsApp</a>'
             '<a href="https://t.me/share/url?url=%s" target="_blank" rel="noopener">Telegram</a>'
             '<a href="https://twitter.com/intent/tweet?url=%s" target="_blank" rel="noopener">X</a>'
             '<a href="https://www.facebook.com/sharer/sharer.php?u=%s" target="_blank" rel="noopener">Facebook</a>'
             '<a href="https://www.linkedin.com/sharing/share-offsite/?url=%s" target="_blank" rel="noopener">LinkedIn</a>'
             '</div>' % (esc(wa_share), q(en_url), q(en_url), q(en_url), q(en_url)))
    b.append('<div class="ad-slot" data-slot="page-bottom"></div>')
    b.append('<section><h2>Frequently asked questions</h2>%s</section>' % faq_html)
    b.append('</main>')
    b.append(footer())
    b.append(SCRIPTS)
    b.append('</body></html>')
    return head + '\n'.join(b)


def card_html(d):
    plan = PLAN_BY_SLUG.get(d['slug'], {})
    cat_key = d.get('cat') or plan.get('cat', 'other')
    cat_en = next((c['en'] for c in CHIPS if c['key'] == cat_key), 'Other Forms')
    kind = d.get('kind', plan.get('kind', 'contract'))
    kind_en = KINDS.get(kind, KINDS['contract'])['en']
    return ('<article class="card" data-kind="%s" data-i="%s" data-cat="%s" data-syn="%s" data-s="%s">'
            '<span class="tag">%s</span><h3>%s</h3><span class="kind k-%s">%s</span><p class="cd">%s</p>'
            '<div class="row"><a class="dlink" href="/en/%s.html">Read the full text &rarr;</a></div></article>'
            % (kind, d['slug'], cat_key, esc(d['title']), esc(card_desc(d)), esc(cat_en), esc(d['title']),
               kind, esc(kind_en), esc(card_desc(d)), d['slug']))


def chips_html(items, extra_kind=True):
    counts = {}
    for d in items:
        k = d.get('cat') or PLAN_BY_SLUG.get(d['slug'], {}).get('cat', 'other')
        counts[k] = counts.get(k, 0) + 1
    out = ['<div class="chips"><button class="chip on" data-c="all">All (%d)</button>' % len(items)]
    if extra_kind:
        ncon = sum(1 for d in items if d.get('kind', 'contract') == 'contract')
        out.append('<button class="chip" data-kind="contract">Contracts (%d)</button>' % ncon)
    for c in CHIPS:
        if c['key'] == 'all':
            continue
        n = counts.get(c['key'], 0)
        if n:
            out.append('<button class="chip" data-c="%s">%s (%d)</button>' % (c['key'], esc(c['en']), n))
    out.append('</div>')
    return ''.join(out)


def home_page(items):
    popular = [PLAN_BY_SLUG[p['slug']] for p in PLAN[:8] if p['slug'] in TRANSLATED]
    pop_html = ''.join('<li><a href="/en/%s.html">%s</a></li>' % (p['slug'], esc(p['title_en'])) for p in popular)
    planned = [p for p in PLAN if p['slug'] not in TRANSLATED]
    planned_html = ''.join('<li>%s</li>' % esc(p['title_en']) for p in planned[:24])
    n = len(items)
    jsonld = json.dumps([{
        "@context": "https://schema.org", "@type": "WebSite", "name": "Arabic Contracts",
        "url": BASE + "/en/", "inLanguage": "en",
        "potentialAction": {"@type": "SearchAction", "target": BASE + "/en/catalog.html?q={q}", "query-input": "required name=q"}
    }, {"@context": "https://schema.org", "@type": "Organization", "name": "Arabic Contracts",
        "url": BASE + "/en/", "sameAs": ["https://www.contract-attorney.net/"]}], ensure_ascii=False)

    head = ('<!doctype html><html lang="en" dir="ltr"><head>' + COMMON_HEAD +
            '<title>Contract templates you can edit and use today | Arabic Contracts</title>'
            '<meta name="description" content="English contract templates, free, with the full text on every page. Contracts, agreements and forms, drafted and reviewed, ready to edit with your own details.">'
            '<link rel="canonical" href="%s/en/">' % BASE +
            '<link rel="alternate" hreflang="en" href="%s/en/">' % BASE +
            '<link rel="alternate" hreflang="ar" href="%s/">' % BASE +
            '<link rel="alternate" hreflang="x-default" href="%s/">' % BASE +
            '<meta property="og:title" content="Contract templates you can edit and use today">'
            '<meta property="og:description" content="English contract templates, free, with the full text on every page.">'
            '<meta property="og:type" content="website"><meta property="og:url" content="%s/en/">' % BASE +
            '<meta property="og:locale" content="en_US"><meta name="twitter:card" content="summary">' +
            arabic_css('index.html') + EN_CSS +
            '<script type="application/ld+json">%s</script></head><body>' % jsonld)

    b = ['<a class="skip" href="#main">Skip to content</a>', header(BASE + '/')]
    b.append('<div class="wrap" id="topsearch"><div class="search"><input id="q" type="search" placeholder="Search templates&hellip;" aria-label="Search templates"></div></div>')
    b.append('<section class="hero2">'
             '<svg class="scales2" viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M32 8v44"/><path d="M22 56h20"/><path d="M10 16h44"/><circle cx="32" cy="12" r="2.6"/><path d="M10 16l-6.5 17h13z"/><path d="M3.5 33a6.5 6.5 0 0 0 13 0"/><path d="M54 16l-6.5 17h13z"/><path d="M47.5 33a6.5 6.5 0 0 0 13 0"/></svg>'
             '<p class="kick2">Contract templates store</p><h1>Contract templates you can edit and use today</h1>'
             '<p class="lead2">Templates written with care and reviewed. The full text of every contract is on its page, ready to edit with your own details.</p>'
             '<a class="cta2" href="/en/catalog.html">Browse the templates</a>'
             '<p class="freebanner goldnote">Every contract and form on this site is completely free right now. There is no payment and no checkout.</p>'
             '<p class="trust2">&#10003; The full text on the contract page, editable with your own details, free and with no account.</p>'
             '<div class="hchips"><span>New templates</span><span>Free</span><span>Full text on the page</span></div></section>')
    b.append('<section id="collections" class="egy-forms" style="max-width:56rem;margin:24px auto;padding:0 16px;color:#12263A">'
             '<h2>Two ways into the store</h2><p>Browse by category, or take the alphabetical list of everything available in English.</p>'
             '<a class="cta2" href="/en/catalog.html">Browse the catalogue &rarr;</a> <a class="cta2" href="/en/all-templates.html">A&ndash;Z list &rarr;</a></section>')
    b.append('<div class="allmodels"><a class="cta2" href="/en/catalog.html">See all templates</a></div>')
    b.append(chips_html(items, extra_kind=False))
    b.append('<p id="homecount" class="catdesc" aria-live="polite"></p>')
    b.append('<div class="grid" id="grid">%s</div>' % ''.join(card_html(d) for d in items))
    b.append('<section class="sec2" id="how"><p class="kick">Four steps</p><h2>From the page to a signed contract</h2>'
             '<ol class="steps2"><li><span class="st2">Choose your template</span><p>Pick the contract that matches the deal you are making.</p></li>'
             '<li><span class="st2">Read it</span><p>The full text is on the page. No email and no account.</p></li>'
             '<li><span class="st2">Fill in your details</span><p>Copy the text and replace the blanks with your own terms.</p></li>'
             '<li><span class="st2">Review before signing</span><p>Check it against the law that applies to you. A template is a starting point, not legal advice.</p></li></ol></section>')
    b.append('<div class="stats2"><div class="stat2"><b>%d</b><span>templates in English</span></div>'
             '<div class="stat2"><b>1000</b><span>templates in the Arabic catalogue</span></div>'
             '<div class="stat2"><b>Full text</b><span>on every template page</span></div>'
             '<div class="stat2"><b>+20</b><span>years of contract practice</span></div></div>' % n)
    b.append('<section class="cust2" id="custom"><p class="kick">Separate service</p><h2>A contract written for your own case</h2>'
             '<p class="cmp">The ready templates are general and you edit them yourself. <b>Custom drafting</b> is a new contract written for your facts from the ground up: you receive it and review it first.</p>'
             '<p class="cmp">The templates are free. Custom drafting is a separate paid service.</p>'
             '<div class="cgrid"><div class="cc"><h3>Custom contract drafting</h3><div class="pr">On request <small>one contract</small></div>'
             '<ul><li>We draft the contract from scratch on your facts.</li><li>You receive it and review it before you use it.</li><li>Nothing is delivered without your review and acceptance.</li></ul>'
             '<a class="cb2" href="https://wa.me/201094475294?text=Hello%2C%20I%20would%20like%20a%20custom%20contract." rel="noopener">Request your contract</a></div>'
             '<div class="cc"><h3>Review of a contract you have</h3><div class="pr">On request <small>one contract</small></div>'
             '<ul><li>Send the contract you already have.</li><li>A lawyer examines it and sends you the weak points.</li><li>You pay after you receive the notes and accept them.</li></ul>'
             '<a class="cb2" href="https://wa.me/201094475294?text=Hello%2C%20I%20would%20like%20a%20contract%20review." rel="noopener">Request a review</a></div></div></section>')
    b.append('<main id="main" class="wrap"><h2 id="catalog">Contract templates available in English</h2>'
             '<nav class="popular" aria-label="Most requested"><h2>Most requested</h2><ul>%s</ul></nav>' % pop_html)
    if planned_html:
        b.append('<h2 id="next">Being added next</h2><p>These templates are in the Arabic store and are being translated in daily batches.</p>'
                 '<ul class="nextlist">%s</ul>' % planned_html)
    b.append('<h2 id="faq">Questions</h2>'
             '<details><summary>Is the store really free?</summary><p>Yes. Every template is free and there is no payment step anywhere.</p></details>'
             '<details><summary>Do I need an account?</summary><p>No. There is no sign-up and no email to give. The full text is on each page.</p></details>'
             '<details><summary>Are the templates legal advice?</summary><p>No. They are general templates for guidance. They do not take account of your facts or of the law that applies to you, so read them, change what needs changing and have a lawyer look at the result before you sign.</p></details>'
             '<details><summary>Which law do they assume?</summary><p>None in particular. The governing-law clause is left blank for the parties to fill in, and the dispute clause leaves the deciding body to be named.</p></details>'
             '<details><summary>Why are there fewer templates in English?</summary><p>The Arabic store has 1000 templates. English versions are added in batches, and the page for each one carries its full text.</p></details></main>')
    b.append(footer())
    b.append(SCRIPTS)
    b.append(HOME_JS)
    b.append('</body></html>')
    return head + '\n'.join(b)


HOME_JS = """<script>(function(){
var g=document.getElementById('grid');if(!g)return;
var cards=[].slice.call(g.querySelectorAll('.card'));
var q=document.getElementById('q'),cnt=document.getElementById('homecount'),
    chips=[].slice.call(document.querySelectorAll('.chip[data-c]'));
var cur='all';
chips.forEach(function(b){var k=b.getAttribute('data-c'),n=0;
cards.forEach(function(c){if(k==='all'||c.getAttribute('data-cat')===k)n++;});
var label=(k==='all'?'All':b.textContent.replace(/\\s*\\(\\d+\\)$/,''));
b.textContent=label+' ('+n+')';});
function apply(){var term=(q&&q.value||'').trim().toLowerCase(),vis=0;
cards.forEach(function(c){var ok=(cur==='all'||c.getAttribute('data-cat')===cur);
if(ok&&term){var hay=((c.getAttribute('data-syn')||'')+' '+(c.getAttribute('data-s')||'')).toLowerCase();ok=hay.indexOf(term)>-1;}
c.hidden=!ok;if(ok)vis++;});
if(cnt)cnt.textContent=vis+' template'+(vis===1?'':'s')+(cur==='all'?'':' in this category');}
chips.forEach(function(b){b.addEventListener('click',function(){
chips.forEach(function(x){x.classList.remove('on')});b.classList.add('on');cur=b.getAttribute('data-c');apply();});});
if(q)q.addEventListener('input',apply);
apply();})();</script>"""


def catalog_page(items):
    n = len(items)
    popular = [PLAN_BY_SLUG[p['slug']] for p in PLAN[:8] if p['slug'] in TRANSLATED]
    pop_html = ''.join('<li><a href="/en/%s.html">%s</a></li>' % (p['slug'], esc(p['title_en'])) for p in popular)
    head = ('<!doctype html><html lang="en" dir="ltr"><head>' + COMMON_HEAD +
            '<title>All contract templates in English | Arabic Contracts</title>'
            '<meta name="description" content="Every template available in English, sorted by category, with the full text of each one on its page. Free, with no account.">'
            '<link rel="canonical" href="%s/en/catalog.html">' % BASE +
            '<link rel="alternate" hreflang="en" href="%s/en/catalog.html">' % BASE +
            '<link rel="alternate" hreflang="ar" href="%s/catalog.html">' % BASE +
            '<link rel="alternate" hreflang="x-default" href="%s/catalog.html">' % BASE +
            '<meta property="og:title" content="All contract templates in English">'
            '<meta property="og:type" content="website"><meta property="og:url" content="%s/en/catalog.html">' % BASE +
            '<meta property="og:locale" content="en_US"><meta name="twitter:card" content="summary">' +
            arabic_css('catalog.html') + EN_CSS + '</head><body>')
    b = ['<a class="skip" href="#main">Skip to content</a>', header(BASE + '/catalog.html')]
    b.append('<section id="cathead"><div class="wrap"><nav class="crumbs"><a href="/en/">Store</a> <span>/</span> All templates</nav>'
             '<h1>All templates <span id="catcount" class="catcount">(%d)</span></h1>' % n +
             '<p class="catsub">The full text of every template is on its page, ready to read and edit with your own details, free and with no account.</p>'
             '<div class="search"><input id="q" type="search" placeholder="Search templates&hellip;" aria-label="Search templates"></div></div></section>')
    b.append('<main id="main" class="wrap"><h2 id="catalog">Contracts, agreements and forms available in English</h2>'
             '<nav class="popular" aria-label="Most requested"><h2>Most requested</h2><ul>%s</ul></nav>' % pop_html)
    b.append(chips_html(items, extra_kind=True))
    b.append('<p id="catdesc" class="catdesc" aria-live="polite"></p>')
    b.append('<div class="grid" id="grid">%s</div>' % ''.join(card_html(d) for d in items))
    b.append('<p id="shown" class="morenote"></p><p><button class="chip" id="more" type="button" hidden>Show more</button></p>')
    b.append('</main>')
    b.append(footer())
    b.append(SCRIPTS)
    b.append(CATALOG_JS)
    b.append('</body></html>')
    return head + '\n'.join(b)


CATALOG_JS = """<script>(function(){
var g=document.getElementById('grid');if(!g)return;
var cards=[].slice.call(g.querySelectorAll('.card'));
var q=document.getElementById('q'),desc=document.getElementById('catdesc'),
    cnt=document.getElementById('catcount'),more=document.getElementById('more'),
    shown=document.getElementById('shown'),
    chips=[].slice.call(document.querySelectorAll('.chip[data-c]')),
    kindChip=document.querySelector('.chip[data-kind]');
var cur='all',curKind='',STEP=48,limit=STEP;
if(cnt)cnt.textContent='('+cards.length+')';
chips.forEach(function(b){var k=b.getAttribute('data-c');var n=0;
cards.forEach(function(c){if(k==='all'||c.getAttribute('data-cat')===k)n++;});
var label=(k==='all'?'All':b.textContent.replace(/\\s*\\(\\d+\\)$/,''));
b.textContent=label+' ('+n+')';});
if(kindChip){var kn=cards.filter(function(c){return c.getAttribute('data-kind')==='contract'}).length;
kindChip.textContent='Contracts ('+kn+')';}
function apply(){
var term=(q&&q.value||'').trim().toLowerCase(),vis=0,shownN=0;
cards.forEach(function(c){
  var ok=(cur==='all'||c.getAttribute('data-cat')===cur);
  if(ok&&curKind){ok=c.getAttribute('data-kind')===curKind;}
  if(ok&&term){var hay=((c.getAttribute('data-syn')||'')+' '+(c.getAttribute('data-s')||'')).toLowerCase();ok=hay.indexOf(term)>-1;}
  if(ok){vis++;if(shownN<limit){c.hidden=false;shownN++;}else{c.hidden=true;}}
  else{c.hidden=true;}
});
var on=document.querySelector('.chip.on');
var label=curKind?'Contracts':(cur==='all'?'All templates':(on?on.textContent.replace(/\\s*\\(\\d+\\)$/,''):''));
if(desc){desc.textContent=label+': '+vis+(vis===1?' template':' templates');desc.hidden=(cur==='all'&&!curKind&&!(q&&q.value));}
if(more){more.hidden=shownN>=vis;more.textContent='Show more ('+(vis-shownN)+' left)';}
if(shown)shown.textContent=shownN&&vis?'Showing '+shownN+' of '+vis:'';
}
chips.forEach(function(b){b.addEventListener('click',function(){
chips.forEach(function(x){x.classList.remove('on')});b.classList.add('on');cur=b.getAttribute('data-c');
if(cur==='all'&&kindChip){kindChip.classList.remove('on');curKind='';}
limit=STEP;apply();});});
if(kindChip){kindChip.addEventListener('click',function(){
var on=kindChip.classList.toggle('on');
if(on){chips.forEach(function(x){x.classList.remove('on')});var all=chips.filter(function(x){return x.getAttribute('data-c')==='all'})[0];if(all)all.classList.add('on');cur='all';}
curKind=on?'contract':'';limit=STEP;apply();});}
if(q)q.addEventListener('input',function(){limit=STEP;apply();});
if(more)more.addEventListener('click',function(){limit+=STEP;apply();});
apply();
try{var qp=new URLSearchParams(location.search).get('q');if(qp&&q){q.value=qp;limit=cards.length;apply();}}catch(e){}
})();</script>"""


def all_templates_page(items):
    groups = {}
    for d in items:
        groups.setdefault(d['title'][0].upper(), []).append(d)
    body = []
    for letter in sorted(groups):
        body.append('<h2>%s</h2><ul class="azlist">%s</ul>' % (letter, ''.join(
            '<li><a href="/en/%s.html">%s</a></li>' % (d['slug'], esc(d['title'])) for d in sorted(groups[letter], key=lambda x: x['title']))))
    head = ('<!doctype html><html lang="en" dir="ltr"><head>' + COMMON_HEAD +
            '<title>Every template A to Z | Arabic Contracts</title>'
            '<meta name="description" content="Alphabetical list of every contract template available in English, each with its full text on its page.">'
            '<link rel="canonical" href="%s/en/all-templates.html">' % BASE +
            '<link rel="alternate" hreflang="en" href="%s/en/all-templates.html">' % BASE +
            '<link rel="alternate" hreflang="ar" href="%s/all-templates.html">' % BASE +
            '<link rel="alternate" hreflang="x-default" href="%s/all-templates.html">' % BASE +
            arabic_css('all-templates.html') + EN_CSS + '</head><body>')
    b = ['<a class="skip" href="#main">Skip to content</a>', header(BASE + '/all-templates.html')]
    b.append('<main id="main" class="wrap"><nav class="crumbs"><a href="/en/">Store</a> <span>/</span> All templates A&ndash;Z</nav>'
             '<h1>Every template, A to Z</h1><p class="catsub">%d templates in English. Each one has its full text on its page.</p>%s</main>' % (len(items), ''.join(body)))
    b.append(footer())
    b.append(SCRIPTS)
    b.append('</body></html>')
    return head + '\n'.join(b)


def sitemap(items):
    rows = []
    def add(loc, en, ar):
        rows.append('<url><loc>%s</loc><lastmod>%s</lastmod>'
                    '<xhtml:link rel="alternate" hreflang="en" href="%s"/>'
                    '<xhtml:link rel="alternate" hreflang="ar" href="%s"/>'
                    '<xhtml:link rel="alternate" hreflang="x-default" href="%s"/></url>' % (loc, TODAY, en, ar, ar))
    add(BASE + '/en/', BASE + '/en/', BASE + '/')
    add(BASE + '/en/catalog.html', BASE + '/en/catalog.html', BASE + '/catalog.html')
    add(BASE + '/en/all-templates.html', BASE + '/en/all-templates.html', BASE + '/all-templates.html')
    for d in items:
        add('%s/en/%s.html' % (BASE, d['slug']), '%s/en/%s.html' % (BASE, d['slug']), '%s/%s.html' % (BASE, d['slug']))
    for page in ('about', 'contact', 'privacy', 'terms', 'disclaimer', 'cookies', 'refund'):
        add('%s/en/%s/' % (BASE, page), '%s/en/%s/' % (BASE, page), '%s/%s/' % (BASE, page))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + '\n'.join(rows) + '\n</urlset>\n')


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)
    print('wrote', os.path.relpath(path, ROOT), len(text), 'bytes')


def main():
    global TRANSLATED
    content = load_content()
    TRANSLATED = set(content)
    order = [p['slug'] for p in PLAN]
    items = [content[s] for s in order if s in content]
    missing = [s for s in order if s not in content]
    print('translated:', len(items), 'planned:', len(order), 'still to translate:', len(missing))
    write(os.path.join(EN, 'index.html'), home_page(items))
    write(os.path.join(EN, 'catalog.html'), catalog_page(items))
    write(os.path.join(EN, 'all-templates.html'), all_templates_page(items))
    for d in items:
        write(os.path.join(EN, d['slug'] + '.html'), product_page(d))
    write(os.path.join(EN, 'sitemap.xml'), sitemap(items))
    if '--hreflang' in sys.argv:
        patch_hreflang(items)


def patch_hreflang(items):
    for d in items:
        p = os.path.join(ROOT, d['slug'] + '.html')
        if not os.path.exists(p):
            print('no Arabic page for', d['slug'])
            continue
        s = open(p, encoding='utf-8').read()
        en_url = '%s/en/%s.html' % (BASE, d['slug'])
        ar_url = '%s/%s.html' % (BASE, d['slug'])
        tag = ('<link rel="alternate" hreflang="en" href="%s">'
               '<link rel="alternate" hreflang="ar" href="%s">'
               '<link rel="alternate" hreflang="x-default" href="%s">' % (en_url, ar_url, ar_url))
        s2 = re.sub(r'<link rel="alternate" hreflang="(?:en|ar|x-default)" href="[^"]*">\s*', '', s)
        s2 = s2.replace('</head>', tag + '</head>', 1)
        if s2 != s:
            open(p, 'w', encoding='utf-8').write(s2)
            print('hreflang ->', d['slug'])


if __name__ == '__main__':
    main()
