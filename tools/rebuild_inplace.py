#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""إعادة بناء صفحات موجودة من نصوص محوّلة: بيستبدل جسم #contract-fulltext والفهرس بس،
ويسيب الميتا والـcanonical والـJSON-LD وصورة og زي ما هي. ويعيد بناء ملف Word.

    python3 tools/rebuild_inplace.py --text DIR --out /tmp/report.json
"""
import argparse, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_from_text import parse, render_body, build_assets, clean_blocks, ROOT  # noqa
from dl_links import unify_v  # noqa


def replace_container(h, body_html):
    """يستبدل محتوى <div id="contract-fulltext"> بالجسم الجديد، بمطابقة أقواس متوازنة."""
    m = re.search(r'<div[^>]*id="contract-fulltext"[^>]*>', h)
    if not m:
        raise SystemExit("مفيش #contract-fulltext")
    start = m.end()
    depth = 1
    i = start
    while i < len(h) and depth:
        nxt_open = h.find("<div", i)
        nxt_close = h.find("</div>", i)
        if nxt_close == -1:
            break
        if nxt_open != -1 and nxt_open < nxt_close:
            depth += 1
            i = nxt_open + 4
        else:
            depth -= 1
            if depth == 0:
                return h[:start] + "\n" + body_html + "\n" + h[nxt_close:]
            i = nxt_close + 6
    raise SystemExit("مش لاقي قفلة #contract-fulltext")


def page_h1(h):
    m = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S)
    return re.sub(r'<[^>]+>', '', m.group(1)).strip() if m else ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--text", required=True, help="مجلد فيه ملفات .txt")
    ap.add_argument("--out", help="تقرير JSON")
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    files = sorted(f for f in os.listdir(a.text) if f.endswith(".txt"))
    if a.limit:
        files = files[:a.limit]
    rows, failed = [], []
    for fn in files:
        path = os.path.join(a.text, fn)
        try:
            meta, blocks = parse(open(path, encoding="utf-8").read())
            slug = re.sub(r"[^a-z0-9\-]+", "-", meta["slug"].lower()).strip("-")
            page = os.path.join(ROOT, slug + ".html")
            h = open(page, encoding="utf-8").read()
            title = page_h1(h) or meta["title"]
            blocks = clean_blocks(blocks, title)
            body, toc, sections = render_body({"title": title, "lead": meta.get("lead")}, blocks)
            # شيل h2 العنوان من الجسم: الصفحة عندها h1 أصلًا
            body = re.sub(r'^<h2>[^<]*</h2>\s*', '', body)
            h2 = replace_container(h, body)
            h2 = re.sub(r'(<ul class="clauses">).*?(</ul>)',
                        lambda m: m.group(1) + toc + m.group(2), h2, count=1, flags=re.S)
            open(page, "w", encoding="utf-8").write(h2)
            unify_v(page)                  # ?v= = sha256(الملف)[:8] بعد كتابة الملف
            assets = build_assets({"title": title}, blocks, slug, og=False)
            rows.append({"slug": slug, "sections": len(sections),
                         "paragraphs": sum(1 for b in blocks if "p" in b),
                         "tables": sum(1 for b in blocks if "table" in b),
                         "page_bytes": os.path.getsize(page),
                         "docx_bytes": os.path.getsize(assets["docx"])})
        except SystemExit as e:
            failed.append({"file": fn, "reason": str(e)})
        except Exception as e:
            failed.append({"file": fn, "reason": "%s: %s" % (type(e).__name__, e)})
    rep = {"ok": len(rows), "failed": len(failed), "rows": rows, "failures": failed}
    if a.out:
        json.dump(rep, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("تم: %d — فشل: %d" % (len(rows), len(failed)))
    for f in failed[:10]:
        print("  فشل:", f["file"], "—", f["reason"][:120])


if __name__ == "__main__":
    main()
