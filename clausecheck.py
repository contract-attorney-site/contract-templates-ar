# -*- coding: utf-8 -*-
"""فحص أرقام البنود: كل «البند ...» في أي شرح لازم يكون عنوانًا موجودًا فعلًا في صفحة العقد نفسها.

المقارنة على **القيمة الرقمية** بعد التطبيع، مش على شكل الكتابة:
«الخامس» و«٥» و«5» كلهم 5. والصفحة اللي بترقّم «البند ٥» والشرح اللي بيكتب «البند الخامس»
نفس البند، مش خطأ. و«البندان التاسع والعاشر» بيتحوّل لـ[9, 10] ويُعدّ بندين.

الغرض: لو صفحة العقد اتغيرت بعد بناء الشرح، الرقم القديم ما يفضلش في الصفحة بلا ما حد يلاحظ.
"""
import os, re, sys

ROOT = os.path.dirname(os.path.abspath(__file__))

# أرقام هندية وفارسية → لاتينية
DIGIT_MAP = {ord(c): str(i) for i, c in enumerate("٠١٢٣٤٥٦٧٨٩")}
DIGIT_MAP.update({ord(c): str(i) for i, c in enumerate("۰۱۲۳۴۵۶۷۸۹")})

WORD_NUM = {
    "الأول": 1, "الثاني": 2, "الثالث": 3, "الرابع": 4, "الخامس": 5,
    "السادس": 6, "السابع": 7, "الثامن": 8, "التاسع": 9, "العاشر": 10,
    "الحادي عشر": 11, "الثاني عشر": 12, "الثالث عشر": 13, "الرابع عشر": 14,
    "الخامس عشر": 15, "السادس عشر": 16, "السابع عشر": 17, "الثامن عشر": 18,
    "التاسع عشر": 19, "العشرون": 20, "العشرين": 20,
    "الحادي والعشرون": 21, "الحادي والعشرين": 21,
    "الثاني والعشرون": 22, "الثاني والعشرين": 22,
    "الثالث والعشرون": 23, "الثالث والعشرين": 23,
    "الرابع والعشرون": 24, "الرابع والعشرين": 24,
    "الخامس والعشرون": 25, "الخامس والعشرين": 25,
    "السادس والعشرون": 26, "السادس والعشرين": 26,
    "السابع والعشرون": 27, "السابع والعشرين": 27,
    "الثامن والعشرون": 28, "الثامن والعشرين": 28,
    "التاسع والعشرون": 29, "التاسع والعشرين": 29,
    "الثلاثون": 30, "الثلاثين": 30,
    "الحادي والثلاثون": 31, "الحادي والثلاثين": 31,
    "الثاني والثلاثون": 32, "الثاني والثلاثين": 32,
    "الثالث والثلاثون": 33, "الثالث والثلاثين": 33,
    "الرابع والثلاثون": 34, "الرابع والثلاثين": 34,
    "الخامس والثلاثون": 35, "الخامس والثلاثين": 35,
    "السادس والثلاثون": 36, "السادس والثلاثين": 36,
    "السابع والثلاثون": 37, "السابع والثلاثين": 37,
    "الثامن والثلاثون": 38, "الثامن والثلاثين": 38,
    "التاسع والثلاثون": 39, "التاسع والثلاثين": 39,
    "الأربعون": 40, "الأربعين": 40,
}

# الأطول أولًا حتى تُطابَق «الثاني عشر» قبل «الثاني»
_WORDS_SORTED = sorted(WORD_NUM, key=len, reverse=True)
NUM_RE = re.compile(
    "(%s)|(\\d+)" % "|".join(re.escape(w) for w in _WORDS_SORTED)
)

STRIP_RE = re.compile(r"[◆•\-–—:؛،.()\[\]«»\"'’]+")
DUAL_RE = re.compile(r"^البند(?:ان|ين)\b")


def norm(s):
    s = STRIP_RE.sub(" ", s)
    s = s.replace("\u0640", "")
    return re.sub(r"\s+", " ", s).strip()


def ordinals_in(phrase):
    """كل أرقام البنود في عبارة، كقيم رقمية، بترتيب ظهورها."""
    s = (phrase or "").translate(DIGIT_MAP)
    out = []
    for m in NUM_RE.finditer(s):
        out.append(int(m.group(2)) if m.group(2) else WORD_NUM[m.group(1)])
    return out


def strip_ordinal(phrase):
    """يشيل رقم البند (كلمة أو رقمًا) من **أول** العنوان فقط، ويسيب اسم البند كما هو.

    مهم: «التزامات الطرف الأول» اسم بند، مش رقم — فالحذف من الأول فقط.
    """
    s = (phrase or "").translate(DIGIT_MAP)
    while True:
        m = NUM_RE.match(s.lstrip())
        if not m:
            break
        s = s.lstrip()[m.end():]
    return norm(s)


def split_row(name):
    """«البند العاشر: الأجرة» → (نص رقم البند, اسم البند). يدعم الأرقام الهندية."""
    raw = (name or "").translate(DIGIT_MAP)
    parts = re.split(r"[:：]", raw, maxsplit=1)
    head = parts[0]
    title = parts[1] if len(parts) > 1 else ""
    head = re.sub(r"^البند(?:ان|ين)?\s*", "", head).strip()
    return head, norm(title)


def contract_clauses(path):
    """[{num, name}] من قائمة بنود صفحة العقد، بالأرقام لا بالكلمات."""
    if not os.path.exists(path):
        return None
    raw = open(path, encoding="utf-8", errors="ignore").read()
    ul = re.search(r'<ul class="clauses">(.*?)</ul>', raw, re.S)
    items = re.findall(r"<li>(.*?)</li>", ul.group(1), re.S) if ul else []
    names = [norm(re.sub(r"<[^>]+>", "", it)) for it in items]
    names = [n for n in names if n.startswith("البند")]
    if not names:
        heads = re.findall(r"<h[23][^>]*>(.*?)</h[23]>", raw, re.S)
        names = [norm(re.sub(r"<[^>]+>", "", h)) for h in heads]
        names = [n for n in names if n.startswith("البند")]
    out = []
    for name in names:
        body = re.sub(r"^البند(?:ان|ين)?\s*", "", name)
        nums = ordinals_in(body)
        out.append({"num": nums[0] if nums else None,
                    "name": name,
                    "title": strip_ordinal(body)})
    return out


def page_has_contract(raw):
    """حاوية العقد كعنصر حقيقي: `<div id="contract-fulltext">` في كل صفحات الموقع.

    مفيش كلاس بهذا الاسم على الموقع خالص — اللي كان بيظهر منه هو `#contract-fulltext`
    جوه CSS الصفحة، وده اللي عمل حالات إيجابية كاذبة. الفحص بالـid فقط.
    """
    return bool(re.search(r'<(section|div|article)[^>]+id="contract-fulltext"', raw, re.I))


def check_explainer(slug, contract_url, rows, texts):
    """يرجع (errors, warnings, stats)."""
    errs, warns = [], []
    stats = {"rows": 0, "refs": 0, "dual": 0}
    local = os.path.join(ROOT, contract_url.lstrip("/"))
    cl = contract_clauses(local)
    if cl is not None and os.path.exists(local):
        raw0 = open(local, encoding="utf-8", errors="ignore").read()
        if not page_has_contract(raw0):
            errs.append("%s: صفحة العقد بلا حاوية contract-fulltext كعنصر (%s)" % (slug, contract_url))
    if cl is None:
        return ["صفحة العقد غير موجودة محليًا للفحص: %s" % contract_url], [], stats
    if not cl:
        # نماذج إدارية بأقسام لا بنود: نتحقق أن كل «القسم ...» موجود في الصفحة
        raw = open(local, encoding="utf-8", errors="ignore").read()
        txt = norm(re.sub(r"<[^>]+>", " ", raw))
        secs = [r for r in rows if norm(r[0]).startswith("القسم")]
        if not secs:
            return ["صفحة العقد بلا قائمة بنود (ul.clauses): %s" % contract_url], [], stats
        bad = [r[0] for r in secs if split_row(r[0])[1] and split_row(r[0])[1] not in txt]
        return (["%s: %s غير موجود في الصفحة" % (slug, b) for b in bad], [], stats)
    by_num = {}
    for c in cl:
        if c["num"] and c["num"] not in by_num:
            by_num[c["num"]] = c
    for name, why, ask in rows:
        stats["rows"] += 1
        head, title = split_row(name)
        nums = ordinals_in(head)
        if not nums:
            warns.append("%s: صف بلا رقم بند واضح — %s" % (slug, name))
            continue
        if len(nums) > 1:
            stats["dual"] += 1
        stats["refs"] += len(nums)
        titles = []
        for n in nums:
            if n not in by_num:
                errs.append("%s: «البند %d» مش موجود في العقد (%s)" % (slug, n, contract_url))
                continue
            titles.append(by_num[n]["title"])
        if title and titles:
            if not any(t and (t.startswith(title) or title.startswith(t)) for t in titles):
                warns.append("%s: البند %s عنوانه في العقد «%s» والشرح بيقول «%s»"
                             % (slug, "/".join(str(n) for n in nums), " | ".join(titles), title))
    # كل ذكر رقم في النص (المقدمة، الأخطاء، الأسئلة) لازم يكون موجودًا في العقد
    for label, txt in texts:
        for m in re.finditer(r"البند(ان|ين)?\s+([^:.؛،]{2,60})", txt or ""):
            dual = bool(m.group(1))
            nums = ordinals_in(m.group(2))
            if not nums:
                continue
            for n in (nums[:2] if dual else nums[:1]):
                if n not in by_num:
                    errs.append("%s: %s يذكر «البند %d» وهو غير موجود في العقد" % (slug, label, n))
    return errs, warns, stats


def main():
    sys.path.insert(0, ROOT)
    import build
    total = 0
    rows_n = refs = duals = 0
    for d in build.EXPLAINED:
        texts = [("المقدمة", d.get("lede")), ("الوصف", d.get("desc")), ("الملخص", d.get("short"))]
        texts += [("أخطاء شائعة", " ".join(d.get("mistakes") or [])),
                  ("أسئلة", " ".join(q + " " + a for q, a in (d.get("faq") or [])))]
        errs, warns, st = check_explainer(d["slug"], d["contract"], d.get("clauses") or [], texts)
        rows_n += st["rows"]
        refs += st["refs"]
        duals += st["dual"]
        for w in warns:
            print("    تنبيه: " + w)
        if errs:
            for e in errs:
                print("%-40s FAIL | %s" % ("explained/%s.html" % d["slug"], e))
        total += len(errs)
    print("\nفحص أرقام البنود: %d شرحًا | صفوف: %d | إشارات بنود: %d (منها %d صفًا لبندين) | أخطاء: %d"
          % (len(build.EXPLAINED), rows_n, refs, duals, total))
    return total


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
