import re, os, glob, collections, json

def title_of(p):
    s = open(p, encoding='utf-8').read()
    h = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
    t = re.sub('<[^>]+>', '', h.group(1)).strip() if h else ''
    return re.sub(r'\s+', ' ', t)

def published_slugs():
    s = open('catalog.html', encoding='utf-8').read()
    out = []
    for m in re.finditer(r'href="([a-z0-9][a-z0-9\-]*\.html)"', s):
        sl = m.group(1)
        if sl not in out:
            out.append(sl)
    return out

pub = published_slugs()
print('published slugs from catalog:', len(pub))

fam = collections.Counter()
info = {}
for sl in pub:
    if not os.path.exists(sl):
        continue
    s = open(sl, encoding='utf-8').read()
    m = re.match(r'^(c62|c63|c72|f63|f72|inv|l64|re|eq|cf|m66|tpl)-', sl)
    f = m.group(1) if m else ('tpl' if sl.startswith('tpl-') else 'core')
    fam[f] += 1
    sib = []
    blk = re.search(r'بقية نماذج المتجر', s)
    if blk:
        # links that appear before the "rest of store" link inside the same <ul>
        start = s.rfind('<ul', 0, blk.start())
        chunk = s[start:blk.start()]
        sib = re.findall(r'href="([a-z0-9][a-z0-9\-]*\.html)"', chunk)
    info[sl] = {'title': title_of(sl), 'family': f, 'siblings': sib,
                'has_related': 'class="related"' in s}
print('families:', dict(fam))
with_sib = sum(1 for v in info.values() if v['siblings'])
print('pages with a curated sibling list:', with_sib, '/', len(info))
print('pages with class=related:', sum(1 for v in info.values() if v['has_related']))
json.dump(info, open('/tmp/pub_inventory.json', 'w'), ensure_ascii=False, indent=1)
for sl in pub[:6]:
    if sl in info:
        print(sl, '|', info[sl]['title'][:50], '| fam', info[sl]['family'], '| sibs', len(info[sl]['siblings']))
