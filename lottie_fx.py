"""Lottie (.json) overlay effects via rlottie-python (pip install rlottie-python).
Usage: from lottie_fx import lottie_draw; lottie_draw(fr, 'assets/lottie/confetti.json', t_since_start, cx, cy, width)"""
import functools, numpy as np
from rlottie_python import LottieAnimation
from render import blend

@functools.lru_cache(maxsize=32)
def _anim(path): return LottieAnimation.from_file(path)

@functools.lru_cache(maxsize=4096)
def _frame(path, idx, width):
    a = _anim(path); w, h = a.lottie_animation_get_size(); hh = int(width * h / w)
    im = a.render_pillow_frame(frame_num=idx, width=width, height=hh)
    arr = np.array(im.convert('RGBA')); return arr[..., [2, 1, 0, 3]].copy()

def lottie_draw(fr, path, t, cx, cy, width, loop=False, alpha=1.0):
    if t < 0: return False
    a = _anim(path); n = a.lottie_animation_get_totalframe(); fps = a.lottie_animation_get_framerate()
    idx = int(t * fps)
    if idx >= n:
        if not loop: return False
        idx %= n
    blend(fr, _frame(path, idx, int(width)), cx, cy, alpha); return True
