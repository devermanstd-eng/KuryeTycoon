# -*- coding: utf-8 -*-
"""Kurye Tycoon - Toon Kurulum ekraninin form panolari (u267): masada duran bir basvuru formu panosu, sahneler gibi GERCEK 3B
model + toon (kurulum_sahne.py ile ayni yol: Cycles, orijinal malzemeler, toon_gecis.py'nin render pass'leri, sert isik
kademeleri, lavanta-lacivert golgeler).

Unity: Kurye Tycoon > Blender > "Kurulum form panolarini uret (toon)" (Editor/BlenderCalistir.cs). Blender arka planda (-b).
Ciktilar (Resources/UI/KurulumToon/):
  form_pano.png    1024 x 1024, saydam zeminli, 9 dilimli (KurulumToon.uss: -unity-slice-left 90, top 250, right 164,
                   bottom 124). Sert mazonit pano (pahli kenar, ince lif benegi, hafif cila), ustunde iki kagit (alttaki hafif
                   kaymis), ustteki kagitta basili form (mavi cerceve ve cizgiler, kirmizi kenar cizgisi, imza / tarih satirlari,
                   sag ustte murekkebi yer yer kopmus resmi damga), sag alt kosesi kivrilmis (gercek geometri: kose katlanip
                   kagidin ustune yatar, altindan pano gorunur, kendi golgesini duser). Duz golge (numpy) sag alta.
  form_klips.png   320 x 200, saydam. Panonun metal kiskaci: kavisli dudakli plaka, mentese borusu, tel kol, percinler,
                   ortada kabartma. UiKurulumKagit.cs panelin ust ortasina takar.
  form_istampa.png 360 x 360, saydam (u270): yalniz istampa; form_damga.png ayni kadrajda yalniz damga (ust uste oturur).
  form_damga.png   360 x 360, saydam (u269). "Sirketi Kur ve Basla" dugmesinin yerine gecen 3B lastik damga: kirmizi lake
                   topuzlu ahsap sap, pirinc etiketli ahsap govde, kirmizi lastik taban; kirmizi murekkep istampasinin
                   (teneke kutu, keceli murekkep yastigi; kapaksiz) ustunde durur. 3/4 ustten (35 derece). UiKurulumDamga.cs gosterir.
u276 arayuz esyalari (Resources/UI/ArayuzToon/; rozet panosu ve odul duvarinin toon arayuzu, ayni yol):
  not_kagidi.png    560 x 360, 9 dilimli (sol 120, ust 90, sag 120, alt 50): masaya maskeleme bandiyla yapistirilmis not
                    kagidi (iki ust kosede bant). Baslik, puan ve "Nasil calisir?" kartlari.
  etiket_kraft.png  480 x 150, 9 dilimli (sol 130, ust 40, sag 30, alt 40): kargo etiketi (kesik sol koseler, pirinc
  etiket_sari.png   halkali delik, takviye pulu, pamuk ip). Dugmeler: kraft (Geri, normal), sari (ana eylem), kirmizi
  etiket_kirmizi.png (tehlike / emin misin).
  yildiz_jeton.png  128 x 128: kabartma yildizli altin tecrube jetonu (puan).
  dymo_kirmizi.png  520 x 110, 9 dilimli (sol 40, ust 30, sag 40, alt 30) (u283): etiket makinesi bandi (kayitli oyunlarin
  dymo_siyah.png    basligi kirmizi, aciklama ve geri siyah); yazi arayuzde beyaz kabartma. (u284'te kayitlarda kullanilmiyor)
  tahta_levha.png   560 x 150, 9 dilimli (70/40/70/40) (u284): duvara vidalanmis acik cam levha (kayitlarin basligi).
  etiketlik.png     560 x 120, 9 dilimli (60/36/60/36) (u284): pirinc dosya dolabi etiketligi, icinde krem kart (aciklama).
  anahtarlik.png    300 x 120, 9 dilimli (sol 100, ust 36, sag 30, alt 36) (u284): mavi plastik anahtar etiketi ve celik
                    halka (kayitlarin "Ana menu" dugmesi; sahnedeki anahtar askisiyla ayni).
  plastik_levha.png 560 x 150, 9 dilimli (70/40/70/40) (u288): parlak lacivert plastik ofis levhasi (kayitlarin basligi).
  bez_afis.png      1280 x 230 (ustte 70 px ip payi), dilimsiz, arayuzde gerilir (u290): kanvas bez afis, gerilme kirisiklari, sarkan kenarlar,
                    dikisli kenar bandi, kusgozleri ve ip
                    (kayitlarin aciklamasi).
  Yalniz bunlar: KURYE_FORM_SADECE=esya (menu: "Arayuz esyalarini uret (toon)").
Yerlesim (1024 tabanli piksel; dilimlerin icinde kalacak sekilde): pano 18-996 x 18-990, kagit 60-964 x 120-950, katlanan
kose 66 px, damga merkezi (884, 192). Dilimleri degistirirsen USS'teki -unity-slice-* degerlerini de degistir.
Ayar: ~/FoxCourier/hud_icons_final/kurulum_form/cfg.json (AYAR anahtarlari). Ara dosyalar ayni klasorde.
"""
import os, math, json, time, traceback

import bpy
import bmesh
from mathutils import Vector, Matrix

_kok = os.environ.get("KURYE_TYCOON_KOK", "")
OUT_DIR = os.path.join(os.path.expanduser("~"), "FoxCourier", "hud_icons_final", "kurulum_form")
CIKTI = os.path.join(_kok, "Resources", "UI", "KurulumToon") if _kok else OUT_DIR

AYAR = dict(
    ust_ornek=2,             # cizim cozunurlugu carpani (kenarlar yumusak olsun; sonra kucultulur)
    ornek=96,                # Cycles ornek sayisi
    gunes=4.0,               # gunes (W/m2), sol ustten
    gunes_yukseklik=48.0,    # derece
    gok=0.20,                # dunya isigi
    olcek=0.36,              # 1024 piksel kac metre (pano ~35 cm)
    # toon (kurulum_sahne.py > KS_TOON_AYAR ile ayni renkler)
    toon_golge=(0.36, 0.33, 0.44), toon_ara=(0.56, 0.53, 0.62), toon_orta=(0.80, 0.78, 0.82), toon_acik=(0.93, 0.90, 0.88),
    toon_taban=(0.040, 0.034, 0.050),
    toon_oran=(0.46, 0.66, 0.86),   # kademe esikleri: duz, tam aydinlik yuzeyin isiginin orani
    toon_gecis=0.012,               # kademe sinirinin yari genisligi (esigin orani)
    toon_doygunluk=1.05,
    toon_ao=0.65, toon_beyaz=0.6, toon_ao_mesafe=0.006,
    golge_renk=(0.20, 0.17, 0.30), golge_alfa=0.36,
    png_sikistirma=90,
)

TABAN = 1024.0
PANO = (18.0, 18.0, 996.0, 990.0)
PANO_R = 26.0
KAGIT = (60.0, 120.0, 964.0, 950.0)
KOSE = 66.0
DAMGA = (884.0, 192.0)
DAMGA_BASILI = False             # u273: kagittaki kirmizi resmi damga cizilmez
KLIPS_W, KLIPS_H = 320.0, 200.0
DAMGA_X = 4.0                       # lastik damga dunyada (ayri kamera)
DAMGA_PX = 360.0
KLIPS_X = 2.0                       # kiskac dunyada panodan uzakta cizilir (ayri kamera)

_MADE = dict(materials=[], images=[], lights=[], cameras=[], meshes=[])
ESYA_CIKTI = os.path.join(_kok, "Resources", "UI", "ArayuzToon") if _kok else OUT_DIR
ESYA_X = 10.0                      # arayuz esyalari dunyada panodan uzakta (her biri ayri kadrajda, x ESYA_X + 1.5 i)
ESYA = {}                           # ad -> nesne listesi
SC = None
PANO_NESNE, KLIPS_NESNE, DAMGA_NESNE, ISTAMPA_NESNE, DAMGA_ISIK = [], [], [], [], []


def log(*a):
    print("[kurulum_form]", *a, flush=True)


def hx(h):
    h = h.lstrip('#')
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)


def ayar_oku():
    yol = os.path.join(OUT_DIR, "cfg.json")
    if os.path.exists(yol):
        try:
            with open(yol, "r", encoding="utf-8") as fh:
                AYAR.update(json.load(fh))
            log("cfg:", yol)
        except Exception as e:
            log("cfg okunamadi:", e)


# ------------------------------------------------------------------ koordinat
def pw(px, py):
    """Pano resminin 1024 tabanli pikseli -> dunya (x, y)."""
    s = float(AYAR['olcek'])
    return ((px / TABAN - 0.5) * s, (0.5 - py / TABAN) * s)


def kw(px, py):
    """Kiskac resminin 320 x 200 tabanli pikseli -> dunya (x, y)."""
    s = float(AYAR['olcek']) / TABAN
    return (KLIPS_X + (px - KLIPS_W / 2.0) * s, (KLIPS_H / 2.0 - py) * s)


def mm(v):
    return v / 1000.0


# ------------------------------------------------------------------ malzeme dugumleri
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


def _mat(ad, renk, puruz, metalik=0.0, kaplama=0.0):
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
    _set(b, ("Coat Weight", "Clearcoat"), kaplama)
    _set(b, ("Coat Roughness", "Clearcoat Roughness"), 0.25)
    m.diffuse_color = (renk[0], renk[1], renk[2], 1.0)
    return m, nt, b


def _kabartma(nt, b, yuk, guc, mesafe):
    bp = _d(nt, "ShaderNodeBump", {"Strength": guc, "Distance": mesafe})
    _bag(nt, yuk, bp.inputs["Height"])
    _bag(nt, bp.outputs["Normal"], b.inputs["Normal"])


def mazonit_mat(renk='#73492C', ad="Fp_mazonit"):
    """u270: ahsap pano (detayli): uzun ceviz-mese damari (dalga + lif), koyu damar cizgileri, ince cizikler (acik), kucuk
    ezikler ve lekeler (koyu), egik pah yuzlerinde asinmis acik ahsap (yuzeyin normali yukari bakmadiginda), kenara dogru
    hafif kir, cok hafif cila. Toon'da ayrinti (kabartma ve renk) korunur."""
    col = hx(renk)
    acik = tuple(min(1.0, c * 1.45) for c in col)
    koyu = tuple(c * 0.55 for c in col)
    m, nt, b = _mat(ad, col, 0.5, kaplama=0.22)
    try:
        # damar: x boyunca uzanir (resimde yatay)
        v = _koord(nt, (2.0, 22.0, 2.0))
        wv = _d(nt, "ShaderNodeTexWave", {"Scale": 3.2, "Distortion": 7.0, "Detail": 4.0, "Detail Scale": 1.6,
                                          "Detail Roughness": 0.6}, wave_type='BANDS', bands_direction='Y', wave_profile='SIN')
        _bag(nt, v, wv.inputs["Vector"])
        damar = wv.outputs["Fac"]
        lif = _gurultu(nt, _koord(nt, (6.0, 260.0, 6.0)), 3.0, 4.0, 0.65)
        r = _karistir(nt, _aralik(nt, damar, 0.15, 0.95, 0.0, 1.0), tuple(c * 1.12 for c in col), tuple(c * 0.80 for c in col))
        r = _karistir(nt, _aralik(nt, lif, 0.45, 0.70, 0.0, 0.45), r, koyu)
        # koyu damar cizgileri (ince, keskin)
        cizgi = _aralik(nt, damar, 0.86, 0.93, 0.0, 1.0)
        r = _karistir(nt, _islem(nt, 'MULTIPLY', cizgi, 0.55), r, koyu)
        # genis lekeler ve kir
        leke = _gurultu(nt, _koord(nt), 9.0, 4.0, 0.6)
        r = _karistir(nt, _aralik(nt, leke, 0.55, 0.78, 0.0, 0.35), r, koyu)
        # ince cizikler: cok uzatilmis gurultunun dar bandi (farkli yonlerde iki takim)
        c1 = _aralik(nt, _gurultu(nt, _koord(nt, (90.0, 2.5, 90.0)), 1.0, 2.0, 0.5), 0.495, 0.505, 0.0, 1.0)
        c1 = _islem(nt, 'SUBTRACT', 1.0, _islem(nt, 'ABSOLUTE', _islem(nt, 'SUBTRACT', _islem(nt, 'MULTIPLY', c1, 2.0), 1.0)))
        c2 = _aralik(nt, _gurultu(nt, _koord(nt, (3.0, 70.0, 70.0)), 1.0, 2.0, 0.5), 0.497, 0.503, 0.0, 1.0)
        c2 = _islem(nt, 'SUBTRACT', 1.0, _islem(nt, 'ABSOLUTE', _islem(nt, 'SUBTRACT', _islem(nt, 'MULTIPLY', c2, 2.0), 1.0)))
        cizik = _islem(nt, 'MULTIPLY', _islem(nt, 'MAXIMUM', c1, c2), _aralik(nt, _gurultu(nt, _koord(nt), 14.0, 2.0, 0.5), 0.5, 0.62, 0.0, 0.75))
        r = _karistir(nt, cizik, r, acik)
        # ezikler: kucuk koyu noktalar
        ez = _d(nt, "ShaderNodeTexVoronoi", {"Scale": 90.0, "Randomness": 1.0}, feature='F1')
        _bag(nt, _koord(nt), ez.inputs["Vector"])
        ezik = _islem(nt, 'MULTIPLY', _aralik(nt, ez.outputs["Distance"], 0.0, 0.08, 1.0, 0.0),
                      _aralik(nt, _gurultu(nt, _koord(nt), 30.0, 2.0, 0.5), 0.62, 0.70, 0.0, 1.0))
        r = _karistir(nt, _islem(nt, 'MULTIPLY', ezik, 0.7), r, koyu)
        # pah: normali yukari bakmayan yuzler asinmis acik ahsap
        geo = _d(nt, "ShaderNodeNewGeometry")
        ay = _d(nt, "ShaderNodeSeparateXYZ")
        _bag(nt, geo.outputs["Normal"], ay.inputs[0])
        pah = _aralik(nt, ay.outputs["Z"], 0.97, 0.80, 0.0, 1.0)
        r = _karistir(nt, _islem(nt, 'MULTIPLY', pah, 0.75), r, acik)
        _bag(nt, r, b.inputs["Base Color"])
        _bag(nt, _islem(nt, 'ADD', _aralik(nt, lif, 0.3, 0.7, 0.42, 0.60), _islem(nt, 'MULTIPLY', cizik, 0.25)), b.inputs["Roughness"])
        yuk = _islem(nt, 'ADD', _islem(nt, 'MULTIPLY', damar, 0.6), _islem(nt, 'MULTIPLY', lif, 0.4))
        yuk = _islem(nt, 'SUBTRACT', yuk, _islem(nt, 'ADD', _islem(nt, 'MULTIPLY', cizik, 0.8), ezik))
        _kabartma(nt, b, yuk, 0.22, mm(0.25))
    except Exception as e:
        log("pano dokusu kurulamadi (duz):", e)
    return m


def vidalar_kur():
    """Panonun sag ust kosesinde (dilimin icinde: uzamaz) iki vida."""
    vida = duz_mat("Fp_vida", '#9AA0A8', 0.35, metalik=0.8)
    for px in (968.0, 942.0):
        vx, vy = pw(px, 46.0)
        kubbe(vx, vy, mm(3.6), mm(2.2), mm(2.2), mm(0.9), vida, "Fp_vida", PANO_NESNE)


def kagit_mat(ad, renk, murekkep=None):
    """Kagit: lifli ton, ince kabartma; murekkep: pencere koordinatli (kameranin resmiyle birebir) basili form resmi. Arka yuz
    (katlanan kose) basisiz, bir ton koyu."""
    col = hx(renk)
    m, nt, b = _mat(ad, col, 0.88)
    _set(b, ("Specular IOR Level", "Specular"), 0.25)
    try:
        v = _koord(nt)
        lif = _gurultu(nt, v, 1400.0, 2.0, 0.6)
        leke = _gurultu(nt, v, 40.0, 3.0, 0.5)
        r = _karistir(nt, _aralik(nt, leke, 0.3, 0.7, 0.0, 1.0), tuple(c * 0.965 for c in col), col)
        r = _karistir(nt, _aralik(nt, lif, 0.3, 0.7, 0.0, 1.0), tuple(c * 0.94 for c in col), r)
        geo = _d(nt, "ShaderNodeNewGeometry")
        arka = geo.outputs["Backfacing"]
        if murekkep is not None:
            tc = _d(nt, "ShaderNodeTexCoord")
            im = _d(nt, "ShaderNodeTexImage")
            im.image = murekkep
            im.extension = 'CLIP'
            im.interpolation = 'Cubic'
            _bag(nt, tc.outputs["Window"], im.inputs["Vector"])
            # resim beyaz zemin ustune basili murekkep (alfa kullanilmaz: paketlenen resimde alfa kayboluyordu): kagitla CARPILIR.
            # Arka yuzde (katlanan kose) yok; lif koyu yerde murekkep biraz daha siner
            fac = _islem(nt, 'MULTIPLY', _islem(nt, 'SUBTRACT', 1.0, arka), _aralik(nt, lif, 0.3, 0.7, 0.85, 1.0))
            r = _karistir(nt, fac, r, im.outputs["Color"], 'MULTIPLY')
        r = _karistir(nt, _islem(nt, 'MULTIPLY', arka, 1.0), r, tuple(c * 0.90 for c in col))
        _bag(nt, r, b.inputs["Base Color"])
        _kabartma(nt, b, _islem(nt, 'ADD', lif, _islem(nt, 'MULTIPLY', leke, 0.3)), 0.10, mm(0.08))
    except Exception as e:
        log("kagit dokusu kurulamadi (duz):", ad, e)
    return m


def celik_mat():
    """Kiskacin nikel kaplama celigi: acik gri, yari metal (toon'da duz kademeli boya gibi okunur, parlama kademeli), ince firca
    izi ve lekeler."""
    col = hx('#B4BAC6')
    m, nt, b = _mat("Fp_celik", col, 0.30, metalik=0.55)
    try:
        v = _koord(nt)
        firca = _gurultu(nt, _koord(nt, (1.0, 40.0, 1.0)), 120.0, 2.0, 0.5)
        leke = _gurultu(nt, v, 60.0, 3.0, 0.6)
        r = _karistir(nt, _aralik(nt, leke, 0.35, 0.7, 0.0, 0.5), col, tuple(c * 0.80 for c in col))
        _bag(nt, r, b.inputs["Base Color"])
        _bag(nt, _aralik(nt, firca, 0.3, 0.7, 0.22, 0.40), b.inputs["Roughness"])
        _kabartma(nt, b, firca, 0.06, mm(0.05))
    except Exception as e:
        log("celik dokusu kurulamadi (duz):", e)
    return m


# ------------------------------------------------------------------ geometri
def _nesne(bm, ad, mat, liste, duz=False, pah=0.0, pah_seg=3, aci=40.0):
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
    if pah > 0:
        md = ob.modifiers.new("Pah", 'BEVEL')
        md.width = pah
        md.segments = pah_seg
        md.limit_method = 'ANGLE'
        md.angle_limit = math.radians(aci)
        try:
            ob.modifiers.new("WN", 'WEIGHTED_NORMAL').keep_sharp = True
        except Exception:
            pass
    liste.append(ob)
    return ob


def yuvarlak_kose(x0, y0, x1, y1, r, n=10):
    """Resim pikselinde (y asagi) yuvarlak koseli dikdortgen -> saat yonunun tersine (dunyada) nokta listesi (piksel)."""
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90.0), (x1 - r, y1 - r, 0.0), (x0 + r, y1 - r, 90.0), (x0 + r, y0 + r, 180.0)):
        for i in range(n + 1):
            a = math.radians(a0 + 90.0 * i / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def prizma(pts_dunya, z0, z1, ad, mat, liste, pah=0.0, pah_seg=3):
    """Duzlem cokgeni (dunya x, y; saat yonunun tersi) z0-z1 arasi dik prizma."""
    bm = bmesh.new()
    alt = [bm.verts.new((x, y, z0)) for x, y in pts_dunya]
    ust = [bm.verts.new((x, y, z1)) for x, y in pts_dunya]
    n = len(pts_dunya)
    bm.faces.new(ust)
    bm.faces.new(list(reversed(alt)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((alt[i], alt[j], ust[j], ust[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return _nesne(bm, ad, mat, liste, duz=True, pah=pah, pah_seg=pah_seg)


def _ccw(pts):
    a = 0.0
    for i in range(len(pts)):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        a += x0 * y1 - x1 * y0
    return pts if a > 0 else list(reversed(pts))


def kagit_yaprak(x0, y0, x1, y1, z, mat, ad, kose=0.0, aci=170.0, don=0.0, kayma=(0.0, 0.0)):
    """Tek yuzlu kagit (piksel dikdortgeni). kose > 0: sag alt kose katlanir (kat cizgisi u + v = kose; u sag kenardan, v alt
    kenardan uzaklik), katlanan ucgen kat cizgisi etrafinda 'aci' derece doner (180 = kagidin ustune tam yatar)."""
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    ca, sa = math.cos(math.radians(don)), math.sin(math.radians(don))

    def p(px, py):
        dx, dy = px - cx, py - cy
        rx, ry = cx + dx * ca - dy * sa + kayma[0], cy + dx * sa + dy * ca + kayma[1]
        return pw(rx, ry)
    bm = bmesh.new()
    if kose > 0:
        ana = [(x0, y0), (x1, y0), (x1, y1 - kose), (x1 - kose, y1), (x0, y1)]
    else:
        ana = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    ana_d = _ccw([p(a, b) for a, b in ana])
    # duz parca: ince izgaraya bolunur (golge ve kabartma duzgun; cok kenarli tek yuz yerine)
    f = bm.faces.new([bm.verts.new((x, y, z)) for x, y in ana_d])
    bmesh.ops.triangulate(bm, faces=[f])
    if kose > 0:
        a = Vector(p(x1, y1 - kose) + (z,))
        b = Vector(p(x1 - kose, y1) + (z,))
        c = Vector(p(x1, y1) + (z,))
        orta = (a + b) * 0.5
        n = (c - orta)
        n.z = 0.0
        d = n.length
        n.normalize()
        t = math.radians(aci)
        # kivrim: kat cizgisinden uca dogru birkac sira (hafif kavis: ucta biraz daha kalkik)
        sira = 6
        satirlar = []
        for i in range(sira + 1):
            s = i / float(sira)
            tt = t - math.radians(8.0) * s * s
            yer = []
            for u in (0.0, 1.0):
                # ucgenin bu siradaki kenar noktalari: kat cizgisinden c'ye dogru daralir
                taban = a.lerp(c, s) if u == 0.0 else b.lerp(c, s)
                dd = (taban - orta).dot(n)
                kat = taban - n * dd
                yer.append(kat + n * (dd * math.cos(tt)) + Vector((0.0, 0.0, dd * math.sin(tt))))
            satirlar.append(yer)
        vs = [[bm.verts.new(tuple(q)) for q in sat] for sat in satirlar]
        for i in range(sira):
            a0, b0 = vs[i]
            a1, b1 = vs[i + 1]
            if i == sira - 1:
                bm.faces.new((a0, b0, a1))
            else:
                bm.faces.new((a0, b0, b1, a1))
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-7)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    # butun yuzler yukari baksin (arka yuz = katlanan kosenin altta kalan yuzu)
    for fc in bm.faces:
        fc.normal_update()
    bm.normal_update()
    ob = _nesne(bm, ad, mat, PANO_NESNE, duz=True)
    # duz parcanin normali +z olmali; tersse cevir
    me = ob.data
    if len(me.polygons) and me.polygons[0].normal.z < 0:
        bm2 = bmesh.new()
        bm2.from_mesh(me)
        bmesh.ops.reverse_faces(bm2, faces=bm2.faces[:])
        bm2.to_mesh(me)
        bm2.free()
    return ob


def boru_yol(pts, r, mat, ad, liste, segs=14):
    """Yol boyunca boru (paralel tasinan kesit)."""
    P = [Vector(q) for q in pts]
    n = len(P)
    T = []
    for i in range(n):
        a = P[i - 1] if i > 0 else P[i]
        b = P[i + 1] if i < n - 1 else P[i]
        T.append((b - a).normalized())
    ref = Vector((0, 0, 1)) if abs(T[0].z) < 0.9 else Vector((1, 0, 0))
    nr = T[0].cross(ref).normalized()
    bm = bmesh.new()
    hal = []
    for i in range(n):
        t = T[i]
        nr = (nr - t * nr.dot(t)).normalized()
        bn = t.cross(nr).normalized()
        hal.append([bm.verts.new(tuple(P[i] + nr * (r * math.cos(2 * math.pi * k / segs)) + bn * (r * math.sin(2 * math.pi * k / segs))))
                    for k in range(segs)])
    for i in range(n - 1):
        for k in range(segs):
            k2 = (k + 1) % segs
            bm.faces.new((hal[i][k], hal[i][k2], hal[i + 1][k2], hal[i + 1][k]))
    bm.faces.new(list(reversed(hal[0])))
    bm.faces.new(hal[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return _nesne(bm, ad, mat, liste)


def kubbe(x, y, z, rx, ry, rz, mat, ad, liste):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=1.0)
    for v in bm.verts:
        v.co = Vector((x + v.co.x * rx, y + v.co.y * ry, z + v.co.z * rz))
    return _nesne(bm, ad, mat, liste)


def silindir_x(x0, x1, y, z, r, mat, ad, liste, segs=28):
    bm = bmesh.new()
    a = [bm.verts.new((x0, y + r * math.cos(2 * math.pi * k / segs), z + r * math.sin(2 * math.pi * k / segs))) for k in range(segs)]
    b = [bm.verts.new((x1, y + r * math.cos(2 * math.pi * k / segs), z + r * math.sin(2 * math.pi * k / segs))) for k in range(segs)]
    for k in range(segs):
        k2 = (k + 1) % segs
        bm.faces.new((a[k], a[k2], b[k2], b[k]))
    bm.faces.new(list(reversed(a)))
    bm.faces.new(b)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return _nesne(bm, ad, mat, liste, pah=mm(0.5), pah_seg=2)


# ------------------------------------------------------------------ basili form (murekkep resmi; numpy)
def murekkep_dizisi(W, H, np):
    """(H, W, 4) duz alfa, satirlar USTTEN asagi; 1024 tabanli yerlesim W'ye olceklenir."""
    k = W / TABAN
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    yy = (yy + 0.5) / k
    xx = (xx + 0.5) / k
    rng = np.random.default_rng(7)
    out = np.zeros((H, W, 4), dtype=np.float32)
    mavi = np.array(hx('#4A5FA6'), dtype=np.float32)
    acik_mavi = np.array(hx('#8C9BCB'), dtype=np.float32)
    kirmizi = np.array(hx('#C2453B'), dtype=np.float32)
    gri = np.array(hx('#5B5A66'), dtype=np.float32)
    # Blender resmi dogrusal renk ister (resim sRGB isaretli, renk degerleri goruntu degeri): hx dogrusal verdi -> sRGB'ye
    def srgb(c):
        c = np.clip(c, 0, 1)
        return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055)
    mavi, acik_mavi, kirmizi, gri = srgb(mavi), srgb(acik_mavi), srgb(kirmizi), srgb(gri)

    def koy(maske, renk, alfa=1.0):
        a = np.clip(maske, 0, 1) * alfa
        eski = out[..., 3]
        yeni = a + eski * (1 - a)
        out[..., :3] = (out[..., :3] * (eski * (1 - a))[..., None] + renk * a[..., None]) / np.maximum(yeni, 1e-6)[..., None]
        out[..., 3] = yeni

    def cizgi_y(y, x0, x1, kal, renk, alfa=1.0):
        m = np.clip(kal / 2.0 + 0.5 / k - np.abs(yy - y), 0, 1) * k
        m = np.clip(m, 0, 1) * (xx >= x0) * (xx <= x1)
        koy(m, renk, alfa)

    def cizgi_x(x, y0, y1, kal, renk, alfa=1.0):
        m = np.clip((kal / 2.0 + 0.5 / k - np.abs(xx - x)) * k, 0, 1) * (yy >= y0) * (yy <= y1)
        koy(m, renk, alfa)

    def kutu(x0, y0, x1, y1, renk, alfa=1.0):
        koy(((xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1)).astype(np.float32), renk, alfa)

    x0, y0, x1, y1 = KAGIT
    # cerceve (ikili cizgi)
    cx0, cy0, cx1, cy1 = x0 + 22, y0 + 18, x1 - 22, y1 - 20
    for (a, kal) in ((0.0, 2.4), (6.0, 1.0)):
        cizgi_y(cy0 + a, cx0 + a, cx1 - a, kal, mavi)
        cizgi_y(cy1 - a, cx0 + a, cx1 - a - (KOSE + 10 if a == 0 else KOSE + 4), kal, mavi)
        cizgi_x(cx0 + a, cy0 + a, cy1 - a, kal, mavi)
        cizgi_x(cx1 - a, cy0 + a, cy1 - a - (KOSE + 10 if a == 0 else KOSE + 4), kal, mavi)
    # (u269: ust bant ve alt imza satirlari kaldirildi: arayuzun yazilariyla cakisiyordu)
    # sol kenarda kirmizi kenar cizgisi (sol dilimde: < 90)
    cizgi_x(x0 + 18, cy0 + 30, cy1 - 14, 1.6, kirmizi, 0.75)
    # sol ust: form numarasi (sahte yazi: kisa bloklar)
    def sahte_yazi(x, y, en, boy, renk, alfa=0.9, tohum=0):
        r = np.random.default_rng(tohum)
        xc = x
        while xc < x + en:
            w = float(r.uniform(3.0, 9.0)) * boy / 8.0
            kutu(xc, y, min(x + en, xc + w), y + boy, renk, alfa)
            xc += w + boy * 0.35 + (boy * 0.6 if r.random() < 0.18 else 0.0)
    sahte_yazi(cx0 + 16, cy0 - 13, 70, 6, gri, 0.8, 1)
    # resmi damga (sag ust kose): halkalar, ortada yildiz, halkada sahte yazi; murekkep yer yer kopuk, hafif egik
    dx, dy = DAMGA
    ac = math.radians(-14.0)
    rx = (xx - dx) * math.cos(ac) - (yy - dy) * math.sin(ac)
    ry = (xx - dx) * math.sin(ac) + (yy - dy) * math.cos(ac)
    rr = np.hypot(rx, ry)
    ang = np.arctan2(ry, rx)

    def halka(r0, kal):
        return np.clip((kal / 2.0 - np.abs(rr - r0)) * k + 0.5, 0, 1)
    dm = np.maximum(halka(48.0, 4.2), halka(38.5, 1.8))
    # halkadaki yazi: kisa yaylar
    seg = (np.mod(ang * 9.0 / math.pi + 0.3 * np.sin(ang * 23.0), 1.0) < 0.62)
    dm = np.maximum(dm, np.clip((3.0 - np.abs(rr - 43.2)) * k, 0, 1) * seg * ((ang < 2.6) | (ang > 2.95)))
    kol = 0.5 + 0.5 * np.cos(5.0 * (ang + math.pi / 2))
    dm = np.maximum(dm, np.clip((9.0 + 13.0 * kol - rr) * k, 0, 1))
    # murekkep kopuklugu: kucuk olcekli gurultu (cizim cozunurlugunde)
    g = rng.normal(0, 1, (H // 4 + 2, W // 4 + 2)).astype(np.float32)
    g = np.repeat(np.repeat(g, 4, 0), 4, 1)[:H, :W]
    g2 = rng.normal(0, 1, (H, W)).astype(np.float32)
    kopuk = np.clip((0.6 * g + 0.4 * g2 + 0.9) * 1.5, 0, 1)
    agirlik = np.clip(0.75 + 0.25 * np.cos(ang - 0.8), 0, 1)       # damga bir yana daha bastirilmis
    # u273: basili damga kaldirildi (Erman begenmedi; arayuzun "ONAYLANDI" izi var). Isterse: DAMGA_BASILI = True
    if DAMGA_BASILI:
        koy(dm * kopuk, kirmizi, 0.82 * 1.0)
        out[..., 3] *= np.where(dm > 0, agirlik, 1.0)
    return out


# ------------------------------------------------------------------ sahne
def kur_sahne():
    global SC
    SC = bpy.data.scenes.new("KurulumForm_tmp")
    win = bpy.context.window
    if win:
        win.scene = SC
    w = bpy.data.worlds.new("KurulumForm_World")
    try:
        w.use_nodes = True
    except Exception:
        pass
    SC.world = w
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.80, 0.84, 1.0, 1.0)
        bg.inputs[1].default_value = float(AYAR['gok'])
    r = SC.render
    r.engine = 'CYCLES'
    r.film_transparent = True
    r.resolution_percentage = 100
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGBA'
    try:
        SC.view_settings.view_transform = 'Standard'
        SC.view_settings.look = 'None'
    except Exception:
        pass
    SC.view_settings.exposure = 0.0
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
    cd = bpy.data.cameras.new("KurulumForm_Cam")
    cd.type = 'ORTHO'
    cd.clip_start = 0.01
    cd.clip_end = 5.0
    _MADE['cameras'].append(cd)
    cam = bpy.data.objects.new("KurulumForm_Cam", cd)
    SC.collection.objects.link(cam)
    SC.camera = cam
    cam.rotation_euler = (0.0, 0.0, 0.0)
    # gunes: sol ustten (kurulum garajinda isik soldaki kapidan)
    ld = bpy.data.lights.new("Fp_gunes", 'SUN')
    ld.energy = float(AYAR['gunes'])
    ld.color = (1.0, 0.95, 0.88)
    ld.angle = math.radians(0.8)
    _MADE['lights'].append(ld)
    lo = bpy.data.objects.new("Fp_gunes", ld)
    SC.collection.objects.link(lo)
    yuk = math.radians(float(AYAR['gunes_yukseklik']))
    yon = Vector((math.cos(yuk) * 0.62, -math.cos(yuk) * 0.78, -math.sin(yuk))).normalized()
    lo.rotation_euler = yon.to_track_quat('-Z', 'Y').to_euler()
    return cam


def kur_pano(murekkep):
    s = float(AYAR['olcek']) / TABAN           # metre / piksel
    kal = mm(3.6)
    pts = _ccw([pw(x, y) for x, y in yuvarlak_kose(*PANO, PANO_R)])
    prizma(pts, 0.0, kal, "Fp_pano", mazonit_mat(), PANO_NESNE, pah=mm(1.4), pah_seg=4)
    vidalar_kur()      # u272: sol ustteki etiket kaldirildi (Erman begenmedi); yalniz vidalar
    alt_k = kagit_mat("Fp_kagit_alt", '#D6CDB8')
    ust_k = kagit_mat("Fp_kagit", '#E4DAC2', murekkep)
    x0, y0, x1, y1 = KAGIT
    kagit_yaprak(x0 + 2, y0 + 4, x1 - 2, y1 + 3, kal + mm(0.5), alt_k, "Fp_kagit_alt", don=-0.55, kayma=(-3.0, 3.0))
    kagit_yaprak(x0, y0, x1, y1, kal + mm(1.1), ust_k, "Fp_kagit", kose=KOSE, aci=168.0)
    _ = s


def kur_klips():
    m = celik_mat()
    s = float(AYAR['olcek']) / TABAN

    def z(px):
        return px * s
    # plaka: alt kenari (kagida bastiran dudak) hafif asagi kivrik; ust kenar menteseye sarili
    pts = _ccw([kw(x, y) for x, y in yuvarlak_kose(42.0, 92.0, 278.0, 172.0, 16.0)])
    prizma(pts, mm(0.6), mm(2.4), "Fp_klips_plaka", m, KLIPS_NESNE, pah=mm(0.9), pah_seg=3)
    # plakanin ortasinda kabartma (pres izi) ve iki yanda boyuna oluk kabartisi
    cx, cy = kw(160.0, 136.0)
    kubbe(cx, cy, mm(2.4), z(46.0), z(15.0), mm(1.1), m, "Fp_klips_kabartma", KLIPS_NESNE)
    for px in (86.0, 234.0):
        rx, ry = kw(px, 134.0)
        kubbe(rx, ry, mm(2.4), z(8.0), z(8.0), mm(1.4), m, "Fp_klips_percin", KLIPS_NESNE)
    # mentese borusu (plakanin ust kenarinda, x boyunca) ve yan kulaklar
    _, hy = kw(0.0, 92.0)
    hx0, _ = kw(62.0, 0.0)
    hx1, _ = kw(258.0, 0.0)
    silindir_x(hx0, hx1, hy, mm(4.2), z(11.0), m, "Fp_klips_mentese", KLIPS_NESNE)
    for px in (56.0, 264.0):
        a, _ = kw(px - 6.0, 0.0)
        b, _ = kw(px + 6.0, 0.0)
        silindir_x(a, b, hy, mm(4.2), z(14.0), m, "Fp_klips_kulak", KLIPS_NESNE)
    # tel kol: menteseden yukari kalkan yuvarlak koseli U
    yol = [(222.0, 96.0), (222.0, 50.0)]
    for i in range(1, 9):
        a = math.radians(-90.0 * i / 8.0)
        yol.append((196.0 + 26.0 * math.cos(a), 50.0 + 26.0 * math.sin(a)))
    yol.append((124.0, 24.0))
    for i in range(1, 9):
        a = math.radians(-90.0 - 90.0 * i / 8.0)
        yol.append((124.0 + 26.0 * math.cos(a), 50.0 + 26.0 * math.sin(a)))
    yol.append((98.0, 96.0))
    yol3 = []
    for x, y in yol:
        wx, wy = kw(x, y)
        kalk = max(0.0, (96.0 - y) / 74.0)
        yol3.append((wx, wy, mm(4.2) + mm(4.0) * kalk))
    boru_yol(yol3, z(5.0), m, "Fp_klips_kol", KLIPS_NESNE)


def lake_mat():
    """Kirmizi lake (damganin topuzu): parlak kaplama, cok hafif ton dalgasi."""
    col = hx('#B8322C')
    m, nt, b = _mat("Fp_lake", col, 0.22, kaplama=0.6)
    try:
        g = _gurultu(nt, _koord(nt), 30.0, 2.0, 0.5)
        _bag(nt, _karistir(nt, _aralik(nt, g, 0.3, 0.7, 0.0, 1.0), tuple(c * 0.9 for c in col), col), b.inputs["Base Color"])
    except Exception as e:
        log("lake dokusu kurulamadi:", e)
    return m


def kayin_mat():
    """Acik kayin ahsap (damganin sapi ve govdesi): ince damar, hafif cila."""
    col = hx('#C9955C')
    m, nt, b = _mat("Fp_kayin", col, 0.45, kaplama=0.2)
    try:
        v = _koord(nt, (1.0, 1.0, 14.0))
        wv = _d(nt, "ShaderNodeTexWave", {"Scale": 40.0, "Distortion": 6.0, "Detail": 3.0}, wave_type='BANDS')
        _bag(nt, v, wv.inputs["Vector"])
        r = _karistir(nt, _aralik(nt, wv.outputs["Fac"], 0.2, 0.9, 0.0, 0.6), col, tuple(c * 0.72 for c in col))
        ince = _gurultu(nt, _koord(nt), 900.0, 2.0, 0.6)
        r = _karistir(nt, _aralik(nt, ince, 0.4, 0.7, 0.0, 0.3), r, tuple(c * 0.8 for c in col))
        _bag(nt, r, b.inputs["Base Color"])
        _kabartma(nt, b, ince, 0.08, mm(0.05))
    except Exception as e:
        log("kayin dokusu kurulamadi:", e)
    return m


def duz_mat(ad, renk, puruz, metalik=0.0, kaplama=0.0, gurultu=0.0):
    col = hx(renk)
    m, nt, b = _mat(ad, col, puruz, metalik=metalik, kaplama=kaplama)
    if gurultu > 0:
        try:
            g = _gurultu(nt, _koord(nt), 400.0, 3.0, 0.6)
            _bag(nt, _karistir(nt, _aralik(nt, g, 0.3, 0.7, 0.0, 1.0), tuple(c * (1 - gurultu) for c in col), col), b.inputs["Base Color"])
            _kabartma(nt, b, g, 0.15, mm(0.1))
        except Exception as e:
            log("doku kurulamadi:", ad, e)
    return m


def silindir_z(x, y, z0, z1, r, mat, ad, liste, segs=40, r_ust=None, pah=mm(0.8)):
    bm = bmesh.new()
    r2 = r if r_ust is None else r_ust
    a = [bm.verts.new((x + r * math.cos(2 * math.pi * k / segs), y + r * math.sin(2 * math.pi * k / segs), z0)) for k in range(segs)]
    b = [bm.verts.new((x + r2 * math.cos(2 * math.pi * k / segs), y + r2 * math.sin(2 * math.pi * k / segs), z1)) for k in range(segs)]
    for k in range(segs):
        k2 = (k + 1) % segs
        bm.faces.new((a[k], a[k2], b[k2], b[k]))
    bm.faces.new(list(reversed(a)))
    bm.faces.new(b)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return _nesne(bm, ad, mat, liste, pah=pah, pah_seg=3)


def kutu_rr(cx, cy, w, h, z0, z1, r, mat, ad, liste, pah=mm(0.8)):
    """Yuvarlak koseli kutu (dunya olcusu, metre)."""
    pts = []
    for qx, qy, a0 in ((w / 2 - r, h / 2 - r, 0.0), (-w / 2 + r, h / 2 - r, 90.0), (-w / 2 + r, -h / 2 + r, 180.0), (w / 2 - r, -h / 2 + r, 270.0)):
        for i in range(9):
            a = math.radians(a0 + 90.0 * i / 8)
            pts.append((cx + qx + r * math.cos(a), cy + qy + r * math.sin(a)))
    return prizma(pts, z0, z1, ad, mat, liste, pah=pah, pah_seg=3)


def kur_damga():
    """Kirmizi murekkep istampasi (teneke) ve ustunde duran lastik damga. Olculer gercek (cm)."""
    L = DAMGA_NESNE
    x, y = DAMGA_X, 0.0
    teneke = duz_mat("Fp_teneke", '#8E949E', 0.32, metalik=0.7)
    kece = duz_mat("Fp_kece", '#A3221F', 0.85, gurultu=0.25)
    kaucuk = duz_mat("Fp_kaucuk", '#7A2421', 0.7)
    piri = duz_mat("Fp_pirinc", '#C9A24A', 0.3, metalik=0.85)
    # istampa: teneke kutu (alt), ustte murekkepli kece, arkada acik kapak
    kutu_rr(x, y, mm(96), mm(66), 0.0, mm(11), mm(6), teneke, "Fp_istampa", ISTAMPA_NESNE, pah=mm(1.2))
    kutu_rr(x, y, mm(86), mm(56), mm(11), mm(12.4), mm(4), kece, "Fp_istampa_kece", ISTAMPA_NESNE, pah=mm(0.6))
    # (u269: acik kapak kaldirildi: kameraya bakan ici koyu bir dikdortgen gibi duruyordu)
    # damga: kece uzerinde, hafif sola kayik ve donuk
    dx, dy, z = x - mm(6), y - mm(2), mm(12.4)
    don = math.radians(-14.0)
    parcalar = []
    parcalar.append(kutu_rr(0, 0, mm(62), mm(40), 0.0, mm(4), mm(3), kaucuk, "Fp_damga_lastik", L, pah=mm(0.5)))
    parcalar.append(kutu_rr(0, 0, mm(64), mm(42), mm(4), mm(21), mm(4), kayin_mat(), "Fp_damga_govde", L, pah=mm(2.0)))
    plaka = kutu_rr(0, -mm(21.2), mm(40), mm(1.2), mm(8), mm(17), mm(0.5), piri, "Fp_damga_plaka", L, pah=mm(0.3))
    parcalar.append(plaka)
    parcalar.append(silindir_z(0, 0, mm(21), mm(46), mm(9.5), kayin_mat(), "Fp_damga_boyun", L, r_ust=mm(8.0), pah=mm(1.2)))
    parcalar.append(silindir_z(0, 0, mm(44), mm(47), mm(10.5), lake_mat(), "Fp_damga_bilezik", L, pah=mm(1.0)))
    topuz = kubbe(0, 0, mm(58), mm(19), mm(19), mm(14), lake_mat(), "Fp_damga_topuz", L)
    parcalar.append(topuz)
    for o in parcalar:
        o.rotation_euler = (0.0, 0.0, don)
        o.location = (dx, dy, z)
    # u306: damganin onundeki pirinc plakada kabartma "Order Please" (Erman'in isaretledigi yer). Plakanin on yuzu -Y'ye bakar;
    # yazi egrisi XY'de cizilir, X'te 90 derece dikilir, damgayla birlikte don kadar doner.
    yazi_plaka(L, dx, dy, z, don)


def _damga_fontu():
    adaylar = [r"C:\Windows\Fonts\ariblk.ttf", r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\segoeuib.ttf",
               "/System/Library/Fonts/Supplemental/Arial Black.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"]
    for yol in adaylar:
        if os.path.isfile(yol):
            try:
                return bpy.data.fonts.load(yol, check_existing=True)
            except Exception as e:
                log("yazi tipi acilamadi:", yol, e)
    return None


def yazi_plaka(L, dx, dy, z, don):
    try:
        cv = bpy.data.curves.new("Fp_damga_yazi", 'FONT')
        cv.body = "Order Please"
        f = _damga_fontu()
        if f is not None:
            cv.font = f
        cv.size = mm(5.6)
        cv.align_x = 'CENTER'
        cv.align_y = 'CENTER'
        cv.extrude = mm(0.25)
        cv.bevel_depth = mm(0.08)
        ob = bpy.data.objects.new("Fp_damga_yazi", cv)
        SC.collection.objects.link(ob)
        ob.data.materials.append(duz_mat("Fp_damga_yazi", '#F3D683', 0.3, metalik=0.6))
        lx, ly, lz = 0.0, -mm(21.2) - mm(0.9), mm(12.5)
        ca, sa = math.cos(don), math.sin(don)
        ob.rotation_euler = (math.pi / 2.0, 0.0, don)
        ob.location = (dx + lx * ca - ly * sa, dy + lx * sa + ly * ca, z + lz)
        # plakaya sigsin: genisligi 36 mm'yi asarsa kucult
        bpy.context.view_layer.update()
        gen = ob.dimensions.x
        if gen > mm(36.0):
            k = mm(36.0) / gen
            ob.scale = (k, k, 1.0)
        L.append(ob)
    except Exception as e:
        log("damga yazisi kurulamadi:", e)


def kur_damga_isik():
    """Damga icin hafif on dolgu (kameraya bakan yuzler simsiyah kalmasin)."""
    ld = bpy.data.lights.new("Fp_on_dolgu", 'AREA')
    ld.energy = 0.6
    ld.size = 0.3
    ld.color = (0.9, 0.92, 1.0)
    _MADE['lights'].append(ld)
    lo = bpy.data.objects.new("Fp_on_dolgu", ld)
    SC.collection.objects.link(lo)
    lo.location = (DAMGA_X + 0.05, -0.35, 0.25)
    d = (Vector((DAMGA_X, 0.0, 0.03)) - lo.location).normalized()
    lo.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    DAMGA_ISIK.append(lo)


# ------------------------------------------------------------------ u276 arayuz esyalari
class Kadraj:
    """Bir esyanin resmi: W x H taban piksel, metre / piksel pano ile ayni; dunyada (cx, 0) merkezli."""
    def __init__(self, cx, W, H):
        self.cx, self.W, self.H = cx, float(W), float(H)
        self.m = float(AYAR['olcek']) / TABAN

    def p(self, px, py):
        return (self.cx + (px - self.W / 2.0) * self.m, (self.H / 2.0 - py) * self.m)


def bant_mat():
    """Maskeleme bandi: krem, mat, ince kirisik dokusu."""
    col = hx('#DCCB9E')
    m, nt, b = _mat("Fp_bant", col, 0.7)
    try:
        g = _gurultu(nt, _koord(nt, (1.0, 8.0, 1.0)), 300.0, 2.0, 0.5)
        _bag(nt, _karistir(nt, _aralik(nt, g, 0.35, 0.65, 0.0, 1.0), tuple(c * 0.9 for c in col), col), b.inputs["Base Color"])
        _kabartma(nt, b, g, 0.12, mm(0.05))
    except Exception as e:
        log("bant dokusu kurulamadi:", e)
    return m


def dondur_dikdortgen(K, cx, cy, w, h, aci):
    a = math.radians(aci)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for dx, dy in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)):
        pts.append(K.p(cx + dx * ca - dy * sa, cy + dx * sa + dy * ca))
    return _ccw(pts)


def esya_not(K, L):
    kag = kagit_mat("Fp_not", '#EADFC6')
    pts = _ccw([K.p(x, y) for x, y in yuvarlak_kose(26.0, 22.0, 534.0, 336.0, 5.0, 4)])
    prizma(pts, 0.0, mm(0.3), "Fp_not", kag, L, pah=mm(0.15), pah_seg=2)
    bm = bant_mat()
    for cx, cy, aci in ((58.0, 40.0, -36.0), (502.0, 40.0, 36.0)):
        prizma(dondur_dikdortgen(K, cx, cy, 112.0, 34.0, aci), mm(0.3), mm(0.42), "Fp_bant", bm, L)


def esya_etiket(K, L, renk, ad):
    kart = kagit_mat("Fp_etiket_" + ad, renk)
    x0, y0, x1, y1, kes = 60.0, 16.0, 462.0, 126.0, 26.0
    pts = _ccw([K.p(x, y) for x, y in ((x0 + kes, y0), (x1 - 6, y0), (x1, y0 + 6), (x1, y1 - 6), (x1 - 6, y1), (x0 + kes, y1),
                                         (x0, y1 - kes), (x0, y0 + kes))])
    prizma(pts, 0.0, mm(0.45), "Fp_etiket", kart, L, pah=mm(0.2), pah_seg=2)
    ex, ey = 100.0, 71.0
    pul = kagit_mat("Fp_pul", '#D8C29A')
    wx, wy = K.p(ex, ey)
    silindir_z(wx, wy, mm(0.45), mm(0.6), 21.0 * K.m, pul, "Fp_pul", L, pah=mm(0.1))
    metal = duz_mat("Fp_halka", '#C9A24A', 0.3, metalik=0.85)
    silindir_z(wx, wy, mm(0.6), mm(1.2), 11.0 * K.m, metal, "Fp_halka", L, pah=mm(0.3))
    delik = duz_mat("Fp_delik", '#1E1A24', 0.9)
    silindir_z(wx, wy, mm(1.2), mm(1.25), 6.5 * K.m, delik, "Fp_delik", L, pah=0.0)
    ip = duz_mat("Fp_ip", '#EFE8D8', 0.9, gurultu=0.15)
    yol = []
    for i in range(14):
        t = i / 13.0
        px = ex - t * 92.0
        py = ey - 18.0 * math.sin(t * math.pi) + t * 14.0
        x, y = K.p(px, py)
        yol.append((x, y, mm(1.6) + mm(1.2) * math.sin(t * math.pi)))
    boru_yol(yol, 2.6 * K.m, ip, "Fp_ip", L, segs=10)


def yildiz_pts(K, cx, cy, ro, ri, n=5, don=-90.0):
    pts = []
    for i in range(2 * n):
        r = ro if i % 2 == 0 else ri
        a = math.radians(don + 180.0 * i / n)
        pts.append(K.p(cx + r * math.cos(a), cy + r * math.sin(a)))
    return _ccw(pts)


def esya_jeton(K, L):
    altin = duz_mat("Fp_altin", '#E2B03A', 0.28, metalik=0.6)
    koyu = duz_mat("Fp_altin_koyu", '#B98222', 0.35, metalik=0.6)
    wx, wy = K.p(60.0, 60.0)
    silindir_z(wx, wy, 0.0, mm(3.0), 50.0 * K.m, altin, "Fp_jeton", L, segs=56, pah=mm(1.0))
    silindir_z(wx, wy, mm(3.0), mm(3.15), 41.0 * K.m, koyu, "Fp_jeton_cukur", L, segs=56, pah=0.0)
    prizma(yildiz_pts(K, 60.0, 60.0, 33.0, 14.0), mm(3.15), mm(4.4), "Fp_jeton_yildiz", altin, L, pah=mm(0.7), pah_seg=3)


def esya_dymo(K, L, renk, ad):
    """u283: etiket makinesi bandi (Dymo gibi): parlak, hafif kabarik plastik serit; uclari egik kesik, yuzeyde ince boyuna
    cizgiler (bandin dokusu). Yazi arayuzde (beyaz, kabartma gibi)."""
    col = hx(renk)
    m, nt, b = _mat("Fp_dymo_" + ad, col, 0.28, kaplama=0.45)
    try:
        cizgi = _gurultu(nt, _koord(nt, (1.0, 220.0, 1.0)), 2.0, 1.0, 0.5)
        leke = _gurultu(nt, _koord(nt), 60.0, 3.0, 0.6)
        r = _karistir(nt, _aralik(nt, leke, 0.35, 0.65, 0.0, 1.0), tuple(c * 0.86 for c in col), col)
        _bag(nt, r, b.inputs["Base Color"])
        _kabartma(nt, b, cizgi, 0.08, mm(0.03))
    except Exception as e:
        log("dymo dokusu kurulamadi:", e)
    x0, y0, x1, y1 = 18.0, 22.0, 502.0, 86.0
    pts = _ccw([K.p(x, y) for x, y in ((x0 + 10, y0), (x1, y0 + 2), (x1 - 8, y1), (x0, y1 - 1))])
    prizma(pts, 0.0, mm(0.55), "Fp_dymo", m, L, pah=mm(0.25), pah_seg=3)


def esya_levha(K, L):
    """u284: duvara vidalanmis tahta levha (anahtar askisinin tahtasi gibi acik cam): pahli kenarlar, damar, iki uçta vida."""
    agac = mazonit_mat('#B58250', "Fp_levha")
    pts = _ccw([K.p(x, y) for x, y in yuvarlak_kose(16.0, 18.0, 544.0, 128.0, 10.0, 6)])
    prizma(pts, 0.0, mm(5.0), "Fp_levha", agac, L, pah=mm(1.6), pah_seg=4)
    vida = duz_mat("Fp_levha_vida", '#8E949E', 0.35, metalik=0.8)
    yiv = duz_mat("Fp_levha_yiv", '#3A3640', 0.6)
    for px in (44.0, 516.0):
        vx, vy = K.p(px, 73.0)
        kubbe(vx, vy, mm(5.0), 8.0 * K.m, 8.0 * K.m, mm(1.0), vida, "Fp_levha_vida", L)
        prizma(dondur_dikdortgen(K, px, 73.0, 12.0, 2.4, 30.0 if px < 100 else -20.0), mm(5.9), mm(6.05), "Fp_levha_yiv", yiv, L)


def esya_etiketlik(K, L):
    """u284: dosya dolabi / klasor etiketligi: pirinc cerceve (ince oluklu kenarlar), icinde krem etiket karti, iki uçta perçin."""
    piri = duz_mat("Fp_etiketlik", '#D6B266', 0.3, metalik=0.4)
    kart = kagit_mat("Fp_etiketlik_kart", '#EFE6D0')
    pts = _ccw([K.p(x, y) for x, y in yuvarlak_kose(14.0, 16.0, 546.0, 104.0, 6.0, 4)])
    prizma(pts, 0.0, mm(0.8), "Fp_etiketlik_taban", piri, L, pah=mm(0.3), pah_seg=2)
    pts = _ccw([K.p(x, y) for x, y in yuvarlak_kose(44.0, 26.0, 516.0, 94.0, 2.0, 2)])
    prizma(pts, mm(0.8), mm(1.0), "Fp_etiketlik_kart", kart, L)
    for (x0, y0, x1, y1) in ((14.0, 16.0, 546.0, 27.0), (14.0, 93.0, 546.0, 104.0), (14.0, 27.5, 45.0, 92.5), (515.0, 27.5, 546.0, 92.5)):
        pts = _ccw([K.p(x, y) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])
        prizma(pts, mm(0.8), mm(1.9), "Fp_etiketlik_cerceve", piri, L, pah=mm(0.45), pah_seg=3)
    for px in (29.0, 531.0):
        vx, vy = K.p(px, 60.0)
        kubbe(vx, vy, mm(1.9), 6.0 * K.m, 6.0 * K.m, mm(0.9), piri, "Fp_etiketlik_percin", L)


def esya_anahtarlik(K, L):
    """u284: anahtar etiketi (anahtar askisindaki gibi plastik, mavi): bir ucu sivri yuvarlak, halka deligi, celik halka."""
    plas = duz_mat("Fp_anahtarlik", '#3F6FB8', 0.32, kaplama=0.35, gurultu=0.05)
    # govde: sag ucu pahli dikdortgen + sol ucta yuvarlak (silindir; ust yuzu bir tik asagida: ust uste binen yuzler titremesin)
    pts = _ccw([K.p(x, y) for x, y in ((72.0, 14.0), (276.0, 14.0), (288.0, 26.0), (288.0, 94.0), (276.0, 106.0), (72.0, 106.0))])
    prizma(pts, 0.0, mm(1.6), "Fp_anahtarlik", plas, L, pah=mm(0.5), pah_seg=3)
    cx, cy = K.p(72.0, 60.0)
    silindir_z(cx, cy, 0.0, mm(1.58), 46.0 * K.m, plas, "Fp_anahtarlik_uc", L, segs=48, pah=mm(0.5))
    delik = duz_mat("Fp_anahtarlik_delik", '#1E1A24', 0.9)
    wx, wy = K.p(59.0, 60.0)
    silindir_z(wx, wy, mm(1.6), mm(1.65), 10.0 * K.m, delik, "Fp_anahtarlik_delik", L, pah=0.0)
    celik = duz_mat("Fp_anahtarlik_halka", '#AEB3BC', 0.25, metalik=0.9)
    # u290: halka DELIKTEN gecer: sag ucu (a = 0) deligin ortasinda; ust yarisi etiketin ustunde kavislenir, alt yarisi
    # delikten asagi inip etiketin ALTINDAN dolasir (gorunmez), etiketin sol ucunda tekrar gorunur. (u289'da halka
    # etiketin ustunde duruyordu, delik bos kaliyordu.)
    yol = []
    for i in range(65):
        a = -math.pi + 2 * math.pi * i / 64.0
        x, y = K.p(38.0 + 21.0 * math.cos(a), 60.0 + 21.0 * math.sin(a))
        if a >= 0.0:
            z = mm(1.7) - mm(2.8) * math.sin(a)      # delikten asagi, etiketin altina
        else:
            z = mm(1.7) + mm(1.0) * math.sin(-a)     # etiketin ustunde
        yol.append((x, y, z))
    boru_yol(yol, 2.6 * K.m, celik, "Fp_anahtarlik_halka", L, segs=10)


def esya_plastik(K, L):
    """u288: plastik tabela (ofis kapisi levhasi gibi): parlak koyu lacivert plastik, yuvarlak koseler, kenarda kabarik dudak,
    iki ucta beyaz vida kapagi. Yazi arayuzde beyaz (oyma gibi)."""
    col = hx('#23366E')
    m, nt, b = _mat("Fp_plastik", col, 0.16, kaplama=0.7)
    try:
        g = _gurultu(nt, _koord(nt), 80.0, 2.0, 0.5)
        _bag(nt, _karistir(nt, _aralik(nt, g, 0.4, 0.6, 0.0, 1.0), tuple(c * 0.92 for c in col), col), b.inputs["Base Color"])
    except Exception as e:
        log("plastik dokusu kurulamadi:", e)
    dudak = _mat("Fp_plastik_dudak", hx('#2E4686'), 0.14, kaplama=0.7)[0]
    pts = _ccw([K.p(x, y) for x, y in yuvarlak_kose(16.0, 18.0, 544.0, 128.0, 18.0, 8)])
    prizma(pts, 0.0, mm(3.0), "Fp_plastik", m, L, pah=mm(1.2), pah_seg=4)
    pts = _ccw([K.p(x, y) for x, y in yuvarlak_kose(26.0, 28.0, 534.0, 118.0, 12.0, 8)])
    ic = _ccw([K.p(x, y) for x, y in yuvarlak_kose(32.0, 34.0, 528.0, 112.0, 9.0, 8)])
    # kabarik dudak: dis ve ic cizgi arasi ince serit (dort kenar ayri)
    for (x0, y0, x1, y1) in ((26.0, 28.0, 534.0, 34.0), (26.0, 112.0, 534.0, 118.0), (26.0, 34.0, 32.0, 112.0), (528.0, 34.0, 534.0, 112.0)):
        q = _ccw([K.p(x, y) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])
        prizma(q, mm(3.0), mm(3.5), "Fp_plastik_dudak", dudak, L, pah=mm(0.2), pah_seg=2)
    _ = (pts, ic)
    kapak = duz_mat("Fp_plastik_kapak", '#ECE8E0', 0.3, kaplama=0.4)
    for px in (50.0, 510.0):
        vx, vy = K.p(px, 73.0)
        kubbe(vx, vy, mm(3.0), 9.0 * K.m, 9.0 * K.m, mm(1.4), kapak, "Fp_plastik_kapak", L)


def kumas_mat(ad, renk):
    """Kanvas bez: iki yonlu dokuma (uzatilmis gurultuler), hafif leke, mat."""
    col = hx(renk)
    m, nt, b = _mat(ad, col, 0.92)
    _set(b, ("Sheen Weight", "Sheen"), 0.3)
    try:
        a1 = _gurultu(nt, _koord(nt, (1.0, 40.0, 1.0)), 120.0, 1.0, 0.5)
        a2 = _gurultu(nt, _koord(nt, (40.0, 1.0, 1.0)), 120.0, 1.0, 0.5)
        dok = _islem(nt, 'MULTIPLY', _islem(nt, 'ADD', a1, a2), 0.5)
        leke = _gurultu(nt, _koord(nt), 8.0, 3.0, 0.6)
        r = _karistir(nt, _aralik(nt, dok, 0.35, 0.65, 0.0, 1.0), tuple(c * 0.9 for c in col), col)
        r = _karistir(nt, _aralik(nt, leke, 0.55, 0.75, 0.0, 0.3), r, tuple(c * 0.8 for c in col))
        _bag(nt, r, b.inputs["Base Color"])
        _kabartma(nt, b, dok, 0.25, mm(0.08))
    except Exception as e:
        log("kumas dokusu kurulamadi:", e)
    return m


def esya_bez_afis(K, L):
    """u288 / u290: bez afis (kanvas pankart). u290: 9-slice YOK, arayuzde oldugu gibi gerilir (kivrimlar bozulmasin);
    resim 1280 x 180 (arayuzde ~0.5). Kumas: ust kenar iki kusgozu arasinda iple gerili, ortasi biraz sarkar; alt kenar
    agirliktan asagi kavislenir; kusgozlerinden capraz gerilme kirisiklari, ortada yumusak dikey kivrimlar. Kenar bandi
    kumasin kendisi (ayni yuzey, koyu malzeme; kivrimi izler) + kesik kesik dikis cizgisi. Dort kosede pirinc kusgozu,
    ust kosedeki kusgozlerinden yukari ip."""
    kanvas = kumas_mat("Fp_kanvas", '#F0E5C6')
    kenar = kumas_mat("Fp_kanvas_kenar", '#C0A878')
    dikis = duz_mat("Fp_kanvas_dikis", '#7A6440', 0.9)
    # u291: ustte 70 px ip payi: ipler kusgozlerinden dik yukari resmin ust kenarina kadar gider (arayuzde orada duvardaki
    # beyaz kablo kanali var; ip kanalin onunden gecip altinda dugumlenir: dugum y ~ 36)
    x0, y0, x1, y1 = 40.0, 70.0, K.W - 40.0, K.H - 34.0
    gx, gy = x1 - x0, y1 - y0
    BANT_Y, BANT_X = 13.0, 10.0
    kg = ((x0 + 18.0, y0 + 16.0), (x1 - 18.0, y0 + 16.0), (x0 + 18.0, y1 - 16.0), (x1 - 18.0, y1 - 16.0))
    px_m = K.m

    def kivrim(px, py):
        """Yuzey yuksekligi (piksel cinsinden; dunyaya px_m ile)."""
        u, v = (px - x0) / gx, (py - y0) / gy
        orta = math.sin(max(0.0, min(1.0, u)) * math.pi)
        # yumusak dikey kivrimlar (duzensiz: iki dalga), asagi dogru derinlesir
        dik = 0.55 * math.sin(px * 2 * math.pi / 170.0 + 0.4) + 0.45 * math.sin(px * 2 * math.pi / 97.0 + 1.9)
        z = 7.0 * (0.5 + 0.5 * dik) * (orta ** 0.7) * (0.45 + 0.55 * v)
        # kusgozlerinden capraz gerilme kirisiklari (ust koselerden iceri ve asagi)
        for (kx, ky, yon) in ((kg[0][0], kg[0][1], 1.0), (kg[1][0], kg[1][1], -1.0)):
            dx, dy = (px - kx) * yon, py - ky
            d = math.hypot(dx, dy)
            if dx > -10.0 and dy > -10.0:
                z += 4.0 * math.exp(-d / 170.0) * (0.5 + 0.5 * math.sin((dx * 0.55 - dy * 0.85) * 2 * math.pi / 40.0))
        # alt koselerde hafif kabarma
        for kx in (kg[2][0], kg[3][0]):
            d = math.hypot(px - kx, py - kg[2][1])
            z += 2.5 * math.exp(-d / 60.0)
        return z

    def sarkma(px, py):
        """Kenar kavisleri: ust kenar kusgozleri arasinda 5 px, alt kenar ortada 9 px asagi."""
        u = max(0.0, min(1.0, (px - x0) / gx))
        v = (py - y0) / gy
        s = math.sin(u * math.pi)
        return 5.0 * s * (1.0 - v) + 9.0 * s * v

    def nokta(px, py, dz=0.0):
        x, y = K.p(px, py + sarkma(px, py))
        return (x, y, px_m * (1.5 + kivrim(px, py)) + dz)

    nu, nv = 240, 30
    bm = bmesh.new()
    vs = []
    for j in range(nv + 1):
        vs.append([bm.verts.new(nokta(x0 + gx * i / nu, y0 + gy * j / nv)) for i in range(nu + 1)])
    for j in range(nv):
        for i in range(nu):
            f = bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
            cx, cy = x0 + gx * (i + 0.5) / nu, y0 + gy * (j + 0.5) / nv
            if cy < y0 + BANT_Y or cy > y1 - BANT_Y or cx < x0 + BANT_X or cx > x1 - BANT_X:
                f.material_index = 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces:
        f.smooth = True
    ob = _nesne(bm, "Fp_kanvas", kanvas, L)
    me = ob.data
    me.materials.append(kenar)
    # u290: kivrimlarin toon golgesi kumasin RENGINE islenir ("kat" nokta rengi, kademeli): toon gecisi sig kivrimlari tek
    # kademede eritip bezi duz kagit gibi gosteriyordu. Isik sol ustten: egim (dz/dx + dz/dy) isiga bakiyorsa acik.
    try:
        kat = me.color_attributes.new("kat", 'FLOAT_COLOR', 'POINT')
        e = 1.5
        for j in range(nv + 1):
            for i in range(nu + 1):
                px, py = x0 + gx * i / nu, y0 + gy * j / nv
                hx = (kivrim(px + e, py) - kivrim(px - e, py)) / (2 * e)
                hy = (kivrim(px, py + e) - kivrim(px, py - e)) / (2 * e)
                d = hx + hy
                t = 0.80 if d < -0.11 else (0.89 if d < -0.035 else (1.0 if d > 0.06 else 0.95))
                kat.data[j * (nu + 1) + i].color = (t, t, t, 1.0)
        for mt in (kanvas, kenar):
            nt = mt.node_tree
            b = nt.nodes.get("Principled BSDF")
            at = nt.nodes.new("ShaderNodeAttribute")
            at.attribute_name = "kat"
            giris = b.inputs["Base Color"]
            if giris.is_linked:
                kaynak = giris.links[0].from_socket
            else:
                c = giris.default_value
                rgb = nt.nodes.new("ShaderNodeRGB")
                rgb.outputs[0].default_value = (c[0], c[1], c[2], 1.0)
                kaynak = rgb.outputs[0]
            _bag(nt, _karistir(nt, 1.0, kaynak, at.outputs["Color"], 'MULTIPLY'), giris)
    except Exception as e:
        log("kanvas kivrim rengi kurulamadi:", e)
    if len(me.polygons) and me.polygons[0].normal.z < 0:
        bm2 = bmesh.new()
        bm2.from_mesh(me)
        bmesh.ops.reverse_faces(bm2, faces=bm2.faces[:])
        bm2.to_mesh(me)
        bm2.free()
    try:
        me.shade_smooth()
    except Exception:
        pass
    # kumasin kalinligi: alttan ayni yuzeyin bir kopyasi (kenarda ince koyu cizgi gibi gorunur)
    try:
        md = ob.modifiers.new("Kalinlik", 'SOLIDIFY')
        md.thickness = px_m * 1.2
        md.offset = -1.0
    except Exception as e:
        log("kanvas kalinligi kurulamadi:", e)
    # dikis: bandin ic kenarinda kesik kesik cizgi (her parca yuzeyi izleyen kisa boru)
    def dikis_cizgisi(a, b2, sabit, yatay):
        t = a
        while t + 7.0 <= b2:
            yol = []
            for k in range(3):
                q = t + 7.0 * k / 2.0
                yol.append(nokta(q, sabit, px_m * 0.6) if yatay else nokta(sabit, q, px_m * 0.6))
            boru_yol(yol, px_m * 0.9, dikis, "Fp_kanvas_dikis", L, segs=5)
            t += 13.0
    dikis_cizgisi(x0 + 26.0, x1 - 26.0, y0 + BANT_Y - 3.0, True)
    dikis_cizgisi(x0 + 26.0, x1 - 26.0, y1 - BANT_Y + 3.0, True)
    dikis_cizgisi(y0 + 22.0, y1 - 22.0, x0 + BANT_X - 3.0, False)
    dikis_cizgisi(y0 + 22.0, y1 - 22.0, x1 - BANT_X + 3.0, False)
    piri = duz_mat("Fp_kusgozu", '#C9A24A', 0.3, metalik=0.7)
    delik = duz_mat("Fp_kusgozu_delik", '#2A2430', 0.9)
    for (px, py) in kg:
        wx, wy, wz = nokta(px, py)
        silindir_z(wx, wy, wz, wz + px_m * 2.2, 10.0 * K.m, piri, "Fp_kusgozu", L, pah=px_m * 0.8)
        silindir_z(wx, wy, wz + px_m * 2.2, wz + px_m * 2.3, 5.5 * K.m, delik, "Fp_kusgozu_delik", L, pah=0.0)
    ip = duz_mat("Fp_afis_ip", '#D8CCAE', 0.9, gurultu=0.2)
    for (px, py) in (kg[0], kg[1]):
        wx, wy, wz = nokta(px, py)
        ust = py + sarkma(px, py)
        yol = []
        for i in range(16):
            t = i / 15.0
            # kusgozunden dik yukari (hafif bel verir), resmin ust kenarina 3 px kala biter
            x, y = K.p(px + 1.5 * math.sin(t * math.pi), ust - t * (ust - 3.0))
            yol.append((x, y, wz + px_m * (1.2 + 1.5 * math.sin(t * math.pi * 0.5))))
        boru_yol(yol, 2.6 * K.m, ip, "Fp_afis_ip", L, segs=8)
        # dugum: kablo kanalinin alt kenarinda (resimde y ~ 36) ipe iki tur sarilmis kisa bant + topak
        zt = wz + px_m * 2.7
        for dy in (-3.0, 3.0):
            sarim = []
            for k in range(9):
                aci = math.pi * k / 8.0
                x, y = K.p(px + 1.5 + 6.0 * math.cos(aci), 36.0 + dy + 1.5 * math.sin(aci))
                sarim.append((x, y, zt + px_m * 1.6 * math.sin(aci)))
            boru_yol(sarim, 2.4 * K.m, ip, "Fp_afis_ip", L, segs=8)
        dx_, dy_ = K.p(px + 1.5, 36.0)
        kubbe(dx_, dy_, zt, 5.0 * K.m, 5.0 * K.m, px_m * 2.5, ip, "Fp_afis_ip", L)


# ---------------------------------------------------------------- u297: rozet panosunun masasina ait esyalar
def esya_fis(K, L):
    """u297: uzun termal fis (rozet panosunda "Nasil calisir?" ve sayilar): soguk beyaz termal kagit, ustte ve altta yirtma
    disleri, uzun kenarlari hafif yukari kivrik (rulodan cikmis kagit). 9 dilim: ust / alt 60, yanlar 40 (orta duz kalir)."""
    kag = kagit_mat("Fp_fis", '#F3F0E8')
    x0, y0, x1, y1 = 30.0, 26.0, K.W - 30.0, K.H - 36.0
    nu, nv = 72, 60
    dis = 7.0

    def kivrik(px):
        q = (px - (x0 + x1) / 2.0) / ((x1 - x0) / 2.0)
        return mm(0.3) + mm(2.2) * (abs(q) ** 3)

    bm = bmesh.new()
    vs = []
    for j in range(nv + 1):
        sat = []
        for i in range(nu + 1):
            px = x0 + (x1 - x0) * i / nu
            py = y0 + (y1 - y0) * j / nv
            if j == 0:
                py -= dis * (i % 2)          # yirtma disleri (her iki sutunda bir uc)
            elif j == nv:
                py += dis * (i % 2)
            x, y = K.p(px, py)
            sat.append(bm.verts.new((x, y, kivrik(px))))
        vs.append(sat)
    for j in range(nv):
        for i in range(nu):
            bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ob = _nesne(bm, "Fp_fis", kag, L, duz=False)
    me = ob.data
    if len(me.polygons) and me.polygons[0].normal.z < 0:
        bm2 = bmesh.new()
        bm2.from_mesh(me)
        bmesh.ops.reverse_faces(bm2, faces=bm2.faces[:])
        bm2.to_mesh(me)
        bm2.free()
    try:
        md = ob.modifiers.new("Kalinlik", 'SOLIDIFY')
        md.thickness = mm(0.15)
        md.offset = -1.0
    except Exception as e:
        log("fis kalinligi kurulamadi:", e)


def esya_para_tabagi(K, L):
    """u297: deri para tabagi (rozet panosunda harcanabilir puan): koyu taba deri, kenari yuvarlak sarili (dikisli), taban
    hafif cukur. Puanin jetonu (yildiz_jeton) arayuzde sol ucta tabagin icinde durur. 9 dilim: yanlar 70, ust / alt 50."""
    deri = duz_mat("Fp_deri", '#6E4026', 0.55, kaplama=0.15, gurultu=0.35)
    deri_k = duz_mat("Fp_deri_kenar", '#55301B', 0.5, kaplama=0.2, gurultu=0.3)
    dikis = duz_mat("Fp_deri_dikis", '#E6D3A6', 0.8)
    x0, y0, x1, y1, r = 18.0, 16.0, K.W - 18.0, K.H - 16.0, 30.0
    pts = _ccw([K.p(x, y) for x, y in yuvarlak_kose(x0, y0, x1, y1, r, 10)])
    prizma(pts, 0.0, mm(1.2), "Fp_deri_taban", deri, L, pah=mm(0.4), pah_seg=2)
    yol = [K.p(x, y) for x, y in yuvarlak_kose(x0 + 7, y0 + 7, x1 - 7, y1 - 7, r - 7, 10)]
    yol = yol + [yol[0], yol[1]]
    boru_yol([(x, y, mm(2.4)) for x, y in yol], 8.0 * K.m, deri_k, "Fp_deri_kenar", L, segs=14)
    # ic kenarda kesik dikis
    ic = yuvarlak_kose(x0 + 19, y0 + 19, x1 - 19, y1 - 19, r - 19, 10)
    ic = ic + [ic[0]]
    uz = 0.0
    for (ax, ay), (bx, by) in zip(ic, ic[1:]):
        d = math.hypot(bx - ax, by - ay)
        t = 0.0
        while t + 6.0 <= d:
            if int((uz + t) / 11.0) % 1 == 0 and ((uz + t) % 11.0) < 6.0:
                p0 = K.p(ax + (bx - ax) * t / d, ay + (by - ay) * t / d)
                p1 = K.p(ax + (bx - ax) * (t + 5.0) / d, ay + (by - ay) * (t + 5.0) / d)
                boru_yol([(p0[0], p0[1], mm(1.25)), (p1[0], p1[1], mm(1.25))], 1.3 * K.m, dikis, "Fp_deri_dikis", L, segs=5)
            t += 11.0
        uz += d


def esya_silgi(K, L, kilif, ad):
    """u297: silgi (rozet panosunda "Puanlari geri al"): beyaz kaucuk govde, yuvarlatilmis kenarlar; ortasinda renkli karton
    kilif (yazi burada, beyaz), kilifin iki ucunda ince beyaz serit; sol ucu kullanilmis (egik asinmis), yaninda iki kirinti.
    9 dilim: yanlar 110 (lastik uclar), ust / alt 40."""
    lastik = duz_mat("Fp_silgi_" + ad, '#EEEBE4', 0.75, kaplama=0.05, gurultu=0.08)
    kart = kagit_mat("Fp_silgi_kilif_" + ad, kilif)
    serit = kagit_mat("Fp_silgi_serit_" + ad, '#F4F1EA')
    zh = mm(5.0)
    # govde: sol ucu asinmis (egik)
    pts = _ccw([K.p(x, y) for x, y in ((44.0, 36.0), (K.W - 30.0, 36.0), (K.W - 30.0, 114.0), (30.0, 114.0), (30.0, 60.0))])
    prizma(pts, 0.0, zh, "Fp_silgi", lastik, L, pah=mm(1.6), pah_seg=4)
    kx0, kx1 = 112.0, K.W - 112.0
    pts = _ccw([K.p(x, y) for x, y in ((kx0, 31.0), (kx1, 31.0), (kx1, 119.0), (kx0, 119.0))])
    prizma(pts, 0.0, zh + mm(0.35), "Fp_silgi_kilif", kart, L, pah=mm(0.5), pah_seg=3)
    for xx in (kx0 + 6.0, kx1 - 12.0):
        pts = _ccw([K.p(x, y) for x, y in ((xx, 33.0), (xx + 6.0, 33.0), (xx + 6.0, 117.0), (xx, 117.0))])
        prizma(pts, zh + mm(0.35), zh + mm(0.45), "Fp_silgi_serit", serit, L)
    for (cx, cy, rr) in ((16.0, 126.0, 4.0), (24.0, 134.0, 2.6)):
        wx, wy = K.p(cx, cy)
        kubbe(wx, wy, 0.0, rr * K.m, rr * K.m * 0.8, mm(0.9), lastik, "Fp_silgi_kirinti", L)


def esya_anahtar_etiket(K, L):
    """u297: araba anahtari + sari kargo etiketi (rozet panosunda "Sirketi kurmaya gec"): solda siyah plastik basli kumanda
    anahtar (iki dugme, celik ag), celik halka; etiketin deliginden gecen ip halkaya bagli. 9 dilim: sol 270, digerleri 40."""
    kart = kagit_mat("Fp_ae_kart", '#E9A93A')
    x0, y0, x1, y1, kes = 250.0, 18.0, K.W - 18.0, K.H - 18.0, 28.0
    pts = _ccw([K.p(x, y) for x, y in ((x0 + kes, y0), (x1 - 6, y0), (x1, y0 + 6), (x1, y1 - 6), (x1 - 6, y1), (x0 + kes, y1),
                                         (x0, y1 - kes), (x0, y0 + kes))])
    prizma(pts, 0.0, mm(0.45), "Fp_ae_kart", kart, L, pah=mm(0.2), pah_seg=2)
    ex, ey = x0 + 40.0, K.H / 2.0
    pul = kagit_mat("Fp_ae_pul", '#D8C29A')
    wx, wy = K.p(ex, ey)
    silindir_z(wx, wy, mm(0.45), mm(0.6), 21.0 * K.m, pul, "Fp_ae_pul", L, pah=mm(0.1))
    metal = duz_mat("Fp_ae_halka_pirinc", '#C9A24A', 0.3, metalik=0.85)
    silindir_z(wx, wy, mm(0.6), mm(1.2), 11.0 * K.m, metal, "Fp_ae_halka_pirinc", L, pah=mm(0.3))
    delik = duz_mat("Fp_ae_delik", '#1E1A24', 0.9)
    silindir_z(wx, wy, mm(1.2), mm(1.25), 6.5 * K.m, delik, "Fp_ae_delik", L, pah=0.0)
    celik = duz_mat("Fp_ae_celik", '#B7BCC4', 0.25, metalik=0.9)
    hx_, hy_, hr = 186.0, K.H / 2.0, 20.0
    yol = []
    for k in range(37):
        a = 2 * math.pi * k / 36.0
        x, y = K.p(hx_ + hr * math.cos(a), hy_ + hr * math.sin(a))
        yol.append((x, y, mm(1.8) + mm(0.5) * math.sin(a)))
    boru_yol(yol, 2.8 * K.m, celik, "Fp_ae_celik_halka", L, segs=10)
    ip = duz_mat("Fp_ae_ip", '#EFE8D8', 0.9, gurultu=0.15)
    yol = []
    for i in range(14):
        t = i / 13.0
        x, y = K.p(ex + (hx_ + hr - ex) * t, ey + 10.0 * math.sin(t * math.pi))
        yol.append((x, y, mm(1.6) + mm(1.4) * math.sin(t * math.pi)))
    boru_yol(yol, 2.6 * K.m, ip, "Fp_ae_ip", L, segs=10)
    # kumanda basi: siyah parlak plastik, halkanin solunda; ucunda halka kulagi
    plas = duz_mat("Fp_ae_plastik", '#24222A', 0.22, kaplama=0.5)
    gri = duz_mat("Fp_ae_dugme", '#4A4754', 0.35, kaplama=0.3)
    pts = _ccw([K.p(x, y) for x, y in yuvarlak_kose(62.0, 50.0, 166.0, K.H - 50.0, 26.0, 8)])
    prizma(pts, 0.0, mm(5.5), "Fp_ae_kumanda", plas, L, pah=mm(2.0), pah_seg=4)
    for bx in (96.0, 132.0):
        vx, vy = K.p(bx, K.H / 2.0)
        kubbe(vx, vy, mm(5.3), 13.0 * K.m, 13.0 * K.m, mm(1.0), gri, "Fp_ae_dugme", L)
    # celik anahtar agzi: kumandanin solundan cikar, dişli kenar
    dis = []
    for k in range(9):
        xx = 62.0 - 6.0 * k
        dis.append((xx, K.H / 2.0 - 8.0 + (4.0 if k % 2 else 0.0)))
    ust = [(62.0, K.H / 2.0 - 10.0)] + dis[1:] + [(10.0, K.H / 2.0 - 4.0), (6.0, K.H / 2.0 + 2.0), (10.0, K.H / 2.0 + 9.0),
                                                  (62.0, K.H / 2.0 + 9.0)]
    prizma(_ccw([K.p(x, y) for x, y in ust]), 0.0, mm(2.0), "Fp_ae_agiz", celik, L, pah=mm(0.4), pah_seg=2)


def esya_atasli_kart(K, L):
    """u297: atasli fis karti (rozet panosunda "Geri"): krem kart, ustte kirmizi, altta soluk mavi cizgiler; sol kenara gumus
    atas takili. 9 dilim: sol 90, digerleri 30."""
    kart = kagit_mat("Fp_kart", '#F4F0E4')
    pts = _ccw([K.p(x, y) for x, y in yuvarlak_kose(26.0, 20.0, K.W - 18.0, K.H - 18.0, 4.0, 3)])
    prizma(pts, 0.0, mm(0.4), "Fp_kart", kart, L, pah=mm(0.15), pah_seg=2)
    kirmizi = duz_mat("Fp_kart_kirmizi", '#D0574F', 0.8)
    mavi = duz_mat("Fp_kart_mavi", '#9FB6D6', 0.8)
    for yy, m in ((36.0, kirmizi), (62.0, mavi), (86.0, mavi)):
        pts = _ccw([K.p(x, y) for x, y in ((30.0, yy), (K.W - 22.0, yy), (K.W - 22.0, yy + 1.6), (30.0, yy + 1.6))])
        prizma(pts, mm(0.4), mm(0.42), "Fp_kart_cizgi", m, L)
    celik = duz_mat("Fp_atas", '#C4C9D1', 0.22, metalik=0.9)

    def yay(cx, cy, r, a0, a1, n=10):
        return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n)))
                for k in range(n + 1)]
    # atas: ic bacak asagidan yukari, ust kivrim, dis bacak asagi, alt kivrim, uzun bacak yukari (kartin ust kenarindan tasar)
    yol = [(56.0, 70.0), (56.0, 24.0)] + yay(63.0, 24.0, 7.0, 180.0, 360.0)[1:] + [(70.0, 96.0)] + yay(58.0, 96.0, 12.0, 0.0, 180.0)[1:] \
        + [(46.0, 14.0)] + yay(57.0, 14.0, 11.0, 180.0, 360.0)[1:] + [(68.0, 30.0)]
    boru_yol([K.p(x, y) + (mm(1.0),) for x, y in yol], 2.2 * K.m, celik, "Fp_atas", L, segs=10)


def esya_not_blogu(K, L):
    """u297: sari yapiskan not blogu (rozet panosunda baslik): alti ve sagi kademeli gorunen birkac yaprak, ustte yapiskan
    serit (bir ton koyu), soluk mavi cizgiler. 9 dilim: sol 60, ust 50, sag 60, alt 40."""
    x0, y0, x1, y1 = 20.0, 16.0, K.W - 26.0, K.H - 26.0
    for k in range(6, 0, -1):
        m = kagit_mat("Fp_blok_%d" % k, '#E9C94E' if k % 2 else '#F0D35A')
        pts = _ccw([K.p(x, y) for x, y in yuvarlak_kose(x0 + k * 1.2, y0 + k * 1.6, x1 + k * 1.2, y1 + k * 1.6, 3.0, 2)])
        prizma(pts, mm(0.25) * (6 - k), mm(0.25) * (7 - k), "Fp_blok", m, L, pah=mm(0.08), pah_seg=1)
    ust = kagit_mat("Fp_blok_ust", '#F5DC66')
    z = mm(0.25) * 7
    pts = _ccw([K.p(x, y) for x, y in yuvarlak_kose(x0, y0, x1, y1, 3.0, 2)])
    prizma(pts, z, z + mm(0.25), "Fp_blok_ust", ust, L, pah=mm(0.08), pah_seg=1)
    z += mm(0.25)
    yap = duz_mat("Fp_blok_yapiskan", '#E4C64F', 0.85)
    pts = _ccw([K.p(x, y) for x, y in ((x0 + 2, y0 + 2), (x1 - 2, y0 + 2), (x1 - 2, y0 + 30), (x0 + 2, y0 + 30))])
    prizma(pts, z, z + mm(0.02), "Fp_blok_yapiskan", yap, L)
    mavi = duz_mat("Fp_blok_cizgi", '#B9C47E', 0.85)
    yy = y0 + 62.0
    while yy < y1 - 14.0:
        pts = _ccw([K.p(x, y) for x, y in ((x0 + 14, yy), (x1 - 14, yy), (x1 - 14, yy + 1.4), (x0 + 14, yy + 1.4))])
        prizma(pts, z, z + mm(0.02), "Fp_blok_cizgi", mavi, L)
        yy += 30.0


# ---------------------------------------------------------------- u305: rozet panosunda Geri ve "Sirketi kurmaya gec"
def _halka_mesh(K, cx, cy, r0, r1, z, mat, ad, L, n=96, a0=0.0, a1=360.0, dalga=None):
    """Duz halka (ya da yay) seridi: r0 ic, r1 dis yaricap (piksel), z yukseklik; dalga(a) -> (dr0, dr1) duzensizlik."""
    bm = bmesh.new()
    vd, vi = [], []
    kapali = abs(a1 - a0) >= 359.9
    m = n if kapali else n + 1
    for k in range(m):
        a = math.radians(a0 + (a1 - a0) * k / n)
        d0, d1 = dalga(a) if dalga else (0.0, 0.0)
        vd.append(bm.verts.new(K.p(cx + (r1 + d1) * math.cos(a), cy + (r1 + d1) * math.sin(a)) + (z,)))
        vi.append(bm.verts.new(K.p(cx + (r0 + d0) * math.cos(a), cy + (r0 + d0) * math.sin(a)) + (z,)))
    for k in range(n):
        k2 = (k + 1) % m
        bm.faces.new((vd[k], vd[k2], vi[k2], vi[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ob = _nesne(bm, ad, mat, L, duz=True)
    me = ob.data
    if len(me.polygons) and me.polygons[0].normal.z < 0:
        bm2 = bmesh.new(); bm2.from_mesh(me); bmesh.ops.reverse_faces(bm2, faces=bm2.faces[:]); bm2.to_mesh(me); bm2.free()
    return ob


def esya_bardak_alti(K, L):
    """u305 / u306: karton bardak alti (rozet panosunda "Geri"). u306 (Erman: "kalitesiz"): kalin presli karton (yuvarlatilmis
    kenar, yan yuzu bir ton koyu), tirtikli kenar, lacivert genis baski bandi + ince altin cizgi + noktali halka, ortasi bos
    (yazi arayuzde tam ortada), duzensiz iki yarim kahve halkasi lekesi, yuzeyde hafif lif dokusu. Dilimsiz."""
    kart = kagit_mat("Fp_bardakalti", '#E6D3AA')
    kenar = kagit_mat("Fp_bardakalti_kenar", '#C9B386')
    cx, cy, r = K.W / 2.0, K.H / 2.0, K.W / 2.0 - 16.0
    zh = mm(2.2)

    def kontur(rr0, n=120, dis=2.6):
        return [K.p(cx + (rr0 - dis * (0.5 + 0.5 * math.cos(2 * math.pi * k / n * 40))) * math.cos(2 * math.pi * k / n),
                    cy + (rr0 - dis * (0.5 + 0.5 * math.cos(2 * math.pi * k / n * 40))) * math.sin(2 * math.pi * k / n))
                for k in range(n)]
    prizma(_ccw(kontur(r)), 0.0, zh * 0.55, "Fp_bardakalti_kenar", kenar, L, pah=mm(0.3), pah_seg=2)
    prizma(_ccw(kontur(r - 1.2)), zh * 0.5, zh, "Fp_bardakalti", kart, L, pah=mm(0.9), pah_seg=4)
    lac = duz_mat("Fp_bardakalti_baski", '#2B3C72', 0.75)
    altin = duz_mat("Fp_bardakalti_altin", '#C49A3A', 0.45, metalik=0.3)
    z = zh + mm(0.01)
    _halka_mesh(K, cx, cy, r - 30.0, r - 14.0, z, lac, "Fp_bardakalti_bant", L)
    _halka_mesh(K, cx, cy, r - 35.0, r - 33.0, z, altin, "Fp_bardakalti_altin", L)
    _halka_mesh(K, cx, cy, r - 12.0, r - 10.8, z, lac, "Fp_bardakalti_ince", L)
    # bandin ustunde krem noktalar (baski)
    krem = duz_mat("Fp_bardakalti_nokta", '#EFE3C4', 0.8)
    for k in range(36):
        a = 2 * math.pi * k / 36
        wx, wy = K.p(cx + (r - 22.0) * math.cos(a), cy + (r - 22.0) * math.sin(a))
        silindir_z(wx, wy, z, z + mm(0.02), 2.2 * K.m, krem, "Fp_bardakalti_nokta", L, segs=10, pah=0.0)
    # kahve halkasi lekeleri: duzensiz kalinlikta iki yarim halka (ic kenar koyu, disi acik)
    leke = duz_mat("Fp_bardakalti_leke", '#A47C4A', 0.9)
    leke2 = duz_mat("Fp_bardakalti_leke2", '#C09B68', 0.9)
    lx, ly = cx + 14.0, cy + 10.0
    _halka_mesh(K, lx, ly, r * 0.60, r * 0.60 + 3.0, z + mm(0.01), leke, "Fp_bardakalti_leke", L, n=64, a0=-30.0, a1=200.0,
                dalga=lambda a: (0.0, 1.6 * math.sin(a * 3.0) + 1.0 * math.sin(a * 7.0 + 1.0)))
    _halka_mesh(K, lx, ly, r * 0.60 + 3.0, r * 0.60 + 7.0, z + mm(0.008), leke2, "Fp_bardakalti_leke2", L, n=64, a0=-25.0,
                a1=150.0, dalga=lambda a: (1.6 * math.sin(a * 3.0) + 1.0 * math.sin(a * 7.0 + 1.0), 2.0 * math.sin(a * 5.0)))
    _halka_mesh(K, cx - 18.0, cy - 6.0, r * 0.52, r * 0.52 + 2.2, z + mm(0.009), leke2, "Fp_bardakalti_leke3", L, n=48,
                a0=150.0, a1=250.0, dalga=lambda a: (0.0, 1.2 * math.sin(a * 4.0)))


def esya_zarf(K, L, acik):
    """u305 / u306: muhurlu kurulus zarfi (rozet panosunda "Sirketi kurmaya gec"). u306 (Erman: "kalitesiz"): zarfin govdesi
    icindeki evrakla hafif kabarik (izgara ag; toon'da yumusak isik gecisi), alt ve yan kat paylari kabarikligi izleyen ayri
    yapraklar (kenarlari pahli), ust kapak kalinligi olan yaprak; mum muhur duzensiz, damlali ve parlak; sag ust kosede
    tirtikli kenarli pul ve ustune damga (posta muhru halkalari ve dalgali cizgiler). acik > 0: kapak o kadar derece kalkik.
    Yazi arayuzde muhrun altinda. Dilimsiz."""
    kraft = kagit_mat("Fp_zarf", '#CFA874')
    kraft_k = kagit_mat("Fp_zarf_kat", '#C29B66')
    kraft_a = kagit_mat("Fp_zarf_kapak", '#D6B07C')
    x0, y0, x1, y1 = 26.0, 20.0, K.W - 26.0, K.H - 22.0
    gx, gy = x1 - x0, y1 - y0
    ux = (x0 + x1) / 2.0
    zt = mm(0.8)

    def kab(px, py):
        u = max(0.0, min(1.0, (px - x0) / gx)) * 2.0 - 1.0
        v = max(0.0, min(1.0, (py - y0) / gy)) * 2.0 - 1.0
        return zt + mm(3.2) * (1.0 - u * u) ** 1.5 * (1.0 - v * v) ** 1.5

    def kabarik_ag(pts_px, ad, mat, dz, nu=40, nv=16, kalin=mm(0.3)):
        """Ucgen / dortgen bolgeyi (piksel kose listesi, 3 ya da 4 kose) kabarikligi izleyen ag yaprak olarak kurar."""
        bm = bmesh.new()
        if len(pts_px) == 3:
            A, B, C = pts_px
            sat = []
            for j in range(nv + 1):
                t = j / float(nv)
                ps = (A[0] + (C[0] - A[0]) * t, A[1] + (C[1] - A[1]) * t)
                pe = (B[0] + (C[0] - B[0]) * t, B[1] + (C[1] - B[1]) * t)
                m = max(1, int(round(nu * (1.0 - t))))
                sat.append([bm.verts.new(K.p(ps[0] + (pe[0] - ps[0]) * i / m, ps[1] + (pe[1] - ps[1]) * i / m)
                                         + (kab(ps[0] + (pe[0] - ps[0]) * i / m, ps[1] + (pe[1] - ps[1]) * i / m) + dz,))
                            for i in range(m + 1)])
            for j in range(nv):
                a_, b_ = sat[j], sat[j + 1]
                for i in range(len(a_) - 1):
                    ib = min(int(round(i * (len(b_) - 1) / max(1, len(a_) - 1))), len(b_) - 1)
                    ib2 = min(int(round((i + 1) * (len(b_) - 1) / max(1, len(a_) - 1))), len(b_) - 1)
                    if ib == ib2:
                        bm.faces.new((a_[i], a_[i + 1], b_[ib]))
                    else:
                        bm.faces.new((a_[i], a_[i + 1], b_[ib2], b_[ib]))
        else:
            vs = []
            for j in range(nv + 1):
                vs.append([bm.verts.new(K.p(x0 + gx * i / nu, y0 + gy * j / nv) + (kab(x0 + gx * i / nu, y0 + gy * j / nv) + dz,))
                           for i in range(nu + 1)])
            for j in range(nv):
                for i in range(nu):
                    bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-7)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        for f in bm.faces:
            f.smooth = True
        ob = _nesne(bm, ad, mat, L)
        me = ob.data
        if len(me.polygons) and me.polygons[0].normal.z < 0:
            bm2 = bmesh.new(); bm2.from_mesh(me); bmesh.ops.reverse_faces(bm2, faces=bm2.faces[:]); bm2.to_mesh(me); bm2.free()
        try:
            me.shade_smooth()
        except Exception:
            pass
        try:
            md = ob.modifiers.new("Kalinlik", 'SOLIDIFY')
            md.thickness = kalin
            md.offset = -1.0
        except Exception as e:
            log("zarf yapragi kalinligi kurulamadi:", e)
        return ob

    # govde (kabarik) ve kat paylari (alt, iki yan)
    kabarik_ag(None or [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], "Fp_zarf", kraft, 0.0, kalin=mm(0.8))
    my = y0 + gy * 0.58
    kabarik_ag([(x0 + 2, y0 + 28), (x0 + 2, y1 - 2), (ux - 58.0, my)], "Fp_zarf_yan", kraft_k, mm(0.35))
    kabarik_ag([(x1 - 2, y1 - 2), (x1 - 2, y0 + 28), (ux + 58.0, my)], "Fp_zarf_yan", kraft_k, mm(0.35))
    kabarik_ag([(x0 + 2, y1 - 2), (x1 - 2, y1 - 2), (ux, my - 10.0)], "Fp_zarf_alt", kraft, mm(0.7))
    # ust kapak: menteseden kalkik (acik derece)
    t = math.radians(acik)
    uy = y0 + gy * 0.42
    boy = uy - (y0 + 2.0)
    uc_y = (y0 + 2.0) + boy * math.cos(t)
    uc_z = kab(ux, y0 + 2.0) + mm(1.2) + boy * K.m * math.sin(t)
    bm = bmesh.new()
    n = 24
    sol, sag = [], []
    for k in range(n + 1):
        f = k / float(n)
        for (lst, xb) in ((sol, x0 + 2.0), (sag, x1 - 2.0)):
            px = xb + (ux - xb) * f
            py0 = y0 + 2.0
            z0 = kab(px, py0) + mm(1.2)
            pyf = py0 + (uc_y - py0) * f
            zf = z0 + (uc_z - kab(ux, py0) - mm(1.2)) * f if acik > 0 else kab(px, py0 + boy * f) + mm(1.2)
            lst.append(bm.verts.new(K.p(px, pyf) + (zf,)))
    for k in range(n):
        if k < n - 1:
            bm.faces.new((sol[k], sag[k], sag[k + 1], sol[k + 1]))
        else:
            bm.faces.new((sol[k], sag[k], sol[k + 1]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-7)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ob = _nesne(bm, "Fp_zarf_kapak", kraft_a, L)
    me = ob.data
    if len(me.polygons) and me.polygons[0].normal.z < 0:
        bm2 = bmesh.new(); bm2.from_mesh(me); bmesh.ops.reverse_faces(bm2, faces=bm2.faces[:]); bm2.to_mesh(me); bm2.free()
    try:
        md = ob.modifiers.new("Kalinlik", 'SOLIDIFY')
        md.thickness = mm(0.45)
        md.offset = -1.0
        md2 = ob.modifiers.new("Pah", 'BEVEL')
        md2.width = mm(0.2)
        md2.segments = 2
    except Exception as e:
        log("zarf kapagi kalinligi kurulamadi:", e)
    # mum muhur: duzensiz, damlali, parlak
    mum = duz_mat("Fp_muhur", '#A61F1C', 0.22, kaplama=0.55)
    mum_k = duz_mat("Fp_muhur_koyu", '#7A1212', 0.3, kaplama=0.4)
    sx, sy = K.p(ux, uc_y - 4.0)
    # muhur kapagin ucunun USTUNDE: kapali zarfta kapak kabarikligi izler (ucu govdenin ortasinda, yuksek)
    sz = uc_z if acik > 0 else kab(ux, uc_y) + mm(1.25)
    blob = []
    for k in range(56):
        aa = 2 * math.pi * k / 56
        rr = 36.0 + 4.5 * math.sin(aa * 5.0 + 0.7) + 2.5 * math.sin(aa * 11.0) + 1.5 * math.sin(aa * 17.0 + 2.0)
        blob.append((sx + rr * K.m * math.cos(aa), sy + rr * K.m * math.sin(aa)))
    prizma(_ccw(blob), sz - mm(0.3), sz + mm(2.0), "Fp_muhur", mum, L, pah=mm(1.2), pah_seg=5)
    for (aa, rr, buy) in ((0.6, 40.0, 7.0), (2.3, 41.0, 5.0), (3.9, 39.0, 6.0), (5.2, 42.0, 4.5)):
        kubbe(sx + rr * K.m * math.cos(aa), sy + rr * K.m * math.sin(aa), sz - mm(0.3), buy * K.m, buy * K.m * 0.8, mm(1.3),
              mum, "Fp_muhur_damla", L)
    silindir_z(sx, sy, sz + mm(1.6), sz + mm(2.1), 25.0 * K.m, mum_k, "Fp_muhur_halka", L, segs=48, pah=mm(0.35))
    silindir_z(sx, sy, sz + mm(2.0), sz + mm(2.35), 21.0 * K.m, mum, "Fp_muhur_ic", L, segs=48, pah=mm(0.25))
    yld = []
    for i in range(10):
        rr = 13.0 if i % 2 == 0 else 5.5
        aa = math.radians(-90.0 + 36.0 * i)
        yld.append((sx + rr * K.m * math.cos(aa), sy - rr * K.m * math.sin(aa)))
    prizma(_ccw(yld), sz + mm(2.3), sz + mm(3.0), "Fp_muhur_yildiz", mum_k, L, pah=mm(0.3), pah_seg=2)
    # pul: sag ust kosede, tirtikli kenar; ustunde posta damgasi
    pul_k = kagit_mat("Fp_pul_kagit", '#F2EBDC')
    pul_r = duz_mat("Fp_pul_renk", '#E0762F', 0.7)
    pul_c = duz_mat("Fp_pul_cizim", '#2F3B66', 0.8)
    px0, py0, px1, py1 = x1 - 92.0, y0 + 14.0, x1 - 22.0, y0 + 98.0
    kont = []
    for (ax, ay, bx, by) in ((px0, py0, px1, py0), (px1, py0, px1, py1), (px1, py1, px0, py1), (px0, py1, px0, py0)):
        L_ = math.hypot(bx - ax, by - ay)
        nn = int(L_ / 7.0)
        nx_, ny_ = -(by - ay) / L_, (bx - ax) / L_
        for k in range(nn):
            f = k / float(nn)
            dd = -2.2 if k % 2 else 0.0
            kont.append((ax + (bx - ax) * f + nx_ * dd, ay + (by - ay) * f + ny_ * dd))
    zp = kab((px0 + px1) / 2.0, (py0 + py1) / 2.0) + mm(0.5)
    prizma(_ccw([K.p(x, y) for x, y in kont]), zp, zp + mm(0.3), "Fp_pul", pul_k, L)
    prizma(_ccw([K.p(x, y) for x, y in ((px0 + 8, py0 + 8), (px1 - 8, py0 + 8), (px1 - 8, py1 - 8), (px0 + 8, py1 - 8))]),
           zp + mm(0.3), zp + mm(0.32), "Fp_pul_renk", pul_r, L)
    bx_, by_ = K.p((px0 + px1) / 2.0, py0 + 36.0)
    silindir_z(bx_, by_, zp + mm(0.32), zp + mm(0.34), 15.0 * K.m, pul_k, "Fp_pul_daire", L, segs=32, pah=0.0)
    silindir_z(bx_, by_, zp + mm(0.34), zp + mm(0.36), 8.0 * K.m, pul_c, "Fp_pul_ic", L, segs=24, pah=0.0)
    for k in range(3):
        yy = py1 - 22.0 + k * 5.0
        prizma(_ccw([K.p(x, y) for x, y in ((px0 + 16, yy), (px1 - 16, yy), (px1 - 16, yy + 2.0), (px0 + 16, yy + 2.0))]),
               zp + mm(0.32), zp + mm(0.34), "Fp_pul_cizgi", pul_c, L)
    damga = duz_mat("Fp_posta_damgasi", '#3A3640', 0.9)
    dcx, dcy = px0 - 6.0, py0 + 50.0
    zd = zp + mm(0.4)
    _halka_mesh(K, dcx, dcy, 26.0, 28.0, zd, damga, "Fp_posta_damgasi", L, n=64)
    _halka_mesh(K, dcx, dcy, 17.0, 18.5, zd, damga, "Fp_posta_damgasi", L, n=48)
    for k in range(4):
        yy = dcy - 12.0 + k * 8.0
        yol = []
        for i in range(20):
            xx = dcx + 6.0 + i * 3.4
            if xx > x1 - 10.0:
                break
            yol.append(K.p(xx, yy + 2.2 * math.sin(i * 0.9)) + (kab(min(xx, x1 - 4), yy) + mm(0.9),))
        boru_yol(yol, 1.0 * K.m, damga, "Fp_posta_dalga", L, segs=5)


# ---------------------------------------------------------------- u307: rozet kartlari (rozetlere yakisan, degerli)
def _altin_cerceve(K, L, x0, y0, x1, y1, r, z, kalin, mat, ad):
    """Yuvarlak koseli dikdortgen cizgi (yaldiz baski): dis ve ic konturun arasi serit, z'de ince."""
    dis = yuvarlak_kose(x0, y0, x1, y1, r, 8)
    ic = yuvarlak_kose(x0 + kalin, y0 + kalin, x1 - kalin, y1 - kalin, max(0.5, r - kalin), 8)
    bm = bmesh.new()
    vd = [bm.verts.new(K.p(x, y) + (z,)) for x, y in dis]
    vi = [bm.verts.new(K.p(x, y) + (z,)) for x, y in ic]
    n = len(vd)
    for k in range(n):
        bm.faces.new((vd[k], vd[(k + 1) % n], vi[(k + 1) % n], vi[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ob = _nesne(bm, ad, mat, L, duz=True)
    me = ob.data
    if len(me.polygons) and me.polygons[0].normal.z < 0:
        bm2 = bmesh.new(); bm2.from_mesh(me); bmesh.ops.reverse_faces(bm2, faces=bm2.faces[:]); bm2.to_mesh(me); bm2.free()
    return ob


def _rozet_kart_govde(K, L, x0, y0, x1, y1, r):
    """Rozet arka karti (yaka ignesi kartlari gibi): kalin lacivert karton, yaldiz cift cerceve, kose susleri."""
    kart = kagit_mat("Fp_rkart", '#1F2652')
    kenar = kagit_mat("Fp_rkart_kenar", '#161B3C')
    # yaldiz: toon gecisinde metal yansima kararinca kahverengi kaliyordu; metalsiz, parlak sari-altin + hafif kaplama
    altin = duz_mat("Fp_rkart_altin", '#F0C860', 0.3, kaplama=0.5)
    prizma(_ccw([K.p(x, y) for x, y in yuvarlak_kose(x0, y0, x1, y1, r, 10)]), 0.0, mm(0.9), "Fp_rkart_kenar", kenar, L,
           pah=mm(0.3), pah_seg=2)
    prizma(_ccw([K.p(x, y) for x, y in yuvarlak_kose(x0 + 1.5, y0 + 1.5, x1 - 1.5, y1 - 1.5, r - 1.5, 10)]), mm(0.85), mm(1.4),
           "Fp_rkart", kart, L, pah=mm(0.5), pah_seg=3)
    z = mm(1.41)
    _altin_cerceve(K, L, x0 + 14, y0 + 14, x1 - 14, y1 - 14, r - 10, z, 4.2, altin, "Fp_rkart_cerceve")
    _altin_cerceve(K, L, x0 + 24, y0 + 24, x1 - 24, y1 - 24, max(2.0, r - 20), z, 1.8, altin, "Fp_rkart_cerceve2")
    for (cx, cy) in ((x0 + 24, y0 + 24), (x1 - 24, y0 + 24), (x0 + 24, y1 - 24), (x1 - 24, y1 - 24)):
        pts = _ccw([K.p(cx + dx, cy + dy) for dx, dy in ((0, -8), (8, 0), (0, 8), (-8, 0))])
        prizma(pts, z, z + mm(0.15), "Fp_rkart_kose", altin, L, pah=mm(0.05), pah_seg=1)
    return altin, z


def _aski_deligi(K, L, cx, cy, z, altin):
    """Askilik deligi: koyu delik + yaldiz kusgoz (perdahli)."""
    delik = duz_mat("Fp_rkart_delik", '#0C0E1E', 0.9)
    wx, wy = K.p(cx, cy)
    silindir_z(wx, wy, z, z + mm(0.9), 16.0 * K.m, altin, "Fp_rkart_kusgoz", L, segs=40, pah=mm(0.45))
    silindir_z(wx, wy, z + mm(0.9), z + mm(0.95), 9.0 * K.m, delik, "Fp_rkart_delik", L, segs=32, pah=0.0)


# u308: rozet kartlari Fable tasarimi (Claude Fable; /tmp/fable_rozet.py), eski u307 govdesi asagida kullanilmiyor
# ============================================================================================================
# ROZET KARTLARI (u308 onerisi): "madalya sunum karti"
# Fikir: kalin FILDISI karton (yaldiz kenarli, pahli) + icine GOMULU lacivert kadife pano (yazi burada, duz ve
# sakin) + panonun cevresinde yuvarlak kesitli yaldiz pervaz + koselerde percinli pirinc koselikler. Detay
# kartinin basliginda boydan boya bordo madalya kurdelesi ve ortasinda kabartma yildizli, tirtikli altin muhur.
# Bilgi kutusu ayni dilin kucugu (sol ustte mini muhur). Dugmeler: oyma cizgili vidali pirinc plaka + fildisi fis.
# Butun yukseklikler K.m (piksel) cinsinden: olcek degisse de pah / golge oranlari bozulmaz. Kenar boyunca
# tekrarlayan sus YOK (9 dilimde uzayinca bozulmasin); sus yalnizca koselerde ve kartin baslik seridinde.
#
# 9 DILIM (kaynak piksel; sol, ust, sag, alt) ve -unity-slice-scale (baslangic onerisi, ekranda ayarla):
#   rozet_kart   520 x 760 : 60, 150, 60, 62   scale 0.8  -> GENISLIK = 520 * scale SABIT tutulmali (muhur ust-orta
#                                                            dilimde; kart yalnizca DIKEY uzasin)
#   rozet_etiket 460 x 300 : 80,  74, 42, 42   scale 0.5
#   pirinc_plaka 360 x 110 : 60,  30, 60, 30   scale 0.5
#   rozet_kapat  300 x 110 : 40,  30, 40, 30   scale 0.5   (YENI, istege bagli: ESYALAR'a ("rozet_kapat", 300, 110))
# IC BOSLUK (kaynak piksel, scale ile carp): kart  sol/sag 66, ust 158, alt 72;  etiket sol 86, ust 36, sag 46, alt 46
#   (etikette baslik muhrun saginda baslar); plaka yatay 62, dikey 0 (yazi ortali, 1 px yukari); kapat yatay 42.
# YAZI RENKLERI: zemin KOYU lacivert kadife (#1B2250) -> ACIK yazi.
#   kart / etiket: baslik #F6E9C8 (krem), govde #E4DCC8, soluk (tur, alt satir) #9FA6C8, altin vurgu (yildiz, puan)
#   #F0C860, ayirici cizgi #F0C860 %35 opak, "yetmiyor" #FF8A7A, "sende var" #8FD6A0.
#   pirinc_plaka yazisi #3A2710 (kalin), pasifken #3A2710 %45 + resme tint #B9B2A0;  rozet_kapat yazisi #3B3324.
# ============================================================================================================


def _fr_levha(K, L, x0, y0, x1, y1, r, z0, z1, mat, ad, pah=0.0, n=8):
    """Yuvarlak koseli dolu levha (piksel dikdortgeni)."""
    pts = _ccw([K.p(x, y) for x, y in yuvarlak_kose(x0, y0, x1, y1, r, n)])
    return prizma(pts, z0, z1, ad, mat, L, pah=pah, pah_seg=3)


def _fr_cerceve(K, L, dis, ic, rd, ri, z0, z1, mat, ad, pah=0.0, n=8):
    """Kalinligi olan yuvarlak koseli cerceve (ortasi bos): dis / ic = (x0, y0, x1, y1) piksel. Pervaz, karton
    cerceve ve yaldiz cizgi icin; kapali halka kesit (dis duvar, ust, ic duvar, alt)."""
    D = yuvarlak_kose(dis[0], dis[1], dis[2], dis[3], rd, n)
    I = yuvarlak_kose(ic[0], ic[1], ic[2], ic[3], max(0.5, ri), n)
    bm = bmesh.new()
    sira = [[bm.verts.new(K.p(x, y) + (z,)) for x, y in pts] for pts, z in ((D, z0), (D, z1), (I, z1), (I, z0))]
    m = len(D)
    for a in range(4):
        b = (a + 1) % 4
        for k in range(m):
            k2 = (k + 1) % m
            bm.faces.new((sira[a][k], sira[a][k2], sira[b][k2], sira[b][k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return _nesne(bm, ad, mat, L, duz=True, pah=pah, pah_seg=3)


def _fr_pirinc(ad, renk):
    """Firca izli pirinc: metalsiz parlak sari + kaplama (toon'da metal kahverengiye donuyor)."""
    col = hx(renk)
    m, nt, b = _mat(ad, col, 0.35, kaplama=0.45)
    try:
        firca = _gurultu(nt, _koord(nt, (1.0, 160.0, 1.0)), 30.0, 2.0, 0.5)
        _bag(nt, _karistir(nt, _aralik(nt, firca, 0.35, 0.65, 0.0, 1.0), tuple(c * 0.88 for c in col), col),
             b.inputs["Base Color"])
    except Exception as e:
        log("pirinc dokusu kurulamadi:", e)
    return m


def _fr_malzeme():
    return {
        'kenar': duz_mat("Fr_yaldiz_kenar", '#C28A2A', 0.35, kaplama=0.4),     # kartin yaldizli kesit kenari
        'fildisi': kagit_mat("Fr_fildisi", '#EFE3C4'),
        # u311 (Erman: "bu mavi berbat, uyumlu bir renk"): lacivert yerine kutunun kirmizi kadifesiyle ayni aileden koyu
        # bordo kadife (sahnenin sicak ceviz / pirinc / kirmizi kadife renkleriyle uyumlu)
        'kadife': kagit_mat("Fr_kadife", '#5A1A26'),
        'altin': duz_mat("Fr_altin", '#F0C860', 0.3, kaplama=0.5),
        'altin_koyu': duz_mat("Fr_altin_koyu", '#C28A2A', 0.35, kaplama=0.4),
        'altin_parlak': duz_mat("Fr_altin_parlak", '#FFE9A0', 0.25, kaplama=0.6),
        'pirinc': _fr_pirinc("Fr_koselik", '#E2B65C'),
    }


def _fr_kose(K, L, cx, cy, sx, sy, S, r, z0, z1, M, u):
    """Pirinc koselik (album kosesi): disi kartin yuvarlak kosesini izler, ici iceri bukuk yay; ortasinda percin.
    (cx, cy) kartin kose noktasi, (sx, sy) iceri yon."""
    yerel = [(0.0, S)]
    for i in range(9):
        t = math.radians(90.0 * i / 8.0)
        yerel.append((r - r * math.cos(t), r - r * math.sin(t)))
    yerel.append((S, 0.0))
    c = 0.42 * S
    for i in range(1, 10):
        t = i / 10.0
        q = 2.0 * (1.0 - t) * t * c
        yerel.append(((1.0 - t) * (1.0 - t) * S + q, q + t * t * S))
    pts = _ccw([K.p(cx + sx * dx, cy + sy * dy) for dx, dy in yerel])
    prizma(pts, z0, z1, "Fr_koselik", M['pirinc'], L, pah=0.8 * u, pah_seg=2)
    wx, wy = K.p(cx + sx * 0.36 * S, cy + sy * 0.36 * S)
    kubbe(wx, wy, z1, 0.10 * S * u, 0.10 * S * u, 0.9 * u, M['altin_parlak'], "Fr_percin", L)


def _fr_muhur(K, L, cx, cy, R, z, M, u):
    """Altin muhur / madalya: tirtikli koyu taban, pahli acik disk, oyma halka, boyali isik-golge yaylari,
    kabartma bes koseli yildiz. R en dis yaricap (piksel)."""
    tirtik = []
    for k in range(96):
        a = 2.0 * math.pi * k / 96.0
        rr = R * (0.94 + 0.06 * math.cos(16.0 * a))
        tirtik.append(K.p(cx + rr * math.cos(a), cy + rr * math.sin(a)))
    prizma(_ccw(tirtik), z, z + 1.6 * u, "Fr_muhur_taban", M['altin_koyu'], L, pah=0.5 * u, pah_seg=2)
    wx, wy = K.p(cx, cy)
    zt = z + 3.2 * u
    silindir_z(wx, wy, z + 1.6 * u, zt, 0.80 * R * u, M['altin'], "Fr_muhur_disk", L, segs=48, pah=0.9 * u)
    _halka_mesh(K, cx, cy, 0.60 * R, 0.65 * R, zt + 0.05 * u, M['altin_koyu'], "Fr_muhur_oyma", L, n=64)
    _halka_mesh(K, cx, cy, 0.69 * R, 0.74 * R, zt + 0.06 * u, M['altin_parlak'], "Fr_muhur_isik", L, n=24, a0=195.0, a1=258.0)
    _halka_mesh(K, cx, cy, 0.69 * R, 0.74 * R, zt + 0.06 * u, M['altin_koyu'], "Fr_muhur_golge", L, n=24, a0=15.0, a1=78.0)
    yildiz = []
    for k in range(10):
        a = math.radians(-90.0 + 36.0 * k)
        rr = (0.50 if k % 2 == 0 else 0.21) * R
        yildiz.append(K.p(cx + rr * math.cos(a), cy + rr * math.sin(a)))
    prizma(_ccw(yildiz), zt, zt + 1.3 * u, "Fr_muhur_yildiz", M['altin_parlak'], L, pah=0.4 * u, pah_seg=2)


def _fr_govde(K, L, x0, y0, x1, y1, r, pano, rp, pervaz, M, u):
    """Ortak govde. (x0..y1) kartin dis siniri, pano = gomulu kadife alanin (x0, y0, x1, y1) ic siniri, rp kose
    yaricapi, pervaz = yaldiz pervazin genisligi (piksel). Donus: fildisi yuzeyin z'si."""
    zk, zf = 5.0 * u, 7.0 * u
    px0, py0, px1, py1 = pano
    _fr_levha(K, L, x0, y0, x1, y1, r, 0.0, zk, M['kenar'], "Fr_kenar", pah=1.2 * u, n=10)
    # u309: kadife pano yaldiz kenar levhasinin USTUNDE olmali (eskiden 4u < 5u: alttaki altin levha gorunuyordu, pano sari)
    _fr_levha(K, L, px0 - 6, py0 - 6, px1 + 6, py1 + 6, rp + 3, 0.0, zk + 0.6 * u, M['kadife'], "Fr_kadife")
    _fr_cerceve(K, L, (x0 + 2.5, y0 + 2.5, x1 - 2.5, y1 - 2.5), (px0 - 4, py0 - 4, px1 + 4, py1 + 4), r - 2.5, rp + 2,
                0.0, zf, M['fildisi'], "Fr_fildisi", pah=1.2 * u, n=10)
    # yaldiz pervaz: yuvarlak kesit (genis pah), ic kenari kadifenin ustune 0 px'e kadar tasar ve dikisi ortter
    _fr_cerceve(K, L, (px0 - pervaz, py0 - pervaz, px1 + pervaz, py1 + pervaz), (px0, py0, px1, py1), rp + pervaz * 0.8, rp,
                zf - 0.5 * u, zf + 0.25 * pervaz * u, M['altin'], "Fr_pervaz", pah=min(0.3 * pervaz, 2.6) * u)
    # pervazin dibinde koyu ince cizgi (boyali golge) + fildisinin dis kenarina yakin ince yaldiz baski cizgisi
    g = pervaz + 1.6
    _fr_cerceve(K, L, (px0 - g, py0 - g, px1 + g, py1 + g), (px0 - pervaz, py0 - pervaz, px1 + pervaz, py1 + pervaz),
                rp + g * 0.8, rp + pervaz * 0.8, zf, zf + 0.15 * u, M['altin_koyu'], "Fr_pervaz_golge")
    d = max(6.0, (px0 - x0) * 0.36)
    _fr_cerceve(K, L, (x0 + d, y0 + d, x1 - d, y1 - d), (x0 + d + 1.6, y0 + d + 1.6, x1 - d - 1.6, y1 - d - 1.6),
                max(2.0, r - d), max(1.0, r - d - 1.6), zf, zf + 0.2 * u, M['altin_koyu'], "Fr_baski_cizgi")
    return zf


def esya_rozet_kart(K, L):
    """u308: rozet / gelistirme detay karti: "madalya sunum karti". Yaldiz kenarli kalin fildisi karton, gomulu
    lacivert kadife pano (yazi), yaldiz pervaz, dort kosede percinli pirinc koselik; baslikta boydan boya bordo
    madalya kurdelesi ve ortasinda yildizli altin muhur. 9 dilim: sol / sag 60, ust 150, alt 62."""
    u = K.m
    M = _fr_malzeme()
    x0, y0, x1, y1, r = 14.0, 12.0, K.W - 14.0, K.H - 16.0, 28.0
    # u309 (Erman): bordo kurdele ve ortadaki muhur kaldirildi; pano ustte de yanlardaki kadar paylı (9 dilim 60/66/60/62)
    zf = _fr_govde(K, L, x0, y0, x1, y1, r, (46.0, 50.0, K.W - 46.0, K.H - 48.0), 10.0, 9.0, M, u)
    for kx, ky, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        _fr_kose(K, L, kx, ky, sx, sy, 40.0, r, zf, zf + 2.4 * u, M, u)


def esya_rozet_etiket(K, L):
    """u308: rozetin ustune gelince cikan bilgi kutusu: detay kartinin kucugu (fildisi cerceve, kadife pano, yaldiz
    pervaz); sol ustte mini altin muhur, diger uc kosede pirinc koselik. 9 dilim: sol 80, ust 74, sag / alt 42."""
    u = K.m
    M = _fr_malzeme()
    x0, y0, x1, y1, r = 12.0, 10.0, K.W - 12.0, K.H - 14.0, 18.0
    zf = _fr_govde(K, L, x0, y0, x1, y1, r, (30.0, 28.0, K.W - 30.0, K.H - 32.0), 7.0, 6.0, M, u)
    # u309 (Erman): sol ustteki mini muhur kaldirildi; dort kosede pirinc koselik (9 dilim 42/42/42/42)
    for kx, ky, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        _fr_kose(K, L, kx, ky, sx, sy, 24.0, r, zf, zf + 1.8 * u, M, u)


def esya_pirinc_plaka(K, L):
    """u308: "Al" dugmesi: kutudaki fiyat plakalarinin buyugu. Koyu yaldiz taban, genis pahli firca izli pirinc yuz,
    kenara paralel oyma cizgi, iki ucta yarikli vida. Ortasi bos (yazi koyu kahve). 9 dilim: yanlar 60, ust / alt 30."""
    u = K.m
    taban = duz_mat("Fr_plaka_taban", '#9C6F22', 0.4, kaplama=0.3)
    yuz = _fr_pirinc("Fr_plaka", '#E8BC5E')
    oyma = duz_mat("Fr_plaka_oyma", '#8A5E1C', 0.5)
    vida = duz_mat("Fr_plaka_vida", '#F4D27C', 0.3, kaplama=0.5)
    yiv = duz_mat("Fr_plaka_yiv", '#4A3618', 0.6)
    x0, y0, x1, y1 = 12.0, 12.0, K.W - 12.0, K.H - 14.0
    zy = 6.0 * u
    _fr_levha(K, L, x0, y0, x1, y1, 10.0, 0.0, 3.0 * u, taban, "Fr_plaka_taban", pah=1.0 * u)
    _fr_levha(K, L, x0 + 3, y0 + 3, x1 - 3, y1 - 3, 8.0, 0.0, zy, yuz, "Fr_plaka", pah=2.4 * u)
    _fr_cerceve(K, L, (x0 + 10, y0 + 10, x1 - 10, y1 - 10), (x0 + 11.5, y0 + 11.5, x1 - 11.5, y1 - 11.5), 4.5, 3.0,
                zy, zy + 0.15 * u, oyma, "Fr_plaka_oyma")
    cy = (y0 + y1) / 2.0
    for px, aci in ((38.0, 28.0), (K.W - 38.0, -40.0)):
        vx, vy = K.p(px, cy)
        kubbe(vx, vy, zy, 7.0 * u, 7.0 * u, 3.0 * u, vida, "Fr_plaka_vida", L)
        prizma(dondur_dikdortgen(K, px, cy, 11.0, 1.8, aci), zy + 2.0 * u, zy + 3.06 * u, "Fr_plaka_yiv", yiv, L)


def esya_rozet_kapat(K, L):
    """u308 (istege bagli, 300 x 110): "Kapat" dugmesi: kartla ayni fildisi kartondan yaldiz kenarli kucuk fis, ince
    yaldiz baski cizgisi. Pirinc "Al" plakasinin yaninda ikincil kalir. 9 dilim: yanlar 40, ust / alt 30."""
    u = K.m
    M = _fr_malzeme()
    x0, y0, x1, y1 = 12.0, 12.0, K.W - 12.0, K.H - 14.0
    zf = 5.0 * u
    _fr_levha(K, L, x0, y0, x1, y1, 10.0, 0.0, 3.5 * u, M['kenar'], "Fr_kapat_kenar", pah=1.0 * u)
    _fr_levha(K, L, x0 + 2.5, y0 + 2.5, x1 - 2.5, y1 - 2.5, 8.0, 0.0, zf, M['fildisi'], "Fr_kapat", pah=1.5 * u)
    _fr_cerceve(K, L, (x0 + 9, y0 + 9, x1 - 9, y1 - 9), (x0 + 10.5, y0 + 10.5, x1 - 10.5, y1 - 10.5), 4.5, 3.0,
                zf, zf + 0.15 * u, M['altin_koyu'], "Fr_kapat_cizgi")



# ------------------------------------------------------------------ u322: rozet panosu masasi, yeni uc esya (Erman: not blogu,
# zarf ve silgi "alakasiz / dandik"; secimleri: pirinc masa isimligi, kurye cantasi, rozet sokme pensesi)
def esya_isimlik(K, L):
    """u322: rozet panosunun basligi: cilali ceviz kaideli pirinc masa isimligi (odul plaketi gibi). Kaidenin on yuzu bir ton
    koyu serit (egik yuz), ust kenarda ince isik cizgisi; ustunde genis pahli firca izli pirinc levha, kenara paralel cift oyma
    cizgi, iki ucta yarikli vida. Ortasi bos (baslik ve aciklama arayuzde, koyu kahve kazima). 9 dilim: yanlar 80, ust 40, alt 60."""
    u = K.m
    ceviz = duz_mat("Fi_ceviz", '#5C3520', 0.42, kaplama=0.25, gurultu=0.3)
    ceviz_on = duz_mat("Fi_ceviz_on", '#3E2214', 0.5, kaplama=0.15, gurultu=0.25)
    isik = duz_mat("Fi_ceviz_isik", '#8A5A36', 0.35, kaplama=0.35)
    taban = duz_mat("Fi_plaka_taban", '#9C6F22', 0.4, kaplama=0.3)
    yuz = _fr_pirinc("Fi_plaka", '#E6BA5C')
    oyma = duz_mat("Fi_plaka_oyma", '#8A5E1C', 0.5)
    vida = duz_mat("Fi_vida", '#F4D27C', 0.3, kaplama=0.5)
    yiv = duz_mat("Fi_yiv", '#4A3618', 0.6)
    x0, y0, x1, y1 = 14.0, 14.0, K.W - 14.0, K.H - 16.0
    # kaide: govde, on (egik) yuz serit, ust kenarda isik cizgisi
    _fr_levha(K, L, x0, y0, x1, y1, 12.0, 0.0, 9.0 * u, ceviz, "Fi_kaide", pah=2.5 * u)
    _fr_levha(K, L, x0 + 4, y1 - 34.0, x1 - 4, y1 - 3, 8.0, 0.0, 9.4 * u, ceviz_on, "Fi_kaide_on", pah=1.5 * u)
    _fr_levha(K, L, x0 + 10, y0 + 5, x1 - 10, y0 + 8, 1.5, 0.0, 9.3 * u, isik, "Fi_kaide_isik")
    # pirinc levha
    px0, py0, px1, py1 = x0 + 26.0, y0 + 16.0, x1 - 26.0, y1 - 44.0
    zp = 14.0 * u
    _fr_levha(K, L, px0, py0, px1, py1, 7.0, 0.0, 11.0 * u, taban, "Fi_plaka_taban", pah=1.0 * u)
    _fr_levha(K, L, px0 + 3, py0 + 3, px1 - 3, py1 - 3, 5.0, 0.0, zp, yuz, "Fi_plaka", pah=2.6 * u)
    for d in (9.0, 13.0):
        _fr_cerceve(K, L, (px0 + d, py0 + d, px1 - d, py1 - d), (px0 + d + 1.4, py0 + d + 1.4, px1 - d - 1.4, py1 - d - 1.4),
                    4.0, 2.6, zp, zp + 0.15 * u, oyma, "Fi_plaka_oyma")
    cy = (py0 + py1) / 2.0
    for px, aci in ((px0 + 28.0, 25.0), (px1 - 28.0, -35.0)):
        vx, vy = K.p(px, cy)
        kubbe(vx, vy, zp, 7.5 * u, 7.5 * u, 3.0 * u, vida, "Fi_vida", L)
        prizma(dondur_dikdortgen(K, px, cy, 11.5, 1.9, aci), zp + 2.0 * u, zp + 3.06 * u, "Fi_yiv", yiv, L)


def esya_kurye_canta(K, L, acik):
    """u322: "Sirketi kurmaya gec": kucuk termal kurye cantasi (onden). Sari su gecirmez kumas govde (yuvarlak koseli,
    hafif kabarik), ustte bir ton koyu kapak ve etrafinda gri fermuar (disler), ustte siyah kayis sap, altta reflektor serit,
    onde dikisli krem etiket cebi (yazi arayuzde burada). acik > 0: kapak o kadar piksel kalkik, fermuar araligindan koyu ic
    gorunur (ustune gelince). Dilimsiz."""
    u = K.m
    kumas = duz_mat("Fc_kumas", '#E8AE34', 0.7, kaplama=0.05, gurultu=0.22)
    kapak = duz_mat("Fc_kapak", '#D29A26', 0.68, kaplama=0.05, gurultu=0.2)
    ic = duz_mat("Fc_ic", '#2A2420', 0.9)
    fermuar = duz_mat("Fc_fermuar", '#6E6E74', 0.5, kaplama=0.2)
    dis = duz_mat("Fc_fermuar_dis", '#9A9AA2', 0.4, kaplama=0.3)
    kayis = duz_mat("Fc_kayis", '#24232A', 0.7, gurultu=0.2)
    refl = duz_mat("Fc_reflektor", '#C9CDD6', 0.3, kaplama=0.6)
    etk = kagit_mat("Fc_etiket", '#F3EBD8')
    dikis = duz_mat("Fc_dikis", '#7A5418', 0.8)
    x0, x1 = 40.0, K.W - 40.0
    yk, yb = 86.0, K.H - 18.0             # kapagin alti / govdenin alti
    # govde (kabarik: iki kat, ortasi yuksek)
    _fr_levha(K, L, x0, yk, x1, yb, 26.0, 0.0, 16.0 * u, kumas, "Fc_govde", pah=6.0 * u, n=10)
    _fr_levha(K, L, x0 + 16, yk + 14, x1 - 16, yb - 14, 18.0, 0.0, 19.0 * u, kumas, "Fc_govde_kabarik", pah=5.0 * u, n=10)
    # reflektor serit
    _fr_levha(K, L, x0 + 6, yb - 46.0, x1 - 6, yb - 34.0, 2.0, 0.0, 19.4 * u, refl, "Fc_reflektor")
    # on etiket cebi (dikisli)
    ex0, ey0, ex1, ey1 = x0 + 70.0, yk + 30.0, x1 - 70.0, yb - 58.0
    _fr_levha(K, L, ex0, ey0, ex1, ey1, 8.0, 0.0, 20.0 * u, etk, "Fc_etiket", pah=1.2 * u)
    _fr_cerceve(K, L, (ex0 + 6, ey0 + 6, ex1 - 6, ey1 - 6), (ex0 + 7.2, ey0 + 7.2, ex1 - 7.2, ey1 - 7.2), 5.0, 4.0,
                20.0 * u, 20.15 * u, dikis, "Fc_dikis")
    # fermuar araligi (acikken koyu ic gorunur)
    ya = yk - 6.0 - acik
    if acik > 0:
        _fr_levha(K, L, x0 + 10, ya, x1 - 10, yk + 8.0, 6.0, 0.0, 15.0 * u, ic, "Fc_ic")
    # kapak
    _fr_levha(K, L, x0 - 2, 38.0 - acik, x1 + 2, ya + 8.0, 22.0, 0.0, 17.5 * u, kapak, "Fc_kapak", pah=5.0 * u, n=10)
    # fermuar: kapagin alt kenari boyunca serit + disler
    fy = ya + 6.0
    _fr_levha(K, L, x0 + 8, fy - 3.0, x1 - 8, fy + 3.0, 2.0, 0.0, 18.2 * u, fermuar, "Fc_fermuar")
    x = x0 + 12.0
    while x < x1 - 12.0:
        prizma(dondur_dikdortgen(K, x, fy, 2.2, 5.0, 0.0), 18.2 * u, 18.9 * u, "Fc_fermuar_dis", dis, L)
        x += 5.0
    # cekecek (sag ucta)
    prizma(dondur_dikdortgen(K, x1 - 30.0, fy + 9.0, 7.0, 16.0, 8.0), 18.9 * u, 19.8 * u, "Fc_cekecek", dis, L)
    # sap: kapagin ustunde kemer kayis
    yol = []
    for i in range(17):
        t = i / 16.0
        px = K.W * 0.36 + (K.W * 0.28) * t
        py = 40.0 - acik - 26.0 * math.sin(math.pi * t)
        wx, wy = K.p(px, py)
        yol.append((wx, wy, (19.0 + 5.0 * math.sin(math.pi * t)) * u))
    boru_yol(yol, 4.6 * u, kayis, "Fc_sap", L, segs=12)
    for px in (K.W * 0.36, K.W * 0.64):
        prizma(dondur_dikdortgen(K, px, 44.0 - acik, 22.0, 12.0, 0.0), 17.5 * u, 19.5 * u, "Fc_sap_ayak", kayis, L)


def esya_pense(K, L):
    """u322: "Puanlari geri al": rozet sokme pensesi. Koyu celik alet tepsisi (kalkik kenarli, ici bir ton koyu); tepsinin ust
    yarisinda yatay duran pense: kirmizi kaucuk sapli iki kol, celik govde ve perno, uclarinda sokulmus kucuk emaye rozet
    (bordo, altin kenarli, yildizli). Alt yarisi bos (yazi arayuzde, acik krem). Dilimsiz."""
    u = K.m
    tepsi = duz_mat("Fs_tepsi", '#3F444C', 0.45, kaplama=0.25, gurultu=0.15)
    taban = duz_mat("Fs_tepsi_ic", '#2E3238', 0.6, gurultu=0.2)
    celik = duz_mat("Fs_celik", '#B8BEC8', 0.3, kaplama=0.5)
    celik_k = duz_mat("Fs_celik_koyu", '#7C838E', 0.35, kaplama=0.4)
    sap = duz_mat("Fs_sap", '#C8352C', 0.55, kaplama=0.15)
    emaye = duz_mat("Fs_emaye", '#7A1F2C', 0.3, kaplama=0.5)
    altin = duz_mat("Fs_altin", '#F0C860', 0.3, kaplama=0.5)
    x0, y0, x1, y1 = 12.0, 12.0, K.W - 12.0, K.H - 14.0
    _fr_levha(K, L, x0, y0, x1, y1, 16.0, 0.0, 8.0 * u, tepsi, "Fs_tepsi", pah=2.5 * u)
    _fr_levha(K, L, x0 + 10, y0 + 10, x1 - 10, y1 - 10, 10.0, 0.0, 8.3 * u, taban, "Fs_tepsi_ic", pah=1.0 * u)
    z = 9.0 * u
    py = y0 + 46.0                         # pensenin ekseni (ust yari)
    pvx = K.W * 0.36                       # perno
    # kollar: pernodan saga, hafif acilan iki kirmizi sap
    for yon in (-1.0, 1.0):
        yol = []
        for i in range(13):
            t = i / 12.0
            px = pvx + 18.0 + t * (K.W * 0.50)
            pyy = py + yon * (4.0 + 13.0 * t * t)
            wx, wy = K.p(px, pyy)
            yol.append((wx, wy, z + 5.0 * u))
        boru_yol(yol, 6.5 * u, sap, "Fs_sap", L, segs=12)
        # celik kol (sapin girdigi yer)
        prizma(dondur_dikdortgen(K, pvx + 14.0, py + yon * 3.5, 28.0, 7.0, yon * 3.0), z, z + 4.0 * u, "Fs_kol", celik_k, L)
    # govde ve agizlar (perno solunda, uca dogru incelen iki cene)
    govde = [(pvx - 16.0, py - 13.0), (pvx + 14.0, py - 11.0), (pvx + 14.0, py + 11.0), (pvx - 16.0, py + 13.0)]
    prizma(_ccw([K.p(a, b) for a, b in govde]), z, z + 5.0 * u, "Fs_govde", celik, L, pah=1.2 * u, pah_seg=2)
    for yon in (-1.0, 1.0):
        cene = [(pvx - 16.0, py + yon * 1.0), (pvx - 16.0, py + yon * 12.0), (pvx - 60.0, py + yon * 5.0), (pvx - 66.0, py + yon * 1.0)]
        prizma(_ccw([K.p(a, b) for a, b in cene]), z, z + 4.6 * u, "Fs_cene", celik, L, pah=1.0 * u, pah_seg=2)
    wx, wy = K.p(pvx, py)
    silindir_z(wx, wy, z + 5.0 * u, z + 6.5 * u, 6.0 * u, celik_k, "Fs_perno", L, segs=24)
    # uclarinda emaye rozet
    rx, ry = pvx - 84.0, py
    wx, wy = K.p(rx, ry)
    silindir_z(wx, wy, z, z + 3.5 * u, 17.0 * u, altin, "Fs_rozet_kenar", L, segs=40)
    silindir_z(wx, wy, z + 3.5 * u, z + 4.2 * u, 14.0 * u, emaye, "Fs_rozet", L, segs=40, pah=0.0)
    yildiz = []
    for k in range(10):
        a = math.radians(-90.0 + 36.0 * k)
        rr = 9.0 if k % 2 == 0 else 3.8
        yildiz.append(K.p(rx + rr * math.cos(a), ry + rr * math.sin(a)))
    prizma(_ccw(yildiz), z + 4.2 * u, z + 4.9 * u, "Fs_rozet_yildiz", altin, L)



def esya_kutu_anahtar(K, L):
    """u323: "Puanlari geri al": rozet kutusunun kucuk pirinc anahtari (kutu kilidi gibi eski tip, sakali asagi), halkasindan
    gecen pamuk ip ile fildisi karton etikete bagli. Anahtar: kalin halka kafa (ici bos, ic kenari pahli, uzerinde yonca oyma),
    iki bilezikli silindir govde, dislerinde iki kertik olan sakal; firca izli pirinc, golgeli. Etiket: yuvarlak koseli fildisi
    karton, ince bordo baski cizgisi, sol ucta pirinc kusgoz halka; yazi arayuzde etiketin ortasinda. Dilimsiz."""
    u = K.m
    pirinc = _fr_pirinc("Fk_pirinc", '#E2B25A')
    pirinc_k = duz_mat("Fk_pirinc_koyu", '#A8782C', 0.4, kaplama=0.35)
    pirinc_p = duz_mat("Fk_pirinc_parlak", '#FFE3A0', 0.25, kaplama=0.6)
    karton = kagit_mat("Fk_etiket", '#EFE4C8')
    karton_k = kagit_mat("Fk_etiket_kenar", '#D9CBA6')
    bordo = duz_mat("Fk_baski", '#7A2230', 0.7)
    ip = duz_mat("Fk_ip", '#E8DCC0', 0.85, gurultu=0.25)
    # ---- etiket (sagda)
    ex0, ey0, ex1, ey1 = 300.0, 30.0, K.W - 18.0, K.H - 30.0
    _fr_levha(K, L, ex0, ey0, ex1, ey1, 14.0, 0.0, 2.2 * u, karton_k, "Fk_etiket_kenar", pah=0.6 * u)
    _fr_levha(K, L, ex0 + 1.5, ey0 + 1.5, ex1 - 1.5, ey1 - 1.5, 12.5, 0.0, 2.8 * u, karton, "Fk_etiket", pah=0.9 * u)
    _fr_cerceve(K, L, (ex0 + 46, ey0 + 9, ex1 - 9, ey1 - 9), (ex0 + 47.6, ey0 + 10.6, ex1 - 10.6, ey1 - 10.6), 8.0, 6.5,
                2.8 * u, 2.95 * u, bordo, "Fk_baski")
    hx_, hy_ = ex0 + 24.0, (ey0 + ey1) / 2.0
    _halka_mesh(K, hx_, hy_, 7.0, 13.0, 2.9 * u, pirinc, "Fk_kusgoz", L)
    wx, wy = K.p(hx_, hy_)
    silindir_z(wx, wy, 2.0 * u, 3.6 * u, 13.0 * u, pirinc_k, "Fk_kusgoz_alt", L, segs=32)
    # ---- anahtar (solda, yatay; sakal asagi)
    kx, ky, R, r = 66.0, K.H / 2.0 - 6.0, 40.0, 22.0
    zk = 6.0 * u
    _halka_mesh(K, kx, ky, r, R, 0.0, pirinc, "Fk_kafa_taban", L)
    # kafa: kalin halka (prizma halka) + ic kenar pahi
    dis = [K.p(kx + R * math.cos(2 * math.pi * k / 64), ky + R * math.sin(2 * math.pi * k / 64)) for k in range(64)]
    prizma(_ccw(dis), 0.0, zk, "Fk_kafa", pirinc, L, pah=2.0 * u, pah_seg=3)
    ic = [K.p(kx + r * math.cos(2 * math.pi * k / 48), ky + r * math.sin(2 * math.pi * k / 48)) for k in range(48)]
    oyuk = duz_mat("Fk_oyuk", '#3A2414', 0.8)
    prizma(_ccw(ic), zk - 0.4 * u, zk + 0.05 * u, "Fk_oyuk", oyuk, L)
    _halka_mesh(K, kx, ky, r, r + 3.0, zk + 0.06 * u, pirinc_k, "Fk_kafa_ic_pah", L)
    _halka_mesh(K, kx, ky, R - 5.0, R - 3.5, zk + 0.06 * u, pirinc_k, "Fk_kafa_oyma", L)
    # yonca oyma (kafada uc kucuk yaprak)
    for a in (90.0, 210.0, 330.0):
        ax = kx + (R + r) * 0.5 * math.cos(math.radians(a))
        ay = ky + (R + r) * 0.5 * math.sin(math.radians(a))
        wx, wy = K.p(ax, ay)
        kubbe(wx, wy, zk, 3.6 * u, 3.6 * u, 1.2 * u, pirinc_p, "Fk_yonca", L)
    # govde: silindir (x boyunca), iki bilezik
    gx0, gx1 = kx + R - 4.0, 262.0
    wx0, wy = K.p(gx0, ky)
    wx1, _ = K.p(gx1, ky)
    silindir_x(wx0, wx1, wy, zk * 0.55, 7.5 * u, pirinc, "Fk_govde", L)
    for bx in (gx0 + 14.0, gx0 + 26.0):
        b0, _ = K.p(bx, ky)
        b1, _ = K.p(bx + 6.0, ky)
        silindir_x(b0, b1, wy, zk * 0.55, 10.5 * u, pirinc_k, "Fk_bilezik", L)
    # uc topuzu
    wx, wy2 = K.p(gx1, ky)
    kubbe(wx, wy2, zk * 0.55, 8.0 * u, 7.5 * u, 7.5 * u, pirinc, "Fk_uc", L)
    # sakal: govdenin ucunda asagi inen levha, iki kertik
    sx0, sx1, sy0, sy1 = 214.0, 250.0, ky + 4.0, ky + 46.0
    sak = [(sx0, sy0), (sx1, sy0), (sx1, sy1), (sx1 - 9.0, sy1), (sx1 - 9.0, sy1 - 12.0), (sx1 - 18.0, sy1 - 12.0),
           (sx1 - 18.0, sy1), (sx0 + 8.0, sy1), (sx0 + 8.0, sy1 - 18.0), (sx0, sy1 - 18.0)]
    prizma(_ccw([K.p(a, b) for a, b in sak]), 0.0, zk * 0.8, "Fk_sakal", pirinc, L, pah=1.2 * u, pah_seg=2)
    # ---- ip: kafanin halkasindan etiketin kusgozune (sarkik iki kol)
    for dyy, sark in ((-3.0, 10.0), (3.0, 16.0)):
        yol = []
        ax, ay = kx - r * 0.2, ky - r + 3.0 + dyy
        bx, by = hx_, hy_ + dyy
        for i in range(21):
            t = i / 20.0
            px = ax + (bx - ax) * t
            py = ay + (by - ay) * t + sark * math.sin(math.pi * t) + 18.0 * math.sin(math.pi * t)
            zz = (zk + 1.0 * u) * (1.0 - t) + 3.2 * u * t + 2.0 * u * math.sin(math.pi * t)
            wx, wy3 = K.p(px, py)
            yol.append((wx, wy3, zz))
        boru_yol(yol, 1.5 * u, ip, "Fk_ip", L, segs=8)



# ------------------------------------------------------------------ u325: YENI SEHIR, adim 1: doga ornegi (Erman: "once nehirler,
# kirsal alanlar, doga cevre; menu sahnelerinin kalitesini yakalayacagiz"). Hedef goruntu: oyunda gercek zamanli toon ile
# bunu yakalayacagiz. KURYE_FORM_SADECE=doga -> <proje>/YeniSehirOnizleme/doga.png (Assets disi: meta yok, oyuna girmez).
DOGA_CIKTI = os.path.abspath(os.path.join(_kok, "..", "..", "YeniSehirOnizleme")) if _kok else OUT_DIR
DOGA_GEN, DOGA_DER = 200.0, 140.0          # parcanin eni / derinligi (m)
# u325f (Erman, secim 1): ana nehir ~25 m genis, sehrin icinden gececek; kucuk dere (~5 m) kirsaldan gelip ona karisan kol.
DG_NEHIRLER = []                           # her biri: dict(p=[(x, y)], n=[(nx, ny)], w=[genislik], yatak=derinlik)


def _dg_nehir_kur():
    """Iki nehir: ana nehir (bati -> dogu, genis yumusak kivrimlar) ve kuzeybatidan inip ana nehre karisan dere."""
    DG_NEHIRLER.clear()
    # u325i: nehirler haritanin kenarina kadar (tepelerin arasindaki vadiden) devam eder, parcanin kenarinda kesilmez
    ana = [(x, -24.0 + 8.0 * math.sin(x / 38.0) + 2.5 * math.sin(x / 14.0 + 0.7)) for x in [-300.0 + 3.0 * i for i in range(201)]]
    DG_NEHIRLER.append(dict(p=ana, w=[24.0 + 3.0 * math.sin(x / 23.0) for x, _ in ana], yatak=-1.6))
    # dere: (-110, 66) -> ana nehre (30, y_ana(30)); dalgasi karisma yerinde soner
    x_k = 30.0
    y_k = -24.0 + 8.0 * math.sin(x_k / 38.0) + 2.5 * math.sin(x_k / 14.0 + 0.7) + 6.0
    dere = []
    # kaynak tarafi: kuzeybatidaki tepelerin arasindan (-250, 190) -> (-110, 66), sonra eski yol
    for i in range(50):
        t = i / 50.0
        dere.append((-250.0 + 140.0 * t + 8.0 * math.sin(t * 7.0), 190.0 - 124.0 * t + 5.0 * math.sin(t * 11.0)))
    for i in range(141):
        t = i / 140.0
        bx = -110.0 + (x_k + 110.0) * t
        by = 66.0 + (y_k - 66.0) * (t ** 1.15)
        dal = (1.0 - t) ** 0.7
        dere.append((bx + 4.0 * math.sin(t * 9.0) * dal, by + 6.0 * math.sin(t * 13.0 + 0.5) * dal))
    DG_NEHIRLER.append(dict(p=dere, w=[3.6 + 1.2 * (i / 50.0) if i < 50 else 4.8 + 1.4 * math.sin((i - 50) / 9.0) + 1.5 * ((i - 50) / 140.0)
                                       for i in range(len(dere))], yatak=-0.9))
    for r in DG_NEHIRLER:
        P = r['p']
        n = []
        for i in range(len(P)):
            a_ = P[max(0, i - 1)]
            b_ = P[min(len(P) - 1, i + 1)]
            dx, dy = b_[0] - a_[0], b_[1] - a_[1]
            l = math.hypot(dx, dy) or 1.0
            n.append((-dy / l, dx / l))
        r['n'] = n


def _dg_kenar(x, y):
    """-> (suyun kenarina uzaklik (m; eksi = suyun icinde), nehrin sirasi). En yakin nehir ekseninden yari genislik dusulur."""
    en, hangi = 1e9, -1
    for k, r in enumerate(DG_NEHIRLER):
        P, W = r['p'], r['w']
        for i in range(0, len(P) - 1):
            ax, ay = P[i]
            bx, by = P[i + 1]
            dx, dy = bx - ax, by - ay
            l2 = dx * dx + dy * dy or 1.0
            t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / l2))
            px, py = ax + dx * t, ay + dy * t
            d = math.hypot(x - px, y - py) - (W[i] + (W[i + 1] - W[i]) * t) * 0.5
            if d < en:
                en, hangi = d, k
    return en, hangi


def _dg_ana_kenar(x, y):
    """Yalniz ana nehrin su kenarina uzaklik (m; eksi = ana nehrin icinde)."""
    P, W = DG_NEHIRLER[0]['p'], DG_NEHIRLER[0]['w']
    en = 1e9
    for i in range(len(P) - 1):
        ax, ay = P[i]
        bx, by = P[i + 1]
        dx, dy = bx - ax, by - ay
        l2 = dx * dx + dy * dy or 1.0
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / l2))
        en = min(en, math.hypot(x - ax - dx * t, y - ay - dy * t) - (W[i] + (W[i + 1] - W[i]) * t) * 0.5)
    return en


def _dg_yuk(x, y):
    """Arazi yuksekligi (m): yumusak tepeler; nehirlere dogru vadi, yatak cukur."""
    h = 2.2 * math.sin(x / 31.0 + 0.4) * math.cos(y / 26.0) + 1.0 * math.sin(x / 12.0 + y / 17.0) + 0.35 * math.sin(x / 4.1 - y / 5.3)
    h = 1.4 + 0.6 * h + 0.04 * max(0.0, y + 20.0)
    # u325h: parcanin disinda tepeler: kenardan uzaklastikca yukselen sirtlar (haritanin siniri; nehir vadisi acik kalir)
    dis = max(abs(x) - DOGA_GEN * 0.5, (abs(y) - DOGA_DER * 0.5) * 1.3, 0.0)
    if dis > 0.0:
        u = min(1.0, dis / 90.0)
        u = u * u * (3 - 2 * u)
        sirt = 40.0 + 16.0 * math.sin(x / 41.0 + 1.1) + 11.0 * math.sin(y / 29.0 - 0.6) + 6.0 * math.sin((x + y) / 15.0) \
            + 4.0 * abs(math.sin(x / 9.0 - y / 13.0))
        h += u * sirt
    d, k = _dg_kenar(x, y)
    yatak = DG_NEHIRLER[k]['yatak'] if k >= 0 else -1.0
    gen = 14.0 if k == 0 else 8.0
    if d < gen:
        u = max(0.0, min(1.0, d / gen))
        u = u * u * (3 - 2 * u)
        h = h * u + (yatak if d < 0 else -0.05) * (1 - u)
    return h


def _dg_serit_yol(r, ofset, gen, z, ad, mat, L, ust=0.0, i0=0, i1=None):
    """Nehir ekseni boyunca serit: merkez = p + n * ofset(i), genislik gen(i); yukseklik z(x, y) + ust."""
    P, N = r['p'], r['n']
    i1 = len(P) if i1 is None else i1
    bm = bmesh.new()
    onceki = None
    for i in range(i0, i1):
        (px, py), (nx, ny) = P[i], N[i]
        o, w = ofset(i), gen(i) * 0.5
        cx, cy = px + nx * o, py + ny * o
        ax, ay, bx, by = cx - nx * w, cy - ny * w, cx + nx * w, cy + ny * w
        va = bm.verts.new((ax, ay, z(ax, ay) + ust))
        vb = bm.verts.new((bx, by, z(bx, by) + ust))
        if onceki is not None:
            bm.faces.new((onceki[0], va, vb, onceki[1]))
        onceki = (va, vb)
    return _nesne(bm, ad, mat, L)


def _dg_kiyi_noktasi(rs, uzak0, uzak1, nehir=None):
    """Kiyidan uzak0-uzak1 m uzakta rastgele nokta (x, y, yan, nehir)."""
    k = nehir if nehir is not None else (0 if rs.random() < 0.65 else 1)
    r = DG_NEHIRLER[k]
    i = rs.randint(2, len(r['p']) - (22 if k == 1 else 3))
    yan = rs.choice((-1.0, 1.0))
    d = r['w'][i] * 0.5 + rs.uniform(uzak0, uzak1)
    return r['p'][i][0] + r['n'][i][0] * d * yan, r['p'][i][1] + r['n'][i][1] * d * yan, yan, k


def _dg_izgara(x0, y0, x1, y1, adim, ad, mat, L, ust=0.0, maske=None, yuk=None):
    """Arazinin ustune oturan izgara ag (her kose _dg_yuk'te, ust kadar yukarda). maske(x, y) False ise kare cizilmez."""
    yuk = yuk or _dg_yuk
    bm = bmesh.new()
    nx = max(1, int(round((x1 - x0) / adim)))
    ny = max(1, int(round((y1 - y0) / adim)))
    vs = {}
    for i in range(nx + 1):
        for j in range(ny + 1):
            x = x0 + (x1 - x0) * i / nx
            y = y0 + (y1 - y0) * j / ny
            vs[(i, j)] = bm.verts.new((x, y, yuk(x, y) + ust))
    for i in range(nx):
        for j in range(ny):
            cx = x0 + (x1 - x0) * (i + 0.5) / nx
            cy = y0 + (y1 - y0) * (j + 0.5) / ny
            if maske is not None and not maske(cx, cy):
                continue
            bm.faces.new((vs[(i, j)], vs[(i + 1, j)], vs[(i + 1, j + 1)], vs[(i, j + 1)]))
    for v in [v for v in bm.verts if not v.link_faces]:
        bm.verts.remove(v)
    return _nesne(bm, ad, mat, L)


def _dg_serit(xs, merkez, gen, z, ad, mat, L, ust=0.0):
    """x boyunca serit (nehir suyu, kumsal): merkez(x) +- gen(x)/2, yukseklik z(x, y) + ust."""
    bm = bmesh.new()
    onceki = None
    for x in xs:
        c, w = merkez(x), gen(x) * 0.5
        a = bm.verts.new((x, c - w, z(x, c - w) + ust))
        b = bm.verts.new((x, c + w, z(x, c + w) + ust))
        if onceki is not None:
            bm.faces.new((onceki[0], a, b, onceki[1]))
        onceki = (a, b)
    return _nesne(bm, ad, mat, L)


def _dg_top(x, y, z, r, yass, mat, ad, L, rs, puruz=0.22, seg=20):
    """Topak yaprak kumesi: kure, yuzeyi duzensiz (kucuk tumsekler: yapraklarin olusturdugu kabarik kumeler), alti hafif duz."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(8, seg // 2), radius=1.0)
    f = [rs.uniform(2.0, 4.0) for _ in range(3)]
    p = [rs.uniform(0, 6.283) for _ in range(3)]
    for v in bm.verts:
        q = v.co
        tum = (math.sin(q.x * f[0] + p[0]) * math.sin(q.y * f[1] + p[1]) * math.sin(q.z * f[2] + p[2]))
        k = 1.0 + puruz * tum + 0.08 * math.sin(q.x * 9.0 + q.y * 7.0 + p[0])
        zz = q.z if q.z > -0.35 else -0.35 + (q.z + 0.35) * 0.35        # alti basik
        v.co = Vector((x + q.x * r * k, y + q.y * r * k, z + zz * r * yass * k))
    return _nesne(bm, ad, mat, L)


def _dg_leke(cx, cy, rx, ry, mat, ad, L, rs, ust=0.03, seg=36, halka=4):
    """u325c: yumusak, kivrimli kenarli yama (cim lekesi, kumsal cebi): halka halka ag, kenar yaricapi dalgali; her kose
    arazinin ustunde (izgara yamalarinin basamakli kenari yok)."""
    bm = bmesh.new()
    f = [rs.uniform(2, 4), rs.uniform(4, 7)]
    p = [rs.uniform(0, 6.283), rs.uniform(0, 6.283)]
    merkez = bm.verts.new((cx, cy, _dg_yuk(cx, cy) + ust))
    onceki = None
    for h in range(1, halka + 1):
        t = h / halka
        sira = []
        for i in range(seg):
            a = 6.283 * i / seg
            k = 1.0 + 0.22 * math.sin(a * f[0] + p[0]) + 0.10 * math.sin(a * f[1] + p[1])
            x, y = cx + math.cos(a) * rx * k * t, cy + math.sin(a) * ry * k * t
            sira.append(bm.verts.new((x, y, _dg_yuk(x, y) + ust)))
        for i in range(seg):
            j = (i + 1) % seg
            if onceki is None:
                bm.faces.new((merkez, sira[i], sira[j]))
            else:
                bm.faces.new((onceki[i], sira[i], sira[j], onceki[j]))
        onceki = sira
    return _nesne(bm, ad, mat, L)


def _dg_dal(x0, y0, z0, x1, y1, z1, r0, r1, mat, L):
    """Govdeden cikan hafif egik dal (incelen boru)."""
    yol = []
    for i in range(7):
        t = i / 6.0
        bx = x0 + (x1 - x0) * t
        by = y0 + (y1 - y0) * t
        bz = z0 + (z1 - z0) * (t ** 0.8)
        yol.append((bx, by, bz))
    boru_yol(yol, (r0 + r1) * 0.5, mat, "Dg_dal", L, segs=8)


# u325e (Erman: "boyutlandirmalara dikkat et, bir cicek agactan buyuk olamaz"): agaclar gercek boylarinda. Her turun toplam
# boyu r'nin kac kati (modelden olculdu) ve hedef boyu (m); r = hedef / kat x (0,85-1,15). Saz ~1,4 m, cali ~1 m, kir cicegi
# 0,2 m, saman balyasi 0,9 m, cit 0,9 m: agaclar (9-20 m) bunlarin ~10 kati.
DG_AGAC_BOY = {'yaprak': (3.9, 11.0), 'mese': (3.5, 12.0), 'kozalak': (6.3, 16.0), 'hus': (4.2, 12.0), 'kavak': (5.6, 20.0),
               'fistik': (4.0, 11.0), 'sogut': (3.4, 9.0), 'meyve': (2.5, 4.5), 'cicekli': (2.5, 5.0)}


# ---- u325l: GERCEKCI agaclar (Erman: "agaclar cok yapay", "tam ana menudeki gibi degil"). Ana menunun esyalari gercek oranli
# modeller, toon yalniz cizim dili; agaclar da oyle: dallanan govde (ozyinelemeli, tek ag), dal uclarinda yaprak kartlari
# (birkac yapragi temsil eden kucuk egik dortgenler; oyunlardaki "yaprak karti" yontemi), tac hacmi icin yaprak normalleri tacin
# merkezinden disari (toon kademeleri yapraklarda kumlanmaz, tac tek hacim gibi isik alir). Kozalakli: duz govde, kat kat sarkik
# dallar, dallar boyunca igne kartlari. Sogut: kemerlenen dallardan sarkan uzun yaprak zincirleri.

def _dg_boru_bm(bm, P, r0, r1, n=6):
    """bm'ye P yolu boyunca konik boru (r0 -> r1)."""
    onceki = None
    for i, p in enumerate(P):
        t = i / max(1, len(P) - 1)
        r = r0 + (r1 - r0) * t
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        a = d.orthogonal().normalized()
        b = d.cross(a)
        halka = [bm.verts.new(p + (a * math.cos(6.283 * k / n) + b * math.sin(6.283 * k / n)) * r) for k in range(n)]
        if onceki:
            for k in range(n):
                bm.faces.new((onceki[k], onceki[(k + 1) % n], halka[(k + 1) % n], halka[k]))
        onceki = halka


def _dg_kart(bm, p, n, boy, gen, rs, sark=0.0):
    """Tek yaprak karti: p merkezli, yuzu yaklasik n yonune bakan egik dortgen (uzun ekseni rastgele, sark: asagi egilim)."""
    u = n.orthogonal().normalized()
    u.rotate(Matrix.Rotation(rs.uniform(0, 6.283), 3, n))
    u = (u + Vector((0, 0, -sark))).normalized()
    v = n.cross(u).normalized()
    ks = [bm.verts.new(p + u * (sx * boy * 0.5) + v * (sy * gen * 0.5)) for sx, sy in ((-1, -0.6), (1, -1), (1, 1), (-1, 0.6))]
    bm.faces.new(ks)


def _dg_normal_tac(ob, merkez, olc=(1.0, 1.0, 1.0), pay=0.85):
    """Yaprak aginin normalleri: tacin merkezinden disari (elips: olc), kendi normaliyle pay oraninda karisik."""
    me = ob.data
    try:
        me.use_auto_smooth = True
    except Exception:
        pass
    try:
        ns = []
        for v in me.vertices:
            d = v.co - merkez
            d = Vector((d.x / olc[0], d.y / olc[1], d.z / olc[2]))
            if d.length < 1e-4:
                d = Vector((0, 0, 1))
            ns.append((d.normalized() * pay + v.normal * (1.0 - pay)).normalized())
        me.normals_split_custom_set_from_vertices(ns)
    except Exception as e:
        log("tac normali kurulamadi:", e)


def _dg_gercek_agac(x, y, boy, tur, M, L, rs, hafif=False, z0=None):
    z = _dg_yuk(x, y) if z0 is None else z0
    kb = 2.0 if hafif else 1.0     # hafif (uzak tepeler): az ve buyuk kart, sig dallanma
    odun, yp1, yp2 = bmesh.new(), bmesh.new(), bmesh.new()
    ucl = []          # (uc noktasi, yon) yaprak kumeleri icin
    if tur == 'kozalak':
        P = [Vector((x + rs.uniform(-0.05, 0.05) * t, y, z - 0.3 + (boy + 0.3) * t)) for t in (0, 0.25, 0.5, 0.75, 1.0)]
        _dg_boru_bm(odun, P, boy * 0.022, boy * 0.004, 7)
        kat = int(boy / (0.55 * kb))
        for k in range(kat):
            t = k / max(1, kat - 1)
            zz = z + boy * (0.18 + 0.80 * t)
            uz = boy * 0.30 * (1.0 - t) ** 0.9 + 0.35
            for j in range(rs.randint(5, 7)):
                a = rs.uniform(0, 6.283)
                yon = Vector((math.cos(a), math.sin(a), 0.0))
                Q = [Vector((x, y, zz)) + yon * uz * u + Vector((0, 0, -0.35 * uz * u * u + 0.12 * uz * u)) for u in (0, 0.33, 0.66, 1.0)]
                _dg_boru_bm(odun, Q, boy * 0.006, boy * 0.002, 4)
                for i in range(int(uz / (0.16 * kb * kb)) + 2):
                    u = rs.uniform(0.15, 1.0)
                    q = Vector((x, y, zz)) + yon * uz * u + Vector((0, 0, -0.35 * uz * u * u + 0.12 * uz * u))
                    q = q + Vector((rs.uniform(-0.12, 0.12), rs.uniform(-0.12, 0.12), rs.uniform(-0.1, 0.05)))
                    _dg_kart(yp1 if rs.random() < 0.6 else yp2, q, Vector((rs.uniform(-0.3, 0.3), rs.uniform(-0.3, 0.3), 1.0)).normalized(),
                             rs.uniform(0.45, 0.7) * kb, rs.uniform(0.18, 0.28) * kb, rs, sark=0.5)
        m1, m2 = M['kozalak'], M['kozalak_acik']
        merkez, olc = Vector((x, y, z + boy * 0.5)), (0.6, 0.6, 1.6)
    else:
        # yaprakli: ozyinelemeli dallanma
        govde_boy = boy * (0.42 if tur != 'kavak' else 0.3)
        egim = Vector((rs.uniform(-0.12, 0.12), rs.uniform(-0.12, 0.12), 1.0)).normalized()

        def dal(p0, yon, uz, r, derin):
            P = [p0]
            d = yon.copy()
            for i in range(3):
                d = (d + Vector((rs.uniform(-0.2, 0.2), rs.uniform(-0.2, 0.2), rs.uniform(-0.05, 0.12)))).normalized()
                P.append(P[-1] + d * uz / 3.0)
            _dg_boru_bm(odun, P, r, r * 0.6, 6 if derin < 2 else 4)
            if derin >= (2 if hafif else 3):
                ucl.append((P[-1], d))
                ucl.append((P[-2], d))
                return
            n = rs.randint(2, 3) if derin else rs.randint(3, 5)
            for k in range(n):
                t = rs.uniform(0.5, 1.0) if derin else rs.uniform(0.75, 1.0)
                i = min(3, int(t * 3.0 + 0.5))
                q = P[max(1, i)]
                a = d.orthogonal().normalized()
                a.rotate(Matrix.Rotation(rs.uniform(0, 6.283), 3, d))
                aci = rs.uniform(0.45, 0.95) if tur != 'kavak' else rs.uniform(0.15, 0.35)
                yeni = (d * math.cos(aci) + a * math.sin(aci))
                if tur == 'sogut':
                    yeni = (yeni + Vector((0, 0, -0.2 * derin))).normalized()
                dal(q, yeni, uz * rs.uniform(0.55, 0.75), r * 0.62, derin + 1)
        dal(Vector((x, y, z - 0.3)), egim, govde_boy + 0.3, boy * (0.032 if tur != 'hus' else 0.024), 0)
        # yaprak kumeleri: her ucta yaprak kartlari, kumenin cevresinde
        kume_r = boy * (0.10 if tur != 'kavak' else 0.07)
        for (q, d) in ucl:
            for i in range((26 if tur != 'sogut' else 10) // (3 if hafif else 1)):
                o = Vector((rs.gauss(0, 1), rs.gauss(0, 1), rs.gauss(0, 0.8))).normalized() * kume_r * rs.uniform(0.3, 1.0)
                c = q + o + d * kume_r * 0.3
                _dg_kart(yp1 if rs.random() < 0.55 else yp2, c, (o + Vector((0, 0, 0.6 * kume_r))).normalized(),
                         rs.uniform(0.28, 0.42) * kb * 1.3, rs.uniform(0.2, 0.3) * kb * 1.3, rs, sark=0.3)
            if tur == 'sogut':
                # sarkan yaprak zincirleri
                for j in range(3):
                    s0 = q + Vector((rs.uniform(-0.3, 0.3), rs.uniform(-0.3, 0.3), 0))
                    uzz = rs.uniform(1.5, 3.2)
                    for i in range(int(uzz / 0.22)):
                        c = s0 + Vector((rs.uniform(-0.06, 0.06), rs.uniform(-0.06, 0.06), -0.22 * i))
                        if c.z < _dg_yuk(c.x, c.y) + 0.4:
                            break
                        _dg_kart(yp1 if (i + j) % 2 else yp2, c, Vector((rs.uniform(-1, 1), rs.uniform(-1, 1), 0.2)).normalized(),
                                 0.32, 0.12, rs, sark=3.0)
        tm = {'yaprak': ('yaprak', 'yaprak2'), 'mese': ('mese', 'yaprak_koyu'), 'hus': ('yaprak_acik', 'yaprak2'),
              'kavak': ('kavak', 'yaprak_acik'), 'fistik': ('kozalak', 'yaprak_koyu'), 'sogut': ('sogut', 'sogut_koyu')}.get(tur, ('yaprak', 'yaprak2'))
        m1, m2 = M[tm[0]], M[tm[1]]
        if ucl:
            cx = sum(q.x for q, d in ucl) / len(ucl)
            cy = sum(q.y for q, d in ucl) / len(ucl)
            cz = sum(q.z for q, d in ucl) / len(ucl)
            merkez = Vector((cx, cy, cz - kume_r * 0.5))
        else:
            merkez = Vector((x, y, z + boy * 0.7))
        olc = (1.0, 1.0, 0.8) if tur not in ('kavak', 'sogut') else ((0.5, 0.5, 1.5) if tur == 'kavak' else (1.0, 1.0, 1.1))
    _nesne(odun, "Dg_odun", M['hus'] if tur == 'hus' else M['govde'], L)
    for bm_, mat in ((yp1, m1), (yp2, m2)):
        if len(bm_.faces):
            ob = _nesne(bm_, "Dg_yaprak_kart", mat, L, duz=False)
            _dg_normal_tac(ob, merkez, olc)
        else:
            bm_.free()


DG_GERCEK = False   # u325l: kucuk ornekte agaclar gercekci (DOGA_KUCUK ile acilir)


def _a0_uzak(x, y, r=75.0):
    """A0: kameradan r metreden uzak mi (uzaktaki agaclar FBX'i sisirmesin; Blender ve Unity ayni sahneyi cizer)."""
    cx = A0_KAMERA[0]
    cy = -24.0 + 8.0 * math.sin(cx / 38.0) + 2.5 * math.sin(cx / 14.0 + 0.7) + (24.0 + 3.0 * math.sin(cx / 23.0)) * 0.5 + 15.0
    return (x - cx) ** 2 + (y - cy) ** 2 > r * r


def _dg_agac_kur(x, y, tur, M, L, rs, olcek=1.0):
    kat, boy = DG_AGAC_BOY.get(tur, (3.9, 11.0))
    if DOGA_A0 and _a0_uzak(x, y):
        return
    if DG_GERCEK and tur not in ('meyve', 'cicekli'):
        _dg_gercek_agac(x, y, boy * olcek * rs.uniform(0.85, 1.15), tur, M, L, rs)
        return
    _dg_agac(x, y, boy / kat * olcek * rs.uniform(0.85, 1.15), M, L, tur, rs)


def _dg_agac(x, y, r, M, L, tur, rs):
    """u325b (Erman: "agaclar cok detaysiz"): agac turleri ayrintili.
    yaprak: hafif egik govde + 3-4 dal, her dalin ucunda ve tepede 9-14 duzensiz topak (uc ton yesil: golge tarafi koyu, tepe
    acik), aralarda koyu ic kumeler (derinlik), govdenin dibinde kok kabartisi ve cimen; kozalak: govde + 6 kademeli sarkik
    dalli katman (her katman 9 sivri ucta asagi kivrik, ust katmanlar acik), tepede ince sivri uc; hus (kayin): beyaz govde,
    koyu benekler, seyrek acik yesil topaklar."""
    z = _dg_yuk(x, y)
    if tur == 'kozalak':
        h = 6.2 * r
        silindir_z(x, y, z - 0.2, z + h * 0.35, 0.17 * r, M['govde'], "Dg_govde", L, segs=10, pah=0.0)
        n = 6
        for k in range(n):
            t = k / (n - 1)
            zz = z + h * (0.16 + 0.70 * t)
            rr = (1.55 - 1.15 * t) * r
            bm = bmesh.new()
            uc = 9 + (k % 2)
            don = rs.uniform(0, 6.283)
            merkez_ust = bm.verts.new((x, y, zz + rr * 1.05))
            halka = []
            for i in range(uc * 2):
                a = don + math.pi * i / uc
                d = rr * (1.0 if i % 2 == 0 else 0.62)
                sark = -0.22 * rr if i % 2 == 0 else 0.0
                halka.append(bm.verts.new((x + d * math.cos(a), y + d * math.sin(a), zz + sark)))
            alt = bm.verts.new((x, y, zz + 0.1 * rr))
            for i in range(len(halka)):
                j = (i + 1) % len(halka)
                bm.faces.new((merkez_ust, halka[i], halka[j]))
                bm.faces.new((alt, halka[j], halka[i]))
            _nesne(bm, "Dg_kozalak", M['kozalak_acik'] if k >= n - 2 else M['kozalak'], L, duz=True)
        silindir_z(x, y, z + h * 0.86, z + h * 1.02, 0.12 * r, M['kozalak_acik'], "Dg_kozalak_uc", L, segs=8, r_ust=0.01, pah=0.0)
        return
    if tur == 'hus':
        h = 3.6 * r
        egim = rs.uniform(-0.25, 0.25)
        silindir_z(x, y, z - 0.2, z + h, 0.12 * r, M['hus'], "Dg_hus", L, segs=10, r_ust=0.07 * r, pah=0.0)
        for k in range(6):
            zz = z + rs.uniform(0.3, 0.9) * h
            a = rs.uniform(0, 6.283)
            kubbe(x + 0.12 * r * math.cos(a), y + 0.12 * r * math.sin(a), zz, 0.05 * r, 0.05 * r, 0.10 * r, M['govde_koyu'], "Dg_hus_benek", L)
        for k in range(7):
            a = rs.uniform(0, 6.283)
            d = rs.uniform(0.2, 0.75) * r
            _dg_top(x + d * math.cos(a) + egim * r, y + d * math.sin(a), z + h * rs.uniform(0.7, 1.05), rs.uniform(0.45, 0.65) * r,
                    1.1, M['yaprak_acik'] if k % 3 else M['yaprak2'], "Dg_hus_yaprak", L, rs, seg=14)
        return
    if tur == 'kavak':
        # kavak: ince uzun govde, dar sutun tac (ust uste 7 uzun topak), sari-yesil
        h = 5.2 * r
        silindir_z(x, y, z - 0.2, z + h * 0.5, 0.13 * r, M['govde'], "Dg_govde", L, segs=10, r_ust=0.08 * r, pah=0.0)
        for k in range(8):
            t = k / 7.0
            rr = (0.55 - 0.25 * abs(t - 0.35)) * r
            _dg_top(x + rs.uniform(-0.1, 0.1) * r, y + rs.uniform(-0.1, 0.1) * r, z + h * (0.32 + 0.62 * t), rr, 1.5,
                    M['kavak'] if k % 3 else M['yaprak_acik'], "Dg_kavak", L, rs, seg=14)
        return
    if tur == 'fistik':
        # fistik cami: uzun, egri, cogu ciplak govde; tepede yassi semsiye tac (koyu yesil topaklar)
        h = 3.4 * r
        bx, by = rs.uniform(-0.6, 0.6) * r, rs.uniform(-0.6, 0.6) * r
        yol = [(x + bx * (t ** 1.6), y + by * (t ** 1.6), z - 0.2 + (h + 0.2) * t) for t in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)]
        boru_yol(yol, 0.15 * r, M['govde_cam'], "Dg_govde_cam", L, segs=10)
        tx, ty = x + bx, y + by
        for k in range(3):
            a = rs.uniform(0, 6.283)
            _dg_dal(tx, ty, z + h * 0.9, tx + 0.8 * r * math.cos(a), ty + 0.8 * r * math.sin(a), z + h * 1.02, 0.08 * r, 0.04 * r, M['govde_cam'], L)
        for k in range(11):
            a = rs.uniform(0, 6.283)
            d = rs.uniform(0.0, 1.15) * r
            _dg_top(tx + d * math.cos(a), ty + d * math.sin(a), z + h + rs.uniform(0.05, 0.4) * r, rs.uniform(0.45, 0.7) * r, 0.5,
                    M['kozalak_acik'] if k % 4 == 0 else M['kozalak'], "Dg_fistik", L, rs, seg=14)
        return
    if tur == 'sogut':
        # sogut: kalin egik govde, genis kubbe tac ve kenarindan sarkan ince dal pusulleri (yere dogru)
        h = 1.6 * r
        eg = rs.uniform(0, 6.283)
        ex, ey = 0.35 * r * math.cos(eg), 0.35 * r * math.sin(eg)
        yol = [(x + ex * t, y + ey * t, z - 0.2 + (h + 0.2) * t) for t in (0.0, 0.33, 0.66, 1.0)]
        boru_yol(yol, 0.24 * r, M['govde'], "Dg_govde", L, segs=10)
        tx, ty, tz = x + ex, y + ey, z + h
        for k in range(9):
            a = rs.uniform(0, 6.283)
            d = rs.uniform(0.0, 0.8) * r
            _dg_top(tx + d * math.cos(a), ty + d * math.sin(a), tz + rs.uniform(0.6, 1.1) * r, rs.uniform(0.55, 0.75) * r, 0.75,
                    M['sogut'] if k % 3 else M['yaprak_acik'], "Dg_sogut", L, rs, seg=14)
        for k in range(34):
            a = 6.283 * k / 34 + rs.uniform(-0.08, 0.08)
            d = rs.uniform(1.0, 1.4) * r
            sx, sy, sz = tx + d * math.cos(a), ty + d * math.sin(a), tz + rs.uniform(0.6, 1.2) * r
            boy = rs.uniform(1.2, 2.2) * r
            yol = [(sx + 0.15 * r * math.cos(a) * u, sy + 0.15 * r * math.sin(a) * u, sz - boy * (u ** 1.3)) for u in (0.0, 0.35, 0.7, 1.0)]
            boru_yol(yol, 0.028 * r, M['sogut'] if k % 2 else M['sogut_koyu'], "Dg_sogut_pus", L, segs=5)
            # pusulun boyunca kucuk yaprak tutamlari (ince sopa gibi durmasin)
            for u in (0.3, 0.55, 0.8):
                kubbe(sx + 0.15 * r * math.cos(a) * u, sy + 0.15 * r * math.sin(a) * u, sz - boy * (u ** 1.3),
                      0.09 * r, 0.09 * r, 0.16 * r, M['sogut'] if (k + int(u * 10)) % 2 else M['sogut_koyu'], "Dg_sogut_tutam", L)
        return
    if tur in ('meyve', 'cicekli'):
        # kucuk bahce agaci: kisa govde, yuvarlak tac; meyvede kirmizi elmalar, cicekli: pembe tac ve beyaz cicek noktalari
        h = 1.2 * r
        boru_yol([(x, y, z - 0.2), (x + 0.1 * r, y, z + h * 0.6), (x, y + 0.08 * r, z + h)], 0.14 * r, M['govde'], "Dg_govde", L, segs=8)
        for k in range(8):
            a = rs.uniform(0, 6.283)
            d = rs.uniform(0.1, 0.55) * r
            ton = (M['cicek_pembe'] if k % 3 else M['cicek_pembe_acik']) if tur == 'cicekli' else (M['yaprak2'] if k % 3 else M['yaprak_acik'])
            _dg_top(x + d * math.cos(a), y + d * math.sin(a), z + h + rs.uniform(0.3, 0.8) * r, rs.uniform(0.45, 0.6) * r, 0.85, ton,
                    "Dg_meyve", L, rs, seg=14)
        for k in range(12):
            a = rs.uniform(0, 6.283)
            d = rs.uniform(0.6, 0.95) * r
            kubbe(x + d * math.cos(a), y + d * math.sin(a), z + h + rs.uniform(0.3, 1.0) * r, 0.09 * r, 0.09 * r, 0.09 * r,
                  M['elma'] if tur == 'meyve' else M['cicek_b'], "Dg_elma", L)
        return
    # yapraklı (mese genis ve kalin): govde (dipte genis), dallar, topaklar
    mese = tur == 'mese'
    h = (1.5 if mese else 1.9) * r
    ex, ey = rs.uniform(-0.18, 0.18) * r, rs.uniform(-0.18, 0.18) * r
    yol = [(x + ex * t * t, y + ey * t * t, z - 0.2 + (h + 0.2) * t) for t in (0.0, 0.25, 0.5, 0.75, 1.0)]
    boru_yol(yol, (0.28 if mese else 0.19) * r, M['govde'], "Dg_govde", L, segs=10)
    # kabuk: gövdede birkaç koyu boğum
    for k in range(3):
        a = rs.uniform(0, 6.283)
        zz = z + rs.uniform(0.2, 0.8) * h
        kubbe(x + ex * 0.5 + 0.2 * r * math.cos(a), y + ey * 0.5 + 0.2 * r * math.sin(a), zz, 0.06 * r, 0.06 * r, 0.08 * r, M['govde_koyu'], "Dg_bogum", L)
    for k in range(3):
        a = rs.uniform(0, 6.283)
        kubbe(x + 0.2 * r * math.cos(a), y + 0.2 * r * math.sin(a), z, 0.16 * r, 0.10 * r, 0.12 * r, M['govde'], "Dg_kok", L)
    tx, ty, tz = x + ex, y + ey, z + h
    uclar = [(tx, ty, tz + 0.9 * r)]
    for k in range(rs.randint(4, 5) if mese else rs.randint(3, 4)):
        a = rs.uniform(0, 6.283) + k * 1.9
        d = rs.uniform(1.1, 1.45) * r if mese else rs.uniform(0.75, 1.05) * r
        ux, uy, uz = tx + d * math.cos(a), ty + d * math.sin(a), tz + rs.uniform(0.2, 0.7) * r
        _dg_dal(tx, ty, tz - 0.3 * r, ux, uy, uz, 0.11 * r, 0.05 * r, M['govde'], L)
        uclar.append((ux, uy, uz))
    # ic koyu kumeler (derinlik), sonra dis topaklar: alt / golge tarafi koyu, ust acik
    for (ux, uy, uz) in uclar:
        _dg_top(ux, uy, uz, 0.62 * r, 0.9, M['yaprak_koyu'], "Dg_yaprak_ic", L, rs, seg=12)
    n = rs.randint(16, 20) if mese else rs.randint(11, 15)
    for k in range(n):
        ux, uy, uz = uclar[k % len(uclar)]
        a = rs.uniform(0, 6.283)
        d = rs.uniform(0.25, 0.6) * r
        zz = uz + rs.uniform(-0.25, 0.55) * r
        ton = M['yaprak_acik'] if zz > tz + 0.75 * r else (M['mese' if mese else 'yaprak'] if rs.random() < 0.6 else M['yaprak2'])
        rr = rs.uniform(0.42, 0.62) * r
        cx2, cy2 = ux + d * math.cos(a), uy + d * math.sin(a)
        _dg_top(cx2, cy2, zz, rr, 0.75 if mese else 0.85, ton, "Dg_yaprak", L, rs)
        # yaprak kumesinin ustunde 2-3 kucuk kabarik tutam (isiga donen acik uclar)
        for t in range(rs.randint(2, 3)):
            b = rs.uniform(0, 6.283)
            _dg_top(cx2 + 0.45 * rr * math.cos(b), cy2 + 0.45 * rr * math.sin(b), zz + 0.55 * rr, 0.38 * rr, 0.8,
                    M['yaprak_acik'] if zz > tz + 0.4 * r else ton, "Dg_tutam", L, rs, seg=10)


def _dg_kaya(x, y, z, r, M, L, rs, yosun=True):
    """u325d: kaya: dusuk cokgenli, yassi ve yamuk (kirik yuzeyler duz golgeli), ustte catlak cizgisi, kuzey tarafinda yosun
    yamasi, dibi topraga gomulu."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    sx, sy, sz = rs.uniform(1.0, 1.5), rs.uniform(0.8, 1.2), rs.uniform(0.55, 0.85)
    don = rs.uniform(0, 6.283)
    ca, sa = math.cos(don), math.sin(don)
    for v in bm.verts:
        q = v.co
        k = 1.0 + rs.uniform(-0.16, 0.16)
        qx, qy = q.x * sx * k, q.y * sy * k
        qz = q.z * sz * k
        if qz < -0.25:
            qz = -0.25 - (qz + 0.25) * 0.2
        v.co = Vector((x + (qx * ca - qy * sa) * r, y + (qx * sa + qy * ca) * r, z + (qz + 0.15) * r))
    _nesne(bm, "Dg_kaya", M['kaya' if rs.random() < 0.6 else 'kaya_acik'], L, duz=True)
    # catlak
    a = rs.uniform(0, 6.283)
    yol = [(x + (t - 0.5) * 1.1 * r * math.cos(a), y + (t - 0.5) * 1.1 * r * math.sin(a), z + (0.15 + sz * 0.98) * r) for t in (0.1, 0.5, 0.9)]
    boru_yol(yol, 0.02 * r + 0.008, M['kaya_koyu'], "Dg_kaya_catlak", L, segs=4)
    if yosun:
        kubbe(x - 0.15 * r, y + 0.25 * r, z + (0.15 + sz * 0.9) * r, 0.55 * r, 0.4 * r, 0.12 * r, M['yosun'], "Dg_yosun", L)


def _dg_cali(x, y, z, r, M, L, rs):
    """u325d: cali: 5-8 duzensiz topak (alt koyu, ust acik), bazilarinda kucuk kirmizi / beyaz meyve ya da cicek noktalari."""
    meyve = rs.random() < 0.45
    for k in range(rs.randint(5, 8)):
        a = rs.uniform(0, 6.283)
        d = rs.uniform(0.0, 0.55) * r
        zz = z + rs.uniform(0.25, 0.7) * r
        _dg_top(x + d * math.cos(a), y + d * math.sin(a), zz, rs.uniform(0.38, 0.55) * r, 0.8,
                M['cali'] if zz < z + 0.5 * r else M['yaprak_acik'], "Dg_cali", L, rs, seg=12)
    if meyve:
        renk = M['elma'] if rs.random() < 0.6 else M['cicek_b']
        for k in range(10):
            a = rs.uniform(0, 6.283)
            d = rs.uniform(0.3, 0.75) * r
            kubbe(x + d * math.cos(a), y + d * math.sin(a), z + rs.uniform(0.4, 0.95) * r, 0.06, 0.06, 0.06, renk, "Dg_cali_meyve", L)


def _dg_saz(x, y, z, r, M, L, rs):
    """u325d: saz kumesi: 14-22 egri, sivri yaprak (incelen serit, dibi koyu yesil, ucu sari-yesil), 2-4 tanesinde kahverengi
    puro (kofa) basak."""
    n = rs.randint(14, 22)
    for k in range(n):
        a = rs.uniform(0, 6.283)
        d = rs.uniform(0.0, 0.35) * r
        bx, by = x + d * math.cos(a), y + d * math.sin(a)
        boy = rs.uniform(0.8, 1.5) * r
        eg = rs.uniform(0.15, 0.45) * boy
        yon = rs.uniform(0, 6.283)
        bm = bmesh.new()
        onceki = None
        for i in range(6):
            t = i / 5.0
            w = 0.045 * r * (1.0 - t)
            cx_, cy_ = bx + eg * (t ** 2) * math.cos(yon), by + eg * (t ** 2) * math.sin(yon)
            cz_ = z + boy * t
            px_, py_ = -math.sin(yon) * w, math.cos(yon) * w
            v1 = bm.verts.new((cx_ - px_, cy_ - py_, cz_))
            v2 = bm.verts.new((cx_ + px_, cy_ + py_, cz_))
            if onceki:
                bm.faces.new((onceki[0], v1, v2, onceki[1]))
            onceki = (v1, v2)
        _nesne(bm, "Dg_saz", M['saz'] if k % 3 else M['saz_koyu'], L)
    for k in range(rs.randint(2, 4)):
        a = rs.uniform(0, 6.283)
        d = rs.uniform(0.0, 0.25) * r
        bx, by = x + d * math.cos(a), y + d * math.sin(a)
        boy = rs.uniform(1.2, 1.7) * r
        silindir_z(bx, by, z, z + boy, 0.012 * r + 0.006, M['saz_koyu'], "Dg_saz_sap", L, segs=5, pah=0.0)
        silindir_z(bx, by, z + boy - 0.32 * r, z + boy - 0.06 * r, 0.05 * r, M['kofa'], "Dg_kofa", L, segs=8, pah=0.0)


BINA_ORNEK = False   # u337: doga_istek.txt = "bina": C3 gercekci bina ornegi (YeniSehirOnizleme/bina_sira_ev.png)
DOGA_AGAC_KITI = False   # u333: doga_istek.txt = "agaclar": sehrin agac kiti (Resources/SehirPaketi/Agaclar/Agac_gercek_*.fbx)
DOGA_A0 = False      # u328 (yeni sehir A0): kucuk ornegin hafif hali; ayni sahne Unity'ye FBX olarak da gider (GarajToon karsilastirmasi)
DG_DESEN_KAYIT = {}  # malzeme adi -> desen (Unity'de GarajToon ayarlari icin)
A0_KAMERA = (-50.0, None)   # kameranin x'i; y'si nehirden hesaplanir (doga_kucuk_cek ile ayni)
# ==================================================================== C3: GERCEKCI BINA (ilk ornek, u337)
# Erman'in kurallari (YENI_SEHIR.md): gercek olculer ve yapi mantigi, gercekci renkler, yalniz bina (cevre ogesi yok), binanin
# altinda zemin yok, canli yok. Ilk ornek: Victoria donemi Londra sira evi (3 ev). Olcu metre; on cephe y = 0 duzleminde, -y'ye bakar.

def _gb_kutu(x0, x1, y0, y1, z0, z1, mat, ad, L, pah=0.0):
    return prizma([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, ad, mat, L, pah=pah, pah_seg=2)


def _gb_tugla_mat(ad, renkler, harc, en=0.215, boy=0.075, olcek=1.0):
    """Tugla orgusu (Blender Brick Texture, nesne koordinati = metre): toon'da korunan yapisal desen."""
    m, nt, b = _mat(ad, hx(renkler[0]), 0.9)
    try:
        k = _koord(nt)
        # u = x + y (on cephede x, yan cephede y degisir; ikisinde de yatay), v = z: tugla sirasi her duvarda yatay
        ay = _d(nt, "ShaderNodeSeparateXYZ")
        _bag(nt, k, ay.inputs[0])
        top = _d(nt, "ShaderNodeMath")
        top.operation = 'ADD'
        _bag(nt, ay.outputs[0], top.inputs[0])
        _bag(nt, ay.outputs[1], top.inputs[1])
        bir = _d(nt, "ShaderNodeCombineXYZ")
        _bag(nt, top.outputs[0], bir.inputs[0])
        _bag(nt, ay.outputs[2], bir.inputs[1])
        br = _d(nt, "ShaderNodeTexBrick")
        _bag(nt, bir.outputs[0], br.inputs["Vector"])
        br.inputs["Color1"].default_value = (*hx(renkler[0]), 1.0)
        br.inputs["Color2"].default_value = (*hx(renkler[1]), 1.0)
        br.inputs["Mortar"].default_value = (*hx(harc), 1.0)
        br.inputs["Scale"].default_value = olcek
        br.inputs["Mortar Size"].default_value = 0.010
        br.inputs["Brick Width"].default_value = en
        br.inputs["Row Height"].default_value = boy
        br.inputs["Bias"].default_value = -0.2
        try:
            br.offset = 0.5
            br.squash_frequency = 1
        except Exception:
            pass
        renk = br.outputs["Color"]
        _bag(nt, renk, b.inputs["Base Color"])
        DG_DESEN_KAYIT[m.name] = dict(renk=list(renkler), olcek=0.0, esik=0.5, kes=0.03, benek=None, tugla=[en, boy, harc])
    except Exception as e:
        log("tugla deseni kurulamadi:", ad, e)
    return m


def _gb_pencere(x, z0, gen, boy, L, M, y_duvar=0.0, derinlik=0.13, ust_bolme=2, alt_bolme=2, kemer=False, tas=True):
    """Giyotin pencere: duvardaki bosluk (kesici), ic kasa, iki kanat (ust kanat onde), kayitlar, cam (koyu), tas denizlik ve lento.
    Kesici nesneyi dondurur (duvardan bool ile cikarilir)."""
    x0, x1, z1 = x - gen / 2, x + gen / 2, z0 + boy
    kes = _gb_kutu(x0, x1, y_duvar - 0.05, y_duvar + derinlik + 0.05, z0, z1, M['kesici'], "Gb_kesici", [])
    yi = y_duvar + derinlik        # kasanin dis yuzu (duvardan iceride)
    # cam (iki kanat) ve kasa
    _gb_kutu(x0, x1, yi + 0.04, yi + 0.06, z0, z1, M['cam'], "Gb_cam", L)
    t = 0.055                       # kasa / kayit kalinligi
    for (a0, a1, b0, b1) in ((x0, x0 + t, z0, z1), (x1 - t, x1, z0, z1), (x0, x1, z0, z0 + t), (x0, x1, z1 - t, z1)):
        _gb_kutu(a0, a1, yi - 0.02, yi + 0.04, b0, b1, M['dograma'], "Gb_kasa", L)
    zm = z0 + boy * 0.5
    # ust kanat onde (dis ray), alt kanat icte: bulusma rayi
    _gb_kutu(x0, x1, yi - 0.035, yi + 0.0, zm - 0.03, zm + 0.03, M['dograma'], "Gb_ray", L)
    for (zz0, zz1, n, yk) in ((z0, zm, alt_bolme, 0.0), (zm, z1, ust_bolme, -0.03)):
        for i in range(1, n):
            xx = x0 + gen * i / n
            _gb_kutu(xx - 0.012, xx + 0.012, yi + yk - 0.005, yi + yk + 0.035, zz0, zz1, M['dograma'], "Gb_kayit", L)
    if tas:
        # tas denizlik (duvardan disari tasar, egimli ust yuzey yerine basamakli) ve lento
        _gb_kutu(x0 - 0.08, x1 + 0.08, y_duvar - 0.07, yi, z0 - 0.09, z0, M['tas'], "Gb_denizlik", L)
        _gb_kutu(x0 - 0.06, x1 + 0.06, y_duvar - 0.025, y_duvar + 0.02, z1, z1 + 0.22, M['tas'], "Gb_lento", L)
    return kes


def _gb_bool(hedef, kesiciler):
    """hedef nesneden kesicileri cikarir (her kesiciye bir Boolean; sahnenin kendi depsgraph'i ile degerlendirilip mesh'e yazilir:
    arka planda (-b) bpy.ops baglamina guvenilmez); kesiciler silinir."""
    if not kesiciler:
        return
    for k in kesiciler:
        md = hedef.modifiers.new("Bosluk", 'BOOLEAN')
        md.operation = 'DIFFERENCE'
        md.object = k
        try:
            md.solver = 'EXACT'
        except Exception:
            pass
        k.hide_render = True
    try:
        dg = SC.view_layers[0].depsgraph
        dg.update()
        ev = hedef.evaluated_get(dg)
        yeni = bpy.data.meshes.new_from_object(ev)
        eski = hedef.data
        hedef.modifiers.clear()
        hedef.data = yeni
        _MADE['meshes'].append(yeni)
        try:
            if eski.users == 0:
                bpy.data.meshes.remove(eski)
        except Exception:
            pass
    except Exception as e:
        log("bool uygulanamadi:", e)
        for md in list(hedef.modifiers):
            if md.type == 'BOOLEAN':
                hedef.modifiers.remove(md)
    for k in kesiciler:
        try:
            bpy.data.objects.remove(k, do_unlink=True)
        except Exception:
            pass


def gb_sira_ev(L, M, x_bas, ev_say=3, rs=None):
    """Victoria sira evi (1870'ler, Londra): ev basina 5,4 m cephe, 10 m derinlik, uc kat (zemin 3,3 / birinci 3,1 / ikinci 2,8 m),
    sari stok tugla, zemin ve birinci katta sivali kesik koseli cumba (bay), basamakli giris (0,45 m kot farki: 3 basamak), sivali
    kapi soveleri ve yarim daire olmayan duz fanlight, tas denizlik ve lentolar, ikinci katta iki pencere; arduvaz kirma yerine sirt
    caddeye paralel besik cati, ortak duvarlarda tugla baca yigini ve toprak baca kulahlari, sacak oluğu ve evler arasinda inis borusu."""
    import random
    rs = rs or random.Random(5)
    W, D = 5.4, 10.0
    kot = 0.45
    katlar = (3.3, 3.1, 2.8)
    H = kot + sum(katlar)
    for e in range(ev_say):
        x0 = x_bas + e * W
        x1 = x0 + W
        # govde (temel kotundan cati sacagina): on duvar ayri nesne (pencere bosluklari bool ile)
        on = _gb_kutu(x0, x1, 0.0, 0.34, 0.0, H, M['tugla'], "Gb_on_duvar", L)
        _gb_kutu(x0, x1, 0.34, D, 0.0, H, M['tugla'], "Gb_govde", L)
        # su basman (plinth): sivali, kot hizasina kadar
        _gb_kutu(x0, x1, -0.03, 0.34, 0.0, kot + 0.15, M['siva'], "Gb_basman", L)
        kesiciler = []
        # kapi: solda (komsu evle aynalanir: cift evler kapilari yan yana)
        sol = (e % 2 == 0)
        kx = x0 + 0.95 if sol else x1 - 0.95
        kg, kh = 1.0, 2.35
        kesiciler.append(_gb_kutu(kx - kg / 2, kx + kg / 2, -0.05, 0.4, kot, kot + kh + 0.55, M['kesici'], "Gb_kesici", []))
        # kapi kanadi (koyu, panelli), fanlight (cam), sivali soveler ve konsollu sacak
        kr = rs.choice(('kapi_lacivert', 'kapi_yesil', 'kapi_siyah', 'kapi_bordo'))
        _gb_kutu(kx - kg / 2, kx + kg / 2, 0.24, 0.30, kot, kot + kh, M[kr], "Gb_kapi", L)
        for (pz0, pz1) in ((kot + 0.25, kot + 1.05), (kot + 1.25, kot + 2.15)):
            for px in (kx - kg / 4, kx + kg / 4):
                _gb_kutu(px - 0.17, px + 0.17, 0.225, 0.24, pz0, pz1, M[kr], "Gb_kapi_pano", L)
        _gb_kutu(kx - kg / 2, kx + kg / 2, 0.26, 0.28, kot + kh + 0.06, kot + kh + 0.5, M['cam'], "Gb_fanlight", L)
        _gb_kutu(kx - kg / 2, kx + kg / 2, 0.22, 0.26, kot + kh, kot + kh + 0.06, M['dograma'], "Gb_fan_kasa", L)
        for sx in (kx - kg / 2 - 0.22, kx + kg / 2):
            _gb_kutu(sx, sx + 0.22, -0.08, 0.02, kot, kot + kh + 0.55, M['siva'], "Gb_pilaster", L)
        _gb_kutu(kx - kg / 2 - 0.32, kx + kg / 2 + 0.32, -0.22, 0.02, kot + kh + 0.55, kot + kh + 0.75, M['siva'], "Gb_kapi_sacak", L)
        # basamaklar (3 x 15 cm): yalniz binanin giris elemani; kaldirima tasmaz
        for i in range(3):
            d0 = -0.30 * (3 - i)
            _gb_kutu(kx - kg / 2 - 0.05, kx + kg / 2 + 0.05, d0, 0.24, 0.0, kot * (i + 1) / 3, M['tas'], "Gb_basamak", L)
        # cumba (zemin + birinci kat): kesik koseli, sivali, uc pencereli; kapinin karsi tarafinda
        bx = x1 - 1.85 if sol else x0 + 1.85
        bw, bd = 2.5, 0.75
        cz0, cz1 = kot, kot + katlar[0] + katlar[1]
        cb = [(bx - bw / 2, 0.0), (bx + bw / 2, 0.0), (bx + bw / 2 - 0.45, -bd), (bx - bw / 2 + 0.45, -bd)]
        cumba = prizma(cb, 0.0, cz1, "Gb_cumba", M['siva'], L)
        ck = []
        for kat, (zz, hh) in enumerate(((cz0 + 0.55, 1.95), (cz0 + katlar[0] + 0.5, 1.8))):
            # on yuz pencere
            ck.append(_gb_pencere(bx, zz, 1.05, hh, L, M, y_duvar=-bd, derinlik=0.1, tas=False))
            # yan (kesik) yuzler: dar pencereler (yaklasik: yan yuzun ortasinda, yuze dik kesici)
            for sgn in (-1, 1):
                ox = bx + sgn * (bw / 2 - 0.225)
                kes = _gb_kutu(ox - 0.12, ox + 0.12, -bd * 0.5 - 0.3, -bd * 0.5 + 0.3, zz, zz + hh, M['kesici'], "Gb_kesici", [])
                ck.append(kes)
                _gb_kutu(ox - 0.12, ox + 0.12, -bd * 0.5 - 0.02, -bd * 0.5 + 0.02, zz, zz + hh, M['cam'], "Gb_cam", L)
            # kat arasi kornis
            prizma([(p[0] + (0.06 if p[0] > bx else -0.06), p[1] - (0.06 if p[1] < 0 else 0)) for p in cb], zz + hh + 0.12, zz + hh + 0.3,
                   "Gb_cumba_kornis", M['siva'], L)
        _gb_bool(cumba, ck)
        # cumbanin catisi (kursun kaplama, alcak egim)
        prizma([(p[0] + (0.08 if p[0] > bx else -0.08), p[1] - (0.08 if p[1] < 0 else 0)) for p in cb], cz1, cz1 + 0.12, "Gb_cumba_cati", M['kursun'], L)
        # birinci kat: kapinin ustunde tek pencere
        z1k = kot + katlar[0]
        kesiciler.append(_gb_pencere(kx, z1k + 0.5, 1.0, 1.85, L, M))
        # ikinci kat: iki pencere (cumbanin ve kapinin aksinda)
        z2k = kot + katlar[0] + katlar[1]
        for ax in (kx, bx):
            kesiciler.append(_gb_pencere(ax, z2k + 0.55, 0.95, 1.45, L, M))
        # kat silmesi (birinci kat taban hizasi) ve sacak kornisi
        _gb_kutu(x0, x1, -0.06, 0.02, z1k - 0.05, z1k + 0.12, M['siva'], "Gb_silme", L)
        _gb_kutu(x0 - 0.0, x1 + 0.0, -0.28, 0.02, H - 0.2, H, M['siva'], "Gb_kornis", L)
        for i in range(9):
            cxk = x0 + 0.3 + i * (W - 0.6) / 8
            _gb_kutu(cxk - 0.05, cxk + 0.05, -0.22, 0.0, H - 0.36, H - 0.2, M['siva'], "Gb_konsol", L)
        _gb_bool(on, kesiciler)
    # cati: sirt caddeye paralel, 38 derece, sacak tasmasi kornisin ustunde
    xa, xb = x_bas, x_bas + ev_say * W
    egim = math.radians(38.0)
    yk = D * 0.5
    zs = H + yk * math.tan(egim)
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in ((xa, -0.32, H), (xb, -0.32, H), (xb, yk, zs), (xa, yk, zs), (xa, D + 0.3, H), (xb, D + 0.3, H))]
    bm.faces.new((v[0], v[1], v[2], v[3]))
    bm.faces.new((v[3], v[2], v[5], v[4]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    cati = _nesne(bm, "Gb_cati", M['arduvaz'], L, duz=True)
    # yan (kalkan) duvarlar: cati ucgeni tugla; cati yuzeyi ucgenin onunde biter (bargeboard yerine tas kapak)
    for xg, sg in ((xa, 1.0), (xb, -1.0)):
        bmg = bmesh.new()
        t0 = 0.0 if sg > 0 else -0.34
        t1 = 0.34 if sg > 0 else 0.0
        for dx in (t0, t1):
            pass
        g = [bmg.verts.new(p) for p in ((xg + t0, 0.0, H), (xg + t0, D, H), (xg + t0, yk, zs - 0.02),
                                         (xg + t1, 0.0, H), (xg + t1, D, H), (xg + t1, yk, zs - 0.02))]
        bmg.faces.new((g[0], g[1], g[2]))
        bmg.faces.new((g[3], g[5], g[4]))
        bmg.faces.new((g[0], g[3], g[4], g[1]))
        bmg.faces.new((g[1], g[4], g[5], g[2]))
        bmg.faces.new((g[2], g[5], g[3], g[0]))
        bmesh.ops.recalc_face_normals(bmg, faces=bmg.faces[:])
        _nesne(bmg, "Gb_kalkan", M['tugla'], L, duz=True)
    try:
        md = cati.modifiers.new("Kalinlik", 'SOLIDIFY')
        md.thickness = 0.06
    except Exception:
        pass
    # mahya kapak sirasi
    _gb_kutu(xa, xb, yk - 0.09, yk + 0.09, zs - 0.03, zs + 0.07, M['mahya'], "Gb_mahya", L)
    # sacak olugu (yarim daire yerine dikdortgen kesit, koyu) ve inis borulari (evler arasinda)
    _gb_kutu(xa, xb, -0.42, -0.3, H - 0.02, H + 0.1, M['oluk'], "Gb_oluk", L)
    for e in range(ev_say + 1):
        px = xa + e * W
        if e in (0, ev_say):
            px += 0.12 if e == 0 else -0.12
        silindir_z(px, -0.36, 0.0, H, 0.045, M['oluk'], "Gb_inis", L, segs=10, pah=0.0)
    # baca yiginlari: ortak duvarlarda ve uclarda, sirtin biraz onunde; toprak kulahlar
    for e in range(ev_say + 1):
        px = xa + e * W
        bw2 = 1.3 if 0 < e < ev_say else 0.8
        ox = px if 0 < e < ev_say else (px + 0.4 if e == 0 else px - 0.4)
        _gb_kutu(ox - bw2 / 2, ox + bw2 / 2, yk - 0.9, yk + 0.25, H, zs + 1.1, M['tugla'], "Gb_baca", L)
        _gb_kutu(ox - bw2 / 2 - 0.05, ox + bw2 / 2 + 0.05, yk - 0.95, yk + 0.3, zs + 1.1, zs + 1.25, M['siva'], "Gb_baca_kapak", L)
        n = 4 if 0 < e < ev_say else 2
        for i in range(n):
            kx = ox - bw2 / 2 + (i + 0.5) * bw2 / n
            silindir_z(kx, yk - 0.35, zs + 1.25, zs + 1.6, 0.11, M['kulah'], "Gb_kulah", L, segs=12, r_ust=0.09, pah=0.0)
    return H


def bina_ornegi(cam, np):
    """C3 ilk ornek: Victoria sira evi, menu sahnelerinin yontemiyle (garaj toon_birlestir) -> YeniSehirOnizleme/bina_sira_ev.png."""
    import random
    rs = random.Random(7)
    L = []
    M = {
        'tugla': _gb_tugla_mat("Gb_tugla", ('#B8986A', '#A88A5E', '#C4A77A'), '#D8CFBF'),   # sari Londra stok tuglasi
        'siva': duz_mat("Gb_siva", '#E9E4D8', 0.8),          # krem-beyaz sivali tas taklidi
        'tas': duz_mat("Gb_tas", '#D6CFC0', 0.85, gurultu=0.2),  # Portland / Bath tasi
        'dograma': duz_mat("Gb_dograma", '#F2F0EA', 0.5),     # beyaz boyali ahsap dograma
        'cam': duz_mat("Gb_cam", '#2B3440', 0.15),            # koyu cam (ic karanlik)
        'arduvaz': _gb_tugla_mat("Gb_arduvaz", ('#4A4F58', '#555A63', '#3F444C'), '#2E3238', en=0.3, boy=0.12),
        'mahya': duz_mat("Gb_mahya", '#6B4A3A', 0.8),
        'kursun': duz_mat("Gb_kursun", '#7C8286', 0.6),
        'oluk': duz_mat("Gb_oluk", '#24272B', 0.5),
        'kulah': duz_mat("Gb_kulah", '#A86A48', 0.8),
        'kapi_lacivert': duz_mat("Gb_kapi_lacivert", '#1F2A44', 0.4),
        'kapi_yesil': duz_mat("Gb_kapi_yesil", '#1F3A2E', 0.4),
        'kapi_siyah': duz_mat("Gb_kapi_siyah", '#1B1C1E', 0.4),
        'kapi_bordo': duz_mat("Gb_kapi_bordo", '#4A1C22', 0.4),
        'kesici': duz_mat("Gb_kesici", '#FF00FF', 0.5),
        'zemin': duz_mat("Gb_zemin", '#BDB6A8', 0.9),
    }
    gb_sira_ev(L, M, 0.0, 3, rs)
    # notr zemin (yalniz render icin; binanin parcasi degil)
    _gb_kutu(-20, 40, -25, 25, -0.05, 0.0, M['zemin'], "Gb_render_zemin", L)
    # kamera: kaldirimin karsisindan, goz hizasinin biraz ustunden, 3/4 aci
    tx, ty, tz = 8.1, 2.0, 5.2
    hedef = Vector((tx, ty, tz))
    cam.data.type = 'PERSP'
    cam.data.sensor_width = 36.0
    cam.data.lens = 30.0
    cam.data.clip_start = 0.1
    cam.data.clip_end = 300.0
    cam.location = (-6.5, -19.0, 4.2)
    cam.rotation_euler = (hedef - Vector(cam.location)).to_track_quat('-Z', 'Y').to_euler()
    for o in SC.objects:
        if o.type == 'LIGHT' and o.data.type == 'SUN':
            e = math.radians(34.0)
            o.data.energy = 4.6
            o.data.color = (1.0, 0.90, 0.78)
            o.data.angle = math.radians(0.6)
            o.rotation_euler = Vector((math.cos(e) * 0.75, math.cos(e) * 0.66, -math.sin(e))).normalized().to_track_quat('-Z', 'Y').to_euler()
    try:
        bg = SC.world.node_tree.nodes.get("Background")
        bg.inputs[0].default_value = (0.62, 0.70, 0.92, 1.0)
        bg.inputs[1].default_value = 0.16
    except Exception:
        pass
    _garaj_toon_ciz(np, "bina_sira_ev", 1920, 1080)


def _garaj_toon_ciz(np, ad, W, H):
    """Menu sahnelerinin yontemi: tek Cycles cizimi (toon_gecis pass), garajin toon_birlestir'i (AYAR_TOON), gok gecisi."""
    gns = None
    try:
        gns = _dg_garaj_ns()
    except Exception:
        log("UYARI garaj kutuphanesi:\n" + traceback.format_exc())
    GA = gns['AYAR'] if gns else dict(AYAR, pozlama=0.0, toon_pass_doygunluk=1.0)
    tg = _tg()
    ay = tg['tg_ayar'](GA)
    g = tg['tg_ciz'](SC, lambda yy: _ciz(yy, W, H, 128), os.path.join(OUT_DIR, "gecis_%s.exr" % ad), 0.35, ay, log)
    poz = float(GA['pozlama']) + float(GA.get('toon_isik_poz', 0.0))
    doy = float(ay('toon_pass_doygunluk')) / max(1e-3, float(GA.get('toon_doygunluk', 1.0)))
    renk, isik, bilgi = tg['tg_renk_isik'](g, ay, poz, W, doy, float(GA.get('toon_ao_tavan', 0.0)), log)
    renk, isik = np.flipud(renk).copy(), np.flipud(isik).copy()
    if gns:
        cik = gns['toon_birlestir'](renk, isik, W, np, None, gns['_toon_esik_bul'](isik, np))
    else:
        h, w = isik.shape[0], isik.shape[1]
        ref = float(np.median(lum(isik[h // 3:2 * h // 3, w // 3:2 * w // 3, :3])))
        cik = np.concatenate([kademe(renk, isik, ref, np, 1), np.ones_like(renk[..., :1])], axis=2)
    al = np.clip(renk[..., 3:4], 0, 1)
    t = np.linspace(0.0, 1.0, cik.shape[0], dtype=np.float32)[:, None, None]
    gok = np.array((0.55, 0.70, 0.90), np.float32) * (1 - t) + np.array((0.86, 0.89, 0.92), np.float32) * t
    rgb = cik[..., :3] * al + gok * (1 - al)
    out = np.concatenate([np.clip(rgb, 0, 1), np.ones_like(rgb[..., :1])], axis=2)
    os.makedirs(DOGA_CIKTI, exist_ok=True)
    yaz_png(out, os.path.join(DOGA_CIKTI, ad + ".png"), np)
    log("yazildi:", os.path.join(DOGA_CIKTI, ad + ".png"))



AGAC_KITI = (('yaprak', 3), ('mese', 2), ('kozalak', 3), ('hus', 2), ('kavak', 2), ('sogut', 1))


def agac_kiti():
    """u333 (B1/B2): sehrin agaclari, doga orneginin gercekci agac ureticisiyle (hafif surum: sehirde binlerce kopya).
    Her agac ayri FBX: <Assets/KuryeTycoon>/Resources/SehirPaketi/Agaclar/Agac_gercek_<tur>_<n>.fbx. City3D agaci hedef boya
    olcekler (olcu onemsiz, metre); garaj stilinde yalniz bunlar kullanilir (City3D.LoadPack). Malzeme adlari Dg_*: GarajStil
    yapraklari iki yuzlu ve desenli yapar. Eksenler kurye_modeller.py ile ayni (ileri -Z, yukari Y, donusum govdeye islenir)."""
    import random
    global DG_GERCEK
    DG_GERCEK = True
    rs = random.Random(333)
    M = {}
    for ad, renk in (('govde', '#5C4C3E'), ('hus', '#E0DCD2'), ('yaprak', '#5B7444'), ('yaprak2', '#6F8A4E'), ('mese', '#55703F'),
                     ('yaprak_koyu', '#465D37'), ('yaprak_acik', '#849D5C'), ('kavak', '#7F9752'), ('sogut', '#8A9E5E'),
                     ('sogut_koyu', '#6C8249'), ('kozalak', '#3E5A47'), ('kozalak_acik', '#4D6A52')):
        M[ad] = duz_mat("Dg_" + ad, renk, 0.8)
    kla = os.path.join(_kok, "Resources", "SehirPaketi", "Agaclar") if _kok else os.path.join(DOGA_CIKTI, "Agaclar")
    os.makedirs(kla, exist_ok=True)
    n = 0
    for tur, adet in AGAC_KITI:
        kat, boy = DG_AGAC_BOY.get(tur, (3.9, 11.0))
        for i in range(adet):
            L = []
            _dg_gercek_agac(0.0, 0.0, boy * rs.uniform(0.9, 1.1), tur, M, L, rs, hafif=True, z0=0.0)
            for o in SC.objects:
                try:
                    o.select_set(o in L)
                except Exception:
                    pass
            yol = os.path.join(kla, "Agac_gercek_%s_%d.fbx" % (tur, i + 1))
            bpy.ops.export_scene.fbx(filepath=yol, use_selection=True, object_types={'MESH'},
                                     apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y',
                                     bake_space_transform=True, mesh_smooth_type='OFF',
                                     use_mesh_modifiers=True, add_leaf_bones=False)
            for o in L:
                try:
                    bpy.data.objects.remove(o, do_unlink=True)
                except Exception:
                    pass
            n += 1
            log("agac:", yol)
    log("agac kiti: %d agac" % n)



DOGA_KUCUK = False   # u325j: doga_istek.txt icinde "kucuk" yaziyorsa: tek yakin cekim, menu kalitesinde


def _dg_garaj_ns():
    """u325k: ana menu garajinin (ana_menu_garaj.py) kutuphane kismi ayri bir ad alaninda (son "ana()" cagrisi haric): toon
    birlesimi (toon_birlestir: dort kademe, kenar korumali yumusatma, lavanta, isik rengi, doygunluk) ve AYAR_TOON oradan gelir;
    sehir de ana menuyle AYNI yontemle cizilir."""
    yol = os.path.join(_kok, "Tools", "Blender", "ana_menu_garaj.py") if _kok else "ana_menu_garaj.py"
    with open(yol, encoding="utf-8") as fh:
        kay = fh.read()
    kay = kay[:kay.rfind("\ntry:\n    ana()")]
    os.environ["KURYE_GARAJ_STIL"] = "toon"
    ns = {'__name__': 'ana_menu_garaj_kutuphane', '__file__': yol}
    exec(compile(kay, yol, 'exec'), ns)
    ns['AYAR'].update(ns['AYAR_TOON'])
    return ns


def _dg_desen(m, renkler, olcek, esik=0.5, kes=0.03, benek=None):
    """Garajdaki gibi YAPISAL desen (toon'da korunur): genis lekeler (keskin sinirli iki ton) + istege bagli benekler."""
    try:
        nt = m.node_tree
        b = nt.nodes.get("Principled BSDF")
        k = _koord(nt)
        g1 = _gurultu(nt, k, olcek, 3.0, 0.55)
        r = _karistir(nt, _aralik(nt, g1, esik - kes, esik + kes, 0.0, 1.0), hx(renkler[0]), hx(renkler[1]))
        if len(renkler) > 2:
            g2 = _gurultu(nt, k, olcek * 2.7, 2.0, 0.5)
            r = _karistir(nt, _aralik(nt, g2, 0.60, 0.62, 0.0, 1.0), r, hx(renkler[2]))
        if benek:
            g3 = _gurultu(nt, k, benek[0], 1.0, 0.4)
            r = _karistir(nt, _aralik(nt, g3, benek[1], benek[1] + 0.02, 0.0, 1.0), r, hx(benek[2]))
        _bag(nt, r, b.inputs["Base Color"])
        DG_DESEN_KAYIT[m.name] = dict(renk=list(renkler), olcek=olcek, esik=esik, kes=kes,
                                      benek=None if not benek else dict(olcek=benek[0], esik=benek[1], renk=benek[2]))
    except Exception as e:
        log("desen kurulamadi:", m.name, e)


def _dg_desenle(M):
    # u325l: renkler garajin sakin tonlarina cekildi (toon birlesimi doygunlugu zaten ~1.6 kat artiriyor)
    _dg_desen(M['cayir'], ('#7F9459', '#8A9C62', '#71874F'), 0.09, benek=(1.6, 0.68, '#9AA86E'))
    _dg_desen(M['cayir2'], ('#869A5E', '#788D53', '#94A56B'), 0.11)
    _dg_desen(M['cayir_koyu'], ('#667C4A', '#5A6F42', '#728752'), 0.12)
    _dg_desen(M['patika'], ('#B49A76', '#A38968', '#C2A984'), 0.5, benek=(9.0, 0.70, '#857260'))
    _dg_desen(M['kum'], ('#CDBB92', '#BFAD84', '#D9C9A3'), 0.4, benek=(7.0, 0.72, '#A39276'))
    _dg_desen(M['islak_kum'], ('#9E8B6C', '#8F7D60', '#AC9A7A'), 0.5)
    _dg_desen(M['su'], ('#4F84A6', '#5990B0', '#47799B'), 0.05, esik=0.52, kes=0.01)
    _dg_desen(M['su_derin'], ('#436F92', '#3E6788', '#4B799C'), 0.05, esik=0.5, kes=0.01)
    _dg_desen(M['siglik'], ('#6B9EB4', '#76A8BC', '#6293A9'), 0.08)
    for a, c in (('yaprak', ('#5B7444', '#68824C', '#4C6339')), ('mese', ('#55703F', '#617C46', '#475F35')),
                 ('yaprak2', ('#6F8A4E', '#7B9656', '#627C45')), ('yaprak_koyu', ('#465D37', '#506840', '#3D5230')),
                 ('yaprak_acik', ('#849D5C', '#91A865', '#778F52')), ('kavak', ('#7F9752', '#8BA25B', '#728949')),
                 ('sogut', ('#8A9E5E', '#96A967', '#7D9154')), ('sogut_koyu', ('#6C8249', '#778C51', '#617541')),
                 ('kozalak', ('#3E5A47', '#47634F', '#35503E')), ('kozalak_acik', ('#4D6A52', '#57745B', '#445F49')),
                 ('kaya', ('#97968F', '#888780', '#A6A49C')), ('govde', ('#5C4C3E', '#4F4135', '#6A5949')),
                 ('hus', ('#E0DCD2', '#D2CEC4', '#3E3A36'))):
        _dg_desen(M[a], c, 1.3)


def _dg_ot_obekleri(noktalar, mat, ad, L, rs):
    """Tek nesnede yuzlerce ot obegi: her obek 5-8 ince, egik bicak (ucgen); boy 0.25-0.6 m."""
    bm = bmesh.new()
    for (x, y, z) in noktalar:
        for k in range(rs.randint(5, 8)):
            a = rs.uniform(0, 2 * math.pi)
            boy = rs.uniform(0.25, 0.6)
            gen = rs.uniform(0.035, 0.06)
            eg = rs.uniform(0.08, 0.35)
            ox, oy = x + rs.uniform(-0.08, 0.08), y + rs.uniform(-0.08, 0.08)
            px, py = -math.sin(a) * gen, math.cos(a) * gen
            v0 = bm.verts.new((ox - px, oy - py, z - 0.02))
            v1 = bm.verts.new((ox + px, oy + py, z - 0.02))
            v2 = bm.verts.new((ox + math.cos(a) * eg * boy, oy + math.sin(a) * eg * boy, z + boy))
            bm.faces.new((v0, v1, v2))
    return _nesne(bm, ad, mat, L, pah=0.0, pah_seg=1)


def doga_kucuk_cek(cam, np, M, L, rs):
    """u325k: ana menu garajinin yontemiyle kucuk ornek: patikada goz hizasina yakin perspektif kamera, alcak ikindi gunesi,
    yapisal desenli malzemeler, kameranin onunde ot obekleri ve cakil; toon birlesimi garajin toon_birlestir'i (AYAR_TOON)."""
    def y_ana(x):
        return -24.0 + 8.0 * math.sin(x / 38.0) + 2.5 * math.sin(x / 14.0 + 0.7)

    def w_ana(x):
        return 24.0 + 3.0 * math.sin(x / 23.0)
    cx = -50.0
    cy = y_ana(cx) + w_ana(cx) * 0.5 + 15.0
    cz = _dg_yuk(cx, cy) + 2.4
    hx_, hy_ = -26.0, y_ana(-26.0) + 1.0
    hedef = Vector((hx_, hy_, _dg_yuk(hx_, hy_) + 1.5))
    # yakin ayrinti: kameranin onundeki ~40 m'lik kamada ot obekleri, patikada cakil
    kenar = lambda x, y: _dg_kenar(x, y)[0]
    yon = (hedef - Vector((cx, cy, cz)))
    yon.z = 0.0
    yon.normalize()
    pat_y = lambda x: y_ana(x) + w_ana(x) * 0.5 + 12.0
    ot = []
    for k in range(9000):
        d = rs.uniform(1.0, 38.0)
        yan = rs.uniform(-0.75, 0.75) * d
        x = cx + yon.x * d - yon.y * yan
        y = cy + yon.y * d + yon.x * yan
        if kenar(x, y) < 1.2 or abs(y - pat_y(x)) < 1.3:
            continue
        if rs.random() > 0.9 - d / 60.0:
            continue
        ot.append((x, y, _dg_yuk(x, y)))
    yarim = len(ot) // 2
    _dg_ot_obekleri(ot[:yarim], M['cayir2'], "Dg_ot_obek", L, rs)
    _dg_ot_obekleri(ot[yarim:], M['cayir_koyu'], "Dg_ot_obek2", L, rs)
    for k in range(260):
        x = cx + rs.uniform(-2.0, 30.0) * yon.x - rs.uniform(-1, 1) * yon.y
        y = pat_y(x) + rs.uniform(-0.85, 0.85)
        _dg_top(x, y, _dg_yuk(x, y) + 0.04, rs.uniform(0.03, 0.09), 0.55, M[rs.choice(('kaya', 'kaya_acik', 'kaya_koyu'))],
                "Dg_cakil", L, rs, seg=8)
    # kamera: perspektif (ana menu gibi), goz hizasina yakin
    cam.data.type = 'PERSP'
    cam.data.sensor_width = 36.0
    cam.data.lens = 26.0
    cam.data.clip_start = 0.1
    cam.data.clip_end = 900.0
    cam.location = (cx, cy, cz)
    cam.rotation_euler = (hedef - Vector((cx, cy, cz))).to_track_quat('-Z', 'Y').to_euler()
    # isik (u325m, garajin oranlari): guclu, alcak, sicak ikindi gunesi guneybatidan, ormanin ARKASINDAN (agaclarin bize bakan
    # yuzu golgede, tepeleri gunesli; uzun golgeler kameraya dogru); gok dolgusu kisik (garajda gok / gunes ~0.1)
    for o in SC.objects:
        if o.type == 'LIGHT' and o.data.type == 'SUN':
            e = math.radians(19.0)
            o.data.energy = 5.2
            o.data.color = (1.0, 0.80, 0.58)
            o.data.angle = math.radians(0.6)
            o.rotation_euler = Vector((math.cos(e) * 0.45, math.cos(e) * 0.89, -math.sin(e))).normalized().to_track_quat('-Z', 'Y').to_euler()
    try:
        bg = SC.world.node_tree.nodes.get("Background")
        bg.inputs[0].default_value = (0.58, 0.66, 0.90, 1.0)
        bg.inputs[1].default_value = 0.14
    except Exception:
        pass
    try:
        gns = _dg_garaj_ns()
    except Exception:
        log("UYARI garaj kutuphanesi yuklenemedi:\n" + traceback.format_exc())
        gns = None
    GA = gns['AYAR'] if gns else dict(AYAR, pozlama=0.0, toon_pass_doygunluk=1.0)
    tg = _tg()
    W, H = 1920, 1080
    ay = tg['tg_ayar'](GA)
    g = tg['tg_ciz'](SC, lambda yy: _ciz(yy, W, H, 128), os.path.join(OUT_DIR, "gecis_doga_kucuk.exr"), 0.6, ay, log)
    poz = float(GA['pozlama']) + float(GA.get('toon_isik_poz', 0.0))
    doy = float(ay('toon_pass_doygunluk')) / max(1e-3, float(GA.get('toon_doygunluk', 1.0)))
    renk, isik, bilgi = tg['tg_renk_isik'](g, ay, poz, W, doy, float(GA.get('toon_ao_tavan', 0.0)), log)
    log("doga kucuk pass", bilgi)
    renk, isik = np.flipud(renk).copy(), np.flipud(isik).copy()
    if gns:
        esik = gns['_toon_esik_bul'](isik, np)
        cik = gns['toon_birlestir'](renk, isik, W, np, None, esik)
    else:
        h, w = isik.shape[0], isik.shape[1]
        ref = float(np.median(lum(isik[h // 3:2 * h // 3, w // 3:2 * w // 3, :3])))
        cik = np.concatenate([kademe(renk, isik, ref, np, 1), np.ones_like(renk[..., :1])], axis=2)
    # gok (saydam yerler): ustte serin mavi, ufukta acik
    al = np.clip(renk[..., 3:4], 0, 1)
    hh = cik.shape[0]
    t = np.linspace(0.0, 1.0, hh, dtype=np.float32)[:, None, None]
    gok = np.array((0.55, 0.70, 0.90), np.float32) * (1 - t) + np.array((0.86, 0.89, 0.92), np.float32) * t
    rgb = cik[..., :3] * al + gok * (1 - al)
    out = np.concatenate([np.clip(rgb, 0, 1), np.ones_like(rgb[..., :1])], axis=2)
    os.makedirs(DOGA_CIKTI, exist_ok=True)
    yaz_png(out, os.path.join(DOGA_CIKTI, "doga_a0_blender.png" if DOGA_A0 else "doga_kucuk.png"), np)
    log("doga kucuk:", os.path.join(DOGA_CIKTI, "doga_kucuk.png"))
    if DOGA_A0:
        a0_disa_aktar(cam, hedef)


def a0_disa_aktar(cam, hedef):
    """u328: A0 sahnesini Unity'ye: <Assets/KuryeTycoon>/YeniSehirTest/a0_kiyi.fbx (depoya girmez) + a0_sahne.json (kamera,
    gunes, gok, malzemeler). Kamera / hedef / gunes yonu bos nesne (empty) olarak FBX'te: eksen donusumu Unity'de kendiliginden."""
    try:
        kla = os.path.join(_kok, "YeniSehirTest") if _kok else os.path.join(DOGA_CIKTI, "YeniSehirTest")
        os.makedirs(kla, exist_ok=True)
        gunes = None
        for o in SC.objects:
            if o.type == 'LIGHT' and o.data.type == 'SUN':
                gunes = o
        yon = (gunes.matrix_world.to_3x3() @ Vector((0.0, 0.0, -1.0))).normalized()
        for ad, p in (("A0_kamera", cam.location), ("A0_hedef", hedef), ("A0_gunes_yon", cam.location + yon * 10.0)):
            e = bpy.data.objects.new(ad, None)
            e.location = p
            SC.collection.objects.link(e)
        for o in SC.objects:
            try:
                o.select_set(o.type in ('MESH', 'EMPTY'))
            except Exception:
                pass
        bpy.ops.export_scene.fbx(filepath=os.path.join(kla, "a0_kiyi.fbx"), use_selection=True, object_types={'MESH', 'EMPTY'},
                                 apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y',
                                 use_mesh_modifiers=True, mesh_smooth_type='OFF', add_leaf_bones=False, bake_anim=False)
        malz = {}
        for m in bpy.data.materials:
            if not m.name.startswith("Dg_"):
                continue
            k = DG_DESEN_KAYIT.get(m.name)
            g = dict(ad=m.name, renk=[], olcek=0.0, esik=0.5, kes=0.03, benek_olcek=0.0, benek_esik=0.7, benek_renk="", lineer=[])
            if k is None:
                try:
                    c = m.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value
                    g['lineer'] = [float(c[0]), float(c[1]), float(c[2])]
                except Exception:
                    continue
            else:
                g.update(renk=k['renk'], olcek=k['olcek'], esik=k['esik'], kes=k['kes'])
                if k['benek']:
                    g.update(benek_olcek=k['benek']['olcek'], benek_esik=k['benek']['esik'], benek_renk=k['benek']['renk'])
            malz[m.name] = g
        cd = cam.data
        veri = dict(lens=cd.lens, sensor=cd.sensor_width, gen=1920, yuk=1080, gunes_renk=list(gunes.data.color), gunes_guc=gunes.data.energy,
                    gok_renk=list(SC.world.node_tree.nodes.get("Background").inputs[0].default_value)[:3],
                    gok_guc=float(SC.world.node_tree.nodes.get("Background").inputs[1].default_value),
                    gok_ust=[0.55, 0.70, 0.90], gok_ufuk=[0.86, 0.89, 0.92], malzemeler=list(malz.values()))
        with open(os.path.join(kla, "a0_sahne.json"), "w", encoding="utf-8") as fh:
            json.dump(veri, fh, ensure_ascii=False, indent=1)
        log("A0 disa aktarildi:", kla)
    except Exception:
        log("UYARI A0 disa aktarim:\n" + traceback.format_exc())


def doga_ornegi(cam, np):
    import random
    rs = random.Random(11)
    _dg_nehir_kur()
    L = []
    M = {
        'cayir': duz_mat("Dg_cayir", '#78A94A', 0.85, gurultu=0.25),
        'cayir2': duz_mat("Dg_cayir2", '#8DB956', 0.85, gurultu=0.2),
        'cayir_koyu': duz_mat("Dg_cayir_koyu", '#5E9140', 0.85, gurultu=0.2),
        'cicek_s': duz_mat("Dg_cicek_s", '#F4D24A', 0.6),
        'cicek_b': duz_mat("Dg_cicek_b", '#F7F2E6', 0.6),
        'cicek_m': duz_mat("Dg_cicek_m", '#B98AD6', 0.6),
        'su': duz_mat("Dg_su", '#3F86B8', 0.12, kaplama=0.3),
        'su_derin': duz_mat("Dg_su_derin", '#336FA0', 0.12, kaplama=0.3),
        'su_kenar': duz_mat("Dg_su_kenar", '#6FB3D2', 0.2),
        'kum': duz_mat("Dg_kum", '#D9C48E', 0.9, gurultu=0.25),
        'bugday': duz_mat("Dg_bugday", '#E2BE52', 0.85, gurultu=0.2),
        'surulmus': duz_mat("Dg_surulmus", '#8E6440', 0.9, gurultu=0.3),
        'yesil_ekin': duz_mat("Dg_yesil_ekin", '#5E9A3C', 0.85, gurultu=0.2),
        'cizgi': duz_mat("Dg_cizgi", '#6E4A2E', 0.9),
        'patika': duz_mat("Dg_patika", '#C7A877', 0.9, gurultu=0.3),
        'govde': duz_mat("Dg_govde", '#6B4A30', 0.8),
        'yaprak': duz_mat("Dg_yaprak", '#4F8E3A', 0.75, gurultu=0.15),
        'yaprak2': duz_mat("Dg_yaprak2", '#6AA444', 0.75, gurultu=0.15),
        'kozalak': duz_mat("Dg_kozalak", '#2F6B48', 0.8, gurultu=0.1),
        'kozalak_acik': duz_mat("Dg_kozalak_acik", '#3F8256', 0.8, gurultu=0.1),
        'yaprak_koyu': duz_mat("Dg_yaprak_koyu", '#356B2C', 0.8, gurultu=0.1),
        'yaprak_acik': duz_mat("Dg_yaprak_acik", '#86BA4E', 0.75, gurultu=0.15),
        'hus': duz_mat("Dg_hus", '#E8E4DA', 0.7),
        'mese': duz_mat("Dg_mese", '#4A7F34', 0.8, gurultu=0.15),
        'kavak': duz_mat("Dg_kavak", '#8FB84A', 0.8, gurultu=0.12),
        'sogut': duz_mat("Dg_sogut", '#97BF5C', 0.8, gurultu=0.12),
        'sogut_koyu': duz_mat("Dg_sogut_koyu", '#6F9F44', 0.8),
        'govde_cam': duz_mat("Dg_govde_cam", '#8A5A3C', 0.85, gurultu=0.3),
        'cicek_pembe': duz_mat("Dg_cicek_pembe", '#E9A2BE', 0.75, gurultu=0.1),
        'cicek_pembe_acik': duz_mat("Dg_cicek_pembe_acik", '#F5C6D6', 0.75),
        'elma': duz_mat("Dg_elma", '#D2402E', 0.5),
        'govde_koyu': duz_mat("Dg_govde_koyu", '#3A3430', 0.8),
        'cali': duz_mat("Dg_cali", '#5B9840', 0.8),
        'kaya': duz_mat("Dg_kaya", '#9A9AA0', 0.8, gurultu=0.3),
        'kaya_acik': duz_mat("Dg_kaya_acik", '#B4AFA6', 0.8, gurultu=0.3),
        'kaya_koyu': duz_mat("Dg_kaya_koyu", '#5E5C62', 0.9),
        'yosun': duz_mat("Dg_yosun", '#6E9A3E', 0.9, gurultu=0.3),
        'islak_kum': duz_mat("Dg_islak_kum", '#B19A6C', 0.6, gurultu=0.2),
        'kopuk': duz_mat("Dg_kopuk", '#E6F2F5', 0.4),
        'siglik': duz_mat("Dg_siglik", '#5FA2BE', 0.2),
        'nilufer': duz_mat("Dg_nilufer", '#4E8E3E', 0.5),
        'saz': duz_mat("Dg_saz", '#A9BB5A', 0.8),
        'saz_koyu': duz_mat("Dg_saz_koyu", '#5E7F36', 0.8),
        'kofa': duz_mat("Dg_kofa", '#6E4A2A', 0.8),
        'cit': duz_mat("Dg_cit", '#B08C62', 0.8),
        'saman': duz_mat("Dg_saman", '#E8C766', 0.9),
    }
    if DOGA_KUCUK:
        global DG_GERCEK
        DG_GERCEK = True
        _dg_desenle(M)

    X0, X1, Y0, Y1 = -DOGA_GEN / 2, DOGA_GEN / 2, -DOGA_DER / 2, DOGA_DER / 2

    def kenar(x, y):
        return _dg_kenar(x, y)[0]

    # zemin
    _dg_izgara(X0 - 15, Y0 - 15, X1 + 15, Y1 + 15, 1.5, "Dg_zemin", M['cayir'], L)
    # ---- nehirler: kumsal (iki yan), islak kum, sigilik, kopuk, su (ana nehirde ortasi koyu)
    for k, r in enumerate(DG_NEHIRLER):
        W = r['w']
        kg = 6.0 if k == 0 else 3.6
        # u325g: dere ana nehrin suyuna girdigi yerde biter (seritleri ana nehrin ustune binip kopuk cizgisi / koyu yama
        # birakmasin); su seritleri biraz iceri uzanir, kiyi seritleri ana nehrin kumsalinda kesilir
        son = len(r['p'])
        kiyi_son = son
        if k == 1:
            for i, (px_, py_) in enumerate(r['p']):
                d_ana = _dg_ana_kenar(px_, py_)
                if kiyi_son == son and d_ana < 6.0:
                    kiyi_son = i
                if d_ana < -1.5:
                    son = i + 1
                    break
        for yan in (-1.0, 1.0):
            _dg_serit_yol(r, lambda i, yan=yan: yan * (W[i] * 0.5 + kg * 0.45 + 0.8 * math.sin(i / 4.0 + yan)),
                          lambda i: kg + 1.2 * math.sin(i / 6.0), _dg_yuk, "Dg_kumsal", M['kum'], L, ust=0.05, i1=kiyi_son)
            _dg_serit_yol(r, lambda i, yan=yan: yan * (W[i] * 0.5 + 0.35), lambda i: 0.6, _dg_yuk, "Dg_islak_kum", M['islak_kum'], L, ust=0.07, i1=kiyi_son)
        _dg_serit_yol(r, lambda i: 0.0, lambda i: W[i] + 1.0, lambda a_, b_: -0.24 - 0.01 * k, "Dg_su_kenar", M['su_kenar'], L, i1=son)
        _dg_serit_yol(r, lambda i: 0.0, lambda i: W[i] - 1.4, lambda a_, b_: -0.20 - 0.01 * k, "Dg_siglik", M['siglik'], L, i1=son)
        _dg_serit_yol(r, lambda i: 0.0, lambda i: W[i] - 2.6 - (3.0 if k == 0 else 0.0), lambda a_, b_: -0.18 - 0.01 * k, "Dg_su", M['su'], L, i1=son)
        if k == 0:
            _dg_serit_yol(r, lambda i: 1.5 * math.sin(i / 7.0), lambda i: W[i] * 0.45, lambda a_, b_: -0.17, "Dg_su_derin", M['su_derin'], L)
        for yan in (-1.0, 1.0):
            _dg_serit_yol(r, lambda i, yan=yan: yan * (W[i] * 0.5 - 0.3), lambda i: 0.16, lambda a_, b_: -0.15, "Dg_kopuk", M['kopuk'], L, i1=kiyi_son)
        # akinti pariltilari: eksene paralel kisa seritler
        for t in range(40 if k == 0 else 14):
            i0 = rs.randint(2, max(3, kiyi_son - 12))
            of = rs.uniform(-0.35, 0.35) * W[i0]
            _dg_serit_yol(r, lambda i, of=of: of, lambda i: 0.18, lambda a_, b_: -0.14, "Dg_parilti", M['su_kenar'], L, i0=i0, i1=i0 + rs.randint(2, 5))
    # kumsal cepleri ve cakil
    for k in range(16):
        x, y, yan, n_ = _dg_kiyi_noktasi(rs, 3.0, 5.0)
        _dg_leke(x, y, rs.uniform(3.5, 7.0), rs.uniform(2.0, 3.0), M['kum'], "Dg_kum_cep", L, rs, ust=0.06)
        for t in range(rs.randint(5, 10)):
            px_, py_ = x + rs.uniform(-3, 3), y + rs.uniform(-1.4, 1.4)
            rr = rs.uniform(0.08, 0.2)
            kubbe(px_, py_, _dg_yuk(px_, py_) + 0.06, rr * 1.3, rr, rr * 0.6, M['kaya'], "Dg_cakil", L)
    # cim lekeleri ve kir cicekleri (tarlalarin disinda)
    for k in range(110):
        cx_, cy_ = X0 + rs.random() * DOGA_GEN, Y0 + rs.random() * DOGA_DER
        if kenar(cx_, cy_) < 6.0 or cy_ > 18.0:
            continue
        r = 2.5 + rs.random() * 5.0
        _dg_leke(cx_, cy_, r, r * 0.7, M['cayir2' if rs.random() < 0.6 else 'cayir_koyu'], "Dg_leke", L, rs)
    for k in range(600):
        x, y = X0 + rs.random() * DOGA_GEN, Y0 + rs.random() * DOGA_DER
        if kenar(x, y) < 4.0 or y > 18.0:
            continue
        kubbe(x, y, _dg_yuk(x, y) + 0.12, 0.06, 0.06, 0.04, M[rs.choice(('cicek_s', 'cicek_b', 'cicek_m'))], "Dg_cicek", L)
    # ---- tarlalar (kuzey: y > 20), derenin cevresi bos
    parseller = []
    x = X0 + 2.0
    while x < X1 - 6:
        w = 14.0 + rs.random() * 10.0
        y = 22.0
        while y < Y1 + 8:
            h = 12.0 + rs.random() * 9.0
            parseller.append((x, y, min(x + w, X1 + 10), y + h))
            y += h + 1.8
        x += w + 1.8
    for (a, b, c, d) in parseller:
        if min(kenar(xx, yy) for xx in (a, (a + c) / 2, c) for yy in (b, (b + d) / 2, d)) < 5.0:
            continue
        tur = rs.choice(('bugday', 'surulmus', 'yesil_ekin', 'bugday', 'cayir2'))
        _dg_izgara(a, b, c, d, 1.5, "Dg_tarla", M[tur], L, ust=0.05)
        if tur in ('surulmus', 'yesil_ekin', 'bugday'):
            yy = b + 1.0
            while yy < d - 0.6:
                _dg_izgara(a + 0.4, yy, c - 0.4, yy + 0.25, 1.5, "Dg_iz", M['cizgi'] if tur == 'surulmus' else M['saman' if tur == 'bugday' else 'cayir2'], L, ust=0.08)
                yy += 1.2
        if tur == 'bugday' and rs.random() < 0.7:
            for t in range(rs.randint(2, 5)):
                hx_, hy_ = a + 2 + rs.random() * (c - a - 4), b + 2 + rs.random() * (d - b - 4)
                z = _dg_yuk(hx_, hy_)
                silindir_z(hx_, hy_, z, z + 0.9, 0.7, M['saman'], "Dg_saman", L, segs=18)
        if rs.random() < 0.5:   # sinirda cali citi
            xx = a
            while xx < c:
                if kenar(xx, b - 0.9) > 4.0:
                    r = 0.45 + rs.random() * 0.3
                    kubbe(xx, b - 0.9, _dg_yuk(xx, b - 0.9) + r * 0.5, r * 1.2, r, r, M['cali'], "Dg_cali_cit", L)
                xx += 0.8 + rs.random() * 0.5
    # tarlalarin guney sinirinda ahsap cit
    for xx in range(int(X0), int(X1), 2):
        if kenar(xx, 20.2) < 3.0:
            continue
        z = _dg_yuk(xx, 20.2)
        silindir_z(xx, 20.2, z, z + 0.9, 0.06, M['cit'], "Dg_cit_dikme", L, segs=6, pah=0.0)
    for kz in (0.45, 0.8):
        parca = []
        for xx in [X0 + 0.5 * i for i in range(int(DOGA_GEN * 2) + 1)]:
            if kenar(xx, 20.2) < 3.0:
                if len(parca) > 1:
                    boru_yol(parca, 0.035, M['cit'], "Dg_cit_tel", L, segs=5)
                parca = []
                continue
            parca.append((xx, 20.2, _dg_yuk(xx, 20.2) + kz))
        if len(parca) > 1:
            boru_yol(parca, 0.035, M['cit'], "Dg_cit_tel", L, segs=5)
    # patika: ana nehrin kuzey kiyisina paralel
    ana = DG_NEHIRLER[0]
    _dg_serit_yol(ana, lambda i: ana['w'][i] * 0.5 + 12.0, lambda i: 1.8, _dg_yuk, "Dg_patika", M['patika'], L, ust=0.06)
    # ---- agaclar: guneyde orman (y < -46), kiyilarda sogut / kavak, tarla kenarinda kavak sirasi, meyve bahcesi
    for k in range(200):
        x = X0 - 6 + rs.random() * (DOGA_GEN + 12)
        y = Y0 - 10 + rs.random() * 34.0 * rs.random() ** 0.5
        if kenar(x, y) < 10.0:
            continue
        tur = rs.choices(('kozalak', 'mese', 'yaprak', 'hus', 'kavak', 'fistik'), (30, 20, 20, 10, 10, 10))[0]
        _dg_agac_kur(x, y, tur, M, L, rs)
    for k in range(40):
        x, y, yan, n_ = _dg_kiyi_noktasi(rs, 6.0, 12.0)
        if y > 18.0 and n_ == 0:
            continue
        _dg_agac_kur(x, y, rs.choices(('sogut', 'kavak', 'yaprak', 'hus'), (40, 20, 25, 15))[0], M, L, rs)
    for i in range(14):
        xx = X0 + 30.0 + i * 4.6
        if kenar(xx, 18.6) > 5.0:
            _dg_agac_kur(xx, 18.6, 'kavak', M, L, rs)
    for i in range(10):
        xx, yy = X1 - 46.0 + (i % 5) * 5.5, 12.0 - (i // 5) * 5.0
        if kenar(xx, yy) > 5.0:
            _dg_agac_kur(xx, yy, 'cicekli' if i % 3 == 0 else 'meyve', M, L, rs)
    # cayirda tek tuk agac
    for k in range(10):
        x, y = X0 + rs.random() * DOGA_GEN, -10.0 + rs.random() * 26.0
        if kenar(x, y) > 10.0:
            _dg_agac_kur(x, y, rs.choice(('mese', 'yaprak', 'hus')), M, L, rs)
    # ---- su kenari ayrintilari: nilufer (derede ve ana nehrin kiyisinda), sudan cikan taslar
    for k in range(26):
        x, y, yan, n_ = _dg_kiyi_noktasi(rs, -2.2, -0.9)
        for t in range(rs.randint(3, 6)):
            px_, py_ = x + rs.uniform(-1.2, 1.2), y + rs.uniform(-0.5, 0.5)
            rr = rs.uniform(0.22, 0.34)
            bm = bmesh.new()
            kes = rs.uniform(0, 6.283)
            mv = bm.verts.new((px_, py_, -0.12))
            hal = [bm.verts.new((px_ + rr * math.cos(kes + 5.6 * i / 14), py_ + rr * math.sin(kes + 5.6 * i / 14), -0.12)) for i in range(15)]
            for i in range(14):
                bm.faces.new((mv, hal[i], hal[i + 1]))
            _nesne(bm, "Dg_nilufer", M['nilufer'], L)
            if rs.random() < 0.25:
                kubbe(px_, py_, -0.10, 0.07, 0.07, 0.06, M['cicek_pembe_acik'], "Dg_nilufer_cicek", L)
    for k in range(10):
        r = DG_NEHIRLER[rs.choice((0, 0, 1))]
        i = rs.randint(3, len(r['p']) - 4)
        of = rs.uniform(-0.3, 0.3) * r['w'][i]
        _dg_kaya(r['p'][i][0] + r['n'][i][0] * of, r['p'][i][1] + r['n'][i][1] * of, -0.5, rs.uniform(0.35, 0.7), M, L, rs, yosun=False)
    # kiyida kaya kumeleri, calilar, saz kumeleri
    for k in range(70):
        x, y, yan, n_ = _dg_kiyi_noktasi(rs, 0.4, 3.0)
        z = _dg_yuk(x, y)
        u_ = rs.random()
        if u_ < 0.3:
            _dg_kaya(x, y, z, rs.uniform(0.5, 0.9), M, L, rs)
            for t in range(rs.randint(2, 4)):
                a = rs.uniform(0, 6.283)
                d = rs.uniform(0.6, 1.2)
                _dg_kaya(x + d * math.cos(a), y + d * math.sin(a), _dg_yuk(x + d * math.cos(a), y + d * math.sin(a)), rs.uniform(0.18, 0.38), M, L, rs)
        elif u_ < 0.55:
            _dg_cali(x, y, z, rs.uniform(0.5, 0.9), M, L, rs)
        else:
            _dg_saz(x, y, z, rs.uniform(0.8, 1.1), M, L, rs)
    for k in range(40):
        x, y = X0 + rs.random() * DOGA_GEN, Y0 + rs.random() * DOGA_DER
        if kenar(x, y) < 6.0 or y > 18.0:
            continue
        if rs.random() < 0.4:
            _dg_kaya(x, y, _dg_yuk(x, y), rs.uniform(0.3, 0.7), M, L, rs)
        else:
            _dg_cali(x, y, _dg_yuk(x, y), rs.uniform(0.45, 0.8), M, L, rs)
    # ---- u325h: haritanin kenari: dis arazi (parcanin cevresinde 3 m'lik izgara, cekirdegin disi) ve tepeleri kaplayan
    # uzak orman (az ayrintili agaclar: koni / topak; yakinda gorunmez), tepelerde acik cayir yamalari ve kaya cikintilari
    DX, DY = 260.0, 210.0
    _dg_izgara(-DX, -DY, DX, DY, 3.0, "Dg_dis_zemin", M['cayir'], L,
               maske=lambda x, y: abs(x) > DOGA_GEN * 0.5 + 12.0 or abs(y) > DOGA_DER * 0.5 + 12.0)
    for k in range(6500):
        x, y = rs.uniform(-DX, DX), rs.uniform(-DY, DY)
        dis = max(abs(x) - DOGA_GEN * 0.5 - 8.0, abs(y) - DOGA_DER * 0.5 - 8.0)
        if dis < 0.0 or kenar(x, y) < 8.0:
            continue
        # tepeye cikildikca daha sik orman; arada bosluklar (acik yamaclar)
        if rs.random() > 0.30 + 0.65 * min(1.0, dis / 50.0) or math.sin(x / 23.0) * math.sin(y / 19.0) > 0.6:
            continue
        z = _dg_yuk(x, y)
        boy = rs.uniform(8.0, 13.0)
        if DOGA_A0:
            continue
        if DG_GERCEK:
            # u325m: kucuk ornekte uzak tepeler de gercekci agaclarla (hafif); kameranin arkasi (kuzey) atlanir
            if y > 10.0:
                continue
            _dg_gercek_agac(x, y, boy, 'kozalak' if rs.random() < 0.5 else rs.choice(('yaprak', 'mese', 'hus')), M, L, rs, hafif=True)
            continue
        if rs.random() < 0.5:
            silindir_z(x, y, z - 0.5, z + boy, boy * 0.24, M['kozalak' if rs.random() < 0.7 else 'kozalak_acik'], "Dg_uzak_cam", L,
                       segs=8, r_ust=0.3, pah=0.0)
        else:
            rr = boy * 0.32
            kubbe(x, y, z + boy * 0.62, rr, rr, rr * 1.1, M[rs.choice(('yaprak', 'mese', 'yaprak2', 'yaprak_koyu'))], "Dg_uzak_agac", L)
    for k in range(40):
        x, y = rs.uniform(-DX, DX), rs.uniform(-DY, DY)
        if max(abs(x) - DOGA_GEN * 0.5, abs(y) - DOGA_DER * 0.5) < 30.0:
            continue
        _dg_kaya(x, y, _dg_yuk(x, y), rs.uniform(1.5, 3.5), M, L, rs)
    if DOGA_KUCUK:
        doga_kucuk_cek(cam, np, M, L, rs)
        return
    # kamera: kuzeybatidan egik (oyunun kamerasi gibi), ortografik
    cam.data.clip_end = 500.0
    cam.data.ortho_scale = 150.0
    cam.location = (0.0, -64.0, 58.0)
    cam.rotation_euler = (math.radians(46.0), 0.0, 0.0)
    eski = dict(AYAR)
    AYAR['toon_ao_mesafe'] = 0.8
    AYAR['ust_ornek'] = 1
    AYAR['ornek'] = 64
    os.makedirs(DOGA_CIKTI, exist_ok=True)
    tg = _tg()
    W, H = 1920, 1080
    renk, isik = toon_cizim(tg, "doga", W, H, np)
    h, w = isik.shape[0], isik.shape[1]
    ref = float(np.median(lum(isik[h // 3:2 * h // 3, w // 3:2 * w // 3, :3])))
    rgb = kademe(renk, isik, ref, np, 1)
    out = np.concatenate([np.clip(rgb, 0, 1), np.ones_like(rgb[..., :1])], axis=2)
    yaz_png(out, os.path.join(DOGA_CIKTI, "doga.png"), np)
    # yakin cekim: orman kenari ve nehir kiyisi (agaclarin ayrintisi)
    cam.data.ortho_scale = 44.0
    cam.location = (-40.0, -108.0, 58.0)
    renk, isik = toon_cizim(tg, "doga_yakin", W, H, np)
    rgb = kademe(renk, isik, ref, np, 1)
    out = np.concatenate([np.clip(rgb, 0, 1), np.ones_like(rgb[..., :1])], axis=2)
    yaz_png(out, os.path.join(DOGA_CIKTI, "doga_yakin.png"), np)
    # yakin cekim 2: nehir kiyisi (kaya, saz, nilufer, kopuk)
    cam.data.ortho_scale = 40.0
    cam.location = (-12.0, -48.0, 58.0)
    renk, isik = toon_cizim(tg, "doga_kiyi", W, H, np)
    rgb = kademe(renk, isik, ref, np, 1)
    out = np.concatenate([np.clip(rgb, 0, 1), np.ones_like(rgb[..., :1])], axis=2)
    yaz_png(out, os.path.join(DOGA_CIKTI, "doga_kiyi.png"), np)
    # genis gorunum: butun parca ve cevresindeki tepeler; kenarlar sise (acik lavanta-mavi) yumusakca karisir. Oyunda bu,
    # kameranin uzakligina gore sis olacak; burada resmin merkezinden uzakliga gore (elips) ve ustte (uzak kuzey) daha guclu.
    cam.data.ortho_scale = 380.0
    cam.data.clip_end = 1200.0
    cam.location = (0.0, -60.0 - 150.0, 58.0 + 145.0)
    renk, isik = toon_cizim(tg, "doga_genis", W, H, np)
    rgb = kademe(renk, isik, ref, np, 1)
    hh, ww = rgb.shape[0], rgb.shape[1]
    yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
    ex, ey = (xx / ww - 0.5) / 0.5, (yy / hh - 0.55) / 0.5
    r_ = np.sqrt(ex * ex * 0.85 + ey * ey)
    sis = np.clip((r_ - 0.62) / 0.5, 0, 1)
    sis = np.maximum(sis, np.clip((0.28 - yy / hh) / 0.28, 0, 1) * 0.9)
    sis = (sis * sis * (3 - 2 * sis))[..., None] * 0.85
    sis_renk = np.array((0.80, 0.84, 0.90), dtype=np.float32)
    rgb = rgb * (1 - sis) + sis_renk * sis
    out = np.concatenate([np.clip(rgb, 0, 1), np.ones_like(rgb[..., :1])], axis=2)
    yaz_png(out, os.path.join(DOGA_CIKTI, "doga_genis.png"), np)
    AYAR.update(eski)
    log("doga ornegi:", os.path.join(DOGA_CIKTI, "doga.png"))

ESYA_TANIM = (
    # ad, W, H, kurucu, golge (dx, dy, bulaniklik)
    ("not_kagidi", 560, 360, lambda K, L: esya_not(K, L), (6, 9, 2)),
    ("etiket_kraft", 480, 150, lambda K, L: esya_etiket(K, L, '#C9A26B', "kraft"), (4, 6, 1)),
    ("etiket_sari", 480, 150, lambda K, L: esya_etiket(K, L, '#E9A93A', "sari"), (4, 6, 1)),
    ("etiket_kirmizi", 480, 150, lambda K, L: esya_etiket(K, L, '#C0463B', "kirmizi"), (4, 6, 1)),
    ("yildiz_jeton", 128, 128, lambda K, L: esya_jeton(K, L), (3, 4, 1)),
    ("dymo_kirmizi", 520, 110, lambda K, L: esya_dymo(K, L, '#C42A2E', "kirmizi"), (3, 5, 1)),
    ("dymo_siyah", 520, 110, lambda K, L: esya_dymo(K, L, '#26232E', "siyah"), (3, 5, 1)),
    ("tahta_levha", 560, 150, lambda K, L: esya_levha(K, L), (5, 7, 2)),
    ("etiketlik", 560, 120, lambda K, L: esya_etiketlik(K, L), (3, 5, 1)),
    ("anahtarlik", 300, 120, lambda K, L: esya_anahtarlik(K, L), (3, 5, 1)),
    ("plastik_levha", 560, 150, lambda K, L: esya_plastik(K, L), (4, 6, 1)),
    ("bez_afis", 1280, 230, lambda K, L: esya_bez_afis(K, L), (5, 8, 2)),
    # u297: rozet panosunun masasi
    ("termal_fis", 460, 1000, lambda K, L: esya_fis(K, L), (6, 9, 2)),
    ("para_tabagi", 520, 150, lambda K, L: esya_para_tabagi(K, L), (4, 6, 1)),
    ("silgi_mavi", 600, 150, lambda K, L: esya_silgi(K, L, '#2F5DA8', "mavi"), (4, 6, 1)),
    ("silgi_kirmizi", 600, 150, lambda K, L: esya_silgi(K, L, '#B8352E', "kirmizi"), (4, 6, 1)),
    ("anahtar_etiket", 660, 170, lambda K, L: esya_anahtar_etiket(K, L), (4, 6, 1)),
    ("atasli_kart", 320, 130, lambda K, L: esya_atasli_kart(K, L), (3, 5, 1)),
    ("not_blogu", 680, 210, lambda K, L: esya_not_blogu(K, L), (5, 7, 2)),
    # u305: rozet panosunda Geri ve ana eylem
    ("bardak_alti", 220, 220, lambda K, L: esya_bardak_alti(K, L), (4, 6, 1)),
    ("zarf", 640, 250, lambda K, L: esya_zarf(K, L, 0.0), (5, 7, 2)),
    ("zarf_acik", 640, 250, lambda K, L: esya_zarf(K, L, 28.0), (5, 7, 2)),
    # u307: rozet kartlari
    ("rozet_kart", 520, 760, lambda K, L: esya_rozet_kart(K, L), (6, 9, 2)),
    ("rozet_etiket", 460, 300, lambda K, L: esya_rozet_etiket(K, L), (5, 7, 2)),
    ("pirinc_plaka", 360, 110, lambda K, L: esya_pirinc_plaka(K, L), (3, 5, 1)),
    ("rozet_kapat", 300, 110, lambda K, L: esya_rozet_kapat(K, L), (3, 5, 1)),
    # u322: rozet panosunun basligi, ana eylem ve sifirlama
    ("isimlik", 760, 200, lambda K, L: esya_isimlik(K, L), (5, 8, 2)),
    ("kurye_canta", 560, 300, lambda K, L: esya_kurye_canta(K, L, 0.0), (6, 9, 2)),
    ("kurye_canta_acik", 560, 300, lambda K, L: esya_kurye_canta(K, L, 10.0), (6, 9, 2)),
    ("pense", 600, 210, lambda K, L: esya_pense(K, L), (5, 8, 2)),
    # u323: "Puanlari geri al" rozet kutusunun anahtari
    ("kutu_anahtar", 640, 190, lambda K, L: esya_kutu_anahtar(K, L), (5, 8, 2)),
)


# ------------------------------------------------------------------ u366: odul duvarinin toon arayuzu (Erman: yakin kartin
# aciklamasi, uzerine gelince cikan kutu, Geri / baslik / aciklama sahnenin pirinc / ceviz diliyle; odul plaketleri gibi).
# Resources/UI/ArayuzToon/odul_*.png; OdulDuvariToon.uss (.od-esyali) kullanir. Resimler yoksa arayuz USS'ten cizilir.
#   odul_tabela.png     760 x 200, 9 dilimli (sol / sag 80, ust / alt 66): duvara vidalanmis ceviz levha, ustunde cift oyma
#                       cizgili firca izli pirinc plaka, plakanin dort kosesinde yarikli vida (sayfanin basligi; yazi koyu kahve).
#   odul_sergi.png      480 x 300, 9 dilimli (40 / 40 / 40 / 40): muze sergi etiketi: pahli pirinc cerceve, kosesinde dort
#                       percin, icinde gomulu fildisi kart ve ince baski cizgisi (aciklama karti, uzerine gelince cikan kutu).
#   odul_panel.png      520 x 760, 9 dilimli (80 / 80 / 80 / 80): yakin cekimin bilgi plakasi: ceviz kaide (odul plaketinin
#                       cevizi), pirinc pervazli gomulu fildisi kart, dort kosede yarikli pirinc vida.
#   odul_anahtarlik.png 300 x 120, 9 dilimli (sol 100, ust 36, sag 30, alt 36): pirinc anahtar etiketi (kayitlardaki mavi
#                       anahtarligin pirinci), oyma cerceveli yazi alani, kusgozlu delik, celik halka ve halkanin asili oldugu
#                       civi (Geri; donme noktasi civi: 38, 46).
def _od_vida(K, L, px, py, R, z, aci, vida, yiv, u):
    """Yarikli pirinc vida: kubbe bas + egik yiv (piksel merkezi, R yaricap)."""
    vx, vy = K.p(px, py)
    kubbe(vx, vy, z, R * u, R * u, 0.43 * R * u, vida, "Fo_vida", L)
    prizma(dondur_dikdortgen(K, px, py, 1.6 * R, 0.27 * R, aci), z + 0.29 * R * u, z + 0.44 * R * u, "Fo_yiv", yiv, L)


def esya_odul_tabela(K, L):
    """u366: odul duvarinin basligi: duvara vidalanmis cilali ceviz levha (ust kenarda ince isik cizgisi), ustunde genis pahli
    firca izli pirinc plaka, kenara paralel cift oyma cizgi, plakanin dort kosesinde yarikli vida. Ortasi bos (yazi arayuzde,
    koyu kahve kazima). 9 dilim: yanlar 80, ust / alt 66; yazi alani sol / sag 76, ust / alt 54 (kaynak piksel)."""
    u = K.m
    ceviz = duz_mat("Fo_ceviz", '#5C3520', 0.42, kaplama=0.25, gurultu=0.3)
    isik = duz_mat("Fo_ceviz_isik", '#8A5A36', 0.35, kaplama=0.35)
    taban = duz_mat("Fo_pirinc_taban", '#9C6F22', 0.4, kaplama=0.3)
    yuz = _fr_pirinc("Fo_pirinc", '#E6BA5C')
    oyma = duz_mat("Fo_oyma", '#8A5E1C', 0.5)
    vida = duz_mat("Fo_vida", '#F4D27C', 0.3, kaplama=0.5)
    yiv = duz_mat("Fo_yiv", '#4A3618', 0.6)
    x0, y0, x1, y1 = 14.0, 14.0, K.W - 14.0, K.H - 16.0
    _fr_levha(K, L, x0, y0, x1, y1, 14.0, 0.0, 9.0 * u, ceviz, "Fo_tabela_ceviz", pah=2.5 * u)
    _fr_levha(K, L, x0 + 14, y0 + 5, x1 - 14, y0 + 8, 1.5, 0.0, 9.3 * u, isik, "Fo_tabela_isik")
    px0, py0, px1, py1 = x0 + 18.0, y0 + 16.0, x1 - 18.0, y1 - 16.0
    zp = 14.0 * u
    _fr_levha(K, L, px0, py0, px1, py1, 7.0, 0.0, 11.0 * u, taban, "Fo_tabela_taban", pah=1.0 * u)
    _fr_levha(K, L, px0 + 3, py0 + 3, px1 - 3, py1 - 3, 5.0, 0.0, zp, yuz, "Fo_tabela_pirinc", pah=2.6 * u)
    for d in (9.0, 13.0):
        _fr_cerceve(K, L, (px0 + d, py0 + d, px1 - d, py1 - d), (px0 + d + 1.4, py0 + d + 1.4, px1 - d - 1.4, py1 - d - 1.4),
                    4.0, 2.6, zp, zp + 0.15 * u, oyma, "Fo_tabela_oyma")
    for (vx_, vy_), aci in zip(((px0 + 24, py0 + 24), (px1 - 24, py0 + 24), (px0 + 24, py1 - 24), (px1 - 24, py1 - 24)),
                               (25.0, -35.0, -60.0, 15.0)):
        _od_vida(K, L, vx_, vy_, 7.0, zp, aci, vida, yiv, u)


def esya_odul_sergi(K, L):
    """u366: muze sergi etiketi: pahli firca izli pirinc cerceve (eni 15 px), kosesinde dort kubbe percin, icinde cercevenin
    altina gomulu fildisi kart ve karta basili ince kahve cizgi. Ortasi bos (yazi koyu murekkep). 9 dilim: 40 / 40 / 40 / 40;
    yazi alani her kenardan 46 (kaynak piksel)."""
    u = K.m
    taban = duz_mat("Fo_sergi_taban", '#9C6F22', 0.4, kaplama=0.3)
    cerceve = _fr_pirinc("Fo_sergi_pirinc", '#E2B65C')
    kart = kagit_mat("Fo_sergi_kart", '#F1E7CF')
    baski = duz_mat("Fo_sergi_baski", '#8A6436', 0.7)
    percin = duz_mat("Fo_sergi_percin", '#F4D27C', 0.3, kaplama=0.5)
    x0, y0, x1, y1 = 10.0, 10.0, K.W - 10.0, K.H - 12.0
    b = 15.0
    _fr_levha(K, L, x0, y0, x1, y1, 7.0, 0.0, 2.0 * u, taban, "Fo_sergi_taban", pah=0.6 * u)
    _fr_levha(K, L, x0 + b - 3, y0 + b - 3, x1 - b + 3, y1 - b + 3, 3.0, 0.0, 2.6 * u, kart, "Fo_sergi_kart")
    _fr_cerceve(K, L, (x0, y0, x1, y1), (x0 + b, y0 + b, x1 - b, y1 - b), 7.0, 2.0, 0.0, 5.0 * u, cerceve, "Fo_sergi_cerceve",
                pah=1.8 * u)
    zc = 2.6 * u
    _fr_cerceve(K, L, (x0 + b + 7, y0 + b + 7, x1 - b - 7, y1 - b - 7), (x0 + b + 8.4, y0 + b + 8.4, x1 - b - 8.4, y1 - b - 8.4),
                2.5, 1.5, zc, zc + 0.12 * u, baski, "Fo_sergi_baski")
    for cx, cy in ((x0 + 7.5, y0 + 7.5), (x1 - 7.5, y0 + 7.5), (x0 + 7.5, y1 - 7.5), (x1 - 7.5, y1 - 7.5)):
        wx, wy = K.p(cx, cy)
        kubbe(wx, wy, 5.0 * u, 4.2 * u, 4.2 * u, 1.8 * u, percin, "Fo_sergi_percin", L)


def esya_odul_panel(K, L):
    """u366: yakin cekimin bilgi plakasi (odulun yaninda duran sergi plakasi): cilali ceviz kaide (genis pahli, ust kenarda
    isik cizgisi; odul plaketinin cevizi), icine gomulu fildisi kart, kartin cevresinde yuvarlak kesitli pirinc pervaz ve
    dibinde koyu golge cizgisi, kartta ince baski cizgisi, dort kosede yarikli pirinc vida. 9 dilim: 80 / 80 / 80 / 80;
    yazi alani her kenardan 88 (kaynak piksel)."""
    u = K.m
    ceviz = duz_mat("Fo_panel_ceviz", '#5C3520', 0.42, kaplama=0.25, gurultu=0.3)
    isik = duz_mat("Fo_panel_isik", '#8A5A36', 0.35, kaplama=0.35)
    pervaz = _fr_pirinc("Fo_panel_pervaz", '#E2B65C')
    pervaz_k = duz_mat("Fo_panel_pervaz_koyu", '#9C6F22', 0.4, kaplama=0.3)
    kart = kagit_mat("Fo_panel_kart", '#F1E7CF')
    baski = duz_mat("Fo_panel_baski", '#B08A4A', 0.7)
    vida = duz_mat("Fo_panel_vida", '#F4D27C', 0.3, kaplama=0.5)
    yiv = duz_mat("Fo_panel_yiv", '#4A3618', 0.6)
    x0, y0, x1, y1 = 14.0, 14.0, K.W - 14.0, K.H - 18.0
    zc = 10.0 * u
    _fr_levha(K, L, x0, y0, x1, y1, 24.0, 0.0, zc, ceviz, "Fo_panel_ceviz", pah=3.0 * u, n=10)
    _fr_levha(K, L, x0 + 22, y0 + 6, x1 - 22, y0 + 9, 1.5, 0.0, zc + 0.3 * u, isik, "Fo_panel_isik")
    kx0, ky0, kx1, ky1 = x0 + 50.0, y0 + 50.0, x1 - 50.0, y1 - 50.0
    _fr_levha(K, L, kx0 - 4, ky0 - 4, kx1 + 4, ky1 + 4, 6.0, 0.0, zc + 0.8 * u, kart, "Fo_panel_kart")
    p = 9.0
    _fr_cerceve(K, L, (kx0 - p, ky0 - p, kx1 + p, ky1 + p), (kx0, ky0, kx1, ky1), 8.0, 3.0, zc - 0.5 * u, zc + 3.2 * u, pervaz,
                "Fo_panel_pervaz", pah=2.4 * u)
    g = p + 1.8
    _fr_cerceve(K, L, (kx0 - g, ky0 - g, kx1 + g, ky1 + g), (kx0 - p, ky0 - p, kx1 + p, ky1 + p), 9.0, 8.0, zc, zc + 0.15 * u,
                pervaz_k, "Fo_panel_pervaz_golge")
    _fr_cerceve(K, L, (kx0 + 10, ky0 + 10, kx1 - 10, ky1 - 10), (kx0 + 11.4, ky0 + 11.4, kx1 - 11.4, ky1 - 11.4), 3.0, 2.0,
                zc + 0.8 * u, zc + 0.92 * u, baski, "Fo_panel_baski")
    for (cx, cy), aci in zip(((x0 + 25, y0 + 25), (x1 - 25, y0 + 25), (x0 + 25, y1 - 25), (x1 - 25, y1 - 25)),
                             (30.0, -40.0, -15.0, 55.0)):
        _od_vida(K, L, cx, cy, 8.0, zc, aci, vida, yiv, u)


def esya_odul_anahtarlik(K, L):
    """u366: Geri: pirinc anahtar etiketi (kayitlarin mavi anahtarligiyla ayni bicim: esya_anahtarlik). Govde firca izli
    pirinc, sag uclari pahli, sol ucu yuvarlak; sagda oyma cerceveli yazi alani (92-278 x 24-96); kusgozlu delik (59, 60);
    celik halka delikten gecer (merkez 38, 60) ve tepesinden duvardaki kucuk civiye (38, 46) asilidir."""
    u = K.m
    pir = _fr_pirinc("Fo_etiket_pirinc", '#E2B65C')
    kusgoz = duz_mat("Fo_etiket_kusgoz", '#B8862E', 0.35, kaplama=0.4)
    oyma = duz_mat("Fo_etiket_oyma", '#8A5E1C', 0.5)
    govde = [(72.0, 14.0), (276.0, 14.0), (288.0, 26.0), (288.0, 94.0), (276.0, 106.0), (72.0, 106.0)]
    prizma(_ccw([K.p(x, y) for x, y in govde]), 0.0, mm(1.6), "Fo_etiket", pir, L, pah=mm(0.5), pah_seg=3)
    cx, cy = K.p(72.0, 60.0)
    silindir_z(cx, cy, 0.0, mm(1.58), 46.0 * K.m, pir, "Fo_etiket_uc", L, segs=48, pah=mm(0.5))
    _fr_cerceve(K, L, (92.0, 24.0, 278.0, 96.0), (93.4, 25.4, 276.6, 94.6), 6.0, 4.6, mm(1.6), mm(1.6) + 0.15 * u, oyma,
                "Fo_etiket_oyma")
    _halka_mesh(K, 59.0, 60.0, 10.0, 15.5, mm(1.62), kusgoz, "Fo_etiket_kusgoz", L, n=48)
    delik = duz_mat("Fo_etiket_delik", '#1E1A24', 0.9)
    wx, wy = K.p(59.0, 60.0)
    silindir_z(wx, wy, mm(1.6), mm(1.65), 10.0 * K.m, delik, "Fo_etiket_delik", L, pah=0.0)
    celik = duz_mat("Fo_etiket_halka", '#AEB3BC', 0.25, metalik=0.9)
    yol = []
    for i in range(65):
        a = -math.pi + 2 * math.pi * i / 64.0
        x, y = K.p(38.0 + 21.0 * math.cos(a), 60.0 + 21.0 * math.sin(a))
        z = mm(1.7) - mm(2.8) * math.sin(a) if a >= 0.0 else mm(1.7) + mm(1.0) * math.sin(-a)
        yol.append((x, y, z))
    boru_yol(yol, 2.6 * K.m, celik, "Fo_etiket_halka", L, segs=10)
    # civi: halkanin tepesinin hemen altinda, halkanin ustunde (koyu celik bas, ustte parlak nokta)
    civi = duz_mat("Fo_etiket_civi", '#5E626C', 0.35, kaplama=0.3)
    civi_p = duz_mat("Fo_etiket_civi_isik", '#C8CCD4', 0.25, kaplama=0.5)
    wx, wy = K.p(38.0, 46.0)
    kubbe(wx, wy, mm(3.0), 5.5 * u, 5.5 * u, 2.4 * u, civi, "Fo_etiket_civi", L)
    wx, wy = K.p(36.4, 44.4)
    kubbe(wx, wy, mm(3.0) + 1.8 * u, 1.6 * u, 1.6 * u, 0.6 * u, civi_p, "Fo_etiket_civi_isik", L)


ESYA_TANIM = ESYA_TANIM + (
    ("odul_tabela", 760, 200, lambda K, L: esya_odul_tabela(K, L), (5, 8, 2)),
    ("odul_sergi", 480, 300, lambda K, L: esya_odul_sergi(K, L), (4, 6, 1)),
    ("odul_panel", 520, 760, lambda K, L: esya_odul_panel(K, L), (6, 9, 2)),
    ("odul_anahtarlik", 300, 120, lambda K, L: esya_odul_anahtarlik(K, L), (3, 5, 1)),
)


# ------------------------------------------------------------------ u392: rozet panosu (Erman: "Puanlari geri al" anahtari ve
# ipli etiketi "cok basit ve sahneye uyumsuz"; sag taraf cok kalabalik). Resources/UI/ArayuzToon/; RozetToon.uss > u392,
# UiRozetToonArayuz.cs (RpSifirlaKutusu, RpKurYeri). Ayni dosyalari Tools/rozet_sifirla_kutusu.py de (PIL, Blender'siz) uretir:
# OLCULER VE YERLER AYNI OLMALI (kod resim pikseline gore yerlestirir); burada degisirse orada ve kodda da degistir.
#   sifirla_kutu.png   640 x 190, dilimsiz: ustten gorunus; cilali ceviz blok (rozet kutusunun cevizi, dort kosede pirinc
#                      kosebent), solda tirtilli pirinc bilezik ve koyu dugme yuvasi (ortasi 96, 91), sagda iki vidali firca
#                      izli pirinc levha (176-604 x 30-152; yazi alani 206-574 x 46-136, arayuzde kazima).
#   sifirla_dugme.png  160 x 160: kirmizi lake mantar dugme (ortasi 80, 80; yaricap 41). Arayuz kutunun ustune koyar.
#   kur_kocan.png      560 x 220, 9 dilimli (40 / 46 / 40 / 40): termal fisin koparilabilir kocani (sarimsi kupon kagidi,
#                      ustte delikli kesim cizgisi, altta yirtma disleri).
#   kur_ok.png         96 x 96: kocanin sagindaki kirmizi lake ok pulu.
#   kur_plaka.png      640 x 150, 9 dilimli (70 / 40 / 110 / 40): kutunun on kenarina vidali pirinc levha, sagda kirmizi ok.
#   onay_kagidi.png    560 x 300, 9 dilimli (40 / 70 / 230 / 40): antetli onay kagidi, sagda kesik cizgili damga yeri
#                      (ortasi 440, 168; yaricap 66), sag alt kose kivrik.
# (sifirla_isik.png, dugmenin altindaki kirmizi isima, yalniz PIL betiginde: duz bir saydam gecis.)
def esya_sifirla_kutu(K, L):
    u = K.m
    ceviz = duz_mat("Fs_ceviz", '#5C3520', 0.42, kaplama=0.25, gurultu=0.3)
    isik = duz_mat("Fs_ceviz_isik", '#8A5A36', 0.35, kaplama=0.35)
    pirinc = _fr_pirinc("Fs_pirinc", '#E6BA5C')
    pirinc_k = duz_mat("Fs_pirinc_koyu", '#9C6F22', 0.4, kaplama=0.3)
    oyma = duz_mat("Fs_oyma", '#8A5E1C', 0.5)
    vida = duz_mat("Fs_vida", '#F4D27C', 0.3, kaplama=0.5)
    yiv = duz_mat("Fs_yiv", '#4A3618', 0.6)
    yuva = duz_mat("Fs_yuva", '#2A0E0E', 0.85)
    x0, y0, x1, y1 = 16.0, 14.0, 620.0, 168.0
    zc = 14.0 * u
    _fr_levha(K, L, x0, y0, x1, y1, 18.0, 0.0, zc, ceviz, "Fs_blok", pah=3.0 * u, n=10)
    _fr_levha(K, L, x0 + 20, y0 + 5.5, x1 - 20, y0 + 8.0, 1.2, 0.0, zc + 0.3 * u, isik, "Fs_blok_isik")
    # kosebentler: ucgen pirinc levha + percin
    for sx, sy, cx, cy in ((1, 1, x0, y0), (-1, 1, x1, y0), (1, -1, x0, y1), (-1, -1, x1, y1)):
        S_ = 30.0
        ucgen = [(cx + sx * 5, cy + sy * 3), (cx + sx * S_, cy + sy * 3), (cx + sx * 3, cy + sy * S_), (cx + sx * 3, cy + sy * 5)]
        prizma(_ccw([K.p(a, b) for a, b in ucgen]), zc - 0.5 * u, zc + 0.9 * u, "Fs_kosebent", pirinc, L, pah=0.3 * u, pah_seg=2)
        wx, wy = K.p(cx + sx * 11.5, cy + sy * 11.0)
        kubbe(wx, wy, zc + 0.9 * u, 2.6 * u, 2.6 * u, 1.2 * u, vida, "Fs_percin", L)
    # pirinc levha (yazi arayuzde): koyu taban, pahli yuz, oyma cizgi, iki ucta yarikli vida
    lx0, ly0, lx1, ly1 = 176.0, 30.0, 604.0, 152.0
    zp = zc + 3.5 * u
    _fr_levha(K, L, lx0, ly0, lx1, ly1, 9.0, 0.0, zc + 1.5 * u, pirinc_k, "Fs_levha_taban", pah=0.8 * u)
    _fr_levha(K, L, lx0 + 2.5, ly0 + 2.5, lx1 - 2.5, ly1 - 2.5, 7.0, 0.0, zp, pirinc, "Fs_levha", pah=2.2 * u)
    _fr_cerceve(K, L, (lx0 + 9, ly0 + 9, lx1 - 9, ly1 - 9), (lx0 + 10.4, ly0 + 10.4, lx1 - 10.4, ly1 - 10.4), 4.0, 2.6,
                zp, zp + 0.15 * u, oyma, "Fs_levha_oyma")
    cy = (ly0 + ly1) / 2.0
    for px, aci in ((lx0 + 15.5, 28.0), (lx1 - 15.5, -40.0)):
        _od_vida(K, L, px, cy, 5.2, zp, aci, vida, yiv, u)
    # dugme yuvasi: pirinc bilezik (tirtilli), ic pah, koyu yuva
    bx, by = 96.0, 91.0
    wx, wy = K.p(bx, by)
    zb = zc + 5.0 * u
    silindir_z(wx, wy, 0.0, zc + 1.5 * u, 60.0 * u, pirinc_k, "Fs_bilezik_taban", L, segs=64, pah=0.6 * u)
    silindir_z(wx, wy, 0.0, zb, 57.5 * u, pirinc, "Fs_bilezik", L, segs=64, pah=1.6 * u)
    for k in range(48):
        a = 360.0 * k / 48
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        prizma(dondur_dikdortgen(K, bx + 53.7 * ca, by + 53.7 * sa, 6.5, 1.3, a), zb, zb + 0.35 * u, "Fs_tirtil", oyma, L)
    _halka_mesh(K, bx, by, 47.5, 49.5, zb + 0.06 * u, oyma, "Fs_bilezik_ic", L)
    _halka_mesh(K, bx, by, 42.5, 44.0, zb + 0.06 * u, oyma, "Fs_yuva_kenar", L)
    silindir_z(wx, wy, zb, zb + 0.05 * u, 42.5 * u, yuva, "Fs_yuva", L, segs=64, pah=0.0)


def esya_sifirla_dugme(K, L):
    u = K.m
    lake = lake_mat()
    govde = duz_mat("Fs_dugme_govde", '#7E1A1E', 0.4, kaplama=0.3)
    wx, wy = K.p(80.0, 80.0)
    silindir_z(wx, wy, 0.0, 7.0 * u, 34.0 * u, govde, "Fs_dugme_govde", L, segs=48, pah=0.5 * u)
    kubbe(wx, wy, 7.0 * u, 41.0 * u, 41.0 * u, 15.0 * u, lake, "Fs_dugme", L)


def _fs_baski_cizgi(K, L, x0, y, x1, kalin, z, mat, ad, kesik=0.0, bosluk=0.0):
    """Kagida basili yatay cizgi (kesik > 0: kesik cizgi)."""
    if kesik <= 0.0:
        _fr_levha(K, L, x0, y - kalin / 2.0, x1, y + kalin / 2.0, kalin * 0.3, z, z + mm(0.03), mat, ad)
        return
    x = x0
    while x < x1:
        _fr_levha(K, L, x, y - kalin / 2.0, min(x1, x + kesik), y + kalin / 2.0, kalin * 0.3, z, z + mm(0.03), mat, ad)
        x += kesik + bosluk


def esya_kur_kocan(K, L):
    kag = kagit_mat("Fs_kocan", '#F1E3B6')
    baski = duz_mat("Fs_kocan_baski", '#60564A', 0.8)
    x0, y0, x1, y1 = 14.0, 10.0, 540.0, 196.0
    pts = []
    # ust kenar (soldan saga): delikli kesim, yarim daire centikler (yaricap 3, 13 pikselde bir)
    pts.append((x0, y0))
    cx = x0 + 13.0
    while cx < x1 - 8.0:
        for i in range(7):
            a = math.radians(180.0 - 180.0 * i / 6.0)
            pts.append((cx + 3.0 * math.cos(a), y0 + 3.0 * math.sin(a)))
        cx += 13.0
    pts.append((x1, y0))
    # alt kenar (sagdan sola): yirtma disleri
    n = int((x1 - x0) / 4.0)
    for i in range(n + 1):
        px = x1 - (x1 - x0) * i / n
        pts.append((px, y1 - (5.0 if i % 2 else 0.0)))
    prizma(_ccw([K.p(a, b) for a, b in pts]), 0.0, mm(0.3), "Fs_kocan", kag, L)
    _fs_baski_cizgi(K, L, x0 + 12, y0 + 13, x1 - 12, 1.3, mm(0.3), baski, "Fs_kocan_kesik", kesik=7.0, bosluk=5.0)
    _fs_baski_cizgi(K, L, x0 + 14, y1 - 20, x1 - 14, 1.0, mm(0.3), baski, "Fs_kocan_cizgi")


def _fs_ok(K, L, ox, oy, z, olcek, mat, ad):
    ok = [(ox - 9 * olcek, oy - 14 * olcek), (ox + 15 * olcek, oy), (ox - 9 * olcek, oy + 14 * olcek), (ox - 3 * olcek, oy)]
    prizma(_ccw([K.p(a, b) for a, b in ok]), z, z + 0.4 * K.m, ad, mat, L)


def esya_kur_ok(K, L):
    u = K.m
    lake = lake_mat()
    krem = duz_mat("Fs_ok_krem", '#FFF0D6', 0.6)
    wx, wy = K.p(46.0, 46.0)
    silindir_z(wx, wy, 0.0, 3.0 * u, 36.0 * u, lake, "Fs_ok_pul", L, segs=48, pah=1.2 * u)
    _fs_ok(K, L, 46.0, 46.0, 3.0 * u, 1.0, krem, "Fs_ok")


def esya_kur_plaka(K, L):
    u = K.m
    taban = duz_mat("Fs_plaka_taban", '#9C6F22', 0.4, kaplama=0.3)
    yuz = _fr_pirinc("Fs_plaka", '#E8BC5E')
    oyma = duz_mat("Fs_plaka_oyma", '#8A5E1C', 0.5)
    vida = duz_mat("Fs_plaka_vida", '#F4D27C', 0.3, kaplama=0.5)
    yiv = duz_mat("Fs_plaka_yiv", '#4A3618', 0.6)
    lake = lake_mat()
    krem = duz_mat("Fs_plaka_ok", '#FFF0D6', 0.6)
    x0, y0, x1, y1 = 12.0, 10.0, 624.0, 132.0
    zy = 6.0 * u
    _fr_levha(K, L, x0, y0, x1, y1, 12.0, 0.0, 3.0 * u, taban, "Fs_plaka_taban", pah=1.0 * u)
    _fr_levha(K, L, x0 + 2.5, y0 + 2.5, x1 - 2.5, y1 - 2.5, 10.0, 0.0, zy, yuz, "Fs_plaka", pah=2.4 * u)
    _fr_cerceve(K, L, (x0 + 9, y0 + 9, x1 - 9, y1 - 9), (x0 + 10.4, y0 + 10.4, x1 - 10.4, y1 - 10.4), 7.0, 5.6,
                zy, zy + 0.15 * u, oyma, "Fs_plaka_oyma")
    cy = (y0 + y1) / 2.0
    _od_vida(K, L, x0 + 28.0, cy, 7.0, zy, 28.0, vida, yiv, u)
    ox = x1 - 56.0
    wx, wy = K.p(ox, cy)
    silindir_z(wx, wy, zy, zy + 0.2 * u, 30.0 * u, oyma, "Fs_plaka_ok_yuva", L, segs=48, pah=0.0)
    silindir_z(wx, wy, zy, zy + 2.4 * u, 27.0 * u, lake, "Fs_plaka_ok_pul", L, segs=48, pah=1.0 * u)
    _fs_ok(K, L, ox, cy, zy + 2.4 * u, 0.93, krem, "Fs_plaka_ok")


def esya_onay_kagidi(K, L):
    u = K.m
    kag = kagit_mat("Fs_onay", '#F1E7CF')
    arka = kagit_mat("Fs_onay_arka", '#D2C09A')
    turuncu = duz_mat("Fs_onay_antet", '#F0702C', 0.7)
    koyu = duz_mat("Fs_onay_baski", '#463C38', 0.8)
    gri = duz_mat("Fs_onay_cizgi", '#8A7E74', 0.8)
    kirmizi = duz_mat("Fs_onay_damga_yeri", '#C42C28', 0.7)
    x0, y0, x1, y1 = 14.0, 12.0, 540.0, 278.0
    kiv = 34.0
    z = mm(0.3)
    govde = [(x0, y0), (x1, y0), (x1, y1 - kiv), (x1 - kiv, y1), (x0, y1)]
    prizma(_ccw([K.p(a, b) for a, b in govde]), 0.0, z, "Fs_onay", kag, L)
    # antet: turuncu kare + iki satir + ayrac
    _fr_levha(K, L, x0 + 18, y0 + 16, x0 + 46, y0 + 44, 1.0, z, z + mm(0.03), turuncu, "Fs_onay_antet")
    _fs_baski_cizgi(K, L, x0 + 56, y0 + 24, x0 + 210, 3.0, z, koyu, "Fs_onay_ad")
    _fs_baski_cizgi(K, L, x0 + 56, y0 + 37, x0 + 150, 1.6, z, gri, "Fs_onay_alt")
    _fs_baski_cizgi(K, L, x0 + 16, y0 + 56, x1 - 16, 1.0, z, gri, "Fs_onay_ayrac")
    # damga yeri: kesik cizgili daire (30 yay)
    for k in range(30):
        a0 = 360.0 * k / 30
        _halka_mesh(K, 440.0, 168.0, 65.0, 67.0, z + mm(0.02), kirmizi, "Fs_onay_damga_yeri", L, n=4, a0=a0, a1=a0 + 7.0)
    # kivrik kose: kesik kosenin ustune yatmis ucgen (kagidin arka yuzu), hafif yukarida
    kose = [(x1 - kiv, y1), (x1, y1 - kiv), (x1 - kiv + 3.0, y1 - kiv + 3.0)]
    prizma(_ccw([K.p(a, b) for a, b in kose]), z, z + 1.2 * u, "Fs_onay_kose", arka, L)


ESYA_TANIM = ESYA_TANIM + (
    ("sifirla_kutu", 640, 190, lambda K, L: esya_sifirla_kutu(K, L), (5, 8, 2)),
    ("sifirla_dugme", 160, 160, lambda K, L: esya_sifirla_dugme(K, L), (3, 5, 2)),
    ("kur_kocan", 560, 220, lambda K, L: esya_kur_kocan(K, L), (5, 7, 2)),
    ("kur_ok", 96, 96, lambda K, L: esya_kur_ok(K, L), (3, 4, 1)),
    ("kur_plaka", 640, 150, lambda K, L: esya_kur_plaka(K, L), (4, 6, 1)),
    ("onay_kagidi", 560, 300, lambda K, L: esya_onay_kagidi(K, L), (6, 9, 2)),
)


# ------------------------------------------------------------------ u393: rozet panosu, ikinci tur (Erman: u392'nin kirmizi
# dugmeli kutusu ve fis kocani "cok dandik"; fikir begenilmedi). Yeni fikirler masa ustune ait, anlami acik nesneler; hepsi
# 3B model + sahnenin toon gecisi (PIL cizimi YOK). Resources/UI/ArayuzToon/; RozetToon.uss > u393; UiRozetToonArayuz.cs
# (RpSifirlaEsya, RpKurYeri). Kod resim pikseline gore yerlestirir: asagidaki yerler degisirse koddaki Rect'leri de degistir.
# "Puanlari geri al":
#   silgi_sifirla.png  640 x 190, dilimsiz: buyuk iki renkli silgi (solda kirmizi murekkep ucu, arada ince beyaz serit, sagda
#                      mavi kursun ucu; birlesim egik), yumusak pahli kaucuk, kirmizi ucun kosesi asinmis, kirmizi uçta
#                      kabartma yildiz; mavi yuzde kabartma cerceve (yazi arayuzde, kabartma gibi: 306-578 x 54-130);
#                      cevresinde kirmizi / mavi silgi kirintilari.
#   kum_saati.png      640 x 190, dilimsiz: solda masaya yatmis pirinc kum saati (iki tabla, dort sutun, cam hazneler, kum),
#                      saginda altina sikistirilmis sari yapiskan not (sahnedeki not blogunun kagidi; yazi arayuzde:
#                      322-598 x 48-150).
# "Sirketi kurmaya gec":
#   kur_dosya.png      640 x 340, dilimsiz: kraft sirket kurulus dosyasi: arka kapak ve sekmesi (sekmede beyaz etiket), aradan
#                      tasan iki kagit, on kapak, on kapakta fildisi etiket (baslik seridi 86-404 x 106-130, sirket adi
#                      satiri 86-404 x 138-176), sol ust kenarda celik atas, sagda kesik cizgili damga yeri (ortasi 520, 214;
#                      yaricap 58). Dugmenin yazilari etiketin altinda kapaga baski: 60-440 x 206-296.
#   kur_anahtar.png    640 x 220, dilimsiz: solda arac anahtari (celik agiz, siyah kumanda basi, uc dugme, krom cerceve),
#                      celik anahtarlik halkasi, halkaya takili kucuk pirinc kurye rozeti; halkadan ipli sari kargo etiketi
#                      (yazi alani 352-602 x 52-168).
def _fy_dondur(pts, cx, cy, aci):
    a = math.radians(aci)
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * ca - (y - cy) * sa, cy + (x - cx) * sa + (y - cy) * ca) for x, y in pts]


def _fy_yay(cx, cy, r, a0, a1, n=8):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n)))
            for k in range(n + 1)]


def _fy_yildiz(cx, cy, R, r, aci=-90.0):
    pts = []
    for k in range(10):
        a = math.radians(aci + 36.0 * k)
        rr = R if k % 2 == 0 else r
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def _fy_elipsoid_x(x, y, z, rx, ry, rz, mat, ad, L, q0=-1.0, q1=1.0):
    """Kutuplari x ekseninde olan elipsoid; yerel x'i (yaricapin orani, -1..1) q0-q1 disinda kalan halkalar atilir (kum: cam
    haznenin bir kismi). Kesim halkalari temiz bir daire olur."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=24, radius=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.z, v.co.x, v.co.y))        # kutup z -> x
    at = [v for v in bm.verts if v.co.x < q0 - 1e-4 or v.co.x > q1 + 1e-4]
    if at:
        bmesh.ops.delete(bm, geom=at, context='VERTS')
    for v in bm.verts:
        v.co = Vector((x + v.co.x * rx, y + v.co.y * ry, z + v.co.z * rz))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return _nesne(bm, ad, mat, L)


def esya_silgi_sifirla(K, L):
    u = K.m
    kirmizi = duz_mat("Fy_silgi_kirmizi", '#C9483E', 0.8, kaplama=0.04, gurultu=0.10)
    mavi = duz_mat("Fy_silgi_mavi", '#3F63A8', 0.8, kaplama=0.04, gurultu=0.10)
    beyaz = duz_mat("Fy_silgi_serit", '#EFEAE0', 0.8, gurultu=0.05)
    kirmizi_a = duz_mat("Fy_silgi_kirmizi_acik", '#DC6A5C', 0.75)
    mavi_a = duz_mat("Fy_silgi_mavi_acik", '#6C8CCB', 0.75)
    x0, y0, x1, y1 = 56.0, 34.0, 604.0, 150.0
    zh = 26.0 * u
    r = 20.0
    eg = 30.0                                  # birlesimin egimi (ust kenarda saga kayar)
    k0, k1, k2 = 236.0, 246.0, 252.0           # kirmizi sonu / serit / mavi basi (alt kenardaki x)
    # kirmizi uc: sol alt kose yuvarlak, sol ust kose ASINMIS (genis egik kesik)
    kir = [(x0 + 34.0, y0), (k0 + eg, y0), (k0, y1)] + _fy_yay(x0 + r, y1 - r, r, 90.0, 180.0) + [(x0, y0 + 30.0)]
    prizma(_ccw([K.p(a, b) for a, b in kir]), 0.0, zh, "Fy_silgi_kirmizi", kirmizi, L, pah=5.0 * u, pah_seg=4)
    ser = [(k0 + eg, y0), (k2 + eg, y0), (k2, y1), (k0, y1)]
    prizma(_ccw([K.p(a, b) for a, b in ser]), 0.0, zh, "Fy_silgi_serit", beyaz, L, pah=1.0 * u, pah_seg=2)
    mav = [(k2 + eg, y0)] + _fy_yay(x1 - r, y0 + r, r, -90.0, 0.0) + _fy_yay(x1 - r, y1 - r, r, 0.0, 90.0) + [(k2, y1)]
    prizma(_ccw([K.p(a, b) for a, b in mav]), 0.0, zh, "Fy_silgi_mavi", mavi, L, pah=5.0 * u, pah_seg=4)
    # kabartmalar: kirmizi uçta yildiz, mavi yuzde yazi cercevesi (yazi arayuzde)
    prizma(_ccw([K.p(a, b) for a, b in _fy_yildiz(158.0, 94.0, 30.0, 13.0)]), zh - 0.5 * u, zh + 1.4 * u, "Fy_silgi_yildiz",
           kirmizi_a, L, pah=0.6 * u, pah_seg=2)
    _fr_cerceve(K, L, (296.0, 46.0, 588.0, 138.0), (299.0, 49.0, 585.0, 135.0), 12.0, 9.5, zh - 0.5 * u, zh + 1.2 * u, mavi_a,
                "Fy_silgi_cerceve", pah=0.5 * u)
    # kirintilar: kucuk yuvarlanmis kaucuk parcalari (kirmizi ucun cevresinde ve altta)
    for cx, cy, rx, ry, aci, mat in ((24.0, 62.0, 7.0, 3.0, 30.0, kirmizi), (34.0, 30.0, 5.0, 2.4, -40.0, kirmizi),
                                     (16.0, 108.0, 4.0, 2.2, 70.0, kirmizi), (70.0, 170.0, 8.0, 3.2, -15.0, kirmizi),
                                     (118.0, 178.0, 5.0, 2.4, 25.0, kirmizi), (40.0, 158.0, 3.4, 2.0, 0.0, mavi),
                                     (300.0, 172.0, 7.0, 3.0, 12.0, mavi), (346.0, 180.0, 4.4, 2.2, -30.0, mavi),
                                     (622.0, 122.0, 5.0, 2.4, 60.0, mavi), (96.0, 18.0, 4.0, 2.0, 10.0, kirmizi)):
        wx, wy = K.p(cx, cy)
        ob = kubbe(wx, wy, 1.6 * u, rx * u, ry * u, 1.8 * u, mat, "Fy_silgi_kirinti", L)
        ob.rotation_euler = (0.0, 0.0, math.radians(-aci))
        # donus nesnenin kendi merkezinden olsun
        for v in ob.data.vertices:
            v.co.x -= wx
            v.co.y -= wy
        ob.location = (wx, wy, 0.0)


def esya_kum_saati(K, L):
    u = K.m
    pirinc = _fr_pirinc("Fy_ks_pirinc", '#E2B65C')
    pirinc_k = duz_mat("Fy_ks_pirinc_koyu", '#9C6F22', 0.4, kaplama=0.3)
    pirinc_p = duz_mat("Fy_ks_pirinc_parlak", '#FFE3A0', 0.25, kaplama=0.6)
    cam = duz_mat("Fy_ks_cam", '#D4E6E6', 0.08, kaplama=0.9)
    parlak = duz_mat("Fy_ks_cam_parlama", '#FFFFFF', 0.2)
    kum = duz_mat("Fy_ks_kum", '#E8B45A', 0.9, gurultu=0.18)
    notk = kagit_mat("Fy_ks_not", '#F4D85E')
    notk_k = kagit_mat("Fy_ks_not_koyu", '#E2C44A')
    # ---- yapiskan not (sagda, hafif donuk; kum saatinin tablasi sol kenarina basar)
    nx0, ny0, nx1, ny1 = 268.0, 22.0, 618.0, 166.0
    ncx, ncy = (nx0 + nx1) / 2.0, (ny0 + ny1) / 2.0
    kiv = 26.0
    govde = _fy_dondur([(nx0, ny0), (nx1, ny0), (nx1, ny1 - kiv), (nx1 - kiv, ny1), (nx0, ny1)], ncx, ncy, 1.6)
    prizma(_ccw([K.p(a, b) for a, b in govde]), 0.0, mm(0.3), "Fy_ks_not", notk, L)
    bant = _fy_dondur([(nx0, ny0), (nx1, ny0), (nx1, ny0 + 20.0), (nx0, ny0 + 20.0)], ncx, ncy, 1.6)
    prizma(_ccw([K.p(a, b) for a, b in bant]), mm(0.3), mm(0.33), "Fy_ks_not_yapiskan", notk_k, L)
    kose = _fy_dondur([(nx1 - kiv, ny1), (nx1, ny1 - kiv), (nx1 - kiv + 2.0, ny1 - kiv + 2.0)], ncx, ncy, 1.6)
    prizma(_ccw([K.p(a, b) for a, b in kose]), mm(0.3), mm(0.3) + 1.6 * u, "Fy_ks_not_kose", notk_k, L)
    # ---- kum saati: ekseni x boyunca, masaya yatmis (tablalari dik durur)
    ay = 95.0
    zc = 62.0 * u
    R = 60.0                                   # tablanin yaricapi (piksel)
    wy = K.p(0.0, ay)[1]

    def wx(px):
        return K.p(px, ay)[0]
    for xa, xb, xr in ((30.0, 46.0, 30.0), (280.0, 296.0, 293.0)):
        silindir_x(wx(xa), wx(xb), wy, zc, R * u, pirinc, "Fy_ks_tabla", L, segs=56)
        silindir_x(wx(xr), wx(xr + 3.0), wy, zc, (R + 2.5) * u, pirinc_k, "Fy_ks_tabla_kenar", L, segs=56)
    # tablalarin dis yuzunde gobek (ustten kucuk bir cikinti olarak gorunur)
    for xg in (26.0, 300.0):
        kubbe(wx(xg), wy, zc, 5.0 * u, 12.0 * u, 12.0 * u, pirinc_p, "Fy_ks_gobek", L)
    # dort sutun (45 / 135 / 225 / 315 derece), ortalarinda bilezik
    for a in (45.0, 135.0, 225.0, 315.0):
        dy = 50.0 * math.cos(math.radians(a))
        dz = 50.0 * math.sin(math.radians(a))
        py = K.p(0.0, ay + dy)[1]
        silindir_x(wx(46.0), wx(280.0), py, zc + dz * u, 4.2 * u, pirinc, "Fy_ks_sutun", L, segs=16)
        for xb in (58.0, 163.0, 268.0):
            kubbe(wx(xb), py, zc + dz * u, 5.0 * u, 6.4 * u, 6.4 * u, pirinc_k, "Fy_ks_sutun_bilezik", L)
    # cam hazneler ve boyun
    hz = 44.0                                  # haznenin yaricapi (y / z)
    for hxm in (104.0, 222.0):
        _fy_elipsoid_x(wx(hxm), wy, zc, 58.0 * u, hz * u, hz * u, cam, "Fy_ks_cam", L)
    silindir_x(wx(156.0), wx(170.0), wy, zc, 10.0 * u, pirinc, "Fy_ks_boyun", L, segs=24)
    silindir_x(wx(160.0), wx(166.0), wy, zc, 12.5 * u, pirinc_k, "Fy_ks_boyun_bilezik", L, segs=24)
    # kum: haznenin icindeymis gibi gorunsun diye camin ustune cok az tasan dilim (ustten bakista camin icinde okunur)
    _fy_elipsoid_x(wx(104.0), wy, zc, 52.0 * u, hz * 0.9 * u, hz * 1.25 * u, kum, "Fy_ks_kum_az", L, q0=-1.0, q1=-0.42)
    _fy_elipsoid_x(wx(222.0), wy, zc, 52.0 * u, hz * 0.9 * u, hz * 1.25 * u, kum, "Fy_ks_kum_cok", L, q0=-0.30, q1=1.0)
    # camdaki parlama: sol ustte ince uzun leke (camin hemen ustunde)
    for hxm in (104.0, 222.0):
        py = K.p(0.0, ay - 22.0)[1]
        kubbe(wx(hxm - 8.0), py, zc + hz * 1.3 * u, 20.0 * u, 3.2 * u, 0.8 * u, parlak, "Fy_ks_parlama", L)


def esya_kur_dosya(K, L):
    u = K.m
    kraft = kagit_mat("Fy_dosya_kraft", '#CDA66B')
    kraft_k = kagit_mat("Fy_dosya_kraft_koyu", '#B58D54')
    kagit = kagit_mat("Fy_dosya_kagit", '#F4F0E6')
    kagit2 = kagit_mat("Fy_dosya_kagit2", '#E9E3D4')
    etiket = kagit_mat("Fy_dosya_etiket", '#F3EAD2')
    baski = duz_mat("Fy_dosya_baski", '#6A4A2A', 0.8)
    baski_a = duz_mat("Fy_dosya_baski_acik", '#A98A60', 0.8)
    kirmizi = duz_mat("Fy_dosya_damga_yeri", '#B4382E', 0.7)
    celik = celik_mat()
    x0, x1 = 24.0, 608.0
    # arka kapak + sekme (sag ustte)
    arka = [(x0 + 8.0, 44.0), (400.0, 44.0), (410.0, 22.0)] + _fy_yay(420.0, 26.0, 8.0, -150.0, -90.0, 4) + \
        _fy_yay(556.0, 26.0, 8.0, -90.0, -30.0, 4) + [(574.0, 44.0)] + _fy_yay(x1 - 8.0, 52.0, 8.0, -90.0, 0.0, 4) + \
        _fy_yay(x1 - 8.0, 308.0, 8.0, 0.0, 90.0, 4) + _fy_yay(x0 + 8.0, 308.0, 8.0, 90.0, 180.0, 4) + \
        _fy_yay(x0 + 8.0, 52.0, 8.0, 180.0, 270.0, 4)[:-1]
    prizma(_ccw([K.p(a, b) for a, b in arka]), 0.0, mm(0.5), "Fy_dosya_arka", kraft_k, L, pah=mm(0.15), pah_seg=2)
    _fr_levha(K, L, 430.0, 26.0, 548.0, 40.0, 2.0, mm(0.5), mm(0.6), etiket, "Fy_dosya_sekme_etiket")
    # aradan tasan iki kagit (ust kenardan ve sagdan gorunur), biri hafif donuk
    k1 = _fy_dondur([(46.0, 50.0), (596.0, 50.0), (596.0, 300.0), (46.0, 300.0)], 320.0, 175.0, -1.2)
    prizma(_ccw([K.p(a, b) for a, b in k1]), mm(0.5), mm(0.62), "Fy_dosya_kagit2", kagit2, L)
    k2 = _fy_dondur([(40.0, 54.0), (600.0, 54.0), (600.0, 302.0), (40.0, 302.0)], 320.0, 175.0, 0.6)
    prizma(_ccw([K.p(a, b) for a, b in k2]), mm(0.62), mm(0.74), "Fy_dosya_kagit", kagit, L)
    # on kapak: ust kenari arkadan 22 px asagida (kagitlar gorunsun), sag ust kosede parmak centigi
    zk0, zk1 = mm(0.74), mm(1.3)
    on = [(x0 + 8.0, 66.0), (470.0, 66.0)] + _fy_yay(500.0, 66.0, 30.0, 180.0, 0.0, 10)[1:] + [(x1 - 8.0, 66.0)] + \
        _fy_yay(x1 - 8.0, 74.0, 8.0, -90.0, 0.0, 4)[1:] + _fy_yay(x1 - 8.0, 310.0, 8.0, 0.0, 90.0, 4) + \
        _fy_yay(x0 + 8.0, 310.0, 8.0, 90.0, 180.0, 4) + _fy_yay(x0 + 8.0, 74.0, 8.0, 180.0, 270.0, 4)[:-1]
    prizma(_ccw([K.p(a, b) for a, b in on]), zk0, zk1, "Fy_dosya_on", kraft, L, pah=mm(0.2), pah_seg=2)
    # sirt kati izi (sol kenara paralel iki ince cizgi)
    for xx in (44.0, 50.0):
        _fr_levha(K, L, xx, 74.0, xx + 1.4, 310.0, 0.5, zk1, zk1 + mm(0.03), kraft_k, "Fy_dosya_sirt")
    # fildisi etiket: baslik seridinin altinda ayrac, sirket adi satiri, kose suslemesi
    ex0, ey0, ex1, ey1 = 70.0, 96.0, 420.0, 190.0
    _fr_levha(K, L, ex0, ey0, ex1, ey1, 5.0, zk1, zk1 + mm(0.12), etiket, "Fy_dosya_etiket", pah=mm(0.04))
    ze = zk1 + mm(0.12)
    _fr_cerceve(K, L, (ex0 + 6, ey0 + 6, ex1 - 6, ey1 - 6), (ex0 + 7.4, ey0 + 7.4, ex1 - 7.4, ey1 - 7.4), 3.0, 1.8, ze,
                ze + mm(0.03), baski, "Fy_dosya_etiket_cerceve")
    _fs_baski_cizgi(K, L, ex0 + 16, 133.0, ex1 - 16, 1.2, ze, baski_a, "Fy_dosya_etiket_ayrac")
    _fs_baski_cizgi(K, L, ex0 + 16, 177.0, ex1 - 16, 1.4, ze, baski, "Fy_dosya_ad_satiri", kesik=3.0, bosluk=3.0)
    # damga yeri: kesik cizgili daire (on kapaga baski)
    for k in range(28):
        a0 = 360.0 * k / 28
        _halka_mesh(K, 520.0, 214.0, 57.0, 59.0, zk1 + mm(0.02), kirmizi, "Fy_dosya_damga_yeri", L, n=4, a0=a0, a1=a0 + 7.5)
    # celik atas: ust kenarda, kagitlari ve on kapagi tutar (uzun bacak kapagin ustunde)
    yol = [(112.0, 110.0), (112.0, 46.0)] + _fy_yay(121.0, 46.0, 9.0, 180.0, 360.0)[1:] + [(130.0, 128.0)] + \
        _fy_yay(116.0, 128.0, 14.0, 0.0, 180.0)[1:] + [(102.0, 36.0)] + _fy_yay(115.0, 36.0, 13.0, 180.0, 360.0)[1:] + [(128.0, 60.0)]
    boru_yol([K.p(a, b) + (zk1 + mm(1.0),) for a, b in yol], 2.4 * u, celik, "Fy_dosya_atas", L, segs=10)


def esya_kur_anahtar(K, L):
    u = K.m
    celik = celik_mat()
    krom = duz_mat("Fy_an_krom", '#C9CED6', 0.2, metalik=0.6)
    plas = duz_mat("Fy_an_plastik", '#26242C', 0.25, kaplama=0.5)
    dugme = duz_mat("Fy_an_dugme", '#4C4956', 0.35, kaplama=0.3)
    simge = duz_mat("Fy_an_simge", '#D8DAE2', 0.5)
    kirmizi = duz_mat("Fy_an_panik", '#C0463B', 0.35, kaplama=0.3)
    kart = kagit_mat("Fy_an_etiket", '#E9A93A')
    pul = kagit_mat("Fy_an_pul", '#F3E6C4')
    baski = duz_mat("Fy_an_baski", '#7A4A14', 0.8)
    pirinc = _fr_pirinc("Fy_an_pirinc", '#E2B65C')
    pirinc_k = duz_mat("Fy_an_pirinc_koyu", '#9C6F22', 0.4, kaplama=0.3)
    delik = duz_mat("Fy_an_delik", '#1E1A24', 0.9)
    ip = duz_mat("Fy_an_ip", '#EFE8D8', 0.9, gurultu=0.15)
    cy = 104.0
    # ---- etiket (sagda): sari kargo etiketi, kesik sol koseler, takviye pulu, pirinc kusgoz, baski cercevesi
    x0, y0, x1, y1, kes = 300.0, 30.0, 622.0, 190.0, 30.0
    govde = [(x0 + kes, y0)] + _fy_yay(x1 - 8.0, y0 + 8.0, 8.0, -90.0, 0.0, 4) + _fy_yay(x1 - 8.0, y1 - 8.0, 8.0, 0.0, 90.0, 4) + \
        [(x0 + kes, y1), (x0, y1 - kes), (x0, y0 + kes)]
    govde = _fy_dondur(govde, 460.0, 110.0, -3.0)
    prizma(_ccw([K.p(a, b) for a, b in govde]), 0.0, mm(0.5), "Fy_an_etiket", kart, L, pah=mm(0.2), pah_seg=2)
    ex, ey = _fy_dondur([(x0 + 26.0, 110.0)], 460.0, 110.0, -3.0)[0]
    wx, wy = K.p(ex, ey)
    silindir_z(wx, wy, mm(0.5), mm(0.65), 17.0 * u, pul, "Fy_an_pul", L, pah=mm(0.1))
    silindir_z(wx, wy, mm(0.65), mm(1.2), 9.5 * u, pirinc, "Fy_an_kusgoz", L, pah=mm(0.3))
    silindir_z(wx, wy, mm(1.2), mm(1.25), 5.5 * u, delik, "Fy_an_delik", L, pah=0.0)
    cer_d = _fy_dondur([(344.0, 44.0), (610.0, 44.0), (610.0, 176.0), (344.0, 176.0)], 460.0, 110.0, -3.0)
    cer_i = _fy_dondur([(346.0, 46.0), (608.0, 46.0), (608.0, 174.0), (346.0, 174.0)], 460.0, 110.0, -3.0)
    bm = bmesh.new()
    vd = [bm.verts.new(K.p(a, b) + (mm(0.52),)) for a, b in cer_d]
    vi = [bm.verts.new(K.p(a, b) + (mm(0.52),)) for a, b in cer_i]
    for k in range(4):
        k2 = (k + 1) % 4
        bm.faces.new((vd[k], vd[k2], vi[k2], vi[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ob = _nesne(bm, "Fy_an_baski", baski, L, duz=True)
    if len(ob.data.polygons) and ob.data.polygons[0].normal.z < 0:
        bm2 = bmesh.new(); bm2.from_mesh(ob.data); bmesh.ops.reverse_faces(bm2, faces=bm2.faces[:]); bm2.to_mesh(ob.data); bm2.free()
    # ---- anahtarlik halkasi (cift sarim celik tel) ve kucuk pirinc kurye rozeti
    hx_, hy_, hr = 236.0, cy, 34.0
    for dr, dz in ((0.0, 0.0), (-3.0, 1.6)):
        yol = []
        for k in range(49):
            a = 2 * math.pi * k / 48.0
            px, py = K.p(hx_ + (hr + dr) * math.cos(a), hy_ + (hr + dr) * math.sin(a))
            yol.append((px, py, mm(2.2) + dz * u + mm(0.5) * math.sin(a)))
        boru_yol(yol, 2.6 * u, celik, "Fy_an_halka", L, segs=10)
    rx_, ry_ = 250.0, 172.0
    wxr, wyr = K.p(rx_, ry_)
    silindir_z(wxr, wyr, 0.0, 3.0 * u, 20.0 * u, pirinc_k, "Fy_an_rozet_taban", L, segs=40, pah=0.5 * u)
    silindir_z(wxr, wyr, 0.0, 4.2 * u, 17.5 * u, pirinc, "Fy_an_rozet", L, segs=40, pah=1.2 * u)
    prizma(_ccw([K.p(a, b) for a, b in _fy_yildiz(rx_, ry_, 11.0, 4.8)]), 4.2 * u, 5.4 * u, "Fy_an_rozet_yildiz", pirinc_k, L,
           pah=0.3 * u, pah_seg=2)
    yol = []
    for i in range(9):
        t = i / 8.0
        px, py = K.p(hx_ + 8.0 + (rx_ - hx_ - 8.0) * t, hy_ + hr - 2.0 + (ry_ - 18.0 - hy_ - hr + 2.0) * t)
        yol.append((px, py, mm(2.4) + mm(0.8) * math.sin(math.pi * t)))
    boru_yol(yol, 1.8 * u, celik, "Fy_an_rozet_halka", L, segs=8)
    # ip: halkadan etiketin kusgozune (sarkik iki kol)
    for dyy, sark in ((-3.0, 8.0), (3.0, 14.0)):
        yol = []
        for i in range(17):
            t = i / 16.0
            px = hx_ + hr - 2.0 + (ex - hx_ - hr + 2.0) * t
            py = hy_ + dyy + (ey + dyy - hy_ - dyy) * t + sark * math.sin(math.pi * t)
            pwx, pwy = K.p(px, py)
            yol.append((pwx, pwy, mm(2.6) * (1.0 - t) + mm(1.5) * t + mm(1.0) * math.sin(math.pi * t)))
        boru_yol(yol, 1.5 * u, ip, "Fy_an_ip", L, segs=8)
    # ---- anahtar (solda): kumanda basi halkaya dogru, agiz sola
    gx0, gx1, gy0, gy1 = 92.0, 204.0, cy - 40.0, cy + 40.0
    kulak = [(gx1 - 6.0, cy - 13.0)] + _fy_yay(gx1 + 8.0, cy, 13.0, -90.0, 90.0, 8) + [(gx1 - 6.0, cy + 13.0)]
    prizma(_ccw([K.p(a, b) for a, b in kulak]), 0.0, mm(2.2), "Fy_an_kulak", krom, L, pah=mm(0.4), pah_seg=2)
    wxk, wyk = K.p(gx1 + 9.0, cy)
    silindir_z(wxk, wyk, mm(2.2), mm(2.25), 5.5 * u, delik, "Fy_an_kulak_delik", L, pah=0.0)
    _fr_levha(K, L, gx0 - 3.0, gy0 - 3.0, gx1 + 3.0, gy1 + 3.0, 25.0, 0.0, mm(4.2), krom, "Fy_an_cerceve", pah=mm(1.2), n=10)
    _fr_levha(K, L, gx0, gy0, gx1, gy1, 22.0, 0.0, mm(6.0), plas, "Fy_an_kumanda", pah=mm(2.2), n=10)
    for bx, mat, r_ in ((116.0, dugme, 12.5), (148.0, dugme, 12.5), (180.0, kirmizi, 10.0)):
        vx, vy = K.p(bx, cy)
        kubbe(vx, vy, mm(5.8), r_ * u, r_ * u, mm(1.1), mat, "Fy_an_dugme", L)
    # dugme simgeleri: kilit (dolu kare + yay) ve acik kilit yerine sade cizgiler
    _fr_levha(K, L, 111.5, cy - 1.0, 120.5, cy + 6.0, 1.2, mm(6.85), mm(6.95), simge, "Fy_an_simge")
    _halka_mesh(K, 116.0, cy - 1.0, 2.6, 4.2, mm(6.9), simge, "Fy_an_simge", L, n=12, a0=180.0, a1=360.0)
    _fr_levha(K, L, 143.5, cy - 1.0, 152.5, cy + 6.0, 1.2, mm(6.85), mm(6.95), simge, "Fy_an_simge")
    _halka_mesh(K, 150.0, cy - 2.0, 2.6, 4.2, mm(6.9), simge, "Fy_an_simge", L, n=12, a0=180.0, a1=360.0)
    # celik agiz: ortasinda oluk, alt kenari disli, ucu sivri
    ust = [(gx0 + 4.0, cy - 11.0), (34.0, cy - 11.0), (18.0, cy - 2.0), (22.0, cy + 6.0)]
    alt = []
    for k in range(8):
        xx = 30.0 + 8.0 * k
        alt.append((xx, cy + (11.0 if k % 2 else 6.0)))
        alt.append((xx + 4.0, cy + (6.0 if k % 2 else 11.0)))
    agiz = ust + alt + [(gx0 + 4.0, cy + 11.0)]
    prizma(_ccw([K.p(a, b) for a, b in agiz]), 0.0, mm(2.0), "Fy_an_agiz", celik, L, pah=mm(0.35), pah_seg=2)
    _fr_levha(K, L, 30.0, cy - 4.5, gx0 - 2.0, cy - 2.0, 1.0, mm(2.0), mm(2.06), dugme, "Fy_an_oluk")


ESYA_TANIM = ESYA_TANIM + (
    ("silgi_sifirla", 640, 190, lambda K, L: esya_silgi_sifirla(K, L), (5, 8, 2)),
    ("kum_saati", 640, 190, lambda K, L: esya_kum_saati(K, L), (6, 9, 2)),
    ("kur_dosya", 640, 340, lambda K, L: esya_kur_dosya(K, L), (6, 9, 2)),
    ("kur_anahtar", 640, 220, lambda K, L: esya_kur_anahtar(K, L), (5, 8, 2)),
)


def esyalari_ciz(tg, cam, np):
    """u276: arayuz esyalari, her biri kendi kadrajinda toon. Esik: not kagidinin ortasindaki isik (ilk cizilen).
    u392: KURYE_ESYA_SADECE=ad1,ad2 -> yalniz o esyalarin dosyasi yazilir (obur resimler yeniden uretilmez; git'te gurultu
    olmaz). Ilk esya (not_kagidi) isik referansi oldugu icin yine cizilir ama dosyasi yazilmaz."""
    sadece = [a.strip() for a in os.environ.get("KURYE_ESYA_SADECE", "").split(",") if a.strip()]
    os.makedirs(ESYA_CIKTI, exist_ok=True)
    ust = max(1, int(AYAR['ust_ornek']))
    kadrajlar = []
    for i, (ad, W, H, kur, golge) in enumerate(ESYA_TANIM):
        if sadece and i > 0 and ad not in sadece:
            continue
        L = []
        K = Kadraj(ESYA_X + 1.5 * i, W, H)
        try:
            kur(K, L)
        except Exception:
            log("HATA esya", ad, "\n" + traceback.format_exc().replace("Traceback", "Iz"))
        ESYA[ad] = L
        gorunur(L, False)
        kadrajlar.append((ad, K, golge))
    ref = None
    for ad, K, golge in kadrajlar:
        for a2, L in ESYA.items():
            gorunur(L, a2 == ad)
        cam.location = (K.cx, 0.0, 1.0)
        cam.rotation_euler = (0.0, 0.0, 0.0)
        cam.data.ortho_scale = max(K.W, K.H) * K.m
        renk, isik = toon_cizim(tg, ad, int(K.W) * ust, int(K.H) * ust, np)
        if ref is None:
            h, w = isik.shape[0], isik.shape[1]
            orta = isik[h // 3:2 * h // 3, w // 3:2 * w // 3]
            ref = float(np.median(lum(orta[..., :3])))
            log("esya referans isik:", round(ref, 4))
        if sadece and ad not in sadece:
            continue    # yalniz isik referansi icin cizildi
        birlestir_yaz(renk, isik, ref, os.path.join(ESYA_CIKTI, ad + ".png"), golge, np)
    for L in ESYA.values():
        gorunur(L, False)


def gorunur(liste, acik):
    for o in liste:
        o.hide_render = not acik


# ------------------------------------------------------------------ toon
def _tg():
    yol = os.path.join(_kok, "Tools", "Blender", "toon_gecis.py") if _kok else "toon_gecis.py"
    ns = {'__name__': 'toon_gecis', '__file__': yol}
    with open(yol, encoding="utf-8") as fh:
        exec(compile(fh.read(), yol, 'exec'), ns)
    return ns


def _ciz(yol, px_x, px_y, ornek):
    r = SC.render
    r.resolution_x, r.resolution_y = px_x, px_y
    SC.cycles.samples = ornek
    r.filepath = yol
    bpy.ops.render.render(write_still=True, scene=SC.name)


def toon_cizim(tg, ad, px_x, px_y, np):
    """-> (renk, isik) (h, w, 4), satirlar USTTEN asagi."""
    ay = tg['tg_ayar'](AYAR)
    g = tg['tg_ciz'](SC, lambda y: _ciz(y, px_x, px_y, int(AYAR['ornek'])), os.path.join(OUT_DIR, "gecis_%s.exr" % ad),
                     float(AYAR['toon_ao_mesafe']), ay, log)
    renk, isik, bilgi = tg['tg_renk_isik'](g, ay, 0.0, px_x, 1.0, 1.0, log)
    log("toon pass", ad, bilgi)
    return np.flipud(renk).copy(), np.flipud(isik).copy()


def lum(a):
    return a[..., 0] * 0.2126 + a[..., 1] * 0.7152 + a[..., 2] * 0.0722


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
    s = s + (1 - s) * np.array(AYAR['toon_taban'], dtype=np.float32)
    return s


def kucult(a, k, np):
    if k <= 1:
        return a
    h, w = a.shape[0] // k * k, a.shape[1] // k * k
    a = a[:h, :w]
    return a.reshape(h // k, k, w // k, k, a.shape[2]).mean(axis=(1, 3))


def birlestir_yaz(renk, isik, ref, yol, golge_px, np):
    ust = max(1, int(AYAR['ust_ornek']))
    al = np.clip(renk[..., 3], 0, 1)
    rgb = kademe(renk, isik, ref, np, ust)
    # on carpimli kucultme (kenarlar dogru)
    pm = np.concatenate([rgb * al[..., None], al[..., None]], axis=2)
    pm = kucult(pm, ust, np)
    a = pm[..., 3:4]
    rgb = np.where(a > 1e-4, pm[..., :3] / np.maximum(a, 1e-4), 0.0)
    a = a[..., 0]
    # duz golge (sag alta, kenari sert: toon)
    dx, dy, bl = golge_px
    gm = np.zeros_like(a)
    h, w = a.shape
    gm[dy:, dx:] = a[:h - dy, :w - dx]
    gm = np.clip((kutu_bulanik(gm, bl, np) - 0.35) / 0.3, 0, 1) * float(AYAR['golge_alfa'])
    gr = np.array(AYAR['golge_renk'], dtype=np.float32)
    ca = a + gm * (1 - a)
    crgb = (rgb * a[..., None] + gr * (gm * (1 - a))[..., None]) / np.maximum(ca, 1e-4)[..., None]
    out = np.concatenate([np.clip(crgb, 0, 1), ca[..., None]], axis=2)
    yaz_png(out, yol, np)


def yaz_png(dizi, yol, np):
    """dizi: (h, w, 4) goruntu degeri, duz alfa, satirlar USTTEN asagi."""
    h, w = dizi.shape[0], dizi.shape[1]
    img = bpy.data.images.new("Fp_cikti", w, h, alpha=True)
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


def yaslanma(W, H, np):
    """Kagidin eskimesi (kagitla carpilir; (H, W, 3), satirlar USTTEN): kenarlara dogru sararma, genis soluk lekeler, kenarlarda
    birkac kucuk pas lekesi, cok hafif el kiri. Dilimlerle uzayinca bozulmayacak sekilde: kenar sararmasi kenar boyunca, lekeler
    genis ve yumusak."""
    k = W / TABAN
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    yy = (yy + 0.5) / k
    xx = (xx + 0.5) / k
    x0, y0, x1, y1 = KAGIT
    d = np.minimum(np.minimum(xx - x0, x1 - xx), np.minimum(yy - y0, y1 - yy))
    rng = np.random.default_rng(11)
    sari = np.array([0.90, 0.84, 0.72], dtype=np.float32)
    m = np.ones((H, W, 3), dtype=np.float32)
    kenar = np.exp(-np.clip(d, 0, None) / 22.0) * 0.55 + np.exp(-np.clip(d, 0, None) / 6.0) * 0.35
    m = m * (1.0 - kenar[..., None] * (1.0 - sari))
    # genis lekeler (dusuk frekans)
    g = rng.normal(0, 1, (12, 12)).astype(np.float32)
    try:
        from numpy import kron
        g = kron(g, np.ones((H // 12 + 1, W // 12 + 1), dtype=np.float32))[:H, :W]
    except Exception:
        g = np.zeros((H, W), dtype=np.float32)
    g = kutu_bulanik(kutu_bulanik(g, max(2, H // 20), np), max(2, H // 20), np)
    g = g / max(1e-4, float(np.abs(g).max()))
    m = m * (1.0 - 0.06 * np.clip(g, 0, 1)[..., None] * (1.0 - sari) / 0.3)
    # pas lekeleri (foxing): kenar yakininda birkac kucuk yumusak nokta
    for _ in range(14):
        kenarda = rng.integers(0, 4)
        if kenarda == 0:
            cx, cy = rng.uniform(x0 + 10, 85), rng.uniform(y0 + 40, y1 - 40)
        elif kenarda == 1:
            cx, cy = rng.uniform(x1 - 150, x1 - 12), rng.uniform(y0 + 40, y1 - 140)
        elif kenarda == 2:
            cx, cy = rng.uniform(x0 + 40, x1 - 160), rng.uniform(y1 - 40, y1 - 8)
        else:
            cx, cy = rng.uniform(x0 + 40, x1 - 40), rng.uniform(y0 + 6, y0 + 26)
        r = rng.uniform(1.5, 4.0)
        f = np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * r * r)) * rng.uniform(0.15, 0.35)
        m = m * (1.0 - f[..., None] * (1.0 - np.array([0.75, 0.58, 0.42], dtype=np.float32)))
    return np.clip(m, 0, 1)


def murekkep_resmi(W, H, np):
    a = murekkep_dizisi(W, H, np)
    # beyaz zeminli RGB (kagitla carpilir); goruntu degeri -> resim sRGB oldugu icin oldugu gibi
    b = np.ones_like(a)
    b[..., :3] = yaslanma(W, H, np) * (1.0 - a[..., 3:4] + a[..., :3] * a[..., 3:4])
    yol = os.path.join(OUT_DIR, "murekkep.png")
    img = bpy.data.images.new("Fp_murekkep", W, H, alpha=False)
    img.pixels.foreach_set(np.flipud(b).astype(np.float32).ravel())
    img.filepath_raw = yol
    img.file_format = 'PNG'
    img.save()
    bpy.data.images.remove(img)
    img = bpy.data.images.load(yol)
    try:
        img.colorspace_settings.name = 'sRGB'
    except Exception:
        pass
    _MADE['images'].append(img)
    return img


# ------------------------------------------------------------------ ana
def ana():
    import numpy as np
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(CIKTI, exist_ok=True)
    ayar_oku()
    t0 = time.time()
    prev = bpy.context.window.scene if bpy.context.window else None
    cam = kur_sahne()
    try:
        ust = max(1, int(AYAR['ust_ornek']))
        P = int(TABAN) * ust
        kip = os.environ.get("KURYE_FORM_SADECE", "").strip().lower()
        istek = os.path.join(DOGA_CIKTI, "doga_istek.txt")
        if kip == "esya" and os.path.exists(istek):
            # u325: menü öğesi görünmeyen editörlerde "Arayüz eşyalarını üret" + bu dosya da doğa örneğini çizer (dosya silinir)
            global DOGA_KUCUK
            try:
                _ik = open(istek, encoding="utf-8", errors="ignore").read()
                DOGA_KUCUK = "kucuk" in _ik or "a0" in _ik
                global DOGA_A0
                DOGA_A0 = "a0" in _ik
                global DOGA_AGAC_KITI
                DOGA_AGAC_KITI = "agaclar" in _ik
                global BINA_ORNEK
                BINA_ORNEK = "bina" in _ik
            except Exception:
                pass
            try:
                os.remove(istek)
            except Exception:
                pass
            kip = "doga"
        if kip == "doga" and BINA_ORNEK:
            bina_ornegi(cam, np)
            log("ok bina ornegi %.0f sn" % (time.time() - t0))
            __import__("sys").stdout.flush()
            os._exit(0)
        if kip == "doga" and DOGA_AGAC_KITI:
            agac_kiti()
            log("ok agac kiti %.0f sn" % (time.time() - t0))
            sys_ = __import__("sys")
            sys_.stdout.flush()
            os._exit(0)
        if kip == "doga":
            doga_ornegi(cam, np)
            log("ok yalniz doga %.0f sn" % (time.time() - t0))
            # u325g: binlerce nesnenin tek tek silinmesi dakikalar suruyordu (Unity o sure "Blender calisiyor" diyordu);
            # gecici sahne kaydedilmez, Blender dogrudan kapanir
            import sys
            sys.stdout.flush()
            os._exit(0)
        if os.environ.get("KURYE_FORM_SADECE", "").strip().lower() == "esya":
            esyalari_ciz(_tg(), cam, np)
            log("ok yalniz esyalar %.0f sn" % (time.time() - t0))
            return
        mur = murekkep_resmi(P, P, np)
        kur_pano(mur)
        kur_klips()
        kur_damga()
        kur_damga_isik()
        gorunur(DAMGA_NESNE, False)
        gorunur(ISTAMPA_NESNE, False)
        gorunur(DAMGA_ISIK, False)
        tg = _tg()
        # 1) pano
        gorunur(KLIPS_NESNE, False)
        gorunur(PANO_NESNE, True)
        cam.location = (0.0, 0.0, 1.0)
        cam.data.ortho_scale = float(AYAR['olcek'])
        renk, isik = toon_cizim(tg, "pano", P, P, np)
        # referans isik: kagidin ortasi (duz, tam aydinlik)
        k = ust
        x0, y0, x1, y1 = [int(v * k) for v in KAGIT]
        orta = isik[y0 + 140 * k:y1 - 140 * k, x0 + 100 * k:x1 - 100 * k]
        ref = float(np.median(lum(orta[..., :3])))
        log("referans isik (kagit ortasi):", round(ref, 4))
        birlestir_yaz(renk, isik, ref, os.path.join(CIKTI, "form_pano.png"), (9, 13, 3), np)
        # 2) kiskac
        gorunur(PANO_NESNE, False)
        gorunur(KLIPS_NESNE, True)
        cam.location = (KLIPS_X, 0.0, 1.0)
        cam.data.ortho_scale = float(AYAR['olcek']) * KLIPS_W / TABAN
        renk, isik = toon_cizim(tg, "klips", int(KLIPS_W) * ust, int(KLIPS_H) * ust, np)
        birlestir_yaz(renk, isik, ref, os.path.join(CIKTI, "form_klips.png"), (6, 8, 2), np)
        # 3) lastik damga (u269): 3/4 ustten
        gorunur(KLIPS_NESNE, False)
        gorunur(DAMGA_NESNE, True)
        aci = math.radians(55.0)
        hedef = Vector((DAMGA_X, 0.0, mm(34)))
        bak = Vector((0.0, math.sin(aci), -math.cos(aci)))
        cam.location = hedef - bak * 1.0
        cam.rotation_euler = (aci, 0.0, 0.0)
        cam.data.ortho_scale = 0.112
        # u270: damga ve istampa AYRI katman (arayuz damgayi istampadan kaldirip kagida basar); ayni kamera, ust uste oturur
        gorunur(DAMGA_ISIK, True)
        gorunur(ISTAMPA_NESNE, False)
        renk, isik = toon_cizim(tg, "damga", int(DAMGA_PX) * ust, int(DAMGA_PX) * ust, np)
        birlestir_yaz(renk, isik, ref, os.path.join(CIKTI, "form_damga.png"), (5, 7, 2), np)
        gorunur(DAMGA_NESNE, False)
        gorunur(ISTAMPA_NESNE, True)
        renk, isik = toon_cizim(tg, "istampa", int(DAMGA_PX) * ust, int(DAMGA_PX) * ust, np)
        birlestir_yaz(renk, isik, ref, os.path.join(CIKTI, "form_istampa.png"), (5, 7, 2), np)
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
                for x in _MADE[k_]:
                    try:
                        tip.remove(x)
                    except Exception:
                        pass
        except Exception as e:
            log("temizlik:", e)
        log("KURULUM FORMU BITTI ->", CIKTI)


try:
    ana()
except Exception:
    log("FATAL\n" + traceback.format_exc())
    raise
