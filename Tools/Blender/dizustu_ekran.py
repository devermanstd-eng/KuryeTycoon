# -*- coding: utf-8 -*-
"""Kurye Tycoon - dizustu ekraninin resmi (kurulum garajindaki ve ana menu garajindaki masada duran dizustu).
Tools/Blender/kurulum_sahne.py > dizustu_ciz yukler (ekran_resmi); YALNIZ numpy kullanir (bpy yok): Blender'in icinde de,
disarida da calisir. Dosya uretmez: resim her render'da bellekte cizilir ve ekran malzemesine doku olarak verilir.
Onizleme (Blender'siz; Pillow varsa): python3 Tools/Blender/dizustu_ekran.py /tmp/ekran.png

Resim: macOS benzeri sade masaustu.
  - Duvar kagidi (OZGUN cizim, 2B; kullanicinin referans fotografinin havasinda): karanlik lacivert, panelli studyoda onden
    gorulen jenerik bir GT yaris arabasi. Genis govde, beyaz tavan ve aynalar; iri bloklu dijital kamuflaj kaplama iki yanda
    farkli (solda beyaz ustu + mavi tonlu alt, sagda siyah ustu + kirmizi alt, ortada mavi serit); koyu far yuvalarinda ikiser
    kisa sari LED cizgi; arkada alcak kirmizi-mor isima, mavi isikli hafif islak beton zeminde soluk yansima. GERCEK MARKA YOK:
    logo, marka / model yazisi, markaya ozgu cift "bobrek" izgara cizilmez (on giris tek parca altigen, yatay citali).
  - Ustte ince yari saydam menu cubugu (yazi yerine cubuklar: dile bagli metin yok), altta cam dock (jenerik simgeler: zarf,
    konusma balonu, takvim, nota, manzara, disli, klasor...; gercek uygulama logosu yok; turuncu koli simgesi oyunun kendisi).
  - Sagda kucuk "Order Please" penceresi (turuncu ust cubuk, harita seridi, siparis kartlari, yesil dugme).
Renkler sRGB (0-1); satirlar USTTEN ASAGI. Ekran sahnede ~100 piksel eninde gorunur: ayrintilar iri ve kontrastli tutuldu.
"""
import math

import numpy as np

# Arabanin yeri: merkezin x'i ve zemin cizgisinin y'si (resim orani), yari eni (resim eninin orani; arac birimi = yari en)
ARABA_X, ZEMIN_Y, ARABA_YARI_EN = 0.385, 0.775, 0.262

BEYAZ = (0.93, 0.95, 0.98)
MAVI = (0.10, 0.36, 0.92)
SIYAH = (0.03, 0.035, 0.06)
KIRMIZI = (0.90, 0.10, 0.14)
SARI = (1.0, 0.86, 0.22)
MOR = (0.72, 0.28, 1.0)
ACIK_MAVI = (0.22, 0.55, 1.0)
ACIK_MAVI_K = (0.16, 0.58, 0.98)     # kaplamadaki acik mavi
LACIVERT = (0.04, 0.14, 0.50)
KOMUR = (0.045, 0.048, 0.065)        # kaplamadaki siyah (mat)
KOYU_KIRMIZI = (0.62, 0.05, 0.08)


def _ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _bulanik(a, r, tekrar=2):
    """Kutu bulaniklik (iki eksen, kenar tekrarlanir); tekrar = 2 yaklasik Gauss."""
    r = int(r)
    if r <= 0:
        return a
    for _ in range(tekrar):
        for eksen in (0, 1):
            pad = [(r, r) if k == eksen else (0, 0) for k in range(a.ndim)]
            c = np.cumsum(np.pad(a, pad, mode='edge'), axis=eksen, dtype=np.float64)
            c = np.concatenate([np.zeros_like(np.take(c, [0], axis=eksen)), c], axis=eksen)
            n = a.shape[eksen]
            a = ((np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), axis=eksen) - np.take(c, np.arange(0, n), axis=eksen))
                 / (2 * r + 1)).astype(np.float32)
    return a


def _hash(ix, iy, tohum=0):
    """Tamsayi hucre -> 0-1 (belirli: her calismada ayni desen)."""
    h = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + int(tohum) * 1442695041) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    h = h ^ (h >> 16)
    return (h & 0xFFFFFF).astype(np.float32) / float(0x1000000)


class Tuval:
    """RGB tuval (h, w, 3; satirlar ustten asagi) + kenari yumusak (orneklenmis) sekil cizicileri. Koordinat piksel."""

    def __init__(self, w, h):
        self.w, self.h = int(w), int(h)
        self.rgb = np.zeros((self.h, self.w, 3), dtype=np.float32)

    def _kutu(self, x0, y0, x1, y1, pay=2):
        xa, xb = max(0, int(math.floor(x0)) - pay), min(self.w, int(math.ceil(x1)) + pay)
        ya, yb = max(0, int(math.floor(y0)) - pay), min(self.h, int(math.ceil(y1)) + pay)
        if xb <= xa or yb <= ya:
            return None
        X, Y = np.meshgrid(np.arange(xa, xb, dtype=np.float32) + 0.5, np.arange(ya, yb, dtype=np.float32) + 0.5)
        return (slice(ya, yb), slice(xa, xb)), X, Y

    def cokgen_maske(self, pts):
        """Cokgenin kaplama maskesi (4 alt ornek) -> (dilim, maske) ya da None."""
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        k = self._kutu(min(xs), min(ys), max(xs), max(ys))
        if k is None:
            return None
        sl, X, Y = k
        m = np.zeros(X.shape, dtype=np.float32)
        n = len(pts)
        for ox, oy in ((-0.25, -0.125), (0.25, 0.125), (-0.125, 0.25), (0.125, -0.25)):
            px, py = X + ox, Y + oy
            ic = np.zeros(X.shape, dtype=bool)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if y1 == y2:
                    continue
                kes = (y1 > py) != (y2 > py)
                xk = (x2 - x1) * (py - y1) / (y2 - y1) + x1
                ic ^= kes & (px < xk)
            m += ic
        return sl, m * 0.25

    def boya(self, sl, maske, renk, alfa=1.0):
        a = (maske * alfa)[:, :, None]
        self.rgb[sl] = self.rgb[sl] * (1.0 - a) + np.asarray(renk, dtype=np.float32) * a

    def ekle(self, sl, maske, renk, guc=1.0):
        """Isik gibi toplar (parlama)."""
        self.rgb[sl] += maske[:, :, None] * np.asarray(renk, dtype=np.float32) * guc

    def cokgen(self, pts, renk, alfa=1.0):
        k = self.cokgen_maske(pts)
        if k is not None:
            self.boya(k[0], k[1], renk, alfa)

    def yd_maske(self, x0, y0, x1, y1, r):
        """Yuvarlak koseli dikdortgen maskesi."""
        k = self._kutu(x0, y0, x1, y1)
        if k is None:
            return None
        sl, X, Y = k
        r = min(r, (x1 - x0) / 2.0, (y1 - y0) / 2.0)
        qx = np.abs(X - (x0 + x1) / 2.0) - ((x1 - x0) / 2.0 - r)
        qy = np.abs(Y - (y0 + y1) / 2.0) - ((y1 - y0) / 2.0 - r)
        d = np.sqrt(np.maximum(qx, 0.0) ** 2 + np.maximum(qy, 0.0) ** 2) + np.minimum(np.maximum(qx, qy), 0.0) - r
        return sl, np.clip(0.5 - d, 0.0, 1.0)

    def yd(self, x0, y0, x1, y1, r, renk, alfa=1.0):
        k = self.yd_maske(x0, y0, x1, y1, r)
        if k is not None:
            self.boya(k[0], k[1], renk, alfa)

    def elips(self, cx, cy, rx, ry, renk, alfa=1.0):
        k = self._kutu(cx - rx, cy - ry, cx + rx, cy + ry)
        if k is None:
            return
        sl, X, Y = k
        d = (np.sqrt(((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2) - 1.0) * min(rx, ry)
        self.boya(sl, np.clip(0.5 - d, 0.0, 1.0), renk, alfa)

    def cizgi(self, x0, y0, x1, y1, kal, renk, alfa=1.0):
        """Uclari yuvarlak kalin cizgi."""
        k = self._kutu(min(x0, x1) - kal, min(y0, y1) - kal, max(x0, x1) + kal, max(y0, y1) + kal)
        if k is None:
            return
        sl, X, Y = k
        vx, vy = x1 - x0, y1 - y0
        t = np.clip(((X - x0) * vx + (Y - y0) * vy) / max(1e-6, vx * vx + vy * vy), 0.0, 1.0)
        d = np.sqrt((X - (x0 + vx * t)) ** 2 + (Y - (y0 + vy * t)) ** 2)
        self.boya(sl, np.clip(kal / 2.0 - d + 0.5, 0.0, 1.0), renk, alfa)


def _ayna(yari):
    """Sag yarim dis hat (alttan uste, x >= 0) -> simetrik kapali cokgen."""
    return list(yari) + [(-x, y) for x, y in reversed(yari)]


def _kaplama(xx, yy, hucre):
    """Aracin kaplamasi (arac birimi: xx saga, yy yukari; hucre: blok boyu). Iri, koseli bloklu dijital kamuflaj, iki yan farkli:
    izleyicinin solunda ustu beyaz, alti mavi tonlu bloklar; saginda ustu siyah, alti kirmizi bloklar; ortada mavi serit.
    Renk sinirlari blok blok basamaklanir (duz cizgi degil). -> (h, w, 3)"""
    ix, iy = np.floor(xx / hucre).astype(np.int64), np.floor(yy / hucre).astype(np.int64)
    ix2, iy2 = np.floor(xx / (hucre * 2.0)).astype(np.int64), np.floor(yy / (hucre * 2.0)).astype(np.int64)
    h1, h2, h3 = _hash(ix, iy, 11), _hash(ix2, iy2, 12), _hash(ix, iy, 13)
    yb = (iy.astype(np.float32) + 0.5) * hucre                    # blogun orta yuksekligi (sinir bloklara oturur)
    xb = (ix.astype(np.float32) + 0.5) * hucre
    cik = np.empty(xx.shape + (3,), dtype=np.float32)
    # sol: beyaz; mavi bolge disa dogru yukselir (camurlukta yuksek, ortada alcak)
    cik[:] = BEYAZ
    sinir_sol = 0.44 + 0.28 * np.clip(-xb, 0.0, 1.0) + 0.16 * (h2 - 0.5)
    mavi = (xx < 0) & (yb < sinir_sol)
    ton = np.where(h1 < 0.38, 0, np.where(h1 < 0.72, 1, np.where(h1 < 0.90, 2, 3)))
    for k, renk in enumerate((MAVI, ACIK_MAVI_K, LACIVERT, BEYAZ)):
        cik[mavi & (ton == k)] = renk
    cik[mavi & (yb < 0.20) & (h3 < 0.6)] = LACIVERT
    # sag: siyah; kirmizi bolge altta (disa dogru yukselir)
    sag = xx >= 0
    cik[sag] = KOMUR
    sinir_sag = 0.42 + 0.16 * np.clip(xb, 0.0, 1.0) + 0.12 * (h2 - 0.5)
    kir = sag & (yb < sinir_sag) & (yb > 0.14)
    cik[kir] = KIRMIZI
    cik[kir & (h1 > 0.72)] = KOYU_KIRMIZI
    cik[kir & (h1 < 0.10)] = KOMUR
    cik[sag & (yb > 0.92) & (h3 > 0.80)] = (0.10, 0.11, 0.15)     # siyah yanda hafif ton farki
    # ortada mavi serit (kaputtan tampona)
    cik[(np.abs(xx) < 0.045) & (yy < 0.74)] = MAVI
    return cik


def _duvar_kagidi(T):
    """Karanlik lacivert studyo (panelli duvar, arabanin arkasinda alcak kirmizi-mor isima) + onden GT yaris arabasi + mavi isikli
    hafif islak beton zemin (T: Tuval; tamamini boyar)."""
    W, H = T.w, T.h
    X, Y = np.meshgrid(np.arange(W, dtype=np.float32) + 0.5, np.arange(H, dtype=np.float32) + 0.5)
    u, v = X / W, Y / H
    cx, gy, S = ARABA_X * W, ZEMIN_Y * H, ARABA_YARI_EN * W
    yy = (gy - Y) / S
    xx = (X - cx) / S

    def P(x, y):
        return (cx + x * S, gy - y * S)

    # --- duvar: lacivert, yukari dogru koyulasan; dikey panel ekleri; arabanin arkasinda yere yakin kirmizi-mor isima (sagda guclu)
    ufuk = ZEMIN_Y - 0.115                                          # duvarla zeminin birlestigi cizgi (arabanin arkasinda)
    ust = np.array((0.035, 0.045, 0.115), dtype=np.float32)
    alt = np.array((0.070, 0.085, 0.215), dtype=np.float32)
    T.rgb[:] = ust + (alt - ust) * (_ss(0.0, ufuk, v) ** 1.5)[:, :, None]
    for px_, en, guc in ((0.125, 0.004, -0.35), (0.20, 0.002, -0.25), (0.36, 0.002, -0.18), (0.62, 0.002, -0.18), (0.80, 0.003, -0.30),
                         (0.87, 0.006, 0.20)):
        T.rgb *= (1.0 + guc * np.exp(-((u - px_) / en) ** 2))[:, :, None]
    T.rgb *= (1.0 - 0.10 * ((u > 0.125) & (u < 0.20)))[:, :, None]
    isima = np.exp(-(((u - (ARABA_X + 0.20)) / 0.16) ** 2 + ((v - (ufuk - 0.07)) / 0.16) ** 2))
    T.rgb += isima[:, :, None] * np.array((0.42, 0.05, 0.22), dtype=np.float32)
    isima = np.exp(-(((u - (ARABA_X - 0.20)) / 0.14) ** 2 + ((v - (ufuk - 0.06)) / 0.13) ** 2))
    T.rgb += isima[:, :, None] * np.array((0.20, 0.04, 0.22), dtype=np.float32)
    # --- zemin: mavi isikli beton (onde parlak leke, sagda mor), iri yumusak lekeler
    zem = v > ufuk
    derin = _ss(ufuk, 1.0, v)
    zr = np.array((0.030, 0.050, 0.140), dtype=np.float32) + derin[:, :, None] * np.array((0.060, 0.110, 0.260), dtype=np.float32)
    zr += (np.exp(-(((u - ARABA_X) / 0.30) ** 2 + ((v - 0.90) / 0.10) ** 2)))[:, :, None] * np.array((0.10, 0.16, 0.30), dtype=np.float32)
    zr += (_ss(0.62, 1.0, u) * derin)[:, :, None] * np.array((0.16, 0.02, 0.20), dtype=np.float32)
    leke = _hash(np.floor(X / (W / 40.0)).astype(np.int64), np.floor(Y / (H / 50.0)).astype(np.int64), 21)
    leke = _bulanik(leke, max(2, W // 60))
    zr *= (0.72 + 0.56 * np.clip((leke - 0.5) * 4.0 + 0.5, 0.0, 1.0))[:, :, None]
    T.rgb[zem] = zr[zem]
    T.rgb *= (1.0 - 0.5 * np.exp(-((v - ufuk) / 0.006) ** 2))[:, :, None]            # duvar dibi golgesi

    # --- araba: once renk (kaplama) ve kaplama maskesi ayri katmanda, sonra isik
    A = Tuval(W, H)
    maske = np.zeros((H, W), dtype=np.float32)
    kaplama = _kaplama(xx, yy, 1.0 / 10.0)

    def govde(pts, renk=None):
        """Kaplamali (ya da duz renkli) govde parcasi; arac maskesine eklenir."""
        k = A.cokgen_maske([P(*p) for p in pts])
        if k is None:
            return
        sl, m = k
        if renk is None:
            a = m[:, :, None]
            A.rgb[sl] = A.rgb[sl] * (1.0 - a) + kaplama[sl] * a
        else:
            A.boya(sl, m, renk)
        maske[sl] = np.maximum(maske[sl], m)

    karbon = (0.030, 0.032, 0.045)
    # lastikler (govdenin altinda / arkasinda)
    for sx in (-1, 1):
        k = A.yd_maske(*(P(sx * 0.86 - 0.13, 0.50)), *(P(sx * 0.86 + 0.13, 0.0)), 0.06 * S)
        if k is not None:
            A.boya(k[0], k[1], (0.018, 0.018, 0.024))
            maske[k[0]] = np.maximum(maske[k[0]], k[1])
    # govde: genis camurluklar, tampon, kaput (on camin dibine kadar)
    govde(_ayna([(0.0, 0.09), (0.92, 0.09), (0.985, 0.16), (1.0, 0.32), (1.0, 0.56), (0.975, 0.70), (0.90, 0.80), (0.76, 0.86),
                 (0.62, 0.885), (0.0, 0.90)]))
    # kabin: tavan ve direkler BEYAZ (iki yanda da)
    govde(_ayna([(0.0, 0.86), (0.70, 0.86), (0.62, 1.02), (0.52, 1.17), (0.44, 1.215), (0.0, 1.235)]), BEYAZ)
    # aynalar (beyaz, kisa sapli)
    for sx in (-1, 1):
        govde([(sx * 0.66, 0.905), (sx * 0.80, 0.925), (sx * 0.80, 0.945), (sx * 0.66, 0.93)], karbon)
        govde([(sx * 0.775, 0.925), (sx * 0.955, 0.935), (sx * 0.985, 0.965), (sx * 0.975, 1.035), (sx * 0.80, 1.045), (sx * 0.775, 1.0)], BEYAZ)
    # on kanatcik (splitter): yere yakin genis karbon levha
    govde(_ayna([(0.0, 0.0), (0.98, 0.0), (1.0, 0.045), (0.985, 0.09), (0.0, 0.09)]), karbon)

    # --- ayrintilar: on cam, hava girisleri, far yuvalari, kaput cizgileri
    koyu = (0.012, 0.013, 0.020)
    cam_pts = _ayna([(0.0, 0.905), (0.635, 0.885), (0.565, 1.02), (0.485, 1.135), (0.41, 1.17), (0.0, 1.185)])
    k = A.cokgen_maske([P(*p) for p in cam_pts])
    if k is not None:
        sl, m = k
        camr = np.empty(m.shape + (3,), dtype=np.float32)
        camr[:] = (0.022, 0.026, 0.050)
        camr += _ss(0.90, 1.18, yy[sl])[:, :, None] * np.array((0.03, 0.04, 0.09), dtype=np.float32)
        camr += (np.exp(-((xx[sl] - 0.25) / 0.30) ** 2) * _ss(1.12, 0.90, yy[sl]))[:, :, None] * np.array((0.10, 0.03, 0.05), dtype=np.float32)
        a = m[:, :, None]
        A.rgb[sl] = A.rgb[sl] * (1.0 - a) + camr * a
    # camin icinde hafif takla kafesi cizgileri, ustte beyaz bant (yazi yerine renkli bloklar), camin dibinde koyu serit
    for sx in (-1, 1):
        A.cizgi(*P(sx * 0.50, 0.93), *P(sx * 0.33, 1.12), 0.012 * S, (0.07, 0.08, 0.12), 0.8)
        A.cizgi(*P(sx * 0.05, 0.93), *P(sx * 0.30, 1.10), 0.010 * S, (0.06, 0.07, 0.10), 0.6)
    A.cokgen([P(*p) for p in _ayna([(0.0, 1.105), (0.50, 1.10), (0.41, 1.17), (0.0, 1.185)])], BEYAZ)
    A.cokgen([P(*p) for p in _ayna([(0.0, 1.118), (0.40, 1.113), (0.37, 1.158), (0.0, 1.168)])], (0.03, 0.035, 0.06))
    for bx, en, renk in ((-0.25, 0.07, BEYAZ), (-0.14, 0.03, ACIK_MAVI_K), (-0.10, 0.03, MAVI), (-0.06, 0.03, KIRMIZI), (0.10, 0.22, BEYAZ)):
        A.cokgen([P(bx - en / 2, 1.128), P(bx + en / 2, 1.128), P(bx + en / 2, 1.152), P(bx - en / 2, 1.152)], renk)
    A.cokgen([P(*p) for p in _ayna([(0.0, 0.868), (0.42, 0.862), (0.40, 0.885), (0.0, 0.89)])], koyu)        # kaput arkasi hava cikisi
    # orta hava girisi: TEK parca, altigen (jenerik); yatay citalar, ortada dikme YOK; cercevesi mavi
    giris = _ayna([(0.0, 0.14), (0.25, 0.14), (0.335, 0.30), (0.335, 0.50), (0.26, 0.64), (0.0, 0.65)])
    A.cokgen([P(x * 1.07, 0.40 + (y - 0.40) * 1.07) for x, y in giris], MAVI)
    A.cokgen([P(*p) for p in giris], koyu)
    for yv, yari in ((0.23, 0.28), (0.33, 0.32), (0.43, 0.32), (0.53, 0.30)):
        A.cizgi(*P(-yari, yv), *P(yari, yv), 0.020 * S, (0.075, 0.08, 0.11))
    # alt yan girisler (ucgenimsi, koyu) ve kanatciklar
    for sx in (-1, 1):
        A.cokgen([P(sx * 0.46, 0.12), P(sx * 0.88, 0.12), P(sx * 0.90, 0.17), P(sx * 0.70, 0.265), (P(sx * 0.48, 0.20))], koyu)
        A.cokgen([P(sx * 0.86, 0.27), P(sx * 0.975, 0.43), P(sx * 0.985, 0.36), P(sx * 0.95, 0.25)], karbon)
        # far yuvasi (koyu, ice dogru sivrilen)
        A.cokgen([P(sx * 0.47, 0.585), P(sx * 0.90, 0.575), P(sx * 0.935, 0.635), P(sx * 0.90, 0.70), P(sx * 0.60, 0.685)], (0.016, 0.018, 0.028))
        # kaput kabartma cizgisi
        A.cizgi(*P(sx * 0.36, 0.70), *P(sx * 0.44, 0.86), 0.007 * S, (0.0, 0.0, 0.02), 0.35)
    A.yd(*P(-0.47, 0.375), *P(-0.42, 0.345), 0.006 * S, KIRMIZI)                                              # cekme kancasi

    # --- isik: tepeden genis yumusak isik (beyaz yuzeyler parlak), alta dogru koyulasir; solda mavi, sagda mor ince kenar isigi
    L = 0.46 + 0.50 * _ss(0.05, 0.80, yy) + 0.10 * _ss(1.10, 1.22, yy)
    L += 0.22 * np.exp(-((yy - 0.80) / 0.07) ** 2) * (0.5 + 0.5 * np.cos(np.clip(xx, -1, 1) * 1.4))             # kaput parlamasi
    L *= 0.55 + 0.45 * _ss(0.02, 0.20, yy)
    L *= 1.0 - 0.18 * _ss(0.55, 1.0, np.abs(xx)) * _ss(0.9, 0.3, yy)                                            # yanlar doner
    renk = A.rgb * L[:, :, None] * np.array((0.93, 0.95, 1.0), dtype=np.float32)
    ic = _bulanik(maske, max(2, W // 200))
    kenar = np.clip((maske - ic) * 2.2, 0.0, 1.0) * maske
    renk += (kenar * _ss(0.15, -0.55, xx))[:, :, None] * np.array((0.20, 0.42, 1.0), dtype=np.float32) * 0.55
    renk += (kenar * _ss(-0.15, 0.55, xx))[:, :, None] * np.array((0.80, 0.22, 0.75), dtype=np.float32) * 0.85
    # yerdeki golge (aracin altinda genis ve yumusak), sonra araba
    golge = _bulanik(((np.abs(xx) < 1.02) & (yy < 0.05) & (yy > -0.10)).astype(np.float32), W // 70)
    T.rgb *= (1.0 - 0.88 * golge)[:, :, None]
    m3 = maske[:, :, None]
    T.rgb[:] = T.rgb * (1.0 - m3) + renk * m3

    # --- sari LED farlar: her yuvada iki kisa egik cizgi (disa yatik) + olculu parlama
    far = Tuval(W, H)
    for sx in (-1, 1):
        for x0_, x1_ in ((0.57, 0.60), (0.80, 0.84)):
            far.cizgi(*P(sx * x0_, 0.60), *P(sx * x1_, 0.672), 0.022 * S, (1.0, 1.0, 1.0))
            far.cizgi(*P(sx * x0_, 0.60), *P(sx * (x0_ + 0.07), 0.598), 0.016 * S, (1.0, 1.0, 1.0))
    f = far.rgb[:, :, 0]
    sari = np.asarray(SARI, dtype=np.float32)
    T.rgb[:] = T.rgb * (1.0 - f[:, :, None]) + np.array((1.0, 0.93, 0.50), dtype=np.float32) * f[:, :, None]
    T.rgb += _bulanik(f, max(1, W // 260))[:, :, None] * sari * 0.8
    T.rgb += _bulanik(f, W // 60)[:, :, None] * sari * np.array((1.0, 0.8, 0.4), dtype=np.float32) * 0.9

    # --- islak beton: aracin zemindeki soluk, bulanik yansimasi (ayna gibi degil) ve farlarin sari izi
    g0 = int(round(gy))
    n = H - g0
    if n > 2:
        satir = np.clip(g0 - 1 - (np.arange(n) * 1.9).astype(np.int64), 0, H - 1)
        yans = _bulanik(T.rgb[satir] * maske[satir][:, :, None], max(2, W // 120))
        soluk = (0.30 * np.exp(-np.arange(n) / (0.07 * H)))[:, None, None].astype(np.float32)
        T.rgb[g0:] += yans * soluk
    # kenar karartma
    T.rgb *= (1.0 - 0.38 * _ss(0.50, 1.10, np.sqrt(((u - 0.5) / 0.62) ** 2 + ((v - 0.5) / 0.62) ** 2)))[:, :, None]


def _simge(T, x, y, b, tur):
    """Dock simgesi: b x b yuvarlak koseli kare (ustten alta hafif gecis) + jenerik sekil. tur: bkz. DOCK."""
    renkler = dict(zarf=((0.30, 0.62, 1.0), (0.10, 0.36, 0.90)), balon=((0.40, 0.90, 0.48), (0.12, 0.68, 0.28)),
                   koli=((1.0, 0.60, 0.20), (0.90, 0.38, 0.08)), takvim=((0.98, 0.98, 0.98), (0.86, 0.87, 0.90)),
                   nota=((1.0, 0.42, 0.52), (0.86, 0.16, 0.34)), manzara=((0.45, 0.80, 1.0), (0.20, 0.52, 0.92)),
                   disli=((0.62, 0.65, 0.70), (0.36, 0.38, 0.44)), klasor=((0.38, 0.70, 1.0), (0.16, 0.46, 0.92)),
                   harita=((0.58, 0.86, 0.60), (0.30, 0.66, 0.44)), not_=((1.0, 0.88, 0.40), (0.96, 0.72, 0.16)),
                   cop=((0.80, 0.82, 0.86), (0.56, 0.58, 0.64)))
    ust, alt = renkler[tur]
    k = T.yd_maske(x, y, x + b, y + b, b * 0.23)
    if k is None:
        return
    sl, m = k
    Yk = np.arange(sl[0].start, sl[0].stop, dtype=np.float32)[:, None, None]
    t = np.clip((Yk - y) / b, 0.0, 1.0)
    grad = np.asarray(ust, dtype=np.float32) * (1.0 - t) + np.asarray(alt, dtype=np.float32) * t
    a = m[:, :, None]
    T.rgb[sl] = T.rgb[sl] * (1.0 - a) + np.broadcast_to(grad, T.rgb[sl].shape) * a
    cx, cy = x + b / 2.0, y + b / 2.0
    w = (1.0, 1.0, 1.0)
    if tur == 'zarf':
        T.yd(cx - b * 0.30, cy - b * 0.20, cx + b * 0.30, cy + b * 0.20, b * 0.04, w)
        T.cizgi(cx - b * 0.28, cy - b * 0.17, cx, cy + b * 0.04, b * 0.05, alt)
        T.cizgi(cx + b * 0.28, cy - b * 0.17, cx, cy + b * 0.04, b * 0.05, alt)
    elif tur == 'balon':
        T.elips(cx, cy - b * 0.03, b * 0.30, b * 0.24, w)
        T.cokgen([(cx - b * 0.20, cy + b * 0.10), (cx - b * 0.26, cy + b * 0.30), (cx - b * 0.04, cy + b * 0.18)], w)
    elif tur == 'koli':
        T.yd(cx - b * 0.26, cy - b * 0.14, cx + b * 0.26, cy + b * 0.28, b * 0.04, w)
        T.cokgen([(cx - b * 0.30, cy - b * 0.14), (cx - b * 0.20, cy - b * 0.30), (cx + b * 0.20, cy - b * 0.30), (cx + b * 0.30, cy - b * 0.14)],
                 (1.0, 0.93, 0.82))
        T.cizgi(cx, cy - b * 0.28, cx, cy + b * 0.02, b * 0.07, alt)
    elif tur == 'takvim':
        T.yd(x + b * 0.0, y, x + b, y + b * 0.30, b * 0.23, (0.92, 0.20, 0.20))
        T.yd(x, y + b * 0.18, x + b, y + b * 0.34, 0.0, (0.92, 0.20, 0.20))
        T.yd(x, y + b * 0.30, x + b, y + b * 0.42, 0.0, ust)
        T.yd(cx - b * 0.17, cy - b * 0.02, cx + b * 0.17, cy + b * 0.30, b * 0.05, (0.20, 0.21, 0.25))
    elif tur == 'nota':
        T.elips(cx - b * 0.12, cy + b * 0.18, b * 0.12, b * 0.09, w)
        T.cizgi(cx - b * 0.02, cy + b * 0.16, cx - b * 0.02, cy - b * 0.24, b * 0.06, w)
        T.cizgi(cx - b * 0.02, cy - b * 0.24, cx + b * 0.20, cy - b * 0.16, b * 0.07, w)
    elif tur == 'manzara':
        T.elips(cx + b * 0.18, cy - b * 0.18, b * 0.09, b * 0.09, (1.0, 0.93, 0.50))
        T.cokgen([(x + b * 0.08, y + b * 0.84), (cx - b * 0.10, cy - b * 0.04), (cx + b * 0.14, y + b * 0.84)], w)
        T.cokgen([(cx - b * 0.06, y + b * 0.84), (cx + b * 0.20, cy + b * 0.08), (x + b * 0.94, y + b * 0.84)], (0.90, 0.96, 1.0))
    elif tur == 'disli':
        for i in range(8):
            a_ = i * math.pi / 4.0
            T.cizgi(cx, cy, cx + b * 0.31 * math.cos(a_), cy + b * 0.31 * math.sin(a_), b * 0.11, w)
        T.elips(cx, cy, b * 0.23, b * 0.23, w)
        T.elips(cx, cy, b * 0.10, b * 0.10, alt)
    elif tur == 'klasor':
        T.yd(cx - b * 0.30, cy - b * 0.24, cx - b * 0.02, cy - b * 0.06, b * 0.04, w)
        T.yd(cx - b * 0.30, cy - b * 0.14, cx + b * 0.30, cy + b * 0.24, b * 0.05, w)
    elif tur == 'harita':
        T.cizgi(x + b * 0.10, cy + b * 0.22, cx - b * 0.05, cy - b * 0.05, b * 0.08, w)
        T.cizgi(cx - b * 0.05, cy - b * 0.05, x + b * 0.90, cy + b * 0.02, b * 0.08, w)
        T.elips(cx + b * 0.14, cy - b * 0.18, b * 0.11, b * 0.11, (0.95, 0.25, 0.22))
    elif tur == 'not_':
        for j in range(3):
            T.cizgi(cx - b * 0.24, cy - b * 0.16 + j * b * 0.17, cx + b * (0.24 - 0.12 * (j == 2)), cy - b * 0.16 + j * b * 0.17, b * 0.07,
                    (0.45, 0.32, 0.08))
    elif tur == 'cop':
        T.cokgen([(cx - b * 0.20, cy - b * 0.14), (cx + b * 0.20, cy - b * 0.14), (cx + b * 0.15, cy + b * 0.30), (cx - b * 0.15, cy + b * 0.30)], w)
        T.cizgi(cx - b * 0.26, cy - b * 0.20, cx + b * 0.26, cy - b * 0.20, b * 0.07, w)


DOCK = ('klasor', 'zarf', 'balon', 'harita', 'koli', 'takvim', 'not_', 'nota', 'manzara', 'disli', None, 'cop')    # None: ayrac
DOCK_ACIK = ('klasor', 'koli', 'zarf')                                                                              # altinda nokta


def _cam_panel(T, x0, y0, x1, y1, r, bulanik, koyuluk, ton, cerceve=0.22):
    """Buzlu cam panel (menu cubugu, dock): arkasi bulanik, hafif renkli; ince acik cerceve."""
    k = T.yd_maske(x0, y0, x1, y1, r)
    if k is None:
        return
    sl, m = k
    arka = _bulanik(T.rgb[sl].copy(), bulanik)
    panel = arka * (1.0 - koyuluk) + np.asarray(ton, dtype=np.float32) * koyuluk
    a = m[:, :, None]
    T.rgb[sl] = T.rgb[sl] * (1.0 - a) + panel * a
    if cerceve > 0:
        ic = T.yd_maske(x0 + 1.5, y0 + 1.5, x1 - 1.5, y1 - 1.5, max(0.0, r - 1.5))
        if ic is not None and ic[0] == sl:
            T.rgb[sl] += ((m - ic[1]).clip(0.0, 1.0) * cerceve)[:, :, None]


def _menu_cubugu(T):
    W, H = T.w, T.h
    h = H * 0.036
    _cam_panel(T, -4, -4, W + 4, h, 0.0, max(2, W // 160), 0.45, (0.05, 0.06, 0.11), 0.0)
    cy = h * 0.5
    w = (0.94, 0.95, 0.98)
    # solda jenerik sistem simgesi (dort kareli kucuk izgara), kalin uygulama adi cubugu, menu adlari
    b = h * 0.17
    for dx in (-1, 1):
        for dy in (-1, 1):
            T.yd(W * 0.016 + dx * b * 1.25 - b, cy + dy * b * 1.25 - b, W * 0.016 + dx * b * 1.25 + b, cy + dy * b * 1.25 + b, b * 0.4, w)
    x = W * 0.040
    for i, en in enumerate((0.058, 0.026, 0.034, 0.030, 0.042, 0.028)):
        T.cizgi(x, cy, x + W * en, cy, h * (0.30 if i == 0 else 0.20), w, 1.0 if i == 0 else 0.82)
        x += W * (en + 0.018)
    # sagda durum simgeleri: saat (iki cubuk), denetim (iki hap), arama (halka), sinyal cubuklari, pil
    x = W * 0.985
    T.cizgi(x - W * 0.030, cy, x, cy, h * 0.20, w, 0.9)
    T.cizgi(x - W * 0.064, cy, x - W * 0.040, cy, h * 0.20, w, 0.9)
    x -= W * 0.088
    T.cizgi(x, cy - h * 0.13, x + W * 0.012, cy - h * 0.13, h * 0.16, w, 0.9)
    T.cizgi(x, cy + h * 0.13, x + W * 0.012, cy + h * 0.13, h * 0.16, w, 0.9)
    x -= W * 0.022
    T.elips(x, cy - h * 0.03, h * 0.20, h * 0.20, w, 0.9)
    T.elips(x, cy - h * 0.03, h * 0.11, h * 0.11, (0.10, 0.11, 0.17), 0.9)
    T.cizgi(x + h * 0.14, cy + h * 0.12, x + h * 0.26, cy + h * 0.25, h * 0.09, w, 0.9)
    x -= W * 0.030
    for i in range(4):
        T.cizgi(x + i * h * 0.19, cy + h * 0.20, x + i * h * 0.19, cy + h * 0.20 - (i + 1) * h * 0.11, h * 0.11, w, 0.9 if i < 3 else 0.45)
    x -= W * 0.036
    T.yd(x, cy - h * 0.20, x + W * 0.022, cy + h * 0.20, h * 0.10, w, 0.9)
    T.yd(x + h * 0.06, cy - h * 0.14, x + W * 0.022 - h * 0.06, cy + h * 0.14, h * 0.06, (0.10, 0.11, 0.17), 0.9)
    T.yd(x + h * 0.10, cy - h * 0.10, x + W * 0.016, cy + h * 0.10, h * 0.04, (0.45, 0.92, 0.52))
    T.yd(x + W * 0.0225, cy - h * 0.08, x + W * 0.0245, cy + h * 0.08, h * 0.03, w, 0.9)


def _dock(T):
    W, H = T.w, T.h
    b = H * 0.082                                    # simge boyu
    ara = b * 0.20
    n_simge = sum(1 for d in DOCK if d)
    n_ayrac = len(DOCK) - n_simge
    en = n_simge * b + (len(DOCK) - 1) * ara + n_ayrac * ara * 0.4 + 2 * ara
    x0, y0 = (W - en) / 2.0, H * 0.985 - b - 2 * ara * 0.85
    _cam_panel(T, x0, y0, x0 + en, H * 0.985, b * 0.34, max(3, W // 70), 0.30, (0.36, 0.38, 0.50), 0.20)
    x = x0 + ara
    for d in DOCK:
        if d is None:
            T.cizgi(x + ara * 0.2, y0 + ara * 1.2, x + ara * 0.2, H * 0.985 - ara * 1.2, max(1.5, b * 0.03), (1.0, 1.0, 1.0), 0.35)
            x += ara * 1.4
            continue
        # simgenin altinda yumusak golge
        k = T.yd_maske(x + b * 0.04, y0 + ara * 0.85 + b * 0.10, x + b * 0.96, y0 + ara * 0.85 + b * 1.06, b * 0.23)
        if k is not None:
            T.rgb[k[0]] *= (1.0 - 0.35 * _bulanik(k[1], 2))[:, :, None]
        _simge(T, x, y0 + ara * 0.70, b, d)
        if d in DOCK_ACIK:
            T.elips(x + b / 2.0, H * 0.985 - ara * 0.32, b * 0.04, b * 0.04, (1.0, 1.0, 1.0), 0.85)
        x += b + ara


def _pencere(T):
    """Kucuk "Order Please" penceresi (sagda): golge, baslik cubugu (uc nokta), turuncu ust cubuk, harita seridi, siparis kartlari."""
    W, H = T.w, T.h
    x0, y0, x1, y1 = W * 0.705, H * 0.085, W * 0.975, H * 0.655
    r = W * 0.010
    # golge
    pay = int(W * 0.05)
    ya, yb, xa, xb = max(0, int(y0) - pay), min(H, int(y1) + 2 * pay), max(0, int(x0) - pay), min(W, int(x1) + pay)
    g = np.zeros((yb - ya, xb - xa), dtype=np.float32)
    g[max(0, int(y0 + H * 0.02) - ya):int(y1 + H * 0.02) - ya, int(x0) - xa:int(x1) - xa] = 1.0
    T.rgb[ya:yb, xa:xb] *= (1.0 - 0.60 * _bulanik(g, max(2, W // 90)))[:, :, None]
    krem = (0.955, 0.940, 0.905)
    T.yd(x0, y0, x1, y1, r, krem)
    bh = H * 0.040                                  # baslik cubugu
    T.yd(x0, y0, x1, y0 + bh * 1.6, r, (0.875, 0.865, 0.845))
    T.yd(x0, y0 + bh, x1, y0 + bh * 1.6, 0.0, (1.0, 0.50, 0.12))
    for i, renk in enumerate(((1.0, 0.37, 0.34), (1.0, 0.74, 0.18), (0.16, 0.78, 0.25))):
        T.elips(x0 + bh * (0.55 + i * 0.62), y0 + bh * 0.5, bh * 0.21, bh * 0.21, renk)
    T.cizgi((x0 + x1) / 2 - W * 0.03, y0 + bh * 0.5, (x0 + x1) / 2 + W * 0.03, y0 + bh * 0.5, bh * 0.20, (0.45, 0.44, 0.42), 0.8)
    # turuncu uygulama cubugu: koli simgesi + ad cubugu, sagda yuvarlak profil
    uh = H * 0.062
    uy = y0 + bh
    T.yd(x0, uy, x1, uy + uh, 0.0, (1.0, 0.50, 0.12))
    T.yd(x0 + uh * 0.28, uy + uh * 0.22, x0 + uh * 0.84, uy + uh * 0.78, uh * 0.12, (1.0, 0.96, 0.88))
    T.cizgi(x0 + uh * 0.56, uy + uh * 0.26, x0 + uh * 0.56, uy + uh * 0.52, uh * 0.09, (1.0, 0.50, 0.12))
    T.cizgi(x0 + uh * 1.15, uy + uh * 0.5, x0 + uh * 3.3, uy + uh * 0.5, uh * 0.24, (1.0, 0.97, 0.90))
    T.elips(x1 - uh * 0.6, uy + uh * 0.5, uh * 0.26, uh * 0.26, (1.0, 0.86, 0.66))
    # harita seridi: koyu mavi zemin, yollar, rota ve igneler
    my0, my1 = uy + uh + H * 0.014, uy + uh + H * 0.150
    mx0, mx1 = x0 + W * 0.010, x1 - W * 0.010
    T.yd(mx0, my0, mx1, my1, W * 0.006, (0.14, 0.26, 0.38))
    yol = (0.30, 0.46, 0.60)
    mw, mh = mx1 - mx0, my1 - my0
    for (a, b_, c, d) in ((0.03, 0.30, 0.97, 0.38), (0.03, 0.74, 0.97, 0.66), (0.22, 0.05, 0.28, 0.95), (0.62, 0.05, 0.56, 0.95),
                          (0.84, 0.05, 0.86, 0.95)):
        T.cizgi(mx0 + mw * a, my0 + mh * b_, mx0 + mw * c, my0 + mh * d, mh * 0.055, yol)
    rota = ((0.12, 0.72), (0.27, 0.70), (0.26, 0.36), (0.60, 0.35), (0.585, 0.62), (0.85, 0.66))
    for (a, b_), (c, d) in zip(rota, rota[1:]):
        T.cizgi(mx0 + mw * a, my0 + mh * b_, mx0 + mw * c, my0 + mh * d, mh * 0.085, (1.0, 0.56, 0.16))
    for (a, b_), renk in ((rota[0], (1.0, 1.0, 1.0)), (rota[-1], (0.30, 0.90, 0.45)), ((0.44, 0.355), (1.0, 0.84, 0.25))):
        T.elips(mx0 + mw * a, my0 + mh * b_, mh * 0.11, mh * 0.11, (0.06, 0.10, 0.16))
        T.elips(mx0 + mw * a, my0 + mh * b_, mh * 0.075, mh * 0.075, renk)
    # siparis kartlari: renkli kare + iki satir + sagda durum hapi
    ky = my1 + H * 0.014
    kh = H * 0.076
    for i, renk in enumerate(((1.0, 0.50, 0.12), (0.22, 0.70, 0.36), (0.24, 0.56, 0.86))):
        T.yd(mx0, ky, mx1, ky + kh, W * 0.006, (1.0, 1.0, 1.0))
        T.yd(mx0 + kh * 0.18, ky + kh * 0.18, mx0 + kh * 0.82, ky + kh * 0.82, kh * 0.14, renk)
        T.cizgi(mx0 + kh * 1.10, ky + kh * 0.36, mx0 + kh * 1.10 + mw * (0.34 - 0.05 * i), ky + kh * 0.36, kh * 0.15, (0.18, 0.20, 0.25))
        T.cizgi(mx0 + kh * 1.10, ky + kh * 0.66, mx0 + kh * 1.10 + mw * (0.22 + 0.04 * i), ky + kh * 0.66, kh * 0.11, (0.58, 0.60, 0.64))
        T.yd(mx1 - mw * 0.20, ky + kh * 0.32, mx1 - mw * 0.04, ky + kh * 0.68, kh * 0.18, renk, 0.22)
        T.cizgi(mx1 - mw * 0.16, ky + kh * 0.5, mx1 - mw * 0.08, ky + kh * 0.5, kh * 0.10, renk)
        ky += kh + H * 0.010
    # alt satir: yesil "teslim al" dugmesi ve ozet cubugu
    T.yd(mx1 - mw * 0.42, ky + H * 0.004, mx1, y1 - H * 0.014, H * 0.012, (0.20, 0.72, 0.36))
    T.cizgi(mx1 - mw * 0.30, (ky + H * 0.004 + y1 - H * 0.014) / 2, mx1 - mw * 0.12, (ky + H * 0.004 + y1 - H * 0.014) / 2, H * 0.010, (1.0, 1.0, 1.0))
    T.cizgi(mx0 + W * 0.004, (ky + y1) / 2 - H * 0.004, mx0 + mw * 0.30, (ky + y1) / 2 - H * 0.004, H * 0.011, (0.30, 0.31, 0.36))


def ekran_resmi(genislik=1280, yukseklik=800, pencere=True):
    """Dizustu ekraninin resmi -> (yukseklik, genislik, 3) float32, sRGB 0-1, satirlar USTTEN asagi."""
    T = Tuval(genislik, yukseklik)
    _duvar_kagidi(T)
    if pencere:
        _pencere(T)
    _dock(T)
    _menu_cubugu(T)
    # arka isik: kenarlara dogru cok hafif dusus (LCD), deger sinirla
    X, Y = np.meshgrid(np.linspace(-1.0, 1.0, T.w, dtype=np.float32), np.linspace(-1.0, 1.0, T.h, dtype=np.float32))
    T.rgb *= (1.0 - 0.06 * (X * X * X * X + Y * Y * Y * Y))[:, :, None]
    return np.clip(T.rgb, 0.0, 1.0)


if __name__ == "__main__":
    import sys
    hedef = sys.argv[1] if len(sys.argv) > 1 else "ekran_onizleme.png"
    from PIL import Image
    Image.fromarray((ekran_resmi() * 255.0 + 0.5).astype(np.uint8)).save(hedef)
    print("yazildi", hedef)
