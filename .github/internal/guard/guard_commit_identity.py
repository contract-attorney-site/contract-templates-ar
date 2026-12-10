#!/usr/bin/env python3
"""Fail when a commit on main is not authored by the gate identity.

Every push to main must be made by the gate. A commit authored or committed by
anything else is an ERROR: a hand-made commit, a second tool, or a local git
config that drifted (name/email set per commit instead of by the gate). The
allowlist lives in commit-identity.json next to this file.

Merge commits are reported and skipped: their content is the commits they
merge, which are checked on their own.

  python3 .github/internal/guard/guard_commit_identity.py                  # HEAD
  python3 .github/internal/guard/guard_commit_identity.py --range A..B
  python3 .github/internal/guard/guard_commit_identity.py --range A..B --root .
"""
import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = os.path.join(HERE, 'commit-identity.json')
SEP = '\x1f'


def git(root, *args):
    p = subprocess.run(['git', '-C', root] + list(args),
                       capture_output=True, text=True)
    if p.returncode != 0:
        sys.stderr.write(p.stderr)
        sys.exit(2)
    return p.stdout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--range', default='-1',
                    help='git revision range, e.g. A..B; default is HEAD only')
    ap.add_argument('--root', default=os.path.abspath(
        os.path.join(HERE, '..', '..', '..')))
    a = ap.parse_args()

    cfg = json.load(open(CFG, encoding='utf-8'))
    allowed = set(cfg['allowed'])
    gate = cfg.get('gate', '')

    fmt = SEP.join(['%H', '%P', '%an', '%ae', '%cn', '%ce', '%s'])
    out = git(a.root, 'log', '--no-color', '--format=' + fmt, a.range)

    checked = merges = 0
    bad = []
    for line in out.splitlines():
        if not line.strip():
            continue
        sha, parents, an, ae, cn, ce, subject = line.split(SEP, 6)
        if len(parents.split()) > 1:
            merges += 1
            continue
        checked += 1
        author = '%s <%s>' % (an, ae)
        committer = '%s <%s>' % (cn, ce)
        if author not in allowed or committer not in allowed:
            bad.append((sha, author, committer, subject))

    print('commits checked=%d  merge(skipped)=%d  gate=%s'
          % (checked, merges, gate or '(unset)'))
    for sha, author, committer, subject in bad:
        print('ERROR %s' % sha[:10])
        print('      author    %s' % author)
        if committer != author:
            print('      committer %s' % committer)
        print('      subject   %s' % subject[:90])
    if bad:
        print('\nFAIL: %d commit(s) not made by the gate identity. '
              'Recommit with the gate identity (see commit-identity.json).'
              % len(bad))
        sys.exit(1)
    print('OK: every commit in the range is authored and committed by the gate')


if __name__ == '__main__':
    main()
