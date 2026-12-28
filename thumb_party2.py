"""New Year thumbnail v2 – bright blue/purple burst, huge gold 2027, big Lulo party in the centre, balloons + friends,
red 'COUNT 10 TO 1' pill. Brighter and bolder than v1 (dark night city, small characters)."""
import math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont
W, H = 1920, 1080
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.hypot(xx - 960, yy - 500); ang = np.arctan2(yy - 500, xx - 960)
t = np.clip(r / 1150, 0, 1)[..., None]
inner = np.array([70, 170, 255], np.float32); outer = np.array([90, 30, 170], np.float32)   # RGB
bg = inner * (1 - t) + outer * t
bg += (np.sin(ang * 14) > .3)[..., None] * 22 * (1 - t)
can = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA')
def load(p, h, rot=0, hue=0):
    im = Image.open(p).convert('RGBA'); s = h / im.height; im = im.resize((int(im.width * s), int(h)), Image.LANCZOS)
    if hue:
        a = np.array(im); hsv = cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2HSV); hsv[..., 0] = (hsv[..., 0].astype(int) + hue) % 180
        a[..., :3] = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB); im = Image.fromarray(a)
    return im.rotate(rot, expand=True, resample=Image.BICUBIC)
def outline(im, w=14, col=(255, 255, 255, 255)):
    p = 2 * w + 4; n = Image.new('RGBA', (im.width + 2 * p, im.height + 2 * p), (0, 0, 0, 0)); n.alpha_composite(im, (p, p))
    a = np.array(n.split()[3]); d = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * w + 1, 2 * w + 1)))
    o = Image.new('RGBA', n.size, col); o.putalpha(Image.fromarray(d)); o.alpha_composite(n); return o
def put(im, cx, cy, sh=True):
    if sh:
        s = Image.new('RGBA', im.size, (0, 0, 0, 0)); s.putalpha(im.split()[3].filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * .4)))
        can.alpha_composite(s, (int(cx - im.width / 2) + 14, int(cy - im.height / 2) + 22))
    can.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
# bright firework bursts
fw = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(fw)
for cx, cy, rr, col in ((260, 200, 170, (255, 230, 80)), (1680, 190, 180, (255, 90, 160)), (1500, 640, 130, (120, 255, 170)), (380, 690, 120, (255, 150, 60))):
    for i in range(30):
        a = 2 * math.pi * i / 30
        d.line([(cx + math.cos(a) * rr * .4, cy + math.sin(a) * rr * .4), (cx + math.cos(a) * rr, cy + math.sin(a) * rr)], fill=col + (255,), width=10)
        d.ellipse([cx + math.cos(a) * rr - 9, cy + math.sin(a) * rr - 9, cx + math.cos(a) * rr + 9, cy + math.sin(a) * rr + 9], fill=(255, 255, 255, 255))
can.alpha_composite(fw.filter(ImageFilter.GaussianBlur(12))); can.alpha_composite(fw)
# balloons (left & right clusters)
for x, y, hue, rot in ((170, 520, 0, -8), (300, 470, 100, 6), (1760, 520, 25, 8), (1630, 450, 140, -6)):
    put(outline(load('assets/party_hd/balloon.png', 330, rot, hue), 8), x, y)
# huge gold 2027
F = 'fonts/Fredoka.ttf'
def font(sz):
    f = ImageFont.truetype(F, sz); f.set_variation_by_name('Bold'); return f
lay = Image.new('RGBA', (1300, 420), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
for k in range(14, 0, -2): dd.text((650 + k * .6, 210 + k), '2027', font=font(330), fill=(150, 70, 10), anchor='mm', stroke_width=16, stroke_fill=(80, 30, 10))
dd.text((650, 210), '2027', font=font(330), fill=(255, 212, 40), anchor='mm', stroke_width=16, stroke_fill=(80, 30, 10))
g = np.array(lay); m = g[..., 3] > 0; yy2 = np.arange(g.shape[0])[:, None].repeat(g.shape[1], 1)
shine = (yy2 < 160) & (g[..., 0] > 240) & (g[..., 1] > 190)
g[shine, :3] = (255, 240, 150); lay = Image.fromarray(g)
put(outline(lay, 10), 960, 230)
# HAPPY NEW YEAR ribbon text
lay = Image.new('RGBA', (1400, 170), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
dd.text((700, 85), 'HAPPY NEW YEAR!', font=font(120), fill=(255, 255, 255), anchor='mm', stroke_width=14, stroke_fill=(200, 30, 90))
put(lay.rotate(-2, expand=True, resample=Image.BICUBIC), 960, 450)
# Lulo big in the centre with friends
put(outline(load('assets/wild_hd/monkey_call.png', 330, -6), 10), 560, 820)
put(outline(load('assets/wild_hd/owl.png', 300, 6), 10), 1370, 840)
put(outline(load('assets/lulo/party.png', 470, 2), 14), 960, 800)
# count badge
b = Image.new('RGBA', (560, 160), (0, 0, 0, 0)); bd = ImageDraw.Draw(b)
bd.rounded_rectangle([8, 8, 552, 152], 70, fill=(229, 57, 53), outline=(255, 255, 255), width=10)
bd.text((280, 82), 'COUNT 10 TO 1', font=font(74), fill=(255, 255, 255), anchor='mm')
put(b.rotate(-6, expand=True, resample=Image.BICUBIC), 1620, 960)
can.convert('RGB').save('out/thumbnail_newyear_v2.png'); can.convert('RGB').save('out/thumbnail_newyear_v2.jpg', quality=92)
