#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kurye Tycoon · arayüz ikonları, kalın konturlu çizim stili (u312; ikinci kalite turu: boya göre ayrıntı ve çerçeveye oturtma).

Her ikon 256 birimlik bir çizim uzayında koddan çizilir, rsvg-convert ile PNG'ye çevrilir:
  Resources/UI/Ikonlar/Kontur/ic_<ad>.png             (256; adlar Hud3D'deki 3B ikonlarla aynı, oyun ikisinden birini kullanır)
  Resources/UI/Ikonlar/Kontur/<32|64|128>/ic_<ad>.png   (aynı ikon doğrudan o boyda)
Resources/UI altındaki dokular mipmap'siz içe aktarılır (Editor/ArayuzDokuAyari.cs): 256'lık doku 30–50 piksele inince
konturlar kırılıyor ("piksel piksel"). Oyun ikonun ekrandaki boyuna en yakın (≥) sürümü seçer (U.ArayuzIkonu / U.IkonSec):
32'lik sürüm 16–27, 64'lük 28–55, 128'lik 56–111 pikselde görünür.

Stil kuralları (bütün ikonlar aynı kurallarla, elle tek tek boyanmaz):
  * Kontur: koyu mürekkep (#2B1D3A, arayüzün yazı rengi), yuvarlak köşe / uç. Kalınlık sürüme göre (AYAR): büyükte 13 birim,
    64'lükte 16, 32'likte 19; ekranda her boyda ~1,5–4 piksel kalır (küçük ikonda görece kalın kontur: profesyonel setlerdeki gibi).
  * Ayrıntı düzeyi: küçük sürümde ince ayrıntı çizilmez (kucuk() / orta() ile dallanır): 32'likte yalnız ana şekil ve bir iki
    iri ayrıntı; pencere ızgarası, yazı çizgisi, parlama gibi şeyler 64 ve üstünde.
  * Dolgu: paletten düz renk; her parçanın sağ altında aynı rengin koyusu (ışık sol üstten), geçiş yok.
  * Parlama: büyük parçalarda sol üstte tek kısa beyaz çizgi (64 ve üstü).
  * Dış kenar: bütün ikonun çevresinde ince açık çerçeve (koyu panelde de silüet okunsun).
  * Boy ve yer: ikon çizildikten sonra ölçülüp çerçeveye oturtulur (yerlestir): dolu alanın karekökü ("kütle") ⌀236'lık bir
    dairenin kütlesini, en büyük kenar 236 birimi geçmez; sınır kutusu ortalanır. Böylece dolu kare bir ikon (takvim) ile
    seyrek bir ikon (yıldız, şimşek) aynı görsel ağırlıkta durur ve hiçbir ikon tuvalden taşmaz. Kontur kalınlıkları bu
    ölçeklemeden etkilenmez (ölçeğe bölünür). Aynı aileden ikonlar (hava bulutları) aynı ölçeği paylaşır.

Kullanım (repo kökünden; rsvg-convert ve Pillow gerekir):
  python3 Tools/Arayuz/ikon_cizim.py              # bütün ikonları (dört boy) üretir
  python3 Tools/Arayuz/ikon_cizim.py --onizleme   # ayrıca /tmp/ikon_onizleme.png (açık ve koyu zeminde 24 / 40 / 72 px)
  python3 Tools/Arayuz/ikon_cizim.py kasa ekip    # yalnız bu ikonlar
  python3 Tools/Arayuz/ikon_cizim.py --olcu       # üretmeden ölçü tablosu (ölçek, sınır kutusu, kütle)
"""
import io
import math
import os
import subprocess
import sys
import tempfile

KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CIKTI = os.path.join(KOK, "Resources", "UI", "Ikonlar", "Kontur")

MUREKKEP = "#2B1D3A"
DIS_KENAR = "#FFF8EC"

# Sürüm (çıktı boyu) → çizgi ayarları, 256 birimlik çizim uzayında:
#   kontur: mürekkep kontur kalınlığı · dis: konturun dışındaki açık çerçevenin payı · golge: gölge kayması
#   parla: parlama çizgisi (0 = çizilmez) · cizgi: Cizgi'nin renkli çekirdeğinin çarpanı · ckontur: Cizgi konturunun çarpanı
AYAR = {
    256: dict(kontur=13, dis=12, golge=13, parla=10, cizgi=1.0, ckontur=1.0),
    128: dict(kontur=13, dis=12, golge=13, parla=10, cizgi=1.0, ckontur=1.0),
    64: dict(kontur=16, dis=12, golge=14, parla=11, cizgi=1.12, ckontur=0.9),
    32: dict(kontur=19, dis=14, golge=16, parla=0, cizgi=1.3, ckontur=0.72),
}
BOYLAR = (32, 64, 128)   # 256 klasörün kökünde
BOY = 256                # o an çizilen sürüm (ikon işlevleri kucuk() / orta() ile okur)

HEDEF_KUTLE = 208.0      # dolu alanın karekökü: ⌀236 dairenin kütlesi (π/4·236² ≈ 209²)
HEDEF_BOY = 236.0        # sınır kutusunun en büyük kenarı (dış çerçeve dahil)


def kucuk():
    """32'lik sürüm (ekranda 16–27 piksel): yalnız ana şekil."""
    return BOY <= 32


def orta():
    """64'lük ve altı (ekranda 55 piksele kadar): ince ayrıntı yok."""
    return BOY <= 64


def K():
    return AYAR[BOY]["kontur"]


def F():
    """Mürekkep çizgilerinin kalınlık çarpanı (kontur 13 birimken 1)."""
    return AYAR[BOY]["kontur"] / 13.0


# (ana, gölge) çiftleri
P = {
    "kirmizi": ("#F25C54", "#C83F39"),
    "turuncu": ("#FF9F43", "#DE7A22"),
    "sari": ("#FFD447", "#EBA92A"),
    "altin": ("#FFC53D", "#DE961C"),
    "yesil": ("#5CC97A", "#379C57"),
    "yesil_koyu": ("#379C57", "#2B7E45"),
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

    def __init__(self, el, renk, golge=True, parla=None, kontur=True, dis=True, ince=False):
        self.el = el
        self.renk = renk
        self.golge = golge
        self.parla = parla      # parlama çizgisinin yolu (path d) ya da None
        self.kontur = kontur
        self.dis = dis
        self.ince = ince        # iç ayrıntı: kontur 0,77 kat


class Cizgi:
    """Dolgusuz kalın çizgi (ör. ışın, sap, bağ): mürekkep kontur + içinde renkli çizgi. kontur=False: yalnız renkli çizgi."""

    def __init__(self, d, renk, kalinlik=20, dis=True, kontur=True):
        self.d = d
        self.renk = renk
        self.kalinlik = kalinlik
        self.dis = dis and kontur
        self.kontur = kontur


class Mürekkep:
    """Doğrudan mürekkep renginde çizim (yüz ifadesi, saat kolları, yazı çizgileri): kontur ve gölge yok."""

    def __init__(self, el, dolu=True, kalinlik=13):
        self.el = el
        self.dolu = dolu
        self.kalinlik = kalinlik   # 13 birimlik konturda kalınlık; küçük sürümde F() ile kalınlaşır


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
        orta_ = ta + (acikl / 2 if yon else -acikl / 2)
        m = (x + r * math.cos(orta_), y + r * math.sin(orta_))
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


def isinlar(cx, cy, r_ic, r_dis, en=None, n=8, aci0=0):
    """Güneş ışınları (yuvarlak uçlu çubuklar). en verilmezse kontura göre: turuncu çekirdek her sürümde ~10 birim kalır."""
    if en is None:
        en = K() + (14 if BOY == 64 else 10)
    return [Parca(dikdortgen(cx - en / 2, cy - r_dis, en, r_dis - r_ic, en / 2, aci=aci0 + i * 360 / n, merkez=(cx, cy)), "turuncu", golge=False)
            for i in range(n)]


def gunes(cx, cy, r, isin_ic, isin_dis, parla=None, golge=False):
    """Güneş: sarı daire ve sekiz ışın. 32'likte ışınlar kontursuz düz turuncu çubuk (konturlu çubuklar o boyda siyah boncuk
    gibi kalıyor)."""
    if kucuk():
        d = " ".join(f"M{cx + (r + 22) * math.cos(a):.1f},{cy + (r + 22) * math.sin(a):.1f} "
                     f"L{cx + (isin_dis - 6) * math.cos(a):.1f},{cy + (isin_dis - 6) * math.sin(a):.1f}"
                     for a in (math.radians(i * 45) for i in range(8)))
        o = [Cizgi(d, "turuncu", 17, kontur=False)]
    else:
        o = isinlar(cx, cy, isin_ic, isin_dis)
    o.append(Parca(daire(cx, cy, r), "sari", golge=golge, parla=parla))
    return o


def kar_tanesi(cx, cy, r, kalinlik=9, renk="gok"):
    d = " ".join(f"M{cx - r * math.cos(math.radians(a)):.1f},{cy - r * math.sin(math.radians(a)):.1f} "
                 f"L{cx + r * math.cos(math.radians(a)):.1f},{cy + r * math.sin(math.radians(a)):.1f}" for a in (90, 30, -30))
    return Cizgi(d, renk, kalinlik)


def yildiz_noktalari(cx, cy, r1, r2, n=5, aci=-90):
    pts = []
    for i in range(n * 2):
        r = r1 if i % 2 == 0 else r2
        a = math.radians(aci + i * 180 / n)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


# ---------------------------------------------------------------------------------------------------------------- SVG

def svg(ogeler, s=1.0, tx=0.0, ty=0.0, olcum=False):
    """Öğeleri 256 birimlik SVG'ye çevirir. (s, tx, ty): çerçeveye oturtma dönüşümü; çizgi kalınlıkları s'e bölünür
    (ekranda sabit kalır). olcum: tuvalden taşan kısım da görünsün diye geniş görüş kutusu (ölçmek için)."""
    a = AYAR[BOY]
    tanim = []
    dis = []
    govde = []

    def w(v):
        return f"{v / s:.2f}"

    for i, o in enumerate(ogeler):
        if isinstance(o, Parca):
            ana, golge = P[o.renk]
            kont = a["kontur"] * (0.77 if o.ince else 1.0)
            if o.dis:
                dis.append(f'<g fill="{DIS_KENAR}" stroke="{DIS_KENAR}" stroke-width="{w(kont + a["dis"])}" stroke-linejoin="round" stroke-linecap="round">{o.el}</g>')
            if o.golge:
                g = a["golge"] / s
                tanim.append(f'<clipPath id="k{i}">{o.el}</clipPath>')
                govde.append(f'<g clip-path="url(#k{i})"><g fill="{golge}">{o.el}</g>'
                             f'<g fill="{ana}" transform="translate({-g:.2f},{-g:.2f})">{o.el}</g></g>')
            else:
                govde.append(f'<g fill="{ana}">{o.el}</g>')
            if o.parla and a["parla"] > 0:
                govde.append(f'<path d="{o.parla}" fill="none" stroke="#FFFFFF" stroke-opacity="0.85" stroke-width="{w(a["parla"])}" stroke-linecap="round"/>')
            if o.kontur:
                govde.append(f'<g fill="none" stroke="{MUREKKEP}" stroke-width="{w(kont)}" stroke-linejoin="round" stroke-linecap="round">{o.el}</g>')
        elif isinstance(o, Cizgi):
            ana, _ = P[o.renk]
            cek = o.kalinlik * a["cizgi"]
            kont = a["kontur"] * a["ckontur"]
            if o.kontur:
                if o.dis:
                    dis.append(f'<path d="{o.d}" fill="none" stroke="{DIS_KENAR}" stroke-width="{w(cek + kont * 2 + a["dis"])}" stroke-linecap="round" stroke-linejoin="round"/>')
                govde.append(f'<path d="{o.d}" fill="none" stroke="{MUREKKEP}" stroke-width="{w(cek + kont * 2)}" stroke-linecap="round" stroke-linejoin="round"/>')
            govde.append(f'<path d="{o.d}" fill="none" stroke="{ana}" stroke-width="{w(cek)}" stroke-linecap="round" stroke-linejoin="round"/>')
        elif isinstance(o, Mürekkep):
            if o.dolu:
                govde.append(f'<g fill="{MUREKKEP}">{o.el}</g>')
            else:
                govde.append(f'<g fill="none" stroke="{MUREKKEP}" stroke-width="{w(o.kalinlik * F())}" stroke-linecap="round" stroke-linejoin="round">{o.el}</g>')
    kutu = f"{-PAY} {-PAY} {256 + 2 * PAY} {256 + 2 * PAY}" if olcum else "0 0 256 256"
    boy = 256 + 2 * PAY if olcum else 256
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{boy}" height="{boy}" viewBox="{kutu}">'
            f'<defs>{"".join(tanim)}</defs><g transform="translate({tx:.2f},{ty:.2f}) scale({s:.4f})">{"".join(dis)}{"".join(govde)}</g></svg>')


# ---------------------------------------------------------------------------------------------------------------- çerçeveye oturtma

PAY = 64   # ölçüm tuvalinin her yandaki payı


def _png(metin, boy):
    """SVG metnini verilen boyda PNG baytlarına çevirir."""
    with tempfile.NamedTemporaryFile("w", suffix=".svg", delete=False, encoding="utf-8") as f:
        f.write(metin)
        yol_ = f.name
    try:
        return subprocess.run(["rsvg-convert", "-w", str(boy), "-h", str(boy), yol_], check=True, capture_output=True).stdout
    finally:
        os.unlink(yol_)


def _olc(ogeler, s, tx, ty):
    """Silüetin (alfa > yarı) sınır kutusu ve alanı, 256 birimlik uzayda: (x0, y0, x1, y1, alan)."""
    from PIL import Image
    boy = 256 + 2 * PAY
    im = Image.open(io.BytesIO(_png(svg(ogeler, s, tx, ty, olcum=True), boy))).convert("RGBA")
    alfa = im.getchannel("A").point(lambda v: 255 if v > 127 else 0)
    kutu = alfa.getbbox()
    if kutu is None:
        raise ValueError("boş ikon")
    alan = alfa.histogram()[255]
    return kutu[0] - PAY, kutu[1] - PAY, kutu[2] - PAY, kutu[3] - PAY, float(alan)


def _ortala(ogeler, s, tx, ty, kay, tur=2):
    for _ in range(tur):
        x0, y0, x1, y1, _a = _olc(ogeler, s, tx, ty)
        tx += 128 + kay[0] - (x0 + x1) / 2
        ty += 128 + kay[1] - (y0 + y1) / 2
    return tx, ty


def yerlestir(ogeler, kutle=1.0, boy=1.0, kay=(0, 0), sabit_olcek=None):
    """İkonu çerçeveye oturtan dönüşümü bulur: (s, tx, ty). kutle / boy: hedef kütle ve en büyük kenar çarpanı."""
    s, tx, ty = (sabit_olcek or 1.0), 0.0, 0.0
    if sabit_olcek is None:
        for _ in range(4):
            x0, y0, x1, y1, alan = _olc(ogeler, s, tx, ty)
            k = min(HEDEF_KUTLE * kutle / math.sqrt(alan), HEDEF_BOY * boy / max(x1 - x0, y1 - y0))
            gx, gy = ((x0 + x1) / 2 - tx) / s, ((y0 + y1) / 2 - ty) / s
            s = max(0.6, min(1.6, s * k))
            tx, ty = 128 - s * gx, 128 - s * gy
    tx, ty = _ortala(ogeler, s, tx, ty, kay)
    return s, tx, ty


# ---------------------------------------------------------------------------------------------------------------- ikonlar

IKONLAR = {}
SECENEK = {}


def ikon(ad, kutle=1.0, boy=1.0, kay=(0, 0), aile=None):
    """ad: dosya adı (ic_<ad>.png). kutle / boy: hedef kütle / en büyük kenar çarpanı. kay: ortalamadan sonra kayma (birim).
    aile: aynı ölçeği paylaşan ikonlar (en küçük ölçek hepsine uygulanır)."""
    def kaydet(f):
        IKONLAR[ad] = f
        SECENEK[ad] = dict(kutle=kutle, boy=boy, kay=kay, aile=aile)
        return f
    return kaydet


def tekerlek(o, x, y, r=32, gobek=12):
    """Lastik (koyu) ve jant (gri nokta)."""
    o.append(Parca(daire(x, y, r), "koyu", golge=False))
    o.append(Parca(daire(x, y, gobek), "gri", golge=False, kontur=False, dis=False))


# ---- menü tepsisi ve üst çubuk --------------------------------------------------------------------------------------

@ikon("kasa")
def _kasa():
    o = []
    if kucuk():
        # banknot ve önünde iki madeni para
        o.append(Parca(dikdortgen(22, 44, 184, 118, 20, aci=-10), "yesil"))
        o.append(Parca(daire(92, 92, 24), "yesil_koyu", golge=False, kontur=False, dis=False))
        o.append(Parca(elips(150, 208, 78, 30), "altin"))
        o.append(Parca(elips(150, 168, 78, 30), "altin"))
        return o
    # arkada eğik banknot, önde iki sütun madeni para (sol üç, sağ iki)
    o.append(Parca(dikdortgen(28, 70, 168, 100, 16, aci=-10), "yesil", parla="M54,96 L104,88"))
    o.append(Parca(elips(112, 118, 26, 26), "yesil", golge=False, ince=True))
    o.append(Mürekkep(yol("M112,104 L112,132"), dolu=False, kalinlik=10))
    for y in (214, 190, 166):
        o.append(Parca(elips(92, y, 56, 20), "altin", parla="M58,%d L86,%d" % (y - 6, y - 9) if y == 166 else None))
    for y in (214, 190):
        o.append(Parca(elips(184, y, 48, 18), "altin", parla="M156,%d L178,%d" % (y - 6, y - 8) if y == 190 else None))
    return o


@ikon("ekip")
def _ekip():
    # yaka kartı: mavi kart, üstte klips, içinde fotoğraf
    o = []
    o.append(Parca(dikdortgen(52, 52, 152, 184, 24), "mavi", parla="M74,92 L74,128"))
    o.append(Parca(dikdortgen(98, 22, 60, 46, 14), "gri"))
    if kucuk():
        o.append(Parca(dikdortgen(74, 90, 108, 116, 16), "beyaz", golge=False))
        o.append(Parca(daire(128, 128, 22), "turuncu", golge=False, kontur=False, dis=False))
        o.append(Parca(yol("M94,196 Q94,160 128,160 Q162,160 162,196 Z"), "turuncu", golge=False, kontur=False, dis=False))
        return o
    o.append(Parca(dikdortgen(74, 86, 108, 86, 14), "beyaz", golge=False))
    o.append(Parca(daire(128, 116, 20), "turuncu", ince=True))
    o.append(Parca(yol("M92,172 Q92,140 128,140 Q164,140 164,172 Z"), "turuncu", ince=True))
    o.append(Parca(dikdortgen(80, 190, 96, 14, 7), "beyaz", golge=False, ince=True))
    return o


@ikon("isletme")
def _isletme():
    o = []
    o.append(Parca(dikdortgen(40, 104, 176, 124, 10), "krem", parla="M60,126 L60,150"))
    if kucuk():
        o.append(Parca(dikdortgen(138, 152, 54, 76, 8), "kahve", golge=False))
        o.append(Parca(dikdortgen(62, 152, 54, 44, 8), "gok", golge=False))
    else:
        o.append(Parca(dikdortgen(150, 146, 46, 82, 8), "kahve"))
        o.append(Parca(dikdortgen(60, 146, 70, 52, 8), "gok", parla="M74,160 L92,160"))
    # tente: kırmızı / beyaz dilimler, alt kenarı yuvarlak fistolu; üstte tabela çubuğu
    if kucuk():
        # küçükte düz kenarlı üç şerit (fisto bu boyda yüz gibi okunuyordu)
        o.append(Parca(dikdortgen(24, 40, 208, 78, 12), "kirmizi", golge=False))
        o.append(Parca(dikdortgen(94, 62, 68, 50, 0), "beyaz", golge=False, kontur=False, dis=False))
        return o
    w = 200 / 5
    for k in range(5):
        x = 28 + k * w
        o.append(Parca(yol(f"M{x:.1f},56 L{x + w:.1f},56 L{x + w:.1f},100 A{w / 2:.1f},{w / 2:.1f} 0 0 1 {x:.1f},100 Z"),
                       "kirmizi" if k % 2 == 0 else "beyaz", golge=False))
    o.append(Parca(dikdortgen(20, 32, 216, 32, 12), "kirmizi", parla="M40,44 L84,44"))
    return o


@ikon("hedefler")
def _hedefler():
    # hedef tahtası (halkalar düz renk: konturları küçükte birbirine karışıyordu) ve saplanmış ok
    o = []
    if kucuk():
        o.append(Parca(daire(116, 140, 96), "kirmizi"))
        o.append(Parca(daire(116, 140, 60), "beyaz", golge=False, kontur=False, dis=False))
        o.append(Parca(daire(116, 140, 27), "kirmizi", golge=False, kontur=False, dis=False))
        o.append(Cizgi("M124,132 L204,52", "kahve", 13))
        o.append(Parca(cokgen([(188, 20), (238, 16), (234, 66), (210, 72), (182, 44)], 8), "turuncu", golge=False))
        return o
    o.append(Parca(daire(116, 140, 96), "beyaz"))
    o.append(Parca(daire(116, 140, 74), "kirmizi", golge=False, kontur=False, dis=False))
    o.append(Parca(daire(116, 140, 49), "beyaz", golge=False, kontur=False, dis=False))
    o.append(Parca(daire(116, 140, 24), "kirmizi", golge=False, kontur=False, dis=False))
    o.append(Cizgi("M122,134 L206,50", "kahve", 12))
    o.append(Parca(cokgen([(196, 28), (232, 24), (228, 60), (210, 64), (192, 46)], 6), "turuncu", golge=False))
    return o


@ikon("ayarlar")
def _ayarlar():
    n = 6 if kucuk() else 8
    r_dis, r_ic = (110, 72) if kucuk() else (104, 78)
    pts = []
    for i in range(n * 4):
        a = math.radians(i * 360 / (n * 4) - 90 + 360 / (n * 8))
        r = r_dis if (i % 4) in (0, 1) else r_ic
        pts.append((128 + r * math.cos(a), 128 + r * math.sin(a)))
    o = [Parca(cokgen(pts, 8), "gri", parla="M70,96 Q82,74 104,64")]
    o.append(Parca(daire(128, 128, 28 if kucuk() else 34), "koyu", golge=False))
    return o


@ikon("siparisler")
def _siparisler():
    o = []
    if kucuk():
        # yalnız servis zili (kubbe, topuz, tepsi)
        o.append(Parca(daire(128, 76, 20), "altin", golge=False))
        o.append(Parca(yol("M34,198 Q34,90 128,90 Q222,90 222,198 Z"), "kirmizi"))
        o.append(Parca(dikdortgen(16, 188, 224, 38, 16), "gri"))
        return o
    # fiş ve önde servis zili
    fis = "M58,26 L170,26 Q180,26 180,36 L180,150 L58,150 L58,36 Q58,26 68,26 Z"
    o.append(Parca(yol(fis), "beyaz", parla="M78,50 L78,80"))
    o.append(Mürekkep(yol("M84,64 L154,64 M84,94 L154,94" if orta() else "M84,62 L154,62 M84,90 L154,90 M84,118 L130,118"), dolu=False, kalinlik=10))
    o.append(Parca(yol("M44,206 Q44,132 128,132 Q212,132 212,206 Z"), "kirmizi", parla="M76,176 Q84,152 108,146"))
    o.append(Parca(daire(128, 124, 14), "altin", golge=False))
    o.append(Parca(dikdortgen(28, 200, 200, 26, 12), "gri"))
    return o


@ikon("fatura")
def _fatura():
    o = []
    kagit = "M54,22 L158,22 L202,66 L202,224 Q202,234 192,234 L64,234 Q54,234 54,224 Z"
    o.append(Parca(yol(kagit), "beyaz", parla="M74,46 L74,82"))
    o.append(Parca(yol("M158,22 L158,58 Q158,66 166,66 L202,66 Z"), "gri", golge=False))
    if kucuk():
        o.append(Mürekkep(yol("M88,108 L148,108 M88,150 L116,150"), dolu=False, kalinlik=11))
        o.append(Parca(daire(176, 192, 44), "kirmizi", golge=False))
        return o
    o.append(Mürekkep(yol("M82,96 L172,96 M82,124 L172,124 M82,152 L140,152"), dolu=False, kalinlik=10))
    o.append(Parca(daire(178, 196, 38), "kirmizi", golge=False))
    o.append(Parca(dikdortgen(171, 173, 14, 28, 7), "beyaz", golge=False, kontur=False, dis=False))
    o.append(Parca(daire(178, 214, 8), "beyaz", golge=False, kontur=False, dis=False))
    return o


@ikon("sirket")
def _sirket():
    # ofis kulesi ve önünde yükselen ok
    o = []
    o.append(Parca(dikdortgen(40, 36, 116, 200, 12), "mavi", parla="M60,58 L60,98"))
    if kucuk():
        for r in range(2):
            for c in range(2):
                o.append(Parca(dikdortgen(64 + c * 40, 64 + r * 46, 28, 30, 5), "gok", golge=False, kontur=False, dis=False))
        o.append(Cizgi("M104,216 L196,132", "yesil", 16))
        o.append(Parca(cokgen(ok_ucu(104, 216, 200, 128, 66, 70), 8), "yesil", golge=False))
        return o
    for r in range(3 if orta() else 4):
        for c in range(2):
            o.append(Parca(dikdortgen(62 + c * 42, 60 + r * (44 if orta() else 36), 30, 28 if orta() else 22, 5), "gok", golge=False, kontur=False, dis=False))
    o.append(Cizgi("M96,216 L142,170 L174,194 L214,130", "yesil", 16))
    o.append(Parca(cokgen(ok_ucu(174, 194, 214, 130, 54, 54), 8), "yesil", golge=False))
    return o


@ikon("mesaj")
def _mesaj():
    o = [Parca(dikdortgen(22, 52, 212, 156, 20), "krem", parla="M42,74 L42,104")]
    o.append(Mürekkep(yol("M30,62 L128,140 L226,62"), dolu=False, kalinlik=12))
    o.append(Parca(daire(128, 140, 30 if kucuk() else 26), "kirmizi", golge=False))
    return o


@ikon("itibar")
def _itibar():
    return [Parca(cokgen(yildiz_noktalari(128, 136, 112, 54), 12), "altin", parla="M100,96 L116,72")]


@ikon("itibar_bos")
def _itibar_bos():
    return [Parca(cokgen(yildiz_noktalari(128, 136, 112, 54), 12), "gri")]


@ikon("dikkat")
def _dikkat():
    # zil ve kırmızı bildirim noktası
    o = []
    o.append(Parca(daire(128, 206, 24), "turuncu", golge=False))
    o.append(Parca(daire(128, 30, 14 if not kucuk() else 16), "altin", golge=False))
    o.append(Parca(yol("M128,36 Q188,36 192,108 L196,164 Q198,180 216,188 L216,204 L40,204 L40,188 Q58,180 60,164 "
                       "L64,108 Q68,36 128,36 Z"), "altin", parla="M88,92 Q92,68 112,58"))
    o.append(Parca(daire(196, 70, 36 if kucuk() else 30), "kirmizi"))
    return o


def takvim_govde(izgara):
    o = [Parca(dikdortgen(26, 42, 204, 192, 20), "beyaz", parla="M46,118 L46,150")]
    o.append(Parca(yol("M26,62 Q26,42 46,42 L210,42 Q230,42 230,62 L230,102 L26,102 Z"), "kirmizi", parla="M46,60 L92,60"))
    if izgara:
        if kucuk():
            # dört iri gün kutusu (biri işaretli)
            for r in range(2):
                for c in range(2):
                    renk = "turuncu" if (r, c) == (1, 1) else "gri"
                    o.append(Parca(dikdortgen(58 + c * 76, 124 + r * 50, 64, 36, 8), renk, golge=False, kontur=False, dis=False))
        else:
            for r in range(3):
                for c in range(3):
                    renk = "turuncu" if (r, c) == (1, 1) else "gri"
                    o.append(Parca(dikdortgen(56 + c * 52, 120 + r * 36, 40, 26, 6), renk, golge=False, kontur=False, dis=False))
    for x in (70, 168):
        o.append(Parca(dikdortgen(x - (2 if kucuk() else 0), 20, 24 if kucuk() else 20, 46, 10), "gri", golge=False))
    return o


@ikon("takvim")
def _takvim():
    return takvim_govde(True)


@ikon("takvim_sayfa")
def _takvim_sayfa():
    # numarasız sayfa: ayın günü üstüne yazıyla konur (HudV2.uss .v2d-takvim-gun: kutunun %37–96'sı)
    return takvim_govde(False)


@ikon("kar", aile="kar")
def _kar():
    o = []
    if kucuk():
        # üç sütun ve üstünde yükselen ok
        for x, y in ((30, 176), (98, 150), (166, 124)):
            o.append(Parca(dikdortgen(x, y, 54, 234 - y, 8), "mavi"))
        o.append(Cizgi("M40,118 L168,54", "yesil", 15))
        o.append(Parca(cokgen(ok_ucu(40, 118, 176, 50, 66, 70), 8), "yesil", golge=False))
        return o
    for x, y in ((32, 164), (98, 132), (164, 98)):
        o.append(Parca(dikdortgen(x, y, 50, 234 - y, 8), "mavi"))
    o.append(Cizgi("M32,126 L84,84 L126,108 L190,48", "yesil", 16))
    o.append(Parca(cokgen(ok_ucu(126, 108, 190, 48), 6), "yesil", golge=False))
    return o


@ikon("kar_eksi", aile="kar")
def _kar_eksi():
    o = []
    if kucuk():
        for x, y in ((30, 124), (98, 150), (166, 176)):
            o.append(Parca(dikdortgen(x, y, 54, 234 - y, 8), "mavi"))
        o.append(Cizgi("M40,40 L168,104", "kirmizi", 15))
        o.append(Parca(cokgen(ok_ucu(40, 40, 176, 108, 66, 70), 8), "kirmizi", golge=False))
        return o
    for x, y in ((32, 98), (98, 132), (164, 164)):
        o.append(Parca(dikdortgen(x, y, 50, 234 - y, 8), "mavi"))
    o.append(Cizgi("M32,40 L86,96 L126,76 L188,138", "kirmizi", 16))
    o.append(Parca(cokgen(ok_ucu(126, 76, 188, 138), 6), "kirmizi", golge=False))
    return o


# ---- araçlar --------------------------------------------------------------------------------------------------------

@ikon("kurye")
def _kurye():
    # kurye motoru (mavi, basamaklı) ve arkasında turuncu sipariş kutusu
    o = []
    k = kucuk()
    if k:
        # küçükte: kutu dar, gövde yüksek (kutu gövdeyi kapatmasın; kutu ile kolon arasındaki boşluk "motor" dedirtir)
        o.append(Parca(cokgen([(160, 58), (188, 58), (214, 168), (180, 182)], 8), "mavi", golge=False))
        o.append(Parca(dikdortgen(134, 40, 70, 24, 10), "koyu", golge=False))
        o.append(Parca(yol("M30,186 Q30,134 80,134 L126,134 Q146,134 152,156 L200,156 Q212,156 212,170 Q212,190 200,190 "
                           "L42,190 Q30,190 30,186 Z"), "mavi"))
        tekerlek(o, 68, 200, 34, 13)
        tekerlek(o, 196, 200, 34, 13)
        o.append(Parca(dikdortgen(22, 44, 86, 84, 12), "turuncu"))
        return o
    o.append(Parca(cokgen([(158, 62), (184, 62), (210, 170), (178, 180)], 8), "mavi", golge=False))     # ön kalkan
    o.append(Parca(dikdortgen(134, 46, 64, 18, 9), "koyu", golge=False))                                 # gidon
    o.append(Parca(yol("M38,180 Q38,146 78,146 L128,146 Q144,146 150,160 L196,160 Q208,160 208,172 Q208,186 196,186 "
                       "L48,186 Q38,186 38,180 Z"), "mavi", parla="M60,158 L104,158"))
    o.append(Parca(dikdortgen(104, 130, 42, 16, 8), "koyu", golge=False, ince=True))                     # sele
    tekerlek(o, 70, 198, 32, 12)
    tekerlek(o, 192, 198, 32, 12)
    o.append(Parca(dikdortgen(28, 62, 88, 80, 12), "turuncu", parla="M44,80 L44,104"))
    o.append(Mürekkep(dikdortgen(62, 62, 20, 26, 4)))
    return o


@ikon("motor")
def _motor():
    # motosiklet: kırmızı depo, altında motor bloğu, öne eğik çatal; arkasında sipariş kutusu
    o = []
    k = kucuk()
    if k:
        o.append(Cizgi("M198,198 L174,86", "gri", 11))
        o.append(Parca(dikdortgen(140, 58, 64, 24, 10), "koyu", golge=False))
        o.append(Parca(yol("M70,180 Q62,146 92,132 L108,130 Q118,98 148,98 Q174,98 182,126 L194,170 Q196,186 182,186 "
                           "L84,186 Q72,186 70,180 Z"), "kirmizi"))
        tekerlek(o, 62, 198, 36, 13)
        tekerlek(o, 198, 198, 36, 13)
        o.append(Parca(dikdortgen(10, 44, 76, 72, 12), "turuncu"))
        return o
    o.append(Cizgi("M196,196 L170,86", "gri", 12))                                               # ön çatal
    o.append(Parca(dikdortgen(140, 66, 58, 18, 9), "koyu", golge=False))                         # gidon
    o.append(Parca(dikdortgen(98, 150, 70, 42, 14), "gri"))                                      # motor bloğu
    o.append(Parca(yol("M70,152 Q66,132 90,130 L110,130 Q118,102 146,102 Q168,102 176,124 L186,150 Q188,162 176,162 "
                       "L82,162 Q72,162 70,152 Z"), "kirmizi", parla="M128,118 L150,114"))         # depo ve gövde
    o.append(Parca(dikdortgen(60, 114, 58, 20, 10), "koyu", golge=False, ince=True))             # sele
    o.append(Parca(daire(188, 106, 13), "sari", golge=False, ince=True))                         # far
    tekerlek(o, 64, 196, 34, 13)
    tekerlek(o, 196, 196, 34, 13)
    o.append(Parca(dikdortgen(18, 50, 74, 66, 10), "turuncu", parla="M32,66 L32,88"))
    o.append(Mürekkep(dikdortgen(46, 50, 18, 22, 4)))
    return o


@ikon("ag_araba")
def _araba():
    o = []
    k = kucuk()
    o.append(Parca(cokgen([(70, 62), (166, 62), (198, 124), (38, 124)], 16), "kirmizi"))         # kabin
    if k:
        o.append(Parca(cokgen([(82, 80), (158, 80), (178, 118), (62, 118)], 6), "gok", golge=False, kontur=False, dis=False))
    else:
        o.append(Parca(cokgen([(80, 80), (114, 80), (114, 118), (62, 118)], 6), "gok", golge=False, ince=True))
        o.append(Parca(cokgen([(128, 80), (158, 80), (178, 118), (128, 118)], 6), "gok", golge=False, ince=True))
    o.append(Parca(dikdortgen(20, 114, 216, 72, 24), "kirmizi", parla="M44,136 L92,136"))
    if not k:
        o.append(Parca(dikdortgen(204, 132, 22, 18, 7), "sari", golge=False, ince=True))
    for x in (74, 182):
        tekerlek(o, x, 190, 34 if k else 32, 13 if k else 12)
    return o


@ikon("ag_bisiklet")
def _bisiklet():
    # bisiklet: beyaz tekerlek (kontur lastik), mavi şasi, arkada sipariş kutusu
    o = []
    k = kucuk()
    if k:
        # küçükte: iki tekerlek, kontursuz mavi şasi, mürekkep sele ve gidon (kutu yok: bu boyda bisikleti kapatıyordu)
        for x in (58, 198):
            o.append(Parca(daire(x, 172, 48), "beyaz", golge=False))
        o.append(Mürekkep(yol("M102,96 L96,70 M166,96 L158,58 L190,54"), dolu=False, kalinlik=10))
        o.append(Cizgi("M58,172 L102,96 L166,96 L198,172 M102,96 L130,172 L166,96 M58,172 L130,172", "mavi", 12, kontur=False))
        o.append(Mürekkep(dikdortgen(70, 52, 56, 24, 12)))
        return o
    for x in (62, 194):
        o.append(Parca(daire(x, 176, 44), "beyaz", golge=False))
    # sele borusu ve gidon (mürekkep çizgi), sonra şasi
    o.append(Mürekkep(yol("M106,106 L98,76 M170,104 L162,64 L192,60"), dolu=False, kalinlik=13))
    o.append(Cizgi("M62,176 L106,106 L132,176 Z M106,106 L170,104 L132,176 M170,104 L194,176", "mavi", 10))
    o.append(Parca(dikdortgen(74, 62, 50, 20, 10), "koyu", golge=False, ince=True))                      # sele
    for x in (62, 194):
        o.append(Parca(daire(x, 176, 9), "gri", golge=False, ince=True))
    o.append(Parca(daire(132, 176, 11), "gri", golge=False, ince=True))
    o.append(Parca(dikdortgen(10, 86, 58, 46, 8), "turuncu", parla="M22,98 L22,114"))
    return o


@ikon("ag_scooter")
def _scooter():
    # elektrikli scooter: kalın basamak ve öne eğik direksiyon kolonu
    o = []
    k = kucuk()
    if k:
        o.append(Parca(cokgen([(158, 44), (192, 40), (220, 190), (186, 198)], 8), "camgobegi", golge=False))
        o.append(Parca(dikdortgen(132, 20, 86, 28, 12), "koyu", golge=False))
        o.append(Parca(dikdortgen(40, 158, 170, 40, 18), "camgobegi"))
        tekerlek(o, 62, 206, 32, 12)
        tekerlek(o, 202, 206, 32, 12)
        return o
    o.append(Parca(cokgen([(164, 44), (190, 40), (214, 190), (188, 196)], 8), "camgobegi", golge=False))   # kolon
    o.append(Parca(dikdortgen(136, 24, 78, 20, 10), "koyu", golge=False))                                 # gidon
    o.append(Parca(dikdortgen(44, 164, 162, 32, 16), "camgobegi", parla="M66,177 L112,177"))             # basamak
    tekerlek(o, 62, 206, 28, 11)
    tekerlek(o, 200, 206, 28, 11)
    return o


# ---- gelişim ağacı / genel -------------------------------------------------------------------------------------------

@ikon("ag_bayrak")
def _bayrak():
    o = []
    k = kucuk()
    o.append(Parca(dikdortgen(26, 208, 78, 28, 12), "gri"))                                               # taban
    o.append(Parca(dikdortgen(52 if k else 54, 40, 26 if k else 22, 180, 10), "gri", golge=False))       # direk
    o.append(Parca(yol("M76,44 Q114,26 150,46 Q186,66 226,48 L226,140 Q186,158 150,138 Q114,118 76,136 Z"), "kirmizi",
                   parla="M94,62 Q112,52 130,56"))
    if not k:
        o.append(Parca(cokgen(yildiz_noktalari(152, 92, 30, 13), 4), "beyaz", golge=False, ince=True))
    o.append(Parca(daire(65, 34, 19 if k else 17), "altin", golge=False))
    return o


@ikon("ag_ekipman")
def _ekipman():
    o = []
    k = kucuk()
    o.append(Cizgi("M88,94 L88,64 Q88,50 102,50 L154,50 Q168,50 168,64 L168,94", "gri", 14))
    o.append(Parca(dikdortgen(24, 88, 208, 140, 18), "kirmizi", parla="M46,112 L46,140"))
    o.append(Mürekkep(yol("M24,136 L232,136"), dolu=False, kalinlik=11))
    o.append(Parca(dikdortgen(104, 116, 48, 40, 8) if k else dikdortgen(108, 120, 40, 34, 8), "altin", golge=False, ince=not k))
    return o


@ikon("ag_gelisim")
def _gelisim():
    if kucuk():
        return [Parca(cokgen([(128, 20), (228, 124), (168, 124), (168, 236), (88, 236), (88, 124), (28, 124)], 12), "yesil")]
    o = [Parca(cokgen([(112, 22), (198, 112), (148, 112), (148, 234), (76, 234), (76, 112), (26, 112)], 12), "yesil",
               parla="M104,52 L66,92")]
    o.append(Parca(cokgen(yildiz_noktalari(198, 62, 40, 18), 6), "altin"))
    return o


def yuz(agiz):
    k = kucuk()
    o = [Parca(daire(128, 128, 106), "sari", parla="M66,92 Q78,64 106,52")]
    if agiz == "uzgun" and not k:
        o.append(Mürekkep(yol("M68,86 L104,72 M188,86 L152,72"), dolu=False, kalinlik=11))
    rx, ry = (15, 21) if k else (12, 18)
    gx, gy = (36, 110) if k else (34, 112)
    o.append(Mürekkep(elips(128 - gx, gy, rx, ry)))
    o.append(Mürekkep(elips(128 + gx, gy, rx, ry)))
    if agiz == "gulen":
        if not k:
            o.append(Parca(elips(64, 150, 18, 11), "pembe", golge=False, kontur=False, dis=False))
            o.append(Parca(elips(192, 150, 18, 11), "pembe", golge=False, kontur=False, dis=False))
        o.append(Mürekkep(yol("M80,150 Q128,202 176,150"), dolu=False, kalinlik=14))
    elif agiz == "notr":
        o.append(Mürekkep(yol("M90,168 L166,168"), dolu=False, kalinlik=14))
    else:
        o.append(Mürekkep(yol("M86,184 Q128,146 170,184"), dolu=False, kalinlik=14))
        o.append(Parca(damla(68, 170, 18 if k else 14), "gok", golge=False, ince=True, dis=False))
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
    k = kucuk()
    o.append(Parca(yol("M24,234 Q24,140 100,140 Q176,140 176,234 Z"), "mavi", parla="M48,190 Q52,168 70,158"))
    o.append(Parca(daire(100, 84, 48), "mavi", parla="M72,70 Q78,54 94,48"))
    o.append(Parca(daire(184, 164, 54 if k else 50), "yesil"))
    if k:
        o.append(Cizgi("M184,138 L184,190 M158,164 L210,164", "beyaz", 17, kontur=False))
    else:
        o.append(Cizgi("M184,146 L184,182 M166,164 L202,164", "beyaz", 13))
    return o


@ikon("ag_kalp")
def _kalp():
    return [Parca(yol("M128,224 C60,172 22,132 28,88 C34,46 82,30 110,54 Q120,62 128,76 Q136,62 146,54 "
                      "C174,30 222,46 228,88 C234,132 196,172 128,224 Z"), "kirmizi", parla="M58,82 Q64,64 84,58")]


@ikon("ag_kampanya")
def _kampanya():
    o = []
    k = kucuk()
    if not k:
        o.append(Parca(yol("M92,146 L84,206 Q82,216 92,216 L110,216 Q120,216 120,206 L124,152 Z"), "koyu"))   # sap
    o.append(Parca(dikdortgen(30, 92, 42, 64, 12), "koyu"))
    o.append(Parca(cokgen([(64, 96), (178, 38), (178, 210), (64, 152)], 12), "turuncu", parla="M86,110 L150,78"))
    o.append(Parca(elips(182, 124, 22, 86), "krem", golge=False))
    if not k:
        o.append(Cizgi("M216,88 L232,76 M220,124 L238,124 M216,160 L232,172", "sari", 6))
    return o


@ikon("ag_saat")
def _saat():
    o = []
    k = kucuk()
    if not k:
        o.append(Cizgi("M84,204 L66,228 M172,204 L190,228", "koyu", 10))
    o.append(Parca(daire(66, 62, 30 if k else 28), "altin", golge=False))
    o.append(Parca(daire(190, 62, 30 if k else 28), "altin", golge=False))
    o.append(Parca(daire(128, 138, 94 if k else 90), "kirmizi", parla="M64,108 Q76,80 104,64"))
    o.append(Parca(daire(128, 138, 64), "beyaz", golge=False, kontur=not k, dis=False))
    o.append(Mürekkep(yol("M128,138 L128,96 M128,138 L160,154"), dolu=False, kalinlik=12))
    if not k:
        o.append(Mürekkep(daire(128, 138, 9)))
    return o


@ikon("ag_sepet")
def _sepet():
    o = []
    k = kucuk()
    o.append(Cizgi("M64,108 Q64,32 128,32 Q192,32 192,108", "koyu", 8 if k else 12))
    o.append(Parca(daire(94, 102, 30), "yesil", golge=False))
    o.append(Parca(daire(158, 98, 32), "kirmizi", golge=False))
    o.append(Parca(cokgen([(36, 118), (220, 118), (198, 228), (58, 228)], 14), "turuncu", parla="M58,140 L68,190"))
    if not k:
        o.append(Mürekkep(yol("M96,148 L100,204 M128,148 L128,204 M160,148 L156,204"), dolu=False, kalinlik=10))
    o.append(Parca(dikdortgen(22, 106, 212, 32, 14), "kahve"))
    return o


@ikon("ag_telefon")
def _telefon():
    o = []
    k = kucuk()
    o.append(Parca(dikdortgen(58, 16, 140, 226, 26), "lacivert"))
    o.append(Parca(dikdortgen(76, 40, 104, 178 if k else 164, 10), "gok", golge=False, ince=True))
    if not k:
        o.append(Parca(dikdortgen(108, 216, 40, 10, 5), "gri", golge=False, kontur=False, dis=False))
    o.append(Parca(yol("M128,186 Q84,140 84,112 A44,44 0 1 1 172,112 Q172,140 128,186 Z") if k else
                   yol("M128,180 Q88,138 88,112 A40,40 0 1 1 168,112 Q168,138 128,180 Z"), "kirmizi",
                   parla="M104,96 Q110,82 124,78", ince=k, dis=False))
    o.append(Parca(daire(128, 110, 15 if k else 14), "beyaz", golge=False, kontur=not k, ince=True, dis=False))
    return o


# ---- bildirim / genel -----------------------------------------------------------------------------------------------

@ikon("bil_iptal")
def _iptal():
    k = kucuk()
    return [Parca(daire(128, 128, 104), "kirmizi", parla="M62,92 Q74,64 100,52"),
            Cizgi("M90,90 L166,166 M166,90 L90,166", "beyaz", 24 if k else 22, kontur=not k)]


@ikon("bil_onay")
def _onay():
    k = kucuk()
    return [Parca(daire(128, 128, 104), "yesil", parla="M62,92 Q74,64 100,52"),
            Cizgi("M78,132 L112,166 L180,96", "beyaz", 24 if k else 22, kontur=not k)]


@ikon("bil_uyari")
def _uyari():
    o = [Parca(cokgen([(128, 26), (236, 218), (20, 218)], 26), "sari", parla="M110,70 L80,124")]
    o.append(Mürekkep(dikdortgen(116, 92, 24, 74, 12)))
    o.append(Mürekkep(daire(128, 190, 14)))
    return o


@ikon("bil_ipucu")
def _ipucu():
    o = [Parca(yol("M128,20 A76,76 0 0 1 176,155 Q164,168 164,182 L92,182 Q92,168 80,155 A76,76 0 0 1 128,20 Z"), "sari",
               parla="M80,84 Q86,58 112,46")]
    if kucuk():
        o.append(Parca(dikdortgen(92, 178, 72, 58, 16), "gri"))
        return o
    o.append(Mürekkep(yol("M108,122 L128,148 L148,122"), dolu=False, kalinlik=10))
    o.append(Parca(dikdortgen(90, 180, 76, 24, 10), "gri"))
    o.append(Parca(dikdortgen(96, 202, 64, 22, 10), "gri"))
    o.append(Parca(dikdortgen(110, 222, 36, 14, 7), "koyu", golge=False))
    return o


@ikon("bil_kupa")
def _kupa():
    o = []
    k = kucuk()
    o.append(Cizgi("M72,62 Q32,62 36,96 Q40,126 78,128", "altin", 12))
    o.append(Cizgi("M184,62 Q224,62 220,96 Q216,126 178,128", "altin", 12))
    o.append(Parca(dikdortgen(106, 150, 44, 44, 6) if k else dikdortgen(112, 150, 32, 44, 6), "altin"))
    o.append(Parca(dikdortgen(60, 190, 136, 42, 12), "kirmizi", parla="M80,204 L112,204"))
    o.append(Parca(yol("M66,34 L190,34 L190,92 Q190,160 128,162 Q66,160 66,92 Z"), "altin", parla="M86,56 L86,96"))
    if not k:
        o.append(Parca(cokgen(yildiz_noktalari(128, 94, 30, 14), 4), "krem", golge=False, ince=True))
    return o


@ikon("boost")
def _boost():
    return [Parca(cokgen([(156, 14), (44, 150), (114, 150), (92, 242), (212, 102), (140, 102), (186, 14)], 10), "sari",
                  parla="M146,40 L98,100")]


@ikon("duraklat")
def _duraklat():
    return [Parca(dikdortgen(46, 30, 64, 196, 22), "mavi", parla="M68,54 L68,100"),
            Parca(dikdortgen(146, 30, 64, 196, 22), "mavi", parla="M168,54 L168,100")]


@ikon("oynat", kay=(5, 0))
def _oynat():
    return [Parca(cokgen([(62, 28), (226, 128), (62, 228)], 24), "yesil", parla="M84,72 L84,124")]


@ikon("pati")
def _pati():
    k = kucuk()
    o = [Parca(daire(128, 128, 106), "mavi", parla="M62,92 Q74,64 100,52")]
    o.append(Parca(yol("M128,124 Q168,124 178,166 Q184,196 158,196 Q142,196 128,188 Q114,196 98,196 Q72,196 78,166 Q88,124 128,124 Z"),
                   "beyaz", golge=False, kontur=not k, ince=True, dis=False))
    for x, y, a in ((72, 108, -22), (106, 72, -8), (150, 72, 8), (184, 108, 22)):
        o.append(Parca(elips(x, y, 19 if k else 18, 25 if k else 24, a), "beyaz", golge=False, kontur=not k, ince=True, dis=False))
    return o


@ikon("pazar")
def _pazar():
    cx, cy, r = 112, 136, 92
    if kucuk():
        # iki dilim: mavi büyük, turuncu çeyrek dışarı çekilmiş
        o = [Parca(dilim(cx, cy, r, 0, 270), "mavi")]
        a = math.radians(315)
        o.append(Parca(dilim(cx + 20 * math.cos(a), cy + 20 * math.sin(a), r, 270, 360), "turuncu"))
        return o
    # mavi büyük dilim; yeşil ve turuncu orta açıları yönünde dışarı çekilmiş
    o = [Parca(dilim(cx, cy, r, 60, 270), "mavi", parla="M38,124 Q42,88 72,64")]
    for a0, a1, renk, kay in ((270, 330, "yesil", 12), (330, 420, "turuncu", 16)):
        a = math.radians((a0 + a1) / 2)
        o.append(Parca(dilim(cx + kay * math.cos(a), cy + kay * math.sin(a), r, a0, a1), renk))
    return o


# ---- binalar --------------------------------------------------------------------------------------------------------

@ikon("bina_apartman")
def _apartman():
    k = kucuk()
    o = [Parca(dikdortgen(58, 34, 140, 202, 10), "krem", parla="M76,56 L76,96")]
    o.append(Parca(dikdortgen(48, 20, 160, 32 if k else 28, 10), "mavi"))
    if k:
        for y in (72, 118):
            for x in (80, 136):
                o.append(Parca(dikdortgen(x, y, 40, 30, 6), "mavi", golge=False, kontur=False, dis=False))
        o.append(Parca(dikdortgen(106, 174, 44, 62, 8), "yesil", golge=False, ince=True))
        return o
    for r, y in enumerate((66, 104, 142, 180)):
        for c, x in enumerate((78, 115, 152)):
            if r == 3 and c == 1:
                continue
            o.append(Parca(dikdortgen(x, y, 26, 24, 5), "mavi", golge=False, kontur=False, dis=False))
    o.append(Parca(dikdortgen(110, 186, 36, 50, 6), "yesil", golge=False, ince=True))
    return o


@ikon("bina_ev")
def _ev():
    k = kucuk()
    o = []
    o.append(Parca(dikdortgen(164, 38, 30, 60, 6), "kahve"))
    if not k:
        o.append(Parca(dikdortgen(18, 214, 220, 22, 11), "yesil", golge=False))
    o.append(Parca(dikdortgen(50, 108, 156, 126 if k else 118, 8), "krem"))
    o.append(Parca(cokgen([(128, 22), (236, 120), (20, 120)], 16), "kirmizi", parla="M98,62 L64,94"))
    if k:
        o.append(Parca(dikdortgen(104, 150, 48, 84, 8), "mavi", golge=False, ince=True))
    else:
        o.append(Parca(dikdortgen(136, 152, 42, 74, 8), "mavi", golge=False))
        o.append(Parca(dikdortgen(72, 144, 44, 40, 6), "gok", golge=False, ince=True))
    return o


@ikon("bina_ofis")
def _ofis():
    # ofis: bant pencereli cam kule, çatıda ünite, yanında alçak ek bina
    k = kucuk()
    o = []
    o.append(Parca(dikdortgen(142, 116, 82, 120, 10), "lacivert"))                              # ek bina
    o.append(Parca(dikdortgen(74, 8, 56, 30, 8), "turuncu"))                                    # çatı ünitesi
    o.append(Parca(dikdortgen(40, 26, 124, 210, 12), "mavi", parla="M58,48 L58,92"))            # kule
    if k:
        for y in (54, 102, 150):
            o.append(Parca(dikdortgen(62, y, 80, 30, 6), "gok", golge=False, kontur=False, dis=False))
        o.append(Parca(dikdortgen(176, 146, 28, 34, 5), "gok", golge=False, kontur=False, dis=False))
        return o
    for y in (50, 88, 126, 164):
        o.append(Parca(dikdortgen(60, y, 84, 22, 5), "gok", golge=False, kontur=False, dis=False))
    for y in (140, 178):
        o.append(Parca(dikdortgen(180, y, 28, 22, 5), "gok", golge=False, kontur=False, dis=False))
    o.append(Parca(dikdortgen(84, 198, 36, 38, 5), "koyu", golge=False, ince=True))
    return o


# ---- hava -----------------------------------------------------------------------------------------------------------

@ikon("hava_gunesli")
def _gunes():
    return gunes(128, 128, 72 if kucuk() else 62, 70, 112 if kucuk() else 110, parla="M96,104 Q104,88 122,82", golge=True)


@ikon("hava", aile="bulut")
def _hava():
    # güneş bulutun sağ üstünden bakar; bulut ailenin ortak bulutu
    o = gunes(160, 86, 46 if kucuk() else 42, 54, 78)
    o.append(Parca(bulut(12, 220, 216), "beyaz", parla="M52,168 Q56,148 76,140"))
    return o


@ikon("hava_bulutlu", aile="bulut")
def _bulutlu():
    return [Parca(bulut(98, 118, 132), "gri"),
            Parca(bulut(8, 220, 216), "beyaz", parla="M48,168 Q52,148 72,140")]


@ikon("hava_firtina", aile="bulut")
def _firtina():
    if kucuk():
        simsek = [(146, 128), (84, 204), (126, 204), (102, 248), (190, 176), (148, 176), (176, 128)]
    else:
        simsek = [(136, 146), (100, 196), (128, 196), (114, 236), (166, 182), (138, 182), (156, 146)]
    return [Parca(cokgen(simsek, 6), "sari", golge=False),
            Parca(bulut(20, 150, 216), "gri", parla="M60,98 Q64,78 84,70")]


@ikon("hava_karli", aile="bulut")
def _karli():
    o = [Parca(bulut(20, 150, 216), "beyaz", parla="M60,98 Q64,78 84,70")]
    if kucuk():
        o += [Parca(daire(x, 206, 22), "gok", golge=False) for x in (88, 168)]
    else:
        o += [kar_tanesi(80, 200, 26, 10), kar_tanesi(176, 200, 26, 10)]
    return o


@ikon("hava_yagmurlu", aile="bulut")
def _yagmurlu():
    if kucuk():
        o = [Parca(damla(x, 210, 20), "mavi", golge=False) for x in (92, 166)]
    else:
        o = [Parca(damla(x, y, 14), "mavi", golge=False, ince=True) for x, y in ((74, 208), (128, 216), (182, 208))]
    o.append(Parca(bulut(20, 150, 216), "gri", parla="M60,98 Q64,78 84,70"))
    return o


def termometre(o, sicak, x=176):
    """Termometre: beyaz tüp, renkli hazne ve cıva (sıcakta kırmızı ve dolu, soğukta mavi ve az)."""
    renk = "kirmizi" if sicak else "mavi"
    if kucuk():
        o.append(Parca(yol(f"M{x - 22},46 A22,22 0 0 1 {x + 22},46 L{x + 22},150 A42,42 0 1 1 {x - 22},150 Z"), "beyaz"))
        ust = 86 if sicak else 136
        o.append(Parca(dikdortgen(x - 9, ust, 18, 186 - ust, 9), renk, golge=False, kontur=False, dis=False))
        o.append(Parca(daire(x, 186, 27), renk, golge=False, kontur=False, dis=False))
        return
    o.append(Parca(yol(f"M{x - 18},40 A18,18 0 0 1 {x + 18},40 L{x + 18},160 A34,34 0 1 1 {x - 18},160 Z"), "beyaz"))
    ust = 78 if sicak else 150
    o.append(Parca(dikdortgen(x - 7, ust, 14, 190 - ust, 7), renk, golge=False, kontur=False, dis=False))
    o.append(Parca(daire(x, 190, 22), renk, golge=False, ince=True, dis=False))


@ikon("hava_sicak")
def _sicak():
    o = gunes(86, 104, 48 if kucuk() else 44, 54, 86)
    termometre(o, True, 186)
    return o


@ikon("hava_soguk")
def _soguk():
    o = [kar_tanesi(86, 118, 58 if kucuk() else 54, 12)]
    termometre(o, False, 186)
    return o


@ikon("ay")
def _ay():
    if kucuk():
        return [Parca(hilal((122, 128, 104), (178, 88, 88)), "altin")]
    o = [Parca(hilal((116, 120, 94), (166, 84, 80)), "altin", parla="M44,110 Q48,80 66,60")]
    o.append(Parca(bulut(116, 232, 120), "beyaz"))
    return o


# ---------------------------------------------------------------------------------------------------------------- üretim

def cikis_yolu(ad, boy=256):
    return os.path.join(CIKTI, f"ic_{ad}.png") if boy == 256 else os.path.join(CIKTI, str(boy), f"ic_{ad}.png")


def _donusumler(boy, adlar=None):
    """Verilen sürümde ikonların çerçeveye oturtma dönüşümü: {ad: (ogeler, s, tx, ty)}. Aile üyeleri en küçük ölçeği
    paylaşır (bu yüzden istenen ikonların aile üyeleri de hesaplanır)."""
    global BOY
    BOY = boy
    istenen = set(adlar if adlar else IKONLAR)
    aile_adlari = {SECENEK[ad]["aile"] for ad in istenen if SECENEK[ad]["aile"]}
    istenen |= {ad for ad in IKONLAR if SECENEK[ad]["aile"] in aile_adlari}
    sonuc = {}
    for ad, f in IKONLAR.items():
        if ad not in istenen:
            continue
        ogeler = f()
        sec = SECENEK[ad]
        sonuc[ad] = (ogeler,) + yerlestir(ogeler, sec["kutle"], sec["boy"], sec["kay"])
    aileler = {}
    for ad in sonuc:
        if SECENEK[ad]["aile"]:
            aileler.setdefault(SECENEK[ad]["aile"], []).append(ad)
    for uyeler in aileler.values():
        s = min(sonuc[ad][1] for ad in uyeler)
        for ad in uyeler:
            ogeler = sonuc[ad][0]
            sonuc[ad] = (ogeler,) + yerlestir(ogeler, kay=SECENEK[ad]["kay"], sabit_olcek=s)
    return sonuc


def uret(adlar, onizleme=False, olcu=False):
    global BOY
    os.makedirs(CIKTI, exist_ok=True)
    for b in BOYLAR:
        os.makedirs(os.path.join(CIKTI, str(b)), exist_ok=True)
    # 256 ve 128 aynı çizim (AYAR aynı); 64 ve 32 kendi ayrıntı düzeyi ve kendi oturtmasıyla
    for sinif, boylar in ((256, (256, 128)), (64, (64,)), (32, (32,))):
        don = _donusumler(sinif, adlar)
        BOY = sinif
        for ad in adlar:
            ogeler, s, tx, ty = don[ad]
            if olcu:
                x0, y0, x1, y1, alan = _olc(ogeler, s, tx, ty)
                print(f"{sinif:3d} {ad:16} s={s:.3f}  kutu {x0:3d},{y0:3d} – {x1:3d},{y1:3d}  ({x1 - x0}×{y1 - y0})  kütle {math.sqrt(alan):.0f}")
                continue
            metin = svg(ogeler, s, tx, ty)
            for b in boylar:
                with open(cikis_yolu(ad, b), "wb") as f:
                    f.write(_png(metin, b))
    if onizleme and not olcu:
        onizleme_sayfasi(adlar)


def onizleme_sayfasi(adlar, yol_=os.path.join(tempfile.gettempdir(), "ikon_onizleme.png")):
    """Açık ve koyu zeminde 24 / 40 / 72 piksel: oyunun seçeceği sürümden (boyun 1,15 katına yeten ilk sürüm) küçültülmüş."""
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
        for zi in range(len(zeminler)):
            x = zi * hucre + 8
            for b in boylar:
                surum = next((v for v in (32, 64, 128) if v >= b * 1.15), 256)
                k = Image.open(cikis_yolu(ad, surum)).convert("RGBA").resize((b, b), Image.BILINEAR)
                im.paste(k, (x, i * satir + 8 + (max(boylar) - b) // 2), k)
                x += b + 16
    im.save(yol_)
    print("önizleme:", yol_)


if __name__ == "__main__":
    arg = [a for a in sys.argv[1:] if not a.startswith("--")]
    bilinmeyen = [a for a in arg if a not in IKONLAR]
    if bilinmeyen:
        sys.exit("bilinmeyen ikon: " + ", ".join(bilinmeyen))
    uret(arg if arg else list(IKONLAR), "--onizleme" in sys.argv, "--olcu" in sys.argv)
