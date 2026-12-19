#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kurye Tycoon · arayüz ikonları, kalın konturlu çizim stili (u312).

Her ikon 256×256 bir SVG olarak koddan çizilir, rsvg-convert ile PNG'ye çevrilir:
  Resources/UI/Ikonlar/Kontur/ic_<ad>.png   (adlar Hud3D'deki 3B ikonlarla aynı; oyun ikisinden birini kullanır)
  Resources/UI/Ikonlar/Kontur/<32|64|128>/ic_<ad>.png   (u313: aynı çizim doğrudan o boyda)
Resources/UI altındaki dokular mipmap'siz içe aktarılır (Editor/ArayuzDokuAyari.cs): 256'lık doku 30–50 piksele inince
konturlar kırılıyor ("piksel piksel"). Oyun ikonun ekrandaki boyuna en yakın (≥) sürümü seçer (U.ArayuzIkonu / U.IkonSec).

Stil kuralları (bütün ikonlar aynı kurallarla, elle tek tek boyanmaz):
  * Kontur: koyu mürekkep (#2B1D3A, arayüzün yazı rengi), 13 px, yuvarlak köşe / uç.
  * Dolgu: paletten düz renk; her parçanın sağ altında aynı rengin koyusu (ışık sol üstten), geçiş yok.
  * Parlama: büyük parçalarda sol üstte tek kısa beyaz çizgi (isteğe bağlı).
  * Dış kenar: bütün ikonun çevresinde ince açık çerçeve (koyu panelde de silüet okunsun).
  * Çerçeve: içerik 18..238 arasında; büyük ikonlar aynı görsel ağırlıkta.

Kullanım (repo kökünden):
  python3 Tools/Arayuz/ikon_cizim.py              # bütün ikonları üretir
  python3 Tools/Arayuz/ikon_cizim.py --onizleme   # ayrıca /tmp/ikon_onizleme.png (açık ve koyu zeminde 24 / 40 / 72 px)
  python3 Tools/Arayuz/ikon_cizim.py kasa ekip    # yalnız bu ikonlar
"""
import math
import os
import subprocess
import sys
import tempfile

KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CIKTI = os.path.join(KOK, "Resources", "UI", "Ikonlar", "Kontur")

MUREKKEP = "#2B1D3A"
KONTUR = 13
DIS_KENAR = "#FFF8EC"
DIS_KALINLIK = KONTUR + 12
GOLGE_KAYMA = 13

# (ana, gölge) çiftleri
P = {
    "kirmizi": ("#F25C54", "#C83F39"),
    "turuncu": ("#FF9F43", "#DE7A22"),
    "sari": ("#FFD447", "#EBA92A"),
    "altin": ("#FFC53D", "#DE961C"),
    "yesil": ("#5CC97A", "#379C57"),
    "camgobegi": ("#3CC6C0", "#21958F"),
    "mavi": ("#4C9BFF", "#2C6CD0"),
    "lacivert": ("#41529B", "#2D3A73"),
    "mor": ("#A77BEA", "#7D55C3"),
    "pembe": ("#FF8FB8", "#DE618D"),
    "kahve": ("#C98A55", "#9A6236"),
    "krem": ("#FFF4DE", "#F0D7AC"),
    "beyaz": ("#FFFFFF", "#D9DFEE"),
    "gri": ("#B9C0D3", "#8C95AE"),
    "koyu": ("#4A3E5E", "#33293F"),
    "gok": ("#9FD3FF", "#6FAEEA"),
}


# ---------------------------------------------------------------------------------------------------------------- parçalar

class Parca:
    """Tek bir dolu şekil: SVG öğesi (fill / stroke içermez), renk anahtarı, gölge ve parlama ayarları."""

    def __init__(self, el, renk, golge=True, parla=None, kontur=True, dis=True, kalinlik=KONTUR):
        self.el = el
        self.renk = renk
        self.golge = golge
        self.parla = parla      # parlama çizgisinin yolu (path d) ya da None
        self.kontur = kontur
        self.dis = dis
        self.kalinlik = kalinlik   # kontur kalınlığı (küçük iç ayrıntılarda ince)


class Cizgi:
    """Dolgusuz kalın çizgi (ör. ışın, el, bağ): mürekkep kontur + içinde renkli çizgi."""

    def __init__(self, d, renk, kalinlik=20, dis=True):
        self.d = d
        self.renk = renk
        self.kalinlik = kalinlik
        self.dis = dis


class Mürekkep:
    """Doğrudan mürekkep renginde çizim (yüz ifadesi, saat kolları, yazı çizgileri): kontur ve gölge yok."""

    def __init__(self, el, dolu=True, kalinlik=KONTUR):
        self.el = el
        self.dolu = dolu
        self.kalinlik = kalinlik


def daire(cx, cy, r):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}"/>'


def elips(cx, cy, rx, ry, aci=0):
    t = f' transform="rotate({aci} {cx} {cy})"' if aci else ""
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"{t}/>'


def dikdortgen(x, y, w, h, r=0, aci=0, merkez=None):
    t = ""
    if aci:
        mx, my = merkez if merkez else (x + w / 2, y + h / 2)
        t = f' transform="rotate({aci} {mx} {my})"'
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" ry="{r}"{t}/>'


def yol(d, t=""):
    return f'<path d="{d}"{(" transform=" + chr(34) + t + chr(34)) if t else ""}/>'


def cokgen(noktalar, r=0):
    """Köşeleri r kadar yuvarlatılmış çokgen (path)."""
    if r <= 0:
        return yol("M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in noktalar) + " Z")
    n = len(noktalar)
    parcalar = []
    for i in range(n):
        x0, y0 = noktalar[i - 1]
        x1, y1 = noktalar[i]
        x2, y2 = noktalar[(i + 1) % n]
        v1 = (x0 - x1, y0 - y1)
        v2 = (x2 - x1, y2 - y1)
        l1 = math.hypot(*v1)
        l2 = math.hypot(*v2)
        rr = min(r, l1 / 2, l2 / 2)
        a = (x1 + v1[0] / l1 * rr, y1 + v1[1] / l1 * rr)
        b = (x1 + v2[0] / l2 * rr, y1 + v2[1] / l2 * rr)
        parcalar.append((a, (x1, y1), b))
    d = f"M{parcalar[0][0][0]:.1f},{parcalar[0][0][1]:.1f}"
    for i, (a, k, b) in enumerate(parcalar):
        if i > 0:
            d += f" L{a[0]:.1f},{a[1]:.1f}"
        d += f" Q{k[0]:.1f},{k[1]:.1f} {b[0]:.1f},{b[1]:.1f}"
    return yol(d + " Z")


def _kesisim(c1, c2):
    """İki dairenin kesişim noktaları (y'si küçük olan önce)."""
    (x1, y1, r1), (x2, y2, r2) = c1, c2
    d = math.hypot(x2 - x1, y2 - y1)
    a = (r1 * r1 - r2 * r2 + d * d) / (2 * d)
    h = math.sqrt(max(0.0, r1 * r1 - a * a))
    mx, my = x1 + a * (x2 - x1) / d, y1 + a * (y2 - y1) / d
    p = (mx + h * (y2 - y1) / d, my - h * (x2 - x1) / d)
    q = (mx - h * (y2 - y1) / d, my + h * (x2 - x1) / d)
    return (p, q) if p[1] <= q[1] else (q, p)


def _yay(c, a, b, saat_yonu=True):
    """c dairesinde a'dan b'ye yay komutu (SVG; ekran koordinatında saat yönü = açı artar)."""
    x, y, r = c
    ta = math.atan2(a[1] - y, a[0] - x)
    tb = math.atan2(b[1] - y, b[0] - x)
    acikl = (tb - ta) % (2 * math.pi) if saat_yonu else (ta - tb) % (2 * math.pi)
    return f"A{r:.1f},{r:.1f} 0 {1 if acikl > math.pi else 0} {1 if saat_yonu else 0} {b[0]:.1f},{b[1]:.1f}"


def bulut(x, taban, w):
    """Düz tabanlı bulut: sol alt köşe (x, taban), genişlik w. Daireler soldan sağa; ilk ve son taban çizgisini keser."""
    s = w / 200.0
    ds = [(x + cx * s, taban + cy * s, r * s) for cx, cy, r in ((36, -30, 34), (88, -70, 52), (146, -60, 42), (170, -28, 30))]
    x0, y0, r0 = ds[0]
    bas = (x0 - math.sqrt(r0 * r0 - (taban - y0) ** 2), taban)
    xn, yn, rn = ds[-1]
    son = (xn + math.sqrt(rn * rn - (taban - yn) ** 2), taban)
    d = f"M{bas[0]:.1f},{bas[1]:.1f}"
    nokta = bas
    for i, c in enumerate(ds):
        sonraki = _kesisim(c, ds[i + 1])[0] if i + 1 < len(ds) else son
        d += " " + _yay(c, nokta, sonraki)
        nokta = sonraki
    return yol(d + " Z")


def hilal(dis_, ic):
    """Hilal: dis_ dairesinden ic dairesinin çıkarılmışı (iki daire kesişmeli)."""
    p, q = _kesisim(dis_, ic)
    ix, iy, ir = ic
    # dış yay: ic dairesinin dışında kalan taraf; iç yay: dis_ dairesinin içinde kalan taraf
    for yon in (True, False):
        x, y, r = dis_
        ta = math.atan2(p[1] - y, p[0] - x)
        tb = math.atan2(q[1] - y, q[0] - x)
        acikl = (tb - ta) % (2 * math.pi) if yon else (ta - tb) % (2 * math.pi)
        orta = ta + (acikl / 2 if yon else -acikl / 2)
        m = (x + r * math.cos(orta), y + r * math.sin(orta))
        if math.hypot(m[0] - ix, m[1] - iy) > ir:
            dis_yon = yon
            break
    d = f"M{p[0]:.1f},{p[1]:.1f} " + _yay(dis_, p, q, dis_yon) + " " + _yay(ic, q, p, not dis_yon)
    return yol(d + " Z")


def damla(cx, cy, r):
    """Yağmur damlası: alttaki dairenin merkezi (cx, cy), ucu yukarıda."""
    u = cy - 2.2 * r
    return yol(f"M{cx:.1f},{u:.1f} Q{cx + r * 1.05:.1f},{cy - 0.9 * r:.1f} {cx + r:.1f},{cy:.1f} "
               f"A{r:.1f},{r:.1f} 0 1 1 {cx - r:.1f},{cy:.1f} Q{cx - r * 1.05:.1f},{cy - 0.9 * r:.1f} {cx:.1f},{u:.1f} Z")


def dilim(cx, cy, r, a0, a1):
    """Pasta dilimi: a0'dan a1'e (derece, saat yönü)."""
    p0 = (cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0)))
    p1 = (cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1)))
    buyuk = 1 if (a1 - a0) % 360 > 180 else 0
    return yol(f"M{cx:.1f},{cy:.1f} L{p0[0]:.1f},{p0[1]:.1f} A{r},{r} 0 {buyuk} 1 {p1[0]:.1f},{p1[1]:.1f} Z")


def ok_ucu(x0, y0, x1, y1, boy=52, en=48):
    """(x0,y0) → (x1,y1) çizgisinin ucuna üçgen ok başı (çizginin ucu üçgenin içinde kalır)."""
    l = math.hypot(x1 - x0, y1 - y0)
    dx, dy = (x1 - x0) / l, (y1 - y0) / l
    tx, ty = x1 + dx * boy * 0.55, y1 + dy * boy * 0.55
    bx, by = x1 - dx * boy * 0.45, y1 - dy * boy * 0.45
    return [(tx, ty), (bx - dy * en / 2, by + dx * en / 2), (bx + dy * en / 2, by - dx * en / 2)]


def isinlar(cx, cy, r_ic, r_dis, en=18, n=8, aci0=0):
    """Güneş ışınları (yuvarlak uçlu çubuklar)."""
    return [Parca(dikdortgen(cx - en / 2, cy - r_dis, en, r_dis - r_ic, en / 2, aci=aci0 + i * 360 / n, merkez=(cx, cy)), "turuncu", golge=False)
            for i in range(n)]


def kar_tanesi(cx, cy, r, kalinlik=9):
    d = " ".join(f"M{cx - r * math.cos(math.radians(a)):.1f},{cy - r * math.sin(math.radians(a)):.1f} "
                 f"L{cx + r * math.cos(math.radians(a)):.1f},{cy + r * math.sin(math.radians(a)):.1f}" for a in (90, 30, -30))
    return Cizgi(d, "gok", kalinlik)


def yildiz_noktalari(cx, cy, r1, r2, n=5, aci=-90):
    pts = []
    for i in range(n * 2):
        r = r1 if i % 2 == 0 else r2
        a = math.radians(aci + i * 180 / n)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


# ---------------------------------------------------------------------------------------------------------------- SVG

def svg(ogeler):
    tanim = []
    dis = []
    govde = []
    for i, o in enumerate(ogeler):
        if isinstance(o, Parca):
            ana, golge = P[o.renk]
            if o.dis:
                dis.append(f'<g fill="{DIS_KENAR}" stroke="{DIS_KENAR}" stroke-width="{DIS_KALINLIK}" stroke-linejoin="round" stroke-linecap="round">{o.el}</g>')
            if o.golge:
                tanim.append(f'<clipPath id="k{i}">{o.el}</clipPath>')
                govde.append(f'<g clip-path="url(#k{i})"><g fill="{golge}">{o.el}</g>'
                             f'<g fill="{ana}" transform="translate({-GOLGE_KAYMA},{-GOLGE_KAYMA})">{o.el}</g></g>')
            else:
                govde.append(f'<g fill="{ana}">{o.el}</g>')
            if o.parla:
                govde.append(f'<path d="{o.parla}" fill="none" stroke="#FFFFFF" stroke-opacity="0.85" stroke-width="10" stroke-linecap="round"/>')
            if o.kontur:
                govde.append(f'<g fill="none" stroke="{MUREKKEP}" stroke-width="{o.kalinlik}" stroke-linejoin="round" stroke-linecap="round">{o.el}</g>')
        elif isinstance(o, Cizgi):
            ana, _ = P[o.renk]
            if o.dis:
                dis.append(f'<path d="{o.d}" fill="none" stroke="{DIS_KENAR}" stroke-width="{o.kalinlik + KONTUR * 2 + 12}" stroke-linecap="round" stroke-linejoin="round"/>')
            govde.append(f'<path d="{o.d}" fill="none" stroke="{MUREKKEP}" stroke-width="{o.kalinlik + KONTUR * 2}" stroke-linecap="round" stroke-linejoin="round"/>')
            govde.append(f'<path d="{o.d}" fill="none" stroke="{ana}" stroke-width="{o.kalinlik}" stroke-linecap="round" stroke-linejoin="round"/>')
        elif isinstance(o, Mürekkep):
            if o.dolu:
                govde.append(f'<g fill="{MUREKKEP}">{o.el}</g>')
            else:
                govde.append(f'<g fill="none" stroke="{MUREKKEP}" stroke-width="{o.kalinlik}" stroke-linecap="round" stroke-linejoin="round">{o.el}</g>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">'
            f'<defs>{"".join(tanim)}</defs>{"".join(dis)}{"".join(govde)}</svg>')


# ---------------------------------------------------------------------------------------------------------------- ikonlar

IKONLAR = {}


def ikon(ad):
    def kaydet(f):
        IKONLAR[ad] = f
        return f
    return kaydet


@ikon("kasa")
def _kasa():
    o = []
    # arkada eğik banknot, önde iki sütun madeni para (sol üç, sağ iki)
    o.append(Parca(dikdortgen(28, 70, 168, 100, 16, aci=-10), "yesil", parla="M54,96 L104,88"))
    o.append(Parca(elips(112, 118, 26, 26), "yesil", golge=False))
    o.append(Mürekkep(yol("M112,104 L112,132"), dolu=False, kalinlik=10))
    for y in (214, 190, 166):
        o.append(Parca(elips(92, y, 56, 20), "altin", parla="M58,%d L86,%d" % (y - 6, y - 9) if y == 166 else None))
    for y in (214, 190):
        o.append(Parca(elips(184, y, 48, 18), "altin", parla="M156,%d L178,%d" % (y - 6, y - 8) if y == 190 else None))
    return o


@ikon("ekip")
def _ekip():
    o = []
    o.append(Parca(dikdortgen(52, 52, 152, 184, 22), "mavi", parla="M74,92 L74,128"))
    o.append(Parca(dikdortgen(100, 24, 56, 44, 14), "gri"))
    o.append(Parca(dikdortgen(74, 86, 108, 86, 14), "beyaz", golge=False))
    o.append(Parca(daire(128, 116, 20), "turuncu"))
    o.append(Parca(yol("M92,172 Q92,140 128,140 Q164,140 164,172 Z"), "turuncu"))
    o.append(Parca(dikdortgen(80, 190, 96, 14, 7), "beyaz", golge=False))
    return o


@ikon("isletme")
def _isletme():
    o = []
    o.append(Parca(dikdortgen(40, 104, 176, 124, 10), "krem", parla="M60,126 L60,150"))
    o.append(Parca(dikdortgen(150, 146, 46, 82, 8), "kahve"))
    o.append(Parca(dikdortgen(60, 146, 70, 52, 8), "gok", parla="M74,160 L92,160"))
    # tente: kırmızı / beyaz dilimler, alt kenarı yuvarlak fistolu; üstte tabela çubuğu
    w = 200 / 5
    for k in range(5):
        x = 28 + k * w
        o.append(Parca(yol(f"M{x:.1f},56 L{x + w:.1f},56 L{x + w:.1f},100 A{w / 2:.1f},{w / 2:.1f} 0 0 1 {x:.1f},100 Z"),
                       "kirmizi" if k % 2 == 0 else "beyaz", golge=False))
    o.append(Parca(dikdortgen(20, 32, 216, 32, 12), "kirmizi", parla="M40,44 L84,44"))
    return o


@ikon("hedefler")
def _hedefler():
    o = []
    o.append(Parca(daire(116, 140, 96), "beyaz"))
    o.append(Parca(daire(116, 140, 70), "kirmizi", golge=False))
    o.append(Parca(daire(116, 140, 44), "beyaz", golge=False))
    o.append(Parca(daire(116, 140, 20), "kirmizi", golge=False))
    o.append(Cizgi("M124,132 L208,48", "kahve", 12))
    o.append(Parca(cokgen([(196, 28), (232, 24), (228, 60), (210, 64), (192, 46)], 6), "turuncu", golge=False))
    return o


@ikon("ayarlar")
def _ayarlar():
    n = 8
    pts = []
    for i in range(n * 4):
        a = math.radians(i * 360 / (n * 4) - 90 + 360 / (n * 8))
        r = 104 if (i % 4) in (0, 1) else 78
        pts.append((128 + r * math.cos(a), 128 + r * math.sin(a)))
    o = [Parca(cokgen(pts, 8), "gri", parla="M70,96 Q82,74 104,64")]
    o.append(Parca(daire(128, 128, 34), "koyu", golge=False))
    return o


@ikon("hava_gunesli")
def _gunes():
    o = []
    for i in range(8):
        a = i * 45
        o.append(Parca(dikdortgen(119, 18, 18, 40, 9, aci=a, merkez=(128, 128)), "turuncu", golge=False))
    o.append(Parca(daire(128, 128, 62), "sari", parla="M96,104 Q104,88 122,82"))
    return o


@ikon("bil_uyari")
def _uyari():
    o = [Parca(cokgen([(128, 26), (236, 218), (20, 218)], 26), "sari", parla="M110,70 L80,124")]
    o.append(Mürekkep(dikdortgen(116, 92, 24, 74, 12)))
    o.append(Mürekkep(daire(128, 190, 14)))
    return o


@ikon("itibar")
def _itibar():
    return [Parca(cokgen(yildiz_noktalari(128, 136, 112, 52), 12), "altin", parla="M100,96 L116,72")]


@ikon("itibar_bos")
def _itibar_bos():
    return [Parca(cokgen(yildiz_noktalari(128, 136, 112, 52), 12), "gri")]


@ikon("siparisler")
def _siparisler():
    o = []
    # fiş (zikzak alt kenar) ve önde servis zili
    fis = "M58,26 L170,26 Q180,26 180,36 L180,150 L58,150 L58,36 Q58,26 68,26 Z"
    o.append(Parca(yol(fis), "beyaz", parla="M78,50 L78,80"))
    o.append(Mürekkep(yol("M84,62 L154,62 M84,90 L154,90 M84,118 L130,118"), dolu=False, kalinlik=10))
    o.append(Parca(yol("M44,206 Q44,132 128,132 Q212,132 212,206 Z"), "kirmizi", parla="M76,176 Q84,152 108,146"))
    o.append(Parca(daire(128, 124, 14), "altin", golge=False))
    o.append(Parca(dikdortgen(28, 200, 200, 26, 12), "gri"))
    return o


@ikon("kurye")
def _kurye():
    o = []
    o.append(Cizgi("M176,150 L162,66", "koyu", 12))          # ön çatal / gidon sapı
    o.append(Cizgi("M140,62 L182,62", "koyu", 12))           # gidon
    o.append(Parca(yol("M36,182 Q36,146 80,146 L140,146 Q160,146 168,124 L178,124 Q200,150 210,176 Q212,186 202,186 L46,186 Q36,186 36,182 Z"),
                   "mavi", parla="M60,158 L104,158"))
    o.append(Parca(daire(72, 196, 30), "koyu", golge=False))
    o.append(Parca(daire(190, 196, 30), "koyu", golge=False))
    o.append(Parca(daire(72, 196, 11), "gri", golge=False, kontur=False))
    o.append(Parca(daire(190, 196, 11), "gri", golge=False, kontur=False))
    o.append(Parca(dikdortgen(30, 70, 84, 78, 12), "turuncu", parla="M46,88 L46,112"))
    o.append(Mürekkep(dikdortgen(62, 70, 20, 26, 4)))
    return o


@ikon("fatura")
def _fatura():
    o = []
    kagit = "M54,22 L158,22 L202,66 L202,224 Q202,234 192,234 L64,234 Q54,234 54,224 Z"
    o.append(Parca(yol(kagit), "beyaz", parla="M74,46 L74,82"))
    o.append(Parca(yol("M158,22 L158,58 Q158,66 166,66 L202,66 Z"), "gri", golge=False))
    o.append(Mürekkep(yol("M82,96 L172,96 M82,124 L172,124 M82,152 L140,152"), dolu=False, kalinlik=10))
    o.append(Parca(daire(178, 196, 38), "kirmizi", golge=False))
    o.append(Mürekkep(dikdortgen(171, 172, 14, 30, 7)))
    o.append(Mürekkep(daire(178, 216, 8)))
    return o


@ikon("sirket")
def _sirket():
    o = []
    o.append(Parca(dikdortgen(40, 62, 96, 172, 10), "mavi", parla="M58,84 L58,120"))
    for r in range(4):
        for c in range(2):
            o.append(Parca(dikdortgen(58 + c * 38, 86 + r * 34, 22, 20, 4), "gok", golge=False, kontur=False))
    o.append(Parca(dikdortgen(136, 120, 72, 114, 10), "lacivert"))
    o.append(Cizgi("M58,214 L110,168 L146,190 L214,110", "yesil", 18))
    o.append(Parca(cokgen([(186, 92), (232, 86), (226, 132)], 8), "yesil", golge=False))
    return o


# ---- menü / gelişim ağacı ----------------------------------------------------------------------------------------

@ikon("motor")
def _motor():
    o = []
    o.append(Cizgi("M176,150 L162,66", "koyu", 12))
    o.append(Cizgi("M140,62 L182,62", "koyu", 12))
    o.append(Parca(yol("M36,182 Q36,146 80,146 L140,146 Q160,146 168,124 L178,124 Q200,150 210,176 Q212,186 202,186 L46,186 Q36,186 36,182 Z"),
                   "kirmizi", parla="M60,158 L104,158"))
    o.append(Parca(dikdortgen(52, 116, 80, 30, 14), "koyu"))      # sele
    o.append(Parca(daire(72, 196, 30), "koyu", golge=False))
    o.append(Parca(daire(190, 196, 30), "koyu", golge=False))
    o.append(Parca(daire(72, 196, 11), "gri", golge=False, kontur=False))
    o.append(Parca(daire(190, 196, 11), "gri", golge=False, kontur=False))
    o.append(Parca(dikdortgen(184, 84, 26, 18, 8), "sari", golge=False, kalinlik=10))   # far
    return o


@ikon("ag_araba")
def _araba():
    o = []
    o.append(Parca(cokgen([(70, 62), (166, 62), (198, 124), (38, 124)], 16), "kirmizi"))
    o.append(Parca(cokgen([(80, 80), (114, 80), (114, 118), (62, 118)], 6), "gok", golge=False, kalinlik=10))
    o.append(Parca(cokgen([(128, 80), (158, 80), (178, 118), (128, 118)], 6), "gok", golge=False, kalinlik=10))
    o.append(Parca(dikdortgen(20, 114, 216, 72, 24), "kirmizi", parla="M44,136 L92,136"))
    o.append(Parca(dikdortgen(204, 132, 22, 18, 7), "sari", golge=False, kalinlik=10))
    for x in (74, 182):
        o.append(Parca(daire(x, 190, 32), "koyu", golge=False))
        o.append(Parca(daire(x, 190, 12), "gri", golge=False, kontur=False))
    return o


@ikon("ag_bisiklet")
def _bisiklet():
    o = []
    for x in (64, 192):
        o.append(Cizgi(f"M{x - 44},172 A44,44 0 1 0 {x + 44},172 A44,44 0 1 0 {x - 44},172", "koyu", 10))
    o.append(Cizgi("M64,172 L104,104 L126,172 Z M104,104 L174,104 L126,172 M174,104 L192,172", "mavi", 12))
    o.append(Cizgi("M174,104 L164,70 L190,66", "koyu", 10))
    o.append(Cizgi("M104,104 L96,80", "koyu", 10))
    o.append(Parca(dikdortgen(70, 66, 50, 20, 10), "koyu", golge=False))
    for x in (64, 192):
        o.append(Parca(daire(x, 172, 11), "gri", golge=False, kalinlik=9))
    o.append(Parca(daire(126, 172, 13), "gri", golge=False, kalinlik=9))
    return o


@ikon("ag_scooter")
def _scooter():
    o = []
    o.append(Cizgi("M190,186 L166,46", "camgobegi", 14))
    o.append(Cizgi("M142,42 L190,42", "koyu", 12))
    o.append(Parca(dikdortgen(40, 168, 160, 26, 13), "camgobegi", parla="M60,178 L110,178"))
    for x in (60, 196):
        o.append(Parca(daire(x, 204, 26), "koyu", golge=False))
        o.append(Parca(daire(x, 204, 9), "gri", golge=False, kontur=False))
    return o


@ikon("ag_bayrak")
def _bayrak():
    o = []
    o.append(Parca(dikdortgen(28, 210, 72, 24, 12), "gri"))
    o.append(Cizgi("M64,44 L64,214", "gri", 12))
    o.append(Parca(yol("M74,44 Q112,26 148,46 Q184,66 224,48 L224,140 Q184,158 148,138 Q112,118 74,136 Z"), "kirmizi",
                   parla="M92,62 Q110,52 128,56"))
    o.append(Parca(cokgen(yildiz_noktalari(150, 92, 30, 13), 4), "beyaz", golge=False, kalinlik=10))
    o.append(Parca(daire(64, 34, 16), "altin", golge=False))
    return o


@ikon("ag_ekipman")
def _ekipman():
    o = []
    o.append(Cizgi("M88,94 L88,64 Q88,50 102,50 L154,50 Q168,50 168,64 L168,94", "gri", 14))
    o.append(Parca(dikdortgen(24, 88, 208, 140, 18), "kirmizi", parla="M46,112 L46,140"))
    o.append(Mürekkep(yol("M24,136 L232,136"), dolu=False, kalinlik=11))
    o.append(Parca(dikdortgen(108, 120, 40, 34, 8), "altin", golge=False, kalinlik=10))
    return o


@ikon("ag_gelisim")
def _gelisim():
    o = [Parca(cokgen([(112, 22), (198, 112), (148, 112), (148, 234), (76, 234), (76, 112), (26, 112)], 12), "yesil",
                parla="M104,52 L66,92")]
    o.append(Parca(cokgen(yildiz_noktalari(198, 62, 40, 18), 6), "altin"))
    return o


def yuz(agiz):
    o = [Parca(daire(128, 128, 106), "sari", parla="M66,92 Q78,64 106,52")]
    if agiz == "uzgun":
        o.append(Mürekkep(yol("M68,86 L104,72 M188,86 L152,72"), dolu=False, kalinlik=11))
    o.append(Mürekkep(elips(94, 112, 12, 18)))
    o.append(Mürekkep(elips(162, 112, 12, 18)))
    if agiz == "gulen":
        o.append(Parca(elips(64, 150, 18, 11), "pembe", golge=False, kontur=False, dis=False))
        o.append(Parca(elips(192, 150, 18, 11), "pembe", golge=False, kontur=False, dis=False))
        o.append(Mürekkep(yol("M80,150 Q128,202 176,150"), dolu=False, kalinlik=14))
    elif agiz == "notr":
        o.append(Mürekkep(yol("M90,168 L166,168"), dolu=False, kalinlik=14))
    else:
        o.append(Mürekkep(yol("M86,184 Q128,146 170,184"), dolu=False, kalinlik=14))
        o.append(Parca(damla(70, 168, 14), "gok", golge=False, kalinlik=9, dis=False))
    return o


@ikon("ag_gulen")
def _gulen():
    return yuz("gulen")


@ikon("notr")
def _notr():
    return yuz("notr")


@ikon("uzgun")
def _uzgun():
    return yuz("uzgun")


@ikon("ag_isealim")
def _isealim():
    o = []
    o.append(Parca(yol("M24,234 Q24,140 100,140 Q176,140 176,234 Z"), "mavi", parla="M48,190 Q52,168 70,158"))
    o.append(Parca(daire(100, 84, 48), "mavi", parla="M72,70 Q78,54 94,48"))
    o.append(Parca(daire(184, 160, 48), "yesil"))
    o.append(Mürekkep(yol("M184,136 L184,184 M160,160 L208,160"), dolu=False, kalinlik=18))
    return o


@ikon("ag_kalp")
def _kalp():
    return [Parca(yol("M128,224 C60,172 22,132 28,88 C34,46 82,30 110,54 Q120,62 128,76 Q136,62 146,54 "
                      "C174,30 222,46 228,88 C234,132 196,172 128,224 Z"), "kirmizi", parla="M58,82 Q64,64 84,58")]


@ikon("ag_kampanya")
def _kampanya():
    o = []
    o.append(Parca(yol("M92,146 L84,206 Q82,216 92,216 L110,216 Q120,216 120,206 L124,152 Z"), "koyu"))
    o.append(Parca(dikdortgen(30, 92, 42, 64, 12), "koyu"))
    o.append(Parca(cokgen([(64, 96), (178, 38), (178, 210), (64, 152)], 12), "turuncu", parla="M86,110 L150,78"))
    o.append(Parca(elips(182, 124, 22, 86), "krem", golge=False))
    o.append(Cizgi("M216,88 L232,76 M220,124 L238,124 M216,160 L232,172", "sari", 6))
    return o


@ikon("ag_saat")
def _saat():
    o = []
    o.append(Cizgi("M84,204 L66,228 M172,204 L190,228", "koyu", 10))
    o.append(Parca(daire(66, 62, 28), "altin", golge=False))
    o.append(Parca(daire(190, 62, 28), "altin", golge=False))
    o.append(Parca(daire(128, 138, 90), "kirmizi", parla="M64,108 Q76,80 104,64"))
    o.append(Parca(daire(128, 138, 64), "beyaz", golge=False))
    o.append(Mürekkep(yol("M128,138 L128,96 M128,138 L160,154"), dolu=False, kalinlik=12))
    o.append(Mürekkep(daire(128, 138, 9)))
    return o


@ikon("ag_sepet")
def _sepet():
    o = []
    o.append(Cizgi("M64,108 Q64,32 128,32 Q192,32 192,108", "koyu", 12))
    o.append(Parca(daire(94, 102, 30), "yesil", golge=False))
    o.append(Parca(daire(158, 98, 32), "kirmizi", golge=False))
    o.append(Parca(cokgen([(36, 118), (220, 118), (198, 228), (58, 228)], 14), "turuncu", parla="M58,140 L68,190"))
    o.append(Mürekkep(yol("M96,148 L100,204 M128,148 L128,204 M160,148 L156,204"), dolu=False, kalinlik=10))
    o.append(Parca(dikdortgen(22, 106, 212, 32, 14), "kahve"))
    return o


@ikon("ag_telefon")
def _telefon():
    o = []
    o.append(Parca(dikdortgen(58, 16, 140, 226, 26), "koyu"))
    o.append(Parca(dikdortgen(76, 40, 104, 164, 10), "gok", golge=False, kalinlik=10))
    o.append(Parca(dikdortgen(108, 216, 40, 10, 5), "gri", golge=False, kontur=False))
    o.append(Parca(yol("M128,180 Q88,138 88,112 A40,40 0 1 1 168,112 Q168,138 128,180 Z"), "kirmizi", parla="M104,96 Q110,82 124,78"))
    o.append(Parca(daire(128, 110, 14), "beyaz", golge=False, kalinlik=10))
    return o


# ---- bildirim / genel ----------------------------------------------------------------------------------------------

@ikon("bil_iptal")
def _iptal():
    return [Parca(daire(128, 128, 104), "kirmizi", parla="M62,92 Q74,64 100,52"),
            Cizgi("M90,90 L166,166 M166,90 L90,166", "beyaz", 22)]


@ikon("bil_onay")
def _onay():
    return [Parca(daire(128, 128, 104), "yesil", parla="M62,92 Q74,64 100,52"),
            Cizgi("M78,132 L112,166 L180,96", "beyaz", 22)]


@ikon("bil_ipucu")
def _ipucu():
    o = [Parca(yol("M128,20 A76,76 0 0 1 176,155 Q164,168 164,182 L92,182 Q92,168 80,155 A76,76 0 0 1 128,20 Z"), "sari",
               parla="M80,84 Q86,58 112,46")]
    o.append(Mürekkep(yol("M108,122 L128,148 L148,122"), dolu=False, kalinlik=10))
    o.append(Parca(dikdortgen(90, 180, 76, 24, 10), "gri"))
    o.append(Parca(dikdortgen(96, 202, 64, 22, 10), "gri"))
    o.append(Parca(dikdortgen(110, 222, 36, 14, 7), "koyu", golge=False))
    return o


@ikon("bil_kupa")
def _kupa():
    o = []
    o.append(Cizgi("M72,62 Q32,62 36,96 Q40,126 78,128", "altin", 12))
    o.append(Cizgi("M184,62 Q224,62 220,96 Q216,126 178,128", "altin", 12))
    o.append(Parca(dikdortgen(112, 150, 32, 44, 6), "altin"))
    o.append(Parca(dikdortgen(60, 190, 136, 42, 12), "kirmizi", parla="M80,204 L112,204"))
    o.append(Parca(yol("M66,34 L190,34 L190,92 Q190,160 128,162 Q66,160 66,92 Z"), "altin", parla="M86,56 L86,96"))
    o.append(Parca(cokgen(yildiz_noktalari(128, 94, 30, 14), 4), "krem", golge=False, kalinlik=10))
    return o


@ikon("boost")
def _boost():
    return [Parca(cokgen([(146, 18), (54, 142), (116, 142), (96, 238), (202, 102), (140, 102), (180, 18)], 10), "sari",
                  parla="M138,42 L100,96")]


@ikon("dikkat")
def _dikkat():
    o = []
    o.append(Parca(daire(128, 206, 24), "turuncu", golge=False))
    o.append(Parca(daire(128, 30, 14), "altin", golge=False))
    o.append(Parca(yol("M128,36 Q188,36 192,108 L196,164 Q198,180 216,188 L216,204 L40,204 L40,188 Q58,180 60,164 "
                       "L64,108 Q68,36 128,36 Z"), "altin", parla="M88,92 Q92,68 112,58"))
    o.append(Parca(daire(196, 70, 30), "kirmizi"))
    return o


@ikon("duraklat")
def _duraklat():
    return [Parca(dikdortgen(52, 30, 58, 196, 22), "mavi", parla="M72,54 L72,100"),
            Parca(dikdortgen(146, 30, 58, 196, 22), "mavi", parla="M166,54 L166,100")]


@ikon("oynat")
def _oynat():
    return [Parca(cokgen([(62, 28), (226, 128), (62, 228)], 24), "yesil", parla="M84,72 L84,124")]


@ikon("mesaj")
def _mesaj():
    o = [Parca(dikdortgen(22, 52, 212, 156, 20), "krem", parla="M42,74 L42,104")]
    o.append(Mürekkep(yol("M30,62 L128,140 L226,62"), dolu=False, kalinlik=12))
    o.append(Parca(daire(128, 140, 26), "kirmizi", golge=False))
    return o


@ikon("pati")
def _pati():
    o = [Parca(daire(128, 128, 106), "mavi", parla="M62,92 Q74,64 100,52")]
    o.append(Parca(yol("M128,124 Q168,124 178,166 Q184,196 158,196 Q142,196 128,188 Q114,196 98,196 Q72,196 78,166 Q88,124 128,124 Z"),
                   "beyaz", golge=False, kalinlik=10))
    for x, y, a in ((72, 108, -22), (106, 72, -8), (150, 72, 8), (184, 108, 22)):
        o.append(Parca(elips(x, y, 18, 24, a), "beyaz", golge=False, kalinlik=10))
    return o


@ikon("pazar")
def _pazar():
    # mavi büyük dilim; yeşil ve turuncu orta açıları yönünde dışarı çekilmiş
    cx, cy, r = 112, 136, 92
    o = [Parca(dilim(cx, cy, r, 60, 270), "mavi", parla="M38,124 Q42,88 72,64")]
    for a0, a1, renk, kay in ((270, 330, "yesil", 12), (330, 420, "turuncu", 16)):
        orta = math.radians((a0 + a1) / 2)
        o.append(Parca(dilim(cx + kay * math.cos(orta), cy + kay * math.sin(orta), r, a0, a1), renk))
    return o


def takvim_govde(izgara):
    o = [Parca(dikdortgen(26, 42, 204, 192, 20), "beyaz", parla="M46,118 L46,150")]
    o.append(Parca(yol("M26,62 Q26,42 46,42 L210,42 Q230,42 230,62 L230,102 L26,102 Z"), "kirmizi", parla="M46,60 L92,60"))
    if izgara:
        for r in range(3):
            for c in range(3):
                renk = "turuncu" if (r, c) == (1, 1) else "gri"
                o.append(Parca(dikdortgen(56 + c * 52, 120 + r * 36, 40, 26, 6), renk, golge=False, kontur=False, dis=False))
    for x in (70, 168):
        o.append(Parca(dikdortgen(x, 20, 20, 46, 10), "gri", golge=False))
    return o


@ikon("takvim")
def _takvim():
    return takvim_govde(True)


@ikon("takvim_sayfa")
def _takvim_sayfa():
    return takvim_govde(False)


# ---- binalar --------------------------------------------------------------------------------------------------------

@ikon("bina_apartman")
def _apartman():
    o = [Parca(dikdortgen(58, 34, 140, 202, 10), "krem", parla="M76,56 L76,96")]
    o.append(Parca(dikdortgen(48, 20, 160, 28, 10), "mavi"))
    for r, y in enumerate((66, 104, 142, 180)):
        for c, x in enumerate((78, 115, 152)):
            if r == 3 and c == 1:
                continue
            o.append(Parca(dikdortgen(x, y, 26, 24, 5), "mavi", golge=False, kontur=False, dis=False))
    o.append(Parca(dikdortgen(110, 186, 36, 50, 6), "yesil", golge=False, kalinlik=10))
    return o


@ikon("bina_ev")
def _ev():
    o = []
    o.append(Parca(dikdortgen(164, 38, 30, 60, 6), "kahve"))
    o.append(Parca(dikdortgen(18, 214, 220, 22, 11), "yesil", golge=False))
    o.append(Parca(dikdortgen(50, 108, 156, 118, 8), "krem"))
    o.append(Parca(cokgen([(128, 22), (236, 120), (20, 120)], 16), "kirmizi", parla="M98,62 L64,94"))
    o.append(Parca(dikdortgen(136, 152, 42, 74, 8), "mavi", golge=False))
    o.append(Parca(dikdortgen(72, 144, 44, 40, 6), "gok", golge=False, kalinlik=10))
    return o


@ikon("bina_ofis")
def _ofis():
    o = [Parca(dikdortgen(94, 18, 68, 30, 8), "turuncu")]
    o.append(Parca(dikdortgen(36, 40, 184, 196, 14), "mavi", parla="M56,62 L56,100"))
    for y in (66, 104, 142):
        o.append(Parca(dikdortgen(60, y, 136, 24, 6), "gok", golge=False, kontur=False, dis=False))
    o.append(Parca(dikdortgen(106, 184, 44, 52, 6), "koyu", golge=False, kalinlik=10))
    return o


# ---- hava -----------------------------------------------------------------------------------------------------------

@ikon("hava")
def _hava():
    o = isinlar(160, 92, 58, 90, 16)
    o.append(Parca(daire(160, 92, 46), "sari", golge=False))
    o.append(Parca(bulut(20, 212, 196), "beyaz", parla="M58,166 Q62,148 80,140"))
    return o


@ikon("hava_bulutlu")
def _bulutlu():
    return [Parca(bulut(92, 118, 140), "gri"),
            Parca(bulut(18, 212, 200), "beyaz", parla="M56,166 Q60,148 78,140")]


@ikon("hava_firtina")
def _firtina():
    return [Parca(cokgen([(132, 150), (98, 200), (126, 200), (110, 240), (164, 184), (136, 184), (152, 150)], 6), "sari"),
            Parca(bulut(18, 164, 220), "gri", parla="M58,112 Q62,92 82,84")]


@ikon("hava_karli")
def _karli():
    o = [Parca(bulut(18, 150, 220), "beyaz", parla="M58,98 Q62,78 82,70")]
    o += [kar_tanesi(78, 206, 28, 10), kar_tanesi(178, 206, 28, 10)]
    return o


@ikon("hava_yagmurlu")
def _yagmurlu():
    o = [Parca(damla(x, y, 15), "mavi", golge=False, kalinlik=10) for x, y in ((72, 222), (128, 232), (184, 222))]
    o.append(Parca(bulut(18, 150, 220), "gri", parla="M58,98 Q62,78 82,70"))
    return o


def termometre(sicak):
    o = [Parca(yol("M150,40 A18,18 0 0 1 186,40 L186,160 A34,34 0 1 1 150,160 Z"), "beyaz")]
    renk = "kirmizi" if sicak else "mavi"
    ust = 78 if sicak else 150
    o.append(Parca(dikdortgen(161, ust, 14, 190 - ust, 7), renk, golge=False, kontur=False, dis=False))
    o.append(Parca(daire(168, 190, 22), renk, golge=False, kalinlik=10, dis=False))
    return o


@ikon("hava_sicak")
def _sicak():
    o = isinlar(80, 98, 50, 78, 14)
    o.append(Parca(daire(80, 98, 40), "sari", golge=False))
    return o + termometre(True)


@ikon("hava_soguk")
def _soguk():
    return [kar_tanesi(80, 120, 52, 12)] + termometre(False)


@ikon("ay")
def _ay():
    o = [Parca(hilal((116, 120, 94), (166, 84, 80)), "altin", parla="M44,110 Q48,80 66,60")]
    o.append(Parca(bulut(116, 232, 120), "beyaz"))
    return o


# ---- para ----------------------------------------------------------------------------------------------------------

@ikon("kar")
def _kar():
    o = []
    for x, y in ((32, 164), (98, 132), (164, 98)):
        o.append(Parca(dikdortgen(x, y, 50, 234 - y, 8), "mavi"))
    o.append(Cizgi("M32,126 L84,84 L126,108 L190,48", "yesil", 16))
    o.append(Parca(cokgen(ok_ucu(126, 108, 190, 48), 6), "yesil", golge=False))
    return o


@ikon("kar_eksi")
def _kar_eksi():
    o = []
    for x, y in ((32, 98), (98, 132), (164, 164)):
        o.append(Parca(dikdortgen(x, y, 50, 234 - y, 8), "mavi"))
    o.append(Cizgi("M32,40 L86,96 L126,76 L188,138", "kirmizi", 16))
    o.append(Parca(cokgen(ok_ucu(126, 76, 188, 138), 6), "kirmizi", golge=False))
    return o


BOYLAR = (32, 64, 128)   # 256 klasörün kökünde


def cikis_yolu(ad, boy=256):
    return os.path.join(CIKTI, f"ic_{ad}.png") if boy == 256 else os.path.join(CIKTI, str(boy), f"ic_{ad}.png")


def uret(adlar, onizleme):
    os.makedirs(CIKTI, exist_ok=True)
    for b in BOYLAR:
        os.makedirs(os.path.join(CIKTI, str(b)), exist_ok=True)
    gecici = tempfile.mkdtemp()
    for ad in adlar:
        s = svg(IKONLAR[ad]())
        sv = os.path.join(gecici, ad + ".svg")
        with open(sv, "w", encoding="utf-8") as f:
            f.write(s)
        for b in (256,) + BOYLAR:
            subprocess.run(["rsvg-convert", "-w", str(b), "-h", str(b), sv, "-o", cikis_yolu(ad, b)], check=True)
    if onizleme:
        onizleme_sayfasi(adlar)


def onizleme_sayfasi(adlar, yol_=os.path.join(tempfile.gettempdir(), "ikon_onizleme.png")):
    from PIL import Image, ImageDraw
    boylar = (24, 40, 72)
    zeminler = ((255, 250, 240), (32, 35, 48))
    hucre = sum(boylar) + 16 * len(boylar) + 8
    satir = max(boylar) + 20
    w = hucre * len(zeminler)
    h = satir * len(adlar) + 8
    im = Image.new("RGB", (w, h), (0, 0, 0))
    d = ImageDraw.Draw(im)
    for zi, z in enumerate(zeminler):
        d.rectangle([zi * hucre, 0, (zi + 1) * hucre, h], fill=z)
    for i, ad in enumerate(adlar):
        a = Image.open(cikis_yolu(ad)).convert("RGBA")
        for zi in range(len(zeminler)):
            x = zi * hucre + 8
            for b in boylar:
                k = a.resize((b, b), Image.LANCZOS)
                im.paste(k, (x, i * satir + 8 + (max(boylar) - b) // 2), k)
                x += b + 16
    im.save(yol_)
    print("önizleme:", yol_)


if __name__ == "__main__":
    arg = [a for a in sys.argv[1:] if not a.startswith("--")]
    adlar = arg if arg else list(IKONLAR)
    uret(adlar, "--onizleme" in sys.argv)
