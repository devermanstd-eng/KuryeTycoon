# -*- coding: utf-8 -*-
"""
Ayarlar ekranının (atölye sahnesi, ayar defterinin kâğıt sayfası) kontrol görselleri. Render yok: numpy + PIL ile çizilir.
Çıktı: Resources/UI/AyarlarKontrol/ (AyarlarSahne.uss ve AyarlarToon.uss kullanır). Her görselin klasik (yumuşak gölgeli) ve
toon (düz renk, sert kademe, lacivert kontur) hali var; "_toon" ekli olan toon'unki.

  tabela(.png / _toon)   "← Ana menü": emaye tabela (çekmece etiketleri gibi koyu antrasit, pirinç kenar, krem ince iç
                         çerçeve, pirinç halkalı zincir delikleri, köşelerde emaye atmış lekeler ve kılcal çizikler, emaye
                         parlaması). 9 dilim: sol / sağ 70, üst 44, alt 44 (USS'te ölçek 0.4).
  tabela_isik(.png / _toon_isik)  aynı tabela fare üstündeyken: iç çerçeve seçili sekme sarısı (#F2C24B), hafif ışıma,
                         kenar parlak, sağ üstte küçük parıltı (doku tıpatıp aynı, yalnız ışık).
  zincir(.png / _toon)   tabelayı yukarıdan tutan kısa, eskimiş pirinç zincir (alttaki halka tabelanın deliğine girer).
  bant(.png / _toon)     bölüm başlığı: deftere yapıştırılmış kâğıt bant (yırtık uçlu). 9 dilim: sol / sağ 30.
  fosfor.png             seçili öğenin fosforlu kalem sürüşü: BEYAZ maske (rengi USS'te tint ile). 9 dilim: sol / sağ 30.
  tik.png                onay kutusundaki tükenmez kalem tiki: BEYAZ maske (rengi USS'te).
  ray(.png / _toon)      kaydırıcının metal rayı (oluklu çelik çubuk, uçlarında vida). 9 dilim: sol / sağ 40.
  topuz(.png / _toon)    kaydırıcının tutamağı: mikser fader başlığı (sarı-turuncu, tırtıklı, beyaz çizgi).
  tus(.png / _toon)      klavye tuşu (keycap): açık gri, rengi USS'te tint ile (normal krem, dinlenirken sarı). 9 dilim: sol / sağ
                         26, üst 20, alt 40.

Kullanım (repo kökünden): python3 Tools/ayarlar_kontrol_gorselleri.py [--onizleme /tmp/onizleme.png]
"""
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


# ---------------------------------------------------------------------------------------------------------------- emaye tabela
# Sahnenin paletinden: çekmece etiketleri gibi koyu antrasit emaye, pirinç kenar, krem ince iç çerçeve (yazı da krem, USS'te).
# Fare üstündeyken (tabela_isik): iç çerçeve seçili sekme sarısına ısınır ve hafifçe ışır, kenar parlar, köşede parıltı.

TABELA_W, TABELA_H = 420, 140
# levha (gölge payı dışarıda): sol / üst / sağ / alt
TB = (12, 10, 408, 124)
DELIK_Y = 34
DELIK_X = 42   # uçlardan

ANTRASIT_UST = (58, 62, 72)
ANTRASIT_ALT = (30, 32, 39)
PIRINC_ACIK = (228, 196, 122)
PIRINC_KOYU = (118, 86, 40)
KREM = (236, 224, 194)
SARI = (242, 194, 75)          # seçili sekme sarısı (#F2C24B)
DEMIR = (22, 20, 22)           # emaye atınca görünen demir
TOON_KONTUR = (24, 20, 30)


def tabela(toon, isik=False):
    # tane / aşınma kendi üretecinden: normal ve ışıklı görsel tıpatıp aynı dokuda (hover'da desen oynamasın)
    rng = np.random.default_rng(1221)
    if not toon and not isik:
        # eski tabela ortak RNG'den bir tane çekiyordu; sonraki görseller (bant, ray…) değişmesin diye aynısı çekilir
        RNG.random((int(TABELA_H / 1.5) + 3, int(TABELA_W / 1.5) + 3))
    t = Tuval(TABELA_W, TABELA_H)
    x, y = t.x, t.y
    x0, y0, x1, y1 = TB
    govde = yuvarlak_kutu(x, y, x0, y0, x1, y1, 24)
    kap = kapsa(govde)
    v = np.clip((y - y0) / (y1 - y0), 0, 1)
    # emaye alanı (pirinç kenarın içi) ve krem iç çerçeve
    ic_d = govde + (6.0 if toon else 4.6)
    ic = kapsa(ic_d)
    cer = yuvarlak_kutu(x, y, x0 + 16, y0 + 16, x1 - 16, y1 - 16, 12)
    cer_renk = SARI if isik else KREM
    # köşe dilimlerinde kalan aşınma lekeleri (9 dilimde gerilmesinler): (cx, cy, rx, ry)
    lekeler = ((x1 - 36, y1 - 4.5, 10, 4.2), (x0 + 5, y0 + 74, 3.0, 7.0), (x1 - 5, y0 + 52, 2.8, 5.0),
               (x0 + 30, y1 - 4, 5.5, 2.8))

    if toon:
        # gölge, koyu kontur, düz pirinç kenar (üstte açık kademe), düz antrasit (üstte açık, altta koyu kademe)
        t.boya(kapsa(yuvarlak_kutu(x, y, x0 + 7, y0 + 9, x1 + 7, y1 + 9, 24)), LACIVERT, 0.32)
        t.boya(kap, TOON_KONTUR)
        kenar = kapsa(govde + 2.6)
        pr = np.where((y < y0 + 22)[..., None], np.asarray((240, 210, 140) if isik else (222, 186, 108), np.float32),
                      np.asarray((214, 176, 94) if isik else (184, 146, 72), np.float32))
        t.boya(kenar, pr)
        zemin = tam((48, 52, 62), t)
        zemin = np.where((y < y0 + 42)[..., None], np.asarray((62, 66, 78), np.float32), zemin)
        zemin = np.where((y > y1 - 24)[..., None], np.asarray((38, 40, 49), np.float32), zemin)
        t.boya(kapsa(ic_d + 1.4), TOON_KONTUR)
        t.boya(ic, zemin)
        # iç çerçeve (düz): krem; ışıkta sarı
        t.boya(kapsa(np.abs(cer) - 2.2), cer_renk)
        # delikler: pirinç halka, koyu delik
        for cx in (x0 + DELIK_X, x1 - DELIK_X):
            t.boya(kapsa(daire(x, y, cx, DELIK_Y, 11.4)), TOON_KONTUR)
            t.boya(kapsa(daire(x, y, cx, DELIK_Y, 9.6)), (222, 186, 108))
            t.boya(kapsa(daire(x, y, cx, DELIK_Y, 6.2)), TOON_KONTUR)
        # emaye atmış küçük lekeler: koyu
        for (cx, cy, rx, ry) in lekeler:
            d = np.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2) - 1
            t.boya(kapsa(d * 5) * ic, TOON_KONTUR)
        # sert parlaklık: sol üstte kısa şerit + nokta; ışıkta daha açık ve sağda küçük yıldız
        par = (150, 158, 178) if isik else (104, 110, 128)
        t.boya(kapsa(yuvarlak_kutu(x, y, x0 + 64, y0 + 24, x0 + 112, y0 + 28.5, 2.2)) * ic, par)
        t.boya(kapsa(daire(x, y, x0 + 122, y0 + 26.2, 2.4)) * ic, par)
        if isik:
            sx, sy = x1 - 66, y0 + 24
            yildiz = np.minimum(np.abs(x - sx) * 0.55 + np.abs(y - sy) * 2.6, np.abs(x - sx) * 2.6 + np.abs(y - sy) * 0.55) - 4.2
            t.boya(kapsa(yildiz) * ic, (255, 236, 176))
        return t.kaydet("tabela_toon_isik" if isik else "tabela_toon")

    # ---- klasik
    g = bulanik(kapsa(yuvarlak_kutu(x, y, x0 + 3, y0 + 7, x1 + 3, y1 + 8, 24)), 5)
    t.boya(g, (8, 6, 6), 0.62)
    # pirinç kenar: dökme levhanın kenarı (üstü açık, altı koyu), en dışta ince koyu çizgi
    t.boya(kap, (30, 24, 18))
    kenar = kapsa(govde + 1.1)
    pr = karis(np.asarray(PIRINC_ACIK, np.float32), np.asarray(PIRINC_KOYU, np.float32), (v ** 0.9)[..., None])
    if isik:
        pr = karis(pr, np.asarray((255, 222, 140), np.float32), 0.35)
    t.boya(kenar, pr)
    # kenarın iç dudağı: emayeye inen ince gölge
    t.boya(kapsa(np.abs(ic_d + 0.4) - 0.9), (40, 30, 18), 0.8)
    # emaye: antrasit, dikey geçiş, kenara doğru koyulaşan bombe, ince tane ve hafif bulut (eski emaye)
    zemin = karis(np.asarray(ANTRASIT_UST, np.float32), np.asarray(ANTRASIT_ALT, np.float32), (v ** 1.15)[..., None])
    if isik:
        zemin = zemin + np.asarray((6, 5, 2), np.float32)
    kenar_k = np.clip(1 + ic_d / 18, 0, 1)   # kenara 18 px kala koyulaşır
    zemin = zemin * (1 - 0.28 * kenar_k[..., None])
    tane = gurultu(TABELA_H, TABELA_W, 1.4, rng)
    bulut = gurultu(TABELA_H, TABELA_W, 18.0, rng)
    zemin = zemin * (0.965 + 0.05 * tane[..., None]) * (0.95 + 0.08 * bulut[..., None])
    t.boya(ic, zemin)
    # krem (ışıkta sarı) iç çerçeve: ince, hafif kabarık (üstü açık, altı biraz koyu); ışıkta etrafına yumuşak ışıma
    cer_k = kapsa(np.abs(cer) - 1.8)
    if isik:
        isima = bulanik(kapsa(np.abs(cer) - 1.8), 4.0)
        t.boya(isima * ic, SARI, 0.40)
    ust_r = np.asarray(cer_renk, np.float32)
    cr = karis(np.minimum(ust_r * 1.06, 255), ust_r * 0.80, v[..., None])
    t.boya(kapsa(np.abs(kaydir(cer, 0, 0.8)) - 1.8) * ic, (14, 12, 12), 0.45)   # altına ince gölge
    t.boya(cer_k * ic, cr)
    # delikler: pirinç halka (kubbeli) + koyu delik (zincir halkası üstüne gelir)
    for cx in (x0 + DELIK_X, x1 - DELIK_X):
        t.boya(bulanik(kapsa(daire(x, y, cx + 0.5, DELIK_Y + 1.2, 11)), 1.0), (10, 8, 6), 0.6)
        r = daire(x, y, cx, DELIK_Y, 10.4)
        hal = karis(np.asarray((242, 216, 150), np.float32), np.asarray((128, 92, 40), np.float32),
                    np.clip((y - DELIK_Y + 10) / 20, 0, 1)[..., None])
        t.boya(kapsa(r), hal)
        t.boya(kapsa(daire(x, y, cx, DELIK_Y + 0.6, 6.4)), (12, 10, 10))
        t.boya(kapsa(np.abs(daire(x, y, cx, DELIK_Y, 8.6)) - 0.6) * (y < DELIK_Y - 3), (255, 244, 210), 0.55)
    # aşınma: emaye atmış lekeler (demir görünür, kenarında açık kırık halka) ve köşelerde ince kılcal çizikler
    for (cx, cy, rx, ry) in lekeler:
        d = np.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2) - 1
        t.boya(kapsa(d * 6 - 0.7) * ic, (150, 150, 152), 0.55)
        t.boya(kapsa(d * 6) * ic, DEMIR)
    for (ax, ay, bx, by) in ((x0 + 20, y1 - 30, x0 + 44, y1 - 22), (x1 - 52, y0 + 22, x1 - 30, y0 + 30),
                             (x1 - 58, y1 - 26, x1 - 40, y1 - 31)):
        cz, _ = segment_mesafe(x, y, ax, ay, bx, by)
        t.boya(kapsa(cz - 0.35) * ic, (120, 122, 128), 0.35)
    # emaye parlaması: üstte yumuşak geniş bant, sol üst köşede yuvarlağı izleyen keskin parıltı, altta ince yansıma
    bant = np.clip(1 - np.abs((y - (y0 + 27)) / 15), 0, 1) ** 2
    t.boya(bant * ic, (255, 250, 236), 0.10 if not isik else 0.15)
    yay = yuvarlak_kutu(x, y, x0 + 9, y0 + 9, x1 - 9, y1 - 9, 17)
    yay_k = kapsa(np.abs(yay) - 1.4) * np.clip(1 - ((x - (x0 + 34)) ** 2 / 900 + (y - (y0 + 26)) ** 2 / 500), 0, 1) * (y < y0 + 40)
    t.boya(bulanik(yay_k, 0.6) * ic, (255, 255, 255), 0.55)
    par = bulanik(kapsa(yuvarlak_kutu(x, y, x0 + 64, y0 + 21, x0 + 116, y0 + 26, 2.5)), 2.2)
    t.boya(par * ic, (255, 255, 255), 0.20 if not isik else 0.32)
    t.boya(bulanik(kapsa(np.abs(yuvarlak_kutu(x, y, x0 + 26, y1 - 14, x1 - 26, y1 - 9, 2.5)) - 0.5), 1.0) * ic,
           (200, 206, 220), 0.10)
    if isik:
        # sağ üstte küçük dört kollu parıltı (fareyle ışık vuruyor)
        sx, sy = x1 - 64, y0 + 24
        kol = np.minimum(np.abs(x - sx) * 0.5 + np.abs(y - sy) * 3.0, np.abs(x - sx) * 3.0 + np.abs(y - sy) * 0.5) - 4.6
        t.boya(bulanik(kapsa(kol), 0.5) * ic, (255, 246, 214), 0.85)
        t.boya(bulanik(kapsa(daire(x, y, sx, sy, 3.2)), 2.5) * ic, (255, 236, 170), 0.6)
    return t.kaydet("tabela_isik" if isik else "tabela")


# ---------------------------------------------------------------------------------------------------------------- zincir
# Eskimiş pirinç (tabelanın kenarı ve çekmece etiketlerinin çerçevesiyle aynı aile); toon'da düz pirinç, lacivert kontur.

ZINCIR_W, ZINCIR_H = 30, 150


def zincir(toon):
    t = Tuval(ZINCIR_W, ZINCIR_H)
    x, y = t.x, t.y
    cx = ZINCIR_W / 2
    # halkalar: aşağıdan yukarı; en alttaki tabelanın deliğine girer (merkezi alttan 13 px). Dik (oval) ve yan (ince) sırayla.
    halka_boy = 22.0
    for i in range(12):
        cy = ZINCIR_H - 13 - i * (halka_boy - 6)
        if cy < -halka_boy:
            break
        if i % 2 == 0:
            d = np.sqrt(((x - cx) / 7.5) ** 2 + ((y - cy) / (halka_boy / 2)) ** 2) - 1
            hal = np.abs(d * 7.5) - 2.6
        else:
            hal = yuvarlak_kutu(x, y, cx - 2.6, cy - halka_boy / 2, cx + 2.6, cy + halka_boy / 2, 2.6)
        if toon:
            t.boya(kapsa(hal - 1.8), LACIVERT)
            t.boya(kapsa(hal), (176, 144, 80))
            t.boya(kapsa(hal + 1.4) * (x < cx - 0.5), (226, 196, 128))
        else:
            sol = np.clip((x - (cx - 8)) / 16, 0, 1)
            renk = karis(np.asarray((222, 194, 132), np.float32), np.asarray((92, 70, 40), np.float32), sol[..., None])
            t.boya(kapsa(hal + 0.2), (34, 26, 18))
            t.boya(kapsa(hal + 0.9), renk)
            t.boya(kapsa(hal + 1.9) * (x < cx - 2.5), (255, 240, 200), 0.35)
    return t.kaydet("zincir_toon" if toon else "zincir")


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

def onizleme(yol):
    """Görsellerin kâğıt üstünde, USS'teki ölçek ve renklerle kaba önizlemesi (yalnız göz kontrolü için)."""
    W, H = 1100, 760
    img = Image.new("RGBA", (W, H), (246, 240, 226, 255))

    def yukle(ad):
        return Image.open(os.path.join(CIKTI, ad + ".png")).convert("RGBA")

    def dokuz(ad, w, h, sl, ust, sag, alt, olcek, tint=None):
        """9 dilimli germe (Unity -unity-slice-*: dilimler görselin pikseli, olcek: -unity-slice-scale)."""
        im = yukle(ad)
        if tint is not None:
            arr = np.asarray(im, np.float32)
            arr[..., :3] *= np.asarray(tint[:3], np.float32) / 255.0
            if len(tint) > 3:
                arr[..., 3] *= tint[3]
            im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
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

    for satir, toon in enumerate((False, True)):
        oy = satir * 380
        s = "_toon" if toon else ""
        tb = dokuz("tabela" + s, 190, 63, 70, 44, 70, 44, 0.45)
        zn = yukle("zincir" + s).resize((12, 60), Image.LANCZOS)
        img.alpha_composite(tb, (20, oy + 40))
        img.alpha_composite(zn, (20 + round(54 * 0.45) - 6, oy + 40 + round(34 * 0.45) - 51))
        img.alpha_composite(zn, (20 + 190 - round(54 * 0.45) - 6, oy + 40 + round(34 * 0.45) - 51))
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
    yazilan = [fosfor(), tik()]
    for toon in (False, True):
        yazilan += [tabela(toon), tabela(toon, isik=True), zincir(toon), bant(toon), ray(toon), topuz(toon), tus(toon)]
    print("AyarlarKontrol: " + ", ".join(yazilan))
    if "--onizleme" in sys.argv:
        onizleme(sys.argv[sys.argv.index("--onizleme") + 1])


if __name__ == "__main__":
    main()
