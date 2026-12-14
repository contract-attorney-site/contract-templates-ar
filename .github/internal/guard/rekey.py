#!/usr/bin/env python3
"""Rekey every local asset `?v=` cache-buster in every HTML file to the current
file hash (first 8 hex of sha256).

Why: a stale key means a returning visitor keeps the old JS/CSS from their own
browser cache under that URL, so a fixed script never reaches them. The same
applies to downloadable files: a docx/pdf link with no ?v= at all means a
visitor who downloaded the old version can keep getting it from cache after the
file is replaced.

Run it as the LAST step after any change to an asset.

  python3 .github/internal/guard/rekey.py            # rewrite in place
  python3 .github/internal/guard/rekey.py --check    # exit 1 if any stale key
"""
import hashlib, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
REF = re.compile(r'="([^"]*?)\?v=([0-9a-f]{6,40})([^"]*)"')
# assets that MUST always carry a ?v=: a known asset loaded with no key at all is
# a defect, not a page that is out of scope
KNOWN = {'style.css', 'en.css', 'mobile-fixes-v2.css', 'cookie-consent.js',
         'dl-track.js', 'contract-design.css', 'home-ds.css', 'ac-blocks.css',
         'adsterra-auto.js', 'adsterra-fix.css'}
BARE_ASSET = re.compile(r'="([^"]*?\.(?:css|js))(#[^"]*)?"', re.I)
# local downloadable files (docx/pdf) that carry NO ?v= at all
BARE = re.compile(r'="([^"]*?\.(?:docx|pdf))(#[^"]*)?"', re.I)
HASHES = {}


def digest(rel):
    if rel not in HASHES:
        try:
            with open(os.path.join(ROOT, rel), 'rb') as fh:
                HASHES[rel] = hashlib.sha256(fh.read()).hexdigest()[:8]
        except OSError:
            HASHES[rel] = None
    return HASHES[rel]


def resolve(page_dir, ref):
    if '://' in ref or ref.startswith('//') or ref.startswith('data:') or ref.startswith('#'):
        return None
    if ref.startswith('/'):
        rel = ref.lstrip('/')
    else:
        rel = os.path.relpath(os.path.normpath(os.path.join(page_dir, ref)), ROOT)
    if rel.startswith('..'):
        return None
    return rel.replace(os.sep, '/')


def main():
    check = '--check' in sys.argv
    pages = []
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d != '.git']
        for name in files:
            if name.endswith('.html'):
                pages.append(os.path.join(base, name))
    pages.sort()

    total_refs = stale_refs = 0
    pages_with_refs = pages_stale = 0
    stale_pages = {}
    stale_assets = {}
    details = []
    for page in pages:
        with open(page, encoding='utf-8', errors='surrogateescape') as fh:
            src = fh.read()
        page_dir = os.path.dirname(page)
        changed = False
        page_had_stale = False

        def sub(m):
            nonlocal total_refs, stale_refs, changed, page_had_stale
            ref, old, tail = m.group(1), m.group(2), m.group(3)
            rel = resolve(page_dir, ref)
            if rel is None:
                return m.group(0)
            new = digest(rel)
            if new is None:
                return m.group(0)
            total_refs += 1
            if new == old:
                return m.group(0)
            stale_refs += 1
            page_had_stale = True
            changed = True
            stale_assets[rel] = stale_assets.get(rel, 0) + 1
            details.append((os.path.relpath(page, ROOT).replace(os.sep, '/'), rel, old, new))
            return '="%s?v=%s%s"' % (ref, new, tail)

        out = REF.sub(sub, src)

        def sub_bare(m):
            nonlocal total_refs, stale_refs, changed, page_had_stale
            ref, frag = m.group(1), m.group(2) or ''
            rel = resolve(page_dir, ref)
            if rel is None:
                return m.group(0)
            new = digest(rel)
            if new is None:
                return m.group(0)
            total_refs += 1
            stale_refs += 1
            page_had_stale = True
            changed = True
            stale_assets[rel] = stale_assets.get(rel, 0) + 1
            details.append((os.path.relpath(page, ROOT).replace(os.sep, '/'), rel, 'none', new))
            return '="%s?v=%s%s"' % (ref, new, frag)

        out = BARE.sub(sub_bare, out)

        def sub_asset(m):
            nonlocal total_refs, stale_refs, changed, page_had_stale
            ref, frag = m.group(1), m.group(2) or ''
            if os.path.basename(ref) not in KNOWN:
                return m.group(0)
            rel = resolve(page_dir, ref)
            if rel is None:
                return m.group(0)
            new = digest(rel)
            if new is None:
                return m.group(0)
            total_refs += 1
            stale_refs += 1
            page_had_stale = True
            changed = True
            stale_assets[rel] = stale_assets.get(rel, 0) + 1
            details.append((os.path.relpath(page, ROOT).replace(os.sep, '/'), rel, 'no-key', new))
            return '="%s?v=%s%s"' % (ref, new, frag)

        out = BARE_ASSET.sub(sub_asset, out)
        if total_refs or True:
            pass
        relpage = os.path.relpath(page, ROOT).replace(os.sep, '/')
        if page_had_stale:
            pages_stale += 1
            stale_pages[relpage] = True
            if check and len(stale_pages) <= 40:
                pass
        if changed and not check:
            with open(page, 'w', encoding='utf-8', errors='surrogateescape') as fh:
                fh.write(out)

    # second pass just to count pages that carry at least one ref
    for page in pages:
        with open(page, encoding='utf-8', errors='surrogateescape') as fh:
            if REF.search(fh.read()):
                pages_with_refs += 1

    print('html_files=%d pages_with_vrefs=%d' % (len(pages), pages_with_refs))
    print('refs=%d stale_refs=%d stale_pages=%d' % (total_refs, stale_refs, pages_stale))
    for rel in sorted(stale_assets, key=lambda k: -stale_assets[k]):
        print('  stale %-32s %d refs -> %s' % (rel, stale_assets[rel], digest(rel)))
    if check:
        for page, rel, old, new in details[:40]:
            print('  STALE %s  %s  written=%s  correct=%s' % (page, rel, old, new))
        if len(details) > 40:
            print('  ... and %d more stale refs' % (len(details) - 40))
        if pages_stale:
            print('FAIL: %d page(s) carry an old key or load a known asset with no key' % pages_stale)
            return 1
        print('OK: every ?v= matches its file')
    return 0


if __name__ == '__main__':
    sys.exit(main())
