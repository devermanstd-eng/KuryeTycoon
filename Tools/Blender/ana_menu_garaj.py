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
    Bisiklet de kurulumdaki yerinde (askidaki montun altinda, duvara yasli, masanin solunda): bu kamera o duvari egik gordugu
    icin bisiklet egik / kisalmis gorunur, iki tekeri de secilir (on tekerin alti masanin sol on ayaginin arkasinda kalir).
    Tek fark: duvar saati ibresiz cizilir (ibreleri arayuz gercek saate gore cizer: garaj_yerlesim.json > saat).
  - arka duvarin sol kismi: cay koseli celik raf (etiketli koliler, kiskacli calisma lambasi), beyaz tahta (teslimat listesi,
    rota), takvim (sayfasi BOS: gercek tarihi arayuz cizer; garaj_yerlesim.json > takvim), fis panosu, sigorta panosu, yedek dis lastikler, yerde guc istasyonu, sarjdaki
    e-bisiklet akusu, sarj aleti, coklu priz ve uzatma kablosu; kepengin solunda koliler; kepengin ustunde floresan (arayuz kirpistirir).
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
YALNIZ CANLI NESNELER (~8-15 dk): KURYE_GARAJ_SADECE=canli (ya da canli_teker / canli_canta / canli_mont / canli_tabela; Unity: Kurye
Tycoon > Blender > Ana menü garajı: yalnız canlı nesneler ...). Sahne kurulur ama garaj.png, katmanlar ve yamalar CIZILMEZ (diskten
okunur): ana menunun tiklanabilir esyalarinin (arka teker, canta, mont, tabela) ayri katmanlari Canli/ klasorune, yerlerine
garaj_yerlesim.json > canli yazilir (gerisi aynen kalir). Isik varyantlarinin katmanlari diskteki yamalardan kesilir (render yok).
Ayrinti: "canli nesneler" bolumu. Tam uretim de sonunda bunlari yazar.
u-detay (ayrinti turu):
  - takvim guncel: sayfa bos cizilir, koseleri ve bolgeleri yerlesime yazilir (takvim_veri); ay / yil, gun adlari, izgara,
    gecmis gunlerin cizigi, bugunun halkasi ve ayin ust resmi (Resources/UI/Takvim/ay_NN.png) arayuzde (UiAnaMenuTakvim.cs).
  - isik huzmeleri kisildi (gunes, gok, kapi dolgusu, toz hacmi ve ileri sacilmasi; yamalarda parlak uclar yumusak sikisir).
  - kapitone sisme mont, neon turuncu dag bisikleti ve ayrintili koliler artik kurulum_sahne.py'de (mont_ciz, bisiklet_ciz,
    koli): kurulum ekrani ve bu sahne AYNI modelleri kullanir. Mont: ustu ve kollari sabit antrasit, govdesi sirketin ANA rengi,
    goguste sirket adi + altinda kucuk satir (yazilar: mont, mont_alt). Bisiklet: rengi SABIT, katmanlara girmez; kurulumdaki
    yerinde durur (eski sol-orta zemindeki yeri bos; aku ve sarj aleti yerinde); hafif, dar dolgu isigi (bis_dolgu).
  Radyo bu sahnede hic yoktu (odul duvarinin rafinda var: odul_duvari.py; bu kadraja girmez).
Ayrinti turu 2 (sol-arka kose; "ae_" onekli fonksiyonlar ve AE_ sabitleri):
  - beyaz tahta: aluminyum cerceve, kose kapaklari, kalem rafi (dort kalem, silgi), DILSIZ isaretler (teslimat cizelgesi:
    kutucuk, saat, koli x adet; rota krokisi: sokaklar, kirmizi rota ve oklar, numarali duraklar), silinmis yazi golgesi,
    miknatisli kagitlar. Iki basligin yeri bos: arayuz cevirisiyle yazar (garaj_yerlesim.json > ekranlar > tahta_sol / tahta_sag).
  - sigorta panosu: menteseli kapak, seffaf pencerede sigortalar, elektronik sayac (ekrani bos: arayuz kWh yazar; ekranlar >
    sayac), sari ucgende simsek, numara plakasi, vidalar, rakorlu boru girisleri.
  - sarj kosesi: tasinabilir guc istasyonu (LCD'si bos: arayuz sarj yuzdesini yazar; ekranlar > lcd), sarjdaki e-bisiklet
    akusu (gosterge isiklari), sarj aleti, anahtarli coklu priz, duzenli kablolar. Kucuk isiklarin yeri: yerlesim > isiklar
    (UiAnaMenuCanli.cs parilti koyar). "Yalniz yerlesim" kipi ekranlar ve isiklar dizilerini de sabitlerden yeniden yazar.
Canli ayrintilar (UiAnaMenuDetay.cs; render YOK): camda suzulen yagmur damlalari / kar taneleri (ekranlar > cam: kepenk
  araligindaki cam yuzeyi), telefona dusen siparis bildirimi (ekranlar > telefon: masadaki telefonun ekrani), gercek zamanla
  dolan sarj, gece gecen arabanin farlari (araligin olculeri arayuzde sabit: KAPI_X0 / KAPI_X1 / KEPENK_ALT degisirse
  UiAnaMenuDetay.cs > AmdAralik* de guncellenmeli).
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
  garaj_katman_ana.png       saydam, kirpilmis (canta govdesi, montun gogus bandinin altindaki govdesi, tabela, kaskin kabugu: u358)
  garaj_katman_ikincil.png   saydam, kirpilmis (canta armalari ve seritleri)
  garaj_floresan.png         floresan SONUKKEN o bolgenin yamasi (kenarlari yumusak); arayuz kirpismada ustune koyar
  garaj_yerlesim.json        BU BETIK YAZAR: katmanlarin, floresan yamasinin, tupun, kepenk araliginin ve gunes huzmesinin
                             resimdeki yeri (0-1; x saga, y asagi). UiAnaMenuGaraj.cs okur. Elle degistirme.
Ayar: ~/FoxCourier/hud_icons_final/ana_menu_garaj/cfg.json (AYAR anahtarlari; ornek: {"pozlama": 0.6, "gunes": 5.5, "ornek": 96}).
Hizli deneme: KURYE_HUD_SADECE=hizli (yari boy, az ornek; ayni dosyalara yazar).
TOON DENEMESI: KURYE_GARAJ_STIL=toon (Unity: Kurye Tycoon > Blender > Ana menü garajını üret (toon deneme)). Ayni sahne duz renkli,
sert kademeli isikla cizilir ve AYRI klasore yazilir (Resources/UI/AnaMenuToon/; dosya adlari ayni); buradaki dosyalara dokunmaz.
Ayari ~/FoxCourier/hud_icons_final/ana_menu_garaj_toon/cfg.json (AYAR + AYAR_TOON anahtarlari). Ayrinti: "toon stili" bolumu.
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

# Stil (toon deneme): KURYE_GARAJ_STIL=toon -> ayni sahnenin duz renkli, sert kademeli ikinci hali AYRI klasore yazilir
# (Resources/UI/AnaMenuToon/; dosya adlari ayni). Ayarli degilse hicbir sey degismez (ayni klasor, ayni malzemeler, ayni cizim).
# Ayrinti: asagida "toon stili" bolumu.
TOON = os.environ.get("KURYE_GARAJ_STIL", "").strip().lower() == "toon"
OUT_DIR = os.path.join(os.path.expanduser("~"), "FoxCourier", "hud_icons_final", "ana_menu_garaj_toon" if TOON else "ana_menu_garaj")
CIKTI = os.path.join(_kok, "Resources", "UI", "AnaMenuToon" if TOON else "AnaMenu") if _kok else OUT_DIR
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
            bis_dolgu=16.0,     # bisikleti okutan yumusak, dar dolgu (W; odanin icinden, alcaktan; 0 = kapali)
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
# ikisinde de ayni yesil yagli boya kusak. Arka duvar: solda beyaz tahta, takvim ve fis panosu; ortada sakin, daha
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


# ------------------------------------------------------------------ ayrinti turu 2: kalem cizimleri (tahta, pano plakasi)
# Tahtadaki ve panodaki butun isaretler DILSIZ: rakamlar, saatler, kutucuklar, oklar, rota. Dile bagli basliklar render'a
# gomulmez: yerleri garaj_yerlesim.json > ekranlar'a yazilir, arayuz cevirisiyle yazar (UiAnaMenuEsya.cs).
# Adlar "ae_" / "AE_" onekli: ayarlar_sahne.py bu dosyayi kendi ad alaninda calistirir (PRIZ, PANO_* gibi adlari var).
AE_TAHTA = dict(x0=-2.66, x1=-1.92, z0=1.40, z1=1.98)      # tahta_ciz'in KENDI koordinati (ana() ARKA_SOL_KAYMA kadar saga tasir)
AE_TAHTA_YUZ_Y = -0.018                                    # yazi yuzeyi (duvar y = 0; oda -y)
AE_MUREKKEP_Y = -0.0186                                    # kalem cizgilerinin merkezi (yuzeyin hemen onunde)
AE_TAHTA_BEYAZ = (0.945, 0.949, 0.933)                     # '#F1F2EE' (goruntu degeri; basliklarin isigi buna bolunur)
# arayuzun yazdigi basliklar: kod, sol / sag kenar (tahtanin sol kenarindan, m), ust / alt kenar (tahtanin ust kenarindan asagi, m)
AE_TAHTA_BASLIK = (("tahta_sol", 0.035, 0.335, 0.026, 0.092), ("tahta_sag", 0.405, 0.705, 0.026, 0.092))

# Tek cizgili rakamlar (el yazisi; birim kutu: en 0.6, boy 1; her rakam bir ya da birkac kirik cizgi)
AE_RAKAM = {
    '0': [[(0.12, 0.0), (0.48, 0.0), (0.6, 0.16), (0.6, 0.84), (0.48, 1.0), (0.12, 1.0), (0.0, 0.84), (0.0, 0.16), (0.12, 0.0)]],
    '1': [[(0.08, 0.74), (0.34, 1.0), (0.34, 0.0)]],
    '2': [[(0.0, 0.84), (0.14, 1.0), (0.46, 1.0), (0.6, 0.84), (0.6, 0.62), (0.0, 0.0), (0.6, 0.0)]],
    '3': [[(0.0, 0.9), (0.14, 1.0), (0.46, 1.0), (0.6, 0.85), (0.6, 0.64), (0.46, 0.52), (0.2, 0.52)],
          [(0.46, 0.52), (0.6, 0.4), (0.6, 0.15), (0.46, 0.0), (0.14, 0.0), (0.0, 0.1)]],
    '4': [[(0.46, 0.0), (0.46, 1.0), (0.0, 0.33), (0.6, 0.33)]],
    '5': [[(0.56, 1.0), (0.06, 1.0), (0.0, 0.55), (0.4, 0.6), (0.6, 0.45), (0.6, 0.15), (0.46, 0.0), (0.14, 0.0), (0.0, 0.1)]],
    '6': [[(0.54, 0.95), (0.4, 1.0), (0.15, 1.0), (0.0, 0.84), (0.0, 0.15), (0.14, 0.0), (0.46, 0.0), (0.6, 0.15), (0.6, 0.4),
           (0.46, 0.55), (0.15, 0.55), (0.0, 0.4)]],
    '7': [[(0.0, 1.0), (0.6, 1.0), (0.2, 0.0)]],
    '8': [[(0.15, 0.52), (0.0, 0.66), (0.0, 0.87), (0.15, 1.0), (0.45, 1.0), (0.6, 0.87), (0.6, 0.66), (0.45, 0.52), (0.15, 0.52),
           (0.0, 0.38), (0.0, 0.13), (0.15, 0.0), (0.45, 0.0), (0.6, 0.13), (0.6, 0.38), (0.45, 0.52)]],
    '9': [[(0.6, 0.6), (0.46, 0.45), (0.15, 0.45), (0.0, 0.6), (0.0, 0.85), (0.15, 1.0), (0.46, 1.0), (0.6, 0.85), (0.6, 0.15),
           (0.46, 0.0), (0.15, 0.0), (0.05, 0.06)]],
    ':': [[(0.2, 0.22), (0.2, 0.32)], [(0.2, 0.66), (0.2, 0.76)]],
    '=': [[(0.04, 0.64), (0.56, 0.64)], [(0.04, 0.36), (0.56, 0.36)]],
    'x': [[(0.08, 0.15), (0.52, 0.7)], [(0.08, 0.7), (0.52, 0.15)]],
    '-': [[(0.06, 0.5), (0.54, 0.5)]],
}


def ae_kalem(liste, pts, kal=0.004, y=None, der=0.0008):
    """Kirik cizgi -> ince kutular (liste'ye eklenir; ae_kalem_bas hepsini TEK nesnede cizer). pts: [(x, z)] duvara paralel
    duzlemde; kal: cizgi kalinligi; y: duzlem (verilmezse tahtanin murekkep duzlemi)."""
    y = AE_MUREKKEP_Y if y is None else y
    for (xa, za), (xb, zb) in zip(pts, pts[1:]):
        dx, dz = xb - xa, zb - za
        L = math.hypot(dx, dz)
        if L < 1e-5:
            continue
        liste.append((((xa + xb) / 2.0, y, (za + zb) / 2.0), (L + kal * 0.8, der, kal), (0.0, -math.atan2(dz, dx), 0.0)))


def ae_kalem_bas(liste, mat, ad="Kalem", one=0.0):
    """ae_kalem ile toplanan cizgileri tek nesnede cizer (nesne sayisi dusuk kalsin). one: hepsini bu kadar one (-y) alir:
    ust uste binen farkli renkler ayni duzlemde kalmasin (ayni duzlemdeki iki yuz render'da karincalanir)."""
    if liste:
        return kutular([((m[0], m[1] - one, m[2]), b, r) for (m, b, r) in liste], mat, ad=ad, bevel=0.0)
    return None


def ae_rakam(liste, metin, x, z, h, kal=0.0035, y=None, egim=0.10):
    """Tek cizgili rakamlar (AE_RAKAM): sol alt kose (x, z), boy h; hafif saga yatik (egim). Doner: metnin bittigi x."""
    for ch in metin:
        if ch == ' ':
            x += h * 0.45
            continue
        for yol in AE_RAKAM.get(ch, ()):
            ae_kalem(liste, [(x + (u + egim * v) * h, z + v * h) for (u, v) in yol], kal, y)
        x += h * (0.50 if ch == ':' else 0.86)
    return x


def ae_halka(cx, cz, rx, rz, n=24, a0=0.0, a1=2.0 * math.pi, kayma=0.0):
    """Elips / yay noktalari (elle cizilmis gibi: kayma > 0 ise yaricap tur boyunca hafifce acilir)."""
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        a = a0 + (a1 - a0) * t
        k = 1.0 + kayma * t
        pts.append((cx + rx * k * math.cos(a), cz + rz * k * math.sin(a)))
    return pts


def ae_ok_ucu(liste, x, z, aci, boy=0.014, kal=0.004, y=None):
    """Ok ucu: (x, z) ucunda, aci (radyan) yonune bakan iki kisa cizgi."""
    for s in (-1.0, 1.0):
        b = aci + math.pi + s * 0.5
        ae_kalem(liste, [(x, z), (x + boy * math.cos(b), z + boy * math.sin(b))], kal, y)


def duz_cokgen(pts, y, mat, kal=0.0004, ad="Cokgen"):
    """Duvara paralel duzlemde (arka yuzu y, on yuzu y - kal) ince cokgen levha; pts: [(x, z)] sirali (icbukey olabilir)."""
    bm = bmesh.new()
    on = [bm.verts.new((p[0], y - kal, p[1])) for p in pts]
    ar = [bm.verts.new((p[0], y, p[1])) for p in pts]
    bm.faces.new(on)
    bm.faces.new(ar[::-1])
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((on[i], ar[i], ar[j], on[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return finish(bm, ad, mat, (0, 0, 0), (0, 0, 0), 0.0)


# simsek (uyari etiketi, guc istasyonu): birim boyda (yukseklik 1), merkezi (0, 0)
AE_SIMSEK = ((0.12, 0.5), (-0.2, -0.06), (-0.01, -0.06), (-0.12, -0.5), (0.2, 0.1), (0.02, 0.1))


def ae_ucgen(cx, cz, a):
    """Tabani yatay eskenar ucgen (kenar a); (cx, cz) agirlik merkezi."""
    h = a * math.sqrt(3.0) / 2.0
    return [(cx - a / 2.0, cz - h / 3.0), (cx + a / 2.0, cz - h / 3.0), (cx, cz + 2.0 * h / 3.0)]


def ae_uyari(cx, cz, a, y):
    """Elektrik uyarisi: siyah kenarli sari ucgen, ortasinda siyah simsek (dilsiz). a: dis ucgenin kenari; y: yapistigi yuzey."""
    duz_cokgen(ae_ucgen(cx, cz, a), y, duz('#111214', 0.5), 0.0004, "Uyari_kenar")
    duz_cokgen(ae_ucgen(cx, cz, a * 0.76), y - 0.0004, duz('#F2C21A', 0.45), 0.0003, "Uyari_sari")
    s = a * 0.42
    duz_cokgen([(cx + u * s, cz - a * 0.03 + v * s) for (u, v) in AE_SIMSEK], y - 0.0007, duz('#111214', 0.5), 0.0003, "Uyari_simsek")


def tahta_yuzeyi():
    """Beyaz tahtanin emaye yuzeyi: parlak; silinmis kalemin biraktigi cok hafif mavi-gri bulutlar ve silgi izleri (yatay,
    parlakligi degisen seritler)."""
    def kur(nt, b, col):
        v = _koord(nt, (1.0, 1.0, 1.0), rastgele=False)
        iz = _aralik(nt, _gurultu(nt, _koord(nt, (2.0, 1.0, 9.0), rastgele=False), 3.0, 4.0, 0.6), 0.35, 0.75, 0.0, 1.0)
        bulut = _aralik(nt, _gurultu(nt, v, 5.0, 3.0, 0.55), 0.45, 0.8, 0.0, 1.0)
        _bag(nt, _karistir(nt, _islem(nt, 'MULTIPLY', _islem(nt, 'MULTIPLY', iz, bulut), 0.10), col, hx('#8E98AE')), b.inputs["Base Color"])
        _bag(nt, _aralik(nt, iz, 0.0, 1.0, 0.14, 0.34), b.inputs["Roughness"])
    return _mat(('am_tahta_yuzey',), "Am_tahta_yuzey", '#F1F2EE', 0.18, kur, kaplama=0.3)


def silinti_mat(renk, R, guc):
    """Silgiyle yayilmis kalem izi: ortada belirgin, kenara dogru sonen, silme yonunde (yerel x) taranmis yari saydam leke."""
    def kur(nt, b, col):
        tc = _d(nt, "ShaderNodeTexCoord")
        uz = _d(nt, "ShaderNodeVectorMath", operation='LENGTH')
        _bag(nt, tc.outputs["Object"], uz.inputs[0])
        n = _gurultu(nt, _koord(nt, (1.0, 6.0, 1.0), rastgele=False), 2.5 / max(0.02, R), 3.0, 0.6)
        d = _islem(nt, 'ADD', uz.outputs["Value"], _islem(nt, 'MULTIPLY', n, R * 0.5))
        _bsdf_bag(nt, b, _aralik(nt, d, R * 0.45, R * 1.05, guc, 0.0), ("Alpha",))
    return _mat(('am_silinti', renk, R, guc), "Am_silinti", renk, 0.6, kur, yansima=0.2)


def silinti(x, y, z, R, sx, sz, rz=0.0, renk='#7F8AA6', guc=0.22):
    """Tahtada silinmis yazinin golgesi: duvara paralel, kenarsiz yuvarlak tek yuz (sx, sz ile elips), golge dusurmez."""
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, cap_tris=False, segments=40, radius=1.08 * R)
    ob = finish(bm, "Am_silinti", silinti_mat(renk, R, guc), (x, y, z), (math.pi / 2, rz, 0), 0.0)
    ob.scale = (sx, sz, 1.0)
    try:
        ob.visible_shadow = False
    except Exception:
        pass
    return ob


def ae_tahta_kalemi(x, y, z, renk, yon=1.0):
    """Tahta kalemi (rafta yatar, x boyunca): beyaz govde, renkli kapak (yon tarafinda), renkli etiket bandi ve arka tapa."""
    govde, r_m = plastik('#ECECE6', 0.35, 0.3), plastik(renk, 0.35, 0.3)
    cyl(0.0076, 0.100, govde, (x, y, z), axis='X', bevel=0.0012, segs=14)
    cyl(0.0086, 0.038, r_m, (x + yon * 0.066, y, z), axis='X', bevel=0.0015, segs=14)
    cyl(0.0079, 0.030, r_m, (x - yon * 0.012, y, z), axis='X', bevel=0.0, segs=14)
    cyl(0.0070, 0.010, r_m, (x - yon * 0.054, y, z), axis='X', bevel=0.001, segs=14)


def tahta_ciz():
    """Beyaz tahta (ayrinti turu 2): eloksal aluminyum cerceve, gri plastik kose kapaklari (vidali), boydan boya kalem rafi
    (dort renkli kalem, kece tabanli silgi). Tahtada DILSIZ isaretler: solda teslimat cizelgesi (onay kutucuklari, saatler,
    koli simgesi ve adet, alt toplam), sagda rota krokisi (sokak izgarasi, kirmizi rota ve oklari, numarali duraklar, ev ve
    bayrak, yesil kesikli alternatif); sol altta silinmis yazinin golgesi ve soluk kalintilari; miknatisla tutturulmus cikti
    ve fis, yapiskan not, kosede yedek miknatislar. Iki basligin yeri BOS: arayuz cevirisiyle yazar (AE_TAHTA_BASLIK)."""
    T = AE_TAHTA
    x0, x1, z0, z1 = T['x0'], T['x1'], T['z0'], T['z1']
    rnd = random.Random(21)
    kutu(x0 - 0.004, x1 + 0.004, -0.010, -0.002, z0 - 0.004, z1 + 0.004, duz('#6A6458', 0.8), bevel=0.0)      # arka levha
    kutu(x0, x1, AE_TAHTA_YUZ_Y, -0.004, z0, z1, tahta_yuzeyi(), bevel=0.0)
    # cerceve: dort aluminyum profil + kose kapaklari
    al = aluminyum('#C3C6CA', 0.30)
    fw = 0.016
    for (a0, a1, b0, b1) in ((x0 - fw, x1 + fw, z1, z1 + fw), (x0 - fw, x1 + fw, z0 - fw, z0), (x0 - fw, x0, z0, z1), (x1, x1 + fw, z0, z1)):
        kutu(a0, a1, -0.027, -0.002, b0, b1, al, bevel=0.004, seg=3)
    kose_m, vida_m = plastik('#70747B', 0.5), metal('#8E9196', 0.35)
    for cx in (x0 - fw / 2, x1 + fw / 2):
        for cz in (z0 - fw / 2, z1 + fw / 2):
            box((0.026, 0.029, 0.026), kose_m, (cx, -0.0155, cz), bevel=0.006, seg=3)
            cyl(0.0035, 0.002, vida_m, (cx, -0.0305, cz), axis='Y', bevel=0.0, segs=10)
    # kalem rafi: alt profilin altinda, one dogru cikan aluminyum tabla + on dudak + plastik uc kapaklari
    zt = z0 - fw                                                                     # rafin ust yuzu
    kutu(x0 + 0.06, x1 - 0.06, -0.085, -0.002, zt - 0.012, zt, al, bevel=0.002)
    kutu(x0 + 0.06, x1 - 0.06, -0.088, -0.082, zt - 0.012, zt + 0.010, al, bevel=0.002)
    for xk in (x0 + 0.057, x1 - 0.057):
        box((0.008, 0.090, 0.026), kose_m, (xk, -0.046, zt - 0.001), bevel=0.003)
    for (dx, yk, renk, yon) in ((0.125, -0.050, '#1F4FA0', 1.0), (0.31, -0.052, '#B3261E', -1.0), (0.445, -0.049, '#1E7A3C', 1.0), (0.20, -0.0705, '#202226', 1.0)):
        ae_tahta_kalemi(x0 + dx, yk, zt + 0.0086, renk, yon)
    ex = x0 + 0.60
    box((0.11, 0.045, 0.009), duz('#3A3D42', 0.95), (ex, -0.048, zt + 0.0045), bevel=0.0)                    # silgi: kece taban
    box((0.11, 0.045, 0.024), plastik('#2F5E8C', 0.4), (ex, -0.048, zt + 0.021), bevel=0.007, seg=3)       # silgi: govde

    mavi, siyah, kirmizi, yesil, soluk, sokak = [], [], [], [], [], []
    # baslik yerleri bos (arayuz yazar); altlari cizili
    ae_kalem(mavi, [(x0 + 0.035, z1 - 0.101), (x0 + 0.17, z1 - 0.100), (x0 + 0.31, z1 - 0.102)], 0.005)
    ae_kalem(mavi, [(x0 + 0.045, z1 - 0.110), (x0 + 0.26, z1 - 0.111)], 0.0028)
    ae_kalem(kirmizi, [(x0 + 0.405, z1 - 0.101), (x0 + 0.52, z1 - 0.100), (x0 + 0.63, z1 - 0.102)], 0.0045)
    # iki sutunun arasi
    ae_kalem(siyah, [(x0 + 0.375 + rnd.uniform(-0.003, 0.003), z1 - 0.03 - i * (z1 - z0 - 0.08) / 5.0) for i in range(6)], 0.003)
    # sol sutun: teslimat cizelgesi (kutucuk, saat, koli simgesi x adet)
    saatler = ("8:30", "10:15", "12:00", "14:45", "17:30")
    adetler = ("3", "2", "4", "5", "4")
    for i in range(5):
        z = z1 - 0.150 - i * 0.060
        xk = x0 + 0.042 + rnd.uniform(-0.002, 0.002)
        ae_kalem(siyah, [(xk, z), (xk + 0.024, z + 0.001), (xk + 0.025, z + 0.024), (xk + 0.001, z + 0.025), (xk, z)], 0.003)
        if i < 2:                                                                    # teslim edildi: mavi tik
            ae_kalem(mavi, [(xk + 0.004, z + 0.012), (xk + 0.011, z + 0.003), (xk + 0.030, z + 0.030)], 0.0045)
        elif i == 2:                                                                 # iptal: kirmizi carpi
            ae_kalem(kirmizi, [(xk + 0.003, z + 0.003), (xk + 0.022, z + 0.022)], 0.004)
            ae_kalem(kirmizi, [(xk + 0.003, z + 0.022), (xk + 0.022, z + 0.003)], 0.004)
        xs = ae_rakam(siyah if i != 2 else soluk, saatler[i], x0 + 0.085, z, 0.027, 0.0036)
        if i == 3:                                                                   # siradaki: saat kirmizi halkada
            ae_kalem(kirmizi, ae_halka((x0 + 0.085 + xs) / 2.0 + 0.003, z + 0.0135, 0.068, 0.026, 30, 0.3, 2.0 * math.pi + 0.75, 0.06), 0.0035)
        xp = x0 + 0.222
        ae_kalem(mavi, [(xp, z + 0.001), (xp + 0.024, z + 0.001), (xp + 0.024, z + 0.023), (xp, z + 0.023), (xp, z + 0.001)], 0.003)   # koli
        ae_kalem(mavi, [(xp + 0.012, z + 0.023), (xp + 0.012, z + 0.012)], 0.003)
        ae_rakam(siyah, "x", x0 + 0.256, z + 0.002, 0.020, 0.003)
        ae_rakam(siyah, adetler[i], x0 + 0.280, z, 0.027, 0.0036)
    # alt toplam: cizgi ve kutu icinde "= 18"
    zt2 = z1 - 0.150 - 4 * 0.060 - 0.022
    ae_kalem(siyah, [(x0 + 0.215, zt2), (x0 + 0.315, zt2 + 0.001)], 0.003)
    ae_rakam(siyah, "= 18", x0 + 0.218, zt2 - 0.046, 0.032, 0.004)
    ae_kalem(kirmizi, [(x0 + 0.208, zt2 - 0.056), (x0 + 0.325, zt2 - 0.055), (x0 + 0.326, zt2 - 0.007), (x0 + 0.209, zt2 - 0.008), (x0 + 0.208, zt2 - 0.056)], 0.003)
    # sol alt: silinmis yazinin kalintisi (soluk rakamlar, cizgi) ve silgiyle yayilmis golgesi
    ae_rakam(soluk, "24", x0 + 0.060, z0 + 0.060, 0.040, 0.004)
    ae_kalem(soluk, [(x0 + 0.05, z0 + 0.048), (x0 + 0.17, z0 + 0.050)], 0.0035)
    ae_kalem(soluk, [(x0 + 0.045, z0 + 0.125), (x0 + 0.10, z0 + 0.122), (x0 + 0.13, z0 + 0.128)], 0.0035)
    silinti(x0 + 0.105, AE_MUREKKEP_Y - 0.0007, z0 + 0.085, 0.055, 1.7, 0.85, 0.12)
    silinti(x0 + 0.56, AE_MUREKKEP_Y - 0.0007, z1 - 0.065, 0.035, 2.2, 0.55, -0.05, guc=0.13)
    # sag sutun: rota krokisi
    mx0, mz0 = x0 + 0.400, z0 + 0.215
    for zz, eg in ((0.060, 0.004), (0.150, -0.003), (0.215, 0.002)):                 # sokaklar (yatay)
        ae_kalem(sokak, [(mx0, mz0 + zz), (mx0 + 0.305, mz0 + zz + eg)], 0.0022)
    for xx, eg in ((0.070, 0.002), (0.160, -0.003), (0.250, 0.003)):                 # sokaklar (dikey)
        ae_kalem(sokak, [(mx0 + xx, mz0 + 0.005), (mx0 + xx + eg, mz0 + 0.240)], 0.0022)
    ae_kalem(sokak, [(mx0, mz0 + 0.015), (mx0 + 0.305, mz0 + 0.195)], 0.0022)       # capraz cadde
    rota = [(mx0 + 0.030, mz0 + 0.040), (mx0 + 0.070, mz0 + 0.060), (mx0 + 0.070, mz0 + 0.150), (mx0 + 0.160, mz0 + 0.150),
            (mx0 + 0.160, mz0 + 0.215), (mx0 + 0.250, mz0 + 0.215), (mx0 + 0.250, mz0 + 0.060), (mx0 + 0.285, mz0 + 0.035)]
    ae_kalem(kirmizi, rota, 0.005)
    for i in (1, 3, 5):                                                              # yon oklari (parcanin ortasinda)
        (xa, za), (xb, zb) = rota[i], rota[i + 1]
        ae_ok_ucu(kirmizi, (xa + xb) / 2.0 + (xb - xa) * 0.08, (za + zb) / 2.0 + (zb - za) * 0.08, math.atan2(zb - za, xb - xa), 0.016, 0.0045)
    duraklar = ((rota[2], (0.012, 0.012)), (rota[4], (-0.034, 0.004)), ((mx0 + 0.250, mz0 + 0.140), (0.013, -0.010)), (rota[6], (0.012, 0.010)))
    kir_m = duz('#B3261E', 0.5)
    for k, ((dx_, dz_), (ox, oz)) in enumerate(duraklar):
        cyl(0.0085, 0.0009, kir_m, (dx_, AE_MUREKKEP_Y - 0.0009, dz_), axis='Y', bevel=0.0, segs=16)
        ae_rakam(siyah, str(k + 1), dx_ + ox, dz_ + oz, 0.024, 0.0034)
    hxx, hzz = mx0 + 0.006, mz0 + 0.022                                              # baslangic: ev
    ae_kalem(siyah, [(hxx, hzz), (hxx + 0.024, hzz), (hxx + 0.024, hzz + 0.018), (hxx, hzz + 0.018), (hxx, hzz)], 0.003)
    ae_kalem(siyah, [(hxx - 0.004, hzz + 0.018), (hxx + 0.012, hzz + 0.032), (hxx + 0.028, hzz + 0.018)], 0.003)
    bx, bz = mx0 + 0.290, mz0 + 0.030                                                # bitis: bayrak
    ae_kalem(siyah, [(bx, bz - 0.012), (bx, bz + 0.030)], 0.003)
    ae_kalem(yesil, [(bx, bz + 0.030), (bx + 0.020, bz + 0.023), (bx, bz + 0.016)], 0.004)
    alt = [(mx0 + 0.160, mz0 + 0.150), (mx0 + 0.160, mz0 + 0.060), (mx0 + 0.250, mz0 + 0.060)]      # alternatif: yesil kesikli
    for (xa, za), (xb, zb) in zip(alt, alt[1:]):
        ox, oz = (0.006, 0.0) if abs(xb - xa) < 1e-6 else (0.0, 0.006)                # sokak cizgisinin yanindan
        for j in range(5):
            t0, t1 = (j + 0.18) / 5.0, (j + 0.72) / 5.0
            ae_kalem(yesil, [(xa + (xb - xa) * t0 + ox, za + (zb - za) * t0 + oz), (xa + (xb - xa) * t1 + ox, za + (zb - za) * t1 + oz)], 0.0035)
    # renkler ayri duzlemlerde (0.1 mm arayla): sokaklar en altta, kirmizi rota en ustte
    ae_kalem_bas(sokak, duz('#8792AA', 0.6), "Tahta_sokak")
    ae_kalem_bas(soluk, duz('#BDC4D4', 0.6), "Tahta_soluk", 0.0001)
    ae_kalem_bas(siyah, duz('#202226', 0.5), "Tahta_siyah", 0.0002)
    ae_kalem_bas(mavi, duz('#1F4FA0', 0.5), "Tahta_mavi", 0.0003)
    ae_kalem_bas(yesil, duz('#1E7A3C', 0.5), "Tahta_yesil", 0.0004)
    ae_kalem_bas(kirmizi, kir_m, "Tahta_kirmizi", 0.0005)
    # sag alt: miknatisla tutturulmus cikti ve fis, yapiskan not; sag ust kosede yedek miknatislar
    yp = AE_TAHTA_YUZ_Y - 0.0014
    yaprak(0.11, 0.15, yazili_kagit('#F7F4EC', '#3A3C46', 150.0, 'Z'), (x0 + 0.465, yp, z0 + 0.108), rz=0.04, kivrik=0.004, tohum=3, yatay=False)
    yaprak(0.075, 0.075, kagit('#F5E27A'), (x0 + 0.582, yp - 0.0004, z0 + 0.135), rz=-0.07, kivrik=0.006, tohum=5, yatay=False)
    yaprak(0.055, 0.12, yazili_kagit('#F4F1E8', '#4A4C55', 260.0, 'Z'), (x0 + 0.668, yp, z0 + 0.105), rz=-0.03, kivrik=0.005, tohum=7, yatay=False)
    for (mx, mz, renk) in ((x0 + 0.465, z0 + 0.170, '#2F5E8C'), (x0 + 0.668, z0 + 0.152, '#C8331F'), (x1 - 0.020, z1 - 0.030, '#E2B21E'),
                           (x1 - 0.022, z1 - 0.060, '#1E7A3C'), (x1 - 0.019, z1 - 0.090, '#202226')):
        cyl(0.011, 0.007, plastik(renk, 0.3, 0.4), (mx, AE_TAHTA_YUZ_Y - 0.0052, mz), axis='Y', bevel=0.002, segs=18)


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
    em = emaye('#E8DFC8')   # u399: krem emaye (eskiden koyu yesil; Erman 22.12)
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


# ------------------------------------------------------------------ ayrinti turu 2: sigorta panosu ve sarj kosesi
# Olculer SABITLERDE: cizim de, arayuzun okudugu yerler de (garaj_yerlesim.json > ekranlar, isiklar; ae_ekranlar, ae_isiklar)
# ayni sayilardan hesaplanir; "yalniz yerlesim" kipi sahneyi kurmadan yazabilir.
AE_PANO = dict(x0=-1.33, x1=-0.93, z0=2.05, z1=2.47, d=0.105)      # sigorta panosu (arka duvarda, tahtanin ustunde; dunya)
AE_PANO_KAPAK = 0.011                                             # kapagin kalinligi (on yuzu y = -(d + kalinlik))
# Zemindeki esyalarin kokleri: (x, y, z, yerel z donusu radyan). Yerel -y yuzleri kameraya bakar.
AE_GUC = (-1.30, -1.45, 0.0, -0.30)       # tasinabilir guc istasyonu
AE_PRIZ = (-0.84, -0.82, 0.0, 0.10)       # anahtarli coklu priz
AE_SARJ = (-0.60, -1.22, 0.0, -0.785)     # e-bisiklet sarj aleti (yerel -x: sebeke kablosu, +x: akuye giden kablo)
AE_EAKU = (-0.72, -1.62, 0.0, 0.12)       # sarjdaki e-bisiklet akusu (dar kenari ustunde; gosterge yuzu kameraya)
AE_GUC_ON_Y = -0.1182                     # guc istasyonunun on panelinin yuzu (yerel y)
AE_GUC_LCD = (-0.119, -0.013, 0.169, 0.215)      # LCD'nin gorunen alani (yerel x0, x1, z0, z1)
AE_GUC_DUGME = (0.022, 0.192)             # isikli acma dugmesi (yerel x, z)
AE_EAKU_LED_X0, AE_EAKU_LED_ADIM, AE_EAKU_LED_Z = 0.020, 0.015, 0.055      # akunun bes gosterge isigi (yerel)
AE_SARJ_LED = (0.068, -0.020, 0.0425)     # sarj aletinin isigi (yerel)
AE_PRIZ_DUGME = (0.148, 0.0, 0.046)       # coklu prizin isikli anahtari (yerel)
# Canli ayrintilar (UiAnaMenuDetay.cs; render'da karsiligi YOK, yalniz arayuzun cizdigi yerler):
#  - cam: kepenk araligindaki cam yuzeyi (kepengin hemen arkasi, raylarin ici, esikten kepengin alt contasina). Arayuz yagmurda
#    suzulen damlalari, karda cama yapisan taneleri bu dortgene cizer. Sahnede cam MODELI yok (aralik acik cizilir).
#  - telefon: masadaki telefonun ekrani. Telefon kurulum_sahne.py > masa_ciz'de rozet betiginin ms_telefon'u (yeri, donusu ve
#    olcegi asagidaki sayilar; ORADA DEGISIRSE BURASI DA guncellenmeli). Arayuz siparis bildiriminde ekrani yakar.
AE_CAM_Y = 0.02                           # cam yuzeyi (duvar y = 0 .. 0.3; kepenk y = -0.045)
AE_CAM_PAY = 0.06                         # raylarin araliktan kapladigi pay (x)
AE_TEL_KUR = (-0.985, -0.535, 0.76)       # telefonun koku, KURULUM koordinati (masa_ciz: ms_telefon; zt = 0.76)
AE_TEL_RZ = math.radians(8.0)             # kurulum koordinatindaki donusu
AE_TEL_OLCEK = 0.065                      # rozet birimi -> metre (kurulum_sahne.py > RK_OLCEK)
AE_TEL_EKRAN = (1.10 - 0.085, 2.30 - 0.085, 0.12 + 0.012 + 13 * 0.0008)     # ekranin eni, boyu, yuksekligi (rozet birimi; ms_telefon)


def ae_kok_nokta(kok, p):
    """Kokun (x, y, z, rz) yerel noktasi -> dunya (kok_ac ile ayni donusum: z cevresinde rz, sonra kayma)."""
    c, s = math.cos(kok[3]), math.sin(kok[3])
    return (kok[0] + c * p[0] - s * p[1], kok[1] + s * p[0] + c * p[1], kok[2] + p[2])


def ae_pano_olcu():
    """Panonun turetilmis olculeri: yk kapagin on yuzu; pencere (w*), sayac govdesi (h*) ve ekrani (s*), sayacin isigi."""
    P = AE_PANO
    x0, x1, z0, z1 = P['x0'], P['x1'], P['z0'], P['z1']
    yk = -(P['d'] + AE_PANO_KAPAK)
    o = dict(x0=x0, x1=x1, z0=z0, z1=z1, d=P['d'], yk=yk,
             wx0=x0 + 0.05, wx1=x1 - 0.05, wz0=z1 - 0.185, wz1=z1 - 0.065,
             hx0=x0 + 0.03, hx1=x0 + 0.225, hz0=z0 + 0.045, hz1=z0 + 0.185)
    o.update(sx0=o['hx0'] + 0.018, sx1=o['hx1'] - 0.018, sz0=o['hz0'] + 0.063, sz1=o['hz1'] - 0.018, sy=yk - 0.0164,
             led=(o['hx0'] + 0.030, yk - 0.0165, o['hz0'] + 0.030))
    return o


def pencere_cami():
    """Pano kapagindaki seffaf pencere: kirilmasiz, hafif dumanli, parlak (alfa ile saydam: arkasindaki sigortalar isik alir;
    kirilmali cam golge isinlarini keser, pencerenin ici kararirdi)."""
    k = ('am_pencere_cami',)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Am_pencere_cami", '#C3D2D8')
    b.inputs["Roughness"].default_value = 0.04
    set_in(b, ("Alpha",), 0.16)
    set_in(b, ("Coat Weight", "Clearcoat"), 1.0)
    set_in(b, ("Coat Roughness", "Clearcoat Roughness"), 0.03)
    _MATS[k] = m
    return m


def sigorta_panosu_ciz():
    """Sigorta panosu (ayrinti turu 2): boyali sac govde (hafif kir, kenarlarda pas), solda iki menteseli kapak, sagda yarikli
    kilit, dort kosede vida. Ustte cerceveli seffaf pencere: ray uzerinde ana salter (kirmizi), kacak akim rolesi (sari test
    dugmesi) ve sigortalar (biri inik), altlarinda isaret seridi. Altta elektronik sayac: siyah ekrani BOS (rakamlari arayuz
    yazar: garaj_yerlesim.json > ekranlar > sayac), darbe isigi, iki dugme, barkod etiketi. Sagda uyari etiketi (sari ucgende
    simsek), muayene etiketi; pencerenin ustunde numara plakasi (rakam: dilsiz). Ustten uc, yandan bir rakorlu boru girisi."""
    o = ae_pano_olcu()
    x0, x1, z0, z1, d, yk = o['x0'], o['x1'], o['z0'], o['z1'], o['d'], o['yk']
    sac = sac_boya('#A9ABA6', 0.4, 0.3)
    gal, vida_m = metal('#9A9DA1', 0.45), metal('#8E9196', 0.35)
    kutu(x0, x1, -d, 0.0, z0, z1, sac, bevel=0.008)
    kutu(x0 + 0.008, x1 - 0.008, yk, -d, z0 + 0.008, z1 - 0.008, sac_boya('#B6B8B2', 0.4, 0.35), bevel=0.004)      # kapak
    for z in (z0 + 0.07, z1 - 0.07):                                                                              # menteseler
        cyl(0.006, 0.05, vida_m, (x0 + 0.004, yk + 0.004, z), bevel=0.001, segs=12)
        box((0.022, 0.002, 0.04), vida_m, (x0 + 0.019, yk - 0.001, z), bevel=0.0)
    zk = z0 + 0.212                                                                                               # kilit
    cyl(0.012, 0.006, vida_m, (x1 - 0.024, yk - 0.003, zk), axis='Y', bevel=0.0015, segs=20)
    box((0.015, 0.002, 0.003), duz('#111214', 0.5), (x1 - 0.024, yk - 0.0062, zk), rot=(0, 0.5, 0), bevel=0.0)
    koyu_l = []
    for sx in (x0 + 0.024, x1 - 0.024):                                                                           # kapak vidalari
        for sz in (z0 + 0.024, z1 - 0.024):
            cyl(0.0055, 0.003, vida_m, (sx, yk - 0.0015, sz), axis='Y', bevel=0.0008, segs=12)
            koyu_l.append(((sx, yk - 0.003, sz), (0.008, 0.0006, 0.0014), (0.0, 0.6, 0.0)))
    # pencere: ic levha, ray, sigortalar, isaret seridi, cerceve, cam
    wx0, wx1, wz0, wz1 = o['wx0'], o['wx1'], o['wz0'], o['wz1']
    kutu(wx0, wx1, yk - 0.0008, yk, wz0, wz1, duz('#34373B', 0.8), bevel=0.0)
    zr = (wz0 + wz1) / 2.0 + 0.008
    kutu(wx0 + 0.008, wx1 - 0.008, yk - 0.003, yk - 0.0008, zr - 0.0175, zr + 0.0175, metal('#B4B7BB', 0.35), bevel=0.0)
    m = 0.0175                                                                                                    # modul eni
    xs = (wx0 + wx1) / 2.0 - 7 * m
    beyaz_l, siyah_l, kirmizi_l, mavi_l, sari_l = [], [], [], [], []
    birimler = [(2, kirmizi_l, True), (2, mavi_l, True)] + [(1, siyah_l, i != 5) for i in range(9)] + [(1, None, True)]
    x = xs
    for (kat, kol, acik) in birimler:
        w = kat * m
        xc = x + w / 2.0
        beyaz_l.append(((xc, yk - 0.0058, zr), (w - 0.0008, 0.010, 0.082), (0, 0, 0)))
        if kol is not None:
            beyaz_l.append(((xc, yk - 0.0148, zr), (w - 0.0008, 0.008, 0.044), (0, 0, 0)))
            kol.append(((xc, yk - 0.0218, zr + (0.007 if acik else -0.007)), (min(0.022, 0.009 * kat), 0.007, 0.014), (0, 0, 0)))
        x += w
    sari_l.append(((xs + 3 * m, yk - 0.0192, zr - 0.014), (0.008, 0.002, 0.005), (0, 0, 0)))                      # role test dugmesi
    kutu(xs, xs + 14 * m, yk - 0.0016, yk - 0.0008, wz0 + 0.006, wz0 + 0.020, kagit('#F2EFE6'), bevel=0.0)         # isaret seridi
    for i in range(14):
        koyu_l.append(((xs + (i + 0.5) * m, yk - 0.0018, wz0 + 0.013), (0.009 if i % 3 else 0.012, 0.0004, 0.003), (0, 0, 0)))
    kutular(beyaz_l, plastik('#E6E4DC', 0.4), ad="Sigorta_govde", bevel=0.0)
    kutular(siyah_l, plastik('#1C1D21', 0.4), ad="Sigorta_kol", bevel=0.0)
    kutular(kirmizi_l, plastik('#C0281C', 0.4), ad="Salter_kol", bevel=0.0)
    kutular(mavi_l, plastik('#2F5E8C', 0.4), ad="Role_kol", bevel=0.0)
    kutular(sari_l, plastik('#E2B21E', 0.4), ad="Role_test", bevel=0.0)
    fb, cerceve = 0.012, plastik('#6E7278', 0.45)
    for (a0, a1, b0, b1) in ((wx0 - fb, wx1 + fb, wz1, wz1 + fb), (wx0 - fb, wx1 + fb, wz0 - fb, wz0), (wx0 - fb, wx0, wz0, wz1), (wx1, wx1 + fb, wz0, wz1)):
        kutu(a0, a1, yk - 0.032, yk, b0, b1, cerceve, bevel=0.003)
    camo = kutu(wx0, wx1, yk - 0.0300, yk - 0.0288, wz0, wz1, pencere_cami(), bevel=0.0)
    try:
        camo.visible_shadow = False
    except Exception:
        pass
    # numara plakasi (pencerenin ustunde, solda): siyah levhada beyaz "01"
    box((0.085, 0.002, 0.030), plastik('#17181B', 0.4), (x0 + 0.0925, yk - 0.001, z1 - 0.036), bevel=0.0)
    plaka_l = []
    ae_rakam(plaka_l, "01", x0 + 0.0745, z1 - 0.046, 0.020, 0.0030, y=yk - 0.0022, egim=0.0)
    ae_kalem_bas(plaka_l, duz('#E8E6DE', 0.5), "Pano_plaka")
    # elektronik sayac: acik gri govde, siyah on yuz, ekran (bos), darbe isigi, dugmeler, barkod etiketi
    hx0, hx1, hz0, hz1 = o['hx0'], o['hx1'], o['hz0'], o['hz1']
    kutu(hx0, hx1, yk - 0.014, yk, hz0, hz1, plastik('#D9D6CC', 0.45), bevel=0.006, seg=3)
    kutu(hx0 + 0.010, hx1 - 0.010, yk - 0.0155, yk - 0.014, hz0 + 0.055, hz1 - 0.010, plastik('#101113', 0.2, 0.5), bevel=0.0)
    kutu(o['sx0'], o['sx1'], yk - 0.0162, yk - 0.0155, o['sz0'], o['sz1'], M('#200A06', 0.15, 0.5, 1.0), bevel=0.0)
    sph(0.004, M('#FF3B20', 0.3, 0.0, 5.0), o['led'])
    for dx in (0.075, 0.105):
        cyl(0.008, 0.004, plastik('#3A3D42', 0.45), (hx0 + dx, yk - 0.0150, hz0 + 0.030), axis='Y', bevel=0.001, segs=16)
    kutu(hx0 + 0.127, hx1 - 0.012, yk - 0.0146, yk - 0.014, hz0 + 0.014, hz0 + 0.046, yazili_kagit('#F4F1E8', '#1A1A1C', 300.0, 'Z'), bevel=0.0)
    for sx in (hx0 + 0.012, hx1 - 0.012):
        cyl(0.0035, 0.002, vida_m, (sx, yk - 0.0145, hz1 - 0.006), axis='Y', bevel=0.0, segs=10)
    # uyari etiketi (sari ucgende simsek) ve muayene etiketi
    ae_uyari(x1 - 0.085, z0 + 0.108, 0.105, yk)
    kutu(x1 - 0.125, x1 - 0.045, yk - 0.0006, yk, z0 + 0.028, z0 + 0.060, yazili_kagit('#EDEAE0', '#30323A', 280.0, 'Z'), bevel=0.0)
    kutular(koyu_l, duz('#111214', 0.6), ad="Pano_koyu", bevel=0.0)
    # boru girisleri: ustten uc (rakor somunu + boru; z 2.52'deki yatay boruya), sag yandan bir (dirsekle yukari)
    for dx in (0.08, 0.20, 0.32):
        cyl(0.017, 0.014, vida_m, (x0 + dx, -0.05, z1 + 0.006), bevel=0.002, segs=6)
        boru((x0 + dx, -0.05, z1 + 0.010), (x0 + dx, -0.05, 2.52), 0.0095, gal, segs=12)
    zy, xy = z0 + 0.10, x1 + 0.07
    cyl(0.016, 0.012, vida_m, (x1 + 0.005, -0.05, zy), axis='X', bevel=0.002, segs=6)
    boru((x1 + 0.008, -0.05, zy), (xy, -0.05, zy), 0.009, gal, segs=12)
    sph(0.0105, gal, (xy, -0.05, zy))
    boru((xy, -0.05, zy), (xy, -0.05, 2.52), 0.009, gal, segs=12)
    box((0.040, 0.005, 0.014), metal('#6E7176', 0.4), (xy, -0.0605, zy + 0.20), bevel=0.001)                        # kelepce


def ae_fis(x, mat, kablo_m):
    """Coklu prize takili fis (kok acikken; yerel x'te): yuvarlak govde, kablo cikisinda kisa kilif (yerel -y'ye)."""
    cyl(0.0185, 0.024, mat, (x, 0.0, 0.053), bevel=0.004, segs=20)
    cyl(0.0055, 0.016, kablo_m, (x, -0.016, 0.058), axis='Y', bevel=0.001, segs=10)


def guc_istasyonu_ciz():
    """Tasinabilir guc istasyonu (e-bisiklet akusu sarj eder): koyu govde, dort kosede kaucuk tampon, turuncu serit, ustte
    kaucuk kaplamali tasima sapi ve bilgi etiketi; parlak siyah on panelde LCD (render'da BOS, hafif isikli: yuzdeyi arayuz
    yazar), isikli acma dugmesi, iki priz cikisi (ustunde simsek isareti), 12 V cikis, iki USB-A ve iki USB-C, havalandirma
    izgarasi; sag yaninda da izgara. Arkasindan cikan sarj kablosu coklu prize gider. Marka yazisi yok."""
    G = AE_GUC
    yp = AE_GUC_ON_Y
    govde, koyu, kck = plastik('#2B2D31', 0.45, 0.15), duz('#050506', 0.5), kaucuk()
    kok_ac("Am_guc_istasyonu", (G[0], G[1], G[2]), (0, 0, G[3]))
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl(0.018, 0.012, kck, (sx * 0.140, sy * 0.075, 0.006), bevel=0.002, segs=16)                           # ayaklar
            box((0.052, 0.052, 0.258), kck, (sx * 0.170, sy * 0.095, 0.137), bevel=0.014, seg=3)                    # kose tamponlari
    box((0.38, 0.23, 0.25), govde, (0, 0, 0.137), bevel=0.016, seg=4)
    box((0.3815, 0.2315, 0.010), plastik('#D9801A', 0.4), (0, 0, 0.222), bevel=0.0)                                  # turuncu serit
    box((0.284, 0.004, 0.200), plastik('#141518', 0.22, 0.5), (0, yp + 0.002, 0.135), bevel=0.0015)                  # on panel
    # LCD: cerceve + hafif isikli bos ekran (yuzdeyi ve cubuklari arayuz cizer)
    lx0, lx1, lz0, lz1 = AE_GUC_LCD
    lxc, lzc = (lx0 + lx1) / 2.0, (lz0 + lz1) / 2.0
    box((lx1 - lx0 + 0.014, 0.003, lz1 - lz0 + 0.014), duz('#08090A', 0.3), (lxc, yp - 0.0010, lzc), bevel=0.0)
    box((lx1 - lx0, 0.001, lz1 - lz0), M('#0B2A33', 0.12, 0.6, 1.5), (lxc, yp - 0.0028, lzc), bevel=0.0)
    # acma dugmesi (ortasinda yesil isik)
    bxd, bzd = AE_GUC_DUGME
    cyl(0.011, 0.004, metal('#9A9DA1', 0.3), (bxd, yp - 0.002, bzd), axis='Y', bevel=0.001, segs=20)
    sph(0.003, M('#3CFF6A', 0.3, 0.0, 10.0), (bxd, yp - 0.0042, bzd))
    # iki priz cikisi (sagda ustte) ve ustlerinde simsek isareti
    piric = metal('#B8923A', 0.35)
    for x in (0.072, 0.120):
        cyl(0.0205, 0.003, plastik('#2E3035', 0.4), (x, yp - 0.0015, 0.185), axis='Y', bevel=0.0008, segs=28)
        cyl(0.0165, 0.0032, koyu, (x, yp - 0.0018, 0.185), axis='Y', bevel=0.0, segs=24)
        for s in (-1, 1):
            cyl(0.0022, 0.0034, piric, (x + s * 0.008, yp - 0.0020, 0.185), axis='Y', bevel=0.0, segs=10)
    duz_cokgen([(0.096 + u * 0.018, 0.2195 + v * 0.018) for (u, v) in AE_SIMSEK], yp, duz('#F2C21A', 0.45), 0.0004, "Guc_simsek")
    # alt sira: 12 V cikis, USB-A x 2, USB-C x 2, kucuk dugme, on izgara
    cyl(0.0125, 0.004, plastik('#2E3035', 0.4), (-0.112, yp - 0.002, 0.085), axis='Y', bevel=0.001, segs=20)
    cyl(0.0095, 0.0045, koyu, (-0.112, yp - 0.002, 0.085), axis='Y', bevel=0.0, segs=18)
    koyu_l, mavi_l, gri_l = [], [], []
    for x in (-0.078, -0.052):
        koyu_l.append(((x, yp - 0.0008, 0.085), (0.015, 0.002, 0.0075), (0, 0, 0)))
        mavi_l.append(((x, yp - 0.0010, 0.0858), (0.011, 0.0022, 0.0022), (0, 0, 0)))
    for x in (-0.027, -0.008):
        koyu_l.append(((x, yp - 0.0008, 0.085), (0.010, 0.002, 0.0042), (0, 0, 0)))
    cyl(0.007, 0.003, plastik('#3A3D42', 0.45), (0.016, yp - 0.0015, 0.085), axis='Y', bevel=0.0008, segs=14)
    for i in range(8):
        koyu_l.append(((0.045 + i * 0.0125, yp - 0.0006, 0.085), (0.005, 0.002, 0.050), (0, 0, 0)))                # on izgara
    for i in range(7):
        koyu_l.append(((0.1903, 0.0, 0.085 + i * 0.016), (0.002, 0.110, 0.007), (0, 0, 0)))                        # sag yan izgara
    gri_l.append(((0.0, yp - 0.0004, 0.142), (0.268, 0.0008, 0.0012), (0, 0, 0)))                                  # bolum cizgisi
    gri_l.append(((-0.066, yp - 0.0004, 0.110), (0.110, 0.0008, 0.0012), (0, 0, 0)))
    kutular(koyu_l, koyu, ad="Guc_koyu", bevel=0.0)
    kutular(mavi_l, plastik('#2A6FD0', 0.3), ad="Guc_usb", bevel=0.0)
    kutular(gri_l, duz('#7C8086', 0.5), ad="Guc_cizgi", bevel=0.0)
    # tasima sapi: iki ayak arasinda boru, ortasi kaucuk kaplamali
    for sx in (-1, 1):
        box((0.040, 0.050, 0.012), govde, (sx * 0.135, 0, 0.266), bevel=0.004)
    yol_boru(egri([(-0.135, 0, 0.250), (-0.135, 0, 0.292), (-0.105, 0, 0.315), (0.105, 0, 0.315), (0.135, 0, 0.292), (0.135, 0, 0.250)], 8),
             0.012, plastik('#1C1D21', 0.45), segs=12, ad="Guc_sap")
    cyl(0.0168, 0.150, kck, (0, 0, 0.3165), axis='X', bevel=0.003, segs=18)
    # ustte bilgi etiketi (satirlar: dilsiz) ve kucuk uyari ucgeni; arkada sarj girisine takili fis
    box((0.100, 0.055, 0.0006), yazili_kagit('#E9E6DC', '#2A2C30', 300.0, 'Y'), (0.0, -0.066, 0.2623), bevel=0.0)
    cyl(0.009, 0.030, plastik('#141416', 0.5), (0.10, 0.128, 0.080), axis='Y', bevel=0.002, segs=12)
    kok_kapat()


def ebike_aku_ciz():
    """Sarjdaki e-bisiklet akusu (kadro alti tip; dar kenari ustunde durur, gosterge yuzu kameraya): koyu govde, turuncu
    serit, solda aluminyum uc (kilit), sagda sarj girisi ve takili fis; on yuzunde bes gosterge isigi (ucu yanik; dorduncuyu
    arayuz yakip sondurur: sarj oluyor) ve dugmesi, yaninda bilgi etiketi (satirlar ve uyari ucgeni: dilsiz)."""
    E = AE_EAKU
    kok_ac("Am_ebike_aku", (E[0], E[1], E[2]), (0, 0, E[3]))
    box((0.34, 0.070, 0.095), plastik('#1E1F23', 0.35, 0.2), (0, 0, 0.0485), bevel=0.014, seg=4)
    box((0.300, 0.0712, 0.006), plastik('#D9801A', 0.4), (0, 0, 0.073), bevel=0.0)
    box((0.030, 0.072, 0.097), aluminyum('#9EA2A8', 0.35), (-0.178, 0, 0.0485), bevel=0.012, seg=3)
    cyl(0.008, 0.004, metal('#8E9196', 0.35), (-0.178, -0.0365, 0.050), axis='Y', bevel=0.001, segs=14)             # kilit
    box((0.030, 0.072, 0.097), plastik('#2B2D31', 0.45), (0.178, 0, 0.0485), bevel=0.012, seg=3)
    cyl(0.0085, 0.028, plastik('#141416', 0.5), (0.205, 0, 0.040), axis='X', bevel=0.002, segs=12)                  # sarj fisi
    # gosterge: koyu pencere, bes isik, dugme
    box((0.100, 0.002, 0.022), duz('#0A0B0C', 0.3), (0.060, -0.0355, AE_EAKU_LED_Z), bevel=0.0)
    yanik, sonuk = M('#3CFF6A', 0.3, 0.0, 9.0), duz('#16301C', 0.3)
    for k in range(5):
        box((0.011, 0.002, 0.008), yanik if k < 3 else sonuk, (AE_EAKU_LED_X0 + k * AE_EAKU_LED_ADIM, -0.0368, AE_EAKU_LED_Z), bevel=0.0)
    cyl(0.006, 0.003, plastik('#3A3D42', 0.45), (0.099, -0.0368, AE_EAKU_LED_Z), axis='Y', bevel=0.0008, segs=14)
    # bilgi etiketi + uyari ucgeni
    box((0.120, 0.0006, 0.040), yazili_kagit('#E9E6DC', '#2A2C30', 320.0, 'Z'), (-0.085, -0.0353, 0.045), bevel=0.0)
    duz_cokgen(ae_ucgen(-0.040, 0.043, 0.024), -0.0357, duz('#F2C21A', 0.45), 0.0003, "Aku_uyari")
    kok_kapat()


def sarj_kosesi_ciz():
    """Sarj kosesi (tahtanin altinda, zeminde): duvar prizi ve fisi, duvar dibinde sarilip cirt bantla baglanmis uzatma
    kablosu, anahtarli (isikli) dortlu priz, guc istasyonu, e-bisiklet sarj aleti (sogutma kanatli, yesil isikli) ve sarjdaki
    aku. Kablolar: priz -> coklu priz (beyaz); coklu priz -> guc istasyonunun arkasi ve sarj aleti (siyah); sarj aleti -> aku."""
    beyaz, kablo, siyah = plastik('#ECE8DE', 0.4), plastik('#E8E4DA', 0.5), plastik('#141416', 0.5)
    P, S, E, G = AE_PRIZ, AE_SARJ, AE_EAKU, AE_GUC
    # duvar prizi, fis, yere inen kablo, duvar dibinde sarim
    kutu(-1.40, -1.31, -0.016, 0.0, 0.29, 0.38, plastik('#E4E0D6', 0.45), bevel=0.005)
    cyl(0.0185, 0.026, beyaz, (-1.355, -0.029, 0.335), axis='Y', bevel=0.004, segs=20)
    yol_boru(egri([(-1.355, -0.040, 0.335), (-1.356, -0.062, 0.31), (-1.358, -0.066, 0.18), (-1.362, -0.072, 0.03), (-1.355, -0.12, 0.006),
                   (-1.32, -0.20, 0.006), (-1.295, -0.27, 0.006)], 10), 0.0045, kablo, segs=7, ad="Uzatma")
    for i, (R_, z_) in enumerate(((0.075, 0.0047), (0.072, 0.0135), (0.076, 0.0222), (0.073, 0.0308))):
        torus(R_, 0.0045, kablo, (-1.22 + 0.002 * (i % 2), -0.27 - 0.002 * (i % 2), z_), seg=40, rseg=7)
    box((0.016, 0.030, 0.040), duz('#141416', 0.9), (-1.145, -0.27, 0.0178), bevel=0.004)                           # cirt bant
    box((0.016, 0.030, 0.040), duz('#141416', 0.9), (-1.295, -0.27, 0.0178), bevel=0.004)
    yol_boru(egri([(-1.22, -0.345, 0.006), (-1.17, -0.42, 0.006), (-1.11, -0.62, 0.006), (-1.12, -0.76, 0.006),
                   ae_kok_nokta(P, (-0.25, 0.0, 0.007)), ae_kok_nokta(P, (-0.19, 0.0, 0.019)), ae_kok_nokta(P, (-0.172, 0.0, 0.021))], 10),
             0.0045, kablo, segs=7, ad="Uzatma")
    # anahtarli dortlu priz
    kok_ac("Am_coklu_priz", (P[0], P[1], P[2]), (0, 0, P[3]))
    box((0.34, 0.062, 0.040), beyaz, (0, 0, 0.020), bevel=0.008, seg=3)
    cyl(0.007, 0.030, kablo, (-0.180, 0, 0.021), axis='X', bevel=0.001, segs=10)
    delik_l = []
    for k, x in enumerate((-0.115, -0.045, 0.025, 0.095)):
        cyl(0.021, 0.003, plastik('#DAD6CC', 0.4), (x, 0, 0.0405), bevel=0.0008, segs=24)
        if k < 2:
            ae_fis(x, siyah, siyah)
        else:
            cyl(0.0175, 0.0032, plastik('#C2BEB4', 0.5), (x, 0, 0.0408), bevel=0.0, segs=22)
            for s in (-1, 1):
                delik_l.append(((x + s * 0.0085, 0, 0.0424), (0.004, 0.004, 0.0006), (0, 0, 0)))
    kutular(delik_l, duz('#0A0A0B', 0.6), ad="Priz_delik", bevel=0.0)
    dx_, dy_, dz_ = AE_PRIZ_DUGME
    box((0.030, 0.036, 0.006), plastik('#D0CCC2', 0.4), (dx_, dy_, 0.042), bevel=0.002)
    box((0.022, 0.028, 0.008), M('#E0301E', 0.3, 0.2, 2.0), (dx_, dy_, dz_), rot=(0, 0.12, 0), bevel=0.002)
    kok_kapat()
    # coklu priz -> guc istasyonunun arkasindaki sarj girisi
    yol_boru(egri([ae_kok_nokta(P, (-0.115, -0.024, 0.058)), ae_kok_nokta(P, (-0.115, -0.065, 0.035)), ae_kok_nokta(P, (-0.13, -0.15, 0.006)),
                   (-1.05, -1.12, 0.006), ae_kok_nokta(G, (0.10, 0.24, 0.006)), ae_kok_nokta(G, (0.10, 0.17, 0.05)),
                   ae_kok_nokta(G, (0.10, 0.142, 0.080))], 10), 0.0035, siyah, segs=7, ad="Kablo")
    guc_istasyonu_ciz()
    # coklu priz -> sarj aleti
    yol_boru(egri([ae_kok_nokta(P, (-0.045, -0.024, 0.058)), ae_kok_nokta(P, (-0.045, -0.065, 0.035)), ae_kok_nokta(P, (-0.02, -0.15, 0.006)),
                   (-0.76, -1.08, 0.006), ae_kok_nokta(S, (-0.16, 0.0, 0.006)), ae_kok_nokta(S, (-0.097, 0.0, 0.022))], 10),
             0.0035, siyah, segs=7, ad="Kablo")
    kok_ac("Am_sarj", (S[0], S[1], S[2]), (0, 0, S[3]))
    box((0.16, 0.070, 0.042), plastik('#1C1D21', 0.4), (0, 0, 0.021), bevel=0.008, seg=3)
    kutular([((-0.055 + i * 0.012, 0.0, 0.0428), (0.006, 0.050, 0.002), (0, 0, 0)) for i in range(6)], plastik('#101113', 0.5), ad="Sarj_kanat", bevel=0.0)
    box((0.050, 0.040, 0.0005), yazili_kagit('#E9E6DC', '#2A2C30', 320.0, 'Y'), (0.035, 0.006, 0.0423), bevel=0.0)
    for sx in (-1, 1):
        cyl(0.006, 0.020, siyah, (sx * 0.088, 0, 0.022), axis='X', bevel=0.001, segs=10)
    sph(0.0035, M('#3CFF6A', 0.3, 0.0, 12.0), AE_SARJ_LED)
    kok_kapat()
    # sarj aleti -> aku (yerde yumusak bir kavis)
    yol_boru(egri([ae_kok_nokta(S, (0.097, 0.0, 0.022)), ae_kok_nokta(S, (0.16, 0.0, 0.006)), (-0.425, -1.45, 0.006), (-0.42, -1.55, 0.006),
                   ae_kok_nokta(E, (0.262, 0.0, 0.020)), ae_kok_nokta(E, (0.219, 0.0, 0.040))], 10), 0.003, siyah, segs=7, ad="Kablo")
    ebike_aku_ciz()


def arka_sol_ciz():
    """Arka duvarin sol kismi (beyaz tahtanin cevresi): tahtanin ustunde sigorta panosu (sigorta_panosu_ciz), takvimin altinda
    civide asili iki yedek dis lastik, dipte priz ve sarj kosesi (sarj_kosesi_ciz: coklu priz, guc istasyonu, sarj aleti,
    sarjdaki e-bisiklet akusu)."""
    sigorta_panosu_ciz()
    # yedek lastikler (takvimin altinda, civide)
    xl = -0.55
    boru((xl, 0.0, 1.36), (xl, -0.08, 1.37), 0.005, metal('#6E7176', 0.42), segs=8)
    for i, r in enumerate((0.31, 0.30)):
        torus(r, 0.022, kaucuk(), (xl + 0.02 * i, -0.035 - 0.04 * i, 1.36 - r - 0.01), axis='Y', seg=64, rseg=12)
    sarj_kosesi_ciz()


def ae_dortgen(kod, koseler, oran, sahne=None, renk=None):
    """Arayuzun yazdigi duz bolge (ekran, tahta basligi): koseler dunya noktalari, a sol ust, b sag ust, c sag alt, d sol alt
    (onunde durana gore). oran: eni / boyu (metre). r, g, b: yuzeyin isigi (renk verilirse bolgenin ortasinin medyani / renk;
    kendisi isik veren ekranlarda 1)."""
    uv = [resimde(*p) for p in koseler]
    isik = [1.0, 1.0, 1.0]
    if sahne is not None and renk is not None:
        try:
            import numpy as np
            h, w = sahne.shape[0], sahne.shape[1]
            cu, cv = sum(p[0] for p in uv) / 4.0, sum(p[1] for p in uv) / 4.0
            ru = 0.25 * (abs(uv[1][0] - uv[0][0]) + abs(uv[2][0] - uv[3][0])) / 2.0
            rv = 0.25 * (abs(uv[3][1] - uv[0][1]) + abs(uv[2][1] - uv[1][1])) / 2.0
            xa, xb = int((cu - ru) * w), int((cu + ru) * w)
            ya, yb = int((cv - rv) * h), int((cv + rv) * h)
            parca = sahne[max(0, h - 1 - yb):max(1, h - ya), max(0, xa):max(1, xb + 1), :3]     # _oku: satirlar alttan yukari
            if parca.size:
                isik = [round(float(max(0.05, min(1.0, np.median(parca[:, :, i]) / renk[i]))), 4) for i in range(3)]
        except Exception:
            log("HATA ekran isigi (%s)\n" % kod + traceback.format_exc())
    v = {"kod": kod}
    for ad, (u_, v_) in zip("abcd", uv):
        v[ad + "x"], v[ad + "y"] = round(u_, 5), round(v_, 5)
    v["oran"] = round(oran, 4)
    v["r"], v["g"], v["b"] = isik
    return v


def ae_ekranlar(sahne=None):
    """garaj_yerlesim.json > ekranlar: arayuzun canli / cevirili yazdigi bolgeler. lcd: guc istasyonunun ekrani (sarj yuzdesi),
    sayac: sigorta panosundaki sayacin ekrani (kWh), tahta_sol / tahta_sag: beyaz tahtadaki iki baslik (cevirili).
    cam: kepenk araligindaki cam yuzeyi (yagmur damlalari / kar taneleri), telefon: masadaki telefonun ekrani (siparis
    bildirimi); ikisi de UiAnaMenuDetay.cs, sabitlerden hesaplanir (render gerekmez: "yalniz yerlesim" kipi yazar)."""
    cik = []
    lx0, lx1, lz0, lz1 = AE_GUC_LCD
    y = AE_GUC_ON_Y - 0.0034
    cik.append(ae_dortgen("lcd", [ae_kok_nokta(AE_GUC, (lx0, y, lz1)), ae_kok_nokta(AE_GUC, (lx1, y, lz1)),
                                  ae_kok_nokta(AE_GUC, (lx1, y, lz0)), ae_kok_nokta(AE_GUC, (lx0, y, lz0))], (lx1 - lx0) / (lz1 - lz0)))
    o = ae_pano_olcu()
    cik.append(ae_dortgen("sayac", [(o['sx0'], o['sy'], o['sz1']), (o['sx1'], o['sy'], o['sz1']), (o['sx1'], o['sy'], o['sz0']), (o['sx0'], o['sy'], o['sz0'])],
                          (o['sx1'] - o['sx0']) / (o['sz1'] - o['sz0'])))
    T = AE_TAHTA
    for (kod, a0, a1, u0, u1) in AE_TAHTA_BASLIK:
        xa, xb = T['x0'] + a0 + ARKA_SOL_KAYMA, T['x0'] + a1 + ARKA_SOL_KAYMA
        za, zb = T['z1'] - u0, T['z1'] - u1
        cik.append(ae_dortgen(kod, [(xa, AE_MUREKKEP_Y, za), (xb, AE_MUREKKEP_Y, za), (xb, AE_MUREKKEP_Y, zb), (xa, AE_MUREKKEP_Y, zb)],
                              (a1 - a0) / (u1 - u0), sahne, AE_TAHTA_BEYAZ))
    # canli ayrintilar (UiAnaMenuDetay.cs): kepenk araligindaki cam ve masadaki telefonun ekrani
    cx0, cx1, cz0, cz1 = KAPI_X0 + AE_CAM_PAY, KAPI_X1 - AE_CAM_PAY, 0.004, KEPENK_ALT - 0.015
    cik.append(ae_dortgen("cam", [(cx0, AE_CAM_Y, cz1), (cx1, AE_CAM_Y, cz1), (cx1, AE_CAM_Y, cz0), (cx0, AE_CAM_Y, cz0)],
                          (cx1 - cx0) / (cz1 - cz0)))
    ew, eh, ez = AE_TEL_EKRAN

    def tel(lx, ly):
        c, s = math.cos(AE_TEL_RZ), math.sin(AE_TEL_RZ)
        return kurulum_noktasi((AE_TEL_KUR[0] + AE_TEL_OLCEK * (c * lx - s * ly), AE_TEL_KUR[1] + AE_TEL_OLCEK * (s * lx + c * ly),
                                AE_TEL_KUR[2] + AE_TEL_OLCEK * ez))
    cik.append(ae_dortgen("telefon", [tel(-ew / 2, eh / 2), tel(ew / 2, eh / 2), tel(ew / 2, -eh / 2), tel(-ew / 2, -eh / 2)], ew / eh))
    return cik


def ae_isiklar():
    """garaj_yerlesim.json > isiklar: kucuk isiklarin odadaki yeri (metre; dunya) ve arayuz pariltisinin eni / boyu (metre).
    aku: e-bisiklet akusunun DORDUNCU gosterge isigi (render'da sonuk; arayuz yakip sondurur), sarj: sarj aletinin isigi,
    istasyon: guc istasyonunun acma dugmesi, lcd: ekraninin isimasi, priz: coklu prizin isikli anahtari, sayac: sayacin darbe isigi."""
    def n(kod, p, en, boy):
        return {"kod": kod, "x": round(p[0], 4), "y": round(p[1], 4), "z": round(p[2], 4), "en": en, "boy": boy}
    lx0, lx1, lz0, lz1 = AE_GUC_LCD
    o = ae_pano_olcu()
    return [
        n("aku", ae_kok_nokta(AE_EAKU, (AE_EAKU_LED_X0 + 3 * AE_EAKU_LED_ADIM, -0.038, AE_EAKU_LED_Z)), 0.045, 0.035),
        n("sarj", ae_kok_nokta(AE_SARJ, (AE_SARJ_LED[0], AE_SARJ_LED[1], AE_SARJ_LED[2] + 0.002)), 0.09, 0.07),
        n("istasyon", ae_kok_nokta(AE_GUC, (AE_GUC_DUGME[0], AE_GUC_ON_Y - 0.005, AE_GUC_DUGME[1])), 0.06, 0.06),
        n("lcd", ae_kok_nokta(AE_GUC, ((lx0 + lx1) / 2.0, AE_GUC_ON_Y - 0.004, (lz0 + lz1) / 2.0)), 0.24, 0.14),
        n("priz", ae_kok_nokta(AE_PRIZ, (AE_PRIZ_DUGME[0], AE_PRIZ_DUGME[1], AE_PRIZ_DUGME[2] + 0.004)), 0.09, 0.07),
        n("sayac", o['led'], 0.07, 0.07),
    ]


def ae_guncelle(yol):
    """Yalniz-yerlesim kipi (render yok): diskteki yerlesim dosyasinin ekranlar (YERLERI; isiklari eski kayittan) ve isiklar
    dizilerini sabitlerden yeniden yazar."""
    try:
        with open(yol, "r", encoding="utf-8") as fh:
            veri = json.load(fh)
        eski = dict((e.get("kod"), e) for e in (veri.get("ekranlar") or []) if isinstance(e, dict))
        yeni = ae_ekranlar(None)
        for e in yeni:
            for k in ("r", "g", "b"):
                if k in eski.get(e["kod"], {}):
                    e[k] = eski[e["kod"]][k]
        veri["ekranlar"] = yeni
        veri["isiklar"] = ae_isiklar()
        with open(yol, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(veri, fh, indent=2)
            fh.write("\n")
        log("yerlesim guncellendi (ekranlar, isiklar)")
    except Exception:
        log("HATA ekran / isik yerlesimi\n" + traceback.format_exc())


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
    # Bisiklet: sag yan duvarin (kurulum duvari) dibinde, askidaki montun altinda; kamera onu egik gorur. Dolgu odanin icinden
    # (kameranin sagindan, bisikletin acik / zincir yanina dik), alcaktan ve DAR gelir (spread): kadro, catal, jantlar ve
    # aktarma secilsin, ustundeki monta, tabelaya ve masaya tasmasin; duvara dusen golgesi bisikletin arkasinda kalir.
    # Mont: ayni duvardaki askiya, odanin icinden; dar tutuldu (tabelaya ve masaya tasmasin).
    ekler = []
    bm_ = kurulum_noktasi((BIS_YER[0] + 0.52 * math.cos(math.radians(BIS_YON)), BIS_YER[1] + 0.52 * math.sin(math.radians(BIS_YON)) - 0.05, 0.50))
    if float(AYAR.get('bis_dolgu', 0.0)) > 0:
        ekler.append(isik('AREA', "Am_bis_dolgu", (bm_[0] - 2.5, bm_[1] - 0.9, 1.25), bm_, float(AYAR['bis_dolgu']), (1.0, 0.93, 0.84),
                          shape='RECTANGLE', size=1.3, size_y=0.7, spread=math.radians(100.0)))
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
# Toon'a ozel bulutlu gunduz (15.12): toon'da sabahin kendi alcak, serin-altin gunesi var (TOON_VARYANT sabah > dis); arayuz bulutlu
# gunduzde bu yamayi kullanir (yoksa sabahi). Disarisi sabahin ESKI hali: gunessiz, acik gok. Orijinal stil bunu hic cizmez
# (VARYANT_SIRA'da yok; yalniz TOON_SIRA'da).
VARYANT["bulutlu"] = dict(VARYANT["sabah"])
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


def varyant_uygula(kod, ek=None):
    """Gunes, gok, kapi dolgusu, sokak lambalari, vitrin ve neon, islak sokak ve su birikintileri: VARYANT[kod]. ek: yalniz toon'un
    verdigi ustune yazma (TOON_VARYANT[kod]['dis']: gunes, yuk, yon, gr, gok, gg, kapi, kr, su_ic, kar_ic); orijinal stil hep None."""
    global GUNES_YUK, GUNES_YON
    v = VARYANT[kod]
    if ek:
        v = dict(v)
        v.update(ek)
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
    # toon: iceride, kepenk araliginin dibinde su ve kar (toon_ic_hava_ciz; orijinal stilde bu listeler bos)
    for o in DIS.get('su_ic', []):
        o.hide_render = not bool(v.get('su_ic', False))
    for o in DIS.get('kar_ic', []):
        o.hide_render = not bool(v.get('kar_ic', False))


def toon_ic_hava_ciz():
    """YALNIZ TOON (orijinal stilde hicbir sey yapmaz): gunduz yagmurunda kepenk araligindan iceri sizan su birikintileri (koyu,
    parlak: ISLAK ZEMIN PARILTISI toon'un kademeli parlamasinda okunur) ve karda kepengin altindan iceri savrulmus ince kar
    birikintisi. Hepsi gizli; varyant_uygula yalniz TOON_VARYANT[kod]['dis'] su_ic / kar_ic verince acar. Yerler: zemindeki yag
    lekelerinden (garaj_oda_ciz: 0.85, -1.05 R 0.32; 1.45, -1.45 R 0.20) uzak, kepenk araligi x 0.25..2.20 onunde."""
    if not TOON:
        return
    DIS['su_ic'] = []
    for (x, y, R, rz) in ((0.62, -0.26, 0.24, 0.3), (1.38, -0.50, 0.30, 1.1), (1.95, -0.20, 0.18, 2.2), (0.30, -0.70, 0.16, 0.7)):
        bm = bmesh.new()
        bmesh.ops.create_circle(bm, cap_ends=True, cap_tris=False, segments=48, radius=1.08 * R)
        ob = finish(bm, "Am_su_ic", leke_mat('#0E0F11', R, 0.95), (x, y, 0.0012), (0, 0, rz), 0.0)
        try:
            ob.visible_shadow = False
        except Exception:
            pass
        ob.hide_render = True
        DIS['su_ic'].append(ob)
    km = kar_mat()
    DIS['kar_ic'] = []
    # kepengin alt kenari z = KEPENK_ALT (0.90): bu tumsekler (en cok 3 cm) ona degmez; duvar cizgisinin (y = 0) iki yanina tasar
    for (x, y, rx, ry, rz) in ((KAPI_X0 + 0.55, -0.05, 0.42, 0.13, 0.028), (KAPI_X1 - 0.50, -0.04, 0.34, 0.11, 0.022),
                               ((KAPI_X0 + KAPI_X1) / 2.0, -0.02, 0.60, 0.07, 0.015)):
        o = sph(1.0, km, (x, y, 0.0), scale=(rx, ry, rz))
        golgesiz(o)
        o.hide_render = True
        DIS['kar_ic'].append(o)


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
    if TOON:
        return toon_isik_yamalari_ciz(sahne, px_x, px_y, ornek, kodlar)     # toon: kendi yama yolu (bkz. "toon stili")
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
YERLESIM_SURUM = 7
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
    "yagmur_gece, kar, kar_gece). garaj.png yalniz ic lambalarla (taban); arayuz o anki varyantin yamasini ustune koyar. "
    "ekranlar: arayuzun canli / cevirili yazdigi duz bolgeler (UiAnaMenuEsya.cs): kod lcd (guc istasyonunun ekrani: sarj yuzdesi), "
    "sayac (sigorta panosundaki sayacin ekrani: kWh), tahta_sol / tahta_sag (beyaz tahtadaki iki baslik; render'da BOS); "
    "resim koseleri a sol ust, b sag ust, c sag alt, d sol alt; oran eni / boyu; r, g, b yuzeyin isigi (isikli ekranlarda 1). "
    "ekranlar > cam (kepenk araligindaki cam yuzeyi: yagmur damlalari / kar taneleri) ve telefon (masadaki telefonun ekrani: "
    "siparis bildirimi) UiAnaMenuDetay.cs'in cizdigi yerler; render'da karsiliklari yok. "
    "isiklar: kucuk isiklarin odadaki yeri (x, y, z metre; arayuz kamerayla resme dusurur) ve pariltinin eni / boyu (metre): "
    "aku (e-bisiklet akusunun yanip sonen gosterge isigi), sarj (sarj aleti), istasyon (guc istasyonunun dugmesi), lcd (ekranin "
    "isimasi), priz (coklu prizin isikli anahtari), sayac (sayacin darbe isigi).")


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
        # ayrinti turu 2: arayuzun yazdigi ekranlar / basliklar ve kucuk isiklar (ae_ekranlar, ae_isiklar)
        "ekranlar": ae_ekranlar(sahne),
        "isiklar": ae_isiklar(),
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


# ------------------------------------------------------------------ toon stili (KURYE_GARAJ_STIL=toon; deneme)
# Ayni sahnenin "Crossroad" tarzi ikinci hali: tamamen duz renkli, dokusuz yuzeyler; isik uc SERT kademe (aydinlik / golge / koyu
# golge), yumusak gecis ve yansima yok; golgeler siyah degil lacivert-mor; isik yayanlar (lamba, ekran, LED, vitrin) kendi
# renginde durur ama cevresine tasmaz. Kenar disleri ve gren arayuz filtresinden gelir (FircaFiltre.shader); burada cizgi yok.
# Cikti AYRI klasore (Resources/UI/AnaMenuToon/; dosya adlari ayni), orijinal render'a ve dosyalarina dokunulmaz.
#
# YONTEM (Cycles'ta kalir; EEVEE + "Shader to RGB" DEGIL): her sahne cizimi (taban, floresan sonuk, gun donemi / hava varyantlari)
# iki ayri cizimden numpy ile birlestirilir (sahne_ciz -> toon_ciz):
#   RENK  : butun malzemeler kendi DUZ temel renklerini isik olarak yayar (isik, golge, yansima, doku yok; sekme 0, az ornek):
#           her pikselin dokusuz "boya rengi". Isik yayan malzemeler kendi isima renklerini, ekran kendi resmini verir.
#   ISIK  : butun yuzeyler ayni mat beyaz (AYAR toon_beyaz); sahnenin isiklari aynen (sertlestirilmis): pikselin aldigi isik.
#           Isik yayanlar kameraya tam beyaz gorunur (Light Path > Is Camera Ray): her zaman "aydinlik" kademede kalirlar.
#   SONUC = RENK x kademe(ISIK'in parlakligi): koyu golge RENK x toon_golge, orta RENK x toon_orta, aydinlik RENK x toon_acik.
#           Esikler ilk tam karenin (taban) isik dagilimindan yuzdelikle bulunur (toon_yuzde) ve butun yamalarda AYNI kalir
#           (OUT_DIR/toon_esik.json; yalniz-yama kipi buradan okur); cfg.json'da "toon_esik": [a, b] ile elle verilebilir.
# Neden bu yol: betigin geri kalani (floresan ve gun donemi yamalari, maskeler / sirket katmanlari, bulanik kopya, yerlesim)
# Cycles'a, numpy'ye ve PNG'ye dayaniyor; bu yol onlarin hicbirini degistirmez (maske cizimi ve katman kesimi aynen calisir:
# boyanabilir parcalar notr gri kalir, katman = kademeli gri, arayuz sirket rengiyle carpar). EEVEE'de arka planda (-b) cizim,
# golge kalitesi, "Shader to RGB" ve motor adi Blender surumune gore degisiyor (4.2+ EEVEE Next, 5.x) ve burada denenemiyor;
# ayrica kademe esikleri malzemeye gomulu olurdu (yeniden render). Burada palet ve esikler cizimden SONRA uygulanir.
# Yamalar: toon'da fark yontemi (taban + (varyant - taban)) kullanilmaz, yama dogrudan varyantin kademeli cizimidir (fark, kademe
# sinirlarinda benek birakir); ayrinti asagida "TUR 2" (toon_isik_yamalari_ciz).
# Isik: toz hacmi / huzme yok (toz = 0), alan derinligi kapali, dolgu isiklari kisik (toon_dolgu), nokta / spot isiklarin boyu
# kucuk ve gunes dar (toon_isik_boy: sert golge). Sirket katmanlari, yerlesim, armalar, saat, takvim: orijinaldeki gibi.
# TUR 2 (ilk render'dan sonra):
#   - Gun donemi / hava yamalari artik TAM KARE dosyalar (yerlesimde isik = butun resim). Gece ailesi (aksam, gece, yagmur_gece,
#     kar_gece) ve yagmur / kar butun odayi yeniden cizer: kendi kademe renkleri (TOON_VARYANT), gece ve aksamda kendi esikleri
#     (o karenin isik dagilimindan: yalniz lambanin gercekten aydinlattigi yerler aydinlik kademede) ve kisilmis dolgu isiklari.
#     15.12: sabah / ogle / ikindi / bulutlu / yagmur / kar da TAM kare, her biri kendi paleti ve disari isigiyla (TOON_VARYANT).
#   - Floresan yamasi toon'da YAZILMAZ (yerlesimde floresan bos): arayuz onu hep en az yari opak cizdigi icin gece yamasinin
#     ustunde gunduz renkli bir dikdortgen kalirdi. Floresan tabana kisik (toon_floresan) ve yanik olarak gomulur.
#   - Sirket katmanlari (canta, mont, tabela) tabandan kesilir ve yamalarin USTUNDE cizilir: gece yamasinda aydinlik kalirlar.
#     Arayuzun karartabilmesi icin garaj_yerlesim.json'a isikTon yazilir (varyant basina katman bolgesindeki ortalama renk
#     orani, 15.12'den beri cevresindeki ortamla karisik, ve doygunluk "doy"); arayuz katman rengini bununla soldurup carpar
#     (UiAnaMenuGaraj.cs > AmgKatmanTonGuncelle).
#   - Desenli malzemeler (toon_desenli: harita, fotograf, yazili kagit, takvim resmi, bisiklet grafigi, delikli pano, kaldirim):
#     tek renk yerine kendi desenleri, kanal basina birkac kademeye indirilmis (posterize) halde; desen dugum agaci (goruntu
#     dokusu degil), bu yuzden indirgeme de dugumle yapilir (Gamma > Vector Math SNAP > Gamma). Tek goruntu dokusu dizustu
#     ekrani: o zaten kendi resmiyle cizilir.
#   - Gunduz: daha doygun, aydinlik kademe biraz parlak, notr (gri / bej) yuzeyler lavantaya kayar (toon_lavanta; malzeme
#     renginde, sirket rengine boyanan gri parcalar haric). Kademe sinirlari keskin: isik cizimi bulaniklastirilmaz.
#   - Isik yayanlar isik ciziminde kameraya MACENTA gorunur (beyaz yerine): patlamis beyaz yuzeyden ayirt edilir, kademe rengi
#     (gecenin soguk tonu) onlara uygulanmaz: pencere, LED ve ekranlar kendi parlak renginde kalir.
# TUR 3 (ayrinti; "kaliteden odun verme"):
#   - Isik DORT kademe (koyu, ara, orta, aydinlik; toon_yuzde uc yuzdelik): kutunun ustu / yani, kepenk dilimleri, mont dikisleri
#     gibi yuzey yonu farklari ayri kademeye duser. Gece ailesi uc kademede kalir (kendi iki yuzdeligi; gorunumu ayni).
#   - Temel rengi dugum agacina bagli BUTUN malzemeler (siva, beton, karton, ahsap, metal, kumas, kagit, tabela...) renk ciziminde
#     kendi desenleriyle cizilir (leke, soyulmus boya, catlak, damar, kir; kose kiri icin AO dugumu de calisir), parlakligi
#     toon_desen_kademe kademeye indirilmis halde (renk tonu korunur: parlaklik yuvarlanir, renk ayni oranla carpilir). Duz
#     kalmasi istenen malzeme: toon_duz (ad on eki). Kumesiz, dugumle: desenler goruntu dokusu degil.
#   - Temas golgesi: isik cizimindeki mat beyaz, AO dugumuyle kose ve nesne altlarinda koyulasir (toon_ao, toon_ao_mesafe):
#     nesneler zemine / rafa oturur. Saydam (cam) nesneler toon'da hic cizilmez (AO isinlarini kesmesinler).
#   - Isik cizimi esiklemeden once ~2 piksel bulaniklastirilir: SONUC bulanmaz (esik sonradan uygulanir, sinir yine keskin),
#     yalniz kademe sinirlarindaki benek / kum gider ve ince parcalar (kablo, vida, yazi) arkalarindaki yuzeyin kademesini alir.
#   - Gunduz daha az mavi: lavanta kaymasi yariya, sicak renklerde (R > B) dorte bire; golge kademeleri biraz daha notr.
# TUR 4 (aksam / gunduz lekeleri): tavan ve ust duvarlarda amip gibi dalgali acik krem lekeler ve sarkintilar vardi. Kaynak: genis
#   duz yuzeyde lamba / pencere isigi cok yavas degisir; isik ciziminin dusuk frekansli gurultusu (az ornek + denoiser lekesi) ve
#   tavan-duvar kosesindeki AO bu yavas gecisin izohipsini (kademe sinirini) dalgalandiriyordu; 2 px bulaniklik bu olcege yetmez.
#   - Esikten once isik parlakligi kenar korumali dusuk frekans suzgecinden gecer (kendi kendine rehberli suzgec, toon_yumusat
#     yaricap / toon_yumusat_esik kenar esigi / toon_yumusat_tekrar). Duz yuzeylerde kademe siniri buyuk, temiz egri olur; nesne
#     sinirlari ve golge kenarlari (buyuk sicrama) yerinde kalir. Ayrinti maskesi (toon_yumusat_ayrinti): kucuk pencerede isigi
#     oynayan yerler (kepenk dilimleri, kutu yuzleri, mont dikisleri, kablo) suzulmemis isigi kullanir.
#   - Asagi bakan yuzlerde (tavan) AO kapali (toon_ao_tavan): kosede sarkan koyu bant olmaz.
#   - Gece ailesi (gece, yagmur_gece, kar_gece) eskisi gibi: TOON_VARYANT'ta yumusat = 0, ao_tavan = 1 (bayt bayt ayni birlesim).
AYAR_TOON = dict(
    toon_golge=(0.36, 0.33, 0.44),        # 15.12: (0.33, 0.34, 0.58) lacivert-mor cok maviydi -> hafif mor, az doygun | koyu golge kademesi: temel renk x bu (lacivert-mor)
    toon_ara=(0.56, 0.53, 0.62),          # 15.12: eski (0.53, 0.53, 0.75) | ara kademe (dort kademede koyu ile orta arasi; verilmezse ikisinin ortasi)
    toon_orta=(0.80, 0.78, 0.82),         # 15.12: eski (0.77, 0.76, 0.92); neredeyse notr | orta kademe
    toon_acik=(1.08, 1.05, 1.02),       # aydinlik kademe (temel rengin kendisi; hafif parlak ve sicak)
    toon_gri=(0.0, 0.0, 0.0),           # aydinlik disindaki kademelerde (koyudan aciga) temel rengin griye cekilme payi (gece: laciverte gomulur)
    toon_yuzde=(20.0, 42.0, 66.0),      # esikler: taban karenin isik parlakliginin yuzdelikleri. UC deger = dort kademe (koyu %20, ara %22,
                                        # orta %24, aydinlik %34); IKI deger = uc kademe (koyu, orta, aydinlik)
    toon_esik=None,                     # elle esik (isik cizimindeki parlaklik, 0-1): kademe sinirlari, kucukten buyuge (2 ya da 3 deger)
    toon_gecis=0.004,                   # kademe sinirinin yari genisligi (parlaklik birimi; kucuk = keskin sinir)
    toon_doygunluk=1.42,                # temel renklerin doygunlugu (1 = aynen)
    toon_taban=(0.040, 0.034, 0.050),     # 15.12: eski (0.030, 0.032, 0.075) koyu lacivert -> notr koyu | en koyu renk (siyah yerine koyu lacivert): sonuc = s + (1 - s) x bu
    toon_isik_renk=0.2,                 # aydinlik kademede isigin renginin (sicak gunes, serin gok) payi (0 = tamamen duz)
    toon_isik_poz=0.0,                  # isik ciziminin pozlamasi (AYAR pozlama'ya eklenir; yalniz elle esik verildiyse onemli)
    toon_isik_bulanik=2.0,              # isik cizimine ESIKLEMEDEN ONCE kutu bulanikligi (piksel, 1920 genislikte): sinir yine keskin
                                        # (esik sonra uygulanir), kademe sinirindaki benek gider; 0 = yok
    toon_yumusat=56.0,                  # TUR 4: isigin kenar korumali dusuk frekans suzgecinin yaricapi (piksel, 1920 genislikte; 0 = kapali).
                                        # Esikten once; genis duz yuzeyde (duvar, tavan, zemin) kademe siniri buyuk, temiz egri olur
    toon_yumusat_esik=0.10,             # ... kenar esigi (en ust kademe esiginin orani): pencerede bundan kucuk isik oynamasi duzlenir,
                                        # buyuk sicrama (nesne siniri, yuz yonu, golge kenari) yerinde kalir. Buyuk = daha cok duzler
    toon_yumusat_tekrar=2,              # ... suzgecin ust uste uygulanma sayisi
    toon_yumusat_ayrinti=(0.03, 0.08),  # ... ayrinti maskesi: ~2 px pencerede isik oynamasi (en ust esige oranla) ilk degerin altinda
                                        # = duz yuzey (tam duzlenir), ikincinin ustunde = ayrinti (kepenk dilimi, kutu yuzu, dikis: aynen)
    toon_ao=0.65,                       # temas golgesi: isik cizimindeki mat beyazin kose / nesne altinda koyulasma payi (0 = kapali)
    toon_ao_mesafe=0.22,                # ... AO isinlarinin boyu (m)
    toon_ao_tavan=0.0,                  # TUR 4: asagi bakan yuzlerde (tavan) temas golgesinin payi (1 = digerleri gibi, 0 = yok): tavan-duvar
                                        # kosesinde sarkan koyu bant olmasin. Varyant basina 'ao_tavan' (gece ailesinde 1: eskisi gibi)
    toon_beyaz=0.6,                     # isik cizimindeki mat beyazin yansitmasi (sekme isigi miktari)
    toon_emisyon=1.0,                   # isik yayan malzemelerin cevreye verdigi isik carpani
    toon_dolgu=0.35,                    # dolgu isiklarinin (Am_dolgu, Am_bis_dolgu, Am_mont_dolgu) guc carpani
    toon_isik_boy=0.35,                 # nokta / spot isiklarin yumusaklik boyu carpani; gunes acisi en cok 0.6 derece
    toon_floresan=0.5,                  # floresanin isik gucu carpani (arayuz orijinalde yanik / sonuk yamayi yari yariya karistirir)
    toon_ornek_renk=48,                 # renk ciziminin ornek sayisi (kenar yumusatma; desenlerdeki AO kiri kumlanmasin)
    toon_alfa_esik=0.3,                 # alfa dokulu lekeler (yag, su): bu degerin ustu DUZ opak, alti yok
    toon_lavanta=0.15,                    # 15.12: eski 0.40 | notr (doygunlugu dusuk) malzeme renklerinin lavantaya kayma payi (0 = kapali)
    toon_lavanta_renk=(0.92, 0.92, 1.06),  # 15.12: eski (0.80, 0.84, 1.18) | ... carpilan renk (goruntu degeri)
    toon_desenli=None,                  # deseni korunan malzemeler (ad on ekleri); None = temel rengi dugume bagli HEPSI
    toon_duz=(),                        # deseni olsa da tek duz renk kalacak malzemeler (ad on ekleri; or. ["Ks_beton"])
    toon_desen_kademe=7,                # desenli malzemelerde parlaklik kademesi (kucuk = daha duz; renk tonu korunur)
    toon_gurultu_duz=True,              # TUR 5: yumusak gurultu (kagit lifi, siva lekesi, kir, kumas puruzu) desenden ORTALAMA renge
                                        # duzlenir (yapisal desen: soyulma, catlak, yazi, damar kalir). false: genlik toon_gurultu_genlik, iki kademe
    toon_gurultu_genlik=0.15,           # ... toon_gurultu_duz false iken yumusak gurultunun kalan genligi (1 ve duz false = TUR 4 gibi)
    toon_gurultu_aralik=0.2,            # ... bundan dar Map Range araligi / dik rampa / esik: gurultu keskinlestirilmis = YAPISAL (korunur)
    toon_resim_kontrast=0.22,           # ... resim dokusu: p1-p99 parlaklik araligi bundan kucuk VE
    toon_resim_kenar=0.0005,            #     keskin kenarli piksel orani bundan kucukse yumusak (duzlenir); yazi / logo / etiket kalir
    toon_resim_kenar_esik=0.15,         #     keskin kenar: komsu piksel parlaklik farki (~256 piksel genislikte)
    toon_duz_ad=("kagit", "kagid", "ka\u011f\u0131t", "k\u00e2\u011f\u0131t", "ka\u011f\u0131d", "paper", "not", "notlar", "fis", "fisi",
                 "fi\u015f", "postit"),   # ... ad kurali: adinin bir parcasi bunlardan olan malzeme desensiz DUZ renk
    toon_duz_ad_haric=("cizgili", "yazili", "basili", "baski", "form", "etiket", "harita", "foto", "takvim", "logo", "grafik",
                       "kartvizit", "afis", "tabela", "ekran", "banknot"),   # ... ama adinda bunlardan biri varsa ad kurali yok
    toon_beyaz_notr=0.6,                # acik / notr yuzeylerde (beyaz tahta, canta, mont) golge kademesinin lavanta tonunun notre cekilme
                                        # payi (0 = eskisi gibi lavanta; gece ailesinde 0: ay isigi mavisi kalir)
    toon_varyant={},                    # varyant basina ek ayar (TOON_VARYANT'in ustune): {"gece": {"golge": [..], "yuzde": [..]}}
    # TUR 6 (14.12, "detaylar cok gitmis"): YENI YONTEM "pass" (varsayilan; ayrinti: Tools/Blender/toon_gecis.py). Malzemelere
    # dokunulmaz: ORIJINAL malzemelerle tek Cycles cizimi, render pass'leri cok katmanli EXR'ye; RENK = DiffCol (butun dokular,
    # yazilar, etiketler, kir, damar aynen) x isigin kucuk olcekli ayrintisi + kademeli parlama; ISIK = gercek isik (DiffDir +
    # DiffInd ya da denoise'lu Combined / DiffCol) x AO. Ikisi eskisiyle ayni dosyalara (toon_renk.png / toon_isik.png) yazilir:
    # kademe birlesimi, esikler, varyant paletleri, yamalar AYNEN. Yukaridaki desen / gurultu / lavanta / beyaz malzeme ayarlari
    # yalniz "eski" yolda gecerli. Diger anahtarlar (toon_ayrinti_yaricap, toon_parlak_esik, toon_metal, toon_exr_codec...)
    # ve varsayilanlari toon_gecis.py > TG_VARSAYILAN; cfg.json'da hepsi verilebilir.
    toon_yontem="pass",                 # "pass" (varsayilan) | "eski" (RENK / ISIK iki cizim, malzeme degistirme, desen nicemleme)
    toon_pass_doygunluk=1.15,           # pass: DiffCol'un toplam doygunlugu (toon_doygunluk varyant oranlariyla buna olceklenir)
    toon_ayrinti_isik=0.5,              # pass: isigin yuksek frekansli bileseninin (kabarti, temas / kucuk nesne golgesi) geri eklenen payi
    toon_parlak=0.6,                    # pass: kademeli parlama (Glossy) payi (0 = yok)
    toon_renk_sade=0.0,                 # pass: istege bagli hafif renk sadelestirme (0 = KAPALI)
    toon_pass_isik_kaynak="karma",      # pass: isik nereden: "karma" | "goruntu" (denoise'lu Combined / DiffCol) | "ham" (DiffDir + DiffInd)
)
# Varyantlarin toon ayarlari (verilmeyen anahtar: gunduz varsayilani, AYAR toon_*). tam: butun kare yeniden cizilir (degilse
# yalniz kepenk cevresi). yuzde: esikler bu karenin kendi isik dagilimindan (yoksa tabanin esikleri). dolgu: dolgu isiklarinin
# ek carpani. ic: butun ic isiklarin carpani (sokak lambasi / vitrin / gok ile dengesi).
TOON_VARYANT = {
    "aksam":       dict(tam=True, yuzde=(45.0, 78.0), golge=(0.20, 0.17, 0.38), orta=(0.52, 0.42, 0.66), acik=(1.0, 0.88, 0.84),
                        gri=(0.25, 0.10), taban=(0.030, 0.026, 0.070), doygunluk=1.30, isik_renk=0.1, dolgu=0.5),
    "gece":        dict(tam=True, yumusat=0.0, ao_tavan=1.0, beyaz_notr=0.0, yuzde=(58.0, 86.0), golge=(0.09, 0.10, 0.22), orta=(0.25, 0.23, 0.48), acik=(0.80, 0.86, 1.0),
                        gri=(0.55, 0.30), taban=(0.018, 0.018, 0.055), doygunluk=1.25, isik_renk=0.0, dolgu=0.25),
    "yagmur_gece": dict(tam=True, yumusat=0.0, ao_tavan=1.0, beyaz_notr=0.0, yuzde=(58.0, 86.0), golge=(0.09, 0.10, 0.21), orta=(0.24, 0.24, 0.46), acik=(0.78, 0.85, 0.98),
                        gri=(0.60, 0.35), taban=(0.018, 0.019, 0.052), doygunluk=1.15, isik_renk=0.0, dolgu=0.25),
    "kar_gece":    dict(tam=True, yumusat=0.0, ao_tavan=1.0, beyaz_notr=0.0, yuzde=(56.0, 85.0), golge=(0.10, 0.11, 0.24), orta=(0.27, 0.26, 0.52), acik=(0.82, 0.88, 1.0),
                        gri=(0.55, 0.30), taban=(0.020, 0.021, 0.060), doygunluk=1.20, isik_renk=0.0, dolgu=0.25),
    # 15.12 (GUNDUZ FARKI): gunduz varyantlari da TAM kare (eskiden sabah / ogle / ikindi yalniz kepenk cevresini ciziyordu ve
    # ucu ayni gunduz paletinde, ayni esiklerle neredeyse ayni gorunuyordu; yagmur / kar da gunesliden zor ayriliyordu). Her biri
    # kendi paleti, kendi disari isigi (dis: varyant_uygula'ya YALNIZ toon'da giden ustune yazma; orijinal stilin VARYANT'i aynen) ve
    # gunesli olanlarda zemindeki gunes lekesi icin ayri, en parlak kademe (parlak: renk carpani; parlak_esik: isik parlakligi,
    # goruntu degeri; yalniz gunesin kepenk araligindan dusebilecegi zemin bolgesinde: toon_gunes_maske). sirket_doy: sirket rengi
    # katmanlarinin (canta, mont) bu varyantta doygunlugu (yerlesim isikTon'a "doy" olarak yazilir; arayuz bununla soldurur).
    #   sabah : serin-altin. Alcak (15 derece) altin gunes SAGA (yon -24) uzun leke atar; golgeler serin mavi, gok serin.
    #   ogle  : notr-parlak. Yuksek (58 derece) beyaz gunes araligin hemen onune kisa leke; golgeler acik ve notr.
    #   ikindi: sicak turuncu. Alcak (11 derece) turuncu gunes SOLA (yon 32) uzun leke; golgeler sicak mor, butun palet turuncu.
    #   bulutlu: (arayuz bulutlu gunduzde) gunessiz, notr gri, az doygun.
    #   yagmur: gunes yok; gri-mavi, az doygun, dusuk kontrast; iceride su birikintileri (su_ic: islak zemin parlamasi).
    #   kar   : gunes yok; soguk beyaz-mavi, yumusak (golge kademesi acik: dusuk kontrast); kepengin altinda kar (kar_ic).
    # 23.12 (kullanici: "sabah isiginda cantada garip golge olusuyor"): sabahin golge kademeleri cok koyu ve cok maviydi
    # (golge 0.30 0.34 0.52, ara 0.50 0.55 0.72; ogle: 0.44 0.43 0.50 / 0.64 0.63 0.68): sicak bej zeminde cantanin dibindeki
    # temas golgesi doygun mavi bir su birikintisi, 'ara' kademesi de cevresinde acik mavi bir halka gibi duruyordu. Golge ve ara
    # aciklastirildi, mavisi azaltildi (hala serin). RENDER EDILIP BAKILMADI; begenilmezse eski degerler yukarida.
    "sabah":       dict(tam=True, golge=(0.38, 0.40, 0.52), ara=(0.58, 0.61, 0.72), orta=(0.76, 0.80, 0.92), acik=(1.08, 1.02, 0.88),
                        taban=(0.030, 0.038, 0.070), doygunluk=1.30, isik_renk=0.45, gri=(0.10, 0.05, 0.0),
                        parlak=(1.30, 1.10, 0.74), parlak_esik=0.55, sirket_doy=1.0,
                        dis=dict(gunes=2.2, yuk=15.0, yon=-24.0, gr=(1.0, 0.80, 0.52), gok=(0.66, 0.80, 1.0), gg=0.50,
                                 kapi=15.0, kr=(0.78, 0.86, 1.0))),
    "ogle":        dict(tam=True, golge=(0.44, 0.43, 0.50), ara=(0.64, 0.63, 0.68), orta=(0.88, 0.88, 0.88), acik=(1.14, 1.13, 1.10),
                        taban=(0.050, 0.050, 0.056), doygunluk=1.38, isik_renk=0.12, gri=(0.0, 0.0, 0.0),
                        parlak=(1.32, 1.30, 1.22), parlak_esik=0.62, sirket_doy=1.0,
                        dis=dict(gunes=3.1, yuk=58.0, yon=8.0, gr=(1.0, 0.98, 0.94), gok=(0.74, 0.84, 1.0), gg=0.50,
                                 kapi=14.0, kr=(1.0, 0.98, 0.94))),
    "ikindi":      dict(tam=True, golge=(0.40, 0.26, 0.40), ara=(0.62, 0.42, 0.48), orta=(0.90, 0.70, 0.60), acik=(1.14, 0.94, 0.72),
                        taban=(0.055, 0.032, 0.040), doygunluk=1.45, isik_renk=0.50, gri=(0.0, 0.0, 0.0),
                        parlak=(1.36, 0.96, 0.56), parlak_esik=0.55, sirket_doy=1.0,
                        dis=dict(gunes=2.6, yuk=11.0, yon=32.0, gr=(1.0, 0.50, 0.22), gok=(1.0, 0.62, 0.40), gg=0.32,
                                 kapi=12.0, kr=(1.0, 0.62, 0.36))),
    "bulutlu":     dict(tam=True, golge=(0.36, 0.37, 0.45), ara=(0.54, 0.55, 0.63), orta=(0.76, 0.77, 0.82), acik=(0.97, 0.98, 1.0),
                        taban=(0.045, 0.047, 0.056), doygunluk=1.05, isik_renk=0.0, gri=(0.25, 0.18, 0.10), sirket_doy=0.85),
    "yagmur":      dict(tam=True, golge=(0.25, 0.29, 0.43), ara=(0.39, 0.44, 0.58), orta=(0.57, 0.62, 0.75), acik=(0.80, 0.85, 0.95),
                        taban=(0.040, 0.048, 0.070), gri=(0.45, 0.35, 0.25), doygunluk=0.85, isik_renk=0.0, sirket_doy=0.70,
                        dis=dict(gok=(0.52, 0.57, 0.66), gg=0.34, kapi=10.0, kr=(0.70, 0.78, 0.90), su_ic=True)),
    "kar":         dict(tam=True, golge=(0.48, 0.53, 0.72), ara=(0.64, 0.69, 0.86), orta=(0.82, 0.87, 1.0), acik=(1.02, 1.06, 1.14),
                        taban=(0.060, 0.070, 0.100), gri=(0.30, 0.22, 0.12), doygunluk=0.95, isik_renk=0.0, sirket_doy=0.82,
                        dis=dict(gok=(0.84, 0.90, 1.0), gg=0.55, kapi=18.0, kr=(0.82, 0.90, 1.0), kar_ic=True)),
}
# toon'un cizdigi varyantlar (orijinal VARYANT_SIRA + toon'a ozel bulutlu)
TOON_SIRA = VARYANT_SIRA + ("bulutlu",)
# gece ailesi ve aksam: sirket rengi katmanlarinin doygunlugu (sahnenin gece paletindeki griye cekilmeyle ayni yonde)
for _k, _doy in (("aksam", 0.72), ("gece", 0.50), ("yagmur_gece", 0.45), ("kar_gece", 0.50)):
    TOON_VARYANT[_k]['sirket_doy'] = _doy
TOON_DURUM = {}      # 'cift': malzeme adi -> (renk malzemesi, isik malzemesi); 'isikli': guc eslemesi; 'esik': (t1, t2); ortak malzemeler
TOON_PARLAKLIK = (0.2126, 0.7152, 0.0722)
_TOON_EM_RENK = ("Emission Color", "Emission")


def sahne_ciz(yol, px_x, px_y, ornek, sinir=None):
    """Sahnenin (taban, floresan, varyant) cizimi: orijinal stilde kurulumun ciz'i (aynen), toon'da toon_ciz."""
    if TOON:
        return toon_ciz(yol, px_x, px_y, ornek, sinir)
    return ciz(yol, px_x, px_y, ornek, sinir)


def _toon_gir(dugum, adlar):
    """Dugumun adlardan ilk bulunan girdisi (Blender surumune gore ad degisir); yoksa None."""
    if dugum is None:
        return None
    for a in adlar:
        if a in dugum.inputs:
            return dugum.inputs[a]
    return None


def _toon_cikis_dugumu(nt):
    cik = None
    for n in nt.nodes:
        if n.bl_idname == "ShaderNodeOutputMaterial":
            if cik is None or getattr(n, 'is_active_output', False):
                cik = n
    return cik


def _toon_bos_mat(ad):
    """Dugumlu bos malzeme (Principled silinmis). -> (malzeme, dugum agaci, cikis dugumu)"""
    m = bpy.data.materials.new(ad)
    try:
        m.use_nodes = True
    except Exception:
        pass
    _MADE['materials'].append(m)
    nt = m.node_tree
    cik = _toon_cikis_dugumu(nt)
    if cik is None:
        cik = nt.nodes.new("ShaderNodeOutputMaterial")
    for n in list(nt.nodes):
        if n.bl_idname == "ShaderNodeBsdfPrincipled":
            nt.nodes.remove(n)
    return m, nt, cik


def _toon_dogrusal(c):
    """sRGB (goruntu) degeri -> dogrusal."""
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _toon_resim_rengi(img):
    """Goruntu dokusunun ortalama rengi (dogrusal r, g, b); okunamazsa None. Bir kez hesaplanir."""
    onb = TOON_DURUM.setdefault('resim', {})
    if img is None:
        return None
    if img.name in onb:
        return onb[img.name]
    renk = None
    try:
        import numpy as np
        w, h = int(img.size[0]), int(img.size[1])
        if w * h > 0:
            a = np.empty(w * h * 4, dtype=np.float32)
            img.pixels.foreach_get(a)
            a = a.reshape(-1, 4)[::max(1, (w * h) // 65536)]
            o = [float(x) for x in a[:, :3].mean(axis=0)]
            srgb = True
            try:
                srgb = (not img.is_float) and img.colorspace_settings.name == 'sRGB'
            except Exception:
                pass
            renk = tuple(_toon_dogrusal(x) for x in o) if srgb else tuple(o)
    except Exception as e:
        log("toon: doku ortalamasi alinamadi:", img.name, e)
    onb[img.name] = renk
    return renk


def _toon_soket_rengi(sok, derinlik=0):
    """Bir renk girdisine bagli dugum agacini makul TEK renge indirir (dogrusal r, g, b); indirilemezse None.
    Goruntu dokusu: ortalama renk. Karisim: bagli (dokulu) oran seyrek maske sayilir (0.25), sabit oran aynen. Tugla: iki tugla
    renginin ortasi. Renk rampasi: duraklarin ortalamasi. Renk girdili obur dugumler (ton / doygunluk, parlaklik...): girdisi."""
    if sok is None or derinlik > 24:
        return None
    if not sok.is_linked:
        try:
            v = sok.default_value
            return tuple(float(x) for x in v[:3])
        except TypeError:
            try:
                return (float(sok.default_value),) * 3
            except Exception:
                return None
        except Exception:
            return None
    try:
        n = sok.links[0].from_node
    except Exception:
        return None
    tip = n.bl_idname
    if tip == "ShaderNodeTexImage":
        return _toon_resim_rengi(n.image)
    if tip == "ShaderNodeRGB":
        return tuple(float(x) for x in n.outputs[0].default_value[:3])
    if tip in ("ShaderNodeMixRGB", "ShaderNodeMix"):
        if tip == "ShaderNodeMixRGB":
            ifac, ia, ib = n.inputs["Fac"], n.inputs["Color1"], n.inputs["Color2"]
        else:
            if getattr(n, 'data_type', 'RGBA') != 'RGBA':
                return None
            ifac, ia, ib = n.inputs[0], n.inputs[6], n.inputs[7]
        a, b = _toon_soket_rengi(ia, derinlik + 1), _toon_soket_rengi(ib, derinlik + 1)
        if a is None or b is None:
            return a if a is not None else b
        try:
            f = 0.25 if ifac.is_linked else max(0.0, min(1.0, float(ifac.default_value)))
        except Exception:
            f = 0.25
        tur = getattr(n, 'blend_type', 'MIX')
        if tur == 'MULTIPLY':
            return tuple(x * (1.0 - f + f * y) for x, y in zip(a, b))
        if tur == 'ADD':
            return tuple(min(1.0, x + f * y) for x, y in zip(a, b))
        return tuple(x * (1.0 - f) + y * f for x, y in zip(a, b))
    if tip == "ShaderNodeTexBrick":
        a, b = _toon_soket_rengi(n.inputs["Color1"], derinlik + 1), _toon_soket_rengi(n.inputs["Color2"], derinlik + 1)
        if a is None or b is None:
            return a if a is not None else b
        return tuple((x + y) * 0.5 for x, y in zip(a, b))
    if tip == "ShaderNodeValToRGB":
        try:
            el = [tuple(float(x) for x in e.color[:3]) for e in n.color_ramp.elements]
            return tuple(sum(c[i] for c in el) / len(el) for i in range(3)) if el else None
        except Exception:
            return None
    for ad in ("Color", "Color1", "Image"):
        if ad in n.inputs:
            return _toon_soket_rengi(n.inputs[ad], derinlik + 1)
    return None


def _toon_incele(mat):
    """Malzemenin toon icin ozeti: tur ('duz' | 'isikli' | 'saydam' | 'aynen'), renk (duz temel renk, dogrusal), em_renk ve
    em_bagli (isima rengi dokuya bagli mi: ekran), alfa_bagli (alfa dokulu: yag / su lekesi), guc okuma yeri (dugum adi, girdi adi)."""
    oz = dict(tur='duz', renk=(0.5, 0.5, 0.5), em_renk=None, em_bagli=False, alfa_bagli=False, b=None, guc_yer=None, desenli=False)
    nt = getattr(mat, 'node_tree', None)
    try:
        dc = tuple(float(x) for x in mat.diffuse_color[:3])
    except Exception:
        dc = (0.8, 0.8, 0.8)
    isaretli = any(abs(x - 0.8) > 1e-4 for x in dc)      # betiklerin malzemeleri adli renklerini diffuse_color'a da yazar
    if nt is None:
        oz['renk'] = dc
        return oz
    cik = _toon_cikis_dugumu(nt)
    yuzey = None
    try:
        if cik is not None and cik.inputs["Surface"].is_linked:
            yuzey = cik.inputs["Surface"].links[0].from_node
    except Exception:
        yuzey = None
    if yuzey is None:
        oz['tur'] = 'aynen'          # yuzeyi olmayan malzeme (hacim): dokunulmaz (toon'da toz hacmi zaten kurulmaz)
        return oz
    b = yuzey if yuzey.bl_idname == "ShaderNodeBsdfPrincipled" else None
    if b is None and yuzey.bl_idname == "ShaderNodeEmission":
        r = _toon_soket_rengi(yuzey.inputs["Color"]) or dc
        oz.update(tur='isikli', renk=r, em_renk=r, em_bagli=yuzey.inputs["Color"].is_linked, guc_yer=(yuzey.name, "Strength"))
        return oz
    if b is None:
        for n in nt.nodes:
            if n.bl_idname == "ShaderNodeBsdfPrincipled":
                b = n
                break
    if b is None:
        oz['renk'] = dc
        return oz
    oz['b'] = b.name
    # temel renk: goruntu dokusu varsa ortalamasi; yoksa malzemenin adli rengi (diffuse_color); o da yoksa dugum agacindan
    temel = b.inputs["Base Color"]
    renk = None
    if temel.is_linked:
        try:
            if temel.links[0].from_node.bl_idname == "ShaderNodeTexImage":
                renk = _toon_resim_rengi(temel.links[0].from_node.image)
        except Exception:
            renk = None
    if renk is None and isaretli:
        renk = dc
    if renk is None:
        renk = _toon_soket_rengi(temel) or dc
    oz['renk'] = tuple(max(0.0, min(1.0, float(x))) for x in renk)
    # desenli (harita, fotograf, yazili kagit...): temel rengin dugum agaci renk ciziminde kademelenerek kullanilir
    secili = AYAR.get('toon_desenli')
    oz['desenli'] = bool(temel.is_linked and (secili is None or any(mat.name.startswith(a) for a in secili))
                         and not any(mat.name.startswith(a) for a in (AYAR.get('toon_duz') or ())))
    if oz['desenli'] and _toon_gk_ad_duz(mat.name):
        oz['desenli'] = False          # TUR 5 ad kurali: kagit / not / fis... desensiz duz renk
    # saydam: gecirgen cam ya da sabit dusuk alfa (saat cami, ampul cami, pano penceresi): toon'da gorunmez
    gec, alfa = _toon_gir(b, ("Transmission Weight", "Transmission")), _toon_gir(b, ("Alpha",))
    try:
        if gec is not None and not gec.is_linked and float(gec.default_value) > 0.5:
            oz['tur'] = 'saydam'
            return oz
        if alfa is not None and not alfa.is_linked and float(alfa.default_value) < 0.5:
            oz['tur'] = 'saydam'
            return oz
    except Exception:
        pass
    oz['alfa_bagli'] = bool(alfa is not None and alfa.is_linked)
    # isik yayan: guc > 0 ve renk siyah degil (ya da dokuya bagli: ekran)
    er, eg = _toon_gir(b, _TOON_EM_RENK), _toon_gir(b, ("Emission Strength",))
    # (vitrin ve neonun gucu varyanta gore 0 olabilir: onlar o an sonuk olsa da isik yayan sayilir, gucu toon_esitle izler)
    try:
        dinamik = any(m is not None and m.name == mat.name for m in [DIS.get('vitrin')] + list(DIS.get('neon', [])))
        guc = float(eg.default_value) if eg is not None else (1.0 if er is not None else 0.0)
        if er is not None and (guc > 1e-4 or dinamik):
            if er.is_linked:
                oz.update(tur='isikli', em_bagli=True, em_renk=_toon_soket_rengi(er) or oz['renk'])
            else:
                c = tuple(float(x) for x in er.default_value[:3])
                if max(c) > 1e-4:
                    oz.update(tur='isikli', em_renk=c)
            if oz['tur'] == 'isikli' and eg is not None:
                oz['guc_yer'] = (b.name, eg.name)
    except Exception as e:
        log("toon: isima okunamadi (duz sayildi):", mat.name, e)
    return oz


def _toon_lavanta(c):
    """Notr (doygunlugu dusuk) duz rengi lavantaya kaydirir (dogrusal -> dogrusal; hesap goruntu degerinde): gri / bej duvar ve
    zemin periwinkle'a doner, canli renkler (turuncu bisiklet, yesil kusak) aynen kalir."""
    k = float(AYAR.get('toon_lavanta', 0.0))
    if k <= 1e-4:
        return c
    g = [x * 12.92 if x <= 0.0031308 else 1.055 * (x ** (1.0 / 2.4)) - 0.055 for x in (max(0.0, min(1.0, float(v))) for v in c[:3])]
    en, ek = max(g), min(g)
    doy = (en - ek) / en if en > 1e-4 else 0.0
    w = k * max(0.0, min(1.0, 1.0 - doy / 0.45))
    if g[0] > g[2] * 1.06:
        w *= 0.25          # sicak renkler (bej siva, karton, ahsap): sicak kalsin
    lr = AYAR['toon_lavanta_renk']
    g = [max(0.0, min(1.0, x * (1.0 + w * (float(lr[i]) - 1.0)))) for i, x in enumerate(g)]
    return tuple(_toon_dogrusal(x) for x in g)


def _toon_ao_renk(nt, k):
    """Isik cizimindeki mat beyazin rengi: k, kose ve nesne altlarinda (AO dugumu) toon_ao kadar koyu. -> soket ya da None (AO yok)."""
    g = float(AYAR.get('toon_ao', 0.0))
    if g <= 1e-4:
        return None
    try:
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.inputs["Distance"].default_value = float(AYAR['toon_ao_mesafe'])
        try:
            ao.samples = 8
        except Exception:
            pass
        r = nt.nodes.new("ShaderNodeMapRange")
        for ad, v in (("From Min", 0.35), ("From Max", 0.95), ("To Min", k * (1.0 - g)), ("To Max", k)):
            r.inputs[ad].default_value = v
        nt.links.new(ao.outputs["AO"], r.inputs["Value"])
        try:
            # TUR 4: asagi bakan yuzlerde (tavan) AO payi: sonuc = r + (k - r) x tavan x pay; pay = 1 - ao_tavan, cizim basina
            # toon_ciz yazar (TOON_DURUM['ao_tavan_dugum']). pay 0 iken sonuc r'nin aynisi (eski davranis).
            geo = nt.nodes.new("ShaderNodeNewGeometry")
            ay = nt.nodes.new("ShaderNodeSeparateXYZ")
            nt.links.new(geo.outputs["Normal"], ay.inputs[0])
            tv = nt.nodes.new("ShaderNodeMapRange")
            for ad, v in (("From Min", -0.85), ("From Max", -0.55), ("To Min", 1.0), ("To Max", 0.0)):
                tv.inputs[ad].default_value = v
            nt.links.new(ay.outputs["Z"], tv.inputs["Value"])
            fark = nt.nodes.new("ShaderNodeMath")
            fark.operation = 'SUBTRACT'
            fark.inputs[0].default_value = k
            nt.links.new(r.outputs[0], fark.inputs[1])
            t1 = nt.nodes.new("ShaderNodeMath")
            t1.operation = 'MULTIPLY'
            nt.links.new(fark.outputs[0], t1.inputs[0])
            nt.links.new(tv.outputs[0], t1.inputs[1])
            pay = nt.nodes.new("ShaderNodeMath")
            pay.operation = 'MULTIPLY'
            pay.name = "Toon_ao_tavan_pay"
            nt.links.new(t1.outputs[0], pay.inputs[0])
            pay.inputs[1].default_value = 1.0 - float(AYAR.get('toon_ao_tavan', 1.0))
            top = nt.nodes.new("ShaderNodeMath")
            top.operation = 'ADD'
            nt.links.new(r.outputs[0], top.inputs[0])
            nt.links.new(pay.outputs[0], top.inputs[1])
            TOON_DURUM.setdefault('ao_tavan_dugum', []).append(pay)
            return top.outputs[0]
        except Exception as e:
            log("toon: tavan AO ayari kurulamadi (AO her yerde):", e)
            return r.outputs[0]
    except Exception as e:
        log("toon: AO dugumu kurulamadi (temas golgesi yok):", e)
        return None


def _toon_ortak(ad):
    """Ortak malzemeler: 'beyaz' (isik cizimindeki mat beyaz; kose ve nesne altlarinda AO ile koyulasir), 'saydam' (gorunmez)."""
    if ad in TOON_DURUM:
        return TOON_DURUM[ad]
    m, nt, cik = _toon_bos_mat("Toon_" + ad)
    if ad == 'saydam':
        d = nt.nodes.new("ShaderNodeBsdfTransparent")
    else:
        k = float(AYAR['toon_beyaz'])
        d = nt.nodes.new("ShaderNodeBsdfDiffuse")
        d.inputs["Color"].default_value = (k, k, k, 1.0)
        ao = _toon_ao_renk(nt, k)
        if ao is not None:
            nt.links.new(ao, d.inputs["Color"])
    nt.links.new(d.outputs[0], cik.inputs["Surface"])
    TOON_DURUM[ad] = m
    return m


# ---- TUR 5: yumusak gurultu duzlemesi (kagit "kamuflaj"i) ----------------------------------------------------------------
# Sorun: TUR 3'teki "butun desenli malzemeler kademeli desenle" kurali, yumusak gurultu dokularini (kagit lifi, siva lekesi,
# kir, kumas puruzu: Noise / Voronoi mesafesi / Musgrave / yumusak resim) 7 parlaklik kademesine indirince buyuk beyaz-gri-mor
# es yukselti lekeleri ("kamuflaj") yapiyordu; klipsli panolardaki kagitta yazi okunmuyordu. Videoda kagit duz krem.
# Ayrim (renk ciziminin malzeme KOPYASINDA; orijinal malzemeye dokunulmaz): temel rengin dugum agacinda her yumusak kaynagin
# (gurultu / Voronoi mesafesi / yumusak resim) temel renge giden her baglantisi izlenir. Yolda keskinlestirici varsa (dar
# Map Range: from araligi < toon_gurultu_aralik ya da STEPPED; esikleme / yuvarlama islemleri; CONSTANT ya da dik renk rampasi;
# buyuk kazancli carpma; dokunun Vector girdisi = bozulma) baglanti YAPISAL sayilir ve aynen kalir: soyulmus boya, catlak, yag /
# pas lekesi, cukurcuk, yazi kelimeleri, tugla / ahsap damari (Wave, Brick, Checker zaten kaynak sayilmaz). Keskinlestiricisiz
# (yumusak) baglanti: toon_gurultu_duz ise ORTALAMA degerine sabitlenir (desen duz ortalama renk), degilse genligi
# toon_gurultu_genlik'e iner ve iki kademe olur (ortalama +- kucuk sabit fark). Duzlemeden sonra temel renkte yapisal kaynak
# kalmadiysa kademeleme (toon_desen_kademe) atlanir: duz renk bir kademeye yuvarlanip parlakligi oynamasin.
# Resim dokusu: yerel kontrast (p1-p99 parlaklik araligi < toon_resim_kontrast) VE keskin kenar orani (komsu farki
# toon_resim_kenar_esik'ten buyuk piksellerin orani < toon_resim_kenar) dusukse yumusak (kagit / kumas fotografi); yazi, logo,
# etiket, harita, resim yuksek kontrastli: aynen kalir (kademelenir).
# Ad kurali: adinin bir parcasi toon_duz_ad'dan biri olan malzeme (kagit, paper, not, fis...) desensiz DUZ renk (toon_duz gibi);
# adinda toon_duz_ad_haric'ten biri (cizgili, yazili, form, etiket, harita, foto...) varsa ad kurali uygulanmaz (ayrim gecerli).
# Kapatma: toon_gurultu_duz = false ve toon_gurultu_genlik >= 1 (ad kurali icin toon_duz_ad = []): TUR 4 davranisi aynen.


def _toon_gk_acik():
    """Yumusak gurultu duzlemesi acik mi (cfg ile kapatilabilir)."""
    return bool(AYAR.get('toon_gurultu_duz', True)) or float(AYAR.get('toon_gurultu_genlik', 0.15)) < 0.999


def _toon_gk_ad_duz(ad):
    """Ad kurali: malzeme adinin parcalarindan biri toon_duz_ad'da (uzun anahtar: parca onunla baslar; kisa anahtar, 'not' / 'fis'
    gibi: parca, sondaki rakamlar atilinca, ona esit) ve hicbiri toon_duz_ad_haric'te degilse True (desensiz duz renk)."""
    import re
    if not _toon_gk_acik():
        return False
    anahtarlar = [str(a).lower() for a in (AYAR.get('toon_duz_ad') or ())]
    if not anahtarlar:
        return False
    parcalar = [p for p in re.split(r'[^0-9a-zçğıöşüâîû]+', ad.lower()) if p]
    parcalar = [p.rstrip('0123456789') for p in parcalar]
    haric = [str(a).lower() for a in (AYAR.get('toon_duz_ad_haric') or ())]
    if any(p.startswith(h) for p in parcalar for h in haric if h):
        return False
    for p in parcalar:
        for a in anahtarlar:
            if (len(a) >= 4 and p.startswith(a)) or p == a:
                return True
    return False


def _toon_gk_resim_yumusak(img):
    """Goruntu dokusu yumusak mi (dusuk kontrast, keskin kenarsiz: kagit / kumas fotografi) -> bool. Bir kez hesaplanir."""
    onb = TOON_DURUM.setdefault('resim_yumusak', {})
    if img is None:
        return False
    if img.name in onb:
        return onb[img.name]
    sonuc = False
    try:
        import numpy as np
        w, h = int(img.size[0]), int(img.size[1])
        if w >= 8 and h >= 8:
            a = np.empty(w * h * 4, dtype=np.float32)
            img.pixels.foreach_get(a)
            a = a.reshape(h, w, 4)
            ad = max(1, max(w, h) // 256)          # ~256 piksele indir: kenar olcusu resim boyundan bagimsiz
            a = a[::ad, ::ad]
            l = a[..., 0] * 0.2126 + a[..., 1] * 0.7152 + a[..., 2] * 0.0722
            try:
                if img.is_float:
                    l = np.clip(l, 0.0, 1.0) ** (1.0 / 2.2)      # dogrusal kayan noktali: goruntu degerine
            except Exception:
                pass
            al = a[..., 3]
            gecerli = al > 0.5
            if int(gecerli.sum()) < 64:
                gecerli = np.ones_like(al, dtype=bool)
            p1, p99 = np.percentile(l[gecerli], (1.0, 99.0))
            kontrast = float(p99 - p1)
            gx = np.abs(np.diff(l, axis=1))[gecerli[:, 1:] & gecerli[:, :-1]]
            gy = np.abs(np.diff(l, axis=0))[gecerli[1:, :] & gecerli[:-1, :]]
            es = float(AYAR.get('toon_resim_kenar_esik', 0.15))
            say = float((gx > es).sum() + (gy > es).sum())
            oran = say / max(1.0, float(gx.size + gy.size))
            sonuc = (kontrast < float(AYAR.get('toon_resim_kontrast', 0.22))
                     and oran < float(AYAR.get('toon_resim_kenar', 0.0005)))
            log("toon: resim", img.name, "kontrast %.3f, keskin kenar %.5f ->" % (kontrast, oran), "yumusak" if sonuc else "yapisal")
    except Exception as e:
        log("toon: resim incelenemedi (yapisal sayildi):", img.name, e)
        sonuc = False
    onb[img.name] = sonuc
    return sonuc


# Esikleme / yuvarlama (yumusak girdiyi sert sinirli maskeye ceviren) islemleri
_toon_GK_KESKIN_ISLEM = ('GREATER_THAN', 'LESS_THAN', 'COMPARE', 'ROUND', 'FLOOR', 'CEIL', 'TRUNC', 'SNAP', 'SIGN', 'MODULO',
                        'FLOORED_MODULO', 'FRACT', 'PINGPONG', 'WRAP')
# Temel renge degisken (yere / nesneye gore degisen) deger getiren dugumler: duzlemeden sonra biri kaldiysa desen YAPISAL
_toon_GK_DEGISKEN = ('ShaderNodeAmbientOcclusion', 'ShaderNodeNewGeometry', 'ShaderNodeAttribute', 'ShaderNodeObjectInfo',
                    'ShaderNodeLayerWeight', 'ShaderNodeFresnel', 'ShaderNodeVertexColor', 'ShaderNodeUVMap', 'ShaderNodeBevel',
                    'ShaderNodeWireframe', 'ShaderNodeLightPath', 'ShaderNodeCameraData', 'ShaderNodeParticleInfo',
                    'ShaderNodePointInfo', 'ShaderNodeHairInfo', 'ShaderNodeTangent', 'ShaderNodeGroup')


def _toon_gk_keskin_mi(n, sok):
    """n dugumu sok girdisinden gelen degeri keskinlestiriyor mu (yumusak gurultuyu sert sinirli maskeye ceviriyor mu)."""
    ar = float(AYAR.get('toon_gurultu_aralik', 0.2))
    tip = n.bl_idname
    try:
        if tip == "ShaderNodeGroup":
            return True                                        # icini bilmiyoruz: dokunma
        if getattr(sok, 'type', '') == 'VECTOR':
            return True                                        # koordinat bozulmasi (desenin yeri): dokunma
        if tip == "ShaderNodeMath":
            op = n.operation
            if op in _toon_GK_KESKIN_ISLEM:
                return True
            if op in ('MULTIPLY', 'DIVIDE', 'POWER'):
                gir = list(n.inputs)
                i = next((k for k, s in enumerate(gir) if s == sok), 0)
                o = gir[1 - i] if i < 2 else None
                if o is not None and not o.is_linked:
                    v = abs(float(o.default_value))
                    if op == 'MULTIPLY' and v >= 1.0 / max(ar, 1e-3):
                        return True                            # buyuk kazanc (sonra kirpilir): sert sinir
                    if op == 'DIVIDE' and i == 0 and v <= max(ar, 1e-3):
                        return True
                    if op == 'POWER' and i == 0 and v >= 4.0:
                        return True
            return False
        if tip == "ShaderNodeMapRange":
            if getattr(n, 'data_type', 'FLOAT') != 'FLOAT':
                return True
            if sok.name != "Value":
                return True                                    # aralik sinirini oynatan gurultu: yapisal say
            if getattr(n, 'interpolation_type', 'LINEAR') == 'STEPPED':
                return True
            a0, a1 = n.inputs["From Min"], n.inputs["From Max"]
            if a0.is_linked or a1.is_linked:
                return True
            return abs(float(a1.default_value) - float(a0.default_value)) < ar
        if tip == "ShaderNodeValToRGB":
            cr = n.color_ramp
            if cr.interpolation == 'CONSTANT':
                return True
            el = sorted(((float(e.position), e.color) for e in cr.elements), key=lambda t: t[0])
            for (p0, c0), (p1, c1) in zip(el, el[1:]):
                fark = abs(sum((c1[i] - c0[i]) * (0.2126, 0.7152, 0.0722)[i] for i in range(3)))
                if fark > 0.08 and (p1 - p0) < ar:
                    return True                                # dik gecis
            return False
    except Exception:
        return True
    return False


def _toon_gk_kaynak_ort(n, cikis):
    """Yumusak kaynagin bu cikisi icin (ortalama, yari salinim) ya da None (kaynak degil / yapisal). Renk cikisinda ortalama renk."""
    tip = n.bl_idname
    ad = cikis.name
    if tip == "ShaderNodeTexNoise" and ad in ("Fac", "Color"):
        return (0.5, 0.2)
    if tip == "ShaderNodeTexMusgrave" and ad in ("Fac", "Height"):
        return (0.0 if getattr(n, 'musgrave_type', 'FBM') == 'FBM' else 0.5, 0.2)
    if tip == "ShaderNodeTexWhiteNoise" and ad in ("Value", "Color"):
        return (0.5, 0.5)
    if tip == "ShaderNodeTexVoronoi" and ad == "Distance":
        if getattr(n, 'feature', 'F1') in ('F1', 'F2', 'SMOOTH_F1'):
            return (0.45, 0.2)
        return None                                            # kenara uzaklik: catlak / derz cizgisi (yapisal)
    if tip == "ShaderNodeTexImage" and ad == "Color":
        if _toon_gk_resim_yumusak(n.image):
            r = _toon_resim_rengi(n.image)
            if r is not None:
                return (tuple(r[:3]), 0.0)
        return None
    return None


def _toon_gurultu_duzle(nt, b, ad=""):
    """Renk ciziminin malzeme KOPYASINDA temel renge giden yumusak gurultu baglantilarini duzler (ustteki TUR 5 aciklamasi).
    -> True: temel renkte hala yapisal desen var (kademele); False: desen tamamen yumusakti (kademeleme atlanir)."""
    temel = b.inputs["Base Color"]
    if not temel.is_linked:
        return False
    if not _toon_gk_acik():
        return True
    # temel rengin yukari akisindaki dugumler
    yukari = set()
    yigin = [temel.links[0].from_node]
    while yigin:
        n = yigin.pop()
        if n.name in yukari:
            continue
        yukari.add(n.name)
        for s in n.inputs:
            for l in s.links:
                if not getattr(l, 'is_muted', False):
                    yigin.append(l.from_node)
    bellek = {}

    def akis(sok, derinlik=0):
        """sok girdisinden temel renge giden yollarin turleri: {'y'} yumusak, 'k' keskinlesen; bos = temel renge ulasmaz."""
        n = sok.node
        if n.name == b.name:
            return {'y'} if sok.name == "Base Color" else set()
        if n.name not in yukari or derinlik > 64:
            return set()
        anahtar = (n.name, sok.identifier)
        if anahtar in bellek:
            return bellek[anahtar]
        bellek[anahtar] = set()                                # dongu korumasi
        alt = set()
        for c in n.outputs:
            for l in c.links:
                if not getattr(l, 'is_muted', False):
                    alt |= akis(l.to_socket, derinlik + 1)
        if alt and _toon_gk_keskin_mi(n, sok):
            alt = {'k'}
        bellek[anahtar] = alt
        return alt

    duz = bool(AYAR.get('toon_gurultu_duz', True))
    g = 0.0 if duz else max(0.0, min(1.0, float(AYAR.get('toon_gurultu_genlik', 0.15))))
    # once butun baglantilar siniflanir (sonra degistirilir: eklenen dugumler siniflamayi bozmasin)
    secilen = []
    for ad_n in list(yukari):
        n = nt.nodes.get(ad_n)
        if n is None:
            continue
        for c in n.outputs:
            ort = _toon_gk_kaynak_ort(n, c)
            if ort is None:
                continue
            for l in list(c.links):
                if not getattr(l, 'is_muted', False) and akis(l.to_socket) == {'y'}:
                    secilen.append((n, c, l, ort))
    sayi = 0
    for n, c, l, ort in secilen:
        hedef = l.to_socket
        try:
            o, yari = ort
            if isinstance(o, tuple) or c.type == 'RGBA':
                oc = o if isinstance(o, tuple) else (o, o, o)
                # renk: ortalama renk ile karistir (duz: oran 0 = ortalama; degilse genlik kadar doku)
                try:
                    k = nt.nodes.new("ShaderNodeMixRGB")
                    k.blend_type = 'MIX'
                    ifac, ia, ib, cik = k.inputs["Fac"], k.inputs["Color1"], k.inputs["Color2"], k.outputs["Color"]
                except Exception:
                    k = nt.nodes.new("ShaderNodeMix")
                    k.data_type = 'RGBA'
                    ifac, ia, ib, cik = k.inputs[0], k.inputs[6], k.inputs[7], k.outputs[2]
                ifac.default_value = g
                ia.default_value = (float(oc[0]), float(oc[1]), float(oc[2]), 1.0)
                nt.links.remove(l)
                nt.links.new(c, ib)
                nt.links.new(cik, hedef)
            elif duz:
                # sayi: ortalamaya sabitlenir (carpan 0)
                k = nt.nodes.new("ShaderNodeMath")
                k.operation = 'MULTIPLY_ADD'
                k.inputs[1].default_value = 0.0
                k.inputs[2].default_value = float(o)
                nt.links.remove(l)
                nt.links.new(c, k.inputs[0])
                nt.links.new(k.outputs[0], hedef)
            else:
                # iki kademe: ortalama +- (yari salinim x genlik)
                f = nt.nodes.new("ShaderNodeMath")
                f.operation = 'SUBTRACT'
                f.inputs[1].default_value = float(o)
                sg = nt.nodes.new("ShaderNodeMath")
                sg.operation = 'SIGN'
                k = nt.nodes.new("ShaderNodeMath")
                k.operation = 'MULTIPLY_ADD'
                k.inputs[1].default_value = float(yari) * g
                k.inputs[2].default_value = float(o)
                nt.links.remove(l)
                nt.links.new(c, f.inputs[0])
                nt.links.new(f.outputs[0], sg.inputs[0])
                nt.links.new(sg.outputs[0], k.inputs[0])
                nt.links.new(k.outputs[0], hedef)
                f.name = "ToonGurultu_fark"
                sg.name = "ToonGurultu_isaret"
            k.name = "ToonGurultu"
            sayi += 1
        except Exception as e:
            log("toon: gurultu duzlenemedi (aynen):", ad, n.name, e)
    # duzlemeden sonra temel renkte degisken (yapisal) kaynak kaldi mi
    yapisal = False
    gorulen = set()
    yigin = [temel.links[0].from_node] if temel.is_linked else []
    while yigin and not yapisal:
        n = yigin.pop()
        if n.name in gorulen or n.name.startswith("ToonGurultu"):
            continue
        gorulen.add(n.name)
        if n.bl_idname.startswith("ShaderNodeTex") or n.bl_idname in _toon_GK_DEGISKEN:
            yapisal = True
            break
        for s in n.inputs:
            for l in s.links:
                if not getattr(l, 'is_muted', False):
                    yigin.append(l.from_node)
    if sayi:
        log("toon: yumusak gurultu", "duzlendi" if duz else "kisildi", ad, sayi, "baglanti;", "yapisal desen var" if yapisal else "desen yok")
    return yapisal


def _toon_renk_mat(mat, oz):
    """RENK cizimindeki malzeme: duz rengini (isik yayan: isima rengini / ekran resmini) isik olarak yayar. Alfa ya da isima rengi
    dokuya bagliysa malzemenin KOPYASI uzerinde (bagli dugumler kopyada durur); degilse tek dugumlu yeni malzeme.
    -> (malzeme, isima dugumunun adi)"""
    isikli = oz['tur'] == 'isikli'
    desenli = bool(oz.get('desenli')) and not isikli
    if oz['b'] is not None and (oz['alfa_bagli'] or desenli or (isikli and oz['em_bagli'])):
        m = mat.copy()
        m.name = "Toon_renk_" + mat.name
        _MADE['materials'].append(m)
        nt = m.node_tree
        b = nt.nodes.get(oz['b'])
        cik = _toon_cikis_dugumu(nt)
    else:
        m, nt, cik = _toon_bos_mat("Toon_renk_" + mat.name)
        b = None
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.0
    c = oz['em_renk'] if isikli and oz['em_renk'] is not None else oz['renk']
    if not isikli and not desenli and mat.name not in TOON_DURUM.get('boyanir', ()):
        c = _toon_lavanta(c)
    em.inputs["Color"].default_value = (c[0], c[1], c[2], 1.0)
    if b is not None and isikli and oz['em_bagli']:
        nt.links.new(_toon_gir(b, _TOON_EM_RENK).links[0].from_socket, em.inputs["Color"])
    elif b is not None and desenli:
        try:
            # deseni kademele: parlaklik goruntu (gamma) uzayinda en yakin kademeye yuvarlanir, renk ayni oranla carpilir (ton
            # korunur; kanal basina yuvarlama lekelerde renk kaymasi yapardi). En koyu kademe adimin yarisi (tam siyah yok).
            yapisal = _toon_gurultu_duzle(nt, b, mat.name)    # TUR 5: yumusak gurultu ortalamaya (kamuflaj lekesi yok)
            adim = 1.0 / max(1, int(AYAR['toon_desen_kademe']) - 1)
            kay = b.inputs["Base Color"].links[0].from_socket
            son_renk = kay                 # desen tamamen yumusakti (duzlendi): kademeleme yok
            if yapisal:
                bw = nt.nodes.new("ShaderNodeRGBToBW")
                nt.links.new(kay, bw.inputs[0])
                lg = _islem(nt, 'POWER', _islem(nt, 'MAXIMUM', bw.outputs[0], 1e-4), 1.0 / 2.2)
                q = _islem(nt, 'MAXIMUM', _islem(nt, 'SNAP', _islem(nt, 'ADD', lg, adim * 0.5), adim), adim * 0.5)
                f = _islem(nt, 'POWER', _islem(nt, 'DIVIDE', q, lg), 2.2)
                son_renk = _karistir(nt, 1.0, kay, f, 'MULTIPLY')
            if mat.name not in TOON_DURUM.get('boyanir', ()):
                lv = _toon_lavanta(oz['renk'])
                oran = tuple(lv[i] / max(1e-4, oz['renk'][i]) for i in range(3))
                if any(abs(x - 1.0) > 1e-3 for x in oran):
                    son_renk = _karistir(nt, 1.0, son_renk, oran, 'MULTIPLY')
            nt.links.new(son_renk, em.inputs["Color"])
        except Exception as e:
            log("toon: desen kademelenemedi (duz renk):", mat.name, e)
    son = em.outputs[0]
    if b is not None and oz['alfa_bagli']:
        es = nt.nodes.new("ShaderNodeMath")
        es.operation = 'GREATER_THAN'
        nt.links.new(_toon_gir(b, ("Alpha",)).links[0].from_socket, es.inputs[0])
        es.inputs[1].default_value = float(AYAR['toon_alfa_esik'])
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mx = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(es.outputs[0], mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(em.outputs[0], mx.inputs[2])
        son = mx.outputs[0]
    nt.links.new(son, cik.inputs["Surface"])
    m.diffuse_color = (c[0], c[1], c[2], 1.0)
    return m, em.name


def _toon_isik_mat(mat, oz):
    """ISIK cizimindeki isik yayan malzeme: sahneye kendi rengiyle isik verir (mat beyaz + isima), kameraya tam beyaz gorunur
    (her zaman aydinlik kademe). Gucu 0 iken (gunduz neon) siradan mat beyaz gibi davranir (toon_esitle 'acik' degerini yazar).
    -> (malzeme, isima dugumunun adi, kamera anahtari dugumunun adi)"""
    m, nt, cik = _toon_bos_mat("Toon_isik_" + mat.name)
    k = float(AYAR['toon_beyaz'])
    df = nt.nodes.new("ShaderNodeBsdfDiffuse")
    df.inputs["Color"].default_value = (k, k, k, 1.0)
    em = nt.nodes.new("ShaderNodeEmission")
    c = oz['em_renk'] if oz['em_renk'] is not None else oz['renk']
    em.inputs["Color"].default_value = (c[0], c[1], c[2], 1.0)
    em.inputs["Strength"].default_value = 0.0
    top = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(df.outputs[0], top.inputs[0])
    nt.links.new(em.outputs[0], top.inputs[1])
    kam = nt.nodes.new("ShaderNodeEmission")
    kam.inputs["Color"].default_value = (1.0, 0.0, 1.0, 1.0)     # macenta isaret: toon_birlestir isik yayani bundan tanir
    kam.inputs["Strength"].default_value = 4.0
    lp = nt.nodes.new("ShaderNodeLightPath")
    carp = nt.nodes.new("ShaderNodeMath")
    carp.operation = 'MULTIPLY'
    nt.links.new(lp.outputs["Is Camera Ray"], carp.inputs[0])
    carp.inputs[1].default_value = 0.0
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(carp.outputs[0], mx.inputs[0])
    nt.links.new(top.outputs[0], mx.inputs[1])
    nt.links.new(kam.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], cik.inputs["Surface"])
    return m, em.name, carp.name


def toon_cift(mat):
    """Malzemenin toon karsiliklari: (RENK cizimindeki, ISIK cizimindeki). Ilk istendiginde kurulur; kurulamazsa malzemenin
    kendisi (o parca orijinal gorunumuyle kalir, log'a yazilir)."""
    ciftler = TOON_DURUM.setdefault('cift', {})
    if mat.name in ciftler:
        return ciftler[mat.name]
    cift = (mat, mat)
    try:
        oz = _toon_incele(mat)
        if oz['tur'] == 'saydam':
            cift = (_toon_ortak('saydam'), _toon_ortak('saydam'))
        elif oz['tur'] == 'isikli':
            rm, r_em = _toon_renk_mat(mat, oz)
            im, i_em, i_kam = _toon_isik_mat(mat, oz)
            TOON_DURUM.setdefault('isikli', []).append(dict(asil=mat, oz=oz, renk=rm, renk_em=r_em, isik=im, isik_em=i_em, isik_kam=i_kam))
            cift = (rm, im)
        elif oz['tur'] == 'duz':
            cift = (_toon_renk_mat(mat, oz)[0], _toon_ortak('beyaz'))
    except Exception:
        log("HATA toon malzemesi (orijinal kaldi):", mat.name, "\n" + traceback.format_exc())
        cift = (mat, mat)
    ciftler[mat.name] = cift
    return cift


def toon_esitle():
    """Isik yayan malzemelerin o anki gucunu (varyant_uygula vitrin ve neonu degistirir) toon karsiliklarina yazar: gucu 0 olan
    (gunduz neon, sonuk vitrin) siradan duz renkli yuzeydir; yanan kendi renginde ve kameraya 'aydinlik' gorunur."""
    for k in TOON_DURUM.get('isikli', []):
        try:
            oz = k['oz']
            guc = 1.0
            if oz['guc_yer'] is not None:
                guc = float(k['asil'].node_tree.nodes[oz['guc_yer'][0]].inputs[oz['guc_yer'][1]].default_value)
            acik = guc > 1e-4
            em = k['renk'].node_tree.nodes[k['renk_em']]
            if not oz['em_bagli']:
                c = (oz['em_renk'] or oz['renk']) if acik else oz['renk']
                em.inputs["Color"].default_value = (c[0], c[1], c[2], 1.0)
                em.inputs["Strength"].default_value = min(1.0, guc) if acik else 1.0
            else:
                em.inputs["Strength"].default_value = min(1.0, guc) if acik else 0.0
            nt = k['isik'].node_tree
            nt.nodes[k['isik_em']].inputs["Strength"].default_value = guc * float(AYAR['toon_emisyon']) if acik else 0.0
            nt.nodes[k['isik_kam']].inputs[1].default_value = 1.0 if acik else 0.0
        except Exception as e:
            log("toon: isima eslenemedi:", getattr(k.get('asil'), 'name', '?'), e)


def _toon_slotlar():
    """Sahnedeki butun ag / egri / yazi verilerinin malzeme yuvalari: [(veri, [malzemeler])] (o anki, yani ORIJINAL malzemeler)."""
    liste, gorulen = [], set()
    for o in SC.objects:
        me = getattr(o, 'data', None)
        if me is None or not hasattr(me, 'materials'):
            continue
        anahtar = (o.type, me.name)
        if anahtar in gorulen:
            continue
        gorulen.add(anahtar)
        liste.append((me, [me.materials[i] for i in range(len(me.materials))]))
    return liste


def _toon_uygula(slotlar, hangi):
    """Yuvalara toon karsiliklarini koyar (hangi: 0 RENK, 1 ISIK). Once butun karsiliklar kurulur, sonra gucler eslenir."""
    for me, mats in slotlar:
        for i, m in enumerate(mats):
            if m is not None:
                me.materials[i] = toon_cift(m)[hangi]
    toon_esitle()


def _toon_geri(slotlar):
    for me, mats in slotlar or ():
        for i, m in enumerate(mats):
            try:
                me.materials[i] = m
            except Exception:
                pass


def _toon_parlaklik(a, np):
    return a[:, :, 0] * TOON_PARLAKLIK[0] + a[:, :, 1] * TOON_PARLAKLIK[1] + a[:, :, 2] * TOON_PARLAKLIK[2]


def _toon_esik_yolu():
    return os.path.join(OUT_DIR, "toon_esik.json")


def _toon_esik_bul(isik, np, yuzde=None):
    """Kademe esikleri (isik cizimindeki parlaklik; kucukten buyuge, 2 ya da 3 deger): cfg'deki toon_esik ya da bu karenin
    yuzdelikleri (yuzde; None: toon_yuzde). Isik yayanlarin macenta isareti az piksel: yuzdeligi kaydirmaz."""
    e = AYAR.get('toon_esik')
    if e and yuzde is None:
        t = [float(x) for x in e]
    else:
        l = _toon_parlaklik(isik, np)
        y = yuzde if yuzde is not None else AYAR['toon_yuzde']
        t = [float(np.percentile(l, float(x))) for x in y]
        # uclar: cok karanlik / cok patlamis karede de butun kademeler kalsin (tam beyaz piksel her zaman aydinlik)
        n = len(t)
        t[-1] = max(0.04 * n, min(0.90, t[-1]))
        for i in range(n - 2, -1, -1):
            t[i] = min(t[i], t[i + 1] - 0.03)
        t[0] = max(0.03, t[0])
    for i in range(1, len(t)):
        t[i] = max(t[i], t[i - 1] + 0.01)
    return tuple(min(0.999, x) for x in t)


def _kutu2(a, r, np):
    """Iki kez ust uste kutu bulanikligi (yaricap r / 2 + r / 2: cadir cekirdek; tek kutunun kare izi kalmaz)."""
    h = max(1, int(round(r / 2.0)))
    return _kutu_bulanik(_kutu_bulanik(a, h, np), h, np)


def _toon_rehberli(p, r, eps, np):
    """Kendi kendine rehberli suzgec (guided filter, He 2010): r yaricapli pencerede degisimi eps'ten kucuk yerler pencerenin
    ortalamasina iner (duz yuzeydeki yavas isik gecisi ve leke gurultusu), buyuk sicramalar (nesne siniri, yuz yonu) yerinde kalir."""
    m = _kutu2(p, r, np)
    v = np.maximum(_kutu2(p * p, r, np) - m * m, 0.0)
    a = v / (v + eps)
    b = m - a * m
    return _kutu2(a, r, np) * p + _kutu2(b, r, np)


def _toon_yumusat(l, px_x, birim, ayar, np):
    """Isik parlakligini ESIKLEMEDEN ONCE genis duz yuzeylerde dusuk frekansa indirir (duvar / tavan / zemin): kademe siniri
    isik gurultusunun ve denoiser lekelerinin izohipsi olmaz, temiz buyuk egriler kalir. Kucuk ayrinti (kepenk dilimleri, kutu
    yuzleri, mont dikisleri, kablo) ayrinti maskesiyle korunur: orada isik aynen kalir. birim: esiklerin olcusu (en ust esik)."""
    r = int(round(float(ayar('yumusat') or 0.0) * px_x / 1920.0))
    if r < 2:
        return l
    birim = max(1e-3, float(birim))
    eps = (float(ayar('yumusat_esik')) * birim) ** 2
    q = l
    for _ in range(max(1, int(ayar('yumusat_tekrar') or 1))):
        q = _toon_rehberli(q, r, eps, np)
    # ayrinti maskesi: kucuk pencerede (~2 px) parlaklik oynamasi buyukse orasi ayrintidir, isik aynen kalir
    rs = max(1, int(round(2.0 * px_x / 1920.0)))
    mo = _kutu_bulanik(l, rs, np)
    d = np.sqrt(np.maximum(_kutu_bulanik(l * l, rs, np) - mo * mo, 0.0)) / birim
    d0, d1 = [float(x) for x in ayar('yumusat_ayrinti')]
    x = np.clip((d - d0) / max(1e-6, d1 - d0), 0.0, 1.0)
    w = 1.0 - x * x * (3.0 - 2.0 * x)
    w = np.clip(_kutu_bulanik(w, 2 * rs, np), 0.0, 1.0) ** 2      # ayrintinin cevresi de korunur (yumusak gecis)
    return (l + (q - l) * w).astype(np.float32)


def toon_birlestir(renk, isik, px_x, np, tv=None, esik=None):
    """RENK x kademe(ISIK) -> (h, w, 4) opak dizi (goruntu degerleri). tv: varyantin toon ayarlari (toon_varyant; None: gunduz
    varsayilani). esik: kademe sinirlari (2 deger: koyu / orta / aydinlik; 3 deger: koyu / ara / orta / aydinlik); None:
    TOON_DURUM['esik'] (tabanin esikleri)."""
    def ayar(ad):
        if tv is not None and tv.get(ad) is not None:
            return tv[ad]
        return AYAR.get('toon_' + ad)
    hh, ww = min(renk.shape[0], isik.shape[0]), min(renk.shape[1], isik.shape[1])
    a = renk[:hh, :ww, :3].astype(np.float32)
    ham = isik[:hh, :ww, :3].astype(np.float32)
    # isik yayanlar kameraya macenta gorunur: m = 1 (kenarlarda kismi). Isik hesabinda beyaz sayilir, kademe rengi uygulanmaz.
    m = np.clip((np.minimum(ham[:, :, 0], ham[:, :, 2]) - ham[:, :, 1] - 0.3) / 0.5, 0.0, 1.0)[:, :, None]
    li = ham * (1.0 - m) + m
    r = int(round(float(AYAR['toon_isik_bulanik']) * px_x / 1920.0))
    if r >= 1:
        li = _kutu_bulanik(li, r, np)      # esikten once: sinir keskin kalir, benek gider
    l = _toon_parlaklik(li, np)
    esikler = list(esik if esik is not None else TOON_DURUM['esik'])
    g = max(1e-4, float(AYAR['toon_gecis']))
    l = _toon_yumusat(l, px_x, esikler[-1], ayar, np)       # TUR 4: genis duz yuzeylerde kademe siniri temiz, buyuk egri
    l = np.maximum(l, m[:, :, 0])

    def vek(v):
        return np.array([float(x) for x in v[:3]], dtype=np.float32)
    golge, orta, acik = vek(ayar('golge')), vek(ayar('orta')), vek(ayar('acik'))
    if len(esikler) >= 3:
        ara = vek(ayar('ara')) if (tv is None or tv.get('ara') is not None or tv.get('golge') is None) else (golge + orta) * 0.5
        renkler = [golge, ara, orta, acik]
        esikler = esikler[:3]
    else:
        renkler = [golge, orta, acik]
    k = float(ayar('isik_renk'))
    if k > 1e-4:
        # isigin rengi (sicak gunes / lamba, serin gok): genis bulanik, yalniz aydinlik kademede ve kisik (yuzey duz kalsin)
        lb = _kutu_bulanik(li, max(2, int(round(0.012 * px_x))), np)
        kro = np.clip(lb / np.maximum(_toon_parlaklik(lb, np), 1e-3)[:, :, None], 0.75, 1.25)
        renkler[-1] = renkler[-1] * (1.0 + k * (kro - 1.0))
    gri = a.mean(axis=2, keepdims=True)
    a = np.clip(gri + (a - gri) * float(ayar('doygunluk')), 0.0, 1.0)
    gri = a.mean(axis=2, keepdims=True)
    kg = [float(x) for x in ayar('gri')]
    # beyazlarda mavilik (14.12, gercek pass verisi): acik ve notr renkli yuzeylerde (beyaz tahta, termal canta, mont) golge
    # kademelerinin lavanta tonu bu payla notre cekilir (yalniz koyulasir, morarmaz). 0 = eskisi gibi
    bn = float(ayar('beyaz_notr') or 0.0)
    mw = None
    if bn > 1e-4:
        la = _toon_parlaklik(a, np)
        dy = a.max(axis=2) - a.min(axis=2)
        mw = (np.clip((la - 0.50) / 0.30, 0.0, 1.0) * (1.0 - np.clip((dy - 0.08) / 0.17, 0.0, 1.0)))[:, :, None] * bn
    # uc kademede gri = (koyu, orta); dort kademede (koyu, ara, orta); eksik deger 0
    s = np.zeros_like(a)
    onceki = None
    for i, c in enumerate(renkler):
        if i < len(esikler):
            x = np.clip((l - (esikler[i] - g)) / (2.0 * g), 0.0, 1.0)
            w = (x * x * (3.0 - 2.0 * x))[:, :, None]
            if onceki is not None:
                w = np.minimum(onceki, w)
        else:
            w = 0.0
        pay = (1.0 if onceki is None else onceki) - w          # bu kademenin payi
        kgi = kg[i] if (i < len(kg) and i < len(renkler) - 1) else 0.0
        if mw is not None:
            cg = float(c.mean())
            c = c + (cg - c) * mw
        s = s + (a + (gri - a) * kgi) * c * pay
        onceki = w
    s = np.clip(s, 0.0, 1.0)
    # 15.12: gunes lekesi (yalniz tv 'parlak' ve gunes maskesi varsa: gunduz varyantlari; gece ailesinde yok, birlesim aynen).
    # Zeminde gunesin dogrudan vurdugu yer en ust esigin de ustundeki isikla (parlak_esik) BESINCI, gunes renkli kademeye cikar.
    pk = tv.get('parlak') if tv is not None else None
    gm = tv.get('_gunes_maske') if tv is not None else None
    if pk is not None and gm is not None and gm.shape[0] >= hh and gm.shape[1] >= ww:
        pe = max(float(tv.get('parlak_esik') or 0.55), float(esikler[-1]) + 0.05)
        x = np.clip((l - (pe - g)) / (2.0 * g), 0.0, 1.0)
        wp = (x * x * (3.0 - 2.0 * x)) * gm[:hh, :ww] * (1.0 - m[:, :, 0])
        sp = np.clip(a * vek(pk), 0.0, 1.0)
        s = s * (1.0 - wp[:, :, None]) + sp * wp[:, :, None]
        log("toon: gunes lekesi kademesi esik %.3f, %.2f%% piksel" % (pe, 100.0 * float((wp > 0.5).mean())))
    tb = vek(ayar('taban'))
    s = s + (1.0 - s) * tb
    s = s * (1.0 - m) + a * m          # isik yayanlar: kendi renkleri (parlak; gece tonu ve taban uygulanmaz)
    cik = np.ones((hh, ww, 4), dtype=np.float32)
    cik[:, :, :3] = np.clip(s, 0.0, 1.0)
    return cik


def toon_ciz(yol, px_x, px_y, ornek, sinir=None, tv=None):
    """ciz'in toon hali (ayni cagri): RENK ve ISIK girdileri (OUT_DIR/toon_renk.png, toon_isik.png) once yazilir: "pass"
    yonteminde (varsayilan, TUR 6) orijinal malzemelerle TEK cizimin render pass'lerinden (toon_pass_ciz), "eski"de iki cizimle
    (toon_eski_ciz). Sonra kademeli birlesim yol'a yazilir (toon_ciz_birlestir; iki yontemde ayni)."""
    y_renk, y_isik = os.path.join(OUT_DIR, "toon_renk.png"), os.path.join(OUT_DIR, "toon_isik.png")
    if not (toon_pass_mi() and toon_pass_ciz(y_renk, y_isik, px_x, px_y, ornek, sinir, tv)):
        toon_eski_ciz(y_renk, y_isik, px_x, px_y, ornek, sinir, tv)
    renk, isik = _oku(y_renk), _oku(y_isik)
    toon_ciz_birlestir(yol, renk, isik, px_x, sinir, tv)


def toon_tg():
    """toon_gecis.py'nin ad alani (pass yontemi; ilk istendiginde ayri bir ad alaninda calistirilir, sonra bellekte)."""
    g = globals()
    if g.get('_TOON_TG') is None:
        kok = os.environ.get("KURYE_TYCOON_KOK", "")
        adaylar = [os.path.join(kok, "Tools", "Blender", "toon_gecis.py")] if kok else []
        try:
            adaylar.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "toon_gecis.py"))
        except Exception:
            pass
        adaylar.append("toon_gecis.py")
        yol = next((a for a in adaylar if os.path.exists(a)), adaylar[0])
        ns = {'__name__': 'toon_gecis', '__file__': yol}
        with open(yol, encoding="utf-8") as fh:
            exec(compile(fh.read(), yol, 'exec'), ns)
        g['_TOON_TG'] = ns
    return g['_TOON_TG']


def toon_pass_mi():
    """cfg toon_yontem: "pass" (varsayilan) mi, "eski" mi."""
    return str(AYAR.get('toon_yontem', 'pass')).strip().lower() != "eski"


def toon_pass_ciz(y_renk, y_isik, px_x, px_y, ornek, sinir=None, tv=None):
    """YENI YONTEM (toon_gecis.py): orijinal malzemelerle tek cizim (ornek, denoiser, isiklar: o anki sahne; toz / alan derinligi
    toon'da zaten kapali), render pass'leri -> eski yolun RENK ve ISIK dosyalari (y_renk, y_isik; ayni anlam ve bicim). Hata olursa
    log'a yazar ve False doner (cagiran eski yolla cizer)."""
    t0 = time.time()
    try:
        tg = toon_tg()
        ay = tg['tg_ayar'](AYAR)
        y_exr = os.path.join(OUT_DIR, "toon_gecis.exr")
        g = tg['tg_ciz'](SC, lambda y: ciz(y, px_x, px_y, ornek, sinir), y_exr, AYAR.get('toon_ao_mesafe'), ay, log)
        tavan = (tv or {}).get('ao_tavan')
        if tavan is None:
            tavan = AYAR.get('toon_ao_tavan', 1.0)
        poz = float(AYAR['pozlama']) + float(AYAR.get('toon_isik_poz', 0.0))
        doy = float(ay('toon_pass_doygunluk')) / max(1e-3, float(AYAR.get('toon_doygunluk', 1.0)))
        renk, isik, bilgi = tg['tg_renk_isik'](g, ay, poz, px_x, doy, tavan, log)
        _yaz(renk, y_renk)
        _yaz(isik, y_isik)
        log("toon pass: tek cizim + birlesim %.0f sn" % (time.time() - t0), bilgi)
        return True
    except Exception:
        log("UYARI toon pass: bu ve SONRAKI cizimler eski yontemle (RENK + ISIK; yontemler karismasin)\n"
            + traceback.format_exc().replace("Traceback (most recent call last):", "Iz (en son cagri sonda):"))
        AYAR['toon_yontem'] = "eski"
        return False


def toon_eski_ciz(y_renk, y_isik, px_x, px_y, ornek, sinir=None, tv=None):
    """ESKI YONTEM (toon_yontem "eski"; pass yolu hata verirse de): RENK (duz emisyon malzemeleri) ve ISIK (mat beyaz + AO)
    cizimleri y_renk / y_isik'e. Malzeme yuvalari cizimden sonra orijinallerine doner."""
    vs, cy = SC.view_settings, SC.cycles
    onceki = (vs.view_transform, vs.look, vs.exposure)
    ayarlar = {}
    for ad in ("use_denoising", "max_bounces", "use_adaptive_sampling"):
        try:
            ayarlar[ad] = getattr(cy, ad)
        except Exception:
            pass
    bg = DIS.get('bg')
    bg_guc = None
    slotlar = _toon_slotlar()
    try:
        try:
            vs.view_transform = 'Standard'       # renkler ve isik miktari bozulmadan (AgX egri uygular)
            vs.look = 'None'
        except Exception:
            pass
        # 1) RENK: duz renkler isik olarak; isik, golge, sekme yok; gok kendi renginde
        vs.exposure = 0.0
        _toon_uygula(slotlar, 0)
        for ad, deger in (("use_denoising", False), ("max_bounces", 0), ("use_adaptive_sampling", False)):
            try:
                setattr(cy, ad, deger)
            except Exception:
                pass
        if bg is not None:
            bg_guc = bg.inputs[1].default_value
            bg.inputs[1].default_value = 1.0
        ciz(y_renk, px_x, px_y, max(8, min(int(ornek), int(AYAR['toon_ornek_renk']))), sinir)
        if bg is not None:
            bg.inputs[1].default_value = bg_guc
            bg_guc = None
        for ad, deger in ayarlar.items():
            try:
                setattr(cy, ad, deger)
            except Exception:
                pass
        # 2) ISIK: mat beyaz yuzeyler, sahnenin isiklari
        _toon_uygula(slotlar, 1)
        toon_ao_tavan(tv)
        vs.exposure = float(AYAR['pozlama']) + float(AYAR['toon_isik_poz'])
        ciz(y_isik, px_x, px_y, ornek, sinir)
    finally:
        _toon_geri(slotlar)
        if bg is not None and bg_guc is not None:
            bg.inputs[1].default_value = bg_guc
        for ad, deger in ayarlar.items():
            try:
                setattr(cy, ad, deger)
            except Exception:
                pass
        try:
            vs.view_transform = onceki[0]
            vs.look = onceki[1]
        except Exception:
            pass
        vs.exposure = onceki[2]


def toon_ciz_birlestir(yol, renk, isik, px_x, sinir=None, tv=None):
    """toon_ciz'in ikinci yarisi (iki yontemde ayni): esikler (ilk tam karede bulunur, diske yazilir), kademe birlesimi -> yol."""
    import numpy as np
    if 'esik' not in TOON_DURUM and tv is not None and sinir is None and tv.get('yuzde') is not None:
        pass      # yalniz-yama kipinde esik dosyasi yok ama bu varyant kendi esigini buluyor: taban esigi gerekmez
    elif 'esik' not in TOON_DURUM:
        TOON_DURUM['esik'] = _toon_esik_bul(isik, np)
        if sinir is not None or tv is not None:
            log("UYARI toon: esikler tam kareden degil bir kirpintidan bulundu (once tam uretim calismali):", TOON_DURUM['esik'])
        else:
            try:
                with open(_toon_esik_yolu(), "w", encoding="utf-8", newline="\n") as fh:
                    json.dump({"esik": [round(x, 5) for x in TOON_DURUM['esik']]}, fh)
                    fh.write("\n")
            except Exception as e:
                log("toon: esikler yazilamadi:", e)
        log("toon esikleri (kademe sinirlari, koyudan aciga):", TOON_DURUM['esik'])
    esik = None
    if tv is not None and tv.get('yuzde') is not None:
        if sinir is None:
            esik = _toon_esik_bul(isik, np, tv['yuzde'])      # gece / aksam: bu karenin kendi dagilimi
            log("toon esikleri (varyant):", esik)
        else:
            log("UYARI toon: varyant esigi yalniz tam karede bulunur; tabanin esikleri kullanildi")
    cik = toon_birlestir(renk, isik, px_x, np, tv, esik)
    _yaz(cik, yol)
    log("yazildi (toon)", yol, "%dx%d" % (cik.shape[1], cik.shape[0]))


def toon_ao_tavan(tv=None):
    """Isik cizimindeki mat beyazin tavan AO payini varyanta gore yazar (tv 'ao_tavan'; yoksa AYAR toon_ao_tavan)."""
    v = (tv or {}).get('ao_tavan')
    if v is None:
        v = AYAR.get('toon_ao_tavan', 1.0)
    for d in TOON_DURUM.get('ao_tavan_dugum', []):
        try:
            d.inputs[1].default_value = 1.0 - float(v)
        except Exception as e:
            log("toon: tavan AO yazilamadi:", e)


def toon_gunes_maske(px_x, px_y):
    """Gunesin kepenk araligindan (x KAPI_X0..KAPI_X1, z 0..KEPENK_ALT; duvar y = 0) iceri dusebilecegi ZEMIN dortgeni (o anki
    GUNES_YUK / GUNES_YON), resimde: (px_y, px_x) 0-1 dizi, satirlar alttan yukari (_oku gibi), kenari yumusak ve biraz genis.
    toon_birlestir 'parlak' kademeyi (gunes lekesi) yalniz burada uygular: ic lambalarin parlak yerleri (tavan ampulunun zemindeki
    havuzu, masa lambasi) gunes rengine boyanmaz. Golgede kalan yerler isik esigini gecmedigi icin dortgenin icinde de boyanmaz."""
    import numpy as np
    g = gunes_yonu()
    s_ = KEPENK_ALT / max(1e-3, -g.z)
    dx, dy = g.x * s_, g.y * s_
    pay = 0.12                                    # duvar kalinligi / ray payi (m)
    kose = [(KAPI_X0 - pay, pay, 0.0), (KAPI_X1 + pay, pay, 0.0), (KAPI_X1 + pay + dx, dy - pay, 0.0), (KAPI_X0 - pay + dx, dy - pay, 0.0)]
    # oda icinde kal (sag yan duvar x = ODA_X1; leke duvara tirmanirsa orasi aydinlik kademede kalir)
    kose = [(min(max(x, ODA_X0), ODA_X1), max(y, ODA_Y_ON + 0.4), z) for (x, y, z) in kose]
    pts = []
    for p in kose:
        u, v = resimde(*p)
        pts.append((u * px_x, (1.0 - v) * px_y))  # alttan yukari satir
    yy, xx = np.mgrid[0:px_y, 0:px_x].astype(np.float32)
    xx += 0.5
    yy += 0.5
    # dortgen disbukey; isaret, koselerin sirasina gore (iki yonde de calissin)
    ic_ = np.ones((px_y, px_x), dtype=bool)
    alan = 0.0
    for i in range(4):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % 4]
        alan += x0 * y1 - x1 * y0
    isaret = 1.0 if alan >= 0.0 else -1.0
    for i in range(4):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % 4]
        ic_ &= ((x1 - x0) * (yy - y0) - (y1 - y0) * (xx - x0)) * isaret >= 0.0
    m = ic_.astype(np.float32)
    r = max(2, int(round(18.0 * px_x / 1920.0)))
    m = np.clip(_kutu_bulanik(m, r, np) * 2.0, 0.0, 1.0)      # biraz genislet, kenari yumusat
    log("toon: gunes lekesi bolgesi %.1f%% (yuk %.0f, yon %.0f)" % (100.0 * float(m.mean()), GUNES_YUK, GUNES_YON))
    return m


def toon_varyant(kod):
    """Varyantin toon ayarlari: TOON_VARYANT + cfg'deki toon_varyant[kod] (liste / sayi). Bos sozluk: gunduz varsayilani."""
    tv = dict(TOON_VARYANT.get(kod, {}))
    try:
        tv.update((AYAR.get('toon_varyant') or {}).get(kod, {}))
    except Exception as e:
        log("toon: cfg toon_varyant okunamadi:", kod, e)
    return tv


def toon_ic_isik(tv=None):
    """Ic isiklarin gucunu varyanta gore ayarlar (tv None: taban gucleri). ic: hepsinin carpani, dolgu: dolgu isiklarinin ek carpani."""
    ic = float((tv or {}).get('ic', 1.0))
    dolgu = float((tv or {}).get('dolgu', 1.0))
    for lo, guc, dolgu_mu in TOON_DURUM.get('ic_isik', []):
        try:
            lo.data.energy = guc * ic * (dolgu if dolgu_mu else 1.0)
        except Exception:
            pass


def toon_isik_yamalari_ciz(sahne, px_x, px_y, ornek, kodlar=None):
    """isik_yamalari_ciz'in toon hali. Her yama TAM KARE bir dosyadir (yerlesimde isik = butun resim):
    tam varyantlar (TOON_VARYANT tam=True: 15.12'den beri HEPSI, toon'a ozel bulutlu dahil: TOON_SIRA) butun kareyi kendi kademe
    renkleri / esikleri / isiklariyla (dis: disari isiginin toon ustune yazmasi) yeniden cizer, opak yazilir; tam olmayan bir
    varyant (cfg ile) yalniz kepenk cevresini (isik_yama_alani) cizer, dosyanin geri kalani saydamdir, kirpintinin kenarlari
    yumusak. Gunesli varyantlarda zemindeki gunes lekesi ayri kademe (toon_gunes_maske). Fark yontemi yok.
    -> (dikdortgen = butun kare, yazilan kodlar)"""
    import numpy as np
    alan = isik_yama_alani(px_x, px_y)
    yazilan = []
    t0 = time.time()
    for kod in (TOON_SIRA if kodlar is None else kodlar):
        try:
            tv = toon_varyant(kod)
            varyant_uygula(kod, tv.get('dis'))
            toon_ic_isik(tv)
            yk = os.path.join(OUT_DIR, "isik_%s.png" % kod)
            cik = np.zeros((px_y, px_x, 4), dtype=np.float32)
            if tv.get('tam') and tv.get('parlak') is not None:
                g_ = DIS.get('gunes')
                if g_ is not None and not g_.hide_render and float(g_.data.energy) > 0.0:
                    tv['_gunes_maske'] = toon_gunes_maske(px_x, px_y)      # gunes lekesinin kademesi yalniz burada
            if tv.get('tam'):
                toon_ciz(yk, px_x, px_y, ornek, None, tv)
                k1 = _oku(yk)
                hh, ww = min(px_y, k1.shape[0]), min(px_x, k1.shape[1])
                cik[:hh, :ww, :3] = k1[:hh, :ww, :3]
                cik[:hh, :ww, 3] = 1.0
            else:
                toon_ciz(yk, px_x, px_y, ornek, alan, tv)
                k1 = _oku(yk)
                x0, y0, x1, y1 = alan
                hh, ww = min(y1 - y0, k1.shape[0]), min(x1 - x0, k1.shape[1])
                yum = float(max(12, int(60 * px_x / 1920)))
                ys = np.minimum(np.arange(hh), np.arange(hh)[::-1]).astype(np.float32)[:, None]
                xs = np.minimum(np.arange(ww), np.arange(ww)[::-1]).astype(np.float32)[None, :]
                al = np.clip((np.minimum(ys, xs) + 0.5) / yum, 0.0, 1.0)
                al = al * al * (3.0 - 2.0 * al)
                # satirlar alttan yukari (Blender): kirpintinin alt satiri resmin px_y - y1 satiri (bkz. _kirp)
                cik[px_y - y1:px_y - y1 + hh, x0:x0 + ww, :3] = k1[:hh, :ww, :3] * (al > 0.0)[:, :, None]
                cik[px_y - y1:px_y - y1 + hh, x0:x0 + ww, 3] = al
            hedef = os.path.join(CIKTI, "%s_isik_%s.png" % (ONEK, kod))
            _yaz(cik, hedef)
            yazilan.append(kod)
            log("isik yamasi (toon)", kod, "tam kare" if tv.get('tam') else "kepenk cevresi", "%.2f MB" % (os.path.getsize(hedef) / 1048576.0))
        except Exception:
            log("HATA isik yamasi", kod, "(atlandi)\n" + traceback.format_exc())
    toon_ic_isik(None)
    varyant_uygula("ic")
    TOON_DURUM['yazilan'] = list(yazilan)
    log("isik yamalari (toon) %.0f sn" % (time.time() - t0))
    return (0, 0, px_x, px_y), yazilan


def toon_yerlesim_ek(sahne):
    """garaj_yerlesim.json'a toon'a ozel ek: isikTon = [{kod, r, g, b, doy}]: sirket katmanlarinin (canta, mont) bulundugu
    piksellerde (ve cevresinde: ortam) varyant yamasinin ortalama renginin tabana orani; doy: katman renginin doygunlugu. Katmanlar tabandan kesilir ve yamalarin ustunde cizilir; arayuz
    katmanin boyama rengini bu oranla carparsa katman da gece yamasiyla birlikte kararir. Maske yoksa ya da okunamazsa yazilmaz."""
    import numpy as np
    maske = TOON_DURUM.get('maske')
    if maske is None:
        return
    yol = os.path.join(CIKTI, ONEK + "_yerlesim.json")
    try:
        with open(yol, "r", encoding="utf-8") as fh:
            veri = json.load(fh)
        tonlar = []
        # 15.12 (gece / aksamda parlayan canta ve mont): oran eskiden YALNIZ maskenin altindan (gri boyali canta / mont) alinirdi;
        # orasi masa lambasina yakin, gece ortami ~%42'ye inerken katmanlar ~%73'te kaliyordu. Simdi parlaklik orani maskenin
        # (pay 0.3) ve hemen cevresindeki halkanin (ortam; pay 0.7) geometrik karisimi: katmanlar ortamla birlikte kararir, lambaya
        # yakin oldugu kadar biraz aydinlik kalir. Renk tonu (gecenin mavisi) maskenin kendi oranindan. "doy": katman renginin bu
        # varyanttaki doygunlugu (TOON_VARYANT sirket_doy; arayuz rengi bu oranda griye ceker: gece paleti renkleri griye ceker).
        def _lum(c):
            return c[..., 0] * TOON_PARLAKLIK[0] + c[..., 1] * TOON_PARLAKLIK[1] + c[..., 2] * TOON_PARLAKLIK[2]
        mk = (maske > 0.5).astype(np.float32)
        px = float(sahne.shape[1])
        r_ic, r_dis = max(2, int(round(6.0 * px / 1920.0))), max(4, int(round(32.0 * px / 1920.0)))
        halka_t = (_kutu_bulanik(mk, r_dis, np) > 0.01) & ~(_kutu_bulanik(mk, r_ic, np) > 0.01)
        for kod in TOON_DURUM.get('yazilan', []):
            y = _oku(os.path.join(CIKTI, "%s_isik_%s.png" % (ONEK, kod)))
            if y.shape[0] != sahne.shape[0] or y.shape[1] != sahne.shape[1] or maske.shape != y.shape[:2]:
                continue
            sec = (maske > 0.5) & (y[:, :, 3] > 0.5)
            halka = halka_t & (y[:, :, 3] > 0.5)
            if int(sec.sum()) < 50:
                oran = (1.0, 1.0, 1.0)      # yama katmanlarin bolgesini degistirmiyor (kirpinti yama)
            else:
                a, b = y[:, :, :3][sec].mean(axis=0), sahne[:, :, :3][sec].mean(axis=0)
                oran = [float(max(0.05, min(1.5, a[i] / max(1e-3, b[i])))) for i in range(3)]
                if int(halka.sum()) >= 200:
                    lm = float(_lum(a)) / max(1e-3, float(_lum(b)))
                    lh = float(_lum(y[:, :, :3][halka]).mean()) / max(1e-3, float(_lum(sahne[:, :, :3][halka]).mean()))
                    hedef = (max(1e-3, lm) ** 0.3) * (max(1e-3, lh) ** 0.7)
                    k = hedef / max(1e-3, lm)
                    oran = [float(max(0.05, min(1.5, o * k))) for o in oran]
                    log("toon isikTon", kod, "maske %.3f halka %.3f -> %.3f" % (lm, lh, hedef))
            doy = float(toon_varyant(kod).get('sirket_doy', 1.0))
            tonlar.append({"kod": kod, "r": round(oran[0], 4), "g": round(oran[1], 4), "b": round(oran[2], 4), "doy": round(doy, 3)})
        veri["isikTon"] = tonlar
        with open(yol, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(veri, fh, indent=2)
            fh.write("\n")
        log("yerlesim (toon): isikTon", tonlar)
    except Exception:
        log("HATA toon yerlesim eki (atlandi)\n" + traceback.format_exc())


def toon_hazirla(yukle=False):
    """Sahne ve isiklar kurulduktan sonra, cizimden once: isiklar sertlesir ve azalir. yukle: yalniz-yama kipi (KURYE_GARAJ_SADECE):
    esikler tam uretimin yazdigi dosyadan okunur (yamalar tabanla ayni kademelere otursun)."""
    kd, kb = float(AYAR['toon_dolgu']), float(AYAR['toon_isik_boy'])
    for lo in ISIKLAR:
        try:
            ld = lo.data
            if lo.name.startswith(("Am_dolgu", "Am_bis_dolgu", "Am_mont_dolgu")):
                ld.energy = ld.energy * kd
            if ld.type == 'SUN':
                ld.angle = min(ld.angle, math.radians(0.6))
            elif ld.type in ('POINT', 'SPOT'):
                ld.shadow_soft_size = ld.shadow_soft_size * kb
        except Exception as e:
            log("toon: isik ayarlanamadi:", lo.name, e)
    # ic isiklar (gunes, kapi dolgusu ve sokak lambalari disindakiler) ve gucleri: varyantlar bunlari carpar (toon_ic_isik)
    dis = [DIS.get('gunes'), DIS.get('kapi')] + list(DIS.get('lambalar', []))
    TOON_DURUM['ic_isik'] = [(lo, float(lo.data.energy), lo.name.startswith(("Am_dolgu", "Am_bis_dolgu", "Am_mont_dolgu")))
                             for lo in ISIKLAR if not any(lo is d for d in dis)]
    # sirket rengine boyanan parcalarin malzemeleri: notr gri KALIR (lavantaya kaydirilmaz; arayuz sirket rengiyle carpar)
    boyanir = set()
    for o in list(ANA) + list(IKINCIL):
        try:
            for m in o.data.materials:
                if m is not None:
                    boyanir.add(m.name)
        except Exception:
            pass
    TOON_DURUM['boyanir'] = boyanir
    # karsiliklar simdi kurulur (varyant_uygula'dan ONCE: neon ve vitrin yanikken incelenir); sonradan takilan malzemeler
    # (islak / karli zemin, sonuk floresan) ilk kullanildiklarinda (toon_cift)
    n = 0
    for me, mats in _toon_slotlar():
        for m in mats:
            if m is not None:
                toon_cift(m)
                n += 1
    for m in [DIS.get('vitrin')] + list(DIS.get('neon', [])) + [FLORESAN.get('yanik'), FLORESAN.get('sonuk')]:
        if m is not None:
            toon_cift(m)
    # butun malzemesi saydam olan nesneler (saat cami, ampul cami, pano penceresi) hic cizilmez: gorunmezlerdi ama AO isinlarini
    # keserlerdi (arkalarindaki kadran / sigortalar kararirdi)
    sy, gizlenen = TOON_DURUM.get('saydam'), 0
    if sy is not None:
        for o in SC.objects:
            me = getattr(o, 'data', None)
            if me is None or not hasattr(me, 'materials') or len(me.materials) == 0:
                continue
            if all(m is not None and toon_cift(m)[0] is sy for m in me.materials):
                o.hide_render = True
                gizlenen += 1
        log("toon: %d saydam nesne gizlendi" % gizlenen)
    log("toon malzemeleri: %d yuva, %d malzeme, %d isik yayan" % (n, len(TOON_DURUM.get('cift', {})), len(TOON_DURUM.get('isikli', []))))
    if yukle and not AYAR.get('toon_esik'):
        try:
            with open(_toon_esik_yolu(), "r", encoding="utf-8") as fh:
                e = json.load(fh)["esik"]
            TOON_DURUM['esik'] = tuple(float(x) for x in e)
            log("toon esikleri (diskten):", TOON_DURUM['esik'])
        except Exception as e:
            log("UYARI toon: %s okunamadi; esikler ilk yamadan bulunacak (tabanla tutmayabilir)" % _toon_esik_yolu(), e)
    log("toon stili: toz ve alan derinligi kapali, dolgu x%.2f, isik boyu x%.2f" % (kd, kb))


# ------------------------------------------------------------------ canli nesneler (ana menunun tiklanabilir esyalari)
# Ana menude (UiAnaMenuEtkilesim.cs) dort esya tiklaninca oynar: bisikletin ARKA TEKERI doner (serbest disli: kaset ve pedallar
# durur), askidaki MONT ve TABELA duvarin duzleminde sallanir (sonumlu), yerdeki CANTA yana sallanir. Sahne resmi egilmez: her biri
# AYRI katmandir (Kurulum montundaki yontem, kurulum_sahne.py > mk_uret'in genel hali); dosyalar Resources/UI/AnaMenu(Toon)/Canli/:
#   <kod>_arka.png      nesnesiz sahne (nesne gizli: sallananlarda golgesi de yok; tekerde golgesi kalir); alfa yalniz nesnenin ve
#                       golgesinin degistirdigi yerde (cevresiyle sinirli)
#   <kod>_golge.png     sallananlarin duvara / yere dusen golgesi (siyah, alfa = karartma; toon: maskeden kaydirilmis yumusak leke)
#   <kod>.png           nesnenin kendisi (ondeki nesneler kameraya gorunmezken cizilir: arkada kalan parcasi da tam), alfa = kaplama
#   <kod>_ana.png / <kod>_ikincil.png   sirket rengine boyanan parcalarin gri isigi (garaj_katman_* ile ayni kazanc), alfa = maske
#   <kod>_on.png        onundeki nesneler (teker: kadro, zincir, aktarici, kaset; mont: kask), sahne.png'den; hareket etmez, ustte
#   <kod>_on_ana.png / <kod>_on_ikincil.png, <kod>_arka_ana.png / <kod>_arka_ikincil.png   (u358: montun onundeki kaskin kabugu
#                       sirket ana rengi) on / arka katmaninda gorunen, nesneye ait olmayan boyanan parcalar: sahne (on) ya da
#                       nesnesiz cizim (arka) x katman kazanci, alfa = o katmanin alfasi x nesnesiz maskedeki boyanan payi.
#                       Arayuz on / arka katmaninin ustunde sirket rengiyle boyar (kayit: on_ana, on_ikincil, arka_ana, arka_ikincil).
#   <kod>_v_<v>.png, <kod>_arka_v_<v>.png, <kod>_on_v_<v>.png   isik varyantlari: diskteki garaj_isik_<v>.png yamasindan KESILIR
#                       (render yok): nesne ve onundekiler yamanin kendi pikselleri, arka taban x cevrenin varyant / taban orani;
#                       alfa x yamanin alfasi. Arayuz ustteki yamanin o anki saydamligiyla tabanin ustune koyar (dikis olmaz).
# garaj_yerlesim.json > canli > nesneler: kod, x0..y1 (katmanlarin yeri), px, py (donme noktasi), ux, uy / vx, vy (hareket
# duzleminde 1 m'nin resimdeki karsiligi: tekerde tekerin duzlemi, sallananlarda duvarin / cantanin on yuzunun duzlemi; arayuz
# donmeyi bu duzlemde yapar: resimde elips / egik), sicak (tiklanan dikdortgen), dosya / golge / ana / ikincil / on, varyantlar.
# "zil" kaydi: yalniz sicak (gidondaki zil; render yok). Saat (yerlesim > saat) ve kepenk icin render gerekmez (arayuz).
# HIZLI KIP: KURYE_GARAJ_SADECE=canli (hepsi) ya da canli_mont / canli_canta / canli_tabela / canli_teker (virgulle): sahne kurulur;
# garaj.png, katmanlar ve yamalar CIZILMEZ (diskten okunur), yalniz nesnenin cevresindeki kucuk dikdortgen birkac kez cizilir.
# Tam uretim de sonunda bunlari yazar. Dosyalar ya da canli kaydi yoksa arayuz o esyayi oynatmaz (saat, kepenk ve zil yine calisir).
CANLI_KODLAR = ("mont", "tabela")   # u253: teker ve canta artik kare (garaj kareleri: pedal, zil, canta kapagi)
CANLI_KLASOR = "Canli"
# katman dikdortgenine pay (px, 1920 genislikte; golge ve sallanma payi dahil): sol, sag, ust, alt
CANLI_PAY = {"mont": (46, 46, 8, 26), "canta": (34, 34, 26, 16), "tabela": (30, 30, 14, 34), "teker": (20, 20, 20, 20)}
CANLI_TOON_PAY = 24   # toon: kademe birlesiminin suzgecleri kirpintinin kenarinda tam kareden ayrilir; kenar nesneden uzak dursun
CANLI_GRUP = {}       # cizimde yakalanan nesneler: tabela, tabela_aski, canta, bisiklet, teker, masa, raf, ampul
CANLI_BILGI = {}      # teker_kok (bisikletin koku), teker_x
CANLI_TEKER_HARIC = ("Mtb_hizli_sokme", "Mtb_mil", "Mtb_somun")     # tekerle donmeyen (mil, somun, cabuk sokme kolu)
CANLI_SURUM = 1


def canli_yakala(ad, fn):
    """fn'nin (kurulum_ciz ile bir cizim) cizdigi gorunur nesneleri CANLI_GRUP[ad]'a yazar."""
    n0 = len(OBJS)
    try:
        fn()
    finally:
        CANLI_GRUP[ad] = [o for o in OBJS[n0:] if not o.hide_render]


def canli_bisiklet():
    """Bisikleti cizer; arka tekerin nesnelerini (mtb_teker'in on=False cagrisi) ve bisikletin kokunu yakalar. kurulum_sahne.py
    degismez: mtb_teker yalniz bu cizim boyunca sarilir (ayni ad alani)."""
    eski = globals()['mtb_teker']

    def yakala(x, on=False, mt=None):
        n0 = len(OBJS)
        kok = globals().get('ROOT')
        eski(x, on, mt)
        if not on:
            CANLI_GRUP['teker'] = [o for o in OBJS[n0:] if not o.hide_render and not o.name.startswith(CANLI_TEKER_HARIC)]
            CANLI_BILGI['teker_kok'] = kok
            CANLI_BILGI['teker_x'] = float(x)
    globals()['mtb_teker'] = yakala
    try:
        canli_yakala('bisiklet', lambda: kurulum_ciz(bisiklet_ciz))
    finally:
        globals()['mtb_teker'] = eski


def _canli_kutu(o):
    """Nesnenin dunya sinir kutusu (x0, x1, y0, y1, z0, z1) ya da None (resim_kutusu'nun yerel kutusu + _dunya)."""
    me = getattr(o, 'data', None)
    if me is None or not hasattr(me, 'vertices') or len(me.vertices) == 0:
        return None
    xs = [1e9, -1e9, 1e9, -1e9, 1e9, -1e9]
    for v in me.vertices:
        c = v.co
        xs[0], xs[1] = min(xs[0], c[0]), max(xs[1], c[0])
        xs[2], xs[3] = min(xs[2], c[1]), max(xs[3], c[1])
        xs[4], xs[5] = min(xs[4], c[2]), max(xs[5], c[2])
    R, t = _dunya(o)
    w = [1e9, -1e9, 1e9, -1e9, 1e9, -1e9]
    for x in (xs[0], xs[1]):
        for y in (xs[2], xs[3]):
            for z in (xs[4], xs[5]):
                p = [t[i] + R[i][0] * x + R[i][1] * y + R[i][2] * z for i in range(3)]
                for i in range(3):
                    w[2 * i] = min(w[2 * i], p[i])
                    w[2 * i + 1] = max(w[2 * i + 1], p[i])
    return tuple(w)


def canli_tabela_ayir():
    """Tabelanin nesnelerini ikiye ayirir: levha (sallanir) ve duvara vidali L demirleri (askisi; yerinde durur)."""
    obs = CANLI_GRUP.get('tabela') or []
    dm = (globals().get('_MATS') or {}).get(('metal', '#4E5155', 0.5, 1.0))     # tabela_ciz > L demiri malzemesi
    z1 = TABELA['z1']
    aski, levha = [], []
    for o in obs:
        me = getattr(o, 'data', None)
        mats = list(me.materials) if me is not None and hasattr(me, 'materials') else []
        k = _canli_kutu(o)
        if (dm is not None and any(m is dm for m in mats)) or (k is not None and (k[4] + k[5]) * 0.5 > z1 + 0.01):
            aski.append(o)
        else:
            levha.append(o)
    CANLI_GRUP['tabela'] = levha
    CANLI_GRUP['tabela_aski'] = aski
    log("canli: tabela %d levha, %d aski nesnesi" % (len(levha), len(aski)))


def _kn_yon(d):
    """Kurulum koordinatindaki yon -> bu sahne (kurulum_noktasi'nin donus kismi)."""
    a = kurulum_noktasi((0.0, 0.0, 0.0))
    b = kurulum_noktasi(d)
    return (b[0] - a[0], b[1] - a[1], b[2] - a[2])


def _canli_tekil(liste, haric=()):
    ad_h = set(o.name for o in haric)
    gor, cik = set(), []
    for o in liste:
        if o is None or o.name in gor or o.name in ad_h or o.hide_render:
            continue
        gor.add(o.name)
        cik.append(o)
    return cik


def canli_parca(kod):
    """Bir canli nesnenin bilgileri: obs (oynayan nesneler), ondekiler (onunde durabilen, kameraya gorunmez yapilan nesneler),
    pivot (donme noktasi, dunya), e1 / e2 (hareket duzlemi), tur ('sallanan' | 'teker'). Yakalanamadiysa None."""
    G = CANLI_GRUP
    if kod == 'mont':
        obs = _canli_tekil(GRUP.get('mont') or [])
        on = _canli_tekil(list(MK_KASK) + list(G.get('bisiklet', [])) + list(G.get('ampul', [])), obs)
        return dict(obs=obs, on=on, pivot=kurulum_noktasi(MONT_KANCA), e1=_kn_yon((1.0, 0.0, 0.0)), e2=(0.0, 0.0, 1.0), tur='sallanan') if obs else None
    if kod == 'tabela':
        obs = _canli_tekil(G.get('tabela') or [])
        on = _canli_tekil(list(G.get('tabela_aski', [])) + list(G.get('ampul', [])) + list(G.get('raf', [])), obs)
        T = TABELA
        p = kurulum_noktasi(((T['x0'] + T['x1']) * 0.5, TABELA_Y, T['z1']))
        return dict(obs=obs, on=on, pivot=p, e1=_kn_yon((1.0, 0.0, 0.0)), e2=(0.0, 0.0, 1.0), tur='sallanan') if obs else None
    if kod == 'canta':
        obs = _canli_tekil(G.get('canta') or [])
        if not obs:
            return None
        on = _canli_tekil(list(G.get('masa', [])) + list(G.get('bisiklet', [])), obs)
        ks = [k for k in (_canli_kutu(o) for o in obs) if k is not None]
        p = ((min(k[0] for k in ks) + max(k[1] for k in ks)) * 0.5, (min(k[2] for k in ks) + max(k[3] for k in ks)) * 0.5, min(k[4] for k in ks))
        a = math.radians(CANTA_DONUS)
        return dict(obs=obs, on=on, pivot=p, e1=_kn_yon((math.cos(a), math.sin(a), 0.0)), e2=(0.0, 0.0, 1.0), tur='sallanan')
    if kod == 'teker':
        obs = _canli_tekil(G.get('teker') or [])
        kok = CANLI_BILGI.get('teker_kok')
        if not obs or kok is None:
            return None
        on = _canli_tekil(list(G.get('bisiklet', [])) + list(G.get('masa', [])), obs)
        R, t = _dunya(kok)
        x = CANLI_BILGI.get('teker_x', 0.0)
        c = tuple(t[i] + R[i][0] * x + R[i][2] * MTB_R for i in range(3))
        return dict(obs=obs, on=on, pivot=c, e1=(R[0][0], R[1][0], R[2][0]), e2=(R[0][2], R[1][2], R[2][2]), tur='teker')
    return None


def _canli_durum(obs):
    return [(o, o.hide_render, getattr(o, 'visible_camera', True)) for o in obs]


def _canli_geri(durum):
    for o, h, v in durum:
        try:
            o.hide_render = h
        except Exception:
            pass
        try:
            o.visible_camera = v
        except Exception:
            pass


def _canli_gizle(obs, gizli):
    for o in obs:
        try:
            o.hide_render = bool(gizli)
        except Exception:
            pass


def _canli_disk(merkez, e1, e2, r, n=48):
    """Gecici dolu disk (merkez, e1 / e2 duzleminde, yaricap r): maskede "holdout" olur (tekerin duzleminin arkasindakileri keser)."""
    me = bpy.data.meshes.new("Canli_disk")
    pts = [tuple(merkez)] + [tuple(merkez[i] + r * (math.cos(2.0 * math.pi * k / n) * e1[i] + math.sin(2.0 * math.pi * k / n) * e2[i])
                                   for i in range(3)) for k in range(n)]
    me.from_pydata(pts, [], [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)])
    me.update()
    o = bpy.data.objects.new("Canli_disk", me)
    SC.collection.objects.link(o)
    return o


def _canli_disk_sil(o):
    if o is None:
        return
    try:
        me = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.meshes.remove(me)
    except Exception as e:
        log("canli: disk silinemedi:", e)


def _canli_ciz(ad, px_x, px_y, ornek, sinir):
    """Dikdortgenin opak cizimi: taban (garaj.png) ile ayni kosul (orijinal: toz acik, ayni ornek; toon: kademeli). -> dizi"""
    yol = os.path.join(OUT_DIR, "canli_" + ad)
    if not TOON:
        for h in HACIM:
            h.hide_render = False
    sahne_ciz(yol, px_x, px_y, ornek, sinir)
    return _oku(yol)


def canli_kazanc(kod, sahne, px_x, px_y):
    """Boyanan katmanin parlaklik carpani: bu calismada katman_yaz hesapladiysa o; yoksa diskteki garaj_katman_<kod>.png'nin
    garaj.png'ye oranindan (kurulum_sahne.py > mk_kazanc'in bu sahnedeki hali). Bulunamazsa 1."""
    import numpy as np
    ad = "%s_katman_%s.png" % (ONEK, kod)
    if KAZANC.get(ad) is not None:
        return float(KAZANC[ad])
    try:
        with open(os.path.join(CIKTI, ONEK + "_yerlesim.json"), "r", encoding="utf-8") as fh:
            yer = json.load(fh)
        kayit = next(x for x in (yer.get("katmanlar") or []) if x.get("kod") == kod)
        kat = _oku(os.path.join(CIKTI, ad))
        x0, y0 = int(round(float(kayit["x0"]) * px_x)), int(round(float(kayit["y0"]) * px_y))
        h, w = kat.shape[0], kat.shape[1]
        sk = _kirp(sahne, (x0, y0, x0 + w, y0 + h), sahne.shape[0])
        hh, ww = min(h, sk.shape[0]), min(w, sk.shape[1])
        kat, sk = kat[:hh, :ww], sk[:hh, :ww]
        ic = (kat[:, :, 3] > 0.95) & (sk[:, :, :3].max(axis=2) > 0.05)
        if not ic.any():
            return 1.0
        oran = float(np.median(kat[:, :, :3].max(axis=2)[ic] / sk[:, :, :3].max(axis=2)[ic]))
        oran = max(1.0, min(float(AYAR['katman_kazanc']), oran))
        KAZANC[ad] = oran
        log("canli: kazanc (diskten)", kod, "%.3f" % oran)
        return oran
    except Exception as e:
        log("UYARI canli: %s kazanci bulunamadi (1 alindi):" % ad, e)
        return 1.0


def _canli_duzlem(pivot, e1, e2):
    """Donme noktasi ve hareket duzleminin resimdeki karsiligi: (pu, pv, ux, uy, vx, vy); u / v: 1 m e1 / e2 boyunca (0-1 birim)."""
    h = 0.05
    pu, pv = resimde(*pivot)
    a = resimde(*(pivot[i] + h * e1[i] for i in range(3)))
    b = resimde(*(pivot[i] + h * e2[i] for i in range(3)))
    return pu, pv, (a[0] - pu) / h, (a[1] - pv) / h, (b[0] - pu) / h, (b[1] - pv) / h


def _canli_sicak(kutu, px_x, px_y, en_az=0.0):
    """Resim dikdortgeni (0-1) -> sicak nokta kaydi: biraz pay; en_az (px, 1920 genislikte) en kucuk kenar."""
    sp = 4.0 / 1920.0
    s = [kutu[0] - sp, kutu[1] - sp * px_x / px_y, kutu[2] + sp, kutu[3] + sp * px_x / px_y]
    e = en_az / 1920.0
    if s[2] - s[0] < e:
        m = (s[0] + s[2]) * 0.5
        s[0], s[2] = m - e * 0.5, m + e * 0.5
    if (s[3] - s[1]) * px_y / px_x < e:
        m = (s[1] + s[3]) * 0.5
        s[1], s[3] = m - e * 0.5 * px_x / px_y, m + e * 0.5 * px_x / px_y
    return _alan(tuple(max(0.0, min(1.0, c)) for c in s))


def canli_klasor():
    k = os.path.join(CIKTI, CANLI_KLASOR)
    os.makedirs(k, exist_ok=True)
    return k


def canli_uret(kod, px_x, px_y, ornek, sahne):
    """Bir canli nesnenin katman dosyalarini yazar (bkz. bolum basi). sahne: garaj.png dizisi (satirlar alttan yukari). Opak cizim
    ayarlarindan baslar ve onlarla biter. -> yerlesim kaydi (dict) ya da None (hata: eski dosyalar dokunulmadan kalir)."""
    import numpy as np
    p = canli_parca(kod)
    if p is None:
        log("UYARI canli: %s yakalanamadi (yazilmadi)" % kod)
        return None
    obs, ondeki = p['obs'], p['on']
    b = resim_kutusu(obs)
    if b is None:
        log("UYARI canli: %s resimde yok" % kod)
        return None
    s = px_x / 1920.0
    pay = tuple(x + (CANLI_TOON_PAY if TOON else 0) for x in CANLI_PAY[kod])
    R = (max(0, int(math.floor(b[0] * px_x - pay[0] * s))), max(0, int(math.floor(b[1] * px_y - pay[2] * s))),
         min(px_x, int(math.ceil(b[2] * px_x + pay[1] * s))), min(px_y, int(math.ceil(b[3] * px_y + pay[3] * s))))
    if R[2] - R[0] < 12 or R[3] - R[1] < 12:
        log("UYARI canli: %s cok kucuk" % kod, R)
        return None
    teker = p['tur'] == 'teker'
    t0 = time.time()
    log("canli:", kod, "dikdortgen", R, "%d nesne, %d ondeki" % (len(obs), len(ondeki)))
    durum = _canli_durum(list(obs) + list(ondeki))
    G_ = Z_ = None
    mk_opak_ayar()
    try:
        if teker:
            # arka: teker kameraya gorunmez (golgesi duvarda / yerde kalir), kadro ve zincir yerinde
            mk_kamera(obs, False)
            B_ = _canli_ciz(kod + "_yok.png", px_x, px_y, ornek, R)
            mk_kamera(ondeki, False)
            Z_ = _canli_ciz(kod + "_zemin.png", px_x, px_y, ornek, R)     # tekerin arkasi (ondekiler de gorunmez): kenar karisimi icin
            mk_kamera(obs, True)
            W_ = _canli_ciz(kod + "_var.png", px_x, px_y, ornek, R)       # teker tam (ondekiler gorunmez)
            mk_kamera(ondeki, True)
        else:
            _canli_gizle(obs, True)
            B_ = _canli_ciz(kod + "_yok.png", px_x, px_y, ornek, R)       # nesnesiz (golgesi de yok); ondekiler yerinde
            _canli_gizle(obs, False)
            mk_kamera(ondeki, False)
            W_ = _canli_ciz(kod + "_var.png", px_x, px_y, ornek, R)       # nesne tam (ondekiler gorunmez)
            if not TOON and mk_kamera(obs, False):
                G_ = _canli_ciz(kod + "_golge_h.png", px_x, px_y, ornek, R)   # yalniz golgesi (ondekiler gorunmez)
                mk_kamera(obs, True)
                _canli_gizle(obs, True)
                Z_ = _canli_ciz(kod + "_yok_h.png", px_x, px_y, ornek, R)     # nesnesiz, ondekiler gorunmez: golge orani icin
                _canli_gizle(obs, False)
            mk_kamera(obs, True)
            mk_kamera(ondeki, True)
        # maskeler: nesnenin TAM kaplamasi (ondekiler gizli; boyanan parcalar kirmizi / yesil) ve GORUNEN kaplamasi (ondekiler yerinde:
        # onunu kapatanlar keser). Farki = nesnenin onundekilerin ortdugu yer ("on" katmani; arkasinda kalanlar arka katmanda kalir)
        mk_maske_ayar()
        ana_ad = set(o.name for o in ANA)
        iki_ad = set(o.name for o in IKINCIL)
        _canli_gizle(ondeki, True)
        mm = mk_maske_ciz(os.path.join(OUT_DIR, "canli_%s_maske.png" % kod), px_x, px_y, R,
                          [([o for o in obs if o.name in ana_ad], 'k'), ([o for o in obs if o.name in iki_ad], 'y'),
                           ([o for o in obs if o.name not in ana_ad and o.name not in iki_ad], 'm')])
        _canli_gizle(ondeki, False)
        _canli_geri(durum)
        om = mo = None
        if ondeki:
            om = mk_maske_ciz(os.path.join(OUT_DIR, "canli_%s_gorunen.png" % kod), px_x, px_y, R, [(obs, 'm')])
            # ondekilerin gorunen kaplamasi (nesne holdout: arkasinda kalanlar kesilir). Teker: tekerin duzleminde dolu bir disk de
            # holdout (teller arasindan gorunen arka kadro "on" katmanina girmesin; donen tellerin ustune cizilirdi)
            disk = _canli_disk(p['pivot'], p['e1'], p['e2'], MTB_R) if teker else None
            try:
                mo = mk_maske_ciz(os.path.join(OUT_DIR, "canli_%s_ondeki.png" % kod), px_x, px_y, R, [(ondeki, 'm')])
            finally:
                _canli_disk_sil(disk)
        # u358: nesnenin disindaki boyanan parcalar (montun onundeki kaskin kabugu): nesne gizli, yalniz onlar kirmizi / yesil
        mt = None
        dis_ana = [o for o in ondeki if o.name in ana_ad]
        dis_iki = [o for o in ondeki if o.name in iki_ad]
        if dis_ana or dis_iki:
            _canli_gizle(obs, True)
            try:
                mt = mk_maske_ciz(os.path.join(OUT_DIR, "canli_%s_disboya.png" % kod), px_x, px_y, R, [(dis_ana, 'k'), (dis_iki, 'y')])
            finally:
                _canli_gizle(obs, False)
    except Exception:
        log("HATA canli %s (cizim)\n" % kod + traceback.format_exc())
        return None
    finally:
        _canli_geri(durum)
        mk_opak_ayar()

    try:
        h_tam = sahne.shape[0]
        S = _kirp(sahne, R, h_tam)[:, :, :3]
        diziler = [S, B_, W_, mm] + [x for x in (G_, Z_, om, mo, mt) if x is not None]
        hh = min(x.shape[0] for x in diziler)
        ww = min(x.shape[1] for x in diziler)
        S, B, W = S[:hh, :ww], B_[:hh, :ww, :3], W_[:hh, :ww, :3]
        top = mm[:hh, :ww]
        rgb = top[:, :, 0] + top[:, :, 1] + top[:, :, 2]
        m = np.clip(top[:, :, 3], 0.0, 1.0)
        m_ana = np.where(rgb > 1e-4, m * top[:, :, 0] / np.maximum(rgb, 1e-4), 0.0)
        m_iki = np.where(rgb > 1e-4, m * top[:, :, 1] / np.maximum(rgb, 1e-4), 0.0)
        # oc: nesnenin onundekilerin ortdugu kismi (tam kaplama - gorunen kaplama)
        oc = np.clip(m - np.clip(om[:hh, :ww, 3], 0.0, 1.0), 0.0, 1.0) if om is not None else np.zeros((hh, ww), dtype=np.float32)
        yakin = np.clip(_bulanik((m > 0.3).astype(np.float32), max(2, int(round(30 * s)))) * 10.0, 0.0, 1.0)
        ys = np.minimum(np.arange(hh), np.arange(hh)[::-1]).astype(np.float32)[:, None]
        xs = np.minimum(np.arange(ww), np.arange(ww)[::-1]).astype(np.float32)[None, :]
        kenar = np.clip((np.minimum(ys, xs) + 0.5) / max(1.0, 4.0 * s), 0.0, 1.0)

        # golge (yalniz sallananlar) ve nesnenin kenar karisimindaki zemin
        golge_a, golge_rgb = None, np.zeros(3, dtype=np.float32)
        if teker:
            zemin = Z_[:hh, :ww, :3]
        elif TOON:
            g = MK_TOON_GOLGE
            dx, dy, r = int(round(g['dx'] * s)), int(round(g['dy'] * s)), max(1, int(round(g['r'] * s)))
            k = np.roll(np.roll(m, -dy, axis=0), dx, axis=1)           # satirlar alttan yukari: asagi = -dy
            if dy > 0:
                k[-dy:, :] = 0.0
            if dx > 0:
                k[:, :dx] = 0.0
            golge_a = np.clip(_bulanik(k.astype(np.float32), r) * float(g['guc']), 0.0, 1.0)
            golge_rgb = np.array(g['renk'], dtype=np.float32)
            zemin = B
        elif G_ is not None and Z_ is not None:
            Gh, Zh = G_[:hh, :ww, :3], Z_[:hh, :ww, :3]
            d = np.clip(Gh.max(axis=2) / np.maximum(Zh.max(axis=2), 1e-3), 0.0, 1.0)
            d = _bulanik(d.astype(np.float32), 1)
            golge_a = np.clip((1.0 - d - 0.03) / 0.97, 0.0, 1.0) * yakin * (1.0 - oc)
            zemin = Gh
        else:
            zemin = B
        if golge_a is not None:
            golge_a = golge_a * kenar

        # arka: nesnenin (ve golgesinin) degistirdigi yer, nesnenin cevresiyle sinirli
        fark = degisen_agirlik(S, B, esik=0.05)
        arka_a = np.clip(np.maximum(fark * yakin, np.clip(m * 4.0, 0.0, 1.0)), 0.0, 1.0)
        arka_a = _bulanik(arka_a.astype(np.float32), max(1, int(round(2 * s)))) * kenar
        # nesnenin rengi: kenardaki karisimdan zemin cikarilir (W = m * nesne + (1 - m) * zemin)
        renk = np.clip((W - (1.0 - m)[:, :, None] * zemin) / np.maximum(m, 1e-3)[:, :, None], 0.0, 1.0)
        renk = np.where((m > 0.004)[:, :, None], renk, 0.0)
        # on: nesnenin onundekiler (sahne.png'den, yerinde durur). Teker: diskin onundekilerin tamami (teker doner, butun diski tarar);
        # sallananlar: ondekilerin nesneyi ortdugu yerin ~6 px cevresi (az sallanir)
        if mo is not None:
            occ = np.clip(mo[:hh, :ww, 3], 0.0, 1.0)
            if teker:
                on_a = occ * yakin
            else:
                on_a = occ * np.clip(_bulanik((oc > 0.02).astype(np.float32), max(2, int(round(6 * s)))) * 10.0, 0.0, 1.0)
            on_a = np.clip(on_a, 0.0, 1.0) * kenar
        else:
            on_a = np.zeros((hh, ww), dtype=np.float32)

        klasor = canli_klasor()
        yazilan = set()

        def yaz4(rgb_, a_, ad):
            cik = np.zeros((hh, ww, 4), dtype=np.float32)
            cik[:, :, :3] = rgb_
            cik[:, :, 3] = np.clip(a_, 0.0, 1.0)
            _yaz(cik, os.path.join(klasor, ad))
            yazilan.add(ad)
            return True

        yaz4(B, arka_a, kod + "_arka.png")
        golge_var = golge_a is not None and float(golge_a.max()) > 0.02
        if golge_var:
            yaz4(np.broadcast_to(golge_rgb, (hh, ww, 3)), golge_a, kod + "_golge.png")
        yaz4(renk, m, kod + ".png")
        kayit = {"kod": kod, "tur": p['tur'],
                 "x0": round(R[0] / float(px_x), 5), "y0": round(R[1] / float(px_y), 5),
                 "x1": round((R[0] + ww) / float(px_x), 5), "y1": round((R[1] + hh) / float(px_y), 5)}
        pu, pv, ux, uy, vx, vy = _canli_duzlem(p['pivot'], p['e1'], p['e2'])
        kayit.update({"px": round(pu, 5), "py": round(pv, 5), "ux": round(ux, 5), "uy": round(uy, 5), "vx": round(vx, 5), "vy": round(vy, 5)})
        kayit["sicak"] = _canli_sicak(b, px_x, px_y, 24.0)
        kayit["dosya"] = True
        kayit["golge"] = bool(golge_var)
        for kk, a_ in (("ana", m_ana), ("ikincil", m_iki)):
            kayit[kk] = float(a_.max()) >= 0.02
            if kayit[kk]:
                yaz4(renk * canli_kazanc(kk, sahne, px_x, px_y), a_, "%s_%s.png" % (kod, kk))
        kayit["on"] = float(on_a.max()) >= 0.02
        if kayit["on"]:
            yaz4(S, on_a, kod + "_on.png")
        # u358: on / arka katmanindaki boyanan parcalar (kask kabugu); yazilmayanlarin eski dosyalari asagida silinir
        for kk, kanal in (("ana", 0), ("ikincil", 1)):
            kayit["on_" + kk] = kayit["arka_" + kk] = False
            if mt is None:
                continue
            t_ = mt[:hh, :ww]
            top_ = t_[:, :, 0] + t_[:, :, 1] + t_[:, :, 2]
            pay_ = np.where(top_ > 1e-4, t_[:, :, kanal] / np.maximum(top_, 1e-4), 0.0) * np.clip(t_[:, :, 3], 0.0, 1.0)
            for katman, rgb_, a_ in (("on", S, on_a * pay_ if kayit["on"] else None), ("arka", B, arka_a * pay_)):
                if a_ is not None and float(a_.max()) >= 0.02:
                    kayit[katman + "_" + kk] = yaz4(rgb_ * canli_kazanc(kk, sahne, px_x, px_y), a_, "%s_%s_%s.png" % (kod, katman, kk))
        kayit["varyantlar"] = canli_varyantlar(kod, R, hh, ww, px_x, px_y, S, B, zemin, renk, m, oc, arka_a,
                                               on_a if kayit["on"] else None, yaz4)
        # bu nesnenin eski (artik yazilmayan) dosyalari: Unity'de sahipsiz doku / .meta kalmasin
        for ad in os.listdir(klasor):
            temel = ad[:-5] if ad.endswith(".meta") else ad
            if (temel == kod + ".png" or temel.startswith(kod + "_")) and temel.endswith(".png") and temel not in yazilan:
                try:
                    os.remove(os.path.join(klasor, ad))
                except Exception:
                    pass
        log("ok canli %s %.0f sn (%d dosya)" % (kod, time.time() - t0, len(yazilan)))
        return kayit
    except Exception:
        log("HATA canli %s (birlestirme)\n" % kod + traceback.format_exc())
        return None


def canli_varyantlar(kod, R, hh, ww, px_x, px_y, S, B, zemin, renk, m, oc, arka_a, on_a, yaz4):
    """Isik varyantlarinin katmanlari diskteki yamalardan (garaj_isik_<v>.png; yer: garaj_yerlesim.json > isik) kesilir: nesne ve
    ondekiler yamanin pikselleri (ondekilerin ortdugu yerde nesne = taban x nesnenin varyant / taban orani), arka = taban x cevrenin
    orani; alfa x yamanin alfasi. Yama nesnenin bolgesine degmiyorsa (orijinalde sag duvar) yazilmaz. -> yazilan kodlar"""
    import numpy as np
    try:
        with open(os.path.join(CIKTI, ONEK + "_yerlesim.json"), "r", encoding="utf-8") as fh:
            veri = json.load(fh)
    except Exception:
        log("UYARI canli: yerlesim okunamadi; varyant katmanlari yok")
        return []
    isik = veri.get("isik") or {}
    kodlar = [k for k in (veri.get("isikVaryantlar") or [])]
    on_ek = ONEK + "_isik_"
    for ad in sorted(os.listdir(CIKTI)):
        if ad.startswith(on_ek) and ad.endswith(".png"):
            k = ad[len(on_ek):-4]
            if k and k not in kodlar:
                kodlar.append(k)
    try:
        ox, oy = int(round(float(isik.get("x0", 0.0)) * px_x)), int(round(float(isik.get("y0", 0.0)) * px_y))
    except Exception:
        ox, oy = 0, 0
    halka = (m < 0.02) & (oc < 0.02)
    govde = (m > 0.9) & (oc < 0.05)
    gor = np.clip(1.0 - oc, 0.0, 1.0)[:, :, None]
    yazilan = []
    for v in kodlar:
        yol = os.path.join(CIKTI, on_ek + v + ".png")
        if not os.path.exists(yol):
            continue
        try:
            P = _oku(yol)
            hP, wP = P.shape[0], P.shape[1]
            td = P[::-1]                                              # ustten asagi
            cik = np.zeros((hh, ww, 4), dtype=np.float32)
            ax0, ay0 = max(R[0], ox), max(R[1], oy)
            ax1, ay1 = min(R[0] + ww, ox + wP), min(R[1] + hh, oy + hP)
            if ax1 <= ax0 or ay1 <= ay0:
                continue
            cik[ay0 - R[1]:ay1 - R[1], ax0 - R[0]:ax1 - R[0]] = td[ay0 - oy:ay1 - oy, ax0 - ox:ax1 - ox]
            Pk = cik[::-1]                                            # alttan yukari (S ile ayni sira)
            a = np.clip(Pk[:, :, 3], 0.0, 1.0)
            if float((a * np.maximum(m, arka_a)).max()) < 0.02:
                continue
            C = Pk[:, :, :3]

            def oran(sec):
                sec = sec & (a > 0.5)
                if int(sec.sum()) < 30:
                    return None
                return np.clip(C[sec].mean(axis=0) / np.maximum(S[sec].mean(axis=0), 1e-3), 0.05, 4.0).astype(np.float32)
            o_h = oran(halka)
            if o_h is None:
                o_h = np.ones(3, dtype=np.float32)
            o_g = oran(govde)
            if o_g is None:
                o_g = o_h
            Zk = np.clip(zemin * o_h, 0.0, 1.0)
            rk = np.clip((C - (1.0 - m)[:, :, None] * Zk) / np.maximum(m, 1e-3)[:, :, None], 0.0, 1.0)
            rk = rk * gor + np.clip(renk * o_g, 0.0, 1.0) * (1.0 - gor)
            rk = np.where((m > 0.004)[:, :, None], rk, 0.0)
            yaz4(rk, m * a, "%s_v_%s.png" % (kod, v))
            yaz4(np.clip(B * o_h, 0.0, 1.0), arka_a * a, "%s_arka_v_%s.png" % (kod, v))
            if on_a is not None:
                yaz4(C, on_a * a, "%s_on_v_%s.png" % (kod, v))
            yazilan.append(v)
        except Exception:
            log("HATA canli varyant %s %s (atlandi)\n" % (kod, v) + traceback.format_exc())
    log("canli: %s varyantlari" % kod, yazilan)
    return yazilan


def canli_zil(px_x, px_y):
    """Gidondaki zilin sicak noktasi (render yok): 'zil' kaydi."""
    obs = [o for o in (GRUP.get('zil') or []) if not o.hide_render]
    b = resim_kutusu(obs) if obs else None
    if b is None:
        return None
    return {"kod": "zil", "tur": "zil", "x0": 0.0, "y0": 0.0, "x1": 0.0, "y1": 0.0, "px": 0.0, "py": 0.0,
            "ux": 0.0, "uy": 0.0, "vx": 0.0, "vy": 0.0, "sicak": _canli_sicak(b, px_x, px_y, 30.0),
            "dosya": False, "golge": False, "ana": False, "ikincil": False, "on": False, "varyantlar": []}


CANLI_ACIKLAMA = (" canli: ana menunun tiklanabilir esyalari (UiAnaMenuEtkilesim.cs): nesneler > kod (teker, canta, mont, tabela, zil), "
                  "x0..y1 Canli/<kod>*.png katmanlarinin yeri, px, py donme noktasi, ux, uy / vx, vy hareket duzleminde 1 m'nin "
                  "resimdeki karsiligi, sicak tiklanan dikdortgen, dosya / golge / ana / ikincil / on hangi katmanlar var, varyantlar "
                  "hangi isik varyantlarinin katmanlari var (ana_menu_garaj.py > canli nesneler).")


def canli_yerlesime_yaz(kayitlar):
    """Diskteki garaj_yerlesim.json'a "canli" kaydini yazar: bu calismada uretilen nesnelerin kayitlari yenilenir, otekiler kalir."""
    yol = os.path.join(CIKTI, ONEK + "_yerlesim.json")
    try:
        with open(yol, "r", encoding="utf-8") as fh:
            veri = json.load(fh)
    except Exception:
        log("HATA: %s okunamadi; canli kaydi yazilmadi" % yol)
        return False
    yeni = [k for k in kayitlar if k]
    kodlar = set(k["kod"] for k in yeni)
    # u253: artik uretilmeyen nesnelerin (teker, canta: kareye dondu) kayitlari da silinir
    eski = [e for e in ((veri.get("canli") or {}).get("nesneler") or [])
            if e.get("kod") not in kodlar and e.get("kod") in CANLI_KODLAR + ("zil",)]
    sira = {k: i for i, k in enumerate(CANLI_KODLAR + ("zil",))}
    liste = sorted(eski + yeni, key=lambda e: sira.get(e.get("kod"), 99))
    veri["canli"] = {"surum": CANLI_SURUM, "nesneler": liste}
    ac = veri.get("aciklama") or ""
    if "canli:" not in ac:
        veri["aciklama"] = ac + CANLI_ACIKLAMA
    with open(yol, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(veri, fh, indent=2)
        fh.write("\n")
    log("yerlesim guncellendi: canli", [e.get("kod") for e in liste])
    return True


# ------------------------------------------------------------------ garaj kareleri (pedal, zil, canta kapagi; u253)
# Kurulum ekranindaki etkilesimlerin (kurulum_sahne.py > ETKILESIM) garajdaki hali: nesne Blender'da GERCEKTEN oynatilir ve her
# durusu ayri cizilir (resmi dondurmek / egmek yok). Arayuz (UiAnaMenuEtkilesim.cs > Amk*) kareleri sirayla gosterir:
#   pedal  'cark'    aynakolun tam turu GK_PEDAL_DURUS esit durusa bolunur; durdugu durusta kalir (kurulumdaki gibi)
#   zil    'dizi'    kolun ve canin kucuk kimildamasi, iki tur (cin cin)
#   canta  'anahtar' kapak mentesesinde acilir (kurulumdaki CANTA_KAPAK_ACI), yine tiklaninca kapanir; ses fermuar
# Dosyalar Canli/ altinda: k_<kod>_<i>.png (i = 1..kare): YAMA = garaj.png + (kare i - kare 0) (fark yontemi: degismeyen pikseller
# tabanla birebir ayni), alfa YALNIZ degisen yerde (cantanin onundeki baskilar ve armalar, arayuzun yazdigi, ortulmez);
# k_<kod>_<i>_ana / _ikincil.png sirket rengine boyanan parcalar (gri isik x kazanc, alfa = maske x degisen); k_<kod>_<i>_v_<v>.png
# isik varyantlari: yamanin pikseli x (varyant yamasi / taban) orani (piksel piksel; garaj_isik_<v>.png diskten, render yok).
# garaj_yerlesim.json > canliKare > kareler: kod, tur, kare, fps, tekrar, ses, x0..y1 (sicak nokta), kx0..ky1 (karelerin yeri),
# ana / ikincil, varyantlar. HIZLI KIP: KURYE_GARAJ_SADECE=kare (yalniz bunlar) ya da canli (canli nesneler + bunlar).
GK_PEDAL_DURUS = 24
GK_LISTE = (
    dict(kod='pedal', tur='cark', kare=GK_PEDAL_DURUS - 1, fps=26, tekrar=1, ses='pedal', pay=14, en_az=26),
    dict(kod='zil', tur='dizi', kare=3, fps=28, tekrar=2, ses='zil', pay=12, en_az=30),
    # u254: masa lambasi (kare 1: sonuk; yama isik havuzunu da kapsar: ek = kurulum koordinatinda masa ve arkasindaki pano,
    # kurulum_sahne.py > ETKILESIM > lamba ile ayni). Canta ve dizustunun ONUNDE (altta) durur: yamasi genis, onlarin kareleri
    # ustune biner (sirasi arayuzde katman sirasi). Dizustu kapagi kurulumdaki gibi 7 karede kapanir, ekran son karede soner.
    dict(kod='lamba', tur='anahtar', kare=1, fps=1, tekrar=1, ses='tik', pay=16, en_az=30,
         ek=((-2.02, -0.02, 1.52), (-0.98, -0.02, 1.52), (-2.02, -0.72, 0.70), (-0.98, -0.72, 0.70))),
    dict(kod='canta', tur='anahtar', kare=None, fps=26, tekrar=1, ses='fermuar', pay=30, en_az=0),
    dict(kod='dizustu', tur='anahtar', kare=None, fps=40, tekrar=1, ses='kapak', pay=14, en_az=30),
)
_GK_LAMBA = {}   # masa lambasinin sahnedeki (toon'da ayarlanmis) gucu: kare 0 bununla, kare 1 sonuk
GK_SURUM = 1


def gk_poz(kod, i):
    """Karenin durusu (0 = taban: garaj.png'deki hal). Pedal garajda GK_PEDAL_DURUS durusa bolunur."""
    if kod == 'pedal':
        a = 2 * math.pi * i / float(GK_PEDAL_DURUS)
        POZ['aynakol'].rotation_euler = (0.0, a, 0.0)
        for o, taban in POZ['pedallar']:
            o.rotation_euler = (0.0, taban - a, 0.0)
    elif kod == 'lamba':
        # kurulumdaki poz('lamba') gucu AYAR'dan yazar; toon_hazirla isiklari kistigi icin sahnedeki gucu sakla, onunla don
        li = POZ['lamba_isik']
        if 'guc' not in _GK_LAMBA:
            _GK_LAMBA['guc'] = float(li.data.energy)
        li.data.energy = _GK_LAMBA['guc'] if i == 0 else 0.0
        POZ['lamba_ampul'].hide_render = (i != 0)
    elif kod == 'dizustu':
        # ekranin isigi da ayni nedenle: sahnedeki guc saklanir, kapandikca azalir
        ei = POZ['ekran_isik']
        if 'ekran' not in _GK_LAMBA:
            _GK_LAMBA['ekran'] = float(ei.data.energy)
        t_ = max(0.0, min(1.0, i / float(DIZUSTU_KARE)))
        s_ = t_ * t_ * (3 - 2 * t_)
        # kapagin koku ustsuz: yerlestir() kurulum->garaj donusunu matrisine yazdi (rotation_euler'i dogrudan yazmak onu siler);
        # acik durustaki matrisin uzerine kendi X ekseni cevresinde ek donus
        kp = POZ['kapak']
        if 'kapak_M' not in _GK_LAMBA:
            _GK_LAMBA['kapak_M'] = kp.matrix_basis.copy()
        kp.matrix_basis = _GK_LAMBA['kapak_M'] @ Matrix.Rotation(math.radians((KAPAK_KAPALI - KAPAK_ACIK) * s_), 4, 'X')
        for o in POZ['ekran']:
            o.hide_render = i >= DIZUSTU_KARE
        ei.data.energy = _GK_LAMBA['ekran'] * (1.0 - s_) if i < DIZUSTU_KARE else 0.0
    else:
        poz(kod, i)


def gk_kare_sayisi(e):
    if e['kare'] is not None:
        return int(e['kare'])
    return int(DIZUSTU_KARE) if e['kod'] == 'dizustu' else int(CANTA_KARE)


def gk_alan(e, px_x, px_y):
    """(sicak nokta 0-1, yama dikdortgeni piksel) ya da None."""
    kod = e['kod']
    obs = [o for o in (GRUP.get(kod) or []) if not o.hide_render]
    if not obs:
        log("UYARI kare: grup bos", kod)
        return None
    n = gk_kare_sayisi(e)
    gk_poz(kod, 0)
    sicak_obs = _canli_tekil(CANLI_GRUP.get('canta') or []) if kod == 'canta' else obs
    sicak = resim_kutusu(sicak_obs or obs)
    ek = tuple(kurulum_noktasi(p) for p in e.get('ek', ()))   # isik havuzu gibi nesnenin disindaki alan (kurulum koordinati)
    b = list(resim_kutusu(obs, ek))
    for i in range(1, n + 1):
        gk_poz(kod, i)
        k = resim_kutusu(obs, ek)
        if k:
            b = [min(b[0], k[0]), min(b[1], k[1]), max(b[2], k[2]), max(b[3], k[3])]
    gk_poz(kod, 0)
    if sicak is None or b is None:
        return None
    s = px_x / 1920.0
    pay = (e['pay'] + (CANLI_TOON_PAY if TOON else 0)) * s
    R = (max(0, int(math.floor(b[0] * px_x - pay))), max(0, int(math.floor(b[1] * px_y - pay))),
         min(px_x, int(math.ceil(b[2] * px_x + pay))), min(px_y, int(math.ceil(b[3] * px_y + pay))))
    if R[2] - R[0] < 8 or R[3] - R[1] < 8:
        return None
    return _canli_sicak(sicak, px_x, px_y, float(e.get('en_az', 0))), R


def gk_oran(kod, R, S, px_x, px_y):
    """Isik varyantlarinin piksel orani (varyant yamasi / taban; dikdortgende) ve alfasi: {v: (oran (h, w, 3), alfa (h, w))}."""
    import numpy as np
    out = {}
    try:
        with open(os.path.join(CIKTI, ONEK + "_yerlesim.json"), "r", encoding="utf-8") as fh:
            veri = json.load(fh)
    except Exception:
        return out
    isik = veri.get("isik") or {}
    kodlar = list(veri.get("isikVaryantlar") or [])
    try:
        ox, oy = int(round(float(isik.get("x0", 0.0)) * px_x)), int(round(float(isik.get("y0", 0.0)) * px_y))
    except Exception:
        ox, oy = 0, 0
    hh, ww = S.shape[0], S.shape[1]
    for v in kodlar:
        yol = os.path.join(CIKTI, "%s_isik_%s.png" % (ONEK, v))
        if not os.path.exists(yol):
            continue
        try:
            P = _oku(yol)
            hP, wP = P.shape[0], P.shape[1]
            td = P[::-1]
            cik = np.zeros((hh, ww, 4), dtype=np.float32)
            ax0, ay0 = max(R[0], ox), max(R[1], oy)
            ax1, ay1 = min(R[0] + ww, ox + wP), min(R[1] + hh, oy + hP)
            if ax1 <= ax0 or ay1 <= ay0:
                continue
            cik[ay0 - R[1]:ay1 - R[1], ax0 - R[0]:ax1 - R[0]] = td[ay0 - oy:ay1 - oy, ax0 - ox:ax1 - ox]
            Pk = cik[::-1]
            a = np.clip(Pk[:, :, 3], 0.0, 1.0)
            if float(a.max()) < 0.02:
                continue
            o = np.clip(Pk[:, :, :3] / np.maximum(S, 1.0 / 255.0), 0.05, 4.0)
            o = np.where((a > 0.02)[:, :, None], o, 1.0)
            # komsuluktan yumusak (tek piksellik gurultu karelerde parlamasin); alfa agirlikli
            w_ = _bulanik(a.astype(np.float32), 1)
            o = _bulanik((o * a[:, :, None]).astype(np.float32), 1) / np.maximum(w_, 1e-3)[:, :, None]
            o = np.where((w_ > 0.02)[:, :, None], o, 1.0)
            out[v] = (o.astype(np.float32), a.astype(np.float32))
        except Exception:
            log("HATA kare varyant orani %s %s\n" % (kod, v) + traceback.format_exc())
    return out


def gk_uret(e, px_x, px_y, ornek, sahne):
    """Bir etkilesimin karelerini yazar -> yerlesim kaydi ya da None."""
    import numpy as np
    kod = e['kod']
    al = gk_alan(e, px_x, px_y)
    if al is None:
        log("UYARI kare: %s yerlesmedi" % kod)
        return None
    sicak, R = al
    n = gk_kare_sayisi(e)
    t0 = time.time()
    log("kare:", kod, n, "kare, dikdortgen", R)
    klasor = canli_klasor()
    kareler, maskeler = {}, {}
    mk_opak_ayar()
    try:
        for i in range(0, n + 1):
            gk_poz(kod, i)
            kareler[i] = _canli_ciz("k_%s_%d.png" % (kod, i), px_x, px_y, ornek, R)
        mk_maske_ayar()
        for i in range(1, n + 1):
            gk_poz(kod, i)
            maskeler[i] = mk_maske_ciz(os.path.join(OUT_DIR, "k_%s_%d_maske.png" % (kod, i)), px_x, px_y, R,
                                       [(list(ANA), 'k'), (list(IKINCIL), 'y')])
    except Exception:
        log("HATA kare %s (cizim)\n" % kod + traceback.format_exc())
        return None
    finally:
        gk_poz(kod, 0)
        mk_opak_ayar()
    try:
        h_tam = sahne.shape[0]
        S = _kirp(sahne, R, h_tam)[:, :, :3]
        hh = min([S.shape[0]] + [k.shape[0] for k in kareler.values()] + [m.shape[0] for m in maskeler.values()])
        ww = min([S.shape[1]] + [k.shape[1] for k in kareler.values()] + [m.shape[1] for m in maskeler.values()])
        S = S[:hh, :ww]
        k0 = kareler[0][:hh, :ww, :3]
        s = px_x / 1920.0
        ys = np.minimum(np.arange(hh), np.arange(hh)[::-1]).astype(np.float32)[:, None]
        xs = np.minimum(np.arange(ww), np.arange(ww)[::-1]).astype(np.float32)[None, :]
        kenar = np.clip((np.minimum(ys, xs) + 0.5) / max(1.0, 4.0 * s), 0.0, 1.0)
        oranlar = gk_oran(kod, R, S, px_x, px_y)
        kz = {kk: canli_kazanc(kk, sahne, px_x, px_y) for kk in ("ana", "ikincil")}
        var_ana = var_iki = False
        var_v = set()
        yazilan = set()

        def yaz4(rgb_, a_, ad):
            cik = np.zeros((hh, ww, 4), dtype=np.float32)
            cik[:, :, :3] = rgb_
            cik[:, :, 3] = np.clip(a_, 0.0, 1.0)
            _yaz(cik, os.path.join(klasor, ad))
            yazilan.add(ad)

        for i in range(1, n + 1):
            ki = kareler[i][:hh, :ww, :3]
            w = degisen_agirlik(ki, k0, esik=0.035 if not TOON else 0.02)
            w = np.clip(_bulanik(w.astype(np.float32), max(1, int(round(1.5 * s)))) * 1.15, 0.0, 1.0) * kenar
            renk = np.clip(S + (ki - k0), 0.0, 1.0)
            renk = renk * (1.0 - w[:, :, None]) + np.clip(ki, 0.0, 1.0) * w[:, :, None]
            yaz4(renk, w, "k_%s_%d.png" % (kod, i))
            top = maskeler[i][:hh, :ww]
            rgb = top[:, :, 0] + top[:, :, 1] + top[:, :, 2]
            m = np.clip(top[:, :, 3], 0.0, 1.0)
            for kk, kanal in (("ana", 0), ("ikincil", 1)):
                ma = np.where(rgb > 1e-4, m * top[:, :, kanal] / np.maximum(rgb, 1e-4), 0.0) * w
                if float(ma.max()) >= 0.02:
                    yaz4(np.clip(renk * kz[kk], 0.0, 1.0), ma, "k_%s_%d_%s.png" % (kod, i, kk))
                    if kk == "ana":
                        var_ana = True
                    else:
                        var_iki = True
            for v, (o, a) in oranlar.items():
                av = w * a
                if float(av.max()) < 0.02:
                    continue
                yaz4(np.clip(renk * o, 0.0, 1.0), av, "k_%s_%d_v_%s.png" % (kod, i, v))
                var_v.add(v)
        # bu etkilesimin eski (artik yazilmayan) dosyalari
        for ad in os.listdir(klasor):
            temel = ad[:-5] if ad.endswith(".meta") else ad
            if temel.startswith("k_%s_" % kod) and temel.endswith(".png") and temel not in yazilan:
                try:
                    os.remove(os.path.join(klasor, ad))
                except Exception:
                    pass
        # varyant dosyasi her karede olmayabilir: kayit yalniz butun karelerinde olanlari sayar (eksik karede taban gorunur)
        tam_v = [v for v in (oranlar.keys()) if v in var_v and all(("k_%s_%d_v_%s.png" % (kod, i, v)) in yazilan for i in range(1, n + 1))]
        kayit = {"kod": kod, "tur": e['tur'], "kare": n, "fps": float(e['fps']), "tekrar": int(e['tekrar']), "ses": e['ses'],
                 "x0": sicak["x0"], "y0": sicak["y0"], "x1": sicak["x1"], "y1": sicak["y1"],
                 "kx0": round(R[0] / float(px_x), 5), "ky0": round(R[1] / float(px_y), 5),
                 "kx1": round((R[0] + ww) / float(px_x), 5), "ky1": round((R[1] + hh) / float(px_y), 5),
                 "ana": bool(var_ana), "ikincil": bool(var_iki), "varyantlar": sorted(var_v)}
        if len(tam_v) != len(var_v):
            log("kare: %s varyantlari bazi karelerde yok (arayuz eksik karede tabani gosterir)" % kod, sorted(var_v), tam_v)
        log("ok kare %s %.0f sn (%d dosya, varyant %s)" % (kod, time.time() - t0, len(yazilan), sorted(var_v)))
        return kayit
    except Exception:
        log("HATA kare %s (birlestirme)\n" % kod + traceback.format_exc())
        return None


GK_ACIKLAMA = (" canliKare: tiklaninca Blender'da oynatilmis kareleri gosterilen esyalar (UiAnaMenuEtkilesim.cs > Amk): kod pedal "
               "(tur cark: kare + 1 durus tam tur, durdugu durusta kalir), zil (dizi), canta (anahtar: kapak acilir / kapanir); "
               "x0..y1 sicak nokta, kx0..ky1 Canli/k_<kod>_<i>.png karelerinin yeri, ana / ikincil boyanan katmanlar, varyantlar "
               "isik varyantlarinin kareleri (ana_menu_garaj.py > garaj kareleri).")


def gk_hepsi(px_x, px_y, ornek, sahne, kodlar=None):
    """Pedal, zil, canta kapagi, masa lambasi ve dizustu kapaginin kareleri; garaj_yerlesim.json > canliKare. Taban isik
    (varyant 'ic') ile cizilir. kodlar: yalniz bunlar (None: hepsi; digerlerinin kaydi yerinde kalir)."""
    varyant_uygula("ic")
    if TOON:
        toon_ic_isik(None)
    t0 = time.time()
    kayitlar = []
    for e in GK_LISTE:
        if kodlar is not None and e['kod'] not in kodlar:
            continue
        try:
            k = gk_uret(e, px_x, px_y, ornek, sahne)
            if k:
                kayitlar.append(k)
        except Exception:
            log("HATA kare", e['kod'], "\n" + traceback.format_exc())
    yol = os.path.join(CIKTI, ONEK + "_yerlesim.json")
    try:
        with open(yol, "r", encoding="utf-8") as fh:
            veri = json.load(fh)
        eski = [x for x in ((veri.get("canliKare") or {}).get("kareler") or []) if x.get("kod") not in set(k["kod"] for k in kayitlar)]
        sira = {e['kod']: i for i, e in enumerate(GK_LISTE)}
        veri["canliKare"] = {"surum": GK_SURUM, "kareler": sorted(eski + kayitlar, key=lambda x: sira.get(x.get("kod"), 99))}
        ac = veri.get("aciklama") or ""
        if "canliKare:" not in ac:
            veri["aciklama"] = ac + GK_ACIKLAMA
        with open(yol, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(veri, fh, indent=2)
            fh.write("\n")
        log("yerlesim guncellendi: canliKare", [k["kod"] for k in kayitlar])
    except Exception:
        log("HATA: canliKare yerlesime yazilamadi\n" + traceback.format_exc())
    log("ok garaj kareleri %.0f sn" % (time.time() - t0))


def gk_duzelt(kodlar=None):
    """u254: canli katmanlarin ve karelerin isik varyantlarini sahneyle birebir uydurur (garaj_kare_duzelt.py; yumusak kenarda
    taban isiginin sizmasi, arka katmanin sildigi golge). Kareler ve canli nesneler yazildiktan sonra; hata olursa atlanir.
    kodlar: yalniz bu calismada cizilenler (None: hepsi)."""
    try:
        kok = os.environ.get("KURYE_TYCOON_KOK", "")
        adaylar = [os.path.join(kok, "Tools", "Blender", "garaj_kare_duzelt.py")] if kok else []
        try:
            adaylar.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "garaj_kare_duzelt.py"))
        except Exception:
            pass
        yol = next((a for a in adaylar if os.path.exists(a)), None)
        if yol is None:
            log("UYARI: garaj_kare_duzelt.py bulunamadi (katmanlar duzeltilmedi)")
            return
        ns = {'__name__': 'garaj_kare_duzelt', '__file__': yol}
        with open(yol, encoding="utf-8") as fh:
            exec(compile(fh.read(), yol, 'exec'), ns)
        # _oku / _yaz satirlari alttan yukari verir; duzeltici yukaridan asagi calisir
        ns['duzelt'](CIKTI, log=lambda *a: log(*a), oku=lambda p: _oku(p)[::-1].copy(),
                     yaz=lambda a, p: _yaz(a[::-1].copy(), p), kodlar=kodlar)
    except Exception:
        log("HATA garaj_kare_duzelt (atlandi)\n" + traceback.format_exc())


def canli_hepsi(kodlar, px_x, px_y, ornek, sahne):
    """Verilen canli nesnelerin katmanlari + zilin sicak noktasi; yerlesime yazar. Taban isik (varyant 'ic') ile cizilir."""
    if 'tabela_aski' not in CANLI_GRUP:
        canli_tabela_ayir()
    varyant_uygula("ic")
    if TOON:
        toon_ic_isik(None)
    t0 = time.time()
    kayitlar = []
    for kod in kodlar:
        try:
            kayitlar.append(canli_uret(kod, px_x, px_y, ornek, sahne))
        except Exception:
            log("HATA canli", kod, "\n" + traceback.format_exc())
    try:
        kayitlar.append(canli_zil(px_x, px_y))
    except Exception:
        log("HATA canli zil\n" + traceback.format_exc())
    canli_yerlesime_yaz(kayitlar)
    log("ok canli nesneler %.0f sn" % (time.time() - t0), list(kodlar))


def canli_sadece(kodlar, px_x, px_y, ornek):
    """KURYE_GARAJ_SADECE=canli...: diskteki garaj.png ile; yalniz verilen canli nesneler."""
    sahne_yol = os.path.join(CIKTI, ONEK + ".png")
    sahne = _oku(sahne_yol)
    if sahne.shape[1] != px_x or sahne.shape[0] != px_y:
        log("HATA: %s boyu %dx%d, beklenen %dx%d; canli nesneler cizilmedi" % (sahne_yol, sahne.shape[1], sahne.shape[0], px_x, px_y))
        return
    canli_hepsi(kodlar, px_x, px_y, ornek, sahne)


# ------------------------------------------------------------------ ana
def ana():
    global SC, ROOT, TH
    os.makedirs(OUT_DIR, exist_ok=True)
    if TOON:
        AYAR.update(AYAR_TOON)      # toon varsayilanlari (cfg.json bunlari da ezebilir; toon'un kendi cfg.json'u: OUT_DIR)
    ayar_oku()
    if TOON:
        AYAR['toz'] = 0.0           # toon: toz hacmi / isik huzmesi yok (duz renkli cizimde hacim kullanilmaz)
        AYAR['floresan_isik'] = float(AYAR['floresan_isik']) * float(AYAR['toon_floresan'])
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
    # KURYE_GARAJ_SADECE=canli (ya da canli_mont, canli_canta, canli_tabela, canli_teker): yalniz canli nesnelerin katmanlari
    # (bkz. "canli nesneler" bolumu); taban, katmanlar ve yamalar diskten okunur
    canli_istek = [x for x in istenen if x == "canli" or x.startswith("canli_")]
    # u253: KURYE_GARAJ_SADECE=kare: yalniz garaj kareleri (pedal, zil, canta kapagi); "canli" bunlari da yapar
    kare_istek = "kare" in istenen or "canli" in istenen
    # u254: KURYE_GARAJ_SADECE=kare_lamba,kare_dizustu: yalniz bu kareler (digerlerinin kaydi ve dosyalari yerinde kalir)
    kare_kodlar = [x[len("kare_"):] for x in istenen if x.startswith("kare_")]
    kare_kodlar = [k for k in kare_kodlar if any(e['kod'] == k for e in GK_LISTE)]
    if kare_kodlar and not kare_istek:
        kare_istek = True
    else:
        kare_kodlar = None   # hepsi
    istenen = [x for x in istenen if x not in canli_istek and x != "kare" and not x.startswith("kare_")]
    canli_kodlar = []
    for x in canli_istek:
        for k in (CANLI_KODLAR if x == "canli" else (x[len("canli_"):],)):
            if k in CANLI_KODLAR and k not in canli_kodlar:
                canli_kodlar.append(k)
    if canli_istek and not canli_kodlar and not kare_istek:
        log("HATA: KURYE_GARAJ_SADECE'de gecerli canli nesne yok:", canli_istek, "gecerliler:", CANLI_KODLAR)
        return
    yalniz_canli = (bool(canli_kodlar) or kare_istek) and not yalniz_yerlesim
    if yalniz_canli:
        istenen = []
        boy = resim_boyu(os.path.join(CIKTI, ONEK + ".png"))
        if boy is None:
            log("HATA: yalniz canli nesneler icin once tam uretim calismali (%s.png yok)" % ONEK)
            return
        px_x, px_y = boy
        log("YALNIZ CANLI NESNELER:", canli_kodlar, "boy (diskteki %s.png)" % ONEK, px_x, px_y)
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
        if TOON:
            try:
                cd.dof.use_dof = False      # toon: her sey keskin ve duz (bulanik kenar ara ton uretir)
            except Exception:
                pass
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
        log("sahne hazir, gorunum", SC.view_settings.view_transform, "aygit", SC.cycles.device)

        t1 = time.time()
        ROOT = None
        parcalar = (
            ("oda", garaj_oda_ciz, {}),
            ("kepenk", kepenk_ciz, {}),
            ("disari", disari_ciz, {}),
            ("disari (isik varyantlari)", disari_varyant_ciz, {}),
            ("disari (kar)", kar_ciz, {}),
            ("toon: iceride su / kar", toon_ic_hava_ciz, {}),     # yalniz toon (orijinalde bos)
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
            ("kurulum: tabela", lambda: canli_yakala('tabela', lambda: kurulum_ciz(tabela_ciz)), {}),   # canli: tabela sallanir
            ("kurulum: masa", lambda: canli_yakala('masa', lambda: kurulum_ciz(masa_ciz)), {}),
            ("kurulum: pano", lambda: kurulum_ciz(pano_ciz), {}),
            ("kurulum: harita", lambda: kurulum_ciz(harita_ciz), {}),
            ("kurulum: aski", lambda: kurulum_ciz(aski_ciz), {}),
            ("kurulum: canta", lambda: canli_yakala('canta', lambda: kurulum_ciz(canta_ciz)), {}),   # canli: canta sallanir
            # dag bisikleti: kurulum ekranindaki yerinde (askidaki montun altinda, duvara yasli, masanin solunda; ayni kati donusum)
            ("kurulum: bisiklet", canli_bisiklet, {}),     # canli: arka teker doner (bisiklet ve tekeri yakalanir)
            ("kurulum: raf ve saat", lambda: canli_yakala('raf', lambda: kurulum_ciz(raf_ciz)), {}),
            ("kurulum: ampul", lambda: canli_yakala('ampul', lambda: kurulum_ciz(ampul_ciz)), {}),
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
                ae_guncelle(os.path.join(CIKTI, ONEK + "_yerlesim.json"))
            log("ok yalniz yerlesim %.1fs" % (time.time() - t1))
            return
        saat_ibrelerini_gizle()   # ibreleri arayuz cizer (taban, yamalar ve katmanlar ibresiz)
        garaj_isiklari_kur()
        if TOON:
            toon_hazirla(yukle=bool(sadece) or yalniz_canli)      # isiklar sertlesir; yalniz-yama / canli kipinde esikler diskten
        log("kuruldu: %d nesne (ana %d, ikincil %d) %.1fs" % (len(OBJS), len(ANA), len(IKINCIL), time.time() - t1))

        if yalniz_canli:
            if canli_kodlar:
                canli_sadece(canli_kodlar, px_x, px_y, ornek)
            if kare_istek:
                gk_hepsi(px_x, px_y, ornek, _oku(os.path.join(CIKTI, ONEK + ".png")), kare_kodlar)
            cizilen = list(canli_kodlar or [])
            if kare_istek:
                cizilen += list(kare_kodlar) if kare_kodlar else [e['kod'] for e in GK_LISTE]
            gk_duzelt(cizilen)   # u254: yalniz bu calismada cizilenler
            return
        if sadece:
            sadece_yamalar_ciz(sadece, px_x, px_y, ornek)
            return

        # 1) sahne (opak; toz hacmi acik): TABAN = yalniz ic lambalar (u227; gunun saati ve yagmur yamalarla, adim 2b)
        varyant_uygula("ic")
        sahne_yol = os.path.join(CIKTI, ONEK + ".png")
        sahne_ciz(sahne_yol, px_x, px_y, ornek)
        mb = os.path.getsize(sahne_yol) / 1048576.0
        log("%s.png %.1f MB, %.0f sn" % (ONEK, mb, time.time() - t1) + ("  UYARI: 10 MB'tan buyuk, cfg.json'da boyu kucult" if mb > 10 else ""))

        # 2) floresan sonukken yamasi: ayni bolge tozsuz, az ornekle yanik ve sonuk cizilir; yama = sahne + (sonuk - yanik)
        #    (kurulumdaki fark yontemi: degismeyen pikseller sahneyle birebir ayni, dikis olmaz)
        import numpy as np
        sahne = _oku(sahne_yol)
        fl_yama = None
        if FLORESAN and not TOON:      # toon: floresan yamasi yok (gece yamalarinin ustunde gunduz renkli kalirdi; bkz. "toon stili")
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
            if TOON:
                TOON_DURUM['maske'] = np.maximum(m_ana, m_iki)
            for kod, renk_no, alfa in (("ana", 0, m_ana), ("ikincil", 1, m_iki)):
                try:
                    katmanlar.append((kod, renk_no, katman_yaz(sahne, alfa, os.path.join(CIKTI, "%s_katman_%s.png" % (ONEK, kod)))))
                except Exception:
                    log("HATA katman", kod, "\n" + traceback.format_exc())
        except Exception:
            log("HATA maskeler (katmansiz devam)\n" + traceback.format_exc())
        log("maskeler ve katmanlar %.0f sn" % (time.time() - t2))
        garaj_yerlesim_yaz(px_x, px_y, katmanlar, fl_yama, sahne, isik)
        if TOON:
            toon_yerlesim_ek(sahne)
        # canli nesneler (ana menunun tiklanabilir esyalari): tabanla ayni kosulda kucuk dikdortgenler (bkz. "canli nesneler")
        try:
            canli_hepsi(CANLI_KODLAR, px_x, px_y, ornek, sahne)
            gk_hepsi(px_x, px_y, ornek, sahne)   # u253: pedal, zil, canta kapagi
            gk_duzelt()   # u254: varyantlar sahneyle birebir (kenarda hale yok)
        except Exception:
            log("HATA canli nesneler (atlandi)\n" + traceback.format_exc())
        log("ok ana menu garaji %.1fs" % (time.time() - t1))
    finally:
        temizle()
        TOON_DURUM.clear()
        CANLI_GRUP.clear()
        CANLI_BILGI.clear()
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
