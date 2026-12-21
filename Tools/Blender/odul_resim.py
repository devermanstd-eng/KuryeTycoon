# -*- coding: utf-8 -*-
"""Kurye Tycoon - Odul duvari: duvardaki AFISIN ve TAKVIM kartonunun baskilari (numpy ile boyanan resimler).
Tools/Blender/odul_duvari.py bu modulu ice aktarir, resimleri kagit malzemesinin dokusu olarak kullanir. bpy'ye bagli degil:
Blender'siz da calisir (python3 odul_resim.py <klasor> -> afis ve takvim PNG'lerini yazar; Pillow gerekir, yalniz onizleme icin).

Neden resim: eski afis ve takvim birkac duz renkli kutudan kuruluydu ("simge gibi"). Gercek bir sirket afisi baski isidir:
illustrasyon, yazi, ince cizgiler, solma ve kat izleri. Bunlar geometriyle degil, bir dokuyla verilir; kagidin kendisi (kivrim,
bant, golge) Blender'da modellenir.
  afis()   - "ORDER PLEASE" sirket afisi (A2, dik): gun batimi gokyuzu, buyuk gunes, iki katman sehir silueti, yolda teslimat
             kutulu motosikletli kurye, bulutlar, hiz cizgileri; ustte marka adi (iki satir, yuvarlak kalin harfler), altta
             krem bantta kutu / saat / konum simgeleri ve "24/7". Dilden bagimsiz: yalniz oyunun adi ve rakam (gercek marka yok).
             Yipranma: ortadan ikiye ve dorde katlanmis kagidin kat izleri, solmus murekkep, sararmis kenarlar, nem lekesi,
             alt kenarda kucuk yirtik (alfa).
  takvim() - yirtmali duvar takviminin karton arkaligi: ustte manzara baskisi (gun dogumu, sisli dag siralari, cam agaclari,
             gol ve yansima), altinda ince marka seridi; yapraklarin (deste) arkasinda kalan kisim duz. Gunun sayfasi render'da
             BOS: gunu, ayi ve gun adini arayuz bugunun tarihine ve dile gore yazar (UiAlbumTakvim.cs).
Cizim: her sekil 2x cozunurlukte kesin kenarli boyanir, sonunda yariya indirilir (kenar yumusatma). Koordinatlar resmin
ENINE gore kesir (x 0-1 soldan saga, y 0'dan asagi dogru; y'nin ust siniri boy / en). Renkler ekran uzayinda (sRGB, 0-1).
Cikis: (boy, en, 4) float32 dizi, satirlar USTTEN asagi (Blender'a verilirken ters cevrilir), duz alfa.
"""
import math
import numpy as np

# Palet (solmus ofset baski): lacivert, petrol, kiremit turuncu, hardal, krem, koyu
LACIVERT = (0.105, 0.165, 0.230)
PETROL = (0.150, 0.330, 0.370)
TURUNCU = (0.840, 0.390, 0.170)
KIREMIT = (0.700, 0.270, 0.140)
HARDAL = (0.930, 0.700, 0.300)
SEFTALI = (0.960, 0.790, 0.580)
KREM = (0.945, 0.905, 0.800)
KOYU = (0.085, 0.100, 0.125)
BEYAZ = (0.985, 0.975, 0.950)


class Tuval:
    """Boyama yuzeyi: en x boy piksel (son resim), icte 'kat' kat buyuk. Butun olculer enin kesri."""

    def __init__(self, en, oran, kat=2, zemin=KREM):
        self.kat = kat
        self.W = int(en) * kat
        self.H = int(round(en * oran)) * kat
        self.oran = self.H / float(self.W)
        self.rgb = np.empty((self.H, self.W, 3), dtype=np.float32)
        self.rgb[:, :] = zemin
        self.alfa = np.ones((self.H, self.W), dtype=np.float32)

    # ---------------------------------------------------------------- yardimcilar
    def _kutu(self, x0, y0, x1, y1):
        """Kesirli dikdortgeni kapsayan piksel dilimi ve piksel merkezlerinin kesirli koordinatlari (X, Y)."""
        W, H = self.W, self.H
        ix0, ix1 = max(0, int(math.floor(x0 * W)) - 1), min(W, int(math.ceil(x1 * W)) + 1)
        iy0, iy1 = max(0, int(math.floor(y0 * W)) - 1), min(H, int(math.ceil(y1 * W)) + 1)
        if ix1 <= ix0 or iy1 <= iy0:
            return None
        xs = (np.arange(ix0, ix1, dtype=np.float32) + 0.5) / W
        ys = (np.arange(iy0, iy1, dtype=np.float32) + 0.5) / W
        X, Y = np.meshgrid(xs, ys)
        return (slice(iy0, iy1), slice(ix0, ix1)), X, Y

    def _boya(self, dilim, maske, renk, alfa=1.0):
        """maske: 0-1 (bool da olur); renk: (r, g, b) ya da dilim boyunda (h, w, 3) dizi."""
        m = maske.astype(np.float32) * float(alfa)
        if not m.any():
            return
        hedef = self.rgb[dilim]
        if isinstance(renk, np.ndarray):
            hedef += (renk - hedef) * m[:, :, None]
        else:
            hedef += (np.asarray(renk, dtype=np.float32)[None, None, :] - hedef) * m[:, :, None]

    # ---------------------------------------------------------------- sekiller
    def dik(self, x0, y0, x1, y1, renk, alfa=1.0):
        k = self._kutu(x0, y0, x1, y1)
        if k is None:
            return
        d, X, Y = k
        self._boya(d, (X >= x0) & (X < x1) & (Y >= y0) & (Y < y1), renk, alfa)

    def degrade(self, x0, y0, x1, y1, duraklar, maske=None):
        """Dikey renk gecisi: duraklar [(t 0-1, renk), ...] yukaridan asagi. maske(X, Y) -> bool verilirse yalniz orasi."""
        k = self._kutu(x0, y0, x1, y1)
        if k is None:
            return
        d, X, Y = k
        t = np.clip((Y - y0) / max(1e-6, y1 - y0), 0.0, 1.0)
        renk = np.empty(X.shape + (3,), dtype=np.float32)
        ts = [s[0] for s in duraklar]
        for c in range(3):
            renk[:, :, c] = np.interp(t, ts, [s[1][c] for s in duraklar])
        m = (X >= x0) & (X < x1) & (Y >= y0) & (Y < y1)
        if maske is not None:
            m &= maske(X, Y)
        self._boya(d, m, renk)

    def elips(self, cx, cy, rx, ry, renk, alfa=1.0, kes=None):
        """Dolu elips. kes(X, Y) -> bool: yalniz bu bolgede (or. ufkun ustu)."""
        k = self._kutu(cx - rx, cy - ry, cx + rx, cy + ry)
        if k is None:
            return
        d, X, Y = k
        m = ((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2 <= 1.0
        if kes is not None:
            m &= kes(X, Y)
        self._boya(d, m, renk, alfa)

    def daire(self, cx, cy, r, renk, alfa=1.0, kes=None):
        self.elips(cx, cy, r, r, renk, alfa, kes)

    def halka(self, cx, cy, r, kal, renk, alfa=1.0):
        k = self._kutu(cx - r - kal, cy - r - kal, cx + r + kal, cy + r + kal)
        if k is None:
            return
        d, X, Y = k
        u = np.hypot(X - cx, Y - cy)
        self._boya(d, np.abs(u - r) <= kal / 2.0, renk, alfa)

    def poligon(self, noktalar, renk, alfa=1.0):
        """Dolu cokgen (cift-tek kurali; icbukey olabilir)."""
        xs = [p[0] for p in noktalar]
        ys = [p[1] for p in noktalar]
        k = self._kutu(min(xs), min(ys), max(xs), max(ys))
        if k is None:
            return
        d, X, Y = k
        ic = np.zeros(X.shape, dtype=bool)
        n = len(noktalar)
        for i in range(n):
            ax, ay = noktalar[i]
            bx, by = noktalar[(i + 1) % n]
            if ay == by:
                continue
            kesisir = ((ay > Y) != (by > Y)) & (X < (bx - ax) * (Y - ay) / (by - ay) + ax)
            ic ^= kesisir
        self._boya(d, ic, renk, alfa)

    def cizgi(self, noktalar, kal, renk, alfa=1.0, yuvarlak=True):
        """Kalin cizgi (uclari ve koseleri yuvarlak): noktalar arasindaki her parca bir kapsul."""
        if len(noktalar) < 2:
            return
        xs = [p[0] for p in noktalar]
        ys = [p[1] for p in noktalar]
        r = kal / 2.0
        k = self._kutu(min(xs) - r, min(ys) - r, max(xs) + r, max(ys) + r)
        if k is None:
            return
        d, X, Y = k
        en_yakin = np.full(X.shape, 1e9, dtype=np.float32)
        for (ax, ay), (bx, by) in zip(noktalar, noktalar[1:]):
            vx, vy = bx - ax, by - ay
            L2 = vx * vx + vy * vy
            if L2 < 1e-12:
                u = np.hypot(X - ax, Y - ay)
            else:
                t = ((X - ax) * vx + (Y - ay) * vy) / L2
                if yuvarlak:
                    t = np.clip(t, 0.0, 1.0)
                    u = np.hypot(X - (ax + t * vx), Y - (ay + t * vy))
                else:
                    u = np.where((t >= 0.0) & (t <= 1.0), np.abs((X - ax) * vy - (Y - ay) * vx) / math.sqrt(L2), 1e9)
            en_yakin = np.minimum(en_yakin, u)
        self._boya(d, en_yakin <= r, renk, alfa)

    def yuvarlak_dik(self, x0, y0, x1, y1, r, renk, alfa=1.0):
        r = min(r, (x1 - x0) / 2.0, (y1 - y0) / 2.0)
        k = self._kutu(x0, y0, x1, y1)
        if k is None:
            return
        d, X, Y = k
        qx = np.maximum(np.maximum(x0 + r - X, X - (x1 - r)), 0.0)
        qy = np.maximum(np.maximum(y0 + r - Y, Y - (y1 - r)), 0.0)
        m = (np.hypot(qx, qy) <= r) & (X >= x0) & (X < x1) & (Y >= y0) & (Y < y1)
        self._boya(d, m, renk, alfa)

    # ---------------------------------------------------------------- yazi (yuvarlak kalin harfler: cizgiden)
    def yazi(self, metin, cx, y0, boy, renk, kal=None, aralik=0.16, alfa=1.0):
        """Tek satir, yatayda cx'e ortali; y0 harflerin ustu, boy buyuk harf yuksekligi (enin kesri). Donus: satirin eni."""
        kal = boy * 0.19 if kal is None else kal
        enler = [HARFLER[c][0] if c in HARFLER else 0.35 for c in metin]
        toplam = sum(enler) * boy + aralik * boy * (len(metin) - 1)
        x = cx - toplam / 2.0
        for c, w in zip(metin, enler):
            if c in HARFLER:
                for yol in HARFLER[c][1]:
                    self.cizgi([(x + px * boy, y0 + py * boy) for px, py in yol], kal, renk, alfa)
            x += (w + aralik) * boy
        return toplam

    def resim(self, dizi, x0, y0, x1, alfa=1.0):
        """Hazir bir resmi (dizi: (h, w, 3|4), satirlar USTTEN asagi, 0-1, duz alfa) [x0, x1] enine, ustu y0'da, oranini koruyarak
        koyar (cift dogrusal ornekleme; kucultmede once kutu suzgeci). Donus: resmin alt kenari (y)."""
        a = np.asarray(dizi, dtype=np.float32)
        h, w = a.shape[0], a.shape[1]
        if a.shape[2] == 3:
            a = np.concatenate([a, np.ones((h, w, 1), dtype=np.float32)], axis=2)
        y1 = y0 + (x1 - x0) * h / float(w)
        k = self._kutu(x0, y0, x1, y1)
        if k is None:
            return y1
        d, X, Y = k
        # hedefte bir pikselin kaynakta kac piksel oldugu: 1.5'ten buyukse once kutu suzgeciyle kucult (titreme olmasin)
        oran_ = w / max(1.0, (x1 - x0) * self.W)
        n = int(oran_)
        if n >= 2:
            hh, ww = h // n, w // n
            on = a[:, :, 3:4]
            rgb_on = a[:hh * n, :ww * n, :3] * on[:hh * n, :ww * n]                 # renkler alfayla agirlikli (kenarda koyu hale yok)
            rgb_on = rgb_on.reshape(hh, n, ww, n, 3).mean(axis=(1, 3))
            al = on[:hh * n, :ww * n].reshape(hh, n, ww, n, 1).mean(axis=(1, 3))
            a = np.concatenate([np.where(al > 1e-4, rgb_on / np.maximum(al, 1e-4), 0.0), al], axis=2).astype(np.float32)
            h, w = hh, ww
        u = (X - x0) / max(1e-6, x1 - x0) * w - 0.5
        v = (Y - y0) / max(1e-6, y1 - y0) * h - 0.5
        icinde = (u >= -0.5) & (u <= w - 0.5) & (v >= -0.5) & (v <= h - 0.5)
        u = np.clip(u, 0.0, w - 1.001)
        v = np.clip(v, 0.0, h - 1.001)
        iu, iv = u.astype(int), v.astype(int)
        fu, fv = (u - iu)[:, :, None], (v - iv)[:, :, None]
        p = (a[iv, iu] * (1 - fu) + a[iv, iu + 1] * fu) * (1 - fv) + (a[iv + 1, iu] * (1 - fu) + a[iv + 1, iu + 1] * fu) * fv
        self._boya(d, p[:, :, 3] * icinde, p[:, :, :3], alfa)
        return y1

    # ---------------------------------------------------------------- bitis
    def bitir(self):
        """Yariya (1 / kat) indirir: (boy, en, 4) float32, satirlar ustten asagi."""
        k = self.kat
        h, w = self.H // k, self.W // k
        rgb = self.rgb[:h * k, :w * k].reshape(h, k, w, k, 3).mean(axis=(1, 3))
        a = self.alfa[:h * k, :w * k].reshape(h, k, w, k).mean(axis=(1, 3))
        return np.clip(np.concatenate([rgb, a[:, :, None]], axis=2), 0.0, 1.0).astype(np.float32)


def _yay(cx, cy, rx, ry, a0, a1, n=18):
    """Elips yayi (derece; ekran: 0 saga, 90 asagi): nokta listesi."""
    out = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / float(n))
        out.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    return out


# Harfler: (en, [cizgi yollari]); birim buyuk harf yuksekligi (y 0 ust, 1 alt). Yalniz gereken harfler ve rakamlar.
HARFLER = {
    'O': (0.80, [_yay(0.40, 0.5, 0.40, 0.5, 0, 360, 40)]),
    'D': (0.74, [[(0.0, 0.0), (0.0, 1.0)], [(0.0, 0.0), (0.26, 0.0)] + _yay(0.26, 0.5, 0.48, 0.5, -90, 90, 24) + [(0.0, 1.0)]]),
    'P': (0.66, [[(0.0, 0.0), (0.0, 1.0)], [(0.0, 0.0), (0.36, 0.0)] + _yay(0.36, 0.28, 0.30, 0.28, -90, 90, 18) + [(0.0, 0.56)]]),
    'R': (0.70, [[(0.0, 0.0), (0.0, 1.0)], [(0.0, 0.0), (0.36, 0.0)] + _yay(0.36, 0.28, 0.30, 0.28, -90, 90, 18) + [(0.0, 0.56)],
                 [(0.30, 0.56), (0.66, 1.0)]]),
    'E': (0.58, [[(0.0, 0.0), (0.0, 1.0)], [(0.0, 0.0), (0.58, 0.0)], [(0.0, 0.5), (0.48, 0.5)], [(0.0, 1.0), (0.58, 1.0)]]),
    'L': (0.56, [[(0.0, 0.0), (0.0, 1.0), (0.56, 1.0)]]),
    'A': (0.80, [[(0.0, 1.0), (0.40, 0.0), (0.80, 1.0)], [(0.15, 0.68), (0.65, 0.68)]]),
    'S': (0.62, [_yay(0.31, 0.26, 0.29, 0.26, -25, -270, 22) + _yay(0.31, 0.74, 0.31, 0.26, -90, 155, 22)[1:]]),
    '2': (0.60, [_yay(0.30, 0.29, 0.29, 0.29, -165, 40, 20) + [(0.0, 1.0), (0.60, 1.0)]]),
    '4': (0.66, [[(0.48, 1.0), (0.48, 0.0), (0.0, 0.70), (0.66, 0.70)]]),
    '7': (0.58, [[(0.0, 0.0), (0.58, 0.0), (0.20, 1.0)]]),
    '/': (0.46, [[(0.46, -0.06), (0.0, 1.06)]]),
    ' ': (0.34, []),
}


def _gurultu(h, w, hucre, tohum, oktav=3):
    """Yumusak deger gurultusu (0-1): rastgele izgaranin dogrusal buyutulmesi, birkac oktav."""
    rng = np.random.RandomState(tohum)
    top = np.zeros((h, w), dtype=np.float32)
    guc, toplam = 1.0, 0.0
    for o in range(oktav):
        hc = max(2.0, hucre / (2 ** o))
        gh, gw = int(h / hc) + 3, int(w / hc) + 3
        g = rng.rand(gh, gw).astype(np.float32)
        yi = np.arange(h, dtype=np.float32) / hc
        xi = np.arange(w, dtype=np.float32) / hc
        y0, x0 = yi.astype(int), xi.astype(int)
        fy, fx = (yi - y0)[:, None], (xi - x0)[None, :]
        fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
        a = g[y0][:, x0]
        b = g[y0][:, x0 + 1]
        c = g[y0 + 1][:, x0]
        d = g[y0 + 1][:, x0 + 1]
        top += guc * ((a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy)
        toplam += guc
        guc *= 0.5
    return top / toplam


def _yiprat(t, tohum, kat_izi=True, solma=0.16, yirtik=True, leke=True):
    """Baskiyi eskitir (Tuval'in ic cozunurlugunde): solma (murekkep yer yer acilir), sararma (kenarlara dogru), nem lekesi,
    kat izleri (ortadan yatay ve dikey: cizgi boyunca murekkep kalkmis, acik renk ince iz), alt kenarda kucuk yirtik (alfa)."""
    H, W = t.H, t.W
    rgb = t.rgb
    kagit = np.asarray(KREM, dtype=np.float32)
    # solma: buyuk lekeler halinde murekkep acilir
    g = _gurultu(H, W, W / 3.5, tohum, 4)
    s = np.clip((g - 0.35) / 0.4, 0.0, 1.0) * solma
    rgb += (kagit[None, None, :] - rgb) * s[:, :, None]
    # ince tane (ofset baski dokusu)
    rng = np.random.RandomState(tohum + 7)
    rgb += (rng.rand(H, W, 1).astype(np.float32) - 0.5) * 0.035
    # kenarlara dogru sararma
    ys = (np.arange(H, dtype=np.float32) + 0.5) / H
    xs = (np.arange(W, dtype=np.float32) + 0.5) / W
    kenar = np.minimum(np.minimum(xs, 1 - xs)[None, :] * W, np.minimum(ys, 1 - ys)[:, None] * H) / float(W)
    sari = np.clip(1.0 - kenar / 0.07, 0.0, 1.0) ** 2 * (0.5 + 0.5 * _gurultu(H, W, W / 9.0, tohum + 3, 2))
    rgb *= 1.0 - sari[:, :, None] * np.asarray((0.10, 0.17, 0.30), dtype=np.float32)[None, None, :]
    # nem lekesi (bir kosede, halka kenarli)
    cx, cy, r0 = 0.80 * W, 0.87 * H, 0.16 * W
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    u = np.hypot(X - cx, (Y - cy) * 1.25) / r0 + (_gurultu(H, W, W / 12.0, tohum + 5, 3) - 0.5) * 0.5
    lek = np.clip(1.0 - u, 0.0, 1.0)
    halka = np.exp(-((u - 1.0) / 0.035) ** 2)
    if leke:
        rgb *= 1.0 - (0.05 * (lek > 0) + 0.10 * halka)[:, :, None] * np.asarray((0.5, 0.8, 1.0), dtype=np.float32)[None, None, :]
    if kat_izi:
        for yatay, yer in ((True, 0.5), (False, 0.5)):
            eksen = (ys[:, None] * np.ones((1, W), dtype=np.float32)) if yatay else (np.ones((H, 1), dtype=np.float32) * xs[None, :])
            boyut = H if yatay else W
            uz = np.abs(eksen - yer) * boyut / float(W)
            kirik = 0.45 + 0.55 * _gurultu(H, W, W / 30.0, tohum + (11 if yatay else 13), 2)
            iz = np.exp(-(uz / 0.0022) ** 2) * kirik * 0.55
            rgb += (np.asarray(BEYAZ, dtype=np.float32)[None, None, :] - rgb) * iz[:, :, None]
            golge = np.exp(-((uz - 0.004) / 0.004) ** 2) * 0.06
            rgb *= 1.0 - golge[:, :, None]
    if yirtik:
        # alt kenarda kucuk ucgen yirtik ve hafif tirtikli kenarlar
        xs2 = np.arange(W, dtype=np.float32) / W
        derin = np.clip(1.0 - np.abs(xs2 - 0.315) / 0.014, 0.0, 1.0) * 0.045 * W
        derin += (_gurultu(1, W, W / 60.0, tohum + 17, 2)[0] - 0.5) * 0.004 * W
        alt = (H - 1 - np.arange(H, dtype=np.float32))[:, None]
        t.alfa[alt < derin[None, :]] = 0.0
    np.clip(rgb, 0.0, 1.0, out=rgb)


# ---------------------------------------------------------------------------------------------------------------- AFIS
def _sehir(t, taban, renk, tohum, en_az, en_cok, x0=0.0, x1=1.0, pencere=None, sik=1.0):
    """Sehir silueti: tabana oturan, rastgele boyda binalar (bazilarinin catisi basamakli / antenli); pencere: isikli pencere rengi."""
    rng = np.random.RandomState(tohum)
    x = x0 - 0.02
    while x < x1:
        w = (0.045 + 0.065 * rng.rand()) / sik
        h = en_az + (en_cok - en_az) * rng.rand() ** 1.6
        t.dik(x, taban - h, x + w, taban + 0.002, renk)
        tur = rng.rand()
        if tur < 0.22:                                   # basamakli cati
            t.dik(x + w * 0.2, taban - h - 0.018, x + w * 0.8, taban - h + 0.001, renk)
            if rng.rand() < 0.6:
                t.dik(x + w * 0.46, taban - h - 0.05, x + w * 0.54, taban - h - 0.017, renk)
        elif tur < 0.36:                                 # anten
            t.dik(x + w * 0.62, taban - h - 0.035, x + w * 0.62 + 0.004, taban - h + 0.001, renk)
        elif tur < 0.46:                                 # su deposu
            t.dik(x + w * 0.15, taban - h - 0.012, x + w * 0.45, taban - h + 0.001, renk)
        elif tur < 0.54:                                 # egik cati
            t.poligon([(x, taban - h), (x + w, taban - h), (x + w, taban - h - 0.022)], renk)
        if pencere is not None:
            px = x + 0.009
            while px < x + w - 0.012:
                py = taban - h + 0.012
                while py < taban - 0.02:
                    if rng.rand() < 0.42:
                        t.dik(px, py, px + 0.007, py + 0.010, pencere, 0.9)
                    py += 0.021
                px += 0.0145
        x += w + (0.0 if rng.rand() < 0.7 else 0.012)


def _bulut(t, cx, cy, olcek, renk, alfa=1.0):
    """Duz tabanli, tombul bulut."""
    for dx, r in ((-0.085, 0.030), (-0.035, 0.046), (0.020, 0.038), (0.070, 0.026)):
        t.daire(cx + dx * olcek, cy - r * olcek * 0.55, r * olcek, renk, alfa, kes=lambda X, Y: Y <= cy)
    t.yuvarlak_dik(cx - 0.115 * olcek, cy - 0.022 * olcek, cx + 0.098 * olcek, cy + 0.004 * olcek, 0.012 * olcek, renk, alfa)


def _kurye(t, ox, oy, b, renk=None):
    """Teslimat kutulu motosikletli kurye (yandan, saga gider). (ox, oy): arka tekerlegin yere degdigi nokta; b: tekerlek yaricapi.
    Yerel eksen: x saga, y YUKARI (tekerlek yaricapi birimi). renk: paleti degistirir (anahtarlar asagidaki 'pal'; verilmezse eski
    afisin renkleri aynen)."""
    pal = dict(govde=TURUNCU, koyu=KOYU, acik=KREM, kiremit=KIREMIT, hardal=HARDAL, pantolon=LACIVERT, mont=PETROL,
               mont_acik=(0.20, 0.42, 0.46), golge=KOYU, golge_alfa=0.35)
    if renk:
        pal.update(renk)
    def P(x, y):
        return (ox + x * b, oy - y * b)

    def poli(pts, renk, alfa=1.0):
        t.poligon([P(x, y) for x, y in pts], renk, alfa)

    def kapsul(pts, kal, renk):
        t.cizgi([P(x, y) for x, y in pts], kal * b, renk)

    govde, koyu, acik = pal['govde'], pal['koyu'], pal['acik']
    # yerdeki golge
    t.elips(ox + 2.6 * b, oy + 0.10 * b, 4.3 * b, 0.20 * b, pal['golge'], pal['golge_alfa'])
    # arka camurluk / motor kaputu (tekerlegin ARKASINDA kalan kisim once)
    poli([(-1.25, 1.05), (-1.0, 1.75), (-0.2, 2.02), (1.9, 2.02), (2.25, 1.2), (2.05, 0.55), (1.2, 0.42), (0.9, 1.0), (0.45, 1.32),
          (-0.3, 1.36), (-0.9, 1.12)], govde)
    # tekerlekler: lastik, jant, gobek
    for wx in (0.0, 5.3):
        c = P(wx, 1.0)
        t.daire(c[0], c[1], 1.0 * b, koyu)
        t.daire(c[0], c[1], 0.60 * b, (0.62, 0.64, 0.66))
        t.daire(c[0], c[1], 0.50 * b, (0.34, 0.36, 0.39))
        t.daire(c[0], c[1], 0.17 * b, (0.78, 0.79, 0.80))
    # ayak basamagi ve govdenin alti
    poli([(1.2, 0.42), (2.05, 0.55), (3.75, 0.55), (4.05, 0.85), (3.9, 1.0), (2.1, 0.98), (1.6, 0.9)], govde)
    kapsul([(1.5, 0.40), (3.7, 0.40)], 0.16, koyu)
    # on siperlik (bacak kalkani) ve direksiyon kolonu
    poli([(3.75, 0.55), (4.15, 0.62), (4.72, 2.95), (4.52, 3.38), (4.22, 3.30), (4.30, 2.85), (3.80, 1.0)], govde)
    poli([(4.15, 0.62), (4.34, 0.70), (4.86, 2.9), (4.72, 2.95)], pal['kiremit'])
    # on catal ve camurluk
    kapsul([(4.62, 2.5), (5.3, 1.0)], 0.20, koyu)
    t.poligon([P(5.3 + 1.22 * math.cos(math.radians(a)), 1.0 + 1.22 * math.sin(math.radians(a))) for a in range(20, 171, 10)] +
              [P(5.3 + 1.02 * math.cos(math.radians(a)), 1.0 + 1.02 * math.sin(math.radians(a))) for a in range(170, 19, -10)], govde)
    # far ve gidon, ayna
    c = P(4.78, 3.20)
    t.daire(c[0], c[1], 0.27 * b, pal['hardal'])
    t.daire(c[0], c[1], 0.15 * b, BEYAZ)
    kapsul([(4.36, 3.38), (4.06, 3.74)], 0.15, koyu)
    kapsul([(4.02, 3.74), (3.72, 3.66)], 0.20, koyu)
    kapsul([(4.14, 3.72), (4.28, 4.38)], 0.07, koyu)
    c = P(4.33, 4.50)
    t.elips(c[0], c[1], 0.22 * b, 0.16 * b, koyu)
    # sele
    t.yuvarlak_dik(P(-0.35, 0)[0], P(0, 2.38)[1], P(2.05, 0)[0], P(0, 2.02)[1], 0.14 * b, koyu)
    # arka tasiyici ve teslimat kutusu
    kapsul([(-1.75, 2.12), (-0.2, 2.12)], 0.13, koyu)
    kapsul([(-1.2, 2.1), (-0.9, 1.72)], 0.10, koyu)
    x0, y1 = P(-2.05, 4.30)
    x1, y0 = P(-0.20, 2.20)
    t.yuvarlak_dik(x0, y1, x1, y0, 0.10 * b, pal['kiremit'])
    t.yuvarlak_dik(x0, y1, x1, y1 + 0.42 * b, 0.10 * b, koyu)                 # kapak
    t.dik(x0, y1 + 0.34 * b, x1, y1 + 0.42 * b, koyu)
    t.dik(x0, P(0, 3.25)[1], x1, P(0, 3.05)[1], acik)                          # serit
    c = P(-1.125, 2.66)
    t.daire(c[0], c[1], 0.26 * b, acik)                                         # kutudaki yuvarlak marka izi (yazisiz)
    t.daire(c[0], c[1], 0.13 * b, pal['kiremit'])
    # surucu: bacak (uyluk, baldir, ayakkabi), govde, kol, kask
    kapsul([(0.95, 2.52), (2.65, 2.42)], 0.56, pal['pantolon'])
    kapsul([(2.65, 2.42), (3.10, 1.12)], 0.46, pal['pantolon'])
    kapsul([(3.02, 0.82), (3.55, 0.80)], 0.34, koyu)
    poli([(0.42, 2.38), (1.55, 2.38), (2.10, 4.45), (1.72, 4.86), (1.05, 4.72)], pal['mont'])           # mont
    kapsul([(1.20, 2.52), (1.82, 4.52)], 0.20, pal['mont_acik'])
    poli([(0.42, 2.38), (1.55, 2.38), (1.60, 2.62), (0.47, 2.62)], koyu)                           # kemer / bel
    kapsul([(1.78, 4.42), (2.95, 3.58)], 0.44, pal['mont'])                                             # ust kol
    kapsul([(2.95, 3.58), (3.86, 3.72)], 0.38, pal['mont'])                                             # on kol
    c = P(3.95, 3.74)
    t.daire(c[0], c[1], 0.24 * b, koyu)                                                            # eldiven
    c = P(1.98, 5.38)
    t.daire(c[0], c[1], 0.66 * b, govde)                                                           # kask
    poli([(2.05, 5.05), (2.70, 5.12), (2.68, 5.52), (2.10, 5.62)], koyu)                           # vizor
    poli([(2.16, 5.36), (2.66, 5.40), (2.66, 5.50), (2.18, 5.54)], (0.50, 0.62, 0.68))             # vizorde yansima
    kapsul([(1.40, 5.20), (2.05, 5.02)], 0.10, acik)                                               # kask seridi
    poli([(1.62, 4.72), (2.12, 4.66), (2.16, 4.92), (1.66, 4.98)], (0.80, 0.62, 0.50))             # boyun


def afis(en=640):
    """ "ORDER PLEASE" sirket afisi (oran 1.414: A2 dik). Donus: (boy, en, 4) dizi (ustten asagi)."""
    oran = 1.414
    t = Tuval(en, oran, 2, KREM)
    k = 0.045                      # beyaz kenar payi
    px0, py0, px1, py1 = k, k, 1.0 - k, 1.150      # resim paneli
    ufuk = 0.905
    # gokyuzu: lacivertten petrole, ufukta seftali ve turuncu
    t.degrade(px0, py0, px1, ufuk, [(0.0, LACIVERT), (0.32, PETROL), (0.62, (0.62, 0.62, 0.52)), (0.82, SEFTALI), (1.0, (0.97, 0.66, 0.38))])
    # buyuk gunes ve cevresinde acik halkalar
    sx, sy, sr = 0.60, 0.735, 0.235
    ust = lambda X, Y: (Y < ufuk) & (X >= px0) & (X < px1)
    for r_, a_ in ((sr * 1.42, 0.10), (sr * 1.20, 0.14)):
        t.daire(sx, sy, r_, HARDAL, a_, kes=ust)
    t.daire(sx, sy, sr, (0.975, 0.800, 0.400), 1.0, kes=ust)
    t.degrade(sx - sr, sy - sr, sx + sr, sy + sr, [(0.0, (0.985, 0.850, 0.470)), (1.0, (0.950, 0.520, 0.240))],
              maske=lambda X, Y: ((X - sx) ** 2 + (Y - sy) ** 2 <= sr * sr) & (Y < ufuk))
    for i in range(4):                               # gunesin alt yarisinda ufuk rengi ince seritler (retro baski)
        yy = sy + sr * (0.30 + 0.115 * i)
        kal = 0.0045 + 0.0022 * i
        t.elips(sx, sy, sr, sr, (0.975, 0.760, 0.500), 0.9, kes=lambda X, Y, yy=yy, kal=kal: (Y >= yy) & (Y < yy + kal) & (Y < ufuk))
    # bulutlar
    _bulut(t, 0.235, 0.520, 1.0, KREM, 0.92)
    _bulut(t, 0.800, 0.455, 0.72, KREM, 0.80)
    _bulut(t, 0.420, 0.610, 0.50, SEFTALI, 0.85)
    # uzak ve yakin sehir
    _sehir(t, ufuk, (0.560, 0.430, 0.400), 41, 0.06, 0.22, px0, px1, None, 1.25)
    _sehir(t, ufuk, (0.250, 0.290, 0.350), 23, 0.045, 0.17, px0, px1, (0.975, 0.800, 0.430))
    _sehir(t, ufuk, LACIVERT, 77, 0.02, 0.085, px0, px1, (0.975, 0.800, 0.430), 0.9)
    # yol: koyu zemin, kaldirim cizgisi, kesik serit
    t.degrade(px0, ufuk, px1, py1, [(0.0, (0.200, 0.215, 0.250)), (1.0, KOYU)])
    t.dik(px0, ufuk, px1, ufuk + 0.008, (0.560, 0.430, 0.400))
    for i in range(7):
        x = px0 + 0.035 + i * 0.145
        t.poligon([(x, 1.098), (x + 0.085, 1.098), (x + 0.075, 1.110), (x - 0.012, 1.110)], HARDAL, 0.9)
    # hiz cizgileri (kuryenin arkasinda)
    for yy, x0_, x1_, a_ in ((0.955, 0.075, 0.250, 0.85), (0.990, 0.060, 0.200, 0.7), (1.025, 0.090, 0.225, 0.55), (0.925, 0.115, 0.215, 0.5)):
        t.cizgi([(x0_, yy), (x1_, yy)], 0.0055, KREM, a_)
    # kurye
    _kurye(t, 0.330, 1.072, 0.058)
    # panelin disina tasanlari kes: kenar payini yeniden boya
    t.dik(0.0, 0.0, 1.0, py0, KREM)
    t.dik(0.0, py1, 1.0, oran, KREM)
    t.dik(0.0, 0.0, px0, oran, KREM)
    t.dik(px1, 0.0, 1.0, oran, KREM)
    # marka adi: iki satir, gokyuzunde (krem ve hardal), altinda ince cizgi ve uc yildiz yerine uc nokta
    t.yazi("ORDER", 0.5, 0.118, 0.118, KREM, 0.0235, 0.20)
    t.yazi("PLEASE", 0.5, 0.282, 0.118, HARDAL, 0.0235, 0.20)
    t.cizgi([(0.20, 0.445), (0.435, 0.445)], 0.004, KREM, 0.9)
    t.cizgi([(0.565, 0.445), (0.80, 0.445)], 0.004, KREM, 0.9)
    for dx in (-0.032, 0.0, 0.032):
        t.daire(0.5 + dx, 0.445, 0.0075, HARDAL)
    # alt bant (krem kagit): simgeler, "24/7", ince cizgiler
    y0 = py1 + 0.030
    t.dik(px0, y0 - 0.012, px1, y0 - 0.008, KIREMIT)
    cy = y0 + 0.072
    # kutu simgesi
    bx = 0.150
    t.yuvarlak_dik(bx - 0.050, cy - 0.046, bx + 0.050, cy + 0.046, 0.008, KIREMIT)
    t.dik(bx - 0.011, cy - 0.046, bx + 0.011, cy + 0.046, KREM)
    t.dik(bx - 0.050, cy - 0.018, bx + 0.050, cy - 0.012, LACIVERT, 0.85)
    # saat simgesi
    sx2 = 0.330
    t.daire(sx2, cy, 0.048, LACIVERT)
    t.daire(sx2, cy, 0.037, KREM)
    t.cizgi([(sx2, cy), (sx2, cy - 0.026)], 0.008, LACIVERT)
    t.cizgi([(sx2, cy), (sx2 + 0.019, cy + 0.010)], 0.008, LACIVERT)
    # "24/7"
    t.yazi("24/7", 0.585, cy - 0.043, 0.086, LACIVERT, 0.0185, 0.18)
    # konum ignesi
    kx = 0.850
    t.daire(kx, cy - 0.014, 0.036, TURUNCU)
    t.poligon([(kx - 0.031, cy + 0.004), (kx + 0.031, cy + 0.004), (kx, cy + 0.052)], TURUNCU)
    t.daire(kx, cy - 0.014, 0.014, KREM)
    # en altta ince cizgiler (kucuk yazi satirlari gibi; okunmaz: dilden bagimsiz) ve kose isaretleri
    yy = cy + 0.078
    for x0_, x1_ in ((0.10, 0.36), (0.39, 0.52), (0.55, 0.90)):
        t.cizgi([(x0_, yy), (x1_, yy)], 0.0042, LACIVERT, 0.55)
    for x0_, x1_ in ((0.24, 0.47), (0.50, 0.76)):
        t.cizgi([(x0_, yy + 0.016), (x1_, yy + 0.016)], 0.0036, LACIVERT, 0.40)
    _yiprat(t, 1907)
    return t.bitir()


# ----------------------------------------------------------------------------------------------------- AFIS (TEMALI)
# Toon denemesindeki afis (odul_duvari.py, TOON iken; klasik render eski afis() ile ayni kalir). Yeni temali logonun havasi:
# sicak gun batimi (murdum -> pembe -> turuncu -> seftali), ustte logo (Resources/UI/AnaMenu/logo_tema.png: hamburger O, doner D,
# patates L, pizza A, yol S ...; resim verilmezse ayni renklerde kontur harfli yedek), arkasinda gunes isinlari; ortada buyuk retro
# gunes, iki katman sehir silueti (isikli pencereler), yolda scooter'li kurye (hiz cizgileri, egzoz pufu); altta murdum bantta
# sari "24/7" ve kucuk simgeler (hamburger, saat, kutu, konum). Yipranma: kat izleri, solma, sararmis kenarlar, nem lekesi, alt
# kenarda yirtik ve kenarlarda kucuk kopuklar. Bant Blender'da (selobant). Dilden bagimsiz: marka adi ve rakam.
T_MURDUM = (0.235, 0.105, 0.215)
T_MURDUM_KOYU = (0.150, 0.065, 0.140)
T_PEMBE = (0.800, 0.280, 0.360)
T_TURUNCU = (0.965, 0.470, 0.215)
T_SEFTALI = (0.995, 0.780, 0.470)
T_SARI = (0.995, 0.800, 0.250)
T_KETCAP = (0.900, 0.230, 0.180)
T_KREM = (0.985, 0.945, 0.860)
T_MARUL = (0.420, 0.760, 0.230)


def _yedek_logo(t, y0):
    """logo_tema.png yoksa: iki satir kontur harfli marka adi (koyu murdum kontur, krem ve turuncu dolgu). Donus: alt kenar."""
    for metin, yy, renk in (("ORDER", y0, T_KREM), ("PLEASE", y0 + 0.150, T_TURUNCU)):
        t.yazi(metin, 0.5 + 0.006, yy + 0.008, 0.118, T_MURDUM_KOYU, 0.050, 0.20)       # golge
        t.yazi(metin, 0.5, yy, 0.118, T_MURDUM_KOYU, 0.046, 0.20)                       # kontur
        t.yazi(metin, 0.5, yy, 0.118, renk, 0.026, 0.20)
    return y0 + 0.290


def _simge_burger(t, cx, cy, r):
    t.elips(cx, cy - 0.30 * r, r, 0.62 * r, T_TURUNCU, kes=lambda X, Y: Y <= cy - 0.12 * r)          # ust ekmek
    t.dik(cx - 1.02 * r, cy - 0.14 * r, cx + 1.02 * r, cy + 0.06 * r, T_MARUL)                         # marul
    t.yuvarlak_dik(cx - 0.98 * r, cy + 0.04 * r, cx + 0.98 * r, cy + 0.36 * r, 0.12 * r, (0.420, 0.210, 0.120))   # kofte
    t.yuvarlak_dik(cx - 0.96 * r, cy + 0.38 * r, cx + 0.96 * r, cy + 0.66 * r, 0.14 * r, T_TURUNCU)    # alt ekmek
    for dx, dy in ((-0.45, -0.55), (0.0, -0.70), (0.42, -0.52)):
        t.elips(cx + dx * r, cy + dy * r, 0.09 * r, 0.05 * r, T_KREM)                                 # susam


def _simge_saat(t, cx, cy, r):
    t.daire(cx, cy, r, T_SARI)
    t.daire(cx, cy, 0.76 * r, T_MURDUM_KOYU)
    t.cizgi([(cx, cy), (cx, cy - 0.52 * r)], 0.17 * r, T_SARI)
    t.cizgi([(cx, cy), (cx + 0.40 * r, cy + 0.20 * r)], 0.17 * r, T_SARI)


def _simge_kutu(t, cx, cy, r):
    t.yuvarlak_dik(cx - r, cy - 0.85 * r, cx + r, cy + 0.85 * r, 0.16 * r, T_TURUNCU)
    t.dik(cx - 0.20 * r, cy - 0.85 * r, cx + 0.20 * r, cy + 0.85 * r, T_SEFTALI)
    t.dik(cx - r, cy - 0.32 * r, cx + r, cy - 0.20 * r, (0.700, 0.300, 0.150))


def _simge_konum(t, cx, cy, r):
    t.daire(cx, cy - 0.25 * r, 0.75 * r, T_KETCAP)
    t.poligon([(cx - 0.65 * r, cy + 0.12 * r), (cx + 0.65 * r, cy + 0.12 * r), (cx, cy + r)], T_KETCAP)
    t.daire(cx, cy - 0.25 * r, 0.30 * r, T_KREM)


def _kenar_kopuk(t, tohum):
    """Kagidin dort kenarinda kucuk, duzensiz kopuklar ve tirtiklar (alfa); kenara yakin hafif kir."""
    H, W = t.H, t.W
    ys = (np.arange(H, dtype=np.float32) + 0.5)
    xs = (np.arange(W, dtype=np.float32) + 0.5)
    kenar = np.minimum(np.minimum(xs, W - xs)[None, :], np.minimum(ys, H - ys)[:, None]) / float(W)
    g = _gurultu(H, W, W / 40.0, tohum, 3)
    g2 = _gurultu(H, W, W / 7.0, tohum + 1, 2)
    derin = 0.0015 + 0.010 * np.clip((g - 0.55) / 0.30, 0.0, 1.0) * np.clip((g2 - 0.35) / 0.4, 0.0, 1.0)
    t.alfa[kenar < derin] = 0.0
    kir = np.clip(1.0 - kenar / 0.020, 0.0, 1.0) ** 2 * 0.18
    t.rgb *= 1.0 - kir[:, :, None] * np.asarray((0.35, 0.45, 0.60), dtype=np.float32)[None, None, :]


def afis_tema(en=640, logo=None):
    """Temali "ORDER PLEASE" afisi (toon denemesi; oran 1.414: A2 dik). logo: logo_tema.png dizisi ((h, w, 4), satirlar ustten,
    0-1, duz alfa) ya da None (yedek harfler). Donus: (boy, en, 4) dizi (ustten asagi)."""
    oran = 1.414
    t = Tuval(en, oran, 2, T_KREM)
    k = 0.040
    px0, py0, px1, py1 = k, k, 1.0 - k, 1.175          # resim paneli
    ufuk = 0.960
    ic = lambda X, Y: (X >= px0) & (X < px1) & (Y >= py0) & (Y < py1)
    # gokyuzu: murdum -> pembe -> turuncu -> seftali (ufukta)
    t.degrade(px0, py0, px1, ufuk, [(0.0, T_MURDUM), (0.30, (0.520, 0.170, 0.300)), (0.55, T_PEMBE), (0.78, T_TURUNCU), (1.0, T_SEFTALI)])
    # logonun arkasinda gunes isinlari (merkez logonun ortasinin biraz alti; donusumlu acik dilimler)
    ix, iy = 0.5, 0.330
    for i in range(18):
        a0 = math.radians(i * 20.0)
        a1 = math.radians(i * 20.0 + 10.0)
        R = 1.2
        t.poligon([(ix, iy), (ix + R * math.cos(a0), iy + R * math.sin(a0)), (ix + R * math.cos(a1), iy + R * math.sin(a1))],
                  (1.0, 0.82, 0.55), 0.10)
    # buyuk retro gunes: ufka oturan, alt yarisi seritli
    sx, sy, sr = 0.50, 0.800, 0.255
    ust = lambda X, Y: (Y < ufuk) & ic(X, Y)
    for r_, a_ in ((sr * 1.36, 0.12), (sr * 1.16, 0.18)):
        t.daire(sx, sy, r_, T_SARI, a_, kes=ust)
    t.degrade(sx - sr, sy - sr, sx + sr, sy + sr, [(0.0, (1.0, 0.900, 0.480)), (0.55, T_SARI), (1.0, (0.985, 0.560, 0.230))],
              maske=lambda X, Y: ((X - sx) ** 2 + (Y - sy) ** 2 <= sr * sr) & (Y < ufuk))
    for i in range(5):                               # gunesin alt yarisinda gokyuzu renginde yatay seritler (retro baski)
        yy = sy + sr * (-0.30 + 0.13 * i)
        kal = 0.0045 + 0.0028 * i
        t.elips(sx, sy, sr, sr, (0.985, 0.560, 0.260), 1.0, kes=lambda X, Y, yy=yy, kal=kal: (Y >= yy) & (Y < yy + kal) & (Y < ufuk))
    t.dik(px0, ufuk - 0.0, px1, ufuk + 0.002, T_TURUNCU)
    # bulut seritleri (duz, uzun; gunesin onunden gecen)
    for cx_, cy_, w_ in ((0.20, 0.640, 0.20), (0.80, 0.700, 0.17), (0.66, 0.590, 0.10)):
        t.yuvarlak_dik(cx_ - w_, cy_ - 0.011, cx_ + w_, cy_ + 0.011, 0.011, (1.0, 0.86, 0.66), 0.85)
    _bulut(t, 0.175, 0.700, 0.70, (1.0, 0.880, 0.700), 0.90)
    _bulut(t, 0.860, 0.560, 0.55, (1.0, 0.880, 0.700), 0.80)
    # sehir: uzak (pembe-murdum), yakin (koyu murdum, sari pencereler)
    _sehir(t, ufuk, (0.640, 0.250, 0.330), 41, 0.07, 0.24, px0, px1, None, 1.25)
    _sehir(t, ufuk, (0.420, 0.150, 0.250), 23, 0.05, 0.17, px0, px1, (1.0, 0.780, 0.380))
    _sehir(t, ufuk, T_MURDUM, 77, 0.025, 0.090, px0, px1, (1.0, 0.840, 0.420), 0.9)
    # yol: koyu murdum asfalt, kaldirim, sari kesik serit
    t.degrade(px0, ufuk, px1, py1, [(0.0, (0.300, 0.150, 0.240)), (1.0, T_MURDUM_KOYU)])
    t.dik(px0, ufuk, px1, ufuk + 0.010, (0.800, 0.420, 0.380))
    for i in range(8):
        x = px0 + 0.020 + i * 0.130
        t.poligon([(x, 1.135), (x + 0.075, 1.135), (x + 0.067, 1.147), (x - 0.010, 1.147)], T_SARI, 0.95)
    # kurye: scooter'li (eski cizim, sicak palet), buyuk ve ortada; arkasinda hiz cizgileri ve egzoz pufu
    b = 0.066
    ox, oy = 0.5 - 2.235 * b, 1.118
    for yy, x0_, x1_, a_ in ((oy - 1.9 * b, 0.07, 0.25, 0.9), (oy - 2.7 * b, 0.10, 0.22, 0.7), (oy - 3.5 * b, 0.06, 0.19, 0.55),
                             (oy - 1.1 * b, 0.09, 0.20, 0.5)):
        t.cizgi([(x0_, yy), (x1_, yy)], 0.0065, T_KREM, a_)
    for dx, dy, r_ in ((-0.040, -0.012, 0.018), (-0.068, -0.020, 0.013), (-0.090, -0.026, 0.009)):
        t.daire(ox - 1.0 * b + dx, oy - 0.9 * b + dy, r_, (0.900, 0.820, 0.820), 0.8)
    _kurye(t, ox, oy, b, dict(govde=T_KETCAP, koyu=T_MURDUM_KOYU, acik=T_KREM, kiremit=T_TURUNCU, hardal=T_SARI,
                               pantolon=(0.230, 0.200, 0.380), mont=(0.980, 0.640, 0.180), mont_acik=(1.0, 0.780, 0.360),
                               golge=T_MURDUM_KOYU, golge_alfa=0.45))
    # panelin disina tasanlari kes
    t.dik(0.0, 0.0, 1.0, py0, T_KREM)
    t.dik(0.0, py1, 1.0, oran, T_KREM)
    t.dik(0.0, 0.0, px0, oran, T_KREM)
    t.dik(px1, 0.0, 1.0, oran, T_KREM)
    # logo (ustte): koyu yumusak gölge + resim; yoksa yedek harfler
    if logo is not None:
        lx0, lx1, ly0 = 0.075, 0.925, 0.085
        t.resim(np.concatenate([np.zeros_like(np.asarray(logo, dtype=np.float32)[:, :, :3]) + np.asarray(T_MURDUM_KOYU, dtype=np.float32),
                                np.asarray(logo, dtype=np.float32)[:, :, 3:4]], axis=2), lx0 + 0.010, ly0 + 0.014, lx1 + 0.010, 0.55)
        t.resim(logo, lx0, ly0, lx1)
    else:
        _yedek_logo(t, 0.110)
    # alt bant: murdum, ustunde ince turuncu ve sari cizgi; ortada sari "24/7", iki yanda simgeler
    by0, by1 = py1 + 0.022, oran - k - 0.006
    t.yuvarlak_dik(px0, by0, px1, by1, 0.018, T_MURDUM)
    t.dik(px0 + 0.012, by0 + 0.010, px1 - 0.012, by0 + 0.016, T_TURUNCU)
    cy = (by0 + by1) / 2.0 + 0.006
    h247 = 0.092
    t.yazi("24/7", 0.5 + 0.005, cy - h247 / 2.0 + 0.006, h247, T_MURDUM_KOYU, 0.026, 0.18)
    t.yazi("24/7", 0.5, cy - h247 / 2.0, h247, T_SARI, 0.021, 0.18)
    r = 0.034
    _simge_burger(t, 0.125, cy, r)
    _simge_saat(t, 0.245, cy, r)
    _simge_kutu(t, 0.755, cy, r)
    _simge_konum(t, 0.875, cy, r)
    _yiprat(t, 2031, solma=0.10)
    _kenar_kopuk(t, 2047)
    return t.bitir()


# -------------------------------------------------------------------------------------------------------------- TAKVIM
TAKVIM_ORAN = 46.0 / 30.0          # kartonun boyu / eni (30 x 46 cm)
# Kartonun ustundeki yerler (enin kesri; y yukaridan): resim, marka seridi. Geri kalani yapraklarin arkasinda.
TAKVIM_RESIM = (0.050, 0.060, 0.950, 0.560)
TAKVIM_SERIT = (0.050, 0.580, 0.950, 0.660)


def _cam(t, x, taban, h, renk):
    """Cam agaci silueti: uc kat ucgen ve govde."""
    w = h * 0.36
    t.dik(x - w * 0.07, taban - h * 0.12, x + w * 0.07, taban + 0.001, renk)
    for i, (y_, k_) in enumerate(((0.10, 1.0), (0.36, 0.78), (0.60, 0.55))):
        t.poligon([(x - w * 0.5 * k_, taban - h * y_), (x + w * 0.5 * k_, taban - h * y_), (x, taban - h * min(1.0, y_ + 0.46))], renk)


def _dag(t, x0, x1, taban, tepeler, renk, kar=None):
    """Dag sirasi: tepeler [(x, yukseklik), ...] arasinda kirik cizgi; kar: tepelerin ustunde acik renk ucgenler."""
    pts = [(x0, taban)]
    for x, h in tepeler:
        pts.append((x, taban - h))
    pts.append((x1, taban))
    t.poligon(pts, renk)
    if kar is not None:
        for i in range(1, len(tepeler) - 1):
            x, h = tepeler[i]
            xl, hl = tepeler[i - 1]
            xr, hr = tepeler[i + 1]
            if h <= hl or h <= hr or h < 0.12:
                continue
            f = 0.30
            a = (x + (xl - x) * f, taban - (h + (hl - h) * f))
            b = (x + (xr - x) * f, taban - (h + (hr - h) * f))
            orta = (x - 0.006, taban - h + (h - min(hl, hr)) * f * 0.55)
            t.poligon([(x, taban - h), b, (x + (xr - x) * f * 0.5, b[1] - 0.012), orta, (x + (xl - x) * f * 0.55, a[1] - 0.008), a], kar)


def takvim(en=448):
    """Takvim kartonunun on yuzu. Donus: (boy, en, 4) dizi (ustten asagi)."""
    t = Tuval(en, TAKVIM_ORAN, 2, (0.900, 0.865, 0.770))
    rx0, ry0, rx1, ry1 = TAKVIM_RESIM
    ufuk = ry0 + (ry1 - ry0) * 0.66
    ic = lambda X, Y: (X >= rx0) & (X < rx1) & (Y >= ry0) & (Y < ry1)
    # gok: gun dogumu
    t.degrade(rx0, ry0, rx1, ufuk, [(0.0, (0.250, 0.400, 0.520)), (0.45, (0.560, 0.660, 0.660)), (0.80, (0.955, 0.800, 0.580)), (1.0, (0.975, 0.690, 0.420))])
    gx, gy, gr = 0.665, ufuk - 0.105, 0.070
    t.daire(gx, gy, gr * 1.9, (0.990, 0.900, 0.650), 0.16, kes=ic)
    t.daire(gx, gy, gr * 1.4, (0.990, 0.900, 0.650), 0.22, kes=ic)
    t.daire(gx, gy, gr, (0.995, 0.930, 0.720), 1.0, kes=ic)
    _bulut(t, 0.300, ry0 + 0.105, 0.62, (0.985, 0.930, 0.840), 0.85)
    _bulut(t, 0.820, ry0 + 0.070, 0.42, (0.985, 0.930, 0.840), 0.70)
    # dag siralari: uzak (acik, sisli) -> yakin (koyu)
    _dag(t, rx0, rx1, ufuk, [(0.05, 0.10), (0.16, 0.20), (0.27, 0.13), (0.40, 0.27), (0.50, 0.18), (0.60, 0.11), (0.74, 0.19), (0.86, 0.10), (0.95, 0.15)],
         (0.560, 0.610, 0.680), (0.960, 0.940, 0.900))
    t.dik(rx0, ufuk - 0.035, rx1, ufuk, (0.930, 0.830, 0.700), 0.35)            # ufukta sis
    _dag(t, rx0, rx1, ufuk, [(0.05, 0.06), (0.14, 0.10), (0.24, 0.055), (0.36, 0.12), (0.47, 0.07), (0.58, 0.125), (0.70, 0.06), (0.82, 0.11), (0.95, 0.07)],
         (0.330, 0.430, 0.480))
    _dag(t, rx0, rx1, ufuk, [(0.05, 0.075), (0.13, 0.04), (0.22, 0.065), (0.33, 0.03), (0.62, 0.025), (0.74, 0.06), (0.86, 0.035), (0.95, 0.07)],
         (0.180, 0.290, 0.320))
    # gol: gogun yansimasi, gunesin isik yolu
    t.degrade(rx0, ufuk, rx1, ry1, [(0.0, (0.930, 0.700, 0.470)), (0.35, (0.560, 0.620, 0.630)), (1.0, (0.200, 0.330, 0.420))])
    for i in range(9):
        yy = ufuk + 0.010 + i * 0.016
        w = 0.030 + 0.012 * i + (0.012 if i % 2 else 0.0)
        t.cizgi([(gx - w, yy), (gx + w, yy)], 0.0045, (0.995, 0.900, 0.650), 0.85 - 0.07 * i)
    # yakin kiyi ve cam agaclari (iki yanda), ortada bos su
    kiyi = (0.095, 0.170, 0.175)
    t.poligon([(rx0, ry1), (rx0, ufuk + 0.050), (0.16, ufuk + 0.064), (0.27, ufuk + 0.094), (0.36, ry1)], kiyi)
    t.poligon([(rx1, ry1), (rx1, ufuk + 0.072), (0.86, ufuk + 0.090), (0.78, ry1)], kiyi)
    for x, tb, h in ((0.080, 0.055, 0.215), (0.135, 0.062, 0.165), (0.185, 0.070, 0.235), (0.245, 0.088, 0.150), (0.300, 0.110, 0.115),
                     (0.905, 0.082, 0.200), (0.850, 0.094, 0.140)):
        _cam(t, x, ufuk + tb, h, kiyi)
    # resmin disina tasanlari kes, ince cerceve
    zemin = (0.900, 0.865, 0.770)
    t.dik(0.0, 0.0, 1.0, ry0, zemin)
    t.dik(0.0, ry1, 1.0, TAKVIM_ORAN, zemin)
    t.dik(0.0, 0.0, rx0, TAKVIM_ORAN, zemin)
    t.dik(rx1, 0.0, 1.0, TAKVIM_ORAN, zemin)
    for a, b in (((rx0, ry0), (rx1, ry0)), ((rx1, ry0), (rx1, ry1)), ((rx1, ry1), (rx0, ry1)), ((rx0, ry1), (rx0, ry0))):
        t.cizgi([a, b], 0.004, (0.300, 0.260, 0.220), 0.6)
    # marka seridi: lacivert bant, ortada oyunun adi, iki yaninda ince cizgi
    sx0, sy0, sx1, sy1 = TAKVIM_SERIT
    t.dik(sx0, sy0, sx1, sy1, LACIVERT)
    t.dik(sx0, sy1 - 0.008, sx1, sy1, TURUNCU)
    g = t.yazi("ORDER PLEASE", 0.5, sy0 + 0.021, 0.034, KREM, 0.0072, 0.20)
    for s in (-1, 1):
        t.cizgi([(0.5 + s * (g / 2.0 + 0.035), (sy0 + sy1) / 2.0 - 0.004), (0.5 + s * 0.415, (sy0 + sy1) / 2.0 - 0.004)], 0.003, HARDAL, 0.9)
    # kartonun alti (yapraklarin arkasi): cok hafif cizgili zemin, en altta ince turuncu cizgi
    for i in range(22):
        yy = sy1 + 0.030 + i * 0.038
        if yy < TAKVIM_ORAN - 0.03:
            t.dik(sx0, yy, sx1, yy + 0.002, (0.800, 0.760, 0.660), 0.5)
    t.dik(sx0, TAKVIM_ORAN - 0.040, sx1, TAKVIM_ORAN - 0.034, TURUNCU, 0.9)
    _yiprat(t, 2611, kat_izi=False, solma=0.10, yirtik=False, leke=False)
    return t.bitir()


# ------------------------------------------------------------------ acil cikis tabelasinin isikli yuzu (odul duvari: Geri)
CIKIS_ORAN = 118.0 / 414.0         # yuzun (difuzorun) boyu / eni (414 x 118 mm)
CIKIS_YAZI = (0.535, 0.16, 0.965, 0.84)   # "Geri" yazisinin alani: x0, y0, x1, y1 (x enin, y BOYUN kesri). Render'da bos yesil; arayuz yazar
# Hal -> (yesil orta, yesil kenar, beyaz, sicak nokta payi). sRGB 0-1.
_CIKIS_HAL = dict(
    yanik=((0.105, 0.735, 0.410), (0.045, 0.560, 0.300), (0.965, 1.000, 0.975), 0.026),
    parlak=((0.250, 0.900, 0.560), (0.120, 0.760, 0.430), (1.000, 1.000, 1.000), 0.022),
    sonuk=((0.070, 0.285, 0.185), (0.062, 0.262, 0.170), (0.640, 0.700, 0.660), 0.0),
)


def _kosan_adam(t, ox, oy, b, renk, sola=True):
    """ISO 7010 E001 tarzi kosan adam (ana menudeki "Cikis" simgesiyle ayni durus): bas, one egik govde, iki kol, iki bacak;
    hepsi yuvarlak uclu kalin cizgi. (ox, oy): kutunun sol ustu, b: boyu (enin kesri); kutunun eni 0.86 b. sola: sola kosar."""
    def P(x, y):
        return (ox + ((0.86 - x) if sola else x) * b, oy + y * b)

    t.daire(P(0.55, 0.115)[0], P(0.55, 0.115)[1], 0.108 * b, renk)
    t.cizgi([P(0.485, 0.315), P(0.375, 0.560)], 0.185 * b, renk)                       # govde
    t.cizgi([P(0.500, 0.300), P(0.665, 0.385), P(0.800, 0.290)], 0.085 * b, renk)       # on kol
    t.cizgi([P(0.440, 0.300), P(0.265, 0.335), P(0.180, 0.480)], 0.085 * b, renk)       # arka kol
    t.cizgi([P(0.395, 0.585), P(0.585, 0.685), P(0.555, 0.940)], 0.105 * b, renk)       # on bacak
    t.cizgi([P(0.360, 0.590), P(0.225, 0.770), P(0.045, 0.800)], 0.105 * b, renk)       # arka bacak


def cikis_tabela(en=1104, hal="yanik"):
    """Acil cikis tabelasinin ISIKLI YUZU (difuzor; 414 x 118 mm): yesil zemin, solda SOLA OK, yaninda kapi (beyaz dolu
    dikdortgen) ve kapiya kosan adam (ISO 7010; ana menudeki "Cikis" simgesinin dili), sagda BOS alan ("Geri" yazisini arayuz
    dile gore yazar: CIKIS_YAZI). hal:
      yanik  - icten aydinlatilmis: ortasi parlak, kenarlara dogru hafifce dusen isik; ust ve alt kenar boyunca LED seridinin
               cok hafif sicak noktalari; difuzorun ince tanesi
      parlak - ustune gelince: ayni resim, daha parlak
      sonuk  - isik kesik: koyu yesil plastik, piktogram soluk gri-yesil (isigi render verir)
    Odul duvari betigi 'yanik' / 'parlak' resmini isimaya (Emission), 'sonuk' resmini temel renge baglar."""
    orta, kenar, beyaz, sicak = _CIKIS_HAL[hal]
    t = Tuval(en, CIKIS_ORAN, zemin=orta)
    o = t.oran
    H, W = t.H, t.W
    X, Y = np.meshgrid((np.arange(W, dtype=np.float32) + 0.5) / W, (np.arange(H, dtype=np.float32) + 0.5) / H)
    # icten aydinlanma: kenara uzaklik (boyun kesri) kisaldikca isik duser; koseler biraz daha
    dx = np.minimum(X, 1.0 - X) / o
    dy = np.minimum(Y, 1.0 - Y)
    k = np.clip(np.minimum(dx, dy) / 0.30, 0.0, 1.0)
    k = k * k * (3.0 - 2.0 * k)
    kose = np.clip(np.hypot(np.clip(0.30 - dx, 0.0, 1.0), np.clip(0.30 - dy, 0.0, 1.0)) / 0.42, 0.0, 1.0)
    k = np.clip(k - 0.35 * kose * kose, 0.0, 1.0)
    for c in range(3):
        t.rgb[:, :, c] = kenar[c] + (orta[c] - kenar[c]) * k
    if sicak > 0.0:
        # LED seridi: ust ve alt kenarin hemen icinde esit aralikli, cok yumusak sicak noktalar (difuzor dagitmis)
        nokta = np.zeros((H, W), dtype=np.float32)
        n = 11
        for sira, yy in enumerate((0.10, 0.90)):
            for i in range(n):
                cx = (i + 0.5 + 0.18 * (sira - 0.5)) / n
                nokta += np.exp(-(((X - cx) / 0.030) ** 2 + ((Y - yy) / 0.20) ** 2))
        t.rgb += (sicak * np.clip(nokta, 0.0, 1.2))[:, :, None] * np.asarray((0.75, 1.0, 0.85), dtype=np.float32)[None, None, :]
        tane = _gurultu(H, W, max(2, W // 260), 4107, 2) - 0.5          # difuzorun ince tanesi (cok hafif)
        t.rgb *= (1.0 + 0.030 * tane)[:, :, None]
    else:
        tane = _gurultu(H, W, max(2, W // 180), 4107, 2) - 0.5
        t.rgb *= (1.0 + 0.060 * tane)[:, :, None]
    # piktogramlar (olculer enin kesri; boy = o)
    b = 0.70 * o                           # piktogram boyu
    y0 = (o - b) / 2.0
    # sola ok: govde + ucgen bas
    ax0, ax1, ay = 0.040, 0.185, o / 2.0
    bas = 0.42 * b
    t.poligon([(ax0, ay), (ax0 + bas, ay - 0.36 * b), (ax0 + bas, ay + 0.36 * b)], beyaz)
    t.dik(ax0 + bas - 0.002, ay - 0.135 * b, ax1, ay + 0.135 * b, beyaz)
    # kapi: beyaz dolu dikdortgen (ana menu simgesindeki gibi), ince yesil ic cizgi
    kx0, kx1 = 0.222, 0.222 + 0.42 * b
    t.yuvarlak_dik(kx0, y0 - 0.02 * b, kx1, y0 + 1.02 * b, 0.03 * b, beyaz)
    # kosan adam: kapiya (sola) kosar; on eli kapinin ustune biner (ince yesil kontur ayirir)
    mx = kx1 + 0.02 * b
    yesil = tuple(0.5 * (orta[c] + kenar[c]) for c in range(3))
    t.cizgi([(mx + (0.86 - 0.665) * b, y0 + 0.385 * b), (mx + (0.86 - 0.800) * b, y0 + 0.290 * b)], 0.145 * b, yesil)
    _kosan_adam(t, mx, y0, b, beyaz, True)
    if hal == "sonuk":
        # sonuk difuzor: ustte cok hafif acik bant (plastigin donuk yansimasi)
        t.rgb += (0.020 * np.clip(1.0 - Y / 0.35, 0.0, 1.0))[:, :, None]
    t.rgb = np.clip(t.rgb, 0.0, 1.0)
    return t.bitir()


if __name__ == "__main__":
    import os
    import sys
    from PIL import Image
    klasor = sys.argv[1] if len(sys.argv) > 1 else "."
    logo_yol = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Resources", "UI", "AnaMenu", "logo_tema.png")
    logo = np.asarray(Image.open(logo_yol).convert("RGBA"), dtype=np.float32) / 255.0 if os.path.isfile(logo_yol) else None
    for ad, f in (("afis", afis), ("takvim", takvim), ("afis_tema", lambda: afis_tema(640, logo)),
                  ("cikis_yanik", lambda: cikis_tabela(1104, "yanik")), ("cikis_parlak", lambda: cikis_tabela(1104, "parlak")),
                  ("cikis_sonuk", lambda: cikis_tabela(1104, "sonuk"))):
        a = f()
        Image.fromarray((a * 255.0 + 0.5).astype(np.uint8), "RGBA").save(os.path.join(klasor, "onizleme_%s.png" % ad))
        print(ad, a.shape)
