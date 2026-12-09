# -*- coding: utf-8 -*-
"""فحص متوازن للحاوية: هل الإعلان/النص الترويجي جوه #contract-fulltext ولا برّاها؟"""
import os, re, json, urllib.request, concurrent.futures as cf
from html.parser import HTMLParser

OUT = "/downloads/site-preview/ads_balanced.jsonl"
VOID = {"br", "img", "meta", "link", "input", "hr", "source", "area", "base", "col", "embed", "param", "track", "wbr"}


class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.depth = 0
        self.start_depth = None
        self.inside = False
        self.done = False
        self.inner = []
        self.flags = set()
        self.text_len = 0
        self.after_close = 0  # عدد العناصر بعد إغلاق الحاوية داخل نفس المستوى

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in VOID:
            if self.inside:
                self.inner.append("<%s>" % tag)
                if tag == "ins" and "adsbygoogle" in (a.get("class") or ""):
                    self.flags.add("adsense_ins")
            return
        self.depth += 1
        if not self.inside and not self.done and a.get("id") == "contract-fulltext":
            self.inside = True
            self.start_depth = self.depth
            return
        if self.inside:
            cls = a.get("class") or ""
            if "adsbygoogle" in cls:
                self.flags.add("adsense_ins")
            if "ad-slot" in cls:
                self.flags.add("ad_slot")
            if "b7-dl2" in cls:
                self.flags.add("promo_b7_dl2")
            if "share" in cls.split():
                self.flags.add("share")
            if a.get("id") == "dlsticky":
                self.flags.add("sticky_dl")
            self.inner.append("<%s class='%s'>" % (tag, cls))

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if self.inside and self.depth == self.start_depth and tag == "div":
            self.inside = False
            self.done = True
        self.depth = max(0, self.depth - 1)

    def handle_data(self, data):
        if self.inside:
            self.inner.append(data)
            s = data.strip()
            if s:
                self.text_len += len(s.split())


def get(url, timeout=15):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 balanced"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "ignore")


def work(url):
    rec = dict(url=url, has_container=False, flags=[], words=0, ads_inside=False,
               ad_outside_only=False, promo_words_inside=0, clause_markers=0, status=0)
    try:
        t = get(url); rec["status"] = 200
    except Exception as e:
        rec["err"] = str(e)[:60]; return rec
    p = P()
    try:
        p.feed(t)
    except Exception as e:
        rec["err"] = "parse:" + str(e)[:40]; return rec
    rec["has_container"] = p.done or p.start_depth is not None
    rec["flags"] = sorted(p.flags)
    rec["words"] = p.text_len
    inner = "".join(p.inner)
    rec["ads_inside"] = ("adsense_ins" in p.flags) or ("ad_slot" in p.flags)
    rec["ad_outside_only"] = ("adsbygoogle" in t) and not rec["ads_inside"]
    rec["promo_words_inside"] = 1 if "مجانًا — بدون حساب" in inner else 0
    rec["clause_markers"] = len(re.findall(r'[\u0660-\u0669]+-[\u0660-\u0669]+', inner))
    rec["promo_sample"] = re.sub(r'\s+', ' ', inner[max(0, inner.find("مجانًا — بدون حساب") - 120):inner.find("مجانًا — بدون حساب") + 160]) if rec["promo_words_inside"] else ""
    return rec


def main():
    done = set()
    if os.path.exists(OUT):
        for line in open(OUT, encoding="utf-8"):
            try: done.add(json.loads(line)["url"])
            except Exception: pass
    urls = [json.loads(l)["url"] for l in open("/downloads/site-preview/census.jsonl", encoding="utf-8")]
    urls = [u for u in urls if u not in done]
    print("مطلوب", len(urls), flush=True)
    with open(OUT, "a", encoding="utf-8") as f, cf.ThreadPoolExecutor(32) as ex:
        for i, r in enumerate(ex.map(work, urls), 1):
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
            if i % 300 == 0:
                f.flush(); print(i, flush=True)
    print("خلص", flush=True)


main()
