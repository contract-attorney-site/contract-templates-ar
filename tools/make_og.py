#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""One generator for every share image: 1200x630, navy/gold identity, no prices.
Rules enforced in code:
  - every text line keeps a 60px safe margin from all four edges
  - a long title wraps to two lines instead of shrinking below 32px
  - after drawing, each line's bounding box is measured and the image is rejected if it leaves the margin
  - the frame holds a real first-page preview of the document
"""
import os, sys, re as _re
from PIL import Image, ImageDraw, ImageFilter, ImageFont

F = '/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf'
FEN = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
NAVY = (18, 38, 58); GOLD = (216, 185, 92); WHITE = (255, 255, 255)
W, H = 1200, 630
MARGIN = 60
MIN_TITLE = 32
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


def _wrap(text, font, maxw, d, rtl):
    """تقسيم لسطرين بالكلمات، متوازن، مع الحفاظ على اتجاه النص."""
    words = text.split()
    if len(words) < 2:
        return [text]
    best = None
    for i in range(1, len(words)):
        a, b = ' '.join(words[:i]), ' '.join(words[i:])
        wa = d.textlength(a, font=font, direction='rtl' if rtl else None)
        wb = d.textlength(b, font=font, direction='rtl' if rtl else None)
        if wa <= maxw and wb <= maxw:
            sc = max(wa, wb)
            if best is None or sc < best[0]:
                best = (sc, [a, b])
    return best[1] if best else [text]


def _layout(text, d, maxw, fontpath, rtl, sizes, allow_two=True, floor=MIN_TITLE):
    """أكبر حجم يدخل في سطر واحد، وإلا سطرين، وإلا خطأ."""
    for s in sizes:
        f = ImageFont.truetype(fontpath, s, layout_engine=ImageFont.Layout.RAQM)
        w = d.textlength(text, font=f, direction='rtl' if rtl else None)
        if w <= maxw:
            return [text], f, s
        if allow_two and s <= 46:
            lines = _wrap(text, f, maxw, d, rtl)
            if len(lines) == 2:
                return lines, f, s
    f = ImageFont.truetype(fontpath, floor, layout_engine=ImageFont.Layout.RAQM)
    lines = _wrap(text, f, maxw, d, rtl)
    if len(lines) == 2:
        return lines, f, floor
    raise ValueError('العنوان أطول من المساحة المسموحة حتى بسطرين: %s' % text)


def _bbox(d, xy, txt, font, rtl, anchor='rm'):
    x, y = xy
    b = d.textbbox((x, y), txt, font=font, anchor=anchor, direction='rtl' if rtl else None)
    return b


def _paper(preview, box_w, box_h):
    p = Image.open(preview).convert('RGB')
    sc = min(box_w / p.width, box_h / p.height)
    return p.resize((max(1, int(p.width * sc)), max(1, int(p.height * sc))), Image.LANCZOS)


def build(out, title, tag=None, preview=None, lang='ar'):
    rtl = (lang == 'ar')
    if lang == 'en':
        fontpath = FEN
        tag = tag or 'Free editable Word template'
        line3 = 'Arabic Contracts  \u2022  Free of charge'; line3b = None
        title = _re.sub(r'\s*[|]\s*.*$', '', title).strip()
        bad = missing_glyphs(title, path=fontpath, rtl=False)
        if bad:
            raise ValueError('missing glyphs: %s | %s' % (' '.join(bad), title))
    else:
        fontpath = F
        tag = tag or 'نموذج وورد جاهز للتعديل'
        line3, line3b = 'عقود عربية', 'مجاني بالكامل'
        title = sanitize_title(title)
        bad = missing_glyphs(title + ' ' + tag + ' ' + line3 + ' ' + (line3b or ''))
        if bad:
            raise ValueError('حروف مفيهاش شكل في الخط: %s | العنوان: %s' % (' '.join(bad), title))

    im = Image.new('RGB', (W, H), NAVY); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 8], fill=GOLD); d.rectangle([0, H - 8, W, H], fill=GOLD)

    frame_right = MARGIN
    if os.path.exists(FRAME):
        ch = 520
        c = Image.open(FRAME).convert('RGB')
        cw = int(c.width * ch / c.height)
        c = c.resize((cw, ch), Image.LANCZOS)
        fx, fy = MARGIN, (H - ch) // 2
        im.paste(c, (fx, fy))
        frame_right = fx + cw
        if preview and os.path.exists(preview):
            inset = 16
            p = _paper(preview, cw - 2 * inset, ch - 2 * inset)
            px = fx + (cw - p.width) // 2
            py = fy + (ch - p.height) // 2
            sh = Image.new('RGBA', (p.width + 16, p.height + 16), (0, 0, 0, 0))
            ImageDraw.Draw(sh).rectangle([10, 10, p.width + 8, p.height + 8], fill=(0, 0, 0, 150))
            sh = sh.filter(ImageFilter.GaussianBlur(5))
            im.paste(Image.new('RGB', sh.size, NAVY), (px - 8, py - 8),
                     sh.split()[3].point(lambda v: int(v * 0.75)))
            im.paste(p, (px, py))

    x_right = W - MARGIN - 8          # 1132: 8px slack inside the 60px margin
    x_left = max(MARGIN, frame_right + 40)
    maxw = x_right - x_left
    if maxw < 320:
        raise ValueError('مساحة النص ضيقة: %dpx' % maxw)

    sizes = list(range(74, 31, -2))
    tlines, tf, ts = _layout(title, d, maxw, fontpath, rtl, sizes)
    taglines, gf, gs = _layout(tag, d, maxw, fontpath, rtl, [40, 38, 36, 34, 32, 30, 28], floor=26)

    boxes = []
    if len(tlines) == 1:
        y0 = 250
        d.text((x_right, y0), tlines[0], font=tf, fill=WHITE, anchor='rm',
               direction='rtl' if rtl else None, language='ar' if rtl else None)
        boxes.append(_bbox(d, (x_right, y0), tlines[0], tf, rtl))
    else:
        y0 = 214; y1 = 214 + int(ts * 1.15)
        for ln, yy in zip(tlines, (y0, y1)):
            d.text((x_right, yy), ln, font=tf, fill=WHITE, anchor='rm',
                   direction='rtl' if rtl else None, language='ar' if rtl else None)
            boxes.append(_bbox(d, (x_right, yy), ln, tf, rtl))

    ty = 352 if len(tlines) == 2 else 340
    for ln in taglines:
        d.text((x_right, ty), ln, font=gf, fill=GOLD, anchor='rm',
               direction='rtl' if rtl else None, language='ar' if rtl else None)
        boxes.append(_bbox(d, (x_right, ty), ln, gf, rtl))
        ty += int(gs * 1.2)

    f3 = ImageFont.truetype(fontpath, 32, layout_engine=ImageFont.Layout.RAQM)
    full = line3 if line3b is None else line3 + '   ' + line3b
    while d.textlength(full, font=f3, direction='rtl' if rtl else None) > maxw and f3.size > 22:
        f3 = ImageFont.truetype(fontpath, f3.size - 2, layout_engine=ImageFont.Layout.RAQM)
    ly = ty + 26
    if line3b is None:
        d.text((x_right, ly), line3, font=f3, fill=(200, 205, 215), anchor='rm',
               direction='rtl' if rtl else None, language='ar' if rtl else None)
        boxes.append(_bbox(d, (x_right, ly), line3, f3, rtl))
    else:
        d.text((x_right, ly), line3, font=f3, fill=(200, 205, 215), anchor='rm',
               direction='rtl', language='ar')
        w1 = d.textlength(line3, font=f3, direction='rtl')
        d.ellipse([x_right - w1 - 22, ly - 6, x_right - w1 - 10, ly + 6], fill=GOLD)
        d.text((x_right - w1 - 32, ly), line3b, font=f3, fill=(200, 205, 215), anchor='rm',
               direction='rtl', language='ar')
        boxes.append(_bbox(d, (x_right, ly), line3, f3, rtl))
        boxes.append(_bbox(d, (x_right - w1 - 32, ly), line3b, f3, rtl))

    for b in boxes:
        if b[0] < MARGIN or b[2] > W - MARGIN or b[1] < MARGIN or b[3] > H - MARGIN:
            raise ValueError('نص خارج الهامش %dpx: %s | bbox=%s' % (MARGIN, title, b))

    im.save(out, 'JPEG', quality=90)
    return {'title_px': ts, 'tag_px': gs, 'title_lines': len(tlines)}


if __name__ == '__main__':
    out, title = sys.argv[1], sys.argv[2]
    prev = sys.argv[3] if len(sys.argv) > 3 else None
    print(out, build(out, title, preview=prev))


# ===== plain mode: صفحات الموقع اللي مش نماذج (سياسات، مقالات، فهارس) =====
# مفيش ورقة عقد ومفيش «نموذج وورد جاهز للتعديل» — عنوان + سطر مناسب للصفحة بس.
def build_plain(out, title, tag, lang='ar'):
    rtl = (lang == 'ar')
    if lang == 'en':
        fontpath = FEN
        title = _re.sub(r'\s*[|]\s*.*$', '', title).strip()
        brand = 'Arabic Contracts'
        bad = missing_glyphs(title + ' ' + tag, path=fontpath, rtl=False)
        if bad:
            raise ValueError('missing glyphs: %s | %s' % (' '.join(bad), title))
    else:
        fontpath = F
        title = sanitize_title(_re.sub(r'\s*\|\s*.*$', '', title).strip())
        brand = 'عقود عربية'
        bad = missing_glyphs(title + ' ' + tag + ' ' + brand)
        if bad:
            raise ValueError('حروف مفيهاش شكل في الخط: %s | %s' % (' '.join(bad), title))

    im = Image.new('RGB', (W, H), NAVY); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 8], fill=GOLD); d.rectangle([0, H - 8, W, H], fill=GOLD)
    # إطار زخرفي خفيف على الحواف بدل صورة العقد
    d.rectangle([MARGIN - 18, MARGIN - 18, W - MARGIN + 18, H - MARGIN + 18], outline=(70, 92, 120), width=2)

    maxw = W - 2 * MARGIN - 12   # هامش أمان: bbox الحروف العربية أعرض من textlength بحوالي ٣px
    sizes = list(range(76, 31, -2))
    try:
        tlines, tf, ts = _layout(title, d, maxw, fontpath, rtl, sizes, floor=26)
    except ValueError:
        tlines = None
        for s in (34, 32, 30, 28, 26, 24, 22):
            f = ImageFont.truetype(fontpath, s, layout_engine=ImageFont.Layout.RAQM)
            lines = _wrap(title, f, maxw, d, rtl)
            if len(lines) <= 3 and all(d.textlength(l, font=f, direction='rtl' if rtl else None) <= maxw for l in lines):
                tlines, tf, ts = lines, f, s
                break
        if tlines is None:
            raise ValueError('العنوان مش داخل حتى في ٣ سطور: %s' % title)
    taglines, gf, gs = _layout(tag, d, maxw, fontpath, rtl, [40, 38, 36, 34, 32, 30, 28], floor=26)
    boxes = []

    def center(ln, font, y):
        wln = d.textlength(ln, font=font, direction='rtl' if rtl else None)
        x = int(W / 2 + wln / 2)
        d.text((x, y), ln, font=font, fill=WHITE, anchor='rm',
               direction='rtl' if rtl else None, language='ar' if rtl else None)
        boxes.append(_bbox(d, (x, y), ln, font, rtl))

    step = int(ts * 1.15)
    first_y = 268 - int((len(tlines) - 1) * step / 2)
    for i, ln in enumerate(tlines):
        center(ln, tf, first_y + i * step)
    rule_y = first_y + (len(tlines) - 1) * step + int(ts * 0.78) + 26
    d.rectangle([W // 2 - 60, rule_y, W // 2 + 60, rule_y + 4], fill=GOLD)

    ty = rule_y + 58
    for ln in taglines:
        center(ln, gf, ty)
        ty += int(gs * 1.25)

    f3 = ImageFont.truetype(fontpath, 30, layout_engine=ImageFont.Layout.RAQM)
    wb = d.textlength(brand, font=f3, direction='rtl' if rtl else None)
    d.text((int(W / 2 + wb / 2), H - 96), brand, font=f3, fill=(200, 205, 215), anchor='rm',
           direction='rtl' if rtl else None, language='ar' if rtl else None)
    boxes.append(_bbox(d, (int(W / 2 + wb / 2), H - 96), brand, f3, rtl))

    for b in boxes:
        if b[0] < MARGIN or b[2] > W - MARGIN or b[1] < MARGIN or b[3] > H - MARGIN:
            raise ValueError('نص خارج الهامش %dpx: %s | bbox=%s' % (MARGIN, title, b))

    im.save(out, 'JPEG', quality=90)
    return {'title_px': ts, 'tag_px': gs, 'title_lines': len(tlines), 'mode': 'plain'}
