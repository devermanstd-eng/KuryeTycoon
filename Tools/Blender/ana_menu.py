# -*- coding: utf-8 -*-
"""Order Please (Kurye Tycoon) - giris (ana menu) ekraninin gorselleri (u192).
Unity: Kurye Tycoon > Blender > Ana menu gorsellerini uret (Editor/BlenderCalistir.cs). Blender arka planda (-b) calisir;
Text Editor'den de olur. Sahne yardimcilari ve malzemeler hud_simgeler.py'den (box, cyl, sph, prism, torus, rb, dome, M...),
yaklasim rozet_kutusu.py ile ayni: her sey onceden render edilir, oyunda gercek zamanli 3D yok; UiAnaMenu.cs PNG'leri gosterir.
Harici doku yok: butun malzemeler procedural (tugla, asfalt gurultusu, tente seritleri, gokyuzu gecisi).

Ciktilar (Resources/UI/AnaMenu/):
  logo.png   saydam 3D logo: "ORDER" ve "PLEASE!" kalin, sicak renkli kabartma harfler (koyu murekkep kenar ve golge katmani),
             sol ustte servis zili (cin sesi cizgileriyle), sag ustte harflerin arkasindan cikan siparis fisi, sag altta
             turuncu teslimat cantasi. Genislik AYAR['logo_px'], yukseklik nesnelerin kapladigi alana gore (~2.2:1).
  arka.png   1920x1080 opak sahne: aksamustu sehir sokagi. Iki yanda vitrinleri ve pencereleri isikli dukkanlar (cizgili tenteler,
             neon tabelalar: oyundaki parodi markalar), sokak lambalari, solda on planda park etmis kurye scooter'i (arkasinda
             siparis kutusu), sagda kaldirimda teslimat cantasi ve kafe masasi. Ortada (dugmelerin yeri) sokagin ucundaki golgede
             kalan binalar: sakin ve hafif karanlik; ustte mor-turuncu gokyuzu.
Ayar: ~/FoxCourier/hud_icons_final/ana_menu/cfg.json (AYAR anahtarlari; ornek: {"ornek_arka": 64, "arka_pozlama": 0.3}).
Yalniz biri: KURYE_HUD_SADECE=logo | arka.
u192b: vitrin ve pencereler dusuk isimali sicak gecis + raflar (patlamiyor), tabelada yalniz oyunun kendi dukkan adlari, canta harflerin disinda.
Eksenler: x saga, z yukari, kamera -Y'den +Y'ye bakar (sokak +Y yonunde uzanir).
"""
import os

_kok = os.environ.get("KURYE_TYCOON_KOK", "")
_hud = os.path.join(_kok, "Tools", "Blender", "hud_simgeler.py") if _kok else "hud_simgeler.py"
HUD_SIMGE_KUTUPHANE = True
exec(open(_hud, encoding="utf-8").read())
import random

OUT_DIR = os.path.join(os.path.expanduser("~"), "FoxCourier", "hud_icons_final", "ana_menu")
CIKTI = os.path.join(_kok, "Resources", "UI", "AnaMenu") if _kok else OUT_DIR

AYAR = dict(logo_px=1400, ornek_logo=96, logo_pozlama=0.0, logo_isik=1.0,
            arka_gen=1920, arka_yuk=1080, ornek_arka=128, arka_pozlama=-0.25, lens=28.0,
            lamba_isik=1.0, vitrin_isik=1.0, gunes_isik=1.0, gok_isik=1.0, tohum=7, png_sikistirma=100)

EKSTRA = []      # OBJS disinda olusturulan nesneler (bos nesne, isik)
YAZILAR = []     # metin egrileri (temizlik icin)
_FONT = [None, False]


def ayar_oku():
    cp = os.path.join(OUT_DIR, "cfg.json")
    if os.path.exists(cp):
        with open(cp, encoding="utf-8") as fh:
            AYAR.update(json.load(fh))


# ------------------------------------------------------------------ yardimcilar
def katman():
    return SC.view_layers[0]


def guncelle():
    katman().update()


def bos_nesne(ad, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(ad, None)
    SC.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    EKSTRA.append(o)
    return o


def nokta_isik(ad, loc, guc, renk, r=0.15):
    ld = bpy.data.lights.new(ad, 'POINT')
    ld.energy = guc
    ld.color = renk
    ld.shadow_soft_size = r
    _MADE['lights'].append(ld)
    lo = bpy.data.objects.new(ad, ld)
    SC.collection.objects.link(lo)
    lo.location = loc
    EKSTRA.append(lo)
    return lo


def alan_isik(ad, loc, hedef, guc, boy, renk):
    lo = add_area(ad, loc, guc, boy, renk)
    look_at(lo, hedef)
    EKSTRA.append(lo)
    return lo


def yazi_fontu():
    """Kalin bir yazi tipi (Windows / Mac sistem fontu, yoksa depodaki Inter SemiBold, o da yoksa Blender'in kendi fontu)."""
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
                log("yazi tipi:", yol)
                break
            except Exception as e:
                log("yazi tipi acilamadi:", yol, e)
    return _FONT[0]


def yazi_nesne(metin, boy, mat, loc=(0, 0, 0), rot=(0, 0, 0), kalinlik=0.02, bevel=0.0, ofset=0.0, bosluk=1.0):
    """Ortalanmis metin egrisi (XY duzleminde, +Z'ye bakar; rot ile cevrilir). kalinlik: iki yana extrude."""
    cv = bpy.data.curves.new("Am_yazi", 'FONT')
    cv.body = metin
    cv.align_x = 'CENTER'
    cv.align_y = 'CENTER'
    cv.size = boy
    cv.extrude = kalinlik
    cv.space_character = bosluk
    try:
        cv.offset = ofset
    except Exception:
        pass
    if bevel > 0:
        cv.bevel_depth = bevel
        cv.bevel_resolution = 3
    f = yazi_fontu()
    if f is not None:
        cv.font = f
    cv.materials.append(mat)
    YAZILAR.append(cv)
    ob = bpy.data.objects.new("Am_yazi", cv)
    SC.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    if ROOT is not None:
        ob.parent = ROOT
    OBJS.append(ob)
    return ob


def noktalar(obs, adim=300):
    """Nesnelerin (degistiricileri uygulanmis) dunya noktalari: kamera sigdirma ve olcum icin."""
    guncelle()
    dg = katman().depsgraph
    pts = []
    for ob in obs:
        try:
            ev = ob.evaluated_get(dg)
            me = ev.to_mesh()
        except Exception:
            continue
        try:
            vs = me.vertices
            st = max(1, len(vs) // adim)
            mw = ev.matrix_world
            for i in range(0, len(vs), st):
                pts.append(mw @ vs[i].co)
        finally:
            ev.to_mesh_clear()
    return pts


def sinirlar(obs):
    pts = noktalar(obs)
    if not pts:
        return (0, 0, 0), (0, 0, 0)
    return (min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)), \
           (max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))


def metal(renk, puruz=0.25):
    k = ('am_metal', renk, puruz)
    if k in _MATS:
        return _MATS[k]
    m = bpy.data.materials.new("Am_metal")
    try:
        m.use_nodes = True
    except Exception:
        pass
    b = m.node_tree.nodes.get("Principled BSDF")
    col = hx(renk)
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = puruz
    set_in(b, ("Metallic",), 1.0)
    m.diffuse_color = (*col, 1)
    _MATS[k] = m
    _MADE['materials'].append(m)
    return m


def _yeni_mat(ad, renk, puruz):
    m = bpy.data.materials.new(ad)
    try:
        m.use_nodes = True
    except Exception:
        pass
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*hx(renk), 1)
    b.inputs["Roughness"].default_value = puruz
    m.diffuse_color = (*hx(renk), 1)
    _MADE['materials'].append(m)
    return m, m.node_tree, b


def _rampa(nt, renkler, sabit=False):
    """renkler: [(konum, '#rrggbb'), ...] -> ColorRamp dugumu."""
    cr = nt.nodes.new("ShaderNodeValToRGB")
    if sabit:
        cr.color_ramp.interpolation = 'CONSTANT'
    el = cr.color_ramp.elements   # varsayilan iki eleman (0 ve 1): ilk ve son renk; aradakiler yeni eleman
    el[0].position, el[0].color = renkler[0][0], (*hx(renkler[0][1]), 1)
    el[1].position, el[1].color = renkler[-1][0], (*hx(renkler[-1][1]), 1)
    for p, r in renkler[1:-1]:
        e = el.new(p)
        e.color = (*hx(r), 1)
    return cr


def serit_mat(r1, r2, adet=2.4, puruz=0.7):
    """Tente seridi: nesnenin yerel Y ekseni boyunca metrede `adet` cift serit (Object koordinati)."""
    k = ('serit', r1, r2, adet)
    if k in _MATS:
        return _MATS[k]
    m, nt, b = _yeni_mat("Am_serit", r1, puruz)
    try:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ay = nt.nodes.new("ShaderNodeSeparateXYZ")
        ca = nt.nodes.new("ShaderNodeMath")
        ca.operation = 'MULTIPLY'
        ca.inputs[1].default_value = adet
        kes = nt.nodes.new("ShaderNodeMath")
        kes.operation = 'FRACT'
        cr = _rampa(nt, [(0.0, r1), (0.5, r2)], sabit=True)
        nt.links.new(tc.outputs["Object"], ay.inputs[0])
        nt.links.new(ay.outputs["Y"], ca.inputs[0])
        nt.links.new(ca.outputs[0], kes.inputs[0])
        nt.links.new(kes.outputs[0], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
    except Exception as e:
        log("serit dokusu kurulamadi (duz renk):", e)
    _MATS[k] = m
    return m


def tugla_mat(r1, r2, harc='#5E5550', eksen='YZ', olcek=1.6, puruz=0.85):
    """Tugla cephe. eksen: cephenin duzlemi (yan binalar YZ, karsi binalar XZ), Object koordinati."""
    k = ('tugla', r1, r2, eksen, olcek)
    if k in _MATS:
        return _MATS[k]
    m, nt, b = _yeni_mat("Am_tugla", r1, puruz)
    try:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ay = nt.nodes.new("ShaderNodeSeparateXYZ")
        bi = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(tc.outputs["Object"], ay.inputs[0])
        a, c = (("Y", "Z") if eksen == 'YZ' else ("X", "Z") if eksen == 'XZ' else ("X", "Y"))
        nt.links.new(ay.outputs[a], bi.inputs[0])
        nt.links.new(ay.outputs[c], bi.inputs[1])
        tb = nt.nodes.new("ShaderNodeTexBrick")
        tb.inputs["Color1"].default_value = (*hx(r1), 1)
        tb.inputs["Color2"].default_value = (*hx(r2), 1)
        tb.inputs["Mortar"].default_value = (*hx(harc), 1)
        tb.inputs["Scale"].default_value = olcek
        set_in(tb, ("Mortar Size",), 0.012)
        set_in(tb, ("Brick Width",), 0.5)
        set_in(tb, ("Row Height",), 0.22)
        nt.links.new(bi.outputs[0], tb.inputs["Vector"])
        nt.links.new(tb.outputs["Color"], b.inputs["Base Color"])
    except Exception as e:
        log("tugla dokusu kurulamadi (duz renk):", e)
    _MATS[k] = m
    return m


def gurultu_mat(ad, r1, r2, olcek=3.0, p1=0.5, p2=0.8):
    """Asfalt / kaldirim: gurultuyle iki ton; puruzluluk da gurultuden (islak lekeler lamba isigini yansitir)."""
    k = ('gurultu', ad, r1, r2, olcek, p1, p2)
    if k in _MATS:
        return _MATS[k]
    m, nt, b = _yeni_mat("Am_" + ad, r1, (p1 + p2) / 2)
    try:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = olcek
        set_in(nz, ("Detail",), 6.0)
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        cr = _rampa(nt, [(0.35, r1), (0.65, r2)])
        nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
        pr = nt.nodes.new("ShaderNodeMapRange")
        pr.inputs["From Min"].default_value = 0.35
        pr.inputs["From Max"].default_value = 0.65
        pr.inputs["To Min"].default_value = p1
        pr.inputs["To Max"].default_value = p2
        nt.links.new(nz.outputs["Fac"], pr.inputs["Value"])
        nt.links.new(pr.outputs["Result"], b.inputs["Roughness"])
    except Exception as e:
        log(ad, "dokusu kurulamadi (duz renk):", e)
    _MATS[k] = m
    return m


def isikli(renk, guc):
    return M(renk, 0.4, 0.0, emit=guc)


# ------------------------------------------------------------------ (a) logo
def zil(kok):
    """Servis zili (resepsiyon zili): koyu ahsap taban, altin kubbe ve dugme. Yerel z yukari."""
    global ROOT
    ROOT = kok
    try:
        altin = metal('#F2C14E', 0.22)
        cyl(0.56, 0.16, M('#3A2418', 0.4, 0.5), (0, 0, 0.08), bevel=0.04)
        cyl(0.50, 0.04, altin, (0, 0, 0.18), bevel=0.015)
        dome(0.46, altin, (0, 0, 0.19), zs=0.92, deg=92.0)
        cyl(0.05, 0.16, altin, (0, 0, 0.68), bevel=0.01)
        sph(0.10, altin, (0, 0, 0.78), scale=(1.0, 1.0, 0.7))
    finally:
        ROOT = None


def fis(loc, aci):
    """Siparis fisi: tirtikli alt kenarli kagit, satirlar, turuncu toplam cizgisi ve '#24'."""
    global ROOT
    ROOT = bos_nesne("Am_fis", loc, (0.0, aci, 0.0))
    try:
        w, h = 1.0, 1.5
        pts = [(-w / 2, h / 2), (w / 2, h / 2), (w / 2, -h / 2 + 0.12)]
        n = 9   # tirtik sayisi (tek: son dis sol alt kosede biter)
        for i in range(1, n + 1):
            pts.append((w / 2 - w * i / n, -h / 2 + (0.12 if i % 2 == 0 else 0.0)))
        pts.append((-w / 2, -h / 2 + 0.12))
        prism(pts, 0.035, M('paper', 0.55, 0.15), bevel=0.008, seg=2)
        murekkep = M('#3B3346', 0.6, 0.1)
        yazi_nesne("#24", 0.26, murekkep, (0.0, -0.03, 0.50), (math.pi / 2, 0, 0), kalinlik=0.006)
        for i, ww in enumerate((0.72, 0.56, 0.66, 0.48)):
            box((ww, 0.012, 0.05), M('grey', 0.6, 0.1), (-0.36 + ww / 2, -0.025, 0.22 - i * 0.16), bevel=0.0)
        box((0.80, 0.014, 0.08), M('#FF6A2B', 0.4, 0.3), (0.0, -0.026, -0.50), bevel=0.0)
    finally:
        ROOT = None


def canta(kok):
    """Teslimat cantasi (termal kutu): turuncu, ust kapak cizgisi, krem serit, sapi, onunde zil amblemi. Yerel z yukari, on -Y."""
    global ROOT
    ROOT = kok
    try:
        tur = M('#F07A1A', 0.32, 0.55)
        rb((0.95, 0.80, 0.86), tur, (0, 0, 0), r=0.13)
        box((0.97, 0.82, 0.05), M('#B9530F', 0.4, 0.3), (0, 0, 0.27), bevel=0.02)
        box((0.965, 0.815, 0.10), M('#FFF1DA', 0.4, 0.3), (0, 0, -0.14), bevel=0.02)
        torus(0.20, 0.045, M('#2B1D3A', 0.5, 0.2), (0, 0, 0.46), axis='Y')
        krem = M('#FFF1DA', 0.35, 0.4)
        cyl(0.20, 0.02, krem, (0, -0.41, 0.06), axis='Y', bevel=0.006)
        torus(0.20, 0.02, M('#2B1D3A', 0.5, 0.2), (0, -0.415, 0.06), axis='Y')
        altin = metal('#F2C14E', 0.25)
        prism([(math.cos(a) * 0.11, math.sin(a) * 0.11) for a in [math.radians(d) for d in range(0, 181, 15)]], 0.02, altin,
              loc=(0, -0.43, 0.02), bevel=0.004, seg=2)
        box((0.26, 0.02, 0.025), altin, (0, -0.43, 0.01), bevel=0.0)
    finally:
        ROOT = None


def logo_isiklari():
    k = AYAR['logo_isik']
    return [alan_isik("Am_key", (-5.0, -8.0, 6.0), (0, 0, 0), 1800 * k, 5.0, (1.0, 0.95, 0.88)),
            alan_isik("Am_fill", (7.0, -6.0, -1.0), (0, 0, 0), 520 * k, 6.0, (0.86, 0.92, 1.0)),
            alan_isik("Am_rim", (2.0, 6.0, 5.0), (0, 0, 0), 1400 * k, 4.0, (1.0, 0.92, 0.80)),
            alan_isik("Am_top", (0.0, -2.0, 8.0), (0, 0, 0), 320 * k, 5.0, (1.0, 1.0, 1.0))]


def logo_ciz():
    """Harfler XZ duzleminde (kameraya -Y), iki satir. Once harfler olculur (ORDER, PLEASE!'in genisligine yakin olsun),
    sonra murekkep kenar (offset) ve golge katmanlari, en son zil, fis ve canta harflerin sinirina gore yerlesir."""
    yuz = (math.pi / 2, 0.0, 0.0)
    sari = M('#FFC531', 0.22, 0.7)
    turuncu = M('#FF6A2B', 0.22, 0.7)
    murekkep = M('#2B1D3A', 0.45, 0.3)
    golge = M('#170F22', 0.6, 0.1)

    alt = yazi_nesne("PLEASE!", 1.0, turuncu, (0, 0, 0), yuz, kalinlik=0.09, bevel=0.035, bosluk=1.04)
    ust = yazi_nesne("ORDER", 1.0, sari, (0, 0, 0), yuz, kalinlik=0.09, bevel=0.035, bosluk=1.06)
    (ax0, _, az0), (ax1, _, az1) = sinirlar([alt])
    (ux0, _, uz0), (ux1, _, uz1) = sinirlar([ust])
    s_ust = max(0.6, min(1.6, 0.90 * (ax1 - ax0) / max(1e-3, ux1 - ux0)))
    h_alt, h_ust = az1 - az0, (uz1 - uz0) * s_ust
    bosluk = 0.16
    z_ust = bosluk / 2 + h_ust / 2
    z_alt = -bosluk / 2 - h_alt / 2
    ust.scale = (s_ust, s_ust, s_ust)
    ust.location = (-0.10, 0.0, z_ust - ((uz0 + uz1) / 2) * s_ust)
    ust.rotation_euler = (math.pi / 2, math.radians(3.0), 0.0)
    alt.location = (0.10, 0.0, z_alt - (az0 + az1) / 2)
    alt.rotation_euler = (math.pi / 2, math.radians(-2.0), 0.0)
    # murekkep kenar ve uzun golge: ayni harfler, kalin (offset), arkada
    for kaynak, metin, bsl in ((ust, "ORDER", 1.06), (alt, "PLEASE!", 1.04)):
        s = kaynak.scale[0]
        for mat, ofs, kal, d in ((murekkep, 0.075, 0.13, (0.0, 0.16, 0.0)), (golge, 0.075, 0.10, (0.09, 0.36, -0.11))):
            o = yazi_nesne(metin, 1.0, mat, (kaynak.location.x + d[0], kaynak.location.y + d[1], kaynak.location.z + d[2]),
                           tuple(kaynak.rotation_euler), kalinlik=kal, ofset=ofs / s, bosluk=bsl)
            o.scale = (s, s, s)
    (ux0, _, uz0), (ux1, _, uz1) = sinirlar([ust])
    (ax0, _, az0), (ax1, _, az1) = sinirlar([alt])
    # siparis fisi: ORDER'in sag ust kosesinin arkasindan cikar
    fis((ux1 - 0.30, 0.55, uz1 - 0.05), math.radians(-16.0))
    # servis zili: ORDER'in solunda, hafif egik; cin cizgileri
    zx, zz = ux0 - 0.55, uz0 + 0.05
    zil(bos_nesne("Am_zil", (zx, -0.05, zz), (0.0, math.radians(-14.0), 0.0)))
    cizgi = M('#FFC531', 0.3, 0.5, emit=0.6)
    for a in (115.0, 140.0, 165.0):
        r0, r1 = 0.95, 1.25
        ca = math.radians(a - 14.0)
        p0 = (zx + math.cos(ca) * r0 * 0.9, -0.05, zz + 0.45 + math.sin(ca) * r0 * 0.9)
        p1 = (zx + math.cos(ca) * r1 * 0.9, -0.05, zz + 0.45 + math.sin(ca) * r1 * 0.9)
        capsule(p0, p1, 0.045, cizgi)
    # teslimat cantasi: PLEASE!'in sag alt kosesinde, uc ceyrek donuk
    # u192b: harflerin disinda kalsin (onceki yerinde "PLEASE!"in unlemini kapatiyordu): sagda bosluk, asagida, %78 boy
    ck = bos_nesne("Am_canta", (ax1 + 0.78, -0.25, az0 + 0.12), (math.radians(8.0), 0.0, math.radians(-28.0)))
    ck.scale = (0.78, 0.78, 0.78)
    canta(ck)


def logo_kamera(cam, cd):
    """Dik (ortografik) kamera, hafif sag ustten: harflerin kalinligi ve golge katmani gorunur. Kare nesnelere gore kirpilir."""
    yon = Vector((-0.10, 1.0, -0.14)).normalized()    # kameranin baktigi yon (kamera onde, hafif sagda ve yukarida)
    sag = yon.cross(Vector((0, 0, 1))).normalized()
    yuk = sag.cross(yon).normalized()
    pts = noktalar(list(OBJS), 500)
    xs = [p.dot(sag) for p in pts]
    ys = [p.dot(yuk) for p in pts]
    pay = 0.18
    x0, x1, y0, y1 = min(xs) - pay, max(xs) + pay, min(ys) - pay, max(ys) + pay
    gen, yuks = x1 - x0, y1 - y0
    merkez = sag * ((x0 + x1) / 2) + yuk * ((y0 + y1) / 2)
    cd.type = 'ORTHO'
    cd.sensor_fit = 'HORIZONTAL'
    cd.ortho_scale = gen
    cd.shift_x = cd.shift_y = 0.0
    cam.location = merkez - yon * 30.0
    cam.rotation_euler = yon.to_track_quat('-Z', 'Y').to_euler()
    px = int(AYAR['logo_px'])
    return px, max(64, int(round(px * yuks / gen)))


# ------------------------------------------------------------------ (b) arka plan: aksamustu sokak
# u192b: yalniz oyunun kendi dukkan adlari (Data/GameData.cs); gercek markaya cok benzeyenler (Starbocks, McDanold's, KFG,
# Pizza Hat, Fish & Ships, Sparx) tabelaya yazilmaz
TABELALAR = ["BURGER QUEEN", "KEBAB KING", "SUSHI SAMURAI", "MARKET 24", "NON-STOP GYROS", "CORNER SHOP", "MINI MART",
             "VILLA GOURMET", "DAY & NIGHT MARKET", "STATION SNACK BAR"]
NEON = ['#FF5A7A', '#5AD0F0', '#FFC83A', '#6EE07A', '#FF9A3C', '#F2C090']
CEPHE = [('#B5563C', '#9C4632'), ('#C9A27A', '#B98F66'), ('#7E8C6A', '#6E7C5C'), ('#D9C7A6', '#CDB894'),
         ('#8C5A6E', '#7A4C60'), ('#5E7186', '#516378'), ('#C8794A', '#B66A3E')]
TENTE = [('#C8473A', '#F4EBDD'), ('#2F7D5B', '#F4EBDD'), ('#22507A', '#F2E6D0'), ('#E0A030', '#3A2A20'), ('#7A3E6A', '#F4EBDD')]


def ic_isik_mat(ust, alt, guc):
    """u192b: dukkan ici / yanik pencere: yukaridan asagi sicak gecis (Object Z), dusuk isima. Eski duz isikli duzlem
    (4-7 guc) AgX'te bembeyaz patliyordu; simdi ust kenar sicak turuncu, alt kenar koyu kahve, hicbir yer saf beyaz degil."""
    guc = round(guc, 1)
    k = ('ic_isik', ust, alt, guc)
    if k in _MATS:
        return _MATS[k]
    m, nt, b = _yeni_mat("Am_ic_isik", ust, 0.6)
    set_in(b, ("Emission Color", "Emission"), (*hx(ust), 1))
    set_in(b, ("Emission Strength",), guc)
    try:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ay = nt.nodes.new("ShaderNodeSeparateXYZ")
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = -1.2
        mr.inputs["From Max"].default_value = 1.2
        cr = _rampa(nt, [(0.0, alt), (0.55, ust), (1.0, ust)])
        nt.links.new(tc.outputs["Object"], ay.inputs[0])
        nt.links.new(ay.outputs["Z"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
        for ad in ("Emission Color", "Emission"):
            if ad in b.inputs:
                nt.links.new(cr.outputs["Color"], b.inputs[ad])
                break
    except Exception as e:
        log("ic isik gecisi kurulamadi (duz renk):", e)
    _MATS[k] = m
    return m


def vitrin_mat(rnd, guc=1.0):
    ust = rnd.choice(['#F2A65A', '#EE9A4C', '#F0B266', '#E8945A'])
    return ic_isik_mat(ust, '#4A2616', rnd.uniform(1.3, 2.0) * guc * AYAR['vitrin_isik'])


def pencere_mat(rnd, yanik):
    if yanik:
        return ic_isik_mat(rnd.choice(['#E8A060', '#E39450', '#EAB070', '#D98A48']), '#3A2014',
                           rnd.uniform(0.9, 1.8) * AYAR['vitrin_isik'])
    return M('#1E2636', 0.12, 0.8)


def vitrin_ici(s, xf, y, vw, rnd):
    """Vitrinin onunde (camin icinde gorunen) raflar, urun kutulari ve camin hafif yansimasi: duz isik yuzeyi kalmasin."""
    raf = M('#3A2A22', 0.6, 0.1)
    urun = ['#C8473A', '#E0A030', '#2F7D5B', '#22507A', '#8C5A6E', '#D9C7A6']
    for z in (0.95, 1.65, 2.35):
        box((0.10, vw * 0.94, 0.05), raf, (xf - s * 0.21, y, z), bevel=0.0)
        n = int(vw / 0.42)
        for i in range(n):
            if rnd.random() < 0.7:
                h = rnd.uniform(0.18, 0.36)
                box((0.06, 0.24, h), M(rnd.choice(urun), 0.6, 0.2), (xf - s * 0.22, y - vw * 0.45 + (i + 0.5) * vw * 0.9 / n, z + 0.025 + h / 2),
                    bevel=0.0)
    cam_ = M('#6E7C90', 0.05, 0.0)
    try:
        b = cam_.node_tree.nodes.get("Principled BSDF")
        set_in(b, ("Alpha",), 0.12)
        cam_.blend_method = 'BLEND'
    except Exception:
        pass
    box((0.01, vw, 2.40), cam_, (xf - s * 0.29, y, 1.62), bevel=0.0)


def tabela_yazisi(s, xf, y, z, gen, boy, metin, mat):
    """Cepheye dik yazi: sol taraftaki cephe +X'e, sagdaki -X'e bakar; okuma yonu sokaktan bakana gore soldan saga."""
    o = yazi_nesne(metin, 1.0, mat, (0, 0, 0), (0, 0, 0), kalinlik=0.025)
    (x0, y0_, _), (x1, y1_, _) = sinirlar([o])
    gw, gh = max(1e-3, x1 - x0), max(1e-3, y1_ - y0_)
    k = min(gen / gw, boy / gh)
    o.scale = (k, k, k)
    o.location = (xf - s * 0.26, y, z)
    o.rotation_euler = (math.pi / 2, 0.0, (math.pi / 2) if s < 0 else (-math.pi / 2))
    return o


def tente(s, xf, y, w, rnd):
    r1, r2 = rnd.choice(TENTE)
    mat = serit_mat(r1, r2, 2.2)
    derin, aci, ust = 1.5, 0.36, 3.45
    cx = xf - s * (derin / 2) * math.cos(aci)
    cz = ust - (derin / 2) * math.sin(aci)
    box((derin, w, 0.06), mat, (cx, y, cz), (0.0, -s * aci, 0.0), bevel=0.01, seg=2)
    box((0.04, w, 0.30), mat, (xf - s * derin * math.cos(aci), y, ust - derin * math.sin(aci) - 0.13), bevel=0.0)


def bina(s, y0, gen, kat, rnd, tabela, isiklar):
    """Sokaga bakan bina: zemin katta dukkan (vitrin, kapi, tente, neon tabela), ustte pencereler, korniz."""
    xf = s * 7.2
    h = 4.4 + kat * 3.1
    yc = y0 + gen / 2
    r1, r2 = rnd.choice(CEPHE)
    mat = tugla_mat(r1, r2, eksen='YZ') if rnd.random() < 0.5 else M(r1, 0.85, 0.05)
    box((10.0, gen - 0.10, h), mat, (s * (7.2 + 5.0), yc, h / 2), bevel=0.0)
    sus = M(rnd.choice(['#D6C8AE', '#C4B497', '#4A3F48']), 0.7, 0.1)
    cerceve = M(rnd.choice(['#2D2A30', '#3C2A22', '#223A33', '#2A3448']), 0.45, 0.3)
    # zemin kat
    vw = gen * 0.55
    vy = yc - gen * 0.13
    box((0.18, vw + 0.30, 2.75), cerceve, (xf - s * 0.07, vy, 1.62), bevel=0.02, seg=2)
    box((0.06, vw, 2.40), vitrin_mat(rnd), (xf - s * 0.15, vy, 1.62), bevel=0.0)
    for i in range(1, 3):
        box((0.08, 0.06, 2.40), cerceve, (xf - s * 0.19, vy - vw / 2 + vw * i / 3, 1.62), bevel=0.0)
    vitrin_ici(s, xf, vy, vw, rnd)
    dy = yc + gen * 0.31
    box((0.16, 1.30, 2.60), cerceve, (xf - s * 0.06, dy, 1.30), bevel=0.02, seg=2)
    box((0.06, 0.95, 2.15), vitrin_mat(rnd, 0.6), (xf - s * 0.13, dy, 1.18), bevel=0.0)
    tente(s, xf, vy, vw + 0.5, rnd)
    # tabela (koyu levha, neon yazi)
    tw = min(gen * 0.72, 6.2)
    box((0.18, tw, 0.78), M('#1F1A24', 0.5, 0.3), (xf - s * 0.13, yc, 3.92), bevel=0.03, seg=2)
    tabela_yazisi(s, xf, yc, 3.92, tw * 0.86, 0.46, tabela, isikli(rnd.choice(NEON), 3.5))
    # dukkanin isigi kaldirima vursun (yakindakiler)
    if isiklar:
        alan_isik("Am_vitrin", (xf - s * 1.1, vy, 2.3), (xf - s * 4.0, vy, 0.0), 80 * AYAR['vitrin_isik'], 2.4, (1.0, 0.74, 0.46))
    # kat silmesi ve ust katlar
    box((0.36, gen, 0.22), sus, (xf - s * 0.18, yc, 4.45), bevel=0.0)
    n = max(2, int(gen / 2.6))
    for k in range(kat):
        z = 4.4 + k * 3.1 + 1.65
        for j in range(n):
            y = y0 + gen * (j + 0.5) / n
            box((0.14, 1.25, 1.75), sus, (xf - s * 0.05, y, z), bevel=0.0)
            box((0.05, 1.02, 1.52), pencere_mat(rnd, rnd.random() < 0.36), (xf - s * 0.11, y, z), bevel=0.0)
            box((0.28, 1.40, 0.10), sus, (xf - s * 0.13, y, z - 0.93), bevel=0.0)
    box((0.55, gen, 0.40), sus, (xf - s * 0.24, yc, h - 0.25), bevel=0.0)


def karsi_binalar(rnd):
    """Sokagin ucunda (y = 75) karsi sira ve arkasinda daha uzak siluet: gunes arkalarinda, cepheler golgede (sakin orta)."""
    y = 75.0
    x = -34.0
    while x < 34.0:
        g = rnd.uniform(7.0, 12.0)
        h = rnd.uniform(11.0, 22.0)
        r1, r2 = rnd.choice(CEPHE)
        mat = tugla_mat(r1, r2, eksen='XZ') if rnd.random() < 0.4 else M(r1, 0.85, 0.05)
        box((g - 0.1, 10.0, h), mat, (x + g / 2, y + 5.0, h / 2), bevel=0.0)
        nx, nk = max(2, int(g / 2.6)), int((h - 4.0) / 3.1)
        for k in range(nk):
            for j in range(nx):
                if rnd.random() < 0.30:
                    box((1.0, 0.05, 1.4), pencere_mat(rnd, True), (x + g * (j + 0.5) / nx, y - 0.03, 5.0 + k * 3.1), bevel=0.0)
        if -6.0 < x + g / 2 < 6.0 and h > 12.0:
            box((g * 0.7, 0.1, 0.5), M('#1F1A24', 0.5, 0.3), (x + g / 2, y - 0.06, 3.6), bevel=0.0)
            box((g * 0.6, 0.06, 2.0), vitrin_mat(rnd, 0.5), (x + g / 2, y - 0.04, 1.4), bevel=0.0)
        x += g
    silu = M('#3A3456', 0.9, 0.0)
    x = -60.0
    while x < 60.0:
        g = rnd.uniform(8.0, 16.0)
        h = rnd.uniform(22.0, 42.0)
        box((g - 0.2, 8.0, h), silu, (x + g / 2, 104.0, h / 2), bevel=0.0)
        for _ in range(int(h / 6)):
            if rnd.random() < 0.5:
                box((0.9, 0.05, 1.2), pencere_mat(rnd, True), (x + rnd.uniform(1.0, g - 1.0), 99.9, rnd.uniform(4.0, h - 2.0)), bevel=0.0)
        x += g


def lamba(x, y, s):
    """Sokak lambasi: kaldirimda direk, sokaga uzanan kol, sicak ampul ve nokta isik."""
    koyu = M('#23252B', 0.4, 0.3)
    cyl(0.08, 5.2, koyu, (x, y, 2.6), bevel=0.02, segs=20)
    cyl(0.16, 0.4, koyu, (x, y, 0.2), bevel=0.03, segs=20)
    kol = 1.0
    box((kol, 0.07, 0.07), koyu, (x - s * kol / 2, y, 5.1), bevel=0.0)
    hx_ = x - s * kol
    cyl(0.26, 0.22, koyu, (hx_, y, 5.05), r2=0.10, bevel=0.02, segs=24)
    sph(0.13, isikli('#FFC878', 6.0), (hx_, y, 4.88), scale=(1.0, 1.0, 0.8))
    nokta_isik("Am_lamba", (hx_, y, 4.7), 380 * AYAR['lamba_isik'], (1.0, 0.72, 0.42), 0.2)


def scooter(kok):
    """Kurye scooter'i: turkuaz govde, krom, siyah lastikler, arkasinda turuncu siparis kutusu (zil amblemli), yanan far.
    Yerel: ileri +Y, yukari +Z, orijin iki teker arasinda yerde."""
    global ROOT
    ROOT = kok
    try:
        govde = M('#2FB3A3', 0.22, 0.85)
        krom = metal('#D0D5DE', 0.18)
        lastik = M('#1B1B1F', 0.75, 0.0)
        koyu = M('#26232A', 0.5, 0.2)
        for yy in (0.62, -0.58):
            torus(0.21, 0.085, lastik, (0, yy, 0.30), axis='X', seg=40, rseg=14)
            cyl(0.14, 0.12, krom, (0, yy, 0.30), axis='X', bevel=0.02, segs=28)
        box((0.36, 0.72, 0.12), govde, (0, 0.04, 0.38), bevel=0.04)
        rb((0.44, 0.78, 0.44), govde, (0, -0.42, 0.64), r=0.16)
        rb((0.34, 0.64, 0.12), M('#3A2C2A', 0.55, 0.15), (0, -0.36, 0.92), r=0.05)
        rb((0.44, 0.14, 0.74), govde, (0, 0.46, 0.74), (-0.26, 0, 0), r=0.06)
        rb((0.22, 0.44, 0.10), govde, (0, 0.64, 0.56), r=0.05)
        cyl(0.04, 0.72, krom, (0, 0.56, 1.16), (-0.26, 0, 0), bevel=0.01, segs=20)
        cyl(0.028, 0.72, koyu, (0, 0.64, 1.50), axis='X', bevel=0.01, segs=20)
        for xx in (-0.34, 0.34):
            cyl(0.034, 0.12, M('#151517', 0.7, 0.0), (xx, 0.64, 1.50), axis='X', bevel=0.01, segs=20)
            capsule((xx * 0.7, 0.62, 1.52), (xx * 0.85, 0.58, 1.70), 0.012, krom)
            sph(0.05, krom, (xx * 0.85, 0.58, 1.72), scale=(1.0, 0.5, 0.8))
        rb((0.30, 0.16, 0.22), govde, (0, 0.66, 1.36), r=0.06)
        cyl(0.085, 0.05, isikli('#FFD9A0', 5.0), (0, 0.745, 1.36), axis='Y', bevel=0.01, segs=28)
        cyl(0.05, 0.04, isikli('#FF3A2A', 6.0), (0, -0.83, 0.72), axis='Y', bevel=0.005, segs=20)
        # far isigi yola dussun
        ld = bpy.data.lights.new("Am_far", 'SPOT')
        ld.energy = 120.0
        ld.color = (1.0, 0.92, 0.78)
        ld.spot_size = math.radians(55)
        ld.spot_blend = 0.6
        ld.shadow_soft_size = 0.05
        _MADE['lights'].append(ld)
        lo = bpy.data.objects.new("Am_far", ld)
        SC.collection.objects.link(lo)
        lo.parent = kok
        lo.location = (0, 0.80, 1.36)
        lo.rotation_euler = (math.pi / 2 - 0.22, 0, 0)
        EKSTRA.append(lo)
        # siparis kutusu (arka raf ustunde)
        box((0.40, 0.42, 0.04), koyu, (0, -0.62, 0.99), bevel=0.01)
        tur = M('#F07A1A', 0.32, 0.55)
        rb((0.52, 0.50, 0.48), tur, (0, -0.64, 1.25), r=0.06, sub=0)
        box((0.53, 0.51, 0.035), M('#B9530F', 0.4, 0.3), (0, -0.64, 1.40), bevel=0.01)
        box((0.53, 0.51, 0.07), M('#FFF1DA', 0.4, 0.3), (0, -0.64, 1.16), bevel=0.01)
        altin = metal('#F2C14E', 0.25)
        for xx in (-0.265, 0.265):
            cyl(0.11, 0.012, M('#FFF1DA', 0.35, 0.4), (xx, -0.64, 1.27), axis='X', bevel=0.003, segs=28)
            prism([(math.cos(a) * 0.065, math.sin(a) * 0.065) for a in [math.radians(d) for d in range(0, 181, 15)]], 0.012, altin,
                  loc=(xx + (0.008 if xx > 0 else -0.008), -0.64, 1.245), rot=(0, 0, math.pi / 2), bevel=0.0)
        # yan sehpa
        capsule((0.16, -0.10, 0.30), (0.30, -0.02, 0.02), 0.02, krom)
    finally:
        ROOT = None


def termal_canta(kok):
    """Kaldirimda duran sirt cantasi (termal): turuncu govde, kapak, askilar, ustunde siparis fisi."""
    global ROOT
    ROOT = kok
    try:
        tur = M('#F07A1A', 0.32, 0.55)
        rb((0.52, 0.38, 0.56), tur, (0, 0, 0.28), r=0.07)
        box((0.53, 0.39, 0.04), M('#B9530F', 0.4, 0.3), (0, 0, 0.47), bevel=0.01)
        box((0.53, 0.39, 0.07), M('#FFF1DA', 0.4, 0.3), (0, 0, 0.20), bevel=0.01)
        koyu = M('#2B2730', 0.6, 0.1)
        for xx in (-0.13, 0.13):
            box((0.06, 0.03, 0.46), koyu, (xx, 0.205, 0.28), bevel=0.01)
        box((0.16, 0.22, 0.006), M('paper', 0.6, 0.1), (0.04, -0.02, 0.565), (0, 0, 0.3), bevel=0.0)
        torus(0.08, 0.018, koyu, (0, 0, 0.58), axis='X')
    finally:
        ROOT = None


def kafe(x, y):
    beyaz = M('#EDE6DA', 0.4, 0.4)
    koyu = M('#2A2A2E', 0.4, 0.3)
    z0 = 0.18
    cyl(0.40, 0.04, beyaz, (x, y, z0 + 0.74), bevel=0.01, segs=32)
    cyl(0.03, 0.72, koyu, (x, y, z0 + 0.37), bevel=0.0, segs=12)
    cyl(0.22, 0.03, koyu, (x, y, z0 + 0.015), bevel=0.0, segs=24)
    cyl(0.05, 0.09, M('#F4F0E8', 0.3, 0.5), (x + 0.12, y - 0.05, z0 + 0.805), bevel=0.01, segs=20)
    for dy in (-0.62, 0.62):
        box((0.42, 0.42, 0.04), M('#B0442E', 0.5, 0.2), (x, y + dy, z0 + 0.46), bevel=0.01)
        box((0.42, 0.04, 0.42), M('#B0442E', 0.5, 0.2), (x, y + dy * 1.32, z0 + 0.68), bevel=0.01)
        for ox in (-0.18, 0.18):
            for oy in (-0.18, 0.18):
                cyl(0.015, 0.46, koyu, (x + ox, y + dy + oy, z0 + 0.23), bevel=0.0, segs=8)


def saksi(x, y, rnd):
    cyl(0.32, 0.55, M('#6E5A4E', 0.8, 0.05), (x, y, 0.18 + 0.27), bevel=0.02, segs=24)
    yesil = M(rnd.choice(['#3F6B3A', '#4C7A3F', '#35603A']), 0.8, 0.05)
    for _ in range(4):
        sph(rnd.uniform(0.22, 0.32), yesil, (x + rnd.uniform(-0.15, 0.15), y + rnd.uniform(-0.15, 0.15), 0.85 + rnd.uniform(0, 0.25)))


def gok(world):
    """Gokyuzu: ufukta turuncu, yukari dogru pembe, mor ve koyu lacivert (Generated koordinatinin Z'si)."""
    nt = world.node_tree
    bg = nt.nodes.get("Background")
    if bg is None:
        return
    try:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ay = nt.nodes.new("ShaderNodeSeparateXYZ")
        cr = _rampa(nt, [(0.0, '#FF9C5A'), (0.07, '#F2787A'), (0.20, '#8A5E9E'), (0.45, '#33305E'), (1.0, '#14163A')])
        nt.links.new(tc.outputs["Generated"], ay.inputs[0])
        nt.links.new(ay.outputs["Z"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], bg.inputs["Color"])
    except Exception as e:
        log("gokyuzu gecisi kurulamadi (duz renk):", e)
        bg.inputs[0].default_value = (*hx('#5A4C8C'), 1)
    bg.inputs[1].default_value = 1.0 * AYAR['gok_isik']


def arka_ciz(cam, cd):
    rnd = random.Random(int(AYAR['tohum']))
    # zemin: asfalt, kaldirimlar, bordurler, serit
    box((8.0, 170.0, 0.1), gurultu_mat("asfalt", '#26282D', '#383A40', 0.35, 0.28, 0.72), (0, 70.0, -0.05), bevel=0.0)
    kaldirim = tugla_mat('#8E8A86', '#7E7A77', '#5C5957', eksen='XY', olcek=1.2, puruz=0.8)
    for s in (-1, 1):
        box((3.2, 170.0, 0.18), kaldirim, (s * 5.6, 70.0, 0.09), bevel=0.0)
        box((0.20, 170.0, 0.20), M('#9C9893', 0.7, 0.1), (s * 4.05, 70.0, 0.10), bevel=0.02, seg=2)
    serit = M('#E6DFC6', 0.55, 0.1)
    y = -16.0
    while y < 74.0:
        box((0.14, 2.4, 0.012), serit, (0, y, 0.006), bevel=0.0)
        y += 5.5
    # iki yanda binalar
    tabelalar = list(TABELALAR)
    rnd.shuffle(tabelalar)
    ti = 0
    for s in (-1, 1):
        y = -20.0 if s < 0 else -19.0
        while y < 72.0:
            g = rnd.uniform(7.5, 11.0)
            kat = rnd.randint(2, 4)
            bina(s, y, min(g, 75.0 - y), kat, rnd, tabelalar[ti % len(tabelalar)], y < 40.0)
            ti += 1
            y += g
    karsi_binalar(rnd)
    for yy in (-4.0, 12.0, 28.0, 44.0, 60.0):
        lamba(-4.55, yy, -1)
        lamba(4.55, yy + 8.0, 1)
    # on plan: scooter (solda), canta ve kafe (sagda), saksilar
    scooter(bos_nesne("Am_scooter", (-2.35, -8.6, 0.0), (0.0, 0.0, -2.05)))
    termal_canta(bos_nesne("Am_termal", (4.85, -6.6, 0.18), (0.0, 0.0, 0.55)))
    kafe(5.75, -2.2)
    saksi(-6.4, -5.0, rnd)
    saksi(6.4, 3.5, rnd)
    saksi(-6.3, 9.0, rnd)
    # isik: alcak aksam gunesi (sagdan, sokagin ucundan; ust katlar ve sol cepheler altin), cok hafif on dolgu
    gd = bpy.data.lights.new("Am_gunes", 'SUN')
    gd.energy = 3.2 * AYAR['gunes_isik']
    gd.color = (1.0, 0.62, 0.36)
    try:
        gd.angle = math.radians(1.5)
    except Exception:
        pass
    _MADE['lights'].append(gd)
    go = bpy.data.objects.new("Am_gunes", gd)
    SC.collection.objects.link(go)
    go.rotation_euler = Vector((-0.55, -1.0, -0.40)).normalized().to_track_quat('-Z', 'Y').to_euler()
    EKSTRA.append(go)
    alan_isik("Am_dolgu", (1.0, -22.0, 6.0), (0.0, 0.0, 1.0), 900, 8.0, (0.70, 0.76, 1.0))
    # kamera: goz hizasinda, sokagin ortasindan biraz sagda, ufka bakar
    cd.type = 'PERSP'
    cd.sensor_fit = 'HORIZONTAL'
    cd.lens = AYAR['lens']
    cd.shift_x = cd.shift_y = 0.0
    cd.clip_start = 0.1
    cd.clip_end = 500.0
    cam.location = (0.9, -17.0, 1.65)
    look_at(cam, (0.0, 60.0, 4.0))


# ------------------------------------------------------------------ sahne ve cizim
def ciz(yol, px_x, px_y, ornek):
    r = SC.render
    r.resolution_x = px_x
    r.resolution_y = px_y
    SC.cycles.samples = ornek
    r.filepath = yol
    bpy.ops.render.render(write_still=True, scene=SC.name)
    mb = os.path.getsize(yol) / 1048576.0 if os.path.exists(yol) else 0.0
    log("yazildi %s (%dx%d, %.1f MB)" % (yol, px_x, px_y, mb) + ("  UYARI: 10 MB'tan buyuk" if mb > 10 else ""))


def sahneyi_bosalt(cam):
    """Kamera disindaki her seyi siler (bir cizimden digerine)."""
    global ROOT
    for o in list(SC.collection.objects):
        if o is cam:
            continue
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
                elif isinstance(d, bpy.types.Light):
                    bpy.data.lights.remove(d)
        except Exception:
            pass
    OBJS.clear()
    EKSTRA.clear()
    YAZILAR.clear()
    ROOT = None


def gorunum(adlar):
    for vt in adlar:
        try:
            SC.view_settings.view_transform = vt
            break
        except Exception:
            pass
    try:
        SC.view_settings.look = 'None'
    except Exception:
        pass


def ana():
    global SC, ROOT
    ayar_oku()
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(CIKTI, exist_ok=True)
    secim = set(s.strip() for s in os.environ.get("KURYE_HUD_SADECE", "").split(",") if s.strip())

    def istendi(ad):
        return not secim or ad in secim

    log("blender", bpy.app.version_string, "ayar", AYAR, "secim", sorted(secim))
    win = bpy.context.window
    prev = win.scene if win else None
    SC = bpy.data.scenes.new("AnaMenu_tmp")
    if win:
        win.scene = SC
    world = bpy.data.worlds.new("AnaMenu_World")
    cam = None
    try:
        try:
            world.use_nodes = True
        except Exception:
            pass
        SC.world = world
        bg = world.node_tree.nodes.get("Background")
        cd = bpy.data.cameras.new("AnaMenu_Cam")
        cd.sensor_width = 36
        _MADE['cameras'].append(cd)
        cam = bpy.data.objects.new("AnaMenu_Cam", cd)
        SC.collection.objects.link(cam)
        SC.camera = cam
        r = SC.render
        r.engine = 'CYCLES'
        r.resolution_percentage = 100
        r.image_settings.file_format = 'PNG'
        try:
            r.image_settings.compression = int(AYAR['png_sikistirma'])
        except Exception:
            pass
        try:
            SC.cycles.use_denoising = True
        except Exception:
            pass
        try:
            SC.cycles.max_bounces = 6
        except Exception:
            pass
        try:
            prefs = bpy.context.preferences.addons['cycles'].preferences
            if prefs.compute_device_type and prefs.compute_device_type != 'NONE':
                SC.cycles.device = 'GPU'
        except Exception as e:
            log("gpu:", e)

        # (a) logo: saydam, dik kamera, stüdyo isigi
        if istendi("logo"):
            t1 = time.time()
            try:
                r.film_transparent = True
                r.image_settings.color_mode = 'RGBA'
                gorunum(('Khronos PBR Neutral', 'Standard'))
                SC.view_settings.exposure = AYAR['logo_pozlama']
                if bg:
                    bg.inputs[0].default_value = (0.85, 0.82, 0.92, 1)
                    bg.inputs[1].default_value = 0.35
                logo_ciz()
                logo_isiklari()
                px, py = logo_kamera(cam, cd)
                ciz(os.path.join(CIKTI, "logo.png"), px, py, int(AYAR['ornek_logo']))
                log("ok logo %d nesne %.1fs" % (len(OBJS), time.time() - t1))
            except Exception:
                log("HATA logo\n" + traceback.format_exc())
            sahneyi_bosalt(cam)

        # (b) arka plan: opak, perspektif, aksamustu
        if istendi("arka"):
            t1 = time.time()
            try:
                r.film_transparent = False
                r.image_settings.color_mode = 'RGB'
                gorunum(('AgX', 'Filmic', 'Standard'))
                SC.view_settings.exposure = AYAR['arka_pozlama']
                gok(world)
                arka_ciz(cam, cd)
                ciz(os.path.join(CIKTI, "arka.png"), int(AYAR['arka_gen']), int(AYAR['arka_yuk']), int(AYAR['ornek_arka']))
                log("ok arka %d nesne %.1fs" % (len(OBJS), time.time() - t1))
            except Exception:
                log("HATA arka\n" + traceback.format_exc())
            sahneyi_bosalt(cam)
    finally:
        try:
            if win:
                win.scene = prev
        except Exception as e:
            log("sahne geri:", e)
        try:
            sahneyi_bosalt(None)
        except Exception as e:
            log("temizlik:", e)
        for tur, liste in (('materials', _MADE['materials']), ('lights', _MADE['lights']), ('cameras', _MADE['cameras'])):
            for d in liste:
                try:
                    getattr(bpy.data, tur).remove(d)
                except Exception:
                    pass
        try:
            bpy.data.scenes.remove(SC)
            bpy.data.worlds.remove(world)
        except Exception as e:
            log("temizlik:", e)
        log("ANA MENU BITTI ->", CIKTI)


try:
    ana()
except Exception:
    log("FATAL\n" + traceback.format_exc())
    raise
