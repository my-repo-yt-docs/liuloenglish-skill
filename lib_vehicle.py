"""Vehicle sounds: siren + steam train are synthesised (original), airplane/car horn are vidIQ library samples. sound(key) -> float32 @SR"""
import numpy as np, soundfile as sf, os
from lib_audio import SR
ROOT = os.path.dirname(os.path.abspath(__file__))
def _fade(a, i=.03, o=.15):
    a = a.copy(); n, m = int(i * SR), int(o * SR); a[:n] *= np.linspace(0, 1, n); a[-m:] *= np.linspace(1, 0, m); return a
def _lp(x, k): return np.convolve(x, np.ones(k) / k, 'same')
def siren(d=3.0, lo=560, hi=1250, rate=.75):
    t = np.arange(int(d * SR)) / SR; f = lo + (hi - lo) * (.5 - .5 * np.cos(2 * np.pi * rate * t)); ph = 2 * np.pi * np.cumsum(f) / SR
    return _fade(sum(np.sin(k * ph) / k ** 1.3 for k in (1, 2, 3, 4, 5)) * .5)
def whistle(d):
    t = np.arange(int(d * SR)) / SR; bend = 1 - .05 * np.exp(-t / .06); r = np.random.default_rng(1)
    x = sum(a * np.sin(2 * np.pi * np.cumsum(f * bend) / SR * h) / h ** 1.6 for f, a in ((466, 1), (554, .9), (698, .8), (831, .5)) for h in (1, 2, 3))
    n = r.normal(size=len(t)); return _fade(x * .35 * (1 + .06 * np.sin(2 * np.pi * 6 * t)) + (n - _lp(n, 6)) * .10, .04, .14)
def chug(n=8, gap=.2):
    r = np.random.default_rng(2); L = int(.17 * SR); o = np.zeros(int((n * gap + .2) * SR))
    for i in range(n):
        e = np.exp(-np.arange(L) / SR / .05); p = (_lp(r.normal(size=L), 5) * 2.2 + .5 * np.sin(2 * np.pi * 85 * np.arange(L) / SR)) * e * (1 if i % 4 == 0 else .65)
        k = int(i * gap * SR); o[k:k + L] += p
    return o
def samp(name, a=0, d=None):
    x, sr = sf.read(f'{ROOT}/assets/sfx_vehicle/{name}.wav'); x = x.mean(1) if x.ndim > 1 else x
    x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x); x = x[int(a * SR):]; return _fade(x[:int(d * SR)] if d else x, .05, .4)
def sound(k, long=False):
    if k == 'fire_truck': x = siren(4.0 if long else 2.6)
    elif k == 'train':
        x = np.concatenate([whistle(.35), np.zeros(int(.1 * SR)), whistle(.8), np.zeros(int(.05 * SR)), chug(12 if long else 6) * .9])
    elif k == 'airplane':
        x = samp('jet_flyby'); e = _lp(np.abs(x), SR // 2); c = int(np.argmax(e)); n = int((4 if long else 2.6) * SR); s = max(0, min(len(x) - n, c - n // 2)); x = _fade(x[s:s + n], .2, .5)
    else: raise KeyError(k)
    return x.astype(np.float32)
