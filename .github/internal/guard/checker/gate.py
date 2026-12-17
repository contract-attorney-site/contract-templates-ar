#!/usr/bin/env python3
"""Pre-push gate: fail on ANY in-scope error.

Runs check.py over the checkout. Every ERROR row that is in scope stops the
push, whether or not it is listed in known-issues.json: that file no longer
excuses an error, it only labels one as a tracked defect so the report can
separate a regression from a known one. An allowlist that silently passes a
known ERROR empties the gate of its meaning.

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
    ap.add_argument('--changed', action='store_true')
    a = ap.parse_args()
    known = {(i['code'], i['url']) for i in
             json.load(open(os.path.join(HERE, 'known-issues.json'), encoding='utf-8'))['items']}
    tmp = tempfile.NamedTemporaryFile(suffix='.csv', delete=False).name
    subprocess.run([sys.executable, os.path.join(HERE, 'check.py'),
                    '--dir', a.dir, '--csv', tmp], check=False,
                   stdout=subprocess.DEVNULL)
    rows = [r for r in csv.DictReader(open(tmp, encoding='utf-8')) if r['level'] == 'ERROR']
    os.unlink(tmp)
    if a.changed:
        base = os.environ.get('GATE_BASE') or 'HEAD~1'
        diff = subprocess.run(['git', 'diff', '--name-only', base, 'HEAD'],
                              cwd=a.dir, capture_output=True, text=True).stdout
        chg = {f for f in diff.split() if f.endswith('.html')}
        rows = [r for r in rows if r['url'].replace('https://arabiccontracts.com/', '') in chg]
        print('نطاق الفحص: الملفات المتغيّرة بس (%d ملف)' % len(chg))
    new = []
    for r in rows:
        url = r['url'].replace('https://arabiccontracts.com/', '')
        if out_of_scope(url, a.dir):
            continue
        if (r['code'], url) not in known:
            new.append((r['code'], url))
    inscope = [r for r in rows
               if not out_of_scope(r['url'].replace('https://arabiccontracts.com/', ''), a.dir)]
    known_hit = [r for r in inscope if (r['code'], r['url'].replace('https://arabiccontracts.com/', '')) in known]
    print('ERROR rows=%d  in scope=%d  known=%d  new=%d'
          % (len(rows), len(inscope), len(known_hit), len(new)))
    for c, u in sorted(set(new)):
        print('NEW   %-20s %s' % (c, u))
    for c, u in sorted(set((r['code'], r['url'].replace('https://arabiccontracts.com/', '')) for r in known_hit)):
        print('KNOWN %-20s %s' % (c, u))
    if inscope:
        print('\nFAIL: %d in-scope error(s). known-issues.json no longer excuses an ERROR; '
              'fix the defect or delete the rule deliberately.' % len(set((r['code'], r['url']) for r in inscope)))
        sys.exit(1)
    print('OK: no in-scope error')


if __name__ == '__main__':
    main()
