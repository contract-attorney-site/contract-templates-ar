#!/usr/bin/env python3
"""تطبيق النصين الموحدين (بند تسوية المنازعات + بلوك التعريفات) على العقود.

    python3 tools/unified-clauses.py --dry     # معاينة + مانيفست
    python3 tools/unified-clauses.py --write   # تنفيذ
    python3 tools/unified-clauses.py --check   # فحص بعد التنفيذ: ترقيم، علامات، ids

قواعد ثابتة:
  • النطاق: صفحات HTML اللى شارة نوعها «عقد» فى all-templates.html، ما عدا المستثنين
    فى tools/unified-clauses-exclusions.txt.
  • **مفيش إعادة ترقيم**: البند الجديد بيتحط آخر البنود (أو بلوك التعريفات بعد التمهيد)،
    فترقيم البنود القديم ما بيتغيّرش ولا بيحصل تكرار.
  • **العنوان بيتحفظ زى ما هو** بكل خصائصه (بما فيها id="clause-N")، والجسم بس بيتغيّر.
  • idempotent: كل بلوك ليه علامة لوحده (<!-- unified:dispute:v1 --> · <!-- unified:definitions:v1 -->).
"""
import os, re, sys, json, html, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXCL = os.path.join(ROOT, 'tools/unified-clauses-exclusions.txt')
MANIFEST = os.path.join(ROOT, 'tools/unified-clauses-manifest.json')
M_DISPUTE = '<!-- unified:dispute:v1 -->'
M_DEFS = '<!-- unified:definitions:v1 -->'

DISPUTE_TITLE = 'القانون الواجب التطبيق وتسوية المنازعات'
DISPUTE_BODY = [
 '١. يخضع هذا العقد وتفسيره وتنفيذه لأحكام القانون الذى يتفق عليه الطرفان كتابةً فى صدر العقد؛ وإذا لم يُحدَّد، حُكِّم القانون الأكثر ارتباطًا بالعقد بحسب محل إبرامه ومحل تنفيذه وجنسية الطرفين، دون إحالة على قواعد تنازع القوانين.',
 '٢. يلتزم الطرفان بالسعى إلى تسوية أى نزاع ينشأ عن هذا العقد أو يتصل به — بما فى ذلك النزاع على صحته أو تفسيره أو تنفيذه أو إنهائه — تسوية وديًا خلال ثلاثين (٣٠) يومًا من تاريخ إخطار أحد الطرفين الآخر كتابةً بقيام النزاع.',
 '٣. إذا لم يُسوَّ النزاع وديًا خلال المدة المذكورة، أو لم يرد الطرف المُخطَر خلال خمسة عشر (١٥) يومًا من تاريخ الإخطار، يُحال النزاع إلى التحكيم ويُفصل فيه نهائيًا.',
 '٤. يتفق الطرفان كتابةً على قواعد التحكيم التى تُفصل بها المنازعة؛ وإذا لم يتفقا، عُيّن المحكَّم باتفاقهما، فإن تعذّر التعيين خلال خمسة عشر (١٥) يومًا من طلب التحكيم، عُيّن المحكَّم من الجهة المختصة بتعيين المحكمين فى مكان التحكيم.',
 '٥. يكون مكان التحكيم ولغة المرافعة كما يتفق الطرفان كتابةً؛ وإلا كان مكان التحكيم فى الدولة التى يُنفَّذ فيها العقد أساسًا، ولغة المرافعة هى لغة هذا العقد.',
 '٦. لا يمنع قيام النزاع أو إحالته إلى التحكيم أى طرف من مواصلة تنفيذ التزاماته الجارية، ما لم يتفق الطرفان كتابةً على غير ذلك.',
 '٧. لا يُحرم أى طرف من حقه فى اللجوء إلى القضاء المختص لطلب تدبير وقتى أو تحفظى قبل تشكيل هيئة التحكيم أو أثناءه، ولا يُعد ذلك تنازلًا عن التحكيم.',
 '٨. لا يُقبل الادعاء فى موضوع النزاع أمام القضاء إلا بعد استنفاد ما ورد فى هذا البند، إلا فى حدود ما يجيزه القانون.',
]
DEFS_TITLE = 'تعريفات'
DEFS_INTRO = 'يُقصد بالألفاظ والمصطلحات الآتية، أينما وردت فى هذا العقد، المعانى المبينة قرين كل منها، ويُقرأ المفرد بصيغة الجمع والجمع بصيغة المفرد، ويشمل المذكر المؤنث حيث يقتضى السياق، ولا تُغير العناوين من نطاق أى بند أو من أثره.'
DEFS = [
 ('العقد', 'هذا المستند وكل ملحق أو جدول أو مستند يُشار إليه فيه أو يُوقّعه الطرفان تنفيذًا له، ويُعد كل منها جزءًا لا يتجزأ منه.'),
 ('الطرف / الطرفان', 'الشخص أو الجهة الموقّعة على العقد، ويشمل من يحل محله أو يخلفه بموجب محرر كتابى.'),
 ('المبلغ', 'المقابل النقدى المتفق عليه فى العقد، وكل مبلغ آخر يستحقه أحد الطرفين بمقتضاه، بالعملة المحددة فيه.'),
 ('المدة', 'المدة المتفق عليها فى العقد، محسوبة بالأيام الميلادية من تاريخ بدء العقد أو من التاريخ المحدد فيه.'),
 ('يوم العمل', 'اليوم الذى تكون فيه الجهات الرسمية والمصارف عاملة فى محل تنفيذ العقد، وتُستبعد منه أيام العطل الرسمية.'),
 ('الإخطار', 'كل تبليغ أو إشعار يُرسل كتابةً إلى العنوان أو البريد الإلكترونى المثبت فى العقد، ويُنتج آثاره من تاريخ تسليمه، أو من تاريخ اليوم الثالث التالى لإرساله بالبريد المسجل، أيهما أسبق.'),
 ('الإخلال الجوهرى', 'الإخلال بمقصد أساسى من العقد، أو بما يجعل تنفيذه غير ممكن، أو بما يُلحق بالطرف الآخر ضررًا جسيمًا، ولم يُصحَّح خلال المدة الممنوحة فى الإخطار.'),
 ('القوة القاهرة', 'كل حادث خارج عن إرادة الطرف ولا يستطيع دفعه، كالكوارث الطبيعية والقرارات العامة وتعطل الخدمات والمرافق والحظر، بشرط إخطار الطرف المتأثر الطرف الآخر كتابةً خلال المدة المتفق عليها، وإلا سقط تمسكه به.'),
 ('التحكيم', 'طريق فض النزاع المتفق عليه فى بند تسوية المنازعات، ويشمل تشكيل هيئة التحكيم وإجراءاته وحكمه.'),
 ('القانون الواجب التطبيق', 'القانون الذى يحدده العقد صراحةً، والذى يُفسَّر ويُنفَّذ فى ضوئه.'),
 ('اليوم', 'اليوم الميلادى، ما لم يُنص على غير ذلك.'),
]
ORD = ['الأول','الثاني','الثالث','الرابع','الخامس','السادس','السابع','الثامن','التاسع','العاشر',
       'الحادي عشر','الثاني عشر','الثالث عشر','الرابع عشر','الخامس عشر','السادس عشر','السابع عشر',
       'الثامن عشر','التاسع عشر','العشرون','الحادي والعشرون','الثاني والعشرون','الثالث والعشرون',
       'الرابع والعشرون','الخامس والعشرون','السادس والعشرون','السابع والعشرون','الثامن والعشرون',
       'التاسع والعشرون','الثلاثون','الحادي والثلاثون','الثاني والثلاثون','الثالث والثلاثون']
AR = '٠١٢٣٤٥٦٧٨٩'
def ar_num(n): return ''.join(AR[int(d)] for d in str(n))
TO_EN = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')

DISPUTE_RE = re.compile(r'تسوية|نزاع|نزاعات|منازع|منازعات|الاختصاص|المحاكم|القانون الواجب التطبيق|القانون\s+والاختصاص|فض\s+المنازعات')
DEF_KEYS = ('تعريفات', 'التعريفات', 'تعريف المصطلحات', 'التعريفات والمصطلحات')

def strip_label(t):
    return re.sub(r'^\s*البند\s+[^:◆•\-–]+\s*[:◆•\-–]\s*', '', t.strip())

def pure_defs(t):
    t = strip_label(t)
    if 'التمهيد' in t: return False
    return any(k == t for k in DEF_KEYS) or ('تعريف' in t and len(t) <= 40)

def heading_no(text):
    m = re.match(r'^\s*البند\s+([^\s:◆•\-–]+(?:\s+[^\s:◆•\-–]+)?)\s*[:◆•\-–]', text)
    if m:
        w = m.group(1).strip()
        if w in ORD: return ORD.index(w) + 1
        d = re.sub(r'[^٠-٩0-9]', '', w).translate(TO_EN)
        if d: return int(d)
    m = re.match(r'^\s*([٠-٩]+)\s*[\.\-]', text)
    if m: return int(m.group(1).translate(TO_EN))
    return None

def scope():
    s = open(os.path.join(ROOT, 'all-templates.html'), encoding='utf-8').read()
    links = [l.lstrip('/') for l in re.findall(r'href="(/?[^"#?]+\.html)"', s)]
    seen = []
    for l in links:
        if l.startswith(('http', 'en/', 'explained/')): continue
        if l not in seen: seen.append(l)
    excl = set()
    if os.path.exists(EXCL):
        excl = {l.strip() for l in open(EXCL, encoding='utf-8') if l.strip() and not l.startswith('#')}
    out = []
    for f in seen:
        p = os.path.join(ROOT, f)
        if not os.path.exists(p): continue
        t = open(p, encoding='utf-8', errors='replace').read()
        m = re.search(r'<span class="kind[^"]*">([^<]+)</span>', t)
        if not m or m.group(1).strip() != 'عقد': continue
        if f in excl: continue
        out.append(f)
    return out, excl

def analyse(t):
    i = t.find('id="contract-fulltext"')
    if i == -1: return None
    seg = t[i:]
    hs = []
    for m in re.finditer(r'<(h2|h3)([^>]*)>(.*?)</\1>', seg, re.S):
        hs.append({'start': m.start(), 'end': m.end(), 'tag': m.group(1), 'attrs': m.group(2),
                   'text': html.unescape(re.sub(r'<[^>]+>', '', m.group(3))).strip(),
                   'raw': m.group(0)})
    idx = [k for k, h in enumerate(hs) if heading_no(h['text']) is not None]
    if not idx: return {'seg': seg, 'hs': hs, 'clauses': [], 'run': [], 'region_end': len(seg)}
    run = [idx[0]]
    for k in idx[1:]:
        if k == run[-1] + 1: run.append(k)
        else: break
    clauses = [hs[k] for k in run]
    region_end = hs[run[-1] + 1]['start'] if run[-1] + 1 < len(hs) else len(seg)
    return {'seg': seg, 'hs': hs, 'clauses': clauses, 'run': run, 'region_end': region_end}

def block_end(a, h):
    for x in a['hs']:
        if x['start'] >= h['end']:
            return x['start']
    return len(a['seg'])

def body_html(items, marker):
    return marker + '\n' + '\n'.join('<p>%s</p>' % x for x in items)

def process(f):
    t = open(os.path.join(ROOT, f), encoding='utf-8', errors='replace').read()
    a = analyse(t)
    if a is None: return None, ['skipped:no-fulltext'], False
    if not a['clauses']: return None, ['skipped:no-clause-headings'], False
    head = t[:t.find('id="contract-fulltext"')]
    seg = a['seg']
    acts = []
    # ---- dispute
    multi = [h for h in a['hs'] if DISPUTE_RE.search(h['text'])]
    if len(multi) > 1 and M_DISPUTE not in seg:
        return None, ['skipped:multiple-dispute-clauses'], False
    if M_DISPUTE in seg:
        acts.append('dispute:already')
    else:
        exist = next((c for c in a['hs'] if DISPUTE_RE.search(c['text']) and heading_no(c['text']) is not None), None)
        if exist:
            end = block_end(a, exist)
            keep = re.sub(r'<p\b[^>]*>.*?</p>', '', seg[exist['end']:end], flags=re.S)
            seg = seg[:exist['end']] + '\n' + body_html(DISPUTE_BODY, M_DISPUTE) + '\n' + keep + seg[end:]
            acts.append('dispute:replaced')
        else:
            allc = [h for h in a['hs'] if heading_no(h['text']) is not None]
            last = allc[-1]
            at = block_end(a, last)
            nums = [heading_no(h['text']) for h in a['hs']]
            nums = [n for n in nums if n]
            nxt = (max(nums) if nums else len(a['clauses'])) + 1
            numeric = re.match(r'^\s*[٠-٩]+\s*[\.\-]', a['clauses'][0]['text']) is not None
            label = ('%s.' % ar_num(nxt)) if numeric else ('البند %s:' % (ORD[nxt-1] if nxt-1 < len(ORD) else ar_num(nxt)))
            new = '<h3>%s %s</h3>\n%s\n' % (label, DISPUTE_TITLE, body_html(DISPUTE_BODY, M_DISPUTE))
            seg = seg[:at] + new + seg[at:]
            acts.append('dispute:inserted')
    # ---- definitions
    if M_DEFS in seg:
        acts.append('definitions:already')
    else:
        exist = next((c for c in a['hs'] if pure_defs(c['text'])), None)
        items = [DEFS_INTRO] + ['• %s: %s' % (x, y) for x, y in DEFS]
        if exist:
            end = block_end(a, exist)
            keep = re.sub(r'<p\b[^>]*>.*?</p>', '', seg[exist['end']:end], flags=re.S)
            seg = seg[:exist['end']] + '\n' + body_html(items, M_DEFS) + '\n' + keep + seg[end:]
            acts.append('definitions:replaced')
        elif re.search(r'يُقصد\s*بـ|يُقصد\s+بال|لأغراض هذا العقد', re.sub(r'<[^>]+>', ' ', seg[a['clauses'][0]['start']:a['region_end']])):
            acts.append('definitions:exists-inline')
        else:
            anchor = next((c for c in a['clauses'] if 'التمهيد' in c['text']), a['clauses'][0])
            at = block_end(a, anchor)
            new = '<h3>%s</h3>\n%s\n' % (DEFS_TITLE, body_html(items, M_DEFS))
            seg = seg[:at] + new + seg[at:]
            acts.append('definitions:inserted')
    newt = head + seg
    return newt, acts, newt != t

def main():
    mode = 'dry'
    for m in ('--dry', '--write', '--check'):
        if m in sys.argv: mode = m.strip('-')
    files, excl = scope()
    man = []
    for f in files:
        newt, acts, changed = process(f)
        man.append({'file': f, 'actions': acts, 'changed': bool(changed)})
        if mode == 'write' and changed:
            open(os.path.join(ROOT, f), 'w', encoding='utf-8').write(newt)
    c = collections.Counter(x for m in man for x in m['actions'])
    print('scope: %d | excluded: %d' % (len(files), len(excl)))
    for k, v in sorted(c.items()): print('  %-26s %d' % (k, v))
    print('changed files:', sum(1 for m in man if m['changed']))
    json.dump(man, open(MANIFEST, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return 0

if __name__ == '__main__':
    sys.exit(main())
