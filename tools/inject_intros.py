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
    for f in glob.glob('src/intros/*.json'):
        if os.path.basename(f).startswith('_'):
            d = json.load(open(f, encoding='utf-8'))
            for k, v in d.items():
                if not k.startswith('_') and isinstance(v, list):
                    data[k] = v
        else:
            slug = os.path.basename(f)[:-5]
            d = json.load(open(f, encoding='utf-8'))
            data[slug] = d.get('paras', d if isinstance(d, list) else [])
    return data


def apply(slug, paras, dry=False):
    p = slug + '.html'
    if not os.path.exists(p):
        return 'مفيش صفحة'
    s = open(p, encoding='utf-8').read()
    if MARK in s:
        return 'عنده تمهيد'
    block = MARK + '\n<div class="intro">' + ''.join('<p>%s</p>' % html.escape(x) for x in paras) + '</div>'
    m = re.search(r'<p class="lede">.*?</p>', s, re.S)
    if not m:
        # مفيش lede: نحقن بعد سطر التنبيه إن وُجد، وإلا بعد أول فقرة بعد h1
        m = re.search(r'<p[^>]*>[^<]*هذا المقال[^<]*</p>', s)
        if not m:
            h1 = re.search(r'</h1>', s)
            m = re.search(r'<p[^>]*>.*?</p>', s[h1.end():], re.S) if h1 else None
            if m:
                class _M:
                    end = h1.end() + m.end()
                m = _M()
    if not m:
        return 'مفيش موضع'
    if not dry:
        open(p, 'w', encoding='utf-8').write(s[:m.end()] + '\n' + block + s[m.end():])
    return ('اتكتب' if not dry else 'جاهز') + ' | قبل: ' + re.sub(r'\s+', ' ', re.sub('<[^>]+>', ' ', s[max(0, m.end() - 70):m.end()]))[-70:]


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
