#!/usr/bin/env python3
# Hacimli bulut kartlarını üretir: Resources/Gorsel/HavaBulutIsik.png ve HavaBulutYogun.png (6 x 6 hücre, 0-21 beyaz, 22-29 fırtına, 30-35 tül).
# Kullanım: python3 kart.py [hücre eni = 512]      gerekenler: gcc, numpy, Pillow
import os, subprocess, sys, tempfile
import numpy as np
from PIL import Image

BURASI = os.path.dirname(os.path.abspath(__file__))
W = int(sys.argv[1]) if len(sys.argv) > 1 else 512
H, N = W * 3 // 4, 6

def yay(x, r):          # kutu bulanıklığı
    for ax in (0, 1):
        c = np.cumsum(np.pad(x, [(r + 1, r) if i == ax else (0, 0) for i in range(2)]), ax)
        n = c.shape[ax]
        x = (np.take(c, range(2 * r + 1, n), ax) - np.take(c, range(0, n - 2 * r - 1), ax)) / (2 * r + 1)
    return x

with tempfile.TemporaryDirectory() as g:
    subprocess.check_call(['gcc', '-O3', '-march=native', '-ffast-math', '-fopenmp', os.path.join(BURASI, 'pisir.c'), '-o', g + '/pisir', '-lm'])
    subprocess.check_call([g + '/pisir', str(W), '0', str(N * N)], cwd=g)
    A = np.zeros((H * N, W * N, 4), np.uint8)
    B = A.copy()
    for c in range(N * N):
        a, b = (np.fromfile(f'{g}/{k}{c:02d}.raw', np.uint8).reshape(H, W, 4).copy() for k in 'ab')
        m = b[..., 3] > 2
        w, dolu = m.astype(np.float32), m.copy()
        f = np.concatenate([a, b[..., :2]], -1).astype(np.float32)
        for r in (2, 6, 20, 70, 200):          # boş piksele komşunun ışığı yayılır: süzmede kenar kararmaz
            ww = yay(w, r)
            y = ~dolu & (ww > 1e-4)
            if y.any():
                for k in range(6):
                    f[..., k][y] = (yay(np.where(m, f[..., k], 0) * w, r) / np.maximum(ww, 1e-6))[y]
                dolu |= y
        f[~dolu] = 200
        y, x = c // N * H, c % N * W
        A[y:y + H, x:x + W] = f[..., :4].clip(0, 255)
        b[..., :2] = f[..., 4:].clip(0, 255)
        B[y:y + H, x:x + W] = b
    D = os.path.join(BURASI, '..', '..', 'Resources', 'Gorsel')
    Image.fromarray(A, 'RGBA').save(os.path.join(D, 'HavaBulutIsik.png'))
    Image.fromarray(B, 'RGBA').save(os.path.join(D, 'HavaBulutYogun.png'))
