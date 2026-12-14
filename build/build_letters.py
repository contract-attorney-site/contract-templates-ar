# -*- coding: utf-8 -*-
import sys, os, json
sys.path.insert(0, '/tmp/site/build')
from common import *
import data_thanks as T, data_occasions as O

LETTERS = T.THANKS + O.OCCASIONS
BY = {l['slug']: l for l in LETTERS}

# نغمة كل مناسبة: لون تمييز + إطار + رمز
THEME = {
 'thank-you-letter-employee':          ('#8A6D3B', 'line',    'star'),
 'thank-you-letter-customer':          ('#8A6D3B', 'line',    'heart'),
 'thank-you-letter-supplier':          ('#5B6B3A', 'line',    'briefcase'),
 'thank-you-letter-partner':           ('#5A4B7A', 'line',    'handshake'),
 'thank-you-letter-after-interview':   ('#3A4A5C', 'line',    'chat'),
 'thank-you-letter-external-body':     ('#2F4858', 'line',    'building'),
 'thank-you-letter-team':              ('#4A5568', 'line',    'users'),
 'thank-you-letter-employee-departure':('#6B5B4A', 'line',    'door'),
 'congratulations-letter-promotion':   ('#12263A', 'corners', 'briefcase'),
 'congratulations-letter-new-business':('#8A5A2B', 'band',    'store'),
 'congratulations-letter-graduation':  ('#2F4858', 'corners', 'cap'),
 'congratulations-letter-wedding':     ('#6E4B57', 'arch',    'rings'),
 'congratulations-letter-newborn':     ('#5C7A6B', 'dots',    'star'),
 'congratulations-letter-return-from-travel':('#35607A','band','plane'),
 'congratulations-letter-eid-al-fitr': ('#1F6F5C', 'band',    'crescent'),
 'congratulations-letter-eid-al-adha': ('#2C6B4F', 'arch',    'crescent'),
 'congratulations-letter-national-day':('#2E5B3E', 'band',    'flag'),
 'congratulations-letter-ramadan':     ('#3B4A6B', 'arch',    'lantern'),
 'congratulations-letter-success':     ('#2C6E49', 'corners', 'trophy'),
 'congratulations-letter-new-partnership':('#5A4B7A','line',  'handshake'),
 'congratulations-letter-new-position':('#3A4A5C', 'corners', 'badge'),
 'congratulations-letter-company-anniversary':('#7A6233','band','building'),
}
ORN = {
 'congratulations-letter-wedding': 'orn-wedding.jpg',
 'congratulations-letter-newborn': 'orn-newborn-page.jpg',
 'congratulations-letter-graduation': 'orn-graduation-page.jpg',
 'congratulations-letter-eid-al-fitr': 'orn-eid-page.jpg',
 'congratulations-letter-eid-al-adha': 'orn-eid-page.jpg',
 'congratulations-letter-ramadan': 'orn-ramadan-page.jpg',
 'congratulations-letter-national-day': 'orn-national-day-page.jpg',
}
CAT_SLUG = 'thanks-congrats'
CAT_NAME = 'خطابات الشكر والتهنئة'

def title_tag(h1):
    t = 'نموذج ' + h1 + ' | محامي عقود'
    if len(t) < 40:
        t = 'نموذج ' + h1 + ' جاهز للتعديل | محامي عقود'
    return t

def build_docx(l):
    from docx import Document
    doc = Document()
    doc_setup(doc)
    add_title(doc, 'نموذج ' + l['h1'])
    add_par(doc, 'التاريخ ............. / ............. / .............', size=11.5, color='5C6472')
    add_par(doc, 'السيد/السيدة ............. ', bold=True, size=13.5)
    add_par(doc, 'المسمى الوظيفي .............', size=11.5, color='5C6472')
    add_par(doc, 'الجهة .............', size=11.5, color='5C6472')
    add_par(doc, 'الموضوع: ' + l['subject'], bold=True, size=12.5)
    add_par(doc, 'تحية طيبة وبعد،', bold=True)
    import print_pdf as PP0
    for p in l['paras']:
        add_par(doc, PP0.dh(p), align='just', line=1.9, space_after=10)
    add_par(doc, '', space_after=2)
    add_par(doc, 'الاسم .............', size=11.5)
    add_par(doc, 'الصفة .............', size=11.5)
    add_par(doc, 'التوقيع .............', size=11.5)
    add_par(doc, 'التاريخ .............', size=11.5)
    out = os.path.join(ROOT, 'files', l['slug'] + '.docx')
    doc.save(out)
    return out

def build_page(l):
    slug = l['slug']
    accent, frame, ic = THEME[slug]
    accent = darken_until(accent)
    dh = sha8(os.path.join(ROOT, 'files', slug + '.docx'))
    ph = sha8(os.path.join(ROOT, 'files', slug + '.pdf'))
    title = title_tag(l['h1'])
    lede = '%s — نص كامل جاهز للاستخدام بعد تعبئة الفراغات، ومعه صيغة مختصرة للمراسلة.' % l['h1']
    dl = ('<a id="ac-herocta" class="ac-btn ac-btn--primary" href="/files/%s.docx?v=%s" download>'
          '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3.5v11.2m0 0l-4.2-4.2M12 14.7l4.2-4.2M4.5 19.5h15"/></svg>'
          '<span>تحميل Word<small>مجانًا · بدون تسجيل</small></span></a>'
          '<a class="ac-btn ac-btn--secondary" href="/files/%s.pdf?v=%s" download>'
          '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3.5v11.2m0 0l-4.2-4.2M12 14.7l4.2-4.2M4.5 19.5h15"/></svg>'
          '<span>تحميل PDF<small>مجانًا · بدون تسجيل</small></span></a>') % (slug, dh, slug, ph)
    import print_pdf as PP0
    paras = '\n'.join('<p>%s</p>' % PP0.dh(p) for p in l['paras'])
    sign = ('<div class="lt-sign"><div><span>الاسم</span><b>الاسم: .............</b></div>'
            '<div><span>الصفة</span><b>الصفة: .............</b></div>'
            '<div><span>التوقيع</span><b>التوقيع: .............</b></div>'
            '<div><span>التاريخ</span><b>التاريخ: .............</b></div></div>')
    tips = '\n'.join('<li>%s</li>' % t for t in l['tips'])
    faq = '\n'.join('<details><summary>%s</summary><p>%s</p></details>' % (q, a) for q, a in l['faq'])
    rel = ''.join(
        '<a class="lt-card" href="%s.html">%s<span class="tx"><b>%s</b><small>%s</small>'
        '<span class="tagline">%s</span></span></a>'
        % (r, '<span class="ic">%s</span>' % icon(THEME[r][2]),
           BY[r]['h1'], BY[r]['card_desc'][:72], BY[r]['fine'])
        for r in l['related'])
    body = '''
 <div class="crumbs"><a href="index.html" class="muted">المتجر</a> <span>/</span> <a href="/namadhij/%s/">%s</a> <span>/</span> %s</div>
 <section class="lt-hero">
   <p class="lt-kicker">%s %s · %s</p>
   <h1>%s<span class="kind k-form">نموذج</span></h1>
   <p class="lt-lede">%s</p>
   <div class="ac-dl lt-dl" role="group" aria-label="تحميل الخطاب">%s</div>
   <div class="lt-tools">
     <button type="button" class="ac-btn ac-btn--sm ac-btn--secondary" data-copy-text="1">نسخ النص</button>
     <button type="button" class="ac-btn ac-btn--sm ac-btn--secondary" data-print="1">اطبع</button>
     <button type="button" class="ac-btn ac-btn--sm ac-btn--secondary fav-btn" data-fav="%s" aria-pressed="false"><span class="fav-ic" aria-hidden="true">♡</span><span class="fav-txt">المفضلة</span></button>
     <a class="ac-btn ac-btn--sm ac-btn--ghost" href="/namadhij/%s/">كل الخطابات</a>
   </div>
   <p class="lt-note">مجاني — بدون حساب ولا بريد · النص كامل على الصفحة · قابل للتعديل على بياناتك · للاستخدام الشخصي</p>
 </section>

 <div class="lt-stage lt-f-%s" style="--lt-accent:%s;--lt-tint:#FBF7EC">
   <div class="lt-sheet">
     <div class="lt-frame" aria-hidden="true"></div>
     <div id="contract-fulltext">
       <p class="lt-date">التاريخ ............. / ............. / .............</p>
       <p class="lt-to">السيد/السيدة ............. </p>
       <p class="lt-role">المسمى الوظيفي ............. </p>
       <p class="lt-org">الجهة ............. </p>
       <p class="lt-subject"><b>الموضوع:</b> %s</p>
       <p class="lt-greet">تحية طيبة وبعد،</p>
       %s
       %s
     </div>
   </div>
 </div>

 <section class="lt-block"><h2>إرشادات التعبئة</h2><ul>%s</ul></section>
 <section class="lt-block"><h2>صيغة مختصرة للمراسلة النصية</h2><p class="lt-short">%s</p></section>
 <section class="lt-block lt-faq"><h2>أسئلة متكررة</h2>%s</section>
 <section class="lt-block" style="--lt-accent:%s;--lt-tint:#FBF7EC"><h2>خطابات ذات صلة</h2><div class="lt-cards">%s</div></section>
''' % (CAT_SLUG, CAT_NAME, esc(l['h1']), icon(ic), CAT_NAME, l['fine'], esc(l['h1']), esc(lede), dl,
       slug, CAT_SLUG, frame, accent, esc(l['subject']), paras, sign, tips, esc(l['short']), faq, accent, rel)
    extra = letters_css_link()
    if slug in ORN:
        extra += ('<style>.lt-sheet{background:#FAF6EE url(/assets/letters/%s) left top/100%% 100%% no-repeat;'
                  'padding:30mm 24mm 24mm 76mm}'
                  '.lt-sheet #contract-fulltext{position:relative;z-index:2;background:transparent!important;border:0!important;box-shadow:none!important;border-radius:0!important;padding:0!important;margin:0!important}'
                  '.lt-sheet .lt-subject{background:transparent;border-inline-start:0}'
                  '.lt-ornband{display:none}'
                  '@media(max-width:760px){.lt-sheet{background:#FAF6EE!important;padding:0 16px 22px!important}'
                  '.lt-ornband{display:block;height:185px;margin:0 -16px 16px;background:url(/assets/letters/%s-band.jpg) top center no-repeat;'
                  'background-size:100%% auto;-webkit-mask-image:linear-gradient(to bottom,#000 50%%,transparent 100%%);'
                  'mask-image:linear-gradient(to bottom,#000 50%%,transparent 100%%)}'
                  '.lt-sheet #contract-fulltext{font-size:15.5px}.lt-sheet #contract-fulltext>*{background:transparent!important}}'
                  '</style>' % (ORN[slug], ORN[slug].replace('.jpg','')))
    if slug in ORN:
        body = body.replace('<div class="lt-sheet">', '<div class="lt-sheet"><div class="lt-ornband" aria-hidden="true"></div>', 1)
    return page_shell(slug, l['h1'], title, l['meta_desc'], slug + '-og.jpg', body, extra_css=extra)

def main():
    os.makedirs(os.path.join(ROOT, 'files'), exist_ok=True)
    for l in LETTERS:
        docx = build_docx(l)
        import print_pdf as PP
        pdf = PP.html_to_pdf(PP.letter_html(l), os.path.join(ROOT, 'files', l['slug'] + '.pdf'))
        prev = os.path.join(ROOT, 'assets/preview', l['slug'] + '-page1-v4.webp')
        make_preview(pdf, prev)
        accent = darken_until(THEME[l['slug']][0])
        make_og(prev, os.path.join(ROOT, 'og', l['slug'] + '-og.jpg'), l['h1'], accent)
        open(os.path.join(ROOT, l['slug'] + '.html'), 'w', encoding='utf-8').write(build_page(l))
        print('ok', l['slug'])
    print('letters', len(LETTERS))

if __name__ == '__main__':
    main()
