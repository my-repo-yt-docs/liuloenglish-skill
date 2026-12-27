import numpy as np
SR=24000
def env_adsr(n,a=0.005,r=0.2):
    e=np.ones(n); na=int(a*SR); e[:na]=np.linspace(0,1,na); e*=np.exp(-np.arange(n)/(r*SR)); return e
def sfx_pop():
    n=int(0.16*SR); t=np.arange(n)/SR; f=500+900*np.exp(-t*25); ph=2*np.pi*np.cumsum(f)/SR
    return (np.sin(ph)*env_adsr(n,0.002,0.05)*0.8).astype(np.float32)
def sfx_ding(f0=1318.5):
    n=int(0.9*SR); t=np.arange(n)/SR
    s=sum(a*np.sin(2*np.pi*f0*m*t) for a,m in [(1,1),(0.4,2.01),(0.2,3.02)])
    return (s*env_adsr(n,0.002,0.35)*0.35).astype(np.float32)
def sfx_whoosh(d=0.35,seed=1):
    rng=np.random.default_rng(seed); n=int(d*SR); x=rng.standard_normal(n)
    # sweep lowpass via moving average with varying window
    out=np.zeros(n); acc=0; 
    for i in range(n):
        k=0.02+0.25*np.sin(np.pi*i/n); acc+= k*(x[i]-acc); out[i]=acc
    return (out*np.sin(np.pi*np.arange(n)/n)*0.5).astype(np.float32)
def sfx_correct():
    out=np.zeros(int(0.8*SR),np.float32)
    for i,f in enumerate([1046.5,1318.5,1568.0]):
        d=sfx_ding(f)[:int(0.6*SR)]; s=int(i*0.09*SR); out[s:s+len(d)]+=d*0.8
    return out
def sfx_tick():
    n=int(0.05*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*1800*t)*np.exp(-t*90)*0.5).astype(np.float32)
def music(dur,seed=22,bpm=112):
    rng=np.random.default_rng(seed); n=int(dur*SR); out=np.zeros(n,np.float32)
    beat=60/bpm; key=[0,2,4,5,7,9,11]; root=55*2**(rng.integers(0,5)/12)*2  # ~110-150Hz
    prog=[[0,2,4],[4,6,1],[5,0,2],[3,5,0]]  # I V vi IV (scale degrees)
    def note(deg,octv): 
        o,d=divmod(deg,7); return root*2**((key[d]+12*(o+octv))/12)
    def pluck(f,d,amp):
        m=int(d*SR); t=np.arange(m)/SR
        s=np.sin(2*np.pi*f*t)+0.3*np.sin(2*np.pi*2*f*t)+0.12*np.sin(2*np.pi*3*f*t)
        return (s*np.exp(-t*5.5)*np.minimum(1,t/0.004)*amp).astype(np.float32)
    def add(s,t0):
        i=int(t0*SR); j=min(n,i+len(s)); 
        if i<n: out[i:j]+=s[:j-i]
    mel_pat=[rng.choice([0,1,2,2,3,4,4,5,7]) for _ in range(16)]
    t=0; bar=0
    while t<dur:
        ch=prog[bar%4]
        add(pluck(note(ch[0],-1),beat*2,0.35),t); add(pluck(note(ch[0],-1),beat*2,0.3),t+beat*2)
        for k in range(8):  # offbeat chord stabs + melody
            tt=t+k*beat/2
            if k%2==1:
                for d in ch: add(pluck(note(d,1),0.25,0.07),tt)
            idx=(bar%2)*8+k
            if rng.random()<0.7: add(pluck(note(ch[0]+mel_pat[idx]%7,2),0.4,0.11),tt)
        for k in range(8):  # shaker
            m=int(0.04*SR); nz=rng.standard_normal(m)*np.exp(-np.arange(m)/(0.008*SR)); nz=np.diff(nz,prepend=0)
            add((nz*(0.05 if k%2 else 0.03)).astype(np.float32),t+k*beat/2)
        t+=beat*4; bar+=1
    out/=np.max(np.abs(out))+1e-9
    f=int(1.5*SR); out[-f:]*=np.linspace(1,0,f); out[:int(.5*SR)]*=np.linspace(0,1,int(.5*SR))
    return out

def jingle_music(dur, bpm=120):
    """Jingle Bells chorus (public domain, 1857) on glockenspiel + bass + sleigh bells, looped."""
    n = int(dur * SR); out = np.zeros(n, np.float32); beat = 60 / bpm
    rng = np.random.default_rng(7)
    N = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11, 'C2': 12}
    mel = [('E',1),('E',1),('E',2),('E',1),('E',1),('E',2),('E',1),('G',1),('C',1.5),('D',.5),('E',4),
           ('F',1),('F',1),('F',1.5),('F',.5),('F',1),('E',1),('E',1),('E',.5),('E',.5),('E',1),('D',1),('D',1),('E',1),('D',2),('G',2),
           ('E',1),('E',1),('E',2),('E',1),('E',1),('E',2),('E',1),('G',1),('C',1.5),('D',.5),('E',4),
           ('F',1),('F',1),('F',1.5),('F',.5),('F',1),('E',1),('E',1),('E',.5),('E',.5),('G',1),('G',1),('F',1),('D',1),('C',4)]
    chords = ['C','C','C','C','F','C','G','G','C','C','C','C','F','C','G','C']
    root = {'C': 130.81, 'F': 174.61, 'G': 98.0}
    def glock(f, d, amp):
        m = int(min(d, 1.2) * SR) + int(0.3 * SR); t = np.arange(m) / SR
        s_ = np.sin(2*np.pi*f*t) + 0.35*np.sin(2*np.pi*2.76*f*t)*np.exp(-t*9) + 0.15*np.sin(2*np.pi*5.4*f*t)*np.exp(-t*16)
        return (s_ * np.exp(-t*3.2) * np.minimum(1, t/0.003) * amp).astype(np.float32)
    def bass(f, d, amp):
        m = int(d * SR); t = np.arange(m) / SR
        s_ = np.sin(2*np.pi*f*t) + 0.25*np.sin(2*np.pi*2*f*t)
        return (s_ * np.exp(-t*4) * np.minimum(1, t/0.005) * amp).astype(np.float32)
    def add(s_, t0):
        i = int(t0 * SR); j = min(n, i + len(s_))
        if 0 <= i < n: out[i:j] += s_[:j - i]
    loop = 64 * beat; t0 = 0.0
    while t0 < dur:
        t = t0
        for name, d in mel:
            add(glock(523.25 * 2 ** (N[name] / 12), d * beat, 0.22), t); t += d * beat
        for b, ch in enumerate(chords):
            tb = t0 + b * 4 * beat; f = root[ch] / 2
            for k in range(4):
                add(bass(f * (1.5 if k % 2 else 1.0), beat * 0.9, 0.32), tb + k * beat)
                for d_ in (0, 4, 7):
                    if k % 2 == 1: add(glock(root[ch] * 2 ** (d_ / 12) * (1.26 if (d_ == 4 and ch == 'G') else 1) , 0.2, 0.03), tb + k * beat)
            for k in range(8):  # sleigh bells
                m = int(0.07 * SR); nz = rng.standard_normal(m) * np.exp(-np.arange(m) / (0.015 * SR)); nz = np.diff(nz, prepend=0)
                add((nz * (0.07 if k % 2 == 0 else 0.045)).astype(np.float32), tb + k * beat / 2)
        t0 += loop
    out /= np.max(np.abs(out)) + 1e-9
    f = int(1.5 * SR); out[-f:] *= np.linspace(1, 0, f); out[:int(.3 * SR)] *= np.linspace(0, 1, int(.3 * SR))
    return out

def farm_music(dur, bpm=116):
    """'Old MacDonald Had a Farm' (traditional, public domain) on marimba + bass + shaker, looped, bright and bouncy."""
    n = int(dur * SR); out = np.zeros(n, np.float32); beat = 60 / bpm; rng = np.random.default_rng(3)
    N = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
    def f(nm, o=0): return 261.63 * 2 ** ((N[nm] + 12 * o) / 12)
    G4, A4, B4 = f('G'), f('A'), f('B'); D4, E4 = f('D'), f('E'); G3, D3 = f('G', -1), f('D', -1)
    mel = [(G4,1),(G4,1),(G4,1),(D4,1),(E4,1),(E4,1),(D4,2),(B4,1),(B4,1),(A4,1),(A4,1),(G4,3),(0,1),
           (D4,1),(G4,1),(G4,1),(G4,1),(D4,1),(E4,1),(E4,1),(D4,2),(B4,1),(B4,1),(A4,1),(A4,1),(G4,3),(0,1),
           (D4,.5),(D4,.5),(G4,1),(G4,1),(G4,1),(D4,.5),(D4,.5),(G4,1),(G4,1),(G4,2),
           (G4,.5),(G4,.5),(G4,1),(G4,.5),(G4,.5),(G4,1),(G4,.5),(G4,.5),(G4,.5),(G4,.5),(G4,1),(G4,1),
           (G4,1),(G4,1),(G4,1),(D4,1),(E4,1),(E4,1),(D4,2),(B4,1),(B4,1),(A4,1),(A4,1),(G4,3),(0,1)]
    chords = [G3, G3, f('C', -1), G3, G3, D3, G3, G3] * 2
    def marimba(fr, d, amp):
        m = int(min(d, .9) * SR) + int(.25 * SR); t = np.arange(m) / SR
        s_ = np.sin(2*np.pi*fr*t) + .3*np.sin(2*np.pi*4*fr*t)*np.exp(-t*30) + .15*np.sin(2*np.pi*2*fr*t)*np.exp(-t*8)
        return (s_ * np.exp(-t*5.5) * np.minimum(1, t/.002) * amp).astype(np.float32)
    def bass(fr, d, amp):
        m = int(d * SR); t = np.arange(m) / SR
        return ((np.sin(2*np.pi*fr*t) + .3*np.sin(2*np.pi*2*fr*t)) * np.exp(-t*5) * np.minimum(1, t/.004) * amp).astype(np.float32)
    def add(s_, t0):
        i = int(t0 * SR); j = min(n, i + len(s_))
        if 0 <= i < n: out[i:j] += s_[:j - i]
    total = sum(d for _, d in mel); loop = total * beat; t0 = 0.0
    while t0 < dur:
        t = t0
        for fr, d in mel:
            if fr: add(marimba(fr * 2, d * beat, .22), t)
            t += d * beat
        nb = int(total)
        for b in range(nb):
            tb = t0 + b * beat; ch = chords[(b // 4) % len(chords)]
            add(bass(ch / 2 if b % 2 == 0 else ch * .75, beat * .8, .30), tb)
            if b % 2 == 1:
                for k in (1, 1.26, 1.5): add(marimba(ch * 2 * k, .2, .03), tb)
            for h in range(2):   # shaker 8ths
                m = int(.05 * SR); z = rng.standard_normal(m) * np.exp(-np.arange(m) / (.01 * SR)); z = np.diff(z, prepend=0)
                add((z * (.05 if h == 0 else .03)).astype(np.float32), tb + h * beat / 2)
            if b % 4 == 3:   # little clap on the 4th beat
                m = int(.06 * SR); z = rng.standard_normal(m) * np.exp(-np.arange(m) / (.012 * SR)); add((z * .09).astype(np.float32), tb)
        t0 += loop
    out /= np.max(np.abs(out)) + 1e-9
    fa = int(1.5 * SR); out[-fa:] *= np.linspace(1, 0, fa); out[:int(.3 * SR)] *= np.linspace(0, 1, int(.3 * SR))
    return out

def party_music(dur, bpm=126):
    """Original bouncy kids-party track: xylophone hook + ukulele strums + bass + kick/clap/shaker, C G Am F, looped."""
    n = int(dur * SR); out = np.zeros(n, np.float32); beat = 60 / bpm; rng = np.random.default_rng(11)
    def nf(semi): return 261.63 * 2 ** (semi / 12)            # semitones from C4
    C4, D4, E4, F4, G4, A4, B4 = 0, 2, 4, 5, 7, 9, 11
    C5, D5, E5, F5, G5, A5, B3 = 12, 14, 16, 17, 19, 21, -1
    h1 = [(E5,.5),(G5,.5),(G5,.5),(E5,.5),(G5,1),(A5,.5),(G5,.5)]
    h2 = [(F5,.5),(D5,.5),(D5,.5),(B4,.5),(D5,1),(G5,1)]
    h3 = [(E5,.5),(C5,.5),(C5,.5),(E5,.5),(A5,1),(G5,.5),(E5,.5)]
    h4 = [(F5,.5),(A5,.5),(G5,.5),(F5,.5),(E5,1),(D5,1)]
    h8 = [(F5,.5),(E5,.5),(D5,.5),(B4,.5),(C5,2)]
    mel = h1 + h2 + h3 + h4 + h1 + h2 + h3 + h8
    chords = [(0, 4, 7), (7, 11, 14), (9, 12, 16), (5, 9, 12)] * 2          # C G Am F
    def xylo(f, d, amp):
        m = int(min(d, .6) * SR) + int(.25 * SR); t = np.arange(m) / SR
        s_ = np.sin(2*np.pi*f*t) + .5*np.sin(2*np.pi*3.93*f*t)*np.exp(-t*40) + .2*np.sin(2*np.pi*2*f*t)*np.exp(-t*12)
        return (s_ * np.exp(-t*7) * np.minimum(1, t/.0015) * amp).astype(np.float32)
    def uke(f, amp):
        m = int(.45 * SR); t = np.arange(m) / SR
        s_ = sum(a * np.sin(2*np.pi*f*k*t) * np.exp(-t*(6 + 3*k)) for k, a in ((1, 1), (2, .5), (3, .25), (4, .12)))
        return (s_ * np.minimum(1, t/.002) * amp).astype(np.float32)
    def bass(f, d, amp):
        m = int(d * SR); t = np.arange(m) / SR
        return ((np.sin(2*np.pi*f*t) + .35*np.sin(2*np.pi*2*f*t)) * np.exp(-t*3.5) * np.minimum(1, t/.004) * amp).astype(np.float32)
    def kick():
        m = int(.22 * SR); t = np.arange(m) / SR; f = 50 + 110*np.exp(-t*30)
        return (np.sin(2*np.pi*np.cumsum(f)/SR) * np.exp(-t*14) * .9).astype(np.float32)
    def clap():
        m = int(.12 * SR); z = rng.standard_normal(m); e = np.exp(-np.arange(m) / (.02 * SR))
        for o in (0, int(.008*SR), int(.016*SR)): e[o:] += .6 * np.exp(-np.arange(m - o) / (.004 * SR))
        z = np.diff(z, prepend=0); return (z * e * .22).astype(np.float32)
    def shk(a):
        m = int(.04 * SR); z = np.diff(rng.standard_normal(m), prepend=0) * np.exp(-np.arange(m) / (.007 * SR)); return (z * a).astype(np.float32)
    def add(s_, t0):
        i = int(t0 * SR); j = min(n, i + len(s_))
        if 0 <= i < n: out[i:j] += s_[:j - i]
    loop = 32 * beat; t0 = 0.0; rep = 0
    while t0 < dur:
        t = t0
        if rep % 4 != 3:                                   # every 4th loop: groove only (rest for the ears)
            for semi, d in mel: add(xylo(nf(semi + 12), d * beat, .20), t); t += d * beat
        for b in range(32):
            tb = t0 + b * beat; ch = chords[(b // 4) % 8]; root = nf(ch[0] - 24)
            if b % 2 == 0: add(kick(), tb)
            else: add(clap(), tb)
            add(bass(root if b % 2 == 0 else root * 1.5, beat * .9, .30), tb); add(bass(root * 2, beat * .4, .14), tb + beat / 2)
            for k, semi in enumerate(ch):                    # ukulele strum on the off-beat
                add(uke(nf(semi), .05), tb + beat / 2 + k * .012)
            if b % 2 == 1:
                for k, semi in enumerate(ch): add(uke(nf(semi), .035), tb + k * .012)
            for s in range(4): add(shk(.05 if s % 2 else .025), tb + s * beat / 4)
        t0 += loop; rep += 1
    out /= np.max(np.abs(out)) + 1e-9
    out = (np.tanh(out * 2.4) / np.tanh(2.4)).astype(np.float32)        # gentle compression: fuller, louder groove
    fa = int(1.5 * SR); out[-fa:] *= np.linspace(1, 0, fa); out[:int(.2 * SR)] *= np.linspace(0, 1, int(.2 * SR))
    return out
