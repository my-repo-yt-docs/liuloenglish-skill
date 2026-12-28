"""Instrument sounds made in code (24 kHz mono float32). tune(name) = short reveal tune, play(name) = 'let's play' rhythm,
muffled(x) = the same heard from inside an egg."""
import numpy as np, soundfile as sf, os
SR = 24000
ROOT = os.path.dirname(os.path.abspath(__file__))
def hz(semi): return 261.63 * 2 ** (semi / 12)          # semitones from C4

def _place(parts, extra=.6):
    n = int((max(t for t, _ in parts) + max(len(a) for _, a in parts) / SR + extra) * SR); out = np.zeros(n, np.float32)
    for t, a in parts:
        i = int(t * SR); out[i:i + len(a)] += a[:n - i]
    return out / (np.max(np.abs(out)) + 1e-9) * .9

def tom(f=110, d=.5, amp=1.):
    t = np.arange(int(d * SR)) / SR; fr = f * (1 + .6 * np.exp(-t * 25))
    s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 7) + .25 * np.random.default_rng(1).standard_normal(len(t)) * np.exp(-t * 60)
    return (s * amp).astype(np.float32)
def snare(amp=1.):
    t = np.arange(int(.25 * SR)) / SR; z = np.random.default_rng(2).standard_normal(len(t))
    return ((.6 * z * np.exp(-t * 22) + .5 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 18)) * amp).astype(np.float32)
def piano(semi, d=1.2, amp=1.):
    f = hz(semi); t = np.arange(int(d * SR)) / SR
    s = sum(a * np.sin(2 * np.pi * f * k * (1 + .0004 * k * k) * t) * np.exp(-t * (2.2 + 1.3 * k)) for k, a in ((1, 1), (2, .55), (3, .3), (4, .18), (5, .08)))
    return (s * np.minimum(1, t / .003) * amp).astype(np.float32)
def pluck(semi, d=1.4, amp=1., seed=0):
    """Karplus-Strong guitar string"""
    f = hz(semi); n = int(d * SR); p = int(SR / f); rng = np.random.default_rng(seed)
    buf = rng.uniform(-1, 1, p); out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]; buf[i % p] = .996 * .5 * (buf[i % p] + buf[(i + 1) % p])
    return (out * amp).astype(np.float32)
def bowed(semi, d=.6, amp=1.):
    """violin-ish: band-limited saw with vibrato and a soft bow attack"""
    f = hz(semi); t = np.arange(int(d * SR)) / SR; vib = 1 + .006 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t / .2)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    s = sum(np.sin(k * ph) / k * (.85 ** k) for k in range(1, 14))
    env = np.minimum(1, t / .08) * np.minimum(1, (d - t) / .06)
    return (s * env * amp).astype(np.float32)
def xylo(semi, d=.7, amp=1.):
    f = hz(semi); t = np.arange(int(d * SR)) / SR
    s = np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * 3.93 * f * t) * np.exp(-t * 40) + .2 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 12)
    return (s * np.exp(-t * 6) * np.minimum(1, t / .0015) * amp).astype(np.float32)
def sample(name):
    a, sr = sf.read(f'{ROOT}/assets/sfx_real/{name}.wav'); return a.astype(np.float32)


def crash(amp=1., d=2.2):
    t = np.arange(int(d * SR)) / SR; rng = np.random.default_rng(5); z = rng.standard_normal(len(t))
    hi = np.diff(z, prepend=0); hi = np.diff(hi, prepend=0) * .5
    s = hi * (np.exp(-t * 2.2) * .7 + np.exp(-t * 25) * .5) + sum(.12 * np.sin(2 * np.pi * f * t) * np.exp(-t * 3) for f in (3150, 4210, 5320, 6870))
    return (s * np.minimum(1, t / .002) * amp).astype(np.float32)
def bellhit(semi, d=2.5, amp=1.):
    f = hz(semi); t = np.arange(int(d * SR)) / SR
    s = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * dk) for r, a, dk in ((.5, .5, 1.2), (1, 1, 1.6), (1.19, .45, 2.5), (1.5, .35, 3), (2, .4, 3.5), (2.74, .25, 5), (3.76, .15, 7)))
    return (s * np.minimum(1, t / .002) * amp).astype(np.float32)
def shake(d=.18, amp=1., seed=0):
    t = np.arange(int(d * SR)) / SR; z = np.random.default_rng(seed).standard_normal(len(t)); z = np.diff(z, prepend=0)
    env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.5
    return (z * env * .6 * amp).astype(np.float32)
def harp_pl(semi, amp=1., seed=0):
    f = hz(semi); n = int(2.2 * SR); p = int(SR / f); rng = np.random.default_rng(seed)
    buf = rng.uniform(-1, 1, p) * np.hanning(p); out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]; buf[i % p] = .998 * .5 * (buf[i % p] + buf[(i + 1) % p])
    return (out * amp).astype(np.float32)
def sax(semi, d=.5, amp=1.):
    f = hz(semi); t = np.arange(int(d * SR)) / SR; vib = 1 + .008 * np.sin(2 * np.pi * 5 * t) * np.minimum(1, t / .25)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    s = sum(np.sin(k * ph) * (1 / k) * (1.4 if k in (3, 4, 5) else 1) for k in range(1, 12))
    br = np.random.default_rng(3).standard_normal(len(t)) * .05
    env = np.minimum(1, t / .05) * np.minimum(1, (d - t) / .05)
    return ((s * .5 + br) * env * amp).astype(np.float32)
def cat(*xs, gap=.08):
    out = []
    for x in xs: out += [x, np.zeros(int(gap * SR), np.float32)]
    return np.concatenate(out)

def strum(chord, t0, down=True):
    return [(t0 + k * .018, pluck(s, 1.6, .5, seed=k)) for k, s in enumerate(chord if down else chord[::-1])]

def tune(name):
    if name == 'drum':      # boom, boom, boom – ba-da-boom (longer, fuller)
        return _place([(0, tom(105, .6)), (.4, tom(105, .6)), (.8, tom(90, .6)), (1.2, snare(.9)), (1.32, snare(.8)), (1.44, snare(.9)), (1.6, tom(80, .9, 1.2))], extra=.3)
    if name == 'piano':
        return _place([(i * .22, piano(s, 1.3)) for i, s in enumerate((0, 4, 7, 12, 16))] + [(1.15, piano(12, 1.4, .7)), (1.15, piano(16, 1.4, .6)), (1.15, piano(19, 1.4, .6))])
    if name == 'guitar':
        return _place(strum((-8, -5, 0, 4, 7, 12), 0) + strum((-8, -5, 0, 4, 7, 12), .45, False) + strum((-13, -6, -1, 2, 7, 11), .9) + strum((-8, -5, 0, 4, 7, 12), 1.35))
    if name == 'violin':
        return _place([(0, bowed(7, .5)), (.45, bowed(12, .5)), (.9, bowed(16, .5)), (1.35, bowed(19, .9))])
    if name == 'xylophone':
        return _place([(i * .18, xylo(s)) for i, s in enumerate((12, 14, 16, 17, 19, 21))] + [(1.15, xylo(24, 1.0))])
    if name == 'trumpet':
        return sample('e_trumpet2')
    if name == 'cymbals': return _place([(0, crash()), (1.0, crash(.6, 1.2))], extra=.1)
    if name == 'bell': return _place([(0, bellhit(12)), (.7, bellhit(7)), (1.4, bellhit(12, 2.2))], extra=.1)
    if name == 'maracas': return _place([(i * .25, shake(.16 if i % 3 != 2 else .3, 1, i)) for i in range(8)], extra=.2)
    if name == 'harp': return _place([(i * .09, harp_pl(s, .6, i)) for i, s in enumerate((0, 2, 4, 5, 7, 9, 11, 12, 14, 16, 17, 19))], extra=.1)
    if name == 'saxophone': return _place([(0, sax(-5, .45)), (.45, sax(-2, .45)), (.9, sax(0, .45)), (1.35, sax(3, .9))], extra=.1)
    if name == 'tambourine': return sample('e_tamb2')
    if name == 'flute': return sample('e_flute1')
    if name == 'accordion': return sample('e_accord1')
    if name == 'harmonica': return sample('e_harm1')
    raise KeyError(name)

def play(name):
    """the 'let's play it' rhythm, a bit longer"""
    if name == 'drum':
        return _place([(i * .4, tom(100 if i % 2 == 0 else 85)) for i in range(4)] + [(1.6 + i * .1, snare(.5 + .1 * i)) for i in range(5)] + [(2.15, tom(80, .8))])
    if name == 'trumpet':
        return sample('e_trumpet1')
    if name == 'cymbals': return _place([(0, crash(.8, 1.0)), (.6, crash(.8, 1.0)), (1.2, crash(1., 2.0))], extra=.1)
    if name == 'bell': return _place([(i * .45, bellhit(s, 1.6)) for i, s in enumerate((12, 7, 12, 7, 12))], extra=.2)
    if name == 'maracas': return _place([(i * .2, shake(.14, 1, i)) for i in range(12)], extra=.2)
    if name == 'harp': return _place([(i * .07, harp_pl(s, .6, i)) for i, s in enumerate((0, 4, 7, 12, 16, 19, 24, 19, 16, 12, 7, 4, 0))], extra=.1)
    if name == 'saxophone': return _place([(i * .38, sax(s, .42)) for i, s in enumerate((0, 3, 5, 7, 10, 7, 5, 3))] , extra=.1)
    if name == 'tambourine': return cat(sample('e_tamb1'), sample('e_tamb2'))
    if name == 'flute': return cat(sample('e_flute2'), sample('e_flute1'), gap=.15)
    if name == 'accordion': return cat(sample('e_accord1'), sample('e_accord2'))
    if name == 'harmonica': return sample('e_harm2')
    if name == 'piano':
        mel = (0, 0, 7, 7, 9, 9, 7)
        return _place([(i * .3, piano(12 + s, 1.0)) for i, s in enumerate(mel)])
    if name == 'guitar':
        return _place(sum([strum((-8, -5, 0, 4, 7, 12), i * .5, i % 2 == 0) for i in range(5)], []))
    if name == 'violin':
        return _place([(i * .38, bowed(s, .42)) for i, s in enumerate((12, 14, 16, 14, 12, 7))])
    if name == 'xylophone':
        return _place([(i * .18, xylo(s)) for i, s in enumerate((12, 14, 16, 17, 19, 21, 19, 17, 16, 14, 12))])
    raise KeyError(name)

def muffled(x, rms=.24, times=2):
    """heard from inside a shell: a light low-pass, played twice, levelled by loudness (RMS) so drums are as loud as the rest"""
    k = 6; y = np.convolve(x, np.ones(k) / k, 'same')
    nz = np.nonzero(np.abs(y) > .01 * np.max(np.abs(y)))[0]; y = y[:nz[-1] + 1] if len(nz) else y
    if len(y) > int(2.4 * SR):                                  # keep each hint short: max 2.4 s, faded
        y = y[:int(2.4 * SR)].copy(); y[-int(.3 * SR):] *= np.linspace(1, 0, int(.3 * SR))
    y = np.concatenate([np.concatenate([y, np.zeros(int(.35 * SR), np.float32)]) for _ in range(times)])
    act = y[np.abs(y) > .02 * np.max(np.abs(y))]; cur = np.sqrt((act ** 2).mean()) + 1e-9
    y = np.tanh(y * (rms / cur) * 1.2) / 1.2                   # loudness match + soft limit
    return y.astype(np.float32)

if __name__ == '__main__':
    os.makedirs(f'{ROOT}/scratch/instr', exist_ok=True)
    for nm in ('drum', 'piano', 'guitar', 'violin', 'xylophone', 'trumpet', 'cymbals', 'bell', 'maracas', 'harp', 'saxophone', 'tambourine', 'flute', 'accordion', 'harmonica'):
        sf.write(f'{ROOT}/scratch/instr/{nm}_tune.wav', tune(nm), SR); sf.write(f'{ROOT}/scratch/instr/{nm}_play.wav', play(nm), SR)
        print(nm, round(len(tune(nm)) / SR, 2), round(len(play(nm)) / SR, 2))

def level(x, rms=.24):
    """match loudness (RMS of the sounding part) + soft limit, so a drum is as loud as a violin"""
    act = x[np.abs(x) > .02 * np.max(np.abs(x))]; cur = np.sqrt((act ** 2).mean()) + 1e-9
    return (np.tanh(x * (rms / cur) * 1.2) / 1.2).astype(np.float32)
