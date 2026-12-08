#!/usr/bin/env python3
"""يبني شبكة الكتالوج والفلاتر من صفحات الموقع نفسها.

- كل صفحة فيها رابط /files/*.docx بتدخل الشبكة (عقد/اتفاقية/نموذج).
- الوصف سطر واحد مأخوذ من قائمة «أقسام النموذج» في نفس الصفحة.
- أرقام الفلاتر بتتحسب من المولّد، مش مكتوبة بإيد.
- مايلمسش أي نص في الصفحات، بس الكتالوج والرئيسية.
"""
import glob, os, re, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

AGREEMENTS = {'nda-mutual', 'mutual-termination-agreement'}
CONTRACTS = {'partnership-contract','agency-contract', 'cleaning-services-contract', 'commercial-lease', 'free-work',
             'full-time', 'legal-fees-contract', 'marketing-services', 'property-sale-contract',
             'residential-lease', 'social-media-management',
             'land-lease','contracting-contract','engineering-consultancy-contract','construction-supervision-contract','property-management-contract','maintenance-contract','operation-maintenance-contract','real-estate-brokerage-contract','property-partition-contract'}
FORMS = {'invoice','payment-receipt','meeting-minutes','written-undertaking','authorization-letter','complaint-form','inspection-report','quotation','request-for-quotation','purchase-order','experience-certificate', 'salary-certificate', 'clearance-certificate', 'custody-receipt',
         'handover-form', 'data-accuracy-acknowledgment', 'confidentiality-acknowledgment',
         'work-rules-acknowledgment', 'job-description-acknowledgment', 'attendance-sheet',
         'return-to-work-declaration', 'work-exit-permit'}
CATS = ['عقود', 'اتفاقيات', 'نماذج', 'موارد بشرية']
HEADING = 'العقود والاتفاقيات والنماذج المتاحة'


def strip_prefix(x):
    return re.sub(r'^(أولًا|ثانيًا|ثالثًا|رابعًا|خامسًا|سادسًا|سابعًا|ثامنًا|تاسعًا|عاشرًا)\s*:\s*', '', x).strip()


def one_line(slug, s):
    m = re.search(r'<ul class="clauses">([\s\S]*?)</ul>', s)
    items = []
    if m:
        items = [strip_prefix(re.sub(r'<[^>]+>', '', li)).strip()
                 for li in re.findall(r'<li>([\s\S]*?)</li>', m.group(1))]
    items = [i for i in items if i][:3]
    if items:
        return '، '.join(items) + ' — Word.'
    d = re.search(r'<meta name="description" content="(.*?)"', s)
    if d:
        t = re.sub(r'\s+', ' ', d.group(1)).split('—')[0].strip(' .،')
        return (t + ' — Word.') if t else 'نموذج جاهز للتعديل — Word.'
    return 'نموذج جاهز للتعديل — Word.'


def category(slug, html=''):
    # التصنيف من شارة الصفحة نفسها (k-contract / k-agreement / k-form)
    m = re.search(r'class="kind\s+(k-[a-z]+)"', html)
    if m:
        return {'k-contract': 'عقود', 'k-agreement': 'اتفاقيات', 'k-form': 'نماذج'}.get(m.group(1), 'نماذج')
    if slug in CONTRACTS:
        return 'عقود'
    if slug in AGREEMENTS:
        return 'اتفاقيات'
    if slug in FORMS:
        return 'نماذج'
    return 'نماذج'


def inventory():
    out = []
    for p in sorted(glob.glob(os.path.join(ROOT, '*.html'))):
        slug = os.path.basename(p)[:-5]
        if slug in ('catalog', 'index') or re.match(r'^catalog-\d+$', slug):
            continue
        s = open(p, encoding='utf-8').read()
        docx = re.findall(r'href="(/files/[^"]+?\.docx)(?:\?[^"]*)?"', s)
        if not docx:
            continue
        t = re.search(r'<title>(.*?)</title>', s)
        name = re.sub(r'^نموذج\s*', '', t.group(1)).strip() if t else slug
        name = re.sub(r'\s+Word.*$', '', name).strip()
        cover = sorted(glob.glob(os.path.join(ROOT, 'assets', 'preview', slug + '-cover*')))
        pv = os.path.join(ROOT, 'assets', 'preview', slug + '.png')
        dpath = docx[0]
        try:
            import hashlib
            with open(os.path.join(ROOT, dpath.lstrip('/')), 'rb') as fh:
                dpath = dpath + '?v=' + hashlib.sha256(fh.read()).hexdigest()[:8]
        except Exception:
            pass
        out.append(dict(slug=slug, name=name, docx=dpath, name_file=name,
                        preview=('assets/preview/%s.png' % slug) if os.path.exists(pv) else '',
                        cover=os.path.relpath(cover[0], ROOT).replace(os.sep, '/') if cover else '',
                        desc=one_line(slug, s), cat=category(slug, s)))
    return out


def card(c):
    if c.get('preview'):
        thumb = ('<a class="thumb" href="%s.html"><img src="%s" alt="معاينة %s" width="390" height="844" loading="lazy" decoding="async"></a>'
                 % (c['slug'], c['preview'], c['name']))
    else:
        thumb = ('<a class="thumb tile" href="%s.html" style="background:linear-gradient(160deg,#0a234c,#16233c)">'
                 '<span class="tcat" style="color:#d8b877">%s</span>'
                 '<b style="color:#fff">%s</b>'
                 '<span class="tword" style="color:#b9c4d6">Word</span></a>'
                 % (c['slug'], c['cat'], c['name']))
    s_attr = '%s — قابل للتعديل، ومتاح بصيغة Word، للاسترشاد وليس استشارة قانونية.' % c['name']
    return ('<article class="card" data-i="%s" data-k="brief" data-cat="%s" data-syn="%s" data-s="%s" data-added="2026-12-07">'
            '%s<span class="tag">متاح الآن</span><h3>%s</h3><p class="cd"><span>%s</span></p>'
            '<div class="row"><a class="cta" href="%s" download="%s.docx">تحميل Word</a>'
            '<a class="dlink" href="%s.html">استكشف التفاصيل ←</a><a class="btn lite" href="#custom">خصّص</a></div></article>'
            % (c['slug'], c['cat'], c['name'], s_attr, thumb, c['name'], c['desc'], c['docx'], c['name_file'], c['slug']))



OVER_CSS = """<style id="catalog-fix-css">
.card .thumb,.thumb{height:auto!important;max-height:none!important;background:transparent!important;align-items:stretch!important}
.card .thumb.tile,.thumb.tile{background:linear-gradient(160deg,#0a234c,#16233c)!important;min-height:150px}
.cpager{display:flex!important;flex-wrap:wrap!important;gap:6px!important;align-items:center!important;justify-content:center!important;margin:16px auto!important;font-size:.95rem;line-height:1.7;padding:0 12px}
.cpager a,.cpager b{display:inline-block;min-width:2.2em;padding:4px 8px;border:1px solid #DEDAD0;border-radius:8px;text-decoration:none;text-align:center}
.cpager b.cur{background:#0a234c;color:#fff;border-color:#0a234c}
@media(max-width:560px){.cpager{font-size:.78rem!important;gap:4px!important;margin:12px auto 84px!important}.cpager a,.cpager b{min-width:1.7em;padding:3px 5px}}
</style>"""

TILE_CSS = """<style id="cat-tile-css">.thumb.tile{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;overflow:hidden;padding:12px;text-align:center;text-decoration:none;background:linear-gradient(160deg,#0a234c,#16233c)}.thumb.tile .tcat{font-size:11px;font-weight:700;color:#d8b877;letter-spacing:.3px;line-height:1.2}.thumb.tile b{font-size:13.5px;line-height:1.45;font-weight:800;color:#fff;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;margin:0}.thumb.tile .tword{font-size:10px;color:#b9c4d6;line-height:1.2}.card .thumb{height:190px!important;aspect-ratio:auto!important;overflow:hidden;display:flex}.card .thumb img{width:100%;height:100%;object-fit:cover;display:block}.card .thumb.tile{aspect-ratio:910/1286}
.card .cd{min-height:3.1em}#grid:not(.lists){display:grid!important;gap:18px!important;align-items:stretch;grid-template-columns:repeat(3,minmax(0,1fr))!important}@media(max-width:1000px){#grid:not(.lists){grid-template-columns:repeat(2,minmax(0,1fr))!important}}@media(max-width:700px){#grid:not(.lists){grid-template-columns:minmax(0,1fr)!important}}</style>"""

ENGINE = """<script id="cat-engine">(function(){
var g=document.getElementById('grid');if(!g)return;
var cards=[].slice.call(g.querySelectorAll('.card'));
var q=document.getElementById('q'),sort=document.getElementById('sort'),
    desc=document.getElementById('catdesc'),none=document.getElementById('none'),
    chips=[].slice.call(document.querySelectorAll('.chip[data-c]'));
var cur='الكل';
function apply(){var term=(q&&q.value||'').trim().toLowerCase(),n=0;
cards.forEach(function(c){var ok=(cur==='الكل'||c.getAttribute('data-cat')===cur);
if(ok&&term){var hay=((c.getAttribute('data-syn')||'')+' '+(c.getAttribute('data-s')||'')).toLowerCase();ok=hay.indexOf(term)>-1;}
c.hidden=!ok;if(ok)n++;});
if(desc)desc.textContent=(cur==='الكل'?'كل النماذج':cur)+' — '+n+' في هذه الصفحة';
if(none)none.hidden=n>0;}
chips.forEach(function(b){b.addEventListener('click',function(){
chips.forEach(function(x){x.classList.remove('on')});b.classList.add('on');cur=b.getAttribute('data-c');apply();});});
if(q)q.addEventListener('input',apply);
if(sort)sort.addEventListener('change',function(){var v=sort.value,a=cards.slice();
a.sort(function(x,y){var nx=x.getAttribute('data-syn')||'',ny=y.getAttribute('data-syn')||'';
if(v==='a')return nx.localeCompare(ny,'ar');if(v==='z')return ny.localeCompare(nx,'ar');return 0;});
if(v==='n')a.reverse();a.forEach(function(c){g.appendChild(c)});apply();});
apply();})();</script>"""



import html as _html

def cards_json(cards):
    slim=[dict(s=c['slug'],n=c['name'],c=c['cat'],x=c['docx'],p=c.get('preview') or '') for c in cards]
    return json.dumps(slim, ensure_ascii=False, separators=(',',':'))

MORE_JS = """<script id="more-js">(function(){
var el=document.getElementById('cards-json'),g=document.getElementById('grid'),btn=document.getElementById('more');
if(!el||!g)return;var data=JSON.parse(el.textContent),shown=g.querySelectorAll('.card').length,STEP=50;
function mk(c){var a=document.createElement('article');a.className='card';a.setAttribute('data-cat',c.c);a.setAttribute('data-s',c.n);a.setAttribute('data-syn',c.n);
var th=c.p?('<a class="thumb" href="'+c.s+'.html"><img src="'+c.p+'" alt="معاينة '+c.n+'" width="390" height="844" loading="lazy" decoding="async"></a>')
:('<a class="thumb tile" href="'+c.s+'.html" style="background:linear-gradient(160deg,#0a234c,#16233c)"><span class="tcat" style="color:#d8b877">'+c.c+'</span><b style="color:#fff">'+c.n+'</b><span class="tword" style="color:#b9c4d6">Word</span></a>');
a.innerHTML=th+'<span class="tag">متاح الآن</span><h3></h3><p class="cd"><span></span></p><div class="row"><a class="cta" href="'+c.x+'" download="'+c.n+'.docx">تحميل Word</a><a class="dlink" href="'+c.s+'.html">استكشف التفاصيل ←</a><a class="btn lite" href="#custom">خصّص</a></div>';
a.querySelector('h3').textContent=c.n;a.querySelector('.cd span').textContent='نموذج جاهز للتعديل بصيغة Word.';return a;}
function more(){var frag=document.createDocumentFragment();for(var i=shown;i<Math.min(shown+STEP,data.length);i++)frag.appendChild(mk(data[i]));g.appendChild(frag);shown+=STEP;if(btn)btn.hidden=shown>=data.length;}
if(btn){btn.hidden=shown>=data.length;btn.addEventListener('click',more);}
window.addEventListener('scroll',function(){if(btn&&!btn.hidden&&window.innerHeight+window.scrollY>document.body.offsetHeight-600)more();},{passive:true});
})();</script>"""


AR_D = '٠١٢٣٤٥٦٧٨٩'
def ar(n):
    return ''.join(AR_D[int(c)] for c in str(n))

PER = 80

def grid_region(t):
    a = t.find('<div class="grid" id="grid">')
    if a < 0:
        return None, None
    cands = [t.find(x, a) for x in ('<script type="application/json"', '<script id="more-js">',
                                    '<button id="more"', '</main>')]
    cands = [c for c in cands if c > a]
    return a, (min(cands) if cands else len(t))

def strip_engines(t):
    for pat in (r'<script type="application/json" id="cards-json">[\s\S]*?</script>',
                r'<script id="chip-counts">[\s\S]*?</script>',
                r'<script id="catcount">[\s\S]*?</script>',
                r'<script id="more-js">[\s\S]*?</script>',
                r'<button id="more"[^>]*>[^<]*</button>'):
        t = re.sub(pat, '', t, count=1)
    return t

def build_page(tmpl, path, cards, page_no, total, limit=None, all_cards=None):
    allc = all_cards if all_cards is not None else cards
    counts = {c: sum(1 for x in allc if x['cat'] == c) for c in CATS}
    chips = ['<button class="chip on" data-c="الكل">الكل (%d)</button>' % len(allc)]
    for c in CATS:
        if counts[c] == 0:
            continue
        chips.append('<button class="chip" data-c="%s">%s (%d)</button>' % (c, c, counts[c]))
    chips_html = '<div class="chips">' + ''.join(chips) + '</div>'
    t = strip_engines(tmpl)
    t = re.sub(r'<div class="chips">[\s\S]*?</div>', lambda m: chips_html, t, count=1)
    shown = cards if limit is None else cards[:limit]
    a, b = grid_region(t)
    if a is None:
        raise SystemExit('grid marker missing in template')
    pager = ''
    if total > 1:
        links = []
        for k in range(1, total + 1):
            u = 'catalog.html' if k == 1 else 'catalog-%d.html' % k
            if k == page_no:
                links.append('<b class="cur">%s</b>' % ar(k))
            else:
                links.append('<a href="%s">%s</a>' % (u, ar(k)))
        pager = ('<nav class="cpager" aria-label="صفحات الكتالوج">صفحة %s من %s '
                 % (ar(page_no), ar(total)) + ' '.join(links) + '</nav>')
    grid = '<div class="grid" id="grid">' + ''.join(card(c) for c in shown) + '</div>'
    t = t[:a] + pager + grid + pager + t[b:]
    name = 'catalog.html' if page_no == 1 else 'catalog-%d.html' % page_no
    url = 'https://arabiccontracts.com/' + name
    if total == 1 or page_no == 1:
        title = 'كل النماذج — %s عقدًا ونموذجًا جاهزًا للتحميل | محامي عقود' % ar(len(allc))
    else:
        title = 'كل النماذج — صفحة %s من %s | محامي عقود' % (ar(page_no), ar(total))
    desc = ('كتالوج كل نماذج الموقع مرتبة بالتصنيف، صفحة %s من %s، مع معاينة كل نموذج وملف Word '
            'للتحميل مجانًا وبدون حساب.' % (ar(page_no), ar(total)))
    t = re.sub(r'<title>[\s\S]*?</title>', lambda m: '<title>%s</title>' % title, t, count=1)
    t = re.sub(r'<meta name="description" content="[^"]*">',
               lambda m: '<meta name="description" content="%s">' % desc, t, count=1)
    t = re.sub(r'<link rel="canonical" href="[^"]*">',
               lambda m: '<link rel="canonical" href="%s">' % url, t, count=1)
    t = re.sub(r'<meta[^>]*property="og:title"[^>]*content="[^"]*"[^>]*>',
               lambda m: '<meta property="og:title" content="%s">' % title, t, count=1)
    t = re.sub(r'<meta[^>]*property="og:image:alt"[^>]*content="[^"]*"[^>]*>',
               lambda m: '<meta property="og:image:alt" content="%s">' % title, t, count=1)
    rels = ''
    if page_no > 1:
        rels += '<link rel="prev" href="https://arabiccontracts.com/%s">' % ('catalog.html' if page_no == 2 else 'catalog-%d.html' % (page_no - 1))
    if page_no < total:
        rels += '<link rel="next" href="https://arabiccontracts.com/catalog-%d.html">' % (page_no + 1)
    if rels:
        t = t.replace('</head>', rels + '</head>', 1)
    # عدّاد العنوان لازم يعرض الإجمالي مش كروت الصفحة
    t = re.sub(r'(<span[^>]*id="catcount"[^>]*>)[^<]*(</span>)',
               lambda m: m.group(1) + ar(len(allc)) + m.group(2), t, count=1)
    t = t.replace('if(cnt)cnt.textContent=', 'if(0)cnt.textContent=')
    # كروت بيضاء: القاعدة القديمة كانت بتغلب التدرّج
    t = t.replace('.card .thumb,.thumb{height:260px!important;max-height:260px!important;background:#fff!important;',
                  '.card .thumb,.thumb{height:auto!important;max-height:none!important;background:transparent!important;')
    t = t.replace("desc.textContent=(cur==='الكل'?'كل النماذج':cur)+' — '+n+' نموذج'",
                  "desc.textContent=(cur==='الكل'?'كل النماذج':cur)+' — '+n+' في هذه الصفحة'")
    if 'id="cat-tile-css"' not in t:
        t = t.replace('</head>', TILE_CSS + '</head>', 1)
    t = re.sub(r'<style id="catalog-fix-css">[\s\S]*?</style>', '', t)
    t = t.replace('</head>', OVER_CSS + '</head>', 1)
    open(path, 'w', encoding='utf-8').write(t)
    return counts


def main():
    cards = inventory()
    cards.sort(key=lambda c: (CATS.index(c['cat']), c['name']))
    total = (len(cards) + PER - 1) // PER
    tmpl = open(os.path.join(ROOT, 'catalog.html'), encoding='utf-8').read()
    tmpl = re.sub(r'<nav class="cpager"[\s\S]*?</nav>', '', tmpl)
    counts = None
    for k in range(1, total + 1):
        chunk = cards[(k - 1) * PER: k * PER]
        name = 'catalog.html' if k == 1 else 'catalog-%d.html' % k
        counts = build_page(tmpl, os.path.join(ROOT, name), chunk, k, total, limit=None, all_cards=cards)
    # الرئيسية: ٣٦ كارت مختار + تصنيفات، من غير JSON
    home_tmpl = strip_engines(tmpl)
    build_page(home_tmpl, os.path.join(ROOT, 'index.html'), cards, 1, 1, limit=36, all_cards=cards)
    ip = os.path.join(ROOT, 'index.html')
    h = open(ip, encoding='utf-8').read()
    h = re.sub(r'<link rel="canonical" href="[^"]*">',
               '<link rel="canonical" href="https://arabiccontracts.com/">', h, count=1)
    h = re.sub(r'<nav class="cpager"[\s\S]*?</nav>', '', h)
    t_home = 'عقود ونماذج قانونية جاهزة للتحميل مجانًا | محامي عقود'
    h = re.sub(r'<title>[\s\S]*?</title>', lambda m: '<title>%s</title>' % t_home, h, count=1)
    h = re.sub(r'<meta[^>]*property="og:title"[^>]*content="[^"]*"[^>]*>', lambda m: '<meta property="og:title" content="%s">' % t_home, h, count=1)
    h = re.sub(r'<meta[^>]*property="og:image:alt"[^>]*content="[^"]*"[^>]*>', lambda m: '<meta property="og:image:alt" content="%s">' % t_home, h, count=1)
    h = re.sub(r'<meta name="description" content="[^"]*">',
               lambda m: '<meta name="description" content="أحدث عقود ونماذج قانونية جاهزة للتعديل والتحميل بصيغة Word، مرتبة بالتصنيف، مع كتالوج كامل لكل النماذج.">', h, count=1)
    open(ip, 'w', encoding='utf-8').write(h)
    print('cards', len(cards), counts)
    print('catalog pages', total)
    for k in range(1, total + 1):
        name = 'catalog.html' if k == 1 else 'catalog-%d.html' % k
        print(name, os.path.getsize(os.path.join(ROOT, name)), 'bytes')
    print('index.html', os.path.getsize(ip), 'bytes')


if __name__ == '__main__':
    main()
