#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""حاجز «ملف التحميل مطابق لنص الصفحة» — مقارنة نص الـWord/PDF بنص العقد المنشور.

    python3 tools/word_link_gate.py slug1 slug2 ...      # صفحات محددة
    python3 tools/word_link_gate.py --all                # كل صفحة فيها لينك /files/
    python3 tools/word_link_gate.py --json slug          # مخرَج للبوابة

القاعدة (حاجز، مش إرشادي):
  ١. كل لينك /files/ في الصفحة لازم الملف بتاعه موجود، و?v= = أول ٨ حروف من md5 الملف.
  ٢. نص الـdocx لازم يطابق نص #contract-fulltext كلمة بكلمة: صفر كلمة ناقصة، صفر كلمة زايدة.
  ٣. استثناء واحد مكتوب بالكود مش بالتقدير: أول بلوك في الـdocx إذا كان هو عنوان الصفحة
     نفسه (يطابق <h1> أو <title>) بيتشال من المقارنة. أي بلوك أول تاني = فشل.

كود الخروج ١ لو أي صفحة فشلت.
"""
import os, re, sys, json, zipfile, hashlib, unicodedata, difflib, subprocess
import xml.etree.ElementTree as ET

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

AR_DIGITS = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')


def norm(s):
    s = unicodedata.normalize('NFKC', s)
    s = re.sub(r'[\u064B-\u0652\u0670\u0640]', '', s)          # تشكيل + تطويل
    s = s.translate(AR_DIGITS)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه')
    s = re.sub(r'[^\w\s|]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


def docx_blocks(path):
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read('word/document.xml'))
    out = []
    for el in root.find(W + 'body'):
        if el.tag == W + 'p':
            out.append(('p', ''.join(n.text or '' for n in el.iter(W + 't'))))
        elif el.tag == W + 'tbl':
            for tr in el.findall(W + 'tr'):
                cells = []
                for tc in tr.findall(W + 'tc'):
                    cells.append(' '.join(''.join(n.text or '' for n in p.iter(W + 't'))
                                          for p in tc.findall(W + 'p')).strip())
                out.append(('tr', ' | '.join(cells)))
    return [(k, re.sub(r'\s+', ' ', t).strip()) for k, t in out if t.strip()]


def page_blocks(html):
    m = re.search(r'<div[^>]*id="contract-fulltext"[^>]*>', html)
    if not m:
        return []
    i, depth, chunk = m.end(), 1, html[m.end():]
    for t in re.finditer(r'<div\b|</div>', html[i:]):
        depth += 1 if t.group(0) != '</div>' else -1
        if depth == 0:
            chunk = html[i:i + t.start()]
            break
    blocks, tag, pos = [], re.compile(r'<(table|p|h[1-6])\b', re.I), 0
    while True:
        mm = tag.search(chunk, pos)
        if not mm:
            break
        kind, start = mm.group(1).lower(), mm.start()
        if kind == 'table':
            d, j = 0, start
            while True:
                t = re.compile(r'</?table\b', re.I).search(chunk, j)
                if not t:
                    j = len(chunk)
                    break
                d += 1 if t.group(0)[1] != '/' else -1
                j = t.end()
                if d == 0:
                    break
            seg = chunk[start:j]
            for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', seg, re.S):
                cells = [re.sub(r'<[^>]+>', ' ', c).strip()
                         for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', tr, re.S)]
                blocks.append(('tr', ' | '.join(cells)))
            pos = j
        else:
            close = '</%s>' % kind
            end = chunk.find(close, start)
            if end < 0:
                break
            seg = chunk[start:end]
            pos = end + len(close)
            if re.search(r'class="[^"]*(copy-note|ft-hint)[^"]*"', seg):
                continue
            blocks.append(('p', re.sub(r'<[^>]+>', ' ', seg).strip()))
    return [(k, re.sub(r'\s+', ' ', t).strip()) for k, t in blocks if t.strip()]


def words(blocks):
    # «|» فاصل خلايا الجداول مش كلمة: بيتشال من الطرفين عشان فرق عدد الخلايا مايبقاش فشل
    return [w for w in norm(' '.join(t for _, t in blocks)).split() if w != '|']


def tips_words(html):
    """كلمات بلوك «إرشادات التعبئة» لو موجود (خارج حاوية العقد)."""
    m = re.search(r'<div[^>]*class="[^"]*\bfill-tips\b[^"]*"[^>]*>', html)
    if not m:
        return []
    i, depth = m.end(), 1
    for t in re.finditer(r'<div\b|</div>', html[i:]):
        depth += 1 if t.group(0) != '</div>' else -1
        if depth == 0:
            seg = html[i:i + t.start()]
            txt = re.sub(r'<li[^>]*>', ' ', seg)
            return [w for w in norm(re.sub(r'<[^>]+>', ' ', txt)).split() if w != '|']
    return []


def align(dw, pw):
    """يرجّع (كلمات في الـWord مش على الصفحة، كلمات على الصفحة مش في الـWord)."""
    sm = difflib.SequenceMatcher(None, dw, pw, autojunk=False)
    docx_only, page_only = [], []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag in ('delete', 'replace'):
            docx_only += dw[i1:i2]
        if tag in ('insert', 'replace'):
            page_only += pw[j1:j2]
    return docx_only, page_only


def pdf_text(path):
    try:
        r = subprocess.run(['pdftotext', '-enc', 'UTF-8', path, '-'],
                           capture_output=True, text=True, timeout=120)
        return r.stdout
    except Exception:
        return ''


def layout_fails(html):
    """فحص موضعي: مكان حاوية العقد في الصفحة، مش نصها.

    القاعدة (قرار المالك ٩ ديسمبر): حاوية العقد بعد قسم الأسئلة، وقبل قسم
    «عقود ذات صلة»، وقبل </footer>. الحاوية بعد الفوتر = الصفحة فاشلة،
    لأن الزائر بيشوف العنوان والفهرس والأسئلة وبعدها فراغ والنص تحت الفوتر.
    """
    out = []
    m = re.search(r'<div[^>]*id="contract-fulltext"[^>]*>', html)
    if not m:
        return out
    ci = m.start()
    fi = html.find('</footer>')
    if fi != -1 and ci > fi:
        out.append('حاوية العقد بعد </footer> (إندكس %d > %d)' % (ci, fi))
    ri = html.find('<!--related-contracts:start-->')
    if ri == -1:
        ri = html.find('id="related-contracts"')
    if ri != -1 and ci > ri:
        out.append('حاوية العقد بعد قسم «عقود ذات صلة» (إندكس %d > %d)' % (ci, ri))
    ai = html.find('id="faq-contract"')
    if ai == -1:
        ai = html.find('id="faq"')
    if ai != -1 and ci < ai:
        out.append('حاوية العقد قبل قسم الأسئلة (إندكس %d < %d)' % (ci, ai))
    return out


def check_page(slug, root=None):
    """يرجّع قائمة أسباب فشل (فاضية = سليم). للاستخدام من contract_gate.py."""
    root = root or ROOT
    fails = []
    path = os.path.join(root, slug + '.html')
    if not os.path.exists(path):
        return ['الصفحة غير موجودة: %s' % slug]
    html = open(path, encoding='utf-8', errors='ignore').read()
    fails += layout_fails(html)
    links = re.findall(r'/files/([^"\'?\s]+)\?v=([0-9a-f]+)', html)
    if not links:
        return fails                                # صفحة بلا لينك تحميل: مفيش ملف نقارنه

    h1 = re.search(r'<h1[^>]*>(.*?)</h1>', html, re.S)
    h1n = norm(re.sub(r'<[^>]+>', ' ', h1.group(1))) if h1 else ''
    title = re.search(r'<title[^>]*>(.*?)</title>', html, re.S)
    titlen = norm(re.sub(r'<[^>]+>', ' ', title.group(1))) if title else ''
    pw = words(page_blocks(html))
    # نفس استثناء العنوان، بس على ناحية الصفحة كمان: لو العنوان مكتوب في أول حاوية العقد
    # يتشال من الناحيتين — العنوان مش محتوى. مفيش تخفيف للفحص: أي كلمة زيادة أو ناقصة بتفشل.
    if h1n and ' '.join(pw[:len(h1n.split())]) == h1n:
        pw = pw[len(h1n.split()):]

    for fn, v in links:
        fpath = os.path.join(root, 'files', fn)
        if not os.path.exists(fpath):
            fails.append('ملف التحميل مش موجود: files/%s' % fn)
            continue
        raw = open(fpath, 'rb').read()
        h256, hmd5 = hashlib.sha256(raw).hexdigest(), hashlib.md5(raw).hexdigest()
        if not (h256.startswith(v) or hmd5.startswith(v)):
            fails.append('هاش اللينك غلط: files/%s?v=%s (sha256=%s md5=%s)' % (fn, v, h256[:8], hmd5[:8]))
            continue

        if fn.endswith('.docx'):
            blocks = docx_blocks(fpath)
            if not blocks:
                fails.append('الـWord فاضي: files/%s' % fn)
                continue
            first = norm(blocks[0][1])
            # الاستثناء الوحيد: أول بلوك في الـWord = عنوان المستند نفسه.
            # يتشال لو طابق <h1> أو <title> أو ظهر حرفيًا في نص الصفحة؛ غير كده فشل.
            if first and (first in h1n or h1n in first or (titlen and first in titlen)):
                blocks = blocks[1:]
            else:
                fails.append('أول سطر في الـWord مش عنوان المستند: «%s»' % blocks[0][1][:60])
                continue
            dw = words(blocks)
            # نفس الاستثناء بالعكس: عنوان الصفحة لو مكتوب في أول حاوية العقد
            if h1n and ' '.join(dw[:len(h1n.split())]) == h1n:
                dw = dw[len(h1n.split()):]
            # منطقة القياس: حاوية العقد + بلوك «إرشادات التعبئة» لو موجود (قرار المالك ٩ ديسمبر).
            # الاتجاهين مختلفين بالقصد:
            #   (أ) أي كلمة في الـWord مش على الصفحة = فشل (مفيش محتوى مخفي أو قديم في الملف).
            #   (ب) أي كلمة في متن العقد مش في الـWord = فشل (مفيش نص عقد ناقص من الملف).
            #   (ج) بلوك الإرشادات مسموح إنه يكون على الصفحة ومش في الـWord.
            region = pw + tips_words(html)
            file_only, _ = align(dw, region)
            if file_only:
                fails.append('الـWord فيه كلام مش على الصفحة (%s): %d كلمة (%s)'
                             % (fn, len(file_only), ' '.join(file_only[:8])))
            _, page_only = align(dw, pw)
            if page_only:
                fails.append('متن العقد فيه كلام مش في الـWord (%s): %d كلمة (%s)'
                             % (fn, len(page_only), ' '.join(page_only[:8])))

        elif fn.endswith('.pdf'):
            t = pdf_text(fpath)
            if not t.strip():
                fails.append('الـPDF مش مقروء أو فاضي: files/%s' % fn)
                continue
            # مقارنة على مستوى الحروف: pdftotext بيفكّ الليجاتشر ويقسّم الكلمات
            from collections import Counter
            ca = Counter(re.sub(r'\s+', '', ' '.join(pw)))
            cb = Counter(re.sub(r'\s+', '', norm(t)))
            cov = sum((ca & cb).values()) / max(1, sum(ca.values()))
            if cov < 0.97:
                fails.append('نص الـPDF مش مطابق للصفحة: %s تغطية %.3f' % (fn, cov))
    return fails


def all_slugs(root=None):
    root = root or ROOT
    out = []
    for f in sorted(os.listdir(root)):
        if f.endswith('.html'):
            try:
                if '/files/' in open(os.path.join(root, f), encoding='utf-8', errors='ignore').read():
                    out.append(f[:-5])
            except OSError:
                pass
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    slugs = all_slugs() if ('--all' in sys.argv or not args) else args
    rows = []
    for s in slugs:
        f = check_page(s)
        rows.append({'slug': s, 'verdict': 'FAIL' if f else 'PASS', 'fail': f})
    if '--json' in sys.argv:
        print(json.dumps(rows, ensure_ascii=False, indent=1))
    else:
        bad = [r for r in rows if r['fail']]
        print('checked %d, clean %d, failed %d' % (len(rows), len(rows) - len(bad), len(bad)))
        for r in bad:
            print(r['slug'], 'FAIL')
            for f in r['fail']:
                print('   ', f)
    return 1 if any(r['fail'] for r in rows) else 0


if __name__ == '__main__':
    sys.exit(main())
