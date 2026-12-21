# Kurye Tycoon · ana menünün ipucu notu (sol alttaki yapışkan not) dokuları. Repo kökünden: python3 Tools/ipucu_notu.py
# Çıktı (Resources altında; görünüm AnaMenu.uss / AnaMenuToon.uss > "ag-not-"):
#   UI/AnaMenu/ipucu_not.png, ipucu_bant.png       klasik (gerçekçi render): kâğıt dokusu, kırışık, kıvrık alt kenar, yumuşak gölge
#   UI/AnaMenuToon/ipucu_not.png, ipucu_bant.png   toon: düz renk, sert gölge bandı, sert düşen gölge
# Renkler garaj.png'den örneklendi (mantar panodaki sarı yapışkan not, kolilerdeki kâğıt bant). Klasik garaj loş render:
# not okunsun diye panodaki notun ~1,10 katı (lambanın vurduğu kâğıt kadar). Akşam / gece kararması dokuda değil, kodda
# (UiAnaMenuIpucuNot.cs: görünen ışık yamasının tonuyla boya çarpılır).
# Işık yönü: tavandaki floresan ve sarkık lamba notun sağ üstünde -> gölge sol alta düşer (dokuya gömülü; boşluk payları USS'te).
# Ölçek 2x: kâğıt gövdesi 572x296 (USS'te 286 x 148 px; u369: not sabit boyda, doku o orana göre: gerilmez), çevresinde
# gölge / düzensiz kenar payı. Yapışkan şerit ve kalkık alt kenar bandı eski 232 piksellik gövdedeki boylarında kalır (OLCU).
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

KOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Resources", "UI")
SS = 3                                   # kenarlar için süper örnekleme
GW, GH = 572, 296                        # kâğıt gövdesi (2x); u369: 232 → 296 (AnaMenu.uss > .ag-not height 148 px)
OLCU = 232.0                             # şerit / bant boylarının ölçüsü (eski gövde boyu): not uzayınca onlar uzamaz
PL, PT, PR, PB = 24, 12, 14, 34          # paylar: sol (gölge), üst, sağ, alt (gölge)
W, H = GW + PL + PR, GH + PT + PB        # 610 x 342
GOLGE_DX, GOLGE_DY = -8, 12              # gölge sol alta

def kenar_noktalari(rnd, puruz, kivrik):
    """Kâğıdın düzensiz dış çizgisi (SS ölçeğinde). kivrik: sağ alt köşe kalkık (köşe içeri kesik)."""
    x0, y0, x1, y1 = PL, PT, PL + GW, PT + GH
    pts = []
    faz = rnd.random() * 6.28
    def kenar(ax, ay, bx, by, n):
        for i in range(n):
            t = i / n
            x = ax + (bx - ax) * t; y = ay + (by - ay) * t
            nx, ny = -(by - ay), (bx - ax); L = math.hypot(nx, ny) or 1
            j = rnd.gauss(0, puruz) + 0.5 * puruz * math.sin(t * 5.0 + faz)
            pts.append(((x + nx / L * j) * SS, (y + ny / L * j) * SS))
    kc = 30 if kivrik else 0
    kenar(x0, y0 + 1, x1 - 1, y0, 70)                    # üst (yapışkan şerit: düz)
    kenar(x1 - 1, y0, x1 + 1, y1 - kc, 30)               # sağ
    if kivrik:                                           # kalkık köşe: yumuşak kavis
        for i in range(10):
            a = i / 9
            pts.append(((x1 + 1 - kc * 0.55 * a * a) * SS, (y1 - kc + kc * 0.9 * math.sin(a * math.pi / 2)) * SS))
    kenar(x1 - kc * 0.6, y1 - 1, x0 + 1, y1 + 1, 70)     # alt
    kenar(x0 + 1, y1 + 1, x0, y0 + 1, 30)                # sol
    return pts

def maske(pts):
    m = Image.new("L", (W * SS, H * SS), 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    return np.asarray(m.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255.0

def gurultu(rnd, sigma, olcek=1.0):
    a = np.asarray(Image.fromarray((np.clip(np.random.default_rng(rnd.randint(0, 1 << 30)).normal(128, 60, (H, W)), 0, 255)).astype(np.uint8))
                   .filter(ImageFilter.GaussianBlur(sigma))).astype(np.float32)
    a = (a - a.mean()) / (a.std() + 1e-5)
    return a * olcek

def kirisiklar(rnd, adet, guc):
    """Kırışık yüksekliği: birkaç yumuşak eğri çizgi; gölgelendirme ışık yönüne (sağ üst) göre türevden."""
    yuk = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(yuk)
    for _ in range(adet):
        x = rnd.uniform(PL + 30, PL + GW - 30); y = rnd.uniform(PT + 40, PT + GH - 20)
        a = rnd.uniform(-0.5, 0.5) + (math.pi / 2 if rnd.random() < 0.35 else 0)
        L = rnd.uniform(120, 300); pts = []
        for i in range(12):
            t = i / 11
            pts.append((x + math.cos(a) * L * (t - 0.5) + rnd.gauss(0, 1.0), y + math.sin(a) * L * (t - 0.5) + rnd.gauss(0, 1.0)))
        d.line(pts, fill=255, width=2)
    yuk = np.asarray(yuk.filter(ImageFilter.GaussianBlur(2.2)), dtype=np.float32) / 255.0
    gy, gx = np.gradient(yuk)
    # ışık sağ üstten: (+x, -y)
    return (gx * 0.7 - gy * 0.7) * guc

def kivrik_golgesi(yy, xx, kivrik):
    """Alt kenar hafifçe kalkık (yapışkan not): alt şerit koyulaşır, en kenarda ince açık çizgi; sağ alt köşe daha çok."""
    y1 = PT + GH
    t = np.clip((yy - (y1 - 0.24 * OLCU)) / (0.24 * OLCU), 0, 1)
    k = 1.0 - 0.13 * t ** 1.6
    if kivrik:
        kd = np.clip(1 - np.hypot((xx - (PL + GW)) / 120.0, (yy - y1) / 70.0), 0, 1)
        k -= 0.10 * kd ** 1.5
    return k

def renk(dizi, c):
    return np.stack([dizi * c[0], dizi * c[1], dizi * c[2]], -1)

def kaydet(rgba, yol):
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8), "RGBA").save(yol, optimize=True)
    print("yazıldı:", os.path.relpath(yol, os.path.join(KOK, "..", "..")))

def birlestir(ust_rgb, ust_a, alt_rgb, alt_a):
    a = ust_a + alt_a * (1 - ust_a)
    rgb = (ust_rgb * ust_a[..., None] + alt_rgb * (alt_a * (1 - ust_a))[..., None]) / np.maximum(a, 1e-5)[..., None]
    return np.dstack([rgb, a * 255])

# ------------------------------------------------------------------ klasik: gerçekçi kâğıt
def klasik_not():
    rnd = random.Random(1907)
    m = maske(kenar_noktalari(rnd, 0.28, True))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    taban = np.array([219, 198, 146], np.float32)    # panodaki sarı not (199, 180, 133) x 1,10
    u = (xx - PL) / GW; v = (yy - PT) / GH
    isik = 1.025 - 0.05 * (1 - u) - 0.06 * v           # sağ üst aydınlık, sol alt loş
    vu = (yy - PT) / OLCU                              # üstten, eski gövde boyu cinsinden (şerit uzamasın)
    isik *= np.where(vu < 0.16, 0.985, 1.0)            # üstte yapışkan şerit (biraz düz / mat)
    isik *= 1 - 0.035 * np.clip(1 - np.abs(vu - 0.16) / 0.012, 0, 1)   # şeridin bittiği ince iz
    isik *= kivrik_golgesi(yy, xx, True)
    isik += kirisiklar(rnd, 5, 0.7)
    isik *= 1 + gurultu(rnd, 9, 0.008) + gurultu(rnd, 0.6, 0.010)   # lif lekesi + ince tane
    # kenarlar: ince koyu çizgi (kâğıt kalınlığı), alt kenarda kalkan kısımda ince açık parıltı
    ic = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3))).astype(np.float32) / 255
    isik *= 1 - 0.12 * (m - ic).clip(0, 1)
    rgb = renk(isik, taban)
    # sıcak loş ışık: gölgeli yerler biraz daha sıcak / az doygun değil (garajın sarımsı lambası)
    rgb[..., 2] *= 0.985 + 0.015 * isik
    # düşen gölge: yumuşak, sol alta; köşe kalkık olduğu için sağ altta biraz daha geniş
    gm = Image.fromarray((m * 255).astype(np.uint8))
    gm = gm.transform(gm.size, Image.AFFINE, (1, 0, -GOLGE_DX, 0, 1, -GOLGE_DY))
    g = np.asarray(gm.filter(ImageFilter.GaussianBlur(7))).astype(np.float32) / 255 * 0.52
    golge_rgb = np.zeros((H, W, 3), np.float32) + np.array([20, 14, 8], np.float32)
    kaydet(birlestir(rgb, m, golge_rgb, g), os.path.join(KOK, "AnaMenu", "ipucu_not.png"))

def klasik_bant():
    rnd = random.Random(77)
    bw, bh = 184, 46
    mm = Image.new("L", (bw * SS, bh * SS), 0)
    d = ImageDraw.Draw(mm)
    pts = []
    for i in range(9):   # sol uç: yırtık tırtıl
        pts.append(((6 + (4 if i % 2 else 0) + rnd.uniform(-1, 1)) * SS, (5 + i * (bh - 10) / 8) * SS))
    for i in range(9):   # sağ uç
        pts.append(((bw - 6 - (4 if i % 2 else 0) + rnd.uniform(-1, 1)) * SS, (bh - 5 - i * (bh - 10) / 8) * SS))
    d.polygon(pts, fill=255)
    m = np.asarray(mm.resize((bw, bh), Image.LANCZOS)).astype(np.float32) / 255
    yy, xx = np.mgrid[0:bh, 0:bw].astype(np.float32)
    taban = np.array([176, 150, 108], np.float32)     # kolilerdeki kâğıt bant (sahnede ~100, 79, 50; nota vuran ışıkta)
    isik = 1.0 + 0.05 * np.exp(-((xx - yy * 1.6 - 70) / 14) ** 2) - 0.04 * (yy / bh)   # çapraz hafif parlama
    isik += np.sin(yy * 1.9 + rnd.random()) * 0.008 + gurultu_k(rnd, bh, bw)
    rgb = renk(isik, taban)
    a = m * 0.86
    kaydet(np.dstack([rgb, a * 255]), os.path.join(KOK, "AnaMenu", "ipucu_bant.png"))

def gurultu_k(rnd, h, w):
    a = np.random.default_rng(rnd.randint(0, 1 << 30)).normal(0, 1, (h, w)).astype(np.float32)
    return a * 0.012

# ------------------------------------------------------------------ toon: düz renk, sert bantlar
def toon_not():
    rnd = random.Random(2412)
    m = maske(kenar_noktalari(rnd, 0.35, True))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    vu = (yy - PT) / OLCU                             # üstten / alttan, eski gövde boyu cinsinden (şerit ve bant uzamasın)
    va = (PT + GH - yy) / OLCU
    acik = np.array([255, 234, 114], np.float32)      # toon panodaki sarı not
    yapiskan = np.array([246, 224, 104], np.float32)  # üst şerit: bir ton koyu
    golgeli = np.array([232, 196, 86], np.float32)    # kalkık alt kenarın sert gölge bandı (sıcak)
    parilti = np.array([255, 246, 170], np.float32)
    rgb = np.zeros((H, W, 3), np.float32) + acik
    rgb[vu < 0.15] = yapiskan
    # alt gölge bandı: dalgalı sert sınır, sağ altta genişler
    sinir = 0.905 - 0.07 * np.clip((xx - PL - GW * 0.55) / (GW * 0.45), 0, 1) ** 2 + 0.004 * np.sin(xx * 0.012)
    rgb[va < 1 - sinir] = golgeli
    rgb[(va < 1 - sinir + 0.022) & (va >= 1 - sinir)] = parilti   # kalkan kâğıdın üst kenarında ince açık çizgi
    # çok hafif fırça lekesi (toon sahnedeki fırça dokusu kadar)
    rgb *= (1 + gurultu(rnd, 16, 0.006))[..., None]
    # kenar çizgisi: kâğıdın kendi koyu tonu (siyah kontur yok; sahnedeki toon nesneler gibi)
    ic = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(5))).astype(np.float32) / 255
    kenar = (m - ic).clip(0, 1)[..., None]
    rgb = rgb * (1 - kenar) + np.array([214, 172, 70], np.float32) * kenar
    gm = Image.fromarray((m * 255).astype(np.uint8))
    gm = gm.transform(gm.size, Image.AFFINE, (1, 0, -GOLGE_DX, 0, 1, -GOLGE_DY))
    g = np.asarray(gm.filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32) / 255 * 0.40
    golge_rgb = np.zeros((H, W, 3), np.float32) + np.array([40, 30, 66], np.float32)   # toon zeminin mor-lacivert gölgesi
    kaydet(birlestir(rgb, m, golge_rgb, g), os.path.join(KOK, "AnaMenuToon", "ipucu_not.png"))

def toon_bant():
    rnd = random.Random(5)
    bw, bh = 184, 46
    mm = Image.new("L", (bw * SS, bh * SS), 0)
    d = ImageDraw.Draw(mm)
    pts = []
    for i in range(7):
        pts.append(((6 + (6 if i % 2 else 0)) * SS, (5 + i * (bh - 10) / 6) * SS))
    for i in range(7):
        pts.append(((bw - 6 - (6 if i % 2 else 0)) * SS, (bh - 5 - i * (bh - 10) / 6) * SS))
    d.polygon(pts, fill=255)
    m = np.asarray(mm.resize((bw, bh), Image.LANCZOS)).astype(np.float32) / 255
    yy, xx = np.mgrid[0:bh, 0:bw].astype(np.float32)
    rgb = np.zeros((bh, bw, 3), np.float32) + np.array([205, 180, 145], np.float32)   # kolilerdeki toon bant (165, 143, 115) ışıkta
    rgb[yy < bh * 0.38] = np.array([222, 200, 166], np.float32)                     # düz açık parlama bandı
    ic = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(5))).astype(np.float32) / 255
    kenar = (m - ic).clip(0, 1)[..., None]
    rgb = rgb * (1 - kenar) + np.array([168, 142, 108], np.float32) * kenar
    kaydet(np.dstack([rgb, m * 0.94 * 255]), os.path.join(KOK, "AnaMenuToon", "ipucu_bant.png"))

if __name__ == "__main__":
    klasik_not(); klasik_bant(); toon_not(); toon_bant()
