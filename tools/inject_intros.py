#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يحقن التمهيد الفريد في الصفحة بعد الـlede.

    python3 tools/inject_intros.py --dry          # يقيس بس
    python3 tools/inject_intros.py                # يكتب

المصدر: src/intros/<slug>.json = {"paras": ["...", "..."]}
أو src/intros/_samples.json = {"<slug>": ["...", "..."]}
"""
import os, re, sys, json, glob, html

ROOT = '/tmp/live4'
os.chdir(ROOT)
MARK = '<!-- intro-v1 -->'


def load_all():
    data = {}
    for f in glob.glob('src/intros/**/*.json', recursive=True):
        if os.path.basename(f).startswith('_'):
            d = json.load(open(f, encoding='utf-8'))
            for k, v in d.items():
                if not k.startswith('_') and isinstance(v, list):
                    data[k] = v
        else:
            slug = os.path.basename(f)[:-5]
            parent = os.path.basename(os.path.dirname(f))
            if parent and parent != 'intros':
                slug = parent + '/' + slug
            d = json.load(open(f, encoding='utf-8'))
            data[slug] = d.get('paras', d if isinstance(d, list) else [])
    return data


def find_anchor(s):
    m = re.search(r'<p class="lede">.*?</p>', s, re.S)
    if m:
        return m.end()
    m = re.search(r'<p[^>]*>[^<]*هذا المقال[^<]*</p>', s)
    if m:
        return m.end()
    h1 = re.search(r'</h1>', s)
    if not h1:
        h2 = re.search(r'<h2', s)
        return h2.start() if h2 else None
    m = re.search(r'<p[^>]*>.*?</p>', s[h1.end():], re.S)
    if m:
        return h1.end() + m.end()
    h2 = re.search(r'<h2', s)
    if h2:
        return h2.start()
    return None


def apply(slug, paras, dry=False):
    p = slug + '.html'
    if not os.path.exists(p):
        return 'مفيش صفحة'
    s = open(p, encoding='utf-8').read()
    if MARK in s:
        return 'عنده تمهيد'
    pos = find_anchor(s)
    if pos is None:
        return 'مفيش موضع'
    block = MARK + '\n<div class="intro">' + ''.join('<p>%s</p>' % html.escape(x) for x in paras) + '</div>'
    if not dry:
        open(p, 'w', encoding='utf-8').write(s[:pos] + '\n' + block + s[pos:])
    return 'اتكتب' if not dry else 'جاهز'


def main():
    dry = '--dry' in sys.argv
    data = load_all()
    rows = []
    for slug, paras in sorted(data.items()):
        w = len(' '.join(paras).split())
        rows.append((slug, w, apply(slug, paras, dry)))
    for r in rows:
        print('%-30s %3d كلمة  %s' % r)
    print('الإجمالي:', len(rows))


if __name__ == '__main__':
    main()
