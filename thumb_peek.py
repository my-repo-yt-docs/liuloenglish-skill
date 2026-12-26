"""Peekaboo thumbnail – close-up layout: lion face peeking between big leaves, yellow block title at the bottom, Lulo top-right."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
W, H = 1920, 1080
bg = Image.open('assets/bgs/jungle2.jpg').convert('RGB').resize((W, H), Image.LANCZOS)
bg = ImageEnhance.Brightness(bg.filter(ImageFilter.GaussianBlur(6)), ).enhance(.8)
can = bg.convert('RGBA')
def load(p, h, rot=0, flip=False):
    im = Image.open(p).convert('RGBA'); s = h / im.height; im = im.resize((int(im.width * s), int(h)), Image.LANCZOS)
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    return im.rotate(rot, expand=True, resample=Image.BICUBIC)
def put(im, cx, cy): can.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def shadow(im, dx=14, dy=18, blur=14, a=.45):
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.putalpha(im.split()[3].filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * a))); return sh
# radial light behind the face
glow = np.zeros((H, W), np.float32); cv2.circle(glow, (980, 470), 520, 1, -1); glow = cv2.GaussianBlur(glow, (0, 0), 120)
g = Image.fromarray((glow * 150).astype(np.uint8)); light = Image.new('RGBA', (W, H), (255, 236, 150, 0)); light.putalpha(g); can.alpha_composite(light)
# lion: huge, head only visible (bottom covered by leaves)
li = load('assets/wild_hd/lion_call.png', 1150, -6); can.alpha_composite(shadow(li), (int(1000 - li.width / 2) + 14, int(640 - li.height / 2) + 18)); put(li, 1000, 640)
# big leaves framing from both sides and the bottom
for p, h, x, y, r, fl in [('assets/food_hd/grass.png', 760, 230, 830, 18, False), ('assets/food_hd/grass.png', 760, 1720, 840, -18, True),
                          ('assets/food_hd/grass.png', 620, 1000, 1010, 0, False),
                          ('assets/food_hd/bamboo.png', 820, 1800, 300, -10, True)]:
    lf = load(p, h, r, fl); can.alpha_composite(shadow(lf, 8, 10, 10, .35), (int(x - lf.width / 2) + 8, int(y - lf.height / 2) + 10)); put(lf, x, y)
# Lulo peeking in the top-right corner
lu = load('assets/lulo2/peek.png', 330, 8, flip=True); put(lu, 1690, 200)
# title: one bold yellow word with thick dark outline, tilted, at the bottom
F = 'fonts/Fredoka.ttf'; f = ImageFont.truetype(F, 210); f.set_variation_by_name('Bold')
lay = Image.new('RGBA', (1500, 360), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
d.text((750, 180), 'PEEKABOO!', font=f, fill=(255, 214, 0), stroke_width=22, stroke_fill=(40, 20, 70), anchor='mm')
lay = lay.rotate(4, expand=True, resample=Image.BICUBIC); can.alpha_composite(shadow(lay, 10, 14, 10, .5), (int(960 - lay.width / 2) + 10, int(900 - lay.height / 2) + 14)); put(lay, 960, 900)
f2 = ImageFont.truetype(F, 74); f2.set_variation_by_name('Bold'); d2 = ImageDraw.Draw(can)
d2.rounded_rectangle((70, 60, 700, 170), 55, fill=(255, 255, 255, 235), outline=(40, 20, 70), width=6)
d2.text((385, 115), 'Who is hiding?', font=f2, fill=(230, 60, 60), anchor='mm')
can.convert('RGB').save('out/thumbnail_peekaboo.png'); can.convert('RGB').save('out/thumbnail_peekaboo.jpg', quality=92)
