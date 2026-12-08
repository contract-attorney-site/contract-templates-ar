#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني صفحة «مصادر قانونية مصرية» ويضيف رابطها للفوتر وصفحة «من نحن»، ويعيد بناء السايت ماب.

التشغيل من جذر الريبو:  python3 tools/build_egypt_sources.py
آمن للتشغيل أكتر من مرة (idempotent).
"""
import os, re, subprocess, sys, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLUG = 'egyptian-legal-sources.html'
URL = 'https://arabiccontracts.com/' + SLUG
TITLE = 'مصادر قانونية مصرية: المحاكم والنقابة والجهات الرسمية'
DESC = ('دليل روابط رسمية لمحكمة النقض والمحكمة الدستورية العليا والمحاكم الاقتصادية والنيابة العامة '
        'ونقابة المحامين ووزارة العدل وقطاع الشهر العقاري والتوثيق ومصلحة الضرائب والرقابة المالية '
        'والاستثمار ومصر الرقمية، مع تاريخ تحقق كل رابط.')
CHECKED = '٩ ديسمبر ٢٠٢٦'
enc_url = urllib.parse.quote(URL, safe='')
enc_title = urllib.parse.quote(TITLE, safe='')

# (اسم الجهة, الرابط, وصف بجملة واحدة)
COURTS = [
    ('محكمة النقض', 'https://cc.gov.eg/',
     'أعلى محكمة في مصر، وأحكامها هي التي يُرجع إليها عند معرفة اتجاه القضاء في مسألة، والموقع يعرض الأحكام والمبادئ.'),
    ('المحكمة الدستورية العليا', 'https://sccourt.gov.eg/newportal/',
     'تفصل في دستورية القوانين واللوائح، وأحكامها ملزمة لكل جهة، والموقع يعرض قضاءها وتشريعاتها.'),
    ('المحاكم الاقتصادية — بوابة التقاضي الإلكتروني', 'https://elec.eecourts.gov.eg/',
     'تنظر منازعات الشركات والأوراق المالية والملكية الفكرية، والبوابة الرسمية تتيح رفع الدعوى ومتابعتها إلكترونيًا.'),
    ('النيابة العامة', 'https://ppo.gov.eg/',
     'جهة التحقيق والاتهام في الجرائم، وبوابتها فيها خدمات للمواطنين والمحامين.'),
]
PROFESSION = [
    ('نقابة المحامين المصرية', 'https://egyls.com/',
     'قيد المحامين وتجديد الترخيص وخدمات الأعضاء، وعليها بوابة التشريعات والأحكام المصرية.'),
]
BODIES = [
    ('وزارة العدل', 'https://moj.gov.eg/',
     'بوابة الوزارة: قطاعاتها وخدماتها الإلكترونية وأدلة الجهات القضائية التابعة لها.'),
    ('قطاع الشهر العقاري والتوثيق — وزارة العدل',
     'https://moj.gov.eg/department/%D9%82%D8%B7%D8%A7%D8%B9-%D8%A7%D9%84%D8%B4%D9%87%D8%B1-%D8%A7%D9%84%D8%B9%D9%82%D8%A7%D8%B1%D9%8A-%D9%88%D8%A7%D9%84%D8%AA%D9%88%D8%AB%D9%8A%D9%82',
     'القطاع المسؤول عن الشهر العقاري والتوثيق داخل وزارة العدل: تسجيل الملكية والتوثيق وشكاوى الجمهور.'),
    ('مصلحة الضرائب المصرية', 'https://eta.gov.eg/',
     'الإقرارات والمواعيد والنماذج والخدمات الإلكترونية للممولين.'),
    ('الهيئة العامة للرقابة المالية', 'https://fra.gov.eg/',
     'ترخيص ورقابة الأنشطة المالية غير المصرفية: التأمين والتمويل والتأجير التمويلي وسوق المال.'),
    ('الهيئة العامة للاستثمار والمناطق الحرة', 'https://gafi.gov.eg/',
     'تأسيس الشركات وخدمات المستثمرين وتراخيص المناطق الحرة.'),
    ('بوابة مصر الرقمية', 'https://www.digital.gov.eg/',
     'خدمات حكومية للمواطن في مكان واحد، ومنها طلب المستندات الرسمية إلكترونيًا.'),
]

STYLE = """
<style id="src-page">
.srcpage{max-width:860px;margin:0 auto;padding:0 16px}
.srcpage h1{margin:6px 0 10px}
.srcsum{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 18px;padding:0;list-style:none}
.srcsum li{background:#F6F2EA;border:1px solid #E4D9BF;color:#12203A;border-radius:999px;padding:5px 12px;font-size:13.5px;font-weight:700}
.srcnote{background:#FFFDF7;border:1px solid #E9DFC7;border-right:4px solid #B08D57;border-radius:10px;padding:12px 14px;color:#3d4453;line-height:1.9;font-size:14.5px;margin:0 0 26px}
.srctoc{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 26px}
.srctoc a{background:#12203A;color:#F3E3B0;text-decoration:none;border-radius:999px;padding:7px 15px;font-size:14px;font-weight:700}
.srctoc a:hover{background:#8A6D3B;color:#fff}
.srch2{display:flex;align-items:center;gap:10px;margin:30px 0 14px;color:#12203A}
.srch2 span.cnt{font-size:13.5px;font-weight:700;color:#8A6D3B;background:#F6F2EA;border:1px solid #E4D9BF;border-radius:999px;padding:2px 10px}
ul.srclist{list-style:none;margin:0 0 8px;padding:0;display:grid;gap:12px}
ul.srclist li{background:#fff;border:1px solid #E6E0D2;border-radius:14px;padding:14px 16px;box-shadow:0 1px 2px rgba(18,32,58,.05)}
ul.srclist h3{margin:0 0 6px;font-size:18px;color:#12203A;line-height:1.5}
ul.srclist p{margin:0 0 10px;color:#3d4453;line-height:1.95;font-size:15px}
.srcmeta{display:flex;flex-wrap:wrap;align-items:center;gap:8px 18px;font-size:13.5px;color:#5b6472}
.srcmeta a{font-family:'Segoe UI',system-ui,-apple-system,Arial,sans-serif;letter-spacing:0;direction:ltr;unicode-bidi:isolate;color:#8A6D3B;font-weight:700;text-decoration:none;border-bottom:1px solid rgba(176,141,87,.5);padding-bottom:1px;word-break:break-word}
.srcmeta a:hover{color:#12203A;border-bottom-color:#12203A}
.srcmeta .ok{display:inline-flex;align-items:center;gap:5px}
.srcmeta .ok::before{content:"✓";color:#2E7D5B;font-weight:700}
.srcfoot{margin:26px 0 10px;color:#3d4453;line-height:1.9;font-size:14.5px}
@media(max-width:520px){
 ul.srclist li{padding:12px 13px}
 ul.srclist h3{font-size:16.5px}
 ul.srclist p{font-size:14.5px}
 .srcpage{padding:0 12px}
}
</style>
"""


def esc(s):
    return (s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
             .replace('"', '&quot;'))


def rows(items):
    out = []
    for name, url, desc in items:
        dom = re.sub(r'^https?://', '', url).split('/')[0]
        out.append(
            '<li>\n<h3>%s</h3>\n<p>%s</p>\n'
            '<div class="srcmeta"><a href="%s" target="_blank" rel="noopener nofollow">%s</a>'
            '<span class="ok">آخر تحقق: %s</span></div>\n</li>'
            % (esc(name), esc(desc), esc(url), esc(dom), CHECKED))
    return '\n'.join(out)


def build_page():
    about = open(os.path.join(ROOT, 'about/index.html'), encoding='utf-8').read()
    head = about[:about.index('<body')]
    # عنوان ووصف وكانونيكال
    head = re.sub(r'<title>.*?</title>', '<title>%s | محامي عقود</title>' % TITLE, head, count=1, flags=re.S)
    head = re.sub(r'(<meta name="description" content=")[^"]*(">)', lambda m: m.group(1) + esc(DESC) + m.group(2), head, count=1)
    head = re.sub(r'(<link rel="canonical" href=")[^"]*(">)', lambda m: m.group(1) + URL + m.group(2), head, count=1)
    # بدائل اللغة: عربي فقط (مفيش نسخة إنجليزية للصفحة)
    head = re.sub(r'\n<link rel="alternate" hreflang="en"[^>]*>', '', head)
    head = re.sub(r'(<link rel="alternate" hreflang="ar" href=")[^"]*(">)', lambda m: m.group(1) + URL + m.group(2), head)
    head = re.sub(r'(<link rel="alternate" hreflang="x-default" href=")[^"]*(">)', lambda m: m.group(1) + URL + m.group(2), head)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*(">)', lambda m: m.group(1) + TITLE + m.group(2), head, count=1)
    head = re.sub(r'(<meta property="og:description" content=")[^"]*(">)', lambda m: m.group(1) + esc(DESC) + m.group(2), head, count=1)
    head = re.sub(r'(<meta property="og:url" content=")[^"]*(">)', lambda m: m.group(1) + URL + m.group(2), head, count=1)
    head = re.sub(r'(<meta property="og:image" content=")[^"]*(">)',
                  lambda m: m.group(1) + 'https://arabiccontracts.com/og/terms.jpg' + m.group(2), head, count=1)
    head = re.sub(r'(<meta name="twitter:image" content=")[^"]*(">)',
                  lambda m: m.group(1) + 'https://arabiccontracts.com/og/terms.jpg' + m.group(2), head, count=1)
    # مسارات الأصول من جذر الموقع
    head = head.replace('../assets/', '/assets/')
    # بيانات منظمة
    ld = ('<script type="application/ld+json">{"@context":"https://schema.org","@type":"Article",'
          '"headline":"%s","description":"%s","inLanguage":"ar","mainEntityOfPage":{"@type":"WebPage","@id":"%s"},'
          '"url":"%s","publisher":{"@type":"Organization","name":"محامي عقود","url":"https://arabiccontracts.com/"}}</script>'
          % (TITLE, esc(DESC), URL, URL))
    ld += ('<script type="application/ld+json">{"@context":"https://schema.org","@type":"BreadcrumbList",'
           '"itemListElement":[{"@type":"ListItem","position":1,"name":"المتجر","item":"https://arabiccontracts.com/"},'
           '{"@type":"ListItem","position":2,"name":"مصادر قانونية مصرية","item":"%s"}]}</script>' % URL)
    # شيل أي تكرار في بدائل اللغة
    seen = set()
    def _dedupe(m):
        key = m.group(1)
        if key in seen:
            return ''
        seen.add(key)
        return m.group(0)
    head = re.sub(r'\n?<link rel="alternate" hreflang="([^"]+)"[^>]*>', _dedupe, head)
    head = head.replace('</head>', ld + STYLE + '</head>')

    # الهيكل (هيدر وفوتر وسكربتات) من صفحة شقيقة على نفس المستوى
    sib = open(os.path.join(ROOT, 'egyptian-legal-forms.html'), encoding='utf-8').read()
    body = sib[sib.index('<body'):]
    header = body[:body.index('<main')]
    tail = body[body.index('</main>') + len('</main>'):]
    share = ('<div class="share wrap" aria-label="مشاركة الصفحة"><b>شارك الصفحة:</b>'
             '<a href="https://wa.me/?text=%s%%20%s" target="_blank" rel="noopener nofollow">واتساب</a>'
             '<a href="https://t.me/share/url?url=%s&amp;text=%s" target="_blank" rel="noopener nofollow">تليجرام</a>'
             '<a href="https://twitter.com/intent/tweet?url=%s&amp;text=%s" target="_blank" rel="noopener nofollow">X</a>'
             '<a href="https://www.facebook.com/sharer/sharer.php?u=%s" target="_blank" rel="noopener nofollow">فيسبوك</a>'
             '<a href="https://www.linkedin.com/sharing/share-offsite/?url=%s" target="_blank" rel="noopener nofollow">LinkedIn</a>'
             '<button type="button" onclick="navigator.clipboard.writeText(\'%s\').then(function(){this.textContent=\'تم النسخ\'}.bind(this))">نسخ الرابط</button></div>'
             % (enc_url, enc_title, enc_url, enc_title, enc_url, enc_title, enc_url, enc_url, URL))
    # شيل عناصر صفحة العقد اللي مالهاش لازمة هنا (لايت بوكس بصورة بدون مصدر، وسكريبت التكبير، وشريط التحميل الفاضي)
    tail = re.sub(r'<div class="lightbox".*?</div>\s*', '', tail, count=1, flags=re.S)
    tail = re.sub(r'<script>\s*function zoom\(el\).*?</script>\s*', '', tail, count=1, flags=re.S)
    tail = re.sub(r'<div class="sticky-bar">\s*</div>\s*', '', tail, count=1)
    tail = re.sub(r'<div class="share wrap".*?</div>', share, tail, count=1, flags=re.S)
    tail = tail.replace('egyptian-legal-forms.html', SLUG)

    main = ['<main class="wrap srcpage">',
            '<div class="crumbs"><a href="index.html" class="muted">المتجر</a> <span>/</span> مصادر قانونية مصرية</div>',
            '<h1>مصادر قانونية مصرية</h1>',
            '<p class="lede">مواقع المحاكم والنيابة ونقابة المحامين والجهات الرسمية في مصر، في صفحة واحدة. '
            'كل رابط هنا فُتح وتأكد بتاريخ %s، ويفتح على موقع الجهة نفسها.</p>' % CHECKED,
            '<ul class="srcsum"><li>١١ مصدرًا</li><li>٣ أقسام</li><li>آخر فحص للروابط: %s</li></ul>' % CHECKED,
            '<p class="srcnote">الصفحة دليل روابط فقط: لا ننسخ محتوى الجهات، والرأي القانوني في واقعة بعينها مسؤوليته على من يصدره. '
            'المواقع الحكومية تتغيّر من غير إعلان، فنعيد فحص الروابط دوريًا، وأي رابط توقف أو تحوّل إلى صفحة أخرى '
            'يُشال من الصفحة. ولو موقع رسمي شهادته الأمنية معطوبة، بنستبعده لحد ما تتصلح لأننا لا ننشر رابطًا يظهر للزائر تحذيرًا.</p>',
            '<nav class="srctoc" aria-label="أقسام الصفحة"><a href="#courts">المحاكم والنيابة</a>'
            '<a href="#profession">المهنة</a><a href="#bodies">الجهات الرسمية</a></nav>',
            '<h2 class="srch2" id="courts">المحاكم والنيابة</h2>',
            '<ul class="srclist">', rows(COURTS), '</ul>',
            '<h2 class="srch2" id="profession">المهنة</h2>',
            '<ul class="srclist">', rows(PROFESSION), '</ul>',
            '<h2 class="srch2" id="bodies">الجهات الرسمية</h2>',
            '<ul class="srclist">', rows(BODIES), '</ul>',
            '<p class="srcfoot">الروابط تُفتح في نافذة جديدة، وكلها على النطاقات الرسمية للجهات. '
            'ولو لقيت رابطًا لا يفتح، أبلغنا عبر واتساب من الأيقونة العائمة لنراجعه ونستبدله.</p>',
            '</main>']
    html = head + header + '\n'.join(main) + tail
    open(os.path.join(ROOT, SLUG), 'w', encoding='utf-8').write(html)
    return html


FOOT_ANCHOR = '<a href="/egyptian-legal-forms.html">صيغ ونماذج قانونية مصرية</a>'
FOOT_ADD = ' · <a href="/egyptian-legal-sources.html">مصادر قانونية مصرية</a>'
FALLBACK_ANCHORS = [
    '<a href="/all-templates.html">كل النماذج أبجديًا</a>',
    '<a href="https://arabiccontracts.com/legal-library/">المكتبة القانونية</a>',
    '<a href="/contact/">اتصل بنا</a>',
]


def patch_footers():
    changed = 0
    skip = ('en/', 'templates/', 'files/', 'assets/', 'og/')
    for dirpath, _, files in os.walk(ROOT):
        rel_dir = os.path.relpath(dirpath, ROOT)
        if rel_dir != '.' and rel_dir.replace(os.sep, '/').startswith(skip):
            continue
        for f in files:
            if not f.endswith('.html'):
                continue
            p = os.path.join(dirpath, f)
            t = open(p, encoding='utf-8', errors='ignore').read()
            fi = t.find('<footer>')
            if fi < 0:
                continue
            seg = t[fi:]
            if '/egyptian-legal-sources.html' in seg:
                continue
            new_seg = None
            if FOOT_ANCHOR in seg:
                new_seg = seg.replace(FOOT_ANCHOR, FOOT_ANCHOR + FOOT_ADD, 1)
            else:
                for alt in FALLBACK_ANCHORS:
                    if alt in seg:
                        new_seg = seg.replace(alt, alt + FOOT_ADD, 1)
                        break
            if new_seg is None:
                continue
            open(p, 'w', encoding='utf-8').write(t[:fi] + new_seg)
            changed += 1
    return changed


ABOUT_MARK = '<h2>لماذا التحميل مجاني</h2>'
ABOUT_BLOCK = ('<h2>مصادر قانونية مصرية</h2>\n'
               '<p>جمعنا روابط المحاكم والنيابة ونقابة المحامين والجهات الرسمية في مصر في صفحة واحدة، '
               'كل رابط مفتوح ومُتحقَّق منه بتاريخه: '
               '<a href="/egyptian-legal-sources.html">مصادر قانونية مصرية</a>.</p>\n')


def patch_about():
    p = os.path.join(ROOT, 'about/index.html')
    t = open(p, encoding='utf-8').read()
    if '<h2>مصادر قانونية مصرية</h2>' in t:
        return 0
    if ABOUT_MARK not in t:
        raise SystemExit('about: marker not found')
    open(p, 'w', encoding='utf-8').write(t.replace(ABOUT_MARK, ABOUT_BLOCK + ABOUT_MARK, 1))
    return 1


def main():
    build_page()
    print('page written:', SLUG)
    print('footers patched:', patch_footers())
    print('about patched:', patch_about())
    subprocess.run([sys.executable, 'tools/build_sitemap.py'], cwd=ROOT, check=True)


if __name__ == '__main__':
    main()
