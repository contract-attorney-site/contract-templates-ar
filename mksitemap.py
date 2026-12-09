# -*- coding: utf-8 -*-
"""يولّد sitemap-add.txt وخريطة الربط من الملفات الفعلية، ويتحقق أن الأعداد متطابقة."""
import os, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build

ROOT = os.path.dirname(os.path.abspath(__file__))
cl = sorted(glob.glob(os.path.join(ROOT, "clauses", "*.html")))
ex = sorted(glob.glob(os.path.join(ROOT, "explained", "*.html")))
pages = len(cl) + len(ex)

lines = ["# روابط الصفحات الجديدة لإضافتها إلى sitemap.xml",
         "# لم أعدّل أي ملف في المستودع؛ هذا ملف نصي للناشر فقط."]
lines.append("https://arabiccontracts.com/clauses/")
lines += ["https://arabiccontracts.com/clauses/" + os.path.basename(f) for f in cl if os.path.basename(f) != "index.html"]
lines.append("https://arabiccontracts.com/explained/")
lines += ["https://arabiccontracts.com/explained/" + os.path.basename(f) for f in ex if os.path.basename(f) != "index.html"]
urls = len(lines) - 2
open(os.path.join(ROOT, "sitemap-add.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")

rows = [(d["title"], "/clauses/%s.html" % d["slug"], None) for d in build.CLAUSES]
rows += [(d["title"], "/explained/%s.html" % d["slug"], [d["contract"].strip("/").replace(".html", "")]) for d in build.EXPLAINED]
out = ["## خريطة الربط — أي صفحة قائمة تربط إلى أي صفحة جديدة", "",
       "الجدول تعليمات للناشر: الصفحات الجديدة لا تُفهرس وهي معزولة، فيجب أن يدخل إليها لينك من صفحة قائمة ومفهرسة. كل اسم صفحة هنا موجود فعلًا ومتحقَّق منه على اللايف (٢٠٠).", "",
       "| الصفحة الجديدة | المسار | صفحات العقود التي تربط إليها |", "|---|---|---|"]
for t, p, tgt in rows:
    out.append("| %s | `%s` | %s |" % (t, p, "، ".join("`/%s.html`" % s for s in (tgt or [])) or "—"))
out += ["", "**مستبعد:** شروح `/broker.html` و`/remote-work-addendum.html` و`/affiliate.html` و`/app-terms.html` (صفحاتها ٤٠٤) و`/commission.html` (بلا حاوية عقد ولا ملف) — و`/nda.html` و`/rent.html` و`/partner.html` (صفحات توجيه) وقد حلّت محلها الشروح المبنية على العقود الكاملة.", ""]
s = open(os.path.join(ROOT, "publish.md"), encoding="utf-8").read()
i = s.find("## خريطة الربط")
s = (s[:i] if i > 0 else s.rstrip() + "\n\n") + "\n".join(out)
open(os.path.join(ROOT, "publish.md"), "w", encoding="utf-8").write(s)

print("صفحات=%d | روابط السايت ماب=%d | صفوف الخريطة=%d (صفحتا الفهرس مستثنيتان من الخريطة)" % (pages, urls, len(rows)))
assert pages == urls, "عدم تطابق السايت ماب: صفحات %d / روابط %d" % (pages, urls)
assert len(rows) == pages - 2, "عدم تطابق الخريطة: صفوف %d / صفحات %d" % (len(rows), pages)
