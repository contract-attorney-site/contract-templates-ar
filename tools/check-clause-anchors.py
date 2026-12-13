#!/usr/bin/env python3
"""بوابتان قبل أى دفع:

  ١) كل لينك `#clause-N` فى الموقع ليه `id="clause-N"` فى الصفحة المستهدفة — صفر مكسور.
  ٢) مفيش رقم بند مكرر ولا متخطى فى أى صفحة عقد.

    python3 tools/check-clause-anchors.py
"""
import os, re, sys, html, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TR = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
ORD = ['الأول','الثاني','الثالث','الرابع','الخامس','السادس','السابع','الثامن','التاسع','العاشر',
 'الحادي عشر','الثاني عشر','الثالث عشر','الرابع عشر','الخامس عشر','السادس عشر','السابع عشر','الثامن عشر',
 'التاسع عشر','العشرون','الحادي والعشرون','الثاني والعشرون','الثالث والعشرون','الرابع والعشرون',
 'الخامس والعشرون','السادس والعشرون','السابع والعشرون','الثامن والعشرون','التاسع والعشرون','الثلاثون',
 'الحادي والثلاثون','الثاني والثلاثون']


def hno(text):
    m = re.match(r'^\s*البند\s+([^\s:◆•\-–]+(?:\s+[^\s:◆•\-–]+)?)\s*[:◆•\-–]', text)
    if m:
        w = m.group(1).strip()
        if w in ORD: return ORD.index(w) + 1
        d = re.sub(r'[^٠-٩0-9]', '', w).translate(TR)
        if d: return int(d)
    m = re.match(r'^\s*([٠-٩]+)\s*[\.\-]', text)
    if m: return int(m.group(1).translate(TR))
    return None


def main():
    files = [p for p in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True)]
    pages = {}
    broken = []
    numbered = []
    courts = []
    for p in files:
        rel = os.path.relpath(p, ROOT).replace(os.sep, '/')
        try:
            s = open(p, encoding='utf-8', errors='replace').read()
        except Exception:
            continue
        pages[rel] = s
    for rel, s in pages.items():
        for m in re.finditer(r'href="([^"]*?)#(clause-[0-9]+)"', s):
            target = m.group(1)
            frag = m.group(2)
            if target.startswith('http') or target.startswith('//'):
                continue
            if target in ('', '#'):
                tgt = rel
            else:
                t = target.lstrip('/')
                if t == '' or t.endswith('/'): t += 'index.html'
                tgt = t
            ts = pages.get(tgt)
            if ts is None:
                broken.append((rel, target, frag, 'الصفحة المستهدفة مش موجودة'))
                continue
            if ('id="%s"' % frag) not in ts:
                broken.append((rel, target, frag, 'مفيش id مطابق'))
        # بوابة ٣: صفحة فيها بند المنازعات الموحّد ممنوع يفضل فيها أى صياغة محاكم/اختصاص قديمة
        if '<!-- unified:dispute:v1 -->' in s:
            # الصياغة القديمة بس. «اختصت محاكم محل تنفيذ العقد» هى صياغة البند
            # الجديد بعد إلغاء التحكيم — فمش بتتحسب مخالفة.
            OLD = re.compile(r'المعمول به في دولة|محاكم دولة|تختص محاكم')
            for m in OLD.finditer(s):
                courts.append((rel, m.group(0)))
            if re.search(r'<div class="art"[^>]*>\s*</div>', s):
                courts.append((rel, 'حاوية فاضية <div class="art"></div>'))
        i = s.find('id="contract-fulltext"')
        if i != -1:
            seg = s[i:]
            hs = [html.unescape(re.sub(r'<[^>]+>', '', x)).strip()
                  for x in re.findall(r'<h[23][^>]*>(.*?)</h[23]>', seg, re.S)]
            # سلسلتان ممكن تتعايشا فى نفس الصفحة: «البند الأول…» (بنود العقد) و«١. …» (أقسام النموذج).
            series = {'ord': [], 'num': []}
            for h in hs:
                n = hno(h)
                if n is None: continue
                series['ord' if re.match(r'^\s*البند\s', h) else 'num'].append(n)
            # الفحص ده على الصفحات اللى اتعدّلت بس: صفحة فيها بلوكنا لازم يبقى عندها عنوان واحد
            if '<!-- unified:dispute:v1 -->' not in s:
                hs = []
            DIS = re.compile(r'تسوية|نزاع|نزاعات|منازع|منازعات|الاختصاص|المحاكم|القانون الواجب التطبيق|القانون\s+والاختصاص|فض\s+المنازعات')
            # «البند الأول - النزاع:» / «- سبب النزاع:» فى عقود الصلح هو موضوع
            # العقد (النزاع محل الصلح) مش بند فض منازعات — مش بيتحسب تكرار.
            SUBJECT = re.compile(r'^\s*البند\s+[^:]{0,24}[-–]\s*(?:(?:سبب\s+)?النزاع|بدل\s+التسوية)\s*:?\s*$')
            IS_CLAUSE = re.compile(r'^\s*(?:البند\s|[٠-٩]+\s*[\.\-])')
            dh = [h for h in hs if DIS.search(h) and IS_CLAUSE.match(h) and not SUBJECT.match(h)]
            fh = [h for h in hs if 'تعريف' in h and 'التمهيد' not in h]
            if len(dh) > 1:
                numbered.append((rel, 'بند منازعات مكرر: %s' % [x[:40] for x in dh]))
            if len(fh) > 1:
                numbered.append((rel, 'تعريفات مكررة: %s' % [x[:40] for x in fh]))
            for name, ns in series.items():
                if not ns: continue
                if len(set(ns)) != len(ns):
                    dup = sorted({n for n in ns if ns.count(n) > 1})
                    numbered.append((rel, 'رقم مكرر (%s): %s' % (name, dup)))
                if name == 'ord':
                    for a, b in zip(ns, ns[1:]):
                        if b != a + 1:
                            numbered.append((rel, 'تخطى/ترتيب: %d → %d' % (a, b)))
                            break
    print('صفحات: %d | لينكات #clause مكسورة: %d | صفحات بترقيم بايظ: %d | صياغة محاكم قديمة: %d'
          % (len(pages), len(broken), len(numbered), len(courts)))
    for b in broken[:10]: print('  BROKEN', b)
    for n in numbered[:10]: print('  NUMBER', n)
    for c in courts[:10]: print('  OLD-COURTS', c)
    if broken or numbered or courts:
        print('FAIL: البوابة رفضت — صلّح قبل الدفع')
        return 1
    print('OK: كل #clause-N ليه id، وكل ترقيم بنود متسلسل، وصفر صياغة محاكم قديمة')
    return 0


if __name__ == '__main__':
    sys.exit(main())
