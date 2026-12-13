# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, '/tmp/site/build')
from common import *
import data_certs as D
from data_thanks import THANKS
from data_occasions import OCCASIONS
from build_letters import THEME, CAT_SLUG, CAT_NAME, title_tag
CERTS = D.CERTS
ALL = {l['slug']: l for l in THANKS + OCCASIONS + CERTS}
CTHEME = {
 'certificate-of-appreciation':    ('#7A6233', 'line',    'star'),
 'certificate-employee-thanks':    ('#8A6D3B', 'corners', 'heart'),
 'certificate-training-completion':('#2F4858', 'band',    'cap'),
 'certificate-event-participation':('#35607A', 'dots',    'flag'),
 'certificate-performance-excellence':('#2C6E49','arch',  'trophy'),
 'certificate-retiree-honor':      ('#5A4B7A', 'line',    'medal'),
}
for k, v in CTHEME.items():
    THEME[k] = v

def pg_borders(doc, color='B08D57'):
    from docx.oxml import OxmlElement
    sectPr = doc.sections[0]._sectPr
    pgs = OxmlElement('w:pgBorders'); pgs.set(qn('w:offsetFrom'), 'page')
    for edge in ('top', 'left', 'bottom', 'right'):
        e = OxmlElement('w:' + edge)
        e.set(qn('w:val'), 'double'); e.set(qn('w:sz'), '18')
        e.set(qn('w:space'), '20'); e.set(qn('w:color'), color)
        pgs.append(e)
    sectPr.append(pgs)

def build_docx(c):
    from docx import Document
    doc = Document()
    doc_setup(doc, landscape=True)
    pg_borders(doc)
    add_par(doc, '', size=6, space_after=2)
    add_par(doc, __import__('print_pdf').dh(c['subject']), size=34, bold=True, align='center', color='12263A', space_after=6)
    add_par(doc, 'تمنح هذه الشهادة إلى', size=13, align='center', color='5C6472', space_after=8)
    pn = add_par(doc, '.............................................', size=26, bold=True, align='center', color='12263A', space_after=12)
    pn.paragraph_format.left_indent = Cm(6.5)
    pn.paragraph_format.right_indent = Cm(6.5)
    pPr = pn._p.get_or_add_pPr()
    pbdr = OxmlElement('w:pBdr'); bb = OxmlElement('w:bottom')
    bb.set(qn('w:val'), 'single'); bb.set(qn('w:sz'), '6'); bb.set(qn('w:space'), '4'); bb.set(qn('w:color'), 'C9B98A')
    pbdr.append(bb); pPr.append(pbdr)
    import print_pdf as PP
    for line in c['body']:
        add_par(doc, PP.dh(line), size=13, align='center', line=1.9, space_after=6)
    add_par(doc, 'تاريخ التحرير ............. / ............. / .............', size=11.5, align='center', color='5C6472', space_after=14)
    t = add_table(doc, [['الجهة المانحة', 'الجهة المستلمة'],
                        ['الاسم: .............', 'الاسم: .............'],
                        ['التوقيع: .............', 'التوقيع: .............']], header=True, widths=[12.5, 12.5])
    add_par(doc, '', size=4, space_after=4)
    ps = add_par(doc, 'الختم', size=11, align='center', color='8C8577', space_after=6)
    ps.paragraph_format.left_indent = Cm(12)
    ps.paragraph_format.right_indent = Cm(12)
    pPr2 = ps._p.get_or_add_pPr()
    pb2 = OxmlElement('w:pBdr')
    for edge in ('top', 'left', 'bottom', 'right'):
        e = OxmlElement('w:' + edge)
        e.set(qn('w:val'), 'dashed'); e.set(qn('w:sz'), '6'); e.set(qn('w:space'), '6'); e.set(qn('w:color'), 'C9B98A')
        pb2.append(e)
    pPr2.append(pb2)
    out = os.path.join(ROOT, 'files', c['slug'] + '.docx')
    doc.save(out)
    return out

def build_page(c):
    slug = c['slug']; accent, frame, ic = THEME[slug]; accent = darken_until(accent)
    dh = sha8(os.path.join(ROOT, 'files', slug + '.docx'))
    ph = sha8(os.path.join(ROOT, 'files', slug + '.pdf'))
    title = title_tag(c['h1'])
    lede = '%s — ورقة A4 أفقية جاهزة للطباعة، بعد تعبئة الاسم والتاريخ والتوقيع.' % c['h1']
    dl = ('<a id="ac-herocta" class="ac-btn ac-btn--primary" href="/files/%s.docx?v=%s" download>'
          '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3.5v11.2m0 0l-4.2-4.2M12 14.7l4.2-4.2M4.5 19.5h15"/></svg>'
          '<span>تحميل Word<small>مجانًا · بدون تسجيل</small></span></a>'
          '<a class="ac-btn ac-btn--secondary" href="/files/%s.pdf?v=%s" download>'
          '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3.5v11.2m0 0l-4.2-4.2M12 14.7l4.2-4.2M4.5 19.5h15"/></svg>'
          '<span>تحميل PDF<small>مجانًا · بدون تسجيل</small></span></a>') % (slug, dh, slug, ph)
    body_lines = '\n'.join('<p class="lt-cert-body">%s</p>' % l for l in c['body'])
    tips = '\n'.join('<li>%s</li>' % t for t in c['tips'])
    faq = '\n'.join('<details><summary>%s</summary><p>%s</p></details>' % (q, a) for q, a in c['faq'])
    rel = ''.join('<a class="lt-card" href="%s.html"><span class="ic">%s</span><span class="tx"><b>%s</b>'
                  '<small>%s</small><span class="tagline">%s</span></span></a>'
                  % (r, icon(THEME[r][2]), ALL[r]['h1'], ALL[r]['card_desc'][:72], ALL[r]['fine'])
                  for r in c['related'])
    body = '''
 <div class="crumbs"><a href="index.html" class="muted">المتجر</a> <span>/</span> <a href="/namadhij/%s/">%s</a> <span>/</span> %s</div>
 <section class="lt-hero">
   <p class="lt-kicker">%s شهادات تقدير · A4 أفقي</p>
   <h1>%s<span class="kind k-form">شهادة</span></h1>
   <p class="lt-lede">%s</p>
   <div class="ac-dl lt-dl" role="group" aria-label="تحميل الشهادة">%s</div>
   <div class="lt-tools">
     <button type="button" class="ac-btn ac-btn--sm ac-btn--secondary" data-copy-text="1">نسخ النص</button>
     <button type="button" class="ac-btn ac-btn--sm ac-btn--secondary" data-print="1">اطبع</button>
     <button type="button" class="ac-btn ac-btn--sm ac-btn--secondary fav-btn" data-fav="%s" aria-pressed="false"><span class="fav-ic" aria-hidden="true">♡</span><span class="fav-txt">المفضلة</span></button>
     <a class="ac-btn ac-btn--sm ac-btn--ghost" href="/namadhij/%s/">كل الخطابات والشهادات</a>
   </div>
   <p class="lt-note">مقاس A4 أفقي (Landscape) · مجاني بدون حساب · Word و PDF · النص كامل على الصفحة</p>
 </section>

 <div class="lt-stage lt-stage--cert lt-f-%s" style="--lt-accent:%s;--lt-tint:#FBF7EC">
   <div class="lt-cert">
     <div class="lt-frame" aria-hidden="true"></div>
     <div class="lt-cert-seal" aria-hidden="true">%s<span class="sr">الختم</span></div>
     <div id="contract-fulltext">
       <h2 class="lt-cert-title">%s</h2>
       <p class="lt-cert-sub">تُمنح هذه الشهادة</p>
       <p class="lt-cert-give">إلى</p>
       <p class="lt-cert-name">.............</p>
       %s
       <p class="lt-cert-date">حُررت في: ............. / ............. / .............</p>
       <div class="lt-cert-sig">
         <div><b>الجهة المانحة</b>الاسم: ............. التوقيع: .............</div>
         <div><b>الجهة المستلمة</b>الاسم: ............. التوقيع: .............</div>
       </div>
     </div>
   </div>
 </div>

 <section class="lt-block"><h2>إرشادات الطباعة والتعبئة</h2><ul>%s</ul></section>
 <section class="lt-block lt-faq"><h2>أسئلة متكررة</h2>%s</section>
 <section class="lt-block" style="--lt-accent:%s;--lt-tint:#FBF7EC"><h2>شهادات ذات صلة</h2><div class="lt-cards">%s</div></section>
''' % (CAT_SLUG, CAT_NAME, esc(c['h1']), icon(ic), esc(c['h1']), esc(lede), dl, slug, CAT_SLUG,
       frame, accent, icon('seal'), esc(c['subject']), body_lines, tips, faq, accent, rel)
    return page_shell(slug, c['h1'], title, c['meta_desc'], slug + '-og.jpg', body, extra_css=letters_css_link())

def main():
    for c in CERTS:
        docx = build_docx(c)
        import print_pdf as PP
        pdf = PP.html_to_pdf(PP.cert_html(c, darken_until(THEME[c['slug']][0])),
                             os.path.join(ROOT, 'files', c['slug'] + '.pdf'))
        prev = os.path.join(ROOT, 'assets/preview', c['slug'] + '-page1-v4.webp')
        make_preview(pdf, prev, w=900, h=636, dpi=140)
        accent = darken_until(THEME[c['slug']][0])
        make_og(prev, os.path.join(ROOT, 'og', c['slug'] + '-og.jpg'), c['h1'], accent)
        open(os.path.join(ROOT, c['slug'] + '.html'), 'w', encoding='utf-8').write(build_page(c))
        print('ok', c['slug'])

if __name__ == '__main__':
    main()
