# -*- coding: utf-8 -*-
"""Odul duvari kedisinin BLENDER'SIZ onizlemesi: Tools/Blender/odul_kedi.py'nin pozlarini ve tuy desenini nokta bulutu olarak
cizer (numpy + PIL). Amac render'dan once anatomiye, pozlara ve desene bakmak; gercek kareler (kedi.png) Blender'da cizilir
(Kurye Tycoon > Blender > Odul duvari: yalniz kedi kareleri). Buradaki tuy yalnizca noktalarin tuy boyunca sacilmasidir: gercek
render'in yerini tutmaz.

Kullanim (repo kokunden):  python3 Tools/kedi_onizleme.py [cikti.png] [kare boyu piksel]
Cikti: atlas (odul_kedi.SUTUN sutun; kareler kedi.png ile ayni sirada ve ayni kadrajda: en 0.96 m, oran 4:3).
"""
import math
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "Blender"))
import odul_kedi as K  # noqa: E402

KARE_EN = 0.96            # odul_duvari.py > KEDI_EN ile ayni
KARE_ORAN = 0.75
TABAN = 0.88              # zemin cizgisi (ustten kesir)
ORTA = 0.50               # govdenin (yerel x = 0) yatay yeri
EGIM = math.radians(10.0)  # kamera hafif yukaridan bakar


def _fib(n):
    i = np.arange(n) + 0.5
    fi = np.arccos(1.0 - 2.0 * i / n)
    te = math.pi * (1.0 + 5.0 ** 0.5) * i
    return np.stack([np.cos(te) * np.sin(fi), np.sin(te) * np.sin(fi), np.cos(fi)], axis=1)


def _hx(h):
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)])


def kare_ciz(ad, k, kh, rng):
    kw = int(round(kh / KARE_ORAN))
    isk = K.iskelet(K.poz(ad, k))
    ks = isk["kureler"]
    ters = [np.linalg.inv(q["M"]) for q in ks]
    birim = _fib(2600)
    P, N = [], []
    for i, q in enumerate(ks):
        M = q["M"]
        p = birim @ M[:3, :3].T + M[:3, 3]
        nrm = birim @ ters[i][:3, :3]              # normal: ters devrik
        nrm /= np.linalg.norm(nrm, axis=1)[:, None]
        ph = np.concatenate([p, np.ones((len(p), 1))], axis=1)
        dis = np.ones(len(p), dtype=bool)
        for j, tj in enumerate(ters):
            if j == i:
                continue
            w = (ph @ tj.T)[:, :3]
            dis &= (w * w).sum(axis=1) >= 0.985
        P.append(p[dis])
        N.append(nrm[dis])
    P, N = np.concatenate(P), np.concatenate(N)
    cizgi, krem, tuy, _sec = K.desen(isk, P)
    renk = K.renk_karistir(cizgi, krem)
    # tuy: her noktadan tuy boyunca birkac kopya (geriye ve asagi yatik)
    geri = isk["Y"][:3, :3] @ np.array([-0.42, 0.0, 0.0]) + np.array([0.0, 0.0, -0.30])
    yon = N * 0.8 + geri[None, :]
    PP, CC, NN = [P], [renk * 0.80], [N]
    for u in (0.3, 0.6, 0.85, 1.0):
        s = u * (0.7 + 0.5 * rng.random(len(P)))
        PP.append(P + yon * (tuy * s)[:, None] + rng.normal(0.0, 0.0015, P.shape))
        CC.append(renk * (0.80 + 0.26 * u))
        NN.append(N)
    # kuyruk: sorguc
    pts, rr, tt = isk["kuyruk"]
    c_k, k_k, t_k = K.kuyruk_deseni(np.array(tt))
    for i in range(len(pts) - 1):
        for u in np.linspace(0.0, 1.0, 5, endpoint=False):
            m = pts[i] + (pts[i + 1] - pts[i]) * u
            tg = K._birim(pts[i + 1] - pts[i])
            d = _fib(260)
            d = d - np.outer(d @ tg, tg) * 0.45 + tg[None, :] * 0.45
            d /= np.linalg.norm(d, axis=1)[:, None]
            boy = (rr[i] + t_k[i] * rng.random(len(d)) ** 0.5)
            PP.append(m[None, :] + d * boy[:, None])
            c = K.renk_karistir(np.full(len(d), c_k[i]), np.full(len(d), k_k[i]))
            CC.append(c * (0.85 + 0.2 * rng.random(len(d)))[:, None])
            NN.append(d)
    # kulaklar (ucgen), gozler, burun, agiz, yastiklar
    for kl in isk["kulaklar"]:
        u, v = rng.random(900), rng.random(900)
        z = 0.054 * u
        y = (v - 0.5) * 2.0 * 0.027 * (1.0 - u)
        lokal = np.stack([np.zeros(900), y, z, np.ones(900)], axis=1)
        w = (lokal @ kl["M"].T)[:, :3]
        ic = (np.abs(y) < 0.016 * (1.0 - u)) & (u < 0.75)
        c = np.where(ic[:, None], _hx('#EBB9AE')[None, :], _hx(K.RENK_TURUNCU)[None, :] * 0.92)
        PP.append(w)
        CC.append(c)
        NN.append(np.tile(kl["M"][:3, 0], (900, 1)))

    def top(merkez, yari, c, M=None, n=500):
        d = _fib(n)
        p = d * np.array(yari)[None, :]
        if M is not None:
            p = p @ M[:3, :3].T + M[:3, 3]
            nr = d @ M[:3, :3].T
        else:
            p = p + np.asarray(merkez)[None, :]
            nr = d
        PP.append(p)
        CC.append(np.tile(_hx(c), (n, 1)))
        NN.append(nr)
    for g in isk["gozler"]:
        top(g["merkez"], (g["r"],) * 3, K.RENK_GOZ)
        top(g["bebek"], (0.0042, 0.0042, 0.0062), '#0A0808', n=200)
    top(None, isk["burun"]["yari"], K.RENK_PEMBE, isk["burun"]["M"], 200)
    if isk["agiz"] is not None:
        top(None, isk["agiz"]["yari"], '#8A3038', isk["agiz"]["M"], 300)
    for ys in isk["yastiklar"]:
        top(ys["merkez"], (0.009, 0.009, 0.009), K.RENK_PEMBE, n=200)
    P, C, N = np.concatenate(PP), np.concatenate(CC), np.concatenate(NN)
    # isik: yukaridan ve kameradan
    isik = K._birim(np.array([-0.25, -0.55, 0.80]))
    lam = np.clip(N @ isik, 0.0, 1.0) * 0.55 + 0.50
    C = np.clip(C * lam[:, None], 0.0, 1.0)
    # kamera -y'den, hafif yukaridan: ekran x = x; ekran y = z cos - y sin; derinlik = y
    sx = P[:, 0]
    sy = P[:, 2] * math.cos(EGIM) - P[:, 1] * math.sin(EGIM)
    px = ((sx / KARE_EN + ORTA) * kw).astype(int)
    py = ((TABAN - sy / (KARE_EN * KARE_ORAN)) * kh).astype(int)
    img = np.zeros((kh, kw, 4), dtype=np.float32)
    zb = np.full((kh, kw), 1e9)
    sira = np.argsort(-P[:, 1])               # uzaktan yakina
    for dx in (0, 1):
        for dy in (0, 1):
            x, y = px[sira] + dx, py[sira] + dy
            m = (x >= 0) & (x < kw) & (y >= 0) & (y < kh)
            img[y[m], x[m], :3] = C[sira][m]
            img[y[m], x[m], 3] = 1.0
    # zemin golgesi (yalniz fikir versin)
    gx = ((P[:, 0] / KARE_EN + ORTA) * kw).astype(int)
    gy = ((TABAN + (P[:, 1] * math.sin(EGIM)) / (KARE_EN * KARE_ORAN)) * kh).astype(int)
    m = (gx >= 0) & (gx < kw) & (gy >= 0) & (gy < kh)
    golge = np.zeros((kh, kw), dtype=bool)
    golge[gy[m], gx[m]] = True
    bos = img[:, :, 3] < 0.5
    img[golge & bos] = (0.0, 0.0, 0.0, 0.28)
    return img


def main():
    cikti = sys.argv[1] if len(sys.argv) > 1 else "kedi_onizleme.png"
    kh = int(sys.argv[2]) if len(sys.argv) > 2 else 288
    kw = int(round(kh / KARE_ORAN))
    kareler = K.kare_listesi()
    satir = (len(kareler) + K.SUTUN - 1) // K.SUTUN
    atlas = np.zeros((satir * kh, K.SUTUN * kw, 4), dtype=np.float32)
    atlas[:, :, :3] = (0.36, 0.38, 0.36)
    atlas[:, :, 3] = 1.0
    rng = np.random.default_rng(7)
    for i, (ad, k) in enumerate(kareler):
        kare = kare_ciz(ad, k, kh, rng)
        y0, x0 = (i // K.SUTUN) * kh, (i % K.SUTUN) * kw
        a = kare[:, :, 3:4]
        atlas[y0:y0 + kh, x0:x0 + kw, :3] = atlas[y0:y0 + kh, x0:x0 + kw, :3] * (1.0 - a) + kare[:, :, :3] * a
        atlas[y0 + int(K_TABAN * kh), x0:x0 + kw, :3] *= 0.8
        atlas[y0:y0 + kh, x0, :3] *= 0.6
        atlas[y0, x0:x0 + kw, :3] *= 0.6
    Image.fromarray((np.clip(atlas, 0.0, 1.0) * 255).astype(np.uint8), "RGBA").convert("RGB").save(cikti)
    print("yazildi", cikti, atlas.shape[1], "x", atlas.shape[0])


K_TABAN = TABAN

if __name__ == "__main__":
    main()
