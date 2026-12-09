# -*- coding: utf-8 -*-
"""قوالب صفحة الويب — هيكل المتجر نفسه (رأس/تذييل) مع مسارات مطلقة."""
SITE = "https://arabiccontracts.com"

NAV = [
    ("/catalog.html", "العقود المتاحة"),
    ("/clauses/", "بنك البنود"),
    ("/explained/", "شرح العقود"),
    ("/egyptian-legal-forms.html", "صيغ ونماذج قانونية مصرية"),
    ("/hr-forms.html", "نماذج الموارد البشرية والإدارية"),
    ("/articles/", "المقالات"),
    ("/about/", "من نحن"),
]

WA_SVG = ('<svg viewBox="0 0 32 32" aria-hidden="true" focusable="false"><path d="M16 2.7C8.7 2.7 2.8 8.6 2.8 15.9c0 2.6.8 5 2.1 7L3 29.3l6.6-1.9c1.9 1.2 4.1 1.8 6.4 1.8 '
          '7.3 0 13.2-5.9 13.2-13.2S23.3 2.7 16 2.7zm0 24.1c-2.1 0-4.1-.6-5.8-1.7l-.4-.3-3.9 1.1 1.1-3.8-.3-.4c-1.2-1.8-1.9-4-1.9-6.2C4.8 9.9 9.8 4.9 16 4.9'
          's11.2 5 11.2 11.1S22.2 26.8 16 26.8zm6.1-8.2c-.3-.2-2-1-2.3-1.1-.3-.1-.5-.2-.8.2-.2.3-.9 1.1-1.1 1.3-.2.2-.4.2-.7.1-.3-.2-1.4-.5-2.7-1.7-1-.9-1.7-2-1.9-2.3-.2-.3 0-.5.1-.7l.5-.6'
          'c.2-.2.2-.3.3-.6.1-.2 0-.4 0-.6-.1-.2-.8-1.9-1.1-2.6-.3-.7-.6-.6-.8-.6h-.7c-.2 0-.6.1-1 .5-.3.3-1.2 1.2-1.2 2.9s1.2 3.4 1.4 3.6c.2.2 2.4 3.7 5.9 5.2.8.4 1.5.6 2 .7.8.3 1.6.2 2.2.1.7-.1 2-.8 2.3-1.6.3-.8.3-1.5.2-1.6-.1-.2-.3-.3-.7-.5z"/></svg>')


def head(title, desc, path, extra_ld=""):
    ld = ""
    if extra_ld:
        ld = '<script type="application/ld+json">%s</script>\n' % extra_ld
    return f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{SITE}{path}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="article">
<meta property="og:locale" content="ar_AR">
<meta property="og:url" content="{SITE}{path}">
<link rel="icon" href="/icon-192.png" type="image/png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Tajawal:wght@400;500;700;800&family=Noto+Kufi+Arabic:wght@400;600;700&family=Amiri:wght@400;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/fonts.css">
<link rel="stylesheet" href="/product-blog.css">
<link rel="stylesheet" href="/assets/mobile-fixes-v2.css">
<link rel="stylesheet" href="/assets/clauses.css">
<script defer src="/assets/mobile-menu.js"></script>
{ld}</head>
<body>
"""


def header():
    links = "".join('<a href="%s">%s</a>' % (h, t) for h, t in NAV)
    return f"""<header class="top">
 <div class="wrap bar"><button class="menu-btn" type="button" aria-label="القائمة" aria-expanded="false" aria-controls="sitenav"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 6h18M3 12h18M3 18h18"/></svg></button>
 <a class="logo" href="/index.html"><i>§</i><span class="bn"><b>عقود ونماذج إدارية</b><small>محامي عقود</small></span></a><a class="wa-head" href="https://wa.me/201094475294" target="_blank" rel="noopener" aria-label="تواصل واتساب">{WA_SVG}</a>
 <nav class="nav" id="sitenav">{links}</nav>
 </div>
</header>
"""


FOOTER = f"""<footer>
<p class="legal-note" style="max-width:46rem;margin:0 auto 12px;padding:0 16px;font-size:13.5px;line-height:1.85;color:#d7e0ee;text-align:center">هذا الموقع يقدّم نماذج ووثائق جاهزة للاستخدام ومحتوى تثقيفي عام، وليس استشارة قانونية أو رأيًا قانونيًا في واقعة معينة.</p>
 <div class="wrap">عقود ونماذج إدارية، نماذج وصياغة العقود · <a href="/index.html">المتجر</a> · <a href="/privacy/">الخصوصية</a> · <a href="/cookies/">الكوكيز</a> · <a href="/disclaimer/">إخلاء المسؤولية</a> · <a href="/terms/">الشروط</a> · <a href="/refund/">الاسترجاع والتسليم</a> · <a href="/contact/">اتصل بنا</a></div>
<p><a href="/about/">من نحن</a> · <a href="/all-templates.html">كل النماذج أبجديًا</a> · <a href="/clauses/">بنك البنود</a> · <a href="/explained/">شرح العقود</a></p><p class="rights" style="margin:14px 0 0;font-size:13.5px;color:#5a6b80">© ٢٠٢٦ محامي عقود — جميع الحقوق محفوظة</p>
</footer>
<a class="wafloat" href="https://wa.me/201094475294" aria-label="تواصل واتساب" title="تواصل واتساب"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15L2 22l5.2-1.4A10 10 0 1 0 12 2zm5.5 12.4c-.3-.2-1.7-.9-2-1s-.5-.1-.7.2-.8 1-.9 1.2-.3.2-.6.1a7.9 7.9 0 0 1-2.3-1.4 8.6 8.6 0 0 1-1.6-2c-.2-.3 0-.5.1-.6l.5-.6.3-.5v-.5l-.9-2.1c-.2-.5-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4a3.1 3.1 0 0 0-1 2.3 5.4 5.4 0 0 0 1.1 2.9 12 12 0 0 0 4.6 4.1 15 15 0 0 0 1.5.6 3.7 3.7 0 0 0 1.7.1 2.8 2.8 0 0 0 1.9-1.4c.2-.4.2-1 .1-1.1z"/></svg></a>
<script>
document.addEventListener('click',function(e){{
  var b=e.target.closest('.cl-copy'); if(!b) return;
  var box=document.getElementById(b.getAttribute('data-target')); if(!box) return;
  var txt=Array.prototype.map.call(box.querySelectorAll('p'),function(p){{return p.textContent.replace(/^[\\u0660-\\u0669]+\\.\\s*/,'').trim();}}).join('\\n\\n');
  var done=function(){{var o=b.textContent;b.textContent='تم النسخ';setTimeout(function(){{b.textContent=o;}},1600);}};
  if(navigator.clipboard&&navigator.clipboard.writeText){{navigator.clipboard.writeText(txt).then(done,done);}}else{{done();}}
}});
(function(){{
  var q=document.getElementById('clSearch'); if(!q) return;
  var cards=[].slice.call(document.querySelectorAll('[data-cl-card]'));
  var chips=[].slice.call(document.querySelectorAll('.cl-filter'));
  var cat='';
  function run(){{var v=q.value.trim();
    cards.forEach(function(c){{var ok=(!cat||c.getAttribute('data-cat')===cat)&&(!v||c.textContent.indexOf(v)>-1);c.style.display=ok?'':'none';}});}}
  q.addEventListener('input',run);
  chips.forEach(function(ch){{ch.addEventListener('click',function(){{
    var on=ch.getAttribute('aria-pressed')==='true';
    chips.forEach(function(o){{o.setAttribute('aria-pressed','false');}});
    if(!on){{ch.setAttribute('aria-pressed','true');cat=ch.getAttribute('data-cat');}}else{{cat='';}}
    run();}});}});
}})();
</script>
</body>
</html>
"""


DISC = ('<div class="wrap"><div class="cl-disclaimer">نماذج استرشادية للاستخدام المهني — '
        'تُراجع وتُكيّف على وقائع كل عقد قبل الاستخدام.</div></div>')


SHELL_NOTE = ('<div class="note"><p style="margin:6px 0 0"><a href="/which-contract.html">'
              'أي عقد أحتاج؟ جرّب دليل الاختيار</a></p>  نماذج إرشادية وليست استشارة قانونية.   </div>')

def page(title, desc, path, body, extra_ld="", disclaimer=False):
    if "</main>" in body:
        i = body.rfind("</main>")
        body = body[:i] + SHELL_NOTE + body[i:]
    return head(title, desc, path, extra_ld) + header() + body + (DISC if disclaimer else "") + FOOTER
