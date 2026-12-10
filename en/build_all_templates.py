#!/usr/bin/env python3
"""Build en/all-templates.html from the Arabic category structure.

Run from the repo root:  python3 en/build_all_templates.py

It reads the sections of the Arabic all-templates.html, maps every English
page to the section of its Arabic twin (en/x.html -> x.html), and rewrites the
<main> block of en/all-templates.html. Head, header and footer are kept
byte-for-byte. Nothing is hand-maintained: add a new English page and rerun.

English-only pages with no Arabic twin land in the "Other templates" section.
"""
import os, re, sys
from collections import OrderedDict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AR_INDEX = os.path.join(ROOT, 'all-templates.html')
EN_INDEX = os.path.join(ROOT, 'en', 'all-templates.html')

SECTION_EN = {
    'عهد وتسليم ومستندات': 'Handover and Documents',
    'تجارة وتوريد': 'Trade and Supply',
    'إيجارات ووحدات': 'Leases and Units',
    'خدمات واستشارات': 'Services and Consultancy',
    'توظيف وعقود عمل': 'Employment Contracts',
    'إجازات وطلبات الموظف': 'Employee Leave and Requests',
    'عقارات وبيع': 'Real Estate and Sales',
    'نماذج إدارية': 'Administrative Forms',
    'تقييم ورواتب': 'Appraisal and Payroll',
    'شركات وسرية تجارية': 'Companies and Confidentiality',
    'محاضر وتقارير': 'Minutes and Reports',
    'مقاولات وإنشاءات': 'Contracting and Construction',
    'جزاءات وتحقيق': 'Penalties and Investigations',
    'تعليم وصحة': 'Education and Health',
    'تقنية وملكية فكرية': 'Technology and IP',
    'نماذج أخرى': 'Other Templates',
    'صيغ ونماذج قانونية مصرية': 'Egyptian Legal Templates',
    'نماذج الموارد البشرية والإدارية': 'HR and Admin Templates',
    'خطابات المقاولات': 'Contracting Letters',
    'تقنية': 'Technology',
    'عمل وموارد بشرية': 'Work and HR',
    'عقارات': 'Real Estate',
    'إدارة': 'Management',
    'مقاولات': 'Contracting',
    'استثمار وشركات': 'Investment and Companies',
    'توريد': 'Supply',
    'لوجستيات': 'Logistics',
    'خدمات': 'Services',
    'محتوى': 'Content',
    'تصميم': 'Design',
    'تسويق': 'Marketing',
    'تدريب': 'Training',
    'بيع وشراء': 'Buying and Selling',
    'ضمانات': 'Guarantees',
    'تمويل': 'Finance',
    'تصنيع': 'Manufacturing',
}
OTHER = 'More templates'
SKIP = {'all-templates.html', 'catalog.html', 'index.html'}


def arabic_sections():
    raw = open(AR_INDEX, encoding='utf-8').read()
    parts = re.split(r'(?is)<h2[^>]*>(.*?)</h2>', raw)
    secs = OrderedDict()

    def add(title, body):
        items = re.findall(r'<li><a href="([^"]+)">([^<]+)</a></li>', body)
        for href, label in items:
            href = href.split('#')[0].split('?')[0]
            secs.setdefault(title, OrderedDict()).setdefault(href, label)

    add('__top__', parts[0])
    for i in range(1, len(parts) - 1, 2):
        title = re.sub(r'<[^>]+>', '', parts[i])
        title = re.sub(r'\s*\(\d+\)\s*$', '', title).strip()
        add(title, parts[i + 1])
    return secs


def en_title(name):
    raw = open(os.path.join(ROOT, 'en', name), encoding='utf-8', errors='replace').read(20000)
    m = re.search(r'(?is)<h1[^>]*>(.*?)</h1>', raw)
    if m:
        t = re.sub(r'<[^>]+>', ' ', m.group(1))
        t = re.sub(r'\s+', ' ', t).strip()
        if t:
            return t
    m = re.search(r'(?is)<title[^>]*>(.*?)</title>', raw)
    t = re.sub(r'\s+', ' ', m.group(1)).strip() if m else name[:-5]
    t = re.split(r'\s*[|\u2014\u2013]\s*', t)[0].strip()
    return t or name[:-5]


def main():
    secs = arabic_sections()
    page2sec = {}
    for title, items in secs.items():
        if title == '__top__':
            continue
        for href in items:
            page2sec.setdefault(href, title)

    grouped = OrderedDict((t, []) for t in secs if t != '__top__')
    other = []
    names = [n for n in sorted(os.listdir(os.path.join(ROOT, 'en')))
             if n.endswith('.html') and n not in SKIP]
    for n in names:
        label = en_title(n)
        sec = page2sec.get(n)
        if sec is None:
            other.append((n, label))
        else:
            grouped[sec].append((n, label))

    total = len(names)
    out = []
    out.append('<nav class="crumbs"><a href="/en/">Store</a> <span>/</span> All templates</nav>')
    out.append('<h1>All contract templates in English</h1>')
    out.append(f'<p class="catsub">{total} templates in English, grouped the same way as the Arabic store. '
               'Every one has its full text on its page.</p>')
    for sec, items in grouped.items():
        if not items:
            continue
        items.sort(key=lambda x: x[1].lower())
        out.append(f'<h2 id="{re.sub(r"[^a-z0-9]+", "-", SECTION_EN.get(sec, sec).lower()).strip("-")}">'
                   f'{SECTION_EN.get(sec, sec)} <small>({len(items)})</small></h2>')
        out.append('<ul class="alllist">' + ''.join(
            f'<li><a href="/en/{n}">{label}</a></li>' for n, label in items) + '</ul>')
    if other:
        other.sort(key=lambda x: x[1].lower())
        out.append(f'<h2 id="more-templates">{OTHER} <small>({len(other)})</small></h2>')
        out.append('<ul class="alllist">' + ''.join(
            f'<li><a href="/en/{n}">{label}</a></li>' for n, label in other) + '</ul>')

    az = sorted([(en_title(n), n) for n in names], key=lambda x: x[0].lower())
    out.append(f'<h2 id="a-to-z">A to Z <small>({total})</small></h2>')
    cur = None
    for label, n in az:
        letter = label[0].upper()
        if letter != cur:
            if cur is not None:
                out.append('</ul>')
            out.append(f'<h3>{letter}</h3><ul class="azlist">')
            cur = letter
        out.append(f'<li><a href="/en/{n}">{label}</a></li>')
    if cur is not None:
        out.append('</ul>')

    DESC = ('All contract templates in English, grouped by category the same way as the Arabic '
            'store, with an A to Z list at the end. Every template has its full text on its page.')
    page = open(EN_INDEX, encoding='utf-8').read()
    page = re.sub(r'(?is)<meta name="description" content="[^"]*">',
                  f'<meta name="description" content="{DESC}">', page, count=1)
    page = re.sub(r'(?is)<style id="en-index-safe">.*?</style>\s*', '', page)
    page = page.replace('</head>',
        '<style id="en-index-safe">@media(max-width:700px){#main{padding-bottom:120px}'
        'html body a.wafloat:not(#z):not(#z):not(#z){display:none!important}}</style></head>', 1)
    m = re.search(r'(?is)(<main\b[^>]*>)(.*?)(</main>)', page)
    if not m:
        sys.exit('ERROR: <main> block not found in en/all-templates.html')
    new_main = m.group(1) + '\n' + '\n'.join(out) + '\n' + m.group(3)
    page = page[:m.start()] + new_main + page[m.end():]
    page = re.sub(r'(<p class="catsub">)[^<]*(</p>)',
                  lambda mm: mm.group(1) + f'{total} templates in English, grouped the same way as the Arabic store. '
                                            'Every one has its full text on its page.' + mm.group(2), page, count=1)
    open(EN_INDEX, 'w', encoding='utf-8').write(page)
    print(f'wrote en/all-templates.html: {total} pages, '
          f'{sum(1 for s, i in grouped.items() if i)} categories, {len(other)} in "{OTHER}"')


def render():
    """Return the generated page as a string without touching disk."""
    import io, contextlib
    before = open(EN_INDEX, encoding='utf-8').read()
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        main()
    after = open(EN_INDEX, encoding='utf-8').read()
    open(EN_INDEX, 'w', encoding='utf-8').write(before)
    return after


if __name__ == '__main__':
    if '--check' in sys.argv:
        current = open(EN_INDEX, encoding='utf-8').read()
        expected = render()
        if current != expected:
            sys.exit('STALE: en/all-templates.html does not match the build. Run: python3 en/build_all_templates.py')
        print('OK: en/all-templates.html is up to date')
    else:
        main()
