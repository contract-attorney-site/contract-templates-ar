# -*- coding: utf-8 -*-
"""مسح إعلانات/نصوص ترويجية داخل حاوية نص العقد — قراءة فقط، بلا تعديل."""
import os, re, json, html, urllib.request, concurrent.futures as cf

OUT = "/downloads/site-preview/ads_scan.jsonl"
BASE = "https://arabiccontracts.com"
BLOCKS = {
    "promo_b7_dl2": r'class="b7-dl2"',
    "sticky_dl": r'id="dlsticky"',
    "sticky_bar": r'class="sticky-bar"',
    "lightbox": r'class="lightbox"',
    "share": r'class="share wrap"',
    "ad_slot": r'class="ad-slot"',
    "adsense_ins": r'class="adsbygoogle"',
    "adsense_push": r'adsbygoogle=window\.adsbygoogle',
}
CLAUSE = re.compile(r'(?:^|\s)(?:البند|المادة)\s|[\u0660-\u0669]+-[\u0660-\u0669]+')


def get(url, timeout=15):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 scan"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "ignore")


def txt(s):
    return html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s))).strip()


def work(url):
    rec = dict(url=url, has_container=False, blocks=[], contract_words=0, chrome_words=0,
               clause_markers=0, mid_chrome=False, status=0)
    try:
        t = get(url)
        rec["status"] = 200
    except Exception as e:
        rec["err"] = str(e)[:60]
        return rec
    m = re.search(r'id="contract-fulltext"(.*?)<footer', t, re.S)
    if not m:
        return rec
    rec["has_container"] = True
    b = m.group(1)
    pos = {}
    for name, pat in BLOCKS.items():
        p = [mm.start() for mm in re.finditer(pat, b)]
        if p:
            rec["blocks"].append(name)
            pos[name] = p
    cut = min(min(v) for v in pos.values()) if pos else len(b)
    contract_html, chrome_html = b[:cut], b[cut:]
    rec["contract_words"] = len(txt(contract_html).split())
    rec["chrome_words"] = len(txt(chrome_html).split())
    rec["clause_markers"] = len(CLAUSE.findall(txt(contract_html)))
    # هل فيه بلوك إعلاني/ترويجي قبل آخر بند؟
    last_clause = max([mm.start() for mm in CLAUSE.finditer(b)] or [0])
    rec["mid_chrome"] = any(min(v) < last_clause for v in pos.values())
    rec["tail_classes"] = re.findall(r'<div class="([^"]+)"', b)[-6:]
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
            if i % 200 == 0:
                f.flush(); print(i, flush=True)
    print("خلص", flush=True)


main()
