#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""توليد مدخلات المانيفست لصفحات العقود اللي مش موجودة فيه — من نص الصفحة نفسها.

    python3 tools/build_manifest_entries.py            # يولّد ويكتب
    python3 tools/build_manifest_entries.py --dry-run  # يقول الأرقام بس

لكل صفحة فيها #contract-fulltext ومش في tools/contracts_manifest.json:
  title = نص الـh1، required_clauses = عناوين بنودها (h3) بعد شيل «البند س:» و«◆»،
  is_agency = العنوان فيه «وكالة». المدخل بيتكتب بالـslug، فالعقود اللي عناوينها متشابهة تفضل منفصلة.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(ROOT, "tools", "contracts_manifest.json")


def body_of(html):
    m = re.search(r'<div[^>]*id="contract-fulltext"[^>]*>', html)
    if not m:
        return None
    start = m.end()
    depth, end = 1, None
    for mm in re.finditer(r"<(/?)div\b[^>]*>", html[start:]):
        depth += -1 if mm.group(1) == "/" else 0 if html[start + mm.start():start + mm.end()].endswith("/>") else 1
        if depth == 0:
            end = start + mm.start()
            break
    return html[start:end] if end else None


def main(argv=None):
    dry = "--dry-run" in (argv or sys.argv)
    man = json.load(open(MANIFEST, encoding="utf-8"))
    made = {}
    for f in sorted(os.listdir(ROOT)):
        if not f.endswith(".html"):
            continue
        slug = f[:-5]
        if slug in man:
            continue
        html = open(os.path.join(ROOT, f), encoding="utf-8", errors="ignore").read()
        if 'id="contract-fulltext"' not in html:
            continue
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", html, re.S)
        title = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", h1.group(1))).strip() if h1 else ""
        body = body_of(html) or ""
        heads = [re.sub(r"<[^>]+>", "", c).strip() for c in re.findall(r"<h3[^>]*>(.*?)</h3>", body, re.S)]
        clauses = [re.sub(r"^البند [^:]+:\s*", "", h).split("◆")[-1].strip() for h in heads]
        made[slug] = {"title": title, "min_end_marks": 12, "is_agency": "وكالة" in title,
                      "required_clauses": clauses, "generated_from": "page"}
    print("صفحات عقود مش في المانيفست: %d" % len(made))
    print("منهم بعنوان h1: %d | بعناوين بنود: %d | متوسط البنود: %.1f" % (
        sum(1 for v in made.values() if v["title"]),
        sum(1 for v in made.values() if v["required_clauses"]),
        (sum(len(v["required_clauses"]) for v in made.values()) / len(made)) if made else 0))
    if not dry:
        man.update(made)
        json.dump(man, open(MANIFEST, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("المانيفست بقى %d مدخلًا" % len(man))
    return 0


if __name__ == "__main__":
    sys.exit(main())
