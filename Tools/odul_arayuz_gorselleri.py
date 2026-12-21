# Kurye Tycoon · ödül duvarının arayüz dokuları (u371). Repo kökünden: python3 Tools/odul_arayuz_gorselleri.py
# Gerekenler: numpy, Pillow, opencv-python. Çıktı: Resources/UI/OdulArayuz/*.png (klasik) ve *_toon.png (toon çizim).
# Görünüm: Resources/UI/Arayuz/OdulDuvari.uss / OdulDuvariToon.uss; ağaç: Scripts/UI/Arayuz/UiAlbum.cs (OdPerdeKur, OdOdakKur).
#
# Hepsi 2x ölçekte (USS'te -unity-slice-scale: 0.5px) ve 9 dilimli: köşeler (vida, pah, kıvrık köşe, gönye birleşimi) sabit
# kalır, orta bantlar esner. Gölge dokuya gömülü: doku öğesi asıl kutunun dışına PAY kadar taşar (USS'te eksi kenar boşluğu).
# Aşağıdaki PAY ve DILIM değerleri USS'tekilerle aynı olmalı (betik sonunda tabloyu yazar).
#   Üst kısım:  tabela (elle boyanmış eski ahşap tabela, iki vida)   etiket (tabelanın altına zımbalı kraft şerit)
#               geri (kraft karton etiket)   geri_ip (çivi + sicim + kuşgözü; sabit boy)
#               not (duvara bantlı not kâğıdı; sağ alt köşesi kalkık)   bant (kâğıt bant parçası; sabit boy)
#   Yakın görünümün paneli (ödülün çerçevesinde): panel_ceviz / _yaldiz / _abanoz / _mese (çerçeve > altın çıta > paspartu >
#               fildişi kâğıt), panel_plaket (cilalı ceviz kaide > vidalı fırçalanmış pirinç > fildişi kakma), panel_madalya_
#               grafik / _ay / _bayrak (kurdele kumaşı > metal halka > kâğıt), isimlik (plaketin pirinç isimliği).
# Yöntem: her doku için renk (albedo) + yükseklik haritası kurulur, üstten gelen floresan ışığıyla (hafif soldan) aydınlatılır
# (yayınık + parlama); toon'da aynı şekil düz tonlara (gölge / orta / ışık) yuvarlanır, malzeme sınırlarına ve dış kenara
# lacivert kontur çekilir. Renkler OdulDuvari.uss'teki (Blender malzemelerinden alınmış) u370 değerleri.
import math, os, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw

KOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Resources", "UI", "OdulArayuz")
LACIVERT = np.array([14, 12, 36], np.float32)          # toon kontur
TOON_GOLGE = np.array([26, 22, 66], np.float32)        # toon düşen gölge
ISIK = np.array([-0.30, -0.74, 0.60], np.float32)      # ışık yönü (x sağa, y aşağı, z izleyene): üstten, hafif soldan
ISIK /= np.linalg.norm(ISIK)

# ------------------------------------------------------------------ yardımcılar
def rng(tohum): return np.random.default_rng(tohum)

def gurultu(h, w, sx, sy, tohum):
    """Ortalaması 0, sapması 1 olan yumuşak gürültü; sx / sy: yatay / dikey bulanıklık (lif için sx >> sy)."""
    n = rng(tohum).normal(0, 1, (h, w)).astype(np.float32)
    if sx > 0.05 or sy > 0.05:
        n = cv2.GaussianBlur(n, (0, 0), sigmaX=max(sx, 0.05), sigmaY=max(sy, 0.05), borderType=cv2.BORDER_REFLECT)
    return (n - n.mean()) / (n.std() + 1e-6)

def izgara(h, w):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    return yy + 0.5, xx + 0.5

def sdf_kutu(yy, xx, x0, y0, x1, y1, r=0.0):
    """Yuvarlak köşeli dikdörtgene işaretli uzaklık (içeride eksi)."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    qx = np.abs(xx - cx) - ((x1 - x0) / 2 - r)
    qy = np.abs(yy - cy) - ((y1 - y0) / 2 - r)
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r

def ortu(d, yumusak=1.0):
    """Uzaklıktan kenarı yumuşatılmış örtü (d < 0 içerisi)."""
    return np.clip(0.5 - d / yumusak, 0, 1)

def bulanik(a, s):
    return cv2.GaussianBlur(a, (0, 0), sigmaX=s, sigmaY=s, borderType=cv2.BORDER_REPLICATE) if s > 0.05 else a

def kaydir(a, dx, dy):
    m = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(a, m, (a.shape[1], a.shape[0]), flags=cv2.INTER_LINEAR, borderValue=0)

def duz(h, w, c):
    return np.zeros((h, w, 3), np.float32) + np.array(c, np.float32)

def kar(a, b, t):
    """a ile b'yi t örtüsüyle karıştırır (t: HxW ya da sayı)."""
    if isinstance(t, np.ndarray) and t.ndim == 2 and (np.ndim(a) in (1, 3) or np.ndim(b) in (1, 3)): t = t[..., None]
    return a * (1 - t) + b * t

def ahsap(h, w, tohum, yatay=True, olcek=1.0):
    """Ahşap damarı: (renk çarpanı, yükseklik). Halkalar eğri bir alanın sinüsü; üstünde uzun lifler, gözenekler, lekeler."""
    if not yatay:
        m, y = ahsap(w, h, tohum, True, olcek)
        return np.ascontiguousarray(m.T), np.ascontiguousarray(y.T)
    yy, xx = izgara(h, w)
    egri = gurultu(h, w, 110 * olcek, 16 * olcek, tohum + 1) * 7 * olcek + gurultu(h, w, 34 * olcek, 5 * olcek, tohum + 2) * 1.6 * olcek
    egri += xx * 0.012 * math.sin(tohum)                                   # damar hafif eğik
    faz = (yy + egri) * 2 * math.pi / (12.5 * olcek) + gurultu(h, w, 70 * olcek, 9 * olcek, tohum + 3) * 1.8
    halka = (0.5 + 0.5 * np.sin(faz)) ** 2.6                               # ince koyu yıl halkaları
    lif = gurultu(h, w, 30 * olcek, 0.7, tohum + 4)
    lif2 = gurultu(h, w, 10 * olcek, 0.45, tohum + 5)
    leke = gurultu(h, w, 80 * olcek, 26 * olcek, tohum + 6)
    goz = (rng(tohum + 7).random((h, w)) > 0.9962).astype(np.float32)
    goz = np.clip(cv2.GaussianBlur(goz, (0, 0), sigmaX=4.0 * olcek, sigmaY=0.45) * 22, 0, 1)   # kısa koyu gözenek çizikleri
    m = 1.0 - 0.17 * halka + 0.060 * lif + 0.045 * lif2 + 0.065 * leke - 0.14 * goz
    y = -0.35 * halka + 0.25 * lif - 0.6 * goz
    return m.astype(np.float32), y.astype(np.float32)

def kagit_lifi(h, w, tohum, guc=1.0):
    """Kâğıt / karton lifi: ince tane + bulutlanma + seyrek kısa lifler (çarpan)."""
    m = 1 + guc * (0.012 * gurultu(h, w, 0.6, 0.6, tohum) + 0.012 * gurultu(h, w, 2.2, 2.2, tohum + 1) + 0.012 * gurultu(h, w, 14, 14, tohum + 2))
    r = rng(tohum + 3)
    im = Image.new("L", (w, h), 128)
    d = ImageDraw.Draw(im)
    for _ in range(int(h * w / 900)):
        x, y = r.uniform(0, w), r.uniform(0, h); a = r.uniform(0, math.pi); L = r.uniform(4, 13)
        d.line([(x, y), (x + math.cos(a) * L, y + math.sin(a) * L)], fill=int(128 + r.choice([-1, 1]) * r.uniform(10, 34)), width=1)
    lif = (np.asarray(im, np.float32) - 128) / 128
    return (m + guc * 0.10 * bulanik(lif, 0.6)).astype(np.float32)

def aydinlat(renk, yuk, ortam=0.30, yayinik=0.70, parlama=0.0, us=24.0, parlama_renk=(255, 246, 220), kabartma=1.0):
    """Renk + yükseklikten ışıklı görüntü. Düz yüzey = renk; ışığa dönük eğim açılır, ters eğim koyulaşır; parlama: HxW ya da sayı."""
    gy, gx = np.gradient(yuk * kabartma)
    nz = 1.0 / np.sqrt(gx * gx + gy * gy + 1.0)
    nx, ny = -gx * nz, -gy * nz
    nl = np.clip(nx * ISIK[0] + ny * ISIK[1] + nz * ISIK[2], 0, None) / ISIK[2]
    c = renk * (ortam + yayinik * nl)[..., None]
    yari = ISIK + np.array([0, 0, 1], np.float32); yari /= np.linalg.norm(yari)
    s = np.clip(nx * yari[0] + ny * yari[1] + nz * yari[2], 0, 1) ** us
    s0 = float(yari[2] ** us)                                              # düz yüzeyin parlaması: çıkarılır (yalnız eğimler parlar)
    s = np.clip(s - s0, 0, None) / max(1e-4, 1 - s0)
    c = c + np.array(parlama_renk, np.float32) * (s * parlama)[..., None]
    return c, nl

def toonla(renk_duz, yuk, kabartma=1.0, alt=0.80, ust=1.13, esik=(0.86, 1.16)):
    """Düz renkleri üç tona yuvarlar: ışığa ters eğim gölge (laciverte çekilir), dönük eğim açık ton."""
    gy, gx = np.gradient(bulanik(yuk, 0.8) * kabartma)
    nz = 1.0 / np.sqrt(gx * gx + gy * gy + 1.0)
    nl = np.clip(-gx * nz * ISIK[0] - gy * nz * ISIK[1] + nz * ISIK[2], 0, None) / ISIK[2]
    golge = ortu(nl - esik[0], 0.03); acik = 1 - ortu(nl - esik[1], 0.03)
    koyu = renk_duz * alt * 0.88 + TOON_GOLGE * 0.12
    c = kar(renk_duz, koyu, golge)
    return kar(c, np.clip(renk_duz * ust + 6, 0, 255), acik)

def kontur(c, alfa, mat, dis=3.0, ic=1.6, ic_guc=0.60):
    """Toon: malzeme sınırlarına ince, dış kenara kalın lacivert çizgi. mat: tam sayı malzeme haritası."""
    m8 = mat.astype(np.uint8)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    sinir = (cv2.dilate(m8, k) != cv2.erode(m8, k)).astype(np.float32)
    sinir = np.clip(bulanik(sinir, ic * 0.5) * 1.8, 0, 1) * ic_guc
    c = kar(c, LACIVERT, sinir)
    a8 = (alfa > 0.5).astype(np.uint8)
    kd = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(dis) * 2 + 1, int(dis) * 2 + 1))
    kenar = np.clip(bulanik((a8 - cv2.erode(a8, kd)).astype(np.float32), 0.6) * 1.5, 0, 1)
    return kar(c, LACIVERT, kenar)

def golge(alfa, dx, dy, s, guc):
    return np.clip(bulanik(kaydir(alfa, dx, dy), s) * guc, 0, 1)

def birlestir(rgb, alfa, golgeler, golge_renk=(14, 10, 6)):
    """Öndeki resim + arkasındaki gölge katmanları → RGBA (düz alfa)."""
    g = np.zeros_like(alfa)
    for x in golgeler: g = 1 - (1 - g) * (1 - x)
    a = alfa + g * (1 - alfa)
    out = (rgb * alfa[..., None] + np.array(golge_renk, np.float32) * (g * (1 - alfa))[..., None]) / np.maximum(a, 1e-5)[..., None]
    return np.dstack([out, a * 255])

def ustune(alt, ust):
    """RGBA üstüne RGBA (ikisi de düz alfa, 0–255)."""
    ua = ust[..., 3:4] / 255; aa = alt[..., 3:4] / 255
    a = ua + aa * (1 - ua)
    rgb = (ust[..., :3] * ua + alt[..., :3] * aa * (1 - ua)) / np.maximum(a, 1e-5)
    return np.dstack([rgb, a * 255])

def kaydet(rgba, ad):
    os.makedirs(KOK, exist_ok=True)
    yol = os.path.join(KOK, ad + ".png")
    Image.fromarray(np.clip(rgba + 0.5, 0, 255).astype(np.uint8), "RGBA").save(yol, optimize=True)
    print("yazıldı: Resources/UI/OdulArayuz/%s.png  %dx%d  %d KB" % (ad, rgba.shape[1], rgba.shape[0], os.path.getsize(yol) // 1024))

def cokgen(h, w, noktalar, ss=4):
    im = Image.new("L", (w * ss, h * ss), 0)
    ImageDraw.Draw(im).polygon([(x * ss, y * ss) for x, y in noktalar], fill=255)
    return np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255

def cizgiler(h, w, liste, kalinlik, ss=4):
    """liste: [(noktalar), ...] çoklu çizgi; kenarı yumuşak örtü döner."""
    im = Image.new("L", (w * ss, h * ss), 0)
    d = ImageDraw.Draw(im)
    for pts in liste:
        d.line([(x * ss, y * ss) for x, y in pts], fill=255, width=max(1, int(round(kalinlik * ss))), joint="curve")
    return np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255

def vida(c, alfa, cx, cy, r, aci, toon, metal=(168, 172, 172), pas=True):
    """Yarıklı vida başı (yerinde çizer): çevresinde havşa gölgesi, bombeli baş, yarık, üstte parıltı; altında pas akıntısı."""
    h, w = alfa.shape
    yy, xx = izgara(h, w)
    d = np.hypot(xx - cx, yy - cy)
    metal = np.array(metal, np.float32)
    if pas and not toon:                                                   # pas / kir akıntısı: vidanın altından aşağı
        ak = np.exp(-((xx - cx) / (r * 0.75)) ** 2) * np.clip((yy - cy) / (r * 5.0), 0, 1) * np.clip(1 - (yy - cy) / (r * 5.0), 0, 1) * 4
        c[:] = kar(c, np.array([92, 58, 32], np.float32), np.clip(ak, 0, 1) * 0.30 * alfa)
    if toon:
        c[:] = kar(c, LACIVERT, ortu(d - r - 1.6))
        bas = ortu(d - r)
        govde = kar(metal * 1.06, metal * 0.74, ortu((yy - cy) - r * 0.15, 1.0))
        c[:] = kar(c, np.clip(govde, 0, 255), bas)
        ca, sa = math.cos(aci), math.sin(aci)
        yar = ortu(np.abs(-(xx - cx) * sa + (yy - cy) * ca) - 1.3) * ortu(np.abs((xx - cx) * ca + (yy - cy) * sa) - r * 0.82)
        c[:] = kar(c, LACIVERT, yar)
        return
    c[:] = kar(c, c * 0.45, ortu(d - r - 2.2, 3.0) * 0.75)                 # havşa: başın çevresinde koyu halka
    bas = ortu(d - r)
    egim = (-(xx - cx) * ISIK[0] - (yy - cy) * ISIK[1]) / r               # ışığa dönük yan açık
    govde = metal * (0.80 + 0.34 * np.clip(egim, -1, 1) * np.clip(d / r, 0, 1) ** 1.5 + 0.10 * (1 - np.clip(d / r, 0, 1)))[..., None]
    govde = kar(govde, govde * 0.72, ortu(r - 1.6 - d, 1.2) * 0.0 + (np.abs(d - (r - 0.9)) < 0.9) * 0.35)   # kenar pahı
    c[:] = kar(c, np.clip(govde, 0, 255), bas)
    ca, sa = math.cos(aci), math.sin(aci)
    u = (xx - cx) * ca + (yy - cy) * sa; v = -(xx - cx) * sa + (yy - cy) * ca
    yar = ortu(np.abs(v) - 1.25, 0.9) * ortu(np.abs(u) - r * 0.84)
    c[:] = kar(c, metal * 0.22, yar * 0.92)
    c[:] = kar(c, metal * 1.25, ortu(np.abs(v - 1.9) - 0.5, 0.8) * ortu(np.abs(u) - r * 0.8) * bas * 0.45)   # yarığın ışık alan dudağı
    par = np.exp(-(((xx - cx + r * 0.30) / (r * 0.34)) ** 2 + ((yy - cy + r * 0.42) / (r * 0.24)) ** 2))
    c[:] = np.clip(c + 70 * (par * bas)[..., None], 0, 255)

# ------------------------------------------------------------------ üst kısım: tabela
TABELA = dict(pay=(24, 16, 24, 36), govde=(360, 96), dilim=(100, 56, 100, 76))

def tabela(toon):
    pl, pt, pr, pb = TABELA["pay"]; gw, gh = TABELA["govde"]
    w, h = gw + pl + pr, gh + pt + pb
    yy, xx = izgara(h, w)
    x0, y0, x1, y1 = pl, pt, pl + gw, pt + gh
    d = sdf_kutu(yy, xx, x0, y0, x1, y1, 5.0)
    if not toon:                                                           # kenar düzensiz, bir iki yerinden çentikli (eski tahta)
        d = d + 0.55 * gurultu(h, w, 7, 5, 11) + 0.30 * gurultu(h, w, 1.5, 1.5, 12)
        for cx, cy, r in ((x0 + 31, y1 + 1, 5.5), (x1 - 52, y0 - 1.5, 4.5), (x1 + 1, y1 - 20, 4.0)):
            d = np.maximum(d, r - np.hypot((xx - cx) * 0.55, yy - cy))
    alfa = ortu(d)
    ic = -d                                                                # kenardan içeri uzaklık
    dam, dyuk = ahsap(h, w, 21, True, 1.0)
    # çizgi: elle çekilmiş krem çerçeve (kenardan 13–16 px içeride; kalınlığı ve yeri hafif oynar)
    oynak = 0.0 if toon else 0.9 * gurultu(h, w, 26, 26, 31)
    dc = sdf_kutu(yy, xx, x0 + 14, y0 + 13, x1 - 14, y1 - 13, 3.0) + oynak
    cizgi = ortu(np.abs(dc) - (1.5 if toon else 1.25 + 0.3 * gurultu(h, w, 18, 18, 32)), 0.9)
    if toon:
        yesil = duz(h, w, (46, 66, 60))
        c = yesil.copy()
        # düz boyalı damar: birkaç koyu fırça çizgisi ve üstte açık ton bandı
        r = rng(5); lst = []
        for i in range(7):
            y = y0 + 14 + r.uniform(0, gh - 28); x = x0 + 30 + r.uniform(0, gw - 140); L = r.uniform(40, 110)
            lst.append([(x + t * L, y + 1.6 * math.sin(t * 3 + i)) for t in np.linspace(0, 1, 9)])
        c = kar(c, np.array([36, 53, 49], np.float32), cizgiler(h, w, lst, 2.0) * 0.9)
        c = kar(c, np.array([58, 82, 74], np.float32), ortu(yy - (y0 + 9 + 1.5 * np.sin(xx * 0.05)), 1.0) * ortu(d + 4))
        c = kar(c, np.array([34, 49, 46], np.float32), ortu((y1 - 9) - yy, 1.0))                 # altta gölge bandı (tahtanın kalınlığı)
        c = kar(c, np.array([255, 244, 214], np.float32), cizgi * 0.92)
        # boyası dökülmüş köşe ve kenar pulları: düz ahşap tonu, koyu ince kenarlı
        pullar = np.zeros((h, w), np.float32)
        for px_, py_, rx, ry in ((x0 + 6, y1 - 5, 15, 8), (x1 - 8, y0 + 5, 13, 7), (x0 + 118, y0 + 2, 17, 4.5), (x1 - 96, y1 - 2, 21, 5), (x0 + 3, y0 + 30, 5, 10), (x1 - 3, y1 - 34, 5, 9)):
            pullar = np.maximum(pullar, ortu(np.hypot((xx - px_) / rx, (yy - py_) / ry) * min(rx, ry) - min(rx, ry) + 0.12 * min(rx, ry) * np.sin(xx * 0.9 + yy * 0.7), 1.0))
        c = kar(c, np.array([30, 44, 42], np.float32), np.clip(bulanik(pullar, 1.2) * 2.4, 0, 1) * 0.8)
        c = kar(c, np.array([206, 164, 110], np.float32), pullar)
        mat = np.where(d < 0, 1, 0)
        c = kontur(c, alfa, mat, dis=3.0)
        for cx, a in ((x0 + 34, 0.6), (x1 - 34, -0.35)): vida(c, alfa, cx, (y0 + y1) / 2, 7.5, a, True, metal=(184, 184, 232))
        g = golge(alfa, 0, 9, 1.6, 0.42)
        return birlestir(c, alfa, [g], TOON_GOLGE)
    # --- klasik: çıplak ahşap + üstünde aşınmış yeşil boya
    ham = duz(h, w, (168, 142, 106)) * dam[..., None]
    ham = ham * (1 + 0.05 * gurultu(h, w, 40, 12, 22))[..., None]
    firca = 1 + 0.045 * gurultu(h, w, 46, 1.6, 23) + 0.030 * gurultu(h, w, 12, 0.9, 24) + 0.03 * gurultu(h, w, 30, 30, 25)
    boya = duz(h, w, (56, 72, 64)) * (firca * (0.80 + 0.20 * dam))[..., None]                   # damar boyanın altından belli olur
    # boyanın döküldüğü yerler: kenarlar, köşeler, damar boyunca çizikler, tek tük pul
    asinma = np.clip((5.0 - ic) / 5.0, 0, 1) * 1.0 + 0.40 * gurultu(h, w, 9, 3, 26) + 0.25 * gurultu(h, w, 1.4, 1.0, 27) - 0.62
    kose = np.clip(1 - np.minimum(np.hypot(xx - x0, yy - y1), np.hypot(xx - x1, yy - y0)) / 26, 0, 1)   # sol alt + sağ üst köşe daha yıpranmış
    asinma += 0.9 * kose
    pul = gurultu(h, w, 12, 2.6, 28) * 0.5 + gurultu(h, w, 3, 1.2, 29) * 0.3 - 1.42                       # yüzeyde seyrek pul pul dökülme
    cizik = np.clip(gurultu(h, w, 40, 0.6, 30) - 2.75, 0, 1) * 3
    dokuk = np.clip(np.maximum.reduce([asinma, pul, cizik]) * 3.5, 0, 1)
    c = kar(boya, ham * 0.96, dokuk)
    c = kar(c, np.array([226, 212, 176], np.float32) * (0.94 + 0.06 * firca)[..., None], cizgi * (1 - dokuk) * np.clip(0.80 + 0.25 * gurultu(h, w, 5, 2, 33), 0, 1))
    # kir: alt kenarda ve köşelerde koyuluk, yüzeyde bulanık lekeler
    kir = np.clip(0.5 * gurultu(h, w, 22, 14, 34) + 0.25, 0, 1) * 0.10 + np.clip(1 - (y1 - yy) / 16, 0, 1) * 0.16 + np.clip(1 - ic / 7, 0, 1) * 0.10
    c = c * (1 - kir)[..., None]
    yuk = np.clip(ic / 3.2, 0, 1) ** 0.6 * 2.6 + 0.40 * dyuk * (0.35 + 0.65 * dokuk) + 0.28 * bulanik(1 - dokuk, 0.8) + 0.15 * cizgi * (1 - dokuk)
    c, nl = aydinlat(c, bulanik(yuk, 0.6), ortam=0.36, yayinik=0.64, parlama=0.10, us=18, kabartma=1.2)
    c = c * (1.07 - 0.17 * np.clip((yy - y0) / gh, 0, 1))[..., None]                              # floresan üstte: üst açık, alt loş
    for cx, a in ((x0 + 34, 0.6), (x1 - 34, -0.35)): vida(c, alfa, cx, (y0 + y1) / 2, 7.5, a, False)
    return birlestir(np.clip(c, 0, 255), alfa, [golge(alfa, 0, 11, 9, 0.50), golge(alfa, 0, 3.5, 2.5, 0.42)])

# ------------------------------------------------------------------ üst kısım: kraft etiket (özet) ve Geri etiketi
ETIKET = dict(pay=(10, 6, 10, 14), govde=(200, 48), dilim=(52, 28, 52, 34))
GERI = dict(pay=(16, 12, 16, 26), govde=(180, 76), dilim=(50, 36, 50, 50))
IP = dict(boy=(96, 84), civi=(48, 12), kusgozu=(48, 66))

def kraft(h, w, taban, tohum, toon):
    if toon: return duz(h, w, taban)
    m = kagit_lifi(h, w, tohum, 1.6) * (1 + 0.035 * gurultu(h, w, 9, 1.4, tohum + 9) + 0.03 * gurultu(h, w, 26, 20, tohum + 10))
    return duz(h, w, taban) * m[..., None]

def etiket(toon):
    pl, pt, pr, pb = ETIKET["pay"]; gw, gh = ETIKET["govde"]
    w, h = gw + pl + pr, gh + pt + pb
    yy, xx = izgara(h, w)
    x0, y0, x1, y1 = pl, pt, pl + gw, pt + gh
    d = sdf_kutu(yy, xx, x0, y0, x1, y1, 1.5)
    if not toon: d = d + 0.55 * gurultu(h, w, 4, 4, 41) + 0.3 * gurultu(h, w, 1, 1, 42)
    alfa = ortu(d)
    c = kraft(h, w, (222, 186, 124) if toon else (188, 154, 104), 43, toon)
    if toon:
        c = kar(c, np.array([200, 160, 100], np.float32), ortu((y1 - 7) - yy, 1.0))
        c = kontur(c, alfa, np.where(d < 0, 1, 0), dis=2.0)
    else:
        c = c * (1 - 0.16 * np.clip(1 + d / 5, 0, 1) - 0.05 * np.clip((yy - y0) / gh, 0, 1))[..., None]   # kenarlar kirli / koyu
        c = c * (1 + 0.5 * (gurultu(h, w, 30, 1.0, 44) > 2.3) * -0.06)[..., None]                       # yatay ince kırışık
        yuk = np.clip(-d / 1.6, 0, 1) * 0.9 + 0.06 * gurultu(h, w, 1.2, 1.2, 45)
        c, _ = aydinlat(c, yuk, ortam=0.40, yayinik=0.60, kabartma=1.0)
    # zımba telleri: üst köşelerde, hafif eğik
    for cx, a in ((x0 + 17, -0.10), (x1 - 17, 0.14)):
        cy = y0 + 11
        tel = cizgiler(h, w, [[(cx - 7 * math.cos(a), cy - 7 * math.sin(a)), (cx + 7 * math.cos(a), cy + 7 * math.sin(a))]], 2.4)
        if toon:
            c = kar(c, LACIVERT, np.clip(bulanik(tel, 0.8) * 2.2, 0, 1)); c = kar(c, np.array([200, 200, 240], np.float32), tel * (bulanik(tel, 0.6) > 0.75))
        else:
            c = kar(c, c * 0.5, kaydir(bulanik(tel, 1.2), 0, 1.8) * 0.7)
            c = kar(c, np.array([186, 190, 192], np.float32), tel)
            c = kar(c, np.array([246, 248, 248], np.float32), kaydir(tel, 0, -0.8) * tel * 0.6)
    if toon: return birlestir(c, alfa, [golge(alfa, 0, 4, 1.0, 0.40)], TOON_GOLGE)
    return birlestir(np.clip(c, 0, 255), alfa, [golge(alfa, 0, 4, 3.0, 0.50), golge(alfa, 0, 1.5, 1.0, 0.35)])

def geri(toon):
    pl, pt, pr, pb = GERI["pay"]; gw, gh = GERI["govde"]
    w, h = gw + pl + pr, gh + pt + pb
    yy, xx = izgara(h, w)
    x0, y0, x1, y1 = pl, pt, pl + gw, pt + gh
    k = 17                                                                 # üst köşeler kesik (bagaj etiketi gibi)
    m = cokgen(h, w, [(x0 + k, y0), (x1 - k, y0), (x1, y0 + k), (x1, y1 - 3), (x1 - 3, y1), (x0 + 3, y1), (x0, y1 - 3), (x0, y0 + k)])
    if not toon:
        m = np.clip((bulanik(m, 1.0) + 0.05 * gurultu(h, w, 3, 3, 51) - 0.5) * 4 + 0.5, 0, 1)   # kesim kenarı hafif pürüzlü
    alfa = m
    ic = cv2.distanceTransform((alfa > 0.5).astype(np.uint8), cv2.DIST_L2, 5).astype(np.float32)
    c = kraft(h, w, (226, 188, 122) if toon else (182, 146, 96), 52, toon)
    # basılı ince çerçeve çizgisi (kenardan 9 px içeride)
    cer = ortu(np.abs(ic - 9.5) - (1.1 if toon else 0.8), 0.8) * (ic > 3)
    if toon:
        c = kar(c, np.array([204, 160, 96], np.float32), ortu((y1 - 10) - yy, 1.0))
        c = kar(c, np.array([150, 104, 56], np.float32), cer * 0.9)
        c = kontur(c, alfa, (alfa > 0.5).astype(np.int32), dis=3.0)
        return birlestir(c, alfa, [golge(alfa, 0, 7, 1.4, 0.42)], TOON_GOLGE)
    c = kar(c, np.array([96, 66, 40], np.float32), cer * np.clip(0.55 + 0.3 * gurultu(h, w, 6, 6, 53), 0, 1))
    # yıpranma: kenarlarda açılan lif (kartonun kesiği), parmak izi kiri, sol alt köşede kat izi
    c = kar(c, np.array([214, 186, 142], np.float32), np.clip(1 - ic / 2.2, 0, 1) * 0.55)
    c = c * (1 - 0.10 * np.clip(0.5 + 0.5 * gurultu(h, w, 20, 16, 54), 0, 1) * np.clip(1 - ic / 26, 0, 1) - 0.07 * np.clip((yy - y0) / gh, 0, 1))[..., None]
    kat = cizgiler(h, w, [[(x0 - 2, y1 - 19), (x0 + 22, y1 + 2)]], 1.6)
    yuk = np.clip(ic / 2.4, 0, 1) * 1.6 + 0.05 * gurultu(h, w, 1.1, 1.1, 55) + 0.06 * gurultu(h, w, 5, 1.2, 56) - 0.9 * bulanik(kat, 1.0)
    c, _ = aydinlat(c, yuk, ortam=0.38, yayinik=0.62, kabartma=1.2)
    c = c * (1.04 - 0.10 * np.clip((yy - y0) / gh, 0, 1))[..., None]
    return birlestir(np.clip(c, 0, 255), alfa, [golge(alfa, 0, 9, 6.5, 0.48), golge(alfa, 0, 3, 2.0, 0.36)])

def geri_ip(toon):
    """Çivi, çividen kuşgözüne inen sicim ilmeği ve kartondaki metal kuşgözü (sabit boy; kartın üst ortasına biner)."""
    w, h = IP["boy"]; cx, cy = IP["civi"]; kx, ky = IP["kusgozu"]
    yy, xx = izgara(h, w)
    c = np.zeros((h, w, 3), np.float32); alfa = np.zeros((h, w), np.float32)
    def koy(renk, a):
        nonlocal c, alfa
        yeni = a + alfa * (1 - a)
        c = (np.array(renk, np.float32) * a[..., None] + c * (alfa * (1 - a))[..., None]) / np.maximum(yeni, 1e-5)[..., None] if np.ndim(renk) == 1 \
            else (renk * a[..., None] + c * (alfa * (1 - a))[..., None]) / np.maximum(yeni, 1e-5)[..., None]
        alfa = yeni
    dk = np.hypot(xx - kx, yy - ky)
    # kuşgözü: metal halka, ortası delik (arkadaki duvarın gölgesi)
    if toon:
        koy(LACIVERT, ortu(dk - 11.5)); koy((206, 206, 244), ortu(dk - 9.5)); koy(LACIVERT, ortu(dk - 5.5)); koy((70, 62, 112), ortu(dk - 4.0))
    else:
        koy((40, 28, 16), ortu(dk - 11.5, 2.5) * 0.45)
        egim = (-(xx - kx) * ISIK[0] - (yy - ky) * ISIK[1]) / 9.5
        halka = duz(h, w, (158, 160, 158)) * (0.86 + 0.34 * np.clip(egim, -1, 1) * np.sign(dk - 7.2) * -1 * 0 + 0.30 * np.clip(egim, -1, 1))[..., None]
        koy(np.clip(halka, 0, 255), ortu(dk - 9.5))
        koy((38, 30, 24), ortu(dk - 5.0))
        koy((78, 66, 52), ortu(np.hypot(xx - kx, yy - ky - 1.8) - 3.2) * 0.8)
    # sicim: çividen iki kol iner, kuşgözünden geçer (ilmek); burgulu
    sol = [(cx - 1.5, cy + 2), (cx - 4.5, (cy + ky) / 2), (kx - 2.5, ky - 1)]
    sag = [(cx + 1.5, cy + 2), (cx + 5.0, (cy + ky) / 2), (kx + 2.5, ky - 1)]
    ip = cizgiler(h, w, [sol, sag], 3.0)
    if toon:
        koy(LACIVERT, np.clip(bulanik(ip, 1.0) * 2.4, 0, 1)); koy((236, 214, 170), ip * (bulanik(ip, 0.7) > 0.7))
    else:
        koy((20, 14, 8), kaydir(bulanik(ip, 1.6), 2.0, 3.0) * 0.40)
        burgu = 0.86 + 0.14 * np.sin((yy + xx * 0.6) * 1.9)
        govde = duz(h, w, (196, 168, 122)) * (burgu * (0.92 + 0.10 * gurultu(h, w, 0.8, 0.8, 61)))[..., None]
        koy(govde, ip)
        koy((120, 96, 64), ip * np.clip(bulanik(ip, 0.9) * -2.2 + 1.9, 0, 1) * 0.5)                 # sicimin gölgeli kenarı
    # çivi: duvara çakılı çelik çivi başı
    dc = np.hypot(xx - cx, yy - cy)
    if toon:
        koy(LACIVERT, ortu(dc - 8.5)); koy((206, 206, 244), ortu(dc - 6.5)); koy((255, 255, 255), ortu(np.hypot(xx - cx + 2, yy - cy + 2.2) - 2.0))
        g = golge(alfa, 0, 5, 1.2, 0.40) * (yy < ky - 16)
        return birlestir(c, alfa, [g], TOON_GOLGE)
    koy((20, 14, 8), ortu(np.hypot(xx - cx - 1.5, yy - cy - 4.5) - 7.5, 5.0) * 0.50)
    egim = (-(xx - cx) * ISIK[0] - (yy - cy) * ISIK[1]) / 6.5
    bas = duz(h, w, (150, 152, 150)) * (0.82 + 0.36 * np.clip(egim, -1, 1) + 0.08 * gurultu(h, w, 0.7, 0.7, 62))[..., None]
    koy(np.clip(bas, 0, 255), ortu(dc - 6.5))
    koy((250, 250, 244), np.exp(-(((xx - cx + 1.8) / 2.2) ** 2 + ((yy - cy + 2.4) / 1.6) ** 2)) * 0.75 * ortu(dc - 6.0))
    return np.dstack([np.clip(c, 0, 255), alfa * 255])

# ------------------------------------------------------------------ üst kısım: not kâğıdı ve bant
NOT = dict(pay=(22, 12, 18, 32), govde=(400, 120), dilim=(76, 46, 108, 86))
BANT = dict(boy=(132, 44))

def not_kagidi(toon):
    pl, pt, pr, pb = NOT["pay"]; gw, gh = NOT["govde"]
    w, h = gw + pl + pr, gh + pt + pb
    yy, xx = izgara(h, w)
    x0, y0, x1, y1 = pl, pt, pl + gw, pt + gh
    kc = 30                                                                # sağ alt köşe kalkık: köşe içeri kavisli kesik
    pts = [(x0, y0 + 1), (x1 - 1, y0), (x1 + 1, y1 - kc)]
    for i in range(10):
        a = i / 9
        pts.append((x1 + 1 - kc * 0.55 * a * a, y1 - kc + kc * 0.9 * math.sin(a * math.pi / 2)))
    pts += [(x1 - kc * 0.6, y1 - 1), (x0 + 1, y1 + 1)]
    m = cokgen(h, w, pts)
    if not toon:
        m = np.clip((bulanik(m, 0.9) + 0.035 * gurultu(h, w, 4, 4, 71) - 0.5) * 4.5 + 0.5, 0, 1)
    alfa = m
    ic = cv2.distanceTransform((alfa > 0.5).astype(np.uint8), cv2.DIST_L2, 5).astype(np.float32)
    kd = np.clip(1 - np.hypot((xx - x1) / 110.0, (yy - y1) / 64.0), 0, 1)                         # kalkık köşenin etki alanı
    if toon:
        c = duz(h, w, (255, 236, 132))
        sinir = y1 - 12 - 22 * np.clip((xx - x0 - gw * 0.55) / (gw * 0.45), 0, 1) ** 2            # alt gölge bandı, sağ altta genişler
        c = kar(c, np.array([236, 198, 92], np.float32), ortu(sinir - yy, 1.0))
        c = kar(c, np.array([255, 248, 184], np.float32), ortu(np.abs(yy - sinir + 1.5) - 1.2, 0.8))
        c = kar(c, np.array([246, 224, 116], np.float32), ortu(yy - (y0 + 15), 1.0))             # üstte bir ton koyu şerit (bandın altı)
        k8 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)); a8 = (alfa > 0.5).astype(np.uint8)
        kenar = np.clip(bulanik((a8 - cv2.erode(a8, k8)).astype(np.float32), 0.6) * 1.5, 0, 1)
        c = kar(c, LACIVERT, kenar)
        g = golge(alfa, -5, 9, 1.4, 0.40)
        return birlestir(c, alfa, [g], TOON_GOLGE)
    c = duz(h, w, (226, 208, 160)) * kagit_lifi(h, w, 72, 1.0)[..., None]
    isik = 1.03 - 0.07 * np.clip((yy - y0) / gh, 0, 1) - 0.03 * np.clip((x1 - xx) / gw, 0, 1) * 0
    isik = isik * (1 - 0.11 * np.clip((yy - (y1 - 30)) / 30, 0, 1) ** 1.6) * (1 - 0.12 * kd ** 1.5)   # alt kenar hafif kalkık: koyulaşır
    isik = isik * (1 - 0.10 * np.clip(1 - ic / 1.6, 0, 1))                                          # kâğıdın kalınlığı: ince koyu kenar
    isik = isik * (1 - 0.05 * np.clip(1 - ic / 22, 0, 1) ** 2)                                      # kenarlarda hafif kararma
    # kırışıklar: yalnız köşe dilimlerinin içinde (orta bantlar esnerken bozulmasın)
    kr = cizgiler(h, w, [[(x0 + 8, y0 + 26), (x0 + 30, y0 + 14), (x0 + 52, y0 + 8)],
                         [(x1 - 84, y1 - 8), (x1 - 52, y1 - 30), (x1 - 34, y1 - 60)],
                         [(x0 + 10, y1 - 30), (x0 + 40, y1 - 14)]], 2.0)
    yuk = bulanik(kr, 2.0) * 3.0 + 0.035 * gurultu(h, w, 1.0, 1.0, 73)
    c, _ = aydinlat(c * isik[..., None], yuk, ortam=0.42, yayinik=0.58, kabartma=1.0)
    c[..., 2] *= 0.985
    g1 = golge(alfa, -6, 11, 7, 0.50); g2 = golge(alfa, -2, 3, 2, 0.30)
    return birlestir(np.clip(c, 0, 255), alfa, [g1, g2])

def bant(toon):
    w, h = BANT["boy"]
    r = rng(77)
    pts = []
    n = 7 if toon else 9
    for i in range(n): pts.append((6 + (5 if i % 2 else 0) + (0 if toon else r.uniform(-1, 1)), 5 + i * (h - 10) / (n - 1)))
    for i in range(n): pts.append((w - 6 - (5 if i % 2 else 0) + (0 if toon else r.uniform(-1, 1)), h - 5 - i * (h - 10) / (n - 1)))
    m = cokgen(h, w, pts)
    yy, xx = izgara(h, w)
    if toon:
        c = duz(h, w, (205, 180, 145)); c[yy < h * 0.38] = (222, 200, 166)
        k8 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)); a8 = (m > 0.5).astype(np.uint8)
        c = kar(c, LACIVERT, np.clip(bulanik((a8 - cv2.erode(a8, k8)).astype(np.float32), 0.6) * 1.5, 0, 1) * 0.85)
        return np.dstack([c, m * 0.94 * 255])
    isik = 1.0 + 0.06 * np.exp(-((xx - yy * 1.6 - 46) / 13) ** 2) - 0.05 * (yy / h) + 0.010 * np.sin(yy * 1.9) + 0.014 * gurultu(h, w, 0.6, 0.6, 78) \
           + 0.02 * gurultu(h, w, 20, 1.0, 79)                                                      # krep bandın yatay lifleri
    c = duz(h, w, (190, 164, 120)) * isik[..., None]
    return np.dstack([np.clip(c, 0, 255), m * 0.86 * 255])

# ------------------------------------------------------------------ yakın görünümün paneli: çerçeveli belge
# Ölçüler 2x piksel. Kâğıt, kutunun kenarından PANEL_IC kadar içeride başlar (USS: yazı kutusunun kenar boşluğu = bunun yarısı + iç boşluk).
PANEL = dict(pay=(28, 20, 28, 48), govde=(640, 520), cerceve=34, cita=6, paspartu=28, pah=4, dilim_ek=48)
PANEL_IC = PANEL["cerceve"] + PANEL["cita"] + PANEL["paspartu"] + PANEL["pah"]          # 72 px = 36 USS
BELGELER = {   # ad: (çerçeve rengi, çıta, paspartu, ahşap türü)
    "ceviz":  ((72, 44, 28),   (196, 148, 62), (230, 224, 214), "ceviz"),
    "yaldiz": ((184, 134, 52), (132, 94, 30),  (44, 68, 56),    "yaldiz"),
    "abanoz": ((30, 24, 24),   (196, 148, 62), (42, 58, 96),    "abanoz"),
    "mese":   ((156, 106, 60), (196, 148, 62), (242, 238, 230), "mese"),
}
KAGIT = (249, 240, 216)

def fildisi(h, w, tohum, toon, ic=None):
    """Fildişi kâğıt: lif, hafif bulutlanma; ic (kenardan uzaklık) verilirse kenarlara doğru hafif kararır."""
    if toon: return duz(h, w, KAGIT)
    c = duz(h, w, KAGIT) * kagit_lifi(h, w, tohum, 0.8)[..., None]
    if ic is not None:
        k = np.clip(1 - ic / 46.0, 0, 1) ** 1.8
        c = kar(c, c * np.array([0.90, 0.875, 0.82], np.float32), k * 0.9)
    return c

def cerceve_profili(t):
    """Çerçeve çıtasının kesiti (t: dış kenardan iç kenara 0–1) → yükseklik. Dışta pah, yuvarlak sırt, oluk, içte basamak."""
    t = np.clip(t, 0, 1)
    dis = np.clip(t / 0.14, 0, 1) ** 0.7 * 5.0                                  # dış pah
    sirt = 3.4 * np.exp(-((t - 0.38) / 0.17) ** 2)                              # bombeli sırt
    oluk = -2.6 * np.exp(-((t - 0.70) / 0.055) ** 2)                            # ince oluk
    ic = 2.2 * np.clip((t - 0.80) / 0.10, 0, 1) - 4.2 * np.clip((t - 0.93) / 0.07, 0, 1)   # iç dudak, sonra çıtaya iner
    return dis + sirt + oluk + ic

def panel_belge(ad, toon):
    cr, ct, pr_, tur = BELGELER[ad]
    pl, pt, pr, pb = PANEL["pay"]; gw, gh = PANEL["govde"]
    F, C, M, V = PANEL["cerceve"], PANEL["cita"], PANEL["paspartu"], PANEL["pah"]
    w, h = gw + pl + pr, gh + pt + pb
    yy, xx = izgara(h, w)
    x0, y0, x1, y1 = pl, pt, pl + gw, pt + gh
    d = sdf_kutu(yy, xx, x0, y0, x1, y1, 2.0)
    alfa = ortu(d)
    ic = np.minimum.reduce([xx - x0, x1 - xx, yy - y0, y1 - yy])               # kenardan içeri (gönyeli: köşede çapraz birleşim)
    yatay = np.minimum(yy - y0, y1 - yy) <= np.minimum(xx - x0, x1 - xx)       # üst / alt çıta (damar yatay), değilse yan çıta
    gonye = np.abs(np.minimum(yy - y0, y1 - yy) - np.minimum(xx - x0, x1 - xx))
    mc = (ic < F); mt = (ic >= F) & (ic < F + C); mp = (ic >= F + C) & (ic < F + C + M); mv = (ic >= F + C + M) & (ic < PANEL_IC); mk = ic >= PANEL_IC
    mat = np.where(d >= 0, 0, np.where(mc, 1, np.where(mt, 2, np.where(mp, 3, np.where(mv, 4, 5)))))
    yuk = np.where(mc, cerceve_profili(ic / F), 0.0)
    yuk = np.where(mt, 1.6 * np.sin(np.clip((ic - F) / C, 0, 1) * math.pi) - 2.0, yuk)          # çıta: yuvarlak boncuk
    yuk = np.where(mp, -4.5, yuk)
    yuk = np.where(mv, -4.5 - 2.5 * (ic - F - C - M) / V, yuk)                                   # paspartunun 45° kesiği
    yuk = np.where(mk, -7.0, yuk).astype(np.float32)
    if toon:
        c = duz(h, w, cr)
        # düz boyalı damar: çıtalar boyunca birkaç koyu çizgi
        r = rng(hash(ad) % 1000); lst = []
        for i in range(26):
            u = r.uniform(0.08, 0.92); o = r.uniform(7, F - 9); L = r.uniform(40, 120)
            kenar = i % 4
            if kenar == 0: lst.append([(x0 + u * gw - L / 2, y0 + o), (x0 + u * gw + L / 2, y0 + o + r.uniform(-1.5, 1.5))])
            elif kenar == 1: lst.append([(x0 + u * gw - L / 2, y1 - o), (x0 + u * gw + L / 2, y1 - o + r.uniform(-1.5, 1.5))])
            elif kenar == 2: lst.append([(x0 + o, y0 + u * gh - L / 2), (x0 + o + r.uniform(-1.5, 1.5), y0 + u * gh + L / 2)])
            else: lst.append([(x1 - o, y0 + u * gh - L / 2), (x1 - o + r.uniform(-1.5, 1.5), y0 + u * gh + L / 2)])
        koyu = np.array(cr, np.float32) * 0.72 + TOON_GOLGE * 0.10
        c = kar(c, koyu, cizgiler(h, w, lst, 1.8) * mc * 0.9)
        c = np.where(mt[..., None], np.array(ct, np.float32) * 1.04, c)
        c = np.where(mp[..., None], np.array(pr_, np.float32), c)
        c = np.where(mv[..., None], np.array([255, 252, 244], np.float32), c)
        c = np.where(mk[..., None], np.array(KAGIT, np.float32), c)
        c = toonla(c, np.where(mc | mt, yuk, 0).astype(np.float32), kabartma=1.0)
        c = kar(c, koyu, ortu(gonye - 1.0, 0.8) * mc * 0.8)                                       # gönye çizgisi
        # çerçevenin paspartuya düşen sert gölgesi (üst ve sol)
        gp = (((yy - y0) < F + C + 9) | ((xx - x0) < F + C + 6)) & mp
        c = kar(c, c * 0.80 * 0.9 + TOON_GOLGE * 0.1, gp.astype(np.float32))
        c = kontur(c, alfa, mat, dis=3.0, ic=1.4, ic_guc=0.55)
        return birlestir(c, alfa, [golge(alfa, 0, 12, 1.6, 0.42)], TOON_GOLGE)
    # --- klasik
    dy_, hy = ahsap(h, w, 100 + len(ad) * 7, True, 0.9)
    dd, hd = ahsap(h, w, 200 + len(ad) * 7, False, 0.9)
    dam = np.where(yatay, dy_, dd); dyuk = np.where(yatay, hy, hd)
    kontrast = dict(ceviz=1.25, yaldiz=0.45, abanoz=0.9, mese=1.0)[tur]
    c = duz(h, w, cr) * (1 + (dam - 1) * kontrast)[..., None] * 1.06
    if tur == "ceviz":   # koyu ceviz: sıcak kızıl damarlar
        c = c * np.array([1.04, 0.99, 0.94], np.float32) ** np.clip(gurultu(h, w, 50, 6, 301), -1, 1)[..., None]
    if tur == "yaldiz":  # altın yaldız: varak lekeleri, altından kızıl astar hafifçe görünür
        varak = gurultu(h, w, 9, 9, 302) * 0.5 + gurultu(h, w, 2.5, 2.5, 303) * 0.5
        c = c * (1 + 0.05 * varak)[..., None]
        c = kar(c, np.array([132, 62, 36], np.float32), np.clip(varak - 1.5, 0, 1)[..., None] * 0.5 * mc[..., None])
    c = c * (1 - 0.30 * ortu(gonye - 0.8, 0.9) * mc)[..., None]                                    # gönye birleşimi: ince koyu çizgi
    yuk_c = yuk + np.where(mc, 0.22 * dyuk * (0.4 if tur == "yaldiz" else 1.0), 0)
    # çıta: metalik gradyan (çıta boyunca açık-koyu dalga) + ince parlama
    boyunca = np.where(yatay, xx, yy)
    dalga = 0.5 + 0.5 * np.sin(boyunca * 2 * math.pi / 420.0 + (1.3 if ad != "yaldiz" else 2.6)) * 1.0
    citarenk = duz(h, w, ct) * (0.82 + 0.34 * dalga + 0.02 * gurultu(h, w, 6, 0.6, 304))[..., None]
    c = np.where(mt[..., None], citarenk, c)
    # paspartu: keçe / karton dokusu
    pas = duz(h, w, pr_) * (1 + 0.020 * gurultu(h, w, 0.7, 0.7, 305) + 0.014 * gurultu(h, w, 2.0, 2.0, 306) + 0.009 * gurultu(h, w, 18, 18, 307))[..., None]
    c = np.where(mp[..., None], pas, c)
    c = np.where(mv[..., None], np.array([252, 249, 240], np.float32), c)                          # kesiğin beyaz özü
    kag = fildisi(h, w, 308, False, ic - PANEL_IC)
    c = np.where(mk[..., None], kag, c)
    # ışık: çerçeve cilalı (parlama güçlü), çıta metal (çok güçlü), paspartu / kâğıt mat
    par = np.where(mc, dict(ceviz=0.55, yaldiz=0.80, abanoz=0.70, mese=0.40)[tur], np.where(mt, 1.0, 0.0)).astype(np.float32)
    cl, nl = aydinlat(c, bulanik(yuk_c.astype(np.float32), 0.7), ortam=0.32, yayinik=0.68, parlama=par, us=14,
                      parlama_renk=(255, 238, 200) if tur != "abanoz" else (226, 226, 236), kabartma=0.95)
    duzisik = c * 1.0
    cl = np.where((mp | mk)[..., None], duzisik, cl)                                                # mat yüzeyler eğimsiz: doğrudan renk
    # cila parlaması: üst ve sol çıtada sırt boyunca uzun yumuşak ışık şeridi
    serit = np.exp(-((ic / F - 0.33) / 0.10) ** 2) * mc * np.where(yatay, (yy < (y0 + y1) / 2), (xx < (x0 + x1) / 2) * 0.6)
    serit = serit * (0.55 + 0.45 * np.sin(boyunca * 2 * math.pi / 610.0 + 0.8) ** 2)
    cl = cl + np.array([255, 240, 214], np.float32) * (serit * dict(ceviz=0.16, yaldiz=0.26, abanoz=0.20, mese=0.12)[tur])[..., None]
    # gölgeler: çerçevenin paspartuya (üst + sol kenar), paspartu kesiğinin kâğıda düşürdüğü ince gölge; iç köşelerde kir
    cm = (mc | mt).astype(np.float32)
    gp = np.clip(bulanik(kaydir(cm, 5, 9), 5.0) * 1.15, 0, 1) * mp
    cl = cl * (1 - 0.48 * gp)[..., None]
    pm = (mc | mt | mp | mv).astype(np.float32)
    gk = np.clip(bulanik(kaydir(pm, 2, 4), 3.0), 0, 1) * mk
    cl = cl * (1 - 0.30 * gk)[..., None]
    cl = cl * (1 - 0.10 * np.clip(1 - np.abs(ic - (F + C + M)) / 2.0, 0, 1) * mp)[..., None]
    # üstten ışık: çerçevenin üstü açık, altı loş
    cl = cl * np.where(mc | mt, 1.06 - 0.16 * np.clip((yy - y0) / gh, 0, 1), 1.0)[..., None]
    cl = cl * (1 - 0.35 * np.clip(1 + d / 2.5, 0, 1) * mc)[..., None]                               # dış kenar: koyu ince hat
    return birlestir(np.clip(cl, 0, 255), alfa, [golge(alfa, 0, 18, 14, 0.55), golge(alfa, 0, 5, 3.5, 0.40)])

# ------------------------------------------------------------------ yakın görünümün paneli: plaket
PLAKET = dict(pay=(28, 20, 28, 48), govde=(640, 560), kaide=(34, 34, 34, 88), levha=34, dilim_ek=44)
PIRINC = (198, 154, 72)

def fircali_pirinc(h, w, tohum, toon, taban=PIRINC):
    if toon: return duz(h, w, taban)
    f = 1 + 0.050 * gurultu(h, w, 60, 0.45, tohum) + 0.030 * gurultu(h, w, 14, 0.4, tohum + 1) + 0.03 * gurultu(h, w, 40, 30, tohum + 2)
    return duz(h, w, taban) * f[..., None]

def panel_plaket(toon):
    pl, pt, pr, pb = PLAKET["pay"]; gw, gh = PLAKET["govde"]
    kl, kt, kr, kb = PLAKET["kaide"]; L = PLAKET["levha"]
    w, h = gw + pl + pr, gh + pt + pb
    yy, xx = izgara(h, w)
    x0, y0, x1, y1 = pl, pt, pl + gw, pt + gh
    d = sdf_kutu(yy, xx, x0, y0, x1, y1, 28.0)
    alfa = ortu(d)
    lx0, ly0, lx1, ly1 = x0 + kl, y0 + kt, x1 - kr, y1 - kb
    dl = sdf_kutu(yy, xx, lx0, ly0, lx1, ly1, 4.0)                              # pirinç levha
    dk = sdf_kutu(yy, xx, lx0 + L, ly0 + L, lx1 - L, ly1 - L, 2.0)              # fildişi kakma (yazı alanı)
    dcz = sdf_kutu(yy, xx, lx0 + L - 9, ly0 + L - 9, lx1 - L + 9, ly1 - L + 9, 3.0)   # kazıma çizgisi
    ml = dl < 0; mk = dk < 0
    mat = np.where(d >= 0, 0, np.where(mk, 3, np.where(ml, 2, 1)))
    yuk = np.clip(-d / 12.0, 0, 1) ** 0.55 * 7.0                                # kaide: yuvarlatılmış kenar
    yuk = yuk + np.where(ml, 1.4 * np.clip(-dl / 2.5, 0, 1), 0)                 # levha kaidenin üstünde, pahlı
    yuk = yuk - np.where(mk, 1.6 * np.clip(-dk / 2.0, 0, 1), 0)                 # kakma hafif gömük
    ciz = ortu(np.abs(dcz) - 1.0, 0.8) * ml * (~mk)
    yuk = (yuk - 0.9 * ciz).astype(np.float32)
    vidalar = [(lx0 + 17, ly0 + 17, 0.45), (lx1 - 17, ly0 + 17, -0.6), (lx0 + 17, ly1 - 17, -1.05), (lx1 - 17, ly1 - 17, 0.26)]
    if toon:
        c = duz(h, w, (90, 50, 30))
        r = rng(9); lst = []
        for i in range(22):
            y = y0 + r.uniform(10, gh - 10); x = x0 + r.uniform(10, gw - 130); Lz = r.uniform(50, 130)
            lst.append([(x + t * Lz, y + 2.0 * math.sin(t * 3 + i)) for t in np.linspace(0, 1, 9)])
        c = kar(c, np.array([66, 36, 26], np.float32), cizgiler(h, w, lst, 2.0) * 0.9)
        c = np.where(ml[..., None], np.array([212, 166, 76], np.float32), c)
        c = kar(c, np.array([150, 108, 40], np.float32), ciz * 0.9)
        c = np.where(mk[..., None], np.array([244, 234, 206], np.float32), c)
        c = toonla(c, np.where(mk, yuk.max(), yuk).astype(np.float32), kabartma=0.9)
        # pirinçte düz parlama bandı (çapraz)
        bnt = ortu(np.abs((xx - x0) + (yy - y0) * 0.9 - gw * 0.42) - 26, 1.0) * ml * (~mk)
        c = kar(c, np.array([238, 200, 118], np.float32), bnt * 0.9)
        c = kontur(c, alfa, mat, dis=3.0, ic=1.6, ic_guc=0.75)
        for vx, vy, a in vidalar: vida(c, alfa, vx, vy, 7.5, a, True, metal=(232, 190, 104))
        return birlestir(c, alfa, [golge(alfa, 0, 12, 1.6, 0.42)], TOON_GOLGE)
    dam, dyuk = ahsap(h, w, 401, True, 1.25)
    c = duz(h, w, (90, 50, 30)) * (1 + (dam - 1) * 1.35)[..., None] * 1.05
    c = c * np.array([1.05, 0.99, 0.92], np.float32) ** np.clip(gurultu(h, w, 60, 8, 402), -1, 1)[..., None]
    pir = fircali_pirinc(h, w, 403, False)
    pir = pir * (1.10 - 0.22 * np.clip((yy - ly0) / (ly1 - ly0), 0, 1))[..., None]                   # metalik gradyan: üst açık
    pir = pir * (1 + 0.10 * np.exp(-(((xx - x0) + (yy - y0) * 0.8 - gw * 0.40) / 70.0) ** 2))[..., None]   # çapraz yumuşak yansıma
    c = np.where(ml[..., None], pir, c)
    c = kar(c, np.array([104, 74, 26], np.float32), ciz * 0.85)
    c = np.where(mk[..., None], kar(duz(h, w, (244, 234, 206)) * kagit_lifi(h, w, 404, 0.6)[..., None],
                                    duz(h, w, (222, 206, 168)), np.clip(1 + dk / 40.0, 0, 1) ** 2 * 0.55), c)
    par = np.where(mk, 0.0, np.where(ml, 0.9, 0.55)).astype(np.float32)
    cl, _ = aydinlat(c, bulanik(yuk + np.where(ml, 0, 0.22 * dyuk).astype(np.float32), 0.7), ortam=0.32, yayinik=0.68, parlama=par, us=12,
                     parlama_renk=(255, 236, 196), kabartma=0.9)
    # cila: kaidenin üst kenarı boyunca uzun parlama şeridi
    serit = np.exp(-(((yy - y0) - 11) / 5.0) ** 2) * (~ml) * np.clip((xx - x0 - 20) / 40, 0, 1) * np.clip((x1 - 20 - xx) / 40, 0, 1)
    cl = cl + np.array([255, 232, 200], np.float32) * (serit * (0.14 + 0.10 * np.sin(xx / 97.0) ** 2))[..., None]
    # gölgeler: levhanın kaideye, kakmanın içine (üst + sol iç gölge)
    gl = np.clip(bulanik(kaydir(ml.astype(np.float32), 2, 5), 3.5), 0, 1) * (~ml)
    cl = cl * (1 - 0.50 * gl)[..., None]
    gi = (1 - np.clip(bulanik(kaydir(mk.astype(np.float32), 3, 5), 3.5), 0, 1)) * mk
    cl = cl * (1 - 0.42 * gi)[..., None]
    cl = cl * np.where(mk, 1.0, 1.05 - 0.15 * np.clip((yy - y0) / gh, 0, 1))[..., None]
    cl = cl * (1 - 0.35 * np.clip(1 + d / 2.5, 0, 1))[..., None]
    cl = np.clip(cl, 0, 255)
    for vx, vy, a in vidalar: vida(cl, alfa, vx, vy, 7.5, a, False, metal=(216, 176, 96), pas=False)
    return birlestir(cl, alfa, [golge(alfa, 0, 18, 14, 0.55), golge(alfa, 0, 5, 3.5, 0.40)])

ISIMLIK = dict(pay=(6, 4, 6, 10), govde=(160, 40), dilim=(30, 20, 30, 26))

def isimlik(toon):
    pl, pt, pr, pb = ISIMLIK["pay"]; gw, gh = ISIMLIK["govde"]
    w, h = gw + pl + pr, gh + pt + pb
    yy, xx = izgara(h, w)
    x0, y0, x1, y1 = pl, pt, pl + gw, pt + gh
    d = sdf_kutu(yy, xx, x0, y0, x1, y1, 3.0)
    alfa = ortu(d)
    if toon:
        c = duz(h, w, (212, 166, 76))
        c = kar(c, np.array([238, 200, 118], np.float32), ortu(yy - (y0 + 9), 1.0))
        c = kontur(c, alfa, (d < 0).astype(np.int32), dis=2.0)
        for vx, a in ((x0 + 11, 0.5), (x1 - 11, -0.4)): vida(c, alfa, vx, (y0 + y1) / 2, 4.5, a, True, metal=(232, 190, 104))
        return birlestir(c, alfa, [golge(alfa, 0, 3, 0.8, 0.40)], TOON_GOLGE)
    c = fircali_pirinc(h, w, 451, False) * (1.10 - 0.22 * np.clip((yy - y0) / gh, 0, 1))[..., None]
    c, _ = aydinlat(c, np.clip(-d / 2.2, 0, 1) * 1.6, ortam=0.34, yayinik=0.66, parlama=0.8, us=12, parlama_renk=(255, 236, 196))
    c = np.clip(c, 0, 255)
    for vx, a in ((x0 + 11, 0.5), (x1 - 11, -0.4)): vida(c, alfa, vx, (y0 + y1) / 2, 4.5, a, False, metal=(216, 176, 96), pas=False)
    return birlestir(c, alfa, [golge(alfa, 0, 3, 2.5, 0.55), golge(alfa, 0, 1, 0.8, 0.35)])

# ------------------------------------------------------------------ yakın görünümün paneli: madalya (kurdele + metal halka)
MADALYA = dict(pay=(28, 20, 28, 48), govde=(640, 520), kenar=17, serit=9, ic=7, halka=11, dilim_ek=48)
MADALYA_IC = MADALYA["kenar"] + MADALYA["serit"] + MADALYA["ic"] + MADALYA["halka"]      # 44 px = 22 USS
KURDELELER = {   # ad: (kurdelenin kenar rengi, orta şerit, metal)
    "grafik": ((31, 107, 67), (240, 199, 102), (210, 160, 52)),
    "ay":     ((32, 44, 92),  (212, 172, 76),  (198, 202, 207)),
    "bayrak": ((163, 38, 43), (243, 234, 211), (210, 160, 52)),
}

def panel_madalya(ad, toon):
    kr_, sr_, mr_ = KURDELELER[ad]
    pl, pt, pr, pb = MADALYA["pay"]; gw, gh = MADALYA["govde"]
    K, S, I, Hk = MADALYA["kenar"], MADALYA["serit"], MADALYA["ic"], MADALYA["halka"]
    w, h = gw + pl + pr, gh + pt + pb
    yy, xx = izgara(h, w)
    x0, y0, x1, y1 = pl, pt, pl + gw, pt + gh
    d = sdf_kutu(yy, xx, x0, y0, x1, y1, 3.0)
    alfa = ortu(d)
    ic = np.minimum.reduce([xx - x0, x1 - xx, yy - y0, y1 - yy])
    yatay = np.minimum(yy - y0, y1 - yy) <= np.minimum(xx - x0, x1 - xx)
    gonye = np.abs(np.minimum(yy - y0, y1 - yy) - np.minimum(xx - x0, x1 - xx))
    boyunca = np.where(yatay, xx, yy)
    m1 = ic < K; m2 = (ic >= K) & (ic < K + S); m3 = (ic >= K + S) & (ic < K + S + I); mh = (ic >= K + S + I) & (ic < MADALYA_IC); mk = ic >= MADALYA_IC
    kumas = m1 | m2 | m3
    mat = np.where(d >= 0, 0, np.where(m1, 1, np.where(m2, 2, np.where(m3, 1, np.where(mh, 4, 5)))))
    th = np.clip((ic - K - S - I) / Hk, 0, 1)
    yuk = np.where(mh, 3.2 * np.clip(np.sin(th * math.pi), 0, 1) ** 0.8 + 0.6, np.where(mk, -1.2, 0.8)).astype(np.float32)   # halka: yuvarlak bombeli
    if toon:
        c = duz(h, w, kr_)
        c = np.where(m2[..., None], np.array(sr_, np.float32), c)
        c = np.where(mh[..., None], np.array(mr_, np.float32), c)
        c = np.where(mk[..., None], np.array(KAGIT, np.float32), c)
        fit = (np.mod(boyunca, 18) < 2.0) & kumas                                                   # kumaşın düz fitilleri
        c = kar(c, c * 0.80 * 0.9 + TOON_GOLGE * 0.1, fit.astype(np.float32) * 0.40)
        c = toonla(c, np.where(mh, yuk, 0).astype(np.float32), kabartma=1.3)
        kat = (gonye < 16) & kumas & ((yy - y0 < K + S + I + 1) | (y1 - yy < K + S + I + 1)) & yatay   # köşede katlanan kurdelenin gölgeli üçgeni
        c = kar(c, c * 0.78 * 0.9 + TOON_GOLGE * 0.1, kat.astype(np.float32))
        c = kontur(c, alfa, np.where(kumas & (gonye < 1.2), 9, mat), dis=3.0, ic=1.4, ic_guc=0.6)
        return birlestir(c, alfa, [golge(alfa, 0, 12, 1.6, 0.42)], TOON_GOLGE)
    c = duz(h, w, kr_)
    c = np.where(m2[..., None], np.array(sr_, np.float32), c)
    # grogren dokuması: kurdele boyunca sık fitiller + ince iplik gürültüsü; kenarlarda dikiş (selvedge)
    fitil = 0.5 + 0.5 * np.sin(boyunca * 2 * math.pi / 3.6)
    iplik = np.where(yatay, gurultu(h, w, 0.5, 3.0, 501), gurultu(h, w, 3.0, 0.5, 502))
    dok = 1 + 0.16 * (fitil - 0.5) + 0.05 * iplik + 0.05 * gurultu(h, w, 24, 24, 503)
    c = c * np.where(kumas, dok, 1.0)[..., None] * 1.04
    kenar_dikis = (np.exp(-((ic - 2.2) / 1.1) ** 2) + np.exp(-((ic - (K + S + I - 2.2)) / 1.1) ** 2)) * kumas
    c = kar(c, np.clip(c * 1.35 + 10, 0, 255), kenar_dikis * 0.45)
    # saten parlaması: kurdele boyunca dalgalanan yumuşak ışık
    sat = 0.5 + 0.5 * np.sin(boyunca * 2 * math.pi / 260.0 + 1.1)
    c = c * np.where(kumas, 0.90 + 0.20 * sat, 1.0)[..., None]
    # köşeler: kurdele katlanır (gönye çizgisi, bir yanı gölgeli)
    kat = np.clip(1 - gonye / 18.0, 0, 1) * kumas * yatay
    c = c * (1 - 0.22 * kat)[..., None]
    c = c * (1 - 0.40 * ortu(gonye - 0.8, 0.9) * kumas)[..., None]
    yuk = yuk + np.where(kumas, 0.25 * (fitil - 0.5) + 0.5 * np.sin(np.clip(ic / (K + S + I), 0, 1) * math.pi), 0).astype(np.float32)
    # metal halka: metalik gradyan (halka boyunca) + keskin parlama
    met = duz(h, w, mr_) * (0.84 + 0.30 * (0.5 + 0.5 * np.sin(boyunca * 2 * math.pi / 380.0 + 2.0)) + 0.02 * gurultu(h, w, 5, 0.6, 504))[..., None]
    c = np.where(mh[..., None], met, c)
    kag = fildisi(h, w, 505, False, ic - MADALYA_IC)
    c = np.where(mk[..., None], kag, c)
    par = np.where(mh, 1.0, np.where(kumas, 0.10, 0.0)).astype(np.float32)
    cl, _ = aydinlat(c, bulanik(yuk, 0.6), ortam=0.34, yayinik=0.66, parlama=par, us=12, parlama_renk=(255, 244, 214), kabartma=1.0)
    cl = np.where(mk[..., None], c, cl)
    gk = np.clip(bulanik(kaydir((~mk).astype(np.float32), 2, 4), 3.0), 0, 1) * mk                    # halkanın kâğıda gölgesi
    cl = cl * (1 - 0.32 * gk)[..., None]
    gh_ = np.clip(bulanik(kaydir(kumas.astype(np.float32), 0, 0), 1.6), 0, 1) * mh                   # kumaşla halka arasında koyu hat
    cl = cl * (1 - 0.25 * gh_ * (th < 0.25))[..., None]
    cl = cl * np.where(mk, 1.0, 1.05 - 0.14 * np.clip((yy - y0) / gh, 0, 1))[..., None]
    cl = cl * (1 - 0.30 * np.clip(1 + d / 2.0, 0, 1))[..., None]
    return birlestir(np.clip(cl, 0, 255), alfa, [golge(alfa, 0, 18, 14, 0.55), golge(alfa, 0, 5, 3.5, 0.40)])

# ------------------------------------------------------------------ pano plakalarının renk seçenekleri (u374)
# Ödül duvarındaki pano plakalarının (sayfa adı, ödül adı + bonus) DOKULU örtüleri: UiAlbumEtiket.cs > OdEtiketRengi 8–15.
# Tek doku her boydaki plakaya gerilir (9 dilim: yalnız 2x'te 4 piksellik pah sabit), o yüzden desenler yatay akar
# (damar, fırça izi) ya da iri ve silik (deri, galvaniz). Gölge / pay YOK: render'daki plakanın ön yüzünü tam örter.
# Toon karşılığı yok: plakalar küçük (ekranda ~30 px yüksek), desen zaten silik. Yalnız bunlar: ... gorselleri.py plaka_
PLAKA_BOY = (96, 384)      # 2x doku: yükseklik, genişlik
PLAKA_DILIM = (4, 4, 4, 4)
PLAKALAR = ("cam", "bal", "kraft", "deri", "aluminyum", "celik", "nikel", "galvaniz")

def plaka(ad):
    h, w = PLAKA_BOY
    yy, xx = izgara(h, w)
    v = yy / h                                                   # 0 üst, 1 alt
    def fircali(tohum, guc):                                     # yatay fırça izi: çok uzun, çok ince çizgiler
        return 1 + guc * (0.55 * gurultu(h, w, 90, 0.35, tohum) + 0.30 * gurultu(h, w, 40, 0.6, tohum + 1) + 0.15 * gurultu(h, w, 160, 1.4, tohum + 2))
    def parilti(merkez, en, guc):                                # yatay ışık bandı (metalde yansıma)
        return 1 + guc * np.exp(-((v - merkez) / en) ** 2)
    if ad in ("cam", "bal"):
        m, _ = ahsap(h, w, 41 if ad == "cam" else 57, True, 1.5)
        if ad == "cam":
            c = duz(h, w, (216, 180, 124)) * (1 + (m - 1) * 0.60)[..., None]
            c = kar(c, c * np.array([1.04, 0.97, 0.86], np.float32), np.clip((1 - m) * 4, 0, 1))        # damar: bal tonu
            c *= (1.05 - 0.10 * v)[..., None]
        else:
            c = duz(h, w, (188, 124, 54)) * (1 + (m - 1) * 0.50)[..., None]
            c = kar(c, c * np.array([0.94, 0.84, 0.70], np.float32), np.clip((1 - m) * 3, 0, 1))        # damar: koyu karamel
            c *= (1.06 - 0.14 * v)[..., None] * parilti(0.20, 0.11, 0.13)[..., None]                    # vernik parlaması
    elif ad == "kraft":
        c = duz(h, w, (124, 94, 62)) * kagit_lifi(h, w, 73, 1.5)[..., None]
        c *= (1 + 0.035 * gurultu(h, w, 46, 12, 74) + 0.02 * gurultu(h, w, 120, 1.2, 75))[..., None]    # karton oluğu izi
        c *= (1.03 - 0.06 * v)[..., None]
    elif ad == "deri":
        tane = gurultu(h, w, 1.5, 1.9, 81)                                                              # deri gözeneği
        kirisik = np.abs(gurultu(h, w, 5.5, 7, 82))
        c = duz(h, w, (100, 60, 40)) * (1 + 0.055 * tane - 0.050 * np.clip(1.1 - kirisik * 2.2, 0, 1) + 0.05 * gurultu(h, w, 60, 20, 83))[..., None]
        kenar = np.clip(np.minimum(np.minimum(yy, h - yy), np.minimum(xx, w - xx)) / 16, 0, 1)
        c *= (0.84 + 0.16 * kenar)[..., None] * parilti(0.24, 0.20, 0.07)[..., None]                    # kenarlar yanık, üstte mat parlama
    elif ad == "aluminyum":
        c = duz(h, w, (190, 194, 200)) * fircali(91, 0.060)[..., None]
        c *= (parilti(0.16, 0.13, 0.11) * parilti(0.74, 0.16, -0.07) * (1.02 - 0.05 * v))[..., None]
    elif ad == "celik":
        c = duz(h, w, (64, 76, 92)) * fircali(97, 0.070)[..., None]
        c *= (parilti(0.20, 0.12, 0.24) * parilti(0.78, 0.20, -0.10) * (1.04 - 0.10 * v))[..., None]
    elif ad == "nikel":
        c = duz(h, w, (150, 144, 128)) * (1 + 0.020 * gurultu(h, w, 1.0, 1.0, 101) + 0.035 * gurultu(h, w, 50, 16, 102) + 0.015 * gurultu(h, w, 70, 0.5, 103))[..., None]
        leke = np.clip(gurultu(h, w, 22, 9, 104) - 0.9, 0, 1)                                           # eskime: yer yer sarımtırak kararma
        c = kar(c, c * np.array([0.90, 0.86, 0.74], np.float32), np.clip(leke * 0.5, 0, 1))
        c *= (parilti(0.22, 0.22, 0.07) * (1.03 - 0.09 * v))[..., None]
    elif ad == "galvaniz":
        # çinko çiçeği: rastgele çekirdeklerin Voronoi hücreleri, her hücre ayrı parlaklıkta ve hafif yönlü
        r = rng(111); n = 150
        px = r.uniform(0, w, n); py = r.uniform(0, h, n); ton = r.normal(0, 1, n); aci = r.uniform(0, math.pi, n)
        d = (xx[None] - px[:, None, None]) ** 2 * 0.55 + (yy[None] - py[:, None, None]) ** 2      # hücreler dokuda dar: geniş plakada gerilince dengelenir
        hangi = np.argmin(d, axis=0)
        yon = np.cos(aci[hangi]) * (xx - px[hangi]) + np.sin(aci[hangi]) * (yy - py[hangi])
        hucre = bulanik((ton[hangi] + 0.045 * yon).astype(np.float32), 0.9)
        c = duz(h, w, (166, 174, 180)) * (1 + 0.045 * hucre + 0.012 * gurultu(h, w, 0.7, 0.7, 112))[..., None]
        c = kar(c, c * np.array([0.97, 1.0, 1.035], np.float32), np.clip(hucre * 0.5 + 0.5, 0, 1))      # koyu hücreler hafif mavi
        c *= (parilti(0.18, 0.16, 0.06) * (1.02 - 0.05 * v))[..., None]
    else:
        raise ValueError(ad)
    # pah: üstte ince açık kenar ışığı, altta koyu kenar, yanlarda çok hafif (dilimlerin içinde: esnemez)
    metal = ad in ("aluminyum", "celik", "nikel", "galvaniz")
    ust = np.clip(1 - yy / 3.0, 0, 1); alt = np.clip(1 - (h - yy) / 3.0, 0, 1)
    yan = np.clip(1 - np.minimum(xx, w - xx) / 2.5, 0, 1)
    c = kar(c, np.clip(c * (1.30 if metal else 1.16) + (26 if metal else 10), 0, 255), ust * (0.90 if metal else 0.70))
    c = c * (1 - 0.34 * alt)[..., None] * (1 - 0.12 * yan * (1 - ust))[..., None]
    return np.dstack([np.clip(c, 0, 255), np.full((h, w), 255, np.float32)])

# ------------------------------------------------------------------ hepsi
def dilim_panel(P, ic):
    pl, pt, pr, pb = P["pay"]
    return (pl + ic + P["dilim_ek"], pt + ic + P["dilim_ek"], pr + ic + P["dilim_ek"], pb + ic + P["dilim_ek"])

def tablo():
    """USS'e yazılacak değerler: pay (USS pikseli = 2x'in yarısı) ve dilimler (2x doku pikseli)."""
    pd = dilim_panel(PANEL, PANEL_IC); md = dilim_panel(MADALYA, MADALYA_IC)
    kl, kt, kr, kb = PLAKET["kaide"]; pp = PLAKET["pay"]; e = PLAKET["levha"] + PLAKET["dilim_ek"]
    return {
        "tabela": (TABELA["pay"], TABELA["dilim"]), "etiket": (ETIKET["pay"], ETIKET["dilim"]), "geri": (GERI["pay"], GERI["dilim"]),
        "not": (NOT["pay"], NOT["dilim"]), "isimlik": (ISIMLIK["pay"], ISIMLIK["dilim"]),
        "panel_belge": (PANEL["pay"], pd), "panel_madalya": (MADALYA["pay"], md),
        "panel_plaket": (pp, (pp[0] + kl + e, pp[1] + kt + e, pp[2] + kr + e, pp[3] + kb + e)),
    }

def uret(secim=None):
    isler = []
    for toon in (False, True):
        ek = "_toon" if toon else ""
        isler += [("tabela" + ek, lambda t=toon: tabela(t)), ("etiket" + ek, lambda t=toon: etiket(t)), ("geri" + ek, lambda t=toon: geri(t)),
                  ("geri_ip" + ek, lambda t=toon: geri_ip(t)), ("not" + ek, lambda t=toon: not_kagidi(t)), ("bant" + ek, lambda t=toon: bant(t)),
                  ("panel_plaket" + ek, lambda t=toon: panel_plaket(t)), ("isimlik" + ek, lambda t=toon: isimlik(t))]
        for ad in BELGELER: isler.append(("panel_" + ad + ek, lambda t=toon, a=ad: panel_belge(a, t)))
        for ad in KURDELELER: isler.append(("panel_madalya_" + ad + ek, lambda t=toon, a=ad: panel_madalya(a, t)))
    for ad in PLAKALAR: isler.append(("plaka_" + ad, lambda a=ad: plaka(a)))
    for ad, f in isler:
        if secim and not any(s in ad for s in secim): continue
        kaydet(f(), ad)

if __name__ == "__main__":
    uret(sys.argv[1:] or None)
    print("\nUSS değerleri (pay: USS pikseli, sol üst sağ alt; dilim: doku pikseli, -unity-slice-scale: 0.5px):")
    for ad, (pay, dilim) in tablo().items():
        print("  %-14s pay %s   dilim %s" % (ad, tuple(p / 2 for p in pay), dilim))
