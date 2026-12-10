# -*- coding: utf-8 -*-
"""Kurye Tycoon - Odul duvari: Ustalik albumunun kartlari bir kurye sirketi ofisinin odul duvarinda.
Unity: Kurye Tycoon > Blender > Odul duvarini uret. Blender 4.x arka planda (-b) calisir; Text Editor'den de olur.

u192: rozet kutusu gibi gercek bir sahne. Karanlik bir ofis: ceviz lambri (dikme, kusak, pervazli bolmeler; bolmelerin ici koyu
yesil sivali), tavanda kartonpiyer, altta sandalye kusagi, alt lambri, supurgelik ve ahsap doseme, halinin ucu. Her grubun ustunde
pirinc tablo lambasi ve tavandan bir spot (duvarda sicak isik havuzlari, kenarlara dogru karanlik); gruplarin arasinda kumas
abajurlu aplikler. Solda saksida buyuk yaprakli bir bitki, sagda alcak bir ceviz dolabin kosesi ve ustunde kupa, kitaplar.
Sayfa adlari koyu plakalarda (pirinc kenarli), her odulun altinda kucuk ad plakasi, altta sayfa bonusunun koyu levha zemini:
yazilari Unity yazar (krem yazi, koyu zemin).

Yerlesim: Resources/UI/OdulDuvari/yerlesim.txt (Scripts/UI/Arayuz/UiAlbum.cs de ayni tabloyu okur; birim duvar pikseli).
Kamera: perspektif, duvara dik. Duvar duzlemi (y = 0) resimde dogrusal: "duvar" dikdortgeni (2048 x 1024 duvar pikseli)
sahne.png'de tablodaki "sahne" kesrine (x0, y0, x1; y1 orandan) birebir oturur. Unity sahneyi perdeye "cover" serer, duvar
katmanini (oduller, yazilar) ayni donusumle yerlestirir. Oduller ve izler AYNI kamerayla, sahnenin o dikdortgeni kirpilarak
(border render) cizilir: PNG'ler sahnenin ustune piksel piksel oturur. Duvar ve oda bu render'larda "golge yakalayici":
PNG'de yalniz nesne ve duvara dusen golgesi kalir.

Odul turleri (tablodaki tur):
  belge   - cerceveli sertifika: profilli ahsap cerceve, altin ic cita, paspartu, cam (yansima seridi), krem kagit, altin varak
            simge, muhur ve kurdele; tel ile civide
  plaket  - ceviz zemin uzerinde pirinc plaket (kabartma simge, kazinmis satirlar, dort vida)
  madalya - civiye asili cizgili kurdele, halka ve altin madalya (kenar seridi, boncuklar, kabartma simge)
Simgeler (tablodaki simge): fatura, zincir, takvim, buyutec, firtina, kask, kase, aksam, grafik, ay, bayrak.

Ciktilar Resources/UI/OdulDuvari/ (.meta dosyalarini Unity uretir):
  sahne.png            - opak oda ve duvar (odulsuz; plakalar, lambalar, aplikler, bitki, dolap). Boyu tablodaki "sahne"
  odul_<id>.png        - asili odul (civi, tel / kurdele ve golgesiyle), yuvanin dikdortgeni (saydam)
  bos_<id>.png         - bos civi ve duvarda odulun soluk izi (saydam)
  levha.png, levha_iz.png - sayfa bonusunun pirinc levhasi / bos zeminin vida delikleri (saydam)
  (eski duvar.png artik kullanilmiyor: sahne.png yazilinca silinir)
Ayar: ~/FoxCourier/hud_icons_final/odul_duvari/cfg.json (AYAR anahtarlari; ornek: {"spot_isik": 1.3, "pozlama": 0.5}).
Ortam degiskenleri: KURYE_TYCOON_KOK (Unity verir), KURYE_ODUL_SADECE (virgulle: sahne, levha, <kart id>),
KURYE_ODUL_ORNEK (odul render ornek sayisi), KURYE_ODUL_POZ (pozlama; cfg'dekini ezer).
Eksenler: x saga, z yukari, duvar y = 0 duzleminde, nesneler duvarin onunde (y < 0), kamera -Y'den bakar.
"""
import bpy, bmesh, math, os, time, json, random
from mathutils import Vector, Matrix

_T0 = time.time()
kok = os.environ.get("KURYE_TYCOON_KOK") or r"C:\UnityProjectsSSD\KuryeTycoon\Assets\KuryeTycoon"
CIKTI = os.path.join(kok, "Resources", "UI", "OdulDuvari")
TABLO = os.path.join(CIKTI, "yerlesim.txt")
SADECE = set(s.strip() for s in os.environ.get("KURYE_ODUL_SADECE", "").split(",") if s.strip())
if "duvar" in SADECE:
    SADECE.add("sahne")
AYAR_YOLU = os.path.join(os.path.expanduser("~"), "FoxCourier", "hud_icons_final", "odul_duvari", "cfg.json")

AYAR = dict(
    ornek_sahne=160,      # sahne.png Cycles ornek sayisi (gurultu giderici acik)
    ornek_odul=64,        # her odul / iz / levha kirpintisi
    odul_olcek=1.5,       # odul PNG'lerinin sahneye gore cozunurluk carpani (1.5: sahnedekinden %50 keskin)
    uzaklik=7.0,          # kameranin duvara uzakligi (m); kucukse perspektif artar
    pozlama=0.35,         # Khronos PBR Neutral pozlamasi (sahne karanliksa artir)
    spot_isik=1.0,        # tavan spotlari (grup ortasinda isik havuzu)
    lamba_isik=1.0,       # pirinc tablo lambalari
    aplik_isik=1.0,       # gruplar arasindaki aplikler
    dolgu_isik=1.0,       # onden cok hafif oda isigi
    kose_isik=1.0,        # bitki ve dolabin uzerindeki spotlar
    yansima=1.0,          # metal ve camda yansiyan (kameraya gorunmeyen) parlak paneller
    png_sikistirma=90,
)
try:
    if os.path.exists(AYAR_YOLU):
        with open(AYAR_YOLU, encoding="utf-8") as _fh:
            AYAR.update(json.load(_fh))
except Exception as _e:
    print("[odul_duvari] cfg.json okunamadi:", _e)
if os.environ.get("KURYE_ODUL_ORNEK"):
    AYAR["ornek_odul"] = int(os.environ["KURYE_ODUL_ORNEK"])
if os.environ.get("KURYE_ODUL_POZ"):
    AYAR["pozlama"] = float(os.environ["KURYE_ODUL_POZ"])
S = 0.002          # bir duvar pikseli kac metre (2048 px = 4.1 m)


def yaz(*a):
    print("[odul_duvari %6.1fs]" % (time.time() - _T0), *a)


# ------------------------------------------------------------------ yerlesim tablosu
def tablo_oku(yol):
    t = dict(duvar=(2048, 1024), civi=16, sahne=(2048, 1152, 0.13, 0.09, 0.87), etiket=(-14, 6, 28, 70),
             bolme=[], aplik=[], lamba={}, baslik={}, levha={}, odul=[])
    with open(yol, encoding="utf-8") as fh:
        for satir in fh:
            p = satir.split("#", 1)[0].split()
            if not p:
                continue
            k, a = p[0], p[1:]
            try:
                if k == "duvar":
                    t["duvar"] = (int(a[0]), int(a[1]))
                elif k == "civi":
                    t["civi"] = int(a[0])
                elif k == "sahne":
                    t["sahne"] = (int(a[0]), int(a[1]), float(a[2]), float(a[3]), float(a[4]))
                elif k == "etiket":
                    t["etiket"] = tuple(int(v) for v in a[0:4])
                elif k == "bolme":
                    t["bolme"].append((int(a[0]), int(a[1])))
                elif k == "aplik":
                    t["aplik"].append((int(a[0]), int(a[1])))
                elif k in ("lamba", "baslik", "levha"):
                    t[k][int(a[0])] = tuple(int(v) for v in a[1:5])
                elif k == "odul":
                    t["odul"].append(dict(id=a[0], sayfa=int(a[1]), tur=a[2], simge=a[3],
                                          x=int(a[4]), y=int(a[5]), g=int(a[6]), h=int(a[7])))
            except (IndexError, ValueError):
                yaz("tabloda bozuk satir atlandi:", satir.strip())
    if not t["bolme"]:
        t["bolme"] = [(52 + 672 * s - 672, 600) for s in range(5)]
    return t


T = tablo_oku(TABLO)
DW, DH = T["duvar"]
CIVI = T["civi"]
SG, SY, SX0, SY0, SX1 = T["sahne"]
SY1 = SY0 + (SX1 - SX0) * (SG / float(SY)) * (DH / float(DW))
yaz("tablo:", len(T["odul"]), "odul, duvar", DW, "x", DH, "sahne", SG, "x", SY, "duvar kesri x %.3f-%.3f y %.3f-%.3f" % (SX0, SX1, SY0, SY1))


def X(px):
    return (px - DW / 2.0) * S


def Z(py):
    return (DH / 2.0 - py) * S


def istendi(ad):
    return not SADECE or ad in SADECE


# Kamera: duvar duzleminde sahnenin cercevesi (metre)
WM = DW * S / (SX1 - SX0)              # sahnenin duvar duzlemindeki genisligi
HM = WM * SY / float(SG)
SOL = X(0) - SX0 * WM
UST = Z(0) + SY0 * HM
CAMX = SOL + WM / 2.0
CAMZ = UST - HM / 2.0
DIST = float(AYAR["uzaklik"])

# Odanin duvar pikseli cinsinden katlari (duvar dikdortgeninin disina da tasar)
KAT = dict(tavan=-112, kornis=-84, ust_kusak=-46, bolme_ust=-30, bolme_alt=948, sandalye=952, sandalye_alt=978,
           alt_bolme_ust=994, alt_bolme_alt=1164, supurge=1180, doseme=1226)
ZEMIN = Z(KAT["doseme"])
TAVAN = Z(KAT["tavan"])


def duz(x, z, y):
    """Duvar duzleminde (x, z)'de gorunmesi istenen, y derinligindeki noktanin dunya x, z'si (perspektif duzeltmesi)."""
    f = (DIST + y) / DIST
    return CAMX + (x - CAMX) * f, CAMZ + (z - CAMZ) * f


# ------------------------------------------------------------------ renkler ve malzemeler
def hx(h):
    h = h.lstrip('#')
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (out[0], out[1], out[2], 1.0)


def girdi(dugum, adlar, deger):
    for n in adlar:
        if n in dugum.inputs:
            try:
                dugum.inputs[n].default_value = deger
                return True
            except Exception:
                pass
    return False


def yeni_malzeme(ad):
    m = bpy.data.materials.new("odul_" + ad)
    try:
        m.use_nodes = True
    except Exception:
        pass
    return m


_MAL = {}


def malzeme(ad, renk, puruz=0.5, metal=0.0, cila=0.0, alfa=1.0, isik=0.0, parlak=0.0, isik_renk=None):
    anahtar = (ad, renk, puruz, metal, cila, alfa, isik, parlak)
    if anahtar in _MAL:
        return _MAL[anahtar]
    m = yeni_malzeme(ad)
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = hx(renk)
    p.inputs["Roughness"].default_value = puruz
    p.inputs["Metallic"].default_value = metal
    girdi(p, ("Coat Weight", "Clearcoat"), cila)
    girdi(p, ("Coat Roughness", "Clearcoat Roughness"), 0.12)
    if parlak > 0:
        girdi(p, ("Sheen Weight", "Sheen"), parlak)
        girdi(p, ("Sheen Roughness",), 0.4)
    if alfa < 1.0:
        girdi(p, ("Alpha",), alfa)
        try:
            m.blend_method = 'BLEND'
        except Exception:
            pass
    if isik > 0:
        girdi(p, ("Emission Color", "Emission"), hx(isik_renk or renk))
        girdi(p, ("Emission Strength",), isik)
    m.diffuse_color = hx(renk)
    _MAL[anahtar] = m
    return m


def ahsap(ad, koyu, acik, yon='z', puruz=0.38, cila=0.35, ince=50.0):
    """Ceviz: dunya konumuna bagli, 'yon' ekseninde uzun damarlar (gurultu + ince lif), hafif kabartma, verniklenmis."""
    m = yeni_malzeme(ad)
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    p.inputs["Roughness"].default_value = puruz
    girdi(p, ("Coat Weight", "Clearcoat"), cila)
    girdi(p, ("Coat Roughness", "Clearcoat Roughness"), 0.18)
    olcek = {'x': (1.2, ince, ince), 'y': (ince, 1.2, ince), 'z': (ince, ince, 1.2)}[yon]
    try:
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = olcek
        mp.inputs["Location"].default_value = (random.random() * 10, random.random() * 10, random.random() * 10)
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 3.0
        girdi(nz, ("Detail",), 12.0)
        girdi(nz, ("Roughness",), 0.6)
        girdi(nz, ("Distortion",), 2.2)
        lif = nt.nodes.new("ShaderNodeTexNoise")       # ince lif / gozenek
        lif.inputs["Scale"].default_value = 40.0
        girdi(lif, ("Detail",), 4.0)
        karis = nt.nodes.new("ShaderNodeMath")
        karis.operation = 'MULTIPLY_ADD'
        karis.inputs[1].default_value = 0.25
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.36
        cr.color_ramp.elements[0].color = hx(koyu)
        cr.color_ramp.elements[1].position = 0.78
        cr.color_ramp.elements[1].color = hx(acik)
        nt.links.new(geo.outputs["Position"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], lif.inputs["Vector"])
        nt.links.new(lif.outputs["Fac"], karis.inputs[0])
        nt.links.new(nz.outputs["Fac"], karis.inputs[2])
        nt.links.new(karis.outputs[0], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], p.inputs["Base Color"])
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.12
        bump.inputs["Distance"].default_value = 0.0015
        nt.links.new(karis.outputs[0], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], p.inputs["Normal"])
    except Exception as e:
        yaz("ahsap dokusu kurulamadi (duz renk):", e)
        p.inputs["Base Color"].default_value = hx(koyu)
    m.diffuse_color = hx(koyu)
    return m


def siva(ad, renk1, renk2, puruz=0.88):
    """Boyali siva: iki ton arasinda genis lekeler ve ince kabartma (mat)."""
    m = yeni_malzeme(ad)
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    p.inputs["Roughness"].default_value = puruz
    girdi(p, ("Specular IOR Level", "Specular"), 0.3)
    try:
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 2.5
        girdi(nz, ("Detail",), 6.0)
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.35
        cr.color_ramp.elements[0].color = hx(renk1)
        cr.color_ramp.elements[1].position = 0.70
        cr.color_ramp.elements[1].color = hx(renk2)
        nt.links.new(geo.outputs["Position"], nz.inputs["Vector"])
        nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], p.inputs["Base Color"])
        ince = nt.nodes.new("ShaderNodeTexNoise")
        ince.inputs["Scale"].default_value = 180.0
        girdi(ince, ("Detail",), 8.0)
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.06
        bump.inputs["Distance"].default_value = 0.001
        nt.links.new(geo.outputs["Position"], ince.inputs["Vector"])
        nt.links.new(ince.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], p.inputs["Normal"])
    except Exception as e:
        yaz("siva dokusu kurulamadi (duz renk):", e)
        p.inputs["Base Color"].default_value = hx(renk1)
    m.diffuse_color = hx(renk1)
    return m


def metal_mal(ad, renk, puruz=0.22):
    """Metal: puruzlulukte cok hafif dalgalanma (el cilasi), yoksa ayna gibi yapay durur."""
    m = yeni_malzeme(ad)
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = hx(renk)
    p.inputs["Metallic"].default_value = 1.0
    p.inputs["Roughness"].default_value = puruz
    try:
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 90.0
        girdi(nz, ("Detail",), 3.0)
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = puruz * 0.75
        mr.inputs["To Max"].default_value = puruz * 1.35
        nt.links.new(geo.outputs["Position"], nz.inputs["Vector"])
        nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], p.inputs["Roughness"])
    except Exception as e:
        yaz("metal dokusu kurulamadi:", e)
    m.diffuse_color = hx(renk)
    return m


def cam_mal():
    """Cerceve cami: cogu saydam, kenarlara dogru artan yansima. Golge isinlari gecer (cam kagidi karartmasin)."""
    m = yeni_malzeme("cam")
    nt = m.node_tree
    try:
        for nd in list(nt.nodes):
            nt.nodes.remove(nd)
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        gl = nt.nodes.new("ShaderNodeBsdfGlossy")
        gl.inputs["Roughness"].default_value = 0.04
        gl.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
        fr = nt.nodes.new("ShaderNodeLayerWeight")
        fr.inputs["Blend"].default_value = 0.12
        top = nt.nodes.new("ShaderNodeMath")
        top.operation = 'ADD'
        top.inputs[1].default_value = 0.05
        top.use_clamp = True
        mx = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(fr.outputs["Fresnel"], top.inputs[0])
        nt.links.new(top.outputs[0], mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(gl.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs["Surface"])
        try:
            m.blend_method = 'BLEND'
        except Exception:
            pass
    except Exception as e:
        yaz("cam malzemesi kurulamadi:", e)
    m.diffuse_color = (0.8, 0.85, 0.9, 0.2)
    return m


def isik_mal(ad, renk, guc):
    """Yalniz isik yayan yuzey (lamba ici, ampul)."""
    m = yeni_malzeme(ad)
    nt = m.node_tree
    try:
        for nd in list(nt.nodes):
            nt.nodes.remove(nd)
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs[0].default_value = hx(renk)
        em.inputs[1].default_value = guc
        nt.links.new(em.outputs[0], out.inputs["Surface"])
    except Exception as e:
        yaz("isik malzemesi kurulamadi:", e)
    m.diffuse_color = hx(renk)
    return m


def abajur_mal():
    """Kumas abajur: icten aydinlanmis gibi sicak isik yayar, ustunde hafif kumas dokusu."""
    m = yeni_malzeme("abajur")
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = hx('#E8D3A8')
    p.inputs["Roughness"].default_value = 0.9
    girdi(p, ("Emission Color", "Emission"), hx('#FFC77A'))
    girdi(p, ("Emission Strength",), 2.6 * AYAR["aplik_isik"])
    m.diffuse_color = hx('#E8D3A8')
    return m


# ------------------------------------------------------------------ sahne ve geometri yardimcilari
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene
random.seed(1907)
GRUP = {}            # grup adi -> nesneler (render'da gizle / goster)
DUVAR_NESNE = []     # duvar ve oda (odul render'larinda golge yakalayici)
LAMBA_NESNE = []     # lamba govdeleri (odul render'larinda kameraya gorunmez, isik ve golge ayni)
_grup = None


def grup(ad):
    global _grup
    _grup = ad
    GRUP.setdefault(ad, [])


def kaydet(o):
    sc.collection.objects.link(o)
    if _grup is not None:
        GRUP[_grup].append(o)
        if _grup in ("duvar", "oda"):
            DUVAR_NESNE.append(o)
        elif _grup == "lamba":
            LAMBA_NESNE.append(o)
    return o


def nesne(ad, bm, mat, yumusak=False):
    me = bpy.data.meshes.new(ad)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = yumusak
    me.materials.append(mat)
    return kaydet(bpy.data.objects.new(ad, me))


def pahla(o, genislik, parca=3, aci=35.0):
    if genislik <= 0:
        return o
    b = o.modifiers.new("pah", 'BEVEL')
    b.width = genislik
    b.segments = parca
    b.limit_method = 'ANGLE'
    b.angle_limit = math.radians(aci)
    try:
        b.harden_normals = False
        w = o.modifiers.new("WN", 'WEIGHTED_NORMAL')
        w.keep_sharp = False
    except Exception:
        pass
    return o


def kutu(x0, z0, x1, z1, y_on, d, mat, pah=0.0, ad="kutu", parca=3):
    """Dunya koordinatinda kutu: x0..x1, z0..z1; on yuzu y_on, arkaya dogru d kalinlik (y_on .. y_on + d)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.transform(Matrix.Translation(((x0 + x1) / 2, y_on + d / 2, (z0 + z1) / 2)) @
                 Matrix.Diagonal((abs(x1 - x0), d, abs(z1 - z0), 1.0)))
    o = nesne(ad, bm, mat)
    return pahla(o, pah, parca)


def blok(x0, y0, z0, x1, y1, z1, mat, pah=0.0, ad="blok"):
    """Eksenlere hizali kutu (iki kose)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.transform(Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @
                 Matrix.Diagonal((abs(x1 - x0), abs(y1 - y0), abs(z1 - z0), 1.0)))
    o = nesne(ad, bm, mat)
    return pahla(o, pah)


def prizma(pts, y_on, d, mat, pah=0.0, ad="prizma", yumusak=False, parca=2):
    """XZ duzleminde (dunya) kapali cizgi; y_on'dan arkaya d kalinlik."""
    bm = bmesh.new()
    on = [bm.verts.new((x, y_on, z)) for x, z in pts]
    ar = [bm.verts.new((x, y_on + d, z)) for x, z in pts]
    try:
        bm.faces.new(on)
        bm.faces.new(ar[::-1])
    except ValueError:
        pass
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        try:
            bm.faces.new((on[i], ar[i], ar[j], on[j]))
        except ValueError:
            pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    o = nesne(ad, bm, mat, yumusak)
    return pahla(o, pah, parca, 30.0)


def halka_prizma(dis, ic, y_on, d, mat, pah=0.0, ad="halka", parca=2):
    bm = bmesh.new()
    n = len(dis)
    fo = [bm.verts.new((x, y_on, z)) for x, z in dis]
    fi = [bm.verts.new((x, y_on, z)) for x, z in ic]
    bo = [bm.verts.new((x, y_on + d, z)) for x, z in dis]
    bi = [bm.verts.new((x, y_on + d, z)) for x, z in ic]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((fo[i], fo[j], fi[j], fi[i]))
        bm.faces.new((bo[i], bi[i], bi[j], bo[j]))
        bm.faces.new((fo[i], bo[i], bo[j], fo[j]))
        bm.faces.new((fi[i], fi[j], bi[j], bi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    o = nesne(ad, bm, mat)
    return pahla(o, pah, parca, 30.0)


def silindir(x, z, r, y_on, d, mat, pah=0.0, r2=None, parca=40, ad="silindir"):
    """Ekseni Y olan silindir (one bakan disk): y_on'dan arkaya d."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=parca, radius1=r,
                          radius2=(r if r2 is None else r2), depth=d)
    bm.transform(Matrix.Translation((x, y_on + d / 2, z)) @ Matrix.Rotation(-math.pi / 2, 4, 'X'))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    o = nesne(ad, bm, mat, True)
    return pahla(o, pah, 2, 40.0)


def dik_silindir(x, y, z0, z1, r0, r1, mat, parca=48, ad="dik_silindir", pah=0.0):
    """Ekseni Z olan (dik) silindir / kesik koni: z0'da r0, z1'de r1."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=parca, radius1=r0, radius2=r1, depth=z1 - z0)
    bm.transform(Matrix.Translation((x, y, (z0 + z1) / 2)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    o = nesne(ad, bm, mat, True)
    return pahla(o, pah, 2, 40.0)


def torna(profil, x, y, z, mat, parca=48, ad="torna"):
    """Z ekseni etrafinda dondurulmus profil: [(yaricap, yukseklik), ...] alttan uste. Uclar kapatilir."""
    bm = bmesh.new()
    halkalar = []
    for (r, h) in profil:
        hal = []
        for i in range(parca):
            a = 2 * math.pi * i / parca
            hal.append(bm.verts.new((x + r * math.cos(a), y + r * math.sin(a), z + h)))
        halkalar.append(hal)
    for k in range(len(halkalar) - 1):
        A, B = halkalar[k], halkalar[k + 1]
        for i in range(parca):
            j = (i + 1) % parca
            try:
                bm.faces.new((A[i], A[j], B[j], B[i]))
            except ValueError:
                pass
    for hal in (halkalar[0], halkalar[-1]):
        try:
            bm.faces.new(hal)
        except ValueError:
            pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return nesne(ad, bm, mat, True)


def cubuk(p0, p1, r, mat, ad="cubuk", parca=12):
    """Iki nokta arasinda ince silindir (tel, direk, kol)."""
    a, b = Vector(p0), Vector(p1)
    v = b - a
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=parca, radius1=r, radius2=r, depth=max(v.length, 1e-5))
    q = v.to_track_quat('Z', 'Y')
    bm.transform(Matrix.Translation((a + b) / 2) @ q.to_matrix().to_4x4())
    return nesne(ad, bm, mat, True)


def kure(x, y, z, r, mat, olcek=(1, 1, 1), ad="kure"):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=r)
    bm.transform(Matrix.Translation((x, y, z)) @ Matrix.Diagonal((olcek[0], olcek[1], olcek[2], 1.0)))
    return nesne(ad, bm, mat, True)


def daire(cx, cz, r, n=40, rz=None, aci=0.0):
    rz = r if rz is None else rz
    ca, sa = math.cos(aci), math.sin(aci)
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        u, v = r * math.cos(a), rz * math.sin(a)
        out.append((cx + u * ca - v * sa, cz + u * sa + v * ca))
    return out


def yuvarlak_dikdortgen(x0, z0, x1, z1, r, n=6):
    r = min(r, abs(x1 - x0) / 2 - 1e-4, abs(z1 - z0) / 2 - 1e-4)
    out = []
    for (cx, cz, a0) in ((x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180), (x1 - r, z0 + r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90.0 * i / n)
            out.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return out


def dik_halka(x0, z0, x1, z1):
    """Dikdortgen kontur (halka_prizma icin; dis ve ic ayni sirada dort kose)."""
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def serit(noktalar, w, bas=None):
    """Kalin cizgi (gonyeli kose) ve istenirse ucunda ok basi: kapali kontur. bas = (uzunluk, genislik)."""
    P = [Vector(p) for p in noktalar]
    if bas:
        uc = P[-1]
        ds = (P[-1] - P[-2]).normalized()
        P[-1] = uc - ds * bas[0]
    sol, sag = [], []
    for i, p in enumerate(P):
        if i == 0 or i == len(P) - 1:
            d = (P[1] - P[0]).normalized() if i == 0 else (P[i] - P[i - 1]).normalized()
            off = Vector((-d.y, d.x)) * (w / 2)
        else:
            d1 = (P[i] - P[i - 1]).normalized()
            d2 = (P[i + 1] - P[i]).normalized()
            n1, n2 = Vector((-d1.y, d1.x)), Vector((-d2.y, d2.x))
            mt = (n1 + n2).normalized()
            off = mt * (w / 2) / max(0.35, mt.dot(n1))
        sol.append(p + off)
        sag.append(p - off)
    if bas:
        nl = Vector((-ds.y, ds.x))
        out = sol + [P[-1] + nl * bas[1] / 2, uc, P[-1] - nl * bas[1] / 2] + sag[::-1]
    else:
        out = sol + sag[::-1]
    return [(v.x, v.y) for v in out]


def yildiz_pts(cx, cz, R, r, n=5):
    out = []
    for i in range(n * 2):
        a = math.pi / 2 + math.pi * i / n
        rr = R if i % 2 == 0 else r
        out.append((cx + rr * math.cos(a), cz + rr * math.sin(a)))
    return out


def golgesiz(o):
    """Golge dusurmesin (soluk izler; aplik abajuru icindeki isigi kapatmasin)."""
    try:
        o.visible_shadow = False
    except Exception:
        pass
    return o


# ------------------------------------------------------------------ malzemeler
M_CEVIZ_D = ahsap("ceviz_dikme", '#24130A', '#4E2D17', 'z')        # dikmeler, bolme pervazlari
M_CEVIZ_Y = ahsap("ceviz_kusak", '#22120A', '#4A2A15', 'x')        # yatay kusaklar, kornis, supurgelik
M_CEVIZ_P = ahsap("ceviz_pano", '#2A160B', '#5A341B', 'z', 0.34, 0.45)   # alt lambrinin kabarik panolari
M_DOSEME = [ahsap("doseme_%d" % i, k, a, 'y', 0.42, 0.25, 70.0) for i, (k, a) in
            enumerate((('#1C0F07', '#3A2010'), ('#21120A', '#422513'), ('#190D06', '#341C0E')))]
M_SIVA = siva("siva_yesil", '#1C2A21', '#26372B')                   # bolmelerin ici: koyu yesil siva
M_TAVAN = siva("tavan", '#16110D', '#1E1712', 0.95)
M_DERZ = malzeme("derz", '#0D0805', 0.9)
M_ABANOZ = malzeme("abanoz", '#120D0A', 0.32, 0.0, 0.55)           # yazi plakalari: koyu cilali ahsap
# u192b: sayfa adi plakasi tablo lambasinin hemen altinda: cilali yuzey lambayi ve parlak panelleri genis bir parlama olarak
# yansitip plakayi acik pirince ceviriyordu (krem yazi okunmuyordu). Mat, verniksiz, yansimasi dusuk koyu ahsap.
M_ABANOZ_MAT = malzeme("abanoz_mat", '#0E0A08', 0.78, 0.0, 0.0)
_p = M_ABANOZ_MAT.node_tree.nodes.get("Principled BSDF")
if _p:
    girdi(_p, ("Specular IOR Level", "Specular"), 0.12)
M_HALI = malzeme("hali", '#4A1512', 0.95, parlak=0.6)
M_HALI_K = malzeme("hali_kenar", '#2A0C0B', 0.95, parlak=0.6)
M_HALI_S = malzeme("hali_serit", '#9A7434', 0.9, parlak=0.4)
M_LAMBA = metal_mal("lamba", '#B8914A', 0.26)
M_LAMBA_I = isik_mal("lamba_ic", '#FFE2A8', 8.0 * AYAR["lamba_isik"])
M_AMPUL = isik_mal("ampul", '#FFD9A0', 6.0 * AYAR["aplik_isik"])
M_ABAJUR = abajur_mal()
M_CAM = cam_mal()
M_PLAKET = ahsap("plaket", '#2B160B', '#5A341B', 'z', 0.28, 0.7, 80.0)
M_CERCEVE = ahsap("cerceve", '#120905', '#2A160B', 'z', 0.26, 0.75, 110.0)
M_ALTIN = metal_mal("altin", '#D99A1E', 0.22)
M_ALTIN_P = metal_mal("altin_p", '#F2BA2E', 0.12)
M_KAGIT = malzeme("kagit", '#EFE3C4', 0.7)
M_PASPARTU = malzeme("paspartu", '#E6DCC6', 0.88)
M_PASPARTU_K = malzeme("paspartu_kesik", '#F7F2E6', 0.8)
M_MUREKKEP = malzeme("murekkep", '#2E2620', 0.7)
M_MUHUR = malzeme("muhur", '#9E1B22', 0.35, 0.0, 0.3)
M_PIRINC = metal_mal("pirinc", '#B07A26', 0.24)
M_PIRINC_P = metal_mal("pirinc_p", '#D9A23A', 0.12)
M_PIRINC_K = metal_mal("pirinc_k", '#5E3F12', 0.45)
M_CIVI = metal_mal("civi", '#8A9099', 0.3)
M_TEL = metal_mal("tel", '#A9AEB6', 0.25)
def iz_mal(ad, renk, alfa):
    """u192b: soluk iz. Isiktan etkilenmeyen koyu, cok saydam katman (Transparent + siyaha yakin Emission karisimi): lamba altinda
    parlayip acik gri 'yapistirilmis kagit' gibi durmasin; duvarda yalniz hafif koyu, dusuk kontrastli bir alan birakir."""
    m = yeni_malzeme(ad)
    nt = m.node_tree
    try:
        for nd in list(nt.nodes):
            nt.nodes.remove(nd)
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs[0].default_value = hx(renk)
        em.inputs[1].default_value = 0.0
        mx = nt.nodes.new("ShaderNodeMixShader")
        mx.inputs[0].default_value = alfa
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs["Surface"])
        try:
            m.blend_method = 'BLEND'
        except Exception:
            pass
    except Exception as e:
        yaz("iz malzemesi kurulamadi:", e)
    m.diffuse_color = (0.0, 0.0, 0.0, alfa)
    return m


M_IZ = iz_mal("iz", '#000000', 0.045)        # cerceve ardinda kalan hafif koyu alan (katman katman yumusar)
M_TOZ = iz_mal("toz", '#000000', 0.10)       # alanin ust kenarinda ince koyu cizgi (tozun birikip karardigi kenar)
M_DELIK = malzeme("delik", '#080504', 0.9)
M_SAKSI = malzeme("saksi", '#1E2224', 0.22, 0.0, 0.6)
M_TOPRAK = malzeme("toprak", '#1A120C', 0.95)
M_YAPRAK = [malzeme("yaprak_%d" % i, c, 0.45, 0.0, 0.35) for i, c in enumerate(('#2C4F24', '#36602B', '#26461F', '#3F6B30'))]
M_GOVDE = malzeme("bitki_govde", '#3A2A1A', 0.7)
M_KITAP = [malzeme("kitap_%d" % i, c, 0.55, 0.0, 0.1) for i, c in enumerate(('#5A1E1E', '#1F3B2E', '#22324F'))]
M_SAYFA = malzeme("sayfa", '#E2D6B8', 0.85)
KURDELE = {   # madalya kurdelesi: (kenar, orta)
    'grafik': ('#1F6B43', '#F0C766'), 'ay': ('#1B2550', '#C9A043'), 'bayrak': ('#A3262B', '#F3EAD3'),
}

# ------------------------------------------------------------------ duvar: ceviz lambri ve yesil siva bolmeler
grup("duvar")
SX_A, SX_B = SOL - 0.6, SOL + WM + 0.6          # odanin genisligi (cercevenin biraz disina tasar)
kutu(SX_A, ZEMIN - 0.05, SX_B, TAVAN + 0.05, 0.0, 0.03, M_SIVA, ad="duvar_siva")

BOLMELER = sorted(T["bolme"])
# Dikmeler: bolmelerin arasi (ve iki ucun disi) ceviz tahta, duvardan 2.2 cm onde
kenarlar = [(-4000, BOLMELER[0][0])]
for (bx, bg), (nx, _ng) in zip(BOLMELER, BOLMELER[1:]):
    kenarlar.append((bx + bg, nx))
kenarlar.append((BOLMELER[-1][0] + BOLMELER[-1][1], 6000))
for (a, b) in kenarlar:
    kutu(max(X(a), SX_A), Z(KAT["sandalye"]), min(X(b), SX_B), Z(KAT["ust_kusak"]), -0.022, 0.022, M_CEVIZ_D, 0.003, ad="dikme")
# Ust kusak ve kornis (kademeli kartonpiyer)
kutu(SX_A, Z(KAT["bolme_ust"]), SX_B, Z(KAT["ust_kusak"]), -0.024, 0.024, M_CEVIZ_Y, 0.003, ad="ust_kusak")
kutu(SX_A, Z(KAT["ust_kusak"]) - 0.004, SX_B, Z(KAT["kornis"]), -0.040, 0.040, M_CEVIZ_Y, 0.006, ad="kornis_1")
kutu(SX_A, Z(KAT["kornis"]) - 0.004, SX_B, Z(KAT["kornis"]) + 0.03, -0.075, 0.075, M_CEVIZ_Y, 0.008, ad="kornis_2")
kutu(SX_A, Z(KAT["kornis"]) + 0.03, SX_B, TAVAN, -0.110, 0.110, M_CEVIZ_Y, 0.012, ad="kornis_3")
blok(SX_A, -4.5, TAVAN, SX_B, 0.02, TAVAN + 0.1, M_TAVAN, ad="tavan")
# Bolme pervazlari (alt kusak) ve sandalye kusagi
kutu(SX_A, Z(KAT["sandalye"]), SX_B, Z(KAT["bolme_alt"]), -0.022, 0.022, M_CEVIZ_Y, 0.003, ad="alt_kusak")
kutu(SX_A, Z(KAT["sandalye_alt"]), SX_B, Z(KAT["sandalye"]), -0.045, 0.045, M_CEVIZ_Y, 0.009, ad="sandalye_kusagi")
# Alt lambri: ceviz zemin, her bolmenin altinda kabarik pano; supurgelik; doseme
kutu(SX_A, Z(KAT["supurge"]), SX_B, Z(KAT["sandalye_alt"]), -0.018, 0.018, M_CEVIZ_Y, 0.002, ad="alt_lambri")
for (bx, bg) in BOLMELER:
    x0, x1 = X(bx + 10), X(bx + bg - 10)
    z1, z0 = Z(KAT["alt_bolme_ust"]), Z(KAT["alt_bolme_alt"])
    if x1 < SX_A or x0 > SX_B:
        continue
    halka_prizma(dik_halka(x0, z0, x1, z1), dik_halka(x0 + 0.02, z0 + 0.02, x1 - 0.02, z1 - 0.02), -0.028, 0.010, M_CEVIZ_D, 0.004,
                 ad="alt_pervaz")
    prizma(dik_halka(x0 + 0.05, z0 + 0.05, x1 - 0.05, z1 - 0.05), -0.030, 0.012, M_CEVIZ_P, 0.022, ad="alt_pano", parca=3)
kutu(SX_A, ZEMIN, SX_B, Z(KAT["supurge"]), -0.03, 0.03, M_CEVIZ_Y, 0.006, ad="supurgelik")
kutu(SX_A, Z(KAT["supurge"]) - 0.006, SX_B, Z(KAT["supurge"]) + 0.008, -0.036, 0.036, M_CEVIZ_Y, 0.004, ad="supurge_ust")
# Ust bolmeler: yesil sivanin cevresinde ince profilli ceviz pervaz
for (bx, bg) in BOLMELER:
    x0, x1 = X(bx + 6), X(bx + bg - 6)
    z1, z0 = Z(KAT["bolme_ust"] + 6), Z(KAT["bolme_alt"] - 6)
    if x1 < SX_A or x0 > SX_B:
        continue
    halka_prizma(dik_halka(x0, z0, x1, z1), dik_halka(x0 + 0.026, z0 + 0.026, x1 - 0.026, z1 - 0.026), -0.020, 0.020, M_CEVIZ_D, 0.007,
                 ad="pervaz", parca=3)
# Doseme: koyu ceviz tahtalar (kameraya dogru), aralarinda derz
grup("oda")
blok(SX_A - 1.0, -5.0, ZEMIN - 0.06, SX_B + 1.0, 0.0, ZEMIN - 0.004, M_DERZ, ad="doseme_alt")
gx = SX_A - 1.0
i = 0
while gx < SX_B + 1.0:
    blok(gx + 0.002, -5.0, ZEMIN - 0.02, gx + 0.138, 0.0, ZEMIN, M_DOSEME[(i * 7 + 3) % 3], 0.0015, ad="doseme_tahta")
    gx += 0.14
    i += 1
# Halinin ucu (kameranin onunde, duvardan uzakta)
blok(-1.9, -3.6, ZEMIN, 1.9, -0.75, ZEMIN + 0.008, M_HALI_K, 0.003, ad="hali_kenar")
blok(-1.78, -3.48, ZEMIN + 0.004, 1.78, -0.87, ZEMIN + 0.011, M_HALI_S, 0.002, ad="hali_serit")
blok(-1.74, -3.44, ZEMIN + 0.006, 1.74, -0.91, ZEMIN + 0.013, M_HALI, 0.003, ad="hali")


# ------------------------------------------------------------------ yazi plakalari (yazilari Unity yazar)
def plaka(px0, py0, pg, ph, y_on, d, kenar_px, vida=False, ad="plaka", mat=None, kenar_mat=None):
    """Koyu cilali plaka, ince pirinc kakma kenar; on yuzu duvar duzleminde tablodaki dikdortgene oturur (perspektif duzeltmeli)."""
    x0, z1 = duz(X(px0), Z(py0), y_on)
    x1, z0 = duz(X(px0 + pg), Z(py0 + ph), y_on)
    prizma(yuvarlak_dikdortgen(x0, z0, x1, z1, 4 * S), y_on, d, mat or M_ABANOZ, 0.0025, ad=ad, parca=3)
    m = kenar_px * S
    w = 1.6 * S
    halka_prizma(yuvarlak_dikdortgen(x0 + m, z0 + m, x1 - m, z1 - m, 2.5 * S),
                 yuvarlak_dikdortgen(x0 + m + w, z0 + m + w, x1 - m - w, z1 - m - w, 1.5 * S),
                 y_on - 0.0004, 0.0008, kenar_mat or M_PIRINC_P, ad=ad + "_kenar")
    if vida:
        for vx in (x0 + 12 * S, x1 - 12 * S):
            silindir(vx, (z0 + z1) / 2, 3.4 * S, y_on - 0.0016, 0.002, M_PIRINC_P, 0.0007, ad="vida")


for s, (bx, by, bg, bh) in sorted(T["baslik"].items()):
    plaka(bx, by, bg, bh, -0.016, 0.014, 5, vida=True, ad="baslik_plaka", mat=M_ABANOZ_MAT, kenar_mat=M_PIRINC_K)
ED, EY, EG, EH = T["etiket"]
for od in T["odul"]:
    plaka(od["x"] + ED, od["y"] + od["h"] + EY, od["g"] + EG, EH, -0.016, 0.012, 3, ad="ad_plaka")
for s, (lx, ly, lg, lh) in sorted(T["levha"].items()):
    plaka(lx, ly, lg, lh, -0.014, 0.012, 3, ad="levha_zemin")

# ------------------------------------------------------------------ pirinc tablo lambalari (her grubun ustunde)
grup("lamba")
ISIKLAR = []
for s, (lx, ly, lg, lh) in sorted(T["lamba"].items()):
    cx, cz = X(lx + lg / 2), Z(ly + lh / 2)
    r = lh * S / 2
    kutu(cx - 0.03, cz + 0.012, cx + 0.03, cz + 0.06, -0.010, 0.010, M_LAMBA, 0.003, ad="lamba_taban")
    cubuk((cx, -0.008, cz + 0.04), (cx, -0.07, cz + 0.055), 0.006, M_LAMBA, ad="lamba_kol")
    cubuk((cx, -0.07, cz + 0.055), (cx, -0.12, cz + r * 0.6), 0.006, M_LAMBA, ad="lamba_kol")
    for dx in (-lg * S * 0.3, lg * S * 0.3):
        cubuk((cx, -0.12, cz + r * 0.6), (cx + dx, -0.12, cz + r * 0.6), 0.005, M_LAMBA, ad="lamba_cubuk")
    bm = bmesh.new()
    n = 20
    yay = [(r * 1.15 * math.cos(math.pi * k / n), r * math.sin(math.pi * k / n)) for k in range(n + 1)]   # ust yarim elips
    on = [bm.verts.new((cx - lg * S / 2, -0.12 + u, cz + v)) for u, v in yay]
    ar = [bm.verts.new((cx + lg * S / 2, -0.12 + u, cz + v)) for u, v in yay]
    for k in range(n):
        bm.faces.new((on[k], on[k + 1], ar[k + 1], ar[k]))
    bm.faces.new(on)
    bm.faces.new(ar[::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    sapka = nesne("lamba_sapka", bm, M_LAMBA, True)
    sol = sapka.modifiers.new("kalinlik", 'SOLIDIFY')
    sol.thickness = 0.003
    golgesiz(kutu(cx - lg * S / 2 + 0.01, cz - 0.004, cx + lg * S / 2 - 0.01, cz + 0.002, -0.12 - r * 0.8, r * 1.6, M_LAMBA_I,
                  ad="lamba_isik"))
    ld = bpy.data.lights.new("lamba_%d" % s, 'AREA')
    ld.shape = 'RECTANGLE'
    ld.size = lg * S * 0.92
    ld.size_y = 0.035
    ld.energy = 26.0 * AYAR["lamba_isik"]
    ld.color = (1.0, 0.82, 0.58)
    try:
        ld.spread = math.radians(120)
    except Exception:
        pass
    lo = bpy.data.objects.new("lamba_%d" % s, ld)
    sc.collection.objects.link(lo)
    lo.location = (cx, -0.12, cz - 0.012)
    hedef = Vector((cx, 0.0, cz - 0.80))   # u192b: plakanin otesine, kartlara
    lo.rotation_euler = (hedef - lo.location).to_track_quat('-Z', 'Y').to_euler()
    ISIKLAR.append(lo)

# ------------------------------------------------------------------ aplikler (gruplarin arasindaki dikmelerde)
for (ax, ay) in T["aplik"]:
    cx, cz = X(ax), Z(ay)
    prizma(yuvarlak_dikdortgen(cx - 0.035, cz - 0.07, cx + 0.035, cz + 0.07, 0.012), -0.030, 0.008, M_LAMBA, 0.002, ad="aplik_taban")
    cubuk((cx, -0.03, cz - 0.02), (cx, -0.085, cz - 0.03), 0.007, M_LAMBA, ad="aplik_kol")
    cubuk((cx, -0.085, cz - 0.03), (cx, -0.10, cz + 0.005), 0.007, M_LAMBA, ad="aplik_kol")
    dik_silindir(cx, -0.10, cz - 0.005, cz + 0.012, 0.018, 0.012, M_LAMBA, 24, ad="aplik_duy")
    golgesiz(torna([(0.078, -0.02), (0.079, -0.016), (0.056, 0.13), (0.055, 0.134)], cx, -0.10, cz, M_ABAJUR, 48, ad="aplik_abajur"))
    golgesiz(dik_silindir(cx, -0.10, cz - 0.021, cz - 0.018, 0.074, 0.074, M_AMPUL, 48, ad="aplik_alt_isik"))   # alttan parlayan agiz
    lp = bpy.data.lights.new("aplik", 'POINT')
    lp.energy = 14.0 * AYAR["aplik_isik"]
    lp.color = (1.0, 0.78, 0.50)
    lp.shadow_soft_size = 0.03
    lo = bpy.data.objects.new("aplik", lp)
    sc.collection.objects.link(lo)
    lo.location = (cx, -0.10, cz + 0.05)
    try:
        lo.visible_camera = False
    except Exception:
        pass
    ISIKLAR.append(lo)


# ------------------------------------------------------------------ oda: solda saksida bitki, sagda dolap, kupa, kitaplar
grup("oda")


def yaprak(taban, yon, uzun, gen, mat, egim=0.25, rulo=0.0):
    """Buyuk incir yapragi: ucu sivri, ortasindan hafif kivrik; taban noktasindan 'yon' dogrultusunda."""
    bm = bmesh.new()
    n = 9
    sol, sag, orta = [], [], []
    for k in range(n + 1):
        t = k / n
        w = gen / 2 * (math.sin(math.pi * t) ** 0.7) * (1.0 - 0.3 * t)
        x = t * uzun
        z = -egim * uzun * t * t
        sol.append(bm.verts.new((x, w, z + w * 0.15)))
        sag.append(bm.verts.new((x, -w, z + w * 0.15)))
        orta.append(bm.verts.new((x, 0.0, z)))
    for k in range(n):
        try:
            bm.faces.new((orta[k], orta[k + 1], sol[k + 1], sol[k]))
            bm.faces.new((orta[k], sag[k], sag[k + 1], orta[k + 1]))
        except ValueError:
            pass
    q = Vector(yon).normalized().to_track_quat('X', 'Z')
    bm.transform(Matrix.Translation(taban) @ q.to_matrix().to_4x4() @ Matrix.Rotation(rulo, 4, 'X'))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    o = nesne("yaprak", bm, mat, True)
    so = o.modifiers.new("kalinlik", 'SOLIDIFY')
    so.thickness = 0.002
    return o


def bitki(bx, by):
    """Siyah sirli saksi, toprak, uc govde ve buyuk yapraklar. Yapraklar duvardaki kartlara tasmaz (x siniri)."""
    z0 = ZEMIN
    torna([(0.15, 0.0), (0.16, 0.012), (0.20, 0.40), (0.215, 0.405), (0.215, 0.43), (0.198, 0.43), (0.19, 0.40)], bx, by, z0, M_SAKSI, 48,
          ad="saksi")
    dik_silindir(bx, by, z0 + 0.39, z0 + 0.402, 0.192, 0.192, M_TOPRAK, 32, ad="toprak")
    sinir = X(0) - 0.08          # duvarin sol kenarinin biraz solu: kartlara ve plakalara tasma yok
    rnd = random.Random(42)
    for g in range(3):
        a = -0.5 + g * 0.5
        uc = Vector((bx + 0.10 * math.sin(a) - 0.04, by + 0.05 * math.cos(a * 2), z0 + 1.15 + 0.25 * g))
        alt = Vector((bx + 0.02 * g, by, z0 + 0.37))
        orta = (alt + uc) / 2 + Vector((0.05 * (g - 1), 0, 0))
        cubuk(alt, orta, 0.012, M_GOVDE, ad="govde")
        cubuk(orta, uc, 0.010, M_GOVDE, ad="govde")
        for k in range(14):
            t = 0.25 + 0.75 * k / 13.0
            p = alt.lerp(orta, min(1.0, t * 2)) if t < 0.5 else orta.lerp(uc, (t - 0.5) * 2)
            ac = rnd.uniform(0, 2 * math.pi)
            yon = Vector((math.cos(ac), math.sin(ac) * 0.8, rnd.uniform(0.15, 0.7)))
            uzun = rnd.uniform(0.20, 0.30) * (1.1 - 0.3 * t)
            uc_x = p.x + yon.normalized().x * uzun + 0.08
            if uc_x > sinir:
                yon.x = -abs(yon.x) - 0.3
                uc_x = p.x + yon.normalized().x * uzun + 0.08
            if uc_x > sinir or p.x > sinir:
                continue
            yaprak(p, yon, uzun, uzun * 0.62, M_YAPRAK[rnd.randrange(len(M_YAPRAK))], rnd.uniform(0.15, 0.45), rnd.uniform(-1.3, 1.3))


def dolap(x0, x1, y0, y1, yuk):
    """Alcak ceviz dolap: govde, kalin ust tabla, iki kapak (aralarinda derz), pirinc tutamaklar, girintili kaide."""
    z0 = ZEMIN
    blok(x0 + 0.03, y0 + 0.04, z0, x1 - 0.03, y1, z0 + 0.07, M_DERZ, ad="dolap_kaide")
    blok(x0, y0, z0 + 0.07, x1, y1, z0 + yuk - 0.035, M_CEVIZ_D, 0.004, ad="dolap_govde")
    blok(x0 - 0.02, y0 - 0.02, z0 + yuk - 0.035, x1 + 0.02, y1, z0 + yuk, M_CEVIZ_Y, 0.008, ad="dolap_tabla")
    orta = (x0 + x1) / 2
    for (a, b) in ((x0 + 0.025, orta - 0.003), (orta + 0.003, x1 - 0.025)):
        blok(a, y0 - 0.008, z0 + 0.10, b, y0 + 0.01, z0 + yuk - 0.07, M_CEVIZ_P, 0.004, ad="dolap_kapak")
        blok(a + 0.05, y0 - 0.014, z0 + 0.16, b - 0.05, y0 - 0.006, z0 + yuk - 0.13, M_CEVIZ_P, 0.008, ad="dolap_kapak_pano")
    for tx in (orta - 0.04, orta + 0.04):
        cubuk((tx, y0 - 0.01, z0 + yuk * 0.58), (tx, y0 - 0.035, z0 + yuk * 0.58), 0.004, M_PIRINC, ad="tutamak_kol")
        kure(tx, y0 - 0.038, z0 + yuk * 0.58, 0.012, M_PIRINC_P, ad="tutamak")
    return z0 + yuk


def kupa(x, y, z):
    """Altin kupa: ceviz kaide, pirinc etiket, ayak, govde ve iki kulp."""
    blok(x - 0.065, y - 0.065, z, x + 0.065, y + 0.065, z + 0.07, M_PLAKET, 0.006, ad="kupa_kaide")
    blok(x - 0.04, y - 0.0665, z + 0.018, x + 0.04, y - 0.064, z + 0.05, M_PIRINC, 0.0008, ad="kupa_etiket")
    p = [(0.05, 0.0), (0.05, 0.012), (0.03, 0.02), (0.012, 0.04), (0.011, 0.09), (0.022, 0.10), (0.012, 0.11), (0.02, 0.125),
         (0.055, 0.15), (0.075, 0.20), (0.082, 0.26), (0.085, 0.29), (0.078, 0.29), (0.072, 0.22)]   # ici oyuk
    torna(p, x, y, z + 0.07, M_ALTIN, 64, ad="kupa")
    for sx in (-1, 1):
        onceki = None
        for k in range(9):
            a = -math.pi / 2 + math.pi * k / 8
            pt = Vector((x + sx * (0.082 + 0.045 * math.cos(a)), y, z + 0.07 + 0.225 + 0.045 * math.sin(a)))
            if onceki is not None:
                cubuk(onceki, pt, 0.0065, M_ALTIN, ad="kupa_kulp")
            onceki = pt


def kitap(x0, x1, y0, y1, z, kal, mat):
    blok(x0, y0, z, x1, y1, z + kal, mat, 0.003, ad="kitap_kapak")
    blok(x0 + 0.004, y0 - 0.001, z + 0.004, x1 - 0.012, y1 - 0.006, z + kal - 0.004, M_SAYFA, 0.0, ad="kitap_sayfa")


BITKI = (SOL + 0.32, -0.34)
KUPA = (X(DW) + 0.30, -0.27)
bitki(*BITKI)
ust = dolap(X(DW) + 0.17, SOL + WM + 0.9, -0.52, -0.02, 0.84)
kupa(KUPA[0], KUPA[1], ust)
kitap(X(DW) + 0.46, X(DW) + 0.76, -0.40, -0.10, ust, 0.05, M_KITAP[0])
kitap(X(DW) + 0.48, X(DW) + 0.74, -0.38, -0.13, ust + 0.05, 0.035, M_KITAP[1])
kitap(X(DW) + 0.47, X(DW) + 0.75, -0.39, -0.11, ust + 0.085, 0.03, M_KITAP[2])


# ------------------------------------------------------------------ simgeler (birim kare [-1, 1], u saga, v yukari)
class Simge:
    """Birim karedeki simge parcalarini dunyaya tasir; her parca bir onceki katmanin onune hafifce kabarir."""

    def __init__(self, cx, cz, yari, y_on, d, mat):
        self.cx, self.cz, self.yari, self.y_on, self.d, self.mat = cx, cz, yari, y_on, d, mat

    def W(self, pts):
        return [(self.cx + u * self.yari, self.cz + v * self.yari) for u, v in pts]

    def parca(self, pts, kat=1.0, mat=None, pah=0.3):
        d = self.d * kat
        return prizma(self.W(pts), self.y_on - d, d, mat or self.mat, pah=d * pah, ad="simge")

    def halka(self, dis, ic, kat=1.0, mat=None):
        d = self.d * kat
        return halka_prizma(self.W(dis), self.W(ic), self.y_on - d, d, mat or self.mat, pah=d * 0.3, ad="simge")


def dik(u0, v0, u1, v1):
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def donmus_dik(cu, cv, w, h, aci):
    ca, sa = math.cos(aci), math.sin(aci)
    out = []
    for u, v in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)):
        out.append((cu + u * ca - v * sa, cv + u * sa + v * ca))
    return out


def s_fatura(s):
    s.parca([(-0.55, 0.85), (0.55, 0.85), (0.55, -0.70), (0.37, -0.86), (0.18, -0.70), (0.0, -0.86), (-0.18, -0.70),
             (-0.37, -0.86), (-0.55, -0.70)])
    for v, w in ((0.55, 0.70), (0.30, 0.70), (0.05, 0.46)):
        s.parca(dik(-0.38, v - 0.05, -0.38 + w, v + 0.05), 1.45)
    s.parca(daire(0.22, -0.40, 0.20, 32), 1.45)


def s_zincir(s):
    for (cu, cv) in ((-0.36, 0.26), (0.36, -0.26)):
        s.halka(daire(cu, cv, 0.48, 40, 0.28, math.radians(35)), daire(cu, cv, 0.30, 40, 0.11, math.radians(35)))
    for (cu, cv, a) in ((0.02, 0.36, 1.2), (0.20, 0.10, 0.35), (-0.18, -0.08, 0.75)):   # kopma kivilcimlari
        s.parca(donmus_dik(cu, cv, 0.22, 0.06, a), 1.2)


def s_takvim(s):
    s.parca(dik(-0.75, -0.80, 0.75, 0.55))
    s.parca(dik(-0.75, 0.28, 0.75, 0.55), 1.3)
    for u in (-0.40, 0.40):
        s.parca(dik(u - 0.07, 0.42, u + 0.07, 0.82), 1.6)
    s.parca(serit([(-0.40, -0.22), (-0.10, -0.50), (0.44, 0.06)], 0.16), 1.5)


def s_buyutec(s):
    s.halka(daire(-0.16, 0.20, 0.60, 48), daire(-0.16, 0.20, 0.42, 48), 1.3)
    s.parca(daire(-0.16, 0.20, 0.42, 48), 0.6)
    s.parca(serit([(0.27, -0.24), (0.78, -0.78)], 0.24), 1.4)


def s_firtina(s):
    s.parca(daire(-0.42, 0.18, 0.32, 36), 1.00)
    s.parca(daire(0.0, 0.36, 0.42, 36), 1.03)
    s.parca(daire(0.42, 0.14, 0.32, 36), 1.06)
    s.parca(yuvarlak_dikdortgen(-0.70, -0.16, 0.70, 0.16, 0.15), 1.09)
    bolt = [(-0.10, 1.0), (0.52, 1.0), (0.16, 0.22), (0.62, 0.22), (-0.30, -1.0), (-0.04, -0.10), (-0.56, -0.10)]
    s.parca([(u * 0.46 + 0.10, v * 0.46 - 0.48) for u, v in bolt], 1.6)


def s_kask(s):
    n = 24
    dome = [(0.70 * math.cos(math.pi * k / n), -0.10 + 0.70 * math.sin(math.pi * k / n)) for k in range(n + 1)]
    s.parca(dome)
    s.parca(dik(0.25, -0.26, 0.98, -0.10), 1.3)
    s.parca(dik(-0.08, -0.10, 0.08, 0.58), 1.3)
    s.parca(serit([(-0.52, -0.12), (-0.26, -0.62), (0.24, -0.62), (0.44, -0.30)], 0.09), 1.0)


def s_kase(s):
    n = 20
    kase = [(0.72 * math.cos(math.pi + math.pi * k / n), -0.05 + 0.62 * math.sin(math.pi + math.pi * k / n)) for k in range(n + 1)]
    s.parca(kase)
    s.parca(dik(-0.82, -0.09, 0.82, 0.04), 1.3)
    s.parca(dik(-0.26, -0.86, 0.26, -0.70), 1.0)
    for u0 in (-0.36, 0.0, 0.36):
        pts = [(u0 + 0.08 * math.sin(k * 1.4), 0.18 + 0.13 * k) for k in range(6)]
        s.parca(serit(pts, 0.09), 1.0)


def s_aksam(s):
    n = 20
    yari = [(0.50 * math.cos(math.pi * k / n), -0.22 + 0.50 * math.sin(math.pi * k / n)) for k in range(n + 1)]
    s.parca(yari)
    for k in range(7):
        a = math.radians(15 + 25 * k)
        s.parca(donmus_dik(0.76 * math.cos(a), -0.22 + 0.76 * math.sin(a), 0.24, 0.08, a), 1.0)
    s.parca(dik(-0.92, -0.32, 0.92, -0.20), 1.3)
    s.parca(dik(-0.62, -0.50, 0.62, -0.42), 1.0)
    s.parca(dik(-0.34, -0.66, 0.34, -0.58), 1.0)


def s_grafik(s):
    for u, h in ((-0.62, 0.30), (-0.14, 0.55), (0.34, 0.85)):
        s.parca(dik(u - 0.15, -0.85, u + 0.15, -0.85 + h), 1.0)
    s.parca(serit([(-0.88, -0.30), (-0.38, -0.62), (0.08, -0.06), (0.80, 0.78)], 0.15, (0.30, 0.40)), 1.6)


def s_ay(s):
    pts = []
    for i in range(36):
        a = math.radians(40 + 280 * i / 35)
        pts.append((0.80 * math.cos(a), 0.80 * math.sin(a)))
    for i in range(36):
        a = math.radians(320 - 280 * i / 35)
        pts.append((0.36 + 0.60 * math.cos(a) * 0.98, 0.60 * math.sin(a) * 0.86))
    t = math.radians(-30)
    pts = [(x * math.cos(t) - z * math.sin(t) - 0.12, x * math.sin(t) + z * math.cos(t)) for x, z in pts]
    s.parca(pts)
    s.parca(yildiz_pts(0.55, 0.52, 0.24, 0.10), 1.2)
    s.parca(yildiz_pts(0.66, -0.20, 0.13, 0.055), 1.2)


def s_bayrak(s):
    s.parca(dik(-0.72, -0.92, -0.62, 0.80), 1.0)
    s.parca(daire(-0.67, 0.86, 0.10, 20), 1.3)
    ust_ = [(-0.62 + 1.44 * k / 12, 0.74 + 0.07 * math.sin(k * 0.9)) for k in range(13)]
    alt_ = [(-0.62 + 1.44 * k / 12, 0.04 + 0.07 * math.sin(k * 0.9)) for k in range(13)]
    s.parca(ust_ + alt_[::-1], 1.15)
    s.parca(yildiz_pts(0.08, 0.40, 0.20, 0.08), 1.5)


def s_yildiz(s):
    s.parca(yildiz_pts(0.0, 0.0, 0.9, 0.38))


SIMGELER = dict(yildiz=s_yildiz, fatura=s_fatura, zincir=s_zincir, takvim=s_takvim, buyutec=s_buyutec, firtina=s_firtina, kask=s_kask,
                kase=s_kase, aksam=s_aksam, grafik=s_grafik, ay=s_ay, bayrak=s_bayrak)


def simge_ciz(ad, cx, cz, boy, y_on, mat, d=None):
    f = SIMGELER.get(ad)
    if f is None:
        yaz("bilinmeyen simge (yildiz cizildi):", ad)
        f = s_yildiz
    f(Simge(cx, cz, boy * S / 2, y_on, d if d is not None else 0.0035, mat))


# ------------------------------------------------------------------ oduller
def civi(cx, cz):
    """Duvara egik cakili civi: yuvarlak bas ve kisa govde."""
    silindir(cx, cz, 5 * S, -0.010, 0.002, M_CIVI, 0.0006, ad="civi_bas")
    cubuk((cx, -0.009, cz), (cx, 0.0, cz - 0.004), 1.3 * S, M_CIVI, ad="civi_govde")


def belge(o):
    """Profilli koyu ahsap cerceve, altin ic cita, paspartu (kesik kenari acik), cam, kagit ve icerik."""
    x, y, g, h = o["x"], o["y"], o["g"], o["h"]
    cx = X(x + g / 2)
    nz = Z(y + CIVI)
    fx0, fx1 = X(x + 12), X(x + g - 12)
    fz1, fz0 = Z(y + 52), Z(y + h - 8)
    civi(cx, nz)
    for fx in (X(x + 40), X(x + g - 40)):
        cubuk((cx, -0.006, nz - 0.002), (fx, -0.006, fz1 - 0.02), 0.9 * S, M_TEL, ad="tel")
    # cerceve: dis profil (kalin, pahli) ve one dogru egimli ic basamak
    k = 12 * S
    halka_prizma(dik_halka(fx0, fz0, fx1, fz1), dik_halka(fx0 + k, fz0 + k, fx1 - k, fz1 - k), -0.032, 0.030, M_CERCEVE, 0.006,
                 ad="cerceve", parca=3)
    halka_prizma(dik_halka(fx0 + 3 * S, fz0 + 3 * S, fx1 - 3 * S, fz1 - 3 * S), dik_halka(fx0 + 8 * S, fz0 + 8 * S, fx1 - 8 * S, fz1 - 8 * S),
                 -0.0345, 0.004, M_CERCEVE, 0.0015, ad="cerceve_sirt")
    ik = 3 * S
    a0, a1, b0, b1 = fx0 + k, fx1 - k, fz0 + k, fz1 - k
    halka_prizma(dik_halka(a0, b0, a1, b1), dik_halka(a0 + ik, b0 + ik, a1 - ik, b1 - ik), -0.0245, 0.020, M_ALTIN, 0.0012, ad="ic_cita")
    # paspartu ve kesik kenari
    pa0, pa1, pb0, pb1 = a0 + ik, a1 - ik, b0 + ik, b1 - ik
    m = 10 * S
    halka_prizma(dik_halka(pa0, pb0, pa1, pb1), dik_halka(pa0 + m, pb0 + m, pa1 - m, pb1 - m), -0.019, 0.004, M_PASPARTU, 0.0006,
                 ad="paspartu")
    w = 1.2 * S
    halka_prizma(dik_halka(pa0 + m - w, pb0 + m - w, pa1 - m + w, pb1 - m + w), dik_halka(pa0 + m, pb0 + m, pa1 - m, pb1 - m),
                 -0.0188, 0.0036, M_PASPARTU_K, ad="paspartu_kesik")
    # cam (paspartunun onunde, altin citanin arkasinda)
    kutu(pa0, pb0, pa1, pb1, -0.0212, 0.0012, M_CAM, ad="cam")
    # kagit
    kutu(pa0, pb0, pa1, pb1, -0.015, 0.008, M_KAGIT, ad="kagit")
    # icerik: simge (altin varak), baslik cizgisi ve satirlar, muhur ve kurdele
    simge_ciz(o["simge"], cx, Z(y + 110), 54, -0.015, M_ALTIN_P, 0.0016)
    kutu(cx - 40 * S, Z(y + 155), cx + 40 * S, Z(y + 150), -0.0153, 0.0003, M_MUREKKEP, ad="satir")
    for (yy, ww) in ((165, 60), (175, 52), (185, 36)):
        kutu(cx - ww * S / 2 - 10 * S, Z(y + yy + 2.5), cx + ww * S / 2 - 10 * S, Z(y + yy), -0.0153, 0.0003, M_MUREKKEP, ad="satir")
    mx, mz = X(x + 138), Z(y + 196)
    for sx in (-1, 1):
        prizma([(mx + sx * 3 * S, mz), (mx + sx * 12 * S, mz - 22 * S), (mx + sx * 7 * S, mz - 18 * S), (mx + sx * 4 * S, mz - 23 * S),
                (mx, mz - 2 * S)], -0.0157, 0.0006, M_MUHUR, ad="kurdele")
    silindir(mx, mz, 13 * S, -0.0172, 0.0014, M_ALTIN_P, 0.0005, ad="muhur")
    simge_ciz("yildiz", mx, mz, 15, -0.0172, M_ALTIN, 0.0006)


def plaket(o):
    x, y, g, h = o["x"], o["y"], o["g"], o["h"]
    cx = X(x + g / 2)
    civi(cx, Z(y + CIVI))       # plaketin arkasinda kalir (bos haliyle ayni yerde)
    bx0, bx1, bz1, bz0 = X(x + 15), X(x + g - 15), Z(y + 8), Z(y + h - 12)
    prizma(yuvarlak_dikdortgen(bx0, bz0, bx1, bz1, 14 * S), -0.026, 0.024, M_PLAKET, 0.007, ad="plaket_zemin", parca=4)
    p = 17 * S
    px0, px1, pz0, pz1 = bx0 + p, bx1 - p, bz0 + 42 * S, bz1 - p
    prizma(yuvarlak_dikdortgen(px0, pz0, px1, pz1, 5 * S), -0.0295, 0.0035, M_PIRINC, 0.0012, ad="plaka")
    m = 6 * S
    halka_prizma(dik_halka(px0 + m, pz0 + m, px1 - m, pz1 - m), dik_halka(px0 + m + S * 1.5, pz0 + m + S * 1.5, px1 - m - S * 1.5, pz1 - m - S * 1.5),
                 -0.0298, 0.0004, M_PIRINC_K, ad="kazima")
    simge_ciz(o["simge"], cx, (pz0 + pz1) / 2 + 12 * S, 76, -0.0295, M_PIRINC_P, 0.0035)
    for vx in (px0 + 9 * S, px1 - 9 * S):
        for vz in (pz0 + 9 * S, pz1 - 9 * S):
            silindir(vx, vz, 3.5 * S, -0.0315, 0.002, M_PIRINC_P, 0.0008, ad="vida")
    lz1, lz0 = bz0 + 34 * S, bz0 + 12 * S
    prizma(yuvarlak_dikdortgen(cx - 58 * S, lz0, cx + 58 * S, lz1, 3 * S), -0.0285, 0.0025, M_PIRINC, 0.0008, ad="isim_levha")
    for (dz, ww) in ((15, 80), (8, 52)):
        kutu(cx - ww * S / 2, lz0 + (dz - 1) * S, cx + ww * S / 2, lz0 + (dz + 1.5) * S, -0.0289, 0.0004, M_PIRINC_K, ad="satir")


def madalya(o):
    x, y, g, h = o["x"], o["y"], o["g"], o["h"]
    cx = X(x + g / 2)
    nz = Z(y + CIVI)
    kenar, orta = KURDELE.get(o["simge"], ('#A3262B', '#F3EAD3'))
    mk = malzeme("kurdele_k_" + kenar, kenar, 0.6, 0.0, 0.0, parlak=0.8)
    mo = malzeme("kurdele_o_" + orta, orta, 0.6, 0.0, 0.0, parlak=0.8)
    w = 30 * S
    zt, zb, uc = nz + 4 * S, Z(y + 128), Z(y + 142)

    def vz(u):   # alt kenar: kenarlarda zb, ortada V ucu (uc)
        return zb - (1.0 - min(1.0, abs(u - cx) / w)) * (zb - uc)

    for k, mat in enumerate((mk, mo, mk)):   # uc serit: kenar, orta, kenar
        u0 = cx - w + k * (w * 2 / 3)
        u1 = u0 + w * 2 / 3
        pts = [(u0, zt), (u1, zt), (u1, vz(u1))]
        if u0 < cx < u1:
            pts.append((cx, uc))
        pts.append((u0, vz(u0)))
        prizma(pts, -0.008 - 0.0002 * k, 0.003, mat, 0.0008, ad="kurdele")
    kutu(cx - w - 2 * S, nz - 3 * S, cx + w + 2 * S, nz + 8 * S, -0.0115, 0.004, mk, 0.0015, ad="kivrim")
    silindir(cx, nz + 1 * S, 5 * S, -0.0135, 0.002, M_CIVI, 0.0006, ad="civi_bas")
    cubuk((cx, -0.009, nz), (cx, 0.0, nz - 0.004), 1.3 * S, M_CIVI, ad="civi_govde")
    hz = uc - 6 * S
    halka_prizma(daire(cx, hz, 8 * S, 24), daire(cx, hz, 5 * S, 24), -0.012, 0.003, M_ALTIN, 0.0008, ad="halka")
    mz = Z(y + 200)
    R = 56 * S
    silindir(cx, mz, R, -0.016, 0.010, M_ALTIN, 0.002, parca=64, ad="madalya")
    halka_prizma(daire(cx, mz, R - 1 * S, 64), daire(cx, mz, R - 9 * S, 64), -0.0185, 0.0025, M_ALTIN_P, 0.0009, ad="madalya_kenar")
    for k in range(40):   # kenar boncuklari
        a = 2 * math.pi * k / 40
        kure(cx + (R - 13 * S) * math.cos(a), -0.0165, mz + (R - 13 * S) * math.sin(a), 1.8 * S, M_ALTIN_P, (1, 0.6, 1), ad="boncuk")
    simge_ciz(o["simge"], cx, mz, 62, -0.016, M_ALTIN_P, 0.004)


TURLER = dict(belge=belge, plaket=plaket, madalya=madalya)


# ------------------------------------------------------------------ izler (bos civi ve soluk iz)
def iz_sekli(pts, ad, toz_ust=True):
    """Duvarda odulun ardinda kalan soluk iz: uc kat ust uste cok saydam acik leke (kenari yumusak), istenirse ust kenarinda
    ince toz cizgisi. Golge birakmaz."""
    c = Vector((sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)))
    yari = min(max(abs(p[0] - c.x) for p in pts), max(abs(p[1] - c.y) for p in pts))
    for kat in range(3):
        k = max(0.0, 1.0 - (kat * 2.5) * S / max(yari, 1e-4))
        sek = [tuple(c + (Vector(p) - c) * k) for p in pts]
        golgesiz(prizma(sek, -0.0006 - 0.0002 * kat, 0.0001, M_IZ, ad=ad + "_ic"))
    if toz_ust:
        ust_z = max(p[1] for p in pts)
        xs = [p[0] for p in pts if abs(p[1] - ust_z) < 3 * S]
        if len(xs) >= 2:
            golgesiz(kutu(min(xs) + 2 * S, ust_z - 0.6 * S, max(xs) - 2 * S, ust_z + 1.2 * S, -0.0013, 0.0002, M_TOZ, ad=ad + "_toz"))


def iz(o):
    x, y, g, h, tur = o["x"], o["y"], o["g"], o["h"], o["tur"]
    cx = X(x + g / 2)
    civi(cx, Z(y + CIVI))
    if tur == "belge":
        iz_sekli(dik_halka(X(x + 12), Z(y + h - 8), X(x + g - 12), Z(y + 52)), "iz")
    elif tur == "plaket":
        iz_sekli(yuvarlak_dikdortgen(X(x + 15), Z(y + h - 12), X(x + g - 15), Z(y + 8), 14 * S), "iz", False)
    else:
        w = 30 * S
        iz_sekli([(cx - w, Z(y + CIVI - 4)), (cx + w, Z(y + CIVI - 4)), (cx + w, Z(y + 128)), (cx, Z(y + 142)), (cx - w, Z(y + 128))],
                 "iz_kurdele", False)
        iz_sekli(daire(cx, Z(y + 200), 56 * S, 48), "iz_madalya", False)


def levha_ciz(lx, ly, lg, lh, bos):
    """Sayfa bonusu: koyu zemin sahnede (plaka). Tamamlaninca ustune pirinc levha vidalanir; bossa yalniz vida delikleri ve
    soluk iz."""
    y_on = -0.014
    x0, z1 = duz(X(lx), Z(ly), y_on)
    x1, z0 = duz(X(lx + lg), Z(ly + lh), y_on)
    p = 7 * S
    x0, x1, z0, z1 = x0 + p, x1 - p, z0 + p, z1 - p
    vidalar = [(x0 + 9 * S, (z0 + z1) / 2), (x1 - 9 * S, (z0 + z1) / 2)]
    if bos:
        for kat in range(2):
            k = kat * 2 * S
            golgesiz(prizma(yuvarlak_dikdortgen(x0 + k, z0 + k, x1 - k, z1 - k, 3 * S), y_on - 0.0004 - 0.0002 * kat, 0.0001, M_IZ,
                            ad="levha_iz"))
        for vx, vz_ in vidalar:
            golgesiz(silindir(vx, vz_, 2.2 * S, y_on - 0.0003, 0.0002, M_DELIK, ad="vida_deligi"))
        return
    prizma(yuvarlak_dikdortgen(x0, z0, x1, z1, 3 * S), y_on - 0.004, 0.004, M_PIRINC, 0.0015, ad="levha")
    m = 4 * S
    halka_prizma(dik_halka(x0 + m, z0 + m, x1 - m, z1 - m), dik_halka(x0 + m + S * 1.5, z0 + m + S * 1.5, x1 - m - S * 1.5, z1 - m - S * 1.5),
                 y_on - 0.0042, 0.0004, M_PIRINC_K, ad="kazima")
    for vx, vz_ in vidalar:
        silindir(vx, vz_, 3.2 * S, y_on - 0.0058, 0.002, M_PIRINC_P, 0.0007, ad="vida")


# Hepsi bir kez kurulur; render'da yalniz istenen grup gorunur
for od in T["odul"]:
    grup("odul_" + od["id"])
    f = TURLER.get(od["tur"])
    if f is None:
        yaz("bilinmeyen odul turu (belge cizildi):", od["tur"], od["id"])
        f = belge
    f(od)
    grup("bos_" + od["id"])
    iz(od)
lv = T["levha"].get(0)
if lv:
    grup("levha")
    levha_ciz(*lv, bos=False)
    grup("levha_iz")
    levha_ciz(*lv, bos=True)
_grup = None
yaz("sahne kuruldu:", len(bpy.data.objects), "nesne")

# ------------------------------------------------------------------ isiklar
dunya = sc.world or bpy.data.worlds.new("dunya")
sc.world = dunya
try:
    dunya.use_nodes = True
except Exception:
    pass
bg = dunya.node_tree.nodes.get("Background")
if bg:
    bg.inputs[0].default_value = (0.30, 0.24, 0.18, 1.0)
    bg.inputs[1].default_value = 0.02


def yone(o, hedef):
    o.rotation_euler = (Vector(hedef) - Vector(o.location)).to_track_quat('-Z', 'Y').to_euler()


def alan(ad, enerji, boy, konum, hedef, renk=(1.0, 0.95, 0.88)):
    l = bpy.data.lights.new(ad, "AREA")
    l.energy, l.size, l.color = enerji, boy, renk
    o = bpy.data.objects.new(ad, l)
    sc.collection.objects.link(o)
    o.location = konum
    yone(o, hedef)
    try:
        o.visible_camera = False
    except Exception:
        pass
    return o


def spot(ad, enerji, konum, hedef, aci=60.0, harman=0.7, renk=(1.0, 0.83, 0.62), yumusak=0.12):
    l = bpy.data.lights.new(ad, "SPOT")
    l.energy = enerji
    l.spot_size = math.radians(aci)
    l.spot_blend = harman
    l.shadow_soft_size = yumusak
    l.color = renk
    o = bpy.data.objects.new(ad, l)
    sc.collection.objects.link(o)
    o.location = konum
    yone(o, hedef)
    try:
        o.visible_camera = False
    except Exception:
        pass
    return o


# Onden cok hafif oda isigi (karanlik kenarlar okunur kalsin, ama ortami aydinlatmasin)
alan("dolgu", 45.0 * AYAR["dolgu_isik"], 4.0, (CAMX + 0.8, -DIST - 1.0, CAMZ + 0.9), (CAMX, 0.0, CAMZ), (1.0, 0.90, 0.78))
# Her grubun ustunde tavandan bir spot: grubun ortasinda yumusak sicak isik havuzu, gruplarin arasi ve kenarlar karanlik
for s_no in sorted(T["lamba"]):
    yuvalar = [od for od in T["odul"] if od["sayfa"] == s_no]
    if not yuvalar:
        continue
    gx_ = (min(od["x"] for od in yuvalar) + max(od["x"] + od["g"] for od in yuvalar)) / 2.0
    gy_ = (min(od["y"] for od in yuvalar) + max(od["y"] + od["h"] for od in yuvalar)) / 2.0
    spot("tavan_spot_%d" % s_no, 240.0 * AYAR["spot_isik"], (X(gx_), -1.5, TAVAN - 0.02), (X(gx_), 0.0, Z(gy_) - 0.05), 64.0, 0.75)
# Kose spotlari: bitkinin yapraklarina ve dolabin ustundeki kupaya
spot("bitki_spot", 70.0 * AYAR["kose_isik"], (BITKI[0] + 0.7, -1.6, TAVAN - 0.02), (BITKI[0], BITKI[1], ZEMIN + 0.9), 40.0, 0.8)
spot("kupa_spot", 90.0 * AYAR["kose_isik"], (KUPA[0] + 0.1, -1.3, TAVAN - 0.02), (KUPA[0], KUPA[1], ust + 0.12), 36.0, 0.8)


def yansima_paneli(ad, konum, boyut, guc, aci_y=None):
    """Kameraya ve dagilan isiga gorunmeyen, yalniz metalde ve camda yansiyan parlak panel."""
    me = bpy.data.meshes.new(ad)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    bm.to_mesh(me)
    bm.free()
    p = bpy.data.objects.new(ad, me)
    sc.collection.objects.link(p)
    p.location = konum
    p.scale = (boyut[0], boyut[1], 1)
    if aci_y is None:
        p.rotation_euler = (Vector((0.0, 0.0, 0.0)) - Vector(konum)).to_track_quat('Z', 'Y').to_euler()
    else:
        p.rotation_euler = (-math.pi / 2, aci_y, 0.0)     # normal +Y (duvara bakar), duzlemde egik serit
    m = bpy.data.materials.new(ad)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    for nd in list(nt.nodes):
        nt.nodes.remove(nd)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = (1.0, 0.93, 0.82, 1.0)
    em.inputs[1].default_value = guc * AYAR["yansima"]
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], out.inputs[0])
    me.materials.append(m)
    for ozellik in ("visible_camera", "visible_diffuse", "visible_shadow", "visible_transmission", "visible_volume_scatter"):
        try:
            setattr(p, ozellik, False)
        except Exception:
            pass
    return p


yansima_paneli("panel_ust", (CAMX - 1.2, -4.5, 3.2), (6.0, 1.4), 4.0)
yansima_paneli("panel_yan", (CAMX + 4.5, -4.0, 0.6), (1.2, 3.5), 2.0)
# Cerceve camlarinda soldan saga inen yumusak pencere yansimasi (kameranin arkasinda, egik ince serit)
yansima_paneli("cam_seridi", (CAMX - 1.6, -DIST - 0.6, CAMZ + 0.6), (0.9, 9.0), 1.6, aci_y=0.55)

# ------------------------------------------------------------------ kamera ve render ayarlari
kam = bpy.data.cameras.new("kamera")
kam.type = 'PERSP'
kam.sensor_fit = 'HORIZONTAL'
kam.sensor_width = 36.0
kam.lens = 36.0 * DIST / WM
kam.clip_start = 0.1
kam.clip_end = 50.0
ko = bpy.data.objects.new("kamera", kam)
sc.collection.objects.link(ko)
ko.location = (CAMX, -DIST, CAMZ)
ko.rotation_euler = (math.pi / 2, 0, 0)
sc.camera = ko
yaz("kamera: lens %.1f mm, uzaklik %.1f m, sahne duvarda %.2f x %.2f m" % (kam.lens, DIST, WM, HM))

r = sc.render
r.engine = 'CYCLES'
try:
    sc.cycles.use_denoising = True
except Exception:
    pass
for ad_, deger in (("max_bounces", 6), ("diffuse_bounces", 3), ("glossy_bounces", 3), ("transparent_max_bounces", 12),
                   ("caustics_reflective", False), ("caustics_refractive", False), ("blur_glossy", 1.0)):
    try:
        setattr(sc.cycles, ad_, deger)
    except Exception:
        pass
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    if prefs.compute_device_type and prefs.compute_device_type != 'NONE':
        sc.cycles.device = 'GPU'
except Exception:
    pass
try:
    r.use_persistent_data = True
except Exception:
    pass
r.resolution_percentage = 100
r.image_settings.file_format = 'PNG'
try:
    r.image_settings.compression = int(AYAR["png_sikistirma"])
except Exception:
    pass
for vt in ('Khronos PBR Neutral', 'AgX', 'Standard'):
    try:
        sc.view_settings.view_transform = vt
        break
    except Exception:
        pass
try:
    sc.view_settings.look = 'None'
except Exception:
    pass
sc.view_settings.exposure = float(AYAR["pozlama"])


def goster(ad):
    """Yalniz istenen grup gorunur; duvar ve oda ya kendileri (ad == 'sahne') ya da golge yakalayici."""
    sahne_modu = ad == "sahne"
    for g, nesneler in GRUP.items():
        gor = g == ad or g in ("duvar", "oda", "lamba")
        for o in nesneler:
            o.hide_render = not gor
    for o in DUVAR_NESNE:
        try:
            o.is_shadow_catcher = not sahne_modu
        except Exception:
            pass
    for o in LAMBA_NESNE:
        try:
            o.visible_camera = sahne_modu   # odul render'inda lamba gorunmez ama isigi ve golgesi ayni
        except Exception:
            pass


def render_sahne():
    goster("sahne")
    r.use_border = False
    r.film_transparent = False
    r.image_settings.color_mode = 'RGB'
    r.resolution_x, r.resolution_y = SG, SY
    sc.cycles.samples = int(AYAR["ornek_sahne"])
    yol = os.path.join(CIKTI, "sahne.png")
    r.filepath = yol
    bpy.ops.render.render(write_still=True)
    mb = os.path.getsize(yol) / 1048576.0 if os.path.exists(yol) else 0.0
    yaz("yazildi sahne.png %dx%d %.1f MB" % (SG, SY, mb) + ("  UYARI: 10 MB'tan buyuk" if mb > 10 else ""))
    eski = os.path.join(CIKTI, "duvar.png")
    for f in (eski, eski + ".meta"):
        try:
            if os.path.exists(f):
                os.remove(f)
                yaz("eski dosya silindi:", os.path.basename(f))
        except Exception as e:
            yaz("silinemedi:", f, e)


def render_kirp(ad, dosya, x, y, g, h):
    """Ayni kamerayla sahnenin (x, y, g, h) duvar dikdortgenini kirparak cizer (saydam; duvar golge yakalayici)."""
    goster(ad)
    olc = float(AYAR["odul_olcek"])
    r.film_transparent = True
    r.image_settings.color_mode = 'RGBA'
    r.resolution_x, r.resolution_y = int(round(SG * olc)), int(round(SY * olc))
    u0 = (X(x) - SOL) / WM
    u1 = (X(x + g) - SOL) / WM
    v0 = (UST - Z(y)) / HM
    v1 = (UST - Z(y + h)) / HM
    r.use_border = True
    r.use_crop_to_border = True
    r.border_min_x, r.border_max_x = max(0.0, u0), min(1.0, u1)
    r.border_min_y, r.border_max_y = max(0.0, 1.0 - v1), min(1.0, 1.0 - v0)
    sc.cycles.samples = int(AYAR["ornek_odul"])
    r.filepath = os.path.join(CIKTI, dosya)
    bpy.ops.render.render(write_still=True)
    yaz("yazildi", dosya, "~%dx%d" % (round((u1 - u0) * r.resolution_x), round((v1 - v0) * r.resolution_y)))


os.makedirs(CIKTI, exist_ok=True)
if istendi("sahne"):
    render_sahne()
for od in T["odul"]:
    if istendi(od["id"]):
        render_kirp("odul_" + od["id"], "odul_%s.png" % od["id"], od["x"], od["y"], od["g"], od["h"])
        render_kirp("bos_" + od["id"], "bos_%s.png" % od["id"], od["x"], od["y"], od["g"], od["h"])
if lv and istendi("levha"):
    render_kirp("levha", "levha.png", *lv)
    render_kirp("levha_iz", "levha_iz.png", *lv)
r.use_border = False

print("ODUL DUVARI BITTI %.0f sn -> %s" % (time.time() - _T0, CIKTI))
