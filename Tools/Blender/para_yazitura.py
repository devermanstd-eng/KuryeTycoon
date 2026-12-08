# -*- coding: utf-8 -*-
"""Kurye Tycoon - yazi tura parasi (u173): altin oyun parasi, 36 karelik donme dizisi.
Unity: Kurye Tycoon > Blender > Yazi tura parasini uret. Blender arka planda (-b) calisir; Text Editor'den de olur.

Para (para birimi yok, oyunun kendi jetonu):
  - kalin altin govde, tirtikli (cizgili) kenar
  - iki yuzde yuksek, yuvarlatilmis kenar seridi ve onun icinde boncuk halkasi
  - Yazi yuzu: kabarik "KT" (Kurye Tycoon) ve altinda kucuk bir cizgi
  - Tura yuzu: kabarik bes koseli yildiz, cevresinde isinlar
Isik: iki alan isigi + kameranin arkasinda sadece yansimada gorunen parlak paneller (metal parlak gorunsun diye).
Para yatay eksen (X) etrafinda doner; kare 0 = yazi kameraya donuk, kare KARE/2 = tura.
Cikti: Resources/UI/YaziTura/para_00.png ... (512 px, saydam zemin).
Unity bu kareleri ust uste oynatip parayi havaya atar (Scripts/UI/Arayuz/UiYaziTura.cs, YtKare ile ayni olmali).
"""
import bpy, bmesh, math, os, time

KARE = 36
BOYUT = 512
ORNEK = 64
_T0 = time.time()

kok = os.environ.get("KURYE_TYCOON_KOK") or r"C:\UnityProjectsSSD\KuryeTycoon\Assets\KuryeTycoon"
CIKTI = os.path.join(kok, "Resources", "UI", "YaziTura")
os.makedirs(CIKTI, exist_ok=True)
# Eski dizinin artakalan kareleri (daha fazla kare varsa) silinir
for f in os.listdir(CIKTI):
    if f.startswith("para_") and f.endswith(".png"):
        try:
            n = int(f[5:-4])
            if n >= KARE:
                os.remove(os.path.join(CIKTI, f))
                m = os.path.join(CIKTI, f + ".meta")
                if os.path.exists(m):
                    os.remove(m)
        except ValueError:
            pass


def hx(h):
    h = h.lstrip('#')
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (out[0], out[1], out[2], 1.0)


def malzeme(ad, renk, puruz):
    m = bpy.data.materials.new(ad)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = hx(renk)
    p.inputs["Metallic"].default_value = 1.0
    p.inputs["Roughness"].default_value = puruz
    return m


# ------------------------------------------------------------------ sahne
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene

ZEMIN = malzeme("para_zemin", "#F7B526", 0.34)     # yüzün iç alanı: hafif mat
PARLAK = malzeme("para_parlak", "#FFD452", 0.16)    # kabartmalar ve kenar şeridi: parlak
KENAR = malzeme("para_kenar", "#E09A14", 0.28)      # tırtıklı yan yüz

pivot = bpy.data.objects.new("para_pivot", None)
sc.collection.objects.link(pivot)


def nesne(ad, bm, mat, duz=False):
    me = bpy.data.meshes.new(ad)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(ad, me)
    sc.collection.objects.link(o)
    o.data.materials.append(mat)
    o.parent = pivot
    for p in me.polygons:
        p.use_smooth = not duz
    return o


def yuvarla(o, genislik, parca=3):
    bv = o.modifiers.new("yuvarla", "BEVEL")
    bv.width, bv.segments, bv.limit_method = genislik, parca, 'ANGLE'
    bv.harden_normals = False


# Gövde: z ekseni boyunca KALIN kalınlıkta disk; yan yüz tırtıklı (sırayla içe-dışa)
KALIN = 0.15
TIRTIK = 160
bm = bmesh.new()
alt, ust = [], []
for i in range(TIRTIK * 2):
    a = i * math.pi / TIRTIK
    r = 1.0 if i % 2 == 0 else 0.982
    alt.append(bm.verts.new((r * math.cos(a), r * math.sin(a), -KALIN / 2)))
    ust.append(bm.verts.new((r * math.cos(a), r * math.sin(a), KALIN / 2)))
bm.faces.new(list(reversed(alt)))
bm.faces.new(ust)
n = len(alt)
for i in range(n):
    j = (i + 1) % n
    bm.faces.new((alt[i], alt[j], ust[j], ust[i]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
govde = nesne("para_govde", bm, ZEMIN, duz=True)
govde.data.materials.append(KENAR)
for p in govde.data.polygons:
    if abs(p.normal.z) < 0.5:
        p.material_index = 1
bv = govde.modifiers.new("yuvarla", "BEVEL")
bv.width, bv.segments, bv.limit_method = 0.02, 2, 'ANGLE'


def halka(ad, r_ic, r_dis, yukseklik, z, yon, mat, parca=128):
    """Yüze oturan düz halka şerit (yuvarlatılmış)."""
    bm = bmesh.new()
    ic_a, dis_a, ic_u, dis_u = [], [], [], []
    for i in range(parca):
        a = i * 2 * math.pi / parca
        c, s = math.cos(a), math.sin(a)
        ic_a.append(bm.verts.new((r_ic * c, r_ic * s, 0)))
        dis_a.append(bm.verts.new((r_dis * c, r_dis * s, 0)))
        ic_u.append(bm.verts.new((r_ic * c, r_ic * s, yukseklik)))
        dis_u.append(bm.verts.new((r_dis * c, r_dis * s, yukseklik)))
    for i in range(parca):
        j = (i + 1) % parca
        bm.faces.new((ic_u[i], dis_u[i], dis_u[j], ic_u[j]))
        bm.faces.new((dis_a[i], dis_a[j], dis_u[j], dis_u[i]))
        bm.faces.new((ic_a[j], ic_a[i], ic_u[i], ic_u[j]))
        bm.faces.new((ic_a[i], ic_a[j], dis_a[j], dis_a[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = nesne(ad, bm, mat)
    yuvarla(o, yukseklik * 0.45, 3)
    o.location = (0, 0, z)
    if yon < 0:
        o.rotation_euler = (math.pi, 0, 0)
    return o


def boncuklar(z, yon, r=0.80, adet=56, boy=0.022):
    for i in range(adet):
        a = i * 2 * math.pi / adet
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=boy,
                                             location=(r * math.cos(a), r * math.sin(a), z + yon * boy * 0.3))
        b = bpy.context.active_object
        b.scale = (1, 1, 0.6)
        b.data.materials.append(PARLAK)
        b.parent = pivot
        for p in b.data.polygons:
            p.use_smooth = True


Z = KALIN / 2
for yon in (1, -1):
    halka("para_serit", 0.865, 0.985, 0.045, yon * Z, yon, PARLAK)
    boncuklar(yon * Z, yon)


def yazi_nesnesi(metin, boy, y, yon, kalinlik=0.035):
    bpy.ops.object.text_add(location=(0, 0, 0))
    t = bpy.context.active_object
    t.data.body = metin
    for yol in (r"C:\Windows\Fonts\ariblk.ttf", r"C:\Windows\Fonts\arialbd.ttf"):
        if os.path.exists(yol):
            try:
                t.data.font = bpy.data.fonts.load(yol)
                break
            except Exception:
                pass
    t.data.size = boy
    t.data.extrude = kalinlik
    t.data.bevel_depth = 0.008
    t.data.bevel_resolution = 2
    t.data.align_x, t.data.align_y = 'CENTER', 'CENTER'
    bpy.ops.object.convert(target='MESH')
    t = bpy.context.active_object
    t.data.materials.clear()
    t.data.materials.append(PARLAK)
    t.parent = pivot
    t.location = (0, y * yon, yon * (Z + kalinlik))
    if yon < 0:
        t.rotation_euler = (math.pi, 0, 0)   # arka yüzde: para dönünce düz okunsun
    return t


# ---- Yazı yüzü (+Z): "KT" ve altında kısa çizgi
yazi_nesnesi("KT", 0.74, 0.07, 1)
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0)
cizgi = nesne("para_cizgi", bm, PARLAK)
cizgi.scale = (0.44, 0.045, 0.03)
cizgi.location = (0, -0.42, Z + 0.015)
yuvarla(cizgi, 0.012, 2)
for x in (-0.36, 0.36):   # çizginin iki ucunda küçük boncuk
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.035, location=(x, -0.42, Z + 0.012))
    b = bpy.context.active_object
    b.scale = (1, 1, 0.6)
    b.data.materials.append(PARLAK)
    b.parent = pivot


# ---- Tura yüzü (−Z): yıldız ve ışınlar
def yildiz(r_dis, r_ic, z, yon, yukseklik):
    bm = bmesh.new()
    alt, ust = [], []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5
        r = r_dis if i % 2 == 0 else r_ic
        x, y = r * math.cos(a), r * math.sin(a)
        alt.append(bm.verts.new((x, y, 0)))
    merkez_u = bm.verts.new((0, 0, yukseklik))   # ortası yüksek: piramit gibi, ışık kenarlarda kırılır
    bm.faces.new(list(reversed(alt)))
    for i in range(10):
        j = (i + 1) % 10
        bm.faces.new((alt[i], alt[j], merkez_u))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = nesne("para_yildiz", bm, PARLAK, duz=True)
    o.location = (0, 0, z)
    if yon < 0:
        o.rotation_euler = (math.pi, 0, 0)
    return o


yildiz(0.50, 0.21, -Z, -1, 0.09)
for i in range(10):   # yıldızın çevresinde ince ışınlar (köşelerin arasında)
    a = math.pi / 2 + (i + 0.5) * math.pi / 5
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    isin = nesne("para_isin", bm, PARLAK)
    isin.scale = (0.13, 0.022, 0.018)
    r = 0.62
    # arka yüzde y ekseni ters döner: x aynı, y ters
    isin.location = (r * math.cos(a), -r * math.sin(a), -(Z + 0.009))
    isin.rotation_euler = (0, 0, -a)
    yuvarla(isin, 0.008, 2)

# Para kameraya dönük: yerel +Z (yazı) → dünyada −Y (kamera tarafı)
pivot.rotation_euler = (math.pi / 2, 0, 0)

# ------------------------------------------------------------------ ışık ve kamera
dunya = sc.world or bpy.data.worlds.new("dunya")
sc.world = dunya
dunya.use_nodes = True
bg = dunya.node_tree.nodes.get("Background")
bg.inputs[0].default_value = (0.55, 0.47, 0.36, 1.0)
bg.inputs[1].default_value = 1.0


def alan(ad, enerji, boy, konum, hedef=(0, 0, 0)):
    l = bpy.data.lights.new(ad, "AREA")
    l.energy, l.size = enerji, boy
    o = bpy.data.objects.new(ad, l)
    sc.collection.objects.link(o)
    o.location = konum
    yon = (hedef[0] - konum[0], hedef[1] - konum[1], hedef[2] - konum[2])
    import mathutils
    o.rotation_euler = mathutils.Vector(yon).to_track_quat('-Z', 'Y').to_euler()
    return o


alan("anahtar", 1100, 3.0, (-3.5, -5.5, 4.5))
alan("dolgu", 350, 5.0, (4.5, -4.0, -1.5))
alan("arka", 600, 2.0, (2.0, 3.0, 4.0))   # kenarda parlak çizgi


def yansima_paneli(ad, konum, boyut, guc):
    """Kameraya görünmeyen, sadece metalde yansıyan parlak panel."""
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=konum)
    p = bpy.context.active_object
    p.name = ad
    p.scale = (boyut[0], boyut[1], 1)
    import mathutils
    yon = mathutils.Vector((-konum[0], -konum[1], -konum[2]))
    p.rotation_euler = yon.to_track_quat('Z', 'Y').to_euler()
    m = bpy.data.materials.new(ad)
    m.use_nodes = True
    nt = m.node_tree
    for nd in list(nt.nodes):
        nt.nodes.remove(nd)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = (1.0, 0.97, 0.9, 1.0)
    em.inputs[1].default_value = guc
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], out.inputs[0])
    p.data.materials.append(m)
    try:
        p.visible_camera = False
        p.visible_shadow = False
    except Exception:
        pass
    return p


yansima_paneli("panel_ust", (-1.5, -6.0, 3.5), (5.0, 1.6), 14.0)
yansima_paneli("panel_yan", (4.0, -5.0, 0.5), (1.2, 4.0), 7.0)

kam = bpy.data.cameras.new("kamera")
kam.type = 'ORTHO'
kam.ortho_scale = 2.3
ko = bpy.data.objects.new("kamera", kam)
sc.collection.objects.link(ko)
ko.location = (0, -10, 0)
ko.rotation_euler = (math.pi / 2, 0, 0)
sc.camera = ko

r = sc.render
r.engine = 'CYCLES'
sc.cycles.samples = ORNEK
try:
    sc.cycles.use_denoising = True
except Exception:
    pass
r.film_transparent = True
r.resolution_x = r.resolution_y = BOYUT
r.resolution_percentage = 100
r.image_settings.file_format = 'PNG'
r.image_settings.color_mode = 'RGBA'
for vt in ('Standard',):
    try:
        sc.view_settings.view_transform = vt
        break
    except Exception:
        pass
for gorunum in ('Medium High Contrast', 'None'):
    try:
        sc.view_settings.look = gorunum
        break
    except Exception:
        pass

# ------------------------------------------------------------------ kareler
for i in range(KARE):
    pivot.rotation_euler = (math.pi / 2 + i * 2 * math.pi / KARE, 0, 0)
    r.filepath = os.path.join(CIKTI, "para_%02d.png" % i)
    bpy.ops.render.render(write_still=True)
    print("para kare %d/%d" % (i + 1, KARE))

print("YAZI TURA PARASI BITTI %.0f sn -> %s" % (time.time() - _T0, CIKTI))
