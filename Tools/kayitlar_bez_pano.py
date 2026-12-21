# Kurye Tycoon · Kayıtlı oyunlar ekranı: açıklama yazısının DİKDÖRTGEN bez panosu (u377 deneme; UiKayitlarBez.cs).
# Çıktı: Resources/UI/ArayuzToon/bez_pano.png (u377: iple asılı; kuşgözlü) ve bez_pano_duz.png (u378: duvara bantla
# YAPIŞTIRILMIŞ; UiKayitlarSahne.cs > KysBezTutturma = KoseBant). İkisi aynı kumaş, aynı dosya düzeni; "duz" olanda kuşgözü ve
# kuşgözlerinden inen gergi kırışıkları yok (asılı değil, köşeleri bantlı: bantları arayüz çizer, OdulArayuz/bant*.png),
# gölgesi duvara oturmuş (kayması 2,6 × 4,0 → 1,1 × 1,7 px, biraz daha soluk).
# u379: bez_pano_serbest.png (KysBezTutturma = ArkadanBant: üst kenarının ortasından, arkasındaki tek bantla tutturulmuş,
# geri kalanı serbest, sürekli salınır). Aynı kuşgözsüz kumaş; üst ortadaki tutturma noktasından yanlara inen çok hafif iki
# gergi kırışığı var. GÖLGE BEZİN RESMİNDE YOK: bez duvardan kalkıp indikçe gölgesi kayar, bu yüzden arayüz gölgeyi ayrı bir
# ağ olarak çizer; dosyanın altında (dikiş şeridinin altında) bezin BEYAZ, yumuşak kenarlı siluetidir (rengi ve saydamlığı
# koddan: toon lavanta, klasik nötr koyu).
#
# Dalgalı bez afişin (bez_afis.png; Tools/Blender/kurulum_form.py > esya_bez_afis, 3B + toon) KUMAŞINDAN türetilir: aynı
# keten rengi, aynı dokuma (afişin içinden alınan ince doku), aynı kıvrım / leke tonları, aynı kenar bandı, pirinç
# kuşgözü ve lavanta toon gölgesi; yalnız şekil düz kenarlı dikdörtgen (köşeler ~1,5 px yumuşak). Blender gerekmez.
#
# Dosya düzeni (2× çözünürlük: 1 tasarım pikseli = 2 doku pikseli; afişle aynı keskinlik):
#   üst 640 × 200   9 dilimli pano: çevrede 10 px (tasarım) gölge payı, içinde 300 × 80'lik bez. Arayüz köşeleri (32 px:
#                   gölge payı + kenar bandı + kuşgözü) olduğu gibi, ortayı gererek çizer (UiKayitlarBez.cs kendi ağını
#                   kurar; USS dilimi kullanılmaz). DİKİŞ ÇİZGİSİ BU RESİMDE YOK: ortası gerilince kesik çizgiler uzayıp
#                   kısalmasın diye arayüz her dikişi aşağıdaki parçadan tek tek çizer (her boyda aynı dikiş).
#   alt şerit       tek dikiş parçası: (8, 208)–(24, 216), saydam zeminde koyu kahve kısa çizgi (8 × 4 tasarım pikseli).
#   (yalnız serbest) dikiş şeridinin altında 640 × 200: gölge silueti, panoyla aynı düzende (10 px pay, 9 dilim).
# Bu ölçüler UiKayitlarBez.cs'teki KbzDoku* sabitleriyle aynı olmalı.
#
# Kullanım (repo kökünden, Unity'ye gerek yok): python3 Tools/kayitlar_bez_pano.py [çıktı klasörü]
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KAYNAK = os.path.join(KOK, "Resources", "UI", "ArayuzToon", "bez_afis.png")
CIKTI = sys.argv[1] if len(sys.argv) > 1 else os.path.join(KOK, "Resources", "UI", "ArayuzToon")
NP = np.random.default_rng(377)

# ---- ölçüler (tasarım pikseli; doku = × 2)
K = 2                    # doku pikseli / tasarım pikseli
PAY = 10                 # bezin çevresindeki gölge payı
BEZ_G, BEZ_Y = 300, 80   # bezin resimdeki boyu
SERIT = 12               # alttaki dikiş şeridinin boyu
G, Y = BEZ_G + 2 * PAY, BEZ_Y + 2 * PAY           # 320 × 100
BANT = 6.75              # kenar bandının eni (afişte 13,5 doku pikseli)
KOSE = 1.6               # köşe yuvarlaklığı
KUSGOZU = (8.8, 8.4, 5.0, 2.7)   # kuşgözü: merkez (bezin köşesinden x, y), dış ve delik yarıçapı (afişten ölçüldü)
GOLGE = (2.6, 4.0)       # toon gölgenin kayması (sağa, aşağı)
GOLGE_DUZ = (1.1, 1.7)   # u378 duvara yapışık bez: gölge bezin hemen dibinde
GOLGE_ALFA_DUZ = 88
GOLGE_BULANIK_SERBEST = 1.5   # u379 serbest bez: gölge silueti bezden biraz yumuşak (duvardan kalkık); doku pikseli

# ---- renkler (afişten ölçüldü)
KETEN = np.array([218, 202, 172], np.float32)
BANT_RENK = np.array([176, 149, 108], np.float32)
BANT_KOYU = np.array([150, 124, 88], np.float32)
PIRINC = (138, 112, 44)
PIRINC_ACIK = (178, 150, 70)
PIRINC_KOYU = (96, 76, 34)
DELIK = (40, 36, 62)
GOLGE_RENK = (55, 46, 75)
GOLGE_ALFA = 102
DIKIS = (92, 68, 46)

SS = 3                   # kenar yumuşatma için üst örnekleme (çizimler K × SS ile yapılır, sonra küçültülür)


def afis_dokusu():
    """Afişin kumaşından ince dokuma (yüksek frekans) ve kıvrım / leke tonu (alçak frekans; ortalaması 1)."""
    a = np.asarray(Image.open(KAYNAK).convert("RGB"), np.float32)
    ic = a[94:180, 110:1170]                       # bandın ve kuşgözlerinin içinde kalan düz kumaş
    gri = ic.mean(axis=2)
    yumusak = np.asarray(Image.fromarray(np.clip(gri, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3.0)), np.float32)
    dokuma = gri - yumusak                          # ± birkaç ton: keten ipliklerinin ızgarası
    ton = yumusak / yumusak.mean()
    return dokuma, ton


def dose(d, w, h):
    """Dokuyu aynalayarak w × h'ye döşer (ek yeri görünmez)."""
    yy, xx = d.shape
    satir = np.concatenate([d, d[:, ::-1]], axis=1)
    while satir.shape[1] < w:
        satir = np.concatenate([satir, satir], axis=1)
    blok = np.concatenate([satir, satir[::-1]], axis=0)
    while blok.shape[0] < h:
        blok = np.concatenate([blok, blok], axis=0)
    return blok[:h, :w]


def maske(ciz, w, h):
    """ciz(ImageDraw, ölçek) ile üst örneklenmiş siyah-beyaz maske (0–1)."""
    m = Image.new("L", (w * SS, h * SS), 0)
    ciz(ImageDraw.Draw(m), K * SS)
    return np.asarray(m.resize((w, h), Image.LANCZOS), np.float32) / 255.0


def uret(yapisik=False, serbest=False):
    """yapisik = False: bez_pano.png (iple asılı, kuşgözlü); True: bez_pano_duz.png (duvara bantlı: kuşgözü ve gergi yok).
    serbest = True: bez_pano_serbest.png (arkadan tek bantla tutturulmuş: kuşgözsüz, gölgesiz + altında gölge silueti)."""
    yapisik = yapisik or serbest
    w, h = G * K, Y * K
    dokuma, ton = afis_dokusu()

    # kumaşın alanı ve kenar bandı
    x0, y0, x1, y1 = PAY, PAY, PAY + BEZ_G, PAY + BEZ_Y
    bez = maske(lambda d, s: d.rounded_rectangle([x0 * s, y0 * s, x1 * s - 1, y1 * s - 1], radius=KOSE * s, fill=255), w, h)
    ic = maske(lambda d, s: d.rectangle([(x0 + BANT) * s, (y0 + BANT) * s, (x1 - BANT) * s - 1, (y1 - BANT) * s - 1], fill=255), w, h)

    # keten: afişin dokuması döşenir; kıvrım / leke tonu afişin sol yarısından (çapraz kıvrımlar) bezin boyuna gerilir
    dk = dose(dokuma, w, h)
    tn = Image.fromarray(np.clip(ton[:, 40:640] * 128.0, 0, 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
    tn = np.asarray(tn, np.float32) / 128.0
    tn = 1.0 + (tn - 1.0) * 1.15                    # küçük panoda kıvrım biraz daha okunur
    # kuşgözlerinden aşağı inen hafif gergi kırışıkları (asılı bez: ağırlık köşelerden taşınır)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    gergi = np.zeros((h, w), np.float32)
    for kx, yon in (() if yapisik else ((x0 + KUSGOZU[0], 1.0), (x1 - KUSGOZU[0], -1.0))):
        dx = (xx / K - kx) * yon
        dy = yy / K - (y0 + KUSGOZU[1])
        r = np.hypot(dx, dy)
        aci = np.arctan2(dy, np.maximum(dx, 1e-3))
        for a0, guc, en in ((0.30, 0.050, 0.10), (0.62, 0.038, 0.12), (1.00, 0.030, 0.13)):
            gergi += guc * np.exp(-((aci - a0) / en) ** 2) * np.exp(-r / 46.0) * (r > 5.5) * (dx > 0)
    if serbest:
        # tek tutturma noktası (üst kenarın ortası): ağırlık oradan taşınır, iki yana aşağı inen çok hafif gergi kırışığı
        for yon in (1.0, -1.0):
            dx = (xx / K - (x0 + x1) * 0.5) * yon
            dy = yy / K - y0
            r = np.hypot(dx, dy)
            aci = np.arctan2(dy, np.maximum(dx, 1e-3))
            for a0, guc, en in ((0.34, 0.026, 0.11), (0.74, 0.020, 0.14)):
                gergi += guc * np.exp(-((aci - a0) / en) ** 2) * np.exp(-r / 70.0) * (r > 7.0) * (dx > 0)
    tn = tn * (1.0 - gergi)

    rgb = np.zeros((h, w, 3), np.float32)
    kumas = KETEN[None, None, :] * tn[..., None] + dk[..., None] * 1.0
    bant = BANT_RENK[None, None, :] * (0.985 + 0.03 * (tn[..., None] - 1.0)) + dk[..., None] * 0.75
    rgb = bant * (1.0 - ic[..., None]) + kumas * ic[..., None]

    # bandın iç kenarı: katın gölgesi (ince koyu çizgi), dış kenarda ince koyu kontur
    ic_buyuk = np.asarray(Image.fromarray((ic * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)), np.float32) / 255.0
    kat = np.clip(ic_buyuk - ic, 0, 1)
    rgb = rgb * (1.0 - 0.55 * kat[..., None]) + BANT_KOYU[None, None, :] * 0.55 * kat[..., None]
    bez_kucuk = np.asarray(Image.fromarray((bez * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)), np.float32) / 255.0
    kontur = np.clip(bez - bez_kucuk, 0, 1)
    rgb = rgb * (1.0 - 0.35 * kontur[..., None]) + BANT_KOYU[None, None, :] * 0.35 * kontur[..., None]
    # bandın alt ve sağ kenarı bir ton koyu (toon: ışık sol üstten)
    alt = np.clip((yy / K - (y1 - BANT)) / BANT, 0, 1) * (1.0 - ic)
    sag = np.clip((xx / K - (x1 - BANT)) / BANT, 0, 1) * (1.0 - ic)
    rgb *= (1.0 - 0.05 * np.maximum(alt, sag))[..., None]

    img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    img.putalpha(Image.fromarray((bez * 255).astype(np.uint8)))

    # kuşgözleri (dört köşe): pirinç halka, üst solda açık, alt sağda koyu; lacivert delik; altında ince gölge
    kat2 = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(kat2)
    s = K * SS
    for kx, ky in (() if yapisik else ((x0 + KUSGOZU[0], y0 + KUSGOZU[1]), (x1 - KUSGOZU[0], y0 + KUSGOZU[1]),
                                       (x0 + KUSGOZU[0], y1 - KUSGOZU[1]), (x1 - KUSGOZU[0], y1 - KUSGOZU[1]))):
        ro, ri = KUSGOZU[2], KUSGOZU[3]

        def daire(cx, cy, r, renk):
            d.ellipse([(cx - r) * s, (cy - r) * s, (cx + r) * s, (cy + r) * s], fill=renk)
        daire(kx + 0.7, ky + 1.0, ro + 0.2, GOLGE_RENK + (90,))        # kumaşa düşen gölge
        daire(kx, ky, ro, PIRINC_KOYU + (255,))
        daire(kx - 0.35, ky - 0.45, ro - 0.55, PIRINC + (255,))
        daire(kx - 0.9, ky - 1.1, ro - 2.0, PIRINC_ACIK + (255,))     # üst sol parlak bant
        daire(kx, ky, ri + 0.9, PIRINC + (255,))
        daire(kx, ky, ri + 0.45, PIRINC_KOYU + (255,))
        daire(kx, ky, ri, DELIK + (255,))
        daire(kx + 0.5, ky + 0.6, ri - 0.9, (52, 46, 78, 255))        # deliğin içinde duvarın tonu
    kat2 = kat2.resize((w, h), Image.LANCZOS)
    img.alpha_composite(kat2)

    # toon gölge: bezin sağa-aşağı kaymış düz lavanta kopyası, kenarı çok az yumuşak
    gk, ga = (GOLGE_DUZ, GOLGE_ALFA_DUZ) if yapisik else (GOLGE, GOLGE_ALFA)
    gm = Image.new("L", (w * SS, h * SS), 0)
    ImageDraw.Draw(gm).rounded_rectangle([(x0 + gk[0]) * s, (y0 + gk[1]) * s, (x1 + gk[0]) * s - 1, (y1 + gk[1]) * s - 1],
                                         radius=(KOSE + 0.6) * s, fill=255)
    gm = gm.resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.9))
    golge = Image.new("RGBA", (w, h), GOLGE_RENK + (0,))
    golge.putalpha(Image.fromarray((np.asarray(gm, np.float32) * (ga / 255.0)).astype(np.uint8)))
    pano = img if serbest else Image.alpha_composite(golge, img)

    # dosya: üstte pano, altta dikiş parçası (serbest: onun da altında gölge silueti)
    tam = Image.new("RGBA", (w, h + SERIT * K + (h if serbest else 0)), (0, 0, 0, 0))
    tam.paste(pano, (0, 0))
    dm = Image.new("L", (16 * SS, 8 * SS), 0)
    # 8 × 4 tasarım pikselinde ortalı kısa çizgi: 4,3 × 1,05 px, uçları yuvarlak
    u, kal = 4.3, 1.05
    ImageDraw.Draw(dm).rounded_rectangle([(4 - u / 2) * s, (2 - kal / 2) * s, (4 + u / 2) * s, (2 + kal / 2) * s], radius=kal / 2 * s, fill=255)
    dm = dm.resize((16, 8), Image.LANCZOS)
    dikis = Image.new("RGBA", (16, 8), DIKIS + (0,))
    dikis.putalpha(Image.fromarray((np.asarray(dm, np.float32) * 0.92).astype(np.uint8)))
    tam.paste(dikis, (8, h + 8))

    # saydam piksellerin rengi komşu renge yayılır (çift doğrusal süzmede kenarda siyah saçak olmasın)
    a = np.asarray(tam, np.uint8).copy()
    saydam = a[..., 3] == 0
    a[saydam, 0], a[saydam, 1], a[saydam, 2] = GOLGE_RENK
    a[h:, :, 0][a[h:, :, 3] == 0] = DIKIS[0]
    a[h:, :, 1][a[h:, :, 3] == 0] = DIKIS[1]
    a[h:, :, 2][a[h:, :, 3] == 0] = DIKIS[2]
    if serbest:
        # gölge silueti: bezin kaymamış, beyaz, yumuşak kenarlı kopyası (yeri ve rengi arayüz verir)
        sm = Image.new("L", (w * SS, h * SS), 0)
        ImageDraw.Draw(sm).rounded_rectangle([x0 * s, y0 * s, x1 * s - 1, y1 * s - 1], radius=(KOSE + 0.6) * s, fill=255)
        sm = sm.resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(GOLGE_BULANIK_SERBEST))
        g0 = h + SERIT * K
        a[g0:, :, :3] = 255
        a[g0:, :, 3] = np.asarray(sm, np.uint8)
    os.makedirs(CIKTI, exist_ok=True)
    yol = os.path.join(CIKTI, "bez_pano_serbest.png" if serbest else "bez_pano_duz.png" if yapisik else "bez_pano.png")
    Image.fromarray(a, "RGBA").save(yol, optimize=True)
    print("yazıldı:", yol, a.shape[1], "x", a.shape[0])


if __name__ == "__main__":
    uret()
    uret(yapisik=True)
    uret(serbest=True)
