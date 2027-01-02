"""Clear animal voices: one clean Kokoro speaker per animal, only slightly raised, a little presence, louder. New lines keep the exact length of the old ones,
so the finished picture stays valid and only the sound is replaced."""
import sys, os, numpy as np, soundfile as sf, librosa, scipy.signal as sg, moon as M, lib_tts as L
AP = M.AP; SR = 24000
V = dict(elephant=('am_puck', 1.10), rabbit=('af_bella', 1.16), giraffe=('af_nova', 1.06), crocodile=('am_fenrir', 1.08), bear=('am_michael', 1.06), monkey=('am_puck', 1.22), penguin=('af_sky', 1.18), hippo=('am_eric', 1.10), help=('am_puck', 1.22),
         bunny=('af_bella', 1.18), frog=('am_puck', 1.18), parrot=('af_sky', 1.22), pig=('am_puck', 1.16), duck=('af_sky', 1.2), cow=('af_nova', 1.02), horse=('am_michael', 1.06), donkey=('am_eric', 1.12), goat=('af_heart', 1.14), sheep=('af_sarah', 1.14))
def clear(a):
    hp = sg.butter(2, 130, 'high', fs=SR, output='sos'); a = sg.sosfilt(hp, a); b = sg.butter(1, [2200, 5200], 'band', fs=SR, output='sos'); a = a + .45 * sg.sosfilt(b, a)
    e = np.sqrt(np.convolve(a * a, np.ones(480) / 480, 'same')) + 1e-4; a = a * np.clip(.12 / np.maximum(e, .03), .5, 2.2) ** .5; act = a[np.abs(a) > .02]; a = a * .155 / np.sqrt((act ** 2).mean()); return (np.tanh(a * 1.05) * .95).astype(np.float32)
def make(text, v, pk, speed):
    a = L.trim(L.K().create(text, voice=v, speed=speed / pk, lang='en-us')[0]); x = np.arange(0, len(a) - 1, pk); return clear(np.interp(x, np.arange(len(a)), a))
def fit(text, v, pk, n, slack=0):
    for sp in (.8, .84, .88, .92, .97, 1.02, 1.08, 1.14, 1.2, 1.28):
        a = make(text, v, pk, sp)
        if len(a) <= n + int(slack * SR): return a, sp
    return a, sp
def conf(a, music=None):
    b = librosa.resample(a, orig_sr=SR, target_sr=16000); b = np.concatenate([np.zeros(4000, np.float32), b, np.zeros(8000, np.float32)]); s, _ = L.W().transcribe(b, language='en', beam_size=5); s = list(s); return ''.join(x.text for x in s).strip(), round(float(np.mean([x.avg_logprob for x in s])), 2) if s else -9

def replace(story_dir, lines):
    """lines: [(file key, text, animal)]"""
    for f, t, k in lines:
        p = f'{story_dir}/{f}.wav'; n = len(sf.read(f'old_doc/{story_dir}/{f}.wav')[0]); a, sp = fit(t, *V[k], n); assert len(a) <= n, (f, len(a), n); sf.write(p, np.concatenate([a, np.zeros(n - len(a), np.float32)]), SR); print(f, sp, round(len(a) / SR, 2), '/', round(n / SR, 2), conf(a), flush=True)
if __name__ == '__main__':
    import doctor_story as D
    replace('voice_doctor', [(f'{r[0]}_ouch', r[6], r[0]) for r in D.P8] + [(f'{r[0]}_thx', "Thank you, Doctor Lulo!", r[0]) for r in D.P8] + [('help_friends', "We can help you, Lulo!", 'help')])
