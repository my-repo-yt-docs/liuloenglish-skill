"""Animal Fun compilation thumbnail – mint/teal split backdrop, big lion (left) + cow + panda eating (right),
red '20 MIN' badge top-right, title in the middle-left, Lulo cheer bottom-centre.
Differs from the Surprise Eggs thumb (yellow sunburst, egg centre, title bottom) in colours, layout, title and Lulo."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont
W, H = 1920, 1080
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
t = np.clip((xx + yy * .6) / (W + H * .6), 0, 1)[..., None]
c1 = np.array([118, 230, 200], np.float32); c2 = np.array([40, 170, 210], np.float32)
bg = c1 * (1 - t) + c2 * t
r = np.hypot(xx - 620, yy - 520); bg = bg + 40 * np.clip(1 - r / 700, 0, 1)[..., None]
can = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA')
def load(p, h, rot=0, flip=False):
    im = Image.open(p).convert('RGBA'); s = h / im.height; im = im.resize((int(im.width * s), int(h)), Image.LANCZOS)
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    return im.rotate(rot, expand=True, resample=Image.BICUBIC)
def outline(im, w=14, col=(255, 255, 255, 255)):
    p = 2 * w + 4; n = Image.new('RGBA', (im.width + 2 * p, im.height + 2 * p), (0, 0, 0, 0)); n.alpha_composite(im, (p, p))
    a = np.array(n.split()[3]); d = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * w + 1, 2 * w + 1)))
    o = Image.new('RGBA', n.size, col); o.putalpha(Image.fromarray(d)); o.alpha_composite(n); return o
def put(im, cx, cy, sh=True):
    if sh:
        s = Image.new('RGBA', im.size, (0, 0, 0, 0)); s.putalpha(im.split()[3].filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * .35)))
        can.alpha_composite(s, (int(cx - im.width / 2) + 14, int(cy - im.height / 2) + 22))
    can.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
put(outline(load('assets/wild_hd/lion_call.png', 720, 3)), 470, 600)
put(outline(load('assets/farm_hd/cow_call.png', 430, -4, True)), 1530, 700)
put(outline(load('assets/food_hd/panda_eat.png', 340, 5)), 1180, 820)
put(outline(load('assets/lulo2/cheer.png', 300, -3)), 870, 900)
F = 'fonts/Fredoka.ttf'
def font(sz):
    f = ImageFont.truetype(F, sz); f.set_variation_by_name('Bold'); return f
# title, middle-left over the lion's right side
lay = Image.new('RGBA', (1000, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
d.text((500, 110), 'ANIMAL', font=font(180), fill=(255, 235, 59), stroke_width=18, stroke_fill=(30, 60, 120), anchor='mm')
d.text((500, 300), 'FUN!', font=font(200), fill=(255, 255, 255), stroke_width=18, stroke_fill=(30, 60, 120), anchor='mm')
put(lay.rotate(-4, expand=True, resample=Image.BICUBIC), 1180, 330)
# 20 MIN badge
b = Image.new('RGBA', (360, 360), (0, 0, 0, 0)); bd = ImageDraw.Draw(b)
bd.ellipse([10, 10, 350, 350], fill=(229, 57, 53), outline=(255, 255, 255), width=14)
bd.text((180, 150), '20+', font=font(120), fill=(255, 255, 255), anchor='mm'); bd.text((180, 262), 'MIN', font=font(80), fill=(255, 235, 59), anchor='mm')
put(b.rotate(10, expand=True, resample=Image.BICUBIC), 1740, 190)
can.convert('RGB').save('out/thumbnail_animal_fun.png'); can.convert('RGB').save('out/thumbnail_animal_fun.jpg', quality=92)
