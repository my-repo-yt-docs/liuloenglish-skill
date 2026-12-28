"""Surprise Eggs thumbnail – warm yellow/orange sunburst, a huge cracked egg in the centre with the drum bursting out,
other instruments peeking, title at the BOTTOM, Lulo 'wow' on the left. Differs from the New Year thumb in
background, colours, layout, title position and Lulo pose/position."""
import sys, math, numpy as np, cv2
sys.path.insert(0, '.')
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import eggs
W, H = 1920, 1080
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
ang = np.arctan2(yy - 470, xx - 960); r = np.hypot(xx - 960, yy - 470)
rays = (np.sin(ang * 16) > 0).astype(np.float32)
c1 = np.array([255, 214, 0], np.float32); c2 = np.array([255, 160, 0], np.float32)           # RGB
bg = np.where(rays[..., None] > 0, c1, c2)
bg = bg * (1 - .12 * np.clip(r / 1100, 0, 1))[..., None] + 255 * .1 * np.clip(1 - r / 500, 0, 1)[..., None]
can = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA')
def rgba(a):   # cv2 BGRA -> PIL RGBA
    return Image.fromarray(cv2.cvtColor(a, cv2.COLOR_BGRA2RGBA))
def load(p, h, rot=0):
    im = Image.open(p).convert('RGBA'); s = h / im.height; im = im.resize((int(im.width * s), int(h)), Image.LANCZOS)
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
top, bot = eggs.egg_halves(0)
# instruments peeking behind
put(outline(load('assets/instr_hd/trumpet.png', 260, 18), 10), 1480, 300)
put(outline(load('assets/instr_hd/guitar.png', 300, -20), 10), 470, 800)
put(outline(load('assets/instr_hd/xylophone.png', 210, -8), 10), 1530, 780)
put(outline(load('assets/instr_hd/maracas.png', 230, 10), 10), 1640, 520)
put(outline(load('assets/instr_hd/saxophone.png', 300, -12), 10), 360, 560)
# glow + drum bursting out of the egg
glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse([700, 200, 1220, 640], fill=(255, 255, 230, 200))
can.alpha_composite(glow.filter(ImageFilter.GaussianBlur(60)))
put(outline(load('assets/instr_hd/drum.png', 400, -6), 14), 960, 380)
b = rgba(bot); b = b.resize((int(b.width * 1.55), int(b.height * 1.55)), Image.LANCZOS); put(outline(b, 12), 960, 520)
t = rgba(top); t = t.resize((int(t.width * 1.1), int(t.height * 1.1)), Image.LANCZOS).rotate(28, expand=True, resample=Image.BICUBIC)
put(outline(t, 10), 640, 230)
# Lulo wow on the left
put(outline(load('assets/lulo/wow.png', 360, 6), 12), 270, 330)
# music notes
for (x, y, c, s) in ((1250, 160, (255, 82, 82), 90), (720, 520, (66, 165, 245), 70), (1330, 560, (171, 71, 188), 80), (1700, 180, (67, 160, 71), 70)):
    n = rgba(eggs.note_spr(c, s, s % 20 == 10)); put(n, x, y, False)
# title at the bottom
F = 'fonts/Fredoka.ttf'
f = ImageFont.truetype(F, 175); f.set_variation_by_name('Bold')
lay = Image.new('RGBA', (1800, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
d.text((900, 130), 'SURPRISE EGGS!', font=f, fill=(255, 255, 255), stroke_width=18, stroke_fill=(110, 30, 150), anchor='mm')
put(outline(lay.rotate(-2, expand=True, resample=Image.BICUBIC), 8, (255, 82, 82, 255)), 960, 945)
can.convert('RGB').save('out/thumbnail_eggs.png'); can.convert('RGB').save('out/thumbnail_eggs.jpg', quality=92)
