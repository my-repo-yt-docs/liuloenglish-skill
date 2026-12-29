"""One labelled mp4 so the user can compare free Kokoro voices reading the same channel lines."""
import sys, subprocess, numpy as np, soundfile as sf
sys.path.insert(0, '.')
from lib_tts import *
from PIL import Image, ImageDraw, ImageFont
TXT = "Hello, friends! Look! It's a lion! Say it with me... lion! Great job!"
V = [('af_heart', 'Nữ Mỹ (đang dùng)', 1), ('af_bella', 'Nữ Mỹ', 1), ('af_nova', 'Nữ Mỹ', 1), ('af_sarah', 'Nữ Mỹ', 1), ('af_jessica', 'Nữ Mỹ', 1),
     ('af_aoede', 'Nữ Mỹ', 1), ('af_kore', 'Nữ Mỹ', 1), ('af_sky', 'Nữ Mỹ', 1), ('am_michael', 'Nam Mỹ', 1), ('am_fenrir', 'Nam Mỹ', 1),
     ('am_puck', 'Nam Mỹ', 1), ('bf_emma', 'Nữ Anh', 1), ('af_bella', 'Bella chỉnh cao kiểu trẻ em', 1.16), ('af_heart', 'Heart chỉnh cao kiểu trẻ em', 1.16)]
V = [(v, d, sh) for v, d, sh in V if sh == 1 or 'Heart' in d]
import sherpa_onnx as so
import onnxruntime as ort
class Kitten:
    """KittenTTS mini (Apache 2.0) run directly: espeak phonemes (Kokoro's tokenizer) -> ids -> onnx. sid 0..7, odd = female"""
    num_speakers = 8
    def __init__(s):
        d = 'tts_models/kitten-mini-en-v0_1-fp16'; s.s = ort.InferenceSession(d + '/model.fp16.onnx')
        s.v = np.fromfile(d + '/voices.bin', np.float32).reshape(8, 256)
        s.t = {l[0]: int(l[1:].split()[0]) for l in open(d + '/tokens.txt', encoding='utf8').read().split('\n') if len(l) > 2}
    def say(s, txt, sid, speed=.9):
        ids = [0] + [s.t[c] for c in K().tokenizer.phonemize(txt, 'en-us') if c in s.t] + [0]
        a = s.s.run(None, {'input_ids': np.array([ids], np.int64), 'style': s.v[sid:sid + 1], 'speed': np.array([speed], np.float32)})[0]
        return a[:-4000] if len(a) > 12000 else a
def supertonic():
    d = 'tts_models/sherpa-onnx-supertonic-tts-int8-2026-03-06'
    return so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(supertonic=so.OfflineTtsSupertonicModelConfig(duration_predictor=f'{d}/duration_predictor.int8.onnx', text_encoder=f'{d}/text_encoder.int8.onnx', vector_estimator=f'{d}/vector_estimator.int8.onnx', vocoder=f'{d}/vocoder.int8.onnx', tts_json=f'{d}/tts.json', unicode_indexer=f'{d}/unicode_indexer.bin', voice_style=f'{d}/voice.bin'), num_threads=2)))
KT, ST = Kitten(), supertonic()
def f0(a):
    """median pitch in Hz (autocorrelation)"""
    out = []
    for i in range(0, len(a) - 1200, 600):
        w = a[i:i + 1200] - a[i:i + 1200].mean()
        if np.sqrt((w ** 2).mean()) < .03: continue
        c = np.correlate(w, w, 'full')[1199:]; lo, hi = SR // 450, SR // 75; k = lo + int(np.argmax(c[lo:hi]))
        if c[k] > .45 * c[0]: out.append(SR / k)
    return float(np.median(out)) if out else 0
def synth(eng, v, sh):
    if eng == 'kokoro': a = K().create(TXT, voice=v, speed=.9 / (sh ** .5), lang='en-gb' if v[0] == 'b' else 'en-us')[0]
    elif eng == 'kitten': a = KT.say(TXT, v)
    else:
        c = so.GenerationConfig(); c.sid = v; c.speed = .95; c.num_steps = 8; c.extra['lang'] = 'en'
        g = ST.generate(TXT, c); a = np.interp(np.arange(0, len(g.samples), g.sample_rate / SR), np.arange(len(g.samples)), g.samples)
    a = trim(np.asarray(a, np.float32))
    if sh != 1: a = np.interp(np.arange(0, len(a) - 1, sh), np.arange(len(a)), a)
    a = a / np.sqrt((a[np.abs(a) > .02] ** 2).mean()) * .11; return np.clip(a, -.98, .98).astype(np.float32)
if __name__ == '__main__':
    print('speakers', KT.num_speakers, ST.num_speakers)
    ALL = [('kokoro', v, sh) for v, d, sh in V] + [('kitten', i, 1) for i in (1, 3, 5, 7)] + [('supertonic', i, 1) for i in range(ST.num_speakers)]
    import pickle; res = []
    for e, v, sh in ALL:
        a = synth(e, v, sh); p = f0(a); h = heard(a); res.append((e, v, sh, a, p, h)); print(e, v, sh, f'{len(a)/SR:.1f}s', f'{p:.0f}Hz |', h, flush=True)
    pickle.dump(res, open('scratch/vs/res.pkl', 'wb'))
