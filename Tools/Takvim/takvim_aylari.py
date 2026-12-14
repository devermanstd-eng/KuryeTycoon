# -*- coding: utf-8 -*-
"""Order Please (Kurye Tycoon) - duvar takvimlerinin ust resmi: 12 ay icin 12 katmanli, stilize illustrasyon.
Blender GEREKMEZ: Python 3 + Pillow + numpy. Repo kokunden:  python3 Tools/Takvim/takvim_aylari.py
    python3 Tools/Takvim/takvim_aylari.py 4 11          # yalniz o aylar
    python3 Tools/Takvim/takvim_aylari.py --kayitlar    # ek olarak Resources/UI/Kayitlar/takvim_NN.png (asagida)
Cikti: Resources/UI/Takvim/ay_01.png ... ay_12.png (564 x 300; takvim sayfasindaki resim alaninin orani 1.88). TEK SET, iki
takvim de bunu kullanir:
  * ana menu garajindaki takvim (Scripts/UI/Arayuz/UiAnaMenuTakvim.cs: AmgTakvimAyDokusu) dosyayi dogrudan gosterir;
  * Kayitli oyunlar sahnesindeki takvim (UiKayitlarYazi.cs) Resources/UI/Kayitlar/takvim_NN.png'yi gosterir: AYNI resim, sahnedeki
    bos takvim kagidinin isigiyla carpilmis hali. Onu tam uretimde Tools/Blender/kayitlar_sahne.py yazar (ay_NN.png'yi okur);
    render almadan yenilemek icin --kayitlar (diskteki sahne.png + yerlesim.json > canli > takvimGorsel'den ayni hesabi yapar).
Hepsi ayni dilde: gecisli gok, gunes / ay ve halesi, bulutlar, uzakta sehir silueti, isikli pencereli ayrintili binalar (cati,
baca, tente, dukkan), kaldirim, yol ve yolda turuncu teslimat kutulu Order Please kuryesi (motor ya da bisiklet); aya ozgu olan
hava (kar, yagmur, yaprak, cicek), bitki ve esya. Sol ustte "ORDER PLEASE" rozeti (ozel ad: dil gerektirmez). Rastgelelik
tohumlu: her calismada ayni resimler. Cizim 4 kat buyuk tuvalde yapilir, sonra kucultulur (kenar yumusatma).
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

G, Y = 564, 300                # cikti (piksel): ekranda en cok ~340 px genis gorunur (4K); mipmap acik (ArayuzDokuAyari.cs)
TG, TY = 376.0, 200.0          # tasarim birimi (x saga, y asagi): butun cizim bu olcude
K = 4                          # ust ornekleme
S = G / TG * K                 # tasarim birimi -> calisma pikseli
W, H = G * K, Y * K
KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KAYITLAR_BOY = (376, 200)      # Kayitlar sahnesindeki isikli kopyanin boyu (kayitlar_sahne.py > KYT_BOY ile ayni)
TURUNCU = '#E8731C'            # marka rengi (teslimat kutusu, rozet)


def rgb(h):
    if isinstance(h, str):
        h = h.lstrip('#')
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    return tuple(int(c) for c in h[:3])


def kar(a, b, t):
    """Iki rengin karisimi (t = 0: a, 1: b)."""
    a, b = rgb(a), rgb(b)
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


class Tuval:
    """Cizim yuzeyi. Koordinatlar tasarim birimi; sekiller saydamlikla (a) dogrudan karistirilir."""

    def __init__(s, tohum):
        s.im = Image.new('RGB', (W, H), (0, 0, 0))
        s.rr = random.Random(tohum)
        s.isiklar = []            # yanan pencereler / lambalar: (x0, y0, x1, y1, renk): sonradan parilti gecisi
        s._d()

    def _d(s):
        s.d = ImageDraw.Draw(s.im, 'RGBA')

    @staticmethod
    def _f(renk, a=1.0):
        r = rgb(renk)
        return (r[0], r[1], r[2], int(round(255 * max(0.0, min(1.0, a)))))

    # ---- temel sekiller
    def dik(s, x0, y0, x1, y1, renk, a=1.0, r=0.0):
        if x1 < x0:
            x0, x1 = x1, x0
        if y1 < y0:
            y0, y1 = y1, y0
        k = (x0 * S, y0 * S, x1 * S, y1 * S)
        if r > 0:
            s.d.rounded_rectangle(k, min(r * S, (k[2] - k[0]) / 2.0, (k[3] - k[1]) / 2.0), fill=s._f(renk, a))
        else:
            s.d.rectangle(k, fill=s._f(renk, a))

    def elips(s, cx, cy, rx, ry, renk, a=1.0):
        s.d.ellipse(((cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S), fill=s._f(renk, a))

    def daire(s, cx, cy, r, renk, a=1.0):
        s.elips(cx, cy, r, r, renk, a)

    def cok(s, pts, renk, a=1.0):
        s.d.polygon([(x * S, y * S) for x, y in pts], fill=s._f(renk, a))

    def dilim(s, cx, cy, rx, ry, a0, a1, renk, a=1.0):
        s.d.pieslice(((cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S), a0, a1, fill=s._f(renk, a))

    def cizgi(s, pts, renk, kal, a=1.0, yuvarlak=True):
        p = [(x * S, y * S) for x, y in pts]
        w = max(1, int(round(kal * S)))
        s.d.line(p, fill=s._f(renk, a), width=w, joint='curve')
        if yuvarlak and a >= 0.999 and w > 2:
            for x, y in (p[0], p[-1]):
                s.d.ellipse((x - w / 2.0, y - w / 2.0, x + w / 2.0, y + w / 2.0), fill=s._f(renk, a))

    # ---- gecisli dolgu, parilti, katman
    def gecis(s, x0, y0, x1, y1, duraklar, maske_fn=None, yatay=False, a=1.0):
        """Dikdortgene (ya da maske_fn'nin cizdigi sekle) cok durakli renk gecisi. duraklar: [(0-1, renk)]."""
        bx0, by0 = max(0, int(math.floor(x0 * S))), max(0, int(math.floor(y0 * S)))
        bx1, by1 = min(W, int(math.ceil(x1 * S))), min(H, int(math.ceil(y1 * S)))
        w, h = bx1 - bx0, by1 - by0
        if w < 1 or h < 1:
            return
        n = w if yatay else h
        t = (np.arange(n) + 0.5) / n
        ts = [d[0] for d in duraklar]
        cs = [rgb(d[1]) for d in duraklar]
        serit = np.stack([np.interp(t, ts, [c[k] for c in cs]) for k in range(3)], axis=1)
        arr = np.broadcast_to(serit[None, :, :] if yatay else serit[:, None, :], (h, w, 3)).astype(np.uint8)
        img = Image.fromarray(np.ascontiguousarray(arr), 'RGB')
        m = Image.new('L', (w, h), 0 if maske_fn else 255)
        if maske_fn:
            maske_fn(ImageDraw.Draw(m), lambda x, y: (x * S - bx0, y * S - by0))
        if a < 0.999:
            m = m.point(lambda v: int(v * a))
        s.im.paste(img, (bx0, by0), m)

    def gecis_cok(s, pts, duraklar, a=1.0, yatay=False):
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        s.gecis(min(xs), min(ys), max(xs), max(ys), duraklar, lambda md, P: md.polygon([P(x, y) for x, y in pts], fill=255), yatay, a)

    def isilti(s, cx, cy, r, renk, guc=1.0, ry=None, us=2.0):
        """Yumusak isik halesi (ekran karisimi): merkezde guc, r'de sifir."""
        ry = r if ry is None else ry
        bx0, by0 = max(0, int((cx - r) * S)), max(0, int((cy - ry) * S))
        bx1, by1 = min(W, int((cx + r) * S) + 1), min(H, int((cy + ry) * S) + 1)
        if bx1 <= bx0 or by1 <= by0:
            return
        arr = np.asarray(s.im.crop((bx0, by0, bx1, by1)), dtype=np.float32)
        yy, xx = np.mgrid[by0:by1, bx0:bx1].astype(np.float32)
        d = np.sqrt(((xx - cx * S) / (r * S)) ** 2 + ((yy - cy * S) / (ry * S)) ** 2)
        f = (np.clip(1.0 - d, 0.0, 1.0) ** us * guc)[:, :, None]
        c = np.array(rgb(renk), dtype=np.float32)[None, None, :] / 255.0
        out = 255.0 - (255.0 - arr) * (1.0 - np.clip(f * c, 0.0, 1.0))
        s.im.paste(Image.fromarray(out.astype(np.uint8), 'RGB'), (bx0, by0))

    def katman(s):
        k = Image.new('RGB', (W, H), (0, 0, 0))
        return k, ImageDraw.Draw(k, 'RGBA')

    def ekran(s, katman, bulanik=0.0):
        if bulanik > 0:
            katman = katman.filter(ImageFilter.GaussianBlur(bulanik * S))
        s.im = ImageChops.screen(s.im, katman)
        s._d()

    def sis(s, y0, y1, renk, a, ust_yumusak=True):
        """Yatay sis / pus bandi: ortasinda a, kenarlara dogru saydam."""
        bx = (0, max(0, int(y0 * S)), W, min(H, int(y1 * S)))
        h = bx[3] - bx[1]
        if h < 2:
            return
        t = (np.arange(h) + 0.5) / h
        al = (np.sin(t * math.pi) ** 1.2 if ust_yumusak else t) * a * 255.0
        m = Image.fromarray(np.broadcast_to(al[:, None], (h, W)).astype(np.uint8), 'L')
        s.im.paste(Image.new('RGB', (W, h), rgb(renk)), (0, bx[1]), m)

    # ---- gok
    def gok(s, duraklar, y1=TY):
        s.gecis(0, 0, TG, y1, duraklar)

    def yildizlar(s, n, y_alt=110.0):
        for _ in range(n):
            x, y = s.rr.random() * TG, s.rr.random() * y_alt
            r = s.rr.choice((0.35, 0.35, 0.5, 0.7))
            s.daire(x, y, r, '#FFFBE8', (0.45 + 0.55 * s.rr.random()) * (1.0 - 0.6 * y / y_alt))
            if r > 0.6:
                s.isilti(x, y, 3.0, '#DDE6FF', 0.35)

    def gunes(s, cx, cy, r, renk, hale='#FFE9A8', guc=0.55):
        s.isilti(cx, cy, r * 5.5, hale, guc * 0.55)
        s.isilti(cx, cy, r * 2.4, hale, guc)
        s.daire(cx, cy, r, renk)
        s.daire(cx - r * 0.18, cy - r * 0.18, r * 0.72, kar(renk, '#FFFFFF', 0.35), 0.55)

    def hilal(s, cx, cy, r, gok_renk):
        s.isilti(cx, cy, r * 5.0, '#C9D8FF', 0.30)
        s.isilti(cx, cy, r * 2.2, '#E6EEFF', 0.45)
        s.daire(cx, cy, r, '#F6F2DC')
        s.daire(cx + r * 0.46, cy - r * 0.22, r * 0.86, gok_renk)

    def bulut(s, cx, cy, b, ust='#FFFFFF', alt='#DCE6F2', a=1.0):
        toplar = ((0.0, -0.10, 1.0), (-0.95, 0.12, 0.62), (0.90, 0.10, 0.72), (0.38, -0.46, 0.70), (-0.42, -0.34, 0.60), (1.55, 0.26, 0.40), (-1.50, 0.26, 0.38))
        taban = cy + 0.42 * b

        def m(md, P):
            for dx, dy, r in toplar:
                x0, y0 = P(cx + (dx - r) * b, cy + (dy - r * 0.78) * b)
                x1, y1 = P(cx + (dx + r) * b, cy + (dy + r * 0.78) * b)
                md.ellipse((x0, y0, x1, y1), fill=255)
            x0, y0 = P(cx - 2.2 * b, taban)
            x1, y1 = P(cx + 2.2 * b, cy + 1.4 * b)
            md.rectangle((x0, y0, x1, y1), fill=0)
            x0, y0 = P(cx - 1.86 * b, cy + 0.02 * b)
            x1, y1 = P(cx + 1.92 * b, taban)
            md.rounded_rectangle((x0, y0, x1, y1), (y1 - y0) / 2.0, fill=255)
        s.gecis(cx - 2.2 * b, cy - 1.3 * b, cx + 2.2 * b, taban + 0.1, [(0.0, ust), (0.55, kar(ust, alt, 0.35)), (1.0, alt)], m, a=a)

    # ---- sehir
    def siluet(s, taban, renk, en=(9, 22), boy=(14, 46), isik=None, x0=-4.0, x1=TG + 4.0):
        """Uzak sehir silueti: farkli boyda bloklar, yer yer sivri cati / kubbe / anten; isik: seyrek yanan pencere rengi."""
        rr = s.rr
        x = x0
        while x < x1:
            w = rr.uniform(*en)
            h = rr.uniform(*boy) * (0.7 + 0.6 * rr.random())
            s.dik(x, taban - h, x + w, taban + 1, renk)
            sec = rr.random()
            if sec < 0.16:
                s.cok([(x, taban - h), (x + w, taban - h), (x + w / 2.0, taban - h - w * 0.55)], renk)
            elif sec < 0.26:
                s.dilim(x + w / 2.0, taban - h, w * 0.42, w * 0.42, 180, 360, renk)
                s.cizgi([(x + w / 2.0, taban - h - w * 0.42), (x + w / 2.0, taban - h - w * 0.42 - 5)], renk, 0.5)
            elif sec < 0.44:
                s.dik(x + w * 0.25, taban - h - 3.5, x + w * 0.7, taban - h, renk)
            elif sec < 0.54:
                s.cizgi([(x + w * 0.6, taban - h), (x + w * 0.6, taban - h - 7)], renk, 0.45)
            if isik:
                for _ in range(int(w * h / 46.0)):
                    px, py = x + 1.2 + rr.random() * (w - 2.8), taban - h + 2 + rr.random() * (h - 5)
                    s.dik(px, py, px + 0.9, py + 1.2, isik, 0.5 + 0.4 * rr.random())
            x += w + rr.uniform(-1.0, 2.2)

    def bina(s, x0, x1, taban, tepe, renk, gece=0.0, kar_var=False, cati='#8C4A3A', cam='#6E8CA8', dukkan=None, tur=None, isik_renk=('#FFD27A', '#FFBE62', '#FFE7A6')):
        """Ayrintili bina: gecisli cephe, yan golge, cati (duz / ucgen / mansard / kademeli), baca / anten / su deposu, kat
        silmeleri, cerceveli pencereler (gece: bir kismi yanar; gunduz: cam yansimasi), zemin katta dukkan (tente, vitrin, kapi)."""
        rr = s.rr
        w = x1 - x0
        koyu = kar(renk, '#1A1420', 0.38)
        acik = kar(renk, '#FFFFFF', 0.22)
        s.gecis(x0, tepe, x1, taban, [(0.0, kar(renk, '#FFFFFF', 0.07)), (1.0, kar(renk, '#000000', 0.14))])
        s.dik(x1 - w * 0.10, tepe, x1, taban, '#000000', 0.10)
        s.dik(x0, tepe, x0 + 0.8, taban, '#FFFFFF', 0.10)
        tur = tur or rr.choice(('duz', 'duz', 'ucgen', 'mansard', 'kademe'))
        ust = tepe
        if tur == 'duz':
            s.dik(x0 - 0.9, tepe - 1.8, x1 + 0.9, tepe + 0.8, koyu)
            s.dik(x0 - 0.9, tepe - 1.8, x1 + 0.9, tepe - 1.1, acik, 0.5)
            ust = tepe - 1.8
            sec = rr.random()
            if sec < 0.35:                                                  # su deposu
                tx = x0 + w * rr.uniform(0.25, 0.65)
                s.cizgi([(tx - 2, ust), (tx - 2, ust - 3.5)], koyu, 0.5)
                s.cizgi([(tx + 2, ust), (tx + 2, ust - 3.5)], koyu, 0.5)
                s.dik(tx - 3.2, ust - 8.5, tx + 3.2, ust - 3.2, kar(koyu, renk, 0.4), r=0.8)
                s.cok([(tx - 3.6, ust - 8.3), (tx + 3.6, ust - 8.3), (tx, ust - 11)], koyu)
            elif sec < 0.7:                                                 # anten
                tx = x0 + w * rr.uniform(0.2, 0.8)
                s.cizgi([(tx, ust), (tx, ust - 10)], koyu, 0.45)
                for k in (3.5, 6, 8.5):
                    s.cizgi([(tx - 2.2 + k * 0.12, ust - k), (tx + 2.2 - k * 0.12, ust - k)], koyu, 0.35)
            else:                                                           # merdiven kulesi
                s.dik(x0 + w * 0.55, ust - 5.5, x0 + w * 0.85, ust, kar(renk, '#000000', 0.2))
                s.dik(x0 + w * 0.53, ust - 6.4, x0 + w * 0.87, ust - 5.4, koyu)
        elif tur == 'ucgen':
            tz = tepe - w * 0.30
            s.cok([(x0 - 1.2, tepe + 0.6), (x1 + 1.2, tepe + 0.6), ((x0 + x1) / 2.0, tz)], cati)
            s.cok([((x0 + x1) / 2.0, tz), (x1 + 1.2, tepe + 0.6), (x1 - w * 0.2, tepe + 0.6)], '#000000', 0.14)
            s.daire((x0 + x1) / 2.0, tepe - w * 0.10, min(2.0, w * 0.07), kar(cam, '#000000', 0.2))
            bx = x0 + w * 0.72
            s.dik(bx, tz + w * 0.10, bx + 2.6, tepe - 0.5, kar(cati, '#000000', 0.25))
            s.dik(bx - 0.4, tz + w * 0.10 - 1.0, bx + 3.0, tz + w * 0.10, koyu)
            ust = tz
        elif tur == 'mansard':
            s.cok([(x0 - 1.0, tepe + 0.6), (x0 + w * 0.10, tepe - 6.5), (x1 - w * 0.10, tepe - 6.5), (x1 + 1.0, tepe + 0.6)], cati)
            s.dik(x0 + w * 0.10, tepe - 7.2, x1 - w * 0.10, tepe - 6.3, kar(cati, '#FFFFFF', 0.25))
            n = max(1, int(w / 9.0))
            for k in range(n):                                              # cati pencereleri
                cx = x0 + w * (k + 0.5) / n
                s.dik(cx - 1.5, tepe - 5.2, cx + 1.5, tepe - 0.6, acik)
                yan = rr.random() < gece
                s.dik(cx - 1.0, tepe - 4.6, cx + 1.0, tepe - 1.0, rr.choice(isik_renk) if yan else kar(cam, '#000000', 0.25))
                if yan:
                    s.isiklar.append((cx - 1.0, tepe - 4.6, cx + 1.0, tepe - 1.0, isik_renk[0]))
            bx = x0 + w * 0.18
            s.dik(bx, tepe - 11, bx + 2.4, tepe - 6.5, kar(cati, '#000000', 0.3))
            ust = tepe - 7.2
        else:                                                               # kademeli: ustte dar bir kat daha
            kx0, kx1 = x0 + w * 0.16, x1 - w * 0.16
            s.gecis(kx0, tepe - 8, kx1, tepe, [(0.0, kar(renk, '#FFFFFF', 0.10)), (1.0, renk)])
            s.dik(kx0 - 0.7, tepe - 9.2, kx1 + 0.7, tepe - 7.8, koyu)
            s.dik(x0 - 0.9, tepe - 1.2, x1 + 0.9, tepe + 0.8, koyu)
            cx = (kx0 + kx1) / 2.0
            yan = rr.random() < gece
            s.dik(cx - 2.6, tepe - 6.2, cx + 2.6, tepe - 2.2, rr.choice(isik_renk) if yan else kar(cam, '#000000', 0.2))
            if yan:
                s.isiklar.append((cx - 2.6, tepe - 6.2, cx + 2.6, tepe - 2.2, isik_renk[0]))
            ust = tepe - 9.2
        if kar_var:                                                         # catida kar ortusu
            if tur == 'ucgen':
                tz = tepe - w * 0.30
                s.cok([(x0 - 1.6, tepe + 0.4), ((x0 + x1) / 2.0, tz - 1.2), (x1 + 1.6, tepe + 0.4), (x1 - 1.0, tepe + 0.9), ((x0 + x1) / 2.0, tz + 2.2), (x0 + 1.0, tepe + 0.9)], '#F4F8FF')
            elif tur == 'kademe':
                s.dik(x0 + w * 0.16 - 1.0, tepe - 10.6, x1 - w * 0.16 + 1.0, tepe - 8.6, '#F4F8FF', r=1.0)
                s.dik(x0 - 1.2, tepe - 2.4, x0 + w * 0.16, tepe - 0.6, '#F4F8FF', r=0.9)
                s.dik(x1 - w * 0.16, tepe - 2.4, x1 + 1.2, tepe - 0.6, '#F4F8FF', r=0.9)
            elif tur == 'mansard':
                s.dik(x0 + w * 0.10 - 0.6, tepe - 8.6, x1 - w * 0.10 + 0.6, tepe - 6.6, '#F4F8FF', r=1.0)
            else:
                s.dik(x0 - 1.3, tepe - 3.4, x1 + 1.3, tepe - 1.2, '#F4F8FF', r=1.1)
        # pencereler
        dukkan_boy = 15.0 if dukkan else 4.0
        pw, ph = (4.4, 6.0) if w > 26 else (3.8, 5.4)
        n = max(1, int((w - 3.0) / (pw + 3.0)))
        bos = (w - n * pw) / (n + 1.0)
        y = tepe + 4.2
        kat = 0
        while y + ph < taban - dukkan_boy - 1.5:
            if kat > 0:
                s.dik(x0, y - 2.1, x1, y - 1.6, koyu, 0.25)                 # kat silmesi
            for k in range(n):
                px = x0 + bos + k * (pw + bos)
                s.dik(px - 0.6, y - 0.6, px + pw + 0.6, y + ph + 0.6, acik, 0.85)
                yan = rr.random() < gece
                if yan:
                    c = rr.choice(isik_renk)
                    s.gecis(px, y, px + pw, y + ph, [(0.0, kar(c, '#FFFFFF', 0.25)), (1.0, kar(c, '#E8862C', 0.25))])
                    if rr.random() < 0.35:                                  # perde / siluet
                        s.dik(px, y, px + pw * 0.38, y + ph, kar(c, '#7A3A18', 0.35), 0.8)
                    s.isiklar.append((px, y, px + pw, y + ph, c))
                else:
                    kc = kar(cam, '#0E1626', 0.55 if gece > 0.3 else 0.12)
                    s.gecis(px, y, px + pw, y + ph, [(0.0, kar(kc, '#FFFFFF', 0.20)), (1.0, kc)])
                    if gece < 0.3:
                        s.cok([(px, y + ph * 0.55), (px + pw * 0.6, y), (px + pw, y), (px + pw * 0.2, y + ph)], '#FFFFFF', 0.22)
                s.dik(px + pw / 2.0 - 0.22, y, px + pw / 2.0 + 0.22, y + ph, acik, 0.9)
                s.dik(px, y + ph * 0.42, px + pw, y + ph * 0.42 + 0.4, acik, 0.9)
                s.dik(px - 1.0, y + ph + 0.5, px + pw + 1.0, y + ph + 1.3, koyu, 0.55)   # denizlik
                if kar_var:
                    s.dik(px - 1.1, y + ph - 0.1, px + pw + 1.1, y + ph + 0.8, '#F4F8FF', r=0.5)
            y += ph + 4.6
            kat += 1
        # zemin kat
        if dukkan:
            zy = taban - dukkan_boy
            s.dik(x0, zy, x1, taban, kar(renk, '#000000', 0.22))
            vit_isik = gece > 0.15
            vx0, vx1 = x0 + 2.2, x1 - 8.5
            if vx1 - vx0 > 5:
                if vit_isik:
                    s.gecis(vx0, zy + 5.2, vx1, taban - 2.2, [(0.0, '#FFE7A6'), (1.0, '#FFB85C')])
                    s.isiklar.append((vx0, zy + 5.2, vx1, taban - 2.2, '#FFD27A'))
                else:
                    s.gecis(vx0, zy + 5.2, vx1, taban - 2.2, [(0.0, kar(cam, '#FFFFFF', 0.35)), (1.0, kar(cam, '#0E1626', 0.2))])
                    s.cok([(vx0, taban - 4), (vx0 + 5, zy + 5.2), (vx0 + 8, zy + 5.2), (vx0 + 2, taban - 2.2), (vx0, taban - 2.2)], '#FFFFFF', 0.20)
                for k in range(1, int((vx1 - vx0) / 6.0) + 1):
                    px = vx0 + k * (vx1 - vx0) / (int((vx1 - vx0) / 6.0) + 1.0)
                    s.dik(px - 0.2, zy + 5.2, px + 0.2, taban - 2.2, koyu, 0.7)
                s.dik(vx0 - 0.5, taban - 2.3, vx1 + 0.5, taban - 1.5, acik, 0.8)
            # kapi
            s.dik(x1 - 7.2, zy + 4.4, x1 - 2.2, taban, kar(dukkan, '#1A1420', 0.45))
            s.dik(x1 - 6.4, zy + 5.4, x1 - 3.0, taban - 5.5, '#FFD890' if vit_isik else kar(cam, '#FFFFFF', 0.2), 0.9)
            s.daire(x1 - 3.2, taban - 4.2, 0.4, '#F2D48A')
            # tente: cizgili, dalgali etek
            ty0, ty1 = zy - 0.6, zy + 4.4
            m_ = max(4, int((w + 2.0) / 3.2))
            for k in range(m_):
                a0, a1 = x0 - 1.0 + (w + 2.0) * k / m_, x0 - 1.0 + (w + 2.0) * (k + 1) / m_
                c = dukkan if k % 2 == 0 else '#FBF3E4'
                s.cok([(a0 + 0.9, ty0), (a1 + 0.9 if k == m_ - 1 else a1 + 0.9, ty0), (a1, ty1), (a0, ty1)], c)
                s.dilim((a0 + a1) / 2.0, ty1 - 0.05, (a1 - a0) / 2.0, 1.3, 0, 180, c)
            s.dik(x0 - 1.0, ty1 - 0.2, x1 + 1.0, ty1 + 0.5, '#000000', 0.12)
            if kar_var:
                s.dik(x0 - 0.6, ty0 - 1.4, x1 + 1.6, ty0 + 0.5, '#F4F8FF', r=0.9)
        else:
            cx = x0 + w * rr.uniform(0.3, 0.7)
            s.dik(cx - 2.4, taban - 8.5, cx + 2.4, taban, kar(renk, '#1A1420', 0.55))
            s.dilim(cx, taban - 8.5, 2.4, 2.2, 180, 360, kar(renk, '#1A1420', 0.55))
            s.dik(cx - 1.6, taban - 7.6, cx + 1.6, taban - 4.6, '#FFD890' if gece > 0.3 else kar(cam, '#FFFFFF', 0.15), 0.85)
            s.dik(cx - 3.6, taban - 0.9, cx + 3.6, taban, acik, 0.6)
        return ust

    def binalar(s, taban, palet, gece=0.0, kar_var=False, cati=('#8C4A3A', '#6A4A5A', '#4E5A6E'), cam='#6E8CA8', dukkanlar=('#C8392F', '#2F7D6B', '#2F5E8C', '#D9902A'),
                boy=(58, 104), x0=-6.0, x1=TG + 6.0, bosluk=None):
        """Sokak boyunca bina sirasi. bosluk: (xa, xb) araliginda bina cizilmez (meydan / agac icin)."""
        rr = s.rr
        x = x0
        while x < x1:
            w = rr.uniform(26, 44)
            if bosluk and x + w > bosluk[0] and x < bosluk[1]:
                x = bosluk[1]
                continue
            h = rr.uniform(*boy)
            s.bina(x, x + w, taban, taban - h, rr.choice(palet), gece, kar_var, rr.choice(cati), cam, rr.choice(dukkanlar) if rr.random() < 0.62 else None)
            x += w + rr.choice((0.0, 0.0, 0.6))

    def pencere_isiltisi(s, guc=0.75, bulanik=2.4):
        if not s.isiklar:
            return
        k, kd = s.katman()
        for (x0, y0, x1, y1, c) in s.isiklar:
            r = rgb(c)
            kd.rectangle((x0 * S - S * 0.6, y0 * S - S * 0.6, x1 * S + S * 0.6, y1 * S + S * 0.6), fill=(int(r[0] * guc), int(r[1] * guc * 0.9), int(r[2] * guc * 0.7), 255))
        s.ekran(k, bulanik)
        s.isiklar = []

    # ---- sokak
    def sokak(s, yk, kaldirim='#B9B2A6', asfalt=('#4A4B55', '#35363F'), serit='#F2E7CF', bordur='#8E8A82', serit_y=None):
        """Kaldirim (yk'den), bordur ve yol; serit_y: kesik orta cizgi."""
        s.gecis(0, yk, TG, yk + 8.5, [(0.0, kar(kaldirim, '#FFFFFF', 0.10)), (1.0, kar(kaldirim, '#000000', 0.08))])
        for x in range(-4, int(TG) + 8, 9):
            s.cizgi([(x, yk), (x - 2.2, yk + 8.5)], '#000000', 0.25, 0.10, False)
        s.dik(0, yk + 8.5, TG, yk + 10.2, bordur)
        s.dik(0, yk + 8.5, TG, yk + 9.0, '#FFFFFF', 0.22)
        s.gecis(0, yk + 10.2, TG, TY, [(0.0, asfalt[0]), (1.0, asfalt[1])])
        if serit_y is not None and serit:
            x = -6.0 + s.rr.random() * 6
            while x < TG:
                s.cok([(x, serit_y), (x + 17, serit_y), (x + 16, serit_y + 1.7), (x - 1, serit_y + 1.7)], serit, 0.85)
                x += 31

    def yansima(s, yk, boy=40.0, a=0.30, kaynak=46.0):
        """Islak yolda yansima: yk'nin ustundeki 'kaynak' yuksekligindeki serit ters cevrilip bulaniklastirilir, yola soluk basilir."""
        y0, y1 = int((yk - kaynak) * S), int((yk + 4) * S)
        d0, d1 = int((yk + 10.2) * S), min(H, int((yk + 10.2 + boy) * S))
        if d1 - d0 < 2 or y0 < 0:
            return
        k = s.im.crop((0, y0, W, y1)).transpose(Image.FLIP_TOP_BOTTOM).resize((W, d1 - d0), Image.BILINEAR)
        k = k.filter(ImageFilter.GaussianBlur(1.1 * S)).filter(ImageFilter.BoxBlur(0)).resize((W, d1 - d0))
        t = (np.arange(d1 - d0) + 0.5) / (d1 - d0)
        m = Image.fromarray(np.broadcast_to(((1.0 - t) ** 0.7 * a * 255.0)[:, None], (d1 - d0, W)).astype(np.uint8), 'L')
        s.im.paste(k, (0, d0), m)

    def lamba(s, x, yk, boy=46.0, yanik=True, renk='#2A2C36', isik='#FFD890', yon=1):
        """Sokak lambasi: direk, kivrik kol, fener; yanikken hale ve yere dusen isik."""
        ust = yk + 3.0 - boy
        s.cizgi([(x, yk + 3.5), (x, ust + 5)], renk, 1.0)
        s.dik(x - 1.3, yk + 1.0, x + 1.3, yk + 3.8, renk, r=0.4)
        pts = [(x, ust + 5)] + [(x + yon * 7.0 * math.sin(t * math.pi / 2.0), ust + 5 - 5.0 * (1 - math.cos(t * math.pi / 2.0)) * 1.0) for t in (0.25, 0.5, 0.75, 1.0)]
        s.cizgi(pts, renk, 0.8)
        fx, fy = pts[-1][0] + yon * 0.5, pts[-1][1]
        s.cok([(fx - 2.6, fy), (fx + 2.6, fy), (fx + 1.7, fy + 2.4), (fx - 1.7, fy + 2.4)], renk)
        if yanik:
            s.dik(fx - 1.6, fy + 2.3, fx + 1.6, fy + 3.5, '#FFF3C8', r=0.6)
            s.isilti(fx, fy + 4, 26, isik, 0.42)
            s.isilti(fx, fy + 3, 8, '#FFF6D8', 0.9)
            s.isilti(x + yon * 6, yk + 12, 34, isik, 0.20, ry=9)
        else:
            s.dik(fx - 1.6, fy + 2.3, fx + 1.6, fy + 3.2, '#D9DEE6', r=0.5)

    # ---- bitkiler
    def agac(s, x, y, b, tur='yaprakli', renk='#5FA65A', govde='#6B4A2E', kar_var=False, cicek=None):
        """Agac: tabani (x, y), boyu b. tur: yaprakli | ciplak | cam | selvi."""
        rr = s.rr
        if tur == 'cam':
            s.dik(x - b * 0.035, y - b * 0.14, x + b * 0.035, y, govde)
            for i in range(4):
                w = b * (0.30 - 0.055 * i)
                yy = y - b * (0.10 + 0.21 * i)
                tz = yy - b * 0.34
                s.cok([(x - w, yy), (x + w, yy), (x, tz)], kar(renk, '#FFFFFF', 0.05 * i))
                s.cok([(x, tz), (x + w, yy), (x + w * 0.25, yy)], '#000000', 0.16)
                if kar_var:
                    s.cok([(x, tz - 0.4), (x + w * 0.55, yy - b * 0.13), (x + w * 0.25, yy - b * 0.15), (x, yy - b * 0.10), (x - w * 0.3, yy - b * 0.16), (x - w * 0.55, yy - b * 0.13)], '#F4F8FF')
            return
        if tur == 'selvi':
            s.dik(x - b * 0.02, y - b * 0.1, x + b * 0.02, y, govde)
            s.elips(x, y - b * 0.52, b * 0.11, b * 0.46, renk)
            s.elips(x - b * 0.03, y - b * 0.56, b * 0.055, b * 0.36, kar(renk, '#FFFFFF', 0.14), 0.7)
            return
        # govde ve dallar
        s.cok([(x - b * 0.04, y), (x + b * 0.04, y), (x + b * 0.022, y - b * 0.46), (x - b * 0.022, y - b * 0.46)], govde)
        s.cok([(x, y), (x + b * 0.04, y), (x + b * 0.022, y - b * 0.46), (x + b * 0.004, y - b * 0.46)], '#000000', 0.18)

        def dal(px, py, aci, boy, kal, derin):
            ex, ey = px + math.cos(aci) * boy, py - math.sin(aci) * boy
            s.cizgi([(px, py), (ex, ey)], govde, max(0.3, kal))
            if derin > 0:
                for da in (rr.uniform(0.35, 0.7), -rr.uniform(0.35, 0.7)):
                    dal(ex, ey, aci + da, boy * rr.uniform(0.62, 0.78), kal * 0.62, derin - 1)
                if kar_var and derin < 3:
                    s.cizgi([(px, py - kal * 0.6), (ex, ey - kal * 0.6)], '#F4F8FF', max(0.3, kal * 0.55))
        ciplak = tur == 'ciplak'
        for a0 in ((1.15, 1.95, 1.55) if ciplak else (1.05, 2.05)):
            dal(x, y - b * 0.40, a0 + rr.uniform(-0.1, 0.1), b * (0.24 if ciplak else 0.18), b * 0.028, 3 if ciplak else 1)
        if ciplak:
            return
        toplar = [(0.0, -0.70, 0.27), (-0.21, -0.58, 0.21), (0.22, -0.56, 0.22), (0.04, -0.90, 0.19), (-0.14, -0.80, 0.17), (0.17, -0.78, 0.18), (0.0, -0.50, 0.20)]
        golge = kar(renk, '#10202A', 0.30)
        for dx, dy, r in toplar:
            s.daire(x + (dx + 0.03) * b, y + (dy + 0.035) * b, r * b, golge)
        for dx, dy, r in toplar:
            s.daire(x + dx * b, y + dy * b, r * b * 0.94, renk)
        for dx, dy, r in toplar[:6]:
            s.daire(x + (dx - 0.05) * b, y + (dy - 0.06) * b, r * b * 0.58, kar(renk, '#FFFFFF', 0.18), 0.75)
        for _ in range(int(b * 0.9)):                                       # yaprak benekleri
            a, q = rr.random() * 6.283, rr.random() ** 0.6 * 0.30
            px, py = x + math.cos(a) * q * b, y - b * 0.70 + math.sin(a) * q * b * 0.9
            s.daire(px, py, b * 0.020, kar(renk, rr.choice(('#FFFFFF', '#FFFFFF', '#10202A')), 0.14), 0.6)
        if cicek:
            for _ in range(int(b * 1.6)):
                a, q = rr.random() * 6.283, rr.random() ** 0.5 * 0.33
                px, py = x + math.cos(a) * q * b, y - b * 0.70 + math.sin(a) * q * b * 0.9
                s.daire(px, py, b * rr.uniform(0.02, 0.034), rr.choice(cicek))
        if kar_var:
            for dx, dy, r in toplar[:6]:
                s.dilim(x + dx * b, y + (dy - 0.03) * b, r * b * 0.86, r * b * 0.8, 195, 345, '#F4F8FF')

    def saksi_cicek(s, x, y, renkler, n=4, b=1.0):
        """Kaldirimda cicek kasasi: ahsap kasa, yesillik, lale gibi cicekler."""
        s.dik(x - 2.2 * n * b / 2.0 - 1, y - 3.4 * b, x + 2.2 * n * b / 2.0 + 1, y, '#7A5236', r=0.5)
        s.dik(x - 2.2 * n * b / 2.0 - 1, y - 3.4 * b, x + 2.2 * n * b / 2.0 + 1, y - 2.7 * b, '#96683F')
        for k in range(n):
            px = x + (k - (n - 1) / 2.0) * 2.2 * b
            h = (5.0 + 2.2 * s.rr.random()) * b
            s.cizgi([(px, y - 3.2 * b), (px + 0.3, y - 3.2 * b - h)], '#3F8A45', 0.5 * b)
            s.elips(px - 0.9 * b, y - 3.6 * b - h * 0.4, 1.0 * b, 0.45 * b, '#4FA052')
            c = renkler[k % len(renkler)]
            s.elips(px + 0.3, y - 3.4 * b - h, 1.15 * b, 1.45 * b, c)
            s.elips(px, y - 3.7 * b - h, 0.55 * b, 0.9 * b, kar(c, '#FFFFFF', 0.35), 0.8)

    # ---- insanlar ve kurye
    def yaya(s, x, y, b, mont, semsiye=None, yon=1, pantolon='#2B2F3D', ten='#E8B894'):
        """Kucuk yaya figuru (tabani x, y; boyu ~17b). semsiye: renk."""
        s.cizgi([(x - 1.2 * b, y - 6.5 * b), (x - 1.8 * b * yon, y)], pantolon, 1.5 * b)
        s.cizgi([(x + 1.0 * b, y - 6.5 * b), (x + 2.0 * b * yon, y)], pantolon, 1.5 * b)
        s.dik(x - 2.3 * b, y - 13.0 * b, x + 2.3 * b, y - 5.8 * b, mont, r=1.6 * b)
        s.daire(x + 0.3 * b * yon, y - 14.9 * b, 1.9 * b, ten)
        s.dilim(x + 0.2 * b * yon, y - 15.2 * b, 2.0 * b, 2.0 * b, 180, 360, kar(mont, '#1A1420', 0.5))
        if semsiye:
            s.cizgi([(x + 2.6 * b * yon, y - 9.5 * b), (x + 2.6 * b * yon, y - 20.5 * b)], '#3A3C46', 0.4 * b)
            s.dilim(x + 2.6 * b * yon, y - 19.0 * b, 8.0 * b, 5.2 * b, 180, 360, semsiye)
            for k in (-1, 0, 1):
                s.dilim(x + 2.6 * b * yon + k * 5.3 * b, y - 19.0 * b, 2.7 * b, 1.1 * b, 0, 180, semsiye)
            s.dilim(x + 2.6 * b * yon, y - 19.0 * b, 8.0 * b, 5.2 * b, 270, 360, '#000000', 0.14)
            s.cizgi([(x + 1.2 * b * yon, y - 10.5 * b), (x + 2.6 * b * yon, y - 9.6 * b)], mont, 1.3 * b)

    def kutu(s, P, x0, y0, x1, y1):
        """Turuncu Order Please teslimat kutusu (yerel koordinat; P: yerel -> tasarim)."""
        a, b_ = P(x0, y1), P(x1, y0)
        s.gecis(a[0], a[1], b_[0], b_[1], [(0.0, kar(TURUNCU, '#FFFFFF', 0.18)), (1.0, kar(TURUNCU, '#7A2A08', 0.22))],
                lambda md, Q: md.rounded_rectangle(Q(a[0], a[1]) + Q(b_[0], b_[1]), abs(b_[0] - a[0]) * S * 0.12, fill=255))
        w, h = x1 - x0, y1 - y0
        c, d_ = P(x0 + w * 0.0, y1 - h * 0.20), P(x1, y1 - h * 0.27)
        s.dik(c[0], c[1], d_[0], d_[1], kar(TURUNCU, '#5A1E06', 0.45), 0.55)                    # kapak cizgisi
        m = P(x0 + w * 0.5, y0 + h * 0.36)
        r = abs(b_[0] - a[0]) * 0.24
        s.daire(m[0], m[1], r, '#FFF6EA')                                                         # marka amblemi: beyaz daire, turuncu "isirik"
        s.daire(m[0] + r * 0.34, m[1] - r * 0.30, r * 0.46, TURUNCU)
        e, f = P(x1 - w * 0.12, y1), P(x1, y0)
        s.dik(e[0], e[1], f[0], f[1], '#000000', 0.12)

    def kurye(s, ox, oy, b=1.0, arac='motor', govde='#D94B3D', mont='#2F5E8C', kask='#F4F1EA', atki=None, gozluk=False, yagmurluk=None, far=False, yuk=None, pantolon='#2B2F3D', ten='#E8B894'):
        """Order Please kuryesi, yandan, saga gider. (ox, oy): tekerlerin yere degdigi orta nokta; b: olcek.
        arac: motor (scooter) | bisiklet. atki: renk; yagmurluk: renk (montun yerine, kapusonlu); far: on farin isik huzmesi;
        yuk: 'kalp' (kutuya bagli kalp balonlar) | 'hediye' (kutunun ustunde paketler) | 'cicek'."""
        def P(lx, ly):
            return (ox + lx * b, oy - ly * b)

        def L(pts):
            return [P(x, y) for x, y in pts]
        koyu, jant = '#1E2028', '#C9CDD4'
        ust = yagmurluk or mont
        s.elips(ox, oy + 0.6 * b, 26 * b, 2.0 * b, '#000000', 0.22)                              # yerdeki golge
        if arac == 'motor':
            R = 5.2
            arka, on_ = (-13.5, R), (14.5, R)
            if far:
                fx, fy = P(17.2, 21.2)
                k_, kd_ = s.katman()                                                              # huzme: yumusak kenarli, uzaklastikca soner
                for q in range(8):
                    u0, u1 = q / 8.0, (q + 1) / 8.0
                    kd_.polygon([((fx + 46 * b * u0) * S, (fy - 0.6 * b + 4.0 * b * u0) * S), ((fx + 46 * b * u1) * S, (fy - 0.6 * b + 4.0 * b * u1) * S),
                                 ((fx + 46 * b * u1) * S, (fy + 1.0 * b + 20.0 * b * u1) * S), ((fx + 46 * b * u0) * S, (fy + 1.0 * b + 20.0 * b * u0) * S)],
                                fill=s._f('#FFE9A8', 0.34 * (1.0 - u0) ** 1.3))
                s.ekran(k_, 1.6 * b)
                s.isilti(fx + 34 * b, oy + 0.5 * b, 26 * b, '#FFE9A8', 0.20, ry=4.5 * b)
                s.isilti(fx, fy, 7 * b, '#FFF6D8', 0.8)
            for cx, cy in (arka, on_):
                c = P(cx, cy)
                s.daire(c[0], c[1], R * b, koyu)
                s.daire(c[0], c[1], R * b * 0.60, jant)
                s.daire(c[0], c[1], R * b * 0.42, kar(jant, '#000000', 0.35))
                s.daire(c[0], c[1], R * b * 0.17, jant)
            # on camurluk, catal ve gidon
            c = P(*on_)
            s.dilim(c[0], c[1], (R + 1.6) * b, (R + 1.6) * b, 180, 330, govde)
            s.daire(c[0], c[1], R * b, koyu)
            s.daire(c[0], c[1], R * b * 0.60, jant)
            s.daire(c[0], c[1], R * b * 0.42, kar(jant, '#000000', 0.35))
            s.daire(c[0], c[1], R * b * 0.17, jant)
            s.cizgi(L([(14.5, R), (12.6, 25.0)]), koyu, 1.3 * b)
            # govde: arka kaporta, taban, on siper
            s.cok(L([(-21.0, 9.5), (-20.0, 15.5), (-8.5, 18.0), (-1.5, 16.5), (0.5, 9.2), (-4.0, 6.2), (-17.0, 6.2)]), govde)
            s.cok(L([(-21.0, 9.5), (-17.0, 6.2), (-4.0, 6.2), (0.5, 9.2), (-3.0, 9.6), (-17.0, 9.0)]), '#000000', 0.16)
            s.cok(L([(-20.0, 15.5), (-8.5, 18.0), (-8.0, 16.6), (-19.6, 14.2)]), '#FFFFFF', 0.25)
            s.dik(*(P(-2.5, 9.6) + P(10.5, 6.8)), govde, r=0.8 * b)
            s.dik(*(P(-2.5, 7.6) + P(10.5, 6.8)), '#000000', 0.20)
            s.cok(L([(9.0, 6.8), (12.5, 6.8), (16.6, 21.5), (15.6, 23.4), (13.0, 23.6), (10.4, 12.5)]), govde)
            s.cok(L([(12.5, 6.8), (16.6, 21.5), (15.6, 23.4), (14.4, 21.0), (11.6, 8.0)]), '#FFFFFF', 0.22)
            s.daire(*P(16.6, 21.2), 1.7 * b, '#FFF3C0' if far else '#F2E9C8')
            s.daire(*P(16.6, 21.2), 1.0 * b, '#FFFFFF', 0.8)
            s.daire(*P(-20.6, 13.0), 0.9 * b, '#E8392F')                                         # stop lambasi
            s.cizgi(L([(10.6, 25.6), (14.6, 26.0)]), koyu, 1.3 * b)
            s.cizgi(L([(12.4, 26.0), (11.4, 30.0)]), koyu, 0.5 * b)
            s.elips(*P(11.2, 30.6), 1.3 * b, 0.9 * b, koyu)                                      # ayna
            s.dik(*(P(-12.5, 20.2) + P(-0.5, 17.6)), '#2A2420', r=1.2 * b)                       # sele
            s.cizgi(L([(-21.5, 17.4), (-11.0, 17.4)]), koyu, 0.8 * b)                            # arka tasiyici
            kx0, ky0, kx1, ky1 = -25.5, 17.9, -11.8, 31.5
            kalca, diz, ayak, omuz, el, bas = (-6.0, 21.0), (3.0, 19.8), (6.2, 10.4), (-3.4, 33.0), (11.4, 26.2), (-1.4, 38.4)
        else:
            R = 7.6
            arka, on_ = (-13.0, R), (14.0, R)
            for cx, cy in (arka, on_):
                c = P(cx, cy)
                s.daire(c[0], c[1], R * b, koyu)
                s.daire(c[0], c[1], (R - 1.1) * b, '#D8DCE2')
                s.daire(c[0], c[1], (R - 1.6) * b, s.im.getpixel((int(max(0, min(W - 1, c[0] * S))), int(max(0, min(H - 1, (c[1] - (R - 2.4) * b) * S))))))
                for k in range(8):
                    a = k * math.pi / 8.0 + 0.2
                    s.cizgi([(c[0] - math.cos(a) * (R - 1.4) * b, c[1] - math.sin(a) * (R - 1.4) * b), (c[0] + math.cos(a) * (R - 1.4) * b, c[1] + math.sin(a) * (R - 1.4) * b)], '#AEB4BC', 0.22 * b, 1.0, False)
                s.daire(c[0], c[1], 1.0 * b, koyu)
            pedal, sele, gidon = (-1.5, R - 0.3), (-6.0, 19.6), (11.0, 21.6)
            for a_, b2 in ((arka, pedal), (pedal, sele), (sele, arka), (pedal, (10.2, 17.5)), (sele, (10.2, 17.5))):
                s.cizgi(L([a_, b2]), govde, 1.25 * b)
            s.cizgi(L([on_, (10.2, 17.5), gidon]), govde, 1.25 * b)
            s.cizgi(L([(9.8, 22.0), (13.4, 22.4)]), koyu, 1.3 * b)
            s.dik(*(P(-8.6, 20.8) + P(-3.4, 19.4)), '#2A2420', r=0.7 * b)
            s.daire(*P(*pedal), 1.5 * b, koyu)
            s.cizgi(L([pedal, (1.8, R - 3.4)]), koyu, 0.8 * b)
            kx0, ky0, kx1, ky1 = -15.5, 24.0, -4.6, 36.0                                          # sirt cantasi (kup)
            kalca, diz, ayak, omuz, el, bas = (-5.6, 21.2), (2.6, 15.6), (1.9, R - 3.6), (0.2, 33.2), (11.2, 22.6), (2.6, 38.4)
        # yuk (kutunun ustunde / bagli)
        if arac == 'motor':
            s.kutu(P, kx0, ky0, kx1, ky1)
        if yuk == 'hediye':
            for (hx, hw, hh, c, kc) in ((kx0 + 1.0, 6.4, 5.0, '#C8392F', '#F6E7B0'), (kx0 + 6.6, 5.6, 4.0, '#2F7D6B', '#F2C14E'), (kx0 + 3.2, 5.4, 4.0, '#2F5E8C', '#F4F1EA')):
                yb = ky1 if hx != kx0 + 3.2 else ky1 + 4.4
                s.dik(*(P(hx, yb + hh) + P(hx + hw, yb)), c, r=0.4 * b)
                s.dik(*(P(hx + hw * 0.42, yb + hh) + P(hx + hw * 0.58, yb)), kc)
                s.dik(*(P(hx, yb + hh * 0.58) + P(hx + hw, yb + hh * 0.42)), kc)
        elif yuk == 'kalp':
            for (dx, dy, r, c) in ((-6.0, 15.0, 3.6, '#E8436A'), (0.5, 19.5, 3.2, '#F27CA0'), (-12.5, 19.0, 2.8, '#D7304F')):
                hx, hy = (kx0 + kx1) / 2.0 + dx, ky1 + dy
                s.cizgi(L([((kx0 + kx1) / 2.0, ky1), ((kx0 + kx1) / 2.0 + dx * 0.4, ky1 + dy * 0.5), (hx, hy - r)]), '#F4F1EA', 0.25 * b, 0.9, False)
                s.kalp(*P(hx, hy), r * b, c)
        elif yuk == 'cicek':
            for k, c in enumerate(('#F2C14E', '#E8436A', '#F4F1EA', '#F27CA0')):
                hx = kx0 + 2.4 + k * 3.0
                s.cizgi(L([(hx, ky1 - 0.5), (hx + 0.4, ky1 + 4.5 + (k % 2))]), '#3F8A45', 0.5 * b)
                s.daire(*P(hx + 0.4, ky1 + 5.2 + (k % 2)), 1.5 * b, c)
                s.daire(*P(hx + 0.4, ky1 + 5.2 + (k % 2)), 0.6 * b, '#F2A72E')
        # surucu: arkadaki bacak / kol, govde, ondeki bacak / kol, bas
        s.cizgi(L([kalca, diz, ayak]), kar(pantolon, '#000000', 0.25), 3.3 * b)
        s.cizgi(L([omuz, ((omuz[0] + el[0]) / 2.0 - 0.5, (omuz[1] + el[1]) / 2.0 - 2.2), el]), kar(ust, '#000000', 0.22), 2.8 * b)
        s.cok(L([(kalca[0] - 3.3, kalca[1] - 1.0), (kalca[0] + 3.2, kalca[1] - 1.4), (omuz[0] + 3.4, omuz[1] - 0.6), (omuz[0] + 1.4, omuz[1] + 2.0), (omuz[0] - 3.4, omuz[1] + 1.0)]), ust)
        s.daire(*P(omuz[0] - 0.2, omuz[1] - 0.6), 3.3 * b, ust)
        s.daire(*P(kalca[0], kalca[1]), 3.2 * b, ust if yagmurluk else pantolon)
        s.cok(L([(kalca[0] - 3.3, kalca[1] - 1.0), (kalca[0] - 0.8, kalca[1] - 1.2), (omuz[0] - 1.2, omuz[1] + 1.4), (omuz[0] - 3.4, omuz[1] + 1.0)]), '#000000', 0.14)
        if not yagmurluk:
            s.cizgi(L([(kalca[0] - 2.6, kalca[1] + 4.6), (kalca[0] + 3.3, kalca[1] + 4.2)]), TURUNCU, 1.1 * b, 1.0, False)   # montta marka seridi
        if arac == 'bisiklet':
            s.kutu(P, kx0, ky0, kx1, ky1)
            s.cizgi(L([(kx1 - 0.6, ky1 - 2.0), (omuz[0] + 0.6, omuz[1] + 0.6), (kx1 - 0.4, ky0 + 3.0)]), '#2A2420', 0.8 * b, 1.0, False)   # canta askisi
        s.cizgi(L([kalca, diz, ayak]), pantolon, 3.3 * b)
        s.elips(*P(ayak[0] + 1.4, ayak[1] - 0.6), 2.6 * b, 1.4 * b, '#1E2028')
        s.cizgi(L([(omuz[0] + 0.4, omuz[1] - 0.4), ((omuz[0] + el[0]) / 2.0 + 0.6, (omuz[1] + el[1]) / 2.0 - 3.0), el]), ust, 2.9 * b)
        s.daire(*P(el[0], el[1]), 1.5 * b, '#2A2420')
        s.cizgi(L([(omuz[0] + 0.6, omuz[1] + 1.6), (bas[0] - 0.4, bas[1] - 2.8)]), ten, 2.2 * b)
        if atki:
            s.cizgi(L([(omuz[0] - 1.2, omuz[1] + 2.2), (omuz[0] + 2.6, omuz[1] + 2.6)]), atki, 2.4 * b)
            s.cizgi(L([(omuz[0] - 1.0, omuz[1] + 2.2), (omuz[0] - 6.0, omuz[1] + 3.6), (omuz[0] - 10.5, omuz[1] + 2.2)]), atki, 1.9 * b)
            s.cizgi(L([(omuz[0] - 9.2, omuz[1] + 2.0), (omuz[0] - 10.5, omuz[1] + 2.2)]), kar(atki, '#FFFFFF', 0.5), 1.9 * b, 1.0, False)
        hb = P(*bas)
        if yagmurluk:
            s.daire(hb[0] - 0.5 * b, hb[1] + 0.2 * b, 4.9 * b, yagmurluk)
            s.daire(hb[0] + 1.1 * b, hb[1] + 0.6 * b, 3.3 * b, ten)
            s.dilim(hb[0] + 0.2 * b, hb[1] - 0.2 * b, 5.0 * b, 4.9 * b, 150, 330, yagmurluk)
            s.cok(L([(bas[0] + 2.0, bas[1] + 3.4), (bas[0] + 6.4, bas[1] + 2.2), (bas[0] + 3.6, bas[1] + 1.4)]), kar(yagmurluk, '#000000', 0.15))
        else:
            s.daire(hb[0], hb[1], 4.4 * b, kask)
            s.dilim(hb[0], hb[1], 4.4 * b, 4.4 * b, 20, 150, ten)
            s.dilim(hb[0], hb[1], 4.4 * b, 4.4 * b, 315, 400, '#20242E')                         # vizor
            s.dilim(hb[0], hb[1], 4.4 * b, 4.4 * b, 330, 350, '#9FD0F0', 0.6)
            s.dilim(hb[0] - 0.6 * b, hb[1] - 0.8 * b, 3.0 * b, 3.0 * b, 190, 300, '#FFFFFF', 0.35)
            s.dik(hb[0] - 4.5 * b, hb[1] + 0.2 * b, hb[0] + 1.0 * b, hb[1] + 1.2 * b, TURUNCU)   # kaskta marka seridi
        if gozluk:
            s.dik(hb[0] + 0.6 * b, hb[1] + 0.4 * b, hb[0] + 4.3 * b, hb[1] + 2.0 * b, '#15171D', r=0.7 * b)

    def kalp(s, x, y, r, renk, a=1.0):
        s.daire(x - r * 0.5, y - r * 0.3, r * 0.56, renk, a)
        s.daire(x + r * 0.5, y - r * 0.3, r * 0.56, renk, a)
        s.cok([(x - r * 0.98, y - r * 0.02), (x + r * 0.98, y - r * 0.02), (x, y + r * 1.05)], renk, a)
        if a >= 0.99:
            s.daire(x - r * 0.55, y - r * 0.45, r * 0.18, '#FFFFFF', 0.5)

    # ---- hava
    def kar_yagdir(s, n, ruzgar=0.0):
        for _ in range(n):
            x, y = s.rr.random() * TG, s.rr.random() * TY
            z = s.rr.random()
            r = 0.35 + 1.15 * z * z
            if z > 0.85:
                s.isilti(x, y, r * 2.4, '#FFFFFF', 0.55)
            else:
                s.daire(x + ruzgar * z, y, r, '#FFFFFF', 0.55 + 0.4 * z)

    def yagmur(s, n, egim=0.28, renk='#DCE8F4', a=0.34):
        for _ in range(n):
            x, y = s.rr.random() * (TG + 40) - 10, s.rr.random() * TY
            z = s.rr.random()
            l = 6 + 10 * z
            s.cizgi([(x, y), (x - l * egim, y + l)], renk, 0.22 + 0.28 * z, a * (0.5 + 0.5 * z), False)

    def yaprak_dok(s, n, renkler, y0=20.0, y1=196.0, b=1.0):
        for _ in range(n):
            x, y = s.rr.random() * TG, y0 + s.rr.random() * (y1 - y0)
            a, r = s.rr.random() * 3.14, (1.4 + 1.6 * s.rr.random()) * b
            c = s.rr.choice(renkler)
            ca, sa = math.cos(a), math.sin(a)
            s.cok([(x - r * ca, y - r * sa), (x - r * 0.45 * sa, y + r * 0.45 * ca), (x + r * ca, y + r * sa), (x + r * 0.45 * sa, y - r * 0.45 * ca)], c)
            s.cizgi([(x - r * ca, y - r * sa), (x + r * ca, y + r * sa)], kar(c, '#000000', 0.3), 0.15, 0.6, False)

    def su_birikintisi(s, x, y, rx, ry, renk='#8FA6C0'):
        s.elips(x, y, rx, ry, renk, 0.42)
        s.elips(x - rx * 0.2, y - ry * 0.15, rx * 0.55, ry * 0.4, '#FFFFFF', 0.16)

    def kar_yigini(s, y, renk='#EEF3FB', golge='#C4D0E6', boy=4.0, x0=-5.0, x1=TG + 5.0):
        x = x0
        while x < x1:
            w = s.rr.uniform(14, 34)
            h = boy * s.rr.uniform(0.6, 1.3)
            s.dilim(x + w / 2.0, y + 0.4, w / 2.0, h, 180, 360, golge)
            s.dilim(x + w / 2.0 - 0.6, y, w / 2.0 - 0.6, h * 0.9, 180, 360, renk)
            x += w * 0.72

    # ---- marka rozeti ve bitis
    def rozet(s, x=8.0, y=8.0):
        boy = 6.6
        try:
            font = ImageFont.truetype(os.path.join(KOK, "Resources", "Fonts", "Inter-SemiBold.ttf"), int(round(boy * S)))
        except Exception:
            font = ImageFont.load_default()
        yazi = "ORDER PLEASE"
        try:
            gen = s.d.textlength(yazi, font=font) / S
        except Exception:
            gen = 46.0
        g, h = gen + 17.0, 12.4
        s.dik(x + 0.5, y + 0.9, x + g + 0.5, y + h + 0.9, '#000000', 0.22, r=h / 2.0)
        s.gecis(x, y, x + g, y + h, [(0.0, kar(TURUNCU, '#FFFFFF', 0.14)), (1.0, kar(TURUNCU, '#8A2E06', 0.12))],
                lambda md, P: md.rounded_rectangle(P(x, y) + P(x + g, y + h), h * S / 2.0, fill=255))
        s.daire(x + 6.4, y + h / 2.0, 3.4, '#FFF6EA')
        s.daire(x + 7.6, y + h / 2.0 - 1.1, 1.6, TURUNCU)
        s.d.text(((x + 12.2) * S, (y + h / 2.0) * S), yazi, font=font, fill=(255, 248, 236, 255), anchor='lm')

    def bitir(s):
        """Hafif kose kararmasi ve ince kagit greni; cikti boyuna kucultme."""
        arr = np.asarray(s.im, dtype=np.float32)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = ((xx / W - 0.5) / 0.5) ** 2 + ((yy / H - 0.5) / 0.5) ** 2
        arr = arr * (1.0 - 0.10 * np.clip(d - 0.55, 0.0, 1.5))[:, :, None]
        kucuk = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGB').resize((G, Y), Image.LANCZOS)
        a2 = np.asarray(kucuk, dtype=np.float32)
        gren = np.random.RandomState(7).normal(0.0, 0.5, (Y, G, 1)).astype(np.float32)
        return Image.fromarray(np.clip(a2 + gren, 0, 255).astype(np.uint8), 'RGB')


YK = 148.0        # kaldirimin ust kenari (binalarin tabani)
YOL = 187.0       # kuryenin tekerlerinin yere degdigi y


def sicak_tonlar():
    return ('#E9D3B4', '#D9B48C', '#C98F72', '#E2C4A0', '#B9836A', '#D4A98A', '#EAD9C4')


def soguk_gece():
    return ('#39425E', '#2F3854', '#454C6A', '#3B3550', '#2C3A5A', '#4A4468')


def ay_01(t):
    """Ocak: karli gece, yeni yil havai fisekleri, hilal; kirmizi motor, atkili kurye."""
    t.gok([(0.0, '#0B1230'), (0.45, '#1F2F66'), (0.78, '#4A5C98')])
    t.yildizlar(70)
    t.hilal(318, 30, 9.5, '#111B44')
    k, kd = t.katman()                                                       # havai fisekler
    for (cx, cy, r, c) in ((96, 44, 26, '#FFD27A'), (176, 28, 20, '#FF8FA8'), (236, 54, 17, '#8FE0FF'), (40, 70, 13, '#B8FF9A')):
        for i in range(22):
            a = i * 2 * math.pi / 22.0 + 0.1
            for q in (0.45, 0.7, 0.88, 1.0):
                x, y = cx + math.cos(a) * r * q, cy + math.sin(a) * r * q + 3.0 * q * q
                rr_ = 0.45 + 0.5 * q
                kd.ellipse(((x - rr_) * S, (y - rr_) * S, (x + rr_) * S, (y + rr_) * S), fill=t._f(c, 0.35 + 0.65 * q))
        kd.ellipse(((cx - 1.6) * S, (cy - 1.6) * S, (cx + 1.6) * S, (cy + 1.6) * S), fill=t._f('#FFFFFF'))
    t.ekran(k.filter(ImageFilter.GaussianBlur(2.2 * S)))
    t.ekran(k, 0.25)
    t.siluet(YK - 34, '#26335F', isik='#FFD27A')
    t.sis(YK - 80, YK - 20, '#5A6FA8', 0.30)
    t.binalar(YK, soguk_gece(), gece=0.46, kar_var=True, cati=('#3A2F48', '#2C3350', '#473A4E'))
    t.pencere_isiltisi()
    t.sokak(YK, kaldirim='#DDE5F2', asfalt=('#5E6884', '#434C68'), serit='#DDE5F2', bordur='#B9C4DA', serit_y=193)
    t.kar_yigini(YK + 1.5, boy=3.0)
    t.kar_yigini(YK + 12.5, boy=4.2)
    for x in (58, 250):
        t.lamba(x, YK, isik='#FFD890')
    t.agac(22, YK + 5, 54, 'cam', '#1F5B45', kar_var=True)
    t.agac(338, YK + 6, 62, 'ciplak', '#3A2F36', '#3A2F36', kar_var=True)
    t.cizgi([(0, YOL + 1.5), (TG, YOL + 1.5)], '#C9D4EA', 0.5, 0.35, False)                        # teker izi
    t.kurye(176, YOL, 1.42, govde='#D94B3D', mont='#2F5E8C', atki='#E8C23A', far=True)
    t.kar_yagdir(190, 2.0)


def ay_02(t):
    """Subat: pembe safak, ince kar; kalpli firin vitrini, kalp balonlu kurye (sevgililer gunu)."""
    t.gok([(0.0, '#5B6FB0'), (0.40, '#B99AC8'), (0.66, '#F4B6B4'), (0.80, '#FFDCC0')])
    t.gunes(74, 118, 15, '#FFE6C4', '#FFC9A8', 0.6)
    t.bulut(250, 38, 15, '#FFE4E0', '#D9A9C8', 0.9)
    t.bulut(120, 26, 10, '#FFE9E2', '#DDB2CE', 0.8)
    t.siluet(YK - 30, '#A88DB8')
    t.sis(YK - 70, YK - 10, '#FFD9CC', 0.35)
    t.binalar(YK, ('#C9A0A8', '#B98C9C', '#D8B4B0', '#A88498', '#E0C0B8', '#BFA0B8'), gece=0.22, kar_var=True, cati=('#7A4A5A', '#5E4A66', '#8C5A56'),
              dukkanlar=('#D7304F', '#E8436A', '#B8385C'))
    t.pencere_isiltisi(0.5)
    t.sokak(YK, kaldirim='#E6DCE0', asfalt=('#6A6478', '#4E4A5E'), bordur='#B8AEB8', serit_y=193)
    t.kar_yigini(YK + 12.5, renk='#FBF4F4', golge='#DCC8D4', boy=2.6)
    for x, b in ((30, 50), (306, 56)):
        t.agac(x, YK + 5, b, 'ciplak', '#5A4650', '#5A4650')
    for (x, y, r, c, a) in ((300, 60, 4.2, '#E8436A', 0.9), (286, 84, 3.0, '#F27CA0', 0.85), (330, 44, 3.2, '#D7304F', 0.8), (200, 50, 2.4, '#F27CA0', 0.7)):
        t.kalp(x, y, r, c, a)
    t.lamba(232, YK, yanik=False)
    t.saksi_cicek(100, YK + 8, ('#E8436A', '#F4F1EA', '#F27CA0'), 5)
    t.kurye(170, YOL, 1.42, govde='#F0E6D6', mont='#8C2F4A', kask='#F4F1EA', atki='#F27CA0', yuk='kalp')
    t.kar_yagdir(46, 1.0)


def ay_03(t):
    """Mart: ilk bahar gunesi, ruzgar; tomurcuklu agaclar, lale kasalari, ucurtma; bisikletli kurye."""
    t.gok([(0.0, '#4E9AE0'), (0.55, '#A9D6F2'), (0.80, '#E4F3F4')])
    t.gunes(300, 34, 12, '#FFF3B0', '#FFF6CF', 0.6)
    for (x, y, b) in ((70, 34, 13), (190, 22, 9), (246, 60, 11)):
        t.bulut(x, y, b)
    t.siluet(YK - 30, '#9DBBD6')
    t.sis(YK - 66, YK - 12, '#E4F3F4', 0.30)
    t.binalar(YK, ('#F0DDB8', '#E8C9A0', '#D9E0C0', '#F4E6D0', '#C9D8C0', '#E6B9A0'), cati=('#B4553C', '#8C5A46', '#6E7C8C'), dukkanlar=('#3F9A5A', '#E8731C', '#2F7DA8', '#D94B3D'))
    t.sokak(YK, serit_y=193)
    for x, b in ((36, 52), (150, 46), (332, 56)):
        t.agac(x, YK + 5, b, 'yaprakli', '#9FD06A', cicek=('#FFFFFF', '#FFE1EC'))
    t.saksi_cicek(92, YK + 8, ('#E8436A', '#F2C14E', '#B36AD8'), 5)
    t.saksi_cicek(262, YK + 8, ('#F2C14E', '#E8436A', '#FFFFFF'), 4)
    # ucurtma
    t.cizgi([(228, 96), (246, 70), (262, 52)], '#FFFFFF', 0.25, 0.8, False)
    t.cok([(262, 40), (270, 52), (262, 66), (254, 52)], '#E8436A')
    t.cok([(262, 40), (270, 52), (262, 52)], '#F2C14E')
    t.cok([(262, 52), (262, 66), (254, 52)], '#2F7DA8')
    for k in range(3):
        t.cok([(260 - k * 3, 70 + k * 6), (264 - k * 3, 72 + k * 6), (259 - k * 3, 75 + k * 6)], ('#F2C14E', '#E8436A', '#2F7DA8')[k])
    for (x, y, l) in ((20, 172, 26), (64, 179, 18), (300, 168, 22)):                               # ruzgar cizgileri
        t.cizgi([(x, y), (x + l, y)], '#FFFFFF', 0.4, 0.35, False)
    t.kurye(180, YOL, 1.42, arac='bisiklet', govde='#2F7DA8', mont='#3F9A5A', kask='#F2C14E')
    t.yaprak_dok(14, ('#FFFFFF', '#FFE1EC'), 40, 150, 0.6)


def ay_04(t):
    """Nisan: bahar yagmuru; islak yolda yansimalar, semsiyeli yayalar, sari yagmurluklu kurye."""
    t.gok([(0.0, '#4E5E78'), (0.5, '#7E90A8'), (0.8, '#B4C0CC')])
    for (x, y, b, a) in ((60, 24, 20, 0.95), (170, 14, 24, 0.95), (290, 30, 22, 0.95), (236, 52, 13, 0.8), (110, 56, 12, 0.75)):
        t.bulut(x, y, b, '#8D99AC', '#5C687E', a)
    t.siluet(YK - 30, '#7C8CA4', isik='#FFE3A0')
    t.sis(YK - 76, YK - 8, '#B4C0CC', 0.45)
    t.binalar(YK, ('#A9A8A0', '#8F9AA4', '#B4A89A', '#9A9088', '#7F8C98', '#B0A090'), gece=0.36, cati=('#5E4A48', '#48526A', '#6A5650'),
              dukkanlar=('#C8392F', '#2F7D6B', '#D9902A'))
    t.pencere_isiltisi(0.7)
    t.sokak(YK, kaldirim='#8E9098', asfalt=('#3E4658', '#2A3040'), bordur='#6E7078', serit='#C9D0DA', serit_y=193)
    t.yansima(YK, 40, 0.42)
    for x in (48, 268):
        t.lamba(x, YK, isik='#FFE3A0')
    t.agac(338, YK + 5, 56, 'yaprakli', '#6FA870')
    t.yaya(104, YK + 7.5, 0.95, '#3A5E8C', semsiye='#C8392F')
    t.yaya(126, YK + 7.8, 0.85, '#8C5A7A', semsiye='#2F7D6B', yon=-1)
    t.yaya(300, YK + 7.5, 0.9, '#5A5E6A', semsiye='#2A2C36')
    for (x, y, rx, ry) in ((70, 178, 22, 2.6), (262, 191, 30, 3.0), (330, 174, 16, 2.0)):
        t.su_birikintisi(x, y, rx, ry)
    t.kurye(178, YOL, 1.42, govde='#3F8A8C', yagmurluk='#F2C230', far=True)
    for (x, y) in ((150, 188), (158, 190), (203, 189)):                                          # tekerden sicrayan su
        t.cizgi([(x, y), (x - 3, y - 2.6)], '#DCE8F4', 0.35, 0.6, False)
    t.yagmur(330)
    t.sis(150, 200, '#B4C0CC', 0.10)


def _kir(t, ufuk, tepeler, x_kay=0.0):
    """Kirda yuvarlak tepeler: [(taban y, genlik, dalga, faz, ust renk, alt renk)] uzaktan yakina. Donus: son tepenin y(x) fonksiyonu."""
    fn = None
    for (taban, gen, dalga, faz, ust, alt) in tepeler:
        def f(x, taban=taban, gen=gen, dalga=dalga, faz=faz):
            u = x / TG
            return taban - gen * (0.62 * math.sin(u * dalga + faz) + 0.28 * math.sin(u * dalga * 2.3 + faz * 1.7) + 0.10 * math.sin(u * dalga * 5.1))
        pts = [(-2, TY + 2)] + [(x, f(x)) for x in range(-2, int(TG) + 6, 4)] + [(TG + 2, TY + 2)]
        t.gecis_cok(pts, [(0.0, ust), (0.5, alt), (1.0, alt)])
        fn = f
    return fn


def _kir_yolu(t, renk='#B9A58C', kenar='#8E7C66', y=YOL):
    """Kir yolu: on planda yatay, hafif kavisli toprak / asfalt serit."""
    ust = [(x, y - 9.0 + 2.2 * math.sin(x / 70.0)) for x in range(-4, int(TG) + 8, 6)]
    alt = [(x, y + 7.5 + 2.0 * math.sin(x / 70.0 + 0.4)) for x in range(int(TG) + 6, -8, -6)]
    t.gecis_cok(ust + alt, [(0.0, kar(renk, '#FFFFFF', 0.12)), (1.0, kar(renk, '#000000', 0.12))])
    t.cizgi(ust, kenar, 0.6, 0.6, False)
    t.cizgi(alt[::-1], kenar, 0.7, 0.7, False)


def ay_05(t):
    """Mayis: parkta cicek acmis agaclar, uzakta sehir, ucusan tac yapraklari; bisikletli kurye."""
    t.gok([(0.0, '#3E96E6'), (0.5, '#9AD2F4'), (0.75, '#DFF2F2')])
    t.gunes(64, 32, 12, '#FFF3B0', '#FFF6CF', 0.6)
    for (x, y, b) in ((170, 30, 12), (286, 22, 14), (330, 58, 8)):
        t.bulut(x, y, b)
    t.siluet(112, '#A6C4DC', boy=(10, 34))
    t.sis(84, 122, '#DFF2F2', 0.5)
    fn = _kir(t, 110, [(118, 7, 5.0, 0.6, '#9CCB8C', '#86BC78'), (138, 9, 3.4, 2.2, '#86C46A', '#6FB058'), (164, 5, 2.4, 4.0, '#78BC58', '#5CA046')])
    t.elips(286, 150, 44, 6.5, '#7FC4E4')                                                         # golet
    t.elips(280, 148.6, 30, 3.0, '#C9ECF8', 0.7)
    for (x, b, c, cc) in ((40, 62, '#F4A9C4', ('#FFFFFF', '#FFD3E2')), (118, 50, '#FBD0DE', ('#FFFFFF', '#F4A9C4')), (214, 44, '#F4A9C4', ('#FFFFFF', '#FFD3E2')), (340, 66, '#FBC4D6', ('#FFFFFF', '#F090B4'))):
        t.agac(x, 166 if b > 55 else 158, b, 'yaprakli', c, cicek=cc)
    for _ in range(90):                                                                           # cimende kir cicekleri
        x, y = t.rr.random() * TG, 160 + t.rr.random() * 38
        if abs(y - YOL) < 12:
            continue
        t.daire(x, y, 0.5 + 0.5 * (y - 160) / 38.0, t.rr.choice(('#FFFFFF', '#F2C14E', '#F27CA0', '#B36AD8')))
    _kir_yolu(t, '#D9C9A8', '#A8946E')
    # bank
    t.dik(238, 160, 266, 161.6, '#8C5A36')
    t.dik(238, 154.5, 266, 156.2, '#8C5A36')
    for x in (241, 263):
        t.cizgi([(x, 154.5), (x, 166)], '#3A3C46', 0.8)
    # kelebekler
    for (x, y, c) in ((150, 110, '#F2C14E'), (196, 132, '#FFFFFF'), (96, 126, '#F27CA0')):
        t.cok([(x, y), (x - 2.4, y - 2.2), (x - 2.0, y + 1.2)], c)
        t.cok([(x, y), (x + 2.4, y - 2.2), (x + 2.0, y + 1.2)], c)
    t.kurye(176, YOL - 1, 1.42, arac='bisiklet', govde='#E8436A', mont='#2F7DA8', kask='#F4F1EA', yuk='cicek')
    t.yaprak_dok(60, ('#FFFFFF', '#FFD3E2', '#F4A9C4'), 30, 196, 0.55)


def ay_06(t):
    """Haziran: uzun yaz aksami, altin isik; kafe terasi (semsiyeler, masalar, ampul dizisi); nane yesili motor."""
    t.gok([(0.0, '#5AA6E0'), (0.42, '#F6D08A'), (0.70, '#FFB86A'), (0.82, '#FFA060')])
    t.gunes(300, 104, 17, '#FFF0C0', '#FFD08A', 0.75)
    for (x, y, b) in ((90, 40, 13), (210, 26, 10)):
        t.bulut(x, y, b, '#FFE9C4', '#F2B48A', 0.9)
    t.siluet(YK - 30, '#D9956A')
    t.sis(YK - 70, YK - 6, '#FFC890', 0.40)
    t.binalar(YK, ('#F2C9A0', '#E8B088', '#F4D8B0', '#D99C7C', '#EEC098', '#C98C70'), gece=0.12, cati=('#A8503A', '#8C4636', '#7A5246'),
              dukkanlar=('#2F8C7A', '#D94B3D', '#E8A020'), cam='#8CA0B4')
    t.pencere_isiltisi(0.5)
    t.sokak(YK, kaldirim='#E0C4A0', asfalt=('#6A5A5E', '#4A4048'), bordur='#B89878', serit_y=193)
    # kafe terasi
    for (x, c) in ((70, '#D94B3D'), (112, '#F4F1EA'), (268, '#2F8C7A')):
        t.cizgi([(x, YK + 7), (x, YK - 20)], '#5A4636', 0.6)
        t.cok([(x - 15, YK - 18), (x + 15, YK - 18), (x, YK - 27)], c)
        t.cok([(x, YK - 27), (x + 15, YK - 18), (x + 5, YK - 18)], '#000000', 0.14)
        t.dik(x - 6, YK + 0.2, x + 6, YK + 1.2, '#F4EDE0')
        t.cizgi([(x, YK + 1.2), (x, YK + 7)], '#5A4636', 0.5)
        for dx in (-9, 9):
            t.dik(x + dx - 1.8, YK + 2.2, x + dx + 1.8, YK + 3.0, '#3A3C46')
            t.cizgi([(x + dx - 1.5, YK + 3), (x + dx - 1.5, YK + 7)], '#3A3C46', 0.4)
            t.cizgi([(x + dx + 1.5, YK + 3), (x + dx + 1.5, YK + 7)], '#3A3C46', 0.4)
            t.cizgi([(x + dx + (1.8 if dx > 0 else -1.8), YK + 2.6), (x + dx + (1.8 if dx > 0 else -1.8), YK - 3)], '#3A3C46', 0.4)
    t.yaya(92, YK + 7.2, 0.8, '#E8A020')
    t.yaya(248, YK + 7.4, 0.85, '#4A6FA8', yon=-1)
    pts = [(20 + k * 6.6, YK - 36 + 5.0 * math.sin((k % 12) / 12.0 * math.pi)) for k in range(50)]   # ampul dizisi
    t.cizgi(pts, '#3A2A2A', 0.25, 0.8, False)
    for k, (x, y) in enumerate(pts):
        if k % 2 == 0:
            t.isilti(x, y + 1, 4.0, '#FFE9A8', 0.7)
            t.daire(x, y + 0.9, 0.75, '#FFF6D8')
    t.agac(346, YK + 5, 60, 'yaprakli', '#5FA65A')
    t.sis(YK + 10, TY, '#FFB86A', 0.14)
    t.kurye(180, YOL, 1.42, govde='#7FD0B8', mont='#F4F1EA', kask='#D94B3D', gozluk=True)
    t.cok([(120, YOL + 1), (236, YOL + 1), (300, YOL + 5), (150, YOL + 5)], '#000000', 0.10)       # uzun aksam golgesi


def ay_07(t):
    """Temmuz: sahil yolu, deniz, yelkenliler, palmiyeler, plaj semsiyeleri, deniz feneri; gunes gozluklu kurye."""
    t.gok([(0.0, '#1E86DC'), (0.45, '#6CC0F0'), (0.62, '#C4ECF8')])
    t.gunes(80, 34, 14, '#FFF6B8', '#FFF9D8', 0.7)
    for (x, y, b) in ((210, 30, 11), (310, 46, 13)):
        t.bulut(x, y, b)
    # uzak burun ve deniz feneri
    t.cok([(250, 112), (286, 96), (330, 90), (380, 100), (380, 112)], '#7FB89A')
    t.cok([(250, 112), (286, 96), (330, 90), (340, 96), (300, 104)], '#FFFFFF', 0.14)
    t.cok([(323, 91), (329, 91), (328, 70), (324, 70)], '#F4F1EA')
    t.dik(323.6, 82, 328.4, 78, '#D94B3D')
    t.dik(323.2, 70, 328.8, 68.6, '#3A3C46')
    t.cok([(323.6, 68.6), (328.4, 68.6), (326, 64.5)], '#D94B3D')
    t.isilti(326, 67, 9, '#FFF6B8', 0.5)
    t.gecis(0, 112, TG, 152, [(0.0, '#2E8FD0'), (0.5, '#1E78C0'), (1.0, '#35A8C8')])              # deniz
    for _ in range(46):
        x, y = t.rr.random() * TG, 114 + t.rr.random() * 34
        t.cizgi([(x, y), (x + 5 + 14 * t.rr.random(), y)], '#FFFFFF', 0.3 + 0.3 * (y - 114) / 34.0, 0.42, False)
    t.isilti(80, 118, 60, '#FFF9D8', 0.35, ry=10)
    for (x, y, b, c) in ((150, 124, 1.0, '#FFFFFF'), (214, 118, 0.7, '#FFE9C4'), (46, 130, 1.25, '#FFFFFF')):   # yelkenliler
        t.cok([(x - 7 * b, y), (x + 8 * b, y), (x + 5.5 * b, y + 2.6 * b), (x - 5.5 * b, y + 2.6 * b)], '#3A4A6A')
        t.cizgi([(x, y), (x, y - 16 * b)], '#3A3C46', 0.3 * b)
        t.cok([(x + 0.6 * b, y - 15.5 * b), (x + 0.6 * b, y - 1.2 * b), (x + 8 * b, y - 1.2 * b)], c)
        t.cok([(x - 0.6 * b, y - 13 * b), (x - 0.6 * b, y - 1.2 * b), (x - 5.5 * b, y - 1.2 * b)], '#E8731C')
    t.gecis(0, 148, TG, 166, [(0.0, '#F6E2B0'), (1.0, '#EBCB8C')])                                # kum
    for x in range(-10, int(TG) + 20, 14):                                                        # kopuk
        t.dilim(x, 148.6, 9, 2.4, 0, 180, '#FFFFFF', 0.9)
    for (x, c) in ((120, '#D94B3D'), (226, '#2F7DA8'), (270, '#F2C14E')):                          # plaj semsiyeleri
        t.cizgi([(x, 163), (x + 2, 146)], '#F4F1EA', 0.5)
        t.dilim(x + 2, 147, 10, 6.5, 180, 360, c)
        t.dilim(x + 2, 147, 3.4, 6.5, 180, 360, '#F4F1EA')
        t.dik(x - 8, 161.4, x + 1, 162.6, kar(c, '#FFFFFF', 0.3))
    t.sokak(162, kaldirim='#E6D8C0', asfalt=('#6E6C72', '#55545C'), bordur='#C9B8A0', serit_y=194)
    for (x, b, e) in ((30, 62, -5), (330, 70, 6), (300, 46, -3)):                                  # palmiyeler
        tz = (x + e, 166 - b)
        t.cizgi([(x, 168), (x + e * 0.3, 168 - b * 0.5), tz], '#8C6A46', 2.2)
        t.cizgi([(x + 0.6, 168), (x + e * 0.3 + 0.6, 168 - b * 0.5), (tz[0] + 0.5, tz[1])], '#000000', 0.7, 0.18, False)
        for a in (200, 235, 268, 300, 335, 15, 165):
            ex, ey = tz[0] + math.cos(math.radians(a)) * b * 0.36, tz[1] + math.sin(math.radians(a)) * b * 0.20 + b * 0.10
            mx, my = (tz[0] + ex) / 2.0, (tz[1] + ey) / 2.0 - b * 0.12
            t.cok([tz, (mx, my), (ex, ey), (mx + 0.5, my + b * 0.09)], '#2F8C5A' if a % 2 else '#3FA068')
        t.daire(tz[0] - 1.2, tz[1] + 1.8, 1.5, '#6A4A2E')
        t.daire(tz[0] + 1.4, tz[1] + 2.0, 1.4, '#6A4A2E')
    t.kurye(178, YOL + 3, 1.42, govde='#F2C14E', mont='#F4F1EA', kask='#2F7DA8', gozluk=True, pantolon='#3A5E8C')
    for (x, y) in ((250, 60), (262, 54), (240, 52)):                                               # martilar
        t.cizgi([(x - 3, y - 1.2), (x, y), (x + 3, y - 1.2)], '#FFFFFF', 0.45, 0.9, False)


def ay_08(t):
    """Agustos: kirda sicak gun batimi; aycicegi tarlasi, saman balyalari, yel degirmeni, sicak hava balonu; motorlu kurye."""
    t.gok([(0.0, '#3A6FC0'), (0.35, '#F0A070'), (0.58, '#FFC470'), (0.70, '#FFE0A0')])
    t.gunes(250, 100, 24, '#FFF3C8', '#FFC878', 0.85)
    for (x, y, b) in ((80, 40, 12), (330, 34, 10)):
        t.bulut(x, y, b, '#FFD8B0', '#E8957A', 0.9)
    # sicak hava balonu
    t.elips(96, 70, 11, 13, '#D94B3D')
    for k, c in enumerate(('#F4F1EA', '#F2C14E')):
        t.elips(96, 70, 11 - 4.2 * (k + 1) + 1.2, 13, c)
    t.elips(96, 70, 2.2, 13, '#D94B3D')
    t.cok([(89, 79), (103, 79), (99, 86), (93, 86)], '#B8382C')
    t.cizgi([(93, 86), (94, 90)], '#5A4636', 0.25, 0.9, False)
    t.cizgi([(99, 86), (98, 90)], '#5A4636', 0.25, 0.9, False)
    t.dik(93.6, 90, 98.4, 93.4, '#8C5A36', r=0.5)
    fn = _kir(t, 112, [(122, 8, 4.4, 0.8, '#D9A05A', '#C98A48'), (140, 7, 3.2, 2.6, '#E8B84E', '#D4A03C'), (160, 4, 2.2, 4.4, '#C8A83C', '#A88C2C')])
    # yel degirmeni
    t.cok([(40, 128), (50, 128), (48, 104), (42, 104)], '#F4E6D0')
    t.cok([(41, 104), (49, 104), (45, 97)], '#8C4636')
    for a in (20, 110, 200, 290):
        ex, ey = 45 + math.cos(math.radians(a)) * 14, 104 + math.sin(math.radians(a)) * 14
        t.cizgi([(45, 104), (ex, ey)], '#5A4636', 0.5)
        nx, ny = -math.sin(math.radians(a)) * 2.6, math.cos(math.radians(a)) * 2.6
        t.cok([(45 + (ex - 45) * 0.3, 104 + (ey - 104) * 0.3), (ex, ey), (ex + nx, ey + ny), (45 + (ex - 45) * 0.3 + nx, 104 + (ey - 104) * 0.3 + ny)], '#F4F1EA', 0.9)
    for (x, y, b) in ((150, 134, 1.0), (200, 139, 1.2), (316, 132, 0.9)):                          # saman balyalari
        t.elips(x, y, 7 * b, 5.4 * b, '#E0B450')
        t.elips(x - 1.2 * b, y - 0.8 * b, 5.4 * b, 4.0 * b, '#F0CC6A')
        t.elips(x - 1.2 * b, y - 0.8 * b, 2.6 * b, 1.9 * b, '#D4A440', 0.8)
    for sira in range(4):                                                                         # aycicekleri (arkadan one buyur)
        y0 = 150 + sira * 5.0
        b = 0.55 + sira * 0.2
        x = -4 + (sira % 2) * 5
        while x < TG + 6:
            yy = y0 + t.rr.uniform(-1, 1)
            t.cizgi([(x, yy + 9 * b), (x, yy)], '#4F8A3A', 0.7 * b)
            t.elips(x + 2.2 * b, yy + 5 * b, 2.4 * b, 1.1 * b, '#5FA046')
            for k in range(10):
                a = k * math.pi / 5.0
                t.daire(x + math.cos(a) * 2.6 * b, yy + math.sin(a) * 2.6 * b, 1.35 * b, '#F6C420')
            t.daire(x, yy, 1.9 * b, '#6A4420')
            x += 8.5 * b + t.rr.uniform(0, 2)
    _kir_yolu(t, '#C9A880', '#8E7450', YOL + 2)
    t.sis(100, 150, '#FFC878', 0.22)
    t.kurye(170, YOL + 1, 1.42, govde='#3F8AA8', mont='#F2C14E', kask='#F4F1EA', gozluk=True)
    for k in range(4):                                                                            # toz
        t.daire(128 - k * 9, YOL - 1 - k * 1.2, 3.0 + k * 1.4, '#F4DDB0', 0.30 - k * 0.06)


def ay_09(t):
    """Eylul: duru ogleden sonra, sararmaya baslayan agaclar; manav tezgahi (kasalar, cizgili tente), okul cantali cocuklar; bisikletli kurye."""
    t.gok([(0.0, '#4A8ED8'), (0.55, '#B4D8EE'), (0.80, '#F2E8CC')])
    t.gunes(60, 44, 12, '#FFF0B8', '#FFF4CF', 0.6)
    for (x, y, b) in ((160, 28, 12), (290, 44, 14), (236, 18, 7)):
        t.bulut(x, y, b, '#FFFFFF', '#E6DCCB')
    t.siluet(YK - 30, '#A9BCCB')
    t.sis(YK - 66, YK - 10, '#F2E8CC', 0.32)
    t.binalar(YK, ('#E8D0A8', '#D9B890', '#C9A888', '#E0C8B0', '#B8A090', '#D4C0A0'), cati=('#A8503A', '#7A5246', '#5E6A7A'), dukkanlar=('#2F7D6B', '#C8392F', '#D9902A'))
    t.sokak(YK, serit_y=193)
    for (x, b, c) in ((34, 56, '#B8C24E'), (330, 60, '#E0B83C'), (226, 46, '#8CB85A')):
        t.agac(x, YK + 5, b, 'yaprakli', c)
    # manav tezgahi
    tx = 96
    t.dik(tx - 20, YK - 3, tx + 20, YK + 7, '#8C5A36')
    t.dik(tx - 20, YK - 3, tx + 20, YK - 1.6, '#A87048')
    for k, c in enumerate(('#D94B3D', '#F2A72E', '#7FB84A', '#F2D23C', '#8C4A8C')):
        bx = tx - 18 + k * 7.6
        t.cok([(bx, YK - 3), (bx + 6.6, YK - 3), (bx + 6.0, YK - 7.5), (bx + 0.6, YK - 7.5)], '#B08050')
        for j in range(5):
            t.daire(bx + 1.3 + (j % 3) * 2.0, YK - 7.6 - (j // 3) * 1.6, 1.15, c)
    for k in range(8):
        a0, a1 = tx - 23 + k * 5.75, tx - 23 + (k + 1) * 5.75
        t.cok([(a0 + 1.5, YK - 31), (a1 + 1.5, YK - 31), (a1, YK - 24), (a0, YK - 24)], '#2F7D6B' if k % 2 == 0 else '#FBF3E4')
        t.dilim((a0 + a1) / 2.0, YK - 24.1, 2.9, 1.5, 0, 180, '#2F7D6B' if k % 2 == 0 else '#FBF3E4')
    for x in (tx - 22, tx + 22):
        t.cizgi([(x, YK - 24), (x, YK + 7)], '#5A4636', 0.6)
    t.yaya(tx + 6, YK + 7.6, 0.85, '#F4F1EA')
    # okul cantali iki cocuk
    for (x, c, cc) in ((262, '#D94B3D', '#2F5E8C'), (274, '#F2C14E', '#3F9A5A')):
        t.yaya(x, YK + 7.6, 0.62, c)
        t.dik(x - 3.2, YK - 1.0, x - 1.0, YK + 3.0, cc, r=0.6)
    t.kurye(180, YOL, 1.42, arac='bisiklet', govde='#F2A72E', mont='#C8392F', kask='#F4F1EA')
    t.yaprak_dok(16, ('#E0B83C', '#D9902A'), 60, 196, 0.7)


def ay_10(t):
    """Ekim: sonbahar; kizil / turuncu agaclar, dokulen yapraklar, kapi onunde balkabaklari, alcak ilik gunes ve ince sis."""
    t.gok([(0.0, '#6A8CC0'), (0.45, '#E8C8A0'), (0.72, '#FFD090'), (0.82, '#FFC078')])
    t.gunes(304, 86, 16, '#FFF0C8', '#FFD8A0', 0.75)
    for (x, y, b) in ((100, 36, 13), (220, 24, 9)):
        t.bulut(x, y, b, '#FFE9D0', '#E8B090', 0.85)
    t.siluet(YK - 30, '#C8A088')
    t.sis(YK - 72, YK - 6, '#FFD8A8', 0.42)
    t.binalar(YK, ('#D9B48C', '#C98F72', '#B9836A', '#E2C4A0', '#A8785E', '#CFA27E'), gece=0.16, cati=('#7A3A2C', '#5E4A48', '#8C4A3A'),
              dukkanlar=('#C8392F', '#D9902A', '#6A4A2E'), bosluk=(150, 206))
    t.pencere_isiltisi(0.5)
    t.sokak(YK, kaldirim='#C9B49C', asfalt=('#5A5058', '#3E383F'), bordur='#9A8672', serit_y=193)
    t.agac(178, YK + 5, 88, 'yaprakli', '#E0752C')                                               # meydandaki buyuk agac
    for (x, b, c) in ((30, 58, '#D9A02E'), (334, 62, '#C8452C'), (252, 44, '#E8902C')):
        t.agac(x, YK + 5, b, 'yaprakli', c)
    for _ in range(70):                                                                           # yerde yaprak yiginlari
        x, y = t.rr.gauss(178, 30), YK + 4 + t.rr.random() * 5
        t.elips(x, y, 1.6, 0.8, t.rr.choice(('#E0752C', '#D9A02E', '#C8452C', '#B8602C')))
    for (x, b) in ((84, 1.0), (91, 0.72), (288, 0.85)):                                           # balkabaklari
        y = YK + 7.6
        for dx in (-2.2, 0.0, 2.2):
            t.elips(x + dx * b, y - 3.0 * b, 2.3 * b, 3.0 * b, '#E8802A' if dx else '#F29A3A')
        t.cizgi([(x, y - 5.8 * b), (x + 0.8 * b, y - 7.6 * b)], '#4F7A3A', 0.7 * b)
    t.lamba(120, YK, yanik=False)
    t.sis(YK + 2, TY, '#FFD8A8', 0.12)
    t.kurye(190, YOL, 1.42, govde='#6A8C4A', mont='#8C3A2C', kask='#F4F1EA', atki='#E8C23A')
    t.yaprak_dok(64, ('#E0752C', '#D9A02E', '#C8452C', '#E8B83C'), 24, 198)


def ay_11(t):
    """Kasim: yagmurlu, sisli aksamustu; ciplak agaclar, haleli sokak lambalari, islak yolda yansimalar, far huzmesi."""
    t.gok([(0.0, '#3A3F5E'), (0.5, '#6A6C8A'), (0.8, '#A89CA8')])
    for (x, y, b, a) in ((80, 22, 22, 0.9), (220, 14, 26, 0.9), (330, 34, 18, 0.85)):
        t.bulut(x, y, b, '#6E7088', '#4A4C66', a)
    t.siluet(YK - 30, '#5E6080', isik='#FFD27A')
    t.sis(YK - 84, YK - 4, '#A89CA8', 0.55)
    t.binalar(YK, ('#6E6A78', '#5E6474', '#7A7078', '#565A6C', '#6A6068', '#62687A'), gece=0.50, cati=('#3E3440', '#34384A', '#4A3C40'),
              dukkanlar=('#B8382C', '#2F6A6B', '#C8862A'))
    t.pencere_isiltisi(0.8)
    t.sis(YK - 40, YK + 6, '#A89CA8', 0.22)
    t.sokak(YK, kaldirim='#6E6E7A', asfalt=('#33384A', '#22263A'), bordur='#55566A', serit='#B4B8C8', serit_y=193)
    t.yansima(YK, 42, 0.46)
    for x in (40, 150, 262):
        t.lamba(x, YK, isik='#FFC878')
    for (x, b) in ((92, 54), (318, 62)):
        t.agac(x, YK + 5, b, 'ciplak', '#2A2630', '#2A2630')
    t.yaya(222, YK + 7.6, 0.9, '#4A4660', semsiye='#2A2C36', yon=-1)
    for (x, y, rx, ry) in ((90, 180, 26, 2.8), (290, 190, 28, 3.0)):
        t.su_birikintisi(x, y, rx, ry, '#8088A8')
    t.kurye(170, YOL, 1.42, govde='#E8731C', mont='#2B2F3D', kask='#F2C230', far=True)
    t.yaprak_dok(10, ('#8C5A36', '#A8702C'), 150, 198, 0.7)
    t.yagmur(260, 0.36, '#C8CCE0', 0.30)
    t.sis(120, 200, '#A89CA8', 0.10)


def ay_12(t):
    """Aralik: karli gece, isikli yilbasi agaci, sokaga gerilmis renkli ampuller, kardan adam; hediye paketi tasiyan kurye."""
    t.gok([(0.0, '#0A1030'), (0.5, '#1B2A60'), (0.8, '#3E4E8C')])
    t.yildizlar(80)
    t.hilal(54, 28, 8.5, '#0F1840')
    t.siluet(YK - 34, '#222E5A', isik='#FFD27A')
    t.sis(YK - 80, YK - 20, '#4A5C98', 0.30)
    t.binalar(YK, soguk_gece(), gece=0.52, kar_var=True, cati=('#3A2F48', '#2C3350', '#473A4E'), bosluk=(246, 310),
              dukkanlar=('#C8392F', '#2F7D6B', '#C8392F'))
    t.pencere_isiltisi()
    t.sokak(YK, kaldirim='#DDE5F2', asfalt=('#5A6480', '#3E4764'), serit='#DDE5F2', bordur='#B9C4DA', serit_y=193)
    t.kar_yigini(YK + 1.5, boy=3.0)
    t.kar_yigini(YK + 12.5, boy=4.4)
    # sokaga gerilmis renkli ampuller
    renkler = ('#FF5A4A', '#FFD23C', '#5AD27A', '#5AB4FF', '#FF8AC8')
    for (xa, xb, y0, sark) in ((-4, 130, 40, 12), (126, 250, 36, 14), (246, 380, 42, 11)):
        pts = [(xa + (xb - xa) * k / 16.0, y0 + sark * math.sin(k / 16.0 * math.pi)) for k in range(17)]
        t.cizgi(pts, '#0A0E20', 0.3, 0.9, False)
        for k, (x, y) in enumerate(pts[1:-1]):
            c = renkler[k % len(renkler)]
            t.isilti(x, y + 1.4, 5.5, c, 0.75)
            t.elips(x, y + 1.4, 0.9, 1.2, kar(c, '#FFFFFF', 0.45))
    # yilbasi agaci
    ax, ay_ = 278, YK + 7
    t.dik(ax - 2, ay_ - 7, ax + 2, ay_, '#5A3A22')
    t.dik(ax - 6, ay_ - 3, ax + 6, ay_ + 0.5, '#B8382C', r=1.0)
    isik_n = []
    for i in range(5):
        w = 25 - 4.4 * i
        yy = ay_ - 5 - i * 13.5
        tz = yy - 21
        t.cok([(ax - w, yy), (ax + w, yy), (ax, tz)], kar('#1F6B4A', '#FFFFFF', 0.04 * i))
        t.cok([(ax, tz), (ax + w, yy), (ax + w * 0.3, yy)], '#000000', 0.18)
        t.cok([(ax, tz - 0.5), (ax + w * 0.5, yy - 9), (ax + w * 0.2, yy - 10.5), (ax, yy - 7.5), (ax - w * 0.3, yy - 11), (ax - w * 0.5, yy - 9)], '#F4F8FF')
        for k in range(5 - (i > 2)):
            u = (k + 0.5) / (5 - (i > 2))
            isik_n.append((ax - w * 0.8 + 1.6 * w * 0.8 * u, yy - 2.5 - 3.0 * math.sin(u * math.pi) - (1 - abs(u - 0.5) * 2) * 2))
    for k, (x, y) in enumerate(isik_n):
        c = renkler[(k * 2) % len(renkler)]
        t.isilti(x, y, 5.0, c, 0.8)
        t.daire(x, y, 1.0, kar(c, '#FFFFFF', 0.4))
    tz = ay_ - 5 - 4 * 13.5 - 21
    t.isilti(ax, tz - 2, 13, '#FFE9A8', 0.8)
    yildiz = []
    for k in range(10):
        a = -math.pi / 2.0 + k * math.pi / 5.0
        r = 4.6 if k % 2 == 0 else 2.0
        yildiz.append((ax + math.cos(a) * r, tz - 2 + math.sin(a) * r))
    t.cok(yildiz, '#FFD84A')
    for (x, w, h, c, kc) in ((ax - 20, 8, 6, '#C8392F', '#F6E7B0'), (ax + 13, 9, 7, '#2F5E8C', '#F2C14E'), (ax - 11, 6, 4.5, '#2F7D6B', '#F4F1EA')):   # agacin altinda hediyeler
        t.dik(x, ay_ - h + 1, x + w, ay_ + 1, c, r=0.4)
        t.dik(x + w * 0.42, ay_ - h + 1, x + w * 0.58, ay_ + 1, kc)
        t.dik(x, ay_ - h * 0.58 + 1, x + w, ay_ - h * 0.42 + 1, kc)
    # kardan adam
    kx, ky = 96, YK + 8
    t.elips(kx, ky + 0.4, 9, 1.4, '#000000', 0.15)
    t.daire(kx, ky - 6, 6.4, '#F4F8FF')
    t.daire(kx, ky - 15.5, 4.6, '#F4F8FF')
    t.daire(kx + 1.6, ky - 5, 5.2, '#D4DEF0', 0.5)
    t.daire(kx, ky - 6, 5.6, '#F4F8FF', 0.6)
    t.cok([(kx + 1.5, ky - 15.4), (kx + 7, ky - 14.6), (kx + 1.5, ky - 14.0)], '#F2802A')
    t.daire(kx - 1.2, ky - 17, 0.6, '#1E2028')
    t.daire(kx + 2.0, ky - 17, 0.6, '#1E2028')
    t.dik(kx - 4.4, ky - 12.8, kx + 4.6, ky - 10.8, '#C8392F', r=0.9)
    t.dik(kx - 4.4, ky - 12.4, kx - 2.4, ky - 6.5, '#C8392F', r=0.8)
    t.dik(kx - 3.6, ky - 24.5, kx + 3.4, ky - 19.4, '#20242E')
    t.dik(kx - 5.4, ky - 20.2, kx + 5.2, ky - 19.0, '#20242E')
    t.cizgi([(kx - 6, ky - 8), (kx - 12, ky - 13)], '#5A3A22', 0.5)
    t.cizgi([(kx + 6, ky - 8), (kx + 12, ky - 12)], '#5A3A22', 0.5)
    t.lamba(30, YK, isik='#FFD890')
    t.cizgi([(0, YOL + 1.5), (TG, YOL + 1.5)], '#C9D4EA', 0.5, 0.35, False)
    t.kurye(176, YOL, 1.42, govde='#2F7D6B', mont='#C8392F', kask='#F4F1EA', atki='#F4F1EA', far=True, yuk='hediye')
    t.kar_yagdir(210, 2.0)


AYLAR = (ay_01, ay_02, ay_03, ay_04, ay_05, ay_06, ay_07, ay_08, ay_09, ay_10, ay_11, ay_12)


def ay_ciz(no):
    """no: 1-12 -> PIL resmi (G x Y, RGB)."""
    t = Tuval(4200 + no * 17)
    AYLAR[no - 1](t)
    t.rozet()
    return t.bitir()


def isikla_carp(resim, isik, beyaz=0.97):
    """Takvim resmini (h, w, 3; 0-1; ustten asagi) sahnedeki BOS kagidin o bolgedeki isigiyla (herhangi boyda, 0-1, ustten asagi)
    carpar: resim kagidin tonunu, isik gecisini ve golgesini tasir (resimdeki beyaz = kagit). Saf numpy: Blender betigi
    (kayitlar_sahne.py > ky_takvim_resimleri_yaz) AYNI hesabi yapar."""
    h, w = resim.shape[0], resim.shape[1]
    kh, kw = isik.shape[0], isik.shape[1]
    fy = np.clip((np.arange(h) + 0.5) / h * kh - 0.5, 0.0, kh - 1.001)
    fx = np.clip((np.arange(w) + 0.5) / w * kw - 0.5, 0.0, kw - 1.001)
    iy, ix = fy.astype(int), fx.astype(int)
    ty, tx = (fy - iy)[:, None, None], (fx - ix)[None, :, None]
    ust = isik[iy][:, ix] * (1.0 - tx) + isik[iy][:, ix + 1] * tx
    alt = isik[iy + 1][:, ix] * (1.0 - tx) + isik[iy + 1][:, ix + 1] * tx
    return resim * np.clip((ust * (1.0 - ty) + alt * ty) / beyaz, 0.0, 1.0)


def kayitlar_yaz(aylar):
    """Render almadan Resources/UI/Kayitlar/takvim_NN.png: diskteki sahne.png'nin takvimGorsel bolgesi (bos kagit) isik olur."""
    import json
    kd = os.path.join(KOK, "Resources", "UI", "Kayitlar")
    with open(os.path.join(kd, "yerlesim.json"), encoding="utf-8") as fh:
        yer = json.load(fh)
    a = yer["canli"]["takvimGorsel"]
    sahne = Image.open(os.path.join(kd, "sahne.png")).convert('RGB')
    sw, sh = sahne.size
    kutu = (int(round(a["x0"] * sw)), int(round(a["y0"] * sh)), int(round(a["x1"] * sw)), int(round(a["y1"] * sh)))
    isik = np.asarray(sahne.crop(kutu).filter(ImageFilter.BoxBlur(1)), dtype=np.float32) / 255.0
    for no in aylar:
        kaynak = Image.open(os.path.join(KOK, "Resources", "UI", "Takvim", "ay_%02d.png" % no)).convert('RGB').resize(KAYITLAR_BOY, Image.LANCZOS)
        cik = isikla_carp(np.asarray(kaynak, dtype=np.float32) / 255.0, isik)
        yol = os.path.join(kd, "takvim_%02d.png" % no)
        Image.fromarray(np.clip(cik * 255.0 + 0.5, 0, 255).astype(np.uint8), 'RGB').save(yol, optimize=True)
        print("yazildi", yol)


def ana():
    aylar = [int(a) for a in sys.argv[1:] if a.isdigit() and 1 <= int(a) <= 12] or list(range(1, 13))
    cikti = os.path.join(KOK, "Resources", "UI", "Takvim")
    os.makedirs(cikti, exist_ok=True)
    for no in aylar:
        yol = os.path.join(cikti, "ay_%02d.png" % no)
        ay_ciz(no).save(yol, optimize=True)
        print("yazildi", yol)
    if '--kayitlar' in sys.argv:
        kayitlar_yaz(aylar)


if __name__ == "__main__":
    ana()
