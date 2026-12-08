#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يشيل وعود ملف Word من العناوين والأوصاف (ميتا + og + twitter + سكيما) في كل صفحات الموقع.
    python3 tools/strip_word_promises.py [--check]"""
import glob, re, sys, collections

NEW = "النص الكامل للعقد على الصفحة، قابل للتعديل على بياناتك"
RULES = [
    (r"نموذج جاهز للتعديل بصيغة Word،?\s*يشمل:", NEW + ". يشمل:"),
    (r"نموذج Word قابل للتعديل،?\s*يشمل:?", NEW + ". يشمل:"),
    (r"نموذج جاهز للتعديل بصيغة Word", NEW),
    (r"نموذج Word قابل للتعديل", NEW),
    (r"\s*وملف Word للتحميل مجانًا\.?", ""),
    (r"\s*تحميل مجاني بدون حساب\.?", ""),
    (r"\s*تحميل مجاني\.?", ""),
    (r"\s*بصيغة Word", ""),
    (r"\s*ملف Word", ""),
    (r"\s*Word\b", ""),
]
CLEAN = [
    (r"(قابلة للتعديل)\s+\1", r"\1"),
    (r"(النص كامل على الصفحة)\s+و?\1", r"\1"),
    (r"\s{2,}", " "), (r"\s+([.،:])", r"\1"), (r"،\s*،", "،"), (r"\.\s*\.", "."),
    (r"\s+و\s+و", " و"), (r"^[\s.،]+", ""), (r"\s+$", ""),
]
TITLE_RULES = [(r"\s+Word\b", ""), (r"\bWord\s+", ""), (r"\s{2,}", " "), (r"\s+:", ":"), (r"\s+\|", " |")]

def fix_desc(s):
    for pat, rep in RULES:
        s = re.sub(pat, rep, s)
    for pat, rep in CLEAN:
        s = re.sub(pat, rep, s)
    return s.strip()

def fix_title(s):
    for pat, rep in TITLE_RULES:
        s = re.sub(pat, rep, s)
    return s.strip()

def main():
    check = "--check" in sys.argv
    files = [f for f in glob.glob("**/*.html", recursive=True) if not f.startswith("en/")]
    changed, stats = 0, collections.Counter()
    for f in files:
        s = open(f, encoding="utf-8").read()
        o = s
        # العناوين
        def t(m):
            new = fix_title(m.group(1))
            if new != m.group(1): stats["عناوين"] += 1
            return "<title>%s</title>" % new
        s = re.sub(r"<title>(.*?)</title>", t, s, flags=re.S)
        # الأوصاف في الميتا وog وtwitter
        for attr in ("name=\"description\"", "property=\"og:description\"", "name=\"twitter:description\"",
                     "property=\"og:title\"", "name=\"twitter:title\""):
            def d(m, a=attr):
                new = fix_desc(m.group(1)) if "description" in a else fix_title(m.group(1))
                if new != m.group(1): stats[a] += 1
                return "%s content=\"%s\"" % (a, new)
            s = re.sub(re.escape(attr) + r' content="([^"]*)"', d, s)
        # نصوص السكيما
        def j(m):
            val = m.group(2)
            new = fix_desc(val)
            if new != val: stats["سكيما"] += 1
            return '"%s": "%s"' % (m.group(1), new)
        s = re.sub(r'"(name|description)": "([^"]*)"', j, s)
        if s != o:
            changed += 1
            if not check:
                open(f, "w", encoding="utf-8").write(s)
    print("ملفات اتغيّرت: %d" % changed)
    for k, v in stats.most_common(): print("  %-24s %d" % (k, v))
    left = collections.Counter()
    for f in files:
        s = open(f, encoding="utf-8").read()
        for pat in ("بصيغة Word", "تحميل مجاني", "نموذج Word"):
            n = s.count(pat)
            if n: left[pat] += n
    print("باقي في الملفات:", dict(left) or "صفر")

if __name__ == "__main__":
    main()
