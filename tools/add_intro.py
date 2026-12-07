#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تمهيد فريد ١٥٠-٢٥٠ كلمة لكل صفحة نموذج مفتوحة + ٢-٣ روابط داخلية.

المصدر: الصفحة نفسها (نص الـWord نفسه) — أسماء الأقسام والحقول والجداول.
مفيش نص قانوني جديد: الوصف بيعدّد اللي في المستند، مش بيفسّره.

    python3 tools/add_intro.py --pages a b c
    python3 tools/add_intro.py --thin 20          # أقل ٢٠ صفحة في عدد الكلمات
    python3 tools/add_intro.py --all-open
    python3 tools/add_intro.py --pages a --dry    # يعرض بس
"""
import re
import html
import json
import glob
import argparse
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARK = "<!-- intro-v1 -->"
STOP = {"contract", "request", "form", "agreement", "letter", "notice", "template",
        "certificate", "report", "sheet", "declaration", "the", "of", "and"}


def load(slug):
    return (ROOT / (slug + ".html")).read_text(encoding="utf-8")


def body_words(src):
    m = re.search(r"<main[^>]*>(.*?)</main>", src, re.S)
    c = m.group(1) if m else src
    c = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", c, flags=re.S)
    return len(re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", c))).split())


def facts(src):
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", src, re.S)
    title = html.unescape(re.sub(r"<[^>]+>", "", h1.group(1))).strip() if h1 else ""
    cl = re.search(r'<ul class="clauses">(.*?)</ul>', src, re.S)
    sections = [html.unescape(re.sub(r"<[^>]+>", "", x)).strip()
                for x in re.findall(r"<li[^>]*>(.*?)</li>", cl.group(1), re.S)] if cl else []
    ft = re.search(r'<div id="contract-fulltext"(.*)$', src, re.S)
    ft = ft.group(1) if ft else ""
    if not sections:
        sections = [html.unescape(re.sub(r"<[^>]+>", "", x)).strip()
                    for x in re.findall(r"<h3[^>]*>(.*?)</h3>", ft, re.S)][:12]
    fields = [html.unescape(re.sub(r"<[^>]+>", "", x)).strip().rstrip(":")
              for x in re.findall(r"<strong>(.*?)</strong>", ft, re.S)]
    fields = [f for f in dict.fromkeys(fields) if f and len(f) < 60]
    tables = len(re.findall(r"<table", ft))
    arts = len(re.findall(r'class="art"', ft))
    return title, sections, fields, tables, arts


def intro(title, sections, fields, tables, arts, slug, has_docx):
    v = int(hashlib.md5(slug.encode()).hexdigest(), 16) % 3
    n = len(sections) or arts or 1
    sec = "، ".join(sections[:6]) if sections else ""
    fl = fields[:10]
    p1 = {
        0: f"نموذج «{title}» جاهز للتعديل على بياناتك، ومقسّم إلى {n} أقسام" + (f": {sec}." if sec else "."),
        1: f"«{title}» مستند مقسّم إلى {n} أقسام" + (f"، أولها {sections[0]} وآخرها {sections[-1]}." if len(sections) > 1 else "."),
        2: f"الصفحة تعرض «{title}» كاملًا، وهو مبني على {n} أقسام" + (f" تبدأ بـ{sections[0]}." if sections else "."),
    }[v]
    p2 = ""
    if fl:
        p2 = "الحقول التي يقوم عليها النموذج: " + "، ".join(fl) + "."
        if len(fields) > 10:
            p2 = p2[:-1] + f"، وغيرها من الحقول التي تجدها داخل المستند."
    bits = []
    if tables:
        bits.append(f"{tables} جدولًا للبيانات" if tables > 2 else f"{tables} جدول للبيانات")
    if arts:
        bits.append(f"{arts} بندًا رئيسيًا")
    p3 = ("ويضم " + " و".join(bits) + "، تملأ خاناتها من واقع مستنداتك.") if bits else ""
    p4 = ("النص كامل على هذه الصفحة للقراءة قبل أي تنزيل، وملف Word مرفق لتعديله على حالتك."
          if has_docx else "النص كامل على هذه الصفحة للقراءة قبل أي تنزيل.")
    paras = [p1, p2, p3, p4]
    # اضبط الطول بين ١٥٠ و٢٥٠ كلمة
    extra = fields[10:]
    while len(" ".join(paras).split()) < 150 and extra:
        take = extra[:6]
        extra = extra[6:]
        paras.insert(3, "ومن حقوله أيضًا: " + "، ".join(take) + ".")
    while len(" ".join(paras).split()) > 250 and len(paras) > 2:
        paras.pop(-2)
    return paras, len(" ".join(paras).split())


def tokens(slug):
    return {t for t in re.split(r"[-_]", slug) if t and t not in STOP and len(t) > 2}


def pick_related(slug, titles, openp):
    mine = tokens(slug)
    scored = []
    for o in openp:
        if o == slug:
            continue
        sc = len(mine & tokens(o))
        if sc:
            scored.append((sc, o))
    scored.sort(key=lambda x: (-x[0], x[1]))
    return [o for _, o in scored[:3]]


def insert(src, paras, related, titles):
    block = [MARK, '<div class="intro">']
    block += ["<p>%s</p>" % html.escape(p) for p in paras]
    block.append("</div>")
    text = "\n".join(block)
    if related:
        text += ('\n<section class="related"><h2>نماذج ذات صلة</h2><ul class="clauses">'
                 + "".join('<li><a href="/%s.html">%s</a></li>' % (r, html.escape(titles.get(r, r)))
                           for r in related)
                 + "</ul></section>")
    m = re.search(r'<p class="lede">.*?</p>', src, re.S)
    if not m:
        return None
    return src[:m.end()] + "\n" + text + src[m.end():]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", nargs="*", default=[])
    ap.add_argument("--thin", type=int)
    ap.add_argument("--all-open", action="store_true")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()

    allp = [Path(f).stem for f in glob.glob(str(ROOT / "*.html"))]
    openp = []
    for p in allp:
        s = load(p)
        if not re.search(r'<meta name="robots"[^>]*noindex', s[:s.find("</head>")]):
            openp.append(p)
    titles = {}
    for p in openp:
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", load(p), re.S)
        titles[p] = html.unescape(re.sub(r"<[^>]+>", "", h1.group(1))).strip() if h1 else p

    if a.all_open:
        slugs = openp
    elif a.thin:
        slugs = [p for _, p in sorted((body_words(load(p)), p) for p in openp)][:a.thin]
    else:
        slugs = a.pages

    out = []
    for s in slugs:
        src = load(s)
        if MARK in src:
            out.append({"slug": s, "skipped": "عنده تمهيد"})
            continue
        t, secs, flds, tab, arts = facts(src)
        has_docx = (ROOT / "files" / (s + ".docx")).exists()
        paras, wc = intro(t or titles.get(s, s), secs, flds, tab, arts, s, has_docx)
        rel = pick_related(s, titles, openp)
        new = insert(src, paras, rel, titles)
        if new is None:
            out.append({"slug": s, "error": "مفيش lede"})
            continue
        if not a.dry:
            (ROOT / (s + ".html")).write_text(new, encoding="utf-8")
        out.append({"slug": s, "words": wc, "related": rel, "docx": has_docx,
                    "sections": len(secs), "fields": len(flds)})
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
