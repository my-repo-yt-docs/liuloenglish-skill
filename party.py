"""Lulo's New Year Party – Countdown 10 to 1. LULO_FPS=60 PARTY_DEMO=2 python3 party.py topics.party_story out/name [--preview t,t]"""
import sys, os, math, subprocess, importlib
import numpy as np, cv2, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from render import sprite, blend, pop, word_spr, pill_spr, text_spr, lulo_draw, TL, V, SPR, load_rgba, ROOT, W, H
from lib_audio import *
from story2 import rot, alive, real, heart_spr, silhouette
from farm import bubble, farm_bg, item
from farm2 import confetti, sunburst, zoom_punch, pillc
from peek import framed_word, FRAME_ORDER, ease, back


import functools
from PIL import Image, ImageDraw, ImageFilter
from render import font, RAINBOW, pil2rgba
from frames import IMG_FRAMES
@functools.lru_cache(maxsize=None)
def fword_spr(txt, size=200, seed=0):
    """bold rainbow letters with a dark outline and soft shadow, cropped tight (reads well on light frames)"""
    f = font(size); sw = max(6, size // 18); trk = int(size * .01)
    widths = [f.getlength(c) + trk for c in txt]; tw = int(sum(widths)) + 4 * sw + 20
    b = f.getbbox('Hg', stroke_width=sw); hh = b[3] - b[1] + 4 * sw + 20
    im = Image.new('RGBA', (tw, hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sh = Image.new('RGBA', (tw, hh), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    cols = [c for c in RAINBOW if c != (255, 202, 40)]; x = 2 * sw + 6
    for i, c in enumerate(txt):
        y = 2 * sw - b[1] + 4
        ds.text((x + sw * .6, y + sw * .9), c, font=f, fill=(60, 30, 20, 110), stroke_width=sw, stroke_fill=(60, 30, 20, 110))
        d.text((x, y), c, font=f, fill=cols[(i + seed) % len(cols)], stroke_width=sw, stroke_fill=(78, 42, 28)); x += widths[i]
    out = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(sw * .6)), im)
    a = np.array(out)[..., 3]; ys, xs = np.where(a > 10)
    return pil2rgba(out.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)))

@functools.lru_cache(maxsize=None)
def speech_bubble(txt, col=(255, 112, 67), size=62, tail='right'):
    """rounded bubble, thick colour border, soft shadow, tail pointing down toward the speaker (drawn at 2x)"""
    S = 2; f = font(size * S); b = f.getbbox(txt); tw, th = b[2] - b[0], b[3] - b[1]
    px, py, bw_, r = 46 * S, 30 * S, 10 * S, 52 * S
    w, h = tw + 2 * px, th + 2 * py; th_ = 46 * S; W2, H2 = w + 40 * S, h + th_ + 40 * S
    im = Image.new('RGBA', (W2, H2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x0, y0 = 14 * S, 10 * S; x1, y1 = x0 + w, y0 + h
    tx = x1 - w * .28 if tail == 'right' else x0 + w * .28
    tail_pts = [(tx - 34 * S, y1 - 6 * S), (tx + 30 * S, y1 - 6 * S), (tx + (34 if tail == 'right' else -34) * S, y1 + th_)]
    sh = Image.new('RGBA', (W2, H2), (0, 0, 0, 0)); dsh = ImageDraw.Draw(sh)
    dsh.rounded_rectangle([x0 + 8 * S, y0 + 12 * S, x1 + 8 * S, y1 + 12 * S], r, fill=(60, 30, 20, 90))
    dsh.polygon([(x + 8 * S, y + 12 * S) for x, y in tail_pts], fill=(60, 30, 20, 90))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(7 * S))); d = ImageDraw.Draw(im)
    d.rounded_rectangle([x0, y0, x1, y1], r, fill=col); d.polygon(tail_pts, fill=col)
    inner = [(tx - 34 * S + bw_ * 1.6, y1 - 6 * S - bw_), (tx + 30 * S - bw_ * 1.6, y1 - 6 * S - bw_), (tail_pts[2][0] + (-bw_ if tail == 'right' else bw_) * .9, tail_pts[2][1] - bw_ * 2.6)]
    d.rounded_rectangle([x0 + bw_, y0 + bw_, x1 - bw_, y1 - bw_], r - bw_, fill=(255, 253, 246)); d.polygon(inner, fill=(255, 253, 246))
    d.text(((x0 + x1) / 2, (y0 + y1) / 2), txt, font=f, fill=(78, 42, 28), anchor='mm')
    im = im.resize((W2 // S, H2 // S), Image.LANCZOS)
    return pil2rgba(im)

PFRAMES = ['wood_sign', 'notebook_pencil', 'tv_red', 'cloud_sky', 'chalkboard']
def party_frame(fr, kind, word, ikey, ci, cx, cy, fw=700, sc=1.0, alpha=1.0):
    """user's frame image; inside: the item picture on the left and the word filling the rest"""
    if fw * sc < 80 or alpha <= .01: return
    f = SPR['FR_' + kind]; k = fw * sc / f.shape[1]; fs = cv2.resize(f, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    blend(fr, fs, cx, cy, alpha)
    x0, y0, x1, y1 = IMG_FRAMES[kind]; bw, bh = (x1 - x0) * k, (y1 - y0) * k
    bx0 = cx - fs.shape[1] / 2 + x0 * k; byc = cy - fs.shape[0] / 2 + (y0 + y1) / 2 * k
    ic = item(ikey, max(bh * .42, 4)); iw = ic.shape[1]; gap = bw * .03
    if iw > bw * .26:                       # wide icons (xylophone, piano) must not squeeze the word
        k2 = bw * .26 / iw; ic = cv2.resize(ic, None, fx=k2, fy=k2, interpolation=cv2.INTER_AREA); iw = ic.shape[1]
    ws = fword_spr(word, 200, ci); z = min((bw * .94 - iw - gap) / ws.shape[1], bh * .6 / ws.shape[0])
    ws = cv2.resize(ws, None, fx=z, fy=z, interpolation=cv2.INTER_AREA)
    gw = iw + gap + ws.shape[1]; gx = bx0 + bw / 2 - gw / 2          # icon + word centred as one group
    blend(fr, ic, gx + iw / 2, byc, alpha); blend(fr, ws, gx + iw + gap + ws.shape[1] / 2, byc, alpha)

NUMS = ['One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten']
NUMCOL = [(239, 83, 80), (255, 167, 38), (255, 202, 40), (102, 187, 106), (38, 166, 154),
          (66, 165, 245), (92, 107, 192), (171, 71, 188), (236, 64, 122), (255, 112, 67)]

def scl(spr, k):
    k = max(k, .01); return cv2.resize(spr, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR)

def hue_shift(img, dh):
    hsv = cv2.cvtColor(img[..., :3], cv2.COLOR_BGR2HSV); hsv[..., 0] = (hsv[..., 0].astype(int) + dh) % 180
    out = img.copy(); out[..., :3] = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR); return out

BALLOON_HUES = [0, 30, 60, 100, 140]          # red, yellow, green, blue, purple
def item_key(k, j):
    return f'balloon_c{j % 5}' if k == 'balloon' else k

# ---------- fireworks ----------
def burst(fr, e, cx, cy, col, seed=0, r=230, dur=1.5):
    """additive firework burst: rays + sparkles, fades out"""
    if not 0 <= e < dur: return
    rng = np.random.default_rng(seed); u = ease(e / (dur * .55)); fade = 1 - max(0, (e - dur * .4) / (dur * .6))
    x0, y0, x1, y1 = int(cx - r * 1.2), int(cy - r * 1.2), int(cx + r * 1.2), int(cy + r * 1.3)
    x0c, y0c, x1c, y1c = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if x1c <= x0c or y1c <= y0c: return
    lay = np.zeros((y1 - y0, x1 - x0, 3), np.uint8); ox, oy = cx - x0, cy - y0
    c = tuple(int(v * fade) for v in col[::-1]); wc = tuple(int(255 * fade) for _ in range(3))
    n = 26
    for i in range(n):
        a = 2 * math.pi * i / n + rng.uniform(-.06, .06); rr = r * u * rng.uniform(.8, 1.05); sag = 40 * (e / dur) ** 2
        p1 = (int(ox + math.cos(a) * rr * .55), int(oy + math.sin(a) * rr * .55 + sag * .5))
        p2 = (int(ox + math.cos(a) * rr), int(oy + math.sin(a) * rr + sag))
        cv2.line(lay, p1, p2, c, 6, cv2.LINE_AA); cv2.circle(lay, p2, 7, wc, -1, cv2.LINE_AA)
    if e < .25: cv2.circle(lay, (int(ox), int(oy)), int(60 * (1 - e / .25)), (255, 255, 255), -1, cv2.LINE_AA)
    glow = cv2.GaussianBlur(cv2.resize(lay, None, fx=.25, fy=.25), (0, 0), 3); glow = cv2.resize(glow, (lay.shape[1], lay.shape[0]))
    lay = cv2.add(lay, glow)
    sub = fr[y0c:y1c, x0c:x1c]; cv2.add(sub, lay[y0c - y0:y1c - y0, x0c - x0:x1c - x0], dst=sub)

FW_COLS = [(255, 82, 82), (255, 215, 64), (105, 240, 174), (64, 196, 255), (224, 64, 251), (255, 171, 64)]
def sky_show(fr, T, t0, seed=0, every=.55, n=12):
    """a sequence of bursts across the sky starting at t0"""
    rng = np.random.default_rng(seed)
    for i in range(n):
        ts = t0 + i * every + rng.uniform(0, .2); x = rng.uniform(250, W - 250); y = rng.uniform(150, 450)
        burst(fr, T - ts, x, y, FW_COLS[i % 6], seed + i, rng.uniform(170, 260))

def booms(tl, t0, n, every=.55, seed=0, vol=.5):
    rng = np.random.default_rng(seed)
    for i in range(n):
        tl.clip(real('p_boom1' if i % 2 == 0 else 'p_boom2', vol * rng.uniform(.7, 1.0), 1.6), at=t0 + i * every + .1, kind='sfx')

# ---------- room decorations that build up across rounds ----------
def deco_slots(k, n):
    """where each round's things end up in the room (they stay for the rest of the party)"""
    if k == 'balloon': return [(600 + j * 82, 150 + (j % 2) * 55, 150) for j in range(n)]
    if k == 'star': return [(640 + (j % 5) * 165, 330 + (j // 5) * 150 + (j % 2) * 30, 95) for j in range(n)]
    if k == 'candle': return [(640 + j * 90, 540, 72) for j in range(n)]                       # window sill
    if k == 'cupcake': return [(x, 985, 88) for x in (470, 555, 640, 725, 1195, 1280, 1365)][:n]  # front floor
    if k == 'party_hat': return [(x, y, 72) for x, y in ((70, 135), (150, 135), (230, 135), (1765, 150), (1835, 150), (1905, 150))][:n]
    if k == 'gift': return [(x, y, 95) for x, y in ((830, 955), (915, 955), (1000, 955), (1085, 955), (957, 885))][:n]
    if k == 'confetti': return [(x, 990, 80) for x in (300, 385, 760, 1150)][:n]
    if k == 'fireworks': return [(760 + j * 200, 250, 120) for j in range(n)]                   # burst in the window
    if k == 'clock': return [(1490, 300, 110), (470, 330, 110)][:n]
    if k == 'cake2027': return [(1668, 418, 240)]
    return [(1480 + (j % 4) * 70, 600 - (j // 4) * 60, 90) for j in range(n)]

GRID_H = {'cake2027': 300, 'clock': 210, 'fireworks': 220, 'gift': 170, 'confetti': 170, 'party_hat': 160}
def draw_deco(fr, T, done):
    """done: list of round dicts already decorated"""
    for r in done:
        if r['key'] == 'fireworks': continue
        for j, (x, y, h) in enumerate(deco_slots(r['key'], r['n'])):
            spr = item(item_key(r['key'], j), h)
            if r['key'] == 'balloon': blend(fr, spr, x + 6 * math.sin(T * 1.3 + j), y + 10 * math.sin(T * 1.7 + j * 1.3))
            elif r['key'] == 'star': blend(fr, scl(spr, 1 + .12 * math.sin(T * 4 + j * 1.7)), x, y)
            else: blend(fr, spr, x, y)

def grid_pos(j, n):
    cols = 5 if n > 5 else n; rows = (n + cols - 1) // cols; row, col = j // cols, j % cols
    ncol = cols if row < rows - 1 else n - cols * (rows - 1)
    sp = 170 if n > 3 else 260
    return 960 + (col - (ncol - 1) / 2) * sp, 760 + (row - (rows - 1) / 2) * 175

class Round(R.Scene):
    AX, AY = 1640, 720
    def __init__(s, tl, r, i, tot, done, nxt=None):
        super().__init__(tl.t); s.r, s.k, s.i, s.tot, s.done, s.nxt = r, r['key'], i, tot, list(done), nxt; s.bg = farm_bg('party_room')
        s.n = r['n']
        if i == 0:
            tl.clip(real('p_ding', .8), at=tl.t + .1, kind='sfx'); tl.clip(real('p_ding', .7), at=tl.t + .45, kind='sfx'); s.tin = tl.t + .5; tl.wait(.9)
        else: s.tin = tl.t + .05; tl.wait(.3)
        tl.clip(sfx_whoosh(), at=s.tin, vol=.5, kind='sfx')
        s.tarr = tl.clip(V(f"{s.k}_arr"), .3)
        s.tself = s.tarr + .6; tl.clip(real('blink_squeak', .35), at=s.tself, kind='sfx')   # bubble only, no voice
        s.tcnt = tl.clip(V(f"{s.k}_cnt"), .45)
        s.tnums = []; c0 = tl.t
        for j in range(s.n):
            t = c0 + j * 1.0; tl.clip(V(f"n{j + 1}"), at=t); s.tnums.append(t); tl.clip(sfx_pop(), at=t, vol=.6, kind='sfx')
        tl.t = c0 + (s.n - 1) * 1.0 + len(R.VOICE[f"n{s.n}"]) / SR
        tl.wait(.6); s.ttot = tl.clip(V(f"{s.k}_tot"), .6); tl.clip(real('correct_flourish', .4), at=s.ttot, kind='sfx')
        s.tword = tl.clip(V(f"{s.k}_w"), 1.1); tl.clip(real('sparkle', .35), at=s.tword, kind='sfx')
        s.tsay = tl.clip(V(f"{s.k}_say"), 1.3)
        s.tdeco = tl.clip(V(f"{s.k}_deco"), 1.1); s.tfly = s.tdeco + len(R.VOICE[f"{s.k}_deco"]) / SR * .6
        for j in range(0, s.n, 3): tl.clip(sfx_whoosh(seed=j), at=s.tfly + j * .07, vol=.4, kind='sfx')
        tl.clip(real('magic_dust', .4), at=s.tfly + .5, kind='sfx')
        if s.k == 'fireworks': booms(tl, s.tfly + .6, s.n, .07, seed=20, vol=.45)
        if s.k == 'confetti': tl.clip(real('p_horn', .4), at=tl.t + 1.0, kind='sfx')
        s.tact = tl.clip(V(f"{s.k}_act"), .9)
        s.tgood = tl.clip(V(f'good{i % 4}'), .2)
        tl.clip(real(['cheer_applause', 'high_cheer', 'applause_small', 'clap_rhythm'][i % 4], .4, 1.6, .5), at=s.tgood, kind='sfx')
        # open loop: doorbell + the next friend's shadow peeking in (or the clock before midnight)
        s.tknock = tl.t; tl.clip(real('p_ding', .8), at=s.tknock, kind='sfx'); tl.clip(real('p_ding', .7), at=s.tknock + .35, kind='sfx')
        tl.wait(1.5); s.t1 = tl.t
        s.callpose = 'I_' + r['animal'] + '_call' in SPR

    def item_at(s, j, T):
        """position/scale of item j (grid -> decor slot)"""
        gx, gy = grid_pos(j, s.n); dx, dy, dh = deco_slots(s.k, s.n)[j]
        tf = s.tfly + j * .07
        gh = GRID_H.get(s.k, 150)
        if T < tf: return gx, gy, gh, pop(T, s.tnums[j], .3)
        u = ease((T - tf) / .7); x = gx + (dx - gx) * u; y = gy + (dy - gy) * u - 160 * math.sin(math.pi * u); h = gh + (dh - gh) * u
        return x, y, h, 1.0

    def draw(s, fr, t):
        T = t + s.t0; fr[:] = s.bg
        draw_deco(fr, T, s.done)
        # items
        for j in range(s.n):
            if T < s.tnums[j]: continue
            if s.k == 'fireworks' and T >= s.tfly + j * .07 + .7:
                dx, dy, _ = deco_slots(s.k, s.n)[j]; burst(fr, T - (s.tfly + j * .07 + .7), dx, dy, FW_COLS[j * 2], 40 + j, 200); continue
            x, y, h, sc = s.item_at(j, T)
            spr = item(item_key(s.k, j), h)
            if T < s.tfly and s.ttot <= T: spr = scl(spr, 1 + .06 * math.sin(T * 8 + j))
            if s.k == 'balloon' and T >= s.tfly + 1: y += 10 * math.sin(T * 1.7 + j * 1.3)
            blend(fr, scl(spr, sc) if sc < .999 else spr, x, y)
        # animal friend
        k = s.r['animal']
        if T >= s.tin:
            u = back((T - s.tin) / .8); ax = 2250 + (s.AX - 2250) * min(u, 1.08)
            if T >= s.tknock - .2: ax = s.AX - 480 * ease((T - s.tknock + .2) / .5)
            call = (s.tself <= T < s.tself + 1.8) or (s.tact <= T < s.tact + 2.2)
            key = k + '_call' if call and s.callpose else k
            hop = abs(math.sin((T - s.tin) * 7)) * 40 * max(0, 1 - (T - s.tin) / .9)
            if s.tact <= T < s.tact + 2.2: hop = abs(math.sin(T * 6)) * 35
            spr, off = alive(item(key, 470), T, amp=.03); blend(fr, spr, ax, s.AY + off - hop)
            if s.tself <= T < s.tcnt - .1:
                bs = speech_bubble(s.r['self'].replace(' for the party', '').replace(' for everyone', ''), NUMCOL[(s.i * 3 + 9) % 10])
                blend(fr, scl(bs, pop(T, s.tself, .3)), ax - bs.shape[1] * .3, 335 + 6 * math.sin(T * 5))
        # big number while counting
        cur = max([j for j, x in enumerate(s.tnums) if T >= x], default=-1)
        if cur >= 0 and T < s.ttot:
            sc = pop(T, s.tnums[cur], .3); blend(fr, scl(R.circle_spr(80, NUMCOL[cur], str(cur + 1)), sc), 960, 290)
        if s.ttot <= T < s.tword:
            sc = pop(T, s.ttot, .35); blend(fr, scl(fword_spr(f"{s.n} {s.r['word']}!", 130, s.i + 1), sc), 960, 300)
        # word in a frame, then it shrinks to a corner tag
        if s.tword <= T < s.tfly + .6:     # word in one of the user's frames; flies up and fades when decorating
            ts = pop(T, s.tword); cy = 272; al = 1.0
            if s.tsay <= T < s.tdeco: ts *= 1 + .04 * math.sin(T * 9)
            if T >= s.tfly: u = ease((T - s.tfly) / .6); cy -= 260 * u; al = 1 - u
            party_frame(fr, PFRAMES[s.i % len(PFRAMES)], s.r['word'], item_key(s.k, 3), s.i, 960, cy, 820, ts, al)
        # pills
        if s.tcnt <= T < s.tnums[0] - .05: blend(fr, pillc("Let's count!", (46, 125, 50), 66), 960, 330)
        if s.tsay <= T < s.tdeco: blend(fr, pill_spr('Say it with me!', 52, bg=(102, 187, 106, 245), fg=(255, 255, 255), pad=(30, 14)), 960, 1042)
        if s.tact <= T < s.tgood: blend(fr, pillc(s.r['act_pill'], (46, 125, 50), 56), 960, 1042)
        if s.tgood <= T: blend(fr, pillc(['Great job!', 'Awesome!', 'Well done!', 'Super!'][s.i % 4], (200, 40, 40), 56), 960, 1042)
        # act visuals
        if s.tact <= T < s.tgood:
            e = T - s.tact
            if s.k == 'balloon':
                g = min(1, e / 1.6); blend(fr, item('balloon_c3', 120 + 300 * g), 640, 560 - 60 * g + 8 * math.sin(T * 5))
            elif s.k == 'star':
                for j in range(6):
                    ph = (e * .8 + j / 6) % 1; blend(fr, scl(item('star', 70), .5 + ph), 520 + j * 170, 600 - 120 * math.sin(j + e * 2), 1 - ph)
            elif s.k == 'confetti':
                confetti(fr, e, 300 + s.i, 960, 90)
            elif s.k == 'fireworks':
                for j in range(3): burst(fr, (e - j * .6) % 1.8, 700 + j * 260, 260 + 40 * (j % 2), FW_COLS[(j + 2) % 6], 70 + j, 190)
            else:     # the thing itself does the action in the middle of the room
                sp = item(item_key(s.k, 0), 230); amp = {'gift': 14, 'clock': 10, 'party_hat': 8}.get(s.k, 5)
                blend(fr, rot(sp, amp * math.sin(T * (14 if s.k == 'gift' else 6)), pivot_top=False), 960, 640 - abs(math.sin(T * 5)) * 30)
        # Lulo
        if T < s.tarr: lk = 'peek'
        elif T < s.tself: lk = 'wow'
        elif T < s.tcnt: lk = 'laugh'
        elif T < s.ttot: lk = 'excited'
        elif T < s.tword: lk = 'wow'
        elif T < s.tdeco: lk = 'cheer'
        elif T < s.tact: lk = 'party'
        elif T < s.tgood: lk = 'excited'
        else: lk = 'thumbs_up'
        lx = 260 + (22 * math.sin(T * 12) if s.tact <= T < s.tgood else 0)
        lulo_draw(fr, t, lk, lx, 700, 440)
        confetti(fr, T - s.ttot, 30 + s.i, 960, 50); confetti(fr, T - s.tgood, 60 + s.i, 960, 70)
        sunburst(fr, T - s.ttot, 960, 280)
        if T >= s.tknock:      # who's next?
            u = ease((T - s.tknock) / .5); wig = 8 * math.sin(T * 7)
            if s.nxt: blend(fr, silhouette(item(s.nxt, 420)), 2000 - 240 * u, 700 + wig)
            else: blend(fr, rot(sprite('I_clock', 280), 6 * math.sin(T * 8), pivot_top=False), 2080 - 380 * u, 560)
            blend(fr, text_spr('?', 150, color=(255, 152, 0), sw=12), 1640, 330 + 10 * math.sin(T * 3), u)
        blend(fr, pill_spr(f'Countdown: {s.n}', 44, bg=(255, 241, 118, 245), fg=(170, 30, 30)), 190, 62)

class ColdOpen(R.Scene):
    """frame 1 = thumbnail-like: night city, fireworks, Happy New Year 2027 banner"""
    def __init__(s, tl):
        super().__init__(tl.t); s.bg = farm_bg('night_city')
        booms(tl, tl.t, 6, .7, seed=3, vol=.45); tl.clip(real('p_horn', .4), at=tl.t + .3, kind='sfx')
        s.l0 = tl.clip(V('cold0'), .4); s.l1 = tl.clip(V('tease'), .5); tl.clip(sfx_tick(), at=s.l1, vol=.6, kind='sfx'); tl.wait(.3); s.t1 = tl.t
    def draw(s, fr, t):
        T = t + s.t0; fr[:] = s.bg
        burst(fr, t + .7, 360, 230, FW_COLS[1], 1, 240); burst(fr, t + .4, 1600, 260, FW_COLS[4], 2, 250)
        sky_show(fr, T, s.t0 + .1, seed=3, every=.7, n=12)
        blend(fr, rot(sprite('I_banner2027', 560), 3 * math.sin(T * 2), pivot_top=False), 960, 380 + 8 * math.sin(T * 2.4))
        if T >= s.l1:      # sneak peek of the midnight countdown
            u = back((T - s.l1) / .4); blend(fr, scl(sprite('I_clock', 260), u), 1720, 230)
            blend(fr, scl(R.circle_spr(60, NUMCOL[9], '10'), u), 1820, 340)
        for j, k in enumerate(('monkey', 'owl')):
            spr, off = alive(item(k, 300), T + j, amp=.04, speed=3); blend(fr, spr, 1480 + j * 260, 820 + off - abs(math.sin(T * 4 + j)) * 25)
        lulo_draw(fr, t, 'party', 300, 720, 470)
        confetti(fr, t - .6, 5, 960, 60)
        blend(fr, pillc('Countdown 10 to 1!', (200, 40, 40), 70), 900, 985)

class Midnight(R.Scene):
    """the decorated room, then outside: count down 10 -> 1 and Happy New Year"""
    def __init__(s, tl, done, friends):
        super().__init__(tl.t); s.room = farm_bg('party_room'); s.city = farm_bg('night_city'); s.done = done; s.friends = friends
        tl.clip(real('magic_dust', .4), at=tl.t, kind='sfx')
        s.m0 = tl.clip(V('mid0'), .4); tl.wait(.6)
        s.tout = tl.t; tl.clip(sfx_whoosh(), at=s.tout, vol=.6, kind='sfx')
        s.m1 = tl.clip(V('mid1'), .5); tl.clip(real('p_clock', .45, 4.0), at=s.m1, kind='sfx')
        s.tc = []; c0 = tl.t + .3
        for j in range(10, 0, -1):
            t = c0 + (10 - j) * 1.0; tl.clip(V(f'n{j}'), at=t); s.tc.append(t); tl.clip(sfx_tick(), at=t, vol=.7, kind='sfx')
        tl.t = c0 + 10.0
        s.thny = tl.clip(V('hny'), .5)
        tl.clip(real('p_horn', .6), at=s.thny, kind='sfx'); tl.clip(real('cheer_applause', .55, 4.0, .8), at=s.thny + .1, kind='sfx')
        booms(tl, s.thny - .05, 10, .5, seed=9, vol=.55)
        tl.wait(3.0); s.tend = tl.clip(V('end0'), 0); tl.clip(real('kids_woah', .35, 1.5, .4), at=s.tend + 2.4, kind='sfx'); tl.wait(1.8); s.t1 = tl.t
    def draw(s, fr, t):
        T = t + s.t0
        if T < s.tout:
            fr[:] = s.room; draw_deco(fr, T, s.done)
            lulo_draw(fr, t, 'wow', 960, 700, 480)
            for j in range(6):
                ph = (T * .5 + j / 6) % 1; blend(fr, R.circle_spr(10, (255, 241, 118)), 300 + j * 260, 200 + 300 * ph, 1 - ph)
            return
        fr[:] = s.city
        if T < s.thny:
            # clock + giant countdown number
            sh = 4 * math.sin(T * 40) if s.tc and T >= s.tc[-3] else 0
            blend(fr, rot(sprite('I_clock', 520), sh, pivot_top=False), 680, 450)
            cur = max([j for j, x in enumerate(s.tc) if T >= x], default=-1)
            if cur >= 0:
                num = 10 - cur; sc = pop(T, s.tc[cur], .3) * (1.15 if num <= 3 else 1.0)
                blend(fr, scl(R.circle_spr(190, NUMCOL[num - 1], str(num)), sc), 1340, 470)
                for j in range(cur + 1): blend(fr, R.circle_spr(22, NUMCOL[9 - j], str(10 - j)), 610 + j * 70, 990)
            else: blend(fr, pillc("Let's count down!", (200, 40, 40), 70), 1340, 470)
            lulo_draw(fr, t, 'excited' if cur >= 0 else 'cheer', 200, 760, 380)
        else:
            e = T - s.thny
            sky_show(fr, T, s.thny - .05, seed=9, every=.5, n=14)
            sc = back(e / .45); blend(fr, scl(rot(sprite('I_banner2027', 520), 3 * math.sin(T * 3), pivot_top=False), sc), 960, 290)
            for j, k in enumerate(s.friends):
                xs = [380, 1540, 160, 1760] if len(s.friends) <= 4 else [150, 400, 640, 1280, 1520, 1770]
                hh = 300 if len(s.friends) <= 4 else 260
                spr, off = alive(item(k, hh), T + j, amp=.04, speed=3); blend(fr, spr, xs[j % len(xs)], 860 + off - abs(math.sin(T * 5 + j)) * 50)
            lulo_draw(fr, t, 'party', 960, 850, 380)
            confetti(fr, e - .1, 91, 960, 90); confetti(fr, e - 1.6, 92, 500, 60); confetti(fr, e - 2.4, 93, 1400, 60)
            zoom_punch(fr, e, .05)
            if T >= s.tend: blend(fr, pillc('See you next time!', (46, 125, 50), 64), 960, 990)

def build(T):
    rounds = T.ROUNDS
    if os.environ.get('PARTY_DEMO'): rounds = rounds[:int(os.environ['PARTY_DEMO'])]
    for vd in ('voice_party', 'voice_peek'):
        for f in os.listdir(vd):
            if f.endswith('.wav') and f[:-4] not in R.VOICE: R.VOICE[f[:-4]] = sf.read(f'{vd}/{f}')[0].astype(np.float32)
    for f in os.listdir(f'{ROOT}/assets/wild_hd'): SPR['I_' + f[:-4]] = load_rgba(f'{ROOT}/assets/wild_hd/{f}')
    SPR['I_monkey'] = SPR['I_monkey_call']
    for f in os.listdir(f'{ROOT}/assets/party_hd'): SPR['I_' + f[:-4]] = load_rgba(f'{ROOT}/assets/party_hd/{f}')
    for j, dh in enumerate(BALLOON_HUES): SPR[f'I_balloon_c{j}'] = hue_shift(SPR['I_balloon'], dh)
    for kf in FRAME_ORDER: SPR['FR_' + kf] = load_rgba(f'{ROOT}/assets/frames/{kf}.png')
    for d_ in ('lulo', 'lulo2'):
        for f in os.listdir(f'{ROOT}/assets/{d_}'): SPR['L_' + f[:-4]] = load_rgba(f'{ROOT}/assets/{d_}/{f}')
    tl = TL(); tl.chapters = [(0, "Lulo's New Year Party!")]
    tl.scenes.append(ColdOpen(tl)); done = []
    for i, r in enumerate(rounds):
        nxt = rounds[i + 1]['animal'] if i + 1 < len(rounds) else None
        tl.chapters.append((tl.t, f"{r['n']} {r['word']}")); tl.scenes.append(Round(tl, r, i, len(rounds), done, nxt)); done.append(r)
    tl.chapters.append((tl.t, 'Countdown 10 to 1!')); tl.scenes.append(Midnight(tl, done, [r['animal'] for r in rounds][:6]))
    return tl

class _M: DAY = 30; MUSIC = 'party'; MUSIC_VOL = 0.38
if __name__ == '__main__':
    T = importlib.import_module(sys.argv[1]); out = sys.argv[2]; tl = build(T); R.CUR_T = _M
    print('duration', round(tl.t, 1)); [print(f'{int(c)//60}:{int(c)%60:02d} {nm}') for c, nm in tl.chapters]
    if len(sys.argv) > 3 and sys.argv[3] == '--preview':
        R.render(tl, out, [float(x) for x in sys.argv[4].split(',')])
    else:
        R.mix(tl, out + '.wav', 30); R.render(tl, out)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', out + '.video.mp4', '-i', out + '.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out + '_1080p.mp4'], check=True)
        print('done')

# ---------- newest label styles (2026-12-29): use these everywhere, never plain white pills ----------
import functools as _ft
@_ft.lru_cache(maxsize=256)
def call_bubble(txt, col=(255, 112, 67), size=92, seed=0, tail='left'):
    """animal / vehicle sound: speech bubble frame with big colourful letters"""
    b = speech_bubble(txt, col, size, tail).copy(); f = fword_spr(txt, 200, seed); tw = b.shape[1] - 40 - 92; k = min(tw * 1.10, b.shape[1] - 80) / f.shape[1]; f = cv2.resize(f, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    bh = b.shape[0] - 46 - 40; y0, x0 = 10, 14; cv2.rectangle(b, (x0 + 36, y0 + 22), (x0 + b.shape[1] - 40 - 36, y0 + bh - 22), (246, 253, 255, 255), -1)
    if f.shape[0] > bh * .82: z = bh * .82 / f.shape[0]; f = cv2.resize(f, None, fx=z, fy=z, interpolation=cv2.INTER_AREA)
    y = int(y0 + bh / 2 - f.shape[0] / 2); x = int(x0 + (b.shape[1] - 40) / 2 - f.shape[1] / 2); a = f[..., 3:] / 255.; r = b[y:y + f.shape[0], x:x + f.shape[1]]; r[..., :3] = (r[..., :3] * (1 - a) + f[..., :3] * a).astype(np.uint8); return b
@_ft.lru_cache(maxsize=256)
def badge(txt, col=(46, 125, 50), size=56, icon=None):
    """sentence / counter label: cream inside, thick colour border, white rim, soft shadow, optional picture on the left"""
    S = 2; f = font(size * S); b = f.getbbox(txt); tw, th = b[2] - b[0], int(size * S * .95); ic = None; iw = 0
    if icon: s = SPR[icon]; k = min(size * S * 1.45 / s.shape[0], size * S * 1.9 / s.shape[1]); ic = cv2.resize(s, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); iw = ic.shape[1] + int(size * .35 * S)
    px, py, bw = int(size * .7 * S), int(size * .36 * S), int(max(5, size * .13) * S); w, h = tw + iw + 2 * px, th + 2 * py; m = 14 * S; rr = h // 2
    im = Image.new('RGBA', (w + 2 * m, h + 2 * m), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([m, m + 7 * S, m + w, m + h + 7 * S], rr, fill=(40, 25, 20, 110)); im = im.filter(ImageFilter.GaussianBlur(4 * S)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([m - 4 * S, m - 4 * S, m + w + 4 * S, m + h + 4 * S], rr + 4 * S, fill=(255, 255, 255)); d.rounded_rectangle([m, m, m + w, m + h], rr, fill=col); d.rounded_rectangle([m + bw, m + bw, m + w - bw, m + h - bw], rr - bw, fill=(255, 253, 240))
    d.text((m + px + iw + tw / 2, m + h / 2), txt, font=f, fill=col, anchor='mm'); o = pil2rgba(im).copy()
    if ic is not None:
        y, x = int(m + h / 2 - ic.shape[0] / 2), m + px; a = ic[..., 3:] / 255.; r = o[y:y + ic.shape[0], x:x + ic.shape[1]]; r[..., :3] = (r[..., :3] * (1 - a) + ic[..., :3] * a).astype(np.uint8)
    return cv2.resize(o, None, fx=1 / S, fy=1 / S, interpolation=cv2.INTER_AREA)
