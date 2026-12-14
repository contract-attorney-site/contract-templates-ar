# -*- coding: utf-8 -*-
"""PDF من HTML عبر Chrome: طبقة نص نظيفة (مفيش # ولا كشيدة)، ومقاس الورقة صح."""
import os, re, subprocess, tempfile
RLM = '\u200f'
HARAKAT = re.compile(r'[\u064B-\u0652\u0670]')

def dh(s):
    return HARAKAT.sub('', s)

def dots(s):
    """يحط RLM حوالين النقط عشان ترتيب النقط والفاصلة يطلع صح فى طبقة النص."""
    return re.sub(r'(\.{4,})', r'\1' + RLM, s)

AR_DIGITS = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
DOTRUN = re.compile(r'\.{3,}')

def leader(width_mm):
    return '<span class="dli" style="width:%dmm"></span>' % width_mm

def fmt(s, dot_mm=1.9, cap=52):
    """هاركات + أرقام عربية-هندية + فاصلة عربية + شرطة قائد بدل النقط + esc."""
    s = dh(s).translate(AR_DIGITS).replace(',', '،')
    s = re.sub(r'\s+([،:؛])', r'\1', s)
    s = esc(s)
    # RLM بعد كل علامة ترقيم: يمنع pdftotext من حشر مسافة قبل الفاصلة/النقطتين
    s = re.sub(r'([،:؛])(?= |$)', r'\1' + RLM, s)
    return s

def esc(s):
    return (s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;'))

CSS_COMMON = '''
@page{size:%s;margin:0}
*{box-sizing:border-box}
html,body{margin:0;padding:0}
body{font-family:"Noto Naskh Arabic","Noto Sans Arabic","Noto Sans",sans-serif;color:#1B2A44;-webkit-print-color-adjust:exact}
.page{width:%s;height:%s;position:relative;background:#fff;padding:%s}
'''

def letter_html(l, orn=None):
    dots13 = '.............'
    paras = ''.join('<p class="b">%s</p>' % fmt(d) for d in l['paras'])
    return '''<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><style>%s
.b{font-size:13pt;line-height:1.9;margin:0 0 12pt;text-align:right}
h1{font-size:20pt;text-align:center;color:#12263A;margin:0 0 18pt;padding-bottom:3mm;border-bottom:1.2pt solid #B08D57;font-weight:700}
.f{font-size:11.5pt;margin:0 0 2.4mm;color:#5C6472;text-align:right}
.f b{color:#1B2A44;font-size:12.5pt}
.sub{font-size:12.5pt;font-weight:700;margin:6mm 0 5mm;padding:2.5mm 0;text-align:right}
.greet{font-size:13pt;font-weight:700;margin:14pt 0 3mm;text-align:right}
.sign{margin-top:9mm;padding-top:3mm;border-top:1px dashed #D9D2C2;font-size:11pt;color:#3C4658;text-align:right}
.sign div{margin:0 0 2mm}
.dli{display:inline-block;height:0;border-bottom:1.1pt dotted #7E879A;vertical-align:baseline;position:relative;top:-0.16em;margin:0 1.2mm}
</style>%s</head><body><div class="page">
<h1>%s</h1>
<p class="f">التاريخ %s / %s / %s</p>
<p class="f"><b>السيد/السيدة %s</b></p>
<p class="f">المسمى الوظيفي %s</p>
<p class="f">الجهة %s</p>
<p class="sub">الموضوع:%s %s</p>
<p class="greet">تحية طيبة وبعد،</p>
%s
<div class="sign"><div>الاسم %s</div><div>الصفة %s</div><div>التوقيع %s</div><div>التاريخ %s</div></div>
</div></body></html>''' % (CSS_COMMON % ('A4', '210mm', '297mm', '30mm 24mm 22mm 76mm'),
                             ('<style>.page{background:#FAF6EE url(file:///tmp/site/assets/letters/%s) left top/100%% 100%% no-repeat}</style>' % orn) if orn else '',
                             fmt(l['h1']), dots13, dots13, dots13, dots13, dots13, dots13,
                             RLM, fmt(l['subject']), paras,
                             dots13, dots13, dots13, dots13)

def cert_html(c, accent='#B08D57'):
    body = ''.join('<p class="b">%s</p>' % fmt(x) for x in c['body'])
    return '''<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><style>%s
.frame{position:absolute;inset:7mm;border:2.6pt double %s}
.frame2{position:absolute;inset:9.5mm;border:0.6pt solid %s;opacity:.45}
.inner{position:relative;display:flex;flex-direction:column;justify-content:space-between;height:100%%;padding:18mm 4mm 14mm}
.t{font-size:27pt;font-weight:700;text-align:center;color:#12263A;margin:2mm 0 1mm}
.s{font-size:11.5pt;text-align:center;color:#5C6472;margin:0 0 1mm}
.n{width:64%%;margin:2mm auto 5mm;border-bottom:0.9pt solid #C9B98A;height:12mm;position:relative}
.n span{position:absolute;left:0;right:0;bottom:1.5mm;text-align:center;font-size:15pt;color:#B9B0A0;letter-spacing:2pt}
.b{font-size:12.5pt;line-height:1.95;text-align:center;max-width:80%%;margin:0 auto 2.2mm}
.d{font-size:10.5pt;text-align:center;color:#5C6472;margin:3mm 0 0}
.sig{display:flex;justify-content:space-between;width:80%%;margin:0 auto}
.sig div{width:46%%;border-top:0.7pt solid #DCD5C4;padding-top:1.5mm;font-size:9.5pt;color:#5C6472}
.sig b{display:block;color:#1B2A44;font-size:10.5pt;margin-bottom:1mm}
.seal{position:absolute;left:16mm;bottom:14mm;width:24mm;height:24mm;border:1.2pt dashed %s;border-radius:50%%;display:flex;align-items:center;justify-content:center;font-size:8pt;color:%s}
</style></head><body><div class="page">
<div class="frame"></div><div class="frame2"></div>
<div class="inner">
<div class="t">%s</div>
<p class="s">تمنح هذه الشهادة إلى</p>
<div class="n"><span>.............................</span></div>
%s
<p class="d">تاريخ التحرير ............. / ............. / .............</p>
<div class="sig"><div><b>الجهة المانحة</b>الاسم .............<br>التوقيع .............</div>
<div><b>الجهة المستلمة</b>الاسم .............<br>التوقيع .............</div></div>
</div>
<div class="seal">الختم</div>
</div></body></html>''' % (CSS_COMMON % ('A4 landscape', '297mm', '210mm', '14mm 16mm'),
                             accent, accent, accent, accent,
                             esc(dh(c['subject'])), body)

def html_to_pdf(html, out_pdf):
    fd, path = tempfile.mkstemp(suffix='.html', dir='/tmp')
    os.close(fd)
    open(path, 'w', encoding='utf-8').write(html)
    subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--no-sandbox',
                    '--no-pdf-header-footer', '--print-to-pdf=' + out_pdf,
                    'file://' + path], check=True, stdout=subprocess.DEVNULL,
                   stderr=subprocess.DEVNULL, timeout=120)
    os.remove(path)
    return out_pdf
