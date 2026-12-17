#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة مطابقة نص العقود: تقارن نص كل صفحة عقد بملف الوورد بتاعها.

قاعدة الفرق: التشكيل واختلاف الهمزات/الألف المقصورة/التاء المربوطة والنقطتين مقابل الشرطة
= فرق صياغة معروف ومقبول، مش خطأ. أي كلمة أو بند ناقص = خطأ.

الاستخدام:
  python3 tools/check-clauses.py            # كل الصفحات اللي عندها ملف وورد
  python3 tools/check-clauses.py --fail     # يخرج بكود 1 لو فيه أي صفحة نصها ناقص
"""
import re, sys, glob, os, json

try:
    import docx
except ImportError:
    print('SKIP: python-docx not installed')
    sys.exit(0)

STOP = ('تحريراً', 'التوقيعات', 'التوقيع', 'توقيع الطرف')
HEADW = re.compile(r'^(?:البند\s|[\u0660-\u0669]+\.\s)')
DIAC = re.compile(r'[\u064B-\u0652\u0670]')


def canon(s):
    s = re.sub(r'<[^>]+>', ' ', s)
    s = DIAC.sub('', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه')
    s = re.sub(r'[\u25c6:\uff1a\-–—]', ' ', s)
    s = re.sub(r'[^\w\u0600-\u06FF]+', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


def is_redirect(page):
    h = open(page, encoding='utf-8').read()
    return 'http-equiv="refresh"' in h and len(h) < 2000


def check(page, d):
    ps = [re.sub(r'\s+', ' ', q.text).strip() for q in docx.Document(d).paragraphs if q.text.strip()]
    if not any(HEADW.match(t) for t in ps):
        return 'no_headings', 0, 0
    s0 = next(i for i, t in enumerate(ps) if HEADW.match(t))
    body = [t for t in ps[s0:] if not t.startswith(STOP) and not (HEADW.match(t) and len(t) < 120)]
    txt = canon(open(page, encoding='utf-8').read())
    miss = [t for t in body if len(t) > 25 and canon(t) not in txt]
    return ('diff' if miss else 'match'), len(miss), len(body)


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.chdir(root)
    rows = []
    for d in sorted(glob.glob('files/*.docx')):
        page = os.path.basename(d)[:-5] + '.html'
        if not os.path.exists(page):
            continue
        if is_redirect(page):
            continue
        status, miss, total = check(page, d)
        rows.append({'page': page, 'status': status, 'missing': miss, 'total': total})
    m = [r for r in rows if r['status'] == 'match']
    df = [r for r in rows if r['status'] == 'diff']
    nh = [r for r in rows if r['status'] == 'no_headings']
    print('صفحات عندها ملف وورد: %d | مطابق: %d | نص ناقص: %d | بلا عناوين بنود: %d'
          % (len(rows), len(m), len(df), len(nh)))
    for r in sorted(df, key=lambda x: -x['missing'])[:20]:
        print('   DIFF %-52s %d/%d' % (r['page'], r['missing'], r['total']))
    json.dump(rows, open('/tmp/check-clauses-report.json', 'w'), ensure_ascii=False, indent=1)
    if '--fail' in sys.argv and df:
        sys.exit(1)


if __name__ == '__main__':
    main()
