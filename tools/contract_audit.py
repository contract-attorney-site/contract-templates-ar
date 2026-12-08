#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""فحص دفعة العقود: تطابق البنود صفحة↔وورد، المراجع الداخلية، الأقسام الفارغة،
التكرار، الملاحق، العدادات، قاعدة التوقيعات (بلوك ختامي غير مرقّم قبل الجدول)، وبند القانون الواجب التطبيق.
الاستخدام: python3 tools/contract_audit.py [ملف ...]   (بدون وسائط = كل العقود)
"""
import re, sys, glob, os, html as H, docx

SKIP = {'data-processing-agreement'}  # وكيل المتجر بيعيد بناء الصفحة من الوورد
KW = ('contract', 'agreement', 'affiliate', 'app-terms', 'free-work', 'loi', 'mou', 'nda')
CL = re.compile(r'^[٠-٩]+-[٠-٩]+\s')
AR = '٠١٢٣٤٥٦٧٨٩'
WORDS = {'ثلاثة':3,'أربعة':4,'خمسة':5,'ستة':6,'سبعة':7,'ثمانية':8,'تسعة':9,'عشرة':10,'أحد':1,'اثنا':2,'اثني':2,'واحد':1}

def toint(s): return int(''.join(str(AR.index(c)) for c in s))
def norm(s): return re.sub(r'\s+', ' ', s).strip()

def words_to_int(txt):
    t = txt.replace('قسمًا','').replace('أقسام','').strip()
    if t.startswith('قسمان'): return 2
    parts = t.split()
    if len(parts) >= 2 and parts[-1] == 'عشر': return WORDS.get(parts[0], 0) + 10
    if len(parts) >= 2 and parts[-1] in ('وعشرون','وعشرين'): return WORDS.get(parts[0], 0) + 20
    return WORDS.get(parts[0], 0)

def audit(slug):
    f = []
    hp = slug + '.html'
    if not os.path.exists(hp): return [('MISSING-PAGE', slug)]
    t = open(hp, encoding='utf-8').read()
    if 'contract-fulltext' not in t: return []
    dp = 'files/%s.docx' % slug
    page_cl = {norm(H.unescape(re.sub(r'<[^>]+>', '', x))) for x in re.findall(r'<p[^>]*>(.*?)</p>', t, re.S)}
    page_cl = {x for x in page_cl if CL.match(x)}
    docx_cl = set()
    if os.path.exists(dp):
        docx_cl = {norm(p.text) for p in docx.Document(dp).paragraphs if CL.match(norm(p.text))}
        if page_cl - docx_cl: f.append(('PAGE-ONLY-CLAUSES', slug, len(page_cl - docx_cl), sorted(page_cl - docx_cl)[0][:70]))
        if docx_cl - page_cl: f.append(('DOCX-ONLY-CLAUSES', slug, len(docx_cl - page_cl), sorted(docx_cl - page_cl)[0][:70]))
    # dangling refs
    for m in re.finditer(r'البند (?:رقم )?\(?([٠-٩]+)(?:-([٠-٩]+))?\)?', t):
        a, b = m.group(1), m.group(2)
        if b and '%s-%s' % (a, b) not in {c.split()[0] for c in page_cl}:
            f.append(('REF', slug, 'بند %s-%s' % (a, b)))
        elif not b and not any(c.startswith(a + '-') for c in page_cl) and not re.search(r'<h3[^>]*>[٠-٩]*\.?[^<]*%s' % a, t):
            f.append(('REF', slug, 'بند %s' % a))
    for m in re.finditer(r'القسم \(([٠-٩]+)\)', t):
        heads = [toint(x) for x in re.findall(r'<h3[^>]*>([٠-٩]+)\.', t)]
        if heads and toint(m.group(1)) > max(heads): f.append(('REF', slug, 'قسم %s' % m.group(1)))
    # empty section
    for m in re.finditer(r'<div class="art"[^>]*><h3[^>]*>([٠-٩]+\.[^<]*)</h3></div>\s*(?=<div class="art"[^>]*><h3)', t):
        f.append(('EMPTY-SECTION', slug, m.group(1)[:40]))
    # duplicates
    seen = {}
    for c in page_cl:
        if len(c) > 60: seen[c] = seen.get(c, 0) + 1
    for c, n in seen.items():
        if n > 1: f.append(('DUPLICATE', slug, c[:60]))
    # annex
    if re.search(r'الملحق رقم \(١\)', t) and not re.search(r'الملحق رقم \(١\)\s*:', t):
        f.append(('ANNEX-MISSING', slug))
    # counter
    m = re.search(r'يتضمن النموذج [^:]{0,60}? في ([^:]{1,25}?) قسم', t)
    heads = [toint(x) for x in re.findall(r'<h3[^>]*>([٠-٩]+)\.', t)]
    if m and heads:
        want = words_to_int(m.group(1))
        if want != len(set(heads)): f.append(('COUNTER', slug, want, len(set(heads))))
    # numbered signature heading
    if re.search(r'<h3[^>]*>[٠-٩]+\.\s*[^<]*التوقيعات', t): f.append(('SIG-NUMBERED', slug))
    # signature block placement
    if '<h3>التوقيعات</h3>' in t:
        i = t.find('<h3>التوقيعات</h3>')
        last = max([m.end() for m in re.finditer(r'<p>[٠-٩]+-[٠-٩]+', t)] or [0])
        if i < last: f.append(('SIG-PLACEMENT', slug))
    # governing law
    if not re.search(r'القانون الواجب التطبيق|القانون المعمول به|النظام الحاكم|يخضع (?:هذا )?العقد لأنظمة', t):
        f.append(('NO-GOVERNING-LAW', slug))
    return f

def main():
    if len(sys.argv) > 1:
        slugs = [os.path.basename(a).replace('.html','').replace('.docx','') for a in sys.argv[1:]]
    else:
        slugs = sorted(os.path.basename(p)[:-5] for p in glob.glob('*.html')
                       if 'class="kind k-contract"' in open(p, encoding='utf-8').read())
    slugs = [s for s in slugs if s not in SKIP]
    out = []
    for s in slugs: out += audit(s)
    print('ملفات مفحوصة: %d | ملاحظات: %d' % (len(slugs), len(out)))
    for o in out: print(' | '.join(str(x) for x in o))

if __name__ == '__main__':
    main()
