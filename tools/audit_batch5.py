#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""فحص ملفات الورد (الدفعة ٥: 161-200) — الأرقام اللي بتتقاس من غير فتح Word."""
import zipfile, os, re, glob, json, sys
import xml.etree.ElementTree as ET
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
PHONE = re.compile(r'(?:\+?20|0)?1[0125]\d{8}')

# أي تسمية لطرفين = الطرفين معرّفين. القاعدة القديمة (النص الحرفي «الطرف الأول/الثاني») كانت بتغلط.
PAIRS = [
    ('الطرف الأول', 'الطرف الثاني'), ('الطرف الاول', 'الطرف الثانى'),
    ('الطرف أ', 'الطرف ب'), ('الطرف ١', 'الطرف ٢'),
    ('الشركة', 'الموظف'), ('صاحب العمل', 'العامل'), ('صاحب العمل', 'المقاول'),
    ('البائع', 'المشتري'), ('المؤجر', 'المستأجر'), ('المالك', 'المستأجر'),
    ('المورد', 'العميل'), ('المورد', 'المشتري'), ('مقدم الخدمة', 'العميل'),
    ('الأستاذ', 'التلميذ'), ('المعلم', 'الطالب'), ('الطرفان', 'الطرفان'),
    ('الطرف الأول', 'الطرف الثاني'),
]
SINGLE = re.compile(r'^(طلب|إقرار|اقرار|كشف|محضر|توكيل|إشعار|اشعار|شهادة|مذكرة|خطاب|نموذج طلب|فاتورة)')


def parties_defined(text):
    t = text.replace('أ', 'ا').replace('إ', 'ا').replace('ى', 'ي')
    for a, b in PAIRS:
        aa = a.replace('أ', 'ا').replace('إ', 'ا').replace('ى', 'ي')
        bb = b.replace('أ', 'ا').replace('إ', 'ا').replace('ى', 'ي')
        if aa in t and bb in t:
            return True
    return False

def info(path):
    d = {'size': os.path.getsize(path)}
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        d['fonts_embedded'] = sum(1 for n in names if n.startswith('word/fonts/'))
        d['macros'] = any('vbaProject' in n for n in names)
        d['media'] = sum(1 for n in names if n.startswith('word/media/'))
        xml = z.read('word/document.xml').decode('utf-8', 'ignore')
        d['tables'] = xml.count('<w:tbl>')
        d['images_in_doc'] = xml.count('<w:drawing>')
        d['vanish'] = xml.count('<w:vanish')
        text = ''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', xml))
        d['chars'] = len(text)
        d['phone'] = bool(PHONE.search(text.replace(' ', '')))
        d['has_name'] = parties_defined(text)
        d['has_date'] = ('التاريخ' in text) or ('تاريخ التحرير' in text)
        d['has_sig'] = 'التوقيع' in text
        try:
            core = z.read('docProps/core.xml').decode('utf-8', 'ignore')
            d['title'] = re.search(r'<dc:title>([^<]*)', core).group(1) if '<dc:title>' in core else ''
            d['creator'] = re.search(r'<dc:creator>([^<]*)', core).group(1) if '<dc:creator>' in core else ''
        except KeyError:
            d['title'] = d['creator'] = ''
        d['sect'] = xml.count('<w:sectPr')
        d['page_break'] = xml.count('w:type="page"')
    return d

def main():
    files = sorted(glob.glob(os.path.join(ROOT, 'files', '*.docx')))
    rows = {}
    tot = {'n': len(files), 'no_font': 0, 'macros': 0, 'media': 0, 'vanish': 0, 'phone': 0,
           'no_name': 0, 'no_date': 0, 'no_sig': 0, 'small': 0, 'no_tables': 0, 'no_title': 0,
           'big': 0, 'blank_tail': 0}
    for f in files:
        b = os.path.basename(f)
        i = info(f); rows[b] = i
        tot['no_font'] += i['fonts_embedded'] == 0
        tot['macros'] += i['macros']
        tot['media'] += i['media'] > 0
        tot['vanish'] += i['vanish'] > 0
        tot['phone'] += i['phone']
        tot['no_name'] += not i['has_name']
        tot['no_date'] += not i['has_date']
        tot['no_sig'] += not i['has_sig']
        tot['small'] += i['size'] < 20480
        tot['no_tables'] += i['tables'] == 0
        tot['no_title'] += not i['title'].strip()
        tot['big'] += i['size'] > 300 * 1024
    print('ملفات: %d | بلا خط مدمج: %d | ماكرو: %d | فيها صور: %d | نص مخفي: %d | رقم تليفون: %d' %
          (tot['n'], tot['no_font'], tot['macros'], tot['media'], tot['vanish'], tot['phone']))
    print('بلا اسم الطرفين: %d | بلا تاريخ: %d | بلا توقيع: %d | أقل من ٢٠ك: %d | بلا جداول: %d | بلا Title: %d | أكبر من ٣٠٠ك: %d' %
          (tot['no_name'], tot['no_date'], tot['no_sig'], tot['small'], tot['no_tables'], tot['no_title'], tot['big']))
    sizes = sorted((i['size'], b) for b, i in rows.items())
    print('أصغر ٣: %s | أكبر ٣: %s' % (sizes[:3], sizes[-3:]))
    json.dump(rows, open('/tmp/batch5.json', 'w'), ensure_ascii=False)

if __name__ == '__main__':
    main()
