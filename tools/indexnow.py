#!/usr/bin/env python3
"""IndexNow — يبلّغ Bing وYandex بالصفحات الجديدة أو المتغيّرة بعد كل نشر.

    python3 tools/indexnow.py                     # الصفحات المتغيّرة في آخر كوميت
    python3 tools/indexnow.py --urls a b c        # لينكات محددة (للتجربة)
    python3 tools/indexnow.py --dry-run           # يعرض اللي هيتبعت من غير ما يبعت

المفتاح في ملف `<key>.txt` في جذر الريبو (لازم يبقى متاح على https://arabiccontracts.com/<key>.txt).
"""
import json
import os
import re
import subprocess
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOST = 'arabiccontracts.com'
BASE = 'https://' + HOST
ENDPOINT = 'https://api.indexnow.org/indexnow'
MAX_URLS = 10000


def key():
    for f in os.listdir(ROOT):
        if re.fullmatch(r'[0-9a-f]{32}\.txt', f):
            return f[:-4]
    raise SystemExit('مفيش ملف مفتاح IndexNow في جذر الريبو')


def url_for(rel):
    if rel == 'index.html':
        return BASE + '/'
    if rel.endswith('/index.html'):
        return BASE + '/' + rel[:-len('index.html')]
    return BASE + '/' + rel


def changed_urls():
    """صفحات HTML المتغيّرة في آخر كوميت."""
    try:
        out = subprocess.run(['git', '-C', ROOT, 'diff', '--name-only', 'HEAD~1', 'HEAD'],
                             capture_output=True, text=True, check=True).stdout
    except subprocess.CalledProcessError:
        return []
    urls = []
    for line in out.splitlines():
        line = line.strip()
        if not line.endswith('.html'):
            continue
        if line.startswith(('files/', 'en/files/', 'tools/', 'assets/')):
            continue
        if not os.path.isfile(os.path.join(ROOT, line)):
            continue  # اتحذفت
        urls.append(url_for(line))
    return sorted(set(urls))


def submit(urls, k):
    payload = {
        'host': HOST,
        'key': k,
        'keyLocation': f'{BASE}/{k}.txt',
        'urlList': urls[:MAX_URLS],
    }
    req = urllib.request.Request(
        ENDPOINT,
        data=json.dumps(payload).encode('utf-8'),
        headers={'Content-Type': 'application/json; charset=utf-8'},
        method='POST',
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.read().decode('utf-8', 'replace')[:300]
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode('utf-8', 'replace')[:300]
    except Exception as e:  # noqa: BLE001
        return 0, str(e)[:300]


def main():
    args = sys.argv[1:]
    k = key()
    if '--urls' in args:
        i = args.index('--urls')
        urls = [u if u.startswith('http') else BASE + '/' + u.lstrip('/') for u in args[i + 1:]]
    else:
        urls = changed_urls()
    if not urls:
        print('مفيش لينكات جديدة أو متغيّرة — مش هيتبعت حاجة')
        return 0
    print(f'IndexNow: {len(urls)} لينك · keyLocation={BASE}/{k}.txt')
    if '--dry-run' in args:
        for u in urls[:20]:
            print('  ', u)
        return 0
    status, body = submit(urls, k)
    print(f'الرد: HTTP {status} {body}')
    return 0 if status in (200, 202) else 1


if __name__ == '__main__':
    sys.exit(main())
