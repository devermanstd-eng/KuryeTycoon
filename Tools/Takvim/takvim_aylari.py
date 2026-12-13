# -*- coding: utf-8 -*-
"""Order Please (Kurye Tycoon) - duvar takvimlerinin ust resmi: 12 ay icin 12 kucuk, stilize (duz renkli) manzara.
Blender GEREKMEZ: yalniz Python 3 + Pillow. Repo kokunden:  python3 Tools/Takvim/takvim_aylari.py
Cikti: Resources/UI/Takvim/ay_01.png ... ay_12.png (376 x 200; takvim sayfasindaki resim alaninin orani 1.88).
Kullanan: ana menu garajindaki takvim (Scripts/UI/Arayuz/UiAnaMenuTakvim.cs: AmgTakvimAyDokusu). Dosya adi ve boyu sabit
kaldikca baska sahnelerin takvimleri de (or. Kayitlar) ayni dosyalari kullanabilir.
Her resim ayni kompozisyon: gok (gecisli), gunes / ay, uc sira tepe, kivrilan yol ve yolda kutulu kucuk bir kurye (motorlu);
aya gore renkler, agaclar (cam / yaprakli / ciplak), cicekler, kar / yagmur / dusen yaprak, yildizlar degisir. Yazi YOK (dil
gerektirmez); rastgelelik tohumlu (her calismada ayni resimler).
"""
import math
import os
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

G, Y, K = 376, 200, 3          # cikti eni, boyu; cizim kati (sonra kuculterek yumusatilir)

AYLAR = [
    # gok ust, gok alt, isik (gunes / ay: x 0-1, y 0-1, yaricap, renk), tepeler (uzak, orta, yakin), agac, agac rengi, ek
    dict(gok=((28, 44, 86), (112, 138, 190)), isik=(0.78, 0.22, 13, (240, 244, 255)), tepe=((176, 192, 220), (214, 224, 240), (244, 247, 252)),
         agac='cam', agac_renk=(46, 86, 82), hava='kar', yildiz=True, yol=(96, 104, 122)),
    dict(gok=((150, 178, 214), (238, 214, 206)), isik=(0.24, 0.34, 15, (255, 236, 200)), tepe=((170, 184, 206), (198, 208, 220), (226, 232, 238)),
         agac='ciplak', agac_renk=(92, 78, 72), hava='kar_az', yol=(110, 112, 122)),
    dict(gok=((126, 176, 222), (214, 234, 240)), isik=(0.70, 0.26, 15, (255, 244, 196)), tepe=((128, 170, 150), (136, 186, 122), (156, 200, 108)),
         agac='yaprakli', agac_renk=(150, 206, 120), cicek=((255, 255, 255), (252, 226, 90)), yol=(118, 112, 108)),
    dict(gok=((108, 138, 176), (196, 214, 226)), isik=None, tepe=((112, 152, 140), (110, 170, 112), (124, 186, 96)),
         agac='yaprakli', agac_renk=(112, 186, 104), cicek=((236, 70, 84), (252, 200, 64), (240, 120, 180)), hava='yagmur', bulut=True, yol=(92, 96, 104)),
    dict(gok=((84, 170, 236), (196, 232, 248)), isik=(0.20, 0.24, 17, (255, 240, 150)), tepe=((112, 178, 150), (104, 192, 110), (128, 208, 88)),
         agac='cicekli', agac_renk=(250, 184, 206), cicek=((255, 255, 255), (250, 150, 190), (252, 222, 80)), yol=(124, 116, 108)),
    dict(gok=((60, 158, 236), (178, 226, 250)), isik=(0.76, 0.22, 19, (255, 232, 110)), tepe=((98, 170, 136), (120, 190, 84), (232, 196, 60)),
         agac='yaprakli', agac_renk=(70, 160, 84), cicek=((250, 206, 40), (255, 228, 96)), yol=(132, 122, 108)),
    dict(gok=((40, 150, 232), (150, 222, 246)), isik=(0.30, 0.20, 22, (255, 240, 130)), tepe=((70, 160, 200), (36, 132, 196), (244, 222, 160)),
         agac='palmiye', agac_renk=(46, 140, 90), deniz=True, yol=(140, 128, 110)),
    dict(gok=((244, 150, 80), (255, 216, 140)), isik=(0.62, 0.40, 26, (255, 246, 190)), tepe=((206, 140, 84), (226, 172, 70), (240, 200, 88)),
         agac='yaprakli', agac_renk=(120, 150, 70), balya=True, yol=(138, 112, 90)),
    dict(gok=((110, 168, 220), (236, 222, 190)), isik=(0.24, 0.26, 17, (255, 236, 170)), tepe=((150, 160, 130), (176, 170, 88), (198, 176, 76)),
         agac='yaprakli', agac_renk=(214, 166, 60), cicek=((150, 70, 130), (120, 60, 120)), yol=(126, 114, 104)),
    dict(gok=((196, 150, 110), (248, 220, 170)), isik=(0.74, 0.30, 18, (255, 226, 160)), tepe=((170, 120, 90), (196, 120, 60), (214, 140, 56)),
         agac='yaprakli', agac_renk=(222, 96, 44), hava='yaprak', yol=(116, 100, 92)),
    dict(gok=((120, 130, 146), (196, 198, 200)), isik=None, tepe=((138, 146, 152), (126, 128, 120), (120, 112, 96)),
         agac='ciplak', agac_renk=(70, 62, 58), hava='yagmur', bulut=True, sis=True, yol=(84, 86, 92)),
    dict(gok=((14, 22, 56), (62, 78, 132)), isik=(0.22, 0.22, 12, (250, 246, 226)), tepe=((120, 140, 186), (188, 202, 230), (238, 243, 250)),
         agac='cam_isikli', agac_renk=(34, 78, 72), hava='kar', yildiz=True, yol=(80, 88, 112)),
]


def karis(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def tepe_cizgisi(rr, taban, genlik, dalga, faz):
    """Tepe siluetinin y'si (0-1), x 0-1 icin fonksiyon."""
    def fn(x):
        return taban - genlik * (0.6 * math.sin(x * dalga + faz) + 0.3 * math.sin(x * dalga * 2.3 + faz * 1.7) + 0.1 * math.sin(x * dalga * 5.1 + faz * 0.6))
    return fn


def agac(d, x, y, s, tur, renk, rr):
    """Agac: tabani (x, y), boyu s (piksel)."""
    govde = (84, 62, 48)
    if tur in ('cam', 'cam_isikli'):
        d.rectangle((x - s * 0.04, y - s * 0.16, x + s * 0.04, y), fill=govde)
        for i in range(3):
            w = s * (0.34 - 0.08 * i)
            yy = y - s * (0.14 + 0.26 * i)
            d.polygon(((x - w, yy), (x + w, yy), (x, yy - s * 0.38)), fill=karis(renk, (255, 255, 255), 0.06 * i))
        if tur == 'cam_isikli':
            for i in range(9):
                t = rr.random()
                yy = y - s * (0.18 + 0.66 * t)
                xx = x + (rr.random() - 0.5) * s * 0.5 * (1.0 - t)
                d.ellipse((xx - s * 0.025, yy - s * 0.025, xx + s * 0.025, yy + s * 0.025), fill=rr.choice(((255, 214, 90), (255, 110, 96), (130, 210, 255))))
            d.polygon(((x, y - s * 1.10), (x - s * 0.05, y - s * 1.0), (x + s * 0.05, y - s * 1.0)), fill=(255, 226, 110))
    elif tur == 'ciplak':
        d.line((x, y, x, y - s * 0.62), fill=renk, width=max(2, int(s * 0.07)))
        for (dx, a0, a1) in ((-1, 0.30, 0.62), (1, 0.38, 0.74), (-1, 0.48, 0.86), (1, 0.54, 0.92)):
            d.line((x, y - s * a0, x + dx * s * 0.26, y - s * a1), fill=renk, width=max(1, int(s * 0.04)))
    elif tur == 'palmiye':
        d.line((x, y, x + s * 0.10, y - s * 0.86), fill=(128, 98, 64), width=max(2, int(s * 0.07)))
        tx, ty = x + s * 0.10, y - s * 0.86
        for a in (-150, -110, -60, -20, 30, 200):
            ex, ey = tx + math.cos(math.radians(a)) * s * 0.42, ty + math.sin(math.radians(a)) * s * 0.22 + s * 0.10
            d.polygon(((tx, ty), (tx + (ex - tx) * 0.5, ty + (ey - ty) * 0.5 - s * 0.14), (ex, ey), (tx + (ex - tx) * 0.5, ty + (ey - ty) * 0.5 - s * 0.03)), fill=renk)
    else:
        d.rectangle((x - s * 0.045, y - s * 0.40, x + s * 0.045, y), fill=govde)
        for (dx, dy, r) in ((0.0, -0.66, 0.30), (-0.20, -0.52, 0.22), (0.20, -0.50, 0.23), (0.02, -0.84, 0.20)):
            c = karis(renk, (255, 255, 255), 0.10 if dy < -0.8 else 0.0)
            d.ellipse((x + s * (dx - r), y + s * (dy - r), x + s * (dx + r), y + s * (dy + r)), fill=c)
        if tur == 'cicekli':
            for i in range(10):
                a, q = rr.random() * 6.28, rr.random() * 0.3
                xx, yy = x + math.cos(a) * s * q, y - s * 0.64 + math.sin(a) * s * q
                d.ellipse((xx - s * 0.03, yy - s * 0.03, xx + s * 0.03, yy + s * 0.03), fill=(255, 255, 255))


def kurye(d, x, y, s):
    """Motorlu kurye (yandan, saga gider): tabani (x, y), boyu s."""
    koyu, kutu, govde = (34, 36, 44), (244, 122, 30), (236, 238, 242)
    for dx in (-0.36, 0.36):                                          # tekerler
        d.ellipse((x + s * (dx - 0.15), y - s * 0.30, x + s * (dx + 0.15), y), fill=koyu)
        d.ellipse((x + s * (dx - 0.06), y - s * 0.21, x + s * (dx + 0.06), y - s * 0.09), fill=(170, 174, 182))
    d.polygon(((x - s * 0.46, y - s * 0.22), (x - s * 0.10, y - s * 0.22), (x + s * 0.08, y - s * 0.40), (x + s * 0.30, y - s * 0.40),
               (x + s * 0.40, y - s * 0.16), (x + s * 0.20, y - s * 0.14), (x - s * 0.46, y - s * 0.14)), fill=govde)      # govde
    d.line((x + s * 0.28, y - s * 0.40, x + s * 0.20, y - s * 0.66), fill=koyu, width=max(2, int(s * 0.05)))              # gidon
    d.line((x + s * 0.12, y - s * 0.66, x + s * 0.26, y - s * 0.66), fill=koyu, width=max(2, int(s * 0.05)))
    d.rectangle((x - s * 0.52, y - s * 0.62, x - s * 0.16, y - s * 0.26), fill=kutu)                                      # teslimat kutusu
    d.rectangle((x - s * 0.52, y - s * 0.50, x - s * 0.16, y - s * 0.46), fill=(255, 244, 226))
    d.polygon(((x - s * 0.12, y - s * 0.30), (x + s * 0.06, y - s * 0.30), (x + s * 0.12, y - s * 0.70), (x - s * 0.06, y - s * 0.74)), fill=(54, 96, 160))   # govde (surucu)
    d.line((x + s * 0.06, y - s * 0.62, x + s * 0.20, y - s * 0.62), fill=(54, 96, 160), width=max(2, int(s * 0.07)))     # kol
    d.line((x - s * 0.02, y - s * 0.30, x + s * 0.14, y - s * 0.16), fill=koyu, width=max(2, int(s * 0.08)))              # bacak
    d.ellipse((x - s * 0.08, y - s * 0.98, x + s * 0.16, y - s * 0.74), fill=(232, 72, 56))                               # kask
    d.rectangle((x + s * 0.06, y - s * 0.88, x + s * 0.17, y - s * 0.80), fill=(40, 44, 54))


def ay_ciz(no, p):
    rr = random.Random(1000 + no)
    W, H = G * K, Y * K
    im = Image.new('RGB', (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):                                                    # gok
        d.line((0, y, W, y), fill=karis(p['gok'][0], p['gok'][1], min(1.0, y / (H * 0.72))))
    if p.get('yildiz'):
        for _ in range(60):
            x, y, r = rr.random() * W, rr.random() * H * 0.5, rr.choice((1, 1, 2)) * K * 0.5
            d.ellipse((x - r, y - r, x + r, y + r), fill=(250, 250, 240))
    if p.get('isik'):
        ix, iy, ir, renk = p['isik']
        hale = Image.new('RGB', (W, H), (0, 0, 0))
        hd = ImageDraw.Draw(hale)
        hd.ellipse((ix * W - ir * K * 2.6, iy * H - ir * K * 2.6, ix * W + ir * K * 2.6, iy * H + ir * K * 2.6), fill=tuple(int(c * 0.22) for c in renk))
        hale = hale.filter(ImageFilter.GaussianBlur(ir * K * 0.9))
        im = ImageChops.add(im, hale)
        d = ImageDraw.Draw(im)
        d.ellipse((ix * W - ir * K, iy * H - ir * K, ix * W + ir * K, iy * H + ir * K), fill=renk)
        if no == 12 or no == 1:                                           # hilal
            d.ellipse((ix * W - ir * K * 0.45, iy * H - ir * K * 1.1, ix * W + ir * K * 1.3, iy * H + ir * K * 0.65), fill=karis(p['gok'][0], p['gok'][1], iy))
    if p.get('bulut'):
        for _ in range(7):
            x, y, s = rr.random() * W, H * (0.08 + 0.26 * rr.random()), K * (22 + 22 * rr.random())
            c = karis(p['gok'][1], (255, 255, 255), 0.35)
            for (dx, dy, r) in ((0, 0, 1.0), (-0.9, 0.2, 0.7), (0.9, 0.25, 0.75), (0.3, -0.4, 0.7)):
                d.ellipse((x + s * (dx - r), y + s * (dy - r * 0.6), x + s * (dx + r), y + s * (dy + r * 0.6)), fill=c)
    # tepeler (uzaktan yakina)
    tepeler = [tepe_cizgisi(rr, 0.52, 0.07, 7.0, rr.random() * 6), tepe_cizgisi(rr, 0.62, 0.06, 5.0, rr.random() * 6), tepe_cizgisi(rr, 0.74, 0.05, 3.6, rr.random() * 6)]
    for i, fn in enumerate(tepeler):
        renk = p['tepe'][i]
        if p.get('deniz') and i == 1:                                      # deniz: duz ufuk, parilti cizgileri
            d.rectangle((0, H * 0.58, W, H), fill=renk)
            for _ in range(26):
                x, y, w = rr.random() * W, H * (0.60 + 0.14 * rr.random()), K * (8 + 20 * rr.random())
                d.line((x, y, x + w, y), fill=karis(renk, (255, 255, 255), 0.45), width=K)
            continue
        d.polygon([(0, H)] + [(W * k / 60.0, H * fn(k / 60.0)) for k in range(61)] + [(W, H)], fill=renk)
        if i == 1:                                                          # orta tepede kucuk agaclar
            for k in range(9):
                x = (0.04 + 0.92 * (k + rr.random() * 0.6) / 9.0)
                agac(d, W * x, H * fn(x) + K * 2, K * (20 + 10 * rr.random()), p['agac'], karis(p['agac_renk'], renk, 0.25), rr)
    on = tepeler[2]
    if p.get('balya'):
        for k in range(5):
            x = 0.08 + 0.2 * k + 0.05 * rr.random()
            y = H * (on(x) + 0.05 + 0.05 * rr.random())
            d.ellipse((W * x - K * 9, y - K * 11, W * x + K * 9, y + K * 3), fill=(214, 164, 60))
            d.ellipse((W * x - K * 5, y - K * 7, W * x + K * 5, y - K * 1), fill=(190, 140, 48))
    # yol: on tepeyi kivrilarak asar, one dogru genisler
    yol = []
    for k in range(41):
        t = k / 40.0
        yy = on(0.62) + 0.02 + (1.0 - on(0.62)) * t
        xm = 0.62 - 0.20 * math.sin(t * 2.6) * (1 - t * 0.3) - 0.10 * t
        yol.append((xm, yy, 0.012 + 0.085 * t * t + 0.02 * t))
    d.polygon([(W * (x - g), H * y) for x, y, g in yol] + [(W * (x + g), H * y) for x, y, g in reversed(yol)], fill=p['yol'])
    for k in range(4, 40, 5):                                               # orta cizgi
        x0, y0, g0 = yol[k]
        x1, y1, g1 = yol[min(40, k + 2)]
        d.line((W * x0, H * y0, W * x1, H * y1), fill=karis(p['yol'], (255, 255, 255), 0.7), width=max(1, int(K * (0.6 + 3.0 * k / 40.0))))
    # cicekler (on tepede)
    for renk in p.get('cicek', ()):
        for _ in range(26):
            x = rr.random()
            y = on(x) + 0.03 + (1.0 - on(x) - 0.04) * rr.random()
            if abs(x - 0.55) < 0.16 and y > 0.80:
                continue
            r = K * (1.3 + 1.2 * (y - 0.7) / 0.3)
            d.ellipse((W * x - r, H * y - r, W * x + r, H * y + r), fill=renk)
    # yakin agaclar (iki yanda)
    for (x, s) in ((0.10, 62), (0.24, 44), (0.88, 66), (0.76, 40)):
        if p.get('deniz') and x > 0.5 and s < 50:
            continue
        agac(d, W * x, H * (on(x) + 0.07), K * s, p['agac'], p['agac_renk'], rr)
    kx, ky, kg = yol[22]
    kurye(d, W * (kx - 0.01), H * ky + K * 4, K * 30)
    # hava
    hava = p.get('hava')
    if hava in ('kar', 'kar_az'):
        for _ in range(120 if hava == 'kar' else 40):
            x, y, r = rr.random() * W, rr.random() * H, K * (0.8 + 1.4 * rr.random())
            d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255))
    elif hava == 'yagmur':
        for _ in range(110):
            x, y, l = rr.random() * W, rr.random() * H, K * (6 + 6 * rr.random())
            d.line((x, y, x - l * 0.3, y + l), fill=karis(p['gok'][1], (255, 255, 255), 0.55), width=max(1, K // 2))
    elif hava == 'yaprak':
        for _ in range(46):
            x, y, r, a = rr.random() * W, rr.random() * H * 0.9, K * (2.0 + 1.6 * rr.random()), rr.random() * 3.14
            c = rr.choice(((226, 96, 40), (236, 160, 44), (190, 64, 40)))
            d.polygon(((x - r * math.cos(a), y - r * math.sin(a)), (x - r * 0.4 * math.sin(a), y + r * 0.4 * math.cos(a)), (x + r * math.cos(a), y + r * math.sin(a)),
                       (x + r * 0.4 * math.sin(a), y - r * 0.4 * math.cos(a))), fill=c)
    if p.get('sis'):
        sis = Image.new('RGB', (W, H), (206, 208, 210))
        maske = Image.new('L', (W, H), 0)
        md = ImageDraw.Draw(maske)
        md.rectangle((0, H * 0.46, W, H * 0.80), fill=110)
        maske = maske.filter(ImageFilter.GaussianBlur(K * 14))
        im = Image.composite(sis, im, maske)
    return im.resize((G, Y), Image.LANCZOS)


def ana():
    kok = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    cikti = os.path.join(kok, "Resources", "UI", "Takvim")
    os.makedirs(cikti, exist_ok=True)
    for i, p in enumerate(AYLAR):
        yol = os.path.join(cikti, "ay_%02d.png" % (i + 1))
        ay_ciz(i + 1, p).save(yol, optimize=True)
        print("yazildi", yol)


if __name__ == "__main__":
    ana()
