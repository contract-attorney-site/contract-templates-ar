#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""توليد مدخلات المانيفست لصفحات العقود — من ملف المصدر الأول، والصفحة كحل أخير.

    python3 tools/build_manifest_entries.py --dry-run
    python3 tools/build_manifest_entries.py [--sources /downloads] [--only slug1 slug2]

المصدر: ملف docx في مجلد المصادر اسمه <slug>-<hash>.docx أو <slug>.docx.
  title = العنوان الأول بعد البسملة (أو h1 الصفحة لو المصدر مفيهوش عنوان),
  required_clauses = عناوين البنود من نص المصدر.
لو مفيش مصدر: المدخل يتولّد من الصفحة ويُسجَّل generated_from="page" (فحص البنود يبقى إرشادي، مش حاجز).
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(ROOT, "tools", "contracts_manifest.json")


def body_of(html):
    m = re.search(r'<div[^>]*id="contract-fulltext"[^>]*>', html)
    if not m:
        return None
    start, depth, end = m.end(), 1, None
    for mm in re.finditer(r"<(/?)div\b[^>]*>", html[start:]):
        depth += -1 if mm.group(1) == "/" else 0 if html[start + mm.start():start + mm.end()].endswith("/>") else 1
        if depth == 0:
            end = start + mm.start()
            break
    return html[start:end] if end else None


def page_titles(path):
    html = open(path, encoding="utf-8", errors="ignore").read()
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", html, re.S)
    title = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", h1.group(1))).strip() if h1 else ""
    body = body_of(html) or ""
    heads = [re.sub(r"<[^>]+>", "", c).strip() for c in re.findall(r"<h3[^>]*>(.*?)</h3>", body, re.S)]
    return title, [re.sub(r"^البند [^:]+:\s*", "", h).split("◆")[-1].strip() for h in heads]


def source_titles(docx_path):
    import docx
    from docx.text.paragraph import Paragraph
    d = docx.Document(docx_path)
    paras = [Paragraph(ch, d).text.strip() for ch in d.element.body.iterchildren() if ch.tag.endswith("}p")]
    clauses = [re.sub(r"^البند [^:]+:\s*", "", p) for p in paras if re.match(r"^البند\s", p) and ":" in p]
    title = ""
    if "بسم الله الرحمن الرحيم" in paras:
        i = paras.index("بسم الله الرحمن الرحيم")
        for p in paras[i + 1:]:
            if p:
                title = p
                break
    return title, clauses


def find_source(slug, sources):
    if not os.path.isdir(sources):
        return None
    for f in sorted(os.listdir(sources)):
        if not f.endswith(".docx"):
            continue
        base = f[:-5]
        if base == slug or re.match(r"^%s-[0-9a-f]{8}$" % re.escape(slug), base):
            return os.path.join(sources, f)
    return None


def main(argv=None):
    argv = argv or sys.argv
    dry = "--dry-run" in argv
    sources = "/downloads"
    if "--sources" in argv:
        sources = argv[argv.index("--sources") + 1]
    only = None
    if "--only" in argv:
        i = argv.index("--only")
        only = [a for a in argv[i + 1:] if not a.startswith("--")]
    man = json.load(open(MANIFEST, encoding="utf-8"))
    made, from_src, from_page = {}, 0, 0
    for f in sorted(os.listdir(ROOT)):
        if not f.endswith(".html"):
            continue
        slug = f[:-5]
        if only and slug not in only:
            continue
        if slug in man and man[slug].get("generated_from") != "page":
            continue
        path = os.path.join(ROOT, f)
        if 'id="contract-fulltext"' not in open(path, encoding="utf-8", errors="ignore").read():
            continue
        ptitle, pclauses = page_titles(path)
        src = find_source(slug, sources)
        if src:
            try:
                stitle, sclauses = source_titles(src)
            except Exception:
                stitle, sclauses = "", []
            if sclauses:
                made[slug] = {"title": ptitle or stitle, "min_end_marks": 12, "is_agency": "وكالة" in (ptitle or stitle),
                              "required_clauses": sclauses, "generated_from": "source", "source_file": os.path.basename(src)}
                from_src += 1
                continue
        made[slug] = {"title": ptitle, "min_end_marks": 12, "is_agency": "وكالة" in ptitle,
                      "required_clauses": pclauses, "generated_from": "page"}
        from_page += 1
    print("مدخلات جديدة: %d | من ملف مصدر: %d | من الصفحة (إرشادي): %d" % (len(made), from_src, from_page))
    if not dry:
        man.update(made)
        json.dump(man, open(MANIFEST, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("المانيفست بقى %d مدخلًا" % len(man))
    return 0


if __name__ == "__main__":
    sys.exit(main())
