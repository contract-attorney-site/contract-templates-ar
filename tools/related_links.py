#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بيبني بلوك «عقود ذات صلة» (٣ عقود لكل صفحة) ويضمن إن كل عقد متشاور من عقدين على الأقل.

    python3 tools/related_links.py            # يكتب البلوكات في كل صفحات المانيفست
    python3 tools/related_links.py --check    # يتحقق بس من غير كتابة
"""
import argparse, json, math, os, re, sys, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(ROOT, "tools", "contracts_manifest.json")
START, END = "<!--related-contracts:start-->", "<!--related-contracts:end-->"
FAMILIES = {
 "توظيف وعمل": "fixed-term-employment fixed-term-employment-contract-egypt temporary-employment part-time-employment employee-secondment domestic-worker-recruitment manpower-recruitment manpower-supply sales-rep-commission private-tutoring resignation-acceptance",
 "إيجار عقاري": "office-lease vacant-land-lease chalet-lease villa-lease food-truck-lease furniture-lease stable-unit-lease shelf-space-lease billboard-roof-lease event-supplies-lease yacht-charter lease-to-own",
 "إدارة وتشغيل": "restaurant-management residential-complex-management elevator-maintenance cafe-management gym-management nursery-management medical-lab-management farm-management hotel-management company-management building-management e-store-management institutional-catering home-care security-guarding-services",
 "تقنية وبيانات": "it-services software-development cybersecurity cloud-hosting cloud-security-addendum software-license software-testing-services data-migration-services data-processing-agreement technical-support bpo-services project-management-services service-level-agreement document-archiving-services technical-changes-disclaimer",
 "خدمات مهنية": "tax-advisory cleaning-services internal-audit-services compliance-governance direct-marketing-services digital-campaign-management content-writing-translation graphic-design-branding photo-video website-design-development content-licence training-development event-management government-transactions travel-agency car-workshop",
 "مقاولات وعقار": "fitout-contract real-estate-brokerage real-estate-valuation construction-works architectural-design interior-design real-estate-development solar-epc real-estate-partnership",
 "بيع وتوريد": "used-car-sale toll-manufacturing goods-supply catering-supply installment-sale business-sale food-truck-sale share-sale security-systems-supply approved-supplier sponsorship",
 "شركات واستثمار": "investment-contract joint-venture seed-round-agreement safe-agreement angel-investor term-sheet founders-agreement shareholders-agreement company-incorporation murabaha interest-free-loan personal-guarantee debt-acknowledgment",
 "خطابات وإفصاح": "breach-notice mutual-termination overdue-payment-notice influencer-disclosure franchise-disclosure distribution-agreement settlement-release delay-compensation",
 "نقل ولوجستيات": "school-transport freight-logistics customs-clearance delivery-rider transport-vehicle-lease warehousing warehouse-lease",
}

STOP = {"نموذج", "عقد", "اتفاقيه", "بين", "في", "على", "من", "الي", "او", "و", "ل", "ب"}


def norm(s):
    s = re.sub(r"[\u064B-\u0652\u0670]", "", s)
    s = re.sub(r"[أإآٱ]", "ا", s).replace("ى", "ي").replace("ة", "ه").replace("ؤ", "و").replace("ئ", "ي")
    s = re.sub(r"[^\w\s]", " ", s)
    toks = []
    for t in s.split():
        t = t.strip("_")
        if t.startswith("ال") and len(t) > 3:
            t = t[2:]
        if len(t) > 1 and t not in STOP:
            toks.append(t)
    return toks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    man = json.load(open(MANIFEST, encoding="utf-8"))
    slugs = list(man)
    toks = {s: set(norm(man[s]["title"])) for s in slugs}
    df = collections.Counter(t for s in slugs for t in toks[s])
    N = len(slugs)
    idf = {t: math.log(1 + N / df[t]) for t in df}

    def match(t, others):
        best = 0.0
        for o in others:
            if o == t:
                return 1.0
            if len(t) >= 4 and len(o) >= 4 and (t.startswith(o[:4]) or o.startswith(t[:4])):
                best = max(best, 0.7)
        return best

    def sim(a, b):
        if a == b:
            return -1
        num = sum(idf[t] * w for t in toks[a] for w in [match(t, toks[b])] if w)
        if not num:
            return 0.0
        den = 0.5 * (sum(idf[t] for t in toks[a]) + sum(idf[t] for t in toks[b]))
        return num / den if den else 0.0

    S = {(a, b): sim(a, b) for a in slugs for b in slugs}

    def inbound():
        c = collections.Counter()
        for a in slugs:
            for b in links[a]:
                c[b] += 1
        return c

    # مجموعات موضوعية معتمدة على الموضوع، وكل صفحة بتشاور الـ٣ اللي بعدها في حلقة المجموعة
    fam = {s: f for f, members in FAMILIES.items() for s in members.split()}
    missing = [s for s in slugs if s not in fam]
    for s in missing:
        fam[s] = max(FAMILIES, key=lambda f: sum(S[(s, o)] for o in FAMILIES[f].split() if o in man) / max(1, len([o for o in FAMILIES[f].split() if o in man])))
        print("صفحة مش في خريطة المواضيع، ضفتها لمجموعة «%s»: %s" % (fam[s], s))
    groups = collections.defaultdict(list)
    for s in slugs:
        groups[fam[s]].append(s)
    groups = list(groups.values())

    links = {}
    for g in groups:
        # ترتيب السلسلة: نجرّب كل نقطة بداية ونختار الترتيب اللي بيجمع أعلى تشابه بين المتجاورين
        best_order, best_score = None, -1
        for start in g:
            order, rest = [start], [x for x in g if x != start]
            while rest:
                nxt = max(rest, key=lambda x: S[(order[-1], x)])
                order.append(nxt); rest.remove(nxt)
            score = sum(S[(order[i], order[(i + 1) % len(order)])] for i in range(len(order)))
            if score > best_score:
                best_order, best_score = order, score
        g = best_order
        n = len(g)
        for i, pa in enumerate(g):
            links[pa] = [g[(i + k) % n] for k in (1, 2, 3)]

    c = inbound()
    # روابط مثبّتة بأمر المالك: الصفحتان تتبادلان الرابط
    for _a, _b in (("fixed-term-employment", "fixed-term-employment-contract-egypt"), ("fixed-term-employment-contract-egypt", "fixed-term-employment")):
        if _a in links and _b in man and _b not in links[_a]:
            links[_a] = [_b] + links[_a][:2]
    short = [p for p in slugs if c[p] < 2]
    if short:
        print("فشل ضمان الروابط الداخلة: %s" % short[:5])
        return 1

    def block(slug):
        items = "".join('<li><a href="%s.html" style="color:#12263A!important;background:#fff!important">%s</a></li>'
                        % (t, man[t]["title"]) for t in links[slug])
        return (
            '%s<style id="related-css">'
            '#related-contracts,#related-contracts *{color:#12263A!important}'
            '#related-contracts{max-width:56rem;margin:30px auto 10px;padding:0 16px}'
            '#related-contracts h2{font-size:1.15rem;margin:0 0 12px}'
            '#related-contracts ul{list-style:none;padding:0;margin:0;display:grid;gap:10px}'
            '#related-contracts a{display:block;padding:12px 14px;background:#fff!important;border:1px solid #E4E0D6;'
            'border-radius:10px;text-decoration:none;font-weight:700;font-size:15px;line-height:1.5}'
            '</style><section id="related-contracts" aria-labelledby="related-h">'
            '<h2 id="related-h">عقود ذات صلة</h2><ul>%s</ul></section>%s' % (START, items, END))

    changed = 0
    for slug in slugs:
        path = os.path.join(ROOT, slug + ".html")
        html = open(path, encoding="utf-8").read()
        new = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda m: block(slug), html, flags=re.S)
        if START not in html:
            anchor = None
            m = re.search(r'<div[^>]*id="contract-fulltext"[^>]*>', html)
            if not m:
                print("مفيش #contract-fulltext في %s" % slug)
                return 1
            start, depth = m.end(), 1
            for mm in re.finditer(r"<(/?)div\b[^>]*>", html[start:]):
                if mm.group(1) == "/":
                    depth -= 1
                elif not html[start + mm.start():start + mm.end()].endswith("/>"):
                    depth += 1
                if depth == 0:
                    anchor = start + mm.end()
                    break
            if anchor is None:
                print("مش لاقي نهاية متن العقد في %s" % slug)
                return 1
            new = html[:anchor] + block(slug) + html[anchor:]
        if new != html:
            changed += 1
            if not a.check:
                open(path, "w", encoding="utf-8").write(new)

    total = sum(len(v) for v in links.values())
    print("صفحات: %d | روابط صادرة: %d | اتغيّرت: %d | أقل عدد روابط داخلة: %d" % (len(slugs), total, changed, min(c.values())))
    print("توزيع الروابط الداخلة:", dict(sorted(collections.Counter(c.values()).items())))
    json.dump({"links": links, "inbound": c}, open("/tmp/related_report.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
