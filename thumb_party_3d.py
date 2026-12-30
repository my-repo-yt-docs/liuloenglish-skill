"""Thumbnail with the 3D party stage (three/party3d.js 'stage') behind the 2D Monkey and shadow"""
import subprocess, sys, cv2, numpy as np
subprocess.run('rm -f prev/*; node cap3d.mjs s2.json', shell=True, cwd='three')
from thumb_party_v2 import *
fr = cv2.imread('three/prev/00.jpg')
e = tx('elephant', 690); s = np.zeros_like(e); s[..., :3] = (78, 30, 52); s[..., 3] = e[..., 3]; blend(fr, outl(s, 13, (60, 225, 255)), 1310, 640)
blend(fr, text_spr('?', 470, color=(255, 214, 0), sw=44), 1345, 625); blend(fr, outl(tx('monkey_call', 740), 13), 500, 640)
cv2.imwrite('out/thumbnail_monkey_party_3d.jpg', cv2.resize(fr, (1280, 720), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 93]); cv2.imwrite('scratch/fx/t3.jpg', cv2.resize(fr, (1280, 720), interpolation=cv2.INTER_AREA))
