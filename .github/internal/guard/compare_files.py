#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة المقارنة: كل docx مقابل نص صفحته، + فحص البنود المقطوعة عند حرف جر.

بيتشاف قبل أى دفع:  python3 .github/internal/guard/compare_files.py
خروج 1 = فيه فرق جديد يوقف الدفع. خروج 0 = نضيف (أو الفروق المعروفة بس).

طريقة المقارنة: كل `(........)` و`.....` بتتحول لرمز واحد § قبل التطبيع،
وبعدها كل فقرة فى الـdocx لازم تتطابق كلمة بكلمة مع نص `id="contract-fulltext"`
فى صفحتها. من غير الرمز، النقط بتتشال و«يومًا» بتسيب كلمة واحدة فالفرق يضيع.
"""
import re, sys, os, json, zipfile, html, glob, subprocess

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
BASELINE = os.path.join(os.path.dirname(__file__), 'known-issues.json')
DIA = re.compile(r'[\u064B-\u0652\u0670\u0640]')
# حروف الجر اللى بعدها لازم تيجى وحدة (يوم/شهر/سنة) — لو البند خلص عندها يبقى مقطوع
PREPS = set('قبل خلال لمدة بعد عن حتى تقل'.split())
TAIL = re.compile(r'\s*\(\s*\.{3,}\s*\)\s*ي(?:و|وً)م[ًا]{1,2}\.\s*$')
# النسخة التانية من نفس العيب: ذيل « (........).» بنقطة بدل كلمة «يومًا».
TAIL_DOT = re.compile(r'\s*\(\s*\.{3,}\s*\)\s*\.\s*$')


def norm(s):
    s = DIA.sub('', s)
    s = re.sub(r'\(\s*\.{3,}\s*\)', ' § ', s)
    s = re.sub(r'\.{3,}', ' § ', s)
    s = re.sub(r'[\u2026]{1,}', ' § ', s)
    s = re.sub(r'\s+', ' ', s)
    return re.sub(r'[^\u0621-\u064A§]', '', s)


def page_text(path):
    h = open(path, encoding='utf-8', errors='ignore').read()
    m = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S)
    page_h1 = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', m.group(1)))).strip() if m else ''
    globals()['_H1'] = page_h1
    i = h.find('id="contract-fulltext"')
    if i < 0:
        return None, None
    j = h.find('</main>', i)
    body = h[i:j]
    return norm(html.unescape(re.sub(r'<[^>]+>', ' ', body))), body


TITLE = re.compile(r'^\s*نموذج\s')


def is_title(p, page_h1):
    if page_h1 and p.strip() == page_h1.strip():
        return True
    return bool(TITLE.match(p)) and not re.match(r'^[٠-٩0-9]{1,2}\s*[-–]', p.strip())


def docx_paras(path):
    x = zipfile.ZipFile(path).read('word/document.xml').decode('utf-8', 'ignore')
    ps = [re.sub(r'<[^>]+>', '', q).strip() for q in re.findall(r'<w:p[ >].*?</w:p>', x, re.S)]
    return [p for p in ps if p]


AR_DIGITS = '٠١٢٣٤٥٦٧٨٩'
NUM = re.compile(r'[0-9٠-٩]+(?:[.,٫][0-9٠-٩]+)?\s*%?')


def numbers(t):
    t = DIA.sub('', t).translate(str.maketrans(AR_DIGITS, '0123456789'))
    return {m.group(0).replace('٫', '.').replace(',', '.').strip() for m in NUM.finditer(t)}


def clause_id(t):
    m = re.match(r'([٠-٩]+[-–][٠-٩]+)', t.strip())
    return m.group(1) if m else '-'


def main():
    known = json.load(open(BASELINE, encoding='utf-8')) if os.path.exists(BASELINE) else {}
    known_mismatch = set(known.get('docx_page_mismatch', []))
    known_nums = set(known.get('docx_number_mismatch', []))
    known_cut = set()  # البنود المقطوعة عند حرف الجر: guard_orphan_blank.py

    docx_files = subprocess.run(['git', 'ls-files', '*.docx'], cwd=ROOT,
                                capture_output=True, text=True).stdout.split()
    mismatches, cut, taildot, numbad = [], [], [], []
    for f in docx_files:
        if not f.startswith('files/'):
            continue
        slug = os.path.basename(f)[:-5]
        pg = os.path.join(ROOT, slug + '.html')
        if not os.path.exists(pg):
            continue
        P, pb = page_text(pg)
        if P is None:
            continue
        Pnum = numbers(html.unescape(re.sub(r'<[^>]+>', ' ', pb)))
        h1 = globals().get('_H1', '')
        for p in docx_paras(os.path.join(ROOT, f)):
            if is_title(p, h1):
                continue
            n = norm(p)
            if len(n) > 25 and n not in P:
                mismatches.append('%s#%s' % (f, clause_id(p)))
            cid = clause_id(p)
            if cid != '-':
                rest = re.sub(r'^\s*[٠-٩0-9]+\s*[-–]\s*[٠-٩0-9]+', '', p)
                want = numbers(rest) - set(cid.split('-'))
                missing = want - Pnum
                if missing:
                    numbad.append('%s#%s#%s' % (f, cid, ','.join(sorted(missing))))
            if TAIL_DOT.search(p) and n not in P:
                base = TAIL_DOT.sub('', p)
                if len(norm(base)) > 25 and norm(base) in P:
                    taildot.append('%s#%s' % (f, clause_id(p)))

    print('extra "(........)." tails (the page lacks them): %d' % len(taildot))
    for x in taildot:
        print('   TAIL-DOT %s' % x)

    new_mis = [x for x in mismatches if x not in known_mismatch]
    new_nums = [x for x in numbad if x not in known_nums]
    new_cut = [x for x in cut if x not in known_cut]

    print('docx numbers: %d clause(s) with a number the page does not show (new: %d)'
          % (len(numbad), len(new_nums)))
    for x in numbad:
        print('   %s %s' % ('NEW ' if x in new_nums else 'known', x))
    print('docx compared: %d' % len([f for f in docx_files if f.startswith('files/')]))
    print('docx vs page mismatches: %d (new: %d)' % (len(mismatches), len(new_mis)))
    for x in mismatches:
        print('   %s %s' % ('NEW ' if x in new_mis else 'known', x))

    if new_mis or taildot or new_nums:
        print('\nSTOP: the push is blocked. Fix the NEW items above or record them in known-issues.json.')
        return 1
    print('\nOK: nothing new. Known items are listed above and stay untouched.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
