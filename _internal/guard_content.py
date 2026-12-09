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


CONT = re.compile(r'<(/?)(section|div|article)\b[^>]*>', re.S)


def container(raw):
    """نص حاوية العقد وحدها (#contract-fulltext) — None لو الصفحة مالهاش حاوية."""
    i = raw.find('id="contract-fulltext"')
    if i < 0:
        return None
    start = raw.rfind('<', 0, i)
    depth = 0
    for m in CONT.finditer(raw, start):
        depth += 1 if m.group(1) == '' else -1
        if depth == 0:
            return tc(raw[start:m.end()])
    return tc(raw[start:])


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
cont_rows = []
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
    ca, cb = container(old), container(new)
    if ca is None:
        cont_rows.append((p, None, None, 'no-container'))
    elif cb is None:
        cont_rows.append((p, ca, 0, 'container-removed'))
        fails.append((p + ' [container]', ca, 0, 100))
    else:
        d = round(100 * (ca - cb) / ca) if ca else 0
        cont_rows.append((p, ca, cb, d))
        if ca and (cb == 0 or (ca - cb) / ca > 0.10):
            fails.append((p + ' [container]', ca, cb, d))

print('صفحات مفحوصة:', len([p for p, c in paths.items() if c != '??']), '| جديدة:', len([p for p, c in paths.items() if c == '??']), '| إخفاقات:', len(fails))
withc = [r for r in cont_rows if r[1] is not None]
print('حاوية العقد: %d صفحة بحاوية | %d صفحة بلا حاوية (متخطاة)' % (len(withc), len(cont_rows) - len(withc)))
for r in sorted(withc, key=lambda x: (x[3] if isinstance(x[3], int) else 0))[:8]:
    print('  CONTAINER %s  %s -> %s  (%s%%)' % (r[0], r[1], r[2], r[3]))
for f in fails[:40]:
    print('  FAIL %s  %d -> %d  (-%d%%)' % f)
sys.exit(1 if fails else 0)
