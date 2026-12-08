#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""خطابات المقاولات: روابط بين الخطابات والصفحات القديمة وعقود المقاولة (بلوك مستقل #letters-related، idempotent)."""
import json, re, sys
META = json.load(open(sys.argv[1], encoding="utf-8")); T = {m["slug"]: m["title"] for m in META}
OLD = {"contractor-delay-notice": ["lateness-notice"], "contractor-claim-letter": ["progress-payment-request"],
       "interim-payment-application-letter": ["progress-payment-request"], "construction-defect-notice": ["defect-liability-notice"],
       "contractor-breach-warning": ["breach-notice"]}
CONTRACTS = ["contracting-contract", "subcontracting-contract", "construction-supervision-contract", "engineering-consultancy-contract"]
def title(s):
    h = re.search(r"<h1[^>]*>(.*?)</h1>", open(s + ".html", encoding="utf-8").read(), re.S); return re.sub(r"<[^>]+>", "", h.group(1)).strip()
links = {}
for m in META:
    sl = m["slug"]
    ls = list(m.get("rel", [])) + OLD.get(sl, []) + ["contracting-contract"]
    ls += ["construction-supervision-contract"] if sl in ("works-suspension-notice", "site-handover-notice", "material-approval-request") else ["subcontracting-contract"]
    links[sl] = list(dict.fromkeys(ls))
rev = {}
for sl, ls in links.items():
    for t in ls:
        if t not in T: rev.setdefault(t, []).append(sl)
for t in rev: rev[t] = rev[t][:4]
for t in CONTRACTS:
    rev.setdefault(t, [])
    for sl in ("contractor-delay-notice", "contractor-claim-letter", "variation-notice-letter", "contractor-breach-warning", "works-suspension-notice"):
        if len(rev[t]) < 4 and sl not in rev[t]: rev[t].append(sl)
links.update(rev)
CSS = '<style id="letters-css">#letters-related,#letters-related *{color:#12263A!important}#letters-related{max-width:56rem;margin:30px auto 10px;padding:0 16px}#letters-related h2{font-size:1.15rem;margin:0 0 12px}#letters-related ul{list-style:none;padding:0;margin:0;display:grid;gap:10px}#letters-related a{display:block;padding:12px 14px;background:#fff!important;border:1px solid #E4E0D6;border-radius:10px;text-decoration:none;font-weight:700;font-size:15px;line-height:1.5}</style>'
n = 0
for sl, ls in links.items():
    p = sl + ".html"; s = open(p, encoding="utf-8").read()
    s = re.sub(r"<!--letters-related:start-->.*?<!--letters-related:end-->", "", s, flags=re.S)
    lis = "".join('<li><a href="%s.html" style="color:#12263A!important;background:#fff!important">%s</a></li>' % (t, T.get(t) or title(t)) for t in ls)
    head = "خطابات وإخطارات المقاولات ذات الصلة" if sl not in T else "نماذج وعقود ذات صلة"
    blk = '<!--letters-related:start-->%s<section id="letters-related" aria-labelledby="letters-h"><h2 id="letters-h">%s</h2><ul>%s</ul></section><!--letters-related:end-->' % (CSS, head, lis)
    i = s.find("<footer"); assert i > 0, p
    s = s[:i] + blk + "\n" + s[i:]; open(p, "w", encoding="utf-8").write(s); n += 1
print("pages", n, {k: len(v) for k, v in links.items()})
