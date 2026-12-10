#!/usr/bin/env python3
"""Pre-push gate: fail on a NEW error only.

Runs check.py over the checkout and compares its ERROR rows with
known-issues.json (accepted, tracked defects). An ERROR whose (code, url)
pair is not in that file stops the push; a known one is reported and ignored.

  python3 .github/internal/guard/checker/gate.py [--dir .]
"""
import argparse, csv, json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))


# Paths that are not product pages, so the product-page rules do not apply to
# them: explanation sub-pages (no docx of their own), template shells, and the
# Google site-verification file.
OUT_OF_SCOPE = ('explained/', 'templates/', 'googled')


def out_of_scope(url, root):
    if url.startswith(OUT_OF_SCOPE):
        return True
    # a meta-refresh stub is a redirect, not a page: no h1, no docx, no text
    path = os.path.join(root, url)
    if os.path.exists(path):
        with open(path, encoding='utf-8', errors='replace') as fh:
            head = fh.read(2000).lower()
        if 'http-equiv="refresh"' in head:
            return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', default=os.path.abspath(os.path.join(HERE, '..', '..', '..')))
    a = ap.parse_args()
    known = {(i['code'], i['url']) for i in
             json.load(open(os.path.join(HERE, 'known-issues.json'), encoding='utf-8'))['items']}
    tmp = tempfile.NamedTemporaryFile(suffix='.csv', delete=False).name
    subprocess.run([sys.executable, os.path.join(HERE, 'check.py'),
                    '--dir', a.dir, '--csv', tmp], check=False,
                   stdout=subprocess.DEVNULL)
    rows = [r for r in csv.DictReader(open(tmp, encoding='utf-8')) if r['level'] == 'ERROR']
    os.unlink(tmp)
    new = []
    for r in rows:
        url = r['url'].replace('https://arabiccontracts.com/', '')
        if out_of_scope(url, a.dir):
            continue
        if (r['code'], url) not in known:
            new.append((r['code'], url))
    inscope = [r for r in rows
               if not out_of_scope(r['url'].replace('https://arabiccontracts.com/', ''), a.dir)]
    print('ERROR rows=%d  in scope=%d  known=%d  new=%d'
          % (len(rows), len(inscope), len(inscope) - len(new), len(new)))
    for c, u in sorted(set(new)):
        print('NEW %-22s %s' % (c, u))
    if new:
        print('\nFAIL: new errors above. Fix them or add them to known-issues.json deliberately.')
        sys.exit(1)
    print('OK: no new error beyond known-issues.json')


if __name__ == '__main__':
    main()
