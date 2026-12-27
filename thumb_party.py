"""New Year Countdown thumbnail – night city, giant clock + '10→1', rainbow title across the top, Lulo party bottom-right.
Different from Peekaboo v2 in background, layout, title style/position, colours and Lulo pose/position."""
import numpy as np, cv2, math
from PIL import Image, ImageDraw, ImageFilter, ImageFont
W, H = 1920, 1080
bg = Image.open('assets/bgs/night_city.jpg').convert('RGB').resize((W, H), Image.LANCZOS)
can = bg.convert('RGBA')
def load(p, h, rot=0):
    im = Image.open(p).convert('RGBA'); s = h / im.height; im = im.resize((int(im.width * s), int(h)), Image.LANCZOS)
    return im.rotate(rot, expand=True, resample=Image.BICUBIC)
def outline(im, w=14, col=(255, 255, 255, 255)):
    a = np.array(im.split()[3]); k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * w + 1, 2 * w + 1))
    d = cv2.dilate(a, k); o = Image.new('RGBA', im.size, col); o.putalpha(Image.fromarray(d)); o.alpha_composite(im); return o
def pad(im, p=40):
    n = Image.new('RGBA', (im.width + 2 * p, im.height + 2 * p), (0, 0, 0, 0)); n.alpha_composite(im, (p, p)); return n
def put(im, cx, cy, sh=True):
    if sh:
        s = Image.new('RGBA', im.size, (0, 0, 0, 0)); s.putalpha(im.split()[3].filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * .45)))
        can.alpha_composite(s, (int(cx - im.width / 2) + 14, int(cy - im.height / 2) + 20))
    can.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
# firework bursts (drawn, additive look)
fw = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(fw)
for cx, cy, r, col in ((1500, 230, 190, (255, 82, 82)), (1820, 420, 140, (105, 240, 174)), (300, 180, 150, (64, 196, 255)), (1180, 120, 120, (255, 215, 64))):
    for i in range(28):
        a = 2 * math.pi * i / 28
        d.line([(cx + math.cos(a) * r * .45, cy + math.sin(a) * r * .45), (cx + math.cos(a) * r, cy + math.sin(a) * r)], fill=col + (255,), width=9)
        d.ellipse([cx + math.cos(a) * r - 8, cy + math.sin(a) * r - 8, cx + math.cos(a) * r + 8, cy + math.sin(a) * r + 8], fill=(255, 255, 255, 255))
glow = fw.filter(ImageFilter.GaussianBlur(10)); can.alpha_composite(glow); can.alpha_composite(fw)
# hero: big clock, left of centre
ck = outline(pad(load('assets/party_hd/clock.png', 640, 6)), 16); put(ck, 560, 600)
F = 'fonts/Fredoka.ttf'
def font(size):
    f = ImageFont.truetype(F, size); f.set_variation_by_name('Bold'); return f
def text(txt, size, cx, cy, fills, rot=0, stroke=(40, 20, 70)):
    f = font(size); sw = int(size * .1)
    widths = [f.getlength(c) for c in txt]; tw = int(sum(widths)) + 4 * sw + 40
    lay = Image.new('RGBA', (tw, size + 4 * sw + 60), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay); x = 2 * sw + 20
    for i, c in enumerate(txt):
        dd.text((x, 2 * sw + 20), c, font=f, fill=fills[i % len(fills)], stroke_width=sw, stroke_fill=stroke); x += widths[i]
    lay = outline(lay, 8); put(lay.rotate(rot, expand=True, resample=Image.BICUBIC), cx, cy)
RAIN = [(255, 82, 82), (255, 167, 38), (255, 230, 60), (102, 220, 106), (66, 185, 255), (200, 110, 255)]
text('COUNTDOWN!', 190, 960, 135, RAIN, -2)
# giant "10 → 1" badge on the right
badge = Image.new('RGBA', (760, 460), (0, 0, 0, 0)); bd = ImageDraw.Draw(badge)
bd.rounded_rectangle([20, 20, 740, 440], 90, fill=(255, 214, 0, 255), outline=(40, 20, 70, 255), width=16)
f = font(230); bd.text((190, 185), '10', font=f, fill=(220, 30, 60), stroke_width=12, stroke_fill=(255, 255, 255), anchor='mm')
bd.text((610, 185), '1', font=f, fill=(220, 30, 60), stroke_width=12, stroke_fill=(255, 255, 255), anchor='mm')
ar = [(330, 160), (440, 160), (440, 120), (520, 190), (440, 260), (440, 220), (330, 220)]
bd.polygon(ar, fill=(255, 255, 255)); bd.polygon([(x + (6 if x < 440 else 0), y + (6 if y < 190 else -6 if y > 190 else 0)) for x, y in ar], fill=(40, 20, 70))
bd.polygon([(338, 170), (448, 170), (448, 140), (505, 190), (448, 240), (448, 210), (338, 210)], fill=(255, 112, 67))
f2 = font(70); bd.text((380, 360), 'NEW YEAR 2027', font=f2, fill=(40, 20, 70), anchor='mm')
put(outline(badge.rotate(4, expand=True, resample=Image.BICUBIC), 10), 1360, 500)
# Lulo party + two friends, bottom right
put(outline(pad(load('assets/wild_hd/monkey_call.png', 300, -6)), 10), 1110, 900)
put(outline(pad(load('assets/lulo/party.png', 350, 4)), 12), 1450, 905)
put(outline(pad(load('assets/wild_hd/owl.png', 280, 6)), 10), 1770, 920)
# confetti specks
rng = np.random.default_rng(4); cf = ImageDraw.Draw(can)
for _ in range(70):
    x, y = rng.uniform(0, W), rng.uniform(250, H); c = RAIN[rng.integers(0, 6)]
    cf.rectangle([x, y, x + rng.uniform(10, 18), y + rng.uniform(16, 26)], fill=c + (255,))
can.convert('RGB').save('out/thumbnail_newyear.png'); can.convert('RGB').save('out/thumbnail_newyear.jpg', quality=92)
