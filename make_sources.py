# -*- coding: utf-8 -*-
"""يبني sources.md من صناديق الأساس القانوني في ملفات المحتوى.

كل رقم مادة في أي صفحة يقابله اقتباس من النص الرسمي ومصدره الرسمي هنا.
"""
import json, os, re, importlib, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

Q = {}
qp = "/tmp/quotes.json"
if os.path.exists(qp):
    Q = json.load(open(qp, encoding="utf-8"))

LAWS = {
    "EGCC": ("القانون المدني المصري — القانون ١٣١ لسنة ١٩٤٨",
             "https://portal.eta.gov.eg/sites/default/files/2024-10/law-131-1948.pdf"),
    "EGARB": ("قانون التحكيم في المواد المدنية والتجارية — القانون ٢٧ لسنة ١٩٩٤",
              "https://crcica.org/wp-content/uploads/text/ArbitrationRefrenceLaw271994update2021AR.pdf"),
    "EGLAB": ("قانون العمل المصري — القانون ١٤ لسنة ٢٠٢٥",
              "https://portal.eta.gov.eg/sites/default/files/2026-03/law.no%5F.14.of%5F.2025.pdf"),
    "EGIP": ("قانون حماية حقوق الملكية الفكرية — القانون ٨٢ لسنة ٢٠٠٢",
             "https://fahmqanon.com/laws/82-2002/149"),
    "SACTL": ("نظام المعاملات المدنية السعودي — المرسوم الملكي م/١٩١",
              "https://laws.boe.gov.sa/BoeLaws/Laws/LawDetails/655fdb42-8c96-422b-b8c4-b04f0095c94c/1"),
    "SAARB": ("نظام التحكيم السعودي — المرسوم الملكي م/٣٤",
              "https://laws.boe.gov.sa/BoeLaws/Laws/LawDetails/5535039e-13da-43f6-8f53-a9a700f26485/1"),
    "SALAB": ("نظام العمل السعودي — المرسوم الملكي م/٥١",
              "https://laws.boe.gov.sa/BoeLaws/Laws/LawDetails/08381293-6388-48e2-8ad2-a9a700f2aa94/1"),
    "SAIP": ("نظام حماية حقوق المؤلف السعودي — أم القرى العدد ٥١٤٤ في ٢٥/٨/١٤٤٧هـ",
             "https://ar.wikisource.org/wiki/نظام_حماية_حقوق_المؤلف_بالمملكة_العربية_السعودية_(2026)"),
}


def box_key(s):
    if "المعاملات المدنية" in s:
        return "SACTL"
    if "التحكيم" in s and ("٢٧" in s or "27" in s or "1994" in s):
        return "EGARB"
    if "التحكيم" in s:
        return "SAARB"
    if "الملكية الفكرية" in s:
        return "EGIP"
    if "حقوق المؤلف" in s:
        return "SAIP"
    if "العمل" in s and ("١٤" in s or "14" in s or "2025" in s):
        return "EGLAB"
    if "العمل" in s:
        return "SALAB"
    if "المدني" in s:
        return "EGCC"
    return "?"


def lab_key(lab, statute):
    if "نظام التحكيم" in lab:
        return "SAARB"
    if "قانون التحكيم" in lab:
        return "EGARB"
    if "نظام العمل" in lab:
        return "SALAB"
    if "قانون العمل" in lab:
        return "EGLAB"
    if "المعاملات المدنية" in lab:
        return "SACTL"
    if "حقوق المؤلف" in lab:
        return "SAIP"
    if "الملكية الفكرية" in lab:
        return "EGIP"
    if "المدني" in lab:
        return "EGCC"
    return box_key(statute)


def walk(o, acc):
    if isinstance(o, dict):
        if "law" in o and isinstance(o["law"], dict):
            for k in ("eg", "sa"):
                if k in o["law"]:
                    acc.append(o["law"][k])
        for v in o.values():
            walk(v, acc)
    elif isinstance(o, list):
        for v in o:
            walk(v, acc)


def main():
    import glob
    names = sorted(os.path.basename(p)[:-3] for p in glob.glob(os.path.join(ROOT, "clauses_*.py")))
    names += sorted(os.path.basename(p)[:-3] for p in glob.glob(os.path.join(ROOT, "explained*.py")))
    mods = [importlib.import_module(m) for m in names]
    boxes = []
    for m in mods:
        for n, v in vars(m).items():
            if isinstance(v, (dict, list)) and not n.startswith("__"):
                walk(v, boxes)
    entries, missing = {}, []
    for b in boxes:
        st = b.get("statute", "")
        for it in b.get("items", []):
            lab = it[0]
            quote = (it[2] if len(it) > 2 else "").strip()
            k = lab_key(lab, st)
            if not quote:
                for n in re.findall(r"\d+", lab):
                    quote = Q.get("%s:%s" % (k, n), "")
                    if quote:
                        break
            if not quote:
                missing.append((k, lab))
                continue
            entries.setdefault(k, {}).setdefault(lab, quote)
    out = ["# المصادر الرسمية — بنك البنود وشروح العقود", "",
           "لكل رقم مادة في أي صفحة من هذا الملف اقتباس من النص الرسمي، ومصدره الرسمي، في هذا الملف.", ""]
    for k in ("EGCC", "EGARB", "EGLAB", "EGIP", "SACTL", "SAARB", "SALAB", "SAIP"):
        if k not in entries:
            continue
        name, url = LAWS[k]
        out += ["## %s" % name, "المصدر الرسمي: %s" % url, ""]
        for lab in sorted(entries[k]):
            out += ["**%s**" % lab, "«%s»" % entries[k][lab], ""]
    open(os.path.join(ROOT, "sources.md"), "w", encoding="utf-8").write("\n".join(out))
    print("sources.md: laws=%d articles=%d missing=%d" % (
        len(entries), sum(len(v) for v in entries.values()), len(missing)))
    for m in missing:
        print("  MISSING", m[0], m[1])


if __name__ == "__main__":
    main()
