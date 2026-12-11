# -*- coding: utf-8 -*-
"""Order Please (Kurye Tycoon) - ana menunun (giris ekraninin) garaj arka plani.
Unity: Kurye Tycoon > Blender > Ana menü garajını üret (giriş ekranı arka planı) (Editor/BlenderCalistir.cs). Blender arka
planda (-b) calisir; Text Editor'den de olur. Oyunda gercek zamanli 3D yok: UiAnaMenuGaraj.cs bu PNG'leri ust uste dizer.

Sahne: kurulum ekranindaki (kurulum_sahne.py) ve odul duvarindaki (odul_duvari.py) AYNI garaj, bu kez kepenkli duvar. Aksam:
sagdaki sac kepenk yari acik, altindan alcak, sicak aksam gunesi giriyor (havadaki tozda isik huzmesi, betonda uzun sicak iz);
kepenk araligindan karsi kaldirim, park etmis bir araba ve isikli bir vitrinin alt kismi (alan derinligiyle bulanik) gorunur.
Solda duvara yasli kurye bisikleti (kurulumdakinin aynisi), ustunde delikli alet panosu (anahtarlar, tornavidalar, pense,
cekic, lastik sokme, yedek ic lastik, askida kask), onun ustunde tahta raf (koliler, boya kutusu, sprey); yerde teslimat
cantasi; kepengin solunda ust uste koliler ve supurge. Tavandan kurulumdaki yesil emaye abajurlu ampul sarkar; ortada,
duvarin ustunde serin beyaz floresan armatur (arayuz kirpistirir). Ortadaki duvar sakin birakildi: menu paneli oraya oturur.

Malzemeler, oda (siva, yesil yagli boya kusak, beton, supurgelik, elektrik borusu), bisiklet, canta, kask, koli ve ampul
kurulum_sahne.py'den gelir: o dosyanin sonundaki "ana()" cagrisindan onceki kismi BU betigin ad alaninda calistirilir
(kurulum_sahne.py degismez; orada yapilan malzeme / model degisikligi buraya da yansir). Kamera ve isik dili ayni (Cycles,
AgX, pozlama, alan derinligi, toz hacmi, numpy ile katman / yama yazimi).

SIRKET RENGI: bisiklet ve canta kurulumdaki gibi notr gri cizilir; iki maske ve saydam katman (garaj_katman_ana.png,
garaj_katman_ikincil.png) yazilir. Unity son oynanan oyunun sirket renklerine boyar (kayit yoksa varsayilan turuncu / krem).

Ciktilar (Resources/UI/AnaMenu/; .meta'lari Unity uretir, ice aktarma ayari Editor/ArayuzDokuAyari.cs):
  garaj.png                  opak sahne (AYAR genislik x yukseklik; varsayilan 1920 x 1080)
  garaj_bulanik.png          yari boy, bulanik ve karartilmis kopya (Kayitli oyunlar ve Ayarlar ekranlarinin arka plani)
  garaj_katman_ana.png       saydam, kirpilmis (bisiklet kadrosu, canta govdesi)
  garaj_katman_ikincil.png   saydam, kirpilmis (catal, camurluklar, canta kapagi)
  garaj_floresan.png         floresan SONUKKEN o bolgenin yamasi (kenarlari yumusak); arayuz kirpismada ustune koyar
  garaj_yerlesim.json        BU BETIK YAZAR: katmanlarin, floresan yamasinin, tupun, kepenk araliginin ve gunes huzmesinin
                             resimdeki yeri (0-1; x saga, y asagi). UiAnaMenuGaraj.cs okur. Elle degistirme.
Ayar: ~/FoxCourier/hud_icons_final/ana_menu_garaj/cfg.json (AYAR anahtarlari; ornek: {"pozlama": 0.6, "gunes": 5.5, "ornek": 96}).
Hizli deneme: KURYE_HUD_SADECE=hizli (yari boy, az ornek; ayni dosyalara yazar).
Olcu metre; x saga, z yukari, kamera -Y'den +Y'ye dik bakar (arka duvar y = 0). Kepenk araligi x KAPI_X0..KAPI_X1, z 0..KEPENK_ALT.
"""
import os

_kok = os.environ.get("KURYE_TYCOON_KOK", "")

# ------------------------------------------------------------------ kurulum_sahne.py'nin yardimcilari (ayni ad alaninda)
# Dosyanin sonundaki "try: ana()" cagrisindan onceki kisim: hud_simgeler.py (kutuphane kipinde), malzemeler (beton, siva, ahsap,
# metal, plastik, kumas, karton, emaye...), geometri yardimcilari, koli, kask, canta, bisiklet, ampul, maske / katman / yama
# yazicilari. Hicbir sey cizmez. Asagida bizim sabitlerimiz (kamera, AYAR, cikti klasoru) onlarin ustune yazilir.
_ks_yol = os.path.join(_kok, "Tools", "Blender", "kurulum_sahne.py") if _kok else "kurulum_sahne.py"
with open(_ks_yol, encoding="utf-8") as _fh:
    _ks_kaynak = _fh.read()
_ks_son = _ks_kaynak.rfind("\ntry:\n    ana()")
if _ks_son < 0:
    raise RuntimeError("kurulum_sahne.py'nin sonunda ana() cagrisi bulunamadi (yardimcilar yuklenemedi)")
exec(compile(_ks_kaynak[:_ks_son] + "\n", _ks_yol, 'exec'))
del _ks_kaynak

import random
from mathutils import Vector, Matrix

OUT_DIR = os.path.join(os.path.expanduser("~"), "FoxCourier", "hud_icons_final", "ana_menu_garaj")
CIKTI = os.path.join(_kok, "Resources", "UI", "AnaMenu") if _kok else OUT_DIR
ONEK = "garaj"

AYAR = dict(genislik=1920, yukseklik=1080, ornek=192, ornek_kare=64, ornek_maske=40, pozlama=0.45, png_sikistirma=90,
            gunes=4.6,          # aksam gunesi (W/m2): kepenk araligindan girer
            gok=0.55,           # disaridaki gok isigi (dunya arka plani)
            kapi=35.0,          # kepenk araligindaki sicak dolgu (gunesli kaldirimdan yansiyan isik; alan isigi, W)
            ampul=40.0,         # tavandan sarkan emaye abajurlu ampul (W; kurulumdakinin aynisi)
            floresan=9.0,       # floresan tupun isimasi
            floresan_isik=55.0, # floresanin altindaki serin alan isigi (W)
            dolgu=16.0,         # kamera tarafindan cok hafif dolgu (W)
            vitrin=4.0,         # karsidaki vitrinin isimasi
            toz=0.022,          # havadaki toz (gunes huzmesi gorunur; 0 = kapali, render hizlanir)
            fstop=1.8, odak=6.6,
            katman_kazanc=1.6,
            bulanik_yaricap=0.016, bulanik_parlaklik=0.62)

# Kamera (kurulum_sahne.py ile ayni duzen): (KAM_X, KAM_Y, KAM_Z), +Y'ye dik bakar. TW: yatay tanjant genisligi; A_UST: ust kenarin egimi.
KAM_X, KAM_Y, KAM_Z = -0.15, -6.8, 1.5
TW, A_UST = 1.05, 0.20
TH = TW * 9.0 / 16.0

# Kepenk: duvardaki acikligin x araligi, kepengin alt kenari (araligin ustu) ve tamburun alti
KAPI_X0, KAPI_X1 = 1.15, 3.15
KEPENK_ALT, KEPENK_UST = 1.25, 2.28
# Floresan armatur (ortada, duvarin ustunde; menu logosunun ustune duser)
FL_X, FL_Y, FL_Z = -0.15, -0.075, 2.68
FL_BOY = 1.24
# Bisiklet: kurulumdaki yer ve durus (arka duvara yasli; sol gidon ucu duvara degiyor)
BIS_YER = (-3.24, -0.312, 0.0)
BIS_YON, BIS_YATIS, BIS_DIREKSIYON = -8.0, -12.0, -28.0
# Aksam gunesi: kepenk araligindan iceri, sola ve kameraya dogru (yukseklik / yon acisi, derece)
GUNES_YUK, GUNES_YON = 11.0, 32.0

FLORESAN = {}     # 'tup' nesnesi, 'isik' nesnesi, 'yanik' / 'sonuk' malzemesi
DIS_NESNE = []    # disaridaki golge dusurmeyen nesneler (karsi cephe, araba)


def ayar_oku():
    cp = os.path.join(OUT_DIR, "cfg.json")
    if os.path.exists(cp):
        with open(cp, encoding="utf-8") as fh:
            AYAR.update(json.load(fh))


def gunes_yonu():
    """Gunes isinlarinin gittigi yon (birim vektor; disaridan iceri, asagi)."""
    y, a = math.radians(GUNES_YUK), math.radians(GUNES_YON)
    return Vector((-math.cos(y) * math.sin(a), -math.cos(y) * math.cos(a), -math.sin(y)))


def yerlestir(fn, *args, d=(0.0, 0.0, 0.0), rz=0.0, merkez=(0.0, 0.0, 0.0)):
    """fn'yi (kurulum_sahne.py'deki sabit yerli bir cizim) cagirir, cizdigi ustsuz nesneleri, koklerini ve isiklarini merkez
    cevresinde rz derece dondurup d kadar kaydirir (cocuklar kokleriyle gider). fn'nin ARMALAR'a yazdigi dunya noktalari
    (cantadaki armalarin merkezi, sag ve alt kenar ortasi) da ayni donusumle tasinir."""
    armalar = globals().get('ARMALAR')
    n0, e0, l0 = len(OBJS), len(EKSTRA), len(ISIKLAR)
    a0 = len(armalar) if armalar is not None else 0
    try:
        fn(*args)
    finally:
        kok_kapat()
    m = Vector(merkez)
    M_ = Matrix.Translation(m + Vector(d)) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Translation(-m)
    for o in list(OBJS[n0:]) + list(EKSTRA[e0:]) + list(ISIKLAR[l0:]):
        if o.parent is None:
            o.matrix_basis = M_ @ o.matrix_basis
    if armalar is not None:
        for a in armalar[a0:]:
            for k in ('merkez', 'sag', 'alt'):
                if k in a:
                    a[k] = tuple(M_ @ Vector(a[k]))


# ------------------------------------------------------------------ ek malzemeler (kurulumun dugum yardimcilariyla)
def sac_boya(renk, puruz=0.45, pas=0.5):
    """Boyali sac (kepenk, tambur, floresan govdesi): tonda lekeler, yukaridan akan kir izleri, kenarlarda ve yer yer pas,
    hafif portakal kabugu kabartmasi."""
    def kur(nt, b, col):
        v = _koord(nt, (1.0, 1.0, 1.0), rastgele=False)
        ton = _aralik(nt, _gurultu(nt, v, 1.8, 5.0, 0.6), 0.3, 0.7, 0.0, 1.0)
        renk_s = _karistir(nt, ton, _ton(col, 0.86), _ton(col, 1.05))
        ak = _aralik(nt, _gurultu(nt, _koord(nt, (24.0, 24.0, 1.0), rastgele=False), 1.0, 3.0, 0.6), 0.58, 0.80, 0.0, 0.32)
        renk_s = _karistir(nt, ak, renk_s, _ton(col, 0.55))
        geo = _d(nt, "ShaderNodeNewGeometry")
        kenar = _islem(nt, 'MULTIPLY', _aralik(nt, geo.outputs["Pointiness"], 0.53, 0.62, 0.0, 1.0),
                       _aralik(nt, _gurultu(nt, v, 60.0, 3.0, 0.6), 0.42, 0.6, 0.0, 1.0))
        pas_m = _islem(nt, 'MAXIMUM', _islem(nt, 'MULTIPLY', kenar, pas),
                       _aralik(nt, _gurultu(nt, v, 9.0, 5.0, 0.7), 0.70, 0.78, 0.0, 0.6 * pas))
        renk_s = _karistir(nt, pas_m, renk_s, hx('#6B3A1E'))
        renk_s = _ao_kir(nt, b, renk_s, col, 0.5, 0.15)
        _bag(nt, renk_s, b.inputs["Base Color"])
        _bag(nt, _islem(nt, 'ADD', _aralik(nt, ton, 0.0, 1.0, puruz * 0.85, min(1.0, puruz * 1.15)), _islem(nt, 'MULTIPLY', pas_m, 0.35)),
             b.inputs["Roughness"])
        _kabartma(nt, b, _islem(nt, 'ADD', _islem(nt, 'MULTIPLY', _gurultu(nt, v, 240.0, 2.0, 0.5), 0.3), _islem(nt, 'MULTIPLY', pas_m, 2.0)), 0.06, 0.001)
    return _mat(('am_sac', renk, puruz, pas), "Am_sac_boya", renk, puruz, kur, kaplama=0.1, yansima=0.5)


def delikli_pano(renk='#9C7C58', adim=0.025):
    """Delikli alet panosu (sunta / mazonit): adim aralikli delik izgarasi, ton lekeleri, lif, kenar ve dip kiri (AO)."""
    def kur(nt, b, col):
        tc = _d(nt, "ShaderNodeTexCoord")
        ay = _d(nt, "ShaderNodeSeparateXYZ")
        _bag(nt, tc.outputs["Object"], ay.inputs[0])
        k = 1.0 / adim
        fx = _islem(nt, 'SUBTRACT', _islem(nt, 'FRACT', _islem(nt, 'MULTIPLY', ay.outputs["X"], k)), 0.5)
        fz = _islem(nt, 'SUBTRACT', _islem(nt, 'FRACT', _islem(nt, 'MULTIPLY', ay.outputs["Z"], k)), 0.5)
        d = _islem(nt, 'SQRT', _islem(nt, 'ADD', _islem(nt, 'MULTIPLY', fx, fx), _islem(nt, 'MULTIPLY', fz, fz)))
        delik = _aralik(nt, d, 0.15, 0.19, 1.0, 0.0)
        v = _koord(nt, (1.0, 1.0, 1.0), rastgele=False)
        ton = _aralik(nt, _gurultu(nt, v, 3.0, 5.0, 0.6), 0.3, 0.7, 0.0, 1.0)
        renk_s = _karistir(nt, ton, _ton(col, 0.84), _ton(col, 1.08))
        lif = _gurultu(nt, v, 300.0, 2.0, 0.6)
        renk_s = _karistir(nt, _aralik(nt, lif, 0.4, 0.7, 0.0, 0.15), renk_s, _ton(col, 0.7))
        renk_s = _ao_kir(nt, b, renk_s, col, 0.45, 0.12)
        renk_s = _karistir(nt, delik, renk_s, (0.02, 0.015, 0.01))
        _bag(nt, renk_s, b.inputs["Base Color"])
        _kabartma(nt, b, _islem(nt, 'SUBTRACT', _islem(nt, 'MULTIPLY', lif, 0.2), delik), 0.4, 0.002)
    return _mat(('am_pano', renk, adim), "Am_delikli_pano", renk, 0.8, kur, yansima=0.3)


def kaldirim():
    """Kaldirim taslari (30 cm kare, derzli), ton farki ve kir."""
    def kur(nt, b, col):
        v = _koord(nt, (1.0, 1.0, 1.0), rastgele=False)
        br = _d(nt, "ShaderNodeTexBrick", {"Color1": (*_ton(col, 1.0), 1), "Color2": (*_ton(col, 0.84), 1), "Mortar": (*_ton(col, 0.45), 1),
                                           "Scale": 1.6, "Mortar Size": 0.012, "Mortar Smooth": 0.1, "Bias": 0.0,
                                           "Brick Width": 0.5, "Row Height": 0.5})
        _bag(nt, v, br.inputs["Vector"])
        renk_s = _karistir(nt, _aralik(nt, _gurultu(nt, v, 4.0, 4.0, 0.6), 0.3, 0.7, 0.0, 0.4), br.outputs["Color"], _ton(col, 0.7))
        _bag(nt, renk_s, b.inputs["Base Color"])
        _kabartma(nt, b, br.outputs["Fac"], 0.3, 0.004)
    return _mat(('am_kaldirim',), "Am_kaldirim", '#9E968A', 0.75, kur, yansima=0.35)


def asfalt():
    def kur(nt, b, col):
        v = _koord(nt, (1.0, 1.0, 1.0), rastgele=False)
        g = _aralik(nt, _gurultu(nt, v, 2.0, 5.0, 0.6), 0.3, 0.7, 0.0, 1.0)
        renk_s = _karistir(nt, g, _ton(col, 0.8), _ton(col, 1.15))
        ince = _gurultu(nt, v, 160.0, 2.0, 0.6)
        renk_s = _karistir(nt, _aralik(nt, ince, 0.5, 0.8, 0.0, 0.4), renk_s, _ton(col, 1.8))
        _bag(nt, renk_s, b.inputs["Base Color"])
        _kabartma(nt, b, ince, 0.3, 0.002)
    return _mat(('am_asfalt',), "Am_asfalt", '#2F2D2B', 0.82, kur, yansima=0.35)


def golgesiz(o):
    """Golge dusurmesin (karsi cephe ve araba gunesin onunde kalir; isik kepenkten iceri girebilsin)."""
    try:
        o.visible_shadow = False
    except Exception:
        try:
            o.cycles_visibility.shadow = False
        except Exception:
            pass
    DIS_NESNE.append(o)


# ------------------------------------------------------------------ oda (kurulumdakinin ayni malzemeleriyle)
def garaj_oda_ciz():
    """Beton zemin, sivali duvarlar (altta yer yer soyulmus yesil yagli boya kusak ve cizgisi, supurgelik), tavan, kepenk
    acikligi olan arka duvar, elektrik borusu ve kelepceleri, kepengin solunda anahtar ve buat."""
    bt, sv = beton(), siva()
    kutu(-4.4, 4.2, -9.5, 0.3, -0.25, 0.0, bt, bevel=0.0)
    derz = duz('#2E2B28', 0.95)
    for y in (-2.05, -4.6):
        kutu(-4.2, 3.8, y - 0.007, y + 0.007, -0.002, 0.0005, derz, bevel=0.0)
    for x in (-1.3, 1.0):
        kutu(x - 0.007, x + 0.007, -9.0, 0.0, -0.002, 0.0005, derz, bevel=0.0)
    # arka duvar (yuzu y = 0) kepenk acikliginin iki yaninda ve ustunde
    kutu(-4.2, KAPI_X0, 0.0, 0.3, 0.0, 3.2, sv, bevel=0.0)
    kutu(KAPI_X1, 4.0, 0.0, 0.3, 0.0, 3.2, sv, bevel=0.0)
    kutu(KAPI_X0, KAPI_X1, 0.0, 0.3, 2.25, 3.2, sv, bevel=0.0)
    kutu(KAPI_X0 - 0.002, KAPI_X1 + 0.002, -0.001, 0.31, -0.012, 0.004, beton(), bevel=0.003)       # esik
    kutu(-4.2, 3.8, -9.5, 0.3, 3.0, 3.2, siva('#D6D0C4', 0.5), bevel=0.0)                            # tavan
    kutu(-4.4, -4.2, -9.5, 0.3, 0.0, 3.2, sv, bevel=0.0)                                             # sol duvar
    kutu(3.8, 4.0, -9.5, 0.3, 0.0, 3.2, sv, bevel=0.0)                                               # sag duvar
    kutu(-4.4, 4.0, -9.5, -9.2, 0.0, 3.2, sv, bevel=0.0)                                             # kameranin arkasi
    # yagli boya kusak, cizgisi ve supurgelik (kepengin iki yaninda)
    sup = ahsap('#1E1D1B', '#3A3835', 0.6, 'X', 10.0, 0.05, 1.0)
    for x0, x1 in ((-4.2, KAPI_X0 - 0.06), (KAPI_X1 + 0.06, 3.8)):
        kutu(x0, x1, -0.004, 0.0, 0.0, 1.0, siva('#55655F', 0.9, 1.0), bevel=0.0)
        kutu(x0, x1, -0.006, 0.0, 1.0, 1.035, siva('#34403C', 0.7, 0.6), bevel=0.0)
    for x0, x1 in ((-4.2, -1.6), (-1.597, KAPI_X0 - 0.06), (KAPI_X1 + 0.06, 3.8)):
        kutu(x0, x1, -0.018, 0.0, 0.0, 0.092, sup, bevel=0.005, seg=3)
    # elektrik borusu, kelepceler, buat, kepengin solunda anahtar; floresana cikan kol
    gal = metal('#9A9DA1', 0.45)
    boru((-4.2, -0.03, 2.52), (KAPI_X0 - 0.12, -0.03, 2.52), 0.011, gal, segs=16)
    for x in (-3.6, -2.7, -1.8, -0.9, 0.3, 0.75):
        yol_boru([(x, -0.002, 2.495), (x, -0.036, 2.50), (x, -0.043, 2.52), (x, -0.036, 2.54), (x, -0.002, 2.545)], 0.006, gal, segs=6, yassi=0.35, ad="Kelepce")
        cyl(0.004, 0.003, metal('#6E7176', 0.4), (x, -0.004, 2.553), axis='Y', bevel=0.0008, segs=8)
    kutu(0.86, 0.96, -0.05, 0.0, 2.47, 2.57, plastik('#D8D4CA', 0.5), bevel=0.006)
    boru((0.91, -0.03, 2.47), (0.91, -0.03, 1.33), 0.009, gal, segs=14)
    kutu(0.86, 0.96, -0.035, 0.0, 1.22, 1.33, plastik('#E4E0D6', 0.45), bevel=0.006)
    kutu(0.895, 0.925, -0.042, -0.03, 1.25, 1.30, plastik('#F4F1EA', 0.35), bevel=0.003)
    kutu(-0.79, -0.69, -0.05, 0.0, 2.47, 2.57, plastik('#D8D4CA', 0.5), bevel=0.006)
    boru((-0.74, -0.03, 2.57), (-0.74, -0.03, FL_Z + 0.03), 0.008, gal, segs=12)


# ------------------------------------------------------------------ kepenk (yari acik)
def kepenk_ciz():
    """Sac kepenk: iki yanda galvaniz ray, boyali (gri-yesil, yer yer pasli) seritler ve aralarindaki boncuk eklemler, alt
    kenarda aluminyum profil, kaucuk conta, ortada tutamak, cekme kayisi ve yanda asma kilit kulagi; ustte sac tambur kutusu."""
    x0, x1 = KAPI_X0, KAPI_X1
    xm, gen = (x0 + x1) / 2.0, x1 - x0 + 0.06
    sac = sac_boya('#7F8C86', 0.42, 0.55)
    gal = metal('#9A9DA1', 0.45)
    koyu = duz('#17181A', 0.85)
    for x in (x0, x1):
        kutu(x - 0.06, x + 0.06, -0.085, -0.004, 0.0, KEPENK_UST + 0.02, gal, bevel=0.004)
        kutu(x - 0.022, x + 0.022, -0.0875, -0.084, 0.0, KEPENK_UST + 0.02, koyu, bevel=0.0)          # rayin olugu
        for z in (0.35, 1.15, 1.95):
            cyl(0.006, 0.004, metal('#6E7176', 0.4), (x + (0.04 if x > xm else -0.04), -0.088, z), axis='Y', bevel=0.001, segs=10)
    h = 0.072
    n = max(1, int(round((KEPENK_UST - KEPENK_ALT - 0.06) / h)))
    for i in range(n):
        zc = KEPENK_ALT + 0.06 + h * (i + 0.5)
        box((gen, 0.012, h - 0.008), sac, (xm, -0.045, zc), rot=(math.radians(4.0), 0, 0), bevel=0.004, seg=2)
        cyl(0.0065, gen, sac, (xm, -0.050, zc - h / 2.0), axis='X', bevel=0.0, segs=12)
    # alt profil, conta, tutamak, cekme kayisi, kilit kulagi
    alu = metal('#A9ADB3', 0.35, 0.6)
    kutu(x0 - 0.03, x1 + 0.03, -0.068, -0.022, KEPENK_ALT, KEPENK_ALT + 0.062, alu, bevel=0.004)
    kutu(x0 - 0.03, x1 + 0.03, -0.060, -0.030, KEPENK_ALT - 0.014, KEPENK_ALT, kaucuk(), bevel=0.003)
    yol_boru([(xm - 0.09, -0.068, KEPENK_ALT + 0.03), (xm - 0.085, -0.10, KEPENK_ALT + 0.03), (xm + 0.085, -0.10, KEPENK_ALT + 0.03),
              (xm + 0.09, -0.068, KEPENK_ALT + 0.03)], 0.008, gal, segs=10, ad="Kepenk_tutamak")
    kay = kumas('#2A2B2E', 0.9, 520.0, 0.0)
    box((0.035, 0.003, 0.52), kay, (xm + 0.42, -0.072, KEPENK_ALT - 0.25), rot=(0.06, 0.03, 0), bevel=0.001)
    box((0.05, 0.006, 0.05), metal('#5A5C60', 0.45), (xm + 0.42, -0.074, KEPENK_ALT - 0.52), bevel=0.003)
    kutu(x1 - 0.20, x1 - 0.14, -0.09, -0.068, KEPENK_ALT + 0.01, KEPENK_ALT + 0.05, metal('#6E7176', 0.4), bevel=0.002)
    # tambur kutusu (sac, kenarlari pahli) ve yan kapaklari
    kutu(x0 - 0.15, x1 + 0.15, -0.42, -0.004, KEPENK_UST, KEPENK_UST + 0.40, sac_boya('#8A958F', 0.45, 0.35), bevel=0.012, seg=3)
    for x in (x0 - 0.155, x1 + 0.145):
        kutu(x, x + 0.01, -0.425, -0.004, KEPENK_UST - 0.005, KEPENK_UST + 0.405, sac_boya('#6E7A74', 0.45, 0.6), bevel=0.003)


# ------------------------------------------------------------------ disari: kaldirim, yol, park etmis araba, karsi vitrin
def disari_ciz():
    """Kepenk araligindan gorunen sokak (alan derinligiyle bulanik): kaldirim ve bordur, iki baba (gunesle iceri uzun golge),
    yol ve serit cizgisi, karsi bordur ve kaldirim, park etmis koyu bir araba, isikli bir vitrinin alt kismi."""
    kt = kaldirim()
    kutu(-6.0, 9.0, 0.3, 2.6, -0.08, 0.0, kt, bevel=0.0)
    tas = _mat(('am_bordur',), "Am_bordur", '#8C867E', 0.7, None)
    kutu(-6.0, 9.0, 2.6, 2.78, -0.16, 0.0, tas, bevel=0.01)
    kutu(-6.0, 9.0, 2.78, 11.0, -0.24, -0.14, asfalt(), bevel=0.0)
    boya = duz('#D9D4C6', 0.6)
    for x in (-4.0, -1.0, 2.0, 5.0, 8.0):
        kutu(x, x + 1.6, 6.85, 6.97, -0.14, -0.138, boya, bevel=0.0)
    kutu(-6.0, 9.0, 10.82, 11.0, -0.16, 0.0, tas, bevel=0.01)
    kutu(-6.0, 9.0, 11.0, 13.0, -0.08, 0.0, kt, bevel=0.0)
    for x in (1.55, 2.85):                                                     # babalar
        cyl(0.055, 0.78, metal('#2A2C30', 0.5, 0.5), (x, 1.9, 0.39), bevel=0.006, segs=24)
        sph(0.058, metal('#2A2C30', 0.5, 0.5), (x, 1.9, 0.78))
        cyl(0.057, 0.04, duz('#C9B14A', 0.4), (x, 1.9, 0.62), bevel=0.0, segs=24)
    # karsi cephe: sicak siva, koyu supurgelik, vitrin (isikli), kapi
    cep = siva('#B98E6A', 0.8)
    golgesiz(kutu(-8.0, 12.0, 13.0, 13.4, -0.08, 8.0, cep, bevel=0.0))
    golgesiz(kutu(-8.0, 12.0, 12.97, 13.0, -0.08, 0.45, duz('#3A302A', 0.8), bevel=0.0))
    vitrin = M('#FFC98A', 0.3, 0.0, float(AYAR['vitrin']))
    cer = duz('#1E1C1B', 0.5)
    for vx0, vx1 in ((-1.2, 1.9), (2.3, 5.6)):
        golgesiz(kutu(vx0, vx1, 12.98, 13.0, 0.45, 2.7, vitrin, bevel=0.0))
        golgesiz(kutu(vx0 - 0.06, vx1 + 0.06, 12.94, 12.985, 0.40, 0.47, cer, bevel=0.0))
        for xx in (vx0 - 0.03, (vx0 + vx1) / 2.0, vx1 + 0.03):
            golgesiz(kutu(xx - 0.03, xx + 0.03, 12.94, 12.985, 0.45, 2.7, cer, bevel=0.0))
    golgesiz(kutu(6.0, 7.1, 12.96, 13.0, 0.0, 2.3, duz('#2A2420', 0.6), bevel=0.0))
    # park etmis araba (karsi seritte; arkadan gunes alir, koyu siluet)
    gov = _mat(('am_araba',), "Am_araba", '#3B4A57', 0.28, None, kaplama=0.8)
    y, zy = 9.6, -0.14
    golgesiz(box((4.0, 1.72, 0.62), gov, (2.6, y, zy + 0.62), bevel=0.14, seg=4))
    golgesiz(box((2.2, 1.55, 0.52), duz('#151A20', 0.12), (2.4, y, zy + 1.15), bevel=0.16, seg=4))
    for x in (1.25, 3.95):
        golgesiz(cyl(0.31, 0.22, kaucuk(), (x, y - 0.78, zy + 0.31), axis='Y', bevel=0.03, segs=32))
        golgesiz(cyl(0.18, 0.02, metal('#B9BCC0', 0.3), (x, y - 0.89, zy + 0.31), axis='Y', bevel=0.004, segs=24))
    golgesiz(box((0.06, 0.18, 0.08), M('#C0281C', 0.3, 0.0, 2.0), (0.62, y - 0.7, zy + 0.78), bevel=0.01))


# ------------------------------------------------------------------ sol: alet panosu, raf, kask
def anahtar_ciz(x, z, boy, mat):
    """Asili acik agizli / yildiz anahtar (z: ustteki halkanin merkezi)."""
    kal = 0.004
    torus(0.016 * boy / 0.2, 0.005 * boy / 0.2, mat, (x, -0.034, z), axis='Y', seg=24, rseg=8)
    box((0.016 * boy / 0.2, kal, boy), mat, (x, -0.034, z - 0.016 - boy / 2.0), bevel=0.002)
    ag_z = z - 0.032 - boy
    box((0.034 * boy / 0.2, kal + 0.002, 0.024 * boy / 0.2), mat, (x, -0.034, ag_z), bevel=0.003)
    for sx in (-1, 1):
        box((0.008 * boy / 0.2, kal + 0.002, 0.026 * boy / 0.2), mat, (x + sx * 0.012 * boy / 0.2, -0.034, ag_z - 0.02 * boy / 0.2), bevel=0.002)


def alet_panosu_ciz():
    """Bisikletin ustunde delikli alet panosu: tahta cita cerceve, cividen asili anahtarlar, tornavidalar, pense, cekic,
    lastik sokme levyeleri, yedek ic lastik ve kask; ustunde tahta raf (koliler, boya kutusu, sprey)."""
    px0, px1, pz0, pz1 = -3.36, -1.96, 1.16, 2.24
    xm = (px0 + px1) / 2.0
    box((px1 - px0, 0.016, pz1 - pz0), delikli_pano(), (xm, -0.024, (pz0 + pz1) / 2.0), bevel=0.002)
    cita = ahsap('#5A3D22', '#8A6440', 0.55, 'X', 10.0, 0.1, 0.8)
    kutu(px0 - 0.03, px1 + 0.03, -0.04, -0.016, pz1, pz1 + 0.03, cita, bevel=0.004)
    kutu(px0 - 0.03, px1 + 0.03, -0.04, -0.016, pz0 - 0.03, pz0, cita, bevel=0.004)
    for x in (px0 - 0.03, px1):
        kutu(x, x + 0.03, -0.04, -0.016, pz0, pz1, ahsap('#5A3D22', '#8A6440', 0.55, 'Z', 10.0, 0.1, 0.8), bevel=0.004)
    civi = metal('#8E9196', 0.35)

    def civi_ciz(x, z, uz=0.05):
        cyl(0.0035, uz, civi, (x, -0.032 - uz / 2.0, z), axis='Y', bevel=0.0, segs=10)

    krom = metal('#C6CACF', 0.22, 0.4)
    # anahtarlar (buyukten kucuge)
    for i, boy in enumerate((0.20, 0.17, 0.145, 0.12, 0.10)):
        x = px0 + 0.12 + i * 0.07
        civi_ciz(x, 2.10)
        anahtar_ciz(x, 2.09, boy, krom)
    # tornavidalar (renkli saplar, bir askida)
    kutu(px0 + 0.52, px0 + 0.80, -0.07, -0.032, 2.04, 2.06, metal('#4A4F55', 0.5), bevel=0.003)
    for i, r in enumerate(('#C8331F', '#E0B020', '#2F5E8C', '#2C2C2E')):
        x = px0 + 0.555 + i * 0.065
        cyl(0.012, 0.09, plastik(r, 0.35, 0.3), (x, -0.051, 2.11), bevel=0.003, segs=16)
        cyl(0.0035, 0.13, krom, (x, -0.051, 1.98), bevel=0.0, segs=10)
    # pense (iki capraz kol, kirmizi saplar)
    kok_ac("Am_pense", (px0 + 0.98, -0.036, 1.98), (0, math.radians(8), 0))
    for s in (-1, 1):
        box((0.012, 0.006, 0.17), metal('#5A5D62', 0.4), (s * 0.012, 0, -0.03), rot=(0, s * 0.12, 0), bevel=0.002)
        cyl(0.009, 0.11, plastik('#B0281C', 0.5), (s * 0.024, 0, -0.07), rot=(0, s * 0.14, 0), bevel=0.003, segs=12)
    cyl(0.008, 0.012, metal('#5A5D62', 0.4), (0, 0, 0.045), axis='Y', bevel=0.001, segs=12)
    kok_kapat()
    civi_ciz(px0 + 0.98, 2.04)
    # cekic (yatay, iki civide)
    civi_ciz(px0 + 0.16, 1.72)
    civi_ciz(px0 + 0.40, 1.72)
    cyl(0.013, 0.34, ahsap('#8A6A40', '#C0A070', 0.6, 'X', 20.0, 0.0, 0.6), (px0 + 0.30, -0.05, 1.74), axis='X', bevel=0.003, segs=14)
    box((0.03, 0.03, 0.11), metal('#3A3D42', 0.4), (px0 + 0.12, -0.05, 1.755), bevel=0.004)
    # lastik sokme levyeleri (mavi plastik, yelpaze)
    civi_ciz(px0 + 0.62, 1.80)
    for i, a in enumerate((-0.18, 0.0, 0.18)):
        box((0.018, 0.005, 0.12), plastik('#1F6FB8', 0.4, 0.2), (px0 + 0.62 + a * 0.06, -0.038 - i * 0.004, 1.74), rot=(0, a, 0), bevel=0.003)
    # yedek ic lastik (iki kat sarilmis halka) bir civide
    civi_ciz(px0 + 0.92, 1.80)
    torus(0.13, 0.011, kaucuk(), (px0 + 0.92, -0.05, 1.67), axis='Y', seg=48, rseg=10)
    torus(0.12, 0.010, kaucuk(), (px0 + 0.935, -0.062, 1.665), rot=(0, 0.1, 0), axis='Y', seg=48, rseg=10)
    # kask: panonun sag ucunda bir kancada
    kanca = metal('#6E7176', 0.42)
    yol_boru(egri([(px1 - 0.16, -0.03, 1.73), (px1 - 0.16, -0.07, 1.72), (px1 - 0.16, -0.098, 1.74)], 6), 0.005, kanca, segs=10, ad="Kanca")
    kask_ciz(px1 - 0.16, -0.135, 1.65)
    # raf: tahta tabla ve iki sac konsol; ustunde koliler, boya kutusu, sprey
    rz = 2.38
    kutu(px0 - 0.05, px1 + 0.05, -0.28, -0.0, rz - 0.028, rz, ahsap('#6A5136', '#A88660', 0.7, 'X', 8.0, 0.0, 0.9), bevel=0.004)
    for x in (px0 + 0.15, px1 - 0.15):
        kutu(x - 0.012, x + 0.012, -0.24, -0.0, rz - 0.11, rz - 0.028, metal('#4A4F55', 0.5), bevel=0.002)
    koli(px0 + 0.24, -0.14, rz, 0.36, 0.24, 0.22, '#B48A58', 0.05)
    koli(px0 + 0.66, -0.15, rz, 0.30, 0.22, 0.16, '#A87E50', -0.10, True, '#8A6A3C')
    lathe([(0.0, 0.16), (0.07, 0.16), (0.074, 0.156), (0.072, 0.15), (0.072, 0.004), (0.068, 0.0), (0.0, 0.0)], metal('#B9BCC0', 0.35, 0.8),
          (px1 - 0.33, -0.13, rz), sub=0, segs=32)
    cyl(0.073, 0.06, plastik('#D8C8A0', 0.6), (px1 - 0.33, -0.13, rz + 0.07), bevel=0.0, segs=32)       # etiket
    cyl(0.03, 0.19, plastik('#C8331F', 0.35, 0.4), (px1 - 0.14, -0.12, rz + 0.095), bevel=0.006, segs=20)
    cyl(0.02, 0.04, plastik('#E8E4DC', 0.4), (px1 - 0.14, -0.12, rz + 0.21), bevel=0.004, segs=16)


def kapi_yani_ciz():
    """Kepengin solunda duvar dibinde ust uste koliler ve rayina yasli supurge."""
    koli(0.70, -0.26, 0.0, 0.46, 0.36, 0.34, '#B48A58', 0.06, True, '#C9B58C', True)
    koli(0.66, -0.25, 0.345, 0.34, 0.28, 0.24, '#A87E50', -0.14)
    koli(0.70, -0.24, 0.59, 0.24, 0.20, 0.14, '#C09A68', 0.22)
    boru((1.02, -0.11, 0.09), (0.99, -0.03, 1.40), 0.012, ahsap('#8A6A40', '#C0A070', 0.6, 'Z', 20.0, 0.0, 0.6), segs=12)
    kutu(0.90, 1.14, -0.17, -0.10, 0.07, 0.11, plastik('#3A6A9A', 0.6), bevel=0.01)
    kil = _mat(('kil',), "Ks_supurge_kil", '#2A2A2C', 0.9, None)
    for i in range(22):
        for j in range(3):
            xx, yy = 0.912 + i * 0.0105, -0.16 + j * 0.022
            boru((xx, yy, 0.072), (xx + 0.006 * math.sin(i * 1.7 + j), yy - 0.008 + 0.006 * math.cos(i * 2.3), 0.002), 0.0045, kil, segs=5, r2=0.0035)


# ------------------------------------------------------------------ floresan armatur
def floresan_ciz():
    """Atolye tipi floresan: beyaz sac govde, iki yana acilan yansitici kanatlar, altinda ciplak tup (isik yayar) ve duylar,
    duvara iki galvaniz kol; altinda serin, ince uzun alan isigi (duvari ve logonun arkasini yikar)."""
    sac = sac_boya('#D3D5CF', 0.34, 0.15)
    yan = sac_boya('#ECEDE8', 0.26, 0.05)
    box((FL_BOY + 0.04, 0.07, 0.045), sac, (FL_X, FL_Y, FL_Z + 0.03), bevel=0.004)
    for s in (-1, 1):
        box((FL_BOY + 0.02, 0.05, 0.0015), yan, (FL_X, FL_Y + s * 0.05, FL_Z + 0.004), rot=(s * 0.55, 0, 0), bevel=0.0)
    for s in (-1, 1):
        box((0.004, 0.14, 0.06), sac, (FL_X + s * (FL_BOY / 2.0 + 0.02), FL_Y, FL_Z + 0.02), bevel=0.0015)
        box((0.02, 0.016, 0.02), duz('#2B2420', 0.32), (FL_X + s * (FL_BOY / 2.0 - 0.01), FL_Y, FL_Z - 0.022), bevel=0.003)
        boru((FL_X + s * FL_BOY * 0.33, -0.004, FL_Z + 0.03), (FL_X + s * FL_BOY * 0.33, FL_Y + 0.03, FL_Z + 0.03), 0.006, metal('#9A9DA1', 0.45), segs=10)
    yanik = M('#F4FAFF', 0.3, 0.0, float(AYAR['floresan']))
    sonuk = M('#DADDDB', 0.28, 0.0)
    tup = cyl(0.013, FL_BOY - 0.04, yanik, (FL_X, FL_Y, FL_Z - 0.022), axis='X', bevel=0.0, segs=20)
    for s in (-1, 1):
        cyl(0.0136, 0.016, metal('#C6CACF', 0.3), (FL_X + s * (FL_BOY / 2.0 - 0.028), FL_Y, FL_Z - 0.022), axis='X', bevel=0.0, segs=20)
    lo = isik('AREA', "Am_floresan", (FL_X, FL_Y - 0.02, FL_Z - 0.05), (FL_X, -1.2, 0.6), float(AYAR['floresan_isik']), (0.93, 0.97, 1.0),
              shape='RECTANGLE', size=FL_BOY, size_y=0.08)
    try:
        lo.visible_camera = False
    except Exception:
        pass
    FLORESAN.update(tup=tup, isik=lo, yanik=yanik, sonuk=sonuk)


def floresan_ayarla(yanik):
    if not FLORESAN:
        return
    FLORESAN['tup'].data.materials[0] = FLORESAN['yanik'] if yanik else FLORESAN['sonuk']
    FLORESAN['isik'].data.energy = float(AYAR['floresan_isik']) if yanik else 0.0


# ------------------------------------------------------------------ isiklar
def garaj_isiklari_kur():
    """Aksam gunesi kepenk araligindan (alcak, sicak; betonda kameraya dogru uzanan iz), aralikta gunesli kaldirimdan yansiyan
    sicak dolgu, kamera tarafindan cok hafif dolgu; havada toz (gunes huzmesi gorunur; maskelerde ve yamalarda gizlenir).
    Floresan ve ampul kendi fonksiyonlarinda."""
    g = gunes_yonu()
    gl = isik('SUN', "Am_gunes", (2.0, 8.0, 3.0), None, float(AYAR['gunes']), (1.0, 0.62, 0.34), angle=math.radians(1.5))
    gl.rotation_euler = g.to_track_quat('-Z', 'Y').to_euler()
    lk = isik('AREA', "Am_kapi", ((KAPI_X0 + KAPI_X1) / 2.0, 0.5, 0.7), (0.3, -3.0, 0.8), float(AYAR['kapi']), (1.0, 0.72, 0.48),
              shape='RECTANGLE', size=KAPI_X1 - KAPI_X0, size_y=1.1)
    ld = isik('AREA', "Am_dolgu", (0.0, -8.6, 2.4), (0.0, 0.0, 1.2), float(AYAR['dolgu']), (1.0, 0.92, 0.82), shape='RECTANGLE', size=6.0, size_y=2.5)
    for o in (lk, ld):
        try:
            o.visible_camera = False
        except Exception:
            pass
    if float(AYAR.get('toz', 0.0)) > 0:
        try:
            h = kutu(-3.8, 3.4, -8.85, -0.35, 0.35, 2.65, hacim_mat(float(AYAR['toz'])), bevel=0.0)
            h.name = "Am_hacim"
            HACIM.append(h)
        except Exception as e:
            log("toz hacmi kurulamadi:", e)


# ------------------------------------------------------------------ resimdeki yerler
def huzme_ucu(p, y_sinir=-3.0):
    """Gunes isini p'den (kepenk araliginda) iceri: zemine ya da y_sinir'a (kadrajin alt kenari civari) ulastigi nokta."""
    g = gunes_yonu()
    s1 = p[2] / max(1e-4, -g.z)
    s2 = (p[1] - y_sinir) / max(1e-4, -g.y)
    s = min(s1, s2)
    return (p[0] + g.x * s, p[1] + g.y * s, p[2] + g.z * s)


def _uv_kutu(noktalar):
    us, vs = [], []
    for p in noktalar:
        u, v = resimde(*p)
        us.append(u)
        vs.append(v)
    return (max(0.0, min(us)), max(0.0, min(vs)), min(1.0, max(us)), min(1.0, max(vs)))


def _alan(k):
    return {"x0": round(k[0], 5), "y0": round(k[1], 5), "x1": round(k[2], 5), "y1": round(k[3], 5)}


def floresan_yama_alani(px_x, px_y):
    """Floresanin yaktigi duvar bolgesi (piksel, sol ustten): armaturun cevresi ve altindaki duvar."""
    k = _uv_kutu([(FL_X - 1.6, 0.0, 1.25), (FL_X + 1.6, 0.0, 1.25), (FL_X - 1.6, 0.0, 3.0), (FL_X + 1.6, 0.0, 3.0),
                  (FL_X - 1.6, FL_Y - 0.1, FL_Z + 0.1), (FL_X + 1.6, FL_Y - 0.1, FL_Z + 0.1)])
    x0, y0 = int(math.floor(k[0] * px_x)), int(math.floor(k[1] * px_y))
    x1, y1 = int(math.ceil(k[2] * px_x)), int(math.ceil(k[3] * px_y))
    return (max(0, x0), max(0, y0), min(px_x, x1), min(px_y, y1))


def armalar_veri(sahne):
    """Cantadaki basili armalar (kurulum_sahne.py > arma_ciz; yerlestir ile tasinmis dunya noktalari) -> yerlesim kayitlari:
    cx, cy merkez; ux, uy merkezden sag kenar ortasina; vx, vy merkezden alt kenar ortasina (0-1); r, g, b armanin isigi
    (sahnede merkez cevresinin medyani x ikincil katmanin kazanci; harfin rengi ana renk x bu isik). Kurulumdakiyle ayni."""
    out = []
    for a in (globals().get('ARMALAR') or []):
        try:
            cu, cv = resimde(*a['merkez'])
            su, sv = resimde(*a['sag'])
            au, av = resimde(*a['alt'])
            isik = [1.0, 1.0, 1.0]
            if sahne is not None:
                import numpy as np
                h, w = sahne.shape[0], sahne.shape[1]
                yr = max(1, int(0.25 * math.hypot((au - cu) * w, (av - cv) * h)))
                x_, y_ = int(cu * w), int(cv * h)
                parca = sahne[max(0, h - 1 - y_ - yr):h - y_ + yr, max(0, x_ - yr):x_ + yr + 1, :3]
                if parca.size:
                    kaz = KAZANC.get(ONEK + "_katman_ikincil.png", 1.0)
                    isik = [round(float(min(1.0, np.median(parca[:, :, k]) * kaz)), 4) for k in range(3)]
            out.append({"kod": a['kod'], "cx": round(cu, 5), "cy": round(cv, 5), "ux": round(su - cu, 5), "uy": round(sv - cv, 5),
                        "vx": round(au - cu, 5), "vy": round(av - cv, 5), "r": isik[0], "g": isik[1], "b": isik[2]})
        except Exception:
            log("HATA arma", a.get('kod'), "\n" + traceback.format_exc())
    return out


def garaj_yerlesim_yaz(px_x, px_y, katmanlar, fl_yama, sahne=None):
    a = ((KAPI_X0 + KAPI_X1) / 2.0, -0.05, KEPENK_ALT * 0.5)
    b = huzme_ucu(a)
    kose = [(KAPI_X0, -0.05, 0.0), (KAPI_X1, -0.05, 0.0), (KAPI_X0, -0.05, KEPENK_ALT), (KAPI_X1, -0.05, KEPENK_ALT)]
    huzme = _uv_kutu(kose + [huzme_ucu(p) for p in kose])
    au, av = resimde(*a)
    bu, bv = resimde(*b)
    ul, _ = resimde(KAPI_X0, -0.05, KEPENK_ALT * 0.5)
    ur, _ = resimde(KAPI_X1, -0.05, KEPENK_ALT * 0.5)
    tup = resim_kutusu([FLORESAN['tup']]) if FLORESAN else None
    veri = {
        "aciklama": "Ana menu garaj sahnesinin yerlesimi. Tools/Blender/ana_menu_garaj.py YAZAR (elle degistirme), UiAnaMenuGaraj.cs okur. "
                    "Koordinatlar garaj.png'ye gore 0-1 (x saga, y asagi; sol ust 0,0). katmanlar: sirket rengine boyanan saydam PNG'ler "
                    "(garaj_katman_<kod>.png; renk 0 = ana, 1 = ikincil). floresan: garaj_floresan.png'nin (floresan sonukken) yeri; "
                    "floresanTup: tupun yeri (parilti). kapi: kepenk araligi. huzme: gunes huzmesinin alani; ax, ay -> bx, by huzmenin "
                    "ekseni, genislik yari eni (resim genisliginin orani). hizaX / hizaY: pencere orani resimden farkliyken tasan "
                    "kismin ne kadari soldan / ustten kirpilir (0-1). armalar: cantadaki basili armalar; arayuz son oyunun sirket "
                    "harfini yazar: cx, cy merkez, ux, uy merkezden sag kenar ortasina, vx, vy merkezden alt kenar ortasina, r, g, b "
                    "armanin isigi (harf rengi ana renk x bu isik).",
        "surum": 1,
        "genislik": int(px_x),
        "yukseklik": int(px_y),
        "hizaX": 0.5,
        "hizaY": 0.35,
        "katmanlar": [{"kod": kod, "renk": renk, "x0": round(k[0], 5), "y0": round(k[1], 5), "x1": round(k[2], 5), "y1": round(k[3], 5)}
                      for kod, renk, k in katmanlar if k is not None],
        "floresan": _alan((fl_yama[0] / float(px_x), fl_yama[1] / float(px_y), fl_yama[2] / float(px_x), fl_yama[3] / float(px_y)))
                    if fl_yama else _alan((0, 0, 0, 0)),
        "floresanTup": _alan(tup) if tup else _alan((0, 0, 0, 0)),
        "kapi": _alan(_uv_kutu(kose)),
        "huzme": dict(_alan(huzme), ax=round(au, 5), ay=round(av, 5), bx=round(bu, 5), by=round(bv, 5),
                      genislik=round(abs(ur - ul) * 0.45, 5)),
        "armalar": armalar_veri(sahne),
    }
    yol = os.path.join(CIKTI, ONEK + "_yerlesim.json")
    with open(yol, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(veri, fh, indent=2)
        fh.write("\n")
    log("yazildi", yol)


# ------------------------------------------------------------------ bulanik kopya (alt ekranlar)
def _kutu_bulanik(a, r, np):
    """Kutu bulanikligi (kumulatif toplamla; uc kez ust uste ~Gauss). a: (h, w, k) float32, r: yaricap (piksel)."""
    if r < 1:
        return a
    for eksen in (0, 1):
        dolgu = [(0, 0)] * a.ndim
        dolgu[eksen] = (r + 1, r)
        c = np.cumsum(np.pad(a, dolgu, mode='edge'), axis=eksen, dtype=np.float64)
        n = a.shape[eksen]
        ust = np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), axis=eksen)
        alt = np.take(c, np.arange(0, n), axis=eksen)
        a = ((ust - alt) / (2 * r + 1)).astype(np.float32)
    return a


def bulanik_yaz(sahne, hedef):
    """Sahnenin yari boyda, iyice bulanik, biraz soluk ve karartilmis kopyasi (cam panellerin altinda dikkat dagitmaz)."""
    import numpy as np
    a = sahne[:, :, :3]
    h, w = (a.shape[0] // 2) * 2, (a.shape[1] // 2) * 2
    b = a[:h, :w].reshape(h // 2, 2, w // 2, 2, 3).mean(axis=(1, 3)).astype(np.float32)
    r = max(2, int(round(b.shape[1] * float(AYAR['bulanik_yaricap']))))
    for _ in range(3):
        b = _kutu_bulanik(b, r, np)
    gri = b.mean(axis=2, keepdims=True)
    b = (gri + (b - gri) * 0.82) * float(AYAR['bulanik_parlaklik'])
    cik = np.ones((b.shape[0], b.shape[1], 4), dtype=np.float32)
    cik[:, :, :3] = b
    _yaz(cik, hedef)
    log("yazildi", hedef, "%dx%d" % (b.shape[1], b.shape[0]))


# ------------------------------------------------------------------ ana
def ana():
    global SC, ROOT, TH
    os.makedirs(OUT_DIR, exist_ok=True)
    ayar_oku()
    os.makedirs(CIKTI, exist_ok=True)
    secim = set(s.strip() for s in os.environ.get("KURYE_HUD_SADECE", "").split(",") if s.strip())
    px_x, px_y, ornek = int(AYAR['genislik']), int(AYAR['yukseklik']), int(AYAR['ornek'])
    if "hizli" in secim:
        px_x, px_y, ornek = px_x // 2, px_y // 2, max(16, ornek // 6)
    TH = TW * float(px_y) / float(px_x)
    log("blender", bpy.app.version_string, "ayar", AYAR, "secim", sorted(secim), "boy", px_x, px_y, "ornek", ornek)
    win = bpy.context.window
    prev = win.scene if win else None
    SC = bpy.data.scenes.new("AnaMenuGaraj_tmp")
    if win:
        win.scene = SC
    world = bpy.data.worlds.new("AnaMenuGaraj_World")
    try:
        try:
            world.use_nodes = True
        except Exception:
            pass
        SC.world = world
        bg = world.node_tree.nodes.get("Background")
        if bg:
            bg.inputs[0].default_value = (1.0, 0.70, 0.50, 1)
            bg.inputs[1].default_value = float(AYAR['gok'])
        cd = bpy.data.cameras.new("AnaMenuGaraj_Cam")
        cd.sensor_width = 36
        cd.sensor_fit = 'HORIZONTAL'
        cd.type = 'PERSP'
        cd.lens = 36.0 / TW
        cd.shift_x = 0.0
        cd.shift_y = (A_UST - TH / 2.0) / TW
        cd.clip_start = 0.1
        cd.clip_end = 60.0
        try:
            cd.dof.use_dof = True
            cd.dof.focus_distance = float(AYAR['odak'])
            cd.dof.aperture_fstop = float(AYAR['fstop'])
        except Exception as e:
            log("alan derinligi yok:", e)
        _MADE['cameras'].append(cd)
        cam = bpy.data.objects.new("AnaMenuGaraj_Cam", cd)
        SC.collection.objects.link(cam)
        SC.camera = cam
        cam.location = (KAM_X, KAM_Y, KAM_Z)
        cam.rotation_euler = (math.pi / 2, 0.0, 0.0)
        r = SC.render
        r.engine = 'CYCLES'
        r.film_transparent = False
        r.resolution_percentage = 100
        r.image_settings.file_format = 'PNG'
        r.image_settings.color_mode = 'RGB'
        try:
            r.image_settings.color_depth = '8'
            r.image_settings.compression = int(AYAR['png_sikistirma'])
        except Exception:
            pass
        for vt in ('AgX', 'Filmic', 'Standard'):
            try:
                SC.view_settings.view_transform = vt
                break
            except Exception:
                pass
        try:
            SC.view_settings.look = 'None'
        except Exception:
            pass
        SC.view_settings.exposure = float(AYAR['pozlama'])
        try:
            SC.cycles.use_denoising = True
        except Exception:
            pass
        for ad, deger in (("use_adaptive_sampling", True), ("adaptive_threshold", 0.025), ("adaptive_min_samples", 32), ("max_bounces", 6),
                          ("diffuse_bounces", 3), ("glossy_bounces", 4), ("transmission_bounces", 2),
                          ("transparent_max_bounces", 4), ("caustics_reflective", False), ("caustics_refractive", False),
                          ("sample_clamp_indirect", 8.0), ("volume_bounces", 0)):
            try:
                setattr(SC.cycles, ad, deger)
            except Exception:
                pass
        try:
            r.use_persistent_data = True
        except Exception:
            pass
        try:
            prefs = bpy.context.preferences.addons['cycles'].preferences
            if prefs.compute_device_type and prefs.compute_device_type != 'NONE':
                SC.cycles.device = 'GPU'
        except Exception as e:
            log("gpu:", e)
        log("sahne hazir, gorunum", SC.view_settings.view_transform, "aygit", SC.cycles.device)

        t1 = time.time()
        ROOT = None
        parcalar = (
            ("oda", garaj_oda_ciz, {}),
            ("kepenk", kepenk_ciz, {}),
            ("disari", disari_ciz, {}),
            ("floresan", floresan_ciz, {}),
            ("alet panosu", alet_panosu_ciz, {}),
            ("kapi yani", kapi_yani_ciz, {}),
            ("bisiklet", bisiklet_ciz, {}),
            # kurulumdaki canta (orada masanin onunde): bisikletin onunde yerde, kameraya biraz donuk
            ("canta", lambda: yerlestir(canta_ciz, d=(-0.95, 0.12, 0.0), rz=38.0, merkez=(-0.62, -1.05, 0.0)), {}),
            # kurulumdaki emaye abajurlu ampul (orada tabelanin onunde): solda, bisikletin ve panonun onunde
            ("ampul", lambda: yerlestir(ampul_ciz, d=(-1.05, -0.05, 0.0)), {}),
        )
        for ad, fn, kw in parcalar:
            try:
                fn(**kw)
            except Exception:
                kok_kapat()
                log("HATA", ad, "(atlandi)\n" + traceback.format_exc())
        garaj_isiklari_kur()
        log("kuruldu: %d nesne (ana %d, ikincil %d) %.1fs" % (len(OBJS), len(ANA), len(IKINCIL), time.time() - t1))

        # 1) sahne (opak; toz hacmi yalniz burada)
        sahne_yol = os.path.join(CIKTI, ONEK + ".png")
        ciz(sahne_yol, px_x, px_y, ornek)
        mb = os.path.getsize(sahne_yol) / 1048576.0
        log("%s.png %.1f MB, %.0f sn" % (ONEK, mb, time.time() - t1) + ("  UYARI: 10 MB'tan buyuk, cfg.json'da boyu kucult" if mb > 10 else ""))

        # 2) floresan sonukken yamasi: ayni bolge tozsuz, az ornekle yanik ve sonuk cizilir; yama = sahne + (sonuk - yanik)
        #    (kurulumdaki fark yontemi: degismeyen pikseller sahneyle birebir ayni, dikis olmaz)
        import numpy as np
        sahne = _oku(sahne_yol)
        fl_yama = None
        if FLORESAN:
            t2 = time.time()
            for h in HACIM:
                h.hide_render = True
            try:
                fl_yama = floresan_yama_alani(px_x, px_y)
                ok = max(16, int(AYAR['ornek_kare']) * ornek // max(1, int(AYAR['ornek'])))
                y_yanik, y_sonuk = os.path.join(OUT_DIR, "floresan_yanik.png"), os.path.join(OUT_DIR, "floresan_sonuk.png")
                floresan_ayarla(True)
                ciz(y_yanik, px_x, px_y, ok, fl_yama)
                floresan_ayarla(False)
                ciz(y_sonuk, px_x, px_y, ok, fl_yama)
                k0, k1 = _oku(y_yanik), _oku(y_sonuk)
                taban = _kirp(sahne, fl_yama, sahne.shape[0])
                hh, ww = min(taban.shape[0], k0.shape[0], k1.shape[0]), min(taban.shape[1], k0.shape[1], k1.shape[1])
                renk = np.clip(taban[:hh, :ww, :3] + (k1[:hh, :ww, :3] - k0[:hh, :ww, :3]), 0.0, 1.0)
                n = yama_yaz(renk, os.path.join(CIKTI, ONEK + "_floresan.png"), yumusak=max(8, int(28 * px_x / 1920)))
                log("floresan yamasi %.2f MB, %.0f sn" % (n / 1048576.0, time.time() - t2), fl_yama)
            except Exception:
                fl_yama = None
                log("HATA floresan yamasi (atlandi)\n" + traceback.format_exc())
            finally:
                floresan_ayarla(True)
                for h in HACIM:
                    h.hide_render = False

        # 3) bulanik kopya (alt ekranlar)
        try:
            bulanik_yaz(sahne, os.path.join(CIKTI, ONEK + "_bulanik.png"))
        except Exception:
            log("HATA bulanik (atlandi)\n" + traceback.format_exc())

        # 4) maskeler (saydam; isik yok, gurultu giderme kapali; iki katman tek cizimde) ve sirket rengi katmanlari
        t2 = time.time()
        r.film_transparent = True
        r.image_settings.color_mode = 'RGBA'
        try:
            SC.cycles.use_denoising = False
            SC.cycles.max_bounces = 0
            SC.cycles.use_adaptive_sampling = False
        except Exception:
            pass
        katmanlar = []
        try:
            maske_yol = os.path.join(OUT_DIR, "maske.png")
            maske_ciz(maske_yol, px_x, px_y)
            m_ana, m_iki = maske_oku(maske_yol)
            for kod, renk_no, alfa in (("ana", 0, m_ana), ("ikincil", 1, m_iki)):
                try:
                    katmanlar.append((kod, renk_no, katman_yaz(sahne, alfa, os.path.join(CIKTI, "%s_katman_%s.png" % (ONEK, kod)))))
                except Exception:
                    log("HATA katman", kod, "\n" + traceback.format_exc())
        except Exception:
            log("HATA maskeler (katmansiz devam)\n" + traceback.format_exc())
        log("maskeler ve katmanlar %.0f sn" % (time.time() - t2))
        garaj_yerlesim_yaz(px_x, px_y, katmanlar, fl_yama, sahne)
        log("ok ana menu garaji %.1fs" % (time.time() - t1))
    finally:
        temizle()
        FLORESAN.clear()
        DIS_NESNE.clear()
        try:
            if win:
                win.scene = prev
        except Exception as e:
            log("sahne geri:", e)
        try:
            for o in list(SC.objects):
                bpy.data.objects.remove(o, do_unlink=True)
            bpy.data.scenes.remove(SC)
            bpy.data.worlds.remove(world)
            for m in _MADE['materials']:
                bpy.data.materials.remove(m)
            for l in _MADE['lights']:
                bpy.data.lights.remove(l)
            for c in _MADE['cameras']:
                bpy.data.cameras.remove(c)
        except Exception as e:
            log("temizlik:", e)
        log("ANA MENU GARAJI BITTI ->", CIKTI)


try:
    ana()
except Exception:
    log("FATAL\n" + traceback.format_exc())
    raise
