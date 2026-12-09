# -*- coding: utf-8 -*-
"""Kurye Tycoon - Odul duvari (u189): Ustalik albumunun kartlari bir kurye sirketi ofisinin odul duvarinda.
Unity: Kurye Tycoon > Blender > Odul duvarini uret. Blender 4.x arka planda (-b) calisir; Text Editor'den de olur.

Yerlesim: Resources/UI/OdulDuvari/yerlesim.txt (Scripts/UI/Arayuz/UiAlbum.cs de ayni tabloyu okur; birim duvar pikseli).
Duvar: sicak ceviz lambri (dikey tahtalar, aralarinda derz), gruplari ayiran yatay citalar, her grubun ustunde pirinc
tablo lambasi (aplik): lambanin altindaki alan isigi duvarda asagi dogru bir isik havuzu birakir.
u189 duzeltme: duvar yatay (2048 x 1024; uc grup yan yana), koyu ceviz; pozlama dusuk (ilk surum asiri parlak ve pembe
cikiyordu), metaller kameraya gorunmeyen parlak panelleri yansitir; bos izler golge birakmaz (koyu blok degil, soluk leke).
Odul turleri (tablodaki tur):
  belge   - cerceveli sertifika (ceviz cerceve, altin ic cita, krem kagit, altin varak simge, muhur ve kurdele), tel ile civide
  plaket  - ceviz zemin uzerinde pirinc plaket (kabartma simge, kazinmis satirlar, dort vida); civinin onunde durur
  madalya - civiye asili cizgili kurdele, halka ve altin madalya (kenar seridi, kabartma simge)
Simgeler (tablodaki simge): fatura, zincir, takvim, buyutec, firtina, kask, kase, aksam, grafik, ay, bayrak.
Ciktilar Resources/UI/OdulDuvari/ (saydam zemin; .meta dosyalarini Unity uretir):
  duvar.png            - duvarin tamami (lambalar, citalar; odulsuz), tablodaki duvar boyutunda
  odul_<id>.png        - asili odul (civi, tel / kurdele ve duvara dusen golgesiyle), yuvanin boyutunda
  bos_<id>.png         - bos civi ve duvarda odulun soluk izi (uzun sure asili kalip kaldirilmis bir seyin izi)
  levha.png, levha_iz.png - sayfa bonusunun pirinc levhasi ve bos hali (vida delikleri, soluk iz)
Odul ve iz render'larinda duvar "golge yakalayici"dir: PNG'de yalniz nesne ve duvara dusen golgesi kalir, duvar.png'nin
ustune tam oturur (ayni isiklar, ayni ortografik kamera, piksel piksel ayni olcek).
Ortam degiskenleri: KURYE_TYCOON_KOK (Unity verir), KURYE_ODUL_SADECE (virgulle: duvar, levha, <kart id>),
KURYE_ODUL_ORNEK (ornek sayisi, 64), KURYE_ODUL_POZ (pozlama, -0.3; duvar karanliksa artir).
Eksenler: x saga, z yukari, duvar y = 0 duzleminde, nesneler duvarin onunde (y < 0), kamera -Y'den bakar.
"""
import bpy, bmesh, math, os, time
from mathutils import Vector, Matrix

_T0 = time.time()
kok = os.environ.get("KURYE_TYCOON_KOK") or r"C:\UnityProjectsSSD\KuryeTycoon\Assets\KuryeTycoon"
CIKTI = os.path.join(kok, "Resources", "UI", "OdulDuvari")
TABLO = os.path.join(CIKTI, "yerlesim.txt")
SADECE = set(s.strip() for s in os.environ.get("KURYE_ODUL_SADECE", "").split(",") if s.strip())
ORNEK = int(os.environ.get("KURYE_ODUL_ORNEK", "64") or 64)
POZ = float(os.environ.get("KURYE_ODUL_POZ", "-0.3") or -0.3)
S = 0.002          # bir duvar pikseli kac metre (2048 px = 4.1 m)


def yaz(*a):
    print("[odul_duvari %6.1fs]" % (time.time() - _T0), *a)


# ------------------------------------------------------------------ yerlesim tablosu
def tablo_oku(yol):
    t = dict(duvar=(2048, 1024), civi=16, ray=[], sutun=[], lamba={}, baslik={}, levha={}, odul=[])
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
                elif k == "ray":
                    t["ray"].append((int(a[0]), int(a[1])))
                elif k == "sutun":
                    t["sutun"].append((int(a[0]), int(a[1])))
                elif k in ("lamba", "baslik", "levha"):
                    t[k][int(a[0])] = tuple(int(v) for v in a[1:5])
                elif k == "odul":
                    t["odul"].append(dict(id=a[0], sayfa=int(a[1]), tur=a[2], simge=a[3],
                                          x=int(a[4]), y=int(a[5]), g=int(a[6]), h=int(a[7])))
            except (IndexError, ValueError):
                yaz("tabloda bozuk satir atlandi:", satir.strip())
    return t


T = tablo_oku(TABLO)
DW, DH = T["duvar"]
CIVI = T["civi"]
yaz("tablo:", len(T["odul"]), "odul, duvar", DW, "x", DH)


def X(px):
    return (px - DW / 2.0) * S


def Z(py):
    return (DH / 2.0 - py) * S


def istendi(ad):
    return not SADECE or ad in SADECE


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


_MAL = {}


def malzeme(ad, renk, puruz=0.5, metal=0.0, cila=0.0, alfa=1.0, isik=0.0):
    anahtar = (ad, renk, puruz, metal, cila, alfa, isik)
    if anahtar in _MAL:
        return _MAL[anahtar]
    m = bpy.data.materials.new("odul_" + ad)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = hx(renk)
    p.inputs["Roughness"].default_value = puruz
    p.inputs["Metallic"].default_value = metal
    girdi(p, ("Coat Weight", "Clearcoat"), cila)
    girdi(p, ("Coat Roughness", "Clearcoat Roughness"), 0.12)
    if alfa < 1.0:
        girdi(p, ("Alpha",), alfa)
        try:
            m.blend_method = 'BLEND'
        except Exception:
            pass
    if isik > 0:
        girdi(p, ("Emission Color", "Emission"), hx(renk))
        girdi(p, ("Emission Strength",), isik)
    m.diffuse_color = hx(renk)
    _MAL[anahtar] = m
    return m


def ahsap(ad, koyu, acik, puruz=0.42, cila=0.25, olcek=(60.0, 60.0, 3.0)):
    """Dunya konumuna bagli gurultuyle damarli ahsap (damarlar dikey: z ekseninde uzun)."""
    m = bpy.data.materials.new("odul_" + ad)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    p.inputs["Roughness"].default_value = puruz
    girdi(p, ("Coat Weight", "Clearcoat"), cila)
    girdi(p, ("Coat Roughness", "Clearcoat Roughness"), 0.2)
    try:
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = olcek
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 4.0
        girdi(nz, ("Detail",), 10.0)
        girdi(nz, ("Distortion",), 3.0)
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.30
        cr.color_ramp.elements[0].color = hx(koyu)
        cr.color_ramp.elements[1].position = 0.72
        cr.color_ramp.elements[1].color = hx(acik)
        nt.links.new(geo.outputs["Position"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
        nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], p.inputs["Base Color"])
    except Exception as e:
        yaz("ahsap dokusu kurulamadi (duz renk):", e)
        p.inputs["Base Color"].default_value = hx(koyu)
    m.diffuse_color = hx(koyu)
    return m


# ------------------------------------------------------------------ sahne
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene
GRUP = {}            # grup adi -> nesneler (render'da gizle / goster)
DUVAR_NESNE = []     # duvarin kendisi (odul render'larinda golge yakalayici)
LAMBA_NESNE = []     # lamba govdeleri (odul render'larinda kameraya gorunmez, golge verir)
_grup = None


def grup(ad):
    global _grup
    _grup = ad
    GRUP.setdefault(ad, [])


def nesne(ad, bm, mat, yumusak=False):
    me = bpy.data.meshes.new(ad)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = yumusak
    me.materials.append(mat)
    o = bpy.data.objects.new(ad, me)
    sc.collection.objects.link(o)
    if _grup is not None:
        GRUP[_grup].append(o)
    return o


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


def kutu(x0, z0, x1, z1, y_on, d, mat, pah=0.0, ad="kutu"):
    """Dunya koordinatinda kutu: x0..x1, z0..z1; on yuzu y_on, arkaya dogru d kalinlik (y_on .. y_on + d)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.transform(Matrix.Translation(((x0 + x1) / 2, y_on + d / 2, (z0 + z1) / 2)) @
                 Matrix.Diagonal((abs(x1 - x0), d, abs(z1 - z0), 1.0)))
    o = nesne(ad, bm, mat)
    return pahla(o, pah)


def prizma(pts, y_on, d, mat, pah=0.0, ad="prizma", yumusak=False):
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
    return pahla(o, pah, 2, 30.0)


def halka_prizma(dis, ic, y_on, d, mat, pah=0.0, ad="halka"):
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
    return pahla(o, pah, 2, 30.0)


def silindir(x, z, r, y_on, d, mat, pah=0.0, r2=None, parca=40, ad="silindir"):
    """Ekseni Y olan silindir (one bakan disk): y_on'dan arkaya d."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=parca, radius1=r,
                          radius2=(r if r2 is None else r2), depth=d)
    # koni +Z boyunca; -90 derece X donusuyle +Y'ye yatar (radius1 arkada)
    bm.transform(Matrix.Translation((x, y_on + d / 2, z)) @ Matrix.Rotation(-math.pi / 2, 4, 'X'))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    o = nesne(ad, bm, mat, True)
    return pahla(o, pah, 2, 40.0)


def cubuk(p0, p1, r, mat, ad="cubuk"):
    """Iki nokta arasinda ince silindir (tel, direk)."""
    a, b = Vector(p0), Vector(p1)
    v = b - a
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=12, radius1=r, radius2=r, depth=v.length)
    q = v.to_track_quat('Z', 'Y')
    bm.transform(Matrix.Translation((a + b) / 2) @ q.to_matrix().to_4x4())
    o = nesne(ad, bm, mat, True)
    return o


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


# ------------------------------------------------------------------ malzemeler
PAL = dict(
    derz='#24150C', ray='#3E2615', lamba='#B8914A', lamba_i='#FFE2A8',
    ceviz='#4A2C18', ceviz_a='#6E4426', cerceve='#33200F', altin='#D99A1E', altin_p='#F2BA2E',
    kagit='#EFE3C4', murekkep='#2E2620', muhur='#9E1B22', pirinc='#B07A26', pirinc_p='#D9A23A', pirinc_k='#5E3F12',
    civi='#8A9099', tel='#A9AEB6', iz_ic='#B07A4C', iz_kenar='#E6D2B0',
)
M_DERZ = malzeme("derz", PAL['derz'], 0.8)
M_TAHTA = [ahsap("tahta_%d" % i, k, a, 0.48, 0.18) for i, (k, a) in enumerate((('#2E1809', '#4A2A14'), ('#281407', '#432511'),
                                                                                 ('#331B0B', '#512E16'), ('#2B1608', '#46280F')))]
M_RAY = ahsap("ray", '#1E0F05', '#33190A', 0.35, 0.4)
M_LAMBA = malzeme("lamba", PAL['lamba'], 0.28, 1.0)
M_LAMBA_I = malzeme("lamba_ic", PAL['lamba_i'], 0.5, 0.0, 0.0, 1.0, 6.0)
M_CEVIZ = ahsap("plaket", '#24120A', '#3F2112', 0.28, 0.7, (90.0, 90.0, 6.0))
M_CERCEVE = ahsap("cerceve", '#180B04', '#30180A', 0.28, 0.7, (120.0, 120.0, 120.0))
M_ALTIN = malzeme("altin", PAL['altin'], 0.24, 1.0)
M_ALTIN_P = malzeme("altin_p", PAL['altin_p'], 0.12, 1.0)
M_KAGIT = malzeme("kagit", PAL['kagit'], 0.65)
M_MUREKKEP = malzeme("murekkep", PAL['murekkep'], 0.7)
M_MUHUR = malzeme("muhur", PAL['muhur'], 0.35, 0.0, 0.3)
M_PIRINC = malzeme("pirinc", PAL['pirinc'], 0.26, 1.0)
M_PIRINC_P = malzeme("pirinc_p", PAL['pirinc_p'], 0.12, 1.0)
M_PIRINC_K = malzeme("pirinc_k", PAL['pirinc_k'], 0.45, 1.0)
M_CIVI = malzeme("civi", PAL['civi'], 0.3, 1.0)
M_TEL = malzeme("tel", PAL['tel'], 0.25, 1.0)
M_IZ_IC = malzeme("iz_ic", PAL['iz_ic'], 0.9, 0.0, 0.0, 0.10)       # gunes gormemis, biraz acik/temiz leke
M_IZ_KENAR = malzeme("iz_kenar", PAL['iz_kenar'], 0.9, 0.0, 0.0, 0.18)   # ince toz kenari
M_DELIK = malzeme("delik", '#120A05', 0.9)
KURDELE = {   # madalya kurdelesi: (kenar, orta)
    'grafik': ('#1F6B43', '#F0C766'), 'ay': ('#1B2550', '#C9A043'), 'bayrak': ('#A3262B', '#F3EAD3'),
}

# ------------------------------------------------------------------ duvar
grup("duvar")
duvar_x0, duvar_x1, duvar_z0, duvar_z1 = X(0), X(DW), Z(DH), Z(0)
DUVAR_NESNE.append(kutu(duvar_x0 - 0.2, duvar_z0 - 0.2, duvar_x1 + 0.2, duvar_z1 + 0.2, 0.006, 0.02, M_DERZ, ad="duvar_arka"))
TAHTA = 64      # px
i = 0
px = -TAHTA // 2
while px < DW + TAHTA:
    t = kutu(X(px + 1.5), duvar_z0 - 0.2, X(px + TAHTA - 1.5), duvar_z1 + 0.2, 0.0, 0.006, M_TAHTA[(i * 3 + i // 4) % 4], 0.0018,
             ad="tahta")
    DUVAR_NESNE.append(t)
    px += TAHTA
    i += 1
for (ry, rh) in T["ray"]:
    DUVAR_NESNE.append(kutu(duvar_x0 - 0.2, Z(ry + rh), duvar_x1 + 0.2, Z(ry), -0.018, 0.018, M_RAY, 0.004, ad="ray"))
for (sx, sg) in T["sutun"]:
    DUVAR_NESNE.append(kutu(X(sx), duvar_z0 - 0.2, X(sx + sg), duvar_z1 + 0.2, -0.014, 0.014, M_RAY, 0.003, ad="sutun"))

# Tablo lambalari (aplik) ve isiklari
grup("lamba")
LAMBA_ISIK = []
for s, (lx, ly, lg, lh) in sorted(T["lamba"].items()):
    cx, cz = X(lx + lg / 2), Z(ly + lh / 2)
    r = lh * S / 2
    # duvara vidali taban ve iki kol
    LAMBA_NESNE.append(kutu(cx - 0.035, cz - 0.03, cx + 0.035, cz + 0.035, -0.008, 0.008, M_LAMBA, 0.003, ad="lamba_taban"))
    for dx in (-lg * S * 0.28, lg * S * 0.28):
        LAMBA_NESNE.append(cubuk((cx, -0.004, cz + 0.01), (cx + dx, -0.10, cz + r * 0.3), 0.006, M_LAMBA, ad="lamba_kol"))
    # yarim silindir sapka (lamba govdesi), alti acik: altinda isik yayan serit
    bm = bmesh.new()
    n = 20
    yay = [(r * math.cos(math.pi * k / n), r * math.sin(math.pi * k / n)) for k in range(n + 1)]   # ust yarim daire
    on = [bm.verts.new((cx - lg * S / 2, -0.10 + u, cz + v)) for u, v in yay]
    ar = [bm.verts.new((cx + lg * S / 2, -0.10 + u, cz + v)) for u, v in yay]
    for k in range(n):
        bm.faces.new((on[k], on[k + 1], ar[k + 1], ar[k]))
    bm.faces.new(on)
    bm.faces.new(ar[::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    sapka = nesne("lamba_sapka", bm, M_LAMBA, True)
    sol = sapka.modifiers.new("kalinlik", 'SOLIDIFY')
    sol.thickness = 0.003
    LAMBA_NESNE.append(sapka)
    LAMBA_NESNE.append(kutu(cx - lg * S / 2 + 0.01, cz - 0.004, cx + lg * S / 2 - 0.01, cz + 0.002, -0.10 - r * 0.7, r * 1.4, M_LAMBA_I,
                            ad="lamba_isik"))
    # isik: sapkanin altinda, asagi ve duvara dogru (duvarda isik havuzu)
    ld = bpy.data.lights.new("lamba_%d" % s, 'AREA')
    ld.shape = 'RECTANGLE'
    ld.size = lg * S * 0.9
    ld.size_y = 0.03
    ld.energy = 6.0
    ld.color = (1.0, 0.84, 0.62)
    lo = bpy.data.objects.new("lamba_%d" % s, ld)
    sc.collection.objects.link(lo)
    lo.location = (cx, -0.10, cz - 0.01)
    hedef = Vector((cx, 0.0, cz - 0.70))
    lo.rotation_euler = (hedef - lo.location).to_track_quat('-Z', 'Y').to_euler()
    LAMBA_ISIK.append(lo)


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
    ust = [(-0.62 + 1.44 * k / 12, 0.74 + 0.07 * math.sin(k * 0.9)) for k in range(13)]
    alt = [(-0.62 + 1.44 * k / 12, 0.04 + 0.07 * math.sin(k * 0.9)) for k in range(13)]
    s.parca(ust + alt[::-1], 1.15)
    s.parca(yildiz_pts(0.08, 0.40, 0.20, 0.08), 1.5)


def s_yildiz(s):
    s.parca(yildiz_pts(0.0, 0.0, 0.9, 0.38))


SIMGELER = dict(yildiz=s_yildiz, fatura=s_fatura, zincir=s_zincir, takvim=s_takvim, buyutec=s_buyutec, firtina=s_firtina, kask=s_kask,
                kase=s_kase, aksam=s_aksam, grafik=s_grafik, ay=s_ay, bayrak=s_bayrak)


def simge_ciz(ad, cx, cz, boy, y_on, mat, d=None):
    f = SIMGELER.get(ad)
    if f is None:
        yaz("bilinmeyen simge (yildiz cizildi):", ad)
        f = lambda s: s.parca(yildiz_pts(0, 0, 0.9, 0.38))
    f(Simge(cx, cz, boy * S / 2, y_on, d if d is not None else 0.0035, mat))


# ------------------------------------------------------------------ oduller
def civi(cx, cz):
    """Duvara egik cakili civi: yuvarlak bas ve kisa govde."""
    silindir(cx, cz, 5 * S, -0.010, 0.002, M_CIVI, 0.0006, ad="civi_bas")
    cubuk((cx, -0.009, cz), (cx, 0.0, cz - 0.004), 1.3 * S, M_CIVI, ad="civi_govde")


def belge(o):
    x, y, g, h = o["x"], o["y"], o["g"], o["h"]
    cx = X(x + g / 2)
    nz = Z(y + CIVI)
    fx0, fx1 = X(x + 12), X(x + g - 12)
    fz1, fz0 = Z(y + 52), Z(y + h - 8)
    civi(cx, nz)
    # tel: cividen cercevenin arkasindaki iki halkaya
    for fx in (X(x + 40), X(x + g - 40)):
        cubuk((cx, -0.006, nz - 0.002), (fx, -0.006, fz1 - 0.02), 0.9 * S, M_TEL, ad="tel")
    # cerceve (ceviz, dort cita) ve altin ic cita
    # Cerceve tek parca halka (ilk surumde dort cita ust uste binip koselerde kara leke birakiyordu)
    k = 15 * S
    halka_prizma(dik_halka(fx0, fz0, fx1, fz1), dik_halka(fx0 + k, fz0 + k, fx1 - k, fz1 - k), -0.030, 0.026, M_CERCEVE, 0.004,
                 ad="cerceve")
    ik = 4 * S
    halka_prizma(dik_halka(fx0 + k, fz0 + k, fx1 - k, fz1 - k), dik_halka(fx0 + k + ik, fz0 + k + ik, fx1 - k - ik, fz1 - k - ik),
                 -0.022, 0.016, M_ALTIN, 0.0012, ad="ic_cita")
    # kagit
    px0, px1, pz0, pz1 = fx0 + k + ik, fx1 - k - ik, fz0 + k + ik, fz1 - k - ik
    kutu(px0, pz0, px1, pz1, -0.016, 0.010, M_KAGIT, 0.0, ad="kagit")
    # basilmis ince altin kenar
    m = 6 * S
    halka_prizma(dik_halka(px0 + m, pz0 + m, px1 - m, pz1 - m), dik_halka(px0 + m + S * 1.5, pz0 + m + S * 1.5, px1 - m - S * 1.5, pz1 - m - S * 1.5),
                 -0.0165, 0.001, M_ALTIN_P, ad="kenar")
    # simge (altin varak, hafif kabarik), baslik ve satirlar
    simge_ciz(o["simge"], cx, Z(y + 112), 66, -0.016, M_ALTIN_P, 0.0018)
    kutu(cx - 46 * S, Z(y + 158), cx + 46 * S, Z(y + 152), -0.0165, 0.001, M_MUREKKEP, ad="satir")
    for (yy, ww) in ((170, 66), (180, 58), (190, 40)):
        kutu(cx - ww * S / 2 - 12 * S, Z(y + yy + 3), cx + ww * S / 2 - 12 * S, Z(y + yy), -0.0165, 0.001, M_MUREKKEP, ad="satir")
    # muhur ve kurdele (sag alt)
    mx, mz = X(x + g - 50), Z(y + h - 50)
    for sx in (-1, 1):
        prizma([(mx + sx * 4 * S, mz), (mx + sx * 16 * S, mz - 30 * S), (mx + sx * 10 * S, mz - 25 * S), (mx + sx * 6 * S, mz - 32 * S),
                (mx, mz - 2 * S)], -0.019, 0.002, M_MUHUR, ad="kurdele")
    silindir(mx, mz, 15 * S, -0.021, 0.004, M_ALTIN_P, 0.0012, ad="muhur")
    simge_ciz("yildiz", mx, mz, 18, -0.021, M_ALTIN, 0.0012)


def plaket(o):
    x, y, g, h = o["x"], o["y"], o["g"], o["h"]
    cx = X(x + g / 2)
    civi(cx, Z(y + CIVI))       # plaketin arkasinda kalir (bos haliyle ayni yerde)
    bx0, bx1, bz1, bz0 = X(x + 15), X(x + g - 15), Z(y + 8), Z(y + h - 12)
    prizma(yuvarlak_dikdortgen(bx0, bz0, bx1, bz1, 14 * S), -0.026, 0.024, M_CEVIZ, 0.005, ad="plaket_zemin")
    # pirinc plaka
    p = 17 * S
    px0, px1, pz0, pz1 = bx0 + p, bx1 - p, bz0 + 42 * S, bz1 - p
    prizma(yuvarlak_dikdortgen(px0, pz0, px1, pz1, 5 * S), -0.0295, 0.0035, M_PIRINC, 0.0012, ad="plaka")
    # ince kazinmis kenar
    m = 6 * S
    halka_prizma(dik_halka(px0 + m, pz0 + m, px1 - m, pz1 - m), dik_halka(px0 + m + S * 1.5, pz0 + m + S * 1.5, px1 - m - S * 1.5, pz1 - m - S * 1.5),
                 -0.0298, 0.0004, M_PIRINC_K, ad="kazima")
    simge_ciz(o["simge"], cx, (pz0 + pz1) / 2 + 12 * S, 76, -0.0295, M_PIRINC_P, 0.0035)
    # vidalar
    for vx in (px0 + 9 * S, px1 - 9 * S):
        for vz in (pz0 + 9 * S, pz1 - 9 * S):
            silindir(vx, vz, 3.5 * S, -0.0315, 0.002, M_PIRINC_P, 0.0008, ad="vida")
    # alt pirinc isim levhasi ve kazinmis iki satir
    lz1, lz0 = bz0 + 34 * S, bz0 + 12 * S
    prizma(yuvarlak_dikdortgen(cx - 58 * S, lz0, cx + 58 * S, lz1, 3 * S), -0.0285, 0.0025, M_PIRINC, 0.0008, ad="isim_levha")
    for (dz, ww) in ((15, 80), (8, 52)):
        kutu(cx - ww * S / 2, lz0 + (dz - 1) * S, cx + ww * S / 2, lz0 + (dz + 1.5) * S, -0.0289, 0.0004, M_PIRINC_K, ad="satir")


def madalya(o):
    x, y, g, h = o["x"], o["y"], o["g"], o["h"]
    cx = X(x + g / 2)
    nz = Z(y + CIVI)
    kenar, orta = KURDELE.get(o["simge"], ('#A3262B', '#F3EAD3'))
    mk, mo = malzeme("kurdele_k_" + kenar, kenar, 0.55, 0.0, 0.15), malzeme("kurdele_o_" + orta, orta, 0.55, 0.0, 0.15)
    # kurdele: civiye takili (ust kivrim), altta V ucu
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
    # halka ve madalya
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
def golgesiz(o):
    """Iz parcasi duvara golge dusurmesin (ilk surumde golge yakalayicida koyu kahve blok olarak cikiyordu)."""
    try:
        o.visible_shadow = False
    except Exception:
        pass
    return o


def iz_sekli(pts, ad):
    """Duvarda odulun ardinda kalan soluk iz: ici duvardan biraz acik/temiz (gunes gormemis), kenarinda ince toz cizgisi.
    Cok saydam; golge birakmaz."""
    golgesiz(prizma(pts, -0.0006, 0.0004, M_IZ_IC, ad=ad + "_ic"))
    c = Vector((sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)))
    yari = min(max(abs(p[0] - c.x) for p in pts), max(abs(p[1] - c.y) for p in pts))
    k = max(0.0, 1.0 - 3.0 * S / max(yari, 1e-4))   # yaklasik 3 px'lik kenar
    ic = [tuple(c + (Vector(p) - c) * k) for p in pts]
    golgesiz(halka_prizma(pts, ic, -0.0008, 0.0002, M_IZ_KENAR, ad=ad + "_kenar"))


def iz(o):
    x, y, g, h, tur = o["x"], o["y"], o["g"], o["h"], o["tur"]
    cx = X(x + g / 2)
    civi(cx, Z(y + CIVI))
    if tur == "belge":
        iz_sekli(yuvarlak_dikdortgen(X(x + 12), Z(y + h - 8), X(x + g - 12), Z(y + 52), 2 * S), "iz")
    elif tur == "plaket":
        iz_sekli(yuvarlak_dikdortgen(X(x + 15), Z(y + h - 12), X(x + g - 15), Z(y + 8), 14 * S), "iz")
    else:
        w = 30 * S
        iz_sekli([(cx - w, Z(y + CIVI - 4)), (cx + w, Z(y + CIVI - 4)), (cx + w, Z(y + 128)), (cx, Z(y + 142)), (cx - w, Z(y + 128))],
                 "iz_kurdele")
        iz_sekli(daire(cx, Z(y + 200), 56 * S, 48), "iz_madalya")


def levha_ciz(lx, ly, lg, lh, bos):
    x0, x1, z0, z1 = X(lx), X(lx + lg), Z(ly + lh), Z(ly)
    vidalar = [(x0 + 10 * S, z1 - 10 * S), (x1 - 10 * S, z1 - 10 * S), (x0 + 10 * S, z0 + 10 * S), (x1 - 10 * S, z0 + 10 * S)]
    if bos:
        iz_sekli(yuvarlak_dikdortgen(x0, z0, x1, z1, 4 * S), "levha_iz")
        for vx, vz in vidalar:
            golgesiz(silindir(vx, vz, 2.2 * S, -0.0007, 0.0006, M_DELIK, ad="vida_deligi"))
        return
    prizma(yuvarlak_dikdortgen(x0, z0, x1, z1, 4 * S), -0.004, 0.004, M_PIRINC, 0.0015, ad="levha")
    m = 5 * S
    halka_prizma(dik_halka(x0 + m, z0 + m, x1 - m, z1 - m), dik_halka(x0 + m + S * 1.5, z0 + m + S * 1.5, x1 - m - S * 1.5, z1 - m - S * 1.5),
                 -0.0042, 0.0004, M_PIRINC_K, ad="kazima")
    for vx, vz in vidalar:
        silindir(vx, vz, 3.2 * S, -0.0058, 0.002, M_PIRINC_P, 0.0007, ad="vida")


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

# ------------------------------------------------------------------ isik, kamera, render
dunya = sc.world or bpy.data.worlds.new("dunya")
sc.world = dunya
dunya.use_nodes = True
bg = dunya.node_tree.nodes.get("Background")
bg.inputs[0].default_value = (0.42, 0.33, 0.24, 1.0)
bg.inputs[1].default_value = 0.08


def alan(ad, enerji, boy, konum, hedef, renk=(1.0, 0.95, 0.88)):
    l = bpy.data.lights.new(ad, "AREA")
    l.energy, l.size, l.color = enerji, boy, renk
    o = bpy.data.objects.new(ad, l)
    sc.collection.objects.link(o)
    o.location = konum
    o.rotation_euler = (Vector(hedef) - Vector(konum)).to_track_quat('-Z', 'Y').to_euler()
    return o


# u189 duzeltme: oda isigi cok dusuk (ilk surumde 900 W duvari pembe-beyaza patlatiyordu); asil isik lambalar ve tavan spotlari
alan("dolgu", 140, 5.0, (0.8, -5.5, 1.2), (0, 0, 0))                     # oda isigi (onden, hafif soldan yukaridan)


def spot(ad, enerji, konum, hedef, aci=38.0):
    l = bpy.data.lights.new(ad, "SPOT")
    l.energy = enerji
    l.spot_size = math.radians(aci)
    l.spot_blend = 0.55
    l.shadow_soft_size = 0.25
    l.color = (1.0, 0.86, 0.66)
    o = bpy.data.objects.new(ad, l)
    sc.collection.objects.link(o)
    o.location = konum
    o.rotation_euler = (Vector(hedef) - Vector(konum)).to_track_quat('-Z', 'Y').to_euler()
    return o


# Her grubun ustunde tavandan bir spot: grubun ortasinda yumusak sicak isik havuzu, kenarlar karanlikta kalir
for s_no in sorted(T["lamba"]):
    yuvalar = [od for od in T["odul"] if od["sayfa"] == s_no]
    if not yuvalar:
        continue
    gx = (min(od["x"] for od in yuvalar) + max(od["x"] + od["g"] for od in yuvalar)) / 2.0
    gy = (min(od["y"] for od in yuvalar) + max(od["y"] + od["h"] for od in yuvalar)) / 2.0
    spot("tavan_spot_%d" % s_no, 70.0, (X(gx), -1.6, Z(0) + 0.8), (X(gx), 0.0, Z(gy)))


def yansima_paneli(ad, konum, boyut, guc):
    """Kameraya ve dagilan isiga gorunmeyen, yalniz metalde yansiyan parlak panel (pirinc ve altin canli parlasin)."""
    me = bpy.data.meshes.new(ad)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    bm.to_mesh(me)
    bm.free()
    p = bpy.data.objects.new(ad, me)
    sc.collection.objects.link(p)
    p.location = konum
    p.scale = (boyut[0], boyut[1], 1)
    p.rotation_euler = (Vector((0.0, 0.0, 0.0)) - Vector(konum)).to_track_quat('Z', 'Y').to_euler()
    m = bpy.data.materials.new(ad)
    m.use_nodes = True
    nt = m.node_tree
    for nd in list(nt.nodes):
        nt.nodes.remove(nd)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = (1.0, 0.95, 0.86, 1.0)
    em.inputs[1].default_value = guc
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], out.inputs[0])
    me.materials.append(m)
    for ozellik in ("visible_camera", "visible_diffuse", "visible_shadow", "visible_transmission", "visible_volume_scatter"):
        try:
            setattr(p, ozellik, False)
        except Exception:
            pass
    return p


yansima_paneli("panel_ust", (-1.2, -4.5, 3.2), (6.0, 1.4), 6.0)
yansima_paneli("panel_yan", (4.5, -4.0, 0.6), (1.2, 3.5), 3.0)

kam = bpy.data.cameras.new("kamera")
kam.type = 'ORTHO'
ko = bpy.data.objects.new("kamera", kam)
sc.collection.objects.link(ko)
ko.rotation_euler = (math.pi / 2, 0, 0)
sc.camera = ko

r = sc.render
r.engine = 'CYCLES'
sc.cycles.samples = ORNEK
try:
    sc.cycles.use_denoising = True
except Exception:
    pass
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    if prefs.compute_device_type and prefs.compute_device_type != 'NONE':
        sc.cycles.device = 'GPU'
except Exception:
    pass
r.film_transparent = True
r.resolution_percentage = 100
r.image_settings.file_format = 'PNG'
r.image_settings.color_mode = 'RGBA'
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
sc.view_settings.exposure = POZ


def kadraj(x, y, g, h):
    """Ortografik kamera tam bu duvar dikdortgenini (piksel) gorur."""
    r.resolution_x, r.resolution_y = int(g), int(h)
    kam.ortho_scale = max(g, h) * S
    ko.location = (X(x + g / 2.0), -10.0, Z(y + h / 2.0))


def goster(ad):
    """Yalniz istenen grup gorunur; duvar ya kendisi (ad == 'duvar') ya da golge yakalayici."""
    duvar_modu = ad == "duvar"
    for g, nesneler in GRUP.items():
        gor = g == ad or g in ("duvar", "lamba")
        for o in nesneler:
            o.hide_render = not gor
    for o in DUVAR_NESNE:
        try:
            o.is_shadow_catcher = not duvar_modu
        except Exception:
            pass
    for o in LAMBA_NESNE:
        try:
            o.visible_camera = duvar_modu   # odul render'inda lamba gorunmez ama isigi ve golgesi ayni
        except Exception:
            pass


def render(ad, dosya, x, y, g, h):
    goster(ad)
    kadraj(x, y, g, h)
    r.filepath = os.path.join(CIKTI, dosya)
    bpy.ops.render.render(write_still=True)
    yaz("yazildi", dosya, "%dx%d" % (g, h))


os.makedirs(CIKTI, exist_ok=True)
if istendi("duvar"):
    render("duvar", "duvar.png", 0, 0, DW, DH)
for od in T["odul"]:
    if istendi(od["id"]):
        render("odul_" + od["id"], "odul_%s.png" % od["id"], od["x"], od["y"], od["g"], od["h"])
        render("bos_" + od["id"], "bos_%s.png" % od["id"], od["x"], od["y"], od["g"], od["h"])
if lv and istendi("levha"):
    render("levha", "levha.png", *lv)
    render("levha_iz", "levha_iz.png", *lv)

print("ODUL DUVARI BITTI %.0f sn -> %s" % (time.time() - _T0, CIKTI))
