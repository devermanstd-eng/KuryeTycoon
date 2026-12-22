# -*- coding: utf-8 -*-
"""Kurye Tycoon - HUD 3D simgeleri (u121): duz parlak altin paralar (kasa, sirket; halka/cizgi yok) ve duz zarf (mesaj).
Unity: Kurye Tycoon > Blender > HUD simgelerini uret (u121). Blender arka planda (-b) calisir; Text Editor'den de olur.
Sahne, isik, kamera ve malzemeler hud_icons.py / hud_u113.py ile ayni. Cikti:
  Resources/UI/Ikonlar/Hud3D/ic_<ad>.png (256 px; var olan dosyanin ustune yazar, .meta / GUID degismez)
  ~/FoxCourier/hud_icons_final/u121/<ad>_<res>.png (buyuk kopya)
"""
import bpy, bmesh, math, os, time, traceback, json
from mathutils import Vector, Matrix

OUT_DIR = os.path.join(os.path.expanduser("~"), "FoxCourier", "hud_icons_final", "u121")
CFG = dict(res=768, samples=96, only=None, small=256, lens=85.0, cam_dir=(0.44, -1.0, 0.40), margin=1.10,
           exposure=0.0, world=0.30, key=1.0)
_T0 = time.time()
_LOG = []


def log(*a):
    msg = " ".join(str(x) for x in a)
    print(msg)
    _LOG.append("%7.1fs  %s" % (time.time() - _T0, msg))
    try:
        with open(os.path.join(OUT_DIR, "log.txt"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(_LOG))
    except Exception:
        pass


# ------------------------------------------------------------------ colours
def hx(h):
    h = h.lstrip('#')
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)


PAL = {
    'gold': '#FFC31F', 'gold_d': '#F29A05', 'gold_l': '#FFE06A',
    'green': '#3CCB5A', 'green_d': '#1F9E45', 'green_l': '#8BE38D',
    'blue': '#2F8CEB', 'blue_d': '#1B5FBF', 'blue_l': '#7CC4FF', 'sky': '#9ADCFF',
    'orange': '#F07A1A', 'orange_l': '#FFA94D', 'red': '#F2493F', 'red_d': '#C92F2A',
    'pink': '#FF7FB0', 'purple': '#8B5CF6', 'purple_d': '#6A3FD6', 'teal': '#1FC8B7', 'teal_d': '#129C92',
    'white': '#F7F9FF', 'cream': '#FFE8BD', 'cream_d': '#F5C877', 'paper': '#FBFAF5',
    'char': '#2B3040', 'grey': '#8C98B0', 'grey_l': '#C4CEE0', 'steel': '#8FA0C2',
    'wood': '#E08A3C', 'navy': '#1E2A55', 'yellow': '#FFD622', 'envelope': '#FFD27A', 'envelope_d': '#FFB245',
    'lit': '#FFE78A', 'skin': '#FFCFA3', 'bun': '#F2A54A', 'bun_d': '#D9822B', 'patty': '#6B3A1F', 'cheese': '#FFC531',
    'kraft': '#E2B77A', 'kraft_d': '#C9965A',
}
_MATS = {}
_MADE = dict(objects=[], meshes=[], materials=[], lights=[], cameras=[])
SC = None
ROOT = None
OBJS = []


def set_in(node, names, val):
    for n in names:
        if n in node.inputs:
            try:
                node.inputs[n].default_value = val
                return True
            except Exception:
                pass
    return False


def M(key, rough=0.30, coat=0.45, emit=0.0):
    k = (key, rough, coat, emit)
    if k in _MATS:
        return _MATS[k]
    col = hx(PAL.get(key, key))
    m = bpy.data.materials.new("HudIcon_%s" % key)
    try:
        m.use_nodes = True
    except Exception:
        pass
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    set_in(b, ("Coat Weight", "Clearcoat"), coat)
    set_in(b, ("Coat Roughness", "Clearcoat Roughness"), 0.08)
    set_in(b, ("Specular IOR Level", "Specular"), 0.5)
    if emit > 0:
        set_in(b, ("Emission Color", "Emission"), (*col, 1))
        set_in(b, ("Emission Strength",), emit)
    m.diffuse_color = (*col, 1)
    _MATS[k] = m
    _MADE['materials'].append(m)
    return m


# ------------------------------------------------------------------ mesh helpers
def finish(bm, name, mat, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.05, seg=4, sub=0, wn=True, angle=35.0):
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    try:
        me.shade_smooth()
    except Exception:
        for p in me.polygons:
            p.use_smooth = True
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    SC.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    if ROOT is not None:
        ob.parent = ROOT
    if bevel > 0:
        m = ob.modifiers.new("Bevel", 'BEVEL')
        m.width = bevel
        m.segments = seg
        m.limit_method = 'ANGLE'
        m.angle_limit = math.radians(angle)
        if wn:
            try:
                w = ob.modifiers.new("WN", 'WEIGHTED_NORMAL')
                w.keep_sharp = False
                w.weight = 60
            except Exception:
                pass
    if sub > 0:
        s = ob.modifiers.new("Sub", 'SUBSURF')
        s.levels = sub
        s.render_levels = sub
    OBJS.append(ob)
    _MADE['objects'].append(ob)
    _MADE['meshes'].append(me)
    return ob


def box(size, mat, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.05, seg=4, name="Box"):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.transform(Matrix.Diagonal((size[0], size[1], size[2], 1.0)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return finish(bm, name, mat, loc, rot, bevel, seg)


def cyl(r, d, mat, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.04, axis='Z', r2=None, segs=56, seg=4, name="Cyl"):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r,
                          radius2=(r if r2 is None else r2), depth=d)
    if axis == 'Y':
        bm.transform(Matrix.Rotation(math.pi / 2, 4, 'X'))
    elif axis == 'X':
        bm.transform(Matrix.Rotation(math.pi / 2, 4, 'Y'))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return finish(bm, name, mat, loc, rot, bevel, seg)


def sph(r, mat, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), name="Sph"):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=r)
    bm.transform(Matrix.Diagonal((scale[0], scale[1], scale[2], 1.0)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return finish(bm, name, mat, loc, rot, 0.0)


def prism(pts, d, mat, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.05, seg=4, name="Prism", angle=35.0):
    """2D outline in the XZ plane (x right, z up), thickness d along Y."""
    bm = bmesh.new()
    h = d / 2.0
    f = [bm.verts.new((x, -h, z)) for x, z in pts]
    b = [bm.verts.new((x, h, z)) for x, z in pts]
    bm.faces.new(f)
    bm.faces.new(b[::-1])
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((f[i], b[i], b[j], f[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return finish(bm, name, mat, loc, rot, bevel, seg, angle=angle)


def ring_prism(outer, inner, d, mat, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.05, seg=4, name="Ring"):
    bm = bmesh.new()
    h = d / 2.0
    n = len(outer)
    fo = [bm.verts.new((x, -h, z)) for x, z in outer]
    fi = [bm.verts.new((x, -h, z)) for x, z in inner]
    bo = [bm.verts.new((x, h, z)) for x, z in outer]
    bi = [bm.verts.new((x, h, z)) for x, z in inner]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((fo[i], fo[j], fi[j], fi[i]))
        bm.faces.new((bo[i], bi[i], bi[j], bo[j]))
        bm.faces.new((fo[i], bo[i], bo[j], fo[j]))
        bm.faces.new((fi[i], fi[j], bi[j], bi[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return finish(bm, name, mat, loc, rot, bevel, seg)


def lathe(profile, mat, loc=(0, 0, 0), rot=(0, 0, 0), sub=1, bevel=0.0, segs=48, name="Lathe"):
    """Surface of revolution around Z. profile = [(r, z), ...] from top to bottom."""
    bm = bmesh.new()
    rings = []
    for r, z in profile:
        if r < 1e-6:
            rings.append([bm.verts.new((0.0, 0.0, z))])
        else:
            rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / segs), r * math.sin(2 * math.pi * i / segs), z))
                          for i in range(segs)])
    for a, b in zip(rings, rings[1:]):
        for i in range(segs):
            j = (i + 1) % segs
            if len(a) == 1 and len(b) == 1:
                continue
            if len(a) == 1:
                bm.faces.new((a[0], b[i], b[j]))
            elif len(b) == 1:
                bm.faces.new((a[i], a[j], b[0]))
            else:
                bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return finish(bm, name, mat, loc, rot, bevel, 4, sub, wn=False)


def torus(R, r, mat, loc=(0, 0, 0), rot=(0, 0, 0), axis='Z', seg=48, rseg=18, rz=None, name="Torus"):
    bm = bmesh.new()
    rz = r if rz is None else rz
    grid = []
    for i in range(seg):
        p = 2 * math.pi * i / seg
        row = []
        for j in range(rseg):
            t = 2 * math.pi * j / rseg
            rr = R + r * math.cos(t)
            row.append(bm.verts.new((rr * math.cos(p), rr * math.sin(p), rz * math.sin(t))))
        grid.append(row)
    for i in range(seg):
        i2 = (i + 1) % seg
        for j in range(rseg):
            j2 = (j + 1) % rseg
            bm.faces.new((grid[i][j], grid[i2][j], grid[i2][j2], grid[i][j2]))
    if axis == 'Y':
        bm.transform(Matrix.Rotation(math.pi / 2, 4, 'X'))
    elif axis == 'X':
        bm.transform(Matrix.Rotation(math.pi / 2, 4, 'Y'))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return finish(bm, name, mat, loc, rot, 0.0)


def star_pts(R, r, n=5, a0=math.pi / 2):
    pts = []
    for i in range(n * 2):
        a = a0 + math.pi * i / n
        rad = R if i % 2 == 0 else r
        pts.append((rad * math.cos(a), rad * math.sin(a)))
    return pts


def wedge_pts(a0, a1, R, step=4.0):
    pts = [(0.0, 0.0)]
    n = max(2, int(abs(a1 - a0) / step))
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        pts.append((R * math.cos(a), R * math.sin(a)))
    return pts


def arrow_path(points, w, head_len, head_w):
    """Thick poly-line with mitred joins and an arrow head at the end; returns a closed outline."""
    P = [Vector(p) for p in points]
    tip = P[-1]
    dlast = (P[-1] - P[-2]).normalized()
    P[-1] = tip - dlast * head_len
    left, right = [], []
    for i, p in enumerate(P):
        if i == 0:
            d = (P[1] - P[0]).normalized()
            nrm = Vector((-d.y, d.x))
            off = nrm * (w / 2)
        elif i == len(P) - 1:
            d = (P[i] - P[i - 1]).normalized()
            nrm = Vector((-d.y, d.x))
            off = nrm * (w / 2)
        else:
            d1 = (P[i] - P[i - 1]).normalized()
            d2 = (P[i + 1] - P[i]).normalized()
            n1 = Vector((-d1.y, d1.x))
            n2 = Vector((-d2.y, d2.x))
            mt = (n1 + n2).normalized()
            off = mt * (w / 2) / max(0.35, mt.dot(n1))
        left.append(p + off)
        right.append(p - off)
    nl = Vector((-dlast.y, dlast.x))
    out = left + [P[-1] + nl * head_w / 2, tip, P[-1] - nl * head_w / 2] + right[::-1]
    return [(v.x, v.y) for v in out]


def paw(c, s, mat, plane='XZ', thick=0.03):
    items = [((0.0, -0.05), (0.118, 0.092)), ((-0.128, 0.072), (0.052, 0.052)), ((-0.047, 0.140), (0.055, 0.055)),
             ((0.047, 0.140), (0.055, 0.055)), ((0.128, 0.072), (0.052, 0.052))]
    for (u, v), (ru, rv) in items:
        if plane == 'XZ':
            sph(1.0, mat, loc=(c[0] + u * s, c[1], c[2] + v * s), scale=(ru * s, thick, rv * s), name="Paw")
        elif plane == 'XY':
            sph(1.0, mat, loc=(c[0] + u * s, c[1] + v * s, c[2]), scale=(ru * s, rv * s, thick), name="Paw")


# ------------------------------------------------------------------ icons  (x right, z up, front = -Y)
def ic_kasa():
    g, gd, gl = M('gold', 0.22, 0.7), M('gold_d', 0.25, 0.6), M('gold_l', 0.22, 0.7)
    z = -0.78
    offs = [(0.0, 0.0), (0.05, -0.03), (-0.04, 0.02), (0.03, 0.04)]
    for i, (dx, dy) in enumerate(offs):
        cyl(0.62, 0.2, g if i % 2 == 0 else gl, (-0.32 + dx, 0.18 + dy, z + 0.225 * i), bevel=0.055)
    tz = z + 0.225 * 3 + 0.1
    cyl(0.44, 0.04, gd, (-0.29, 0.22, tz), bevel=0.015)
    paw((-0.29, 0.22, tz + 0.02), 2.0, gl, 'XY', 0.03)
    for i in range(2):
        cyl(0.5, 0.2, g if i == 0 else gl, (0.52 + 0.03 * i, -0.42, z + 0.225 * i), bevel=0.055)
    cyl(0.34, 0.04, gd, (0.55, -0.42, z + 0.225 + 0.1), bevel=0.015)
    # standing coin
    cyl(0.46, 0.18, g, (0.68, 0.42, -0.22), rot=(0, 0, 0.5), axis='Y', bevel=0.05)
    return (0, 0, 0)


def ic_kar():
    bars = [(-0.62, 0.55, 'blue_l'), (0.0, 0.9, 'blue'), (0.62, 1.3, 'blue_d')]
    for x, h, c in bars:
        box((0.44, 0.44, h), M(c), (x, 0.12, -0.95 + h / 2), bevel=0.07)
    pts = arrow_path([(-1.0, -0.05), (-0.38, 0.5), (0.02, 0.2), (0.8, 1.0)], 0.2, 0.42, 0.6)
    prism(pts, 0.24, M('green', 0.25, 0.6), loc=(0.0, -0.32, 0.0), bevel=0.05)
    return (0, 0, 0)


def ic_yildiz(col='gold'):
    prism(star_pts(1.0, 0.50), 0.46, M(col, 0.22, 0.7), bevel=0.14, seg=6, angle=30.0)
    return (-0.12, 0.0, 0.06)


def ic_yildiz_bos():
    return ic_yildiz('grey_l')


def ic_kurye():
    bl, ch, gr = M('blue'), M('char', 0.45, 0.2), M('grey_l', 0.25, 0.6)
    for x in (-0.66, 0.70):
        torus(0.25, 0.13, ch, (x, 0, -0.62), axis='Y')
        cyl(0.15, 0.2, gr, (x, 0, -0.62), axis='Y', bevel=0.03)
    box((0.72, 0.36, 0.14), bl, (0.08, 0, -0.52), bevel=0.05)                       # floor
    box((0.98, 0.46, 0.48), bl, (-0.52, 0, -0.30), bevel=0.15, seg=5)              # rear body
    box((0.42, 0.40, 0.13), ch, (-0.20, 0, -0.01), bevel=0.055)                    # seat
    box((0.20, 0.46, 0.95), bl, (0.56, 0, -0.10), rot=(0, -0.26, 0), bevel=0.09, seg=5)   # front shield
    box((0.34, 0.30, 0.16), bl, (0.72, 0, -0.38), bevel=0.07)                      # front fender
    cyl(0.05, 0.46, gr, (0.44, 0, 0.50), rot=(0, -0.26, 0), bevel=0.01)            # column
    cyl(0.055, 0.70, ch, (0.39, 0, 0.72), axis='Y', bevel=0.02)                    # handlebar
    sph(0.12, M('yellow', 0.2, 0.8, 0.6), (0.69, 0, 0.26), scale=(0.7, 1, 1))      # headlight
    box((0.56, 0.54, 0.52), M('orange'), (-0.70, 0, 0.19), bevel=0.08)             # delivery box
    box((0.60, 0.58, 0.10), M('orange_l'), (-0.70, 0, 0.47), bevel=0.04)           # lid
    paw((-0.70, -0.272, 0.17), 1.15, M('white'), 'XZ', 0.02)
    return (0, 0, 0.22)


def ic_pazar():
    d = 0.36
    prism(wedge_pts(95, 325, 0.98), d, M('blue'), bevel=0.06)
    a = math.radians(10.0)
    prism(wedge_pts(-35, 55, 0.98), d, M('orange'), loc=(0.14 * math.cos(a), 0, 0.14 * math.sin(a)), bevel=0.06)
    a = math.radians(75.0)
    prism(wedge_pts(55, 95, 0.98), d, M('green'), loc=(0.07 * math.cos(a), 0, 0.07 * math.sin(a)), bevel=0.06)
    return (-0.30, 0, 0.0)


def ic_siparis():
    box((1.22, 0.14, 1.62), M('wood'), (0, 0.02, -0.05), bevel=0.06)
    box((1.02, 0.06, 1.34), M('paper', 0.5, 0.1), (0, -0.07, -0.12), bevel=0.02)
    box((0.58, 0.18, 0.22), M('steel', 0.2, 0.8), (0, -0.06, 0.70), bevel=0.05)
    cyl(0.13, 0.18, M('steel', 0.2, 0.8), (0, -0.06, 0.84), axis='Y', bevel=0.03)
    for i, z in enumerate((0.28, -0.10, -0.48)):
        box((0.20, 0.06, 0.20), M('green' if i < 2 else 'grey_l'), (-0.31, -0.11, z), bevel=0.03)
        box((0.50, 0.05, 0.10), M('blue_l' if i < 2 else 'grey_l'), (0.14, -0.11, z), bevel=0.03)
    return (-0.14, 0.06, -0.10)


def ic_hedef():
    rd, wh = M('red'), M('white')
    cyl(0.98, 0.24, rd, (0, 0.00, 0), axis='Y', bevel=0.06)
    cyl(0.72, 0.24, wh, (0, -0.05, 0), axis='Y', bevel=0.04)
    cyl(0.47, 0.24, rd, (0, -0.10, 0), axis='Y', bevel=0.04)
    cyl(0.21, 0.24, M('gold'), (0, -0.15, 0), axis='Y', bevel=0.04)
    v = Vector((-0.62, -0.52, 0.58)).normalized()
    e = Vector((0, 0, 1)).rotation_difference(v).to_euler()
    rot = (e.x, e.y, e.z)
    c0 = Vector((0, -0.2, 0))
    L = 1.05
    p = c0 + v * (L / 2)
    cyl(0.055, L, M('gold_d'), (p.x, p.y, p.z), rot=rot, bevel=0.01)
    p = c0 + v * (L - 0.16)
    box((0.34, 0.035, 0.30), M('blue'), (p.x, p.y, p.z), rot=rot, bevel=0.012)
    box((0.035, 0.34, 0.30), M('blue'), (p.x, p.y, p.z), rot=rot, bevel=0.012)
    p = c0 + v * L
    sph(0.075, M('blue_d'), (p.x, p.y, p.z))
    return (-0.10, 0, -0.18)


def _figure(x, y, s, col):
    prof = [(0.0, 0.50), (0.22, 0.48), (0.38, 0.36), (0.47, 0.10), (0.50, -0.30), (0.46, -0.52), (0.30, -0.60), (0.0, -0.60)]
    z0 = -0.95 + 0.60 * s
    lathe([(r * s, z * s) for r, z in prof], M(col), (x, y, z0), sub=2)
    sph(0.34 * s, M(col), (x, y, z0 + 0.86 * s))


def ic_ekip():
    _figure(-0.60, 0.30, 0.82, 'orange')
    _figure(0.60, 0.30, 0.82, 'green')
    _figure(0.0, -0.28, 1.0, 'blue')
    return (0, 0, 0)


def ic_isletme():
    box((1.66, 0.96, 0.12), M('grey_l'), (0, 0, -1.0), bevel=0.04)
    box((1.50, 0.80, 1.30), M('cream'), (0, 0, -0.30), bevel=0.06)
    box((1.62, 0.88, 0.42), M('blue'), (0, 0, 0.56), bevel=0.09)
    paw((0, -0.445, 0.55), 1.25, M('white'), 'XZ', 0.02)
    for i in range(5):
        box((0.33, 0.62, 0.10), M('red' if i % 2 == 0 else 'white'), (-0.66 + 0.33 * i, -0.62, 0.22), rot=(0.42, 0, 0), bevel=0.035)
        cyl(0.165, 0.10, M('red' if i % 2 == 0 else 'white'), (-0.66 + 0.33 * i, -0.90, 0.07), axis='Y', bevel=0.03)
    box((0.42, 0.08, 0.78), M('blue_d'), (0.40, -0.40, -0.55), bevel=0.035)
    sph(0.04, M('gold'), (0.27, -0.46, -0.55))
    box((0.66, 0.08, 0.50), M('sky', 0.12, 0.9), (-0.34, -0.40, -0.42), bevel=0.035)
    return (0, 0, 0.12)


def ic_sirket():
    pu, pd = M('purple'), M('purple_d')
    box((1.44, 1.44, 0.12), M('grey_l'), (0, 0, -1.02), bevel=0.04)
    box((1.04, 1.04, 1.92), pu, (0, 0, 0.0), bevel=0.08)
    box((1.16, 1.16, 0.14), pd, (0, 0, 1.0), bevel=0.05)
    lit, sk = M('lit', 0.2, 0.8, 0.35), M('sky', 0.15, 0.9)
    k = 0
    for zi, z in enumerate((0.66, 0.30, -0.06)):
        for xi, x in enumerate((-0.30, 0.0, 0.30)):
            k += 1
            box((0.21, 0.07, 0.24), lit if (k % 3) else sk, (x, -0.52, z), bevel=0.025)
            box((0.07, 0.21, 0.24), sk if (k % 3) else lit, (0.52, x, z), bevel=0.025)
    box((0.34, 0.07, 0.46), M('blue_d'), (0.0, -0.52, -0.72), bevel=0.03)
    cyl(0.03, 0.46, M('grey_l'), (0.0, 0.0, 1.28), bevel=0.0)
    box((0.30, 0.035, 0.20), M('orange'), (0.17, 0.0, 1.40), bevel=0.012)
    return (0, 0, 0.14)


def ic_ayarlar():
    n = 8
    outer, inner = [], []
    Rr, Rt, ri = 0.74, 1.0, 0.36
    for k in range(n):
        base = 360.0 / n * k
        for da, rad in ((0, Rr), (5, Rr), (10, Rr), (14.5, Rt), (22.5, Rt), (30.5, Rt), (35, Rr), (40, Rr)):
            a = math.radians(base + da)
            outer.append((rad * math.cos(a), rad * math.sin(a)))
            inner.append((ri * math.cos(a), ri * math.sin(a)))
    ring_prism(outer, inner, 0.42, M('steel', 0.2, 0.8), bevel=0.07, seg=5)
    torus(0.50, 0.07, M('blue', 0.2, 0.8), (0, -0.21, 0), axis='Y')
    return (-0.22, 0, 0.1)


def ic_mesaj():
    box((1.62, 0.24, 1.06), M('envelope'), (0, 0, 0), bevel=0.08)
    prism([(-0.80, 0.52), (0.80, 0.52), (0.0, -0.14)], 0.08, M('envelope_d'), loc=(0, -0.13, 0), bevel=0.035)
    cyl(0.22, 0.08, M('red'), (0, -0.19, -0.06), axis='Y', bevel=0.03)
    paw((0, -0.235, -0.065), 0.95, M('white'), 'XZ', 0.015)
    return (-0.16, 0.14, -0.06)


def ic_dikkat():
    prof = [(0.0, 0.74), (0.14, 0.73), (0.30, 0.62), (0.40, 0.36), (0.46, 0.0), (0.56, -0.32), (0.80, -0.50),
            (0.86, -0.58), (0.84, -0.66), (0.60, -0.68), (0.0, -0.68)]
    lathe(prof, M('gold', 0.2, 0.8), sub=2)
    sph(0.15, M('gold_d'), (0, 0, 0.82))
    sph(0.20, M('red'), (0, 0, -0.74))
    sph(0.30, M('red'), (0.62, -0.30, 0.52))            # notification dot
    return (0, 0.30, 0)


def ic_takvim():
    box((1.46, 0.30, 1.46), M('paper', 0.45, 0.2), (0, 0, -0.12), bevel=0.08)
    box((1.48, 0.32, 0.46), M('red'), (0, 0, 0.42), bevel=0.08)
    for x in (-0.40, 0.40):
        cyl(0.07, 0.34, M('steel', 0.2, 0.8), (x, -0.17, 0.60), bevel=0.03)
    for zi, z in enumerate((-0.02, -0.30, -0.58)):
        for xi, x in enumerate((-0.42, -0.14, 0.14, 0.42)):
            hot = (zi == 1 and xi == 2)
            box((0.20, 0.05, 0.20), M('orange' if hot else 'grey_l'), (x, -0.16, z), bevel=0.03)
    return (-0.14, 0, 0.10)


def ic_hava():
    sun = M('yellow', 0.2, 0.8, 0.25)
    c = Vector((0.36, 0.25, 0.34))
    sph(0.50, sun, (c.x, c.y, c.z))
    for k in range(8):
        a = 2 * math.pi * k / 8 + 0.2
        box((0.13, 0.12, 0.24), M('gold'), (c.x + 0.78 * math.sin(a), c.y, c.z + 0.78 * math.cos(a)), rot=(0, a, 0), bevel=0.05)
    cl = M('white', 0.35, 0.3)
    sph(0.42, cl, (-0.52, -0.28, -0.32), scale=(1, 0.85, 1))
    sph(0.52, cl, (-0.10, -0.28, -0.10), scale=(1, 0.85, 1))
    sph(0.38, cl, (0.40, -0.28, -0.34), scale=(1, 0.85, 1))
    sph(1.0, cl, (-0.06, -0.28, -0.50), scale=(0.84, 0.36, 0.26))
    return (0, 0, 0)


def ic_boost():
    pts = [(-0.10, 1.0), (0.52, 1.0), (0.16, 0.22), (0.62, 0.22), (-0.30, -1.0), (-0.04, -0.10), (-0.56, -0.10)]
    prism(pts, 0.42, M('yellow', 0.2, 0.8), bevel=0.09, seg=5)
    return (-0.10, 0.10, -0.12)


def ic_fatura():
    pts = [(-0.62, 0.92), (0.62, 0.92), (0.62, -0.78), (0.41, -0.95), (0.21, -0.78), (0.0, -0.95), (-0.21, -0.78),
           (-0.41, -0.95), (-0.62, -0.78)]
    prism(pts, 0.12, M('paper', 0.45, 0.2), bevel=0.03)
    box((0.50, 0.05, 0.14), M('blue'), (-0.22, -0.07, 0.62), bevel=0.03)
    for z, w in ((0.34, 0.86), (0.12, 0.86), (-0.10, 0.60)):
        box((w, 0.05, 0.09), M('grey_l'), (-0.47 + w / 2, -0.07, z), bevel=0.03)
    cyl(0.34, 0.12, M('red'), (0.34, -0.12, -0.48), axis='Y', bevel=0.04)
    box((0.10, 0.05, 0.26), M('white'), (0.34, -0.185, -0.42), bevel=0.02)
    sph(0.06, M('white'), (0.34, -0.185, -0.64), scale=(1, 0.5, 1))
    return (-0.14, 0.10, 0.08)


def ic_dizi():
    box((1.72, 0.80, 1.22), M('teal'), (0, 0, -0.05), bevel=0.17, seg=6)
    box((1.10, 0.10, 0.86), M('navy'), (-0.22, -0.38, -0.05), bevel=0.04)
    box((0.96, 0.10, 0.72), M('sky', 0.12, 0.9, 0.45), (-0.22, -0.40, -0.05), bevel=0.04)
    prism(star_pts(0.25, 0.12), 0.06, M('yellow', 0.2, 0.8, 0.3), loc=(-0.22, -0.46, -0.05), bevel=0.02)
    for z in (0.22, -0.06):
        cyl(0.10, 0.10, M('cream'), (0.58, -0.40, z), axis='Y', bevel=0.03)
    for z in (-0.32, -0.42):
        box((0.22, 0.05, 0.045), M('teal_d'), (0.58, -0.40, z), bevel=0.015)
    for sx in (-1, 1):
        th = 0.50 * sx
        d = Vector((math.sin(th), 0, math.cos(th)))
        b = Vector((0.0, 0.0, 0.52))
        p = b + d * 0.36
        cyl(0.028, 0.72, M('grey_l'), (p.x, p.y, p.z), rot=(0, th, 0), bevel=0.0)
        p = b + d * 0.74
        sph(0.075, M('red'), (p.x, p.y, p.z))
        cyl(0.11, 0.2, M('char', 0.45, 0.2), (0.55 * sx, 0, -0.74), r2=0.07, bevel=0.02)
    return (0, 0, 0.10)


def ic_pati():
    cyl(0.96, 0.32, M('blue'), axis='Y', bevel=0.11, seg=6)
    cyl(0.80, 0.32, M('blue_d'), (0, -0.02, 0), axis='Y', bevel=0.05)
    paw((0, -0.20, -0.06), 4.3, M('white'), 'XZ', 0.05)
    return (-0.14, 0, 0.0)


def ic_kilit():
    torus(0.36, 0.12, M('steel', 0.2, 0.8), (0, 0, 0.30), axis='Y')
    box((1.16, 0.46, 0.96), M('gold', 0.22, 0.7), (0, 0, -0.38), bevel=0.14, seg=6)
    cyl(0.13, 0.10, M('char'), (0, -0.22, -0.30), axis='Y', bevel=0.03)
    box((0.11, 0.10, 0.26), M('char'), (0, -0.22, -0.46), bevel=0.03)
    return (-0.10, 0, 0.12)



# ================================================================== u108 ek yardimcilar (hud_icons_alt4'ten, ayni malzeme M())
from math import sin, cos, pi


def rb(size, mat, loc=(0, 0, 0), rot=(0, 0, 0), r=None, sub=1, seg=5, name="RB"):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.transform(Matrix.Diagonal((size[0], size[1], size[2], 1.0)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    rr = min(size) * 0.24 if r is None else min(r, min(size) * 0.49)
    return finish(bm, name, mat, loc, rot, rr, seg if sub else 3, sub, wn=(sub == 0))


def dome(R, mat, loc=(0, 0, 0), zs=1.0, deg=96.0, rot=(0, 0, 0)):
    prof = []
    n = 10
    for i in range(n + 1):
        a = math.radians(deg * i / n)
        prof.append((R * math.sin(a), R * math.cos(a) * zs))
    prof.append((0.0, R * math.cos(math.radians(deg)) * zs))
    return lathe(prof, mat, loc, rot, sub=2)


def capsule(p0, p1, rad, mat):
    a, b = Vector(p0), Vector(p1)
    d = b - a
    if d.length < 1e-5:
        return sph(rad, mat, tuple(a))
    rot = d.to_track_quat('Z', 'Y').to_euler()
    return cyl(rad, d.length + 2 * rad, mat, tuple((a + b) / 2), rot=tuple(rot), bevel=rad * 0.96, seg=6, segs=28)


def on(c, R, th, ph, u=0.0, v=0.0, lift=0.0, zs=1.0):
    N = (sin(th) * cos(ph), -cos(th) * cos(ph), sin(ph))
    X = (cos(th), sin(th), 0.0)
    Y = (-sin(th) * sin(ph), cos(th) * sin(ph), cos(ph))
    RR = R + lift
    p = (c[0] + RR * N[0] + u * X[0] + v * Y[0], c[1] + RR * N[1] + u * X[1] + v * Y[1],
         c[2] + RR * N[2] * zs + u * X[2] + v * Y[2])
    return p, (pi / 2 - ph, 0.0, th)


def chain(pts, rad, mat):
    for a, b in zip(pts, pts[1:]):
        capsule(a, b, rad, mat)


PAW = [((0.0, -0.05), (0.118, 0.092)), ((-0.128, 0.072), (0.052, 0.052)), ((-0.047, 0.140), (0.055, 0.055)),
       ((0.047, 0.140), (0.055, 0.055)), ((0.128, 0.072), (0.052, 0.052))]


def paw_on(c, R, th, ph, size, mat, thick=0.02, zs=1.0):
    for (u, v), (ru, rv) in PAW:
        p, rot = on(c, R, th, ph, u * size, v * size, 0.0, zs)
        sph(1.0, mat, p, scale=(ru * size, rv * size, thick), rot=rot)


SKIN = lambda: M('skin', 0.45, 0.15)


def face(c, Rh):
    for sg in (-1, 1):
        p, rot = on(c, Rh * 0.985, sg * 0.36, -0.14)
        sph(1.0, M('char', 0.10, 1.0), p, scale=(0.15 * Rh, 0.20 * Rh, 0.06 * Rh), rot=rot)
        p2, _ = on(c, Rh * 1.03, sg * 0.36, -0.14, u=0.045 * Rh, v=0.07 * Rh)
        sph(0.05 * Rh, M('white', 0.08, 1.0), p2)
        p, rot = on(c, Rh * 0.992, sg * 0.72, -0.42)
        sph(1.0, M('pink', 0.5, 0.1), p, scale=(0.17 * Rh, 0.11 * Rh, 0.03 * Rh), rot=rot)
    chain([on(c, Rh, t, -0.52 + 3.2 * t * t)[0] for t in (-0.17, -0.085, 0.0, 0.085, 0.17)], 0.028 * Rh, M('char', 0.3, 0.5))


def cap(c, Rh, col='blue', cold='blue_d', pawcap=True):
    hz = c[2] + 0.28 * Rh
    hc, R, zs = (c[0], c[1], hz), 1.10 * Rh, 0.88
    dome(R, M(col), hc, zs=zs, deg=92)
    rimz = hz + R * cos(math.radians(92)) * zs
    torus(R, 0.08 * Rh, M(cold), (c[0], c[1], rimz), rz=0.11 * Rh)
    rb((1.40 * Rh, 0.80 * Rh, 0.15 * Rh), M(cold), (c[0], c[1] - 1.24 * Rh, rimz + 0.06 * Rh), rot=(-0.20, 0, 0))
    sph(0.11 * Rh, M(cold), (c[0], c[1], hz + R * zs), scale=(1, 1, 0.7))
    if pawcap:
        paw_on(hc, R, 0.0, 0.50, 1.25 * Rh, M('white'), 0.03 * Rh, zs)
    return hc, R, zs


def kutu(x, y, z, w, d, h, pawsize=None):
    rb((w, d, h), M('orange'), (x, y, z), r=min(w, d, h) * 0.20)
    rb((w + 0.08, d + 0.08, h * 0.26), M('orange_l'), (x, y, z + h / 2 - h * 0.06), r=h * 0.10)
    paw_on((x, y, z - h * 0.10), d / 2, 0.0, 0.0, pawsize or w * 1.1, M('white'), 0.025)


def head(c, Rh, col='blue', cold='blue_d'):
    sph(Rh, SKIN(), c)
    face(c, Rh)
    return cap(c, Rh, col, cold)


# ------------------------------------------------------------------ u108 simgeleri
def ic_isletme_patisiz():
    """hud_icons.py ic_isletme ile birebir ayni; yalniz mavi tabeladaki pati yok."""
    box((1.66, 0.96, 0.12), M('grey_l'), (0, 0, -1.0), bevel=0.04)
    box((1.50, 0.80, 1.30), M('cream'), (0, 0, -0.30), bevel=0.06)
    box((1.62, 0.88, 0.42), M('blue'), (0, 0, 0.56), bevel=0.09)
    for i in range(5):
        box((0.33, 0.62, 0.10), M('red' if i % 2 == 0 else 'white'), (-0.66 + 0.33 * i, -0.62, 0.22), rot=(0.42, 0, 0), bevel=0.035)
        cyl(0.165, 0.10, M('red' if i % 2 == 0 else 'white'), (-0.66 + 0.33 * i, -0.90, 0.07), axis='Y', bevel=0.03)
    box((0.42, 0.08, 0.78), M('blue_d'), (0.40, -0.40, -0.55), bevel=0.035)
    sph(0.04, M('gold'), (0.27, -0.46, -0.55))
    box((0.66, 0.08, 0.50), M('sky', 0.12, 0.9), (-0.34, -0.40, -0.42), bevel=0.035)
    return (0, 0, 0.12)


def ic_ekip_1():
    """Kurye busti: mavi kep, arkasinda turuncu teslimat kutusu."""
    kutu(-0.62, 0.46, -0.30, 1.04, 0.70, 1.28, pawsize=0.9)
    x, y = 0.36, -0.22
    lathe([(0.0, 0.46), (0.24, 0.44), (0.44, 0.30), (0.54, 0.0), (0.54, -0.34), (0.44, -0.50), (0.0, -0.50)], M('blue'), (x, y, -0.48), sub=2)
    torus(0.24, 0.09, M('blue_d'), (x, y, -0.04))
    head((x, y, 0.36), 0.46)
    return (0, 0, 0.10)


def ic_ekip_2():
    """Tilki kulakli kurye kepi (bas + kep + kulaklar)."""
    dome(0.62, M('blue'), (0, 0.04, -1.02), zs=0.62, deg=90)
    torus(0.27, 0.11, M('blue_d'), (0, 0.03, -0.66))
    c, Rh = (0.0, 0.0, -0.06), 0.70
    hc, R, zs = head(c, Rh)
    for sg in (-1, 1):
        cyl(0.27, 0.56, M('orange'), (sg * 0.48, 0.08, hc[2] + 0.70), rot=(0, sg * 0.32, 0), r2=0.06, bevel=0.05)
        cyl(0.15, 0.34, M('cream'), (sg * 0.47, -0.07, hc[2] + 0.66), rot=(0, sg * 0.32, 0), r2=0.03, bevel=0.025)
    return (0, 0, 0.14)


def ic_ekip_3():
    """Sade scooterli kurye."""
    bl, ch, gr = M('blue'), M('char', 0.45, 0.2), M('grey_l', 0.25, 0.6)
    for x in (-0.62, 0.66):
        torus(0.24, 0.13, ch, (x, 0, -0.78), axis='Y')
        cyl(0.14, 0.2, gr, (x, 0, -0.78), axis='Y', bevel=0.03)
    rb((1.30, 0.44, 0.22), M('orange'), (0.0, 0, -0.62), r=0.10)                     # govde tabani
    rb((0.80, 0.50, 0.40), M('orange'), (-0.42, 0, -0.42), r=0.16)                    # arka govde
    rb((0.20, 0.44, 0.84), M('orange'), (0.56, 0, -0.30), rot=(0, -0.26, 0), r=0.09)  # on kalkan
    cyl(0.05, 0.40, gr, (0.48, 0, 0.26), rot=(0, -0.26, 0), bevel=0.01)
    cyl(0.05, 0.56, ch, (0.44, 0, 0.44), axis='Y', bevel=0.02)
    sph(0.11, M('yellow', 0.2, 0.8, 0.6), (0.66, -0.06, -0.06), scale=(0.7, 1, 1))
    # surucu: koltuk + govde + kol + bas
    rb((0.56, 0.42, 0.10), ch, (-0.34, 0, -0.17), r=0.04)
    lathe([(0.0, 0.40), (0.22, 0.38), (0.36, 0.24), (0.40, 0.0), (0.38, -0.26), (0.0, -0.30)], M('blue'), (-0.30, 0, 0.16), sub=2)
    capsule((-0.12, -0.20, 0.40), (0.38, -0.18, 0.44), 0.085, M('blue'))
    sph(0.09, SKIN(), (0.42, -0.18, 0.44))
    head((-0.28, -0.02, 0.88), 0.36)
    return (0, 0, 0.30)


def ic_ekip_4():
    """Kurye kimlik karti: kepli portre, mavi serit, klips."""
    rb((1.34, 0.14, 1.74), M('blue'), (0, 0.10, -0.08), r=0.14)                       # mavi kart
    rb((1.10, 0.06, 1.30), M('white'), (0, 0.02, -0.20), r=0.08)                      # beyaz ic yuz
    rb((0.34, 0.20, 0.10), M('steel', 0.2, 0.8), (0, 0.10, 0.86), r=0.04)
    torus(0.15, 0.04, M('steel', 0.2, 0.8), (0, 0.10, 1.00), axis='Y')
    rb((0.90, 0.06, 0.84), M('sky', 0.2, 0.6), (0, -0.03, 0.06), r=0.08)               # portre zemini
    head((0, -0.10, -0.02), 0.33)
    for z, w in ((-0.58, 0.80), (-0.78, 0.52)):
        rb((w, 0.05, 0.10), M('grey_l'), (0, -0.02, z), r=0.04, sub=0)
    return (0, 0, 0.22)


def ic_siparis_1():
    """Kagit yemek torbasi + fis."""
    rb((1.10, 0.70, 1.50), M('kraft', 0.55, 0.15), (-0.12, 0.10, -0.24), r=0.10)
    rb((1.16, 0.76, 0.22), M('kraft_d', 0.55, 0.15), (-0.12, 0.10, 0.48), r=0.08)            # katlanmis agiz
    cyl(0.30, 0.06, M('red'), (-0.12, -0.27, -0.20), axis='Y', bevel=0.025)                  # etiket
    paw((-0.12, -0.31, -0.22), 1.25, M('white'), 'XZ', 0.015)
    # fis: torbanin onunde egik kagit serit
    a, cx, cz = 0.30, 0.52, -0.34
    rb((0.62, 0.05, 1.02), M('paper', 0.45, 0.2), (cx, -0.42, cz), rot=(0, a, 0), r=0.03, sub=0)

    def yer(u, v):
        return (cx + u * math.cos(a) + v * math.sin(a), -0.455, cz - u * math.sin(a) + v * math.cos(a))
    for k, w in enumerate((0.42, 0.42, 0.28)):
        rb((w, 0.03, 0.07), M('grey_l'), yer(-0.21 + w / 2, 0.30 - 0.18 * k), rot=(0, a, 0), r=0.02, sub=0)
    rb((0.24, 0.03, 0.10), M('green'), yer(0.12, -0.34), rot=(0, a, 0), r=0.03, sub=0)
    return (0, 0, 0.12)


def ic_siparis_2():
    """Teslimat kutusu + konum igne."""
    kutu(-0.20, 0.10, -0.46, 1.30, 1.00, 1.04, pawsize=1.2)
    prof = [(0.0, 0.66), (0.20, 0.64), (0.34, 0.55), (0.42, 0.38), (0.40, 0.18), (0.30, -0.02), (0.15, -0.22), (0.0, -0.36)]
    lathe(prof, M('red'), (0.62, -0.10, 0.50), sub=2)
    cyl(0.15, 0.08, M('white'), (0.62, -0.50, 0.88), axis='Y', bevel=0.03)
    return (0, 0, 0.16)


def ic_siparis_3():
    """Telefon: siparis bildirimi + burger."""
    rb((1.04, 0.16, 1.86), M('navy', 0.3, 0.5), (-0.22, 0.10, 0.0), r=0.14)
    rb((0.88, 0.06, 1.62), M('sky', 0.15, 0.8), (-0.22, 0.00, 0.0), r=0.08)
    rb((0.98, 0.10, 0.40), M('white'), (-0.12, -0.08, 0.46), r=0.08)                     # bildirim balonu
    cyl(0.12, 0.06, M('green'), (-0.44, -0.14, 0.46), axis='Y', bevel=0.02)
    rb((0.46, 0.03, 0.07), M('grey_l'), (0.0, -0.14, 0.52), r=0.02, sub=0)
    rb((0.32, 0.03, 0.07), M('grey_l'), (-0.07, -0.14, 0.38), r=0.02, sub=0)
    # burger (sag alt, onde)
    bx, by, bz = 0.46, -0.46, -0.74
    cyl(0.46, 0.18, M('bun', 0.5, 0.2), (bx, by, bz), bevel=0.08)
    cyl(0.50, 0.06, M('green_l'), (bx, by, bz + 0.13), bevel=0.03)
    cyl(0.47, 0.14, M('patty', 0.55, 0.15), (bx, by, bz + 0.22), bevel=0.06)
    rb((0.80, 0.80, 0.04), M('cheese', 0.35, 0.3), (bx, by, bz + 0.31), rot=(0, 0, 0.78), r=0.015, sub=0)
    dome(0.48, M('bun', 0.45, 0.3), (bx, by, bz + 0.33), zs=0.72, deg=90)
    return (0, 0, 0.16)


def ic_siparis_4():
    """Fis seridi + servis zili."""
    pts = [(-0.52, 0.94), (0.52, 0.94), (0.52, -0.78), (0.35, -0.95), (0.17, -0.78), (0.0, -0.95), (-0.17, -0.78),
           (-0.35, -0.95), (-0.52, -0.78)]
    prism(pts, 0.10, M('cream', 0.45, 0.2), loc=(-0.30, 0.20, 0.0), bevel=0.03)
    rb((1.04, 0.12, 0.30), M('red'), (-0.30, 0.20, 0.82), r=0.05)                         # kirmizi baslik
    for z, w in ((0.40, 0.76), (0.20, 0.76), (0.0, 0.50)):
        rb((w, 0.05, 0.08), M('grey_l'), (-0.68 + w / 2, 0.13, z), r=0.03, sub=0)
    # zil
    cyl(0.66, 0.14, M('char', 0.4, 0.3), (0.40, -0.46, -0.88), bevel=0.05)
    dome(0.56, M('gold', 0.2, 0.75), (0.40, -0.46, -0.81), zs=0.86, deg=90)
    cyl(0.05, 0.14, M('gold_d', 0.25, 0.6), (0.40, -0.46, -0.27), bevel=0.012)
    sph(0.11, M('gold_d', 0.25, 0.6), (0.40, -0.46, -0.16))
    return (0, 0, 0.14)



def rb_eski(size, mat, loc=(0, 0, 0), rot=(0, 0, 0), r=None, sub=1, seg=5, name="RB"):
    """hud_sirket_u107.py'deki rb (Sirket simgesi birebir ayni cizilsin diye)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.transform(Matrix.Diagonal((size[0], size[1], size[2], 1.0)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return finish(bm, name, mat, loc, rot, (min(size) * 0.24 if r is None else r), seg, sub, wn=False)


# ---------------------------------------------------------------- patisiz paralar
def ic_kasa_patisiz():
    """hud_icons.py ic_kasa; ust paralardaki pati yerine kabartma halka."""
    g, gd, gl = M('gold', 0.22, 0.7), M('gold_d', 0.25, 0.6), M('gold_l', 0.22, 0.7)
    z = -0.78
    offs = [(0.0, 0.0), (0.05, -0.03), (-0.04, 0.02), (0.03, 0.04)]
    for i, (dx, dy) in enumerate(offs):
        cyl(0.62, 0.2, g if i % 2 == 0 else gl, (-0.32 + dx, 0.18 + dy, z + 0.225 * i), bevel=0.055)
    tz = z + 0.225 * 3 + 0.1
    cyl(0.44, 0.04, gd, (-0.29, 0.22, tz), bevel=0.015)
    torus(0.30, 0.035, gl, (-0.29, 0.22, tz + 0.025))
    for i in range(2):
        cyl(0.5, 0.2, g if i == 0 else gl, (0.52 + 0.03 * i, -0.42, z + 0.225 * i), bevel=0.055)
    cyl(0.34, 0.04, gd, (0.55, -0.42, z + 0.225 + 0.1), bevel=0.015)
    torus(0.22, 0.03, gl, (0.55, -0.42, z + 0.225 + 0.125))
    cyl(0.46, 0.18, g, (0.68, 0.42, -0.22), rot=(0, 0, 0.5), axis='Y', bevel=0.05)
    return (0, 0, 0)


def ic_mesaj_patisiz():
    """hud_icons.py ic_mesaj; kirmizi muhurde pati yerine kabartma halka."""
    box((1.62, 0.24, 1.06), M('envelope'), (0, 0, 0), bevel=0.08)
    prism([(-0.80, 0.52), (0.80, 0.52), (0.0, -0.14)], 0.08, M('envelope_d'), loc=(0, -0.13, 0), bevel=0.035)
    cyl(0.22, 0.08, M('red'), (0, -0.19, -0.06), axis='Y', bevel=0.03)
    torus(0.13, 0.025, M('red_d'), (0, -0.235, -0.06), axis='Y')
    return (-0.16, 0.14, -0.06)


def coin_duz(x, y, z, r, top):
    g, gl, gd = M('gold', 0.2, 0.75), M('gold_l', 0.2, 0.75), M('gold_d', 0.25, 0.6)
    cyl(r, 0.16, g, (x, y, z), bevel=0.035, segs=64)
    if top:
        cyl(r * 0.74, 0.03, gl, (x, y, z + 0.085), bevel=0.012, segs=64)
        torus(r * 0.50, 0.022, gd, (x, y, z + 0.10))


def ic_sirket_patisiz():
    """hud_sirket_u107.py varyant F ile birebir ayni; yalniz ustteki paranin patisi yerine halka."""
    tx, ty, tw, th = -0.20, 0.24, 0.98, 1.96
    zb = -0.98
    zt = zb + th
    bl, bd = M('blue', 0.28, 0.6), M('blue_d', 0.28, 0.6)
    rb_eski((tw, tw, th), bl, (tx, ty, zb + th / 2), r=0.11)
    rb_eski((tw + 0.10, tw + 0.10, 0.16), bd, (tx, ty, zt + 0.02), r=0.06)
    rb_eski((tw * 0.48, tw * 0.48, 0.20), bl, (tx, ty, zt + 0.17), r=0.07)
    sk, lit = M('sky', 0.12, 0.9), M('lit', 0.2, 0.8, 0.4)
    fy = ty - tw / 2 - 0.02
    sx = tx + tw / 2 + 0.02
    rows = [zt - 0.38 - 0.40 * i for i in range(3)]
    k = 0
    for z in rows:
        for x in (-0.25, 0.0, 0.25):
            k += 1
            rb_eski((0.20, 0.07, 0.25), lit if k in (2, 7) else sk, (tx + x * tw / 0.98, fy, z), r=0.035)
            rb_eski((0.07, 0.20, 0.25), lit if k in (4, 9) else sk, (sx, ty + x * tw / 0.98, z), r=0.035)
    pts = arrow_path([(-1.02, -0.80), (-0.36, -0.32), (0.02, -0.54), (0.86, 0.50)], 0.28, 0.54, 0.80)
    prism(pts, 0.24, M('green', 0.22, 0.7), loc=(0.10, -0.62, 0.0), bevel=0.06, seg=5)
    offs = [(0.0, 0.0), (0.03, -0.02), (-0.025, 0.02), (0.015, 0.025)]
    for i in range(3):
        dx, dy = offs[i]
        coin_duz(0.76 + dx, -0.66 + dy, -0.90 + 0.165 * i, 0.25, i == 2)
    return (0, 0, 0.16)


# ---------------------------------------------------------------- eksi kar
def ic_kar_eksi():
    """ic_kar'in aynasi: azalan cubuklar ve asagi giden kirmizi ok."""
    bars = [(-0.62, 1.3, 'blue_d'), (0.0, 0.9, 'blue'), (0.62, 0.55, 'blue_l')]
    for x, h, c in bars:
        box((0.44, 0.44, h), M(c), (x, 0.12, -0.95 + h / 2), bevel=0.07)
    pts = arrow_path([(-1.0, 1.0), (-0.38, 0.45), (0.02, 0.75), (0.8, -0.05)], 0.2, 0.42, 0.6)
    prism(pts, 0.24, M('red', 0.25, 0.6), loc=(0.0, -0.32, 0.0), bevel=0.05)
    return (0, 0, 0)


# ---------------------------------------------------------------- takvim (numarasiz sayfa)
def ic_takvim_sayfa():
    """ic_takvim gibi ama sayfa bos: gun sayisi arayuzde yaziyla ustune konur."""
    box((1.46, 0.30, 1.46), M('paper', 0.45, 0.2), (0, 0, -0.12), bevel=0.08)
    box((1.48, 0.32, 0.46), M('red'), (0, 0, 0.42), bevel=0.08)
    for x in (-0.40, 0.40):
        cyl(0.07, 0.34, M('steel', 0.2, 0.8), (x, -0.17, 0.60), bevel=0.03)
    return (-0.35, 0, 0.414)  # sayfa kameraya dik bakar: gun sayisi arayuzde duz yaziyla ustune oturur


# ---------------------------------------------------------------- hava turleri
def bulut(x, y, z, s=1.0, mat=None):
    cl = mat or M('white', 0.35, 0.3)
    sph(0.42 * s, cl, (x - 0.42 * s, y, z - 0.22 * s), scale=(1, 0.85, 1))
    sph(0.52 * s, cl, (x, y, z), scale=(1, 0.85, 1))
    sph(0.38 * s, cl, (x + 0.50 * s, y, z - 0.24 * s), scale=(1, 0.85, 1))
    sph(1.0, cl, (x + 0.04 * s, y, z - 0.40 * s), scale=(0.84 * s, 0.36 * s, 0.26 * s))


def gunes(x, y, z, s=1.0, cekirdek='yellow', isin='gold'):
    sph(0.50 * s, M(cekirdek, 0.2, 0.8, 0.25), (x, y, z))
    for k in range(8):
        a = 2 * math.pi * k / 8 + 0.2
        box((0.17 * s, 0.14 * s, 0.32 * s), M(isin), (x + 0.80 * s * math.sin(a), y, z + 0.80 * s * math.cos(a)), rot=(0, a, 0), bevel=0.06 * s)


def damla(x, y, z, s, mat):
    prof = [(0.0, 0.30), (0.05, 0.22), (0.11, 0.08), (0.14, -0.03), (0.12, -0.12), (0.07, -0.17), (0.0, -0.18)]
    lathe([(r * s, zz * s) for r, zz in prof], mat, (x, y, z), sub=2)


def kar_tanesi(x, y, z, s, mat):
    for k in range(3):
        a = math.pi / 3 * k
        dx, dz = math.cos(a) * 0.22 * s, math.sin(a) * 0.22 * s
        capsule((x - dx, y, z - dz), (x + dx, y, z + dz), 0.05 * s, mat)


def termometre(x, y, z, s, renk):
    capsule((x, y, z - 0.30 * s), (x, y, z + 0.55 * s), 0.15 * s, M('white', 0.3, 0.5))
    capsule((x, y - 0.10 * s, z - 0.30 * s), (x, y - 0.10 * s, z + (0.30 if renk == 'red' else -0.02) * s), 0.06 * s, M(renk))
    sph(0.26 * s, M(renk), (x, y, z - 0.50 * s))


def ic_hava_gunesli():
    gunes(0, 0, 0)
    return (0, 0, 0)


def ic_hava_sicak():
    gunes(-0.22, 0.2, 0.18, 1.0, 'orange_l', 'orange')
    termometre(0.78, -0.40, -0.30, 1.0, 'red')
    return (0, 0, 0)


def ic_hava_bulutlu():
    bulut(0.40, 0.30, 0.42, 0.78, M('grey_l', 0.35, 0.3))
    bulut(-0.12, -0.28, -0.10, 1.0)
    return (0, 0, 0)


def ic_hava_yagmurlu():
    bulut(0.0, 0.0, 0.40, 1.0, M('grey_l', 0.35, 0.3))
    for x, z in ((-0.50, -0.62), (0.02, -0.78), (0.52, -0.60)):
        damla(x, -0.20, z, 1.15, M('blue', 0.15, 0.9))
    return (0, 0, 0)


def ic_hava_soguk():
    termometre(-0.42, 0.0, 0.0, 1.15, 'blue')
    kar_tanesi(0.46, -0.20, 0.28, 2.0, M('sky', 0.2, 0.8))
    return (0, 0, 0)


def ic_hava_karli():
    bulut(0.0, 0.0, 0.40, 1.0)
    for x, z in ((-0.56, -0.72), (0.06, -0.96), (0.64, -0.68)):
        kar_tanesi(x, -0.25, z, 1.35, M('sky', 0.2, 0.8))
    return (0, 0, 0)


def ic_hava_firtina():
    bulut(0.0, 0.0, 0.40, 1.0, M('grey', 0.35, 0.3))
    pts = [(-0.10, 1.0), (0.52, 1.0), (0.16, 0.22), (0.62, 0.22), (-0.30, -1.0), (-0.04, -0.10), (-0.56, -0.10)]
    pts = [(x * 0.55 + 0.10, z * 0.55 - 0.62) for x, z in pts]
    prism(pts, 0.22, M('yellow', 0.2, 0.8, 0.3), loc=(0, -0.35, 0), bevel=0.05)
    return (0, 0, 0)



# ---------------------------------------------------------------- u112 bildirim simgeleri
def rozet(renk, renk_d):
    """Yuvarlak, kalin, one bakan rozet (disk + koyu arka halka)."""
    cyl(0.96, 0.34, M(renk_d), (0, 0.06, 0), axis='Y', bevel=0.12, seg=6)
    cyl(0.84, 0.34, M(renk), (0, -0.02, 0), axis='Y', bevel=0.10, seg=6)


def ic_bil_uyari():
    """Sari ucgen uyari levhasi + '!'."""
    R = 1.0
    pts = [(R * math.cos(math.radians(90 + 120 * k)), R * math.sin(math.radians(90 + 120 * k)) - 0.12) for k in range(3)]
    prism(pts, 0.36, M('yellow', 0.25, 0.7), bevel=0.16, seg=6, angle=30.0)
    ch = M('char', 0.3, 0.5)
    capsule((0, -0.22, 0.22), (0, -0.22, -0.22), 0.085, ch)
    sph(0.10, ch, (0, -0.22, -0.48))
    return (0, 0, 0)


def ic_bil_iptal():
    """Kirmizi rozet + beyaz X."""
    rozet('red', 'red_d')
    w = M('white', 0.25, 0.6)
    for a in (0.785, -0.785):
        rb((0.24, 0.12, 1.02), w, (0, -0.22, 0), rot=(0, a, 0), r=0.10)
    return (0, 0, 0)


def ic_bil_onay():
    """Yesil rozet + beyaz tik."""
    rozet('green', 'green_d')
    w = M('white', 0.25, 0.6)
    capsule((-0.40, -0.22, 0.02), (-0.10, -0.22, -0.30), 0.11, w)
    capsule((-0.10, -0.22, -0.30), (0.44, -0.22, 0.36), 0.11, w)
    return (0, 0, 0)


def ic_bil_kupa():
    """Altin kupa: kase, kulplar, sap, kaide, onde yildiz."""
    g, gd = M('gold', 0.2, 0.75), M('gold_d', 0.25, 0.6)
    prof = [(0.0, 0.62), (0.62, 0.62), (0.60, 0.40), (0.54, 0.16), (0.40, -0.06), (0.20, -0.18), (0.0, -0.20)]
    lathe(prof, g, (0, 0, 0.30), sub=2)
    cyl(0.62, 0.06, gd, (0, 0, 0.92), bevel=0.02)
    for sx in (-1, 1):
        torus(0.24, 0.06, g, (sx * 0.62, 0, 0.62), axis='Y')
    cyl(0.10, 0.36, gd, (0, 0, -0.06), bevel=0.03)
    rb((0.80, 0.56, 0.18), gd, (0, 0, -0.32), r=0.06)
    rb((1.00, 0.70, 0.24), M('red'), (0, 0, -0.52), r=0.08)
    prism(star_pts(0.22, 0.10), 0.06, M('gold_l', 0.2, 0.8), loc=(0, -0.56, 0.62), bevel=0.02)
    return (0, 0, 0.10)


def ic_bil_ipucu():
    """Ampul: parlak sari cam + gri vida."""
    sph(0.66, M('yellow', 0.15, 0.9, 0.35), (0, 0, 0.30), scale=(1, 1, 1.02))
    cyl(0.30, 0.34, M('yellow', 0.15, 0.9, 0.35), (0, 0, -0.30), r2=0.36, bevel=0.05)
    for k in range(3):
        cyl(0.32, 0.10, M('steel', 0.2, 0.8), (0, 0, -0.52 - 0.12 * k), bevel=0.04)
    sph(0.14, M('char', 0.3, 0.5), (0, 0, -0.90), scale=(1, 1, 0.6))
    sph(0.16, M('white', 0.1, 1.0), (-0.24, -0.50, 0.52), scale=(1, 0.5, 1.4))
    return (0, 0, 0)



def pencereler(cx, fy, z0, nx, nz, dx, dz, w=0.18, h=0.22):
    sk, lit = M('sky', 0.12, 0.9), M('lit', 0.2, 0.8, 0.4)
    k = 0
    for iz in range(nz):
        for ix in range(nx):
            k += 1
            rb((w, 0.07, h), lit if k % 4 == 2 else sk, (cx + (ix - (nx - 1) / 2) * dx, fy, z0 + iz * dz), r=0.035)


def ic_bina_apartman():
    """Kule blok: krem govde, mavi cati, pencere sirasi, yesil kapi saçagi."""
    rb((1.10, 0.90, 1.90), M('cream'), (0, 0, -0.04), r=0.10)
    rb((1.20, 1.00, 0.16), M('blue'), (0, 0, 0.96), r=0.06)
    rb((0.40, 0.40, 0.20), M('blue_d'), (0.22, 0.10, 1.12), r=0.06)
    pencereler(0, -0.47, -0.30, 3, 4, 0.30, 0.36)
    rb((0.32, 0.08, 0.40), M('blue_d'), (0, -0.47, -0.78), r=0.04)
    rb((0.50, 0.30, 0.06), M('green'), (0, -0.56, -0.52), r=0.025)
    for x in (0.57,):
        pencereler(x, 0, -0.30, 1, 4, 0.0, 0.36, w=0.07, h=0.22)
    return (0, 0, 0.18)


def ic_bina_ev():
    """Bahceli ev: krem duvar, kirmizi cati, kapi, pencere, kucuk cit."""
    rb((1.30, 1.00, 0.90), M('cream'), (0, 0, -0.45), r=0.08)
    pts = [(-0.80, 0.0), (0.80, 0.0), (0.0, 0.70)]
    prism(pts, 1.16, M('red'), loc=(0, 0, 0.0), rot=(0, 0, 0), bevel=0.08, seg=5)
    rb((0.20, 0.20, 0.40), M('grey'), (0.40, 0.20, 0.50), r=0.04)
    rb((0.30, 0.08, 0.50), M('blue_d'), (0.22, -0.51, -0.62), r=0.04)
    sph(0.035, M('gold'), (0.12, -0.56, -0.62))
    rb((0.34, 0.08, 0.30), M('sky', 0.12, 0.9), (-0.32, -0.51, -0.38), r=0.04)
    rb((0.40, 0.06, 0.06), M('white'), (-0.32, -0.55, -0.24), r=0.02, sub=0)
    rb((1.70, 1.30, 0.10), M('green_l', 0.5, 0.2), (0, -0.10, -0.95), r=0.05)
    return (0, 0, 0.18)


def ic_bina_ofis():
    """Ofis: genis cam cepheli mavi bina, catisinda kucuk tabela."""
    rb((1.40, 0.90, 1.50), M('blue_l'), (0, 0, -0.20), r=0.10)
    sk = M('sky', 0.10, 0.95)
    for z in (0.20, -0.20, -0.60):
        rb((1.20, 0.06, 0.26), sk, (0, -0.47, z), r=0.04)
    rb((1.50, 1.00, 0.14), M('blue_d'), (0, 0, 0.60), r=0.05)
    rb((0.70, 0.10, 0.26), M('orange'), (0, -0.10, 0.82), r=0.05)
    rb((0.34, 0.08, 0.30), M('blue_d'), (0, -0.48, -0.82), r=0.03)
    return (0, 0, 0.18)


ICONS = [("bina_apartman", ic_bina_apartman), ("bina_ev", ic_bina_ev), ("bina_ofis", ic_bina_ofis)]



# ---------------------------------------------------------------- u121: cizgisiz paralar, duz zarf
def ic_kasa_duz():
    """ic_kasa_patisiz ile ayni yigin; ust yuzlerdeki ic disk ve kabartma halka yok: duz parlak altin."""
    g, gl = M('gold', 0.22, 0.7), M('gold_l', 0.22, 0.7)
    z = -0.78
    offs = [(0.0, 0.0), (0.05, -0.03), (-0.04, 0.02), (0.03, 0.04)]
    for i, (dx, dy) in enumerate(offs):
        cyl(0.62, 0.2, g if i % 2 == 0 else gl, (-0.32 + dx, 0.18 + dy, z + 0.225 * i), bevel=0.055)
    for i in range(2):
        cyl(0.5, 0.2, g if i == 0 else gl, (0.52 + 0.03 * i, -0.42, z + 0.225 * i), bevel=0.055)
    cyl(0.46, 0.18, g, (0.68, 0.42, -0.22), rot=(0, 0, 0.5), axis='Y', bevel=0.05)
    return (0, 0, 0)


def coin_duz(x, y, z, r, top):
    """u121: ust yuzde halka ya da ic disk yok."""
    g = M('gold', 0.2, 0.75)
    cyl(r, 0.16, g, (x, y, z), bevel=0.035, segs=64)


def ic_mesaj_duz():
    """ic_mesaj_patisiz; egik degil: zarfin yuzu kameraya donuk (yatay kenarlar yatay), hafif one egik."""
    box((1.62, 0.24, 1.06), M('envelope'), (0, 0, 0), bevel=0.08)
    prism([(-0.80, 0.52), (0.80, 0.52), (0.0, -0.14)], 0.08, M('envelope_d'), loc=(0, -0.13, 0), bevel=0.035)
    cyl(0.22, 0.08, M('red'), (0, -0.19, -0.06), axis='Y', bevel=0.03)
    torus(0.13, 0.025, M('red_d'), (0, -0.235, -0.06), axis='Y')
    d = Vector(CFG['cam_dir'])
    yaw = math.atan2(d.x, -d.y)
    return (-0.18, 0, yaw)


# ---------------------------------------------------------------- u177: tek renk altin paralar, altta yesil banknot destesi
def ic_kasa_banknot():
    """Kullanici istegi (09.12): altin paralar tek renk (eskiden gold / gold_l sirayla), altlarinda birkac yesil banknot;
    paralar banknotlarin ustunde durur. u179: banknot destesi one (kameraya) cekildi ve buyudu, kagit bant kalkti, arkada
    ucuncu (en uzun) altin kule. Banknotlar: hafif donuk yesil kagit, ustteki notta acik yesil ic cerceve ve koyu yesil oval."""
    g = M('gold', 0.22, 0.7)
    kagit, kagit_d, kagit_l = M('green', 0.5, 0.15), M('green_d', 0.5, 0.15), M('green_l', 0.5, 0.15)
    # banknot destesi (yerde, one dogru, hafif dagik)
    alt, kal = -0.98, 0.075
    cx, cy = 0.02, -0.30
    acilar = [-0.06, 0.05, -0.02, 0.07]
    for i, a in enumerate(acilar):
        box((2.10, 1.30, 0.06), kagit if i % 2 == 0 else kagit_d, (cx + 0.02 * i, cy - 0.015 * i, alt + kal * i),
            rot=(0, 0, a), bevel=0.02, seg=2)
    ust = alt + kal * (len(acilar) - 1) + 0.03
    a = acilar[-1]
    tx, ty = cx + 0.06, cy - 0.045
    box((1.78, 0.98, 0.012), kagit_l, (tx, ty, ust + 0.004), rot=(0, 0, a), bevel=0.004, seg=1)
    box((1.62, 0.84, 0.014), kagit, (tx, ty, ust + 0.010), rot=(0, 0, a), bevel=0.004, seg=1)
    sph(1.0, kagit_d, loc=(tx, ty - 0.18, ust + 0.016), scale=(0.30, 0.22, 0.008), rot=(0, 0, a))
    # altin paralar: tek renk. On iki kule banknotlarin ustunde, ucuncusu (en uzun) arkada yerde
    z = ust + 0.12
    offs = [(0.0, 0.0), (0.05, -0.03), (-0.04, 0.02), (0.03, 0.04)]
    for i, (dx, dy) in enumerate(offs):
        cyl(0.60, 0.2, g, (-0.42 + dx, -0.08 + dy, z + 0.225 * i), bevel=0.055)
    for i in range(2):
        cyl(0.48, 0.2, g, (0.50 + 0.03 * i, -0.52, z + 0.225 * i), bevel=0.055)
    zg = alt - 0.03 + 0.1
    arka = [(0.0, 0.0), (-0.03, 0.03), (0.04, -0.02), (-0.02, -0.04), (0.03, 0.02), (0.0, 0.03)]
    for i, (dx, dy) in enumerate(arka):
        cyl(0.52, 0.2, g, (0.42 + dx, 0.72 + dy, zg + 0.225 * i), bevel=0.055)
    return (0, 0, 0)


# u177: kasa simgesi yeni cizim; sirket ve mesaj ayni (yeniden cizilirlerse piksel gurultusu olur, commit'lenmez)
ICONS = [("kasa", ic_kasa_banknot), ("sirket", ic_sirket_patisiz), ("mesaj", ic_mesaj_duz)]
if os.environ.get("KURYE_HUD_SADECE"):
    ICONS = [(n, f) for n, f in ICONS if n in os.environ["KURYE_HUD_SADECE"].split(",")]

def kucuk_yaz(path, name, px):
    """Buyuk cizimi px boyuta kucultup oyunun simge dosyasinin ustune yazar (KURYE_TYCOON_KOK yoksa yalniz cikti klasorune)."""
    kok = os.environ.get("KURYE_TYCOON_KOK")
    hedef = os.path.join(kok, "Resources", "UI", "Ikonlar", "Hud3D", "ic_%s.png" % name) if kok else \
        os.path.join(OUT_DIR, "ic_%s.png" % name)
    img = bpy.data.images.load(path)
    try:
        img.scale(px, px)
        img.filepath_raw = hedef
        img.file_format = 'PNG'
        img.save()
        log("yazildi", hedef)
    finally:
        bpy.data.images.remove(img)


# ------------------------------------------------------------------ stage
def look_at(o, t):
    o.rotation_euler = (Vector(t) - o.location).to_track_quat('-Z', 'Y').to_euler()


def add_area(name, loc, power, size, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, 'AREA')
    ld.energy = power
    ld.size = size
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    SC.collection.objects.link(lo)
    lo.location = loc
    look_at(lo, (0, 0, 0))
    _MADE['lights'].append(ld)
    return lo


def fit_camera(cam, pts, cfg):
    fw = -Vector(cfg['cam_dir']).normalized()
    rt = fw.cross(Vector((0, 0, 1))).normalized()
    up = rt.cross(fw).normalized()
    xs = [p.dot(rt) for p in pts]
    ys = [p.dot(up) for p in pts]
    cx = 0.5 * (min(xs) + max(xs))
    cy = 0.5 * (min(ys) + max(ys))
    t = 18.0 / cfg['lens']
    D = max(max(abs(p.dot(rt) - cx), abs(p.dot(up) - cy)) / t - p.dot(fw) for p in pts) * cfg['margin']
    cam.location = rt * cx + up * cy - fw * D
    cam.rotation_euler = fw.to_track_quat('-Z', 'Y').to_euler()


def clear_icon():
    global ROOT
    for ob in list(OBJS):
        me = ob.data
        try:
            bpy.data.objects.remove(ob, do_unlink=True)
            if me and me.users == 0:
                bpy.data.meshes.remove(me)
        except Exception:
            pass
    OBJS.clear()
    if ROOT is not None:
        try:
            bpy.data.objects.remove(ROOT, do_unlink=True)
        except Exception:
            pass
        ROOT = None


def main():
    global SC, ROOT
    cfg = dict(CFG)
    os.makedirs(OUT_DIR, exist_ok=True)
    cp = os.path.join(OUT_DIR, "cfg.json")
    if os.path.exists(cp):
        with open(cp, encoding="utf-8") as fh:
            cfg.update(json.load(fh))
    log("blender", bpy.app.version_string, "cfg", cfg)
    win = bpy.context.window            # arka planda (-b) pencere yok
    prev = win.scene if win else None
    SC = bpy.data.scenes.new("HudIcons_tmp")
    if win:
        win.scene = SC
    world = bpy.data.worlds.new("HudIcons_World")
    try:
        try:
            world.use_nodes = True
        except Exception:
            pass
        SC.world = world
        bg = world.node_tree.nodes.get("Background")
        if bg:
            bg.inputs[0].default_value = (0.80, 0.84, 0.92, 1)
            bg.inputs[1].default_value = cfg['world']
        k = cfg['key']
        add_area("Key", (-3.2, -4.6, 3.4), 420 * k, 3.6, (1.0, 0.97, 0.93))
        add_area("Fill", (4.6, -3.2, 0.9), 110 * k, 4.2, (0.90, 0.95, 1.0))
        add_area("Rim", (2.1, 4.2, 2.6), 330 * k, 2.5, (1.0, 0.98, 0.95))
        add_area("RimL", (-3.9, 2.8, 1.2), 160 * k, 2.1, (0.92, 0.96, 1.0))
        add_area("Top", (0.0, -0.35, 4.3), 70 * k, 3.5)
        cd = bpy.data.cameras.new("HudIcons_Cam")
        cd.lens = cfg['lens']
        cd.sensor_width = 36
        _MADE['cameras'].append(cd)
        cam = bpy.data.objects.new("HudIcons_Cam", cd)
        SC.collection.objects.link(cam)
        SC.camera = cam
        r = SC.render
        r.engine = 'CYCLES'
        r.film_transparent = True
        r.resolution_x = cfg['res']
        r.resolution_y = cfg['res']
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
        SC.view_settings.exposure = cfg['exposure']
        SC.cycles.samples = cfg['samples']
        try:
            SC.cycles.use_denoising = True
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
        log("stage ready, view", SC.view_settings.view_transform, "device", SC.cycles.device)

        for name, fn in ICONS:
            if cfg['only'] and name not in cfg['only']:
                continue
            t1 = time.time()
            try:
                ROOT = bpy.data.objects.new("HudIcon_Root", None)
                SC.collection.objects.link(ROOT)
                rot = fn()
                ROOT.rotation_euler = rot
                bpy.context.view_layer.update()
                pts = []
                for ob in OBJS:
                    mw = ob.matrix_world
                    vs = ob.data.vertices
                    step = max(1, len(vs) // 400)
                    for i in range(0, len(vs), step):
                        pts.append(mw @ vs[i].co)
                fit_camera(cam, pts, cfg)
                path = os.path.join(OUT_DIR, "%s_%d.png" % (name, cfg['res']))
                r.filepath = path
                bpy.ops.render.render(write_still=True, scene=SC.name)
                kucuk_yaz(path, name, cfg['small'])
                log("ok %-12s %d objs %.1fs" % (name, len(OBJS), time.time() - t1))
            except Exception:
                log("ERROR in", name, "\n" + traceback.format_exc())
            clear_icon()
    finally:
        clear_icon()
        try:
            if win:
                win.scene = prev
        except Exception as e:
            log("restore scene:", e)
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
            log("cleanup:", e)
        log("ALL DONE")


# u140: gelisim_simgeler.py bu dosyayi yardimci kutuphane olarak yukler (HUD_SIMGE_KUTUPHANE): o zaman burada cizim yok
if not globals().get("HUD_SIMGE_KUTUPHANE"):
    try:
        main()
    except Exception:
        log("FATAL\n" + traceback.format_exc())
        raise
