#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""استبدال جسم صفحة منشورة بنسخة معاد تقطيعها (نفس المسار بالظبط، بدون تغيير العدد).
كل استبدال مؤكَّد؛ أي فشل = توقف بكود غير صفري (قاعدة المالك ١)."""
import re, sys, glob, os, html
SRC = sys.argv[1]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
changed = []; errs = []
for f in sorted(glob.glob(os.path.join(SRC, "*.html"))):
    slug = os.path.basename(f)[:-5]
    tgt = os.path.join(ROOT, slug + ".html")
    if not os.path.exists(tgt):
        errs.append((slug, "الصفحة غير موجودة")); continue
    src = open(f, encoding="utf-8").read()
    m = re.search(r'<div class="paper">(.*?)</div>\s*<aside class="tips">(.*?)</aside>', src, re.S)
    if not m:
        errs.append((slug, "لا يوجد paper/tips")); continue
    paper, tips = m.group(1), m.group(2)
    paper2, k = re.subn(r'<p><strong>(البند [^<]*?)</strong>\s*', lambda x: '<h3>%s</h3><p>' % x.group(1), paper)
    if k < 5 and len(re.sub(r"<[^>]+>", "", paper2)) < 900:
        errs.append((slug, "بنود %d ونص قصير" % k)); continue
    li = re.findall(r"<li>(.*?)</li>", tips, re.S)
    body = paper2 + '<div class="fill-tips"><p><strong>إرشادات التعبئة</strong></p><ul>' + "".join("<li>%s</li>" % x for x in li) + "</ul></div>"
    s = open(tgt, encoding="utf-8").read()
    i = s.find('<div id="contract-fulltext" dir="rtl">')
    j = s.find('<div class="b7-dl2"', i)
    if i < 0 or j < i:
        errs.append((slug, "مفيش حاوية النص")); continue
    new = s[:i] + '<div id="contract-fulltext" dir="rtl">\n' + body + '</div>\n' + s[j:]
    h2s = [re.sub(r"<[^>]+>", "", x).strip() for x in re.findall(r"<h2[^>]*>(.*?)</h2>", body, re.S)]
    cover = "يشمل النموذج: " + "، ".join(h2s) + "."
    new, c1 = re.subn(r"(<summary>ما الذي يغطيه النموذج\?</summary><p>)[^<]*", lambda x: x.group(1) + cover, new)
    new, c2 = re.subn(r'("name": "ما الذي يغطيه النموذج؟", "acceptedAnswer": \{"@type": "Answer", "text": ")[^"]*', lambda x: x.group(1) + cover.replace('"', "'"), new)
    if new == s:
        errs.append((slug, "لا تغيير")); continue
    open(tgt, "w", encoding="utf-8").write(new); changed.append((slug, k, c1, c2))
print("استُبدل", len(changed), "صفحة؛ أخطاء", len(errs))
for e in errs: print(" ✗", e)
sys.exit(1 if errs else 0)
