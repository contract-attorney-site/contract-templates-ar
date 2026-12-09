# -*- coding: utf-8 -*-
"""فحص بوابي للصفحات: بنية، موضع، أرقام هواتف ظاهرة، روابط داخلية، ألفاظ ممنوعة."""
import os, re, sys, glob
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.abspath(__file__))
PAGES = sorted(glob.glob(os.path.join(ROOT, "clauses", "*.html")) + glob.glob(os.path.join(ROOT, "explained", "*.html")))
SITE_PAGES = {
    "/index.html", "/catalog.html", "/all-templates.html", "/which-contract.html",
    "/hr-forms.html", "/egyptian-legal-forms.html", "/confidentiality-acknowledgment.html",
    "/social-media-management.html", "/legal-fees-contract.html", "/commercial-lease.html",
    "/for-sale.html", "/property-management-contract.html", "/construction-supervision-contract.html",
    "/residential-lease.html", "/engineering-consultancy-contract.html",
    "/goods-supply.html", "/it-services.html", "/franchise-agreement.html", "/individual-employment-contract.html",
    "/commercial-agency-agreement.html", "/distribution-agreement.html", "/contracting-contract.html",
    "/asset-sale-agreement.html", "/partnership-contract.html",
}
SITE_DIRS = ("/privacy/", "/cookies/", "/disclaimer/", "/terms/", "/refund/", "/contact/", "/about/", "/articles/", "/favorites/")
FORBIDDEN_TEXT = ["ذكاء اصطناعي", "الذكاء الاصطناعي", "AI", "ريال", "زكاة", "العنوان الوطني", "السعودية", "مصر"]


class P(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack = []
        self.order = []
        self.links = []
        self.text = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("main", "footer", "header"):
            self.order.append((tag, self.getpos()[0]))
        if tag not in ("br", "img", "link", "meta", "input", "hr", "source", "path", "svg", "use"):
            self.stack.append(tag)
        if tag == "a" and a.get("href"):
            self.links.append(a["href"])
        if tag in ("script", "style"):
            self.skip += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self.skip:
            self.skip -= 1
        if self.stack and self.stack[-1] == tag:
            self.stack.pop()
        elif tag in self.stack:
            while self.stack and self.stack.pop() != tag:
                pass

    def handle_data(self, d):
        if not self.skip:
            self.text.append(d)


def check(path):
    s = open(path, encoding="utf-8").read()
    p = P()
    p.feed(s)
    errs, warns = [], []
    rel = os.path.relpath(path, ROOT)
    # 1) البنية والموضع
    tags = [t for t, _ in p.order]
    if tags.count("main") != 1:
        errs.append("عدد <main> = %d" % tags.count("main"))
    if tags.count("footer") != 1:
        errs.append("عدد <footer> = %d" % tags.count("footer"))
    if "main" in tags and "footer" in tags and tags.index("main") > tags.index("footer"):
        errs.append("<main> بعد <footer> — الموضع مقلوب")
    if s.rstrip().endswith("</html>") is False:
        errs.append("الصفحة لا تنتهي بـ </html>")
    if p.stack:
        errs.append("وسوم غير مغلقة: %s" % ",".join(p.stack[-6:]))
    # 2) رقم هاتف ظاهر كنص
    txt = "".join(p.text)
    for m in re.finditer(r"(?:\+?\d[\d\s\-]{8,}\d)", txt):
        errs.append("رقم ظاهر في النص: %s" % m.group(0)[:20])
    if "wa.me" not in s:
        warns.append("لا يوجد رابط واتساب (أيقونة)")
    # 3) الروابط الداخلية
    for h in set(p.links):
        if h.startswith("#") or h.startswith("http") or h.startswith("mailto") or h.startswith("tel"):
            continue
        if h.startswith("/"):
            if h in SITE_PAGES or h.rstrip("/") in ("/clauses", "/explained"):
                continue
            if any(h.startswith(d) for d in SITE_DIRS):
                continue
            local = os.path.join(ROOT, h.lstrip("/"))
            if h.endswith("/"):
                local = os.path.join(local, "index.html")
            if not os.path.exists(local):
                errs.append("رابط داخلي بلا ملف: %s" % h)
        else:
            local = os.path.join(os.path.dirname(path), h)
            if not os.path.exists(local):
                errs.append("رابط نسبي بلا ملف: %s" % h)
    # 4) ألفاظ ممنوعة في المتن (خارج صناديق الأساس القانوني)
    body_no_law = re.sub(r'<div class="cl-law">.*?</div>\s*(?=<div|<h2|</article)', "", s, flags=re.S)
    for w in ("ذكاء اصطناعي", "الذكاء الاصطناعي", "ريال", "زكاة", "العنوان الوطني"):
        if w in re.sub(r"<[^>]+>", " ", body_no_law):
            errs.append("لفظ ممنوع في المتن: %s" % w)
    # 5) العنوان والوصف
    if "<title>" not in s or len(re.search(r"<title>(.*?)</title>", s, re.S).group(1)) < 12:
        errs.append("عنوان ناقص")
    if 'name="description"' not in s:
        warns.append("لا يوجد وصف meta")
    return rel, errs, warns


def main():
    total_err = 0
    for f in PAGES:
        rel, errs, warns = check(f)
        status = "OK" if not errs else "FAIL"
        print("%-46s %s %s" % (rel, status, ("| " + " ; ".join(errs)) if errs else ""))
        for w in warns:
            print("    تنبيه: " + w)
        total_err += len(errs)
    import clausecheck
    total_err += clausecheck.main()
    print("\nصفحات: %d | أخطاء: %d" % (len(PAGES), total_err))
    return 1 if total_err else 0


def sitemap_check():
    """السايت ماب لازم يغطي كل ملف صفحة على الديسك — أي فرق خطأ لا تحذير."""
    import glob
    sm = set()
    for line in open("sitemap-add.txt", encoding="utf-8"):
        line = line.strip()
        if line.startswith("https") and not line.rstrip("/").endswith(("/clauses", "/explained")):
            sm.add(line.rstrip("/").split("/")[-1])
    pages = [p for p in glob.glob("clauses/*.html") + glob.glob("explained/*.html")
             if not p.endswith("index.html")]
    missing = [p for p in pages if p.split("/")[-1] not in sm]
    extra = [u for u in sm if not any(p.endswith(u) for p in pages)]
    print("فحص السايت ماب: صفحات %d | روابط %d | ناقص %d | زائد %d" % (len(pages), len(sm), len(missing), len(extra)))
    for m in missing[:20]:
        print("   خطأ: صفحة بلا صف في السايت ماب:", m)
    for e in extra[:20]:
        print("   خطأ: رابط في السايت ماب بلا ملف:", e)
    return len(missing) + len(extra)


if __name__ == "__main__":
    _rc = main()
    _rc += sitemap_check()
    sys.exit(_rc)
