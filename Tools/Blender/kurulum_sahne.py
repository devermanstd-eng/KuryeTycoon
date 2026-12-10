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
  ikincil : mont seritleri / yakasi / gogus armasi, canta kapagi ve armasi, bisiklet catali ve camurluklari, tabela cizgisi

Ciktilar (Resources/UI/Kurulum/):
  sahne.png            opak, genislik x yukseklik (AYAR; varsayilan 1920 x 1080)
  katman_ana.png       saydam, kirpilmis (yeri yerlesim.json > katmanlar)
  katman_ikincil.png   saydam, kirpilmis
  yerlesim.json        BU BETIK YAZAR: resim boyu, tabelanin ve katmanlarin resimdeki yeri (0-1; x saga, y asagi), "cover" hizasi.
                       UiKurulumSahne.cs okur. Elle degistirme; sahneyi degistirip yeniden uret.
Ayar: ~/FoxCourier/hud_icons_final/kurulum_sahne/cfg.json (AYAR anahtarlari; ornek: {"pozlama": 0.3, "gunes": 5.0, "ornek": 128}).
Hizli deneme: KURYE_HUD_SADECE=hizli (yari boy, az ornek).
"""
import os

_kok = os.environ.get("KURYE_TYCOON_KOK", "")
_hud = os.path.join(_kok, "Tools", "Blender", "hud_simgeler.py") if _kok else "hud_simgeler.py"
HUD_SIMGE_KUTUPHANE = True
exec(open(_hud, encoding="utf-8").read())
import random

OUT_DIR = os.path.join(os.path.expanduser("~"), "FoxCourier", "hud_icons_final", "kurulum_sahne")
CIKTI = os.path.join(_kok, "Resources", "UI", "Kurulum") if _kok else OUT_DIR

AYAR = dict(genislik=1920, yukseklik=1080, ornek=256, ornek_maske=64, pozlama=0.35, png_sikistirma=90,
            gunes=6.0,        # sabah gunesi (W/m2)
            gok=0.6,          # kapidan giren gok isigi (dunya arka plani)
            kapi=60.0,        # kapidaki yumusak soguk dolgu (alan isigi, W)
            ampul=40.0,       # tavandan sarkan ampul (W; tabela ve masa)
            masa_lambasi=5.0, # masa lambasi (W)
            dolgu=25.0,       # kamera tarafindan cok hafif dolgu (W; sag taraf simsiyah kalmasin)
            fstop=2.0, odak=6.0,
            katman_kazanc=1.6)   # boyanabilir katmanin parlakligi en cok bu kadar yukseltilir (renkler canli ciksin)

# Kamera: (0, KAM_Y, KAM_Z), +Y'ye dik bakar. TW: yatay tanjant genisligi; A_UST: resmin ust kenarinin egimi (yukari +).
KAM_Y, KAM_Z = -6.5, 1.5
TW, A_UST = 0.985, 0.20
TH = TW * 9.0 / 16.0

# Tabela (arka duvarda, yuzu y = TABELA_Y): Unity sirket adini bu dikdortgene yazar.
TABELA = dict(x0=-2.0, x1=-0.3, z0=1.60, z1=2.05)
TABELA_Y = -0.045

ANA, IKINCIL = [], []     # boyanabilir nesneler (katmanlar)
EKSTRA = []               # OBJS disinda olusturulanlar (bos nesne)
ISIKLAR = []


def ayar_oku():
    cp = os.path.join(OUT_DIR, "cfg.json")
    if os.path.exists(cp):
        with open(cp, encoding="utf-8") as fh:
            AYAR.update(json.load(fh))


def resimde(x, y, z):
    """Dunya noktasi -> resim koordinati (u saga, v asagi, 0-1)."""
    t = y - KAM_Y
    return (0.5 + x / (TW * t), (A_UST - (z - KAM_Z) / t) / TH)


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


def beton():
    """Garaj zemini: perdahli beton. Buyuk lekeler (yag, nem), ince gozenek, parlakligi degisen yuzey."""
    def kur(nt, b, col):
        v = _koord(nt, (1.0, 1.0, 1.0), rastgele=False)
        leke = _aralik(nt, _gurultu(nt, v, 0.9, 6.0, 0.62, 0.4), 0.32, 0.68, 0.0, 1.0)
        ince = _gurultu(nt, v, 34.0, 3.0, 0.6)
        renk = _karistir(nt, leke, _ton(col, 0.70), _ton(col, 1.10))
        renk = _karistir(nt, _aralik(nt, ince, 0.35, 0.75, 0.0, 0.35), renk, _ton(col, 0.62))
        yag = _aralik(nt, _gurultu(nt, v, 0.45, 3.0, 0.5), 0.62, 0.70, 0.0, 0.55)
        renk = _karistir(nt, yag, renk, _ton(col, 0.34))
        _bag(nt, renk, b.inputs["Base Color"])
        pz = _aralik(nt, leke, 0.0, 1.0, 0.42, 0.78)
        _bag(nt, _islem(nt, 'SUBTRACT', pz, _islem(nt, 'MULTIPLY', yag, 0.35)), b.inputs["Roughness"])
        _kabartma(nt, b, _islem(nt, 'ADD', ince, _islem(nt, 'MULTIPLY', _gurultu(nt, v, 240.0, 1.0, 0.5), 0.5)), 0.18, 0.003)
    return _mat(('beton',), "Ks_beton", '#8C8780', 0.65, kur, yansima=0.4)


def siva(renk='#C9BEAA', leke=1.0):
    """Eski boyali siva duvar: ton lekeleri, rulo izi kabartmasi, yer yer kirlenme."""
    def kur(nt, b, col):
        v = _koord(nt, (1.0, 1.0, 1.0), rastgele=False)
        buyuk = _aralik(nt, _gurultu(nt, v, 0.7, 5.0, 0.6, 0.6), 0.3, 0.7, 0.0, 1.0)
        renk_s = _karistir(nt, buyuk, _ton(col, 1.0 - 0.22 * leke), _ton(col, 1.05))
        kir = _aralik(nt, _gurultu(nt, v, 3.5, 4.0, 0.65), 0.58, 0.78, 0.0, 0.5 * leke)
        renk_s = _karistir(nt, kir, renk_s, _ton(col, 0.55))
        _bag(nt, renk_s, b.inputs["Base Color"])
        _kabartma(nt, b, _islem(nt, 'ADD', _gurultu(nt, v, 60.0, 3.0, 0.6), _islem(nt, 'MULTIPLY', buyuk, 0.6)), 0.22, 0.004)
    return _mat(('siva', renk, leke), "Ks_siva", renk, 0.88, kur, yansima=0.25)


def ahsap(koyu='#3A2414', acik='#7A5230', puruz=0.5, yon='X', olcek=10.0, cila=0.1):
    """Damarli ahsap (uzatilmis halka dokusu + lif); yon: damarin uzandigi yerel eksen. olcek metre icin ~10."""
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
        _bag(nt, renk_s, b.inputs["Base Color"])
        _bag(nt, _aralik(nt, lif, 0.3, 0.7, puruz * 0.85, min(1.0, puruz * 1.3)), b.inputs["Roughness"])
        _kabartma(nt, b, _islem(nt, 'ADD', _islem(nt, 'MULTIPLY', halka, 0.5), lif), 0.2, 0.002)
    return _mat(('ahsap', koyu, acik, puruz, yon, olcek, cila), "Ks_ahsap", koyu, puruz, kur, kaplama=cila)


def metal(renk='#8A8D92', puruz=0.38, leke=1.0):
    """Boyasiz / galvaniz metal: hafif lekeli ton ve puruzluluk, ince cizik kabartmasi."""
    def kur(nt, b, col):
        v = _koord(nt, (1.0, 1.0, 1.0))
        g = _aralik(nt, _gurultu(nt, v, 9.0, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0)
        _bag(nt, _karistir(nt, g, _ton(col, 1.0 - 0.25 * leke), _ton(col, 1.08)), b.inputs["Base Color"])
        _bag(nt, _aralik(nt, g, 0.0, 1.0, puruz * 0.75, min(1.0, puruz * 1.35)), b.inputs["Roughness"])
        _kabartma(nt, b, _gurultu(nt, _koord(nt, (4.0, 300.0, 300.0), rastgele=False), 1.0, 2.0, 0.6), 0.05, 0.001)
    return _mat(('metal', renk, puruz, leke), "Ks_metal", renk, puruz, kur, metalik=1.0)


def plastik(renk, puruz=0.4, kaplama=0.0):
    def kur(nt, b, col):
        v = _koord(nt, (1.0, 1.0, 1.0))
        g = _gurultu(nt, v, 40.0, 3.0, 0.5)
        _bag(nt, _karistir(nt, _aralik(nt, g, 0.3, 0.7, 0.0, 1.0), _ton(col, 0.92), _ton(col, 1.05)), b.inputs["Base Color"])
        _bag(nt, _aralik(nt, g, 0.3, 0.7, puruz * 0.85, min(1.0, puruz * 1.15)), b.inputs["Roughness"])
    return _mat(('plastik', renk, puruz, kaplama), "Ks_plastik", renk, puruz, kur, kaplama=kaplama)


def kaucuk():
    """Lastik / tutamak: mat siyah, ince tozlu doku."""
    def kur(nt, b, col):
        v = _koord(nt, (1.0, 1.0, 1.0))
        toz = _aralik(nt, _gurultu(nt, v, 25.0, 4.0, 0.6), 0.45, 0.8, 0.0, 0.5)
        _bag(nt, _karistir(nt, toz, col, (0.10, 0.09, 0.08)), b.inputs["Base Color"])
        _kabartma(nt, b, _gurultu(nt, v, 180.0, 1.0, 0.5), 0.08, 0.001)
    return _mat(('kaucuk',), "Ks_kaucuk", '#151515', 0.78, kur, yansima=0.3)


def kumas(renk, puruz=0.85, orgu=380.0, kirisik=0.5):
    """Dokuma kumas: iki yonlu orgu kabartmasi, yumusak kirisiklik (dusuk frekansli kabartma), hafif sheen."""
    def kur(nt, b, col):
        v = _koord(nt, (1.0, 1.0, 1.0), rastgele=False)
        w1 = _d(nt, "ShaderNodeTexWave", {"Scale": orgu, "Distortion": 0.0}, wave_type='BANDS', bands_direction='X')
        w2 = _d(nt, "ShaderNodeTexWave", {"Scale": orgu, "Distortion": 0.0}, wave_type='BANDS', bands_direction='Z')
        _bag(nt, v, w1.inputs["Vector"])
        _bag(nt, v, w2.inputs["Vector"])
        doku = _islem(nt, 'MULTIPLY', w1.outputs["Fac"], w2.outputs["Fac"])
        vr = _koord(nt, (1.0, 1.0, 1.0))
        ton = _aralik(nt, _gurultu(nt, vr, 14.0, 3.0, 0.5), 0.3, 0.7, 0.0, 1.0)
        _bag(nt, _karistir(nt, ton, _ton(col, 0.88), _ton(col, 1.04)), b.inputs["Base Color"])
        kir = _gurultu(nt, _koord(nt, (1.0, 1.0, 0.45)), 9.0, 2.0, 0.45, 1.2)
        yuk = _islem(nt, 'ADD', _islem(nt, 'MULTIPLY', doku, 0.12), _islem(nt, 'MULTIPLY', kir, kirisik * 6.0))
        _kabartma(nt, b, yuk, 0.55, 0.003)
    return _mat(('kumas', renk, puruz, orgu, kirisik), "Ks_kumas", renk, puruz, kur, yansima=0.25, sheen=0.5)


def kagit(renk='#F2EDE0', puruz=0.85):
    def kur(nt, b, col):
        v = _koord(nt, (1.0, 1.0, 1.0))
        renk_s = _karistir(nt, _aralik(nt, _gurultu(nt, v, 30.0, 3.0, 0.5), 0.3, 0.7, 0.0, 1.0), _ton(col, 0.92), col)
        _bag(nt, renk_s, b.inputs["Base Color"])
        _kabartma(nt, b, _gurultu(nt, v, 900.0, 2.0, 0.6), 0.04, 0.0005)
    return _mat(('kagit', renk, puruz), "Ks_kagit", renk, puruz, kur, yansima=0.3)


def mantar():
    """Mantar pano: acik / koyu taneler (Voronoi), mat ve gozenekli."""
    def kur(nt, b, col):
        v = _koord(nt, (1.0, 1.0, 1.0), rastgele=False)
        vr = _d(nt, "ShaderNodeTexVoronoi", {"Scale": 260.0, "Randomness": 1.0})
        _bag(nt, v, vr.inputs["Vector"])
        tane = vr.outputs["Distance"]
        ton = _aralik(nt, _gurultu(nt, v, 90.0, 3.0, 0.6), 0.3, 0.7, 0.0, 1.0)
        renk_s = _karistir(nt, ton, _ton(col, 0.72), _ton(col, 1.15))
        renk_s = _karistir(nt, _aralik(nt, tane, 0.0, 0.45, 0.45, 0.0), renk_s, _ton(col, 0.5))
        _bag(nt, renk_s, b.inputs["Base Color"])
        _kabartma(nt, b, tane, 0.3, 0.001)
    return _mat(('mantar',), "Ks_mantar", '#B98A55', 0.92, kur, yansima=0.2)


def karton(renk='#B48A58'):
    """Oluklu mukavva koli: kraft tonu, ince oluk cizgileri, hafif lekeler."""
    def kur(nt, b, col):
        v = _koord(nt, (1.0, 1.0, 1.0))
        g = _aralik(nt, _gurultu(nt, v, 6.0, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0)
        _bag(nt, _karistir(nt, g, _ton(col, 0.82), _ton(col, 1.08)), b.inputs["Base Color"])
        w = _d(nt, "ShaderNodeTexWave", {"Scale": 160.0, "Distortion": 0.4}, wave_type='BANDS', bands_direction='Z')
        _bag(nt, _koord(nt, (1.0, 1.0, 1.0), rastgele=False), w.inputs["Vector"])
        _kabartma(nt, b, w.outputs["Fac"], 0.06, 0.0008)
    return _mat(('karton', renk), "Ks_karton", renk, 0.86, kur, yansima=0.25)


def harita_kagidi():
    """Sehir haritasi (duvarda asili, yerel x-z duzleminde): yapi adalari (Brick), ana caddeler, parklar, kivrilan nehir."""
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
        ada = _d(nt, "ShaderNodeTexBrick", {"Color1": (*hx('#E6DCC6'), 1), "Color2": (*hx('#D8CCB2'), 1), "Mortar": (*hx('#FBF8EF'), 1),
                                            "Scale": 26.0, "Mortar Size": 0.05, "Mortar Smooth": 0.1, "Bias": 0.0,
                                            "Brick Width": 0.8, "Row Height": 0.55})
        _bag(nt, v, ada.inputs["Vector"])
        renk_s = ada.outputs["Color"]
        park = _aralik(nt, _gurultu(nt, v0, 7.0, 2.0, 0.5), 0.63, 0.66, 0.0, 0.85)
        renk_s = _karistir(nt, park, renk_s, hx('#B9D3A0'))
        cadde = _d(nt, "ShaderNodeTexBrick", {"Scale": 6.5, "Mortar Size": 0.035, "Mortar Smooth": 0.05, "Bias": 0.0,
                                              "Brick Width": 0.9, "Row Height": 0.7})
        _bag(nt, v, cadde.inputs["Vector"])
        renk_s = _karistir(nt, cadde.outputs["Fac"], renk_s, hx('#F3CF6E'))
        n2 = _gurultu(nt, v0, 2.2, 1.0, 0.4)
        nehir = _islem(nt, 'LESS_THAN', _islem(nt, 'ABSOLUTE', _islem(nt, 'SUBTRACT', n2, 0.5)), 0.022)
        renk_s = _karistir(nt, nehir, renk_s, hx('#8DB6DA'))
        _bag(nt, renk_s, b.inputs["Base Color"])
    return _mat(('harita',), "Ks_harita", '#E6DCC6', 0.8, kur, yansima=0.3)


def boyanir(tur):
    """Sirket rengine boyanacak parca: NOTR acik gri (Unity katmani renkle carpar). tur: 'kumas' | 'parlak' | 'mat'."""
    gri = (0.62, 0.62, 0.62)
    if tur == 'kumas':
        return kumas(gri, 0.82, 380.0, 0.6)
    if tur == 'parlak':
        def kur(nt, b, col):
            _kabartma(nt, b, _gurultu(nt, _koord(nt, (1.0, 1.0, 1.0)), 60.0, 2.0, 0.5), 0.02, 0.0005)
        return _mat(('boya', 'parlak'), "Ks_boya_parlak", gri, 0.28, kur, kaplama=0.5)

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


# ------------------------------------------------------------------ oda
def oda_ciz():
    """Garaj: beton zemin (derzli), sivali duvarlar (altta koyu yagli boya kusak), sol duvarda acik kapi (gunes buradan girer),
    tavan ve arka duvar (isik sizmasin, yansima olsun), duvarda elektrik borusu ve buat."""
    bt, sv = beton(), siva()
    kutu(-7.0, 6.0, -9.5, 0.3, -0.25, 0.0, bt, bevel=0.0)
    for y in (-2.05, -4.6):                                   # derzler
        kutu(-3.6, 4.2, y - 0.006, y + 0.006, -0.002, 0.0006, duz('#3E3B37', 0.9), bevel=0.0)
    for x in (-0.85, 1.9):
        kutu(x - 0.006, x + 0.006, -9.0, 0.0, -0.002, 0.0006, duz('#3E3B37', 0.9), bevel=0.0)
    # tavan ve duvarlar kapinin disina tasmaz (x < -3.78 acik hava: gunes kapiya engelsiz ulasir)
    kutu(-3.78, 4.4, 0.0, 0.3, 0.0, 3.2, sv, bevel=0.0)                    # arka duvar (yuzu y = 0)
    kutu(-3.78, 4.4, -9.5, 0.3, 3.0, 3.2, siva('#D6D0C4', 0.5), bevel=0.0)  # tavan
    kutu(-3.78, 4.4, -9.5, -9.2, 0.0, 3.2, sv, bevel=0.0)                   # kameranin arkasindaki duvar
    kutu(4.2, 4.4, -9.5, 0.3, 0.0, 3.2, sv, bevel=0.0)                     # sag duvar
    # sol duvar: kapi boslugu y -4.6 .. -0.35, z 0 .. 2.35
    kutu(-3.78, -3.6, -0.35, 0.3, 0.0, 3.2, sv, bevel=0.0)
    kutu(-3.78, -3.6, -9.5, -4.6, 0.0, 3.2, sv, bevel=0.0)
    kutu(-3.78, -3.6, -4.6, -0.35, 2.35, 3.2, sv, bevel=0.0)
    # yagli boya kusak ve ustundeki cizgi
    kutu(-3.6, 4.2, -0.004, 0.0, 0.0, 1.0, siva('#55655F', 0.8), bevel=0.0)
    kutu(-3.6, 4.2, -0.006, 0.0, 1.0, 1.035, siva('#34403C', 0.6), bevel=0.0)
    kutu(-3.6, 4.2, -0.02, 0.0, 0.0, 0.09, duz('#2B2A28', 0.7), bevel=0.003)    # supurgelik
    # elektrik borusu, buat ve anahtar (sagda, formun arkasinda)
    gal = metal('#9A9DA1', 0.45)
    boru((-3.6, -0.03, 2.52), (4.2, -0.03, 2.52), 0.011, gal, segs=14)
    for x in (-3.1, -1.6, 0.0, 1.6, 3.2):
        kutu(x - 0.012, x + 0.012, -0.045, 0.0, 2.50, 2.54, gal, bevel=0.002)
    kutu(0.42, 0.52, -0.05, 0.0, 2.47, 2.57, plastik('#D8D4CA', 0.5), bevel=0.006)
    boru((0.47, -0.03, 2.47), (0.47, -0.03, 1.33), 0.009, gal, segs=14)
    kutu(0.42, 0.52, -0.035, 0.0, 1.22, 1.33, plastik('#E4E0D6', 0.45), bevel=0.006)
    kutu(0.455, 0.485, -0.042, -0.03, 1.25, 1.30, plastik('#F4F1EA', 0.35), bevel=0.003)


# ------------------------------------------------------------------ tabela
def tabela_ciz():
    """Sirket tabelasi: boyali levha (ANA renk; yazi ve logo Unity'den), kenarinda ince cizgi (IKINCIL), dort vida, iki aski."""
    T = TABELA
    w, h = T['x1'] - T['x0'], T['z1'] - T['z0']
    cx, cz = (T['x0'] + T['x1']) / 2, (T['z0'] + T['z1']) / 2
    d = 0.028
    ana_boya(prism(yuvarlak_dikdortgen(w, h, 0.03), d, boyanir('mat'), loc=(cx, TABELA_Y + d / 2, cz), bevel=0.004))
    iki_boya(ring_prism(yuvarlak_dikdortgen(w - 0.07, h - 0.07, 0.022), yuvarlak_dikdortgen(w - 0.094, h - 0.094, 0.012), 0.004,
                        boyanir('mat'), loc=(cx, TABELA_Y - 0.001, cz), bevel=0.0))
    vida = metal('#B9A56A', 0.35)
    for sx in (-1, 1):
        for sz in (-1, 1):
            cyl(0.009, 0.006, vida, (cx + sx * (w / 2 - 0.02), TABELA_Y - 0.002, cz + sz * (h / 2 - 0.02)), axis='Y', bevel=0.002, segs=16)
        kutu(cx + sx * 0.55 - 0.015, cx + sx * 0.55 + 0.015, TABELA_Y + d, 0.0, T['z1'] - 0.02, T['z1'] + 0.05, metal('#55585C', 0.5), bevel=0.003)


# ------------------------------------------------------------------ masa ve ustundekiler
def masa_ciz():
    """Eski ahsap masa (x -1.9 .. -0.5, duvara dayali): tabla, bacaklar, sagda uc cekmeceli dolap; ustunde masa lambasi,
    dizustu (ekraninda kurye uygulamasi), kupa, fis destesi ve kalem, telefon, bozuk paralar ve banknotlar ("cebindeki 16 EUR")."""
    x0, x1, y0, y1, zt = -1.9, -0.5, -0.68, -0.03, 0.76
    tabla = ahsap('#3B2413', '#7B4F2A', 0.5, 'X', 9.0, 0.15)
    govde = ahsap('#33200F', '#6A4424', 0.6, 'Z', 9.0, 0.05)
    kutu(x0 - 0.03, x1 + 0.03, y0 - 0.03, y1, zt - 0.04, zt, tabla, bevel=0.006, seg=3)
    kutu(x0, x1, y0, y0 + 0.02, zt - 0.14, zt - 0.04, govde, bevel=0.003)                 # on etek
    for x in (x0 + 0.03, x1 - 0.48):
        for y in (y0 + 0.03, y1 - 0.05):
            kutu(x - 0.025, x + 0.025, y - 0.025, y + 0.025, 0.0, zt - 0.04, govde, bevel=0.004)
    # cekmece dolabi
    cx0, cx1 = x1 - 0.44, x1
    kutu(cx0, cx1, y0 + 0.01, y1 - 0.02, 0.06, zt - 0.04, govde, bevel=0.004)
    for i in range(3):
        z0 = 0.09 + i * 0.205
        kutu(cx0 + 0.02, cx1 - 0.02, y0 - 0.006, y0 + 0.02, z0, z0 + 0.19, tabla, bevel=0.004)
        boru(((cx0 + cx1) / 2 - 0.05, y0 - 0.022, z0 + 0.12), ((cx0 + cx1) / 2 + 0.05, y0 - 0.022, z0 + 0.12), 0.006, metal('#A99A6C', 0.4), bevel=0.003, segs=12)
    # masa lambasi (solda)
    lx, ly = -1.74, -0.22
    koyu_m = metal('#2F3A36', 0.4)
    cyl(0.075, 0.018, koyu_m, (lx, ly, zt + 0.009), bevel=0.005, segs=32)
    boru((lx, ly, zt + 0.018), (lx - 0.03, ly + 0.05, zt + 0.30), 0.007, metal('#B8B2A2', 0.3), segs=12)
    boru((lx - 0.03, ly + 0.05, zt + 0.30), (lx + 0.13, ly - 0.06, zt + 0.40), 0.007, metal('#B8B2A2', 0.3), segs=12)
    sph(0.014, koyu_m, (lx - 0.03, ly + 0.05, zt + 0.30))
    boru((lx + 0.11, ly - 0.05, zt + 0.42), (lx + 0.19, ly - 0.10, zt + 0.33), 0.035, koyu_m, bevel=0.004, segs=28, r2=0.075)
    # ampul ve isik abajurun genis agzinin hemen disinda (abajur dolu bir koni: icinde kalsa isik cikmaz)
    sph(0.022, isikli('#FFE2B0', 14.0), (lx + 0.197, ly - 0.105, zt + 0.322))
    isik('SPOT', "Ks_masa_lambasi", (lx + 0.215, ly - 0.115, zt + 0.30), (lx + 0.46, ly - 0.27, zt), AYAR['masa_lambasi'], (1.0, 0.78, 0.52),
         spot_size=math.radians(110), spot_blend=0.6, shadow_soft_size=0.03)
    # dizustu (ekran kameraya / oyuncuya bakar)
    px, py = -1.22, -0.34
    gum = metal('#9FA3A8', 0.35)
    kutu(px - 0.16, px + 0.16, py - 0.11, py + 0.11, zt, zt + 0.014, gum, bevel=0.004)
    kutu(px - 0.14, px + 0.14, py - 0.085, py + 0.045, zt + 0.014, zt + 0.0155, plastik('#22252B', 0.5), bevel=0.0)   # klavye
    kok_ac("Ks_ekran", (px, py + 0.115, zt + 0.012), (math.radians(-14), 0, 0))
    box((0.32, 0.008, 0.215), gum, (0, 0, 0.1075), bevel=0.003)
    box((0.30, 0.002, 0.195), isikli('#131C2C', 0.6), (0, -0.005, 0.1075), bevel=0.0)
    box((0.30, 0.002, 0.028), isikli('#E8731C', 1.6), (0, -0.0062, 0.19), bevel=0.0)
    for i in range(3):
        box((0.13, 0.002, 0.036), isikli('#E9E2D2', 1.1), (-0.075, -0.0062, 0.148 - i * 0.046), bevel=0.0)
    box((0.13, 0.002, 0.125), isikli('#3C6E8F', 0.9), (0.075, -0.0062, 0.103), bevel=0.0)                              # harita
    box((0.05, 0.002, 0.016), isikli('#39B25A', 1.6), (-0.115, -0.0062, 0.02), bevel=0.0)
    kok_kapat()
    # kupa
    kx, ky = -1.52, -0.45
    sr = _mat(('seramik',), "Ks_seramik", '#E9E3D5', 0.15, None, kaplama=0.8)
    prof = [(0.0, 0.010), (0.030, 0.011), (0.036, 0.017), (0.037, 0.088), (0.038, 0.094), (0.040, 0.095), (0.0415, 0.090),
            (0.0415, 0.009), (0.040, 0.003), (0.037, 0.0), (0.0, 0.0)]
    lathe(prof, sr, (kx, ky, zt), sub=1, segs=48)
    cyl(0.0365, 0.002, _mat(('kahve',), "Ks_kahve", '#2B160A', 0.08, None, kaplama=1.0), (kx, ky, zt + 0.078), bevel=0.0, segs=40)
    torus(0.021, 0.006, sr, (kx - 0.055, ky, zt + 0.052), axis='Y', rz=0.004, seg=32, rseg=12)
    # fis destesi, kalem, telefon
    for i, (dx, dy, rz) in enumerate(((0.0, 0.0, 0.10), (0.012, -0.008, -0.06), (-0.006, 0.006, 0.22))):
        box((0.15, 0.21, 0.0012), kagit('#F2EDE0' if i != 1 else '#F6E7B0'), (-0.88 + dx, -0.40 + dy, zt + 0.001 + i * 0.0013), rot=(0, 0, rz), bevel=0.0)
    for i in range(6):
        box((0.10 - (i % 3) * 0.02, 0.006, 0.0004), duz('#6E6F78', 0.8), (-0.885, -0.33 - i * 0.022, zt + 0.0052), rot=(0, 0, 0.22), bevel=0.0)
    boru((-0.80, -0.50, zt + 0.011), (-0.69, -0.42, zt + 0.011), 0.0038, plastik('#F2B705', 0.3, 0.6), segs=6)
    boru((-0.69, -0.42, zt + 0.011), (-0.676, -0.41, zt + 0.011), 0.0036, ahsap('#C89A6A', '#E3C29A', 0.6, 'X', 40.0, 0.0), segs=6, r2=0.0006)
    kutu(-1.02, -0.948, -0.60, -0.45, zt, zt + 0.008, metal('#30333A', 0.3), bevel=0.003)
    kutu(-1.016, -0.952, -0.596, -0.454, zt + 0.008, zt + 0.0088, _mat(('cam',), "Ks_cam", '#06070A', 0.08, None, kaplama=1.0), bevel=0.0)
    # bozuk paralar ve banknotlar: cebindeki 16 EUR
    au, gm = metal('#D8B45A', 0.3, 0.5), metal('#C5C8CE', 0.3, 0.5)
    for i, (dx, dy, mt, r) in enumerate(((0.0, 0.0, au, 0.0125), (0.0, 0.0, au, 0.0125), (0.001, 0.001, gm, 0.0116), (0.034, 0.012, au, 0.0125),
                                         (0.022, -0.03, gm, 0.0116), (-0.03, -0.018, au, 0.011))):
        z = zt + 0.0011 + (i * 0.0022 if i < 3 else 0.0)
        cyl(r, 0.0021, mt, (-0.66 + dx, -0.57 + dy, z), bevel=0.0005, segs=28)
    for i, (c, rz) in enumerate((('#7FA98A', 0.35), ('#C98C7A', 0.18))):
        box((0.13, 0.068, 0.0006), kagit(c, 0.7), (-0.63 + i * 0.012, -0.24 - i * 0.02, zt + 0.0006 + i * 0.0007), rot=(0, 0, rz), bevel=0.0)


# ------------------------------------------------------------------ mantar pano ve sehir haritasi
def pano_ciz():
    """Mantar pano (x -1.88 .. -1.12, z 0.95 .. 1.48): cerceve, igneli notlar, bir fotograf, uzun bir fis."""
    x0, x1, z0, z1 = -1.88, -1.12, 0.95, 1.48
    cer = ahsap('#5A3A1E', '#9A6A3A', 0.55, 'X', 14.0, 0.1)
    kutu(x0, x1, -0.022, -0.004, z0, z1, mantar(), bevel=0.0)
    k = 0.028
    kutu(x0 - k, x1 + k, -0.032, -0.004, z1, z1 + k, cer, bevel=0.004)
    kutu(x0 - k, x1 + k, -0.032, -0.004, z0 - k, z0, cer, bevel=0.004)
    kutu(x0 - k, x0, -0.032, -0.004, z0, z1, ahsap('#5A3A1E', '#9A6A3A', 0.55, 'Z', 14.0, 0.1), bevel=0.004)
    kutu(x1, x1 + k, -0.032, -0.004, z0, z1, ahsap('#5A3A1E', '#9A6A3A', 0.55, 'Z', 14.0, 0.1), bevel=0.004)
    notlar = ((-1.76, 1.36, 0.10, 0.10, '#F5E27A', 0.06, 'red'), (-1.60, 1.33, 0.13, 0.17, '#F4EFE3', -0.04, 'blue'),
              (-1.40, 1.37, 0.10, 0.10, '#F2A9B8', -0.09, 'gold'), (-1.25, 1.30, 0.11, 0.20, '#F4EFE3', 0.03, 'red'),
              (-1.75, 1.13, 0.15, 0.11, '#BFE0C2', -0.05, 'blue'), (-1.50, 1.09, 0.16, 0.12, '#F4EFE3', 0.07, 'green'),
              (-1.30, 1.06, 0.09, 0.09, '#F5E27A', -0.12, 'red'))
    for i, (x, z, w, h, renk, aci, igne) in enumerate(notlar):
        y = -0.024 - i * 0.0004
        box((w, 0.0008, h), kagit(renk), (x, y, z), rot=(0, aci, 0), bevel=0.0)
        if renk == '#F4EFE3':
            for j in range(4):
                box((w * (0.7 - 0.12 * (j % 2)), 0.0003, 0.006), duz('#5F6068', 0.8), (x - w * 0.04, y - 0.0007, z + h * 0.22 - j * 0.022), rot=(0, aci, 0), bevel=0.0)
        sph(0.008, M(igne, 0.25, 0.6), (x, y - 0.008, z + h / 2 - 0.016))
    # fotograf: koyu zeminde turuncu bisiklet silueti yerine basit iki ton
    box((0.12, 0.0008, 0.09), kagit('#FAF8F2'), (-1.585, -0.0245, 1.115), rot=(0, 0.1, 0), bevel=0.0)


def harita_ciz():
    """Sehir haritasi (x -1.02 .. -0.34, z 0.92 .. 1.50): kose igneleri, teslimat noktalari (renkli igneler) ve aralarinda kirmizi ip."""
    x0, x1, z0, z1 = -1.02, -0.34, 0.92, 1.50
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    box((x1 - x0, 0.0012, z1 - z0), harita_kagidi(), (cx, -0.0065, cz), rot=(0, 0.018, 0), bevel=0.0)
    for sx in (-1, 1):
        for sz in (-1, 1):
            sph(0.007, metal('#C9CDD3', 0.3), (cx + sx * (x1 - x0) * 0.47, -0.012, cz + sz * (z1 - z0) * 0.46))
    noktalar = ((-0.90, 1.38, 'red'), (-0.74, 1.22, 'gold'), (-0.55, 1.33, 'blue'), (-0.62, 1.05, 'red'), (-0.84, 1.04, 'green'))
    for x, z, renk in noktalar:
        sph(0.009, M(renk, 0.25, 0.6), (x, -0.02, z))
        boru((x, -0.007, z), (x, -0.02, z), 0.0012, metal('#C9CDD3', 0.3), segs=6)
    ip = duz('#B3261E', 0.8)
    for (xa, za, _), (xb, zb, _) in zip(noktalar, noktalar[1:4]):
        boru((xa, -0.016, za), (xb, -0.016, zb), 0.0016, ip, segs=6)


# ------------------------------------------------------------------ aski: mont ve kask
def aski_ciz():
    """Duvarda ahsap aski (uc metal kanca). Ortadakinde kurye montu: govde ve kollar ANA renk; yaka, yansitici seritler ve
    gogus armasi IKINCIL renk. Sagdaki kancada bisiklet kaski, soldakinde anahtarlik."""
    kutu(-3.02, -2.08, -0.022, 0.0, 1.80, 1.89, ahsap('#4A2E18', '#8A5A30', 0.5, 'X', 12.0, 0.2), bevel=0.006, seg=3)
    kanca = metal('#8C8F94', 0.35)
    for x in (-2.87, -2.62, -2.22):
        boru((x, -0.02, 1.845), (x, -0.085, 1.845), 0.008, kanca, segs=12)
        sph(0.013, kanca, (x, -0.09, 1.845))
    # mont
    mx, my = -2.62, -0.115
    km = boyanir('kumas')
    ana_boya(rb((0.50, 0.13, 0.64), km, (mx, my, 1.38), r=0.055, sub=2),
             rb((0.56, 0.115, 0.16), km, (mx, my, 1.645), r=0.05, sub=2))                # omuz
    for sx in (-1, 1):
        omuz = (mx + sx * 0.255, my, 1.655)
        bilek = (mx + sx * 0.335, my + 0.012, 1.07)
        ana_boya(capsule(omuz, bilek, 0.064, km))
        iki_boya(boru(ara(omuz, bilek, 0.60), ara(omuz, bilek, 0.68), 0.0665, km, bevel=0.003, segs=28))
        boru(ara(omuz, bilek, 0.985), ara(omuz, bilek, 1.06), 0.058, kumas('#1B1C20', 0.9, 500.0, 0.2), bevel=0.006, segs=24)   # manset
        ana_boya(kutu(mx + sx * 0.13 - 0.07, mx + sx * 0.13 + 0.07, my - 0.07, my - 0.062, 1.135, 1.175, km, bevel=0.003))       # cep kapagi
    iki_boya(rb((0.508, 0.138, 0.052), km, (mx, my, 1.31), r=0.02, sub=1),               # bel seridi
             rb((0.568, 0.138, 0.04), km, (mx, my, 1.60), r=0.018, sub=1),               # gogus seridi
             torus(0.075, 0.03, km, (mx, my, 1.735), rz=0.035, seg=40, rseg=14),         # yaka
             prism(yuvarlak_dikdortgen(0.085, 0.085, 0.016), 0.004, boyanir('mat'), loc=(mx + 0.125, my - 0.0655, 1.49), bevel=0.001))   # arma
    kutu(mx - 0.005, mx + 0.005, my - 0.0705, my - 0.064, 1.07, 1.70, plastik('#17181C', 0.4), bevel=0.001)                    # fermuar
    kutu(mx - 0.009, mx + 0.009, my - 0.074, my - 0.066, 1.655, 1.69, metal('#B8BCC2', 0.3), bevel=0.002)
    boru((mx, -0.085, 1.845), (mx, my, 1.77), 0.004, kumas('#1B1C20', 0.9, 500.0, 0.2), segs=8)                                # aski ilmegi
    # kask
    hx_, hy, hz = -2.22, -0.125, 1.775
    kask = plastik('#1C1D21', 0.35, 0.6)
    sph(0.125, kask, (hx_, hy, hz), scale=(1.0, 0.82, 0.74))
    for i in range(-2, 3):
        sph(0.03, duz('#070708', 0.9), (hx_ + i * 0.042, hy - 0.086 + abs(i) * 0.012, hz + 0.045 - abs(i) * 0.012), scale=(0.42, 0.4, 1.5))
    for sx in (-1, 1):
        boru((hx_ + sx * 0.09, hy, hz - 0.04), (hx_ + sx * 0.03, hy - 0.01, hz - 0.21), 0.004, kumas('#1B1C20', 0.9, 500.0, 0.2), segs=8)
    kutu(hx_ - 0.02, hx_ + 0.02, hy - 0.022, hy + 0.002, hz - 0.225, hz - 0.2, plastik('#17181C', 0.4), bevel=0.004)
    # anahtarlik
    torus(0.016, 0.0015, kanca, (-2.87, -0.088, 1.82), axis='Y', seg=24, rseg=8)
    for i, a in enumerate((-0.25, 0.1, 0.4)):
        box((0.011, 0.002, 0.05), metal('#B9A56A', 0.35), (-2.87 + a * 0.03, -0.09 - i * 0.003, 1.78), rot=(0, a, 0), bevel=0.001)


# ------------------------------------------------------------------ teslimat cantasi
def canta_ciz():
    """Termal teslimat cantasi (yerde, masanin sag onunde): govde ANA renk, kapak ve on arma IKINCIL renk; siyah biye,
    fermuar hatti, gri yansitici serit, ust tutamak ve arkada omuz askilari."""
    kok_ac("Ks_canta", (-0.30, -1.05, 0.0), (0, 0, math.radians(-22)))
    km, siyah = boyanir('kumas'), kumas('#17181B', 0.9, 500.0, 0.2)
    ana_boya(rb((0.42, 0.36, 0.42), km, (0, 0, 0.212), r=0.028, sub=0))
    iki_boya(rb((0.432, 0.372, 0.075), km, (0, 0, 0.452), r=0.024, sub=0),
             prism(yuvarlak_dikdortgen(0.17, 0.17, 0.03), 0.004, boyanir('mat'), loc=(0, -0.1815, 0.235), bevel=0.001))
    box((0.426, 0.366, 0.008), plastik('#111214', 0.45), (0, 0, 0.412), bevel=0.002)                      # fermuar hatti
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl(0.008, 0.40, siyah, (sx * 0.203, sy * 0.173, 0.205), bevel=0.003, segs=12)                 # kose biyeleri
        capsule((sx * 0.10, 0.19, 0.40), (sx * 0.12, 0.215, 0.06), 0.022, siyah)                          # omuz askisi
    box((0.36, 0.004, 0.022), metal('#C9CDD2', 0.5, 0.3), (0, -0.181, 0.075), bevel=0.001)                 # yansitici serit
    box((0.004, 0.30, 0.022), metal('#C9CDD2', 0.5, 0.3), (-0.211, 0, 0.075), bevel=0.001)
    box((0.004, 0.30, 0.022), metal('#C9CDD2', 0.5, 0.3), (0.211, 0, 0.075), bevel=0.001)
    torus(0.05, 0.008, siyah, (0, 0, 0.49), axis='Y', rz=0.012, seg=28, rseg=10)                          # tutamak
    box((0.03, 0.006, 0.02), plastik('#111214', 0.45), (0.16, -0.187, 0.412), bevel=0.002)                 # fermuar ucu
    kok_kapat()


# ------------------------------------------------------------------ bisiklet
def teker(x, R=0.34):
    kc, jant, tel = kaucuk(), metal('#B4B8BE', 0.3, 0.4), metal('#C9CDD3', 0.3, 0.2)
    z = R
    torus(R - 0.022, 0.022, kc, (x, 0, z), axis='Y', rz=0.019, seg=64, rseg=16)
    torus(R - 0.05, 0.011, jant, (x, 0, z), axis='Y', rz=0.011, seg=64, rseg=10)
    cyl(0.018, 0.10, jant, (x, 0, z), axis='Y', bevel=0.003, segs=16)
    n = 24
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        a0 = a + (0.35 if i % 2 == 0 else -0.35)
        yy = 0.032 if i % 2 == 0 else -0.032
        boru((x + 0.02 * math.cos(a0), yy, z + 0.02 * math.sin(a0)), (x + (R - 0.056) * math.cos(a), 0.0, z + (R - 0.056) * math.sin(a)), 0.0013, tel, segs=5)


def bisiklet_ciz():
    """Sehir bisikleti (yan durur, ayaklikta, kapi tarafinda gunes aliyor): kadro ANA renk; catal ve camurluklar IKINCIL
    renk. Arka tekerin ustunde paket tasiyici (kuryenin ilk araci)."""
    kok_ac("Ks_bisiklet", (-2.0, -1.6, 0.0), (math.radians(-4.5), 0, math.radians(-10)))
    boya, boya2 = boyanir('parlak'), boyanir('parlak')
    krom, koyu = metal('#C3C7CD', 0.25, 0.3), metal('#34363A', 0.4, 0.5)
    RA, FA = (0.0, 0, 0.34), (1.02, 0, 0.34)
    BB, ST, STU = (0.43, 0, 0.27), (0.30, 0, 0.80), (0.285, 0, 0.86)
    HT1, HT2, HTU = (0.862, 0, 0.84), (0.895, 0, 0.705), (0.853, 0, 0.875)
    teker(RA[0])
    teker(FA[0])
    ana_boya(boru(ST, HT1, 0.016, boya), boru(BB, HT2, 0.019, boya), boru(BB, STU, 0.017, boya),
             boru(HT2, HTU, 0.021, boya, bevel=0.003), cyl(0.024, 0.075, boya, BB, axis='Y', bevel=0.003, segs=24))
    for sy in (-1, 1):
        ana_boya(boru((0.30, sy * 0.02, 0.78), (0.0, sy * 0.062, 0.34), 0.009, boya, segs=12),
                 boru((0.43, sy * 0.03, 0.27), (0.0, sy * 0.062, 0.34), 0.011, boya, segs=12))
        iki_boya(boru((0.892, sy * 0.05, 0.68), (1.02, sy * 0.05, 0.34), 0.011, boya2, segs=12, r2=0.008))
        sph(0.014, krom, (0.0, sy * 0.066, 0.34))
        sph(0.013, krom, (1.02, sy * 0.054, 0.34))
    iki_boya(box((0.034, 0.125, 0.03), boya2, (0.893, 0, 0.69), bevel=0.008),
             serit_yay(0.362, 0.052, 0.004, 15.0, 195.0, boya2, (0.0, 0, 0.34)),
             serit_yay(0.362, 0.052, 0.004, 40.0, 150.0, boya2, (1.02, 0, 0.34)))
    # sele, gidon
    boru(STU, (0.268, 0, 0.935), 0.012, krom, segs=14)
    rb((0.26, 0.135, 0.045), _mat(('deri',), "Ks_deri", '#231712', 0.5, None, kaplama=0.2), (0.25, 0, 0.958), r=0.02, sub=1)
    boru(HTU, (0.905, 0, 0.975), 0.012, koyu, segs=14)
    boru((0.905, -0.29, 0.978), (0.905, 0.29, 0.978), 0.011, krom, segs=16)
    for sy in (-1, 1):
        boru((0.905, sy * 0.19, 0.978), (0.905, sy * 0.30, 0.978), 0.0155, kaucuk(), bevel=0.004, segs=16)
        boru((0.905, sy * 0.17, 0.972), (0.96, sy * 0.24, 0.95), 0.004, koyu, segs=8)                       # fren kolu
    cyl(0.022, 0.03, koyu, (0.945, 0.07, 0.985), axis='X', bevel=0.004, segs=20)                            # far
    sph(0.016, isikli('#FFF2CC', 0.4), (0.962, 0.07, 0.985), scale=(0.3, 1, 1))
    sph(0.022, krom, (0.905, -0.10, 0.998), scale=(1, 1, 0.75))                                             # zil
    # aynakol, pedal, zincir
    cyl(0.088, 0.004, koyu, (0.43, -0.048, 0.27), axis='Y', bevel=0.0, segs=40)
    cyl(0.036, 0.006, koyu, (0.0, -0.048, 0.34), axis='Y', bevel=0.0, segs=24)
    boru((0.43, -0.048, 0.357), (0.0, -0.048, 0.375), 0.003, koyu, segs=6)
    boru((0.43, -0.048, 0.183), (0.0, -0.048, 0.305), 0.003, koyu, segs=6)
    boru((0.43, -0.058, 0.27), (0.55, -0.064, 0.155), 0.008, krom, segs=10)
    boru((0.43, 0.058, 0.27), (0.31, 0.064, 0.385), 0.008, krom, segs=10)
    box((0.09, 0.07, 0.02), koyu, (0.55, -0.105, 0.155), bevel=0.004)
    box((0.09, 0.07, 0.02), koyu, (0.31, 0.105, 0.385), bevel=0.004)
    boru((0.38, 0.035, 0.27), (0.31, 0.21, 0.02), 0.007, krom, segs=10)                                     # ayaklik
    # paket tasiyici
    box((0.36, 0.14, 0.008), koyu, (-0.04, 0, 0.735), bevel=0.003)
    for sy in (-1, 1):
        boru((-0.20, sy * 0.066, 0.732), (0.0, sy * 0.07, 0.34), 0.005, koyu, segs=8)
        boru((0.12, sy * 0.066, 0.732), (0.23, sy * 0.03, 0.70), 0.005, koyu, segs=8)
    cyl(0.012, 0.02, isikli('#C81E1E', 0.3), (-0.225, 0, 0.72), axis='X', bevel=0.003, segs=16)             # arka reflektor
    kok_kapat()


# ------------------------------------------------------------------ sag taraf: koli rafi (form panellerinin arkasinda kalir)
def raf_ciz():
    rnd = random.Random(7)
    dm, tahta = metal('#4A4F55', 0.5), ahsap('#6A5136', '#A88660', 0.7, 'X', 8.0, 0.0)
    x0, x1, y0, y1 = 1.0, 2.9, -0.52, -0.05
    for x in (x0, x1):
        for y in (y0, y1):
            kutu(x - 0.02, x + 0.02, y - 0.02, y + 0.02, 0.0, 2.25, dm, bevel=0.003)
    for z in (0.22, 0.86, 1.50, 2.12):
        kutu(x0 - 0.02, x1 + 0.02, y0 - 0.02, y1 + 0.02, z - 0.03, z, tahta, bevel=0.004)
        if z > 2.0:
            continue
        x = x0 + 0.06
        while x < x1 - 0.25:
            w, h, d = rnd.uniform(0.24, 0.46), rnd.uniform(0.18, 0.42), rnd.uniform(0.25, 0.4)
            if x + w > x1 - 0.04:
                break
            c = rnd.choice(('#B48A58', '#A87E50', '#C09A68'))
            yk = y0 + 0.03 + rnd.uniform(0.0, 0.05)
            kutu(x, x + w, yk, yk + d, z, z + h, karton(c), bevel=0.004)
            kutu(x + w * 0.5 - 0.025, x + w * 0.5 + 0.025, yk - 0.001, yk + d + 0.001, z + h - 0.0005, z + h + 0.0006, duz('#D9C9A6', 0.5), bevel=0.0)
            kutu(x + w * 0.5 - 0.025, x + w * 0.5 + 0.025, yk - 0.0008, yk, z + h * 0.55, z + h, duz('#D9C9A6', 0.5), bevel=0.0)
            if rnd.random() < 0.6:
                kutu(x + 0.03, x + 0.03 + min(0.1, w * 0.4), yk - 0.0008, yk, z + 0.04, z + 0.04 + min(0.07, h * 0.4), kagit('#F4F1EA'), bevel=0.0)
            x += w + rnd.uniform(0.02, 0.07)
    # duvarda yedek dis lastik, yerde iki koli ve supurge
    torus(0.30, 0.024, kaucuk(), (3.45, -0.05, 1.55), axis='Y', rz=0.02, seg=56, rseg=14)
    kutu(3.05, 3.55, -0.62, -0.18, 0.0, 0.36, karton('#B48A58'), bevel=0.005)
    kutu(3.12, 3.46, -0.56, -0.26, 0.36, 0.60, karton('#A87E50'), bevel=0.005)
    boru((0.72, -0.06, 0.0), (0.66, -0.03, 1.38), 0.012, ahsap('#8A6A40', '#C0A070', 0.6, 'Z', 20.0, 0.0), segs=12)
    kutu(0.60, 0.84, -0.10, -0.03, 0.0, 0.10, plastik('#3A6A9A', 0.6), bevel=0.01)
    # duvar saati (07:10)
    cyl(0.15, 0.03, plastik('#1E1F23', 0.4), (0.0, -0.02, 2.2), axis='Y', bevel=0.008, segs=48)
    cyl(0.135, 0.004, kagit('#F4F1EA', 0.6), (0.0, -0.036, 2.2), axis='Y', bevel=0.0, segs=48)
    for aci, boy, kal in ((math.radians(-125), 0.07, 0.006), (math.radians(30), 0.11, 0.004)):
        boru((0.0, -0.04, 2.2), (boy * math.cos(aci), -0.04, 2.2 + boy * math.sin(aci)), kal, duz('#16171A', 0.5), segs=6)


def ampul_ciz():
    """Tavandan sarkan emaye abajurlu ampul (masanin onunde, tabelayi ve masayi aydinlatir)."""
    x, y, z = -1.15, -0.95, 2.50
    boru((x, y, 3.0), (x, y, z + 0.10), 0.004, duz('#111111', 0.6), segs=8)
    boru((x, y, z + 0.10), (x, y, z), 0.03, metal('#2E3B36', 0.4), bevel=0.004, segs=32, r2=0.16)
    cyl(0.018, 0.05, metal('#B9A56A', 0.35), (x, y, z + 0.03), bevel=0.003, segs=16)
    sph(0.032, isikli('#FFDDA8', 30.0), (x, y, z - 0.01))
    isik('SPOT', "Ks_ampul", (x, y, z - 0.05), (x, y, 0.0), AYAR['ampul'], (1.0, 0.80, 0.56),
         spot_size=math.radians(155), spot_blend=0.5, shadow_soft_size=0.04)


def isiklar_kur():
    """Sabah gunesi sol duvardaki kapidan (alcak, sicak): zeminde ve arka duvarin sol alt yarisinda isik huzmesi; mont ve bisiklet
    guneste, tabela golgede (ampul aydinlatir, esit ve okunur). Kapida soguk gok dolgusu, kamera tarafinda cok hafif dolgu."""
    yuk, az = math.radians(25.0), math.radians(25.0)
    yon = Vector((math.cos(yuk) * math.cos(az), math.cos(yuk) * math.sin(az), -math.sin(yuk)))
    g = isik('SUN', "Ks_gunes", (-8.0, -4.0, 5.0), None, AYAR['gunes'], (1.0, 0.86, 0.66), angle=math.radians(1.6))
    g.rotation_euler = yon.to_track_quat('-Z', 'Y').to_euler()
    isik('AREA', "Ks_kapi", (-3.9, -2.5, 1.3), (0.0, -2.0, 1.0), AYAR['kapi'], (0.78, 0.88, 1.0), shape='RECTANGLE', size=4.0, size_y=2.2)
    isik('AREA', "Ks_dolgu", (1.0, -8.6, 2.6), (0.0, 0.0, 1.2), AYAR['dolgu'], (1.0, 0.93, 0.84), shape='RECTANGLE', size=6.0, size_y=2.5)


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


# ------------------------------------------------------------------ cizim ve katmanlar
def ciz(yol, px_x, px_y, ornek):
    r = SC.render
    r.resolution_x = px_x
    r.resolution_y = px_y
    SC.cycles.samples = ornek
    r.filepath = yol
    bpy.ops.render.render(write_still=True, scene=SC.name)
    log("yazildi", yol)


def maske_ciz(grup, yol, px_x, px_y):
    """Yalniz grup nesneleri gorunur (gerisi "holdout": onlerini kapatan nesneler maskeyi de keser), saydam zemin.
    Alfa = boyanabilir parcanin o pikseldeki payi (kenar yumusatma ve alan derinligi sahne.png ile ayni)."""
    secili = set(o.name for o in grup)
    for o in SC.objects:
        if o.type == 'MESH':
            o.is_holdout = o.name not in secili
    try:
        ciz(yol, px_x, px_y, int(AYAR['ornek_maske']))
    finally:
        for o in SC.objects:
            if o.type == 'MESH':
                o.is_holdout = False


def katman_yaz(sahne_yol, maske_yol, hedef, pay=3):
    """sahne.png'nin maskedeki piksellerini saydam, kirpilmis bir PNG'ye yazar (renk sahneden, alfa maskeden; parlaklik
    AYAR['katman_kazanc'] ile sinirli yukseltilir: carpilan renk canli kalsin). Donus: resimdeki yeri (x0, y0, x1, y1; 0-1, y asagi)."""
    import numpy as np
    a = bpy.data.images.load(sahne_yol)
    m = bpy.data.images.load(maske_yol)
    try:
        w, h = a.size[0], a.size[1]
        if m.size[0] != w or m.size[1] != h:
            raise RuntimeError("maske boyu sahneyle ayni degil")
        ra = np.empty(w * h * 4, dtype=np.float32)
        rm = np.empty(w * h * 4, dtype=np.float32)
        a.pixels.foreach_get(ra)
        m.pixels.foreach_get(rm)
        ra = ra.reshape(h, w, 4)
        alfa = rm.reshape(h, w, 4)[:, :, 3]
        ys, xs = np.where(alfa > 0.004)
        if len(xs) == 0:
            log("UYARI: maske bos:", maske_yol)
            return None
        x0, x1 = max(0, int(xs.min()) - pay), min(w, int(xs.max()) + 1 + pay)
        y0, y1 = max(0, int(ys.min()) - pay), min(h, int(ys.max()) + 1 + pay)
        renk = ra[y0:y1, x0:x1, :3].copy()
        al = alfa[y0:y1, x0:x1]
        ic = al > 0.95
        kazanc = 1.0
        if ic.any():
            par = renk[ic].max(axis=1)
            p97 = float(np.percentile(par, 97.0))
            if p97 > 1e-3:
                kazanc = max(1.0, min(float(AYAR['katman_kazanc']), 0.96 / p97))
        cik = np.empty((y1 - y0, x1 - x0, 4), dtype=np.float32)
        cik[:, :, :3] = np.clip(renk * kazanc, 0.0, 1.0)
        cik[:, :, 3] = np.clip(al, 0.0, 1.0)
        img = bpy.data.images.new("Ks_katman", x1 - x0, y1 - y0, alpha=True)
        try:
            try:
                img.alpha_mode = 'STRAIGHT'
            except Exception:
                pass
            img.pixels.foreach_set(cik.ravel())
            img.filepath_raw = hedef
            img.file_format = 'PNG'
            img.save()
        finally:
            bpy.data.images.remove(img)
        log("yazildi", hedef, "%dx%d kazanc %.2f" % (x1 - x0, y1 - y0, kazanc))
        return (x0 / w, 1.0 - y1 / h, x1 / w, 1.0 - y0 / h)
    finally:
        bpy.data.images.remove(a)
        bpy.data.images.remove(m)


def yerlesim_yaz(px_x, px_y, katmanlar):
    T = TABELA
    u0, v0 = resimde(T['x0'], TABELA_Y, T['z1'])
    u1, v1 = resimde(T['x1'], TABELA_Y, T['z0'])
    veri = {
        "aciklama": "Kurulum sahnesi yerlesimi. Tools/Blender/kurulum_sahne.py YAZAR (elle degistirme), UiKurulumSahne.cs okur. "
                    "Koordinatlar sahne.png'ye gore 0-1 (x saga, y asagi; sol ust 0,0). tabela: sirket adinin yazildigi levha. "
                    "katmanlar: sirket rengine boyanan saydam PNG'ler (katman_<kod>.png; renk 0 = ana, 1 = ikincil). "
                    "hizaX / hizaY: pencere orani resimden farkliyken tasan kismin ne kadari soldan / ustten kirpilir (0-1).",
        "surum": 1,
        "genislik": int(px_x),
        "yukseklik": int(px_y),
        "hizaX": 0.08,
        "hizaY": 0.30,
        "tabela": {"x0": round(u0, 4), "y0": round(v0, 4), "x1": round(u1, 4), "y1": round(v1, 4)},
        "katmanlar": [{"kod": kod, "renk": renk, "x0": round(k[0], 5), "y0": round(k[1], 5), "x1": round(k[2], 5), "y1": round(k[3], 5)}
                      for kod, renk, k in katmanlar if k is not None],
    }
    yol = os.path.join(CIKTI, "yerlesim.json")
    with open(yol, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(veri, fh, indent=2)
        fh.write("\n")
    log("yazildi", yol, veri["tabela"], [k["kod"] for k in veri["katmanlar"]])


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
        cam.location = (0.0, KAM_Y, KAM_Z)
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
        for ad, deger in (("use_adaptive_sampling", True), ("adaptive_threshold", 0.015), ("max_bounces", 8),
                          ("diffuse_bounces", 4), ("glossy_bounces", 4), ("transmission_bounces", 2),
                          ("transparent_max_bounces", 4), ("caustics_reflective", False), ("caustics_refractive", False),
                          ("sample_clamp_indirect", 8.0)):
            try:
                setattr(SC.cycles, ad, deger)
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
            try:
                fn()
            except Exception:
                kok_kapat()
                log("HATA", ad, "(atlandi)\n" + traceback.format_exc())
        isiklar_kur()
        log("kuruldu: %d nesne (ana %d, ikincil %d) %.1fs" % (len(OBJS), len(ANA), len(IKINCIL), time.time() - t1))

        # 1) sahne (opak)
        sahne_yol = os.path.join(CIKTI, "sahne.png")
        ciz(sahne_yol, px_x, px_y, ornek)
        mb = os.path.getsize(sahne_yol) / 1048576.0
        log("sahne.png %.1f MB" % mb + ("  UYARI: 10 MB'tan buyuk, cfg.json'da boyu kucult" if mb > 10 else ""))

        # 2) maskeler (saydam; isik onemsiz: az sekme, gurultu giderme kapali) ve katmanlar
        r.film_transparent = True
        r.image_settings.color_mode = 'RGBA'
        try:
            SC.cycles.use_denoising = False
            SC.cycles.max_bounces = 1
            SC.cycles.use_adaptive_sampling = False
        except Exception:
            pass
        katmanlar = []
        for kod, renk, grup in (("ana", 0, ANA), ("ikincil", 1, IKINCIL)):
            if not grup:
                log("UYARI: katman bos:", kod)
                continue
            try:
                maske_yol = os.path.join(OUT_DIR, "maske_%s.png" % kod)
                maske_ciz(grup, maske_yol, px_x, px_y)
                katmanlar.append((kod, renk, katman_yaz(sahne_yol, maske_yol, os.path.join(CIKTI, "katman_%s.png" % kod))))
            except Exception:
                log("HATA katman", kod, "\n" + traceback.format_exc())
        yerlesim_yaz(px_x, px_y, katmanlar)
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
