#!/usr/bin/env python3
"""فحص التحويلات لايف: كل 301 لازم يوصل لصفحة 200، من غير سلسلة ولا حلقة.

    python3 tools/check-redirects-live.py --from-redirects-json
    python3 tools/check-redirects-live.py --pairs pairs.json [--json]

pairs.json: [{"source": "/old.html", "target": "/new.html"}, …]  (أو JSONL)

لكل زوج:
  ١) المصدر يرجع 301/308، والـLocation يوصل للهدف — أو ستَب meta refresh على نفس الهدف.
  ٢) الهدف يرجع 200 مباشرة (لو رجع 301 تاني = سلسلة = فشل).
  ٣) تتبع السلسلة لحد ٥ خطوات: لازم تنتهي بـ200 ومفيش حلقة.
الخروج بكود 1 لو فيه أي فشل.
"""
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://arabiccontracts.com'
UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/120.0 Safari/537.36')


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def fetch(url, body=False):
    opener = urllib.request.build_opener(NoRedirect)
    req = urllib.request.Request(url, method='GET', headers={'User-Agent': UA})
    try:
        with opener.open(req, timeout=25) as r:
            return r.status, r.headers.get('Location'), (r.read(200000).decode('utf-8', 'replace') if body else '')
    except urllib.error.HTTPError as e:
        loc = e.headers.get('Location') if e.headers else None
        try:
            txt = e.read(200000).decode('utf-8', 'replace') if body else ''
        except Exception:  # noqa: BLE001
            txt = ''
        return e.code, loc, txt
    except Exception as e:  # noqa: BLE001
        return 0, None, str(e)[:80]


def norm(u):
    if not u:
        return ''
    u = u.split('#')[0].split('?')[0]
    if u.startswith('/'):
        u = BASE + u
    return u.replace('https://www.arabiccontracts.com', BASE).rstrip('/')


def check(pair):
    src = pair['source'] if pair['source'].startswith('http') else BASE + pair['source']
    tgt = pair['target'] if pair['target'].startswith('http') else BASE + pair['target']
    problems = []
    kind = '301'
    code, loc, _ = fetch(src)
    if code not in (301, 308):
        _, _, body = fetch(src, body=True)
        m = re.search(r'http-equiv=["\']refresh["\'][^>]*content=["\'][^"\']*url=([^"\']+)', body or '', re.I)
        if m and norm(m.group(1)) == norm(tgt):
            kind = 'stub'
        else:
            problems.append(f'المصدر رجع {code} مش 301' + (f' (ستَب على {m.group(1)})' if m else ' ولا ستَب'))
    if kind == '301' and loc and norm(loc) != norm(tgt):
        problems.append(f'Location بيوصّل على {loc} مش الهدف')

    tcode, tloc, _ = fetch(tgt)
    if tcode != 200:
        problems.append(f'الهدف رجع {tcode}' + (f' → {tloc}' if tloc else ''))

    chain = [src]
    cur = src
    for _ in range(5):
        c, l, _ = fetch(cur)
        if c in (301, 302, 307, 308) and l:
            if norm(l) in [norm(x) for x in chain]:
                problems.append('حلقة تحويل: ' + ' → '.join(chain + [l]))
                break
            chain.append(l)
            cur = l
            continue
        if c != 200:
            problems.append(f'نهاية السلسلة رجعت {c}: {cur}')
        break
    else:
        problems.append('سلسلة أطول من ٥ خطوات')

    return {'source': src, 'target': tgt, 'kind': kind, 'ok': not problems,
            'problems': problems, 'chain': chain}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pairs')
    ap.add_argument('--from-redirects-json', action='store_true')
    ap.add_argument('--sample', type=int, default=0)
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()

    if a.pairs:
        raw = open(a.pairs, encoding='utf-8').read().strip()
        pairs = json.loads(raw) if raw.startswith('[') else [json.loads(l) for l in raw.splitlines() if l.strip()]
    elif a.from_redirects_json:
        d = json.load(open(os.path.join(ROOT, '.github/internal/guard/redirects.json'), encoding='utf-8'))
        pairs = [{'source': s, 'target': t} for s, t in d.get('file_redirects', {}).items()]
    else:
        print('محتاج --pairs أو --from-redirects-json')
        return 2

    if a.sample:
        pairs = pairs[:a.sample]

    with ThreadPoolExecutor(max_workers=10) as ex:
        results = list(ex.map(check, pairs))
    bad = [r for r in results if not r['ok']]

    if a.json:
        print(json.dumps({'total': len(results), 'failed': len(bad), 'results': results},
                         ensure_ascii=False, indent=1))
    else:
        for r in results:
            if not r['ok']:
                print('FAIL ' + r['source'].replace(BASE, '') + ' → ' + r['target'].replace(BASE, ''))
                for p in r['problems']:
                    print('        ✗', p)
        print(f"\n{len(results) - len(bad)}/{len(results)} تحويل سليم")
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main())
