"""3 Animal Games thumbnail – green/teal backdrop, '3 ANIMAL GAMES!' across the top, three tilted tiles (1 cow 'MOO?',
2 dog + bone, 3 lion peeking from a bush) with number badges, Lulo bottom-centre, '20+ MIN' badge."""
import numpy as np, cv2, math
from PIL import Image, ImageDraw, ImageFilter, ImageFont
W, H = 1920, 1080
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.hypot(xx - 960, yy - 620); ang = np.arctan2(yy - 620, xx - 960); t = np.clip(r / 1200, 0, 1)[..., None]
bg = np.array([140, 230, 90], np.float32) * (1 - t) + np.array([20, 150, 140], np.float32) * t
bg += (np.sin(ang * 12) > .4)[..., None] * 18 * (1 - t)
can = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA')
F = 'fonts/Fredoka.ttf'
def font(sz):
    f = ImageFont.truetype(F, sz); f.set_variation_by_name('Bold'); return f
def load(p, h, rot=0, flip=False):
    im = Image.open(p).convert('RGBA'); s = h / im.height; im = im.resize((int(im.width * s), int(h)), Image.LANCZOS)
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    return im.rotate(rot, expand=True, resample=Image.BICUBIC)
def outline(im, w=12, col=(255, 255, 255, 255)):
    p = 2 * w + 4; n = Image.new('RGBA', (im.width + 2 * p, im.height + 2 * p), (0, 0, 0, 0)); n.alpha_composite(im, (p, p))
    a = np.array(n.split()[3]); d = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * w + 1, 2 * w + 1)))
    o = Image.new('RGBA', n.size, col); o.putalpha(Image.fromarray(d)); o.alpha_composite(n); return o
def shadow_put(im, cx, cy, sh=True):
    if sh:
        s = Image.new('RGBA', im.size, (0, 0, 0, 0)); s.putalpha(im.split()[3].filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * .4)))
        can.alpha_composite(s, (int(cx - im.width / 2) + 12, int(cy - im.height / 2) + 20))
    can.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def tile(col, items, num, rot):
    """rounded coloured card 520x560 with its pictures, a number badge, then tilted"""
    tw, th = 540, 560; T = Image.new('RGBA', (tw, th), (0, 0, 0, 0)); d = ImageDraw.Draw(T)
    d.rounded_rectangle([0, 0, tw - 1, th - 1], 60, fill=(255, 255, 255, 255))
    d.rounded_rectangle([16, 16, tw - 17, th - 17], 48, fill=col + (255,))
    for im, x, y in items: T.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))
    b = Image.new('RGBA', (150, 150), (0, 0, 0, 0)); bd = ImageDraw.Draw(b)
    bd.ellipse([4, 4, 146, 146], fill=(229, 57, 53), outline=(255, 255, 255), width=10)
    bd.text((75, 78), str(num), font=font(100), fill=(255, 255, 255), anchor='mm')
    T.alpha_composite(b, (10, 10))
    return T.rotate(rot, expand=True, resample=Image.BICUBIC)
def bubble(txt, sz=70):
    f = font(sz); w = int(f.getlength(txt)) + 70; B = Image.new('RGBA', (w, sz + 70), (0, 0, 0, 0)); d = ImageDraw.Draw(B)
    d.rounded_rectangle([0, 0, w - 1, sz + 40], 40, fill=(255, 255, 255), outline=(40, 40, 60), width=7)
    d.polygon([(w * .3, sz + 36), (w * .45, sz + 36), (w * .28, sz + 68)], fill=(255, 255, 255))
    d.text((w / 2, (sz + 40) / 2), txt, font=f, fill=(229, 57, 53), anchor='mm'); return B
t1 = tile((255, 213, 79), [(load('assets/farm_hd/cow_call.png', 400), 290, 330), (bubble('MOO?'), 360, 110)], 1, 6)
t2 = tile((129, 212, 250), [(load('assets/farm_hd/dog.png', 380), 300, 330), (load('assets/food_hd/bone.png', 150, 20), 150, 460)], 2, -4)
t3 = tile((244, 143, 177), [(load('assets/wild_hd/lion.png', 330), 280, 300), (load('assets/food_hd/grass.png', 260), 270, 450), (bubble('BOO!'), 380, 100)], 3, 5)
shadow_put(t1, 380, 600); shadow_put(t3, 1540, 600); shadow_put(t2, 960, 620)
# title
lay = Image.new('RGBA', (1800, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
d.text((900, 110), '3 ANIMAL GAMES!', font=font(170), fill=(255, 235, 59), stroke_width=18, stroke_fill=(30, 60, 120), anchor='mm')
shadow_put(lay.rotate(-1.5, expand=True, resample=Image.BICUBIC), 960, 135)
# Lulo bottom centre + 20+ MIN badge
shadow_put(outline(load('assets/lulo2/cheer.png', 280)), 960, 960)
b = Image.new('RGBA', (300, 300), (0, 0, 0, 0)); bd = ImageDraw.Draw(b)
bd.ellipse([10, 10, 290, 290], fill=(229, 57, 53), outline=(255, 255, 255), width=12)
bd.text((150, 125), '20+', font=font(105), fill=(255, 255, 255), anchor='mm'); bd.text((150, 218), 'MIN', font=font(66), fill=(255, 235, 59), anchor='mm')
shadow_put(b.rotate(10, expand=True, resample=Image.BICUBIC), 1760, 930)
can.convert('RGB').save('out/thumbnail_3games.png'); can.convert('RGB').save('out/thumbnail_3games.jpg', quality=92)
