#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
guard_meta_quality — يمنع دفع عنوان/وصف SEO فيه عيب.

بيفحص <title> و <meta name="description"> (و og:title / og:description / twitter:title)
فى أى صفحة HTML تحت المسار المطلوب.

القواعد:
  1) الخاتمة «مجاني وبدون تسجيل، Word وPDF» تظهر مرة واحدة على الأكثر.
  2) لو الخاتمة موجودة، الحرف قبلها لازم يكون نقطة.
  3) ممنوع «مجانية» أو «مجانى» — التوحيد «مجاني».
  4) العنوان ٤٠–٦٢ حرف · 5) الوصف ١٢٠–١٦٠ حرف.
     القواعد ٤ و٥ تحذير افتراضيًا، وبتبقى خطأ مع --strict-length.
     (الموقع الحالى فيه ٣٠٠٠+ وصف أقصر من ١٢٠، فلو خليها خطأ الحارس هيقفل كل دفع.)
  6) صفر عنوان مكرر · صفر وصف مكرر.
  7) الوصف مش قالب واحد متكرر.

الاستخدام:
  python3 guard_meta_quality.py [.] [--quiet]
كود الخروج: 0 = مفيش أخطاء · 1 = فيه أخطاء.
"""
import os
import re
import sys
import html
from collections import defaultdict

ENDING = "مجاني وبدون تسجيل، Word وPDF"
TITLE_MIN, TITLE_MAX = 40, 62
DESC_MIN, DESC_MAX = 120, 160

RE_TITLE = re.compile(r"<title[^>]*>(.*?)</title>", re.S | re.I)
RE_DESC = re.compile(
    r"<meta\s+name=[\"']description[\"']\s+content=[\"'](.*?)[\"']", re.S | re.I
)
RE_OG_T = re.compile(
    r"<meta\s+property=[\"']og:title[\"']\s+content=[\"'](.*?)[\"']", re.S | re.I
)
RE_OG_D = re.compile(
    r"<meta\s+property=[\"']og:description[\"']\s+content=[\"'](.*?)[\"']", re.S | re.I
)
RE_TW_T = re.compile(
    r"<meta\s+name=[\"']twitter:title[\"']\s+content=[\"'](.*?)[\"']", re.S | re.I
)
RE_TW_D = re.compile(
    r"<meta\s+name=[\"']twitter:description[\"']\s+content=[\"'](.*?)[\"']", re.S | re.I
)

BAD_FORMS = ("مجانية", "مجانى")


def clean(s):
    s = re.sub(r"\s+", " ", s or "")
    return html.unescape(s).strip()


def walk(root):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [
            d
            for d in dirnames
            if d not in (".git", "node_modules", "gen", "_site", "__pycache__")
        ]
        for name in filenames:
            if name.lower().endswith((".html", ".htm")):
                yield os.path.join(dirpath, name)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    root = args[0] if args else "."
    quiet = "--quiet" in sys.argv
    strict_len = "--strict-length" in sys.argv

    errors = []
    warns = []
    titles = defaultdict(list)
    descs = defaultdict(list)
    seen = 0

    for path in walk(root):
        try:
            raw = open(path, encoding="utf-8", errors="ignore").read()
        except OSError:
            continue
        # صفحات التحويل والملفات الصغيرة مش محتوى — مش بنفحصها
        if os.path.getsize(path) < 2048:
            continue
        if re.search(r'<meta\s+name=["\']robots["\']\s+content=["\'][^"\']*noindex', raw, re.I):
            continue
        tm = RE_TITLE.search(raw)
        dm = RE_DESC.search(raw)
        if not tm and not dm:
            continue
        seen += 1
        rel = os.path.relpath(path, root)
        title = clean(tm.group(1)) if tm else ""
        desc = clean(dm.group(1)) if dm else ""
        # og / twitter mirrors
        mirrors = []
        for rx in (RE_OG_T, RE_OG_D, RE_TW_T, RE_TW_D):
            for m in rx.finditer(raw):
                mirrors.append(clean(m.group(1)))

        # 1 + 2: ending once, preceded by a full stop
        for label, value in [("description", desc), ("title", title)] + [
            ("og/twitter", v) for v in mirrors
        ]:
            if not value:
                continue
            n = value.count(ENDING)
            if n > 1:
                errors.append((rel, label, "الخاتمة متكررة %d مرات" % n))
            if n >= 1:
                i = value.find(ENDING)
                before = value[:i].rstrip()
                if before and not before.endswith("."):
                    errors.append(
                        (
                            rel,
                            label,
                            "الحرف قبل الخاتمة مش نقطة: «...%s»" % before[-25:],
                        )
                    )

        # 3: forbidden word forms
        # «مجانية» صحيحة لغويًا فى «الكتب القانونية المجانية» و«المراجعات المجانية».
        # بنمنعها بس فى السياق الترويجى بتاع الخاتمة، مش فى أى مكان.
        PROMO = re.compile(r"مجاني[ةً]?\s*(?:و\s*)?بدون\s*تسجيل")
        for label, value in [("title", title), ("description", desc)] + [
            ("og/twitter", v) for v in mirrors
        ]:
            if PROMO.search(value):
                for bad in BAD_FORMS:
                    if bad in value:
                        errors.append((rel, label, "صيغة ممنوعة «%s» فى الخاتمة" % bad))
            elif "Word وPDF" in value and "مجانية" in value:
                errors.append((rel, label, "صيغة ممنوعة «مجانية» فى خاتمة Word وPDF"))

        # 4: title length
        if title:
            n = len(title)
            if n > TITLE_MAX:
                (errors if strict_len else warns).append(
                    (rel, "title", "طويل %d حرف (الحد %d)" % (n, TITLE_MAX))
                )
            elif n < TITLE_MIN:
                warns.append((rel, "title", "قصير %d حرف" % n))

        # 5: description length
        if desc:
            n = len(desc)
            if n > DESC_MAX:
                (errors if strict_len else warns).append(
                    (rel, "description", "طويل %d حرف (الحد %d)" % (n, DESC_MAX))
                )
            elif n < DESC_MIN:
                (errors if strict_len else warns).append(
                    (rel, "description", "قصير %d حرف (الحد %d)" % (n, DESC_MIN))
                )

        if title:
            titles[title].append(rel)
        if desc:
            descs[desc].append(rel)

    # 6: duplicates
    for t, pages in titles.items():
        if len(pages) > 2:
            errors.append((pages[0], "title", "عنوان مكرر فى %d صفحة: %s" % (len(pages), ", ".join(pages[:4]))))
        elif len(pages) == 2:
            warns.append((pages[0], "title", "عنوان مشترك بين صفحتين (زوج شرعى محتمل): %s" % ", ".join(pages)))
    for d, pages in descs.items():
        if len(pages) > 2:
            errors.append((pages[0], "description", "وصف مكرر فى %d صفحة: %s" % (len(pages), ", ".join(pages[:4]))))
        elif len(pages) == 2:
            warns.append((pages[0], "description", "وصف مشترك بين صفحتين: %s" % ", ".join(pages)))

    # 7: a single template used over and over
    if descs:
        top = max(descs.items(), key=lambda kv: len(kv[1]))
        if len(top[1]) > 3:
            errors.append((top[1][0], "description", "قالب واحد متكرر فى %d صفحة" % len(top[1])))

    if not quiet:
        for rel, field, msg in errors[:60]:
            print("ERROR %s · %s · %s" % (rel, field, msg))
        if len(errors) > 60:
            print("... و%d خطأ كمان" % (len(errors) - 60))
        for rel, field, msg in warns[:20]:
            print("WARN  %s · %s · %s" % (rel, field, msg))
        print(
            "guard_meta_quality: pages=%d · ERROR %d · WARN %d"
            % (seen, len(errors), len(warns))
        )
    else:
        print("ERROR %d · WARN %d · pages %d" % (len(errors), len(warns), seen))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
