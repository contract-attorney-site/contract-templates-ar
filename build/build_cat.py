# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, '/tmp/site/build')
from common import *
import data_thanks as T, data_occasions as O, data_certs as C
import build_certs as _BC  # يضيف نغمات الشهادات إلى THEME
from build_letters import THEME, CAT_SLUG, CAT_NAME
ALL = T.THANKS + O.OCCASIONS + C.CERTS
GROUPS = [('thanks', 'خطابات الشكر', T.THANKS),
          ('occasions', 'مناسبات سعيدة', O.OCCASIONS),
          ('certs', 'شهادات تقدير (A4 أفقي)', C.CERTS)]

def card(l):
    accent, frame, ic = THEME[l['slug']]
    desc = l.get('excerpt') or l.get('body', [''])[0]
    return ('<a class="lt-card" href="%s.html" style="--lt-accent:%s;--lt-tint:#FBF7EC">'
            '<span class="ic">%s</span><span class="tx"><b>%s</b><small>%s</small>'
            '<span class="tagline">%s</span></span></a>'
            % (l['slug'], darken_until(accent), icon(ic), l['h1'], esc(desc), l['fine']))

def main():
    groups_html = ''
    for key, label, items in GROUPS:
        groups_html += ('<section class="lt-block" id="g-%s"><h2 class="lt-h2">%s <span>%d</span></h2>'
                        '<div class="lt-cards">%s</div></section>'
                        % (key, label, len(items), ''.join(card(i) for i in items)))
    body = '''
 <div class="crumbs"><a href="index.html" class="muted">المتجر</a> <span>/</span> <a href="/namadhij/">نماذج العقود حسب النوع</a> <span>/</span> %s</div>
 <div class="lt-cat-head">
   <p class="lt-kicker">%s ٢٨ نموذجًا · Word و PDF · مجاني</p>
   <h1>%s</h1>
   <p>خطابات تُرسل كما هي بعد تعبئة الاسم والتاريخ، وشهادات تُطبع على A4 أفقي. كل نص مكتوب ليُستخدم لا ليُقرأ فقط: مساحة للاسم والتاريخ، صيغة مختصرة للمراسلة النصية، وإرشادات قبل الإرسال.</p>
   <div class="lt-toolsbar"><a href="#g-thanks" class="on">خطابات الشكر (٨)</a><a href="#g-occasions">مناسبات سعيدة (١٤)</a><a href="#g-certs">شهادات تقدير (٦)</a></div>
 </div>
 %s
 <section class="lt-block"><h2>قبل أن ترسل</h2><ul>
   <li>املأ الاسم والتاريخ والمكان، واكتب «لا ينطبق» في أي خانة لا تخص حالتك بدل تركها فارغة.</li>
   <li>اذكر واقعة واحدة محددة؛ الخطاب الذي لا يذكر واقعة يبدو رسالة جاهزة أُرسلت للجميع.</li>
   <li>الشهادة تُطبع على A4 أفقي، والخطاب على A4 رأسي، وكلاهما بنص كامل على صفحته.</li>
   <li>هذه نماذج إرشادية وليست استشارة قانونية.</li>
 </ul></section>
''' % (CAT_NAME, icon('heart'), CAT_NAME, groups_html)
    title = 'خطابات الشكر والتهنئة: ٢٨ نموذجًا جاهزًا للطباعة | محامي عقود'
    desc = 'خطابات شكر وتهنئة وشهادات تقدير جاهزة للاستخدام: ٢٨ نموذجًا بنص كامل، مساحة للاسم والتاريخ، وتحميل Word و PDF مجانًا بدون تسجيل.'
    page = page_shell(CAT_SLUG, CAT_NAME, title, desc, 'arabiccontracts-category-og.jpg', body,
                      extra_css=letters_css_link())
    d = os.path.join(ROOT, 'namadhij', CAT_SLUG)
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(page)
    print('category page written')

if __name__ == '__main__':
    main()
