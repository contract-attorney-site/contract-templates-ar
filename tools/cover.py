#!/usr/bin/env python3
"""Generate the contract cover from the approved frame: two fixed lines, no wrapping."""
import sys
from PIL import Image, ImageDraw, ImageFont

BASE = '/downloads/preview-cover-155d6b4d.png'   # approved navy/gold frame (title area erased below)
FONT = '/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf'
L1 = 'عقد إدارة حسابات'
L2 = 'التواصل الاجتماعي'
ERASE = [130, 470, 780, 872]      # x0,y0,x1,y1  (title + medallion area, inside the frame)
C1 = (455, 690)
C2 = (455, 772)
TARGET = 400                       # px width for the widest line at 910px canvas


def build(out_png, out_webp, width=620):
    im = Image.open(BASE).convert('RGB')
    d = ImageDraw.Draw(im)
    px = im.load()
    band = px[60, 700]
    d.rectangle(ERASE, fill=band)
    eng = ImageFont.Layout.RAQM
    size = 120
    while size > 30:
        f = ImageFont.truetype(FONT, size, layout_engine=eng)
        w = max(d.textlength(L1, font=f, direction='rtl'), d.textlength(L2, font=f, direction='rtl'))
        if w <= TARGET:
            break
        size -= 2
    kw = dict(font=f, fill=(255, 255, 255), anchor='mm', direction='rtl', language='ar')
    d.text(C1, L1, **kw)
    d.text(C2, L2, **kw)
    im.save(out_png)
    w = width; h = int(im.height * w / im.width)
    im.resize((w, h), Image.LANCZOS).save(out_webp, 'WEBP', quality=90)
    return size


if __name__ == '__main__':
    png, webp = sys.argv[1], sys.argv[2]
    print('font size', build(png, webp))
