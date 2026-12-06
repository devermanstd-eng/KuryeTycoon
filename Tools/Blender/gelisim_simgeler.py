# -*- coding: utf-8 -*-
"""Kurye Tycoon - Gelisim agaci ve arayuz 3D simgeleri (u141, u142).
Unity: Kurye Tycoon > Blender > Gelisim ve arayuz simgelerini uret. Blender arka planda (-b) calisir.
Sahne, isik, kamera, malzemeler ve yardimcilar hud_simgeler.py'den (ayni gorunum). Cikti:
  Resources/UI/Ikonlar/Hud3D/ic_<ad>.png (256 px; .meta dosyalari repoda hazir, GUID degismez)
u142: pencerelerdeki duz simgelerin 3D karsiliklari (motor, notr, uzgun, duraklat, oynat, ay) da burada.
  ~/FoxCourier/hud_icons_final/gelisim/<ad>_<res>.png (buyuk kopya)
Agacta HUD'da 3D'si olan simgeler (siparisler, kurye, isletme, ayarlar, kasa, itibar, boost, kar) olduklari gibi kullanilir;
burada yalniz yeni olanlar cizilir. Eksenler: x saga, z yukari, on -Y; simge yaklasik [-1, 1] kutusunda.
"""
import os

_kok = os.environ.get("KURYE_TYCOON_KOK", "")
_hud = os.path.join(_kok, "Tools", "Blender", "hud_simgeler.py") if _kok else "hud_simgeler.py"
HUD_SIMGE_KUTUPHANE = True
exec(open(_hud, encoding="utf-8").read())
OUT_DIR = os.path.join(os.path.expanduser("~"), "FoxCourier", "hud_icons_final", "gelisim")


def ic_ag_gelisim():
    """Gelisim (agacin merkezi, Ar-Ge laboratuvari): kalin yesil yukari ok ve altin yildiz."""
    pts = [(-0.30, -0.95), (0.30, -0.95), (0.30, 0.02), (0.74, 0.02), (0.0, 0.98), (-0.74, 0.02), (-0.30, 0.02)]
    prism(pts, 0.44, M('green', 0.25, 0.6), bevel=0.10, seg=5)
    prism(star_pts(0.30, 0.14), 0.16, M('gold', 0.22, 0.7), loc=(0.66, -0.26, 0.66), bevel=0.04)
    return (-0.12, 0.0, 0.20)


def ic_ag_isealim():
    """Ise alim: kurye figuru ve yesil arti rozeti."""
    _figure(-0.28, 0.10, 0.98, 'blue')
    cyl(0.40, 0.16, M('white', 0.3, 0.4), (0.60, -0.30, 0.42), axis='Y', bevel=0.05)
    gr = M('green', 0.25, 0.6)
    box((0.50, 0.12, 0.15), gr, (0.60, -0.40, 0.42), bevel=0.04)
    box((0.15, 0.12, 0.50), gr, (0.60, -0.40, 0.42), bevel=0.04)
    return (0, 0, 0.15)


def ic_ag_ekipman():
    """Ekipman: kirmizi alet cantasi."""
    rd, rdd, ch = M('red'), M('red_d'), M('char', 0.45, 0.2)
    box((1.70, 0.86, 0.86), rd, (0, 0, -0.42), bevel=0.10, seg=5)
    box((1.78, 0.92, 0.18), rdd, (0, 0, 0.06), bevel=0.06)
    for x in (-0.34, 0.34):
        box((0.12, 0.14, 0.34), ch, (x, 0, 0.30), bevel=0.04)
    box((0.80, 0.14, 0.12), ch, (0, 0, 0.47), bevel=0.05)
    box((0.30, 0.08, 0.20), M('gold', 0.22, 0.7), (0, -0.46, -0.10), bevel=0.03)
    box((1.40, 0.06, 0.06), rdd, (0, -0.44, -0.55), bevel=0.02)
    # anahtar (somun anahtari) cantaya yaslanmis
    cyl(0.07, 1.15, M('steel', 0.2, 0.8), (0.72, -0.52, 0.10), rot=(0, -0.55, 0), bevel=0.02)
    torus(0.16, 0.06, M('steel', 0.2, 0.8), (1.02, -0.52, 0.56), axis='Y')
    return (-0.08, 0.0, 0.16)


def ic_ag_kampanya():
    """Kampanya / reklam: turuncu megafon."""
    cyl(0.24, 1.20, M('orange'), (0.15, 0, 0.18), axis='X', r2=0.78, bevel=0.05)
    torus(0.76, 0.07, M('orange_l'), (0.76, 0, 0.18), axis='X')
    cyl(0.75, 0.04, M('cream'), (0.74, 0, 0.18), axis='X', bevel=0.0)
    cyl(0.28, 0.22, M('white', 0.3, 0.4), (-0.52, 0, 0.18), axis='X', bevel=0.06)
    box((0.20, 0.22, 0.62), M('char', 0.45, 0.2), (-0.18, 0, -0.38), rot=(0, 0.25, 0), bevel=0.06)
    for i, z in enumerate((0.70, 0.18, -0.34)):
        box((0.26, 0.08, 0.08), M('gold', 0.22, 0.7), (1.18, -0.05, z), rot=(0, (0.5 - i * 0.5), 0), bevel=0.03)
    return (-0.10, 0.0, 0.30)


def ic_ag_saat():
    """Saat (sen yokken): kirmizi masa saati, altin ziller."""
    cyl(0.92, 0.36, M('red'), (0, 0.04, 0), axis='Y', bevel=0.10, seg=5)
    cyl(0.76, 0.36, M('paper', 0.45, 0.2), (0, -0.02, 0), axis='Y', bevel=0.04)
    ch = M('char', 0.45, 0.2)
    for k in range(12):
        a = 2 * math.pi * k / 12
        box((0.05, 0.04, 0.12 if k % 3 == 0 else 0.07), ch, (0.62 * math.sin(a), -0.21, 0.62 * math.cos(a)), rot=(0, a, 0), bevel=0.01)
    box((0.09, 0.06, 0.46), ch, (0.0, -0.24, 0.20), bevel=0.03)                       # akrep
    box((0.54, 0.06, 0.08), ch, (0.25, -0.25, 0.0), bevel=0.03)                       # yelkovan
    sph(0.08, M('gold', 0.22, 0.7), (0, -0.27, 0))
    for sx in (-1, 1):
        sph(0.30, M('gold', 0.22, 0.7), (0.56 * sx, 0.06, 0.86), scale=(1, 1, 0.75))
        cyl(0.07, 0.34, M('char', 0.45, 0.2), (0.62 * sx, 0.04, -0.92), r2=0.04, bevel=0.02)
    return (-0.14, 0.0, 0.12)


def ic_ag_kalp():
    """Kalp (dinlenme, moral)."""
    pts = []
    for i in range(72):
        t = 2 * math.pi * i / 72
        x = 16 * math.sin(t) ** 3 / 17.0
        z = (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 17.0 + 0.12
        pts.append((x, z))
    prism(pts, 0.46, M('red'), bevel=0.13, seg=6, angle=30.0)
    sph(0.13, M('white', 0.2, 0.6), (-0.42, -0.24, 0.42), scale=(1, 0.5, 1))
    return (-0.12, 0.0, 0.10)


def ic_ag_bayrak():
    """Bayrak (adres dogrulama, hedef bolge)."""
    cyl(0.36, 0.14, M('grey'), (-0.58, 0, -0.96), bevel=0.05)
    cyl(0.055, 1.96, M('grey_l', 0.25, 0.6), (-0.58, 0, 0.0), bevel=0.02)
    sph(0.11, M('gold', 0.22, 0.7), (-0.58, 0, 1.02))
    top, bot = [], []
    for i in range(13):
        u = i / 12.0
        x = -0.52 + 1.40 * u
        w = 0.08 * math.sin(u * math.pi * 2.0)
        top.append((x, 0.94 - 0.12 * u + w))
        bot.append((x, 0.22 - 0.08 * u + w))
    prism(top + bot[::-1], 0.10, M('red'), bevel=0.03)
    prism(star_pts(0.18, 0.08), 0.13, M('white', 0.3, 0.4), loc=(0.14, -0.02, 0.58), bevel=0.02)
    return (-0.10, 0.0, 0.25)


def ic_ag_telefon():
    """Uygulama: telefon, ekranda harita igne."""
    box((1.00, 0.18, 1.86), M('navy', 0.3, 0.5), (0, 0, 0), bevel=0.12, seg=5)
    box((0.86, 0.06, 1.56), M('sky', 0.15, 0.9, 0.35), (0, -0.08, 0.04), bevel=0.04)
    box((0.30, 0.05, 0.05), M('char', 0.45, 0.2), (0, -0.10, 0.87), bevel=0.02)
    gr = M('white', 0.3, 0.4)
    chain([(-0.30, -0.13, -0.55), (-0.10, -0.13, -0.20), (0.20, -0.13, -0.35), (0.10, -0.13, 0.05)], 0.035, gr)
    sph(0.20, M('red'), (0.10, -0.24, 0.36))
    cyl(0.001, 0.30, M('red'), (0.10, -0.24, 0.15), r2=0.17, bevel=0.0)
    sph(0.07, M('white', 0.3, 0.4), (0.10, -0.40, 0.38))
    return (-0.14, 0.0, 0.18)


def ic_ag_sepet():
    """Paket dolabi / hijyen: alisveris sepeti."""
    pts = [(-0.85, 0.10), (0.85, 0.10), (0.66, -0.80), (-0.66, -0.80)]
    prism(pts, 0.90, M('orange'), bevel=0.08)
    for x in (-0.42, 0.0, 0.42):
        box((0.10, 0.06, 0.62), M('orange_l'), (x, -0.46, -0.36), bevel=0.03)
    torus(0.62, 0.07, M('char', 0.45, 0.2), (0, 0, 0.10), axis='Y', rz=0.07)
    sph(0.26, M('green'), (-0.35, -0.08, 0.28))
    box((0.30, 0.30, 0.52), M('cream'), (0.20, 0.05, 0.34), rot=(0, 0.3, 0), bevel=0.08)
    sph(0.22, M('red'), (0.50, -0.20, 0.24))
    return (-0.10, 0.0, 0.18)


def ic_ag_bisiklet():
    """E-filo: bisiklet (mavi kadro, turuncu sele cantasi)."""
    ch, bl, gr = M('char', 0.45, 0.2), M('blue'), M('grey_l', 0.25, 0.6)
    for x in (-0.66, 0.66):
        torus(0.42, 0.07, ch, (x, 0, -0.42), axis='Y')
        cyl(0.07, 0.14, gr, (x, 0, -0.42), axis='Y', bevel=0.02)
    A, B, C, D = (-0.66, 0, -0.42), (-0.05, 0, -0.42), (-0.22, 0, 0.18), (0.42, 0, 0.16)
    chain([A, B, C, A], 0.055, bl)
    chain([B, D], 0.055, bl)
    chain([C, D], 0.055, bl)
    capsule(D, (0.66, 0, -0.42), 0.05, bl)
    capsule(D, (0.48, 0, 0.42), 0.045, gr)
    capsule((0.40, -0.26, 0.44), (0.56, 0.26, 0.44), 0.04, ch)
    box((0.34, 0.16, 0.08), ch, (-0.24, 0, 0.30), bevel=0.03)
    box((0.42, 0.40, 0.36), M('orange'), (-0.72, 0, 0.06), bevel=0.06)
    sph(0.07, M('yellow', 0.2, 0.8, 0.6), (0.60, -0.02, 0.32))
    return (0, 0, 0.20)


def ic_ag_scooter():
    """Kargo bisikleti / drone dali: elektrikli scooter."""
    ch, tl = M('char', 0.45, 0.2), M('teal')
    for x in (-0.62, 0.62):
        torus(0.22, 0.08, ch, (x, 0, -0.70), axis='Y')
        cyl(0.06, 0.12, M('grey_l', 0.25, 0.6), (x, 0, -0.70), axis='Y', bevel=0.02)
    box((1.30, 0.38, 0.12), tl, (-0.02, 0, -0.56), bevel=0.05)
    box((0.80, 0.30, 0.10), M('teal_d'), (-0.08, 0, -0.66), bevel=0.04)                # batarya
    capsule((0.60, 0, -0.56), (0.42, 0, 0.78), 0.06, tl)
    capsule((0.42, -0.40, 0.80), (0.42, 0.40, 0.80), 0.05, ch)
    sph(0.09, M('yellow', 0.2, 0.8, 0.6), (0.54, -0.02, 0.40))
    box((0.16, 0.04, 0.10), M('green'), (0.47, -0.10, 0.66), rot=(0, -0.2, 0), bevel=0.02)
    return (0, 0, 0.22)


def ic_ag_araba():
    """Araba: kirmizi kucuk otomobil."""
    rd, sk, ch = M('red'), M('sky', 0.15, 0.9), M('char', 0.45, 0.2)
    box((1.90, 0.92, 0.52), rd, (0, 0, -0.34), bevel=0.18, seg=5)
    box((1.10, 0.84, 0.52), rd, (-0.12, 0, 0.12), bevel=0.18, seg=5)
    box((0.96, 0.88, 0.36), sk, (-0.12, 0, 0.14), bevel=0.10)
    box((0.06, 0.80, 0.40), rd, (-0.12, 0, 0.14), bevel=0.02)
    for x in (-0.60, 0.62):
        for y in (-0.42, 0.42):
            cyl(0.26, 0.20, ch, (x, y, -0.60), axis='Y', bevel=0.05)
            cyl(0.13, 0.22, M('grey_l', 0.25, 0.6), (x, y, -0.60), axis='Y', bevel=0.03)
    for y in (-0.28, 0.28):
        sph(0.09, M('yellow', 0.2, 0.8, 0.6), (0.94, y, -0.28), scale=(0.6, 1, 1))
    return (0, 0, 0.30)


def ic_ag_gulen():
    """Moral: gulen yuz."""
    R = 0.95
    sph(R, M('yellow', 0.25, 0.6))

    def yuzde(x, z, lift=0.0):
        return (x, -math.sqrt(max(0.0, R * R - x * x - z * z)) - lift, z)

    ch = M('char', 0.45, 0.2)
    for sx in (-1, 1):
        sph(0.11, ch, yuzde(0.30 * sx, 0.26, -0.02), scale=(1, 0.6, 1.45))
        sph(0.15, M('pink', 0.4, 0.2), yuzde(0.55 * sx, -0.10, -0.03), scale=(1, 0.4, 0.7))
    pts = []
    for i in range(9):
        a = math.radians(-60 + 120 * i / 8)
        pts.append(yuzde(0.46 * math.sin(a), -0.22 - 0.20 * math.cos(a), 0.02))
    chain(pts, 0.055, ch)
    return (-0.10, 0.0, 0.12)


# ------------------------------------------------------------------ u142: arayuz simgeleri (pencereler, listeler)

def _yuz(agiz):
    """Sari yuz; agiz: -1 uzgun, 0 duz, 1 gulen."""
    R = 0.95
    sph(R, M('yellow', 0.25, 0.6))

    def yuzde(x, z, lift=0.0):
        return (x, -math.sqrt(max(0.0, R * R - x * x - z * z)) - lift, z)

    ch = M('char', 0.45, 0.2)
    for sx in (-1, 1):
        sph(0.11, ch, yuzde(0.30 * sx, 0.26, -0.02), scale=(1, 0.6, 1.45))
    if agiz == 0:
        chain([yuzde(x, -0.34, 0.02) for x in (-0.34, -0.12, 0.12, 0.34)], 0.055, ch)
    else:
        pts = []
        for i in range(9):
            a = math.radians(-60 + 120 * i / 8)
            pts.append(yuzde(0.42 * math.sin(a), -0.44 + 0.18 * math.cos(a), 0.02))
        chain(pts, 0.055, ch)
        for sx in (-1, 1):   # kaslar asagi egik
            capsule(yuzde(0.18 * sx, 0.50, 0.0), yuzde(0.42 * sx, 0.42, 0.0), 0.035, ch)
        sph(0.10, M('sky', 0.15, 0.9), yuzde(0.40, 0.02, -0.04), scale=(0.8, 0.5, 1.3))   # gozyasi
    return (-0.10, 0.0, 0.12)


def ic_notr():
    """Moral orta: duz agizli yuz."""
    return _yuz(0)


def ic_uzgun():
    """Moral dusuk: uzgun yuz, gozyasi."""
    return _yuz(-1)


def ic_motor():
    """Motosiklet: kirmizi kurye motoru, arkada teslimat kutusu."""
    ch, rd = M('char', 0.45, 0.2), M('red')
    for x in (-0.66, 0.66):
        torus(0.30, 0.10, ch, (x, 0, -0.58), axis='Y')
        cyl(0.12, 0.16, M('grey_l', 0.25, 0.6), (x, 0, -0.58), axis='Y', bevel=0.03)
    box((0.86, 0.40, 0.34), rd, (0.02, 0, -0.30), bevel=0.12, seg=5)                    # govde
    box((0.70, 0.36, 0.12), ch, (-0.18, 0, -0.06), bevel=0.05)                          # sele
    capsule((0.40, 0, -0.30), (0.66, 0, -0.58), 0.06, M('grey_l', 0.25, 0.6))         # catal
    capsule((0.40, 0, -0.30), (0.56, 0, 0.30), 0.07, rd)
    capsule((0.56, -0.34, 0.32), (0.56, 0.34, 0.32), 0.05, ch)                          # gidon
    sph(0.10, M('yellow', 0.2, 0.8, 0.6), (0.70, -0.02, 0.12))                          # far
    box((0.56, 0.52, 0.50), M('orange'), (-0.62, 0, 0.30), bevel=0.07)                   # kutu
    box((0.30, 0.04, 0.14), M('white', 0.3, 0.4), (-0.62, -0.27, 0.34), bevel=0.02)
    return (0, 0, 0.22)


def ic_duraklat():
    """Duraklat: iki yuvarlak kenarli cubuk."""
    for x in (-0.36, 0.36):
        box((0.46, 0.46, 1.70), M('blue'), (x, 0, 0), bevel=0.16, seg=5)
    return (-0.10, 0.0, 0.22)


def ic_oynat():
    """Oynat: yesil ucgen."""
    prism([(-0.62, -0.92), (0.86, 0.0), (-0.62, 0.92)], 0.50, M('green', 0.25, 0.6), bevel=0.14, seg=5)
    return (-0.10, 0.0, 0.22)


def ic_ay():
    """Gece: egik hilal ve altinda kucuk bulut (yildiz yok: bayraga benzemesin)."""
    pts = []
    for i in range(40):            # dis yay
        a = math.radians(40 + 280 * i / 39)
        pts.append((0.92 * math.cos(a), 0.92 * math.sin(a)))
    for i in range(40):            # ic yay (ters yonde)
        a = math.radians(320 - 280 * i / 39)
        pts.append((0.40 + 0.70 * math.cos(a) * 0.98, 0.70 * math.sin(a) * 0.86))
    t = math.radians(-35)          # hilalin agzi sag uste baksin
    pts = [(x * math.cos(t) - z * math.sin(t), x * math.sin(t) + z * math.cos(t)) for x, z in pts]
    prism(pts, 0.40, M('gold', 0.22, 0.7), loc=(-0.08, 0, 0.12), bevel=0.10, seg=5)
    bl = M('white', 0.35, 0.3)
    for (x, z, r) in ((0.30, -0.62, 0.26), (0.58, -0.56, 0.32), (0.86, -0.66, 0.22)):
        sph(r, bl, (x, -0.30, z))
    box((0.74, 0.40, 0.18), bl, (0.58, -0.30, -0.78), bevel=0.09, seg=4)
    return (-0.12, 0.0, 0.10)


ICONS = [("ag_gelisim", ic_ag_gelisim), ("ag_isealim", ic_ag_isealim), ("ag_ekipman", ic_ag_ekipman),
         ("ag_kampanya", ic_ag_kampanya), ("ag_saat", ic_ag_saat), ("ag_kalp", ic_ag_kalp), ("ag_bayrak", ic_ag_bayrak),
         ("ag_telefon", ic_ag_telefon), ("ag_sepet", ic_ag_sepet), ("ag_bisiklet", ic_ag_bisiklet),
         ("ag_scooter", ic_ag_scooter), ("ag_araba", ic_ag_araba), ("ag_gulen", ic_ag_gulen),
         ("notr", ic_notr), ("uzgun", ic_uzgun), ("motor", ic_motor),
         ("duraklat", ic_duraklat), ("oynat", ic_oynat), ("ay", ic_ay)]
if os.environ.get("KURYE_SIMGE_SADECE"):   # ornek: KURYE_SIMGE_SADECE=ay,motor
    _sec = set(os.environ["KURYE_SIMGE_SADECE"].split(","))
    ICONS = [(a, f) for a, f in ICONS if a in _sec]

try:
    main()
except Exception:
    log("FATAL\n" + traceback.format_exc())
    raise
