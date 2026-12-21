# -*- coding: utf-8 -*-
"""
Ayarlar ekranının (atölye sahnesi, ayar defterinin kâğıt sayfası) kontrol görselleri. Render yok: numpy + PIL ile çizilir.
Çıktı: Resources/UI/AyarlarKontrol/ (AyarlarSahne.uss ve AyarlarToon.uss kullanır). Her görselin klasik (yumuşak gölgeli) ve
toon (düz renk, sert kademe, lacivert kontur) hali var; "_toon" ekli olan toon'unki.

  tabela(.png / _toon)   "← Ana menü": duvardaki çiviye iple asılı, elle kesilmiş küçük huş kontrplak levha (yatay damar,
                         budak, zımparalı pah, kurşun kalem kılavuz çizgileri, çizik ve çentikler, deliklerde jüt ip düğümleri).
                         9 dilim: sol / sağ 80, üst / alt 50 (USS'te ölçek 0.4). Fare üstü hali ayrı görsel değil: USS boya
                         çarpanı + koddan kalkma / sallanma (UiAyarlarTabela.cs).
  tabela_golge(.png) / tabela_toon_golge   levhanın duvara düşen gölgesi (ayrı öğe: kalkınca kayar). 9 dilim: 80'er.
  ip(.png / _toon)       bükülü jüt ip parçası (yatay; koddan çividen deliğe uzatılıp döndürülür).
  civi(.png / _toon)     duvardaki çelik çivi ve ipin ona dolanan ilmeği (asılma noktası görselin ortası).
  bant(.png / _toon)     bölüm başlığı: deftere yapıştırılmış kâğıt bant (yırtık uçlu). 9 dilim: sol / sağ 30.
  fosfor.png             seçili öğenin fosforlu kalem sürüşü: BEYAZ maske (rengi USS'te tint ile). 9 dilim: sol / sağ 30.
  tik.png                onay kutusundaki tükenmez kalem tiki: BEYAZ maske (rengi USS'te).
  ray(.png / _toon)      kaydırıcının metal rayı (oluklu çelik çubuk, uçlarında vida). 9 dilim: sol / sağ 40.
  topuz(.png / _toon)    kaydırıcının tutamağı: mikser fader başlığı (sarı-turuncu, tırtıklı, beyaz çizgi).
  tus(.png / _toon)      klavye tuşu (keycap): açık gri, rengi USS'te tint ile (normal krem, dinlenirken sarı). 9 dilim: sol / sağ
                         26, üst 20, alt 40.

Kullanım (repo kökünden): python3 Tools/ayarlar_kontrol_gorselleri.py [--onizleme /tmp/onizleme.png]
    [--tabela-onizleme /tmp/tabela.png [klasik_ekran.jpg toon_ekran.jpg]]   tabela yakından + (verilirse) ekran görüntüsünde yerinde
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


# ---------------------------------------------------------------------------------------------------------------- kontrplak tabela
# "← Ana menü": duvardaki çiviye jüt iple asılı, elle kesilmiş küçük huş kontrplak levha (sahnedeki delikli panoların ve
# tezgâhın ahşabıyla aynı aile; yazı USS'te, koyu boya). Parçalar ayrı görseller (UiAyarlarTabela.cs yerleştirir): levha
# (9 dilim), duvara düşen gölgesi (9 dilim; fare üstünde kayar), ip (çividen iki deliğe V; koddan döndürülür), çivi.
# Işık sahnedeki gibi sağ üstten: pahın üst / sağ kenarı açık, alt / sol kenarı koyu, gölge sol alta.

TABELA_W, TABELA_H = 440, 130          # USS'te ölçek 0.4: 176 × 52 (yazıya göre ortası uzar)
TB = (4, 3, 436, 127)                  # levhanın yüzü: sol / üst / sağ / alt
TB_R = 13                              # köşe yuvarlağı
DELIK_X, DELIK_Y = 36, 27              # ip deliği: kenardan / üstten (USS'te 14.4 / 10.8 px)
ISIK = (0.50, -0.86)                   # ışığın geldiği yön (x sağa, y aşağı): sağ üst

HUS_ACIK = (236, 204, 152)
HUS_KOYU = (186, 140, 88)
BOYA = (52, 42, 40)                    # şablon boyası / kurşun kalem
JUT_ACIK = (214, 180, 122)
JUT_KOYU = (124, 92, 52)
CELIK_ACIK = (232, 234, 238)
CELIK_KOYU = (78, 80, 90)

TOON_AHSAP = (236, 192, 124)
TOON_AHSAP_ACIK = (250, 218, 158)
TOON_AHSAP_KOYU = (204, 152, 90)
TOON_JUT = (226, 186, 120)
TOON_JUT_KOYU = (178, 132, 76)


def gurultu2(h, w, ox, oy, rng):
    """Yönlü değer gürültüsü (0–1): hücre ox × oy çıktı pikseli (ahşap damarı için yatayda uzun)."""
    gh, gw = int(h / oy) + 3, int(w / ox) + 3
    g = rng.random((gh, gw)).astype(np.float32)
    img = Image.fromarray((g * 255).astype(np.uint8)).resize((int((w + ox * 3) * SS), int((h + oy * 3) * SS)), Image.BICUBIC)
    return np.asarray(img, np.float32)[: h * SS, : w * SS] / 255.0


def ip_boya(t, ax, ay, bx, by, r, toon, rng=None, kontur=True, zemin=None):
    """Tuvale bükülü jüt ip parçası (ax, ay) → (bx, by), yarıçap r. zemin: yalnız bu kaplamanın içinde (0–1) boyanır."""
    x, y = t.x, t.y
    vx, vy = bx - ax, by - ay
    L = max(1e-3, float(np.hypot(vx, vy)))
    d, h = segment_mesafe(x, y, ax, ay, bx, by)
    s = h * L
    yan = ((x - ax) * (-vy) + (y - ay) * vx) / L          # eksene dik, işaretli
    m = 1.0 if zemin is None else zemin
    if toon:
        if kontur:
            t.boya(kapsa(d - r - 2.4) * m, LACIVERT)
        t.boya(kapsa(d - r) * m, TOON_JUT)
        # büküm: eğik koyu çizgiler (sert)
        bukum = np.sin((s + yan * 1.1) * 2 * np.pi / (r * 3.4))
        t.boya(kapsa(d - r) * (bukum > 0.55) * m, TOON_JUT_KOYU)
        return
    if kontur:
        t.boya(kapsa(d - r - 0.7) * m, (58, 40, 22), 0.75)
    # ışık: ipin üst / sağ yanı açık (silindir)
    nx, ny = -vy / L, vx / L
    isik = np.clip(yan / r, -1, 1) * (nx * ISIK[0] + ny * ISIK[1])
    renk = karis(np.asarray(JUT_KOYU, np.float32), np.asarray(JUT_ACIK, np.float32), np.clip(0.55 + 0.5 * isik, 0, 1)[..., None])
    # büküm olukları ve lif tanesi
    bukum = 0.5 + 0.5 * np.sin((s + yan * 1.1) * 2 * np.pi / (r * 3.4))
    renk = renk * (0.74 + 0.26 * bukum[..., None] ** 0.7)
    if rng is not None:
        renk = renk * (0.90 + 0.18 * gurultu(t.h, t.w, 0.9, rng)[..., None])
    t.boya(kapsa(d - r, 0.9) * m, renk)


def tabela_sdf(x, y, rng):
    """Levhanın işaretli mesafesi: elle kesilmiş (kenarı çok hafif dalgalı)."""
    x0, y0, x1, y1 = TB
    dalga = (gurultu2(TABELA_H, TABELA_W, 60.0, 60.0, rng) - 0.5) * 1.1
    return yuvarlak_kutu(x, y, x0, y0, x1, y1, TB_R) + dalga


def tabela(toon):
    """Levha. 9 dilim: sol / sağ 80, üst / alt 50 (delikler, ip düğümleri, budak ve çentikler köşe dilimlerinde; ortada yalnız
    yatay damar ve kalem çizgileri: uzayınca bozulmaz)."""
    # doku kendi üretecinden; eski emaye tabela ortak RNG'den bir tane çekiyordu: sonraki görseller (bant, ray…) değişmesin
    rng = np.random.default_rng(1223)
    if not toon:
        RNG.random((int(140 / 1.5) + 3, int(420 / 1.5) + 3))
    t = Tuval(TABELA_W, TABELA_H)
    x, y = t.x, t.y
    x0, y0, x1, y1 = TB
    govde = tabela_sdf(x, y, rng)
    kap = kapsa(govde)
    delikler = ((x0 + DELIK_X, float(DELIK_Y), -1), (x1 - DELIK_X, float(DELIK_Y), 1))
    # köşe dilimlerinde kalan çentikler (kenardan kopmuş küçük kıymıklar): (cx, cy, rx, ry)
    centikler = ((x0 + 0.5, y1 - 30, 2.4, 5.5), (x1 - 46, y1 + 1.0, 7.0, 2.6), (x1 + 0.2, y0 + 44, 2.0, 4.0))
    for (cx, cy, rx, ry) in centikler:
        govde = np.maximum(govde, (1 - np.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2)) * min(rx, ry))
    if toon:
        kap = kapsa(govde)
        t.boya(kap, LACIVERT)
        ic = kapsa(govde + 3.0)
        renk = tam(TOON_AHSAP, t)
        renk = np.where((y < y0 + 20)[..., None], np.asarray(TOON_AHSAP_ACIK, np.float32), renk)
        renk = np.where((y > y1 - 22)[..., None], np.asarray(TOON_AHSAP_KOYU, np.float32), renk)
        t.boya(ic, renk)
        # damar: birkaç düz, koyu fırça çizgisi (yatay; uçları köşe dilimlerinde biter ya da boydan boya gider)
        damar = np.asarray((196, 146, 86), np.float32)
        for (ax, bx, cy, k) in ((x0 + 12, x0 + 30, y0 + 58, 1.4), (x0 + 58, x1 - 58, y0 + 30, 1.2), (x1 - 34, x1 - 12, y0 + 66, 1.4),
                                (x0 + 64, x1 - 30, y1 - 24, 1.2), (x1 - 58, x1 - 34, y1 - 34, 1.3), (x0 + 12, x0 + 26, y0 + 76, 1.3)):
            t.boya(kapsa(yuvarlak_kutu(x, y, ax, cy - k, bx, cy + k, k)) * ic, damar)
        # budak (sol alt köşe): iç içe iki düz halka
        bx_, by_ = x0 + 40, y1 - 27
        bd = np.sqrt(((x - bx_) / 9.0) ** 2 + ((y - by_) / 6.0) ** 2)
        t.boya(kapsa((bd - 1.0) * 6) * ic, damar)
        t.boya(kapsa((bd - 0.52) * 6) * ic, (150, 100, 58))
        # üst kenarda açık pah çizgisi
        t.boya(kapsa(np.abs(govde + 5.2) - 1.1) * (y < y0 + 12) * (x > x0 + 16) * (x < x1 - 16), (255, 238, 196))
        # delik + düğüm
        for (cx, cy, yon) in delikler:
            ip_boya(t, cx + yon * 1.0, cy + 4, cx + yon * 4.0, cy + 22, 3.4, True)     # sarkan uç
            # düğüm: üst üste iki yumak (kontur aralarından geçer)
            for (ex, ey, rr) in ((yon * 1.5, 4.5, 5.6), (-yon * 0.8, -2.0, 6.8)):
                dg = daire(x, y, cx + ex, cy + ey, rr)
                t.boya(kapsa(dg - 2.4), LACIVERT)
                t.boya(kapsa(dg), TOON_JUT)
                t.boya(kapsa(dg) * (y > cy + ey + rr * 0.35), TOON_JUT_KOYU)
        return t.kaydet("tabela_toon")

    # ---- klasik: huş kontrplak
    kap = kapsa(govde)
    v = np.clip((y - y0) / (y1 - y0), 0, 1)
    # damar: soyma kaplamanın geniş, dalgalı bantları + ince uzun lifler + gözenek çizgicikleri (hepsi yatay)
    egri = gurultu2(TABELA_H, TABELA_W, 150.0, 30.0, rng)
    egri2 = gurultu2(TABELA_H, TABELA_W, 60.0, 12.0, rng)
    u = y + 26.0 * (egri - 0.5) + 7.0 * (egri2 - 0.5)
    bant = 0.5 + 0.5 * np.sin(u * 2 * np.pi / 21.0)
    bant = bant ** 2.2
    bant2 = 0.5 + 0.5 * np.sin(u * 2 * np.pi / 7.3 + 1.7)
    lif = gurultu2(TABELA_H, TABELA_W, 70.0, 1.1, rng)
    lif2 = gurultu2(TABELA_H, TABELA_W, 26.0, 0.7, rng)
    gozenek = np.clip((gurultu2(TABELA_H, TABELA_W, 7.0, 0.8, rng) - 0.74) * 6, 0, 1)
    bulut = gurultu2(TABELA_H, TABELA_W, 120.0, 40.0, rng)
    koyuluk = 0.46 * bant + 0.10 * bant2 + 0.20 * (lif - 0.5) * 2 + 0.10 * (lif2 - 0.5) * 2 + 0.26 * (bulut - 0.5) * 2
    # budak (sol alt köşe diliminde): damar çevresinden dolanır
    bx_, by_ = x0 + 40, y1 - 27
    bd = np.sqrt(((x - bx_) / 9.5) ** 2 + ((y - by_) / 6.2) ** 2)
    halka = 0.5 + 0.5 * np.sin(bd * 11.0)
    budak_k = np.clip(1.6 - bd, 0, 1)
    koyuluk = koyuluk * (1 - budak_k) + (0.55 + 0.5 * halka) * budak_k
    renk = karis(np.asarray(HUS_ACIK, np.float32), np.asarray(HUS_KOYU, np.float32), np.clip(0.26 + 0.66 * koyuluk, 0, 1)[..., None])
    renk = renk * (1 - 0.16 * gozenek[..., None])
    t_budak = np.clip(1.0 - bd, 0, 1) ** 0.6
    renk = karis(renk, np.asarray((104, 66, 36), np.float32), (0.80 * t_budak)[..., None])
    # ortam: yukarısı (çiviye yakın, lambaya dönük) biraz açık, aşağısı sıcak koyu; kullanılmaktan kenarlarda kir
    renk = renk * (1.05 - 0.13 * v[..., None] ** 1.3)
    kir = np.clip(1 + govde / 22.0, 0, 1) ** 2 * (0.5 + 0.8 * gurultu2(TABELA_H, TABELA_W, 30.0, 14.0, rng))
    renk = karis(renk, np.asarray((120, 84, 52), np.float32), (0.20 * kir)[..., None])
    # kurşun kalemle çizilmiş yazı kılavuzları (boydan boya, yer yer silik): şablonla boyamadan önce cetvelle çekilmiş
    for (cy, guc) in ((y0 + 38.0, 0.26), (y0 + 88.0, 0.32)):
        silik = np.clip((gurultu2(TABELA_H, TABELA_W, 34.0, 3.0, rng) - 0.30) * 3, 0, 1)
        cz = kapsa(np.abs(y - cy - 0.6 * np.sin(x / 90.0)) - 0.55, 0.9) * (x > x0 + 16) * (x < x1 - 12)
        renk = karis(renk, np.asarray((84, 78, 82), np.float32), (cz * silik * guc)[..., None])
    # şablon boyasından kalma minik sıçramalar (sağ üst köşe diliminde)
    for (cx, cy, r) in ((x1 - 62, y0 + 20, 1.7), (x1 - 55, y0 + 25, 1.0), (x1 - 66, y0 + 27, 0.8), (x0 + 70, y1 - 14, 1.2)):
        renk = karis(renk, np.asarray(BOYA, np.float32), (kapsa(daire(x, y, cx, cy, r), 0.9) * 0.7)[..., None])
    # ince çizikler (köşe dilimlerinde)
    for (ax, ay, bx, by) in ((x1 - 70, y1 - 22, x1 - 34, y1 - 30), (x0 + 58, y0 + 12, x0 + 76, y0 + 17), (x1 - 30, y0 + 58, x1 - 16, y0 + 80)):
        cz, _ = segment_mesafe(x, y, ax, ay, bx, by)
        renk = karis(renk, np.asarray((250, 226, 184), np.float32), (kapsa(cz - 0.4, 0.8) * 0.55)[..., None])
        cz2, _ = segment_mesafe(x, y, ax, ay + 1.1, bx, by + 1.1)
        renk = karis(renk, np.asarray((120, 84, 50), np.float32), (kapsa(cz2 - 0.4, 0.8) * 0.35)[..., None])
    # zımparalanmış pah: kenardan 6 px içeri, yüzeyin eğimi ışığa göre açılır / koyulaşır; pahta ham (açık) ahşap
    gy, gx = np.gradient(govde)
    n = np.sqrt(gx ** 2 + gy ** 2) + 1e-6
    isik = (gx / n) * ISIK[0] + (gy / n) * ISIK[1]
    pah = np.clip(1 + govde / 6.5, 0, 1) ** 1.6
    renk = karis(renk, np.asarray((244, 216, 170), np.float32), (0.28 * pah)[..., None])
    renk = renk * (1 + (0.30 * np.clip(isik, 0, 1) - 0.42 * np.clip(-isik, 0, 1))[..., None] * pah[..., None])
    # kontrplağın katmanları pahın alt / sol yanında ince koyu çizgi olarak görünür
    kat = kapsa(np.abs(govde + 2.6) - 0.5, 0.8) * np.clip(-isik, 0, 1)
    renk = karis(renk, np.asarray((98, 64, 36), np.float32), (0.55 * kat)[..., None])
    t.boya(kapsa(govde - 0.5), (46, 30, 18), 0.85)            # en dışta ince koyu çizgi (duvarla temas)
    t.boya(kapsa(govde + 0.5), np.clip(renk, 0, 255))
    # üst pahta keskin ışık çizgisi
    t.boya(kapsa(np.abs(govde + 1.8) - 0.6, 0.9) * np.clip(isik, 0, 1) ** 2, (255, 246, 222), 0.55)
    # delikler ve ip düğümleri: ip arkadan gelir, delikten öne çıkar, düğümlenir; ucu sarkar
    for (cx, cy, yon) in delikler:
        # matkabın kaldırdığı kıymık: deliğin çevresinde açık halka, içi koyu
        t.boya(kapsa(np.abs(daire(x, y, cx, cy, 9.0)) - 1.3, 1.2), (250, 226, 180), 0.55)
        t.boya(kapsa(daire(x, y, cx, cy, 8.4)), (30, 20, 14))
        t.boya(kapsa(daire(x, y, cx + 0.8, cy + 1.2, 7.0)), (12, 8, 6))
        # düğümün levhaya gölgesi (sol alta)
        t.boya(bulanik(kapsa(daire(x, y, cx - 3.5, cy + 6.5, 10.5)), 2.2) * kapsa(govde + 1), (40, 24, 10), 0.55)
        t.boya(bulanik(kapsa(segment_mesafe(x, y, cx - 3, cy + 6, cx + yon * 3.5 - 3, cy + 27)[0] - 3.6), 1.6) * kapsa(govde + 1), (40, 24, 10), 0.40)
        # sarkan uç: hafif eğri, ucu saçaklı
        ip_boya(t, cx + yon * 0.5, cy + 4, cx + yon * 3.5, cy + 15, 3.3, False, rng)
        ip_boya(t, cx + yon * 3.5, cy + 15, cx + yon * 3.0, cy + 23, 3.2, False, rng, kontur=True)
        for k in range(5):
            aci = np.pi / 2 + (k - 2) * 0.24 + (0.1 if yon > 0 else -0.1)
            ex, ey = cx + yon * 3.0 + np.cos(aci) * 7.5, cy + 23 + np.sin(aci) * 7.5
            sd, _ = segment_mesafe(x, y, cx + yon * 3.0 + (k - 2) * 1.2, cy + 23, ex, ey)
            t.boya(kapsa(sd - 0.55, 0.9), (196, 160, 104), 0.9)
        # düğüm: üst üste üç sarım
        ip_boya(t, cx - 6.5, cy + 4.5, cx + 6.5, cy - 2.5, 3.6, False, rng)
        ip_boya(t, cx - 5.5, cy - 3.5, cx + 5.5, cy + 5.0, 3.6, False, rng)
        ip_boya(t, cx - 2.0, cy - 6.5, cx + 1.5, cy - 1.0, 3.4, False, rng)
        # düğümde küçük parlaklık
        t.boya(bulanik(kapsa(daire(x, y, cx + 2.5, cy - 3.5, 2.2)), 1.2), (255, 236, 190), 0.35)
    return t.kaydet("tabela")


# ---------------------------------------------------------------------------------------------------------------- tabelanın gölgesi
GOLGE_W, GOLGE_H = 220, 190


def tabela_golge(toon):
    """Levhanın duvara düşen gölgesi (ayrı öğe: fare üstünde levha kalkınca kayar ve açılır). 9 dilim: sol / sağ 80, üst / alt
    80; levhanın yüzü görselde 30 px içeride (USS'te 12 px taşar)."""
    t = Tuval(GOLGE_W, GOLGE_H)
    x, y = t.x, t.y
    d = yuvarlak_kutu(x, y, 30, 30, GOLGE_W - 30, GOLGE_H - 30, TB_R)
    if toon:
        t.boya(kapsa(d), LACIVERT, 0.34)
        return t.kaydet("tabela_toon_golge")
    # yakın (keskin, koyu) + uzak (yaygın) iki katman: nesne duvara yakın duruyor
    a = 0.55 * bulanik(kapsa(d + 2.0), 3.5) + 0.45 * bulanik(kapsa(d + 4.0), 9.0)
    t.boya(a, (16, 10, 14), 0.78)
    return t.kaydet("tabela_golge")


# ---------------------------------------------------------------------------------------------------------------- ip ve çivi
IP_W, IP_H = 256, 24          # yatay ip parçası; koddan boyu ayarlanıp döndürülür (USS'te yükseklik 9.6 px)
CIVI = 64                     # çivi + ipin çiviye dolanan ilmeği (USS'te 25.6 px)


def ip(toon):
    rng = np.random.default_rng(77)
    t = Tuval(IP_W, IP_H)
    x, y = t.x, t.y
    cy = IP_H / 2 - 1.5
    if not toon:
        # duvara düşen ince gölge
        g, _ = segment_mesafe(x, y, -20, cy + 5.5, IP_W + 20, cy + 5.5)
        t.boya(bulanik(kapsa(g - 2.6), 1.6), (16, 10, 14), 0.42)
        # dışarı fırlamış lifler
        for k in range(26):
            ax = rng.uniform(4, IP_W - 4)
            yon = 1 if rng.random() < 0.5 else -1
            boy = rng.uniform(2.5, 5.5)
            egim = rng.uniform(-3.5, 3.5)
            sd, _ = segment_mesafe(x, y, ax, cy + yon * 2.2, ax + egim, cy + yon * (2.6 + boy))
            t.boya(kapsa(sd - 0.35, 0.8), (206, 172, 116), 0.75)
    ip_boya(t, -20, cy, IP_W + 20, cy, 3.3 if not toon else 3.2, toon, None if toon else rng)
    return t.kaydet("ip_toon" if toon else "ip")


def civi(toon):
    rng = np.random.default_rng(78)
    t = Tuval(CIVI, CIVI)
    x, y = t.x, t.y
    cx, cy = CIVI / 2, CIVI / 2          # çivinin gövdesi (ipin asıldığı nokta): görselin ortası
    hx, hy = cx + 1.5, cy - 4.5          # çivi başı: yukarı eğik çakılmış (baş biraz yukarıda)
    ilmek = np.abs(np.sqrt(((x - cx) / 9.5) ** 2 + ((y - cy - 5.0) / 8.0) ** 2) - 1) * 8.6
    if toon:
        t.boya(kapsa(daire(x, y, hx - 5, hy + 8, 9.5)), LACIVERT, 0.42)
        t.boya(kapsa(ilmek - 3.4 - 2.4), LACIVERT)
        t.boya(kapsa(ilmek - 3.4), TOON_JUT)
        aci = np.arctan2(y - cy - 5.0, x - cx)
        t.boya(kapsa(ilmek - 3.4) * (np.sin(aci * 9) > 0.5), TOON_JUT_KOYU)
        t.boya(kapsa(daire(x, y, hx, hy, 10.4)), LACIVERT)
        t.boya(kapsa(daire(x, y, hx, hy, 8.0)), (176, 182, 204))
        t.boya(kapsa(daire(x, y, hx + 1.6, hy - 1.8, 5.0)), (224, 228, 242))
        return t.kaydet("civi_toon")
    # gölgeler: çivi başı ve ilmek duvara (sol alta)
    t.boya(bulanik(kapsa(daire(x, y, hx - 4.5, hy + 8.5, 8.5)), 3.0), (16, 10, 14), 0.60)
    g_ilmek = np.abs(np.sqrt(((x - cx + 2.5) / 9.5) ** 2 + ((y - cy - 10.0) / 8.0) ** 2) - 1) * 8.6
    t.boya(bulanik(kapsa(g_ilmek - 3.0), 1.8), (16, 10, 14), 0.40)
    # ilmek: ipin çiviye dolanan halkası (ağırlıkla aşağı çekilmiş: çivinin altına sarkar)
    t.boya(kapsa(ilmek - 3.3 - 0.7), (58, 40, 22), 0.75)
    aci = np.arctan2(y - cy - 5.0, x - cx)
    rad = (np.sqrt(((x - cx) / 9.5) ** 2 + ((y - cy - 5.0) / 8.0) ** 2) - 1) * 8.6          # içeri −, dışarı +
    nx, ny = np.cos(aci), np.sin(aci)
    isik = np.clip(rad / 3.3, -1, 1) * (nx * ISIK[0] + ny * ISIK[1])
    renk = karis(np.asarray(JUT_KOYU, np.float32), np.asarray(JUT_ACIK, np.float32), np.clip(0.55 + 0.5 * isik, 0, 1)[..., None])
    bukum = 0.5 + 0.5 * np.sin(aci * 13 + rad * 0.5)
    renk = renk * (0.74 + 0.26 * bukum[..., None] ** 0.7) * (0.90 + 0.18 * gurultu(CIVI, CIVI, 0.9, rng)[..., None])
    t.boya(kapsa(ilmek - 3.3, 0.9), renk)
    # çivi başının ilmeğe gölgesi
    t.boya(bulanik(kapsa(daire(x, y, hx - 2.0, hy + 4.0, 8.0)), 1.6) * kapsa(ilmek - 3.3), (30, 18, 8), 0.55)
    # çivi başı: çelik, hafif bombeli; çekiç izi; sağ üstte parlama
    r = daire(x, y, hx, hy, 8.2)
    t.boya(kapsa(r - 0.6), (26, 24, 28))
    uz = np.sqrt((x - hx - 2.6) ** 2 + (y - hy + 3.0) ** 2) / 11.0
    celik = karis(np.asarray(CELIK_ACIK, np.float32), np.asarray(CELIK_KOYU, np.float32), np.clip(uz, 0, 1)[..., None] ** 0.9)
    celik = celik * (0.92 + 0.14 * gurultu(CIVI, CIVI, 1.3, rng)[..., None])
    t.boya(kapsa(r), celik)
    # baştaki kareli diş izi (çekiç yüzü): çok hafif çapraz çizgiler
    iz = (np.sin((x + y) * 1.9) * np.sin((x - y) * 1.9)) > 0.55
    t.boya(kapsa(r + 2.0) * iz, (40, 40, 48), 0.22)
    t.boya(kapsa(np.abs(r + 1.2) - 0.5, 0.8) * (y < hy - 1) * (x > hx - 3), (255, 255, 255), 0.6)
    t.boya(bulanik(kapsa(daire(x, y, hx + 2.6, hy - 3.0, 1.8)), 1.0), (255, 255, 255), 0.75)
    return t.kaydet("civi")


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


# "← Ana menü" tabelasının USS / koddaki ölçüleri (px): AyarlarSahne.uss > ".ays-tabela…" ve UiAyarlarTabela.cs ile aynı tutulur
OZ_TAB_H, OZ_UST, OZ_CIVI_Y, OZ_DELIK_X, OZ_DELIK_Y, OZ_IP_H, OZ_CIVI, OZ_GOLGE_TASMA = 52.0, 20.0, 4.0, 14.4, 10.8, 9.6, 25.6, 12.0
OZ_YAZI_TIPI = os.path.join(KOK, "Resources", "Fonts", "ComicRelief-Bold.ttf")
OZ_OK_TIPI = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"   # "←" Comic Relief'te yok (oyunda yedek yazı tipinden gelir)


def tabela_ciz(metin, toon, k, durum="normal", aci=0.0):
    """Tabelayı oyundaki gibi kurar (gölge, ipler, levha, yazı, çivi), saydam zeminde. k: ekran pikseli / USS pikseli; durum:
    normal / ustunde / basili (UiAyarlarTabela.cs'deki kalkma 0 / 1 / −0,6); aci: sarkaç açısı (derece, saat yönü +).
    Döner: (resim, çivinin resimdeki x'i, y'si, levhanın USS genişliği)."""
    from PIL import ImageDraw, ImageFont
    s = "_toon" if toon else ""
    yazi = ImageFont.truetype(OZ_YAZI_TIPI, max(6, int(round(15.0 * k))))
    ok = ImageFont.truetype(OZ_OK_TIPI, max(6, int(round(14.2 * k)))) if os.path.exists(OZ_OK_TIPI) else yazi
    harfler, tpx = [], 0.0
    for kr in metin:
        f = ok if (kr in "←→" or not yazi.getmask(kr).getbbox()) and kr != " " else yazi
        harfler.append((kr, f, tpx))
        tpx += f.getlength(kr) + 0.4 * k
    W = max(150.0, tpx / k + 60.0)
    kalk = {"normal": 0.0, "ustunde": 1.0, "basili": -0.6}[durum]
    pay = 44.0
    cw, ch = int((W + 2 * pay) * k), int((OZ_UST + OZ_TAB_H + 2 * pay) * k)
    im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    ox, oy = pay * k, pay * k
    cx, cy = W / 2, OZ_CIVI_Y
    # gölge (duvarda kalır: kabın dönüşü geri alınır)
    gx, gy = -5.0 - 4.0 * kalk, 6.0 + 5.0 * kalk
    a = math.radians(aci)
    gx, gy = gx * math.cos(a) + gy * math.sin(a), -gx * math.sin(a) + gy * math.cos(a)
    g = dokuz(boya_carp(yukle("tabela" + s + "_golge"), (255, 255, 255), 1.0 - 0.24 * max(0.0, kalk)),
              int((W + 2 * OZ_GOLGE_TASMA) * k), int((OZ_TAB_H + 2 * OZ_GOLGE_TASMA) * k), 80, 80, 80, 80, 0.4 * k)
    im.alpha_composite(g, (int(ox + (gx - OZ_GOLGE_TASMA) * k), int(oy + (OZ_UST + gy - OZ_GOLGE_TASMA) * k)))
    # ipler: çividen deliklere (levhanın arkasında)
    dx, dy = W / 2 - OZ_DELIK_X, OZ_UST + OZ_DELIK_Y - cy
    boy, egim = math.hypot(dx, dy), math.degrees(math.atan2(dy, dx))
    par = yukle("ip" + s).resize((max(1, int(boy * k)), max(1, int(OZ_IP_H * k))), Image.LANCZOS)
    for yon in (-1, 1):
        kat = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        kat.alpha_composite(par, (int(ox + (cx - boy if yon < 0 else cx) * k), int(oy + (cy - 0.44 * OZ_IP_H) * k)))
        im.alpha_composite(kat.rotate(-yon * egim, resample=Image.BICUBIC, center=(ox + cx * k, oy + cy * k)))
    # levha (boya çarpanı USS'teki gibi) ve yazı
    if toon:
        tint = {"normal": (244, 238, 234), "ustunde": (255, 255, 255), "basili": (228, 220, 228)}[durum]
        renk = {"normal": (36, 26, 58), "ustunde": (112, 40, 52), "basili": (96, 32, 44)}[durum]
    else:
        tint = {"normal": (236, 230, 226), "ustunde": (255, 252, 244), "basili": (222, 214, 208)}[durum]
        renk = {"normal": (50, 38, 34), "ustunde": (108, 50, 24), "basili": (92, 40, 18)}[durum]
    im.alpha_composite(dokuz(yukle("tabela" + s), int(W * k), int(OZ_TAB_H * k), 80, 50, 80, 50, 0.4 * k, tint), (int(ox), int(oy + OZ_UST * k)))
    d = ImageDraw.Draw(im)
    tx = ox + (W * k - tpx) / 2
    kutu = yazi.getbbox("Ana")
    ty = oy + (OZ_UST + OZ_TAB_H / 2 + 0.5) * k - (kutu[1] + kutu[3]) / 2
    for (kr, f, xx) in harfler:
        kay = 0 if f is yazi else -0.5 * k
        if not toon:
            d.text((tx + xx, ty + kay + 1.0 * k), kr, font=f, fill=(255, 236, 200, 66))
        d.text((tx + xx, ty + kay), kr, font=f, fill=renk + (255,))
    # çivi
    cv = yukle("civi" + s).resize((int(OZ_CIVI * k), int(OZ_CIVI * k)), Image.LANCZOS)
    im.alpha_composite(cv, (int(ox + (cx - OZ_CIVI / 2) * k), int(oy + (cy - OZ_CIVI / 2) * k)))
    px, py = ox + cx * k, oy + cy * k
    olc = 1.0 + 0.03 * kalk
    if aci != 0.0 or olc != 1.0:
        # çivinin çevresinde dön + ölçekle (tek afin dönüşüm; PIL çıktıdan girdiye eşler)
        c, sn = math.cos(a) / olc, math.sin(a) / olc
        im = im.transform((cw, ch), Image.AFFINE, (c, sn, px - c * px - sn * py, -sn, c, py + sn * px - c * py), resample=Image.BICUBIC)
    return im, px, py, W


def eski_tabelayi_sil(img, kutu):
    """Ekran görüntüsündeki eski tabelayı çevresindeki duvarla doldurur (yalnız önizleme için; OpenCV)."""
    import cv2
    a = cv2.cvtColor(np.asarray(img.convert("RGB")), cv2.COLOR_RGB2BGR)
    m = np.zeros(a.shape[:2], np.uint8)
    m[kutu[1]:kutu[3], kutu[0]:kutu[2]] = 255
    a = cv2.inpaint(a, m, 9, cv2.INPAINT_TELEA)
    yum = cv2.GaussianBlur(a, (0, 0), 4)
    mm = cv2.GaussianBlur(m, (0, 0), 3)[..., None] / 255.0
    a = (a * (1 - mm) + yum * mm).astype(np.uint8)
    return Image.fromarray(cv2.cvtColor(a, cv2.COLOR_BGR2RGB)).convert("RGBA")


def tabela_onizleme(yol, ekran_klasik=None, ekran_toon=None, olcek=0.752, oyun_x=6, oyun_y=100, eski=(14, 100, 146, 172)):
    """"← Ana menü" tabelasının önizlemesi: (verilirse) gerçek ekran görüntülerinin üstünde yerinde (eski tabela silinir; olcek:
    görüntünün pikseli / USS pikseli, oyun_x / oyun_y: oyun alanının görüntüdeki sol üstü) + yakından normal / fare üstünde /
    basılı + uzun yazılı diller (9 dilim). Klasik üstte, toon altta."""
    from PIL import ImageDraw, ImageFont
    etiket = ImageFont.truetype(OZ_YAZI_TIPI, 19)
    kucuk = ImageFont.truetype(OZ_YAZI_TIPI, 15)
    G = 1456
    satirlar = []
    for toon, ekran in ((False, ekran_klasik), (True, ekran_toon)):
        ad = "TOON" if toon else "KLASİK"
        if ekran and os.path.exists(ekran):
            e = eski_tabelayi_sil(Image.open(ekran).convert("RGBA"), eski)
            tab, px, py, W = tabela_ciz("← Ana menü", toon, olcek)
            # kabın solu 28 px (ays-ust iç boşluğu), üstü 14 − 6 = 8 px; çivi kabın üst ortasından 4 px aşağıda
            e.alpha_composite(tab, (int(round(oyun_x + (28 + W / 2) * olcek - px)), int(round(oyun_y + (8 + OZ_CIVI_Y) * olcek - py))))
            kes = e.crop((0, oyun_y - 4, 728, oyun_y + 236)).resize((G, 480), Image.LANCZOS)
            kd = ImageDraw.Draw(kes)
            kd.rectangle((G - 470, 440, G, 480), fill=(20, 18, 22, 255))
            kd.text((G - 16, 450), ad + " · ekranda yerinde (2x büyütülmüş ekran görüntüsü)", font=kucuk, fill=(255, 220, 150, 255), anchor="ra")
            satirlar.append(kes)
        # yakın: duvar renginde zemin (sahnenin sol üst duvarı), hafif geçiş
        zem = np.zeros((330, G, 4), np.float32)
        gec = np.linspace(0, 1, G, dtype=np.float32)[None, :, None]
        zem[..., :3] = np.asarray((78, 70, 78), np.float32) * (1 - gec) + np.asarray((104, 94, 96), np.float32) * gec
        zem[..., 3] = 255
        zem = Image.fromarray(zem.astype(np.uint8), "RGBA")
        d = ImageDraw.Draw(zem)
        x = 250
        for durum, aci, yazi in (("normal", 0.0, "normal"), ("ustunde", 5.5, "fare üstünde: sallanır, kalkar, gölge kayar, yazı ısınır"),
                                 ("basili", -1.5, "basılı: duvara itilir")):
            tab, px, py, W = tabela_ciz("← Ana menü", toon, 2.5, durum, aci)
            zem.alpha_composite(tab, (int(x - px), int(40 - py)))
            d.text((x, 262), yazi, font=kucuk, fill=(255, 255, 255, 210), anchor="ma")
            x += 480
        d.text((16, 296), ad + " · yakından (2,5x)", font=etiket, fill=(255, 220, 150, 255))
        satirlar.append(zem)
    # diller: yazıya göre uzar (köşeler, delikler, düğümler bozulmaz)
    zem = Image.new("RGBA", (G, 250), (90, 82, 88, 255))
    d = ImageDraw.Draw(zem)
    x = 30
    for metin, toon in (("← Menu", False), ("← Menú principal", False), ("← Hauptmenü", True), ("← Menu principal", True)):
        tab, px, py, W = tabela_ciz(metin, toon, 1.5)
        zem.alpha_composite(tab, (int(x + W * 0.75 - px), int(34 - py)))
        x += int(W * 1.5) + 56
    d.text((16, 214), "Diller · yazıya göre uzar (9 dilim): köşeler, ip delikleri ve düğümler aynı kalır, ipin açısı koddan", font=etiket, fill=(255, 220, 150, 255))
    satirlar.append(zem)
    cikti = Image.new("RGBA", (G, sum(s_.size[1] for s_ in satirlar) + 6 * (len(satirlar) - 1)), (20, 18, 22, 255))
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
        tab, px, py, _ = tabela_ciz("← Ana menü", toon, 1.0)
        img.alpha_composite(tab, (int(115 - px), int(oy + 14 - py)))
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
        yazilan += [tabela(toon), tabela_golge(toon), ip(toon), civi(toon), bant(toon), ray(toon), topuz(toon), tus(toon)]
    print("AyarlarKontrol: " + ", ".join(yazilan))
    if "--onizleme" in sys.argv:
        onizleme(sys.argv[sys.argv.index("--onizleme") + 1])
    if "--tabela-onizleme" in sys.argv:
        i = sys.argv.index("--tabela-onizleme")
        ek = [a for a in sys.argv[i + 2:i + 4] if not a.startswith("--")]
        tabela_onizleme(sys.argv[i + 1], *ek)


if __name__ == "__main__":
    main()
