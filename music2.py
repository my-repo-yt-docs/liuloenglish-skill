"""Original background tracks for the Lulo vehicles video (code-made, no samples). road_music = whistling road trip; zoom_music = bouncy synth-pop."""
import numpy as np, sys
SR = 24000
try:
    import lib_audio; SR = lib_audio.SR
except Exception: pass
from scipy.signal import butter, lfilter
nf = lambda s: 261.63 * 2 ** (s / 12)
def T_(d): return np.arange(int(d * SR)) / SR
def lp(x, f, o=2): b, a = butter(o, f / (SR / 2)); return lfilter(b, a, x)
def hp(x, f, o=2): b, a = butter(o, f / (SR / 2), 'high'); return lfilter(b, a, x)
rng = np.random.default_rng(5)
def whistle(f, d):
    t = T_(d + .06); v = 1 + .006 * np.sin(2*np.pi*5.5*t) * np.clip((t - .12) / .15, 0, 1); g = 1 - .06 * np.exp(-t * 45)
    ph = 2*np.pi*np.cumsum(f * v * g) / SR; e = np.clip(t / .025, 0, 1) * np.clip((d + .06 - t) / .07, 0, 1)
    return (np.sin(ph) + .10*np.sin(2*ph) + .02 * hp(rng.standard_normal(len(t)), 3000)) * e
def marimba(f, d=.5): t = T_(.5); return (np.sin(2*np.pi*f*t)*np.exp(-t*8) + .35*np.sin(2*np.pi*3.98*f*t)*np.exp(-t*32)) * np.clip(t/.002, 0, 1)
def glock(f, d=.8): t = T_(.8); return (np.sin(2*np.pi*f*t)*np.exp(-t*5) + .3*np.sin(2*np.pi*2.76*f*t)*np.exp(-t*14)) * np.clip(t/.001, 0, 1)
def pluck(f, d=.5):
    n = int(SR / f); m = int(.5 * SR); b = lp(rng.uniform(-1, 1, n), 5000, 1); x = np.zeros(m); x[:n] = b
    a = np.zeros(n + 2); a[0] = 1; a[n] = -.496; a[n + 1] = -.496
    return lfilter([1], a, x) * np.exp(-T_(.5) * 4)
def bass(f, d): t = T_(d); return np.tanh(1.4*(np.sin(2*np.pi*f*t) + .4*np.sin(4*np.pi*f*t) + .15*np.sin(6*np.pi*f*t))) * np.exp(-t*2.5) * np.clip(t/.005, 0, 1) * np.clip((d - t)/.02, 0, 1)
def synth(f, d):
    t = T_(d + .05); s = sum(np.sin(2*np.pi*f*k*t*(1 + dt)) / k for k in (1, 3, 5) for dt in (-.0025, .0025)); return s * .5 * np.exp(-t*4) * np.clip(t/.004, 0, 1) * np.clip((d + .05 - t)/.04, 0, 1)
def kick(): t = T_(.22); return np.sin(2*np.pi*np.cumsum(48 + 110*np.exp(-t*32))/SR) * np.exp(-t*13)
def snap(): t = T_(.12); return hp(rng.standard_normal(len(t)), 1400) * (np.exp(-t*55) + .5*np.exp(-np.abs(t - .012)*300)) * .4
def hat(k=90): t = T_(.07); return hp(rng.standard_normal(len(t)), 7000) * np.exp(-t*k) * .3
def compose(dur, bpm, sections, order, swing, kit):
    n = int(dur * SR) + 2 * SR; dry = np.zeros(n); wet = np.zeros(n); beat = 60 / bpm
    cache = {}
    def tm(b): i = int(b * 2 + 1e-6); fr = b * 2 - i; base = i // 2 * beat; return base + (beat * swing + fr * beat * (1 - swing) if i % 2 else fr * beat * swing)
    def add(key, mk, b, g, w=.0):
        if key not in cache: cache[key] = mk()
        s = cache[key]; i = int(tm(b) * SR)
        if i < n: j = min(n, i + len(s)); dry[i:j] += s[:j - i] * g; wet[i:j] += s[:j - i] * g * w
    B = 0; k = 0
    while B * beat < dur:
        S = sections[order[k % len(order)]]; k += 1; kit(add, S, B, beat); B += len(S['ch']) * 4
    r = wet
    for d, g in ((.031, .5), (.047, .45), (.071, .4), (.113, .3)): m = int(d * SR); y = np.zeros(n); y[m:] = r[:-m] * g; r = r + y
    x = dry + .5 * lp(r - wet, 5000); x = hp(x[:int(dur * SR)], 35); x /= np.percentile(np.abs(x), 99.7); x = np.tanh(x * 1.15) * .93
    x[:int(.1*SR)] *= np.linspace(0, 1, int(.1*SR)); x[-int(1.5*SR):] *= np.linspace(1, 0, int(1.5*SR)); return x.astype(np.float32)
M = {'': (0, 4, 7), 'm': (0, 3, 7)}
def road_music(dur, bpm=116):
    G, C, D, Em, Am = (-5, ''), (0, ''), (2, ''), (4, 'm'), (-3, 'm')
    A = dict(ch=[G, G, C, G, Em, C, D, D], lead='w', mel=[(7,1),(11,.5),(14,1.5),(11,1), (12,.5),(11,.5),(9,.5),(7,.5),(2,2), (4,1),(7,.5),(12,1.5),(7,1), (11,1),(9,.5),(7,.5),(7,2),
        (11,1),(7,.5),(4,1.5),(7,1), (12,.5),(12,.5),(11,.5),(9,.5),(7,1),(4,1), (9,1),(6,.5),(9,1.5),(12,1), (11,.5),(9,.5),(6,1),(None,2)])
    Bb = dict(ch=[C, D, G, Em, C, D, G, G], lead='g', mel=[(12,.5),(16,.5),(12,.5),(16,.5),(19,1),(16,1), (14,.5),(18,.5),(14,.5),(18,.5),(21,1),(18,1), (19,.5),(14,.5),(11,.5),(14,.5),(19,2), (16,1),(11,1),(None,2),
        (12,.5),(16,.5),(12,.5),(16,.5),(19,1),(16,1), (14,.5),(18,.5),(21,.5),(18,.5),(14,1),(18,1), (19,1),(23,1),(19,1),(14,1), (19,1),(None,3)])
    Q = dict(ch=[Em, C, G, D], lead='', mel=[])
    def kit(add, S, B, beat):
        b = B
        for s, d in S['mel']:
            if s is not None:
                if S['lead'] == 'w': add(('w', s, d), lambda: whistle(nf(s + 12), d * beat), b, .23, .5)
                else: add(('g', s), lambda: glock(nf(s + 12)), b, .26, .5); add(('m', s), lambda: marimba(nf(s)), b, .3, .2)
            b += d
        for i, (r, q) in enumerate(S['ch']):
            for k in range(4):
                z = B + i * 4 + k; f = nf(r - 24 if r - 24 > -28 else r - 12)
                if k in (0, 2): add('k', kick, z, .85); add(('b', r, k), lambda: bass(f * (1 if k == 0 else 1.5 if f < 80 else .75), beat * .85), z, .42)
                else: add('s', snap, z, .75, .3)
                if k == 3: add(('b2', r), lambda: bass(f * 1.122, beat * .4), z + .5, .28)
                for h in (0, .5): add('h%d' % (h > 0), lambda: hat(60 if h else 110), z + h, .5 if h else .28)
                for j, x in enumerate(M[q]):
                    add(('u', r + x), lambda: pluck(nf(r + x)), z + .5 + j * .015, .34, .15)
                    if k % 2: add(('u', r + x), None, z + j * .015, .2)
                if S['lead'] != 'w':
                    add(('m', r + M[q][k % 3] + 12), lambda: marimba(nf(r + M[q][k % 3] + 12)), z + .5, .16, .2)
    return compose(dur, bpm, dict(A=A, B=Bb, Q=Q), 'AABBQAB', .6, kit)
def zoom_music(dur, bpm=128):
    D, A_, Bm, G = (2, ''), (-3, ''), (-1, 'm'), (-5, '')
    H = dict(ch=[D, A_, Bm, G] * 2, mel=[(14,.5),(14,.5),(18,.5),(21,1),(18,.5),(14,1), (13,.5),(13,.5),(16,.5),(21,1),(16,.5),(13,1), (14,.5),(14,.5),(18,.5),(23,1),(21,.5),(18,1), (19,.5),(18,.5),(16,.5),(14,.5),(16,1),(None,1),
        (14,.5),(14,.5),(18,.5),(21,1),(18,.5),(14,1), (13,.5),(13,.5),(16,.5),(21,1),(16,.5),(13,1), (23,.5),(21,.5),(18,.5),(21,.5),(18,1),(14,1), (16,.5),(18,.5),(16,.5),(14,1.5),(None,1)])
    V = dict(ch=[G, A_, D, Bm] * 2, soft=1, mel=[(19,1.5),(18,.5),(16,1),(14,1), (16,1.5),(18,.5),(16,2), (18,1.5),(16,.5),(14,1),(9,1), (11,3),(None,1), (19,1.5),(18,.5),(16,1),(14,1), (16,1),(18,1),(21,2), (18,.5),(21,.5),(18,.5),(16,.5),(14,2), (None,4)])
    Q = dict(ch=[Bm, G, D, A_], mel=[], soft=1)
    def kit(add, S, B, beat):
        b = B; soft = S.get('soft')
        for s, d in S['mel']:
            if s is not None:
                if soft: add(('g', s), lambda: glock(nf(s + 12)), b, .3, .5)
                else: add(('s', s, d), lambda: synth(nf(s), d * beat), b, .32, .4); add(('m', s), lambda: marimba(nf(s + 12)), b, .2, .3)
            b += d
        for i, (r, q) in enumerate(S['ch']):
            f = nf(r - 24)
            for k in range(4):
                z = B + i * 4 + k; add('k', kick, z, .9)
                if k % 2: add('c', snap, z, .85, .3)
                add('o', lambda: hat(45), z + .5, .5); add('h', lambda: hat(130), z + .25, .22); add('h', None, z + .75, .22)
                add(('b', r), lambda: bass(f, beat * .4), z, .38); add(('B', r), lambda: bass(f * 2, beat * .4), z + .5, .34)
                for j, x in enumerate(M[q]): add(('p', r + x), lambda: synth(nf(r + x), beat * .3), z + .5, .10, .3)
                for h in range(2): x = (M[q] + (12,))[(k * 2 + h) % 4]; add(('m', r + x + 12), lambda: marimba(nf(r + x + 12)), z + h / 2, .13, .3)
    return compose(dur, bpm, dict(H=H, V=V, Q=Q), 'HVHQVH', .5, kit)
def clap():
    t = T_(.16); n = rng.standard_normal(len(t)); return lp(hp(n, 900), 6500) * (np.exp(-t * 32) + sum(.8 * np.exp(-np.abs(t - d) * 420) for d in (.0, .011, .022))) * .33
def tamb(): t = T_(.11); return hp(rng.standard_normal(len(t)), 6000) * np.exp(-t * 38) * (.7 + .3 * np.sin(2 * np.pi * 8200 * t)) * .3
def tuba(f, d): t = T_(d); return np.tanh(1.8 * (np.sin(2*np.pi*f*t) + .55*np.sin(4*np.pi*f*t) + .3*np.sin(6*np.pi*f*t))) * np.clip(t/.012, 0, 1) * np.exp(-t*3.2) * np.clip((d - t)/.03, 0, 1)
def toy(f, d):
    t = T_(d + .05); v = f * (1 + .008 * np.sin(2*np.pi*6.5*t) * np.clip(t/.15, 0, 1)); ph = 2*np.pi*np.cumsum(v)/SR; return (np.sin(ph) + .33*np.sin(3*ph) + .16*np.sin(5*ph) + .08*np.sin(7*ph)) * np.clip(t/.012, 0, 1) * np.clip((d + .05 - t)/.05, 0, 1) * (.75 + .25*np.exp(-t*8))
def wood(f=1150): t = T_(.09); return (np.sin(2*np.pi*f*t) + .5*np.sin(2*np.pi*f*1.52*t)) * np.exp(-t*55) * np.clip(t/.001, 0, 1) * .5
def happy_music(dur, bpm=138):
    """fast and cheerful: whistle and toy-organ tune over oom-pah tuba, ukulele, wood block and tambourine (no claps: the user does not want clapping); C major, lifts to D in the last part of the cycle"""
    C, F, G, Am = (0, ''), (5, ''), (-5, ''), (-3, 'm')
    ma = [(7,.5),(7,.5),(12,1),(7,.5),(4,.5),(7,1), (9,.5),(9,.5),(12,1),(9,.5),(5,.5),(9,1), (11,.5),(11,.5),(14,1),(11,.5),(7,.5),(11,1), (12,.5),(14,.5),(16,.5),(14,.5),(12,1),(None,1),
          (7,.5),(7,.5),(12,1),(7,.5),(4,.5),(7,1), (9,.5),(9,.5),(12,1),(14,.5),(16,.5),(17,1), (16,.5),(14,.5),(12,.5),(11,.5),(14,1),(11,1), (12,1.5),(16,.5),(12,1),(None,1)]
    mb = [(16,1),(12,.5),(16,.5),(19,1.5),(16,.5), (17,1),(14,.5),(17,.5),(21,1.5),(17,.5), (16,.5),(19,.5),(16,.5),(12,.5),(14,1),(16,1), (14,3),(None,1),
          (16,1),(12,.5),(16,.5),(19,1.5),(16,.5), (17,.5),(16,.5),(14,.5),(12,.5),(9,1),(12,1), (11,.5),(12,.5),(14,.5),(16,.5),(17,.5),(14,.5),(11,1), (12,2),(None,2)]
    A = dict(ch=[C, F, G, C, C, F, G, C], lead='w', mel=ma, k=0); A2 = dict(A, lead='t'); B = dict(ch=[C, F, C, G, C, F, G, C], lead='g', mel=mb, k=0); D1 = dict(A, k=2); D2 = dict(B, k=2, lead='t'); Q = dict(ch=[Am, F, C, G], lead='', mel=[], k=0, br=1)
    def kit(add, S, B0, beat):
        b = B0; T0 = S['k']
        for s, d in S['mel']:
            if s is not None:
                n = s + T0
                if S['lead'] == 'w': add(('w', n, d), lambda: whistle(nf(n + 12), d * beat * .92), b, .22, .4); add(('m', n), lambda: marimba(nf(n)), b, .26, .15)
                elif S['lead'] == 't': add(('t', n, d), lambda: toy(nf(n), d * beat * .8), b, .17, .35); add(('g', n), lambda: glock(nf(n + 12)), b, .16, .4)
                else: add(('g', n), lambda: glock(nf(n + 12)), b, .3, .45); add(('m', n), lambda: marimba(nf(n)), b, .3, .2)
            b += d
        for i, (r, q) in enumerate(S['ch']):
            r += T0; lo = nf(r - 24 if r > -3 else r - 12)
            for k in range(4):
                z = B0 + i * 4 + k; br = S.get('br')
                if not br or k in (0, 2): add('k', kick, z, .8)
                if k % 2 == 0: add(('b', r, k), lambda: tuba(lo * (1 if k == 0 else .75 if lo > 90 else 1.5), beat * .6), z, .36)
                else:
                    add('wd', wood, z, .5, .15)
                    for j, x in enumerate(M[q]): add(('u', r + x), lambda: pluck(nf(r + x)), z + j * .012, .38, .15)
                for j, x in enumerate(M[q]): add(('u', r + x), lambda: pluck(nf(r + x)), z + .5 + j * .012, .26, .1)
                add('ta', tamb, z + .5, .75); add('ta', tamb, z, .35)
                if br:
                    for h in range(2): x = (M[q] + (12,))[(k * 2 + h) % 4]; add(('g', r + x), lambda: glock(nf(r + x + 12)), z + h / 2, .16, .4)
                if k == 3 and i % 4 == 3: add('wd2', lambda: wood(1500), z + .5, .4, .15)
    return compose(dur, bpm, dict(A=A, a=A2, B=B, D=D1, E=D2, Q=Q), 'AaBQABDE', .54, kit)
if __name__ == '__main__':
    import soundfile as sf
    for n_, f in (('happy', happy_music),): x = f(70); sf.write(f'out/music_{n_}.wav', x, SR); print(n_, np.sqrt((x**2).mean()), np.abs(x).max())
