#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
fix-long-titles — يشيل «| محامي عقود» من عنوان الصفحة لو العنوان أطول من ٦٥ حرفًا.

قرار ١٧ ديسمبر ٢٠٢٦: البوابة (tools/live-gate.mjs) بترفض أي عنوان أطول من ٦٥
حرفًا. عناوين مكتبة المواد القانونية كلها بتخلص بـ« | محامي عقود» وبتعدّي الحد،
فالقرار: الخاتمة تتشال من العنوان الطويل بس، وتفضل في العنوان القصير.

القواعد:
  - بيتغيّر محتوى <title> فقط. مفيش أي تغيير في نص المادة ولا في الوصف ولا في og:title.
  - لو العنوان ٦٥ حرفًا أو أقل: مايتلمسش.
  - لو أطول من ٦٥ ومفيهوش «محامي عقود»: مايتلمسش (بيتطبع في التقرير كحالة يدوية).

الاستخدام:
  python3 tools/fix-long-titles.py [--dry-run]

كود الخروج: 0 دايمًا (التقرير هو المخرج).
"""
import os
import re
import sys

SUFFIX = re.compile(r"\s*[|—–-]\s*محامي\s*عقود\s*$")
RE_TITLE = re.compile(r"(<title[^>]*>)(.*?)(</title>)", re.S | re.I)
MAX = 65


def pages(root="."):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in (".git", "node_modules", "_site", "gen", "__pycache__")]
        for name in filenames:
            if name.lower().endswith((".html", ".htm")):
                yield os.path.join(dirpath, name)


def main():
    dry = "--dry-run" in sys.argv
    changed = 0
    still_long = []
    for path in pages():
        try:
            raw = open(path, encoding="utf-8", errors="surrogateescape").read()
        except OSError:
            continue
        m = RE_TITLE.search(raw)
        if not m:
            continue
        title = m.group(2)
        if len(title) <= MAX:
            continue
        new = SUFFIX.sub("", title).strip()
        if new == title.strip():
            still_long.append((path, len(title)))
            continue
        if len(new) < 15:
            still_long.append((path, len(title)))
            continue
        raw = raw[: m.start(2)] + new + raw[m.end(2) :]
        if not dry:
            open(path, "w", encoding="utf-8", errors="surrogateescape").write(raw)
        changed += 1

    print(f"عناوين اتقصّرت: {changed}")
    print(f"عناوين لسه طويلة ومفيهاش الخاتمة: {len(still_long)}")
    for p, n in still_long[:20]:
        print(f"  {n}  {p}")


if __name__ == "__main__":
    main()
