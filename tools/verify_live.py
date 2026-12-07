#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""فحص حي: كل صفحة ٢٠٠، وملف الوورد ٢٠٠ بنفس حجم الريبو، وصورة المعاينة ٢٠٠."""
import re, os, sys, json, urllib.request, concurrent.futures as cf
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://arabiccontracts.com'

def head(url):
    r = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=40)
    return r.status, len(r.read())

def one(slug):
    out = {'slug': slug}
    try:
        st, body = head('%s/%s.html' % (BASE, slug))
        out['page'] = st
        html = body
    except Exception as e:
        out['page'] = 'ERR %s' % str(e)[:40]; return out
    src = open(os.path.join(ROOT, slug + '.html'), encoding='utf-8').read()
    m = re.search(r'href="(files/[^"]+\.docx\?v=[0-9a-f]+)"', src)
    if m:
        try:
            st2, n2 = head(BASE + '/' + m.group(1))
            local = len(open(os.path.join(ROOT, 'files', slug + '.docx'), 'rb').read())
            out['docx'] = '%s %s%s' % (st2, n2, '' if n2 == local else ' MISMATCH local=%d' % local)
        except Exception as e:
            out['docx'] = 'ERR %s' % str(e)[:30]
    p = re.search(r'src="(assets/preview/[^"]+\.webp[^"]*)"', src)
    if p:
        try:
            st3, n3 = head(BASE + '/' + p.group(1).replace('&amp;', '&'))
            out['preview'] = '%s %s' % (st3, n3)
        except Exception as e:
            out['preview'] = 'ERR %s' % str(e)[:30]
    o = re.search(r'og:image" content="([^"]+)"', src)
    if o:
        try:
            st4, n4 = head(o.group(1))
            out['og'] = '%s %s' % (st4, n4)
        except Exception as e:
            out['og'] = 'ERR %s' % str(e)[:30]
    return out

slugs = sys.argv[1:]
with cf.ThreadPoolExecutor(12) as ex:
    rows = list(ex.map(one, slugs))
bad = 0
for r in rows:
    ok = str(r.get('page')) == '200' and all(
        v.startswith('200') and 'MISMATCH' not in v for k, v in r.items() if k in ('docx', 'preview', 'og'))
    if not ok:
        bad += 1
    print('%-42s page=%s docx=%s prev=%s og=%s' % (r['slug'], r.get('page'), r.get('docx', '-'), r.get('preview', '-'), r.get('og', '-')))
print('TOTAL %d | clean %d | problems %d' % (len(rows), len(rows) - bad, bad))
