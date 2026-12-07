#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""لوحة الحالة: من نتيجة البوابة إلى build/dashboard.html + build/dashboard.png (عرض ١٢٨٠).

    python3 tools/make_dashboard.py
"""
import html
import json
import os
import re
import subprocess
import sys

AR_MONTHS = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو",
             "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]
REASON = {
    "٠-التحميل": "الصفحة أو ملف الـWord مش بيفتح",
    "١-مطابقة النص": "نص مش مطابق للـWord",
    "٢-القطع": "نص أو زر مقطوع",
    "٣-الصور": "صورة ناقصة أو مش محمّلة",
    "٤-الأعداد": "عدد الكروت أو البنود غلط",
    "٥-رقم التليفون": "رقم تليفون مكتوب كنص",
    "٦-اللينكات": "لينك داخلي مكسور",
    "٧-الفرق البصري": "شكل الصفحة اتغير عن المعتمد",
    "٨-المدونة": "بيانات المقال ناقصة",
    "٩-إشعار المخالفة": "إشعار المخالفة ناقص",
    "R2-لينك مكسور": "لينك فيه %s",
    "R3-عدد أو بديل فاضي": "رقم فاضي في النص",
    "١ب-سطر حقوق زايد": "سطر حقوق جوّه نص العقد",
    "١ج-افتتاحية مختلفة": "افتتاحية العقد مختلفة عن الـWord",
    "R4أ-مفيش وسم": "مفيش وسم صورة مشاركة",
    "R4ب-صورة عامة": "صورة مشاركة عامة مش خاصة بالصفحة",
    "R4ج-صورة مكسورة": "صورة المشاركة ٤٠٤",
    "R5-فهرسة وكانونيكال": "فهرسة أو كانونيكال غلط",
    "R6-واتساب": "لينك واتساب غلط",
    "R7-أصل ناقص": "ملف أو صورة مش موجودة",
    "R8-عنوان ووصف": "عنوان أو وصف ناقص",
    "R9-عبارة ممنوعة": "عبارة ممنوعة في الصفحة",
    "R10-معاينة فاضية": "معاينتها غلاف فاضي",
    "R10-معاينة مكررة": "معاينة مكررة",
    "R15-وصف ناقص": "وصف الصفحة ناقص",
    "R16-مقال قديم ناقص": "مقال قديم بلا روابط أو كانونيكال",
    "R17-صورة بلا alt": "صورة بلا وصف بديل",
    "R20-خلط أرقام": "خلط أرقام هندية ولاتينية",
}


DEFS = [
    ("٠-التحميل", "توكن ?v= في رابط التحميل يطابق sha الملف اللي الرابط بيقدّمه فعلاً (عدم تطابق = رفض)."),
    ("١ب-سطر حقوق زايد", "سطر «جميع الحقوق محفوظة — arabiccontracts.com» جوّه حاوية نص العقد، ومش موجود في الـWord."),
    ("١ج-افتتاحية مختلفة", "افتتاحية العقد مختلفة: الـWord فيه سطر «نموذج إرشادي…» والصفحة فيها جملة «أُبرم هذا العقد بين كل من»."),
    ("١-مطابقة النص", "كل فقرة وخلية في الـWord موجودة حرفيًا جوه #contract-fulltext، ومفيش كلمة زيادة في الصفحة مش في الـWord (عناصر الصفحة مستثناة)."),
    ("٢-القطع", "نص أو زر مقصوص فعليًا في المتصفح: حاوية overflow مخفي، أو سطر خارج حدوده، أو زر أوسع من حاويته."),
    ("٣-الصور", "كل صورة بترجع 200 وبتتحمّل فعلاً (naturalWidth أكبر من صفر)."),
    ("٤-الأعداد", "عدد الكروت والمعاينات مطابق، ومفيش رقم مكتوب بالإيد في النص."),
    ("٥-رقم التليفون", "مفيش رقم تليفون مكتوب كنص، ومفيش tel:، ومفيش رقم في البيانات المنظمة."),
    ("٦-اللينكات", "كل href داخلي (نفس الدومين أو نسبي، وبيشمل ملفات css/الصور المربوطة) بيرجع 200. اللينكات الخارجية و429 و503 مستثناة."),
    ("٧-الفرق البصري", "شكل الصفحة مطابق للشكل المعتمد بمقارنة السكرين، مش النص بس."),
    ("٨-المدونة", "كل مقال فيه H1 وtitle وJSON-LD صالح."),
    ("٩-إشعار المخالفة", "الصفحة موجودة في الكتالوج وفي sitemap."),
    ("R2-لينك مكسور", "مفيش href فيه %s أو بلاسهولدر."),
    ("R3-عدد أو بديل فاضي", "مفيش قوسين فاضيين () ولا قيمة بديل فاضية في النص."),
    ("R4أ-مفيش وسم", "الصفحة مفيهاش وسم og:image خالص."),
    ("R4ب-صورة عامة", "og:image بيشاور على og.jpg المشترك: الملف موجود وبيرجع 200، بس الصورة مش خاصة بالصفحة."),
    ("R4ج-صورة مكسورة", "og:image بيشاور على ملف بيرجع 404 أو أصغر من 400 بايت."),
    ("R5-فهرسة وكانونيكال", "الصفحة المنشورة مش noindex، وفيها canonical بيشاور على نفسها."),
    ("R6-واتساب", "لينك واتساب بصيغة wa.me/2010… (لينكات المشاركة wa.me/?text= مستثناة)."),
    ("R7-أصل ناقص", "كل ملف محلي (css/js/صورة) بيرجع 200."),
    ("R8-عنوان ووصف", "title وmeta description موجودين وطويلين كفاية."),
    ("R9-عبارة ممنوعة", "مفيش عبارة من قائمة العبارات الممنوعة."),
    ("R10-معاينة فاضية", "صورة المعاينة مش لون واحد أكتر من 90% (يعني مش غلاف فاضي)."),
    ("R10-معاينة مكررة", "مفيش صورتين معاينة بنفس البصمة على صفحتين مختلفتين."),
    ("R15-وصف ناقص", "في meta description للصفحة."),
    ("R16-مقال قديم ناقص", "كل مقال فيه لينك داخلي وكانونيكال."),
    ("R17-صورة بلا alt", "كل صورة ليها alt مش فاضي."),
    ("R20-خلط أرقام", "مفيش خلط أرقام عربية-هندية ولاتينية جوه #contract-fulltext في نفس الصفحة."),
]
DEFMAP = dict(DEFS)


def ar_digits(s):
    return str(s).translate(str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩"))


def ar_date(ts):
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})\s+(\d{2}):(\d{2})", ts or "")
    if not m:
        return ts or ""
    y, mo, d, hh, mm = (int(x) for x in m.groups())
    h12 = hh % 12 or 12
    suf = "ص" if hh < 12 else "م"
    return "%s %s %s، %s:%s %s" % (ar_digits(d), AR_MONTHS[mo - 1], ar_digits(y),
                                   ar_digits(h12), ar_digits("%02d" % mm), suf)


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join(ROOT, ".gate", "state.json")
BUILD = os.path.join(ROOT, "build")
OUT_HTML = os.path.join(BUILD, "dashboard.html")
OUT_PNG = os.path.join(BUILD, "dashboard.png")


def load():
    if not os.path.exists(STATE):
        print("مفيش نتيجة فحص: شغّل gate.py أو app.py check الأول")
        sys.exit(2)
    return json.load(open(STATE, encoding="utf-8"))


def build_html(st):
    pages = st.get("pages", {})
    fails = st.get("fails", [])
    ok = sum(1 for r in pages.values() if r.get("status") == "pass")
    bad = sum(1 for r in pages.values() if r.get("status") == "fail")
    by_page = {}
    for f in fails:
        by_page.setdefault(f["page"], []).append(f)
    rows = []
    for page in sorted(by_page, key=lambda p: (-len(by_page[p]), p)):
        url = next((r.get("url", "") for k, r in pages.items() if k == page), "")
        reasons = []
        for f in by_page[page]:
            r = REASON.get(f["item"], f["item"])
            if r not in reasons:
                reasons.append(r)
        items = " — ".join(reasons)
        detail = ""
        rows.append(
            '<tr><td class="p"><a href="%s">%s</a></td><td class="i">%s</td><td class="m">%s</td></tr>'
            % (html.escape(url), html.escape(page), html.escape(items),
               "نعم" if any(f["item"] == "R20-خلط أرقام" for f in by_page[page]) else "—"))
    groups = {"store": [0, 0, 0], "blog": [0, 0, 0], "en": [0, 0, 0]}
    for k, r in pages.items():
        t = r.get("type") or ("blog" if k.startswith("articles/") else ("en" if k.startswith("en/") else "store"))
        if t not in groups:
            t = "store"
        groups[t][0] += 1
        if r.get("status") == "pass":
            groups[t][1] += 1
        else:
            groups[t][2] += 1
    gnames = {"store": "المتجر", "blog": "المدونة", "en": "النسخة الإنجليزية"}
    grow = "".join(
        '<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>'
        % (gnames[k], ar_digits(v[0]), ar_digits(v[1]), ar_digits(v[2]))
        for k, v in groups.items() if v[0])
    icount, ipages = {}, {}
    for f in fails:
        icount[f["item"]] = icount.get(f["item"], 0) + 1
        ipages.setdefault(f["item"], set()).add(f["page"])
    order = [k for k, _ in DEFS if k in icount] + sorted(k for k in icount if k not in DEFMAP)
    defs = "".join(
        '<tr><td class="r">%s</td><td class="d">%s</td><td class="m">%s</td><td class="m">%s</td></tr>'
        % (html.escape(k), html.escape(DEFMAP.get(k, "—")), ar_digits(icount[k]),
           ar_digits(len(ipages[k]))) for k in order)
    defs_table = ("" if not fails else
                  '<h2>البنود وتعريفها وأرقامها</h2><table class="defs"><thead><tr><th>البند</th>'
                  '<th>التعريف المعتمد (سطر واحد)</th><th>مخالفات</th><th>صفحات</th></tr></thead>'
                  '<tbody>%s</tbody></table>' % defs)
    verdict = "كل الصفحات سليمة" if not fails else "%s صفحة فيها فشل" % ar_digits(len(by_page))
    cls = "ok" if not fails else "bad"
    body = ("" if fails else
            '<div class="clear">مفيش أي فشل. البوابة عدّت كل البنود على كل الصفحات المفحوصة.</div>')
    more = ""
    if len(rows) > 40:
        more = '<div class="more">و%d صفحة كمان في النسخة التفصيلية (dashboard.html).</div>' % (len(rows) - 40)
        rows = rows[:40]
    table = ("" if not fails else
             '<table><thead><tr><th>الصفحة</th><th>السبب</th><th>خلط أرقام</th></tr></thead><tbody>%s</tbody></table>%s'
             % ("".join(rows), more))
    return """<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<title>لوحة حالة النشر</title><style>
body{margin:0;background:#fff;color:#111;font-family:system-ui,-apple-system,"Segoe UI",Tahoma,sans-serif}
.wrap{max-width:1180px;margin:0 auto;padding:28px 32px;box-sizing:border-box}
h1{font-size:26px;margin:0 0 6px;overflow-wrap:anywhere}
.date{color:#555;font-size:15px;margin-bottom:20px}
.nums{display:flex;gap:14px;margin-bottom:22px}
.n{border:1px solid #ddd;border-radius:10px;padding:12px 18px 14px;min-width:132px}
.n b{display:block;font-size:26px;line-height:1.2}
.n span{color:#555;font-size:14px;display:block;line-height:1.6}
.ok b{color:#146c2e}.bad b{color:#a11212}
.v{font-size:18px;font-weight:700;margin:0 0 18px}
.v.ok{color:#146c2e}.v.bad{color:#a11212}
table{width:100%%;border-collapse:collapse;font-size:14px;table-layout:fixed}
th,td{border-bottom:1px solid #e6e6e6;padding:8px 10px;text-align:right;vertical-align:top}
th{background:#f6f6f6;font-size:13px;color:#333}
td.p{font-family:ui-monospace,monospace;direction:ltr;text-align:left;overflow-wrap:anywhere;font-size:12.5px}
td.i{color:#a11212}
td.d{color:#333}td.m{white-space:nowrap;text-align:center}
.more{color:#555;font-size:14px;margin-top:10px}
.clear{border:1px solid #146c2e;border-radius:10px;padding:14px 16px;font-size:16px;color:#146c2e}
a{color:#111}
h2{font-size:19px;margin:26px 0 10px}
table.defs td.r{font-weight:700;font-size:13px}
table.defs td.d{color:#333;font-size:13.5px;line-height:1.5}
table.defs td.m{text-align:center;white-space:nowrap}
</style></head><body><div class="wrap">
<h1>لوحة حالة النشر — arabiccontracts.com</h1>
<div class="date">آخر فحص: %s</div>
<div class="nums">
<div class="n"><b>%s</b><span>صفحة مفحوصة</span></div>
<div class="n ok"><b>%s</b><span>سليمة</span></div>
<div class="n bad"><b>%s</b><span>فاشلة</span></div>
</div>
<div class="v %s">%s</div>
%s
<table style="margin-bottom:22px"><thead><tr><th>الموقع</th><th>إجمالي</th><th>ناجح</th><th>فاشل</th></tr></thead><tbody>%s</tbody></table>
%s
%s
<script>addEventListener('load',function(){document.title='H'+Math.ceil(document.documentElement.scrollHeight);});</script>
</div></body></html>""" % (html.escape(ar_date(st.get("ts", ""))), ar_digits(len(pages)), ar_digits(ok), ar_digits(bad), cls, verdict, defs_table, grow, body, table)


def shot(html_path, png_path, width=1280):
    """سكرين بعرض ١٢٨٠، وبعدين نقص على آخر سطر فيه محتوى."""
    tall = png_path.replace(".png", "_tall.png")
    subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", "--no-sandbox",
                    "--hide-scrollbars", "--force-device-scale-factor=1",
                    "--screenshot=" + tall, "--window-size=%d,%d" % (width, 9000),
                    "--virtual-time-budget=8000", "file://" + html_path],
                   capture_output=True, timeout=180)
    from PIL import Image
    im = Image.open(tall).convert("RGB")
    w, h = im.size
    px = im.load()
    last = 0
    for y in range(h - 1, 0, -8):
        row_has = False
        for x in range(0, w, 7):
            r, g, b = px[x, y]
            if (r, g, b) != (255, 255, 255):
                row_has = True
                break
        if row_has:
            last = y
            break
    out = im.crop((0, 0, w, min(h, last + 40)))
    out.save(png_path)
    os.remove(tall)
    return out.size[1]


def main():
    st = load()
    os.makedirs(BUILD, exist_ok=True)
    open(OUT_HTML, "w", encoding="utf-8").write(build_html(st))
    h = shot(OUT_HTML, OUT_PNG)
    print("اللوحة: %s" % OUT_HTML)
    print("الصورة: %s (1280x%d)" % (OUT_PNG, h))
    return 0


if __name__ == "__main__":
    sys.exit(main())
