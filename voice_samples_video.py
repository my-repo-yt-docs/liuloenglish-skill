import pickle, subprocess, sys, numpy as np, soundfile as sf
sys.path.insert(0, '.')
from PIL import Image, ImageDraw, ImageFont
from lib_tts import SR
def font(s):
    f = ImageFont.truetype(F, s); return f
import glob
F = next(p for p in glob.glob('/usr/share/fonts/**/*.ttf', recursive=True) if 'DejaVuSans-Bold.ttf' in p or 'NotoSans-Bold.ttf' in p or 'LiberationSans-Bold.ttf' in p)
D = {'af': 'Nữ, giọng Mỹ', 'am': 'Nam, giọng Mỹ', 'bf': 'Nữ, giọng Anh'}
i = 0; L = []
for e, v, sh, a, p, h in pickle.load(open('scratch/vs/res.pkl', 'rb')):
    if e == 'supertonic': continue
    i += 1
    if e == 'kokoro': nm = v.split('_')[1].capitalize(); d = D[v[:2]]
    else: nm = 'Kitten ' + 'ABCD'[(v - 1) // 2]; d = 'Nữ, giọng Mỹ (bộ đọc mới)'
    if sh != 1: nm += ' cao'; d = 'Heart nâng tông, kiểu trẻ em'
    elif v == 'af_heart': d = 'Nữ, giọng Mỹ - ĐANG DÙNG'
    a = np.concatenate([np.zeros(int(.7 * SR)), a, np.zeros(int(.5 * SR))]).astype(np.float32); sf.write(f'scratch/vs/n{i}.wav', a, SR)
    im = Image.new('RGB', (1280, 720), (32, 62, 115)); dr = ImageDraw.Draw(im)
    dr.text((640, 220), f'Số {i}', font=font(150), fill=(255, 220, 60), anchor='mm'); dr.text((640, 410), nm, font=font(90), fill='white', anchor='mm')
    dr.text((640, 545), d, font=font(46), fill=(190, 220, 255), anchor='mm'); im.save(f'scratch/vs/n{i}.png')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-framerate', '30', '-i', f'scratch/vs/n{i}.png', '-i', f'scratch/vs/n{i}.wav', '-t', f'{len(a)/SR:.3f}',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-tune', 'stillimage', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', f'scratch/vs/n{i}.mp4'], check=True)
    L.append(f'file n{i}.mp4'); print(i, nm, d, round(p), 'Hz')
open('scratch/vs/l.txt', 'w').write('\n'.join(L))
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-i', 'scratch/vs/l.txt', '-c', 'copy', 'out/So_sanh_giong_doc.mp4'], check=True)
