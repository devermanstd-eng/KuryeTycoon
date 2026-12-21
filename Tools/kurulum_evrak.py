# Kurye Tycoon · Kurulum (şirket kurma) ekranının EVRAK görünümü için dokular (UiKurulumEvrak.cs > KrlEvrak,
# Resources/UI/Arayuz/KurulumEvrak.uss). Çıktı: Resources/UI/KurulumEvrak/*.png. Hepsi 2× çözünürlük (USS'te dilim
# ölçeği 0.5px). Sahnelerin toon diliyle: düz renk, kalın koyu kontur, sert (bulanık olmayan) gölge, sıcak ışık.
#   kagit          sararmış form kâğıdı: kontur, sert gölge, kenarda sararma, köşede leke (9 dilim 56 / 56 / 72 / 76)
#   kagit_kivrik   aynı kâğıt, sağ alt köşesi kıvrık                                        (9 dilim 56 / 56 / 110 / 114)
#   kart           önizleme kartı (forma zımbalı kartvizit): açık karton, ince kontur, sert gölge      (9 dilim 28)
#   atas           çelik ataş (kâğıdın üst kenarına takılı; üst yarısı kâğıdın dışında)
#   zimba          zımba teli
#   delik          dosya deliği (arkadaki koyu masa görünür)
#   amblem         antetteki mühür amblemi (hayali: tekerlek + koli; tek renk mürekkep)
#   daire          tükenmez kalemle yuvarlak içine alma (9 dilim 30; BEYAZ, mürekkep alfada: USS boyar)
#   kutu           basılı işaret kutusu ☐ (BEYAZ; USS boyar)
#   tik            tükenmez kalem tiki (kutudan taşar; BEYAZ; USS boyar)
#   leke_1..4      mürekkep lekesi (renk kartelası; BEYAZ: arayüz her birini kendi rengine boyar)
#   leke_cizgi_1..4 lekenin konturu ve ıslak parlaması (boyanmaz, lekenin üstüne)
#   halka          seçili lekenin çevresindeki kalem halkası (BEYAZ; USS boyar)
#   muhur_kutu     mühür / damga yerinin köşe işaretleri (9 dilim 28; BEYAZ; USS boyar)
#   kahve          fincan izi (antetli kâğıdın köşesinde, çok soluk)
#   kagit_2, kagit_3  öbür yapraklar (A sayfası, onay kuponu; lekeleri başka)             (9 dilim 56 / 56 / 72 / 76)
#   lif            kâğıt lifi katmanı (döşenir; kâğıdın üstüne çok saydam biner: .ev-lif)
# u391: KÂĞITLAR VE KIRTASİYE ARTIK 3B (oyuncu: "gerçekçi yap, düz duruyor; önce 3B yap"): kagit, kagit_2, kagit_3, kagit_kivrik,
# kart, atas, zimba, delik, lif → Tools/Blender/kurulum_evrak_3b.py (Unity: Kurye Tycoon > Blender > "Kurulum evrakını üret (3B
# kâğıtlar)" ve "… (toon)"; toon set Toon/ alt klasöründe). Aynı adlar, aynı tuval, aynı dilimler. Buradaki 2B çizimleri yalnız
# Blender çalıştırılana kadarki YER TUTUCU: bu betik o dosyalar VARSA üstlerine yazmaz (3B çizimi ezmesin); zorlamak için --2b
# (Toon/ klasörüne de aynılarını kopyalar). Kalem / mürekkep işaretleri (amblem, kahve, daire, kutu, tik, halka, muhur_kutu,
# leke*) hep buradan. Kat izi (katlanma) kaldırıldı (oyuncu: "kat izine gerek yok").
# Kullanım (repo kökünden, Unity'ye gerek yok): python3 Tools/kurulum_evrak.py [çıktı klasörü] [--2b]
import os, sys, math, random, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_ARG = [a for a in sys.argv[1:] if not a.startswith("--")]
IKI_B = "--2b" in sys.argv[1:]
CIKTI = _ARG[0] if _ARG else os.path.join(KOK, "Resources", "UI", "KurulumEvrak")
os.makedirs(CIKTI, exist_ok=True)
UC_B = ("kagit", "kagit_2", "kagit_3", "kagit_kivrik", "kart", "atas", "zimba", "delik", "lif")   # 3B betiğinin yazdıkları
RND = random.Random(417)
NP = np.random.default_rng(417)
K = 4                                   # üst örnekleme (çizim 4× büyük yapılır, küçültülür)

MUREKKEP = (40, 34, 52)                 # kontur (KurulumToon.uss ile aynı koyu)
KAGIT = (241, 231, 205)                 # kâğıdın ortası: DÜZ renk (USS'teki solma şeridi ve --kart bununla aynı olmalı)
KAGIT_SARI = (226, 204, 158)            # kenardaki sararma
GOLGE = (22, 18, 46, 112)               # sert gölge (sahnedeki mor-lacivert gölgeler)


def gurultu(w, h, olcek, oktav=3):
    """Yumuşak değer gürültüsü (0–1)."""
    top = np.zeros((h, w), np.float32)
    agirlik, a = 0.0, 1.0
    for _ in range(oktav):
        gw, gh = max(2, int(w / olcek) + 2), max(2, int(h / olcek) + 2)
        k = Image.fromarray((NP.random((gh, gw)) * 255).astype(np.uint8), "L").resize((w, h), Image.BICUBIC)
        top += np.asarray(k, np.float32) / 255.0 * a
        agirlik += a
        a *= 0.5
        olcek = max(1.0, olcek / 2.0)
    return top / agirlik


def kucult(im, w, h):
    return im.resize((w, h), Image.LANCZOS)


def yaz(ad, im):
    yol = os.path.join(CIKTI, ad + ".png")
    if ad in UC_B and not IKI_B and os.path.exists(yol):
        print("  %-16s atlandı (3B dosyası; 2B yer tutucuyu yazmak için --2b)" % ad)
        return
    im.save(yol, optimize=True)
    print("  %-16s %4d × %-4d %6.1f KB" % (ad, im.width, im.height, os.path.getsize(yol) / 1024.0))


def beyaz(alfa):
    """Alfa (L resim) → beyaz RGBA (USS / arayüz boyar)."""
    a = np.asarray(alfa, np.uint8)
    rgba = np.full(a.shape + (4,), 255, np.uint8)
    rgba[..., 3] = a
    return Image.fromarray(rgba, "RGBA")


def cizgi(d, noktalar, kalinlik, renk):
    """Yuvarlak uçlu, kalınlığı nokta nokta değişebilen çizgi. noktalar: (x, y) ya da (x, y, kalınlık çarpanı)."""
    for i in range(len(noktalar) - 1):
        a, b = noktalar[i], noktalar[i + 1]
        ka = kalinlik * (a[2] if len(a) > 2 else 1.0)
        kb = kalinlik * (b[2] if len(b) > 2 else 1.0)
        n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 1.5))
        for j in range(n + 1):
            t = j / n
            x, y, r = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, (ka + (kb - ka) * t) / 2.0
            d.ellipse((x - r, y - r, x + r, y + r), fill=renk)


# ---------------------------------------------------------------------------------------------- kâğıt
def kagit(ad, w, h, kivrik=False, leke_tohum=1):
    """9 dilimli kâğıt. Sayfa (8, 8) – (w − 22, h − 26) arasında; sağında / altında sert gölge. Ortası düz KAGIT."""
    W, H = w * K, h * K
    x0, y0, x1, y1 = 8 * K, 8 * K, (w - 22) * K, (h - 26) * K
    kont = 5 * K                                        # 2,5 px (1×) kontur
    kv = 56 * K if kivrik else 0                        # kıvrık köşenin kenarı

    def sekil(d, dx, dy, renk, ic=0):
        if kv:
            d.polygon([(x0 + ic + dx, y0 + ic + dy), (x1 - ic + dx, y0 + ic + dy), (x1 - ic + dx, y1 - kv - ic * 0.42 + dy),
                       (x1 - kv - ic * 0.42 + dx, y1 - ic + dy), (x0 + ic + dx, y1 - ic + dy)], fill=renk)
        else:
            d.rounded_rectangle((x0 + ic + dx, y0 + ic + dy, x1 - ic + dx, y1 - ic + dy), radius=max(1, 3 * K - ic // 2), fill=renk)

    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    sekil(d, 10 * K, 13 * K, GOLGE)                     # sert gölge (sağ alt)
    sekil(d, 0, 0, MUREKKEP + (255,))
    # yüz: ayrı katmanda boyanır (kenar sararması, leke, lif), sonra konturun içine maskeyle oturur
    maske = Image.new("L", (W, H), 0)
    sekil(ImageDraw.Draw(maske), 0, 0, 255, ic=kont)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    kenar = np.minimum(np.minimum(xx - (x0 + kont), (x1 - kont) - xx), np.minimum(yy - (y0 + kont), (y1 - kont) - yy)) / K
    kenar = np.clip(kenar, 0, None)                     # kenara uzaklık (2× px)
    t = np.clip(1.0 - kenar / 34.0, 0, 1) ** 1.8 * 0.62          # yumuşak sararma (dilimlerin içinde: 34 < 56)
    t = np.maximum(t, np.where(kenar < 7, 0.40, 0.0))            # kenarda ince düz bant (toon kademe)
    # köşe lekeleri: yalnız köşe dilimlerinde (kenar dilimleri uzatılınca bozulmasın)
    r = random.Random(leke_tohum)
    g = gurultu(W, H, 22 * K, 3)
    for (cx, cy, yar, guc) in [(x0 + 26 * K, y0 + 24 * K, 30 * K, 0.34), (x0 + 22 * K, y1 - 30 * K, 26 * K, 0.26),
                               (x1 - 30 * K, y0 + 20 * K, 24 * K, 0.22)]:
        cx += r.uniform(-6, 6) * K
        cy += r.uniform(-6, 6) * K
        u = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / yar
        leke = np.clip(1.0 - u - (g - 0.5) * 0.9, 0, 1)
        t = np.maximum(t, np.where(leke > 0.25, guc, 0.0) * np.clip(1.0 - kenar / 50.0, 0, 1))
    # lif: çok hafif, yalnız kenar bandında (ortası düz kalır)
    lif = (gurultu(W, H, 3 * K, 2) - 0.5) * 0.10 * np.clip(1.0 - kenar / 40.0, 0, 1)
    t = np.clip(t + lif, 0, 1)[..., None]
    yuz = np.asarray(KAGIT, np.float32) * (1 - t) + np.asarray(KAGIT_SARI, np.float32) * t
    # üst kenarda ince ışık (sıcak ışık yukarıdan): kenar dilimi içinde
    isik = np.clip(1.0 - (yy - (y0 + kont)) / (6 * K), 0, 1)[..., None] * 0.5
    yuz = yuz * (1 - isik) + np.asarray((252, 246, 228), np.float32) * isik
    yuz_im = Image.fromarray(np.clip(yuz, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    im.paste(yuz_im, (0, 0), maske)
    d = ImageDraw.Draw(im)
    if kv:
        # kıvrık köşe: öne katlanmış üçgen (kâğıdın açık renkli arkası), konturlu; altında sayfaya düşen sert gölge
        a, b = (x1, y1 - kv), (x1 - kv, y1)
        c = (x1 - kv * 0.90, y1 - kv * 0.90)
        d.polygon([(a[0] - kont, a[1] - 2 * K), (b[0] - 2 * K, b[1] - kont), (c[0] - 6 * K, c[1] - 6 * K)], fill=(206, 184, 140, 255))
        d.polygon([a, b, c], fill=MUREKKEP + (255,))
        ic = [(a[0] - kont * 1.35, a[1] - kont * 0.15), (b[0] - kont * 0.15, b[1] - kont * 1.35), (c[0] + kont * 0.8, c[1] + kont * 0.8)]
        d.polygon(ic, fill=(251, 245, 226, 255))
        orta = ((ic[0][0] + ic[1][0]) / 2, (ic[0][1] + ic[1][1]) / 2)
        d.polygon([ic[1], orta, ic[2]], fill=(236, 225, 196, 255))
    yaz(ad, kucult(im, w, h))


def kart(ad, w, h):
    W, H = w * K, h * K
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 4 * K, 4 * K, (w - 10) * K, (h - 12) * K
    d.rounded_rectangle((x0 + 5 * K, y0 + 7 * K, x1 + 5 * K, y1 + 7 * K), radius=7 * K, fill=(22, 18, 46, 96))
    d.rounded_rectangle((x0, y0, x1, y1), radius=7 * K, fill=MUREKKEP + (255,))
    d.rounded_rectangle((x0 + 3 * K, y0 + 3 * K, x1 - 3 * K, y1 - 3 * K), radius=5 * K, fill=(252, 247, 232, 255))
    d.rounded_rectangle((x0 + 3 * K, y1 - 9 * K, x1 - 3 * K, y1 - 3 * K), radius=4 * K, fill=(236, 226, 200, 255))
    d.rectangle((x0 + 3 * K, y1 - 9 * K, x1 - 3 * K, y1 - 6 * K), fill=(236, 226, 200, 255))
    yaz(ad, kucult(im, w, h))


# ---------------------------------------------------------------------------------------------- kırtasiye
def atas(ad="atas", w=52, h=132):
    """Çelik ataş: iki ilmek. Üst yarısı kâğıdın dışında, alt yarısı kâğıdın üstünde durur (arka teli çizilmez)."""
    W, H = w * K, h * K
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    def yol():
        # dış ilmek + iç ilmek (tek tel): sol alttan başlar, yukarı, üstten döner, aşağı, alttan döner, iç ilmek yukarı
        p = []
        xl, xr, xi = 11 * K, (w - 13) * K, (w - 24) * K
        yt, yb, yit, yib = 14 * K, (h - 16) * K, 34 * K, (h - 34) * K
        p.append((xl, yib - 8 * K))
        p.append((xl, yt + (xr - xl) / 2))
        for i in range(0, 13):                                  # üst kavis
            a = math.pi + i / 12 * math.pi
            p.append(((xl + xr) / 2 + math.cos(a) * (xr - xl) / 2, yt + (xr - xl) / 2 + math.sin(a) * (xr - xl) / 2))
        p.append((xr, yb - (xr - xi + 9 * K) / 2))
        rr = (xr - (xl + 9 * K)) / 2
        for i in range(0, 13):                                  # alt kavis (içe döner)
            a = 0 + i / 12 * math.pi
            p.append((xr - rr + math.cos(a) * rr, yb - rr + math.sin(a) * rr))
        p.append((xl + 9 * K, yit + rr * 0.8))
        r2 = (xi - (xl + 9 * K)) / 2
        for i in range(0, 13):                                  # iç üst kavis
            a = math.pi + i / 12 * math.pi
            p.append((xl + 9 * K + r2 + math.cos(a) * r2, yit + r2 + math.sin(a) * r2))
        p.append((xi, yib))
        return p

    p = yol()
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cizgi(ImageDraw.Draw(g), [(x + 4 * K, y + 5 * K) for x, y in p], 9 * K, (22, 18, 46, 255))
    g.putalpha(g.getchannel("A").point(lambda v: int(v * 0.36)))
    im.alpha_composite(g)
    d = ImageDraw.Draw(im)
    cizgi(d, p, 10 * K, MUREKKEP + (255,))
    cizgi(d, p, 5.2 * K, (176, 184, 204, 255))
    cizgi(d, [(x - 1.1 * K, y - 1.1 * K) for x, y in p[1:14]], 2.0 * K, (236, 240, 250, 255))       # parlama: üst kavis
    cizgi(d, [(x - 1.1 * K, y) for x, y in p[0:2]], 2.0 * K, (236, 240, 250, 255))
    yaz(ad, kucult(im, w, h))


def zimba(ad="zimba", w=52, h=22):
    W, H = w * K, h * K
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    p = [(8 * K, 9 * K), ((w - 10) * K, 9 * K)]
    cizgi(d, [(x + 3 * K, y + 5 * K) for x, y in p], 7 * K, (22, 18, 46, 92))
    cizgi(d, p, 9 * K, MUREKKEP + (255,))
    cizgi(d, p, 4.6 * K, (170, 178, 198, 255))
    cizgi(d, [(p[0][0] + 2 * K, p[0][1] - 1.2 * K), (p[1][0] - 8 * K, p[1][1] - 1.2 * K)], 1.6 * K, (238, 242, 252, 255))
    yaz(ad, kucult(im, w, h))


def delik(ad="delik", n=30):
    N = n * K
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((2 * K, 2 * K, N - 2 * K, N - 2 * K), fill=MUREKKEP + (255,))
    d.ellipse((5 * K, 5 * K, N - 5 * K, N - 5 * K), fill=(58, 48, 62, 255))            # arkadaki masa (gölgede)
    d.pieslice((5 * K, 5 * K, N - 5 * K, N - 5 * K), 200, 20, fill=(34, 28, 46, 255))  # kâğıdın kalınlığının gölgesi (üst yarı)
    d.ellipse((7.5 * K, 9 * K, N - 5 * K, N - 3.5 * K), fill=(58, 48, 62, 255))
    yaz(ad, kucult(im, n, n))


def lif(ad="lif", n=256):
    """Kâğıt lifi katmanının 2B yer tutucusu (döşenir): çok saydam koyu / açık benekler. 3B betiği aynı adı gerçek çizimden yazar."""
    g = gurultu(n, n, 3, 2) - 0.5 + (gurultu(n, n, 1.2, 1) - 0.5) * 0.6
    kay = np.roll(np.roll(g, n // 2, axis=0), n // 2, axis=1)          # dikişsiz: yarım kaydırılmış kopyayla, kenarda ağırlık 0
    k = (np.arange(n, dtype=np.float32) + 0.5) / n
    p = np.clip(np.minimum(k, 1 - k) / 0.25, 0, 1)
    p = p * p * (3 - 2 * p)
    w = np.minimum(p[:, None], p[None, :])
    g = g * w + kay * (1 - w)
    g = g / (g.std() + 1e-6)
    a = np.zeros((n, n, 4), np.float32)
    a[..., :3] = np.where((g < 0)[..., None], (104, 80, 50), (255, 250, 236))
    a[..., 3] = np.clip(np.abs(g) / 3.0, 0, 1) * 255 * 0.10 * np.where(g < 0, 1.0, 0.6)
    yaz(ad, Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA"))


def toon_kopya():
    """Toon seti (Toon/): 3B betiği toon kipinde buraya yazar; o çalışana kadar klasik dosyaların kopyası (yoksa ya da --2b)."""
    hedef = os.path.join(CIKTI, "Toon")
    os.makedirs(hedef, exist_ok=True)
    for ad in UC_B:
        a, b = os.path.join(CIKTI, ad + ".png"), os.path.join(hedef, ad + ".png")
        if os.path.exists(a) and (IKI_B or not os.path.exists(b)):
            shutil.copyfile(a, b)
            print("  Toon/%-11s kopyalandı" % ad)


def amblem(ad="amblem", n=104):
    """Antetteki hayali kurum amblemi: tırtıllı mühür, içinde bisiklet tekerleği ve koli. Tek renk mürekkep (lacivert)."""
    N = n * K
    c = N / 2
    renk = (44, 62, 122, 255)
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    dis = []
    for i in range(96):                                         # tırtıllı kenar
        a = i / 96 * math.tau
        r = (n / 2 - 3) * K * (1.0 if i % 2 == 0 else 0.955)
        dis.append((c + math.cos(a) * r, c + math.sin(a) * r))
    d.polygon(dis, fill=renk)
    r1 = (n / 2 - 8) * K
    d.ellipse((c - r1, c - r1, c + r1, c + r1), fill=(0, 0, 0, 0))
    r2 = (n / 2 - 11) * K
    d.ellipse((c - r2, c - r2, c + r2, c + r2), outline=renk, width=int(1.6 * K))
    for i in range(28):                                         # yazı yerine nokta dizisi (okunmayan çevre yazısı)
        a = i / 28 * math.tau
        r = (n / 2 - 16.5) * K
        if i % 7 == 0:
            yil = 2.6 * K
            d.regular_polygon((c + math.cos(a) * r, c + math.sin(a) * r, yil), 4, rotation=45, fill=renk)
        else:
            d.ellipse((c + math.cos(a) * r - K, c + math.sin(a) * r - K, c + math.cos(a) * r + K, c + math.sin(a) * r + K), fill=renk)
    r3 = (n / 2 - 22) * K
    d.ellipse((c - r3, c - r3, c + r3, c + r3), outline=renk, width=int(2.4 * K))
    for i in range(12):                                         # jant telleri
        a = i / 12 * math.tau + 0.13
        cizgi(d, [(c, c), (c + math.cos(a) * (r3 - 2 * K), c + math.sin(a) * (r3 - 2 * K))], 1.1 * K, renk)
    # ortada koli (jantın önünde): kâğıt rengiyle boşaltılmış kutu + bant
    b = 12.5 * K
    d.rounded_rectangle((c - b - 2 * K, c - b - 2 * K, c + b + 2 * K, c + b + 2 * K), radius=3 * K, fill=(0, 0, 0, 0))
    d.rounded_rectangle((c - b, c - b, c + b, c + b), radius=2 * K, fill=renk)
    d.rectangle((c - b + 3 * K, c - b + 3 * K, c + b - 3 * K, c + b - 3 * K), fill=(0, 0, 0, 0))
    d.rectangle((c - 2.6 * K, c - b, c + 2.6 * K, c + b), fill=renk)
    d.rectangle((c - b, c - 5 * K, c + b, c - 2.2 * K), fill=renk)
    yaz(ad, kucult(im, n, n))


def kahve(ad="kahve", n=150):
    """Fincan izi: kesik, düzensiz halka; çok soluk kahverengi."""
    N = n * 2
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    c = N / 2
    g = gurultu(N, N, 26, 3)
    r = np.sqrt((xx - c) ** 2 + (yy - c) ** 2) + (g - 0.5) * 9
    aci = np.arctan2(yy - c, xx - c)
    halka = np.clip(1 - np.abs(r - N * 0.40) / 5.0, 0, 1)
    ic = np.clip(1 - np.abs(r - N * 0.375) / 9.0, 0, 1) * 0.35
    kesik = np.clip((np.sin(aci * 1.5 + 0.8) + 0.55 + (gurultu(N, N, 60, 2) - 0.5) * 1.4) * 2.2, 0, 1)
    a = np.clip(np.maximum(halka, ic) * kesik, 0, 1)
    a = np.where(a > 0.3, 0.5 + 0.5 * (a > 0.75), 0.0) * 0.30      # iki düz kademe (toon)
    rgba = np.zeros((N, N, 4), np.float32)
    rgba[..., :3] = (140, 92, 46)
    rgba[..., 3] = a * 255
    im = Image.fromarray(rgba.astype(np.uint8), "RGBA").filter(ImageFilter.GaussianBlur(0.8))
    yaz(ad, kucult(im, n, n))


# ---------------------------------------------------------------------------------------------- tükenmez kalem
def kalem_yolu(noktalar, tit=0.6, tohum=1):
    """Elle çizilmiş gibi: noktalara hafif titreme ve basınç (kalınlık) değişimi ekler."""
    r = random.Random(tohum)
    n = len(noktalar)
    cik = []
    for i, (x, y) in enumerate(noktalar):
        t = i / max(1, n - 1)
        bas = 0.72 + 0.38 * math.sin(t * math.pi) ** 0.6 + r.uniform(-0.05, 0.05)       # uçlarda ince
        cik.append((x + r.uniform(-tit, tit) * K, y + r.uniform(-tit, tit) * K, bas))
    return cik


def daire(ad="daire", w=128, h=68, dil=30):
    """Yuvarlak içine alma (9 dilim): köşeler geniş kavis, kenarlar düz; kapanış sol üstte bindirmeli ve kuyruklu."""
    W, H = w * K, h * K
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    m, r = 6 * K, (dil - 7) * K
    p = []

    def kose(cx, cy, a0, a1, yar, adim=14, kay=(0, 0)):
        for i in range(adim + 1):
            a = math.radians(a0 + (a1 - a0) * i / adim)
            p.append((cx + math.cos(a) * yar + kay[0], cy + math.sin(a) * yar + kay[1]))

    # sol üstten başla (hafif içeriden), saat yönünde dön, başlangıcı geçip dışarı taş
    kose(m + r, m + r, 215, 270, r, 8, (1.5 * K, 2.5 * K))
    p.append((W / 2, m + 1.0 * K))
    kose(W - m - r, m + r, 270, 360, r)
    kose(W - m - r, H - m - r, 0, 90, r)
    p.append((W / 2, H - m - 0.5 * K))
    kose(m + r, H - m - r, 90, 180, r)
    kose(m + r, m + r, 180, 262, r, 12, (-1.0 * K, -1.5 * K))
    p.append((m + r + 9 * K, m - 2.5 * K))                       # kuyruk: kapanışı geçip dışarı
    cizgi(d, kalem_yolu(p, 0.25, 3), 4.6 * K, 255)
    yaz(ad, beyaz(kucult(im, w, h)))


def kutu(ad="kutu", n=36):
    N = n * K
    im = Image.new("L", (N, N), 0)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((5 * K, 5 * K, N - 5 * K, N - 5 * K), radius=2 * K, outline=255, width=int(3.2 * K))
    yaz(ad, beyaz(kucult(im, n, n)))


def tik(ad="tik", n=52):
    N = n * K
    im = Image.new("L", (N, N), 0)
    d = ImageDraw.Draw(im)
    p = [(9, 27), (13, 31), (17, 37), (20, 42), (24, 34), (30, 24), (37, 15), (45, 7)]
    cizgi(d, kalem_yolu([(x * K, y * K) for x, y in p], 0.3, 5), 6.4 * K, 255)
    yaz(ad, beyaz(kucult(im, n, n)))


def halka(ad="halka", n=64):
    N = n * K
    im = Image.new("L", (N, N), 0)
    d = ImageDraw.Draw(im)
    c = N / 2
    p = []
    for i in range(0, 47):
        a = math.radians(-120 + i / 44 * 372)                   # bir turdan biraz fazla (bindirme)
        rr = (n / 2 - 7) * K * (1.0 + 0.045 * math.sin(a * 2 + 0.6)) - i * 0.05 * K
        p.append((c + math.cos(a) * rr * 1.03, c + math.sin(a) * rr * 0.97))
    cizgi(d, kalem_yolu(p, 0.2, 8), 5.0 * K, 255)
    yaz(ad, beyaz(kucult(im, n, n)))


def muhur_kutu(ad="muhur_kutu", n=96, dil=28):
    """Mühür yerinin köşe işaretleri: dört köşede L; kenarlarda kesik çizgi yerine tek kısa çentik (dilim uzar, bozulmaz)."""
    N = n * K
    im = Image.new("L", (N, N), 0)
    d = ImageDraw.Draw(im)
    m, u, kal = 5 * K, (dil - 8) * K, int(2.6 * K)
    for (x, y, sx, sy) in [(m, m, 1, 1), (N - m, m, -1, 1), (m, N - m, 1, -1), (N - m, N - m, -1, -1)]:
        d.line([(x, y + sy * u), (x, y), (x + sx * u, y)], fill=255, width=kal, joint="curve")
    yaz(ad, beyaz(kucult(im, n, n)))


def lekeler(n=52):
    """Mürekkep lekeleri: düzensiz damla (4 çeşit). leke_i: beyaz dolgu (boyanır); leke_cizgi_i: kontur + ıslak parlama."""
    N = n * K
    for i in range(4):
        r = random.Random(40 + i)
        c = N / 2
        faz = [r.uniform(0, math.tau) for _ in range(4)]
        gen = [r.uniform(0.035, 0.075), r.uniform(0.02, 0.05), r.uniform(0.012, 0.03), r.uniform(0.006, 0.016)]
        kenar = []
        for j in range(180):
            a = j / 180 * math.tau
            rr = 1.0
            for k_, (f, g) in enumerate(zip(faz, gen)):
                rr += g * math.sin(a * (k_ + 2) + f)
            rr *= (n / 2 - 7.5) * K
            kenar.append((c + math.cos(a) * rr, c + math.sin(a) * rr))
        dolgu = Image.new("L", (N, N), 0)
        ImageDraw.Draw(dolgu).polygon(kenar, fill=255)
        # küçük sıçrama damlası (her lekede başka yerde)
        a = r.uniform(0, math.tau)
        sx, sy, sr = c + math.cos(a) * (n / 2 - 4.5) * K, c + math.sin(a) * (n / 2 - 4.5) * K, r.uniform(1.6, 2.4) * K
        ImageDraw.Draw(dolgu).ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=255)
        yaz("leke_%d" % (i + 1), beyaz(kucult(dolgu, n, n)))
        # kontur: dolgunun genişletilmişi − dolgu
        dis = dolgu.filter(ImageFilter.MaxFilter(int(2.2 * K) * 2 + 1))
        kontur = np.clip(np.asarray(dis, np.float32) - np.asarray(dolgu, np.float32) * 0.0, 0, 255)
        ic = np.asarray(dolgu.filter(ImageFilter.MinFilter(int(1.2 * K) * 2 + 1)), np.float32)
        cerceve = np.clip(kontur - ic, 0, 255)
        ust = np.zeros((N, N, 4), np.float32)
        ust[..., :3] = MUREKKEP
        ust[..., 3] = cerceve
        ust_im = Image.fromarray(ust.astype(np.uint8), "RGBA")
        d = ImageDraw.Draw(ust_im)
        # ıslak parlama: sol üstte kısa beyaz yay ve nokta
        yay = []
        for j in range(9):
            a = math.radians(196 + j * 7.5)
            yay.append((c + math.cos(a) * (n / 2 - 15.5) * K, c + math.sin(a) * (n / 2 - 15.5) * K))
        cizgi(d, yay, 2.6 * K, (255, 255, 255, 150))
        a = math.radians(272)
        px, py = c + math.cos(a) * (n / 2 - 15.5) * K, c + math.sin(a) * (n / 2 - 15.5) * K
        d.ellipse((px - 1.5 * K, py - 1.5 * K, px + 1.5 * K, py + 1.5 * K), fill=(255, 255, 255, 150))
        # alt sağda koyu yarım ay (toon gölge kademesi)
        golge = Image.new("L", (N, N), 0)
        ImageDraw.Draw(golge).polygon(kenar, fill=255)
        kay = Image.new("L", (N, N), 0)
        kay.paste(golge, (int(-3.2 * K), int(-3.6 * K)))
        ay = np.clip(np.asarray(golge, np.float32) - np.asarray(kay, np.float32), 0, 255) * (ic > 0)
        g = np.zeros((N, N, 4), np.float32)
        g[..., :3] = (20, 14, 40)
        g[..., 3] = ay * 0.22
        ust_im = Image.alpha_composite(Image.fromarray(g.astype(np.uint8), "RGBA"), ust_im)
        yaz("leke_cizgi_%d" % (i + 1), kucult(ust_im, n, n))


if __name__ == "__main__":
    print("Kurulum evrak dokuları →", CIKTI)
    kagit("kagit", 256, 256, False, 1)
    kagit("kagit_kivrik", 288, 288, True, 2)
    kart("kart", 96, 96)
    atas()
    zimba()
    delik()
    amblem()
    kahve()
    daire()
    kutu()
    tik()
    halka()
    muhur_kutu()
    lekeler()
    # u391: sonradan eklenenler EN SONDA (rastgele sayı sırası değişmesin: yukarıdaki resimler bayt bayt aynı kalır)
    kagit("kagit_2", 256, 256, False, 3)
    kagit("kagit_3", 256, 256, False, 5)
    lif()
    toon_kopya()
