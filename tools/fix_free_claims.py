import re, glob

LINE = 'التحميل مجاني بالكامل، والصياغة المخصصة خدمة منفصلة بأجر'
changed = []

def edit(path, pairs):
    s = open(path, encoding='utf-8').read()
    o = s
    for old, new in pairs:
        s = s.replace(old, new)
    if s != o:
        open(path, 'w', encoding='utf-8').write(s)
        changed.append(path)

# 1) catalog.html from the batch: drop the English switcher, fix the leftover old-name meta, add the free/paid line
s = open('catalog.html', encoding='utf-8').read()
span = r'<span\b[^>]*class="[^"]*langsw-cur[^"]*"[^>]*>.*?</span>'
anchor = r'<a\b[^>]*class="[^"]*langsw[^"]*"[^>]*>.*?</a>'
s = re.sub(r'(?:' + span + r'\s*' + anchor + r'|' + anchor + r'\s*' + span + r')', '', s, flags=re.S)
s = re.sub(span, '', s, flags=re.S)
s = re.sub(anchor, '', s, flags=re.S)
s = s.replace('نماذج عقود عربية جاهزة للتحميل', 'عقود ونماذج إدارية جاهزة للتحميل')
old_panel = '<span class="onn-sm">يكتبه المحامي من الصفر على وقائعك، وتدفع بعد استلامه وقبوله.</span>'
new_panel = ('<span class="onn-sm">يكتبه المحامي من الصفر على وقائعك، وتدفع بعد استلامه وقبوله.'
             '<br>' + LINE + '</span>')
assert old_panel in s
s = s.replace(old_panel, new_panel, 1)
open('catalog.html', 'w', encoding='utf-8').write(s)
changed.append('catalog.html')

# 2) index.html: chip + the same free/paid line under the custom block
edit('index.html', [
    ('<span>مجاني بالكامل</span>', '<span>التحميل مجاني</span>'),
    ('تستلمه وتراجعه أولًا.</p>', 'تستلمه وتراجعه أولًا.</p><p class="cmp">' + LINE + '</p>'),
])
# 3) the generator template that carries the same chip
edit('templates/catalog_shell.html', [('<span>مجاني بالكامل</span>', '<span>التحميل مجاني</span>')])

# 4) pages that claim the whole site is free
SITE_FREE_FOOTER = 'الموقع مجاني بالكامل، ولا يوجد أي دفع أو سلة شراء.'
for p in glob.glob('*.html') + glob.glob('*/*.html'):
    if p.startswith(('en/', 'build/', 'baseline/')):
        continue
    s = open(p, encoding='utf-8').read()
    o = s
    s = s.replace(SITE_FREE_FOOTER, 'التحميل مجاني، ولا يوجد أي دفع أو سلة شراء.')
    s = s.replace('الموقع مجاني بالكامل، والرد يصلك على بريدك الإلكتروني',
                  'التحميل مجاني، والرد يصلك على بريدك الإلكتروني')
    s = s.replace('الموقع مجاني بالكامل: لا يوجد دفع، ولا سلة شراء، ولا نطلب أي مبلغ في أي خطوة.',
                  'التحميل مجاني: لا يوجد دفع، ولا سلة شراء، ولا نطلب أي مبلغ في أي خطوة.')
    s = s.replace('الطلب مجاني بالكامل، ولا يوجد دفع ولا تسجيل حساب',
                  'تقديم الطلب مجاني، ولا يوجد تسجيل حساب')
    s = s.replace('الطلب مجاني بالكامل. اكتب اسم النموذج',
                  'تقديم الطلب مجاني. اكتب اسم النموذج')
    if s != o:
        open(p, 'w', encoding='utf-8').write(s)
        changed.append(p)

print('files changed:', len(changed))
for c in changed:
    print('  ', c)
left = []
for p in glob.glob('*.html') + glob.glob('*/*.html'):
    if p.startswith(('en/', 'build/', 'baseline/')):
        continue
    s = open(p, encoding='utf-8').read()
    if 'مجاني بالكامل' in s and LINE not in s:
        left.append(p)
print('remaining "مجاني بالكامل" without the clarifying line:', left)
print('langsw left in catalog.html:', 'langsw' in open('catalog.html', encoding='utf-8').read())
print('old name left in catalog.html:', 'عقود عربية' in open('catalog.html', encoding='utf-8').read())
