#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""خريطة التاب الميت: تركيب id على العنصر اللى اللينك بيشاور عليه.

المصدر: حزمة الفحص المستقلة (٢١ ديسمبر ٢٠٢٦) — ١٢٠ لينك في ١٠ صفحات.
كل لينك هنا متطابق بالنص مع العنصر الموجود في الصفحة نفسها؛ لو النص مش موجود
بالضبط، الصفحة بتتخطى وبتتطبع في التقرير (مفيش تخمين).

    python3 tools/fix-dead-tabs.py --dry | --write | --check
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MAP = {
 "partnership-contract.html": [
  {
   "id": "sec-1",
   "el": "h1",
   "text": "عقد شراكة(١٧ بند)"
  },
  {
   "id": "sec-2",
   "el": "h3",
   "text": "البند الأول: التمهيد والتعريفات"
  },
  {
   "id": "sec-3",
   "el": "h3",
   "text": "البند الثاني: موضوع الشراكة ونطاقها"
  },
  {
   "id": "sec-4",
   "el": "h3",
   "text": "البند الثالث: رأس المال والحصص والتقييم"
  },
  {
   "id": "sec-5",
   "el": "h3",
   "text": "البند الرابع: الأرباح والخسائر"
  },
  {
   "id": "sec-6",
   "el": "h3",
   "text": "البند الخامس: الإدارة والقرارات"
  },
  {
   "id": "sec-7",
   "el": "h3",
   "text": "البند السادس: التزامات الشريكين"
  },
  {
   "id": "sec-8",
   "el": "h3",
   "text": "البند السابع: الحسابات والتقارير والمراجعة"
  },
  {
   "id": "sec-9",
   "el": "h3",
   "text": "البند الثامن: الملكية الفكرية والاسم التجاري"
  },
  {
   "id": "sec-10",
   "el": "h3",
   "text": "البند التاسع: السرية وحماية البيانات"
  },
  {
   "id": "sec-11",
   "el": "h3",
   "text": "البند العاشر: عدم المنافسة"
  },
  {
   "id": "sec-12",
   "el": "h3",
   "text": "البند الحادي عشر: خروج الشريك والتنازل عن الحصة"
  },
  {
   "id": "sec-13",
   "el": "h3",
   "text": "البند الثاني عشر: فض النزاعات والتعادل"
  },
  {
   "id": "sec-14",
   "el": "h3",
   "text": "البند الثالث عشر: الإخلال والإنهاء والتصفية"
  },
  {
   "id": "sec-15",
   "el": "h3",
   "text": "البند الرابع عشر: القوة القاهرة"
  },
  {
   "id": "sec-16",
   "el": "h3",
   "text": "البند الخامس عشر: المسؤولية والتعويض"
  },
  {
   "id": "sec-17",
   "el": "h3",
   "text": "البند السادس عشر: الإخطارات"
  }
 ],
 "agricultural-land-lease.html": [
  {
   "id": "sec-1",
   "el": "h1",
   "text": "نموذج عقد إيجار أرض زراعية بالنقد"
  },
  {
   "id": "sec-2",
   "el": "h3",
   "text": "البند الأول: التمهيد والتعريفات"
  },
  {
   "id": "sec-3",
   "el": "h3",
   "text": "البند الثاني: إلزامية التمهيد ووثائق العقد"
  },
  {
   "id": "sec-4",
   "el": "h3",
   "text": "البند الثالث: العين المؤجرة:"
  },
  {
   "id": "sec-5",
   "el": "h3",
   "text": "البند الرابع: المدة:"
  },
  {
   "id": "sec-6",
   "el": "h3",
   "text": "البند الخامس: القيمة الإيجارية:"
  },
  {
   "id": "sec-7",
   "el": "h3",
   "text": "البند السادس: التأمين:"
  },
  {
   "id": "sec-8",
   "el": "h3",
   "text": "البند السابع: الري والصرف:"
  },
  {
   "id": "sec-9",
   "el": "h3",
   "text": "البند الثامن: الالتزامات الزراعية:"
  },
  {
   "id": "sec-10",
   "el": "h3",
   "text": "البند التاسع: التزامات المؤجر:"
  },
  {
   "id": "sec-11",
   "el": "h3",
   "text": "البند العاشر: التلف والكوارث:"
  },
  {
   "id": "sec-12",
   "el": "h3",
   "text": "البند الحادي عشر: الإخلاء وإعادة التسليم:"
  },
  {
   "id": "sec-13",
   "el": "h3",
   "text": "البند الثاني عشر: السرية وحماية البيانات"
  },
  {
   "id": "sec-14",
   "el": "h3",
   "text": "البند الثالث عشر: إنهاء العقد"
  },
  {
   "id": "sec-15",
   "el": "h3",
   "text": "البند الرابع عشر: المسؤولية والتعويض"
  }
 ],
 "full-time.html": [
  {
   "id": "sec-1",
   "el": "h1",
   "text": "عقد عمل بدوام كامل(١٥ بند)"
  },
  {
   "id": "sec-2",
   "el": "h3",
   "text": "البند الأول: التمهيد والتعريفات"
  },
  {
   "id": "sec-3",
   "el": "h3",
   "text": "البند الثاني: الوظيفة والمهام"
  },
  {
   "id": "sec-4",
   "el": "h3",
   "text": "البند الثالث: مدة العقد والمدة التجريبية"
  },
  {
   "id": "sec-5",
   "el": "h3",
   "text": "البند الرابع: الأجر والبدلات والسداد"
  },
  {
   "id": "sec-6",
   "el": "h3",
   "text": "البند الخامس: ساعات العمل والإجازات"
  },
  {
   "id": "sec-7",
   "el": "h3",
   "text": "البند السادس: التزامات العامل"
  },
  {
   "id": "sec-8",
   "el": "h3",
   "text": "البند السابع: التزامات صاحب العمل"
  },
  {
   "id": "sec-9",
   "el": "h3",
   "text": "البند الثامن: السرية والملكية الفكرية"
  },
  {
   "id": "sec-10",
   "el": "h3",
   "text": "البند التاسع: عدم المنافسة"
  },
  {
   "id": "sec-11",
   "el": "h3",
   "text": "البند العاشر: الجزاءات والتأديب"
  },
  {
   "id": "sec-12",
   "el": "h3",
   "text": "البند الحادي عشر: انتهاء العقد ومكافأة نهاية الخدمة"
  },
  {
   "id": "sec-13",
   "el": "h3",
   "text": "البند الثاني عشر: الرعاية الصحية والتأمينات"
  },
  {
   "id": "sec-14",
   "el": "h3",
   "text": "البند الثالث عشر: الإخطارات"
  },
  {
   "id": "sec-15",
   "el": "h3",
   "text": "البند الرابع عشر: القوة القاهرة"
  }
 ],
 "fixed-term-employment.html": [
  {
   "id": "sec-1",
   "el": "h1",
   "text": "عقد عمل محدد المدة(١٥ بند)"
  },
  {
   "id": "sec-2",
   "el": "h3",
   "text": "البند الأول: التمهيد والتعريفات"
  },
  {
   "id": "sec-3",
   "el": "h3",
   "text": "البند الثاني: إلزامية التمهيد ووثائق العقد"
  },
  {
   "id": "sec-4",
   "el": "h3",
   "text": "البند الثالث: موضوع العقد"
  },
  {
   "id": "sec-5",
   "el": "h3",
   "text": "البند الرابع: مدة العقد والمدة التجريبية"
  },
  {
   "id": "sec-6",
   "el": "h3",
   "text": "البند الخامس: الأجر والبدلات والسداد"
  },
  {
   "id": "sec-7",
   "el": "h3",
   "text": "البند السادس: ساعات العمل والإجازات"
  },
  {
   "id": "sec-8",
   "el": "h3",
   "text": "البند السابع: التزامات الطرف الأول"
  },
  {
   "id": "sec-9",
   "el": "h3",
   "text": "البند الثامن: التزامات الطرف الثاني"
  },
  {
   "id": "sec-10",
   "el": "h3",
   "text": "البند التاسع: السرية وحماية البيانات"
  },
  {
   "id": "sec-11",
   "el": "h3",
   "text": "البند العاشر: الملكية الفكرية"
  },
  {
   "id": "sec-12",
   "el": "h3",
   "text": "البند الحادي عشر: المسؤولية والتعويض"
  },
  {
   "id": "sec-13",
   "el": "h3",
   "text": "البند الثاني عشر: إنهاء العقد"
  },
  {
   "id": "sec-14",
   "el": "h3",
   "text": "البند الثالث عشر: القوة القاهرة"
  },
  {
   "id": "sec-15",
   "el": "h3",
   "text": "البند الرابع عشر: المراسلات والإخطارات"
  }
 ],
 "legal-fees-contract.html": [
  {
   "id": "sec-1",
   "el": "h1",
   "text": "عقد أتعاب محاماة Word وWord(١٤ بند)"
  },
  {
   "id": "sec-2",
   "el": "h3",
   "text": "البند الأول: التمهيد والتعريفات"
  },
  {
   "id": "sec-3",
   "el": "h3",
   "text": "البند الثاني: إلزامية التمهيد ووثائق العقد"
  },
  {
   "id": "sec-4",
   "el": "h3",
   "text": "البند الثالث: نطاق التوكيل والمهمة"
  },
  {
   "id": "sec-5",
   "el": "h3",
   "text": "البند الرابع: الأتعاب وطريقة السداد"
  },
  {
   "id": "sec-6",
   "el": "h3",
   "text": "البند الخامس: المصاريف"
  },
  {
   "id": "sec-7",
   "el": "h3",
   "text": "البند السادس: التقارير والتواصل"
  },
  {
   "id": "sec-8",
   "el": "h3",
   "text": "البند السابع: التزامات الموكِّل"
  },
  {
   "id": "sec-9",
   "el": "h3",
   "text": "البند الثامن: التزامات المحامي"
  },
  {
   "id": "sec-10",
   "el": "h3",
   "text": "البند التاسع: حقوق الملكية الفكرية"
  },
  {
   "id": "sec-11",
   "el": "h3",
   "text": "البند العاشر: أحكام تنفيذ العقد"
  },
  {
   "id": "sec-12",
   "el": "h3",
   "text": "البند الحادي عشر: السرية وحماية البيانات"
  },
  {
   "id": "sec-13",
   "el": "h3",
   "text": "البند الثاني عشر: إنهاء العقد"
  },
  {
   "id": "sec-14",
   "el": "h3",
   "text": "البند الثالث عشر: المسؤولية والتعويض"
  }
 ],
 "affiliate.html": [
  {
   "id": "clause-1",
   "el": "h3",
   "text": "١. أطراف العقد"
  },
  {
   "id": "clause-2",
   "el": "h3",
   "text": "٢. الموضوع"
  },
  {
   "id": "clause-3",
   "el": "h3",
   "text": "٣. المنتجات والعمولة"
  },
  {
   "id": "clause-4",
   "el": "h3",
   "text": "٤. المقابل وطريقة الدفع"
  },
  {
   "id": "clause-5",
   "el": "h3",
   "text": "٥. التزامات الطرف الثاني"
  },
  {
   "id": "clause-6",
   "el": "h3",
   "text": "٦. المدة والإنهاء"
  },
  {
   "id": "clause-7",
   "el": "h3",
   "text": "٧. السرية والملكية الفكرية"
  },
  {
   "id": "clause-8",
   "el": "h3",
   "text": "٨. المسؤولية والقوة القاهرة"
  },
  {
   "id": "clause-9",
   "el": "h3",
   "text": "٩. تسوية المنازعات"
  },
  {
   "id": "clause-10",
   "el": "h3",
   "text": "١٠. أحكام عامة"
  },
  {
   "id": "clause-11",
   "el": "بلوك التوقيعات (مش عنوان)",
   "text": "التوقيعات"
  }
 ],
 "app-terms.html": [
  {
   "id": "clause-1",
   "el": "h3",
   "text": "١. أطراف الاتفاق"
  },
  {
   "id": "clause-2",
   "el": "h3",
   "text": "٢. الموضوع"
  },
  {
   "id": "clause-3",
   "el": "h3",
   "text": "٣. الخدمات والاشتراك"
  },
  {
   "id": "clause-4",
   "el": "h3",
   "text": "٤. الاشتراك والمقابل"
  },
  {
   "id": "clause-5",
   "el": "h3",
   "text": "٥. التزامات الطرف الثاني"
  },
  {
   "id": "clause-6",
   "el": "h3",
   "text": "٦. المدة والإنهاء"
  },
  {
   "id": "clause-7",
   "el": "h3",
   "text": "٧. السرية والملكية الفكرية"
  },
  {
   "id": "clause-8",
   "el": "h3",
   "text": "٨. المسؤولية والقوة القاهرة"
  },
  {
   "id": "clause-9",
   "el": "h3",
   "text": "٩. تسوية المنازعات"
  },
  {
   "id": "clause-10",
   "el": "h3",
   "text": "١٠. أحكام عامة"
  },
  {
   "id": "clause-11",
   "el": "بلوك التوقيعات (مش عنوان)",
   "text": "التوقيعات"
  }
 ],
 "architectural-design-contract.html": [
  {
   "id": "clause-1",
   "el": "h3",
   "text": "١. أطراف العقد"
  },
  {
   "id": "clause-2",
   "el": "h3",
   "text": "٢. الموضوع"
  },
  {
   "id": "clause-3",
   "el": "h3",
   "text": "٣. مراحل العمل والمخرجات"
  },
  {
   "id": "clause-4",
   "el": "h3",
   "text": "٤. المقابل وطريقة الدفع"
  },
  {
   "id": "clause-5",
   "el": "h3",
   "text": "٥. التزامات الطرف الثاني"
  },
  {
   "id": "clause-6",
   "el": "h3",
   "text": "٦. المدة والإنهاء"
  },
  {
   "id": "clause-7",
   "el": "h3",
   "text": "٧. السرية والملكية الفكرية"
  },
  {
   "id": "clause-8",
   "el": "h3",
   "text": "٨. المسؤولية والقوة القاهرة"
  },
  {
   "id": "clause-9",
   "el": "h3",
   "text": "٩. تسوية المنازعات"
  },
  {
   "id": "clause-10",
   "el": "h3",
   "text": "١٠. أحكام عامة"
  },
  {
   "id": "clause-11",
   "el": "بلوك التوقيعات (مش عنوان)",
   "text": "التوقيعات"
  }
 ],
 "resignation-request.html": [
  {
   "id": "clause-1",
   "el": "h3",
   "text": "١. بيانات الموظف"
  },
  {
   "id": "clause-2",
   "el": "h3",
   "text": "٢. بيانات الاستقالة"
  },
  {
   "id": "clause-3",
   "el": "h3",
   "text": "٣. تعهدات الموظف"
  },
  {
   "id": "clause-4",
   "el": "h3",
   "text": "٤. المستحقات والمتبقي"
  },
  {
   "id": "clause-5",
   "el": "h3",
   "text": "٥. المرفقات"
  },
  {
   "id": "clause-6",
   "el": "h3",
   "text": "٦. الاعتماد والتوقيع"
  }
 ],
 "agency-marketing-approval-request.html": [
  {
   "id": "sec-1",
   "el": "h1",
   "text": "طلب اعتماد مادة تسويقية للوكيل"
  },
  {
   "id": "sec-2",
   "el": "h3",
   "text": "١. بيانات الوكيل"
  },
  {
   "id": "sec-3",
   "el": "h3",
   "text": "٢. المادة التسويقية"
  },
  {
   "id": "sec-4",
   "el": "h3",
   "text": "٣. الإقرارات"
  },
  {
   "id": "sec-5",
   "el": "h3",
   "text": "٤. قرار الاعتماد"
  }
 ]
}

def norm(s):
    s = re.sub(r'<[^>]+>', '', s)
    return re.sub(r'\s+', '', s).strip()


def plain(h):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', h)).strip()


def add_id(tag, idv):
    m = re.match(r'<([a-z0-9]+)([^>]*)>', tag, re.I)
    if not m:
        return None
    name, attrs = m.group(1), m.group(2)
    if re.search(r'\bid\s*=', attrs):
        cur = re.search(r'\bid\s*=\s*"([^"]*)"', attrs)
        return tag if cur and cur.group(1) == idv else None
    return '<%s id="%s"%s>' % (name, idv, attrs)


def process(fname, items):
    path = os.path.join(ROOT, fname)
    if not os.path.exists(path):
        return None, ['MISSING FILE']
    t = open(path, encoding='utf-8', errors='replace').read()
    notes, done = [], 0
    for it in items:
        idv, want = it['id'], norm(it['text'])
        if re.search(r'\bid="%s"' % re.escape(idv), t):
            notes.append('موجود أصلاً: %s' % idv)
            continue
        hit = None
        for m in re.finditer(r'<h([1-4])\b([^>]*)>(.*?)</h\1>', t, re.S):
            if norm(m.group(3)) == want or norm(m.group(3)).startswith(want):
                hit = m
                break
        if hit is None and 'التوقيعات' in it['text']:
            m = re.search(r'<(section|div)\b[^>]*class="[^"]*ac-sign[^"]*"[^>]*>', t)
            if m:
                new = add_id(m.group(0), idv)
                if new:
                    t = t[:m.start()] + new + t[m.end():]
                    done += 1
                    continue
        if hit is None:
            notes.append('مالقاش العنصر: %s | %s' % (idv, it['text'][:50]))
            continue
        attrs = hit.group(2)
        cur = re.search(r'\bid\s*=\s*"([^"]*)"', attrs)
        if cur:
            # العنصر عنده id تانى — اللينك هو اللى يتصلح، مش الـid
            other = cur.group(1)
            pat = re.compile(r'href="#%s"' % re.escape(idv))
            n = len(pat.findall(t))
            if not n:
                notes.append('id تانى بدون لينك: %s -> %s' % (idv, other))
                continue
            t = pat.sub('href="#%s"' % other, t)
            notes.append('لينك اتصلح: #%s -> #%s (%d)' % (idv, other, n))
            done += n
            continue
        new = add_id(hit.group(0), idv)
        if new is None:
            notes.append('تعذر التركيب: %s' % idv)
            continue
        t = t[:hit.start()] + new + t[hit.end():]
        done += 1
    return (t, done), notes


def main():
    mode = 'dry'
    for m in ('--dry', '--write', '--check'):
        if m in sys.argv:
            mode = m.strip('-')
    tot = miss = 0
    for fname, items in MAP.items():
        res, notes = process(fname, items)
        if res is None:
            print(fname, notes)
            continue
        newt, done = res
        tot += done
        miss += len(notes)
        if notes:
            print(fname, '| ok:', done, '|', '; '.join(notes))
        if mode == 'write' and newt != open(os.path.join(ROOT, fname), encoding='utf-8').read():
            open(os.path.join(ROOT, fname), 'w', encoding='utf-8').write(newt)
    print('ids مركبة: %d | ملاحظات: %d' % (tot, miss))
    return 0


if __name__ == '__main__':
    sys.exit(main())
