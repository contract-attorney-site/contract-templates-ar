#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة البناء — قواعد المالك ١٤-١٧ (2026-12-07).

أي صفحة بتعدّي من هنا قبل النشر، وإلا النشر يتوقف تلقائيًا.

    python3 tools/publish_gate.py --pages slug1 slug2 ...
    python3 tools/publish_gate.py --changed          # كل الصفحات المعدّلة في git
    python3 tools/publish_gate.py --all

القواعد:
١٤. ممنوع noindex · canonical لنفسها · عنوان وصف فريدين · محتوى فريد ·
    لينك داخلي واحد على الأقل (٣ كحد أقصى) · صورة alt.
١٥. كل صفحة جديدة تدخل sitemap.xml في نفس اليوم.
١٦. أي عيب فهرسة جديد يوقف النشر تلقائيًا (exit != 0).
١٧. المحتوى الفريد شرط بناء، مش مراجعة بعد النشر.

استثناءات (قرار المالك 2026-12-08):
• المسار المحذوف (git status بحالة D) يتخطى الفحص — الحذف مش مخالفة.
• قسم /en/ يتستثنى صريحًا من القواعد ١٤-١٧ (noindex بالتصميم، مش هدف حالي).
• صفحة التحويل (meta refresh) مش صفحة منشورة — تتخطى الفحص.
"""
import re
import sys
import glob
import json
import html
import argparse
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MIN_WORDS = 150          # حد التمهيد الفريد
MIN_LINKS, MAX_LINKS = 1, 3   # قرار المالك 2026-12-08: لينك داخلي واحد على الأقل
SITE = "https://arabiccontracts.com/"

TEXT = re.compile(r"<[^>]+>")


def read(slug):
    return (ROOT / (slug + ".html")).read_text(encoding="utf-8", errors="ignore")


def body_text(src):
    m = re.search(r"<main[^>]*>(.*?)</main>", src, re.S) or \
        re.search(r"<body[^>]*>(.*?)</body>", src, re.S)
    chunk = m.group(1) if m else src
    chunk = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", chunk, flags=re.S)
    chunk = re.sub(r"<nav[^>]*>.*?</nav>", " ", chunk, flags=re.S)
    chunk = re.sub(r"<footer[^>]*>.*?</footer>", " ", chunk, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(TEXT.sub(" ", chunk))).strip()


def meta(src, name=None, prop=None):
    if name:
        m = re.search(r'<meta\s+name="%s"\s+content="([^"]*)"' % re.escape(name), src)
    else:
        m = re.search(r'<meta\s+property="%s"\s+content="([^"]*)"' % re.escape(prop), src)
    return html.unescape(m.group(1)).strip() if m else ""


def check(slug, seen_titles, seen_desc, seen_body, sitemap):
    errs = []
    # استثناء صريح: /en/ خارج نطاق القواعد ١٤-١٧
    if slug.startswith("en/"):
        return errs
    p = ROOT / (slug + ".html")
    if not p.exists():
        return ["الملف غير موجود"]

    src = read(slug)
    # صفحة تحويل (meta refresh) مش صفحة منشورة — تتخطى الفحص
    if re.search(r'<meta\s+http-equiv="refresh"', src, re.I):
        return errs
    head = src[:src.find("</head>")] if "</head>" in src else src

    # ١٤/١ ممنوع noindex
    if re.search(r'<meta\s+name="robots"[^>]*noindex', head, re.I):
        errs.append("noindex على صفحة منشورة")

    # ١٤/٢ canonical لنفسها
    m = re.search(r'<link\s+rel="canonical"\s+href="([^"]+)"', head)
    want = SITE + slug + ".html"
    if not m:
        errs.append("مفيش canonical")
    elif m.group(1).rstrip("/") != want.rstrip("/"):
        errs.append("canonical مش لنفسها (%s)" % m.group(1))

    # ١٤/٣ عنوان ووصف فريدين
    title = meta(src, name=None, prop="og:title") or \
        (re.search(r"<title>(.*?)</title>", head, re.S).group(1).strip()
         if re.search(r"<title>(.*?)</title>", head, re.S) else "")
    desc = meta(src, name="description")
    if not title:
        errs.append("مفيش عنوان")
    if not desc:
        errs.append("مفيش وصف")
    if title and title in seen_titles:
        errs.append("عنوان مكرر مع %s" % seen_titles[title])
    if desc and desc in seen_desc:
        errs.append("وصف مكرر مع %s" % seen_desc[desc])
    if title:
        seen_titles.setdefault(title, slug)
    if desc:
        seen_desc.setdefault(desc, slug)

    # ١٤/٤ + ١٧ محتوى فريد (تمهيد حقيقي)
    body = body_text(src)
    words = len(body.split())
    if words < MIN_WORDS:
        errs.append("محتوى قصير (%d كلمة، الحد %d)" % (words, MIN_WORDS))
    key = body[:400]
    if key in seen_body:
        errs.append("محتوى مكرر مع %s" % seen_body[key])
    else:
        seen_body[key] = slug

    # ١٤/٥ روابط داخلية ٢-٣
    inner = set(re.findall(r'href="/([a-z0-9\-]+)\.html"', src))
    inner.discard(slug)
    if not (MIN_LINKS <= len(inner) <= MAX_LINKS):
        errs.append("روابط داخلية %d (المطلوب %d-%d)" % (len(inner), MIN_LINKS, MAX_LINKS))

    # ١٤/٦ صورة alt
    imgs = re.findall(r"<img\b[^>]*>", src)
    missing = [i for i in imgs if 'alt="' not in i or re.search(r'alt="\s*"', i)]
    if imgs and missing:
        errs.append("%d صورة بدون alt" % len(missing))

    # ١٥ الخريطة نفس اليوم
    if slug + ".html" not in sitemap:
        errs.append("مش في sitemap.xml")

    return errs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", nargs="*", default=[])
    ap.add_argument("--changed", action="store_true")
    ap.add_argument("--all", action="store_true")
    a = ap.parse_args()

    if a.changed:
        out = subprocess.run(["git", "diff", "--name-status", "HEAD"],
                             cwd=ROOT, capture_output=True, text=True).stdout
        slugs = []
        for line in out.splitlines():
            parts = line.split("\t")
            if len(parts) < 2:
                continue
            if parts[0].startswith("D"):
                continue          # المحذوف يتخطى الفحص
            path = parts[-1]
            if path.endswith(".html") and "/" not in path:
                slugs.append(Path(path).stem)
    elif a.all:
        slugs = sorted(Path(x).stem for x in glob.glob(str(ROOT / "*.html")))
    else:
        slugs = a.pages

    if not slugs:
        print("مفيش صفحات للفحص")
        return 0

    sm_path = ROOT / "sitemap.xml"
    sitemap = sm_path.read_text(encoding="utf-8", errors="ignore") if sm_path.exists() else ""

    seen_titles, seen_desc, seen_body = {}, {}, {}
    failed = {}
    for s in slugs:
        e = check(s, seen_titles, seen_desc, seen_body, sitemap)
        if e:
            failed[s] = e

    print(json.dumps({"checked": len(slugs), "failed": len(failed),
                      "details": failed}, ensure_ascii=False, indent=1))
    if failed:
        print("⛔ النشر متوقف: %d صفحة لم تعدّ البوابة." % len(failed), file=sys.stderr)
        return 1
    print("✅ كل الصفحات عدّت البوابة (%d)." % len(slugs))

    # فحص اللينكات والصور على مستوى الموقع كله — بيتشغّل مع كل دفعة
    links = subprocess.run([sys.executable, str(ROOT / "tools" / "site_links_check.py")],
                           cwd=str(ROOT), capture_output=True, text=True)
    print(links.stdout.strip())
    if links.returncode != 0:
        print("⛔ النشر متوقف: عيب في لينك داخلي أو صورة مكسورة.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
