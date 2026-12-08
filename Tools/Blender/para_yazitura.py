# -*- coding: utf-8 -*-
"""Kurye Tycoon - yazi tura parasi (u172): basit altin para, 24 karelik donme dizisi.
Unity: Kurye Tycoon > Blender > Yazi tura parasini uret. Blender arka planda (-b) calisir; Text Editor'den de olur.

Para: duz altin disk, iki yuzde kabarik kenar halkasi.
  Yazi yuzu: kabarik "1" ve altinda "EURO".   Tura yuzu: kabarik bes koseli yildiz.
Para yatay eksen (X) etrafinda doner; kare 0 = yazi kameraya donuk, kare 12 = tura.
Cikti: Resources/UI/YaziTura/para_00.png ... para_23.png (256 px, saydam zemin).
Unity bu kareleri ust uste oynatip parayi havaya atar (Scripts/UI/Arayuz/UiYaziTura.cs);
kareler yoksa Unity kendi cizdigi yedek parayi kullanir.
"""
import bpy, bmesh, math, os, time

KARE = 24
BOYUT = 256
ORNEK = 48
_T0 = time.time()

kok = os.environ.get("KURYE_TYCOON_KOK") or r"C:\UnityProjectsSSD\KuryeTycoon\Assets\KuryeTycoon"
CIKTI = os.path.join(kok, "Resources", "UI", "YaziTura")
os.makedirs(CIKTI, exist_ok=True)


def hx(h):
    h = h.lstrip('#')
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (out[0], out[1], out[2], 1.0)


def malzeme(ad, renk, metal=1.0, puruz=0.32):
    m = bpy.data.materials.new(ad)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = hx(renk)
    p.inputs["Metallic"].default_value = metal
    p.inputs["Roughness"].default_value = puruz
    return m


# ------------------------------------------------------------------ sahne
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene

ALTIN = malzeme("para_altin", "#F2A916", 1.0, 0.34)
KABARIK = malzeme("para_kabarik", "#FFD84A", 1.0, 0.22)
KENAR = malzeme("para_kenar", "#D98E08", 1.0, 0.40)

pivot = bpy.data.objects.new("para_pivot", None)
sc.collection.objects.link(pivot)


def bagla(o, mat):
    o.data.materials.clear()
    o.data.materials.append(mat)
    o.parent = pivot


# Gövde: disk (z ekseni boyunca 0,16 kalın), kenarı yuvarlatılmış
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=1.0, depth=0.16, location=(0, 0, 0))
govde = bpy.context.active_object
govde.name = "para_govde"
bv = govde.modifiers.new("yuvarla", "BEVEL")
bv.width, bv.segments, bv.limit_method = 0.035, 3, 'ANGLE'
bagla(govde, ALTIN)
for p in govde.data.polygons:
    p.use_smooth = True
govde.data.materials.append(KENAR)
for p in govde.data.polygons:   # yan yüz (normali yatay) koyu altın
    if abs(p.normal.z) < 0.5:
        p.material_index = 1

# Kenar halkaları (iki yüzde kabarık)
for z in (0.082, -0.082):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.86, minor_radius=0.045, major_segments=96, minor_segments=12, location=(0, 0, z))
    h = bpy.context.active_object
    h.scale = (1, 1, 0.45)
    bagla(h, KABARIK)
    for p in h.data.polygons:
        p.use_smooth = True


def yazi(metin, boy, y, z, ters):
    bpy.ops.object.text_add(location=(0, 0, 0))
    t = bpy.context.active_object
    t.data.body = metin
    t.data.size = boy
    t.data.extrude = 0.018
    t.data.align_x, t.data.align_y = 'CENTER', 'CENTER'
    bpy.ops.object.convert(target='MESH')
    t = bpy.context.active_object
    t.location = (0, -y if ters else y, z)
    if ters:
        t.rotation_euler = (math.pi, 0, 0)   # arka yüzde: para dönünce düz okunsun
    bagla(t, KABARIK)
    return t


# Yazı yüzü (+Z): "1" ve "EURO"
yazi("1", 1.05, 0.10, 0.10, False)
yazi("EURO", 0.24, -0.50, 0.10, False)

# Tura yüzü (−Z): beş köşeli yıldız (arka yüzde: y ters, normal −Z)
bm = bmesh.new()
noktalar = []
for i in range(10):
    a = math.pi / 2 + i * math.pi / 5
    r = 0.58 if i % 2 == 0 else 0.25
    noktalar.append(bm.verts.new((r * math.cos(a), r * math.sin(a), 0)))
yuz = bm.faces.new(noktalar)
ext = bmesh.ops.extrude_face_region(bm, geom=[yuz])
for v in [e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)]:
    v.co.z += 0.02
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new("para_yildiz")
bm.to_mesh(me)
bm.free()
yildiz = bpy.data.objects.new("para_yildiz", me)
sc.collection.objects.link(yildiz)
yildiz.location = (0, 0, -0.08)
yildiz.rotation_euler = (math.pi, 0, 0)
bagla(yildiz, KABARIK)

# Para kameraya dönük: yerel +Z (yazı) → dünyada −Y (kamera tarafı)
pivot.rotation_euler = (math.pi / 2, 0, 0)

# ------------------------------------------------------------------ ışık ve kamera
dunya = sc.world or bpy.data.worlds.new("dunya")
sc.world = dunya
dunya.use_nodes = True
bg = dunya.node_tree.nodes.get("Background")
bg.inputs[0].default_value = (0.55, 0.55, 0.6, 1.0)
bg.inputs[1].default_value = 0.8

anahtar = bpy.data.lights.new("anahtar", "AREA")
anahtar.energy, anahtar.size = 900, 4.0
ao = bpy.data.objects.new("anahtar", anahtar)
sc.collection.objects.link(ao)
ao.location = (-3.0, -5.0, 4.0)
ao.rotation_euler = (math.radians(55), 0, math.radians(-30))

dolgu = bpy.data.lights.new("dolgu", "AREA")
dolgu.energy, dolgu.size = 300, 5.0
do = bpy.data.objects.new("dolgu", dolgu)
sc.collection.objects.link(do)
do.location = (4.0, -4.0, -1.0)
do.rotation_euler = (math.radians(95), 0, math.radians(45))

kam = bpy.data.cameras.new("kamera")
kam.type = 'ORTHO'
kam.ortho_scale = 2.35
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
try:
    sc.view_settings.view_transform = 'Standard'
except Exception:
    pass

# ------------------------------------------------------------------ kareler
for i in range(KARE):
    pivot.rotation_euler = (math.pi / 2 + i * 2 * math.pi / KARE, 0, 0)
    r.filepath = os.path.join(CIKTI, "para_%02d.png" % i)
    bpy.ops.render.render(write_still=True)
    print("para kare %d/%d" % (i + 1, KARE))

print("YAZI TURA PARASI BITTI %.0f sn -> %s" % (time.time() - _T0, CIKTI))
