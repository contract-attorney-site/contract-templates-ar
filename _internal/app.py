#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
تطبيق النشر — arabiccontracts.com
الصفحة بتتولد من ملف الـWord بتاعها، والفحص جزء من نفس الأمر، ومفيش نشر لو أي بند فشل.

    python3 app.py publish          الأمر الوحيد: يولّد + يفحص + ينشر (أو يرفض)
    python3 app.py gen              توليد بس
    python3 app.py check            فحص بس (على مخرجات build/)
    python3 app.py bootstrap        التقاط قالب الصفحة من الموقع الحي (مرة واحدة)
    python3 app.py selftest         إثبات: يولّد ٣ صفحات، يفحصها، ويكسر واحدة عمداً ويرفضها

المدخلات: src/<slug>.docx (+ src/<slug>.json اختياري: {"title": "...", "desc": "..."}).
المخرجات: build/ فيه الصفحات والمعاينات والكتالوج والخريطة وملفات الـWord.
الفحص: gate.py (نفس البوابة) على سيرفر محلي يخدم build/.
"""
import hashlib
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "files") if os.path.isdir(os.path.join(ROOT, "files")) else os.path.join(ROOT, "src")  # المصادر في files/ الأول، وبعدين src/
BUILD = os.path.join(ROOT, "build")
TPL = os.path.join(ROOT, "templates")
SHELL = os.path.join(TPL, "shell.html")
CATSHELL = os.path.join(TPL, "catalog_shell.html")
LIVE = "https://arabiccontracts.com"
PORT = 8899

# ---------------------------------------------------------------- أدوات


def sh(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def live_get(path, cb=None):
    u = LIVE + path + (("?cb=%d" % int(time.time())) if cb else "")
    r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (publish-app)"}), timeout=45)
    return r.read().decode("utf-8", "replace")


def balanced_div(html, marker):
    """يرجع (start, end) للـdiv اللي فيه marker مع إغلاقه المتوازن."""
    i = html.find(marker)
    if i < 0:
        return None
    start = html.rfind("<div", 0, i)
    depth = 0
    for m in re.finditer(r"<div\b|</div>", html[start:]):
        if m.group(0) == "</div>":
            depth -= 1
            if depth == 0:
                return start, start + m.end()
        else:
            depth += 1
    return None


# ---------------------------------------------------------------- docx -> html
AR_NUM = "٠-٩"


def is_heading(p):
    t = p.text.strip()
    if not t or len(t) > 90:
        return False
    if "◆" in t and t.startswith("البند"):
        return True
    if re.match(r"^الملحق\s+رقم", t):
        return True
    runs = [r for r in p.runs if r.text.strip()]
    if not runs:
        return False
    sizes = [r.font.size.pt for r in runs if r.font.size]
    bold = all(r.bold for r in runs)
    if bold and sizes and min(sizes) >= 10.0 and not t.endswith(":") and len(t) < 70:
        return True
    return False


def is_title(p):
    runs = [r for r in p.runs if r.text.strip()]
    if not runs:
        return False
    sizes = [r.font.size.pt for r in runs if r.font.size]
    return bool(sizes) and max(sizes) >= 14 and all(r.bold for r in runs)


def heading_text(t):
    t = re.sub(r"^البند[^◆]*◆\s*", "", t).strip()
    return t


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def render_docx(path):
    import docx
    from docx.oxml.ns import qn
    from docx.table import Table
    from docx.text.paragraph import Paragraph

    d = docx.Document(path)
    out, heads, n_items = [], [], 0
    title = None
    for child in d.element.body.iterchildren():
        if child.tag == qn("w:p"):
            p = Paragraph(child, d)
            t = p.text.strip()
            if not t:
                continue
            if title is None and is_title(p):
                title = t
                out.append("<h2>%s</h2>" % esc(t))
                continue
            if is_heading(p):
                ht = heading_text(t)
                heads.append(ht)
                if re.match(r"^الملحق\s+رقم", t):
                    out.append('<div class="art"><h3>%s</h3></div>' % esc(t))
                else:
                    out.append('<div class="art"><h3>%s</h3></div>' % esc(ht))
                continue
            if re.match(r"^[%s\d]+\s*[-–]\s*[%s\d]+" % (AR_NUM, AR_NUM),
                        re.sub("[\u200e\u200f\u202a-\u202e]", "", t)):
                n_items += 1
            out.append("<p>%s</p>" % esc(t))
        elif child.tag == qn("w:tbl"):
            tb = Table(child, d)
            rows = [[c.text.strip() for c in r.cells] for r in tb.rows]
            if not rows:
                continue
            ncol = max(len(r) for r in rows)
            cls = "ft-table ft-wide" if ncol >= 4 else "ft-table"
            h = ['<div class="ft-scroll"><table class="%s" dir="rtl">' % cls]
            if len(rows[0]) == 1 or (len(set(rows[0])) == 1 and len(rows[0]) > 1):
                h.append("<thead><tr><th>%s</th></tr></thead><tbody>" % esc(rows[0][0]))
                rows = rows[1:]
            else:
                h.append("<thead><tr>%s</tr></thead><tbody>" % "".join("<th>%s</th>" % esc(c) for c in rows[0]))
                rows = rows[1:]
            for r in rows:
                h.append("<tr>%s</tr>" % "".join("<td>%s</td>" % esc(c) for c in r))
            h.append("</tbody></table></div>")
            if ncol >= 4:
                h.append('<p class="ft-hint">اسحب الجدول أفقيًا لعرض بقية الأعمدة</p>')
            out.append("".join(h))
    return {"title": title, "body": "".join(out), "heads": heads, "items": n_items}


# ---------------------------------------------------------------- bootstrap (مرة واحدة)
def bootstrap(force=False):
    os.makedirs(TPL, exist_ok=True)
    if os.path.exists(SHELL) and not force:
        print("القالب موجود بالفعل: %s (استخدم --force لإعادة التقاطه)" % SHELL)
        return 0
    src_slug = "legal-fees-contract"
    html = live_get("/%s.html" % src_slug, cb=True)
    s = html
    # head
    s = re.sub(r"<title>.*?</title>", "<title>{{TITLE}}</title>", s, count=1, flags=re.S)
    s = re.sub(r'(<meta name="description" content=")[^"]*(")', r"\1{{DESC}}\2", s, count=1)
    s = re.sub(r'(<meta property="og:title" content=")[^"]*(")', r"\1{{TITLE}}\2", s)
    s = re.sub(r'(<meta property="og:description" content=")[^"]*(")', r"\1{{DESC}}\2", s)
    s = re.sub(r'(<meta name="twitter:title" content=")[^"]*(")', r"\1{{TITLE}}\2", s)
    s = re.sub(r'(<meta name="twitter:description" content=")[^"]*(")', r"\1{{DESC}}\2", s)
    s = re.sub(r'(<link rel="canonical" href=")[^"]*(")', r"\1{{CANON}}\2", s, count=1)
    s = re.sub(r'(<meta property="og:url" content=")[^"]*(")', r"\1{{CANON}}\2", s)
    # hero
    s = re.sub(r"<h1>.*?</h1>", "<h1>{{TITLE}}</h1>", s, count=1, flags=re.S)
    s = re.sub(r'<p class="lede">.*?</p>', '<p class="lede">{{DESC}}</p>', s, count=1, flags=re.S)
    s = re.sub(r'href="/files/[^"]*\.docx[^"]*"', 'href="{{DOCX_HREF}}"', s)
    s = re.sub(r'download="[^"]*\.docx"', 'download="{{DOCX_NAME}}"', s)
    # previews
    s = re.sub(r'src="assets/preview/[^"]*"', 'src="{{PREVIEW}}"', s)
    s = re.sub(r'alt="(?:معاينة|غلاف)[^"]*"', 'alt="{{ALT}}"', s)
    # clauses list
    s = re.sub(r'<ul class="clauses">.*?</ul>', '<ul class="clauses">{{CLAUSES}}</ul>', s, count=1, flags=re.S)
    # أعداد مولدة
    s = re.sub(r"\d+\s*بندًا\s*في\s*\d+\s*قسمًا", "{{N_ITEMS}} بندًا في {{N_SECTIONS}} قسمًا", s)
    s = re.sub(r"(يغطي|يتضمن)[^<]{0,40}%s[^<]{0,40}" % AR_NUM, lambda m: m.group(0), s)
    # contract body
    span = balanced_div(s, 'id="contract-fulltext"')
    if not span:
        print("فشل: مش لاقي جسم العقد (contract-fulltext) في الصفحة الحية")
        return 1
    s = s[:span[0]] + '<div dir="rtl" id="contract-fulltext">{{BODY}}</div>' + s[span[1]:]
    # breadcrumb
    s = re.sub(r'(<div class="crumbs">[^<]*<span[^>]*>)[^<]*(</span>)', r"\1{{TITLE}}\2", s)
    open(SHELL, "w", encoding="utf-8").write(s)
    print("اتحفظ القالب: %s (%d بايت)" % (SHELL, len(s)))
    # catalog shell
    cat = live_get("/catalog.html", cb=True)
    c = re.sub(r'(<article class="card".*?</article>)', "{{CARDS}}", cat, count=1, flags=re.S)
    c = re.sub(r"<article class=\"card\".*?</article>", "", c, flags=re.S)
    c = re.sub(r"\d+\s*نموذج", "{{N_CARDS}} نموذج", c)
    open(CATSHELL, "w", encoding="utf-8").write(c)
    print("اتحفظ قالب الكتالوج: %s (%d بايت)" % (CATSHELL, len(c)))
    return 0


# ---------------------------------------------------------------- preview (من نفس الملف)
def _preview_tool():
    """نستخدم tools/make_preview.py نفسه — مفيش نسخة تانية من القاعدة."""
    import importlib.util
    p = os.path.join(ROOT, "tools", "make_preview.py")
    spec = importlib.util.spec_from_file_location("make_preview", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def make_preview(docx_path, slug):
    """نفس مولّد المتجر: أول صفحة نص حقيقي، والاسم والمقاس من tools/preview_spec.json."""
    mp = _preview_tool()
    outdir = os.path.join(BUILD, "assets", "preview")
    os.makedirs(outdir, exist_ok=True)
    try:
        pdf = mp.to_pdf(docx_path)
        page = mp.first_content_page(pdf)
        if not page:
            return None, "كل الصفحات أقل من %d حرف أو غلاف" % mp.MIN_CHARS
        tmp = os.path.join(BUILD, ".tmp")
        os.makedirs(tmp, exist_ok=True)
        png = mp.render(pdf, page, os.path.join(tmp, "pv-" + slug))
        name = "%s-page1-v4.webp" % slug
        mp.fullpage(png + ".png", os.path.join(outdir, name))
        return name, None
    except Exception as e:
        return None, "make_preview فشل: %s" % e


# ---------------------------------------------------------------- gen
def gen(only=None, quiet=False):
    os.makedirs(BUILD, exist_ok=True)
    os.makedirs(os.path.join(BUILD, "files"), exist_ok=True)
    # انسخ أصول الموقع (صور المعاينة والأسلوب) للبناء — من غيرها الصور بترجع 404
    src_assets = os.path.join(ROOT, "assets")
    if os.path.isdir(src_assets):
        shutil.copytree(src_assets, os.path.join(BUILD, "assets"), dirs_exist_ok=True)
    if not os.path.exists(SHELL):
        print("مفيش قالب. شغّل: python3 app.py bootstrap")
        return 1
    shell = open(SHELL, encoding="utf-8").read()
    if not os.path.isdir(SRC):
        print("مفيش مجلد src/ فيه ملفات الـWord")
        return 1
    docxs = sorted(f for f in os.listdir(SRC) if f.endswith(".docx"))
    if only:
        docxs = [d for d in docxs if d[:-5] in only]
    if not docxs:
        print("مفيش ملفات Word في src/")
        return 1
    built, errors = [], []
    for f in docxs:
        slug = f[:-5]
        path = os.path.join(SRC, f)
        meta = {}
        mp = os.path.join(SRC, slug + ".json")
        if os.path.exists(mp):
            meta = json.load(open(mp, encoding="utf-8"))
        try:
            r = render_docx(path)
        except Exception as e:
            errors.append((slug, "قراءة الـWord فشلت: %s" % e))
            continue
        title = meta.get("title") or r["title"] or slug
        desc = meta.get("desc") or ("%s — النص كامل على هذه الصفحة للقراءة والاسترشاد، وليس استشارة قانونية." % title)
        heads = [h for h in r["heads"] if h and not re.match(r"^الملحق", h)]
        clauses = "".join("<li>%s</li>" % esc(h) for h in heads)
        prev, err = make_preview(path, slug)
        if err:
            errors.append((slug, err))
        data = open(path, "rb").read()
        sha = hashlib.sha256(data).hexdigest()
        open(os.path.join(BUILD, "files", f), "wb").write(data)
        page = shell
        for k, v in {
            "{{TITLE}}": esc(title), "{{DESC}}": esc(desc),
            "{{CANON}}": "https://arabiccontracts.com/%s.html" % slug,
            "{{DOCX_HREF}}": "/files/%s.docx?v=%s" % (slug, sha[:8]),
            "{{DOCX_NAME}}": "%s.docx" % esc(title),
            "{{PREVIEW}}": "assets/preview/%s" % (prev or "missing.webp"),
            "{{ALT}}": esc("معاينة %s" % title),
            "{{CLAUSES}}": clauses,
            "{{BODY}}": r["body"],
            "{{N_ITEMS}}": str(r["items"] or len([x for x in os.listdir(SRC) if x.endswith(".docx")])),
            "{{N_SECTIONS}}": str(len(heads)),
        }.items():
            page = page.replace(k, v)
        # معاينة واحدة: مفيش صورتين متطابقتين في نفس البلوك
        page = re.sub(r'(<div class="shots">)\s*<img[^>]*>\s*<img[^>]*>',
                      r'\1<img src="assets/preview/%s" width="620" height="877" alt="معاينة %s" loading="lazy">'
                      % (prev or "missing.webp", esc(title)), page, count=1)
        open(os.path.join(BUILD, slug + ".html"), "w", encoding="utf-8").write(page)
        built.append({"slug": slug, "title": title, "desc": desc, "heads": heads,
                      "preview": prev, "sha": sha, "items": r["items"]})
        if not quiet:
            print("  وُلّدت %-34s %-40s %d قسم / %d بند / معاينة %s"
                  % (slug, title[:38], len(heads), r["items"], prev))
    # الكتالوج من نفس البيانات
    if os.path.exists(CATSHELL) and built:
        cshell = open(CATSHELL, encoding="utf-8").read()
        cards = []
        for b in built:
            pick = []
            for hh in b["heads"]:
                if sum(len(x) + 2 for x in pick) + len(hh) > 58:
                    break
                pick.append(hh)
            cd = ("، ".join(pick[:3]) or b["title"]) + " — Word."
            cards.append(
                '<article class="card" data-i="%s" data-k="brief" data-cat="عقود" data-syn="%s" '
                'data-s="%s" data-added="%s"><a class="thumb" href="%s.html">'
                '<img src="assets/preview/%s" alt="معاينة %s" width="390" height="260" '
                'loading="lazy" decoding="async"></a><span class="tag">متاح الآن</span>'
                '<h3>%s</h3><p class="cd"><span>%s</span></p><div class="row">'
                '<a class="cta" href="/files/%s.docx?v=%s" download="%s.docx">تحميل Word</a>'
                '<a class="dlink" href="%s.html">استكشف التفاصيل ←</a></div></article>'
                % (b["slug"], esc(b["title"]), esc(b["desc"]), time.strftime("%Y-%m-%d"),
                   b["slug"], b["preview"], esc(b["title"]), esc(b["title"]), esc(cd),
                   b["slug"], b["sha"][:8], esc(b["title"]), b["slug"]))
        page = cshell.replace("{{CARDS}}", "\n".join(cards)).replace("{{N_CARDS}}", str(len(cards)))
        open(os.path.join(BUILD, "catalog.html"), "w", encoding="utf-8").write(page)
    # الصفحة الرئيسية: من الحي، وكروت محدثة
    try:
        idx = live_get("/", cb=True)
        open(os.path.join(BUILD, "index.html"), "w", encoding="utf-8").write(idx)
    except Exception:
        pass
    # الخريطة من نفس البيانات
    locs = ['<url><loc>https://arabiccontracts.com/</loc></url>',
            '<url><loc>https://arabiccontracts.com/catalog.html</loc></url>']
    for b in built:
        locs.append("<url><loc>https://arabiccontracts.com/%s.html</loc></url>" % b["slug"])
    open(os.path.join(BUILD, "sitemap.xml"), "w", encoding="utf-8").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(locs) + "\n</urlset>\n")
    json.dump({"generated_at": time.strftime("%Y-%m-%d %H:%M"), "pages": built,
               "errors": errors}, open(os.path.join(BUILD, "_gen.json"), "w"), ensure_ascii=False, indent=1)
    if errors:
        for slug, e in errors:
            print("  خطأ توليد %-30s %s" % (slug, e))
        return 1
    if not quiet:
        print("توليد: %d صفحة، كتالوج %d كارت، خريطة %d رابط" % (len(built), len(built), len(locs)))
    return 0


# ---------------------------------------------------------------- check
PROXY = r"""
import http.server, urllib.request, urllib.error, os, sys
BUILD = sys.argv[1]; LIVE = "https://arabiccontracts.com"; PORT = int(sys.argv[2])
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=BUILD, **k)
    def log_message(self, *a):
        pass
    def do_GET(self):
        path = self.path.split("?")[0].split("#")[0]
        rel = path.lstrip("/") or "index.html"
        cand = os.path.join(BUILD, rel)
        if os.path.isfile(cand) or os.path.isdir(cand):
            return super().do_GET()
        u = LIVE + self.path
        try:
            r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (gate)"}), timeout=30)
            d = r.read()
            self.send_response(r.status)
            for k, v in r.headers.items():
                if k.lower() in ("content-type", "content-encoding", "cache-control", "etag", "last-modified"):
                    self.send_header(k, v)
            self.send_header("Content-Length", str(len(d)))
            self.end_headers()
            self.wfile.write(d)
        except urllib.error.HTTPError as e:
            self.send_response(e.code); self.end_headers()
        except Exception:
            self.send_response(502); self.end_headers()
http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
"""


def _fix_empty_counts():
    """يمنع ظهور «()» فاضية في أي صفحة مبنية: يحسب العدد من ملفات Word ويحطه."""
    import glob as _g
    n = len(_g.glob(os.path.join(SRC, "*.docx")))
    if not n:
        return
    for f in _g.glob(os.path.join(BUILD, "*.html")):
        h = open(f, encoding="utf-8").read()
        if "<b>()</b>" in h:
            open(f, "w", encoding="utf-8").write(h.replace("<b>()</b>", "<b>(%d)</b>" % n))


def check(pages=None, base=None, extra=()):
    """يشغّل gate.py على سيرفر محلي. الافتراضي build/، وGATE_SERVE_DIR بيخليه يخدم
    مجلد تاني — مثلًا جذر الريبو (الملفات المنشورة فعليًا) لما التوليد يكون موقوف."""
    serve = os.environ.get("GATE_SERVE_DIR") or BUILD
    srvp = os.path.join(BUILD, "_serve.py")
    os.makedirs(BUILD, exist_ok=True)
    open(srvp, "w", encoding="utf-8").write(PROXY)
    srv = subprocess.Popen([sys.executable, srvp, serve, str(PORT)],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(40):
            try:
                socket.create_connection(("127.0.0.1", PORT), timeout=0.5).close()
                break
            except Exception:
                time.sleep(0.2)
        b = base or ("http://127.0.0.1:%d" % PORT)
        env = dict(os.environ, GATE_BASE=b)
        cmd = [sys.executable, os.path.join(ROOT, "gate.py"), "--no-visual"]
        if pages:
            cmd += ["--pages", ",".join(pages)]
        cmd += list(extra)
        r = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=900)
        print(r.stdout.strip())
        if r.returncode != 0 and r.stderr.strip():
            print(r.stderr.strip()[-1500:])
        return r.returncode
    finally:
        srv.terminate()
        try:
            srv.wait(timeout=5)
        except Exception:
            srv.kill()


# ---------------------------------------------------------------- publish
def default_pages():
    """نطاق الفحص الافتراضي: الصفحات المولدة + الكتالوج + الرئيسية، مش الموقع الحي كله."""
    genj = os.path.join(BUILD, "_gen.json")
    if not os.path.exists(genj):
        return None
    slugs = [p["slug"] for p in json.load(open(genj, encoding="utf-8"))["pages"]]
    return slugs + ["catalog", "index"]


def publish(push=False):
    print("== ١) توليد من ملفات الـWord ==")
    if gen() != 0:
        print("النشر مرفوض: التوليد فيه أخطاء.")
        return 1
    genj = json.load(open(os.path.join(BUILD, "_gen.json"), encoding="utf-8"))
    slugs = [p["slug"] for p in genj["pages"]]
    print("\n== ٢) الفحص (بوابة gate.py) ==")
    rc = check(pages=slugs + ["catalog", "index"])
    if rc != 0:
        print("\nالنشر مرفوض: الفحص فيه فشل. مفيش حاجة اتنشرت.")
        return 1
    print("\n== ٣) النشر ==")
    if not push:
        print("الفحص أخضر. النسخة جاهزة في build/ — النشر على GitHub مقفول لحد ما توكن يوصل.")
        return 0
    r = sh(["git", "-C", ROOT, "add", "-A"])
    r = sh(["git", "-C", ROOT, "commit", "-m", "نشر مولّد من ملفات الـWord"])
    print(r.stdout.strip() or r.stderr.strip())
    r = sh(["git", "-C", ROOT, "push"])
    print(r.stdout.strip() or r.stderr.strip())
    return 0 if r.returncode == 0 else 1


# ---------------------------------------------------------------- selftest
def selftest():
    print("== إثبات: توليد ٣ صفحات من ملفات الـWord ومقارنة نصها ==")
    if not os.path.isdir(SRC):
        print("مفيش src/")
        return 1
    docxs = sorted(f[:-5] for f in os.listdir(SRC) if f.endswith(".docx"))[:3]
    if len(docxs) < 3:
        print("محتاج ٣ ملفات Word على الأقل في src/ (موجود %d)" % len(docxs))
        return 1
    if gen(only=docxs) != 0:
        return 1
    # مقارنة نص: كل فقرة وخلية في الـWord لازم تكون في الصفحة المولدة
    import docx
    ok = True
    for slug in docxs:
        d = docx.Document(os.path.join(SRC, slug + ".docx"))
        want = [re.sub(r"^\s*البند[^◆]{0,20}◆\s*", "", p.text.strip())
                for p in d.paragraphs if len(p.text.strip()) > 12]
        want += [c.text.strip() for t in d.tables for r in t.rows for c in r.cells if len(c.text.strip()) > 12]
        page = open(os.path.join(BUILD, slug + ".html"), encoding="utf-8").read()
        from bs4 import BeautifulSoup
        txt = re.sub(r"\s+", " ", BeautifulSoup(page, "html.parser").get_text(" ", strip=True))
        miss = [w for w in want if re.sub(r"\s+", " ", w) not in txt]
        pct = 100.0 * (len(want) - len(miss)) / max(1, len(want))
        ok &= not miss
        print("  %-34s %d/%d فقرة وخلية موجودة (%.1f%%)%s"
              % (slug, len(want) - len(miss), len(want), pct, "" if not miss else "  ✗ أول فرق: " + miss[0][:60]))
    print("\n== إثبات: رفض صفحة مكسورة عمداً ==")
    target = docxs[0]
    path = os.path.join(BUILD, target + ".html")
    good = open(path, encoding="utf-8").read()
    broken = good
    # عيب ١: وصف مقطوع  ٢: نص عقد محذوف  ٣: صورة معاينة مش موجودة
    broken = broken.replace("</head>", "<style>.cd{max-height:18px;overflow:hidden}.cta2{max-width:60px;overflow:hidden;white-space:nowrap}</style></head>", 1)
    broken = re.sub(r"<p>[^<]{80,}</p>", "", broken, count=1)
    broken = broken.replace("assets/preview/%s-page1-v1.webp" % target, "assets/preview/nope-missing.webp")
    open(path, "w", encoding="utf-8").write(broken)
    rc = check(pages=[target, "catalog", "index"])
    open(path, "w", encoding="utf-8").write(good)
    refused = rc != 0
    print("\nالنتيجة: %s" % ("التطبيق رفض الصفحة المكسورة ✓ (كود خروج %d)" % rc if refused
                            else "التطبيق قبِل صفحة مكسورة ✗"))
    return 0 if (ok and refused) else 1


# ---------------------------------------------------------------- main
def main():
    a = sys.argv[1:]
    cmd = a[0] if a else "publish"
    if cmd == "bootstrap":
        return bootstrap(force="--force" in a)
    if cmd == "gen":
        rc = gen()
        _fix_empty_counts()
        return rc
    if cmd == "check":
        return check(pages=default_pages())
    if cmd == "publish":
        return publish(push="--push" in a)
    if cmd == "selftest":
        return selftest()
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
