#!/usr/bin/env python3
"""Rebuild the English information pages under /en/ on the same chrome as the
rest of the English store. Pages that already carry English text (privacy,
terms, disclaimer, cookies, refund) keep their wording; only the frame around
it is rebuilt. about/ and contact/ are written here in English."""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_en_store as B

BASE = B.BASE
EN = B.EN

PAGES = [
    ('privacy', 'Privacy Policy', '/privacy/', 'How the site handles personal data: what is collected, why, how long it is kept and how to ask about it.'),
    ('terms', 'Terms of Use', '/terms/', 'Terms for using the templates: what they are, what you may do with them, intellectual property, and how complaints are handled.'),
    ('disclaimer', 'Disclaimer', '/disclaimer/', 'The templates are general guidance and not legal advice, and no lawyer and client relationship is created.'),
    ('cookies', 'Cookie Notice', '/cookies/', 'Which cookies and measurement tools the site uses, what they do, and how to refuse them.'),
    ('refund', 'Refund and Delivery Policy', '/refund/', 'How the templates are delivered, and what to do if a page or file is not what it should be.'),
]


def extract_main(path):
    s = open(path, encoding='utf-8').read()
    m = re.search(r'<main[^>]*>(.*?)</main>', s, re.S)
    return (m.group(1) if m else '').strip()


def frame(slug, title, ar_path, desc, inner):
    en_url = '%s/en/%s/' % (BASE, slug)
    ar_url = '%s%s' % (BASE, ar_path)
    head = ('<!doctype html><html lang="en" dir="ltr"><head>' + B.COMMON_HEAD +
            '<title>%s | Arabic Contracts</title>' % B.esc(title) +
            '<meta name="description" content="%s">' % B.esc(desc) +
            '<link rel="canonical" href="%s">' % en_url +
            '<link rel="alternate" hreflang="en" href="%s">' % en_url +
            '<link rel="alternate" hreflang="ar" href="%s">' % ar_url +
            '<link rel="alternate" hreflang="x-default" href="%s">' % ar_url +
            '<meta property="og:title" content="%s">' % B.esc(title) +
            '<meta property="og:description" content="%s">' % B.esc(desc) +
            '<meta property="og:type" content="website"><meta property="og:url" content="%s">' % en_url +
            '<meta property="og:locale" content="en_US">' +
            B.arabic_css(ar_path.strip('/') + '/index.html') + B.EN_CSS +
            '</head><body>')
    body = ['<a class="skip" href="#main">Skip to content</a>', B.header(ar_url),
            '<main id="main" class="wrap">' + inner + '</main>',
            B.footer(), B.SCRIPTS, '</body></html>']
    return head + '\n'.join(body)


ABOUT = """
<nav class="crumbs"><a href="/en/">Store</a> <span>/</span> About</nav>
<h1>About</h1>
<p class="lede">Arabic Contracts publishes a library of contract templates and administrative forms. Every template has its full text on its page, free, in Arabic and in English.</p>
<h2>Who writes the templates</h2>
<p>The templates are drafted and reviewed by a lawyer who specialises in drafting and reviewing contracts, with more than twenty years of practice. Each one is written for the store rather than copied from a book or another site.</p>
<h2>Method</h2>
<ul>
<li>Each template is built on the rules of the law in force where it is used, and it leaves the country and the courts to be named by the parties.</li>
<li>Each template is reviewed for language and for drafting before publication, and written in clear language without the padding.</li>
<li>The full text is on the page, to read and to copy, and you then edit it to fit your own facts.</li>
<li>The templates are for guidance and are not legal advice on a particular case. A particular case needs a lawyer to look at it.</li>
</ul>
<h2>Why it is free</h2>
<p>The first aim is that the right template reaches the person who needs it before they sign, not that a download is sold. Every template is free, with no account and no payment step anywhere on the site.</p>
<h2>Contact</h2>
<p>For questions about a template, or about custom drafting, write to us on WhatsApp from the <a href="/en/contact/">contact page</a>.</p>
<p class="license">All templates are for personal use only. Selling them, copying them or republishing them in any form is not allowed.</p>
"""

CONTACT = """
<nav class="crumbs"><a href="/en/">Store</a> <span>/</span> Contact</nav>
<h1>Contact</h1>
<h2>Support and enquiries</h2>
<p>For any question about a template, or if a page does not look right: <a href="https://wa.me/201094475294" rel="noopener">message us on WhatsApp</a>.</p>
<h2>Custom drafting</h2>
<p>For a contract written from scratch on your own facts, the templates are free and custom drafting is a separate paid service. Message us on WhatsApp with the type of contract, the parties and the main terms, and you receive the draft to review before anything is paid.</p>
<p><a class="btn" href="https://wa.me/201094475294?text=Hello%2C%20I%20would%20like%20a%20custom%20contract." rel="noopener">Request custom drafting</a></p>
<h2>About the store</h2>
<p>The store publishes ready-to-use contract templates with the full text of each one on its page. Read more <a href="/en/about/">about the store</a>.</p>
<h2>Follow</h2>
<p><a href="https://x.com/1contractstore" rel="noopener">x.com/1contractstore</a></p>
"""


def main():
    for slug, title, ar_path, desc in PAGES:
        p = os.path.join(EN, slug, 'index.html')
        inner = extract_main(p)
        if not inner:
            print('no content found in', p)
            continue
        B.write(p, frame(slug, title, ar_path, desc, inner))
    B.write(os.path.join(EN, 'about', 'index.html'), frame('about', 'About', '/about/', 'Who writes the templates, how they are reviewed, and why the store is free.', ABOUT))
    B.write(os.path.join(EN, 'contact', 'index.html'), frame('contact', 'Contact', '/contact/', 'How to reach the store on WhatsApp for questions about a template or about custom drafting.', CONTACT))


if __name__ == '__main__':
    main()
