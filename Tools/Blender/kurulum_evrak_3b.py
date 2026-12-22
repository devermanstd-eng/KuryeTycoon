# -*- coding: utf-8 -*-
"""Kurye Tycoon - Kurulum (sirket kurma) ekraninin EVRAK kagitlari ve kirtasiyesi, GERCEK 3B modelden (u391).

Oyuncu (21.12): "Kagit tasarimi en iyisi ama gercekci yap, su an duz duruyor; tipki sahnenin diger parcalari gibi once 3B yap,
sonra bu formata cevir." + "Kat izine gerek yok." Onceki dokular Tools/kurulum_evrak.py'nin duz 2B cizimiydi (duz renk + kalin
kontur + kaydirilmis sert golge). Burada her parca Blender'da modellenir, Cycles ile cizilir ve AYNI dosya adlarina, AYNI tuval
olcusune, AYNI dilimlere yazilir (Resources/UI/Arayuz/KurulumEvrak.uss'e dokunmak gerekmez):

  kagit.png        256 x 256, 9 dilim 56 / 56 / 72 / 76. Yaprak tuvalde (8, 8) - (234, 230). Antetli form, alt nushalar.
  kagit_2.png      ayni olcu, baska yaprak (koseleri baska kalkmis): A sayfasi.
  kagit_3.png      ayni olcu, baska yaprak: onay kuponu.
  kagit_kivrik.png 288 x 288, 9 dilim 56 / 56 / 110 / 114. Yaprak (8, 8) - (266, 262); sag alt kosesi GERCEKTEN kivrik (kagit
                   silindire sarilir, arka yuzu gorunur, altina golge duser, kosenin acildigi yerden alttaki nusha gorunur):
                   B sayfasi ve "Nasil oynanir?" yazisi.
  kart.png         96 x 96, 9 dilim 28. Onizleme kartviziti: kalin karton (0,35 mm), yuvarlak kose, pahli kenar.
  atas.png         52 x 132. Celik tel atas (boru; ic ilmek biraz yukarida), kagida golgesi.
  zimba.png        52 x 22. Zimba teli (sirt + kagida giren iki bacak).
  delik.png        30 x 30. Dosya deligi: delinmis kagit parcasi koyu masanin ustunde; yalniz deligin ici ve agzi yazilir
                   (kagidin kalinliginin golgesi deligin icine duser).
  lif.png          256 x 256, DOSENIR (arayuzde 128 px; .ev-lif). Kagit lifi / hafif leke: ayri katman. Kagidin ortasi dokuda
                   DUZ renk kalir (9 dilim uzar; kayan icerigin solma seridi o renkte: KsEvrakKagitRenk), lif onun ustune biner.

Gercek olan ne: kose kalkmasi ve kenarlarin hafif kalkmasi (yukseklik alani), kivrik kose, kagit lifi kabartisi (malzeme),
metal tel, delik, ve HEPSININ golgesi (golge yakalayan duzlem: kagidin masaya / alttaki kagida dusen golgesi kalkan kosede
uzar ve yumusar, yatan kenarda incedir). Kat izi YOK. Dil iceren hicbir yazi YOK (yazilar arayuzde).
9 dilim kisiti: kenar ortalari arayuzde uzar; bu yuzden dalgalanma yalniz kose dilimlerinde, kenar boyunca kalkma her yerde
esit. dilim_duzle() cizimden sonra kenar seritlerini uzama yonunde ortalar, ortayi duz renge ceker, koseleri seritlere
yumusakca baglar (dikis olmaz) - saf numpy, Blender'siz denenebilir (asagida "saf Python").

Iki set:
  klasik (varsayilan)       -> Resources/UI/KurulumEvrak/            tek Cycles cizimi (AgX), yumusak gercek golge, kontur yok.
  toon (KURYE_EVRAK_STIL=toon) -> Resources/UI/KurulumEvrak/Toon/    + toon_gecis.py pass'leri, dort sert isik kademesi
                               (kurulum_form.py / kurulum_sahne.py > KS_TOON_AYAR renkleri), koyu kontur, golge gercek
                               golgenin sert esiklenmisi (lavanta-lacivert).
Isik kurulum_sahne.py > isiklar_kur'dan: sicak gunes (1.0, 0.86, 0.66) soldan (kapidan) + serin gok dolgusu (0.78, 0.88, 1.0);
kagitlar masada, kamera tam ustten (dik, ortografik; kurulum_form.py gibi). Gunes yuksekligi masaya gore 40 derece (sahnedeki
25 derece duvara gore).

Unity: Kurye Tycoon > Blender > "Kurulum evrakini uret (3B kagitlar)" ve "... (toon)" (Editor/BlenderCalistir.cs).
Elle: blender -b --factory-startup -P kurulum_evrak_3b.py  (KURYE_TYCOON_KOK = Assets/KuryeTycoon; yoksa ~/FoxCourier/...).
Yalniz bazi parcalar: KURYE_EVRAK_SADECE=kagit,atas. Ayar: ~/FoxCourier/hud_icons_final/kurulum_evrak/cfg.json (AYAR).
Sure: 9 kucuk kare (en buyugu 864 px), klasik ~1-2 dk, toon ~2-4 dk (GPU'suz biraz daha).
Kalem / murekkep isaretleri (daire, tik, kutu, halka, leke, amblem, muhur kutusu, kahve) 2B kalir: Tools/kurulum_evrak.py.
"""
import os, math, json, time, traceback

try:
    import bpy
    import bmesh
    from mathutils import Vector
except ImportError:          # saf Python kisimlari (dilim_duzle, dosenir, yaprak_nokta, yollar) Blender'siz denenebilsin
    bpy = bmesh = Vector = None

_kok = os.environ.get("KURYE_TYCOON_KOK", "")
TOON = os.environ.get("KURYE_EVRAK_STIL", "").strip().lower() == "toon"
OUT_DIR = os.path.join(os.path.expanduser("~"), "FoxCourier", "hud_icons_final", "kurulum_evrak" + ("_toon" if TOON else ""))
CIKTI = (os.path.join(_kok, "Resources", "UI", "KurulumEvrak", "Toon") if TOON else os.path.join(_kok, "Resources", "UI", "KurulumEvrak")) if _kok else OUT_DIR

AYAR = dict(
    ust_ornek=3,             # cizim cozunurlugu carpani (sonra on carpimli kucultulur)
    ornek=96,                # Cycles ornek sayisi
    m_px=0.00028,            # doku pikseli kac metre (arayuz pikseli 0,56 mm: 384 px'lik sayfa ~ A4 eni)
    gunes=3.2,               # gunes (W/m2)
    gunes_yukseklik=40.0,    # derece (masaya gore)
    gunes_aci=1.6,           # gunes diskinin acisi (derece; golgenin yumusakligi). Toon'da en cok 0.6
    gok=0.55,                # gok dolgusu
    pozlama=0.0,             # klasik (AgX) pozlama
    golge_guc=0.80,          # klasik: yakalanan golgenin alfa carpani
    # kagit
    kagit_z=0.00012,         # yatan kagidin masadan yuksekligi (m)
    kenar_kalk=0.00045,      # kenar boyunca esit kalkma (m) ...
    kenar_r=16.0,            # ... kenardan bu kadar doku pikseli iceride biter
    kivrik_aci=140.0,        # kivrik kosenin sarildigi aci (derece)
    lif_guc=0.9,             # lif katmaninin alfa carpani (0 = bos katman)
    sararma=0.30,            # kenarlara dogru sararma payi (0 = yok)
    # toon (kurulum_form.py AYAR / kurulum_sahne.py KS_TOON_AYAR ile ayni renkler)
    toon_golge=(0.36, 0.33, 0.44), toon_ara=(0.56, 0.53, 0.62), toon_orta=(0.80, 0.78, 0.82), toon_acik=(0.93, 0.90, 0.88),
    toon_taban=(0.040, 0.034, 0.050),
    toon_oran=(0.46, 0.66, 0.86), toon_gecis=0.012, toon_doygunluk=1.05,
    toon_ao=0.65, toon_beyaz=0.6, toon_ao_mesafe=0.004,
    toon_kontur=4.0,         # kontur kalinligi (doku pikseli; arayuzde yarisi)
    toon_golge_esik=(0.28, 0.40),   # gercek golgenin sert kenara cevrildigi esik (golge alfasi)
    golge_renk=(0.20, 0.17, 0.30), golge_alfa=0.42,
)

KAGIT_RENK = (241, 231, 205)       # kagidin ortasi: DUZ (KurulumEvrak.uss ve UiKurulumEvrak.cs > KsEvrakKagitRenk ile ayni)
KAGIT_SARI = (226, 204, 158)       # kenardaki sararma
KART_RENK = (252, 247, 232)
MUREKKEP = (40, 34, 52)            # toon konturu

# ad -> tuval (W, H), yaprak dikdortgeni, dilimler (sol, ust, sag, alt), koseler (hangi kose, kalkma mm, yaricap px), kivrik px
# Koselerin yaricapi dilimin icinde kalmali (yaricap + gecis < dilim): kenar ortalari duz ve uzayabilir kalsin.
KAGITLAR = {
    "kagit":        dict(W=256, H=256, yaprak=(8, 8, 234, 230), dilim=(56, 56, 72, 76), tohum=1,
                         kose=(("sol_ust", 0.5, 30), ("sag_ust", 2.2, 42), ("sol_alt", 1.2, 36), ("sag_alt", 3.2, 44)), kivrik=0),
    "kagit_2":      dict(W=256, H=256, yaprak=(8, 8, 234, 230), dilim=(56, 56, 72, 76), tohum=2,
                         kose=(("sol_ust", 1.6, 38), ("sag_ust", 0.4, 28), ("sol_alt", 2.8, 44), ("sag_alt", 1.4, 36)), kivrik=0),
    "kagit_3":      dict(W=256, H=256, yaprak=(8, 8, 234, 230), dilim=(56, 56, 72, 76), tohum=3,
                         kose=(("sol_ust", 2.4, 42), ("sag_ust", 1.8, 40), ("sol_alt", 0.3, 26), ("sag_alt", 2.0, 40)), kivrik=0),
    "kagit_kivrik": dict(W=288, H=288, yaprak=(8, 8, 266, 262), dilim=(56, 56, 110, 114), tohum=4,
                         kose=(("sol_ust", 1.0, 34), ("sag_ust", 2.6, 44), ("sol_alt", 1.8, 40)), kivrik=56),
}
KART = dict(W=96, H=96, yaprak=(4, 4, 86, 84), dilim=(28, 28, 28, 28), r=7.0, kalin=0.00035)
ATAS = dict(W=52, H=132)
ZIMBA = dict(W=52, H=22)
DELIK = dict(W=30, H=30, r=10.0)
LIF = dict(W=256, H=256)

_MADE = dict(materials=[], images=[], lights=[], cameras=[], meshes=[])
SC = None


def log(*a):
    print("[kurulum_evrak_3b]", *a, flush=True)


# =====================================================================================================================
# SAF PYTHON (bpy yok): geometri yollari ve cizim sonrasi islemler. Blender'siz denenebilir (numpy disaridan verilir).
# =====================================================================================================================
def yaprak_nokta(px, py, yaprak, koseler, kivrik, ayar):
    """Yaprak uzerindeki doku pikseli (px, py; y asagi) -> (px', py', z metre). Yatan kagit + kenar kalkmasi + kose kalkmalari;
    kivrik > 0: sag alt kose kat cizgisinin (u + v = kivrik; u sag kenardan, v alt kenardan uzaklik) otesinde silindire sarilir."""
    x0, y0, x1, y1 = yaprak
    m = float(ayar['m_px'])
    z = float(ayar['kagit_z'])
    d = min(px - x0, x1 - px, py - y0, y1 - py)
    kr = float(ayar['kenar_r'])
    if d < kr:
        t = 1.0 - max(0.0, d) / kr
        z += float(ayar['kenar_kalk']) * t * t
    for ad, mm_, r in koseler:
        cx = x0 if ad.startswith("sol") else x1
        cy = y0 if ad.endswith("ust") else y1
        t = 1.0 - math.hypot(px - cx, py - cy) / float(r)
        if t > 0:
            z += mm_ / 1000.0 * t * t
    if kivrik > 0:
        s = (kivrik - ((x1 - px) + (y1 - py))) / math.sqrt(2.0)      # kat cizgisinin otesinde (koseye dogru) piksel
        if s > 0:
            s_en = kivrik / math.sqrt(2.0)
            R = s_en / math.radians(float(ayar['kivrik_aci']))        # piksel
            th = s / R
            k = 1.0 / math.sqrt(2.0)
            bx, by = px - s * k, py - s * k                           # kat cizgisindeki izdusum
            px, py = bx + R * math.sin(th) * k, by + R * math.sin(th) * k
            z += R * (1.0 - math.cos(th)) * m
    return px, py, z


def yaprak_izgara(yaprak, koseler, kivrik, ayar, adim=2.0):
    """-> (noktalar [(px, py, z)], yuzler [(a, b, c, d)]); yuz normali +z (ustten bakana), kivrilan kisimda arka yuz doner."""
    x0, y0, x1, y1 = yaprak
    nx = max(2, int(math.ceil((x1 - x0) / adim)))
    ny = max(2, int(math.ceil((y1 - y0) / adim)))
    P = []
    for j in range(ny + 1):
        py = y0 + (y1 - y0) * j / ny
        for i in range(nx + 1):
            px = x0 + (x1 - x0) * i / nx
            P.append(yaprak_nokta(px, py, yaprak, koseler, kivrik, ayar))
    F = []
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            F.append((a, a + nx + 1, a + nx + 2, a + 1))
    return P, F


def atas_yolu(W=52.0, H=132.0, n=14):
    """Atas teli (tek tel, uc kavis): [(px, py, z_mm)]. Tools/kurulum_evrak.py > atas ile ayni iz; ic ilmek biraz yukarida."""
    p = []
    xl, xr, xi = 11.0, W - 13.0, W - 24.0
    yt, yb, yit, yib = 14.0, H - 16.0, 34.0, H - 34.0
    p.append((xl, yib - 8.0, 0.0))
    p.append((xl, yt + (xr - xl) / 2, 0.0))
    for i in range(1, n):                                        # ust kavis
        a = math.pi + i / float(n) * math.pi
        p.append(((xl + xr) / 2 + math.cos(a) * (xr - xl) / 2, yt + (xr - xl) / 2 + math.sin(a) * (xr - xl) / 2, 0.0))
    p.append((xr, yt + (xr - xl) / 2, 0.0))
    rr = (xr - (xl + 9.0)) / 2
    p.append((xr, yb - rr, 0.0))
    for i in range(1, n):                                        # alt kavis (ice doner)
        a = i / float(n) * math.pi
        p.append((xr - rr + math.cos(a) * rr, yb - rr + math.sin(a) * rr, 0.25 * i / n))
    r2 = (xi - (xl + 9.0)) / 2
    p.append((xl + 9.0, yb - rr, 0.25))
    p.append((xl + 9.0, yit + r2, 0.45))
    for i in range(1, n):                                        # ic ust kavis
        a = math.pi + i / float(n) * math.pi
        p.append((xl + 9.0 + r2 + math.cos(a) * r2, yit + r2 + math.sin(a) * r2, 0.45))
    p.append((xi, yit + r2, 0.45))
    p.append((xi, yib, 0.35))
    return p


def zimba_yolu(W=52.0, H=22.0, n=5):
    """Zimba teli: sirt + kagida giren iki bacak (koseler yuvarlak): [(px, py, z_mm)] (z < 0: kagidin altinda)."""
    xa, xb, y, zt, r = 8.0, W - 10.0, 9.0, 0.0, 2.2      # r piksel (kose yaricapi); z mm
    p = [(xa, y, -1.2)]
    for i in range(n + 1):
        a = math.pi + i / float(n) * math.pi / 2          # sol kose: asagidan sirta
        p.append((xa + r + math.cos(a) * r, y, zt - 0.6 - math.sin(a) * 0.6))
    for i in range(n + 1):
        a = math.pi / 2 - i / float(n) * math.pi / 2
        p.append((xb - r + math.cos(a) * r, y, zt - 0.6 + math.sin(a) * 0.6))
    p.append((xb, y, -1.2))
    return p


def kutu_bulanik(a, r, np):
    if r < 1:
        return a
    a = a.astype(np.float64)
    for ax in (0, 1):
        pad = [(0, 0)] * a.ndim
        pad[ax] = (r + 1, r)
        c = np.cumsum(np.pad(a, pad, mode='edge'), axis=ax)
        n = a.shape[ax]
        a = (np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), axis=ax) - np.take(c, np.arange(n), axis=ax)) / (2 * r + 1)
    return a.astype(np.float32)


def lum(a):
    return a[..., 0] * 0.2126 + a[..., 1] * 0.7152 + a[..., 2] * 0.0722


def kucult(a, k, np):
    if k <= 1:
        return a
    h, w = a.shape[0] // k * k, a.shape[1] // k * k
    a = a[:h, :w]
    return a.reshape(h // k, k, w // k, k, a.shape[2]).mean(axis=(1, 3))


def _yumusak(x, np):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def on_carp(rgba, np):
    a = np.clip(rgba[..., 3:4], 0, 1)
    return np.concatenate([rgba[..., :3] * a, a], axis=2).astype(np.float32)


def on_carp_geri(pm, np):
    a = pm[..., 3:4]
    rgb = np.where(a > 1e-4, pm[..., :3] / np.maximum(a, 1e-4), 0.0)
    return np.concatenate([np.clip(rgb, 0, 1), np.clip(a, 0, 1)], axis=2).astype(np.float32)


def orta_kazanc(pm, dilim, hedef, np):
    """Kagidin ortasinin (dilimlerin ici) ortanca rengi 'hedef' (0-255) olsun diye kanal kazanci. pm on carpimli."""
    h, w = pm.shape[:2]
    l, t, r, b = dilim
    o = pm[t:h - b, l:w - r, :3].reshape(-1, 3)
    med = np.median(o, axis=0)
    return (np.asarray(hedef, np.float32) / 255.0) / np.maximum(med, 1e-3)


def sarart(pm, yaprak, pay, np, r=34.0, renk=KAGIT_SARI, taban=KAGIT_RENK):
    """Kenarlara dogru sararma (kenar boyunca esit: dilimlerle uzayinca bozulmaz). Yalniz yapragin ici; on carpimli dizide."""
    if pay <= 0:
        return pm
    h, w = pm.shape[:2]
    x0, y0, x1, y1 = yaprak
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.minimum(np.minimum(xx - x0, x1 - xx), np.minimum(yy - y0, y1 - yy))
    t = (np.clip(1.0 - d / r, 0, 1) ** 1.8) * pay * (d >= 0)
    oran = np.asarray(renk, np.float32) / np.asarray(taban, np.float32)
    o = pm.copy()
    o[..., :3] = pm[..., :3] * (1.0 + t[..., None] * (oran - 1.0))
    return o


def dilim_duzle(pm, dilim, orta, np, gecis=10, ic_bas=None, yaprak=None, kose_r=None):
    """9 dilime hazirla (on carpimli (h, w, 4) -> ayni bicim): arayuzde UZAYAN yerler uzama yonunde tek duze olur.
      orta dilim   -> duz 'orta' rengi (0-255), opak
      ust / alt    -> her satir kendi ortalamasi (x boyunca sabit); ic uca dogru 'orta'ya baglanir: ic_bas (sol, ust, sag, alt;
                      tuval kenarindan piksel) verilmisse oradan dilimin ic ucuna kadar (kenar kalkmasi / golge biter bitmez:
                      isigin genis egimi seritte bant gibi kalmasin), yoksa son 'gecis' pikselde
      sol / sag    -> her sutun kendi ortalamasi (y boyunca sabit); ayni
      koseler      -> oldugu gibi (kalkan kose, kivrim, golge); komsu seritlere 'gecis' pikselde yumusakca baglanir.
                      yaprak + kose_r ({"sol_ust": yaricap px, ...}; yapragin kosesinden) verilmisse kose diliminin, kalkan
                      kosenin yaricapinin DISINDA ve kenar bandinin icerisinde kalan kismi da 'orta'ya cekilir
    Boylece dilim sinirlarinda dikis olmaz, kenar seritleri uzayinca bozulmaz."""
    h, w = pm.shape[:2]
    l, t, r, b = [int(v) for v in dilim]
    o4 = np.array([orta[0] / 255.0, orta[1] / 255.0, orta[2] / 255.0, 1.0], np.float32)
    o = pm.astype(np.float32).copy()

    def profil(p, bas):                  # p[0] dis kenar ... p[-1] ic uc
        n = p.shape[0]
        k = np.arange(n, dtype=np.float32)
        b0 = (n - 1 - gecis) if bas is None else min(float(bas), n - 1 - gecis)
        g = _yumusak((k - b0) / max(1.0, n - 1 - b0), np)[:, None]
        return p * (1 - g) + o4 * g

    ib = ic_bas or (None, None, None, None)
    ust = profil(pm[:t, l:w - r].mean(axis=1), ib[1])
    alt = profil(pm[h - b:, l:w - r].mean(axis=1)[::-1], ib[3])[::-1]
    sol = profil(pm[t:h - b, :l].mean(axis=0), ib[0])
    sag = profil(pm[t:h - b, w - r:].mean(axis=0)[::-1], ib[2])[::-1]
    o[:t, l:w - r] = ust[:, None, :]
    o[h - b:, l:w - r] = alt[:, None, :]
    o[t:h - b, :l] = sol[None, :, :]
    o[t:h - b, w - r:] = sag[None, :, :]
    o[t:h - b, l:w - r] = o4

    def kose(blok, yatay, dikey, ad, kx, ky, bx, by):
        """blok (hy, hx, 4): [0, 0] dis kose, [-1, -1] ic kose. yatay (hy, 4): komsu yatay seridin satir profili (x'in otesinde);
        dikey (hx, 4): komsu dikey seridin sutun profili (y'nin otesinde). (kx, ky): yapragin kosesi blokta; (bx, by): kenar
        bandinin bittigi yer (ic_bas)."""
        hy, hx = blok.shape[:2]
        xs = np.arange(hx, dtype=np.float32)
        ys = np.arange(hy, dtype=np.float32)
        c = blok
        yr = (kose_r or {}).get(ad) if yaprak is not None else None
        if yr is not None and bx is not None and by is not None:
            uz = np.hypot(xs[None, :] - kx, ys[:, None] - ky)
            g = (_yumusak((uz - yr) / float(gecis), np) * _yumusak((xs[None, :] - bx) / float(gecis), np)
                 * _yumusak((ys[:, None] - by) / float(gecis), np))[..., None]
            c = c * (1 - g) + o4 * g
        gx = _yumusak((xs - (hx - 1 - gecis)) / float(gecis), np)[None, :, None]
        gy = _yumusak((ys - (hy - 1 - gecis)) / float(gecis), np)[:, None, None]
        c = c * (1 - gx) + yatay[:, None, :] * gx
        return c * (1 - gy) + dikey[None, :, :] * gy

    if yaprak is not None:
        x0, y0, x1, y1 = yaprak
        kl, kt, kr, kb = x0, y0, w - x1, h - y1          # yapragin kosesi, her blogun dis kosesinden
    else:
        kl = kt = kr = kb = 0.0
    o[:t, :l] = kose(pm[:t, :l], ust, sol, "sol_ust", kl, kt, ib[0], ib[1])
    o[:t, w - r:] = kose(pm[:t, w - r:][:, ::-1], ust, sag[::-1], "sag_ust", kr, kt, ib[2], ib[1])[:, ::-1]
    o[h - b:, :l] = kose(pm[h - b:, :l][::-1], alt[::-1], sol, "sol_alt", kl, kb, ib[0], ib[3])[::-1]
    o[h - b:, w - r:] = kose(pm[h - b:, w - r:][::-1, ::-1], alt[::-1], sag[::-1], "sag_alt", kr, kb, ib[2], ib[3])[::-1, ::-1]
    return o


def dosenir(a, np, bant=0.25):
    """(h, w) ya da (h, w, c) alani dikissiz DOSENIR yapar: yarim kaydirilmis kopyasiyla, kenarlarda agirligi sifira inen
    pencereyle karistirilir (kenarda kaydirilmis kopya, onun dikisi ortada: orada pencere 1)."""
    h, w = a.shape[:2]
    kay = np.roll(np.roll(a, h // 2, axis=0), w // 2, axis=1)

    def pencere(n):
        k = (np.arange(n, dtype=np.float32) + 0.5) / n
        return _yumusak(np.minimum(k, 1.0 - k) / bant, np)

    g = np.minimum(pencere(h)[:, None], pencere(w)[None, :])
    if a.ndim == 3:
        g = g[..., None]
    return a * g + kay * (1 - g)


def lif_katmani(isik, np, guc=0.9, yaricap=10, koyu=(104, 80, 50), acik=(255, 250, 236), tavan=0.16):
    """Duz kagit parcasinin cizimindeki parlaklik (h, w) -> dosenir lif katmani (h, w, 4), duz alfa, goruntu degeri.
    Parlakligin yuksek frekansli sapmasi: koyu lif benekleri koyu kahve, acik olanlar krem; alfa sapmayla orantili, 'tavan'da kesilir."""
    l = isik.astype(np.float32)
    sap = l / np.maximum(kutu_bulanik(kutu_bulanik(l, yaricap, np), yaricap, np), 1e-3) - 1.0
    sap = sap - sap.mean()
    sap = dosenir(sap, np)
    s = float(sap.std()) or 1.0
    al = np.clip(np.abs(sap) / (3.0 * s), 0, 1) * tavan * guc
    out = np.zeros(l.shape + (4,), np.float32)
    out[..., :3] = np.where((sap < 0)[..., None], np.asarray(koyu, np.float32) / 255.0, np.asarray(acik, np.float32) / 255.0)
    out[..., 3] = np.where(sap < 0, al, al * 0.6)
    return out


def kontur_maske(alfa, r, np):
    """Siluetin ic kenarinda r piksellik bant (0-1): alfa x (1 - asinmis alfa)."""
    r = max(1, int(round(r)))
    ic = kutu_bulanik(alfa, r, np)
    ic = _yumusak((ic - 0.90) / 0.09, np)          # kutunun tamami icerideyse 1
    return np.clip(alfa * (1.0 - ic), 0, 1)


def daire_maske(w, h, cx, cy, r, np):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    return np.clip(r + 0.5 - np.sqrt((xx + 0.5 - cx) ** 2 + (yy + 0.5 - cy) ** 2), 0, 1)


# =====================================================================================================================
# BLENDER
# =====================================================================================================================
def hx(h):
    h = h.lstrip('#')
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)


def renk_dogrusal(rgb):
    return hx('%02x%02x%02x' % tuple(rgb))


def ayar_oku():
    yol = os.path.join(OUT_DIR, "cfg.json")
    if os.path.exists(yol):
        try:
            with open(yol, "r", encoding="utf-8") as fh:
                AYAR.update(json.load(fh))
            log("cfg:", yol)
        except Exception as e:
            log("cfg okunamadi:", e)


def mm(v):
    return v / 1000.0


class Kadraj:
    """Bir parcanin resmi: W x H doku pikseli; dunyada (cx, 0) merkezli, kamera tam ustten."""
    def __init__(self, cx, W, H):
        self.cx, self.W, self.H = cx, float(W), float(H)
        self.m = float(AYAR['m_px'])

    def p(self, px, py, z=0.0):
        return (self.cx + (px - self.W / 2.0) * self.m, (self.H / 2.0 - py) * self.m, z)


# ------------------------------------------------------------------ malzeme dugumleri (kurulum_form.py ile ayni yardimcilar)
def _d(nt, tip, girdi=None, **oz):
    n = nt.nodes.new(tip)
    for k, v in oz.items():
        try:
            setattr(n, k, v)
        except Exception:
            pass
    for k, v in (girdi or {}).items():
        try:
            n.inputs[k].default_value = v
        except Exception:
            pass
    return n


def _bag(nt, a, b):
    try:
        nt.links.new(a, b)
    except Exception as e:
        log("baglanamadi:", e)


def _set(b, adlar, v):
    for a in adlar:
        if a in b.inputs:
            try:
                b.inputs[a].default_value = v
                return
            except Exception:
                pass


def _karistir(nt, fac, a, b, tur='MIX'):
    try:
        n = nt.nodes.new("ShaderNodeMixRGB")
        n.blend_type = tur
        ia, ib, out, ifac = n.inputs["Color1"], n.inputs["Color2"], n.outputs["Color"], n.inputs["Fac"]
    except Exception:
        n = nt.nodes.new("ShaderNodeMix")
        n.data_type = 'RGBA'
        n.blend_type = tur
        ia, ib, out, ifac = n.inputs[6], n.inputs[7], n.outputs[2], n.inputs[0]
    for g, v in ((ia, a), (ib, b)):
        if isinstance(v, tuple):
            g.default_value = (v[0], v[1], v[2], 1.0)
        else:
            _bag(nt, v, g)
    if isinstance(fac, (int, float)):
        ifac.default_value = fac
    else:
        _bag(nt, fac, ifac)
    return out


def _islem(nt, op, a, b=0.0):
    n = _d(nt, "ShaderNodeMath", operation=op)
    for i, v in enumerate((a, b)):
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            _bag(nt, v, n.inputs[i])
    return n.outputs[0]


def _aralik(nt, v, a0, a1, b0, b1):
    r = _d(nt, "ShaderNodeMapRange", {"From Min": a0, "From Max": a1, "To Min": b0, "To Max": b1})
    _bag(nt, v, r.inputs["Value"])
    return r.outputs["Result"]


def _gurultu(nt, v, olcek, detay=2.0, puruz=0.5):
    n = _d(nt, "ShaderNodeTexNoise", {"Scale": olcek, "Detail": detay, "Roughness": puruz})
    _bag(nt, v, n.inputs["Vector"])
    return n.outputs["Fac"]


def _koord(nt, olcek=(1.0, 1.0, 1.0)):
    tc = _d(nt, "ShaderNodeTexCoord")
    m = _d(nt, "ShaderNodeMapping")
    m.inputs["Scale"].default_value = olcek
    _bag(nt, tc.outputs["Object"], m.inputs["Vector"])
    return m.outputs["Vector"]


def _mat(ad, renk, puruz, metalik=0.0):
    m = bpy.data.materials.new(ad)
    try:
        m.use_nodes = True
    except Exception:
        pass
    _MADE['materials'].append(m)
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (renk[0], renk[1], renk[2], 1.0)
    b.inputs["Roughness"].default_value = puruz
    _set(b, ("Metallic",), metalik)
    m.diffuse_color = (renk[0], renk[1], renk[2], 1.0)
    return m, nt, b


def _kabartma(nt, b, yuk, guc, mesafe):
    bp = _d(nt, "ShaderNodeBump", {"Strength": guc, "Distance": mesafe})
    _bag(nt, yuk, bp.inputs["Height"])
    _bag(nt, bp.outputs["Normal"], b.inputs["Normal"])


def kagit_mat(ad, rgb, lif_guc=0.22, tohum=0.0):
    """Kagit: mat, lifli (uzun ince lifler + ince puruz, kabartma), genis soluk lekeler; arka yuz (kivrilan kose) bir ton koyu.
    Yazi / basili oge YOK."""
    col = renk_dogrusal(rgb)
    m, nt, b = _mat(ad, col, 0.90)
    _set(b, ("Specular IOR Level", "Specular"), 0.20)
    _set(b, ("Sheen Weight", "Sheen"), 0.15)
    try:
        tc = _d(nt, "ShaderNodeTexCoord")
        mp = _d(nt, "ShaderNodeMapping")
        mp.inputs["Location"].default_value = (tohum * 0.37, tohum * 0.71, tohum * 0.13)
        _bag(nt, tc.outputs["Object"], mp.inputs["Vector"])
        v = mp.outputs["Vector"]
        mp2 = _d(nt, "ShaderNodeMapping")
        mp2.inputs["Scale"].default_value = (1.0, 7.0, 1.0)        # uzun lifler (x boyunca)
        mp2.inputs["Rotation"].default_value = (0.0, 0.0, 0.6)
        _bag(nt, v, mp2.inputs["Vector"])
        lif = _gurultu(nt, mp2.outputs["Vector"], 900.0, 3.0, 0.65)
        puruz = _gurultu(nt, v, 2600.0, 2.0, 0.6)
        leke = _gurultu(nt, v, 45.0, 3.0, 0.5)
        r = _karistir(nt, _aralik(nt, leke, 0.3, 0.7, 0.0, 1.0), tuple(c * 0.970 for c in col), col)
        r = _karistir(nt, _aralik(nt, lif, 0.35, 0.7, 0.0, 1.0), tuple(c * 0.955 for c in col), r)
        geo = _d(nt, "ShaderNodeNewGeometry")
        r = _karistir(nt, geo.outputs["Backfacing"], r, tuple(c * 0.90 for c in col))
        _bag(nt, r, b.inputs["Base Color"])
        yuk = _islem(nt, 'ADD', lif, _islem(nt, 'MULTIPLY', puruz, 0.5))
        _kabartma(nt, b, yuk, lif_guc, mm(0.06))
    except Exception as e:
        log("kagit dokusu kurulamadi (duz):", ad, e)
    return m


def celik_mat(ad="Ev_celik"):
    """Atas / zimba teli: nikel kaplama celik, cekme izi (tel boyunca ince cizgiler), hafif leke."""
    col = hx('#B8BEC9')
    m, nt, b = _mat(ad, col, 0.28, metalik=0.85 if not TOON else 0.55)
    try:
        v = _koord(nt)
        iz = _gurultu(nt, _koord(nt, (1.0, 1.0, 30.0)), 2200.0, 2.0, 0.5)
        leke = _gurultu(nt, v, 300.0, 3.0, 0.6)
        r = _karistir(nt, _aralik(nt, leke, 0.35, 0.7, 0.0, 0.5), col, tuple(c * 0.82 for c in col))
        _bag(nt, r, b.inputs["Base Color"])
        _bag(nt, _aralik(nt, iz, 0.3, 0.7, 0.20, 0.38), b.inputs["Roughness"])
    except Exception as e:
        log("celik dokusu kurulamadi (duz):", e)
    return m


def masa_mat():
    """Deligin icinden gorunen masa: koyu, mat (sahnedeki masa golgede)."""
    m, nt, b = _mat("Ev_masa", renk_dogrusal((70, 56, 64)), 0.7)
    return m


def yakalayici_mat():
    m, nt, b = _mat("Ev_yakalayici", (0.8, 0.8, 0.8), 0.9)
    return m


# ------------------------------------------------------------------ geometri
def _nesne(bm, ad, mat, liste, duz=False):
    me = bpy.data.meshes.new(ad)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    _MADE['meshes'].append(me)
    try:
        if duz:
            me.shade_flat()
        else:
            me.shade_smooth()
    except Exception:
        for p in me.polygons:
            p.use_smooth = not duz
    me.materials.append(mat)
    ob = bpy.data.objects.new(ad, me)
    SC.collection.objects.link(ob)
    liste.append(ob)
    return ob


def yaprak_kur(K, L, yaprak, koseler, kivrik, mat, ad, kalin=0.0):
    P, F = yaprak_izgara(yaprak, koseler, kivrik, AYAR, adim=1.5 if kivrik else 2.0)
    bm = bmesh.new()
    V = [bm.verts.new(K.p(px, py, z)) for px, py, z in P]
    for f in F:
        bm.faces.new([V[i] for i in f])
    ob = _nesne(bm, ad, mat, L)
    if kalin > 0:
        try:
            md = ob.modifiers.new("Kalinlik", 'SOLIDIFY')
            md.thickness = kalin
            md.offset = -1.0
        except Exception as e:
            log("kalinlik:", e)
    return ob


def boru_kur(K, L, yol, r_m, mat, ad, taban_z, segs=12):
    """yol: [(px, py, z_mm)] -> yuvarlak kesitli tel (paralel tasinan cerceve), uclari kapali."""
    pts = [Vector(K.p(px, py, taban_z + z / 1000.0)) for px, py, z in yol]
    bm = bmesh.new()
    halkalar = []
    onceki_n = None
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if onceki_n is None:
            n = t.cross(Vector((0.0, 0.0, 1.0)))
            if n.length < 1e-6:
                n = t.cross(Vector((1.0, 0.0, 0.0)))
        else:
            n = onceki_n - t * onceki_n.dot(t)
            if n.length < 1e-6:
                n = t.cross(Vector((0.0, 0.0, 1.0)))
        n.normalize()
        onceki_n = n
        bnr = t.cross(n)
        halkalar.append([bm.verts.new(p + (n * math.cos(2 * math.pi * k / segs) + bnr * math.sin(2 * math.pi * k / segs)) * r_m)
                         for k in range(segs)])
    for i in range(len(halkalar) - 1):
        a, b = halkalar[i], halkalar[i + 1]
        for k in range(segs):
            bm.faces.new((a[k], a[(k + 1) % segs], b[(k + 1) % segs], b[k]))
    bm.faces.new(list(reversed(halkalar[0])))
    bm.faces.new(halkalar[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return _nesne(bm, ad, mat, L)


def kart_kur(K, L, mat):
    """Kartvizit: yuvarlak koseli kalin karton, ust kenari pahli."""
    x0, y0, x1, y1 = KART['yaprak']
    r, n = KART['r'], 8
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90.0), (x1 - r, y1 - r, 0.0), (x0 + r, y1 - r, 90.0), (x0 + r, y0 + r, 180.0)):
        for i in range(n + 1):
            a = math.radians(a0 + 90.0 * i / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    pts.reverse()                                   # resimde saat yonu -> dunyada saat yonunun tersi
    z0, z1 = float(AYAR['kagit_z']), float(AYAR['kagit_z']) + KART['kalin']
    bm = bmesh.new()
    alt = [bm.verts.new(K.p(x, y, z0)) for x, y in pts]
    ust = [bm.verts.new(K.p(x, y, z1)) for x, y in pts]
    bm.faces.new(ust)
    bm.faces.new(list(reversed(alt)))
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((alt[i], alt[j], ust[j], ust[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ob = _nesne(bm, "Ev_kart", mat, L, duz=True)
    try:
        md = ob.modifiers.new("Pah", 'BEVEL')
        md.width = KART['kalin'] * 0.35
        md.segments = 2
        md.limit_method = 'ANGLE'
        md.angle_limit = math.radians(40.0)
    except Exception as e:
        log("pah:", e)
    return ob


def delik_kur(K, L, kagit, masa):
    """Delinmis kagit parcasi (halka izgara, kalinlikli) + altinda koyu masa. Kadrajin tamamini kaplar."""
    cx, cy, r = DELIK['W'] / 2.0, DELIK['H'] / 2.0, DELIK['r']
    z = float(AYAR['kagit_z']) + 0.00012
    n, dis = 64, 40.0
    bm = bmesh.new()
    ic, orta, kare = [], [], []
    for i in range(n):
        a = 2 * math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        ic.append(bm.verts.new(K.p(cx + c * r, cy + s * r, z)))
        orta.append(bm.verts.new(K.p(cx + c * r * 1.5, cy + s * r * 1.5, z)))
        k = dis / max(abs(c), abs(s))
        kare.append(bm.verts.new(K.p(cx + c * k, cy + s * k, z)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((ic[i], orta[i], orta[j], ic[j]))
        bm.faces.new((orta[i], kare[i], kare[j], orta[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ob = _nesne(bm, "Ev_delik_kagit", kagit, L)
    for f in ob.data.polygons:
        if f.normal.z < 0:
            f.flip()
    try:
        md = ob.modifiers.new("Kalinlik", 'SOLIDIFY')
        md.thickness = 0.00014
        md.offset = -1.0
    except Exception as e:
        log("kalinlik:", e)
    bm = bmesh.new()
    V = [bm.verts.new(K.p(cx + dx * dis, cy + dy * dis, 0.0)) for dx, dy in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
    bm.faces.new(V)
    _nesne(bm, "Ev_delik_masa", masa, L, duz=True)


def yakalayici_kur(mat):
    """Golge yakalayan buyuk duzlem (z = 0): kagidin masaya / alttaki kagida dusen golgesi alfaya yazilir."""
    bm = bmesh.new()
    V = [bm.verts.new((x, y, 0.0)) for x, y in ((-2.0, -2.0), (40.0, -2.0), (40.0, 2.0), (-2.0, 2.0))]
    bm.faces.new(V)
    L = []
    ob = _nesne(bm, "Ev_yakalayici", mat, L, duz=True)
    ok = False
    for hedef, ad in ((ob, "is_shadow_catcher"), (getattr(ob, "cycles", None), "is_shadow_catcher")):
        try:
            setattr(hedef, ad, True)
            ok = True
            break
        except Exception:
            pass
    if not ok:
        log("UYARI: golge yakalayici acilamadi (Blender surumu?): golgeler cizilmez")
    return ob


def gorunur(liste, acik):
    for o in liste:
        o.hide_render = not acik


# ------------------------------------------------------------------ sahne
def kur_sahne():
    """Isik kurulum_sahne.py > isiklar_kur'dan: sicak gunes soldan (kapi), serin gok dolgusu. Kamera tam ustten, ortografik
    (kurulum_form.py gibi). Klasik: AgX (sahne gibi); toon: Standard (kademeler goruntu degerinde)."""
    global SC
    SC = bpy.data.scenes.new("KurulumEvrak_tmp")
    win = bpy.context.window
    if win:
        win.scene = SC
    w = bpy.data.worlds.new("KurulumEvrak_World")
    try:
        w.use_nodes = True
    except Exception:
        pass
    SC.world = w
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.80, 0.84, 1.0, 1.0) if TOON else (0.78, 0.88, 1.0, 1.0)
        bg.inputs[1].default_value = float(AYAR['gok']) * (0.4 if TOON else 1.0)
    r = SC.render
    r.engine = 'CYCLES'
    r.film_transparent = True
    r.resolution_percentage = 100
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGBA'
    try:
        r.image_settings.color_depth = '8'
    except Exception:
        pass
    for vt in (('Standard',) if TOON else ('AgX', 'Filmic', 'Standard')):
        try:
            SC.view_settings.view_transform = vt
            break
        except Exception:
            pass
    try:
        SC.view_settings.look = 'None'
    except Exception:
        pass
    SC.view_settings.exposure = 0.0 if TOON else float(AYAR['pozlama'])
    for ad, deger in (("use_denoising", True), ("use_adaptive_sampling", True), ("adaptive_threshold", 0.02),
                      ("max_bounces", 6), ("diffuse_bounces", 3), ("glossy_bounces", 3), ("caustics_reflective", False),
                      ("caustics_refractive", False), ("sample_clamp_indirect", 6.0)):
        try:
            setattr(SC.cycles, ad, deger)
        except Exception:
            pass
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        # u399: Mac'te (Apple Silicon) tercihlerde aygit secilmemisse Metal GPU'yu ac (yoksa Cycles islemciyle cizer, cok yavas)
        if (not prefs.compute_device_type or prefs.compute_device_type == 'NONE') and __import__('sys').platform == 'darwin':
            try:
                prefs.compute_device_type = 'METAL'
                prefs.get_devices()
                for _d in prefs.devices:
                    _d.use = True
            except Exception as _e:
                print('metal:', _e)
        if prefs.compute_device_type and prefs.compute_device_type != 'NONE':
            SC.cycles.device = 'GPU'
    except Exception as e:
        log("gpu:", e)
    cd = bpy.data.cameras.new("KurulumEvrak_Cam")
    cd.type = 'ORTHO'
    cd.clip_start = 0.01
    cd.clip_end = 5.0
    _MADE['cameras'].append(cd)
    cam = bpy.data.objects.new("KurulumEvrak_Cam", cd)
    SC.collection.objects.link(cam)
    SC.camera = cam
    cam.rotation_euler = (0.0, 0.0, 0.0)
    ld = bpy.data.lights.new("Ev_gunes", 'SUN')
    ld.energy = float(AYAR['gunes'])
    ld.color = (1.0, 0.95, 0.88) if TOON else (1.0, 0.86, 0.66)
    ld.angle = math.radians(min(0.6, float(AYAR['gunes_aci'])) if TOON else float(AYAR['gunes_aci']))
    _MADE['lights'].append(ld)
    lo = bpy.data.objects.new("Ev_gunes", ld)
    SC.collection.objects.link(lo)
    yuk = math.radians(float(AYAR['gunes_yukseklik']))
    yon = Vector((math.cos(yuk) * 0.62, -math.cos(yuk) * 0.78, -math.sin(yuk))).normalized()    # sol ustten sag alta
    lo.rotation_euler = yon.to_track_quat('-Z', 'Y').to_euler()
    return cam


def _ciz(yol, px_x, px_y, ornek):
    r = SC.render
    r.resolution_x, r.resolution_y = px_x, px_y
    SC.cycles.samples = ornek
    r.filepath = yol
    bpy.ops.render.render(write_still=True, scene=SC.name)


def oku_png(yol, np):
    """8 bit PNG -> (h, w, 4) goruntu degeri (renk donusumu yok), duz alfa, satirlar USTTEN asagi."""
    img = bpy.data.images.load(yol, check_existing=False)
    try:
        try:
            img.colorspace_settings.name = 'Non-Color'
            img.alpha_mode = 'STRAIGHT'
        except Exception:
            pass
        w, h = img.size
        a = np.empty(w * h * 4, np.float32)
        img.pixels.foreach_get(a)
    finally:
        bpy.data.images.remove(img)
    return np.flipud(a.reshape(h, w, 4)).copy()


def yaz_png(dizi, yol, np):
    """dizi: (h, w, 4) goruntu degeri, duz alfa, satirlar USTTEN asagi."""
    h, w = dizi.shape[0], dizi.shape[1]
    img = bpy.data.images.new("Ev_cikti", w, h, alpha=True)
    try:
        try:
            img.alpha_mode = 'STRAIGHT'
        except Exception:
            pass
        img.pixels.foreach_set(np.clip(np.flipud(dizi), 0, 1).astype(np.float32).ravel())
        img.filepath_raw = yol
        img.file_format = 'PNG'
        img.save()
    finally:
        bpy.data.images.remove(img)
    log("yazildi", yol, "%dx%d" % (w, h))


# ------------------------------------------------------------------ toon (kurulum_form.py ile ayni yol)
def _tg():
    yol = os.path.join(_kok, "Tools", "Blender", "toon_gecis.py") if _kok else "toon_gecis.py"
    ns = {'__name__': 'toon_gecis', '__file__': yol}
    with open(yol, encoding="utf-8") as fh:
        exec(compile(fh.read(), yol, 'exec'), ns)
    return ns


def toon_cizim(tg, ad, px_x, px_y, np):
    """-> (renk, isik) (h, w, 4), satirlar USTTEN asagi."""
    ay = tg['tg_ayar'](AYAR)
    g = tg['tg_ciz'](SC, lambda y: _ciz(y, px_x, px_y, int(AYAR['ornek'])), os.path.join(OUT_DIR, "gecis_%s.exr" % ad),
                     float(AYAR['toon_ao_mesafe']), ay, log)
    renk, isik, bilgi = tg['tg_renk_isik'](g, ay, 0.0, px_x, 1.0, 1.0, log)
    log("toon pass", ad, bilgi)
    return np.flipud(renk).copy(), np.flipud(isik).copy()


def kademe(renk, isik, ref, np, ust):
    """RENK x kademe(ISIK): dort sert kademe (golge / ara / orta / acik), esikler ref x toon_oran."""
    a = renk[..., :3].astype(np.float32)
    l = kutu_bulanik(lum(isik[..., :3]), max(1, int(ust)), np)
    t = [ref * float(x) for x in AYAR['toon_oran']]
    g = ref * float(AYAR['toon_gecis'])
    renkler = [np.array(AYAR[k], dtype=np.float32) for k in ('toon_golge', 'toon_ara', 'toon_orta', 'toon_acik')]
    gri = a.mean(axis=2, keepdims=True)
    a = np.clip(gri + (a - gri) * float(AYAR['toon_doygunluk']), 0, 1)
    s = np.zeros_like(a)
    onceki = None
    for i, c in enumerate(renkler):
        if i < len(t):
            x = np.clip((l - (t[i] - g)) / (2 * g), 0, 1)
            w = (x * x * (3 - 2 * x))[..., None]
            if onceki is not None:
                w = np.minimum(onceki, w)
        else:
            w = 0.0
        pay = (1.0 if onceki is None else onceki) - w
        s = s + a * c * pay
        onceki = w
    s = np.clip(s, 0, 1)
    return s + (1 - s) * np.array(AYAR['toon_taban'], dtype=np.float32)


class Cizer:
    """Bir kadraji cizer -> on carpimli (H, W, 4) (doku cozunurlugunde). Klasik: golge yakalayicili tek cizim. Toon: ayni cizim
    (yalniz golge icin) + pass cizimi (yakalayici gizli) -> kademe + kontur + sert golge."""
    def __init__(self, cam, yakalayici, np):
        self.cam, self.yak, self.np = cam, yakalayici, np
        self.tg = _tg() if TOON else None
        self.ref = None

    def ciz(self, ad, K, golge=True, kontur=True):
        np = self.np
        ust = max(1, int(AYAR['ust_ornek']))
        W, H = int(K.W) * ust, int(K.H) * ust
        self.cam.location = (K.cx, 0.0, 1.0)
        self.cam.rotation_euler = (0.0, 0.0, 0.0)
        self.cam.data.ortho_scale = max(K.W, K.H) * K.m
        self.yak.hide_render = not golge
        yol = os.path.join(OUT_DIR, "ham_%s.png" % ad)
        _ciz(yol, W, H, int(AYAR['ornek']))
        ham = oku_png(yol, np)
        if not TOON:
            return kucult(on_carp(ham, np), ust, np), kucult(lum(ham[..., :3])[..., None], ust, np)[..., 0]
        self.yak.hide_render = True
        renk, isik = toon_cizim(self.tg, ad, W, H, np)
        al = np.clip(renk[..., 3], 0, 1)
        if self.ref is None:
            orta = isik[H // 3:2 * H // 3, W // 3:2 * W // 3]
            self.ref = float(np.median(lum(orta[..., :3])))
            log("referans isik (ilk kagidin ortasi):", round(self.ref, 4))
        rgb = kademe(renk, isik, self.ref, np, ust)
        if kontur:
            km = kontur_maske(al, float(AYAR['toon_kontur']) * ust, np)[..., None]
            rgb = rgb * (1 - km) + np.array(MUREKKEP, np.float32) / 255.0 * km
        # golge: gercek (yakalanan) golgenin alfasi, nesnenin disinda; sert esik + lavanta-lacivert
        if golge:
            ga = np.clip((ham[..., 3] - al) / np.maximum(1.0 - al, 1e-3), 0, 1)
            e0, e1 = [float(v) for v in AYAR['toon_golge_esik']]
            gm = _yumusak((ga - e0) / max(1e-3, e1 - e0), np) * float(AYAR['golge_alfa'])
        else:
            gm = np.zeros_like(al)
        gr = np.array(AYAR['golge_renk'], np.float32)
        ca = al + gm * (1 - al)
        pm = np.concatenate([rgb * al[..., None] + gr * (gm * (1 - al))[..., None], ca[..., None]], axis=2)
        return kucult(pm, ust, np), kucult(lum(ham[..., :3])[..., None], ust, np)[..., 0]


def ana():
    import numpy as np
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(CIKTI, exist_ok=True)
    ayar_oku()
    t0 = time.time()
    sadece = [s.strip() for s in os.environ.get("KURYE_EVRAK_SADECE", "").split(",") if s.strip()]
    istenen = lambda ad: not sadece or ad in sadece
    prev = bpy.context.window.scene if bpy.context.window else None
    cam = kur_sahne()
    try:
        yak = yakalayici_kur(yakalayici_mat())
        celik = celik_mat()
        parcalar = []                    # (ad, Kadraj, nesneler)
        x = [0.0]

        def kadraj(W, H):
            K = Kadraj(x[0], W, H)
            x[0] += 0.25
            return K

        for ad, T in KAGITLAR.items():
            K, L = kadraj(T['W'], T['H']), []
            yaprak_kur(K, L, T['yaprak'], T['kose'], T['kivrik'], kagit_mat("Ev_" + ad, KAGIT_RENK, tohum=float(T['tohum'])), "Ev_" + ad)
            parcalar.append((ad, K, L))
        K, L = kadraj(KART['W'], KART['H']), []
        kart_kur(K, L, kagit_mat("Ev_karton", KART_RENK, lif_guc=0.10, tohum=9.0))
        parcalar.append(("kart", K, L))
        K, L = kadraj(ATAS['W'], ATAS['H']), []
        tel = 0.00055
        boru_kur(K, L, atas_yolu(float(ATAS['W']), float(ATAS['H'])), tel, celik, "Ev_atas", float(AYAR['kagit_z']) + tel)
        parcalar.append(("atas", K, L))
        K, L = kadraj(ZIMBA['W'], ZIMBA['H']), []
        tel = 0.00050
        boru_kur(K, L, zimba_yolu(float(ZIMBA['W']), float(ZIMBA['H'])), tel, celik, "Ev_zimba", float(AYAR['kagit_z']) + tel, segs=10)
        parcalar.append(("zimba", K, L))
        K, L = kadraj(DELIK['W'], DELIK['H']), []
        delik_kur(K, L, kagit_mat("Ev_delik", KAGIT_RENK, tohum=5.0), masa_mat())
        parcalar.append(("delik", K, L))
        K, L = kadraj(LIF['W'], LIF['H']), []
        yaprak_kur(K, L, (-60, -60, LIF['W'] + 60, LIF['H'] + 60), (), 0,
                   kagit_mat("Ev_lif", KAGIT_RENK, lif_guc=0.45, tohum=7.0), "Ev_lif")     # kenarsiz duz parca (kadraj tasar)
        parcalar.append(("lif", K, L))
        for _, _, L in parcalar:
            gorunur(L, False)

        cz = Cizer(cam, yak, np)
        kazanc = None
        for ad, K, L in parcalar:
            if not istenen(ad) and not (kazanc is None and ad == "kagit"):
                continue                 # "kagit" her zaman cizilir: kazanc ve toon referans isigi ondan
            for _, _, L2 in parcalar:
                gorunur(L2, L2 is L)
            yol = os.path.join(CIKTI, ad + ".png")
            if ad in KAGITLAR or ad == "kart":
                T = KAGITLAR.get(ad, KART)
                hedef = KAGIT_RENK if ad in KAGITLAR else KART_RENK
                pm, _ = cz.ciz(ad, K)
                kz = orta_kazanc(pm, T['dilim'], hedef, np)
                if ad == "kagit":
                    kazanc = kz
                pm[..., :3] = np.clip(pm[..., :3] * kz, 0, 1)
                pm[..., :3] = np.minimum(pm[..., :3], pm[..., 3:4])
                if ad in KAGITLAR:
                    pm = sarart(pm, T['yaprak'], float(AYAR['sararma']), np)
                x0, y0, x1, y1 = T['yaprak']
                pay = (float(AYAR['kenar_r']) + 2.0) if ad in KAGITLAR else 6.0      # kenar kalkmasinin bittigi yer
                kr = {k_[0]: float(k_[2]) + 2.0 for k_ in T.get('kose', ())}
                if T.get('kivrik'):
                    kr["sag_alt"] = float(T['kivrik']) + 6.0
                pm = dilim_duzle(pm, T['dilim'], hedef, np, ic_bas=(x0 + pay, y0 + pay, T['W'] - x1 + pay, T['H'] - y1 + pay),
                                 yaprak=T['yaprak'], kose_r=kr if ad in KAGITLAR else None)
                if not TOON:
                    pm = _golge_guc(pm, T, np)
                if istenen(ad):
                    yaz_png(on_carp_geri(pm, np), yol, np)
            elif ad == "delik":
                pm, _ = cz.ciz(ad, K, golge=False, kontur=False)
                rgba = on_carp_geri(pm, np)
                if kazanc is not None:
                    rgba[..., :3] = np.clip(rgba[..., :3] * kazanc, 0, 1)
                rgba[..., 3] = daire_maske(DELIK['W'], DELIK['H'], DELIK['W'] / 2.0, DELIK['H'] / 2.0, DELIK['r'] + 1.0, np)
                yaz_png(rgba, yol, np)
            elif ad == "lif":
                _, isik = cz.ciz(ad, K, golge=False, kontur=False) if not TOON else _lif_ham(cz, ad, K, np)
                yaz_png(lif_katmani(isik, np, guc=float(AYAR['lif_guc']) * (0.6 if TOON else 1.0)), yol, np)
            else:
                pm, _ = cz.ciz(ad, K)
                if kazanc is not None:
                    pm[..., :3] = np.minimum(np.clip(pm[..., :3] * kazanc, 0, 1), pm[..., 3:4])
                yaz_png(on_carp_geri(pm, np), yol, np)
        log("ok %.0f sn" % (time.time() - t0))
    finally:
        try:
            if bpy.context.window and prev is not None:
                bpy.context.window.scene = prev
        except Exception:
            pass
        try:
            for o in list(SC.objects):
                bpy.data.objects.remove(o, do_unlink=True)
            w = SC.world
            bpy.data.scenes.remove(SC)
            if w is not None:
                bpy.data.worlds.remove(w)
            for k_, tip in (('meshes', bpy.data.meshes), ('materials', bpy.data.materials), ('images', bpy.data.images),
                            ('lights', bpy.data.lights), ('cameras', bpy.data.cameras)):
                for x_ in _MADE[k_]:
                    try:
                        tip.remove(x_)
                    except Exception:
                        pass
        except Exception as e:
            log("temizlik:", e)
        log("KURULUM EVRAKI (3B) BITTI ->", CIKTI)


def _golge_guc(pm, T, np):
    """Klasik: yapragin DISINDAKI pikseller yalniz yakalanan golgedir (siyah, alfali): alfasi golge_guc ile carpilir."""
    g = float(AYAR['golge_guc'])
    if abs(g - 1.0) < 1e-3:
        return pm
    h, w = pm.shape[:2]
    x0, y0, x1, y1 = T['yaprak']
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dis = _yumusak(np.maximum(np.maximum(x0 - xx, xx - (x1 - 1)), np.maximum(y0 - yy, yy - (y1 - 1))) / 1.5, np)
    if T.get('kivrik'):
        dis = np.maximum(dis, _yumusak(((xx - x1) + (yy - y1) + T['kivrik'] * 0.55) / 3.0, np))   # kivrimin actigi kose
    return pm * (1.0 - dis * (1.0 - g))[..., None]


def _lif_ham(cz, ad, K, np):
    """Toon'da da lif ham (kademesiz) cizimin parlakligindan: kademe lifi siler."""
    ust = max(1, int(AYAR['ust_ornek']))
    cz.cam.location = (K.cx, 0.0, 1.0)
    cz.cam.data.ortho_scale = max(K.W, K.H) * K.m
    cz.yak.hide_render = True
    yol = os.path.join(OUT_DIR, "ham_%s.png" % ad)
    _ciz(yol, int(K.W) * ust, int(K.H) * ust, int(AYAR['ornek']))
    ham = oku_png(yol, np)
    return None, kucult(lum(ham[..., :3])[..., None], ust, np)[..., 0]


if bpy is not None:
    try:
        ana()
    except Exception:
        log("FATAL\n" + traceback.format_exc())
        raise
