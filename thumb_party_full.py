"""Thumbnail for Monkey's Party: big hidden silhouette + Monkey, friends around, short title. Differs from the instrument thumbnail (stage, egg) in layout, title, colours, background and Lulo."""
exec(open('party_full_tl.py').read())
from eggs import *
import party
F = X.farm_bg('jungle2'); fr = cv2.addWeighted(cv2.GaussianBlur(F, (0, 0), 9), .9, np.full_like(F, (60, 200, 90)), .1, 0)
yy, xx = np.mgrid[0:1080, 0:1920].astype(np.float32); d = np.sqrt((xx - 1120) ** 2 + (yy - 520) ** 2); ang = np.arctan2(yy - 520, xx - 1120); g = np.clip(1 - d / 900, 0, 1)[..., None] * .75 * (.75 + .25 * np.sign(np.sin(ang * 14)))[..., None]
fr = np.clip(fr * (1 - g) + np.array([150, 250, 255]) * g, 0, 255).astype(np.uint8)
def outl(s, w=9, c=(255, 255, 255)):
    p = cv2.copyMakeBorder(s, w * 2, w * 2, w * 2, w * 2, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0)); a = cv2.dilate(p[..., 3], cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * w + 1,) * 2)); o = np.zeros_like(p); o[..., :3] = c; o[..., 3] = a; k = p[..., 3:] / 255.; o[..., :3] = (o[..., :3] * (1 - k) + p[..., :3] * k).astype(np.uint8); return o
e = item('elephant', 690).copy(); e[..., :3] = (75, 35, 60); blend(fr, outl(e, 12, (90, 240, 255)), 1130, 560)
blend(fr, text_spr('?', 420, color=(255, 214, 0), sw=30), 1130, 560)
for k in (0, 1, 2): blend(fr, sprite('F_grass', 330), 870 + k * 260, 960)
blend(fr, outl(item('lion_call', 420)), 1665, 805); blend(fr, outl(item('cow_call', 330)), 1700, 420)
blend(fr, outl(item('monkey', 640)), 400, 690)
b = party.call_bubble("WHO IS IT?", (229, 57, 53), 105, 1, 'left'); blend(fr, rot(b, 4, pivot_top=False), 760, 330)
blend(fr, outl(sprite('L_shock2', 300), 7), 730, 890)
blend(fr, scl(fword_spr("MONKEY'S PARTY!", 165, 1), 1300 / fword_spr("MONKEY'S PARTY!", 165, 1).shape[1]), 690, 115)
blend(fr, party.badge('28 ANIMALS', (211, 47, 47), 84), 1610, 125 if False else 1010) if False else blend(fr, party.badge('28 FRIENDS', (211, 47, 47), 74), 1645, 115)
cv2.imwrite('out/thumbnail_monkey_party.jpg', cv2.resize(fr, (1280, 720), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 93])
