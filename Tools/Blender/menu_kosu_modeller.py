# -*- coding: utf-8 -*-
"""Order Please (Kurye Tycoon) - ana menunun hareketli 3D sahnesi (AnaMenuKosu.cs) icin yakin plan modeller (u202).
Unity: Kurye Tycoon > Blender > Ana menu sahnesinin modellerini uret (Editor/BlenderCalistir.cs). Blender arka planda (-b) calisir.
Sahne yardimcilari hud_simgeler.py'den (box, cyl, rb, torus, lathe, prism...). Eski sahne oyunun kusbakisi harita modellerini
(SehirPaketi bloklari, Polo, koddan scooter) kullaniyordu; yakindan kaba duruyorlardi. Buradakiler bu kamera icin:
dusuk-orta poligonlu ama pahli, girintili, detayli stilize modeller.

Ciktilar (Resources/MenuKosu/; .meta'lari Unity uretir, FBX dogrudan Resources.Load ile yuklenir, prefab adimi yok):
  KuryeScooter.fbx   modern teslimat scooter'i + surucu (surus pozunda). Parcalar ayri nesne (pivotlari yerinde):
                     KuryeScooter (govde + surucu) > OnTakim (gidon ekseni, eller) · Teker_On · Teker_Arka (hepsi dogrudan cocuk)
  Bina_1..5.fbx      10 m genisliginde cephe modulleri: dukkan (vitrin, kapi, tente, isikli tabela), girintili pencereler,
                     sove, balkon, panjur, korniz, cati. Orijin cephenin orta-alt noktasi, cephe -Y'ye bakar, derinlik +Y.
  Bina_Park.fbx      alcak duvar + demir parmaklik + agaclar (cadde duvarinda bosluk, gokyuzu acilir)
  Yol_A / Yol_B / Yol_Gecit.fbx   10 m'lik yol dilimi (14,2 m genis: 8,8 m asfalt, bordur, 2,5 m kaldirim): serit cizgileri,
                     rogar, izgara, yama; Gecit'te yaya gecidi. Asfalt z = 0, kaldirim z = 0,15.
  Araba_1..3.fbx     hatchback, taksi, panelvan (Teker_* ayri nesneler)
  Donati_*.fbx       Lamba (cocugu "Isik": isiltinin yeri), Agac_1, Agac_2, Bank, Cop, Musluk, Saksi, Trafik, Baba
  doku_asfalt.png, doku_kaldirim.png   512x512 tekrarlayan dokular (numpy ile uretilir)
Malzeme adi kurali (Unity addan URP/Lit malzeme kurar; FBX'in kendi malzeme ayarina guvenilmez):
  MK_<ad>_<rrggbb>_p<puruzluluk %>_m<metal %>[_e<isima x10>]   or. MK_Duvar_b5563c_p85_m00, MK_Neon_ff5a7a_p40_m00_e30
  ad "Doku..." ise doku: MK_DokuAsfalt_... -> Resources/MenuKosu/doku_asfalt
  ad "ArabaBoya" ise Unity her arabaya rastgele renk verir
  SirketRengi_mk / SirketRengi2_mk: oyuncunun sirket renkleri (CLAUDE.md kurali)
Olcu metre, on -Y, zemin z = 0. Yalniz bazilari: KURYE_HUD_SADECE=scooter,bina,yol,araba,donati,doku (virgulle).
"""
import os

_kok = os.environ.get("KURYE_TYCOON_KOK", "")
_hud = os.path.join(_kok, "Tools", "Blender", "hud_simgeler.py") if _kok else "hud_simgeler.py"
HUD_SIMGE_KUTUPHANE = True
exec(open(_hud, encoding="utf-8").read())
import random

OUT_DIR = os.path.join(os.path.expanduser("~"), "FoxCourier", "menu_kosu")
CIKTI = os.path.join(_kok, "Resources", "MenuKosu") if _kok else OUT_DIR

EKSTRA = []      # bos nesneler (temizlik)
_MK = {}
_FONT = [None, False]
Z_KALDIRIM = 0.15
YOL_YARI = 4.4       # asfaltin yari genisligi (iki yonde ikiser serit: 2,2 m)
KALDIRIM_GEN = 2.5
PI = math.pi


# ------------------------------------------------------------------ malzeme
def MK(ad, renk, puruz=0.65, metal=0.0, isima=0.0):
    """Adinda rengi ve yuzey ayari yazan malzeme (bkz. dosya basi). Blender'da da ayni gorunsun diye Principled ayarlanir."""
    h = renk.lstrip('#').lower()
    n = "MK_%s_%s_p%02d_m%02d" % (ad, h, min(99, int(round(puruz * 100))), min(99, int(round(metal * 100))))
    if isima > 0:
        n += "_e%02d" % min(99, int(round(isima * 10)))
    if n in _MK:
        return _MK[n]
    return _mat_kur(n, renk, puruz, metal, isima)


def SR(ikinci=False):
    """Sirket rengi malzemesi (Unity oyuncunun rengine boyar)."""
    n = "SirketRengi2_mk" if ikinci else "SirketRengi_mk"
    if n in _MK:
        return _MK[n]
    return _mat_kur(n, '#fff1da' if ikinci else '#f07a1a', 0.45, 0.0, 0.0)


def _mat_kur(n, renk, puruz, metal, isima):
    m = bpy.data.materials.new(n)
    try:
        m.use_nodes = True
    except Exception:
        pass
    col = hx(renk)
    try:
        b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = (*col, 1)
        b.inputs["Roughness"].default_value = puruz
        set_in(b, ("Metallic",), metal)
        if isima > 0:
            set_in(b, ("Emission Color", "Emission"), (*col, 1))
            set_in(b, ("Emission Strength",), isima)
    except Exception:
        pass
    m.diffuse_color = (*col, 1)
    _MK[n] = m
    _MADE['materials'].append(m)
    return m


def ton(renk, k):
    h = renk.lstrip('#')
    return '#%02x%02x%02x' % tuple(max(0, min(255, int(round(int(h[i:i + 2], 16) * k)))) for i in (0, 2, 4))


# ------------------------------------------------------------------ geometri yardimcilari
def duz_golge(ob):
    try:
        for p in ob.data.polygons:
            p.use_smooth = False
    except Exception:
        pass
    return ob


def blok(size, mat, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.0, seg=2):
    """box(); pahsizsa duz golgeli (hud_simgeler.py'nin kutu()'su baska sey)."""
    ob = box(size, mat, loc, rot, bevel, seg)
    if bevel <= 0:
        duz_golge(ob)
    return ob


def sil(r, d, mat, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.0, axis='Z', r2=None, segs=14, seg=2):
    return cyl(r, d, mat, loc, rot, bevel, axis, r2, segs, seg)


def kapsul(p0, p1, rad, mat, segs=12, seg=3):
    """Iki nokta arasinda uclari yuvarlak cubuk (uzuv, boru)."""
    a, b = Vector(p0), Vector(p1)
    d = b - a
    if d.length < 1e-5:
        return top(rad, mat, tuple(a))
    rot = d.to_track_quat('Z', 'Y').to_euler()
    return cyl(rad, d.length + 2 * rad, mat, tuple((a + b) / 2), rot=tuple(rot), bevel=rad * 0.9, seg=seg, segs=segs)


def zincir(pts, rad, mat, segs=10):
    for a, b in zip(pts, pts[1:]):
        kapsul(a, b, rad, mat, segs, 2)


def top(r, mat, loc=(0, 0, 0), scale=(1, 1, 1), u=16, v=10, rot=(0, 0, 0), duz=False):
    """Dusuk poligonlu kure (hud'un sph'si 48x24: bu sahne icin agir)."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=r)
    bm.transform(Matrix.Diagonal((scale[0], scale[1], scale[2], 1.0)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ob = finish(bm, "Top", mat, loc, rot, 0.0)
    if duz:
        duz_golge(ob)
    return ob


def yumru(r, mat, loc, rnd, scale=(1, 1, 1), puruz=0.10):
    """Yaprak kumesi: icosphere, koseleri rastgele itilmis (dogal, topak degil)."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
    for vv in bm.verts:
        k = 1.0 + rnd.uniform(-puruz, puruz)
        vv.co.x *= k * scale[0]
        vv.co.y *= k * scale[1]
        vv.co.z *= k * scale[2]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return finish(bm, "Yumru", mat, loc, (rnd.uniform(0, 6.28), rnd.uniform(0, 6.28), 0.0), 0.0)


def yuzey(nu, nv, f, mat, kalinlik=0.0, ad="Yuzey"):
    """Parametrik yuzey (kumas): f(u, v) -> (x, y, z)."""
    bm = bmesh.new()
    vs = [[bm.verts.new(f(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ob = finish(bm, ad, mat, bevel=0.0)
    if kalinlik > 0:
        try:
            md = ob.modifiers.new("Kalinlik", 'SOLIDIFY')
            md.thickness = kalinlik
        except Exception:
            pass
    return ob


def levha(x0, x1, y0, y1, z, mat, uv=2.0):
    """Yatay dortgen (yukari bakar), dunya koordinatindan UV (uv metrede bir tekrar): dokulu zemin."""
    bm = bmesh.new()
    lay = bm.loops.layers.uv.new("UVMap")
    vs = [bm.verts.new(p) for p in ((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z))]
    f = bm.faces.new(vs)
    for lp in f.loops:
        lp[lay].uv = (lp.vert.co.x / uv, lp.vert.co.y / uv)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return duz_golge(finish(bm, "Levha", mat, bevel=0.0))


def bos_nesne(ad, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(ad, None)
    SC.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    EKSTRA.append(o)
    return o


def yazi_fontu():
    if _FONT[1]:
        return _FONT[0]
    _FONT[1] = True
    adaylar = [r"C:\Windows\Fonts\ariblk.ttf", "/System/Library/Fonts/Supplemental/Arial Black.ttf", "/Library/Fonts/Arial Black.ttf",
               r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"]
    if _kok:
        adaylar.append(os.path.join(_kok, "Resources", "Fonts", "Inter-SemiBold.ttf"))
    for yol in adaylar:
        if os.path.isfile(yol):
            try:
                _FONT[0] = bpy.data.fonts.load(yol, check_existing=True)
                break
            except Exception as e:
                log("yazi tipi acilamadi:", yol, e)
    return _FONT[0]


def yazi(metin, gen, boy, mat, loc, kalinlik=0.02):
    """Cepheye yapisik yazi: XZ duzleminde, -Y'ye bakar; `gen` x `boy` kutusuna sigdirilir (harf basina olcu tahmini)."""
    cv = bpy.data.curves.new("MkYazi", 'FONT')
    cv.body = metin
    cv.align_x = 'CENTER'
    cv.align_y = 'CENTER'
    cv.extrude = kalinlik
    try:
        cv.resolution_u = 2      # az kose: harf basina az ucgen
    except Exception:
        pass
    f = yazi_fontu()
    if f is not None:
        cv.font = f
    # kalin yazi tipinde harf genisligi ~0,72 x boyut: genislige ve yukseklige sigan boyut
    cv.size = min(boy / 0.72, gen / max(1, len(metin)) / 0.70)
    cv.materials.append(mat)
    ob = bpy.data.objects.new("MkYazi", cv)
    SC.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (PI / 2, 0.0, 0.0)
    if ROOT is not None:
        ob.parent = ROOT
    OBJS.append(ob)
    return ob


# ------------------------------------------------------------------ birlestirme ve disari aktarma
def sec(objeler, aktif):
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in objeler:
        o.select_set(True)
    bpy.context.view_layer.objects.active = aktif


def birlestir(ad, bas, pivot=(0.0, 0.0, 0.0)):
    """OBJS[bas:] parcalarini tek mesh nesnesinde toplar (degistiriciler uygulanir, normaller korunur). Nesnenin orijini
    `pivot` (dunya), donusu sifir. Hareketli parcalar (teker, gidon) ayri birlestirilir, sonra ebeveyne baglanir."""
    objs = list(OBJS[bas:])
    del OBJS[bas:]
    if not objs:
        raise RuntimeError(ad + ": parca yok")
    bpy.context.view_layer.update()
    aktif = next((o for o in objs if o.type == 'MESH'), objs[0])
    sec(objs, aktif)
    bpy.ops.object.convert(target='MESH')
    sec(objs, aktif)
    bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM')
    if len(objs) > 1:
        bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = ad
    ob.data.name = ad
    # u204: imlec / origin_set / transform_apply yerine acik hesap: mesh dunya konumuna pisirilir, sonra orijin pivota alinir.
    # Nesnede yalniz oteleme kalir (donus 0, olcek 1): FBX'te ve Unity'de pivot tam burasi olur.
    bpy.context.view_layer.update()
    ob.data.transform(ob.matrix_world)
    ob.data.transform(Matrix.Translation(-Vector(pivot)))
    ob.matrix_world = Matrix.Translation(Vector(pivot))
    ob.data.update()
    bpy.context.view_layer.update()
    return ob


def bagla(cocuk, ebeveyn):
    """Cocugu kok govdeye baglar. Kok orijinde ve donussuz (birlestir(ad, b)); ebeveyn tersi birim, cocugun yerel konumu =
    pivotu. Yalniz dogrudan cocuk: torun nesnelerin yeri bake_space_transform'lu FBX'te kayiyor."""
    pivot = cocuk.matrix_world.to_translation()
    cocuk.parent = ebeveyn
    cocuk.matrix_parent_inverse = Matrix.Identity(4)
    cocuk.location = pivot
    cocuk.rotation_euler = (0.0, 0.0, 0.0)
    cocuk.scale = (1.0, 1.0, 1.0)
    bpy.context.view_layer.update()


def ucgen_say(ob):
    n = 0
    for o in [ob] + list(ob.children_recursive):
        if o.type == 'MESH':
            n += sum(len(p.vertices) - 2 for p in o.data.polygons)
    return n


def fbx_kaydet(ob, ad):
    """Proje kuraliyla ayni ayarlar (kurye_modeller.fbx_kaydet): Unity'de olcek 1, on +Z."""
    yol = os.path.join(CIKTI, ad + ".fbx")
    sec([ob] + list(ob.children_recursive), ob)
    ob.location = (0.0, 0.0, 0.0)
    bpy.context.view_layer.update()
    bpy.ops.export_scene.fbx(filepath=yol, use_selection=True, object_types={'MESH'},
                             apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y',
                             bake_space_transform=True, mesh_smooth_type='FACE',
                             use_mesh_modifiers=True, add_leaf_bones=False)
    kb = os.path.getsize(yol) / 1024.0 if os.path.exists(yol) else 0.0
    log("yazildi %s.fbx  %d ucgen  %.0f KB" % (ad, ucgen_say(ob), kb))
    return kb


def temizle():
    """Sahnedeki butun uretilen nesneleri siler (bir modelden digerine)."""
    global ROOT
    ROOT = None
    for o in list(SC.collection.objects):
        d = o.data
        try:
            bpy.data.objects.remove(o, do_unlink=True)
        except Exception:
            continue
        try:
            if d is not None and d.users == 0:
                if isinstance(d, bpy.types.Mesh):
                    bpy.data.meshes.remove(d)
                elif isinstance(d, bpy.types.Curve):
                    bpy.data.curves.remove(d)
        except Exception:
            pass
    OBJS.clear()
    EKSTRA.clear()


# ================================================================== 1. scooter ve surucu
# Calisma eksenleri: ileri +Y (sonunda 180 derece cevrilir: on -Y), orijin iki tekerin ortasinda yerde.
TEKER_R = 0.26
ON_Y, ARKA_Y = 0.66, -0.60


def teker(y, lastik, jant, koyu):
    """Scooter tekeri: dolgun lastik, genis parlak jant, gobek ve bes kol (donus gorunsun). u204: eskisi ince koyu disk gibiydi."""
    torus(TEKER_R - 0.095, 0.095, lastik, (0, y, TEKER_R), axis='X', seg=28, rseg=12)
    sil(0.150, 0.13, jant, (0, y, TEKER_R), axis='X', bevel=0.02, segs=20)
    sil(0.062, 0.17, koyu, (0, y, TEKER_R), axis='X', bevel=0.01, segs=12)
    for i in range(5):
        blok((0.136, 0.034, 0.25), koyu, (0, y, TEKER_R), (i * PI / 5, 0, 0), bevel=0.008)
    for s in (-1, 1):
        sil(0.045, 0.012, jant, (s * 0.088, y, TEKER_R), axis='X', segs=12)          # gobek kapagi
    sil(0.12, 0.008, MK("Disk", '#9a9ea6', 0.3, 0.9), (0.070, y, TEKER_R), axis='X', segs=18)


def scooter_govde(boya, serit, krom, koyu, deri, lastik):
    """Govde (sabit kisim): ayaklik, arka govde, sele, siperlik, egzoz, stop, plaka, arka camurluk, sehpa."""
    rb((0.40, 0.70, 0.10), boya, (0, 0.06, 0.36), r=0.045)                       # ayaklik
    blok((0.30, 0.52, 0.016), MK("Paspas", '#18181c', 0.9), (0, 0.06, 0.418), bevel=0.005)
    for i in range(5):
        blok((0.26, 0.012, 0.006), MK("Paspas2", '#2a2a30', 0.8), (0, -0.12 + i * 0.09, 0.428))
    rb((0.46, 0.92, 0.46), boya, (0, -0.44, 0.63), r=0.18)                        # arka govde (yuvarlak, Vespa gibi)
    for xx in (-0.215, 0.215):
        rb((0.07, 0.62, 0.30), boya, (xx, -0.46, 0.60), r=0.03)                  # yan yanaklar
        rb((0.012, 0.50, 0.035), serit, (xx * 1.17, -0.46, 0.66), r=0.005, sub=0)
        rb((0.014, 0.10, 0.045), MK("Sinyal", '#ffb030', 0.4, 0, 1.2), (xx * 1.10, -0.84, 0.70), r=0.006, sub=0)
    rb((0.28, 0.24, 0.24), koyu, (0, -0.42, 0.40), r=0.05)                        # motor kapagi
    sil(0.045, 0.42, krom, (0.20, -0.56, 0.33), axis='Y', bevel=0.012, segs=14)   # egzoz
    sil(0.030, 0.06, koyu, (0.20, -0.79, 0.33), axis='Y', segs=12)
    rb((0.20, 0.50, 0.13), boya, (0, -0.60, 0.555), r=0.05)                       # arka camurluk
    rb((0.34, 0.52, 0.12), deri, (0, -0.22, 0.90), r=0.05)                        # sele (iki kademe)
    rb((0.32, 0.30, 0.14), deri, (0, -0.58, 0.925), r=0.055)
    blok((0.30, 0.012, 0.012), MK("Dikis", '#5a4034', 0.7), (0, -0.44, 0.972))
    rb((0.13, 0.03, 0.055), MK("Stop", '#ff2a1a', 0.4, 0, 2.2), (0, -0.905, 0.74), r=0.012, sub=0)
    blok((0.20, 0.012, 0.13), MK("Plaka", '#f0eee6', 0.4), (0, -0.92, 0.60), (0.12, 0, 0), bevel=0.005)
    blok((0.16, 0.004, 0.035), MK("PlakaYazi", '#20242c', 0.5), (0, -0.928, 0.60), (0.12, 0, 0))
    # on siperlik: surucuye dogru yatik, ustte daralan iki parca + orta serit + torpido
    rb((0.50, 0.11, 0.62), boya, (0, 0.44, 0.70), (-0.26, 0, 0), r=0.05)
    rb((0.40, 0.11, 0.30), boya, (0, 0.375, 1.02), (-0.26, 0, 0), r=0.05)
    rb((0.10, 0.03, 0.70), serit, (0, 0.495, 0.80), (-0.26, 0, 0), r=0.012, sub=0)
    rb((0.30, 0.10, 0.16), koyu, (0, 0.335, 0.66), (-0.26, 0, 0), r=0.03)         # torpido gozu
    for xx in (-0.262, 0.262):
        rb((0.014, 0.05, 0.10), MK("Sinyal", '#ffb030', 0.4, 0, 1.2), (xx, 0.47, 0.90), (-0.26, 0, 0), r=0.006, sub=0)
    kapsul((0.17, -0.10, 0.31), (0.31, -0.02, 0.05), 0.016, krom, 8)              # yan sehpa
    # arka demir (sele arkasi tutamak)
    zincir([(-0.15, -0.60, 0.96), (-0.16, -0.82, 1.00), (0.16, -0.82, 1.00), (0.15, -0.60, 0.96)], 0.012, krom, 8)


def scooter_on(boya, krom, koyu, lastik, far):
    """Gidon ekseniyle donen kisim (teker haric): catal, camurluk, gidon mili, gidon govdesi, far, aynalar, elcikler."""
    rb((0.19, 0.54, 0.15), boya, (0, ON_Y, 0.555), r=0.07)                        # on camurluk
    for xx in (-0.09, 0.09):
        kapsul((xx, ON_Y, TEKER_R), (xx * 0.8, 0.50, 0.88), 0.022, krom, 10)      # catal
        sil(0.032, 0.20, koyu, (xx * 0.9, 0.58, 0.57), (-0.27, 0, 0), segs=10)    # amortisor
    sil(0.036, 0.36, krom, (0, 0.445, 1.05), (-0.30, 0, 0), bevel=0.008, segs=14)  # gidon mili
    rb((0.40, 0.22, 0.20), boya, (0, 0.40, 1.20), r=0.075)                        # gidon govdesi (far yuvasi)
    torus(0.095, 0.016, krom, (0, 0.512, 1.20), axis='Y', seg=24, rseg=8)
    sil(0.088, 0.04, far, (0, 0.505, 1.20), axis='Y', bevel=0.012, segs=20)
    sil(0.060, 0.03, koyu, (0, 0.33, 1.305), bevel=0.008, segs=16)                # gosterge
    sil(0.048, 0.006, MK("Gosterge", '#9ae0ff', 0.3, 0, 0.8), (0, 0.33, 1.322), segs=16)
    sil(0.016, 0.74, koyu, (0, 0.34, 1.24), axis='X', segs=10)                    # gidon borusu
    for xx in (-0.34, 0.34):
        sil(0.030, 0.13, lastik, (xx, 0.34, 1.24), axis='X', bevel=0.01, segs=12)  # elcik
        kapsul((xx * 0.60, 0.37, 1.255), (xx * 1.02, 0.40, 1.235), 0.008, krom, 6)   # fren kolu
        kapsul((xx * 0.68, 0.33, 1.26), (xx * 0.90, 0.30, 1.46), 0.009, krom, 6)     # ayna sapi
        sil(0.066, 0.016, krom, (xx * 0.90, 0.297, 1.50), axis='Y', bevel=0.006, segs=16)
        sil(0.055, 0.004, MK("Ayna", '#8090a0', 0.05, 0.9), (xx * 0.90, 0.288, 1.50), axis='Y', segs=16)


EL = (0.335, 0.325, 1.245)                        # gidon elcigindeki el (x iki yana)


def eldivenler(eldiven):
    """Eller gidonla doner: OnTakim'in parcasi (kol agzi govdede kalir)."""
    for s in (-1, 1):
        rb((0.085, 0.11, 0.075), eldiven, (s * EL[0], EL[1] - 0.01, EL[2] + 0.012), r=0.03)


def surucu(mont, mont2, pantolon, bot, kayis, kask, kask2):
    """Surucu, surus pozunda ve yerinde; govde meshinin parcasi (u204: ayri Surucu > Kafa nesneleri FBX'te kayiyordu, Unity de
    surucuyu oynatmiyor). Bacaklar ayaklikta, govde dik (hafif one), kollar gidonda, vizorlu kask. Sirtta kucuk termal canta:
    omuzlardan dar ve alcak, sirta dayali (gomulu degil); mont iki yanindan ve ustunden gorunur."""
    egim = -0.07                                   # govdenin one egimi (X ekseni; ust +Y'ye)
    gy = -0.285                                    # govde ekseni (y)
    ten = MK("Ten", '#e8b890', 0.6)
    for s in (-1, 1):
        H = (s * 0.105, -0.30, 0.895)
        K = (s * 0.175, 0.10, 0.80)
        A = (s * 0.175, 0.17, 0.45)
        kapsul(H, K, 0.082, pantolon, 12)          # uyluk
        kapsul(K, A, 0.066, pantolon, 12)          # baldir
        top(0.085, pantolon, K, (1.0, 1.0, 0.95), 12, 8)                              # diz
        rb((0.105, 0.27, 0.10), bot, (s * 0.175, 0.225, 0.415), r=0.04)               # bot
        rb((0.10, 0.11, 0.14), bot, (s * 0.175, 0.165, 0.47), r=0.035)
        blok((0.108, 0.275, 0.022), MK("Taban", '#121214', 0.9), (s * 0.175, 0.225, 0.372), bevel=0.006)
        # kol: omuz -> dirsek -> bilek (el OnTakim'da)
        S = (s * 0.225, gy + 0.035, 1.40)
        E = (s * 0.300, 0.045, 1.245)
        B = (s * EL[0], EL[1] - 0.07, EL[2] + 0.005)
        top(0.088, mont, S, (1.0, 1.0, 0.95), 12, 8)                                  # omuz
        kapsul(S, E, 0.062, mont, 12)
        kapsul(E, B, 0.054, mont, 12)
        sil(0.058, 0.035, mont2, (B[0], B[1] - 0.015, B[2]), (PI / 2, 0, 0), segs=12)                  # kol agzi
    rb((0.34, 0.24, 0.20), pantolon, (0, -0.31, 0.91), r=0.08)                        # kalca
    rb((0.43, 0.25, 0.52), mont, (0, gy, 1.20), (egim, 0, 0), r=0.10)                 # govde (mont)
    rb((0.30, 0.20, 0.09), mont2, (0, gy + 0.02, 1.455), (egim, 0, 0), r=0.04)        # yaka
    blok((0.018, 0.006, 0.40), mont2, (0, gy + 0.128, 1.21), (egim, 0, 0))            # fermuar
    rb((0.44, 0.26, 0.05), MK("Bant", '#e8e6dc', 0.3), (0, gy, 1.02), (egim, 0, 0), r=0.02, sub=0)     # yansitici bel bandi
    sil(0.060, 0.10, ten, (0, gy + 0.03, 1.52), segs=12)                              # boyun
    # termal canta: 30 x 19 x 28 cm; ustu 1,29 m (omuzlar 1,40 m), on yuzu sirtin hemen arkasinda
    cy, cz = gy - 0.225, 1.15
    rb((0.30, 0.19, 0.28), SR(), (0, cy, cz), r=0.04, sub=0)
    rb((0.308, 0.198, 0.028), SR(True), (0, cy, cz + 0.135), r=0.01, sub=0)
    rb((0.308, 0.198, 0.035), MK("Bant", '#e8e6dc', 0.3), (0, cy, cz - 0.085), r=0.01, sub=0)
    sil(0.070, 0.012, SR(True), (0, cy - 0.100, cz + 0.02), (PI / 2, 0, 0), bevel=0.003, segs=18)
    sil(0.042, 0.016, SR(), (0, cy - 0.106, cz + 0.02), (PI / 2, 0, 0), segs=14)
    for s in (-1, 1):
        blok((0.045, 0.26, 0.02), kayis, (s * 0.11, gy, 1.462), bevel=0.006)          # omuz askisi
        blok((0.040, 0.02, 0.30), kayis, (s * 0.11, gy + 0.135, 1.30), (egim, 0, 0), bevel=0.006)
    # kafa omuzlarin ustunde: yuz, acik renk kask, vizor, siper, ust serit, cene bandi
    c = (0, gy + 0.045, 1.655)
    top(0.108, ten, c, (0.95, 1.0, 1.08), 14, 10)
    top(0.152, kask, (c[0], c[1] - 0.012, c[2] + 0.022), (1.0, 1.08, 0.98), 18, 12)
    rb((0.25, 0.05, 0.11), MK("Vizor", '#141a24', 0.06, 0.7), (0, c[1] + 0.128, c[2] + 0.015), (0.12, 0, 0), r=0.02, sub=0)
    rb((0.27, 0.07, 0.03), kask2, (0, c[1] + 0.118, c[2] + 0.085), (0.12, 0, 0), r=0.01, sub=0)
    rb((0.05, 0.31, 0.012), kask2, (0, c[1] - 0.012, c[2] + 0.168), r=0.005, sub=0)
    for s in (-1, 1):
        blok((0.02, 0.02, 0.11), kayis, (s * 0.100, c[1] + 0.03, c[2] - 0.10))


def scooter_uret():
    global ROOT
    ROOT = bos_nesne("Cevir", (0, 0, 0), (0, 0, PI))       # ileri +Y kuruldu: on -Y olsun
    boya, serit = SR(), SR(True)
    krom = MK("Krom", '#d0d5de', 0.14, 0.95)
    koyu = MK("Koyu", '#1c1b20', 0.5, 0.1)
    deri = MK("Sele", '#33221c', 0.55)
    lastik = MK("Lastik", '#151517', 0.85)
    jant = MK("Jant", '#c4c8d0', 0.25, 0.9)
    far = MK("Far", '#ffe2b0', 0.3, 0, 3.0)
    b = len(OBJS)
    scooter_govde(boya, serit, krom, koyu, deri, lastik)
    # u203: mont sirket renginde; pantolon, eldiven, bot ve kask sirket renginden bagimsiz ve acik tonda
    # (koyu sirket renginde de surucu golgede kaybolmasin). u204: surucu govde meshinin icinde.
    surucu(SR(), SR(True), MK("Pantolon", '#4a5a78', 0.8), MK("Bot", '#6a4a34', 0.5), MK("Kayis", '#2a2a30', 0.7),
           MK("Kask", '#f4f1e8', 0.25), SR())
    govde = birlestir("KuryeScooter", b)
    b = len(OBJS)
    scooter_on(boya, krom, koyu, lastik, far)
    eldivenler(MK("Eldiven", '#d8c4a0', 0.6))
    on = birlestir("OnTakim", b, (0.0, -0.44, 1.05))        # gidon ekseni (cevrilmis koordinat: y isaret degisir)
    b = len(OBJS)
    teker(ON_Y, lastik, jant, koyu)
    t_on = birlestir("Teker_On", b, (0.0, -ON_Y, TEKER_R))
    b = len(OBJS)
    teker(ARKA_Y, lastik, jant, koyu)
    t_arka = birlestir("Teker_Arka", b, (0.0, -ARKA_Y, TEKER_R))
    # u204: hareketli uc parca da govdenin DOGRUDAN cocugu (ic ice baglanan Teker_On ve Kafa FBX'te kayiyordu).
    # On tekeri gidona Unity baglar (KosuScooter.ModeldenKur).
    for parca in (on, t_on, t_arka):
        bagla(parca, govde)
    fbx_kaydet(govde, "KuryeScooter")


# ================================================================== 2. cephe modulleri (10 m)
# Cephe duzlemi y = 0, disarisi -Y, bina +Y'ye uzanir; x -5..5. Zemin kat (dukkan) 4,2 m, ust katlar 3,1 m.
GEN = 10.0
Z_DUKKAN = 4.2
Z_KAT = 3.1
DERIN = 7.0
PERDE = ['#d9c7a6', '#b86a5a', '#7e8c6a', '#c9b8d0', '#e8dcc0', '#8a6e5a']


def duvar_parcalari(x0, x1, z0, z1, bosluklar, mat, kal=0.30):
    """On duvar, bosluklar disinda: bosluklar = [(x_orta, gen, z_alt, z_ust)]. Duvar cepheden `kal` kadar iceri uzanir:
    pencereler ve vitrin gercekten girintili."""
    yc = kal / 2
    x = x0
    for (xc, w, za, zu) in sorted(bosluklar):
        xa, xb = xc - w / 2, xc + w / 2
        if xa - x > 0.02:
            blok((xa - x, kal, z1 - z0), mat, ((x + xa) / 2, yc, (z0 + z1) / 2))
        if za - z0 > 0.02:
            blok((w, kal, za - z0), mat, (xc, yc, (z0 + za) / 2))
        if z1 - zu > 0.02:
            blok((w, kal, z1 - zu), mat, (xc, yc, (zu + z1) / 2))
        x = xb
    if x1 - x > 0.02:
        blok((x1 - x, kal, z1 - z0), mat, ((x + x1) / 2, yc, (z0 + z1) / 2))


def pencere(xc, w, za, zu, sus, cerceve, rnd, yanik, panjur=None, kemer=False):
    """Girintili pencere: cam (yanik: sicak isikli ic + perdeler; sonuk: koyu parlak cam), kayitli kasa, denizlik, lento, soveler."""
    h = zu - za
    zc = (za + zu) / 2
    if yanik:
        blok((w + 0.2, 0.03, h + 0.2), MK("CamIsik", rnd.choice(['#ffc070', '#ffb45c', '#ffd08a']), 0.5, 0, 1.3), (xc, 0.31, zc))
        pm = MK("Perde", rnd.choice(PERDE), 0.9)
        pw = w * rnd.uniform(0.16, 0.30)
        for xx in (xc - w / 2 + pw / 2, xc + w / 2 - pw / 2):
            blok((pw, 0.03, h), pm, (xx, 0.26, zc))
    else:
        blok((w, 0.03, h), MK("Cam", '#1a2434', 0.06, 0.6), (xc, 0.20, zc))
    t = 0.07
    for zz in (za + t / 2, zu - t / 2):
        blok((w, 0.07, t), cerceve, (xc, 0.165, zz))
    for xx in (xc - w / 2 + t / 2, xc + w / 2 - t / 2):
        blok((t, 0.07, h), cerceve, (xx, 0.165, zc))
    blok((0.05, 0.06, h), cerceve, (xc, 0.165, zc))
    blok((w, 0.06, 0.045), cerceve, (xc, 0.165, za + h * 0.64))
    blok((w + 0.28, 0.38, 0.09), sus, (xc, -0.05, za - 0.045), bevel=0.02)            # denizlik
    blok((w + 0.24, 0.40, 0.18), sus, (xc, 0.02, zu + 0.09), bevel=0.02)              # lento
    if kemer:
        blok((0.30, 0.42, 0.26), sus, (xc, 0.0, zu + 0.13), bevel=0.02)               # kilit tasi
    for xx in (xc - w / 2 - 0.055, xc + w / 2 + 0.055):
        blok((0.11, 0.36, h), sus, (xx, 0.04, zc))                                     # yan soveler
    if panjur is not None:
        pm = MK("Panjur", panjur, 0.6)
        pw = w / 2
        for xx in (xc - w / 2 - 0.13 - pw / 2, xc + w / 2 + 0.13 + pw / 2):
            blok((pw, 0.05, h + 0.04), pm, (xx, -0.035, zc), bevel=0.01)
            for i in range(6):                                                         # citalar
                blok((pw - 0.10, 0.02, 0.03), MK("Panjur2", ton(panjur, 0.75), 0.6), (xx, -0.066, za + 0.14 + i * (h - 0.28) / 5))


def balkon(xc, w, z, sus):
    """Tas doseme, iki konsol, dovme demir korkuluk."""
    d = 0.95
    blok((w, d, 0.13), sus, (xc, -d / 2, z - 0.065), bevel=0.02)
    for xx in (xc - w / 2 + 0.18, xc + w / 2 - 0.18):
        blok((0.13, d * 0.75, 0.24), sus, (xx, -d * 0.375, z - 0.25), bevel=0.03)
    demir = MK("Demir", '#1b1b20', 0.5, 0.4)
    yo = -(d - 0.06)
    for zz in (z + 0.10, z + 1.0):
        blok((w - 0.08, 0.04, 0.04), demir, (xc, yo, zz))
        for xx in (xc - w / 2 + 0.04, xc + w / 2 - 0.04):
            blok((0.04, d - 0.06, 0.04), demir, (xx, yo / 2, zz))
    for xx in (xc - w / 2 + 0.04, xc + w / 2 - 0.04):
        blok((0.05, 0.05, 1.02), demir, (xx, yo, z + 0.51))
    n = max(2, int((w - 0.16) / 0.15))
    for i in range(1, n):
        blok((0.018, 0.018, 0.90), demir, (xc - w / 2 + 0.04 + (w - 0.08) * i / n, yo, z + 0.55))
    for xx in (xc - w / 2 + 0.04, xc + w / 2 - 0.04):
        for i in range(1, 4):
            blok((0.018, 0.018, 0.90), demir, (xx, yo * i / 4, z + 0.55))


def cicek_kasasi(xc, w, z, rnd):
    blok((w * 0.9, 0.22, 0.18), MK("Kasa", rnd.choice(['#6e4a36', '#3a3a40', '#7a5a44']), 0.7), (xc, -0.20, z + 0.06), bevel=0.02)
    yesil = MK("Yaprak", '#4c7a3f', 0.8)
    for i in range(4):
        yumru(0.13, yesil, (xc + (i - 1.5) * w * 0.22, -0.20, z + 0.22), rnd, (1.2, 1.0, 0.8))
    cm = MK("Cicek", rnd.choice(['#e8506a', '#f2c14e', '#f4f0e8', '#c86ad0']), 0.6)
    for i in range(7):
        top(0.035, cm, (xc + rnd.uniform(-0.42, 0.42) * w, -0.22 + rnd.uniform(-0.08, 0.06), z + 0.30 + rnd.uniform(0, 0.06)), u=6, v=4)


def klima(x, z):
    blok((0.82, 0.34, 0.58), MK("Klima", '#d8d6d0', 0.5), (x, -0.20, z), bevel=0.03)
    sil(0.22, 0.02, MK("Koyu", '#1c1b20', 0.5, 0.1), (x - 0.12, -0.375, z), axis='Y', segs=16)
    for xx in (x - 0.30, x + 0.30):
        blok((0.04, 0.30, 0.05), MK("Demir", '#1b1b20', 0.5, 0.4), (xx, -0.16, z - 0.32))


def kornis(z, sus, disli=True):
    """Cati kornizi: uc kademeli tas silme, altinda dis sirasi."""
    blok((GEN, 0.34, 0.16), sus, (0, -0.02, z + 0.08), bevel=0.02)
    blok((GEN, 0.56, 0.14), sus, (0, -0.13, z + 0.23), bevel=0.025)
    blok((GEN, 0.70, 0.10), sus, (0, -0.20, z + 0.35), bevel=0.02)
    if disli:
        n = 26
        for i in range(n):
            blok((0.14, 0.13, 0.13), sus, (-GEN / 2 + GEN * (i + 0.5) / n, -0.30, z + 0.085))


def tente(xc, w, r1, r2, ust=3.25, derin=1.5):
    """Kumas tente: hafif sarkan cizgili kumas (her serit ayri renk), onde dalgali etek, demir cubuk ve kollar."""
    aci = 0.34
    m1, m2 = MK("Tente", r1, 0.85), MK("Tente", r2, 0.85)
    n = max(6, int(round(w / 0.45)))
    yo = -derin * math.cos(aci)
    zo = ust - derin * math.sin(aci)
    for i in range(n):
        xa = xc - w / 2 + w * i / n
        xb = xa + w / n
        mat = m1 if i % 2 == 0 else m2

        def ustf(u, v, xa=xa, xb=xb):
            return (xa + (xb - xa) * u, -v * derin * math.cos(aci), ust - v * derin * math.sin(aci) - 0.07 * math.sin(PI * v))

        yuzey(1, 5, ustf, mat, 0.015, "Tente")

        def etek(u, v, xa=xa, xb=xb):
            boy = 0.24 - 0.10 * abs(2 * u - 1) ** 2
            return (xa + (xb - xa) * u, yo, zo - v * boy)

        yuzey(4, 1, etek, mat, 0.012, "Tente_etek")
    demir = MK("Demir", '#1b1b20', 0.5, 0.4)
    blok((w, 0.035, 0.035), demir, (xc, yo, zo + 0.01))
    for xx in (xc - w / 2 + 0.05, xc + w / 2 - 0.05):
        kapsul((xx, -0.02, ust - 0.75), (xx, yo, zo), 0.014, demir, 6)


def tabela(xc, z, tw, metin, neon):
    """Cerceveli koyu pano ve isikli yazi."""
    pirinc = MK("Pirinc", '#c9a24e', 0.3, 0.9)
    blok((tw, 0.10, 0.86), MK("Pano", '#16131a', 0.5), (xc, -0.05, z), bevel=0.03)
    for zz in (z - 0.40, z + 0.40):
        blok((tw - 0.06, 0.03, 0.035), pirinc, (xc, -0.115, zz))
    for xx in (xc - tw / 2 + 0.05, xc + tw / 2 - 0.05):
        blok((0.035, 0.03, 0.80), pirinc, (xx, -0.115, z))
    yazi(metin, tw * 0.86, 0.46, MK("Neon", neon, 0.4, 0, 3.0), (xc, -0.125, z))


def duvar_feneri(x, z):
    demir = MK("Demir", '#1b1b20', 0.5, 0.4)
    blok((0.03, 0.26, 0.03), demir, (x, -0.13, z + 0.18))
    sil(0.085, 0.04, demir, (x, -0.26, z + 0.13), segs=10)
    sil(0.065, 0.20, MK("Fener", '#ffc070', 0.4, 0, 2.5), (x, -0.26, z + 0.01), segs=10)
    sil(0.085, 0.03, demir, (x, -0.26, z - 0.10), segs=10)


def dukkan(rnd, renk, metin, tente_renk, neon, genis_vitrin=False):
    """Zemin kat: boyali ahsap dukkan cephesi; girintili vitrin (isikli ic, raflar, urunler), kapi, pilastrlar, tabela, tente."""
    ahsap = MK("Ahsap", renk, 0.5)
    acik = MK("Ahsap", ton(renk, 1.4), 0.5)
    pirinc = MK("Pirinc", '#c9a24e', 0.3, 0.9)
    vw = GEN * (0.62 if genis_vitrin else 0.54)
    vx = -GEN * 0.14
    dx = GEN * 0.33
    dw = 1.20
    ze, zb = 0.78, 3.10
    duvar_parcalari(-GEN / 2, GEN / 2, 0.0, Z_DUKKAN, [(vx, vw, ze, zb), (dx, dw, Z_KALDIRIM, zb)], ahsap, 0.26)
    # ic: isikli arka duvar, zemin, raflar ve urunler (camin arkasinda derinlik)
    blok((GEN - 0.3, 0.04, 3.3), MK("Vitrin", rnd.choice(['#f2a65a', '#ee9a4c', '#f0b266']), 0.6, 0, 1.5), (0, 1.5, 1.75))
    blok((GEN - 0.3, 1.5, 0.05), MK("Zemin", '#5a4636', 0.6), (0, 0.9, Z_KALDIRIM + 0.02))
    raf = MK("Raf", '#3a2a22', 0.6)
    urun = ['#c8473a', '#e0a030', '#2f7d5b', '#22507a', '#8c5a6e', '#d9c7a6', '#f2e6d0', '#b86a3a']
    for z in (1.05, 1.70, 2.35):
        blok((vw * 0.96, 0.28, 0.04), raf, (vx, 1.2, z))
        nn = max(3, int(vw / 0.42))
        for i in range(nn):
            if rnd.random() < 0.8:
                xx = vx - vw * 0.46 + (i + 0.5) * vw * 0.92 / nn
                hh = rnd.uniform(0.16, 0.34)
                if rnd.random() < 0.55:
                    blok((0.22, 0.16, hh), MK("Urun", rnd.choice(urun), 0.6), (xx, 1.16, z + 0.02 + hh / 2))
                else:
                    sil(0.075, hh, MK("Urun", rnd.choice(urun), 0.3), (xx, 1.16, z + 0.02 + hh / 2), segs=8)
    blok((vw * 0.90, 0.5, 0.10), MK("Sehpa", '#5a4030', 0.6), (vx, 0.52, 0.86), bevel=0.02)
    for i in range(max(2, int(vw / 0.8))):
        xx = vx - vw * 0.40 + (i + 0.5) * vw * 0.80 / max(2, int(vw / 0.8))
        sil(0.11, 0.26, MK("Urun", rnd.choice(urun), 0.3), (xx, 0.52, 1.04), bevel=0.02, segs=10)
    # vitrin kasasi, dikey kayitlar, vasistas kaydi, cam (ince, parlak; ici gorunsun diye yari saydam degil: yalniz ust serit)
    t = 0.07
    for zz, tt in ((ze + t / 2, t), (zb - t / 2, t), (zb - 0.55, 0.05)):
        blok((vw, 0.09, tt), acik, (vx, 0.09, zz))
    for i in range(4):
        blok((t if i in (0, 3) else 0.05, 0.09, zb - ze), acik, (vx - vw / 2 + t / 2 + (vw - t) * i / 3, 0.09, (ze + zb) / 2))
    blok((vw * 0.94, 0.05, ze - Z_KALDIRIM - 0.20), acik, (vx, -0.02, (ze + Z_KALDIRIM) / 2 + 0.02), bevel=0.012)   # vitrin alti pano
    blok((vw + 0.16, 0.40, 0.07), acik, (vx, -0.02, ze - 0.035), bevel=0.02)                                       # esik
    # kapi: kanat (ust yarisi isikli cam), tekmelik, kol, ust pencere, basamak
    kapi = MK("Kapi", ton(renk, 1.7), 0.45)
    zk = 2.45
    blok((dw - 0.12, 0.05, zk - Z_KALDIRIM), kapi, (dx, 0.16, (zk + Z_KALDIRIM) / 2), bevel=0.012)
    blok((dw - 0.42, 0.03, 1.15), MK("Vitrin", '#f0b266', 0.3, 0, 1.0), (dx, 0.14, 1.72))
    blok((dw - 0.16, 0.012, 0.26), MK("Tekmelik", '#8a7448', 0.4, 0.8), (dx, 0.125, Z_KALDIRIM + 0.16))
    blok((dw - 0.14, 0.04, zb - zk - 0.12), MK("Vitrin", '#f0b266', 0.3, 0, 1.2), (dx, 0.16, (zb + zk) / 2))
    blok((dw, 0.09, 0.07), acik, (dx, 0.13, zk + 0.035))
    for xx in (dx - dw / 2 + 0.03, dx + dw / 2 - 0.03):
        blok((0.06, 0.09, zb - Z_KALDIRIM), acik, (xx, 0.13, (zb + Z_KALDIRIM) / 2))
    kapsul((dx - dw / 2 + 0.20, 0.07, 1.05), (dx - dw / 2 + 0.20, 0.07, 1.45), 0.016, pirinc, 8)
    blok((dw + 0.20, 0.42, 0.06), MK("Tas", '#8c8884', 0.7), (dx, -0.10, Z_KALDIRIM + 0.03), bevel=0.015)
    # pilastrlar: taban, govde, baslik
    for xx in (-GEN / 2 + 0.24, GEN / 2 - 0.24, (vx + vw / 2 + dx - dw / 2) / 2):
        blok((0.34, 0.10, zb - 0.45), acik, (xx, -0.05, (zb - 0.45) / 2 + 0.45), bevel=0.015)
        blok((0.42, 0.16, 0.45), ahsap, (xx, -0.08, 0.225), bevel=0.02)
        blok((0.44, 0.18, 0.12), acik, (xx, -0.09, zb + 0.04), bevel=0.025)
    tabela(0.0, 3.78, min(GEN * 0.78, 6.6), metin, neon)
    blok((GEN, 0.34, 0.22), MK("Tas", '#c4b8a0', 0.7), (0, -0.04, Z_DUKKAN - 0.02), bevel=0.03)   # kat silmesi
    if tente_renk is not None:
        tente(vx, vw + 0.5, tente_renk[0], tente_renk[1])
    for xx in (-GEN / 2 + 0.24, GEN / 2 - 0.24):
        duvar_feneri(xx, 2.55)


def bina(ad, kat, duvar, sus_r, cerceve_r, dukkan_r, metin, tente_r, neon, tohum,
         balkonlu=False, panjur=None, mansart=False, cicekli=False, klimali=False, genis=False, pencere_sayi=3):
    rnd = random.Random(tohum)
    b = len(OBJS)
    mat = MK("Duvar", duvar, 0.88)
    yan = MK("DuvarYan", ton(duvar, 0.72), 0.9)
    sus = MK("Sus", sus_r, 0.75)
    cerceve = MK("Cerceve", cerceve_r, 0.5)
    zust = Z_DUKKAN + kat * Z_KAT
    h = zust + 0.9
    # govde: ust katlar cephenin 40 cm arkasindan, zemin kat dukkanin arkasindan baslar
    blok((GEN, DERIN - 0.40, h - Z_DUKKAN), yan, (0, 0.40 + (DERIN - 0.40) / 2, (h + Z_DUKKAN) / 2))
    blok((GEN, DERIN - 1.55, Z_DUKKAN), yan, (0, 1.55 + (DERIN - 1.55) / 2, Z_DUKKAN / 2))
    for xx in (-GEN / 2 + 0.05, GEN / 2 - 0.05):
        blok((0.10, 1.30, Z_DUKKAN), yan, (xx, 0.26 + 0.65, Z_DUKKAN / 2))
    dukkan(rnd, dukkan_r, metin, tente_r, neon, genis)
    n = pencere_sayi
    pw = 1.20 if n >= 3 else 1.6
    for k in range(kat):
        z0 = Z_DUKKAN + k * Z_KAT
        fransiz = balkonlu and k == 0
        za = z0 + (0.20 if fransiz else 0.95)
        zu = z0 + 2.62
        xs = [-GEN / 2 + GEN * (j + 0.5) / n for j in range(n)]
        duvar_parcalari(-GEN / 2, GEN / 2, z0, z0 + Z_KAT, [(x, pw, za, zu) for x in xs], mat)
        for j, x in enumerate(xs):
            pencere(x, pw, za, zu, sus, cerceve, rnd, rnd.random() < 0.5, panjur, kemer=(k == kat - 1 and not mansart))
            if fransiz:
                balkon(x, pw + 0.7, z0 + 0.20, sus)
            elif cicekli and rnd.random() < 0.6:
                cicek_kasasi(x, pw, za - 0.02, rnd)
        if klimali and k % 2 == 1:
            klima(xs[0] + pw / 2 + 0.75, z0 + 1.3)
        if k > 0:
            blok((GEN, 0.34, 0.10), sus, (0, 0.10, z0), bevel=0.02)                 # kat silmesi
    demir = MK("Boru", '#5a5e66', 0.5, 0.6)
    sil(0.05, zust - 0.2, demir, (-GEN / 2 + 0.09, -0.07, (zust - 0.2) / 2 + 0.2), segs=8)     # yagmur borusu
    if mansart:
        # mansart cati: one egik arduvaz yuzey, cati pencereleri, ustte duz teras
        ard = MK("Arduvaz", '#4a5260', 0.6)
        kornis(zust - 0.10, sus)
        mh, md = 2.5, 1.1
        aci = math.atan2(md, mh)
        boy = math.hypot(md, mh)
        blok((GEN, 0.18, boy), ard, (0, md / 2 + 0.05, zust + 0.35 + mh / 2), (-aci, 0, 0))
        blok((GEN, DERIN - md, 0.20), ard, (0, md + (DERIN - md) / 2, zust + 0.35 + mh - 0.10))
        blok((GEN, DERIN - 0.5, mh), yan, (0, 0.5 + (DERIN - 0.5) / 2 + 0.3, zust + 0.35 + mh / 2 - 0.12))
        for x in (-3.0, 0.0, 3.0):
            blok((1.25, 1.0, 1.45), sus, (x, 0.42, zust + 1.25), bevel=0.02)
            blok((0.95, 0.04, 1.05), MK("CamIsik", '#ffc070', 0.5, 0, 1.3) if rnd.random() < 0.5 else MK("Cam", '#1a2434', 0.06, 0.6),
                 (x, -0.09, zust + 1.22))
            blok((0.05, 0.05, 1.05), cerceve, (x, -0.11, zust + 1.22))
            blok((1.45, 1.15, 0.10), ard, (x, 0.40, zust + 2.02), bevel=0.02)
        for x in (-4.0, 3.6):
            blok((0.7, 0.7, 1.5), MK("Baca", '#8a4a38', 0.85), (x, 3.0, zust + 0.35 + mh + 0.6))
            blok((0.85, 0.85, 0.10), sus, (x, 3.0, zust + 0.35 + mh + 1.38))
    else:
        blok((GEN, 0.30, 0.9), mat, (0, 0.15, zust + 0.45))                          # parapet
        kornis(zust + 0.30, sus)
        blok((GEN, 0.40, 0.08), sus, (0, 0.13, h + 0.04), bevel=0.02)
        blok((GEN, DERIN - 0.3, 0.06), MK("Cati", '#3a3a40', 0.9), (0, 0.3 + (DERIN - 0.3) / 2, h - 0.25))
        bx = rnd.uniform(-3.5, 3.5)
        blok((0.7, 0.9, 1.3), MK("Baca", '#8a4a38', 0.85), (bx, 2.2, h + 0.4))
        blok((0.85, 1.05, 0.10), sus, (bx, 2.2, h + 1.08))
        if klimali:
            blok((1.4, 1.0, 0.8), MK("Klima", '#d8d6d0', 0.5), (-bx * 0.6, 3.6, h + 0.2), bevel=0.04)
    ob = birlestir(ad, b)
    fbx_kaydet(ob, ad)


def agac_parcalari(x, y, z0, rnd, boy=5.6, tac=1.5, renkler=('#3f6b3a', '#4f8040', '#6a9a48')):
    """Dogal agac: incelen govde, iki uc dal, ust uste binen yaprak kumeleri (altta koyu, ustte acik)."""
    kabuk = MK("Govde", '#5a4030', 0.9)
    gh = boy * 0.42
    sil(0.16, gh, kabuk, (x, y, z0 + gh / 2), r2=0.10, segs=8)
    sil(0.24, 0.12, kabuk, (x, y, z0 + 0.06), r2=0.17, segs=8)
    tepe = (x, y, z0 + gh)
    for a in (0.6, 2.7, 4.6):
        u = (x + math.cos(a) * tac * 0.45, y + math.sin(a) * tac * 0.45, z0 + gh + boy * 0.16)
        kapsul(tepe, u, 0.055, kabuk, 6, 2)
    koyu, orta, acik = (MK("Yaprak", r, 0.85) for r in renkler)
    zc = z0 + gh + (boy - gh) * 0.45
    for i in range(9):
        a = rnd.uniform(0, 2 * PI)
        d = rnd.uniform(0.25, 0.75) * tac
        zz = zc + rnd.uniform(-0.9, 0.5) * (boy - gh) * 0.35
        yumru(rnd.uniform(0.55, 0.80) * tac * 0.62, koyu if zz < zc - 0.25 else orta, (x + math.cos(a) * d, y + math.sin(a) * d, zz), rnd,
              (1.0, 1.0, 0.82))
    for i in range(4):
        a = rnd.uniform(0, 2 * PI)
        d = rnd.uniform(0.0, 0.45) * tac
        yumru(rnd.uniform(0.50, 0.70) * tac * 0.62, acik, (x + math.cos(a) * d, y + math.sin(a) * d, zc + (boy - gh) * rnd.uniform(0.22, 0.40)), rnd,
              (1.0, 1.0, 0.8))


def bina_park():
    """Park dilimi: tas kaide + demir parmaklik + kapi direkleri; arkada cim, cali ve agaclar."""
    rnd = random.Random(77)
    b = len(OBJS)
    tas = MK("Tas", '#b8ae9c', 0.8)
    demir = MK("Demir", '#1b1b20', 0.5, 0.4)
    blok((GEN, DERIN, 0.12), MK("Cim", '#4a6e3a', 0.95), (0, DERIN / 2, Z_KALDIRIM + 0.01))
    blok((GEN, 0.36, 0.62), tas, (0, 0.18, 0.31 + Z_KALDIRIM * 0.5), bevel=0.03)
    blok((GEN, 0.44, 0.08), tas, (0, 0.18, 0.72 + Z_KALDIRIM * 0.5), bevel=0.02)
    zt = 0.76 + Z_KALDIRIM * 0.5
    for xx in (-4.75, -1.6, 1.6, 4.75):
        blok((0.46, 0.46, 1.9), tas, (xx, 0.18, zt + 0.5), bevel=0.03)
        blok((0.58, 0.58, 0.12), tas, (xx, 0.18, zt + 1.5), bevel=0.03)
        top(0.17, tas, (xx, 0.18, zt + 1.72), u=10, v=6)
    for zz in (zt + 0.12, zt + 1.15):
        blok((GEN - 0.4, 0.035, 0.035), demir, (0, 0.18, zz))
    n = 44
    for i in range(n):
        xx = -GEN / 2 + 0.3 + (GEN - 0.6) * i / (n - 1)
        if min(abs(xx - p) for p in (-4.75, -1.6, 1.6, 4.75)) < 0.28:
            continue
        blok((0.022, 0.022, 1.25), demir, (xx, 0.18, zt + 0.66))
        blok((0.05, 0.05, 0.10), demir, (xx, 0.18, zt + 1.33), (0, PI / 4, 0))
    agac_parcalari(-2.8, 3.2, Z_KALDIRIM, rnd, 7.2, 2.1)
    agac_parcalari(2.4, 4.4, Z_KALDIRIM, rnd, 6.4, 1.9, ('#4a6a30', '#6a8a3a', '#8aa848'))
    cali = MK("Yaprak", '#3a5e34', 0.9)
    for i in range(7):
        yumru(rnd.uniform(0.45, 0.7), cali, (-4.2 + i * 1.4 + rnd.uniform(-0.2, 0.2), 1.2 + rnd.uniform(-0.2, 0.3), Z_KALDIRIM + 0.45), rnd, (1.2, 1.0, 0.8))
    # arka plan: koyu duvar (parkin arkasi bos gorunmesin)
    blok((GEN, 0.3, 3.2), MK("DuvarYan", '#4a4038', 0.9), (0, DERIN - 0.15, 1.6))
    ob = birlestir("Bina_Park", b)
    fbx_kaydet(ob, "Bina_Park")


def binalar_uret():
    bina("Bina_1", 3, '#b5563c', '#d6c8ae', '#ece6da', '#1f3a32', "BURGER QUEEN", ('#c8473a', '#f4ebdd'), '#ffc83a', 11, balkonlu=True)
    bina("Bina_2", 4, '#d9c7a6', '#b8ae9c', '#3c2a22', '#4a1f26', "KEBAB KING", ('#2f7d5b', '#f4ebdd'), '#ff5a7a', 12,
         panjur='#2f5d4e', klimali=True)
    bina("Bina_3", 2, '#5e7186', '#d6c8ae', '#ece6da', '#26242c', "SUSHI SAMURAI", ('#22507a', '#f2e6d0'), '#5ad0f0', 13, mansart=True)
    bina("Bina_4", 3, '#d2a04a', '#e0d8c8', '#2d2a30', '#1e2c44', "MARKET 24", ('#e0a030', '#3a2a20'), '#6ee07a', 14,
         cicekli=True, genis=True)
    bina("Bina_5", 5, '#7a4a3c', '#c4b497', '#e0d8c8', '#2c3a3e', "CORNER SHOP", None, '#ff9a3c', 15, balkonlu=True, klimali=True,
         pencere_sayi=4)
    bina_park()


# ================================================================== 3. yol dilimleri ve dokular
def yol(ad, tur):
    """10 m'lik dilim. tur: 'a' duz, 'b' rogar + yama + izgara, 'gecit' yaya gecidi."""
    b = len(OBJS)
    asfalt = MK("DokuAsfalt", '#ffffff', 0.72)
    kald = MK("DokuKaldirim", '#ffffff', 0.8)
    levha(-YOL_YARI, YOL_YARI, -5.0, 5.0, 0.0, asfalt, 4.0)
    bordur = MK("Bordur", '#a8a49e', 0.7)
    sari = MK("Cizgi", '#e8b830', 0.6)
    beyaz = MK("Cizgi", '#e6e2d4', 0.6)
    zc = 0.012
    for s in (-1, 1):
        x0 = s * YOL_YARI
        blok((0.22, 10.0, Z_KALDIRIM + 0.01), bordur, (x0 + s * 0.11, 0, (Z_KALDIRIM + 0.01) / 2), bevel=0.025)
        for yy in (-2.5, 2.5):
            blok((0.23, 0.012, Z_KALDIRIM + 0.014), MK("Derz", '#6a6660', 0.8), (x0 + s * 0.11, yy, (Z_KALDIRIM + 0.012) / 2))
        xa, xb = sorted((x0 + s * 0.22, x0 + s * (0.22 + KALDIRIM_GEN)))
        levha(xa, xb, -5.0, 5.0, Z_KALDIRIM, kald, 2.0)
        blok((0.30, 10.0, 0.006), MK("Oluk", '#26262a', 0.35), (s * (YOL_YARI - 0.15), 0, 0.004))     # oluk (koyu, islak)
        blok((0.12, 10.0, 0.004), beyaz, (s * (YOL_YARI - 0.42), 0, zc))                              # kenar cizgisi
    if tur == 'gecit':
        x = -YOL_YARI + 0.75
        while x < YOL_YARI - 0.4:
            blok((0.55, 3.2, 0.004), beyaz, (x, 0, zc))
            x += 1.1
        for yy in (-2.3, 2.3):
            blok((2 * YOL_YARI - 1.0, 0.25, 0.004), beyaz, (0, yy, zc))
    else:
        for xx in (-0.13, 0.13):
            blok((0.11, 10.0, 0.004), sari, (xx, 0, zc))                                              # cift orta cizgi
        for s in (-1, 1):
            for y0 in (-4.25, 0.75):
                blok((0.13, 3.0, 0.004), beyaz, (s * YOL_YARI / 2, y0 + 1.5, zc))                     # serit cizgisi
    if tur == 'b':
        dokum = MK("Dokum", '#3a3c42', 0.55, 0.6)
        sil(0.36, 0.014, dokum, (1.6, 1.8, 0.008), segs=20)
        torus(0.36, 0.022, MK("Dokum2", '#2a2c30', 0.5, 0.6), (1.6, 1.8, 0.006), seg=20, rseg=6)
        for i in range(-2, 3):
            blok((0.44 - abs(i) * 0.06, 0.03, 0.006), MK("Dokum2", '#2a2c30', 0.5, 0.6), (1.6, 1.8 + i * 0.11, 0.017))
        blok((1.8, 2.6, 0.004), MK("Yama", '#2c2d31', 0.6), (-3.2, -1.2, 0.008))                      # asfalt yamasi
        for s in (-1, 1):
            blok((0.42, 0.62, 0.012), MK("Izgara", '#2a2c30', 0.5, 0.6), (s * (YOL_YARI - 0.24), s * 3.1, 0.008))
            for i in range(5):
                blok((0.36, 0.035, 0.008), MK("Izgara2", '#121214', 0.6), (s * (YOL_YARI - 0.24), s * 3.1 - 0.24 + i * 0.12, 0.014))
    ob = birlestir(ad, b)
    fbx_kaydet(ob, ad)


def _png(yol, a):
    """a: (h, w, 3) float 0..1 -> PNG."""
    import numpy as np
    h, w = a.shape[0], a.shape[1]
    p = np.ones((h, w, 4), dtype=np.float32)
    p[:, :, :3] = np.clip(a, 0.0, 1.0)
    img = bpy.data.images.new("MkDoku", w, h, alpha=False)
    try:
        img.pixels.foreach_set(p.ravel())
        img.filepath_raw = yol
        img.file_format = 'PNG'
        img.save()
    finally:
        bpy.data.images.remove(img)
    log("yazildi %s (%dx%d, %.0f KB)" % (os.path.basename(yol), w, h, os.path.getsize(yol) / 1024.0 if os.path.exists(yol) else 0))


def _gurultu(np, rs, n, olcek):
    """Tekrarlayan (kenarlari uyan) yumusak gurultu: dusuk cozunurluklu rastgele izgaranin dongusel buyutulmesi."""
    k = max(2, n // olcek)
    g = rs.rand(k, k).astype(np.float32)
    x = np.arange(n) * (k / float(n))
    i0 = np.floor(x).astype(int) % k
    i1 = (i0 + 1) % k
    f = (x - np.floor(x)).astype(np.float32)
    f = f * f * (3 - 2 * f)
    a = g[i0][:, i0] * (1 - f)[None, :] + g[i0][:, i1] * f[None, :]
    b = g[i1][:, i0] * (1 - f)[None, :] + g[i1][:, i1] * f[None, :]
    return a * (1 - f)[:, None] + b * f[:, None]


def dokular_uret():
    import numpy as np
    n = 512
    rs = np.random.RandomState(5)
    # asfalt (4 m): koyu gri, ince tane, genis ton lekeleri, birkac acik cakil
    ince = rs.rand(n, n).astype(np.float32)
    leke = _gurultu(np, rs, n, 96) * 0.6 + _gurultu(np, rs, n, 32) * 0.4
    v = 0.155 + (ince - 0.5) * 0.05 + (leke - 0.5) * 0.07
    cakil = (rs.rand(n, n) > 0.992).astype(np.float32) * 0.10
    v = v + cakil
    asfalt = np.stack([v * 1.00, v * 1.00, v * 1.06], axis=2)
    _png(os.path.join(CIKTI, "doku_asfalt.png"), asfalt)
    # kaldirim (2 m): 4 x 4 saskin dizili tas (50 cm), koyu derz, tas basina ton farki, hafif tane
    yy, xx = np.mgrid[0:n, 0:n]
    tas = n // 4
    satir = yy // tas
    xk = (xx + (satir % 2) * (tas // 2)) % n
    sutun = xk // tas
    ton_ = rs.rand(4, 4).astype(np.float32)[satir % 4, sutun % 4]
    derz = np.minimum(np.minimum(yy % tas, tas - 1 - yy % tas), np.minimum(xk % tas, tas - 1 - xk % tas)).astype(np.float32)
    derz_k = np.clip(derz / 3.0, 0.0, 1.0)
    v = 0.50 + (ton_ - 0.5) * 0.10 + (rs.rand(n, n).astype(np.float32) - 0.5) * 0.04 + (_gurultu(np, rs, n, 64) - 0.5) * 0.06
    v = v * (0.45 + 0.55 * derz_k)
    kald = np.stack([v * 1.03, v * 1.00, v * 0.96], axis=2)
    _png(os.path.join(CIKTI, "doku_kaldirim.png"), kald)


# ================================================================== 4. arabalar
def araba_teker(ad_list, x, y, r, lastik, jant, koyu):
    b = len(OBJS)
    torus(r - 0.095, 0.095, lastik, (x, y, r), axis='X', seg=24, rseg=8)
    sil(r - 0.12, 0.17, jant, (x, y, r), axis='X', bevel=0.015, segs=18)
    sil(0.06, 0.20, koyu, (x, y, r), axis='X', segs=10)
    for i in range(5):
        blok((0.185, 0.04, (r - 0.13) * 2), koyu, (x, y, r), (i * PI / 5, 0, 0))
    return b


def araba(ad, tip):
    """Stilize ama detayli araba. Calisma eksenleri: ileri +Y; sonunda cevrilir (on -Y). tip: 'hatch', 'taksi', 'van'."""
    global ROOT
    ROOT = bos_nesne("Cevir", (0, 0, 0), (0, 0, PI))
    if tip == 'van':
        L, W, H, r = 4.9, 1.92, 2.05, 0.34
        boya = MK("VanBoya", '#eeeae0', 0.4)
    elif tip == 'taksi':
        L, W, H, r = 4.5, 1.78, 1.46, 0.32
        boya = MK("TaksiBoya", '#f2c230', 0.35)
    else:
        L, W, H, r = 3.95, 1.74, 1.46, 0.31
        boya = MK("ArabaBoya", '#c8473a', 0.35)
    cam = MK("ArabaCam", '#141c28', 0.05, 0.7)
    koyu = MK("Koyu", '#1c1b20', 0.5, 0.1)
    plastik = MK("Plastik", '#2a2a2e', 0.7)
    krom = MK("Krom", '#d0d5de', 0.14, 0.95)
    lastik = MK("Lastik", '#151517', 0.85)
    jant = MK("Jant", '#c4c8d0', 0.25, 0.9)
    far = MK("Far", '#fff0d0', 0.3, 0, 2.6)
    stop = MK("Stop", '#ff2a1a', 0.4, 0, 1.8)
    b = len(OBJS)
    z_alt = 0.26
    if tip == 'van':
        rb((W, L, 0.95), boya, (0, 0, z_alt + 0.475), r=0.12)                                # alt govde
        rb((W * 0.96, L * 0.70, 0.95), boya, (0, -L * 0.13, z_alt + 1.30), r=0.14)           # yuk bolumu
        rb((W * 0.94, 1.15, 0.72), cam, (0, L * 0.5 - 1.02, z_alt + 1.22), (-0.22, 0, 0), r=0.10)   # kabin camlari
        rb((W * 0.95, 1.0, 0.09), boya, (0, L * 0.5 - 1.25, z_alt + 1.60), r=0.04)           # kabin tavani
        for s in (-1, 1):
            blok((0.02, L * 0.52, 0.42), MK("VanSerit", '#f07a1a', 0.4), (s * (W * 0.48 + 0.005), -L * 0.14, z_alt + 1.05))
            blok((0.012, 0.012, 1.5), plastik, (s * (W * 0.48 + 0.006), L * 0.18, z_alt + 1.0))   # surgulu kapi cizgisi
        kabin_y, kabin_u = L * 0.5 - 1.0, 1.1
    else:
        rb((W, L, 0.60), boya, (0, 0, z_alt + 0.30), r=0.15)                                 # alt govde
        kb = L * (0.50 if tip == 'hatch' else 0.44)
        ky = -L * (0.10 if tip == 'hatch' else 0.04)
        rb((W * 0.86, kb, 0.56), cam, (0, ky, z_alt + 0.82), r=0.17)                         # kabin (cam govde)
        rb((W * 0.84, kb * 0.74, 0.08), boya, (0, ky - kb * 0.02, z_alt + 1.105), r=0.035)   # tavan
        for s in (-1, 1):                                                                    # direkler (govde renginde)
            for yy, eg in ((ky + kb * 0.40, -0.55), (ky - kb * 0.04, 0.0), (ky - kb * 0.42, 0.45 if tip == 'hatch' else 0.75)):
                blok((0.06, 0.07, 0.56), boya, (s * W * 0.415, yy, z_alt + 0.84), (eg, 0, 0), bevel=0.015)
            blok((0.02, kb * 0.86, 0.035), boya, (s * W * 0.43, ky, z_alt + 0.585))          # cam alti cita
        kabin_y, kabin_u = ky, kb
        if tip == 'taksi':
            rb((0.46, 0.20, 0.15), MK("TaksiTabela", '#fff4c0', 0.4, 0, 1.6), (0, ky, z_alt + 1.22), r=0.04, sub=0)
            for s in (-1, 1):
                for i in range(8):                                                           # dama serit
                    blok((0.012, 0.16, 0.08), koyu if i % 2 == 0 else MK("Beyaz", '#f4f0e8', 0.5),
                         (s * (W * 0.5 + 0.004), -1.3 + i * 0.34, z_alt + 0.42 + (0.08 if i % 2 else 0.0)))
    # tamponlar, izgara, farlar, stoplar, plakalar
    for s, yy in ((1, L / 2), (-1, -L / 2)):
        rb((W * 0.98, 0.26, 0.24), plastik, (0, yy - s * 0.06, z_alt + 0.10), r=0.07)
        blok((0.46, 0.012, 0.115), MK("Plaka", '#f0eee6', 0.4), (0, yy + s * 0.075, z_alt + 0.13), bevel=0.004)
    yo = L / 2
    blok((W * 0.50, 0.03, 0.14), koyu, (0, yo + 0.005, z_alt + 0.40), bevel=0.01)                      # izgara
    for i in range(3):
        blok((W * 0.46, 0.02, 0.012), krom, (0, yo + 0.022, z_alt + 0.36 + i * 0.04))
    for s in (-1, 1):
        rb((0.34, 0.08, 0.17), far, (s * W * 0.34, yo - 0.005, z_alt + 0.42), r=0.05, sub=0)           # far
        rb((0.36, 0.06, 0.19), krom, (s * W * 0.34, yo - 0.035, z_alt + 0.42), r=0.05, sub=0)
        rb((0.16, 0.05, 0.07), MK("Sinyal", '#ffb030', 0.4, 0, 1.2), (s * W * 0.40, yo - 0.02, z_alt + 0.24), r=0.02, sub=0)
        rb((0.30, 0.07, 0.16) if tip != 'van' else (0.14, 0.07, 0.50), stop, (s * W * 0.37, -yo + 0.01, z_alt + (0.44 if tip != 'van' else 0.80)),
           r=0.03, sub=0)
        # aynalar, kapi kollari, kapi cizgileri, yan cita, camurluk kaslari (koyu yay)
        rb((0.16, 0.10, 0.11), boya, (s * (W / 2 + 0.07), kabin_y + kabin_u * 0.36, z_alt + 0.66), r=0.035)
        for yy in (kabin_y + kabin_u * 0.10, kabin_y - kabin_u * 0.28) if tip != 'van' else (kabin_y - 0.25,):
            blok((0.015, 0.13, 0.03), krom, (s * (W / 2 + 0.004), yy, z_alt + 0.50))
            blok((0.008, 0.012, 0.52), koyu, (s * (W / 2 + 0.002), yy + 0.30, z_alt + 0.30))
        blok((0.012, L * 0.62, 0.05), plastik, (s * (W / 2 + 0.003), 0, z_alt + 0.14))
        for yy in (L * 0.31, -L * 0.31):
            sil(r + 0.07, 0.02, koyu, (s * (W / 2 - 0.004), yy, r + 0.02), axis='X', segs=18)     # camurluk yuvasi (tekerin arkasinda koyu halka)
    blok((W * 0.70, 0.010, 0.012), koyu, (0, L / 2 - L * 0.20, z_alt + 0.605))                         # kaput cizgisi
    rb((W * 0.5, 0.30, 0.05), koyu, (0, 0, z_alt - 0.03), r=0.02, sub=0)                               # alt
    govde = birlestir(ad, b)
    for adt, x, y in (("Teker_OnSol", -W / 2 + 0.05, L * 0.31), ("Teker_OnSag", W / 2 - 0.05, L * 0.31),
                      ("Teker_ArkaSol", -W / 2 + 0.05, -L * 0.31), ("Teker_ArkaSag", W / 2 - 0.05, -L * 0.31)):
        bb = araba_teker(None, x, y, r, lastik, jant, koyu)
        t = birlestir(adt, bb, (-x, -y, r))
        bagla(t, govde)
    fbx_kaydet(govde, ad)


def arabalar_uret():
    for ad, tip in (("Araba_1", 'hatch'), ("Araba_2", 'taksi'), ("Araba_3", 'van')):
        araba(ad, tip)
        temizle()


# ================================================================== 5. sokak donatilari (orijin tabanin ortasi, on -Y)
def donati(ad, kur, cocuk=None):
    b = len(OBJS)
    kur()
    ob = birlestir(ad, b)
    if cocuk is not None:
        cad, ckur, pivot = cocuk
        b = len(OBJS)
        ckur()
        c = birlestir(cad, b, pivot)
        bagla(c, ob)
    fbx_kaydet(ob, ad)
    temizle()


LAMBA_ISIK = (0.0, -1.05, 4.92)


def lamba_kur():
    """Klasik dokum sokak lambasi: halkali taban, incelen direk, yola (-Y) uzanan kavisli kol, fener."""
    koyu = MK("Dokum", '#1c1e24', 0.4, 0.6)
    sil(0.17, 0.50, koyu, (0, 0, 0.25), r2=0.12, bevel=0.03, segs=14)
    sil(0.20, 0.07, koyu, (0, 0, 0.04), bevel=0.02, segs=14)
    sil(0.135, 0.06, koyu, (0, 0, 0.52), bevel=0.02, segs=14)
    sil(0.085, 4.60, koyu, (0, 0, 0.50 + 2.30), r2=0.055, segs=12)
    sil(0.075, 0.08, koyu, (0, 0, 5.12), bevel=0.02, segs=12)
    for zz in (1.4, 3.6):
        sil(0.09, 0.05, koyu, (0, 0, zz), bevel=0.015, segs=12)
    zt = 5.15
    pts = []
    for i in range(7):
        a = PI * 0.5 * i / 6
        pts.append((0, -1.05 * (1 - math.cos(a)) * 0.55, zt + 0.40 * math.sin(a)))
    for i in range(1, 5):
        t = i / 4
        pts.append((0, -1.05 * (0.55 + 0.45 * t), zt + 0.40 - 0.16 * t * t))
    zincir(pts, 0.030, koyu, 8)
    zincir([(0, -0.10, zt - 0.5), (0, -0.50, zt + 0.25)], 0.014, koyu, 6)            # destek
    zf = zt + 0.24
    sil(0.035, 0.14, koyu, (0, -1.05, zf - 0.07), segs=8)
    sil(0.30, 0.16, koyu, (0, -1.05, zf - 0.20), r2=0.09, bevel=0.02, segs=16)        # sapka
    sil(0.30, 0.03, koyu, (0, -1.05, zf - 0.285), segs=16)


def lamba_isik():
    top(0.16, MK("LambaIsik", '#ffc878', 0.4, 0, 3.5), LAMBA_ISIK, (1.0, 1.0, 0.62), 12, 8)


def agac_kur(tohum, boy, tac, renkler):
    def f():
        rnd = random.Random(tohum)
        # agac cukuru: dokum izgara
        blok((1.3, 1.3, 0.03), MK("Dokum", '#1c1e24', 0.4, 0.6), (0, 0, 0.015), bevel=0.008)
        blok((0.9, 0.9, 0.04), MK("Toprak", '#4a3a2c', 0.95), (0, 0, 0.02))
        agac_parcalari(0, 0, 0.0, rnd, boy, tac, renkler)
    return f


def bank_kur():
    ahsap = MK("BankAhsap", '#7a5232', 0.6)
    demir = MK("Dokum", '#1c1e24', 0.4, 0.6)
    for xx in (-0.78, 0.78):
        blok((0.06, 0.50, 0.44), demir, (xx, 0, 0.22), bevel=0.015)
        blok((0.06, 0.06, 0.50), demir, (xx, 0.24, 0.68), (0.18, 0, 0), bevel=0.015)
        zincir([(xx, -0.24, 0.44), (xx, -0.26, 0.62), (xx, 0.10, 0.66)], 0.022, demir, 6)   # kolcak
    for i in range(4):
        blok((1.80, 0.10, 0.035), ahsap, (0, -0.18 + i * 0.125, 0.46), bevel=0.012)
    for i in range(3):
        blok((1.80, 0.035, 0.10), ahsap, (0, 0.26 + 0.03 * i, 0.58 + i * 0.13), (0.18, 0, 0), bevel=0.012)


def cop_kur():
    yesil = MK("Cop", '#2a4a3e', 0.5)
    sil(0.24, 0.80, yesil, (0, 0, 0.42), r2=0.27, bevel=0.02, segs=16)
    sil(0.285, 0.05, MK("Dokum", '#1c1e24', 0.4, 0.6), (0, 0, 0.84), bevel=0.015, segs=16)
    sil(0.20, 0.02, MK("Karanlik", '#0c0c0e', 0.9), (0, 0, 0.865), segs=14)
    for i in range(8):
        a = i * PI / 4
        blok((0.03, 0.012, 0.56), MK("Cop2", '#3a6252', 0.5), (math.cos(a) * 0.262, math.sin(a) * 0.262, 0.44), (0, 0, a + PI / 2))
    blok((0.20, 0.012, 0.14), MK("Beyaz", '#f4f0e8', 0.5), (0, -0.262, 0.55))


def musluk_kur():
    """Yangin muslugu."""
    k = MK("Musluk", '#c8372c', 0.4)
    sil(0.15, 0.08, k, (0, 0, 0.04), bevel=0.02, segs=12)
    sil(0.10, 0.55, k, (0, 0, 0.35), bevel=0.02, segs=12)
    sil(0.125, 0.06, k, (0, 0, 0.60), bevel=0.02, segs=12)
    top(0.11, k, (0, 0, 0.66), (1.0, 1.0, 0.8), 12, 8)
    sil(0.035, 0.08, MK("Krom", '#d0d5de', 0.14, 0.95), (0, 0, 0.78), segs=8)
    for s in (-1, 1):
        sil(0.055, 0.12, k, (s * 0.13, 0, 0.42), axis='X', bevel=0.012, segs=10)
        sil(0.07, 0.03, MK("Krom", '#d0d5de', 0.14, 0.95), (s * 0.20, 0, 0.42), axis='X', segs=10)
    sil(0.07, 0.10, k, (0, -0.13, 0.36), axis='Y', bevel=0.012, segs=10)


def saksi_kur():
    """Yuvarlak kil saksi (agzi genis, halkali) + iri simsir topu ve cicekler. u203: eskisi yansitici bantli turuncu kup gibi duruyordu."""
    rnd = random.Random(5)
    kil = MK("Saksi", '#9a5a3c', 0.85)
    sil(0.34, 0.50, kil, (0, 0, 0.25), r2=0.24, bevel=0.02, segs=18)
    torus(0.345, 0.035, MK("Saksi2", '#b06a48', 0.85), (0, 0, 0.50), seg=18, rseg=8)
    sil(0.26, 0.05, MK("Saksi2", '#b06a48', 0.85), (0, 0, 0.03), bevel=0.01, segs=18)
    sil(0.30, 0.03, MK("Toprak", '#3a2c22', 0.95), (0, 0, 0.50), segs=16)
    koyu, acik = MK("Yaprak", '#3f6b3a', 0.85), MK("Yaprak", '#5a8a44', 0.85)
    yumru(0.36, koyu, (0, 0, 0.82), rnd, (1.0, 1.0, 0.95))
    for i in range(5):
        a = i * 2 * PI / 5
        yumru(0.20, acik if i % 2 else koyu, (math.cos(a) * 0.20, math.sin(a) * 0.20, 0.98 + rnd.uniform(-0.05, 0.08)), rnd)
    yumru(0.22, acik, (0, 0, 1.14), rnd)
    cm = MK("Cicek", rnd.choice(['#e8506a', '#f4f0e8', '#f2c14e']), 0.6)
    for i in range(12):
        a = rnd.uniform(0, 2 * PI)
        d = rnd.uniform(0.18, 0.36)
        top(0.04, cm, (math.cos(a) * d, math.sin(a) * d, 0.72 + rnd.uniform(0.0, 0.42)), u=6, v=4)


def trafik_kur():
    """Trafik lambasi: direk, yola (-Y) bakan uc isikli kutu (yesil yanik), yaya dugmesi."""
    koyu = MK("Dokum", '#1c1e24', 0.4, 0.6)
    sil(0.07, 3.2, koyu, (0, 0, 1.6), segs=10)
    sil(0.11, 0.25, koyu, (0, 0, 0.125), bevel=0.02, segs=10)
    blok((0.34, 0.26, 0.95), koyu, (0, -0.12, 2.95), bevel=0.03)
    for i, (r_, e) in enumerate((('#5a1a16', 0.0), ('#5a4a16', 0.0), ('#40ff80', 3.0))):
        sil(0.10, 0.04, MK("TrafikIsik", r_, 0.4, 0, e), (0, -0.26, 3.25 - i * 0.30), axis='Y', segs=12)
        blok((0.26, 0.14, 0.02), koyu, (0, -0.30, 3.37 - i * 0.30), (0.25, 0, 0))                   # siperlik
    blok((0.12, 0.08, 0.20), MK("Sari", '#e8b830', 0.5), (0, -0.09, 1.15), bevel=0.01)


def baba_kur():
    """Dokum baba (bollard): genis taban, bogumlu govde, yansitici bant, yuvarlak baslik."""
    koyu = MK("Dokum", '#1c1e24', 0.4, 0.6)
    sil(0.13, 0.08, koyu, (0, 0, 0.04), r2=0.11, bevel=0.02, segs=14)
    sil(0.085, 0.80, koyu, (0, 0, 0.46), r2=0.07, bevel=0.015, segs=14)
    sil(0.10, 0.04, koyu, (0, 0, 0.30), bevel=0.012, segs=14)
    sil(0.078, 0.06, MK("Bant", '#e8e6dc', 0.3), (0, 0, 0.70), segs=14)
    sil(0.095, 0.04, koyu, (0, 0, 0.86), bevel=0.012, segs=14)
    top(0.085, koyu, (0, 0, 0.90), (1.0, 1.0, 0.8), 12, 8)


def donatilar_uret():
    donati("Donati_Lamba", lamba_kur, ("Isik", lamba_isik, LAMBA_ISIK))
    donati("Donati_Agac_1", agac_kur(21, 5.8, 1.6, ('#3f6b3a', '#4f8040', '#6a9a48')))
    donati("Donati_Agac_2", agac_kur(22, 5.0, 1.35, ('#5a6a2e', '#8a8a34', '#b89a3a')))       # sonbahar tonu
    donati("Donati_Bank", bank_kur)
    donati("Donati_Cop", cop_kur)
    donati("Donati_Musluk", musluk_kur)
    donati("Donati_Saksi", saksi_kur)
    donati("Donati_Trafik", trafik_kur)
    donati("Donati_Baba", baba_kur)


# ================================================================== ana
def ana():
    global SC, ROOT
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(CIKTI, exist_ok=True)
    secim = set(s.strip() for s in os.environ.get("KURYE_HUD_SADECE", "").split(",") if s.strip())
    log("blender", bpy.app.version_string, "cikti", CIKTI, "secim", sorted(secim))
    SC = bpy.context.scene
    for o in list(SC.collection.objects):          # fabrika sahnesindeki kup, isik, kamera
        try:
            bpy.data.objects.remove(o, do_unlink=True)
        except Exception:
            pass
    adimlar = (("scooter", scooter_uret), ("bina", binalar_uret), ("yol", lambda: [yol("Yol_A", 'a'), yol("Yol_B", 'b'), yol("Yol_Gecit", 'gecit')]),
               ("araba", arabalar_uret), ("donati", donatilar_uret), ("doku", dokular_uret))
    hata = 0
    for ad, fn in adimlar:
        if secim and ad not in secim:
            continue
        t1 = time.time()
        try:
            fn()
            log("ok %s %.1fs" % (ad, time.time() - t1))
        except Exception:
            hata += 1
            log("HATA %s\n%s" % (ad, traceback.format_exc()))
        try:
            temizle()
        except Exception as e:
            log("temizlik:", e)
    for m in list(_MADE['materials']):
        try:
            bpy.data.materials.remove(m)
        except Exception:
            pass
    toplam = 0.0
    try:
        for f in os.listdir(CIKTI):
            if f.lower().endswith((".fbx", ".png")):
                toplam += os.path.getsize(os.path.join(CIKTI, f)) / 1048576.0
    except Exception:
        pass
    log("MENU KOSU MODELLERI BITTI -> %s  (toplam %.1f MB%s, %d hata)" % (CIKTI, toplam, "  UYARI: 8 MB'tan buyuk" if toplam > 8 else "", hata))


try:
    ana()
except Exception:
    log("FATAL\n" + traceback.format_exc())
    raise
