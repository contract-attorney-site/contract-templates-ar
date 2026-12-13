# -*- coding: utf-8 -*-
"""زخارف مائية أصلية (توليد إجرائى) — مش صور منقولة. A4 رأسى 1240×1754."""
import random, math, os
from PIL import Image, ImageDraw, ImageFilter

W, H = 1240, 1754
PALETTES = {
 'blush':  dict(wash=(252, 244, 244), petal=[(246, 214, 220), (250, 232, 226), (238, 196, 205), (252, 240, 236)],
                leaf=(186, 202, 182), gold=(198, 164, 104)),
 'blue':   dict(wash=(243, 247, 252), petal=[(206, 222, 240), (228, 238, 249), (186, 208, 232), (247, 250, 253)],
                leaf=(190, 205, 196), gold=(196, 166, 108)),
 'sage':   dict(wash=(246, 248, 243), petal=[(226, 232, 216), (240, 244, 232), (206, 216, 196), (250, 252, 246)],
                leaf=(178, 196, 172), gold=(190, 160, 100)),
 'gold':   dict(wash=(253, 250, 243), petal=[(247, 238, 214), (252, 246, 232), (236, 220, 186), (255, 252, 244)],
                leaf=(200, 196, 168), gold=(184, 150, 88)),
}

def wash(img, color, n=14, rnd=None):
    layer = Image.new('RGB', img.size, color)
    d = ImageDraw.Draw(layer)
    for _ in range(n):
        cx, cy = rnd.randint(0, W), rnd.randint(0, H)
        r = rnd.randint(180, 460)
        tint = tuple(min(255, c + rnd.randint(-6, 8)) for c in color)
        d.ellipse([cx-r, cy-r, cx+r, cy+r], fill=tint)
    layer = layer.filter(ImageFilter.GaussianBlur(90))
    return Image.blend(img, layer, 0.85)

def petal(d, cx, cy, r, col, ang, stretch=1.0, blur_img=None):
    pts = []
    for i in range(24):
        t = 2*math.pi*i/24
        rr = r*(0.55 + 0.45*abs(math.cos(t*2)))
        x = rr*math.cos(t)*stretch
        y = rr*math.sin(t)
        pts.append((cx + x*math.cos(ang) - y*math.sin(ang), cy + x*math.sin(ang) + y*math.cos(ang)))
    d.polygon(pts, fill=col)

def flower(layer, cx, cy, r, pal, rnd, petals=6):
    d = ImageDraw.Draw(layer, 'RGBA')
    for i in range(petals):
        ang = 2*math.pi*i/petals + rnd.uniform(-0.12, 0.12)
        petal(d, cx + rnd.uniform(-r*0.1, r*0.1), cy + rnd.uniform(-r*0.1, r*0.1),
              r*rnd.uniform(0.62, 0.8), pal['petal'][i % len(pal['petal'])] + (215,), ang, 1.25)
    for i in range(3):
        petal(d, cx, cy, r*0.42, pal['petal'][(i+1) % len(pal['petal'])] + (235,), rnd.uniform(0, 3.14), 1.0)
    d.ellipse([cx-r*0.12, cy-r*0.12, cx+r*0.12, cy+r*0.12], fill=pal['gold'] + (150,))

def leaf(layer, cx, cy, ln, ang, col, rnd):
    d = layer if isinstance(layer, ImageDraw.ImageDraw) else ImageDraw.Draw(layer, 'RGBA')
    pts = []
    for i in range(18):
        t = 2*math.pi*i/18
        rr = ln*(0.30 + 0.70*abs(math.cos(t)))
        x, y = rr*math.cos(t)*0.42, rr*math.sin(t)
        pts.append((cx + x*math.cos(ang) - y*math.sin(ang), cy + x*math.sin(ang) + y*math.cos(ang)))
    fill = col if len(col) == 4 else tuple(col) + (200,)
    d.polygon(pts, fill=fill)

def stem(d, x0, y0, x1, y1, col, w=3):
    d.line([x0, y0, x1, y1], fill=col + (140,), width=w)

def garland(pal, seed=7, side='left', density=1.0):
    rnd = random.Random(seed)
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer, 'RGBA')
    x_edge = 40 if side == 'left' else W - 40
    x_in = 210 if side == 'left' else W - 210
    # سيقان
    for k in range(int(4*density)):
        y0 = rnd.randint(-20, H)
        y1 = y0 + rnd.randint(60, 140)
        stem(d, x_edge + rnd.randint(0, 40), y0, x_edge + rnd.randint(60, 150), y1, pal['leaf'], 2)
    for k in range(int(40*density)):
        y = rnd.randint(-30, H + 30)
        x = x_edge + rnd.uniform(0, 170)
        leaf(layer, x, y, rnd.uniform(52, 96), rnd.uniform(-1.2, 1.2), pal['leaf'], rnd)
    for k in range(int(26*density)):
        y = rnd.randint(-20, H + 20)
        x = x_edge + rnd.uniform(10, 165)
        flower(layer, x, y, rnd.uniform(26, 52), pal, rnd, petals=rnd.choice([5, 6, 7]))
    # لمسات ذهب
    for k in range(int(18*density)):
        y = rnd.randint(0, H)
        x = x_edge + rnd.uniform(0, 190)
        d.ellipse([x-3, y-3, x+3, y+3], fill=pal['gold'] + (170,))
    return layer.filter(ImageFilter.GaussianBlur(0.7))

def make(name, out, side='left', seed=7):
    pal = PALETTES[name]
    rnd = random.Random(seed)
    img = Image.new('RGB', (W, H), pal['wash'])
    img = wash(img, pal['wash'], 12, rnd)
    g = garland(pal, seed, side)
    img = Image.alpha_composite(img.convert('RGBA'), g).convert('RGB')
    d = ImageDraw.Draw(img)
    d.rectangle([46, 46, W-46, H-46], outline=pal['gold'], width=2)
    d.rectangle([58, 58, W-58, H-58], outline=pal['gold'] + (0,), width=1)
    img.save(out, 'PNG', optimize=True)
    return out

if __name__ == '__main__':
    out = '/tmp/site/assets/letters'
    os.makedirs(out, exist_ok=True)
    for n, sd in (('blush', 11), ('blue', 23), ('sage', 31), ('gold', 41)):
        print(make(n, os.path.join(out, 'orn-%s.png' % n), 'left', sd))

# ================= زخارف حسب المناسبة =================
def star(d, cx, cy, r, col, rot=0):
    pts=[]
    for i in range(10):
        t = math.pi/2*i + rot
        rr = r if i % 2 == 0 else r*0.42
        pts.append((cx+rr*math.cos(t), cy+rr*math.sin(t)))
    d.polygon(pts, fill=col)

def crescent(d, cx, cy, r, col):
    base = d._image if hasattr(d, '_image') else None
    if base is None:
        d.ellipse([cx-r, cy-r, cx+r, cy+r], fill=col); return
    lay = Image.new('RGBA', base.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    ld.ellipse([cx-r, cy-r, cx+r, cy+r], fill=col)
    mask = Image.new('L', base.size, 255)
    md = ImageDraw.Draw(mask)
    md.ellipse([cx-r*0.55, cy-r*1.10, cx+r*1.45, cy+r*0.90], fill=0)
    base.paste(lay, (0, 0), Image.composite(lay.split()[3], Image.new('L', base.size, 0), mask))

def cloud(d, cx, cy, w, col):
    for dx, dy, r in ((-w*0.3, 0, w*0.30), (0, -w*0.14, w*0.40), (w*0.32, 0, w*0.28)):
        d.ellipse([cx+dx-r, cy+dy-r, cx+dx+r, cy+dy+r], fill=col)

def lantern(d, cx, cy, h, col, gold):
    w = h*0.52
    d.rounded_rectangle([cx-w/2, cy-h/2, cx+w/2, cy+h/2], radius=w*0.35, fill=col, outline=gold, width=3)
    d.line([cx, cy-h/2-h*0.22, cx, cy-h/2], fill=gold, width=3)
    d.line([cx-w*0.18, cy+h/2, cx-w*0.18, cy+h/2+h*0.16], fill=gold, width=3)
    d.line([cx+w*0.18, cy+h/2, cx+w*0.18, cy+h/2+h*0.16], fill=gold, width=3)

def laurel(d, cx, cy, ln, ang, col):
    for i in range(9):
        t = i/8
        px = cx + math.cos(ang)*ln*t
        py = cy + math.sin(ang)*ln*t
        a = ang + 0.6*(1 if i % 2 else -1)
        leaf(d, px, py, ln*0.16, a, col, random.Random(i))

def cap(d, cx, cy, w, col, gold):
    d.polygon([(cx-w/2, cy), (cx, cy-w*0.22), (cx+w/2, cy), (cx, cy+w*0.22)], fill=col)
    d.line([cx+w*0.36, cy+w*0.03, cx+w*0.36, cy+w*0.30], fill=gold, width=3)
    d.ellipse([cx+w*0.33, cy+w*0.30, cx+w*0.39, cy+w*0.36], fill=gold)

def geo_corner(d, x, y, size, col, flip=(1,1)):
    for i in range(3):
        s = size*(1-i*0.26)
        x0, x1 = sorted((x, x+s*flip[0])); y0, y1 = sorted((y, y+s*flip[1]))
        d.rectangle([x0, y0, x1, y1], outline=col, width=2)

def palm(d, cx, cy, h, col, gold):
    d.line([cx, cy, cx, cy-h], fill=gold, width=4)
    for a in (-2.5, -2.0, -1.57, -1.1, -0.6):
        leaf(d, cx, cy-h, h*0.42, a, col, random.Random(int(a*10)))

def ring(d, cx, cy, r, col, gold):
    d.ellipse([cx-r, cy-r, cx+r, cy+r], outline=gold, width=4)
    d.ellipse([cx-r*0.72, cy-r*0.72, cx+r*0.72, cy+r*0.72], outline=col, width=3)

def bg(palette, seed):
    rnd = random.Random(seed)
    img = Image.new('RGB', (W, H), palette['wash'])
    img = wash(img, palette['wash'], 12, rnd)
    return img.convert('RGBA')

def frame(img, gold, inset=46):
    d = ImageDraw.Draw(img)
    d.rectangle([inset, inset, W-inset, H-inset], outline=gold, width=2)
    d.rectangle([inset+11, inset+11, W-inset-11, H-inset-11], outline=gold+(120,), width=1)

def orn_wedding(out, seed=11):
    pal = PALETTES['blush']; img = bg(pal, seed)
    img = Image.alpha_composite(img, garland(pal, seed, 'left', 1.0))
    img = Image.alpha_composite(img, garland(pal, seed+5, 'right', 0.55))
    d = ImageDraw.Draw(img, 'RGBA')
    for i in range(10):  # دانتيل خفيف أعلى
        x = 120 + i*100
        d.arc([x, 60, x+90, 130], 200, 340, fill=pal['gold']+(120,), width=2)
    frame(img, pal['gold']); img.convert('RGB').save(out, 'PNG', optimize=True)

def orn_newborn(out, seed=23):
    pal = PALETTES['blue']; img = bg(pal, seed)
    d = ImageDraw.Draw(img, 'RGBA')
    for _ in range(26):
        x, y, r = random.Random(seed+_*3).randint(60, W-60), random.Random(seed+_*7).randint(60, H-60), random.Random(seed+_*11).uniform(8, 18)
        star(d, x, y, r, pal['gold']+(150,), rot=random.random())
    for _ in range(5):
        cloud(d, random.Random(seed+_*13).randint(150, W-150), random.Random(seed+_*17).randint(120, H-120), random.Random(seed+_*19).uniform(90, 150), (255, 255, 255, 170))
    crescent(d, W-190, 190, 62, pal['gold']+(120,))
    img = Image.alpha_composite(img, garland(pal, seed, 'left', 0.55))
    frame(img, pal['gold']); img.convert('RGB').save(out, 'PNG', optimize=True)

def orn_graduation(out, seed=31):
    pal = PALETTES['sage']; img = bg(pal, seed)
    d = ImageDraw.Draw(img, 'RGBA')
    laurel(d, 150, H-160, 300, -1.35, pal['leaf'])
    laurel(d, W-150, H-160, 300, -1.79, pal['leaf'])
    cap(d, W/2, 150, 190, (47, 72, 88, 210), pal['gold']+(220,))
    for i in range(14):
        star(d, 140 + i*70, 250 + (i % 3)*40, 7, pal['gold']+(120,))
    frame(img, pal['gold']); img.convert('RGB').save(out, 'PNG', optimize=True)

def orn_promotion(out, seed=41):
    pal = PALETTES['gold']; img = bg(pal, seed)
    d = ImageDraw.Draw(img, 'RGBA')
    geo_corner(d, 60, 60, 190, pal['gold']+(160,), (1, 1))
    geo_corner(d, W-60, 60, 190, pal['gold']+(160,), (-1, 1))
    geo_corner(d, 60, H-60, 190, pal['gold']+(160,), (1, -1))
    geo_corner(d, W-60, H-60, 190, pal['gold']+(160,), (-1, -1))
    d.line([W/2-140, 120, W/2+140, 120], fill=pal['gold']+(180,), width=2)
    d.line([W/2-90, H-120, W/2+90, H-120], fill=pal['gold']+(180,), width=2)
    frame(img, pal['gold']); img.convert('RGB').save(out, 'PNG', optimize=True)

def orn_eid(out, seed=51):
    pal = dict(PALETTES['sage']); pal['gold'] = (176, 140, 70)
    img = bg(pal, seed); d = ImageDraw.Draw(img, 'RGBA')
    crescent(d, 200, 210, 84, pal['gold']+(150,))
    lantern(d, W-200, 240, 120, (255, 255, 255, 190), pal['gold']+(200,))
    for i in range(3):
        geo_corner(d, 60, 60 + i*8, 150 - i*16, pal['gold']+(120,), (1, 1))
        geo_corner(d, W-60, H-60 - i*8, 150 - i*16, pal['gold']+(120,), (-1, -1))
    for i in range(16):
        star(d, 120 + i*68, H-170, 7, pal['gold']+(130,))
    frame(img, pal['gold']); img.convert('RGB').save(out, 'PNG', optimize=True)

def orn_ramadan(out, seed=61):
    pal = dict(PALETTES['blue']); pal['wash'] = (238, 242, 250); pal['gold'] = (176, 140, 70)
    img = bg(pal, seed); d = ImageDraw.Draw(img, 'RGBA')
    crescent(d, W-190, 200, 78, pal['gold']+(160,))
    for i, x in enumerate((160, 300)):
        lantern(d, x, 300 + i*120, 110, (255, 255, 255, 200), pal['gold']+(210,))
    for i in range(30):
        rnd = random.Random(seed+i)
        star(d, rnd.randint(80, W-80), rnd.randint(80, H-80), rnd.uniform(4, 9), pal['gold']+(140,))
    frame(img, pal['gold']); img.convert('RGB').save(out, 'PNG', optimize=True)

def orn_national(out, seed=71):
    pal = dict(PALETTES['sage']); pal['gold'] = (186, 156, 92)
    img = bg(pal, seed); d = ImageDraw.Draw(img, 'RGBA')
    palm(d, 190, H-120, 420, (44, 96, 62, 190), pal['gold']+(220,))
    palm(d, W-190, H-120, 380, (44, 96, 62, 170), pal['gold']+(220,))
    for i in range(4):
        geo_corner(d, 60, 60, 170 - i*26, pal['gold']+(120,), (1, 1))
        geo_corner(d, W-60, 60, 170 - i*26, pal['gold']+(120,), (-1, 1))
    d.line([W/2-180, 150, W/2+180, 150], fill=(44, 96, 62, 160), width=3)
    frame(img, pal['gold']); img.convert('RGB').save(out, 'PNG', optimize=True)

def orn_rings(out, seed=81):
    pal = PALETTES['blush']; img = bg(pal, seed)
    img = Image.alpha_composite(img, garland(pal, seed, 'right', 0.6))
    d = ImageDraw.Draw(img, 'RGBA')
    ring(d, W/2-46, 190, 52, (255, 255, 255, 220), pal['gold']+(220,))
    ring(d, W/2+46, 190, 52, (255, 255, 255, 220), pal['gold']+(220,))
    frame(img, pal['gold']); img.convert('RGB').save(out, 'PNG', optimize=True)

def orn_confetti(out, seed=91):
    pal = PALETTES['gold']; img = bg(pal, seed); d = ImageDraw.Draw(img, 'RGBA')
    for i in range(60):
        rnd = random.Random(seed+i)
        x, y = rnd.randint(60, W-60), rnd.randint(60, H-60)
        d.ellipse([x-4, y-4, x+4, y+4], fill=pal['gold']+(120,))
    laurel(d, 120, H-140, 240, -1.3, pal['leaf'])
    laurel(d, W-120, H-140, 240, -1.84, pal['leaf'])
    frame(img, pal['gold']); img.convert('RGB').save(out, 'PNG', optimize=True)

ORN = {
 'wedding': orn_wedding, 'newborn': orn_newborn, 'graduation': orn_graduation,
 'promotion': orn_promotion, 'eid': orn_eid, 'ramadan': orn_ramadan,
 'national': orn_national, 'rings': orn_rings, 'confetti': orn_confetti,
}

def build_all(outdir='/tmp/site/assets/letters'):
    os.makedirs(outdir, exist_ok=True)
    paths = {}
    for name, fn in ORN.items():
        p = os.path.join(outdir, 'orn-%s.png' % name)
        fn(p); paths[name] = p
    return paths
