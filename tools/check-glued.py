#!/usr/bin/env python3
"""Gate: no glued words.

A separator between two words used to be hidden with `font-size:0`. When the
words either side are links, hiding the separator welds them together:
"قانونية" + "مصرية" renders as "قانونيةمصرية" - a wrong word, not a hidden dot.
This bit us twice in the footer ("قانونيةمصرية", "الموقعالرئيسى").

Rules:
  1. FAIL  an inline `font-size:0` on an element that has visible text.
           That is text hidden in the markup, which nobody can read.
  2. FAIL  a CSS rule that zeroes the font size of a separator element
           (class or id named sep / dot / middot / bull / divider / dash).
  3. FAIL  a stylesheet that zeroes the font size of a wrapper that holds
           links, while the same stylesheet never gives links real spacing
           (margin-inline / margin / gap). Without spacing, adjacent links
           render welded together.

Exit 1 on any violation. Run from the repo root; pass a directory as argv[1]
(default: the repo root).
"""
import os
import re
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(
    os.path.dirname(os.path.abspath(__file__)))

SEP_NAME = re.compile(r'(sep|dot|middot|bull|divider|dash|slash)', re.I)
INLINE_ZERO = re.compile(r'style="[^"]*font-size:\s*0[^";]*[^"]*"', re.I)
CSS_RULE = re.compile(r'([^{}]+)\{([^{}]*)\}', re.S)
CSS_COMMENT = re.compile(r'/\*.*?\*/', re.S)
ZERO_DECL = re.compile(r'font-size:\s*0(px)?\s*(!important)?\s*(;|$)', re.I)
SPACING = re.compile(r'(margin-inline|margin-left|margin-right|margin:|gap|word-spacing|column-gap)', re.I)


def html_files():
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in ('.git', 'node_modules')]
        for f in files:
            if f.endswith('.html'):
                yield os.path.join(base, f)


def css_files():
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in ('.git', 'node_modules')]
        for f in files:
            if f.endswith('.css'):
                yield os.path.join(base, f)


def rel(p):
    return os.path.relpath(p, ROOT)


def check_inline():
    bad = []
    for path in html_files():
        try:
            s = open(path, encoding='utf-8', errors='ignore').read()
        except OSError:
            continue
        for m in INLINE_ZERO.finditer(s):
            tail = s[m.end():m.end() + 120]
            text = re.sub(r'<[^>]*>.*', '', tail, flags=re.S).strip().lstrip('>').strip()
            if text:
                bad.append('%s: inline font-size:0 on "%s"' % (rel(path), text[:40]))
                if len(bad) >= 10:
                    return bad
    return bad


def check_separator_rule():
    bad = []
    for path in css_files():
        s = CSS_COMMENT.sub('', open(path, encoding='utf-8', errors='ignore').read())
        for sel, body in CSS_RULE.findall(s):
            if not ZERO_DECL.search(body):
                continue
            sel = ' '.join(sel.split())
            if SEP_NAME.search(sel):
                bad.append('%s: font-size:0 on separator selector "%s"' % (rel(path), sel[:70]))
    return bad[:10]


def check_wrapper_without_spacing():
    """A stylesheet that zeroes a link wrapper must also give links real spacing."""
    bad = []
    for path in css_files():
        s = CSS_COMMENT.sub('', open(path, encoding='utf-8', errors='ignore').read())
        zeroed = []
        for sel, body in CSS_RULE.findall(s):
            if ZERO_DECL.search(body):
                sel = ' '.join(sel.split())
                if re.search(r'\b(p|ul|ol|div|nav|li|span)\b', sel, re.I):
                    zeroed.append(sel)
        if not zeroed:
            continue
        if SPACING.search(s):
            continue
        bad.append('%s: zeroes %d link wrapper(s) with no link spacing rule, e.g. "%s"'
                   % (rel(path), len(zeroed), zeroed[0][:60]))
    return bad[:10]


def main():
    problems = []
    problems += check_inline()
    problems += check_separator_rule()
    problems += check_wrapper_without_spacing()
    if problems:
        print('check-glued: FAIL - %d problem(s)' % len(problems))
        for p in problems:
            print('  ' + p)
        return 1
    print('check-glued: OK - no hidden separators, no zeroed text, every zeroed wrapper has link spacing')
    return 0


if __name__ == '__main__':
    sys.exit(main())
