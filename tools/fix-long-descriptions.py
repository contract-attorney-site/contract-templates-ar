#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
fix-long-descriptions — يقصّر وصف الميتا الأطول من ١٧٠ حرفًا لـ١٦٠ أو أقل.

قرار ١٧ ديسمبر ٢٠٢٦: البوابة (tools/live-gate.mjs) بترفض أي وصف أطول من ١٧٠
حرفًا. القاعدة: اختصار بس، من غير أي كلام جديد — القطع عند آخر علامة وقف
(. ، ؛ ؟ ! …) بين ١٢٠ و١٦٠ حرفًا، ولو مفيش، عند آخر مسافة.

  - بيتغيّر محتوى <meta name="description"> فقط. مفيش لمس لأي نص في الصفحة.
  - الأوصاف ١٧٠ حرفًا أو أقل ما بتتلمسش.
  - اللي مفيش فيه حد قطع نظيف بيتسجل في التقرير وبيتساب زي ما هو.

الاستخدام:
  python3 tools/fix-long-descriptions.py [--dry-run]
"""
import os
import re
import sys

RE = re.compile(r'(<meta\s+name=["\']description["\']\s+content=["\'])(.*?)(["\'])', re.S | re.I)
MAX = 170          # البوابة بترفض الأطول من كده
TARGET = 160       # الهدف
MIN_KEEP = 110
BOUNDARY = ".،؛؟!…"


def pages(root="."):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in (".git", "node_modules", "_site", "gen", "__pycache__")]
        for name in filenames:
            if name.lower().endswith((".html", ".htm")):
                yield os.path.join(dirpath, name)


def shorten(text):
    t = text.rstrip()
    if len(t) <= MAX:
        return t
    for i in range(min(TARGET, len(t) - 1), MIN_KEEP - 1, -1):
        if t[i] in BOUNDARY:
            return t[: i + 1].strip()
    for i in range(min(TARGET, len(t) - 1), MIN_KEEP - 1, -1):
        if t[i] == " ":
            return t[:i].strip()
    return None


def main():
    dry = "--dry-run" in sys.argv
    changed = 0
    skipped = []
    for path in pages():
        try:
            raw = open(path, encoding="utf-8", errors="surrogateescape").read()
        except OSError:
            continue
        m = RE.search(raw)
        if not m:
            continue
        old = m.group(2)
        if len(old) <= MAX:
            continue
        new = shorten(old)
        if not new or len(new) < 60:
            skipped.append((len(old), path))
            continue
        if not dry:
            raw = raw[: m.start(2)] + new + raw[m.end(2) :]
            open(path, "w", encoding="utf-8", errors="surrogateescape").write(raw)
        changed += 1
        if changed <= 6:
            print(f"{len(old)} → {len(new)}  {path}")

    print(f"أوصاف اتقصّرت: {changed}")
    print(f"أوصاف طويلة مفيش فيها حد قطع نظيف (اتسابت): {len(skipped)}")
    for n, p in skipped[:15]:
        print(f"  {n}  {p}")


if __name__ == "__main__":
    main()
