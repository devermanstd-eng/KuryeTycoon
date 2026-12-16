# -*- coding: utf-8 -*-
"""
Kurulum ekranındaki şirket tabelasının sallanan katmanları (u263; ana menüdeki tabela gibi). Render yok: sahne.png'den kesilir.
  tabela_kat.png          levha (sahnenin pikselleri; alfa = levhanın dikdörtgeni, köşeler yuvarlak, kenarı 1 px yumuşak)
  tabela_kat_ana.png      levhanın şirket rengine boyanan kısmı (katman_ana.png'den aynı yer)
  tabela_kat_ikincil.png  (katman_ikincil.png'den)
  tabela_kanca.png        (u271) levhayı tutan askı kancaları: sabit, sallanan levhanın üstünde
  tabela_arka.png         levhasız duvar (levhanın yeri çevredeki duvardan yumuşak doldurulur; opak): sallanırken kenarda görünen
yerlesim.json > tabelaKatman: x0..y1 (katmanların yeri, 0-1), px, py (asıldığı nokta: levhanın üst kenarının ortası), ana, ikincil.
Arayüz (UiKurulumTabela.cs) levhayı, boyanan kısımlarını ve üstündeki logo / adı bu noktanın çevresinde sarkaç gibi döndürür.
Kullanım (repo kökünden): python3 Tools/kurulum_tabela_katman.py Resources/UI/Kurulum Resources/UI/KurulumToon
Yalnız numpy + PIL.
"""
import json
import os
import sys

import numpy as np
from PIL import Image

# levhanın tabela dikdörtgeninden taşan kenarı (piksel, 1920 genişlikte): sol, üst, sağ, alt (sağ ve alt: levhanın kalınlığı)
PAY = (7, 1, 13, 13)   # u271: üst 5 -> 1 (levhanın üstündeki duvar şeridi levhayla dönüyordu)
KOSE = 8
CERCEVE = 40    # katman dikdörtgeni levhadan bu kadar geniş (dönünce taşan köşeler ve arka dolgusu için)


def oku(yol):
    return np.asarray(Image.open(yol).convert("RGBA")).astype(np.float32) / 255.0


def yaz(a, yol):
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(yol)


def kutu(a, r):
    """r yarıçaplı kutu bulanıklığı (eksen eksen, kümülatif toplam)."""
    if r < 1:
        return a
    out = a
    for ax in (0, 1):
        p = [(0, 0)] * out.ndim
        p[ax] = (r + 1, r)
        c = np.cumsum(np.pad(out, p, mode="edge"), axis=ax)
        n = out.shape[ax]
        hi = np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), axis=ax)
        lo = np.take(c, np.arange(0, n), axis=ax)
        out = (hi - lo) / (2 * r + 1)
    return out


def doldur(rgb, bilinmeyen):
    """bilinmeyen piksellerin rengi çevredeki bilinenlerden (küçükten büyüğe normalize bulanıklık)."""
    m = (~bilinmeyen).astype(np.float32)
    out = rgb.copy()
    kalan = bilinmeyen.copy()
    for r in (3, 8, 20, 45, 100):
        wm = kutu(kutu(m, r), r)
        num = kutu(kutu(rgb * m[:, :, None], r), r)
        ok = kalan & (wm > 0.02)
        out[ok] = num[ok] / wm[ok][:, None]
        kalan &= ~ok
        if not kalan.any():
            break
    return out


def calis(d):
    yy = os.path.join(d, "yerlesim.json")
    with open(yy, "r", encoding="utf-8") as fh:
        j = json.load(fh)
    S = oku(os.path.join(d, "sahne.png"))
    H, W = S.shape[:2]
    s = W / 1920.0
    t = j["tabela"]
    bx0 = t["x0"] * W - PAY[0] * s
    by0 = t["y0"] * H - PAY[1] * s
    bx1 = t["x1"] * W + PAY[2] * s
    by1 = t["y1"] * H + PAY[3] * s
    c = CERCEVE * s
    x0, y0 = int(np.floor(bx0 - c)), int(np.floor(by0 - c))
    x1, y1 = int(np.ceil(bx1 + c)), int(np.ceil(by1 + c))
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    yy_, xx_ = np.mgrid[y0:y1, x0:x1].astype(np.float32) + 0.5
    # yuvarlak köşeli dikdörtgenin işaretli uzaklığı (piksel) -> alfa
    k = KOSE * s
    cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2
    hx, hy = (bx1 - bx0) / 2 - k, (by1 - by0) / 2 - k
    qx, qy = np.abs(xx_ - cx) - hx, np.abs(yy_ - cy) - hy
    dist = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - k
    alfa = np.clip(0.5 - dist, 0, 1)
    Sr = S[y0:y1, x0:x1]
    # u271: levhayı tutan askı kancaları (üst kenarın üstünde ve üstüne binen koyu parçalar) levhayla birlikte dönmesin:
    # tabela_kat'tan çıkarılır (yeri levhanın kendi renginden doldurulur), tabela_kanca.png'ye ayrı, sabit katman olarak yazılır
    # (arayüz sallanan levhanın ÜSTÜNE koyar: kancalar levhayı tutar gibi durur)
    lum = Sr[:, :, 0] * 0.2126 + Sr[:, :, 1] * 0.7152 + Sr[:, :, 2] * 0.0722
    bant = (yy_ > by0 - 30.0 * s) & (yy_ < by0 + 14.0 * s) & (xx_ > bx0 + 20.0 * s) & (xx_ < bx1 - 70.0 * s)
    kanca = bant & (lum < 0.30)
    # küçük gürültüyü at, 2 px genişlet (kenar yumuşak)
    km = kutu(kanca.astype(np.float32), int(max(1, round(1.0 * s))))
    kanca = km > 0.35
    km = np.clip(kutu(kanca.astype(np.float32), int(max(1, round(1.5 * s)))) * 2.2, 0, 1)
    Lrgb = Sr[:, :, :3].copy()
    icerde = (dist < -1.0) & (km > 0.01)
    if icerde.any():
        Lrgb = doldur(Sr[:, :, :3], icerde | (dist >= -1.0))
        Lrgb = np.where(((dist < -1.0) & ~icerde)[:, :, None], Sr[:, :, :3], Lrgb)
        Lrgb = np.where((dist >= -1.0)[:, :, None], Sr[:, :, :3], Lrgb)
    L = Sr.copy()
    L[:, :, :3] = Lrgb
    L[:, :, 3] = alfa
    yaz(L, os.path.join(d, "tabela_kat.png"))
    K = Sr.copy()
    K[:, :, 3] = km
    yaz(K, os.path.join(d, "tabela_kanca.png"))
    ana = ikincil = False
    for kk in j.get("katmanlar") or []:
        yol = os.path.join(d, "katman_%s.png" % kk["kod"])
        if not os.path.exists(yol):
            continue
        K = oku(yol)
        kx0, ky0 = int(round(kk["x0"] * W)), int(round(kk["y0"] * H))
        T = np.zeros((H, W, 4), np.float32)
        kh, kw = K.shape[:2]
        T[ky0:ky0 + kh, kx0:kx0 + kw] = K[:min(kh, H - ky0), :min(kw, W - kx0)]
        P = T[y0:y1, x0:x1].copy()
        P[:, :, 3] *= alfa
        if P[:, :, 3].max() < 0.02:
            continue
        yaz(P, os.path.join(d, "tabela_kat_%s.png" % kk["kod"]))
        if kk["kod"] == "ana":
            ana = True
        elif kk["kod"] == "ikincil":
            ikincil = True
    # arka: levhanın yeri (ve 2 px çevresi) duvardan doldurulur; opak yalnız orada
    bil = dist < 2.0 * s
    A = Sr.copy()
    A[:, :, :3] = doldur(Sr[:, :, :3], bil)
    A[:, :, 3] = np.clip(0.5 - (dist - 3.0 * s), 0, 1)
    yaz(A, os.path.join(d, "tabela_arka.png"))
    j["tabelaKatman"] = {
        "x0": round(x0 / W, 5), "y0": round(y0 / H, 5), "x1": round(x1 / W, 5), "y1": round(y1 / H, 5),
        "px": round(cx / W, 5), "py": round(by0 / H, 5), "ana": ana, "ikincil": ikincil,
    }
    with open(yy, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(j, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    print(d, j["tabelaKatman"])


if __name__ == "__main__":
    for d in sys.argv[1:]:
        calis(d)
