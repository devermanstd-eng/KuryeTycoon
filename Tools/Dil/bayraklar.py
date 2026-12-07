#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kurye Tycoon · dil seçimindeki bayraklar (u165). Resources/UI/Bayraklar/<dil kodu>.png (96×64, köşeleri hafif yuvarlak).
Repo kökünden: python3 Tools/Dil/bayraklar.py   (Pillow gerekir; Suudi bayrağındaki yazı için libraqm ve Arapça harfli bir yazı tipi)
"""
import math, os
from PIL import Image, ImageDraw, ImageFont, features

KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HEDEF = os.path.join(KOK, 'Resources', 'UI', 'Bayraklar')
W, H, S = 96, 64, 8           # çıktı boyutu ve üst örnekleme
w, h = W * S, H * S

def yeni(renk='white'):
    im = Image.new('RGBA', (w, h), renk)
    return im, ImageDraw.Draw(im)

def yatay(*renkler, oran=None):
    im, d = yeni()
    oran = oran or [1] * len(renkler)
    t = sum(oran); y = 0
    for r, o in zip(renkler, oran):
        y2 = y + h * o / t
        d.rectangle([0, round(y), w, round(y2)], fill=r); y = y2
    return im

def dikey(*renkler):
    im, d = yeni()
    for i, r in enumerate(renkler):
        d.rectangle([round(w * i / len(renkler)), 0, round(w * (i + 1) / len(renkler)), h], fill=r)
    return im

def yildiz(d, cx, cy, R, renk, aci=-90, r_oran=0.382):
    p = []
    for i in range(10):
        r = R if i % 2 == 0 else R * r_oran
        a = math.radians(aci + i * 36)
        p.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(p, fill=renk)

def tr():
    im, d = yeni('#E30A17')
    G = h  # yükseklik
    cx, cy = w * 0.5 - G * 0.25, h / 2
    d.ellipse([cx - G * 0.25, cy - G * 0.25, cx + G * 0.25, cy + G * 0.25], fill='white')
    cx2 = cx + G * 0.0625
    d.ellipse([cx2 - G * 0.2, cy - G * 0.2, cx2 + G * 0.2, cy + G * 0.2], fill='#E30A17')
    yildiz(d, cx + G * 0.3333, cy, G * 0.125, 'white', aci=180)
    return im

def uk():
    im, d = yeni('#012169')
    def serit(x1, y1, x2, y2, kal, renk):
        dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy); nx, ny = -dy / L * kal / 2, dx / L * kal / 2
        d.polygon([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny), (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], fill=renk)
    k = h / 30.0  # bayrak 60×30 birim; 3:2'ye yayılmış
    serit(0, 0, w, h, 6 * k, 'white'); serit(0, h, w, 0, 6 * k, 'white')
    # kırmızı çaprazlar (sayaç yönünde kaydırılmış)
    o = 1.0 * k
    for (x1, y1, x2, y2, sx, sy) in [(0, 0, w / 2, h / 2, 1, -1), (w / 2, h / 2, w, h, -1, 1), (0, h, w / 2, h / 2, -1, -1), (w / 2, h / 2, w, 0, 1, 1)]:
        dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy)
        nx, ny = -dy / L, dx / L
        kay = o * (1 if (x1 == 0 and y1 == 0) or (x2 == w and y2 == 0) else -1)
        serit(x1 + nx * kay, y1 + ny * kay, x2 + nx * kay, y2 + ny * kay, 2 * k, '#C8102E')
    d.rectangle([w / 2 - 5 * k, 0, w / 2 + 5 * k, h], fill='white'); d.rectangle([0, h / 2 - 5 * k, w, h / 2 + 5 * k], fill='white')
    d.rectangle([w / 2 - 3 * k, 0, w / 2 + 3 * k, h], fill='#C8102E'); d.rectangle([0, h / 2 - 3 * k, w, h / 2 + 3 * k], fill='#C8102E')
    return im

def br():
    im, d = yeni('#009C3B')
    m = h * 0.085
    d.polygon([(m * 1.2, h / 2), (w / 2, m), (w - m * 1.2, h / 2), (w / 2, h - m)], fill='#FFDF00')
    r = h * 0.25
    d.ellipse([w / 2 - r, h / 2 - r, w / 2 + r, h / 2 + r], fill='#002776')
    # beyaz kuşak: büyük bir dairenin yayı
    R = r * 2.6; cx, cy = w / 2 - r * 0.45, h / 2 + R - r * 0.1
    mask = Image.new('L', (w, h), 0); md = ImageDraw.Draw(mask)
    md.ellipse([w / 2 - r, h / 2 - r, w / 2 + r, h / 2 + r], fill=255)
    band = Image.new('L', (w, h), 0); bd = ImageDraw.Draw(band)
    bd.ellipse([cx - R, cy - R, cx + R, cy + R], fill=255)
    bd.ellipse([cx - R + r * 0.16, cy - R + r * 0.16, cx + R - r * 0.16, cy + R - r * 0.16], fill=0)
    from PIL import ImageChops
    band = ImageChops.multiply(band, mask)
    im.paste('white', (0, 0), band)
    for (ax, ay) in [(-0.3, 0.35), (0.1, 0.5), (0.4, 0.3), (-0.05, 0.62), (0.3, 0.6), (-0.45, 0.1), (0.55, 0.05)]:
        yildiz(d, w / 2 + ax * r, h / 2 + ay * r * 0.9, r * 0.06, 'white')
    return im

def jp():
    im, d = yeni('white')
    r = h * 0.3
    d.ellipse([w / 2 - r, h / 2 - r, w / 2 + r, h / 2 + r], fill='#BC002D')
    return im

def cn():
    im, d = yeni('#EE1C25')
    u = h / 20.0
    yildiz(d, 5 * u, 5 * u, 3 * u, '#FFFF00')
    for (x, y) in [(10, 2), (12, 4), (12, 7), (10, 9)]:
        a = math.degrees(math.atan2(5 - y, 5 - x))
        yildiz(d, x * u, y * u, 1 * u, '#FFFF00', aci=a)
    return im

def kr():
    im, d = yeni('white')
    K = h  # yükseklik birimi
    cx, cy, R = w / 2, h / 2, K / 4
    aci = math.degrees(math.atan2(2, 3))     # köşegen eğimi
    # taegeuk: üst yarı kırmızı, alt yarı mavi (köşegen boyunca), iç içe yarım daireler
    t = Image.new('RGBA', (int(R * 2) + 2, int(R * 2) + 2), (0, 0, 0, 0)); td = ImageDraw.Draw(t)
    c = R + 1
    td.pieslice([c - R, c - R, c + R, c + R], 180, 360, fill='#CD2E3A')
    td.pieslice([c - R, c - R, c + R, c + R], 0, 180, fill='#0047A0')
    td.ellipse([c - R, c - R / 2, c, c + R / 2], fill='#CD2E3A')
    td.ellipse([c, c - R / 2, c + R, c + R / 2], fill='#0047A0')
    t = t.rotate(-aci, resample=Image.BICUBIC, expand=False)
    im.alpha_composite(t, (int(cx - c), int(cy - c)))
    # dört trigram (kalın siyah çubuklar)
    def trigram(a_derece, desen):
        a = math.radians(a_derece)
        ux, uy = math.cos(a), math.sin(a)      # merkezden dışa
        px, py = -uy, ux                        # çubuk yönü
        L, kal, ara = K / 4, K / 24, K / 48
        for i, kirik in enumerate(desen):
            mesafe = K * 0.375 + i * (kal + ara) + kal / 2
            mx, my = cx + ux * mesafe, cy + uy * mesafe
            parcalar = [(-L / 2, L / 2)] if not kirik else [(-L / 2, -K / 96), (K / 96, L / 2)]
            for s, e in parcalar:
                p = [(mx + px * s + ux * -kal / 2, my + py * s + uy * -kal / 2), (mx + px * e + ux * -kal / 2, my + py * e + uy * -kal / 2),
                     (mx + px * e + ux * kal / 2, my + py * e + uy * kal / 2), (mx + px * s + ux * kal / 2, my + py * s + uy * kal / 2)]
                d.polygon(p, fill='black')
    trigram(180 + aci, [0, 0, 0])        # sol üst: ☰ geon
    trigram(-aci, [1, 0, 1])              # sağ üst: ☵ gam
    trigram(180 - aci, [0, 1, 0])         # sol alt: ☲ ri
    trigram(aci, [1, 1, 1])               # sağ alt: ☷ gon
    return im

def sa():
    im, d = yeni('#006C35')
    yazi = 'لا إله إلا الله محمد رسول الله'
    fontlar = ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']
    font = None
    for f in fontlar:
        if os.path.exists(f): font = ImageFont.truetype(f, int(h * 0.26), layout_engine=ImageFont.Layout.RAQM if features.check('raqm') else ImageFont.Layout.BASIC); break
    if font:
        bb = d.textbbox((0, 0), yazi, font=font, direction='rtl', language='ar')
        tw = bb[2] - bb[0]
        if tw > w * 0.84:
            font = font.font_variant(size=int(font.size * w * 0.84 / tw)); bb = d.textbbox((0, 0), yazi, font=font, direction='rtl', language='ar')
        d.text((w / 2 - (bb[2] + bb[0]) / 2, h * 0.38 - (bb[3] + bb[1]) / 2), yazi, font=font, fill='white', direction='rtl', language='ar')
    # kılıç: uzun ince bıçak; ucu sola (gönder tarafı), kabza sağda
    y = h * 0.72; x1, x2 = w * 0.18, w * 0.82; k = h * 0.05
    d.polygon([(x2, y - k / 2), (x1 + k * 2, y - k / 2), (x1, y + k * 0.6), (x2, y + k / 2)], fill='white')
    d.rectangle([x2 - k * 0.5, y - k * 1.6, x2 + k * 0.2, y + k * 1.6], fill='white')
    d.rectangle([x2 + k * 0.2, y - k * 0.45, x2 + k * 2.4, y + k * 0.45], fill='white')
    return im

BAYRAK = {
    'tr': tr, 'en': uk,
    'de': lambda: yatay('#000000', '#DD0000', '#FFCE00'),
    'fr': lambda: dikey('#002654', '#FFFFFF', '#ED2939'),
    'es': lambda: yatay('#AA151B', '#F1BF00', '#AA151B', oran=[1, 2, 1]),
    'it': lambda: dikey('#009246', '#FFFFFF', '#CE2B37'),
    'pt': br,
    'ru': lambda: yatay('#FFFFFF', '#0039A6', '#D52B1E'),
    'pl': lambda: yatay('#FFFFFF', '#DC143C'),
    'hu': lambda: yatay('#CE2939', '#FFFFFF', '#477050'),
    'ja': jp, 'zh': cn, 'ko': kr, 'ar': sa,
}

def bitir(im):
    # ince gri çerçeve (beyaz bayraklar zeminde kaybolmasın) ve yuvarlak köşe
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=S * 6, outline=(0, 0, 0, 60), width=S)
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=S * 6, fill=255)
    im.putalpha(Image.composite(im.getchannel('A'), Image.new('L', (w, h), 0), m))
    return im.resize((W, H), Image.LANCZOS)

if __name__ == '__main__':
    os.makedirs(HEDEF, exist_ok=True)
    for kod, f in BAYRAK.items():
        bitir(f()).save(os.path.join(HEDEF, kod + '.png'))
        print(kod)
