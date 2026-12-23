# -*- coding: utf-8 -*-
"""Kurye Tycoon - Kurulum sahnesi ("Kurye Sirketini Kur" / yeni oyun ekraninin 3D arka plani).
Unity: Kurye Tycoon > Blender > Kurulum sahnesini uret (yeni oyun ekrani) (Editor/BlenderCalistir.cs). Blender arka planda
(-b) calisir; Text Editor'den de olur. Sahne yardimcilari hud_simgeler.py'den (box, cyl, prism, torus, lathe, rb, capsule, M...),
procedural malzeme dugumleri rozet_kutusu.py'deki yaklasimla (Cycles dugumleri, harici doku yok). Oyunda gercek zamanli 3D yok:
UiKurulumSahne.cs bu PNG'leri ust uste dizer.

Sahne: oyuncunun ilk "garaj ofisi". Beton zeminli kucuk bir garaj, sol duvardaki acik kapidan giren sabah gunesi, arka duvarda
sirket tabelasi, mantar pano ve sehir haritasi, altinda eski masa (dizustu, masa lambasi, kupa, fisler, bozuk paralar), solda
askida kurye montu ve kask, onde bisiklet, yerde teslimat cantasi, sagda (formun arkasinda kalan yer) koli rafi.
Olcu metre; x saga, z yukari, kamera -Y'den +Y'ye dik bakar (arka duvar y = 0, resim duzlemine paralel: tabela resimde duz bir
dikdortgendir, Unity sirket adini tam ustune yazar).

SIRKET RENGI CANLI: boyanabilir parcalar (notr acik gri malzeme) sahnede beyaz cikar; ayni kamerayla iki maske cizilir ve
sahne.png'nin o pikselleri ayri, saydam katmanlara kesilir. Unity katmani sahnenin ustune ayni yere koyup
-unity-background-image-tint-color ile sirket rengine boyar (gri tonlu isik x renk = boyanmis gorunum, golge ve parlamalar kalir).
  ana     : montun gogus bandinin altindaki govdesi, canta govdesi, tabela zemini, askidaki kaskin kabugu (u358; yaninda
            sirket adi: yazilar > kask, arayuz beyaz egik yazar)
  ikincil : montun gogus bandinin ustu (omuzlar), kollari ve yakasi (u237), canta armalari (on ve yan; harfi arayuz yazar),
            tabela cizgisi
Mont kapitone sisme mont (fermuar, orgu kol agizlari ve astar sabit koyu), bisiklet neon turuncu dag bisikleti (rengi SABIT: katmanlara girmez),
koliler ayrintili: ucu de ana menu garajiyla ORTAK (ana_menu_garaj.py bu dosyanin fonksiyonlarini kullanir: iki ekranda ayni model).

Ciktilar (Resources/UI/Kurulum/):
  sahne.png            opak, genislik x yukseklik (AYAR; varsayilan 1920 x 1080)
  katman_ana.png       saydam, kirpilmis (yeri yerlesim.json > katmanlar)
  katman_ikincil.png   saydam, kirpilmis
  yerlesim.json        BU BETIK YAZAR: resim boyu, tabelanin ve katmanlarin resimdeki yeri (0-1; x saga, y asagi), "cover" hizasi.
                       UiKurulumSahne.cs okur. Elle degistirme; sahneyi degistirip yeniden uret.
Ayar: ~/FoxCourier/hud_icons_final/kurulum_sahne/cfg.json (AYAR anahtarlari; ornek: {"pozlama": 0.3, "gunes": 5.0, "ornek": 128}).
Masa rozet panosundaki masanin aynisi: Tools/Blender/rozet_kutusu.py'nin fonksiyonlari (masa_ahsap, sumen_ciz, ms_kupa, ms_telefon,
ms_paralar, ms_banknotlar, ms_kalem) dogrudan yuklenir (rk_yukle; o dosya degismez, orada yapilan degisiklik buraya da yansir).
Hiz: toz hacmi yalniz ana sahnede; etkilesim kareleri tozsuz ve daha az ornekle, yalniz degisen bolge; yamalar "taban + (kare i -
kare 0)" farkiyla yazilir (parlaklik / dikis farki olmaz); iki boyama maskesi tek cizimde; hareketsiz etkilesimlerin maskesi
taban maskesinden kirpilir; sahne verisi cizimler arasinda bellekte kalir (use_persistent_data).
Hizli deneme: KURYE_HUD_SADECE=hizli (yari boy, az ornek). Etkilesim kareleri olmadan: KURYE_HUD_SADECE=karesiz.
YALNIZ YERLESIM (render yok): KURYE_KURULUM_SADECE=yerlesim (Unity: Kurye Tycoon > Blender > Kurulum sahnesi: yalniz yerlesim).
Yalniz aski (mont) ve canta kurulur, hicbir sey cizilmez; diskteki yerlesim.json'un armalar ve yazilar dizileri yeniden
hesaplanir (isik diskteki katman_*.png'den), geri kalani oldugu gibi kalir. Once tam uretim en az bir kez calismis olmali.
YALNIZ ETKILESIM: KURYE_KURULUM_ETKILESIM=canta,kupa (Unity: Kurye Tycoon > Blender > Kurulum sahnesi: yalniz canta ve kupa
yamalari). Sahne tam kurulur ama sahne.png ve katman_*.png yeniden CIZILMEZ (diskten okunur): yalniz sayilan etkilesimlerin
kareleri cizilir, e_<kod>_*.png yamalari yazilir ve yerlesim.json'daki kayitlari yenilenir / eklenir. Yeni bir etkilesim
eklendiginde butun sahneyi (ve 35 pedal karesini) yeniden cizmemek icin. Diskteki sahne.png bu betigin taban durusuyla ayni
olmali (kamera, isik, nesne yerleri degismediyse oyledir); kupa icin diskte e_lamba_1.png de olmali.
YALNIZ MONT KATMANI (u250; ~3-6 dk): KURYE_KURULUM_SADECE=mont (Unity: Kurye Tycoon > Blender > Kurulum sahnesi: yalniz mont
katmani; toon icin "(toon deneme): yalniz mont katmani"). Sahne tam kurulur; sahne.png, katmanlar ve etkilesim kareleri CIZILMEZ:
yalniz montun cevresindeki kucuk dikdortgen birkac kez cizilir ve mont_arka / mont_golge / mont_katman(_ana / _ikincil) / mont_kask
.png yazilir, yerlesim.json'a "montKatman" eklenir (gerisi aynen kalir). Ayrinti: "mont katmani" bolumu. Tam uretim de bunlari yazar.
Arma ve marka adi (arayuz yazar; bkz. baski_yeri, baski_kayitlari): armalar = cantanin on / yan armasi (IKINCIL baski; arayuz
simgeyi / harfi yazar; montta arma yok), yazilar = sirket adinin basildigi duz kumas bolgeleri (cantanin on cebi ve sag yani,
montun gogsu: "mont" = sirket adi, "mont_alt" = altindaki kucuk sabit satir; ANA renk kumas, geometri eklenmez).
Etkilesim (bkz. "etkilesimler" bolumu): e_<kod>_<k>.png (+ _ana / _ikincil) yamalari ve yerlesim.json > etkilesimler.

Kalite surumu (kompozisyon, kamera, nesne yerleri ve katman sistemi ayni): kumaslar gercek geometriyle kivrimli (mont:
kapitone dilimler, buzgulu etek, dikisler, fermuar disleri, cepler, dik yaka; canta: yumusak kumas kup,
sisik paneller, gri bant ve dokuma serit, kose fermuari, fermuarli on ve yan cep, dikisler, tutamaklar, askilar, toka, kuscuk), seritler ve armalar kumasin yuzeyini izler. Bisiklet: dag bisikleti (blok disli lastik, capraz
teller, disk frenler, amortisorlu catal, uclu aynakol, kaset ve aktarici, baklali zincir, kablolar; bkz. "dag bisikleti" bolumu). Tabela percinli sac levha; masa
tahtali ve cerceveli cekmeceli; pano notlari / harita kivrik ve basili; koliler bantli, etiketli, farkli boy ve tonda.
TOON DENEMESI: KURYE_KURULUM_STIL=toon (Unity: Kurye Tycoon > Blender > Kurulum sahnesini uret (toon deneme)). Ayni sahne duz
renkli, dort sert isik kademeli halde AYRI klasore yazilir: Resources/UI/KurulumToon/ (dosya adlari ayni); orijinal dosyalara
dokunulmaz. Ayari ~/FoxCourier/hud_icons_final/kurulum_sahne_toon/cfg.json (AYAR + KS_TOON_AYAR). Yalniz-yerlesim ve
yalniz-etkilesim kipleri toon'da da calisir (toon klasorunde). Ayrinti: asagida "toon stili" bolumu.
Malzemeler: kir, asinma, catlak, soyulmus boya, akinti izi (gurultu, Voronoi, Pointiness, AO dugumu). Havada toz (AYAR['toz']):
gunes huzmesi gorunur; render uzarsa toz = 0 ya da ornek dusurulur. Boyanabilir parcalar notr gri kalir: kir yalniz koyulastirir.
"""
import os

_kok = os.environ.get("KURYE_TYCOON_KOK", "")
_hud = os.path.join(_kok, "Tools", "Blender", "hud_simgeler.py") if _kok else "hud_simgeler.py"
HUD_SIMGE_KUTUPHANE = True
exec(open(_hud, encoding="utf-8").read())
import random

OUT_DIR = os.path.join(os.path.expanduser("~"), "FoxCourier", "hud_icons_final", "kurulum_sahne")
CIKTI = os.path.join(_kok, "Resources", "UI", "Kurulum") if _kok else OUT_DIR

AYAR = dict(genislik=1920, yukseklik=1080, ornek=192, ornek_kare=128, ornek_maske=40, pozlama=0.35, png_sikistirma=90,
            gunes=6.0,        # sabah gunesi (W/m2)
            gok=0.6,          # kapidan giren gok isigi (dunya arka plani)
            kapi=60.0,        # kapidaki yumusak soguk dolgu (alan isigi, W)
            ampul=40.0,       # tavandan sarkan ampul (W; tabela ve masa)
            masa_lambasi=5.0, # masa lambasi (W)
            dolgu=25.0,       # kamera tarafindan cok hafif dolgu (W; sag taraf simsiyah kalmasin)
            toz=0.02,         # havadaki toz yogunlugu (gunes huzmesi; 0 = kapali, render hizlanir)
            fstop=2.0, odak=6.0,
            katman_kazanc=1.6)   # boyanabilir katmanin parlakligi en cok bu kadar yukseltilir (renkler canli ciksin)

# Kamera: (KAM_X, KAM_Y, KAM_Z), +Y'ye dik bakar (KAM_X < 0: sol duvar dibindeki bisiklet kadraja tam girsin). TW: yatay tanjant genisligi; A_UST: resmin ust kenarinin egimi (yukari +).
KAM_X, KAM_Y, KAM_Z = -0.65, -6.5, 1.5
TW, A_UST = 0.985, 0.20
TH = TW * 9.0 / 16.0

# Tabela (arka duvarda, yuzu y = TABELA_Y): Unity sirket adini bu dikdortgene yazar.
TABELA = dict(x0=-2.0, x1=-0.3, z0=1.60, z1=2.05)
TABELA_Y = -0.045

# Duvar saati merkezi (tabelanin sag ust kosesinin ustu; kurulum formunun soluna dusmeli, arayuz ibreleri buraya cizer).
SAAT_X, SAAT_Z = -0.30, 2.25
SAAT_R, SAAT_DUVAR_Y, SAAT_KADRAN_Z = 0.133, -0.001, 0.024     # kadran yaricapi; kasanin arkasi (duvar); kadranin duvardan uzakligi
SAAT_YUZ_Y = SAAT_DUVAR_Y - SAAT_KADRAN_Z                       # kadran duzlemi (arayuz ibreleri bu duzlemdeki daireye cizilir)

# Bisiklet (dag bisikleti; bkz. "dag bisikleti" bolumu): arka tekerin yere degdigi nokta, yonu (derece; 0 = duvara paralel, on
# saga; eksi = on taraf kameraya dogru), yatisi (eksi = sol yanina, duvara dogru), yunusu (eksi = on kalkar) ve direksiyon acisi
# (eksi = on teker kameraya dogru kirik). Masanin solunda, askidaki montun altinda, arka duvara yasli: sol elcigin ucu duvardaki
# yagli boya kusaga degiyor (y ~ -0.008), arka lastik sol duvarin supurgeliginin 6 mm onunde (x ~ -3.576), on lastik masanin sol
# kenarinin 6 cm solunda biter (x ~ -1.99): masaya dayali degil. Direksiyon kirik oldugu icin on teker yatik bisiklette ~5 mm
# alcalir; BIS_YUNUS ve BIS_YER z bunu duzeltir (iki lastik de yere tam basar). Degerler Blender'siz, ayni donusumlerle sayisal
# olarak cozuldu; kadro olculeri ya da gidon eni degisirse yeniden cozulmeli. Ana menu garaji ayni degerleri kullanir (ayni yer).
BIS_YER = (-3.2450, -0.2922, 0.0004)
BIS_YON, BIS_YATIS, BIS_DIREKSIYON = -9.0, -12.0, -44.0
BIS_YUNUS = -0.194

ANA, IKINCIL = [], []     # boyanabilir nesneler (katmanlar)
EKSTRA = []               # OBJS disinda olusturulanlar (bos nesne)
HACIM = []                # toz hacmi (maskelerde gizlenir)
MASKE_MAT = {}            # maske cizimindeki isik yayan malzemeler (ana kirmizi, ikincil yesil)
KAZANC = {}               # katman dosyasi -> parlaklik carpani (etkilesim yamalarinin katmanlari ayni carpani kullanir)
POZ = {}                  # etkilesim karelerinde oynatilan parcalar (kok / nesne / isik)
GRUP = {}                 # etkilesimli nesne gruplari: kod -> [nesne] (sicak nokta ve yama alani bunlardan hesaplanir)
GRUP_SICAK = {}           # sicak noktasi grubun yalniz bir parcasi olan etkilesimler: kod -> [nesne] (canta: yalniz kapak)
ISIKLAR = []
MK_KASK = []              # askidaki kaskin nesneleri (aski_ciz doldurur; mont katmaninda kask ayri: mk_uret)


def ayar_oku():
    cp = os.path.join(OUT_DIR, "cfg.json")
    if os.path.exists(cp):
        with open(cp, encoding="utf-8") as fh:
            AYAR.update(json.load(fh))


def resimde(x, y, z):
    """Dunya noktasi -> resim koordinati (u saga, v asagi, 0-1)."""
    t = y - KAM_Y
    return (0.5 + (x - KAM_X) / (TW * t), (A_UST - (z - KAM_Z) / t) / TH)


def ana_boya(*obs):
    ANA.extend(obs)
    return obs[0]


def iki_boya(*obs):
    IKINCIL.extend(obs)
    return obs[0]


# ------------------------------------------------------------------ malzeme dugumleri (rozet_kutusu.py ile ayni yaklasim)
def _yeni_mat(ad, renk):
    m = bpy.data.materials.new(ad)
    try:
        m.use_nodes = True
    except Exception:
        pass
    _MADE['materials'].append(m)
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    col = hx(PAL.get(renk, renk)) if isinstance(renk, str) else tuple(renk)
    b.inputs["Base Color"].default_value = (*col, 1)
    m.diffuse_color = (*col, 1)
    return m, nt, b, col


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


def _bag(nt, cikis, giris):
    try:
        nt.links.new(cikis, giris)
        return True
    except Exception:
        return False


def _bsdf_bag(nt, b, cikis, adlar):
    for a in adlar:
        if a in b.inputs:
            return _bag(nt, cikis, b.inputs[a])
    return False


def _koord(nt, olcek=(1.0, 1.0, 1.0), don=(0.0, 0.0, 0.0), rastgele=True):
    """Object koordinati (+ nesne basina kayma), once dondur, sonra olcekle. Cikis: vektor soketi."""
    tc = _d(nt, "ShaderNodeTexCoord")
    v = tc.outputs["Object"]
    if rastgele:
        oi = _d(nt, "ShaderNodeObjectInfo")
        ka = _d(nt, "ShaderNodeVectorMath", operation='MULTIPLY')
        _bag(nt, oi.outputs["Random"], ka.inputs[0])
        ka.inputs[1].default_value = (17.31, 5.93, 11.17)
        top = _d(nt, "ShaderNodeVectorMath", operation='ADD')
        _bag(nt, v, top.inputs[0])
        _bag(nt, ka.outputs[0], top.inputs[1])
        v = top.outputs[0]
    if any(abs(a) > 1e-6 for a in don):
        m1 = _d(nt, "ShaderNodeMapping", {"Rotation": don})
        _bag(nt, v, m1.inputs["Vector"])
        v = m1.outputs["Vector"]
    m2 = _d(nt, "ShaderNodeMapping", {"Scale": olcek})
    _bag(nt, v, m2.inputs["Vector"])
    return m2.outputs["Vector"]


def _gurultu(nt, v, olcek, detay=2.0, puruz=0.5, bozulma=0.0):
    n = _d(nt, "ShaderNodeTexNoise", {"Scale": olcek, "Detail": detay, "Roughness": puruz, "Distortion": bozulma})
    _bag(nt, v, n.inputs["Vector"])
    return n.outputs["Fac"]


def _aralik(nt, deger, a0, a1, b0, b1):
    r = _d(nt, "ShaderNodeMapRange", {"From Min": a0, "From Max": a1, "To Min": b0, "To Max": b1})
    _bag(nt, deger, r.inputs["Value"])
    return r.outputs["Result"]


def _islem(nt, op, a, b=None, b_deger=0.0):
    n = _d(nt, "ShaderNodeMath", operation=op)
    if isinstance(a, (int, float)):
        n.inputs[0].default_value = a
    else:
        _bag(nt, a, n.inputs[0])
    if b is not None and not isinstance(b, (int, float)):
        _bag(nt, b, n.inputs[1])
    else:
        n.inputs[1].default_value = b if isinstance(b, (int, float)) else b_deger
    return n.outputs[0]


def _karistir(nt, fac, a, b, tur='MIX'):
    """Renk karisimi; a, b soket ya da (r, g, b). Cikis renk soketi."""
    try:
        n = nt.nodes.new("ShaderNodeMixRGB")
        n.blend_type = tur
        ia, ib, out = n.inputs["Color1"], n.inputs["Color2"], n.outputs["Color"]
        ifac = n.inputs["Fac"]
    except Exception:
        n = nt.nodes.new("ShaderNodeMix")
        n.data_type = 'RGBA'
        n.blend_type = tur
        ia, ib, out, ifac = n.inputs[6], n.inputs[7], n.outputs[2], n.inputs[0]
    for giris, deger in ((ia, a), (ib, b)):
        if isinstance(deger, tuple):
            giris.default_value = (*deger[:3], 1.0)
        else:
            _bag(nt, deger, giris)
    if isinstance(fac, (int, float)):
        ifac.default_value = fac
    else:
        _bag(nt, fac, ifac)
    return out


def _kabartma(nt, b, yukseklik, guc, mesafe=0.002):
    bp = _d(nt, "ShaderNodeBump", {"Strength": guc, "Distance": mesafe})
    _bag(nt, yukseklik, bp.inputs["Height"])
    _bsdf_bag(nt, b, bp.outputs["Normal"], ("Normal",))
    return bp


def _ton(col, k):
    return tuple(min(1.0, c * k) for c in col)


def _mat(anahtar, ad, renk, puruz, kur=None, metalik=0.0, kaplama=0.0, yansima=0.5, sheen=0.0):
    """Onbellekli malzeme: temel degerler + kur(nt, b, col) ile dugumler (kurulamazsa duz renk kalir)."""
    if anahtar in _MATS:
        return _MATS[anahtar]
    m, nt, b, col = _yeni_mat(ad, renk)
    b.inputs["Roughness"].default_value = puruz
    set_in(b, ("Metallic",), metalik)
    set_in(b, ("Coat Weight", "Clearcoat"), kaplama)
    set_in(b, ("Coat Roughness", "Clearcoat Roughness"), 0.08)
    set_in(b, ("Specular IOR Level", "Specular"), yansima)
    if sheen > 0:
        set_in(b, ("Sheen Weight", "Sheen"), sheen)
        set_in(b, ("Sheen Roughness",), 0.45)
    if kur is not None:
        try:
            kur(nt, b, col)
        except Exception as e:
            log("malzeme dokusu kurulamadi (duz):", ad, e)
    _MATS[anahtar] = m
    return m


def _kenar_cizgi(nt, v, olcek, kalinlik, rastgele=1.0):
    """Voronoi hucre kenarlarina uzaklik -> ince cizgi maskesi (catlak, derz, hucre siniri). 1 = cizgi."""
    vr = _d(nt, "ShaderNodeTexVoronoi", {"Scale": olcek, "Randomness": rastgele}, feature='DISTANCE_TO_EDGE')
    _bag(nt, v, vr.inputs["Vector"])
    return _aralik(nt, vr.outputs["Distance"], 0.0, kalinlik, 1.0, 0.0)


def _ao_kir(nt, b, renk_s, col, guc=0.55, mesafe=0.22):
    """Kose ve dip kirlenmesi (Cycles AO dugumu): duvar-zemin birlesimi, esyalarin arkasi koyulasir. Kurulamazsa renk aynen kalir."""
    try:
        ao = _d(nt, "ShaderNodeAmbientOcclusion", {"Distance": mesafe}, samples=4)
        maske = _aralik(nt, ao.outputs["AO"], 0.35, 0.95, guc, 0.0)
        return _karistir(nt, maske, renk_s, _ton(col, 0.32))
    except Exception as e:
        log("AO dugumu yok:", e)
        return renk_s


def beton():
    """Garaj zemini: perdahli eski beton. Buyuk nem / yag lekeleri, kilcal catlaklar, gozenek ve cukurcuklar, yer yer parlamis
    (cilalanmis) yuzey, duvar dibinde kir."""
    def kur(nt, b, col):
        v = _koord(nt, (1.0, 1.0, 1.0), rastgele=False)
        leke = _aralik(nt, _gurultu(nt, v, 0.9, 7.0, 0.65, 0.5), 0.30, 0.70, 0.0, 1.0)
        orta = _aralik(nt, _gurultu(nt, v, 4.5, 5.0, 0.6), 0.35, 0.65, 0.0, 1.0)
        ince = _gurultu(nt, v, 38.0, 3.0, 0.6)
        renk = _karistir(nt, leke, _ton(col, 0.66), _ton(col, 1.10))
        renk = _karistir(nt, _islem(nt, 'MULTIPLY', orta, 0.35), renk, _ton(col, 0.80))
        renk = _karistir(nt, _aralik(nt, ince, 0.38, 0.75, 0.0, 0.35), renk, _ton(col, 0.60))
        yag = _aralik(nt, _gurultu(nt, v, 0.55, 4.0, 0.55, 0.8), 0.60, 0.68, 0.0, 0.7)
        renk = _karistir(nt, yag, renk, _ton(col, 0.30))
        catlak = _islem(nt, 'MULTIPLY', _kenar_cizgi(nt, _koord(nt, (1.0, 1.0, 1.0), rastgele=False), 1.15, 0.006),
                        _aralik(nt, _gurultu(nt, v, 0.6, 2.0, 0.5), 0.45, 0.6, 0.0, 1.0))
        renk = _karistir(nt, _islem(nt, 'MULTIPLY', catlak, 0.8), renk, _ton(col, 0.25))
        cukur = _aralik(nt, _gurultu(nt, v, 120.0, 1.0, 0.5), 0.72, 0.80, 0.0, 1.0)
        renk = _karistir(nt, _islem(nt, 'MULTIPLY', cukur, 0.5), renk, _ton(col, 0.4))
        renk = _ao_kir(nt, b, renk, col, 0.6, 0.30)
        _bag(nt, renk, b.inputs["Base Color"])
        pz = _aralik(nt, leke, 0.0, 1.0, 0.36, 0.80)
        pz = _islem(nt, 'SUBTRACT', pz, _islem(nt, 'MULTIPLY', yag, 0.30))
        pz = _islem(nt, 'ADD', pz, _islem(nt, 'MULTIPLY', orta, 0.10))
        _bag(nt, pz, b.inputs["Roughness"])
        yuk = _islem(nt, 'ADD', _islem(nt, 'MULTIPLY', ince, 0.6), _islem(nt, 'MULTIPLY', _gurultu(nt, v, 260.0, 1.0, 0.5), 0.4))
        yuk = _islem(nt, 'SUBTRACT', yuk, _islem(nt, 'ADD', _islem(nt, 'MULTIPLY', catlak, 1.5), _islem(nt, 'MULTIPLY', cukur, 0.8)))
        _kabartma(nt, b, yuk, 0.30, 0.003)
    return _mat(('beton',), "Ks_beton", '#8C8780', 0.65, kur, yansima=0.4)


def siva(renk='#C9BEAA', leke=1.0, soyulma=0.0, alt_renk='#B4AD9E'):
    """Eski boyali siva duvar: ton lekeleri, mala / rulo izi kabartmasi, kilcal catlaklar, yukaridan akan su / kir izleri, dipte ve
    koselerde kir (AO). soyulma > 0: yagli boya yer yer kalkmis, altindan eski siva gorunur (kenari kabarik)."""
    def kur(nt, b, col):
        v = _koord(nt, (1.0, 1.0, 1.0), rastgele=False)
        buyuk = _aralik(nt, _gurultu(nt, v, 0.7, 6.0, 0.62, 0.7), 0.3, 0.7, 0.0, 1.0)
        renk_s = _karistir(nt, buyuk, _ton(col, 1.0 - 0.24 * leke), _ton(col, 1.05))
        kir = _aralik(nt, _gurultu(nt, v, 3.5, 5.0, 0.68), 0.56, 0.78, 0.0, 0.5 * leke)
        renk_s = _karistir(nt, kir, renk_s, _ton(col, 0.58))
        # akinti izleri: dikeyde uzamis gurultu, yer yer
        ak = _gurultu(nt, _koord(nt, (9.0, 9.0, 0.35), rastgele=False), 1.0, 4.0, 0.6)
        akm = _islem(nt, 'MULTIPLY', _aralik(nt, ak, 0.56, 0.74, 0.0, 1.0), _aralik(nt, _gurultu(nt, v, 0.5, 2.0, 0.5), 0.42, 0.62, 0.0, 0.45 * leke))
        renk_s = _karistir(nt, akm, renk_s, _ton(col, 0.60))
        catlak = _islem(nt, 'MULTIPLY', _kenar_cizgi(nt, v, 2.4, 0.004), _aralik(nt, _gurultu(nt, v, 0.8, 2.0, 0.5), 0.50, 0.62, 0.0, 1.0))
        renk_s = _karistir(nt, _islem(nt, 'MULTIPLY', catlak, 0.7 * leke), renk_s, _ton(col, 0.35))
        mala = _gurultu(nt, v, 14.0, 4.0, 0.6, 2.2)
        yuk = _islem(nt, 'ADD', _islem(nt, 'MULTIPLY', _gurultu(nt, v, 70.0, 3.0, 0.6), 0.35), _islem(nt, 'MULTIPLY', mala, 0.9))
        yuk = _islem(nt, 'SUBTRACT', yuk, _islem(nt, 'MULTIPLY', catlak, 1.2))
        if soyulma > 0:
            sm = _aralik(nt, _gurultu(nt, v, 2.6, 6.0, 0.70, 0.3), 0.70 - 0.12 * soyulma, 0.705 - 0.12 * soyulma, 0.0, 1.0)
            alt = hx(alt_renk)
            alt_s = _karistir(nt, _aralik(nt, _gurultu(nt, v, 20.0, 3.0, 0.6), 0.3, 0.7, 0.0, 1.0), _ton(alt, 0.82), _ton(alt, 1.05))
            renk_s = _karistir(nt, sm, renk_s, alt_s)
            yuk = _islem(nt, 'SUBTRACT', yuk, _islem(nt, 'MULTIPLY', sm, 1.6))
            _bag(nt, _aralik(nt, sm, 0.0, 1.0, 0.62, 0.92), b.inputs["Roughness"])
        renk_s = _ao_kir(nt, b, renk_s, col, 0.55 * leke, 0.25)
        _bag(nt, renk_s, b.inputs["Base Color"])
        _kabartma(nt, b, yuk, 0.30, 0.004)
    return _mat(('siva', renk, leke, soyulma, alt_renk), "Ks_siva", renk, 0.88, kur, yansima=0.25)


def ahsap(koyu='#3A2414', acik='#7A5230', puruz=0.5, yon='X', olcek=10.0, cila=0.1, eskime=0.6):
    """Damarli ahsap (uzatilmis halka dokusu + lif); yon: damarin uzandigi yerel eksen. olcek metre icin ~10. eskime: kenarlarda
    asinmis (acik) cila, oyuklarda kir, yuzeyde cizik ve lekeler."""
    def kur(nt, b, col):
        don = {'X': (0.0, 0.0, 0.0), 'Z': (0.0, math.pi / 2, 0.0), 'Y': (0.0, 0.0, math.pi / 2)}.get(yon, (0.0, 0.0, 0.0))
        s = olcek
        v = _koord(nt, (0.10 * s, 1.0 * s, 1.0 * s), don)
        wv = _d(nt, "ShaderNodeTexWave", {"Scale": 1.6, "Distortion": 5.5, "Detail": 3.0, "Detail Scale": 1.4,
                                          "Detail Roughness": 0.6}, wave_type='RINGS', rings_direction='SPHERICAL', wave_profile='SAW')
        _bag(nt, v, wv.inputs["Vector"])
        halka = wv.outputs["Fac"]
        lif = _gurultu(nt, _koord(nt, (0.04 * s, 3.0 * s, 3.0 * s), don), 26.0, 4.0, 0.65)
        cr = _d(nt, "ShaderNodeValToRGB")
        el = cr.color_ramp.elements
        el[0].position, el[0].color = 0.0, (*hx(acik), 1)
        el[1].position, el[1].color = 0.80, (*_ton(hx(koyu), 1.15), 1)
        _bag(nt, halka, cr.inputs["Fac"])
        renk_s = _karistir(nt, _aralik(nt, lif, 0.35, 0.65, 0.0, 0.5), cr.outputs["Color"], _ton(hx(koyu), 0.6))
        pz = _aralik(nt, lif, 0.3, 0.7, puruz * 0.85, min(1.0, puruz * 1.3))
        yuk = _islem(nt, 'ADD', _islem(nt, 'MULTIPLY', halka, 0.5), lif)
        if eskime > 0:
            vv = _koord(nt, (1.0, 1.0, 1.0))
            g = _d(nt, "ShaderNodeNewGeometry")
            kenar = _islem(nt, 'MULTIPLY', _aralik(nt, g.outputs["Pointiness"], 0.52, 0.60, 0.0, 1.0),
                           _aralik(nt, _gurultu(nt, vv, 40.0, 3.0, 0.6), 0.3, 0.6, 0.2, 1.0))
            renk_s = _karistir(nt, _islem(nt, 'MULTIPLY', kenar, 0.75 * eskime), renk_s, _ton(hx(acik), 1.35))
            oyuk = _aralik(nt, g.outputs["Pointiness"], 0.40, 0.49, 0.6 * eskime, 0.0)
            renk_s = _karistir(nt, oyuk, renk_s, _ton(hx(koyu), 0.35))
            lk = _aralik(nt, _gurultu(nt, vv, 5.0, 4.0, 0.6), 0.55, 0.75, 0.0, 0.45 * eskime)
            renk_s = _karistir(nt, lk, renk_s, _ton(hx(koyu), 0.55))
            cizik = _aralik(nt, _gurultu(nt, _koord(nt, (2.0 * s, 60.0 * s, 60.0 * s), don), 1.0, 2.0, 0.5), 0.70, 0.74, 0.0, 1.0)
            renk_s = _karistir(nt, _islem(nt, 'MULTIPLY', cizik, 0.35 * eskime), renk_s, _ton(hx(acik), 1.2))
            pz = _islem(nt, 'ADD', pz, _islem(nt, 'MULTIPLY', _islem(nt, 'ADD', kenar, lk), 0.25 * eskime))
            yuk = _islem(nt, 'SUBTRACT', yuk, _islem(nt, 'MULTIPLY', cizik, 0.6))
        _bag(nt, renk_s, b.inputs["Base Color"])
        _bag(nt, pz, b.inputs["Roughness"])
        _kabartma(nt, b, yuk, 0.22, 0.002)
    return _mat(('ahsap', koyu, acik, puruz, yon, olcek, cila, eskime), "Ks_ahsap", koyu, puruz, kur, kaplama=cila)


def metal(renk='#8A8D92', puruz=0.38, leke=1.0):
    """Boyasiz / galvaniz / krom metal: lekeli ton ve puruzluluk (parmak izi, toz), ince cizik kabartmasi, oyuklarda kararma."""
    def kur(nt, b, col):
        v = _koord(nt, (1.0, 1.0, 1.0))
        g = _aralik(nt, _gurultu(nt, v, 9.0, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0)
        renk_s = _karistir(nt, g, _ton(col, 1.0 - 0.25 * leke), _ton(col, 1.08))
        toz = _aralik(nt, _gurultu(nt, v, 30.0, 4.0, 0.65), 0.55, 0.8, 0.0, 0.35 * leke)
        renk_s = _karistir(nt, toz, renk_s, _ton(col, 0.55))
        geo = _d(nt, "ShaderNodeNewGeometry")
        renk_s = _karistir(nt, _aralik(nt, geo.outputs["Pointiness"], 0.40, 0.49, 0.5 * leke, 0.0), renk_s, _ton(col, 0.3))
        _bag(nt, renk_s, b.inputs["Base Color"])
        pz = _aralik(nt, g, 0.0, 1.0, puruz * 0.7, min(1.0, puruz * 1.35))
        _bag(nt, _islem(nt, 'ADD', pz, _islem(nt, 'MULTIPLY', toz, 0.5)), b.inputs["Roughness"])
        _kabartma(nt, b, _gurultu(nt, _koord(nt, (4.0, 300.0, 300.0), rastgele=False), 1.0, 2.0, 0.6), 0.05, 0.001)
    return _mat(('metal', renk, puruz, leke), "Ks_metal", renk, puruz, kur, metalik=1.0)


def aluminyum(renk='#C3C6CA', puruz=0.32):
    """Eloksal aluminyum (dizustu govdesi): kumlanmis ince mat yuzey (izotrop ince kabartma; firca izi yok), hafif ton dalgasi,
    pahli kenarlarda elmas kesim parlaklik (Pointiness), cok hafif parmak izi lekesi (puruzluluk)."""
    def kur(nt, b, col):
        v = _koord(nt, (1.0, 1.0, 1.0), rastgele=False)
        ton = _aralik(nt, _gurultu(nt, v, 6.0, 3.0, 0.5), 0.3, 0.7, 0.0, 1.0)
        renk_s = _karistir(nt, ton, _ton(col, 0.97), _ton(col, 1.02))
        geo = _d(nt, "ShaderNodeNewGeometry")
        pah = _aralik(nt, geo.outputs["Pointiness"], 0.53, 0.60, 0.0, 1.0)
        renk_s = _karistir(nt, _islem(nt, 'MULTIPLY', pah, 0.5), renk_s, _ton(col, 1.12))
        _bag(nt, renk_s, b.inputs["Base Color"])
        iz = _aralik(nt, _gurultu(nt, v, 40.0, 4.0, 0.6), 0.55, 0.75, 0.0, 0.08)
        pz = _islem(nt, 'ADD', _aralik(nt, ton, 0.0, 1.0, puruz * 0.95, puruz * 1.05), iz)
        _bag(nt, _islem(nt, 'SUBTRACT', pz, _islem(nt, 'MULTIPLY', pah, 0.15)), b.inputs["Roughness"])
        _kabartma(nt, b, _gurultu(nt, v, 2500.0, 1.0, 0.5), 0.02, 0.0002)
    return _mat(('aluminyum', renk, puruz), "Ks_aluminyum", renk, puruz, kur, metalik=1.0)


def plastik(renk, puruz=0.4, kaplama=0.0):
    """Plastik: kalip kumlamasi (ince kabartma), parmak izi / toz lekeleriyle degisen parlaklik."""
    def kur(nt, b, col):
        v = _koord(nt, (1.0, 1.0, 1.0))
        g = _gurultu(nt, v, 40.0, 3.0, 0.5)
        l = _aralik(nt, _gurultu(nt, v, 7.0, 4.0, 0.6), 0.45, 0.75, 0.0, 1.0)
        renk_s = _karistir(nt, _aralik(nt, g, 0.3, 0.7, 0.0, 1.0), _ton(col, 0.92), _ton(col, 1.05))
        _bag(nt, _karistir(nt, _islem(nt, 'MULTIPLY', l, 0.18), renk_s, (0.35, 0.33, 0.30)), b.inputs["Base Color"])
        _bag(nt, _islem(nt, 'ADD', _aralik(nt, g, 0.3, 0.7, puruz * 0.85, min(1.0, puruz * 1.15)), _islem(nt, 'MULTIPLY', l, 0.22)), b.inputs["Roughness"])
        _kabartma(nt, b, _gurultu(nt, v, 600.0, 1.0, 0.5), 0.03, 0.0004)
    return _mat(('plastik', renk, puruz, kaplama), "Ks_plastik", renk, puruz, kur, kaplama=kaplama)


def kaucuk():
    """Lastik / tutamak: mat siyah, tozlu (acik gri pudra oyuklarda ve duzensiz), ince kalip dokusu."""
    def kur(nt, b, col):
        v = _koord(nt, (1.0, 1.0, 1.0))
        toz = _aralik(nt, _gurultu(nt, v, 22.0, 5.0, 0.65), 0.42, 0.8, 0.0, 0.6)
        geo = _d(nt, "ShaderNodeNewGeometry")
        oyuk = _aralik(nt, geo.outputs["Pointiness"], 0.42, 0.495, 0.55, 0.0)
        m = _islem(nt, 'MAXIMUM', toz, oyuk)
        _bag(nt, _karistir(nt, m, col, (0.13, 0.115, 0.10)), b.inputs["Base Color"])
        _bag(nt, _aralik(nt, m, 0.0, 0.6, 0.62, 0.92), b.inputs["Roughness"])
        _kabartma(nt, b, _gurultu(nt, v, 220.0, 1.0, 0.5), 0.10, 0.0008)
    return _mat(('kaucuk',), "Ks_kaucuk", '#121212', 0.78, kur, yansima=0.35)


def kumas(renk, puruz=0.85, orgu=380.0, kirisik=0.0, parlak=0.0, kir=0.0):
    """Dokuma kumas: iki yonlu orgu kabartmasi (iplik), iplik tonu farki, hafif tuylenme (sheen). Buyuk kivrimlar geometride;
    kirisik > 0 ise ek ince burusukluk kabartmasi. parlak: kaplamali (branda / softshell) yuzey. kir: yerel z'de dibe dogru kirlenme."""
    def kur(nt, b, col):
        v = _koord(nt, (1.0, 1.0, 1.0), rastgele=False)
        w1 = _d(nt, "ShaderNodeTexWave", {"Scale": orgu, "Distortion": 0.6, "Detail": 1.0}, wave_type='BANDS', bands_direction='X')
        w2 = _d(nt, "ShaderNodeTexWave", {"Scale": orgu, "Distortion": 0.6, "Detail": 1.0}, wave_type='BANDS', bands_direction='Z')
        w3 = _d(nt, "ShaderNodeTexWave", {"Scale": orgu, "Distortion": 0.6, "Detail": 1.0}, wave_type='BANDS', bands_direction='Y')
        for w in (w1, w2, w3):
            _bag(nt, v, w.inputs["Vector"])
        doku = _islem(nt, 'MULTIPLY', _islem(nt, 'MAXIMUM', w1.outputs["Fac"], w3.outputs["Fac"]), w2.outputs["Fac"])
        vr = _koord(nt, (1.0, 1.0, 1.0))
        ton = _aralik(nt, _gurultu(nt, vr, 14.0, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0)
        renk_s = _karistir(nt, ton, _ton(col, 0.86), _ton(col, 1.05))
        renk_s = _karistir(nt, _aralik(nt, doku, 0.2, 0.8, 0.22, 0.0), renk_s, _ton(col, 0.72))
        asin = _aralik(nt, _gurultu(nt, vr, 55.0, 4.0, 0.7), 0.62, 0.85, 0.0, 0.35)                # yipranma: iplik agarmasi / koyu nokta
        renk_s = _karistir(nt, asin, renk_s, _ton(col, 0.74))
        if kir > 0:
            ay = _d(nt, "ShaderNodeSeparateXYZ")
            tc = _d(nt, "ShaderNodeTexCoord")
            _bag(nt, tc.outputs["Object"], ay.inputs[0])
            dip = _islem(nt, 'MULTIPLY', _aralik(nt, ay.outputs["Z"], 0.0, 0.16, kir, 0.0), _aralik(nt, _gurultu(nt, vr, 9.0, 4.0, 0.6), 0.25, 0.7, 0.35, 1.0))
            renk_s = _karistir(nt, dip, renk_s, _ton(col, 0.52))
        _bag(nt, renk_s, b.inputs["Base Color"])
        _bag(nt, _aralik(nt, ton, 0.0, 1.0, puruz * 0.9, min(1.0, puruz * 1.1)), b.inputs["Roughness"])
        yuk = _islem(nt, 'MULTIPLY', doku, 0.14)
        if kirisik > 0:
            yuk = _islem(nt, 'ADD', yuk, _islem(nt, 'MULTIPLY', _gurultu(nt, _koord(nt, (1.0, 1.0, 0.45)), 9.0, 2.0, 0.45, 1.2), kirisik * 6.0))
        _kabartma(nt, b, yuk, 0.6, 0.0015)
    return _mat(('kumas', renk, puruz, orgu, kirisik, parlak, kir), "Ks_kumas", renk, puruz, kur, yansima=0.25 + 0.25 * parlak,
                sheen=0.5 * (1.0 - parlak), kaplama=0.25 * parlak)


def naylon(renk, puruz=0.42):
    """Sisme montun dis yuzeyi: ince dokunmus, hafif parlak naylon (dokuma deseni gorunmeyecek kadar ince). Yumusak genis
    parlama + egik bakista kadifemsi isilti (sheen), ince kaplama; kumasin hisirtili kirisikligi kabartmada ve puruzde (parlama
    kirik kirik gezer); dikis cukurlarinda ve kivrim diplerinde hafif koyulasma (AO). Notr gri verilirse boyanabilir: doku
    yalniz koyulastirir, renk katmaz."""
    def kur(nt, b, col):
        vr = _koord(nt, (1.0, 1.0, 1.0))
        ton = _aralik(nt, _gurultu(nt, vr, 11.0, 3.0, 0.6), 0.3, 0.7, 0.0, 1.0)
        kir = _gurultu(nt, vr, 46.0, 3.0, 0.6, 1.4)                                   # hisirtili ince kirisiklik
        renk_s = _karistir(nt, ton, _ton(col, 0.90), col)
        renk_s = _karistir(nt, _aralik(nt, kir, 0.25, 0.45, 0.14, 0.0), renk_s, _ton(col, 0.78))
        renk_s = _ao_kir(nt, b, renk_s, col, guc=0.38, mesafe=0.03)
        _bag(nt, renk_s, b.inputs["Base Color"])
        _bag(nt, _aralik(nt, kir, 0.25, 0.75, puruz * 0.78, min(1.0, puruz * 1.22)), b.inputs["Roughness"])
        yuk = _islem(nt, 'ADD', kir, _islem(nt, 'MULTIPLY', _gurultu(nt, vr, 240.0, 2.0, 0.5), 0.25))
        _kabartma(nt, b, yuk, 0.22, 0.0016)
        set_in(b, ("Sheen Roughness",), 0.32)
        set_in(b, ("Coat Roughness", "Clearcoat Roughness"), 0.30)
    return _mat(('naylon', renk, puruz), "Ks_naylon", renk, puruz, kur, yansima=0.5, sheen=0.45, kaplama=0.12)


def kagit(renk='#F2EDE0', puruz=0.85):
    def kur(nt, b, col):
        v = _koord(nt, (1.0, 1.0, 1.0))
        renk_s = _karistir(nt, _aralik(nt, _gurultu(nt, v, 30.0, 3.0, 0.5), 0.3, 0.7, 0.0, 1.0), _ton(col, 0.90), col)
        _bag(nt, renk_s, b.inputs["Base Color"])
        _kabartma(nt, b, _gurultu(nt, v, 900.0, 2.0, 0.6), 0.04, 0.0005)
    return _mat(('kagit', renk, puruz), "Ks_kagit", renk, puruz, kur, yansima=0.3)


def yazili_kagit(renk='#F4EFE3', murekkep='#3A3C46', satir=110.0, eksen='Z', kenar=0.12, baslik=None):
    """Basili / yazili kagit: yerel 'eksen' boyunca dizili satirlar (satir = metrede satir sayisi), kelimelere bolunmus (gurultu),
    sol ve sag bosluk (kenar: yerel x'te yari genisligin orani kadar bosluk; nesnenin x boyu ~ 0.1-0.2 m varsayilir).
    baslik: (renk) ustte kalin bir serit / logo rengi."""
    def kur(nt, b, col):
        tc = _d(nt, "ShaderNodeTexCoord")
        ay = _d(nt, "ShaderNodeSeparateXYZ")
        _bag(nt, tc.outputs["Object"], ay.inputs[0])
        a = ay.outputs['Z' if eksen == 'Z' else 'Y']
        x = ay.outputs['X']
        sat = _islem(nt, 'FRACT', _islem(nt, 'MULTIPLY', a, satir))
        cizgi = _islem(nt, 'MULTIPLY', _islem(nt, 'GREATER_THAN', sat, 0.30), _islem(nt, 'LESS_THAN', sat, 0.62))
        # kelimeler: satir numarasina gore kayan 1B gurultu
        sn = _islem(nt, 'FLOOR', _islem(nt, 'MULTIPLY', a, satir))
        bir = _d(nt, "ShaderNodeCombineXYZ")
        _bag(nt, _islem(nt, 'MULTIPLY', x, 95.0), bir.inputs[0])
        _bag(nt, _islem(nt, 'MULTIPLY', sn, 7.31), bir.inputs[1])
        kel = _gurultu(nt, bir.outputs[0], 1.0, 1.0, 0.5)
        uzun = _gurultu(nt, _islem(nt, 'MULTIPLY', sn, 3.7), 1.0, 0.0, 0.5)                    # satir uzunlugu
        cizgi = _islem(nt, 'MULTIPLY', cizgi, _islem(nt, 'GREATER_THAN', kel, 0.40))
        cizgi = _islem(nt, 'MULTIPLY', cizgi, _islem(nt, 'LESS_THAN', x, _aralik(nt, uzun, 0.3, 0.7, 0.0, 0.07)))
        cizgi = _islem(nt, 'MULTIPLY', cizgi, _islem(nt, 'GREATER_THAN', x, -0.07 * (1.0 - kenar) / 0.88))
        v = _koord(nt, (1.0, 1.0, 1.0))
        zemin = _karistir(nt, _aralik(nt, _gurultu(nt, v, 30.0, 3.0, 0.5), 0.3, 0.7, 0.0, 1.0), _ton(col, 0.90), col)
        _bag(nt, _karistir(nt, _islem(nt, 'MULTIPLY', cizgi, 0.85), zemin, hx(murekkep)), b.inputs["Base Color"])
        _kabartma(nt, b, _gurultu(nt, v, 900.0, 2.0, 0.6), 0.04, 0.0005)
    return _mat(('yazili', renk, murekkep, satir, eksen, kenar, baslik), "Ks_yazili_kagit", renk, 0.85, kur, yansima=0.3)


def mantar():
    """Mantar pano: acik / koyu taneler (iki olcekte Voronoi), mat ve gozenekli, eski igne delikleri."""
    def kur(nt, b, col):
        v = _koord(nt, (1.0, 1.0, 1.0), rastgele=False)
        vr = _d(nt, "ShaderNodeTexVoronoi", {"Scale": 260.0, "Randomness": 1.0})
        _bag(nt, v, vr.inputs["Vector"])
        tane = vr.outputs["Distance"]
        vr2 = _d(nt, "ShaderNodeTexVoronoi", {"Scale": 90.0, "Randomness": 1.0})
        _bag(nt, v, vr2.inputs["Vector"])
        ton = _aralik(nt, _gurultu(nt, v, 90.0, 3.0, 0.6), 0.3, 0.7, 0.0, 1.0)
        renk_s = _karistir(nt, ton, _ton(col, 0.70), _ton(col, 1.15))
        renk_s = _karistir(nt, _aralik(nt, vr2.outputs["Distance"], 0.0, 0.5, 0.35, 0.0), renk_s, _ton(col, 1.35))
        renk_s = _karistir(nt, _aralik(nt, tane, 0.0, 0.45, 0.5, 0.0), renk_s, _ton(col, 0.45))
        delik = _aralik(nt, _gurultu(nt, v, 55.0, 0.0, 0.5), 0.80, 0.83, 0.0, 0.8)
        renk_s = _karistir(nt, delik, renk_s, _ton(col, 0.2))
        _bag(nt, renk_s, b.inputs["Base Color"])
        _kabartma(nt, b, _islem(nt, 'SUBTRACT', tane, _islem(nt, 'MULTIPLY', delik, 2.0)), 0.35, 0.001)
    return _mat(('mantar',), "Ks_mantar", '#B98A55', 0.92, kur, yansima=0.2)


def karton(renk='#B48A58'):
    """Oluklu mukavva koli: kraft tonu, ince oluk cizgileri, lekeler, asinmis (acik) kenarlar, nem izi."""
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
        _bag(nt, renk_s, b.inputs["Base Color"])
        w = _d(nt, "ShaderNodeTexWave", {"Scale": 160.0, "Distortion": 0.4}, wave_type='BANDS', bands_direction='Z')
        _bag(nt, _koord(nt, (1.0, 1.0, 1.0), rastgele=False), w.inputs["Vector"])
        _kabartma(nt, b, _islem(nt, 'ADD', _islem(nt, 'MULTIPLY', w.outputs["Fac"], 0.5), _islem(nt, 'MULTIPLY', _gurultu(nt, v, 14.0, 3.0, 0.6), 2.0)), 0.10, 0.0012)
    return _mat(('karton', renk), "Ks_karton", renk, 0.86, kur, yansima=0.25)


def harita_kagidi():
    """Sehir haritasi (duvarda asili, yerel x-z duzleminde): semtler (Voronoi hucreleri, soluk renk tonlari), yapi adalari (Brick),
    ana caddeler (sari) ve bulvarlar, parklar, kivrilan nehir ve kiyi cizgisi, beyaz kenar boslugu, katlama izleri."""
    def kur(nt, b, col):
        v0 = _koord(nt, (1.0, 1.0, 1.0), don=(math.pi / 2, 0.0, 0.0), rastgele=False)
        ns = _d(nt, "ShaderNodeTexNoise", {"Scale": 4.0, "Detail": 2.0})
        _bag(nt, v0, ns.inputs["Vector"])
        kay = _d(nt, "ShaderNodeVectorMath", operation='SCALE')
        _bag(nt, ns.outputs["Color"], kay.inputs[0])
        try:
            kay.inputs["Scale"].default_value = 0.06
        except Exception:
            kay.inputs[3].default_value = 0.06
        v = _d(nt, "ShaderNodeVectorMath", operation='ADD')
        _bag(nt, v0, v.inputs[0])
        _bag(nt, kay.outputs[0], v.inputs[1])
        v = v.outputs[0]
        ada = _d(nt, "ShaderNodeTexBrick", {"Color1": (*hx('#E9E0CC'), 1), "Color2": (*hx('#DDD2BA'), 1), "Mortar": (*hx('#FBF8EF'), 1),
                                            "Scale": 30.0, "Mortar Size": 0.05, "Mortar Smooth": 0.1, "Bias": 0.0,
                                            "Brick Width": 0.8, "Row Height": 0.55})
        _bag(nt, v, ada.inputs["Vector"])
        renk_s = ada.outputs["Color"]
        # semtler: buyuk Voronoi hucreleri, her biri soluk ayri ton (oyunun bolgeleri)
        sm = _d(nt, "ShaderNodeTexVoronoi", {"Scale": 5.5, "Randomness": 0.9})
        _bag(nt, v, sm.inputs["Vector"])
        hs = _d(nt, "ShaderNodeHueSaturation", {"Saturation": 0.55, "Value": 1.0, "Fac": 1.0, "Color": (0.95, 0.72, 0.62, 1.0)})
        ay = _d(nt, "ShaderNodeSeparateXYZ")
        _bag(nt, sm.outputs["Color"], ay.inputs[0])
        _bag(nt, ay.outputs[0], hs.inputs["Hue"])
        renk_s = _karistir(nt, 0.30, renk_s, hs.outputs["Color"], 'MULTIPLY')
        sinir = _kenar_cizgi(nt, v, 5.5, 0.012, 0.9)
        renk_s = _karistir(nt, _islem(nt, 'MULTIPLY', sinir, 0.45), renk_s, hx('#B56A5A'))
        park = _aralik(nt, _gurultu(nt, v0, 7.0, 2.0, 0.5), 0.63, 0.66, 0.0, 0.85)
        renk_s = _karistir(nt, park, renk_s, hx('#B4D29A'))
        cadde = _d(nt, "ShaderNodeTexBrick", {"Scale": 7.0, "Mortar Size": 0.035, "Mortar Smooth": 0.05, "Bias": 0.0,
                                              "Brick Width": 0.9, "Row Height": 0.7})
        _bag(nt, v, cadde.inputs["Vector"])
        renk_s = _karistir(nt, cadde.outputs["Fac"], renk_s, hx('#F2CB62'))
        n2 = _gurultu(nt, v0, 2.2, 1.0, 0.4)
        uz = _islem(nt, 'ABSOLUTE', _islem(nt, 'SUBTRACT', n2, 0.5))
        renk_s = _karistir(nt, _islem(nt, 'LESS_THAN', uz, 0.027), renk_s, hx('#6E9CC4'))
        renk_s = _karistir(nt, _islem(nt, 'LESS_THAN', uz, 0.021), renk_s, hx('#9CC4E4'))
        # kenar boslugu ve cerceve cizgisi (nesne yerel koordinati: harita ~0.68 x 0.58)
        tc = _d(nt, "ShaderNodeTexCoord")
        sp = _d(nt, "ShaderNodeSeparateXYZ")
        _bag(nt, tc.outputs["Object"], sp.inputs[0])
        ax = _islem(nt, 'ABSOLUTE', sp.outputs["X"])
        az = _islem(nt, 'ABSOLUTE', sp.outputs["Z"])
        dis = _islem(nt, 'MAXIMUM', _islem(nt, 'GREATER_THAN', ax, 0.318), _islem(nt, 'GREATER_THAN', az, 0.268))
        cer = _islem(nt, 'MAXIMUM', _islem(nt, 'GREATER_THAN', ax, 0.314), _islem(nt, 'GREATER_THAN', az, 0.264))
        renk_s = _karistir(nt, cer, renk_s, hx('#4A4E58'))
        renk_s = _karistir(nt, dis, renk_s, hx('#F6F2E6'))
        # katlama izleri: 3 x 2 (asinmis acik cizgi)
        kx = _islem(nt, 'ABSOLUTE', _islem(nt, 'SUBTRACT', _islem(nt, 'FRACT', _islem(nt, 'MULTIPLY', sp.outputs["X"], 1.0 / 0.2267)), 0.5))
        kz = _islem(nt, 'ABSOLUTE', sp.outputs["Z"])
        kat = _islem(nt, 'MAXIMUM', _islem(nt, 'LESS_THAN', kx, 0.012), _islem(nt, 'LESS_THAN', kz, 0.003))
        renk_s = _karistir(nt, _islem(nt, 'MULTIPLY', kat, 0.5), renk_s, hx('#FBF8F0'))
        eski = _aralik(nt, _gurultu(nt, v0, 3.0, 4.0, 0.6), 0.3, 0.75, 0.0, 0.22)
        renk_s = _karistir(nt, eski, renk_s, hx('#C9B48A'))
        _bag(nt, renk_s, b.inputs["Base Color"])
        _kabartma(nt, b, _islem(nt, 'MULTIPLY', kat, -1.0), 0.3, 0.001)
    return _mat(('harita',), "Ks_harita", '#E6DCC6', 0.78, kur, yansima=0.3)


def _yansitici_kur(nt, b, col):
    """Yansitici serit: petek desenli mikro prizma (Voronoi kabartma), parlak - mat hucreler."""
    v = _koord(nt, (1.0, 1.0, 1.0), rastgele=False)
    vr = _d(nt, "ShaderNodeTexVoronoi", {"Scale": 420.0, "Randomness": 0.15})
    _bag(nt, v, vr.inputs["Vector"])
    _bag(nt, _karistir(nt, _aralik(nt, vr.outputs["Distance"], 0.0, 0.5, 0.0, 1.0), _ton(col, 1.1), _ton(col, 0.7)), b.inputs["Base Color"])
    _bag(nt, _aralik(nt, vr.outputs["Distance"], 0.0, 0.5, 0.25, 0.6), b.inputs["Roughness"])
    _kabartma(nt, b, vr.outputs["Distance"], 0.4, 0.0006)


def _deri_kur(nt, b, col):
    """Deri (sele): hucreli tane kabartmasi, ton farki, oturma yerinde parlamis, kenarlarda asinmis (acik)."""
    v = _koord(nt, (1.0, 1.0, 1.0))
    vr = _d(nt, "ShaderNodeTexVoronoi", {"Scale": 520.0, "Randomness": 1.0})
    _bag(nt, v, vr.inputs["Vector"])
    ton = _aralik(nt, _gurultu(nt, v, 18.0, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0)
    renk_s = _karistir(nt, ton, _ton(col, 0.72), _ton(col, 1.2))
    geo = _d(nt, "ShaderNodeNewGeometry")
    renk_s = _karistir(nt, _aralik(nt, geo.outputs["Pointiness"], 0.52, 0.62, 0.0, 0.6), renk_s, _ton(col, 1.9))
    _bag(nt, renk_s, b.inputs["Base Color"])
    _bag(nt, _aralik(nt, ton, 0.0, 1.0, 0.30, 0.55), b.inputs["Roughness"])
    _kabartma(nt, b, vr.outputs["Distance"], 0.25, 0.0006)


def emaye(renk='#2E4A40', ic=False):
    """Emaye abajur: cam gibi parlak sir, kenarlarda dokulmus (koyu) emaye ve pas benekleri; ic = True ise beyaz ic yuz."""
    def kur(nt, b, col):
        v = _koord(nt, (1.0, 1.0, 1.0))
        geo = _d(nt, "ShaderNodeNewGeometry")
        kenar = _islem(nt, 'MULTIPLY', _aralik(nt, geo.outputs["Pointiness"], 0.53, 0.62, 0.0, 1.0), _aralik(nt, _gurultu(nt, v, 60.0, 3.0, 0.6), 0.4, 0.6, 0.0, 1.0))
        benek = _aralik(nt, _gurultu(nt, v, 45.0, 3.0, 0.6), 0.74, 0.78, 0.0, 0.8)
        m = _islem(nt, 'MAXIMUM', kenar, benek)
        _bag(nt, _karistir(nt, m, _karistir(nt, _aralik(nt, _gurultu(nt, v, 6.0, 3.0, 0.5), 0.3, 0.7, 0.0, 1.0), _ton(col, 0.88), _ton(col, 1.08)), (0.05, 0.03, 0.02)),
             b.inputs["Base Color"])
        _bag(nt, _aralik(nt, m, 0.0, 1.0, 0.14, 0.7), b.inputs["Roughness"])
    return _mat(('emaye', renk, ic), "Ks_emaye", renk, 0.14, kur, kaplama=0.0 if ic else 0.8)


def cam(renk='#FFFFFF', puruz=0.02):
    """Saydam cam (saat cami, ampul): gecirgen; eski surumde gecirgenlik girdisi yoksa parlak kaplama olarak kalir."""
    k = ('camsi', renk, puruz)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Ks_camsi", renk)
    b.inputs["Roughness"].default_value = puruz
    set_in(b, ("Transmission Weight", "Transmission"), 1.0)
    set_in(b, ("IOR",), 1.45)
    _MATS[k] = m
    return m


def hacim_mat(yogunluk):
    """Havadaki toz: homojen hacim sacilmasi (gunes huzmesi gorunur). Yuzey yok."""
    m = bpy.data.materials.new("Ks_toz")
    try:
        m.use_nodes = True
    except Exception:
        pass
    _MADE['materials'].append(m)
    nt = m.node_tree
    cik = None
    for n in nt.nodes:
        if n.bl_idname == "ShaderNodeOutputMaterial":
            cik = n
    if cik is None:
        cik = nt.nodes.get("Material Output") or nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.get("Principled BSDF")
    if b is not None:
        nt.nodes.remove(b)
    vs = _d(nt, "ShaderNodeVolumeScatter", {"Color": (1.0, 0.97, 0.92, 1.0), "Density": yogunluk, "Anisotropy": 0.45})
    _bag(nt, vs.outputs[0], cik.inputs["Volume"])
    try:
        m.cycles.homogeneous_volume = True
    except Exception:
        pass
    return m


def boyanir(tur):
    """Sirket rengine boyanacak parca: NOTR acik gri (Unity katmani renkle carpar; kir / asinma yalniz koyulastirir, renk katmaz).
    tur: 'kumas' (mont: softshell) | 'branda' (kaplamali dokuma, dibi kirli) | 'naylon' (canta: mat naylon, ince orgu, dibi
    tozlu) | 'parlak' (bisiklet boyasi) |
    'tabela' (boyali sac levha) | 'mat' (arma, bant)."""
    gri = (0.62, 0.62, 0.62)
    if tur == 'kumas':
        return kumas(gri, 0.74, 460.0, 0.0, 0.35, 0.0)
    if tur == 'branda':
        return kumas(gri, 0.60, 300.0, 0.0, 0.7, 0.75)
    if tur == 'naylon':
        return kumas(gri, 0.66, 560.0, 0.0, 0.45, 0.6)
    if tur == 'parlak':
        def kur(nt, b, col):
            v = _koord(nt, (1.0, 1.0, 1.0))
            toz = _aralik(nt, _gurultu(nt, v, 16.0, 5.0, 0.65), 0.52, 0.80, 0.0, 0.5)
            geo = _d(nt, "ShaderNodeNewGeometry")
            oyuk = _aralik(nt, geo.outputs["Pointiness"], 0.42, 0.49, 0.5, 0.0)
            cizik = _aralik(nt, _gurultu(nt, _koord(nt, (3.0, 220.0, 220.0)), 1.0, 2.0, 0.5), 0.71, 0.74, 0.0, 0.5)
            k = _islem(nt, 'MAXIMUM', _islem(nt, 'MULTIPLY', toz, 0.5), oyuk)
            _bag(nt, _karistir(nt, _islem(nt, 'MAXIMUM', k, _islem(nt, 'MULTIPLY', cizik, 0.5)), col, _ton(col, 0.45)), b.inputs["Base Color"])
            _bag(nt, _islem(nt, 'ADD', _aralik(nt, toz, 0.0, 0.5, 0.20, 0.55), _islem(nt, 'MULTIPLY', cizik, 0.3)), b.inputs["Roughness"])
            _kabartma(nt, b, _gurultu(nt, v, 90.0, 2.0, 0.5), 0.025, 0.0005)
        return _mat(('boya', 'parlak'), "Ks_boya_parlak", gri, 0.24, kur, kaplama=0.7)
    if tur == 'tabela':
        def kur(nt, b, col):
            v = _koord(nt, (1.0, 1.0, 1.0), rastgele=False)
            ton = _aralik(nt, _gurultu(nt, v, 2.5, 5.0, 0.6), 0.3, 0.7, 0.0, 1.0)
            renk_s = _karistir(nt, ton, _ton(col, 0.94), _ton(col, 1.03))
            # percinlerden ve ust kenardan asagi akan hafif kir izleri (dikeyde uzamis gurultu), kenarlarda toz
            ak = _aralik(nt, _gurultu(nt, _koord(nt, (26.0, 26.0, 1.2), rastgele=False), 1.0, 3.0, 0.6), 0.60, 0.80, 0.0, 0.16)
            renk_s = _karistir(nt, ak, renk_s, _ton(col, 0.62))
            geo = _d(nt, "ShaderNodeNewGeometry")
            oyuk = _aralik(nt, geo.outputs["Pointiness"], 0.42, 0.49, 0.55, 0.0)
            renk_s = _karistir(nt, oyuk, renk_s, _ton(col, 0.5))
            dok = _islem(nt, 'MULTIPLY', _aralik(nt, geo.outputs["Pointiness"], 0.54, 0.62, 0.0, 1.0), _aralik(nt, _gurultu(nt, v, 70.0, 3.0, 0.6), 0.45, 0.6, 0.0, 1.0))
            renk_s = _karistir(nt, _islem(nt, 'MULTIPLY', dok, 0.7), renk_s, _ton(col, 0.38))            # kenarda dokulmus boya
            _bag(nt, renk_s, b.inputs["Base Color"])
            _bag(nt, _aralik(nt, ton, 0.0, 1.0, 0.36, 0.5), b.inputs["Roughness"])
            _kabartma(nt, b, _islem(nt, 'ADD', _gurultu(nt, v, 1.6, 2.0, 0.5), _islem(nt, 'MULTIPLY', _gurultu(nt, v, 240.0, 2.0, 0.5), 0.04)), 0.10, 0.004)   # sac dalgasi + boya dokusu
        return _mat(('boya', 'tabela'), "Ks_boya_tabela", gri, 0.42, kur, yansima=0.45, kaplama=0.15)
    if tur == 'kask':
        # u358: kalip ici (in-mould) kask kabugu: mat (puruz ~0,55), cok az vernik, ince kalip kumlamasi; oyuklarda hafif kir
        def kur(nt, b, col):
            v = _koord(nt, (1.0, 1.0, 1.0))
            g = _gurultu(nt, v, 55.0, 3.0, 0.5)
            renk_s = _karistir(nt, _aralik(nt, g, 0.3, 0.7, 0.0, 1.0), _ton(col, 0.95), _ton(col, 1.03))
            geo = _d(nt, "ShaderNodeNewGeometry")
            renk_s = _karistir(nt, _aralik(nt, geo.outputs["Pointiness"], 0.42, 0.49, 0.35, 0.0), renk_s, _ton(col, 0.55))
            _bag(nt, renk_s, b.inputs["Base Color"])
            _bag(nt, _aralik(nt, g, 0.0, 1.0, 0.50, 0.60), b.inputs["Roughness"])
            _kabartma(nt, b, _gurultu(nt, v, 520.0, 1.0, 0.5), 0.02, 0.0003)
        return _mat(('boya', 'kask'), "Ks_boya_kask", gri, 0.55, kur, yansima=0.45, kaplama=0.12)

    def kur(nt, b, col):
        v = _koord(nt, (30.0, 2.0, 2.0), rastgele=False)
        f = _gurultu(nt, v, 3.0, 3.0, 0.6)
        _bag(nt, _karistir(nt, _aralik(nt, f, 0.3, 0.7, 0.0, 1.0), _ton(col, 0.93), _ton(col, 1.04)), b.inputs["Base Color"])
        _kabartma(nt, b, f, 0.08, 0.001)
    return _mat(('boya', 'mat'), "Ks_boya_mat", gri, 0.55, kur, yansima=0.4)


def isikli(renk, guc):
    return M(renk, 0.3, 0.0, guc)


def duz(renk, puruz=0.6):
    return M(renk, puruz, 0.0)


# ------------------------------------------------------------------ geometri yardimcilari
def _keskin(ob, aci=50.0):
    """Yumusak golgelemede keskin kenarlar (pahsiz kutu / silindir yuzeyleri arasinda kirli gecis olmasin). Blender surumune gore."""
    me = ob.data
    try:
        me.set_sharp_from_angle(angle=math.radians(aci))          # 4.1+
        return
    except Exception:
        pass
    try:
        me.use_auto_smooth = True                                 # 4.0 ve oncesi
        me.auto_smooth_angle = math.radians(aci)
    except Exception:
        pass


_finish_hud = finish


def finish(bm, name, mat, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.05, seg=4, sub=0, wn=True, angle=35.0):
    """hud_simgeler.finish + pahsiz (bevel = 0) parcalarda keskin kenar. box / cyl / prism... bu adi cagirir (ayni kapsam)."""
    ob = _finish_hud(bm, name, mat, loc, rot, bevel, seg, sub, wn, angle)
    if bevel <= 0 and sub == 0:
        _keskin(ob)
    return ob


def kutu(x0, x1, y0, y1, z0, z1, mat, bevel=0.004, seg=2):
    return box((x1 - x0, y1 - y0, z1 - z0), mat, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), bevel=bevel, seg=seg)


def boru(p0, p1, r, mat, bevel=0.0, segs=20, r2=None):
    a, b = Vector(p0), Vector(p1)
    d = b - a
    rot = d.to_track_quat('Z', 'Y').to_euler()
    return cyl(r, d.length, mat, tuple((a + b) / 2), rot=tuple(rot), bevel=bevel, segs=segs, r2=r2)


def ara(p0, p1, t):
    return tuple(p0[i] + (p1[i] - p0[i]) * t for i in range(3))


def yuvarlak_dikdortgen(w, h, r, n=8):
    """XZ duzleminde w x h, kose yaricapi r olan dikdortgen."""
    r = min(r, w / 2 - 1e-4, h / 2 - 1e-4)
    pts = []
    for cx, cz, a0 in ((w / 2 - r, h / 2 - r, 0.0), (-w / 2 + r, h / 2 - r, 90.0), (-w / 2 + r, -h / 2 + r, 180.0), (w / 2 - r, -h / 2 + r, 270.0)):
        for i in range(n + 1):
            a = math.radians(a0 + 90.0 * i / n)
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return pts


def serit_yay(R, w, t, a0, a1, mat, loc, n=28, bevel=0.0015):
    """XZ duzleminde yay bicimli serit (camurluk): yaricap R, genislik w (y), kalinlik t; acilar derece (+x'ten z'ye dogru)."""
    bm = bmesh.new()
    kes = []
    ro, ri = R + t / 2, R - t / 2
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        c, s = math.cos(a), math.sin(a)
        kes.append([bm.verts.new((ro * c, -w / 2, ro * s)), bm.verts.new((ro * c, w / 2, ro * s)),
                    bm.verts.new((ri * c, w / 2, ri * s)), bm.verts.new((ri * c, -w / 2, ri * s))])
    for k0, k1 in zip(kes, kes[1:]):
        for j in range(4):
            j2 = (j + 1) % 4
            bm.faces.new((k0[j], k0[j2], k1[j2], k1[j]))
    bm.faces.new(kes[0][::-1])
    bm.faces.new(kes[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return finish(bm, "Yay", mat, loc, (0, 0, 0), bevel, 2)


def kok_ac(ad, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Bundan sonra cizilenler bu bos nesnenin cocugu (yerel koordinat). kok_kapat ile biter."""
    global ROOT
    o = bpy.data.objects.new(ad, None)
    SC.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    EKSTRA.append(o)
    ROOT = o
    return o


def kok_kapat():
    global ROOT
    ROOT = None


def isik(tip, ad, loc, hedef, guc, renk=(1.0, 1.0, 1.0), **oz):
    ld = bpy.data.lights.new(ad, tip)
    ld.energy = guc
    ld.color = renk
    for k, v in oz.items():
        try:
            setattr(ld, k, v)
        except Exception as e:
            log("isik ozelligi yok:", ad, k, e)
    lo = bpy.data.objects.new(ad, ld)
    SC.collection.objects.link(lo)
    lo.location = loc
    if hedef is not None:
        look_at(lo, hedef)
    _MADE['lights'].append(ld)
    ISIKLAR.append(lo)
    return lo


# ------------------------------------------------------------------ organik ag yardimcilari (kumas, kayis, kablo)
# Kumas kivrimlari gercek geometri (kabartma degil): golgeleri boyanabilir katmanda da gorunur. Simulasyon yok; kivrimlar
# asagidaki gurultu ve dalga fonksiyonlariyla kose noktalarina yazilir (her calismada ayni sonuc, Blender surumunden bagimsiz).
def _hash3(i, j, k, tohum=0):
    n = (i * 374761393 + j * 668265263 + k * 2147483647 + tohum * 1274126177) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def gurultu3(x, y, z, tohum=0):
    """Yumusak deger gurultusu, 0-1."""
    xi, yi, zi = math.floor(x), math.floor(y), math.floor(z)
    xf, yf, zf = x - xi, y - yi, z - zi
    u, v, w = xf * xf * (3 - 2 * xf), yf * yf * (3 - 2 * yf), zf * zf * (3 - 2 * zf)
    xi, yi, zi = int(xi), int(yi), int(zi)

    def h(a, b, c):
        return _hash3(xi + a, yi + b, zi + c, tohum)
    x00 = h(0, 0, 0) + (h(1, 0, 0) - h(0, 0, 0)) * u
    x10 = h(0, 1, 0) + (h(1, 1, 0) - h(0, 1, 0)) * u
    x01 = h(0, 0, 1) + (h(1, 0, 1) - h(0, 0, 1)) * u
    x11 = h(0, 1, 1) + (h(1, 1, 1) - h(0, 1, 1)) * u
    return (x00 + (x10 - x00) * v) + ((x01 + (x11 - x01) * v) - (x00 + (x10 - x00) * v)) * w


def fbm(x, y, z, oktav=3, tohum=0):
    """Katmanli gurultu, yaklasik -1 .. 1."""
    t, a, f, top = 0.0, 1.0, 1.0, 0.0
    for o in range(oktav):
        t += a * (gurultu3(x * f, y * f, z * f, tohum + o * 17) * 2.0 - 1.0)
        top += a
        a *= 0.5
        f *= 2.03
    return t / top


def yumusak(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))) if b != a else (1.0 if x >= a else 0.0)
    return t * t * (3 - 2 * t)


def ag(fn, nu, nv, mat, kapali_u=False, ad="Ag", sub=0, bevel=0.0, kalinlik=0.0, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Izgara ag: fn(i / nu, j / nv) -> (x, y, z). kapali_u: u yonunde halka (son sutun ilkine baglanir). kalinlik > 0 ise
    Solidify (tek yuzeyli kumas / kagit kenardan bakinca ince gorunmesin). sub: Subdivision seviyesi (puruzsuz kivrim)."""
    bm = bmesh.new()
    sut = nu if kapali_u else nu + 1
    g = [[bm.verts.new(fn(i / float(nu), j / float(nv))) for i in range(sut)] for j in range(nv + 1)]
    for j in range(nv):
        for i in range(nu):
            i2 = (i + 1) % sut if kapali_u else i + 1
            bm.faces.new((g[j][i], g[j][i2], g[j + 1][i2], g[j + 1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ob = _finish_hud(bm, ad, mat, loc, rot, bevel, 2, sub, False)
    if kalinlik > 0:
        try:
            s = ob.modifiers.new("Kalinlik", 'SOLIDIFY')
            s.thickness = kalinlik
            s.offset = -1.0
        except Exception as e:
            log("solidify yok:", e)
    return ob


def _cerceveler(pts, kapali=False):
    """Yol boyunca donmeyen (paralel tasinan) kesit eksenleri: [(p, n, b)]."""
    P = [Vector(p) for p in pts]
    n = len(P)
    T = []
    for i in range(n):
        a = P[(i - 1) % n] if (kapali or i > 0) else P[i]
        b = P[(i + 1) % n] if (kapali or i < n - 1) else P[i]
        d = b - a
        T.append(d.normalized() if d.length > 1e-9 else Vector((0, 0, 1)))
    ref = Vector((0, 0, 1)) if abs(T[0].z) < 0.9 else Vector((1, 0, 0))
    nrm = T[0].cross(ref).normalized()
    out = []
    for i in range(n):
        t = T[i]
        nrm = nrm - t * nrm.dot(t)
        nrm = nrm.normalized() if nrm.length > 1e-9 else t.cross(Vector((1, 0, 0))).normalized()
        out.append((P[i], nrm, t.cross(nrm).normalized()))
    return out


def yol_boru(pts, r, mat, segs=8, kapali=False, r_fn=None, ad="YolBoru", yassi=1.0):
    """Yol boyunca tek parca boru (kablo, dikis, tutamak, cubuk). r_fn(t 0-1) -> yaricap carpani; yassi: kesit orani (b / n)."""
    fr = _cerceveler(pts, kapali)
    m = len(fr)
    bm = bmesh.new()
    halkalar = []
    for i, (p, nrm, bn) in enumerate(fr):
        rr = r * (r_fn(i / float(max(1, m - 1))) if r_fn else 1.0)
        hal = []
        for k in range(segs):
            a = 2 * math.pi * k / segs
            q = p + nrm * (rr * math.cos(a)) + bn * (rr * yassi * math.sin(a))
            hal.append(bm.verts.new((q.x, q.y, q.z)))
        halkalar.append(hal)
    for i in range(m if kapali else m - 1):
        h0, h1 = halkalar[i], halkalar[(i + 1) % m]
        for k in range(segs):
            k2 = (k + 1) % segs
            bm.faces.new((h0[k], h0[k2], h1[k2], h1[k]))
    if not kapali:
        bm.faces.new(halkalar[0][::-1])
        bm.faces.new(halkalar[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ob = _finish_hud(bm, ad, mat, (0, 0, 0), (0, 0, 0), 0.0, 2, 0, False)
    _keskin(ob, 60.0)
    return ob


def yol_serit(pts, yukari, w, t, mat, ad="Serit"):
    """Yol boyunca yassi kayis (dokuma kolon): genislik w (yukari x teget yonunde), kalinlik t (yukari yonunde)."""
    P = [Vector(p) for p in pts]
    n = len(P)
    bm = bmesh.new()
    kes = []
    for i in range(n):
        a, b = P[max(0, i - 1)], P[min(n - 1, i + 1)]
        tg = (b - a).normalized()
        up = Vector(yukari(i / float(n - 1)) if callable(yukari) else yukari)
        up = (up - tg * up.dot(tg)).normalized()
        yan = tg.cross(up).normalized()
        p = P[i]
        kes.append([bm.verts.new(tuple(p + yan * (w / 2) + up * (t / 2))), bm.verts.new(tuple(p - yan * (w / 2) + up * (t / 2))),
                    bm.verts.new(tuple(p - yan * (w / 2) - up * (t / 2))), bm.verts.new(tuple(p + yan * (w / 2) - up * (t / 2)))])
    for k0, k1 in zip(kes, kes[1:]):
        for j in range(4):
            j2 = (j + 1) % 4
            bm.faces.new((k0[j], k0[j2], k1[j2], k1[j]))
    bm.faces.new(kes[0][::-1])
    bm.faces.new(kes[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ob = _finish_hud(bm, ad, mat, (0, 0, 0), (0, 0, 0), 0.0, 2, 0, False)
    _keskin(ob, 50.0)
    return ob


def egri(noktalar, n=24):
    """Kontrol noktalarindan gecen yumusak yol (Catmull-Rom), n * (nokta - 1) + 1 ornek."""
    P = [Vector(p) for p in noktalar]
    out = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for k in range(n):
            t = k / float(n)
            t2, t3 = t * t, t * t * t
            q = (p1 * 2.0 + (p2 - p0) * t + (p0 * 2.0 - p1 * 5.0 + p2 * 4.0 - p3) * t2 + (p1 * 3.0 - p0 - p2 * 3.0 + p3) * t3) * 0.5
            out.append((q.x, q.y, q.z))
    out.append(tuple(P[-1]))
    return out


# ------------------------------------------------------------------ oda
def _matris3(rot):
    """Euler XYZ (3'lu) ya da 3x3 satir listesi -> 3x3."""
    if len(rot) == 3 and isinstance(rot[0], (list, tuple)):
        return [list(r) for r in rot]
    return _rot_matris(rot)


def kutular(liste, mat, ad="Kutular", bevel=0.0, seg=2, aci=35.0):
    """Cok sayida kucuk kutu TEK nesnede (klavye tuslari, saat cizgileri, fermuar disleri, dikis noktalari): nesne sayisi ve
    sahne kurma suresi duser. liste: [(merkez, (en, derinlik, boy), rot)]; rot Euler XYZ ya da 3x3 eksen matrisi (satirlar)."""
    bm = bmesh.new()
    for merkez, boyut, rot in liste:
        R = _matris3(rot)
        g = bmesh.ops.create_cube(bm, size=1.0)
        for v in g['verts']:
            c = (v.co.x * boyut[0], v.co.y * boyut[1], v.co.z * boyut[2])
            v.co = Vector(tuple(merkez[i] + R[i][0] * c[0] + R[i][1] * c[1] + R[i][2] * c[2] for i in range(3)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return finish(bm, ad, mat, (0, 0, 0), (0, 0, 0), bevel, seg, angle=aci)


def disk_ag(fn, n_cevre, n_ic, mat, ad="Disk", sub=0, kalinlik=0.0):
    """Merkezli kapali yama: fn(a 0-1 cevre boyunca, t 0-1 merkezden kenara) -> (x, y, z). Merkez tek kose (ucgen yelpaze),
    disarisi halkalar (arma, etiket: kenari yuvarlak koseli dikdortgen ya da daire, yuzey egrisini izler)."""
    bm = bmesh.new()
    m = bm.verts.new(fn(0.0, 0.0))
    halkalar = [[bm.verts.new(fn(i / float(n_cevre), j / float(n_ic))) for i in range(n_cevre)] for j in range(1, n_ic + 1)]
    for i in range(n_cevre):
        bm.faces.new((m, halkalar[0][i], halkalar[0][(i + 1) % n_cevre]))
    for h0, h1 in zip(halkalar, halkalar[1:]):
        for i in range(n_cevre):
            i2 = (i + 1) % n_cevre
            bm.faces.new((h0[i], h1[i], h1[i2], h0[i2]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ob = _finish_hud(bm, ad, mat, (0, 0, 0), (0, 0, 0), 0.0, 2, sub, False)
    if kalinlik > 0:
        try:
            s = ob.modifiers.new("Kalinlik", 'SOLIDIFY')
            s.thickness = kalinlik
            s.offset = -1.0
        except Exception as e:
            log("solidify yok:", e)
    return ob


def kenar_noktasi(pts, a):
    """Kapali cokgen (pts) cevresinde a (0-1, uzunluk orani) noktasi: yuvarlak dikdortgen kenarini esit aralikla ornekler."""
    L = [math.hypot(pts[(i + 1) % len(pts)][0] - pts[i][0], pts[(i + 1) % len(pts)][1] - pts[i][1]) for i in range(len(pts))]
    s = (a % 1.0) * sum(L)
    for i, l in enumerate(L):
        if s <= l or i == len(L) - 1:
            f = s / l if l > 1e-9 else 0.0
            p, q = pts[i], pts[(i + 1) % len(pts)]
            return (p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f)
        s -= l


def yol_cerceve(pts, yukari):
    """Yol noktalarinda (teget, yan, yukari) birim eksenleri; yukari(i) yaklasik yuzey normali (dik bilesen ayiklanir)."""
    P = [Vector(p) for p in pts]
    n = len(P)
    out = []
    for i in range(n):
        tg = (P[min(n - 1, i + 1)] - P[max(0, i - 1)]).normalized()
        up = Vector(yukari(i))
        up = (up - tg * up.dot(tg)).normalized()
        out.append((P[i], tg, tg.cross(up).normalized(), up))
    return out


def yol_tekrar(pts, yukari, adim, boyut, mat, ad="Tekrar", kayma=0.0, alterne=0.0, bosluk=0.0):
    """Yol boyunca esit aralikli kucuk kutular TEK nesnede: dikis noktalari (bosluk > 0: kesik cizgi), fermuar disleri
    (alterne: sirayla yana kayma). boyut: (teget boyunca, yana, yukari). kayma: yukari yonde yuzeyden uzaklik."""
    fr = yol_cerceve(pts, yukari)
    uz = [0.0]
    for a, b in zip(fr, fr[1:]):
        uz.append(uz[-1] + (b[0] - a[0]).length)
    liste = []
    s, k, j = adim * 0.5, 0, 0
    while s < uz[-1]:
        while j < len(uz) - 2 and uz[j + 1] < s:
            j += 1
        f = (s - uz[j]) / max(1e-9, uz[j + 1] - uz[j])
        p = fr[j][0].lerp(fr[j + 1][0], f)
        tg, yn, up = fr[j][1], fr[j][2], fr[j][3]
        q = p + up * (kayma + boyut[2] * 0.5) + yn * (alterne * (1 if k % 2 else -1))
        R = [[tg[i], yn[i], up[i]] for i in range(3)]
        liste.append((tuple(q), boyut, R))
        s += adim + bosluk
        k += 1
    return kutular(liste, mat, ad) if liste else None


# ------------------------------------------------------------------ ayrintili karton koli (kurulum ve ana menu garaji ORTAK)
# Raflardaki, duvar dibindeki ve (ana menude) kepengin yanindaki butun koliler. Govde hafif sisik / cokuk yuzlu, bir iki kosesi
# ezik; ustte iki kapak (kat yeri: kenarda ince aralik), kapaklarin kesik uclarinda oluk (dalga) kenari; hafif parlak koli bandi
# (on yuzdeki ucu kalkik); kargo etiketi (satirlar, barkod cubuklari, renkli serit); dil gerektirmeyen baski sembolleri (yukari
# oklar, kirilir bardagi); yan yuzde yapistirma payi; dipte ve yer yer kir.
def koli_karton(renk):
    """Oluklu mukavva (karton + dipte kir, surtunme izleri). Dip kiri nesnenin yerel z'sinde: govde agi z 0'dan baslar."""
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
    return _mat(('koli_karton', renk), "Ks_koli_karton", renk, 0.86, kur, yansima=0.25)


def oluk_mat(renk):
    """Mukavvanin kesik kenari: iki kagit arasindaki oluk dalgasi (yerel x boyunca ~5 mm adimli acik / koyu)."""
    def kur(nt, b, col):
        w = _d(nt, "ShaderNodeTexWave", {"Scale": 63.0, "Distortion": 0.0}, wave_type='BANDS', bands_direction='X')
        _bag(nt, _koord(nt, (1.0, 1.0, 1.0), rastgele=False), w.inputs["Vector"])
        _bag(nt, _karistir(nt, _aralik(nt, w.outputs["Fac"], 0.35, 0.65, 0.0, 1.0), _ton(col, 0.38), _ton(col, 1.15)), b.inputs["Base Color"])
    return _mat(('koli_oluk', renk), "Ks_koli_oluk", renk, 0.9, kur, yansima=0.2)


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
    bt = _mat(('koli_bant', bant_renk), "Ks_koli_bant", bant_renk, 0.16, None, kaplama=0.7)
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


def oda_ciz():
    """Garaj: eski beton zemin (derzli, catlakli, yag lekeli), sivali duvarlar (altta yer yer soyulmus yagli boya kusak, asinmis
    supurgelik), sol duvarda acik kapi (gunes buradan girer; ust vasistas citalari duvara golge dusurur), tavan ve arka duvar
    (isik sizmasin, yansima olsun), duvarda elektrik borusu, kelepceleri ve buat; yerde bisiklet pompasi ve iki koli."""
    bt, sv = beton(), siva()
    kutu(-7.0, 6.0, -9.5, 0.3, -0.25, 0.0, bt, bevel=0.0)
    derz = duz('#2E2B28', 0.95)
    for y in (-2.05, -4.6):                                   # derzler (hafif gomuk, kenari kirik)
        kutu(-3.6, 4.2, y - 0.007, y + 0.007, -0.002, 0.0005, derz, bevel=0.0)
    for x in (-0.85, 1.9):
        kutu(x - 0.007, x + 0.007, -9.0, 0.0, -0.002, 0.0005, derz, bevel=0.0)
    # tavan ve duvarlar kapinin disina tasmaz (x < -3.78 acik hava: gunes kapiya engelsiz ulasir)
    kutu(-3.78, 4.4, 0.0, 0.3, 0.0, 3.2, sv, bevel=0.0)                    # arka duvar (yuzu y = 0)
    kutu(-3.78, 4.4, -9.5, 0.3, 3.0, 3.2, siva('#D6D0C4', 0.5), bevel=0.0)  # tavan
    kutu(-3.78, 4.4, -9.5, -9.2, 0.0, 3.2, sv, bevel=0.0)                   # kameranin arkasindaki duvar
    kutu(4.2, 4.4, -9.5, 0.3, 0.0, 3.2, sv, bevel=0.0)                     # sag duvar
    # sol duvar: kapi boslugu y -4.6 .. -0.55, z 0 .. 2.35 (koseden 55 cm: kadrajin sol kenarinda duvar gorunur, kapi degil)
    kutu(-3.78, -3.6, -0.55, 0.3, 0.0, 3.2, sv, bevel=0.0)
    kutu(-3.78, -3.6, -9.5, -4.6, 0.0, 3.2, sv, bevel=0.0)
    kutu(-3.78, -3.6, -4.6, -0.55, 2.35, 3.2, sv, bevel=0.0)
    # kapi kasasi ve ust vasistas citalari (resimde gorunmez; duvara ve monta cita golgesi dusurur)
    kasa = ahsap('#3A3D40', '#5A5E62', 0.6, 'Y', 8.0, 0.0, 0.3)
    kutu(-3.74, -3.64, -4.6, -0.55, 1.95, 2.0, kasa, bevel=0.004)
    for y in (-3.75, -2.9, -2.05, -1.2):
        kutu(-3.72, -3.66, y - 0.018, y + 0.018, 2.0, 2.35, kasa, bevel=0.003)
    # yagli boya kusak (yer yer soyulmus) ve ustundeki cizgi
    kutu(-3.6, 4.2, -0.004, 0.0, 0.0, 1.0, siva('#55655F', 0.9, 1.0), bevel=0.0)
    kutu(-3.6, 4.2, -0.006, 0.0, 1.0, 1.035, siva('#34403C', 0.7, 0.6), bevel=0.0)
    sup = ahsap('#1E1D1B', '#3A3835', 0.6, 'X', 10.0, 0.05, 1.0)
    for x0, x1 in ((-3.6, -1.25), (-1.247, 1.6), (1.603, 4.2)):            # supurgelik (uc parca, aralari derzli, ustu pahli)
        kutu(x0, x1, -0.018, 0.0, 0.0, 0.092, sup, bevel=0.005, seg=3)
    # sol duvar (kadrajin sol kenarinda gorunen kose): ayni boya kusak, cizgi ve supurgelik kapiya kadar devam eder
    kutu(-3.6, -3.596, -0.55, -0.004, 0.0, 1.0, siva('#55655F', 0.9, 1.0), bevel=0.0)
    kutu(-3.6, -3.594, -0.55, -0.006, 1.0, 1.035, siva('#34403C', 0.7, 0.6), bevel=0.0)
    kutu(-3.6, -3.582, -0.55, -0.018, 0.0, 0.092, sup, bevel=0.005, seg=3)
    # elektrik borusu, kelepceler (vidali), buat ve anahtar
    gal = metal('#9A9DA1', 0.45)
    boru((-3.6, -0.03, 2.52), (4.2, -0.03, 2.52), 0.011, gal, segs=16)
    for x in (-3.1, -2.2, -1.6, -0.7, 0.0, 1.6, 3.2):
        yol_boru([(x, -0.002, 2.495), (x, -0.036, 2.50), (x, -0.043, 2.52), (x, -0.036, 2.54), (x, -0.002, 2.545)], 0.006, gal, segs=6, yassi=0.35, ad="Kelepce")
        cyl(0.004, 0.003, metal('#6E7176', 0.4), (x, -0.004, 2.553), axis='Y', bevel=0.0008, segs=8)
    kutu(0.42, 0.52, -0.05, 0.0, 2.47, 2.57, plastik('#D8D4CA', 0.5), bevel=0.006)
    boru((0.47, -0.03, 2.47), (0.47, -0.03, 1.33), 0.009, gal, segs=14)
    kutu(0.42, 0.52, -0.035, 0.0, 1.22, 1.33, plastik('#E4E0D6', 0.45), bevel=0.006)
    kutu(0.455, 0.485, -0.042, -0.03, 1.25, 1.30, plastik('#F4F1EA', 0.35), bevel=0.003)
    # priz (masanin solunda) ve masa lambasinin kablosu
    kutu(-2.16, -2.07, -0.016, 0.0, 0.40, 0.49, plastik('#E4E0D6', 0.45), bevel=0.005)
    cyl(0.019, 0.006, plastik('#F4F1EA', 0.35), (-2.115, -0.017, 0.445), axis='Y', bevel=0.002, segs=20)
    cyl(0.017, 0.03, plastik('#1A1A1C', 0.5), (-2.115, -0.03, 0.445), axis='Y', bevel=0.004, segs=16)
    yol_boru(egri([(-2.115, -0.045, 0.445), (-2.10, -0.07, 0.30), (-2.0, -0.06, 0.16), (-1.92, -0.04, 0.34), (-1.90, -0.03, 0.62), (-1.86, -0.03, 0.765),
                   (-1.80, -0.12, 0.768), (-1.75, -0.20, 0.77)], 10), 0.0028, plastik('#141416', 0.5), segs=7, ad="Kablo")
    # bisiklet pompasi (duvara dayali, masanin saginda)
    kok_ac("Ks_pompa", (-0.36, -0.16, 0.0), (math.radians(-9), 0, math.radians(-12)))
    box((0.20, 0.05, 0.012), metal('#2C2E31', 0.5), (0, 0, 0.006), bevel=0.003)
    cyl(0.019, 0.50, _mat(('pompa',), "Ks_pompa_govde", '#B5371E', 0.3, None, kaplama=0.5), (0, 0, 0.262), bevel=0.003, segs=24)
    cyl(0.021, 0.03, metal('#2C2E31', 0.5), (0, 0, 0.52), bevel=0.003, segs=24)
    cyl(0.005, 0.16, metal('#C6CACF', 0.25), (0, 0, 0.61), bevel=0.0, segs=10)
    yol_boru([(-0.10, 0, 0.69), (-0.03, 0, 0.695), (0.03, 0, 0.695), (0.10, 0, 0.69)], 0.012, kaucuk(), segs=12, ad="Pompa_sap")
    cyl(0.028, 0.006, plastik('#E9E6DE', 0.3), (0.0, -0.026, 0.10), axis='Y', bevel=0.001, segs=24)                   # basinc saati
    yol_boru(egri([(0.0, -0.02, 0.05), (0.07, -0.05, 0.02), (0.12, -0.02, 0.10), (0.09, 0.0, 0.30), (0.03, -0.022, 0.40)], 8), 0.0045, kaucuk(), segs=8, ad="Pompa_hortum")
    kok_kapat()
    # duvar dibinde iki koli (ilk teslimatlar; masanin saginda)
    koli(0.02, -0.24, 0.0, 0.34, 0.26, 0.22, '#B48A58', 0.12, kirmizi=True)
    koli(0.0, -0.23, 0.2275, 0.24, 0.20, 0.15, '#A87E50', -0.22)


# ------------------------------------------------------------------ tabela
def tabela_ciz():
    """Sirket tabelasi: boyali sac levha (ANA renk; yazi ve logo Unity'den), kabartma kenar cercevesi (ANA), icinde ince cizgi
    (IKINCIL), cevresinde percinler, dort kosede pullu civata, duvara iki L demiriyle asili. Yuzu duz kalir (yazi tam oturur)."""
    T = TABELA
    w, h = T['x1'] - T['x0'], T['z1'] - T['z0']
    cx, cz = (T['x0'] + T['x1']) / 2, (T['z0'] + T['z1']) / 2
    d = 0.016
    sac = boyanir('tabela')
    ana_boya(prism(yuvarlak_dikdortgen(w, h, 0.028), d, sac, loc=(cx, TABELA_Y + d / 2, cz), bevel=0.003),
             ring_prism(yuvarlak_dikdortgen(w, h, 0.028), yuvarlak_dikdortgen(w - 0.036, h - 0.036, 0.014), 0.007, sac,
                        loc=(cx, TABELA_Y - 0.0015, cz), bevel=0.0022, seg=3))
    iki_boya(ring_prism(yuvarlak_dikdortgen(w - 0.085, h - 0.085, 0.02), yuvarlak_dikdortgen(w - 0.106, h - 0.106, 0.011), 0.0025,
                        boyanir('mat'), loc=(cx, TABELA_Y - 0.0006, cz), bevel=0.0008, seg=2))
    percin = metal('#A7A9AC', 0.42, 0.8)
    def percin_koy(x, z, r=0.0052):
        lathe([(0.0, r * 0.62), (r * 0.6, r * 0.5), (r, 0.0), (0.0, 0.0)], percin, (x, TABELA_Y - 0.005, z), rot=(math.pi / 2, 0, 0), sub=1, segs=14)
    nx, nz = 11, 3
    for i in range(nx + 1):
        for sz in (-1, 1):
            percin_koy(cx - w / 2 + 0.04 + (w - 0.08) * i / nx, cz + sz * (h / 2 - 0.009))
    for j in range(1, nz):
        for sx in (-1, 1):
            percin_koy(cx + sx * (w / 2 - 0.009), cz - h / 2 + 0.04 + (h - 0.08) * j / nz)
    civata = metal('#8E9196', 0.4, 0.9)
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = cx + sx * (w / 2 - 0.045), cz + sz * (h / 2 - 0.045)
            cyl(0.011, 0.002, civata, (x, TABELA_Y - 0.0012, z), axis='Y', bevel=0.0005, segs=20)
            cyl(0.0065, 0.005, civata, (x, TABELA_Y - 0.0042, z), axis='Y', bevel=0.001, segs=6)
        # L demiri: duvara vidali, tabelayi ustten tutar
        x = cx + sx * 0.55
        dm = metal('#4E5155', 0.5, 1.0)
        kutu(x - 0.017, x + 0.017, -0.004, 0.0, T['z1'] - 0.03, T['z1'] + 0.075, dm, bevel=0.0015)
        kutu(x - 0.017, x + 0.017, TABELA_Y + d, 0.0, T['z1'] - 0.004, T['z1'], dm, bevel=0.0015)
        cyl(0.0055, 0.004, civata, (x, -0.006, T['z1'] + 0.05), axis='Y', bevel=0.001, segs=6)


# ------------------------------------------------------------------ masa ve ustundekiler
# Rozet panosunun masasi (Tools/Blender/rozet_kutusu.py) ile AYNI olsun diye o betigin fonksiyonlari dogrudan yuklenir:
# dosyanin sonundaki "ana()" cagrisindan onceki kismi ayri bir ad alaninda calistirilir (kendi hud_simgeler kopyasi, kendi
# metal / plastik / ahsap adlari: bizimkilerle cakismaz). Sahne (SC), kayit listesi (_MADE) ve gunluk bizimkine baglanir;
# cizdigi nesneler bizim OBJS / EKSTRA listelerine aktarilir. O betik "1 birim ~ 6.5 cm" ile calisir: RK_OLCEK.
RK = {}
RK_OLCEK = 0.065


def rk_yukle():
    if RK:
        return bool(RK.get('ok'))
    RK['ok'] = False
    try:
        yol = os.path.join(_kok, "Tools", "Blender", "rozet_kutusu.py") if _kok else "rozet_kutusu.py"
        with open(yol, encoding="utf-8") as fh:
            kaynak = fh.read()
        son = kaynak.rfind("\ntry:\n    ana()")
        if son < 0:
            raise RuntimeError("rozet_kutusu.py'nin sonunda ana() cagrisi bulunamadi")
        ns = {'__name__': 'rozet_kutusu_kutuphane'}
        exec(compile(kaynak[:son] + "\n", yol, 'exec'), ns)
        ns['SC'] = SC
        ns['_MADE'] = _MADE
        ns['log'] = log
        ns['ROOT'] = None
        RK['ns'] = ns
        RK['ok'] = True
        log("rozet_kutusu.py yuklendi (masa, sumen, esyalar ortak)")
    except Exception:
        log("UYARI: rozet_kutusu.py yuklenemedi; masa kendi ahsabimizla, rozet esyalari olmadan cizilir\n" + traceback.format_exc())
    return RK['ok']


def rk_ciz(fn_adi, loc, rz=0.0, *args):
    """Rozet betiginin bir cizim fonksiyonunu (yerel z yukari, z = 0 masa ustu) loc'ta, rz donusuyle, metreye olcekleyerek cizer."""
    global ROOT
    ns = RK['ns']
    kok = kok_ac("Ks_rk_" + fn_adi, loc, (0.0, 0.0, rz))
    kok.scale = (RK_OLCEK, RK_OLCEK, RK_OLCEK)
    ns['ROOT'] = kok
    n0 = len(OBJS)
    try:
        ns[fn_adi](*args)
    finally:
        ns['ROOT'] = None
        OBJS.extend(ns['OBJS'])
        del ns['OBJS'][:]
        EKSTRA.extend(ns['EKSTRA'])
        del ns['EKSTRA'][:]
        kok_kapat()
    return list(OBJS[n0:])


def rk_kutu(x0, x1, y0, y1, z0, z1, mat, bevel=0.004, damar='on'):
    """Rozet biriminde tasarlanmis malzemeli (masa_ahsap: damar yerel X'te, yuz yerel XZ'de) kutu: 1 / RK_OLCEK boyunda kurulur,
    nesne RK_OLCEK ile olceklenir (doku rozet masasindakiyle ayni incelikte). damar: 'on' (on yuz, damar yatay) | 'ust' (tabla:
    ust yuz, damar x boyunca) | 'dik' (bacak: damar dikey) | 'yan' (yan yuz, damar y boyunca)."""
    S = RK_OLCEK
    w, d, h = (x1 - x0) / S, (y1 - y0) / S, (z1 - z0) / S
    c = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    if damar == 'ust':
        ob = box((w, h, d), mat, c, rot=(-math.pi / 2, 0.0, 0.0), bevel=bevel / S, seg=2)
    elif damar == 'dik':
        ob = box((h, d, w), mat, c, rot=(0.0, -math.pi / 2, 0.0), bevel=bevel / S, seg=2)
    elif damar == 'yan':
        ob = box((d, w, h), mat, c, rot=(0.0, 0.0, math.pi / 2), bevel=bevel / S, seg=2)
    else:
        ob = box((w, d, h), mat, c, bevel=bevel / S, seg=2)
    ob.scale = (S, S, S)
    return ob


def yaprak(w, h, mat, loc, rz=0.0, kivrik=0.004, tohum=0, yatay=True, nu=10, nv=10, rot=None):
    """Kagit yapragi: hafif dalgali, koseleri kivrik ince ag. yatay: masada yatar (x-y), degilse duvarda (x-z)."""
    def fn(u, v):
        x, t = (u - 0.5) * w, (v - 0.5) * h
        kose = (abs(u - 0.5) * 2) ** 3 * (abs(v - 0.5) * 2) ** 3
        yuk = kivrik * kose * (0.6 + 0.8 * gurultu3(u * 2.0, v * 2.0, tohum * 1.7, tohum)) + kivrik * 0.25 * fbm(u * 2.5, v * 2.5, tohum, 2, tohum)
        return (x, t, yuk) if yatay else (x, -yuk, t)
    return ag(fn, nu, nv, mat, ad="Yaprak", loc=loc, rot=rot if rot is not None else ((0, 0, rz) if yatay else (0, rz, 0)), kalinlik=0.0002)


def masa_ciz():
    """Calisma masasi (x -1.9 .. -0.5, duvara dayali): ROZET PANOSUNDAKI MASANIN AYNISI (oyunda bag kurulsun): ayni ceviz citali
    tabla (masa_ahsap), ayni deri sumen (sumen_ciz), ustunde ayni fincan, telefon, jetonlar, banknotlar ve kalem. Bunlar
    Tools/Blender/rozet_kutusu.py'den dogrudan yuklenir (rk_yukle: kopya yok, orasi degisince burasi da degisir). Govde, bacaklar
    ve cerceveli uc cekmece de ayni cevizden. Ayrica mafsalli masa lambasi, dizustu (sumenin ustunde), fis mili, kagitlar, kalemlik."""
    x0, x1, y0, y1, zt = -1.9, -0.5, -0.68, -0.03, 0.76
    rk = rk_yukle()
    # Ceviz: rozet panosundaki masanin malzemesi (masa_ahsap; rozet biriminde tasarlandigi icin parcalar rk_kutu ile kurulur).
    # Yuklenemezse ayni renklerde kendi ahsabimiz (olcek ayni birime gore).
    ceviz = RK['ns']['masa_ahsap']() if rk else ahsap('#24130A', '#5C3820', 0.42, 'X', 10.0 * RK_OLCEK, 0.7, 0.3)
    # tabla: rozet masasindaki gibi farkli en ve boyda ceviz citalar (ek yerleri kaydirilmis, aralarinda ince derz)
    rng = random.Random(11)
    ya, yb, xa, xb = y0 - 0.03, y1, x0 - 0.03, x1 + 0.03
    y = ya
    while y < yb - 1e-6:
        h = min(rng.uniform(1.05, 1.45) * RK_OLCEK, yb - y)                # cita eni 7 - 9.5 cm
        if yb - (y + h) < 0.03:
            h = yb - y
        x = xa - rng.uniform(0.0, 3.0) * RK_OLCEK
        while x < xb - 1e-6:
            L = rng.uniform(5.0, 9.5) * RK_OLCEK
            c0, c1 = max(x, xa), min(x + L, xb)
            if c1 - c0 > 0.004:
                rk_kutu(c0 + 0.0003, c1 - 0.0003, y + 0.0003, y + h - 0.0003, zt - 0.038, zt, ceviz, bevel=0.0012, damar='ust')
            x += L
        y += h
    rk_kutu(x0, x1, y0, y0 + 0.02, zt - 0.14, zt - 0.038, ceviz, bevel=0.003)                 # on etek
    rk_kutu(x0, x0 + 0.02, y0 + 0.02, y1 - 0.02, zt - 0.14, zt - 0.038, ceviz, bevel=0.003, damar='yan')   # yan etek
    for x in (x0 + 0.035, x1 - 0.48):
        for yy in (y0 + 0.035, y1 - 0.055):
            rk_kutu(x - 0.027, x + 0.027, yy - 0.027, yy + 0.027, 0.006, zt - 0.038, ceviz, bevel=0.004, damar='dik')   # bacak
            cyl(0.024, 0.006, metal('#55585C', 0.5), (x, yy, 0.003), bevel=0.001, segs=12)
    rk_kutu(x0 + 0.035, x1 - 0.48, y1 - 0.066, y1 - 0.044, 0.15, 0.172, ceviz, bevel=0.003)   # gergi
    # cekmece dolabi: govde, cerceveli cekmece onleri (gomme pano), kulp, anahtar deligi
    cx0, cx1 = x1 - 0.44, x1
    rk_kutu(cx0, cx1, y0 + 0.012, y1 - 0.02, 0.06, zt - 0.04, ceviz, bevel=0.004)
    for x in (cx0 + 0.03, cx1 - 0.03):
        rk_kutu(x - 0.02, x + 0.02, y0 + 0.03, y0 + 0.07, 0.0, 0.06, ceviz, bevel=0.004, damar='dik')
    pir = metal('#A8935A', 0.38, 0.9)
    for i in range(3):
        z0 = 0.085 + i * 0.207
        a0, a1, hh = cx0 + 0.018, cx1 - 0.018, 0.192
        rk_kutu(a0, a1, y0 - 0.002, y0 + 0.016, z0, z0 + hh, ceviz, bevel=0.003)                                # zemin pano
        for (b0, b1, c0, c1, dm) in ((a0, a1, z0, z0 + 0.03, 'on'), (a0, a1, z0 + hh - 0.03, z0 + hh, 'on'), (a0, a0 + 0.03, z0 + 0.03, z0 + hh - 0.03, 'dik'),
                                     (a1 - 0.03, a1, z0 + 0.03, z0 + hh - 0.03, 'dik')):
            rk_kutu(b0, b1, y0 - 0.009, y0 + 0.01, c0, c1, ceviz, bevel=0.0035, damar=dm)                       # cerceve
        mx_ = (a0 + a1) / 2
        yol_boru(egri([(mx_ - 0.045, y0 - 0.004, z0 + 0.11), (mx_ - 0.04, y0 - 0.03, z0 + 0.105), (mx_, y0 - 0.034, z0 + 0.10),
                       (mx_ + 0.04, y0 - 0.03, z0 + 0.105), (mx_ + 0.045, y0 - 0.004, z0 + 0.11)], 6), 0.0048, pir, segs=10, ad="Kulp")
        for sx in (-1, 1):
            cyl(0.009, 0.003, pir, (mx_ + sx * 0.045, y0 - 0.0035, z0 + 0.11), axis='Y', bevel=0.001, segs=14)
        if i == 2:
            cyl(0.008, 0.002, pir, (mx_, y0 - 0.003, z0 + 0.155), axis='Y', bevel=0.0006, segs=14)
            box((0.0022, 0.002, 0.007), duz('#0C0B0A', 0.8), (mx_, y0 - 0.0042, z0 + 0.153), bevel=0.0)
    # deri sumen (rozet panosundaki kutunun altindaki sumenin aynisi; dizustu ustunde durur): 62 x 40 cm
    SUMEN_Z = 0.0
    if rk:
        try:
            rk_ciz('sumen_ciz', (-1.22, -0.36, zt), 0.0, 9.5, 6.2, [])
            SUMEN_Z = 0.047 * RK_OLCEK
        except Exception:
            log("HATA sumen\n" + traceback.format_exc())
    # --- masa lambasi (solda): agir taban, iki kollu mafsal, yayli; emaye abajur (ici beyaz), anahtar
    n_lamba = len(OBJS)
    lx, ly = -1.74, -0.22
    em, kr = emaye('#E8DFC8'), metal('#B8B2A2', 0.3, 0.5)   # u399: krem emaye abajur (eskiden koyu yesil; Erman 22.12)
    lathe([(0.0, 0.02), (0.03, 0.02), (0.07, 0.012), (0.078, 0.004), (0.076, 0.0), (0.0, 0.0)], em, (lx, ly, zt), sub=1, segs=40)
    cyl(0.006, 0.006, plastik('#B3261E', 0.4), (lx + 0.045, ly - 0.02, zt + 0.019), bevel=0.002, segs=12)
    j1, j2, j3 = (lx, ly, zt + 0.022), (lx - 0.035, ly + 0.05, zt + 0.30), (lx + 0.115, ly - 0.05, zt + 0.415)
    for dy in (-0.008, 0.008):
        boru((j1[0], j1[1] + dy, j1[2]), (j2[0], j2[1] + dy, j2[2]), 0.0042, kr, segs=10)
        boru((j2[0], j2[1] + dy, j2[2]), (j3[0], j3[1] + dy, j3[2]), 0.0042, kr, segs=10)
    for j in (j1, j2, j3):
        cyl(0.011, 0.026, em, j, axis='Y', bevel=0.003, segs=16)
    yol_boru([ara(j1, j2, 0.12 + 0.76 * i / 40.0) for i in range(41)], 0.0034, metal('#8E9196', 0.4), segs=6, ad="Yay",
             r_fn=lambda t: 0.75 + 0.25 * abs(math.sin(t * 40.0 * math.pi / 2)))
    kok_ac("Ks_abajur", (lx + 0.125, ly - 0.056, zt + 0.408), (math.radians(-28), math.radians(-42), 0))
    def abajur(u, v):
        a = 2 * math.pi * u
        r = 0.026 + 0.052 * v ** 1.6
        return (r * math.cos(a), r * math.sin(a), -0.10 * v)
    ag(abajur, 40, 12, em, kapali_u=True, ad="Abajur", sub=1, kalinlik=0.0016)
    ag(lambda u, v: tuple(c * (0.985 if k < 2 else 1.0) for k, c in enumerate(abajur(u, v))), 40, 12, _mat(('emaye_ic',), "Ks_emaye_ic", '#EDE9DC', 0.35, None),
       kapali_u=True, ad="Abajur_ic")
    cyl(0.027, 0.022, em, (0, 0, 0.008), bevel=0.004, segs=24)
    POZ['lamba_ampul'] = sph(0.021, isikli('#FFE2B0', 16.0), (0, 0, -0.062), scale=(1, 1, 1.25))
    sph(0.0205, _mat(('ampul_sonuk',), "Ks_ampul_sonuk", '#D8D2C4', 0.2, None, kaplama=0.5), (0, 0, -0.062), scale=(1, 1, 1.25))   # sonukken gorunen ampul
    kok_kapat()
    GRUP['lamba'] = list(OBJS[n_lamba:])
    hd = Vector((0.62, -0.42, -0.66)).normalized()
    lp = Vector((lx + 0.125, ly - 0.056, zt + 0.408)) + hd * 0.105
    POZ['lamba_isik'] = isik('SPOT', "Ks_masa_lambasi", tuple(lp), tuple(lp + hd * 0.4), AYAR['masa_lambasi'], (1.0, 0.78, 0.52),
         spot_size=math.radians(115), spot_blend=0.6, shadow_soft_size=0.03)
    zd = zt + SUMEN_Z
    # --- dizustu (MacBook tarzi; sumenin ustunde, ekran kameraya / oyuncuya bakar)
    dizustu_ciz(-1.22, -0.34, zd)
    # --- fincan, telefon, jetonlar, banknotlar ve kalem: rozet panosundaki masanin esyalari (ayni model, malzeme ve oran).
    # Telefonun ve faturanin yazilari orada arayuzden bindirilir; burada telefon yazisiz (grafikli ekran) durur.
    if rk:
        for ad, loc, rz in (("ms_kupa", (-1.60, -0.47, zt), math.radians(205.0)), ("ms_telefon", (-0.985, -0.535, zt), math.radians(8.0)),
                            ("ms_paralar", (-0.66, -0.58, zt), math.radians(20.0)), ("ms_banknotlar", (-0.64, -0.25, zt), math.radians(14.0)),
                            ("ms_kalem", (-0.745, -0.455, zt), math.radians(36.0))):
            try:
                esya = rk_ciz(ad, loc, rz)
                if ad == "ms_kupa":
                    kupa_varyantlari(esya, loc, rz, zt)
            except Exception:
                log("HATA masa esyasi", ad, "\n" + traceback.format_exc())
    # --- kagitlar (kivrik), fis mili, kalem, kalemlik
    yaprak(0.15, 0.21, yazili_kagit('#F2EDE0', '#3A3C46', 105.0, 'Y'), (-0.88, -0.40, zt + 0.0012), 0.10, 0.006, 1)
    yaprak(0.15, 0.21, kagit('#F6E7B0'), (-0.868, -0.408, zt + 0.0022), -0.06, 0.004, 2)
    yaprak(0.15, 0.21, yazili_kagit('#F4EFE3', '#2E3140', 90.0, 'Y'), (-0.886, -0.394, zt + 0.0034), 0.22, 0.009, 3)
    cyl(0.03, 0.006, ahsap('#5A3A1E', '#9A6A3A', 0.5, 'X', 14.0, 0.2, 0.5), (-1.02, -0.16, zt + 0.003), bevel=0.0015, segs=28)   # fis mili
    boru((-1.02, -0.16, zt + 0.006), (-1.02, -0.16, zt + 0.12), 0.0012, metal('#C6CACF', 0.25), segs=6, r2=0.0003)
    for i in range(7):
        yaprak(0.058, 0.09 + 0.02 * (i % 3), yazili_kagit('#F7F4EC', '#4A4C55', 260.0, 'Y'), (-1.02 + 0.004 * math.sin(i * 2.1), -0.16 + 0.004 * math.cos(i * 1.3), zt + 0.012 + i * 0.006),
               0.5 * i + 0.2, 0.012, 10 + i, nu=6, nv=6)
    kl = (-1.42, -0.14)
    lathe([(0.0, 0.004), (0.031, 0.004), (0.031, 0.095), (0.034, 0.095), (0.034, 0.0), (0.0, 0.0)], metal('#3E4246', 0.45, 0.8), (kl[0], kl[1], zt), sub=0, segs=28)
    for i, (renk, egx, egy, boy) in enumerate((('#1E5AA8', 0.12, 0.05, 0.15), ('#B3261E', -0.1, 0.12, 0.145), ('#F2B705', 0.02, -0.14, 0.16), ('#222326', -0.13, -0.06, 0.14))):
        p0 = (kl[0] + egx * 0.08, kl[1] + egy * 0.08, zt + 0.006)
        boru(p0, (p0[0] + egx * boy, p0[1] + egy * boy, p0[2] + boy), 0.0038, plastik(renk, 0.35, 0.5), bevel=0.001, segs=8)


# ------------------------------------------------------------------ zorluga gore degisen kupa (etkilesim 'kupa', tur 'secim')
# Kurulum formunda secilen zorluk masada kucuk bir sey degistirir (arayuz kareyi zorluga gore secer, yumusak gecisle):
#   Kolay : fincan agzina kadar dolu (kare 1); buhari arayuz cizer (yerlesim.json > etkilesimler > kupa: cx, cy, r = agiz)
#   Normal: sahne.png'deki fincan (yama yok; arayuz ince bir buhar cizer)
#   Zor   : bos fincan yan yatmis (agzi kameraya donuk: ici bos, dibinde kurumus kahve lekesi) ve yaninda fatura yigini (kare 2)
# Kamera masaya neredeyse yatay baktigi (~6.5 derece) ve fincan resimde ~23 px oldugu icin dik duran fincanin ici secilmez:
# "bos" ancak fincan devrilince okunur. Masa lambasi sonukken (lamba etkilesimi) ayni iki kare lambasiz da cizilir (kare 3, 4;
# karsilastirma karesi 5 = sahnedeki fincan, lamba sonuk): arayuz lamba sonukken onlari gosterir (yoksa aydinlik yama karanlik
# masanin ustunde parlak bir dikdortgen olurdu). Buradaki ek nesneler (dolu kahve, leke, faturalar) KURULURKEN gizlidir
# (hide_render): masa_ciz'i kullanan oteki sahnelerde (ana menu garaji) hic gorunmezler; burada yalniz poz('kupa', i) acar.
KUPA_DEVRIK = dict(egim=80.0, yon=24.0)      # yan yatmis fincan: ekseninin duseyden acisi ve agzinin baktigi yon (derece; + saga)


def _kupa_dis(z):
    """rozet_kutusu.py > ms_kupa'nin dis profili (rozet birimi): z yuksekliginde yaricap."""
    return 0.34 + 0.225 * math.sin(min(1.0, max(0.0, z / 0.82)) * math.pi / 2) ** 0.75


def _kupa_kulp():
    """ms_kupa'nin kulbunun orta cizgisi (yerel +x'te; rozet birimi) ve boru yaricapi."""
    z0, z1 = 0.66, 0.20
    x0, x1 = _kupa_dis(z0) + 0.03, _kupa_dis(z1) + 0.03
    return [(x0 + (x1 - x0) * i / 10.0 + 0.34 * math.sin(math.pi * i / 10.0) ** 0.8, 0.0, z0 + (z1 - z0) * i / 10.0) for i in range(11)], 0.052


def kupa_devrik_durus():
    """Yan yatmis fincanin durusu (Blender'siz, ayni donusumlerle sayisal): -> (R 3x3, en alt noktanin yerel yuksekligi [rozet
    birimi; eksi]). Fincan once kendi ekseninde yuvarlanir (kulp masaya degene kadar), sonra X cevresinde 'egim' kadar yatar
    (agiz -y'ye bakar, hafif yukari), sonra dusey eksende 'yon' kadar doner. Govde karnindan, kulp ucundan masaya degdigi icin
    durdugu yerde kalir (yuvarlanmaz)."""
    egim, yon = math.radians(KUPA_DEVRIK['egim']), math.radians(KUPA_DEVRIK['yon'])
    Rx = _rot_matris((egim, 0.0, 0.0))
    govde = [(_kupa_dis(z), z) for z in [i * 0.02 for i in range(4, 42)]] + [(0.335, 0.03), (0.31, 0.0), (0.560, 0.820), (0.538, 0.832)]
    # govdenin en alt noktasi: her halkanin en alt noktasi (yerel y = -r yonu, yuvarlanmadan bagimsiz: donel yuzey)
    g_alt = min(z * Rx[2][2] - r * abs(Rx[2][1]) for r, z in govde)
    kulp, kr = _kupa_kulp()

    def kulp_alt(fi):
        c, s_ = math.cos(fi), math.sin(fi)
        return min(Rx[2][0] * (x * c) + Rx[2][1] * (x * s_) + Rx[2][2] * z for x, _y, z in kulp) - kr

    a, b = math.radians(180.0), math.radians(270.0)             # kulp solda yatay (masadan yuksekte) ... dimdik asagi (masanin altinda)
    if kulp_alt(b) < g_alt < kulp_alt(a):
        for _ in range(40):
            m = (a + b) / 2.0
            if kulp_alt(m) > g_alt:
                a = m
            else:
                b = m
    fi = a
    Rz1, Rz2 = _rot_matris((0.0, 0.0, yon)), _rot_matris((0.0, 0.0, fi))

    def carp(A, B):
        return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    return carp(Rz1, carp(Rx, Rz2)), g_alt


def fatura_yigini(cx, cy, zt):
    """Zor'da fincanin yaninda duran odenmemis fatura yigini (masanin sol on kosesi): duzensiz ust uste kagit desteleri, en
    ustte kirmizi baslikli yazili bir fatura, yanindan tasan bir iki yaprak. Yazi yok (dil gerektirmez). -> nesneler"""
    n0 = len(OBJS)
    rng = random.Random(41)
    tonlar = ('#F3F0E6', '#F6E8E4', '#F1EDD6', '#F4F1E8', '#ECEFF2', '#F5F2EA', '#F4E9D2')
    z = zt + 0.0004
    # altta yigindan tasmis iki yaprak (masaya yatik)
    yaprak(0.118, 0.168, yazili_kagit('#F4EFE3', '#3A3C46', 120.0, 'Y'), (cx + 0.030, cy - 0.022, z + 0.0006), math.radians(-31.0), 0.004, 71, nu=6, nv=6)
    yaprak(0.118, 0.168, kagit('#F6E7B0'), (cx - 0.020, cy + 0.016, z + 0.0012), math.radians(24.0), 0.004, 72, nu=6, nv=6)
    z += 0.0020
    for i in range(7):
        h = rng.uniform(0.0030, 0.0052)
        rz = math.radians(rng.uniform(-13.0, 13.0))
        box((0.118 + rng.uniform(-0.006, 0.004), 0.168 + rng.uniform(-0.008, 0.004), h), kagit(tonlar[i % len(tonlar)]),
            (cx + rng.uniform(-0.007, 0.007), cy + rng.uniform(-0.007, 0.007), z + h / 2.0), rot=(0.0, 0.0, rz), bevel=0.0004, seg=1)
        z += h + 0.0002
    rz = math.radians(-7.0)
    yaprak(0.118, 0.168, yazili_kagit('#F7F3EA', '#34363F', 125.0, 'Y'), (cx + 0.002, cy - 0.003, z + 0.0008), rz, 0.007, 73, nu=8, nv=8)
    # kirmizi baslik seridi (yapragin ust kenarinda; kagida basili gibi ince)
    c, s_ = math.cos(rz), math.sin(rz)
    box((0.094, 0.017, 0.0004), duz('#B8322A', 0.7), (cx + 0.002 - s_ * 0.066, cy - 0.003 + c * 0.066, z + 0.0019), rot=(0.0, 0.0, rz), bevel=0.0)
    return list(OBJS[n0:])


def kupa_varyantlari(esya, loc, rz, zt):
    """masa_ciz'den, fincan (rk_ciz('ms_kupa')) cizildikten sonra: zorluk varyantlarinin ek parcalari (gizli kurulur) ve
    poz('kupa', i) icin POZ / GRUP kayitlari. esya: fincanin nesneleri (kokleri rozet biriminde olcekli bos nesne)."""
    global ROOT
    if not esya or esya[0].parent is None:
        return
    kok = esya[0].parent
    ns = RK['ns']
    onceki = ROOT
    dolu, leke = [], []
    try:
        ROOT = kok
        n0 = len(OBJS)
        # Kolay: agzina kadar dolu kahve (dudagin ~1 mm alti; cidara degdigi yerde menisk)
        ns['_yukari_bak'](lathe([(0.520, 0.014), (0.500, 0.005), (0.455, 0.0), (0.20, 0.0), (0.0, 0.0)], ns['kahve'](), (0, 0, 0.800),
                                sub=0, segs=64, name="Kahve_dolu"))
        dolu = list(OBJS[n0:])
        n0 = len(OBJS)
        # Zor: dipte kurumus kahve lekesi ve halkasi (ic taban z = 0.10)
        lk = duz('#3B2414', 0.75)
        ns['_yukari_bak'](lathe([(0.20, 0.0), (0.12, 0.0), (0.0, 0.0)], lk, (0, 0, 0.113), sub=0, segs=40, name="Kahve_leke"))
        torus(0.262, 0.012, lk, (0, 0, 0.128), seg=48, rseg=6)
        leke = list(OBJS[n0:])
    finally:
        ROOT = onceki
    for o in dolu + leke:
        o.hide_render = True
    kahve = [o for o in esya if o.name.startswith("Kahve") or o.name.startswith("Kabarcik")]
    fatura = fatura_yigini(-1.800, -0.500, zt)
    for o in fatura:
        o.hide_render = True
    # yan yatmis durus: govdenin ortasi (yerel z = 0.42) eski yerinin ustunde kalir, en alt nokta masaya degene kadar kaldirilir
    R, alt = kupa_devrik_durus()
    S = RK_OLCEK
    orta = (0.0, 0.0, 0.42)
    d_loc = (loc[0] - S * sum(R[0][k] * orta[k] for k in range(3)), loc[1] - S * sum(R[1][k] * orta[k] for k in range(3)), zt - S * alt + 0.0003)
    POZ['kupa'] = dict(kok=kok, taban=(tuple(loc), (0.0, 0.0, rz)), devrik=(d_loc, _euler(R)), dolu=dolu, leke=leke, kahve=kahve, fatura=fatura,
                       agiz=(loc[0], loc[1], zt + 0.832 * S), agiz_r=0.54 * S,
                       # yama alani: fincan + fatura yigininin dunya kutusu (nesne kutularindan hesaplanan alan sahnenin yarisini
                       # kapliyordu: yama mont ve tabelanin boyasiz pikselleriyle ustune biniyordu)
                       alan=tuple((x, y, z) for x in (-1.93, -1.50) for y in (-0.64, -0.34) for z in (zt, zt + 0.075)))
    GRUP['kupa'] = list(esya) + dolu + leke + fatura


# Dizustu kapagi: acik (sahne.png) ve kapali aci (derece; X ekseni cevresinde, + one dogru kapanir). Kareler arasi yumusak.
KAPAK_ACIK, KAPAK_KAPALI = -16.0, 90.0
DIZUSTU_KARE = 7          # kapanis karesi sayisi (ETKILESIM'deki 'dizustu' kare sayisi bununla ayni)
EKRAN_ISIK = 0.35         # ekranin oyuncuya vuran isigi (W)


EKRAN_PARLAKLIK = 1.5     # ekran resminin isik gucu (AYAR['ekran'] ile degisir)
EKRAN_BOY = (1280, 800)   # ekran resminin boyu (px; etkin alanin orani 1.6)
_EKRAN = {}               # dizustu_ekran.py'nin ad alani ('ns') ve uretilen resim ('resim')


def ekran_dokusu():
    """Dizustu ekraninin resmi (bpy goruntusu; bir kez uretilir). Tools/Blender/dizustu_ekran.py > ekran_resmi (yalniz numpy)
    cizer; OUT_DIR'e PNG yazilip oradan yuklenir (Cycles dosyali goruntuyu kesin okur), yazilamazsa bellekteki goruntu kullanilir.
    Uretilemezse None (ekran duz renk kalir)."""
    if 'resim' in _EKRAN:
        return _EKRAN['resim']
    _EKRAN['resim'] = None
    try:
        import numpy as np
        yol = os.path.join(_kok, "Tools", "Blender", "dizustu_ekran.py") if _kok else "dizustu_ekran.py"
        ns = {'__name__': 'dizustu_ekran_kutuphane'}
        with open(yol, encoding="utf-8") as fh:
            exec(compile(fh.read(), yol, 'exec'), ns)
        a = ns['ekran_resmi'](EKRAN_BOY[0], EKRAN_BOY[1])
        h, w = a.shape[0], a.shape[1]
        rgba = np.ones((h, w, 4), dtype=np.float32)
        rgba[:, :, :3] = a[::-1]                                          # Blender satirlari alttan yukari
        img = None
        try:
            os.makedirs(OUT_DIR, exist_ok=True)
            hedef = os.path.join(OUT_DIR, "dizustu_ekran.png")
            _yaz(rgba, hedef)
            img = bpy.data.images.load(hedef)
        except Exception:
            log("UYARI: ekran resmi dosyaya yazilamadi (bellekten kullanilir)\n" + traceback.format_exc())
        if img is None:
            img = bpy.data.images.new("Ks_ekran_resmi", w, h, alpha=False)
            img.pixels.foreach_set(rgba.ravel())
            try:
                img.pack()
            except Exception:
                pass
        try:
            img.colorspace_settings.name = 'sRGB'
        except Exception:
            pass
        _EKRAN['resim'] = img
        log("ekran resmi hazir", w, h)
    except Exception:
        log("UYARI: dizustu ekran resmi uretilemedi (duz renk ekran)\n" + traceback.format_exc())
    return _EKRAN['resim']


def ekran_mat():
    """Dizustu ekrani: resim isik yayar (arka aydinlatmali panel), ustunde parlak cam: oda (kapi, ampul) ekranda hafifce yansir.
    Zemin siyah (isik yaymayan pikseller gercek ekran gibi koyu kalir). Resim yoksa None."""
    if ('ekran_mat',) in _MATS:
        return _MATS[('ekran_mat',)]
    img = ekran_dokusu()
    if img is None:
        return None
    m, nt, b, col = _yeni_mat("Ks_ekran", (0.004, 0.004, 0.006))
    b.inputs["Roughness"].default_value = 0.07
    set_in(b, ("Specular IOR Level", "Specular"), 0.5)
    set_in(b, ("Coat Weight", "Clearcoat"), 0.6)
    set_in(b, ("Coat Roughness", "Clearcoat Roughness"), 0.03)
    uv = _d(nt, "ShaderNodeTexCoord")
    tx = _d(nt, "ShaderNodeTexImage", interpolation='Cubic', extension='EXTEND')
    tx.image = img
    _bag(nt, uv.outputs["UV"], tx.inputs["Vector"])
    if not _bsdf_bag(nt, b, tx.outputs["Color"], ("Emission Color", "Emission")):
        return None
    set_in(b, ("Emission Strength",), float(AYAR.get('ekran', EKRAN_PARLAKLIK)))
    _MATS[('ekran_mat',)] = m
    return m


def dizustu_ciz(px, py, zd):
    """MacBook tarzi dizustu (ekran kameraya / oyuncuya bakar; elma logosu yok). Gumus eloksal aluminyum tek parca govde:
    yuvarlak koseler, yumusak pahlar; govdeye gomulu klavye kuyusu (siyah tuslar, MacBook dizilimi: ince islev sirasi, ters T
    ok tuslari), genis dokunmatik yuzey; arkada koyu mentese. Kapak: aluminyum kabuk, onu kenara kadar siyah cam cerceve,
    centiksiz ince cerceve, ust ortada kamera. Ekran (u237): macOS benzeri sade masaustu resmi (Tools/Blender/dizustu_ekran.py:
    karanlik studyoda onden jenerik GT yaris arabasi duvar kagidi, ince menu cubugu, dock, kucuk siparis penceresi; gercek marka
    / uygulama logosu yok) tek duzlemde isik yayar, ustunde cam yansimasi (ekran_mat). Kapak POZ['kapak'] kokunun cocugu:
    mentese ekseni cevresinde doner ("dizustu" etkilesimi: kapanir; ekran butun kapanis karelerinde ayni resimle yanar, tam
    kapaninca soner; isigi kapandikca azalir)."""
    W, D, HB = 0.312, 0.218, 0.0118            # govde eni, derinligi, kalinligi
    T, LH = 0.0050, 0.2125                     # kapak kalinligi ve boyu (kapaliyken on kenari govdeyle hizali)
    al = aluminyum('#C3C6CA', 0.32)
    koyu = metal('#2C2E33', 0.4, 0.2)
    rx = (math.pi / 2, 0.0, 0.0)               # prism XZ taslagi -> dunya XY (kalinlik Z); taslakta z = -y
    n_diz = len(OBJS)
    # --- govde: klavye kuyusu delikli tek parca (kuyunun duvarlari gercek: tuslar 1.4 mm asagida)
    KW, KD = 0.279, 0.1115
    KY = D / 2 - 0.009 - KD / 2                # kuyu merkezinin y'si (arkaya yakin)
    dis = yuvarlak_dikdortgen(W, D, 0.013, 10)
    ic = [(x, z - KY) for x, z in yuvarlak_dikdortgen(KW, KD, 0.0055, 10)]
    ring_prism(dis, ic, HB, al, (px, py, zd + HB / 2), rx, bevel=0.0016, seg=3, name="Dizustu_govde")
    zf = HB - 0.0014                           # kuyu tabani (ustu)
    prism(ic, 0.0012, duz('#0A0A0C', 0.7), (px, py, zd + zf - 0.0006), rx, bevel=0.0, name="Dizustu_kuyu")
    # --- tuslar (tek nesne): u = adim; satirlar arkadan one: islev sirasi (yarim boy), rakamlar, Q, A, Z, alt sira
    u, ara_ = 0.01875, 0.0027
    x0 = px - 14.5 * u / 2
    yb = py + KY + 5.55 * u / 2
    sira = [(0.55, [1.5] + [1.0] * 13), (1.0, [1.0] * 13 + [1.5]), (1.0, [1.5] + [1.0] * 13),
            (1.0, [1.75] + [1.0] * 11 + [1.75]), (1.0, [2.25] + [1.0] * 10 + [2.25]), (1.0, [1.0, 1.0, 1.0, 1.25, 5.0, 1.25, 1.0])]
    tus = []
    y_ = yb
    for boy, genler in sira:
        yc = y_ - boy * u / 2
        x = x0
        for g in genler:
            tus.append(((x + g * u / 2, yc, zd + zf + 0.0005), (g * u - ara_, boy * u - ara_, 0.0010), (0, 0, 0)))
            x += g * u
        if len(genler) == 7:                   # ters T ok tuslari: sol / sag alcak yarim, yukari / asagi ust uste
            yy = (u - ara_) / 2 - ara_ / 4
            tus.append(((x + u / 2, yc - u / 4, zd + zf + 0.0005), (u - ara_, yy, 0.0010), (0, 0, 0)))
            tus.append(((x + 1.5 * u, yc + u / 4, zd + zf + 0.0005), (u - ara_, yy, 0.0010), (0, 0, 0)))
            tus.append(((x + 1.5 * u, yc - u / 4, zd + zf + 0.0005), (u - ara_, yy, 0.0010), (0, 0, 0)))
            tus.append(((x + 2.5 * u, yc - u / 4, zd + zf + 0.0005), (u - ara_, yy, 0.0010), (0, 0, 0)))
        y_ -= boy * u
    kutular(tus, plastik('#121315', 0.5), "Dizustu_tuslar", bevel=0.0004, seg=2)
    # --- dokunmatik yuzey (cam; govdeyle ayni renkte, biraz daha parlak, kenari pahli)
    TPY = (KY - KD / 2 - 0.0075 + (-D / 2 + 0.0075)) / 2
    prism(yuvarlak_dikdortgen(0.150, 0.081, 0.0065, 8), 0.0004, aluminyum('#B7BBC0', 0.2), (px, py + TPY, zd + HB - 0.0001), rx,
          bevel=0.00015, seg=2, name="Dizustu_dokunmatik")
    # --- mentese: govdenin arkasinda koyu blok (acikken govde ile kapak arasindaki bosluk; kapaliyken kapagin arkasinda)
    yh, zh = D / 2 - 0.0045, HB + T / 2 + 0.0008
    kutu(px - W / 2 + 0.035, px + W / 2 - 0.035, py + yh - 0.004, py + yh + 0.003, zd + HB - 0.001, zd + zh, koyu, bevel=0.0015, seg=2)
    boru((px - W / 2 + 0.036, py + yh, zd + zh), (px + W / 2 - 0.036, py + yh, zd + zh), T / 2 + 0.0002, koyu, segs=16)
    # --- kapak: mentese ekseninde kok (yerel: x saga, z kapak boyunca yukari, -y ekran yuzu)
    POZ['kapak'] = kok_ac("Ks_ekran", (px, py + yh, zd + zh), (math.radians(KAPAK_ACIK), 0, 0))
    prism(yuvarlak_dikdortgen(W, LH, 0.012, 10), T, al, (0, 0, LH / 2), bevel=0.0012, seg=3, name="Kapak_kabuk")
    prism(yuvarlak_dikdortgen(W - 0.0026, LH - 0.0026, 0.0105, 10), 0.0004, _mat(('mb_cam',), "Ks_mb_cam", '#050607', 0.05, None, kaplama=1.0),
          (0, -T / 2 - 0.0001, LH / 2), bevel=0.0, name="Kapak_cam")
    cyl(0.0011, 0.0003, duz('#14171C', 0.3), (0, -T / 2 - 0.00045, LH - 0.0055), axis='Y', bevel=0.0, segs=16)       # kamera
    # ekran: etkin alan (cerceve: yanlar 8.5 mm, ust 10.5 mm, alt 17.5 mm) ve icerik katmanlari (onde, 0.3 mm arayla)
    AW, AH = W - 0.017, LH - 0.028
    ez = 0.0175 + AH / 2
    n_ekran = len(OBJS)

    # ekran: TEK duzlem; resim dizustu_ekran.py'den (duvar kagidi + menu cubugu + dock + pencere), isik yayar ve ustunde cam
    # gibi yansitir (ekran_mat). Resim uretilemezse duz lacivert isikli ekran.
    ey = -T / 2 - 0.0005
    em = ekran_mat()
    bm = bmesh.new()
    kose = [bm.verts.new(q) for q in ((-AW / 2, ey, ez - AH / 2), (AW / 2, ey, ez - AH / 2), (AW / 2, ey, ez + AH / 2), (-AW / 2, ey, ez + AH / 2))]
    yuz = bm.faces.new(kose)                                             # normali -y (izleyiciye)
    uvk = bm.loops.layers.uv.new("UVMap")
    for lp, uv in zip(yuz.loops, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
        lp[uvk].uv = uv
    _finish_hud(bm, "Kapak_ekran", em if em is not None else isikli('#1E2E45', 0.6), (0, 0, 0), (0, 0, 0), 0.0, 2, 0, False)
    POZ['ekran'] = list(OBJS[n_ekran:])                                  # kapak kapaninca gizlenir (ekran uyur)
    # ekranin oyuncuya vuran isigi: kapakla birlikte doner (yerel -y'ye bakar), kapandikca soner
    lo = isik('AREA', "Ks_ekran_isigi", (0.0, 0.0, 0.0), None, EKRAN_ISIK, (0.66, 0.68, 1.0), shape='RECTANGLE', size=0.28, size_y=0.17)
    lo.parent = POZ['kapak']
    lo.location = (0.0, -0.05, ez)
    lo.rotation_euler = (-math.pi / 2, 0.0, 0.0)
    POZ['ekran_isik'] = lo
    kok_kapat()
    GRUP['dizustu'] = list(OBJS[n_diz:])


def dizustu_poz(i):
    """'dizustu' etkilesiminin i. karesi: 0 acik (sahne.png), DIZUSTU_KARE tam kapali. Ekran son karede soner, isik kapandikca."""
    t = max(0.0, min(1.0, i / float(DIZUSTU_KARE)))
    s = t * t * (3 - 2 * t)
    POZ['kapak'].rotation_euler = (math.radians(KAPAK_ACIK + (KAPAK_KAPALI - KAPAK_ACIK) * s), 0.0, 0.0)
    for o in POZ['ekran']:
        o.hide_render = i >= DIZUSTU_KARE
    POZ['ekran_isik'].data.energy = EKRAN_ISIK * (1.0 - s) if i < DIZUSTU_KARE else 0.0


# ------------------------------------------------------------------ mantar pano ve sehir haritasi
def igne(x, y, z, renk, boy=0.012):
    """Raptiye (bas disari, -y'ye bakar): plastik bas + metal igne."""
    lathe([(0.0, boy), (0.0048, boy * 0.95), (0.0055, boy * 0.72), (0.0026, boy * 0.55), (0.0026, boy * 0.30), (0.0052, boy * 0.16), (0.0052, 0.0), (0.0, 0.0)],
          M(renk, 0.22, 0.7), (x, y, z), rot=(math.pi / 2, 0, 0), sub=1, segs=16)


def pano_ciz():
    """Mantar pano (x -1.88 .. -1.12, z 0.95 .. 1.48): gonyeli ahsap cerceve, raptiyeli notlar (yazili, alt koseleri duvardan
    kalkik: golgesi duser), haftalik cizelge, fotograf, uzun kasa fisi, kartvizit, ipte asili anahtar."""
    x0, x1, z0, z1 = -1.88, -1.12, 0.95, 1.48
    kutu(x0, x1, -0.022, -0.004, z0, z1, mantar(), bevel=0.0)
    k = 0.03
    cy_ = ahsap('#5A3A1E', '#9A6A3A', 0.55, 'X', 14.0, 0.12, 0.7)
    cd_ = ahsap('#5A3A1E', '#9A6A3A', 0.55, 'Z', 14.0, 0.12, 0.7)
    kutu(x0 - k, x1 + k, -0.034, -0.004, z1, z1 + k, cy_, bevel=0.005, seg=3)
    kutu(x0 - k, x1 + k, -0.034, -0.004, z0 - k, z0, cy_, bevel=0.005, seg=3)
    kutu(x0 - k, x0, -0.034, -0.004, z0, z1, cd_, bevel=0.005, seg=3)
    kutu(x1, x1 + k, -0.034, -0.004, z0, z1, cd_, bevel=0.005, seg=3)
    notlar = ((-1.76, 1.37, 0.10, 0.10, kagit('#F5E27A'), 0.06, 'red', 0.012), (-1.60, 1.335, 0.13, 0.17, yazili_kagit('#F4EFE3', '#3A3C46', 120.0), -0.04, 'blue', 0.008),
              (-1.40, 1.375, 0.10, 0.10, kagit('#F2A9B8'), -0.09, 'gold', 0.014), (-1.25, 1.31, 0.11, 0.20, yazili_kagit('#F7F4EC', '#4A4C55', 190.0), 0.03, 'red', 0.010),
              (-1.75, 1.13, 0.15, 0.11, kagit('#BFE0C2'), -0.05, 'blue', 0.009), (-1.49, 1.085, 0.16, 0.12, yazili_kagit('#F4EFE3', '#2E3140', 150.0), 0.07, 'green', 0.007),
              (-1.30, 1.06, 0.09, 0.09, kagit('#F5E27A'), -0.12, 'red', 0.013))
    for i, (x, z, w, h, mt, aci, renk, kiv) in enumerate(notlar):
        y = -0.0235 - i * 0.0003

        def fn(u, v, w=w, h=h, kiv=kiv, i=i):
            # ustten ignelenmis: alt kenar ve koseler duvardan kalkar
            asagi = (1.0 - v) ** 1.6
            kalk = kiv * asagi * (0.55 + 0.9 * abs(u - 0.5) * 2 * gurultu3(u * 1.5, i * 3.1, 0.0, 7) + 0.3 * fbm(u * 2.0, v * 2.0, i, 2, 9))
            return ((u - 0.5) * w, -kalk, (v - 0.5) * h)
        ag(fn, 10, 12, mt, ad="Not", loc=(x, y, z), rot=(0, aci, 0), kalinlik=0.00018)
        igne(x + 0.004 * math.sin(i), y - 0.0005, z + h / 2 - 0.014, renk)
    for j, (x, z, renk) in enumerate(((-1.755, 1.375, '#3A3C46'), (-1.395, 1.38, '#7A2A3A'), (-1.295, 1.062, '#3A3C46'), (-1.745, 1.135, '#2A4A32'))):   # el yazisi karalamalar
        for r_ in range(3):
            yol_boru([(x - 0.03 + 0.06 * t / 12.0, -0.0262 - j * 0.0003, z + 0.02 - r_ * 0.016 + 0.003 * math.sin(t * 2.3 + r_ + j)) for t in range(13 - r_ * 3)],
                     0.0007, duz(renk, 0.7), segs=4, ad="Karalama")
    # fotograf (parlak kart, beyaz kenar)
    box((0.125, 0.0008, 0.095), kagit('#FAF8F2', 0.5), (-1.585, -0.0246, 1.265), rot=(0, 0.1, 0), bevel=0.0)
    box((0.11, 0.0004, 0.08), _mat(('foto',), "Ks_foto", '#5A7E96', 0.2, _foto_kur, kaplama=0.6), (-1.585, -0.0252, 1.265), rot=(0, 0.1, 0), bevel=0.0)
    igne(-1.585, -0.025, 1.303, 'green')
    # kartvizit ve ipte asili anahtar
    box((0.085, 0.0006, 0.05), kagit('#F1ECE0', 0.6), (-1.20, -0.0242, 1.435), rot=(0, -0.07, 0), bevel=0.0)
    box((0.03, 0.0003, 0.006), duz('#E8731C', 0.6), (-1.215, -0.0247, 1.445), rot=(0, -0.07, 0), bevel=0.0)
    igne(-1.20, -0.0245, 1.452, 'blue')
    igne(-1.845, -0.024, 1.42, 'gold')
    yol_boru(egri([(-1.845, -0.03, 1.418), (-1.852, -0.03, 1.37), (-1.845, -0.03, 1.33)], 5), 0.0009, duz('#B3261E', 0.8), segs=4, ad="Ip")
    pir = metal('#B9A56A', 0.35)
    cyl(0.009, 0.002, pir, (-1.845, -0.03, 1.322), axis='Y', bevel=0.0005, segs=16)
    box((0.006, 0.002, 0.036), pir, (-1.845, -0.03, 1.298), bevel=0.0005)


def _foto_kur(nt, b, col):
    """Fotograf: ustte gokyuzu, altta sicak sokak tonlari (yumusak gurultuyle)."""
    tc = _d(nt, "ShaderNodeTexCoord")
    sp = _d(nt, "ShaderNodeSeparateXYZ")
    _bag(nt, tc.outputs["Object"], sp.inputs[0])
    g = _gurultu(nt, _koord(nt, (1.0, 1.0, 1.0), rastgele=False), 38.0, 3.0, 0.6)
    ust = _aralik(nt, _islem(nt, 'ADD', sp.outputs["Z"], _islem(nt, 'MULTIPLY', g, 0.02)), -0.012, 0.012, 0.0, 1.0)
    alt = _karistir(nt, _aralik(nt, g, 0.4, 0.6, 0.0, 1.0), hx('#3A3432'), hx('#D8843A'))
    _bag(nt, _karistir(nt, ust, alt, hx('#9CC0DE')), b.inputs["Base Color"])


def harita_ciz():
    """Sehir haritasi (x -1.02 .. -0.34, z 0.92 .. 1.50): katlanip acilmis kagit (uce bolen kat yerleri hafif kabarik, alt koseleri
    kivrik), ust iki koseden bantli, teslimat noktalarinda raptiyeler ve aralarinda sarkan kirmizi ip, kosede lejant etiketi."""
    x0, x1, z0, z1 = -1.02, -0.34, 0.92, 1.50
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    w, h = x1 - x0, z1 - z0

    def fn(u, v):
        x, z = (u - 0.5) * w, (v - 0.5) * h
        kat = 0.0035 * (max(0.0, 1.0 - abs(abs(x) - w / 6.0) / 0.035) ** 2) + 0.003 * max(0.0, 1.0 - abs(z) / 0.03) ** 2     # kat yerleri: sirt
        dalga = 0.0025 * math.sin(u * 3 * math.pi) * math.cos(v * 2 * math.pi)
        kose = 0.016 * (abs(u - 0.5) * 2) ** 4 * ((1.0 - v) ** 3)                                                         # alt koseler kalkik
        return (x, -(kat + dalga + kose + 0.002), z)
    ag(fn, 48, 40, harita_kagidi(), ad="Harita", loc=(cx, -0.013, cz), rot=(0, 0.018, 0), sub=1, kalinlik=0.0002)
    bant = _mat(('seloteyp',), "Ks_seloteyp", '#E8DFC4', 0.2, None, kaplama=0.6)
    for sx in (-1, 1):
        box((0.06, 0.0005, 0.022), bant, (cx + sx * (w / 2 - 0.01), -0.0175, z1 - 0.008), rot=(0, sx * 0.7, 0), bevel=0.0)
    noktalar = ((-0.90, 1.38, 'red'), (-0.74, 1.22, 'gold'), (-0.55, 1.33, 'blue'), (-0.62, 1.05, 'red'), (-0.84, 1.04, 'green'))
    for x, z, renk in noktalar:
        igne(x, -0.020, z, renk, 0.013)
    ip = duz('#B3261E', 0.8)
    for (xa, za, _), (xb, zb, _) in zip(noktalar, noktalar[1:4]):
        yol_boru([(xa + (xb - xa) * t / 10.0, -0.028 - 0.004 * math.sin(t / 10.0 * math.pi), za + (zb - za) * t / 10.0 - 0.012 * math.sin(t / 10.0 * math.pi))
                  for t in range(11)], 0.0011, ip, segs=5, ad="Ip")
    box((0.13, 0.0006, 0.085), kagit('#FBF8EF', 0.7), (x1 - 0.095, -0.0185, z0 + 0.07), rot=(0, 0.018, 0), bevel=0.0)                # lejant
    for i, renk in enumerate(('#F2CB62', '#9CC4E4', '#B4D29A', '#B56A5A')):
        box((0.018, 0.0003, 0.008), duz(renk, 0.7), (x1 - 0.14, -0.0189, z0 + 0.097 - i * 0.017), bevel=0.0)
        box((0.06, 0.0003, 0.004), duz('#5A5C66', 0.7), (x1 - 0.085, -0.0189, z0 + 0.097 - i * 0.017), bevel=0.0)


# ------------------------------------------------------------------ aski: mont ve kask
def _selips(a, b, th, us=2.6):
    """Superelips kesit noktasi (duzlesmis on / arka, yuvarlak yanlar): th = 0 saga (+x), 90 derece one (-y)."""
    c, s = math.cos(th), math.sin(th)
    e = 2.0 / us
    return (a * math.copysign(abs(c) ** e, c), -b * math.copysign(abs(s) ** e, s))


class Mont:
    """Askida duran kurye montunun yuzeyi: govde ve kollar parametrik (th, z) / (th, s) fonksiyonlari; dikisler, seritler,
    cep kapaklari ve arma ayni fonksiyondan disari kaydirilarak (off) uretilir, kumasin kivrimlarini izler (yapistirma gibi durmaz).
    Kivrimlar: kancadan asagi yayilan gerilme cizgileri, askinin kol uclarindan yelpaze gibi acilan cekilme kirisiklari (montun
    agirligi omuzlara biner; ucun ustunde kumas hafif sivrilir), etege dogru derinlesen dikey dokum, lastikli etekte buzgu, ince
    gurultu. Siluet duz bir dikdortgen degil: gogus dolgun, bel hafif iceride, etek lastikle toplanmis, yanlar duzensiz dokumlu."""
    Z0, ZK, ZO, Z1 = 1.045, 1.56, 1.655, 1.745      # etek, koltuk alti, omuz, boyun
    HOOK_Z = 1.80
    ASKI_X, ASKI_Z = 0.20, 1.672                    # elbise askisinin kol ucu (mont_ciz > Aski_kol ile ayni)

    def __init__(self, mx, my):
        self.mx, self.my = mx, my

    def yari_en(self, z):
        if z >= self.ZO:
            s = (z - self.ZO) / (self.Z1 - self.ZO)
            return 0.078 + 0.172 * max(0.0, math.cos(min(1.0, s) * math.pi / 2)) ** 0.85
        k = (z - self.Z0) / (self.ZO - self.Z0)                     # 0 etek, 1 omuz
        en = 0.248 - 0.010 * (1.0 - k)                              # omuzdan etege hafif daralir
        en += 0.006 * math.exp(-((k - 0.70) / 0.18) ** 2)           # gogus dolgun
        en -= 0.004 * math.exp(-((k - 0.30) / 0.15) ** 2)           # bel hafif iceride
        return en - 0.016 * yumusak(0.10, 0.0, k)                   # etek bandi: lastik toplar

    def yari_derinlik(self, z):
        k = (z - self.Z0) / (self.Z1 - self.Z0)
        return 0.058 + 0.016 * math.sin(min(1.0, k * 1.25) * math.pi) - 0.012 * yumusak(0.80, 1.0, k)

    def govde(self, th, z, off=0.0):
        a, b = self.yari_en(z), self.yari_derinlik(z)
        x, y = _selips(a, b, th)
        k = (self.Z1 - z) / (self.Z1 - self.Z0)                      # 0 boyun, 1 etek
        c, s = math.cos(th), math.sin(th)
        # dikey dokum: omuzdan etege derinlesen kivrimlar (onde ve arkada), duzensiz
        faz = 2.2 * fbm(z * 2.2, 0.3, 0.0, 2, 11)
        dok = (math.cos(5.0 * th + faz) * 0.6 + math.cos(9.0 * th - 1.7 * faz + 1.0) * 0.4) * (0.002 + 0.011 * k ** 1.4)
        # kancadan (yaka arkasi) koltuk altlarina yayilan gerilme cizgileri
        dx, dz = x, self.Z1 - z
        r = math.sqrt(dx * dx + dz * dz)
        ger = math.sin(r * 62.0 + 3.0 * fbm(x * 5.0, z * 5.0, 1.0, 2, 5)) * 0.0045 * yumusak(0.36, 0.10, r) * yumusak(0.02, 0.10, r)
        # askinin kol uclari: agirlik buraya biner; kumas uctan asagi ve ice dogru yelpaze gibi cekilir, ucun ustunde hafif cikinti
        yon = 1.0 if x >= 0 else -1.0
        ex, ez = x - yon * self.ASKI_X, z - self.ASKI_Z
        r2 = math.sqrt(ex * ex + ez * ez)
        yel = 0.0
        if r2 < 0.30 and ez < 0.02:
            aci = math.atan2(-ez, ex * yon)                          # 0: disari yatay, 90 derece: asagi, 180: iceri
            yel = (math.sin(aci * 7.0 + 2.2 * fbm(r2 * 9.0, aci, 1.5 + 1.5 * yon, 2, 61)) * 0.0055
                   * yumusak(0.02, 0.07, r2) * yumusak(0.30, 0.12, r2) * yumusak(0.02, -0.03, ez))
        uc = 0.0045 * math.exp(-(r2 / 0.04) ** 2)
        # etekte lastik buzgusu (etek bandinda daha derin) ve genel ince kirisiklik
        dz0 = z - self.Z0
        buz = (math.sin(30.0 * th + 4.0 * fbm(c * 1.3, z * 30.0, s * 1.3, 2, 3)) * (0.0035 + 0.0020 * yumusak(0.06, 0.0, dz0))
               * yumusak(0.14, 0.02, dz0))
        ince = fbm(x * 16.0, z * 13.0, s * 3.0, 3, 23) * 0.0042
        # dolgulu govde: bel seridinin ustunde ve altinda hafif siskinlik
        sis = 0.006 * math.sin(max(0.0, min(1.0, (z - 1.08) / 0.42)) * math.pi) * abs(s)
        # yanlarda genis, yavas, duzensiz dokum (iki yan farkli: siluet cetvelle cizilmis gibi durmasin)
        yan = 0.007 * fbm(z * 4.5, 3.0 + 2.0 * (1.0 if c >= 0 else -1.0), 0.0, 2, 67) * abs(c) ** 1.5
        d = dok * (0.35 + 0.65 * abs(s)) + (ger + yel + uc) * abs(s) + buz + ince + sis + yan + off
        nx, ny = c * 0.55, -s
        ln = math.sqrt(nx * nx + ny * ny) or 1.0
        # asili durus: hafif saga yatik, etek bir yanda biraz dusuk
        egim = 0.022 * (self.HOOK_Z - z)
        return (self.mx + x + nx / ln * d + egim, self.my + y + ny / ln * d, z - 0.012 * k * (x / 0.25))

    def kol_ekseni(self, sx, s):
        """Kol ekseni: omuzdan bilege, dirsekte hafif one ve ice kirik. s 0-1."""
        om = (sx * 0.214, 0.0, 1.672)
        bl = (sx * 0.292 + 0.012, 0.006, 1.055)
        x = om[0] + (bl[0] - om[0]) * s + sx * 0.016 * math.sin(s * math.pi)
        y = om[1] + (bl[1] - om[1]) * s - 0.022 * math.sin(min(1.0, s * 1.15) * math.pi) ** 2
        z = om[2] + (bl[2] - om[2]) * s
        return (x, y, z)

    def kol(self, sx, th, s, off=0.0):
        cx, cy, cz = self.kol_ekseni(sx, s)
        ra = 0.074 - 0.016 * s - 0.010 * yumusak(0.9, 1.0, s)        # x yonu
        rb = 0.058 - 0.008 * s - 0.006 * yumusak(0.9, 1.0, s)        # derinlik
        c, sn = math.cos(th), math.sin(th)
        # dirsekte ve bilek ustunde halka kirisiklari (korukluk), duzensiz
        yog = 0.35 + yumusak(0.30, 0.48, s) * yumusak(0.74, 0.56, s) * 1.0 + yumusak(0.78, 0.93, s) * 1.2
        kor = math.sin(s * 54.0 + 1.6 * math.sin(th + sx) + 2.5 * fbm(s * 7.0, th, sx, 2, 31)) * 0.0042 * yog
        ince = fbm(th * 2.5, s * 14.0, sx * 2.0, 3, 41) * 0.0035
        # lastikli kol agzinin ustunde kumas toplanir (boyuna buzgu)
        buz = math.sin(14.0 * th + 3.0 * fbm(c * 1.2, s * 20.0, sn * 1.2 + sx, 2, 45)) * 0.0028 * yumusak(0.84, 0.97, s)
        d = kor + ince + buz + off
        kap = math.sqrt(max(0.0, 1.0 - (1.0 - min(1.0, s / 0.07)) ** 2))      # omuz basi: yuvarlak kapanir (govdenin omzuna gomulur)
        ra, rb, d = ra * kap, rb * kap, d * kap
        egim = 0.022 * (self.HOOK_Z - cz)
        return (self.mx + cx + (ra + d) * c + egim, self.my + cy - (rb + d) * sn, cz - 0.004 * math.sin(th * 2.0 + s * 9.0) * yog * 0.4)


# ------------------------------------------------------------------ kapitone sisme mont (kurulum ve ana menu garaji ORTAK)
# Referans: kurye sisme montu. Yatay kapitone dilimler (dikiste yumusak cukur, arada siskin; her dilim farkli dolgunlukta ve
# dolgu agirlikla dilimin altina cokmus), dik yaka (ici astarli, ense etiketi ve aski ilmegi), ortada fermuar (bant, karsilikli
# disler, surgu, cekecek, iki yaninda dikis), egik fermuarli yan cepler (dudakli), lastikli orgu kol agizlari, lastikli etek bandi.
# RENK: gogus bandinin altindan etege kadar govde sirketin ANA rengi; omuz / gogus bandinin ustu, kollar ve yaka sirketin IKINCIL
# rengi (u237: eskiden sabit antrasitti; ikisi de notr gri cizilir, arayuz katmanlari boyar). Fermuar, orgu ve astar sabit koyu.
# Gercek marka logosu YOK: sol goguste (izleyicinin saginda) sirketin adi ve altinda kucuk ikinci satir arayuzde yazilir
# (yerlesim > yazilar: "mont" ve "mont_alt"; gogus armasi yok: armalar yalniz cantada). Mont duvar kancasina bir elbise
# askisiyla asili: omuzlar askida durur, kollar yanlardan sarkar.
# Ana menu garaji (ana_menu_garaj.py) bu dosyayi kendi ad alaninda calistirdigi icin AYNI fonksiyonu kullanir.
MONT_BANT_Z = 1.500                                                        # gogus bandinin alt kenari (ustu ikincil renk)
MONT_DIKIS = (1.095, 1.176, 1.257, 1.338, 1.419, 1.500, 1.581, 1.662)      # govdedeki yatay kapitone dikisleri (z)
MONT_AD = dict(sol=82.0, sag=50.0, alt=1.452, ust=1.492)                   # sirket adinin bolgesi (aci derece: buyuk aci izleyicinin solu)
MONT_AD_ALT = dict(sol=76.0, sag=56.0, alt=1.428, ust=1.446)               # altindaki kucuk satir


class SismeMont(Mont):
    """Mont'un yuzeyine kapitone siskinligi ekler: govdede MONT_DIKIS arasindaki her dilim, kolda esit aralikli dilimler disari
    kabarir; dikis hizasinda siskinlik sifirdir (cukur; kenari yumusak), dikise yakin ince burusukluk. Dilimler ayni kaliptan
    cikmis gibi durmasin diye her birinin dolgunlugu farkli (DOLGU), cevre boyunca da degisir; dolgu agirlikla dilimin altina
    coker (tepe noktasi ortanin altinda). En alttaki kisa dilim lastikli etek bandi (az dolgulu). Fermuarin iki yaninda siskinlik
    soner (fermuar kanali). Dikis, cep, fermuar ve baski yerleri ayni fonksiyondan gectigi icin yuzeyi izler."""
    PUF, PUF_KOL = 0.0145, 0.0095
    KOL_ILK, KOL_ADIM, KOL_SON = 0.09, 0.105, 0.93
    DOLGU = (0.40, 1.00, 0.84, 1.12, 0.90, 1.00, 0.94, 1.08, 0.88)          # govde dilimleri (alttan uste; ilki etek bandi; 5: sirket adinin dilimi)
    DOLGU_KOL = (0.92, 1.08, 0.86, 1.12, 0.95, 1.05, 0.88, 1.10)            # kol dilimleri (omuzdan bilege)

    @staticmethod
    def profil(t, cokme=1.0):
        """Dilimin kesiti (0-1): dikiste 0, arada 1. cokme < 1: tepe t = 0'a, > 1: t = 1'e yaklasir (dolgunun agirligi)."""
        s = max(0.0, math.sin(math.pi * max(0.0, min(1.0, t)) ** cokme))
        return 0.55 * s ** 0.6 + 0.45 * (1.0 - (1.0 - s) ** 2)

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
        sis = self.profil(t, 1.0 if i == 0 else 0.82)                          # z yukari: dolgu asagi coker (tepe ortanin altinda)
        guc = self.PUF * min(1.0, h / 0.081) * self.DOLGU[min(i, len(self.DOLGU) - 1)]
        c, s = math.cos(th), math.sin(th)
        duzensiz = 1.0 + 0.22 * fbm(c * 1.6, s * 1.6, i * 3.7, 2, 71)
        bur = 0.0017 * math.sin(th * 38.0 + i * 1.9 + 3.0 * fbm(c * 2.4, s * 2.4, i * 2.3, 2, 73)) * max(0.0, 1.0 - sis) ** 1.5
        da = abs((th - math.pi / 2 + math.pi) % (2 * math.pi) - math.pi)          # fermuara aci uzakligi (radyan)
        return (guc * sis * duzensiz + bur) * yumusak(0.012, 0.10, da)

    def govde(self, th, z, off=0.0):
        return Mont.govde(self, th, z, off + self.puf(th, z))

    def kol_puf(self, sx, th, s):
        if s > self.KOL_SON:
            return self.PUF_KOL * 0.4 * self.profil((s - self.KOL_SON) / (1.0 - self.KOL_SON))
        if s < self.KOL_ILK:
            f, i = s / self.KOL_ILK, -1
        else:
            t = (s - self.KOL_ILK) / self.KOL_ADIM
            i = int(math.floor(t))
            f = t - i
        dol = self.DOLGU_KOL[i % len(self.DOLGU_KOL)]
        # s asagi dogru artar: dolgu dilimin alt ucuna coker (cokme > 1)
        return self.PUF_KOL * dol * self.profil(f, 1.2) * (1.0 + 0.18 * fbm(math.cos(th) * 1.2, math.sin(th) * 1.2 + i * 3.1, sx * 1.0, 2, 77))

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
    """Kapitone sisme mont (bkz. yukaridaki aciklama). Gogus bandinin alti ANA, ustu + kollar + yaka IKINCIL renk (ikisi de notr
    gri naylon: katmanlar boyar); fermuarlar, orgu kol agizlari, astar ve etiket sabit."""
    M_ = SismeMont(mx, my)
    km = naylon((0.62, 0.62, 0.62))                               # boyanir: notr gri, ince parlak naylon (ANA ve IKINCIL parcalar)
    orgu = kumas('#17181B', 0.9, 520.0, 0.0)
    bant_m = kumas('#141518', 0.85, 700.0, 0.0)                   # fermuar bandi (sabit koyu)
    siyah_p = plastik('#0E0E10', 0.38)
    surgu = metal('#2A2C30', 0.32, 0.3)
    PI2 = 2 * math.pi
    NU, NH = 168, 144                                             # govde aginin ve dikis halkalarinin cevre bolumu
    zb = MONT_BANT_Z
    s = M_.sinirlar()
    ib = s.index(zb)
    z_alt, n_alt = _dilimli(s[:ib + 1], 11)
    z_ust, n_ust = _dilimli(s[ib:], 12)

    def ic_nokta(z):
        return (mx + 0.022 * (Mont.HOOK_Z - z), my, z)

    def normal(a, z):
        """Govde yuzeyinin (kivrimlar yumusatilmis) disa bakan normali: fermuar bandi / disleri yuzeye yatsin."""
        return tuple(yuzey_normal(lambda a_, z_: M_.govde(a_, z_), a, z, ic_nokta(z), 0.012))

    # govde: gogus bandinin alti (ANA) ve ustu (IKINCIL); iki ag ayni dikis halkasinda bulusur
    ana_boya(ag(lambda u, v: M_.govde(u * PI2, z_alt(v)), NU, n_alt, km, kapali_u=True, ad="Mont_govde", sub=1))
    iki_boya(ag(lambda u, v: M_.govde(u * PI2, z_ust(v)), NU, n_ust, km, kapali_u=True, ad="Mont_ust", sub=1))
    # kapitone dikisleri (cukurda ince iplik hatti) ve gogus bandinin birlesim biyesi (ikincil)
    for z in MONT_DIKIS:
        halka = [M_.govde(PI2 * i / float(NH), z, 0.0004) for i in range(NH)]
        if z < zb - 1e-6:
            ana_boya(yol_boru(halka, 0.0010, km, segs=5, kapali=True, ad="Mont_dikis"))
        else:
            iki_boya(yol_boru(halka, 0.0022 if abs(z - zb) < 1e-6 else 0.0010, km, segs=5, kapali=True, ad="Mont_dikis"))
    # etek bandi (en alttaki kisa dilim: lastikli, buzgulu; Mont.govde / SismeMont.puf): ustunde cift dikis, altta kivrilmis kenar
    ana_boya(yol_boru([M_.govde(PI2 * i / float(NH), MONT_DIKIS[0] - 0.008, 0.0003) for i in range(NH)], 0.0008, km, segs=5, kapali=True,
                      ad="Mont_dikis"))
    ana_boya(yol_boru([M_.govde(PI2 * i / float(NH), M_.Z0 + 0.003, 0.0008) for i in range(NH)], 0.0038, km, segs=6, kapali=True, ad="Mont_etek"))
    for sx in (-1, 1):
        # kollar (IKINCIL, kapitone), kol evi dikisi ve dilim dikisleri
        iki_boya(ag(lambda u, v, sx=sx: M_.kol(sx, u * PI2, v), 72, 96, km, kapali_u=True, ad="Mont_kol", sub=1))
        for n in range(9):
            sk = M_.KOL_ILK + n * M_.KOL_ADIM
            iki_boya(yol_boru([M_.kol(sx, PI2 * i / 48.0, sk, 0.0012 if n == 0 else 0.0004) for i in range(48)], 0.0018 if n == 0 else 0.0010,
                              km, segs=5, kapali=True, ad="Mont_dikis"))
        # lastikli orgu kol agzi (koyu; dikey fitilli, ortasi dar: lastik sikar)
        cz = M_.kol_ekseni(sx, 1.0)

        def manset(u, v, cz=cz):
            th = u * PI2
            r = 0.047 - 0.005 * math.sin(v * math.pi) + 0.0016 * math.cos(th * 36.0)
            return (mx + cz[0] + r * math.cos(th) + 0.022 * (Mont.HOOK_Z - cz[2]), my + cz[1] - r * 0.86 * math.sin(th), cz[2] + 0.012 - 0.062 * v)
        ag(manset, 144, 8, orgu, kapali_u=True, ad="Mont_manset")
        # egik fermuarli yan cep: dolgulu iki dudak (ANA), arada siyah bant ve disler, ustte surgu ve cekecek
        th_c = math.radians(90.0 - sx * 40.0)
        cep_az = [(th_c + math.radians(sx * 6.0) * i / 20.0, 1.305 - 0.16 * i / 20.0) for i in range(21)]
        cep = [M_.govde(a, z, 0.0016) for a, z in cep_az]
        cep_n = [normal(a, z) for a, z in cep_az]
        yol_serit(cep, lambda t: cep_n[min(len(cep_n) - 1, int(round(t * (len(cep_n) - 1))))], 0.0075, 0.0010, bant_m, ad="Mont_cep_bant")
        yol_tekrar(cep, lambda i: cep_n[i], 0.0030, (0.0014, 0.0042, 0.0012), siyah_p, "Mont_cep_dis", kayma=0.0005, alterne=0.0003)
        for kay in (-1, 1):
            dudak = []
            for i, p in enumerate(cep):
                tg = Vector(cep[min(len(cep) - 1, i + 1)]) - Vector(cep[max(0, i - 1)])
                yn = tg.cross(Vector(cep_n[i]))
                yn = yn.normalized() if yn.length > 1e-9 else Vector((1.0, 0.0, 0.0))
                dudak.append(tuple(Vector(p) + yn * (kay * 0.0062) + Vector(cep_n[i]) * 0.0004))
            ana_boya(yol_boru(dudak, 0.0026, km, segs=6, ad="Mont_cep_dudak", r_fn=lambda t: 0.35 + 0.65 * math.sin(max(0.0, min(1.0, t)) * math.pi) ** 0.35))
        cs = Vector(cep[1]) + Vector(cep_n[1]) * 0.0022
        box((0.0065, 0.0045, 0.0095), surgu, tuple(cs), bevel=0.001)
        boru((cs[0], cs[1] - 0.003, cs[2] - 0.003), (cs[0] + sx * 0.003, cs[1] - 0.005, cs[2] - 0.024), 0.0024, surgu, bevel=0.001, segs=8)
    # fermuar: siyah bant (etekten yakaya), karsilikli plastik disler (tek nesne), alt durdurucu, surgu ve sarkan cekecek;
    # bandin iki yaninda govdeye dikis hatti (altta ANA, bandin ustunde IKINCIL)
    zf0, zf1 = M_.Z0 + 0.006, M_.Z1 - 0.018
    ag(lambda u, v: M_.govde(math.radians(90.0 - 0.55 + 1.10 * u), zf0 + (zf1 - zf0) * v, 0.0012), 2, 96, bant_m, ad="Mont_fermuar_bant")
    hat = [M_.govde(math.pi / 2, zf0 + (zf1 - zf0) * i / 95.0, 0.0012) for i in range(96)]
    yol_tekrar(hat, lambda i: (0.0, -1.0, 0.0), 0.0032, (0.0017, 0.0050, 0.0014), siyah_p, "Mont_fermuar_dis", kayma=0.0002, alterne=0.0005)
    box((0.010, 0.004, 0.012), siyah_p, M_.govde(math.pi / 2, zf0 + 0.006, 0.0026), bevel=0.001)
    for sx in (-1, 1):
        a = math.radians(90.0 + sx * 3.4)
        for za, zc, boya_fn in ((zf0, zb, ana_boya), (zb, zf1, iki_boya)):
            boya_fn(yol_boru([M_.govde(a, za + (zc - za) * i / 47.0, 0.0004) for i in range(48)], 0.0009, km, segs=5, ad="Mont_dikis"))
    ck = M_.govde(math.pi / 2, zf1 - 0.012, 0.0036)
    box((0.009, 0.005, 0.013), surgu, ck, bevel=0.001)
    torus(0.0042, 0.0009, surgu, (ck[0], ck[1] - 0.0034, ck[2] - 0.0075), axis='Y', seg=16, rseg=6)
    yol_serit([(ck[0], ck[1] - 0.004, ck[2] - 0.010), (ck[0] + 0.002, ck[1] - 0.008, ck[2] - 0.026), (ck[0] + 0.003, ck[1] - 0.007, ck[2] - 0.044)],
              (0, -1, 0), 0.007, 0.0016, orgu, ad="Mont_cekme")
    box((0.009, 0.004, 0.014), siyah_p, (ck[0] + 0.003, ck[1] - 0.008, ck[2] - 0.050), bevel=0.0015)
    # baski yerleri (arayuz yazar; geometri eklenmez): sol goguste sirket adi, altinda kucuk satir (ANA katmanin isigiyla)
    A, B = MONT_AD, MONT_AD_ALT
    baski_yeri(YAZILAR, 'mont', lambda a, z: M_.govde(math.radians(a), z, 0.0010), A['sol'], A['sag'], A['alt'], A['ust'], 0)
    baski_yeri(YAZILAR, 'mont_alt', lambda a, z: M_.govde(math.radians(a), z, 0.0010), B['sol'], B['sag'], B['alt'], B['ust'], 0)

    # dik yaka (IKINCIL; ici gorunur, onu acik V, hafif cokuk) ve ici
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
    iki_boya(ag(yaka, 72, 10, km, ad="Mont_yaka", sub=1, kalinlik=0.008))

    # yaka ici: koyu polar astar (yakanin ic yuzunun 10.5 mm icinde: 8 mm'lik yaka kalinliginin onunde durur), ensede dokuma
    # etiket (yazisiz, iki ince cizgi) ve aski ilmegi; yakanin acik V'sinden gorunur
    def astar(u, v):
        p = yaka(0.10 + 0.80 * u, 0.05 + 0.88 * v)
        ex_, ey_ = mx + 0.022 * (Mont.HOOK_Z - p[2]), my + 0.004
        dx_, dy_ = p[0] - ex_, p[1] - ey_
        ln = math.hypot(dx_, dy_) or 1.0
        return (p[0] - dx_ / ln * 0.0105, p[1] - dy_ / ln * 0.0105, p[2])
    ag(astar, 48, 6, kumas('#2A2C31', 0.9, 520.0, 0.0), ad="Mont_astar")
    et = astar(0.5, 0.5)
    box((0.032, 0.0012, 0.020), kumas('#E6E2D8', 0.85, 700.0, 0.0), (et[0], et[1] - 0.0016, et[2]), bevel=0.0)
    for dz_ in (-0.004, 0.003):
        box((0.020, 0.0004, 0.0016), duz('#3A3C44', 0.8), (et[0], et[1] - 0.0024, et[2] + dz_), bevel=0.0)
    yol_serit(egri([(et[0] - 0.013, et[1] - 0.002, et[2] + 0.011), (et[0], et[1] - 0.007, et[2] + 0.021), (et[0] + 0.013, et[1] - 0.002, et[2] + 0.011)], 6),
              (0, -1, 0), 0.005, 0.0012, bant_m, ad="Mont_ilmek")
    # elbise askisi: omuzlarin icinde plastik kol (yaka acikligindan gorunur), yakadan cikip duvar kancasina takilan tel kanca.
    # Duvar kancasinin cubugu (aski_ciz) x = mx, y -0.06 .. -0.09, ustu z ~1.845: telin halkasi cubugun ustune oturur.
    aski_m = plastik('#1A1B1E', 0.45)
    tel = metal('#B9BDC3', 0.3)
    yol_boru(egri([(mx - Mont.ASKI_X, my, Mont.ASKI_Z), (mx - 0.08, my, 1.722), (mx, my + 0.012, 1.742), (mx + 0.08, my, 1.722),
                   (mx + Mont.ASKI_X, my, Mont.ASKI_Z)], 6), 0.006, aski_m, segs=8, ad="Aski_kol")
    Rk, yk = 0.017, -0.078
    zk = 1.848 - Rk
    kanca = [(mx, my + 0.012, 1.742), (mx, my + 0.020, 1.772), (mx + 0.004, yk, 1.800)]
    for i in range(14):
        a = math.radians(-60.0 + 265.0 * i / 13.0)
        kanca.append((mx + Rk * math.cos(a), yk, zk + Rk * math.sin(a)))
    yol_boru(egri(kanca, 3), 0.0022, tel, segs=7, ad="Aski_kanca")


# ------------------------------------------------------------------ askidaki yol kaski (u358)
# u358: referans fotograftaki yol kaski (kurye markasinin kalip ici bisiklet kaski; yandan, onu solda). Uzun damla kabuk (~27 cm boy,
# ~21 cm en, ~15 cm kabuk yuksekligi), mat yuzey; onu alcak ve yuvarlak, arkasi geriye ve hafif yukari iki kuyruk kaburgasina
# uzanir (aralarinda derin arka oluk). Tepede arkaya dogru birbirine yaklasan 4 uzun oluk, her yanda 3 yaprak bicimli yan
# delik, arkada orta dikey kaburganin iki yaninda iki aciklik, alinda iki kucuk delik: deliklerden siyah kopuk (EPS) gorunur.
# On yan delikte iki kucuk koyu gri lastik; onde asagi-ileri egik siyah mat siperlik, siperlikten geriye alt kenar boyunca ince
# siyah serit; arkada kabugun altinda siyah ayar carki ve besigi; altta sarkan siyah naylon kayislar ve toka.
# KABUK SIRKET ANA RENGI (ANA, boyanir('kask')); siperlik, serit, cark, kayislar, kopuk sabit koyu. Yandaki beyaz egik yazi
# render'a girmez: YAZILAR > 'kask' (arayuz sirket adini yazar; UiAnaMenuTakvim.cs > AmgMontYaziBoya beyaza boyar).
# Kask kancanin cubuguna, duvar tarafindaki ust yan deliginden takilidir (cubuk kabugun icinde kalir, kameraya gorunmez); tepe
# kameraya hafif doner, onu biraz asagida. Yerel eksenler: x arka (+) / on (-), y duvar (+) / kamera (-), z yukari; dunyaya
# KASK_MERKEZ + KASK_DONUS ile (kurulum_kask_yama.py'deki KASK_* bu olculere gore: degisirse orayi da guncelle).
KASK_MERKEZ = (-2.205, -0.128, 1.780)      # kabugun merkezi (kenar duzleminin biraz ustu; dunya)
KASK_DONUS = (0.05, -0.08, 0.0)            # Euler XYZ (rad): tepe kameraya, on asagi
# u358b: ilk render'da kabuk kubbe gibi yuvarlak, delikler ince yariklardi. Simdi yan gorunuste uzun, alcak damla (kabuk boy:yukseklik
# ~1,75): onu alcak ve siperlige dogru asagi iner, tepe cizgisi ondan ~%40'ta en yuksege cikar, sonra geriye ve hafif yukari iki
# belirgin kuyruk kaburgasina supurulur (arkayi asar; yandan en yuksek gorunen sivri uc), ense alti iceri cekik. Delikler buyuk
# yaprak acikliklar (en genis yerde ~3-4 cm, aralarindaki kaburgalar ~1,5-2 cm; yanin ~%35'i acik), kaburgalar pahli kabarik.
KASK_OLCU = dict(on=0.120, arka=0.114, en=0.104, boy=0.121,
                 on_dusus=0.030,     # onun tepesi siperlige dogru alcalir (m)
                 kuyruk=0.056,       # arka ust kisim geriye supurulur (m)
                 kuyruk_z=0.022,     # ... ve hafif yukari
                 ense=0.022,         # arka alt kisim (ense) iceri cekilir
                 yuzgec=0.020,       # iki kuyruk kaburgasinin (yuzgec) ucu geriye / yukari ek uzama
                 kaburga=0.075,      # delik kenarinin iceri pahi (yaricap orani): kaburgalar kabarik gorunur
                 pah=0.060)          # pahin genisligi (radyan)
KASK_KOPUK = 0.017                         # kopugun (ic kabuk) dis yuzeyden derinligi
# delikler (a0, b0, Lb, Wa, egim): a = x ekseni cevresindeki yan aci (0 tepe, + duvar tarafi), b = boyuna aci (- on, + arka);
# merkez cizgisi a = a0 + egim * s (s = (b - b0) / Lb, -1..1); yari en Wa * (1 - s^2)^0.55 * (1 + 0.25 s): yaprak, arkaya dolgun.
# Iki yanda simetrik (a0 ve egim isaret degistirir); egim < 0: arkaya dogru tepeye yaklasir (kaburgalar kuyruga toplanir). Yazi
# yeri (KASK_YAZI) alt siradaki iki deligin arasindaki dolu kaburgada kalmali.
KASK_DELIKLER = (
    (0.16, -0.05, 0.66, 0.075, -0.07),     # tepe, ic oluk (arkaya dogru ortaya yaklasir)
    (0.52, -0.02, 0.64, 0.110, -0.20),     # tepe, dis oluk
    (0.93, 0.12, 0.52, 0.165, -0.12),      # ust yan buyuk delik (duvar tarafindakinden kanca gecer)
    (1.40, -0.50, 0.38, 0.120, -0.10),     # alt on yan (iki lastik bunun icinde)
    (1.30, 0.74, 0.32, 0.140, -0.22),      # alt arka yan
    (0.62, 1.20, 0.24, 0.200, 0.0),        # arka: orta dikey kaburganin iki yani
    (0.36, -1.02, 0.20, 0.085, 0.0),       # alin
)
KASK_YAZI = dict(sol=-0.04, sag=0.38, alt=-1.42, ust=-1.20, egim=0.32, b_orta=0.17)   # kamera yani (a < 0); arkaya dogru yukselir


def kask_R():
    return _rot_matris(KASK_DONUS)


def kask_dunya(p, R=None):
    """Kaskin yerel noktasi -> dunya."""
    R = R or kask_R()
    c = KASK_MERKEZ
    return tuple(c[i] + R[i][0] * p[0] + R[i][1] * p[1] + R[i][2] * p[2] for i in range(3))


def kask_yon(th, fi):
    """Kutupsal yon (th: z cevresinde, 0 arka (+x), pi on; fi: tepeden aci) -> birim vektor."""
    return (math.sin(fi) * math.cos(th), math.sin(fi) * math.sin(th), math.cos(fi))


def kask_ab_yon(a, b):
    """(a, b) delik koordinati -> birim yon."""
    return (math.sin(b), math.cos(b) * math.sin(a), math.cos(b) * math.cos(a))


def kask_ab(d):
    """Birim yon -> (a, b)."""
    return (math.atan2(d[1], d[2]), math.asin(max(-1.0, min(1.0, d[0]))))


def kask_kenar_fi(th):
    """Kabugun alt kenarinin tepeden acisi: onde ~95 derece, yanda ~98, arkada ense icin ~103."""
    c = math.cos(th)
    return 1.71 - 0.05 * max(0.0, -c) + 0.09 * max(0.0, c) ** 2


def kask_delik_mesafe(a, b):
    """En yakin deligin kenarina isaretli uzaklik (radyan; icte eksi)."""
    en_az = 9.0
    for a0, b0, Lb, Wa, eg in KASK_DELIKLER:
        for sx in (-1.0, 1.0):
            s = (b - b0) / Lb
            ac = sx * a0 + sx * eg * s
            if abs(s) >= 1.0:
                m = math.hypot((abs(s) - 1.0) * Lb, a - (sx * a0 + sx * eg * (1.0 if s > 0 else -1.0)))
            else:
                h = Wa * (1.0 - s * s) ** 0.55 * (1.0 + 0.25 * s)
                m = abs(a - ac) - h
            en_az = min(en_az, m)
    return en_az


def kask_yuzgec(d):
    """Iki kuyruk kaburgasinin (yuzgec) agirligi 0-1: arkada, ustte, ortadan ~+-0.33 rad yanda."""
    a, _ = kask_ab(d)
    return yumusak(0.25, 0.90, d[0]) * yumusak(0.05, 0.50, d[2]) * math.exp(-((abs(a) - 0.33) / 0.12) ** 2)


def kask_kabartma(d):
    """Kabugun yuzey oyma ve kabarmalari (yaricap carpani): deliklerin kenari pahli iceri iner (aradaki boyuna kaburgalar kabarik),
    arkada iki kuyruk kaburgasi kalkar, aralarinda derin arka oluk (en arkada orta dikey kaburgaya iner)."""
    a, b = kask_ab(d)
    O = KASK_OLCU
    m = kask_delik_mesafe(a, b)
    k = -O['kaburga'] * (1.0 - yumusak(0.0, O['pah'], max(0.0, m))) ** 1.5
    arka = yumusak(0.30, 0.95, d[0])
    ust = yumusak(0.05, 0.55, d[2])
    k += 0.060 * kask_yuzgec(d)                                                   # kuyruk kaburgalari
    k -= 0.070 * arka * ust * math.exp(-(a / 0.13) ** 2)                         # aralarindaki oluk
    return k


def kask_kabuk(d, off=0.0, oyuk=True):
    """Kabugun yerel noktasi (d birim yon). Taban elipsoid; onu alcalir (siperlige dogru), arka ust kismi geriye ve hafif yukari
    supurulur (kuyruk), ense alti iceri cekilir, arka daralir (damla). off: yuzeyden disari (+) / iceri (-) uzaklik (metre;
    yaklasik normal boyunca). oyuk=False: deliksiz / kaburgasiz yuzey (kopuk; ayni siluet)."""
    dx, dy, dz = d
    O = KASK_OLCU
    ax = O['arka'] if dx > 0 else O['on']
    ay = O['en'] * (1.0 - 0.30 * max(0.0, dx) ** 2)
    k = 1.0 + (kask_kabartma(d) if oyuk else 0.0)
    x, y, z = ax * dx * k, ay * dy * k, O['boy'] * dz * k
    h = max(0.0, dz)
    if dx < 0:
        z -= O['on_dusus'] * (-dx) ** 1.6 * h ** 0.8                              # on alcak, siperlige iner
    else:
        x += O['kuyruk'] * dx ** 1.2 * h ** 1.1                                    # kuyruk geriye
        z += O['kuyruk_z'] * dx ** 2.0 * h                                         # ... ve hafif yukari
        x -= O['ense'] * dx ** 2 * min(1.0, max(0.0, 0.40 - dz) / 0.40)            # ense iceri
    if oyuk:
        w = kask_yuzgec(d)
        x += O['yuzgec'] * w
        z += 0.35 * O['yuzgec'] * w
    r = math.sqrt(x * x + y * y + z * z)
    s = 1.0 + off / max(1e-6, r)
    return (x * s, y * s, z * s)


def kask_ab_nokta(a, b, off=0.0):
    return kask_kabuk(kask_ab_yon(a, b), off)


def _kask_kubbe(fn, nu, nv, mat, ad, sil=None, sub=1, kalinlik=0.0, kenar=None):
    """Tepesi tek kose (ucgen yelpaze), alti acik kubbe ag: fn(u, v) -> dunya noktasi (u 0-1 cevre, v 0 tepe - 1 kenar).
    sil(u, v): yuzun ortasi o noktadaysa yuz konmaz (delik). Bagsiz koseler silinir. kenar(u, v) -> dunya noktasi: deligin
    kenarindaki koseler (alt kenar halkasi haric) bununla deligin duzgun hattina oturtulur (izgara basamagi kalmaz)."""
    bm = bmesh.new()
    tepe = bm.verts.new(fn(0.0, 0.0))
    hal = [[bm.verts.new(fn(i / float(nu), j / float(nv))) for i in range(nu)] for j in range(1, nv + 1)]
    uv = {}
    for j in range(nv):
        for i in range(nu):
            uv[hal[j][i]] = (i / float(nu), (j + 1) / float(nv))
    for i in range(nu):
        if sil is None or not sil((i + 0.5) / nu, 0.5 / nv):
            bm.faces.new((tepe, hal[0][i], hal[0][(i + 1) % nu]))
    for j in range(nv - 1):
        for i in range(nu):
            i2 = (i + 1) % nu
            if sil is not None and sil((i + 0.5) / nu, (j + 1.5) / nv):
                continue
            bm.faces.new((hal[j][i], hal[j + 1][i], hal[j + 1][i2], hal[j][i2]))
    bos = [v for v in bm.verts if not v.link_faces]
    if bos:
        bmesh.ops.delete(bm, geom=bos, context='VERTS')
    if kenar is not None:
        for v in bm.verts:
            k = uv.get(v)
            if k is None or k[1] >= 1.0 or not any(e.is_boundary for e in v.link_edges):
                continue
            v.co = kenar(k[0], k[1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ob = _finish_hud(bm, ad, mat, (0, 0, 0), (0, 0, 0), 0.0, 2, sub, False)
    if kalinlik > 0:
        try:
            s = ob.modifiers.new("Kalinlik", 'SOLIDIFY')
            s.thickness = kalinlik
            s.offset = -1.0
        except Exception as e:
            log("solidify yok:", e)
    return ob


def kask_ciz():
    """u358: referans fotograftaki yol kaski (bkz. bolum basi). Butun nesneler OBJS'e (aski_ciz MK_KASK'a toplar); kabuk ANA."""
    R = kask_R()
    W = lambda p: kask_dunya(p, R)
    kabuk_m = boyanir('kask')
    kopuk = plastik('#1A1A1A', 0.92)
    kopuk_kenar = plastik('#2E2F31', 0.88)
    siyah = plastik('#151516', 0.62)
    lastik = plastik('#3A3B3F', 0.72)
    kayis = kumas('#18191C', 0.9, 520.0, 0.0)

    def kubbe_yon(u, v):
        th = 2.0 * math.pi * u
        return kask_yon(th, kask_kenar_fi(th) * v)

    def delik_mi(u, v):
        a, b = kask_ab(kubbe_yon(u, v))
        return kask_delik_mesafe(a, b) < 0.0

    def delik_kenari(u, v):
        """Deligin kenarindaki kose: (a, b) uzayinda uzaklik alaninin egimiyle deligin hattina (mesafe 0) indirilir."""
        a, b = kask_ab(kubbe_yon(u, v))
        e = 1e-4
        for _ in range(4):
            m = kask_delik_mesafe(a, b)
            ga = (kask_delik_mesafe(a + e, b) - kask_delik_mesafe(a - e, b)) / (2 * e)
            gb = (kask_delik_mesafe(a, b + e) - kask_delik_mesafe(a, b - e)) / (2 * e)
            g2 = ga * ga + gb * gb
            if g2 < 1e-8 or abs(m) < 1e-5:
                break
            a, b = a - m * ga / g2, b - m * gb / g2
        return W(kask_kabuk(kask_ab_yon(a, b)))

    # kabuk (delikli, ince; ANA) ve icindeki siyah kopuk (deliksiz; deliklerden gorunur)
    ana_boya(_kask_kubbe(lambda u, v: W(kask_kabuk(kubbe_yon(u, v))), 200, 60, kabuk_m, "Kask_kabuk", sil=delik_mi, sub=1,
                         kalinlik=0.004, kenar=delik_kenari))
    _kask_kubbe(lambda u, v: W(kask_kabuk(kubbe_yon(u, v), -KASK_KOPUK, oyuk=False)), 72, 20, kopuk, "Kask_kopuk", sub=1, kalinlik=0.008)
    # alt kenar: kabukla kopuk arasini kapatan gri kopuk bant (arkadan ve alttan gorunur)
    def kenar(u, v):
        d = kask_yon(2 * math.pi * u, kask_kenar_fi(2 * math.pi * u))
        p0, p1 = kask_kabuk(d, -0.001), kask_kabuk(d, -KASK_KOPUK, oyuk=False)
        return W(tuple(p0[i] + (p1[i] - p0[i]) * v for i in range(3)))
    ag(kenar, 200, 2, kopuk_kenar, kapali_u=True, ad="Kask_kenar")

    # on yan delikteki iki kucuk lastik (iki yanda)
    a0, b0, Lb, Wa, eg = KASK_DELIKLER[3]
    for sx in (-1.0, 1.0):
        for db in (-0.07, 0.06):
            b = b0 + db
            ac = sx * a0 + sx * eg * (db / Lb)
            pts = [W(kask_ab_nokta(ac + sx * t * 0.07, b, -0.004)) for t in (-1.0, -0.33, 0.33, 1.0)]
            yol_boru(pts, 0.0034, lastik, segs=8, ad="Kask_lastik", yassi=0.55)

    # siperlik: onde, kenarin ~2,5 cm ustunden asagi-ileri egik; ortasi sivri ve sirtli, yanlara inceler
    def siperlik(u, v):
        th = math.pi + (u - 0.5) * 2.3
        w = (u - 0.5) * 2.0                                   # -1 .. 1
        fi = kask_kenar_fi(th) - 0.20 + 0.10 * abs(w) ** 1.5
        p = kask_kabuk(kask_yon(th, fi), 0.0022)
        L = 0.006 + 0.040 * max(0.0, math.cos(w * math.pi / 2)) ** 0.8
        ileri = (math.cos(th), math.sin(th))
        x = p[0] + v * L * 0.86 * ileri[0]
        y = p[1] + v * L * 0.86 * ileri[1]
        z = p[2] - v * L * 0.50 + 0.004 * math.sin(v * math.pi) + 0.004 * v * math.exp(-(w / 0.22) ** 2)
        return W((x, y, z))
    ag(siperlik, 40, 8, siyah, ad="Kask_siperlik", sub=1, kalinlik=0.003)
    # alt kenar boyunca siyah serit: siperligin ucundan geriye (yanda), siperlige yakin genis
    for sx in (-1.0, 1.0):
        def serit(u, v, sx=sx):
            th = math.pi - sx * (1.05 + u * 1.10)
            h = 0.10 - 0.045 * u
            return W(kask_kabuk(kask_yon(th, kask_kenar_fi(th) - 0.006 - h * v), 0.0016, oyuk=False))
        ag(serit, 36, 2, siyah, ad="Kask_serit", kalinlik=0.0015)

    # arka: kabugun altinda ayar besigi (ensenin cevresinde yay) ve ortada cark, besikten kabuga kisa kollar
    z_b = kask_kabuk(kask_yon(0.0, kask_kenar_fi(0.0)))[2] - 0.026
    besik = []
    for i in range(25):
        th = -1.25 + 2.5 * i / 24.0
        p = kask_kabuk(kask_yon(th, math.pi / 2), -0.010, oyuk=False)
        besik.append(W((p[0] * 0.80, p[1] * 0.86, z_b + 0.010 * (1.0 - math.cos(th)))))
    def besik_disa(t):                                        # serit eni dikey: kalinlik yonu disa (yatay)
        th = -1.25 + 2.5 * t
        return tuple(R[i][0] * math.cos(th) + R[i][1] * math.sin(th) for i in range(3))
    yol_serit(besik, besik_disa, 0.013, 0.003, siyah, ad="Kask_besik")
    pc = kask_kabuk(kask_yon(0.0, math.pi / 2), -0.010, oyuk=False)
    cark_m = W((pc[0] * 0.80 + 0.008, 0.0, z_b - 0.002))
    cyl(0.016, 0.012, siyah, cark_m, rot=KASK_DONUS, axis='X', bevel=0.002, segs=24)
    cyl(0.011, 0.004, plastik('#232427', 0.5), W((pc[0] * 0.80 + 0.015, 0.0, z_b - 0.002)), rot=KASK_DONUS, axis='X', bevel=0.001, segs=20)
    for th in (-0.85, 0.85):
        p = kask_kabuk(kask_yon(th, math.pi / 2), -0.010, oyuk=False)
        q = kask_kabuk(kask_yon(th, kask_kenar_fi(th) - 0.10), -KASK_KOPUK - 0.002, oyuk=False)
        yol_boru([W((p[0] * 0.80, p[1] * 0.86, z_b + 0.010 * (1.0 - math.cos(th)))), W(q)], 0.0035, siyah, segs=6, ad="Kask_besik_kol", yassi=0.5)

    # kayislar: her yanda onden ve arkadan inen iki kol, kulak altinda ayiricida birlesir, iki yanin kayisi altta tokada bulusur
    z_k = kask_kabuk(kask_yon(math.pi / 2, kask_kenar_fi(math.pi / 2)))[2]
    toka = (-0.012, 0.0, z_k - 0.150)
    for sy in (-1.0, 1.0):
        th_on, th_arka = (math.pi - 0.95) * sy, 0.78 * sy
        on = kask_kabuk(kask_yon(th_on, kask_kenar_fi(th_on) - 0.03), -KASK_KOPUK - 0.003, oyuk=False)
        ar = kask_kabuk(kask_yon(th_arka, kask_kenar_fi(th_arka) - 0.03), -KASK_KOPUK - 0.003, oyuk=False)
        ayr = (-0.030 + 0.004 * sy, sy * 0.080, z_k - 0.072)
        yuz = (0.0, -1.0, 0.0) if sy < 0 else (0.0, 1.0, 0.0)
        for bas in (on, ar):
            orta = ((bas[0] + ayr[0]) / 2.0, (bas[1] + ayr[1]) / 2.0 + sy * 0.004, (bas[2] + ayr[2]) / 2.0 - 0.006)
            yol_serit(egri([W(bas), W(orta), W(ayr)], 6), yuz, 0.012, 0.0014, kayis, ad="Kask_kayis")
        alt = (toka[0] + 0.002 * sy, sy * 0.020, toka[2] + 0.004)
        yol_serit(egri([W(ayr), W(((ayr[0] + alt[0]) / 2.0, sy * 0.060, (ayr[2] + alt[2]) / 2.0)), W(alt)], 6), yuz, 0.014, 0.0015, kayis,
                  ad="Kask_kayis")
        c = W(ayr)                                            # kayis ayirici
        kutu(c[0] - 0.006, c[0] + 0.006, c[1] - 0.003, c[1] + 0.003, c[2] - 0.011, c[2] + 0.011, siyah, bevel=0.0015)
    tc = W(toka)
    kutu(tc[0] - 0.011, tc[0] + 0.011, tc[1] - 0.022, tc[1] + 0.004, tc[2] - 0.007, tc[2] + 0.007, siyah, bevel=0.002)      # erkek
    kutu(tc[0] - 0.010, tc[0] + 0.010, tc[1] + 0.004, tc[1] + 0.020, tc[2] - 0.006, tc[2] + 0.006, plastik('#202124', 0.55), bevel=0.002)

    # yandaki sirket adi (kamera yani; arayuz beyaz egik yazar): delikler arasindaki dolu bantta, arkaya dogru yukselir
    Y = KASK_YAZI
    baski_yeri(YAZILAR, 'kask', lambda h, d: W(kask_ab_nokta(d + Y['egim'] * (h - Y['b_orta']), h, 0.0012)),
               Y['sol'], Y['sag'], Y['alt'], Y['ust'], 0)


def aski_ciz():
    """Duvarda ahsap aski (uc dovme kanca, vidali). Ortadakinde kurye montu, sagdakinde bisiklet kaski, soldakinde anahtarlik."""
    tah = ahsap('#4A2E18', '#8A5A30', 0.5, 'X', 12.0, 0.2)
    kutu(-3.02, -2.08, -0.022, 0.0, 1.80, 1.89, tah, bevel=0.007, seg=3)
    kanca = metal('#6E7176', 0.42)
    for x in (-2.96, -2.14):               # aski tahtasinin vidalari
        cyl(0.007, 0.004, metal('#B9A56A', 0.35), (x, -0.023, 1.845), axis='Y', bevel=0.001, segs=14)
        box((0.011, 0.001, 0.0016), duz('#3A3320', 0.6), (x, -0.0252, 1.845), rot=(0, 0.6, 0), bevel=0.0)
    for x in (-2.87, -2.62, -2.22):        # kanca: taban plakasi + yukari kivrilan cubuk + top uc
        box((0.03, 0.004, 0.05), kanca, (x, -0.024, 1.842), bevel=0.0015)
        yol_boru(egri([(x, -0.026, 1.852), (x, -0.06, 1.838), (x, -0.088, 1.84), (x, -0.098, 1.862)], 6), 0.0055, kanca, segs=10, ad="Kanca")
        sph(0.009, kanca, (x, -0.099, 1.866))
    n_mont = len(OBJS)
    POZ['mont'], _ = kok_cift("Ks_mont", (-2.62, -0.09, 1.846))       # kanca: "mont" etkilesiminde bu nokta cevresinde sallanir
    mont_ciz(-2.62, -0.115)
    kok_kapat()
    GRUP['mont'] = list(OBJS[n_mont:])
    n_kask = len(OBJS)
    kask_ciz()                             # u358: yol kaski (KASK_MERKEZ / KASK_DONUS); kabugu sirket ana rengi
    MK_KASK[:] = list(OBJS[n_kask:])
    # anahtarlik: halka, uc anahtar, kucuk deri etiket
    torus(0.016, 0.0014, kanca, (-2.87, -0.09, 1.822), axis='Y', seg=28, rseg=8)
    pir = metal('#B9A56A', 0.35)
    for i, a in enumerate((-0.28, 0.08, 0.42)):
        kok_ac("Ks_anahtar", (-2.87 + a * 0.028, -0.092 - i * 0.003, 1.806), (0, a, 0))
        cyl(0.0085, 0.0018, pir, (0, 0, 0), axis='Y', bevel=0.0005, segs=18)
        box((0.006, 0.0018, 0.034), pir, (0, 0, -0.024), bevel=0.0005)
        for k in range(3):
            box((0.004, 0.0018, 0.003), pir, (0.004, 0, -0.022 - k * 0.006), bevel=0.0)
        kok_kapat()
    box((0.018, 0.003, 0.03), _mat(('deri_etiket',), "Ks_deri_etiket", '#7A3F1E', 0.55, None), (-2.853, -0.097, 1.79), rot=(0, -0.3, 0), bevel=0.0015)


# ------------------------------------------------------------------ teslimat cantasi
class Canta:
    """Yumusak termal teslimat cantasinin (sirt cantasi) yuzeyi: yuvarlak koseli kutu kesitli kumas govde; yuzler hafif sisik
    (ici kopuk levha + kumas), alt kenar yumusakca iceri doner, ust kenar tepeye yuvarlanir; tepe hafif kubbeli. Kesit cevre
    uzunluguyla parametrelenir (u 0-1): u = 0 sag yanin ortasi (+x), sonra on yuz (-y), sol yan, arka. v 0 (dip) - 1 (ust kenar)."""
    A, B, R, H = 0.205, 0.172, 0.045, 0.43
    MERKEZ = (0.0, 0.0, 0.22)

    def kesit(self, u, a, b):
        """-> (x, y, nx, ny, yuz): yuz = yuz ortasinda 1, koseye dogru 0 (sisme agirligi)."""
        r = self.R
        la, lb, lk = 2 * (a - r), 2 * (b - r), r * math.pi / 2
        top = 2 * la + 2 * lb + 4 * lk
        s = (u % 1.0) * top
        if s < lb / 2:
            return a, -s, 1.0, 0.0, 1.0 - (s / (lb / 2)) ** 2
        s -= lb / 2
        if s < lk:
            f = s / r
            return a - r + r * math.cos(f), -(b - r) - r * math.sin(f), math.cos(f), -math.sin(f), 0.0
        s -= lk
        if s < la:
            x = (a - r) - s
            return x, -b, 0.0, -1.0, 1.0 - (x / (a - r)) ** 2
        s -= la
        if s < lk:
            f = s / r
            return -(a - r) - r * math.sin(f), -(b - r) - r * math.cos(f), -math.sin(f), -math.cos(f), 0.0
        s -= lk
        if s < lb:
            y = -(b - r) + s
            return -a, y, -1.0, 0.0, 1.0 - (y / (b - r)) ** 2
        s -= lb
        if s < lk:
            f = s / r
            return -(a - r) - r * math.cos(f), (b - r) + r * math.sin(f), -math.cos(f), math.sin(f), 0.0
        s -= lk
        if s < la:
            x = -(a - r) + s
            return x, b, 0.0, 1.0, 1.0 - (x / (a - r)) ** 2
        s -= la
        if s < lk:
            f = s / r
            return (a - r) + r * math.sin(f), (b - r) + r * math.cos(f), math.sin(f), math.cos(f), 0.0
        s -= lk
        y = (b - r) - s
        return a, y, 1.0, 0.0, 1.0 - (y / (b - r)) ** 2

    def cevre(self):
        return 4 * (self.A - self.R) + 4 * (self.B - self.R) + 2 * math.pi * self.R

    def koseler(self):
        """Dort dikey kosenin (yay ortalarinin) u'lari: on-sag, on-sol, arka-sol, arka-sag."""
        la, lb, lk = 2 * (self.A - self.R), 2 * (self.B - self.R), self.R * math.pi / 2
        top = self.cevre()
        return [(lb / 2 + lk / 2) / top, (lb / 2 + lk + la + lk / 2) / top, (lb / 2 + 2 * lk + la + lb + lk / 2) / top,
                (lb / 2 + 3 * lk + 2 * la + lb + lk / 2) / top]

    def u_on(self, x):
        """On yuzde (x; |x| <= A - R) noktasinin u'su."""
        return ((self.B - self.R) + self.R * math.pi / 2 + (self.A - self.R) - x) / self.cevre()

    def u_sag(self, y):
        """Sag yan yuzde (y; y < 0 one dogru) noktasinin u'su."""
        return (-y / self.cevre()) % 1.0

    def u_arka(self, x):
        """Arka yuzde (x) noktasinin u'su."""
        la, lb, lk = 2 * (self.A - self.R), 2 * (self.B - self.R), self.R * math.pi / 2
        return (lb / 2 + 3 * lk + la + lb + (x + (self.A - self.R))) / self.cevre()

    def v_z(self, z):
        return (z - 0.004) / self.H

    def govde(self, u, v, off=0.0):
        x, y, nx, ny, yuz = self.kesit(u, self.A, self.B)
        vv = max(0.0, min(1.0, v))
        sis = 0.012 * max(0.0, yuz) ** 0.7 * math.sin(vv * math.pi) ** 0.7
        alt = -0.010 * (1.0 - yumusak(0.0, 0.07, vv)) ** 2           # dip kenari yumusakca iceri doner
        ust = -0.007 * yumusak(0.93, 1.0, vv) ** 2                    # ust kenar tepeye yuvarlanir
        kir = fbm(u * 9.0, vv * 5.0, 0.0, 3, 61) * 0.0025 + \
            math.sin(vv * 46.0 + 3.0 * fbm(u * 12.0, vv * 2.0, 0.0, 2, 63)) * 0.0010 * yumusak(0.35, 0.0, vv)
        d = sis + alt + ust + kir + off
        return (x + nx * d, y + ny * d, 0.004 + self.H * vv)

    def tepe(self, u, r, off=0.0):
        """Tepe: r = 1 ust kenar (govde(u, 1) ile ayni nokta), r = 0 orta; kenarda dik inen yumusak kubbe."""
        p = self.govde(u, 1.0)
        k = max(0.0, min(1.0, r))
        kub = 0.020 * (1.0 - k * k) ** 0.6
        kir = fbm(p[0] * 9.0 * k, p[1] * 9.0 * k, 3.1, 2, 73) * 0.002 * (1.0 - k)
        return (p[0] * k, p[1] * k, p[2] + kub + kir + off)

    def tepe_xy(self, x, y, off=0.0):
        """Tepede (x, y) noktasinin ustu (+ off yukari)."""
        aci = math.atan2(y, x)
        en_iyi, bu = 9.0, 0.0
        for i in range(720):
            uu = i / 720.0
            p = self.govde(uu, 1.0)
            fark = abs((math.atan2(p[1], p[0]) - aci + math.pi) % (2 * math.pi) - math.pi)
            if fark < en_iyi:
                en_iyi, bu = fark, uu
        p = self.govde(bu, 1.0)
        r = math.hypot(x, y) / max(1e-6, math.hypot(p[0], p[1]))
        q = self.tepe(bu, r)
        return (x, y, q[2] + off)

    def on(self, x, z, off=0.0):
        return self.govde(self.u_on(x), self.v_z(z), off)

    def yan(self, y, z, off=0.0):
        return self.govde(self.u_sag(y), self.v_z(z), off)


def yuzey_normal(fn, u, v, merkez, eps=1e-3):
    """fn(u, v) yuzeyinin disa bakan birim normali (sonlu fark; ic nokta 'merkez'e gore yon secilir)."""
    p = Vector(fn(u, v))
    n = (Vector(fn(u + eps, v)) - Vector(fn(u - eps, v))).cross(Vector(fn(u, v + eps)) - Vector(fn(u, v - eps)))
    if n.length < 1e-12:
        n = p - Vector(merkez)
    n.normalize()
    if n.dot(p - Vector(merkez)) < 0:
        n = -n
    return n


def yuzey_ust(fn, d, merkez):
    """fn yuzeyini normali boyunca d kadar disari kaydirir (serit, baski, fermuar yuzeyi izlesin)."""
    def g(u, v):
        return tuple(Vector(fn(u, v)) + yuzey_normal(fn, u, v, merkez) * d)
    return g


CANTA_IC_KOLI_Z = 0.19      # cantanin icindeki kolinin tabani (m); ustu agiz hizasinda, acikken kolinin ustu gorunur (kurulum ekraniyla ayni; 0.10 denendi: ana menude koli kayboldu)


def canta_ciz():
    """Termal teslimat cantasi (yerde, masanin sag onunde; referans: yumusak kumas kup sirt cantasi). Govde ve tepe ANA renk
    mat naylon (ince orgu kabartmasi, hafif sisik paneller, yumusak kenarlar, dipte toz). Onde: ustte koyu gri bant (tepeye
    doner) ve altinda siyah dokuma serit; ortada sirket armasi (IKINCIL baski; harfi arayuz yazar: yerlesim.json > armalar);
    altta yatay fermuarli cep (dikisli, cekme ucu sagda). Sag yan: kosedeki kapak fermuari (on kose, ust kenar, arka kose; iki
    surgu), ustte fermuarli yan cep, ortada arma. Tepede iki siyah dokuma tutamak; arkada dolgulu omuz askilari, sag alt kosede
    merdiven toka ve yere sarkan kayis ucu; on ve yan alt koselerde metal kuscuk delikleri. Kenarlarda siyah biye.
    KAPAK (etkilesim 'canta'): tepe, tepedeki bant parcasi ve dikisi, iki tutamak ve kapagin folyo astari ayri bir kokun
    (Ks_canta_kapak; arka ust kenardaki mentese cevresinde doner: CANTA_KAPAK_ACI) altindadir; kapaliyken gorunum eskisiyle ayni
    (yalniz on bant ust kenarda iki parca). Icinde govdenin folyo astari ve bir koli (koli kapaliyken gizli: hide_render; oteki
    sahnelerde hic gorunmez, burada poz('canta', i) acar)."""
    global ROOT
    kok = kok_ac("Ks_canta", (-0.62, -1.05, 0.0), (0, 0, math.radians(CANTA_DONUS)))
    C = Canta()
    MZ = C.MERKEZ
    km = boyanir('naylon')
    siyah = kumas('#141517', 0.85, 900.0, 0.0)                     # dokuma serit / tutamak / aski
    biye = kumas('#121315', 0.8, 700.0, 0.0)
    gri = kumas('#4B4E54', 0.8, 560.0, 0.0, 0.25)
    dis_m = plastik('#18191C', 0.35)                               # fermuar spirali
    surgu = metal('#2E3034', 0.35, 0.3)
    halka_m = metal('#A3A6AB', 0.3, 0.4)
    cevre = C.cevre()
    k_os, k_ol, k_as, k_ag = C.koseler()
    # --- kapagin koku: mentese arka ust kenarda (yerel x ekseni); altina cizilenler cantanin koordinatlariyla yazilir
    kapak_a, kapak_b = kok_cift("Ks_canta_kapak", (0.0, C.B - 0.007, 0.004 + C.H))
    ROOT = kok
    kapak_obs = []

    def kapak_ac():
        global ROOT
        ROOT = kapak_b
        return len(OBJS)

    def kapak_kapat(n0):
        global ROOT
        ROOT = kok
        kapak_obs.extend(OBJS[n0:])
    folyo = aluminyum('#CDD0D4', 0.40)                             # termal astar
    # --- govde, tepe, taban
    ana_boya(ag(lambda u, v: C.govde(u, v), 176, 52, km, kapali_u=True, ad="Canta_govde", sub=1))
    n0 = kapak_ac()
    ana_boya(disk_ag(lambda a, t: C.tepe(a, t), 176, 16, km, ad="Canta_tepe", sub=1))
    disk_ag(lambda a, t: C.tepe(a, t * 0.985, -0.0035), 96, 8, folyo, ad="Canta_kapak_astar")     # kapagin ici (acilinca gorunur)
    kapak_kapat(n0)
    ag(lambda u, v: C.govde(u, 0.42 + 0.565 * v, -0.005), 96, 8, folyo, kapali_u=True, ad="Canta_astar")   # govdenin ici (ust yari)
    ag(lambda u, v: (C.govde(u, 0.0)[0] * (1 - v), C.govde(u, 0.0)[1] * (1 - v), 0.004), 64, 2, biye, kapali_u=True, ad="Canta_taban")
    # --- biyeler: dip ve ust kenar boyunca, sol on ve sol arka dikey koseler (sagdakileri kapak fermuari kaplar)
    yol_boru([C.govde(i / 176.0, 0.0, 0.0015) for i in range(176)], 0.0045, biye, segs=8, kapali=True, ad="Canta_biye")
    du = 0.013 / cevre                                             # kapak fermuari bandinin yari eni (u cinsinden)
    yol_boru([C.govde(k_os + du + (k_ag - k_os - 2 * du) * i / 160.0, 1.0, 0.0018) for i in range(161)], 0.0040, biye, segs=8, ad="Canta_biye")
    for th in (k_ol, k_as):
        yol_boru([C.govde(th, i / 30.0, 0.0022) for i in range(31)], 0.0040, biye, segs=8, ad="Canta_biye")
    # --- on: koyu gri ust bant (on yuzden tepeye doner) ve altinda siyah dokuma serit
    u0, u1 = k_os + du, k_ol + 0.02

    def bant(a, s):
        u = u0 + (u1 - u0) * a
        return C.govde(u, 0.862 + 0.138 * min(1.0, 2 * s)) if s <= 0.5 else C.tepe(u, 1.0 - 0.17 * (2 * s - 1))
    # bant ust kenarda iki parca: on yuzdeki govdede kalir, tepeye donen kismi (ve dikisi) kapakla birlikte acilir
    ag(yuzey_ust(lambda a, s: bant(a, 0.5 * s), 0.0014, MZ), 96, 8, gri, ad="Canta_bant", kalinlik=0.0012)
    ag(yuzey_ust(lambda a, v: C.govde(u0 + (u1 - u0) * a, 0.812 + 0.052 * v), 0.0026, MZ), 96, 3, siyah, ad="Canta_serit", kalinlik=0.0018)
    n0 = kapak_ac()
    ag(yuzey_ust(lambda a, s: bant(a, 0.5 + 0.5 * s), 0.0014, MZ), 96, 8, gri, ad="Canta_bant_kapak", kalinlik=0.0012)
    tepe_kenar = [yuzey_ust(bant, 0.0024, MZ)(0.02 + 0.96 * i / 60.0, 0.9) for i in range(61)]
    yol_tekrar(tepe_kenar, lambda i: (0, 0, 1), 0.0045, (0.0035, 0.0008, 0.0005), duz('#6A6D73', 0.7), "Canta_dikis", bosluk=0.0022)
    kapak_kapat(n0)
    # --- on cep: hafif kabarik panel (ANA), yanlarinda ve dibinde dikis, ustunde yatay fermuar; cekme ucu sagda sarkar
    XC, ZC0, ZC1 = 0.157, 0.012, 0.172

    def cep(a, b, off=0.0):
        x = XC - 2 * XC * a
        kab = 0.005 * (math.sin(a * math.pi) ** 0.5) * (math.sin(b * math.pi) ** 0.6)
        return C.on(x, ZC0 + (ZC1 - ZC0) * b, 0.0016 + kab + off)
    ana_boya(ag(cep, 40, 20, km, ad="Canta_cep", sub=1, kalinlik=0.002))
    dikis_yolu = [cep(0.025, 1.0 - i / 20.0, 0.0006) for i in range(21)] + [cep(0.025 + 0.95 * i / 30.0, 0.06, 0.0006) for i in range(1, 31)] + \
                 [cep(0.975, 0.06 + i / 20.0 * 0.94, 0.0006) for i in range(1, 21)]
    ana_boya(yol_tekrar(dikis_yolu, lambda i: yuzey_normal(cep, 0.5, 0.5, MZ), 0.0045, (0.0035, 0.0009, 0.0006), km, "Canta_dikis", bosluk=0.0022))
    cf = [C.on(XC - 2 * XC * i / 40.0, ZC1 + 0.002, 0.0) for i in range(41)]
    cf_n = [yuzey_normal(C.govde, C.u_on(XC - 2 * XC * i / 40.0), C.v_z(ZC1 + 0.002), MZ) for i in range(41)]
    fermuar(cf, cf_n, siyah, dis_m, 0.016)
    surgu_ucu(cf[5], cf_n[5], Vector((0, 0, -1)), surgu, 0.034)
    # --- on arma (IKINCIL baski; harf arayuzden)
    arma_ciz(lambda x, z, off: C.on(x, z, off), 0.0, 0.268, 0.150, 'on')
    # --- marka adi: on cebin duz paneline basili (ANA renk kumas; arayuz yazar, geometri eklenmez). x: izleyicinin sagi +
    baski_yeri(YAZILAR, 'canta', lambda x, z: cep((XC - x) / (2 * XC), (z - ZC0) / (ZC1 - ZC0), 0.0008), -0.120, 0.120, 0.056, 0.128, 0)
    # --- sag yan: arma, ustte yatay fermuarli yan cep (surgu one yakin)
    arma_ciz(lambda x, z, off: C.yan(x, z, off), 0.0, 0.205, 0.130, 'yan')
    # marka adi sag yanda da (armanin alti; ana menu garajinda cantanin bu yuzu gorunur). Arayuz, kameraya cok yan duran yuzdeki
    # adi gostermez (kurulumda on cep, garajda yan yuz okunur). y: izleyicinin sagi (cantanin arkasi) +
    baski_yeri(YAZILAR, 'canta_yan', lambda y, z: C.yan(y, z, 0.0009), -0.100, 0.100, 0.060, 0.128, 0)
    YY = C.B - C.R - 0.008
    yf = [C.yan(YY - 2 * YY * i / 40.0, 0.375, 0.0) for i in range(41)]
    yf_n = [yuzey_normal(C.govde, C.u_sag(YY - 2 * YY * i / 40.0), C.v_z(0.375), MZ) for i in range(41)]
    fermuar(yf, yf_n, siyah, dis_m, 0.014)
    surgu_ucu(yf[36], yf_n[36], Vector((0, 0, -1)), surgu, 0.032)
    # --- kapak fermuari: on-sag kose (dipten uste), ust kenar boyunca arkaya, arka-sag kose (asagi); iki surgu on ust kosede
    yol = []
    for i in range(36):
        v = 0.03 + 0.95 * i / 35.0
        yol.append((C.govde(k_os, v), yuzey_normal(C.govde, k_os, v, MZ)))
    n_ust = 60
    for i in range(1, n_ust):
        u = k_os - (k_os - (k_ag - 1.0)) * i / float(n_ust)
        n = yuzey_normal(C.govde, u, 0.999, MZ) + Vector((0, 0, 1))
        yol.append((C.govde(u, 1.0), n.normalized()))
    for i in range(36):
        v = 0.98 - 0.95 * i / 35.0
        yol.append((C.govde(k_ag, v), yuzey_normal(C.govde, k_ag, v, MZ)))
    kp = [p for p, n in yol]
    kn = [n for p, n in yol]
    fermuar(kp, kn, siyah, dis_m, 0.022)
    for j in (39, 45):                                             # iki surgu: ust kenarda, on koseye yakin; uclari yana sarkar
        yon = (Vector(C.govde(C.u_sag(0.0), 0.8)) - Vector(kp[j])).normalized()
        surgu_ucu(kp[j], kn[j], yon, surgu, 0.03)
    # --- tutamaklar: tepede onden arkaya iki dokuma kolon; uclari tepeye yatik dikili (kapakla birlikte acilir)
    n0 = kapak_ac()
    for sx in (-1, 1):
        x = sx * 0.072
        ayak = [C.tepe_xy(x, y, 0.0025) for y in (-0.135, -0.115, -0.095)]
        ust_ = C.tepe_xy(x, 0.0, 0.0)[2]
        yay = [(x, -0.08, ust_ + 0.025), (x, -0.05, ust_ + 0.07), (x, 0.0, ust_ + 0.088), (x, 0.05, ust_ + 0.07), (x, 0.08, ust_ + 0.025)]
        arka = [C.tepe_xy(x, y, 0.0025) for y in (0.095, 0.115, 0.135)]
        yol_serit(egri(ayak + yay + arka, 6), (0, 0, 1), 0.026, 0.003, siyah, ad="Canta_tutamak")
        for y0 in (-0.115, 0.115):
            kare = [C.tepe_xy(x + dx, y0 + dy, 0.0045) for dx, dy in ((-0.009, -0.012), (0.009, -0.012), (0.009, 0.012), (-0.009, 0.012), (-0.009, -0.012))]
            yol_tekrar(egri(kare, 4), lambda i: (0, 0, 1), 0.003, (0.0024, 0.0007, 0.0005), duz('#2A2B2E', 0.7), "Canta_dikis", bosluk=0.0015)
    kapak_kapat(n0)
    # --- icindeki koli. Kapaliyken gizli. 23.12 (kullanici, ana menu: "cantanin ici bulanik gorunuyor"): koli agiz hizasindaydi
    # (taban 0,19, ustu 0,435 = cantanin boyu): kapak acilinca agzi boydan boya dolduran duz, acik kahve bir levha gorunuyor,
    # cantanin ICI (folyo astarli duvarlar, derinlik) hic gorunmuyordu; toon'da kolinin bandi / kapaklari da birkac piksellik
    # lekeye donuyordu. Koli 9 cm asagi (taban 0,10, ustu 0,345): agzin altinda astarli duvarlar ve golgede duran koli gorunur.
    # 23.12 ogleden sonra (kullanici): ana menude koli tamamen kayboldu, kurulum ekranindaki hal isteniyor -> 0,19 geri.
    n0 = len(OBJS)
    koli(0.0, -0.004, CANTA_IC_KOLI_Z, 0.275, 0.215, 0.245, renk='#B98F5C', rz=math.radians(5.0))
    ROOT = kok
    ic = list(OBJS[n0:])
    for o in ic:
        o.hide_render = True
    POZ['canta_kapak'] = kapak_a
    POZ['canta_ic'] = ic
    GRUP['canta'] = list(kapak_obs) + ic
    GRUP_SICAK['canta'] = list(kapak_obs)
    # --- arkada dolgulu omuz askilari (tepenin arka kenarindan dibe)
    for sx in (-1, 1):
        x = sx * 0.09
        ua = C.u_arka(x)
        ask = egri([C.tepe_xy(x, C.B - 0.035, 0.006)] + [C.govde(ua, C.v_z(z), 0.014 + 0.012 * math.sin(math.pi * (z - 0.06) / 0.36)) for z in (0.40, 0.30, 0.18, 0.08)], 8)
        yol_boru(ask, 0.03, siyah, segs=12, ad="Canta_aski", yassi=0.35, r_fn=lambda t: 0.55 + 0.45 * math.sin(min(1.0, t * 1.3) * math.pi))
    # sag askinin alt kayisi: arka-sag alt kosedeki merdiven tokaya, kayisin ucu yere sarkar (yandan gorunur)
    p_alt = C.govde(C.u_arka(0.09), C.v_z(0.075), 0.02)
    tk = C.govde(k_ag, C.v_z(0.04), 0.012)
    yol_serit(egri([p_alt, (0.15, C.B + 0.02, 0.06), tk], 6), (1, -1, 0), 0.022, 0.002, siyah, ad="Canta_kayis")
    box((0.006, 0.032, 0.026), plastik('#0E0F11', 0.4, 0.3), tk, rot=(0, 0, math.radians(-45)), bevel=0.002)
    box((0.007, 0.010, 0.020), plastik('#1C1D20', 0.4, 0.3), tk, rot=(0, 0, math.radians(-45)), bevel=0.0015)
    sark = [tk, (tk[0] + 0.012, tk[1] - 0.012, 0.022), (tk[0] + 0.03, tk[1] - 0.03, 0.004), (tk[0] + 0.07, tk[1] - 0.075, 0.0016),
            (tk[0] + 0.12, tk[1] - 0.12, 0.0018), (tk[0] + 0.15, tk[1] - 0.165, 0.0016)]
    yol_serit(egri(sark, 8), (0, 0, 1), 0.022, 0.002, siyah, ad="Canta_kayis_ucu")
    # --- kuscuk delikleri: on ve sag yan alt koselerde (metal halka + koyu delik)
    for p, eksen in ((C.on(0.142, 0.034, 0.0012), 'Y'), (C.on(-0.142, 0.034, 0.0012), 'Y'), (C.yan(-0.108, 0.034, 0.0012), 'X'), (C.yan(0.108, 0.034, 0.0012), 'X')):
        torus(0.0042, 0.0015, halka_m, p, axis=eksen, seg=24, rseg=8)
        cyl(0.0028, 0.0006, duz('#0A0A0B', 0.8), p, axis=eksen, bevel=0.0, segs=16)
    kok_kapat()


# Canta kapagi (etkilesim 'canta', tur 'anahtar'): mentese cevresinde acilma acisi (derece); kare 0 = kapali (sahne.png), son
# kare tam acik (dikeyi biraz gecer: kapak arkaya yaslanir, folyo astari kameraya bakar). Kareler arasi yumusak (hizlanip yavaslar).
CANTA_KAPAK_ACI = (0.0, 10.0, 30.0, 58.0, 84.0, 100.0)
CANTA_KARE = len(CANTA_KAPAK_ACI) - 1
CANTA_DONUS = -30.0        # canta yonu (derece; eksi: sag yani kameraya doner, referanstaki gibi on + yan gorunur)
ARMALAR = []               # basili armalar (canta on / yan, mont gogsu): yerlesim.json > armalar (arayuz simgeyi / harfi yazar)
YAZILAR = []               # marka adinin basildigi duz kumas bolgeleri (canta on cebi, mont gogsu): yerlesim.json > yazilar


def baski_yeri(liste, kod, yuzey, sol, sag, alt, ust, zemin):
    """Kumastaki bir baski bolgesini (arma ya da marka adi) dunya noktalariyla listeye (ARMALAR / YAZILAR) yazar; GEOMETRI EKLEMEZ.
    yuzey(yatay, dikey) -> gecerli kokun (ROOT) yerel noktasi; sol / sag: izleyiciye gore sol ve sag kenarin yatay degeri,
    alt / ust: dikey degerler. Bolge egri yuzeyde olabilir: merkez dort kenar ortasinin ortalamasi, 'sag' ve 'alt' merkezden
    sag / alt kenar ortasina (kiris). oran: eni / boyu (metre). zemin: altindaki boyanabilir katman (0 ana, 1 ikincil; isik
    ondan okunur)."""
    ym, dm = (sol + sag) / 2.0, (alt + ust) / 2.0
    if ROOT is not None:
        R, t = _dunya(ROOT)
    else:
        R, t = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]], [0.0, 0.0, 0.0]

    def dunya(p):
        return tuple(t[i] + R[i][0] * p[0] + R[i][1] * p[1] + R[i][2] * p[2] for i in range(3))
    ps, pg, pa, pu = dunya(yuzey(sol, dm)), dunya(yuzey(sag, dm)), dunya(yuzey(ym, alt)), dunya(yuzey(ym, ust))
    m = tuple((ps[i] + pg[i] + pa[i] + pu[i]) / 4.0 for i in range(3))
    en = math.sqrt(sum((pg[i] - ps[i]) ** 2 for i in range(3)))
    boy = math.sqrt(sum((pa[i] - pu[i]) ** 2 for i in range(3)))
    # yerel: ayni uc nokta kokun (ROOT) yerel koordinatinda; kok oynatilinca (mont sallaninca) bolge yeniden hesaplanabilsin
    # (baski_kare_dortgenleri). ana_menu_garaj.py > yerlestir yalniz 'merkez' / 'sag' / 'alt' dunya noktalarini tasir.
    ls, lg, la, lu = yuzey(sol, dm), yuzey(sag, dm), yuzey(ym, alt), yuzey(ym, ust)
    lm = tuple((ls[i] + lg[i] + la[i] + lu[i]) / 4.0 for i in range(3))
    liste.append(dict(kod=kod, zemin=int(zemin), oran=en / max(1e-6, boy), merkez=m,
                      sag=tuple(m[i] + (pg[i] - ps[i]) / 2.0 for i in range(3)),
                      alt=tuple(m[i] + (pa[i] - pu[i]) / 2.0 for i in range(3)),
                      kok=ROOT, yerel=dict(merkez=lm, sag=tuple(lm[i] + (lg[i] - ls[i]) / 2.0 for i in range(3)),
                                           alt=tuple(lm[i] + (la[i] - lu[i]) / 2.0 for i in range(3)))))


def arma_ciz(yuzey, xc, zc, boy, kod):
    """Kumasa basili yuvarlak koseli kare arma (IKINCIL). yuzey(yatay, z, off) -> nokta (yatay: on yuzde x, yan yuzde y; izleyicinin
    sagi +). Merkezi, sag kenar ortasi ve alt kenar ortasi dunyada ARMALAR'a yazilir (arayuz harfi bu dortgene oturtur)."""
    kenar = yuvarlak_dikdortgen(boy, boy, boy * 0.2, 8)

    def fn(a, t):
        k = kenar_noktasi(kenar, a)
        return yuzey(xc + t * k[0], zc + t * k[1], 0.0009)
    iki_boya(disk_ag(fn, 96, 6, boyanir('mat'), ad="Canta_arma_" + kod))
    R, t = _dunya(ROOT)

    def dunya(p):
        return tuple(t[i] + R[i][0] * p[0] + R[i][1] * p[1] + R[i][2] * p[2] for i in range(3))
    ARMALAR.append(dict(kod=kod, merkez=dunya(yuzey(xc, zc, 0.0009)), sag=dunya(yuzey(xc + boy / 2, zc, 0.0009)),
                        alt=dunya(yuzey(xc, zc - boy / 2, 0.0009))))


def fermuar(pts, normaller, bant_m, dis_m, en):
    """Yuzeydeki yol boyunca fermuar: siyah bant (en) + ortada spiral dis sirasi (tek nesne). normaller: her noktada yuzey normali."""
    up = [Vector(n) for n in normaller]
    yol = [tuple(Vector(p) + up[i] * 0.0026) for i, p in enumerate(pts)]
    yol_serit(yol, lambda t: up[min(len(up) - 1, int(round(t * (len(up) - 1))))], en, 0.0016, bant_m, ad="Canta_fermuar_bant")
    yol_tekrar(yol, lambda i: up[i], 0.0026, (0.0015, 0.0055, 0.0011), dis_m, "Canta_fermuar_dis", kayma=0.0008, alterne=0.0006)


def surgu_ucu(p, n, sarkma, mat, boy):
    """Fermuar surgusu (metal, bandin ustunde) ve ondan sarkan cekme ucu (metal dil + kaucuk uc). sarkma: ucun indigi yon."""
    n = Vector(n).normalized()
    s = (Vector(sarkma) - n * Vector(sarkma).dot(n)).normalized()
    yn = s.cross(n).normalized()
    q = Vector(p) + n * 0.0052
    R = [[yn[i], s[i], n[i]] for i in range(3)]
    kutular([(tuple(q), (0.007, 0.011, 0.0035), R)], mat, "Canta_surgu", bevel=0.0012, seg=2)
    dil = [tuple(q + s * 0.004 + n * 0.001), tuple(q + s * (boy * 0.45) + n * 0.0022), tuple(q + s * boy + n * 0.0016)]
    yol_serit(dil, tuple(n), 0.0055, 0.0012, mat, ad="Canta_cekme")
    kutular([(tuple(q + s * (boy * 0.82) + n * 0.0025), (0.0075, boy * 0.38, 0.0028), R)], kaucuk(), "Canta_cekme_ucu", bevel=0.0012, seg=2)


# ------------------------------------------------------------------ bisiklet
def _halka(fn_profil, n_cevre, mat, merkez, ad="Halka", sub=0):
    """Y ekseni cevresinde donel yuzey: fn_profil(v 0-1, fi) -> (yaricap, y). Profil kapaliysa son nokta ilkine esit olmali."""
    cx, cy, cz = merkez

    def fn(u, v):
        fi = 2 * math.pi * u
        r, y = fn_profil(v, fi)
        return (cx + r * math.cos(fi), cy + y, cz + r * math.sin(fi))
    return fn


def kok_kapat_ust():
    """Ic ice kok: bisikletin koku altinda acilan gecici koku kapatir, bisiklet kokune doner."""
    global ROOT
    ROOT = ROOT.parent if ROOT is not None and ROOT.parent is not None else None


def kok_ac_alt(ad, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Gecerli kokun altinda yeni kok (yerel koordinat icinde yerel koordinat)."""
    global ROOT
    ust = ROOT
    o = bpy.data.objects.new(ad, None)
    SC.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    o.parent = ust
    EKSTRA.append(o)
    ROOT = o
    return o


def _rot_matris(e):
    """Euler XYZ (Blender varsayilani) -> 3x3 (satir listeleri): R = Rz * Ry * Rx."""
    x, y, z = float(e[0]), float(e[1]), float(e[2])
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return [[cz * cy, cz * sy * sx - sz * cx, cz * sy * cx + sz * sx],
            [sz * cy, sz * sy * sx + cz * cx, sz * sy * cx - cz * sx],
            [-sy, cy * sx, cy * cx]]


def _eksen_matris(eksen, aci):
    """Eksen cevresinde donus (Rodrigues) -> 3x3."""
    ln = math.sqrt(sum(c * c for c in eksen))
    x, y, z = (c / ln for c in eksen)
    c, s_ = math.cos(aci), math.sin(aci)
    t = 1.0 - c
    return [[t * x * x + c, t * x * y - s_ * z, t * x * z + s_ * y],
            [t * x * y + s_ * z, t * y * y + c, t * y * z - s_ * x],
            [t * x * z - s_ * y, t * y * z + s_ * x, t * z * z + c]]


def _euler(R):
    """3x3 -> Euler XYZ."""
    sy = max(-1.0, min(1.0, -R[2][0]))
    if abs(sy) < 0.9999:
        return (math.atan2(R[2][1], R[2][2]), math.asin(sy), math.atan2(R[1][0], R[0][0]))
    return (math.atan2(-R[1][2], R[1][1]), math.asin(sy), 0.0)


def _don(p, merkez, R):
    """p noktasini merkez cevresinde R ile dondur."""
    d = [p[i] - merkez[i] for i in range(3)]
    return tuple(merkez[i] + R[i][0] * d[0] + R[i][1] * d[1] + R[i][2] * d[2] for i in range(3))


def kok_cift(ad, merkez, rot=(0, 0, 0)):
    """Bir nokta cevresinde donebilen cift kok: A (merkezde; karelerde dondurulen) ve cocugu B (-merkez). B'nin altina cizilenler
    ust kokun koordinatlariyla yazilir, A dondurulunce merkez cevresinde doner. ROOT = B olur. -> (A, B)"""
    a = kok_ac_alt(ad, merkez, rot)
    b = kok_ac_alt(ad + "_ic", (-merkez[0], -merkez[1], -merkez[2]))
    return a, b


def _disli(r, dis, derin=0.006):
    """Zincir dislisi dis hatti (XZ)."""
    pts = []
    for i in range(dis * 4):
        a = 2 * math.pi * i / (dis * 4)
        rr = r + (derin * 0.5 if i % 4 in (0, 1) else -derin * 0.5)
        pts.append((rr * math.cos(a), rr * math.sin(a)))
    return pts


def _cember(r, n=48):
    return [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]


# ------------------------------------------------------------------ dag bisikleti (kurulum ve ana menu garaji ORTAK)
# On amortisorlu (hardtail) dag bisikleti; referans: neon turuncu aluminyum kadro, siyah donanim. MARKA YAZISI YOK (kadroda
# yalniz siyah grafik seritler ve ince gumus cizgiler). RENK SABIT: kadro her yerde MTB_RENK; hicbir parcasi sirket rengi
# katmanlarina (ANA / IKINCIL) GIRMEZ. Ana menu garaji (ana_menu_garaj.py) bu dosyayi kendi ad alaninda calistirir ve
# bisiklet_ciz'i kurulumdaki yeriyle (ayni kati donusum) cizer: iki ekranda AYNI model, ayni yerde.
# Ayrintilar (hepsi geometri; doku dosyasi yok):
#   teker   : 27.5" arazi lastigi (uc sira blok dis: orta, ara, omuz; yanak yazisiz, jantin ustunde ampul gibi siser), cift
#             cidarli siyah jant (V kesit) ve islenmis gumus yan yuzu, sibop, flansli gobek ve mil, hizli sokme kolu, 32 paslanmaz
#             tel (uc capraz: ayni flansin telleri kesisir) ve nipelleri, tel reflektoru, solda (+y) delikli / dalgali fren diski
#             (tasiyici kollar, alti civata).
#   kadro   : incelen / ovallesen borular (alt boru yuksek oval, ust boru hafif kavisli), furs borusu ve arma plakasi, kose
#             takviyesi, kaynak dikisleri (boncuklu halka), arka ucgen (kavisli ust / alt arka borular, kopruler), kadro uclari
#             ve gumus aktarici kulagi, disk fren ayaklari, matara civatalari, kablo kilavuzlari, zincir tarafinda koruyucu
#             kilif, siyah grafik seritler + ince gumus cizgiler.
#   catal   : amortisorlu; siyah tac ve dis govde (toz keceleri, kemer, kadro uclari), parlak gumus ic borular, ustte mavi
#             kilit dugmesi ve hava kapagi, altta kirmizi geri donus dugmesi, govdede grafik bantlari.
#   fren    : on ve arka disk kaliperi (iki yarim govde, civatalar, adaptor), hortumlar kadro / catal boyunca kivrilir.
#   aktarma : uclu aynakol (44 / 32 / 22 dis), orumcek, krank kollari, pimli duz pedallar ve reflektorleri (hepsi aynakol
#             kokunde: "pedal" etkilesiminde doner); sekizli kaset ve kilit halkasi; arka aktarici (govde, paralelkenar,
#             kafes, iki disli makara) ve on aktarici; baklali zincir (dis / ic plakalar ve makaralar, tek nesne).
#   kokpit  : gidon bogazi (on yuz plakasi, civatalar, ust kapak), hafif yukselen gidon, kilitli elcikler, fren kollari,
#             vites kollari (gosterge pencereli), zil ("zil" etkilesimi), on beyaz reflektor.
#   diger   : dikisli sele (rayli, kelepceli), sele borusu ve hizli sokmeli kelepcesi, arka kirmizi reflektor, yan sehpa
#             (kapali: bisiklet duvara yasli).
# Yerel eksenler: x ileri (arka teker merkezi x = 0), y sola (zincir -y'de, fren diskleri +y'de), z yukari; tekerler yerde.
MTB_RENK = '#FF4D1A'       # referans neon turuncu (sabit)
MTB_R = 0.345              # lastigin dis yaricapi (27.5 x 2.1)
MTB_WB = 1.04              # dingil arasi
MTB_DISK_Y = (0.0405, 0.0375)    # fren diskinin duzlemi (y): arka, on (on diskte catal bacaginin ic yuzuyle arasi ~4 mm)


def mtb_boya():
    """Neon turuncu METALIK kadro boyasi: ince pul kabartmasi, ustunde vernik (hafif clearcoat), cok hafif toz. Renk sabit."""
    def kur(nt, b, col):
        v = _koord(nt, (1.0, 1.0, 1.0))
        toz = _aralik(nt, _gurultu(nt, v, 16.0, 5.0, 0.65), 0.55, 0.85, 0.0, 0.25)
        _bag(nt, _karistir(nt, toz, col, _ton(col, 0.58)), b.inputs["Base Color"])
        pul = _gurultu(nt, v, 2400.0, 1.0, 0.5)
        _bag(nt, _islem(nt, 'ADD', _aralik(nt, toz, 0.0, 0.25, 0.24, 0.5), _aralik(nt, pul, 0.3, 0.7, -0.04, 0.04)), b.inputs["Roughness"])
        _kabartma(nt, b, pul, 0.03, 0.0002)
    return _mat(('mtb_boya',), "Ks_mtb_boya", MTB_RENK, 0.26, kur, metalik=0.30, kaplama=0.6)


def mtb_mat():
    """Dag bisikletinin malzemeleri (hepsi SABIT renk): metalik boya, mat siyah eloksal, aluminyum, krom, celik, kaucuk..."""
    return dict(
        boya=mtb_boya(),
        siyah=metal('#17181B', 0.40, 0.4),                 # mat siyah eloksal aluminyum (catal govdesi, gidon, kranklar)
        siyah_p=plastik('#121214', 0.45),
        alu=aluminyum('#C9CCD0', 0.30),                    # islenmis aluminyum (jant yan yuzu, kulak, civatalar)
        krom=metal('#DADDE1', 0.10, 0.15),                 # amortisorun ic borulari
        celik=metal('#9A9EA4', 0.30, 0.5),                 # fren diski, miller
        tel=metal('#D2D5DA', 0.22, 0.1),                   # paslanmaz teller
        pirinc=metal('#B9A56A', 0.35),
        disli=metal('#AEB2B8', 0.30, 0.7),                 # kaset
        ayna=metal('#34363A', 0.36, 0.5),                  # aynakol disleri
        zincir=metal('#6A6D72', 0.38, 0.9),
        grafik=_mat(('mtb_grafik',), "Ks_mtb_grafik", '#0E0F11', 0.30, None, kaplama=0.6),
        cizgi=_mat(('mtb_cizgi',), "Ks_mtb_cizgi", '#E4E6E9', 0.32, None, kaplama=0.6),
        kc=kaucuk(),
        kablo=plastik('#0F0F10', 0.5),
        sele=_mat(('mtb_sele',), "Ks_mtb_sele", '#141416', 0.55, _deri_kur, yansima=0.35),
        sele_yan=kumas('#26282C', 0.8, 700.0, 0.0),
        iplik=duz('#9A9DA2', 0.7),
        ref_t=_mat(('reflektor', 'turuncu'), "Ks_reflektor", '#F08A1C', 0.18, None, kaplama=1.0),
        ref_k=_mat(('reflektor', 'kirmizi'), "Ks_reflektor_kirmizi", '#B81414', 0.18, None, kaplama=1.0),
        ref_b=_mat(('reflektor', 'beyaz'), "Ks_reflektor_beyaz", '#E6E9EC', 0.15, None, kaplama=1.0),
        mavi=_mat(('mtb_mavi',), "Ks_mtb_mavi", '#1F6FD2', 0.28, None, metalik=1.0),
        kirmizi=_mat(('mtb_kirmizi',), "Ks_mtb_kirmizi", '#C4281E', 0.28, None, metalik=1.0))


def borular(liste, mat, ad="Borular", segs=6):
    """Cok sayida ince silindir TEK nesnede (teller, nipeller, civatalar, pimler): liste [(p0, p1, r)] ya da [(p0, p1, r0, r1)]."""
    bm = bmesh.new()
    for it in liste:
        p0, p1 = Vector(it[0]), Vector(it[1])
        r0 = it[2]
        r1 = it[3] if len(it) > 3 else r0
        d = p1 - p0
        if d.length < 1e-9:
            continue
        t = d.normalized()
        ref = Vector((0.0, 0.0, 1.0)) if abs(t.z) < 0.9 else Vector((1.0, 0.0, 0.0))
        n = t.cross(ref).normalized()
        b = t.cross(n).normalized()
        h0, h1 = [], []
        for k in range(segs):
            a = 2 * math.pi * k / segs
            o = n * math.cos(a) + b * math.sin(a)
            h0.append(bm.verts.new(tuple(p0 + o * r0)))
            h1.append(bm.verts.new(tuple(p1 + o * r1)))
        for k in range(segs):
            k2 = (k + 1) % segs
            bm.faces.new((h0[k], h0[k2], h1[k2], h1[k]))
        bm.faces.new(h0[::-1])
        bm.faces.new(h1)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ob = _finish_hud(bm, ad, mat, (0, 0, 0), (0, 0, 0), 0.0, 2, 0, False)
    _keskin(ob, 60.0)
    return ob


def delikli_halka(r_ic, r_dis, n_aci, n_r, dolu, mat, loc, kalinlik, ad="Delikli", dis_fn=None, ic_fn=None):
    """XZ duzleminde (ekseni y) ince halka levha; dolu(i, j) False olan hucreler BOS birakilir (gercek delik: arkasi gorunur).
    i aci hucresi (0 .. n_aci - 1), j yaricap hucresi (0 ic .. n_r - 1 dis). dis_fn(aci) / ic_fn(aci): kenar yaricapina eklenen
    dalga. Kalinlik Solidify ile (iki yana esit)."""
    bm = bmesh.new()
    g = []
    for j in range(n_r + 1):
        f = j / float(n_r)
        sat = []
        for i in range(n_aci):
            a = 2 * math.pi * i / n_aci
            ri = r_ic + (ic_fn(a) if ic_fn else 0.0)
            rd = r_dis + (dis_fn(a) if dis_fn else 0.0)
            r = ri + (rd - ri) * f
            sat.append(bm.verts.new((r * math.cos(a), 0.0, r * math.sin(a))))
        g.append(sat)
    kullanilan = set()
    for j in range(n_r):
        for i in range(n_aci):
            if dolu(i, j):
                i2 = (i + 1) % n_aci
                bm.faces.new((g[j][i], g[j][i2], g[j + 1][i2], g[j + 1][i]))
                kullanilan.update(((j, i), (j, i2), (j + 1, i2), (j + 1, i)))
    for j in range(n_r + 1):                                      # hicbir yuze girmeyen koseler (deliklerin ici) kalmasin
        for i in range(n_aci):
            if (j, i) not in kullanilan:
                bm.verts.remove(g[j][i])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ob = _finish_hud(bm, ad, mat, loc, (0, 0, 0), 0.0, 2, 0, False)
    _keskin(ob, 40.0)
    try:
        s = ob.modifiers.new("Kalinlik", 'SOLIDIFY')
        s.thickness = kalinlik
        s.offset = 0.0
    except Exception as e:
        log("solidify yok:", e)
    return ob


def kaynak(merkez, eksen, r, mat, kal=0.0030, n=48, yassi=1.0):
    """Boru birlesimindeki kaynak dikisi: eksene dik, r yaricapli halka; kalinligi boncuk boncuk degisir (ust uste binmis pullar).
    yassi: halkanin duzlem ici (z'ye yakin) yaricap orani (oval boru icin)."""
    c, t = Vector(merkez), Vector(eksen).normalized()
    ref = Vector((0.0, 1.0, 0.0)) if abs(t.y) < 0.9 else Vector((1.0, 0.0, 0.0))
    n1 = (ref - t * ref.dot(t)).normalized()
    b1 = t.cross(n1).normalized()
    pts = [tuple(c + n1 * (r * math.cos(2 * math.pi * i / n)) + b1 * (r * yassi * math.sin(2 * math.pi * i / n))) for i in range(n)]
    return yol_boru(pts, kal, mat, segs=6, kapali=True, r_fn=lambda u: 1.0 + 0.24 * math.sin(u * 2 * math.pi * 12.0), ad="Kaynak")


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


def mtb_teker(x, on=False, mt=None):
    """27.5" arazi tekeri (gecerli kokte, merkezi (x, 0, MTB_R)); ayrintilar bolum basindaki aciklamada."""
    mt = mt or mtb_mat()
    R = MTB_R
    z = R
    rk = 0.0265                       # lastik kesitinin yaricapi
    rc = R - rk - 0.0050              # kesit merkezinin yaricapi (dis uclari R'ye varir)
    N = 38                            # cevredeki blok sayisi
    P_GEC = math.radians(112.0)       # kesit bu acidan sonra jant agzina dogru daralir (ampul bicimi)
    BONCUK = (0.2972, 0.0120)         # lastigin jantin agzina girdigi yer (r, |y|)

    def kesit_aci(v):
        """v 0-1 -> (kesit acisi derece; 0 sirt ortasi, +-180 jant tarafi). Sirta daha cok satir duser (disler keskin)."""
        q = v * 2.0 - 1.0
        s = abs(q)
        a = (s / 0.70) * 80.0 if s < 0.70 else 80.0 + (s - 0.70) / 0.30 * 100.0
        return math.copysign(a, q)

    def dis(d, fi):
        f = fi * N
        if d < 11.0:                                               # orta sira
            return 0.0048 if math.sin(f) > 0.25 else 0.0
        if 16.0 < d < 34.0:                                        # ara sira (orta bloklarin arasina denk gelir)
            return 0.0050 if math.sin(f + math.pi) > 0.15 else 0.0
        if 42.0 < d < 72.0:                                        # omuz bloklari (iri)
            return 0.0054 if math.sin(f + 0.5 * math.pi) > -0.15 else 0.0
        return 0.0

    def lastik(v, fi):
        a = kesit_aci(v)
        d = abs(a)
        al = math.radians(d)
        if al <= P_GEC:
            k = dis(d, fi)
            r, y = rc + (rk + k) * math.cos(al), (rk + k * 0.8) * math.sin(al)
        else:
            t = (al - P_GEC) / (math.pi - P_GEC)
            r0, y0 = rc + rk * math.cos(P_GEC), rk * math.sin(P_GEC)
            if t < 0.75:
                s = t / 0.75
                e = s * s * (3 - 2 * s) * 0.35 + s * 0.65
                r, y = r0 + (BONCUK[0] - r0) * s, y0 + (BONCUK[1] - y0) * e
            else:
                s = (t - 0.75) / 0.25
                r, y = BONCUK[0] - 0.0040 * s, BONCUK[1] * (1.0 - 0.35 * s)
        return (r, math.copysign(y, a))
    ag(_halka(lastik, 0, mt['kc'], (x, 0, z)), N * 12, 60, mt['kc'], kapali_u=True, ad="Mtb_lastik")
    # jant: V kesitli cift cidar (siyah eloksal), yan yuzunde islenmis gumus bant
    prof = [(0.2740, 0.0), (0.2752, 0.0070), (0.2800, 0.0118), (0.2860, 0.0140), (0.2985, 0.0140), (0.2985, 0.0126), (0.2930, 0.0122),
            (0.2915, 0.0), (0.2930, -0.0122), (0.2985, -0.0126), (0.2985, -0.0140), (0.2860, -0.0140), (0.2800, -0.0118), (0.2752, -0.0070),
            (0.2740, 0.0)]
    _keskin(ag(_halka(lambda v, fi: prof[min(len(prof) - 1, int(round(v * (len(prof) - 1))))], 0, mt['siyah'], (x, 0, z)), 128, len(prof) - 1, mt['siyah'],
               kapali_u=True, ad="Mtb_jant"), 30.0)
    for sy in (-1, 1):
        ag(_halka(lambda v, fi, sy=sy: (0.2872 + 0.0100 * v, sy * 0.01415), 0, mt['alu'], (x, 0, z)), 128, 1, mt['alu'], kapali_u=True, ad="Mtb_jant_yuz")
    a = math.radians(250.0)           # sibop (pirinc govde, siyah kapak)
    ca, sa = math.cos(a), math.sin(a)
    borular([((x + 0.2745 * ca, 0, z + 0.2745 * sa), (x + 0.2430 * ca, 0, z + 0.2430 * sa), 0.0030)], mt['pirinc'], "Mtb_sibop", 8)
    borular([((x + 0.2470 * ca, 0, z + 0.2470 * sa), (x + 0.2360 * ca, 0, z + 0.2360 * sa), 0.0042)], mt['siyah_p'], "Mtb_sibop_kapak", 8)
    # gobek: flansli govde (donel), mil, somunlar, hizli sokme kolu (sol: +y)
    fy = 0.026 if on else 0.029
    mil = 0.068 if on else 0.074
    rf = 0.0250                       # flans yaricapi (tel delikleri 0.0215'te)
    gp = [(0.0090, -fy - 0.011), (0.0135, -fy - 0.011), (0.0150, -fy - 0.004), (rf, -fy - 0.0018), (rf, -fy + 0.0018), (0.0140, -fy + 0.008),
          (0.0120, 0.0), (0.0140, fy - 0.008), (rf, fy - 0.0018), (rf, fy + 0.0018), (0.0150, fy + 0.004), (0.0135, fy + 0.011), (0.0090, fy + 0.011)]
    _keskin(ag(_halka(lambda v, fi: gp[min(len(gp) - 1, int(round(v * (len(gp) - 1))))], 0, mt['siyah'], (x, 0, z)), 32, len(gp) - 1, mt['siyah'],
               kapali_u=True, ad="Mtb_gobek"), 30.0)
    borular([((x, -mil - 0.004, z), (x, mil + 0.004, z), 0.0045)], mt['celik'], "Mtb_mil", 10)
    borular([((x, sy * (mil - 0.010), z), (x, sy * (mil - 0.002), z), 0.0095) for sy in (-1, 1)] +
            [((x, -mil - 0.002, z), (x, -mil - 0.012, z), 0.0085, 0.0065)], mt['celik'], "Mtb_somun", 6)
    cyl(0.0080, 0.012, mt['siyah'], (x, mil + 0.008, z), axis='Y', bevel=0.002, segs=14)
    yol_boru(egri([(x, mil + 0.012, z), (x - 0.012, mil + 0.016, z + 0.012), (x - 0.036, mil + 0.013, z + 0.032), (x - 0.058, mil + 0.008, z + 0.048)], 6),
             0.0042, mt['siyah'], segs=8, yassi=1.7, r_fn=lambda t: 1.0 + 0.5 * t, ad="Mtb_hizli_sokme")
    # teller: 32, uc capraz (ayni flansin onde / arkada giden telleri birbirini keser); nipeller jantta
    teller, nipeller = [], []
    for j in range(32):
        fr = 2 * math.pi * (j + 0.5) / 32
        yon = 1.0 if (j // 2) % 2 else -1.0
        fh = fr + yon * 1.178                                     # 67.5 derece: uc capraz
        sy = fy if j % 2 == 0 else -fy
        p0 = (x + 0.0215 * math.cos(fh), sy + 0.0016 * yon, z + 0.0215 * math.sin(fh))     # tel basi flansin bir icinden bir disindan gecer
        p1 = (x + 0.2748 * math.cos(fr), sy * 0.10, z + 0.2748 * math.sin(fr))
        teller.append((p0, p1, 0.00115))
        nipeller.append((ara(p0, p1, 0.950), ara(p0, p1, 1.004), 0.0023))
    borular(teller, mt['tel'], "Mtb_teller", 6)
    borular(nipeller, mt['alu'], "Mtb_nipeller", 6)
    # fren diski (sol: +y): delikli / dis kenari dalgali fren bandi, alti tasiyici kol, gobek plakasi ve civatalari
    ry = MTB_DISK_Y[1 if on else 0]
    RD0, RD1 = 0.0610, 0.0800

    def rotor_dolu(i, j):
        k = i % 12                                                # 144 aci hucresi: 12 tekrar x 12 hucre
        if j in (1, 2) and k in (2, 3, 4):
            return False
        if j in (3, 4) and k in (8, 9, 10):
            return False
        return True
    delikli_halka(RD0, RD1, 144, 6, rotor_dolu, mt['celik'], (x, ry, z), 0.0019, "Mtb_fren_diski",
                  dis_fn=lambda a_: 0.0016 * math.cos(a_ * 12.0), ic_fn=lambda a_: -0.0012 * math.cos(a_ * 12.0))
    kollar = []
    for k in range(6):
        a0 = 2 * math.pi * k / 6 + 0.15
        kollar.append(((x + 0.0200 * math.cos(a0), ry, z + 0.0200 * math.sin(a0)),
                       (x + (RD0 + 0.002) * math.cos(a0 + 0.55), ry, z + (RD0 + 0.002) * math.sin(a0 + 0.55)), 0.0042, 0.0030))
    borular(kollar, mt['celik'], "Mtb_disk_kol", 6)
    delikli_halka(0.0100, 0.0235, 36, 2, lambda i, j: True, mt['celik'], (x, ry, z), 0.0022, "Mtb_disk_gobek")
    borular([((x + 0.0170 * math.cos(2 * math.pi * k / 6 + 0.15), ry + 0.0008, z + 0.0170 * math.sin(2 * math.pi * k / 6 + 0.15)),
              (x + 0.0170 * math.cos(2 * math.pi * k / 6 + 0.15), ry + 0.0040, z + 0.0170 * math.sin(2 * math.pi * k / 6 + 0.15)), 0.0030) for k in range(6)],
            mt['siyah'], "Mtb_disk_civata", 6)
    cyl(0.0190, ry - fy - 0.004, mt['siyah'], (x, (ry + fy + 0.004) / 2.0, z), axis='Y', bevel=0.0, segs=20)     # disk yuvasi
    # tel reflektoru (turuncu): tellerin arasinda
    fa = 0.9 if on else 2.55
    kok_ac_alt("Ks_reflektor", (x + 0.19 * math.cos(fa), 0, z + 0.19 * math.sin(fa)), (0, -fa, 0))
    box((0.024, 0.008, 0.078), mt['ref_t'], (0, 0, 0), bevel=0.003, seg=2)
    box((0.028, 0.010, 0.006), mt['siyah_p'], (0, 0, 0.040), bevel=0.001, seg=2)
    kok_kapat_ust()


def bisiklet_ciz():
    """Dag bisikleti (bolum basindaki aciklama), kurulumdaki durusuyla: masanin solunda arka duvara yasli (duvara neredeyse
    paralel, sol elcigin ucu duvarda, hafif yatik, on tekeri kameraya dogru kirik, yan sehpa kapali). BIS_YER / BIS_YON /
    BIS_YATIS / BIS_DIREKSIYON. Hicbir parcasi sirket rengine boyanmaz. Etkilesim: POZ 'aynakol', 'pedallar', 'zil',
    'zil_kol'; GRUP 'pedal', 'zil'."""
    global ROOT
    mt = mtb_mat()
    boya, siyah, siyah_p, alu, krom, celik = mt['boya'], mt['siyah'], mt['siyah_p'], mt['alu'], mt['krom'], mt['celik']
    grafik, cizgi, kc, kablo = mt['grafik'], mt['cizgi'], mt['kc'], mt['kablo']
    R, WB = MTB_R, MTB_WB
    kok_bis = kok_ac("Ks_bisiklet", BIS_YER, (math.radians(BIS_YATIS), math.radians(BIS_YUNUS), math.radians(BIS_YON)))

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
    egim = -(math.pi / 2 - ha)                     # y cevresinde bu donus: yerel z -> furs ekseni, yerel x -> ileri
    ST_UST = v2(BB, st, 0.42)                      # sele borusunun ustu
    ST_UB = v2(BB, st, 0.355)                      # ust borunun sele borusuna birlestigi yer
    SP = v2(BB, st, 0.62)                          # sele direginin ustu: sele kelepcesi
    TAC = v2(v2(FA, ileri, -0.044), ax, 0.498)     # catal taci (furs ekseninde; catal boyu 0.50, ofset 44 mm)
    HT2 = v2(TAC, ax, 0.012)                       # furs borusunun alti
    HTU = v2(HT2, ax, 0.115)                       # ve ustu
    HT_UB, HT_AB = v2(HT2, ax, 0.088), v2(HT2, ax, 0.026)
    # direksiyon: furs ekseni cevresinde kirik on takim (teker, catal, gidon, on fren, zil)
    R_dir = _eksen_matris([HTU[i] - HT2[i] for i in range(3)], math.radians(BIS_DIREKSIYON))
    dir_a, kok_dir = kok_cift("Ks_direksiyon", HT2, _euler(R_dir))
    ROOT = kok_bis
    # aynakol: orta gobek cevresinde donen takim (disliler, kranklar, pedallar): "pedal" etkilesiminde cevrilir
    ayn_a, kok_ayn = kok_cift("Ks_aynakol", BB)
    POZ['aynakol'] = ayn_a
    POZ['pedallar'] = []
    ROOT = kok_bis
    mtb_teker(RA[0], False, mt)
    ROOT = kok_dir
    mtb_teker(FA[0], True, mt)
    ROOT = kok_bis

    # ------------------------------------------------------------ kadro
    def tup(p0, p1, r0, r1, yassi=1.0, sark=0.0, mat=None, a=0.0, b=1.0, ek=0.0, n=24, ad="Kadro"):
        """p0 -> p1 arasinda incelen (r0 -> r1; y yonundeki yari en) oval (yassi: duzlem ici / y orani) boru; sark: ortasinin
        asagi kavsi. a .. b: borunun yalniz o araligi (grafik bantlari ayni yuzeye oturur; ek: yaricapa eklenir)."""
        pts = [(p0[0] + (p1[0] - p0[0]) * i / float(n), 0.0, p0[2] + (p1[2] - p0[2]) * i / float(n) - sark * math.sin(math.pi * i / float(n)))
               for i in range(n + 1)]
        i0 = int(round(a * n))
        i1 = max(i0 + 1, int(round(b * n)))
        t0, t1 = i0 / float(n), i1 / float(n)
        return yol_boru(pts[i0:i1 + 1], 1.0, mat or boya, segs=24, yassi=yassi, r_fn=lambda t: r0 + (r1 - r0) * (t0 + (t1 - t0) * t) + ek, ad=ad)

    def birim(p0, p1):
        d = Vector(p1) - Vector(p0)
        return tuple(d.normalized())

    UST = (ST_UB, HT_UB, 0.0170, 0.0200, 1.12, 0.006)      # ust boru: hafif kavisli, one dogru kalinlasir
    ALT = (BB, HT_AB, 0.0225, 0.0250, 1.28, 0.0)           # alt boru: yuksek oval
    SELE_B = (BB, ST_UST, 0.0180, 0.0162, 1.0, 0.0)        # sele borusu: orta gobege dogru kalinlasir
    for (p0, p1, r0, r1, ys, sk) in (UST, ALT, SELE_B):
        tup(p0, p1, r0, r1, ys, sk)
    boru(v2(HT2, ax, -0.004), v2(HTU, ax, 0.004), 0.0262, boya, bevel=0.002, segs=28, r2=0.0232)       # furs borusu (alta dogru genisler)
    cyl(0.0240, 0.073, boya, BB, axis='Y', bevel=0.002, segs=28)
    boru(v2(ST_UB, st, 0.058), ara(ST_UB, HT_UB, 0.17), 0.0095, boya, segs=14)                         # sele borusu destegi (ucgen)
    d_ust, d_alt = birim(ST_UB, HT_UB), birim(BB, HT_AB)
    # kaynak dikisleri (boyali): ust / alt boru - furs borusu, ust boru - sele borusu, alt boru ve sele borusu - orta gobek
    kaynak(tuple(Vector(HT_UB) - Vector(d_ust) * 0.0235), d_ust, 0.0207, boya, yassi=1.12)
    kaynak(tuple(Vector(HT_AB) - Vector(d_alt) * 0.0262), d_alt, 0.0258, boya, yassi=1.28)
    kaynak(tuple(Vector(ST_UB) + Vector(d_ust) * 0.0180), d_ust, 0.0176, boya, yassi=1.12)
    kaynak(tuple(Vector(BB) + Vector(d_alt) * 0.0262), d_alt, 0.0232, boya, yassi=1.28)
    kaynak(v2(BB, st, 0.0262), (st[0], 0.0, st[1]), 0.0186, boya)
    kaynak(v2(BB, st, 0.402), (st[0], 0.0, st[1]), 0.0168, boya, kal=0.0022)
    # siyah grafik seritler (yazi yok) ve ince gumus cizgiler: borunun kendi yuzeyinde (ayni kesit, 0.6 mm disarida)
    for (B_, a_, b_, m_) in ((ALT, 0.30, 0.42, grafik), (ALT, 0.435, 0.447, cizgi), (ALT, 0.462, 0.482, grafik), (ALT, 0.650, 0.662, cizgi),
                             (ALT, 0.675, 0.790, grafik), (UST, 0.555, 0.680, grafik), (UST, 0.695, 0.708, cizgi), (UST, 0.722, 0.742, grafik),
                             (SELE_B, 0.50, 0.62, grafik), (SELE_B, 0.635, 0.650, cizgi)):
        tup(B_[0], B_[1], B_[2], B_[3], B_[4], B_[5], mat=m_, a=a_, b=b_, ek=0.0006, n=192, ad="Kadro_grafik")
    # furs arma plakasi (yazisiz), furs takimi (siyah canaklar)
    arma_p = v2(v2(HT2, ax, 0.060), ileri, 0.0250)
    box((0.0020, 0.022, 0.034), alu, arma_p, rot=(0, egim, 0), bevel=0.0008, seg=2)
    box((0.0024, 0.012, 0.020), grafik, v2(arma_p, ileri, 0.0004), rot=(0, egim, 0), bevel=0.0006, seg=2)
    boru(v2(HT2, ax, -0.012), v2(HT2, ax, -0.003), 0.0275, siyah, bevel=0.002, segs=28)
    boru(v2(HTU, ax, 0.003), v2(HTU, ax, 0.011), 0.0240, siyah, bevel=0.002, segs=28, r2=0.0190)
    # arka ucgen: kavisli ust / alt arka borular, kopruler, kadro uclari, aktarici kulagi, disk ayaklari
    alt_arka = {}
    for sy in (-1, 1):
        yol_boru(egri([(ST_UB[0] - 0.004, sy * 0.018, ST_UB[2] + 0.006), (0.20, sy * 0.056, 0.52), (0.03, sy * 0.066, R + 0.03)], 10),
                 0.0088, boya, segs=12, r_fn=lambda t: 1.0 - 0.15 * t, ad="Kadro_ust_arka")
        alt_arka[sy] = egri([(BB[0] - 0.01, sy * 0.028, BB[2]), (0.345, sy * 0.040, 0.312), (0.26, sy * 0.060, 0.325), (0.03, sy * 0.066, R - 0.002)], 10)
        yol_boru(alt_arka[sy], 0.0095, boya, segs=12, r_fn=lambda t: 1.0 - 0.18 * t, yassi=1.30, ad="Kadro_alt_arka")
        prism([(-0.035, -0.020), (0.030, -0.028), (0.042, 0.010), (0.032, 0.045), (-0.010, 0.040)], 0.006, boya, loc=(0.0, sy * 0.066, R), bevel=0.001, seg=2)
        kaynak((ST_UB[0] - 0.012, sy * 0.021, ST_UB[2] - 0.004), (-0.55, sy * 0.20, -0.80), 0.0092, boya, kal=0.0020, n=32)
        kaynak((BB[0] - 0.030, sy * 0.030, BB[2] + 0.001), (-1.0, sy * 0.14, 0.08), 0.0110, boya, kal=0.0020, n=32)
    boru((0.270, -0.032, 0.600), (0.270, 0.032, 0.600), 0.0070, boya, segs=12)                    # ust arka kopru (lastigin ustunde)
    boru((0.385, -0.036, 0.310), (0.385, 0.036, 0.310), 0.0075, boya, segs=12)                    # alt arka kopru
    yol_boru(alt_arka[-1][11:25], 0.0118, kumas('#17181A', 0.9, 620.0, 0.0), segs=12, yassi=1.28, ad="Zincir_koruyucu")   # zincir tarafi kilifi
    prism([(-0.014, -0.018), (0.016, -0.022), (0.014, -0.060), (0.004, -0.070), (-0.008, -0.064)], 0.005, alu, loc=(0.004, -0.0715, R), bevel=0.001, seg=2)   # aktarici kulagi
    # matara civatalari (alt borunun ustunde), kablo kilavuzlari (alt borunun altinda, ust borunun sol altinda)
    n_alt = (d_alt[2], 0.0, -d_alt[0])             # alt borunun duzlem ici normali (one / asagi)

    def Q(t, uzak, y=0.0):
        """Alt borunun ekseninde t noktasi, normal boyunca uzak kadar (arti: one / asagi), yanda y."""
        p = ara(BB, HT_AB, t)
        return (p[0] + n_alt[0] * uzak, y, p[2] + n_alt[2] * uzak)

    def alt_h(t):
        return (ALT[2] + (ALT[3] - ALT[2]) * t) * ALT[4]
    borular([(Q(t, -alt_h(t) + 0.001), Q(t, -alt_h(t) - 0.0035), 0.0042) for t in (0.52, 0.62)], alu, "Matara_civata", 6)
    for t in (0.18, 0.50, 0.84):
        box((0.014, 0.030, 0.007), siyah_p, Q(t, alt_h(t) + 0.0025), rot=(0, -math.atan2(d_alt[2], d_alt[0]), 0), bevel=0.002, seg=2)
    for t in (0.20, 0.50, 0.80):
        p = ara(ST_UB, HT_UB, t)
        box((0.012, 0.007, 0.008), siyah_p, (p[0], 0.0205, p[2] - 0.006 * math.sin(math.pi * t) - 0.004), bevel=0.002, seg=2)
    # orta gobek kapaklari, sele kelepcesi (hizli sokme kollu), sele diregi ve olcu cizgileri
    for sy in (-1, 1):
        cyl(0.0195, 0.008, siyah, (BB[0], sy * 0.040, BB[2]), axis='Y', bevel=0.002, segs=24)
    cyl(0.0212, 0.017, siyah, v2(BB, st, 0.414), rot=yonel(BB, ST_UST), bevel=0.002, segs=24)
    kl = v2(BB, st, 0.414)
    borular([((kl[0] - 0.024, -0.013, kl[2] - 0.006), (kl[0] - 0.024, 0.013, kl[2] - 0.006), 0.0036)], alu, "Sele_kelepce_civata", 8)
    box((0.012, 0.016, 0.015), siyah, (kl[0] - 0.021, 0.0, kl[2] - 0.006), bevel=0.003, seg=2)
    yol_boru(egri([(kl[0] - 0.024, -0.014, kl[2] - 0.006), (kl[0] - 0.020, -0.026, kl[2] - 0.004), (kl[0] + 0.008, -0.029, kl[2] + 0.004),
                   (kl[0] + 0.036, -0.026, kl[2] + 0.014)], 6), 0.0036, alu, segs=8, yassi=1.8, ad="Sele_kelepce_kol")
    boru(ST_UST, SP, 0.0135, siyah, segs=20)
    for t in (0.22, 0.30, 0.38, 0.46):
        boru(ara(ST_UST, SP, t), ara(ST_UST, SP, t + 0.012), 0.0138, cizgi, segs=20)
    # ------------------------------------------------------------ sele (dikisli), raylar, kelepce, arka reflektor
    sx0, sz0 = SP[0] - 0.016, SP[2] + 0.033        # selenin x kaymasi ve ust yuksekligi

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
    ag(sele, 28, 26, mt['sele'], kapali_u=True, ad="Mtb_sele", sub=1)
    for u0 in (0.105, 0.895):                      # ust kenar boyunca dikis (kesik iplik), iki yanda
        yol_tekrar([sele(u0, 0.10 + 0.80 * i / 40.0) for i in range(41)], lambda i: (0.0, 0.0, 1.0), 0.0042, (0.0042, 0.0012, 0.0008), mt['iplik'],
                   "Mtb_sele_dikis", kayma=0.0002, bosluk=0.0030)
    yol_tekrar([sele(0.105 + 0.79 * i / 24.0, 0.905) for i in range(25) if not 0.2 < i / 24.0 < 0.8], lambda i: (0.0, 0.0, 1.0), 0.0042,
               (0.0042, 0.0012, 0.0008), mt['iplik'], "Mtb_sele_dikis", kayma=0.0002, bosluk=0.0030)
    ag(lambda u, v: (sele(0.0, 0.22 + 0.56 * v)[0], (u - 0.5) * 0.013 * math.sin(math.pi * (0.08 + 0.84 * v)), sele(0.0, 0.22 + 0.56 * v)[2] + 0.0003),
       4, 20, mt['sele_yan'], ad="Mtb_sele_kanal")                                                  # ortadaki rahatlama kanali
    for sy in (-1, 1):
        yol_boru(egri([(sx0 + 0.095, sy * 0.012, sz0 - 0.014), (sx0 + 0.04, sy * 0.021, sz0 - 0.030), (sx0 - 0.05, sy * 0.021, sz0 - 0.030),
                       (sx0 - 0.115, sy * 0.036, sz0 - 0.012)], 6), 0.0032, celik, segs=8, ad="Sele_ray")
    box((0.042, 0.050, 0.016), siyah, (SP[0] - 0.004, 0, SP[2] + 0.002), bevel=0.003, seg=2)
    borular([((SP[0] - 0.004, 0.0, SP[2] - 0.012), (SP[0] - 0.004, 0.0, SP[2] - 0.004), 0.0040)], alu, "Sele_civata", 6)
    rp = v2(BB, st, 0.505)
    box((0.016, 0.020, 0.018), siyah_p, (rp[0] - 0.014, 0, rp[2]), rot=(0, -(math.pi / 2 - sa), 0), bevel=0.003, seg=2)
    box((0.010, 0.054, 0.036), siyah_p, (rp[0] - 0.024, 0, rp[2]), rot=(0, -(math.pi / 2 - sa), 0), bevel=0.003, seg=2)
    box((0.006, 0.050, 0.032), mt['ref_k'], (rp[0] - 0.0285, 0, rp[2] - 0.0012), rot=(0, -(math.pi / 2 - sa), 0), bevel=0.002, seg=2)   # arka reflektor
    # ------------------------------------------------------------ amortisorlu catal (direksiyon kokunde)
    ROOT = kok_dir
    LEG_Y = 0.062

    def bacak(t, sy, dx=0.0):
        p = v2(FA, ax, t)
        return (p[0] + dx, sy * LEG_Y, p[2])
    tac_u = v2(FA, ax, 0.492)
    boru(v2(TAC, ax, -0.018), v2(TAC, ax, 0.016), 0.0255, siyah, bevel=0.003, segs=24)             # tacin furs yuvasi
    for sy in (-1, 1):
        yol_boru(egri([(TAC[0], sy * 0.012, TAC[2]), ((TAC[0] + tac_u[0]) / 2 - 0.004, sy * 0.036, (TAC[2] + tac_u[2]) / 2), (tac_u[0], sy * LEG_Y, tac_u[2])], 6),
                 0.0150, siyah, segs=14, yassi=1.05, r_fn=lambda t: 1.10 - 0.12 * math.sin(math.pi * t), ad="Catal_tac")
        boru(bacak(0.474, sy), bacak(0.508, sy), 0.0198, siyah, bevel=0.003, segs=24)              # tacin bacak kelepcesi
        boru(bacak(0.345, sy), bacak(0.476, sy), 0.0150, krom, segs=24)                            # ic boru (parlak gumus)
        boru(bacak(0.024, sy), bacak(0.372, sy), 0.0192, siyah, bevel=0.002, segs=24, r2=0.0212)   # dis govde (siyah)
        boru(bacak(0.370, sy), bacak(0.386, sy), 0.0224, siyah_p, bevel=0.0015, segs=24)           # toz kecesi
        boru(bacak(0.386, sy), bacak(0.389, sy), 0.0165, alu, segs=24)                             # kece yayi
        box((0.032, 0.016, 0.056), siyah, (FA[0] + 0.004, sy * 0.0575, FA[2] + 0.010), rot=(0, egim, 0), bevel=0.004, seg=2)   # kadro ucu dokumu
        for (a_, b_, m_) in ((0.150, 0.215, boya), (0.228, 0.236, cizgi), (0.128, 0.136, cizgi)):  # govdede grafik bantlari (yazisiz)
            boru(bacak(a_, sy), bacak(b_, sy), 0.0192 + (0.0212 - 0.0192) * (b_ - 0.024) / 0.348 + 0.0005, m_, segs=24)
    boru(bacak(0.508, 1), bacak(0.516, 1), 0.0125, siyah_p, bevel=0.002, segs=18)                  # sol: hava kapagi
    boru(bacak(0.508, -1), bacak(0.520, -1), 0.0138, mt['mavi'], bevel=0.002, segs=18)             # sag: kilit dugmesi (mavi)
    box((0.030, 0.008, 0.006), mt['mavi'], v2(bacak(0.517, -1), ileri, -0.014), rot=(0, egim, 0.5), bevel=0.002, seg=2)
    boru(bacak(0.010, -1), bacak(0.024, -1), 0.0085, mt['kirmizi'], bevel=0.0015, segs=14)         # geri donus ayari (kirmizi)
    yol_boru(egri([bacak(0.345, -1.0), bacak(0.392, -0.80, 0.026), bacak(0.405, 0.0, 0.032), bacak(0.392, 0.80, 0.026), bacak(0.345, 1.0)], 8),
             0.0115, siyah, segs=12, yassi=1.35, ad="Catal_kemer")
    # on fren kaliperi (sol: +y; bacagin arkasinda, diski kavrar) ve adaptoru
    ON_KAL_A = math.radians(149.0)

    def kaliper(merkez_x, merkez_z, aci, disk_y):
        """Disk kaliperi (aks merkezinden aci yonunde, diskin dis kenarinda). Yerel: x teget, z disa (radyal), y aks."""
        rk_ = 0.076
        kk = kok_ac_alt("Ks_kaliper", (merkez_x + rk_ * math.cos(aci), disk_y, merkez_z + rk_ * math.sin(aci)), (0, -(aci - math.pi / 2), 0))
        for sy in (-1, 1):
            box((0.054, 0.0125, 0.030), siyah, (0, sy * 0.0085, 0), bevel=0.004, seg=2)             # iki yarim govde
            cyl(0.0105, 0.005, siyah, (0, sy * 0.0165, -0.002), axis='Y', bevel=0.0015, segs=16)   # piston kapagi
        box((0.040, 0.030, 0.008), siyah, (0, 0, 0.0170), bevel=0.003, seg=2)                       # kopru
        box((0.020, 0.004, 0.012), mt['kirmizi'], (0, 0, 0.0225), bevel=0.001, seg=2)               # balata pimi / yay
        borular([((sx * 0.020, -0.016, 0.008), (sx * 0.020, 0.016, 0.008), 0.0030) for sx in (-1, 1)], alu, "Kaliper_civata", 6)
        box((0.074, 0.008, 0.012), siyah, (0, 0.0190, -0.006), bevel=0.003, seg=2)                  # adaptor (kadroya / catala)
        borular([((sx * 0.031, 0.0150, -0.006), (sx * 0.031, 0.0265, -0.006), 0.0036) for sx in (-1, 1)], alu, "Kaliper_civata", 6)
        cyl(0.0055, 0.010, alu, (0.022, 0.0170, 0.012), axis='Y', bevel=0.001, segs=10)             # hortum rekoru
        kok_kapat_ust()
        return kk
    kaliper(FA[0], FA[2], ON_KAL_A, MTB_DISK_Y[1])
    kal_o = (FA[0] + 0.076 * math.cos(ON_KAL_A), MTB_DISK_Y[1] + 0.019, FA[2] + 0.076 * math.sin(ON_KAL_A))
    box((0.040, 0.014, 0.020), siyah, ((kal_o[0] + bacak(0.045, 1)[0]) / 2 + 0.004, LEG_Y - 0.004, (kal_o[2] + bacak(0.045, 1)[2]) / 2), rot=(0, 0.45, 0), bevel=0.004, seg=2)
    # ------------------------------------------------------------ kokpit: bogaz, gidon, elcikler, fren ve vites kollari, zil
    GS = v2(HTU, ax, 0.036)
    BAR = (GS[0] + 0.058, 0.0, GS[2] + 0.004)
    boru(v2(HTU, ax, 0.011), v2(HTU, ax, 0.017), 0.0180, siyah, segs=20)                           # ara halkalar
    boru(v2(GS, ax, -0.019), v2(GS, ax, 0.019), 0.0200, siyah, bevel=0.002, segs=22)
    cyl(0.0155, 0.004, siyah_p, v2(GS, ax, 0.021), rot=yonel(HT2, HTU), bevel=0.001, segs=18)
    borular([(v2(GS, ax, 0.021), v2(GS, ax, 0.0255), 0.0040)], alu, "Bogaz_civata", 6)
    boru(GS, BAR, 0.0165, siyah, segs=18)
    cyl(0.0210, 0.048, siyah, BAR, axis='Y', bevel=0.003, segs=22)
    box((0.010, 0.050, 0.044), siyah, (BAR[0] + 0.0175, 0, BAR[2]), bevel=0.004, seg=2)             # on yuz plakasi
    borular([((BAR[0] + 0.020, sy * 0.017, BAR[2] + sz * 0.015), (BAR[0] + 0.0255, sy * 0.017, BAR[2] + sz * 0.015), 0.0034) for sy in (-1, 1) for sz in (-1, 1)] +
            [((GS[0] - 0.022, -0.014, GS[2] + sz * 0.009), (GS[0] - 0.022, 0.014, GS[2] + sz * 0.009), 0.0032) for sz in (-1, 1)], alu, "Bogaz_civata", 6)
    GD = [(0.335, -0.030, 0.007), (0.220, -0.016, 0.007), (0.110, -0.002, 0.004), (0.045, 0.0, 0.0)]      # (|y|, dx, dz): hafif yukselen, geriye suzulen gidon

    def gidon(y):
        """Gidon ekseninin |y|'deki noktasi -> (x, z) (kontrol noktalari arasinda dogrusal)."""
        y = abs(y)
        if y <= GD[-1][0]:
            return (BAR[0], BAR[2])
        for (y1, dx1, dz1), (y0, dx0, dz0) in zip(GD, GD[1:]):
            if y <= y1:
                f = (y - y0) / (y1 - y0)
                return (BAR[0] + dx0 + (dx1 - dx0) * f, BAR[2] + dz0 + (dz1 - dz0) * f)
        return (BAR[0] + GD[0][1], BAR[2] + GD[0][2])
    yol_boru(egri([(BAR[0] + dx, -y, BAR[2] + dz) for (y, dx, dz) in GD] + [(BAR[0] + dx, y, BAR[2] + dz) for (y, dx, dz) in reversed(GD)], 8),
             0.0111, siyah, segs=14, ad="Gidon")
    for sy in (-1, 1):
        def tut(u, v, sy=sy):
            a = 2 * math.pi * u
            gx, gz = gidon(0.208 + 0.127 * v)
            r = 0.0158 + 0.0010 * math.sin(v * 24.0 * math.pi) * yumusak(0.06, 0.16, v) * yumusak(0.94, 0.84, v) + 0.0018 * yumusak(0.90, 1.0, v)
            return (gx + r * math.cos(a), sy * (0.208 + 0.127 * v), gz + r * math.sin(a))
        ag(tut, 20, 56, kc, kapali_u=True, ad="Tutamak")
        for yk in (0.2105, 0.3325):                                                                # kilit halkalari
            gx, gz = gidon(yk)
            cyl(0.0172, 0.006, alu, (gx, sy * yk, gz), axis='Y', bevel=0.001, segs=20)
        gx, gz = gidon(0.3365)
        cyl(0.0150, 0.004, siyah_p, (gx, sy * 0.3375, gz), axis='Y', bevel=0.0015, segs=18)        # gidon tapasi
        # fren kolu: kelepce, hazne govdesi, iki parmaklik kol
        gx, gz = gidon(0.186)
        cyl(0.0140, 0.012, siyah, (gx, sy * 0.186, gz), axis='Y', bevel=0.002, segs=16)
        box((0.040, 0.017, 0.020), siyah, (gx + 0.022, sy * 0.190, gz - 0.002), rot=(0, 0.25, 0), bevel=0.005, seg=2)
        cyl(0.0050, 0.008, alu, (gx + 0.036, sy * 0.190, gz - 0.006), axis='Y', bevel=0.001, segs=10)
        yol_boru(egri([(gx + 0.034, sy * 0.192, gz - 0.008), (gx + 0.056, sy * 0.218, gz - 0.014), (gx + 0.054, sy * 0.266, gz - 0.012),
                       (gx + 0.042, sy * 0.306, gz - 0.008)], 6), 0.0042, siyah, segs=8, yassi=1.7, ad="Fren_kolu")
        # vites kolu: govde, gosterge penceresi, basparmak ve isaret parmagi tetikleri
        gx, gz = gidon(0.156)
        cyl(0.0138, 0.010, siyah_p, (gx, sy * 0.156, gz), axis='Y', bevel=0.002, segs=16)
        box((0.036, 0.028, 0.021), siyah_p, (gx - 0.006, sy * 0.156, gz - 0.019), bevel=0.006, seg=2)
        box((0.013, 0.011, 0.002), cizgi, (gx + 0.002, sy * 0.156, gz - 0.0082), bevel=0.0006, seg=2)
        box((0.004, 0.0022, 0.0024), mt['ref_t'], (gx + 0.002, sy * 0.1575, gz - 0.0076), bevel=0.0, seg=2)
        box((0.012, 0.024, 0.006), siyah_p, (gx - 0.030, sy * 0.170, gz - 0.025), rot=(0, 0.3, 0), bevel=0.002, seg=2)
        box((0.010, 0.016, 0.005), siyah_p, (gx + 0.016, sy * 0.172, gz - 0.026), rot=(0, -0.2, 0), bevel=0.002, seg=2)
    # zil (sag: -y, bogazin yaninda): "zil" etkilesiminde kubbe ve tokmak kolu oynar
    n_zil = len(OBJS)
    zx, zz = gidon(0.100)
    cyl(0.0135, 0.010, siyah_p, (zx, -0.100, zz), axis='Y', bevel=0.002, segs=16)
    cyl(0.0060, 0.008, siyah_p, (zx - 0.003, -0.100, zz + 0.014), bevel=0.001, segs=10)
    POZ['zil'] = lathe([(0.0, 0.0170), (0.0120, 0.0150), (0.0205, 0.0070), (0.0222, 0.0), (0.0, 0.0)], krom, (zx - 0.003, -0.100, zz + 0.016), sub=1, segs=28)
    POZ['zil_kol'] = box((0.007, 0.016, 0.005), siyah_p, (zx - 0.003, -0.126, zz + 0.019), bevel=0.001, seg=2)
    GRUP['zil'] = list(OBJS[n_zil:])
    # on beyaz reflektor (bogazin onunde, ayakli)
    borular([((BAR[0] + 0.020, 0.0, BAR[2] - 0.018), (BAR[0] + 0.034, 0.0, BAR[2] - 0.034), 0.0040)], siyah_p, "Reflektor_ayak", 8)
    box((0.010, 0.056, 0.034), siyah_p, (BAR[0] + 0.037, 0, BAR[2] - 0.040), bevel=0.003, seg=2)
    box((0.006, 0.052, 0.030), mt['ref_b'], (BAR[0] + 0.0415, 0, BAR[2] - 0.040), bevel=0.002, seg=2)
    # on fren hortumu: sol koldan catalin sol bacaginin disindan kalipere
    lx, lz = gidon(0.190)
    yol_boru(egri([(lx + 0.040, 0.186, lz - 0.004), (lx + 0.120, 0.125, lz + 0.008), (lx + 0.130, 0.088, lz - 0.110), bacak(0.415, 1.30, 0.020),
                   bacak(0.300, 1.40, 0.0), bacak(0.180, 1.30, -0.020), (kal_o[0] + 0.012, kal_o[1] - 0.002, kal_o[2] + 0.030)], 10),
             0.0026, kablo, segs=7, ad="Kablo")
    box((0.010, 0.008, 0.012), siyah_p, bacak(0.300, 1.36), bevel=0.002, seg=2)                    # hortum kilavuzu
    # ------------------------------------------------------------ kadro tarafindaki kablolar
    ROOT = kok_bis
    kaliper(RA[0], RA[2], math.radians(38.0), MTB_DISK_Y[0])
    kal_a = (0.076 * math.cos(math.radians(38.0)), MTB_DISK_Y[0] + 0.019, R + 0.076 * math.sin(math.radians(38.0)))
    box((0.016, 0.012, 0.040), boya, (kal_a[0] - 0.008, 0.058, kal_a[2] + 0.004), rot=(0, 0.5, 0), bevel=0.003, seg=2)     # disk ayagi (kadroda)

    def ust_alt(t):
        p = ara(ST_UB, HT_UB, t)
        return (p[0], 0.0215, p[2] - 0.006 * math.sin(math.pi * t) - 0.004)
    rx, rz_ = gidon(0.190)
    # arka fren: sag kol -> furs borusunun onunden -> ust borunun sol alti -> sol ust arka boru -> arka kaliper
    yol_boru(egri([_don((rx + 0.040, -0.186, rz_ - 0.004), HT2, R_dir), _don((rx + 0.130, -0.100, rz_ + 0.020), HT2, R_dir),
                   (HT_UB[0] + 0.050, 0.020, HT_UB[2] + 0.020), ust_alt(0.80), ust_alt(0.50), ust_alt(0.20), (0.262, 0.046, 0.596), (0.150, 0.068, 0.490),
                   (kal_a[0] + 0.020, kal_a[1] - 0.002, kal_a[2] + 0.030)], 10), 0.0026, kablo, segs=7, ad="Kablo")
    # vites kablolari: iki koldan alt borunun altindaki kilavuzlara; sag (arka aktarici) zincir tarafindaki alt arka borudan
    # aktariciya kavisle girer, sol (on aktarici) orta gobegin arkasindan yukari cikar
    for sy in (-1, 1):
        vx, vz = gidon(0.156)
        bas = [_don((vx + 0.010, sy * 0.150, vz - 0.016), HT2, R_dir), _don((vx + 0.115, sy * 0.075, vz + 0.004), HT2, R_dir),
               (HT_AB[0] + 0.046, sy * 0.014, HT_AB[2] - 0.010), Q(0.84, alt_h(0.84) + 0.0035, sy * 0.007), Q(0.50, alt_h(0.50) + 0.0035, sy * 0.007),
               Q(0.18, alt_h(0.18) + 0.0035, sy * 0.007), (BB[0] + 0.004, sy * 0.014, BB[2] - 0.0275)]
        if sy < 0:
            son = [(0.335, -0.046, 0.329), (0.200, -0.066, 0.344), (0.075, -0.080, 0.362), (-0.030, -0.086, 0.330), (-0.022, -0.082, 0.286), (0.012, -0.078, 0.276)]
        else:
            son = [(BB[0] - 0.030, 0.006, BB[2] - 0.004), (BB[0] - 0.052, -0.010, BB[2] + 0.060), (BB[0] - 0.050, -0.030, BB[2] + 0.118)]
        yol_boru(egri(bas + son, 10), 0.0022, kablo, segs=6, ad="Kablo")
    # ------------------------------------------------------------ aynakol takimi (aynakol kokunde: "pedal" etkilesimi)
    ROOT = kok_ayn
    n_ayn = len(OBJS)
    yz = -0.0585                                   # zincir hatti
    for (r, dn, y) in ((0.0890, 44, yz), (0.0660, 32, yz + 0.0075), (0.0460, 22, yz + 0.0150)):
        ring_prism(_disli(r, dn, 0.006), _cember(r - 0.014, dn * 4), 0.0022, mt['ayna'], loc=(BB[0], y, BB[2]), bevel=0.0, seg=2)
    for k in range(4):                                                                             # orumcek kollari ve disli civatalari
        a = 2 * math.pi * k / 4 + 0.5
        yol_boru([(BB[0], yz - 0.004, BB[2]), (BB[0] + 0.040 * math.cos(a), yz - 0.0035, BB[2] + 0.040 * math.sin(a)),
                  (BB[0] + 0.078 * math.cos(a), yz - 0.0025, BB[2] + 0.078 * math.sin(a))], 0.0090, siyah, segs=10, yassi=0.45,
                 r_fn=lambda t: 1.25 - 0.45 * t, ad="Orumcek")
    borular([((BB[0] + 0.070 * math.cos(2 * math.pi * k / 4 + 0.5), yz - 0.0075, BB[2] + 0.070 * math.sin(2 * math.pi * k / 4 + 0.5)),
              (BB[0] + 0.070 * math.cos(2 * math.pi * k / 4 + 0.5), yz + 0.0165, BB[2] + 0.070 * math.sin(2 * math.pi * k / 4 + 0.5)), 0.0042) for k in range(4)],
            alu, "Ayna_civata", 6)
    cyl(0.0230, 0.014, siyah, (BB[0], yz - 0.007, BB[2]), axis='Y', bevel=0.003, segs=24)
    borular([((BB[0], -0.086, BB[2]), (BB[0], 0.076, BB[2]), 0.0085)], celik, "Krank_mili", 12)
    for (sy, kx, kz) in ((-1, 0.118, -0.122), (1, -0.118, 0.122)):
        y0 = -0.074 if sy < 0 else 0.064
        p0, p1 = (BB[0], y0, BB[2]), (BB[0] + kx, y0 + sy * 0.006, BB[2] + kz)
        yol_boru([p0, ara(p0, p1, 0.5), p1], 0.0118, siyah, segs=10, yassi=0.55, r_fn=lambda t: 1.18 - 0.36 * t, ad="Krank")
        cyl(0.0165, 0.016, siyah, p0, axis='Y', bevel=0.003, segs=18)
        cyl(0.0125, 0.015, siyah, p1, axis='Y', bevel=0.002, segs=16)
        cyl(0.0070, 0.004, alu, (p0[0], p0[1] + sy * 0.009, p0[2]), axis='Y', bevel=0.001, segs=6)
        # pedal: mil, govde cercevesi, tutunma pimleri, on / arka turuncu reflektor
        py = p1[1] + sy * 0.058
        borular([(p1, (p1[0], p1[1] + sy * 0.104, p1[2]), 0.0050)], celik, "Pedal_mili", 10)
        POZ['pedallar'].append((kok_ac_alt("Ks_pedal", (p1[0], py, p1[2]), (0, math.radians(10.0 * sy), 0)), math.radians(10.0 * sy)))
        cyl(0.0095, 0.070, siyah, (0, 0, 0), axis='Y', bevel=0.002, segs=12)
        for dx in (-0.045, 0.045):
            box((0.011, 0.096, 0.017), siyah, (dx, 0, 0), bevel=0.003, seg=2)
            box((0.004, 0.052, 0.011), mt['ref_t'], (dx + math.copysign(0.0062, dx), 0, 0), bevel=0.001, seg=2)
        for dy in (-0.046, 0.0, 0.046):
            box((0.100 if dy else 0.086, 0.006, 0.013), siyah, (0, dy, 0), bevel=0.0015, seg=2)
        borular([((dx, dy, sz * 0.006), (dx, dy, sz * 0.0115), 0.0016) for dx in (-0.045, 0.045) for dy in (-0.036, -0.012, 0.012, 0.036) for sz in (-1, 1)],
                alu, "Pedal_pim", 5)
        kok_kapat_ust()
    GRUP['pedal'] = list(OBJS[n_ayn:])
    ROOT = kok_bis
    # ------------------------------------------------------------ kaset (7'li; ictekiler buyuk), kilit halkasi
    for i in range(7):
        r = 0.0570 - i * 0.0048
        dn = max(11, int(round(2 * math.pi * r / 0.0127)))
        ring_prism(_disli(r, dn, 0.005), _cember(0.0190, dn * 4), 0.0018, mt['disli'], loc=(0.0, -0.0385 - i * 0.0040, R), bevel=0.0, seg=2)
    cyl(0.0190, 0.030, mt['disli'], (0.0, -0.0500, R), axis='Y', bevel=0.001, segs=20)
    cyl(0.0150, 0.004, siyah, (0.0, -0.0655, R), axis='Y', bevel=0.001, segs=20)
    delikli_halka(0.0200, 0.0640, 48, 3, lambda i, j: not (j == 1 and i % 6 in (1, 2, 3, 4)), siyah_p, (0.0, -0.0345, R), 0.0015, "Kaset_koruyucu")
    # ------------------------------------------------------------ arka aktarici: govde, paralelkenar, kafes, disli makaralar
    G, T, rm = (0.022, 0.268), (0.038, 0.195), 0.0210
    box((0.022, 0.020, 0.024), siyah, (0.006, -0.079, R - 0.058), bevel=0.005, seg=2)             # ust mafsal (kulaga)
    borular([((0.006, -0.068, R - 0.058), (0.006, -0.091, R - 0.058), 0.0048)], alu, "Aktarici_civata", 6)
    for dz in (-0.007, 0.007):                                                                     # paralelkenar plakalari
        box((0.044, 0.004, 0.009), siyah, (0.022, -0.086, R - 0.068 + dz), rot=(0, 0.45, 0.35), bevel=0.0015, seg=2)
    box((0.026, 0.022, 0.026), siyah, (0.030, -0.074, R - 0.080), bevel=0.006, seg=2)             # alt mafsal (kafese)
    borular([((0.026, -0.090, R - 0.066), (-0.004, -0.092, R - 0.044), 0.0032)], alu, "Aktarici_ayar", 6)       # kablo ayar vidasi
    km_ = ((G[0] + T[0]) / 2, (G[1] + T[1]) / 2)
    kb = math.atan2(G[0] - T[0], G[1] - T[1])
    for dy in (-0.0056, 0.0056):
        box((0.019, 0.0014, math.hypot(G[0] - T[0], G[1] - T[1]) + 0.032), siyah, (km_[0], yz + dy, km_[1]), rot=(0, kb, 0), bevel=0.0006, seg=2)
    for c in (G, T):
        ring_prism(_disli(rm - 0.0035, 11, 0.004), _cember(0.0050, 44), 0.0042, mt['kirmizi'] if c is G else siyah_p, loc=(c[0], yz, c[1]), bevel=0.0, seg=2)
        borular([((c[0], yz - 0.0075, c[1]), (c[0], yz + 0.0075, c[1]), 0.0042)], alu, "Makara_civata", 6)
    # ------------------------------------------------------------ on aktarici: zinciri saran kafes, sele borusuna kelepce
    fz = BB[2] + 0.100
    for dy in (-0.0085, 0.0085):
        box((0.074, 0.0014, 0.026), siyah, (BB[0] - 0.012, yz + dy, fz + 0.006), rot=(0, 0.10, 0), bevel=0.0006, seg=2)
    box((0.030, 0.0184, 0.004), siyah, (BB[0] - 0.040, yz, fz + 0.020), bevel=0.001, seg=2)
    box((0.012, 0.0184, 0.004), siyah, (BB[0] + 0.022, yz, fz - 0.008), bevel=0.001, seg=2)
    fk = v2(BB, st, 0.128)
    box((0.030, 0.050, 0.022), siyah, (fk[0] + 0.004, -0.028, fk[2]), bevel=0.005, seg=2)
    cyl(0.0200, 0.018, siyah, fk, rot=yonel(BB, ST_UST), bevel=0.002, segs=20)
    # ------------------------------------------------------------ zincir (baklali, kapali halka, TEK nesne): aynakol ustu ->
    # arka disli ustu -> arkasindan dolanir -> ust makaranin onunden -> alt makaranin arkasindan / altindan -> aynakol alti
    cr, co = 0.0895, 0.0340
    yol = (_yay2((BB[0], BB[2]), cr, -85.0, 93.0, 28) + _yay2((0.0, R), co, 87.0, 290.0, 16) + _yay2(G, rm, 55.0, -55.0, 8)
           + _yay2(T, rm, 150.0, 280.0, 9))
    zp = _yol_ornekle(yol, 0.0127)
    bakla = []
    for i in range(len(zp)):
        p, q = zp[i], zp[(i + 1) % len(zp)]
        aci = math.atan2(q[1] - p[1], q[0] - p[0])
        orta = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        dy_, boy_ = (0.0036, 0.0086) if i % 2 == 0 else (0.0023, 0.0072)                           # dis plaka cifti / ic plaka cifti
        for sgn in (-1, 1):
            bakla.append(((orta[0], yz + sgn * dy_, orta[1]), (0.0166 if i % 2 == 0 else 0.0150, 0.0010, boy_), (0.0, -aci, 0.0)))
        bakla.append(((p[0], yz, p[1]), (0.0074, 0.0056, 0.0074), (0.0, -aci + 0.785, 0.0)))        # makara / pim
    kutular(bakla, mt['zincir'], "Mtb_zincir")
    # ------------------------------------------------------------ yan sehpa (KAPALI: alt arka boru boyunca geriye yatik; sol: +y)
    box((0.036, 0.026, 0.022), siyah, (0.335, 0.046, 0.296), bevel=0.004, seg=2)
    borular([((0.335, 0.050, 0.292), (0.085, 0.088, 0.300), 0.0080, 0.0068)], siyah, "Yan_sehpa", 12)
    sph(0.0115, kc, (0.078, 0.089, 0.300))
    borular([((0.335, 0.034, 0.296), (0.335, 0.060, 0.296), 0.0040)], alu, "Sehpa_civata", 6)
    kok_kapat()


# ------------------------------------------------------------------ sag taraf: koli rafi (form panellerinin arkasinda kalir)
def raf_ciz():
    """Celik raf (delikli dikmeler, capraz gergi, civatalar), ustunde farkli boy / tonda bantli ve etiketli koliler (kimi yamuk,
    kimi ust uste), bir plastik kasa ve boya kutusu; duvarda yedek dis lastik ve saat (saat_ciz), yerde koliler ve supurge."""
    rnd = random.Random(7)
    dm, tahta = metal('#4A4F55', 0.5, 1.0), ahsap('#6A5136', '#A88660', 0.7, 'X', 8.0, 0.0, 0.9)
    x0, x1, y0, y1 = 1.0, 2.9, -0.52, -0.05
    for x in (x0, x1):
        for y in (y0, y1):
            kutu(x - 0.02, x + 0.02, y - 0.02, y + 0.02, 0.0, 2.25, dm, bevel=0.003)
            for k in range(28):                                         # dikme delikleri
                box((0.012, 0.002, 0.03), duz('#0E0F10', 0.9), (x, y - 0.0205, 0.10 + k * 0.075), bevel=0.0)
            kutu(x - 0.03, x + 0.03, y - 0.03, y + 0.03, 0.0, 0.006, dm, bevel=0.002)
    boru((x0, y1, 0.3), (x1, y1, 2.05), 0.006, dm, segs=8)
    boru((x0, y1, 2.05), (x1, y1, 0.3), 0.006, dm, segs=8)
    renkler = ('#B48A58', '#A87E50', '#C09A68', '#9C7446', '#BE9460')
    for z in (0.22, 0.86, 1.50, 2.12):
        kutu(x0 - 0.02, x1 + 0.02, y0 - 0.02, y1 + 0.02, z - 0.03, z, tahta, bevel=0.004)
        kutu(x0 - 0.022, x1 + 0.022, y0 - 0.024, y0 - 0.018, z - 0.045, z + 0.004, dm, bevel=0.0015)       # on kusak
        for x in (x0, x1):
            cyl(0.006, 0.004, metal('#8E9196', 0.4), (x, y0 - 0.026, z - 0.02), axis='Y', bevel=0.001, segs=6)
        if z > 2.0:
            continue
        x = x0 + 0.07
        while x < x1 - 0.25:
            w, h, d = rnd.uniform(0.22, 0.48), rnd.uniform(0.16, 0.40), rnd.uniform(0.25, 0.4)
            if x + w > x1 - 0.04:
                break
            yk = y0 + 0.04 + d / 2 + rnd.uniform(0.0, 0.05)
            koli(x + w / 2, yk, z, w, d, h, rnd.choice(renkler), rnd.uniform(-0.09, 0.09), rnd.random() < 0.75,
                 rnd.choice(('#C9B58C', '#C9B58C', '#8A6A3C')), rnd.random() < 0.25)
            if h < 0.24 and w > 0.3 and rnd.random() < 0.6:               # ustune kucuk bir koli
                koli(x + w / 2 + rnd.uniform(-0.04, 0.04), yk, z + h + 0.007, w * 0.6, d * 0.7, 0.12, rnd.choice(renkler), rnd.uniform(-0.3, 0.3), True)
            x += w + rnd.uniform(0.025, 0.08)
    # ust rafta plastik kasa ve boya kutusu
    kasa = plastik('#2F5E8C', 0.5)
    kutu(1.25, 1.75, -0.45, -0.12, 2.12, 2.14, kasa, bevel=0.004)
    for (a0, a1, b0, b1) in ((1.25, 1.75, -0.45, -0.435), (1.25, 1.75, -0.135, -0.12), (1.25, 1.265, -0.45, -0.12), (1.735, 1.75, -0.45, -0.12)):
        kutu(a0, a1, b0, b1, 2.14, 2.34, kasa, bevel=0.004)
    lathe([(0.0, 0.2), (0.078, 0.2), (0.082, 0.196), (0.08, 0.19), (0.08, 0.004), (0.076, 0.0), (0.0, 0.0)], metal('#B9BCC0', 0.35, 0.8), (2.3, -0.3, 2.12), sub=0, segs=32)
    yol_boru(egri([(2.22, -0.3, 2.28), (2.24, -0.36, 2.36), (2.3, -0.38, 2.39), (2.36, -0.36, 2.36), (2.38, -0.3, 2.28)], 6), 0.0025, metal('#8E9196', 0.4), segs=6, ad="Kova_sap")
    # duvarda yedek dis lastik (civide), yerde iki koli ve supurge (killi)
    ag(_halka(lambda v, fi: (0.30 + 0.024 * math.cos(2 * math.pi * v) + 0.0012 * (1.0 if math.sin(fi * 50.0) > 0 else 0.0) * max(0.0, math.cos(2 * math.pi * v)),
                             0.02 * math.sin(2 * math.pi * v)), 0, None, (3.45, -0.05, 1.55)), 200, 14, kaucuk(), kapali_u=True, ad="Yedek_lastik")
    boru((3.45, 0.0, 1.862), (3.45, -0.09, 1.87), 0.005, metal('#6E7176', 0.42), segs=8)
    koli(3.30, -0.40, 0.0, 0.50, 0.44, 0.36, '#B48A58', 0.06, True, '#C9B58C', True)
    koli(3.29, -0.41, 0.3675, 0.34, 0.30, 0.24, '#A87E50', -0.15)
    boru((0.72, -0.06, 0.09), (0.66, -0.03, 1.38), 0.012, ahsap('#8A6A40', '#C0A070', 0.6, 'Z', 20.0, 0.0, 0.6), segs=12)
    kutu(0.60, 0.84, -0.10, -0.03, 0.07, 0.11, plastik('#3A6A9A', 0.6), bevel=0.01)
    kil = _mat(('kil',), "Ks_supurge_kil", '#2A2A2C', 0.9, None)
    for i in range(22):
        for j in range(3):
            xx, yy = 0.612 + i * 0.0105, -0.09 + j * 0.022
            boru((xx, yy, 0.072), (xx + 0.006 * math.sin(i * 1.7 + j), yy - 0.008 + 0.006 * math.cos(i * 2.3), 0.002), 0.0045, kil, segs=5, r2=0.0035)
    saat_ciz()


def saat_ciz():
    """Duvar saati (istasyon saati tarzi; 07:10:30). Saten aluminyum kasa (tek parca donel: ic duvar, yuvarlak tac, yan), 14 mm
    iceride mat beyaz kadran; kadrana BASILI (yuzeyde, havada degil) 12 kalin saat cizgisi ve 48 ince dakika cizgisi; siyah akrep
    ve yelkovan, kirmizi saniye ibresi (ucu yuvarlak), gobek; onde duz cam (golge yapmaz: kadrani karartmaz, yalniz hafif yansir).
    Ibreler "saat" yamasinda gizlenir: arayuz kendi ibrelerini ayni oranlarla cizer (Kurulum3D.uss .ke-ibre; gercek saat).
    Kok: duvarda (y = -0.001), yerel z duvardan disari (kameraya), yerel y yukari."""
    n_saat = len(OBJS)
    kok_ac("Ks_saat", (SAAT_X, SAAT_DUVAR_Y, SAAT_Z), (math.pi / 2, 0, 0))
    R = SAAT_R
    # kasa: ic duvar (kadranin arkasindan baslar: kenarda bosluk gorunmez) -> tac (basik yay) -> yan -> arka
    prof = [(R + 0.0002, 0.008), (R + 0.0002, SAAT_KADRAN_Z + 0.011)]
    for k in range(1, 17):
        a = math.pi * (1.0 - k / 16.0)
        prof.append((R + 0.0002 + 0.0087 + 0.0087 * math.cos(a), SAAT_KADRAN_Z + 0.011 + 0.0058 * math.sin(a)))
    prof += [(R + 0.0176, 0.006), (R + 0.0164, 0.0015), (R + 0.014, 0.0), (R - 0.004, 0.0)]
    lathe(prof, aluminyum('#BFC2C6', 0.3), (0, 0, 0), sub=0, segs=128, name="Saat_kasa")
    cyl(R, SAAT_KADRAN_Z - 0.004, duz('#F2EFE7', 0.62), (0, 0, 0.004 + (SAAT_KADRAN_Z - 0.004) / 2), bevel=0.0, segs=128, name="Saat_kadran")
    # basili cizgiler (tek nesne; kadranin 0.1 mm ustunde, 0.2 mm kalin)
    cz = SAAT_KADRAN_Z + 0.0002
    liste = []
    for k in range(60):
        a = 2 * math.pi * k / 60.0
        if k % 5 == 0:
            r0, r1, w = 0.0935 / 0.133 * R, 0.1235 / 0.133 * R, 0.0072
        else:
            r0, r1, w = 0.1150 / 0.133 * R, 0.1235 / 0.133 * R, 0.0021
        rm = (r0 + r1) / 2
        liste.append(((rm * math.sin(a), rm * math.cos(a), cz), (w, r1 - r0, 0.0002), (0, 0, -a)))
    kutular(liste, duz('#141518', 0.5), "Saat_cizgiler")
    # ibreler (yalniz sahne.png'de: arayuz yoksa da saat dolu gorunsun); arayuzdekiyle ayni boy / en / kuyruk
    n_ibre = len(OBJS)
    siyah, kirmizi = duz('#16171A', 0.45), duz('#C8281E', 0.4)
    for aci, en, on, kuyruk, z, mat in ((215.0, 0.0075, 0.065, 0.020, 0.0012, siyah), (60.0, 0.0055, 0.108, 0.022, 0.0022, siyah),
                                        (180.0, 0.0016, 0.090, 0.030, 0.0032, kirmizi)):
        a = math.radians(aci)
        m = (on - kuyruk) / 2
        box((en, on + kuyruk, 0.0008), mat, (m * math.sin(a), m * math.cos(a), SAAT_KADRAN_Z + z), rot=(0, 0, -a), bevel=0.0)
    a = math.radians(180.0)
    cyl(0.0080, 0.0008, kirmizi, (0.072 * math.sin(a), 0.072 * math.cos(a), SAAT_KADRAN_Z + 0.0032), bevel=0.0, segs=32)
    cyl(0.0042, 0.0030, siyah, (0, 0, SAAT_KADRAN_Z + 0.0025), bevel=0.0008, segs=24)
    cyl(0.0020, 0.0010, kirmizi, (0, 0, SAAT_KADRAN_Z + 0.0045), bevel=0.0003, segs=16)
    POZ['saat_ibre'] = list(OBJS[n_ibre:])
    # cam: duz, ince; golge yapmaz (kadrani karartmasin), yansimasi hafif
    c = cyl(R + 0.0003, 0.0012, cam('#FFFFFF', 0.0), (0, 0, SAAT_KADRAN_Z + 0.0095), bevel=0.0, segs=128, name="Saat_cam")
    try:
        c.visible_shadow = False
    except Exception as e:
        log("cam golgesi kapatilamadi:", e)
    kok_kapat()
    GRUP['saat'] = list(OBJS[n_saat:])


def ampul_ciz():
    """Tavandan sarkan emaye abajurlu ampul (masanin onunde, tabelayi ve masayi aydinlatir): tavan gobegi, orgu kablo, pirinc
    duy, ici beyaz genis abajur, cam ampul ve filaman."""
    x, y, z = -1.15, -0.95, 2.50
    lathe([(0.0, 0.03), (0.035, 0.03), (0.045, 0.012), (0.045, 0.0), (0.0, 0.0)], plastik('#E4E0D6', 0.5), (x, y, 2.97), sub=1, segs=28)
    yol_boru([(x + 0.0015 * math.sin(t * 0.9), y + 0.0015 * math.cos(t * 0.9), 2.97 - (2.97 - z - 0.11) * t / 60.0) for t in range(61)], 0.0038,
             kumas('#2A2420', 0.9, 900.0), segs=6, ad="Kablo")
    cyl(0.017, 0.06, metal('#B9A56A', 0.35, 0.8), (x, y, z + 0.085), bevel=0.003, segs=20)
    em = emaye('#E8DFC8')   # u399: krem emaye (eskiden koyu yesil; Erman 22.12)

    def abajur(u, v):
        a = 2 * math.pi * u
        r = 0.028 + 0.142 * v ** 1.35 + 0.004 * yumusak(0.93, 1.0, v)
        return (x + r * math.cos(a), y + r * math.sin(a), z + 0.105 - 0.105 * v ** 0.8)
    ag(abajur, 56, 14, em, kapali_u=True, ad="Abajur", sub=1, kalinlik=0.002)
    ag(lambda u, v: (x + (abajur(u, v)[0] - x) * 0.985, y + (abajur(u, v)[1] - y) * 0.985, abajur(u, v)[2] - 0.0012), 56, 14,
       _mat(('emaye_ic',), "Ks_emaye_ic", '#EDE9DC', 0.35, None), kapali_u=True, ad="Abajur_ic")
    lathe([(0.0, 0.0), (0.012, 0.0), (0.014, -0.02), (0.03, -0.05), (0.031, -0.068), (0.02, -0.092), (0.0, -0.098)], cam('#FFF6E6', 0.05), (x, y, z + 0.055), sub=1, segs=28)
    sph(0.012, isikli('#FFD79A', 90.0), (x, y, z - 0.012))
    isik('SPOT', "Ks_ampul", (x, y, z - 0.055), (x, y, 0.0), AYAR['ampul'], (1.0, 0.80, 0.56),
         spot_size=math.radians(155), spot_blend=0.5, shadow_soft_size=0.04)


def isiklar_kur():
    """Sabah gunesi sol duvardaki kapidan (alcak, sicak): zeminde ve arka duvarin sol alt yarisinda isik huzmesi; mont ve bisiklet
    guneste, tabela golgede (ampul aydinlatir, esit ve okunur). Kapida soguk gok dolgusu, kamera tarafinda cok hafif dolgu.
    Havada toz (AYAR['toz'] > 0): odayi dolduran homojen hacim, gunes huzmesi gorunur olur (maskelerde gizlenir)."""
    yuk, az = math.radians(25.0), math.radians(25.0)
    yon = Vector((math.cos(yuk) * math.cos(az), math.cos(yuk) * math.sin(az), -math.sin(yuk)))
    g = isik('SUN', "Ks_gunes", (-8.0, -4.0, 5.0), None, AYAR['gunes'], (1.0, 0.86, 0.66), angle=math.radians(1.6))
    g.rotation_euler = yon.to_track_quat('-Z', 'Y').to_euler()
    isik('AREA', "Ks_kapi", (-3.9, -2.5, 1.3), (0.0, -2.0, 1.0), AYAR['kapi'], (0.78, 0.88, 1.0), shape='RECTANGLE', size=4.0, size_y=2.2)
    isik('AREA', "Ks_dolgu", (1.0, -8.6, 2.6), (0.0, 0.0, 1.2), AYAR['dolgu'], (1.0, 0.93, 0.84), shape='RECTANGLE', size=6.0, size_y=2.5)
    if float(AYAR.get('toz', 0.0)) > 0:
        try:
            # yuzeylerden 0.35 m iceride: duvar / zemin malzemelerindeki AO isinlari (<= 0.3 m) hacim kutusunun yuzlerine carpmasin
            h = kutu(-3.25, 3.85, -8.85, -0.35, 0.35, 2.65, hacim_mat(float(AYAR['toz'])), bevel=0.0)
            h.name = "Ks_hacim"
            HACIM.append(h)
        except Exception as e:
            log("toz hacmi kurulamadi:", e)


def temizle():
    global ROOT
    ROOT = None
    clear_icon()
    for o in list(EKSTRA) + list(ISIKLAR):
        try:
            bpy.data.objects.remove(o, do_unlink=True)
        except Exception:
            pass
    EKSTRA.clear()
    ISIKLAR.clear()
    ANA.clear()
    IKINCIL.clear()
    HACIM.clear()
    POZ.clear()
    GRUP.clear()
    GRUP_SICAK.clear()
    YAMA_ALAN.clear()
    MASKE_MAT.clear()
    KAZANC.clear()
    ARMALAR.clear()
    YAZILAR.clear()
    try:
        if _EKRAN.get('resim') is not None:
            bpy.data.images.remove(_EKRAN['resim'])
    except Exception:
        pass
    _EKRAN.clear()
    if RK.get('ok'):
        try:
            RK['ns']['yazi_temizle']()
        except Exception:
            pass
    RK.clear()


# ------------------------------------------------------------------ cizim ve katmanlar
def ciz(yol, px_x, px_y, ornek, sinir=None):
    """sinir = (x0, y0, x1, y1) piksel (sol ustten): yalniz o dikdortgen cizilir ve cikti ona kirpilir (etkilesim yamalari)."""
    r = SC.render
    r.resolution_x = px_x
    r.resolution_y = px_y
    if sinir is None:
        r.use_border = False
        r.use_crop_to_border = False
    else:
        x0, y0, x1, y1 = sinir
        r.use_border = True
        r.use_crop_to_border = True
        r.border_min_x = (x0 + 0.01) / px_x
        r.border_max_x = (x1 + 0.01) / px_x
        r.border_min_y = (px_y - y1 + 0.01) / px_y
        r.border_max_y = (px_y - y0 + 0.01) / px_y
    SC.cycles.samples = ornek
    r.filepath = yol
    bpy.ops.render.render(write_still=True, scene=SC.name)
    log("yazildi", yol)


def _emisyon_mat(ad, renk):
    m = bpy.data.materials.new(ad)
    try:
        m.use_nodes = True
    except Exception:
        pass
    _MADE['materials'].append(m)
    nt = m.node_tree
    cik = nt.nodes.get("Material Output")
    for n in nt.nodes:
        if n.bl_idname == "ShaderNodeOutputMaterial":
            cik = n
    b = nt.nodes.get("Principled BSDF")
    if b is not None:
        nt.nodes.remove(b)
    em = _d(nt, "ShaderNodeEmission", {"Color": (renk[0], renk[1], renk[2], 1.0), "Strength": 1.0})
    nt.links.new(em.outputs[0], cik.inputs["Surface"])
    return m


def maske_ciz(yol, px_x, px_y, sinir=None):
    """Iki boyama katmaninin maskesi TEK cizimde (cizim sayisi yariya iner): ana grubun nesneleri saf kirmizi, ikincil grubunkiler
    saf yesil isik yayar; gerisi "holdout" (onlerini kapatan nesneler maskeyi de keser), zemin saydam, toz hacmi gizli.
    Goruntu donusumu bu sirada 'Standard' (renkler bozulmasin). Sonra maske_oku: ana = alfa * K / (K + Y), ikincil = alfa * Y / (K + Y)."""
    if 'k' not in MASKE_MAT:
        MASKE_MAT['k'] = _emisyon_mat("Ks_maske_ana", (1.0, 0.0, 0.0))
        MASKE_MAT['y'] = _emisyon_mat("Ks_maske_ikincil", (0.0, 1.0, 0.0))
    eski = []
    adlar = set()
    for grup, mat in ((ANA, MASKE_MAT['k']), (IKINCIL, MASKE_MAT['y'])):
        for o in grup:
            adlar.add(o.name)
            me = o.data
            eski.append((me, [me.materials[i] for i in range(len(me.materials))]))
            for i in range(len(me.materials)):
                me.materials[i] = mat
    for h in HACIM:
        h.hide_render = True
    for o in SC.objects:
        if o.type in ('MESH', 'FONT', 'CURVE'):
            o.is_holdout = o.name not in adlar
    vs = SC.view_settings
    onceki = (vs.view_transform, vs.look, vs.exposure)
    try:
        try:
            vs.view_transform = 'Standard'
            vs.look = 'None'
        except Exception:
            pass
        vs.exposure = 0.0
        ciz(yol, px_x, px_y, int(AYAR['ornek_maske']), sinir)
    finally:
        try:
            vs.view_transform = onceki[0]
            vs.look = onceki[1]
        except Exception:
            pass
        vs.exposure = onceki[2]
        for o in SC.objects:
            if o.type in ('MESH', 'FONT', 'CURVE'):
                o.is_holdout = False
        for me, mats in eski:
            for i, mt in enumerate(mats):
                me.materials[i] = mt


def maske_oku(yol):
    """maske_ciz ciktisi -> (ana, ikincil) kaplama dizileri (h, w; satirlar alttan yukari)."""
    import numpy as np
    a = _oku(yol)
    top = a[:, :, 0] + a[:, :, 1]
    pay = np.where(top > 1e-4, a[:, :, 0] / np.maximum(top, 1e-4), 0.0)
    al = a[:, :, 3]
    return al * pay, al * (1.0 - pay) * (top > 1e-4)


def katman_yaz(sahne, alfa, hedef, pay=3, yaz=True):
    """Sahnenin (dizi) maskedeki piksellerini saydam, kirpilmis bir PNG'ye yazar (renk sahneden, alfa maskeden; parlaklik
    AYAR['katman_kazanc'] ile sinirli yukseltilir: carpilan renk canli kalsin). Donus: resimdeki yeri (x0, y0, x1, y1; 0-1, y asagi).
    yaz=False: dosya yazilmaz, yalniz parlaklik carpani hesaplanir (KAZANC; yalniz-etkilesim kipinde yama katmanlari icin)."""
    import numpy as np
    h, w = sahne.shape[0], sahne.shape[1]
    if alfa.shape[0] != h or alfa.shape[1] != w:
        raise RuntimeError("maske boyu sahneyle ayni degil")
    ys, xs = np.where(alfa > 0.004)
    if len(xs) == 0:
        log("UYARI: maske bos:", hedef)
        return None
    x0, x1 = max(0, int(xs.min()) - pay), min(w, int(xs.max()) + 1 + pay)
    y0, y1 = max(0, int(ys.min()) - pay), min(h, int(ys.max()) + 1 + pay)
    renk = sahne[y0:y1, x0:x1, :3].copy()
    al = alfa[y0:y1, x0:x1]
    ic = al > 0.95
    kazanc = 1.0
    if ic.any():
        par = renk[ic].max(axis=1)
        p97 = float(np.percentile(par, 97.0))
        if p97 > 1e-3:
            kazanc = max(1.0, min(float(AYAR['katman_kazanc']), 0.96 / p97))
    KAZANC[os.path.basename(hedef)] = kazanc
    if not yaz:
        return (x0 / w, 1.0 - y1 / h, x1 / w, 1.0 - y0 / h)
    cik = np.empty((y1 - y0, x1 - x0, 4), dtype=np.float32)
    cik[:, :, :3] = renk * kazanc
    cik[:, :, 3] = al
    _yaz(cik, hedef)
    log("yazildi", hedef, "%dx%d kazanc %.2f" % (x1 - x0, y1 - y0, kazanc))
    return (x0 / w, 1.0 - y1 / h, x1 / w, 1.0 - y0 / h)


# ------------------------------------------------------------------ etkilesimler (sicak noktalar ve kare dizileri)
# Sahne onceden cizilmis bir resim; etkilesim icin: (1) her etkilesimli nesnenin resimdeki dikdortgeni yerlesim.json'a yazilir
# (arayuzde gorunmez sicak nokta), (2) hareketli kisimlar icin ayni kamerayla, yalniz degisen bolgeden kucuk yamalar cizilir.
# Her kare icin uc dosya: e_<kod>_<k>.png (opak yama, kenarlari yumusak saydam: tabana dikissiz oturur) ve yamada boyanabilir
# piksel varsa e_<kod>_<k>_ana.png / _ikincil.png (gri tonlu katman; arayuz sirket rengiyle boyar). Arayuzde sira: sahne,
# katmanlar, yama, yamanin katmanlari: hareket eden parca boyali parcanin onunden gecse de dogru gorunur.
# tur: 'dizi' (kareler oynar, tabana doner) | 'cark' (dongusel: kare + 1 esit durus tam tur eder, durdugu yerde kalir: pedal) |
# 'anahtar' (tikla: yama kalir; tekrar tikla: kalkar. kare > 1 ise kareler
# ileri oynar ve son karede kalir, tekrar tiklayinca geri oynar: dizustu kapagi) | 'saat' (ibresiz kadran yamasi hep durur,
# ibreleri arayuz cizer).
# dogrudan: kareler tabanla AYNI kosulda cizilir (toz hacmi acik, tam ornek) ve degisen piksellerde kare dogrudan kullanilir
# (fark yontemi buyuk degisimde, ekranin sonmesi gibi, tabanla kare arasindaki toz / isik farkini hayalet olarak birakiyordu).
# u229: pedal, zil ve mont da dogrudan (pedal cevrilince eski krank / pedal hayalet gibi kaliyordu).
# Dag bisikleti: 'pedal' = aynakol takimi (uc disli, orumcek, kranklar, pedallar; POZ 'aynakol' orta gobek cevresinde doner,
# 'pedallar' yere paralel kalir), 'zil' = gidondaki zil (POZ 'zil', 'zil_kol'). Bisiklet boyanmadigi icin bu yamalarin _ana /
# _ikincil katmani yazilmaz (eski dosyalar ve .meta'lari silinir: yama_katman_yaz).
MONT_ACI = (0.0, 1.4, 1.8, 0.7, -0.8, -0.5)          # derece; kare 0 = taban (u209: mont yalniz hafifce kipirdar)
# u248: arayuz montu artik kareyle degil, sahne resmini egerek sallar (sonumlu sarkac + etegin gecikmesi: UiKurulumMont.cs);
# kareler (e_mont_*) yalniz eski surumler icin uretilir. Donme noktasi askinin kancasi: yerlesim.json > etkilesimler > mont > cx, cy.
MONT_KANCA = (-2.62, -0.09, 1.846)                    # aski_ciz'deki kok_cift("Ks_mont", ...) ile ayni nokta
# u249: kask (kask_ciz) mont sallanirken kimildamamali: arayuz kask_yama.png / kask_yama.json'u kullanir. Sahne yeniden
# render edilince (klasik ve toon) repo kokunden calistir: python3 Tools/Blender/kurulum_kask_yama.py (kask yeri degisirse oradaki KASK_*).
# Pedal 'cark' (u237): aynakolun tam turu PEDAL_DURUS esit durusa bolunur (durus 0 = sahne.png, 1..PEDAL_DURUS-1 = kareler).
# Arayuz aciyi kendi tutar: tiklayinca hiz verir, surtunmeyle yavaslatir, durdugu durusun karesinde BIRAKIR (tabana donmez);
# sonraki tiklama o acidan devam eder. Durus sayisi arttikca yavas donus daha akici olur (kare sayisi = PEDAL_DURUS - 1).
PEDAL_DURUS = 36
ETKILESIM = [
    dict(kod='pedal', tur='cark', kare=PEDAL_DURUS - 1, fps=26, tekrar=1, ses='pedal', pay=14, dogrudan=True),
    dict(kod='zil', tur='dizi', kare=3, fps=28, tekrar=2, ses='zil', pay=12, en_az=30, dogrudan=True),
    dict(kod='mont', tur='dizi', kare=5, fps=22, tekrar=1, ses='mont', pay=10, dogrudan=True),
    dict(kod='lamba', tur='anahtar', kare=1, fps=1, tekrar=1, ses='tik', pay=16,
         ek=((-2.02, -0.02, 1.52), (-0.98, -0.02, 1.52), (-2.02, -0.72, 0.70), (-0.98, -0.72, 0.70))),     # isik havuzu: masa ve arkasindaki pano
    dict(kod='dizustu', tur='anahtar', kare=DIZUSTU_KARE, fps=40, tekrar=1, ses='kapak', pay=14, dogrudan=True),   # 7 kare / 40 fps = 0.18 sn (16 fps = 0.44 sn agir kaliyordu)
    dict(kod='saat', tur='saat', kare=1, fps=1, tekrar=1, ses='saat', pay=6, dogrudan=True),
    # kupa (tur 'secim': tiklanmaz; arayuz kareyi kurulum formundaki zorluga gore secer, bkz. kupa_varyantlari): 1 Kolay, 2 Zor,
    # 3 / 4 ayni ikisi masa lambasi sonukken ('sonuk': o kareler ve karsilastirma karesi 5 lambasiz, tozsuz cizilir; yama lamba
    # yamasinin [e_lamba_1.png] ustune fark yontemiyle oturtulur). 'lamba'dan SONRA gelmeli (yamasi onun ustunde durur).
    dict(kod='kupa', tur='secim', kare=4, fps=1, tekrar=1, ses='', pay=18, dogrudan=True, boyasiz=True,
         sonuk=dict(kareler=(3, 4), taban=5, kod='lamba')),
    # canta kapagi: 5 kare / 24 fps = 0.21 sn; ek: acik kapagin golgesinin dusebilecegi yer (arkasindaki zemin ve cekmeceler)
    dict(kod='canta', tur='anahtar', kare=CANTA_KARE, fps=24, tekrar=1, ses='fermuar', pay=10, dogrudan=True,
         ek=((-0.90, -0.72, 0.0), (-0.22, -0.72, 0.0), (-0.22, -0.72, 0.80))),
]
YAMA_ALAN = {}            # kod -> yamanin piksel dikdortgeni (x0, y0, x1, y1; sol ustten): bu calismada hesaplanan ya da diskteki yerlesimden


def poz(kod, i):
    """Etkilesimin i. karesinin durusu (0 = taban: sahne.png'deki hal)."""
    if kod == 'pedal':
        a = 2 * math.pi * i / float(PEDAL_DURUS)
        POZ['aynakol'].rotation_euler = (0.0, a, 0.0)
        for o, taban in POZ['pedallar']:
            o.rotation_euler = (0.0, taban - a, 0.0)          # pedal yere paralel kalir
    elif kod == 'zil':
        POZ['zil_kol'].rotation_euler = (0.0, 0.0, (0.0, 0.6, -0.3, 0.2)[i])
        POZ['zil'].rotation_euler = ((0.0, 0.16, -0.10, 0.05)[i], 0.0, 0.0)
    elif kod == 'mont':
        POZ['mont'].rotation_euler = (0.0, math.radians(MONT_ACI[i]), 0.0)
    elif kod == 'lamba':
        POZ['lamba_isik'].data.energy = AYAR['masa_lambasi'] if i == 0 else 0.0
        POZ['lamba_ampul'].hide_render = (i != 0)
    elif kod == 'dizustu':
        dizustu_poz(i)
    elif kod == 'saat':
        for o in POZ['saat_ibre']:
            o.hide_render = (i != 0)
    elif kod == 'kupa':
        # 0 taban · 1 Kolay (dolu) · 2 Zor (devrik, bos + faturalar) · 3, 4 ayni ikisi lamba sonukken · 5 taban, lamba sonuk
        k = POZ['kupa']
        tur = (0, 1, 2, 1, 2, 0)[i]
        yer, don = k['devrik'] if tur == 2 else k['taban']
        k['kok'].location = yer
        k['kok'].rotation_euler = don
        for o in k['dolu']:
            o.hide_render = (tur != 1)
        for o in k['kahve']:
            o.hide_render = (tur == 2)
        for o in k['leke'] + k['fatura']:
            o.hide_render = (tur != 2)
        if 'lamba_isik' in POZ:
            poz('lamba', 1 if i >= 3 else 0)
    elif kod == 'canta':
        POZ['canta_kapak'].rotation_euler = (-math.radians(CANTA_KAPAK_ACI[i]), 0.0, 0.0)
        for o in POZ['canta_ic']:
            o.hide_render = (i == 0)


_YEREL_KUTU = {}


def _dunya(o):
    """Nesnenin dunya donusumu (R 3x3, t): yer ve Euler'den, ust zinciriyle (olcek 1, ust-ters matrisi yok: bu betikteki kokler)."""
    R = _rot_matris(o.rotation_euler)
    t = [float(o.location[0]), float(o.location[1]), float(o.location[2])]
    if o.parent is not None:
        Rp, tp = _dunya(o.parent)
        t = [tp[i] + Rp[i][0] * t[0] + Rp[i][1] * t[1] + Rp[i][2] * t[2] for i in range(3)]
        R = [[sum(Rp[i][k] * R[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    return R, t


def resim_kutusu(obs, ek=()):
    """Nesnelerin (ag koselerinin sinir kutusundan) resimdeki dikdortgeni: (u0, v0, u1, v1). ek: fazladan dunya noktalari."""
    us, vs = [], []
    for o in obs:
        me = getattr(o, 'data', None)
        if me is None or not hasattr(me, 'vertices'):
            continue
        k = _YEREL_KUTU.get(o.name)
        if k is None:
            xs = [1e9, -1e9, 1e9, -1e9, 1e9, -1e9]
            for v in me.vertices:
                c = v.co
                xs[0], xs[1] = min(xs[0], c[0]), max(xs[1], c[0])
                xs[2], xs[3] = min(xs[2], c[1]), max(xs[3], c[1])
                xs[4], xs[5] = min(xs[4], c[2]), max(xs[5], c[2])
            k = _YEREL_KUTU[o.name] = xs
        if k[0] > k[1]:
            continue
        R, t = _dunya(o)
        for x in (k[0], k[1]):
            for y in (k[2], k[3]):
                for z in (k[4], k[5]):
                    w = [t[i] + R[i][0] * x + R[i][1] * y + R[i][2] * z for i in range(3)]
                    if w[1] - KAM_Y < 0.2:
                        continue
                    u, v = resimde(w[0], w[1], w[2])
                    us.append(u)
                    vs.append(v)
    for p in ek:
        u, v = resimde(p[0], p[1], p[2])
        us.append(u)
        vs.append(v)
    if not us:
        return None
    return (min(us), min(vs), max(us), max(vs))


def etkilesim_alanlari(px_x, px_y):
    """Her etkilesim icin sicak nokta (taban durusta nesnenin dikdortgeni) ve yama dikdortgeni (butun karelerin birlesimi + pay,
    piksele oturtulmus). -> [dict(..., sicak=(u0, v0, u1, v1), yama=(x0, y0, x1, y1) piksel)]"""
    out = []
    for e in ETKILESIM:
        kod = e['kod']
        try:
            obs = GRUP.get(kod) or []
            if not obs:
                log("UYARI: etkilesim grubu bos:", kod)
                continue
            poz(kod, 0)
            sicak = resim_kutusu(GRUP_SICAK.get(kod) or obs)
            if sicak is None:
                continue
            alan = (POZ.get(kod) or {}).get('alan') if isinstance(POZ.get(kod), dict) else None
            b = list(resim_kutusu([] if alan else obs, tuple(alan or ()) + tuple(e.get('ek', ()))))
            for i in range(1, 0 if alan else e['kare'] + 1):
                poz(kod, i)
                k = resim_kutusu(obs)
                if k:
                    b = [min(b[0], k[0]), min(b[1], k[1]), max(b[2], k[2]), max(b[3], k[3])]
            poz(kod, 0)
            pay = e.get('pay', 10) * px_x / 1920.0
            x0, y0 = int(math.floor(b[0] * px_x - pay)), int(math.floor(b[1] * px_y - pay))
            x1, y1 = int(math.ceil(b[2] * px_x + pay)), int(math.ceil(b[3] * px_y + pay))
            x0, y0, x1, y1 = max(0, x0), max(0, y0), min(px_x, x1), min(px_y, y1)
            if x1 - x0 < 8 or y1 - y0 < 8:
                log("UYARI: etkilesim resim disinda:", kod)
                continue
            # sicak nokta: biraz pay; cok kucuk nesnede (zil) en az boy
            sp = 5.0 / 1920.0
            s = [sicak[0] - sp, sicak[1] - sp * px_x / px_y, sicak[2] + sp, sicak[3] + sp * px_x / px_y]
            en_az = e.get('en_az', 0) / 1920.0
            if s[2] - s[0] < en_az:
                m = (s[0] + s[2]) / 2
                s[0], s[2] = m - en_az / 2, m + en_az / 2
            if (s[3] - s[1]) * px_y / px_x < en_az:
                m = (s[1] + s[3]) / 2
                s[1], s[3] = m - en_az / 2 * px_x / px_y, m + en_az / 2 * px_x / px_y
            d = dict(e)
            d['sicak'] = tuple(max(0.0, min(1.0, c)) for c in s)
            d['yama'] = (x0, y0, x1, y1)
            YAMA_ALAN[kod] = d['yama']
            out.append(d)
        except Exception:
            log("HATA etkilesim alani", kod, "\n" + traceback.format_exc())
    return out


def _oku(yol):
    """PNG -> (h, w, 4) float dizisi (satirlar alttan yukari, Blender sirasi)."""
    import numpy as np
    img = bpy.data.images.load(yol)
    try:
        w, h = img.size[0], img.size[1]
        a = np.empty(w * h * 4, dtype=np.float32)
        img.pixels.foreach_get(a)
        return a.reshape(h, w, 4)
    finally:
        bpy.data.images.remove(img)


def _yaz(dizi, hedef):
    import numpy as np
    h, w = dizi.shape[0], dizi.shape[1]
    img = bpy.data.images.new("Ks_yama", w, h, alpha=True)
    try:
        try:
            img.alpha_mode = 'STRAIGHT'
        except Exception:
            pass
        img.pixels.foreach_set(np.clip(dizi, 0.0, 1.0).astype(np.float32).ravel())
        img.filepath_raw = hedef
        img.file_format = 'PNG'
        img.save()
    finally:
        bpy.data.images.remove(img)


def _kirp(dizi, yama, h_tam):
    """Tam kare diziden (satirlar alttan yukari) yama dikdortgenini (piksel, sol ustten) keser."""
    x0, y0, x1, y1 = yama
    return dizi[h_tam - y1:h_tam - y0, x0:x1]


def yama_yaz(renk, hedef, yumusak=7):
    """Opak yamayi (h, w, 3+) kenarlari yumusak saydam yazar (taban resme dikissiz oturur). -> bayt"""
    import numpy as np
    h, w = renk.shape[0], renk.shape[1]
    ys = np.minimum(np.arange(h), np.arange(h)[::-1]).astype(np.float32)[:, None]
    xs = np.minimum(np.arange(w), np.arange(w)[::-1]).astype(np.float32)[None, :]
    al = np.clip((np.minimum(ys, xs) + 0.5) / float(max(1, yumusak)), 0.0, 1.0)
    cik = np.empty((h, w, 4), dtype=np.float32)
    cik[:, :, :3] = renk[:, :, :3]
    cik[:, :, 3] = al * al * (3 - 2 * al)
    _yaz(cik, hedef)
    return os.path.getsize(hedef)


def _bulanik(a, r):
    """Kutu bulaniklik (iki eksende ayri, kenar tekrarlanir; yalniz numpy: Blender'da scipy yok)."""
    import numpy as np
    if r <= 0:
        return a
    for eksen in (0, 1):
        pad = [(r, r) if k == eksen else (0, 0) for k in range(a.ndim)]
        c = np.cumsum(np.pad(a, pad, mode='edge'), axis=eksen, dtype=np.float64)
        c = np.concatenate([np.zeros_like(np.take(c, [0], axis=eksen)), c], axis=eksen)
        n = a.shape[eksen]
        a = (np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), axis=eksen) - np.take(c, np.arange(0, n), axis=eksen)) / (2 * r + 1)
    return a.astype(np.float32)


def degisen_agirlik(ki, k0, esik=0.03):
    """Karede tabandan belirgin degisen pikseller 1, degismeyenler 0; arasi yumusak (genisletilmis ve bulaniklastirilmis maske)."""
    import numpy as np
    fark = np.abs(ki - k0).max(axis=2)
    m = (fark > esik).astype(np.float32)
    r = 3                                                          # genisletme (en buyuk suzgec, r piksel)
    p = np.pad(m, r, mode='edge')
    g = m.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            g = np.maximum(g, p[r + dy:r + dy + m.shape[0], r + dx:r + dx + m.shape[1]])
    return np.clip(_bulanik(g, 2), 0.0, 1.0)


def yama_katman_yaz(renk, alfa, hedef, kazanc):
    """Yamanin boyanabilir katmani: renk yamadan (taban katmanla ayni parlaklik carpani), alfa maskeden. Maske bossa yazmaz (0)."""
    import numpy as np
    h, w = min(renk.shape[0], alfa.shape[0]), min(renk.shape[1], alfa.shape[1])
    al = alfa[:h, :w]
    if float(al.max()) < 0.02:
        for eski in (hedef, hedef + ".meta"):                     # bayat yama (parca artik boyanmiyor): Unity'de sahipsiz .meta kalmasin
            if os.path.exists(eski):
                os.remove(eski)
        return 0
    cik = np.empty((h, w, 4), dtype=np.float32)
    cik[:, :, :3] = renk[:h, :w, :3] * kazanc
    cik[:, :, 3] = al
    _yaz(cik, hedef)
    return os.path.getsize(hedef)


def kare_yolu(kod, i, ek=""):
    return os.path.join(OUT_DIR, "kare_%s_%d%s.png" % (kod, i, ek))


def etkilesim_kareleri_ciz(alanlar, px_x, px_y, ornek, ornek_tam=None):
    """Her etkilesimin opak yamalarini cizer: kare 0 (taban durus) ve 1..n; yalniz yama dikdortgeni, TOZ HACMI KAPALI (hizli).
    Tabanla parlaklik / gurultu farki yama_birlestir'de giderilir (fark yontemi). 'dogrudan' etkilesimler tabanla ayni kosulda
    (toz acik, ornek_tam) cizilir: kare dogrudan kullanilabilsin. Sonunda her sey taban durusa doner."""
    try:
        for d in alanlar:
            kod = d['kod']
            dog = bool(d.get('dogrudan'))
            sonuk = d.get('sonuk') or {}
            fark_kareleri = set(sonuk.get('kareler', ())) | set([sonuk['taban']] if sonuk else [])     # fark yontemiyle (tozsuz) cizilenler
            try:
                for i in sorted(set(range(0, d['kare'] + 1)) | fark_kareleri):
                    dog_i = dog and i not in fark_kareleri
                    for h in HACIM:
                        h.hide_render = not dog_i
                    poz(kod, i)
                    ciz(kare_yolu(kod, i), px_x, px_y, int(ornek_tam or ornek) if dog_i else ornek, d['yama'])
                log("ok etkilesim kareleri", kod, d['yama'])
            except Exception:
                d['hata'] = True
                log("HATA etkilesim", kod, "\n" + traceback.format_exc())
            finally:
                try:
                    poz(kod, 0)
                except Exception:
                    pass
    finally:
        for h in HACIM:
            h.hide_render = False


def etkilesim_yamalari_yaz(alanlar, sahne, ana, iki, px_x, px_y):
    """Yamalari ve katmanlarini yazar. FARK YONTEMI: yama = sahne (tozlu, tam ornekli taban) + (kare i - kare 0); ikisi de tozsuz
    ve ayni tohumla cizildigi icin degismeyen pikseller tabanla birebir ayni kalir (dikis, parlaklik farki yok), degisen
    pikseller tabanin isigina oturur ('dogrudan' etkilesimlerde degisen pikseller dogrudan kareden: degisen_agirlik). Maskeler:
    hareketli dizilerde ve cok kareli anahtarlarda her kare icin tek maske cizimi (iki katman birden); tek kareli olanlarda
    (lamba, saat) taban maskesinden kirpilir (cizim yok). -> toplam bayt"""
    import numpy as np
    toplam = 0
    h_tam = sahne.shape[0]
    for d in alanlar:
        if d.get('hata'):
            continue
        kod = d['kod']
        try:
            taban_ana = _kirp(sahne, d['yama'], h_tam)
            k0_ana = _oku(kare_yolu(kod, 0))
            sonuk = d.get('sonuk') or {}
            taban_sonuk = sonuk_tabani(d) if sonuk else None
            for i in range(1, d['kare'] + 1):
                hedef = os.path.join(CIKTI, "e_%s_%d.png" % (kod, i))
                dog = bool(d.get('dogrudan'))
                taban, k0 = taban_ana, k0_ana
                if i in sonuk.get('kareler', ()):
                    # lamba sonukken gosterilen kare: zemin lamba yamasi, karsilastirma lambasiz taban karesi; yalniz fark
                    if taban_sonuk is None:
                        for eski in (hedef, hedef + ".meta"):
                            if os.path.exists(eski):
                                os.remove(eski)
                        continue
                    taban, k0, dog = taban_sonuk, _oku(kare_yolu(kod, sonuk['taban'])), False
                ki = _oku(kare_yolu(kod, i))
                hh, ww = min(taban.shape[0], k0.shape[0], ki.shape[0]), min(taban.shape[1], k0.shape[1], ki.shape[1])
                renk = np.clip(taban[:hh, :ww, :3] + (ki[:hh, :ww, :3] - k0[:hh, :ww, :3]), 0.0, 1.0)
                if dog:
                    w = degisen_agirlik(ki[:hh, :ww, :3], k0[:hh, :ww, :3])[:, :, None]
                    renk = renk * (1.0 - w) + np.clip(ki[:hh, :ww, :3], 0.0, 1.0) * w
                toplam += yama_yaz(renk, hedef)
                if d.get('boyasiz'):
                    continue                                       # boyanan parcasi olmayan yama (kupa): maske cizilmez, katman yazilmaz
                if d['tur'] == 'dizi' or d['kare'] > 1:
                    poz(kod, i)
                    my = kare_yolu(kod, i, "_maske")
                    maske_ciz(my, px_x, px_y, d['yama'])
                    m_ana, m_iki = maske_oku(my)
                else:
                    m_ana, m_iki = _kirp(ana, d['yama'], h_tam), _kirp(iki, d['yama'], h_tam)
                for kat, alfa in (("ana", m_ana), ("ikincil", m_iki)):
                    n = yama_katman_yaz(renk, alfa, os.path.join(CIKTI, "e_%s_%d_%s.png" % (kod, i, kat)), KAZANC.get("katman_%s.png" % kat, 1.0))
                    toplam += n
                    if n:
                        d[kat] = True
            log("ok etkilesim yamalari", kod)
        except Exception:
            d['hata'] = True
            log("HATA etkilesim yamasi", kod, "\n" + traceback.format_exc())
        finally:
            try:
                poz(kod, 0)
            except Exception:
                pass
    return toplam


def sonuk_tabani(d):
    """'sonuk' kareleri olan etkilesimin (kupa) lamba sonukkenki zemini: lamba yamasinin (e_<kod>_1.png, diskten: bu calismada az
    once yazildi ya da onceki tam uretimden) bu etkilesimin dikdortgenine denk gelen parcasi (satirlar alttan yukari). Lamba
    yamasi yoksa ya da dikdortgen onun yumusak kenarindan (8 px) iceride degilse None (o kareler yazilmaz; arayuz lamba sonukken
    yamayi gostermez)."""
    kod = d['sonuk'].get('kod', 'lamba')
    alan = YAMA_ALAN.get(kod)
    yol = os.path.join(CIKTI, "e_%s_1.png" % kod)
    x0, y0, x1, y1 = d['yama']
    if alan is None or not os.path.exists(yol):
        log("UYARI: '%s' yamasi / alani yok; '%s' lamba sonuk kareleri yazilmadi" % (kod, d['kod']))
        return None
    lx0, ly0, lx1, ly1 = alan
    if x0 < lx0 + 8 or y0 < ly0 + 8 or x1 > lx1 - 8 or y1 > ly1 - 8:
        log("UYARI: '%s' dikdortgeni %s '%s' yamasinin %s icinde degil; lamba sonuk kareleri yazilmadi" % (d['kod'], d['yama'], kod, alan))
        return None
    a = _oku(yol)
    if a.shape[0] != ly1 - ly0 or a.shape[1] != lx1 - lx0:
        log("UYARI: %s boyu (%d x %d) yerlesimdeki alanla ayni degil; lamba sonuk kareleri yazilmadi" % (yol, a.shape[1], a.shape[0]))
        return None
    return a[ly1 - y1:ly1 - y0, x0 - lx0:x1 - lx0]


def katman_isigi(dizi, alan, cu, cv, ru, rv):
    """Boyanabilir katmanin (dizi: _oku ciktisi, satirlar alttan yukari; alan: resimdeki yeri x0, y0, x1, y1; 0-1, y asagi)
    (cu, cv) cevresindeki (+-ru, +-rv; 0-1) isigi: opak piksellerin medyani [r, g, b]. Katman = sahne x kazanc oldugu icin bu,
    arayuzun o bolgeyi boyadigi parlakliktir. Bolge katmanin disindaysa / saydamsa None."""
    import numpy as np
    x0, y0, x1, y1 = alan
    h, w = dizi.shape[0], dizi.shape[1]
    if x1 <= x0 or y1 <= y0:
        return None
    sx, sy = w / (x1 - x0), h / (y1 - y0)
    x_, y_ = int((cu - x0) * sx), int((cv - y0) * sy)
    rx, ry = max(1, int(round(ru * sx))), max(1, int(round(rv * sy)))
    parca = dizi[max(0, h - 1 - y_ - ry):max(0, h - y_ + ry), max(0, x_ - rx):max(0, x_ + rx + 1)]
    if parca.size == 0:
        return None
    opak = parca[:, :, 3] > 0.6
    if int(opak.sum()) < 4:
        return None
    return [round(float(min(1.0, np.median(parca[:, :, k][opak]))), 4) for k in range(3)]


def baski_kare_dortgenleri(kod, kare, liste):
    """'kod' etkilesiminin 1..kare. karelerinde, etkilesimin oynatilan kokune (POZ[kod]) bagli baski bolgelerinin (liste: YAZILAR)
    resimdeki dortgenleri: [{kod, kare: [{cx, cy, ux, uy, vx, vy} x kare]}] (alanlar baski_kayitlari ile ayni anlamda). Mont
    sallanirken gogsundeki sirket adi ve altindaki satir kareyle birlikte yer degistirsin diye (arayuz kare degistikce yazinin
    dortgenini bundan alir). Kok oynatilamiyorsa ya da ona bagli bolge yoksa bos liste. Sonunda taban durusa doner."""
    kok = POZ.get(kod)
    out = []
    if kok is None or not hasattr(kok, 'rotation_euler'):
        return out

    def bagli(o):
        while o is not None:
            if o == kok:
                return True
            o = o.parent
        return False
    try:
        for a in liste:
            y = a.get('yerel')
            if not y or not bagli(a.get('kok')):
                continue
            kareler = []
            for i in range(1, int(kare) + 1):
                poz(kod, i)
                R, t = _dunya(a['kok'])

                def dn(p):
                    return tuple(t[j] + R[j][0] * p[0] + R[j][1] * p[1] + R[j][2] * p[2] for j in range(3))
                cu, cv = resimde(*dn(y['merkez']))
                su, sv = resimde(*dn(y['sag']))
                au, av = resimde(*dn(y['alt']))
                kareler.append({"cx": round(cu, 5), "cy": round(cv, 5), "ux": round(su - cu, 5), "uy": round(sv - cv, 5),
                                "vx": round(au - cu, 5), "vy": round(av - cv, 5)})
            out.append({"kod": a['kod'], "kare": kareler})
    except Exception:
        log("HATA baski kare dortgenleri", kod, "\n" + traceback.format_exc())
        out = []
    finally:
        try:
            poz(kod, 0)
        except Exception:
            pass
    return out


def baski_kayitlari(liste, px_x, px_y, katman_yolu, alanlar, eski=None, yazi=False):
    """ARMALAR / YAZILAR (dunya noktalari) -> yerlesim kayitlari: cx, cy merkez; ux, uy merkezden sag kenar ortasina; vx, vy
    merkezden alt kenar ortasina (0-1; x genislige, y yukseklige gore); r, g, b baskinin altindaki kumasin isigi (zemin katmaninin
    o bolgedeki medyani: arma icin ikincil, marka adi icin ana katman); yazi=True ise oran (bolgenin eni / boyu, metre) da yazilir.
    katman_yolu(kod) -> katman PNG'si; alanlar: {kod: (x0, y0, x1, y1)} katmanin resimdeki yeri. Katman okunamazsa isik eski
    kayittan (eski: onceki yerlesimin ayni dizisi), o da yoksa 1. Tam uretim ve yalniz-yerlesim kipi ayni hesabi kullanir."""
    out, diziler = [], {}
    eski_kod = dict((e.get('kod'), e) for e in (eski or []) if isinstance(e, dict))
    for a in liste:
        try:
            cu, cv = resimde(*a['merkez'])
            su, sv = resimde(*a['sag'])
            au, av = resimde(*a['alt'])
            ux, uy, vx, vy = su - cu, sv - cv, au - cu, av - cv
            kat = 'ikincil' if int(a.get('zemin', 1)) == 1 else 'ana'
            isik = None
            try:
                if alanlar.get(kat):
                    if kat not in diziler:
                        try:
                            diziler[kat] = _oku(katman_yolu(kat))
                        except Exception:
                            diziler[kat] = None
                            log("UYARI: katman okunamadi (isik eski kayittan):", katman_yolu(kat))
                    if diziler[kat] is not None:
                        if yazi:
                            ru, rv = 0.7 * max(abs(ux), abs(vx)), 0.6 * max(abs(uy), abs(vy))
                        else:
                            yr = max(1, int(0.25 * math.hypot(vx * px_x, vy * px_y)))      # merkez cevresi (simgenin altindaki baski)
                            ru, rv = yr / float(px_x), yr / float(px_y)
                        isik = katman_isigi(diziler[kat], alanlar[kat], cu, cv, ru, rv)
            except Exception:
                log("HATA baski isigi", a.get('kod'), "\n" + traceback.format_exc())
            if isik is None and a.get('kod') in eski_kod:
                e = eski_kod[a['kod']]
                isik = [float(e.get('r', 1.0)), float(e.get('g', 1.0)), float(e.get('b', 1.0))]
            if isik is None:
                isik = [1.0, 1.0, 1.0]
                log("UYARI: baski isigi olculemedi (1 yazildi):", a.get('kod'))
            k = {"kod": a['kod'], "cx": round(cu, 5), "cy": round(cv, 5), "ux": round(ux, 5), "uy": round(uy, 5),
                 "vx": round(vx, 5), "vy": round(vy, 5), "r": isik[0], "g": isik[1], "b": isik[2]}
            if yazi:
                k["oran"] = round(float(a.get('oran', 1.0)), 4)
            out.append(k)
        except Exception:
            log("HATA baski", a.get('kod'), "\n" + traceback.format_exc())
    return out


YERLESIM_SURUM = 6
YERLESIM_ACIKLAMA = (
    "Kurulum sahnesi yerlesimi. Tools/Blender/kurulum_sahne.py YAZAR (elle degistirme), UiKurulumSahne.cs okur. "
    "Koordinatlar sahne.png'ye gore 0-1 (x saga, y asagi; sol ust 0,0). tabela: sirket adinin yazildigi levha. "
    "katmanlar: sirket rengine boyanan saydam PNG'ler (katman_<kod>.png; renk 0 = ana, 1 = ikincil). "
    "hizaX / hizaY: pencere orani resimden farkliyken tasan kismin ne kadari soldan / ustten kirpilir (0-1). "
    "etkilesimler: tiklanabilir nesneler. x0..y1 sicak nokta; kx0..ky1 karelerin (e_<kod>_<k>.png, varsa _ana / _ikincil) "
    "yeri; tur dizi | cark (dongusel: kare + 1 esit durus tam tur, durdugu karede kalir: pedal) | anahtar | saat | secim (tiklanmaz; "
    "arayuz kareyi secer. kupa: kare 1 Kolay, 2 Zor, 3 / 4 ayni ikisi masa lambasi sonukken; Normal'de yama yok; cx, cy, r "
    "fincanin agzi: buhar); saat icin cx, cy "
    "merkez ve r yaricap (resim genisliginin orani). etkilesimler > yazilar: o etkilesimin kareleriyle birlikte yer degistiren "
    "baskilar (mont: gogusteki ad ve alt satir): kod + kare dizisi (her kare icin cx, cy, ux, uy, vx, vy; yazilar ile ayni anlam). "
    "toz: gunes huzmesi alani. "
    "armalar: basili armalar (canta on / yan); arayuz sirketin simgesini / harfini yazar: cx, cy merkez, ux, uy "
    "merkezden sag kenar ortasina, vx, vy merkezden alt kenar ortasina (0-1; x genislige, y yukseklige gore), r, g, b armanin "
    "isigi (ikincil katmanin parlakligi; simge rengi bununla carpilir). yazilar: sirket adinin kumasa basildigi duz bolgeler "
    "(canta on cebi ve sag yani, mont gogsu, askidaki kaskin yani: kask, beyaz egik); ayni alanlar + oran (bolgenin eni / boyu, metre); r, g, b kumasin (ana katman) isigi. "
    "Arayuz kameraya cok yan duran bolgedeki adi gostermez. yazilar > mont_alt: montta adin altindaki kucuk sabit satir (arayuz "
    "sirket adini degil o satiri yazar).")


def etkilesim_kaydi(d, px_x, px_y):
    """Bir etkilesimin yerlesim.json kaydi (d: etkilesim_alanlari'nin sozlugu; yamalari yazildiktan sonra)."""
    x0, y0, x1, y1 = d['yama']
    e = {"kod": d['kod'], "tur": d['tur'], "kare": int(d['kare']), "fps": float(d['fps']), "tekrar": int(d['tekrar']), "ses": d['ses'],
         "x0": round(d['sicak'][0], 5), "y0": round(d['sicak'][1], 5), "x1": round(d['sicak'][2], 5), "y1": round(d['sicak'][3], 5),
         "kx0": round(x0 / float(px_x), 5), "ky0": round(y0 / float(px_y), 5), "kx1": round(x1 / float(px_x), 5), "ky1": round(y1 / float(px_y), 5),
         "ana": bool(d.get('ana')), "ikincil": bool(d.get('ikincil')), "cx": 0.0, "cy": 0.0, "r": 0.0,
         "yazilar": baski_kare_dortgenleri(d['kod'], d['kare'], YAZILAR) if d['tur'] == 'dizi' else []}
    if d['tur'] == 'saat':
        cu, cv = resimde(SAAT_X, SAAT_YUZ_Y, SAAT_Z)
        e["cx"], e["cy"], e["r"] = round(cu, 5), round(cv, 5), round(SAAT_R / (TW * (SAAT_YUZ_Y - KAM_Y)), 5)
    elif d['kod'] == 'mont':
        # askinin kancasi: arayuz montu bu nokta cevresinde dondurur / eger (UiKurulumMont.cs)
        cu, cv = resimde(*MONT_KANCA)
        e["cx"], e["cy"] = round(cu, 5), round(cv, 5)
    elif d['kod'] == 'kupa' and 'kupa' in POZ:
        # dik duran fincanin agzi (buhar buradan yukselir): merkez ve yaricap
        ag_ = POZ['kupa']['agiz']
        cu, cv = resimde(*ag_)
        e["cx"], e["cy"], e["r"] = round(cu, 5), round(cv, 5), round(POZ['kupa']['agiz_r'] / (TW * (ag_[1] - KAM_Y)), 5)
    return e


def etkilesim_guncelle(yol, alanlar, px_x, px_y):
    """Yalniz-etkilesim kipi: diskteki yerlesim dosyasinin etkilesimler dizisinde 'alanlar'daki kodlarin kayitlarini yeniler
    (yoksa ekler; ETKILESIM sirasina dizer: yamalarin ust uste binme sirasi), gerisine dokunmaz. Donus: yazildi mi."""
    try:
        with open(yol, "r", encoding="utf-8") as fh:
            veri = json.load(fh)
    except Exception:
        log("HATA: %s okunamadi; yalniz-etkilesim icin once tam uretim calismali" % yol)
        return False
    kayit = dict((e.get("kod"), e) for e in (veri.get("etkilesimler") or []) if isinstance(e, dict))
    for d in alanlar:
        if not d.get('hata'):
            kayit[d['kod']] = etkilesim_kaydi(d, px_x, px_y)
    sira = [e['kod'] for e in ETKILESIM]
    veri["etkilesimler"] = [kayit[k] for k in sira if k in kayit] + [e for k, e in kayit.items() if k not in sira]
    veri["aciklama"] = YERLESIM_ACIKLAMA
    veri["surum"] = YERLESIM_SURUM
    with open(yol, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(veri, fh, indent=2)
        fh.write("\n")
    log("yerlesim guncellendi (yalniz etkilesim)", yol, [e["kod"] for e in veri["etkilesimler"]])
    return True


def yerlesim_yaz(px_x, px_y, katmanlar, alanlar=(), sahne=None):
    T = TABELA
    u0, v0 = resimde(T['x0'], TABELA_Y, T['z1'])
    u1, v1 = resimde(T['x1'], TABELA_Y, T['z0'])
    veri = {
        "aciklama": YERLESIM_ACIKLAMA,
        "surum": YERLESIM_SURUM,
        "genislik": int(px_x),
        "yukseklik": int(px_y),
        "hizaX": 0.08,
        "hizaY": 0.30,
        "tabela": {"x0": round(u0, 4), "y0": round(v0, 4), "x1": round(u1, 4), "y1": round(v1, 4)},
        "katmanlar": [{"kod": kod, "renk": renk, "x0": round(k[0], 5), "y0": round(k[1], 5), "x1": round(k[2], 5), "y1": round(k[3], 5)}
                      for kod, renk, k in katmanlar if k is not None],
        "etkilesimler": [],
    }
    for d in alanlar:
        if d.get('hata'):
            continue
        veri["etkilesimler"].append(etkilesim_kaydi(d, px_x, px_y))
    # armalar ve marka adi: isik az once yazilan katmanlardan (katman = sahne x kazanc)
    k_alan = dict((kod, k) for kod, renk, k in katmanlar if k is not None)
    k_yol = lambda kod: os.path.join(CIKTI, "katman_%s.png" % kod)
    veri["armalar"] = baski_kayitlari(ARMALAR, px_x, px_y, k_yol, k_alan)
    veri["yazilar"] = baski_kayitlari(YAZILAR, px_x, px_y, k_yol, k_alan, yazi=True)
    tu0, tv0 = resimde(-3.1, -0.2, 1.95)
    tu1, tv1 = resimde(-0.9, -1.4, 0.05)
    veri["toz"] = {"x0": round(max(0.0, tu0), 4), "y0": round(tv0, 4), "x1": round(tu1, 4), "y1": round(min(1.0, tv1), 4)}
    yol = os.path.join(CIKTI, "yerlesim.json")
    with open(yol, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(veri, fh, indent=2)
        fh.write("\n")
    log("yazildi", yol, veri["tabela"], [k["kod"] for k in veri["katmanlar"]], [e["kod"] for e in veri["etkilesimler"]],
        "armalar", [a["kod"] for a in veri["armalar"]], "yazilar", [a["kod"] for a in veri["yazilar"]])


def baski_guncelle(yol, katman_yolu, aciklama, surum):
    """Yalniz-yerlesim kipi (render yok): diskteki yerlesim dosyasinin (yol) armalar ve yazilar dizilerini bu calismada kurulan
    ARMALAR / YAZILAR'dan yeniden yazar; geri kalan alanlara dokunmaz. Isik diskteki katman PNG'lerinden (dosyadaki katman
    dikdortgenleriyle), okunamazsa eski kayittan. Kurulum ve ana menu garaji ortak kullanir. Donus: yazildi mi."""
    try:
        with open(yol, "r", encoding="utf-8") as fh:
            veri = json.load(fh)
    except Exception:
        log("HATA: %s okunamadi; yalniz-yerlesim icin once tam uretim calismali" % yol)
        return False
    if not ARMALAR or not YAZILAR:
        log("HATA: arma / yazi yeri kurulamadi (ARMALAR %d, YAZILAR %d); %s degistirilmedi" % (len(ARMALAR), len(YAZILAR), yol))
        return False
    px_x, px_y = int(veri.get("genislik") or AYAR['genislik']), int(veri.get("yukseklik") or AYAR['yukseklik'])
    k_alan = {}
    for k in (veri.get("katmanlar") or []):
        try:
            k_alan[k["kod"]] = (float(k["x0"]), float(k["y0"]), float(k["x1"]), float(k["y1"]))
        except Exception:
            pass
    eski = veri.get("armalar") or []
    veri["armalar"] = baski_kayitlari(ARMALAR, px_x, px_y, katman_yolu, k_alan, eski)
    veri["yazilar"] = baski_kayitlari(YAZILAR, px_x, px_y, katman_yolu, k_alan, veri.get("yazilar") or [], yazi=True)
    # denetim: eski dosyada da olan armalarin yeri degismemeli (ayni kamera, ayni model); degistiyse tam uretim gerekir
    for e in eski:
        for a in veri["armalar"]:
            if isinstance(e, dict) and a["kod"] == e.get("kod"):
                fark = max(abs(float(e.get(k, 0.0)) - a[k]) for k in ("cx", "cy", "ux", "uy", "vx", "vy"))
                if fark > 0.0015:
                    log("UYARI: '%s' armasinin yeri diskteki yerlesimden farkli (%.4f): model / kamera degismis, tam uretim gerekir" % (a["kod"], fark))
    veri["aciklama"] = aciklama
    veri["surum"] = surum
    with open(yol, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(veri, fh, indent=2)
        fh.write("\n")
    log("yerlesim guncellendi (render yok)", yol, "armalar", [a["kod"] for a in veri["armalar"]], "yazilar", [a["kod"] for a in veri["yazilar"]])
    return True


# ------------------------------------------------------------------ toon stili (KURYE_KURULUM_STIL=toon; deneme)
# Ayni sahnenin "Crossroad" tarzi ikinci hali (ana menu garajindaki toon'un, ana_menu_garaj.py > "toon stili" TUR 3'un, bu
# sahneye uyarlanmasi): duz renkli yuzeyler, isik DORT sert kademe (koyu / ara / orta / aydinlik), golgeler siyah degil
# lacivert-mor, desenli malzemeler kendi desenleriyle ama parlakligi birkac kademeye indirilmis, kose ve nesne altlarinda temas
# golgesi (AO), isik yayanlar (ekran, masa lambasi, ampul) kendi renginde. Kenar disleri ve gren arayuz filtresinden gelir
# (FircaFiltre.shader); burada cizgi yok. Cikti AYRI klasore (Resources/UI/KurulumToon/; dosya adlari ayni: sahne.png,
# katman_*.png, e_<kod>_<k>*.png, yerlesim.json), ara dosyalar ~/FoxCourier/hud_icons_final/kurulum_sahne_toon/ (cfg.json da
# orada: AYAR + KS_TOON_AYAR anahtarlari). Orijinal render'a ve dosyalarina dokunulmaz.
#
# ICE AKTARMA: bu dosyanin "ana()" cagrisindan onceki kismi baska betiklerin (ana_menu_garaj.py; onun uzerinden
# kayitlar_sahne.py, ayarlar_sahne.py) ad alaninda calistirilir. Bu bolum orada HICBIR SEY yapmaz: KS_TOON hep False baslar ve
# yalniz BU dosyanin ana()'si acar (ks_toon_baslat; ortam degiskenini de yalniz o okur). Adlar "ks_toon" / "KS_TOON" on ekli:
# ana_menu_garaj.py'nin kendi TOON / toon_* adlariyla cakismaz (o dosya bunlari bizden sonra tanimlar). Ortak fonksiyonlarin
# (ciz, maske_ciz, katman_yaz, etkilesim_*...) imzasi ve govdesi degismedi.
#
# YONTEM (Cycles'ta kalir): her cizim (sahne ve etkilesim kareleri) iki ayri cizimden numpy ile birlestirilir (ks_toon_ciz):
#   RENK  : butun malzemeler kendi temel renklerini isik olarak yayar (isik, golge, yansima yok; sekme 0, az ornek). Temel rengi
#           dugum agacina bagli malzemeler (siva, beton, ahsap, karton, kumas, harita, pano kagitlari...) desenleriyle, parlakligi
#           toon_desen_kademe kademeye indirilmis halde (ton korunur); oburleri tek duz renk. Notr (gri / bej) renkler hafifce
#           lavantaya kayar (toon_lavanta; sirket rengine boyanan gri parcalar HARIC: arayuz onlari sirket rengiyle carpar).
#   ISIK  : butun yuzeyler ayni mat beyaz (toon_beyaz), kose ve nesne altlarinda AO ile koyu (temas golgesi); sahnenin isiklari
#           aynen ama sert (gunes dar, spotlar kucuk, dolgu kisik). Isik yayanlar kameraya macenta gorunur (isaret): kademe rengi
#           onlara uygulanmaz. Bu cizim esiklemeden ONCE ~2 piksel bulaniklastirilir (sinir yine keskin; benek / kum gider).
#   SONUC = RENK x kademe(ISIK'in parlakligi). Esikler taban karenin (sahne.png) isik dagilimindan yuzdelikle bulunur
#           (toon_yuzde), butun yamalarda AYNI kalir (OUT_DIR/toon_esik.json; yalniz-etkilesim kipi buradan okur).
# Toz hacmi / isik huzmesi ve alan derinligi yok (duz renkte ara ton uretirler). Maske cizimi, sirket katmanlari (katman_*.png:
# kademeli gri; arayuz renkle carpar), armalar / yazilar ve yerlesim.json orijinaldeki fonksiyonlarla, aynen.
# ETKILESIM YAMALARI: fark yontemi (taban + (kare - taban)) kullanilmaz: kademe sinirlarinda benek birakir. Her kare (0 dahil)
# yama dikdortgeninin biraz genisinde (ks_toon_pay: bulaniklik yaricapi; kenar etkisi yamanin disinda kalsin) toon cizilir,
# dikdortgene kirpilir; yama = taban x (1 - w) + kare x w (w: karenin kare 0'dan farkli oldugu pikseller, degisen_agirlik):
# degismeyen pikseller tabanla birebir ayni (dikis yok), degisenler dogrudan karenin kademeli cizimi. Lamba sonukken kupa
# kareleri (sonuk) ayni yolla lamba yamasinin ustune. Yama katmanlari (_ana / _ikincil) orijinaldeki gibi.
KS_TOON = False          # yalniz bu dosyanin ana()'si acar (ks_toon_baslat): ice aktaran betiklerde hep False
KS_TOON_AYAR = dict(
    toon_golge=(0.36, 0.33, 0.44),        # 15.12: (0.33, 0.34, 0.58) lacivert-mor cok maviydi -> hafif mor, az doygun | koyu golge kademesi: temel renk x bu (lacivert-mor)
    toon_ara=(0.56, 0.53, 0.62),          # 15.12: eski (0.53, 0.53, 0.75) | ara kademe
    toon_orta=(0.80, 0.78, 0.82),         # 15.12: eski (0.77, 0.76, 0.92); neredeyse notr | orta kademe
    toon_acik=(1.08, 1.05, 1.02),       # aydinlik kademe (temel rengin kendisi; hafif parlak ve sicak)
    toon_gri=(0.0, 0.0, 0.0),           # aydinlik disindaki kademelerde (koyudan aciga) temel rengin griye cekilme payi
    toon_yuzde=(20.0, 42.0, 66.0),      # esikler: taban karenin isik parlakliginin yuzdelikleri (UC deger = dort kademe; IKI = uc)
    toon_esik=None,                     # elle esik (isik cizimindeki parlaklik, 0-1; kucukten buyuge, 2 ya da 3 deger)
    toon_gecis=0.004,                   # kademe sinirinin yari genisligi (parlaklik birimi; kucuk = keskin sinir)
    toon_doygunluk=1.42,                # temel renklerin doygunlugu (1 = aynen)
    toon_taban=(0.040, 0.034, 0.050),     # 15.12: eski (0.030, 0.032, 0.075) koyu lacivert -> notr koyu | en koyu renk (siyah yerine koyu lacivert): sonuc = s + (1 - s) x bu
    toon_isik_renk=0.2,                 # aydinlik kademede isigin renginin (sicak gunes, serin gok) payi (0 = tamamen duz)
    toon_isik_poz=0.0,                  # isik ciziminin pozlamasi (AYAR pozlama'ya eklenir; yalniz elle esik verildiyse onemli)
    toon_isik_bulanik=2.0,              # isik cizimine ESIKLEMEDEN ONCE kutu bulanikligi (piksel, 1920 genislikte); 0 = yok
    toon_yumusat=56.0,                  # LEKE: isigin kenar korumali dusuk frekans suzgecinin yaricapi (piksel, 1920 genislikte; 0 = kapali).
                                        # Esikten once; genis duz yuzeyde (duvar, tavan, zemin) kademe siniri buyuk, temiz egri olur
    toon_yumusat_esik=0.10,             # ... kenar esigi (en ust kademe esiginin orani): pencerede bundan kucuk isik oynamasi duzlenir,
                                        # buyuk sicrama (nesne siniri, yuz yonu, golge kenari) yerinde kalir. Buyuk = daha cok duzler
    toon_yumusat_tekrar=2,              # ... suzgecin ust uste uygulanma sayisi
    toon_yumusat_ayrinti=(0.03, 0.08),  # ... ayrinti maskesi: ~2 px pencerede isik oynamasi (en ust esige oranla) ilk degerin altinda
                                        # = duz yuzey (tam duzlenir), ikincinin ustunde = ayrinti (dikis, tabela yazisi, kablo: aynen)
    toon_ao=0.65,                       # temas golgesi: isik cizimindeki mat beyazin kose / nesne altinda koyulasma payi (0 = kapali)
    toon_ao_mesafe=0.22,                # ... AO isinlarinin boyu (m)
    toon_ao_tavan=0.0,                  # LEKE: asagi bakan yuzlerde (tavan) temas golgesinin payi (1 = digerleri gibi, 0 = yok): tavan-duvar
                                        # kosesinde sarkan koyu bant olmasin
    toon_beyaz=0.6,                     # isik cizimindeki mat beyazin yansitmasi (sekme isigi miktari)
    toon_emisyon=1.0,                   # isik yayan malzemelerin cevreye verdigi isik carpani
    toon_dolgu=0.35,                    # kamera tarafindaki dolgu isiginin (Ks_dolgu) guc carpani
    toon_kapi=1.0,                      # kapidaki soguk dolgunun (Ks_kapi) guc carpani
    toon_isik_boy=0.35,                 # nokta / spot isiklarin yumusaklik boyu carpani; gunes acisi en cok 0.6 derece
    toon_ornek_renk=48,                 # renk ciziminin ornek sayisi (kenar yumusatma; desenlerdeki AO kiri kumlanmasin)
    toon_alfa_esik=0.3,                 # alfa dokulu lekeler: bu degerin ustu DUZ opak, alti yok
    toon_lavanta=0.15,                    # 15.12: eski 0.40 | notr (doygunlugu dusuk) malzeme renklerinin lavantaya kayma payi (0 = kapali); sicak renklerde dortte bir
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
    # TUR 6 (14.12, "detaylar cok gitmis"): YENI YONTEM "pass" (varsayilan; ayrinti: Tools/Blender/toon_gecis.py ve
    # ana_menu_garaj.py > AYAR_TOON). Malzemelere dokunulmaz: orijinal malzemelerle TEK cizim, render pass'leri; RENK = DiffCol
    # (dokular aynen) x isigin kucuk olcekli ayrintisi + kademeli parlama, ISIK = gercek isik x AO. Ayni dosyalara (toon_renk.png
    # / toon_isik.png) yazilir: kademe birlesimi, esikler, etkilesim yamalari (ks_toon_cevreli dahil) AYNEN. Desen / gurultu /
    # lavanta / beyaz malzeme ayarlari yalniz "eski" yolda.
    toon_yontem="pass",                 # "pass" (varsayilan) | "eski"
    toon_pass_doygunluk=1.15,           # pass: DiffCol'un toplam doygunlugu
    toon_ayrinti_isik=0.5,              # pass: isigin yuksek frekansli bileseninin geri eklenen payi
    toon_parlak=0.6,                    # pass: kademeli parlama (Glossy) payi
    toon_renk_sade=0.0,                 # pass: istege bagli hafif renk sadelestirme (0 = KAPALI)
    toon_pass_isik_kaynak="karma",      # pass: "karma" | "goruntu" | "ham"
)
KS_TOON_DURUM = {}       # 'cift': malzeme adi -> (renk malzemesi, isik malzemesi); 'isikli'; 'esik'; 'bg'; 'gizli'; ortak malzemeler
KS_TOON_PARLAKLIK = (0.2126, 0.7152, 0.0722)
_KS_TOON_EM_RENK = ("Emission Color", "Emission")


def ks_toon_baslat():
    """YALNIZ bu dosyanin ana()'sindan: KURYE_KURULUM_STIL=toon ise toon kipini acar: cikti ve ara klasorler ayri, toon ayarlari
    AYAR'a eklenir (cfg.json ezebilir). Degilse hicbir seye dokunmaz (orijinal uretim bayt bayt ayni). -> acik mi"""
    global KS_TOON, OUT_DIR, CIKTI
    KS_TOON = os.environ.get("KURYE_KURULUM_STIL", "").strip().lower() == "toon"
    if not KS_TOON:
        return False
    OUT_DIR = os.path.join(os.path.expanduser("~"), "FoxCourier", "hud_icons_final", "kurulum_sahne_toon")
    CIKTI = os.path.join(_kok, "Resources", "UI", "KurulumToon") if _kok else OUT_DIR
    AYAR.update(KS_TOON_AYAR)
    return True


def _ks_toon_gir(dugum, adlar):
    """Dugumun adlardan ilk bulunan girdisi (Blender surumune gore ad degisir); yoksa None."""
    if dugum is None:
        return None
    for a in adlar:
        if a in dugum.inputs:
            return dugum.inputs[a]
    return None


def _ks_toon_cikis_dugumu(nt):
    cik = None
    for n in nt.nodes:
        if n.bl_idname == "ShaderNodeOutputMaterial":
            if cik is None or getattr(n, 'is_active_output', False):
                cik = n
    return cik


def _ks_toon_bos_mat(ad):
    """Dugumlu bos malzeme (Principled silinmis). -> (malzeme, dugum agaci, cikis dugumu)"""
    m = bpy.data.materials.new(ad)
    try:
        m.use_nodes = True
    except Exception:
        pass
    _MADE['materials'].append(m)
    nt = m.node_tree
    cik = _ks_toon_cikis_dugumu(nt)
    if cik is None:
        cik = nt.nodes.new("ShaderNodeOutputMaterial")
    for n in list(nt.nodes):
        if n.bl_idname == "ShaderNodeBsdfPrincipled":
            nt.nodes.remove(n)
    return m, nt, cik


def _ks_toon_dogrusal(c):
    """sRGB (goruntu) degeri -> dogrusal."""
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _ks_toon_resim_rengi(img):
    """Goruntu dokusunun ortalama rengi (dogrusal r, g, b); okunamazsa None. Bir kez hesaplanir."""
    onb = KS_TOON_DURUM.setdefault('resim', {})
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
            renk = tuple(_ks_toon_dogrusal(x) for x in o) if srgb else tuple(o)
    except Exception as e:
        log("toon: doku ortalamasi alinamadi:", img.name, e)
    onb[img.name] = renk
    return renk


def _ks_toon_soket_rengi(sok, derinlik=0):
    """Bir renk girdisine bagli dugum agacini makul TEK renge indirir (dogrusal r, g, b); indirilemezse None.
    Goruntu dokusu: ortalama renk. Karisim: bagli (dokulu) oran seyrek maske sayilir (0.25), sabit oran aynen. Tugla: iki tugla
    renginin ortasi. Renk rampasi: duraklarin ortalamasi. Renk girdili obur dugumler: girdisi."""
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
        return _ks_toon_resim_rengi(n.image)
    if tip == "ShaderNodeRGB":
        return tuple(float(x) for x in n.outputs[0].default_value[:3])
    if tip in ("ShaderNodeMixRGB", "ShaderNodeMix"):
        if tip == "ShaderNodeMixRGB":
            ifac, ia, ib = n.inputs["Fac"], n.inputs["Color1"], n.inputs["Color2"]
        else:
            if getattr(n, 'data_type', 'RGBA') != 'RGBA':
                return None
            ifac, ia, ib = n.inputs[0], n.inputs[6], n.inputs[7]
        a, b = _ks_toon_soket_rengi(ia, derinlik + 1), _ks_toon_soket_rengi(ib, derinlik + 1)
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
        a, b = _ks_toon_soket_rengi(n.inputs["Color1"], derinlik + 1), _ks_toon_soket_rengi(n.inputs["Color2"], derinlik + 1)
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
            return _ks_toon_soket_rengi(n.inputs[ad], derinlik + 1)
    return None


def _ks_toon_incele(mat):
    """Malzemenin toon icin ozeti: tur ('duz' | 'isikli' | 'saydam' | 'aynen'), renk (duz temel renk, dogrusal), em_renk ve
    em_bagli (isima rengi dokuya bagli mi: dizustu ekrani), alfa_bagli (alfa dokulu leke), guc okuma yeri (dugum adi, girdi adi),
    desenli (temel renk dugum agacina bagli: renk ciziminde kademelenerek kullanilir)."""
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
    cik = _ks_toon_cikis_dugumu(nt)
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
        r = _ks_toon_soket_rengi(yuzey.inputs["Color"]) or dc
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
                renk = _ks_toon_resim_rengi(temel.links[0].from_node.image)
        except Exception:
            renk = None
    if renk is None and isaretli:
        renk = dc
    if renk is None:
        renk = _ks_toon_soket_rengi(temel) or dc
    oz['renk'] = tuple(max(0.0, min(1.0, float(x))) for x in renk)
    secili = AYAR.get('toon_desenli')
    oz['desenli'] = bool(temel.is_linked and (secili is None or any(mat.name.startswith(a) for a in secili))
                         and not any(mat.name.startswith(a) for a in (AYAR.get('toon_duz') or ())))
    if oz['desenli'] and _ks_toon_gk_ad_duz(mat.name):
        oz['desenli'] = False          # TUR 5 ad kurali: kagit / not / fis... desensiz duz renk
    # saydam: gecirgen cam ya da sabit dusuk alfa (saat cami, ampul cami): toon'da gorunmez
    gec, alfa = _ks_toon_gir(b, ("Transmission Weight", "Transmission")), _ks_toon_gir(b, ("Alpha",))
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
    er, eg = _ks_toon_gir(b, _KS_TOON_EM_RENK), _ks_toon_gir(b, ("Emission Strength",))
    try:
        guc = float(eg.default_value) if eg is not None else (1.0 if er is not None else 0.0)
        if er is not None and guc > 1e-4:
            if er.is_linked:
                oz.update(tur='isikli', em_bagli=True, em_renk=_ks_toon_soket_rengi(er) or oz['renk'])
            else:
                c = tuple(float(x) for x in er.default_value[:3])
                if max(c) > 1e-4:
                    oz.update(tur='isikli', em_renk=c)
            if oz['tur'] == 'isikli' and eg is not None:
                oz['guc_yer'] = (b.name, eg.name)
    except Exception as e:
        log("toon: isima okunamadi (duz sayildi):", mat.name, e)
    return oz


def _ks_toon_lavanta(c):
    """Notr (doygunlugu dusuk) duz rengi lavantaya kaydirir (dogrusal -> dogrusal; hesap goruntu degerinde): gri duvar ve zemin
    periwinkle'a doner, canli renkler (turuncu bisiklet, yesil kusak) aynen kalir, sicak renkler (bej siva, karton, ahsap) dortte bir."""
    k = float(AYAR.get('toon_lavanta', 0.0))
    if k <= 1e-4:
        return c
    g = [x * 12.92 if x <= 0.0031308 else 1.055 * (x ** (1.0 / 2.4)) - 0.055 for x in (max(0.0, min(1.0, float(v))) for v in c[:3])]
    en, ek = max(g), min(g)
    doy = (en - ek) / en if en > 1e-4 else 0.0
    w = k * max(0.0, min(1.0, 1.0 - doy / 0.45))
    if g[0] > g[2] * 1.06:
        w *= 0.25
    lr = AYAR['toon_lavanta_renk']
    g = [max(0.0, min(1.0, x * (1.0 + w * (float(lr[i]) - 1.0)))) for i, x in enumerate(g)]
    return tuple(_ks_toon_dogrusal(x) for x in g)


def _ks_toon_ao_renk(nt, k):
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
        pay = 1.0 - float(AYAR.get('toon_ao_tavan', 1.0))
        if pay <= 1e-6:
            return r.outputs[0]          # tavan AO'su digerleri gibi (eski davranis, ayni dugumler)
        try:
            # LEKE: asagi bakan yuzlerde (tavan) AO payi: sonuc = r + (k - r) x tavan x pay; pay = 1 - toon_ao_tavan
            # (ana_menu_garaj.py > _toon_ao_renk ile ayni dugumler)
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
            pd = nt.nodes.new("ShaderNodeMath")
            pd.operation = 'MULTIPLY'
            nt.links.new(t1.outputs[0], pd.inputs[0])
            pd.inputs[1].default_value = pay
            top = nt.nodes.new("ShaderNodeMath")
            top.operation = 'ADD'
            nt.links.new(r.outputs[0], top.inputs[0])
            nt.links.new(pd.outputs[0], top.inputs[1])
            return top.outputs[0]
        except Exception as e:
            log("toon: tavan AO ayari kurulamadi (AO her yerde):", e)
            return r.outputs[0]
    except Exception as e:
        log("toon: AO dugumu kurulamadi (temas golgesi yok):", e)
        return None


def _ks_toon_ortak(ad):
    """Ortak malzemeler: 'beyaz' (isik cizimindeki mat beyaz; kose ve nesne altlarinda AO ile koyulasir), 'saydam' (gorunmez)."""
    if ad in KS_TOON_DURUM:
        return KS_TOON_DURUM[ad]
    m, nt, cik = _ks_toon_bos_mat("KsToon_" + ad)
    if ad == 'saydam':
        d = nt.nodes.new("ShaderNodeBsdfTransparent")
    else:
        k = float(AYAR['toon_beyaz'])
        d = nt.nodes.new("ShaderNodeBsdfDiffuse")
        d.inputs["Color"].default_value = (k, k, k, 1.0)
        ao = _ks_toon_ao_renk(nt, k)
        if ao is not None:
            nt.links.new(ao, d.inputs["Color"])
    nt.links.new(d.outputs[0], cik.inputs["Surface"])
    KS_TOON_DURUM[ad] = m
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


def _ks_toon_gk_acik():
    """Yumusak gurultu duzlemesi acik mi (cfg ile kapatilabilir)."""
    return bool(AYAR.get('toon_gurultu_duz', True)) or float(AYAR.get('toon_gurultu_genlik', 0.15)) < 0.999


def _ks_toon_gk_ad_duz(ad):
    """Ad kurali: malzeme adinin parcalarindan biri toon_duz_ad'da (uzun anahtar: parca onunla baslar; kisa anahtar, 'not' / 'fis'
    gibi: parca, sondaki rakamlar atilinca, ona esit) ve hicbiri toon_duz_ad_haric'te degilse True (desensiz duz renk)."""
    import re
    if not _ks_toon_gk_acik():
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


def _ks_toon_gk_resim_yumusak(img):
    """Goruntu dokusu yumusak mi (dusuk kontrast, keskin kenarsiz: kagit / kumas fotografi) -> bool. Bir kez hesaplanir."""
    onb = KS_TOON_DURUM.setdefault('resim_yumusak', {})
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
_ks_toon_GK_KESKIN_ISLEM = ('GREATER_THAN', 'LESS_THAN', 'COMPARE', 'ROUND', 'FLOOR', 'CEIL', 'TRUNC', 'SNAP', 'SIGN', 'MODULO',
                        'FLOORED_MODULO', 'FRACT', 'PINGPONG', 'WRAP')
# Temel renge degisken (yere / nesneye gore degisen) deger getiren dugumler: duzlemeden sonra biri kaldiysa desen YAPISAL
_ks_toon_GK_DEGISKEN = ('ShaderNodeAmbientOcclusion', 'ShaderNodeNewGeometry', 'ShaderNodeAttribute', 'ShaderNodeObjectInfo',
                    'ShaderNodeLayerWeight', 'ShaderNodeFresnel', 'ShaderNodeVertexColor', 'ShaderNodeUVMap', 'ShaderNodeBevel',
                    'ShaderNodeWireframe', 'ShaderNodeLightPath', 'ShaderNodeCameraData', 'ShaderNodeParticleInfo',
                    'ShaderNodePointInfo', 'ShaderNodeHairInfo', 'ShaderNodeTangent', 'ShaderNodeGroup')


def _ks_toon_gk_keskin_mi(n, sok):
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
            if op in _ks_toon_GK_KESKIN_ISLEM:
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


def _ks_toon_gk_kaynak_ort(n, cikis):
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
        if _ks_toon_gk_resim_yumusak(n.image):
            r = _ks_toon_resim_rengi(n.image)
            if r is not None:
                return (tuple(r[:3]), 0.0)
        return None
    return None


def _ks_toon_gurultu_duzle(nt, b, ad=""):
    """Renk ciziminin malzeme KOPYASINDA temel renge giden yumusak gurultu baglantilarini duzler (ustteki TUR 5 aciklamasi).
    -> True: temel renkte hala yapisal desen var (kademele); False: desen tamamen yumusakti (kademeleme atlanir)."""
    temel = b.inputs["Base Color"]
    if not temel.is_linked:
        return False
    if not _ks_toon_gk_acik():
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
        if alt and _ks_toon_gk_keskin_mi(n, sok):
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
            ort = _ks_toon_gk_kaynak_ort(n, c)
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
        if n.bl_idname.startswith("ShaderNodeTex") or n.bl_idname in _ks_toon_GK_DEGISKEN:
            yapisal = True
            break
        for s in n.inputs:
            for l in s.links:
                if not getattr(l, 'is_muted', False):
                    yigin.append(l.from_node)
    if sayi:
        log("toon: yumusak gurultu", "duzlendi" if duz else "kisildi", ad, sayi, "baglanti;", "yapisal desen var" if yapisal else "desen yok")
    return yapisal


def _ks_toon_renk_mat(mat, oz):
    """RENK cizimindeki malzeme: duz rengini (isik yayan: isima rengini / ekran resmini) isik olarak yayar. Alfa, desen ya da isima
    rengi dugume bagliysa malzemenin KOPYASI uzerinde (bagli dugumler kopyada durur); degilse tek dugumlu yeni malzeme.
    -> (malzeme, isima dugumunun adi)"""
    isikli_mi = oz['tur'] == 'isikli'
    desenli = bool(oz.get('desenli')) and not isikli_mi
    if oz['b'] is not None and (oz['alfa_bagli'] or desenli or (isikli_mi and oz['em_bagli'])):
        m = mat.copy()
        m.name = "KsToon_renk_" + mat.name
        _MADE['materials'].append(m)
        nt = m.node_tree
        b = nt.nodes.get(oz['b'])
        cik = _ks_toon_cikis_dugumu(nt)
    else:
        m, nt, cik = _ks_toon_bos_mat("KsToon_renk_" + mat.name)
        b = None
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.0
    c = oz['em_renk'] if isikli_mi and oz['em_renk'] is not None else oz['renk']
    boyanan = mat.name in KS_TOON_DURUM.get('boyanir', ())
    if not isikli_mi and not desenli and not boyanan:
        c = _ks_toon_lavanta(c)
    em.inputs["Color"].default_value = (c[0], c[1], c[2], 1.0)
    if b is not None and isikli_mi and oz['em_bagli']:
        nt.links.new(_ks_toon_gir(b, _KS_TOON_EM_RENK).links[0].from_socket, em.inputs["Color"])
    elif b is not None and desenli:
        try:
            # deseni kademele: parlaklik goruntu (gamma) uzayinda en yakin kademeye yuvarlanir, renk ayni oranla carpilir (ton
            # korunur; kanal basina yuvarlama lekelerde renk kaymasi yapardi). En koyu kademe adimin yarisi (tam siyah yok).
            yapisal = _ks_toon_gurultu_duzle(nt, b, mat.name)    # TUR 5: yumusak gurultu ortalamaya (kamuflaj lekesi yok)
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
            if not boyanan:
                lv = _ks_toon_lavanta(oz['renk'])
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
        nt.links.new(_ks_toon_gir(b, ("Alpha",)).links[0].from_socket, es.inputs[0])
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


def _ks_toon_isik_mat(mat, oz):
    """ISIK cizimindeki isik yayan malzeme: sahneye kendi rengiyle isik verir (mat beyaz + isima), kameraya macenta gorunur
    (isaret: ks_toon_birlestir isik yayani bundan tanir, kademe rengi uygulamaz).
    -> (malzeme, isima dugumunun adi, kamera anahtari dugumunun adi)"""
    m, nt, cik = _ks_toon_bos_mat("KsToon_isik_" + mat.name)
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
    kam.inputs["Color"].default_value = (1.0, 0.0, 1.0, 1.0)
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


def ks_toon_cift(mat):
    """Malzemenin toon karsiliklari: (RENK cizimindeki, ISIK cizimindeki). Ilk istendiginde kurulur; kurulamazsa malzemenin
    kendisi (o parca orijinal gorunumuyle kalir, log'a yazilir)."""
    ciftler = KS_TOON_DURUM.setdefault('cift', {})
    if mat.name in ciftler:
        return ciftler[mat.name]
    cift = (mat, mat)
    try:
        oz = _ks_toon_incele(mat)
        if oz['tur'] == 'saydam':
            cift = (_ks_toon_ortak('saydam'), _ks_toon_ortak('saydam'))
        elif oz['tur'] == 'isikli':
            rm, r_em = _ks_toon_renk_mat(mat, oz)
            im, i_em, i_kam = _ks_toon_isik_mat(mat, oz)
            KS_TOON_DURUM.setdefault('isikli', []).append(dict(asil=mat, oz=oz, renk=rm, renk_em=r_em, isik=im, isik_em=i_em, isik_kam=i_kam))
            cift = (rm, im)
        elif oz['tur'] == 'duz':
            cift = (_ks_toon_renk_mat(mat, oz)[0], _ks_toon_ortak('beyaz'))
    except Exception:
        log("HATA toon malzemesi (orijinal kaldi):", mat.name, "\n" + traceback.format_exc())
        cift = (mat, mat)
    ciftler[mat.name] = cift
    return cift


def ks_toon_esitle():
    """Isik yayan malzemelerin gucunu toon karsiliklarina yazar: renk ciziminde kendi renginde (guc en cok 1), isik ciziminde
    sahneye kendi gucuyle isik verir ve kameraya 'isik yayan' isaretiyle gorunur. (Lamba ve ekran sonerken nesneleri gizlenir:
    poz; guc degismez.)"""
    for k in KS_TOON_DURUM.get('isikli', []):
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


def _ks_toon_slotlar():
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


def _ks_toon_uygula(slotlar, hangi):
    """Yuvalara toon karsiliklarini koyar (hangi: 0 RENK, 1 ISIK). Once butun karsiliklar kurulur, sonra gucler eslenir."""
    for me, mats in slotlar:
        for i, m in enumerate(mats):
            if m is not None:
                me.materials[i] = ks_toon_cift(m)[hangi]
    ks_toon_esitle()


def _ks_toon_geri(slotlar):
    for me, mats in slotlar or ():
        for i, m in enumerate(mats):
            try:
                me.materials[i] = m
            except Exception:
                pass


def ks_toon_gizle():
    """Butun malzemesi saydam olan nesneler (saat cami, ampul cami) toon'da hic cizilmez (gorunmezlerdi ama AO isinlarini keser,
    maskede onlerindeki parcayi oyarlardi). poz() bazi nesnelerin gorunurlugunu yeniden yazdigi icin her cizimden once cagrilir."""
    for o in KS_TOON_DURUM.get('gizli', ()):
        try:
            o.hide_render = True
        except Exception:
            pass


def _ks_toon_parlaklik(a):
    return a[:, :, 0] * KS_TOON_PARLAKLIK[0] + a[:, :, 1] * KS_TOON_PARLAKLIK[1] + a[:, :, 2] * KS_TOON_PARLAKLIK[2]


def _ks_toon_esik_yolu():
    return os.path.join(OUT_DIR, "toon_esik.json")


def _ks_toon_esik_bul(isik, np):
    """Kademe esikleri (isik cizimindeki parlaklik; kucukten buyuge, 2 ya da 3 deger): cfg'deki toon_esik ya da bu karenin
    yuzdelikleri (toon_yuzde). Isik yayanlarin macenta isareti az piksel: yuzdeligi kaydirmaz."""
    e = AYAR.get('toon_esik')
    if e:
        t = [float(x) for x in e]
    else:
        l = _ks_toon_parlaklik(isik)
        t = [float(np.percentile(l, float(x))) for x in AYAR['toon_yuzde']]
        # uclar: cok karanlik / cok patlamis karede de butun kademeler kalsin (tam beyaz piksel her zaman aydinlik)
        n = len(t)
        t[-1] = max(0.04 * n, min(0.90, t[-1]))
        for i in range(n - 2, -1, -1):
            t[i] = min(t[i], t[i + 1] - 0.03)
        t[0] = max(0.03, t[0])
    for i in range(1, len(t)):
        t[i] = max(t[i], t[i - 1] + 0.01)
    return tuple(min(0.999, x) for x in t)


def _ks_toon_yaricaplar(px_x):
    """(isik bulanikliginin, isik rengi bulanikliginin) yaricapi (piksel)."""
    r1 = int(round(float(AYAR['toon_isik_bulanik']) * px_x / 1920.0))
    r2 = max(2, int(round(0.012 * px_x))) if float(AYAR['toon_isik_renk']) > 1e-4 else 0
    return max(0, r1), r2


def ks_toon_pay(px_x):
    """Etkilesim karesi yama dikdortgeninden her yanda bu kadar piksel genis cizilir: bulanikliklarin kenar etkisi (kenar pikseli
    tekrarlanir) kirpilan payda kalir, yamanin ici tam karedeki hesapla ayni cikar."""
    return max(_ks_toon_yaricaplar(px_x)) + 2


# LEKE DUZELTMESI (ana_menu_garaj.py > TUR 4 ile ayni; commit ad1ede37): tavanda / ust duvarlarda / tabela cevresinde amip gibi
# dalgali acik lekeler vardi. Genis duz yuzeyde isik cok yavas degisir; isik ciziminin dusuk frekansli gurultusu (az ornek +
# denoiser lekesi) ve tavan-duvar kosesindeki AO bu gecisin kademe sinirini dalgalandirir. Esikten once isik parlakligi kenar
# korumali dusuk frekans suzgecinden gecer (kendi kendine rehberli suzgec; toon_yumusat / _esik / _tekrar), kucuk ayrinti
# (dikis, yazi, kablo) ayrinti maskesiyle (toon_yumusat_ayrinti) suzulmemis isigi kullanir; asagi bakan yuzlerde AO yok
# (toon_ao_tavan). Ayarlar ve varsayilanlar garajinkiyle ayni; toon_yumusat 0 iken birlesim eskisiyle bayt bayt ayni.
# YAMALAR: suzgec genis (yaricap x 4 x tekrar ~ 230 px): yama kendi kucuk cizimiyle suzulse kenarlarinda tabandan farkli kademe
# (dikis) cikar. Bu yuzden yama, tabanin ham isik cizimine (OUT_DIR/toon_isik_taban.png; tam uretim yazar) yerlestirilip
# yeterince genis bir pencerede (ks_toon_cevre_payi) tabanla AYNI hesapla birlestirilir (ks_toon_cevreli): yamanin degismeyen
# pikselleri tabanla ayni kademeye oturur. kayitlar_sahne.py ve ayarlar_sahne.py de (garajin toon_ciz'i ile) bunu kullanir.
def _ks_toon_kutu2(a, r):
    """Iki kez ust uste kutu bulanikligi (yaricap r / 2 + r / 2: cadir cekirdek; tek kutunun kare izi kalmaz)."""
    h = max(1, int(round(r / 2.0)))
    return _bulanik(_bulanik(a, h), h)


def _ks_toon_rehberli(p, r, eps, np):
    """Kendi kendine rehberli suzgec (guided filter, He 2010): r yaricapli pencerede degisimi eps'ten kucuk yerler pencerenin
    ortalamasina iner (duz yuzeydeki yavas isik gecisi ve leke gurultusu), buyuk sicramalar (nesne siniri, yuz yonu) yerinde kalir."""
    m = _ks_toon_kutu2(p, r)
    v = np.maximum(_ks_toon_kutu2(p * p, r) - m * m, 0.0)
    a = v / (v + eps)
    b = m - a * m
    return _ks_toon_kutu2(a, r) * p + _ks_toon_kutu2(b, r)


def _ks_toon_yumusat_r(px_x):
    """Rehberli suzgecin yaricapi (piksel); 2'den kucukse suzgec kapali."""
    return int(round(float(AYAR.get('toon_yumusat') or 0.0) * px_x / 1920.0))


def _ks_toon_yumusat(l, px_x, birim, np):
    """Isik parlakligini ESIKLEMEDEN ONCE genis duz yuzeylerde dusuk frekansa indirir (ana_menu_garaj.py > _toon_yumusat'in
    aynisi; ayarlar AYAR'dan). birim: esiklerin olcusu (en ust esik)."""
    r = _ks_toon_yumusat_r(px_x)
    if r < 2:
        return l
    birim = max(1e-3, float(birim))
    eps = (float(AYAR['toon_yumusat_esik']) * birim) ** 2
    q = l
    for _ in range(max(1, int(AYAR.get('toon_yumusat_tekrar') or 1))):
        q = _ks_toon_rehberli(q, r, eps, np)
    # ayrinti maskesi: kucuk pencerede (~2 px) parlaklik oynamasi buyukse orasi ayrintidir, isik aynen kalir
    rs = max(1, int(round(2.0 * px_x / 1920.0)))
    mo = _bulanik(l, rs)
    d = np.sqrt(np.maximum(_bulanik(l * l, rs) - mo * mo, 0.0)) / birim
    d0, d1 = [float(x) for x in AYAR['toon_yumusat_ayrinti']]
    x = np.clip((d - d0) / max(1e-6, d1 - d0), 0.0, 1.0)
    w = 1.0 - x * x * (3.0 - 2.0 * x)
    w = np.clip(_bulanik(w, 2 * rs), 0.0, 1.0) ** 2      # ayrintinin cevresi de korunur (yumusak gecis)
    return (l + (q - l) * w).astype(np.float32)


def ks_toon_cevre_payi(px_x):
    """Birlesimin bir pikseli ham isik ciziminde en cok bu kadar uzaktaki piksellere bakar (isik bulanikligi + rehberli suzgec /
    ayrinti maskesi / isik rengi bulanikligi). Ayarlar AYAR'in toon_* anahtarlari (garajin AYAR_TOON'u da ayni adlarla)."""
    r1 = max(0, int(round(float(AYAR.get('toon_isik_bulanik') or 0.0) * px_x / 1920.0)))
    r = _ks_toon_yumusat_r(px_x)
    h = max(1, int(round(r / 2.0))) if r >= 2 else 0
    n = max(1, int(AYAR.get('toon_yumusat_tekrar') or 1))
    rs = max(1, int(round(2.0 * px_x / 1920.0)))
    r2 = max(2, int(round(0.012 * px_x))) if float(AYAR.get('toon_isik_renk') or 0.0) > 1e-4 else 0
    return r1 + max(4 * h * n, 3 * rs if r >= 2 else 0, r2) + 4


_KS_TOON_TABAN = {}      # tabanin ham isik cizimi: dosya yolu -> dizi (yamalar tabanin cevresinde birlestirilir)


def _ks_toon_taban_yolu():
    return os.path.join(OUT_DIR, "toon_isik_taban.png")


def ks_toon_taban_isik_kaydet(y_isik, dizi=None):
    """Tam karenin ham isik cizimini (toon_ciz'in yazdigi toon_isik.png) OUT_DIR/toon_isik_taban.png'ye kopyalar: sonraki yamalar
    (ayni calismada ya da yalniz-yama / yalniz-etkilesim kipinde diskten) bunun cevresinde birlestirilir."""
    import shutil
    hedef = _ks_toon_taban_yolu()
    try:
        if os.path.abspath(y_isik) != os.path.abspath(hedef):
            shutil.copyfile(y_isik, hedef)
        _KS_TOON_TABAN[hedef] = dizi
    except Exception as e:
        _KS_TOON_TABAN.pop(hedef, None)
        log("toon: tabanin isik cizimi kaydedilemedi (yamalar kendi cizimleriyle birlesir):", e)


def ks_toon_taban_isik():
    """Tabanin ham isik cizimi (h, w, 4; satirlar alttan yukari) ya da None (dosya yok)."""
    hedef = _ks_toon_taban_yolu()
    d = _KS_TOON_TABAN.get(hedef)
    if d is None and os.path.exists(hedef):
        try:
            d = _oku(hedef)
            _KS_TOON_TABAN[hedef] = d
        except Exception as e:
            log("toon: %s okunamadi:" % hedef, e)
            d = None
    return d


def ks_toon_cevreli(birlestir, renk, isik, kutu, sinir, px_x, px_y):
    """Yamanin birlesimi tabanin cevresinde: renk / isik (kutu dikdortgeninin cizimi; piksel, sol ustten; satirlar alttan yukari)
    tabanin ham isik ciziminin icine yerlestirilir, sinir'in ks_toon_cevre_payi kadar genisinde birlestir(renk, isik) cagrilir
    (rehberli suzgec tam karedeki gibi tabanin isigini gorur), sonuc sinir'a kirpilir. -> sinir boyunda dizi ya da None
    (suzgec kapali ya da tabanin isik cizimi yok: cagiran eski yolla, yalniz yamanin kendi ciziminden birlestirir)."""
    import numpy as np
    if _ks_toon_yumusat_r(px_x) < 2:
        return None
    taban = ks_toon_taban_isik()
    if taban is None or taban.shape[0] != px_y or taban.shape[1] != px_x:
        if not KS_TOON_DURUM.get('taban_uyari'):
            KS_TOON_DURUM['taban_uyari'] = True
            log("UYARI toon: %s yok ya da boyu farkli; yamalar yalniz kendi cizimleriyle birlesir (kenarda tabandan farkli kademe "
                "olabilir; once tam uretim calismali)" % _ks_toon_taban_yolu())
        return None
    kw, kh = kutu[2] - kutu[0], kutu[3] - kutu[1]
    if renk.shape[0] < kh or renk.shape[1] < kw or isik.shape[0] < kh or isik.shape[1] < kw:
        log("UYARI toon: yama cizimi beklenenden kucuk (%dx%d, beklenen %dx%d); kendi ciziminden birlesir"
            % (isik.shape[1], isik.shape[0], kw, kh))
        return None
    pay = ks_toon_cevre_payi(px_x)
    pen = (max(0, sinir[0] - pay), max(0, sinir[1] - pay), min(px_x, sinir[2] + pay), min(px_y, sinir[3] + pay))
    iw = np.array(_kirp(taban, pen, px_y)[:, :, :3], dtype=np.float32)
    rw = np.zeros_like(iw)
    ax0, ay0, ax1, ay1 = max(kutu[0], pen[0]), max(kutu[1], pen[1]), min(kutu[2], pen[2]), min(kutu[3], pen[3])
    if ax1 > ax0 and ay1 > ay0:
        # satirlar alttan yukari: dizinin j. satiri resmin (h - dikdortgen[3] + j). alttan satiri
        wr, wc = slice(pen[3] - ay1, pen[3] - ay0), slice(ax0 - pen[0], ax1 - pen[0])
        pr, pc = slice(kutu[3] - ay1, kutu[3] - ay0), slice(ax0 - kutu[0], ax1 - kutu[0])
        iw[wr, wc] = isik[pr, pc, :3]
        rw[wr, wc] = renk[pr, pc, :3]
    cik = birlestir(rw, iw)
    return cik[pen[3] - sinir[3]:pen[3] - sinir[1], sinir[0] - pen[0]:sinir[2] - pen[0]]


def ks_toon_yama_cevreli(yol, sinir, px_x, px_y, birlestir):
    """Garajin toon_ciz'i (ana_menu_garaj.py) ile cizilmis bir yamayi (yol; OUT_DIR'deki toon_renk.png / toon_isik.png'den)
    tabanin cevresinde yeniden birlestirip yol'a yazar (kayitlar_sahne.py, ayarlar_sahne.py). -> yazildi mi"""
    import numpy as np
    try:
        renk = _oku(os.path.join(OUT_DIR, "toon_renk.png"))
        isik = _oku(os.path.join(OUT_DIR, "toon_isik.png"))
        cik = ks_toon_cevreli(lambda r_, i_: birlestir(r_, i_, px_x, np), renk, isik, sinir, sinir, px_x, px_y)
        if cik is None:
            return False
        _yaz(cik, yol)
        return True
    except Exception:
        log("HATA toon: yama tabanin cevresinde birlestirilemedi (kendi ciziminden birlesimi kaldi)\n" + traceback.format_exc())
        return False


def ks_toon_birlestir(renk, isik, px_x, np):
    """RENK x kademe(ISIK) -> (h, w, 4) opak dizi (goruntu degerleri). Esikler KS_TOON_DURUM['esik'] (2 deger: koyu / orta /
    aydinlik; 3 deger: koyu / ara / orta / aydinlik)."""
    hh, ww = min(renk.shape[0], isik.shape[0]), min(renk.shape[1], isik.shape[1])
    a = renk[:hh, :ww, :3].astype(np.float32)
    ham = isik[:hh, :ww, :3].astype(np.float32)
    # isik yayanlar kameraya macenta gorunur: m = 1 (kenarlarda kismi). Isik hesabinda beyaz sayilir, kademe rengi uygulanmaz.
    m = np.clip((np.minimum(ham[:, :, 0], ham[:, :, 2]) - ham[:, :, 1] - 0.3) / 0.5, 0.0, 1.0)[:, :, None]
    li = ham * (1.0 - m) + m
    r1, r2 = _ks_toon_yaricaplar(px_x)
    if r1 >= 1:
        li = _bulanik(li, r1)      # esikten once: sinir keskin kalir, benek gider
    l = _ks_toon_parlaklik(li)
    esikler = list(KS_TOON_DURUM['esik'])
    g = max(1e-4, float(AYAR['toon_gecis']))
    l = _ks_toon_yumusat(l, px_x, esikler[-1], np)      # LEKE: genis duz yuzeylerde kademe siniri temiz, buyuk egri
    l = np.maximum(l, m[:, :, 0])

    def vek(v):
        return np.array([float(x) for x in v[:3]], dtype=np.float32)
    golge, orta, acik = vek(AYAR['toon_golge']), vek(AYAR['toon_orta']), vek(AYAR['toon_acik'])
    if len(esikler) >= 3:
        renkler = [golge, vek(AYAR['toon_ara']) if AYAR.get('toon_ara') is not None else (golge + orta) * 0.5, orta, acik]
        esikler = esikler[:3]
    else:
        renkler = [golge, orta, acik]
    k = float(AYAR['toon_isik_renk'])
    if k > 1e-4 and r2 >= 1:
        # isigin rengi (sicak gunes / lamba, serin gok): genis bulanik, yalniz aydinlik kademede ve kisik (yuzey duz kalsin)
        lb = _bulanik(li, r2)
        kro = np.clip(lb / np.maximum(_ks_toon_parlaklik(lb), 1e-3)[:, :, None], 0.75, 1.25)
        renkler[-1] = renkler[-1] * (1.0 + k * (kro - 1.0))
    gri = a.mean(axis=2, keepdims=True)
    a = np.clip(gri + (a - gri) * float(AYAR['toon_doygunluk']), 0.0, 1.0)
    gri = a.mean(axis=2, keepdims=True)
    kg = [float(x) for x in AYAR['toon_gri']]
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
        s = s + (a + (gri - a) * kgi) * c * pay
        onceki = w
    s = np.clip(s, 0.0, 1.0)
    s = s + (1.0 - s) * vek(AYAR['toon_taban'])
    s = s * (1.0 - m) + a * m          # isik yayanlar: kendi renkleri (kademe ve taban uygulanmaz)
    cik = np.ones((hh, ww, 4), dtype=np.float32)
    cik[:, :, :3] = np.clip(s, 0.0, 1.0)
    return cik


def ks_toon_ciz(yol, px_x, px_y, ornek, sinir=None):
    """ciz'in toon hali (ayni cagri): RENK ve ISIK cizimleri (OUT_DIR/toon_renk.png, toon_isik.png), sonra kademeli birlesim
    yol'a yazilir (RGBA, opak). sinir verilirse cizim ks_toon_pay kadar genis yapilir ve birlesimden sonra sinir'a kirpilir
    (cikti yine tam sinir boyunda). Malzeme yuvalari cizimden sonra orijinallerine doner (maske cizimi orijinallerle calisir)."""
    import numpy as np
    y_renk, y_isik = os.path.join(OUT_DIR, "toon_renk.png"), os.path.join(OUT_DIR, "toon_isik.png")
    gen = None
    if sinir is not None:
        p = ks_toon_pay(px_x)
        gen = (max(0, sinir[0] - p), max(0, sinir[1] - p), min(px_x, sinir[2] + p), min(px_y, sinir[3] + p))
    ks_toon_gizle()
    if not (ks_toon_pass_mi() and ks_toon_pass_ciz(y_renk, y_isik, px_x, px_y, ornek, gen)):
        ks_toon_eski_ciz(y_renk, y_isik, px_x, px_y, ornek, gen)
    ks_toon_ciz_birlestir(yol, y_renk, y_isik, px_x, px_y, sinir, gen)


def ks_toon_tg():
    """toon_gecis.py'nin ad alani (pass yontemi; ilk istendiginde ayri bir ad alaninda calistirilir, sonra bellekte)."""
    g = globals()
    if g.get('_KS_TOON_TG') is None:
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
        g['_KS_TOON_TG'] = ns
    return g['_KS_TOON_TG']


def ks_toon_pass_mi():
    """cfg toon_yontem: "pass" (varsayilan) mi, "eski" mi."""
    return str(AYAR.get('toon_yontem', 'pass')).strip().lower() != "eski"


def ks_toon_pass_ciz(y_renk, y_isik, px_x, px_y, ornek, gen=None):
    """YENI YONTEM (toon_gecis.py): orijinal malzemelerle tek cizim (gen: genisletilmis yama dikdortgeni ya da None), render
    pass'leri -> eski yolun RENK / ISIK dosyalari (ayni anlam ve bicim). Hata: log + False (cagiran eski yolla cizer)."""
    t0 = time.time()
    try:
        tg = ks_toon_tg()
        ay = tg['tg_ayar'](AYAR)
        y_exr = os.path.join(OUT_DIR, "toon_gecis.exr")
        g = tg['tg_ciz'](SC, lambda y: ciz(y, px_x, px_y, ornek, gen), y_exr, AYAR.get('toon_ao_mesafe'), ay, log)
        poz = float(AYAR['pozlama']) + float(AYAR.get('toon_isik_poz', 0.0))
        doy = float(ay('toon_pass_doygunluk')) / max(1e-3, float(AYAR.get('toon_doygunluk', 1.0)))
        renk, isik, bilgi = tg['tg_renk_isik'](g, ay, poz, px_x, doy, AYAR.get('toon_ao_tavan', 1.0), log)
        _yaz(renk, y_renk)
        _yaz(isik, y_isik)
        log("toon pass: tek cizim + birlesim %.0f sn" % (time.time() - t0), bilgi)
        return True
    except Exception:
        log("UYARI toon pass: bu ve SONRAKI cizimler eski yontemle (RENK + ISIK; yontemler karismasin)\n"
            + traceback.format_exc().replace("Traceback (most recent call last):", "Iz (en son cagri sonda):"))
        AYAR['toon_yontem'] = "eski"
        return False


def ks_toon_eski_ciz(y_renk, y_isik, px_x, px_y, ornek, gen=None):
    """ESKI YONTEM (toon_yontem "eski"; pass hata verirse de): RENK ve ISIK cizimleri. Malzeme yuvalari sonra geri doner."""
    vs, cy = SC.view_settings, SC.cycles
    onceki = (vs.view_transform, vs.look, vs.exposure)
    ayarlar = {}
    for ad in ("use_denoising", "max_bounces", "use_adaptive_sampling"):
        try:
            ayarlar[ad] = getattr(cy, ad)
        except Exception:
            pass
    bg = KS_TOON_DURUM.get('bg')
    bg_guc = None
    slotlar = _ks_toon_slotlar()
    try:
        try:
            vs.view_transform = 'Standard'       # renkler ve isik miktari bozulmadan (AgX egri uygular)
            vs.look = 'None'
        except Exception:
            pass
        # 1) RENK: duz renkler isik olarak; isik, golge, sekme yok; kapidan gorunen gok kendi renginde
        vs.exposure = 0.0
        _ks_toon_uygula(slotlar, 0)
        for ad, deger in (("use_denoising", False), ("max_bounces", 0), ("use_adaptive_sampling", False)):
            try:
                setattr(cy, ad, deger)
            except Exception:
                pass
        if bg is not None:
            bg_guc = bg.inputs[1].default_value
            bg.inputs[1].default_value = 1.0
        ciz(y_renk, px_x, px_y, max(8, min(int(ornek), int(AYAR['toon_ornek_renk']))), gen)
        if bg is not None:
            bg.inputs[1].default_value = bg_guc
            bg_guc = None
        for ad, deger in ayarlar.items():
            try:
                setattr(cy, ad, deger)
            except Exception:
                pass
        # 2) ISIK: mat beyaz yuzeyler, sahnenin isiklari
        _ks_toon_uygula(slotlar, 1)
        vs.exposure = float(AYAR['pozlama']) + float(AYAR['toon_isik_poz'])
        ciz(y_isik, px_x, px_y, ornek, gen)
    finally:
        _ks_toon_geri(slotlar)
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


def ks_toon_ciz_birlestir(yol, y_renk, y_isik, px_x, px_y, sinir=None, gen=None):
    """ks_toon_ciz'in ikinci yarisi (iki yontemde ayni): esikler, tabanin isik cizimi, kademe birlesimi (yama: tabanin cevresinde)."""
    import numpy as np
    renk, isik = _oku(y_renk), _oku(y_isik)
    if 'esik' not in KS_TOON_DURUM:
        KS_TOON_DURUM['esik'] = _ks_toon_esik_bul(isik, np)
        if sinir is not None:
            log("UYARI toon: esikler tam kareden degil bir kirpintidan bulundu (once tam uretim calismali):", KS_TOON_DURUM['esik'])
        else:
            try:
                with open(_ks_toon_esik_yolu(), "w", encoding="utf-8", newline="\n") as fh:
                    json.dump({"esik": [round(x, 5) for x in KS_TOON_DURUM['esik']]}, fh)
                    fh.write("\n")
            except Exception as e:
                log("toon: esikler yazilamadi:", e)
        log("toon esikleri (kademe sinirlari, koyudan aciga):", KS_TOON_DURUM['esik'])
    if gen is None:
        ks_toon_taban_isik_kaydet(y_isik, isik)       # yamalar bunun cevresinde birlesir (ks_toon_cevreli)
        cik = None
    else:
        # LEKE: yama tabanin ham isik ciziminin icinde, tabanla ayni hesapla (genis suzgecin kenar etkisi yamaya dikis birakmasin)
        cik = ks_toon_cevreli(lambda r_, i_: ks_toon_birlestir(r_, i_, px_x, np), renk, isik, gen, sinir, px_x, px_y)
    if cik is None:
        cik = ks_toon_birlestir(renk, isik, px_x, np)
        if gen is not None:
            # satirlar alttan yukari (Blender): genis cizimin alt satiri resmin gen[3] satiri (bkz. _kirp)
            sol, ust = sinir[0] - gen[0], sinir[1] - gen[1]
            w, h = sinir[2] - sinir[0], sinir[3] - sinir[1]
            gh = cik.shape[0]
            cik = cik[max(0, gh - ust - h):max(0, gh - ust), sol:sol + w]
    _yaz(cik, yol)
    log("yazildi (toon)", yol, "%dx%d" % (cik.shape[1], cik.shape[0]))


def ks_toon_hazirla(yukle=False):
    """Sahne ve isiklar kurulduktan sonra, cizimden once: isiklar sertlesir ve dolgu azalir, malzemelerin toon karsiliklari
    kurulur, saydam nesneler gizlenir. yukle: yalniz-etkilesim kipi: esikler tam uretimin yazdigi dosyadan okunur (yamalar
    tabanla ayni kademelere otursun)."""
    kd, kk, kb = float(AYAR['toon_dolgu']), float(AYAR['toon_kapi']), float(AYAR['toon_isik_boy'])
    for lo in ISIKLAR:
        try:
            ld = lo.data
            if lo.name.startswith("Ks_dolgu"):
                ld.energy = ld.energy * kd
            elif lo.name.startswith("Ks_kapi"):
                ld.energy = ld.energy * kk
            if ld.type == 'SUN':
                ld.angle = min(ld.angle, math.radians(0.6))
            elif ld.type in ('POINT', 'SPOT'):
                ld.shadow_soft_size = ld.shadow_soft_size * kb
        except Exception as e:
            log("toon: isik ayarlanamadi:", lo.name, e)
    # sirket rengine boyanan parcalarin malzemeleri: notr gri KALIR (lavantaya kaydirilmaz; arayuz sirket rengiyle carpar)
    boyanan = set()
    for o in list(ANA) + list(IKINCIL):
        try:
            for m in o.data.materials:
                if m is not None:
                    boyanan.add(m.name)
        except Exception:
            pass
    KS_TOON_DURUM['boyanir'] = boyanan
    n = 0
    for me, mats in _ks_toon_slotlar():
        for m in mats:
            if m is not None:
                ks_toon_cift(m)
                n += 1
    sy, gizli = KS_TOON_DURUM.get('saydam'), []
    if sy is not None:
        for o in SC.objects:
            me = getattr(o, 'data', None)
            if me is None or not hasattr(me, 'materials') or len(me.materials) == 0:
                continue
            if all(m is not None and ks_toon_cift(m)[0] is sy for m in me.materials):
                gizli.append(o)
    KS_TOON_DURUM['gizli'] = gizli
    ks_toon_gizle()
    log("toon malzemeleri: %d yuva, %d malzeme, %d isik yayan, %d saydam nesne gizlendi"
        % (n, len(KS_TOON_DURUM.get('cift', {})), len(KS_TOON_DURUM.get('isikli', [])), len(gizli)))
    if yukle and not AYAR.get('toon_esik'):
        try:
            with open(_ks_toon_esik_yolu(), "r", encoding="utf-8") as fh:
                e = json.load(fh)["esik"]
            KS_TOON_DURUM['esik'] = tuple(float(x) for x in e)
            log("toon esikleri (diskten):", KS_TOON_DURUM['esik'])
        except Exception as e:
            log("UYARI toon: %s okunamadi; esikler ilk yamadan bulunacak (tabanla tutmayabilir)" % _ks_toon_esik_yolu(), e)
    log("toon stili: toz ve alan derinligi kapali, dolgu x%.2f, kapi x%.2f, isik boyu x%.2f" % (kd, kk, kb))


def ks_toon_kareleri_ciz(alanlar, px_x, px_y, ornek):
    """etkilesim_kareleri_ciz'in toon hali: her etkilesimin kare 0'i (taban durus) ve 1..n (ve varsa 'sonuk' kareleri) yama
    dikdortgeninde, tabanla AYNI kosulda (ayni ornek, ayni esikler) toon cizilir -> OUT_DIR/kare_<kod>_<i>.png. Sonunda her sey
    taban durusa doner."""
    for d in alanlar:
        kod = d['kod']
        sonuk = d.get('sonuk') or {}
        ek = set(sonuk.get('kareler', ())) | set([sonuk['taban']] if sonuk else [])
        try:
            for i in sorted(set(range(0, d['kare'] + 1)) | ek):
                poz(kod, i)
                ks_toon_ciz(kare_yolu(kod, i), px_x, px_y, ornek, d['yama'])
            log("ok etkilesim kareleri (toon)", kod, d['yama'])
        except Exception:
            d['hata'] = True
            log("HATA etkilesim", kod, "\n" + traceback.format_exc())
        finally:
            try:
                poz(kod, 0)
            except Exception:
                pass


def ks_toon_yamalari_yaz(alanlar, sahne, ana, iki, px_x, px_y):
    """etkilesim_yamalari_yaz'in toon hali (ayni dosyalar: e_<kod>_<k>.png ve varsa _ana / _ikincil). Fark yontemi yok:
    yama = taban x (1 - w) + kare x w; w karenin kare 0'dan (ayni kosulda cizilmis taban durus) farkli oldugu pikseller
    (degisen_agirlik): degismeyenler tabanla birebir, degisenler dogrudan karenin kademeli cizimi. 'sonuk' kareleri (kupa, lamba
    sonukken): zemin lamba yamasi (diskten), karsilastirma lambasiz taban karesi. Maskeler orijinaldeki gibi. -> toplam bayt"""
    import numpy as np
    toplam = 0
    h_tam = sahne.shape[0]
    for d in alanlar:
        if d.get('hata'):
            continue
        kod = d['kod']
        try:
            taban_ana = _kirp(sahne, d['yama'], h_tam)
            k0_ana = _oku(kare_yolu(kod, 0))
            sonuk = d.get('sonuk') or {}
            taban_sonuk = sonuk_tabani(d) if sonuk else None
            for i in range(1, d['kare'] + 1):
                hedef = os.path.join(CIKTI, "e_%s_%d.png" % (kod, i))
                taban, k0 = taban_ana, k0_ana
                if i in sonuk.get('kareler', ()):
                    if taban_sonuk is None:
                        for eski in (hedef, hedef + ".meta"):
                            if os.path.exists(eski):
                                os.remove(eski)
                        continue
                    taban, k0 = taban_sonuk, _oku(kare_yolu(kod, sonuk['taban']))
                ki = _oku(kare_yolu(kod, i))
                hh, ww = min(taban.shape[0], k0.shape[0], ki.shape[0]), min(taban.shape[1], k0.shape[1], ki.shape[1])
                w = degisen_agirlik(ki[:hh, :ww, :3], k0[:hh, :ww, :3])[:, :, None]
                renk = np.clip(taban[:hh, :ww, :3] * (1.0 - w) + ki[:hh, :ww, :3] * w, 0.0, 1.0)
                toplam += yama_yaz(renk, hedef)
                if d.get('boyasiz'):
                    continue
                if d['tur'] == 'dizi' or d['kare'] > 1:
                    poz(kod, i)
                    ks_toon_gizle()
                    my = kare_yolu(kod, i, "_maske")
                    maske_ciz(my, px_x, px_y, d['yama'])
                    m_ana, m_iki = maske_oku(my)
                else:
                    m_ana, m_iki = _kirp(ana, d['yama'], h_tam), _kirp(iki, d['yama'], h_tam)
                for kat, alfa in (("ana", m_ana), ("ikincil", m_iki)):
                    n = yama_katman_yaz(renk, alfa, os.path.join(CIKTI, "e_%s_%d_%s.png" % (kod, i, kat)), KAZANC.get("katman_%s.png" % kat, 1.0))
                    toplam += n
                    if n:
                        d[kat] = True
            log("ok etkilesim yamalari (toon)", kod)
        except Exception:
            d['hata'] = True
            log("HATA etkilesim yamasi", kod, "\n" + traceback.format_exc())
        finally:
            try:
                poz(kod, 0)
            except Exception:
                pass
    return toplam

# ------------------------------------------------------------------ mont katmani (u250)
# Arayuz montu sallarken (UiKurulumMont.cs) eskiden sahne resmini egiyordu: arkasindaki duvar, supurgelik ve zemin de montla
# bukuluyordu. Simdi Kayitlar anahtarlarindaki gibi (kayitlar_sahne.py > ky_anahtar_katmanlari_yaz) mont AYRI katmandir; hepsi
# montun cevresindeki ayni dikdortgende (mk_alan; yerlesim.json > montKatman > x0..y1):
#   mont_arka.png         montSUZ sahne (mont gizli: ne kendisi ne golgesi; kask ve gerisi var). Alfa yalniz montun ve golgesinin
#                         degistirdigi yerde (sahne.png'den farki; montun cevresiyle sinirli): bisiklet, zil yamasi vb. ortulmez.
#   mont_golge.png        montun duvara dusen golgesi (siyah, alfa = karartma; klasik: 'golge' cizimi / montsuz cizim, kask gizli).
#                         Toon: kademeli golge lekeleri yerine montun maskesinden kucuk yumusak golge (ky_anahtar_toon_golge gibi).
#   mont_katman.png       montun kendisi (askisi dahil; kask gizliyken: kaskin arkasinda kalan parcasi da tam), alfa = kaplama.
#   mont_katman_ana.png / mont_katman_ikincil.png   boyanan parcalarin gri isigi (katman_*.png ile ayni kazanc), alfa = maske.
#   mont_kask.png         kask (sahne.png'den; alfa = kaskin kaplamasi, montun onunde oldugu yerde 0): montun USTUNE cizilir.
#   mont_kask_ana.png / mont_kask_ikincil.png   (u358: kaskin kabugu sirket ana rengi) kaskin boyanan parcalari: sahne x katman
#                         kazanci, alfa = mont_kask alfasi x boyanan payi. Arayuz mont_kask'in ustunde sirket rengiyle boyar.
#   mont_arka_ana.png / mont_arka_ikincil.png   mont_arka'da gorunen boyanan (montun disindaki: kask) parcalar: montsuz cizim x
#                         kazanc, alfa = arka alfasi x montsuz maskedeki boyanan payi (mont sallanirken arkasindan acilan kask
#                         kabugu gri kalmasin). Bos cikanlar yazilmaz, eskileri silinir; yerlesim.json > montKatman > kask_ana..
# Arayuz: arka sabit; golge (biraz gecikerek), mont ve boyanan katmanlari kanca (kx, ky) cevresinde doner / egilir; kask en ustte.
# Dosyalar ya da montKatman yoksa arayuz eski yontemle (sahneyi egerek) sallar.
MK_PAY = dict(sol=46, sag=46, ust=6, alt=26)              # px (1920 genislikte): montun dikdortgenine pay (golgesi dahil)
MK_TOON_GOLGE = dict(dx=5, dy=4, r=3, guc=0.34, renk=(0.13, 0.11, 0.27))   # toon golgesi: saga-asagi kayik, yumusak, lacivert-mor


def mk_alan(px_x, px_y):
    """Montun (askisi dahil, taban durus) resimdeki dikdortgeni + MK_PAY: piksel (x0, y0, x1, y1; sol ustten) ya da None."""
    obs = GRUP.get('mont') or []
    if not obs:
        return None
    poz('mont', 0)
    b = resim_kutusu(obs)
    if b is None:
        return None
    s = px_x / 1920.0
    x0, y0 = int(math.floor(b[0] * px_x - MK_PAY['sol'] * s)), int(math.floor(b[1] * px_y - MK_PAY['ust'] * s))
    x1, y1 = int(math.ceil(b[2] * px_x + MK_PAY['sag'] * s)), int(math.ceil(b[3] * px_y + MK_PAY['alt'] * s))
    return (max(0, x0), max(0, y0), min(px_x, x1), min(px_y, y1))


def mk_gizle(obs, gizli):
    for o in obs:
        try:
            o.hide_render = bool(gizli)
        except Exception:
            pass


def mk_kamera(obs, gorunur):
    """Nesneler kameraya gorunmez (golge dusurmeye devam eder). Blender'da yoksa False."""
    try:
        for o in obs:
            o.visible_camera = bool(gorunur)
        return True
    except Exception as e:
        log("visible_camera yok:", e)
        return False


def mk_opak_ayar():
    """Opak cizim ayarlari (ana()'nin bastaki ayarlari): maske asamasindan sonra geri donmek icin."""
    r = SC.render
    r.film_transparent = False
    r.image_settings.color_mode = 'RGB'
    for ad, deger in (("use_denoising", True), ("max_bounces", 6), ("use_adaptive_sampling", True)):
        try:
            setattr(SC.cycles, ad, deger)
        except Exception:
            pass


def mk_maske_ayar():
    """Maske cizim ayarlari (ana()'nin 2. asamasiyla ayni): saydam zemin, isik sekmesi yok, gurultu giderme kapali."""
    r = SC.render
    r.film_transparent = True
    r.image_settings.color_mode = 'RGBA'
    for ad, deger in (("use_denoising", False), ("max_bounces", 0), ("use_adaptive_sampling", False)):
        try:
            setattr(SC.cycles, ad, deger)
        except Exception:
            pass


def mk_maske_ciz(yol, px_x, px_y, sinir, gruplar):
    """maske_ciz'in genel hali: gruplar = [(nesneler, 'k' | 'y' | 'm')] saf kirmizi / yesil / mavi isik yayar, gerisi holdout
    (onlerini kapatan nesneler maskeyi keser; gizli nesneler gizli kalir). -> (h, w, 4) dizi (satirlar alttan yukari)."""
    if 'k' not in MASKE_MAT:
        MASKE_MAT['k'] = _emisyon_mat("Ks_maske_ana", (1.0, 0.0, 0.0))
        MASKE_MAT['y'] = _emisyon_mat("Ks_maske_ikincil", (0.0, 1.0, 0.0))
    if 'm' not in MASKE_MAT:
        MASKE_MAT['m'] = _emisyon_mat("Ks_maske_mavi", (0.0, 0.0, 1.0))
    eski = []
    adlar = set()
    for grup, renk in gruplar:
        mat = MASKE_MAT[renk]
        for o in grup:
            me = getattr(o, 'data', None)
            if me is None or not hasattr(me, 'materials') or o.name in adlar:
                continue
            adlar.add(o.name)
            onceki = [me.materials[i] for i in range(len(me.materials))]
            eklendi = len(onceki) == 0
            if eklendi:
                me.materials.append(mat)
            eski.append((me, onceki, eklendi))
            for i in range(len(me.materials)):
                me.materials[i] = mat
    for h in HACIM:
        h.hide_render = True
    for o in SC.objects:
        if o.type in ('MESH', 'FONT', 'CURVE'):
            o.is_holdout = o.name not in adlar
    vs = SC.view_settings
    onceki_g = (vs.view_transform, vs.look, vs.exposure)
    try:
        try:
            vs.view_transform = 'Standard'
            vs.look = 'None'
        except Exception:
            pass
        vs.exposure = 0.0
        ciz(yol, px_x, px_y, int(AYAR['ornek_maske']), sinir)
        return _oku(yol)
    finally:
        try:
            vs.view_transform = onceki_g[0]
            vs.look = onceki_g[1]
        except Exception:
            pass
        vs.exposure = onceki_g[2]
        for h in HACIM:
            h.hide_render = False
        for o in SC.objects:
            if o.type in ('MESH', 'FONT', 'CURVE'):
                o.is_holdout = False
        for me, mats, eklendi in reversed(eski):
            if eklendi:
                try:
                    me.materials.pop()
                except Exception:
                    pass
                continue
            for i, mt in enumerate(mats):
                me.materials[i] = mt


def mk_ciz(ad, px_x, px_y, ornek, sinir):
    """Dikdortgenin opak cizimi (klasik: toz acik, tam ornek: sahne.png ile ayni kosul; toon: tabanin cevresinde kademeli). -> dizi"""
    yol = os.path.join(OUT_DIR, ad)
    if KS_TOON:
        ks_toon_ciz(yol, px_x, px_y, ornek, sinir)
    else:
        for h in HACIM:
            h.hide_render = False
        ciz(yol, px_x, px_y, ornek, sinir)
    return _oku(yol)


def mk_kazanc(kod, sahne, px_x, px_y):
    """Boyanan katmanin parlaklik carpani: bu calismada katman_yaz hesapladiysa o; yoksa diskteki katman_<kod>.png'nin sahne.png'ye
    oranindan (yalniz-mont kipi: katmanlar cizilmez). Bulunamazsa 1."""
    import numpy as np
    k = KAZANC.get("katman_%s.png" % kod)
    if k is not None:
        return float(k)
    try:
        with open(os.path.join(CIKTI, "yerlesim.json"), "r", encoding="utf-8") as fh:
            yer = json.load(fh)
        kayit = next(x for x in (yer.get("katmanlar") or []) if x.get("kod") == kod)
        kat = _oku(os.path.join(CIKTI, "katman_%s.png" % kod))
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
        KAZANC["katman_%s.png" % kod] = oran
        log("kazanc (diskten)", kod, "%.3f" % oran)
        return oran
    except Exception as e:
        log("UYARI: katman_%s kazanci bulunamadi (1 alindi):" % kod, e)
        return 1.0


def mk_uret(px_x, px_y, ornek, sahne):
    """Mont katmani dosyalarini yazar (bkz. bolum basi). sahne: tam sahne dizisi (satirlar alttan yukari; sahne.png). Opak cizim
    ayarlarindan baslar, maske ayarlariyla biter. -> yerlesim kaydi (dict) ya da None (hata: eski dosyalar dokunulmadan kalir)."""
    import numpy as np
    R = mk_alan(px_x, px_y)
    mont = list(GRUP.get('mont') or [])
    if R is None or not mont or R[2] - R[0] < 16 or R[3] - R[1] < 16:
        log("UYARI mont katmani: montun yeri bulunamadi (yazilmadi)")
        return None
    kask = list(MK_KASK)
    t0 = time.time()
    log("mont katmani: dikdortgen", R, "kask nesnesi", len(kask))
    kamera_var = True
    mk_opak_ayar()
    try:
        mk_gizle(mont, True)
        yok = mk_ciz("mont_yok.png", px_x, px_y, ornek, R)              # montsuz (kask var): arka
        mk_gizle(kask, True)
        yok_h = None if KS_TOON else mk_ciz("mont_yok_h.png", px_x, px_y, ornek, R)
        mk_gizle(mont, False)
        var_h = mk_ciz("mont_var_h.png", px_x, px_y, ornek, R)          # mont var, kask yok: montun renkleri
        golge_h = None
        if not KS_TOON:
            kamera_var = mk_kamera(mont, False)
            golge_h = mk_ciz("mont_golge_h.png", px_x, px_y, ornek, R) if kamera_var else yok_h
        mk_kamera(mont, True)
        # maskeler (kask gizli: montun tam kaplamasi; sonra kask gorunur: kaskin kaplamasi, mont onunde oldugu yerde keser)
        mk_maske_ayar()
        if KS_TOON:
            ks_toon_gizle()
        ana_ad = set(o.name for o in ANA)
        iki_ad = set(o.name for o in IKINCIL)
        mm = mk_maske_ciz(os.path.join(OUT_DIR, "mont_maske.png"), px_x, px_y, R,
                          [([o for o in mont if o.name in ana_ad], 'k'), ([o for o in mont if o.name in iki_ad], 'y'),
                           ([o for o in mont if o.name not in ana_ad and o.name not in iki_ad], 'm')])
        mk_gizle(kask, False)
        # u358: kaskin kabugu ANA: maskede boyanan pay da ayrilir (kirmizi / yesil / mavi; alfa yine kaskin gorunen kaplamasi)
        km = mk_maske_ciz(os.path.join(OUT_DIR, "mont_kask_maske.png"), px_x, px_y, R,
                          [([o for o in kask if o.name in ana_ad], 'k'), ([o for o in kask if o.name in iki_ad], 'y'),
                           ([o for o in kask if o.name not in ana_ad and o.name not in iki_ad], 'm')]) if kask else None
        # montsuz cizimdeki (mont_arka) boyanan nesneler (montun disindakiler: kask kabugu); mont gizli
        mont_ad = set(o.name for o in mont)
        dis_ana = [o for o in ANA if o.name not in mont_ad]
        dis_iki = [o for o in IKINCIL if o.name not in mont_ad]
        kt = None
        if dis_ana or dis_iki:
            mk_gizle(mont, True)
            kt = mk_maske_ciz(os.path.join(OUT_DIR, "mont_arka_maske.png"), px_x, px_y, R, [(dis_ana, 'k'), (dis_iki, 'y')])
            mk_gizle(mont, False)
    except Exception:
        log("HATA mont katmani (cizim)\n" + traceback.format_exc())
        return None
    finally:
        mk_gizle(mont, False)
        mk_gizle(kask, False)
        mk_kamera(mont, True)

    try:
        h_tam = sahne.shape[0]
        S = _kirp(sahne, R, h_tam)[:, :, :3]
        hh = min(S.shape[0], yok.shape[0], var_h.shape[0], mm.shape[0])
        ww = min(S.shape[1], yok.shape[1], var_h.shape[1], mm.shape[1])
        S, B, W = S[:hh, :ww], yok[:hh, :ww, :3], var_h[:hh, :ww, :3]
        top = mm[:hh, :ww]
        rgb = top[:, :, 0] + top[:, :, 1] + top[:, :, 2]
        m = np.clip(top[:, :, 3], 0.0, 1.0)
        m_ana = np.where(rgb > 1e-4, m * top[:, :, 0] / np.maximum(rgb, 1e-4), 0.0)
        m_iki = np.where(rgb > 1e-4, m * top[:, :, 1] / np.maximum(rgb, 1e-4), 0.0)
        s = px_x / 1920.0
        # montun cevresi (golge burada): kaplamanin ~30 px genisletilmisi, yumusak
        yakin = np.clip(_bulanik((m > 0.3).astype(np.float32), max(2, int(round(30 * s)))) * 10.0, 0.0, 1.0)
        # kenarda 4 px yumusak gecis (dikdortgenin kenari dikis birakmasin)
        ys = np.minimum(np.arange(hh), np.arange(hh)[::-1]).astype(np.float32)[:, None]
        xs = np.minimum(np.arange(ww), np.arange(ww)[::-1]).astype(np.float32)[None, :]
        kenar = np.clip((np.minimum(ys, xs) + 0.5) / max(1.0, 4.0 * s), 0.0, 1.0)

        # golge: karartma orani (klasik) ya da maskeden yumusak golge (toon)
        if KS_TOON:
            g = MK_TOON_GOLGE
            dx, dy, r = int(round(g['dx'] * s)), int(round(g['dy'] * s)), max(1, int(round(g['r'] * s)))
            k = np.roll(np.roll(m, -dy, axis=0), dx, axis=1)           # satirlar alttan yukari: asagi = -dy
            if dy > 0:
                k[-dy:, :] = 0.0
            if dx > 0:
                k[:, :dx] = 0.0
            golge_a = np.clip(_bulanik(k, r) * float(g['guc']), 0.0, 1.0)
            golge_rgb = np.array(g['renk'], dtype=np.float32)
            arka_zemin = B                                             # montun kenarindaki karisim icin zemin
        else:
            Bh, Sh = yok_h[:hh, :ww, :3], golge_h[:hh, :ww, :3]
            d = np.clip(Sh.max(axis=2) / np.maximum(Bh.max(axis=2), 1e-3), 0.0, 1.0)
            d = _bulanik(d.astype(np.float32), 1)
            golge_a = np.clip((1.0 - d - 0.03) / 0.97, 0.0, 1.0) * yakin
            golge_rgb = np.zeros(3, dtype=np.float32)
            arka_zemin = Sh
        golge_a = golge_a * kenar

        # arka: montun ve golgesinin degistirdigi yer (sahne.png'den farki), montun cevresiyle sinirli
        fark = degisen_agirlik(S, B, esik=0.05)
        arka_a = np.clip(np.maximum(fark * yakin, np.clip(m * 4.0, 0.0, 1.0)), 0.0, 1.0)
        arka_a = _bulanik(arka_a.astype(np.float32), max(1, int(round(2 * s)))) * kenar

        # montun rengi: kenardaki karisimdan zemin cikarilir (W = m * mont + (1 - m) * zemin)
        renk = np.clip((W - (1.0 - m)[:, :, None] * arka_zemin) / np.maximum(m, 1e-3)[:, :, None], 0.0, 1.0)
        renk = np.where((m > 0.004)[:, :, None], renk, 0.0)

        def yaz4(rgb_, a_, ad):
            cik = np.zeros((hh, ww, 4), dtype=np.float32)
            cik[:, :, :3] = rgb_
            cik[:, :, 3] = np.clip(a_, 0.0, 1.0)
            hedef = os.path.join(CIKTI, ad)
            _yaz(cik, hedef)
            log("yazildi", hedef, "%dx%d kaplama %.0f%%" % (ww, hh, 100.0 * float((a_ > 0.5).mean())))
            return True

        yaz4(B, arka_a, "mont_arka.png")
        yaz4(np.broadcast_to(golge_rgb, (hh, ww, 3)), golge_a, "mont_golge.png")
        yaz4(renk, m, "mont_katman.png")
        kayit = {"x0": round(R[0] / float(px_x), 5), "y0": round(R[1] / float(px_y), 5),
                 "x1": round((R[0] + ww) / float(px_x), 5), "y1": round((R[1] + hh) / float(px_y), 5)}
        ku, kv = resimde(*MONT_KANCA)
        kayit["kx"], kayit["ky"] = round(ku, 5), round(kv, 5)
        for kod, a_ in (("ana", m_ana), ("ikincil", m_iki)):
            hedef_ad = "mont_katman_%s.png" % kod
            if float(a_.max()) < 0.02:
                for eski in (os.path.join(CIKTI, hedef_ad), os.path.join(CIKTI, hedef_ad) + ".meta"):
                    if os.path.exists(eski):
                        os.remove(eski)
                kayit[kod] = False
                continue
            kayit[kod] = yaz4(renk * mk_kazanc(kod, sahne, px_x, px_y), a_, hedef_ad)
        kayit["kask"] = False

        def boya_payi(dizi, kanal):
            """Maske cizimi -> boyanan pay (0-1): kanal (0 ana, 1 ikincil) / (k + y + m); alfa ayrica carpilir."""
            t = dizi[:hh, :ww]
            top_ = t[:, :, 0] + t[:, :, 1] + t[:, :, 2]
            return np.where(top_ > 1e-4, t[:, :, kanal] / np.maximum(top_, 1e-4), 0.0)

        def boyali_yaz(rgb_, a_, ad, kod):
            """Boyanan katman (kazancla) ya da bos ise eski dosyanin silinmesi. -> yazildi mi"""
            if a_ is None or float(a_.max()) < 0.02:
                for eski in (os.path.join(CIKTI, ad), os.path.join(CIKTI, ad) + ".meta"):
                    if os.path.exists(eski):
                        os.remove(eski)
                return False
            return yaz4(rgb_ * mk_kazanc(kod, sahne, px_x, px_y), a_, ad)
        ka = None
        if km is not None:
            ka = np.clip(km[:hh, :ww, 3], 0.0, 1.0)
            if float(ka.max()) > 0.02:
                kayit["kask"] = yaz4(S, ka, "mont_kask.png")
        for kod, kanal in (("ana", 0), ("ikincil", 1)):
            kayit["kask_" + kod] = boyali_yaz(S, ka * boya_payi(km, kanal) if kayit["kask"] else None, "mont_kask_%s.png" % kod, kod)
            a_ = None
            if kt is not None:
                a_ = arka_a * np.clip(kt[:hh, :ww, 3], 0.0, 1.0) * boya_payi(kt, kanal)
            kayit["arka_" + kod] = boyali_yaz(B, a_, "mont_arka_%s.png" % kod, kod)
        kayit["golge"] = True
        log("ok mont katmani %.0f sn" % (time.time() - t0))
        return kayit
    except Exception:
        log("HATA mont katmani (birlestirme)\n" + traceback.format_exc())
        return None


def mk_yerlesime_yaz(kayit):
    """Diskteki yerlesim.json'a "montKatman" kaydini yazar (gerisine dokunmaz). -> yazildi mi"""
    yol = os.path.join(CIKTI, "yerlesim.json")
    try:
        with open(yol, "r", encoding="utf-8") as fh:
            veri = json.load(fh)
    except Exception:
        log("HATA: %s okunamadi; montKatman yazilmadi" % yol)
        return False
    if kayit is None:
        return False
    veri["montKatman"] = kayit
    with open(yol, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(veri, fh, indent=2)
        fh.write("\n")
    log("yerlesim guncellendi: montKatman", kayit)
    return True


# ------------------------------------------------------------------ ana
def ana():
    global SC, ROOT, TH
    ks_toon_baslat()            # KURYE_KURULUM_STIL=toon: ayri klasorler + toon ayarlari (degilse hicbir sey degismez)
    os.makedirs(OUT_DIR, exist_ok=True)
    ayar_oku()
    if KS_TOON:
        AYAR['toz'] = 0.0       # toon: toz hacmi / isik huzmesi yok (duz renkli cizimde hacim kullanilmaz)
    os.makedirs(CIKTI, exist_ok=True)
    secim = set(s.strip() for s in os.environ.get("KURYE_HUD_SADECE", "").split(",") if s.strip())
    # KURYE_KURULUM_SADECE=yerlesim: render yok; yalniz aski ve canta kurulur, yerlesim.json'un armalar / yazilar dizileri yazilir
    sadece_k = set(s.strip() for s in os.environ.get("KURYE_KURULUM_SADECE", "").split(",") if s.strip())
    yalniz_yerlesim = "yerlesim" in sadece_k
    # KURYE_KURULUM_SADECE=mont (u250): sahne kurulur, yalniz montun katman dosyalari cizilir (bkz. "mont katmani" bolumu)
    yalniz_mont = "mont" in sadece_k and not yalniz_yerlesim
    # KURYE_KURULUM_ETKILESIM=canta,kupa: sahne.png ve katmanlar YENIDEN CIZILMEZ (diskten okunur); yalniz sayilan etkilesimlerin
    # kareleri cizilir, yamalari yazilir ve yerlesim.json'daki kayitlari yenilenir (bkz. dosya basi "YALNIZ ETKILESIM")
    yalniz_etk = [k.strip() for k in os.environ.get("KURYE_KURULUM_ETKILESIM", "").split(",") if k.strip()]
    px_x, px_y, ornek = int(AYAR['genislik']), int(AYAR['yukseklik']), int(AYAR['ornek'])
    if "hizli" in secim:
        px_x, px_y, ornek = px_x // 2, px_y // 2, max(16, ornek // 6)
    TH = TW * float(px_y) / float(px_x)
    log("blender", bpy.app.version_string, "ayar", AYAR, "secim", sorted(secim), "boy", px_x, px_y, "ornek", ornek,
        "YALNIZ YERLESIM (render yok)" if yalniz_yerlesim else "", "STIL: TOON -> " + CIKTI if KS_TOON else "")
    win = bpy.context.window
    prev = win.scene if win else None
    SC = bpy.data.scenes.new("KurulumSahne_tmp")
    if win:
        win.scene = SC
    world = bpy.data.worlds.new("KurulumSahne_World")
    try:
        try:
            world.use_nodes = True
        except Exception:
            pass
        SC.world = world
        bg = world.node_tree.nodes.get("Background")
        if bg:
            bg.inputs[0].default_value = (0.55, 0.72, 1.0, 1)
            bg.inputs[1].default_value = AYAR['gok']
            if KS_TOON:
                KS_TOON_DURUM['bg'] = bg      # renk ciziminde gok kendi renginde gorunsun (ks_toon_ciz)
        cd = bpy.data.cameras.new("KurulumSahne_Cam")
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
            cd.dof.focus_distance = AYAR['odak']
            cd.dof.aperture_fstop = AYAR['fstop']
        except Exception as e:
            log("alan derinligi yok:", e)
        if KS_TOON:
            try:
                cd.dof.use_dof = False      # toon: her sey keskin ve duz (bulanik kenar ara ton uretir)
            except Exception:
                pass
        _MADE['cameras'].append(cd)
        cam = bpy.data.objects.new("KurulumSahne_Cam", cd)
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
        for lk in ('None',):
            try:
                SC.view_settings.look = lk
                break
            except Exception:
                pass
        SC.view_settings.exposure = AYAR['pozlama']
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
            r.use_persistent_data = True      # art arda cizimlerde sahne verisi (BVH, dokular) bellekte kalir: her yama icin yeniden kurulmaz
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
        log("sahne hazir, gorunum", SC.view_settings.view_transform, SC.view_settings.look, "aygit", SC.cycles.device)

        t1 = time.time()
        ROOT = None
        for ad, fn in (("oda", oda_ciz), ("tabela", tabela_ciz), ("masa", masa_ciz), ("pano", pano_ciz), ("harita", harita_ciz),
                       ("aski", aski_ciz), ("canta", canta_ciz), ("bisiklet", bisiklet_ciz), ("raf", raf_ciz), ("ampul", ampul_ciz)):
            if yalniz_yerlesim and ad not in ("aski", "canta"):
                continue
            try:
                fn()
            except Exception:
                kok_kapat()
                log("HATA", ad, "(atlandi)\n" + traceback.format_exc())
        if yalniz_yerlesim:
            baski_guncelle(os.path.join(CIKTI, "yerlesim.json"), lambda kod: os.path.join(CIKTI, "katman_%s.png" % kod),
                           YERLESIM_ACIKLAMA, YERLESIM_SURUM)
            log("ok yalniz yerlesim %.1fs" % (time.time() - t1))
            return
        isiklar_kur()
        if KS_TOON:
            ks_toon_hazirla(yukle=bool(yalniz_etk) or yalniz_mont)      # isiklar sertlesir, toon malzemeleri; yalniz kiplerde esikler diskten
        log("kuruldu: %d nesne (ana %d, ikincil %d) %.1fs" % (len(OBJS), len(ANA), len(IKINCIL), time.time() - t1))
        if yalniz_mont:
            # diskteki sahne.png ve yerlesim.json bu boyda olmali (tam uretim en az bir kez calismis)
            sahne_yol = os.path.join(CIKTI, "sahne.png")
            try:
                with open(os.path.join(CIKTI, "yerlesim.json"), "r", encoding="utf-8") as fh:
                    eski_yer = json.load(fh)
            except Exception:
                eski_yer = None
            if eski_yer is None or not os.path.exists(sahne_yol) or int(eski_yer.get("genislik") or 0) != px_x or int(eski_yer.get("yukseklik") or 0) != px_y:
                log("HATA: yalniz-mont icin diskte %d x %d sahne.png ve yerlesim.json olmali; once tam uretim calismali" % (px_x, px_y))
                return
            log("YALNIZ MONT KATMANI (sahne.png, katmanlar ve etkilesim kareleri diskten / dokunulmaz)")
            mk_yerlesime_yaz(mk_uret(px_x, px_y, ornek, _oku(sahne_yol)))
            log("ok yalniz mont %.1fs" % (time.time() - t1))
            return

        # 1) sahne (opak; toz hacmi yalniz burada) ve etkilesim karelerinin opak yamalari (tozsuz, daha az ornek, yalniz degisen bolge)
        sahne_yol = os.path.join(CIKTI, "sahne.png")
        yerlesim_yol = os.path.join(CIKTI, "yerlesim.json")
        if yalniz_etk:
            # diskteki sahne bu boyda olmali; secilmeyen etkilesimlerin yama alanlari (kupa icin lamba) diskteki yerlesimden
            try:
                with open(yerlesim_yol, "r", encoding="utf-8") as fh:
                    eski_yer = json.load(fh)
            except Exception:
                eski_yer = None
            if eski_yer is None or not os.path.exists(sahne_yol) or int(eski_yer.get("genislik") or 0) != px_x or int(eski_yer.get("yukseklik") or 0) != px_y:
                log("HATA: yalniz-etkilesim icin diskte %d x %d sahne.png ve yerlesim.json olmali; once tam uretim calismali" % (px_x, px_y))
                return
            for e in (eski_yer.get("etkilesimler") or []):
                try:
                    YAMA_ALAN[e["kod"]] = (int(round(e["kx0"] * px_x)), int(round(e["ky0"] * px_y)), int(round(e["kx1"] * px_x)), int(round(e["ky1"] * px_y)))
                except Exception:
                    pass
            log("YALNIZ ETKILESIM:", yalniz_etk, "(sahne.png ve katmanlar diskten)")
        else:
            if KS_TOON:
                ks_toon_ciz(sahne_yol, px_x, px_y, ornek)      # iki cizim (renk + isik) -> kademeli birlesim; esikler buradan
            else:
                ciz(sahne_yol, px_x, px_y, ornek)
            mb = os.path.getsize(sahne_yol) / 1048576.0
            log("sahne.png %.1f MB, %.0f sn" % (mb, time.time() - t1) + ("  UYARI: 10 MB'tan buyuk, cfg.json'da boyu kucult" if mb > 10 else ""))
        t2 = time.time()
        if yalniz_etk:
            eski_alan = dict(YAMA_ALAN)
            alanlar = [a for a in etkilesim_alanlari(px_x, px_y) if a['kod'] in yalniz_etk]
            for k, v in eski_alan.items():                        # secilmeyenlerin alani diskteki yamayla ayni kalsin
                if k not in yalniz_etk:
                    YAMA_ALAN[k] = v
            r.image_settings.color_mode = 'RGB'
        else:
            alanlar = [] if "karesiz" in secim else etkilesim_alanlari(px_x, px_y)
        if KS_TOON:
            ks_toon_kareleri_ciz(alanlar, px_x, px_y, ornek)
        else:
            etkilesim_kareleri_ciz(alanlar, px_x, px_y, max(16, int(AYAR['ornek_kare']) * ornek // max(1, int(AYAR['ornek']))), ornek)
        log("etkilesim kareleri %.0f sn" % (time.time() - t2))

        # 2) maskeler (saydam; isik yok: sekme 0, gurultu giderme kapali; iki katman tek cizimde) ve katmanlar, yamalar
        t2 = time.time()
        r.film_transparent = True
        r.image_settings.color_mode = 'RGBA'
        try:
            SC.cycles.use_denoising = False
            SC.cycles.max_bounces = 0
            SC.cycles.use_adaptive_sampling = False
        except Exception:
            pass
        import numpy as np
        sahne = _oku(sahne_yol)
        maske_yol = os.path.join(OUT_DIR, "maske.png")
        if KS_TOON:
            ks_toon_gizle()             # saydam nesneler maskede de yok (toon ciziminde yoklardi)
        maske_ciz(maske_yol, px_x, px_y)
        m_ana, m_iki = maske_oku(maske_yol)
        katmanlar = []
        for kod, renk, alfa in (("ana", 0, m_ana), ("ikincil", 1, m_iki)):
            try:
                katmanlar.append((kod, renk, katman_yaz(sahne, alfa, os.path.join(CIKTI, "katman_%s.png" % kod), yaz=not yalniz_etk)))
            except Exception:
                log("HATA katman", kod, "\n" + traceback.format_exc())
        if KS_TOON:
            bayt = ks_toon_yamalari_yaz(alanlar, sahne, m_ana, m_iki, px_x, px_y)
        else:
            bayt = etkilesim_yamalari_yaz(alanlar, sahne, m_ana, m_iki, px_x, px_y)
        log("etkilesim yamalari toplam %.2f MB, maskeler ve yamalar %.0f sn" % (bayt / 1048576.0, time.time() - t2) + ("  UYARI: 6 MB'tan buyuk" if bayt > 6 * 1048576 else ""))
        if yalniz_etk:
            etkilesim_guncelle(yerlesim_yol, alanlar, px_x, px_y)
        else:
            yerlesim_yaz(px_x, px_y, katmanlar, alanlar, sahne)
        if not yalniz_etk:
            # u250: montun ayri katmani (arayuz montu duvardan ayri sallar); hata olursa sahnenin geri kalani etkilenmez
            t2 = time.time()
            try:
                mk_yerlesime_yaz(mk_uret(px_x, px_y, ornek, sahne))
            except Exception:
                log("HATA mont katmani\n" + traceback.format_exc())
            log("mont katmani %.0f sn" % (time.time() - t2))
        log("ok kurulum sahnesi %.1fs" % (time.time() - t1))
    finally:
        temizle()
        KS_TOON_DURUM.clear()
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
        log("KURULUM SAHNESI BITTI ->", CIKTI)


try:
    ana()
except Exception:
    log("FATAL\n" + traceback.format_exc())
    raise
