"""Peekaboo thumbnail v2 – simple & vivid: radial gradient backdrop, one huge lion face over one bush, big stacked title on the left."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont
W, H = 1920, 1080
yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - 1250) / W) ** 2 + ((yy - 480) / H) ** 2)
inner = np.array([140, 235, 255]); outer = np.array([0, 120, 215])           # sky blue (RGB): contrasts the orange lion
t = np.clip(r / .75, 0, 1)[..., None]; bg = (inner * (1 - t) + outer * t).astype(np.uint8)
# soft sun rays
ang = np.arctan2(yy - 480, xx - 1250); rays = (np.sin(ang * 14) > .55).astype(np.float32) * .10 * (1 - np.clip(r / 1.0, 0, 1))
bg = np.clip(bg + rays[..., None] * 255, 0, 255).astype(np.uint8)
can = Image.fromarray(bg).convert('RGBA')
def load(p, h, rot=0, flip=False):
    im = Image.open(p).convert('RGBA'); s = h / im.height; im = im.resize((int(im.width * s), int(h)), Image.LANCZOS)
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    return im.rotate(rot, expand=True, resample=Image.BICUBIC)
def outline(im, w=16, col=(255, 255, 255, 255)):
    a = np.array(im.split()[3]); k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * w + 1, 2 * w + 1))
    d = cv2.dilate(a, k); o = Image.new('RGBA', im.size, col); o.putalpha(Image.fromarray(d)); o.alpha_composite(im); return o
def pad(im, p=40):
    n = Image.new('RGBA', (im.width + 2 * p, im.height + 2 * p), (0, 0, 0, 0)); n.alpha_composite(im, (p, p)); return n
def put(im, cx, cy, sh=True):
    if sh:
        s = Image.new('RGBA', im.size, (0, 0, 0, 0)); s.putalpha(im.split()[3].filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * .4)))
        can.alpha_composite(s, (int(cx - im.width / 2) + 14, int(cy - im.height / 2) + 20))
    can.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
li = outline(pad(load('assets/wild_hd/lion_call.png', 1050, -5)), 18); put(li, 1300, 560)
bu = outline(pad(load('assets/food_hd/grass.png', 560)), 14); put(bu, 1300, 1010)
F = 'fonts/Fredoka.ttf'
def word(txt, size, fill, cx, cy, rot=0):
    f = ImageFont.truetype(F, size); f.set_variation_by_name('Bold')
    lay = Image.new('RGBA', (1200, size + 120), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.text((600, (size + 120) // 2), txt, font=f, fill=fill, stroke_width=int(size * .11), stroke_fill=(45, 20, 80), anchor='mm')
    put(lay.rotate(rot, expand=True, resample=Image.BICUBIC), cx, cy)
word('PEEK', 230, (255, 255, 255), 400, 330, 6)
word('A', 150, (255, 255, 255), 400, 520, 6)
word('BOO!', 250, (255, 214, 0), 420, 720, 6)
lu = outline(pad(load('assets/lulo2/peek.png', 260, 6)), 10); put(lu, 230, 960)
can.convert('RGB').save('out/thumbnail_peekaboo_v2.png'); can.convert('RGB').save('out/thumbnail_peekaboo_v2.jpg', quality=92)
