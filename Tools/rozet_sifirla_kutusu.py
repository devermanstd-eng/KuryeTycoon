# -*- coding: utf-8 -*-
# Kurye Tycoon · rozet panosu (toon): "Puanları geri al" sıfırlama kutusu ve "Şirketi kurmaya geç" eşyaları.
# Repo kökünden: python3 Tools/rozet_sifirla_kutusu.py        Gerekenler: numpy, Pillow.
# Çıktı (Resources/UI/ArayuzToon/):
#   sifirla_kutu.png   640 x 190  üstten görünüş: cilalı ceviz blok (rozet kutusunun cevizi), solda tırtıllı pirinç bilezik ve
#                                 koyu düğme yuvası, sağda iki vidalı fırça izli pirinç levha (yazı arayüzde, levhaya kazıma).
#                                 Düğme yuvasının ortası (96, 91); yazı alanı 206-574 x 46-136 (UiRozetToonArayuz.cs > Rsk*).
#   sifirla_dugme.png  160 x 160  kırmızı lake mantar düğme (ortası 80, 80; yarıçap 41), kendi gölgesiyle. Kutunun üstüne
#                                 arayüz koyar: üstüne gelince hafif kalkar, basınca gömülür.
#   sifirla_isik.png   220 x 220  düğmenin altındaki kırmızı ışıma ("Emin misin?" onayında yanıp söner).
#   kur_kocan.png      560 x 220  9 dilimli (sol 40, üst 46, sağ 40, alt 40): termal fişin koparılabilir koçanı ("Şirketi
#                                 kurmaya geç", seçenek c): üstte delikli kesim çizgisi, sarımsı kupon kâğıdı.
#   kur_ok.png         96 x 96    koçanın sağındaki kırmızı lake ok pulu (ilerle).
#   kur_plaka.png      640 x 150  9 dilimli (sol 70, üst 40, sağ 110, alt 40): kutunun ön kenarına vidalı pirinç levha, sağ
#                                 ucunda kazıma ok (seçenek a: alt orta).
#   onay_kagidi.png    560 x 300  9 dilimli (sol 40, üst 70, sağ 230, alt 40): antetli kuruluş onay kâğıdı, sağda kesik
#                                 çizgili kırmızı damga yeri (ortası 440, 168; seçenek b).
# Aynı dosyaları Blender da üretir (Tools/Blender/kurulum_form.py > esya_sifirla_kutu / _dugme / esya_kur_kocan / esya_kur_plaka
# / esya_onay_kagidi; Unity: Kurye Tycoon > Blender > "Rozet panosu eşyalarını üret"): ölçüler ve yerler aynıdır, Blender'ınki
# sahnenin gerçek toon ışığıyla çizilir ve bunların üstüne yazar. Blender yoksa bu betiğin çıktısı kullanılır.
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

KOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Resources", "UI", "ArayuzToon")
S = 4                                   # üst örnekleme (sonra küçültülür)
KONTUR = (38, 24, 30)                   # koyu erik kontur (öbür eşyalardaki gibi)
GOLGE = (30, 20, 44)                    # düşen gölge (lavanta-lacivert)


def hx(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def kar(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def tuval(w, h):
    return Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))


def kutu(d, x0, y0, x1, y1, r, renk):
    d.rounded_rectangle((x0 * S, y0 * S, x1 * S, y1 * S), radius=r * S, fill=renk)


def daire(d, cx, cy, r, renk):
    d.ellipse(((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S), fill=renk)


def maske_kutu(w, h, x0, y0, x1, y1, r):
    m = Image.new("L", (w * S, h * S), 0)
    ImageDraw.Draw(m).rounded_rectangle((x0 * S, y0 * S, x1 * S, y1 * S), radius=r * S, fill=255)
    return m


def gurultu(w, h, bx, by, tohum):
    """0-1 arası yumuşak gürültü (bx / by: yatay / dikey bulanıklık, piksel)."""
    n = np.random.default_rng(tohum).random((h * S, w * S)).astype(np.float32)
    im = Image.fromarray((n * 255).astype(np.uint8))
    if bx != by:
        # yönlü bulanıklık: önce bir eksende sıkıştır, sonra aç
        kw, kh = max(1, int(w * S / max(1.0, bx * S))), max(1, int(h * S / max(1.0, by * S)))
        im = im.resize((kw, kh), Image.BILINEAR).resize((w * S, h * S), Image.BICUBIC)
    else:
        im = im.filter(ImageFilter.GaussianBlur(bx * S))
    a = np.asarray(im).astype(np.float32)
    a = (a - a.min()) / max(1e-6, a.max() - a.min())
    return a


def dokula(im, maske, doku, koyu, acik):
    """Maskenin içini doku (0-1) ile koyu → açık arası boya."""
    a = np.asarray(im).astype(np.float32).copy()
    m = np.asarray(maske).astype(np.float32)[..., None] / 255.0
    k, c = np.array(koyu, np.float32), np.array(acik, np.float32)
    renk = k + (c - k) * doku[..., None]
    a[..., :3] = a[..., :3] * (1 - m) + renk * m
    a[..., 3:4] = np.maximum(a[..., 3:4], m * 255.0)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def kademe(x, esikler, yumusak=0.02):
    """Toon: x'i (0-1) sert kademelere böler; dönen değer 0..len(esikler) (kademeler arası ince geçiş)."""
    s = np.zeros_like(x)
    for e in esikler:
        s += np.clip((x - (e - yumusak)) / (2 * yumusak), 0, 1)
    return s


def golgele(im, dx, dy, bulanik, alfa=0.42):
    """Düşen gölge (sağ alta) + ince kontur; im üst örneklenmiş RGBA."""
    a = im.split()[3]
    kont = a.filter(ImageFilter.MaxFilter(2 * int(0.9 * S) + 1))
    g = Image.new("RGBA", im.size, (0, 0, 0, 0))
    gl = Image.new("L", im.size, 0)
    gl.paste(a, (int(dx * S), int(dy * S)))
    gl = gl.filter(ImageFilter.GaussianBlur(bulanik * S)).point(lambda v: int(v * alfa))
    g.paste(GOLGE + (255,), (0, 0), gl)
    k = Image.new("RGBA", im.size, (0, 0, 0, 0))
    k.paste(KONTUR + (255,), (0, 0), kont.point(lambda v: int(v * 0.85)))
    out = Image.alpha_composite(g, k)
    return Image.alpha_composite(out, im)


def kaydet(im, ad, w, h):
    os.makedirs(KOK, exist_ok=True)
    im = im.resize((w, h), Image.LANCZOS)
    yol = os.path.join(KOK, ad + ".png")
    im.save(yol)
    print("yazıldı", os.path.normpath(yol), im.size)
    return im


def pah(im, maske, kalin, acik=0.55, koyu=0.5):
    """Kenar pahı: maskenin sol-üst iç kenarı açılır, sağ-alt iç kenarı koyulur (ışık sol üstten)."""
    m = np.asarray(maske).astype(np.float32) / 255.0
    k = int(kalin * S)
    kay = np.roll(np.roll(m, k, axis=0), k, axis=1)       # sağ-alta kaymış
    kay2 = np.roll(np.roll(m, -k, axis=0), -k, axis=1)    # sol-üste kaymış
    ust = np.clip(m - kay, 0, 1)                          # sol / üst kenar bandı
    alt = np.clip(m - kay2, 0, 1)                         # sağ / alt kenar bandı
    a = np.asarray(im).astype(np.float32).copy()
    a[..., :3] = a[..., :3] + (255 - a[..., :3]) * (ust[..., None] * acik)
    a[..., :3] = a[..., :3] * (1 - alt[..., None] * koyu)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def vida(d, cx, cy, r, aci):
    daire(d, cx + 0.8, cy + 1.0, r + 0.6, (104, 70, 22, 255))
    daire(d, cx, cy, r, hx('#F4D27C') + (255,))
    daire(d, cx - r * 0.25, cy - r * 0.3, r * 0.45, hx('#FFE9A8') + (255,))
    c, s = math.cos(math.radians(aci)), math.sin(math.radians(aci))
    d.line(((cx - c * r * 0.82) * S, (cy - s * r * 0.82) * S, (cx + c * r * 0.82) * S, (cy + s * r * 0.82) * S),
           fill=(74, 54, 24, 255), width=int(1.5 * S))


def pirinc_levha(im, w, h, x0, y0, x1, y1, r, tohum, oyma=True):
    """Fırça izli pirinç levha: koyu yaldız taban, pahlı yüz, kenara paralel oyma çizgi."""
    d = ImageDraw.Draw(im)
    kutu(d, x0, y0, x1, y1, r, hx('#9C6F22') + (255,))
    m = maske_kutu(w, h, x0 + 2.5, y0 + 2.5, x1 - 2.5, y1 - 2.5, max(1, r - 2))
    firca = gurultu(w, h, 60, 0.35, tohum)
    yy = np.linspace(0, 1, h * S, dtype=np.float32)[:, None]
    # toon: üstte açık, altta bir kademe koyu geniş bant + fırça izi
    ton = 0.62 + 0.20 * (firca - 0.5) - 0.16 * kademe(np.broadcast_to(yy, firca.shape), [0.58], 0.03)
    im = dokula(im, m, np.clip(ton, 0, 1), hx('#B8862E'), hx('#F0C768'))
    im = pah(im, m, 2.2, 0.5, 0.32)
    if oyma:
        d = ImageDraw.Draw(im)
        d.rounded_rectangle(((x0 + 9) * S, (y0 + 9) * S, (x1 - 9) * S, (y1 - 9) * S), radius=max(1, r - 5) * S,
                            outline=(138, 94, 28, 255), width=int(1.4 * S))
        d.rounded_rectangle(((x0 + 10.4) * S, (y0 + 10.4) * S, (x1 - 7.8) * S, (y1 - 7.8) * S), radius=max(1, r - 5) * S,
                            outline=(250, 222, 150, 150), width=int(0.8 * S))
    return im


# ------------------------------------------------------------------ sıfırlama kutusu
SK_W, SK_H = 640, 190
SK_DUGME = (96.0, 91.0)                 # düğme yuvasının ortası
SK_LEVHA = (176.0, 30.0, 604.0, 152.0)  # pirinç levha
SK_YAZI = (206.0, 46.0, 574.0, 136.0)   # yazı alanı (vidaların arası)


def sifirla_kutu():
    w, h = SK_W, SK_H
    im = tuval(w, h)
    x0, y0, x1, y1 = 16.0, 14.0, 620.0, 168.0
    # ceviz blok: yatay damar, üstte ışık çizgisi, sağ-altta koyu pah
    m = maske_kutu(w, h, x0, y0, x1, y1, 18)
    damar = gurultu(w, h, 90, 1.6, 11) * 0.65 + gurultu(w, h, 24, 0.5, 12) * 0.35
    damar = np.clip(0.5 + (damar - 0.5) * 1.5, 0, 1)
    im = dokula(im, m, damar, hx('#4A2817'), hx('#70422A'))
    im = pah(im, m, 4.5, 0.22, 0.42)
    d = ImageDraw.Draw(im)
    kutu(d, x0 + 20, y0 + 5.5, x1 - 20, y0 + 8.0, 1.2, (150, 100, 62, 255))
    # pirinç köşebentler (rozet kutusunun köşeleri gibi): dört köşede küçük üçgen levha + perçin
    for sx, sy, cx, cy in ((1, 1, x0, y0), (-1, 1, x1, y0), (1, -1, x0, y1), (-1, -1, x1, y1)):
        L = 30.0
        pts = [(cx + sx * 5, cy + sy * 3), (cx + sx * L, cy + sy * 3), (cx + sx * 3, cy + sy * L), (cx + sx * 3, cy + sy * 5)]
        d.polygon([(px * S, py * S) for px, py in pts], fill=hx('#C89A40') + (255,))
        d.line([(pts[1][0] * S, pts[1][1] * S), (pts[2][0] * S, pts[2][1] * S)], fill=(120, 82, 26, 255), width=int(1.3 * S))
        daire(d, cx + sx * 11.5, cy + sy * 11.0, 2.6, hx('#FFE3A0') + (255,))
    # köşebentler bloğun yuvarlak köşesinden taşmasın
    a = np.asarray(im).copy()
    a[..., 3] = np.minimum(a[..., 3], np.asarray(m))
    im = Image.fromarray(a, "RGBA")
    # levha
    lx0, ly0, lx1, ly1 = SK_LEVHA
    d = ImageDraw.Draw(im)
    kutu(d, lx0 + 2.5, ly0 + 3.5, lx1 + 2.5, ly1 + 3.5, 9, (40, 20, 14, 150))     # levhanın bloğa düşen gölgesi
    im = pirinc_levha(im, w, h, lx0, ly0, lx1, ly1, 9, 21)
    d = ImageDraw.Draw(im)
    cy = (ly0 + ly1) / 2.0
    vida(d, lx0 + 15.5, cy, 5.2, 28.0)
    vida(d, lx1 - 15.5, cy, 5.2, -40.0)
    # düğme yuvası: gölge, tırtıllı pirinç bilezik, iç pah, koyu yuva
    bx, by = SK_DUGME
    daire(d, bx + 2.5, by + 3.5, 61, (40, 20, 14, 150))
    daire(d, bx, by, 60, hx('#9C6F22') + (255,))
    daire(d, bx, by, 57.5, hx('#E2B25A') + (255,))
    # bileziğin toon ışığı: sol-üst yarım ay açık, sağ-alt koyu
    yay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    dy_ = ImageDraw.Draw(yay)
    dy_.pieslice(((bx - 57.5) * S, (by - 57.5) * S, (bx + 57.5) * S, (by + 57.5) * S), 150, 300, fill=hx('#F6D27E') + (255,))
    dy_.pieslice(((bx - 57.5) * S, (by - 57.5) * S, (bx + 57.5) * S, (by + 57.5) * S), -20, 110, fill=hx('#BE8C34') + (255,))
    im = Image.alpha_composite(im, yay)
    d = ImageDraw.Draw(im)
    for k in range(48):                                   # tırtıl
        a_ = 2 * math.pi * k / 48
        d.line(((bx + 50.5 * math.cos(a_)) * S, (by + 50.5 * math.sin(a_)) * S, (bx + 57.0 * math.cos(a_)) * S,
                (by + 57.0 * math.sin(a_)) * S), fill=(132, 92, 30, 190), width=int(1.1 * S))
    daire(d, bx, by, 49.5, hx('#8A5E1C') + (255,))
    daire(d, bx, by, 47.5, hx('#D8A84E') + (255,))
    daire(d, bx, by, 44.0, hx('#7A4E18') + (255,))
    daire(d, bx, by, 42.5, (52, 20, 18, 255))             # yuva
    daire(d, bx + 1.5, by + 2.0, 39.5, (34, 12, 12, 255))
    im = golgele(im, 5, 8, 2.2)
    return kaydet(im, "sifirla_kutu", w, h)


def sifirla_dugme():
    w = h = 160
    R = 41.0
    n = w * S
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    x = (xx + 0.5) / S - 80.0
    y = (yy + 0.5) / S - 80.0
    r = np.sqrt(x * x + y * y) / R
    ic = np.clip((1.0 - r) * R * S / 1.5, 0, 1)           # kenar yumuşatma
    # mantar kubbe: ortası yassı, kenarı yuvarlak
    z = np.sqrt(np.clip(1 - np.clip(r, 0, 1) ** 3.2, 0, 1))
    gy, gx = np.gradient(z * R * 0.75, 1.0 / S)
    nrm = np.stack([-gx, -gy, np.ones_like(z)], -1)
    nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
    isik = np.array([-0.42, -0.62, 0.66], np.float32)
    isik /= np.linalg.norm(isik)
    lam = np.clip((nrm * isik).sum(-1), 0, 1)
    k = kademe(lam, [0.34, 0.62, 0.86], 0.025)            # 0..3
    renkler = [hx('#7E1A1E'), hx('#A8262A'), hx('#C8342E'), hx('#DC4A3C')]
    c = np.zeros((n, n, 3), np.float32)
    for i, rk in enumerate(renkler):
        agirlik = np.clip(1 - np.abs(k - i), 0, 1)
        c += agirlik[..., None] * np.array(rk, np.float32)
    # parlama: sol üstte yumuşak fasulye + küçük nokta
    def leke(cx, cy, rx, ry, guc):
        dd = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
        return np.clip((1 - dd) * 6, 0, 1) * guc
    p = np.maximum(leke(-15, -18, 13, 7.5, 0.55), leke(-25, -6, 4, 4, 0.5))
    c = c + (np.array([255, 214, 200], np.float32) - c) * p[..., None]
    # alt kenarda ince yansıma (lake)
    ay = np.clip((r - 0.80) / 0.1, 0, 1) * np.clip((0.95 - r) / 0.05, 0, 1) * np.clip((x * 0.5 + y * 0.8) / R - 0.35, 0, 1) * 1.6
    c = c + (np.array([236, 120, 96], np.float32) - c) * np.clip(ay, 0, 0.5)[..., None]
    a = np.dstack([c, ic * 255.0])
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    im = golgele(im, 3.0, 4.5, 2.0, 0.55)
    return kaydet(im, "sifirla_dugme", w, h)


def sifirla_isik():
    w = h = 220
    n = w
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    r = np.sqrt((xx - 109.5) ** 2 + (yy - 109.5) ** 2) / 108.0
    al = np.clip(1 - r, 0, 1) ** 1.6 * np.clip((r - 0.2) / 0.25, 0, 1) ** 0.6
    a = np.dstack([np.full((n, n), 255.0), np.full((n, n), 96.0), np.full((n, n), 70.0), al * 235.0])
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    os.makedirs(KOK, exist_ok=True)
    yol = os.path.join(KOK, "sifirla_isik.png")
    im.save(yol)
    print("yazıldı", os.path.normpath(yol), im.size)
    return im


# ------------------------------------------------------------------ "Şirketi kurmaya geç" eşyaları
def kur_kocan():
    """(c) termal fişin koçanı: fişle aynı en, üst kenarı delikli kesim çizgisi (yarım daire çentikler), sarımsı kupon kâğıdı,
    alt kenarı tırtıklı (fişin yırtık ucu). 9 dilim: sol 40, üst 46, sağ 40, alt 40."""
    w, h = 560, 220
    im = tuval(w, h)
    x0, y0, x1, y1 = 14.0, 10.0, 540.0, 196.0
    m = Image.new("L", (w * S, h * S), 0)
    dm = ImageDraw.Draw(m)
    dm.rectangle((x0 * S, y0 * S, x1 * S, (y1 - 5) * S), fill=255)
    # alt kenar: zikzak (termal fişin kesik ucu, termal_fis.png gibi)
    adim = 8.0
    pts = [(x0 * S, (y1 - 6) * S)]
    k = 0
    xx_ = x0
    while xx_ < x1 + 0.1:
        pts.append((xx_ * S, (y1 - (0.0 if k % 2 else 5.0)) * S))
        xx_ += adim / 2.0
        k += 1
    pts.append((x1 * S, (y1 - 6) * S))
    dm.polygon(pts, fill=255)
    # üst kenar: delikli kesim (yarım daire çentikler); iki uçta makas çentiği
    xx_ = x0 + 13.0
    while xx_ < x1 - 8:
        dm.ellipse(((xx_ - 3.0) * S, (y0 - 3.0) * S, (xx_ + 3.0) * S, (y0 + 3.0) * S), fill=0)
        xx_ += 13.0
    doku = gurultu(w, h, 2.0, 2.0, 31) * 0.5 + gurultu(w, h, 14, 14, 32) * 0.5
    im = dokula(im, m, doku, hx('#E9D9A6'), hx('#F6EBC4'))
    d = ImageDraw.Draw(im)
    # kupon baskısı: üstte kesik çizgi, altta ince çift çizgi (fişin ayraçlarıyla aynı gri)
    xx_ = x0 + 12
    while xx_ < x1 - 12:
        d.line((xx_ * S, (y0 + 13) * S, (xx_ + 7) * S, (y0 + 13) * S), fill=(96, 86, 70, 210), width=int(1.3 * S))
        xx_ += 12
    d.line(((x0 + 14) * S, (y1 - 20) * S, (x1 - 14) * S, (y1 - 20) * S), fill=(96, 86, 70, 120), width=int(1.0 * S))
    a = np.asarray(im).copy()
    a[..., 3] = np.minimum(a[..., 3], np.asarray(m))
    im = Image.fromarray(a, "RGBA")
    im = golgele(im, 5, 7, 2.0, 0.36)
    return kaydet(im, "kur_kocan", w, h)


def kur_ok():
    """(c) koçanın sağındaki ok: kırmızı lake pul (düğmeyle aynı kırmızı, düz toon), krem ok başı."""
    w = h = 96
    im = tuval(w, h)
    d = ImageDraw.Draw(im)
    cx = cy = 46.0
    daire(d, cx, cy, 36, hx('#8E1E22') + (255,))
    daire(d, cx - 1.0, cy - 1.5, 33.5, hx('#C8342E') + (255,))
    yay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(yay).pieslice(((cx - 33.5) * S, (cy - 34.5) * S, (cx + 32.5) * S, (cy + 31.5) * S), 170, 290, fill=hx('#DC4A3C') + (255,))
    im = Image.alpha_composite(im, yay)
    d = ImageDraw.Draw(im)
    daire(d, cx, cy + 0.5, 28.5, hx('#B82A28') + (255,))
    d.polygon([((cx - 9) * S, (cy - 14) * S), ((cx + 15) * S, cy * S), ((cx - 9) * S, (cy + 14) * S), ((cx - 3) * S, cy * S)],
              fill=(255, 240, 214, 255))
    im = golgele(im, 2.5, 3.5, 1.6, 0.5)
    return kaydet(im, "kur_ok", w, h)


def kur_plaka():
    """(a) kutunun ön kenarına vidalı pirinç levha (kutudaki "Marka geliştirmeleri" levhasının büyüğü), sağ ucunda kazıma ok.
    9 dilim: sol 70, üst 40, sağ 110, alt 40."""
    w, h = 640, 150
    im = tuval(w, h)
    x0, y0, x1, y1 = 12.0, 10.0, 624.0, 132.0
    im = pirinc_levha(im, w, h, x0, y0, x1, y1, 12, 41)
    d = ImageDraw.Draw(im)
    cy = (y0 + y1) / 2.0
    vida(d, x0 + 28, cy, 7.0, 28.0)
    # ok: koyu kazıma daire + açık ok başı (ilerle)
    ox = x1 - 56
    daire(d, ox + 1.2, cy + 1.6, 30.5, (250, 222, 150, 170))
    daire(d, ox, cy, 30, (108, 70, 22, 255))
    daire(d, ox, cy, 27, (140, 40, 34, 255))
    d.polygon([((ox - 9) * S, (cy - 13) * S), ((ox + 13) * S, cy * S), ((ox - 9) * S, (cy + 13) * S), ((ox - 3) * S, cy * S)],
              fill=(255, 236, 196, 255))
    im = golgele(im, 4, 6, 1.8)
    return kaydet(im, "kur_plaka", w, h)


def onay_kagidi():
    """(b) kuruluş onay kâğıdı: fildişi antetli kâğıt (üstte turuncu şerit ve ince çizgi), sağda kesik çizgili kırmızı damga
    yeri (ortası 440, 168; yarıçap 66), sağ alt köşe kıvrık. 9 dilim: sol 40, üst 70, sağ 230, alt 40."""
    w, h = 560, 300
    im = tuval(w, h)
    x0, y0, x1, y1 = 14.0, 12.0, 540.0, 278.0
    m = Image.new("L", (w * S, h * S), 0)
    kiv = 34.0
    ImageDraw.Draw(m).polygon([(x0 * S, y0 * S), (x1 * S, y0 * S), (x1 * S, (y1 - kiv) * S), ((x1 - kiv) * S, y1 * S), (x0 * S, y1 * S)],
                              fill=255)
    doku = gurultu(w, h, 2.0, 2.0, 51) * 0.5 + gurultu(w, h, 18, 18, 52) * 0.5
    im = dokula(im, m, doku, hx('#E6D8BA'), hx('#F6ECD6'))
    d = ImageDraw.Draw(im)
    # antet: şirket rengi yerine sahnedeki faturanın turuncusu
    d.rectangle(((x0 + 18) * S, (y0 + 16) * S, (x0 + 46) * S, (y0 + 44) * S), fill=hx('#F0702C') + (255,))
    d.line(((x0 + 56) * S, (y0 + 24) * S, (x0 + 210) * S, (y0 + 24) * S), fill=(70, 60, 56, 200), width=int(3.0 * S))
    d.line(((x0 + 56) * S, (y0 + 37) * S, (x0 + 150) * S, (y0 + 37) * S), fill=(120, 108, 100, 170), width=int(1.6 * S))
    d.line(((x0 + 16) * S, (y0 + 56) * S, (x1 - 16) * S, (y0 + 56) * S), fill=(96, 86, 76, 150), width=int(1.0 * S))
    # damga yeri
    cx, cy, R = 440.0, 168.0, 66.0
    for k in range(30):
        a0 = 360.0 * k / 30
        d.arc(((cx - R) * S, (cy - R) * S, (cx + R) * S, (cy + R) * S), a0, a0 + 7.0, fill=(196, 44, 40, 210), width=int(2.0 * S))
    # kıvrık köşe
    d.polygon([((x1 - kiv) * S, y1 * S), (x1 * S, (y1 - kiv) * S), ((x1 - kiv + 3) * S, (y1 - kiv + 3) * S)], fill=hx('#D2C09A') + (255,))
    d.line([((x1 - kiv) * S, y1 * S), (x1 * S, (y1 - kiv) * S)], fill=(120, 100, 76, 200), width=int(1.0 * S))
    a = np.asarray(im).copy()
    a[..., 3] = np.minimum(a[..., 3], np.asarray(m))
    im = Image.fromarray(a, "RGBA")
    im = golgele(im, 6, 9, 2.2, 0.38)
    return kaydet(im, "onay_kagidi", w, h)


if __name__ == "__main__":
    sifirla_kutu()
    sifirla_dugme()
    sifirla_isik()
    kur_kocan()
    kur_ok()
    kur_plaka()
    onay_kagidi()
