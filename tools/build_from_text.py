#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مسار النشر للنصوص المحوّلة: نص مستقل ← صفحة بنفس قالب المتجر ← باتش لوكيل المحتوى.

الاستخدام:
    python3 tools/build_from_text.py --text converted/foo.txt --out-dir /tmp/build
    python3 tools/build_from_text.py --text converted/*.txt --patch /tmp/out.diff

صيغة النص المحوّل (ملف UTF-8 واحد لكل عقد):

    title: عقد تقديم خدمات
    slug: services-contract
    category: خدمات واستشارات
    lead: سطر تعريفي قصير (اختياري)

    # التمهيد
    فقرة...

    # ١. التعريفات
    ١-١ فقرة أولى.
    ١-٢ فقرة ثانية.

    | العمود الأول | العمود الثاني |
    | قيمة | قيمة |

    - بند قائمة

قواعد التحويل (ثابتة ومقصودة):
  • السطر العلوي (title/slug/category/lead) بيانات وصفية، مش متن.
  • `#` أو `##` = قسم عقد: يتحول إلى <div class="art" id="ft-sec-N"><h3 id="clause-N">…</h3></div>
    زي كل صفحات المتجر، وبيتبني منه فهرس البنود <ul class="clauses">.
  • أي سطر عادي = فقرة <p>، والأرقام الغربية في بداية الفقرة بتتحول لهندية (معيار الموقع).
  • سطور `|` = جدول ft-table داخل ft-scroll بنفس كلاسات المتجر.
  • سطور `-` = قائمة <ul>.

الخطوة اللي بعد كده في نفس السكربت: tools/publish_contract.py (الهيكل + الميتا + JSON-LD + البوابة)
وبعده git diff = الباتش.
"""
import argparse
import html as H
import os
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dl_links import unify_v  # noqa: E402  توحيد ?v= على sha256 من الملف نفسه

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

AR_DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")
ARABIC_ORDINALS = ["", "١", "٢", "٣", "٤", "٥", "٦", "٧", "٨", "٩", "١٠", "١١", "١٢",
                   "١٣", "١٤", "١٥", "١٦", "١٧", "١٨", "١٩", "٢٠"]


def to_arabic_digits(s):
    return s.translate(AR_DIGITS)


def parse(text):
    """يرجع dict فيه الميتا وقائمة بلوكات مرتبة."""
    meta = {}
    blocks = []
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    i = 0
    # بيانات وصفية أعلى الملف
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue
        m = re.match(r"^(title|slug|category|lead|desc|العنوان|التصنيف|الوصف|المقدمة)\s*:\s*(.+)$", line, re.I)
        if not m:
            break
        key = {"العنوان": "title", "التصنيف": "category",
               "الوصف": "lead", "المقدمة": "lead"}.get(m.group(1), m.group(1).lower())
        meta[key] = m.group(2).strip()
        i += 1
    para = []

    def flush_para():
        if para:
            blocks.append({"p": " ".join(para).strip()})
            para.clear()

    while i < len(lines):
        raw = lines[i]
        line = raw.strip()
        if not line:
            flush_para()
            i += 1
            continue
        if re.match(r"^#{1,3}\s+", line):
            flush_para()
            level = len(line) - len(line.lstrip("#"))
            blocks.append({"h": line[level:].strip(), "level": level})
            i += 1
            continue
        if line.startswith("|"):
            flush_para()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                    rows.append(cells)
                i += 1
            if rows:
                blocks.append({"table": rows})
            continue
        if re.match(r"^[-•]\s+", line):
            flush_para()
            items = []
            while i < len(lines) and re.match(r"^[-•]\s+", lines[i].strip()):
                items.append(re.sub(r"^[-•]\s+", "", lines[i].strip()))
                i += 1
            blocks.append({"ul": items})
            continue
        para.append(line)
        i += 1
    flush_para()
    return meta, blocks


def clean_blocks(blocks, title):
    """تنضيف عناوين النصوص المحوّلة:

    1. عنوان بيكرر عنوان العقد ومتبوع بجدول = قسم بيانات، بيتشال (الجدول شايل عنوان أعمدته).
    2. عنوان مكرر ومتبوع بجدول، وفيه نسخة تانية منه بعدها نص = عنوان غلط، بيتشال.
    3. قسم عبارة عن جدول بس وعنوانه مش «البند…» = لافتة ظاهرة من غير ما تدخل الفهرس.
    """
    def is_table(b):
        return "table" in b
    hs = [b["h"].strip() for b in blocks if "h" in b]
    t = (title or "").strip()
    t_norm = re.sub(r"^نموذج\s+", "", t)
    out = []
    for i, b in enumerate(blocks):
        if "h" in b:
            h = b["h"].strip()
            nxt = blocks[i + 1] if i + 1 < len(blocks) else None
            nxt_table = bool(nxt and is_table(nxt))
            if nxt_table and (h == t or h == t_norm):
                continue
            if nxt_table and hs.count(h) > 1:
                after = [blocks[j + 1] for j, x in enumerate(blocks)
                         if "h" in x and x["h"].strip() == h and j + 1 < len(blocks)]
                if any(a and not is_table(a) for a in after):
                    continue
            if nxt_table and not re.match(r"^(البند|[٠-٩0-9]+\s*[.\-–])", h):
                out.append({"h": h, "level": 3, "label": True})
                continue
        out.append(b)
    return out


def render_body(meta, blocks):
    """جسم #contract-fulltext بنفس عادات صفحات المتجر."""
    title = meta.get("title") or ""
    caption = H.escape(title)
    out = []
    if title:
        out.append("<h2>%s</h2>" % H.escape(title))
    if meta.get("lead"):
        out.append("<p>%s</p>" % H.escape(meta["lead"]))
    # لو النص بيرقّم بنوده بنفسه («البند الأول…») منضيفش ترقيم تلقائي
    self_numbered = any("h" in b and re.match(r"^\s*البند\b", b["h"]) for b in blocks)
    sec_no = 0
    sections = []
    for b in blocks:
        if "h" in b:
            if b.get("label"):
                out.append("<p><strong>%s</strong></p>" % H.escape(to_arabic_digits(b["h"])))
                continue
            sec_no += 1
            text = b["h"]
            # ترقيم تلقائي لو العنوان مش مرقّم أصلًا
            if not self_numbered and not re.match(r"^([٠-٩0-9]+\s*[.\-–]|البند\b)", text):
                text = "%s. %s" % (ARABIC_ORDINALS[sec_no] if sec_no < len(ARABIC_ORDINALS) else to_arabic_digits(str(sec_no)), text)
            text = to_arabic_digits(text)
            sections.append(text)
            if b.get("level", 1) >= 3:
                out.append("<p><strong>%s</strong></p>" % H.escape(text))
            else:
                out.append('<div class="art" id="ft-sec-%d"><h3 id="clause-%d">%s</h3></div>'
                           % (sec_no, sec_no, H.escape(text)))
            continue
        if "p" in b:
            out.append("<p>%s</p>" % H.escape(to_arabic_digits(b["p"])))
            continue
        if "ul" in b:
            out.append("<ul>" + "".join("<li>%s</li>" % H.escape(to_arabic_digits(x)) for x in b["ul"]) + "</ul>")
            continue
        if "table" in b:
            rows = b["table"]
            head = rows[0]
            body = rows[1:]
            thead = "<thead><tr>" + "".join(
                '<th scope="col">%s</th>' % H.escape(to_arabic_digits(c)) for c in head) + "</tr></thead>"
            tbody = ""
            if body:
                tbody = "<tbody>" + "".join(
                    "<tr>" + "".join("<td>%s</td>" % H.escape(to_arabic_digits(c)) for c in r) + "</tr>"
                    for r in body) + "</tbody>"
            out.append('<div class="ft-scroll"><table class="ft-table ft-wide" dir="rtl">'
                       '<caption class="sr-only">%s</caption>%s%s</table></div>' % (caption, thead, tbody))
    body = "\n".join(out)
    toc = "".join('<li><a href="#clause-%d">%s</a></li>' % (n + 1, H.escape(t)) for n, t in enumerate(sections))
    return body, toc, sections


def build_assets(meta, blocks, slug, og=True):
    """src/<slug>.json + files/<slug>.docx + og/<slug>.jpg — نفس اللي بيستخدمه المتجر."""
    import json
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    src_dir = os.path.join(ROOT, "src")
    os.makedirs(src_dir, exist_ok=True)
    src = os.path.join(src_dir, slug + ".json")
    data = {"title": meta["title"], "blocks": []}
    for b in blocks:
        if "h" in b:
            data["blocks"].append({"h": b["h"]})
        elif "p" in b:
            data["blocks"].append({"p": b["p"]})
        elif "ul" in b:
            for item in b["ul"]:
                data["blocks"].append({"p": item})
        elif "table" in b:
            data["blocks"].append({"table": b["table"]})
    json.dump(data, open(src, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    docx_path = os.path.join(ROOT, "files", slug + ".docx")
    os.makedirs(os.path.dirname(docx_path), exist_ok=True)
    from make_docx import build as build_docx
    try:
        build_docx(src, docx_path)
    except Exception as e:  # الملف بيفضل مطلوب للصفحة، بس من غير ما نكسر البناء
        print("تحذير: Word ما اتبناش (%s)" % e, file=sys.stderr)

    if not og:
        return {"og": None, "docx": docx_path, "src": src}
    og_path = os.path.join(ROOT, "og", slug + ".jpg")
    os.makedirs(os.path.dirname(og_path), exist_ok=True)
    import importlib.util
    spec = importlib.util.spec_from_file_location("make_og", os.path.join(ROOT, "tools", "make_og.py"))
    og = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(og)
    preview = None
    for ext in (".webp", ".png", ".jpg"):
        cand = os.path.join(ROOT, "assets", "preview", slug + "-page1-v4" + ext)
        if os.path.exists(cand):
            preview = cand
            break
    tag = "النص كامل على الصفحة، مجانًا وبدون حساب"
    if preview:
        og.build(og_path, meta["title"], tag=tag, preview=preview)
    else:
        og.build_plain(og_path, meta["title"], tag)
    return {"og": og_path, "docx": docx_path, "src": src}


def build_one(text_path, out_dir, push=False):
    meta, blocks = parse(open(text_path, encoding="utf-8").read())
    for k in ("title", "slug"):
        if not meta.get(k):
            raise SystemExit("%s: ناقص %s في أعلى الملف" % (text_path, k))
    slug = re.sub(r"[^a-z0-9\-]+", "-", meta["slug"].lower()).strip("-")
    body, toc, sections = render_body(meta, blocks)
    os.makedirs(out_dir, exist_ok=True)
    body_path = os.path.join(out_dir, slug + ".body.html")
    open(body_path, "w", encoding="utf-8").write(body)
    cmd = [sys.executable, os.path.join(ROOT, "tools", "publish_contract.py"),
           "--slug", slug, "--body", body_path,
           "--title", meta["title"], "--category", meta.get("category", "عقود")]
    if not push:
        cmd.append("--no-push")
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout[-2000:], file=sys.stderr)
        print(r.stderr[-2000:], file=sys.stderr)
        raise SystemExit("publish_contract فشل على %s" % slug)
    page = os.path.join(ROOT, slug + ".html")
    assets = build_assets(meta, blocks, slug)
    # فهرس البنود: من أقسام النص المحوّل نفسه
    h = open(page, encoding="utf-8").read()
    h = re.sub(r'<meta property="og:image" content="[^"]*"',
               '<meta property="og:image" content="%s/og/%s.jpg"' % ("https://arabiccontracts.com", slug), h, count=1)
    h = re.sub(r'<meta name="twitter:image" content="[^"]*"',
               '<meta name="twitter:image" content="%s/og/%s.jpg"' % ("https://arabiccontracts.com", slug), h, count=1)
    # «انظر أيضًا» في الهيكل بيشاور على نموذج الوكالة — مش بتاع العقد الجديد
    h = re.sub(r'<p[^>]*>\s*انظر أيضًا:.*?</p>', '', h, flags=re.S, count=1)
    h = re.sub(r'<ul class="clauses">.*?</ul>',
               '<ul class="clauses">' + toc + "</ul>", h, flags=re.S, count=1)
    open(page, "w", encoding="utf-8").write(h)
    unify_v(page)                      # ?v= = sha256(الملف)[:8] — من الملف نفسه، مش مكتوب بالإيد
    return {"slug": slug, "page": page, "og": assets["og"], "docx": assets["docx"], "src": assets["src"],
            "sections": len(sections),
            "paragraphs": sum(1 for b in blocks if "p" in b),
            "tables": sum(1 for b in blocks if "table" in b)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--text", nargs="+", required=True)
    ap.add_argument("--out-dir", default=tempfile.mkdtemp(prefix="converted-"))
    ap.add_argument("--patch", help="اكتب git diff للصفحات الجديدة في الملف ده")
    ap.add_argument("--push", action="store_true", help="شغّل بوابة النشر كاملة")
    a = ap.parse_args()
    done = []
    for t in a.text:
        done.append(build_one(t, a.out_dir, a.push))
        print("bنيت: %(slug)s — %(sections)d قسم، %(paragraphs)d فقرة، %(tables)d جدول" % done[-1])
    if a.patch:
        files = [d["page"] for d in done] + [d["og"] for d in done] + [d["docx"] for d in done] + [d["src"] for d in done]
        rel = [os.path.relpath(f, ROOT) for f in files]
        subprocess.run(["git", "add", "-N"] + rel, cwd=ROOT, check=False)
        diff = subprocess.run(["git", "diff", "--binary", "--"] + rel, cwd=ROOT, capture_output=True, text=True).stdout
        open(a.patch, "w", encoding="utf-8").write(diff)
        print("الباتش: %s (%d بايت)" % (a.patch, len(diff)))


if __name__ == "__main__":
    main()
