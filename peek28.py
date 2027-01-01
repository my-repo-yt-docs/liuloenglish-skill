"""Lulo's Party (peekaboo, 28 friends) fully in 3D. python3 peek28.py topics.lulo_party_full out/x jobs|prev"""
import animal_party as AP, json
from animal_party import *
import moon as M3
KEY = {}; TOPIC = [None]
def env_of(s):
    n = int((s.t1 - s.t0 + .5) * 30); e = np.zeros(n)
    for l in list(s.L) + getattr(s, 'xl', []):
        a = R.VOICE.get(KEY.get((l[2], l[3])))
        if l[2] != 'k' or a is None: continue
        for i in range(int(len(a) / SR * 30)):
            j = int((l[0] - s.t0) * 30) + i
            if 0 <= j < n: e[j] = float(np.sqrt(np.mean(a[int(i * SR / 30):int((i + 1) * SR / 30)] ** 2)))
    m = np.percentile(e[e > .01], 85) if (e > .01).any() else 1; e = np.convolve(np.clip(e / m, 0, 1), [.25, .5, .25], 'same'); return [round(float(x), 2) for x in e]
JOBS = []
def job(kind, args, dur, name, env=None, p3=1): JOBS.append(dict(kind=kind, args=args, dur=round(dur + .3, 2), out=TOPIC[0].DIR3[6:] + name + '.mp4', env=env, p3=p3)); return Clip3D(TOPIC[0].DIR3 + name + '.mp4')
class L3:                                    # Lulo = 'k' (bubble over him), narrator = 'a' (badge at the bottom)
    l3 = 1; host = 'k'; bdy = 0
    def clip(s, fr, T): im, p = s.c.at(T - s.t0); fr[:] = im; return p
def fr3(fr, r, i, T, a, b):
    if a <= T < b + .3: M3.L3 = 1; ks = ['wood_sign', 'chalkboard', 'notebook_pencil', 'tv_red', 'cloud_sky', 'sticky_pink', 'book_open']; f = M3.F3D[ks[i % 7]].shape; M3.word_frame(fr, ks[i % 7], r['word'], i, CX, 150, min(650, 375 * f[1] / f[0]), pop(T, a), 1 if T < b else 1 - (T - b) / .3)
CX = 1190
class Friend3(L3, Friend):
    def __init__(s, tl, r, i, n):
        super().__init__(tl, r, i, n); d = lambda x: round(min(x, s.t1 + 99) - s.t0, 3); g = s.game; call = [[d(s.th), d(min(s.th + s.sd, s.tb))], [d(s.tc2), d(s.tc2 + s.sd)]] + ([[d(s.tcall3), d(s.tcall3 + 1.6)]] if g == 'act' else [])
        seq = [[0, 'look'], [d(s.th), 'look'], [d(s.tn[0]), 'excited']] if s.fast != 1 else [[0, 'look']]
        if s.fast != 1: seq[1][1] = 'thinking'; seq.insert(2, [d(s.tg), 'happy'])
        seq += [[d(s.tb), 'surprised'], [d(s.thl), ('love', 'wave', 'happy')[i % 3]], [d(s.ts), 'idle'], [d(s.trp), 'happy' if i % 2 else 'proud']]
        if g == 'feed': seq += [[d(s.thu), 'worry'], [d(s.tw), 'give'], [d(s.twx), 'oops'], [d(s.tno), 'thinking' if i % 2 else 'idle'], [d(s.tri), 'give'], [d(s.tea), 'excited'], [d(s.ty) + 1.2, 'love']]
        elif g == 'act': mv = r['move']; f = 'fly' if r['key'] == 'owl' else 'roar' if mv == 'shake' or r['key'] == 'hippo' else mv; seq += [[d(s.thu), 'idle'], [d(s.tact), f], [d(s.tcall3), f], [d(s.tact2), f], [d(s.ty), 'excited']]
        else: seq += [[d(s.thu), 'idle'], [d(s.tbig), 'roar'], [d(s.tsoft), 'whisper'], [d(s.ty), 'happy']]
        seq += [[d(s.tco), 'wave']]; seq = sorted({x[0]: x for x in seq}.values()); tk = lambda x: d(x) if x < 1e8 else 9999
        E3 = dict(bg=r['bg'], spot=r['spot'], key=r['key'], call=os.path.exists(f"three/tex_party/{r['key']}_call.png"), i=i, seq=seq, calls=call, rus=[d(x) for x in s.rus], ta=d(s.ta), tg=d(s.tg), tb=d(s.tb), thl=d(s.thl), ts=d(s.ts), thu=tk(s.thu), tw=tk(s.tw), twx=tk(s.twx), tri=tk(s.tri), tea=tk(s.tea), ty=d(s.ty), tact=tk(s.tact), ad=round(s.ad, 3), tbig=tk(s.tbig), tsoft=tk(s.tsoft), tco=d(s.tco), move=r.get('move'), food=r['food'], wrong=r['wrong'], mouth=r['mouth'])
        s.c = job('friend3', [E3], s.t1 - s.t0, f"f{i:02d}_{r['key']}", env_of(s))
    def draw(s, fr, t):
        T = t + s.t0; p = s.clip(fr, T); r = s.r; calling = (s.tact < INF and s.tcall3 <= T < s.tcall3 + 1.6) or s.tc2 <= T < s.tc2 + s.sd or s.th <= T < min(s.th + s.sd, s.tb)
        if calling: t0 = s.tcall3 if s.tact < INF and T >= s.tcall3 else s.tc2 if T >= s.tc2 else s.th; b = call_bubble(r['call'], NUMCOL[(s.i * 4) % 10], min(120, 1050 // len(r['call'])), s.i); blend(fr, rot(scl(b, back(min(1, (T - t0) / .3)) * (1 + .04 * math.sin(T * 14))), 3 * math.sin(T * 10), pivot_top=False), min(CX + (430 if s.game == 'act' and T >= s.thu else 330), W - 25 - b.shape[1] / 2), 345 if s.game == 'act' and T >= s.thu else 235)       # below the purple 'Run like a...' badge
        cur = max([j for j, x in enumerate(s.tn) if T >= x], default=-1)
        if cur >= 0 and T < s.tb and s.fast != 1: blend(fr, scl(R.circle_spr(92, NUMCOL[cur * 3], str(cur + 1)), pop(T, s.tn[cur], .3)), CX, 165)
        if s.tb <= T < s.tb + 1.1: blend(fr, scl(fword_spr('PEEKABOO!', 150, 2), back(min(1, (T - s.tb) / .3))), CX - 60, 150)
        fr3(fr, r, s.i, T, s.ts, s.thu)
        if s.game == 'act' and s.thu <= T < s.ty + 1: blend(fr, scl(badge(r['pill'], (123, 31, 162), 66), pop(T, s.thu, .3)), CX, 110)
        if s.game == 'loud':
            if s.thu <= T < s.tsoft: blend(fr, scl(badge('Say it LOUD!', (211, 47, 47), 66), pop(T, s.thu, .3)), CX, 85)
            if s.tbig <= T < s.tsoft: blend(fr, scl(fword_spr(r['word'].upper() + '!', 160, s.i), pop(T, s.tbig, .25) * (1 + .04 * math.sin(T * 30))), CX, 245)
            if s.tsoft <= T < s.ty: blend(fr, scl(badge('Shh... whisper!', (92, 107, 192), 60), pop(T, s.tsoft, .3)), CX, 85)
            if s.tlow <= T < s.ty: blend(fr, fword_spr(r['word'].lower(), 80, s.i), CX, 230)
        if s.tno <= T < s.ty + 1.3: blend(fr, scl(badge(f"The {r['word'].lower()} eats {r['eats']}!", (46, 125, 50), 62, 'F_' + r['food']), pop(T, s.tno, .3)), CX, 110)
        blend(fr, scl(badge(f'Friends {s.i + (T >= s.tco)}/{s.n}', (230, 81, 0), 44), 1 + .18 * max(0, 1 - abs(T - s.tco - .25) / .25)), 200, 72); (s.who(T) and s.who(T)[2] == 'a' and s.tno <= T < s.tri) or bub3(s, fr, T, p)     # the green card on top already shows this line
class Walk3(L3, AP.Walk):
    def __init__(s, tl, ks, bg, ln, i): super().__init__(tl, ks, bg, ln); s.c = job('march', [dict(bg=bg, ks=s.ks[:4], n=i, d=round(s.d, 2))], s.d, f'w{i:02d}', env_of(s))
    def draw(s, fr, t): p = s.clip(fr, t + s.t0); bub3(s, fr, t + s.t0, p)
class Ride3(L3, AP.Walk):
    def __init__(s, tl, ks, bg, ln, i, q):
        super().__init__(tl, ks, bg, ln); kind = ('train', 'balloon', 'boat')[q % 3]; new = ks[::-1][:4]; s.c = job(kind, [new, q % 4] + ([False] if kind == 'train' else []), s.d, f'w{i:02d}', env_of(s))
        if kind == 'train': tl.clip(LI.level(LVE.chug(18), .05), at=s.t0 + .1, kind='sfx'); tl.clip(LI.level(LVE.whistle(.6), .10), at=s.t0 + .1, kind='sfx')
        elif kind == 'boat': tl.clip(real('splash', .35), at=s.t0 + .1, kind='sfx')
    draw = Walk3.draw
class Roll3(L3, AP.Roll):
    def __init__(s, tl, rs, bg, ln): super().__init__(tl, rs, bg, ln); s.xl = [(x, x + 1, 'k', r['lines']['rep']) for x, r in zip(s.ts, rs)]; s.c = job('roll3', [dict(bg=bg, ks=[r['key'] for r in rs], t=[round(x - s.t0, 3) for x in s.ts], end=round(s.tg - s.t0, 3))], s.t1 - s.t0, ln[0], env_of(s))
    def draw(s, fr, t):
        T = t + s.t0; p = s.clip(fr, T); C7 = [(211, 47, 47), (46, 125, 50), (57, 73, 171), (230, 81, 0), (0, 121, 107), (25, 118, 210), (173, 20, 87)]
        for j, r in enumerate(s.rs):
            if T >= s.ts[j]: x, y = p[2 + j]; blend(fr, scl(badge(r['word'], C7[j], 46), pop(T, s.ts[j], .3)), x * W, y * H)
        if T < s.ts[0]: blend(fr, scl(fword_spr('HELLO, FRIENDS!', 125, 4), pop(T, s.t0 + .1, .3)), 1180, 170)
        bub3(s, fr, T, p)
class End3(L3, AP.BigEnd):
    def __init__(s, tl, T):
        super().__init__(tl, T); d = lambda x: round(x - s.t0, 3); s.c = job('crowd', [dict(ks=s.ks, on=[[d(a), s.ks.index(k)] for a, k in s.sn], t1=d(s.dance), bye=d(s.t[-1]), cf=[d(x) for x in (s.t0 + .2, s.td, s.dance, s.t[-1])])], s.t1 - s.t0, 'crowd', env_of(s)); s.c2 = job('carousel', [s.ks], s.dn, 'carousel')
    def draw(s, fr, t):
        T = t + s.t0; u = T - s.dance; p = None
        if 0 <= u < s.dn - .02: im, _ = s.c2.at(u); fr[:] = im
        else: p = s.clip(fr, T)
        blend(fr, scl(fword_spr('PARTY TIME!' if T < s.t[-1] else 'BYE-BYE!', 125, 3), 1 + .03 * math.sin(T * 13)), 960, 110); p and bub3(s, fr, T, p)
class Tease3(L3, AS):
    """0-3 s: the party itself + the goal"""
    def __init__(s, tl, T, ks):
        super().__init__(tl); tl.clip(real('p_horn', .35), at=.02, kind='sfx'); tl.clip(real('high_cheer', .4, 2.5, .5), at=.05, kind='sfx'); tl.t = .3; s.line(*T.TEASE, 0, False); tl.t = max(tl.t + .15, 3.0); s.t1 = tl.t; s.c = job('carousel', [ks, .82], s.t1 - s.t0, 'tease', env_of(s))
    def draw(s, fr, t): s.clip(fr, t + s.t0); blend(fr, scl(fword_spr("LULO'S PARTY!", 135, 3), min(1, .8 + t) * (1 + .02 * math.sin(t * 13))), 960, 120); blend(fr, scl(badge('Find 28 friends!', (211, 47, 47), 72), pop(t, .7, .3)), 1560, 985)
def voices3(T):
    AP.voices(T, T.VDIR)
    for k, r, x in [*T.END, T.TEASE, *T.GOOD, *T.WALKS.values(), *[(k, 'k', x) for k, x in T.ROLL.values()]]: KEY[(r, x)] = k
    kd = 'do big low guess hello rep rep2 hungry yum wrong right come'.split()
    for r in T.ROUNDS:
        for a, x in r['lines'].items(): KEY[('k' if a in kd else 'a', x)] = f"{r['key']}_{a}"
def build(T, demo=None):
    os.environ['EGG_DEMO'] = '1'; TOPIC[0] = T; E.build(importlib.import_module('topics.egg_story')); voices3(T); [SPR.__setitem__('F_' + f[:-4], load_rgba('assets/food_hd/' + f)) for f in os.listdir('assets/food_hd') if f.endswith('.png')]; SPR['I_blank'] = np.zeros((40, 2, 4), np.uint8); os.makedirs(T.DIR3, exist_ok=True)
    AP.farm_bg = lambda *a: None; T_GOOD[:] = [x[2] for x in T.GOOD]; E._M.MUSIC = T.MUSIC; E._M.MUSIC_VOL = T.MUSIC_VOL; JOBS.clear(); tl = TL(); n = len(T.ROUNDS); ks = [r['key'] for r in T.ROUNDS]; tl.scenes.append(Tease3(tl, T, ks)); tl.chapters = [(0, "Lulo's Party")]; cyc = ['rainbow', 'forest', 'meadow', 'beach', 'fence', 'jungle', 'farm']; last = 'rainbow'; c = q3 = 0
    for i, r in enumerate(T.ROUNDS):
        if demo is not None and i not in demo: continue
        if i:
            while cyc[c % 7] in (last, r['bg']): c += 1
            b = cyc[c % 7]; c += 1
            if i in T.ROLL: tl.chapters.append((tl.t, 'Hello, friends!')); tl.scenes.append(Roll3(tl, T.ROUNDS[i - 7:i], {7: 'beach', 14: 'fence', 21: 'rainbow'}[i], T.ROLL[i]))
            elif i % 2: tl.scenes.append(Ride3(tl, ks[:i], b, T.WALKS[i], i, q3)); q3 += 1
            else: tl.scenes.append(Walk3(tl, ks[:i], b, T.WALKS[i], i))
        tl.chapters.append((tl.t, r['word'])); tl.scenes.append(Friend3(tl, r, i, n)); last = r['bg']
    if demo is None: tl.chapters.append((tl.t, 'Party time!')); tl.scenes.append(End3(tl, T))
    return tl
if __name__ == '__main__':
    T = importlib.import_module(sys.argv[1]); dm = [int(x) for x in os.environ['DEMO'].split(',')] if 'DEMO' in os.environ else None; tl = build(T, dm); h = int(os.environ.get('H3', 1440)); print('duration', round(tl.t, 1), len(JOBS))
    if sys.argv[3] == 'jobs': json.dump(dict(tex='tex_party', w=h * 16 // 9, h=h, jobs=JOBS), open(os.environ['JOBS'], 'w'))
