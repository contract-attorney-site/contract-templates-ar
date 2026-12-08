#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""الناشر الوحيد المسموح لصفحات العقود — STANDARDS.md القاعدة ١.

    python3 tools/publish_contract.py --slug fixed-term-employment \
        --body /downloads/fixed-term-employment.body-XXXX.html \
        --title "عقد عمل محدد المدة" --category "عمل وموارد بشرية"

بياخد صفحة الهيكل (agency-contract.html) للهيدر والفوتر والميتا، بيستبدل جسم
`#contract-fulltext` بالكامل بجسم الملف المسلَّم، وبيتحقق إن الاستبدال نجح فعلًا:

  • الجسم القديم اختفى (علامات عقد الوكالة مش موجودة جوّه الجسم).
  • بصمة من الجسم الجديد (أول عنوان h2 + أول ٤٠ حرف من النص) موجودة جوّه الجسم.
  • البوابة الآلية (tools/contract_gate.py) طلعت PASS على الملف الناتج.

أي فشل = استثناء + حذف الملف الناتج، فمفيش صفحة نصف صحيحة توصل للدفع.
"""
import argparse, json, os, re, subprocess, sys, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHELL = os.path.join(ROOT, "agency-contract.html")
MANIFEST = os.path.join(ROOT, "tools", "contracts_manifest.json")
AGENCY_MARKERS = ["موضوع الوكالة", "التزامات الوكيل", "تزامات الموكل", "الأتعاب والمصروفات والسداد", "تجاوز حدود الوكالة", "انتهاء الوكالة"]


def body_bounds(html):
    m = re.search(r'<div[^>]*id="contract-fulltext"[^>]*>', html)
    if not m:
        raise RuntimeError("مفيش #contract-fulltext في صفحة الهيكل — الاستبدال مستحيل")
    start, depth = m.end(), 1
    for mm in re.finditer(r"<(/?)div\b[^>]*>", html[start:]):
        depth += -1 if mm.group(1) == "/" else 0 if html[start+mm.start():start+mm.end()].endswith("/>") else 1
        if depth == 0:
            return start, start + mm.start()
    raise RuntimeError("مش لاقي إغلاق #contract-fulltext")


def text_of(html):
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", html, flags=re.S)
    return "\n".join(l.strip() for l in re.sub(r"<[^>]+>", "\n", t).split("\n") if l.strip())


def fingerprint(body):
    h2 = re.search(r"<h2[^>]*>(.*?)</h2>", body, re.S)
    head = re.sub(r"<[^>]+>", "", h2.group(1)).strip() if h2 else ""
    txt = re.sub(r"\s+", " ", text_of(body)).strip()[:40]
    return head, txt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--body", required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--category", default="عقود")
    ap.add_argument("--no-push", action="store_true", help="اكتب الملف بس من غير تشغيل البوابة")
    a = ap.parse_args()

    body = open(a.body, encoding="utf-8").read().strip()
    if not body:
        raise SystemExit("ملف الجسم فاضي")
    body = re.sub(r'<div class="art">\s*<p>\s*<strong>\s*انتهى البند\.?\s*</strong>\s*</p>\s*</div>', '', body)
    head, txt = fingerprint(body)
    if not head:
        raise SystemExit("جسم العقد مفيهوش أي h2 — مش عقد صالح")

    shell = open(SHELL, encoding="utf-8").read()
    start, end = body_bounds(shell)
    old = shell[start:end]
    if not old.strip():
        raise SystemExit("جسم الهيكل فاضي — راجع صفحة الهيكل")

    url = "https://arabiccontracts.com/%s.html" % a.slug
    desc = "%s — النص كامل على الصفحة، جاهز للنسخ والتعديل، وليس استشارة قانونية." % a.title
    s = shell[:start] + "\n" + body + "\n" + shell[end:]

    s = re.sub(r"<title>.*?</title>", "<title>%s | محامي عقود</title>" % a.title, s, flags=re.S)
    s = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % desc, s, count=1)
    s = re.sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="%s">' % a.title, s, count=1)
    s = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % desc, s, count=1)
    s = re.sub(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="%s">' % url, s, count=1)
    s = re.sub(r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="%s">' % url, s, count=1)
    s = re.sub(r"<h1[^>]*>.*?</h1>", "<h1>%s</h1>" % a.title, s, flags=re.S)
    s = re.sub(r'<p class="lede">.*?</p>', '<p class="lede">%s — النص كامل على هذه الصفحة للقراءة والاسترشاد، وليس استشارة قانونية.</p>' % a.title, s, flags=re.S)
    s = re.sub(r'<div class="intro">.*?</div>\s*(?=<!--|\n<div|<section)', "", s, flags=re.S, count=1)
    s = re.sub(r'<section class="faq">.*?</section>', "", s, flags=re.S)
    for h in ("إمتى تستخدمه", "أخطاء شائعة", "نماذج مرتبطة"):
        s = re.sub(r"<section[^>]*>(?:(?!</section>).)*?%s(?:(?!</section>).)*?</section>" % h, "", s, flags=re.S)
    # نصوص المشاركة والميتا: لا وعد Word ولا عنوان عقد آخر (القاعدة ٢)
    import urllib.parse as _up
    share_txt = "نموذج %s — النص كامل على الصفحة، جاهز للنسخ والتعديل %s" % (a.title, url)
    def _fix_share(m):
        base, q = m.group(1), m.group(2)
        parts = []
        for kv in q.split("&"):
            if kv.startswith("text="):
                kv = "text=" + _up.quote(share_txt)
            parts.append(kv)
        return base + "&".join(parts)
    s = re.sub(r'(https?://(?:wa\.me/|t\.me/share/url|twitter\.com/intent/tweet|api\.whatsapp\.com/send)\?)([^"\'<>]+)', _fix_share, s)
    s = re.sub(r'<meta\s+name="twitter:title"[^>]*>', '<meta name="twitter:title" content="%s">' % a.title, s)
    # إزالة أي وعد بملف Word أو تحميل (STANDARDS.md القاعدة ٢)
    s = re.sub(r'<section[^>]*>(?:(?!</section>).)*?(?:كيف تستلم النموذج|زر التحميل)(?:(?!</section>).)*?</section>', "", s, flags=re.S)
    s = re.sub(r'<p[^>]*class="[^"]*assure[^"]*"[^>]*>(?:(?!</p>).)*?(?:Word|تحميل)(?:(?!</p>).)*?</p>',
               '<p class="assure">النص كامل على الصفحة، جاهز للنسخ والتعديل.</p>', s, flags=re.S)
    s = re.sub(r'<p[^>]*>(?:(?!</p>).)*?(?:ملف Word|Word جاهز|زر التحميل|يُنزَّل)(?:(?!</p>).)*?</p>',
               '<p>النص كامل على الصفحة، جاهز للنسخ والتعديل.</p>', s, flags=re.S)
    s = s.replace("ملف Word جاهز للتعديل", "النص كامل على الصفحة، جاهز للنسخ والتعديل")
    s = s.replace("نموذج Word", "نموذج نصي كامل")
    # أمر المالك ٧:٣٧ م: شيل سطر «انتهى البند» من كل صفحة
    s = re.sub(r'<div class="art">\s*<p>\s*<strong>\s*انتهى البند\.?\s*</strong>\s*</p>\s*</div>', '', s)
    s = re.sub(r'<p>\s*<strong>\s*انتهى البند\.?\s*</strong>\s*</p>', '', s)
    s = s.replace("انتهى البند.", "").replace("انتهى البند", "")
    s = re.sub(r'>\s*(?:>\s*)+<', '><', s)  # > شاردة بين الوسوم
    # أقسام خارج متن العقد (فهرس البنود والأسئلة) جوّه الهيرو الكحلي: عناوينها تبقى فاتحة ومقروءة
    _sel = ".hero section:not(#contract-fulltext):not(#review-proof)"
    _css = ",".join(_sel + x for x in (" h2", " h3", " li", " li a", "> h2"))
    _style = '<style id="hero-section-contrast">' + _css + '{color:#F3E6C8!important}'
    _style += '#faq-contract,#faq-contract *{color:#12203A!important}</style>'
    s = s.replace("</head>", _style + "\n</head>", 1)

    s = s.replace('data-fav="agency-contract"', 'data-fav="%s"' % a.slug)
    s = s.replace("arabiccontracts.com/agency-contract.html", "arabiccontracts.com/%s.html" % a.slug)
    s = s.replace("arabiccontracts.com%2Fagency-contract.html", "arabiccontracts.com%%2F%s.html" % a.slug)
    s = s.replace(urllib.parse.quote("عقد وكالة خاصة"), urllib.parse.quote(a.title))
    s = re.sub(r'(<div class="crumbs">.*?</div>)',
               '<div class="crumbs"><a href="index.html" class="muted">المتجر</a> <span>/</span> %s</div>' % a.title, s, flags=re.S, count=1)
    # فهرس البنود من عناوين الجسم الجديد
    heads = [re.sub(r"<[^>]+>", "", h).strip() for h in re.findall(r"<h2[^>]*>(.*?)</h2>", body, re.S)]
    cnt = [0]
    def tag(m):
        cnt[0] += 1
        return '<h2 id="sec-%d">%s</h2>' % (cnt[0], m.group(1))
    i = s.find('id="contract-fulltext"')
    s = s[:i] + re.sub(r"<h2[^>]*>(.*?)</h2>", tag, s[i:], flags=re.S)
    lis = "".join("\n<li><a href=\"#sec-%d\">%s</a></li>" % (n + 1, h) for n, h in enumerate(heads))
    s = re.sub(r'<ul class="clauses">.*?</ul>', '<ul class="clauses">' + lis + "\n</ul>", s, flags=re.S, count=1)
    # الأسئلة المتكررة: أي سؤال فيه نص عقد تاني يتشال، وسؤال «ما الذي يغطيه النموذج؟» يتكتب من بنود العقد نفسه
    _agency = ["موضوع الوكالة", "التزامات الوكيل", "تزامات الموكل", "الأتعاب والمصروفات والسداد", "تجاوز حدود الوكالة", "انتهاء الوكالة"]
    pat = r'<details>(?:(?!</details>).)*?(?:%s)(?:(?!</details>).)*?</details>' % "|".join(re.escape(x) for x in _agency + ["ما الذي يغطيه النموذج"])
    s = re.sub(pat, "", s, flags=re.S)
    _ends = body.count("انتهى البند")
    _cl = [re.sub(r'<[^>]+>', '', x).strip() for x in re.findall(r'<h3[^>]*>(.*?)</h3>', body, re.S)]
    _cl = [re.sub(r'^البند\s+[^◆]+◆\s*', '', h).strip() for h in _cl if h.strip()]
    if _cl:
        cover = "يتضمن النموذج %d بندًا: %s." % (len(_cl), "، ".join(_cl))
    else:
        cover = "يتضمن النموذج %d بندًا في %d أقسام: %s." % (_ends, len(heads), "، ".join(heads))
    newd = '<details><summary>ما الذي يغطيه النموذج؟</summary><p>' + cover + '</p></details>'
    s = re.sub(r'<section>(\s*<h2[^>]*>أسئلة متكررة</h2>)', r'<section id="faq-contract">\1', s, count=1)
    s2 = re.sub(r'(<h2[^>]*>أسئلة متكررة</h2>)', lambda m: m.group(1) + newd, s, count=1)
    if s2 == s:
        raise SystemExit("مش لاقي قسم «أسئلة متكررة» في الهيكل — وقفت")
    s = s2
    # سكيما
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": a.title, "description": desc,
          "inLanguage": "ar", "mainEntityOfPage": {"@type": "WebPage", "@id": url}, "url": url,
          "publisher": {"@type": "Organization", "name": "محامي عقود", "url": "https://arabiccontracts.com/"}}
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "المتجر", "item": "https://arabiccontracts.com/"},
        {"@type": "ListItem", "position": 2, "name": "كل النماذج", "item": "https://arabiccontracts.com/catalog.html"},
        {"@type": "ListItem", "position": 3, "name": a.title, "item": url}]}
    s = re.sub(r'<script type="application/ld\+json">.*?</script>',
               '<script type="application/ld+json">%s</script><script type="application/ld+json">%s</script>'
               % (json.dumps(ld, ensure_ascii=False), json.dumps(bc, ensure_ascii=False)), s, flags=re.S)

    # ===== التحقق من نجاح الاستبدال (ممنوع الفشل الصامت) =====
    ns, ne = body_bounds(s)
    new_body = text_of(s[ns:ne])
    problems = []
    if head and head not in new_body:
        problems.append("عنوان البند الأول من المرفق مش موجود في الجسم الجديد")
    if txt and txt not in re.sub(r"\s+", " ", new_body):
        problems.append("بصمة نص المرفق مش موجودة في الجسم الجديد")
    _mp = os.path.join(ROOT, "tools", "contracts_manifest.json")
    _meta = {}
    if os.path.exists(_mp):
        _meta = json.load(open(_mp, encoding="utf-8")).get(a.slug, {})
    if a.slug != "distribution-agency" and not _meta.get("allow_agency_markers") and os.environ.get("EGY_FORM_EXCEPTION") != a.slug:
        left = [m for m in AGENCY_MARKERS if m in new_body]
        if left:
            problems.append("لسه فيه نص عقد الوكالة: %s" % "، ".join(left))
    if problems:
        raise SystemExit("فشل التحقق، مفيش نشر: " + " | ".join(problems))

    out = os.path.join(ROOT, a.slug + ".html")
    open(out, "w", encoding="utf-8").write(s)

    # المانيفست
    man = json.load(open(MANIFEST, encoding="utf-8")) if os.path.exists(MANIFEST) else {}
    _prev = man.get(a.slug, {})
    man[a.slug] = {"title": a.title, "min_end_marks": _prev.get("min_end_marks", 12),
                   "is_agency": a.slug == "distribution-agency"}
    for _k in ("allow_agency_word", "allow_agency_markers"):
        if _prev.get(_k):
            man[a.slug][_k] = True
    json.dump(man, open(MANIFEST, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    if not a.no_push:
        rc = subprocess.call([sys.executable, os.path.join(ROOT, "tools", "contract_gate.py"), "--pages", a.slug])
        if rc != 0:
            os.remove(out)
            raise SystemExit("البوابة رفضت الصفحة — اتحذفت ومفيش نشر")
    print("تم: %s (%d بايت)" % (out, len(s)))


if __name__ == "__main__":
    main()
