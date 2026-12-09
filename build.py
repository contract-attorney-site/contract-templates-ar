# -*- coding: utf-8 -*-
import os, json, html
import tpl
from clauses_a import CONF, PENALTY, FORCE
from clauses_b import ARB, NONCOMP
from clauses_c import TERM, DISPUTE, PAYMENT, DELIVERY, LIAB
from clauses_d import IP, POSTCONF, NONSOL, VARIATION, NOTICE
from clauses_e import ASSIGN, NOWAIVER, SEVER, GOVLAW
from clauses_f import DEFS, PERF, WARRANTY, PRECEDENCE, SCOPE, INDEP
from clauses_g import TERMRENEW, INDEMNITY, AUDIT, CURE
import explained as EX
import explained2 as EX2
import explained3 as EX3
import explained4 as EX4
import explained5 as EX5
import explained6 as EX6
import explained7 as EX7
import explained8 as EX8
import explained9 as EX9
import explained10 as EX10
import explained11 as EX11
import explained12 as EX12
import explained13 as EX13
import explained14 as EX14
import explained15 as EX15
import explained16 as EX16
import explained17 as EX17
import explained18 as EX18
import explained19 as EX19
import explained20 as EX20
import explained21 as EX21
import explained22 as EX22
import explained23 as EX23

OUT = os.path.dirname(os.path.abspath(__file__))
CLAUSES = [CONF, PENALTY, FORCE, ARB, NONCOMP, TERM, DISPUTE, PAYMENT, DELIVERY, LIAB,
           IP, POSTCONF, NONSOL, VARIATION, NOTICE,
           ASSIGN, NOWAIVER, SEVER, GOVLAW,
           DEFS, PERF, WARRANTY, PRECEDENCE, SCOPE, INDEP,
           TERMRENEW, INDEMNITY, AUDIT, CURE]
EXPLAINED = [EX10.SERVICES, EX10.FREELANCE, EX10.SALE,
             EX9.REB,
             EX.SOCIAL, EX.FEES, EX.LEASE, EX2.PROP, EX2.SUP, EX2.RESID, EX2.ENG,
             EX3.SUPPLY, EX3.ITSERV, EX3.FRANCH, EX3.EMP,
             EX4.COMMAGENCY, EX4.DISTRIB, EX4.CONTRACTING, EX4.ASSETSALE, EX4.PARTNER,
             EX7.NDAM, EX7.SUBCON, EX7.MAINT, EX7.SLA, EX7.SAAS, EX7.DEV,
             EX8.WEB, EX8.CAMPAIGN, EX8.EQUIP, EX8.WAREHOUSE, EX8.OFFICE, EX8.CAR, EX8.DPA,
             EX12.RWREQ] + EX11.ALL + EX13.ALL + EX14.ALL + EX15.ALL + EX16.ALL + EX17.ALL + EX18.ALL + EX19.ALL + EX20.ALL + EX21.ALL + EX22.ALL + EX23.ALL

DISCLAIMER = ('<div class="cl-disclaimer"><b>تنبيه:</b> هذا المحتوى مرجع عام للصياغة والتعريف، وليس استشارة قانونية '
              'في واقعة معينة. البنود تُعدَّل بحسب العقد والقانون الواجب التطبيق ووقائع كل حالة، والنصوص النظامية '
              'المذكورة تحتاج مراجعة سريانها وتعديلاتها قبل الاستخدام.</div>')


def ar(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))


def ld(obj):
    return json.dumps(obj, ensure_ascii=False)


def article_ld(title, desc, path):
    return ld({
        "@context": "https://schema.org", "@type": "Article",
        "headline": title, "description": desc, "inLanguage": "ar",
        "mainEntityOfPage": tpl.SITE + path,
        "author": {"@type": "Organization", "name": "محامي عقود"},
        "publisher": {"@type": "Organization", "name": "محامي عقود"},
    })


def crumbs_ld(items):
    return ld({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": tpl.SITE + u}
        for i, (n, u) in enumerate(items)]})


def render_clause(d):
    path = "/clauses/%s.html" % d["slug"]
    chips = "".join('<span class="cl-chip">%s <b>%s</b></span>' % (k, v) for k, v in d["meta"])
    body = ['<section class="cl-hero"><div class="cl-wrap">',
            '<div class="cl-crumbs" style="margin:0 0 14px"><a href="/index.html">المتجر</a> <span>/</span> '
            '<a href="/clauses/">بنك البنود</a> <span>/</span> %s</div>' % d["title"],
            '<span class="cl-kicker">%s · صيغتان جاهزتان</span>' % d["cat"],
            '<h1>%s</h1>' % d["title"],
            '<p class="cl-lede">%s</p>' % d["lede"],
            '<div class="cl-meta">%s</div>' % chips,
            '</div></section>']
    b = ['<div class="cl-layout"><article class="cl-body">']
    b.append('<h2 id="why">لماذا هذا البند</h2>')
    b.extend('<p>%s</p>' % p for p in d["intro"])
    b.append('<h2 id="formulas">الصيغتان</h2>')
    for i, f in enumerate(d["formulas"], 1):
        b.append('<div class="cl-formula">')
        b.append('<div class="cl-fhead"><h3>%s</h3><span class="cl-fkind">%s</span></div>' % (f["name"], f["kind"]))
        b.append('<p class="cl-fnote">%s</p>' % f["note"])
        b.append('<div class="cl-text" id="f%d">' % i)
        b.extend('<p>%s</p>' % p for p in f["paras"])
        b.append('</div>')
        b.append('<div style="display:flex;gap:10px;flex-wrap:wrap;margin-top:12px">'
                 '<button type="button" class="cl-copy" data-target="f%d">انسخ الصيغة</button>'
                 '<span style="font-size:13px;color:#5b6270;align-self:center">الفراغات (......) تُملأ بحسب العقد</span></div>' % i)
        b.append('</div>')
    b.append('<h2 id="when">متى تستخدم كل صيغة</h2>')
    b.append('<table class="cl-table"><tbody>')
    for label, txt in d["use_rows"]:
        b.append('<tr><td>%s</td><td>%s</td></tr>' % (label, txt))
    b.append('</tbody></table>')
    b.append('<h2 id="risks">المخاطر التي يحمي منها</h2><ul class="cl-plain">')
    b.extend('<li>%s</li>' % r for r in d["risks"])
    b.append('</ul>')
    b.append('<h2 id="law">الأساس القانوني</h2>')
    if d.get("law"):
        b.append('<p>النصوص أدناه هي سند البند في القانون المصري والسعودي. صيغة البند نفسها تبقى محايدة للدولة، '
                 'والمرجع النظامي يظهر هنا وحده للتوضيح.</p>')
    else:
        b.append('<p>صيغة البند محايدة للدولة، ولا يوجد نص نظامي مباشر يحكم موضوعه، '
                 'فلا نضع له أساسًا قانونيًا بدلًا من تقدير غير موثّق.</p>')
    if d.get("law"):
        b.append('<div class="cl-law">')
        for key, label in (("eg", "مصر"), ("sa", "السعودية")):
            L = d["law"][key]
            b.append('<article><h3>%s</h3><p class="cl-statute">%s</p><ul>' % (label, L["statute"]))
            for art, txt, quote in L["items"]:
                b.append('<li><span class="cl-art">%s</span><div>%s</div>' % (art, txt))
                if quote:
                    b.append('<blockquote>%s</blockquote>' % quote)
                b.append('</li>')
            if L.get("note"):
                b.append('<p class="cl-law-note">%s</p>' % L["note"])
            b.append('</ul></article>')
        b.append('</div>')
    else:
        b.append('<div class="cl-box cl-box--warn"><h3>الأساس القانوني</h3>'
                 '<p style="margin:0">مفيش مصدر رسمي متاح لهذا البند: الصياغة تعاقدية بحتة، ولا يوجد نص نظامي مباشر يحكمه، فلا نضع له أساسًا قانونيًا.</p></div>')
    if d.get("tip"):
        b.append('<div class="cl-box cl-box--tip"><h3>نقطة يخطئ فيها كثيرون</h3><p style="margin:0">%s</p></div>' % d["tip"])
    b.append('<h2 id="mistakes">أخطاء شائعة في صياغة البند</h2><div class="cl-box cl-box--warn"><ul>')
    b.extend('<li>%s</li>' % m for m in d["mistakes"])
    b.append('</ul></div>')
    b.append('<h2 id="related">بنود وصفحات مرتبطة</h2><div class="cl-links">')
    b.extend('<a href="%s">%s</a>' % (u, t) for t, u in d["related"])
    b.append('</div>')
    b.append('<div class="cl-cta-row"><a class="cl-btn cl-btn--primary" href="/clauses/">بقية بنك البنود</a>'
             '<a class="cl-btn cl-btn--ghost" href="/catalog.html">تصفح العقود</a></div>')
    b.append(DISCLAIMER)
    b.append('</article>')
    # aside
    toc = [("#why", "لماذا هذا البند"), ("#formulas", "الصيغتان"), ("#when", "متى تستخدم كل صيغة"),
           ("#risks", "المخاطر"), ("#mistakes", "أخطاء شائعة"), ("#related", "مرتبط")]
    if d.get("law"):
        toc.insert(4, ("#law", "الأساس القانوني"))
    b.append('<aside class="cl-aside"><h3>في هذه الصفحة</h3><ol>')
    b.extend('<li><a href="%s">%s</a></li>' % (h, t) for h, t in toc)
    b.append('</ol><a class="cl-cta" href="/clauses/">كل البنود</a></aside>')
    b.append('</div>')
    body.append('<main class="wrap">' + "".join(b) + '</main>')
    return tpl.page(d["title"] + " — صيغتان وأساس قانوني | محامي عقود", d["desc"], path,
                    "".join(body), article_ld(d["title"], d["desc"], path), disclaimer=True)


def render_clause_hub():
    n_law = sum(1 for c in CLAUSES if c.get("law"))
    n_none = len(CLAUSES) - n_law
    law_chips = '<span class="cl-chip">%s بندًا بمصدر نظامي</span>' % ar(n_law)
    if n_none:
        law_chips += '<span class="cl-chip">%s بلا مصدر رسمي متاح</span>' % ar(n_none)
    path = "/clauses/"
    cats = []
    for c in CLAUSES:
        if c["cat"] not in cats:
            cats.append(c["cat"])
    chips = ['<button type="button" class="cl-filter" data-cat="" aria-pressed="true">الكل</button>']
    chips += ['<button type="button" class="cl-filter" data-cat="%s" aria-pressed="false">%s</button>' % (c, c) for c in cats]
    cards = []
    for c in CLAUSES:
        cards.append('<a class="cl-card" href="/clauses/%s.html" data-cl-card data-cat="%s">'
                     '<div class="cl-cat">%s</div><h3>%s</h3><p>%s</p>'
                     '<div class="cl-foot"><span>%s</span><span class="cl-arrow">←</span></div></a>'
                     % (c["slug"], c["cat"], c["cat"], c["title"], c["short"],
                        'صيغتان + الأساس القانوني' if c.get("law") else 'صيغتان · بلا مصدر رسمي متاح'))
    body = ['<section class="cl-hero"><div class="cl-wrap">',
            '<div class="cl-crumbs" style="margin:0 0 14px"><a href="/index.html">المتجر</a> <span>/</span> بنك البنود</div>',
            '<span class="cl-kicker">مرجع صياغة · %s بندًا</span>' % ar(len(CLAUSES)),
            '<h1>بنك البنود التعاقدية</h1>',
            '<p class="cl-lede">لكل بند صيغتان مختلفتان: واحدة مشددة لحماية أوسع، وواحدة موازنة أضيق وأقرب للتنفيذ. '
            'مع كل صيغة: متى تستخدمها، والمخاطر التي تحمي منها، وأخطاء الصياغة الشائعة فيها، والنص النظامي الذي يستند إليه في مصر والسعودية حيث يتوفر نص رسمي.</p>',
            '<div class="cl-meta"><span class="cl-chip">%s بندًا <b>جاهزًا</b></span>'
            '<span class="cl-chip">%s صيغة <b>للنسخ</b></span>'
            '%s</div>' % (ar(len(CLAUSES)), ar(len(CLAUSES) * 2), law_chips),
            '</div></section>',
            '<main class="wrap">',
            '<div class="cl-tools"><input id="clSearch" class="cl-search" type="search" placeholder="ابحث في البنود: سرية، جزاء، تحكيم، قوة قاهرة…" aria-label="بحث في البنود">',
            "".join(chips), '</div>',
            '<div class="cl-grid">' + "".join(cards) + '</div>',
            '<h2 style="font-family:\'Noto Kufi Arabic\',sans-serif;color:#12263A;font-size:22px;margin:10px 0 0">كيف تستخدم البنك</h2>'
            '<div style="width:64px;height:3px;background:#B08D57;border-radius:2px;margin:9px 0 18px"></div>',
            '<div class="cl-steps">',
            '<div class="cl-step"><span>١</span><h3>اختر الصيغة بحسب موقفك</h3><p>الصيغة المشددة لمن يملك نفوذًا تفاوضيًا ويحمي معرفة أو مالًا. الموازنة عندما تكون أنت الطرف الأضعف أو العقد قصير.</p></div>',
            '<div class="cl-step"><span>٢</span><h3>املأ الفراغات</h3><p>المدد والنسب والمبالغ والنطاق الجغرافي تُملأ بحسب العقد. البند الذي يبقى فيه فراغ مفتوح لا يُنفَّذ.</p></div>',
            '<div class="cl-step"><span>٣</span><h3>طابق البند مع بقية العقد</h3><p>الجزاء مع المواعيد، والسرية مع الإنهاء، والقوة القاهرة مع جزاء التأخير. البند المنفصل عن بقية العقد يُقرأ ضده.</p></div>',
            '</div>',
            '<div class="cl-box cl-box--tip"><h3>ملاحظة عن الحياد الوطني</h3>'
            '<p style="margin:0">صيغة البند نفسها لا تذكر دولة ولا عملة: تُكتب «دولة .........» و«(......)» لتصلح لكل دولة عربية. '
            'أما الأساس القانوني المصري والسعودي فيظهر في صندوق مستقل داخل كل صفحة، للتعريف والتوثيق فقط.</p></div>',
            DISCLAIMER, '</main>']
    return tpl.page("بنك البنود التعاقدية — صيغ جاهزة وأساس نظامي | محامي عقود",
                    "بنك بنود تعاقدية عربية: السرية، جزاء التأخير، القوة القاهرة، التحكيم، عدم المنافسة. صيغتان لكل بند مع الأساس القانوني في مصر والسعودية.",
                    path, "".join(body),
                    crumbs_ld([("المتجر", "/index.html"), ("بنك البنود", "/clauses/")]))


def render_explained(d):
    path = "/explained/%s.html" % d["slug"]
    chips = "".join('<span class="cl-chip">%s <b>%s</b></span>' % (k, v) for k, v in d["meta"])
    body = ['<section class="cl-hero"><div class="cl-wrap">',
            '<div class="cl-crumbs" style="margin:0 0 14px"><a href="/index.html">المتجر</a> <span>/</span> '
            '<a href="/explained/">شرح العقود</a> <span>/</span> %s</div>' % d["contract_name"],
            '<span class="cl-kicker">%s</span>' % d.get("kicker", "شرح عقد · دليل تفاوض"),
            '<h1>%s</h1>' % d["title"], '<p class="cl-lede">%s</p>' % d["lede"],
            '<div class="cl-meta">%s</div>' % chips, '</div></section>']
    b = ['<div class="cl-layout"><article class="cl-body">']
    b.append('<h2 id="need">متى تحتاجه</h2><ul class="cl-plain">')
    b.extend('<li>%s</li>' % x for x in d["need"])
    b.append('</ul>')
    b.append('<h2 id="clauses">%s</h2>' % d.get("clauses_h2", "البنود التي يجب التفاوض عليها"))
    b.append('<p>%s</p>' % d.get("clauses_intro", "هذه البنود هي التي تُنشئ الفرق بين عقد يحمي وورقة توقيع. لكل بند: لماذا هو مهم، وما الذي تطلبه تحديدًا."))
    b.append('<table class="cl-table"><thead><tr><th>%s</th><th>لماذا هو مهم</th><th>ما تطلبه</th></tr></thead><tbody>' % d.get("table_col", "البند"))
    for name, why, ask in d["clauses"]:
        b.append('<tr><td>%s</td><td>%s</td><td>%s</td></tr>' % (name, why, ask))
    b.append('</tbody></table>')
    b.append('<h2 id="mistakes">أخطاء شائعة</h2><div class="cl-box cl-box--warn"><ul>')
    b.extend('<li>%s</li>' % m for m in d["mistakes"])
    b.append('</ul></div>')
    b.append('<h2 id="related">بنود مساندة من بنك البنود</h2><div class="cl-links">')
    b.extend('<a href="%s">%s</a>' % (u, t) for t, u in d["related"])
    b.append('</div>')
    b.append('<h2 id="open">النموذج الكامل</h2>'
             '<p>هذا الشرح يخص نموذجًا منشورًا في المتجر، ويُقرأ معه لا بدلًا منه. النموذج يعرض النص الكامل، '
             'ويمكن تنزيله بالاسم العربي نفسه.</p>')
    b.append('<div class="cl-cta-row"><a class="cl-btn cl-btn--primary" href="%s">افتح %s</a>'
             '<a class="cl-btn cl-btn--ghost" href="/catalog.html">بقية العقود</a></div>' % (d["contract"], d["contract_name"]))
    if d.get("faq"):
        b.append('<h2 id="faq">أسئلة متكررة</h2>')
        for q, a in d["faq"]:
            b.append('<h3 style="font-family:\'Noto Kufi Arabic\',sans-serif;font-size:17px;color:#12263A;margin:18px 0 4px">%s</h3>'
                     '<p style="margin:0">%s</p>' % (q, a))
    b.append(DISCLAIMER)
    b.append('</article>')
    toc = [("#need", "متى تحتاجه"), ("#clauses", d.get("toc_clauses", "البنود التي تتفاوض عليها")), ("#mistakes", "أخطاء شائعة"),
           ("#related", "بنود مساندة"), ("#open", "النموذج الكامل")]
    if d.get("faq"):
        toc.append(("#faq", "أسئلة متكررة"))
    b.append('<aside class="cl-aside"><h3>في هذه الصفحة</h3><ol>')
    b.extend('<li><a href="%s">%s</a></li>' % (h, t) for h, t in toc)
    b.append('</ol><a class="cl-cta" href="%s">افتح النموذج</a></aside>' % d["contract"])
    b.append('</div>')
    body.append('<main class="wrap">' + "".join(b) + '</main>')
    faq_ld = ""
    if d.get("faq"):
        faq_ld = ld({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in d["faq"]]})
    return tpl.page(d["title"] + " | محامي عقود", d["desc"], path, "".join(body),
                    article_ld(d["title"], d["desc"], path) + faq_ld, disclaimer=True)


def render_explained_hub():
    path = "/explained/"
    cards = []
    for d in EXPLAINED:
        cards.append('<a class="cl-card" href="/explained/%s.html" data-cl-card data-cat="">'
                     '<div class="cl-cat">%s</div><h3>%s</h3><p>%s</p>'
                     '<div class="cl-foot"><span>دليل تفاوض + أخطاء شائعة</span><span class="cl-arrow">←</span></div></a>'
                     % (d["slug"], d["contract_name"], d["title"], d["short"]))
    body = ['<section class="cl-hero"><div class="cl-wrap">',
            '<div class="cl-crumbs" style="margin:0 0 14px"><a href="/index.html">المتجر</a> <span>/</span> شرح العقود</div>',
            '<span class="cl-kicker">شرح العقود · دليل تفاوض</span>',
            '<h1>شرح العقود</h1>',
            '<p class="cl-lede">صفحة شرح لكل عقد منشور في المتجر: متى تحتاجه، والبنود التي يجب أن تتفاوض عليها فيه، '
            'وأخطاء شائعة تُكلِّف أصحابها، وروابط لبنود مساندة من بنك البنود. الشرح لا يستبدل النص، بل يجعل قراءته أسرع وأدق.</p>',
            '<div class="cl-meta"><span class="cl-chip">%s عقدًا <b>مشروحًا</b></span>' % ar(len(EXPLAINED))
            + '<span class="cl-chip">مرتبطة <b>ببنك البنود</b></span></div>',
            '</div></section>',
            '<main class="wrap">', '<div class="cl-grid">' + "".join(cards) + '</div>',
            '<div class="cl-box cl-box--tip"><h3>ما تجده في كل شرح</h3><ul>'
            '<li>متى تحتاج هذا العقد تحديدًا، ومتى لا تحتاجه.</li>'
            '<li>جدول بالبنود التي يجب التفاوض عليها: لماذا هي مهمة، وما الذي تطلبه فيها.</li>'
            '<li>أخطاء شائعة تظهر في النزاعات، وبنود مساندة من بنك البنود تغطيها.</li></ul></div>',
            DISCLAIMER, '</main>']
    return tpl.page("شرح العقود — دليل تفاوض لكل نموذج | محامي عقود",
                    "شرح عقود المتجر: متى تحتاج كل عقد، والبنود التي يجب التفاوض عليها، وأخطاء شائعة، وبنود مساندة من بنك البنود.",
                    path, "".join(body),
                    crumbs_ld([("المتجر", "/index.html"), ("شرح العقود", "/explained/")]))


def main():
    os.makedirs(os.path.join(OUT, "clauses"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "explained"), exist_ok=True)
    written = []
    p = os.path.join(OUT, "clauses", "index.html")
    open(p, "w", encoding="utf-8").write(render_clause_hub()); written.append(p)
    for d in CLAUSES:
        p = os.path.join(OUT, "clauses", d["slug"] + ".html")
        open(p, "w", encoding="utf-8").write(render_clause(d)); written.append(p)
    p = os.path.join(OUT, "explained", "index.html")
    open(p, "w", encoding="utf-8").write(render_explained_hub()); written.append(p)
    for d in EXPLAINED:
        p = os.path.join(OUT, "explained", d["slug"] + ".html")
        open(p, "w", encoding="utf-8").write(render_explained(d)); written.append(p)
    for w in written:
        print(len(open(w, encoding="utf-8").read()), w)


if __name__ == "__main__":
    main()
