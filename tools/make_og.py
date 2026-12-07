#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""One generator for every share image: 1200x630, navy/gold identity, no prices.
The frame holds a real first-page preview of the document (paper inside a frame)."""
import os, sys, re as _re
from PIL import Image, ImageDraw, ImageFilter, ImageFont

F = '/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf'
FEN = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
NAVY = (18, 38, 58); GOLD = (216, 185, 92); WHITE = (255, 255, 255)
W, H = 1200, 630
HERE = os.path.dirname(os.path.abspath(__file__))
FRAME = os.path.join(HERE, '..', 'assets', 'preview', 'og-frame.png')


def sanitize_title(t):
    """عنوان og عربي بس: شيل أي كلمة لاتينية/أرقام ورموز و«جاهز للتعديل» من الآخر."""
    t = _re.sub(r'[A-Za-z][A-Za-z0-9+&./-]*', ' ', t)
    t = _re.sub(r'[^\u0600-\u06FF0-9\s]', ' ', t)
    t = _re.sub(r'\s+', ' ', t).strip()
    t = _re.sub(r'\s*(جاهز\s+للتعديل|قابل\s+للتعديل)\s*$', '', t).strip()
    return t


def _glyph_bytes(ch, size=64, path=F, rtl=True):
    f = ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)
    im = Image.new('L', (size * 3, size * 3), 0)
    d = ImageDraw.Draw(im)
    if rtl:
        d.text((size, size), ch, font=f, fill=255, direction='rtl', language='ar')
    else:
        d.text((size, size), ch, font=f, fill=255)
    return im.tobytes()


_NCACHE = {}


def missing_glyphs(text, path=F, rtl=True):
    """أي حرف مفيهوش شكل في الخط بيرندر مربع — نرجّعه بدل ما نطبع مربعات."""
    if path not in _NCACHE:
        _NCACHE[path] = _glyph_bytes('\ue123', path=path, rtl=rtl)
    nd = _NCACHE[path]
    bad = set()
    for c in set(text):
        if c.isspace():
            continue
        if _glyph_bytes(c, path=path, rtl=rtl) == nd:
            bad.add(c)
    return sorted(bad)


def _paper(preview, box_w, box_h):
    """صفحة الـWord مقصوصة جوّه الإطار، بهامش صغير وظل خفيف."""
    p = Image.open(preview).convert('RGB')
    sc = min(box_w / p.width, box_h / p.height)
    p = p.resize((max(1, int(p.width * sc)), max(1, int(p.height * sc))), Image.LANCZOS)
    return p


def build(out, title, tag=None, preview=None, lang='ar'):
    if lang == 'en':
        font = FEN
        tag = tag or 'Free editable Word template'
        line3, line4 = 'Arabic Contracts', 'Free of charge'
        title = _re.sub(r'\s*[|]\s*.*$', '', title).strip()
        bad = missing_glyphs(title, path=font, rtl=False)
        if bad:
            raise ValueError('missing glyphs: %s | %s' % (' '.join(bad), title))
    else:
        font = F
        tag = tag or 'نموذج وورد جاهز للتعديل'
        line3, line4 = 'عقود عربية', 'مجاني بالكامل'
        title = sanitize_title(title)
        bad = missing_glyphs(title)
        if bad:
            raise ValueError('حروف مفيهاش شكل في الخط: %s | العنوان: %s' % (' '.join(bad), title))

    im = Image.new('RGB', (W, H), NAVY); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 8], fill=GOLD); d.rectangle([0, H - 8, W, H], fill=GOLD)

    cover_right = 0
    if os.path.exists(FRAME):
        ch = 520
        c = Image.open(FRAME).convert('RGB')
        cw = int(c.width * ch / c.height)
        c = c.resize((cw, ch), Image.LANCZOS)
        fx, fy = 50, (H - ch) // 2
        im.paste(c, (fx, fy))
        cover_right = fx + cw
        if preview and os.path.exists(preview):
            inset = 16
            bw, bh = cw - 2 * inset, ch - 2 * inset
            p = _paper(preview, bw, bh)
            px = fx + (cw - p.width) // 2
            py = fy + (ch - p.height) // 2
            sh = Image.new('RGBA', (p.width + 16, p.height + 16), (0, 0, 0, 0))
            ImageDraw.Draw(sh).rectangle([10, 10, p.width + 8, p.height + 8], fill=(0, 0, 0, 150))
            sh = sh.filter(ImageFilter.GaussianBlur(5))
            im.paste(Image.new('RGB', sh.size, NAVY), (px - 8, py - 8),
                     sh.split()[3].point(lambda v: int(v * 0.75)))
            im.paste(p, (px, py))

    x_right = W - 70

    def fit(txt, maxw, start):
        s = start
        while s > (30 if lang == 'en' else 38):
            f = ImageFont.truetype(font, s, layout_engine=ImageFont.Layout.RAQM)
            if d.textlength(txt, font=f, direction='rtl' if lang == 'ar' else None) <= maxw:
                return f, s
            s -= 2
        mn = 30 if lang == 'en' else 38
        return ImageFont.truetype(font, mn, layout_engine=ImageFont.Layout.RAQM), mn

    maxw = (x_right - 60 - cover_right - 40) if cover_right else (x_right - 90)
    kw1 = dict(anchor='rm', fill=WHITE)
    if lang == 'ar':
        kw1.update(direction='rtl', language='ar')
    f1, s1 = fit(title, maxw, 74)
    f2, s2 = fit(tag, maxw, 40)
    d.text((x_right, 250), title, font=f1, **kw1)
    kw2 = dict(anchor='rm', fill=GOLD)
    if lang == 'ar':
        kw2.update(direction='rtl', language='ar')
    d.text((x_right, 340), tag, font=f2, **kw2)

    f3 = ImageFont.truetype(font, 34, layout_engine=ImageFont.Layout.RAQM)
    kw3 = dict(font=f3, anchor='rm', fill=(200, 205, 215))
    if lang == 'ar':
        kw3.update(direction='rtl', language='ar')
    if lang == 'en':
        d.text((x_right, 420), '%s  \u2022  %s' % (line3, line4), **kw3)
    else:
        d.text((x_right, 420), line3, **kw3)
        w1 = d.textlength(line3, font=f3, direction='rtl')
        d.ellipse([x_right - w1 - 20, 414, x_right - w1 - 8, 426], fill=GOLD)
        d.text((x_right - w1 - 30, 420), line4, **kw3)
    im.save(out, 'JPEG', quality=90)
    return s1, s2


if __name__ == '__main__':
    out, title = sys.argv[1], sys.argv[2]
    prev = sys.argv[3] if len(sys.argv) > 3 else None
    print(out, build(out, title, preview=prev))
