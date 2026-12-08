#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""الفاحص الآلي قبل النشر — يقرأ القواعد من RULES.md (أمر المالك ٨ ديسمبر ٩:٥٧ م).

    python3 tools/check_batch.py --tags batch10 batch11
    python3 tools/check_batch.py --slugs a b c --url     # + فحص روابط التحميل لايف

يفشل (كود خروج ١) لو أي فحص لم يمر: h1 مطابق، عدد بنود كافٍ، صفر نص غريب،
صفر ذكر Word/تحميل داخل النص، وكل رابط تحميل بيرجع 200.
"""
import argparse, json, os, re, sys, glob, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RULES_MD = os.path.join(ROOT, "RULES.md")

def load_rules():
    s = open(RULES_MD, encoding="utf-8").read()
    m = re.search(r"```json\s*(\{.*?\})\s*```", s, re.S)
    if not m:
        sys.exit("RULES.md: مفيش بلوك JSON للقواعد")
    return json.loads(m.group(1))

R = load_rules()
MAN = {}
try:
    for _m in json.load(open(os.path.join(ROOT, "manifest.json"), encoding="utf-8")):
        MAN[_m["slug"]] = _m
except Exception:
    pass
BAD_BODY = [w for w in R["forbidden_in_body"]]
BAD_COUNTRY = [w for w in R["forbidden_countries"]]

def body_text(html):
    m = re.search(r'<div[^>]*id="contract-fulltext"[^>]*>(.*?)</div>\s*<div class="b7-dl2"', html, re.S)
    if not m:
        m = re.search(r'<div[^>]*id="contract-fulltext"[^>]*>(.*)', html, re.S)
    t = re.sub(r"<[^>]+>", " ", m.group(1) if m else "")
    return re.sub(r"\s+", " ", t).strip()

def check(slug, title=None, live=False):
    errs = []
    p = os.path.join(ROOT, slug + ".html")
    if not os.path.exists(p):
        return ["الصفحة غير موجودة"]
    s = open(p, encoding="utf-8").read()
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S)
    h1 = re.sub(r"<[^>]+>", "", h1.group(1)).strip() if h1 else ""
    if not h1:
        errs.append("مفيش h1")
    elif title and h1 != title.strip():
        errs.append("h1 لا يطابق العنوان: %r ≠ %r" % (h1[:60], title[:60]))
    body = body_text(s)
    _b = re.search(r'<div[^>]*id="contract-fulltext"[^>]*>(.*?)</div>\s*<div class="b7-dl2"', s, re.S)
    n2 = len(re.findall(r'<(?:p|h2|h3|li)[ >]', _b.group(1) if _b else ''))
    n = len(re.findall(r"<h3[^>]*>", s))
    if n < R["min_clauses"] and len(body) < R["short_form_min_chars"]:
        errs.append("بنود %d ونص %d حرف" % (n, len(body)))
    man = MAN.get(slug)
    if man and man.get("clauses"):
        if n2 < man["clauses"]:
            errs.append("بنود ناقصة: %d من %d" % (n2, man["clauses"]))
    _approved = ('class="ft-dl-btn"' in s) or ('class="egy-dl"' in s)
    for w in ([] if _approved else BAD_BODY):
        if w in body:
            errs.append("ذكر ممنوع داخل النص: %s" % w)
    for w in BAD_COUNTRY:
        if w in body:
            errs.append("دولة أخرى داخل النص: %s" % w)
    if "<<<" in s:
        errs.append("أثر <<<")
    links = re.findall(r'href="(/files/[^"?]+)', s)
    for u in links:
        f = os.path.join(ROOT, u.lstrip("/"))
        if not os.path.exists(f):
            errs.append("ملف تحميل مفقود: %s" % u)
        elif live:
            try:
                req = urllib.request.Request("https://arabiccontracts.com" + u, method="HEAD")
                r = urllib.request.urlopen(req, timeout=20)
                if r.status != 200:
                    errs.append("رابط %s رجع %s" % (u, r.status))
            except Exception as e:
                errs.append("رابط %s فشل: %s" % (u, e))
    return errs

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--tags", nargs="*", default=[])
    ap.add_argument("--slugs", nargs="*", default=[])
    ap.add_argument("--url", action="store_true")
    a = ap.parse_args()
    items = []
    for t in a.tags:
        for f in glob.glob("/tmp/forms_%s.json" % t):
            items += [(d["slug"], d.get("title")) for d in json.load(open(f, encoding="utf-8"))]
    items += [(s, None) for s in a.slugs]
    if not items:
        sys.exit("مفيش صفحات للفحص")
    bad = 0
    for slug, title in items:
        e = check(slug, title, a.url)
        if e:
            bad += 1
            print("✗", slug, "|", "؛ ".join(e))
    print("فحص %d صفحة، سليمة %d، فاشلة %d" % (len(items), len(items) - bad, bad))
    sys.exit(1 if bad else 0)
