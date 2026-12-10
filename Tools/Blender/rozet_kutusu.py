# -*- coding: utf-8 -*-
"""Kurye Tycoon - Rozet kutusu (rozet panosunun 3D gorunumu; Bills Must Be Paid'in Prestige mucevher kutusundan esinli).
Unity: Kurye Tycoon > Blender menusunden calisir (Editor/BlenderCalistir.cs). Blender arka planda (-b) calisir; Text Editor'den de olur.
Sahne yardimcilari ve malzeme isimleri hud_simgeler.py'den (box, cyl, prism, torus, M...). Hepsi onceden render edilir:
oyunda gercek zamanli 3D yok, UiRozetPanosu.cs bu PNG'leri ust uste dizer.

Yerlesim TEK KAYNAKTAN: Resources/UI/RozetKutusu/yerlesim.json. Betik kutuyu (yuvalar, cekmece bolmeleri, pirinc etiket
plakalari, kapak levhasi) bu tablodaki resim koordinatlarina gore kurar; Unity ayni tabloyu okuyup rozetleri yuvalara oturtur.
Kamera kadife tepsiye ve cekmece tabanina dik bakar: bu duzlemlerde resim koordinati ile dunya koordinati dogrusal (nokta()).

Ciktilar (saydam zemin, Resources/UI/RozetKutusu/):
  kutu.png                 koyu ahsap kutu: acik kapak (bordo kadife yastik, pirinc levha), bos yuvali kadife tepsi,
                           altta acik cekmece (bolmeli, kadife tabanli). genislik x yukseklik = yerlesim.json
  rozet_<kod>.png          9 emaye kurye rozeti (yaka ignesi), simge_px kare. Kilitli hali Unity'de karartilir (siluet).
  nesne_<kod>.png          6 marka gelistirmesi nesnesi (cekmecede durur), simge_px kare.
  sahne.png                u190b: ayni kutu, ayni isikla karanlik bir odada calisma masasinin uzerinde (yesil deri altlik,
                           sicak masa lambasi isik havuzu, kenarlarda kupa, telefon, fatura, kalem, bozuk paralar). Opak, 16:9
                           (yerlesim.json > sahne). Kutu cercevesi sahnede sahne.x0/y0/y1 dikdortgenine oturur; Unity panonun
                           tum alanina "cover" serer ve rozetleri ayni donusumle yerlestirir. Varsayilan calisma bunu da uretir.
Ayar: ~/FoxCourier/hud_icons_final/rozet_kutusu/cfg.json (AYAR anahtarlari; ornek: {"kutu_isik": 1.2, "ornek_kutu": 64}).
Yalniz bir kismi: KURYE_HUD_SADECE=kutu (kutu+sahne) | sahne | rozetler | nesneler | <kod>,<kod> (virgulle).
Eksenler: x saga, z yukari, on -Y (kamera -Y'den +Y'ye bakar).

u192 (gercekci gorunum): butun malzemeler procedural (Cycles dugumleri, harici doku yok): cevizde damar / lif / gozenek ve
puruzsuz cila, kadifede sheen + yatik acida acik ton + ezik kadife lekeleri, pirinc / altinda fircalama (dairesel: anizotropik)
ve kenar asinmasi (Pointiness), rozetlerde emaye (portakal kabugu) + yuvarlak kenarli metal cerceve, seramik kupa (sir,
benek), kagit lifi, dokuma kumas, deri altlik. Masa esyalari gercek oranda (kupa, alti koseli kalem, telefon, A5 fatura,
gercek oranli paralar). Sahnede kutu kucultuldu (yerlesim.json > sahne): cevresinde Unity arayuzu icin masa payi kalir.
"""
import os

_kok = os.environ.get("KURYE_TYCOON_KOK", "")
_hud = os.path.join(_kok, "Tools", "Blender", "hud_simgeler.py") if _kok else "hud_simgeler.py"
HUD_SIMGE_KUTUPHANE = True
exec(open(_hud, encoding="utf-8").read())
OUT_DIR = os.path.join(os.path.expanduser("~"), "FoxCourier", "hud_icons_final", "rozet_kutusu")
CIKTI = os.path.join(_kok, "Resources", "UI", "RozetKutusu") if _kok else OUT_DIR
YERLESIM_YOLU = os.path.join(_kok, "Resources", "UI", "RozetKutusu", "yerlesim.json") if _kok else "yerlesim.json"

AYAR = dict(ornek_kutu=160, ornek_sahne=192, ornek_simge=96, simge_px=192, kutu_isik=1.0, lamba_isik=1.0, simge_isik=1.0,
            pozlama=0.2, sahne_pozlama=0.4, png_sikistirma=100,
            lens=50.0, sahne=6.0)

# Derinlikler (kamera -Y'de; buyuk y = uzak). Kadife tepsi yuzeyi y = 0.
Y_ON = -0.35          # govdenin on (ust) cercevesi
Y_KADIFE = 0.0        # tepsi kadifesi: yuvalar bu duzlemde
Y_ARKA = 1.6          # govdenin arkasi (gorunmez)
Y_CEK_UST = 0.35      # cekmece duvarlarinin ust kenari
Y_CEK_YUZEY = 0.95    # cekmece kadife tabani: nesneler bu duzlemde (u192: 1.15 -> 0.95, sig cekmece: bolmeler perspektifte
                      # disa kaciyor, nesneler bolmenin ortasinda durmuyordu)
Y_CEK_ALT = 1.58      # u190b: cekmece dibi masaya degecek kadar (temas golgesi)
Y_MASA = 1.6          # masa tablasinin ustu (govdenin arkasi buraya oturur)
CEK_DUVAR = 0.12
KAPAK_KALINLIK = 0.22
PIN_ORTO = 2.5        # rozet PNG'sinin genisligi (dunya birimi); rozet yaricapi 1 -> PNG'nin %80'i

YER = {}
K = D = ORAN = 1.0
EKSTRA = []           # OBJS disinda olusturulanlar (bos nesne, golge yakalayici)


def ayar_oku():
    cp = os.path.join(OUT_DIR, "cfg.json")
    if os.path.exists(cp):
        with open(cp, encoding="utf-8") as fh:
            AYAR.update(json.load(fh))


# ------------------------------------------------------------------ resim <-> dunya (kutu kamerasi)
def nokta(u, v, y):
    """Resimde (u, v) noktasinda gorunen, y derinligindeki dunya noktasi (u saga, v asagi, 0-1)."""
    t = y + D
    return Vector(((u - 0.5) * K * t, y, (0.5 - v) * K * t * ORAN))


def resimde(p):
    t = p.y + D
    return (0.5 + p.x / (K * t), 0.5 - p.z / (K * t * ORAN))


def genislik(w, y):
    return w * K * (y + D)


def yukseklik(h, y):
    return h * K * (y + D) * ORAN


def isin(u, v):
    return Vector(((u - 0.5) * K, 1.0, (0.5 - v) * K * ORAN))


def duzlem_kesis(u, v, p0, n):
    c = Vector((0.0, -D, 0.0))
    d = isin(u, v)
    t = (p0 - c).dot(n) / d.dot(n)
    return c + d * t


# ------------------------------------------------------------------ malzemeler (u192: procedural, gercekci)
# Hepsi Cycles dugumleriyle, harici doku dosyasi yok. Blender 3.x / 4.x: girdi adlari iki surumde de denenir (set_in),
# kurulamayan dugum duz renge duser (log). Doku koordinati nesnenin kendi (Object) koordinati: boy dunya biriminde,
# nesne basina rastgele kayma (Object Info > Random) ayni malzemeli parcalar birbirinin kopyasi gibi durmasin.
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
    """Dugum: tip, girdi {ad/sira: deger}, oz (dugum ozellikleri: wave_type, operation...)."""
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


def _kabartma(nt, b, yukseklik, guc, mesafe=0.02, kaplama_da=False):
    bp = _d(nt, "ShaderNodeBump", {"Strength": guc, "Distance": mesafe})
    _bag(nt, yukseklik, bp.inputs["Height"])
    _bsdf_bag(nt, b, bp.outputs["Normal"], ("Normal",))
    if kaplama_da:
        _bsdf_bag(nt, b, bp.outputs["Normal"], ("Coat Normal", "Clearcoat Normal"))
    return bp


def _ton(col, k):
    return tuple(min(1.0, c * k) for c in col)


def _asinma(nt, b, col, puruz, guc=1.0):
    """Kenar asinmasi (Cycles Pointiness): keskin kenarlar parlatilmis ve acik, oyuklar koyu (kararma). Lekeli: gurultuyle."""
    g = _d(nt, "ShaderNodeNewGeometry")
    p = g.outputs["Pointiness"]
    v = _koord(nt, (1.0, 1.0, 1.0))
    leke = _aralik(nt, _gurultu(nt, v, 9.0, 3.0, 0.6), 0.35, 0.65, 0.3, 1.0)
    kenar = _islem(nt, 'MULTIPLY', _aralik(nt, p, 0.515, 0.60, 0.0, 1.0), leke)
    kenar = _islem(nt, 'MULTIPLY', kenar, guc)
    oyuk = _islem(nt, 'MULTIPLY', _aralik(nt, p, 0.40, 0.488, 0.55, 0.0), guc)
    return kenar, oyuk


# metal: pirinc / altin. firca: 'Y' / 'Z' (o eksen cevresinde dairesel fircalama: rozet yuzu, para) | 'X' (duz cizgi) | None
def metal(renk, puruz=0.28, firca='Y', asinma=1.0):
    k = ('metal', renk, puruz, firca, asinma)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Rk_metal", renk)
    b.inputs["Roughness"].default_value = puruz
    set_in(b, ("Metallic",), 1.0)
    try:
        v = _koord(nt, (1.0, 1.0, 1.0))
        # renk: hafif lekeli ton farki, kenarda parlak, oyukta kararmis
        renk_s = _karistir(nt, _aralik(nt, _gurultu(nt, v, 3.0, 4.0, 0.55), 0.3, 0.7, 0.0, 1.0), _ton(col, 0.86), _ton(col, 1.06))
        kenar, oyuk = _asinma(nt, b, col, puruz, asinma)
        renk_s = _karistir(nt, kenar, renk_s, _ton(col, 1.22))
        renk_s = _karistir(nt, oyuk, renk_s, _ton(col, 0.38))
        _bag(nt, renk_s, b.inputs["Base Color"])
        # fircalama izleri: bir eksende uzatilmis ince gurultu (puruzlulukta ve cok hafif kabartmada)
        if firca == 'X':
            cizgi = _gurultu(nt, _koord(nt, (0.6, 90.0, 90.0), rastgele=False), 1.0, 2.0, 0.6)
        else:
            cizgi = _gurultu(nt, _koord(nt, (140.0, 140.0, 140.0), rastgele=False), 1.0, 2.0, 0.6)
        pz = _aralik(nt, cizgi, 0.3, 0.7, puruz * 0.8, puruz * 1.25)
        pz = _islem(nt, 'SUBTRACT', pz, _islem(nt, 'MULTIPLY', kenar, puruz * 0.45))
        pz = _islem(nt, 'ADD', pz, _islem(nt, 'MULTIPLY', oyuk, 0.25))
        _bag(nt, pz, b.inputs["Roughness"])
        _kabartma(nt, b, cizgi, 0.04, 0.005)
        if firca in ('Y', 'Z'):
            set_in(b, ("Anisotropic",), 0.65)
            tg = _d(nt, "ShaderNodeTangent", direction_type='RADIAL', axis=firca)
            _bsdf_bag(nt, b, tg.outputs["Tangent"], ("Tangent",))
    except Exception as e:
        log("metal dokusu kurulamadi (duz):", e)
    _MATS[k] = m
    return m


def pirinc_plaka():
    """u190b: fiyat / levha plakasi. Tam metal ayna gibi lamba yansitiyordu; yari metal saten. u192: yatay fircalanmis,
    kenarlari asinmis pirinc (metalik 0.7, puruz 0.42: yansima dagilir, butun plakalar ayni tonda kalir)."""
    k = ('plaka',)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Rk_plaka", '#B8913F')
    b.inputs["Roughness"].default_value = 0.42
    set_in(b, ("Metallic",), 0.7)
    set_in(b, ("Specular IOR Level", "Specular"), 0.35)
    try:
        cizgi = _gurultu(nt, _koord(nt, (0.5, 110.0, 110.0), rastgele=False), 1.0, 2.0, 0.6)
        kenar, oyuk = _asinma(nt, b, col, 0.42, 0.8)
        v = _koord(nt, (1.0, 1.0, 1.0))
        renk_s = _karistir(nt, _aralik(nt, _gurultu(nt, v, 4.0, 3.0, 0.5), 0.3, 0.7, 0.0, 1.0), _ton(col, 0.9), _ton(col, 1.05))
        renk_s = _karistir(nt, kenar, renk_s, _ton(col, 1.2))
        renk_s = _karistir(nt, oyuk, renk_s, _ton(col, 0.45))
        _bag(nt, renk_s, b.inputs["Base Color"])
        pz = _aralik(nt, cizgi, 0.3, 0.7, 0.36, 0.5)
        pz = _islem(nt, 'SUBTRACT', pz, _islem(nt, 'MULTIPLY', kenar, 0.15))
        _bag(nt, pz, b.inputs["Roughness"])
        _kabartma(nt, b, cizgi, 0.05, 0.004)
    except Exception as e:
        log("plaka dokusu kurulamadi (duz):", e)
    _MATS[k] = m
    return m


def kadife(renk, puruz=0.92):
    """Kadife: sheen (lif parlamasi), dik bakista koyu / yatik acida acik ton (Layer Weight), ezik kadife lekeleri ve ince
    hav dokusu (kabartma)."""
    k = ('kadife', renk, puruz)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Rk_kadife", renk)
    b.inputs["Roughness"].default_value = puruz
    set_in(b, ("Specular IOR Level", "Specular"), 0.12)
    set_in(b, ("Sheen Weight", "Sheen"), 1.0)
    set_in(b, ("Sheen Roughness",), 0.32)
    set_in(b, ("Sheen Tint",), (1.0, 0.70, 0.74, 1.0))   # 4.x'te renk; 3.x'te sayi (set_in hatayi yutar)
    try:
        v = _koord(nt, (1.0, 1.0, 1.0))
        ezik = _aralik(nt, _gurultu(nt, v, 2.6, 5.0, 0.62, 0.6), 0.3, 0.7, 0.0, 1.0)
        renk_s = _karistir(nt, ezik, _ton(col, 0.72), _ton(col, 1.12))
        lw = _d(nt, "ShaderNodeLayerWeight", {"Blend": 0.45})
        yatik = _islem(nt, 'MULTIPLY', lw.outputs["Facing"], 0.55)
        acik = (min(1.0, col[0] * 1.9 + 0.03), min(1.0, col[1] * 1.5 + 0.01), min(1.0, col[2] * 1.55 + 0.01))
        renk_s = _karistir(nt, yatik, renk_s, acik)
        _bag(nt, renk_s, b.inputs["Base Color"])
        hav = _gurultu(nt, v, 220.0, 1.0, 0.5)
        _kabartma(nt, b, _islem(nt, 'ADD', hav, _islem(nt, 'MULTIPLY', ezik, 0.4)), 0.10, 0.01)
    except Exception as e:
        log("kadife dokusu kurulamadi (duz):", e)
    _MATS[k] = m
    return m


def ahsap(koyu='#2E170C', acik='#5E3219', puruz=0.40, yon='X', olcek=1.0, cila=0.45):
    """Ceviz: duz kesim damar (uzatilmis halka dokusu, kemer desenleri), ince lif / gozenek cizgileri, tahta basina ton farki.
    Cila (coat) puruzsuz kalir, alttaki ahsap gozenekli (kabartma yalniz ahsapta). yon: damarin uzandigi yerel eksen."""
    k = ('ahsap', koyu, acik, puruz, yon, olcek, cila)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Rk_ahsap", koyu)
    b.inputs["Roughness"].default_value = puruz
    set_in(b, ("Coat Weight", "Clearcoat"), cila)
    set_in(b, ("Coat Roughness", "Clearcoat Roughness"), 0.07)
    don = {'X': (0.0, 0.0, 0.0), 'Z': (0.0, math.pi / 2, 0.0), 'Y': (0.0, 0.0, math.pi / 2)}.get(yon, (0.0, 0.0, 0.0))
    try:
        s = olcek
        v = _koord(nt, (0.10 * s, 1.0 * s, 1.0 * s), don)
        wv = _d(nt, "ShaderNodeTexWave", {"Scale": 1.6, "Distortion": 5.5, "Detail": 3.0, "Detail Scale": 1.4,
                                          "Detail Roughness": 0.6}, wave_type='RINGS', rings_direction='SPHERICAL', wave_profile='SAW')
        _bag(nt, v, wv.inputs["Vector"])
        halka = wv.outputs["Fac"]
        lifv = _koord(nt, (0.04 * s, 3.0 * s, 3.0 * s), don)
        lif = _gurultu(nt, lifv, 26.0, 4.0, 0.65)
        cr = _d(nt, "ShaderNodeValToRGB")
        el = cr.color_ramp.elements
        el[0].position, el[0].color = 0.0, (*hx(acik), 1)
        el[1].position, el[1].color = 0.78, (*_ton(hx(koyu), 1.15), 1)
        e2 = el.new(0.93)
        e2.color = (*_ton(hx(koyu), 0.7), 1)
        _bag(nt, halka, cr.inputs["Fac"])
        renk_s = _karistir(nt, _aralik(nt, lif, 0.35, 0.65, 0.0, 0.55), cr.outputs["Color"], _ton(hx(koyu), 0.6))
        tahta = _aralik(nt, _gurultu(nt, _koord(nt, (0.3 * s, 0.3 * s, 0.3 * s)), 1.0, 2.0, 0.5), 0.3, 0.7, 0.0, 1.0)
        renk_s = _karistir(nt, tahta, _karistir(nt, 1.0, renk_s, (0.85, 0.85, 0.85), 'MULTIPLY'), renk_s)
        _bag(nt, renk_s, b.inputs["Base Color"])
        pz = _aralik(nt, lif, 0.3, 0.7, puruz * 0.85, puruz * 1.3)
        _bag(nt, pz, b.inputs["Roughness"])
        yuk = _islem(nt, 'ADD', _islem(nt, 'MULTIPLY', halka, 0.5), lif)
        _kabartma(nt, b, yuk, 0.18, 0.01)
    except Exception as e:
        log("ahsap dokusu kurulamadi (duz renk):", e)
    _MATS[k] = m
    return m


def deri(renk, puruz=0.55):
    """Masa altligi derisi: hucreli tane (Voronoi) kabartmasi, hafif ton ve parlaklik farki."""
    k = ('deri', renk, puruz)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Rk_deri", renk)
    b.inputs["Roughness"].default_value = puruz
    set_in(b, ("Specular IOR Level", "Specular"), 0.4)
    set_in(b, ("Coat Weight", "Clearcoat"), 0.15)
    set_in(b, ("Coat Roughness", "Clearcoat Roughness"), 0.35)
    try:
        v = _koord(nt, (1.0, 1.0, 1.0))
        vr = _d(nt, "ShaderNodeTexVoronoi", {"Scale": 38.0, "Randomness": 1.0})
        _bag(nt, v, vr.inputs["Vector"])
        tane = vr.outputs["Distance"]
        ton = _aralik(nt, _gurultu(nt, v, 1.5, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0)
        renk_s = _karistir(nt, ton, _ton(col, 0.75), _ton(col, 1.15))
        renk_s = _karistir(nt, _aralik(nt, tane, 0.0, 0.5, 0.25, 0.0), renk_s, _ton(col, 0.6))
        _bag(nt, renk_s, b.inputs["Base Color"])
        _bag(nt, _aralik(nt, ton, 0.0, 1.0, puruz - 0.1, puruz + 0.1), b.inputs["Roughness"])
        _kabartma(nt, b, tane, 0.25, 0.01)
    except Exception as e:
        log("deri dokusu kurulamadi (duz):", e)
    _MATS[k] = m
    return m


def mine(renk, puruz=0.12, emit=0.0):
    """Emaye (yaka ignesi dolgusu): cam gibi parlak kaplama, hafif portakal kabugu dalgasi ve ton farki."""
    k = ('mine', renk, puruz, emit)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Rk_mine", renk)
    b.inputs["Roughness"].default_value = puruz
    set_in(b, ("Coat Weight", "Clearcoat"), 1.0)
    set_in(b, ("Coat Roughness", "Clearcoat Roughness"), 0.03)
    set_in(b, ("Specular IOR Level", "Specular"), 0.5)
    if emit > 0:
        set_in(b, ("Emission Color", "Emission"), (*col, 1))
        set_in(b, ("Emission Strength",), emit)
    try:
        v = _koord(nt, (1.0, 1.0, 1.0))
        renk_s = _karistir(nt, _aralik(nt, _gurultu(nt, v, 5.0, 3.0, 0.5), 0.3, 0.7, 0.0, 1.0), _ton(col, 0.9), _ton(col, 1.06))
        _bag(nt, renk_s, b.inputs["Base Color"])
        _kabartma(nt, b, _gurultu(nt, v, 26.0, 2.0, 0.5), 0.03, 0.01, kaplama_da=True)
    except Exception as e:
        log("mine dokusu kurulamadi (duz):", e)
    _MATS[k] = m
    return m


def seramik(renk, puruz=0.16, serit=None, benek=True):
    """Sirli seramik (kupa): parlak sir, ince koyu benekler (stoneware), istege bagli yatay renk seridi
    serit=(z0, z1, renk) yerel z'de."""
    k = ('seramik', renk, puruz, serit, benek)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Rk_seramik", renk)
    b.inputs["Roughness"].default_value = puruz
    set_in(b, ("Coat Weight", "Clearcoat"), 0.8)
    set_in(b, ("Coat Roughness", "Clearcoat Roughness"), 0.03)
    try:
        v = _koord(nt, (1.0, 1.0, 1.0))
        renk_s = _karistir(nt, _aralik(nt, _gurultu(nt, v, 3.0, 3.0, 0.5), 0.3, 0.7, 0.0, 1.0), _ton(col, 0.93), _ton(col, 1.03))
        if serit:
            tc = _d(nt, "ShaderNodeTexCoord")
            ay = _d(nt, "ShaderNodeSeparateXYZ")
            _bag(nt, tc.outputs["Object"], ay.inputs["Vector"])
            z = ay.outputs["Z"]
            maske = _islem(nt, 'MULTIPLY', _islem(nt, 'GREATER_THAN', z, serit[0]), _islem(nt, 'LESS_THAN', z, serit[1]))
            renk_s = _karistir(nt, maske, renk_s, hx(serit[2]))
        if benek:
            bn = _aralik(nt, _gurultu(nt, v, 70.0, 1.0, 0.5), 0.70, 0.76, 0.0, 0.55)
            renk_s = _karistir(nt, bn, renk_s, _ton(col, 0.35))
        _bag(nt, renk_s, b.inputs["Base Color"])
        _kabartma(nt, b, _gurultu(nt, v, 12.0, 2.0, 0.5), 0.02, 0.01)
    except Exception as e:
        log("seramik dokusu kurulamadi (duz):", e)
    _MATS[k] = m
    return m


def kagit(renk='#F4EFE2', puruz=0.82):
    """Kagit: lif gurultusu (ton + hafif kabartma), mat."""
    k = ('kagit', renk, puruz)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Rk_kagit", renk)
    b.inputs["Roughness"].default_value = puruz
    set_in(b, ("Specular IOR Level", "Specular"), 0.3)
    set_in(b, ("Sheen Weight", "Sheen"), 0.2)
    try:
        v = _koord(nt, (1.0, 1.0, 1.0))
        lif = _gurultu(nt, v, 90.0, 3.0, 0.6)
        renk_s = _karistir(nt, _aralik(nt, _gurultu(nt, v, 2.0, 3.0, 0.5), 0.3, 0.7, 0.0, 1.0), _ton(col, 0.93), col)
        renk_s = _karistir(nt, _aralik(nt, lif, 0.4, 0.7, 0.0, 0.25), renk_s, _ton(col, 0.85))
        _bag(nt, renk_s, b.inputs["Base Color"])
        _kabartma(nt, b, lif, 0.05, 0.005)
    except Exception as e:
        log("kagit dokusu kurulamadi (duz):", e)
    _MATS[k] = m
    return m


def plastik(renk, puruz=0.38, kaplama=0.0):
    """Plastik: hafif puruzlulukta ve tonda fark, ince doku (enjeksiyon kalibinin kumlamasi)."""
    k = ('plastik', renk, puruz, kaplama)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Rk_plastik", renk)
    b.inputs["Roughness"].default_value = puruz
    set_in(b, ("Specular IOR Level", "Specular"), 0.5)
    set_in(b, ("Coat Weight", "Clearcoat"), kaplama)
    set_in(b, ("Coat Roughness", "Clearcoat Roughness"), 0.1)
    try:
        v = _koord(nt, (1.0, 1.0, 1.0))
        g = _gurultu(nt, v, 6.0, 3.0, 0.5)
        _bag(nt, _karistir(nt, _aralik(nt, g, 0.3, 0.7, 0.0, 1.0), _ton(col, 0.92), _ton(col, 1.04)), b.inputs["Base Color"])
        _bag(nt, _aralik(nt, g, 0.3, 0.7, puruz * 0.85, puruz * 1.15), b.inputs["Roughness"])
        _kabartma(nt, b, _gurultu(nt, v, 160.0, 1.0, 0.5), 0.02, 0.004)
    except Exception as e:
        log("plastik dokusu kurulamadi (duz):", e)
    _MATS[k] = m
    return m


def kumas(renk, puruz=0.8):
    """Dokuma kumas (kurye cantasi, kayis): iki yonlu dalga carpimi orgu kabartmasi, hafif sheen."""
    k = ('kumas', renk, puruz)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Rk_kumas", renk)
    b.inputs["Roughness"].default_value = puruz
    set_in(b, ("Sheen Weight", "Sheen"), 0.5)
    set_in(b, ("Sheen Roughness",), 0.5)
    set_in(b, ("Specular IOR Level", "Specular"), 0.25)
    try:
        v = _koord(nt, (1.0, 1.0, 1.0), rastgele=False)
        w1 = _d(nt, "ShaderNodeTexWave", {"Scale": 55.0, "Distortion": 0.0}, wave_type='BANDS', bands_direction='X')
        w2 = _d(nt, "ShaderNodeTexWave", {"Scale": 55.0, "Distortion": 0.0}, wave_type='BANDS', bands_direction='Z')
        _bag(nt, v, w1.inputs["Vector"])
        _bag(nt, v, w2.inputs["Vector"])
        orgu = _islem(nt, 'MULTIPLY', w1.outputs["Fac"], w2.outputs["Fac"])
        ton = _aralik(nt, _gurultu(nt, _koord(nt, (1.0, 1.0, 1.0)), 4.0, 3.0, 0.5), 0.3, 0.7, 0.0, 1.0)
        renk_s = _karistir(nt, ton, _ton(col, 0.85), _ton(col, 1.05))
        renk_s = _karistir(nt, _islem(nt, 'MULTIPLY', orgu, 0.3), renk_s, _ton(col, 0.6))
        _bag(nt, renk_s, b.inputs["Base Color"])
        _kabartma(nt, b, orgu, 0.25, 0.006)
    except Exception as e:
        log("kumas dokusu kurulamadi (duz):", e)
    _MATS[k] = m
    return m


def ekran(renk='#0B1422', isik=0.0):
    """Telefon / tablet ekrani: siyah cam (cok parlak kaplama); isik > 0 ise ekran icerigi hafif yanar."""
    k = ('ekran', renk, isik)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Rk_ekran", renk)
    b.inputs["Roughness"].default_value = 0.25
    set_in(b, ("Specular IOR Level", "Specular"), 0.5)
    set_in(b, ("Coat Weight", "Clearcoat"), 1.0)
    set_in(b, ("Coat Roughness", "Clearcoat Roughness"), 0.02)
    if isik > 0:
        set_in(b, ("Emission Color", "Emission"), (*col, 1))
        set_in(b, ("Emission Strength",), isik)
    _MATS[k] = m
    return m


ALTIN = lambda: metal('#E8B84A', 0.24, 'Y')
ALTIN_K = lambda: metal('#A97C2A', 0.34, 'Y')
ALTIN_Z = lambda: metal('#E2B24A', 0.26, 'Z')       # para, simit (z ekseni cevresinde fircalanmis)
GUMUS = lambda: metal('#C9CED8', 0.22, 'X', 0.6)
KOMUR = lambda: mine('#1E2028', 0.2)


# ------------------------------------------------------------------ yardimcilar
def bos_nesne(ad, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(ad, None)
    SC.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    EKSTRA.append(o)
    return o


def golge_yakalayici(boy, loc, rot):
    """Yalniz golgeyi tutan duzlem (saydam PNG'de yumusak golge). Eski Blender'da yoksa atlanir."""
    me = bpy.data.meshes.new("Rk_golge")
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=boy / 2.0)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("Rk_golge", me)
    SC.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    try:
        ob.is_shadow_catcher = True
    except Exception as e:
        log("golge yakalayici yok:", e)
        ob.hide_render = True
    EKSTRA.append(ob)
    return ob


def ekstra_temizle():
    for o in list(EKSTRA):
        try:
            me = o.data if o.type == 'MESH' else None
            bpy.data.objects.remove(o, do_unlink=True)
            if me is not None and me.users == 0:
                bpy.data.meshes.remove(me)
        except Exception:
            pass
    EKSTRA.clear()


def isiklari_sil(liste):
    for lo in liste:
        try:
            bpy.data.objects.remove(lo, do_unlink=True)
        except Exception:
            pass


def daire(R=1.0, n=72):
    return [(R * math.cos(2 * math.pi * i / n), R * math.sin(2 * math.pi * i / n)) for i in range(n)]


def cokgen(R, n, a0=math.pi / 2):
    return [(R * math.cos(a0 + 2 * math.pi * i / n), R * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n)]


def tirtikli(R=1.0, dis=16, derin=0.06, n=96):
    """Gunes gibi dalgali kenar."""
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        r = R - derin * (0.5 - 0.5 * math.cos(dis * a))
        out.append((r * math.cos(a), r * math.sin(a)))
    return out


def yuvarlak_kare(R=0.94, us=4.0, n=72):
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        out.append((R * math.copysign(abs(c) ** (2.0 / us), c), R * math.copysign(abs(s) ** (2.0 / us), s)))
    return out


def kalkan(n=18):
    """Kalkan: hafif kubbeli ust kenar, sivri alt uc (saat yonunun tersine)."""
    pts = []
    for i in range(n + 1):                           # ust kenar: sagdan sola
        x = 0.86 - 1.72 * i / n
        pts.append((x, 0.74 + 0.14 * (1 - (x / 0.86) ** 2)))
    for i in range(1, n):                            # sol yan: yukaridan asagi
        t = i / n
        pts.append((-0.86 * (1 - t ** 2.4) ** 0.55, 0.74 - 1.78 * t))
    pts.append((0.0, -1.04))                         # alt uc
    for i in range(n - 1, 0, -1):                    # sag yan: asagidan yukari
        t = i / n
        pts.append((0.86 * (1 - t ** 2.4) ** 0.55, 0.74 - 1.78 * t))
    return pts


def olcekle(pts, s, dz=0.0):
    return [(x * s, z * s + dz) for x, z in pts]


def dislicark(R, r, n):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        w1, w2 = math.pi / n * 0.80, math.pi / n * 0.42
        for aa, rr in ((a - w1, r), (a - w2, R), (a + w2, R), (a + w1, r)):
            pts.append((rr * math.cos(aa), rr * math.sin(aa)))
    return pts


def kalp(s):
    pts = []
    for i in range(60):
        t = 2 * math.pi * i / 60
        x = 16 * math.sin(t) ** 3 / 17.0
        z = (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 17.0 + 0.10
        pts.append((x * s, z * s))
    return pts


def dondur_xz(x, z, a):
    """Y ekseni etrafinda a kadar donmus bir (x, z) (prism/box rot=(0, a, 0) ile ayni yon)."""
    return (x * math.cos(a) + z * math.sin(a), -x * math.sin(a) + z * math.cos(a))


# ------------------------------------------------------------------ rozetler (emaye yaka igneleri, yuz -Y'ye)
def pin_govde(dis, renk):
    """Arka metal plaka, emaye yuz, kalin altin kenar ve ince ic cizgi. Yuzun onu y ~ -0.07, kenarin onu y ~ -0.11."""
    prism(dis, 0.14, ALTIN_K(), loc=(0, 0.06, 0), bevel=0.04, seg=5)
    prism(olcekle(dis, 0.86), 0.10, mine(renk), loc=(0, -0.02, 0), bevel=0.02)
    ring_prism(dis, olcekle(dis, 0.86), 0.16, ALTIN(), loc=(0, -0.03, 0), bevel=0.045, seg=5)   # u192: yuvarlak kenarli cerceve
    ring_prism(olcekle(dis, 0.77), olcekle(dis, 0.735), 0.04, ALTIN(), loc=(0, -0.075, 0), bevel=0.012)


def rz_dakik_odeyici():
    """Dakik odeyici: mavi rozet, beyaz saat kadrani (12'yi gosteren akrep, 3'u gosteren yelkovan)."""
    pin_govde(daire(), '#2F6FD6')
    cyl(0.52, 0.08, mine('white', 0.14), (0, -0.10, 0), axis='Y', bevel=0.02)
    torus(0.54, 0.045, ALTIN(), (0, -0.13, 0), axis='Y')
    ch = KOMUR()
    for k in range(12):
        a = 2 * math.pi * k / 12
        box((0.045, 0.03, 0.10 if k % 3 == 0 else 0.055), ch, (0.43 * math.sin(a), -0.15, 0.43 * math.cos(a)), rot=(0, a, 0), bevel=0.008)
    box((0.06, 0.03, 0.30), ch, (0, -0.16, 0.13), bevel=0.012)
    box((0.36, 0.03, 0.05), ch, (0.16, -0.165, 0), bevel=0.012)
    sph(0.055, ALTIN(), (0, -0.18, 0))
    return (0.18, 0, 0)


def rz_erken_kus():
    """Erken kus: turuncu dalgali rozet, ufukta dogan altin gunes, ustunde kus."""
    pin_govde(tirtikli(), '#F08A24')
    au = ALTIN()
    prism(wedge_pts(0, 180, 0.40), 0.08, au, loc=(0, -0.12, -0.24), bevel=0.02)
    for a in range(18, 163, 24):
        ar = math.radians(a)
        box((0.06, 0.05, 0.20), au, (0.60 * math.cos(ar), -0.12, -0.24 + 0.60 * math.sin(ar)), rot=(0, math.pi / 2 - ar, 0), bevel=0.015)
    box((1.12, 0.06, 0.07), mine('cream', 0.14), (0, -0.13, -0.27), bevel=0.02)
    chain([(-0.30, -0.15, 0.44), (-0.15, -0.15, 0.54), (0.0, -0.15, 0.45), (0.15, -0.15, 0.54), (0.30, -0.15, 0.44)], 0.04, KOMUR())
    return (0.18, 0, 0)


def rz_kart_ustasi():
    """Kart ustasi: mor kalkan, yelpaze gibi acilmis uc oyun karti (ortadakinde kalp)."""
    pin_govde(kalkan(), '#7B4BD8')
    beyaz = mine('white', 0.14)
    kirmizi = mine('#C8202A', 0.12)
    for a, y, sembol in ((-0.40, -0.10, 'karo'), (0.40, -0.12, 'karo'), (0.0, -0.15, 'kalp')):
        cx, cz = 0.52 * math.sin(a), -0.52 + 0.52 * math.cos(a) + 0.10
        box((0.40, 0.04, 0.58), beyaz, (cx, y, cz), rot=(0, a, 0), bevel=0.03)
        if sembol == 'kalp':
            prism(kalp(0.15), 0.03, kirmizi, loc=(cx, y - 0.03, cz), rot=(0, a, 0), bevel=0.008)
        else:
            dx, dz = dondur_xz(0.0, 0.10, a)
            prism([(0, 0.11), (-0.08, 0), (0, -0.11), (0.08, 0)], 0.03, kirmizi, loc=(cx + dx, y - 0.03, cz + dz), rot=(0, a, 0), bevel=0.006)
    return (0.18, 0, 0)


def rz_tefecinin_dostu():
    """Tefecinin dostu: yesil-turkuaz altigen, iple bagli para kesesi ve onunde altin para."""
    pin_govde(cokgen(1.0, 6, 0.0), '#1E9E8C')
    kr = mine('#B98A52', 0.32)
    sph(0.40, kr, (-0.08, -0.15, -0.14), scale=(1.0, 0.45, 0.92))
    cyl(0.13, 0.22, kr, (-0.08, -0.15, 0.30), r2=0.22, bevel=0.03)
    torus(0.15, 0.04, ALTIN(), (-0.08, -0.15, 0.24), rz=0.035)
    cyl(0.23, 0.07, ALTIN(), (0.34, -0.25, -0.30), axis='Y', bevel=0.02)
    torus(0.17, 0.018, ALTIN_K(), (0.34, -0.29, -0.30), axis='Y')
    return (0.18, 0, 0)


def rz_sansli_zar():
    """Sansli zar: yesil yuvarlak kare, hafif egik beyaz zar (bes nokta)."""
    pin_govde(yuvarlak_kare(), '#2BA84A')
    a = 0.22
    rb((0.80, 0.30, 0.80), mine('white', 0.1), (0, -0.12, 0), rot=(0, a, 0), r=0.12)
    nk = mine('#B0222A', 0.12)
    for px, pz in ((0, 0), (-0.21, 0.21), (0.21, 0.21), (-0.21, -0.21), (0.21, -0.21)):
        x, z = dondur_xz(px, pz, a)
        sph(0.07, nk, (x, -0.275, z), scale=(1, 0.45, 1))
    return (0.18, 0, 0)


def rz_vip_agi():
    """VIP agi: lacivert sekiz koseli yildiz rozet, altin tac ve yakut."""
    pin_govde(star_pts(1.0, 0.82, n=8), '#1E2340')
    au = ALTIN()
    tac = [(-0.48, -0.26), (0.48, -0.26), (0.54, 0.24), (0.27, 0.02), (0.0, 0.36), (-0.27, 0.02), (-0.54, 0.24)]
    prism(tac, 0.10, au, loc=(0, -0.13, 0.0), bevel=0.025)
    box((1.04, 0.12, 0.13), au, (0, -0.14, -0.30), bevel=0.03)
    for x, z in ((-0.54, 0.26), (0.0, 0.38), (0.54, 0.26)):
        sph(0.065, au, (x, -0.15, z))
    sph(0.075, mine('#C0101E', 0.04), (0, -0.22, -0.30), scale=(1, 0.6, 1))
    for x in (-0.32, 0.32):
        sph(0.05, mine('#1F5FD0', 0.04), (x, -0.21, -0.30), scale=(1, 0.6, 1))
    return (0.18, 0, 0)


def rz_altin_dokunus():
    """Altin dokunus: kirmizi rozet, kurdeleli altin paket ve pariltilar."""
    pin_govde(daire(), '#C8323A')
    rb((0.78, 0.36, 0.62), ALTIN(), (0, -0.14, -0.08), r=0.08)
    kr = mine('cream', 0.14)
    box((0.12, 0.39, 0.64), kr, (0, -0.14, -0.08), bevel=0.015)
    box((0.80, 0.39, 0.12), kr, (0, -0.14, -0.08), bevel=0.015)
    for sx in (-1, 1):
        torus(0.10, 0.035, kr, (0.10 * sx, -0.14, 0.30), axis='Y', rz=0.03)
    bz = mine('white', 0.1, 0.35)
    for x, z, s in ((0.50, 0.40, 0.15), (-0.50, 0.34, 0.11), (0.42, -0.50, 0.09)):
        prism(star_pts(s, s * 0.28, n=4), 0.05, bz, loc=(x, -0.14, z), bevel=0.01)
    return (0.18, 0, 0)


def rz_saglam_temel():
    """Saglam temel: arduvaz sekizgen, piramit gibi dizilmis tuglalar ve beton temel."""
    pin_govde(cokgen(1.0, 8, math.pi / 8), '#5B6B85')
    tg = mine('#B85A34', 0.42)
    box((1.04, 0.16, 0.10), mine('#A9AFB8', 0.45), (0, -0.12, -0.46), bevel=0.02)
    for z, xs in ((-0.30, (-0.38, 0.0, 0.38)), (-0.08, (-0.19, 0.19)), (0.14, (0.0,))):
        for x in xs:
            box((0.34, 0.16, 0.19), tg, (x, -0.12, z), bevel=0.025)
    return (0.18, 0, 0)


def rz_hizli_ogrenen():
    """Hizli ogrenen: gece mavisi rozet, altin simsek ve kucuk yildizlar."""
    pin_govde(daire(), '#22305E')
    simsek = [(0.10, 0.64), (-0.34, -0.02), (-0.03, -0.02), (-0.15, -0.64), (0.36, 0.10), (0.04, 0.10)]
    prism(simsek, 0.12, ALTIN(), loc=(0, -0.13, 0), bevel=0.03)
    kr = mine('cream', 0.12, 0.25)
    for x, z, s in ((-0.44, 0.38, 0.10), (0.46, 0.40, 0.08), (0.40, -0.42, 0.07)):
        prism(star_pts(s, s * 0.45), 0.05, kr, loc=(x, -0.12, z), bevel=0.01)
    return (0.18, 0, 0)


# ------------------------------------------------------------------ u192: ortak gercekci parcalar
def yuvarlak_dikdortgen(w, h, r, n=8):
    """XZ duzleminde w x h, kose yaricapi r olan dikdortgen (saat yonunun tersine)."""
    r = min(r, w / 2 - 1e-4, h / 2 - 1e-4)
    pts = []
    for cx, cz, a0 in ((w / 2 - r, h / 2 - r, 0.0), (-w / 2 + r, h / 2 - r, 90.0), (-w / 2 + r, -h / 2 + r, 180.0), (w / 2 - r, -h / 2 + r, 270.0)):
        for i in range(n + 1):
            a = math.radians(a0 + 90.0 * i / n)
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return pts


def duz_levha(w, h, r, d, mat, loc, rot_z=0.0, bevel=0.01):
    """Masada yatan yuvarlak koseli levha (telefon, tablet, ekran): w (x) x h (y), kalinlik d (z), alt yuzu loc z'de."""
    return prism(yuvarlak_dikdortgen(w, h, r), d, mat, loc=(loc[0], loc[1], loc[2] + d / 2), rot=(math.pi / 2, 0.0, rot_z), bevel=bevel)


def madeni_para(r, t, mat, loc=(0, 0, 0), rot=(0, 0, 0), kabartma=True):
    """Gercek oranli para (yaricap / kalinlik ~ 6): kalkik kenar, cukur yuz, ortada kabartma yildiz. loc alt yuzun merkezi."""
    k = t * 0.25
    prof = [(0.0, t - k), (r * 0.80, t - k), (r * 0.84, t), (r * 0.97, t), (r, t * 0.82), (r, t * 0.18), (r * 0.97, 0.0), (0.0, 0.0)]
    ob = lathe(prof, mat, loc, rot, sub=0, bevel=0.0, segs=56)
    _keskin(ob, 35.0)
    if kabartma:
        y = prism(star_pts(r * 0.42, r * 0.19, n=5), k * 0.9, mat, loc=(0, 0, t - k + k * 0.45), rot=(math.pi / 2, 0, 0), bevel=k * 0.3)
        y.parent = ob
        y.location = (0.0, 0.0, t - k + k * 0.45)
    return ob


def para_destesi(x, y, n, r, t, mat, z0=0.0, sapma=0.012):
    for i in range(n):
        madeni_para(r, t, mat, (x + sapma * math.sin(i * 2.3), y + sapma * math.cos(i * 1.7), z0 + i * t * 1.02),
                    (0.0, 0.0, i * 0.9), kabartma=(i == n - 1))


# ------------------------------------------------------------------ marka gelistirmesi nesneleri (z yukari, on -Y)
def ns_sermaye():
    """Sermaye: uc gercek oranli altin para kulesi ve onunde kagit bantli banknot destesi (sayfa sayfa)."""
    au = ALTIN_Z()
    for x, y, n in ((-0.48, 0.10, 11), (0.04, 0.28, 16), (0.52, -0.02, 7)):
        para_destesi(x, y, n, 0.32, 0.055, au, z0=-0.72)
    yesil = kagit('#5E9B66', 0.7)
    for i in range(5):
        box((0.96, 0.46, 0.045), yesil, (-0.06 + 0.012 * math.sin(i * 2.1), -0.52 + 0.01 * i, -0.76 + i * 0.047), rot=(0, 0, 0.12 + 0.015 * math.sin(i)), bevel=0.012)
    box((0.18, 0.48, 0.25), kagit('#EFE4C8', 0.6), (-0.06, -0.52, -0.66), rot=(0, 0, 0.12), bevel=0.015)
    return (-0.06, 0.0, 0.22)


def ns_taninmis_marka():
    """Taninmis marka: turuncu plastik megafon (agiz dudagi, kauçuk sap, tetik), ses dalgalari."""
    tur = plastik('#E8731C', 0.34, 0.2)
    cyl(0.24, 1.20, tur, (0.15, 0, 0.18), axis='X', r2=0.78, bevel=0.05, segs=64)
    torus(0.76, 0.07, plastik('#F59A45', 0.3, 0.2), (0.76, 0, 0.18), axis='X', seg=64)
    cyl(0.74, 0.04, plastik('#2A2C33', 0.6), (0.73, 0, 0.18), axis='X', bevel=0.01, segs=64)   # ic: koyu hoparlor izgarasi
    cyl(0.28, 0.22, plastik('#ECE8E0', 0.45), (-0.52, 0, 0.18), axis='X', bevel=0.06)
    lastik = plastik('#1C1D22', 0.75)
    box((0.20, 0.22, 0.62), lastik, (-0.18, 0, -0.38), rot=(0, 0.25, 0), bevel=0.07, seg=5)
    box((0.08, 0.10, 0.20), plastik('#B33A1A', 0.4), (-0.02, 0, -0.18), rot=(0, 0.25, 0), bevel=0.03)   # tetik
    for i, z in enumerate((0.70, 0.18, -0.34)):
        box((0.26, 0.08, 0.08), ALTIN(), (1.18, -0.05, z), rot=(0, (0.5 - i * 0.5), 0), bevel=0.035)
    return (-0.10, 0.0, 0.30)


def ns_kurye_agi():
    """Kurye agi: dokuma kumas termal kurye cantasi (fermuar, reflektor serit, dokuma kayislar), ustunde harita ignesi."""
    kr, krd = kumas('#C8392B'), kumas('#8E2219')
    rb((1.20, 0.90, 1.08), kr, (0, 0, -0.30), r=0.14)
    box((1.24, 0.94, 0.07), krd, (0, 0, 0.12), bevel=0.03)
    box((1.10, 0.03, 0.025), metal('#3A3C42', 0.35, 'X', 0.3), (0, -0.465, 0.07), bevel=0.008)   # fermuar
    box((1.00, 0.04, 0.10), metal('#D8DDE3', 0.3, 'X', 0.2), (0, -0.46, -0.40), bevel=0.015)       # reflektor
    for x in (-0.36, 0.36):
        box((0.14, 0.10, 0.80), kumas('#1E1F24', 0.85), (x, 0.48, -0.30), bevel=0.03)
    rd = plastik('#E0322A', 0.28, 0.3)
    cyl(0.001, 0.34, rd, (0.10, -0.05, 0.42), r2=0.20, bevel=0.0)
    sph(0.22, rd, (0.10, -0.05, 0.66))
    sph(0.08, plastik('white', 0.3), (0.10, -0.25, 0.68))
    return (-0.08, 0.0, 0.30)


def ns_pazarlik_gucu():
    """Pazarlik gucu: ceviz tokmak ve ses takozu (fircalanmis pirinc bilezikli)."""
    ah = ahsap('#5A2E14', '#9A5A2C', 0.38, 'X', 2.5, 0.5)
    ahk = ahsap('#2E170C', '#5E3219', 0.42, 'X', 2.5, 0.45)
    cyl(0.56, 0.18, ahk, (0.20, 0, -0.80), bevel=0.05)
    torus(0.50, 0.025, ALTIN_Z(), (0.20, 0, -0.71), rz=0.02)
    bas_m = Vector((0.0, 0.0, 0.10))
    sap = Vector((-0.42, 0.0, -1.0)).normalized()
    eks = Vector((1.0, 0.0, -0.42)).normalized()
    rot = eks.to_track_quat('Z', 'Y').to_euler()
    cyl(0.26, 0.92, ah, tuple(bas_m), rot=tuple(rot), bevel=0.06)
    for s_ in (-0.30, 0.30):
        p = bas_m + eks * s_
        torus(0.265, 0.03, ALTIN_Z(), tuple(p), rot=tuple(rot))
    capsule(tuple(bas_m), tuple(bas_m + sap * 0.95), 0.07, ah)
    return (-0.08, 0.0, 0.35)


def ns_deneyimli_yonetim():
    """Deneyimli yonetim: sunta pano (clipboard), kagit, celik kiskac, mürekkeple uc yesil tik."""
    rb((1.20, 0.10, 1.60), ahsap('#6E4524', '#9A6A3A', 0.5, 'Z', 3.0, 0.1), (0, 0, 0), r=0.06, sub=0)
    box((1.00, 0.04, 1.32), kagit('#F6F2E8'), (0, -0.07, -0.07), bevel=0.008)
    box((0.50, 0.14, 0.20), GUMUS(), (0, -0.07, 0.78), bevel=0.04)
    cyl(0.05, 0.56, GUMUS(), (0, -0.15, 0.70), axis='X', bevel=0.01)
    gr, gl = mine('#2E9A4A', 0.3), plastik('#7C8494', 0.6)
    for z in (0.34, -0.06, -0.46):
        chain([(-0.36, -0.11, z + 0.02), (-0.28, -0.11, z - 0.07), (-0.13, -0.11, z + 0.12)], 0.035, gr)
        box((0.44, 0.02, 0.05), gl, (0.17, -0.095, z), bevel=0.01)
    return (0.10, 0.0, 0.32)


def ns_hazir_sistemler():
    """Hazir sistemler: aluminyum govdeli tablet, siyah cam cerceve, yanan ekranda altin disli ve yesil cubuklar."""
    box((1.56, 0.12, 1.08), metal('#9EA3AB', 0.32, 'X', 0.4), (0, 0, 0), bevel=0.09, seg=6)
    box((1.50, 0.04, 1.02), ekran('#07090D'), (0, -0.05, 0), bevel=0.04)
    box((1.36, 0.02, 0.88), ekran('#1E73B8', 0.6), (0, -0.07, 0), bevel=0.01)
    ring_prism(dislicark(0.30, 0.24, 8), daire(0.10, 32), 0.08, ALTIN(), loc=(-0.24, -0.11, 0.02), bevel=0.015)
    gr = mine('#3CCB5A', 0.2, 0.25)
    for i, h in enumerate((0.22, 0.36, 0.50)):
        box((0.11, 0.04, h), gr, (0.26 + i * 0.16, -0.10, -0.30 + h / 2), bevel=0.012)
    return (0.22, 0.0, 0.28)


ROZETLER = {"dakik_odeyici": rz_dakik_odeyici, "erken_kus": rz_erken_kus, "kart_ustasi": rz_kart_ustasi,
            "tefecinin_dostu": rz_tefecinin_dostu, "sansli_zar": rz_sansli_zar, "vip_agi": rz_vip_agi,
            "altin_dokunus": rz_altin_dokunus, "saglam_temel": rz_saglam_temel, "hizli_ogrenen": rz_hizli_ogrenen}
NESNELER = {"sermaye": ns_sermaye, "taninmis_marka": ns_taninmis_marka, "kurye_agi": ns_kurye_agi,
            "pazarlik_gucu": ns_pazarlik_gucu, "deneyimli_yonetim": ns_deneyimli_yonetim, "hazir_sistemler": ns_hazir_sistemler}


# ------------------------------------------------------------------ kutu
def etiket_plakasi(u, v, y_on, w, h, mat, kenar, vida=True):
    """Pirinc fiyat / ad plakasi; on yuzu y_on'da, resimde (u, v) merkezli w x h (oran). u192: iki ucunda vida basi
    (Unity'deki koyu fiyat hapi plakanin ortasinda, vidalar disinda kalir)."""
    p = nokta(u, v, y_on)
    W, H = genislik(w, y_on), yukseklik(h, y_on)
    box((W + 0.035, 0.03, H + 0.035), kenar, (p.x, y_on + 0.03, p.z), bevel=0.012)
    box((W, 0.03, H), mat, (p.x, y_on + 0.015, p.z), bevel=0.01)
    if vida:
        r = min(0.018, H * 0.22)
        for sx in (-1, 1):
            vida_basi(p.x + sx * (W / 2 - 2.2 * r), y_on - 0.001, p.z, r, kenar)


def vida_basi(x, y, z, r, mat):
    """Yassi yuvarlak vida basi ve yarigi (yuzu -Y'ye)."""
    sph(r, mat, (x, y, z), scale=(1, 0.45, 1))
    box((r * 1.5, 0.01, r * 0.28), KOMUR(), (x, y - r * 0.42, z), rot=(0, 0.6, 0), bevel=0.0)


def kutu_ciz():
    Lk, Lt, Lc = YER['kutu'], YER['tepsi'], YER['cekmece']
    eb = YER['etiketBoy']
    # u192: ahsap damari parcanin uzun ekseninde (yatay cubuk X, dikey cubuk Z); koyu ahsap (cekmece ici, bolmeler) daha mat
    AH = {'X': ahsap(yon='X'), 'Z': ahsap(yon='Z')}
    AHK = {'X': ahsap('#1E0F07', '#3C2010', 0.5, 'X', 1.0, 0.2), 'Z': ahsap('#1E0F07', '#3C2010', 0.5, 'Z', 1.0, 0.2),
           'Y': ahsap('#1E0F07', '#3C2010', 0.5, 'Y', 1.0, 0.2)}
    ah, ahk = AH['X'], AHK['X']
    kd, kdk = kadife('#6A1426'), kadife('#3E0A16')
    pr, prk = metal('#D6AE5C', 0.26, 'X'), metal('#8E6C2E', 0.36, 'X')
    plk = pirinc_plaka()   # u190b: fiyat ve levha plakalari: saten pirinc (ayna gibi isik yansitmasin, hepsi esit parlak)

    def cubuk(x0, x1, z0, z1, mat=None, y0=Y_ON, y1=Y_ARKA, bevel=0.05, koyu=False):
        if mat is None:   # damar yonu: en uzun kenar
            dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
            yon = 'X' if dx >= max(dy, dz) else ('Z' if dz >= dy else 'Y')
            mat = (AHK if koyu else AH).get(yon, ahk if koyu else ah)
        return box((x1 - x0, y1 - y0, z1 - z0), mat, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), bevel=bevel)

    a, b = nokta(Lk['x0'], Lk['y0'], Y_ON), nokta(Lk['x1'], Lk['y1'], Y_ON)
    X0, X1, Z1, Z0 = a.x, b.x, a.z, b.z
    a, b = nokta(Lt['x0'], Lt['y0'], Y_ON), nokta(Lt['x1'], Lt['y1'], Y_ON)
    Xi0, Xi1, Zi1, Zi0 = a.x, b.x, a.z, b.z

    # gövde: tepsinin çevresinde dört kalın çerçeve
    cubuk(X0, X1, Zi1, Z1)
    cubuk(X0, X1, Z0, Zi0)
    cubuk(X0, Xi0, Zi0, Zi1)
    cubuk(Xi1, X1, Zi0, Zi1)
    # kadife tepsi
    box((Xi1 - Xi0 + 0.12, 0.30, Zi1 - Zi0 + 0.12), kd, ((Xi0 + Xi1) / 2, Y_KADIFE + 0.15, (Zi0 + Zi1) / 2), bevel=0.02)
    # çerçevenin iç kenarında ince pirinç çıta, dış köşelerde pirinç köşebent
    t = 0.035
    for x0, x1, z0, z1 in ((Xi0, Xi1, Zi1 - t, Zi1), (Xi0, Xi1, Zi0, Zi0 + t), (Xi0, Xi0 + t, Zi0, Zi1), (Xi1 - t, Xi1, Zi0, Zi1)):
        cubuk(x0, x1, z0, z1, pr, Y_ON - 0.012, Y_ON + 0.02, 0.008)
    c = 0.24
    for x, z in ((X0, Z1), (X1, Z1), (X0, Z0), (X1, Z0)):
        sx = 1 if x == X0 else -1
        sz = -1 if z == Z1 else 1
        box((c, 0.03, c), pr, (x + sx * c / 2, Y_ON - 0.012, z + sz * c / 2), bevel=0.014)
        for dx, dz in ((0.055, 0.12), (0.12, 0.055)):   # u192: köşebent vidaları
            vida_basi(x + sx * dx, Y_ON - 0.03, z + sz * dz, 0.018, prk)
    for sx in (-1, 1):   # u192: menteşe: üç boğum, aralarında ince yarık, iki ucunda pim başı
        mx = sx * (X1 - X0) * 0.32
        for i in (-1, 0, 1):
            cyl(0.07, 0.13, pr, (mx + i * 0.142, Y_ON + 0.02, Z1 + 0.02), axis='X', bevel=0.02)
        for ux in (-1, 1):
            sph(0.035, prk, (mx + ux * 0.215, Y_ON + 0.02, Z1 + 0.02), scale=(0.5, 1, 1))

    # rozet yuvaları: kadife yastık halkası, ince pirinç halka, koyu kadife çukur; altında fiyat plakası
    rp = 0.40 * YER['rozetBoy'] * genislik(1.0, Y_KADIFE)
    for r in YER['rozetler']:
        p = nokta(r['x'], r['y'], Y_KADIFE)
        torus(rp + 0.05, 0.055, kd, (p.x, Y_KADIFE - 0.005, p.z), axis='Y')
        torus(rp + 0.006, 0.016, pr, (p.x, Y_KADIFE - 0.012, p.z), axis='Y')
        cyl(rp, 0.04, kdk, (p.x, Y_KADIFE + 0.005, p.z), axis='Y', bevel=0.01)
        etiket_plakasi(r['x'], r['y'] + YER['etiketDy'], Y_KADIFE - 0.03, eb['w'], eb['h'], plk, prk)
    lv = YER['levhaCekmece']
    etiket_plakasi(lv['x'], lv['y'], Y_ON - 0.03, lv['w'], lv['h'], plk, prk)

    # çekmece: gövdenin altından çekilmiş, bölmeli, kadife tabanlı
    a, b = nokta(Lc['x0'], Lc['y0'], Y_CEK_UST), nokta(Lc['x1'], Lc['y1'], Y_CEK_UST)
    Xd0, Xd1, Zd0 = a.x, b.x, b.z
    Zd1 = max(a.z, Z0 + 0.40)        # arka ucu gövdenin altında kalır
    w = CEK_DUVAR
    cubuk(Xd0, Xd1, Zd0, Zd0 + w, None, Y_CEK_UST, Y_CEK_ALT, 0.035)
    cubuk(Xd0, Xd0 + w, Zd0 + w, Zd1, None, Y_CEK_UST, Y_CEK_ALT, 0.035)
    cubuk(Xd1 - w, Xd1, Zd0 + w, Zd1, None, Y_CEK_UST, Y_CEK_ALT, 0.035)
    cubuk(Xd0 + w, Xd1 - w, Zd1 - w, Zd1, None, Y_CEK_UST, Y_CEK_ALT, 0.035)
    cubuk(Xd0 + w, Xd1 - w, Zd0 + w, Zd1 - w, ahk, Y_CEK_YUZEY + 0.05, Y_CEK_ALT, 0.01)
    box((Xd1 - Xd0 - 2 * w, 0.05, Zd1 - Zd0 - 2 * w), kd, ((Xd0 + Xd1) / 2, Y_CEK_YUZEY + 0.025, (Zd0 + Zd1) / 2), bevel=0.012)
    # tutamak (u192): ön duvarın üst kenarında, iki ayaklı yuvarlak pirinç çubuk (eski düz plaka resmin altında kesik görünüyordu)
    tx, tz = (Xd0 + Xd1) / 2, Zd0 + w / 2
    capsule((tx - 0.24, Y_CEK_UST - 0.075, tz), (tx + 0.24, Y_CEK_UST - 0.075, tz), 0.026, pr)
    for sx in (-1, 1):
        cyl(0.03, 0.07, prk, (tx + sx * 0.24, Y_CEK_UST - 0.035, tz), axis='Y', bevel=0.01)
    # bölmeler: resimde iki nesnenin ortasına, bölmenin üst kenarı ile taban arasındaki derinlikte (perspektifte üst kenar
    # dışa, taban içe kayar; ikisinin ortası nesnelerin ortasına denk gelir)
    us = [n['x'] for n in YER['nesneler']]
    y_bolme = (Y_CEK_UST + 0.12 + Y_CEK_YUZEY) / 2
    for i in range(len(us) - 1):
        x = nokta((us[i] + us[i + 1]) / 2, 0.8, y_bolme).x
        cubuk(x - 0.025, x + 0.025, Zd0 + w, Zd1 - w, AHK['Z'], Y_CEK_UST + 0.12, Y_CEK_YUZEY, 0.012)
    for n in YER['nesneler']:
        etiket_plakasi(n['x'], n['y'] + YER['nesneEtiketDy'], Y_CEK_YUZEY - 0.03, eb['w'], eb['h'], plk, prk)

    # kapak: gövdenin üst kenarındaki menteşeden açık, iç yüzü kameraya; uzak kenarı resimde kapakUcu'nda
    Lb, Lu, tk = X1 - X0, Z1 - Z0, KAPAK_KALINLIK
    H = Vector((0.0, Y_ON, Z1))

    def yerel(p, th):
        return H + Vector((p[0], p[1] * math.cos(th) + p[2] * math.sin(th), -p[1] * math.sin(th) + p[2] * math.cos(th)))

    def uc_v(th):
        return min(resimde(yerel((sx * Lb / 2, ly, Lu), th))[1] for sx in (-1, 1) for ly in (0.0, tk))

    lo, hi = math.radians(5), math.radians(89)
    for _ in range(40):
        mid = (lo + hi) / 2
        if uc_v(mid) < YER['kapakUcu']:
            lo = mid
        else:
            hi = mid
    th = (lo + hi) / 2
    log("kapak acisi %.1f derece (dikeyden geriye)" % math.degrees(th))
    kapak = bos_nesne("Rk_kapak", tuple(H), (-th, 0, 0))

    def kapaga(ob):
        ob.parent = kapak
        return ob

    kapaga(box((Lb, tk, Lu), ah, (0, tk / 2, Lu / 2), bevel=0.05))
    m = 0.26
    kapaga(rb((Lb - 2 * m, 0.14, Lu - 2 * m), kd, (0, -0.03, Lu / 2), r=0.06, sub=1))
    for x0, x1, z0, z1 in ((-Lb / 2 + m - 0.05, Lb / 2 - m + 0.05, Lu - m, Lu - m + 0.05),
                           (-Lb / 2 + m - 0.05, Lb / 2 - m + 0.05, m - 0.05, m),
                           (-Lb / 2 + m - 0.05, -Lb / 2 + m, m, Lu - m),
                           (Lb / 2 - m, Lb / 2 - m + 0.05, m, Lu - m)):
        kapaga(box((x1 - x0, 0.04, z1 - z0), pr, ((x0 + x1) / 2, -0.01, (z0 + z1) / 2), bevel=0.01))

    lk = YER['levhaKapak']
    n = Vector((0.0, -math.cos(th), math.sin(th)))
    e = Vector((0.0, math.sin(th), math.cos(th)))
    p0 = yerel((0.0, -0.10, 0.0), th)

    def kesis(u, v):
        q = duzlem_kesis(u, v, p0, n)
        return q.x, (q - H).dot(e)

    cx, cz = kesis(lk['x'], lk['y'])
    xa, _ = kesis(lk['x'] - lk['w'] / 2, lk['y'])
    xb, _ = kesis(lk['x'] + lk['w'] / 2, lk['y'])
    _, za = kesis(lk['x'], lk['y'] - lk['h'] / 2)
    _, zb = kesis(lk['x'], lk['y'] + lk['h'] / 2)
    pw, ph = abs(xb - xa), abs(za - zb)
    kapaga(box((pw + 0.06, 0.03, ph + 0.06), prk, (cx, -0.105, cz), bevel=0.012))
    kapaga(box((pw, 0.03, ph), plk, (cx, -0.12, cz), bevel=0.01))
    for sx in (-1, 1):
        for sz in (-1, 1):
            kapaga(sph(0.018, prk, (cx + sx * (pw / 2 - 0.04), -0.137, cz + sz * (ph / 2 - 0.03)), scale=(1, 0.5, 1)))
    # kapitone düğmeler (levhanın çevresi boş kalır)
    for j, z in enumerate((m + 0.22, Lu - m - 0.22)):
        for i in range(7):
            x = -Lb / 2 + m + (Lb - 2 * m) * (i + 0.5) / 7
            if abs(x - cx) < pw / 2 + 0.25 and abs(z - cz) < ph / 2 + 0.25:
                continue
            kapaga(sph(0.045, kdk, (x, -0.10, z), scale=(1, 0.5, 1)))

    # denetim: yuvalar ve nesneler görünen kadife alanında mı?
    a, b = nokta(Lt['x0'], Lt['y0'], Y_ON), nokta(Lt['x1'], Lt['y1'], Y_ON)
    ua, va = resimde(Vector((a.x, Y_KADIFE, a.z)))
    ub, vb = resimde(Vector((b.x, Y_KADIFE, b.z)))
    log("tepsi kadifesi resimde u %.3f-%.3f v %.3f-%.3f" % (ua, ub, va, vb))
    yr = YER['rozetBoy'] * 0.5
    for r in YER['rozetler']:
        if not (ua < r['x'] - yr and r['x'] + yr < ub and va < r['y'] - yr / ORAN and r['y'] + YER['etiketDy'] < vb):
            log("UYARI: yuva tepsinin kenarina tasiyor:", r['kod'])
    ua, _ = resimde(Vector((Xd0 + w, Y_CEK_YUZEY, 0.0)))
    ub, vb = resimde(Vector((Xd1 - w, Y_CEK_YUZEY, Zd0 + w)))
    log("cekmece tabani resimde u %.3f-%.3f, alt v %.3f" % (ua, ub, vb))
    for n_ in YER['nesneler']:
        if not (ua < n_['x'] - YER['nesneBoy'] / 2 and n_['x'] + YER['nesneBoy'] / 2 < ub and n_['y'] + YER['nesneEtiketDy'] < vb):
            log("UYARI: nesne cekmecenin kenarina tasiyor:", n_['kod'])

    # u190b: arkadaki golge yakalayici kaldirildi (saydam kutu.png'de zeminden acik bir dikdortgen birakiyordu);
    # kutu artik sahne.png'de masaya oturur, golgesi masaya duser.



# ------------------------------------------------------------------ u190b: sahne (karanlik oda, calisma masasi, lamba)
def sahne_kamera():
    """sahne.png kamerasi: kutu kamerasiyla ayni yer ve yon, yalniz daha genis (lens) ve kaydirilmis (shift). Boylece kutu.png'nin
    cercevesi sahne.png'de yerlesim.json > sahne'deki dikdortgene birebir oturur (genislik oranindan hesaplanir, x1 bilgi icin)."""
    sh = YER.get('sahne') or {}
    sw, shh = int(sh.get('genislik', 1920)), int(sh.get('yukseklik', 1080))
    x0, y0, y1 = float(sh.get('x0', 0.128)), float(sh.get('y0', 0.10)), float(sh.get('y1', 0.93))
    tkw, tkh = K, K * ORAN                       # kutu cercevesinin tanjant genisligi / yuksekligi
    th = tkh / (y1 - y0)
    tw = th * sw / shh
    sol, ust = -tkw / 2 - x0 * tw, tkh / 2 + y0 * th
    log("sahne: kutu cercevesi x %.4f-%.4f (json x1 %.4f)" % (x0, x0 + tkw / tw, float(sh.get('x1', -1))))
    return dict(Sw=sw, Sh=shh, Tw=tw, Th=th, sol=sol, ust=ust, lens=36.0 / tw, shx=(sol + tw / 2) / tw, shy=(ust - th / 2) / tw)


def snokta(S, u, v, y):
    """sahne.png'de (u, v) noktasinda gorunen, y derinligindeki dunya noktasi."""
    t = y + D
    return Vector(((S['sol'] + u * S['Tw']) * t, y, (S['ust'] - v * S['Th']) * t))


def masaya(S, u, v, aci, fn, yukseklik=0.0):
    """Masaya bir nesne koy: fn() yerel z-yukari ciziminde (z = 0 masa ustu), masanin normali kameraya (-Y). aci resim
    duzleminde donus (yerel +x: aci = 0 saga, pi/2 asagi, -pi/2 yukari). yukseklik: baska bir esyanin ustunde (fatura)."""
    global ROOT
    p = snokta(S, u, v, Y_MASA)
    ROOT = bos_nesne("Rk_masa_nesne", (p.x, Y_MASA - yukseklik, p.z), (math.pi / 2, aci, 0))
    try:
        fn()
    finally:
        ROOT = None


def _keskin(ob, aci=40.0):
    """Duz golgelemede keskin kenarlar (yumusak golgeleme yuzeyler arasinda kirli gecis yapmasin). Blender surumune gore."""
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


# Masa esyalari gercek olcude: kutu ~35 cm (5.4 birim) -> 1 birim ~ 6.5 cm.
def ms_kupa():
    """Kahve kupasi (8 cm cap, 9.5 cm boy): ici bos, sirli benekli seramik, turuncu serit, yassi kulp; icinde kahve ve
    kenarinda kopuk halkasi."""
    sr = seramik('#ECE6D8', 0.14, serit=(0.62, 0.84, '#E8731C'))
    prof = [(0.0, 0.16), (0.46, 0.17), (0.54, 0.26), (0.555, 1.36), (0.57, 1.44), (0.60, 1.45), (0.62, 1.38),
            (0.62, 0.14), (0.60, 0.04), (0.56, 0.0), (0.0, 0.0)]
    lathe(prof, sr, (0, 0, 0), sub=1, segs=72)
    cyl(0.548, 0.02, mine('#2B160A', 0.05), (0, 0, 1.17), bevel=0.0, segs=72)
    torus(0.515, 0.03, plastik('#A87E52', 0.55), (0, 0, 1.18), rz=0.01, seg=72)
    torus(0.31, 0.085, sr, (0.86, 0, 0.80), axis='Y', rz=0.06, seg=40)


def ms_kalem():
    """Kullanilmis kursun kalem (14 cm, 7 mm alti koseli): sari cilali govde, acilmis ahsap uc ve grafit, aluminyum
    yuksuk ve silgi. Bir duz yuzu masada."""
    L, R = 1.75, 0.056
    zc = R * 0.866
    prism(cokgen(R, 6, 0.0), L, plastik('#F2B705', 0.3, 0.7), loc=(0.0, 0.0, zc), rot=(0, 0, math.pi / 2), bevel=0.005)
    cyl(R * 0.93, 0.28, ahsap('#C89A6A', '#E3C29A', 0.6, 'X', 6.0, 0.0), (L / 2 + 0.14, 0, zc), axis='X', r2=0.02, bevel=0.0, segs=24)
    cyl(0.021, 0.06, metal('#3B3B40', 0.45, None, 0.0), (L / 2 + 0.31, 0, zc), axis='X', r2=0.003, bevel=0.0, segs=16)
    al = metal('#C9CDD3', 0.3, 'X', 0.5)
    cyl(R * 1.02, 0.17, al, (-L / 2 - 0.085, 0, zc), axis='X', bevel=0.008, segs=32)
    for dx in (-0.04, 0.04):
        torus(R * 1.02, 0.008, al, (-L / 2 - 0.085 + dx, 0, zc), axis='X', seg=32, rseg=8)
    cyl(R * 0.96, 0.15, plastik('#E58A86', 0.75), (-L / 2 - 0.17 - 0.07, 0, zc), axis='X', bevel=0.035, segs=32)


def ms_telefon():
    """Akilli telefon (7.2 x 15 x 0.8 cm): koyu aluminyum cerceve, siyah cam on yuz, yanan ekranda kurye uygulamasi
    (turuncu serit, iki siparis karti, yesil 'teslim' dugmesi) ve on kamera deligi. Yuzu yukari, masada yatar."""
    W, H = 1.10, 2.30
    duz_levha(W, H, 0.17, 0.10, metal('#3A3D44', 0.3, 'X', 0.6), (0, 0, 0), bevel=0.03)
    duz_levha(W - 0.03, H - 0.03, 0.155, 0.012, ekran('#050608'), (0, 0, 0.10), bevel=0.004)
    ic_w, ic_h = W - 0.10, H - 0.16
    duz_levha(ic_w, ic_h, 0.11, 0.003, ekran('#101C30', 0.3), (0, 0, 0.112), bevel=0.0)
    z = 0.115
    ust = ic_h / 2
    duz_levha(ic_w, 0.24, 0.02, 0.002, ekran('#E8731C', 0.55), (0, ust - 0.12, z), bevel=0.0)
    for k in range(2):
        duz_levha(ic_w - 0.12, 0.42, 0.05, 0.002, ekran('#E6DFD0', 0.35), (0, ust - 0.56 - k * 0.52, z), bevel=0.0)
        for j, ww in enumerate((0.5, 0.34)):
            duz_levha(ww, 0.04, 0.015, 0.001, ekran('#5A6070', 0.2), (-0.17 + (ww - 0.5) / 2, ust - 0.48 - k * 0.52 - j * 0.1, z + 0.002), bevel=0.0)
    duz_levha(0.62, 0.18, 0.08, 0.002, ekran('#2FA24E', 0.5), (0, -ic_h / 2 + 0.22, z), bevel=0.0)
    sph(0.028, ekran('#000000'), (0, H / 2 - 0.085, 0.112), scale=(1, 1, 0.3))


def ms_fatura():
    """Fatura: ortadan katlanip acilmis A5 kagit (3.2 x 2.3; kat yeri hafif kalkik), basili baslik, satirlar, toplam ve
    kirmizi muhur ('odendi'). Murekkep kagidin uzerine basili (ince)."""
    kg = kagit('#F3EEE2')
    gri, koyu = plastik('#8D8F96', 0.8), plastik('#2E3140', 0.75)
    kirmizi = plastik('#B3261E', 0.7)
    aci = 0.03
    yarim = []
    for sy in (1, -1):
        yarim.append(box((3.2, 1.15, 0.012), kg, (0, sy * 0.575, 0.03), rot=(-sy * aci, 0, 0), bevel=0.004))

    def bas(yarim_ob, mat, w, h, x, y, d=0.002, rz=0.0, ob=None):
        o = ob if ob is not None else box((w, h, d), mat, (0, 0, 0), bevel=0.0)
        o.parent = yarim_ob
        o.location = (x, y, 0.006 + d / 2)
        o.rotation_euler = (0, 0, rz)
        return o

    ust, alt = yarim
    bas(ust, plastik('#E8731C', 0.6), 0.26, 0.26, -1.25, 0.22)            # logo
    bas(ust, koyu, 0.95, 0.08, -0.55, 0.30)
    bas(ust, gri, 0.80, 0.035, -0.62, 0.17)
    bas(ust, gri, 0.70, 0.035, -0.67, 0.08)
    bas(ust, koyu, 0.75, 0.10, 0.95, 0.30)                              # FATURA
    for i in range(3):
        bas(ust, gri, 0.6, 0.03, 1.02, 0.12 - i * 0.09)
    for i in range(5):                                                   # kalemler tablosu
        bas(alt, gri, 2.0, 0.032, -0.4, 0.40 - i * 0.12)
        bas(alt, gri, 0.36, 0.032, 1.15, 0.40 - i * 0.12)
    bas(alt, koyu, 0.85, 0.07, 0.9, -0.33)                               # toplam
    m = ring_prism(daire(0.30, 64), daire(0.255, 64), 0.003, kirmizi, loc=(0, 0, 0), rot=(math.pi / 2, 0, 0), bevel=0.0)
    m.parent = alt
    m.location = (0.62, 0.40, 0.0075)
    for j, ww in enumerate((0.34, 0.22)):
        bas(alt, kirmizi, ww, 0.045, 0.62, 0.43 - j * 0.08, d=0.003, rz=0.0)


def ms_paralar():
    au = ALTIN_Z()
    for x, y, n in ((0.0, 0.0, 4), (0.42, 0.26, 1), (0.30, -0.36, 2)):
        para_destesi(x, y, n, 0.18, 0.03, au)


def masa_ciz(S):
    """Calisma masasi (ceviz tahta tabla), kutunun altinda yesil deri altlik ve kurye esyalari. Cizilenleri dondurur.
    u192: esyalar arayuzun kosesinde durmaz: sol kenarda kupa ve telefon (baslik ile "Puanlari geri al" arasinda), sagda
    fatura ve ustunde kalem kutunun yanindan, paralar sag alttaki bosta ("Nasil calisir?" karti ile alt dugme arasinda)."""
    n0 = len(OBJS)
    t = Y_MASA + D
    xa, xb = S['sol'] * t, (S['sol'] + S['Tw']) * t
    za, zb = (S['ust'] - S['Th']) * t, S['ust'] * t
    gw, gh = (xb - xa) + 6.0, (zb - za) + 6.0
    cx, cz = (xa + xb) / 2, (za + zb) / 2
    tahta = ahsap('#2A180D', '#5C3A20', 0.35, 'X', 0.55, 0.3)
    n = 6
    ph = gh / n
    for i in range(n):
        box((gw, 0.30, ph - 0.04), tahta, (cx, Y_MASA + 0.15, cz - gh / 2 + ph * (i + 0.5)), bevel=0.02)
    box((gw, 0.10, gh), M('#0B0705', 0.8, 0.0), (cx, Y_MASA + 0.36, cz), bevel=0.0)
    # kutunun altindaki deri altlik
    Lk, Lc = YER['kutu'], YER['cekmece']
    a, b = nokta(Lk['x0'], Lk['y0'], Y_ON), nokta(Lk['x1'], Lk['y1'], Y_ON)
    zalt = nokta(0.5, Lc['y1'], Y_CEK_UST).z
    box((b.x - a.x + 1.6, 0.04, a.z - zalt + 2.6), deri('#1F382B'), ((a.x + b.x) / 2, Y_MASA - 0.02, (a.z + zalt) / 2 + 0.5), bevel=0.03)
    # kurye esyalari (sahne.png koordinati; yerlesim.json > sahne'deki kutu x0 0.218 - x1 0.682)
    masaya(S, 0.152, 0.300, -2.6, ms_kupa)
    masaya(S, 0.160, 0.600, 0.10, ms_telefon)
    masaya(S, 0.712, 0.238, 0.14, ms_fatura)
    masaya(S, 0.742, 0.222, 0.28, ms_kalem, yukseklik=0.05)
    masaya(S, 0.712, 0.700, 0.4, ms_paralar)
    return list(OBJS[n0:])


def sahne_isiklari():
    """Sicak masa lambasi (spot: ortada isik havuzu, kenarlara dogru karanlik), cok hafif soguk dolgu, kapaga ust isik ve
    u192: cekmeceye yandan yumusak sicak dolgu (bolmeler ve nesneler okunsun). Isiklar plakalarin ayna yansima konisinin
    (kameranin cevresi) disinda: plakalar esit parlak kalir. Golgeler yumusak (genis isik kaynaklari)."""
    k, kl = AYAR['kutu_isik'], AYAR['lamba_isik']
    ld = bpy.data.lights.new("Rk_lamba", 'SPOT')
    ld.energy = 4200 * kl
    ld.color = (1.0, 0.80, 0.56)
    ld.spot_size = math.radians(95)
    ld.spot_blend = 0.85
    ld.shadow_soft_size = 0.9
    _MADE['lights'].append(ld)
    lo = bpy.data.objects.new("Rk_lamba", ld)
    SC.collection.objects.link(lo)
    lo.location = (-3.2, -5.2, 4.2)
    look_at(lo, (0.0, 1.0, 0.2))
    cek = add_area("Rk_cekmece", (-7.0, -2.6, -4.6), 160 * k, 4.0, (1.0, 0.86, 0.68))
    look_at(cek, (0.0, 1.0, -2.6))
    return [lo, cek,
            add_area("Rk_dolgu", (-12.0, -6.0, -7.0), 250 * k, 6.0, (0.85, 0.90, 1.0)),
            add_area("Rk_ust", (1.0, -1.5, 12.0), 500 * k, 5.0, (1.0, 0.92, 0.82))]


# ------------------------------------------------------------------ sahne ve cizim
def ciz(yol, px_x, px_y, ornek):
    r = SC.render
    r.resolution_x = px_x
    r.resolution_y = px_y
    SC.cycles.samples = ornek
    r.filepath = yol
    bpy.ops.render.render(write_still=True, scene=SC.name)
    log("yazildi", yol)


def simge_isiklari():
    k = AYAR['simge_isik']
    return [add_area("Rk_Key", (-3.2, -4.6, 3.4), 420 * k, 3.6, (1.0, 0.97, 0.93)),
            add_area("Rk_Fill", (4.6, -3.2, 0.9), 110 * k, 4.2, (0.90, 0.95, 1.0)),
            add_area("Rk_Rim", (2.1, 4.2, 2.6), 330 * k, 2.5, (1.0, 0.98, 0.95)),
            add_area("Rk_RimL", (-3.9, 2.8, 1.2), 160 * k, 2.1, (0.92, 0.96, 1.0)),
            add_area("Rk_Top", (0.0, -0.35, 4.3), 70 * k, 3.5)]


def ana():
    global SC, ROOT, K, D, ORAN
    ayar_oku()
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(CIKTI, exist_ok=True)
    with open(YERLESIM_YOLU, encoding="utf-8") as fh:
        YER.update(json.load(fh))
    secim = set(s.strip() for s in os.environ.get("KURYE_HUD_SADECE", "").split(",") if s.strip())

    def istendi(ad, grup):
        return not secim or ad in secim or grup in secim

    log("blender", bpy.app.version_string, "ayar", AYAR, "secim", sorted(secim))
    win = bpy.context.window
    prev = win.scene if win else None
    SC = bpy.data.scenes.new("RozetKutusu_tmp")
    if win:
        win.scene = SC
    world = bpy.data.worlds.new("RozetKutusu_World")
    try:
        try:
            world.use_nodes = True
        except Exception:
            pass
        SC.world = world
        bg = world.node_tree.nodes.get("Background")
        cd = bpy.data.cameras.new("RozetKutusu_Cam")
        cd.sensor_width = 36
        cd.sensor_fit = 'HORIZONTAL'
        _MADE['cameras'].append(cd)
        cam = bpy.data.objects.new("RozetKutusu_Cam", cd)
        SC.collection.objects.link(cam)
        SC.camera = cam
        r = SC.render
        r.engine = 'CYCLES'
        r.film_transparent = True
        r.resolution_percentage = 100
        r.image_settings.file_format = 'PNG'
        r.image_settings.color_mode = 'RGBA'
        for vt in ('Khronos PBR Neutral', 'Standard'):
            try:
                SC.view_settings.view_transform = vt
                break
            except Exception:
                pass
        try:
            SC.view_settings.look = 'None'
        except Exception:
            pass
        SC.view_settings.exposure = AYAR['pozlama']
        try:
            SC.cycles.use_denoising = True
        except Exception:
            pass
        # u192: dokular agirlasti; sekme sayilari ve uyarlamali ornekleme render suresini AYAR'daki ornek sayilariyla makul tutar
        for ad, deger in (("use_adaptive_sampling", True), ("adaptive_threshold", 0.02), ("max_bounces", 8),
                          ("diffuse_bounces", 3), ("glossy_bounces", 4), ("transmission_bounces", 4),
                          ("transparent_max_bounces", 8), ("caustics_reflective", False), ("caustics_refractive", False)):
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

        # 1) kutu ve sahne (perspektif kamera, tepsiye dik). Ayni sahne, ayni isik: kutu.png masa gizli ve saydam (eski görünüm /
        #    yedek), sahne.png masa, altlik ve esyalarla, kutu masaya oturmus (u190b).
        kutu_iste, sahne_iste = istendi("kutu", "kutu"), istendi("sahne", "kutu")
        if kutu_iste or sahne_iste:
            t1 = time.time()
            ROOT = None
            cd.type = 'PERSP'
            cd.lens = AYAR['lens']
            K = 36.0 / AYAR['lens']
            D = AYAR['sahne'] / K
            ORAN = float(YER['yukseklik']) / float(YER['genislik'])
            cam.location = (0.0, -D, 0.0)
            cam.rotation_euler = (math.pi / 2, 0.0, 0.0)
            if bg:
                bg.inputs[0].default_value = (0.25, 0.20, 0.16, 1)
                bg.inputs[1].default_value = 0.06
            isiklar = sahne_isiklari()
            try:
                kutu_ciz()
                S = sahne_kamera()
                masa = masa_ciz(S)
                if kutu_iste:
                    for o in masa:
                        o.hide_render = True
                    cd.lens, cd.shift_x, cd.shift_y = AYAR['lens'], 0.0, 0.0
                    ciz(os.path.join(CIKTI, "kutu.png"), int(YER['genislik']), int(YER['yukseklik']), AYAR['ornek_kutu'])
                    for o in masa:
                        o.hide_render = False
                if sahne_iste:
                    r.film_transparent = False
                    r.image_settings.color_mode = 'RGB'
                    try:
                        r.image_settings.compression = int(AYAR['png_sikistirma'])
                    except Exception:
                        pass
                    SC.view_settings.exposure = AYAR['sahne_pozlama']
                    cd.lens, cd.shift_x, cd.shift_y = S['lens'], S['shx'], S['shy']
                    yol = os.path.join(CIKTI, "sahne.png")
                    ciz(yol, S['Sw'], S['Sh'], AYAR['ornek_sahne'])
                    mb = os.path.getsize(yol) / 1048576.0
                    log("sahne.png %.1f MB" % mb + ("  UYARI: 10 MB'tan buyuk, cfg.json'da sahne boyunu kucult" if mb > 10 else ""))
                    r.film_transparent = True
                    r.image_settings.color_mode = 'RGBA'
                    SC.view_settings.exposure = AYAR['pozlama']
                    cd.lens, cd.shift_x, cd.shift_y = AYAR['lens'], 0.0, 0.0
                log("ok kutu/sahne %d nesne %.1fs" % (len(OBJS), time.time() - t1))
            except Exception:
                log("HATA kutu/sahne\n" + traceback.format_exc())
            clear_icon()
            ekstra_temizle()
            isiklari_sil(isiklar)
            r.film_transparent = True
            r.image_settings.color_mode = 'RGBA'
            SC.view_settings.exposure = AYAR['pozlama']

        # 2) rozetler ve 3) nesneler (simge sahnesi: hud_simgeler.py ışıkları)
        if bg:
            bg.inputs[0].default_value = (0.80, 0.84, 0.92, 1)
            bg.inputs[1].default_value = 0.30
        isiklar = simge_isiklari()
        px = int(AYAR['simge_px'])
        for kod, fn in ROZETLER.items():
            if not istendi(kod, "rozetler"):
                continue
            t1 = time.time()
            try:
                cd.type = 'ORTHO'
                cd.ortho_scale = PIN_ORTO
                cam.location = (0.0, -10.0, 0.0)
                cam.rotation_euler = (math.pi / 2, 0.0, 0.0)
                ROOT = bpy.data.objects.new("HudIcon_Root", None)
                SC.collection.objects.link(ROOT)
                ROOT.rotation_euler = fn()
                golge_yakalayici(8.0, (0.0, 0.45, 0.0), (math.pi / 2, 0, 0))
                ciz(os.path.join(CIKTI, "rozet_%s.png" % kod), px, px, AYAR['ornek_simge'])
                log("ok rozet %-16s %.1fs" % (kod, time.time() - t1))
            except Exception:
                log("HATA rozet", kod, "\n" + traceback.format_exc())
            clear_icon()
            ekstra_temizle()
        for kod, fn in NESNELER.items():
            if not istendi(kod, "nesneler"):
                continue
            t1 = time.time()
            try:
                cd.type = 'PERSP'
                cd.lens = 85.0
                ROOT = bpy.data.objects.new("HudIcon_Root", None)
                SC.collection.objects.link(ROOT)
                ROOT.rotation_euler = fn()
                bpy.context.view_layer.update()
                pts = []
                for ob in OBJS:
                    mw = ob.matrix_world
                    vs = ob.data.vertices
                    step = max(1, len(vs) // 400)
                    for i in range(0, len(vs), step):
                        pts.append(mw @ vs[i].co)
                fit_camera(cam, pts, dict(cam_dir=(0.40, -1.0, 0.42), lens=85.0, margin=1.08))
                golge_yakalayici(10.0, (0.0, 0.0, min(p.z for p in pts) - 0.005), (0, 0, 0))
                ciz(os.path.join(CIKTI, "nesne_%s.png" % kod), px, px, AYAR['ornek_simge'])
                log("ok nesne %-16s %.1fs" % (kod, time.time() - t1))
            except Exception:
                log("HATA nesne", kod, "\n" + traceback.format_exc())
            clear_icon()
            ekstra_temizle()
        isiklari_sil(isiklar)
    finally:
        clear_icon()
        ekstra_temizle()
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
        log("ROZET KUTUSU BITTI ->", CIKTI)


try:
    ana()
except Exception:
    log("FATAL\n" + traceback.format_exc())
    raise
