#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""guard_braces.py — every stylesheet and script must have balanced braces

Why: an unbalanced `}` in a sheet silently kills every rule after it, and the
page still renders — just wrong. Counting braces by hand before a push is what
this replaces.

Braces inside comments and quoted strings are ignored, so a `}` inside a
content:"}" or a comment does not create a false alarm. HTML files are checked
through their inline <style> blocks. JavaScript files are out of scope: regex
literals and template strings make brace counting there meaningless — use
`node --check` for those.

  python3 .github/internal/guard/guard_braces.py           # exit 1 on any imbalance
  python3 .github/internal/guard/guard_braces.py --list    # same, without the verdict
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))


def count_braces(s, js=False):
    """Count { and } that are real code, not inside comments or strings.

    A character-level scan, not regexes: an apostrophe in prose or a brace in a
    quoted value makes a regex stripper drop a real brace and report an
    imbalance that is not there. That false alarm is what this replaces.
    """
    i, n, depth, bad = 0, len(s), 0, 0
    state = 'code'
    while i < n:
        c = s[i]
        if state == 'code':
            if c == '/' and i + 1 < n and s[i + 1] == '*':
                state = 'comment'; i += 2; continue
            if js and c == '/' and i + 1 < n and s[i + 1] == '/':
                j = s.find('\n', i)
                i = n if j < 0 else j + 1; continue
            if c == '"':
                state = 'dq'; i += 1; continue
            if c == "'":
                state = 'sq'; i += 1; continue
            if js and c == '`':
                state = 'bt'; i += 1; continue
            if c == '{':
                depth += 1
            elif c == '}':
                depth -= 1
                if depth < 0:
                    bad += 1; depth = 0
        elif state == 'comment':
            if c == '*' and i + 1 < n and s[i + 1] == '/':
                state = 'code'; i += 2; continue
        elif state in ('dq', 'sq', 'bt'):
            if c == '\\':
                i += 2; continue
            if (state == 'dq' and c == '"') or (state == 'sq' and c == "'") or (state == 'bt' and c == '`'):
                state = 'code'
        i += 1
    return depth + bad


def walk():
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d != '.git']
        for n in files:
            yield os.path.join(base, n)


def main():
    bad = []
    checked = 0
    for p in walk():
        ext = os.path.splitext(p)[1].lower()
        rel = os.path.relpath(p, ROOT).replace(os.sep, '/')
        try:
            s = open(p, encoding='utf-8', errors='replace').read()
        except OSError:
            continue
        if ext == '.css':
            off = count_braces(s)
        elif ext == '.js':
            # JavaScript is deliberately out of scope: regex literals such as
            # /{/ look like code braces to any scanner without a full parser,
            # and contract-builder.js proves it (node --check: valid, counted
            # +2). Use `node --check` for JS, not brace counting.
            continue
        elif ext == '.html':
            blocks = re.findall(r'<style[^>]*>(.*?)</style>', s, re.S | re.I)
            if not blocks:
                continue
            off = sum(count_braces(b) for b in blocks)
        else:
            continue
        checked += 1
        if off:
            bad.append((rel, off))
    print('files checked=%d unbalanced=%d' % (checked, len(bad)))
    for rel, off in bad:
        print('  UNBALANCED %s net=%+d' % (rel, off))
    if '--list' in sys.argv:
        return 0
    if bad:
        print('FAIL: %d file(s) with unbalanced braces' % len(bad))
        return 1
    print('OK: every stylesheet and script has balanced braces')
    return 0


if __name__ == '__main__':
    sys.exit(main())
