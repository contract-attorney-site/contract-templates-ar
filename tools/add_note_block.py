#!/usr/bin/env python3
"""يضيف بلوك الـnote المعتمد (رابط + تنويه) في الصفحات اللي ناقصها.
البلوك مأخوذ حرفيًا من templates/shell.html سطر ١٤٩-١٥١.
موضع الإدراج: قبل <section id="review-proof"> لو موجود، وإلا قبل </main>.
idempotent: بيتخطى أي صفحة فيها class="note".
الاستخدام: python3 tools/add_note_block.py --check | --apply [dirs...]
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLOCK = (
    ' <div class="note"><p style="margin:6px 0 0"><a href="/which-contract.html">'
    'أي عقد أحتاج؟ جرّب دليل الاختيار</a></p>\n'
    ' نماذج إرشادية وليست استشارة قانونية. \n'
    ' </div>\n'
)
DEFAULT_DIRS = ['labor-law-14-2025', 'explained', 'clauses', 'articles', 'encyclopedia', 'namadhij']
ANCHORS = ['<section id="review-proof"', '</main>']


def pages(dirs):
    for d in dirs:
        base = os.path.join(ROOT, d)
        if not os.path.isdir(base):
            print('skip missing dir:', d)
            continue
        for dirpath, _, names in os.walk(base):
            for n in sorted(names):
                if n.endswith('.html'):
                    yield os.path.join(dirpath, n)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    mode = 'apply' if '--apply' in sys.argv else 'check'
    dirs = args or DEFAULT_DIRS
    have = 0
    missing = []
    no_anchor = []
    for p in pages(dirs):
        s = open(p, encoding='utf-8').read()
        if 'class="note"' in s:
            have += 1
            continue
        pos = -1
        for a in ANCHORS:
            pos = s.find(a)
            if pos >= 0:
                break
        if pos < 0:
            no_anchor.append(os.path.relpath(p, ROOT))
            continue
        missing.append(p)
        if mode == 'apply':
            open(p, 'w', encoding='utf-8').write(s[:pos] + BLOCK + s[pos:])
    print('mode:', mode)
    print('pages with the note block:', have)
    print('pages missing it (anchor found):', len(missing))
    print('pages without any anchor:', len(no_anchor))
    for x in no_anchor[:10]:
        print('   no-anchor:', x)
    if mode == 'apply':
        print('applied to', len(missing), 'pages')


if __name__ == '__main__':
    main()
