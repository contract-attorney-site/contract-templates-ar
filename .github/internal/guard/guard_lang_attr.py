#!/usr/bin/env python3
"""Fail if any HTML file in the repo has no lang attribute on its <html> tag.

Why: font and language rules get scoped with :lang(ar) / html[lang="en"]. A page
with no lang on <html> silently falls outside every one of those rules and
renders with the wrong family - while returning 200 and passing every count.
The repo tree is the only place this can be seen: pages that appear in no
sitemap are never fetched by a live crawl.

  python3 .github/internal/guard/guard_lang_attr.py     # exit 1 on a missing lang
"""
import os, re, sys

HTML_OPEN = re.compile(r'<html\b[^>]*>', re.I)
LANG = re.compile(r'\blang\s*=\s*["\']?[A-Za-z]', re.I)
# ownership-verification files are never pages: no <html>, and their bytes must
# stay exactly as the search engine issued them (same rule as inject_consent.py)
VERIFY_NAME = re.compile(
    r'^(?:google|yandex|bing|msvalidate|baidu|pinterest|alexa|yandexwebmaster|'
    r'site-verification|verification)[A-Za-z0-9._-]*\.html?$', re.I)


def main():
    root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
    total = 0
    bad = []
    skipped = []
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d != '.git']
        for name in sorted(files):
            if not name.endswith('.html'):
                continue
            total += 1
            path = os.path.join(base, name)
            if VERIFY_NAME.match(name):
                skipped.append(name)
                continue
            with open(path, encoding='utf-8', errors='replace') as fh:
                src = fh.read()
            m = HTML_OPEN.search(src)
            if not m or not LANG.search(m.group(0)):
                bad.append(os.path.relpath(path, root).replace(os.sep, '/'))
    print('html_files=%d missing_lang=%d verification_skipped=%d' % (total, len(bad), len(skipped)))
    for p in bad:
        print('  NO-LANG %s' % p)
    if bad:
        print('FAIL: %d page(s) have no lang on <html>; :lang() rules skip them silently' % len(bad))
        return 1
    print('OK: every page declares a lang on <html>')
    return 0


if __name__ == '__main__':
    sys.exit(main())
