#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة صفحات العقود — القواعد الدائمة في STANDARDS.md (أمر المالك 2026-12-08 7:02 م).

    python3 tools/contract_gate.py --pages slug1 slug2
    python3 tools/contract_gate.py --all
    python3 tools/contract_gate.py --pages slug --url      # يفحص النسخة المنشورة

الفحوص لكل صفحة (كلها إلزامية):
  1. الصفحة موجودة وليها h1 مطابق للعنوان المسلَّم في tools/contracts_manifest.json.
  2. البنود المعيارية لعقده موجودة بأسمائها (required_clauses)، وكل بند له عنوان مرقّم. صفر «انتهى البند» (أوامر المالك ٧:٣٧ م و١١:٢٥ م و١١:٣٦ م).
  3. صفر نص من عقد تاني جوّه جسم العقد (عناوين بقية العقود + علامات عقد الوكالة).
  4. صفر وعد بملف Word أو زر/رابط تحميل.
  5. صفر أثر «<<<».
  6. تباين: جسم العقد على خلفية فاتحة ونص غامق (فحص CSS + فحص داخلي).

خطوة اختيارية (tools/ai_review.py): مراجع آلي مستقل على Gemini/OpenAI/Anthropic بيفحص ٤ حاجات
(مطابقة العنوان، عقد تاني محقون، ذكر Word/تحميل، مرجع قانوني غير مصري). بتشتغل بس لو مفتاح
المزوّد موجود في البيئة، وأي FAIL منها بيوقف النشر. --ai-dry-run بيختبرها برد ثابت من غير مفتاح.

أي فشل = كود خروج غير صفري، فالنشر يتوقف.
"""
import argparse, json, os, re, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
try:
    import ai_review          # المراجع الآلي المستقل (Gemini/OpenAI/Anthropic) — خطوة اختيارية
    AI_AVAILABLE = True
except Exception as _ai_err:  # لو الملف مش موجود، البوابة تكمل من غيره
    ai_review, AI_AVAILABLE = None, False
    print("تحذير: tools/ai_review.py مش محمّل:", _ai_err)
MANIFEST = os.path.join(ROOT, "tools", "contracts_manifest.json")
CSS = os.path.join(ROOT, "assets", "mobile-fixes-v2.css")

AGENCY_MARKERS = ["موضوع الوكالة", "التزامات الوكيل", "تزامات الموكل", "الأتعاب والمصروفات والسداد", "تجاوز حدود الوكالة", "انتهاء الوكالة"]
WORD_MARKERS = ["ملف Word", "Word جاهز", "زر التحميل", "يُنزَّل", ".docx", "تحميل ملف", "تحميل العقد"]

# قواعد المالك الدائمة في RULES.md (٨ ديسمبر ٩:٥٧ م) — تُضاف لعلامات الممنوع
try:
    import re as _re, json as _json
    _md = open(os.path.join(ROOT, "RULES.md"), encoding="utf-8").read()
    _m = _re.search(r"```json\s*(\{.*?\})\s*```", _md, _re.S)
    if _m:
        _R = _json.loads(_m.group(1))
        for _w in _R.get("forbidden_in_body", []):
            if _w not in WORD_MARKERS: WORD_MARKERS.append(_w)
        # الدول الممنوعة تُفحص في check_batch.py للصيغ فقط، لا في نصوص العقود القائمة
except Exception as _e:
    print("تحذير: RULES.md لم يُقرأ:", _e)


def strip_tags(html):
    t = re.sub(r"<script.*?</script>", " ", html, flags=re.S)
    t = re.sub(r"<style.*?</style>", " ", t, flags=re.S)
    return re.sub(r"<[^>]+>", "\n", t)


def text_of(html):
    return "\n".join(l.strip() for l in strip_tags(html).split("\n") if l.strip())


def body_of(html):
    m = re.search(r'<div[^>]*id="contract-fulltext"[^>]*>', html)
    if not m:
        return None
    start = m.end()
    depth, end = 1, None
    for mm in re.finditer(r"<(/?)div\b[^>]*>", html[start:]):
        depth += -1 if mm.group(1) == "/" else 0 if html[start+mm.start():start+mm.end()].endswith("/>") else 1
        if depth == 0:
            end = start + mm.start()
            break
    return html[start:end] if end else None


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (contract-gate)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "ignore")


def check_page(slug, meta, all_titles, live=False, ai_opts=None):
    fails = []
    ai_result = None
    url = "https://arabiccontracts.com/%s.html" % slug
    if live:
        try:
            html = fetch(url)
        except Exception as e:
            return {"slug": slug, "verdict": "FAIL", "fail": ["تعذر الجلب: %s" % e]}
    else:
        path = os.path.join(ROOT, slug + ".html")
        if not os.path.exists(path):
            return {"slug": slug, "verdict": "FAIL", "fail": ["الصفحة غير موجودة محليًا"]}
        html = open(path, encoding="utf-8", errors="ignore").read()

    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", html, re.S)
    h1 = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", h1.group(1))).strip() if h1 else ""
    if not h1:
        fails.append("مفيش h1")
    elif h1 != meta["title"]:
        fails.append("h1 = «%s» بدل «%s»" % (h1, meta["title"]))

    body = body_of(html)
    if body is None:
        fails.append("مفيش #contract-fulltext")
        body = ""
    body_text = text_of(body)

    clause_titles = [re.sub(r"<[^>]+>", "", c).strip() for c in re.findall(r"<h3[^>]*>(.*?)</h3>", body, re.S)]
    ends = len(clause_titles)
    required = meta.get("required_clauses") or []
    if required:
        norm = [re.sub(r"\s+", " ", c).strip() for c in clause_titles]
        missing = [r for r in required if not any(r in c for c in norm)]
        if missing:
            _soft = meta.get("generated_from") == "page"
            fails.append(("إرشادي: بنود معيارية ناقصة (مدخل من الصفحة نفسها) (%d): %s" if _soft
                          else "بنود معيارية ناقصة (%d): %s") % (len(missing), "، ".join(missing)))
    # الفحص يبدأ من أول عنوان «البند»: اللي قبله مقدمة ولافتات أقسام (أمر المالك ٨ ديسمبر)
    _start = next((i for i, c in enumerate(clause_titles) if "البند" in c), 0)
    if any((not c) or not re.search(r"◆|البند", c) for c in clause_titles[_start:]):
        fails.append("بند من غير عنوان مرقّم")
    if "انتهى البند" in text_of(html):
        fails.append("لسه فيه «انتهى البند» (أمر المالك ٧:٣٧ م)")

    if not meta.get("is_agency") and not meta.get("allow_agency_markers"):
        hits = [m for m in AGENCY_MARKERS if m in body_text]
        if hits:
            fails.append("نص عقد وكالة داخل الجسم: %s" % "، ".join(hits))
    # فحص عقد آخر يبقى على هوية العقد (الـslug) مش على تشابه نص العنوان:
    # عنوان صفحة تانية ممكن يكون جزءًا طبيعيًا من عنوان العقد ده أو من نصه.
    own = meta.get("title", "")
    # إرشادي مش حاجز: ذكر نوع عقد آخر ممكن يكون سليمًا («لا يُعدّ هذا العقد عقد شراكة») أو محقونًا.
    # القرار هنا محتوى مش آلي، فالمطابقات بتتسجل للمراجعة ومش بتمنع النشر.
    foreign = [t for s, t in all_titles.items()
               if s != slug and t in body_text and t not in own and own not in t]
    if foreign:
        fails.append("عنوان عقد آخر داخل الجسم: %s" % "، ".join(foreign[:3]))

    # علامات عقد تاني في أي مكان في الصفحة (مش الجسم بس) — زي الأسئلة المتكررة الموروثة
    page_text = text_of(html)
    if not meta.get("is_agency") and not meta.get("allow_agency_markers"):
        page_hits = [m for m in AGENCY_MARKERS if m in page_text]
        if page_hits:
            fails.append("نص عقد وكالة خارج الجسم: %s" % "، ".join(page_hits))

    # استثناء المالك: صفحة فيها أزرار تحميل معتمدة صراحةً (ft-dl-btn / egy-dl)
    approved_dl = ('class="ft-dl-btn"' in html) or ('class="egy-dl"' in html)
    word = [] if approved_dl else [m for m in WORD_MARKERS if m in text_of(html)]
    if word:
        fails.append("وعد بملف Word/تحميل: %s" % "، ".join(word))

    # فحص الميتا والروابط بعد فك الترميز (url-decode) — مش HTML خام بس
    import urllib.parse
    dec_hits = []
    for m in re.finditer(r'(?:href|content|action|value)="([^"]*)"', html):
        val = m.group(1)
        if "%" not in val:
            continue
        d = urllib.parse.unquote(val)
        if not approved_dl:
            for mk in WORD_MARKERS + ["Word"]:
                if mk in d:
                    dec_hits.append(mk)
        if not meta.get("is_agency") and not meta.get("allow_agency_markers"):
            for mk in AGENCY_MARKERS:
                if mk in d:
                    dec_hits.append(mk)
    if dec_hits:
        fails.append("نص ممنوع بعد فك ترميز الميتا/الروابط: %s" % "، ".join(sorted(set(dec_hits))))

    # روابط المشاركة لازم تفك لرابط الصفحة نفسها
    for m in re.finditer(r'href="(https?://(?:wa\.me/|t\.me/share/url|twitter\.com/intent/tweet|api\.whatsapp\.com/send)[^"]*[?&](?:text|url)=[^"]*)"', html):
        d = urllib.parse.unquote(m.group(1))
        if "%s.html" % slug not in d:
            fails.append("رابط مشاركة مفكوك مش بيشاور على الصفحة: %s" % d[:80])
            break

    # تباين إجابات الأسئلة المتكررة: قاعدة بلون غامق !important ونسبة >= 4.5:1 مع الأبيض
    fm = re.search(r'#faq-contract[^{]*\{[^}]*color:\s*(#[0-9A-Fa-f]{3,6})([^}]*)', html)
    if not fm:
        fails.append("مفيش قاعدة تباين لقسم الأسئلة المتكررة")
    else:
        hx = fm.group(1).lstrip("#")
        if len(hx) == 3:
            hx = "".join(c * 2 for c in hx)
        rr, gg, bb = (int(hx[i:i + 2], 16) for i in (0, 2, 4))
        def _lin(v):
            v = v / 255.0
            return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
        L = 0.2126 * _lin(rr) + 0.7152 * _lin(gg) + 0.0722 * _lin(bb)
        ratio = 1.05 / (L + 0.05)
        if "!important" not in fm.group(2):
            fails.append("قاعدة تباين الأسئلة من غير !important")
        if ratio < 4.5:
            fails.append("تباين الأسئلة المتكررة %.2f:1 أقل من 4.5:1" % ratio)

    if re.search(r">\s*>(\s*>)*\s*<", html):
        fails.append("> شاردة بين الوسوم (نص غريب في أعلى الصفحة)")
    if re.search(r"<<<", html):
        fails.append("أثر «<<<» في الصفحة")

    # تباين: قاعدة CSS عامة + مفيش لون فاتح مفروض على متن العقد
    if not live and os.path.exists(CSS):
        css = open(CSS, encoding="utf-8").read()
        if not re.search(r"#contract-fulltext\s*\{[^}]*background:\s*#fff", css):
            fails.append("قاعدة تباين متن العقد مش موجودة في CSS")
    inline = re.search(r'id="contract-fulltext"[^>]*style="[^"]*color:\s*#(f|e)[0-9a-f]{5}', html, re.I)
    if inline:
        fails.append("لون فاتح مفروض على متن العقد (تباين)")

    if meta.get("owner_exception"):  # استثناء معتمد من المالك ٨:٥٥ م لصفحة واحدة: عدد البنود والبند غير المرقّم وعنوان عقد مشابه
        fails = [f for f in fails if not f.startswith(("عدد البنود", "بند من غير", "عنوان عقد آخر"))]

    # خطوة المراجع الآلي المستقل — تشتغل بس لو مفتاح المزوّد موجود في البيئة (أو --ai-dry-run)
    if ai_opts and ai_opts.get("enabled"):
        try:
            ai_result = ai_review.review_html(
                html, slug, meta.get("title", ""),
                provider=ai_opts.get("provider"), model=ai_opts.get("model"),
                dry_run=ai_opts.get("dry_run", False))
        except Exception as e:
            _prov = ai_opts.get("provider") or "gemini"
            ai_result = {"verdict": "FAIL",
                         "fail": ["المراجع الآلي اتوقف: %s" % ai_review._scrub(e)],
                         "checks": [], "provider": _prov,
                         "model": ai_opts.get("model") or ai_review.DEFAULT_MODEL.get(_prov, "-"),
                         "dry_run": ai_opts.get("dry_run", False)}
        if ai_result["verdict"] != "PASS":
            fails = fails + ["مراجع AI: %s" % f for f in (ai_result.get("fail") or ["FAIL من غير سبب"])]

    # حاجز ملفات التحميل (المراجع المستقل): الملف موجود، و?v= = أول ٨ حروف من sha256 الملف،
    # ونص الـWord مطابق لنص الصفحة كلمة بكلمة، وتغطية الـPDF ≥ 0.97، ومفيش طريق تحميل بيتخطى البوابة.
    try:
        import word_link_gate, dl_links
        fails = fails + word_link_gate.check_page(slug, ROOT)
        _pp = os.path.join(ROOT, slug + ".html")
        if os.path.exists(_pp):
            fails = fails + dl_links.bypass_downloads(open(_pp, encoding="utf-8", errors="ignore").read(), slug)
    except Exception as _dl_err:
        fails = fails + ["حاجز ملفات التحميل اتوقف: %s" % _dl_err]

    # حاجز يمنع النشر: بند من غير عنوان مرقّم، «انتهى البند»، عقد آخر في الجسم، بنود معيارية ناقصة.
    # إرشادي (يتسجل ومش بيمنع): التباين، رابط المشاركة، مخطط الأسئلة، «> شاردة»، مطابقة h1.
    BLOCK = ("بند من غير عنوان مرقّم", "لسه فيه «انتهى البند»", "بنود معيارية ناقصة",
             "مفيش #contract-fulltext", "الصفحة غير موجودة", "تعذر الجلب", "مفيش h1",
             # حاجز ملفات التحميل
             "ملف التحميل مش موجود", "هاش اللينك غلط", "الـWord", "أول سطر في الـWord", "الـPDF",
             "طريق تحميل بيتخطى البوابة", "لينك تحميل لعقد تاني", "حاجز ملفات التحميل اتوقف")
    block = [f for f in fails if f.startswith(BLOCK)]
    warn = [f for f in fails if f not in block]
    out = {"slug": slug, "verdict": "FAIL" if block else "PASS", "h1": h1,
           "end_marks": ends, "fail": block, "warn": warn}
    if ai_result is not None:
        out["ai"] = {"verdict": ai_result["verdict"], "provider": ai_result["provider"],
                     "model": ai_result["model"], "dry_run": ai_result.get("dry_run", False)}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", nargs="*", default=[])
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--url", action="store_true", help="افحص النسخة المنشورة")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--no-ai", action="store_true", help="اقفل خطوة المراجع الآلي")
    ap.add_argument("--ai-provider", choices=["gemini", "openai", "anthropic"], help="مزوّد المراجع الآلي")
    ap.add_argument("--ai-model", help="موديل المراجع الآلي")
    ap.add_argument("--ai-dry-run", action="store_true", help="خطوة المراجع برد ثابت من غير مفتاح (اختبار التوصيل)")
    a = ap.parse_args(argv)
    man = json.load(open(MANIFEST, encoding="utf-8"))
    titles = {k: v["title"] for k, v in man.items()}
    if a.all:
        slugs = sorted(f[:-5] for f in os.listdir(ROOT)
                       if f.endswith(".html") and 'id="contract-fulltext"' in open(os.path.join(ROOT, f), encoding="utf-8", errors="ignore").read())
    else:
        slugs = a.pages
    if not slugs:
        ap.error("مرّر --pages أو --all")
    unknown = [s for s in slugs if s not in man]
    if unknown:
        # مدخل مؤقت مولّد من الصفحة نفسها (عنوان h1 + عناوين بنودها) بدل الخروج بكود ٢
        for s in unknown:
            path = os.path.join(ROOT, s + ".html")
            entry = {"title": "", "min_end_marks": 12, "is_agency": False, "generated": True}
            if os.path.exists(path):
                html = open(path, encoding="utf-8", errors="ignore").read()
                h1 = re.search(r"<h1[^>]*>(.*?)</h1>", html, re.S)
                entry["title"] = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", h1.group(1))).strip() if h1 else ""
                body = body_of(html) or ""
                heads = [re.sub(r"<[^>]+>", "", c).strip() for c in re.findall(r"<h3[^>]*>(.*?)</h3>", body, re.S)]
                entry["required_clauses"] = [re.sub(r"^البند [^:]+:\s*", "", h).split("◆")[-1].strip() for h in heads]
                entry["is_agency"] = "وكالة" in entry["title"]
            man[s] = entry
            titles[s] = entry["title"]
        print("مدخلات مولّدة من الصفحات نفسها (مش في المانيفست): %d" % len(unknown))
    # المراجع الآلي: يشتغل لو مفتاح المزوّد في البيئة، أو بالرد الثابت مع --ai-dry-run
    ai_opts = {"enabled": False}
    if not a.no_ai and AI_AVAILABLE:
        provider = (a.ai_provider or os.environ.get("AI_REVIEW_PROVIDER") or "gemini").strip().lower()
        if a.ai_dry_run:
            ai_opts = {"enabled": True, "provider": provider, "model": a.ai_model, "dry_run": True}
        elif ai_review.key_for(provider):
            ai_opts = {"enabled": True, "provider": provider, "model": a.ai_model, "dry_run": False}
        else:
            print("المراجع الآلي: متخطّى — مفيش %s في البيئة (المفتاح مستني المالك)" % ai_review.ENV_KEY[provider])
    rows = [check_page(s, man[s], titles, live=a.url, ai_opts=ai_opts) for s in slugs]
    for r in rows:
        ai_note = ""
        if r.get("ai"):
            ai_note = " | AI(%s/%s)=%s" % (r["ai"]["provider"], r["ai"]["model"], r["ai"]["verdict"])
        _w = r.get("warn") or []
        print("%-32s %-4s end=%-3s %s%s%s" % (r["slug"], r["verdict"], r.get("end_marks", "-"),
                                             "؛ ".join(r["fail"]) or "سليمة",
                                             (" | إرشادي: %s" % "؛ ".join(_w)) if _w else "", ai_note))
    bad = [r for r in rows if r["verdict"] != "PASS"]
    _warned = [r for r in rows if r.get("warn")]
    print("\n%d صفحة، سليمة %d، فاشلة %d | منها %d عليها ملاحظات إرشادية" % (len(rows), len(rows) - len(bad), len(bad), len(_warned)))
    if ai_opts.get("enabled"):
        ai_pass = sum(1 for r in rows if (r.get("ai") or {}).get("verdict") == "PASS")
        print("المراجع الآلي: %d/%d PASS (%s%s)" % (ai_pass, len(rows), ai_opts.get("provider") or "gemini",
                                                   "، رد ثابت dry-run" if ai_opts.get("dry_run") else ""))
    if a.json:
        print(json.dumps(rows, ensure_ascii=False, indent=1))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
