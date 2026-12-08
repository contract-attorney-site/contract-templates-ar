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
        if slug in ('catalog', 'index'):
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
        out.append(dict(slug=slug, name=name, docx=docx[0], name_file=name,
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
if(desc)desc.textContent=(cur==='الكل'?'كل النماذج':cur)+' — '+n+' نموذج';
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


def build_page(path, cards, full, limit=50):
    s = open(path, encoding='utf-8').read()
    counts = {c: sum(1 for x in cards if x['cat'] == c) for c in CATS}
    chips = ['<button class="chip on" data-c="الكل">الكل (%d)</button>' % len(cards)]
    for c in CATS:
        chips.append('<button class="chip" data-c="%s">%s (%d)</button>' % (c, c, counts[c]))
    chips_html = '<div class="chips">' + ''.join(chips) + '</div>'
    s = re.sub(r'<div class="chips">[\s\S]*?</div>', chips_html, s, count=1)
    s = re.sub(r'<h2 id="catalog">.*?</h2>', '<h2 id="catalog">%s</h2>' % HEADING, s, count=1)
    shown = cards if full is False else cards[:limit]
    grid_html = ('<div class="grid" id="grid">' + ''.join(card(c) for c in shown) + '</div>'
                 + '<script type="application/json" id="cards-json">' + cards_json(cards) + '</script>'
                 + MORE_JS)
    s = re.sub(r'<div class="grid" id="grid">[\s\S]*?</div>\s*<button id="more"',
               grid_html + '<button id="more"', s, count=1)
    # remove old engines that fight the new one
    s = re.sub(r'<script id="lists-js">[\s\S]*?</script>', '', s)
    for pat in [r'<script>\(function\(\)\{var g=document\.getElementById\(.grid.\)[\s\S]*?</script>',
                r'<script>\(function\(\)\{var K=.ca-ar-saved.[\s\S]*?</script>',
                r'<script>\(function\(\)\{var cat=[\s\S]*?</script>',
                r'<script>\(function\(\)\{var D=\{[\s\S]*?</script>']:
        s = re.sub(pat, '', s)
    def drop(m):
        body = m.group(2)
        if any(k in body for k in ('applyPage', 'var D={"خدمات"', 'ca-ar-saved', 'lists-js')):
            return ''
        return m.group(0)
    s = re.sub(r'(<script([^>]*)>)([\s\S]*?)</script>',
               lambda m: '' if any(k in m.group(3) for k in ('applyPage', 'var D={"خدمات"', 'ca-ar-saved')) else m.group(0), s)
    s = re.sub(r'<style id="cat-tile-css">[\s\S]*?</style>', TILE_CSS, s)
    if 'id="cat-tile-css"' not in s:
        s = s.replace('</head>', TILE_CSS + '</head>')
    if 'id="cat-engine"' not in s:
        s = s.replace('</body>', ENGINE + '</body>')
    open(path, 'w', encoding='utf-8').write(s)
    return counts


def main():
    cards = inventory()
    cards.sort(key=lambda c: (CATS.index(c['cat']), c['name']))
    counts = build_page(os.path.join(ROOT, 'catalog.html'), cards, True, limit=30)
    # الرئيسية = نفس الشبكة، canonical مختلف
    build_page(os.path.join(ROOT, 'index.html'), cards, True, limit=36)
    ip = os.path.join(ROOT, 'index.html'); h = open(ip, encoding='utf-8').read()
    h = re.sub(r'<script type="application/json" id="cards-json">[\s\S]*?</script>', '', h, count=1)
    h = re.sub(r'<script id="more-js">[\s\S]*?</script>', '', h, count=1)
    h = re.sub(r'<button id="more"[^>]*>[^<]*</button>',
               '<p style="text-align:center;margin:26px auto"><a class="cta2" href="catalog.html">كل النماذج (%d) ←</a></p>' % len(cards), h, count=1)
    open(ip, 'w', encoding='utf-8').write(h)
    cat = open(os.path.join(ROOT, 'catalog.html'), encoding='utf-8').read()
    home = re.sub(r'<link rel="canonical" href="[^"]*">',
                  '<link rel="canonical" href="https://arabiccontracts.com/">', cat, count=1)
    open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(home)
    print('cards', len(cards), counts)
    print('index.html bytes', len(home), '| catalog.html bytes', len(cat))


if __name__ == '__main__':
    main()
