# Kurye Tycoon · Kayıtlı oyunlar ekranının kâğıt düğmeleri için dokular (u367). Çıktı: Resources/UI/KayitlarDugme/*.png
# Hepsi BEYAZ, mürekkep / grafit miktarı alfada: arayüz -unity-background-image-tint-color ile boyar (yuvanın şirket
# rengi, kırmızı mürekkep, kurşun kalem grisi). 2× çözünürlük (USS'te -unity-slice-scale: 0.5px).
#   damga_cerceve  lastik damga çerçevesi: kalın dış kenar + ince iç kenar, pürüzlü, mürekkep tanesi (9 dilim 48 / 40)
#   damga_dolgu    damganın dolu yüzü (aynı pürüz; üstüne gelince / onayda)                        (9 dilim 48 / 40)
#   kalem_kutu     kurşun kalemle iki geçişte çizilmiş kutu, köşelerde taşan çizgiler                 (9 dilim 72)
#   kalem_arti     kalemle çizilmiş daire içinde "+"
#   fosfor         fosforlu kalem sürülmüş şerit (boş yuvanın kutusu üstüne gelince)                  (9 dilim 72)
#   cop            küçük çöp kutusu simgesi ("Sil" damgasında)
# Kullanım (repo kökünden, Unity'ye gerek yok): python3 Tools/kayitlar_dugme_doku.py [çıktı klasörü]
import os, sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIKTI = sys.argv[1] if len(sys.argv) > 1 else os.path.join(KOK, "Resources", "UI", "KayitlarDugme")
os.makedirs(CIKTI, exist_ok=True)
RND = random.Random(333)
NP = np.random.default_rng(333)


def gurultu(w, h, olcek, oktav=3):
    """Yumuşak değer gürültüsü (0–1): küçük rastgele ızgaralar büyütülüp toplanır."""
    top = np.zeros((h, w), np.float32)
    agirlik = 0.0
    a = 1.0
    for o in range(oktav):
        gw, gh = max(2, int(w / olcek) + 2), max(2, int(h / olcek) + 2)
        k = Image.fromarray((NP.random((gh, gw)) * 255).astype(np.uint8), "L").resize((w, h), Image.BICUBIC)
        top += np.asarray(k, np.float32) / 255.0 * a
        agirlik += a
        a *= 0.5
        olcek /= 2.0
    return top / agirlik


def kaydet(ad, alfa):
    alfa = np.clip(alfa, 0.0, 1.0)
    h, w = alfa.shape
    rgba = np.zeros((h, w, 4), np.uint8)
    rgba[..., :3] = 255
    rgba[..., 3] = (alfa * 255 + 0.5).astype(np.uint8)
    Image.fromarray(rgba, "RGBA").save(os.path.join(CIKTI, ad + ".png"), optimize=True)
    print("yazıldı:", ad, w, "x", h)


def yuvarlak_dortgen(w, h, ic, r, kalinlik=None, ss=4):
    """ic: kenardan içeri boşluk; kalinlik None: dolu, yoksa o kalınlıkta çerçeve. Süper örneklemeli (0–1)."""
    m = Image.new("L", (w * ss, h * ss), 0)
    d = ImageDraw.Draw(m)
    x0, y0, x1, y1 = ic * ss, ic * ss, (w - ic) * ss - 1, (h - ic) * ss - 1
    if kalinlik is None:
        d.rounded_rectangle((x0, y0, x1, y1), radius=r * ss, fill=255)
    else:
        d.rounded_rectangle((x0, y0, x1, y1), radius=r * ss, outline=255, width=int(kalinlik * ss))
    m = m.resize((w, h), Image.LANCZOS)
    return np.asarray(m, np.float32) / 255.0


def puruzle(alfa, kenar_gurultu=0.32, olcek=9.0, bulanik=1.1):
    """Kenarı lastik damga gibi pürüzlü yapar: biraz bulanıklaştır, gürültüyle eşikle."""
    h, w = alfa.shape
    im = Image.fromarray((alfa * 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(bulanik))
    a = np.asarray(im, np.float32) / 255.0
    g = gurultu(w, h, olcek, 3) - 0.5
    a = (a + g * kenar_gurultu - 0.5) * 5.0 + 0.5
    return np.clip(a, 0.0, 1.0)


def tane(alfa, en_az=0.74, delik=0.035):
    """Mürekkep tanesi: alfa yer yer azalır, çok küçük boş noktalar."""
    h, w = alfa.shape
    ince = gurultu(w, h, 2.2, 2)
    orta = gurultu(w, h, 14.0, 2)
    k = en_az + (1.0 - en_az) * (0.55 * ince + 0.45 * orta)
    bos = (NP.random((h, w)) < delik).astype(np.float32)
    bos = np.asarray(Image.fromarray((bos * 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(0.8)), np.float32) / 255.0
    return alfa * np.clip(k - bos * 1.6, 0.0, 1.0)


# ---------------------------------------------------------------- lastik damga
def damga():
    w, h = 640, 120
    dis = yuvarlak_dortgen(w, h, 4, 12, 8)
    ic = yuvarlak_dortgen(w, h, 17, 6, 3)
    cer = np.maximum(dis, ic)
    cer = tane(puruzle(cer, 0.46, 5.0, 0.9), 0.70, 0.03)
    kaydet("damga_cerceve", cer)
    dol = yuvarlak_dortgen(w, h, 4, 12, None)
    dol = tane(puruzle(dol, 0.46, 5.0, 0.9), 0.84, 0.012)
    kaydet("damga_dolgu", dol)


# ---------------------------------------------------------------- kurşun kalem
def kalem_cizgi(d, noktalar, en, ss, rnd):
    """Noktalar boyunca titrek, kalınlığı hafifçe değişen çizgi (süper örnekli tuvale)."""
    for i in range(len(noktalar) - 1):
        (x0, y0), (x1, y1) = noktalar[i], noktalar[i + 1]
        k = en * (0.8 + 0.4 * rnd.random())
        d.line((x0 * ss, y0 * ss, x1 * ss, y1 * ss), fill=255, width=max(1, int(k * ss)))
        d.ellipse(((x1 - k / 2) * ss, (y1 - k / 2) * ss, (x1 + k / 2) * ss, (y1 + k / 2) * ss), fill=255)


def titrek_dogru(a, b, rnd, genlik=1.4, adim=10.0, egri=0.0):
    """a'dan b'ye titrek nokta dizisi (egri: ortada dik yönde hafif bel)."""
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    n = max(2, int(L / adim))
    nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
    faz, faz2 = rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)
    pts = []
    for i in range(n + 1):
        t = i / n
        sap = genlik * (0.6 * math.sin(t * 7.0 + faz) + 0.4 * math.sin(t * 17.0 + faz2)) + egri * math.sin(math.pi * t)
        pts.append((a[0] + (b[0] - a[0]) * t + nx * sap, a[1] + (b[1] - a[1]) * t + ny * sap))
    return pts


def grafit(alfa, en_az=0.42):
    """Kâğıt dokusunda kalan grafit: ince taneli, yer yer açık."""
    h, w = alfa.shape
    ince = gurultu(w, h, 1.6, 2)
    lif = np.asarray(Image.fromarray((NP.random((h, w // 3 + 1)) * 255).astype(np.uint8), "L").resize((w, h), Image.BILINEAR), np.float32) / 255.0
    k = en_az + (1.0 - en_az) * np.clip(0.6 * ince + 0.4 * lif, 0, 1)
    return alfa * k


def kalem_kutu():
    w, h, ss = 600, 360, 3
    m = Image.new("L", (w * ss, h * ss), 0)
    d = ImageDraw.Draw(m)
    rnd = random.Random(7)
    p = 40  # köşe payı
    kose = [(p, p), (w - p, p), (w - p, h - p), (p, h - p)]
    for gecis, (sap, en) in enumerate(((0.0, 4.2), (2.6, 3.0))):
        for i in range(4):
            a, b = kose[i], kose[(i + 1) % 4]
            dx, dy = b[0] - a[0], b[1] - a[1]
            L = math.hypot(dx, dy)
            ux, uy = dx / L, dy / L
            tas_bas, tas_son = rnd.uniform(6, 16), rnd.uniform(8, 20)   # köşelerden taşma (eskiz gibi)
            ofs = rnd.uniform(-sap, sap)
            nx, ny = -uy * ofs, ux * ofs
            aa = (a[0] - ux * tas_bas + nx, a[1] - uy * tas_bas + ny)
            bb = (b[0] + ux * tas_son + nx + rnd.uniform(-1.5, 1.5), b[1] + uy * tas_son + ny + rnd.uniform(-1.5, 1.5))
            kalem_cizgi(d, titrek_dogru(aa, bb, rnd, 1.2 + gecis * 0.5, 9.0, rnd.uniform(-2.5, 2.5)), en, ss, rnd)
    m = m.resize((w, h), Image.LANCZOS)
    a = np.asarray(m, np.float32) / 255.0
    kaydet("kalem_kutu", grafit(a, 0.40))


def kalem_arti():
    w = h = 200
    ss = 3
    m = Image.new("L", (w * ss, h * ss), 0)
    d = ImageDraw.Draw(m)
    rnd = random.Random(11)
    cx, cy = 100, 100
    # daire: bir tur ve biraz fazlası, yarıçap hafifçe değişir (elle çizilmiş)
    pts = []
    bas = rnd.uniform(0, 6.28)
    n = 90
    for i in range(n + 1):
        t = i / n
        ac = bas + t * 2 * math.pi * 1.12
        r = 78 + 3.0 * math.sin(t * 9 + 1.3) + 2.0 * t
        pts.append((cx + r * math.cos(ac), cy + r * math.sin(ac) * 0.97))
    kalem_cizgi(d, pts, 5.0, ss, rnd)
    # artı: iki kalın çizgi, ikinci geçişle koyulaşmış
    for gecis in range(2):
        o = gecis * 1.8
        kalem_cizgi(d, titrek_dogru((cx - 40 + o, cy + 2 - o), (cx + 41 + o, cy - 1 + o), rnd, 1.0, 8.0), 9.0 - gecis * 3, ss, rnd)
        kalem_cizgi(d, titrek_dogru((cx + 1 - o, cy - 41 + o), (cx - 1 + o, cy + 40 - o), rnd, 1.0, 8.0), 9.0 - gecis * 3, ss, rnd)
    m = m.resize((w, h), Image.LANCZOS)
    a = np.asarray(m, np.float32) / 255.0
    kaydet("kalem_arti", grafit(a, 0.52))


def fosfor():
    w, h = 600, 360
    a = np.zeros((h, w), np.float32)
    ust, alt = 36, h - 36
    # şerit: kenarları hafif dalgalı, uçları fosforlu kalemin başlangıç / bitişi gibi pütürlü
    xs = np.arange(w, dtype=np.float32)
    g1 = gurultu(w, 1, 60.0, 2)[0] - 0.5
    g2 = gurultu(w, 1, 60.0, 2)[0] - 0.5
    for x in range(w):
        y0 = int(ust + g1[x] * 14)
        y1 = int(alt + g2[x] * 14)
        a[max(0, y0):min(h, y1), x] = 1.0
    sol = gurultu(1, h, 40.0, 2)[:, 0] - 0.5
    sag = gurultu(1, h, 40.0, 2)[:, 0] - 0.5
    for y in range(h):
        a[y, :max(0, int(30 + sol[y] * 20))] = 0.0
        a[y, min(w, int(w - 30 + sag[y] * 20)):] = 0.0
    a = np.asarray(Image.fromarray((a * 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(2.2)), np.float32) / 255.0
    # yatay sürüş izleri: kalemin ucu boyunca açık / koyu çizgiler
    iz = np.asarray(Image.fromarray((NP.random((h // 6 + 1, 8)) * 255).astype(np.uint8), "L").resize((w, h), Image.BICUBIC), np.float32) / 255.0
    a *= 0.72 + 0.28 * iz
    kaydet("fosfor", a)


def cop():
    w = h = 64
    ss = 8
    m = Image.new("L", (w * ss, h * ss), 0)
    d = ImageDraw.Draw(m)
    S = lambda *v: tuple(int(x * ss) for x in v)
    d.rounded_rectangle(S(25, 5, 39, 13), radius=3 * ss, outline=255, width=4 * ss)      # sap
    d.rounded_rectangle(S(9, 12, 55, 19), radius=2 * ss, fill=255)                         # kapak
    d.polygon([S(13, 22)[0:2], S(51, 22)[0:2], S(47, 60)[0:2], S(17, 60)[0:2]], fill=255)  # gövde
    for x in (23, 32, 41):                                                                 # yarıklar
        d.rounded_rectangle(S(x - 2, 28, x + 2, 54), radius=2 * ss, fill=0)
    m = m.resize((w, h), Image.LANCZOS)
    a = np.asarray(m, np.float32) / 255.0
    kaydet("cop", a)


if __name__ == "__main__":
    damga()
    kalem_kutu()
    kalem_arti()
    fosfor()
    cop()
