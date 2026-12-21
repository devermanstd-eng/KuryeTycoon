# -*- coding: utf-8 -*-
"""
Ayarlar ekranının (atölye sahnesi, ayar defterinin kâğıt sayfası) kontrol görselleri. Render yok: numpy + PIL ile çizilir.
Çıktı: Resources/UI/AyarlarKontrol/ (AyarlarSahne.uss ve AyarlarToon.uss kullanır). Her görselin klasik (yumuşak gölgeli) ve
toon (düz renk, sert kademe, lacivert kontur) hali var; "_toon" ekli olan toon'unki.

  bant(.png / _toon)     bölüm başlığı: deftere yapıştırılmış kâğıt bant (yırtık uçlu). 9 dilim: sol / sağ 30.
  fosfor.png             seçili öğenin fosforlu kalem sürüşü: BEYAZ maske (rengi USS'te tint ile). 9 dilim: sol / sağ 30.
  tik.png                onay kutusundaki tükenmez kalem tiki: BEYAZ maske (rengi USS'te).
  ray(.png / _toon)      kaydırıcının metal rayı (oluklu çelik çubuk, uçlarında vida). 9 dilim: sol / sağ 40.
  topuz(.png / _toon)    kaydırıcının tutamağı: mikser fader başlığı (sarı-turuncu, tırtıklı, beyaz çizgi).
  tus(.png / _toon)      klavye tuşu (keycap): açık gri, rengi USS'te tint ile (normal krem, dinlenirken sarı). 9 dilim: sol / sağ
                         26, üst 20, alt 40.

  geri_ok.png            "← Ana menü" düğmesinin oku: tıknaz, yuvarlak uçlu; BEYAZ maske (rengi USS'te tint ile).

"← Ana menü" düğmesi (u376) Milki Delivery'nin düğme dilinde hap: gövdesi USS'le çizilir (AyarlarSahne.uss > ".ays-geri…"),
görsel olarak yalnız oku var. Betik önizlemesini de çizer (geri_ciz: USS'teki ölçü ve renklerle).

Kullanım (repo kökünden): python3 Tools/ayarlar_kontrol_gorselleri.py [--onizleme /tmp/onizleme.png]
    [--geri-onizleme /tmp/geri.png [toon_ekran.jpg [klasik_ekran.jpg]]] [--milki klasor]   "← Ana menü" düğmesi: Milki
    örnekleri (klasördeki ref_upgrade.png / ref_feed.png; verilmezse o satır yok), iki tür × üç durum, ekran görüntüsünde
    yerinde (klasik görüntü verilmezse toon görüntüsünden kurulur), uzun diller
"""
import math
import os
import sys

import numpy as np
from PIL import Image

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIKTI = os.path.join(KOK, "Resources", "UI", "AyarlarKontrol")
SS = 4   # süper örnekleme (kenarlar yumuşak)
RNG = np.random.default_rng(20261221)

LACIVERT = (36, 26, 58)


# ---------------------------------------------------------------------------------------------------------------- yardımcılar

def izgara(w, h):
    """Süper örneklenmiş piksel merkezleri (son çıktının pikseli cinsinden)."""
    ys, xs = np.mgrid[0:h * SS, 0:w * SS].astype(np.float32)
    return (xs + 0.5) / SS, (ys + 0.5) / SS


def kuculte(a, w, h):
    """(h*SS, w*SS, k) → (h, w, k): kutu ortalaması (alfa ön-çarpımlı)."""
    k = a.shape[2]
    return a.reshape(h, SS, w, SS, k).mean(axis=(1, 3))


def yuvarlak_kutu(x, y, x0, y0, x1, y1, r):
    """İşaretli mesafe: içeride negatif."""
    cx, cy = (x0 + x1) * 0.5, (y0 + y1) * 0.5
    hx, hy = (x1 - x0) * 0.5 - r, (y1 - y0) * 0.5 - r
    qx, qy = np.abs(x - cx) - hx, np.abs(y - cy) - hy
    dis = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2)
    return dis + np.minimum(np.maximum(qx, qy), 0) - r


def daire(x, y, cx, cy, r):
    return np.sqrt((x - cx) ** 2 + (y - cy) ** 2) - r


def kapsa(d, yumusak=0.6):
    """Mesafeden kaplama (0–1)."""
    return np.clip(0.5 - d / yumusak, 0, 1)


class Tuval:
    """Ön-çarpımlı RGBA katman yığını (süper örnekli)."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.x, self.y = izgara(w, h)
        self.a = np.zeros((h * SS, w * SS, 4), np.float32)

    def boya(self, kap, renk, opak=1.0):
        """kap: 0–1 kaplama; renk: (r, g, b) 0–255 ya da (H, W, 3) dizi."""
        kap = np.clip(kap, 0, 1) * opak
        r = np.asarray(renk, np.float32) / 255.0
        if r.ndim == 1:
            r = r[None, None, :]
        a = kap[..., None]
        self.a[..., :3] = self.a[..., :3] * (1 - a) + r * a
        self.a[..., 3:] = self.a[..., 3:] * (1 - a) + a

    def kaydet(self, ad):
        o = kuculte(self.a, self.w, self.h)
        al = o[..., 3:]
        rgb = np.where(al > 1e-5, o[..., :3] / np.maximum(al, 1e-5), 0)
        img = np.concatenate([rgb, al], axis=2)
        Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(os.path.join(CIKTI, ad + ".png"))
        return ad


def bulanik(a, r):
    """Kutu bulanıklığı (2 geçiş), süper örnekli dizide; r çıktı pikseli."""
    r = int(r * SS)
    if r < 1:
        return a
    out = a.astype(np.float32)
    for _ in range(2):
        for ax in (0, 1):
            pad = [(0, 0)] * out.ndim
            pad[ax] = (r + 1, r)
            c = np.cumsum(np.pad(out, pad, mode="edge"), axis=ax)
            n = out.shape[ax]
            out = (np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), axis=ax) - np.take(c, np.arange(0, n), axis=ax)) / (2 * r + 1)
    return out


def kaydir(a, dx, dy):
    dx, dy = int(round(dx * SS)), int(round(dy * SS))
    return np.roll(np.roll(a, dy, axis=0), dx, axis=1)


def gurultu(h, w, olcek, rng=None):
    """Düzgün değer gürültüsü (0–1), olcek: çıktı pikseli başına hücre; rng verilmezse ortak RNG."""
    gh, gw = int(h / olcek) + 3, int(w / olcek) + 3
    g = (RNG if rng is None else rng).random((gh, gw)).astype(np.float32)
    img = Image.fromarray((g * 255).astype(np.uint8)).resize((int(w * SS + olcek * SS * 3), int(h * SS + olcek * SS * 3)), Image.BICUBIC)
    return np.asarray(img, np.float32)[: h * SS, : w * SS] / 255.0


def karis(a, b, t):
    t = np.asarray(t, np.float32)
    if t.ndim == 2:
        t = t[..., None]
    return np.asarray(a, np.float32) * (1 - t) + np.asarray(b, np.float32) * t


def tam(renk, t):
    """Sabit rengi tuval boyunda diziye çevirir."""
    return np.broadcast_to(np.asarray(renk, np.float32), t.x.shape + (3,)).copy()


# ---------------------------------------------------------------------------------------------------------------- kâğıt bant

BANT_W, BANT_H = 340, 84


def yirtik_uc(y, h, sol, adim=5.0, derin=6.0, tohum=0):
    """Bandın yırtık ucu: y'ye göre x kayması (dişli, düzensiz)."""
    rng = np.random.default_rng(tohum)
    n = int(h / adim) + 3
    nok = rng.random(n) * derin
    nok[::2] *= 0.35
    xs = np.arange(n) * adim
    return np.interp(y, xs, nok)


def bant(toon):
    t = Tuval(BANT_W, BANT_H)
    x, y = t.x, t.y
    pay_ust, pay_alt = 6, 12
    x0, x1 = 6.0, BANT_W - 8.0
    sol = x0 + yirtik_uc(y, BANT_H, True, tohum=3)
    sag = x1 - yirtik_uc(y, BANT_H, False, tohum=7)
    # hafif dalgalı üst / alt kenar
    ust = pay_ust + 0.8 * np.sin(x / 23.0)
    alt = BANT_H - pay_alt + 0.8 * np.sin(x / 31.0 + 1.3)
    d = np.maximum.reduce([sol - x, x - sag, ust - y, y - alt])
    kap = kapsa(d, 0.8)
    if toon:
        golge = kapsa(np.maximum.reduce([sol + 3 - x, x - sag - 3, ust + 4 - y, y - alt - 4]), 0.8)
        t.boya(golge, LACIVERT, 0.22)
        renk = tam((248, 202, 88), t)
        renk = np.where((y > alt - 7)[..., None], np.asarray((226, 170, 60), np.float32), renk)
        renk = np.where((y < ust + 4)[..., None], np.asarray((252, 222, 140), np.float32), renk)
        t.boya(kap, renk)
    else:
        golge = bulanik(kapsa(np.maximum.reduce([sol + 1 - x, x - sag - 1, ust + 2.5 - y, y - alt - 2.5]), 0.8), 2.2)
        t.boya(golge, (60, 46, 30), 0.30)
        # krep kâğıdın ince kırışıkları (dikey) ve lifler
        kiris = gurultu(BANT_H, BANT_W, 1.0)
        kiris = 0.5 * kiris + 0.5 * np.sin(x * 2.3 + gurultu(BANT_H, BANT_W, 6.0) * 6.0) * 0.5 + 0.25
        renk = karis(np.asarray((236, 220, 172), np.float32), np.asarray((220, 198, 140), np.float32), np.clip(kiris, 0, 1)[..., None])
        # uçlarda yırtık kenar hafif koyu ve opak
        uc = np.clip(1 - np.minimum(x - sol, sag - x) / 4.0, 0, 1)
        renk = renk * (1 - 0.10 * uc[..., None])
        t.boya(kap, renk, 0.93)
        # üst kenarda ince parlaklık
        t.boya(kap * np.clip(1 - (y - ust) / 3.0, 0, 1), (255, 250, 230), 0.5)
    return t.kaydet("bant_toon" if toon else "bant")


# ---------------------------------------------------------------------------------------------------------------- fosforlu kalem

FOSFOR_W, FOSFOR_H = 260, 80


def fosfor():
    t = Tuval(FOSFOR_W, FOSFOR_H)
    x, y = t.x, t.y
    # keski uçlu kalemin sürüşü: başı ve sonu eğik, üst / alt kenar hafif dalgalı
    egim = 0.30
    bas = 10 + (y - FOSFOR_H / 2) * egim
    son = FOSFOR_W - 10 + (y - FOSFOR_H / 2) * egim
    ust = 7 + 1.4 * np.sin(x / 19.0) + 0.8 * np.sin(x / 7.3 + 1.0)
    alt = FOSFOR_H - 7 + 1.4 * np.sin(x / 23.0 + 2.0) + 0.8 * np.sin(x / 6.1)
    d = np.maximum.reduce([bas - x, x - son, ust - y, y - alt])
    kap = kapsa(d, 1.0)
    # mürekkep: temel 0.78; yatay izler; başta ve sonda kalem durduğu için koyu birikinti; kenarlarda bir tık koyu
    iz = gurultu(FOSFOR_H, 6, 1.0)[:, :1]
    iz = np.asarray(Image.fromarray((iz[:, 0:1] * 255).astype(np.uint8).repeat(FOSFOR_W * SS, axis=1)), np.float32)[:, :] / 255.0
    yogun = 0.74 + 0.10 * (iz - 0.5)
    yogun += 0.20 * np.clip(1 - (x - bas) / 9.0, 0, 1) + 0.16 * np.clip(1 - (son - x) / 7.0, 0, 1)
    yogun += 0.10 * np.clip(1 - np.minimum(y - ust, alt - y) / 4.0, 0, 1)
    t.boya(kap * np.clip(yogun, 0, 1), (255, 255, 255))
    return t.kaydet("fosfor")


# ---------------------------------------------------------------------------------------------------------------- tükenmez tik

TIK_W = 96


def segment_mesafe(x, y, ax, ay, bx, by):
    px, py = x - ax, y - ay
    vx, vy = bx - ax, by - ay
    h = np.clip((px * vx + py * vy) / (vx * vx + vy * vy), 0, 1)
    return np.sqrt((px - vx * h) ** 2 + (py - vy * h) ** 2), h


def tik():
    t = Tuval(TIK_W, TIK_W)
    x, y = t.x, t.y
    # hızlı atılmış tik: kısa iniş, uzun kavisli çıkış; çıkışta kalem hafifler (incelir, solar)
    noktalar = [(16, 50), (26, 60), (38, 76), (52, 56), (68, 34), (88, 12)]
    kalinlik = [3.2, 4.0, 4.6, 4.0, 3.2, 2.0]
    yog = [0.95, 1.0, 1.0, 0.95, 0.85, 0.6]
    kap = np.zeros_like(x)
    for i in range(len(noktalar) - 1):
        (ax, ay), (bx, by) = noktalar[i], noktalar[i + 1]
        d, h = segment_mesafe(x, y, ax, ay, bx, by)
        k = kalinlik[i] * (1 - h) + kalinlik[i + 1] * h
        o = yog[i] * (1 - h) + yog[i + 1] * h
        kap = np.maximum(kap, kapsa(d - k, 1.0) * o)
    # başta küçük mürekkep damlası
    kap = np.maximum(kap, kapsa(daire(x, y, 16.5, 50.5, 4.2), 1.0))
    # tükenmezin ince izleri
    kap *= 0.88 + 0.12 * gurultu(TIK_W, TIK_W, 1.2)
    t.boya(kap, (255, 255, 255))
    return t.kaydet("tik")


# ---------------------------------------------------------------------------------------------------------------- metal ray

RAY_W, RAY_H = 300, 40


def ray(toon):
    t = Tuval(RAY_W, RAY_H)
    x, y = t.x, t.y
    x0, y0, x1, y1 = 3, 5, RAY_W - 3, RAY_H - 7
    govde = yuvarlak_kutu(x, y, x0, y0, x1, y1, 10)
    oluk = yuvarlak_kutu(x, y, x0 + 34, (y0 + y1) / 2 - 3.2, x1 - 34, (y0 + y1) / 2 + 3.2, 3.2)
    v = np.clip((y - y0) / (y1 - y0), 0, 1)
    if toon:
        t.boya(kapsa(yuvarlak_kutu(x, y, x0 + 2, y0 + 4, x1 + 2, y1 + 4, 10)), LACIVERT, 0.25)
        t.boya(kapsa(govde), LACIVERT)
        renk = tam((176, 182, 204), t)
        renk = np.where((y < y0 + 10)[..., None], np.asarray((214, 220, 236), np.float32), renk)
        renk = np.where((y > y1 - 8)[..., None], np.asarray((138, 142, 170), np.float32), renk)
        t.boya(kapsa(govde + 3), renk)
        t.boya(kapsa(oluk), LACIVERT)
        for cx in (x0 + 17, x1 - 17):
            t.boya(kapsa(daire(x, y, cx, (y0 + y1) / 2, 6.5)), LACIVERT)
            t.boya(kapsa(daire(x, y, cx, (y0 + y1) / 2, 4.2)), (214, 220, 236))
            t.boya(kapsa(np.abs(x - cx + (y - (y0 + y1) / 2) * 0.5) - 1.0) * kapsa(daire(x, y, cx, (y0 + y1) / 2, 4.2)), LACIVERT)
    else:
        g = bulanik(kapsa(yuvarlak_kutu(x, y, x0 + 1, y0 + 3, x1 + 1, y1 + 3, 10)), 2.5)
        t.boya(g, (20, 16, 12), 0.45)
        # fırçalanmış çelik: dikey geçiş (silindir gibi) + yatay ince çizikler
        cizik = gurultu(RAY_H, 4, 0.6)[:, :1]
        cizik = np.repeat(cizik, RAY_W * SS, axis=1)
        tepe = 1 - np.abs(v - 0.30) * 1.6
        renk = karis(np.asarray((92, 96, 104), np.float32), np.asarray((226, 230, 236), np.float32), np.clip(tepe, 0, 1)[..., None])
        renk = renk * (0.94 + 0.10 * cizik[..., None])
        t.boya(kapsa(govde), (46, 46, 50))
        t.boya(kapsa(govde + 1.2), renk)
        # oluk: içi koyu, üst kenarı gölgeli, alt kenarı parlak
        t.boya(kapsa(oluk - 1.2), (250, 250, 252), 0.45)
        t.boya(kapsa(oluk), (24, 24, 28))
        t.boya(kapsa(oluk) * np.clip(((y0 + y1) / 2 - y + 3.2) / 3.0, 0, 1), (6, 6, 8), 0.6)
        # uçlarda yıldız başlı vida
        for cx in (x0 + 17, x1 - 17):
            cy = (y0 + y1) / 2
            r = daire(x, y, cx, cy, 6.2)
            vrenk = karis(np.asarray((236, 238, 242), np.float32), np.asarray((104, 108, 116), np.float32), np.clip((y - cy + 6) / 12, 0, 1)[..., None])
            t.boya(kapsa(r + 0.0), (36, 36, 40))
            t.boya(kapsa(r + 1.0), vrenk)
            ic = kapsa(r + 1.0)
            for aci in (0.6, 0.6 + np.pi / 2):
                c, s = np.cos(aci), np.sin(aci)
                t.boya(kapsa(np.abs((x - cx) * s - (y - cy) * c) - 0.8) * ic * kapsa(r + 2.2), (40, 40, 46), 0.85)
    return t.kaydet("ray_toon" if toon else "ray")


# ---------------------------------------------------------------------------------------------------------------- fader başlığı

TOPUZ_W, TOPUZ_H = 72, 84


def topuz(toon):
    t = Tuval(TOPUZ_W, TOPUZ_H)
    x, y = t.x, t.y
    x0, y0, x1, y1 = 8, 6, TOPUZ_W - 8, TOPUZ_H - 12
    govde = yuvarlak_kutu(x, y, x0, y0, x1, y1, 9)
    yuz = yuvarlak_kutu(x, y, x0 + 4, y0 + 3, x1 - 4, y1 - 9, 6)   # üst yüz (alt kenarda kalınlık görünür)
    if toon:
        t.boya(kapsa(yuvarlak_kutu(x, y, x0 + 3, y0 + 6, x1 + 3, y1 + 6, 9)), LACIVERT, 0.30)
        t.boya(kapsa(govde), LACIVERT)
        t.boya(kapsa(govde + 3.5), (196, 136, 44))
        t.boya(kapsa(yuz), (248, 196, 76))
        t.boya(kapsa(yuz) * (y < y0 + 15), (252, 220, 130))
        for k in (-1, 1):
            cy = (y0 + y1 - 6) / 2 + k * 15
            t.boya(kapsa(yuvarlak_kutu(x, y, x0 + 9, cy - 1.8, x1 - 9, cy + 1.8, 1.8)) * kapsa(yuz), (196, 136, 44))
        cy = (y0 + y1 - 6) / 2
        t.boya(kapsa(yuvarlak_kutu(x, y, x0 + 6, cy - 2.6, x1 - 6, cy + 2.6, 2.4)), (255, 255, 255))
        t.boya(kapsa(np.abs(yuvarlak_kutu(x, y, x0 + 6, cy - 2.6, x1 - 6, cy + 2.6, 2.4)) - 0.9), LACIVERT)
    else:
        g = bulanik(kapsa(yuvarlak_kutu(x, y, x0 + 2, y0 + 6, x1 + 2, y1 + 5, 9)), 3)
        t.boya(g, (12, 8, 4), 0.55)
        t.boya(kapsa(govde), (70, 36, 8))
        v = np.clip((y - y0) / (y1 - y0), 0, 1)
        yan = karis(np.asarray((214, 124, 34), np.float32), np.asarray((140, 70, 14), np.float32), v[..., None])
        t.boya(kapsa(govde + 1.3), yan)
        vy = np.clip((y - y0) / (y1 - 9 - y0), 0, 1)
        ust = karis(np.asarray((255, 206, 120), np.float32), np.asarray((238, 150, 50), np.float32), vy[..., None])
        t.boya(kapsa(yuz), ust)
        # tırtıklar: ince yatay oluklar (koyu çizgi + altında açık çizgi)
        cy0 = (y0 + y1 - 6) / 2
        for k in range(-3, 4):
            if k == 0:
                continue
            cy = cy0 + k * 6.2
            t.boya(kapsa(np.abs(y - cy) - 0.7) * kapsa(yuz + 3.5), (150, 78, 14), 0.75)
            t.boya(kapsa(np.abs(y - cy - 1.6) - 0.5) * kapsa(yuz + 3.5), (255, 226, 160), 0.6)
        # beyaz gösterge çizgisi
        t.boya(kapsa(yuvarlak_kutu(x, y, x0 + 5, cy0 - 1.8, x1 - 5, cy0 + 1.8, 1.6)), (255, 252, 244))
        # parlaklık
        t.boya(kapsa(yuz) * np.clip(1 - (y - y0 - 3) / 6.0, 0, 1), (255, 255, 255), 0.35)
    return t.kaydet("topuz_toon" if toon else "topuz")


# ---------------------------------------------------------------------------------------------------------------- klavye tuşu

TUS_W, TUS_H = 132, 116


def tus(toon):
    """Açık gri keycap; rengi USS'te tint ile çarpılır (beyaza yakın olduğu için tint rengi tuşun rengi olur)."""
    t = Tuval(TUS_W, TUS_H)
    x, y = t.x, t.y
    x0, y0, x1, y1 = 6, 4, TUS_W - 6, TUS_H - 12
    etek = yuvarlak_kutu(x, y, x0, y0, x1, y1, 16)
    # üst yüz: iki yandan ve önden daralan (hafif eğim / perspektif: ön duvar daha geniş görünür)
    fy0, fy1 = y0 + 6, y1 - 26
    daral = np.clip((y - fy0) / (fy1 - fy0), 0, 1) * 3.0
    yuz = yuvarlak_kutu(x, y, x0 + 11 + daral * 0, fy0, x1 - 11, fy1, 11)
    yuz = np.maximum(yuz, np.maximum(x0 + 9 + daral - x, x - (x1 - 9 - daral)))
    if toon:
        t.boya(kapsa(yuvarlak_kutu(x, y, x0 + 2, y0 + 6, x1 + 2, y1 + 6, 16)), LACIVERT, 0.28)
        t.boya(kapsa(etek), LACIVERT)
        t.boya(kapsa(etek + 3.2), (178, 178, 192))
        t.boya(kapsa(etek + 3.2) * (y < fy0 + 4), (214, 214, 226))
        t.boya(kapsa(yuz + 1.6), (150, 150, 166))
        t.boya(kapsa(yuz), (255, 255, 255))
        t.boya(kapsa(yuz) * (y > fy1 - 9), (236, 236, 244))
    else:
        g = bulanik(kapsa(yuvarlak_kutu(x, y, x0 + 1, y0 + 6, x1 + 1, y1 + 5, 16)), 3)
        t.boya(g, (20, 14, 8), 0.50)
        t.boya(kapsa(etek), (84, 82, 86))
        # etek: önü koyu, yanları orta, arkası açık
        v = np.clip((y - y0) / (y1 - y0), 0, 1)
        yanrenk = karis(np.asarray((226, 224, 222), np.float32), np.asarray((158, 154, 152), np.float32), v[..., None] ** 0.8)
        t.boya(kapsa(etek + 1.4), yanrenk)
        # üst yüz: hafif içbükey (ortası bir tık koyu), üst kenarı ışık alır
        fv = np.clip((y - fy0) / (fy1 - fy0), 0, 1)
        fx = np.clip(np.abs(x - TUS_W / 2) / (TUS_W / 2 - 20), 0, 1)
        icb = 1 - 0.05 * (1 - fx ** 2) * (1 - np.abs(fv - 0.5) * 2)
        yuzrenk = karis(np.asarray((255, 255, 254), np.float32), np.asarray((236, 234, 230), np.float32), fv[..., None])
        yuzrenk = yuzrenk * icb[..., None]
        t.boya(kapsa(yuz + 1.2), (196, 194, 190))
        t.boya(kapsa(yuz), yuzrenk)
        t.boya(kapsa(np.abs(yuz + 1.0) - 0.6) * (y < fy0 + 6), (255, 255, 255), 0.8)
    return t.kaydet("tus_toon" if toon else "tus")


# ---------------------------------------------------------------------------------------------------------------- önizleme

def yukle(ad):
    return Image.open(os.path.join(CIKTI, ad + ".png")).convert("RGBA")


def boya_carp(im, tint, alfa=1.0):
    """USS'teki -unity-background-image-tint-color gibi: rengi çarpar (alfa: opacity)."""
    arr = np.asarray(im, np.float32).copy()
    arr[..., :3] *= np.asarray(tint[:3], np.float32) / 255.0
    arr[..., 3] *= alfa
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


def dokuz(im, w, h, sl, ust, sag, alt, olcek, tint=None):
    """9 dilimli germe (Unity -unity-slice-*: dilimler görselin pikseli, olcek: -unity-slice-scale). im: ad ya da resim."""
    if isinstance(im, str):
        im = yukle(im)
    if tint is not None:
        im = boya_carp(im, tint, tint[3] if len(tint) > 3 else 1.0)
    iw, ih = im.size
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    xs = [0, sl, iw - sag, iw]
    ys = [0, ust, ih - alt, ih]
    dx = [0, round(sl * olcek), w - round(sag * olcek), w]
    dy = [0, round(ust * olcek), h - round(alt * olcek), h]
    for i in range(3):
        for j in range(3):
            if xs[i + 1] <= xs[i] or ys[j + 1] <= ys[j] or dx[i + 1] <= dx[i] or dy[j + 1] <= dy[j]:
                continue
            parca = im.crop((xs[i], ys[j], xs[i + 1], ys[j + 1])).resize((dx[i + 1] - dx[i], dy[j + 1] - dy[j]), Image.LANCZOS)
            out.alpha_composite(parca, (dx[i], dy[j]))
    return out


# "← Ana menü" düğmesi (u376): Milki Delivery'nin (Blibloop & Doot) düğme dilinde hap. Düğmenin kendisi USS'le çizilir
# (AyarlarSahne.uss > ".ays-geri…": düz dolgu, 3 px koyu kahve kontur, içte ince açık çizgi, altta koyu "kalınlık" katmanı);
# görsel olarak yalnız ok vardır (geri_ok.png: beyaz maske, rengi USS'te). Buradaki geri_ciz yalnız önizleme içindir: USS'teki
# ölçü ve renklerin aynısı (değişirse ikisini birlikte güncelle). Renkler oyunun Steam ekran görüntülerinden piksel
# örneklenerek alındı (GERI_STIL'deki notlar).
GERI_H, GERI_R, GERI_KENAR, GERI_KALINLIK = 36.0, 18.0, 3.0, 3.0          # yüzün boyu, köşe, kontur, alttaki kalınlık
GERI_SOL, GERI_SAG, GERI_OK, GERI_OK_ARA, GERI_YAZI, GERI_HARF_ARA = 12.0, 16.0, 15.0, 6.0, 16.0, 0.2   # iç boşluklar (konturun içinden)
GERI_IC_BOSLUK, GERI_IC_KENAR = 2.0, 1.5                                   # iç çizgi: konturdan içeri, kalınlığı
GERI_KALK, GERI_BAS = 2.0, 2.0                                             # fare üstünde yukarı, basılıyken aşağı
GERI_KAP_EN_AZ, GERI_UST, GERI_SOL_BOSLUK, GERI_SAG_BOSLUK = 148.0, 14.0 + 21.0, 28.0, 24.0   # kap: en az genişlik, ekranın üstünden, soldan, başlığa
GERI_KONTUR = (65, 53, 27)        # #41351B: "BIKE" / "Upgrade" düğmelerinin konturu ve alt kalınlığı (örnekler 433614, 41351B, 3D361C)
GERI_STIL = {   # tür → dolgu, fare üstünde dolgu, basılı dolgu, iç çizgi RGBA (alfa 0–1), yazı
    # koyu: "Upgrade" düğmesi. Dolgu 775F3D–7D653F → #7A603C; yazı FFFAE2; çevresindeki krem halka F2F7E1 (burada iç çizgi)
    "koyu": {"dolgu": (122, 96, 60), "ustunde": (143, 114, 72), "basili": (106, 83, 51), "ic": (255, 250, 226, 0.62), "yazi": (255, 250, 226)},
    # krem: Milki'nin besleme satırları (CEC17D–D1C384 → #D1C384), alt gölgeleri 524211; yazı konturun koyu kahvesi
    "krem": {"dolgu": (209, 195, 132), "ustunde": (226, 214, 156), "basili": (190, 176, 114), "ic": (255, 250, 226, 0.55), "yazi": (65, 53, 27)},
}
OZ_TOON_TIPI = os.path.join(KOK, "Resources", "Fonts", "ComicRelief-Bold.ttf")
OZ_KLASIK_TIPI = os.path.join(KOK, "Resources", "Fonts", "Inter-SemiBold.ttf")
OZ_YEDEK_TIPI = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"   # yazı tipinde olmayan harf: oyunda da yedekten gelir


def _tip(yol, boy):
    from PIL import ImageFont
    return ImageFont.truetype(yol if os.path.exists(yol) else OZ_YEDEK_TIPI, max(6, int(round(boy))))


def _harfler(metin, yazi, yedek, ara):
    """Metni harf harf dizer (yazı tipinde olmayan harf yedekten): [(harf, tip, x)], toplam genişlik."""
    cikti, x = [], 0.0
    for kr in metin:
        f = yedek if kr != " " and not yazi.getmask(kr).getbbox() else yazi
        cikti.append((kr, f, x))
        x += f.getlength(kr) + ara
    return cikti, max(0.0, x - ara)


def _ok_maske(boy):
    """Sola bakan tıknaz ok (yuvarlak uçlu kalın çizgiler; Milki'nin yazısıyla aynı ağırlıkta): L kipinde maske, boy × boy."""
    from PIL import ImageDraw
    S = 8
    n = boy * S
    m = Image.new("L", (n, n), 0)
    d = ImageDraw.Draw(m)
    kal = 0.185 * n
    uc, govde, kanat = (0.17, 0.5), (0.85, 0.5), 0.27

    def cizgi(a, b):
        d.line((a[0] * n, a[1] * n, b[0] * n, b[1] * n), fill=255, width=int(round(kal)))
        for p in (a, b):
            d.ellipse((p[0] * n - kal / 2, p[1] * n - kal / 2, p[0] * n + kal / 2, p[1] * n + kal / 2), fill=255)

    cizgi(uc, govde)
    cizgi(uc, (uc[0] + kanat, 0.5 - kanat))
    cizgi(uc, (uc[0] + kanat, 0.5 + kanat))
    return m.resize((boy, boy), Image.LANCZOS)


def geri_ok():
    """geri_ok.png: "← Ana menü" düğmesinin oku, BEYAZ maske (rengi USS'te -unity-background-image-tint-color). 64 × 64
    (düğmede 15 px: 4x)."""
    m = _ok_maske(64)
    im = Image.merge("RGBA", (Image.new("L", m.size, 255),) * 3 + (m,))
    im.save(os.path.join(CIKTI, "geri_ok.png"))
    return "geri_ok.png"


def geri_ciz(metin, k, tur="koyu", durum="normal"):
    """Milki dilindeki "← Ana menü" hap düğmesini USS'teki gibi çizer (saydam zeminde). k: ekran pikseli / USS pikseli;
    tur: koyu ("Upgrade": kahve dolgu, krem yazı) / krem (krem dolgu, koyu yazı); durum: normal / ustunde (dolgu aydınlanır,
    yüz 2 px kalkar, alttaki kalınlık uzar) / basili (yüz 2 px iner, kalınlık kaybolur). Yazı rengi hiçbir durumda değişmez.
    Döner: (resim, düğmenin sol üst köşesinin resimdeki x'i, y'si, düğmenin USS genişliği)."""
    from PIL import ImageDraw
    st = GERI_STIL[tur]
    dolgu = st["dolgu" if durum == "normal" else durum]
    yazi = _tip(OZ_TOON_TIPI, GERI_YAZI * k)
    yedek = _tip(OZ_YEDEK_TIPI, GERI_YAZI * 0.95 * k)
    ok = metin.startswith("←")
    govde = metin[1:].lstrip() if ok else metin
    gh, gw = _harfler(govde, yazi, yedek, GERI_HARF_ARA * k)
    icw = (GERI_OK + GERI_OK_ARA if ok else 0.0) + gw / k
    W = math.ceil(2 * GERI_KENAR + GERI_SOL + GERI_SAG + icw)
    pay = 8.0
    S = 4                                                      # süper örnekli (kontur keskin ama kenarı yumuşak)
    cw, ch = int((W + 2 * pay) * k), int((GERI_H + GERI_KALINLIK + 2 * pay) * k)
    ox, oy = pay * k, pay * k
    kay = {"normal": 0.0, "ustunde": -GERI_KALK, "basili": GERI_BAS}[durum] * k
    alt_kay = (GERI_KALINLIK - (1.0 if durum == "basili" else 0.0)) * k        # basılıyken kalınlık 1 px yukarı: yüzün arkasında kalır
    buyuk = Image.new("RGBA", (cw * S, ch * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(buyuk)

    def hap(dy, ic, renk, kenar=None, kal=0.0):
        kutu = ((ox + ic * k) * S, (oy + dy + ic * k) * S, (ox + (W - ic) * k) * S - 1, (oy + dy + (GERI_H - ic) * k) * S - 1)
        if kenar is None:
            d.rounded_rectangle(kutu, radius=(GERI_R - ic) * k * S, fill=renk)
        else:
            kat = Image.new("RGBA", buyuk.size, (0, 0, 0, 0))
            ImageDraw.Draw(kat).rounded_rectangle(kutu, radius=(GERI_R - ic) * k * S, outline=kenar, width=max(1, int(round(kal * k * S))))
            buyuk.alpha_composite(kat)

    hap(alt_kay, 0.0, GERI_KONTUR + (255,))                    # alttaki kalınlık
    hap(kay, 0.0, GERI_KONTUR + (255,))                        # kontur
    hap(kay, GERI_KENAR, dolgu + (255,))                       # dolgu
    hap(kay, GERI_KENAR + GERI_IC_BOSLUK, None, st["ic"][:3] + (int(st["ic"][3] * 255),), GERI_IC_KENAR)   # iç çizgi
    im = buyuk.resize((cw, ch), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    renk = st["yazi"] + (255,)
    tx = ox + (GERI_KENAR + GERI_SOL) * k
    if ok:
        n = int(round(GERI_OK * k))
        im.paste(Image.new("RGBA", (n, n), renk), (int(round(tx)), int(round(oy + kay + (GERI_H * k - n) / 2))), _ok_maske(n))
        tx += (GERI_OK + GERI_OK_ARA) * k
    b = yazi.getbbox("Ana")
    ty = oy + kay + GERI_H * k / 2 - (b[1] + b[3]) / 2
    for (kr, f, xx) in gh:
        d.text((tx + xx, ty), kr, font=f, fill=renk)
    return im, ox, oy, W


def eski_tabelayi_sil(img, kutu):
    """Ekran görüntüsündeki eski tabelayı çevresindeki duvarla doldurur (yalnız önizleme için; OpenCV)."""
    import cv2
    a = cv2.cvtColor(np.asarray(img.convert("RGB")), cv2.COLOR_RGB2BGR)
    m = np.zeros(a.shape[:2], np.uint8)
    m[kutu[1]:kutu[3], kutu[0]:kutu[2]] = 255
    a = cv2.inpaint(a, m, 9, cv2.INPAINT_TELEA)
    yum_ = cv2.GaussianBlur(a, (0, 0), 4)
    mm = cv2.GaussianBlur(m, (0, 0), 3)[..., None] / 255.0
    a = (a * (1 - mm) + yum_ * mm).astype(np.uint8)
    return Image.fromarray(cv2.cvtColor(a, cv2.COLOR_BGR2RGB)).convert("RGBA")


def klasik_ekran(ekran, olcek, oyun, baslik_x):
    """Toon ekran görüntüsünden klasik görünümün üst şeridini kurar (yalnız önizleme için; klasik ekran görüntüsü yoksa):
    toon sahne render'ı görüntüde bulunur (OpenCV şablon eşleme), aynı yere klasik render (Resources/UI/Ayarlar/sahne.png)
    konur ve başlık bloğu klasik yazı tipi ve renkleriyle (AnaMenu.uss > gs-ust-etiket / gs-baslik / gs-aciklama) yeniden
    yazılır. oyun: oyun alanının görüntüdeki kutusu (x0, y0, x1, y1). Sahne bulunamazsa None."""
    import cv2
    from PIL import ImageDraw
    yollar = [os.path.join(KOK, "Resources", "UI", k_, "sahne.png") for k_ in ("AyarlarToon", "Ayarlar")]
    if not all(os.path.exists(y_) for y_ in yollar):
        return None
    x0, y0, x1, y1 = oyun
    toon, klasik = (Image.open(y_).convert("RGB") for y_ in yollar)
    s = max((x1 - x0) / toon.size[0], (y1 - y0) / toon.size[1])            # "cover"
    boy = (int(round(toon.size[0] * s)), int(round(toon.size[1] * s)))
    toon_k, klasik_k = toon.resize(boy, Image.LANCZOS), klasik.resize(boy, Image.LANCZOS)
    e = Image.open(ekran).convert("RGB")
    # arayüzün örtmediği bir parça: sağ panonun altı + tezgâh (oyun alanının sağ alt çeyreği)
    px0, py0 = x0 + int((x1 - x0) * 0.62), y0 + int((y1 - y0) * 0.55)
    parca = np.asarray(e.crop((px0, py0, x1 - 20, y1 - 80)))
    sonuc = cv2.matchTemplate(np.asarray(toon_k), parca, cv2.TM_CCOEFF_NORMED)
    _, guven, _, yer = cv2.minMaxLoc(sonuc)
    if guven < 0.5:
        return None
    sx, sy = px0 - yer[0], py0 - yer[1]                                    # sahnenin sol üstü (görüntüde)
    cikti = e.convert("RGBA")
    cikti.paste(klasik_k.crop((x0 - sx, y0 - sy, x1 - sx, y0 - sy + int(110 * olcek) + 60)), (x0, y0))
    # başlık bloğu (USS px → görüntü): etiket ortası 21, başlık taban çizgisi 64, açıklama ortası 86
    d = ImageDraw.Draw(cikti)
    bx = x0 + baslik_x * olcek
    kalin, ince = OZ_KLASIK_TIPI, os.path.join(KOK, "Resources", "Fonts", "Inter-Regular.ttf")
    f = _tip(kalin, 11.5 * olcek)
    x = bx
    for kr in "ORDER PLEASE · AYARLAR":
        d.text((x, y0 + 21 * olcek), kr, font=f, fill=(255, 200, 96, 255), anchor="lm")
        x += f.getlength(kr) + 3 * olcek
    f = _tip(kalin, 30 * olcek)
    d.text((bx + 1, y0 + 64 * olcek + 2), "Ayarlar", font=f, fill=(0, 0, 0, 150), anchor="ls")
    d.text((bx, y0 + 64 * olcek), "Ayarlar", font=f, fill=(255, 248, 232, 255), anchor="ls")
    f = _tip(ince, 12.5 * olcek)
    ac = "Bu bilgisayarda kalıcı. Oyun sırasında Esc > Ayarlar'da daha fazla ayar var."
    d.text((bx, y0 + 86 * olcek + 1), ac, font=f, fill=(0, 0, 0, 170), anchor="lm")
    d.text((bx, y0 + 86 * olcek), ac, font=f, fill=(214, 200, 178, 255), anchor="lm")
    return cikti


MILKI_ORNEK = (   # (dosya, kutu, ad): Milki Delivery ekran görüntülerinden düğme örnekleri (önizlemenin ilk satırı)
    ("ref_upgrade.png", (44, 136, 142, 204), '"BIKE" / seçili "FARM"'),
    ("ref_upgrade.png", (450, 222, 530, 254), '"Upgrade"'),
    ("ref_feed.png", (438, 240, 512, 270), '"Feed"'),
    ("ref_feed.png", (296, 18, 486, 52), "krem satır, − / +"),
)
MILKI_RENK = (   # örneklenen renkler (önizlemedeki kutucuklar)
    ((65, 53, 27), "kontur / kalınlık"), ((122, 96, 60), "Upgrade dolgu"), ((255, 250, 226), "yazı / krem"),
    ((209, 195, 132), "krem satır"), ((138, 170, 149), "BIKE dolgu"), ((121, 168, 58), "Feed yeşili"),
)


def geri_onizleme(yol, ekran_toon=None, ekran_klasik=None, referans=None, olcek=0.752, oyun=(6, 100, 1449, 770),
                  eski=(14, 100, 146, 172), baslik_x=202.0, varsayilan="krem"):
    """Milki dilindeki "← Ana menü" düğmesinin önizlemesi: (1) Milki Delivery'den örnek düğmeler (referans: ekran
    görüntülerinin klasörü) ve örneklenen renkler, (2) iki tür (koyu / krem) × normal / fare üstünde / basılı, 2x,
    (3) gerçek ekran görüntüsünün üstünde yerinde (toon ve klasik; eski tabela silinir; her iki tür), (4) varsayılan türle
    bütün ekran, (5) uzun yazılı diller. olcek: görüntünün pikseli / USS pikseli; oyun: oyun alanının görüntüdeki kutusu;
    eski: silinecek eski tabelanın kutusu; baslik_x: görüntüdeki başlığın sol kenarı (USS px). Klasik ekran görüntüsü
    verilmezse toon görüntüsünden kurulur (klasik_ekran)."""
    from PIL import ImageDraw
    kucuk = _tip(OZ_TOON_TIPI, 15)
    G, B = 1456, 2                                             # çıktı genişliği, ekran şeridinin büyütmesi
    KOYU = (20, 18, 22, 255)
    satirlar = []
    TUR_AD = {"koyu": 'koyu ("Upgrade" gibi)', "krem": "krem (satırlar gibi)"}

    def not_yaz(im, metin):
        d = ImageDraw.Draw(im)
        en = d.textlength(metin, font=kucuk)
        d.rectangle((im.size[0] - 30 - en, im.size[1] - 38, im.size[0], im.size[1]), fill=KOYU)
        d.text((im.size[0] - 16, im.size[1] - 28), metin, font=kucuk, fill=(255, 220, 150, 255), anchor="ra")

    # (1) Milki örnekleri
    if referans and os.path.isdir(referans):
        zem = Image.new("RGBA", (G, 330), (34, 30, 36, 255))
        d = ImageDraw.Draw(zem)
        x = 24
        for dosya, kutu, ad in MILKI_ORNEK:
            yol_ = os.path.join(referans, dosya)
            if not os.path.exists(yol_):
                continue
            p = Image.open(yol_).convert("RGBA").crop(kutu)
            p = p.resize((p.size[0] * 3, p.size[1] * 3), Image.LANCZOS)
            zem.alpha_composite(p, (x, 20))
            d.text((x, 20 + p.size[1] + 6), ad, font=kucuk, fill=(255, 255, 255, 215))
            x += p.size[0] + 22
        x = 24
        for renk, ad in MILKI_RENK:
            d.rounded_rectangle((x, 262, x + 34, 296), radius=6, fill=renk + (255,), outline=(255, 255, 255, 90))
            d.text((x + 42, 270), "#%02X%02X%02X %s" % (renk + (ad,)), font=kucuk, fill=(255, 255, 255, 215))
            x += 42 + int(d.textlength("#000000 " + ad, font=kucuk)) + 26
        not_yaz(zem, "Milki Delivery (Steam ekran görüntüleri, 3x) · renkler pikselden örneklendi")
        satirlar.append(zem)

    # ekran görüntüleri
    ekranlar, zeminler = {}, {}
    for toon in (False, True):
        ad = "TOON" if toon else "KLASİK"
        ekran = ekran_toon if toon else ekran_klasik
        e, kurma = None, False
        if ekran and os.path.exists(ekran):
            e = Image.open(ekran).convert("RGBA")
        elif not toon and ekran_toon and os.path.exists(ekran_toon):
            e, kurma = klasik_ekran(ekran_toon, olcek, oyun, baslik_x), True
            if e is None:
                e, kurma = Image.open(ekran_toon).convert("RGBA"), False
                ad += " (sahne toon render)"
        if e is None:
            continue
        if not kurma:
            e = eski_tabelayi_sil(e, eski)
        ekranlar[toon] = (e, ad)
        zeminler[toon] = e.crop((20, oyun[1] + 10, 150, oyun[1] + 70)).resize((1, 1), Image.BOX).getpixel((0, 0))

    def duvar(h, toon):
        r = zeminler.get(toon, (78, 70, 78, 255))[:3]
        return Image.new("RGBA", (G, h), tuple(r) + (255,))

    def yerine_koy(e, k, tur, durum, x0=0, y0=0):
        """Düğmeyi ekran görüntüsünde (k kat büyütülmüş, sol üstü x0, y0 kırpılmış) yerine çizer."""
        dg, px, py, W = geri_ciz("← Ana menü", olcek * k, tur, durum)
        e.alpha_composite(dg, (int(round((oyun[0] + GERI_SOL_BOSLUK * olcek) * k - px - x0)),
                               int(round((oyun[1] + GERI_UST * olcek) * k - py - y0))))

    # (2) iki tür × üç durum, 2x (ekrandaki duvar renginin üstünde)
    for tur in ("koyu", "krem"):
        zem = duvar(150, True)
        d = ImageDraw.Draw(zem)
        for i, (durum, yazi) in enumerate((("normal", "normal"), ("ustunde", "fare üstünde: dolgu aydınlanır, 2 px kalkar, kalınlık uzar"),
                                           ("basili", "basılı: 2 px iner, kalınlık kaybolur"))):
            dg, px, py, W = geri_ciz("← Ana menü", 2.0, tur, durum)
            cx = 190 + 400 * i
            d.line((cx - W - 30, 24 + GERI_H * 2, cx + W + 30, 24 + GERI_H * 2), fill=(255, 255, 255, 40))   # yüzün dinlenme alt çizgisi
            zem.alpha_composite(dg, (int(cx - W - px), int(24 - py)))
            d.text((cx, 24 + (GERI_H + GERI_KALINLIK) * 2 + 16), yazi, font=kucuk, fill=(255, 255, 255, 215), anchor="ma")
        not_yaz(zem, TUR_AD[tur] + (" · VARSAYILAN" if tur == varsayilan else " · seçenek") + " · 2x")
        satirlar.append(zem)

    # (3) ekranda yerinde, 2x: toon ve klasik, iki tür
    for toon in (True, False):
        if toon not in ekranlar:
            continue
        e, ad = ekranlar[toon]
        kes = e.crop((0, oyun[1] - 4, G // B, oyun[1] + 86)).resize((G, 90 * B), Image.LANCZOS)
        for tur in (varsayilan,) + tuple(t for t in ("koyu", "krem") if t != varsayilan):
            s = kes.copy()
            yerine_koy(s, B, tur, "normal", 0, (oyun[1] - 4) * B)
            not_yaz(s, ad + " · " + TUR_AD[tur] + (" · VARSAYILAN" if tur == varsayilan else "") + " · ekranda yerinde (2x)")
            satirlar.append(s)

    # (4) bütün ekran (varsayılan tür, 1x)
    if True in ekranlar or False in ekranlar:
        e, ad = ekranlar.get(True) or ekranlar.get(False)
        s = e.crop((0, oyun[1] - 4, min(e.size[0], G), oyun[3] + 4)).copy()
        yerine_koy(s, 1, varsayilan, "normal", 0, oyun[1] - 4)
        if s.size[0] < G:
            s2 = Image.new("RGBA", (G, s.size[1]), KOYU)
            s2.alpha_composite(s, (0, 0))
            s = s2
        not_yaz(s, ad + " · bütün ekran (1x) · " + TUR_AD[varsayilan])
        satirlar.append(s)

    # (5) diller: genişlik yazıya göre
    zem = duvar(110, True)
    x = 30
    for i, metin in enumerate(("← Menu", "← Hauptmenü", "← Главное меню", "← Menu principal", "← Menu główne", "← Főmenü")):
        dg, px, py, W = geri_ciz(metin, 1.3, varsayilan if i != 3 else ("krem" if varsayilan == "koyu" else "koyu"))
        zem.alpha_composite(dg, (int(x - px), int(20 - py)))
        x += int(W * 1.3) + 26
    not_yaz(zem, "Diller · genişlik yazıya göre (1,3x)")
    satirlar.append(zem)
    cikti = Image.new("RGBA", (G, sum(s_.size[1] for s_ in satirlar) + 6 * (len(satirlar) - 1)), KOYU)
    yy = 0
    for s_ in satirlar:
        cikti.alpha_composite(s_, (0, yy))
        yy += s_.size[1] + 6
    cikti.convert("RGB").save(yol)


def onizleme(yol):
    """Görsellerin kâğıt üstünde, USS'teki ölçek ve renklerle kaba önizlemesi (yalnız göz kontrolü için)."""
    W, H = 1100, 760
    img = Image.new("RGBA", (W, H), (246, 240, 226, 255))

    for satir, toon in enumerate((False, True)):
        oy = satir * 380
        s = "_toon" if toon else ""
        img.alpha_composite(dokuz("bant" + s, 170, 42, 30, 0, 30, 0, 0.5), (260, oy + 20))
        sec = (246, 164, 58, 0.80) if not toon else (244, 196, 64, 0.85)
        img.alpha_composite(dokuz("fosfor", 150, 34, 30, 0, 30, 0, 0.5, sec), (470, oy + 26))
        img.alpha_composite(dokuz("ray" + s, 380, 13, 40, 0, 40, 0, 0.33), (20, oy + 120))
        img.alpha_composite(yukle("topuz" + s).resize((24, 28), Image.LANCZOS), (150, oy + 113))
        tk = yukle("tik").resize((30, 30), Image.LANCZOS)
        arr = np.asarray(tk, np.float32)
        arr[..., :3] *= np.asarray((30, 52, 140), np.float32) / 255.0
        img.alpha_composite(Image.fromarray(arr.astype(np.uint8), "RGBA"), (440, oy + 104))
        for k, tint in enumerate(((246, 242, 232), (255, 255, 255), (252, 206, 96))):
            img.alpha_composite(dokuz("tus" + s, 68, 34, 26, 20, 26, 40, 0.3, tint), (520 + k * 80, oy + 104))
    img.convert("RGB").save(yol)


def main():
    os.makedirs(CIKTI, exist_ok=True)
    yazilan = [fosfor(), tik(), geri_ok()]
    # eski "← Ana menü" tabelası burada ortak RNG'den bir dizi çekiyordu; tabela kalktı (u374) ama sıradaki görseller
    # (bant, ray…) bayt bayt aynı çıksın diye aynı çekiş yapılır
    RNG.random((int(140 / 1.5) + 3, int(420 / 1.5) + 3))
    for toon in (False, True):
        yazilan += [bant(toon), ray(toon), topuz(toon), tus(toon)]
    print("AyarlarKontrol: " + ", ".join(yazilan))
    if "--onizleme" in sys.argv:
        onizleme(sys.argv[sys.argv.index("--onizleme") + 1])
    if "--geri-onizleme" in sys.argv:
        i = sys.argv.index("--geri-onizleme")
        ek = [a for a in sys.argv[i + 2:i + 4] if not a.startswith("--")]
        ek += [None] * (2 - len(ek))
        milki = sys.argv[sys.argv.index("--milki") + 1] if "--milki" in sys.argv else None
        geri_onizleme(sys.argv[i + 1], ek[0], ek[1], milki)


if __name__ == "__main__":
    main()
