#!/usr/bin/env python3
"""حاجز فقد النص: يقارن عدد حروف نص كل صفحة HTML بين مرجع (HEAD افتراضيًا) والعمل الحالي.
أي صفحة تنزل أكتر من 10% أو تختفي = فشل، والحاجز يخرج بـ 1 قبل الـpush.
يشمل الملفات المعدّلة والمحذوفة والجديدة (untracked).
الاستخدام: python3 guard_content.py [ref]
"""
import subprocess, re, html, sys, os

R = os.path.dirname(os.path.abspath(__file__))
ref = sys.argv[1] if len(sys.argv) > 1 else 'HEAD'
TAG = re.compile(r'<[^>]+>')
SCRIPT = re.compile(r'<(script|style)\b.*?</\1>', re.S | re.I)


def tc(raw):
    b = SCRIPT.sub(' ', raw)
    b = re.sub(r'<head\b.*?</head>', ' ', b, flags=re.S | re.I)
    return len(re.sub(r'\s+', ' ', html.unescape(TAG.sub(' ', b))).strip())


def git(*a):
    return subprocess.run(['git', '-C', R] + list(a), capture_output=True, text=True).stdout


paths = {}
for line in git('status', '--porcelain').splitlines():
    if len(line) < 4:
        continue
    code, p = line[:2].strip() or '??', line[3:].strip()
    if ' -> ' in p:
        p = p.split(' -> ')[-1]
    if p.endswith('.html'):
        paths[p] = code

fails = []
for p, code in paths.items():
    if code == '??':
        continue
    old = git('show', '%s:%s' % (ref, p))
    path = os.path.join(R, p)
    new = open(path, encoding='utf-8').read() if os.path.exists(path) else ''
    a, b = tc(old), tc(new)
    if a == 0:
        continue
    if b == 0 or (a - b) / a > 0.10:
        fails.append((p, a, b, round(100 * (a - b) / a)))

print('صفحات مفحوصة:', len([p for p, c in paths.items() if c != '??']), '| جديدة:', len([p for p, c in paths.items() if c == '??']), '| إخفاقات:', len(fails))
for f in fails[:40]:
    print('  FAIL %s  %d -> %d  (-%d%%)' % f)
sys.exit(1 if fails else 0)
