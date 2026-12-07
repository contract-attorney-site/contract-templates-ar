#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""One generator for every share image: 1200x630, navy/gold identity, Arabic only, no prices."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
F='/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf'
NAVY=(18,38,58); GOLD=(216,185,92); WHITE=(255,255,255)
W,H=1200,630

import re as _re
def sanitize_title(t):
    """عنوان og عربي بس: شيل أي كلمة لاتينية/أرقام و«جاهز للتعديل» من الآخر."""
    t = _re.sub(r'[A-Za-z][A-Za-z0-9+&./-]*', ' ', t)
    t = _re.sub(r'[^\u0600-\u06FF0-9\s]', ' ', t)
    t = _re.sub(r'\s+', ' ', t).strip()
    t = _re.sub(r'\s*(جاهز\s+للتعديل|قابل\s+للتعديل)\s*$', '', t).strip()
    return t

def _glyph_bytes(ch, size=64):
    f = ImageFont.truetype(F, size, layout_engine=ImageFont.Layout.RAQM)
    im = Image.new('L', (size*3, size*3), 0)
    d = ImageDraw.Draw(im)
    d.text((size, size), ch, font=f, fill=255, direction='rtl', language='ar')
    return im.tobytes()

_NOTDEF = None
def missing_glyphs(text):
    """أي حرف مفيهوش شكل في الخط بيرندر مربع — نرجّعه بدل ما نطبع مربعات."""
    global _NOTDEF
    if _NOTDEF is None:
        _NOTDEF = _glyph_bytes('\ue123')
    bad = set()
    for c in set(text):
        if c.isspace():
            continue
        if _glyph_bytes(c) == _NOTDEF:
            bad.add(c)
    return sorted(bad)

def build(out,title,tag='نموذج وورد جاهز للتعديل',cover=None):
    title=sanitize_title(title)
    bad=missing_glyphs(title)
    if bad:
        raise ValueError('حروف مفيهاش شكل في الخط: %s | العنوان: %s' % (' '.join(bad), title))
    im=Image.new('RGB',(W,H),NAVY); d=ImageDraw.Draw(im)
    d.rectangle([0,0,W,8],fill=GOLD); d.rectangle([0,H-8,W,H],fill=GOLD)
    x_right=W-70; cover_right=0
    frame=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets','preview','og-frame.png')
    if os.path.exists(frame):
        c=Image.open(frame).convert('RGB'); ch=520; cw=int(c.width*ch/c.height)
        c=c.resize((cw,ch),Image.LANCZOS); im.paste(c,(50,(H-ch)//2))
        cover_right=50+cw
    def fit(txt,maxw,start):
        s=start
        while s>24:
            f=ImageFont.truetype(F,s,layout_engine=ImageFont.Layout.RAQM)
            if d.textlength(txt,font=f,direction='rtl')<=maxw: return f,s
            s-=2
        return ImageFont.truetype(F,24,layout_engine=ImageFont.Layout.RAQM),24
    maxw=(x_right-60-cover_right-40) if cover_right else (x_right-90)
    f1,s1=fit(title,maxw,74)
    f2,s2=fit(tag,maxw,40)
    d.text((x_right,250),title,font=f1,fill=WHITE,anchor='rm',direction='rtl',language='ar')
    d.text((x_right,340),tag,font=f2,fill=GOLD,anchor='rm',direction='rtl',language='ar')
    f3=ImageFont.truetype(F,34,layout_engine=ImageFont.Layout.RAQM)
    kw=dict(font=f3,anchor='rm',direction='rtl',language='ar')
    d.text((x_right,420),'عقود عربية',fill=(200,205,215),**kw)
    w1=d.textlength('عقود عربية',font=f3,direction='rtl')
    d.ellipse([x_right-w1-20,414,x_right-w1-8,426],fill=GOLD)
    d.text((x_right-w1-30,420),'مجاني بالكامل',fill=(200,205,215),**kw)
    im.save(out,'JPEG',quality=90)
    return s1,s2
if __name__=='__main__':
    out=sys.argv[1]; title=sys.argv[2]; cover=sys.argv[3] if len(sys.argv)>3 else None
    print(out, build(out,title,cover=cover))
