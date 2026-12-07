import re, glob, sys
LINE = 'التحميل مجاني بالكامل، والصياغة المخصصة خدمة منفصلة بأجر'
span = r'<span\b[^>]*class="[^"]*langsw-cur[^"]*"[^>]*>.*?</span>'
anchor = r'<a\b[^>]*class="[^"]*langsw[^"]*"[^>]*>.*?</a>'
BRAND = [('<b>عقود عربية</b><small>متجر نماذج العقود</small>', '<b>عقود ونماذج إدارية</b><small>محامي عقود</small>'),
         ('<span>عقود عربية | متجر نماذج العقود</span>', '<span>عقود ونماذج إدارية | محامي عقود</span>'),
         ('© عقود عربية.', '© عقود ونماذج إدارية.'), ('الموقع الرئيسي: عقود عربية', 'الموقع الرئيسي: عقود ونماذج إدارية'),
         ('عقود عربية، نماذج وصياغة العقود', 'عقود ونماذج إدارية، نماذج وصياغة العقود'),
         (' | عقود عربية', ' | محامي عقود'), ('content="عقود عربية"', 'content="عقود ونماذج إدارية"'),
         ('"name": "عقود عربية"', '"name": "عقود ونماذج إدارية"'), ('نماذج عقود عربية', 'عقود ونماذج إدارية')]
FREE = [('الموقع مجاني بالكامل، ولا يوجد أي دفع أو سلة شراء.', 'التحميل مجاني، ولا يوجد أي دفع أو سلة شراء.'),
        ('الموقع مجاني بالكامل، والرد يصلك على بريدك الإلكتروني', 'التحميل مجاني، والرد يصلك على بريدك الإلكتروني'),
        ('الموقع مجاني بالكامل: لا يوجد دفع، ولا سلة شراء، ولا نطلب أي مبلغ في أي خطوة.', 'التحميل مجاني: لا يوجد دفع، ولا سلة شراء، ولا نطلب أي مبلغ في أي خطوة.'),
        ('الطلب مجاني بالكامل، ولا يوجد دفع ولا تسجيل حساب', 'تقديم الطلب مجاني، ولا يوجد تسجيل حساب'),
        ('الطلب مجاني بالكامل. اكتب اسم النموذج', 'تقديم الطلب مجاني. اكتب اسم النموذج'),
        ('<span>مجاني بالكامل</span>', '<span>التحميل مجاني</span>')]
files = [p for p in glob.glob('**/*.html', recursive=True) if not p.startswith(('en/', 'build/', 'baseline/'))]
n = 0
for p in files:
    s = open(p, encoding='utf-8').read(); o = s
    s = re.sub(r'(?:' + span + r'\s*' + anchor + r'|' + anchor + r'\s*' + span + r')', '', s, flags=re.S)
    s = re.sub(span, '', s, flags=re.S); s = re.sub(anchor, '', s, flags=re.S)
    for a, b in BRAND + FREE: s = s.replace(a, b)
    s = s.replace('عقود عربية', 'محامي عقود')
    if s != o:
        open(p, 'w', encoding='utf-8').write(s); n += 1
# the requested line under the custom block
for p, marker in (('catalog.html', '<span class="onn-sm">يكتبه المحامي من الصفر على وقائعك، وتدفع بعد استلامه وقبوله.</span>'),
                  ('index.html', 'تستلمه وتراجعه أولًا.</p>')):
    if not p or not __import__('os').path.exists(p): continue
    s = open(p, encoding='utf-8').read()
    if LINE in s: continue
    if marker in s:
        add = ('<br>' + LINE) if p == 'catalog.html' else ('<p class="cmp">' + LINE + '</p>')
        s = s.replace(marker, marker + add, 1)
        open(p, 'w', encoding='utf-8').write(s); n += 1
# show-more button must stay visible (home-ds.css hides #more with !important)
s = open('catalog.html', encoding='utf-8').read()
if '.morebtn#more' not in s:
    s = s.replace('.morebtn:hover{background:#0a234c}', '.morebtn:hover{background:#0a234c}\n.morebtn#more{display:inline-flex!important}', 1)
    open('catalog.html', 'w', encoding='utf-8').write(s)
print('files fixed:', n)
for p in ('catalog.html', 'index.html'):
    s = open(p, encoding='utf-8').read()
    print(p, '| langsw-anchor:', len(re.findall(anchor, s)), '| old name:', s.count('عقود عربية'),
          '| free line:', LINE in s, '| morebtn rule:', '.morebtn#more' in s)
