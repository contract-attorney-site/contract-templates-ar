"""تعداد صفحات العقود: الحاوية + ملفات /files/ + عدد البنود. يكمل من حيث انتهى."""
import os, re, json, sys, html, urllib.request, concurrent.futures as cf

OUT = "/downloads/site-preview/census.jsonl"
BASE = "https://arabiccontracts.com"
ORD = r'[\u0621-\u064A]+'
NUM = r'[\u0621-\u064A0-9\u0660-\u0669\u06F0-\u06F9]+'


def get(url, timeout=12):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 census"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read().decode("utf-8", "ignore")


def facts(url, status, t):
    m = re.search(r'id="contract-fulltext"(.*?)<footer', t, re.S)
    body = m.group(1) if m else ""
    txt = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', body))).strip()
    refs = set(re.findall(r'البند\s+' + NUM, txt))
    return dict(url=url, status=status, container=bool(m), words=len(txt.split()),
                refs=len(refs), files=len(set(re.findall(r'href="(/files/[^"?]+)', t))),
                title=(re.search(r'<title[^>]*>(.*?)</title>', t, re.S).group(1).strip() if '<title' in t else ''))


def main():
    done = set()
    if os.path.exists(OUT):
        for line in open(OUT, encoding="utf-8"):
            try: done.add(json.loads(line)["url"])
            except Exception: pass
    sm = get(BASE + "/sitemap.xml")[1]
    urls = [u for u in re.findall(r'<loc>(.*?)</loc>', sm) if u.endswith(".html")]
    urls = [u for u in urls if "/en/" not in u and not re.search(r'/(explained|clauses)/', u)]
    todo = [u for u in urls if u not in done]
    print(f"إجمالي {len(urls)} · مطلوب {len(todo)} · منجز {len(done)}", flush=True)

    def work(u):
        try:
            st, t = get(u)
            return facts(u, st, t)
        except Exception as e:
            return dict(url=u, status=0, container=False, words=0, refs=0, files=0, title="", err=str(e)[:60])

    n = 0
    with open(OUT, "a", encoding="utf-8") as f, cf.ThreadPoolExecutor(32) as ex:
        for r in ex.map(work, todo):
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
            n += 1
            if n % 100 == 0:
                f.flush(); print(n, flush=True)
    print("خلص", n, flush=True)


main()
