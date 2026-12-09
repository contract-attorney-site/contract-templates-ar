# -*- coding: utf-8 -*-
"""يطبع بنود عقد من النسخة المحلية: العنوان + النص مختصرًا."""
import re, sys, html

def clauses(f):
    t = open(f, encoding="utf-8", errors="ignore").read()
    m = re.search(r'id="contract-fulltext"(.*?)<footer', t, re.S)
    if m:  # اقطع عند أول بلوك كروم بعد نص العقد
        b0 = m.group(1)
        cut = min([p for p in [b0.find('class="b7-dl2"'), b0.find('id="dlsticky"'), b0.find('class="ad-slot"'), b0.find('class="share wrap"'), b0.find('class="sticky-bar"')] if p > 0] or [len(b0)])
        m = re.match(r'(.*)', b0[:cut], re.S)
    b = m.group(1) if m else ""
    # قسّم على العناوين h2/h3
    parts = re.split(r'(<h[23][^>]*>.*?</h[23]>)', b, flags=re.S)
    out, cur = [], None
    for p in parts:
        if re.match(r'<h[23]', p):
            if cur: out.append(cur)
            cur = [html.unescape(re.sub(r'<[^>]+>', '', p)).strip(), ""]
        elif cur is not None:
            cur[1] += " " + html.unescape(re.sub(r'<[^>]+>', ' ', p))
    if cur: out.append(cur)
    return [(h, re.sub(r'\s+', ' ', x).strip()) for h, x in out]

if __name__ == "__main__":
    lim = int(sys.argv[1])
    for f in sys.argv[2:]:
        print("#" * 20, f)
        for h, x in clauses(f):
            print(f"[{h}] {x[:lim]}")
