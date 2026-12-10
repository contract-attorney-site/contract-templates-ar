#!/usr/bin/env python3
"""Inject the cookie-consent script tag into every HTML page that lacks it.

Rules (owner decisions, 2026-12-10):
  * Every HTML page must load /assets/cookie-consent.js with the same tag the
    covered pages use:  <script src="/assets/cookie-consent.js?v=<key>" defer></script>
  * Ownership-verification files are NEVER touched. That is a RULE, not a
    one-file exception: any file whose name looks like a search-engine
    verification file, or whose whole body is a verification token, is skipped.
    Search engines fetch these files and compare the exact bytes; adding a
    script to one breaks verification.
  * The tag goes inside <body>, immediately before the last </body>, so it
    lands in the page's trailing script block like the covered pages.

Usage:
  python3 .github/internal/guard/inject_consent.py            # write
  python3 .github/internal/guard/inject_consent.py --check    # report only
"""
import os
import re
import sys

TAG = '<script src="/assets/cookie-consent.js?v=7f41b8f3" defer></script>'
MARK = 'cookie-consent.js'

# name-based verification files
VERIFY_NAME = re.compile(
    r'^(?:google|yandex|bing|msvalidate|baidu|pinterest|alexa|yandexwebmaster|'
    r'site-verification|verification)[A-Za-z0-9._-]*\.html?$',
    re.I,
)
# body-based verification files: whole visible body is one token line
VERIFY_BODY = re.compile(
    r'^(?:google-site-verification|yandex-verification|msvalidate\.01|'
    r'baidu-site-verification|p:domain_verify|shopify-verification|'
    r'facebook-domain-verification|site-verification)\s*[:=]\s*\S+$',
    re.I,
)


def visible_text(html):
    s = re.sub(r'<!--.*?-->', ' ', html, flags=re.S)
    s = re.sub(r'<script.*?</script>', ' ', s, flags=re.S | re.I)
    s = re.sub(r'<style.*?</style>', ' ', s, flags=re.S | re.I)
    s = re.sub(r'<[^>]*>', ' ', s)
    return ' '.join(s.split())


def is_verification(path, html):
    name = os.path.basename(path)
    if VERIFY_NAME.match(name):
        return 'name'
    txt = visible_text(html)
    if len(txt) <= 200 and VERIFY_BODY.match(txt):
        return 'body'
    return None


def pages(root='.'):
    out = []
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in ('.git', 'node_modules')]
        for f in files:
            if f.endswith('.html') or f.endswith('.htm'):
                out.append(os.path.join(dirpath, f))
    return sorted(out)


def main():
    check = '--check' in sys.argv
    total = withtag = fixed = 0
    verify = []
    problems = []
    for p in pages('.'):
        html = open(p, encoding='utf-8', errors='replace', newline='').read()
        total += 1
        if MARK in html:
            withtag += 1
            continue
        v = is_verification(p, html)
        if v:
            verify.append((p, v))
            continue
        if check:
            problems.append(p)
            continue
        low = html.lower()
        i = low.rfind('</body>')
        if i < 0:
            problems.append(p)
            continue
        new = html[:i] + TAG + '\n' + html[i:]
        open(p, 'w', encoding='utf-8', newline='').write(new)
        fixed += 1

    print('pages=%d with_tag=%d injected=%d verification_skipped=%d problems=%d'
          % (total, withtag, fixed, len(verify), len(problems)))
    for p, why in verify:
        print('  verification (%s): %s' % (why, p))
    for p in problems[:20]:
        print('  problem: %s' % p)
    if check:
        print('CHECK: %s' % ('FAIL' if problems else 'OK'))
        return 1 if problems else 0
    return 0


if __name__ == '__main__':
    sys.exit(main())
