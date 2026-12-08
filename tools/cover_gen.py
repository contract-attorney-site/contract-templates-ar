#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مولّد غلاف النموذج: عنوان النموذج على خلفية الغلاف الكحلي.

قاعدة الإطار (إصلاح عيب ٨ ديسمبر ٢٠٢٦): الإطار الذهبي لازم يفضل متصل.
المسح والطمس محصورين جوّه الإطار — عمودي الإطار بيتحددوا الأول وبيتستثنوا
من المسح، ومستطيل الطمس بيتقصّ على حدود الإطار. متغيّرش ده من غير ما
تراجع صورة الغلاف بالعين: أي طمس بيلمس عمودي الإطار بيقطع الخط الذهبي
في الشريط الأوسط.

الاستخدام:
    REPO=/path/to/repo python3 tools/cover_gen.py <slug> <title>
"""
import os, sys, io, zipfile

REPO = os.environ.get('REPO', '.')
PROTO = os.path.join(REPO, 'files', 'absence-justification.docx')


def _cover_bytes(title):
    """يرسم عنوان النموذج على خلفية الغلاف الكحلي ويرجع بايتات PNG بمقاس ٩١٠×١٢٨٦."""
    import io, zipfile
    from PIL import Image, ImageDraw, ImageFont
    z = zipfile.ZipFile(PROTO)
    im = Image.open(io.BytesIO(z.read('word/media/image1.png'))).convert('RGB')
    W, H = im.size
    px = im.load()
    navy = px[15, int(H * 0.5)]
    y0, y1 = int(H * 0.45), int(H * 0.70)

    def _ink(c):
        return abs(c[0] - navy[0]) + abs(c[1] - navy[1]) + abs(c[2] - navy[2]) > 40

    # الإطار الذهبي: نلاقي حدوده الجانبية عند منتصف الصفحة ونستثنيه من المسح،
    # عشان المسح والطمس ما يقطعوش الخط الذهبي في الشريط الأوسط.
    midy = int(H * 0.55)
    fl = fr = None
    for x in range(0, W // 2):
        if _ink(px[x, midy]):
            fl = x
            break
    for x in range(W - 1, W // 2, -1):
        if _ink(px[x, midy]):
            fr = x
            break
    x0 = (fl + 22) if fl is not None else int(W * 0.06)
    x1 = (fr - 22) if fr is not None else int(W * 0.94)
    minx, miny, maxx, maxy = x1, y1, x0, y0
    for y in range(y0, y1):
        row = 0
        for x in range(x0, x1):
            if _ink(px[x, y]):
                row += 1
                minx = min(minx, x); maxx = max(maxx, x)
        if row >= 3:
            miny = min(miny, y); maxy = max(maxy, y)
    if maxx <= minx:
        return None
    dr = ImageDraw.Draw(im)
    pad = 16
    # الطمس محصور جوّه الإطار: ما نلمسش الخط الذهبي ولا الزخارف الجانبية
    rx0 = max(minx - pad, x0)
    rx1 = min(maxx + pad, x1)
    ry0 = max(miny - pad, y0)
    ry1 = min(maxy + pad, y1)
    dr.rectangle([rx0, ry0, rx1, ry1], fill=navy)
    title = title.replace('(', ' ').replace(')', ' ').replace('（', ' ').replace('）', ' ')
    title = ' '.join(title.split())
    fpath = '/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf'
    maxw = int(W * 0.66)
    def _wrap(size):
        f = ImageFont.truetype(fpath, size)
        lines, cur = [], ''
        for wd in title.split():
            t = (cur + ' ' + wd).strip()
            bb = dr.textbbox((0, 0), t, font=f, direction='rtl', language='ar')
            if bb[2] - bb[0] <= maxw or not cur:
                cur = t
            else:
                lines.append(cur); cur = wd
        lines.append(cur)
        # موازنة السطور: ما نسيبش سطر فيه كلمة واحدة ضيقة جانب سطر طويل
        def _w(t):
            bb = dr.textbbox((0, 0), t, font=f, direction='rtl', language='ar')
            return bb[2] - bb[0]
        for _ in range(6):
            if len(lines) < 2:
                break
            if _w(lines[-1]) >= 0.55 * _w(lines[0]):
                break
            if len(lines[0].split()) < 2:
                break
            mv = lines[0].split()
            lines[0] = ' '.join(mv[:-1])
            lines[-1] = mv[-1] + ' ' + lines[-1]
        return lines

    size, lines = 60, _wrap(60)
    for _limit in (2, 3):
        for _sz in range(96, 35, -4):
            _ln = _wrap(_sz)
            if len(_ln) <= _limit:
                size, lines = _sz, _ln
                break
        if len(lines) <= _limit:
            break
    f = ImageFont.truetype(fpath, size)
    lh = int(size * 1.5)
    total = lh * len(lines)
    cy = (miny + maxy) // 2 - total // 2 + lh // 2
    for i, ln in enumerate(lines):
        dr.text((W // 2, cy + i * lh), ln, font=f, fill=(246, 243, 233), anchor='mm',
                direction='rtl', language='ar')
    bb = dr.textbbox((W // 2, cy + (len(lines) - 1) * lh), lines[-1], font=f, anchor='mm',
                     direction='rtl', language='ar')
    uy = bb[3] + int(size * 0.20)
    gw = max(int(W * 0.18), min(int((bb[2] - bb[0]) * 1.0), int(W * 0.34)))
    dr.line([W // 2 - gw // 2, uy, W // 2 + gw // 2, uy], fill=(198, 164, 98), width=3)
    out = io.BytesIO()
    im.save(out, 'PNG')
    return out.getvalue()


def _swap_cover(path, png):
    import zipfile
    tmp = path + '.tmp'
    zin = zipfile.ZipFile(path)
    zout = zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED)
    for it in zin.infolist():
        data = zin.read(it.filename)
        if it.filename == 'word/media/image1.png':
            data = png
        zout.writestr(it, data)
    zin.close(); zout.close()
    os.replace(tmp, path)


if __name__ == '__main__':
    slug, title = sys.argv[1], sys.argv[2]
    docx = os.path.join(REPO, 'files', slug + '.docx')
    png = _cover_bytes(title)
    if not png:
        raise SystemExit('تعذّر توليد الغلاف')
    _swap_cover(docx, png)
    print('تم تحديث غلاف', slug)
