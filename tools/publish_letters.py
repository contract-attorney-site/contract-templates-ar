#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ينشر خطابات/إخطارات قصيرة (مش عقود): صفحة من نفس الهيكل بدون بوابة العقود ولا المانيفست."""
import json, re, subprocess, sys, glob, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
META = json.load(open(sys.argv[1], encoding="utf-8"))
CAT = "خطابات المقاولات"
MAN = os.path.join(ROOT, "tools", "contracts_manifest.json")
keep = open(MAN, encoding="utf-8").read()
for m in META:
    sl = m["slug"]
    body = sorted(glob.glob("/downloads/%s.body-*.html" % sl))[-1]
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "publish_contract.py"), "--slug", sl, "--body", body,
                        "--title", m["title"], "--category", CAT, "--no-push"], capture_output=True, text=True)
    open(MAN, "w", encoding="utf-8").write(keep)  # مش عقد: مفيش مانيفست
    if r.returncode: raise SystemExit("فشل %s: %s" % (sl, r.stdout[-300:] + r.stderr[-300:]))
    p = os.path.join(ROOT, sl + ".html"); s = open(p, encoding="utf-8").read()
    d = m["desc"]
    heads = [re.sub(r"<[^>]+>", "", h).strip() for h in re.findall(r"<h2[^>]*>(.*?)</h2>", body and open(body, encoding="utf-8").read(), re.S)]
    cover = "يشمل النموذج: " + "، ".join(heads) + "."
    s = re.sub(r'(<meta name="description" content=")[^"]*', lambda x: x.group(1) + d, s, count=1)
    s = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda x: x.group(1) + d, s, count=1)
    s = s.replace('"description": "%s — النص كامل على الصفحة، جاهز للنسخ والتعديل، وليس استشارة قانونية."' % m["title"], '"description": "%s"' % d)
    s = re.sub(r"(<summary>ما الذي يغطيه النموذج؟</summary><p>)[^<]*", lambda x: x.group(1) + cover, s)
    s = re.sub(r'("name": "ما الذي يغطيه النموذج؟", "acceptedAnswer": \{"@type": "Answer", "text": ")[^"]*', lambda x: x.group(1) + cover, s)
    open(p, "w", encoding="utf-8").write(s)
    print("ok", sl)
