# -*- coding: utf-8 -*-
"""Order Please (Kurye Tycoon) - ana menunun (giris ekraninin) garaj arka plani.
Unity: Kurye Tycoon > Blender > Ana menü garajını üret (giriş ekranı arka planı) (Editor/BlenderCalistir.cs). Blender arka
planda (-b) calisir; Text Editor'den de olur. Oyunda gercek zamanli 3D yok: UiAnaMenuGaraj.cs bu PNG'leri ust uste dizer.

Sahne (u225): kurulum ekranindaki (kurulum_sahne.py) ve odul duvarindaki (odul_duvari.py) AYNI kucuk kurye garaji. Plan:
kurulum ekranindaki arka duvar bu sahnenin SAG yan duvaridir (kepengin hemen yaninda); arka duvar kurulumun kapili sol duvari
(kepenk, kurulumdaki kapinin yerinde: koseden ~0.6 m); odul duvari karsidaki sol yan duvar (9.2 m uzakta, kadrajda yok).
Kamera sol arkadan saga donuk (KAM_YAW): solda arka duvarin sol kismi, ortada kepenk (logo ve menu), sagda kurulum duvari.
  - sag yan duvar: kurulum_sahne.py'nin kendi cizimleri (tabela, masa ve ustundekiler, mantar pano, harita, saat ve raf,
    aski: mont, kask, anahtarlik; bisiklet, canta, ampul, pompa, koliler, boru ve priz) KENDI koordinatlariyla cizilir ve tek
    bir kati donusumle (KUR_RZ, KUR_D) buraya tasinir: dizilis kurulum ekranindakiyle birebir ayni. Tabelanin koseleri
    garaj_yerlesim.json > tabela'ya yazilir; arayuz son oyunun logosunu ve adini oraya perspektifle yazar.
    Iki fark: bisiklet bu duvarin dibinde DEGIL (sol-orta zeminde profilden durur: GARAJ_BIS_YER / GARAJ_BIS_YON; kurulumdaki
    yerinde bu kameradan uctan gorunuyordu); duvar saati ibresiz cizilir (ibreleri arayuz gercek saate gore cizer:
    garaj_yerlesim.json > saat).
  - arka duvarin sol kismi: cay koseli celik raf (etiketli koliler, kiskacli calisma lambasi), beyaz tahta (teslimat listesi,
    rota), takvim (sayfasi BOS: gercek tarihi arayuz cizer; garaj_yerlesim.json > takvim), fis panosu, sigorta kutusu, yedek dis lastikler, yerde sarjdaki scooter akusu, sarj
    aleti, coklu priz ve uzatma kablosu; kepengin solunda koliler; kepengin ustunde floresan (arayuz kirpistirir).
  - kepenk yari acik, altindan alcak, sicak aksam gunesi (tozda huzme, betonda uzun iz), aralikta bulanik sokak; onunde yag
    lekeleri ve kaucuk paspas, yerde fisler.
u227: (1) sag yan duvar kurulumun oda_ciz'iyle de BIREBIR: duvar govdesi, kusak (ayni soyulma deseni: desen nesnenin kendi
koordinatinda), cizgi, supurgelik, boru, buat, anahtar, priz, pompa, koliler kurulumun kendi nesneleri (kurulum_odasi_duvari).
(2) Gercek zamanli isik: garaj.png TABAN (yalniz ic lambalar), gunun saati ve yagmur icin garaj_isik_<kod>.png yamalari
(VARYANT; ayrinti "gercek zamanli isik" bolumunde). Cikti listesine ekle: garaj_isik_sabah / ogle / ikindi / aksam / gece /
yagmur / yagmur_gece.png.
Hava (u227 sonrasi): arayuz havayi oyunun hava turlerinden rastgele secer (AnaMenuIsik.cs; internet yok). Kar icin iki yama daha:
garaj_isik_kar / kar_gece.png (karla kapli kaldirim, kar yiginlari, yagan kar, soguk mavi-beyaz isik). Bulut, soguk, ruzgar ve
firtina icin ayri render yok (arayuz efektleri).
YALNIZ BAZI YAMALAR: KURYE_GARAJ_SADECE=kar,kar_gece (Unity: Kurye Tycoon > Blender > Ana menü garajı: yalnız kar katmanları).
Sahne kurulur ama taban (garaj.png), floresan, bulanik kopya, maskeler ve katmanlar YENIDEN CIZILMEZ: diskteki garaj.png okunur
(boyu ondan alinir), yalniz taban kirpintisi (ic) ve istenen varyantlar az ornekle cizilir, yama = garaj.png + (varyant - ic)
(tam calismadaki hesabin aynisi), garaj_yerlesim.json'a yalniz isikVaryantlar kodlari eklenir.
YALNIZ YERLESIM (render yok): KURYE_GARAJ_SADECE=yerlesim (Unity: Kurye Tycoon > Blender > Ana menü garajı: yalnız yerleşim).
Yalniz kurulumun askisi (mont) ve cantasi kurulur, hicbir sey cizilmez; diskteki garaj_yerlesim.json'un armalar ve yazilar
dizileri yeniden hesaplanir (kurulum_sahne.py > baski_guncelle; isik diskteki garaj_katman_*.png'den), geri kalani ayni kalir.
u-detay (ayrinti turu; hepsi YALNIZ bu sahnede, kurulum_sahne.py degismez: asagidaki ayni adli tanimlar onun yerine gecer):
  - takvim guncel: sayfa bos cizilir, koseleri ve bolgeleri yerlesime yazilir (takvim_veri); ay / yil, gun adlari, izgara,
    gecmis gunlerin cizigi, bugunun halkasi ve ayin ust resmi (Resources/UI/Takvim/ay_NN.png) arayuzde (UiAnaMenuTakvim.cs).
  - isik huzmeleri kisildi (gunes, gok, kapi dolgusu, toz hacmi ve ileri sacilmasi; yamalarda parlak uclar yumusak sikisir).
  - askidaki mont kapitone sisme mont (mont_ciz): ustu ve kollari sabit antrasit, govdesi sirketin ANA rengi; goguste
    sirket adi + altinda kucuk satir (yazilar: mont, mont_alt); gogus armasi yok (armalar: yalniz canta).
  - bisiklet neon turuncu dag bisikleti (garaj_bisiklet_ciz): rengi SABIT, sirket rengi katmanlarina girmez. Garajin sol-orta
    zemininde, kameraya profilden, yan sehpasinda durur (kurulum duvarinin kosesinde degil); hafif dolgu isigi (bis_dolgu).
  - koliler ayrintili (koli): bant (ucu kalkik), kat yerleri, oluk kenari, ezik koseler, etiket / barkod, baski sembolleri, kir.
  Radyo bu sahnede hic yoktu (odul duvarinin rafinda var: odul_duvari.py; bu kadraja girmez).
Her duvarda ayni yesil yagli boya kusak, beton, supurgelik ve z 2.52'deki elektrik borusu. Isik ve pozlama kurulumla ayni dil.

Malzemeler, oda (siva, yesil yagli boya kusak, beton, supurgelik, elektrik borusu), bisiklet, canta, kask, koli ve ampul
kurulum_sahne.py'den gelir: o dosyanin sonundaki "ana()" cagrisindan onceki kismi BU betigin ad alaninda calistirilir
(kurulum_sahne.py degismez; orada yapilan malzeme / model degisikligi buraya da yansir). Kamera ve isik dili ayni (Cycles,
AgX, pozlama, alan derinligi, toz hacmi, numpy ile katman / yama yazimi).

SIRKET RENGI: canta, askidaki montun govdesi ve tabela notr gri cizilir (bisiklet artik sabit turuncu); iki maske ve saydam katman (garaj_katman_ana.png,
garaj_katman_ikincil.png) yazilir. Unity son oynanan oyunun sirket renklerine boyar (kayit yoksa varsayilan turuncu / krem).

Ciktilar (Resources/UI/AnaMenu/; .meta'lari Unity uretir, ice aktarma ayari Editor/ArayuzDokuAyari.cs):
  garaj.png                  opak sahne (AYAR genislik x yukseklik; varsayilan 1920 x 1080)
  garaj_bulanik.png          yari boy, bulanik ve karartilmis kopya (Kayitli oyunlar ve Ayarlar ekranlarinin arka plani)
  garaj_katman_ana.png       saydam, kirpilmis (canta govdesi, montun gogus bandinin altindaki govdesi, tabela)
  garaj_katman_ikincil.png   saydam, kirpilmis (canta armalari ve seritleri)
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

# u219: pozlama, ampul, calisma lambasi, toz ve alan derinligi kurulum_sahne.py ile ayni dilde (tonlar tutsun); gunes, gok ve
# kapi dolgusu kisildi (kepenk tarafi patliyordu), floresan sicak beyaz ve kisik (ortadaki duvar menu icin daha los)
AYAR = dict(genislik=1920, yukseklik=1080, ornek=192, ornek_kare=64, ornek_maske=40, pozlama=0.35, png_sikistirma=90,
            gunes=2.5,          # aksam gunesi (W/m2): kepenk araligindan girer (u-detay: 3.6 -> 2.5; huzme patliyordu)
            gok=0.30,           # disaridaki gok isigi (dunya arka plani)
            kapi=11.0,          # kepenk araligindaki sicak dolgu (gunesli kaldirimdan yansiyan isik; alan isigi, W; 16 -> 11)
            ampul=55.0,         # tavandan sarkan emaye abajurlu ampul (W; kurulumdakinin aynisi)
            masa_lambasi=8.0,   # raftaki kiskacli calisma lambasi (W; kurulumdaki masa lambasi gibi)
            floresan=6.0,       # floresan tupun isimasi
            floresan_isik=26.0, # floresanin altindaki sicak beyaz alan isigi (W)
            dolgu=20.0,         # kamera tarafindan cok hafif dolgu (W)
            bis_dolgu=16.0,     # bisikleti okutan yumusak dolgu (W; kameranin solundan, yukaridan; 0 = kapali)
            mont_dolgu=5.0,     # askidaki montu okutan cok hafif dolgu (W; dar alan isigi; 0 = kapali)
            vitrin=3.0,         # karsidaki vitrinin isimasi
            toz=0.008,          # havadaki toz (gunes huzmesi gorunur; 0 = kapali, render hizlanir). u-detay: 0.02 -> 0.008
            toz_yon=0.15,       # tozun ileri sacilmasi (anizotropi; kurulumda 0.45): gunes kameraya dogru geldigi icin yuksek
                                # deger huzmeyi beyaza patlatiyordu
            yama_omuz=0.80,     # isik yamalarinda parlak uclarin yumusak sikistirilmaya basladigi deger (0-1; 1 = kapali):
                                # hicbir piksel tam beyaza cikmaz (bkz. omuz_uygula)
            ornek_isik=64,      # u227: gunun saati / yagmur yamalarinin ornek sayisi (7 + taban; her biri resmin ~yarisi)
            fstop=2.0, odak=6.6,
            katman_kazanc=1.6,
            bulanik_yaricap=0.016, bulanik_parlaklik=0.62)

# Kamera (kurulum_sahne.py ile ayni duzen): (KAM_X, KAM_Y, KAM_Z); TW: yatay tanjant genisligi; A_UST: ust kenarin egimi.
# u225: kamera KAM_YAW derece saga donuk (resimde bu sahnede yeniden tanimli): solda arka duvarin sol kismi, ortada kepenk
# (logo ve menu), sagda kurulum ekranindaki duvar (sag yan duvar; tabela, masa, bisiklet okunur).
KAM_X, KAM_Y, KAM_Z = -1.5, -7.0, 1.5
KAM_YAW = 22.0
TW, A_UST = 1.25, 0.22
TH = TW * 9.0 / 16.0

# Oda (kurulum ve odul duvariyla ayni plan): sag yan duvar (x = ODA_X1) kurulum ekranindaki arka duvar, sol yan duvar
# (x = ODA_X0) odul duvari (9.2 m karsida; bu kadrajda gorunmez), arka duvar (y = 0) kurulumun kapili sol duvari: kepenk.
# Kameranin arkasindaki duvar (y = ODA_Y_ON) kurulumun sag duvari.
ODA_X0, ODA_X1 = -6.4, 2.8
ODA_Y_ON = -7.8
# Kurulum koordinati -> bu sahne: KUR_RZ derece donus (z), sonra KUR_D kayma (bkz. kurulum_noktasi)
KUR_RZ = -90.0
KUR_D = (ODA_X1, -3.6, 0.0)
# Kepenk: arka duvarda, kurulum duvarina yakin (kurulumdaki kapi gibi koseden ~0.6 m); alt kenari, tamburun alti
KAPI_X0, KAPI_X1 = 0.25, 2.20
KEPENK_ALT, KEPENK_UST = 0.90, 2.28
# Floresan armatur (arka duvarda, kepenk tamburunun ustunde; logonun ustune duser)
FL_X, FL_Y, FL_Z = 1.20, -0.075, 2.86
FL_BOY = 1.24
# Aksam gunesi: kepenk araligindan iceri, sola ve kameraya dogru (yukseklik / yon acisi, derece)
GUNES_YUK, GUNES_YON = 11.0, 32.0

FLORESAN = {}     # 'tup' nesnesi, 'isik' nesnesi, 'yanik' / 'sonuk' malzemesi
DIS_NESNE = []    # disaridaki golge dusurmeyen nesneler (karsi cephe, araba)


def ayar_oku():
    cp = os.path.join(OUT_DIR, "cfg.json")
    if os.path.exists(cp):
        with open(cp, encoding="utf-8") as fh:
            AYAR.update(json.load(fh))


def gunes_yonu(yuk=None, yon=None):
    """Gunes isinlarinin gittigi yon (birim vektor; disaridan iceri, asagi). Verilmezse GUNES_YUK / GUNES_YON (o anki varyant)."""
    y, a = math.radians(GUNES_YUK if yuk is None else yuk), math.radians(GUNES_YON if yon is None else yon)
    return Vector((-math.cos(y) * math.sin(a), -math.cos(y) * math.cos(a), -math.sin(y)))


def yerlestir(fn, *args, d=(0.0, 0.0, 0.0), rz=0.0, merkez=(0.0, 0.0, 0.0)):
    """fn'yi (kurulum_sahne.py'deki sabit yerli bir cizim) cagirir, cizdigi ustsuz nesneleri, koklerini ve isiklarini merkez
    cevresinde rz derece dondurup d kadar kaydirir (cocuklar kokleriyle gider). fn'nin ARMALAR'a ve YAZILAR'a yazdigi dunya
    noktalari (armalarin ve marka adi bolgelerinin merkezi, sag ve alt kenar ortasi) da ayni donusumle tasinir."""
    baskilar = [l for l in (globals().get('ARMALAR'), globals().get('YAZILAR')) if l is not None]
    n0, e0, l0 = len(OBJS), len(EKSTRA), len(ISIKLAR)
    b0 = [len(l) for l in baskilar]
    try:
        fn(*args)
    finally:
        kok_kapat()
    m = Vector(merkez)
    M_ = Matrix.Translation(m + Vector(d)) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Translation(-m)
    for o in list(OBJS[n0:]) + list(EKSTRA[e0:]) + list(ISIKLAR[l0:]):
        if o.parent is None:
            o.matrix_basis = M_ @ o.matrix_basis
    for l, i0 in zip(baskilar, b0):
        for a in l[i0:]:
            for k in ('merkez', 'sag', 'alt'):
                if k in a:
                    a[k] = tuple(M_ @ Vector(a[k]))


def resimde(x, y, z):
    """Dunya noktasi -> resim koordinati (u saga, v asagi, 0-1). kurulum_sahne.py'deki resimde'nin KAM_YAW kadar saga donuk
    kamerali hali (bu ad alaninda onun yerine gecer: resim_kutusu vb. de bunu kullanir)."""
    a = math.radians(KAM_YAW)
    dx, dy = x - KAM_X, y - KAM_Y
    t = max(1e-4, dx * math.sin(a) + dy * math.cos(a))
    s = dx * math.cos(a) - dy * math.sin(a)
    return (0.5 + s / (TW * t), (A_UST - (z - KAM_Z) / t) / TH)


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


def delikli_pano(renk='#9C7C58', adim=0.025, eksen='X'):
    """Delikli pano (sunta / mazonit): adim aralikli delik izgarasi, ton lekeleri, lif, kenar ve dip kiri (AO). eksen: panonun
    duvar boyunca uzandigi yerel eksen ('X': arka duvar, 'Y': yan duvar); delikler o eksen ve z'de."""
    def kur(nt, b, col):
        tc = _d(nt, "ShaderNodeTexCoord")
        ay = _d(nt, "ShaderNodeSeparateXYZ")
        _bag(nt, tc.outputs["Object"], ay.inputs[0])
        k = 1.0 / adim
        fx = _islem(nt, 'SUBTRACT', _islem(nt, 'FRACT', _islem(nt, 'MULTIPLY', ay.outputs[eksen], k)), 0.5)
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
    return _mat(('am_pano', renk, adim, eksen), "Am_delikli_pano", renk, 0.8, kur, yansima=0.3)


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
# Plan (kurulum ve odul duvariyla tutarli): kamera kurulumdaki sol kapinin onunden garajin DORDUNCU duvarina (kepenkli duvar)
# bakar. Bu kadrajda sol yan duvar kurulumun arka duvarinin ucu (celik raf, etiketli koliler, sigorta kutusu, yedek lastikler),
# sag yan duvar odul duvarinin ucu (dik elektrik borusu ve anahtar, supurge, ilk delikli panonun kenari ve sonuk floresani);
# ikisinde de ayni yesil yagli boya kusak. Arka duvar: solda bisiklet, beyaz tahta, takvim ve fis panosu; ortada sakin, daha
# los duvar (logo ve menu); sagda kepenk.
def leke_mat(renk='#15120F', R=0.4, guc=0.85):
    """Zemindeki yag lekesi: merkezden kenara sonen, gurultuyle yirtik kenarli, yari saydam ve parlak (duz ince bir kutuya)."""
    def kur(nt, b, col):
        tc = _d(nt, "ShaderNodeTexCoord")
        uz = _d(nt, "ShaderNodeVectorMath", operation='LENGTH')
        _bag(nt, tc.outputs["Object"], uz.inputs[0])
        n = _gurultu(nt, _koord(nt, (1.0, 1.0, 1.0)), 3.0 / max(0.05, R), 4.0, 0.62)
        d = _islem(nt, 'ADD', uz.outputs["Value"], _islem(nt, 'MULTIPLY', n, R * 0.7))
        al = _aralik(nt, d, R * 0.65, R * 1.05, guc, 0.0)
        _bsdf_bag(nt, b, al, ("Alpha",))
        # u223: parlak kaplama da yalniz lekede (alfa disinda kalan kaplama kare bir parlama birakiyordu)
        _bsdf_bag(nt, b, _islem(nt, 'MULTIPLY', al, 0.3), ("Coat Weight", "Clearcoat"))
    return _mat(('am_leke', renk, R, guc), "Am_leke", renk, 0.12, kur, kaplama=0.3)


def leke(x, y, R, rz=0.0, guc=0.85):
    # u223: kare ince kutu yerine yuvarlak, kenarsiz tek yuz (disk): kutunun yan yuzleri ve yumusak golgelemesi zeminde kare iz
    # birakiyordu. Disk yaricapi solmanin bittigi yerde (1.08 R).
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, cap_tris=False, segments=48, radius=1.08 * R)
    ob = finish(bm, "Am_leke", leke_mat('#15120F', R, guc), (x, y, 0.0006), (0, 0, rz), 0.0)
    try:
        for p_ in ob.data.polygons:
            p_.use_smooth = False
        ob.visible_shadow = False
    except Exception:
        pass
    return ob


def duvar_kusagi(x0, x1, y0, y1, eksen):
    """Yesil yagli boya kusak (yer yer soyulmus), ustunde koyu cizgi ve supurgelik. eksen 'x': arka duvar (y0..y1 kalinlik),
    'y': yan duvar (x0..x1 kalinlik)."""
    sup = ahsap('#1E1D1B', '#3A3835', 0.6, 'X' if eksen == 'x' else 'Y', 10.0, 0.05, 1.0)
    kusak, cizgi = siva('#55655F', 0.9, 1.0), siva('#34403C', 0.7, 0.6)
    if eksen == 'x':
        kutu(x0, x1, y0 - 0.004, y0, 0.0, 1.0, kusak, bevel=0.0)
        kutu(x0, x1, y0 - 0.006, y0, 1.0, 1.035, cizgi, bevel=0.0)
        kutu(x0, x1, y0 - 0.018, y0, 0.0, 0.092, sup, bevel=0.005, seg=3)
    else:
        s = 1.0 if x0 < 0 else -1.0                     # duvarin yuzunden odaya dogru
        xf = x1 if x0 < 0 else x0
        kutu(*sorted((xf, xf + s * 0.004)), y0, y1, 0.0, 1.0, kusak, bevel=0.0)
        kutu(*sorted((xf, xf + s * 0.006)), y0, y1, 1.0, 1.035, cizgi, bevel=0.0)
        kutu(*sorted((xf, xf + s * 0.018)), y0, y1, 0.0, 0.092, sup, bevel=0.005, seg=3)


def garaj_oda_ciz():
    """Beton zemin (derzli, yag lekeli), sivali duvarlar (yesil kusak, cizgi, supurgelik), tavan, kepenk acikligi olan arka duvar,
    iki yan duvar ve kameranin arkasindaki duvar, arka duvarda elektrik borusu ve kelepceler, buatlar, kepenk anahtari (sag yan
    duvar, kusagi, borusu ve esyalari kurulum_odasi_duvari'nda); esikte kaucuk paspas, yag lekeleri, yerde fisler."""
    bt, sv = beton(), siva()
    kutu(ODA_X0 - 0.3, ODA_X1 + 0.3, ODA_Y_ON - 0.3, 0.3, -0.25, 0.0, bt, bevel=0.0)
    derz = duz('#2E2B28', 0.95)
    for y in (-1.85, -4.3):
        kutu(ODA_X0, ODA_X1, y - 0.007, y + 0.007, -0.002, 0.0005, derz, bevel=0.0)
    for x in (-2.9, -0.4, 1.4):
        kutu(x - 0.007, x + 0.007, ODA_Y_ON, 0.0, -0.002, 0.0005, derz, bevel=0.0)
    # duvarlar: arka (kepenk acikligi), iki yan, tavan, kameranin arkasi
    kutu(ODA_X0 - 0.2, KAPI_X0, 0.0, 0.3, 0.0, 3.2, sv, bevel=0.0)
    kutu(KAPI_X1, ODA_X1 + 0.2, 0.0, 0.3, 0.0, 3.2, sv, bevel=0.0)
    kutu(KAPI_X0, KAPI_X1, 0.0, 0.3, 2.25, 3.2, sv, bevel=0.0)
    kutu(KAPI_X0 - 0.002, KAPI_X1 + 0.002, -0.001, 0.31, -0.012, 0.004, bt, bevel=0.003)               # esik
    kutu(ODA_X0 - 0.2, ODA_X0, ODA_Y_ON - 0.2, 0.3, 0.0, 3.2, sv, bevel=0.0)
    # sag duvarin govdesi, kusagi ve supurgeligi kurulum_odasi_duvari'nda (kurulumun kendi arka duvari)
    kutu(ODA_X0 - 0.2, ODA_X1 + 0.2, ODA_Y_ON - 0.2, 0.3, 3.0, 3.2, siva('#D6D0C4', 0.5), bevel=0.0)
    kutu(ODA_X0 - 0.2, ODA_X1 + 0.2, ODA_Y_ON - 0.2, ODA_Y_ON, 0.0, 3.2, sv, bevel=0.0)
    # yesil kusak, cizgi, supurgelik: arka duvar (kepengin iki yani), iki yan duvar (sagdaki kurulumun arka duvari)
    duvar_kusagi(ODA_X0, KAPI_X0 - 0.07, 0.0, 0.0, 'x')
    duvar_kusagi(ODA_X0 - 0.2, ODA_X0, ODA_Y_ON, 0.0, 'y')
    # arka duvarda elektrik borusu (kurulumdaki gibi z 2.52); kepengin solunda yukari kivrilip tamburun ustunden floresana gider
    gal = metal('#9A9DA1', 0.45)
    kel_m = metal('#6E7176', 0.4)
    xk = KAPI_X0 - 0.2
    boru((ODA_X0, -0.03, 2.52), (xk, -0.03, 2.52), 0.011, gal, segs=16)
    boru((xk, -0.03, 2.52), (xk, -0.03, 2.95), 0.011, gal, segs=16)
    boru((xk, -0.03, 2.95), (FL_X - FL_BOY * 0.33, -0.03, 2.95), 0.011, gal, segs=16)
    for x in (-5.6, -4.6, -3.6, -2.7, -1.8, -0.9, xk - 0.25):
        yol_boru([(x, -0.002, 2.495), (x, -0.036, 2.50), (x, -0.043, 2.52), (x, -0.036, 2.54), (x, -0.002, 2.545)], 0.006, gal, segs=6, yassi=0.35, ad="Kelepce")
        cyl(0.004, 0.003, kel_m, (x, -0.004, 2.553), axis='Y', bevel=0.0008, segs=8)
    boru((ODA_X0 + 0.03, -0.03, 2.52), (ODA_X0 + 0.03, ODA_Y_ON, 2.52), 0.011, gal, segs=16)
    # kepengin saginda (kurulum duvarina yakin) kepenk anahtari ve inen boru
    xa = KAPI_X1 + 0.26
    kutu(xa - 0.05, xa + 0.05, -0.05, 0.0, 2.47, 2.57, plastik('#D8D4CA', 0.5), bevel=0.006)
    boru((xa, -0.03, 2.47), (xa, -0.03, 1.48), 0.009, gal, segs=14)
    kutu(xa - 0.05, xa + 0.05, -0.035, 0.0, 1.37, 1.48, plastik('#E4E0D6', 0.45), bevel=0.006)
    kutu(xa - 0.015, xa + 0.015, -0.042, -0.03, 1.40, 1.45, plastik('#F4F1EA', 0.35), bevel=0.003)
    # zemin: yag lekeleri (scooter kepengin onunde duruyor), esikte kaucuk paspas, yere dusmus fisler
    leke(0.85, -1.05, 0.32, 0.4)
    leke(1.45, -1.45, 0.20, 1.2, 0.7)
    leke(0.55, -1.75, 0.12, 2.0, 0.6)
    leke(-1.6, -2.9, 0.22, 0.8, 0.45)
    kutu(KAPI_X0 + 0.12, KAPI_X1 - 0.12, -0.72, -0.12, 0.0, 0.011, kaucuk(), bevel=0.004)
    for i in range(9):
        kutu(KAPI_X0 + 0.16, KAPI_X1 - 0.16, -0.68 + i * 0.065, -0.66 + i * 0.065, 0.011, 0.016, kaucuk(), bevel=0.0015)
    for (x, y, rz, w, h) in ((-0.2, -1.65, 0.5, 0.075, 0.19), (-1.1, -3.1, -0.8, 0.08, 0.15), (1.0, -3.6, 1.9, 0.07, 0.2)):
        yaprak(w, h, yazili_kagit('#F7F4EC', '#4A4C55', 190.0, 'Y'), (x, y, 0.001), rz=rz, kivrik=0.006, tohum=int(abs(x) * 10) % 7)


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
        kutu(x - 0.022, x + 0.022, -0.0875, -0.084, 0.0, KEPENK_UST + 0.02, koyu, bevel=0.0)
        for z in (0.35, 1.15, 1.95):
            cyl(0.006, 0.004, metal('#6E7176', 0.4), (x + (0.04 if x > xm else -0.04), -0.088, z), axis='Y', bevel=0.001, segs=10)
    h = 0.072
    n = max(1, int(round((KEPENK_UST - KEPENK_ALT - 0.06) / h)))
    for i in range(n):
        zc = KEPENK_ALT + 0.06 + h * (i + 0.5)
        box((gen, 0.012, h - 0.008), sac, (xm, -0.045, zc), rot=(math.radians(4.0), 0, 0), bevel=0.004, seg=2)
        cyl(0.0065, gen, sac, (xm, -0.050, zc - h / 2.0), axis='X', bevel=0.0, segs=12)
    alu = metal('#A9ADB3', 0.35, 0.6)
    kutu(x0 - 0.03, x1 + 0.03, -0.068, -0.022, KEPENK_ALT, KEPENK_ALT + 0.062, alu, bevel=0.004)
    kutu(x0 - 0.03, x1 + 0.03, -0.060, -0.030, KEPENK_ALT - 0.014, KEPENK_ALT, kaucuk(), bevel=0.003)
    yol_boru([(xm - 0.09, -0.068, KEPENK_ALT + 0.03), (xm - 0.085, -0.10, KEPENK_ALT + 0.03), (xm + 0.085, -0.10, KEPENK_ALT + 0.03),
              (xm + 0.09, -0.068, KEPENK_ALT + 0.03)], 0.008, gal, segs=10, ad="Kepenk_tutamak")
    kay = kumas('#2A2B2E', 0.9, 520.0, 0.0)
    box((0.035, 0.003, 0.52), kay, (xm + 0.42, -0.072, KEPENK_ALT - 0.25), rot=(0.06, 0.03, 0), bevel=0.001)
    box((0.05, 0.006, 0.05), metal('#5A5C60', 0.45), (xm + 0.42, -0.074, KEPENK_ALT - 0.52), bevel=0.003)
    kutu(x1 - 0.20, x1 - 0.14, -0.09, -0.068, KEPENK_ALT + 0.01, KEPENK_ALT + 0.05, metal('#6E7176', 0.4), bevel=0.002)
    kutu(x0 - 0.15, x1 + 0.13, -0.42, -0.004, KEPENK_UST, KEPENK_UST + 0.40, sac_boya('#8A958F', 0.45, 0.35), bevel=0.012, seg=3)
    for x in (x0 - 0.155, x1 + 0.125):
        kutu(x, x + 0.01, -0.425, -0.004, KEPENK_UST - 0.005, KEPENK_UST + 0.405, sac_boya('#6E7A74', 0.45, 0.6), bevel=0.003)
    # kepengin ustune yapistirilmis eski bir uyari etiketi ve kepenk ustunde soluk bir sirket cikartmasi izi
    box((0.16, 0.002, 0.10), kagit('#E8D98A'), (xm - 0.45, -0.054, KEPENK_ALT + 0.45), rot=(math.radians(4.0), 0, 0.02), bevel=0.0)
    box((0.10, 0.0025, 0.012), duz('#B3261E', 0.6), (xm - 0.45, -0.056, KEPENK_ALT + 0.48), rot=(math.radians(4.0), 0, 0.02), bevel=0.0)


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
    for x in (KAPI_X0 + 0.4, KAPI_X1 - 0.35):                                  # babalar
        cyl(0.055, 0.78, metal('#2A2C30', 0.5, 0.5), (x, 1.9, 0.39), bevel=0.006, segs=24)
        sph(0.058, metal('#2A2C30', 0.5, 0.5), (x, 1.9, 0.78))
        cyl(0.057, 0.04, duz('#C9B14A', 0.4), (x, 1.9, 0.62), bevel=0.0, segs=24)
    cep = siva('#B98E6A', 0.8)
    golgesiz(kutu(-8.0, 12.0, 13.0, 13.4, -0.08, 8.0, cep, bevel=0.0))
    golgesiz(kutu(-8.0, 12.0, 12.97, 13.0, -0.08, 0.45, duz('#3A302A', 0.8), bevel=0.0))
    vitrin = M('#FFC98A', 0.3, 0.0, float(AYAR['vitrin']))
    DIS['vitrin'] = vitrin
    cer = duz('#1E1C1B', 0.5)
    for vx0, vx1 in ((-1.2, 1.6), (2.0, 5.3)):
        golgesiz(kutu(vx0, vx1, 12.98, 13.0, 0.45, 2.7, vitrin, bevel=0.0))
        golgesiz(kutu(vx0 - 0.06, vx1 + 0.06, 12.94, 12.985, 0.40, 0.47, cer, bevel=0.0))
        for xx in (vx0 - 0.03, (vx0 + vx1) / 2.0, vx1 + 0.03):
            golgesiz(kutu(xx - 0.03, xx + 0.03, 12.94, 12.985, 0.45, 2.7, cer, bevel=0.0))
    golgesiz(kutu(5.7, 6.8, 12.96, 13.0, 0.0, 2.3, duz('#2A2420', 0.6), bevel=0.0))
    gov = _mat(('am_araba',), "Am_araba", '#3B4A57', 0.28, None, kaplama=0.8)
    y, zy = 9.6, -0.14
    golgesiz(box((4.0, 1.72, 0.62), gov, (1.9, y, zy + 0.62), bevel=0.14, seg=4))
    golgesiz(box((2.2, 1.55, 0.52), duz('#151A20', 0.12), (1.7, y, zy + 1.15), bevel=0.16, seg=4))
    for x in (0.55, 3.25):
        golgesiz(cyl(0.31, 0.22, kaucuk(), (x, y - 0.78, zy + 0.31), axis='Y', bevel=0.03, segs=32))
        golgesiz(cyl(0.18, 0.02, metal('#B9BCC0', 0.3), (x, y - 0.89, zy + 0.31), axis='Y', bevel=0.004, segs=24))
    golgesiz(box((0.06, 0.18, 0.08), M('#C0281C', 0.3, 0.0, 2.0), (-0.08, y - 0.7, zy + 0.78), bevel=0.01))


# ------------------------------------------------------------------ arka duvar, sol: beyaz tahta, takvim, fis panosu
def cizgi(x0, z0, x1, z1, mat, y=-0.0205, kal=0.0045):
    """Duvara paralel duzlemde (y) ince serit: tahtadaki kalem cizgisi."""
    dx, dz = x1 - x0, z1 - z0
    L = max(1e-4, math.hypot(dx, dz))
    box((L, 0.0012, kal), mat, ((x0 + x1) / 2, y, (z0 + z1) / 2), rot=(0, -math.atan2(dz, dx), 0), bevel=0.0)


def tahta_ciz():
    """Beyaz tahta (aluminyum cerceve, kalem rafi ve iki kalem): mavi basliklar ve teslimat listesi (tikler, carpilar, kirmizi
    halka), sagda kirmizi kalemle cizilmis bir rota (duraklar nokta), miknatislarla tutturulmus iki not."""
    x0, x1, z0, z1 = -2.66, -1.92, 1.40, 1.98
    rnd = random.Random(21)
    kutu(x0, x1, -0.018, -0.004, z0, z1, plastik('#F1F2EE', 0.18, 0.3), bevel=0.002)
    al = metal('#B9BCC0', 0.3, 0.5)
    for (a0, a1, b0, b1) in ((x0 - 0.015, x1 + 0.015, z1, z1 + 0.015), (x0 - 0.015, x1 + 0.015, z0 - 0.015, z0), (x0 - 0.015, x0, z0, z1), (x1, x1 + 0.015, z0, z1)):
        kutu(a0, a1, -0.024, -0.002, b0, b1, al, bevel=0.003)
    kutu(x0 + 0.1, x1 - 0.1, -0.06, -0.002, z0 - 0.03, z0 - 0.012, al, bevel=0.003)                     # kalem rafi
    for i, r in enumerate(('#1F4FA0', '#B3261E')):
        cyl(0.007, 0.12, plastik(r, 0.35, 0.3), (x0 + 0.25 + i * 0.16, -0.04, z0 - 0.005), axis='X', bevel=0.002, segs=12)
    mavi, siyah, kirmizi = duz('#1F4FA0', 0.5), duz('#202226', 0.5), duz('#B3261E', 0.5)
    cizgi(x0 + 0.04, z1 - 0.05, x0 + 0.30, z1 - 0.05, mavi, kal=0.008)                                  # baslik
    cizgi(x0 + 0.04, z1 - 0.065, x0 + 0.34, z1 - 0.066, mavi, kal=0.0025)
    for i in range(7):
        z = z1 - 0.11 - i * 0.055
        L = rnd.uniform(0.16, 0.34)
        cizgi(x0 + 0.08, z, x0 + 0.08 + L, z + rnd.uniform(-0.004, 0.004), siyah if i % 3 else mavi)
        if i in (0, 1, 3, 4):                                                                      # tik
            cizgi(x0 + 0.035, z + 0.002, x0 + 0.045, z - 0.008, mavi, kal=0.004)
            cizgi(x0 + 0.045, z - 0.008, x0 + 0.064, z + 0.014, mavi, kal=0.004)
        elif i == 2:                                                                               # carpi
            cizgi(x0 + 0.035, z - 0.01, x0 + 0.058, z + 0.012, kirmizi, kal=0.004)
            cizgi(x0 + 0.035, z + 0.012, x0 + 0.058, z - 0.01, kirmizi, kal=0.004)
    torus(0.045, 0.002, kirmizi, (x0 + 0.23, -0.0205, z1 - 0.22), axis='Y', seg=32, rseg=6, rz=0.0008)     # halka
    yol = [(x1 - 0.30, -0.0205, z1 - 0.10), (x1 - 0.18, -0.0205, z1 - 0.16), (x1 - 0.24, -0.0205, z1 - 0.26), (x1 - 0.10, -0.0205, z1 - 0.33),
           (x1 - 0.16, -0.0205, z1 - 0.44)]
    for p, q in zip(yol, yol[1:]):
        cizgi(p[0], p[2], q[0], q[2], kirmizi, kal=0.0035)
    for p in yol:
        cyl(0.009, 0.002, kirmizi, p, axis='Y', bevel=0.0, segs=14)
    for (x, z, w, h, r, m) in ((x1 - 0.14, z0 + 0.12, 0.10, 0.13, -0.08, '#F5E27A'), (x0 + 0.47, z0 + 0.09, 0.12, 0.09, 0.06, '#BFE0C2')):
        yaprak(w, h, kagit(m), (x, -0.021, z), rz=r, kivrik=0.004, tohum=3, yatay=False)
        cyl(0.011, 0.008, plastik('#C8331F' if m == '#F5E27A' else '#2F5E8C', 0.3, 0.4), (x, -0.027, z + h / 2 - 0.015), axis='Y', bevel=0.002, segs=16)


# Duvar takvimi (u-detay): sayfa render'da BOS cizilir; ay / yil, gun adlari (dile gore), gun izgarasi, gecmis gunlerin cizigi,
# bugunun halkasi ve ayin ust resmi ARAYUZDE cizilir (gercek tarih; UiAnaMenuTakvim.cs; Kayitlar sahnesindeki takvimle ayni
# mantik). Sayfanin koseleri ve bolgeleri garaj_yerlesim.json > takvim'e yazilir (takvim_veri). Olculer takvim_ciz'in KENDI
# koordinatinda (ana() cizimi ARKA_SOL_KAYMA kadar saga tasir). Eski takvim 0.34 x 0.50 m idi: rakamlar okunsun diye 0.40 x 0.56.
ARKA_SOL_KAYMA = 1.19      # beyaz tahta, takvim ve fis panosu u219'daki yerlerinden bu kadar saga (x) tasinir
TAKVIM = dict(x0=-1.87, x1=-1.47, z0=1.40, z1=1.96)
TAKVIM_Y = -0.017          # sayfanin on yuzu (duvar y = 0; oda -y)
TAKVIM_KENAR = 0.012       # sayfanin kenar boslugu
TAKVIM_GORSEL = 0.200      # ust resmin boyu (eni sayfa eni - 2 kenar = 0.376 m: oran 1.88; Resources/UI/Takvim/ay_NN.png 376 x 200)
TAKVIM_BASLIK = 0.050      # resmin altindaki ay / yil satiri
TAKVIM_KAGIT = '#FBF8EF'


def takvim_bolgeleri():
    """Sayfanin icindeki bolgeler, sayfaya gore 0-1 (x soldan, y USTTEN; arayuzun yerel kutusu): gorsel (ayin resmi), baslik
    (ay / yil), izgara (gun adlari satiri + hafta satirlari)."""
    T = TAKVIM
    w, h = T['x1'] - T['x0'], T['z1'] - T['z0']
    kx = TAKVIM_KENAR / w
    y0 = TAKVIM_KENAR / h
    y1 = (TAKVIM_KENAR + TAKVIM_GORSEL) / h
    y2 = y1 + 0.006 / h
    y3 = y2 + TAKVIM_BASLIK / h
    y4 = y3 + 0.006 / h
    y5 = 1.0 - 0.016 / h
    return {"gorsel": (kx, y0, 1.0 - kx, y1), "baslik": (kx, y2, 1.0 - kx, y3), "izgara": (kx * 1.4, y4, 1.0 - kx * 1.4, y5)}


def takvim_ciz():
    """Civide asili duvar takvimi: spiral telli; ustte ayin resminin yeri (render'da soluk, duz bir baski: arayuz ustune o ayin
    resmini koyar; resim dosyasi yoksa bu gorunur), altinda BOS kagit (arayuz yazar). Arkasina sikistirilmis iki fatura (biri
    kirmizi damgali) kenarlarindan tasar (tahtanin ve fis panosunun cercevesine girmeyecek kadar)."""
    T = TAKVIM
    x0, x1, z0, z1 = T['x0'], T['x1'], T['z0'], T['z1']
    xm = (x0 + x1) / 2
    cyl(0.003, 0.04, metal('#8E9196', 0.35), (xm, -0.02, z1 + 0.03), axis='Y', bevel=0.0, segs=8)
    # cividen spiral tele inen ince aski teli
    for sx in (-1, 1):
        boru((xm, -0.0195, z1 + 0.03), (xm + sx * 0.05, -0.0195, z1 + 0.006), 0.0008, metal('#6E7176', 0.4), segs=5)
    yaprak(0.20, 0.27, yazili_kagit('#F7F4EC', '#3A3C46', 120.0, 'Z'), (x0 + 0.09, -0.012, z0 + 0.15), rz=0.09, kivrik=0.004, tohum=5, yatay=False)
    yaprak(0.20, 0.27, yazili_kagit('#F2EDE0', '#3A3C46', 150.0, 'Z'), (x1 - 0.10, -0.013, z0 + 0.12), rz=-0.12, kivrik=0.004, tohum=6, yatay=False)
    box((0.045, 0.002, 0.02), duz('#B3261E', 0.6), (x1 - 0.012, -0.0145, z0 + 0.075), rot=(0, -0.3, 0), bevel=0.0)
    kutu(x0, x1, TAKVIM_Y, -0.015, z0, z1, kagit(TAKVIM_KAGIT), bevel=0.0)
    # alttaki sayfalar (kalinlik hissi): alt kenarda bir iki mm tasan iki yaprak
    kutu(x0 + 0.001, x1 - 0.001, -0.0155, -0.0148, z0 - 0.003, z0 + 0.02, kagit('#EFEADC'), bevel=0.0)
    kutu(x0 + 0.002, x1 - 0.0015, -0.0150, -0.0144, z0 - 0.0055, z0 + 0.02, kagit('#E9E3D4'), bevel=0.0)
    # ust resmin yeri: soluk mavi-gri baski + ufuk seridi (yedek; arayuz ustune ayin resmini koyar)
    k = TAKVIM_KENAR
    foto = _mat(('am_takvim_foto',), "Am_takvim_foto", '#7C96AC', 0.6, None)
    kutu(x0 + k, x1 - k, TAKVIM_Y - 0.0004, TAKVIM_Y, z1 - k - TAKVIM_GORSEL, z1 - k, foto, bevel=0.0)
    kutu(x0 + k, x1 - k, TAKVIM_Y - 0.0006, TAKVIM_Y - 0.0002, z1 - k - TAKVIM_GORSEL, z1 - k - TAKVIM_GORSEL * 0.72, duz('#B9A47A', 0.6), bevel=0.0)
    # spiral tel: ust kenar boyunca halkalar (sayfanin onunden arkasina dolanir)
    tel = metal('#4A4F55', 0.4)
    n = 16
    for i in range(n):
        x = x0 + 0.02 + (x1 - x0 - 0.04) * i / float(n - 1)
        torus(0.0052, 0.0009, tel, (x, -0.016, z1 - 0.002), axis='X', seg=14, rseg=5)


def takvim_veri(sahne):
    """Takvim sayfasinin (on yuzu) resimdeki koseleri: a sol ust, b sag ust, c sag alt, d sol alt (0-1; x genislige, y
    yukseklige gore); oran: sayfanin eni / boyu (metre). gorsel / baslik / izgara: sayfanin icindeki bolgeler (sayfaya gore
    0-1; y ustten). r, g, b: kagidin isigi (sayfanin bos kisminin medyani / kagidin rengi): garaj los oldugu icin arayuz
    yazilari ve resmi bununla carpar (saat ibrelerindeki gibi)."""
    T = TAKVIM
    d = ARKA_SOL_KAYMA
    kos = [(T['x0'] + d, TAKVIM_Y, T['z1']), (T['x1'] + d, TAKVIM_Y, T['z1']), (T['x1'] + d, TAKVIM_Y, T['z0']), (T['x0'] + d, TAKVIM_Y, T['z0'])]
    uv = [resimde(*p) for p in kos]
    bol = takvim_bolgeleri()
    isik = [1.0, 1.0, 1.0]
    if sahne is not None:
        try:
            import numpy as np
            h, w = sahne.shape[0], sahne.shape[1]
            iz = bol["izgara"]
            # izgara bolgesinin ortasi (render'da bos kagit): sayfanin icinde %50 en, %50 boy
            def nokta(s, t):
                ust = (uv[0][0] + (uv[1][0] - uv[0][0]) * s, uv[0][1] + (uv[1][1] - uv[0][1]) * s)
                alt = (uv[3][0] + (uv[2][0] - uv[3][0]) * s, uv[3][1] + (uv[2][1] - uv[3][1]) * s)
                return (ust[0] + (alt[0] - ust[0]) * t, ust[1] + (alt[1] - ust[1]) * t)
            sm, tm = (iz[0] + iz[2]) / 2.0, (iz[1] + iz[3]) / 2.0
            p0, p1 = nokta(sm - (iz[2] - iz[0]) * 0.25, tm - (iz[3] - iz[1]) * 0.25), nokta(sm + (iz[2] - iz[0]) * 0.25, tm + (iz[3] - iz[1]) * 0.25)
            xa, xb = sorted((int(p0[0] * w), int(p1[0] * w)))
            ya, yb = sorted((int(p0[1] * h), int(p1[1] * h)))
            parca = sahne[max(0, h - 1 - yb):max(1, h - ya), max(0, xa):max(1, xb + 1), :3]     # _oku: satirlar alttan yukari
            if parca.size:
                kg = (0.984, 0.973, 0.937)     # TAKVIM_KAGIT '#FBF8EF' (goruntu degeri; saat_veri'deki kadran gibi)
                isik = [round(float(max(0.05, min(1.0, np.median(parca[:, :, i]) / kg[i]))), 4) for i in range(3)]
        except Exception:
            log("HATA takvim isigi\n" + traceback.format_exc())
    v = {}
    for ad, (u_, v_) in zip("abcd", uv):
        v[ad + "x"], v[ad + "y"] = round(u_, 5), round(v_, 5)
    v["oran"] = round((T['x1'] - T['x0']) / max(1e-4, T['z1'] - T['z0']), 4)
    for ad in ("gorsel", "baslik", "izgara"):
        v[ad] = _alan(bol[ad])
    v["r"], v["g"], v["b"] = isik
    return v


def fis_panosu_ciz():
    """Kucuk mantar pano (kurulumdakinin aynisi cerceve): raptiyeli uzun kasa fisleri, teslimat fisleri, yapiskan notlar, bir kartvizit."""
    x0, x1, z0, z1 = -1.42, -0.98, 1.38, 1.86
    kutu(x0, x1, -0.022, -0.004, z0, z1, mantar(), bevel=0.0)
    k = 0.026
    cy_ = ahsap('#5A3A1E', '#9A6A3A', 0.55, 'X', 14.0, 0.12, 0.7)
    cd_ = ahsap('#5A3A1E', '#9A6A3A', 0.55, 'Z', 14.0, 0.12, 0.7)
    kutu(x0 - k, x1 + k, -0.034, -0.004, z1, z1 + k, cy_, bevel=0.005, seg=3)
    kutu(x0 - k, x1 + k, -0.034, -0.004, z0 - k, z0, cy_, bevel=0.005, seg=3)
    kutu(x0 - k, x0, -0.034, -0.004, z0, z1, cd_, bevel=0.005, seg=3)
    kutu(x1, x1 + k, -0.034, -0.004, z0, z1, cd_, bevel=0.005, seg=3)
    fisler = ((-1.36, 1.70, 0.055, 0.22, yazili_kagit('#F7F4EC', '#4A4C55', 260.0), 0.05, 'red'),
              (-1.28, 1.66, 0.055, 0.26, yazili_kagit('#F4F1E8', '#3A3C46', 260.0), -0.03, 'blue'),
              (-1.19, 1.74, 0.09, 0.09, kagit('#F5E27A'), 0.08, 'gold'),
              (-1.09, 1.68, 0.10, 0.14, yazili_kagit('#F4EFE3', '#2E3140', 150.0), -0.06, 'green'),
              (-1.17, 1.50, 0.11, 0.08, kagit('#F2A9B8'), -0.1, 'red'),
              (-1.33, 1.46, 0.085, 0.05, kagit('#E9E4D8'), 0.02, 'blue'),
              (-1.06, 1.47, 0.06, 0.12, yazili_kagit('#F7F4EC', '#4A4C55', 260.0), 0.12, 'gold'))
    for i, (x, z, w, h, mt, aci, renk) in enumerate(fisler):
        y = -0.0235 - i * 0.0004
        yaprak(w, h, mt, (x, y, z), rz=aci, kivrik=0.006, tohum=i + 1, yatay=False)
        igne(x, y - 0.0012, z + h / 2 - 0.012, renk)


# ------------------------------------------------------------------ arka duvarin sol kismi: raf (sol yan duvar icin kurulur, dondurulur)
def yan_raf_ciz():
    """Sol yan duvarda kurulumdakiyle ayni celik raf (delikli dikmeler, tahta tablalar, capraz gergi): etiketli koliler, plastik
    kasa, boya kutusu; ortada cay kosesi (elektrikli caydanlik, iki kupa, kahve kavanozu, seker kutusu); ust tablaya
    kiskacli calisma lambasi (sicak isik havuzu). Raf odaya donuk: koli etiketleri kameraya bakar."""
    rnd = random.Random(11)
    dm, tahta = metal('#4A4F55', 0.5, 1.0), ahsap('#6A5136', '#A88660', 0.7, 'Y', 8.0, 0.0, 0.9)
    xa, xb = ODA_X0 + 0.04, ODA_X0 + 0.50
    ya, yb = -0.72, -2.55
    for x in (xa, xb):
        for y in (ya, yb):
            kutu(x - 0.02, x + 0.02, y - 0.02, y + 0.02, 0.0, 2.25, dm, bevel=0.003)
            for k in range(28):
                box((0.002, 0.012, 0.03), duz('#0E0F10', 0.9), (x + 0.0205, y, 0.10 + k * 0.075), bevel=0.0)
    boru((xa, ya, 0.3), (xa, yb, 2.05), 0.006, dm, segs=8)
    boru((xa, ya, 2.05), (xa, yb, 0.3), 0.006, dm, segs=8)
    renkler = ('#B48A58', '#A87E50', '#C09A68', '#9C7446', '#BE9460')
    kat = (0.20, 0.84, 1.48, 2.12)
    for z in kat:
        kutu(xa - 0.02, xb + 0.02, yb - 0.02, ya + 0.02, z - 0.03, z, tahta, bevel=0.004)
        kutu(xb + 0.018, xb + 0.024, yb - 0.022, ya + 0.022, z - 0.045, z + 0.004, dm, bevel=0.0015)
    # koliler: alt, ikinci ve en ust tabla (cay kosesi ucuncude)
    for z in (kat[0], kat[1], kat[3]):
        y = ya - 0.08
        while y > yb + 0.25:
            w, h, d = rnd.uniform(0.24, 0.46), rnd.uniform(0.16, 0.36 if z < 2.0 else 0.26), rnd.uniform(0.26, 0.40)
            if y - w < yb + 0.04:
                break
            koli((xa + xb) / 2 + rnd.uniform(-0.03, 0.02), y - w / 2, z, w, d, h, rnd.choice(renkler), math.pi / 2 + rnd.uniform(-0.08, 0.08),
                 rnd.random() < 0.85, rnd.choice(('#C9B58C', '#C9B58C', '#8A6A3C')), rnd.random() < 0.3)
            if h < 0.24 and w > 0.3 and rnd.random() < 0.6:
                koli((xa + xb) / 2, y - w / 2 + rnd.uniform(-0.04, 0.04), z + h + 0.004, w * 0.6, d * 0.7, 0.12, rnd.choice(renkler),
                     math.pi / 2 + rnd.uniform(-0.3, 0.3), True)
            y -= w + rnd.uniform(0.03, 0.08)
    # cay kosesi (ucuncu tabla)
    z = kat[2]
    lathe([(0.0, 0.0), (0.075, 0.0), (0.082, 0.02), (0.080, 0.16), (0.070, 0.20), (0.035, 0.215), (0.0, 0.215)], metal('#C9CCD0', 0.22, 0.4),
          (xa + 0.22, ya - 0.22, z), sub=1, segs=32)
    lathe([(0.0, 0.0), (0.09, 0.0), (0.09, 0.012), (0.0, 0.012)], plastik('#1C1D21', 0.4), (xa + 0.22, ya - 0.22, z), sub=0, segs=32)
    yol_boru(egri([(xa + 0.22, ya - 0.30, z + 0.05), (xa + 0.22, ya - 0.36, z + 0.12), (xa + 0.22, ya - 0.33, z + 0.21), (xa + 0.22, ya - 0.27, z + 0.215)], 8),
             0.012, plastik('#1C1D21', 0.4), segs=10, ad="Caydanlik_sap")
    boru((xa + 0.22, ya - 0.145, z + 0.13), (xa + 0.24, ya - 0.10, z + 0.17), 0.012, metal('#C9CCD0', 0.22, 0.4), segs=12, r2=0.007)
    for i, (r, dy) in enumerate((('#E8E2D6', -0.42), ('#2F5E8C', -0.53))):
        lathe([(0.0, 0.0), (0.038, 0.0), (0.041, 0.09), (0.036, 0.09), (0.034, 0.008), (0.0, 0.008)], plastik(r, 0.25, 0.6), (xa + 0.20, ya + dy, z), sub=1, segs=28)
        torus(0.024, 0.006, plastik(r, 0.25, 0.6), (xa + 0.24, ya + dy, z + 0.048), axis='Y', seg=20, rseg=8)
        cyl(0.034, 0.003, duz('#2A160A', 0.2), (xa + 0.20, ya + dy, z + 0.075), bevel=0.0, segs=24)
    cyl(0.045, 0.14, cam('#C8A880', 0.1), (xa + 0.18, ya - 0.68, z + 0.07), bevel=0.004, segs=28)
    cyl(0.04, 0.10, duz('#3A2414', 0.8), (xa + 0.18, ya - 0.68, z + 0.05), bevel=0.0, segs=24)
    cyl(0.048, 0.025, plastik('#B3261E', 0.4), (xa + 0.18, ya - 0.68, z + 0.152), bevel=0.004, segs=28)
    kutu(xa + 0.08, xa + 0.22, ya - 0.92, ya - 0.80, z, z + 0.18, plastik('#E9E2CF', 0.6), bevel=0.006)
    kutu(xa + 0.079, xa + 0.221, ya - 0.921, ya - 0.799, z + 0.07, z + 0.12, duz('#2F5E8C', 0.6), bevel=0.0)
    koli((xa + xb) / 2, ya - 1.35, z, 0.42, 0.34, 0.26, '#A87E50', math.pi / 2 + 0.05, True, '#C9B58C', True)
    # alt tablaya plastik kasa ve boya kutusu
    kasa = plastik('#2F5E8C', 0.5)
    yk = yb + 0.08
    kutu(xa + 0.05, xb - 0.05, yk, yk + 0.38, kat[0], kat[0] + 0.02, kasa, bevel=0.004)
    for (a0, a1, b0, b1) in ((xa + 0.05, xb - 0.05, yk, yk + 0.015), (xa + 0.05, xb - 0.05, yk + 0.365, yk + 0.38), (xa + 0.05, xa + 0.065, yk, yk + 0.38),
                             (xb - 0.065, xb - 0.05, yk, yk + 0.38)):
        kutu(a0, a1, b0, b1, kat[0] + 0.02, kat[0] + 0.24, kasa, bevel=0.004)
    # kiskacli calisma lambasi: en ust tablanin on kenarinda, asagi ve odaya donuk
    em = emaye('#2E4A40')
    ky = ya - 0.95
    kutu(xb + 0.01, xb + 0.05, ky - 0.03, ky + 0.03, kat[3] - 0.07, kat[3] + 0.01, metal('#3A3D42', 0.4), bevel=0.004)
    boru((xb + 0.03, ky, kat[3] + 0.01), (xb + 0.12, ky, kat[3] + 0.18), 0.007, metal('#3A3D42', 0.4), segs=10)
    lp = Vector((xb + 0.20, ky, kat[3] + 0.16))
    hd = (Vector((xb + 0.75, ky - 0.25, 0.0)) - lp).normalized()
    kok_ac("Am_calisma_lambasi", tuple(lp), hd.to_track_quat('-Z', 'Y').to_euler())
    lathe([(0.0, 0.0), (0.03, 0.0), (0.075, -0.09), (0.078, -0.095), (0.0, -0.02)], em, (0, 0, 0.0), sub=1, segs=28)
    sph(0.014, isikli('#FFD79A', 60.0), (0, 0, -0.04))
    kok_kapat()
    isik('SPOT', "Am_calisma_lambasi", tuple(lp + hd * 0.05), tuple(lp + hd), float(AYAR['masa_lambasi']), (1.0, 0.78, 0.52),
         spot_size=math.radians(80), spot_blend=0.6, shadow_soft_size=0.03)
    yol_boru(egri([tuple(lp), (xb + 0.10, ky + 0.05, kat[3] + 0.05), (xb + 0.02, ky + 0.2, kat[3] - 0.2), (xa + 0.05, ky + 0.3, kat[2] + 0.3)], 8),
             0.003, plastik('#141416', 0.5), segs=6, ad="Kablo")


def arka_sol_ciz():
    """Arka duvarin sol kismi (beyaz tahtanin cevresi): tahtanin ustunde sigorta kutusu (sac, kapakli, uyari etiketli, borulara
    bagli), takvimin altinda civide asili iki yedek dis lastik, dipte priz; prizden yere inen uzatma kablosu, coklu priz, sarj
    aleti ve sarjdaki scooter akusu (yesil isiklar)."""
    sac = sac_boya('#A9ABA6', 0.4, 0.3)
    x0, x1 = -1.30, -0.96
    kutu(x0, x1, -0.11, 0.0, 2.06, 2.46, sac, bevel=0.008)
    kutu(x0 + 0.01, x1 - 0.01, -0.118, -0.11, 2.07, 2.45, sac_boya('#B6B8B2', 0.4, 0.35), bevel=0.003)
    kutu(x0 + 0.10, x1 - 0.10, -0.121, -0.118, 2.32, 2.40, cam('#9AA3A8', 0.08), bevel=0.0)
    box((0.07, 0.002, 0.06), duz('#E2B21E', 0.5), (x1 - 0.08, -0.1195, 2.16), bevel=0.0)
    box((0.03, 0.002, 0.025), duz('#1A1A1A', 0.5), (x1 - 0.08, -0.1205, 2.16), bevel=0.0)
    cyl(0.01, 0.02, plastik('#1A1A1C', 0.5), (x0 + 0.04, -0.128, 2.26), axis='Y', bevel=0.002, segs=12)
    gal = metal('#9A9DA1', 0.45)
    for dx in (0.07, 0.17, 0.27):
        boru((x0 + dx, -0.05, 2.46), (x0 + dx, -0.05, 2.52), 0.009, gal, segs=12)
    # yedek lastikler (takvimin altinda, civide)
    xl = -0.55
    boru((xl, 0.0, 1.36), (xl, -0.08, 1.37), 0.005, metal('#6E7176', 0.42), segs=8)
    for i, r in enumerate((0.31, 0.30)):
        torus(r, 0.022, kaucuk(), (xl + 0.02 * i, -0.035 - 0.04 * i, 1.36 - r - 0.01), axis='Y', seg=64, rseg=12)
    # priz, uzatma kablosu, coklu priz, sarj aleti, aku
    kutu(-1.40, -1.31, -0.016, 0.0, 0.29, 0.38, plastik('#E4E0D6', 0.45), bevel=0.005)
    kablo = plastik('#E8E4DA', 0.5)
    yol_boru(egri([(-1.355, -0.03, 0.335), (-1.38, -0.08, 0.2), (-1.40, -0.14, 0.01), (-1.38, -0.6, 0.007),
                   (-1.25, -0.95, 0.007), (-1.05, -1.05, 0.007)], 14), 0.0045, kablo, segs=7, ad="Uzatma")
    kok_ac("Am_coklu_priz", (-0.90, -1.10, 0.0), (0, 0, -0.25))
    box((0.32, 0.065, 0.042), plastik('#ECE8DE', 0.4), (0, 0, 0.021), bevel=0.01)
    for k in range(4):
        cyl(0.018, 0.004, plastik('#D8D4CA', 0.4), (-0.11 + k * 0.07, 0, 0.043), bevel=0.001, segs=20)
    box((0.022, 0.03, 0.012), M('#E0301E', 0.3, 0.0, 1.5), (0.145, 0, 0.046), bevel=0.003)
    kok_kapat()
    siyah = plastik('#141416', 0.5)
    yol_boru(egri([(-0.86, -1.13, 0.05), (-0.78, -1.25, 0.007), (-0.70, -1.40, 0.007)], 8), 0.003, siyah, segs=6, ad="Kablo")
    kok_ac("Am_sarj", (-0.68, -1.46, 0.0), (0, 0, 0.5))
    box((0.15, 0.075, 0.042), plastik('#1C1D21', 0.4), (0, 0, 0.021), bevel=0.008)
    sph(0.004, M('#3CFF6A', 0.3, 0.0, 12.0), (0.05, -0.039, 0.03))
    kok_kapat()
    yol_boru(egri([(-0.74, -1.50, 0.02), (-0.95, -1.55, 0.007), (-1.10, -1.48, 0.05)], 8), 0.003, siyah, segs=6, ad="Kablo")
    kok_ac("Am_aku", (-1.22, -1.42, 0.0), (0, 0, -0.35))
    box((0.30, 0.17, 0.22), plastik('#2A2C30', 0.45, 0.2), (0, 0, 0.11), bevel=0.012)
    box((0.302, 0.172, 0.03), plastik('#4A4D52', 0.45), (0, 0, 0.17), bevel=0.004)
    yol_boru(egri([(-0.09, 0, 0.22), (-0.07, 0, 0.27), (0.07, 0, 0.27), (0.09, 0, 0.22)], 8), 0.009, plastik('#1C1D21', 0.4), segs=10, ad="Aku_sap")
    box((0.09, 0.002, 0.04), duz('#E2B21E', 0.5), (0.05, -0.086, 0.09), bevel=0.0)
    for k in range(4):
        box((0.012, 0.003, 0.008), M('#3CFF6A' if k < 3 else '#2A3A2A', 0.3, 0.0, 10.0 if k < 3 else 0.0), (-0.09 + k * 0.018, -0.086, 0.16), bevel=0.0)
    kok_kapat()


# ------------------------------------------------------------------ sag yan duvar: kurulum ekranindaki duvarin AYNISI
# Kurulum ekranindaki arka duvar (tabela, masa, mantar pano, harita, saat, aski, bisiklet, canta, raf, ampul) bu sahnede sag yan
# duvardir (kepengin hemen yaninda). kurulum_sahne.py'nin cizim fonksiyonlari KENDI koordinatlariyla cagrilir ve cizdikleri her
# sey tek bir kati donusumle (KUR_RZ derece donus + KUR_D kayma) buraya tasinir: kurulum duvari y = 0 -> x = ODA_X1, kurulumun
# sol duvari (kapili) x = -3.6 -> bu sahnenin arka duvari y = 0. Boylece dizilis, aralar ve yonler kurulumdakiyle birebir ayni.
def kurulum_noktasi(p):
    """Kurulum sahnesindeki dunya noktasi -> bu sahne (yerlestir ile ayni kati donusum)."""
    a = math.radians(KUR_RZ)
    c, s = math.cos(a), math.sin(a)
    return (c * p[0] - s * p[1] + KUR_D[0], s * p[0] + c * p[1] + KUR_D[1], p[2] + KUR_D[2])


def kurulum_ciz(fn):
    yerlestir(fn, d=KUR_D, rz=KUR_RZ)


# Bisiklet (BU SAHNENIN dunya koordinatinda; kurulumun duvar dibindeki yerinde DEGIL). Ilk yerinde (kurulum duvarinin kosesi)
# kamera bisiklete neredeyse boyuna (uctan) bakiyordu ve bisiklet masanin onunde karanlikta kaliyordu: dag bisikleti oldugu
# anlasilmiyordu. Simdi garajin sol-orta zemininde, beyaz tahtanin onunde, kameraya YANDAN (profil) durur: ekseni kameranin
# bakis yonune dik (yon = -KAM_YAW), zincir tarafi kamerada, on teker sagda. Resimde x ~80..615, y ~495..810 (ekranin sol ucte
# biri; menu sutunu ortada, x ~750'den baslar); tahta ve takvim ustte acikta kalir, gidon duvardaki yedek lastiklerin solunda biter. Yan sehpasiyla
# ayakta: sehpa tarafina (kameradan oteye) GARAJ_BIS_YATIS kadar yatik. Arkasindaki aku / sarj aleti (y ~ -1.45) yerinde;
# isiklari (arayuz parlatir) kadronun altindaki bosluktan ve on tekerin telleri arasindan gorunur.
GARAJ_BIS_YER = (-1.969, -1.526, 0.0)      # arka tekerin yere degdigi nokta
GARAJ_BIS_YON = -KAM_YAW                   # derece: bisikletin ekseni resim duzlemine paralel (tam profil)


# ------------------------------------------------------------------ u-detay: dag bisikleti (yalniz bu sahnede)
# Kurulumun sehir bisikletinin (bisiklet_ciz) yerine: on amortisorlu (hardtail) dag bisikleti. Referans yapi: egimli ust boru,
# kalin alt boru, neon turuncu aluminyum kadro ve ustunde siyah grafik seritler (MARKA YAZISI YOK), siyah govdeli / gumus ust
# borulu amortisorlu catal, mekanik disk frenler (rotor + kaliper), 27.5" disli arazi lastikleri, siyah jant ve 32 siyah tel,
# siyah sele ve sele borusu, duz gidon, vites ve fren kollari, uclu aynakol, 7'li arka disli, arka aktarici (iki makarali kafes;
# zincir S biciminde makaralardan gecer), on aktarici, duz pedallar, on tekerde turuncu tel reflektoru, yan sehpa (acik).
# RENK SABIT: kadro her zaman neon turuncu (MTB_RENK); sirket rengi katmanlarina (ANA / IKINCIL) GIRMEZ.
# Yerel eksenler kurulumdaki bisikletle ayni: x ileri (arka teker merkezi x = 0), y sola (zincir -y'de), z yukari; teker yerde.
# Durus (bkz. yukarida GARAJ_BIS_YER / GARAJ_BIS_YON): yan sehpada, sehpa tarafina 8 derece yatik, direksiyon hafifce kameraya
# kirik (on tekerin yuzu ve diski gorunsun). Sayisal denetim (Blender'siz, ayni donusumlerle): iki lastigin en alt noktasi
# z ~0, sehpanin ayagi z ~0.
MTB_RENK = '#FF4D1A'
MTB_R = 0.345              # lastigin dis yaricapi (27.5 x 2.1)
MTB_WB = 1.04              # dingil arasi
GARAJ_BIS_YATIS = -8.0     # derece (eksi: ustu yerel +y'ye, yani sehpa tarafina / kameradan oteye)
GARAJ_BIS_YUNUS = 0.0      # derece (eksi: on kalkar)
GARAJ_BIS_DIREKSIYON = -8.0


def mtb_boya():
    """Neon turuncu parlak kadro boyasi (vernikli): cok hafif toz ve oyuklarda kir; renk sabit."""
    def kur(nt, b, col):
        v = _koord(nt, (1.0, 1.0, 1.0))
        toz = _aralik(nt, _gurultu(nt, v, 16.0, 5.0, 0.65), 0.55, 0.85, 0.0, 0.30)
        _bag(nt, _karistir(nt, toz, col, _ton(col, 0.55)), b.inputs["Base Color"])
        _bag(nt, _aralik(nt, toz, 0.0, 0.30, 0.20, 0.5), b.inputs["Roughness"])
    return _mat(('am_mtb_boya',), "Am_mtb_boya", MTB_RENK, 0.22, kur, kaplama=0.7)


def _yol_ornekle(pts, adim):
    """Kapali cokgen yol (2B noktalar) boyunca esit aralikli (adim) noktalar."""
    n = len(pts)
    uz = [math.hypot(pts[(i + 1) % n][0] - pts[i][0], pts[(i + 1) % n][1] - pts[i][1]) for i in range(n)]
    top = sum(uz)
    adet = max(3, int(round(top / adim)))
    out, i, bas = [], 0, 0.0
    for k in range(adet):
        s = top * k / adet
        while i < n - 1 and bas + uz[i] < s:
            bas += uz[i]
            i += 1
        f = (s - bas) / uz[i] if uz[i] > 1e-9 else 0.0
        p, q = pts[i], pts[(i + 1) % n]
        out.append((p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f))
    return out


def _yay2(c, r, a0, a1, n=10):
    """2B yay noktalari (aci derece; a0 -> a1, yonu isaretten)."""
    return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / float(n))), c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / float(n))))
            for i in range(n + 1)]


def mtb_teker(x, on=False):
    """27.5" arazi tekeri: iri disli lastik (orta, ara ve omuz disleri saskin dizili), siyah cift cidarli jant, sibop, siyah
    gobek, 32 siyah capraz tel ve nipelleri, solda (+y) celik fren diski (tasiyici kollari ve delikleriyle); on tekerde turuncu
    tel reflektoru."""
    R = MTB_R
    kc = kaucuk()
    siyah = metal('#17181B', 0.40, 0.4)
    tel = metal('#26282C', 0.35, 0.2)
    z = R
    rk = 0.0265                       # lastik kesitinin yaricapi
    rc = R - rk - 0.0045              # kesit merkezinin yaricapi (dis uclari R'ye varir)
    N = 44

    def lastik(v, fi):
        al = 2 * math.pi * v          # 0: sirt (disa bakan), pi: jant tarafi
        ca = math.cos(al)
        dis = 0.0
        if ca > 0.25:
            sira = 0 if ca > 0.90 else (1 if ca > 0.62 else 2)                   # orta, ara, omuz
            if math.sin(fi * N + (0.0, math.pi, 0.5 * math.pi)[sira]) > (0.15, 0.0, -0.2)[sira]:
                dis = (0.0040, 0.0042, 0.0045)[sira]
        return (rc + (rk + dis) * ca, (rk + dis * 0.6) * math.sin(al))
    ag(_halka(lastik, 0, kc, (x, 0, z)), 440, 40, kc, kapali_u=True, ad="Mtb_lastik")
    prof = [(0.290, -0.0125), (0.290, 0.0125), (0.2985, 0.014), (0.312, 0.014), (0.3145, 0.010), (0.311, 0.0), (0.3145, -0.010),
            (0.312, -0.014), (0.2985, -0.014), (0.290, -0.0125)]
    ag(_halka(lambda v, fi: prof[min(len(prof) - 1, int(round(v * (len(prof) - 1))))], 0, siyah, (x, 0, z)), 96, len(prof) - 1, siyah, kapali_u=True, ad="Mtb_jant")
    a = math.radians(250.0)           # sibop
    boru((x + 0.290 * math.cos(a), 0, z + 0.290 * math.sin(a)), (x + 0.258 * math.cos(a), 0, z + 0.258 * math.sin(a)), 0.003, metal('#B9A56A', 0.35), segs=8)
    boru((x + 0.262 * math.cos(a), 0, z + 0.262 * math.sin(a)), (x + 0.252 * math.cos(a), 0, z + 0.252 * math.sin(a)), 0.0042, plastik('#111111', 0.5), segs=8)
    # gobek, flanslar, mil
    fy = 0.024 if on else 0.030
    mil = 0.056 if on else 0.074
    cyl(0.012 if on else 0.016, 2 * fy + 0.012, siyah, (x, 0, z), axis='Y', bevel=0.002, segs=20)
    for sy in (-1, 1):
        cyl(0.023, 0.004, siyah, (x, sy * fy, z), axis='Y', bevel=0.001, segs=28)
    boru((x, -mil, z), (x, mil, z), 0.0045, metal('#8E9298', 0.35), segs=10)
    for sy in (-1, 1):
        cyl(0.0085, 0.008, metal('#8E9298', 0.35), (x, sy * (mil - 0.004), z), axis='Y', bevel=0.001, segs=6)
    # teller (32, uc capraz; siyah) ve nipeller
    n = 32
    for j in range(n):
        fr = 2 * math.pi * (j + 0.5) / n
        yon = 1.0 if (j // 2) % 2 else -1.0
        fh = fr + yon * 1.12
        sy = fy if j % 2 == 0 else -fy
        p0 = (x + 0.020 * math.cos(fh), sy, z + 0.020 * math.sin(fh))
        p1 = (x + 0.2895 * math.cos(fr), sy * 0.12, z + 0.2895 * math.sin(fr))
        boru(p0, p1, 0.0011, tel, segs=5)
        boru(ara(p0, p1, 0.955), p1, 0.0021, metal('#B9BDC3', 0.3), segs=6)
    # fren diski (sol: +y): halka, tasiyici kollar, gobek plakasi, delikler (koyu noktalar, tek nesne)
    ry = fy + 0.010
    rotor = metal('#C9CCD0', 0.30, 0.3)
    ring_prism(_cember(0.080, 48), _cember(0.063, 48), 0.0018, rotor, loc=(x, ry, z), bevel=0.0)
    for k in range(6):
        a0 = 2 * math.pi * k / 6 + 0.2
        boru((x + 0.018 * math.cos(a0), ry, z + 0.018 * math.sin(a0)), (x + 0.065 * math.cos(a0 + 0.45), ry, z + 0.065 * math.sin(a0 + 0.45)), 0.0032, rotor, segs=6)
    cyl(0.022, 0.0026, rotor, (x, ry, z), axis='Y', bevel=0.0, segs=24)
    delik = []
    for k in range(18):
        a0 = 2 * math.pi * k / 18
        rd = 0.0715 + (0.004 if k % 2 else -0.003)
        delik.append(((x + rd * math.cos(a0), ry, z + rd * math.sin(a0)), (0.0045, 0.0022, 0.0045), (0.0, -a0, 0.0)))
    kutular(delik, duz('#1A1B1E', 0.7), "Mtb_rotor_delik")
    if on:                            # turuncu tel reflektoru
        fa = 0.9
        kok_ac_alt("Ks_reflektor", (x + 0.20 * math.cos(fa), 0, z + 0.20 * math.sin(fa)), (0, -fa, 0))
        box((0.022, 0.009, 0.075), _mat(('reflektor', 'turuncu'), "Ks_reflektor", '#F08A1C', 0.18, None, kaplama=1.0), (0, 0, 0), bevel=0.003)
        kok_kapat_ust()


def garaj_bisiklet_ciz():
    """Dag bisikleti (bkz. yukaridaki aciklama), bu sahnenin durusuyla: GARAJ_BIS_YER / GARAJ_BIS_YON / GARAJ_BIS_YATIS;
    direksiyon GARAJ_BIS_DIREKSIYON kadar kirik. Hicbir parcasi sirket rengine boyanmaz."""
    global ROOT
    R, WB = MTB_R, MTB_WB
    kok_bis = kok_ac("Ks_bisiklet", GARAJ_BIS_YER, (math.radians(GARAJ_BIS_YATIS), math.radians(GARAJ_BIS_YUNUS), math.radians(GARAJ_BIS_YON)))
    boya = mtb_boya()
    siyah = metal('#17181B', 0.40, 0.4)            # mat siyah aluminyum (catal govdesi, gidon, sele borusu, kranklar)
    siyah_p = plastik('#121214', 0.45)
    gumus = metal('#C6CACF', 0.20, 0.3)            # amortisorun ust borulari
    celik = metal('#8E9298', 0.35)
    disli_m = metal('#3A3C40', 0.40, 0.6)
    grafik = _mat(('am_mtb_grafik',), "Am_mtb_grafik", '#0E0F11', 0.30, None, kaplama=0.6)
    kablo = plastik('#0F0F10', 0.5)

    def v2(p, yon, L):
        return (p[0] + yon[0] * L, p[1], p[2] + yon[1] * L)

    def yonel(p0, p1):
        return tuple((Vector(p1) - Vector(p0)).to_track_quat('Z', 'Y').to_euler())

    RA, FA = (0.0, 0.0, R), (WB, 0.0, R)
    BB = (0.43, 0.0, 0.305)
    sa, ha = math.radians(73.0), math.radians(69.0)
    st = (-math.cos(sa), math.sin(sa))             # sele borusu yonu (yukari, geriye)
    ax = (-math.cos(ha), math.sin(ha))             # furs ekseni (yukari, geriye)
    ileri = (math.sin(ha), math.cos(ha))           # eksene dik, ileri
    ST_UST = v2(BB, st, 0.42)                      # sele borusunun ustu
    ST_UB = v2(BB, st, 0.355)                      # ust borunun sele borusuna birlestigi yer
    SP = v2(BB, st, 0.62)                          # sele borusunun (direginin) ustu: sele kelepcesi
    TAC = v2(v2(FA, ileri, -0.044), ax, 0.498)     # catal taci (furs ekseninde; catal boyu 0.50, ofset 44 mm)
    HT2 = v2(TAC, ax, 0.012)                       # furs borusunun alti
    HTU = v2(HT2, ax, 0.115)                       # ve ustu
    HT_UB, HT_AB = v2(HT2, ax, 0.088), v2(HT2, ax, 0.026)
    # direksiyon: furs ekseni cevresinde kirik on takim (teker, catal, gidon, on fren)
    R_dir = _eksen_matris([HTU[i] - HT2[i] for i in range(3)], math.radians(GARAJ_BIS_DIREKSIYON))
    dir_a, kok_dir = kok_cift("Ks_direksiyon", HT2, _euler(R_dir))
    ROOT = kok_bis
    mtb_teker(RA[0])
    ROOT = kok_dir
    mtb_teker(FA[0], on=True)
    ROOT = kok_bis
    # --- kadro (neon turuncu): egimli ust boru, kalin alt boru, sele borusu, furs borusu, orta gobek, kaynak siskinlikleri
    boru(ST_UB, HT_UB, 0.0190, boya, segs=24)
    boru(BB, HT_AB, 0.0270, boya, segs=28)
    boru(BB, ST_UST, 0.0170, boya, segs=24)
    boru(v2(HT2, ax, -0.004), v2(HTU, ax, 0.004), 0.0245, boya, bevel=0.002, segs=28)
    cyl(0.0240, 0.073, boya, BB, axis='Y', bevel=0.002, segs=28)
    for p, r in ((ST_UB, 0.0220), (HT_UB, 0.0265), (HT_AB, 0.0330), (ST_UST, 0.0185)):
        sph(r, boya, p, scale=(1.0, 0.85, 1.0))
    boru(v2(ST_UB, st, 0.058), ara(ST_UB, HT_UB, 0.17), 0.0095, boya, segs=14)                    # sele borusu destegi (ucgen)
    for sy in (-1, 1):
        yol_boru(egri([(ST_UB[0] - 0.004, sy * 0.018, ST_UB[2] + 0.006), (0.20, sy * 0.056, 0.52), (0.03, sy * 0.066, R + 0.03)], 10),
                 0.0085, boya, segs=12, ad="Kadro_ust_arka")
        yol_boru(egri([(BB[0] - 0.01, sy * 0.028, BB[2]), (0.345, sy * 0.040, 0.312), (0.26, sy * 0.060, 0.325), (0.03, sy * 0.066, R - 0.002)], 10),
                 0.0110, boya, segs=12, r_fn=lambda t: 1.0 - 0.22 * t, ad="Kadro_alt_arka")
        prism([(-0.035, -0.020), (0.030, -0.028), (0.042, 0.010), (0.032, 0.045), (-0.010, 0.040)], 0.006, boya, loc=(0.0, sy * 0.066, R), bevel=0.001)
    boru((0.270, -0.030, 0.600), (0.270, 0.030, 0.600), 0.0070, boya, segs=12)                    # ust arka kopru (lastigin ustunde)
    boru((0.385, -0.036, 0.310), (0.385, 0.036, 0.310), 0.0075, boya, segs=12)                    # alt arka kopru
    # siyah grafik seritler (yazi yok): alt boruda, ust boruda ve sele borusunda farkli kalinlikta halkalar
    for (p0, p1, r, a, b) in ((BB, HT_AB, 0.0270, 0.335, 0.405), (BB, HT_AB, 0.0270, 0.425, 0.440), (BB, HT_AB, 0.0270, 0.458, 0.465),
                              (BB, HT_AB, 0.0270, 0.690, 0.760), (BB, HT_AB, 0.0270, 0.778, 0.788),
                              (ST_UB, HT_UB, 0.0190, 0.585, 0.665), (ST_UB, HT_UB, 0.0190, 0.685, 0.697),
                              (BB, ST_UST, 0.0170, 0.520, 0.610), (BB, ST_UST, 0.0170, 0.635, 0.650)):
        boru(ara(p0, p1, a), ara(p0, p1, b), r + 0.0006, grafik, segs=28)
    # furs takimi (siyah canaklar), sele kelepcesi, orta gobek kapaklari
    for p in (v2(HT2, ax, -0.006), v2(HTU, ax, 0.006)):
        cyl(0.0260, 0.010, siyah, p, rot=yonel(HT2, HTU), bevel=0.002, segs=28)
    cyl(0.0210, 0.016, siyah, v2(BB, st, 0.414), rot=yonel(BB, ST_UST), bevel=0.002, segs=24)
    boru((ST_UST[0] - 0.022, -0.012, ST_UST[2] - 0.004), (ST_UST[0] - 0.022, 0.012, ST_UST[2] - 0.004), 0.0035, celik, segs=8)
    for sy in (-1, 1):
        cyl(0.0190, 0.008, siyah, (BB[0], sy * 0.040, BB[2]), axis='Y', bevel=0.002, segs=24)
    # --- sele borusu ve sele (siyah)
    boru(ST_UST, SP, 0.0135, siyah, segs=20)
    sx0, sz0 = SP[0] - 0.016, SP[2] + 0.033        # selenin x kaymasi ve ust yuksekligi
    sele_m = _mat(('am_mtb_sele',), "Am_mtb_sele", '#131315', 0.55, None, yansima=0.35)

    def sele(u, v):
        # u cevre (0 ust orta -> yanlar -> alt), v burundan (one) arkaya
        xs = sx0 + 0.135 - 0.27 * v
        gen = 0.015 + 0.053 * yumusak(0.15, 0.95, v) ** 0.9 - 0.010 * yumusak(0.9, 1.0, v)
        yuk = 0.020 + 0.008 * v
        a = 2 * math.pi * u
        c, s_ = math.cos(a), math.sin(a)
        z = (yuk * 0.5 * c if c > 0 else yuk * 0.7 * c) + 0.010 * (v - 0.45) ** 2 * 4.0 - 0.004 * abs(s_) * (1 - v)
        kap = yumusak(0.0, 0.06, v) * yumusak(1.0, 0.94, v)
        return (xs, gen * s_ * (0.25 + 0.75 * kap), sz0 + z * (0.4 + 0.6 * kap))
    ag(sele, 28, 26, sele_m, kapali_u=True, ad="Mtb_sele", sub=1)
    for sy in (-1, 1):
        yol_boru(egri([(sx0 + 0.095, sy * 0.012, sz0 - 0.014), (sx0 + 0.04, sy * 0.021, sz0 - 0.030), (sx0 - 0.05, sy * 0.021, sz0 - 0.030),
                       (sx0 - 0.115, sy * 0.036, sz0 - 0.012)], 6), 0.0032, celik, segs=8, ad="Sele_ray")
    box((0.042, 0.050, 0.016), siyah, (SP[0] - 0.004, 0, SP[2] + 0.002), bevel=0.003)
    box((0.010, 0.050, 0.022), _mat(('reflektor', 'kirmizi'), "Ks_reflektor_kirmizi", '#B81414', 0.18, None, kaplama=1.0),
        (v2(BB, st, 0.50)[0] - 0.020, 0, v2(BB, st, 0.50)[2]), rot=(0, -(math.pi / 2 - sa), 0), bevel=0.003)   # arka reflektor (sele borusunda)
    # --- amortisorlu catal (direksiyon kokunde): siyah tac ve alt govde, gumus ust borular, kemer, kadro uclari
    ROOT = kok_dir
    LEG_Y = 0.058

    def bacak(t, sy, dx=0.0):
        p = v2(FA, ax, t)
        return (p[0] + dx, sy * LEG_Y, p[2])
    tc = v2(FA, ax, 0.492)
    box((abs(tc[0] - TAC[0]) + 0.058, 2 * LEG_Y + 0.046, 0.030), siyah, ((TAC[0] + tc[0]) / 2, 0, (TAC[2] + tc[2]) / 2),
        rot=(0, -(math.pi / 2 - ha), 0), bevel=0.008)
    for sy in (-1, 1):
        boru(bacak(0.37, sy), bacak(0.497, sy), 0.0150, gumus, segs=22)                          # ust boru (gumus)
        boru(bacak(-0.014, sy), bacak(0.385, sy), 0.0200, siyah, bevel=0.002, segs=24)           # alt govde (siyah)
        boru(bacak(0.383, sy), bacak(0.398, sy), 0.0212, siyah_p, bevel=0.001, segs=24)          # toz kecesi
        boru(bacak(0.505, sy), bacak(0.516, sy), 0.0125, siyah_p, bevel=0.002, segs=18)          # ust kapak / ayar dugmesi
        box((0.034, 0.012, 0.040), siyah, (FA[0] + 0.002, sy * LEG_Y, FA[2] - 0.006), bevel=0.003)   # kadro ucu
    yol_boru(egri([bacak(0.360, -1.0), bacak(0.405, -0.80, 0.024), bacak(0.418, 0.0, 0.030), bacak(0.405, 0.80, 0.024), bacak(0.360, 1.0)], 8),
             0.0115, siyah, segs=12, yassi=1.35, ad="Catal_kemer")
    box((0.030, 0.012, 0.018), grafik, bacak(0.20, 1.0, 0.0), bevel=0.002)                       # govdede kucuk siyah etiket yeri (yazisiz)
    # on fren: kaliper sol (+y) alt govdenin arkasinda, rotoru kavrar
    fa_ = math.radians(150.0)
    ryo = 0.024 + 0.010
    box((0.052, 0.024, 0.030), siyah, (FA[0] + 0.092 * math.cos(fa_), ryo, FA[2] + 0.092 * math.sin(fa_)), rot=(0, -(fa_ - math.pi / 2), 0), bevel=0.005)
    box((0.020, 0.016, 0.050), siyah, (FA[0] + 0.050 * math.cos(fa_) - 0.004, ryo + 0.012, FA[2] + 0.062), rot=(0, -(math.pi / 2 - ha), 0), bevel=0.003)
    # --- gidon bogazi, duz gidon, tutamaklar, fren ve vites kollari
    GS = v2(HTU, ax, 0.042)
    BAR = (GS[0] + 0.060, 0.0, GS[2] + 0.012)
    boru(v2(HTU, ax, 0.010), v2(HTU, ax, 0.024), 0.0180, siyah, segs=20)                         # ara halkalar
    boru(v2(GS, ax, -0.019), v2(GS, ax, 0.019), 0.0195, siyah, bevel=0.002, segs=22)
    cyl(0.0150, 0.004, siyah_p, v2(GS, ax, 0.021), rot=yonel(HT2, HTU), bevel=0.001, segs=18)
    boru(GS, BAR, 0.0160, siyah, segs=18)
    cyl(0.0205, 0.046, siyah, BAR, axis='Y', bevel=0.003, segs=22)
    gd = [(BAR[0] - 0.022, -0.34, BAR[2] + 0.012), (BAR[0] - 0.008, -0.20, BAR[2] + 0.010), (BAR[0], -0.05, BAR[2]), (BAR[0], 0.05, BAR[2]),
          (BAR[0] - 0.008, 0.20, BAR[2] + 0.010), (BAR[0] - 0.022, 0.34, BAR[2] + 0.012)]
    yol_boru(egri(gd, 8), 0.0111, siyah, segs=14, ad="Gidon")
    for sy in (-1, 1):
        def tut(u, v, sy=sy):
            a = 2 * math.pi * u
            r = 0.0160 + 0.0010 * math.sin(v * 22.0 * math.pi) * yumusak(0.0, 0.1, v) * yumusak(1.0, 0.9, v) + 0.0025 * yumusak(0.93, 1.0, v)
            return (BAR[0] - 0.009 - 0.013 * v + r * math.cos(a), sy * (0.212 + 0.128 * v), BAR[2] + 0.0105 + 0.0015 * v + r * math.sin(a))
        ag(tut, 20, 48, kaucuk(), kapali_u=True, ad="Tutamak")
        cyl(0.0165, 0.004, siyah_p, (BAR[0] - 0.022, sy * 0.342, BAR[2] + 0.012), axis='Y', bevel=0.0015, segs=18)
        box((0.022, 0.016, 0.024), siyah, (BAR[0] + 0.012, sy * 0.190, BAR[2] + 0.004), bevel=0.004)                 # fren kolu govdesi
        yol_boru(egri([(BAR[0] + 0.022, sy * 0.190, BAR[2] - 0.002), (BAR[0] + 0.046, sy * 0.22, BAR[2] - 0.008), (BAR[0] + 0.046, sy * 0.27, BAR[2] - 0.004),
                       (BAR[0] + 0.036, sy * 0.305, BAR[2])], 6), 0.0042, siyah, segs=8, yassi=1.6, ad="Fren_kolu")
        box((0.030, 0.026, 0.020), siyah_p, (BAR[0] - 0.004, sy * 0.160, BAR[2] - 0.016), bevel=0.005)               # vites kolu govdesi
        box((0.010, 0.022, 0.006), siyah_p, (BAR[0] - 0.026, sy * 0.172, BAR[2] - 0.022), rot=(0, 0.3, 0), bevel=0.002)   # tetik
    # on fren kablosu: sol koldan catalin sol bacagi boyunca kalipere
    yol_boru(egri([(BAR[0] + 0.020, 0.185, BAR[2] + 0.004), (BAR[0] + 0.11, 0.12, BAR[2] + 0.02), (BAR[0] + 0.13, 0.075, BAR[2] - 0.10),
                   bacak(0.40, 1.0, 0.026), bacak(0.22, 1.0, -0.024), (FA[0] + 0.105 * math.cos(fa_), ryo + 0.004, FA[2] + 0.105 * math.sin(fa_))], 10),
             0.0026, kablo, segs=7, ad="Kablo")
    # --- kadro tarafindaki kablolar: arka fren (sag kol -> ust boru alti -> sol arka kaliper), iki vites kablosu (alt boru)
    ROOT = kok_bis
    ra_ = math.radians(40.0)
    ryr = 0.030 + 0.010
    kal_r = (0.092 * math.cos(ra_), ryr, R + 0.092 * math.sin(ra_))
    yol_boru(egri([_don((BAR[0] + 0.020, -0.185, BAR[2] + 0.004), HT2, R_dir), _don((BAR[0] + 0.12, -0.10, BAR[2] + 0.03), HT2, R_dir),
                   (HT_UB[0] + 0.03, 0.022, HT_UB[2] + 0.03), ara(ST_UB, HT_UB, 0.80)[:1] + (0.021, ara(ST_UB, HT_UB, 0.80)[2] - 0.006),
                   ara(ST_UB, HT_UB, 0.15)[:1] + (0.021, ara(ST_UB, HT_UB, 0.15)[2] - 0.006), (0.22, 0.050, 0.555), (kal_r[0] + 0.01, ryr + 0.006, kal_r[2] + 0.025)], 10),
             0.0026, kablo, segs=7, ad="Kablo")
    for sy, son in ((-1, (0.030, -0.070, 0.300)), (1, (BB[0] - 0.02, -0.030, BB[2] + 0.11))):
        yol_boru(egri([_don((BAR[0] - 0.004, sy * 0.150, BAR[2] - 0.012), HT2, R_dir), _don((BAR[0] + 0.10, sy * 0.07, BAR[2] + 0.01), HT2, R_dir),
                       (HT_AB[0] + 0.035, sy * 0.012, HT_AB[2] - 0.02), ara(BB, HT_AB, 0.80)[:1] + (sy * 0.010, ara(BB, HT_AB, 0.80)[2] - 0.031),
                       ara(BB, HT_AB, 0.12)[:1] + (sy * 0.010, ara(BB, HT_AB, 0.12)[2] - 0.031), (BB[0] - 0.03, sy * 0.020, BB[2] - 0.028)]
                      + ([(0.24, -0.060, 0.300), son] if sy < 0 else [son]), 10), 0.0022, kablo, segs=6, ad="Kablo")
    # arka fren kaliperi (sol: +y; ust ve alt arka borunun arasinda)
    box((0.052, 0.024, 0.030), siyah, kal_r, rot=(0, -(ra_ - math.pi / 2), 0), bevel=0.005)
    box((0.016, 0.018, 0.045), boya, (kal_r[0] - 0.010, 0.060, kal_r[2] - 0.020), rot=(0, 0.5, 0), bevel=0.003)
    # --- uclu aynakol (sag: -y), kranklar, duz pedallar
    yz = -0.0585                                   # zincir hatti (buyuk aynakol disli - kucuk arka disli)
    for (r, dn, y) in ((0.0890, 44, yz), (0.0660, 32, yz + 0.0075), (0.0460, 22, yz + 0.0150)):
        ring_prism(_disli(r, dn, 0.006), _cember(r - 0.016, dn * 4), 0.0022, disli_m, loc=(BB[0], y, BB[2]), bevel=0.0)
    for k in range(4):
        a = 2 * math.pi * k / 4 + 0.5
        boru((BB[0], yz - 0.003, BB[2]), (BB[0] + 0.076 * math.cos(a), yz + 0.002, BB[2] + 0.076 * math.sin(a)), 0.0080, siyah, segs=10)
    cyl(0.0230, 0.014, siyah, (BB[0], yz - 0.006, BB[2]), axis='Y', bevel=0.003, segs=24)
    pedal_ref = _mat(('reflektor', 'turuncu'), "Ks_reflektor", '#F08A1C', 0.18, None, kaplama=1.0)
    for (sy, kx, kz) in ((-1, 0.118, -0.122), (1, -0.118, 0.122)):
        y0 = -0.072 if sy < 0 else 0.062
        p0, p1 = (BB[0], y0, BB[2]), (BB[0] + kx, y0 + sy * 0.006, BB[2] + kz)
        yol_boru([p0, ara(p0, p1, 0.5), p1], 0.0115, siyah, segs=10, yassi=0.55, r_fn=lambda t: 1.15 - 0.35 * t, ad="Krank")
        cyl(0.0125, 0.014, siyah, p1, axis='Y', bevel=0.002, segs=16)
        py = p1[1] + sy * 0.055
        boru(p1, (p1[0], p1[1] + sy * 0.10, p1[2]), 0.0050, celik, segs=10)
        kok_ac_alt("Ks_pedal", (p1[0], py, p1[2]), (0, math.radians(10.0 * sy), 0))
        for dx in (-0.044, 0.044):
            box((0.012, 0.094, 0.020), siyah_p, (dx, 0, 0), bevel=0.003)
            box((0.004, 0.050, 0.011), pedal_ref, (dx + math.copysign(0.0065, dx), 0, 0), bevel=0.001)
        for dy in (-0.045, 0.045):
            box((0.100, 0.006, 0.016), siyah_p, (0, dy, 0), bevel=0.0015)
        kok_kapat_ust()
    # --- arka disliler (7'li; ictekiler buyuk), govdesi
    for i in range(7):
        r = 0.0570 - i * 0.0048
        dn = max(11, int(round(2 * math.pi * r / 0.0127)))
        ring_prism(_disli(r, dn, 0.005), _cember(0.019, dn * 4), 0.0018, disli_m, loc=(0.0, -0.0385 - i * 0.0040, R), bevel=0.0)
    cyl(0.0190, 0.030, disli_m, (0.0, -0.0500, R), axis='Y', bevel=0.001, segs=20)
    # --- arka aktarici: govde (kadro ucunun altinda), iki makara ve kafes plakalari
    G, T, rm = (0.022, 0.268), (0.038, 0.195), 0.0210
    box((0.016, 0.006, 0.050), boya, (0.004, -0.066, R - 0.030), bevel=0.002)                      # aktarici kulagi
    box((0.046, 0.020, 0.030), siyah, (0.016, -0.074, R - 0.058), rot=(0, 0.5, 0), bevel=0.006)   # paralelkenar govde
    box((0.020, 0.018, 0.022), siyah, (0.004, -0.072, R - 0.036), bevel=0.004)
    km_ = ((G[0] + T[0]) / 2, (G[1] + T[1]) / 2)
    kb = math.atan2(G[0] - T[0], G[1] - T[1])
    for dy in (-0.0052, 0.0052):
        box((0.020, 0.0014, math.hypot(G[0] - T[0], G[1] - T[1]) + 0.030), siyah, (km_[0], yz + dy, km_[1]), rot=(0, kb, 0), bevel=0.0006)
    for c in (G, T):
        cyl(rm - 0.003, 0.0050, siyah_p, (c[0], yz, c[1]), axis='Y', bevel=0.001, segs=14)
        cyl(0.0045, 0.014, celik, (c[0], yz, c[1]), axis='Y', bevel=0.001, segs=8)
    # --- on aktarici: zinciri saran kafes (iki plaka + kopru), sele borusuna kelepce
    fz = BB[2] + 0.100
    for dy in (-0.0080, 0.0080):
        box((0.090, 0.0014, 0.048), celik, (BB[0] - 0.012, yz + dy, fz), rot=(0, 0.10, 0), bevel=0.0006)
    box((0.030, 0.018, 0.004), celik, (BB[0] - 0.045, yz, fz + 0.026), bevel=0.001)
    box((0.030, 0.050, 0.020), siyah, (v2(BB, st, 0.128)[0] + 0.004, -0.026, v2(BB, st, 0.128)[2]), bevel=0.005)
    cyl(0.0195, 0.018, siyah, v2(BB, st, 0.128), rot=yonel(BB, ST_UST), bevel=0.002, segs=20)
    # --- zincir (baklali, kapali halka, TEK nesne): aynakol ust -> arka disli ust -> arkasindan dolanir -> ust makaranin
    # onunden -> alt makaranin arkasindan / altindan -> aynakol alti -> onunden dolanir
    cr, co = 0.0895, 0.0340
    yol = (_yay2((BB[0], BB[2]), cr, -85.0, 93.0, 28) + _yay2((0.0, R), co, 87.0, 290.0, 16) + _yay2(G, rm, 55.0, -55.0, 8)
           + _yay2(T, rm, 150.0, 280.0, 9))
    zp = _yol_ornekle(yol, 0.0127)
    zm = metal('#4A4C50', 0.45, 0.8)
    bakla = []
    for i in range(len(zp)):
        p, q = zp[i], zp[(i + 1) % len(zp)]
        aci = math.atan2(q[1] - p[1], q[0] - p[0])
        bakla.append((((p[0] + q[0]) / 2, yz, (p[1] + q[1]) / 2), (0.0150, 0.0072 if i % 2 == 0 else 0.0046, 0.0078), (0.0, -aci, 0.0)))
        bakla.append(((p[0], yz, p[1]), (0.0058, 0.0084, 0.0058), (0.0, -aci, 0.0)))
    kutular(bakla, zm, "Mtb_zincir")
    # --- yan sehpa (acik; sol: +y): alt arka boruya kelepce, yere uzanan bacak, kaucuk ayak. Ayak zemine degsin diye ucu
    # yatik bisikletin zemin duzleminde: dunya z = 0 <=> yerel z = -y tan(yatis)
    sp = (0.335, 0.040, 0.292)
    ay_y = 0.215
    ayak = (0.275, ay_y, -ay_y * math.tan(math.radians(GARAJ_BIS_YATIS)) + 0.010)
    box((0.036, 0.030, 0.026), siyah, sp, bevel=0.004)
    boru(sp, ayak, 0.0075, siyah, segs=12)
    sph(0.0115, kaucuk(), ayak)
    kok_kapat()


# ------------------------------------------------------------------ u-detay: kapitone sisme mont (yalniz bu sahnede)
# kurulum_sahne.py > mont_ciz'in (softshell) yerine gecer: bu betik kurulumun yardimcilarini KENDI ad alaninda calistirdigi icin
# asagidaki ayni adli tanim aski_ciz'in cagirdigi mont_ciz olur (kurulum_sahne.py degismez; kurulum ekrani eski montla kalir).
# Referans: kurye sisme montu. Yatay kapitone dilimler (dikiste cukur, arada siskin), dik yaka, ortada siyah fermuar ve cekecegi,
# omuz / gogus bandi ve kollar SABIT koyu antrasit, gogus bandinin altindan etege kadar govde sirketin ANA rengi (katman),
# egik fermuarli yan cepler, lastikli (orgu) kol agizlari, buzgulu etek. Gercek marka logosu YOK: sol goguste (izleyicinin
# saginda) sirketin adi ve altinda kucuk ikinci satir arayuzde yazilir (garaj_yerlesim.json > yazilar: "mont" ve "mont_alt").
# Mont duvar kancasina bir elbise askisiyla asili: omuzlar askida durur, kollar yanlardan sarkar.
MONT_BANT_Z = 1.500                                                        # gogus bandinin alt kenari (ustu koyu)
MONT_DIKIS = (1.095, 1.176, 1.257, 1.338, 1.419, 1.500, 1.581, 1.662)      # govdedeki yatay kapitone dikisleri (z)
MONT_AD = dict(sol=82.0, sag=50.0, alt=1.452, ust=1.492)                   # sirket adinin bolgesi (aci derece: buyuk aci izleyicinin solu)
MONT_AD_ALT = dict(sol=76.0, sag=56.0, alt=1.428, ust=1.446)               # altindaki kucuk satir


class SismeMont(Mont):
    """Mont'un (kurulum_sahne.py) yuzeyine kapitone siskinligi ekler: govdede MONT_DIKIS arasindaki her dilim, kolda esit
    aralikli dilimler disari kabarir; dikis hizasinda siskinlik sifirdir (cukur), dikise yakin ince burusukluk. Fermuarin iki
    yaninda siskinlik soner (fermuar kanali). Dikis, cep, fermuar ve baski yerleri ayni fonksiyondan gectigi icin yuzeyi izler."""
    PUF, PUF_KOL = 0.012, 0.0085
    KOL_ILK, KOL_ADIM, KOL_SON = 0.09, 0.105, 0.93

    def sinirlar(self):
        return (self.Z0,) + MONT_DIKIS + (self.Z1,)

    def dilim(self, z):
        """-> (dilim no, dilimin icindeki yer 0-1, dilimin boyu)."""
        s = self.sinirlar()
        for i in range(len(s) - 1):
            if z <= s[i + 1] or i == len(s) - 2:
                h = s[i + 1] - s[i]
                return i, max(0.0, min(1.0, (z - s[i]) / h)), h
        return 0, 0.0, 1.0

    def puf(self, th, z):
        i, t, h = self.dilim(z)
        sis = max(0.0, math.sin(t * math.pi)) ** 0.55
        guc = self.PUF * min(1.0, h / 0.081)
        duzensiz = 1.0 + 0.16 * fbm(th * 3.0, i * 3.7, 0.0, 2, 71)
        bur = 0.0012 * math.sin(th * 46.0 + i * 1.9 + 3.0 * fbm(th * 5.0, i * 2.3, 0.0, 2, 73)) * (1.0 - sis)
        da = abs((th - math.pi / 2 + math.pi) % (2 * math.pi) - math.pi)          # fermuara aci uzakligi (radyan)
        return (guc * sis * duzensiz + bur) * yumusak(0.012, 0.10, da)

    def govde(self, th, z, off=0.0):
        return Mont.govde(self, th, z, off + self.puf(th, z))

    def kol_puf(self, sx, th, s):
        if s < self.KOL_ILK:
            f, i = s / self.KOL_ILK, -1
        elif s > self.KOL_SON:
            f, i = (s - self.KOL_SON) / (1.0 - self.KOL_SON), 99
            return self.PUF_KOL * 0.4 * max(0.0, math.sin(f * math.pi)) ** 0.55
        else:
            t = (s - self.KOL_ILK) / self.KOL_ADIM
            i = int(math.floor(t))
            f = t - i
        return self.PUF_KOL * max(0.0, math.sin(f * math.pi)) ** 0.55 * (1.0 + 0.15 * fbm(th * 2.0, i * 3.1, sx * 1.0, 2, 77))

    def kol(self, sx, th, s, off=0.0):
        return Mont.kol(self, sx, th, s, off + self.kol_puf(sx, th, s))


def _dilimli(sinirlar, satir):
    """v (0-1) -> z: her dilime esit satir duser (dikisler ag satirlarina denk gelir, cukur keskin kalir). -> (fn, toplam satir)."""
    n = len(sinirlar) - 1

    def fn(v):
        q = max(0.0, min(float(n), v * n))
        i = min(n - 1, int(q))
        return sinirlar[i] + (sinirlar[i + 1] - sinirlar[i]) * (q - i)
    return fn, n * satir


def mont_ciz(mx, my):
    """Kapitone sisme mont (bkz. yukaridaki aciklama). Alt govde ANA renk (katman); ust bant, kollar, yaka, fermuar sabit."""
    M_ = SismeMont(mx, my)
    gri = (0.62, 0.62, 0.62)
    km = kumas(gri, 0.50, 640.0, 0.0, 0.6, 0.0)                    # boyanir: notr gri, ince parlak naylon
    koyu = kumas('#1F2125', 0.52, 640.0, 0.0, 0.6, 0.0)            # antrasit naylon (sabit)
    orgu = kumas('#17181B', 0.9, 520.0, 0.0)
    siyah_p = plastik('#0E0E10', 0.38)
    PI2 = 2 * math.pi
    zb = MONT_BANT_Z
    s = M_.sinirlar()
    ib = s.index(zb)
    z_alt, n_alt = _dilimli(s[:ib + 1], 11)
    z_ust, n_ust = _dilimli(s[ib:], 12)
    # govde: gogus bandinin alti (ANA) ve ustu (koyu); iki ag ayni dikis halkasinda bulusur
    ana_boya(ag(lambda u, v: M_.govde(u * PI2, z_alt(v)), 120, n_alt, km, kapali_u=True, ad="Mont_govde", sub=1))
    ag(lambda u, v: M_.govde(u * PI2, z_ust(v)), 120, n_ust, koyu, kapali_u=True, ad="Mont_ust", sub=1)
    # kapitone dikisleri (cukurda ince iplik hatti) ve gogus bandinin birlesim biyesi
    for z in MONT_DIKIS:
        halka = [M_.govde(PI2 * i / 96.0, z, 0.0005) for i in range(96)]
        if z < zb - 1e-6:
            ana_boya(yol_boru(halka, 0.0012, km, segs=5, kapali=True, ad="Mont_dikis"))
        else:
            yol_boru(halka, 0.0020 if abs(z - zb) < 1e-6 else 0.0012, koyu, segs=5, kapali=True, ad="Mont_dikis")
    # etek: kivrilmis kenar (buzgu Mont.govde'de)
    ana_boya(yol_boru([M_.govde(PI2 * i / 96.0, M_.Z0 + 0.003, 0.0008) for i in range(96)], 0.0038, km, segs=6, kapali=True, ad="Mont_etek"))
    for sx in (-1, 1):
        # kollar (koyu, kapitone) ve kol evi dikisi
        ag(lambda u, v, sx=sx: M_.kol(sx, u * PI2, v), 44, 96, koyu, kapali_u=True, ad="Mont_kol", sub=1)
        yol_boru([M_.kol(sx, PI2 * i / 40.0, M_.KOL_ILK, 0.0012) for i in range(40)], 0.0018, koyu, segs=6, kapali=True, ad="Mont_dikis")
        # lastikli orgu kol agzi (koyu, firfirli)
        cz = M_.kol_ekseni(sx, 1.0)

        def manset(u, v, cz=cz):
            th = u * PI2
            r = 0.047 - 0.005 * math.sin(v * math.pi) + 0.0014 * math.sin(th * 26.0)
            return (mx + cz[0] + r * math.cos(th) + 0.022 * (Mont.HOOK_Z - cz[2]), my + cz[1] - r * 0.86 * math.sin(th), cz[2] + 0.012 - 0.062 * v)
        ag(manset, 104, 8, orgu, kapali_u=True, ad="Mont_manset")
        # egik fermuarli yan cep: siyah fermuar hatti, iki yaninda dikis, ustte cekecek
        th_c = math.radians(90.0 - sx * 40.0)
        cep = [M_.govde(th_c + math.radians(sx * 6.0) * t, 1.305 - 0.16 * t, 0.0020) for t in [i / 16.0 for i in range(17)]]
        yol_boru(cep, 0.0032, siyah_p, segs=6, ad="Mont_cep_fermuar", yassi=0.6)
        for kay in (-0.008, 0.008):
            ana_boya(yol_boru([(p[0] + kay, p[1] - 0.0004, p[2]) for p in cep], 0.0011, km, segs=5, ad="Mont_dikis"))
        boru((cep[0][0], cep[0][1] - 0.004, cep[0][2]), (cep[0][0] + sx * 0.003, cep[0][1] - 0.006, cep[0][2] - 0.020), 0.0026,
             metal('#2A2C30', 0.35), bevel=0.001, segs=8)
    # fermuar: siyah bant (etekten yakaya), plastik disler (tek nesne), surgu ve sarkan cekecek
    zf0, zf1 = M_.Z0 + 0.006, M_.Z1 - 0.018
    ag(lambda u, v: M_.govde(math.radians(90.0 - 0.55 + 1.10 * u), zf0 + (zf1 - zf0) * v, 0.0012), 2, 96, koyu, ad="Mont_fermuar_bant")
    hat = [M_.govde(math.pi / 2, zf0 + (zf1 - zf0) * i / 95.0, 0.0012) for i in range(96)]
    yol_tekrar(hat, lambda i: (0.0, -1.0, 0.0), 0.0032, (0.0017, 0.0050, 0.0014), siyah_p, "Mont_fermuar_dis", kayma=0.0002)
    ck = M_.govde(math.pi / 2, zf1 - 0.012, 0.0036)
    surgu = metal('#2A2C30', 0.32, 0.3)
    box((0.009, 0.005, 0.013), surgu, ck, bevel=0.001)
    yol_serit([(ck[0], ck[1] - 0.003, ck[2] - 0.004), (ck[0] + 0.002, ck[1] - 0.008, ck[2] - 0.024), (ck[0] + 0.003, ck[1] - 0.007, ck[2] - 0.044)],
              (0, -1, 0), 0.007, 0.0016, orgu, ad="Mont_cekme")
    box((0.009, 0.004, 0.014), siyah_p, (ck[0] + 0.003, ck[1] - 0.008, ck[2] - 0.050), bevel=0.0015)
    # baski yerleri (arayuz yazar; geometri eklenmez): sol goguste sirket adi, altinda kucuk satir (ANA katmanin isigiyla)
    A, B = MONT_AD, MONT_AD_ALT
    baski_yeri(YAZILAR, 'mont', lambda a, z: M_.govde(math.radians(a), z, 0.0010), A['sol'], A['sag'], A['alt'], A['ust'], 0)
    baski_yeri(YAZILAR, 'mont_alt', lambda a, z: M_.govde(math.radians(a), z, 0.0010), B['sol'], B['sag'], B['alt'], B['ust'], 0)

    # dik yaka (koyu; ici gorunur, onu acik V, hafif cokuk) ve ici
    def yaka(u, v):
        th = math.radians(90.0 + 9.0 + (360.0 - 18.0) * u)
        uc = yumusak(0.10, 0.0, u) + yumusak(0.90, 1.0, u)                      # on uclar: disa ve asagi kivrik
        a = 0.079 + 0.014 * v + 0.010 * uc * v
        b = 0.049 + 0.012 * v
        x, y = _selips(a, b, th, 2.0)
        sis = 0.006 * math.sin(v * math.pi)                                     # yaka da dolgulu: ortasi siskin
        ln = math.hypot(x, y) or 1.0
        x, y = x + x / ln * sis, y + y / ln * sis
        cok = 0.014 * v * v * max(0.0, math.sin(th)) + 0.004 * fbm(u * 6.0, v * 2.0, 0.0, 2, 51) * v
        z = M_.Z1 - 0.014 + (0.062 - 0.018 * uc + 0.005 * fbm(u * 5.0, 0.0, 0.0, 2, 53)) * v - 0.012 * v * max(0.0, math.sin(th))
        return (mx + x + 0.022 * (Mont.HOOK_Z - z), my + y - cok + 0.004, z)
    ag(yaka, 72, 10, koyu, ad="Mont_yaka", sub=1, kalinlik=0.008)

    def astar(u, v):
        p = yaka(0.30 + 0.40 * u, 0.2 + 0.55 * v)
        return (p[0] * 0.92 + (mx + 0.022 * (Mont.HOOK_Z - p[2])) * 0.08, p[1] * 0.92 + (my + 0.004) * 0.08, p[2])
    ag(astar, 24, 4, kumas('#2A2C31', 0.9, 520.0, 0.0), ad="Mont_astar")
    # elbise askisi: omuzlarin icinde plastik kol (yaka acikligindan gorunur), yakadan cikip duvar kancasina takilan tel kanca.
    # Duvar kancasinin cubugu (aski_ciz) x = mx, y -0.06 .. -0.09, ustu z ~1.845: telin halkasi cubugun ustune oturur.
    aski_m = plastik('#1A1B1E', 0.45)
    tel = metal('#B9BDC3', 0.3)
    yol_boru(egri([(mx - 0.20, my, 1.672), (mx - 0.08, my, 1.722), (mx, my + 0.012, 1.742), (mx + 0.08, my, 1.722), (mx + 0.20, my, 1.672)], 6),
             0.006, aski_m, segs=8, ad="Aski_kol")
    Rk, yk = 0.017, -0.078
    zk = 1.848 - Rk
    kanca = [(mx, my + 0.012, 1.742), (mx, my + 0.020, 1.772), (mx + 0.004, yk, 1.800)]
    for i in range(14):
        a = math.radians(-60.0 + 265.0 * i / 13.0)
        kanca.append((mx + Rk * math.cos(a), yk, zk + Rk * math.sin(a)))
    yol_boru(egri(kanca, 3), 0.0022, tel, segs=7, ad="Aski_kanca")


# ------------------------------------------------------------------ u-detay: ayrintili karton koli (yalniz bu sahnede)
# kurulum_sahne.py > koli'nin yerine gecer (ayni imza: raflardaki, duvar dibindeki ve kepengin yanindaki butun koliler). Govde
# hafif sisik / cokuk yuzlu, bir iki kosesi ezik; ustte iki kapak (kat yeri: kenarda ince aralik), kapaklarin kesik uclarinda
# oluk (dalga) kenari; hafif parlak koli bandi (on yuzdeki ucu kalkik); kargo etiketi (satirlar, barkod cubuklari, renkli
# serit); dil gerektirmeyen baski sembolleri (yukari oklar, kirilir bardagi); yan yuzde yapistirma payi; dipte ve yer yer kir.
def koli_karton(renk):
    """Oluklu mukavva (kurulumdaki karton + dipte kir, surtunme izleri). Dip kiri nesnenin yerel z'sinde: govde agi z 0'dan baslar."""
    def kur(nt, b, col):
        v = _koord(nt, (1.0, 1.0, 1.0))
        g = _aralik(nt, _gurultu(nt, v, 6.0, 5.0, 0.65), 0.3, 0.7, 0.0, 1.0)
        renk_s = _karistir(nt, g, _ton(col, 0.80), _ton(col, 1.08))
        lif = _gurultu(nt, _koord(nt, (3.0, 3.0, 120.0)), 1.0, 2.0, 0.6)
        renk_s = _karistir(nt, _aralik(nt, lif, 0.4, 0.7, 0.0, 0.18), renk_s, _ton(col, 0.7))
        geo = _d(nt, "ShaderNodeNewGeometry")
        kenar = _islem(nt, 'MULTIPLY', _aralik(nt, geo.outputs["Pointiness"], 0.52, 0.62, 0.0, 0.8), _aralik(nt, _gurultu(nt, v, 30.0, 3.0, 0.6), 0.3, 0.6, 0.3, 1.0))
        renk_s = _karistir(nt, kenar, renk_s, _ton(col, 1.45))
        nem = _aralik(nt, _gurultu(nt, v, 2.2, 3.0, 0.6), 0.66, 0.72, 0.0, 0.4)
        renk_s = _karistir(nt, nem, renk_s, _ton(col, 0.6))
        iz = _aralik(nt, _gurultu(nt, _koord(nt, (40.0, 40.0, 2.5)), 1.0, 3.0, 0.6), 0.70, 0.80, 0.0, 0.22)     # surtunme / el izi
        renk_s = _karistir(nt, iz, renk_s, _ton(col, 0.5))
        tc = _d(nt, "ShaderNodeTexCoord")
        ay = _d(nt, "ShaderNodeSeparateXYZ")
        _bag(nt, tc.outputs["Object"], ay.inputs[0])
        dip = _islem(nt, 'MULTIPLY', _aralik(nt, ay.outputs["Z"], 0.0, 0.07, 0.5, 0.0), _aralik(nt, _gurultu(nt, v, 11.0, 4.0, 0.6), 0.25, 0.7, 0.3, 1.0))
        renk_s = _karistir(nt, dip, renk_s, (0.10, 0.085, 0.07))
        _bag(nt, renk_s, b.inputs["Base Color"])
        w = _d(nt, "ShaderNodeTexWave", {"Scale": 160.0, "Distortion": 0.4}, wave_type='BANDS', bands_direction='Z')
        _bag(nt, _koord(nt, (1.0, 1.0, 1.0), rastgele=False), w.inputs["Vector"])
        _kabartma(nt, b, _islem(nt, 'ADD', _islem(nt, 'MULTIPLY', w.outputs["Fac"], 0.5), _islem(nt, 'MULTIPLY', _gurultu(nt, v, 14.0, 3.0, 0.6), 2.0)), 0.10, 0.0012)
    return _mat(('am_karton', renk), "Am_karton", renk, 0.86, kur, yansima=0.25)


def oluk_mat(renk):
    """Mukavvanin kesik kenari: iki kagit arasindaki oluk dalgasi (yerel x boyunca ~5 mm adimli acik / koyu)."""
    def kur(nt, b, col):
        w = _d(nt, "ShaderNodeTexWave", {"Scale": 63.0, "Distortion": 0.0}, wave_type='BANDS', bands_direction='X')
        _bag(nt, _koord(nt, (1.0, 1.0, 1.0), rastgele=False), w.inputs["Vector"])
        _bag(nt, _karistir(nt, _aralik(nt, w.outputs["Fac"], 0.35, 0.65, 0.0, 1.0), _ton(col, 0.38), _ton(col, 1.15)), b.inputs["Base Color"])
    return _mat(('am_oluk', renk), "Am_oluk", renk, 0.9, kur, yansima=0.2)


def _baski_ok(s):
    """Yukari ok (boyu s; XZ duzleminde dis hat)."""
    return [(-0.08 * s, -0.5 * s), (0.08 * s, -0.5 * s), (0.08 * s, 0.05 * s), (0.26 * s, 0.05 * s), (0.0, 0.5 * s), (-0.26 * s, 0.05 * s), (-0.08 * s, 0.05 * s)]


def _baski_bardak(s):
    """Kirilir esya bardagi (kadeh; boyu s)."""
    return [(-0.22 * s, 0.5 * s), (0.22 * s, 0.5 * s), (0.16 * s, 0.12 * s), (0.03 * s, 0.0), (0.03 * s, -0.40 * s), (0.20 * s, -0.5 * s),
            (-0.20 * s, -0.5 * s), (-0.03 * s, -0.40 * s), (-0.03 * s, 0.0), (-0.16 * s, 0.12 * s)]


def _baski_sembol(tur, xc, y, zc, s, mat, sy=-1.0):
    """Koli yuzune (y sabit; yuz -y'ye bakar) basili sembol ve ince cercevesi. tur: 'ok' (iki yukari ok + taban cizgisi) |
    'bardak'. s: sembolun boyu. Hepsi ince prizma (kalinlik y'de). -> kapladigi en."""
    t = 0.0005
    if tur == 'ok':
        en = 0.98 * s
        for dx in (-0.25 * s, 0.25 * s):
            prism(_baski_ok(s * 0.78), t, mat, loc=(xc + dx, y, zc + 0.05 * s), bevel=0.0)
        box((0.80 * s, t, 0.05 * s), mat, (xc, y, zc - 0.44 * s), bevel=0.0)
    else:
        en = 0.80 * s
        prism(_baski_bardak(s * 0.86), t, mat, loc=(xc, y, zc), bevel=0.0)
    k = 0.035 * s
    for (dx, dz, w_, h_) in ((0.0, 0.5 * s + 2 * k, en + 6 * k, k), (0.0, -0.5 * s - 2 * k, en + 6 * k, k),
                             (-(en / 2 + 2.5 * k), 0.0, k, s + 5 * k), ((en / 2 + 2.5 * k), 0.0, k, s + 5 * k)):
        box((w_, t, h_), mat, (xc + dx, y, zc + dz), bevel=0.0)
    return en + 6 * k


def koli(cx, cy, z0, w, d, h, renk='#B48A58', rz=0.0, etiket=True, bant_renk='#C9B58C', kirmizi=False):
    """Karton koli (taban merkezi cx, cy, z0; on yuzu yerel -y). Ayrintilar yukaridaki aciklamada. Bicim kolinin yerinden ve
    boyundan turetilen tohumla belirlenir (her calismada ayni)."""
    ust = ROOT
    (kok_ac_alt if ust is not None else kok_ac)("Ks_koli", (cx, cy, z0), (0, 0, rz))
    tohum = int(abs(cx * 131.0 + cy * 71.0 + z0 * 53.0 + w * 977.0 + h * 389.0) * 10.0) % 9973
    rr = random.Random(tohum)
    kt = koli_karton(renk)
    # govdenin kesiti: yuvarlak koseli dikdortgen; her kosede 3 parcali yay, her kenarda KS parca (koseler ag sutunlarina denk
    # gelir: kenarlar keskin kalir, yuzler ezilebilecek kadar bolunur)
    KR, KA, KS = 0.006, 3, 12
    kose = ((w / 2 - KR, d / 2 - KR, 0.0), (-w / 2 + KR, d / 2 - KR, 90.0), (-w / 2 + KR, -d / 2 + KR, 180.0), (w / 2 - KR, -d / 2 + KR, 270.0))

    def kesit(u):
        i = int(round(u * 4 * (KA + KS))) % (4 * (KA + KS))
        k, j = i // (KA + KS), i % (KA + KS)
        c = kose[k]
        if j <= KA:
            a = math.radians(c[2] + 90.0 * j / KA)
            return (c[0] + KR * math.cos(a), c[1] + KR * math.sin(a))
        a = math.radians(c[2] + 90.0)
        p = (c[0] + KR * math.cos(a), c[1] + KR * math.sin(a))
        c2 = kose[(k + 1) % 4]
        a2 = math.radians(c2[2])
        q = (c2[0] + KR * math.cos(a2), c2[1] + KR * math.sin(a2))
        f = (j - KA) / float(KS)
        return (p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f)
    # ezik koseler: (sx, sy, ustte mi, derinlik, yaricap)
    ezik = []
    for _ in range(rr.choice((1, 2, 2, 3))):
        ezik.append((rr.choice((-1, 1)), rr.choice((-1, 1)), rr.random() < 0.6, rr.uniform(0.006, 0.013) * min(1.0, h / 0.2), rr.uniform(0.05, 0.085)))

    def ez(x, y, z):
        for (sx, sy, ustte, der, Rz) in ezik:
            m = math.sqrt((x - sx * w / 2) ** 2 + (y - sy * d / 2) ** 2 + (z - (h if ustte else 0.0)) ** 2)
            f = yumusak(Rz, 0.0, m)
            if f > 0.0:
                x, y, z = x - sx * der * f, y - sy * der * f, z + (-0.6 if ustte else 0.5) * der * f
        return (x, y, z)

    def govde(u, v):
        x, y = kesit(u)
        sis = 0.0016 * fbm(u * 7.0, v * 3.0, tohum * 0.37, 2, 81) * math.sin(v * math.pi)        # yuzler hafif sisik / cokuk
        nx, ny = x / (w / 2), y / (d / 2)
        ln = math.hypot(nx, ny) or 1.0
        return ez(x + nx / ln * sis, y + ny / ln * sis, h * v)
    _keskin(ag(govde, 4 * (KA + KS), 16, kt, kapali_u=True, ad="Koli_govde"), 25.0)
    # ust kapaklar: ortada birlesir (aralik koyu), kenarlarda kat yeri (govdeyle arasinda ince aralik); biri hafif kalkik
    for sxk, kalkik in ((-1, 0.0003), (1, rr.uniform(0.0006, 0.0015))):
        def kapak(a, b_, sxk=sxk, kalkik=kalkik):
            return ez(sxk * (0.0018 + (w / 2 - 0.004) * a), (b_ - 0.5) * (d - 0.004), h + 0.0012 + kalkik * (1.0 - a) ** 2)
        ag(kapak, 8, 8, kt, ad="Koli_kapak", kalinlik=0.003)
    box((0.006, d - 0.006, 0.001), duz('#3A2A1A', 0.9), (0, 0, h - 0.0022), bevel=0.0)            # birlesim araliginin dibi
    box((w - 0.012, d - 0.012, 0.001), duz('#3A2A1A', 0.9), (0, 0, h - 0.004), bevel=0.0)         # kat yeri araligindan gorunen ic
    # kapaklarin kesik uclari (on ve arka yuzun ust kenari): oluk kenari. Ezik kosede kisa tutulur.
    ol = oluk_mat(renk)
    for sy in (-1, 1):
        for sxk in (-1, 1):
            kisa = max([Rz for (sx, sy_, ustte, der, Rz) in ezik if ustte and sx == sxk and sy_ == sy] or [0.0])
            L = w / 2 - 0.008 - kisa
            if L > 0.02:
                box((L, 0.0012, 0.0036), ol, (sxk * (0.003 + L / 2), sy * (d / 2 - 0.0012), h + 0.0028), bevel=0.0)
    # koli bandi: ustten on ve arka yuze iner (uclari duzensiz), hafif parlak; on yuzdeki ucu kalkik
    bt = _mat(('am_bant', bant_renk), "Am_bant", bant_renk, 0.16, None, kaplama=0.7)
    bw = 0.048
    box((bw, d + 0.006, 0.0008), bt, (0.0, 0, h + 0.0062), bevel=0.0)
    for sy in (-1, 1):
        u = 0.050 + 0.03 * gurultu3(cx * 7.0, cy * 5.0, sy * 3.0, 9)
        u = min(u, h * 0.45)
        yb = sy * (d / 2 + 0.0030)
        box((bw, 0.0008, u + 0.007), bt, (0.0, yb, h - u / 2 + 0.003), bevel=0.0)
        if sy < 0 or rr.random() < 0.4:                                                          # kalkik uc (mentese ust kenari)
            aci, boy = rr.uniform(0.35, 0.7), rr.uniform(0.012, 0.02)
            box((bw - 0.002 * rr.random(), 0.0008, boy), bt, (0.001, yb + sy * math.sin(aci) * boy / 2, h - u - 0.0005 - math.cos(aci) * boy / 2),
                rot=(sy * aci, 0, 0), bevel=0.0)
    yf = -d / 2 - 0.0030                                                                          # on yuzdeki baskilarin duzlemi
    if etiket:
        ew, eh = min(0.11, w * 0.42), min(0.075, h * 0.42)
        lx, lz = -w / 2 + ew / 2 + 0.03, h * 0.42
        ag(lambda a, b_: ((a - 0.5) * ew, 0.0, (b_ - 0.5) * eh), 2, 2, yazili_kagit('#F6F3EC', '#2A2C33', 150.0, 'Z'), ad="Koli_etiket",
           loc=(lx, yf, lz))
        cubuk, x = [], -ew * 0.38
        while x < ew * 0.38:
            cw_ = rr.choice((0.0010, 0.0010, 0.0018, 0.0028))
            cubuk.append(((lx + x + cw_ / 2, yf - 0.0004, lz - eh * 0.28), (cw_, 0.0004, eh * 0.26), (0.0, 0.0, 0.0)))
            x += cw_ + rr.choice((0.0010, 0.0016, 0.0024))
        kutular(cubuk, duz('#15161A', 0.6), "Koli_barkod")
        box((ew * 0.9, 0.0004, eh * 0.09), duz(rr.choice(('#C8331F', '#1F4FA0', '#E2A21E')), 0.6), (lx, yf - 0.0004, lz + eh * 0.39), bevel=0.0)
    # baski sembolleri (dil gerektirmez): etiketin saginda, ust yarida
    murekkep = duz('#A5281E', 0.7) if kirmizi else duz('#3A2A1C', 0.8)
    if h >= 0.15 and w >= 0.28 and (kirmizi or rr.random() < 0.6):
        s = min(0.062, h * 0.30)
        xs, zs = w / 2 - 0.02, h * 0.62
        turler = ('bardak', 'ok') if (w >= 0.40 and (kirmizi or rr.random() < 0.5)) else (('bardak',) if kirmizi else ('ok',))
        for tur in turler:
            en = (0.80 if tur == 'bardak' else 0.98) * s + 0.21 * s
            _baski_sembol(tur, xs - en / 2, yf, zs, s, murekkep)
            xs -= en + 0.012
    if h >= 0.15 and d >= 0.24 and rr.random() < 0.45:                                            # yan yuzde de oklar (yerel +x)
        s = min(0.055, h * 0.28)
        kok_ac_alt("Ks_koli_yan", (w / 2 + 0.0030, 0.0, 0.0), (0, 0, math.pi / 2))
        _baski_sembol('ok', 0.0, 0.0, h * 0.60, s, duz('#3A2A1C', 0.8))
        kok_kapat_ust()
    # yapistirma payi (uretici birlesimi): yan yuzde arka koseye yakin, bir kat kalin serit
    box((0.0008, 0.032, h - 0.012), kt, (w / 2 + 0.0004, d / 2 - 0.024, h / 2), bevel=0.0)
    if ust is not None:
        kok_kapat_ust()
    else:
        kok_kapat()


def saat_ibrelerini_gizle():
    """Duvar saatinin ibreleri ve gobegi cizilmez (kurulumdaki "saat" yamasi gibi ibresiz kadran): ibreleri arayuz gercek saate
    gore cizer (UiAnaMenuGaraj.cs > AmgSaat*; yeri garaj_yerlesim.json > saat). Taban, yamalar ve maskeler icin gecerli."""
    for o in POZ.get('saat_ibre', ()):
        try:
            o.hide_render = True
            o.hide_viewport = True
        except Exception:
            pass


def saat_veri(sahne):
    """Duvar saatinin (kurulum_sahne.py > SAAT_*; bu sahnede sag yan duvarda) kadraninin resimdeki yeri: cx, cy merkez; ux, uy
    merkezden kadranin sag kenarina (saat 3), vx, vy alt kenarina (saat 6) (0-1; x genislige, y yukseklige gore; armalardaki
    gibi). Kadran kameraya yan durdugu icin resimde elips: arayuz ibreleri bu paralelkenara oturtur. r, g, b: kadranin isigi
    (ibresiz kadranin ortasinin medyani / kadranin kendi rengi; arayuz ibre renklerini bununla carpar)."""
    c = kurulum_noktasi((SAAT_X, SAAT_YUZ_Y, SAAT_Z))
    sag = kurulum_noktasi((SAAT_X + SAAT_R, SAAT_YUZ_Y, SAAT_Z))
    alt = kurulum_noktasi((SAAT_X, SAAT_YUZ_Y, SAAT_Z - SAAT_R))
    cu, cv = resimde(*c)
    su, sv = resimde(*sag)
    au, av = resimde(*alt)
    isik = [1.0, 1.0, 1.0]
    if sahne is not None:
        try:
            import numpy as np
            h, w = sahne.shape[0], sahne.shape[1]
            # kadranin ortasi (cizgiler 0.70 R'den baslar; ibreler cizilmedi): 0.3 R'lik kare
            rx = max(1, int(0.3 * abs(su - cu) * w))
            ry = max(1, int(0.3 * abs(av - cv) * h))
            x_, y_ = int(cu * w), int(cv * h)
            parca = sahne[max(0, h - 1 - y_ - ry):h - y_ + ry, max(0, x_ - rx):x_ + rx + 1, :3]
            if parca.size:
                kadran = (0.949, 0.937, 0.906)     # saat_ciz > Saat_kadran '#F2EFE7'
                isik = [round(float(min(1.0, np.median(parca[:, :, k]) / kadran[k])), 4) for k in range(3)]
        except Exception:
            log("HATA saat isigi\n" + traceback.format_exc())
    return {"cx": round(cu, 5), "cy": round(cv, 5), "ux": round(su - cu, 5), "uy": round(sv - cv, 5),
            "vx": round(au - cu, 5), "vy": round(av - cv, 5), "r": isik[0], "g": isik[1], "b": isik[2]}


def _yerel_sinir(o):
    """Ustsuz nesnenin dunya sinir kutusu (x0, x1, y0, y1, z0, z1; ag kose noktalarindan), yoksa None."""
    me = getattr(o, 'data', None)
    if me is None or not hasattr(me, 'vertices') or len(me.vertices) == 0:
        return None
    M_ = o.matrix_basis
    xs, ys, zs = [], [], []
    for v in me.vertices:
        w = M_ @ v.co
        xs.append(w[0])
        ys.append(w[1])
        zs.append(w[2])
    return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))


def kurulum_odasi_duvari():
    """u227: kurulum_sahne.py > oda_ciz AYNEN (ayni nesneler, ayni boylar: siva / kusak / soyulma deseni nesnenin kendi
    koordinatinda oldugu icin donusumden sonra da birebir ayni) cizilir; sonra yalniz arka duvara ait olanlar birakilir:
    arka duvar, yesil kusak (soyulmus lekeleriyle), cizgisi, uc parca supurgelik, sol duvarin koseye yakin kusak / cizgi /
    supurgelik parcalari, elektrik borusu ve kelepceleri, buat, inen boru ve anahtar, priz ve masa lambasinin kablosu,
    bisiklet pompasi, duvar dibindeki iki koli. Atilanlar (bu sahnede kendi esleri var ya da kadrajda yeri yok): zemin ve
    derzleri, tavan, kameranin arkasindaki duvar, sag duvar, sol duvarin govdesi ve kapi kasasi / citalari."""
    n0 = len(OBJS)
    oda_ciz()
    kok_kapat()
    sil = []
    for o in list(OBJS[n0:]):
        if o.parent is not None:
            continue
        k = _yerel_sinir(o)
        if k is None:
            continue
        x0, x1, y0, y1, z0, z1 = k
        if z1 <= 0.002 or z0 >= 2.95 or y1 < -1.0 or x1 <= -3.6 + 1e-4 or x0 >= 4.2 - 1e-4:
            sil.append(o)
    for o in sil:
        try:
            OBJS.remove(o)
        except ValueError:
            pass
        try:
            _MADE['objects'].remove(o)
        except ValueError:
            pass
        try:
            bpy.data.objects.remove(o, do_unlink=True)
        except Exception:
            pass
    log("kurulum odasi: %d nesne birakildi, %d atildi" % (len(OBJS) - n0, len(sil)))


def kapi_yani_ciz():
    """Kepengin solunda duvar dibinde ust uste etiketli koliler."""
    koli(-0.05, -0.26, 0.0, 0.46, 0.36, 0.34, '#B48A58', 0.06, True, '#C9B58C', True)
    koli(-0.07, -0.25, 0.345, 0.34, 0.28, 0.24, '#A87E50', -0.14)
    koli(-0.05, -0.24, 0.59, 0.24, 0.20, 0.14, '#C09A68', 0.22)


# ------------------------------------------------------------------ floresan armatur
def floresan_ciz():
    """Atolye tipi floresan (odul duvarindakilerin aynisi dil): beyaz sac govde, yansitici kanatlar, altinda ciplak tup (isik
    yayar) ve duylar, duvara iki galvaniz kol; altinda sicak beyaz, ince uzun alan isigi (ortadaki duvari hafifce yikar)."""
    sac = sac_boya('#D3D5CF', 0.34, 0.15)
    yan = sac_boya('#ECEDE8', 0.26, 0.05)
    box((FL_BOY + 0.04, 0.07, 0.045), sac, (FL_X, FL_Y, FL_Z + 0.03), bevel=0.004)
    for s in (-1, 1):
        box((FL_BOY + 0.02, 0.05, 0.0015), yan, (FL_X, FL_Y + s * 0.05, FL_Z + 0.004), rot=(s * 0.55, 0, 0), bevel=0.0)
    for s in (-1, 1):
        box((0.004, 0.14, 0.06), sac, (FL_X + s * (FL_BOY / 2.0 + 0.02), FL_Y, FL_Z + 0.02), bevel=0.0015)
        box((0.02, 0.016, 0.02), duz('#2B2420', 0.32), (FL_X + s * (FL_BOY / 2.0 - 0.01), FL_Y, FL_Z - 0.022), bevel=0.003)
        boru((FL_X + s * FL_BOY * 0.33, -0.004, FL_Z + 0.03), (FL_X + s * FL_BOY * 0.33, FL_Y + 0.03, FL_Z + 0.03), 0.006, metal('#9A9DA1', 0.45), segs=10)
    yanik = M('#FFF6E8', 0.3, 0.0, float(AYAR['floresan']))
    sonuk = M('#DADDDB', 0.28, 0.0)
    tup = cyl(0.013, FL_BOY - 0.04, yanik, (FL_X, FL_Y, FL_Z - 0.022), axis='X', bevel=0.0, segs=20)
    for s in (-1, 1):
        cyl(0.0136, 0.016, metal('#C6CACF', 0.3), (FL_X + s * (FL_BOY / 2.0 - 0.028), FL_Y, FL_Z - 0.022), axis='X', bevel=0.0, segs=20)
    lo = isik('AREA', "Am_floresan", (FL_X, FL_Y - 0.02, FL_Z - 0.05), (FL_X, -1.2, 0.6), float(AYAR['floresan_isik']), (1.0, 0.96, 0.90),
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
def garaj_hacim_mat(yogunluk):
    """Havadaki toz (kurulum_sahne.py > hacim_mat'in bu sahnedeki hali): daha az ileri sacilma (AYAR toz_yon) ve hafif sicak
    ton. Gunes kepenkten kameraya dogru girdigi icin kurulumdaki 0.45 anizotropi huzmeyi beyaz bir perdeye ceviriyordu."""
    m = hacim_mat(yogunluk)
    try:
        for n in m.node_tree.nodes:
            if n.bl_idname == "ShaderNodeVolumeScatter":
                n.inputs["Anisotropy"].default_value = float(AYAR.get('toz_yon', 0.15))
                n.inputs["Color"].default_value = (1.0, 0.95, 0.88, 1.0)
    except Exception as e:
        log("toz hacmi ayarlanamadi (kurulumdaki degerlerle):", e)
    return m


def omuz_uygula(renk, np):
    """Parlak uclari yumusak sikistirir (isik yamalari): pikselin en parlak kanali AYAR yama_omuz'u (k) gecince
    k + (1 - k) * (1 - exp(-(m - k) / (1 - k))) egrisine oturur (m = 1 -> k + 0.63 (1 - k)); renk tonu korunur (uc kanal ayni
    oranla). k'nin altindaki pikseller AYNEN kalir: yamanin sahneyle birlestigi kenarlar degismez, dikis olmaz."""
    k = float(AYAR.get('yama_omuz', 1.0))
    if k >= 0.999:
        return renk
    m = renk.max(axis=2, keepdims=True)
    yeni = k + (1.0 - k) * (1.0 - np.exp(-np.maximum(m - k, 0.0) / (1.0 - k)))
    oran = np.where(m > k, yeni / np.maximum(m, 1e-6), 1.0)
    return (renk * oran).astype(renk.dtype)


def garaj_isiklari_kur():
    """Kurulum sahnesinin dili: sicak ampul ve calisma lambasi havuzlari (kendi fonksiyonlarinda), kepenk araligindan alcak,
    sicak aksam gunesi (betonda kameraya dogru uzanan iz), aralikta gunesli kaldirimdan yansiyan sicak dolgu, kamera tarafindan
    cok hafif ilik dolgu; havada toz (gunes huzmesi gorunur; maskelerde ve yamalarda gizlenir)."""
    g = gunes_yonu()
    gl = isik('SUN', "Am_gunes", (2.0, 8.0, 3.0), None, float(AYAR['gunes']), (1.0, 0.62, 0.34), angle=math.radians(1.5))
    gl.rotation_euler = g.to_track_quat('-Z', 'Y').to_euler()
    lk = isik('AREA', "Am_kapi", ((KAPI_X0 + KAPI_X1) / 2.0, 0.5, 0.6), (0.3, -3.0, 0.8), float(AYAR['kapi']), (1.0, 0.72, 0.48),
              shape='RECTANGLE', size=KAPI_X1 - KAPI_X0, size_y=0.9)
    ld = isik('AREA', "Am_dolgu", (KAM_X, ODA_Y_ON + 0.4, 2.4), (0.8, -1.5, 1.2), float(AYAR['dolgu']), (1.0, 0.92, 0.82), shape='RECTANGLE', size=5.0, size_y=2.5)
    DIS['gunes'], DIS['kapi'] = gl, lk
    # Okunurluk dolgulari (sahnenin havasini bozmayacak kadar hafif; butun varyantlarda ayni: taban ve yamalar tutarli).
    # Bisiklet: kameranin solundan ve yukaridan, hafif sicak notr; kadro, catal, diskler ve aktarici secilsin (kamera tarafindan
    # geldigi icin kadronun gorunen yuzunu aydinlatir, duvara dusen golgesi arkada kalir).
    # Mont: sag yan duvardaki askiya, odanin icinden; dar tutuldu (tabelaya ve masaya tasmasin).
    ekler = []
    bm_ = (GARAJ_BIS_YER[0] + 0.52 * math.cos(math.radians(GARAJ_BIS_YON)), GARAJ_BIS_YER[1] + 0.52 * math.sin(math.radians(GARAJ_BIS_YON)), 0.55)
    if float(AYAR.get('bis_dolgu', 0.0)) > 0:
        ekler.append(isik('AREA', "Am_bis_dolgu", (bm_[0] - 1.1, bm_[1] - 2.6, 2.3), bm_, float(AYAR['bis_dolgu']), (1.0, 0.93, 0.84),
                          shape='RECTANGLE', size=1.6, size_y=1.0))
    if float(AYAR.get('mont_dolgu', 0.0)) > 0:
        mm = kurulum_noktasi((-2.62, -0.16, 1.42))
        ekler.append(isik('AREA', "Am_mont_dolgu", (mm[0] - 1.5, mm[1] - 1.2, 1.9), mm, float(AYAR['mont_dolgu']), (1.0, 0.94, 0.86),
                          shape='RECTANGLE', size=0.45, size_y=0.6))
    for o in ekler:
        try:
            o.visible_camera = False
        except Exception:
            pass
    for o in (lk, ld):
        try:
            o.visible_camera = False
        except Exception:
            pass
    if float(AYAR.get('toz', 0.0)) > 0:
        try:
            h = kutu(ODA_X0 + 0.35, ODA_X1 - 0.35, ODA_Y_ON + 0.35, -0.35, 0.35, 2.65, garaj_hacim_mat(float(AYAR['toz'])), bevel=0.0)
            h.name = "Am_hacim"
            HACIM.append(h)
        except Exception as e:
            log("toz hacmi kurulamadi:", e)


# ------------------------------------------------------------------ u227: gercek zamanli isik (gunun saati ve yagmur)
# Ana menu oyuncunun saatine gore degisir (UiAnaMenuGaraj.cs > AnaMenuIsik). Her biri icin tam sahne cizilmez:
#   garaj.png    TABAN: yalniz ic lambalar (ampul, calisma ve masa lambasi, floresan), disarisi karanlik ve gunessiz.
#   garaj_isik_<kod>.png  her varyant icin AYNI dikdortgen (kepenk araligi, gunes izi ve kapi cevresi; isik_yama_alani):
#                kurulumdaki fark yontemiyle yama = taban + (varyant - taban) (ikisi ayni az ornekle, ayni tohumla; toz
#                hacmi acik: huzme gorunur), kenarlari yumusak saydam. Arayuz o anki varyantin yamasini tabanin ustune koyar,
#                degisince yumusakca gecer.
# Varyantlar: sabah (serin, gunes kepenge vurmaz, acik gok), ogle (yuksek gunes, kisa iz), ikindi (alcak sicak gunes, uzun iz),
# aksam (mavi saat: gok koyu mavi, sokak lambalari ve vitrin yanar), gece (karanlik, sodyum lamba, vitrin ve neon), yagmur
# (gunduz: gri, gunessiz, islak sokak ve birikintiler, esikte su), yagmur_gece (karanlik islak sokak, lamba yansimalari).
# kar (gunduz: karla kapli kaldirim ve bordur, yol kenarinda kar yiginlari, arabada ve babalarda kar, yagan kar, soguk
# mavi-beyaz isik; yol islak / koyu), kar_gece (ayni sokak sodyum lamba, vitrin ve neonla).
# u-detay (isik huzmeleri cok patliyordu): gunes ogle 4.6 -> 3.1, ikindi 3.6 -> 2.5; gok gucu ve kapi dolgusu ~%30 kisildi
# (sabah 0.75 / 28 -> 0.55 / 19, ogle 0.6 / 20 -> 0.45 / 13, ikindi 0.35 / 16 -> 0.30 / 11, yagmur 0.45 / 14 -> 0.38 / 11,
# kar 0.70 / 24 -> 0.52 / 17); toz hacmi 0.02 -> 0.008 ve daha az ileri sacilma (AYAR toz, toz_yon); yamalarda parlak uclar
# yumusak sikistirilir (AYAR yama_omuz). Karanlik varyantlar (aksam, gece, yagmur_gece, kar_gece) ayni.
VARYANT_SIRA = ("sabah", "ogle", "ikindi", "aksam", "gece", "yagmur", "yagmur_gece", "kar", "kar_gece")
VARYANT = {
    #            gunes (W/m2), yukseklik, yon, renk          gok renk, guc            kapi dolgusu (W), renk     sokak lambasi, vitrin, neon, islak
    "ic":          dict(gunes=0.0, yuk=11.0, yon=32.0, gr=(1.0, 0.62, 0.34), gok=(0.55, 0.62, 0.80), gg=0.03, kapi=0.0, kr=(1.0, 0.8, 0.6), lamba=0.0, vitrin=0.6, neon=0.0, islak=False),
    "sabah":       dict(gunes=0.0, yuk=20.0, yon=32.0, gr=(1.0, 0.9, 0.8), gok=(0.72, 0.84, 1.0), gg=0.55, kapi=19.0, kr=(0.80, 0.88, 1.0), lamba=0.0, vitrin=0.4, neon=0.0, islak=False),
    "ogle":        dict(gunes=3.1, yuk=50.0, yon=18.0, gr=(1.0, 0.96, 0.90), gok=(0.70, 0.82, 1.0), gg=0.45, kapi=13.0, kr=(1.0, 0.96, 0.9), lamba=0.0, vitrin=0.4, neon=0.0, islak=False),
    "ikindi":      dict(gunes=2.5, yuk=11.0, yon=32.0, gr=(1.0, 0.62, 0.34), gok=(1.0, 0.70, 0.50), gg=0.30, kapi=11.0, kr=(1.0, 0.72, 0.48), lamba=0.0, vitrin=3.0, neon=0.0, islak=False),
    "aksam":       dict(gunes=0.0, yuk=11.0, yon=32.0, gr=(1.0, 0.6, 0.3), gok=(0.22, 0.32, 0.70), gg=0.35, kapi=7.0, kr=(0.45, 0.55, 1.0), lamba=160.0, vitrin=4.5, neon=5.0, islak=False),
    "gece":        dict(gunes=0.0, yuk=11.0, yon=32.0, gr=(1.0, 0.6, 0.3), gok=(0.03, 0.04, 0.08), gg=0.05, kapi=0.0, kr=(1.0, 0.7, 0.4), lamba=240.0, vitrin=5.0, neon=8.0, islak=False),
    "yagmur":      dict(gunes=0.0, yuk=30.0, yon=32.0, gr=(1.0, 1.0, 1.0), gok=(0.60, 0.63, 0.68), gg=0.38, kapi=11.0, kr=(0.78, 0.82, 0.88), lamba=0.0, vitrin=1.5, neon=0.0, islak=True),
    "yagmur_gece": dict(gunes=0.0, yuk=11.0, yon=32.0, gr=(1.0, 0.6, 0.3), gok=(0.03, 0.035, 0.05), gg=0.05, kapi=0.0, kr=(1.0, 0.7, 0.4), lamba=240.0, vitrin=5.0, neon=8.0, islak=True),
    "kar":         dict(gunes=0.0, yuk=30.0, yon=32.0, gr=(1.0, 1.0, 1.0), gok=(0.82, 0.88, 0.98), gg=0.52, kapi=17.0, kr=(0.84, 0.91, 1.0), lamba=0.0, vitrin=2.0, neon=0.0, islak=False, kar=True),
    "kar_gece":    dict(gunes=0.0, yuk=11.0, yon=32.0, gr=(1.0, 0.6, 0.3), gok=(0.05, 0.06, 0.10), gg=0.10, kapi=3.0, kr=(1.0, 0.82, 0.62), lamba=240.0, vitrin=5.0, neon=8.0, islak=False, kar=True),
}
DIS = {}    # varyant_uygula'nin degistirdigi nesneler: gunes, kapi, bg (dunya), lambalar, vitrin / neon malzemesi, islak, su, kar


def islak_mat(renk, ad):
    """Islak yuzey (yagmurda asfalt / kaldirim): koyu, cok parlak, ince su kaplamasi; gurultuyle yer yer daha da islak."""
    def kur(nt, b, col):
        v = _koord(nt, (1.0, 1.0, 1.0), rastgele=False)
        g = _aralik(nt, _gurultu(nt, v, 1.6, 4.0, 0.6), 0.35, 0.65, 0.0, 1.0)
        _bag(nt, _karistir(nt, g, _ton(col, 0.75), _ton(col, 1.0)), b.inputs["Base Color"])
        _bag(nt, _aralik(nt, g, 0.0, 1.0, 0.04, 0.22), b.inputs["Roughness"])
    return _mat(('am_islak', renk), ad, renk, 0.1, kur, kaplama=0.8, yansima=0.6)


def kar_mat():
    """Taze kar: beyaz (hafif mavi), mat, yumusak dalgali yuzey."""
    def kur(nt, b, col):
        v = _koord(nt, (1.0, 1.0, 1.0), rastgele=False)
        g = _aralik(nt, _gurultu(nt, v, 2.2, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0)
        _bag(nt, _karistir(nt, g, _ton(col, 0.90), _ton(col, 1.0)), b.inputs["Base Color"])
        _kabartma(nt, b, g, 0.5, 0.02)
    return _mat(('am_kar',), "Am_kar", '#EEF3FA', 0.6, kur, yansima=0.4, sheen=0.3)


def kar_ciz():
    """Kar varyantlarinin nesneleri (oburlerinde gizli; DIS['kar']): yol kenarlarinda kar yiginlari, esikte ince birikinti,
    babalarda ve arabada kar, havada yagan kar taneleri (tek ag; alan derinligiyle bulanir)."""
    km = kar_mat()
    liste = []
    # yol kenarlari (bordur diplerinde kurenmis kar) ve kaldirimdaki ortu (kaldirimin malzemesi de kara doner: varyant_uygula)
    liste.append(kutu(-6.0, 9.0, 2.70, 3.45, -0.16, -0.02, km, bevel=0.06))
    liste.append(kutu(-6.0, 9.0, 10.15, 10.86, -0.16, -0.02, km, bevel=0.06))
    for (x, y, rx, ry, rz) in ((KAPI_X0 + 0.7, 0.22, 0.75, 0.26, 0.035), (KAPI_X1 - 0.6, 0.30, 0.55, 0.22, 0.03),
                               (KAPI_X0 - 0.4, 1.3, 0.9, 0.5, 0.05), (KAPI_X1 + 0.3, 1.9, 0.8, 0.45, 0.05)):
        liste.append(sph(1.0, km, (x, y, 0.0), scale=(rx, ry, rz)))                # esikte ve kaldirimda alcak tumsekler
    for x in (KAPI_X0 + 0.4, KAPI_X1 - 0.35):                                      # babalarin tepesi
        liste.append(sph(0.07, km, (x, 1.9, 0.815), scale=(1.0, 1.0, 0.55)))
    y, zy = 9.6, -0.14                                                             # araba (disari_ciz ile ayni yer)
    liste.append(box((2.1, 1.5, 0.07), km, (1.7, y, zy + 1.41 + 0.03), bevel=0.03, seg=3))
    liste.append(box((1.0, 1.6, 0.05), km, (3.35, y, zy + 0.93 + 0.02), bevel=0.02, seg=3))
    liste.append(box((0.6, 1.6, 0.05), km, (0.25, y, zy + 0.93 + 0.02), bevel=0.02, seg=3))
    # yagan kar: kucuk kureler, sokagin hacminde rastgele (tohum sabit: her calismada ayni)
    rr = random.Random(2271)
    bm = bmesh.new()
    for _ in range(900):
        p = (rr.uniform(-5.0, 8.0), rr.uniform(0.45, 12.6), rr.uniform(0.02, 3.3))
        r = rr.uniform(0.006, 0.014)
        try:
            bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r, matrix=Matrix.Translation(p))
        except TypeError:
            bmesh.ops.create_icosphere(bm, subdivisions=1, diameter=r, matrix=Matrix.Translation(p))   # eski Blender
    liste.append(finish(bm, "Am_kar_tane", km, (0, 0, 0), (0, 0, 0), 0.0, wn=False))
    for o in liste:
        golgesiz(o)
        o.hide_render = True
    DIS['kar'] = liste


def emisyon_ayarla(mat, guc):
    try:
        b = mat.node_tree.nodes.get("Principled BSDF")
        set_in(b, ("Emission Strength",), float(guc))
    except Exception as e:
        log("emisyon ayarlanamadi:", e)


def disari_varyant_ciz():
    """disari_ciz'e ek: kaldirim / asfalt nesnelerinin islak malzemeleri, gorunmeyen sokak lambalarinin isiklari (ustte, kadraj
    disinda; kaldirimda isik havuzu), vitrinin altinda neon serit, yagmurda sokakta ve esikte su birikintileri (yagmur disinda
    gizli)."""
    for o in list(OBJS):
        if o.parent is not None or not getattr(o, 'data', None) or not hasattr(o.data, 'materials') or not o.data.materials:
            continue
        m = o.data.materials[0]
        if m is None:
            continue
        # (nesne, kuru, islak, karli): karda asfalt islak / koyu kalir (karli = None), kaldirim ve bordur kara doner
        if m.name.startswith("Am_asfalt"):
            DIS.setdefault('islak', []).append((o, m, islak_mat('#1E1C1B', "Am_asfalt_islak"), None))
        elif m.name.startswith("Am_kaldirim"):
            DIS.setdefault('islak', []).append((o, m, islak_mat('#6E6860', "Am_kaldirim_islak"), kar_mat()))
        elif m.name.startswith("Am_bordur"):
            DIS.setdefault('islak', []).append((o, m, m, kar_mat()))
    DIS['lambalar'] = []
    for (x, y) in ((KAPI_X0 - 1.5, 1.2), (KAPI_X1 + 2.0, 11.6)):
        lo = isik('SPOT', "Am_sokak_lambasi", (x, y, 5.2), (x + 0.3, y, 0.0), 0.0, (1.0, 0.72, 0.42),
                  spot_size=math.radians(110), spot_blend=0.6, shadow_soft_size=0.15)
        DIS['lambalar'].append(lo)
    neon = M('#FF4FA8', 0.3, 0.0, 1.0)
    neon2 = M('#3FE0FF', 0.3, 0.0, 1.0)
    golgesiz(kutu(-1.0, 1.4, 12.93, 12.95, 0.52, 0.55, neon, bevel=0.0))
    golgesiz(kutu(2.2, 5.1, 12.93, 12.95, 0.52, 0.55, neon2, bevel=0.0))
    DIS['neon'] = [neon, neon2]
    DIS['su'] = []
    for (x, y, R) in ((1.2, 1.4, 0.45), (2.4, 4.5, 0.7), (0.3, 8.0, 0.9), (1.6, 12.0, 0.5), (KAPI_X0 + 0.9, 0.12, 0.30)):
        bm = bmesh.new()
        bmesh.ops.create_circle(bm, cap_ends=True, cap_tris=False, segments=48, radius=1.08 * R)
        zz = -0.137 if 2.8 < y < 10.8 else (0.0055 if y < 0.31 else 0.0012)
        ob = finish(bm, "Am_su", leke_mat('#0E0F11', R, 0.95), (x, y, zz), (0, 0, x * 1.7), 0.0)
        try:
            ob.visible_shadow = False
        except Exception:
            pass
        ob.hide_render = True
        DIS['su'].append(ob)


def varyant_uygula(kod):
    """Gunes, gok, kapi dolgusu, sokak lambalari, vitrin ve neon, islak sokak ve su birikintileri: VARYANT[kod]."""
    global GUNES_YUK, GUNES_YON
    v = VARYANT[kod]
    GUNES_YUK, GUNES_YON = v['yuk'], v['yon']
    g = DIS.get('gunes')
    if g is not None:
        g.data.energy = v['gunes']
        g.data.color = v['gr']
        g.hide_render = v['gunes'] <= 0.0
        g.rotation_euler = gunes_yonu().to_track_quat('-Z', 'Y').to_euler()
    k = DIS.get('kapi')
    if k is not None:
        k.data.energy = v['kapi']
        k.data.color = v['kr']
    bg = DIS.get('bg')
    if bg is not None:
        bg.inputs[0].default_value = (*v['gok'], 1.0)
        bg.inputs[1].default_value = v['gg']
    for lo in DIS.get('lambalar', []):
        lo.data.energy = v['lamba']
    if DIS.get('vitrin') is not None:
        emisyon_ayarla(DIS['vitrin'], v['vitrin'])
    for m in DIS.get('neon', []):
        emisyon_ayarla(m, v['neon'])
    kar = bool(v.get('kar', False))
    for (o, kuru, islak, karli) in DIS.get('islak', []):
        if kar:
            o.data.materials[0] = karli if karli is not None else islak
        else:
            o.data.materials[0] = islak if v['islak'] else kuru
    for o in DIS.get('su', []):
        o.hide_render = not v['islak']
    for o in DIS.get('kar', []):
        o.hide_render = not kar


def isik_yama_alani(px_x, px_y):
    """Varyantlarin degistirdigi bolge (piksel, sol ustten): kepenk araligi ve cevresi, ogle ve ikindi gunesinin zemindeki izi,
    kapinin onundeki zemin. Butun varyant yamalari ayni dikdortgende."""
    zu = KEPENK_ALT + 0.6                         # kepengin alt kenarinin biraz ustu (ic yuzu disaridan isik almaz)
    kose = [(KAPI_X0 - 0.3, -0.05, 0.0), (KAPI_X1 + 0.3, -0.05, 0.0), (KAPI_X0 - 0.3, -0.05, zu), (KAPI_X1 + 0.3, -0.05, zu)]
    nokta = list(kose)
    for kod in ("ikindi", "ogle"):
        v = VARYANT[kod]
        for p in kose[:2] + [(KAPI_X0, -0.05, KEPENK_ALT), (KAPI_X1, -0.05, KEPENK_ALT)]:
            nokta.append(huzme_ucu(p, -3.5, v['yuk'], v['yon']))
    nokta += [(KAPI_X0 - 1.6, -3.0, 0.0), (KAPI_X1, -1.5, 0.0)]
    k = _uv_kutu(nokta)
    pay = 0.04
    x0, y0 = int(math.floor(max(0.0, k[0] - pay) * px_x)), int(math.floor(max(0.0, k[1] - pay) * px_y))
    x1, y1 = int(math.ceil(min(1.0, k[2] + pay) * px_x)), int(math.ceil(min(1.0, k[3] + pay) * px_y))
    return (x0, y0, x1, y1)


def isik_yamalari_ciz(sahne, px_x, px_y, ornek, kodlar=None):
    """Taban (ic) ve her varyant ayni dikdortgende ve ayni az ornekle (toz hacmi acik); yama = sahne + (varyant - taban).
    kodlar: yalniz bu varyantlar (None: hepsi, VARYANT_SIRA). sahne: garaj.png (tam calismada az once cizilen, KURYE_GARAJ_SADECE'de
    diskteki): iki durumda da ayni taban, ayni hesap. -> (dikdortgen, yazilan varyant kodlari)"""
    import numpy as np
    alan = isik_yama_alani(px_x, px_y)
    yazilan = []
    t0 = time.time()
    varyant_uygula("ic")
    y_taban = os.path.join(OUT_DIR, "isik_taban.png")
    ciz(y_taban, px_x, px_y, ornek, alan)
    k0 = _oku(y_taban)
    taban = _kirp(sahne, alan, sahne.shape[0])
    for kod in (VARYANT_SIRA if kodlar is None else kodlar):
        try:
            varyant_uygula(kod)
            yk = os.path.join(OUT_DIR, "isik_%s.png" % kod)
            ciz(yk, px_x, px_y, ornek, alan)
            k1 = _oku(yk)
            hh, ww = min(taban.shape[0], k0.shape[0], k1.shape[0]), min(taban.shape[1], k0.shape[1], k1.shape[1])
            renk = np.clip(taban[:hh, :ww, :3] + (k1[:hh, :ww, :3] - k0[:hh, :ww, :3]), 0.0, 1.0)
            renk = omuz_uygula(renk, np)     # beyaz patlama olmasin (taban zaten los: yalniz disaridan gelen isik sikisir)
            n = yama_yaz(renk, os.path.join(CIKTI, "%s_isik_%s.png" % (ONEK, kod)), yumusak=max(12, int(60 * px_x / 1920)))
            yazilan.append(kod)
            log("isik yamasi", kod, "%.2f MB" % (n / 1048576.0))
        except Exception:
            log("HATA isik yamasi", kod, "(atlandi)\n" + traceback.format_exc())
    varyant_uygula("ic")
    log("isik yamalari %.0f sn" % (time.time() - t0), alan)
    return alan, yazilan


def resim_boyu(yol):
    """PNG'nin boyu (genislik, yukseklik); okunamazsa None."""
    try:
        img = bpy.data.images.load(yol)
        try:
            return int(img.size[0]), int(img.size[1])
        finally:
            bpy.data.images.remove(img)
    except Exception:
        return None


def yerlesim_varyant_ekle(alan, yazilan, px_x, px_y):
    """KURYE_GARAJ_SADECE: garaj_yerlesim.json'un geri kalanina dokunmadan isikVaryantlar'a yeni kodlari ekler. Dosyadaki isik
    dikdortgeni bu calismaninkiyle ayni olmali (ayni betik, ayni boy); yoksa (eski dosya) yazilir, farkliysa uyarilir."""
    yol = os.path.join(CIKTI, ONEK + "_yerlesim.json")
    try:
        with open(yol, "r", encoding="utf-8") as fh:
            veri = json.load(fh)
    except Exception:
        log("HATA: %s okunamadi; yamalar yazildi ama yerlesime eklenemedi (once tam uretim calismali)" % yol)
        return
    yeni = _alan((alan[0] / float(px_x), alan[1] / float(px_y), alan[2] / float(px_x), alan[3] / float(px_y)))
    eski = veri.get("isik") or {}
    try:
        gecerli = float(eski.get("x1", 0)) > float(eski.get("x0", 0)) and float(eski.get("y1", 0)) > float(eski.get("y0", 0))
    except Exception:
        gecerli = False
    if not gecerli:
        veri["isik"] = yeni
    elif any(abs(float(eski.get(k, 0)) - float(yeni[k])) > 0.002 for k in ("x0", "y0", "x1", "y1")):
        log("UYARI: yerlesimdeki isik dikdortgeni", eski, "bu calismaninkinden farkli", yeni,
            "- oburleriyle ayni yere otursun diye tam uretimi yeniden calistir")
    kodlar = list(veri.get("isikVaryantlar") or [])
    for kod in yazilan:
        if kod not in kodlar:
            kodlar.append(kod)
    veri["isikVaryantlar"] = kodlar
    with open(yol, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(veri, fh, indent=2)
        fh.write("\n")
    log("yerlesim guncellendi (isikVaryantlar)", kodlar)


def sadece_yamalar_ciz(kodlar, px_x, px_y, ornek):
    """KURYE_GARAJ_SADECE: taban ve katmanlar cizilmez; diskteki garaj.png uzerine yalniz verilen varyantlarin yamalari."""
    sahne_yol = os.path.join(CIKTI, ONEK + ".png")
    sahne = _oku(sahne_yol)
    if sahne.shape[1] != px_x or sahne.shape[0] != px_y:
        log("HATA: %s boyu %dx%d, beklenen %dx%d; yamalar cizilmedi" % (sahne_yol, sahne.shape[1], sahne.shape[0], px_x, px_y))
        return
    ok_i = max(16, int(AYAR['ornek_isik']) * ornek // max(1, int(AYAR['ornek'])))
    alan, yazilan = isik_yamalari_ciz(sahne, px_x, px_y, ok_i, kodlar)
    if yazilan:
        yerlesim_varyant_ekle(alan, yazilan, px_x, px_y)
    log("ok yalniz yamalar", yazilan)


# ------------------------------------------------------------------ resimdeki yerler
def huzme_ucu(p, y_sinir=-3.5, yuk=None, yon=None):
    """Gunes isini p'den (kepenk araliginda) iceri: zemine ya da y_sinir'a (kadrajin alt kenari civari) ulastigi nokta."""
    g = gunes_yonu(yuk, yon)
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


def katman_yolu(kod):
    """Sirket rengi katmaninin dosyasi (garaj_katman_<kod>.png)."""
    return os.path.join(CIKTI, "%s_katman_%s.png" % (ONEK, kod))


def tabela_veri(sahne):
    """Kurulum tabelasinin (kurulum_sahne.py > TABELA, yuzu TABELA_Y) bu sahnedeki resim koseleri: a sol ust, b sag ust, c sag alt,
    d sol alt (tabelanin onunde durana gore; kurulum ekraninda resimde gorunduğu gibi). Arayuz sirketin logosunu ve adini bu
    dortgene perspektifle yazar. oran: tabelanin eni / boyu (metre). r, g, b: levhanin isigi (sahnede tabela ortasinin medyani x
    ana katmanin kazanci; yazi renkleri bununla carpilir)."""
    T = TABELA
    kos = [kurulum_noktasi((T['x0'], TABELA_Y, T['z1'])), kurulum_noktasi((T['x1'], TABELA_Y, T['z1'])),
           kurulum_noktasi((T['x1'], TABELA_Y, T['z0'])), kurulum_noktasi((T['x0'], TABELA_Y, T['z0']))]
    uv = [resimde(*p) for p in kos]
    isik = [1.0, 1.0, 1.0]
    if sahne is not None:
        try:
            import numpy as np
            h, w = sahne.shape[0], sahne.shape[1]
            cu, cv = sum(p[0] for p in uv) / 4.0, sum(p[1] for p in uv) / 4.0
            yr = max(1, int(0.18 * abs(uv[3][1] - uv[0][1]) * h))
            x_, y_ = int(cu * w), int(cv * h)
            parca = sahne[max(0, h - 1 - y_ - yr):h - y_ + yr, max(0, x_ - 3 * yr):x_ + 3 * yr + 1, :3]
            if parca.size:
                kaz = KAZANC.get(ONEK + "_katman_ana.png", 1.0)
                isik = [round(float(min(1.0, np.median(parca[:, :, k]) * kaz)), 4) for k in range(3)]
        except Exception:
            log("HATA tabela isigi\n" + traceback.format_exc())
    v = {}
    for ad, (u_, v_) in zip("abcd", uv):
        v[ad + "x"], v[ad + "y"] = round(u_, 5), round(v_, 5)
    v["oran"] = round((T['x1'] - T['x0']) / max(1e-4, T['z1'] - T['z0']), 4)
    v["r"], v["g"], v["b"] = isik
    return v


def takvim_guncelle(yol):
    """Yalniz-yerlesim kipi (render yok): diskteki yerlesim dosyasinin takvim kaydinin YERINI (koseler, bolgeler) yeniden yazar;
    kagidin isigi (r, g, b) render'dan olculdugu icin eski kayittan kalir (yoksa 1)."""
    try:
        with open(yol, "r", encoding="utf-8") as fh:
            veri = json.load(fh)
        eski = veri.get("takvim") or {}
        yeni = takvim_veri(None)
        for k in ("r", "g", "b"):
            if k in eski:
                yeni[k] = eski[k]
        veri["takvim"] = yeni
        with open(yol, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(veri, fh, indent=2)
            fh.write("\n")
        log("yerlesim guncellendi (takvim)")
    except Exception:
        log("HATA takvim yerlesimi\n" + traceback.format_exc())


# kurulum_sahne.py'deki adlarin (kurulum yerlesimi) yerine gecer: bu sahnenin yerlesim surumu ve aciklamasi
YERLESIM_SURUM = 6
YERLESIM_ACIKLAMA = (
    "Ana menu garaj sahnesinin yerlesimi. Tools/Blender/ana_menu_garaj.py YAZAR (elle degistirme), UiAnaMenuGaraj.cs okur. "
    "Koordinatlar garaj.png'ye gore 0-1 (x saga, y asagi; sol ust 0,0). katmanlar: sirket rengine boyanan saydam PNG'ler "
    "(garaj_katman_<kod>.png; renk 0 = ana, 1 = ikincil). floresan: garaj_floresan.png'nin (floresan sonukken) yeri; "
    "floresanTup: tupun yeri (parilti). kapi: kepenk araligi. huzme: gunes huzmesinin alani; ax, ay -> bx, by huzmenin "
    "ekseni, genislik yari eni (resim genisliginin orani). hizaX / hizaY: pencere orani resimden farkliyken tasan "
    "kismin ne kadari soldan / ustten kirpilir (0-1). armalar: basili armalar (canta on / yan, mont gogsu); arayuz son oyunun "
    "sirket simgesini / harfini yazar: cx, cy merkez, ux, uy merkezden sag kenar ortasina, vx, vy merkezden alt kenar ortasina, "
    "r, g, b armanin isigi (simge rengi ana renk x bu isik). yazilar: sirket adinin kumasa basildigi duz bolgeler (canta on "
    "cebi ve sag yani, mont gogsu); ayni alanlar + oran (bolgenin eni / boyu, metre); r, g, b kumasin (ana katman) isigi; "
    "arayuz kameraya cok yan duran bolgedeki adi gostermez. yazilar > mont_alt: montta adin altindaki kucuk sabit satir "
    "(arayuz sirket adini degil o satiri yazar). "
    "takvim: duvar takviminin sayfasi (render'da BOS; arayuz gercek tarihi cizer: UiAnaMenuTakvim.cs): resim koseleri a sol ust, "
    "b sag ust, c sag alt, d sol alt; oran eni / boyu; gorsel / baslik / izgara: sayfanin icindeki bolgeler (sayfaya gore 0-1, "
    "y ustten: ayin resmi, ay ve yil satiri, gun adlari + gun izgarasi); r, g, b kagidin isigi. "
    "tabela: kurulum ekranindaki sirket tabelasinin (sag yan "
    "duvarda) resim koseleri a sol ust, b sag ust, c sag alt, d sol alt; oran eni / boyu; r, g, b levhanin isigi. "
    "Arayuz son oyunun logosunu ve adini bu dortgene perspektifle yazar. saat: duvar saatinin kadrani (ibresiz cizilir; "
    "arayuz ibreleri gercek saate gore cizer): cx, cy merkez, ux, uy merkezden saat 3 kenarina, vx, vy saat 6 kenarina, "
    "r, g, b kadranin isigi. isik: gunun saati / yagmur yamalarinin "
    "(garaj_isik_<kod>.png) yeri; isikVaryantlar: yazilan kodlar (sabah, ogle, ikindi, aksam, gece, yagmur, "
    "yagmur_gece, kar, kar_gece). garaj.png yalniz ic lambalarla (taban); arayuz o anki varyantin yamasini ustune koyar.")


def garaj_yerlesim_yaz(px_x, px_y, katmanlar, fl_yama, sahne=None, isik=None):
    vi = VARYANT["ikindi"]
    a = ((KAPI_X0 + KAPI_X1) / 2.0, -0.05, KEPENK_ALT * 0.5)
    b = huzme_ucu(a, -3.5, vi['yuk'], vi['yon'])
    kose = [(KAPI_X0, -0.05, 0.0), (KAPI_X1, -0.05, 0.0), (KAPI_X0, -0.05, KEPENK_ALT), (KAPI_X1, -0.05, KEPENK_ALT)]
    huzme = _uv_kutu(kose + [huzme_ucu(p, -3.5, vi['yuk'], vi['yon']) for p in kose])
    au, av = resimde(*a)
    bu, bv = resimde(*b)
    ul, _ = resimde(KAPI_X0, -0.05, KEPENK_ALT * 0.5)
    ur, _ = resimde(KAPI_X1, -0.05, KEPENK_ALT * 0.5)
    tup = resim_kutusu([FLORESAN['tup']]) if FLORESAN else None
    k_alan = dict((kod, k) for kod, renk, k in katmanlar if k is not None)
    veri = {
        "aciklama": YERLESIM_ACIKLAMA,
        "surum": YERLESIM_SURUM,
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
        # armalar ve marka adi (kurulum_sahne.py > baski_kayitlari; yerlestir ile tasinmis dunya noktalari; isik katmanlardan)
        "armalar": baski_kayitlari(ARMALAR, px_x, px_y, katman_yolu, k_alan),
        "yazilar": baski_kayitlari(YAZILAR, px_x, px_y, katman_yolu, k_alan, yazi=True),
        "tabela": tabela_veri(sahne),
        "saat": saat_veri(sahne),
        "takvim": takvim_veri(sahne),
        "isik": _alan((isik[0][0] / float(px_x), isik[0][1] / float(px_y), isik[0][2] / float(px_x), isik[0][3] / float(px_y)))
                if isik and isik[1] else _alan((0, 0, 0, 0)),
        "isikVaryantlar": list(isik[1]) if isik else [],
        # kamera: arayuz odadaki noktalari (metre) resme bununla dusurur (UiAnaMenuCanli.cs; resimde ile ayni hesap)
        "kamera": {"x": KAM_X, "y": KAM_Y, "z": KAM_Z, "yaw": KAM_YAW, "tw": TW, "ust": A_UST},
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
    # KURYE_GARAJ_SADECE=kar,kar_gece: yalniz bu yamalar (taban ve katmanlar cizilmez; boy diskteki garaj.png'den)
    # KURYE_GARAJ_SADECE=yerlesim: render yok; yalniz aski ve canta kurulur, garaj_yerlesim.json'un armalar / yazilar dizileri yazilir
    istenen = [x.strip() for x in os.environ.get("KURYE_GARAJ_SADECE", "").split(",") if x.strip()]
    yalniz_yerlesim = "yerlesim" in istenen
    istenen = [x for x in istenen if x != "yerlesim"]
    sadece = [] if yalniz_yerlesim else [x for x in istenen if x in VARYANT and x != "ic"]
    if yalniz_yerlesim:
        istenen = []
        boy = resim_boyu(os.path.join(CIKTI, ONEK + ".png"))
        if boy is not None:
            px_x, px_y = boy
        log("YALNIZ YERLESIM (render yok); boy", px_x, px_y)
    if istenen and not sadece:
        log("HATA: KURYE_GARAJ_SADECE'de gecerli varyant yok:", istenen, "gecerliler:", VARYANT_SIRA)
        return
    if sadece:
        boy = resim_boyu(os.path.join(CIKTI, ONEK + ".png"))
        if boy is None:
            log("HATA: KURYE_GARAJ_SADECE icin once tam uretim calismali (%s.png yok)" % ONEK)
            return
        px_x, px_y = boy
        log("yalniz yamalar:", sadece, "boy (diskteki %s.png)" % ONEK, px_x, px_y)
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
        DIS['bg'] = bg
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
        cam.rotation_euler = (math.pi / 2, 0.0, -math.radians(KAM_YAW))   # u225: saga donuk (resimde ile ayni)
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
            ("disari (isik varyantlari)", disari_varyant_ciz, {}),
            ("disari (kar)", kar_ciz, {}),
            ("floresan", floresan_ciz, {}),
            # arka duvarin sol kismi: beyaz tahta, takvim, fis panosu (u219'daki cizimler 1.19 m saga), sigorta, aku, lastikler
            ("beyaz tahta", lambda: yerlestir(tahta_ciz, d=(ARKA_SOL_KAYMA, 0.0, 0.0)), {}),
            ("takvim", lambda: yerlestir(takvim_ciz, d=(ARKA_SOL_KAYMA, 0.0, 0.0)), {}),
            ("fis panosu", lambda: yerlestir(fis_panosu_ciz, d=(ARKA_SOL_KAYMA, 0.0, 0.0)), {}),
            ("arka sol", arka_sol_ciz, {}),
            ("kapi yani", kapi_yani_ciz, {}),
            # cay koseli celik raf: sol yan duvar icin kurulur, arka duvara dondurulur (x -3.40 .. -1.57, odaya donuk)
            ("raf", lambda: yerlestir(yan_raf_ciz, d=(-0.85, ODA_X0, 0.0), rz=-90.0), {}),
            # sag yan duvar: kurulum ekranindaki duvar, kurulum_sahne.py'nin kendi cizimleriyle (tek kati donusum)
            ("kurulum: oda (arka duvar ve esyalari)", lambda: kurulum_ciz(kurulum_odasi_duvari), {}),
            ("kurulum: tabela", lambda: kurulum_ciz(tabela_ciz), {}),
            ("kurulum: masa", lambda: kurulum_ciz(masa_ciz), {}),
            ("kurulum: pano", lambda: kurulum_ciz(pano_ciz), {}),
            ("kurulum: harita", lambda: kurulum_ciz(harita_ciz), {}),
            ("kurulum: aski", lambda: kurulum_ciz(aski_ciz), {}),
            ("kurulum: canta", lambda: kurulum_ciz(canta_ciz), {}),
            ("bisiklet", garaj_bisiklet_ciz, {}),   # dag bisikleti: sol-orta zeminde, kameraya profilden (GARAJ_BIS_*; dunya koordinati)
            ("kurulum: raf ve saat", lambda: kurulum_ciz(raf_ciz), {}),
            ("kurulum: ampul", lambda: kurulum_ciz(ampul_ciz), {}),
        )
        for ad, fn, kw in parcalar:
            if yalniz_yerlesim and ad not in ("kurulum: aski", "kurulum: canta"):
                continue
            try:
                fn(**kw)
            except Exception:
                kok_kapat()
                log("HATA", ad, "(atlandi)\n" + traceback.format_exc())
        if yalniz_yerlesim:
            if baski_guncelle(os.path.join(CIKTI, ONEK + "_yerlesim.json"), katman_yolu, YERLESIM_ACIKLAMA, YERLESIM_SURUM):
                takvim_guncelle(os.path.join(CIKTI, ONEK + "_yerlesim.json"))
            log("ok yalniz yerlesim %.1fs" % (time.time() - t1))
            return
        saat_ibrelerini_gizle()   # ibreleri arayuz cizer (taban, yamalar ve katmanlar ibresiz)
        garaj_isiklari_kur()
        log("kuruldu: %d nesne (ana %d, ikincil %d) %.1fs" % (len(OBJS), len(ANA), len(IKINCIL), time.time() - t1))

        if sadece:
            sadece_yamalar_ciz(sadece, px_x, px_y, ornek)
            return

        # 1) sahne (opak; toz hacmi acik): TABAN = yalniz ic lambalar (u227; gunun saati ve yagmur yamalarla, adim 2b)
        varyant_uygula("ic")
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

        # 2b) gunun saati ve yagmur: her varyantin yamasi (ayni dikdortgen; toz hacmi acik)
        isik = None
        try:
            ok_i = max(16, int(AYAR['ornek_isik']) * ornek // max(1, int(AYAR['ornek'])))
            isik = isik_yamalari_ciz(sahne, px_x, px_y, ok_i)
        except Exception:
            log("HATA isik yamalari (atlandi)\n" + traceback.format_exc())
            try:
                varyant_uygula("ic")
            except Exception:
                pass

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
        garaj_yerlesim_yaz(px_x, px_y, katmanlar, fl_yama, sahne, isik)
        log("ok ana menu garaji %.1fs" % (time.time() - t1))
    finally:
        temizle()
        FLORESAN.clear()
        DIS_NESNE.clear()
        DIS.clear()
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
