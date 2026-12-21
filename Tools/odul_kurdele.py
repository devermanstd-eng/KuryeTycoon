# Kurye Tycoon · ödül duvarının üst kısmı, "ödül kurdelesi" teması (UiAlbumKurdele.cs; GameUI.OdUstStil = 2).
# Repo kökünden: python3 Tools/odul_kurdele.py        Gerekenler: numpy, Pillow, opencv-python.
# Çıktı: Resources/UI/OdulArayuz/  (klasik: ad.png, toon: ad_toon.png; hepsi 2x: USS'te -unity-slice-scale: 0.5px)
#   kurdele          başlık bandı: saten ödül kurdelesi, iki çiviyle duvarda; iki ucu arkaya kıvrılıp çatallı kuyrukla biter.
#                    9 dilim: uçlar (kıvrım, kuyruk, çivi) sabit, orta yatayda esner (ortası x'ten bağımsız: uzun dillerde bozulmaz).
#   geri_kurdele     Geri: pilili küçük rozet (ortasında yaldız düğme ve ok) + arkasından sağa uzanan çatallı kısa kurdele.
#   soru             "?" madalyonu: çiviye asılı kısa kurdele + yaldız kenarlı madalya (sabit boy; "?" yazısı arayüzde).
#   belge            açıklama kâğıdı: fildişi belge, çift çerçeve, sağ alt köşede kırmızı mühür (9 dilim).
#   kurdele_sus      başlığın iki yanındaki küçük yaldız yıldız (sağdaki USS'te aynalanır).
#   geri_kurdele_parlak, soru_parlak   üstüne gelince beliren parlama (tek dosya: iki stilde ortak, beyaz + alfa).
# Çizim: şekiller 4x üst örneklemeyle maskelenir; klasikte saten yumuşak geçişli (parlak şerit + iplik çizgileri + yumuşak
# gölge), toon'da üç düz ton (ışık / orta / gölge), lacivert kontur, sert kaydırılmış lacivert gölge.
# Aşağıdaki PAY / DILIM / boy değerleri OdulDuvari.uss > "üst kısım: ödül kurdelesi" ile aynı olmalı (betik sonunda yazar).
import math, os, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw

KOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Resources", "UI", "OdulArayuz")
T = 2            # doku pikseli / tasarım (USS) pikseli
SS = 4           # maske üst örneklemesi

# Renkler (sahneden: madalya yaldızı 255 209 102, belge mühürü 198 78 43, plakaların laciverti; duvarın üst şeridi gri-mor)
BORDO = np.array([136, 30, 46], np.float32)            # saten kurdele
BORDO_TOON = np.array([150, 32, 50], np.float32)
YALDIZ = np.array([240, 192, 88], np.float32)          # kenar şeridi, düğme, madalya
YALDIZ_TOON = np.array([252, 206, 96], np.float32)
FILDISI = np.array([249, 240, 216], np.float32)        # belge kâğıdı (yakın görünümün kâğıdıyla aynı)
MUHUR = np.array([190, 52, 40], np.float32)            # kırmızı mühür
CELIK = np.array([150, 160, 172], np.float32)          # çivi başı
LACIVERT = np.array([14, 12, 36], np.float32)          # toon kontur
TOON_GOLGE = np.array([26, 22, 66], np.float32)        # toon düşen gölge
KOYU = np.array([14, 10, 8], np.float32)               # klasik düşen gölge

# Boylar (tasarım pikseli). pay: dokunun kutudan taşan kısmı (sol, üst, sağ, alt); dilim: doku pikseli (sol, üst, sağ, alt)
KURDELE = dict(pay=(34, 6, 34, 20), govde=(150, 48), kuyruk=26, inis=8, catal=11, kivrim=13, civi=11)
KURDELE["dilim"] = ((34 + 32) * T, 40, (34 + 32) * T, 60)
GERI = dict(pay=(8, 8, 10, 14), govde=(100, 34), rozet=17, bant=24, catal=8)
GERI["dilim"] = ((8 + 42) * T, 30, (10 + 22) * T, 40)
SORU = dict(boy=(46, 60), pay=(6, 6, 6, 8), madalya=(23, 37, 15), serit=13)          # doku 46 × 60; kutu 34 × 46
BELGE = dict(pay=(10, 8, 16, 20), govde=(210, 120), muhur=13)
BELGE["dilim"] = ((10 + 14) * T, (8 + 14) * T, (16 + 42) * T, (20 + 36) * T)
SUS = dict(boy=(22, 16))


# ------------------------------------------------------------------ yardımcılar
def rng(tohum): return np.random.default_rng(tohum)

def bulanik(a, s):
    return cv2.GaussianBlur(a, (0, 0), sigmaX=s, sigmaY=s, borderType=cv2.BORDER_CONSTANT) if s > 0.05 else a

def kaydir(a, dx, dy):
    m = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(a, m, (a.shape[1], a.shape[0]), flags=cv2.INTER_LINEAR, borderValue=0)

def yumusak(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Tuval:
    """Tasarım pikseliyle çizilen RGBA tuval (iç çözünürlük T; maskeler SS kat üst örneklemeli)."""
    def __init__(s, w, h, toon):
        s.w, s.h, s.toon = w, h, toon
        s.W, s.H = int(round(w * T)), int(round(h * T))
        s.rgb = np.zeros((s.H, s.W, 3), np.float32)
        s.a = np.zeros((s.H, s.W), np.float32)
        yy, xx = np.mgrid[0:s.H, 0:s.W].astype(np.float32)
        s.x, s.y = (xx + 0.5) / T, (yy + 0.5) / T          # piksel merkezleri, tasarım pikseli

    # --- maskeler
    def _ciz(s, f):
        k = T * SS
        im = Image.new("L", (s.W * SS, s.H * SS), 0)
        f(ImageDraw.Draw(im), k)
        return np.asarray(im.resize((s.W, s.H), Image.BOX), np.float32) / 255

    def cokgen(s, nokta):
        return s._ciz(lambda d, k: d.polygon([(x * k, y * k) for x, y in nokta], fill=255))

    def daire(s, cx, cy, r):
        return s._ciz(lambda d, k: d.ellipse([(cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k], fill=255))

    def kutu(s, x0, y0, x1, y1, r=0):
        return s._ciz(lambda d, k: d.rounded_rectangle([x0 * k, y0 * k, x1 * k, y1 * k], radius=r * k, fill=255))

    def cizgi(s, nokta, kal):
        return s._ciz(lambda d, k: d.line([(x * k, y * k) for x, y in nokta], fill=255, width=max(1, int(round(kal * k))), joint="curve"))

    # --- boyama
    def boya(s, maske, renk, guc=1.0):
        """renk: (3,) ya da HxWx3. Üstüne boyar (over)."""
        m = np.clip(maske * guc, 0, 1)
        renk = np.asarray(renk, np.float32)
        if renk.ndim == 1: renk = np.zeros_like(s.rgb) + renk
        ya = m + s.a * (1 - m)
        s.rgb = np.where(ya[..., None] > 1e-5, (renk * m[..., None] + s.rgb * (s.a * (1 - m))[..., None]) / np.maximum(ya, 1e-5)[..., None], s.rgb)
        s.a = ya

    def parca(s, maske, renk, kontur=1.1, kontur_guc=1.0):
        """Bir parça: renk + (toon'da) kendi iç kenarına lacivert kontur."""
        s.boya(maske, renk)
        if s.toon and kontur > 0:
            k = max(1, int(round(kontur * T)))
            ic = cv2.erode(maske, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1, 2 * k + 1)), borderValue=0)
            s.boya(np.clip(maske - bulanik(ic, 0.5), 0, 1), LACIVERT, kontur_guc)

    def karart(s, maske, guc, renk=None):
        """Yalnız boyalı yerlerde (alfa değişmez): gölge / koyulaştırma."""
        m = np.clip(maske * guc, 0, 1)[..., None]
        hedef = (TOON_GOLGE * 0.55 + s.rgb * 0.30) if (s.toon and renk is None) else (s.rgb * 0.0 + (KOYU if renk is None else np.asarray(renk, np.float32)))
        s.rgb = s.rgb * (1 - m) + hedef * m

    def aydinlat(s, maske, guc, renk=(255, 248, 226)):
        m = np.clip(maske * guc, 0, 1)[..., None]
        s.rgb = s.rgb * (1 - m) + np.asarray(renk, np.float32) * m

    def bitir(s):
        """Arkaya düşen gölgeyle birlikte RGBA (uint8)."""
        if s.toon:
            g = np.clip(kaydir(s.a, 0, 2.5 * T), 0, 1) * 0.55                     # sert, aşağı kaymış lacivert
            gr = TOON_GOLGE
        else:
            g = np.clip(bulanik(kaydir(s.a, 0, 2.2 * T), 2.6 * T) * 0.50 + bulanik(kaydir(s.a, 0, 0.8 * T), 0.8 * T) * 0.30, 0, 1)
            gr = KOYU
        ya = s.a + g * (1 - s.a)
        rgb = (s.rgb * s.a[..., None] + gr * (g * (1 - s.a))[..., None]) / np.maximum(ya, 1e-5)[..., None]
        # saydam piksellerin rengi kenardan taşsın (çift doğrusal süzmede koyu hale olmasın)
        return np.dstack([np.clip(rgb, 0, 255), ya * 255]).round().astype(np.uint8)


def kaydet(rgba, ad):
    os.makedirs(KOK, exist_ok=True)
    yol = os.path.join(KOK, ad + ".png")
    Image.fromarray(rgba, "RGBA").save(yol, optimize=True)
    print("  %-28s %4d × %-4d %6.1f KB" % (ad + ".png", rgba.shape[1], rgba.shape[0], os.path.getsize(yol) / 1024))


def saten(tv, v, taban, tohum=1, guc=1.0):
    """Yatay saten bandın rengi. v: bandın içinde 0 (üst) – 1 (alt). Klasik: yumuşak parlak şerit + iplik çizgileri (satır
    gürültüsü: x'ten bağımsız, esneyince bozulmaz). Toon: üç düz ton."""
    if tv.toon:
        isik = ((v > 0.15) & (v < 0.33)).astype(np.float32)
        golge = (v > 0.80).astype(np.float32)
        c = np.zeros_like(tv.rgb) + taban
        c = c * (1 - isik[..., None]) + np.clip(taban * 1.22 + 14, 0, 255) * isik[..., None]
        koyu = taban * 0.70 * 0.86 + TOON_GOLGE * 0.14
        return c * (1 - golge[..., None]) + koyu * golge[..., None]
    lum = 0.86 + guc * (0.40 * np.exp(-((v - 0.25) / 0.12) ** 2) + 0.10 * np.exp(-((v - 0.60) / 0.07) ** 2)) - 0.30 * yumusak(v, 0.66, 1.0) - 0.10 * yumusak(v, 0.10, 0.0)
    satir = rng(tohum).normal(0, 1, tv.H).astype(np.float32)
    satir = cv2.GaussianBlur(satir[:, None], (0, 0), sigmaX=0.01, sigmaY=0.7)[:, 0]
    lum = lum * (1 + 0.030 * satir[:, None])
    c = taban[None, None, :] * lum[..., None]
    parlak = np.clip(lum - 1.05, 0, 1)[..., None]                                  # parlak yer hafifçe pembeleşir (saten)
    return c + np.array([255, 190, 180], np.float32) * parlak * 0.55


def civi(tv, cx, cy, r=2.3):
    """Küçük çelik çivi başı (üstten ışık)."""
    if tv.toon:
        tv.boya(tv.daire(cx, cy, r + 0.9), LACIVERT)
        tv.boya(tv.daire(cx, cy, r), np.array([150, 164, 196], np.float32))
        tv.boya(tv.daire(cx - 0.6, cy - 0.7, r * 0.42), np.array([236, 240, 255], np.float32))
    else:
        tv.karart(bulanik(tv.daire(cx + 0.3, cy + 1.3, r + 0.6), 1.2), 0.55)
        tv.boya(tv.daire(cx, cy, r), CELIK * 0.62)
        d = np.hypot(tv.x - (cx - 0.5), tv.y - (cy - 0.7))
        tv.boya(tv.daire(cx, cy, r - 0.35), CELIK[None, None, :] * (1.22 - 0.24 * d / r)[..., None])
        tv.aydinlat(bulanik(tv.daire(cx - 0.7, cy - 0.8, r * 0.34), 0.5), 0.85)


def altin(tv, cx, cy, r, taban):
    """Yaldız disk rengi (HxWx3): klasikte üstten ışıklı madeni, toon'da düz + açık hilal."""
    d = np.hypot(tv.x - cx, tv.y - cy) / r
    if tv.toon:
        c = np.zeros_like(tv.rgb) + taban
        hilal = ((np.hypot(tv.x - (cx - 0.16 * r), tv.y - (cy - 0.20 * r)) / r < 0.62) & (np.hypot(tv.x - (cx + 0.10 * r), tv.y - (cy + 0.14 * r)) / r > 0.66)).astype(np.float32)
        return c * (1 - hilal[..., None]) + np.clip(taban * 1.10 + 28, 0, 255) * hilal[..., None]
    yon = (-(tv.y - cy) * 0.86 - (tv.x - cx) * 0.34) / r                            # üst-sol aydınlık
    lum = 0.92 + 0.22 * yon - 0.10 * d * d + 0.16 * np.exp(-((np.hypot(tv.x - (cx - 0.30 * r), tv.y - (cy - 0.36 * r)) / r) / 0.42) ** 2)
    return np.clip(taban[None, None, :] * lum[..., None], 0, 255)


# ------------------------------------------------------------------ başlık kurdelesi
def kurdele(toon):
    P = KURDELE; pl, pt, pr, pb = P["pay"]; gw, gh = P["govde"]
    tv = Tuval(pl + gw + pr, pt + gh + pb, toon)
    taban = BORDO_TOON if toon else BORDO
    yal = YALDIZ_TOON if toon else YALDIZ
    x0, x1, y0, y1 = pl, pl + gw, pt, pt + gh
    ku, ini, cat, kiv = P["kuyruk"], P["inis"], P["catal"], P["kivrim"]
    v = (tv.y - y0) / gh
    vk = (tv.y - (y0 + ini)) / gh                                                 # kuyrukların kendi v'si (aşağı kaymış)

    for yon in (-1, 1):                                                           # sol, sağ kuyruk + kıvrım
        xe = x0 if yon < 0 else x1                                                # bandın ucu
        dis, ic = xe + yon * ku, xe - yon * kiv                                   # kuyruğun dış ucu, bandın arkasında bittiği yer
        kuyruk = tv.cokgen([(dis, y0 + ini), (ic, y0 + ini), (ic, y1 + ini), (dis, y1 + ini), (dis - yon * cat, (y0 + y1) / 2 + ini)])
        renk = saten(tv, vk, taban * (0.80 if toon else 0.70), 7 + yon, 0.55)
        tv.parca(kuyruk, renk)
        # kuyruğun yaldız şeritleri
        for yy in (y0 + ini + 4.2, y1 + ini - 4.2):
            tv.boya(tv.kutu(min(dis, ic), yy - 0.9, max(dis, ic), yy + 0.9) * kuyruk * (1 if not toon else (bulanik(kuyruk, 1.2) > 0.97)), yal * (0.92 if toon else 0.74))
        # bandın kuyruğa düşürdüğü gölge (banda yakın yer koyu)
        yakin = np.clip(1 - np.abs(tv.x - xe) / (9.0 if not toon else 5.0), 0, 1)
        tv.karart(kuyruk * (yakin if not toon else (yakin > 0).astype(np.float32)), 0.62 if not toon else 0.80)
        # kıvrım: bandın alt köşesinden kuyruğun alt kenarına inen koyu üçgen (kurdelenin arkaya dönen yüzü)
        ucgen = tv.cokgen([(xe, y1 - 0.4), (ic, y1 - 0.4), (ic, y1 + ini)])
        tv.parca(ucgen, taban * (0.50 if toon else 0.36), kontur=0.9)

    # ön bant
    bant = tv.kutu(x0, y0, x1, y1, 0.6)
    renk = saten(tv, v, taban, 3)
    if not toon:
        # uçlara doğru kurdele arkaya dönerken kararır; çivilerin çektiği yerde hafif büzülme gölgesi
        uc = np.minimum(tv.x - x0, x1 - tv.x)
        renk = renk * (0.80 + 0.20 * yumusak(uc, 0, 16))[..., None]
    tv.parca(bant, renk, kontur=1.25)
    # yaldız kenar şeritleri (ince çift çizgi: kalın + kılcal)
    for yy, kal, guc in ((y0 + 4.4, 1.9, 1.0), (y1 - 4.4, 1.9, 1.0), (y0 + 6.9, 0.7, 0.75), (y1 - 6.9, 0.7, 0.75)):
        m = tv.kutu(x0 + (1.3 if toon else 0), yy - kal / 2, x1 - (1.3 if toon else 0), yy + kal / 2)
        if toon: c = yal * (1.0 if yy < (y0 + y1) / 2 else 0.84)
        else:
            c = yal[None, None, :] * (0.86 + 0.26 * np.exp(-((v - 0.22) / 0.2) ** 2) - 0.22 * yumusak(v, 0.6, 1.0))[..., None]
            c = c * (0.80 + 0.20 * yumusak(np.minimum(tv.x - x0, x1 - tv.x), 0, 16))[..., None]
        tv.boya(m * bant, c, guc)
    if not toon:
        # şeridin altına ince kabartma gölgesi (şerit dokunmuş, hafif kabarık)
        for yy in (y0 + 5.6, y1 - 3.2):
            tv.karart(tv.kutu(x0, yy - 0.3, x1, yy + 0.3) * bant, 0.22)
        # üst kenarda ince ışık, alt kenarda koyu (kurdelenin kalınlığı)
        tv.aydinlat(tv.kutu(x0, y0, x1, y0 + 0.7) * bant, 0.30, (255, 200, 190))
        tv.karart(tv.kutu(x0, y1 - 0.8, x1, y1) * bant, 0.35)
    # çiviler (dilimin sabit kısmında)
    for cx in (x0 + P["civi"], x1 - P["civi"]):
        if not toon:
            # çivinin çevresinde kumaş hafif çekilmiş: yumuşak koyu hale
            tv.karart(bulanik(tv.daire(cx, y0 + 12.5, 4.2), 2.0) * bant, 0.22)
        civi(tv, cx, y0 + 12.0)
    return tv.bitir()


# ------------------------------------------------------------------ Geri: rozet + kısa kurdele
def rozet_ciz(tv, cx, cy, R, taban, yal, n=14):
    """Pilili saten rozet: dış pililer (tırtıklı kenar), iç pili halkası, ortada yaldız düğme."""
    aci = np.arctan2(tv.y - cy, tv.x - cx)
    d = np.hypot(tv.x - cx, tv.y - cy)
    # tırtıklı dış kenar
    nokta = []
    for i in range(n * 12):
        a = 2 * math.pi * i / (n * 12)
        r = R * (1 - 0.075 * (0.5 - 0.5 * math.cos(a * n)))
        nokta.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    dis = tv.cokgen(nokta)
    faz = (aci * n / (2 * math.pi)) % 1.0
    if tv.toon:
        ton = (faz < 0.5).astype(np.float32)
        c = np.zeros_like(tv.rgb) + taban
        c = c * (1 - ton[..., None]) + (taban * 0.74 * 0.9 + TOON_GOLGE * 0.1) * ton[..., None]
    else:
        ust = (-(tv.y - cy) / R)                                                   # üstteki pililer daha aydınlık
        lum = 0.84 + 0.30 * (np.abs(faz - 0.5) * 2 - 0.5) + 0.16 * ust - 0.10 * (d / R)
        c = taban[None, None, :] * lum[..., None]
    tv.parca(dis, c, kontur=1.1)
    # iç pili halkası (bir kademe küçük, yarım pili kaymış)
    ic = tv.daire(cx, cy, R * 0.70)
    faz2 = ((aci * n / (2 * math.pi)) + 0.5) % 1.0
    if tv.toon:
        ton = (faz2 < 0.5).astype(np.float32)
        c2 = np.zeros_like(tv.rgb) + np.clip(taban * 1.14 + 8, 0, 255)
        c2 = c2 * (1 - ton[..., None]) + (taban * 0.90) * ton[..., None]
        tv.parca(ic, c2, kontur=0.8, kontur_guc=0.85)
    else:
        tv.karart(bulanik(tv.daire(cx, cy + 0.8, R * 0.74), 1.0) * dis, 0.35)
        lum = 0.98 + 0.30 * (np.abs(faz2 - 0.5) * 2 - 0.5) + 0.16 * (-(tv.y - cy) / R)
        tv.boya(ic, taban[None, None, :] * lum[..., None])
    # yaldız düğme
    rb = R * 0.50
    if tv.toon:
        tv.boya(tv.daire(cx, cy, rb + 1.1), LACIVERT)
        tv.boya(tv.daire(cx, cy, rb), altin(tv, cx, cy, rb, yal))
    else:
        tv.karart(bulanik(tv.daire(cx, cy + 1.0, rb + 0.8), 1.0), 0.50)
        tv.boya(tv.daire(cx, cy, rb), altin(tv, cx, cy, rb, yal * 0.78))
        tv.boya(tv.daire(cx, cy, rb - 1.0), altin(tv, cx, cy, rb, yal))
        tv.aydinlat(tv.cizgi([(cx - rb * 0.62, cy - rb * 0.50), (cx - rb * 0.20, cy - rb * 0.78), (cx + rb * 0.30, cy - rb * 0.74)], 0.7) * tv.daire(cx, cy, rb - 1.0), 0.55)
    return rb


def geri(toon):
    P = GERI; pl, pt, pr, pb = P["pay"]; gw, gh = P["govde"]
    tv = Tuval(pl + gw + pr, pt + gh + pb, toon)
    taban = BORDO_TOON if toon else BORDO
    yal = YALDIZ_TOON if toon else YALDIZ
    R = P["rozet"]; cx, cy = pl + R, pt + gh / 2
    bh = P["bant"]; by0, by1 = cy - bh / 2, cy + bh / 2
    x1 = pl + gw
    # rozetin iki kısa kuyruğu (arkasından aşağı sarkar, çatallı)
    for dx, egim, ton in ((-5.5, -2.2, 0.62), (4.5, 2.4, 0.74)):
        k = tv.cokgen([(cx + dx - 4.2, cy), (cx + dx + 4.2, cy), (cx + dx + 4.2 + egim, cy + R + 8.5), (cx + dx + egim, cy + R + 5.0), (cx + dx - 4.2 + egim, cy + R + 8.5)])
        tv.parca(k, taban * ton, kontur=1.0)
    # kısa kurdele: rozetin arkasından sağa, ucu çatallı
    bant = tv.cokgen([(cx, by0), (x1, by0), (x1 - P["catal"], cy), (x1, by1), (cx, by1)])
    v = (tv.y - by0) / bh
    renk = saten(tv, v, taban, 5)
    if not toon: renk = renk * (0.84 + 0.16 * yumusak(x1 - tv.x, 0, 14))[..., None]
    tv.parca(bant, renk, kontur=1.2)
    for yy in (by0 + 3.4, by1 - 3.4):
        m = tv.kutu(cx, yy - 0.8, x1, yy + 0.8) * bant
        if toon: m = m * (bulanik(bant, 1.4) > 0.96); c = yal * (1.0 if yy < cy else 0.84)
        else: c = yal[None, None, :] * (0.86 + 0.24 * np.exp(-((v - 0.22) / 0.2) ** 2) - 0.22 * yumusak(v, 0.6, 1.0))[..., None]
        tv.boya(m, c)
    if not toon:
        tv.aydinlat(tv.kutu(cx, by0, x1, by0 + 0.7) * bant, 0.28, (255, 200, 190))
        tv.karart(tv.kutu(cx, by1 - 0.8, x1, by1) * bant, 0.35)
        tv.karart(bulanik(tv.daire(cx + 1.5, cy + 1.5, R + 1.5), 2.2) * bant, 0.55)      # rozetin banda düşen gölgesi
    else:
        tv.karart(tv.daire(cx + 0.5, cy + 2.2, R + 0.4) * bant, 0.8)
    rb = rozet_ciz(tv, cx, cy, R, taban, yal)
    # düğmenin içinde sola ok (kabartma: koyu bordo)
    ok_renk = np.array([84, 16, 28], np.float32) if not toon else LACIVERT
    b = rb * 0.56
    ok = np.maximum(tv.cizgi([(cx + b, cy), (cx - b * 0.80, cy)], 1.9), tv.cizgi([(cx - b * 0.05, cy - b * 0.80), (cx - b * 0.92, cy), (cx - b * 0.05, cy + b * 0.80)], 1.9))
    if not toon: tv.aydinlat(kaydir(ok, 0, 0.5 * T), 0.35)
    tv.boya(ok, ok_renk)
    return tv.bitir()


# ------------------------------------------------------------------ "?" madalyonu
def soru(toon):
    P = SORU; w, h = P["boy"]
    tv = Tuval(w, h, toon)
    taban = BORDO_TOON if toon else BORDO
    yal = YALDIZ_TOON if toon else YALDIZ
    cx, cy, R = P["madalya"]; sw = P["serit"]; pt = P["pay"][1]
    # kısa kurdele: çividen madalyanın halkasına (üstte düz, altta V)
    serit = tv.cokgen([(cx - sw / 2, pt + 1), (cx + sw / 2, pt + 1), (cx + sw / 2, cy - R + 1.5), (cx, cy - R + 6.0), (cx - sw / 2, cy - R + 1.5)])
    u = (tv.x - (cx - sw / 2)) / sw
    if toon:
        c = np.zeros_like(tv.rgb) + taban
        kenar = ((u < 0.17) | (u > 0.83)).astype(np.float32)
        c = c * (1 - kenar[..., None]) + yal * kenar[..., None]
    else:
        lum = 0.86 + 0.26 * np.exp(-((u - 0.36) / 0.2) ** 2) - 0.2 * yumusak(u, 0.7, 1.0)
        c = taban[None, None, :] * lum[..., None]
        kenar = ((u < 0.22) | (u > 0.78)).astype(np.float32)
        c = c * (1 - kenar[..., None]) + (yal[None, None, :] * (lum * 0.98)[..., None]) * kenar[..., None]
    tv.parca(serit, c, kontur=1.1)
    civi(tv, cx, pt + 4.6, 2.0)
    # madalya: dış bilezik + iç yüz
    if toon:
        tv.boya(tv.daire(cx, cy, R), LACIVERT)
        tv.boya(tv.daire(cx, cy, R - 1.3), yal * 0.80)
        tv.boya(tv.daire(cx, cy, R - 3.6), LACIVERT, 0.85)
        tv.boya(tv.daire(cx, cy, R - 4.4), altin(tv, cx, cy, R - 4.4, np.array([255, 232, 160], np.float32)))
    else:
        tv.karart(bulanik(tv.daire(cx, cy - R + 2.5, 5.0), 1.6) * serit, 0.3)
        tv.boya(tv.daire(cx, cy, R), altin(tv, cx, cy, R, yal * 0.70))
        tv.boya(tv.daire(cx, cy, R - 0.9), altin(tv, cx, cy, R, yal * 1.02))
        tv.boya(tv.daire(cx, cy, R - 3.3), altin(tv, cx, cy, R, yal * 0.66))             # bileziğin iç pahı
        tv.boya(tv.daire(cx, cy, R - 4.0), altin(tv, cx, cy, R - 4.0, np.array([250, 226, 150], np.float32)))
        tv.aydinlat(tv.cizgi([(cx - R * 0.74, cy - R * 0.50), (cx - R * 0.30, cy - R * 0.86), (cx + R * 0.26, cy - R * 0.88)], 0.8) * tv.daire(cx, cy, R - 0.9), 0.6)
    return tv.bitir()


# ------------------------------------------------------------------ açıklama belgesi
def belge(toon):
    P = BELGE; pl, pt, pr, pb = P["pay"]; gw, gh = P["govde"]
    tv = Tuval(pl + gw + pr, pt + gh + pb, toon)
    taban = BORDO_TOON if toon else BORDO
    yal = YALDIZ_TOON if toon else YALDIZ
    x0, y0, x1, y1 = pl, pt, pl + gw, pt + gh
    kagit = tv.kutu(x0, y0, x1, y1, 1.2)
    if toon:
        c = np.zeros_like(tv.rgb) + np.array([255, 248, 226], np.float32)
        alt = ((tv.y > y1 - 4.5) | (tv.x > x1 - 3.5)).astype(np.float32)[..., None]
        c = c * (1 - alt) + np.array([226, 214, 196], np.float32) * alt
    else:
        r = rng(21)
        n = r.normal(0, 1, (tv.H, tv.W)).astype(np.float32)
        lif = 1 + 0.010 * bulanik(n, 0.7) / 0.4 + 0.012 * bulanik(n, 9) / 0.05 * 0.2
        g = 1.03 - 0.07 * (tv.y - y0) / gh
        c = FILDISI[None, None, :] * (lif * g)[..., None]
    tv.parca(kagit, c, kontur=1.2)
    # çift çerçeve: dışta kalın koyu yaldız, içte kılcal bordo
    def cerceve(ic, kal, renk, guc=1.0):
        m = np.clip(tv.kutu(x0 + ic, y0 + ic, x1 - ic, y1 - ic, 0.4) - tv.kutu(x0 + ic + kal, y0 + ic + kal, x1 - ic - kal, y1 - ic - kal, 0.2), 0, 1)
        tv.boya(m, renk, guc)
    cerceve(4.0, 1.5, yal * (0.80 if not toon else 0.92))
    cerceve(6.6, 0.6, taban * 0.9, 0.85)
    # köşe süsleri: küçük yaldız baklavalar
    for kx, ky in ((x0 + 4.75, y0 + 4.75), (x1 - 4.75, y0 + 4.75), (x0 + 4.75, y1 - 4.75)):
        b = 2.6
        tv.boya(tv.cokgen([(kx - b, ky), (kx, ky - b), (kx + b, ky), (kx, ky + b)]), taban * 0.9)
    # mühür: iki kısa kurdele kuyruğu + tırtıklı kırmızı mum mühür (sağ alt köşeye biner, kâğıttan taşar)
    R = P["muhur"]; mx, my = x1 - 13, y1 - 9
    for dx, egim, ton in ((-5.0, -2.6, 0.70), (4.0, 2.2, 0.86)):
        k = tv.cokgen([(mx + dx - 4, my), (mx + dx + 4, my), (mx + dx + 4 + egim, my + R + 10), (mx + dx + egim, my + R + 6.5), (mx + dx - 4 + egim, my + R + 10)])
        if not toon: tv.karart(bulanik(kaydir(k, 0.6 * T, 1.2 * T), 1.5) * kagit, 0.30)
        tv.parca(k, taban * ton, kontur=1.0)
    n = 16; nokta = []
    for i in range(n * 12):
        a = 2 * math.pi * i / (n * 12)
        r = R * (1 - 0.09 * (0.5 - 0.5 * math.cos(a * n)))
        nokta.append((mx + r * math.cos(a), my + r * math.sin(a)))
    m = tv.cokgen(nokta)
    d = np.hypot(tv.x - mx, tv.y - my) / R
    if toon:
        tv.karart(kaydir(m, 0, 2.2 * T) * kagit, 0.6)
        tv.parca(m, MUHUR * 1.04, kontur=1.1)
        tv.boya(tv.daire(mx, my, R * 0.70), MUHUR * 0.80)
        tv.boya(tv.daire(mx, my, R * 0.60), np.clip(MUHUR * 1.16 + 10, 0, 255))
    else:
        tv.karart(bulanik(kaydir(m, 0.5 * T, 1.6 * T), 2.2) * kagit, 0.42)
        yon = (-(tv.y - my) * 0.86 - (tv.x - mx) * 0.34) / R
        tv.boya(m, MUHUR[None, None, :] * (0.90 + 0.22 * yon - 0.12 * d * d)[..., None])
        tv.boya(tv.daire(mx, my, R * 0.70), MUHUR[None, None, :] * (0.72 - 0.16 * yon)[..., None])      # basılmış halka (içe eğimli)
        tv.boya(tv.daire(mx, my, R * 0.62), MUHUR[None, None, :] * (0.96 + 0.16 * yon)[..., None])
        tv.aydinlat(bulanik(tv.cizgi([(mx - R * 0.70, my - R * 0.42), (mx - R * 0.28, my - R * 0.80)], 0.9), 0.5), 0.45, (255, 214, 196))
    # mühürün ortasında küçük yıldız (kabartma)
    yildiz = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5; r = R * (0.40 if i % 2 == 0 else 0.17)
        yildiz.append((mx + r * math.cos(a), my + r * math.sin(a)))
    ym = tv.cokgen(yildiz)
    if not toon: tv.aydinlat(kaydir(ym, 0, 0.5 * T), 0.30, (255, 200, 180))
    tv.boya(ym, MUHUR * (0.62 if not toon else 0.66))
    return tv.bitir()


# ------------------------------------------------------------------ başlık süsü: küçük yaldız yıldız + iki nokta
def sus(toon):
    w, h = SUS["boy"]
    tv = Tuval(w, h, toon)
    yal = np.array([255, 226, 150], np.float32) if toon else np.array([250, 218, 136], np.float32)
    cx, cy, R = 14.5, 8.0, 6.2
    nokta = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5; r = R * (1.0 if i % 2 == 0 else 0.44)
        nokta.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    m = tv.cokgen(nokta)
    for x, r in ((5.2, 1.5), (1.6, 0.9)): m = np.maximum(m, tv.daire(x, cy + 0.6, r))
    # yazıyla aynı düzlemde boya (gölgesiz düşen gölge yerine ince koyu bordo alt gölge)
    golge = kaydir(m, 0, (1.0 if toon else 0.6) * T)
    tv.boya(golge, np.array([58, 10, 20], np.float32), 0.9 if toon else 0.7)
    c = yal[None, None, :] * (1.06 - 0.16 * (tv.y - (cy - R)) / (2 * R))[..., None] if not toon else yal
    tv.boya(m, c)
    return np.dstack([np.clip(tv.rgb, 0, 255), tv.a * 255]).round().astype(np.uint8)


# ------------------------------------------------------------------ parlama katmanları (üstüne gelince)
def parlak(rgba, guc=0.05):
    """Dokunun kendi şeklinde (gölgesi hariç: alfa > ~0.9) beyaz-sarı parlama: üstte güçlü, çapraz bir şerit daha parlak."""
    a = rgba[..., 3].astype(np.float32) / 255
    h, w = a.shape
    govde = np.clip((a - 0.86) / 0.12, 0, 1)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    serit = np.exp(-(((xx - w * 0.42) + (yy - h * 0.4) * 0.9) / (w * 0.10)) ** 2)
    g = govde * (guc * (0.55 + 0.45 * (1 - yy / h)) + 0.20 * serit)
    out = np.zeros((h, w, 4), np.float32)
    out[..., :3] = (255, 224, 170)
    out[..., 3] = np.clip(g, 0, 1) * 255
    return out.round().astype(np.uint8)


# ------------------------------------------------------------------ hepsi
def uret(secim=None):
    isler = []
    for toon in (False, True):
        ek = "_toon" if toon else ""
        isler += [("kurdele" + ek, lambda t=toon: kurdele(t)), ("geri_kurdele" + ek, lambda t=toon: geri(t)),
                  ("soru" + ek, lambda t=toon: soru(t)), ("belge" + ek, lambda t=toon: belge(t)), ("kurdele_sus" + ek, lambda t=toon: sus(t))]
    isler += [("geri_kurdele_parlak", lambda: parlak(geri(False))), ("soru_parlak", lambda: parlak(soru(False), 0.08))]
    for ad, f in isler:
        if secim and not any(s == ad or s + "_toon" == ad for s in secim): continue
        kaydet(f(), ad)


if __name__ == "__main__":
    uret(sys.argv[1:] or None)
    print("\nUSS değerleri (pay: USS pikseli, sol üst sağ alt; dilim: doku pikseli; -unity-slice-scale: 0.5px):")
    for ad, P in (("kurdele", KURDELE), ("geri_kurdele", GERI), ("belge", BELGE)):
        print("  %-13s gövde %s   pay %s   dilim %s" % (ad, P["govde"], P["pay"], P["dilim"]))
    print("  %-13s doku %s (USS)   kutu pay %s" % ("soru", SORU["boy"], SORU["pay"]))
    print("  %-13s doku %s (USS)" % ("kurdele_sus", SUS["boy"]))
