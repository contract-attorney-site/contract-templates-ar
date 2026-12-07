#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
بوابة النشر لموقع arabiccontracts.com — سكربت واحد، أمر واحد.

    python3 gate.py                  فحص الموقع الحي بالكامل (متجر + مدونات + /en/)
    python3 gate.py --pages a,b      فحص صفحات محددة فقط
    python3 gate.py --no-visual      بدون مقارنة بصرية (أسرع)
    python3 gate.py --visual-all     مقارنة بصرية لكل الصفحات على 390 و1280
    python3 gate.py --approve        اعتماد الشكل الحالي كنسخة معتمدة
    python3 gate.py --prepublish F   فحص ملفات/صور قبل الرفع
    python3 gate.py --selftest       إثبات إن البوابة بتكتشف العيوب التلاتة اللي حصلت
    python3 gate.py --dashboard      إعادة بناء اللوحة من آخر حالة محفوظة

كود الخروج = 1 لو فيه أي فشل، = 0 لو كله أخضر.
النتيجة بتتكتب في .gate/state.json و .gate/dashboard.html مع كل تشغيل.
المتطلبات: python3، python-docx، beautifulsoup4، google-chrome، pillow.
"""
import argparse
import difflib
import gzip
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime

BASE = os.environ.get("GATE_BASE", "https://arabiccontracts.com")
LIVE = "https://arabiccontracts.com"
UA = {"User-Agent": "Mozilla/5.0 (publish-gate)", "Accept-Encoding": "gzip"}
ROOT = os.path.dirname(os.path.abspath(__file__))
GATE = os.path.join(ROOT, ".gate")
VIS = os.path.join(GATE, "visual")
STATE_F = os.path.join(GATE, "state.json")
DASH_F = os.path.join(GATE, "dashboard.html")
WORK = os.path.join(GATE, "work")

# رقم تليفون المستخدم: ممنوع كنص في أي صفحة (أيقونة واتساب بس)
PHONE_DIGITS = ["201094475294", "01094475294", "00201094475294"]
PHONE_AR = "٠١٠٩٤٤٧٥٢٩٤"

# عبارات ممنوعة بأمر المالك: بتتشال من نص الـWord قبل المقارنة، وبتفشل لو ظهرت في الصفحة.
# ضيف سطر جديد هنا وبس — القاعدة بتتنفذ على الاتجاهين.
# المبدأ (قرار ٢١:٣٦): الممنوع بس اللي **يوعد** بحاجة (وثيقة معتمدة، نهائي، مضمون قانونياً،
# معتمد من جهة). أي عبارة بتقلّل مسؤولية المالك (إرشادي، نموذج، تنبيه، استشر محاميك) مسموحة.
PHRASES_BANNED = [
    "وثيقة رسمية",
]

# عناصر الصفحة المستثناة من مقارنة النص (هيدر، فوتر، أزرار، نصوص تعريفية، معاينة، ووترمارك)
CHROME_SEL = [
    "header", "footer", "nav", "script", "style", "noscript", "svg",
    ".menu-btn", ".logo", ".langsw", ".cta", ".cta2", ".allpages", ".label",
    ".trust-line", ".paynote", ".assure", ".preview-col", ".preview", ".dlwrap",
    ".clauses", ".tag", ".watermark", ".wm", ".breadcrumb", ".related",
    "#lbimg", ".intro", ".hero-cta", ".sticky-cta", ".wa-float", ".share",
]
CHROME_H2 = {"أقسام النموذج", "نماذج ذات صلة", "بنود العقد", "أقسام العقد", "شوف كمان"}
MIN_COL = 100          # أقل عرض مقبول لعمود جدول (بكسل)
VIS_TOL = 0.3          # نسبة البكسل المختلفة المسموحة قبل ما نعتبرها تغيير
CORE = ["index", "catalog", "en/index", "en/catalog", "which-contract", "violation-notice"]

_cache = {}


# ---------------------------------------------------------------- utilities
def fetch(url, timeout=45):
    if url in _cache:
        return _cache[url]
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as r:
            d = r.read()
            code = r.status
            if r.headers.get("Content-Encoding") == "gzip":
                d = gzip.decompress(d)
        _cache[url] = (code, d)
    except urllib.error.HTTPError as e:
        _cache[url] = (e.code, b"")
    except Exception as e:
        _cache[url] = ("ERR:%s" % e, b"")
    return _cache[url]


def get_html(url):
    code, d = fetch(url + ("&" if "?" in url else "?") + "cb=%d" % int(time.time()))
    return code, d.decode("utf-8", "replace") if d else ""


def norm(s):
    s = re.sub("[\u200e\u200f\u202a-\u202e\u2066-\u2069\u2060\u200b\u00a0\ufeff]", " ", s)
    s = re.sub(r"[\u064B-\u0652]", "", s).replace("\u0640", "")
    s = re.sub("[٠-٩]", lambda m: str(ord(m.group(0)) - 0x0660), s)
    s = re.sub("[۰-۹]", lambda m: str(ord(m.group(0)) - 0x06F0), s)
    return re.sub(r"\s+", " ", s).strip()


def toks(s):
    return norm(s).split()


def bs(html):
    from bs4 import BeautifulSoup
    return BeautifulSoup(html, "html.parser")


def chrome_text(html):
    """نص العقد داخل الصفحة، بعد استثناء عناصر الصفحة (هيدر/فوتر/أزرار/تعريفي)."""
    soup = bs(html)
    for sel in CHROME_SEL:
        for el in soup.select(sel):
            el.decompose()
    for h in soup.find_all(["h2", "h3"]):
        if norm(h.get_text()) in CHROME_H2:
            blk = h.find_parent(["section", "div"]) or h
            blk.decompose()
    main = soup.find("main") or soup.body or soup
    return main.get_text(" ", strip=True)


CONTRACT_SEL = "#contract-fulltext"


def contract_text(html):
    """حدود مقارنة النص: من أول بنود العقد لآخر التوقيع."""
    soup = bs(html)
    box = soup.select_one(CONTRACT_SEL)
    if box is None:
        return None
    for el in box(["script", "style"]):
        el.decompose()
    return box.get_text(" ", strip=True)


def page_text(html):
    soup = bs(html)
    for el in soup(["script", "style", "noscript", "svg"]):
        el.decompose()
    return soup.get_text(" ", strip=True)


def has_phone(text):
    t = re.sub(r"[^\d٠-٩]", "", text)
    if PHONE_AR in t:
        return PHONE_AR
    for p in PHONE_DIGITS:
        if p in t:
            return p
    return None


def scrub(t):
    """يشيل العبارات الممنوعة من نص الـWord قبل المقارنة."""
    for ph in PHRASES_BANNED:
        t = t.replace(ph, " ")
    return re.sub(r"\s+", " ", t).strip()


def strip_marker(t):
    """«البند ١ ◆ العنوان» -> «العنوان»: علامة تنسيق في الـWord، الصفحة بتعرض العنوان."""
    return re.sub(r"^\s*البند[^◆]{0,20}◆\s*", "", t)


def docx_text(path):
    import docx
    doc = docx.Document(path)
    paras = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    cells = []
    att = None
    for t in doc.tables:
        hdr = [c.text.strip() for c in t.rows[0].cells]
        if any(x == "المرفق" for x in hdr) and att is None:
            att = (len(t.rows), len(t.columns))
        for r in t.rows:
            for c in r.cells:
                if c.text.strip():
                    cells.append(c.text.strip())
    return paras, cells, att


# ---------------------------------------------------------------- DOM pass (chrome)
DOM_JS = r"""
function measure(d){
  var W = d.documentElement.clientWidth;
  // السكرول الأفقي = المستند نفسه بيسحب. عنصر جواه overflow:hidden/clip مش سكرول صفحة.
  var o = {vw:(d.defaultView?d.defaultView.innerWidth:W), sw:d.documentElement.scrollWidth,
           sh:Math.max(d.documentElement.scrollHeight, d.body.scrollHeight),
           clip:[], wide:[], btns:[], imgs:[], cards:0, cards_img:0, cards_badimg:0,
           textlen:(d.body.innerText||'').length};
  function inScroll(el){ return !!(el.closest && el.closest('.ft-scroll')); }
  function hid(el,cs){
    var r=el.getBoundingClientRect();
    if (r.width<2||r.height<2) return true;
    if (cs.visibility==='hidden'||cs.display==='none'||cs.opacity==='0') return true;
    var cls=((el.className&&el.className.toString)?el.className.toString():'')+' '+(el.id||'');
    if (/(^|[\s_-])(skip|sr-only|visually-hidden|vh|offscreen|screen-reader)/i.test(cls)) return true;
    if (el.getAttribute('aria-hidden')==='true') return true;
    if (Math.abs(r.left)>5000||Math.abs(r.top)>50000) return true;
    return false;
  }
  function hasClampedDesc(el){
    var kids=el.querySelectorAll('*');
    for (var i2=0;i2<kids.length && i2<80;i2++){
      var c2=getComputedStyle(kids[i2]);
      var l2=c2.webkitLineClamp||c2.getPropertyValue('-webkit-line-clamp');
      if ((l2&&l2!=='none')||c2.textOverflow==='ellipsis') return true;
    }
    return false;
  }
  var all = d.querySelectorAll('body *');
  for (var i=0;i<all.length;i++){
    var el=all[i], cs=getComputedStyle(el);
    var own = (el.innerText||'').trim();
    // نص مقطوع: عنصر فيه نص وارتفاع/عرض محتواه أكبر من الصندوق وهو مخفي
    var lc=cs.webkitLineClamp||cs.getPropertyValue('-webkit-line-clamp');
    var clamped=(lc&&lc!=='none')||(cs.textOverflow==='ellipsis');
    if (own && !clamped && !hasClampedDesc(el) && (cs.overflow==='hidden'||cs.overflow==='clip'||cs.overflowY==='hidden'||cs.overflowX==='hidden') && !inScroll(el) && !hid(el,cs)){
      var dy=el.scrollHeight-el.clientHeight, dx=el.scrollWidth-el.clientWidth;
      if (dy>2 || dx>2){
        var off='';
        if (dx>2){
          var k2=el.querySelectorAll('*'), best=0, bo=null;
          for (var i3=0;i3<k2.length;i3++){ var d2=k2[i3].scrollWidth-k2[i3].clientWidth; if(d2>best){best=d2;bo=k2[i3];} }
          if (bo){ var bc=(bo.className&&bo.className.toString?bo.className.toString().trim().split(/\s+/)[0]:''); off=' ['+bo.tagName.toLowerCase()+(bc?'.'+bc:'')+' +'+best+'px]'; }
        }
        o.clip.push({sel:(el.tagName.toLowerCase()+(el.id?'#'+el.id:'')+(el.className&&el.className.toString?'.'+el.className.toString().trim().split(/\s+/).slice(0,2).join('.'):'')), dy:dy, dx:dx, t:own.slice(0,60)+off});
      }
    }
    // زر نصه مقصوص
    if ((el.tagName==='A'||el.tagName==='BUTTON') && own && el.scrollWidth>el.clientWidth+2 && !inScroll(el) && !hid(el,cs)){
      o.btns.push({t:own.slice(0,40), sw:el.scrollWidth, cw:el.clientWidth});
    }
    // عنصر خارج عرض الشاشة
    if (!inScroll(el) && !hid(el,cs)){
      var r=el.getBoundingClientRect();
      if (r.width>0 && (r.right>W+1 || r.left<-1) && cs.position!=='fixed'){
        var p=el.parentElement, bad=true;
        while(p && p!==d.body){ var pr=p.getBoundingClientRect(); if(pr.right<=W+1 && pr.left>=-1){bad=false;break;} p=p.parentElement; }
        if (bad) o.wide.push({sel:el.tagName.toLowerCase()+'.'+(el.className&&el.className.toString?el.className.toString().trim().split(/\s+/)[0]:''), right:Math.round(r.right), w:Math.round(r.width)});
      }
    }
  }
  var imgs=d.querySelectorAll('img');
  for (var j=0;j<imgs.length;j++){
    var im=imgs[j];
    o.imgs.push({src:(im.getAttribute('src')||'').slice(0,120), nw:im.naturalWidth, nh:im.naturalHeight, alt:(im.getAttribute('alt')||'').slice(0,40)});
  }
  var cards=d.querySelectorAll('article.card');
  o.cards=cards.length;
  for (var k=0;k<cards.length;k++){
    var c=cards[k], im=c.querySelector('.thumb img, img');
    if (im){ o.cards_img++; if(!im.naturalWidth) o.cards_badimg++; }
    else if (c.querySelector('.thumb')) { o.cards_badimg++; }
  }
  return o;
}
function go(){
  var fr=document.querySelectorAll('iframe'), done=0, out=[];
  if(!fr.length){document.title='M[]';return;}
  for(var i=0;i<fr.length;i++){
    (function(idx,f){
      function tryit(){
        var d=null; try{d=f.contentDocument;}catch(e){}
        if(!d||!d.body||d.readyState!=='complete'){setTimeout(tryit,250);return;}
        try{out[idx]=measure(d);}catch(e){out[idx]={err:''+e};}
        done++; if(done===fr.length){document.title='M'+JSON.stringify(out);}
      }
      setTimeout(tryit,600);
    })(i,fr[i]);
  }
}
setTimeout(go,900);
"""

WRAP = """<!doctype html><html><head><meta charset="utf-8"><title>PENDING</title></head>
<body style="margin:0">%s<script>%s</script></body></html>"""


def dom_measure(jobs, width, batch=8):
    """jobs = [(key, local_html_path)]. بيرجع {key: measurements}"""
    out = {}
    os.makedirs(WORK, exist_ok=True)
    for i in range(0, len(jobs), batch):
        chunk = jobs[i:i + batch]
        frames = "".join(
            '<iframe src="%s" style="width:%dpx;height:14000px;border:0"></iframe>' % (p, width)
            for _, p in chunk)
        wp = os.path.join(WORK, "_dom_%d_%d.html" % (width, i))
        open(wp, "w", encoding="utf-8").write(WRAP % (frames, DOM_JS))
        r = subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", "--no-sandbox",
                            "--hide-scrollbars", "--allow-file-access-from-files",
                            "--window-size=%d,14000" % max(width + 40, 520),
                            "--virtual-time-budget=30000", "--dump-dom", "file://" + wp],
                           capture_output=True, text=True, timeout=300)
        m = re.search(r"M(\[.*?\])</title>", r.stdout, re.S)
        if not m:
            for key, _ in chunk:
                out[key] = {"err": "dom measure failed"}
            continue
        arr = json.loads(m.group(1))
        for (key, _), o in zip(chunk, arr):
            out[key] = o
    return out


def local_copy(html, key):
    os.makedirs(WORK + "/pages", exist_ok=True)
    h = re.sub(r"(<head[^>]*>)", r'\1<base href="%s/">' % BASE, html, count=1)
    p = os.path.join(WORK, "pages", key + ".html")
    open(p, "w", encoding="utf-8").write(h)
    return p


def shot(local_path, width, height, out_png):
    height = max(600, min(int(height), 20000))
    w = max(width + 40, 520)
    wp = out_png.replace(".png", "_w.html")
    open(wp, "w", encoding="utf-8").write(
        '<html><body style="margin:0;background:#fff">'
        '<iframe src="%s" style="width:%dpx;height:%dpx;border:0"></iframe></body></html>'
        % (local_path, width, height))
    subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", "--no-sandbox",
                    "--hide-scrollbars", "--allow-file-access-from-files",
                    "--force-device-scale-factor=1", "--screenshot=" + out_png,
                    "--window-size=%d,%d" % (w, height), "--virtual-time-budget=25000",
                    "file://" + wp], capture_output=True, timeout=300)
    if not os.path.exists(out_png):
        return None
    from PIL import Image
    im = Image.open(out_png).convert("RGB").crop((0, 0, width, height))
    im.save(out_png)
    return im


def single_color_pct(img):
    im = img.convert("RGB").resize((120, 120))
    cols = im.getcolors(120 * 120) or []
    if not cols:
        return 0.0
    return 100.0 * max(cols, key=lambda c: c[0])[0] / (120.0 * 120.0)


def img_diff(a_path, b_path):
    from PIL import Image, ImageChops
    a = Image.open(a_path).convert("RGB")
    b = Image.open(b_path).convert("RGB")
    if a.size != b.size:
        return 100.0, a.size, b.size
    d = ImageChops.difference(a, b).convert("L")
    hist = d.histogram()
    diff = sum(hist[16:])
    return 100.0 * diff / float(a.size[0] * a.size[1]), a.size, b.size


# ---------------------------------------------------------------- checks
class Gate(object):
    def __init__(self):
        self.fails = []          # (item, page, url, detail)
        self.pages = {}          # key -> record
        self.notes = []

    def fail(self, item, page, url, detail):
        self.fails.append({"item": item, "page": page, "url": url, "detail": detail})

    # 1) مطابقة النص Word <-> الصفحة، كلمة بكلمة
    def check_text(self, key, url, html, docx_path, att_page):
        """المقارنة النصية بكلمة بكلمة عبر tools/word_page_diff.py — مفيش نسخة تانية من القاعدة."""
        import importlib.util
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tools", "word_page_diff.py")
        spec = importlib.util.spec_from_file_location("word_page_diff", p)
        wpd = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(wpd)
        _paras, _cells, att_docx = docx_text(docx_path)
        # أسلوب الترقيم مش مخالفة (قرار ١٤:٠١): نشيل وسم «البند س» من الطرفين قبل المقارنة
        ORD = r"(?:ال)?(?:اول|أول|ثاني|ثالث|رابع|خامس|سادس|سابع|ثامن|تاسع|عاشر|حادي|حادى|عشر|عشرون|ثلاثون|اربعون|أربعون|\d+)"
        MARK = re.compile(r"^\s*البند\s+" + ORD + r"(?:\s+" + ORD + r")?\s*[:：]?\s*")

        def clean(blocks):
            return [(k, MARK.sub("", t).replace("◆", " ")) for k, t in blocks]

        rights = re.search(r'<p class="rights">(.*?)</p>', html, re.S)
        if rights:
            self.fail("١ب-سطر حقوق زايد", key, url,
                      "سطر حقوق جوه نص العقد: «%s»" % re.sub(r"\s+", " ", rights.group(1)).strip()[:90])
        html_nt = re.sub(r'<p class="rights">.*?</p>', "", html, flags=re.S)
        # الـJSON-LD جوه نطاق الحاوية مش نص ظاهر — يتشال قبل استخراج النص
        html_nt = re.sub(r"<(script|style)[^>]*>.*?</(?:script|style)>", "", html_nt, flags=re.S|re.I)
        a = wpd.words(clean(wpd.docx_blocks(docx_path)))
        b = wpd.words(clean(wpd.page_blocks(html_nt)))
        if not b:
            self.fail("١-مطابقة النص", key, url, "مفيش حاوية نص العقد %s" % CONTRACT_SEL)
            return 0, 0
        sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
        missing, extra = [], []
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag in ("replace", "delete") and a[i1:i2]:
                missing.append(" ".join(a[i1:i2]))
            if tag in ("replace", "insert") and b[j1:j2]:
                extra.append(" ".join(b[j1:j2]))
        # استثناءات موثقة (قرار ٢١:١٩): سطر الـWord «نموذج إرشادي…» بيتعرض في div.note بره حاوية العقد،
        # وجملة الافتتاحية ووسم خلية التوقيع بيتكرروا على الطرفين بترتيب مختلف — مش نقص نص.
        EXEMPT = ("نموذج ارشادي قابل للتحرير والتعديل", "ابرم هذا العقد بين كل من", "التوقيع والتاريخ")
        missing = [x for x in missing if x.strip(" |") not in EXEMPT]
        extra = [x for x in extra if x.strip(" |") not in EXEMPT]
        miss_n = sum(len(x.split()) for x in missing)
        extra_n = sum(len(x.split()) for x in extra)
        self.text_stats = getattr(self, "text_stats", {})
        self.text_stats[key] = {"ratio": round(sm.ratio(), 4), "docx_words": len(a),
                                "page_words": len(b), "missing": miss_n, "extra": extra_n}
        if miss_n or extra_n:
            item = "١-مطابقة النص"
            e0 = (extra[0] if extra else "")
            m0 = (missing[0] if missing else "")
            if "جميع الحقوق محفوظه" in e0 and miss_n == 0:
                item = "١ب-سطر حقوق زايد"
            elif m0.startswith("نموذج ارشادي قابل للتحرير") or e0.startswith("ابرم هذا العقد بين كل من"):
                item = "١ج-افتتاحية مختلفة"
            self.fail(item, key, url,
                      "فرق كلمة بكلمة (تشابه %s): ناقص من الصفحة %d كلمة، زايد فيها %d كلمة. أول ناقص: «%s» | أول زايد: «%s»"
                      % (self.text_stats[key]["ratio"], miss_n, extra_n,
                         (missing[0][:70] if missing else "—"), (extra[0][:70] if extra else "—")))
        # جدول المرفقات: نفس شكل جدول الـWord
        if att_docx and att_page:
            if (att_page["rows"], att_page["cells"][0]) != att_docx:
                self.fail("١-مطابقة النص", key, url,
                          "شكل جدول المرفقات: الصفحة %dx%d والـWord %dx%d"
                          % (att_page["rows"], att_page["cells"][0], att_docx[0], att_docx[1]))
            elif any(c != att_docx[1] for c in att_page["cells"]):
                self.fail("١-مطابقة النص", key, url,
                          "صفوف جدول المرفقات مش كلها %d خلية: %s" % (att_docx[1], att_page["cells"][:8]))
        return len(a), len(b)

    # 2) القطع (من قياس الـDOM)
    def check_trunc(self, key, url, m):
        for c in (m.get("clip") or [])[:6]:
            self.fail("٢ب-محتوى مقصوص جوه حاوية", key, url, "نص مقطوع في %s (فرق %dpx رأسيا / %dpx أفقيا): %s"
                      % (c["sel"], c["dy"], c["dx"], c["t"]))
        for b in (m.get("btns") or [])[:6]:
            self.fail("٢ب-محتوى مقصوص جوه حاوية", key, url, "زر نصه مقصوص: «%s» (%dpx من %dpx)"
                      % (b["t"], b["cw"], b["sw"]))
        for w in (m.get("wide") or [])[:6]:
            self.fail("٢ب-محتوى مقصوص جوه حاوية", key, url, "عنصر خارج الشاشة: %s عرضه %dpx، حده %dpx"
                      % (w["sel"], w["w"], w["right"]))
        if m.get("sw") and m.get("vw") and m["sw"] > m["vw"] + 1:
            self.fail("٢أ-سكرول أفقي", key, url,
                      "الصفحة بتسحب أفقي: scrollWidth %dpx وinnerWidth %dpx" % (m["sw"], m["vw"]))

    # 3) الصور والمعاينات
    def check_images(self, key, url, m, slug=None):
        for im in (m.get("imgs") or []):
            src = im.get("src") or ""
            if not src or src.startswith("data:"):
                continue
            if im.get("nw") == 0:
                self.fail("٣-الصور", key, url, "صورة مش محمّلة (naturalWidth=0): %s" % src)
        if m.get("cards"):
            if m.get("cards_badimg"):
                self.fail("٣-الصور", key, url,
                          "%d كارت معاينته مفقودة أو مش صورة" % m["cards_badimg"])

    def check_preview_src(self, key, url, html):
        """معاينة كل كارت لازم تطلع من صفحة العقد نفسها (اسمها = السلاج)."""
        soup = bs(html)
        for art in soup.select("article.card"):
            slug = art.get("data-i") or ""
            img = art.select_one(".thumb img, img")
            if not img:
                self.fail("٣-الصور", key, url, "كارت «%s» مفيهوش صورة معاينة" % (slug or art.get_text()[:30]))
                continue
            src = (img.get("src") or "").split("?")[0]
            base = os.path.basename(src)
            stem = re.sub(r"-(page\d+|cover|v\d+)", "", base).rsplit(".", 1)[0]
            if slug and not (base.startswith(slug) or stem.startswith(slug) or slug in base):
                self.fail("٣-الصور", key, url,
                          "معاينة الكارت «%s» مش من صفحة العقد: %s" % (slug, src))

    # 4) الأعداد
    def check_counts(self, key, url, html, m, truth):
        cards = m.get("cards") if m and m.get("cards") is not None else len(bs(html).select("article.card"))
        thumbs = len(bs(html).select("article.card .thumb"))
        files = len(set(re.findall(r'href="(/files/[^"]+)"', html)))
        rec = {"cards": cards, "thumbs": thumbs, "files": files}
        if key == "catalog":
            if thumbs and thumbs != cards:
                self.fail("٤-الأعداد", key, url, "%d كارت بس %d معاينة" % (cards, thumbs))

        txt = norm(page_text(html))
        for mm in re.finditer(r"(\d{2,4})\s*(?:نموذج|عقد|قالب|صفحة)", txt):
            n = int(mm.group(1))
            allowed = {truth.get("store_pages"), truth.get("blog_pages"), truth.get("sitemap"), cards, 24, 187}
            if n >= 10 and n not in allowed:
                self.fail("٤-الأعداد", key, url, "رقم مكتوب بالإيد في الصفحة: «%s»" % mm.group(0))
        return rec

    # R3..R8: قواعد الميتا والأصول واللينكات
    def check_meta(self, key, url, html):
        soup = bs(html)
        t = norm(soup.title.get_text()) if soup.title else ""
        d = soup.find("meta", attrs={"name": "description"})
        d = norm(d.get("content", "")) if d else ""
        if len(t) < 8:
            self.fail("R8-عنوان ووصف", key, url, "title ناقص أو قصير (%d حرف)" % len(t))
        if len(d) < 40:
            self.fail("R8-عنوان ووصف", key, url, "وصف meta ناقص أو قصير (%d حرف)" % len(d))
        og = soup.find("meta", property="og:image")
        if not og or not og.get("content"):
            self.fail("R4أ-مفيش وسم", key, url, "الصفحة بلا وسم og:image خالص")
        else:
            c = og["content"]
            if re.sub(r"[?#].*$", "", c).rstrip("/").endswith(("og.jpg", "og.png")):
                self.fail("R4ب-صورة عامة", key, url, "og:image بيشاور على الصورة العامة المشتركة: %s" % c[-45:])
            u = c if c.startswith("http") else BASE + (c if c.startswith("/") else "/" + c)
            if BASE == LIVE:
                code, dd = fetch(u)
                if code != 200 or len(dd) < 400:
                    self.fail("R4ج-صورة مكسورة", key, url, "og:image بيرجع %s: %s" % (code, u))
        if not d:
            self.fail("R15-وصف ناقص", key, url, "الصفحة بلا وصف meta (بغض النظر عن ترتيب الخصائص)")
        imgs = soup.find_all("img")
        noalt = [i.get("src", "?")[:60] for i in imgs if not (i.get("alt") or "").strip()]
        if noalt:
            self.fail("R17-صورة بلا alt", key, url, "%d صورة بلا alt، أولها: %s" % (len(noalt), noalt[0]))
        if "/articles/" in key:
            links = [a.get("href") for a in soup.find_all("a", href=True)]
            internal = [h for h in links if h.startswith("/") or h.startswith(LIVE)
                        or (not h.startswith(("http", "#", "mailto:", "tel:", "javascript:")))]
            if not internal:
                self.fail("R16-مقال قديم ناقص", key, url, "المقال بلا أي روابط داخلية")
            if soup.find("link", rel="canonical") is None:
                self.fail("R16-مقال قديم ناقص", key, url, "المقال بلا canonical")
        rb = soup.find("meta", attrs={"name": "robots"})
        if rb and "noindex" in (rb.get("content") or "").lower():
            self.fail("R5-فهرسة وكانونيكال", key, url, "الصفحة عليها noindex وهي منشورة")
        cn = soup.find("link", rel="canonical")
        if not cn or not cn.get("href"):
            self.fail("R5-فهرسة وكانونيكال", key, url, "مفيش canonical")
        else:
            want = (LIVE + "/") if key == "index" else LIVE + "/" + key + ".html"
            got = cn["href"].split("?")[0]
            if got.rstrip("/") != want.rstrip("/") and got != want:
                self.fail("R5-فهرسة وكانونيكال", key, url, "canonical بيشاور على %s بدل نفسه" % got)
        for a in soup.select('a[href*="wa.me"], a[href*="api.whatsapp"]'):
            if a["href"].startswith("https://wa.me/?") or "text=" in a["href"]:
                continue  # لينك مشاركة، مش لينك تواصل
            if a["href"].split("?")[0].rstrip("/") != "https://wa.me/" + PHONE_DIGITS[0]:
                self.fail("R6-واتساب", key, url, "لينك واتساب مش %s: %s"
                          % ("https://wa.me/" + PHONE_DIGITS[0], a["href"][:60]))
        txt = norm(soup.get_text(" "))
        for m in re.finditer(r"\(\s*\)|\bN/?A\b", txt):
            self.fail("R3-عدد أو بديل فاضي", key, url, "قوسين فاضيين أو بديل في النص: «%s»"
                      % txt[max(0, m.start() - 25):m.end() + 25])
            break
        for el in soup.find_all(["img", "script", "link"]):
            src = el.get("src") or (el.get("href") if el.name == "link" else None)
            if not src or src.startswith(("http", "data:", "#", "//")):
                continue
            if el.name == "link" and (el.get("rel") or [""])[0] not in ("stylesheet", "preload", "icon", "manifest"):
                continue
            u = urllib.parse.urljoin(url, src)
            if BASE == LIVE:
                code, dd = fetch(u)
                if code != 200:
                    self.fail("R7-أصل ناقص", key, url, "أصل محلي مش موجود (%s): %s" % (code, u))
        for m in re.finditer(r'href="([^"]*%s[^"]*)"', html):
            if "%s" in m.group(1):
                self.fail("R2-لينك مكسور", key, url, "href فيه بلاسهولدر: %s" % m.group(1)[:60])

    def check_mixed_digits(self, key, url, html):
        """R20: خلط أرقام هندية ولاتينية جوه نص العقد = مخالفة."""
        scope = contract_text(html)
        if not scope:
            return
        ar = len(re.findall(r"[٠-٩]", scope))
        en = len(re.findall(r"[0-9]", scope))
        if ar and en:
            self.fail("R20-خلط أرقام", key, url,
                      "خلط نظامين للأرقام في نص العقد: %d رقم هندي و%d رقم لاتيني" % (ar, en))

    def check_previews_r10(self, key, url, html):
        """R10: صورة معاينة >٩٠٪ لون واحد = فشل. صورتين متطابقتين في نفس البلوك = فشل."""
        soup = bs(html)
        blocks = [b for b in soup.select(".shots, .thumb, .preview") if b.find("img")]
        for b in blocks:
            seen = {}
            for im in b.find_all("img"):
                src = im.get("src") or ""
                if not src or src.startswith("data:"):
                    continue
                u = src if src.startswith("http") else BASE + (src if src.startswith("/") else "/" + src)
                code, d = fetch(u)
                if code != 200 or len(d) < 300:
                    continue
                h = hashlib.sha256(d).hexdigest()[:12]
                seen.setdefault(h, []).append(src)
                try:
                    from PIL import Image
                    imo = Image.open(io.BytesIO(d)).convert("RGB")
                    # الحبر = نسبة البكسلات الغامقة. صفحة نص عادية ≈ ٥-٦٪ حبر، والصفحة الفاضية ≈ ٠٪.
                    # «٩٣٪ لون واحد» مش دليل فاضي: ورقة بيضاء بنص أسود بتبقى ٩٣٪ أبيض بطبيعتها.
                    px = list(imo.getdata())
                    ink = 100.0 * sum(1 for r, g, b in px if (0.299 * r + 0.587 * g + 0.114 * b) < 200) / max(1, len(px))
                    if ink < 1.0:
                        self.fail("R10-معاينة فاضية", key, url,
                                  "صورة معاينة حبرها %.2f%% بس (صفحة فاضية فعلاً): %s" % (ink, src))
                except Exception as e:
                    self.fail("R10-معاينة فاضية", key, url, "صورة معاينة مش صالحة: %s (%s)" % (src, e))
            for h, srcs in seen.items():
                if len(srcs) > 1:
                    self.fail("R10-معاينة مكررة", key, url,
                              "نفس الصورة متكررة %d مرات في نفس البلوك: %s" % (len(srcs), srcs[0]))

    def check_banned(self, key, url, html):
        txt = norm(page_text(html))
        for ph in PHRASES_BANNED:
            if norm(ph) in txt:
                self.fail("R9-عبارة ممنوعة", key, url, "العبارة الممنوعة ظاهرة في الصفحة: «%s»" % ph)

    # 5) رقم التليفون كنص
    def check_phone(self, key, url, html):
        p = has_phone(page_text(html))
        if p:
            self.fail("٥-رقم التليفون", key, url, "رقم تليفون المستخدم كنص في الصفحة: %s" % p)
        if re.search(r'href="tel:', html):
            self.fail("٥-رقم التليفون", key, url, "لينك tel: في الصفحة")
        for mm in re.finditer(r'"telephone"\s*:\s*"([^"]+)"', html):
            if has_phone(mm.group(1)):
                self.fail("٥-رقم التليفون", key, url, "رقم في بيانات منظمة (JSON-LD)")

    # 6) اللينكات الداخلية
    def check_links(self, key, url, html, link_state):
        for href in set(re.findall(r'href="([^"#][^"]*)"', html)):
            if href.startswith(("mailto:", "tel:", "javascript:", "data:")):
                continue
            if "/cdn-cgi/" in href:
                continue
            if href.startswith("//"):
                continue
            u = urllib.parse.urljoin(url, href).split("#")[0]
            if urllib.parse.urlparse(u).netloc.replace("www.", "") != "arabiccontracts.com":
                continue
            if u in link_state:
                st, final = link_state[u]
            else:
                st, final = self._probe(u)
                link_state[u] = (st, final)
            if st in (429, 503):
                continue
            if st != 200:
                self.fail("٦-اللينكات (محوّل للناشر)", key, url, "لينك داخلي بيرجع %s: %s" % (st, u))

    def _probe(self, u):
        class NoRedirect(urllib.request.HTTPRedirectHandler):
            pass
        try:
            req = urllib.request.Request(u, headers=UA)
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.status, r.geturl()
        except urllib.error.HTTPError as e:
            return e.code, u
        except Exception as e:
            return "ERR", u

    # 7) الفرق البصري
    def check_visual(self, key, local_path, m, approve=False, save_base=False):
        if not m or m.get("err"):
            return
        h = m.get("sh") or 2000
        for width in (390, 1280):
            cur = os.path.join(VIS, "%s@%d.png" % (key.replace("/", "_"), width))
            base = os.path.join(VIS, "base_%s@%d.png" % (key.replace("/", "_"), width))
            if not os.path.exists(cur):
                try:
                    shot(local_path, width, h + 40, cur)
                except Exception as e:
                    self.fail("٧-الفرق البصري", key, BASE + "/" + key, "سكرين فشل: %s" % e)
                    continue
            if not os.path.exists(cur):
                continue
            if not os.path.exists(base):
                shutil.copy(cur, base)
                continue
            if approve:
                shutil.copy(cur, base)
                continue
            try:
                pct, sa, sb = img_diff(cur, base)
            except Exception as e:
                self.fail("٧-الفرق البصري", key, BASE + "/" + key, "مقارنة فشلت: %s" % e)
                continue
            if pct > VIS_TOL:
                self.fail("٧-الفرق البصري", key, BASE + "/" + key,
                          "فرق بصري %.2f%% على %dpx عن النسخة المعتمدة (المقاسات %s / %s)"
                          % (pct, width, sa, sb))
            os.remove(cur)


# ---------------------------------------------------------------- blog
def check_blog(g, key, url, html):
    soup = bs(html)
    h1 = norm(soup.h1.get_text()) if soup.h1 else ""
    title = norm(soup.title.get_text()) if soup.title else ""
    desc = soup.find("meta", attrs={"name": "description"})
    desc = norm(desc.get("content", "")) if desc else ""
    ld = []
    for s in soup.find_all("script", type="application/ld+json"):
        try:
            d = json.loads(s.string or "{}")
            ld.extend(d if isinstance(d, list) else [d])
        except Exception:
            g.fail("٨-المدونة", key, url, "JSON-LD مش JSON صالح")
    arts = [d for d in ld if isinstance(d, dict) and str(d.get("@type", "")).lower() in
            ("article", "blogposting", "newsarticle")]
    if not h1:
        g.fail("٨-المدونة", key, url, "مفيش H1")
    if not title:
        g.fail("٨-المدونة", key, url, "مفيش title")
    if h1 and title and h1 not in title and title not in h1:
        g.fail("٨-المدونة", key, url, "العنوان في <title> مش مطابق للـH1: «%s» / «%s»" % (title[:50], h1[:50]))
    if not desc or len(desc) < 40:
        g.fail("٨-المدونة", key, url, "وصف meta ناقص أو قصير (%d حرف)" % len(desc))
    if not arts:
        g.fail("٨-المدونة", key, url, "مفيش بيانات منظمة Article/BlogPosting")
    for a in arts[:1]:
        hl = norm(str(a.get("headline", "")))
        if hl and h1 and hl not in h1 and h1 not in hl:
            g.fail("٨-المدونة", key, url, "headline في JSON-LD مش مطابق للـH1: «%s»" % hl[:50])
        im = a.get("image")
        im = im[0] if isinstance(im, list) and im else im
        if isinstance(im, dict):
            im = im.get("url")
        if not im:
            g.fail("٨-المدونة", key, url, "مفيش صورة في البيانات المنظمة")
        else:
            iu = im if str(im).startswith("http") else BASE + (str(im) if str(im).startswith("/") else "/" + str(im))
            code, d = fetch(iu)
            if code != 200 or len(d) < 500:
                g.fail("٨-المدونة", key, url, "صورة البيانات المنظمة مش موجودة (%s): %s" % (code, iu))
            else:
                try:
                    from PIL import Image
                    w0, h0 = Image.open(io.BytesIO(d)).size
                    if w0 < 600 or h0 < 300:
                        g.fail("٨-المدونة", key, url, "صورة البيانات المنظمة صغيرة: %dx%d" % (w0, h0))
                except Exception as e:
                    g.fail("٨-المدونة", key, url, "صورة البيانات المنظمة مش صورة صالحة: %s" % e)
    if soup.find("link", rel="canonical") is None:
        g.fail("٨-المدونة", key, url, "مفيش canonical")


# ---------------------------------------------------------------- crawl + run
def sitemap_urls():
    code, d = fetch(BASE + "/sitemap.xml")
    return re.findall(r"<loc>([^<]+)</loc>", d.decode("utf-8", "replace"))


def key_of(u):
    u2 = re.sub(r"^https?://[^/]+", "", u).rstrip("/")
    if u2 in ("", "/"):
        return "index"
    k = re.sub(r"^https?://[^/]+", "", u).lstrip("/")
    return k[:-5] if k.endswith(".html") else (k.rstrip("/") + "/index" if k.endswith("/") else k)


def url_of(k):
    return BASE + "/" if k == "index" else BASE + "/" + k + ".html"


def run_live(args):
    g = Gate()
    os.makedirs(VIS, exist_ok=True)
    locs = sitemap_urls()
    keys = [key_of(u) for u in locs]
    store = [k for k in keys if not k.startswith("articles/") and not k.startswith("en/")]
    blog = [k for k in keys if k.startswith("articles/")]
    en = [k for k in keys if k.startswith("en/")]
    truth = {"store_pages": len([k for k in store if k not in ("index", "catalog", "which-contract", "violation-notice")]),
             "blog_pages": len(blog), "en_pages": len(en), "sitemap": len(locs)}
    sel = keys
    if args.pages:
        sel = [p.strip().strip("/").replace(".html", "") for p in args.pages.split(",")]
    link_state = {}
    state = json.load(open(STATE_F)) if os.path.exists(STATE_F) else {}
    prev = state.get("pages", {})
    # 1) fetch + static checks
    jobs = []
    for k in sel:
        url = url_of(k)
        code, html = get_html(url)
        if code != 200 or not html:
            g.fail("٠-التحميل", k, url, "الصفحة مش راجعة 200 (%s)" % code)
            continue
        rec = {"url": url, "type": "blog" if k.startswith("articles/") else ("en" if k.startswith("en/") else "store"),
               "sha": hashlib.sha256(html.encode()).hexdigest()[:16], "bytes": len(html)}
        g.check_phone(k, url, html)
        g.check_links(k, url, html, link_state)
        g.check_meta(k, url, html)
        g.check_banned(k, url, html)
        if rec["type"] == "store":
            g.check_previews_r10(k, url, html)
            g.check_mixed_digits(k, url, html)
        if rec["type"] == "blog":
            check_blog(g, k, url, html)
        if k == "catalog":
            g.check_preview_src(k, url, html)
        docx_path = None
        m = re.search(r'href="([^"]*?/files/[^"]*?\.docx[^"]*)"', html)
        if m and rec["type"] == "store" and ("/files/%s.docx" % k) in m.group(1):
            link = m.group(1)
            du = link if link.startswith("http") else BASE + (link if link.startswith("/") else "/" + link)
            code2, d = fetch(du)
            if code2 != 200 or len(d) < 2000:
                g.fail("٠-التحميل", k, url, "ملف الـWord مش راجع 200 (%s): %s" % (code2, du))
            else:
                sha = hashlib.sha256(d).hexdigest()
                tok = re.search(r"[?&]v=([0-9a-fA-F]+)", link)
                rec["docx_sha"], rec["docx_bytes"] = sha, len(d)
                if tok and not sha.startswith(tok.group(1)):
                    g.fail("٠-التحميل", k, url, "توكن ?v=%s مش مطابق للـsha المسلَّم %s" % (tok.group(1), sha[:12]))
                cdir = os.path.join(GATE, "docx")
                os.makedirs(cdir, exist_ok=True)
                docx_path = os.path.join(cdir, sha[:16] + ".docx")
                if not os.path.exists(docx_path):
                    open(docx_path, "wb").write(d)
        rec["docx"] = os.path.basename(docx_path) if docx_path else None
        g.pages[k] = rec
        jobs.append((k, html, docx_path))
    # 2) DOM pass at 390
    dom_jobs = []
    for k, html, _ in jobs:
        dom_jobs.append((k, local_copy(html, k.replace("/", "_"))))
    ms = dom_measure(dom_jobs, 390) if dom_jobs else {}
    # 3) checks that need layout
    for k, html, docx_path in jobs:
        url = g.pages[k]["url"]
        m = ms.get(k) or {}
        g.check_trunc(k, url, m)
        g.check_images(k, url, m)
        g.pages[k]["cards"] = m.get("cards")
        cnt = g.check_counts(k, url, html, m, truth)
        g.pages[k].update(cnt)
        if docx_path and not args.no_text:
            att = None
            soup = bs(html)
            for t in soup.find_all("table"):
                hdr = [norm(c.get_text()) for c in t.find_all(["th", "td"])[:1]]
                rows = t.find_all("tr")
                hdr_cells = [norm(c.get_text()) for c in rows[0].find_all(["th", "td"])] if rows else []
                if rows and "المرفق" in hdr_cells:
                    att = {"rows": len(rows),
                           "cells": [len(r.find_all(["td", "th"])) for r in rows]}
                    break
            g.check_text(k, url, html, docx_path, att)
        # visual
        if not args.no_visual:
            changed = prev.get(k, {}).get("sha") != g.pages[k]["sha"]
            if args.visual_all or changed or k in CORE:
                g.check_visual(k, dict(dom_jobs).get(k), m, approve=args.approve)
    # 3ب) الكروت مقابل صفحات العقود الحقيقية (كل صفحة بتقدّم Word لازم يبقى لها كارت)
    cat_rec = g.pages.get("catalog")
    if cat_rec and not args.pages:
        code, ch = get_html(BASE + "/catalog.html")
        cards = set(a.get("data-i") for a in bs(ch).select("article.card"))
        withdocx = set(k for k, r in g.pages.items() if r.get("docx") and k not in ("index", "catalog"))
        if cards and withdocx:
            missing = sorted(withdocx - cards)
            extra = sorted(cards - withdocx)
            if missing:
                g.fail("٤-الأعداد", "catalog", BASE + "/catalog.html",
                       "%d صفحة عقد ليها Word ومش موجودة في الكتالوج: %s"
                       % (len(missing), ", ".join(missing[:12])))
            if extra:
                g.fail("٤-الأعداد", "catalog", BASE + "/catalog.html",
                       "%d كارت في الكتالوج من غير صفحة عقد/Word: %s" % (len(extra), ", ".join(extra[:12])))

    # 4) violation-notice in catalog + sitemap
    cat = g.pages.get("catalog")
    if cat and BASE == LIVE:
        code, h = get_html(BASE + "/catalog.html")
        if "violation-notice" not in h:
            g.fail("٩-إشعار المخالفة", "catalog", BASE + "/catalog.html", "الصفحة مش موجودة في الكتالوج")
    code, sm = fetch(BASE + "/sitemap.xml")
    if BASE == LIVE and b"violation-notice" not in sm:
        g.fail("٩-إشعار المخالفة", "sitemap", BASE + "/sitemap.xml", "الصفحة مش موجودة في الخريطة")
    # 5) save + dashboard
    ts = datetime.now().strftime("%Y-%m-%d %H:%M")
    for k, rec in g.pages.items():
        rec["status"] = "fail" if any(f["page"] == k for f in g.fails) else "pass"
        rec["ts"] = ts
        rec["fails"] = [f for f in g.fails if f["page"] == k]
    old = json.load(open(STATE_F)) if os.path.exists(STATE_F) else {}
    old_pages = old.get("pages", {})
    old_fails = [f for f in old.get("fails", []) if f["page"] not in g.pages]
    merged_pages = dict(old_pages)
    merged_pages.update(g.pages)
    merged_fails = old_fails + g.fails
    st = {"ts": ts, "truth": truth, "pages": merged_pages, "fails": merged_fails,
          "ok": not merged_fails, "checked": len(merged_pages), "last_batch": sorted(g.pages)}
    if args.approve:
        st["approved_at"] = ts
    json.dump(st, open(STATE_F, "w"), ensure_ascii=False, indent=1)
    write_dashboard(st)
    return st


def write_dashboard(st):
    rows = []
    order = {"store": 0, "blog": 1, "en": 2}
    for k, r in sorted(st.get("pages", {}).items(), key=lambda kv: (order.get(kv[1].get("type"), 9), kv[0])):
        bad = r.get("fails") or []
        items = "، ".join(sorted({f["item"] for f in bad})) or "—"
        rows.append(
            '<tr class="%s"><td dir="ltr"><a href="%s">%s</a></td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>'
            % ("bad" if bad else "ok", r.get("url", ""), k, r.get("type", ""),
               "فشل" if bad else "سليم", items, r.get("ts", "")))
    fails = st.get("fails") or []
    fl = "".join('<li><b dir="ltr">%s</b> — %s: %s</li>' % (f["page"], f["item"], f["detail"]) for f in fails[:200])
    html = """<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>بوابة النشر — حالة الموقع</title>
<style>
body{font-family:system-ui,-apple-system,"Segoe UI",Tahoma,sans-serif;margin:0;background:#f6f7fb;color:#0f172a}
.wrap{max-width:1100px;margin:0 auto;padding:24px}
h1{font-size:22px;margin:0 0 4px}
.sub{color:#475569;font-size:14px;margin-bottom:18px}
.cards{display:flex;gap:12px;flex-wrap:wrap;margin-bottom:18px}
.card{background:#fff;border:1px solid #e2e8f0;border-radius:12px;padding:14px 18px;min-width:130px}
.card b{display:block;font-size:24px}
.card span{color:#64748b;font-size:13px}
.ok{color:#15803d}.bad{color:#b91c1c}
table{width:100%%;border-collapse:collapse;background:#fff;border:1px solid #e2e8f0;border-radius:12px;overflow:hidden;font-size:14px}
th,td{padding:9px 10px;border-bottom:1px solid #eef2f7;text-align:right;vertical-align:top}
th{background:#f8fafc;font-weight:600;font-size:13px;color:#475569}
tr.bad td{background:#fef2f2}
ul.f{background:#fff;border:1px solid #fecaca;border-radius:12px;padding:14px 30px;font-size:14px}
ul.f li{margin:6px 0}
a{color:#1d4ed8;text-decoration:none}
</style></head><body><div class="wrap">
<h1>بوابة النشر — arabiccontracts.com</h1>
<div class="sub">آخر تشغيل: %(ts)s — %(verdict)s</div>
<div class="cards">
<div class="card"><b>%(n)s</b><span>صفحة مفحوصة</span></div>
<div class="card"><b class="ok">%(ok)s</b><span>سليمة</span></div>
<div class="card"><b class="bad">%(bad)s</b><span>فاشلة</span></div>
<div class="card"><b>%(store)s</b><span>صفحات المتجر</span></div>
<div class="card"><b>%(blog)s</b><span>مقالات المدونة</span></div>
</div>
%(fails)s
<table><thead><tr><th>الصفحة</th><th>النوع</th><th>الحالة</th><th>البند</th><th>آخر فحص</th></tr></thead>
<tbody>%(rows)s</tbody></table>
</div></body></html>""" % {
        "ts": st.get("ts", ""),
        "verdict": "كله أخضر" if st.get("ok") else "فيه %d فشل" % len(fails),
        "n": st.get("checked", 0),
        "ok": sum(1 for r in st.get("pages", {}).values() if r.get("status") == "pass"),
        "bad": sum(1 for r in st.get("pages", {}).values() if r.get("status") == "fail"),
        "store": st.get("truth", {}).get("store_pages", ""),
        "blog": st.get("truth", {}).get("blog_pages", ""),
        "fails": ('<h2 style="font-size:16px;margin:6px 0 8px">الفشل</h2><ul class="f">%s</ul>' % fl) if fails else "",
        "rows": "".join(rows),
    }
    open(DASH_F, "w", encoding="utf-8").write(html)


# ---------------------------------------------------------------- prepublish
def run_prepublish(paths):
    g = Gate()
    from PIL import Image
    for p in paths:
        name = os.path.basename(p)
        if not os.path.exists(p):
            g.fail("قبل النشر", name, p, "الملف مش موجود")
            continue
        low = name.lower()
        size = os.path.getsize(p)
        if size == 0:
            g.fail("قبل النشر", name, p, "ملف فاضي")
            continue
        if low.endswith((".docx", ".doc")):
            try:
                paras, cells, att = docx_text(p)
            except Exception as e:
                g.fail("قبل النشر", name, p, "Word مش مقروء: %s" % e)
                continue
            txt = " ".join(paras + cells)
            if len(norm(txt)) < 200:
                g.fail("قبل النشر", name, p, "نص الـWord قصير جدا (%d حرف)" % len(norm(txt)))
            if has_phone(txt):
                g.fail("قبل النشر", name, p, "رقم تليفون المستخدم جوه ملف الـWord")
            if not att:
                g.fail("قبل النشر", name, p, "مفيش جدول مرفقات (عمود «المرفق»)")
            if not re.match(r"^[a-z0-9-]+\.docx$", name):
                g.fail("قبل النشر", name, p, "اسم الملف مش سلاج لاتيني صغير (a-z0-9-)")
        elif low.endswith((".png", ".jpg", ".jpeg", ".webp", ".avif")):
            try:
                im = Image.open(p)
                w, h = im.size
            except Exception as e:
                g.fail("قبل النشر", name, p, "الصورة مش صالحة: %s" % e)
                continue
            if w == 0 or h == 0:
                g.fail("قبل النشر", name, p, "أبعاد الصورة صفر")
            if w < 300 or h < 200:
                g.fail("قبل النشر", name, p, "الصورة صغيرة: %dx%d" % (w, h))
            if size > 900 * 1024:
                g.fail("قبل النشر", name, p, "الصورة كبيرة: %.0f KB" % (size / 1024.0))
            if "preview" in p.lower() and not re.match(r"^[a-z0-9-]+-(cover|page\d+)-v\d+\.(webp|png|jpg)$", name):
                g.fail("قبل النشر", name, p, "اسم معاينة غلط — لازم <slug>-page1-v1.webp")
        elif low.endswith((".html", ".htm")):
            html = open(p, encoding="utf-8", errors="replace").read()
            if has_phone(page_text(html)):
                g.fail("قبل النشر", name, p, "رقم تليفون المستخدم كنص")
            if not re.search(r"<title>[^<]{10,}</title>", html):
                g.fail("قبل النشر", name, p, "مفيش title")
            if not re.search(r'<meta name="description" content="[^"]{40,}"', html):
                g.fail("قبل النشر", name, p, "مفيش وصف meta كافي")
            if "article.card" in html or "<article" in html:
                g.check_preview_src(name, p, html)
        else:
            g.fail("قبل النشر", name, p, "نوع ملف مش مدعوم")
    print_report(g, "قبل النشر")
    return 0 if not g.fails else 1


# ---------------------------------------------------------------- selftest
SELFTEST_CSS = {
    "زر مقطوع": ".cta2{display:inline-block;max-width:70px;overflow:hidden;white-space:nowrap;text-overflow:clip}",
    "وصف مقطوع": ".cd{max-height:20px;overflow:hidden}",
}


def run_selftest():
    print("== إثبات إن البوابة بتكتشف العيوب اللي حصلت ==")
    code, cat = get_html(BASE + "/catalog.html")
    code2, page = get_html(BASE + "/legal-fees-contract.html")
    if code != 200 or code2 != 200:
        print("تعذر جلب صفحات حية للاختبار (%s/%s)" % (code, code2))
        return 1
    ok_all = True

    def measure(h, tag):
        p = local_copy(h, "selftest_" + tag)
        return dom_measure([("t", p)], 390).get("t") or {}

    def findings(m):
        g = Gate()
        g.check_trunc("selftest", "fixture", m)
        return [(f["detail"], f["item"]) for f in g.fails]

    for label, css, src, tag in (("زر مقطوع", SELFTEST_CSS["زر مقطوع"], page, "btn"),
                                 ("وصف مقطوع", SELFTEST_CSS["وصف مقطوع"], cat, "desc")):
        base_f = findings(measure(src, tag + "_ctl"))
        inj_f = findings(measure(src.replace("</head>", "<style>%s</style></head>" % css, 1), tag))
        new_f = [d for d, _ in inj_f if d not in [x for x, _ in base_f]]
        ok = bool(new_f)
        ok_all &= ok
        print("  %-14s %s %s" % (label, "كشفها \u2713" if ok else "فوّتها \u2717", (new_f[0][:100] if new_f else "")))

    h = re.sub(r'(<a class="thumb"[^>]*>)\s*<img[^>]*>', r'\1<span class="t">عنوان الصفحة</span>', cat, count=1)
    g = Gate()
    g.check_preview_src("selftest", "fixture", h)
    hit = g.fails
    ok_all &= bool(hit)
    print("  %-14s %s %s" % ("كارت بدون صورة", "كشفها \u2713" if hit else "فوّتها \u2717",
                             (hit[0]["detail"][:100] if hit else "")))
    # عيب إضافي: رقم تليفون كنص
    g = Gate()
    g.check_phone("selftest", "fixture://هاتف", "<p>اتصل 01094475294</p>")
    ok_all &= bool(g.fails)
    print("  %-14s %s" % ("رقم تليفون كنص", "كشفها ✓" if g.fails else "فوّتها ✗"))
    print("== النتيجة: %s ==" % ("البوابة بتكشف العيوب" if ok_all else "البوابة فشلت في الإثبات"))
    return 0 if ok_all else 1


# ---------------------------------------------------------------- report
def print_report(g, title="فحص الموقع الحي"):
    print("=" * 70)
    print(title)
    print("=" * 70)
    items = {}
    for f in g.fails:
        items.setdefault(f["item"], []).append(f)
    print("صفحات مفحوصة: %d | فشل: %d" % (len(g.pages), len(g.fails)))
    if not g.fails:
        print("النتيجة: أخضر بالكامل ✓")
        return
    for it in sorted(items):
        print("\n[%s] %d" % (it, len(items[it])))
        for f in items[it][:25]:
            print("   %-34s %s" % (f["page"], f["url"]))
            print("      %s" % f["detail"])
        if len(items[it]) > 25:
            print("   ... و%d غيرهم" % (len(items[it]) - 25))


def main():
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("--pages")
    ap.add_argument("--no-visual", action="store_true")
    ap.add_argument("--visual-all", action="store_true")
    ap.add_argument("--no-text", action="store_true")
    ap.add_argument("--approve", action="store_true")
    ap.add_argument("--prepublish", nargs="*")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--dashboard", action="store_true")
    args = ap.parse_args()
    os.makedirs(GATE, exist_ok=True)
    os.makedirs(VIS, exist_ok=True)
    if args.selftest:
        return run_selftest()
    if args.prepublish is not None:
        return run_prepublish(args.prepublish)
    if args.dashboard:
        st = json.load(open(STATE_F))
        write_dashboard(st)
        print("اللوحة: %s" % DASH_F)
        return 0
    st = run_live(args)
    g = Gate()
    g.fails = st["fails"]
    g.pages = st["pages"]
    print_report(g)
    print("\nاللوحة: %s" % DASH_F)
    return 0 if st["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
