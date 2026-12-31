"""Líu Lo English renderer (rebuilt Dec 15). Usage: python3 render.py topics.day22 out_basename [--preview t1,t2,...]"""
import sys, os, math, importlib, subprocess, functools
import numpy as np, cv2, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib_audio import *
from frames import frame_overlay, get_frame, ALL_FRAMES
import random

W, H = 1920, 1080
FPS = int(os.environ.get('LULO_FPS', '30'))
ROOT = os.path.dirname(os.path.abspath(__file__))
FONT = f'{ROOT}/fonts/Fredoka.ttf'

# ---------------- helpers ----------------
@functools.lru_cache(maxsize=None)
def font(size, weight='Bold'):
    f = ImageFont.truetype(FONT, size)
    try: f.set_variation_by_name(weight)
    except Exception: pass
    return f

def pil2rgba(im):  # PIL RGBA -> numpy BGRA
    a = np.array(im.convert('RGBA')); return a[..., [2, 1, 0, 3]].copy()

def load_rgba(path):
    return pil2rgba(Image.open(path))

@functools.lru_cache(maxsize=4096)
def _scaled(key, h):
    img = SPR[key]; s = h / img.shape[0]
    return cv2.resize(img, (max(1, int(img.shape[1] * s)), max(1, int(h))), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)

SPR = {}
def sprite(key, h):
    return _scaled(key, max(2, int(round(h))))

def blend(dst, spr, cx, cy, alpha=1.0):
    """alpha-composite with sub-pixel positioning (no 1px stepping on slow moves)"""
    h, w = spr.shape[:2]; fx0, fy0 = cx - w / 2, cy - h / 2
    x0, y0 = int(math.floor(fx0)), int(math.floor(fy0)); dx, dy = fx0 - x0, fy0 - y0
    if (dx > 0.02 or dy > 0.02) and w > 8 and h > 8:
        M = np.float32([[1, 0, dx], [0, 1, dy]])
        spr = cv2.warpAffine(spr, M, (w + 1, h + 1), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
        h, w = spr.shape[:2]
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xa >= xb or ya >= yb: return
    s = spr[ya - y0:yb - y0, xa - x0:xb - x0]; d = dst[ya:yb, xa:xb]
    a = s[..., 3:4].astype(np.uint16)
    if alpha < 1: a = (a * alpha).astype(np.uint16)
    d[:] = ((s[..., :3].astype(np.uint16) * a + d.astype(np.uint16) * (255 - a)) // 255).astype(np.uint8)

def fit_h(key, maxw, maxh):
    img = SPR[key]; return min(maxh, maxw * img.shape[0] / img.shape[1])

@functools.lru_cache(maxsize=None)
def text_spr(txt, size, color=(70, 45, 25), stroke=(255, 255, 255), sw=10, weight='Bold'):
    f = font(size, weight); b = f.getbbox(txt, stroke_width=sw)
    im = Image.new('RGBA', (b[2] - b[0] + 20, b[3] - b[1] + 20), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10 - b[0], 10 - b[1]), txt, font=f, fill=color, stroke_width=sw, stroke_fill=stroke)
    return pil2rgba(im)

RAINBOW = [(239, 83, 80), (255, 167, 38), (102, 187, 106), (66, 165, 245), (171, 71, 188), (255, 202, 40), (38, 198, 218), (236, 64, 122)]
@functools.lru_cache(maxsize=None)
def word_spr(txt, size, seed=0):
    f = font(size); sw = 12; trk = int(size * 0.07)
    widths = [f.getlength(c) + (trk if c != ' ' else trk // 2) for c in txt]; tw = int(sum(widths)) + 40
    b = f.getbbox('Hg', stroke_width=sw); hh = b[3] - b[1] + 30
    im = Image.new('RGBA', (tw, hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 20
    for i, c in enumerate(txt):
        col = RAINBOW[(i + seed) % len(RAINBOW)]
        d.text((x, 15 - b[1]), c, font=f, fill=col, stroke_width=sw, stroke_fill=(255, 255, 255)); x += widths[i]
    return pil2rgba(im)

@functools.lru_cache(maxsize=None)
def pill_spr(txt, size, bg=(255, 255, 255, 235), fg=(70, 45, 25), pad=(30, 14)):
    f = font(size); b = f.getbbox(txt)
    w, h = b[2] - b[0] + 2 * pad[0], b[3] - b[1] + 2 * pad[1]
    im = Image.new('RGBA', (w + 12, h + 12), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 9, w + 6, h + 9], h // 2, fill=(0, 0, 0, 50))
    d.rounded_rectangle([6, 4, w + 6, h + 4], h // 2, fill=bg)
    d.text((6 + pad[0] - b[0], 4 + pad[1] - b[1]), txt, font=f, fill=fg)
    return pil2rgba(im)

@functools.lru_cache(maxsize=None)
def tile_spr(ch, size, fill, fg=(70, 45, 25)):
    im = Image.new('RGBA', (size + 10, size + 14), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([5, 10, size + 5, size + 10], size // 5, fill=(0, 0, 0, 45))
    d.rounded_rectangle([5, 4, size + 5, size + 4], size // 5, fill=fill, outline=(255, 255, 255), width=5)
    if ch.strip():
        f = font(int(size * 0.62)); d.text((5 + size / 2, 4 + size / 2), ch, font=f, fill=fg, anchor='mm')
    return pil2rgba(im)

@functools.lru_cache(maxsize=None)
def card_spr(w, h, fill=(255, 255, 255, 240), outline=(255, 214, 120), ow=8):
    im = Image.new('RGBA', (w + 16, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([8, 16, w + 8, h + 16], 36, fill=(0, 0, 0, 40))
    d.rounded_rectangle([8, 8, w + 8, h + 8], 36, fill=fill, outline=outline, width=ow)
    return pil2rgba(im)

@functools.lru_cache(maxsize=None)
def circle_spr(r, fill, txt='', fs=0, fg=(255, 255, 255)):
    im = Image.new('RGBA', (2 * r + 8, 2 * r + 12), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([4, 8, 2 * r + 4, 2 * r + 8], fill=(0, 0, 0, 50)); d.ellipse([4, 4, 2 * r + 4, 2 * r + 4], fill=fill, outline=(255, 255, 255), width=5)
    if txt: d.text((r + 4, r + 4), txt, font=font(fs or int(r * 1.1)), fill=fg, anchor='mm')
    return pil2rgba(im)

def lunchbox_spr(color, lid_open=0.0):
    key = ('box', color, round(lid_open, 2))
    if key in _BOX: return _BOX[key]
    w, h = 420, 270; pad = 260
    im = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    bx, by = pad, pad + 40
    dark = tuple(int(c * 0.8) for c in color[:3])
    d.rounded_rectangle([bx, by + 14, bx + w, by + h + 14], 44, fill=(0, 0, 0, 45))
    d.rounded_rectangle([bx, by, bx + w, by + h], 44, fill=color, outline=(255, 255, 255), width=9)
    d.rounded_rectangle([bx + w // 2 - 55, by + 95, bx + w // 2 + 55, by + 165], 20, fill=(255, 255, 255))
    d.text((bx + w // 2, by + 130), '?', font=font(60), fill=color, anchor='mm')
    lid = Image.new('RGBA', (w + 40, 160), (0, 0, 0, 0)); ld = ImageDraw.Draw(lid)
    ld.rounded_rectangle([w // 2 - 50, 8, w // 2 + 90, 60], 20, outline=(255, 255, 255), width=12)
    ld.rounded_rectangle([20, 50, w + 20, 130], 36, fill=dark, outline=(255, 255, 255), width=9)
    ang = 110 * lid_open
    big = Image.new('RGBA', im.size, (0, 0, 0, 0)); big.alpha_composite(lid, (bx - 20, by - 110))
    # hinge at the back-left corner of the lid
    big = big.rotate(ang, center=(bx, by - 30), resample=Image.BICUBIC)
    im.alpha_composite(big)
    _BOX[key] = pil2rgba(im); return _BOX[key]
_BOX = {}

def ease_out_back(x):
    x = min(max(x, 0), 1); c1 = 1.70158; c3 = c1 + 1; return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

def pop(t, t0, d=0.35):
    """scale factor for pop-in starting at t0"""
    if t < t0: return 0.0
    return ease_out_back((t - t0) / d)

def pulse(t, times, amp=0.08, d=0.45):
    s = 0
    for tt in times:
        if tt <= t < tt + d: s = max(s, amp * math.sin(math.pi * (t - tt) / d))
    return s

def make_base(bgname, panel=True, panel_box=(470, 110, 1450, 975), header=None, frame=None):
    bg = cv2.imread(f'{ROOT}/assets/bgs/{bgname}.jpg')
    if isinstance(frame, tuple):
        blend(bg, pil2rgba(frame[0]), W / 2, H / 2)
    elif frame:
        blend(bg, pil2rgba(frame_overlay(frame)), W / 2, H / 2)
    elif panel:
        x0, y0, x1, y1 = panel_box
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        d.rounded_rectangle([x0 + 6, y0 + 14, x1 + 6, y1 + 14], 60, fill=(0, 0, 0, 40))
        d.rounded_rectangle([x0, y0, x1, y1], 60, fill=(255, 253, 246, 228), outline=(255, 255, 255, 255), width=10)
        blend(bg, pil2rgba(ov), W / 2, H / 2)
    if header: blend(bg, pill_spr(header, 40, bg=(255, 255, 255, 230), fg=(239, 108, 0)), 40 + pill_spr(header, 40).shape[1] / 2, 62)
    return bg

# ---------------- timeline ----------------
class TL:
    def __init__(s): s.t = 0.0; s.audio = []; s.scenes = []
    def clip(s, a, gap=0.0, at=None, vol=1.0, kind='voice'):
        t0 = s.t if at is None else at
        s.audio.append((t0, a, vol, kind))
        if at is None: s.t = t0 + len(a) / SR + gap
        return t0
    def wait(s, d): s.t += d

def V(key): return VOICE[key]
VOICE = {}; LET = {}

def letters_for(word): return [c if c.isalpha() else ' ' for c in word.upper().replace('.', '')]

# ---------------- scene builders ----------------
class Scene:
    def __init__(s, t0): s.t0 = t0; s.t1 = None
    def draw(s, fr, t): pass

_LULO_STATE = {}
def lulo_draw(fr, t, key, cx, cy, h, t_pop=None, bob=True):
    """Lulo with soft breathing (squash & stretch anchored at the feet) and a quick cross-fade when the pose changes"""
    sc = 1.0
    if t_pop is not None: sc = pop(t, t_pop, 0.4) if t < t_pop + 0.4 else 1.0
    if sc <= 0.01: return
    slot = (int(cx) // 80, int(cy) // 80); st = _LULO_STATE.get(slot)
    if st is None or (st['key'] != key and abs(t - st.get('t', t)) > 1.0):   # new scene / seek: no fade
        st = {'key': key, 'prev': None, 'tc': -9, 't': t}
    elif st['key'] != key:
        st = {'key': key, 'prev': st['key'], 'tc': t, 't': t}
    st['t'] = t; _LULO_STATE[slot] = st
    ph = 2 * math.pi * t / 1.4
    yy = cy + (9 * math.sin(ph) if bob else 0)
    sy = 1 + 0.022 * math.sin(ph * 2); sx = 1 - 0.012 * math.sin(ph * 2)
    e = t - st['tc']; fade = min(1.0, max(0.0, e / 0.18)); kick = 1 + 0.06 * math.sin(min(1, e / 0.3) * math.pi) if e < 0.3 else 1
    def one(k, a):
        base = sprite('L_' + k, h * sc * kick)
        bh, bw = base.shape[:2]; nh, nw = max(2, int(bh * sy)), max(2, int(bw * sx))
        spr = cv2.resize(base, (nw, nh), interpolation=cv2.INTER_LINEAR)
        blend(fr, spr, cx, yy + bh / 2 - nh / 2, a)          # keep feet planted
    if st['prev'] and fade < 1: one(st['prev'], 1 - fade)
    one(key, fade if (st['prev'] and fade < 1) else 1.0)

class HookScene(Scene):
    def __init__(s, tl, T, n_total):
        super().__init__(tl.t); s.base = make_base(getattr(T, 'HOOK_BG', 'meadow'), panel=False, header=f'Day {T.DAY} · {T.TOPIC}')
        s.n = n_total; s.inter = getattr(T, 'INTERACTIVE', False); s.cols = [(239, 83, 80), (66, 165, 245), (102, 187, 106), (255, 167, 38), (171, 71, 188)]
        s.fast = getattr(T, 'FAST_HOOK', False)
        if s.fast:
            s.burst = [w[0] for w in T.WORDS][:10]
            tl.clip(sfx_whoosh(), at=tl.t, vol=0.5, kind='sfx')
            for i in range(len(s.burst)): tl.clip(sfx_pop(), at=tl.t + 0.1 + i * 0.12, vol=0.45, kind='sfx')
            s.l0 = tl.clip(V('hook0'), 0.15); s.l1 = tl.clip(V('hook1'), 0.1); s.l2 = s.l1
            s.tc = s.l0; tl.clip(sfx_ding(), at=tl.t, vol=0.6, kind='sfx'); tl.wait(0.25)
            s.lines = [(s.l0, T.HOOK_TEXT[0]), (s.l1, T.HOOK_TEXT[1])]
        else:
            tl.wait(0.25); tl.clip(sfx_whoosh(), at=tl.t, vol=0.5, kind='sfx')
            s.l0 = tl.clip(V('hook0'), 0.45); s.l1 = tl.clip(V('hook1'), 0.4); s.l2 = tl.clip(V('hook2'), 0.3)
            s.tc = tl.t; tl.clip(sfx_ding(), at=tl.t, vol=0.6, kind='sfx'); tl.wait(0.6)
            s.lines = [(s.l0, T.HOOK[0]), (s.l1, T.HOOK[1]), (s.l2, T.HOOK[2])]
        s.t1 = tl.t
    def draw(s, fr, t):
        fr[:] = s.base
        if getattr(s, 'inter', False):
            key = 'hi_gift' if t < s.l0 - s.t0 + 1.2 else ('worried' if t < s.l2 - s.t0 else 'determined')
        else:
            key = 'cry' if t < s.l1 - s.t0 else ('shock' if t < s.l2 - s.t0 else 'idea')
        if getattr(s, 'fast', False):
            key = 'hi_gift' if t < s.l1 - s.t0 else 'excited'
            lulo_draw(fr, t, key, 960, 560, 460, t_pop=0.0)
            pos = [(230, 330), (1690, 330), (210, 760), (1710, 760), (520, 220), (1400, 220), (470, 930), (1450, 930), (760, 950), (1160, 950)]
            for i, kk in enumerate(s.burst):
                sc = pop(t, 0.1 + i * 0.12, 0.35)
                if sc > 0.02:
                    x, y = pos[i % len(pos)]; h = 250 * sc * (1 + 0.04 * math.sin(t * 5 + i))
                    blend(fr, sprite('I_' + kk, h), x, y + 10 * math.sin(t * 3 + i))
            txt = None
            for tt, l in s.lines:
                if t >= tt - s.t0: txt = l
            if txt:
                sp = pill_spr(txt, 70, bg=(255, 255, 255, 245), fg=(200, 40, 40), pad=(44, 20)); blend(fr, sp, 960, 110)
            sc = pop(t, s.tc - s.t0)
            if sc > 0.02: blend(fr, cv2.resize(counter_spr(0, s.n), None, fx=sc, fy=sc), 1700, 62)
            return
        lulo_draw(fr, t, key, 960, 400, 520, t_pop=0.05)
        for i, c in enumerate(s.cols):
            sh = math.sin(2 * math.pi * (t * 3 + i * 0.37)) * (8 if t > s.l1 - s.t0 else 2)
            box = lunchbox_spr(c, 0)
            sp = cv2.resize(box, (int(box.shape[1] * 0.6), int(box.shape[0] * 0.6)))
            blend(fr, sp, 250 + i * 355 + sh, 830 - 25 * (i % 2))
        txt = None
        for tt, l in s.lines:
            if t >= tt - s.t0: txt = l
        if txt:
            sp = pill_spr(txt, 64, bg=(255, 255, 255, 240), fg=(70, 45, 25), pad=(40, 18)); blend(fr, sp, 960, 110)
        if t >= s.tc - s.t0:
            sc = pop(t, s.tc - s.t0)
            if sc > 0.02: blend(fr, cv2.resize(counter_spr(0, s.n), None, fx=sc, fy=sc), 1700, 62)

@functools.lru_cache(maxsize=None)
def counter_spr(n, tot): return pill_spr(f'Found {n}/{tot}', 42, bg=(255, 241, 118, 245), fg=(120, 60, 0))

FRAMES = ['tv', 'stage', 'notebook', 'woodframe', 'tablet', 'whiteboard']
REWARDS = []
def silhouette_spr(key, h, light=False):
    sk = ('SL_' if light else 'S_') + key
    if sk not in SPR:
        a = SPR['I_' + key].copy(); a[..., :3] = (235, 245, 250) if light else (90, 60, 60); SPR[sk] = a
    return sprite(sk, h)

LULO_SEQ = [('wow', 'party', 'wink'), ('shock', 'pose1', 'love'), ('wow', 'pose3', 'wink'), ('think', 'party', 'idea'),
            ('shock', 'pose2', 'love'), ('wow', 'pose4', 'wink')]

class WordScene(Scene):
    def __init__(s, tl, idx, item, T, bgname, boxcol, n_total, frame='tv', seq=None):
        super().__init__(tl.t); k, w, sent, act = item; s.k = k; s.w = w; s.idx = idx; s.n_total = n_total
        fr = get_frame(frame); s.cb = fr[1]; s.lulo = fr[2]; s.dark = fr[3].endswith('_dark'); s.hud = fr[3].replace('_dark', '')
        s.base = make_base(bgname, header=None, frame=fr)
        hdr = pill_spr(f'Day {T.DAY} · {T.TOPIC}', 40, bg=(255, 255, 255, 230), fg=(239, 108, 0))
        blend(s.base, hdr, 40 + hdr.shape[1] / 2, 62)
        s.cpos = (40 + counter_spr(n_total, n_total).shape[1] / 2, 140)
        s.boxcol = boxcol; s.seq = seq or LULO_SEQ[idx % len(LULO_SEQ)]
        s.inter = getattr(T, 'INTERACTIVE', False); s.sil = 0
        if s.inter:
            s.sil = 1.3  # silhouette guess time
            tl.clip(sfx_pop(), at=tl.t + 0.15, vol=0.6, kind='sfx'); tl.clip(sfx_tick(), at=tl.t + 0.7, vol=0.35, kind='sfx')
            tl.clip(sfx_pop(), at=tl.t + 0.15 + s.sil, vol=0.7, kind='sfx'); tl.clip(sfx_ding(1318.5), at=tl.t + 0.2 + s.sil, vol=0.25, kind='sfx')
            s.reveal = 0.15 + s.sil; tl.wait(0.6 + s.sil)
            s.reward = REWARDS[idx % len(REWARDS)] if REWARDS else None
            s.good_face = ['thumbs_up', 'cheer', 'laugh', 'excited'][idx % 4]
        else:
            tl.clip(sfx_pop(), at=tl.t + 0.15, vol=0.7, kind='sfx'); s.reveal = 0.15
            tl.wait(0.6)
        tg = 0.7 if getattr(T, 'TIGHT', False) else 0.9; s_tg = tg
        s.tw = tl.clip(V(f'{k}_w'), tg); s.tsay = tl.clip(V(f'{k}_say'), tg)
        s.tspell = tl.clip(V('spell'), 0.55)
        s.letters = letters_for(w); s.lt = []
        for i, c in enumerate(s.letters):
            if c == ' ': s.lt.append(tl.t); tl.wait(0.4); continue
            a = LET[c]; t0 = tl.clip(a, at=tl.t); s.lt.append(t0)
            last = all(cc == ' ' for cc in s.letters[i + 1:])
            tl.t = t0 + (len(a) / SR + 0.7 if last else max(0.8 if s_tg < 0.9 else 0.9, len(a) / SR + (0.35 if s_tg < 0.9 else 0.4)))
        s.tw2 = tl.clip(V(f'{k}_w'), 1.0 if s_tg >= 0.9 else 0.8)
        s.ts = tl.clip(V(f'{k}_s'), tg)
        ae = getattr(T, 'ACTION_EVERY', 1)
        if idx % ae == 0: s.ta = tl.clip(V(f'{k}_a'), 1.0)
        else: s.ta = 1e9
        s.tturn = tl.clip(V('turn'), 0.0)
        tw_ = getattr(T, 'TURN_WAIT', 3.2); nt = 3 if tw_ >= 3 else 2
        for j in range(nt): tl.clip(sfx_tick(), at=tl.t + 0.8 + j * 0.8, vol=0.45, kind='sfx')
        tl.wait(tw_); s.tfound = tl.t; tl.clip(sfx_ding(1568), at=tl.t, vol=0.4, kind='sfx'); s.tgood = tl.clip(V(f'good{idx % 4}'), 0.8)
        s.t1 = tl.t; s.sent = sent; s.act = act
        s.pulses = [s.tw - s.t0, s.tsay - s.t0, s.tw2 - s.t0]
        x0, y0, x1, y1 = s.cb; s.cw, s.ch = x1 - x0, y1 - y0; s.cx = (x0 + x1) / 2
        s.ty = y0 + 0.085 * s.ch; s.iy = y0 + 0.50 * s.ch; s.by = y0 + 0.91 * s.ch
        s.item_h = fit_h('I_' + k, 0.78 * s.cw, 0.68 * s.ch)
        s.tsize = int(min(118 if len(w) < 10 else 100, 0.165 * s.ch))
        s.ssize = int(min(56, 0.09 * s.ch))
    def draw(s, fr, t):
        fr[:] = s.base; T0 = s.t0
        if s.inter and 0.15 <= t < s.reveal:
            wob = 1 + 0.03 * math.sin(t * 9)
            blend(fr, silhouette_spr(s.k, s.item_h * wob * min(1, (t - 0.15) / 0.25 + 0.01), s.dark), s.cx, s.iy)
            q = text_spr('What is it?', int(min(80, 0.12 * s.ch)), color=(239, 108, 0), sw=10); blend(fr, q, s.cx, s.ty)
            blend(fr, circle_spr(46, (255, 202, 40), '?', 70, (120, 60, 0)), s.cx + s.item_h * 0.42, s.iy - s.item_h * 0.38 + 8 * math.sin(t * 6))
        if t < (0.6 if s.inter else s.reveal + 0.45):
            lo = min(1, max(0, t / (0.35)))
            box = lunchbox_spr(s.boxcol, round(lo, 2)); a = max(0.0, 1 - max(0, t - (0.15 if s.inter else s.reveal) - 0.1) / 0.3)
            k = 0.9 * s.ch / 865
            if a > 0: blend(fr, cv2.resize(box, (int(box.shape[1] * k), int(box.shape[0] * k))), s.cx, s.iy + 25 * k, a)
        sc = pop(t, s.reveal, 0.45)
        if sc > 0.01:
            bob = 0.01 * s.ch * math.sin(2 * math.pi * t / 1.6)
            hh = s.item_h * sc * (1 + pulse(t, s.pulses) + 0.015 * math.sin(2 * math.pi * t / 0.8))
            blend(fr, sprite('I_' + s.k, hh), s.cx, s.iy + bob)
        if t >= s.tw - T0:
            ws = word_spr(s.w, s.tsize, s.idx); sc2 = pop(t, s.tw - T0, 0.3)
            if sc2 > 0.02: blend(fr, cv2.resize(ws, None, fx=sc2, fy=sc2), s.cx, s.ty)
        n = len(s.letters); size = int(min(110, 0.13 * s.ch, s.cw * 0.98 / n - 6))
        if s.tspell - T0 <= t < s.ts - T0:
            x0 = s.cx - (n * (size + 6)) / 2 + (size + 6) / 2
            for i, c in enumerate(s.letters):
                if c == ' ': continue
                lt = s.lt[i] - T0; on = t >= lt
                nxt = s.lt[i + 1] - T0 if i + 1 < n else 1e9
                cur = on and t < nxt
                fill = (255, 202, 40) if (cur and t < s.tw2 - T0) else ((255, 236, 179) if on else (225, 225, 225))
                sp = tile_spr(c if on else ' ', size, fill)
                yy = s.by - (14 * math.sin(math.pi * min(1, (t - lt) / 0.25)) if on and t - lt < 0.25 else 0)
                blend(fr, sp, x0 + i * (size + 6), yy)
        if t >= s.ts - T0:
            txt = s.sent if t < s.ta - T0 else s.act
            sp = text_spr(txt, s.ssize, color=(255, 255, 255) if s.dark else (70, 45, 25), stroke=(30, 60, 45) if s.dark else (255, 255, 255), sw=8)
            if sp.shape[1] > s.cw * 0.98: sp = cv2.resize(sp, None, fx=s.cw * 0.98 / sp.shape[1], fy=s.cw * 0.98 / sp.shape[1], interpolation=cv2.INTER_AREA)
            blend(fr, sp, s.cx, s.by)
        if s.inter and t < s.reveal: key = 'think2' if s.idx % 2 == 0 else 'peek'
        elif t < s.tspell - T0: key = s.seq[0]
        elif t < s.ta - T0: key = s.seq[1]
        elif s.inter and t >= s.tgood - T0: key = s.good_face
        else: key = s.seq[2]
        lx, ly, lh = s.lulo
        lulo_draw(fr, t, key, lx, ly, lh)
        if s.inter and s.reward and t >= s.tgood - T0:
            scr = pop(t, s.tgood - T0, 0.35)
            if scr > 0.02:
                ry = ly - lh / 2 - 105
                blend(fr, circle_spr(85, (255, 241, 118)), lx, ry)
                blend(fr, sprite('R_' + s.reward, fit_h('R_' + s.reward, 140, 130) * scr), lx, ry)
                st_ = t - (s.tgood - T0)
                if st_ < 0.7:
                    for j in range(6):
                        a_ = j * math.pi / 3; rr = 90 + st_ * 80
                        blend(fr, circle_spr(9, (255, 235, 59)), lx + rr * math.cos(a_), ry + rr * math.sin(a_), max(0, 1 - st_ / 0.7))
        if s.tturn - T0 <= t < s.tgood - T0:
            sc3 = pop(t, s.tturn - T0, 0.3); b = pill_spr('Your turn!', 50, bg=(102, 187, 106, 250), fg=(255, 255, 255))
            if sc3 > 0.02: blend(fr, cv2.resize(b, None, fx=sc3, fy=sc3), lx, ly - lh / 2 - 60)
        nfound = s.idx + 1 if t >= 0.2 else s.idx
        blend(fr, counter_spr(nfound, s.n_total), *s.cpos)

class GameScene(Scene):
    def __init__(s, tl, T, rounds, bgname, first_line=True, frame='whiteboard'):
        super().__init__(tl.t); s.base = make_base(bgname, header=(f'Day {T.DAY} · {T.TOPIC}' if T.DAY else T.TOPIC), frame=frame); s.r = []
        tl.clip(sfx_whoosh(seed=3), at=tl.t, vol=0.5, kind='sfx'); tl.wait(0.25)
        s.tintro = tl.clip(V('game1'), 0.4)
        for ri, (target, opts) in enumerate(rounds):
            r = {'target': target, 'opts': opts, 'name': dict((k, w) for k, w, _, _ in T.WORDS)[target]}
            if target in getattr(T, 'PLURALS', ()): r['qtext'] = f"Where are the {r['name'].lower()}?"
            r['t0'] = tl.t; tl.clip(sfx_pop(), at=tl.t, vol=0.5, kind='sfx'); tl.wait(0.4)
            r['tq'] = tl.clip(V(f'{target}_where'), 0.35); r['tabc'] = tl.clip(V('abc'), 0.25)
            for j in range(3): tl.clip(sfx_tick(), at=tl.t + j * 0.8, vol=0.5, kind='sfx')
            tl.wait(2.4); r['tans'] = tl.t; tl.clip(sfx_correct(), at=tl.t, vol=0.5, kind='sfx'); tl.wait(0.2)
            ci = opts.index(target); tl.clip(V(['its_a', 'its_b', 'its_c'][ci]), 0.3)
            if ri == len(rounds) - 1: tl.clip(V('yay'), 0.4)
            else: tl.wait(0.3)
            r['t1'] = tl.t; s.r.append(r)
        s.t1 = tl.t
    def draw(s, fr, t):
        fr[:] = s.base; T0 = s.t0; tg = t + T0
        r = s.r[0]
        for rr in s.r:
            if tg >= rr['t0']: r = rr
        if tg < s.r[0]['t0']:
            sp = word_spr('Game time!', 130, 3); sc = pop(t, 0.1); blend(fr, cv2.resize(sp, None, fx=max(sc, .01), fy=max(sc, .01)), 960, 480)
            lulo_draw(fr, t, 'party', 255, 790, 360); return
        lt = tg - r['t0']
        q = text_spr(r.get('qtext') or f"Where is the {r['name'].lower()}?", 76, color=(239, 108, 0), sw=10); blend(fr, q, 960, 200)
        ans = tg >= r['tans']
        for j, k in enumerate(r['opts']):
            cx = 610 + j * 350; sc = pop(lt, 0.05 + j * 0.08, 0.35)
            if sc < 0.02: continue
            good = k == r['target']
            outline = (102, 187, 106) if (ans and good) else (255, 214, 120)
            cs = card_spr(320, 400, outline=outline, ow=12 if (ans and good) else 8)
            a = 0.35 if (ans and not good) else 1.0
            bounce = 1 + (0.08 * math.sin(math.pi * min(1, (tg - r['tans']) / 0.4)) if ans and good else 0)
            blend(fr, cv2.resize(cs, None, fx=sc * bounce, fy=sc * bounce), cx, 560, a)
            blend(fr, sprite('I_' + k, fit_h('I_' + k, 295, 330) * sc * bounce), cx, 552, a)
            lab = circle_spr(40, (66, 165, 245) if not (ans and good) else (102, 187, 106), 'ABC'[j])
            blend(fr, cv2.resize(lab, None, fx=sc, fy=sc), cx, 362, a)
        # countdown dots
        if tg >= r['tabc'] and not ans:
            el = tg - r['tabc'] - 0.0
            for j in range(3):
                on = el >= j * 0.8 + 0.4
                blend(fr, circle_spr(18, (255, 167, 38) if on else (220, 220, 220)), 900 + j * 60, 820)
        if ans:
            blend(fr, text_spr('Great job!', 70, color=(102, 187, 106), sw=10), 960, 850)
        lulo_draw(fr, t, 'idea' if ans else 'think', 255, 790, 360)

class ReviewScene(Scene):
    def __init__(s, tl, T, bgname):
        super().__init__(tl.t); s.base = make_base(bgname, header=f'Day {T.DAY} · {T.TOPIC}', panel_box=(330, 100, 1590, 990))
        s.items = [k for k, _, _, _ in T.WORDS]; s.names = dict((k, w) for k, w, _, _ in T.WORDS)
        tl.clip(sfx_whoosh(seed=5), at=tl.t, vol=0.5, kind='sfx'); tl.wait(0.2)
        s.tr = tl.clip(V('review'), 0.4); s.ts = []
        for k in s.items:
            t0 = tl.clip(V(f'{k}_w'), 0.0); s.ts.append(t0); tl.t = t0 + max(1.5, len(V(f'{k}_w')) / SR + 0.6)
        tl.wait(0.3); s.t1 = tl.t
    def draw(s, fr, t):
        fr[:] = s.base; tg = t + s.t0
        cur = -1
        for i, tt in enumerate(s.ts):
            if tg >= tt: cur = i
        for i, k in enumerate(s.items):
            cx = 480 + (i % 5) * 240; cy = 205 + (i // 5) * 172
            sc = pop(t, 0.05 + i * 0.03, 0.3)
            if sc < 0.02: continue
            big = 1.0
            if i == cur: big = 1.18 + 0.06 * math.sin(math.pi * min(1, (tg - s.ts[i]) / 0.35))
            if i == cur: blend(fr, circle_spr(88, (255, 241, 118)), cx, cy)
            blend(fr, sprite('I_' + k, fit_h('I_' + k, 175, 140) * sc * big), cx, cy, 1.0 if (cur < 0 or i <= cur) else 0.55)
        if 0 <= cur:
            blend(fr, word_spr(s.names[s.items[cur]], 92, cur), 960, 912)
        else:
            blend(fr, word_spr('Say it fast!', 92, 2), 960, 912)
        lulo_draw(fr, t, 'party' if cur >= 0 else 'wow', 170, 820, 300)

class OutroScene(Scene):
    def __init__(s, tl, T, bgname):
        super().__init__(tl.t); s.base = make_base(bgname, panel=False, header=f'Day {T.DAY} · {T.TOPIC}')
        s.items = [k for k, _, _, _ in T.WORDS]
        tl.clip(sfx_correct(), at=tl.t, vol=0.5, kind='sfx'); tl.wait(0.3)
        s.inter = getattr(T, 'INTERACTIVE', False); s.tbye = None
        if s.inter and 'gift_open' in VOICE:
            tl.clip(V('gift_open'), 0.5); s.tbye = tl.t - s.t0
        tl.clip(V('bye'), 1.6); s.t1 = tl.t
    def draw(s, fr, t):
        fr[:] = s.base
        n = len(s.items)
        if s.inter:
            for i, k in enumerate(s.items):
                row = i % 2; j = i // 2
                cx = 135 + j * 183 + 6 * math.sin(t * 1.3 + i); cy = (190 if row == 0 else 935) + 12 * math.sin(2 * math.pi * t / 1.2 + i)
                sc = pop(t, 0.05 + i * 0.04, 0.3)
                if sc > 0.02: blend(fr, sprite('I_' + k, fit_h('I_' + k, 150, 130) * sc), cx, cy)
            key = 'gift' if (s.tbye is None or t < s.tbye) else 'party'
            lulo_draw(fr, t, key, 960, 560, 470 if key == 'gift' else 440, t_pop=0.0)
            return
        for i, k in enumerate(s.items):
            row = i % 2; j = i // 2
            cx = 135 + j * 183 + 6 * math.sin(t * 1.3 + i); cy = (190 if row == 0 else 935) + 12 * math.sin(2 * math.pi * t / 1.2 + i)
            sc = pop(t, 0.05 + i * 0.04, 0.3)
            if sc > 0.02: blend(fr, sprite('I_' + k, fit_h('I_' + k, 150, 130) * sc), cx, cy)
        lulo_draw(fr, t, 'love' if t < 2.5 else 'party', 960, 560, 440, t_pop=0.0)
        blend(fr, counter_spr(n, n), 1700, 62)

# ---------------- main ----------------
def build(T, voice_dir):
    global CUR_T; CUR_T = T
    for f in os.listdir(voice_dir):
        if f.endswith('.wav'): VOICE[f[:-4]] = sf.read(f'{voice_dir}/{f}')[0].astype(np.float32)
    for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ': LET[c] = sf.read(f'{ROOT}/letters_final_loud/{c}.wav')[0].astype(np.float32)
    for k, _, _, _ in T.WORDS: SPR['I_' + k] = load_rgba(f'{ROOT}/{T.ITEM_DIR}/{k}.png')
    if getattr(T, 'INTERACTIVE', False):
        import glob as _g
        pool = sorted(p for d in ('food', 'dino', 'space', 'birds', 'insects', 'weather') for p in _g.glob(f'{ROOT}/assets/review/{d}/*.png'))
        rng_ = random.Random(T.DAY * 31); rng_.shuffle(pool); REWARDS.clear()
        for p in pool[:len(T.WORDS)]:
            key = os.path.basename(os.path.dirname(p)) + '.' + os.path.basename(p)[:-4]; SPR['R_' + key] = load_rgba(p); REWARDS.append(key)
    for d_ in ('lulo', 'lulo2'):
        if os.path.isdir(f'{ROOT}/assets/{d_}'):
            for f in os.listdir(f'{ROOT}/assets/{d_}'): SPR['L_' + f[:-4]] = load_rgba(f'{ROOT}/assets/{d_}/{f}')
    tl = TL(); n = len(T.WORDS)
    tl.scenes.append(HookScene(tl, T, n))
    bgs = T.BGS; cols = [(239, 83, 80), (66, 165, 245), (102, 187, 106), (255, 167, 38), (171, 71, 188), (38, 198, 218)]
    gi = 0; rng = random.Random(T.DAY * 7919)
    frames = []
    while len(frames) < n:
        f = ALL_FRAMES[:]; rng.shuffle(f)
        if frames and f[0] == frames[-1]: f.append(f.pop(0))
        frames += f
    bgs = bgs[:]; rng.shuffle(bgs)
    seqs = LULO_SEQ[:]; rng.shuffle(seqs)
    cols = cols[:]; rng.shuffle(cols)
    for i, item in enumerate(T.WORDS):
        tl.scenes.append(WordScene(tl, i, item, T, bgs[i % len(bgs)], cols[i % len(cols)], n, frame=frames[i], seq=seqs[i % len(seqs)]))
        if (i + 1) in T.GAMES_AFTER:
            tl.scenes.append(GameScene(tl, T, T.GAME_ROUNDS[gi], T.GAME_BGS[gi], frame=['whiteboard', 'notebook', 'stage', 'tablet'][gi % 4])); gi += 1
    tl.scenes.append(ReviewScene(tl, T, T.REVIEW_BG))
    tl.scenes.append(OutroScene(tl, T, T.OUTRO_BG))
    return tl

CUR_T = None
def mix(tl, path, seed):
    dur = tl.t + 0.5; n = int(dur * SR); v = np.zeros(n, np.float32); fx = np.zeros(n, np.float32)
    ins = np.zeros(n, np.float32)       # 'inst': instrument sounds, loud and they also duck the music
    for t0, a, vol, kind in tl.audio:
        i = int(t0 * SR); j = min(n, i + len(a)); (v if kind == 'voice' else ins if kind == 'inst' else fx)[i:j] += a[:j - i] * vol
    v /= max(1e-6, np.max(np.abs(v))) / 0.92
    mk = getattr(CUR_T, 'MUSIC', '')
    import music2; m = getattr(music2, mk + '_music')(dur) if mk in ('road', 'zoom', 'happy') else jingle_music(dur) if mk == 'jingle' else (farm_music(dur) if mk == 'farm' else (party_music(dur) if mk == 'party' else music(dur, seed=seed)))
    # duck music under voice
    env = np.convolve(np.abs(v), np.ones(int(0.15 * SR)) / (0.15 * SR), 'same'); duck = np.where(env > 0.02, 0.6, 1.0)
    # instruments: the music drops out almost completely so the instrument is heard clearly
    envi = np.convolve(np.abs(ins), np.ones(int(0.3 * SR)) / (0.3 * SR), 'same'); duck = np.where(envi > 0.01, 0.06, duck)
    duck = np.convolve(duck, np.ones(int(0.2 * SR)) / (0.2 * SR), 'same')
    mv = getattr(CUR_T, 'MUSIC_VOL', 0.085)
    out = v + fx * 0.7 + ins + m * mv * duck
    out = np.tanh(out * 1.05) * 0.95
    sf.write(path, out, SR)

def render(tl, out_mp4, times=None):
    fr = np.zeros((H, W, 3), np.uint8)
    def frame_at(t):
        sc = tl.scenes[-1]
        for s in tl.scenes:
            if s.t0 <= t < s.t1: sc = s; break
        sc.draw(fr, t - sc.t0)
        # short crossfade from previous scene (0.2s)
        k = tl.scenes.index(sc)
        if k > 0 and t - sc.t0 < 0.2:
            prev = tl.scenes[k - 1]; tmp = fr.copy(); prev.draw(fr, t - prev.t0); a = (t - sc.t0) / 0.2
            cv2.addWeighted(tmp, a, fr, 1 - a, 0, dst=fr)
        return fr
    if times:
        for t in times:
            cv2.imwrite(f'{out_mp4}_{t:.1f}.jpg', frame_at(t), [cv2.IMWRITE_JPEG_QUALITY, 90])
        return
    nf = int(tl.t * FPS) + 1
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', out_mp4 + '.tmp.mp4'], stdin=subprocess.PIPE)
    for i in range(nf):
        p.stdin.write(frame_at(i / FPS).tobytes())
        if i % 600 == 0: print('frame', i, '/', nf, flush=True)
    p.stdin.close(); p.wait()
    os.replace(out_mp4 + '.tmp.mp4', out_mp4 + '.video.mp4')

if __name__ == '__main__':
    T = importlib.import_module(sys.argv[1]); out = sys.argv[2]
    tl = build(T, T.VOICE_DIR)
    print('duration', round(tl.t, 1), 'scenes', [(type(s).__name__, round(s.t0, 1)) for s in tl.scenes][:6], flush=True)
    if len(sys.argv) > 3 and sys.argv[3] == '--preview':
        render(tl, out, [float(x) for x in sys.argv[4].split(',')])
    else:
        mix(tl, out + '.wav', T.DAY)
        render(tl, out)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', out + '.video.mp4', '-i', out + '.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out + '_1080p.mp4'], check=True)
        print('done', flush=True)
