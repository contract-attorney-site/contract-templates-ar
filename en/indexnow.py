#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""indexnow.py — tell IndexNow (Bing, Yandex, Seznam) that pages changed.

Google does not use IndexNow; this reaches only the engines that do.
Submit the pages a push actually changed, not the whole site: a daily blast of
every URL is noise and gets filtered.

The key file lives at the repo root as <key>.txt and must stay there, because
IndexNow verifies ownership by fetching https://<host>/<key>.txt

  python3 en/indexnow.py --paths -        # repo-relative paths on stdin (git diff)
  python3 en/indexnow.py URL [URL ...]    # explicit URLs
  python3 en/indexnow.py --all            # every URL in sitemap.xml
"""
import json
import os
import re
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOST = 'arabiccontracts.com'
ENDPOINT = 'https://api.indexnow.org/indexnow'
BATCH = 10000


def key():
    for name in sorted(os.listdir(ROOT)):
        if re.fullmatch(r'[0-9a-f]{32}\.txt', name):
            with open(os.path.join(ROOT, name), encoding='utf-8') as fh:
                if fh.read().strip() == name[:-4]:
                    return name[:-4]
    raise SystemExit('no IndexNow key file at the repo root')


def url_for(rel):
    rel = rel.strip().lstrip('./')
    if not rel or rel.endswith('/'):
        return None
    if rel.endswith('index.html'):
        rel = rel[:-len('index.html')]
    return 'https://%s/%s' % (HOST, rel)


def sitemap_urls():
    raw = open(os.path.join(ROOT, 'sitemap.xml'), encoding='utf-8').read()
    return [u.strip() for u in re.findall(r'<loc>\s*([^<\s]+)\s*</loc>', raw)]


def post(urls, k):
    body = json.dumps({'host': HOST, 'key': k,
                       'keyLocation': 'https://%s/%s.txt' % (HOST, k),
                       'urlList': urls}).encode()
    req = urllib.request.Request(ENDPOINT, data=body,
                                 headers={'Content-Type': 'application/json; charset=utf-8'})
    with urllib.request.urlopen(req, timeout=60) as res:
        return res.status


def main():
    args = sys.argv[1:]
    if not args:
        raise SystemExit(__doc__)
    if args[0] == '--all':
        urls = sitemap_urls()
    elif args[0] == '--paths':
        src = sys.stdin if args[1:2] == ['-'] else open(args[1], encoding='utf-8')
        urls = [u for u in (url_for(l) for l in src if l.strip().endswith('.html')) if u]
    else:
        urls = args
    urls = sorted(set(urls))
    if not urls:
        print('nothing to submit')
        return
    k = key()
    for i in range(0, len(urls), BATCH):
        chunk = urls[i:i + BATCH]
        print('POST %d urls -> %s' % (len(chunk), post(chunk, k)))
    print('submitted %d urls' % len(urls))


if __name__ == '__main__':
    main()
