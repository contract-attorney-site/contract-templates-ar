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

قاعدة الانتظار (١٧ ديسمبر ٢٠٢٦): كل فحص بيحط cache-buster، وأي زوج فاشل
بيتعاد بعد ٣٠ ثانية، لحد ٣ محاولات، قبل ما يتحسب فشل. سبب القاعدة: بعد كل
نشر، الصفحة الهدف بتفضل ٤٠٤ من دقيقة لتلاتة لحد ما بناء Pages يخلص، والبناء
بيتلغي لو وصل كوميت أحدث. مع `--wait-build` الأداة بتستنى بناء Pages يخلص
قبل ما تبدأ (محتاج توكن في GITHUB_TOKEN أو --token-file).
"""
import argparse
import json
import os
import random
import re
import time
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


NO_CACHE = True


def _bust(url):
    if not NO_CACHE:
        return url
    return url + ('&' if '?' in url else '?') + 'cb=%d' % random.randint(1, 10 ** 9)


def fetch(url, body=False):
    opener = urllib.request.build_opener(NoRedirect)
    req = urllib.request.Request(_bust(url), method='GET', headers={'User-Agent': UA})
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


def wait_for_pages_build(repo, token, timeout_s=600, poll=20):
    """يستنى بناء GitHub Pages يخلص (مش building) قبل الفحص."""
    if not token:
        print('تحذير: --wait-build من غير توكن — الفحص هيبدأ فورًا وهيعتمد على المحاولات.',
              file=sys.stderr)
        return None
    url = 'https://api.github.com/repos/%s/pages/builds/latest' % repo
    end = time.time() + timeout_s
    last = None
    while time.time() < end:
        req = urllib.request.Request(url, headers={
            'Authorization': 'Bearer ' + token,
            'Accept': 'application/vnd.github+json',
            'User-Agent': UA})
        try:
            with urllib.request.urlopen(req, timeout=25) as r:
                d = json.loads(r.read().decode('utf-8', 'replace'))
        except Exception as e:  # noqa: BLE001
            print('تعذّر قراءة حالة البناء: %s' % str(e)[:80], file=sys.stderr)
            return None
        last = (d.get('status'), (d.get('commit') or '')[:8])
        if last[0] != 'building':
            return last
        time.sleep(poll)
    return last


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
        problems.append(f'Location بيوصّل على {norm(loc)} مش الهدف')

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
    ap.add_argument('--retries', type=int, default=3, help='عدد المحاولات للزوج الفاشل (افتراضي ٣)')
    ap.add_argument('--retry-delay', type=int, default=30, help='ثواني بين المحاولات (افتراضي ٣٠)')
    ap.add_argument('--wait-build', action='store_true', help='استنى بناء GitHub Pages يخلص قبل الفحص')
    ap.add_argument('--repo', default='contract-attorney-site/contract-templates-ar')
    ap.add_argument('--token-file', help='ملف فيه GitHub token (أو من GITHUB_TOKEN)')
    ap.add_argument('--no-cache-bust', action='store_true')
    a = ap.parse_args()

    global NO_CACHE
    NO_CACHE = not a.no_cache_bust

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

    if a.wait_build:
        tok = ''
        if a.token_file:
            try:
                tok = open(a.token_file, encoding='utf-8').read().strip()
            except OSError as e:
                print('تعذّر قراءة ملف التوكن: %s' % str(e)[:60], file=sys.stderr)
        tok = tok or os.environ.get('GITHUB_TOKEN', '')
        st = wait_for_pages_build(a.repo, tok)
        print('بناء Pages: %s' % (st,), file=sys.stderr)

    with ThreadPoolExecutor(max_workers=10) as ex:
        results = list(ex.map(check, pairs))
    bad = [r for r in results if not r['ok']]

    attempt = 1
    while bad and attempt < max(1, a.retries):
        attempt += 1
        print('محاولة %d/%d: %d زوج فاشل — استنى %d ثانية وأعيد'
              % (attempt, a.retries, len(bad), a.retry_delay), file=sys.stderr)
        time.sleep(a.retry_delay)
        with ThreadPoolExecutor(max_workers=10) as ex:
            retried = list(ex.map(check, [{'source': r['source'], 'target': r['target']} for r in bad]))
        fixed = {r['source']: r for r in retried if r['ok']}
        for r in results:
            if r['source'] in fixed:
                r.update(fixed[r['source']])
                r['attempts'] = attempt
        bad = [r for r in results if not r['ok']]
    for r in bad:
        r['attempts'] = a.retries
        r['problems'] = list(r['problems']) + ['لسه فاشل بعد %d محاولات بفاصل %d ثانية' % (a.retries, a.retry_delay)]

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
