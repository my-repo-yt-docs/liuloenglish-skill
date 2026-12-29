"""Animal Fun compilation v2 – built from the retention data:
 * 8 s highlight montage first (Peekaboo! ROAR / Yuck! / MOO!) – 2/3 of viewers used to leave in the first 25 s
 * best-retaining game first (Farm), lowest-retaining (Peekaboo) last
 * no mid-video review/'bye' outros (only the last one), no repeated cold opens
 * a 3 s title card before each game ('Game 2: ...') as a signpost
Output: out/Animal_Fun_v2_1440p.mp4 (<400 MB)."""
import sys, os, subprocess, numpy as np, soundfile as sf, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from party import fword_spr
from render import load_rgba, blend
from lib_audio import party_music, sfx_whoosh, SR as ASR
D = 'scratch/c2'; os.makedirs(D, exist_ok=True)
SRC = {'farm': ('scratch/comp/farm1440.mp4', 'scratch/comp/Farm_Animals_1080p.wav'),
       'eat': ('out/Eat_Animals_1440p.mp4', 'scratch/comp/Eat_Animals_1440p.wav'),
       'peek': ('out/Peekaboo_Jungle_1440p.mp4', 'scratch/comp/Peekaboo_Jungle_1440p.wav')}
VENC = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', '-maxrate', '2100k', '-bufsize', '4200k',
        '-pix_fmt', 'yuv420p', '-r', '60', '-g', '120']
AENC = ['-c:a', 'aac', '-b:a', '128k', '-ar', '48000', '-ac', '2']
def run(a): subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + a, check=True)

def cut(name, key, a, b):
    v, w = SRC[key]
    run(['-ss', str(a), '-to', str(b), '-i', v, '-ss', str(a), '-to', str(b), '-i', w, '-map', '0:v', '-map', '1:a',
         '-vf', 'scale=2560:1440:flags=lanczos,fps=60'] + VENC + AENC + ['-shortest', f'{D}/{name}.mp4'])

def card(name, key, at, title, sub, voice, dur, lulo='excited'):
    """blurred first frame of the coming game + big title + Lulo; voice + whoosh + music bed"""
    v, _ = SRC[key]
    run(['-ss', str(at), '-i', v, '-frames:v', '1', '-vf', 'scale=1920:1080', f'{D}/{name}_bg.png'])
    bg = cv2.imread(f'{D}/{name}_bg.png'); bg = cv2.GaussianBlur(bg, (0, 0), 12); bg = cv2.addWeighted(bg, .55, np.zeros_like(bg), .45, 0)
    import glob, math
    l = load_rgba(sorted(glob.glob(f'assets/lulo*/{lulo}.png'))[0]); k = 420 / l.shape[0]; l = cv2.resize(l, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    t1, t2 = fword_spr(title, 150, 1), fword_spr(sub, 110, 4)
    def sc(img, z): return cv2.resize(img, None, fx=z, fy=z, interpolation=cv2.INTER_AREA if z < 1 else cv2.INTER_LINEAR)
    def back(u): u = min(max(u, 0), 1); c = 1.70158; return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2
    nfr = int(dur * 60)
    proc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080', '-r', '60', '-i', '-',
                             '-vf', 'scale=2560:1440:flags=lanczos', '-an'] + VENC + [f'{D}/{name}_v.mp4'], stdin=subprocess.PIPE)
    for f in range(nfr):
        t = f / 60; fr = bg.copy()
        z1 = max(back(t / .45), .01) * (1 + .025 * math.sin(t * 5)); z2 = max(back((t - .25) / .45), .01)
        if t > 0: blend(fr, sc(t1, z1), 1150, 400)
        if t > .25: blend(fr, sc(t2, z2), 1150, 600)
        blend(fr, l, 230, 790 - abs(math.sin(t * 6)) * 22)
        a = min(1, t / .2, (dur - t) / .2)                      # fade in/out
        if a < 1: fr = (fr.astype(np.float32) * a).astype(np.uint8)
        proc.stdin.write(fr.tobytes())
    proc.stdin.close(); proc.wait()
    vo, sr = sf.read(voice); vo = vo.astype(np.float32)
    n = int(dur * 48000); out = np.zeros(n, np.float32)
    vo48 = np.interp(np.arange(0, len(vo), sr / 48000), np.arange(len(vo)), vo).astype(np.float32)
    i = int(.35 * 48000); out[i:i + len(vo48)] += vo48[:n - i] * .9
    wh = sfx_whoosh(); wh48 = np.interp(np.arange(0, len(wh), ASR / 48000), np.arange(len(wh)), wh); out[:len(wh48)] += wh48[:n] * .4
    m = party_music(dur + 1); m48 = np.interp(np.arange(0, len(m), ASR / 48000), np.arange(len(m)), m)[:n]; out += m48 * .12
    fa = int(.25 * 48000); out[-fa:] *= np.linspace(1, 0, fa)
    sf.write(f'{D}/{name}.wav', np.clip(out, -1, 1), 48000)
    run(['-i', f'{D}/{name}_v.mp4', '-i', f'{D}/{name}.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy'] + AENC + ['-shortest', f'{D}/{name}.mp4'])

def concat_only(parts):
    with open(f'{D}/list.txt', 'w') as f: f.write(''.join(f'file {p}.mp4\n' for p in parts))
    run(['-f', 'concat', '-safe', '0', '-i', f'{D}/list.txt', '-c', 'copy', '-movflags', '+faststart', 'out/Animal_Fun_v2_1440p.tmp.mp4'])
    os.replace('out/Animal_Fun_v2_1440p.tmp.mp4', 'out/Animal_Fun_v2_1440p.mp4')

if __name__ == '__main__':
    parts = []
    cut('m1', 'peek', 8.4, 10.9); cut('m2', 'eat', 9.2, 11.7); cut('m3', 'farm', 16.3, 18.3); parts += ['m1', 'm2', 'm3']
    card('c1', 'farm', 4.0, '3 ANIMAL GAMES!', 'Game 1: Guess the Sound', 'voice_comp/c_intro.wav', 4.6); parts.append('c1')
    cut('s1', 'farm', 3.21, 459.35); parts.append('s1')
    card('c2', 'eat', 4.0, 'GAME 2', 'Feed the Animals!', 'voice_comp/c_g2.wav', 3.0, 'cheer'); parts.append('c2')
    cut('s2', 'eat', 3.39, 340.78); parts.append('s2')
    card('c3', 'peek', 4.0, 'GAME 3', 'Peekaboo!', 'voice_comp/c_g3.wav', 3.3, 'wow'); parts.append('c3')
    cut('s3', 'peek', 3.27, 492.02); parts.append('s3')
    with open(f'{D}/list.txt', 'w') as f: f.write(''.join(f'file {p}.mp4\n' for p in parts))
    run(['-f', 'concat', '-safe', '0', '-i', f'{D}/list.txt', '-c', 'copy', '-movflags', '+faststart', 'out/Animal_Fun_v2_1440p.tmp.mp4'])
    os.replace('out/Animal_Fun_v2_1440p.tmp.mp4', 'out/Animal_Fun_v2_1440p.mp4'); print('ALLDONE')
