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
  ana     : mont govdesi ve kollari, canta govdesi, bisiklet kadrosu, tabela zemini
  ikincil : mont seritleri / yakasi / gogus armasi, canta armalari (on ve yan; harfi arayuz yazar), bisiklet catali ve
            camurluklari, tabela cizgisi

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
Arma ve marka adi (arayuz yazar; bkz. baski_yeri, baski_kayitlari): armalar = cantanin on / yan armasi ve montun gogus armasi
(IKINCIL baski; arayuz simgeyi / harfi yazar), yazilar = sirket adinin basildigi duz kumas bolgeleri (cantanin on cebi, montta
gogus armasinin alti, cantanin sag yani; ANA renk kumas, geometri eklenmez).
Etkilesim (bkz. "etkilesimler" bolumu): e_<kod>_<k>.png (+ _ana / _ikincil) yamalari ve yerlesim.json > etkilesimler.

Kalite surumu (kompozisyon, kamera, nesne yerleri ve katman sistemi ayni): kumaslar gercek geometriyle kivrimli (mont: dokum,
gerilme cizgileri, buzgulu etek, korukleri olan kollar, dikisler, fermuar disleri, cepler, dik yaka; canta: yumusak kumas kup,
sisik paneller, gri bant ve dokuma serit, kose fermuari, fermuarli on ve yan cep, dikisler, tutamaklar, askilar, toka, kuscuk), seritler ve armalar kumasin yuzeyini izler. Bisiklet: disli lastik, cift cidarli jant, capraz
teller, baklali zincir, disli aynakol, kaliper frenler ve kablolar, percinli sele, tup tasiyici. Tabela percinli sac levha; masa
tahtali ve cerceveli cekmeceli; pano notlari / harita kivrik ve basili; koliler bantli, etiketli, farkli boy ve tonda.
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

# Bisiklet: arka tekerin yere degdigi nokta, yonu (derece; 0 = duvara paralel, on saga; eksi = on taraf kameraya dogru),
# yatisi (eksi = sol yanina, duvara dogru) ve direksiyon acisi (eksi = on teker kameraya dogru kirik).
# Masanin solunda, arka duvara yasli (sol gidon ucu duvara degiyor): arka teker sol duvar kosesinde, on teker masanin sol on
# ayaginin ~5 cm solunda biter. Masaya dayali degil: masa her kullanildiginda bisikleti cekmek gerekmesin.
BIS_YER = (-3.24, -0.312, 0.0)
BIS_YON, BIS_YATIS, BIS_DIREKSIYON = -8.0, -12.0, -28.0

ANA, IKINCIL = [], []     # boyanabilir nesneler (katmanlar)
EKSTRA = []               # OBJS disinda olusturulanlar (bos nesne)
HACIM = []                # toz hacmi (maskelerde gizlenir)
MASKE_MAT = {}            # maske cizimindeki isik yayan malzemeler (ana kirmizi, ikincil yesil)
KAZANC = {}               # katman dosyasi -> parlaklik carpani (etkilesim yamalarinin katmanlari ayni carpani kullanir)
POZ = {}                  # etkilesim karelerinde oynatilan parcalar (kok / nesne / isik)
GRUP = {}                 # etkilesimli nesne gruplari: kod -> [nesne] (sicak nokta ve yama alani bunlardan hesaplanir)
ISIKLAR = []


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


def koli(cx, cy, z0, w, d, h, renk='#B48A58', rz=0.0, etiket=True, bant_renk='#C9B58C', kirmizi=False):
    """Karton koli (taban merkezi cx, cy, z0): govde, ust kapak birlesimi, ustten yanlara inen bant (uclari duzensiz), kargo
    etiketi (yazili), istege bagli kirmizi 'kirilir' baskisi; kapaklardan biri hafif kalkik."""
    ust = ROOT
    k = (kok_ac_alt if ust is not None else kok_ac)("Ks_koli", (cx, cy, z0), (0, 0, rz))
    kt = karton(renk)
    box((w, d, h), kt, (0, 0, h / 2), bevel=0.0035, seg=2)
    box((w * 0.5 - 0.004, d - 0.006, 0.0025), kt, (-w * 0.25, 0, h + 0.001), rot=(0, 0.012, 0), bevel=0.0008)       # kapaklar
    box((w * 0.5 - 0.004, d - 0.006, 0.0025), kt, (w * 0.25, 0, h + 0.0022), rot=(0, -0.03, 0), bevel=0.0008)
    box((0.003, d - 0.004, 0.001), duz('#4A3520', 0.9), (0, 0, h + 0.0006), bevel=0.0)                              # birlesim araligi
    bt = _mat(('bant', bant_renk), "Ks_bant", bant_renk, 0.28, None, kaplama=0.4)
    box((0.05, d + 0.003, 0.0012), bt, (0.0, 0, h + 0.0034), bevel=0.0)
    for sy in (-1, 1):
        u = 0.055 + 0.03 * gurultu3(cx * 7.0, cy * 5.0, sy * 3.0, 9)
        box((0.05, 0.0012, u), bt, (0.0, sy * (d / 2 + 0.0008), h - u / 2 + 0.002), bevel=0.0)
    if etiket:
        ew, eh = min(0.11, w * 0.42), min(0.075, h * 0.42)
        ag(lambda a, b_: ((a - 0.5) * ew, 0.0, (b_ - 0.5) * eh), 2, 2, yazili_kagit('#F6F3EC', '#2A2C33', 150.0, 'Z'), ad="Koli_etiket",
           loc=(-w / 2 + ew / 2 + 0.03, -d / 2 - 0.0012, h * 0.42), rot=(0, 0.03, 0))
        box((ew * 0.8, 0.0006, eh * 0.22), duz('#1A1B20', 0.6), (-w / 2 + ew / 2 + 0.03, -d / 2 - 0.0016, h * 0.42 - eh * 0.3), bevel=0.0)      # barkod zemini
    if kirmizi:
        box((0.07, 0.0006, 0.035), duz('#B3261E', 0.7), (w / 2 - 0.07, -d / 2 - 0.001, h * 0.68), bevel=0.0)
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
    koli(0.0, -0.23, 0.2245, 0.24, 0.20, 0.15, '#A87E50', -0.22)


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
    em, kr = emaye('#2B3B36'), metal('#B8B2A2', 0.3, 0.5)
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
                rk_ciz(ad, loc, rz)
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


# Dizustu kapagi: acik (sahne.png) ve kapali aci (derece; X ekseni cevresinde, + one dogru kapanir). Kareler arasi yumusak.
KAPAK_ACIK, KAPAK_KAPALI = -16.0, 90.0
DIZUSTU_KARE = 7          # kapanis karesi sayisi (ETKILESIM'deki 'dizustu' kare sayisi bununla ayni)
EKRAN_ISIK = 0.35         # ekranin oyuncuya vuran isigi (W)


def dizustu_ciz(px, py, zd):
    """MacBook tarzi dizustu (ekran kameraya / oyuncuya bakar; elma logosu yok). Gumus eloksal aluminyum tek parca govde:
    yuvarlak koseler, yumusak pahlar; govdeye gomulu klavye kuyusu (siyah tuslar, MacBook dizilimi: ince islev sirasi, ters T
    ok tuslari), genis dokunmatik yuzey; arkada koyu mentese. Kapak: aluminyum kabuk, onu kenara kadar siyah cam cerceve,
    centiksiz ince cerceve, ust ortada kamera; ekranda siparis uygulamasi penceresi (isikli). Kapak POZ['kapak'] kokunun
    cocugu: mentese ekseni cevresinde doner ("dizustu" etkilesimi: kapanir, ekran ve isigi soner)."""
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

    def e(x, z, w, h, renk, guc, kat=1):
        return box((w, 0.0002, h), isikli(renk, guc), (x, -T / 2 - 0.00045 - 0.0003 * kat, ez + z), bevel=0.0)

    def nokta(x, z, r, renk, guc, kat=3):
        return cyl(r, 0.0002, isikli(renk, guc), (x, -T / 2 - 0.00045 - 0.0003 * kat, ez + z), axis='Y', bevel=0.0, segs=16)
    e(0, 0, AW, AH, '#1E2E45', 0.55, 0)                                  # masaustu
    e(0, -AH * 0.25, AW, AH * 0.5, '#2A3D5C', 0.5, 0.5)
    e(0, AH / 2 - 0.0035, AW, 0.007, '#0B0E14', 0.8)                     # menu cubugu
    for i, (x, w) in enumerate(((-0.13, 0.012), (-0.114, 0.01), (-0.1, 0.014), (0.118, 0.016), (0.136, 0.01))):
        e(x, AH / 2 - 0.0035, w, 0.0022, '#C9CED8', 0.9, 2)
    e(0, -0.0015, 0.256, 0.163, '#EEE9DF', 1.0)                         # uygulama penceresi
    e(0, 0.074, 0.256, 0.012, '#D9D3C7', 0.9, 2)                         # pencere basligi
    for x, renk in ((-0.121, '#FF5F57'), (-0.114, '#FEBC2E'), (-0.107, '#28C840')):
        nokta(x, 0.074, 0.0022, renk, 1.6)
    e(0, 0.060, 0.256, 0.016, '#E8731C', 1.6, 2)                         # uygulama ust cubugu
    e(-0.098, 0.060, 0.045, 0.005, '#FFF1DC', 1.8, 3)
    for i in range(3):                                                   # siparis kartlari
        zc = 0.031 - i * 0.039
        e(-0.074, zc, 0.098, 0.034, '#FFFFFF', 1.05, 2)
        e(-0.112, zc, 0.016, 0.016, ('#E8731C', '#39B25A', '#3C8FD0')[i], 1.5, 3)
        e(-0.068, zc + 0.007, 0.06, 0.0045, '#30343C', 0.5, 3)
        e(-0.076, zc - 0.004, 0.044, 0.0035, '#8A8F99', 0.6, 3)
    e(0.052, -0.010, 0.142, 0.112, '#28506B', 0.8, 2)                    # harita
    for (hx0, hz0, hw, hh, a) in ((0.052, 0.004, 0.142, 0.005, 0.0), (0.040, -0.010, 0.005, 0.112, 0.0), (0.078, -0.028, 0.08, 0.004, 0.5)):
        box((hw, 0.0002, hh), isikli('#5E88A6', 1.0), (hx0, -T / 2 - 0.00045 - 0.0009, ez + hz0), rot=(0, a, 0), bevel=0.0)
    for (hx0, hz0, renk) in ((0.026, 0.022, '#FF7A2A'), (0.084, -0.040, '#54D86A'), (0.100, 0.028, '#FFD24A')):
        nokta(hx0, hz0, 0.004, renk, 2.4, 4)
    e(-0.099, -0.073, 0.05, 0.012, '#39B25A', 1.7, 2)                    # "teslim al" dugmesi
    POZ['ekran'] = list(OBJS[n_ekran:])                                  # kapak kapaninca gizlenir (ekran uyur)
    # ekranin oyuncuya vuran isigi: kapakla birlikte doner (yerel -y'ye bakar), kapandikca soner
    lo = isik('AREA', "Ks_ekran_isigi", (0.0, 0.0, 0.0), None, EKRAN_ISIK, (0.75, 0.82, 1.0), shape='RECTANGLE', size=0.28, size_y=0.17)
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
    Kivrimlar: kancadan asagi yayilan gerilme cizgileri, etege dogru derinlesen dikey dokum, lastikli etekte buzgu, ince gurultu."""
    Z0, ZK, ZO, Z1 = 1.045, 1.56, 1.655, 1.745      # etek, koltuk alti, omuz, boyun
    HOOK_Z = 1.80

    def __init__(self, mx, my):
        self.mx, self.my = mx, my

    def yari_en(self, z):
        if z >= self.ZO:
            s = (z - self.ZO) / (self.Z1 - self.ZO)
            return 0.078 + 0.172 * max(0.0, math.cos(min(1.0, s) * math.pi / 2)) ** 0.85
        k = (z - self.Z0) / (self.ZO - self.Z0)
        return 0.243 + 0.010 * math.sin(k * math.pi) - 0.012 * yumusak(0.09, 0.0, k)     # etekte lastik: hafif dar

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
        # etekte lastik buzgusu ve genel ince kirisiklik
        buz = math.sin(34.0 * th + 4.0 * fbm(th * 2.0, z * 30.0, 0.0, 2, 3)) * 0.0035 * yumusak(0.14, 0.02, z - self.Z0)
        ince = fbm(x * 16.0, z * 13.0, s * 3.0, 3, 23) * 0.0042
        # dolgulu govde: bel seridinin ustunde ve altinda hafif siskinlik
        sis = 0.006 * math.sin(max(0.0, min(1.0, (z - 1.08) / 0.42)) * math.pi) * abs(s)
        d = dok * (0.35 + 0.65 * abs(s)) + ger * abs(s) + buz + ince + sis + off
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
        d = kor + ince + off
        kap = math.sqrt(max(0.0, 1.0 - (1.0 - min(1.0, s / 0.07)) ** 2))      # omuz basi: yuvarlak kapanir (govdenin omzuna gomulur)
        ra, rb, d = ra * kap, rb * kap, d * kap
        egim = 0.022 * (self.HOOK_Z - cz)
        return (self.mx + cx + (ra + d) * c + egim, self.my + cy - (rb + d) * sn, cz - 0.004 * math.sin(th * 2.0 + s * 9.0) * yog * 0.4)


def mont_ciz(mx, my):
    """Kurye montu (softshell): govde ve kollar ANA renk; dik yaka, yansitici seritler ve gogus armasi IKINCIL renk.
    Fermuar (disler, cekme ucu), firtina kapagi, kapakli cepler, omuz / kol evi / yan dikisleri, lastikli mansetler."""
    M_ = Mont(mx, my)
    km = boyanir('kumas')
    koyu = kumas('#1B1C20', 0.9, 520.0, 0.0)
    PI2 = 2 * math.pi
    # govde (ustu boyunda acik: yaka kapatir) ve kollar
    ana_boya(ag(lambda u, v: M_.govde(u * PI2, M_.Z0 + (M_.Z1 - M_.Z0) * v), 120, 96, km, kapali_u=True, ad="Mont_govde", sub=1))
    for sx in (-1, 1):
        ana_boya(ag(lambda u, v, sx=sx: M_.kol(sx, u * PI2, v), 44, 84, km, kapali_u=True, ad="Mont_kol", sub=1))
        # kol evi dikisi (kolun govdeye oturdugu halka) ve kol alti dikisi
        ana_boya(yol_boru([M_.kol(sx, PI2 * i / 40.0, 0.10, 0.0022) for i in range(40)], 0.0022, km, segs=6, kapali=True, ad="Mont_dikis"))
        # yansitici kol seridi: kolu saran, kivrimi izleyen bant
        iki_boya(ag(lambda u, v, sx=sx: M_.kol(sx, u * PI2, 0.585 + 0.075 * v, 0.0022 + 0.0012 * math.sin(v * math.pi)), 44, 6, km,
                    kapali_u=True, ad="Mont_kol_serit", sub=1))
        # lastikli orgu manset (koyu, firfirli)
        cz = M_.kol_ekseni(sx, 1.0)

        def manset(u, v, sx=sx, cz=cz):
            th = u * PI2
            r = 0.047 - 0.004 * math.sin(v * math.pi) + 0.0014 * math.sin(th * 26.0)
            return (mx + cz[0] + r * math.cos(th) + 0.022 * (Mont.HOOK_Z - cz[2]), my + cz[1] - r * 0.86 * math.sin(th), cz[2] + 0.012 - 0.062 * v)
        ag(manset, 104, 8, koyu, kapali_u=True, ad="Mont_manset")
        # cep: egik fermuarli yan cep (koyu fermuar hatti + iki yaninda dikis)
        th_c = math.radians(90.0 - sx * 38.0)
        cep = [M_.govde(th_c + math.radians(sx * 5.0) * t, 1.265 - 0.15 * t, 0.0016) for t in [i / 14.0 for i in range(15)]]
        yol_boru(cep, 0.0032, plastik('#141518', 0.35), segs=6, ad="Mont_cep_fermuar", yassi=0.6)
        for kay in (-0.009, 0.009):
            ana_boya(yol_boru([(p[0] + kay, p[1] - 0.0004, p[2]) for p in cep], 0.0011, km, segs=5, ad="Mont_dikis"))
        boru((cep[0][0], cep[0][1] - 0.004, cep[0][2]), (cep[0][0] + sx * 0.004, cep[0][1] - 0.006, cep[0][2] - 0.022), 0.0028,
             metal('#B8BCC2', 0.3), bevel=0.001, segs=8)
        # omuz dikisi (boyundan kol evine)
        om = [M_.govde(math.radians(90.0 - sx * (62.0 + 26.0 * t)), M_.Z1 - 0.012 - (M_.Z1 - M_.ZO) * 0.80 * t, 0.0018) for t in [i / 12.0 for i in range(13)]]
        ana_boya(yol_boru(om, 0.0016, km, segs=5, ad="Mont_dikis"))
        # yan dikis
        yan = [M_.govde(math.radians(90.0 - sx * 90.0), M_.Z0 + 0.03 + (M_.ZK - M_.Z0 - 0.06) * i / 30.0, 0.0016) for i in range(31)]
        ana_boya(yol_boru(yan, 0.0015, km, segs=5, ad="Mont_dikis"))
    # yansitici seritler: gogus ve bel (govdeyi saran, kivrimi izleyen bantlar; kenarlari hafif gomuk, ortasi kabarik)
    for z0, h in ((1.285, 0.052), (1.505, 0.046)):
        # fermuar patinda kesilir: sol on kenardan baslar, arkadan dolanir, sag on kenarda biter
        iki_boya(ag(lambda u, v, z0=z0, h=h: M_.govde(math.radians(93.0 + 354.0 * u), z0 + h * v, 0.0032 + 0.0012 * math.sin(v * math.pi)), 118, 8, km,
                    ad="Mont_serit", sub=1, kalinlik=0.0012))
        for dz in (0.004, h - 0.004):          # serit dikisleri (onde, iki yanda)
            for a0 in (24.0, 93.5):
                iki_boya(yol_boru([M_.govde(math.radians(a0 + 62.5 * i / 30.0), z0 + dz, 0.0048) for i in range(31)], 0.0009, km, segs=5, ad="Mont_dikis"))
    # etek lastigi dikisi ve omuz roba dikisi (on)
    ana_boya(yol_boru([M_.govde(math.radians(12.0 + 156.0 * i / 70.0), M_.Z0 + 0.052, 0.0014) for i in range(71)], 0.0014, km, segs=5, ad="Mont_dikis"),
             yol_boru([M_.govde(math.radians(28.0 + 124.0 * i / 50.0), 1.60 + 0.012 * math.sin(i / 50.0 * math.pi), 0.0014) for i in range(51)],
                      0.0014, km, segs=5, ad="Mont_dikis"))
    # firtina kapagi (fermuarin iki yanindaki pat) ve fermuar: bant, disler, cekme ucu
    for sx in (-1, 1):
        ana_boya(ag(lambda u, v, sx=sx: M_.govde(math.radians(90.0 - sx * (0.45 + 2.15 * u)), M_.Z0 + 0.012 + (M_.Z1 - M_.Z0 - 0.03) * v,
                                                0.0012 + 0.0022 * math.sin(u * math.pi) ** 0.6), 5, 90, km, ad="Mont_pat", sub=1))
    ag(lambda u, v: M_.govde(math.radians(90.0 - 0.5 + 1.0 * u), M_.Z0 + 0.012 + (M_.Z1 - M_.Z0 - 0.03) * v, 0.0008), 3, 90, koyu, ad="Mont_fermuar_bant")
    dis = metal('#9EA2A8', 0.35, 0.4)
    nz = 150
    for i in range(nz):
        z = M_.Z0 + 0.016 + (M_.Z1 - M_.Z0 - 0.07) * i / float(nz - 1)
        p = M_.govde(math.radians(90.0 + (0.08 if i % 2 else -0.08)), z, 0.0022)
        box((0.0034, 0.0016, 0.0022), dis, p, bevel=0.0)
    ck = M_.govde(math.radians(90.0), 1.672, 0.0042)
    box((0.008, 0.004, 0.011), dis, ck, bevel=0.001)
    yol_serit([(ck[0], ck[1] - 0.003, ck[2] - 0.004), (ck[0] + 0.002, ck[1] - 0.007, ck[2] - 0.022), (ck[0] + 0.003, ck[1] - 0.006, ck[2] - 0.04)],
              (0, -1, 0), 0.007, 0.0016, koyu, ad="Mont_cekme")
    # gogus cebi kapagi (dikisli, citcitli) ve sirket armasi (karsi goguste)
    def kapak(u, v):
        return M_.govde(math.radians(90.0 + 20.0 + 26.0 * u), 1.452 - 0.05 * v - 0.012 * v * math.sin(u * math.pi), 0.0024 + 0.0016 * math.sin(u * math.pi) * (1 - 0.5 * v))
    ana_boya(ag(kapak, 12, 6, km, ad="Mont_cep_kapagi", sub=1, kalinlik=0.002))
    kenar = [kapak(0.04, 0.05)] + [kapak(0.04, v / 5.0) for v in range(1, 5)] + [kapak(0.04 + 0.92 * u / 10.0, 0.92) for u in range(11)] + \
            [kapak(0.96, v / 5.0) for v in range(4, -1, -1)]
    ana_boya(yol_boru([(p[0], p[1] - 0.0016, p[2]) for p in kenar], 0.0010, km, segs=5, ad="Mont_dikis"))
    ct = kapak(0.5, 0.72)
    cyl(0.0052, 0.0022, metal('#8E9298', 0.3), (ct[0], ct[1] - 0.0022, ct[2]), axis='Y', bevel=0.0008, segs=16)
    iki_boya(ag(lambda u, v: M_.govde(math.radians(90.0 - 21.0 - 21.0 * u), 1.405 + 0.075 * v, 0.0024 + 0.0010 * math.sin(u * math.pi) * math.sin(v * math.pi)),
                8, 8, boyanir('mat'), ad="Mont_arma", sub=1, kalinlik=0.0015))
    # gogus armasinin ve altindaki marka adinin yeri (arayuz yazar; aci buyudukce izleyicinin soluna gider: sol kenar buyuk aci).
    # Ad: armanin altinda, bel seridinin ustunde kalan duz kumas (fermuar patindan kol kenarina; ANA renk, geometri eklenmez).
    baski_yeri(ARMALAR, 'mont', lambda a, z: M_.govde(math.radians(a), z, 0.0034), 69.0, 48.0, 1.405, 1.480, 1)
    baski_yeri(YAZILAR, 'mont', lambda a, z: M_.govde(math.radians(a), z, 0.0010), 83.0, 48.0, 1.347, 1.397, 0)
    # dik yaka (ici gorunur, onu acik V, hafif cokuk) ve yaka ici astar seridi
    def yaka(u, v):
        th = math.radians(90.0 + 9.0 + (360.0 - 18.0) * u)
        uc = yumusak(0.10, 0.0, u) + yumusak(0.90, 1.0, u)                      # on uclar: disa ve asagi kivrik
        a = 0.079 + 0.014 * v + 0.010 * uc * v
        b = 0.049 + 0.012 * v
        x, y = _selips(a, b, th, 2.0)
        cok = 0.014 * v * v * max(0.0, math.sin(th)) + 0.004 * fbm(u * 6.0, v * 2.0, 0.0, 2, 51) * v      # on taraf biraz disari, duzensiz
        z = M_.Z1 - 0.014 + (0.058 - 0.018 * uc + 0.005 * fbm(u * 5.0, 0.0, 0.0, 2, 53)) * v - 0.012 * v * max(0.0, math.sin(th))
        return (mx + x + 0.022 * (Mont.HOOK_Z - z), my + y - cok + 0.004, z)
    iki_boya(ag(yaka, 72, 10, km, ad="Mont_yaka", sub=1, kalinlik=0.007))
    def astar(u, v):
        p = yaka(0.30 + 0.40 * u, 0.2 + 0.55 * v)
        return (p[0] * 0.92 + (mx + 0.022 * (Mont.HOOK_Z - p[2])) * 0.08, p[1] * 0.92 + (my + 0.004) * 0.08, p[2])
    ag(astar, 24, 4, kumas('#2A2C31', 0.9, 520.0, 0.0), ad="Mont_astar")
    # aski ilmegi: yaka arkasindan kancaya
    yol_serit(egri([(mx + 0.004, my + 0.050, 1.775), (mx + 0.002, -0.083, 1.80), (mx, -0.086, 1.846), (mx - 0.002, -0.07, 1.80), (mx - 0.004, my + 0.056, 1.77)], 8),
              (1, 0, 0), 0.008, 0.002, koyu, ad="Mont_ilmek")


def kask_ciz(hx_, hy, hz):
    """Bisiklet kaski (kancada kayisindan asili): kabuk (uzun, arkasi sivri, kaburgali), havalandirma oluklari, ic kopuk, kayislar ve toka."""
    kabuk = plastik('#1C1D21', 0.32, 0.6)
    kopuk = plastik('#0C0C0D', 0.85)

    def kb(u, v, ic=0.0):
        th = u * 2 * math.pi
        ph = v * math.radians(100.0)
        r = 0.128 - ic
        kab = 0.006 * max(0.0, math.cos(th * 5.0)) ** 2 * math.sin(min(1.0, v * 1.6) * math.pi) if ic == 0.0 else 0.0     # boyuna kaburgalar
        x = (r + kab) * math.sin(ph) * math.cos(th)
        y = (r + kab) * 0.80 * math.sin(ph) * math.sin(th)
        z = (r + kab) * 0.74 * math.cos(ph)
        return (hx_ + x * 1.0, hy + y, hz + z - 0.02)
    ag(kb, 80, 28, kabuk, kapali_u=True, ad="Kask_kabuk", sub=1, kalinlik=0.004)
    ag(lambda u, v: kb(u, v, 0.012), 48, 14, kopuk, kapali_u=True, ad="Kask_kopuk")
    for i in range(-2, 3):                 # havalandirma oluklari (onde, kaburgalar arasinda)
        for j in range(2):
            th = math.radians(-90.0 + i * 36.0 + 18.0)
            v0 = 0.22 + j * 0.30
            pts = [kb((th / (2 * math.pi)) % 1.0, v0 + 0.20 * t / 6.0, -0.0015) for t in range(7)]
            yol_boru(pts, 0.011, kopuk, segs=8, r_fn=lambda t: 0.35 + 0.65 * math.sin(t * math.pi), ad="Kask_oluk", yassi=0.45)
    kayis = kumas('#1B1C20', 0.9, 520.0, 0.0)
    for sx in (-1, 1):
        yol_serit(egri([(hx_ + sx * 0.105, hy, hz - 0.035), (hx_ + sx * 0.075, hy - 0.012, hz - 0.13), (hx_ + sx * 0.012, hy - 0.016, hz - 0.215)], 8),
                  (0, -1, 0), 0.014, 0.0016, kayis, ad="Kask_kayis")
    kutu(hx_ - 0.016, hx_ + 0.016, hy - 0.024, hy - 0.010, hz - 0.232, hz - 0.205, plastik('#17181C', 0.4), bevel=0.003)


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
    kask_ciz(-2.215, -0.125, 1.77)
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


def canta_ciz():
    """Termal teslimat cantasi (yerde, masanin sag onunde; referans: yumusak kumas kup sirt cantasi). Govde ve tepe ANA renk
    mat naylon (ince orgu kabartmasi, hafif sisik paneller, yumusak kenarlar, dipte toz). Onde: ustte koyu gri bant (tepeye
    doner) ve altinda siyah dokuma serit; ortada sirket armasi (IKINCIL baski; harfi arayuz yazar: yerlesim.json > armalar);
    altta yatay fermuarli cep (dikisli, cekme ucu sagda). Sag yan: kosedeki kapak fermuari (on kose, ust kenar, arka kose; iki
    surgu), ustte fermuarli yan cep, ortada arma. Tepede iki siyah dokuma tutamak; arkada dolgulu omuz askilari, sag alt kosede
    merdiven toka ve yere sarkan kayis ucu; on ve yan alt koselerde metal kuscuk delikleri. Kenarlarda siyah biye."""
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
    # --- govde, tepe, taban
    ana_boya(ag(lambda u, v: C.govde(u, v), 176, 52, km, kapali_u=True, ad="Canta_govde", sub=1))
    ana_boya(disk_ag(lambda a, t: C.tepe(a, t), 176, 16, km, ad="Canta_tepe", sub=1))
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
    ag(yuzey_ust(bant, 0.0014, MZ), 96, 16, gri, ad="Canta_bant", kalinlik=0.0012)
    ag(yuzey_ust(lambda a, v: C.govde(u0 + (u1 - u0) * a, 0.812 + 0.052 * v), 0.0026, MZ), 96, 3, siyah, ad="Canta_serit", kalinlik=0.0018)
    tepe_kenar = [yuzey_ust(bant, 0.0024, MZ)(0.02 + 0.96 * i / 60.0, 0.9) for i in range(61)]
    yol_tekrar(tepe_kenar, lambda i: (0, 0, 1), 0.0045, (0.0035, 0.0008, 0.0005), duz('#6A6D73', 0.7), "Canta_dikis", bosluk=0.0022)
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
    # --- tutamaklar: tepede onden arkaya iki dokuma kolon; uclari tepeye yatik dikili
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
    liste.append(dict(kod=kod, zemin=int(zemin), oran=en / max(1e-6, boy), merkez=m,
                      sag=tuple(m[i] + (pg[i] - ps[i]) / 2.0 for i in range(3)),
                      alt=tuple(m[i] + (pa[i] - pu[i]) / 2.0 for i in range(3))))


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


def teker(x, R=0.34, on=False):
    """28 jant: disli sirtli lastik (yanaklari acik renk), cift cidarli aluminyum jant, sibop, flansli gobek, 32 capraz tel ve
    nipelleri, iki tel reflektoru."""
    kc, jant, tel = kaucuk(), metal('#B9BDC3', 0.28, 0.5), metal('#CDD1D6', 0.25, 0.2)
    z = R
    rc, rr = R - 0.019, 0.019

    def lastik(v, fi):
        al = 2 * math.pi * v
        sirt = max(0.0, math.cos(al)) ** 0.5
        dis = 0.0012 * sirt * (1.0 if math.sin(fi * 56.0 + (1.6 if math.sin(al * 3.0) > 0 else 0.0)) > 0.1 else 0.0)
        kare = 1.0 + 0.10 * abs(math.sin(al * 2.0))                      # kesit hafif koseli
        return (rc + (rr * kare + dis) * math.cos(al), rr * 0.95 * math.sin(al))
    ag(_halka(lastik, 0, kc, (x, 0, z)), 448, 22, kc, kapali_u=True, ad="Teker_lastik")
    yanak = _mat(('yanak',), "Ks_lastik_yanak", '#8E7450', 0.8, None, yansima=0.25)
    for sy in (-1, 1):
        ag(_halka(lambda v, fi, sy=sy: (rc + (rr * 1.04 + 0.0004) * math.cos(sy * math.radians(62.0 + 62.0 * v)), (rr * 0.95 + 0.0004) * math.sin(sy * math.radians(62.0 + 62.0 * v))),
                  0, yanak, (x, 0, z)), 96, 4, yanak, kapali_u=True, ad="Teker_yanak")
    prof = [(0.292, -0.0105), (0.292, 0.0105), (0.2995, 0.012), (0.313, 0.012), (0.3155, 0.008), (0.312, 0.0), (0.3155, -0.008),
            (0.313, -0.012), (0.2995, -0.012), (0.292, -0.0105)]
    ag(_halka(lambda v, fi: prof[min(len(prof) - 1, int(round(v * (len(prof) - 1))))], 0, jant, (x, 0, z)), 96, len(prof) - 1, jant, kapali_u=True, ad="Teker_jant")
    # sibop
    a = math.radians(250.0)
    boru((x + 0.292 * math.cos(a), 0, z + 0.292 * math.sin(a)), (x + 0.262 * math.cos(a), 0, z + 0.262 * math.sin(a)), 0.003, metal('#B9A56A', 0.35), segs=8)
    boru((x + 0.266 * math.cos(a), 0, z + 0.266 * math.sin(a)), (x + 0.256 * math.cos(a), 0, z + 0.256 * math.sin(a)), 0.0042, plastik('#111111', 0.5), segs=8)
    # gobek: govde, iki flans, somunlar
    cyl(0.013, 0.074, jant, (x, 0, z), axis='Y', bevel=0.002, segs=20)
    for sy in (-1, 1):
        cyl(0.024, 0.004, jant, (x, sy * 0.031, z), axis='Y', bevel=0.001, segs=28)
        cyl(0.009, 0.012, metal('#8E9298', 0.35), (x, sy * (0.066 if not on else 0.058), z), axis='Y', bevel=0.002, segs=6)
    boru((x, -0.075, z), (x, 0.075, z), 0.0045, metal('#8E9298', 0.35), segs=10)
    # teller (32, uc capraz) ve nipeller
    n = 32
    for j in range(n):
        fr = 2 * math.pi * (j + 0.5) / n
        yon = 1.0 if (j // 2) % 2 else -1.0
        fh = fr + yon * 1.12
        sy = 0.031 if j % 2 == 0 else -0.031
        p0 = (x + 0.021 * math.cos(fh), sy, z + 0.021 * math.sin(fh))
        p1 = (x + 0.2915 * math.cos(fr), sy * 0.12, z + 0.2915 * math.sin(fr))
        boru(p0, p1, 0.0011, tel, segs=5)
        boru(ara(p0, p1, 0.955), p1, 0.0022, metal('#B9A56A', 0.35), segs=6)
    # tel reflektorleri
    for k, fa in enumerate((0.9, 0.9 + math.pi)):
        kok_ac_alt("Ks_reflektor", (x + 0.20 * math.cos(fa), 0, z + 0.20 * math.sin(fa)), (0, -fa, 0))
        box((0.022, 0.009, 0.075), _mat(('reflektor', 'turuncu'), "Ks_reflektor", '#F08A1C', 0.18, None, kaplama=1.0), (0, 0, 0), bevel=0.003)
        kok_kapat_ust()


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


def bisiklet_ciz():
    """Sehir bisikleti (masanin solunda arka duvara yasli: duvara neredeyse paralel, sol gidon ucu duvara degiyor, hafif yatik,
    on tekeri kameraya dogru kirik, ayaklik kapali; masanin onu ve yani bos). Kadro ANA renk; catal, camurluklar ve kadro
    bantlari IKINCIL renk. Kaynak yerleri, furs takimi, kaliper frenler ve kablolari, disli aynakol, zincir (baklali), pedallar,
    percinli deri sele, tutamakli gidon, zil, far, tup cubuklu paket tasiyici, camurluk telleri."""
    global ROOT
    kok_bis = kok_ac("Ks_bisiklet", BIS_YER, (math.radians(BIS_YATIS), 0, math.radians(BIS_YON)))
    boya, boya2 = boyanir('parlak'), boyanir('parlak')
    krom, koyu = metal('#C6CACF', 0.22, 0.3), metal('#303236', 0.42, 0.5)
    alu = metal('#A9ADB3', 0.32, 0.4)
    siyah_p = plastik('#121214', 0.45)
    RA, FA = (0.0, 0, 0.34), (1.02, 0, 0.34)
    BB, ST, STU = (0.43, 0, 0.27), (0.30, 0, 0.80), (0.285, 0, 0.86)
    HT1, HT2, HTU = (0.862, 0, 0.84), (0.895, 0, 0.705), (0.853, 0, 0.875)
    # direksiyon: furs ekseni cevresinde kirik on takim (teker, catal, on camurluk, gidon, zil, far, on fren)
    R_dir = _eksen_matris([HTU[i] - HT2[i] for i in range(3)], math.radians(BIS_DIREKSIYON))
    dir_a, kok_dir = kok_cift("Ks_direksiyon", HT2, _euler(R_dir))
    ROOT = kok_bis
    # aynakol: orta gobek cevresinde donen takim (disli, kranklar, pedallar): "pedal" etkilesiminde cevrilir
    ayn_a, kok_ayn = kok_cift("Ks_aynakol", BB)
    POZ['aynakol'] = ayn_a
    POZ['pedallar'] = []
    ROOT = kok_bis
    teker(RA[0])
    ROOT = kok_dir
    teker(FA[0], on=True)
    ROOT = kok_bis
    # --- kadro (ANA): borular, kaynak / mufe siskinlikleri
    ana_boya(boru(ST, HT1, 0.0155, boya, segs=24), boru(BB, HT2, 0.0185, boya, segs=24), boru(BB, STU, 0.0165, boya, segs=24),
             boru(HT2, HTU, 0.0205, boya, bevel=0.002, segs=28), cyl(0.0235, 0.072, boya, BB, axis='Y', bevel=0.002, segs=28))
    for p, r in ((ST, 0.0195), (HT1, 0.0225), (HT2, 0.0235), ((0.34, 0, 0.635), 0.0)):
        if r > 0:
            ana_boya(sph(r, boya, p, scale=(1.0, 0.9, 1.0)))
    for sy in (-1, 1):
        ana_boya(yol_boru(egri([(0.298, sy * 0.014, 0.79), (0.16, sy * 0.05, 0.585), (0.012, sy * 0.064, 0.36)], 10), 0.0082, boya, segs=12, ad="Kadro_ust_arka"),
                 yol_boru(egri([(0.425, sy * 0.028, 0.268), (0.24, sy * 0.058, 0.30), (0.014, sy * 0.064, 0.335)], 10), 0.0105, boya, segs=12,
                          r_fn=lambda t: 1.0 - 0.25 * t, ad="Kadro_alt_arka"))
        # arka kadro ucu (dropout) plakasi
        ana_boya(prism([(-0.03, -0.022), (0.02, -0.03), (0.03, 0.0), (0.02, 0.035), (-0.012, 0.03)], 0.005, boya, loc=(0.0, sy * 0.064, 0.345), bevel=0.001))
    ana_boya(boru((0.20, -0.052, 0.645), (0.20, 0.052, 0.645), 0.006, boya, segs=12),      # fren koprusu
             boru((0.33, -0.036, 0.283), (0.33, 0.036, 0.283), 0.007, boya, segs=12))      # alt kopru
    # kadro bantlari (IKINCIL): alt boruda ve sele borusunda boyali panel, kenarlarinda ince cizgi
    for p0, p1, r, a, b in ((BB, HT2, 0.0185, 0.34, 0.70), (BB, STU, 0.0165, 0.42, 0.72)):
        iki_boya(boru(ara(p0, p1, a), ara(p0, p1, b), r + 0.0005, boya2, segs=24))
    # --- furs takimi, sele kelepcesi, orta gobek kapaklari
    for p in (ara(HT2, HTU, -0.02), ara(HT2, HTU, 1.0)):
        cyl(0.0225, 0.012, krom, p, rot=tuple((Vector(HTU) - Vector(HT2)).to_track_quat('Z', 'Y').to_euler()), bevel=0.002, segs=28)
    cyl(0.0125, 0.024, krom, ara(HT2, HTU, 1.13), rot=tuple((Vector(HTU) - Vector(HT2)).to_track_quat('Z', 'Y').to_euler()), bevel=0.003, segs=6)
    for sy in (-1, 1):
        cyl(0.019, 0.008, krom, (0.43, sy * 0.04, 0.27), axis='Y', bevel=0.002, segs=24)
    cyl(0.0205, 0.016, alu, ara(BB, STU, 0.985), rot=tuple((Vector(STU) - Vector(BB)).to_track_quat('Z', 'Y').to_euler()), bevel=0.002, segs=24)
    boru((0.262, -0.014, 0.857), (0.262, 0.014, 0.857), 0.0035, krom, segs=8)
    prism(_cember(0.014, 24), 0.002, metal('#B9A56A', 0.3), loc=(0.878, 0, 0.775), rot=(0, 0, 0), bevel=0.0)   # kadro armasi (yan)
    # --- catal (IKINCIL): tac, hafif one kivrik bacaklar, uclar
    ROOT = kok_dir
    iki_boya(box((0.036, 0.118, 0.028), boya2, (0.894, 0, 0.692), bevel=0.009))
    for sy in (-1, 1):
        iki_boya(yol_boru(egri([(0.892, sy * 0.048, 0.69), (0.925, sy * 0.050, 0.56), (0.975, sy * 0.051, 0.43), (1.02, sy * 0.051, 0.345)], 8), 0.0118, boya2,
                          segs=14, r_fn=lambda t: 1.0 - 0.32 * t, ad="Catal"))
        cyl(0.0085, 0.008, krom, (1.02, sy * 0.058, 0.34), axis='Y', bevel=0.001, segs=6)
    ROOT = kok_bis
    # --- camurluklar (IKINCIL), telleri ve arka pacalik
    def camurluk(cx, a0, a1):
        def fn(u, v):
            a = math.radians(a0 + (a1 - a0) * u)
            w = (v - 0.5) * 2.0
            r = 0.366 - 0.010 * w * w - 0.0006 * math.sin(u * math.pi)
            return (cx + r * math.cos(a), w * 0.027, 0.34 + r * math.sin(a))
        return iki_boya(ag(fn, 56, 8, boya2, ad="Camurluk", sub=1, kalinlik=0.0016))
    camurluk(0.0, 12.0, 196.0)
    ROOT = kok_dir
    camurluk(1.02, 38.0, 152.0)
    for cx, acilar in ((0.0, (150.0, 40.0)), (1.02, (60.0,))):
        ROOT = kok_dir if cx > 0.5 else kok_bis
        for a in acilar:
            for sy in (-1, 1):
                ar = math.radians(a)
                boru((cx + 0.362 * math.cos(ar), sy * 0.026, 0.34 + 0.362 * math.sin(ar)), (cx + 0.012, sy * 0.062, 0.352), 0.0022, krom, segs=6)
    ROOT = kok_bis
    ag(lambda u, v: (0.366 * math.cos(math.radians(196.0 + 14.0 * v)), (u - 0.5) * 0.06, 0.34 + 0.366 * math.sin(math.radians(196.0 + 14.0 * v))), 4, 4,
       kaucuk(), ad="Pacalik", kalinlik=0.003)
    # --- sele: percinli deri, rayli; sele borusu
    deri = _mat(('deri',), "Ks_deri", '#4A2A16', 0.42, _deri_kur, kaplama=0.25)

    def sele(u, v):
        # u cevre (0 ust orta -> yanlar -> alt), v burundan arkaya
        xs = 0.375 - 0.27 * v
        gen = 0.018 + 0.060 * yumusak(0.15, 0.95, v) ** 0.9 - 0.012 * yumusak(0.9, 1.0, v)
        yuk = 0.022 + 0.010 * v
        a = 2 * math.pi * u
        c, s = math.cos(a), math.sin(a)
        y = gen * s
        z = 0.948 + (yuk * 0.5 * c if c > 0 else yuk * 1.4 * c * 0.5) + 0.010 * (v - 0.45) ** 2 * 4.0 - 0.004 * abs(s) * (1 - v)
        kap = yumusak(0.0, 0.06, v) * yumusak(1.0, 0.94, v)
        return (xs, y * (0.25 + 0.75 * kap), 0.948 + (z - 0.948) * (0.4 + 0.6 * kap))
    ag(sele, 28, 26, deri, kapali_u=True, ad="Sele", sub=1)
    for sy in (-1, 1):
        yol_boru(egri([(0.36, sy * 0.012, 0.936), (0.30, sy * 0.022, 0.918), (0.20, sy * 0.022, 0.918), (0.125, sy * 0.04, 0.938)], 6), 0.0032, krom, segs=8, ad="Sele_ray")
        cyl(0.004, 0.003, metal('#B87A4A', 0.3), (0.118, sy * 0.045, 0.958), axis='X', bevel=0.001, segs=10)
    cyl(0.004, 0.003, metal('#B87A4A', 0.3), (0.112, 0.0, 0.962), axis='X', bevel=0.001, segs=10)
    box((0.045, 0.05, 0.014), alu, (0.262, 0, 0.918), bevel=0.003)
    boru(STU, (0.265, 0, 0.915), 0.0125, krom, segs=20)
    # --- gidon: boyun, hafif geriye yatik gidon, kaburgali tutamaklar, fren kollari, zil, far
    ROOT = kok_dir
    boru(HTU, (0.892, 0, 0.955), 0.0115, krom, segs=18)
    yol_boru(egri([(0.892, 0, 0.955), (0.905, 0, 0.972), (0.935, 0, 0.978)], 6), 0.012, krom, segs=14, ad="Gidon_boyun")
    cyl(0.017, 0.034, krom, (0.94, 0, 0.978), axis='Y', bevel=0.003, segs=20)
    gd = [(0.905, -0.30, 0.992), (0.91, -0.24, 0.992), (0.93, -0.14, 0.985), (0.94, -0.05, 0.978), (0.94, 0.05, 0.978), (0.93, 0.14, 0.985), (0.91, 0.24, 0.992), (0.905, 0.30, 0.992)]
    yol_boru(egri(gd, 8), 0.0108, krom, segs=14, ad="Gidon")
    for sy in (-1, 1):
        def tut(u, v, sy=sy):
            a = 2 * math.pi * u
            r = 0.0158 + 0.0012 * math.sin(v * 26.0 * math.pi) * yumusak(0.0, 0.1, v) * yumusak(1.0, 0.9, v) + 0.003 * yumusak(0.93, 1.0, v) * yumusak(0.0, 1.0, v)
            return (0.9065 + r * math.cos(a) - 0.004 * (1 - v), sy * (0.185 + 0.118 * v), 0.992 + r * math.sin(a))
        ag(tut, 20, 56, kaucuk(), kapali_u=True, ad="Tutamak")
        cyl(0.0165, 0.004, siyah_p, (0.906, sy * 0.305, 0.992), axis='Y', bevel=0.0015, segs=18)
        box((0.02, 0.016, 0.024), alu, (0.922, sy * 0.172, 0.984), bevel=0.004)                                    # fren kolu govdesi
        yol_boru(egri([(0.93, sy * 0.172, 0.978), (0.955, sy * 0.20, 0.972), (0.958, sy * 0.25, 0.975), (0.95, sy * 0.285, 0.98)], 6), 0.0042, alu,
                 segs=8, yassi=1.6, ad="Fren_kolu")
    # fren kablolari: on (sag kol -> on kaliper), arka (sol kol -> ust boru boyunca -> arka kaliper)
    kablo = plastik('#0F0F10', 0.5)
    yol_boru(egri([(0.925, -0.165, 0.99), (1.0, -0.10, 1.02), (1.02, -0.02, 0.93), (0.95, 0.0, 0.76), (0.925, 0.0, 0.715)], 10), 0.0026, kablo, segs=7, ad="Kablo")
    ROOT = kok_bis
    yol_boru(egri([_don((0.925, 0.165, 0.99), HT2, R_dir), _don((1.0, 0.11, 1.03), HT2, R_dir), (0.97, 0.03, 0.93), (0.86, 0.018, 0.862), (0.58, 0.018, 0.842), (0.32, 0.018, 0.822), (0.24, 0.01, 0.72),
                   (0.205, 0.0, 0.66)], 10), 0.0026, kablo, segs=7, ad="Kablo")
    for t in (0.2, 0.5, 0.8):
        p = ara(HT1, ST, t)
        box((0.012, 0.008, 0.006), boya, (p[0], 0.017, p[2] + 0.002), bevel=0.001)
    # kaliper frenler (on: catal tacinda, arka: fren koprusunde)
    for (cx, cz, yon) in ((0.915, 0.672, 1), (0.212, 0.628, -1)):
        ROOT = kok_dir if cx > 0.5 else kok_bis
        box((0.014, 0.02, 0.03), alu, (cx, 0, cz + 0.012), bevel=0.003)
        for sy in (-1, 1):
            yol_boru(egri([(cx, sy * 0.006, cz + 0.02), (cx + yon * 0.004, sy * 0.03, cz + 0.005), (cx + yon * 0.006, sy * 0.034, cz - 0.03)], 6), 0.0042, alu,
                     segs=8, yassi=1.5, ad="Kaliper")
            box((0.04, 0.008, 0.011), kaucuk(), (cx + yon * 0.012, sy * 0.022, cz - 0.034), bevel=0.002)
    # zil ve far
    ROOT = kok_dir
    n_zil = len(OBJS)
    POZ['zil'] = lathe([(0.0, 0.016), (0.012, 0.014), (0.021, 0.006), (0.0225, 0.0), (0.0, 0.0)], krom, (0.925, -0.105, 1.004), sub=1, segs=28)
    cyl(0.006, 0.006, koyu, (0.925, -0.105, 1.0), bevel=0.001, segs=10)
    POZ['zil_kol'] = box((0.007, 0.016, 0.005), koyu, (0.925, -0.13, 1.006), bevel=0.001)
    GRUP['zil'] = list(OBJS[n_zil:])
    kok_ac_alt("Ks_far", (0.965, 0.07, 0.992), (0, math.radians(90.0), 0))
    lathe([(0.0, 0.03), (0.024, 0.03), (0.026, 0.026), (0.022, 0.0), (0.012, -0.02), (0.0, -0.022)], siyah_p, (0, 0, 0), sub=1, segs=28)
    cyl(0.022, 0.003, _mat(('far_cam',), "Ks_far_cam", '#FFF4D8', 0.08, None, kaplama=1.0), (0, 0, 0.031), bevel=0.0005, segs=28)
    kok_kapat_ust()
    box((0.012, 0.02, 0.012), siyah_p, (0.948, 0.07, 0.982), bevel=0.003)
    # --- aynakol: disli (44), orumcek kollari, kranklar, pedallar
    ROOT = kok_ayn
    n_ayn = len(OBJS)
    ring_prism(_disli(0.088, 44, 0.007), [(0.058 * math.cos(2 * math.pi * i / 176.0), 0.058 * math.sin(2 * math.pi * i / 176.0)) for i in range(176)], 0.003, alu,
               loc=(0.43, -0.049, 0.27), bevel=0.0)
    for k in range(5):
        a = 2 * math.pi * k / 5 + 0.3
        boru((0.43, -0.050, 0.27), (0.43 + 0.062 * math.cos(a), -0.050, 0.27 + 0.062 * math.sin(a)), 0.0075, alu, segs=10)
    cyl(0.022, 0.012, alu, (0.43, -0.054, 0.27), axis='Y', bevel=0.003, segs=24)
    for (sy, ax, az) in ((-1, 0.118, -0.122), (1, -0.118, 0.122)):
        p0, p1 = (0.43, sy * 0.062, 0.27), (0.43 + ax, sy * 0.068, 0.27 + az)
        yol_boru([p0, ara(p0, p1, 0.5), p1], 0.011, krom, segs=10, yassi=0.55, r_fn=lambda t: 1.15 - 0.35 * t, ad="Krank")
        cyl(0.012, 0.014, krom, p1, axis='Y', bevel=0.002, segs=16)
        # pedal: mil, govde cercevesi, kaucuk bloklar, sari reflektorler
        px, py, pz = p1[0], sy * 0.118, p1[2]
        boru((p1[0], sy * 0.07, p1[2]), (px, sy * 0.165, pz), 0.005, krom, segs=10)
        POZ['pedallar'].append((kok_ac_alt("Ks_pedal", (px, py, pz), (0, math.radians(12.0 * sy), 0)), math.radians(12.0 * sy)))
        for dx in (-0.042, 0.042):
            box((0.012, 0.094, 0.022), kaucuk(), (dx, 0, 0), bevel=0.003)
            box((0.004, 0.05, 0.012), _mat(('reflektor', 'sari'), "Ks_reflektor_sari", '#F2C01C', 0.18, None, kaplama=1.0), (dx + math.copysign(0.0065, dx), 0, 0), bevel=0.001)
        for dy in (-0.045, 0.045):
            box((0.096, 0.005, 0.016), koyu, (0, dy, 0), bevel=0.0015)
        kok_kapat_ust()
    GRUP['pedal'] = list(OBJS[n_ayn:])
    ROOT = kok_bis
    # --- arka disli (18) ve zincir (baklali, kapali halka)
    ring_prism(_disli(0.037, 18, 0.006), _cember(0.02, 72), 0.003, koyu, loc=(0.0, -0.049, 0.34), bevel=0.0)
    cyl(0.021, 0.018, koyu, (0.0, -0.046, 0.34), axis='Y', bevel=0.002, segs=20)
    c1, r1, c2, r2 = (0.43, 0.27), 0.0885, (0.0, 0.34), 0.0375
    dxx, dzz = c2[0] - c1[0], c2[1] - c1[1]
    L = math.sqrt(dxx * dxx + dzz * dzz)
    ta = math.atan2(dzz, dxx)
    be = math.asin((r1 - r2) / L)
    yol = []
    for sgn in (1, -1):                       # ust kol, sonra alt kol
        na = ta - sgn * (math.pi / 2 - be) if sgn > 0 else ta + (math.pi / 2 - be)
        a_ = (c1[0] + r1 * math.cos(na), c1[1] + r1 * math.sin(na))
        b_ = (c2[0] + r2 * math.cos(na), c2[1] + r2 * math.sin(na))
        yol.append((a_, b_, na))
    (a1, b1, n1), (a2, b2, n2) = yol
    zp = []
    adim = 0.0127
    def duz_ekle(p, q):
        d = math.hypot(q[0] - p[0], q[1] - p[1])
        for i in range(int(d / adim)):
            t = i * adim / d
            zp.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    def yay_ekle(c, r, s0, s1):
        while s1 < s0:
            s1 += 2 * math.pi
        for i in range(int((s1 - s0) * r / adim) + 1):
            a = s0 + i * adim / r
            zp.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a)))
    duz_ekle(a1, b1)
    yay_ekle(c2, r2, n1, n2)
    duz_ekle(b2, a2)
    yay_ekle(c1, r1, n2, n1)
    zm = metal('#5A5C60', 0.45, 0.8)
    for i in range(len(zp)):
        p, q = zp[i], zp[(i + 1) % len(zp)]
        aci = math.atan2(q[1] - p[1], q[0] - p[0])
        gen = 0.0072 if i % 2 == 0 else 0.0046
        box((0.0155, gen, 0.0078), zm, ((p[0] + q[0]) / 2, -0.049, (p[1] + q[1]) / 2), rot=(0, -aci, 0), bevel=0.0)
        cyl(0.0034, 0.0082, zm, (p[0], -0.049, p[1]), axis='Y', bevel=0.0, segs=8)
    # --- ayaklik
    box((0.03, 0.03, 0.012), koyu, (0.365, 0.03, 0.262), bevel=0.003)
    yol_boru([(0.37, 0.035, 0.26), (0.25, 0.062, 0.275), (0.10, 0.075, 0.30)], 0.0075, alu, segs=10, ad="Ayaklik")     # kapali (arkaya yatik)
    sph(0.011, kaucuk(), (0.095, 0.076, 0.301))
    # --- paket tasiyici: cubuk cerceve, enine cubuklar, bacaklar, yayli mandal, arka reflektor
    tz = 0.742
    cer = [(0.14, -0.07, tz), (0.14, 0.07, tz), (-0.20, 0.07, tz), (-0.235, 0.05, tz), (-0.235, -0.05, tz), (-0.20, -0.07, tz)]
    yol_boru(cer, 0.0052, koyu, segs=10, kapali=True, ad="Tasiyici")
    for xx in (0.06, -0.03, -0.12):
        boru((xx, -0.07, tz), (xx, 0.07, tz), 0.0038, koyu, segs=8)
    for sy in (-1, 1):
        boru((-0.16, sy * 0.07, tz), (0.004, sy * 0.072, 0.35), 0.0048, koyu, segs=8)
        boru((-0.02, sy * 0.07, tz), (0.008, sy * 0.072, 0.355), 0.0048, koyu, segs=8)
        yol_boru(egri([(0.14, sy * 0.06, tz), (0.20, sy * 0.045, 0.715), (0.245, sy * 0.022, 0.70)], 6), 0.004, koyu, segs=8, ad="Tasiyici_on")
    yol_serit(egri([(0.13, 0, tz + 0.004), (0.02, 0, tz + 0.03), (-0.12, 0, tz + 0.012), (-0.2, 0, tz + 0.006)], 6), (0, 0, 1), 0.05, 0.002, alu, ad="Mandal")
    box((0.012, 0.085, 0.034), _mat(('reflektor', 'kirmizi'), "Ks_reflektor_kirmizi", '#B81414', 0.18, None, kaplama=1.0), (-0.245, 0, tz - 0.012), bevel=0.004)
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
                koli(x + w / 2 + rnd.uniform(-0.04, 0.04), yk, z + h + 0.004, w * 0.6, d * 0.7, 0.12, rnd.choice(renkler), rnd.uniform(-0.3, 0.3), True)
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
    koli(3.29, -0.41, 0.364, 0.34, 0.30, 0.24, '#A87E50', -0.15)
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
    em = emaye('#2E4A40')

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
    MASKE_MAT.clear()
    KAZANC.clear()
    ARMALAR.clear()
    YAZILAR.clear()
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


def katman_yaz(sahne, alfa, hedef, pay=3):
    """Sahnenin (dizi) maskedeki piksellerini saydam, kirpilmis bir PNG'ye yazar (renk sahneden, alfa maskeden; parlaklik
    AYAR['katman_kazanc'] ile sinirli yukseltilir: carpilan renk canli kalsin). Donus: resimdeki yeri (x0, y0, x1, y1; 0-1, y asagi)."""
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
    cik = np.empty((y1 - y0, x1 - x0, 4), dtype=np.float32)
    cik[:, :, :3] = renk * kazanc
    cik[:, :, 3] = al
    _yaz(cik, hedef)
    log("yazildi", hedef, "%dx%d kazanc %.2f" % (x1 - x0, y1 - y0, kazanc))
    KAZANC[os.path.basename(hedef)] = kazanc
    return (x0 / w, 1.0 - y1 / h, x1 / w, 1.0 - y0 / h)


# ------------------------------------------------------------------ etkilesimler (sicak noktalar ve kare dizileri)
# Sahne onceden cizilmis bir resim; etkilesim icin: (1) her etkilesimli nesnenin resimdeki dikdortgeni yerlesim.json'a yazilir
# (arayuzde gorunmez sicak nokta), (2) hareketli kisimlar icin ayni kamerayla, yalniz degisen bolgeden kucuk yamalar cizilir.
# Her kare icin uc dosya: e_<kod>_<k>.png (opak yama, kenarlari yumusak saydam: tabana dikissiz oturur) ve yamada boyanabilir
# piksel varsa e_<kod>_<k>_ana.png / _ikincil.png (gri tonlu katman; arayuz sirket rengiyle boyar). Arayuzde sira: sahne,
# katmanlar, yama, yamanin katmanlari: hareket eden parca boyali parcanin onunden gecse de dogru gorunur.
# tur: 'dizi' (kareler oynar, tabana doner) | 'anahtar' (tikla: yama kalir; tekrar tikla: kalkar. kare > 1 ise kareler
# ileri oynar ve son karede kalir, tekrar tiklayinca geri oynar: dizustu kapagi) | 'saat' (ibresiz kadran yamasi hep durur,
# ibreleri arayuz cizer).
# dogrudan: kareler tabanla AYNI kosulda cizilir (toz hacmi acik, tam ornek) ve degisen piksellerde kare dogrudan kullanilir
# (fark yontemi buyuk degisimde, ekranin sonmesi gibi, tabanla kare arasindaki toz / isik farkini hayalet olarak birakiyordu).
# u229: pedal, zil ve mont da dogrudan (pedal cevrilince eski krank / pedal hayalet gibi kaliyordu).
MONT_ACI = (0.0, 1.4, 1.8, 0.7, -0.8, -0.5)          # derece; kare 0 = taban (u209: mont yalniz hafifce kipirdar)
ETKILESIM = [
    dict(kod='pedal', tur='dizi', kare=9, fps=26, tekrar=3, ses='pedal', pay=14, dogrudan=True),
    dict(kod='zil', tur='dizi', kare=3, fps=28, tekrar=2, ses='zil', pay=12, en_az=30, dogrudan=True),
    dict(kod='mont', tur='dizi', kare=5, fps=22, tekrar=1, ses='mont', pay=10, dogrudan=True),
    dict(kod='lamba', tur='anahtar', kare=1, fps=1, tekrar=1, ses='tik', pay=16,
         ek=((-2.02, -0.02, 1.52), (-0.98, -0.02, 1.52), (-2.02, -0.72, 0.70), (-0.98, -0.72, 0.70))),     # isik havuzu: masa ve arkasindaki pano
    dict(kod='dizustu', tur='anahtar', kare=DIZUSTU_KARE, fps=40, tekrar=1, ses='kapak', pay=14, dogrudan=True),   # 7 kare / 40 fps = 0.18 sn (16 fps = 0.44 sn agir kaliyordu)
    dict(kod='saat', tur='saat', kare=1, fps=1, tekrar=1, ses='saat', pay=6, dogrudan=True),
]


def poz(kod, i):
    """Etkilesimin i. karesinin durusu (0 = taban: sahne.png'deki hal)."""
    if kod == 'pedal':
        a = 2 * math.pi * i / 10.0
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
            sicak = resim_kutusu(obs)
            if sicak is None:
                continue
            b = list(resim_kutusu(obs, e.get('ek', ())))
            for i in range(1, e['kare'] + 1):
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
        if os.path.exists(hedef):
            os.remove(hedef)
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
            for h in HACIM:
                h.hide_render = not dog
            o = int(ornek_tam or ornek) if dog else ornek
            try:
                for i in range(0, d['kare'] + 1):
                    poz(kod, i)
                    ciz(kare_yolu(kod, i), px_x, px_y, o, d['yama'])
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
            taban = _kirp(sahne, d['yama'], h_tam)
            k0 = _oku(kare_yolu(kod, 0))
            for i in range(1, d['kare'] + 1):
                ki = _oku(kare_yolu(kod, i))
                hh, ww = min(taban.shape[0], k0.shape[0], ki.shape[0]), min(taban.shape[1], k0.shape[1], ki.shape[1])
                renk = np.clip(taban[:hh, :ww, :3] + (ki[:hh, :ww, :3] - k0[:hh, :ww, :3]), 0.0, 1.0)
                if d.get('dogrudan'):
                    w = degisen_agirlik(ki[:hh, :ww, :3], k0[:hh, :ww, :3])[:, :, None]
                    renk = renk * (1.0 - w) + np.clip(ki[:hh, :ww, :3], 0.0, 1.0) * w
                toplam += yama_yaz(renk, os.path.join(CIKTI, "e_%s_%d.png" % (kod, i)))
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


YERLESIM_SURUM = 3
YERLESIM_ACIKLAMA = (
    "Kurulum sahnesi yerlesimi. Tools/Blender/kurulum_sahne.py YAZAR (elle degistirme), UiKurulumSahne.cs okur. "
    "Koordinatlar sahne.png'ye gore 0-1 (x saga, y asagi; sol ust 0,0). tabela: sirket adinin yazildigi levha. "
    "katmanlar: sirket rengine boyanan saydam PNG'ler (katman_<kod>.png; renk 0 = ana, 1 = ikincil). "
    "hizaX / hizaY: pencere orani resimden farkliyken tasan kismin ne kadari soldan / ustten kirpilir (0-1). "
    "etkilesimler: tiklanabilir nesneler. x0..y1 sicak nokta; kx0..ky1 karelerin (e_<kod>_<k>.png, varsa _ana / _ikincil) "
    "yeri; tur dizi | anahtar | saat; saat icin cx, cy merkez ve r yaricap (resim genisliginin orani). toz: gunes huzmesi alani. "
    "armalar: basili armalar (canta on / yan, mont gogsu); arayuz sirketin simgesini / harfini yazar: cx, cy merkez, ux, uy "
    "merkezden sag kenar ortasina, vx, vy merkezden alt kenar ortasina (0-1; x genislige, y yukseklige gore), r, g, b armanin "
    "isigi (ikincil katmanin parlakligi; simge rengi bununla carpilir). yazilar: sirket adinin kumasa basildigi duz bolgeler "
    "(canta on cebi ve sag yani, mont gogsu); ayni alanlar + oran (bolgenin eni / boyu, metre); r, g, b kumasin (ana katman) isigi. "
    "Arayuz kameraya cok yan duran bolgedeki adi gostermez.")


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
        x0, y0, x1, y1 = d['yama']
        e = {"kod": d['kod'], "tur": d['tur'], "kare": int(d['kare']), "fps": float(d['fps']), "tekrar": int(d['tekrar']), "ses": d['ses'],
             "x0": round(d['sicak'][0], 5), "y0": round(d['sicak'][1], 5), "x1": round(d['sicak'][2], 5), "y1": round(d['sicak'][3], 5),
             "kx0": round(x0 / float(px_x), 5), "ky0": round(y0 / float(px_y), 5), "kx1": round(x1 / float(px_x), 5), "ky1": round(y1 / float(px_y), 5),
             "ana": bool(d.get('ana')), "ikincil": bool(d.get('ikincil')), "cx": 0.0, "cy": 0.0, "r": 0.0}
        if d['tur'] == 'saat':
            cu, cv = resimde(SAAT_X, SAAT_YUZ_Y, SAAT_Z)
            e["cx"], e["cy"], e["r"] = round(cu, 5), round(cv, 5), round(SAAT_R / (TW * (SAAT_YUZ_Y - KAM_Y)), 5)
        veri["etkilesimler"].append(e)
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


def ana():
    global SC, ROOT, TH
    os.makedirs(OUT_DIR, exist_ok=True)
    ayar_oku()
    os.makedirs(CIKTI, exist_ok=True)
    secim = set(s.strip() for s in os.environ.get("KURYE_HUD_SADECE", "").split(",") if s.strip())
    # KURYE_KURULUM_SADECE=yerlesim: render yok; yalniz aski ve canta kurulur, yerlesim.json'un armalar / yazilar dizileri yazilir
    yalniz_yerlesim = "yerlesim" in set(s.strip() for s in os.environ.get("KURYE_KURULUM_SADECE", "").split(",") if s.strip())
    px_x, px_y, ornek = int(AYAR['genislik']), int(AYAR['yukseklik']), int(AYAR['ornek'])
    if "hizli" in secim:
        px_x, px_y, ornek = px_x // 2, px_y // 2, max(16, ornek // 6)
    TH = TW * float(px_y) / float(px_x)
    log("blender", bpy.app.version_string, "ayar", AYAR, "secim", sorted(secim), "boy", px_x, px_y, "ornek", ornek,
        "YALNIZ YERLESIM (render yok)" if yalniz_yerlesim else "")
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
        log("kuruldu: %d nesne (ana %d, ikincil %d) %.1fs" % (len(OBJS), len(ANA), len(IKINCIL), time.time() - t1))

        # 1) sahne (opak; toz hacmi yalniz burada) ve etkilesim karelerinin opak yamalari (tozsuz, daha az ornek, yalniz degisen bolge)
        sahne_yol = os.path.join(CIKTI, "sahne.png")
        ciz(sahne_yol, px_x, px_y, ornek)
        mb = os.path.getsize(sahne_yol) / 1048576.0
        log("sahne.png %.1f MB, %.0f sn" % (mb, time.time() - t1) + ("  UYARI: 10 MB'tan buyuk, cfg.json'da boyu kucult" if mb > 10 else ""))
        t2 = time.time()
        alanlar = [] if "karesiz" in secim else etkilesim_alanlari(px_x, px_y)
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
        maske_ciz(maske_yol, px_x, px_y)
        m_ana, m_iki = maske_oku(maske_yol)
        katmanlar = []
        for kod, renk, alfa in (("ana", 0, m_ana), ("ikincil", 1, m_iki)):
            try:
                katmanlar.append((kod, renk, katman_yaz(sahne, alfa, os.path.join(CIKTI, "katman_%s.png" % kod))))
            except Exception:
                log("HATA katman", kod, "\n" + traceback.format_exc())
        bayt = etkilesim_yamalari_yaz(alanlar, sahne, m_ana, m_iki, px_x, px_y)
        log("etkilesim yamalari toplam %.2f MB, maskeler ve yamalar %.0f sn" % (bayt / 1048576.0, time.time() - t2) + ("  UYARI: 6 MB'tan buyuk" if bayt > 6 * 1048576 else ""))
        yerlesim_yaz(px_x, px_y, katmanlar, alanlar, sahne)
        log("ok kurulum sahnesi %.1fs" % (time.time() - t1))
    finally:
        temizle()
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
