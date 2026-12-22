# -*- coding: utf-8 -*-
"""Odul duvari kedisinin BLENDER'SIZ onizlemesi: Tools/Blender/odul_kedi.py'nin pozlarini, tuy desenini ve (toon) tuy tutamlarini
nokta bulutu olarak cizer (numpy + PIL). Amac render'dan once anatomiye, pozlara ve desene bakmak; gercek kareler (kedi.png) Blender'da cizilir
(Kurye Tycoon > Blender > Odul duvari: yalniz kedi kareleri). Gercek render'in yerini tutmaz.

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


def kare_ciz(ad, k, kh, rng, sisir=0.25):
    """Bir karenin TOON benzeri onizlemesi: sisirilmis kabuk + tuy tutamlari (odul_kedi.tutam_uret) + yuz parcalari; uc
    kademeli sicak golge. Nokta bulutu: gercek render'in yerini tutmaz, oran / poz / desen / siluet fikri verir."""
    kw = int(round(kh / KARE_ORAN))
    isk = K.iskelet(K.poz(ad, k))
    ks = isk["kureler"]
    Ms = []
    for q in ks:
        y = q["yari"]
        e = sisir * q["tuy"]
        Ms.append(q["M"] @ K.mS((y[0] + e) / y[0], (y[1] + e) / y[1], (y[2] + e) / y[2]))
    ters = [np.linalg.inv(M) for M in Ms]
    birim = _fib(5200)
    P, N = [], []
    for i, M in enumerate(Ms):
        p = birim @ M[:3, :3].T + M[:3, 3]
        nrm = birim @ ters[i][:3, :3]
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
    cizgi, krem, tuy, sec = K.desen(isk, P)
    PP, CC, NN, DUZ = [P], [K.renk_karistir(cizgi, krem)], [N], [np.zeros(len(P), dtype=bool)]
    CZL, KRL = [cizgi], [krem]

    def ekle(p, c, n, duz=False, cz=None, kr=None):
        PP.append(p)
        CC.append(c)
        NN.append(n)
        DUZ.append(np.full(len(p), duz))
        CZL.append(np.zeros(len(p)) if cz is None else np.broadcast_to(cz, (len(p),)).astype(float))
        KRL.append(np.zeros(len(p)) if kr is None else np.broadcast_to(kr, (len(p),)).astype(float))
    # tuy tutamlari: her ucgenin icine rastgele noktalar
    tt = K.tutam_uret(isk, P, cizgi, krem, tuy, sec, 2600, 1.0, 5 + 13 * k)
    if tt is not None:
        v, f = tt["v"], tt["f"]
        for _tek in range(9):
            a_, b_ = rng.random(len(f)), rng.random(len(f))
            ters_ = a_ + b_ > 1.0
            a_[ters_], b_[ters_] = 1.0 - a_[ters_], 1.0 - b_[ters_]
            w = np.stack([1.0 - a_ - b_, a_, b_], axis=1)
            p = (v[f] * w[:, :, None]).sum(axis=1)
            cz_, kr_ = (tt["cizgi"][f] * w).sum(axis=1), (tt["krem"][f] * w).sum(axis=1)
            ekle(p, K.renk_karistir(cz_, kr_), (tt["normal"][f] * w[:, :, None]).sum(axis=1), False, cz_, kr_)
    # kuyrugun govdesi
    pts, rr, tk_ = isk["kuyruk"]
    c_k, k_k, t_k = K.kuyruk_deseni(np.array(tk_))
    for i in range(len(pts) - 1):
        for u in np.linspace(0.0, 1.0, 4, endpoint=False):
            d = _fib(300)
            r = rr[i] + (sisir + 0.22) * t_k[i]
            ekle((pts[i] + (pts[i + 1] - pts[i]) * u)[None, :] + d * r, K.renk_karistir(np.full(300, c_k[i]), np.full(300, k_k[i])), d,
                 False, c_k[i], k_k[i])
    # kulaklar (ucgen), gozler, burun, agiz, biyiklar, yastiklar
    for kl in isk["kulaklar"]:
        n_ = 2600
        u, v_ = rng.random(n_), rng.random(n_)
        z = 0.060 * u
        y = (v_ - 0.5) * 2.0 * 0.031 * (1.0 - u)
        w = (np.stack([np.zeros(n_), y, z, np.ones(n_)], axis=1) @ kl["M"].T)[:, :3]
        ekle(w, np.tile(_hx(K.RENK_TURUNCU) * 0.95, (n_, 1)), np.tile(kl["M"][:3, 0], (n_, 1)), False, 0.30, 0.0)
        ic = (np.abs(y) < 0.021 * (1.0 - u / 0.8)) & (u < 0.78)
        wi = (np.stack([np.full(n_, 0.011), y, z, np.ones(n_)], axis=1) @ kl["M"].T)[:, :3][ic]
        ekle(wi, np.tile(_hx('#EBB9AE'), (len(wi), 1)), np.tile(kl["M"][:3, 0], (len(wi), 1)), True)

    def top(merkez, yari, c, M=None, n=700, duz=True):
        d = _fib(n)
        p = d * np.array(yari)[None, :]
        if M is not None:
            p = p @ M[:3, :3].T + M[:3, 3]
        else:
            p = p + np.asarray(merkez)[None, :]
        ekle(p, np.tile(_hx(c), (n, 1)), d, duz)

    def cubuk(a_, b_, c, r=0.0012, n=60):
        u = np.linspace(0.0, 1.0, n)[:, None]
        p = np.asarray(a_)[None, :] * (1.0 - u) + np.asarray(b_)[None, :] * u
        p = np.concatenate([p, p + np.array([0.0, 0.0, r]), p - np.array([0.0, 0.0, r])])
        ekle(p - np.array([0.0, 0.004, 0.0]), np.tile(_hx(c), (len(p), 1)), np.tile(np.array([0.0, -1.0, 0.0]), (len(p), 1)), True)
    for g in isk["gozler"]:
        x_ = K._birim(g["yon"])
        top(g["merkez"] - x_ * 0.003, (g["r"] * 1.15,) * 3, '#3A2112')
        top(g["merkez"], (g["r"],) * 3, K.RENK_GOZ)
        top(g["bebek"], (0.0046, 0.0046, 0.0082), '#0A0808', n=400)
        pv = K._birim(x_ * 0.75 + np.array([0.0, -0.35, 0.55]))
        top(g["merkez"] + pv * g["r"] * 0.93, (0.003,) * 3, '#FFFFFF', n=120)
    top(None, isk["burun"]["yari"], K.RENK_PEMBE, isk["burun"]["M"], 300)
    if isk["agiz"] is not None:
        top(None, isk["agiz"]["yari"], '#8A3038', isk["agiz"]["M"], 400)
    for a_, b_ in isk["agiz_cizgi"]:
        cubuk(a_, b_, '#4A261E', 0.0014, 30)
    for a_, b_ in isk["biyiklar"]:
        cubuk(a_, b_, '#FFFBF2', 0.0010, 90)
    for ys in isk["yastiklar"]:
        top(ys["merkez"], (0.009, 0.009, 0.009), K.RENK_PEMBE, n=300)
    P, C, N, D = np.concatenate(PP), np.concatenate(CC), np.concatenate(NN), np.concatenate(DUZ)
    CZ, KR = np.concatenate(CZL), np.concatenate(KRL)
    # toon: oyundaki boyamanin aynisi (odul_kedi.toon_boya): veri = (cizgi, krem, 0.5 + 0.5 N.L) -> palet, uc kademe
    C = np.clip(np.where(D[:, None], C, C), 0.0, 1.0)
    tuylu = ~D
    if tuylu.any():
        veri = np.zeros((int(tuylu.sum()), 1, 4))
        veri[:, 0, 0], veri[:, 0, 1], veri[:, 0, 2], veri[:, 0, 3] = CZ[tuylu], KR[tuylu], K.isik_degeri(N[tuylu]), 1.0
        v3 = veri[:, :, :3]
        veri[:, :, :3] = np.where(v3 <= 0.0031308, v3 * 12.92, 1.055 * np.clip(v3, 0.0, 1.0) ** (1.0 / 2.4) - 0.055)   # sRGB kodu
        C[tuylu] = K.toon_boya(veri)[:, 0, :3]
    sx = P[:, 0]
    sy = P[:, 2] * math.cos(EGIM) - P[:, 1] * math.sin(EGIM)
    px = ((sx / KARE_EN + ORTA) * kw).astype(int)
    py = ((TABAN - sy / (KARE_EN * KARE_ORAN)) * kh).astype(int)
    img = np.zeros((kh, kw, 4), dtype=np.float32)
    sira = np.argsort(-P[:, 1])               # uzaktan yakina
    for dx in (0, 1):
        for dy in (0, 1):
            x, y = px[sira] + dx, py[sira] + dy
            m = (x >= 0) & (x < kw) & (y >= 0) & (y < kh)
            img[y[m], x[m], :3] = C[sira][m]
            img[y[m], x[m], 3] = 1.0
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
    kh = int(sys.argv[2]) if len(sys.argv) > 2 else 384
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
