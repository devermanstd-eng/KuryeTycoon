# -*- coding: utf-8 -*-
"""Order Please (Kurye Tycoon) - giris (ana menu) ekraninin gorselleri (u192).
Unity: Kurye Tycoon > Blender > Ana menu gorsellerini uret (Editor/BlenderCalistir.cs). Blender arka planda (-b) calisir;
Text Editor'den de olur. Sahne yardimcilari ve malzemeler hud_simgeler.py'den (box, cyl, sph, prism, torus, rb, dome, M...),
yaklasim rozet_kutusu.py ile ayni: her sey onceden render edilir, oyunda gercek zamanli 3D yok; UiAnaMenu.cs PNG'leri gosterir.
Harici doku yok: butun malzemeler procedural (tugla, siva, islak asfalt, parke kaldirim, kumas, gokyuzu gecisi).

Ciktilar (Resources/UI/AnaMenu/):
  logo.png   saydam 3D logo: "ORDER" ve "PLEASE!" kalin, sicak renkli kabartma harfler (koyu murekkep kenar ve golge katmani),
             sol ustte servis zili (cin sesi cizgileriyle), sag ustte harflerin arkasindan cikan siparis fisi, sag altta
             turuncu teslimat cantasi. Genislik AYAR['logo_px'], yukseklik nesnelerin kapladigi alana gore (~2.2:1).
  arka.png   2048x1152 opak sahne (Unity'nin ice aktarma siniri 2048): yagmur sonrasi aksamustu sehir sokagi. Iki yanda
             vitrinleri ve pencereleri isikli dukkanlar (kumas tenteler, neon tabelalar: oyundaki parodi markalar), sokak
             lambalari ve sokagin ustunde ampul dizileri, solda on planda park etmis kurye scooter'i (arkasinda siparis kutusu),
             sagda kaldirimda teslimat cantasi ve kafe masalari. Ortada (dugmelerin yeri) sokagin ucu sisin icinde: sakin ve
             hafif karanlik; ustte mor-turuncu gokyuzu. Ayrintilar (b) bolumunun basinda.
  arka_bulanik.png  1024x576: arka.png'nin iyice bulanik ve karartilmis hali; Kayitlar ve Ayarlar ekranlarinin arka plani.
Ham render ~/FoxCourier/hud_icons_final/ana_menu/arka_ham.png'ye yazilir; arka.png ve arka_bulanik.png ondan uretilir
(son_islem: parlama + kose karartma, numpy ile; Blender'in derleyicisine bagli degil).
Ayar: ~/FoxCourier/hud_icons_final/ana_menu/cfg.json (AYAR anahtarlari; ornek: {"ornek_arka": 64, "arka_pozlama": 0.3}).
  Sik kullanilanlar: arka_pozlama (genel parlaklik), sis (0 = sis yok, hizli), islaklik (0..1 su birikintisi), diyafram
  (0 = alan derinligi yok; kucuk sayi = daha bulanik arka plan), parlama (0 = yok), lamba_isik / vitrin_isik / neon_isik /
  gunes_isik / gok_isik (carpan), gorunus (AgX gorunusu), ornek_arka (ornek sayisi), bulanik_parlaklik.
Yalniz biri: KURYE_HUD_SADECE=logo | arka | son   (son: yeniden render etmeden arka_ham.png'den arka.png + arka_bulanik.png;
  parlama / kose karartma / bulaniklik ayarini denemek icin saniyeler surer).
u192b: vitrin ve pencereler dusuk isimali sicak gecis + raflar (patlamiyor), tabelada yalniz oyunun kendi dukkan adlari, canta harflerin disinda.
u196: sahne bastan (gercekci modeller, islak zemin, sis, alan derinligi, parlama); 2048x1152; arka_bulanik.png eklendi.
u247: KURYE_LOGO=tema (Unity: Kurye Tycoon > Blender > Logoyu uret (temali harfler)): yalniz TEMALI logo cizilir, saniyeler-dakika:
  Resources/UI/AnaMenu/logo_tema.png (normal) ve Resources/UI/AnaMenuToon/logo.png (ayni tasarimin toon hali). O = hamburger,
  P = konum ignesi, A = pizza dilimi, S = yol, ! = ketcap sisesi; u249: D = doner, ORDER'in E'si = siparis fisi, L = patates
  kizartmasi; ORDER krem-beyaz, murekkep kenar ve golge yariya indi. Ayrinti "(a2) temali logo" bolumunde. logo.png'ye dokunmaz.
u250: temali logoda mor murekkep kenar / golge katmani yok (harfin kendi koyusundan sig derinlik + ince notr kontur + yumusak
  golge), A delikli, PLEASE'in E'leri sandvic ve sis, ORDER'in R'leri bisiklet ve koli; harfler cfg "tema_harf" ile secilir.
Eksenler: x saga, z yukari, kamera -Y'den +Y'ye bakar (sokak +Y yonunde uzanir).
"""
import os
import shutil

_kok = os.environ.get("KURYE_TYCOON_KOK", "")
_hud = os.path.join(_kok, "Tools", "Blender", "hud_simgeler.py") if _kok else "hud_simgeler.py"
HUD_SIMGE_KUTUPHANE = True
exec(open(_hud, encoding="utf-8").read())
import random

OUT_DIR = os.path.join(os.path.expanduser("~"), "FoxCourier", "hud_icons_final", "ana_menu")
CIKTI = os.path.join(_kok, "Resources", "UI", "AnaMenu") if _kok else OUT_DIR

AYAR = dict(logo_px=1400, ornek_logo=96, logo_pozlama=0.0, logo_isik=1.0,
            arka_gen=2048, arka_yuk=1152, ornek_arka=192, arka_pozlama=-0.25, lens=28.0,
            lamba_isik=1.0, vitrin_isik=1.0, neon_isik=1.0, gunes_isik=1.0, gok_isik=1.0, tohum=7, png_sikistirma=100,
            # u196
            sis=0.005,              # sis yogunlugu (1/m); 0 = yok
            islaklik=0.5,           # 0..1: asfalttaki su birikintilerinin kapladigi alan
            diyafram=0.8,           # f sayisi (28 mm'de arka plan ancak cok acik diyaframda bulaniklasir); 0 = alan derinligi yok
            odak=0.0,               # odak uzakligi (m); 0 = on plandaki scooter
            gorunus='AgX - Medium High Contrast',
            parlama=0.55,           # render sonrasi isik halesi (0 = yok)
            kose_karartma=0.22,
            bulanik_yaricap=0.014,  # arka_bulanik.png: kutu bulanikligi yaricapi / genislik (uc gecis)
            bulanik_parlaklik=0.60)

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


def logo_kamera(cam, cd, pay=0.18, adim=500):
    """Dik (ortografik) kamera, hafif sag ustten: harflerin kalinligi ve golge katmani gorunur. Kare nesnelere gore kirpilir.
    pay: kenar boslugu (satir birimi); adim: nesne basina olculen en cok nokta (temali logo: kucuk pay, sik olcum)."""
    yon = Vector((-0.10, 1.0, -0.14)).normalized()    # kameranin baktigi yon (kamera onde, hafif sagda ve yukarida)
    sag = yon.cross(Vector((0, 0, 1))).normalized()
    yuk = sag.cross(yon).normalized()
    pts = noktalar(list(OBJS), adim)
    xs = [p.dot(sag) for p in pts]
    ys = [p.dot(yuk) for p in pts]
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


# ------------------------------------------------------------------ (a2) temali logo (KURYE_LOGO=tema)
# u247: "ORDER PLEASE!" harflerinin bir kismi oyunun dunyasindan nesnelere doner (okunabilirlik once: 12 isaretten 5'i temali,
# digerleri ayni kalin harfler). Ayni iki satir, ayni egim, ayni koyu murekkep kenar + golge katmani, ayni isik ve kamera.
#   ORDER'in O'su  : hamburger (susamli ust ekmek, marul, peynir, kofte, alt ekmek); ortasinda harfin deligi
#   PLEASE'in P'si : harita konum ignesi (yuvarlak bas = P'nin gobegi, sivrilen sap = P'nin bacagi), deligin cevresinde krem halka
#   A              : pizza dilimi (ustte uc, altta kabuk; kabuktan alinan isirik A'nin iki bacagini verir; sucuk = A'nin gozu)
#   S              : virajli yol (arduvaz asfalt, krem kenar cizgileri, sari kesikli orta serit)
#   !              : bas asagi ketcap sisesi (krem kapak, etiket) ve altinda damla (unlemin noktasi)
# u249 (kullanici: "ORDER beyaz olsun, harflerin disi cok kalin, S / ! / P daha kaliteli; D doner olabilir"):
#   ORDER krem-beyaz (#FFF8EC; toon'da golgeleri lavanta-gri), murekkep kenar ve golge katmani ~yariya indi;
#   P, S, ! yeniden cizildi (puruzsuz egriler, esit aralikli ornekleme); yeni temali harfler:
#   ORDER'in D'si  : doner (katmanli et, dalgali kizarmis dis kenar, sirtta celik sis)
#   ORDER'in E'si  : siparis fisi (krem-beyaz kagit, kollarin uclari yirtik, ince yazi cizgileri)
#   PLEASE'in L'si : patates kizartmasi (kirmizi kutu + tepsi = L, kutudan tasan altin cubuklar)
# Her harf ayri nesnedir: duz harfler tek karakterlik yazi egrisi (kutusu olculur), temali harfler ayni kutuya (ayni taban
# cizgisi, ayni buyuk harf yuksekligi H) cizilen 2B konturlardan egri "plaka"lar (doldurulmus egri + extrude + bevel: yazi
# harfleriyle ayni kenar yuvarlakligi). Konturlar GORUNEN olcudedir: plaka bevel kadar iceri kaydirilir, bevel geri sisirir.
# Murekkep kenar: yazi harflerinde egrinin 'offset'i (eskisi gibi), plakalarda ayni miktarda disari kaydirilmis kontur.
# Ciktilar (yalniz logo cizilir; arka plan sahnesi kurulmaz):
#   Resources/UI/AnaMenu/logo_tema.png   normal (eski logonun isigi ve malzemeleri), saydam, AYAR['logo_px'] genislik
#   Resources/UI/AnaMenuToon/logo.png    ayni sahnenin TOON hali: RENK cizimi (her malzeme kendi duz rengini yayar) x ISIK
#                                        cizimi (hepsi mat beyaz, tek sert gunes) -> numpy ile sert kademeler (koyu golge / orta /
#                                        aydinlik / ince parlak kenar), golgeler notr (u250; once lacivert-mor); yansima yok.
#                                        Ara cizimler OUT_DIR/logo_toon_renk.png ve logo_toon_isik.png.
# u250 (kullanici: "harflerin disi hala kalin morumsu, istemiyorum; E'ler turuncu olmasin; A'nin ortasi delik olsun; R icin de bir
#   sey bul, P ve L'ye alternatif oner"):
#   - koyu mor murekkep kenar ve arkadaki mor golge (extrude) katmani KALDIRILDI. Yerine: her harfin arkasinda kendi renginin
#     koyusundan sig bir derinlik (sag alta kayan birkac ince kopya: 3B kalinlik gibi gorunur) + cizimden sonra numpy ile cok
#     ince notr koyu kahve kontur (tema_kontur, <= 0.008 satir birimi) ve yumusak, notr, dusuk opaklikta gölge (tema_golge_*).
#   - toon kademeleri notr: golge / orta kademe rengin kendi koyusu (lacivert-mor degil), beyaz yuzeyler sicak griye iner.
#   - harf secimi cfg ile: AYAR['tema_harf'] = {"R1": "scooter", "E2": "sandvic", ...} (yuva -> secenek adi ya da kodu, ör. "R2").
#     Yuvalar: ORDER = O R1 D E1 R2, PLEASE! = P L E2 A S E3 !. Secenekler LT_SECENEK'te (her harfte "duz" = yazi tipi harfi).
# u251 (kullanici: "S bir tik kotu durdu, alternatif ne olabilir"; "L, E ve P icin de yeni ve alakali seyler oner"):
#   S secenekleri: S1 yol (sicak, sade; varsayilan), S2 sosis, S3 kivrik (curly fry), S4 sos (ketcap), S5 pretzel, S6 kablo
#   (sarj kablosu), S7 yol_eski (eski gri yol), S8 duz. Yeni: P5 kesici, P6 canta, P7 tava; L5 scooter, L6 baget, L7 fis;
#   E5 koli, E6 pizza, E7 sushi (E secenekleri E1 / E2 / E3 yuvalarinin hepsinde secilebilir). Varsayilan secim degismedi.
# u252 (kullanici secti: S2 sosis, P5 kesici, L7 fis; E ve R icin yeni secenek istedi):
#   - varsayilan secim: S sosis, P kesici, L fis (once yol / igne / patates). ORDER ve A, ! degismedi; E2 / E3 sandvic + sis.
#   - E8 telefon, E9 tabela, E10 cikolata, E11 dondurma, E12 para, E13 catal (pecete), E14 burger (yandan), E15 waffle.
#   - R4 canta, R5 igne, R6 rulo (fis rulosu), R7 sos (hardal + ketcap), R8 kurabiye, R9 bisiklet, R10 koli.
# Eski logo (logo.png) bu kipte yazilmaz; KURYE_LOGO verilmezse bu bolumun hicbir satiri calismaz.
LOGO_TEMA = os.environ.get("KURYE_LOGO", "").strip().lower() == "tema"
AYAR_TEMA = dict(
    tema_aralik=0.05,                   # harfler arasi gorunen bosluk (satir birimi; u249: 0.07 -> 0.05, murekkep inceldi)
    tema_susler=False,                  # zil, siparis fisi ve teslimat cantasi (u248: kapali, yalniz "ORDER PLEASE!" yazisi)
    tema_pay=0.16,                      # kadrajin kenar payi (satir birimi; u250: 0.06 -> 0.16, yumusak golge sigsin); sonra kirpilir
    tema_satir_bosluk=0.22,             # u250: ORDER ile PLEASE! arasi (satir birimi; 0.16 -> 0.22: egik satirlarin sag ucu degmesin)
    tema_kirp_pay=4,                    # saydam kenar kirpildiktan sonra birakilan bosluk (piksel; kenar yumusatmasi kesilmesin)
    tema_harf={},                       # u250: harf secimi (bos = LT_SECIM_VARSAYILAN); ör. {"R1": "kask", "P": "lolipop"}
    tema_derinlik=(0.026, -0.040),      # u250: derinlik katmaninin ekranda sag-alta kaymasi (satir birimi; (0, 0) = yok)
    tema_derinlik_ton=0.58,             # derinlik rengi = harfin rengi x bu
    tema_derinlik_adim=4,               # derinlik kac ince kopyadan (kesintisiz gorunsun)
    tema_kontur=0.008,                  # cizimden sonra harflerin disina ince notr kontur (satir birimi; 0 = yok)
    tema_kontur_renk='#2A1F18',
    tema_golge=(0.030, -0.055),         # yumusak golgenin kaymasi (satir birimi; x saga, y yukari)
    tema_golge_yaricap=0.050,           # golgenin yumusakligi (satir birimi)
    tema_golge_opak=0.30,               # golgenin opakligi (0 = yok)
    tema_golge_renk='#1E1713',
    toon_ornek=64,                      # toon cizimlerinin ornek sayisi
    toon_gunes=1.5,                     # isik cizimindeki gunesin gucu (kademe esikleri on yuzun parlakligina gore: mutlak deger onemsiz)
    toon_gunes_yon=(0.45, 0.80, -0.55),  # isigin gittigi yon: sol ust onden (x saga, y kameradan uzaga, z yukari)
    toon_gunes_aci=0.8,                 # gunesin aci capi (derece; kucuk = sert golge)
    toon_ortam=0.10,                    # isik cizimindeki ortam isigi
    toon_esik=(0.38, 0.82, 1.16),       # kademe sinirlari, on yuzun (kameraya bakan duz yuz) isigina oranla: koyu | orta | aydinlik | parlak
    toon_gecis=0.03,                    # kademe sinirinin yari genisligi (ayni oran; kucuk = keskin)
    # u250: golge kademeleri notr (rengin kendi koyusu; eskisi lacivert-mor (0.30, 0.33, 0.62) / (0.68, 0.70, 0.94))
    toon_golge=(0.58, 0.54, 0.52),      # koyu golge kademesi: renk x bu
    toon_orta=(0.82, 0.80, 0.79),       # orta kademe
    toon_acik=(1.0, 1.0, 1.0),          # aydinlik kademe: rengin kendisi
    toon_parlak=0.22,                   # parlak kenar kademesi: rengin beyaza yaklasma payi (0 = kademe yok)
    toon_doygunluk=1.10,                # renklerin doygunlugu (1 = aynen)
    toon_taban=(0.030, 0.026, 0.022),   # en koyu renk (u250: notr koyu; eskisi koyu lacivert)
    toon_golge_renk='#1E1713',          # saydam piksellerin rengi (kenar sacagi olmasin)
    # beyaz/krem yuzeyler (ORDER, krem halka, etiket, yol cizgileri) golgede siyaha degil sicak acik griye iner:
    # RENK ciziminde en dusuk kanali toon_beyaz_esik'ten parlak olan pikseller bu iki kademeyi kullanir (arasi yumusak gecis)
    toon_beyaz_esik=(0.78, 0.88),
    toon_beyaz_golge='#C4BBB0',         # u250: eskisi '#A7A3CC' (lavanta)
    toon_beyaz_orta='#E4DDD3')          # u250: eskisi '#D8D5EC'
if LOGO_TEMA:
    AYAR.update(AYAR_TEMA)
LT = dict(der=[], s=1.0)     # der: derinlik katmani cizilecek plakalar (dis, delikler, kok, satir olcegi, malzeme)
LT_YUZ = (math.pi / 2, 0.0, 0.0)
LT_ON, LT_BEVEL = 0.125, 0.035   # yazi harflerinin on yuz derinligi (extrude 0.09 + bevel 0.035) ve kenar yuvarlakligi
LT_DER_Y, LT_DER_KAL = 0.03, 0.012   # u250: derinlik kopyalarinin ilkinin derinligi (harfin on yuzunun cok arkasinda) / kalinligi


# ---- 2B kontur yardimcilari (bpy'siz; noktalar (x, z))
def _alan2(p):
    n = len(p)
    return 0.5 * sum(p[i][0] * p[(i + 1) % n][1] - p[(i + 1) % n][0] * p[i][1] for i in range(n))


def _tekil(pts):
    """Art arda ayni noktalari atar (kapali kontur: son nokta ilkiyle ayniysa o da)."""
    cik = []
    for p in pts:
        q = (float(p[0]), float(p[1]))
        if not cik or math.hypot(q[0] - cik[-1][0], q[1] - cik[-1][1]) > 1e-5:
            cik.append(q)
    if len(cik) > 1 and math.hypot(cik[0][0] - cik[-1][0], cik[0][1] - cik[-1][1]) <= 1e-5:
        cik.pop()
    return cik


def _temizle(pts, eps=0.003, donus=120.0):
    """Egriye gitmeden once kapali konturu temizler: eps'ten kisa kenarlari birlestirir, donusu 'donus' dereceden keskin
    noktalari (geri donen mikro zikzaklar) atar; degisiklik kalmayana kadar tekrarlar. Neden: Blender 2B egri bevel'i her
    noktada kenari 1 / cos(donus / 2) kadar disari iter (sinirsiz); _kaydir'in kucuk yaricapli koselerde biraktigi
    0.001'lik zikzaklar (160-180 derece donus) bevel'i 10-15 kat uzatip harfin disina sivri dikenler cikariyordu
    (ketcap sisesindeki beyaz "X", P'nin sol ustteki ucgeni ve kaybolan bacagi)."""
    p = _tekil(pts)
    for _ in range(40):
        if len(p) <= 3:
            break
        n0 = len(p)
        q = [p[0]]
        for a in p[1:]:
            if math.hypot(a[0] - q[-1][0], a[1] - q[-1][1]) >= eps:
                q.append(a)
        while len(q) > 3 and math.hypot(q[0][0] - q[-1][0], q[0][1] - q[-1][1]) < eps:
            q.pop()
        p = q
        if len(p) <= 3:
            break
        sil = set()
        m = len(p)
        for i in range(m):
            if (i - 1) % m in sil:          # komsu ikiliden yalniz biri atilir (once ilki), digeri bir sonraki turda bakilir
                continue
            a, b, c = p[i - 1], p[i], p[(i + 1) % m]
            ux, uy, vx, vy = b[0] - a[0], b[1] - a[1], c[0] - b[0], c[1] - b[1]
            lu, lv = math.hypot(ux, uy), math.hypot(vx, vy)
            if lu < 1e-12 or lv < 1e-12:
                sil.add(i)
                continue
            if math.degrees(math.acos(max(-1.0, min(1.0, (ux * vx + uy * vy) / (lu * lv))))) > donus:
                sil.add(i)
        if sil and m - len(sil) >= 3:
            p = [b for i, b in enumerate(p) if i not in sil]
        if len(p) == n0 and not sil:
            break
    return p


def _yay(cx, cy, rx, ry, a0, a1, n=None):
    """Elips yayi (derece; a0'dan a1'e, uclar dahil)."""
    n = n or max(4, int(abs(a1 - a0) / 6.0))
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


def _daire(cx, cy, r, n=48):
    return _yay(cx, cy, r, r, 0.0, 360.0, n)[:-1]


def _ayna(pts, cx):
    """Konturun x = cx dogrusuna gore aynasi (kose yaricaplari korunur)."""
    return [(2.0 * cx - p[0],) + tuple(p[1:]) for p in reversed(pts)]


def _kose(pts, n=7):
    """Kapali cokgen; (x, z, r) verilen koseler yuvarlatilir (r: koseden tegete uzaklik; komsu kenarin en cok %45'i)."""
    cik = []
    m = len(pts)
    for i, p in enumerate(pts):
        r = p[2] if len(p) > 2 else 0.0
        if r <= 0.0:
            cik.append((p[0], p[1]))
            continue
        a, b = pts[i - 1], pts[(i + 1) % m]
        ax, ay, bx, by = a[0] - p[0], a[1] - p[1], b[0] - p[0], b[1] - p[1]
        la, lb = math.hypot(ax, ay), math.hypot(bx, by)
        if la < 1e-9 or lb < 1e-9:
            cik.append((p[0], p[1]))
            continue
        t = min(r, 0.45 * la, 0.45 * lb)
        p0 = (p[0] + ax / la * t, p[1] + ay / la * t)
        p2 = (p[0] + bx / lb * t, p[1] + by / lb * t)
        for k in range(n + 1):
            s = k / n
            cik.append(((1 - s) ** 2 * p0[0] + 2 * s * (1 - s) * p[0] + s * s * p2[0],
                        (1 - s) ** 2 * p0[1] + 2 * s * (1 - s) * p[1] + s * s * p2[1]))
    return _tekil(cik)


def _sik(pts, adim=0.02):
    """Kapali konturun uzun kenarlarina ara noktalar ekler (kenar boyu en cok adim)."""
    cik = []
    n = len(pts)
    for i, a in enumerate(pts):
        b = pts[(i + 1) % n]
        k = max(1, int(math.ceil(math.hypot(b[0] - a[0], b[1] - a[1]) / adim)))
        for j in range(k):
            cik.append((a[0] + (b[0] - a[0]) * j / k, a[1] + (b[1] - a[1]) * j / k))
    return cik


def _kaydir(pts, d):
    """Kapali konturu d kadar disari (d < 0: iceri) kaydirir: kose noktasi iki komsu kenarin kaydirilmis hallerinin kesisimine
    gider (sivri koselerde en cok 2 x d); asil kontura |d|'den yakin dusen noktalar atilir (dar yerlerde ilmek kalmaz;
    kontur once siklastirilir ki atilan kose noktalarinin yerini duz kenarin komsu noktalari tutsun).
    Sigmayan (tamamen yok olan) kontur icin bos liste."""
    import numpy as np
    p = _tekil(pts)
    if len(p) < 3:
        return []
    if abs(d) < 1e-9:
        return p
    p = _sik(p)
    yon = 1.0 if _alan2(p) > 0 else -1.0
    P = np.array(p, dtype=np.float64)
    E = np.roll(P, -1, axis=0) - P                       # kenar i: p[i] -> p[i + 1]
    L = np.maximum(np.hypot(E[:, 0], E[:, 1]), 1e-12)
    N = np.stack([E[:, 1], -E[:, 0]], axis=1) / L[:, None] * yon   # disari bakan kenar normalleri
    N0 = np.roll(N, 1, axis=0)                           # noktadan onceki kenarin normali
    k = np.maximum(1.0 + (N0 * N).sum(axis=1), 0.5)
    Q = P + (N0 + N) / k[:, None] * d
    ab2 = np.maximum((E ** 2).sum(axis=1), 1e-18)
    AQ = Q[:, None, :] - P[None, :, :]
    t = np.clip((AQ * E[None, :, :]).sum(axis=2) / ab2[None, :], 0.0, 1.0)
    D = AQ - t[:, :, None] * E[None, :, :]
    uz = np.sqrt((D ** 2).sum(axis=2)).min(axis=1)
    cik = [(float(q[0]), float(q[1])) for q, u in zip(Q, uz) if u >= abs(d) * 0.97 - 1e-6]
    cik = _tekil(cik)
    return cik if len(cik) >= 3 else []


def _yol_kaydir(yol, d):
    """Acik yolu soluna (d > 0) ya da sagina kaydirir."""
    cik = []
    n = len(yol)
    for i, (x, y) in enumerate(yol):
        a, b = yol[max(0, i - 1)], yol[min(n - 1, i + 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        l = math.hypot(tx, ty) or 1.0
        cik.append((x - ty / l * d, y + tx / l * d))
    return cik


def _serit(yol, yg):
    """Acik yolun cevresinde yari genisligi yg olan serit (kapali kontur, uclar duz)."""
    return _yol_kaydir(yol, yg) + _yol_kaydir(yol, -yg)[::-1]


def _yol_boyu(yol):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(yol, yol[1:]))


def _yol_parca(yol, s0, s1):
    """Yolun s0..s1 (yol boyunca uzaklik) arasindaki parcasi."""
    cik = []
    s = 0.0
    for a, b in zip(yol, yol[1:]):
        l = math.hypot(b[0] - a[0], b[1] - a[1])
        if l < 1e-9:
            continue
        for hedef in (s0, s1):
            if s <= hedef <= s + l:
                u = (hedef - s) / l
                cik.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u))
        if s0 < s + l < s1:
            cik.append((b[0], b[1]))
        s += l
    return _tekil(cik) if len(cik) > 1 else cik


def _donustur(x0, zb, H):
    """Harf kutusu birimlerinden (0..genislik, 0..1; 1 = buyuk harf yuksekligi) satir birimine."""
    def f(pts):
        cik = []
        for p in pts:
            q = (x0 + p[0] * H, zb + p[1] * H)
            cik.append(q + (p[2] * H,) if len(p) > 2 else q)
        return cik
    return f


# ---- egri plakalar
def _egri(konturlar, mat, kal, bevel=0.0, y=0.0, ad="Lt_plaka", dx=0.0, dz=0.0):
    """Doldurulmus 2B egri (yazi harfleri gibi: XY'de cizilir, LT_YUZ ile XZ'ye kalkar, +Z'si kameraya bakar).
    konturlar: [(noktalar, delik_mi), ...]; kal: iki yana extrude; bevel: kenar yuvarlakligi (disari sisirir)."""
    cv = bpy.data.curves.new(ad, 'CURVE')
    cv.dimensions = '2D'
    try:
        cv.fill_mode = 'BOTH'
    except Exception:
        pass
    cv.extrude = max(0.0, kal)
    if bevel > 0:
        cv.bevel_depth = bevel
        cv.bevel_resolution = 5
    for pts, delik in konturlar:
        p = _temizle(pts)
        if len(p) < 3:
            continue
        if (_alan2(p) > 0) == bool(delik):     # dis kontur saat yonunun tersine, delik saat yonunde
            p = p[::-1]
        sp = cv.splines.new('POLY')
        sp.points.add(len(p) - 1)
        for i, (x, z) in enumerate(p):
            sp.points[i].co = (x, z, 0.0, 1.0)
        sp.use_cyclic_u = True
    cv.materials.append(mat)
    YAZILAR.append(cv)
    ob = bpy.data.objects.new(ad, cv)
    SC.collection.objects.link(ob)
    ob.location = (dx, y, dz)
    ob.rotation_euler = LT_YUZ
    if ROOT is not None:
        ob.parent = ROOT
    try:
        ks = ob.modifiers.new("Kes", 'EDGE_SPLIT')    # sivri koselerde yan yuzun golgelendirmesi yayilmasin
        ks.split_angle = math.radians(40.0)
    except Exception:
        pass
    OBJS.append(ob)
    return ob


def plaka(dis, mat, delik=(), on=LT_ON, bevel=LT_BEVEL, y=0.0, kenar=True, ad="Lt_plaka"):
    """Gorunen konturu dis (ve delikleri delik) olan kabartma plaka; on yuzu y - on'da (kameraya dogru), kalinligi y'ye gore
    simetrik. kenar: derinlik katmanina girer (u250; once murekkep kenar ve golge katmani)."""
    d0 = _kose(dis)
    h0 = [_kose(h) for h in delik]
    if kenar:
        LT['der'].append((d0, h0, ROOT, LT['s'], mat))
    ic = _kaydir(d0, -bevel)
    # u253: bevel ince parcaya gore buyukse ic kontur cokup 2-4 noktaya iner; Blender bevel'i o noktalarda 170 derecelik donusle
    # harfin disina uzun dikenler cikariyordu (bisiklet R'sinin catali ve selesi). Ic kontur dis alaninin %15'inden kucukse ya da
    # 8 noktadan azsa bevel yarilanir (en cok 4 kez).
    a0 = abs(_alan2(d0)) or 1e-9
    for _ in range(4):
        icp = _temizle(ic) if len(ic) >= 3 else []
        if len(icp) >= 8 and abs(_alan2(icp)) >= 0.15 * a0:
            break
        bevel *= 0.5
        ic = _kaydir(d0, -bevel)
    if len(ic) < 3:
        log("UYARI logo tema: plaka bevel'e sigmadi, atlandi:", ad)
        return None
    kont = [(ic, False)]
    for h in h0:
        hh = _kaydir(h, bevel)
        if len(hh) >= 3:
            kont.append((hh, True))
    return _egri(kont, mat, on - bevel, bevel, y, ad)


def ustluk(dis, mat, taban=LT_ON, kal=0.02, bevel=0.008, delik=()):
    """Bir plakanin on yuzune (derinligi taban) oturan ince kabartma: kal kadar disari cikar. Derinlik katmani yok."""
    return plaka(dis, mat, delik, on=kal, bevel=bevel, y=-taban, kenar=False, ad="Lt_ustluk")


def _mat_hex(mat, yedek='#808080'):
    """M() ile yapilmis malzemenin '#rrggbb' rengi (derinlik katmani icin)."""
    for k, v in _MATS.items():
        if v is mat:
            return PAL.get(k[0], k[0]) if str(PAL.get(k[0], k[0])).startswith('#') else yedek
    return yedek


def _derinlik_adimlari(s):
    """Derinlik kopyalarinin (dx, y, dz) yerleri, kok biriminde (s: satirin olcegi). Ilk kopya kaymasiz degil: 1/n'den baslar."""
    dx, dz = (float(v) for v in AYAR['tema_derinlik'][:2])
    n = max(1, int(AYAR['tema_derinlik_adim']))
    if abs(dx) + abs(dz) < 1e-6:
        return []
    return [(dx * i / n / s, (LT_DER_Y + 0.004 * i) / s, dz * i / n / s) for i in range(1, n + 1)]


def _derinlik_katmani():
    """u250: plakalarin arkasinda kendi renklerinin koyusundan sig derinlik (eski koyu mor murekkep + golge katmaninin yerine)."""
    global ROOT
    k = float(AYAR['tema_derinlik_ton'])
    for dis, delikler, kok, s, mat in LT['der']:
        koyu = M(ton(_mat_hex(mat), k), 0.6, 0.1)
        kont = [(dis, False)] + [(h, True) for h in delikler if len(h) >= 3 and abs(_alan2(h)) > 1e-4]
        ROOT = kok
        try:
            for dx, y, dz in _derinlik_adimlari(s):
                _egri(kont, koyu, LT_DER_KAL / s, 0.0, y, "Lt_derinlik", dx=dx, dz=dz)
        finally:
            ROOT = None


# ---- temali harfler. Hepsi: (x0, zb, H) -> harf kutusunun sol alt kosesi ve buyuk harf yuksekligi (satir birimi).
# Icerideki olculer harf kutusu biriminde (yukseklik 1); derinlikler (on, bevel, kal) satir biriminde.
def harf_burger(x0, zb, H):
    """O: hamburger. Genislik 1.10. Ortadaki elips harfin deligi (alt ekmege ve ust ekmege centik acar, aradaki katmanlari ikiye boler)."""
    T = _donustur(x0, zb, H)
    cx, cy, rx, ry = 0.55, 0.43, 0.2125, 0.27        # u248: delik %25 buyudu (0.17, 0.215): 3D'de O daha iyi okunsun
    ekmek = M('bun', 0.38, 0.35)
    kofte = M('#8A4A24', 0.55, 0.15)
    peynir = M('#FFC531', 0.30, 0.45)
    marul = M('#4CC257', 0.40, 0.30)
    susam = M('#FFE8BD', 0.45, 0.20)

    def ta(v):       # deligin sag kenarinin v yuksekligindeki acisi
        return math.degrees(math.asin(max(-1.0, min(1.0, (v - cy) / ry))))

    def dy(a0, a1):
        return _yay(cx, cy, rx, ry, a0, a1)

    def bant_sol(v0, v1, xd, r):     # deligin solunda kalan yatay bant
        return [(xd, v0, r)] + dy(180.0 - ta(v0), 180.0 - ta(v1)) + [(xd, v1, r)]

    def ikili(sol, mat, on, bevel):
        for parca in (sol, _ayna(sol, cx)):
            plaka(T(parca), mat, on=on, bevel=bevel)

    # alt ekmek
    plaka(T([(0.06, 0.0, 0.13), (1.04, 0.0, 0.13), (1.07, 0.24, 0.04)] + dy(ta(0.24), -180.0 - ta(0.24)) + [(0.03, 0.24, 0.04)]),
          ekmek, on=0.125, bevel=0.05)
    # kofte, peynir
    ikili(bant_sol(0.24, 0.41, 0.0, 0.07), kofte, 0.140, 0.035)
    ikili(bant_sol(0.385, 0.48, 0.01, 0.03), peynir, 0.150, 0.012)
    # marul: alt kenari dalgali, iki yandan tasar
    v0, v1, xd = 0.47, 0.585, -0.02
    xs = cx - rx * math.sqrt(max(0.0, 1.0 - ((v0 - cy) / ry) ** 2))
    dalga = [(xd + 0.04 + (xs - xd - 0.04) * i / 30.0, v0 + 0.028 * math.sin(i / 30.0 * math.pi * 5.0)) for i in range(31)]
    ikili([(xd, v0 + 0.04, 0.03)] + dalga + dy(180.0 - ta(v0), 180.0 - ta(v1)) + [(xd, v1, 0.035)], marul, 0.160, 0.016)
    # ust ekmek (kubbe) ve susamlar
    plaka(T([(0.03, 0.56, 0.05)] + dy(180.0 - ta(0.56), ta(0.56)) + [(1.07, 0.56, 0.05)] + _yay(0.55, 0.56, 0.52, 0.44, 8.0, 172.0)),
          ekmek, on=0.130, bevel=0.06)
    for u, v, aci in ((0.20, 0.67, -18.0), (0.31, 0.80, 22.0), (0.45, 0.89, -8.0), (0.63, 0.90, 14.0), (0.79, 0.81, -24.0),
                      (0.90, 0.67, 16.0), (0.55, 0.76, 4.0)):
        sph(1.0, susam, (x0 + u * H, -0.131, zb + v * H), scale=(0.036 * H, 0.014, 0.018 * H), rot=(0.0, math.radians(aci), 0.0))
    # peynirin kofteye sarkan uclari
    for ucgen in ([(0.13, 0.405, 0.02), (0.23, 0.285, 0.035), (0.33, 0.405, 0.02)], [(0.78, 0.405, 0.02), (0.86, 0.31, 0.03), (0.94, 0.405, 0.02)]):
        ustluk(T(ucgen), peynir, taban=0.140, kal=0.014, bevel=0.006)


# ---- u249: kaliteli egriler icin ek yardimcilar (harf kutusu biriminde)
def _elips(cx, cy, rx, ry, aci=0.0, n=40):
    """Kapali elips (aci: derece, saat yonunun tersine dondurulmus)."""
    c, s = math.cos(math.radians(aci)), math.sin(math.radians(aci))
    cik = []
    for i in range(n):
        t = 2.0 * math.pi * i / n
        x, y = rx * math.cos(t), ry * math.sin(t)
        cik.append((cx + x * c - y * s, cy + x * s + y * c))
    return cik


def _super_yay(cx, cy, rx, ry, a0, a1, us=2.0, n=None):
    """Super elips yayi (us = 2: elips; buyudukce dolgun, koseli). Acilar derece, uclar dahil."""
    n = n or max(8, int(abs(a1 - a0) / 2.0))
    cik = []
    for i in range(n + 1):
        t = math.radians(a0 + (a1 - a0) * i / n)
        c, s = math.cos(t), math.sin(t)
        cik.append((cx + rx * math.copysign(abs(c) ** (2.0 / us), c), cy + ry * math.copysign(abs(s) ** (2.0 / us), s)))
    return cik


def _yeniden(yol, adim):
    """Acik yolu yay uzunluguna gore esit aralikli noktalarla yeniden orneklendirir (uclar korunur)."""
    yol = _tekil(yol) if len(yol) > 2 else list(yol)
    boy = _yol_boyu(yol)
    n = max(2, int(math.ceil(boy / adim)))
    cik, s, i, acc = [], 0.0, 0, 0.0
    for k in range(n + 1):
        hedef = boy * k / n
        while i < len(yol) - 2 and acc + math.hypot(yol[i + 1][0] - yol[i][0], yol[i + 1][1] - yol[i][1]) < hedef:
            acc += math.hypot(yol[i + 1][0] - yol[i][0], yol[i + 1][1] - yol[i][1])
            i += 1
        a, b = yol[i], yol[i + 1]
        l = math.hypot(b[0] - a[0], b[1] - a[1]) or 1e-12
        u = max(0.0, min(1.0, (hedef - acc) / l))
        cik.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u))
    return cik


def _kapsul(yol, w, n=10):
    """Acik yolun cevresinde yari genisligi w olan, uclari yarim daire serit (kapali kontur)."""
    if len(yol) < 2:
        return []
    sol, sag = _yol_kaydir(yol, w), _yol_kaydir(yol, -w)

    def uc(p, q, a0):           # p ucunda, q'dan p'ye bakan yonde yarim daire (soldan saga)
        t = math.degrees(math.atan2(p[1] - q[1], p[0] - q[0]))
        return [(p[0] + w * math.cos(math.radians(t + a0 - 180.0 * k / n)), p[1] + w * math.sin(math.radians(t + a0 - 180.0 * k / n)))
                for k in range(1, n)]
    return sol + uc(yol[-1], yol[-2], 90.0) + sag[::-1] + uc(yol[0], yol[1], 90.0)


def _cizgi(a, b, w, n=10):
    """Iki nokta arasinda yuvarlak uclu cubuk."""
    return _kapsul([a, ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0), b], w, n)


def harf_igne(x0, zb, H):
    """P: harita konum ignesi (u249: yeniden). Genislik 0.88. Yuvarlak bas = P'nin gobegi (ortada beyaz halka icinde delik);
    sap basin sol altindan P'nin bacagi gibi asagi iner, tabanda ince sivri uca daralir. Bas ustunde ince parlama yayi."""
    T = _donustur(x0, zb, H)
    kirmizi = M('#F2493F', 0.28, 0.6)
    parlak = M('#FF8F7E', 0.30, 0.5)
    krem = M('#FFF8EC', 0.40, 0.30)
    cx, cy, R = 0.50, 0.625, 0.375                   # bas: ust 1.0, sol 0.125, sag 0.875
    xs = 0.125                                        # sapin sol kenari (basin en solu; dikey iner)
    ux, uz = 0.215, 0.0                               # sivri uc
    # sapin sag kenari: bastaki 250 derecelik noktadan uca, hafif iceri bombeli egri; sol kenar dikey iner, altta uca kivrilir
    a_sag = 250.0
    p_sag = (cx + R * math.cos(math.radians(a_sag)), cy + R * math.sin(math.radians(a_sag)))

    def bez(p0, k, p1, n=28, bas=1):
        return [((1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * k[0] + t * t * p1[0], (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * k[1] + t * t * p1[1])
                for t in (i / float(n) for i in range(bas, n))]
    sag_kenar = bez(p_sag, (0.335, 0.085), (ux, uz))
    sol_kenar = bez((ux, uz), (xs, 0.07), (xs, 0.36)) + [(xs, 0.36)] + [(xs, 0.36 + (cy - 0.36) * i / 8.0) for i in range(1, 8)]
    # sira: basin solu (180 derece) -> bas cevresi saat yonunde (ust, sag, alt) -> sag kenar boyunca uca -> sol kenar boyunca yukari;
    # uc hafif yuvarlatilir (bevel'de diken olmasin)
    dis = _kose(_yay(cx, cy, R, R, 180.0, a_sag - 360.0, 150) + sag_kenar + [(ux, uz, 0.018)] + sol_kenar, 10)
    delik = _daire(cx, cy, 0.135, 64)
    plaka(T(dis), kirmizi, delik=[T(delik)])
    ustluk(T(_daire(cx, cy, 0.215, 72)), krem, kal=0.016, delik=[T(delik)])
    # parlama: basin sol ustunde ince yay
    yay = _yay(cx, cy, 0.30, 0.30, 112.0, 158.0, 24)
    ustluk(T(_kapsul(yay, 0.024)), parlak, kal=0.010, bevel=0.004)


def _pizza_delik(cx):
    """u250: A'nin gozu: gercek delik (yuvarlak koseli ucgen; kenarlari dilimin kenarlarina paralel, bacaklar ~0.21 kalin)."""
    return [(cx, 0.685, 0.035), (cx + 0.13, 0.395, 0.04), (cx - 0.13, 0.395, 0.04)]


def harf_pizza(x0, zb, H, halka=False):
    """A: pizza dilimi. Genislik 1.06. Uc yukarida, kabuk altta; kabuktan alinan isirik A'nin bacak arasi.
    u250: A'nin gozu sucuk degil gercek delik (kullanici: "A'nin ortasi delik olsa daha iyi"); halka: deligin cevresinde sucuk halkasi."""
    T = _donustur(x0, zb, H)
    cx = 0.53
    peynir = M('#FFB52E', 0.32, 0.45)
    kabuk = M('#E39A4C', 0.42, 0.30)
    sucuk = M('#D8382E', 0.35, 0.40)
    yesil = M('#3FA34D', 0.45, 0.20)
    ix, iy = 0.16, 0.21                               # isirigin yari eksenleri
    delik = _pizza_delik(cx)
    plaka(T([(0.0, 0.0, 0.07)] + _yay(cx, 0.0, ix, iy, 180.0, 0.0) + [(1.06, 0.0, 0.07), (0.60, 1.0, 0.05), (0.46, 1.0, 0.05)]), peynir,
          delik=[T(delik)])
    # kabuk: alt bant (isirigin iki yaninda), govdeden kabarik
    vk = 0.17
    tk = math.degrees(math.asin(vk / iy))
    sol = [(0.0, 0.0, 0.07)] + _yay(cx, 0.0, ix, iy, 180.0, 180.0 - tk) + [(0.46 * vk, vk, 0.03)]
    for parca in (sol, _ayna(sol, cx)):
        plaka(T(parca), kabuk, on=0.150, bevel=0.045)
    if halka:
        dk = _kose(delik)
        ustluk(T(_kaydir(dk, 0.048)), sucuk, kal=0.020, bevel=0.008, delik=[T(dk)])
        sucuklar = ((cx, 0.835, 0.05), (0.26, 0.285, 0.05), (0.80, 0.285, 0.05))
    else:
        sucuklar = ((cx, 0.825, 0.055), (0.27, 0.29, 0.058), (0.79, 0.29, 0.058), (0.35, 0.53, 0.042), (0.71, 0.53, 0.042))
    for u, v, r in sucuklar:
        ustluk(T(_daire(u, v, r, 40)), sucuk, kal=0.022, bevel=0.010)
    for u, v in ((cx, 0.30), (0.20, 0.215), (0.86, 0.215), (cx - 0.04, 0.73), (cx + 0.05, 0.92)):
        ustluk(T(_daire(u, v, 0.024, 20)), yesil, kal=0.014, bevel=0.006)


def harf_pizza_halka(x0, zb, H):
    """A (secenek): delikli pizza dilimi, deligin cevresinde sucuk halkasi."""
    harf_pizza(x0, zb, H, halka=True)


def harf_koni(x0, zb, H):
    """A (secenek): trafik konisi. Genislik 1.06. Turuncu koni A'nin govdesi (ucgen delik + bacak arasi kemer), iki beyaz
    yansitici bant, altta koyu gri taban plakasi (A'nin ayaklari)."""
    T = _donustur(x0, zb, H)
    cx = 0.53
    turuncu = M('#FF7A1F', 0.30, 0.45)
    beyaz = M('#FFF8EC', 0.30, 0.45)
    taban = M('#4A4550', 0.55, 0.20)
    z0, xl0, xr0, xl1, xr1 = 0.085, 0.075, 0.985, 0.465, 0.595

    def xl(z):
        return xl0 + (xl1 - xl0) * (z - z0) / (1.0 - z0)

    def xr(z):
        return xr0 - (xr0 - xr1) * (z - z0) / (1.0 - z0)
    plaka(T(_kose([(-0.01, 0.0, 0.03), (1.07, 0.0, 0.03), (1.07, 0.10, 0.03), (-0.01, 0.10, 0.03)])), taban, on=0.150, bevel=0.025)
    govde = [(xl0, z0, 0.02)] + _yay(cx, z0, 0.15, 0.165, 180.0, 0.0) + [(xr0, z0, 0.02), (xr1, 1.0, 0.06), (xl1, 1.0, 0.06)]
    plaka(T(govde), turuncu, delik=[T(_pizza_delik(cx))])
    for b0, b1 in ((0.70, 0.80), (0.27, 0.365)):
        e = 0.03
        ustluk(T(_kose([(xl(b0) + e, b0, 0.01), (xr(b0) - e, b0, 0.01), (xr(b1) - e, b1, 0.01), (xl(b1) + e, b1, 0.01)])), beyaz,
               kal=0.012, bevel=0.004)


def harf_yol(x0, zb, H):
    """S: virajli yol (u249: yeniden). Genislik 0.90. Orta cizgi: ust duz -> sol donus (cember) -> capraz omurga (iki cembere ic
    teget) -> sag donus -> alt duz; esit aralikla yeniden orneklenir (egri puruzsuz, serit her yerde ayni genislikte).
    Katmanlar: acik gri bordur (plaka, yolun kenari) | asfalt (ustluk, hafif ton yamalari) | ince beyaz kenar cizgileri |
    bordur derzleri | sari kesikli orta serit (yay uzunluguna gore esit aralik, uclarda tam cizgi + esit pay, yuvarlak uclu)."""
    T = _donustur(x0, zb, H)
    bordur = M('#CFCBC6', 0.60, 0.10)          # u250: lavanta degil notr acik gri (dis kenar mor gorunmesin)
    derz = M('#A29D97', 0.70, 0.05)
    asfalt = M('#4A4F5C', 0.62, 0.10)
    yama = (M('#555A68', 0.70, 0.05), M('#42464F', 0.70, 0.05))
    beyaz = M('#FFF8EC', 0.40, 0.30)
    sari = M('#FFC531', 0.30, 0.45)
    gen, yg, R = 0.90, 0.110, 0.178                   # genislik, seridin yari genisligi (bordur dahil), donus yaricapi (orta cizgi)
    bw = 0.030                                        # bordurun gorunen genisligi
    xl, xr = yg + R, gen - yg - R
    c1, c2 = (xl, 1.0 - yg - R), (xr, yg + R)
    dx, dz = c2[0] - c1[0], c2[1] - c1[1]
    D = math.hypot(dx, dz)
    a = math.degrees(math.atan2(dz, dx) - math.acos(min(1.0, 2.0 * R / D))) % 360.0     # sol cemberden ayrilis acisi
    if a < 90.0:
        a += 360.0
    b = a - 180.0                                      # sag cembere giris acisi (ayni teget)
    yol = ([(0.80, 1.0 - yg), (xl, 1.0 - yg)] + _yay(c1[0], c1[1], R, R, 90.0, a, 160) +
           _yay(c2[0], c2[1], R, R, b, -90.0, 160) + [(xr, yg), (0.10, yg)])
    yol = _yeniden(T(_tekil(yol)), 0.008 * H)
    boy = _yol_boyu(yol)
    plaka(_serit(yol, yg * H), bordur, bevel=0.022)
    # asfalt: bordurun icinde, uclarda bordur kadar kisa
    ic = _yol_parca(yol, 0.012 * H, boy - 0.012 * H)
    ustluk(_serit(ic, (yg - bw) * H), asfalt, kal=0.006, bevel=0.004)
    # bordur derzleri: iki kenarda esit aralikli kisa enine cizgiler
    for s in [boy * (k + 0.5) / 22.0 for k in range(22)]:
        parca = _yol_parca(yol, s - 0.008 * H, s + 0.008 * H)
        if len(parca) < 2:
            continue
        for yan in (1.0, -1.0):
            orta = _yol_kaydir(parca, yan * (yg - bw / 2.0 - 0.004) * H)
            ustluk(_serit(orta, (bw / 2.0 - 0.004) * H), derz, kal=0.004, bevel=0.0015)
    # asfaltta ton yamalari (tohumlu, cizgilerin arasinda)
    rnd = random.Random(249)
    for k in range(9):
        s = boy * (k + 0.5) / 9.0 + rnd.uniform(-0.04, 0.04) * H
        parca = _yol_parca(yol, max(0.0, s - 0.01 * H), min(boy, s + 0.01 * H))
        if len(parca) < 2:
            continue
        yan = (1.0 if k % 2 else -1.0) * rnd.uniform(0.030, 0.040) * H
        m = _yol_kaydir(parca, yan)[len(parca) // 2]
        t = math.degrees(math.atan2(parca[-1][1] - parca[0][1], parca[-1][0] - parca[0][0]))
        ustluk(_elips(m[0], m[1], rnd.uniform(0.020, 0.032) * H, rnd.uniform(0.009, 0.013) * H, t, 24),
               yama[k % 2], kal=0.008, bevel=0.002)
    # beyaz kenar cizgileri
    for yan in (1.0, -1.0):
        ustluk(_serit(_yol_kaydir(ic, yan * (yg - bw - 0.020) * H), 0.0075 * H), beyaz, kal=0.011, bevel=0.0025)
    # sari kesikli orta serit: uclarda esit pay, butun cizgiler tam boy
    cizgi, ara0, pay = 0.070 * H, 0.048 * H, 0.050 * H
    kul = boy - 2.0 * pay
    adet = max(2, int(round((kul + ara0) / (cizgi + ara0))))
    ara = (kul - adet * cizgi) / (adet - 1)
    for k in range(adet):
        s = pay + k * (cizgi + ara)
        parca = _yol_parca(yol, s + 0.012 * H, s + cizgi - 0.012 * H)   # yuvarlak uclar cizgi boyuna dahil
        if len(parca) > 1:
            ustluk(_kapsul(parca, 0.012 * H), sari, kal=0.012, bevel=0.003)


# ---- u251: S secenekleri (kullanici: "S harfi bir tik kotu durdu gibi, ona alternatif ne olabilir"). Eski yol (harf_yol,
# simdi 'yol_eski') gri ve kalabalikti, sicak paletten kopuk duruyordu. Yenilerin hepsi ayni S omurgasini (orta cizgi)
# kullanir: ust uc -> ust kavis -> sol kavis -> capraz omurga -> sag kavis -> alt kavis -> alt uc; parcali kubik Bezier, esit
# aralikla yeniden orneklenir (puruzsuz, her yerde ayni serit genisligi). Kavislerin ic yaricapi seridin yari genisliginden
# buyuk tutulur (ic kenar kivrilip dugum yapmasin). Boru gibi seceneklerde orta cizginin cevresine yuvarlak uclu serit cekilir.
LT_S_GEN = 0.76          # yeni S seceneklerinin genisligi (harf kutusu birimi)


def _bez_zincir(dug, n=40):
    """Dugumlerden gecen parcali kubik Bezier (acik yol). dug: [(x, z, aci derece, gelen kol, giden kol), ...]."""
    cik = []
    for i in range(len(dug) - 1):
        x0, z0, a0, _, l0 = dug[i]
        x3, z3, a3, l3, _ = dug[i + 1]
        x1, z1 = x0 + l0 * math.cos(math.radians(a0)), z0 + l0 * math.sin(math.radians(a0))
        x2, z2 = x3 - l3 * math.cos(math.radians(a3)), z3 - l3 * math.sin(math.radians(a3))
        for k in range(0 if i == 0 else 1, n + 1):
            t = k / float(n)
            u = 1.0 - t
            cik.append((u ** 3 * x0 + 3 * u * u * t * x1 + 3 * u * t * t * x2 + t ** 3 * x3,
                        u ** 3 * z0 + 3 * u * u * t * z1 + 3 * u * t * t * z2 + t ** 3 * z3))
    return cik


def _s_omurga(w, gen=LT_S_GEN, ust_aci=30.0, alt_aci=210.0, orta=0.515, egim=-28.0):
    """S'nin orta cizgisi (harf kutusu biriminde, ust uctan alt uca). w: seridin yari genisligi (kavislerin dis kenari kutuya
    degsin diye orta cizgi w kadar iceride). Ust kavis (merkez cx, z1) saat yonunun tersine, alt kavis saat yonunde dolanir;
    ust_aci / alt_aci: uclarin kavis uzerindeki acisi (derece; buyudukce uc kisalir). orta: omurganin harf ortasindaki
    yuksekligi (biraz yukarida: alt kavis bir tik buyuk, S'nin dengesi). egim: omurganin gecis acisi (derece; capraz)."""
    xl, xr = w + 0.004, gen - w - 0.004
    zt, zb = 1.0 - w - 0.004, w + 0.004
    cx = (xl + xr) / 2.0
    rx = cx - xl
    z1, ry1 = (zt + orta) / 2.0, (zt - orta) / 2.0
    z2, ry2 = (orta + zb) / 2.0, (orta - zb) / 2.0
    k = 0.5523                                        # ceyrek yay icin Bezier kol orani

    def uc(cz, ry, aci, saat):
        """Kavis uzerindeki uc noktasi, gidis yonu (ucun yolu: uctan kavise) ve kol boyu."""
        t = math.radians(aci)
        x, z = cx + rx * math.cos(t), cz + ry * math.sin(t)
        if saat:
            tx, tz = rx * math.sin(t), -ry * math.cos(t)
        else:
            tx, tz = -rx * math.sin(t), ry * math.cos(t)
        return x, z, math.degrees(math.atan2(tz, tx))
    ax, az, aa = uc(z1, ry1, ust_aci, False)
    gx, gz, ga = uc(z2, ry2, alt_aci, True)
    f_ust = 4.0 / 3.0 * math.tan(math.radians((90.0 - ust_aci) / 4.0))     # kismi yay kolu (yaricapa oranla)
    f_alt = 4.0 / 3.0 * math.tan(math.radians((270.0 - alt_aci) / 4.0))
    r_ort = math.hypot(rx, (ry1 + ry2) / 2.0) / math.sqrt(2.0)
    dug = [(ax, az, aa, 0.0, f_ust * r_ort),
           (cx, zt, 180.0, f_ust * r_ort, k * rx),
           (xl, z1, 270.0, k * ry1, k * ry1 * 1.05),
           (cx, orta, egim, k * rx * 1.08, k * rx * 1.08),
           (xr, z2, 270.0, k * ry2 * 1.05, k * ry2),
           (cx, zb, 180.0, k * rx, f_alt * r_ort),
           (gx, gz, ga, f_alt * r_ort, 0.0)]
    return _yeniden(_bez_zincir(dug, 48), 0.006)


def _yol_nokta(yol, s):
    """Acik yolun s uzakligindaki noktasi ve birim teget yonu: (x, z, tx, tz)."""
    acc = 0.0
    for a, b in zip(yol, yol[1:]):
        l = math.hypot(b[0] - a[0], b[1] - a[1])
        if l < 1e-12:
            continue
        if acc + l >= s:
            u = max(0.0, (s - acc) / l)
            return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, (b[0] - a[0]) / l, (b[1] - a[1]) / l
        acc += l
    a, b = yol[-2], yol[-1]
    l = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
    return b[0], b[1], (b[0] - a[0]) / l, (b[1] - a[1]) / l


def _boru(yol, w, n=12):
    """Acik yolun cevresinde yari genisligi w olan yuvarlak uclu serit (kapali kontur). w sayi ya da f(t) (t: 0..1 yol boyunca)."""
    if len(yol) < 2:
        return []
    if not callable(w):
        return _kapsul(yol, w, n)
    boy = _yol_boyu(yol) or 1.0
    s, ws = 0.0, []
    for i, p in enumerate(yol):
        if i:
            s += math.hypot(p[0] - yol[i - 1][0], p[1] - yol[i - 1][1])
        ws.append(max(1e-4, w(s / boy)))
    sol, sag = [], []
    m = len(yol)
    for i, (x, z) in enumerate(yol):
        a, b = yol[max(0, i - 1)], yol[min(m - 1, i + 1)]
        tx, tz = b[0] - a[0], b[1] - a[1]
        l = math.hypot(tx, tz) or 1.0
        sol.append((x - tz / l * ws[i], z + tx / l * ws[i]))
        sag.append((x + tz / l * ws[i], z - tx / l * ws[i]))

    def kapak(p, q, r):          # p ucunda, q'dan p'ye bakan yonde yarim daire (soldan saga)
        t = math.degrees(math.atan2(p[1] - q[1], p[0] - q[0]))
        return [(p[0] + r * math.cos(math.radians(t + 90.0 - 180.0 * k / n)), p[1] + r * math.sin(math.radians(t + 90.0 - 180.0 * k / n)))
                for k in range(1, n)]
    return sol + kapak(yol[-1], yol[-2], ws[-1]) + sag[::-1] + kapak(yol[0], yol[1], ws[0])


def _parlak_seritler(yol, d, s0, s1, yon=(-0.55, 0.83), esik=0.45, en_kisa=0.05):
    """Borunun isik tarafinda (ekranda sol ust: yon) orta cizgiden d uzakliginda giden parlama seritleri: orta cizginin normali
    isiga yeterince bakan (|n . yon| > esik) yerlerde, isik tarafinda; parca listesi (her biri acik yol). s0..s1: yol araligi."""
    parcalar, cur = [], []
    yl = math.hypot(*yon)
    ux, uz = yon[0] / yl, yon[1] / yl
    s, adim = s0, 0.006
    while s <= s1:
        x, z, tx, tz = _yol_nokta(yol, s)
        nx, nz = -tz, tx
        c = nx * ux + nz * uz
        if abs(c) > esik:
            sg = 1.0 if c > 0 else -1.0
            if cur and cur[-1][2] != sg:
                parcalar.append(cur)
                cur = []
            cur.append((x + nx * sg * d, z + nz * sg * d, sg))
        elif cur:
            parcalar.append(cur)
            cur = []
        s += adim
    if cur:
        parcalar.append(cur)
    cik = []
    for p in parcalar:
        q = [(a, b) for a, b, _ in p]
        if len(q) > 2 and _yol_boyu(q) >= en_kisa:
            kes = min(0.02, _yol_boyu(q) * 0.15)
            q = _yol_parca(q, kes, _yol_boyu(q) - kes)
            if len(q) > 1:
                cik.append(q)
    return cik


def _damla(cx, cz, r, uc_boy, aci=90.0, n=48):
    """Gozyasi damlasi: yuvarlak gobek (merkez cx, cz; yaricap r), sivri ucu aci yonunde merkezden uc_boy uzakta (hafif yuvarlak)."""
    fi = math.degrees(math.acos(min(0.999, r / uc_boy)))
    ux, uz = cx + uc_boy * math.cos(math.radians(aci)), cz + uc_boy * math.sin(math.radians(aci))
    return _kose([(ux, uz, 0.02)] + _yay(cx, cz, r, r, aci + fi, aci + 360.0 - fi, n), 8)


def harf_s_yol(x0, zb, H):
    """S (u251, S1): virajli yol, sicak ve sade. Genislik 0.76. Tek parca sicak koyu asfalt (murdum-kahve, gri degil; bordur,
    derz ve yamalar yok), iki yanda tek ince krem kenar cizgisi, ortada sari kesikli serit; uclar duz kesik."""
    T = _donustur(x0, zb, H)
    asfalt = M('#5A4650', 0.62, 0.12)
    krem = M('#FFF1DA', 0.40, 0.30)
    sari = M('#FFC531', 0.30, 0.45)
    w = 0.122
    yol = _s_omurga(w, ust_aci=24.0, alt_aci=204.0)
    boy = _yol_boyu(yol)
    plaka(T(_serit(yol, w)), asfalt, bevel=0.026)
    ic = _yol_parca(yol, 0.03, boy - 0.03)
    for yan in (1.0, -1.0):
        ustluk(T(_serit(_yol_kaydir(ic, yan * (w - 0.040)), 0.010)), krem, kal=0.010, bevel=0.003)
    cizgi, ara0, pay = 0.075, 0.055, 0.045
    kul = boy - 2.0 * pay
    adet = max(2, int(round((kul + ara0) / (cizgi + ara0))))
    ara = (kul - adet * cizgi) / (adet - 1)
    for k in range(adet):
        s = pay + k * (cizgi + ara)
        parca = _yol_parca(yol, s + 0.015, s + cizgi - 0.015)
        if len(parca) > 1:
            ustluk(T(_kapsul(parca, 0.015)), sari, kal=0.012, bevel=0.004)


def harf_s_sosis(x0, zb, H):
    """S (u251, S2): kivrik sosis. Genislik 0.76. Parlak kizil-kahve sosis S'nin kendisi (uclari yuvarlak, iki ucta kucuk
    bogum), ust yuzde isik seritleri, boyunca dalgali hardal cizgisi."""
    T = _donustur(x0, zb, H)
    sosis = M('#C9502F', 0.30, 0.60)
    koyu = M('#8E3A1E', 0.45, 0.30)
    parlak = M('#F08A68', 0.25, 0.60)
    hardal = M('#FFD23A', 0.30, 0.45)
    w = 0.118
    yol = _s_omurga(w, ust_aci=34.0, alt_aci=214.0)
    boy = _yol_boyu(yol)
    # bogumlar: uclarin hemen disinda kucuk koyu dugum (sosisin arkasinda)
    for s, yon in ((0.0, -1.0), (boy, 1.0)):
        x, z, tx, tz = _yol_nokta(yol, s)
        plaka(T(_elips(x + tx * yon * (w + 0.008), z + tz * yon * (w + 0.008), 0.034, 0.026, math.degrees(math.atan2(tz, tx)), 28)),
              koyu, on=0.100, bevel=0.012, y=0.015)
    plaka(T(_boru(yol, w)), sosis, bevel=0.045)
    for p in _parlak_seritler(yol, 0.064, 0.06, boy - 0.06):
        ustluk(T(_kapsul(p, 0.015)), parlak, kal=0.008, bevel=0.003)
    # hardal: orta cizgi boyunca dalga (uclarda bos)
    s0, s1, dalga, genlik = 0.10, boy - 0.10, 0.15, 0.024
    hd = []
    s = s0
    while s <= s1:
        x, z, tx, tz = _yol_nokta(yol, s)
        d = genlik * math.sin((s - s0) / dalga * 2.0 * math.pi)
        hd.append((x - tz * d, z + tx * d))
        s += 0.004
    ustluk(T(_kapsul(_yeniden(hd, 0.004), 0.014)), hardal, kal=0.014, bevel=0.005)


def harf_s_kivrik(x0, zb, H):
    """S (u251, S3): kivrik patates (curly fry). Genislik 0.76. Altin sari sarmal: kenarlari sarmal sirtlari gibi hafif dalgali,
    uzerinde capraz koyu altin sarmal oluklari ve yanlarinda acik parlama, birkac kirmizi biber taneciği."""
    T = _donustur(x0, zb, H)
    altin = M('#F4B73F', 0.40, 0.35)
    oluk = M('#D98A2B', 0.50, 0.20)
    acik = M('#FFE08A', 0.35, 0.40)
    biber = M('#C8502E', 0.50, 0.20)
    w0 = 0.108
    yol = _s_omurga(w0 + 0.008, ust_aci=30.0, alt_aci=210.0)
    boy = _yol_boyu(yol)
    adim = 0.088                                       # sarmal adimi (yol boyunca)
    plaka(T(_boru(yol, lambda t: w0 * (1.0 + 0.075 * math.cos(t * boy / adim * 2.0 * math.pi)))), altin, bevel=0.035)
    s = adim * 0.5 + (boy - adim * int(boy / adim)) / 2.0
    while s < boy - 0.04:
        x, z, tx, tz = _yol_nokta(yol, s)
        nx, nz = -tz, tx
        e = 0.78 * w0
        a = (x + nx * e - tx * 0.040, z + nz * e - tz * 0.040)
        b = (x - nx * e + tx * 0.040, z - nz * e + tz * 0.040)
        ustluk(T(_cizgi(a, b, 0.0125)), oluk, kal=0.008, bevel=0.003)
        a2 = (a[0] + tx * 0.030 - nx * 0.01, a[1] + tz * 0.030 - nz * 0.01)
        b2 = (x - nx * 0.10 * w0 + tx * 0.022, z - nz * 0.10 * w0 + tz * 0.022)
        ustluk(T(_cizgi(a2, b2, 0.008)), acik, kal=0.006, bevel=0.002)
        s += adim
    rnd = random.Random(251)
    for k in range(6):
        x, z, tx, tz = _yol_nokta(yol, boy * (k + 0.6) / 6.4)
        d = rnd.uniform(-0.05, 0.05)
        ustluk(T(_elips(x - tz * d, z + tx * d, 0.010, 0.007, rnd.uniform(0, 180), 12)), biber, kal=0.007, bevel=0.002)


def harf_s_sos(x0, zb, H):
    """S (u251, S4): sikilmis ketcap cizgisi. Genislik 0.76. Parlak kirmizi sos S cizer: ust ucta incelen kuyruk, alt ucta
    tombul yuvarlak bitis; ust kolun ve omurganin altindan iki damla sarkar, ust ucun altinda serbest bir damla (sagdaki bosluk).
    Uzerinde beyaz-pembe parlama seritleri ve kucuk beyaz isik noktalari."""
    T = _donustur(x0, zb, H)
    sos = M('#E5322D', 0.15, 0.80)
    parlak = M('#FF9C8F', 0.20, 0.70)
    beyaz = M('#FFF4EE', 0.20, 0.70)
    w = 0.112
    yol = _s_omurga(w, ust_aci=36.0, alt_aci=212.0, orta=0.49)
    boy = _yol_boyu(yol)

    def gen(t):
        if t < 0.10:                                   # ust uc: hafif incelen kuyruk (0.70 w'den tam genislige)
            u = t / 0.10
            return w * (0.70 + 0.30 * (1.0 - (1.0 - u) ** 2))
        if t > 0.90:                                   # alt uc: tombul
            u = (t - 0.90) / 0.10
            return w * (1.0 + 0.10 * math.sin(u * math.pi * 0.5))
        return w * (1.0 + 0.025 * math.sin(t * 19.0))
    plaka(T(_boru(yol, gen)), sos, bevel=0.040)
    # sarkan damlalar: ust kolun alt kenarindan ust kavisin icindeki bosluga (x ~ 0.50) ve omurganin sol kisminin alt
    # kenarindan sol alttaki bosluga (x ~ 0.25)
    ornek = [(k * 0.005,) + _yol_nokta(yol, k * 0.005)[:2] for k in range(int(boy / 0.005))]
    s_ust = min((o for o in ornek if o[0] < 0.3 * boy and o[2] > 0.7), key=lambda o: abs(o[1] - 0.50))[0]
    s_orta = min((o for o in ornek if 0.25 * boy < o[0] < 0.6 * boy and o[2] < 0.62), key=lambda o: abs(o[1] - 0.25))[0]
    for s, uz in ((s_ust, 0.060), (s_orta, 0.070)):
        x, z, tx, tz = _yol_nokta(yol, s)
        alt = z - w / max(0.3, abs(tx))                  # kolun alt kenari (egik kolda biraz asagida)
        boyun = [(x - 0.045, alt + 0.03), (x - 0.030, alt - 0.012, 0.03), (x - 0.024, alt - uz + 0.02), (x + 0.024, alt - uz + 0.02),
                 (x + 0.030, alt - 0.012, 0.03), (x + 0.045, alt + 0.03)]
        plaka(T(_kose(boyun, 8)), sos, bevel=0.016)
        plaka(T(_daire(x, alt - uz, 0.040, 40)), sos, bevel=0.018)
        ustluk(T(_elips(x - 0.014, alt - uz + 0.012, 0.010, 0.015, -20.0, 16)), beyaz, kal=0.006, bevel=0.002)
    for p in _parlak_seritler(yol, 0.055, 0.20 * boy, boy - 0.05):
        ustluk(T(_kapsul(p, 0.014)), parlak, kal=0.008, bevel=0.003)
    for t in (0.33, 0.62, 0.86):
        x, z, tx, tz = _yol_nokta(yol, t * boy)
        nx, nz = -tz, tx
        sg = 1.0 if nx * -0.55 + nz * 0.83 > 0 else -1.0
        ustluk(T(_daire(x + nx * sg * 0.050 + tx * 0.05, z + nz * sg * 0.050 + tz * 0.05, 0.011, 16)), beyaz, taban=LT_ON + 0.008,
               kal=0.005, bevel=0.002)


def harf_s_pretzel(x0, zb, H):
    """S (u251, S5): pretzel S. Genislik 0.76. Parlak koyu kahve hamur S'nin kendisi (uclari yuvarlak), ortasinda pisirmede
    acilan acik kahve yarik (dalgali), uzerinde iri beyaz tuz taneleri; isik seridi."""
    T = _donustur(x0, zb, H)
    hamur = M('#9C4F22', 0.28, 0.60)
    yarik = M('#D99A55', 0.50, 0.20)
    parlak = M('#C87A45', 0.30, 0.50)
    tuz = M('#FFFDF8', 0.30, 0.40)
    w = 0.118
    yol = _s_omurga(w, ust_aci=32.0, alt_aci=212.0)
    boy = _yol_boyu(yol)
    plaka(T(_boru(yol, w)), hamur, bevel=0.045)
    for p in _parlak_seritler(yol, 0.066, 0.05, boy - 0.05):
        ustluk(T(_kapsul(p, 0.013)), parlak, kal=0.007, bevel=0.003)
    # yarik: orta cizgi boyunca pisirmede acilan acik kahve serit (uclara dogru incelir), iki parca
    for s0, s1 in ((0.08, 0.46), (0.54, 0.92)):
        ustluk(T(_boru(_yol_parca(yol, s0 * boy, s1 * boy), lambda t: 0.006 + 0.020 * math.sin(math.pi * min(1.0, max(0.0, t))))),
               yarik, kal=0.008, bevel=0.003)
    # tuz taneleri: yolu boyunca, iki yanda, rastgele donuk yuvarlak koseli dortgenler
    rnd = random.Random(2510)
    n = 11
    for k in range(n):
        s = boy * (k + 0.5) / n + rnd.uniform(-0.015, 0.015)
        x, z, tx, tz = _yol_nokta(yol, s)
        d = (0.060 if k % 2 else -0.058) + rnd.uniform(-0.008, 0.008)
        cx, cz = x - tz * d, z + tx * d
        a = math.radians(rnd.uniform(0.0, 90.0))
        ex, ez = rnd.uniform(0.020, 0.026), rnd.uniform(0.016, 0.022)
        kose = [(cx + px * math.cos(a) - pz * math.sin(a), cz + px * math.sin(a) + pz * math.cos(a))
                for px, pz in _super_yay(0.0, 0.0, ex, ez, 0.0, 360.0, 3.2, 32)[:-1]]   # yuvarlak koseli kristal
        ustluk(T(kose), tuz, kal=0.014, bevel=0.004)


def harf_s_kablo(x0, zb, H):
    """S (u251, S6): sarj kablosu. Genislik 0.76. Turuncu kablo S'yi cizer; iki ucunda krem fis govdesi (kablo uzerinde kisa
    koyu turuncu bogaz, govdede kucuk sari simsek) ve gumus uc. Fisler kavislerin icindeki bosluklara bakar; fisler S'nin
    kutusundan tasar (sol -0.07, sag +0.07): genislik 0.90, cizim 0.07 saga kaydirilir."""
    T = _donustur(x0 + 0.07 * H, zb, H)
    kablo = M('#FF6A2B', 0.30, 0.50)
    bogaz = M('#D9501A', 0.40, 0.35)
    parlak = M('#FFA27A', 0.30, 0.50)
    govde = M(KREM, 0.30, 0.50)
    metal = M('#C9CCD8', 0.22, 0.70)
    yarik = M('#5A5260', 0.50, 0.20)
    simsek = M('#FFC531', 0.30, 0.45)
    w = 0.092
    yol = _s_omurga(w + 0.02, ust_aci=48.0, alt_aci=228.0)
    boy = _yol_boyu(yol)
    plaka(T(_boru(yol, w)), kablo, bevel=0.032)
    for p in _parlak_seritler(yol, 0.048, 0.03, boy - 0.03):
        ustluk(T(_kapsul(p, 0.011)), parlak, kal=0.007, bevel=0.003)
    for s, yon in ((0.0, -1.0), (boy, 1.0)):
        x, z, tx, tz = _yol_nokta(yol, s)
        ux, uz = tx * yon, tz * yon                    # fisin baktigi yon (kablonun ucundan disari)
        nx, nz = -uz, ux

        def P(a, b, r=0.0):                             # fis eksen takimi: a ileri, b yana
            return (x + ux * a + nx * b, z + uz * a + nz * b, r)
        plaka(T(_kose([P(-0.035, -0.072, 0.02), P(0.045, -0.084, 0.01), P(0.045, 0.084, 0.01), P(-0.035, 0.072, 0.02)])), bogaz,
              on=0.135, bevel=0.018)
        plaka(T(_kose([P(0.035, -0.105, 0.035), P(0.215, -0.105, 0.035), P(0.215, 0.105, 0.035), P(0.035, 0.105, 0.035)])), govde,
              on=0.150, bevel=0.028)
        plaka(T(_kose([P(0.200, -0.060, 0.02), P(0.295, -0.060, 0.03), P(0.295, 0.060, 0.03), P(0.200, 0.060, 0.02)])), metal,
              on=0.105, bevel=0.016)
        ustluk(T(_kose([P(0.240, -0.034, 0.012), P(0.282, -0.034, 0.012), P(0.282, 0.034, 0.012), P(0.240, 0.034, 0.012)])), yarik,
               taban=0.105, kal=0.006, bevel=0.002)
        sm = [P(0.075, 0.012), P(0.128, -0.040), P(0.122, -0.006), P(0.175, -0.014), P(0.122, 0.040), P(0.128, 0.006)]
        ustluk(T([(p[0], p[1]) for p in sm]), simsek, taban=0.150, kal=0.008, bevel=0.002)


def harf_sise(x0, zb, H):
    """!: bas asagi sikma ketcap sisesi (u249: yeniden). Genislik 0.42. Taban yukarida (yuvarlak koseli), govde, yuvarlak omuzlar,
    krem boyun halkasi ve asagi bakan konik emzik; govdede beyaz etiket (domates simgesi, iki yazi cizgisi), solda isik seridi.
    Altinda parlak gozyasi damlasi (unlemin noktasi)."""
    T = _donustur(x0, zb, H)
    kirmizi = M('#E5322D', 0.20, 0.7)
    parlak = M('#FF8B7E', 0.25, 0.6)
    krem = M('#FFF8EC', 0.40, 0.30)
    yesil = M('#3FA34D', 0.45, 0.20)
    cx = 0.21
    # govde: ust koseler r 0.075, yan kenarlar dikey, omuzlar elips (0.115 x 0.17) boyuna (yari genislik 0.075) iner
    govde = (_yay(0.095, 0.925, 0.075, 0.075, 180.0, 90.0, 20) + _yay(0.325, 0.925, 0.075, 0.075, 90.0, 0.0, 20) +
             _yay(0.285, 0.625, 0.115, 0.17, 0.0, -90.0, 36) + _yay(0.135, 0.625, 0.115, 0.17, -90.0, -180.0, 36))
    plaka(T(govde), kirmizi, on=0.125, bevel=0.035)
    # boyun halkasi + konik emzik (tek parca, krem)
    kapak = _kose([(cx - 0.095, 0.485, 0.02), (cx + 0.095, 0.485, 0.02), (cx + 0.095, 0.435, 0.015), (cx + 0.068, 0.425, 0.012),
                   (cx + 0.024, 0.350, 0.022), (cx - 0.024, 0.350, 0.022), (cx - 0.068, 0.425, 0.012), (cx - 0.095, 0.435, 0.015)], 12)
    plaka(T(kapak), krem, on=0.135, bevel=0.018)
    ustluk(T(_cizgi((cx - 0.075, 0.458), (cx + 0.075, 0.458), 0.007)), M('#C9C3DE', 0.5, 0.2), taban=0.135, kal=0.006, bevel=0.002)
    # isik seridi (govdenin solu, etiketin disinda)
    ustluk(T(_cizgi((0.052, 0.60), (0.052, 0.90), 0.016)), parlak, kal=0.012, bevel=0.004)
    # etiket, domates, yazi cizgileri
    ustluk(T(_kose([(0.085, 0.60, 0.03), (0.345, 0.60, 0.03), (0.345, 0.88, 0.03), (0.085, 0.88, 0.03)], 10)), krem,
           kal=0.014, bevel=0.005)
    ustluk(T(_elips(0.215, 0.765, 0.062, 0.056, 0.0, 48)), kirmizi, taban=LT_ON + 0.014, kal=0.010, bevel=0.004)
    ustluk(T(_elips(0.192, 0.784, 0.016, 0.010, 35.0, 20)), krem, taban=LT_ON + 0.024, kal=0.006, bevel=0.002)
    for aci in (-35.0, 0.0, 35.0):
        ustluk(T(_elips(0.215 + 0.022 * math.sin(math.radians(aci)), 0.828, 0.024, 0.009, 90.0 + aci * 1.6, 20)), yesil,
               taban=LT_ON + 0.024, kal=0.006, bevel=0.002)
    for z, uz in ((0.668, 0.095), (0.640, 0.065)):
        ustluk(T(_cizgi((0.215 - uz, z), (0.215 + uz, z), 0.008)), kirmizi, taban=LT_ON + 0.014, kal=0.006, bevel=0.002)
    # damla: yuvarlak alt (r 0.095), sivri uc yukarida (ucu hafif yuvarlatilmis)
    r, dc, uc = 0.095, (cx, 0.095), (cx, 0.275)
    fi = math.degrees(math.acos(r / (uc[1] - dc[1])))
    damla = [(uc[0], uc[1], 0.03)] + [(x, z) for x, z in _yay(dc[0], dc[1], r, r, 90.0 + fi, 450.0 - fi, 72)]
    plaka(T(_kose(damla, 10)), kirmizi, on=0.125, bevel=0.035)
    ustluk(T(_elips(0.175, 0.125, 0.020, 0.034, -25.0, 24)), krem, kal=0.008, bevel=0.003)


# ---- u249: duz harflerden temaya donenler (okunabilirlik once; ayni murekkep kenar, bevel ve isik)
def harf_doner(x0, zb, H):
    """D: doner. Genislik 0.92. D'nin govdesi ust uste dizilmis et katlari: kavisli dis kenar hafif dalgali (kat kat et), dis
    kenarda koyu kizarmis kabuk, yuzde koyu kat cizgileri ve ustlerinde acik (yeni kesilmis) seritler; sirtta dikey celik sis
    (ust ve alttan tasar, ustte topuz). D'nin deligi duz harfteki gibi acik."""
    T = _donustur(x0, zb, H)
    et = M('#C9783A', 0.55, 0.20)
    kat = M('#8E461E', 0.60, 0.15)
    kesik = M('#E8A462', 0.55, 0.15)
    kizarmis = M('#7E3B19', 0.55, 0.20)
    celik = M('#CDD0DE', 0.25, 0.6)
    xs, cx, cz, rx, rz, us = 0.13, 0.46, 0.5, 0.45, 0.5, 2.6       # dis: sol kenar xs, sag yari super elips
    ix0, icx, irx, irz = 0.385, 0.46, 0.20, 0.27                     # delik
    dalga, adet = 0.011, 9                                           # dis kenarin dalgasi (kat kat et)

    def dis_nokta(t, ic=0.0):
        """Dis kenar, t: -90..90 derece; ic: kenardan iceri uzaklik. Dalga normal yonunde."""
        c, s_ = math.cos(math.radians(t)), math.sin(math.radians(t))
        x = cx + (rx - ic) * (abs(c) ** (2.0 / us))
        z = cz + (rz - ic) * math.copysign(abs(s_) ** (2.0 / us), s_)
        d = dalga * math.sin((t + 90.0) / 180.0 * math.pi * adet) ** 2 * min(1.0, (90.0 - abs(t)) / 25.0)
        return (x + d * c, z + d * s_)
    dis = ([(xs, 0.0, 0.03)] + [dis_nokta(-90.0 + 180.0 * i / 180.0) for i in range(181)] + [(xs, 1.0, 0.03)])
    delik = [(ix0, cz - irz, 0.02)] + [(x, z) for x, z in _super_yay(icx, cz, irx, irz, -90.0, 90.0, 2.4, 90)] + [(ix0, cz + irz, 0.02)]
    plaka(T(_kose(dis, 10)), et, delik=[T(_kose(delik, 10))])

    def ic_x(z):
        s_ = max(-1.0, min(1.0, (z - cz) / irz))
        return icx + irx * (max(0.0, 1.0 - abs(s_) ** 2.4)) ** (1.0 / 2.4)

    def dis_x(z):
        s_ = max(-1.0, min(1.0, (z - cz) / rz))
        return cx + rx * (max(0.0, 1.0 - abs(s_) ** us)) ** (1.0 / us)
    # kizarmis kabuk: dis kenarin hemen icinde
    ustluk(T(_kapsul([dis_nokta(t, 0.045) for t in range(-66, 67, 2)], 0.019)), kizarmis, kal=0.010, bevel=0.004)
    # katlar: koyu cizgi + ustunde kisa acik serit; deligin hizasinda iki parcaya bolunur
    for j, z in enumerate((0.10, 0.215, 0.33, 0.445, 0.56, 0.675, 0.79, 0.905)):
        if cz - irz - 0.035 < z < cz + irz + 0.035:
            parcalar = [(xs + 0.045, ix0 - 0.045), (ic_x(z) + 0.045, dis_x(z) - 0.095)]
        else:
            parcalar = [(xs + 0.045, dis_x(z) - 0.095)]
        for a, b in parcalar:
            if b - a < 0.05:
                continue
            n = max(3, int((b - a) / 0.01))
            cizgi = [(a + (b - a) * i / n, z + 0.006 * math.sin((a + (b - a) * i / n) * 17.0 + j * 1.7)) for i in range(n + 1)]
            ustluk(T(_kapsul(cizgi, 0.012)), kat, kal=0.008, bevel=0.003)
            a2, b2 = a + (b - a) * (0.10 + 0.08 * (j % 3)), b - (b - a) * (0.12 + 0.07 * ((j + 1) % 3))
            if b2 - a2 > 0.04:
                ustluk(T(_cizgi((a2, z + 0.034), (b2, z + 0.034), 0.008)), kesik, kal=0.007, bevel=0.003)
    # celik sis: sirtta, ust ve alttan tasar; ustte topuz
    plaka(T(_cizgi((0.075, -0.05), (0.075, 1.06), 0.028)), celik, on=0.140, bevel=0.014)
    plaka(T(_elips(0.075, 1.085, 0.050, 0.036, 0.0, 40)), celik, on=0.140, bevel=0.016)


def harf_fis(x0, zb, H):
    """E (ORDER): siparis fisi. Genislik 0.76. ORDER'in krem-beyazi; kollarin sag uclari yirtik kagit gibi tirtikli,
    on yuzde ince lavanta yazi cizgileri."""
    T = _donustur(x0, zb, H)
    kagit = M('#FFF8EC', 0.30, 0.5)
    yazi = M('#B9B0A6', 0.55, 0.15)            # u250: lavanta degil notr sicak gri
    sw = 0.27                                           # sirt genisligi

    def kol(z0, z1, x1, dis):
        """Kolun sag ucu: iki dis (yukaridan asagi)."""
        h = (z1 - z0) / 2.0
        return [(x1 - dis, z1, 0.016), (x1, z1 - h / 2.0, 0.018), (x1 - dis, z1 - h, 0.018), (x1, z0 + h / 2.0, 0.018), (x1 - dis, z0, 0.016)]
    pts = ([(0.0, 1.0, 0.03)] + kol(0.775, 1.0, 0.74, 0.036) + [(sw, 0.775, 0.025), (sw, 0.605, 0.025)] +
           kol(0.395, 0.605, 0.66, 0.036) + [(sw, 0.395, 0.025), (sw, 0.225, 0.025)] + kol(0.0, 0.225, 0.76, 0.036) +
           [(0.0, 0.0, 0.03)])
    pts = [p for p in pts]
    plaka(T(_kose(pts[::-1], 10)), kagit)
    for (a, b, z) in ((0.07, 0.52, 0.888), (0.07, 0.44, 0.500), (0.07, 0.55, 0.112), (0.075, 0.19, 0.31), (0.075, 0.19, 0.69)):
        ustluk(T(_cizgi((a, z), (b, z), 0.012)), yazi, kal=0.008, bevel=0.003)


def harf_patates(x0, zb, H):
    """L: patates kizartmasi. Genislik 0.74. L'nin sirti kirmizi patates kutusu (yukari hafif genisleyen, agzi ortadan cukur),
    kutudan dort altin cubuk tasar (uclari farkli boyda); L'nin ayagi kutunun tabanindan saga uzanan kirmizi tepsi. Kutuda sari serit."""
    T = _donustur(x0, zb, H)
    kutu = M('#E5322D', 0.30, 0.55)
    acik = M('#FF7A6E', 0.30, 0.5)
    patates = M('#FFC531', 0.40, 0.35)
    kizarmis = M('#E39A2E', 0.45, 0.30)
    sari = M('#FFD65A', 0.35, 0.40)
    # cubuklar: kutunun arkasinda (y +0.02), uclari yuvarlak
    for u, ust, egim in ((0.045, 1.00, -2.0), (0.130, 0.94, 0.6), (0.215, 0.99, -0.8), (0.300, 0.92, 2.2)):
        w = 0.040
        dx = math.tan(math.radians(egim)) * 0.6
        c = [(u - w, 0.40, 0.01), (u + w, 0.40, 0.01), (u + w + dx, ust, 0.03), (u - w + dx, ust, 0.03)]
        plaka(T(_kose(c, 10)), patates, on=0.105, bevel=0.012, y=0.02)
        ustluk(T(_cizgi((u + dx * 0.95 - 0.014, ust - 0.04), (u + dx * 0.70 - 0.014, ust - 0.15), 0.008)), kizarmis,
               taban=0.105 - 0.02, kal=0.006, bevel=0.002)
    # kutu + tepsi (tek L): kutunun agzi ortadan cukur (patates kutusu imzasi)
    agiz = [(0.365 - 0.39 * i / 16.0, 0.56 - 0.045 * math.sin(math.pi * i / 16.0)) for i in range(1, 16)]
    k = ([(0.012, 0.0, 0.028), (0.74, 0.0, 0.028), (0.74, 0.245, 0.028), (0.355, 0.245, 0.012), (0.365, 0.56, 0.02)] +
         agiz + [(-0.025, 0.56, 0.02)])
    plaka(T(_kose(k, 12)), kutu, on=0.130, bevel=0.030)
    ustluk(T(_cizgi((0.07, 0.122), (0.67, 0.122), 0.024)), sari, taban=0.130, kal=0.010, bevel=0.004)
    agiz2 = [(0.33 - 0.33 * i / 16.0, 0.505 - 0.040 * math.sin(math.pi * i / 16.0)) for i in range(17)]
    ustluk(T(_kapsul(agiz2, 0.010)), acik, taban=0.130, kal=0.008, bevel=0.003)


# ---- u250: yeni temali harfler ve secenekler (harf kutusu biriminde; derinlikler satir biriminde)
KREM = '#FFF8EC'


def _r_dis():
    """R'nin dis konturu (ORDER'in R secenekleri): sirt 0..0.25, kase (merkez 0.50, 0.715; 0.32 x 0.285), egik bacak."""
    return ([(0.0, 0.0, 0.03), (0.25, 0.0, 0.02), (0.25, 0.40, 0.0), (0.36, 0.40, 0.02), (0.58, 0.0, 0.02), (0.86, 0.0, 0.02)] +
            [(0.62, 0.45, 0.03)] + _yay(0.50, 0.715, 0.32, 0.285, -62.0, 90.0, 60)[1:] + [(0.0, 1.0, 0.03)])


def _r_delik():
    """R'nin kasesindeki delik: solu duz, sagi yarim daire."""
    return [(0.25, 0.60, 0.02)] + _yay(0.47, 0.71, 0.11, 0.11, -90.0, 90.0, 36) + [(0.25, 0.82, 0.02)]


def harf_r_scooter(x0, zb, H):
    """R (secenek): scooter. Genislik 0.86. Krem govde R'nin kendisi (sirt = direksiyon borusu, kase = on kalkan, bacak = on
    catal); bacagin ucunda on teker, sirtin ustunde gidon, kalkanda sari far, sirtta turkuaz serit."""
    T = _donustur(x0, zb, H)
    krem = M(KREM, 0.30, 0.5)
    turkuaz = M('#2FB3A3', 0.35, 0.40)
    lastik = M('#3A3440', 0.60, 0.15)
    jant = M('#C9CCD8', 0.25, 0.6)
    far = M('#FFD65A', 0.25, 0.6)
    plaka(T(_r_dis()), krem, delik=[T(_r_delik())])
    ustluk(T(_cizgi((0.125, 0.10), (0.125, 0.86), 0.034)), turkuaz, kal=0.012, bevel=0.004)
    ustluk(T(_kapsul(_yay(0.50, 0.715, 0.32 - 0.055, 0.285 - 0.055, -45.0, 25.0, 30), 0.020)), turkuaz, kal=0.012, bevel=0.004)
    # far: kasenin sag ustunde
    ustluk(T(_daire(0.645, 0.875, 0.062, 40)), jant, kal=0.014, bevel=0.005)
    ustluk(T(_daire(0.645, 0.875, 0.044, 40)), far, taban=LT_ON + 0.014, kal=0.008, bevel=0.004)
    # gidon: sirtin ustunde, sola tasar
    plaka(T(_cizgi((-0.04, 1.03), (0.21, 1.03), 0.020)), jant, on=0.140, bevel=0.008)
    plaka(T(_cizgi((-0.075, 1.03), (0.03, 1.03), 0.030)), lastik, on=0.150, bevel=0.012)
    # on teker: bacagin ucunda
    plaka(T(_daire(0.72, 0.135, 0.145, 64)), lastik, on=0.150, bevel=0.025)
    ustluk(T(_daire(0.72, 0.135, 0.068, 48)), jant, taban=0.150, kal=0.012, bevel=0.005)
    ustluk(T(_daire(0.72, 0.135, 0.024, 24)), lastik, taban=0.162, kal=0.006, bevel=0.002)


def harf_r_kask(x0, zb, H):
    """R (secenek): kurye kaski. Genislik 0.86. Krem kask R'nin kasesi (deligin cevresi koyu vizor cercevesi), kasenin ustunden
    gecen turuncu serit, sirtta havalandirma yariklari."""
    T = _donustur(x0, zb, H)
    krem = M(KREM, 0.30, 0.5)
    turuncu = M('#FF6A2B', 0.30, 0.45)
    koyu = M('#4A4452', 0.45, 0.30)
    plaka(T(_r_dis()), krem, delik=[T(_r_delik())])
    dk = _kose(_r_delik())
    ustluk(T(_kaydir(dk, 0.032)), koyu, kal=0.014, bevel=0.005, delik=[T(dk)])
    serit = [(0.05, 0.915), (0.50, 0.915)] + _yay(0.50, 0.715, 0.32 - 0.085, 0.285 - 0.085, 90.0, 5.0, 30)[1:]
    ustluk(T(_kapsul(_yeniden(serit, 0.01), 0.032)), turuncu, kal=0.014, bevel=0.005)
    for z in (0.30, 0.20, 0.10):
        ustluk(T(_cizgi((0.07, z), (0.18, z), 0.016)), koyu, kal=0.008, bevel=0.003)


def harf_sandvic(x0, zb, H):
    """E (secenek): uc katli sandvic. Genislik 0.76. Sirt dikey tost ekmegi (koyu kabuk, acik ici), kollar uc kat: ustte delikli
    peynir (bir damlasi sarkar), ortada dalgali marul (kisa kol), altta sucuk/salam."""
    T = _donustur(x0, zb, H)
    kabuk = M('#C9853D', 0.50, 0.20)
    ici = M('#F3D29A', 0.55, 0.15)
    gozenek = M('#E2B572', 0.60, 0.10)
    peynir = M('#FFC531', 0.30, 0.45)
    peynir_d = M('#E9A91F', 0.40, 0.30)
    marul = M('#58C25A', 0.40, 0.30)
    marul_d = M('#3FA34D', 0.45, 0.20)
    salam = M('#E5574B', 0.35, 0.40)
    yag = M('#FFD9CF', 0.40, 0.30)
    # kollar ekmegin arkasindan cikar (y +0.012)
    damla = _yay(0.535, 0.76, 0.034, 0.05, 180.0, 360.0, 20)
    plaka(T([(0.20, 0.79, 0.0), (0.47, 0.79, 0.02), (0.501, 0.776)] + damla[2:-2] + [(0.569, 0.776), (0.60, 0.79, 0.02),
             (0.76, 0.79, 0.035), (0.76, 1.0, 0.035), (0.20, 1.0, 0.0)]), peynir, y=0.012)
    for u, v, r in ((0.36, 0.895, 0.034), (0.62, 0.90, 0.026), (0.69, 0.84, 0.018)):
        ustluk(T(_daire(u, v, r, 28)), peynir_d, taban=LT_ON - 0.012, kal=0.006, bevel=0.003)
    n = 30
    ust = [(0.20 + 0.36 * i / n, 0.600 + 0.010 * math.sin(i / n * math.pi * 6.0)) for i in range(n + 1)]
    uc = [(0.56 + (0.10 + 0.010 * math.sin(6.0 * t)) * math.cos(t), 0.50 + (0.10 + 0.010 * math.sin(6.0 * t)) * math.sin(t))
          for t in (math.radians(90.0 - 180.0 * k / 24.0) for k in range(1, 24))]
    alt = [(0.56 - 0.36 * i / n, 0.400 + 0.016 * math.sin(i / n * math.pi * 7.0)) for i in range(n + 1)]
    plaka(T(ust + uc + alt), marul, y=0.012)
    ustluk(T(_kapsul([(0.30, 0.50), (0.45, 0.505), (0.59, 0.495)], 0.010)), marul_d, taban=LT_ON - 0.012, kal=0.006, bevel=0.002)
    plaka(T([(0.20, 0.0, 0.0), (0.66, 0.0, 0.0)] + _yay(0.655, 0.105, 0.105, 0.105, -90.0, 90.0, 30)[1:-1] +
            [(0.66, 0.21, 0.0), (0.20, 0.21, 0.0)]), salam, y=0.012)
    for u, v in ((0.36, 0.07), (0.47, 0.145), (0.58, 0.065), (0.69, 0.13)):
        ustluk(T(_daire(u, v, 0.022, 20)), yag, taban=LT_ON - 0.012, kal=0.006, bevel=0.003)
    # ekmek
    plaka(T([(0.0, 0.0, 0.08), (0.27, 0.0, 0.05), (0.27, 1.0, 0.05), (0.0, 1.0, 0.08)]), kabuk)
    ustluk(T([(0.035, 0.035, 0.055), (0.235, 0.035, 0.03), (0.235, 0.965, 0.03), (0.035, 0.965, 0.055)]), ici, kal=0.012, bevel=0.005)
    for u, v, rx, ry in ((0.10, 0.82, 0.016, 0.010), (0.17, 0.62, 0.012, 0.009), (0.09, 0.44, 0.014, 0.010), (0.16, 0.25, 0.016, 0.010),
                         (0.11, 0.10, 0.012, 0.008), (0.18, 0.90, 0.010, 0.008)):
        ustluk(T(_elips(u, v, rx, ry, 0.0, 18)), gozenek, taban=LT_ON + 0.012, kal=0.004, bevel=0.0015)


def harf_sis(x0, zb, H):
    """E (secenek): sis kebap. Genislik 0.80. Sirt dikey pide (kizarmis lekeli), kollar uc sis: celik sis cubugu (sivri uclu)
    ustunde bitisik et, biber, sogan, domates parcalari; orta kol kisa."""
    T = _donustur(x0, zb, H)
    pide = M('#E8B86A', 0.55, 0.15)
    leke = M('#C98A3F', 0.60, 0.10)
    celik = M('#C9CCD8', 0.25, 0.6)
    et = M('#8E4A22', 0.55, 0.20)
    izgara = M('#5E2E14', 0.60, 0.10)
    biber = M('#3FA34D', 0.40, 0.30)
    domates = M('#E5322D', 0.30, 0.45)
    sogan = M('#F4E6D0', 0.40, 0.30)
    kollar = ((0.895, 0.80, ('et', 'biber', 'et', 'sogan')), (0.50, 0.70, ('et', 'biber', 'et')),
              (0.105, 0.80, ('et', 'domates', 'et')))
    genis = dict(et=0.16, biber=0.10, sogan=0.10, domates=0.21)
    for zc, uc, parcalar in kollar:
        # sis cubugu (parcalarin arkasinda) ve sivri ucu
        plaka(T(_kose([(0.18, zc - 0.018, 0.0), (uc - 0.05, zc - 0.018, 0.0), (uc, zc, 0.006), (uc - 0.05, zc + 0.018, 0.0),
                       (0.18, zc + 0.018, 0.0)])), celik, on=0.080, bevel=0.008, y=0.03)
        x = 0.20
        for ad in parcalar:
            w = genis[ad]
            if ad == 'domates':
                plaka(T(_daire(x + w / 2.0, zc, 0.105, 48)), domates, on=0.130, bevel=0.03)
                ustluk(T(_elips(x + w / 2.0 - 0.03, zc + 0.035, 0.022, 0.014, 30.0, 18)), M('#FF8B7E', 0.3, 0.5), taban=0.130,
                       kal=0.006, bevel=0.002)
            elif ad == 'et':
                plaka(T(_kose([(x, zc - 0.105, 0.045), (x + w, zc - 0.105, 0.045), (x + w, zc + 0.105, 0.045), (x, zc + 0.105, 0.045)])), et,
                      on=0.130, bevel=0.03)
                for k in (-1, 1):
                    ustluk(T(_cizgi((x + w / 2.0 + k * 0.03 - 0.025, zc - 0.05), (x + w / 2.0 + k * 0.03 + 0.025, zc + 0.05), 0.009)),
                           izgara, taban=0.130, kal=0.005, bevel=0.002)
            elif ad == 'biber':
                plaka(T(_kose([(x, zc - 0.10, 0.035), (x + w, zc - 0.092, 0.03), (x + w, zc + 0.092, 0.03), (x, zc + 0.10, 0.035)])),
                      biber, on=0.125, bevel=0.025)
            else:
                plaka(T(_kose([(x, zc - 0.098, 0.03), (x + w, zc - 0.098, 0.03), (x + w, zc + 0.098, 0.03), (x, zc + 0.098, 0.03)])),
                      sogan, on=0.125, bevel=0.025)
                ustluk(T(_cizgi((x + w / 2.0, zc - 0.06), (x + w / 2.0, zc + 0.06), 0.007)), M('#D9C3A5', 0.5, 0.2), taban=0.125,
                       kal=0.005, bevel=0.002)
            x += w - 0.004
    plaka(T([(0.0, 0.0, 0.09), (0.24, 0.0, 0.06), (0.24, 1.0, 0.06), (0.0, 1.0, 0.09)]), pide, on=0.140, bevel=0.04)
    for u, v, rx, ry, a in ((0.08, 0.80, 0.030, 0.016, 20.0), (0.17, 0.66, 0.022, 0.014, -15.0), (0.07, 0.47, 0.026, 0.015, 10.0),
                            (0.16, 0.31, 0.030, 0.016, -25.0), (0.09, 0.14, 0.022, 0.013, 15.0), (0.17, 0.93, 0.018, 0.012, 0.0)):
        ustluk(T(_elips(u, v, rx, ry, a, 20)), leke, taban=0.140, kal=0.005, bevel=0.002)


def harf_lolipop(x0, zb, H):
    """P (secenek): lolipop. Genislik 0.86. Pembe seker diski P'nin gobegi (ortada delik, beyaz sarmal), krem cubuk P'nin
    sirti (diskin sol kenariyla hizali, asagi iner)."""
    T = _donustur(x0, zb, H)
    seker = M('#FF4F8B', 0.25, 0.6)
    beyaz = M(KREM, 0.30, 0.5)
    parlak = M('#FF9BC0', 0.30, 0.5)
    cubuk = M('#FFF3DD', 0.45, 0.25)
    cx, cy, R = 0.50, 0.635, 0.365
    plaka(T(_kose([(0.135, 0.0, 0.06), (0.30, 0.0, 0.06), (0.30, 0.62, 0.0), (0.135, 0.62, 0.0)])), cubuk, y=0.015)
    delik = _daire(cx, cy, 0.125, 64)
    plaka(T(_daire(cx, cy, R, 120)), seker, delik=[T(delik)])
    sarmal = [(cx + (0.165 + 0.16 * t / 720.0) * math.cos(math.radians(100.0 - t)), cy + (0.165 + 0.16 * t / 720.0) * math.sin(math.radians(100.0 - t)))
              for t in range(0, 700, 4)]
    ustluk(T(_kapsul(sarmal, 0.026)), beyaz, kal=0.012, bevel=0.004)
    ustluk(T(_kapsul(_yay(cx, cy, 0.30, 0.30, 118.0, 152.0, 16), 0.018)), parlak, taban=LT_ON + 0.012, kal=0.006, bevel=0.003)


def _kirp_cizgi(a, b, poli):
    """[a, b] dogru parcasinin disbukey cokgen poli icinde kalan kismi (Cyrus-Beck); yoksa None."""
    t0, t1 = 0.0, 1.0
    d = (b[0] - a[0], b[1] - a[1])
    yon = 1.0 if _alan2(poli) > 0 else -1.0
    n = len(poli)
    for i in range(n):
        p, q = poli[i], poli[(i + 1) % n]
        nx, ny = (q[1] - p[1]) * yon, -(q[0] - p[0]) * yon        # disari bakan normal
        pay = nx * (a[0] - p[0]) + ny * (a[1] - p[1])
        payda = nx * d[0] + ny * d[1]
        if abs(payda) < 1e-12:
            if pay > 0:
                return None
            continue
        t = -pay / payda
        if payda > 0:
            t1 = min(t1, t)
        else:
            t0 = max(t0, t)
        if t0 > t1:
            return None
    return (a[0] + d[0] * t0, a[1] + d[1] * t0), (a[0] + d[0] * t1, a[1] + d[1] * t1)


def harf_dondurma(x0, zb, H):
    """P (secenek): dondurma. Genislik 0.86. Cilekli top P'nin gobegi (ortada delik, renkli serpme, alt kenarinda iki damla),
    gofret kulah P'nin sirti (sol kenari dikey, asagida sivri uca daralir; kafes cizgileri)."""
    T = _donustur(x0, zb, H)
    top = M('#FF8FB1', 0.35, 0.40)
    kulah = M('#E3A15A', 0.50, 0.20)
    kafes = M('#B8783A', 0.55, 0.15)
    cx, cy, R = 0.50, 0.665, 0.335
    kul = [(0.14, 0.58), (0.48, 0.58), (0.245, 0.0), (0.195, 0.0)]
    plaka(T(_kose([(0.14, 0.58, 0.02), (0.48, 0.58, 0.02), (0.245, 0.0, 0.025), (0.195, 0.0, 0.02)])), kulah, y=0.015)
    ic = _kaydir(kul, -0.035)
    if len(ic) >= 3:
        for k in range(-6, 8):
            for yon in (1.0, -1.0):
                a = (0.30 + k * 0.07 - 0.31 * yon, -0.1)
                b = (0.30 + k * 0.07 + 0.31 * yon, 0.52)
                parca = _kirp_cizgi(a, b, ic)
                if parca and math.hypot(parca[1][0] - parca[0][0], parca[1][1] - parca[0][1]) > 0.03:
                    ustluk(T(_cizgi(parca[0], parca[1], 0.008)), kafes, taban=LT_ON - 0.015, kal=0.005, bevel=0.002)
    delik = _daire(cx, cy, 0.125, 64)
    # top ve sag altindan sarkan iki damla (topla ayni malzeme, ayni derinlik: tek parca gorunur)
    plaka(T(_daire(cx, cy, R, 120)), top, delik=[T(delik)])
    for aci, boy in ((-38.0, 0.085), (-66.0, 0.055)):
        p0 = (cx + (R - 0.04) * math.cos(math.radians(aci)), cy + (R - 0.04) * math.sin(math.radians(aci)))
        plaka(T(_cizgi(p0, (p0[0], p0[1] - 0.04 - boy), 0.036)), top, bevel=0.016)
    renkler = (M('#FFF8EC', 0.3, 0.5), M('#5BC0EB', 0.3, 0.5), M('#FFD65A', 0.3, 0.5), M('#7ED957', 0.3, 0.5))
    for i, (u, v, a) in enumerate(((0.33, 0.86, 30.0), (0.52, 0.92, -20.0), (0.70, 0.84, 60.0), (0.78, 0.66, -40.0), (0.25, 0.70, 80.0),
                                   (0.70, 0.45, 10.0), (0.36, 0.42, -60.0), (0.60, 0.80, 100.0))):
        c, s_ = math.cos(math.radians(a)) * 0.022, math.sin(math.radians(a)) * 0.022
        ustluk(T(_cizgi((u - c, v - s_), (u + c, v + s_), 0.010)), renkler[i % 4], kal=0.008, bevel=0.003)
    ustluk(T(_kapsul(_yay(cx, cy, 0.29, 0.29, 115.0, 150.0, 16), 0.018)), M('#FFC2D4', 0.3, 0.5), kal=0.006, bevel=0.003)


def harf_kombo(x0, zb, H):
    """L (secenek): menu kombosu. Genislik 0.80. L'nin sirti kirmizi icecek bardagi (krem kapak, cizgili pipet, beyaz dalga),
    L'nin ayagi yatan sosisli sandvic (ekmek, sosis, hardal)."""
    T = _donustur(x0, zb, H)
    bardak = M('#E5322D', 0.30, 0.55)
    krem = M(KREM, 0.30, 0.5)
    ekmek = M('#E8A956', 0.45, 0.25)
    ekmek_a = M('#F2C27E', 0.45, 0.25)
    sosis = M('#B5482A', 0.40, 0.35)
    hardal = M('#FFD23A', 0.30, 0.45)
    # pipet ve bardak (sosislinin arkasinda)
    plaka(T(_cizgi((0.165, 0.92), (0.215, 1.05), 0.024)), krem, on=0.100, bevel=0.01, y=0.03)
    ustluk(T(_cizgi((0.180, 0.975), (0.200, 1.025), 0.022)), bardak, taban=0.100 - 0.03, kal=0.004, bevel=0.002)
    plaka(T(_kose([(0.02, 0.17, 0.03), (0.29, 0.17, 0.03), (0.32, 0.90, 0.01), (-0.01, 0.90, 0.01)])), bardak, y=0.025)
    ustluk(T(_kapsul([(0.035 + 0.25 * i / 24.0, 0.55 + 0.035 * math.sin(i / 24.0 * math.pi * 2.0)) for i in range(25)], 0.042)), krem,
           taban=LT_ON - 0.025, kal=0.010, bevel=0.004)
    plaka(T(_kose([(-0.035, 0.87, 0.03), (0.345, 0.87, 0.03), (0.345, 0.965, 0.03), (-0.035, 0.965, 0.03)])), krem, on=0.140, bevel=0.025)
    # sosisli: arka ekmek, sosis, on ekmek, hardal
    plaka(T(_kapsul([(0.06, 0.12), (0.70, 0.12)], 0.10)), ekmek_a, on=0.100, bevel=0.03, y=0.02)
    plaka(T(_kapsul([(0.01, 0.175), (0.76, 0.175)], 0.055)), sosis, on=0.115, bevel=0.03, y=0.01)
    plaka(T(_kapsul([(0.06, 0.085), (0.70, 0.085)], 0.085)), ekmek, on=0.140, bevel=0.035)
    z = [(0.08 + 0.62 * i / 60.0, 0.19 + 0.025 * math.sin(i / 60.0 * math.pi * 9.0)) for i in range(61)]
    ustluk(T(_kapsul(z, 0.014)), hardal, taban=0.125, kal=0.010, bevel=0.004)


def harf_catal(x0, zb, H):
    """L (secenek): catal ve bicak. Genislik 0.80. L'nin sirti dik duran catal (dort dis yukarida), ayagi yatan bicak (koyu
    ahsap sap, perçinler, gumus agiz; ucu sagda)."""
    T = _donustur(x0, zb, H)
    gumus = M('#D9DCE8', 0.22, 0.7)
    ahsap = M('#7A4A2A', 0.50, 0.25)
    percin = M('#C9CCD8', 0.25, 0.6)
    # catal: sap + bas (dort dis)
    plaka(T(_cizgi((0.15, 0.17), (0.15, 0.60), 0.065)), gumus, y=0.01)
    dw, ara, z_dis, z_dip = 0.06, 0.02, 1.0, 0.76
    bas = [(0.105, 0.555, 0.02), (0.195, 0.555, 0.02), (0.30, 0.68, 0.05)]
    for k in range(3, -1, -1):
        xl = k * (dw + ara)
        bas += [(xl + dw, z_dis, 0.024), (xl, z_dis, 0.024)]
        if k > 0:
            bas += [(xl, z_dip, 0.010), (xl - ara, z_dip, 0.010)]
    bas += [(0.0, 0.68, 0.05)]
    plaka(T(bas), gumus, bevel=0.012)                  # disler ince: bevel kucuk (yoksa iceri kaydirmada kaybolur)
    # bicak: sap + agiz
    plaka(T(_kose([(0.0, 0.0, 0.07), (0.27, 0.0, 0.02), (0.27, 0.20, 0.02), (0.0, 0.20, 0.07)])), ahsap, on=0.135)
    for u in (0.07, 0.20):
        ustluk(T(_daire(u, 0.10, 0.022, 20)), percin, taban=0.135, kal=0.008, bevel=0.003)
    agiz = ([(0.26, 0.195, 0.0), (0.26, 0.02, 0.0), (0.58, 0.02, 0.0)] +
            [((1 - t) ** 2 * 0.58 + 2 * t * (1 - t) * 0.79 + t * t * 0.80, (1 - t) ** 2 * 0.02 + 2 * t * (1 - t) * 0.03 + t * t * 0.19)
             for t in (i / 20.0 for i in range(1, 21))] + [(0.70, 0.205, 0.02)])
    plaka(T(_kose(agiz, 8)), gumus, on=0.120, bevel=0.025)
    ustluk(T(_cizgi((0.31, 0.155), (0.66, 0.155), 0.008)), M('#F4F6FC', 0.2, 0.7), taban=0.120, kal=0.004, bevel=0.0015)


# ---- u251: P, L, E icin yeni secenekler (kullanici: "L, E ve P icin de yeni ve alakali seyler oner"; mevcutlar kalir).
# Olculer mevcut harflerle ayni: P'nin gobegi (merkez 0.50, 0.625; R 0.375) ve sol bacagi (0.125..0.33); L'nin sirti
# ~0.27 genis, ayagi ~0.25 yuksek; E'nin sirti ~0.25 genis, kollari 0..0.225 / 0.395..0.605 / 0.775..1.0.
def _dikdortgen(x0, z0, x1, z1, r=0.0):
    """Yuvarlak koseli dikdortgen (harf kutusu birimi)."""
    return _kose([(x0, z0, r), (x1, z0, r), (x1, z1, r), (x0, z1, r)], 8)


def harf_p_kesici(x0, zb, H):
    """P (secenek): pizza kesici. Genislik 0.88. Celik teker P'nin gobegi (ortasi delik, cevresinde koyu gobek halkasi), kirmizi
    sap P'nin bacagi (tutma oluklari, celik bilezik); sapin bileziginden gobege celik kol; tekerin kenarinda ince parlak
    halka, sag altta domates sosu lekesi."""
    T = _donustur(x0, zb, H)
    celik = M('#D9DCE8', 0.22, 0.70)
    parlak = M('#F7F8FC', 0.20, 0.70)
    gobek = M('#8E93A6', 0.35, 0.50)
    sap = M('#E5322D', 0.30, 0.55)
    sap_k = M('#A8231F', 0.45, 0.30)
    sos = M('#D8382E', 0.25, 0.60)
    cx, cy, R = 0.50, 0.625, 0.375
    plaka(T(_kose([(0.125, 0.0, 0.08), (0.33, 0.0, 0.08), (0.33, 0.56, 0.0), (0.125, 0.56, 0.0)])), sap, y=0.015)
    for z in (0.10, 0.18, 0.26):
        ustluk(T(_cizgi((0.165, z), (0.29, z), 0.014)), sap_k, taban=LT_ON - 0.015, kal=0.006, bevel=0.002)
    delik = _daire(cx, cy, 0.125, 64)
    plaka(T(_daire(cx, cy, R, 120)), celik, delik=[T(delik)])
    ustluk(T(_kapsul(_yay(cx, cy, R - 0.035, R - 0.035, 105.0, 200.0, 40), 0.012)), parlak, kal=0.008, bevel=0.003)
    ustluk(T(_daire(cx, cy, 0.195, 64)), gobek, kal=0.014, bevel=0.005, delik=[T(delik)])
    for a in (45.0, 165.0, 285.0):                   # gobek vidalari
        ustluk(T(_daire(cx + 0.16 * math.cos(math.radians(a)), cy + 0.16 * math.sin(math.radians(a)), 0.016, 16)), celik,
               taban=LT_ON + 0.014, kal=0.006, bevel=0.002)
    # bilezik ve kol (sapin ustunden gobek halkasina)
    plaka(T(_dikdortgen(0.11, 0.38, 0.345, 0.46, 0.02)), celik, on=0.140, bevel=0.016)
    ustluk(T(_cizgi((0.23, 0.45), (cx - 0.15, cy - 0.11), 0.034)), celik, kal=0.016, bevel=0.006)
    # sos lekesi: kenara yakin, yay boyunca kalinligi degisen leke + iki damla
    leke = _yay(cx, cy, R - 0.075, R - 0.075, -70.0, -10.0, 30)
    ustluk(T(_boru(leke, lambda t: 0.012 + 0.026 * math.sin(math.pi * min(1.0, max(0.0, t))))), sos, kal=0.008, bevel=0.003)
    ustluk(T(_daire(cx + (R - 0.13) * math.cos(math.radians(-25.0)), cy + (R - 0.13) * math.sin(math.radians(-25.0)), 0.018, 20)),
           sos, kal=0.008, bevel=0.003)


def harf_p_canta(x0, zb, H):
    """P (secenek): teslimat cantasi (sirt cantasi). Genislik 0.88. Turuncu kare canta P'nin gobegi (yuvarlak koseli; ortadaki
    delik krem cerceveli pencere), sol askisi P'nin bacagi (koyu turuncu kalin kayis, gumus toka); ustte tutma kulpu, kapak
    dikis cizgisi, yan cepte reflektor serit."""
    T = _donustur(x0, zb, H)
    canta = M('#FF6A2B', 0.35, 0.40)
    koyu = M('#C2481A', 0.45, 0.25)
    krem = M(KREM, 0.30, 0.50)
    metal = M('#C9CCD8', 0.25, 0.60)
    refl = M('#FFE08A', 0.25, 0.60)
    # aski (bacak): cantanin arkasindan asagi iner
    plaka(T(_kose([(0.125, 0.0, 0.05), (0.31, 0.0, 0.05), (0.31, 0.40, 0.0), (0.125, 0.40, 0.0)])), koyu, y=0.015)
    plaka(T(_dikdortgen(0.105, 0.10, 0.33, 0.20, 0.03)), metal, on=0.140, bevel=0.016)
    ustluk(T(_dikdortgen(0.150, 0.128, 0.285, 0.172, 0.015)), koyu, taban=0.140, kal=0.006, bevel=0.002)
    # kulp
    kulp = _yay(0.50, 0.92, 0.13, 0.09, 180.0, 0.0, 30)
    plaka(T(_kapsul(kulp, 0.028)), koyu, on=0.110, bevel=0.014, y=0.02)
    delik = _dikdortgen(0.39, 0.53, 0.61, 0.74, 0.07)
    plaka(T(_dikdortgen(0.125, 0.29, 0.875, 0.96, 0.13)), canta, delik=[T(delik)])
    ustluk(T(_kaydir(delik, 0.045)), krem, kal=0.014, bevel=0.005, delik=[T(delik)])
    # kapak dikisi (ustte yay) ve reflektor serit (altta)
    for k in range(9):
        a = 0.20 + k * 0.075
        ustluk(T(_cizgi((a, 0.865), (a + 0.04, 0.865), 0.007)), koyu, kal=0.005, bevel=0.002)
    ustluk(T(_dikdortgen(0.36, 0.355, 0.80, 0.405, 0.02)), refl, kal=0.010, bevel=0.004)


def harf_p_tava(x0, zb, H):
    """P (secenek): tava ve yumurta. Genislik 0.88. Bakir tava P'nin gobegi (koyu ici, ortada delik), deligin cevresinde
    sahanda yumurtanin beyazi (dalgali kenar) ve sari; ahsap sap P'nin bacagi (celik bilezik, asma deligi)."""
    T = _donustur(x0, zb, H)
    bakir = M('#D9773A', 0.30, 0.55)
    ic = M('#5A4650', 0.45, 0.30)
    beyaz = M('#FFF8EC', 0.35, 0.40)
    sari = M('#FFB22E', 0.25, 0.60)
    ahsap = M('#8A5A33', 0.50, 0.25)
    metal = M('#C9CCD8', 0.25, 0.60)
    cx, cy, R = 0.50, 0.625, 0.375
    plaka(T(_kose([(0.125, 0.0, 0.09), (0.32, 0.0, 0.09), (0.32, 0.40, 0.0), (0.125, 0.40, 0.0)])), ahsap, y=0.015)
    ustluk(T(_daire(0.2225, 0.085, 0.032, 24)), ic, taban=LT_ON - 0.015, kal=0.006, bevel=0.002)
    for z in (0.17, 0.24):
        ustluk(T(_cizgi((0.16, z), (0.285, z + 0.012), 0.007)), M('#6E4426', 0.55, 0.2), taban=LT_ON - 0.015, kal=0.004, bevel=0.0015)
    plaka(T(_dikdortgen(0.11, 0.30, 0.335, 0.37, 0.02)), metal, on=0.140, bevel=0.014)
    delik = _daire(cx, cy, 0.125, 64)
    plaka(T(_daire(cx, cy, R, 120)), bakir, delik=[T(delik)])
    ustluk(T(_daire(cx, cy, R - 0.055, 120)), ic, kal=0.006, bevel=0.003, delik=[T(delik)])
    dalgali = [(cx + (0.235 + 0.022 * math.sin(4.0 * t) + 0.012 * math.sin(7.0 * t + 1.0)) * math.cos(t),
                cy + (0.225 + 0.022 * math.sin(4.0 * t) + 0.012 * math.sin(7.0 * t + 1.0)) * math.sin(t))
               for t in (2.0 * math.pi * i / 96.0 for i in range(96))]
    ustluk(T(dalgali), beyaz, taban=LT_ON + 0.006, kal=0.012, bevel=0.005, delik=[T(delik)])
    ustluk(T(_daire(cx + 0.125, cy + 0.125, 0.068, 40)), sari, taban=LT_ON + 0.018, kal=0.014, bevel=0.006)
    ustluk(T(_elips(cx + 0.105, cy + 0.145, 0.016, 0.010, 30.0, 16)), beyaz, taban=LT_ON + 0.032, kal=0.004, bevel=0.0015)
    ustluk(T(_kapsul(_yay(cx, cy, R - 0.028, R - 0.028, 110.0, 160.0, 20), 0.010)), M('#F5A66E', 0.3, 0.5), kal=0.006, bevel=0.002)


def harf_l_scooter(x0, zb, H):
    """L (secenek): scooter. Genislik 0.78. Turuncu govde + sele L'nin sirti, ayak tabani L'nin ayagi; altta iki teker,
    govdede krem serit, onde kucuk far."""
    T = _donustur(x0, zb, H)
    govde = M('#FF7A1F', 0.30, 0.50)
    krem = M(KREM, 0.30, 0.50)
    sele = M('#5A3A2E', 0.50, 0.25)
    lastik = M('#3A3440', 0.60, 0.15)
    jant = M('#C9CCD8', 0.25, 0.60)
    far = M('#FFD65A', 0.25, 0.60)
    plaka(T(_kose([(0.0, 0.13, 0.06), (0.78, 0.13, 0.08), (0.78, 0.335, 0.08), (0.27, 0.335, 0.03), (0.27, 0.86, 0.03),
                   (0.0, 0.86, 0.03)])), govde)
    plaka(T(_kose([(-0.025, 0.83, 0.04), (0.30, 0.83, 0.04), (0.32, 0.95, 0.06), (-0.025, 1.0, 0.08)])), sele, on=0.140, bevel=0.03)
    ustluk(T(_kose([(0.07, 0.19, 0.03), (0.70, 0.19, 0.03), (0.70, 0.235, 0.02), (0.20, 0.235, 0.02), (0.20, 0.76, 0.02),
                    (0.07, 0.76, 0.03)])), krem, kal=0.010, bevel=0.004)
    ustluk(T(_dikdortgen(0.715, 0.23, 0.765, 0.31, 0.02)), far, kal=0.010, bevel=0.004)
    for u in (0.15, 0.62):
        plaka(T(_daire(u, 0.12, 0.12, 56)), lastik, on=0.150, bevel=0.022)
        ustluk(T(_daire(u, 0.12, 0.055, 36)), jant, taban=0.150, kal=0.010, bevel=0.004)


def harf_l_baget(x0, zb, H):
    """L (secenek): baget ekmek ve peynir. Genislik 0.78. Dik duran baget L'nin sirti (capraz acik kesikler), yatan uckgen
    peynir dilimi L'nin ayagi (delikleri koyu sari; ust kenarda kabuk)."""
    T = _donustur(x0, zb, H)
    kabuk = M('#D98A3F', 0.45, 0.25)
    kesik = M('#F6D08A', 0.50, 0.20)
    peynir = M('#FFC531', 0.30, 0.45)
    goz = M('#E59A1F', 0.40, 0.30)
    kenar = M('#FFE08A', 0.35, 0.40)
    plaka(T(_kose([(0.20, 0.0, 0.03), (0.78, 0.0, 0.04), (0.78, 0.13, 0.04), (0.20, 0.275, 0.02)])), peynir, y=0.012)
    ustluk(T(_kapsul([(0.26, 0.245), (0.74, 0.125)], 0.012)), kenar, taban=LT_ON - 0.012, kal=0.006, bevel=0.002)
    for u, v, r in ((0.38, 0.12, 0.040), (0.55, 0.075, 0.032), (0.66, 0.06, 0.022), (0.47, 0.20, 0.018)):
        ustluk(T(_daire(u, v, r, 24)), goz, taban=LT_ON - 0.012, kal=0.005, bevel=0.002)
    plaka(T(_kapsul([(0.135, 0.135), (0.135, 0.865)], 0.135, 14)), kabuk, bevel=0.045)
    for z in (0.30, 0.48, 0.66, 0.84):
        ustluk(T(_kapsul([(0.075, z - 0.035), (0.135, z), (0.195, z + 0.035)], 0.016)), kesik, kal=0.008, bevel=0.003)


def harf_l_fis(x0, zb, H):
    """L (secenek): uzun siparis fisi seridi. Genislik 0.76. Ustu yirtik krem kagit serit L'nin sirti, asagida saga kivrilip
    ayagi olur, ucu kucuk rulo; sirtta yazi cizgileri ve kirmizi TOPLAM cizgisi, ayakta barkod."""
    T = _donustur(x0, zb, H)
    kagit = M(KREM, 0.30, 0.50)
    rulo = M('#EDE3D3', 0.35, 0.40)
    yazi = M('#B9B0A6', 0.55, 0.15)
    kirmizi = M('#E5322D', 0.35, 0.40)
    koyu = M('#4A4452', 0.45, 0.30)
    dis = [(0.0, 0.0, 0.08), (0.66, 0.0, 0.0), (0.66, 0.25, 0.0), (0.27, 0.25, 0.04)]
    dis += [(0.27, 0.955, 0.0)] + [(0.27 - 0.27 * k / 6.0, 1.0 if k % 2 else 0.955) for k in range(1, 7)]
    plaka(T(_kose(dis, 8)), kagit)
    plaka(T(_daire(0.635, 0.125, 0.125, 56)), rulo, on=0.140, bevel=0.03)
    sarmal = [(0.635 + (0.02 + 0.08 * t / 540.0) * math.cos(math.radians(t)), 0.125 + (0.02 + 0.08 * t / 540.0) * math.sin(math.radians(t)))
              for t in range(0, 541, 6)]
    ustluk(T(_kapsul(sarmal, 0.007)), yazi, taban=0.140, kal=0.005, bevel=0.002)
    for z, b in ((0.86, 0.20), (0.79, 0.15), (0.72, 0.19), (0.65, 0.13), (0.58, 0.18), (0.51, 0.16)):
        ustluk(T(_cizgi((0.05, z), (0.05 + b, z), 0.010)), yazi, kal=0.006, bevel=0.002)
    ustluk(T(_cizgi((0.05, 0.42), (0.22, 0.42), 0.016)), kirmizi, kal=0.008, bevel=0.003)
    x = 0.28
    for k, g in enumerate((0.012, 0.006, 0.018, 0.008, 0.006, 0.014, 0.010, 0.006, 0.016, 0.008, 0.012, 0.006)):
        ustluk(T(_dikdortgen(x, 0.055, x + g, 0.195, 0.0)), koyu, kal=0.005, bevel=0.0015)
        x += g + 0.010


def harf_e_koli(x0, zb, H):
    """E (secenek): el arabasi ve koliler. Genislik 0.78. Kirmizi el arabasi govdesi E'nin sirti (ustte koyu tutma yeri, altta
    teker ve celik ayak plakasi), uc karton koli kollar (orta kisa); kolilerde koli bandi ve kucuk kirmizi ok etiketi."""
    T = _donustur(x0, zb, H)
    kirmizi = M('#E5322D', 0.30, 0.55)
    koyu = M('#4A4452', 0.45, 0.30)
    karton = M('#D9A066', 0.50, 0.20)
    karton_k = M('#B97E45', 0.55, 0.15)
    bant = M('#F0CF8E', 0.40, 0.30)
    metal = M('#C9CCD8', 0.25, 0.60)
    lastik = M('#3A3440', 0.60, 0.15)
    for z0, z1, x1 in ((0.775, 1.0, 0.76), (0.395, 0.605, 0.66), (0.04, 0.225, 0.78)):
        plaka(T(_dikdortgen(0.17, z0, x1, z1, 0.025)), karton, y=0.012)
        ustluk(T(_cizgi((0.25, z1 - 0.045), (x1 - 0.04, z1 - 0.045), 0.006)), karton_k, taban=LT_ON - 0.012, kal=0.004, bevel=0.0015)
        xm = (0.24 + x1) / 2.0
        ustluk(T(_dikdortgen(xm - 0.035, z0 + 0.012, xm + 0.035, z1 - 0.012, 0.0)), bant, taban=LT_ON - 0.012, kal=0.006, bevel=0.002)
        ok = [(x1 - 0.10, z0 + 0.05), (x1 - 0.06, z0 + 0.05), (x1 - 0.06, z0 + 0.09), (x1 - 0.04, z0 + 0.09), (x1 - 0.08, z0 + 0.135),
              (x1 - 0.12, z0 + 0.09), (x1 - 0.10, z0 + 0.09)]
        ustluk(T(ok), kirmizi, taban=LT_ON - 0.012, kal=0.005, bevel=0.0015)
    plaka(T(_dikdortgen(0.0, 0.06, 0.24, 0.96, 0.05)), kirmizi)
    for z in (0.30, 0.68):
        ustluk(T(_cizgi((0.06, z), (0.18, z), 0.018)), M('#A8231F', 0.45, 0.3), kal=0.006, bevel=0.002)
    plaka(T(_kapsul([(0.05, 0.93), (0.12, 1.05), (0.20, 1.05)], 0.034)), koyu, on=0.140, bevel=0.014)
    plaka(T(_dikdortgen(0.16, 0.0, 0.66, 0.045, 0.012)), metal, on=0.135, bevel=0.012)
    plaka(T(_daire(0.10, 0.10, 0.10, 48)), lastik, on=0.150, bevel=0.02)
    ustluk(T(_daire(0.10, 0.10, 0.045, 32)), metal, taban=0.150, kal=0.010, bevel=0.004)


def harf_e_pizza(x0, zb, H):
    """E (secenek): termal teslimat cantasi ve pizza kutulari. Genislik 0.78. Dik duran kirmizi canta E'nin sirti (krem
    reflektor serit, fermuar cizgisi), cantadan cikan uc karton pizza kutusu kollar (orta kisa); kutularda kapak cizgisi ve
    kucuk pizza dilimi etiketi."""
    T = _donustur(x0, zb, H)
    canta = M('#E5322D', 0.35, 0.45)
    canta_k = M('#A8231F', 0.45, 0.30)
    krem = M(KREM, 0.30, 0.50)
    kutu = M('#E3B57A', 0.50, 0.20)
    kutu_k = M('#C28E52', 0.55, 0.15)
    peynir = M('#FFB52E', 0.32, 0.45)
    sucuk = M('#D8382E', 0.35, 0.40)
    for z0, z1, x1 in ((0.79, 0.985, 0.77), (0.405, 0.595, 0.67), (0.015, 0.21, 0.78)):
        plaka(T(_dikdortgen(0.18, z0, x1, z1, 0.02)), kutu, y=0.012)
        ustluk(T(_cizgi((0.27, z1 - 0.05), (x1 - 0.03, z1 - 0.05), 0.007)), kutu_k, taban=LT_ON - 0.012, kal=0.004, bevel=0.0015)
        u, v = x1 - 0.14, (z0 + z1) / 2.0 - 0.025
        dil = [(u - 0.075, v + 0.045, 0.012), (u + 0.075, v + 0.045, 0.012), (u, v - 0.055, 0.010)]
        ustluk(T(_kose(dil, 6)), peynir, taban=LT_ON - 0.012, kal=0.007, bevel=0.002)
        ustluk(T(_cizgi((u - 0.075, v + 0.052), (u + 0.075, v + 0.052), 0.012)), M('#E39A4C', 0.42, 0.3), taban=LT_ON - 0.012,
               kal=0.009, bevel=0.003)
        for du, dv in ((-0.025, 0.018), (0.022, 0.012), (0.0, -0.018)):
            ustluk(T(_daire(u + du, v + dv, 0.012, 14)), sucuk, taban=LT_ON - 0.005, kal=0.004, bevel=0.0015)
    plaka(T(_dikdortgen(0.0, 0.0, 0.265, 1.0, 0.06)), canta)
    ustluk(T(_dikdortgen(0.09, 0.06, 0.175, 0.94, 0.03)), krem, kal=0.010, bevel=0.004)
    ustluk(T(_cizgi((0.04, 0.95), (0.225, 0.95), 0.010)), canta_k, kal=0.006, bevel=0.002)
    ustluk(T(_dikdortgen(0.20, 0.90, 0.245, 0.985, 0.012)), M('#C9CCD8', 0.25, 0.6), taban=LT_ON + 0.006, kal=0.006, bevel=0.002)


def harf_e_sushi(x0, zb, H):
    """E (secenek): sushi. Genislik 0.78. Dik duran ahsap sunum tahtasi E'nin sirti; kollar: ustte somon nigiri, ortada iki maki
    (kisa kol), altta yumurtali (tamago) nigiri nori kusakli."""
    T = _donustur(x0, zb, H)
    ahsap = M('#D9A066', 0.50, 0.20)
    damar = M('#B97E45', 0.55, 0.15)
    pirinc = M(KREM, 0.45, 0.25)
    somon = M('#FF8A5B', 0.30, 0.50)
    somon_c = M('#FFD2BC', 0.35, 0.40)
    nori = M('#2F3A33', 0.55, 0.15)
    tamago = M('#FFD65A', 0.35, 0.40)
    salatalik = M('#58C25A', 0.40, 0.30)
    # ust: somon nigiri (pirinc + ustte somon dilimi)
    plaka(T(_dikdortgen(0.20, 0.775, 0.74, 0.915, 0.06)), pirinc, y=0.012)
    plaka(T(_kose([(0.18, 0.86, 0.05), (0.77, 0.875, 0.06), (0.78, 1.0, 0.06), (0.19, 0.985, 0.05)])), somon, on=0.140, bevel=0.03)
    for k in range(5):
        a = 0.28 + k * 0.10
        ustluk(T(_cizgi((a, 0.885), (a + 0.05, 0.975), 0.010)), somon_c, taban=0.140, kal=0.005, bevel=0.002)
    # orta: iki maki
    for u in (0.335, 0.555):
        plaka(T(_daire(u, 0.50, 0.105, 48)), nori, y=0.012)
        ustluk(T(_daire(u, 0.50, 0.080, 40)), pirinc, taban=LT_ON - 0.012, kal=0.010, bevel=0.004)
        ustluk(T(_daire(u - 0.015, 0.505, 0.030, 20)), somon, taban=LT_ON - 0.002, kal=0.006, bevel=0.002)
        ustluk(T(_daire(u + 0.028, 0.49, 0.020, 16)), salatalik, taban=LT_ON - 0.002, kal=0.006, bevel=0.002)
    # alt: tamago nigiri
    plaka(T(_dikdortgen(0.20, 0.0, 0.76, 0.12, 0.05)), pirinc, y=0.012)
    plaka(T(_dikdortgen(0.19, 0.085, 0.78, 0.225, 0.04)), tamago, on=0.140, bevel=0.03)
    plaka(T(_dikdortgen(0.44, -0.005, 0.53, 0.235, 0.01)), nori, on=0.150, bevel=0.012)
    # tahta
    plaka(T(_dikdortgen(0.0, 0.0, 0.245, 1.0, 0.05)), ahsap)
    for u, a, b in ((0.07, 0.08, 0.55), (0.15, 0.35, 0.92), (0.10, 0.62, 0.88), (0.18, 0.08, 0.30)):
        ustluk(T(_kapsul([(u + 0.008 * math.sin(z * 9.0), z) for z in [a + (b - a) * i / 20.0 for i in range(21)]], 0.007)), damar,
               kal=0.004, bevel=0.0015)


# ---- u252: E icin yeni secenekler (kullanici PLEASE'in iki E'si icin kararsiz: "yeni, oyunla alakali, okunakli ve hos E'ler").
# Olculer mevcut E'lerle ayni: sirt ~0..0.26, kollar 0..0.225 / 0.395..0.605 (kisa) / 0.775..1.0. Kollar sirtin arkasindan
# cikar (y +0.012); kolun ustundeki kabartmalar taban LT_ON - 0.012.
def harf_e_telefon(x0, zb, H):
    """E (secenek): siparis telefonu. Genislik 0.78. Dik duran turkuaz kilifli telefon E'nin sirti (krem ekran, turuncu ust
    serit ve "siparis" dugmesi, uygulama satirlari, hoparlor yarigi); kollar ekrandan cikan uc bildirim balonu: ustte krem
    (turuncu simge), ortada yesil (onay isareti; kisa kol), altta sari (turuncu simge)."""
    T = _donustur(x0, zb, H)
    govde = M('#2FB3A3', 0.35, 0.45)
    govde_k = M('#1F7F74', 0.45, 0.30)
    ekran = M('#FFF3DD', 0.35, 0.40)
    turuncu = M('#FF6A2B', 0.30, 0.45)
    koyu = M('#4A4452', 0.45, 0.30)
    yazi = M('#B9B0A6', 0.55, 0.15)
    balonlar = ((0.785, 0.995, 0.77, M(KREM, 0.30, 0.50), turuncu, M('#B9B0A6', 0.55, 0.15), 'nokta'),
                (0.405, 0.595, 0.66, M('#58C25A', 0.40, 0.30), M(KREM, 0.30, 0.50), M('#2F8F45', 0.45, 0.2), 'onay'),
                (0.015, 0.215, 0.78, M('#FFD65A', 0.35, 0.40), turuncu, M('#C9902A', 0.50, 0.2), 'nokta'))
    for z0, z1, x1, renk, simge, cizgi, tur in balonlar:
        zc = (z0 + z1) / 2.0
        plaka(T(_dikdortgen(0.18, z0, x1, z1, 0.075)), renk, y=0.012)
        ustluk(T(_daire(0.36, zc, 0.058, 36)), simge, taban=LT_ON - 0.012, kal=0.010, bevel=0.004)
        if tur == 'onay':
            ustluk(T(_kapsul([(0.333, zc + 0.002), (0.352, zc - 0.020), (0.390, zc + 0.026)], 0.011)), M('#58C25A', 0.40, 0.30),
                   taban=LT_ON - 0.002, kal=0.006, bevel=0.002)
        else:
            ustluk(T(_daire(0.36, zc, 0.022, 20)), M(KREM, 0.30, 0.50), taban=LT_ON - 0.002, kal=0.006, bevel=0.002)
        ustluk(T(_cizgi((0.45, zc + 0.032), (x1 - 0.085, zc + 0.032), 0.013)), cizgi, taban=LT_ON - 0.012, kal=0.006, bevel=0.002)
        ustluk(T(_cizgi((0.45, zc - 0.032), (0.45 + (x1 - 0.085 - 0.45) * 0.6, zc - 0.032), 0.013)), cizgi, taban=LT_ON - 0.012,
               kal=0.006, bevel=0.002)
    # telefon
    plaka(T(_dikdortgen(0.0, 0.0, 0.27, 1.0, 0.075)), govde)
    ustluk(T(_dikdortgen(0.032, 0.085, 0.238, 0.915, 0.035)), ekran, kal=0.010, bevel=0.004)
    ustluk(T(_dikdortgen(0.050, 0.800, 0.220, 0.890, 0.025)), turuncu, taban=LT_ON + 0.010, kal=0.006, bevel=0.002)
    for z, b in ((0.715, 0.15), (0.640, 0.11), (0.565, 0.14), (0.490, 0.09), (0.415, 0.13), (0.340, 0.10)):
        ustluk(T(_cizgi((0.065, z), (0.065 + b, z), 0.012)), yazi, taban=LT_ON + 0.010, kal=0.005, bevel=0.002)
    ustluk(T(_dikdortgen(0.055, 0.150, 0.215, 0.240, 0.040)), turuncu, taban=LT_ON + 0.010, kal=0.008, bevel=0.003)
    ustluk(T(_cizgi((0.105, 0.957), (0.165, 0.957), 0.010)), koyu, kal=0.005, bevel=0.002)
    ustluk(T(_daire(0.135, 0.042, 0.020, 18)), govde_k, kal=0.005, bevel=0.002)


def harf_e_tabela(x0, zb, H):
    """E (secenek): yon tabelasi (teslimat yonu). Genislik 0.80. Celik direk E'nin sirti (ustte top, altta koyu taban, parlak
    serit), kollar diregin arkasindan saga bakan uc ok tabela: ustte yesil (ev simgesi), ortada sari (konum noktasi; kisa
    kol), altta mercan (canta simgesi); her tabelada ince krem cerceve ve direge bagli koyu kelepce."""
    T = _donustur(x0, zb, H)
    direk = M('#7A7F93', 0.30, 0.55)
    direk_a = M('#C9CCD8', 0.25, 0.60)
    koyu = M('#4A4452', 0.45, 0.30)
    krem = M(KREM, 0.30, 0.50)
    tabelalar = ((0.785, 0.985, 0.80, M('#33A35C', 0.35, 0.40), 'ev'),
                 (0.410, 0.590, 0.68, M('#FFC531', 0.30, 0.45), 'konum'),
                 (0.075, 0.255, 0.80, M('#E5574B', 0.35, 0.40), 'canta'))
    for z0, z1, x1, renk, simge in tabelalar:
        zc = (z0 + z1) / 2.0
        d = _kose([(0.10, z0, 0.03), (x1 - 0.085, z0, 0.012), (x1, zc, 0.018), (x1 - 0.085, z1, 0.012), (0.10, z1, 0.03)], 7)
        plaka(T(d), renk, y=0.012)
        dis, ic = _kaydir(d, -0.020), _kaydir(d, -0.034)
        if len(dis) >= 3 and len(ic) >= 3:
            ustluk(T(dis), krem, taban=LT_ON - 0.012, kal=0.006, bevel=0.002, delik=[T(ic)])
        u = 0.37 if x1 > 0.7 else 0.36
        if simge == 'ev':
            ustluk(T([(u - 0.055, zc - 0.045, 0.006), (u + 0.055, zc - 0.045, 0.006), (u + 0.055, zc + 0.010, 0.0),
                      (u + 0.072, zc + 0.010, 0.006), (u, zc + 0.062, 0.008), (u - 0.072, zc + 0.010, 0.006), (u - 0.055, zc + 0.010, 0.0)]),
                   krem, taban=LT_ON - 0.012, kal=0.008, bevel=0.003)
            ustluk(T(_dikdortgen(u - 0.016, zc - 0.045, u + 0.016, zc - 0.005, 0.006)), renk, taban=LT_ON - 0.004, kal=0.004, bevel=0.0015)
        elif simge == 'konum':
            ustluk(T(_damla(u, zc + 0.012, 0.042, 0.075, -90.0, 36)), koyu, taban=LT_ON - 0.012, kal=0.008, bevel=0.003)
            ustluk(T(_daire(u, zc + 0.012, 0.016, 16)), renk, taban=LT_ON - 0.004, kal=0.004, bevel=0.0015)
        else:
            ustluk(T(_kapsul(_yay(u, zc + 0.025, 0.028, 0.030, 0.0, 180.0, 12), 0.009)), krem, taban=LT_ON - 0.012, kal=0.006, bevel=0.002)
            ustluk(T(_dikdortgen(u - 0.055, zc - 0.050, u + 0.055, zc + 0.028, 0.012)), krem, taban=LT_ON - 0.012, kal=0.008, bevel=0.003)
        # ok yonunde iki kisa cizgi (yol cizgisi gibi)
        for k in range(2):
            a = u + 0.10 + k * 0.10
            if a + 0.06 < x1 - 0.10:
                ustluk(T(_cizgi((a, zc), (a + 0.06, zc), 0.014)), krem, taban=LT_ON - 0.012, kal=0.006, bevel=0.002)
    plaka(T(_dikdortgen(0.065, 0.02, 0.205, 0.975, 0.02)), direk, on=0.140, bevel=0.030)
    ustluk(T(_cizgi((0.100, 0.08), (0.100, 0.92), 0.012)), direk_a, taban=0.140, kal=0.006, bevel=0.002)
    for z0, z1, _, _, _ in tabelalar:
        zc = (z0 + z1) / 2.0
        ustluk(T(_dikdortgen(0.055, zc - 0.032, 0.215, zc + 0.032, 0.012)), koyu, taban=0.140, kal=0.008, bevel=0.003)
    plaka(T(_daire(0.135, 0.985, 0.068, 40)), direk_a, on=0.150, bevel=0.025)
    plaka(T(_dikdortgen(0.0, 0.0, 0.27, 0.060, 0.025)), koyu, on=0.150, bevel=0.016)


def _e_dis(x_ust=0.76, x_orta=0.66, x_alt=0.78, sirt=0.26, r=0.04):
    """Dolu E'nin dis konturu (kose yaricapli; uc kol)."""
    return [(0.0, 0.0, r + 0.01), (x_alt, 0.0, r), (x_alt, 0.225, r), (sirt, 0.225, 0.02), (sirt, 0.395, 0.02), (x_orta, 0.395, r),
            (x_orta, 0.605, r), (sirt, 0.605, 0.02), (sirt, 0.775, 0.02), (x_ust, 0.775, r), (x_ust, 1.0, r), (0.0, 1.0, r + 0.01)]


def harf_e_cikolata(x0, zb, H):
    """E (secenek): cikolata bar. Genislik 0.80. Tek parca sutlu cikolata E (sirt bir sira, kollar iki sira kabarik kare; ust
    kolun ucu isirilmis), sirtin alti kirmizi ambalajda (krem serit, ustunde yirtik gumus folyo)."""
    T = _donustur(x0, zb, H)
    cik = M('#6B3820', 0.40, 0.40)
    kare = M('#8F4E2C', 0.35, 0.45)
    parlak = M('#B8724A', 0.30, 0.50)
    ambalaj = M('#E5322D', 0.30, 0.55)
    krem = M(KREM, 0.30, 0.50)
    folyo = M('#D9DCE8', 0.22, 0.70)
    d = _e_dis()[:9] + [(0.745, 0.775, 0.0)]
    d += _yay(0.805, 0.838, 0.064, 0.064, 247.0, 118.0, 16)[1:] + _yay(0.805, 0.950, 0.064, 0.064, 242.0, 128.0, 14)[1:]
    d += [(0.0, 1.0, 0.05)]
    plaka(T(d), cik)
    kareler = []
    for z0, z1 in ((0.800, 0.975), (0.618, 0.762), (0.420, 0.580)):
        kareler.append((0.042, z0, 0.218, z1))
    for z0, z1, xs in ((0.800, 0.975, (0.295, 0.495)), (0.420, 0.580, (0.295, 0.475)), (0.025, 0.200, (0.295, 0.495))):
        for xa in xs:
            kareler.append((xa, z0, xa + 0.175 if xa < 0.47 else min(xa + 0.175, 0.625 if z0 > 0.4 and z0 < 0.5 else 0.70), z1))
    for xa, za, xb, zb_ in kareler:
        ustluk(T(_dikdortgen(xa, za, xb, zb_, 0.018)), kare, kal=0.014, bevel=0.006)
        ustluk(T(_cizgi((xa + 0.03, zb_ - 0.028), (xb - 0.05, zb_ - 0.028), 0.008)), parlak, taban=LT_ON + 0.014, kal=0.004,
               bevel=0.0015)
    # ambalaj (sirtin alti) ve folyo
    folyo_d = [(-0.012, 0.33)] + [(-0.012 + 0.295 * k / 9.0, 0.395 if k % 2 else 0.365) for k in range(1, 9)] + [(0.283, 0.33)]
    plaka(T(folyo_d), folyo, on=0.138, bevel=0.010)
    plaka(T(_dikdortgen(-0.022, -0.02, 0.288, 0.345, 0.03)), ambalaj, on=0.150, bevel=0.022)
    ustluk(T(_dikdortgen(-0.022, 0.135, 0.288, 0.195, 0.0)), krem, taban=0.150, kal=0.006, bevel=0.002)
    ustluk(T(_cizgi((0.02, 0.29), (0.24, 0.29), 0.008)), M('#FF8A80', 0.3, 0.5), taban=0.150, kal=0.004, bevel=0.0015)


def harf_e_dondurma(x0, zb, H):
    """E (secenek): dondurma sandvici. Genislik 0.78. Dik gofret E'nin sirti (kare kafes), kollar gofretin arkasindan cikan uc
    top dondurma: ustte cilekli (renkli serpme), ortada vanilyali (kisa kol, vanilya tanecikleri), altta cikolatali (parca
    cikolata); kenarlari hafif dalgali, alt kenarlarinda sarkan damlalar."""
    T = _donustur(x0, zb, H)
    gofret = M('#D9A35A', 0.50, 0.20)
    gofret_a = M('#EBC17E', 0.50, 0.20)
    toplar = ((0.890, 0.104, 0.76, M('#FF8FB1', 0.35, 0.40), M('#FFC2D4', 0.3, 0.5), 'serpme', (0.44, 0.62)),
              (0.500, 0.100, 0.66, M('#FFF1C9', 0.40, 0.30), M('#FFFFFF', 0.3, 0.5), 'vanilya', (0.52,)),
              (0.110, 0.106, 0.78, M('#8A4A2A', 0.40, 0.35), M('#B06A45', 0.3, 0.5), 'parca', (0.40, 0.66)))
    for zc, h, x1, renk, acik, tur, damlalar in toplar:
        yol = _yeniden([(0.15, zc), (x1 - h, zc)], 0.006)
        boy = _yol_boyu(yol)
        plaka(T(_boru(yol, lambda t, h=h, boy=boy: h * (1.0 + 0.045 * math.sin(t * boy / 0.055 * 2.0 * math.pi)))), renk, y=0.012)
        for u in damlalar:
            plaka(T(_kapsul([(u, zc - h + 0.02), (u, zc - h - 0.035)], 0.024)), renk, on=LT_ON - 0.004, bevel=0.012, y=0.012)
        ustluk(T(_kapsul([(0.32, zc + h * 0.55), (x1 - h - 0.02, zc + h * 0.55)], 0.012)), acik, taban=LT_ON - 0.012, kal=0.006,
               bevel=0.002)
        if tur == 'serpme':
            renkler = (M(KREM, 0.3, 0.5), M('#5BC0EB', 0.3, 0.5), M('#FFD65A', 0.3, 0.5), M('#7ED957', 0.3, 0.5))
            for i, (u, v, a) in enumerate(((0.34, -0.02, 30.0), (0.43, 0.035, -25.0), (0.52, -0.04, 70.0), (0.60, 0.02, -50.0),
                                           (0.68, -0.025, 15.0), (0.38, -0.055, -70.0))):
                c, s_ = math.cos(math.radians(a)) * 0.020, math.sin(math.radians(a)) * 0.020
                ustluk(T(_cizgi((u - c, zc + v - s_), (u + c, zc + v + s_), 0.009)), renkler[i % 4], taban=LT_ON - 0.012, kal=0.006,
                       bevel=0.002)
        elif tur == 'vanilya':
            for u, v in ((0.33, -0.02), (0.40, 0.03), (0.46, -0.035), (0.53, 0.01), (0.58, -0.04)):
                ustluk(T(_elips(u, zc + v, 0.008, 0.005, 20.0, 10)), M('#4A3428', 0.5, 0.2), taban=LT_ON - 0.012, kal=0.004, bevel=0.0015)
        else:
            for u, v in ((0.35, -0.02), (0.45, 0.03), (0.55, -0.035), (0.64, 0.015)):
                ustluk(T(_kose([(u - 0.022, zc + v - 0.016, 0.006), (u + 0.022, zc + v - 0.016, 0.006), (u + 0.004, zc + v + 0.022, 0.006)])),
                       M('#4E2814', 0.5, 0.2), taban=LT_ON - 0.012, kal=0.006, bevel=0.002)
    plaka(T(_dikdortgen(0.0, 0.0, 0.255, 1.0, 0.04)), gofret)
    for i in range(3):
        for j in range(13):
            xa, za = 0.030 + i * 0.072, 0.030 + j * 0.0728
            ustluk(T(_dikdortgen(xa, za, xa + 0.052, za + 0.052, 0.008)), gofret_a, kal=0.008, bevel=0.003)


def harf_e_para(x0, zb, H):
    """E (secenek): cuzdan ve banknotlar (kazanc). Genislik 0.78. Dik duran kahve deri cuzdan E'nin sirti (kenarlarda acik
    dikis, ortada kayis ve celik citcit), kollar cuzdandan tasan yesil banknot desteleri (arkada ikinci banknot; ince cerceve,
    ortada madalyon, koselerde nokta); orta kol kisa."""
    T = _donustur(x0, zb, H)
    deri = M('#8A5A33', 0.45, 0.30)
    deri_k = M('#6E4426', 0.50, 0.25)
    dikis = M('#E8C99A', 0.45, 0.25)
    metal = M('#C9CCD8', 0.25, 0.60)
    para = M('#7CC47F', 0.40, 0.30)
    para_k = M('#5FAE66', 0.45, 0.25)
    cerceve = M('#4E9A57', 0.45, 0.25)
    acik = M('#B5E3B2', 0.40, 0.30)
    for z0, z1, x1 in ((0.790, 0.990, 0.77), (0.410, 0.590, 0.66), (0.020, 0.215, 0.78)):
        plaka(T(_dikdortgen(0.16, z0 + 0.025, x1 - 0.035, z1 + 0.012, 0.014)), para_k, on=0.100, bevel=0.012, y=0.028)
        plaka(T(_dikdortgen(0.18, z0, x1, z1, 0.014)), para, y=0.012)
        dis = _dikdortgen(0.30, z0 + 0.022, x1 - 0.022, z1 - 0.022, 0.010)
        ic = _dikdortgen(0.312, z0 + 0.034, x1 - 0.034, z1 - 0.034, 0.006)
        ustluk(T(dis), cerceve, taban=LT_ON - 0.012, kal=0.005, bevel=0.0015, delik=[T(ic)])
        zc, xm = (z0 + z1) / 2.0, (0.30 + x1) / 2.0
        ustluk(T(_elips(xm, zc, 0.062, 0.058, 0.0, 32)), acik, taban=LT_ON - 0.012, kal=0.008, bevel=0.003)
        ustluk(T(_elips(xm, zc, 0.030, 0.030, 0.0, 24)), cerceve, taban=LT_ON - 0.004, kal=0.004, bevel=0.0015)
        for u, v in ((0.34, z1 - 0.055), (x1 - 0.06, z0 + 0.055)):
            ustluk(T(_daire(u, v, 0.016, 14)), cerceve, taban=LT_ON - 0.012, kal=0.005, bevel=0.0015)
    plaka(T(_dikdortgen(0.0, 0.0, 0.27, 1.0, 0.06)), deri)
    z = 0.06
    while z < 0.95:
        for u in (0.038, 0.232):
            ustluk(T(_cizgi((u, z), (u, z + 0.03), 0.006)), dikis, kal=0.004, bevel=0.0015)
        z += 0.058
    plaka(T(_dikdortgen(0.10, 0.44, 0.30, 0.56, 0.05)), deri_k, on=0.145, bevel=0.022)
    ustluk(T(_daire(0.24, 0.50, 0.030, 24)), metal, taban=0.145, kal=0.008, bevel=0.003)


def harf_e_catal(x0, zb, H):
    """E (secenek): peceteye sarili catal, kasik, bicak. Genislik 0.80. Kirmizi-krem kareli pecete E'nin sirti; kollar
    pecetenin arkasindan cikan gumus catal (ustte, dort dis), kasik (ortada, kisa kol) ve bicak (altta, ucu yukari kivrik)."""
    T = _donustur(x0, zb, H)
    pecete = M('#E5322D', 0.40, 0.35)
    kare = M('#FFF3DD', 0.45, 0.25)
    gumus = M('#D9DCE8', 0.22, 0.70)
    golge = M('#AEB3C4', 0.30, 0.50)
    parlak = M('#F7F8FC', 0.20, 0.70)
    # catal: sap, bas (yuvarlak omuzlu) ve dort dis (ince parcalar: kucuk bevel, yoksa bevel'e sigmaz)
    plaka(T(_kapsul([(0.16, 0.8875), (0.47, 0.8875)], 0.040)), gumus, on=0.120, bevel=0.016, y=0.012)
    plaka(T(_kose([(0.43, 0.862, 0.02), (0.53, 0.795, 0.05), (0.62, 0.795, 0.0), (0.62, 0.980, 0.0), (0.53, 0.980, 0.05),
                   (0.43, 0.913, 0.02)], 9)), gumus, on=0.120, bevel=0.016, y=0.012)
    for k in range(4):
        zc = 0.815 + k * 0.0503
        plaka(T(_kapsul([(0.60, zc), (0.79 - (0.015 if k in (0, 3) else 0.0), zc)], 0.017)), gumus, on=0.120, bevel=0.010, y=0.012)
    ustluk(T(_cizgi((0.20, 0.905), (0.45, 0.905), 0.009)), parlak, taban=0.120 - 0.012, kal=0.004, bevel=0.0015)
    # kasik
    plaka(T(_kapsul([(0.16, 0.50), (0.44, 0.50)], 0.038)), gumus, on=0.120, bevel=0.016, y=0.012)
    plaka(T(_elips(0.545, 0.50, 0.120, 0.100, 0.0, 48)), gumus, y=0.012)
    ustluk(T(_elips(0.555, 0.495, 0.088, 0.070, 0.0, 40)), golge, taban=LT_ON - 0.012, kal=0.005, bevel=0.002)
    ustluk(T(_kapsul(_yay(0.555, 0.495, 0.060, 0.045, 110.0, 160.0, 10), 0.010)), parlak, taban=LT_ON - 0.007, kal=0.004, bevel=0.0015)
    # bicak
    plaka(T(_kapsul([(0.16, 0.110), (0.42, 0.110)], 0.050)), gumus, y=0.012)
    plaka(T(_kose([(0.38, 0.035, 0.01), (0.66, 0.035, 0.06), (0.79, 0.12, 0.03), (0.80, 0.205, 0.01), (0.38, 0.195, 0.01)], 9)),
          gumus, y=0.012)
    ustluk(T(_cizgi((0.44, 0.165), (0.74, 0.165), 0.010)), parlak, taban=LT_ON - 0.012, kal=0.004, bevel=0.0015)
    for u in (0.24, 0.33):
        ustluk(T(_daire(u, 0.110, 0.016, 14)), golge, taban=LT_ON - 0.012, kal=0.004, bevel=0.0015)
    # pecete
    plaka(T(_dikdortgen(0.0, 0.0, 0.27, 1.0, 0.045)), pecete)
    for i in range(3):
        for j in range(11):
            if (i + j) % 2:
                xa, za = 0.012 + i * 0.082, 0.012 + j * 0.0887
                ustluk(T(_dikdortgen(xa, za, xa + 0.082, za + 0.0887, 0.006)), kare, kal=0.006, bevel=0.002)


def harf_e_burger(x0, zb, H):
    """E (secenek): yan yatmis hamburger. Genislik 0.78. Susamli ust ekmek (kubbesi solda) E'nin sirti; kollar ekmegin
    arkasindan cikan katlar: ustte izgara izli kofte, ortada sarkan uclu peynir (kisa kol), altta dalgali marul ve domates."""
    T = _donustur(x0, zb, H)
    ekmek = M('bun', 0.38, 0.35)
    ekmek_a = M('#F7C07A', 0.40, 0.30)
    susam = M('#FFE8BD', 0.45, 0.20)
    kofte = M('#8A4A24', 0.55, 0.15)
    izgara = M('#5E2E14', 0.60, 0.10)
    peynir = M('#FFC531', 0.30, 0.45)
    marul = M('#4CC257', 0.40, 0.30)
    marul_k = M('#3FA34D', 0.45, 0.20)
    domates = M('#E5322D', 0.30, 0.45)
    # kofte
    plaka(T(_dikdortgen(0.16, 0.785, 0.76, 0.990, 0.09)), kofte, on=0.135, bevel=0.035, y=0.012)
    for u in (0.36, 0.48, 0.60):
        ustluk(T(_cizgi((u - 0.03, 0.83), (u + 0.03, 0.945), 0.012)), izgara, taban=0.135 - 0.012, kal=0.005, bevel=0.002)
    # peynir: kisa kol, alt kenardan iki sivri uc sarkar
    plaka(T(_kose([(0.16, 0.410, 0.0), (0.34, 0.410, 0.01), (0.39, 0.345, 0.012), (0.44, 0.410, 0.01), (0.54, 0.410, 0.01),
                   (0.58, 0.360, 0.012), (0.62, 0.410, 0.01), (0.66, 0.410, 0.02), (0.66, 0.595, 0.02), (0.16, 0.595, 0.0)], 7)),
          peynir, y=0.012)
    ustluk(T(_daire(0.47, 0.52, 0.022, 16)), M('#E9A91F', 0.40, 0.30), taban=LT_ON - 0.012, kal=0.005, bevel=0.002)
    ustluk(T(_daire(0.58, 0.49, 0.015, 14)), M('#E9A91F', 0.40, 0.30), taban=LT_ON - 0.012, kal=0.005, bevel=0.002)
    # marul (dalgali) + domates dilimi
    n = 36
    ust = [(0.16 + 0.58 * i / n, 0.215 + 0.014 * math.sin(i / n * math.pi * 8.0)) for i in range(n + 1)]
    alt = [(0.74 - 0.58 * i / n, 0.012 + 0.014 * math.sin(i / n * math.pi * 9.0 + 0.6)) for i in range(n + 1)]
    sag = [(0.74 + 0.04 * math.sin(math.pi * k / 8.0), 0.215 - 0.203 * k / 8.0) for k in range(1, 8)]
    plaka(T(ust + sag + alt), marul, y=0.012)
    ustluk(T(_kapsul([(0.30, 0.11), (0.48, 0.12), (0.66, 0.105)], 0.010)), marul_k, taban=LT_ON - 0.012, kal=0.005, bevel=0.002)
    plaka(T(_kapsul([(0.20, 0.205), (0.62, 0.205)], 0.040)), domates, on=0.130, bevel=0.02, y=0.020)
    # ekmek (kubbe solda)
    plaka(T([(0.27, 0.0, 0.05), (0.27, 1.0, 0.05)] + _yay(0.15, 0.5, 0.15, 0.5, 90.0, 270.0, 60)[1:-1]), ekmek, bevel=0.05)
    ustluk(T(_kapsul(_yay(0.15, 0.5, 0.105, 0.43, 125.0, 165.0, 14), 0.014)), ekmek_a, kal=0.006, bevel=0.002)
    for u, v, a in ((0.08, 0.30, 70.0), (0.17, 0.42, 100.0), (0.07, 0.56, 85.0), (0.18, 0.66, 75.0), (0.10, 0.80, 60.0),
                    (0.19, 0.18, 95.0), (0.11, 0.12, 110.0), (0.20, 0.88, 80.0)):
        ustluk(T(_elips(u, v, 0.018, 0.009, a, 14)), susam, kal=0.006, bevel=0.002)


def harf_e_waffle(x0, zb, H):
    """E (secenek): waffle. Genislik 0.78. Tek parca altin waffle E (kare cukurlu kafes), ust kolda eriyen tereyagi, sirttan
    asagi akan akcaagac surubu."""
    T = _donustur(x0, zb, H)
    hamur = M('#EDB25A', 0.45, 0.25)
    cukur = M('#C9822F', 0.50, 0.20)
    yag = M('#FFE9A8', 0.35, 0.40)
    surup = M('#9A4A1C', 0.25, 0.60)
    surup_a = M('#C9773E', 0.25, 0.60)
    plaka(T(_e_dis(r=0.05)), hamur)
    # cukurlar: duzgun kafes (adim 0.095, cukur 0.066), kenardan e iceride kalan E'ye kirpilir (kenarlarda yarim cukur)
    e = 0.042
    parcalar = [(e, e, 0.26 - e, 1.0 - e)] + [(e, za + e, x1 - e, zb_ - e) for za, zb_, x1 in
                                              ((0.0, 0.225, 0.78), (0.395, 0.605, 0.66), (0.775, 1.0, 0.76))]
    adim, cg = 0.095, 0.066
    for i in range(9):
        for j in range(11):
            xa, za = 0.020 + i * adim, 0.020 + j * adim
            for px0, pz0, px1, pz1 in parcalar:
                a0, b0, a1, b1 = max(xa, px0), max(za, pz0), min(xa + cg, px1), min(za + cg, pz1)
                if a1 - a0 >= 0.022 and b1 - b0 >= 0.022:
                    ustluk(T(_dikdortgen(a0, b0, a1, b1, 0.008)), cukur, kal=0.004, bevel=0.0015)
    # tereyagi: ust kolda hafif egik kare, alt kenari eriyik
    ustluk(T(_kose([(0.43, 0.835, 0.02), (0.56, 0.825, 0.02), (0.565, 0.945, 0.02), (0.435, 0.955, 0.02)])), yag, kal=0.022, bevel=0.008)
    ustluk(T(_kapsul([(0.40, 0.815), (0.50, 0.808), (0.60, 0.818)], 0.016)), yag, kal=0.010, bevel=0.004)
    # surup: sirtin ustunden asagi dalgali akar, ucunda damla
    yol = [(0.13 + 0.035 * math.sin(i / 40.0 * math.pi * 3.0), 0.97 - 0.78 * i / 40.0) for i in range(41)]
    ustluk(T(_boru(yol, lambda t: 0.034 + 0.010 * math.sin(t * math.pi * 5.0))), surup, kal=0.012, bevel=0.005)
    ustluk(T(_daire(0.13, 0.165, 0.040, 24)), surup, kal=0.012, bevel=0.005)        # akintinin ucunda damla
    ustluk(T(_kapsul([(0.115 + 0.035 * math.sin(i / 12.0 * math.pi), 0.90 - 0.20 * i / 12.0) for i in range(13)], 0.007)), surup_a,
           taban=LT_ON + 0.012, kal=0.004, bevel=0.0015)


# ---- u252: R icin yeni secenekler (kullanici: "R harfleri icin de yeni tasarimlar"). Olculer _r_dis / _r_delik ile ayni:
# sirt 0..0.25, kase (merkez 0.50, 0.715; 0.32 x 0.285; alti z 0.43), bacak (0.36, 0.40)-(0.58, 0) / (0.62, 0.45)-(0.86, 0).
def _r_govde():
    """R'nin sirt + kase konturu (bacaksiz)."""
    return [(0.0, 0.0, 0.03), (0.25, 0.0, 0.02), (0.25, 0.43, 0.0)] + _yay(0.50, 0.715, 0.32, 0.285, -90.0, 90.0, 60) + [(0.0, 1.0, 0.03)]


def _r_bacak():
    """R'nin bacagi (kasenin altindan saga asagi)."""
    return [(0.36, 0.45, 0.02), (0.58, 0.0, 0.02), (0.86, 0.0, 0.02), (0.64, 0.47, 0.02)]


def harf_r_canta(x0, zb, H):
    """R (secenek): teslimat cantasi. Genislik 0.86. Turuncu canta sirt + kase (yuvarlak; delik krem cerceveli pencere,
    ustte tutma kulpu, kasede fermuar dikisi, altta sari reflektor serit), koyu turuncu askisi bacak (celik toka)."""
    T = _donustur(x0, zb, H)
    canta = M('#FF6A2B', 0.35, 0.40)
    koyu = M('#C2481A', 0.45, 0.25)
    krem = M(KREM, 0.30, 0.50)
    metal = M('#C9CCD8', 0.25, 0.60)
    refl = M('#FFE08A', 0.25, 0.60)
    plaka(T(_kose(_r_bacak())), koyu, y=0.012)
    plaka(T(_dikdortgen(0.50, 0.17, 0.76, 0.26, 0.025)), metal, on=0.140, bevel=0.014)
    ustluk(T(_dikdortgen(0.56, 0.195, 0.70, 0.235, 0.012)), koyu, taban=0.140, kal=0.005, bevel=0.002)
    plaka(T(_kapsul(_yay(0.42, 0.98, 0.14, 0.085, 180.0, 0.0, 30), 0.028)), koyu, on=0.110, bevel=0.014, y=0.02)
    dk = _kose(_r_delik())
    plaka(T(_r_govde()), canta, delik=[T(_r_delik())])
    ustluk(T(_kaydir(dk, 0.040)), krem, kal=0.014, bevel=0.005, delik=[T(dk)])
    for a in range(70, -80, -14):
        p = (0.50 + 0.255 * math.cos(math.radians(a)), 0.715 + 0.225 * math.sin(math.radians(a)))
        q = (0.50 + 0.255 * math.cos(math.radians(a - 7)), 0.715 + 0.225 * math.sin(math.radians(a - 7)))
        ustluk(T(_cizgi(p, q, 0.007)), koyu, kal=0.005, bevel=0.002)
    ustluk(T(_dikdortgen(0.045, 0.255, 0.205, 0.315, 0.02)), refl, kal=0.010, bevel=0.004)
    ustluk(T(_dikdortgen(0.045, 0.085, 0.205, 0.145, 0.02)), refl, kal=0.010, bevel=0.004)


def harf_r_igne(x0, zb, H):
    """R (secenek): konum ignesi. Genislik 0.80. Kirmizi R: kase ignenin basi (delik krem halkali), bacak sivri igne ucu;
    sirtta krem kesikli yol cizgisi, kasenin sol ustunde parlama."""
    T = _donustur(x0, zb, H)
    kirmizi = M('#F2493F', 0.28, 0.60)
    parlak = M('#FF8F7E', 0.30, 0.50)
    krem = M(KREM, 0.40, 0.30)
    dis = ([(0.0, 0.0, 0.03), (0.25, 0.0, 0.02), (0.25, 0.40, 0.0), (0.36, 0.40, 0.02), (0.74, 0.0, 0.012), (0.64, 0.46, 0.04)] +
           _yay(0.50, 0.715, 0.32, 0.285, -58.0, 90.0, 60)[1:] + [(0.0, 1.0, 0.03)])
    plaka(T(dis), kirmizi, delik=[T(_r_delik())])
    dk = _kose(_r_delik())
    ustluk(T(_kaydir(dk, 0.036)), krem, kal=0.014, bevel=0.005, delik=[T(dk)])
    ustluk(T(_kapsul(_yay(0.50, 0.715, 0.27, 0.235, 100.0, 140.0, 16), 0.016)), parlak, kal=0.008, bevel=0.003)
    for z in (0.08, 0.26, 0.44, 0.62, 0.80):
        ustluk(T(_cizgi((0.125, z), (0.125, z + 0.09), 0.020)), krem, kal=0.008, bevel=0.003)


def harf_r_rulo(x0, zb, H):
    """R (secenek): siparis fisi rulosu. Genislik 0.86. Kase yandan gorunen kagit rulo (gri karton gobek = delik, sarmal
    cizgiler), sirt rulodan sola sarkan fis seridi (yazi satirlari, kirmizi toplam, alti yirtik), bacak rulodan saga asagi
    akan serit (ucu yirtik)."""
    T = _donustur(x0, zb, H)
    kagit = M(KREM, 0.30, 0.50)
    rulo = M('#F1E6D3', 0.35, 0.40)
    sarmal = M('#D8CDBD', 0.45, 0.25)
    gobek = M('#B9B0A6', 0.55, 0.15)
    yazi = M('#B9B0A6', 0.55, 0.15)
    kirmizi = M('#E5322D', 0.35, 0.40)
    # sirt seridi (rulonun arkasinda), alti yirtik
    d = [(0.25, 0.04)] + [(0.25 - 0.25 * k / 6.0, 0.0 if k % 2 else 0.04) for k in range(1, 7)] + [(0.0, 0.90, 0.0), (0.25, 0.90, 0.0)]
    plaka(T(d), kagit, y=0.012)
    for z, b in ((0.42, 0.16), (0.35, 0.12), (0.28, 0.17), (0.21, 0.10)):
        ustluk(T(_cizgi((0.04, z), (0.04 + b, z), 0.011)), yazi, taban=LT_ON - 0.012, kal=0.005, bevel=0.002)
    ustluk(T(_cizgi((0.04, 0.12), (0.21, 0.12), 0.016)), kirmizi, taban=LT_ON - 0.012, kal=0.006, bevel=0.002)
    # bacak seridi, ucu yirtik
    b = [(0.40, 0.46), (0.70, 0.50)]
    uc = [(0.86 - 0.28 * k / 6.0 + (0.012 if k % 2 else 0.0), 0.0 if k % 2 == 0 else 0.035) for k in range(7)]
    plaka(T([b[0]] + uc[::-1] + [b[1]]), kagit, y=0.012)
    for k, (s0, s1) in enumerate(((0.25, 0.72), (0.30, 0.62), (0.35, 0.70))):
        a0 = (0.47 + 0.06 * k + (0.64 - 0.47) * 0.0, 0.40)
        p0 = (0.44 + 0.075 * k, 0.40)
        p1 = (p0[0] + 0.16, p0[1] - 0.30)
        ustluk(T(_cizgi(p0, p1, 0.010)), yazi, taban=LT_ON - 0.012, kal=0.005, bevel=0.002)
    # rulo (kase): elips, ortada karton gobek deligi
    delik = _daire(0.50, 0.715, 0.085, 48)
    plaka(T(_elips(0.50, 0.715, 0.32, 0.285, 0.0, 120)), rulo, delik=[T(delik)])
    ustluk(T(_daire(0.50, 0.715, 0.125, 48)), gobek, kal=0.010, bevel=0.004, delik=[T(delik)])
    for r in (0.17, 0.215, 0.26):
        ustluk(T(_kapsul(_yay(0.50, 0.715, r * 1.12, r, 200.0, 470.0 - r * 200.0, 50), 0.006)), sarmal, kal=0.004, bevel=0.0015)


def harf_r_sos(x0, zb, H):
    """R (secenek): hardal sisesi ve ketcap. Genislik 0.84. Sari hardal sisesi R'nin sirti (kirmizi kapak ve uc, krem etiket),
    siseden cikan kalin ketcap cizgisi kaseyi cizer, ikinci ketcap cizgisi bacak olur (ucu damla)."""
    T = _donustur(x0, zb, H)
    hardal = M('#FFC531', 0.30, 0.50)
    hardal_k = M('#E9A91F', 0.40, 0.30)
    kapak = M('#E5322D', 0.30, 0.50)
    ketcap = M('#D8382E', 0.22, 0.65)
    parlak = M('#FF8A80', 0.25, 0.60)
    krem = M(KREM, 0.30, 0.50)
    w = 0.085
    kase = _yeniden([(0.18, 0.912)] + _yay(0.50, 0.715, 0.32 - w, 0.285 - w, 90.0, -90.0, 60) + [(0.18, 0.515)], 0.008)
    plaka(T(_kapsul(kase, w, 12)), ketcap, y=0.012)
    bacak = _yeniden(_bez_zincir([(0.42, 0.52, -40.0, 0.0, 0.18), (0.76, 0.08, -70.0, 0.18, 0.0)], 30), 0.008)
    plaka(T(_boru(bacak, lambda t: 0.075 + 0.012 * t)), ketcap, y=0.020)
    for yol, d in ((kase, 0.045), (bacak, 0.040)):
        for p in _parlak_seritler(yol, d, 0.06, _yol_boyu(yol) - 0.06):
            ustluk(T(_kapsul(p, 0.012)), parlak, taban=LT_ON - 0.012, kal=0.006, bevel=0.002)
    # sise
    plaka(T(_dikdortgen(0.0, 0.0, 0.25, 0.80, 0.07)), hardal)
    ustluk(T(_dikdortgen(0.03, 0.22, 0.22, 0.55, 0.04)), krem, kal=0.010, bevel=0.004)
    ustluk(T(_cizgi((0.06, 0.385), (0.19, 0.385), 0.022)), kapak, taban=LT_ON + 0.010, kal=0.006, bevel=0.002)
    ustluk(T(_cizgi((0.05, 0.08), (0.05, 0.70), 0.012)), M('#FFE08A', 0.3, 0.5), kal=0.005, bevel=0.002)
    plaka(T(_kose([(0.02, 0.77, 0.02), (0.23, 0.77, 0.02), (0.20, 0.88, 0.02), (0.05, 0.88, 0.02)])), kapak, on=0.140, bevel=0.02)
    plaka(T(_kose([(0.095, 0.87, 0.0), (0.155, 0.87, 0.0), (0.137, 1.0, 0.012), (0.113, 1.0, 0.012)])), kapak, on=0.130, bevel=0.012)
    ustluk(T(_cizgi((0.06, 0.80), (0.19, 0.80), 0.008)), M('#A8231F', 0.45, 0.3), taban=0.140, kal=0.004, bevel=0.0015)
    _ = hardal_k


def harf_r_kurabiye(x0, zb, H):
    """R (secenek): cikolata parcacikli kurabiye. Genislik 0.86. Altin kurabiye R (delikli), uzerinde duzensiz koyu cikolata
    parcalari, acik firin izleri ve kenara yakin ince parlama."""
    T = _donustur(x0, zb, H)
    hamur = M('#D9A35A', 0.50, 0.20)
    acik = M('#EFC27E', 0.50, 0.20)
    cikolata = M('#5A2E18', 0.40, 0.35)
    plaka(T(_r_dis()), hamur, delik=[T(_r_delik())])
    rnd = random.Random(252)
    for u, v in ((0.10, 0.88), (0.15, 0.64), (0.08, 0.40), (0.17, 0.18), (0.09, 0.06), (0.36, 0.92), (0.62, 0.90), (0.72, 0.66),
                 (0.40, 0.50), (0.53, 0.30), (0.70, 0.12), (0.62, 0.48)):
        n = 7
        r0 = 0.030 + 0.012 * rnd.random()
        pts = [(u + r0 * (0.75 + 0.4 * rnd.random()) * math.cos(2 * math.pi * k / n), v + r0 * (0.75 + 0.4 * rnd.random()) * math.sin(2 * math.pi * k / n))
               for k in range(n)]
        ustluk(T(_kose([(x, z, 0.012) for x, z in pts], 5)), cikolata, kal=0.014, bevel=0.005)
    for u, v, a in ((0.20, 0.76, 30.0), (0.11, 0.52, -20.0), (0.46, 0.96, 10.0), (0.75, 0.80, 70.0), (0.64, 0.24, -30.0), (0.13, 0.28, 50.0)):
        ustluk(T(_elips(u, v, 0.022, 0.010, a, 14)), acik, kal=0.005, bevel=0.002)


def harf_r_bisiklet(x0, zb, H):
    """R (secenek): kurye bisikleti. Genislik 0.86. Turkuaz sele borusu R'nin sirti (ustte koyu sele, altta celik disli),
    turkuaz kadro borusu kaseyi cizer, on catal bacak olur; bacagin ucunda kucuk on teker."""
    T = _donustur(x0, zb, H)
    kadro = M('#2FB3A3', 0.35, 0.45)
    kadro_a = M('#7FDCCF', 0.30, 0.50)
    sele = M('#5A3A2E', 0.50, 0.25)
    lastik = M('#3A3440', 0.60, 0.15)
    celik = M('#C9CCD8', 0.25, 0.60)
    w = 0.075
    kase = _yeniden([(0.12, 0.905)] + _yay(0.48, 0.715, 0.30 - w, 0.265 - w, 90.0, -90.0, 60) + [(0.12, 0.525)], 0.008)
    plaka(T(_kapsul(kase, w, 12)), kadro, y=0.012)
    plaka(T(_kapsul([(0.42, 0.52), (0.70, 0.16)], 0.085)), kadro, bevel=0.020, y=0.020)
    for p in _parlak_seritler(kase, 0.040, 0.06, _yol_boyu(kase) - 0.06):
        ustluk(T(_kapsul(p, 0.011)), kadro_a, taban=LT_ON - 0.012, kal=0.006, bevel=0.002)
    plaka(T(_daire(0.72, 0.135, 0.140, 64)), lastik, on=0.150, bevel=0.025)
    ustluk(T(_daire(0.72, 0.135, 0.075, 48)), celik, taban=0.150, kal=0.010, bevel=0.004)
    ustluk(T(_daire(0.72, 0.135, 0.026, 20)), lastik, taban=0.160, kal=0.006, bevel=0.002)
    plaka(T(_kapsul([(0.125, 0.10), (0.125, 0.90)], 0.105)), kadro)
    ustluk(T(_cizgi((0.075, 0.18), (0.075, 0.84), 0.014)), kadro_a, kal=0.006, bevel=0.002)
    plaka(T(_kose([(-0.05, 0.91, 0.04), (0.30, 0.90, 0.04), (0.32, 0.985, 0.03), (0.0, 1.04, 0.05)])), sele, on=0.150, bevel=0.012)
    disli = []
    for k in range(48):
        r = 0.105 if (k // 2) % 2 == 0 else 0.088
        disli.append((0.125 + r * math.cos(2 * math.pi * k / 48), 0.11 + r * math.sin(2 * math.pi * k / 48)))
    plaka(T(disli), celik, on=0.145, bevel=0.010)
    ustluk(T(_daire(0.125, 0.11, 0.045, 28)), M('#8E93A6', 0.35, 0.5), taban=0.145, kal=0.006, bevel=0.002)


def harf_r_koli(x0, zb, H):
    """R (secenek): karton koli. Genislik 0.86. Karton R (delikli), sirt boyunca koli bandi, kasede krem etiket (kirmizi
    yukari oklar), bacakta katlama cizgisi."""
    T = _donustur(x0, zb, H)
    karton = M('#D9A066', 0.50, 0.20)
    karton_k = M('#B97E45', 0.55, 0.15)
    bant = M('#F0CF8E', 0.40, 0.30)
    krem = M(KREM, 0.30, 0.50)
    kirmizi = M('#E5322D', 0.30, 0.55)
    plaka(T(_r_dis()), karton, delik=[T(_r_delik())])
    ustluk(T(_dikdortgen(0.075, 0.0, 0.175, 1.0, 0.0)), bant, kal=0.008, bevel=0.003)
    for z in (0.12, 0.88):
        ustluk(T(_cizgi((0.085, z), (0.165, z), 0.005)), M('#D9B46E', 0.45, 0.2), taban=LT_ON + 0.008, kal=0.003, bevel=0.001)
    ustluk(T(_dikdortgen(0.62, 0.62, 0.76, 0.86, 0.02)), krem, kal=0.010, bevel=0.004)
    for u in (0.655, 0.725):
        ustluk(T([(u - 0.022, 0.73), (u - 0.008, 0.73), (u - 0.008, 0.66), (u + 0.008, 0.66), (u + 0.008, 0.73), (u + 0.022, 0.73),
                  (u, 0.79)]), kirmizi, taban=LT_ON + 0.010, kal=0.004, bevel=0.0015)
    ustluk(T(_cizgi((0.645, 0.82), (0.735, 0.82), 0.008)), kirmizi, taban=LT_ON + 0.010, kal=0.004, bevel=0.0015)
    ustluk(T(_cizgi((0.47, 0.30), (0.78, 0.12), 0.008)), karton_k, kal=0.004, bevel=0.0015)
    ustluk(T(_cizgi((0.30, 0.52), (0.30, 0.43), 0.006)), karton_k, kal=0.004, bevel=0.0015)


# u250: harf secenekleri. Her harfin listesi: (ad, cizen, genislik); cizen None = yazi tipinin duz harfi. Kod: harf + sira (R1 = scooter).
LT_SECENEK = {
    'O': [('burger', harf_burger, 1.10), ('duz', None, 0.0)],
    # u252: R4-R10 yeni (duz harf 3. sirada kalir)
    'R': [('scooter', harf_r_scooter, 0.86), ('kask', harf_r_kask, 0.86), ('duz', None, 0.0),
          ('canta', harf_r_canta, 0.86), ('igne', harf_r_igne, 0.80), ('rulo', harf_r_rulo, 0.86), ('sos', harf_r_sos, 0.84),
          ('kurabiye', harf_r_kurabiye, 0.86), ('bisiklet', harf_r_bisiklet, 0.86), ('koli', harf_r_koli, 0.86)],
    'D': [('doner', harf_doner, 0.92), ('duz', None, 0.0)],
    # u251: E5-E7, P5-P7, L5-L7 yeni (duz harf 4. sirada kalir: eski kodlar degismez)
    'E': [('fis', harf_fis, 0.76), ('sandvic', harf_sandvic, 0.76), ('sis', harf_sis, 0.80), ('duz', None, 0.0),
          ('koli', harf_e_koli, 0.78), ('pizza', harf_e_pizza, 0.78), ('sushi', harf_e_sushi, 0.78),
          # u252: E8-E15 yeni
          ('telefon', harf_e_telefon, 0.78), ('tabela', harf_e_tabela, 0.80), ('cikolata', harf_e_cikolata, 0.80),
          ('dondurma', harf_e_dondurma, 0.78), ('para', harf_e_para, 0.78), ('catal', harf_e_catal, 0.80),
          ('burger', harf_e_burger, 0.78), ('waffle', harf_e_waffle, 0.78)],
    'P': [('igne', harf_igne, 0.88), ('lolipop', harf_lolipop, 0.86), ('dondurma', harf_dondurma, 0.86), ('duz', None, 0.0),
          ('kesici', harf_p_kesici, 0.88), ('canta', harf_p_canta, 0.88), ('tava', harf_p_tava, 0.88)],
    'L': [('patates', harf_patates, 0.74), ('kombo', harf_kombo, 0.80), ('catal', harf_catal, 0.80), ('duz', None, 0.0),
          ('scooter', harf_l_scooter, 0.78), ('baget', harf_l_baget, 0.78), ('fis', harf_l_fis, 0.76)],
    'A': [('pizza', harf_pizza, 1.06), ('pizza_halka', harf_pizza_halka, 1.06), ('koni', harf_koni, 1.06), ('duz', None, 0.0)],
    # u251: S secenekleri; S1 'yol' artik sicak/sade yol, eski gri yol 'yol_eski'
    'S': [('yol', harf_s_yol, LT_S_GEN), ('sosis', harf_s_sosis, LT_S_GEN), ('kivrik', harf_s_kivrik, LT_S_GEN),
          ('sos', harf_s_sos, LT_S_GEN), ('pretzel', harf_s_pretzel, LT_S_GEN), ('kablo', harf_s_kablo, LT_S_GEN + 0.14),
          ('yol_eski', harf_yol, 0.90), ('duz', None, 0.0)],
    '!': [('sise', harf_sise, 0.42), ('duz', None, 0.0)],
}
# yuvalar: (harf, yuva adi); ORDER'da iki R (R1, R2), E1 ORDER'in E'si, E2 / E3 PLEASE'in E'leri
LT_UST_YUVA = [('O', 'O'), ('R', 'R1'), ('D', 'D'), ('E', 'E1'), ('R', 'R2')]
LT_ALT_YUVA = [('P', 'P'), ('L', 'L'), ('E', 'E2'), ('A', 'A'), ('S', 'S'), ('E', 'E3'), ('!', '!')]
# u252: kullanicinin secimi varsayilan: S2 sosis, P5 kesici, L7 fis (once igne / patates / yol); R1 bisiklet (R9), R2 koli (R10) (once scooter / kask)
LT_SECIM_VARSAYILAN = {'O': 'burger', 'R1': 'bisiklet', 'D': 'doner', 'E1': 'fis', 'R2': 'koli', 'P': 'kesici', 'L': 'fis',
                       'E2': 'sandvic', 'A': 'pizza', 'S': 'sosis', 'E3': 'sis', '!': 'sise'}


def _secenek(harf, deger):
    """Harfin secenegi: ad ('scooter') ya da kod ('R1'); bilinmiyorsa ilk secenek."""
    liste = LT_SECENEK[harf]
    d = str(deger or '').strip().lower()
    for i, (ad, cizen, gen) in enumerate(liste):
        if d == ad or d == ("%s%d" % (harf, i + 1)).lower():
            return ad, cizen, gen
    if d:
        log("UYARI logo tema: %s icin bilinmeyen secenek '%s' (%s)" % (harf, deger, ", ".join(a for a, _, _ in liste)))
    return liste[0]


def _satir_tanim(yuvalar):
    """Yuvalardan satir tanimi: [(harf, None | (cizen, genislik)), ...]; secim AYAR['tema_harf'] ile (bos: varsayilan)."""
    secim = dict(LT_SECIM_VARSAYILAN)
    secim.update({str(k): v for k, v in (AYAR.get('tema_harf') or {}).items()})
    cik = []
    for harf, yuva in yuvalar:
        ad, cizen, gen = _secenek(harf, secim.get(yuva))
        cik.append((harf, (cizen, gen) if cizen is not None else None))
    return cik


def _kutu(obs):
    """Nesnelerin (degistiricileri uygulanmis) dunya sinir kutusu, butun noktalardan (sinirlar ornekler; harf olcumu icin tam olan gerek)."""
    guncelle()
    dg = katman().depsgraph
    mn, mx, var = [1e9, 1e9, 1e9], [-1e9, -1e9, -1e9], False
    for ob in obs:
        try:
            ev = ob.evaluated_get(dg)
            me = ev.to_mesh()
        except Exception:
            continue
        try:
            mw = ev.matrix_world
            for v in me.vertices:
                p = mw @ v.co
                var = True
                for i in range(3):
                    mn[i] = min(mn[i], p[i])
                    mx[i] = max(mx[i], p[i])
        finally:
            ev.to_mesh_clear()
    return (tuple(mn), tuple(mx)) if var else ((0.0, 0.0, 0.0), (0.0, 0.0, 0.0))


def _satir_hazirla(tanim, mat):
    """Duz harfleri (tek karakterlik yazi nesneleri, baslangic noktasinda) olusturur ve olcer."""
    ogeler = []
    for ch, tema in tanim:
        if tema is not None:
            ogeler.append(dict(ch=ch, tema=tema))
            continue
        ob = yazi_nesne(ch, 1.0, mat, (0, 0, 0), LT_YUZ, kalinlik=LT_ON - LT_BEVEL, bevel=LT_BEVEL)
        (x0, _, z0), (x1, _, z1) = _kutu([ob])
        ogeler.append(dict(ch=ch, tema=None, ob=ob, mat=mat, x0=x0, x1=x1, z0=z0, z1=z1))
    return ogeler


def _satir_gen(ogeler, H):
    g = float(AYAR['tema_aralik'])
    return sum((o['tema'][1] * H if o['tema'] is not None else o['x1'] - o['x0']) for o in ogeler) + g * (len(ogeler) - 1)


def _satir_kur(ogeler, kok, s, H):
    """Satirin harflerini kok'un altina soldan saga dizer (satir ortasi kok'un merkezinde; taban cizgisi -H / 2).
    u250: duz harflerin derinlik kopyalari (kendi renklerinin koyusu) burada, plakalarinki _derinlik_katmani'nda.
    Donus: on plandaki nesneler."""
    global ROOT
    g = float(AYAR['tema_aralik'])
    x, zb = -_satir_gen(ogeler, H) / 2.0, -H / 2.0
    ana_nesneler = []
    ROOT = kok
    LT['s'] = s
    try:
        for o in ogeler:
            if o['tema'] is None:
                ob = o['ob']
                ob.parent = kok
                lx, lz = x - o['x0'], zb - o['z0']
                ob.location = (lx, 0.0, lz)
                ana_nesneler.append(ob)
                koyu = M(ton(_mat_hex(o['mat']), float(AYAR['tema_derinlik_ton'])), 0.6, 0.1)
                for dx, y, dz in _derinlik_adimlari(s):
                    yazi_nesne(o['ch'], 1.0, koyu, (lx + dx, y, lz + dz), LT_YUZ, kalinlik=LT_DER_KAL / s, ofset=LT_BEVEL)
                x += o['x1'] - o['x0'] + g
            else:
                cizen, gen = o['tema']
                n0 = len(OBJS)
                cizen(x, zb, H)
                ana_nesneler.extend(OBJS[n0:])
                x += gen * H + g
    finally:
        ROOT = None
    return ana_nesneler


def logo_tema_ciz():
    """Temali logo: logo_ciz'in yerlesimi (iki satir, +3 / -2 derece egim, ORDER ~ PLEASE!'in %90'i genisliginde), harfler ayri."""
    beyaz = M('#FFF8EC', 0.30, 0.5)               # u249: ORDER sari degil, sicak krem-beyaz
    turuncu = M('#FF6A2B', 0.22, 0.7)
    LT['der'] = []
    # u250: buyuk harf yuksekligi her zaman ayri bir olcu E'sinden (butun harfler temali olabilir); olcuden sonra silinir
    olcu = yazi_nesne("E", 1.0, beyaz, (0, 0, 0), LT_YUZ, kalinlik=LT_ON - LT_BEVEL, bevel=LT_BEVEL)
    (_, _, ez0), (_, _, ez1) = _kutu([olcu])
    OBJS.remove(olcu)
    bpy.data.objects.remove(olcu, do_unlink=True)
    H = ez1 - ez0                               # buyuk harf yuksekligi (bevel dahil, gorunen)
    if H < 0.2:
        raise RuntimeError("logo tema: harf yuksekligi olculemedi (%.3f)" % H)
    ust_o = _satir_hazirla(_satir_tanim(LT_UST_YUVA), beyaz)
    alt_o = _satir_hazirla(_satir_tanim(LT_ALT_YUVA), turuncu)
    g_ust, g_alt = _satir_gen(ust_o, H), _satir_gen(alt_o, H)
    s_ust = max(0.6, min(1.6, 0.90 * g_alt / max(1e-3, g_ust)))
    bosluk = float(AYAR['tema_satir_bosluk'])
    ust_kok = bos_nesne("Lt_ust", (-0.10, 0.0, bosluk / 2 + H * s_ust / 2), (0.0, math.radians(3.0), 0.0))
    ust_kok.scale = (s_ust, s_ust, s_ust)
    alt_kok = bos_nesne("Lt_alt", (0.10, 0.0, -bosluk / 2 - H / 2), (0.0, math.radians(-2.0), 0.0))
    ust = _satir_kur(ust_o, ust_kok, s_ust, H)
    alt = _satir_kur(alt_o, alt_kok, 1.0, H)
    _derinlik_katmani()
    log("logo tema: H %.3f, ORDER %.2f x %.2f, PLEASE! %.2f, %d nesne" % (H, g_ust, s_ust, g_alt, len(OBJS)))
    if not AYAR['tema_susler']:
        return
    (ux0, _, uz0), (ux1, _, uz1) = _kutu(ust)
    (ax0, _, az0), (ax1, _, az1) = _kutu(alt)
    # siparis fisi: ORDER'in sag ust kosesinin arkasindan cikar (eskisi gibi)
    fis((ux1 - 0.30, 0.55, uz1 - 0.05), math.radians(-16.0))
    # servis zili: hamburgerin solunda; eskisinden biraz kucuk ve uzakta (hamburgerle yarismasin, marulu ortmesin)
    zx, zz = ux0 - 0.74, uz0 + 0.10
    zk = bos_nesne("Am_zil", (zx, -0.05, zz), (0.0, math.radians(-14.0), 0.0))
    zk.scale = (0.9, 0.9, 0.9)
    zil(zk)
    cizgi = M('#FFC531', 0.3, 0.5, emit=0.6)
    for a in (115.0, 140.0, 165.0):
        r0, r1 = 0.95 * 0.81, 1.25 * 0.81
        ca = math.radians(a - 14.0)
        p0 = (zx + math.cos(ca) * r0, -0.05, zz + 0.40 + math.sin(ca) * r0)
        p1 = (zx + math.cos(ca) * r1, -0.05, zz + 0.40 + math.sin(ca) * r1)
        capsule(p0, p1, 0.042, cizgi)
    # teslimat cantasi: ketcap sisesinin saginda, asagida (eski yeri ve boyu)
    ck = bos_nesne("Am_canta", (ax1 + 0.78, -0.25, az0 + 0.12), (math.radians(8.0), 0.0, math.radians(-28.0)))
    ck.scale = (0.78, 0.78, 0.78)
    canta(ck)


# ---- toon hali: RENK x kademe(ISIK)
def _png_oku4(yol, np):
    img = bpy.data.images.load(yol, check_existing=False)
    try:
        w, h = img.size[0], img.size[1]
        a = np.empty(w * h * 4, dtype=np.float32)
        img.pixels.foreach_get(a)
    finally:
        bpy.data.images.remove(img)
    return a.reshape(h, w, 4)


def _png_yaz4(yol, dizi, np):
    h, w = dizi.shape[0], dizi.shape[1]
    img = bpy.data.images.new("Lt_toon", w, h, alpha=True)
    try:
        try:
            img.alpha_mode = 'STRAIGHT'
        except Exception:
            pass
        img.pixels.foreach_set(np.clip(dizi, 0.0, 1.0).astype(np.float32).ravel())
        img.filepath_raw = yol
        img.file_format = 'PNG'
        img.save()
    finally:
        bpy.data.images.remove(img)
    mb = os.path.getsize(yol) / 1048576.0 if os.path.exists(yol) else 0.0
    log("yazildi %s (%dx%d, %.1f MB)" % (yol, w, h, mb))


def tema_toon_birlestir(renk, isik, np):
    """renk, isik: (h, w, 4) goruntu degerleri (duz alfa). Donus: (h, w, 4) toon logo.
    Isik ciziminin parlakligi (dogrusal) on yuzun parlakligina (en kalabalik deger: harflerin kameraya bakan duz yuzleri)
    oranlanir; AYAR['toon_esik'] bu oranin sinirlari. Boylece gunesin gucu / pozlama esikleri kaydirmaz."""
    h, w = min(renk.shape[0], isik.shape[0]), min(renk.shape[1], isik.shape[1])
    a = renk[:h, :w, :3].astype(np.float32)
    alfa = renk[:h, :w, 3].astype(np.float32)
    li = isik[:h, :w, :3].astype(np.float32)
    lin = np.where(li <= 0.04045, li / 12.92, ((li + 0.055) / 1.055) ** 2.4)
    l = lin[:, :, 0] * 0.2126 + lin[:, :, 1] * 0.7152 + lin[:, :, 2] * 0.0722
    opak = alfa > 0.98
    ref = 0.5
    if opak.any():
        hist, kenar = np.histogram(l[opak], bins=128, range=(0.0, 1.0))
        hist[:6] = 0                                   # golgedeki / isik almayan yuzler referans olmasin
        if hist.max() > 0:
            b = int(hist.argmax())
            ref = float(kenar[b] + kenar[b + 1]) / 2.0
    ref = max(ref, 0.05)
    e1, e2, e3 = (float(x) * ref for x in AYAR['toon_esik'][:3])
    g = max(1e-4, float(AYAR['toon_gecis']) * ref)

    def adim(t):
        x = np.clip((l - (t - g)) / (2.0 * g), 0.0, 1.0)
        return (x * x * (3.0 - 2.0 * x))[:, :, None]
    w1, w2, w3 = adim(e1), adim(e2), adim(e3)
    w2 = np.minimum(w1, w2)
    w3 = np.minimum(w2, w3)
    p = float(AYAR['toon_parlak'])
    if p <= 0.0:
        w3 = w3 * 0.0
    golge, orta, acik = (np.array([float(x) for x in AYAR[k][:3]], dtype=np.float32) for k in ('toon_golge', 'toon_orta', 'toon_acik'))
    gri = a.mean(axis=2, keepdims=True)
    a = np.clip(gri + (a - gri) * float(AYAR['toon_doygunluk']), 0.0, 1.0)
    duz = np.clip(a * acik, 0.0, 1.0)
    s = a * golge * (1.0 - w1) + a * orta * (w1 - w2) + duz * (w2 - w3) + (duz + (1.0 - duz) * p) * w3
    # u249: beyaz/krem yuzeyler golgede koyu laciverde degil soguk acik gri-lavantaya iner (ayni kademe sinirlari)
    b0, b1 = (float(x) for x in AYAR['toon_beyaz_esik'][:2])
    mb = np.clip((a.min(axis=2, keepdims=True) - b0) / max(1e-4, b1 - b0), 0.0, 1.0)
    if mb.max() > 0.0:
        bg_, bo_ = (np.array([int(str(AYAR[k]).lstrip('#')[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], dtype=np.float32)
                    for k in ('toon_beyaz_golge', 'toon_beyaz_orta'))
        sb = bg_ * (1.0 - w1) + bo_ * (w1 - w2) + duz * (w2 - w3) + (duz + (1.0 - duz) * p) * w3
        s = s * (1.0 - mb) + sb * mb
    s = np.clip(s, 0.0, 1.0)
    tb = np.array([float(x) for x in AYAR['toon_taban'][:3]], dtype=np.float32)
    s = s + (1.0 - s) * tb
    cik = np.zeros((h, w, 4), dtype=np.float32)
    cik[:, :, :3] = s
    cik[:, :, 3] = alfa
    # tamamen saydam piksellerin rengi: golge katmaninin rengi (doku suzulurken kenarda acik renk sacagi olmasin)
    bos = alfa < (1.0 / 255.0)
    kenar_rengi = np.array([int(str(AYAR['toon_golge_renk']).lstrip('#')[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], dtype=np.float32)
    cik[bos, :3] = kenar_rengi * golge
    cik[bos, 3] = 0.0
    log("toon logo: on yuz isigi %.3f, esikler %.3f / %.3f / %.3f" % (ref, e1, e2, e3))
    return cik


def _duz_isikli(m, renk=None):
    """Malzemeyi yalniz kendi duz rengini yayan hale getirir (RENK cizimi). renk: '#rrggbb' verilirse o renk."""
    nt = m.node_tree
    if nt is None:
        return
    b = nt.nodes.get("Principled BSDF")
    cikis = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None)
    if cikis is None or (b is None and renk is None):
        return
    c = (*hx(renk), 1.0) if renk else tuple(b.inputs["Base Color"].default_value)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = c
    em.inputs["Strength"].default_value = 1.0
    nt.links.new(em.outputs[0], cikis.inputs["Surface"])


def logo_tema_toon(isiklar, bg, px, py, hedef):
    """Kurulu logo sahnesinin toon cizimi (normal cizimden SONRA cagrilir: malzemeleri kalici olarak degistirir)."""
    import numpy as np
    y_renk, y_isik = os.path.join(OUT_DIR, "logo_toon_renk.png"), os.path.join(OUT_DIR, "logo_toon_isik.png")
    vs, cy = SC.view_settings, SC.cycles
    gorunum(('Standard',))                      # renkler ve isik miktari egri uygulanmadan
    vs.exposure = 0.0
    try:
        vs.gamma = 1.0
    except Exception:
        pass
    ornek = int(AYAR['toon_ornek'])

    def cycles_ayar(**kw):
        for ad, deger in kw.items():
            try:
                setattr(cy, ad, deger)
            except Exception as e:
                log("cycles ayari", ad, e)
    # 1) RENK: her malzeme kendi duz rengini yayar; isik, golge, yansima yok
    # u250: murekkep / golge katmani yok: her malzeme (derinlik kopyalari dahil) kendi rengini yayar
    gorulen = set()
    for ob in OBJS:
        for m in getattr(ob.data, "materials", None) or []:
            if m is not None and m.name not in gorulen:
                gorulen.add(m.name)
                _duz_isikli(m)
    for lo in isiklar:
        lo.hide_render = True
    if bg:
        bg.inputs[1].default_value = 0.0
    cycles_ayar(use_denoising=False, max_bounces=0, use_adaptive_sampling=False)
    ciz(y_renk, px, py, ornek)
    # 2) ISIK: butun yuzeyler ayni mat beyaz, tek sert gunes + az ortam isigi
    beyaz = bpy.data.materials.new("Lt_beyaz")
    _MADE['materials'].append(beyaz)
    try:
        beyaz.use_nodes = True
    except Exception:
        pass
    pb = beyaz.node_tree.nodes.get("Principled BSDF")
    pb.inputs["Base Color"].default_value = (0.8, 0.8, 0.8, 1.0)
    pb.inputs["Roughness"].default_value = 1.0
    set_in(pb, ("Specular IOR Level", "Specular"), 0.0)
    set_in(pb, ("Coat Weight", "Clearcoat"), 0.0)
    ld = bpy.data.lights.new("Lt_gunes", 'SUN')
    ld.energy = float(AYAR['toon_gunes'])
    try:
        ld.angle = math.radians(float(AYAR['toon_gunes_aci']))
    except Exception:
        pass
    _MADE['lights'].append(ld)
    lo = bpy.data.objects.new("Lt_gunes", ld)
    SC.collection.objects.link(lo)
    lo.rotation_euler = Vector(AYAR['toon_gunes_yon']).normalized().to_track_quat('-Z', 'Y').to_euler()
    EKSTRA.append(lo)
    if bg:
        bg.inputs[0].default_value = (1.0, 1.0, 1.0, 1.0)
        bg.inputs[1].default_value = float(AYAR['toon_ortam'])
    cycles_ayar(max_bounces=1)
    katman().material_override = beyaz
    try:
        ciz(y_isik, px, py, ornek)
    finally:
        katman().material_override = None
    _png_yaz4(hedef, tema_toon_birlestir(_png_oku4(y_renk, np), _png_oku4(y_isik, np), np), np)


def tema_ana(cam, cd, bg):
    """KURYE_LOGO=tema: yalniz temali logo (normal + toon). ana()'nin kurdugu sahne, kamera ve Cycles ayarlariyla."""
    r = SC.render
    t1 = time.time()
    r.film_transparent = True
    r.image_settings.color_mode = 'RGBA'
    gorunum(('Khronos PBR Neutral', 'Standard'))
    SC.view_settings.exposure = AYAR['logo_pozlama']
    if bg:
        bg.inputs[0].default_value = (0.85, 0.82, 0.92, 1)
        bg.inputs[1].default_value = 0.35
    logo_tema_ciz()
    isiklar = logo_isiklari()
    px, py = logo_kamera(cam, cd, float(AYAR['tema_pay']), 5000)
    y_normal = os.path.join(CIKTI, "logo_tema.png")
    ciz(y_normal, px, py, int(AYAR['ornek_logo']))
    bp = px / max(1e-6, float(cd.ortho_scale))        # u250: satir biriminin piksel karsiligi (kontur ve golge icin)
    try:
        _tema_son_islem_dosya(y_normal, bp)
    except Exception:
        log("HATA logo tema son islem (normal)\n" + traceback.format_exc())
    log("ok logo tema %d nesne %.1fs" % (len(OBJS), time.time() - t1))
    toon_klasor = os.path.join(_kok, "Resources", "UI", "AnaMenuToon") if _kok else OUT_DIR
    os.makedirs(toon_klasor, exist_ok=True)
    y_toon = os.path.join(toon_klasor, "logo.png")
    try:
        logo_tema_toon(isiklar, bg, px, py, y_toon)
        _tema_son_islem_dosya(y_toon, bp)
        log("ok logo tema toon %.1fs" % (time.time() - t1))
    except Exception:
        log("HATA logo tema toon\n" + traceback.format_exc())
        y_toon = None
    try:
        _tema_kirp([y for y in (y_normal, y_toon) if y and os.path.exists(y)])
    except Exception:
        log("HATA logo tema kirpma (kirpilmadan kaldi)\n" + traceback.format_exc())


def _tema_bulanik(x, r, np):
    """2B dizinin kutu bulanikligi (yaricap r piksel; iki eksende, kenarlar sifirla dolar)."""
    r = int(r)
    if r <= 0:
        return x
    k = 2 * r + 1
    for eks in (0, 1):
        pad = [(0, 0), (0, 0)]
        pad[eks] = (r + 1, r)
        c = np.cumsum(np.pad(x, pad), axis=eks, dtype=np.float64)
        x = ((c[k:, :] - c[:-k, :]) if eks == 0 else (c[:, k:] - c[:, :-k])) / float(k)
    return x.astype(np.float32)


def _tema_son_islem(d, bp, np):
    """u250: cizimden sonra (normal ve toon): harflerin disina cok ince notr kontur ve altina yumusak, notr, dusuk opaklikta golge.
    d: (h, w, 4) duz alfa; bp: satir biriminin piksel karsiligi. Eskiden bunun yerine kalin koyu mor murekkep + golge katmani vardi."""
    d = d.astype(np.float32)
    a, rgb = d[:, :, 3], d[:, :, :3]

    def renk(k):
        return np.array([int(str(AYAR[k]).lstrip('#')[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], dtype=np.float32)
    # kontur: alfanin r piksellik (kenar yumusatmali) genislemesi
    r = float(AYAR['tema_kontur']) * bp
    dil = a.copy()
    if r > 0.05:
        R = int(math.ceil(r + 0.5))
        for oy in range(-R, R + 1):
            for ox in range(-R, R + 1):
                wgt = min(1.0, max(0.0, r + 0.5 - math.hypot(ox, oy)))
                if wgt > 0.0 and (ox or oy):
                    dil = np.maximum(dil, np.roll(np.roll(a, oy, axis=0), ox, axis=1) * wgt)
    # golge: genisletilmis alfanin kaydirilmis, bulaniklastirilmis hali
    op = float(AYAR['tema_golge_opak'])
    sa = np.zeros_like(a)
    if op > 0.0:
        gx, gy = (float(v) for v in AYAR['tema_golge'][:2])
        sh = np.roll(np.roll(dil, int(round(-gy * bp)), axis=0), int(round(gx * bp)), axis=1)
        rb = max(1, int(round(float(AYAR['tema_golge_yaricap']) * bp / 1.7)))
        for _ in range(3):
            sh = _tema_bulanik(sh, rb, np)
        sa = np.clip(sh, 0.0, 1.0) * op
    K, G = renk('tema_kontur_renk'), renk('tema_golge_renk')
    a1 = dil + sa * (1.0 - dil)
    c1 = (K[None, None, :] * dil[:, :, None] + G[None, None, :] * (sa * (1.0 - dil))[:, :, None]) / np.maximum(a1, 1e-6)[:, :, None]
    a2 = a + a1 * (1.0 - a)
    c2 = (rgb * a[:, :, None] + c1 * (a1 * (1.0 - a))[:, :, None]) / np.maximum(a2, 1e-6)[:, :, None]
    cik = np.zeros_like(d)
    cik[:, :, :3] = np.where(a2[:, :, None] > 1e-6, c2, K[None, None, :])
    cik[:, :, 3] = a2
    return np.clip(cik, 0.0, 1.0)


def _tema_son_islem_dosya(yol, bp):
    import numpy as np
    _png_yaz4(yol, _tema_son_islem(_png_oku4(yol, np), bp, np), np)


def _tema_kirp(yollar):
    """u248: logolari saydam kenarlarindan ayni dikdortgenle kirpar (iki dosyanin alfa kutularinin birlesimi + tema_kirp_pay):
    logo bosluksuz ve ortali, normal ile toon ayni boyda kalir."""
    import numpy as np
    if not yollar:
        return
    diziler = [_png_oku4(y, np) for y in yollar]
    h, w = min(d.shape[0] for d in diziler), min(d.shape[1] for d in diziler)
    dolu = np.zeros((h, w), dtype=bool)
    for d in diziler:
        dolu |= d[:h, :w, 3] > (1.5 / 255.0)
    sat, sut = np.where(dolu.any(axis=1))[0], np.where(dolu.any(axis=0))[0]
    if len(sat) == 0 or len(sut) == 0:
        log("UYARI logo tema: resim bos, kirpilmadi")
        return
    p = int(AYAR['tema_kirp_pay'])
    y0, y1 = max(0, int(sat[0]) - p), min(h, int(sat[-1]) + 1 + p)
    x0, x1 = max(0, int(sut[0]) - p), min(w, int(sut[-1]) + 1 + p)
    for y, d in zip(yollar, diziler):
        _png_yaz4(y, d[y0:y1, x0:x1], np)
        log("logo tema kirpildi: %s %dx%d -> %dx%d" % (os.path.basename(y), w, h, x1 - x0, y1 - y0))


# ------------------------------------------------------------------ (b) arka plan: aksamustu sokak
# u192b: yalniz oyunun kendi dukkan adlari (Data/GameData.cs); gercek markaya cok benzeyenler (Starbocks, McDanold's, KFG,
# Pizza Hat, Fish & Ships, Sparx) tabelaya yazilmaz
# u196: sahne bastan. Eskisi kutu kutuydu (duz kutu binalar, duz siyah pencereler, duz tabelalar, duz isik). Simdi:
#   - cepheler parcali (cephe_parcalari): pencere ve vitrin bosluklari gercekten girintili; sove, denizlik, lento, kayitli
#     kasa, perde, panjur, balkon (korkuluk), cicek kasasi, klima, yagmur borusu, disli korniz, kat silmesi
#   - dukkanlar: boyali ahsap cephe, pilastrlar, saydam vitrin cami, icerde raflar ve urunler (ic isik disari vurur),
#     kapi (kol, tekmelik, ust pencere), cerceveli tabela ve tup neon (duvara renk vurur), kivrimli kumas tente (dalgali etek)
#   - zemin: islak asfalt (su birikintileri lambalari ve neonlari yansitir), parke kaldirim, bordur, yaya gecidi, rogar
#   - isik: alcak aksam gunesi + sokak lambalarinin isik havuzlari + sokagin ustunde ampul dizileri + hafif sis (hacim)
#   - kamera: alan derinligi (odak on plandaki scooter'da; arka plan hafif bulanik)
#   - render sonrasi (son_islem, numpy): parlama (bloom) + kose karartma; ayrica alt ekranlar icin arka_bulanik.png
# Ayrinti duzeyi kameraya uzakliga gore (detay 2 / 1 / 0): uzaktaki binalarda korkuluk cubugu, dis, perde yok.
TABELALAR = ["BURGER QUEEN", "KEBAB KING", "SUSHI SAMURAI", "MARKET 24", "NON-STOP GYROS", "CORNER SHOP", "MINI MART",
             "VILLA GOURMET", "DAY & NIGHT MARKET", "STATION SNACK BAR"]
NEON = ['#FF5A7A', '#5AD0F0', '#FFC83A', '#6EE07A', '#FF9A3C', '#F2C090']
# (ana renk, ikinci tugla rengi)
CEPHE = [('#B5563C', '#9C4632'), ('#C9A27A', '#B98F66'), ('#7E8C6A', '#6E7C5C'), ('#D9C7A6', '#CDB894'),
         ('#8C5A6E', '#7A4C60'), ('#5E7186', '#516378'), ('#C8794A', '#B66A3E')]
TENTE = [('#C8473A', '#F4EBDD'), ('#2F7D5B', '#F4EBDD'), ('#22507A', '#F2E6D0'), ('#E0A030', '#3A2A20'), ('#7A3E6A', '#F4EBDD')]
# boyali ahsap dukkan cepheleri (koyu, doygun: vitrin isigi one ciksin)
DUKKAN = ['#1F3A32', '#1E2C44', '#4A1F26', '#26242C', '#3A2A1E', '#2C3A3E']
PERDE = ['#D9C7A6', '#B86A5A', '#7E8C6A', '#C9B8D0', '#E8DCC0', '#8A6E5A']
X_CEPHE = 7.2      # cephe duzlemi (|x|)
Z_KALDIRIM = 0.18  # kaldirimin ustu
Z_ZEMIN_KAT = 4.4  # zemin katin (dukkan) yuksekligi
Z_KAT = 3.1        # ust katlarin yuksekligi


def ton(renk, k):
    """'#rrggbb' rengini k ile carpar (k < 1 koyu, k > 1 acik)."""
    h = renk.lstrip('#')
    return '#%02X%02X%02X' % tuple(max(0, min(255, int(round(int(h[i:i + 2], 16) * k)))) for i in (0, 2, 4))


def duz_golge(ob):
    """Pahsiz (bevel = 0) kutular duz golgelensin: puruzsuz golgeleme kose normallerini yuvarlar, yuzeyde gecis lekesi olur."""
    try:
        for p in ob.data.polygons:
            p.use_smooth = False
    except Exception:
        pass
    return ob


def blok(size, mat, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.0, seg=2):
    """box() ile ayni; pahsizsa duz golgeli. Bu bolumdeki butun kutular bununla (hud_simgeler.py'nin kutu()'su baska sey)."""
    ob = box(size, mat, loc, rot, bevel, seg)
    if bevel <= 0:
        duz_golge(ob)
    return ob


def guvenli(ad, fn, *a, **kw):
    """Bir ayrinti kurulamazsa (surum farki, hata) sahnenin geri kalani yine cizilsin."""
    try:
        return fn(*a, **kw)
    except Exception:
        log("UYARI %s kurulamadi:\n%s" % (ad, traceback.format_exc()))
        return None


# ---- dugum yardimcilari (Blender surumleri arasinda soket adlari degisebiliyor: ada gore, yoksa ilk soket)
def cik(node, *adlar):
    for a in adlar:
        if a in node.outputs:
            return node.outputs[a]
    return node.outputs[0]


def gir(node, *adlar):
    for a in adlar:
        if a in node.inputs:
            return node.inputs[a]
    return node.inputs[0]


def _bagla(nt, v, hedef):
    """v: soket (baglanir), sayi ya da '#rrggbb' (varsayilan deger)."""
    if isinstance(v, (int, float)):
        hedef.default_value = v
    elif isinstance(v, str):
        hedef.default_value = (*hx(v), 1)
    else:
        nt.links.new(v, hedef)


def dunya_konum(nt, eksen='XYZ'):
    """Dunya konumundan doku koordinati: parcali cephelerde doku parcadan parcaya kesintisiz devam eder.
    'YZ' yan cepheler, 'XZ' karsi cepheler, 'XY' zemin (iki boyutlu dokular icin), 'XYZ' gurultu icin."""
    g = nt.nodes.new("ShaderNodeNewGeometry")
    if eksen == 'XYZ':
        return g.outputs["Position"]
    ay = nt.nodes.new("ShaderNodeSeparateXYZ")
    bi = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(g.outputs["Position"], ay.inputs[0])
    a, c = (("Y", "Z") if eksen == 'YZ' else ("X", "Z") if eksen == 'XZ' else ("X", "Y"))
    nt.links.new(ay.outputs[a], bi.inputs[0])
    nt.links.new(ay.outputs[c], bi.inputs[1])
    return bi.outputs[0]


def nesne_konum(nt):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    return tc.outputs["Object"]


def gurultu(nt, vektor, olcek, detay=4.0, puruz=0.55):
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = olcek
    set_in(nz, ("Detail",), detay)
    set_in(nz, ("Roughness",), puruz)
    if vektor is not None:
        nt.links.new(vektor, nz.inputs["Vector"])
    return cik(nz, "Fac", "Factor")


def aralik(nt, deger, a0, a1, b0, b1):
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = a0
    mr.inputs["From Max"].default_value = a1
    mr.inputs["To Min"].default_value = b0
    mr.inputs["To Max"].default_value = b1
    nt.links.new(deger, mr.inputs["Value"])
    return mr.outputs["Result"]


def islem(nt, tur, a, b):
    """Math dugumu (MULTIPLY, ADD, SUBTRACT...); a, b soket ya da sayi."""
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = tur
    _bagla(nt, a, n.inputs[0])
    _bagla(nt, b, n.inputs[1])
    return n.outputs[0]


def renk_karistir(nt, fac, a, b, tur='MIX'):
    """Iki rengi karistirir (fac: soket ya da sayi; a, b: soket ya da '#rrggbb')."""
    try:
        n = nt.nodes.new("ShaderNodeMixRGB")
        n.blend_type = tur
        f, ia, ib, o = n.inputs[0], n.inputs[1], n.inputs[2], n.outputs[0]
    except Exception:
        n = nt.nodes.new("ShaderNodeMix")
        n.data_type = 'RGBA'
        n.blend_type = tur
        f, ia, ib, o = n.inputs[0], n.inputs[6], n.inputs[7], n.outputs[2]
    _bagla(nt, fac, f)
    _bagla(nt, a, ia)
    _bagla(nt, b, ib)
    return o


def kabart(nt, b, yukseklik, guc=0.3, mesafe=0.02):
    """Yukseklik degerinden kabartma (bump): geometriye dokunmadan yuzeye doku derinligi."""
    bp = nt.nodes.new("ShaderNodeBump")
    gir(bp, "Strength").default_value = guc
    set_in(bp, ("Distance",), mesafe)
    nt.links.new(yukseklik, gir(bp, "Height"))
    nt.links.new(cik(bp, "Normal"), b.inputs["Normal"])
    return bp


def cikis_dugumu(nt):
    o = nt.nodes.get("Material Output")
    if o is None:
        for n in nt.nodes:
            if n.type == 'OUTPUT_MATERIAL':
                return n
    return o


# ---- malzemeler
def serit_mat(r1, r2, adet=2.4, puruz=0.8):
    """Tente kumasi: dunya Y ekseni boyunca metrede `adet` cift serit + ince dokuma kabartmasi."""
    k = ('serit2', r1, r2, adet)
    if k in _MATS:
        return _MATS[k]
    m, nt, b = _yeni_mat("Am_serit", r1, puruz)
    set_in(b, ("Coat Weight", "Clearcoat"), 0.0)
    try:
        p = dunya_konum(nt)
        ay = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(p, ay.inputs[0])
        kes = nt.nodes.new("ShaderNodeMath")
        kes.operation = 'FRACT'
        nt.links.new(islem(nt, 'MULTIPLY', ay.outputs["Y"], adet), kes.inputs[0])
        cr = _rampa(nt, [(0.0, r1), (0.5, r2)], sabit=True)
        nt.links.new(kes.outputs[0], gir(cr, "Fac", "Factor"))
        kir = gurultu(nt, p, 1.4, 4.0)
        renk = renk_karistir(nt, aralik(nt, kir, 0.35, 0.75, 0.0, 0.30), cr.outputs["Color"], ton(r1, 0.45))
        nt.links.new(renk, b.inputs["Base Color"])
        kabart(nt, b, gurultu(nt, p, 260.0, 2.0), 0.25, 0.004)
    except Exception as e:
        log("tente dokusu kurulamadi (duz renk):", e)
    _MATS[k] = m
    return m


def tugla_mat(r1, r2, harc='#5E5550', eksen='YZ', olcek=3.0, puruz=0.85):
    """Tugla cephe (dunya koordinati: parcali cephede kesintisiz). Derzler kabartmali, tuglalar ton ton, yer yer kir."""
    k = ('tugla2', r1, r2, harc, eksen, olcek)
    if k in _MATS:
        return _MATS[k]
    m, nt, b = _yeni_mat("Am_tugla", r1, puruz)
    set_in(b, ("Coat Weight", "Clearcoat"), 0.0)
    try:
        tb = nt.nodes.new("ShaderNodeTexBrick")
        tb.inputs["Color1"].default_value = (*hx(r1), 1)
        tb.inputs["Color2"].default_value = (*hx(r2), 1)
        tb.inputs["Mortar"].default_value = (*hx(harc), 1)
        tb.inputs["Scale"].default_value = olcek
        set_in(tb, ("Mortar Size",), 0.016)
        set_in(tb, ("Mortar Smooth",), 0.2)
        set_in(tb, ("Brick Width",), 0.62)
        set_in(tb, ("Row Height",), 0.22)
        nt.links.new(dunya_konum(nt, eksen), tb.inputs["Vector"])
        p = dunya_konum(nt)
        kir = gurultu(nt, p, 0.45, 5.0)
        renk = renk_karistir(nt, aralik(nt, kir, 0.40, 0.72, 0.0, 0.40), tb.outputs["Color"], ton(r1, 0.50))
        nt.links.new(renk, b.inputs["Base Color"])
        derz = islem(nt, 'SUBTRACT', 1.0, cik(tb, "Fac", "Factor"))
        yuk = islem(nt, 'ADD', derz, islem(nt, 'MULTIPLY', gurultu(nt, p, 55.0, 4.0), 0.25))
        kabart(nt, b, yuk, 0.55, 0.012)
    except Exception as e:
        log("tugla dokusu kurulamadi (duz renk):", e)
    _MATS[k] = m
    return m


def siva_mat(renk, puruz=0.82):
    """Siva / boyali cephe: genis ton lekeleri (yagmur izi, kir) ve ince tane kabartmasi."""
    k = ('siva', renk, puruz)
    if k in _MATS:
        return _MATS[k]
    m, nt, b = _yeni_mat("Am_siva", renk, puruz)
    set_in(b, ("Coat Weight", "Clearcoat"), 0.0)
    try:
        p = dunya_konum(nt)
        cr = _rampa(nt, [(0.28, ton(renk, 0.74)), (0.55, renk), (0.80, ton(renk, 1.07))])
        nt.links.new(gurultu(nt, p, 0.55, 5.0, 0.6), gir(cr, "Fac", "Factor"))
        nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
        kabart(nt, b, gurultu(nt, p, 38.0, 5.0, 0.7), 0.18, 0.006)
    except Exception as e:
        log("siva dokusu kurulamadi (duz renk):", e)
    _MATS[k] = m
    return m


def tas_mat(renk='#9C9893', puruz=0.7):
    """Kesme tas (bordur, denizlik, korniz, kat silmesi): hafif benekli, ince kabartmali."""
    k = ('tas', renk, puruz)
    if k in _MATS:
        return _MATS[k]
    m, nt, b = _yeni_mat("Am_tas", renk, puruz)
    set_in(b, ("Coat Weight", "Clearcoat"), 0.0)
    try:
        p = dunya_konum(nt)
        cr = _rampa(nt, [(0.30, ton(renk, 0.80)), (0.70, ton(renk, 1.05))])
        nt.links.new(gurultu(nt, p, 2.2, 6.0, 0.65), gir(cr, "Fac", "Factor"))
        nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
        kabart(nt, b, gurultu(nt, p, 70.0, 4.0), 0.12, 0.004)
    except Exception as e:
        log("tas dokusu kurulamadi (duz renk):", e)
    _MATS[k] = m
    return m


def asfalt_mat():
    """Islak asfalt: ince tane + yer yer su birikintisi (genis gurultu maskesi). Birikintide puruzluluk ~0 (ayna gibi:
    lambalar, neonlar ve vitrinler yansir), kabartma yok, renk koyu; disinda nemli mat asfalt."""
    k = ('asfalt2', AYAR['islaklik'])
    if k in _MATS:
        return _MATS[k]
    m, nt, b = _yeni_mat("Am_asfalt", '#26272C', 0.45)
    set_in(b, ("Coat Weight", "Clearcoat"), 0.0)
    try:
        p = dunya_konum(nt)
        ince = gurultu(nt, p, 46.0, 6.0, 0.7)
        orta = gurultu(nt, p, 3.2, 4.0)
        kaba = gurultu(nt, p, 0.17, 3.0, 0.5)
        esik = 0.62 - 0.14 * float(AYAR['islaklik'])
        golet = aralik(nt, kaba, esik, esik + 0.07, 0.0, 1.0)
        tane = _rampa(nt, [(0.30, '#1B1C20'), (0.70, '#3B3C42')])
        nt.links.new(ince, gir(tane, "Fac", "Factor"))
        renk = renk_karistir(nt, aralik(nt, orta, 0.35, 0.65, 0.0, 0.35), tane.outputs["Color"], '#17181B')
        renk = renk_karistir(nt, islem(nt, 'MULTIPLY', golet, 0.7), renk, '#0D0E11')
        nt.links.new(renk, b.inputs["Base Color"])
        nt.links.new(aralik(nt, golet, 0.0, 1.0, 0.40, 0.015), b.inputs["Roughness"])
        kabart(nt, b, islem(nt, 'MULTIPLY', ince, aralik(nt, golet, 0.0, 1.0, 1.0, 0.0)), 0.5, 0.012)
        set_in(b, ("Specular IOR Level", "Specular"), 0.6)
    except Exception as e:
        log("asfalt dokusu kurulamadi (duz renk):", e)
    _MATS[k] = m
    return m


def kaldirim_mat():
    """Parke kaldirim: derzleri kabartmali tas dizisi, kir lekeleri, yer yer nemli (parlak)."""
    k = ('kaldirim2',)
    if k in _MATS:
        return _MATS[k]
    m, nt, b = _yeni_mat("Am_kaldirim", '#8A8682', 0.7)
    set_in(b, ("Coat Weight", "Clearcoat"), 0.0)
    try:
        tb = nt.nodes.new("ShaderNodeTexBrick")
        tb.inputs["Color1"].default_value = (*hx('#8E8A86'), 1)
        tb.inputs["Color2"].default_value = (*hx('#74706C'), 1)
        tb.inputs["Mortar"].default_value = (*hx('#45423F'), 1)
        tb.inputs["Scale"].default_value = 1.0
        set_in(tb, ("Mortar Size",), 0.012)
        set_in(tb, ("Mortar Smooth",), 0.3)
        set_in(tb, ("Brick Width",), 0.60)
        set_in(tb, ("Row Height",), 0.30)
        nt.links.new(dunya_konum(nt, 'XY'), tb.inputs["Vector"])
        p = dunya_konum(nt)
        leke = gurultu(nt, p, 0.55, 4.0)
        nt.links.new(renk_karistir(nt, aralik(nt, leke, 0.42, 0.72, 0.0, 0.5), tb.outputs["Color"], '#4E4B48'), b.inputs["Base Color"])
        nt.links.new(aralik(nt, leke, 0.42, 0.72, 0.78, 0.22), b.inputs["Roughness"])
        derz = islem(nt, 'SUBTRACT', 1.0, cik(tb, "Fac", "Factor"))
        kabart(nt, b, islem(nt, 'ADD', derz, islem(nt, 'MULTIPLY', gurultu(nt, p, 40.0, 4.0), 0.2)), 0.6, 0.010)
    except Exception as e:
        log("kaldirim dokusu kurulamadi (duz renk):", e)
    _MATS[k] = m
    return m


def kumas_mat(renk, puruz=0.72):
    """Termal canta / kutu kumasi: mat, ince dokuma kabartmasi (plastik gibi parlamaz)."""
    k = ('kumas', renk, puruz)
    if k in _MATS:
        return _MATS[k]
    m, nt, b = _yeni_mat("Am_kumas", renk, puruz)
    set_in(b, ("Coat Weight", "Clearcoat"), 0.0)
    set_in(b, ("Sheen Weight", "Sheen"), 0.3)
    try:
        p = nesne_konum(nt)
        kabart(nt, b, gurultu(nt, p, 320.0, 2.0), 0.35, 0.002)
        cr = _rampa(nt, [(0.30, ton(renk, 0.86)), (0.70, ton(renk, 1.04))])
        nt.links.new(gurultu(nt, p, 5.0, 4.0), gir(cr, "Fac", "Factor"))
        nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
    except Exception as e:
        log("kumas dokusu kurulamadi (duz renk):", e)
    _MATS[k] = m
    return m


def boya_mat(renk, puruz=0.26):
    """Arac boyasi: hafif metalik taban + parlak vernik (scooter govdesi)."""
    k = ('boya', renk, puruz)
    if k in _MATS:
        return _MATS[k]
    m, nt, b = _yeni_mat("Am_boya", renk, puruz)
    set_in(b, ("Metallic",), 0.30)
    set_in(b, ("Coat Weight", "Clearcoat"), 1.0)
    set_in(b, ("Coat Roughness", "Clearcoat Roughness"), 0.03)
    _MATS[k] = m
    return m


def lastik_mat():
    """Lastik: mat siyah, cevresel dis izleri (dalga kabartmasi)."""
    k = ('lastik',)
    if k in _MATS:
        return _MATS[k]
    m, nt, b = _yeni_mat("Am_lastik", '#17171A', 0.82)
    set_in(b, ("Coat Weight", "Clearcoat"), 0.0)
    try:
        kabart(nt, b, gurultu(nt, nesne_konum(nt), 90.0, 2.0), 0.6, 0.004)
    except Exception as e:
        log("lastik dokusu kurulamadi (duz renk):", e)
    _MATS[k] = m
    return m


def panjur_mat(renk):
    """Ahsap panjur: yatay cita kabartmasi (her cita ayri nesne olmasin)."""
    k = ('panjur', renk)
    if k in _MATS:
        return _MATS[k]
    m, nt, b = _yeni_mat("Am_panjur", renk, 0.55)
    set_in(b, ("Coat Weight", "Clearcoat"), 0.2)
    try:
        ay = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(dunya_konum(nt), ay.inputs[0])
        kes = nt.nodes.new("ShaderNodeMath")
        kes.operation = 'FRACT'
        nt.links.new(islem(nt, 'MULTIPLY', ay.outputs["Z"], 14.0), kes.inputs[0])
        kabart(nt, b, kes.outputs[0], 0.8, 0.02)
    except Exception as e:
        log("panjur dokusu kurulamadi (duz renk):", e)
    _MATS[k] = m
    return m


def cam_mat(yansima=0.10):
    """Saydam cam (vitrin, yanik pencere): icerisi gorunur, egik bakista gokyuzunu ve isiklari yansitir.
    Ayna gibi parlak yuzey + saydamlik (Alpha): karsidan bakinca ~%10 yansima, siyirarak bakinca ayna (Fresnel).
    Kirilma yok: golge ve isik camdan gecer (dukkanin ic isigi kaldirima vurur), hizli; yalniz Principled dugumu
    (surumden surume degismeyen kisim)."""
    k = ('cam', yansima)
    if k in _MATS:
        return _MATS[k]
    m, nt, b = _yeni_mat("Am_cam", '#F2F6F8', 0.02)
    set_in(b, ("Metallic",), 1.0)
    set_in(b, ("Coat Weight", "Clearcoat"), 0.0)
    set_in(b, ("Alpha",), max(yansima, 0.12))
    try:
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        gir(lw, "Blend").default_value = 0.35
        nt.links.new(aralik(nt, cik(lw, "Fresnel"), 0.0, 1.0, yansima, 0.95), b.inputs["Alpha"])
    except Exception as e:
        log("cam yansimasi kurulamadi (sabit saydamlik):", e)
    for ad, deger in (("blend_method", 'BLEND'), ("shadow_method", 'HASHED')):   # yalniz onizleme (EEVEE) icin; Cycles'ta gereksiz
        try:
            setattr(m, ad, deger)
        except Exception:
            pass
    _MATS[k] = m
    return m


def koyu_cam():
    """Isigi sonuk pencere: opak, ayna gibi parlak koyu cam (gokyuzunu ve karsi cepheyi yansitir; duz siyah delik degil)."""
    k = ('koyu_cam',)
    if k in _MATS:
        return _MATS[k]
    m, nt, b = _yeni_mat("Am_koyu_cam", '#182230', 0.04)
    set_in(b, ("Specular IOR Level", "Specular"), 1.0)
    set_in(b, ("Coat Weight", "Clearcoat"), 1.0)
    set_in(b, ("Coat Roughness", "Clearcoat Roughness"), 0.02)
    set_in(b, ("Metallic",), 0.55)
    _MATS[k] = m
    return m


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
        nt.links.new(mr.outputs["Result"], gir(cr, "Fac", "Factor"))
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
    return koyu_cam()


# ---- isik ve geometri yardimcilari
def spot_isik(ad, loc, hedef, guc, renk, aci=120.0, yumusak=0.8, r=0.1):
    ld = bpy.data.lights.new(ad, 'SPOT')
    ld.energy = guc
    ld.color = renk
    ld.spot_size = math.radians(aci)
    ld.spot_blend = yumusak
    ld.shadow_soft_size = r
    _MADE['lights'].append(ld)
    lo = bpy.data.objects.new(ad, ld)
    SC.collection.objects.link(lo)
    lo.location = loc
    look_at(lo, hedef)
    EKSTRA.append(lo)
    return lo


def yuzey(nu, nv, f, mat, kalinlik=0.0, ad="Yuzey"):
    """Parametrik yuzey (kumas): f(u, v) -> (x, y, z), u ve v 0..1. kalinlik > 0 ise Solidify."""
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


def yay(noktalar_, rad, mat):
    """Nokta dizisi boyunca ince boru (kapsul zinciri): lamba kolu, tel, sap."""
    for a, b in zip(noktalar_, noktalar_[1:]):
        capsule(a, b, rad, mat)


def cephe_parcalari(s, xf, y0, gen, z0, z1, acikliklar, mat, kal=0.30):
    """Bir katin on duvari, bosluklar disinda: acikliklar = [(y_orta, genislik, z_alt, z_ust), ...]. Her boslugun alti
    (parapet) ve ustu (lento) ayri kutu, bosluklarin arasi ayak. Duvar cephe duzleminden `kal` kadar iceri uzanir:
    pencere ve vitrinler gercekten girintili olur (soveler golge alir). Doku dunya koordinatinda, parcalar arasinda kesilmez."""
    xc = xf + s * kal / 2
    y = y0
    for (yc, w, za, zu) in sorted(acikliklar):
        ya, yb = yc - w / 2, yc + w / 2
        if ya - y > 0.02:
            blok((kal, ya - y, z1 - z0), mat, (xc, (y + ya) / 2, (z0 + z1) / 2))
        if za - z0 > 0.02:
            blok((kal, w, za - z0), mat, (xc, yc, (z0 + za) / 2))
        if z1 - zu > 0.02:
            blok((kal, w, z1 - zu), mat, (xc, yc, (zu + z1) / 2))
        y = yb
    if y0 + gen - y > 0.02:
        blok((kal, y0 + gen - y, z1 - z0), mat, (xc, (y + y0 + gen) / 2, (z0 + z1) / 2))


def bitki(x, y, z, r, rnd, cicek=None):
    """Yaprak kumesi (birkac kure) ve istenirse renkli cicekler."""
    yesil = M(rnd.choice(['#3F6B3A', '#4C7A3F', '#35603A', '#557F3C']), 0.75, 0.05)
    for _ in range(5):
        sph(rnd.uniform(0.55, 0.9) * r, yesil, (x + rnd.uniform(-0.6, 0.6) * r, y + rnd.uniform(-0.9, 0.9) * r, z + rnd.uniform(0.0, 0.6) * r),
            scale=(1.0, 1.0, rnd.uniform(0.75, 1.0)))
    if cicek:
        cm = M(cicek, 0.6, 0.1)
        for _ in range(6):
            sph(0.16 * r, cm, (x + rnd.uniform(-0.8, 0.8) * r, y + rnd.uniform(-1.1, 1.1) * r, z + rnd.uniform(0.35, 0.9) * r))


# ---- bina parcalari
def pencere(s, xf, yc, w, za, zu, sus, cerceve, rnd, detay, yanik, panjur=None):
    """Girintili pencere: cam (yanik: sicak ic + perdeler + saydam cam; sonuk: yansitan koyu cam), kayitli kasa,
    tas denizlik, lento ve yan soveler; istenirse iki yaninda panjur."""
    h = zu - za
    zc = (za + zu) / 2
    xg = xf + s * 0.20      # camin duzlemi (cepheden 20 cm iceride)
    xk = xg - s * 0.035     # kasa camin hemen onunde
    if yanik:
        blok((0.04, w + 0.3, h + 0.3), pencere_mat(rnd, True), (xf + s * 0.33, yc, zc))   # ic: duvarin arkasinda, bosluktan genis
        if detay >= 1:
            pm = M(rnd.choice(PERDE), 0.9, 0.0)
            pw = w * rnd.uniform(0.16, 0.30)
            for yy in (yc - w / 2 + pw / 2, yc + w / 2 - pw / 2):
                blok((0.03, pw, h), pm, (xg + s * 0.07, yy, zc))
            if rnd.random() < 0.5:
                blok((0.03, w, h * 0.16), pm, (xg + s * 0.065, yc, zu - h * 0.08))   # farbala
        if detay >= 2:
            blok((0.012, w, h), cam_mat(), (xg, yc, zc))
    else:
        blok((0.03, w, h), koyu_cam(), (xg, yc, zc))
    t = 0.07
    if detay >= 1:
        for zz in (za + t / 2, zu - t / 2):
            blok((0.08, w, t), cerceve, (xk, yc, zz), bevel=0.012)
        for yy in (yc - w / 2 + t / 2, yc + w / 2 - t / 2):
            blok((0.08, t, h), cerceve, (xk, yy, zc), bevel=0.012)
        blok((0.06, 0.05, h), cerceve, (xk, yc, zc), bevel=0.01)
        blok((0.06, w, 0.045), cerceve, (xk, yc, za + h * 0.64), bevel=0.01)
    else:
        blok((0.05, 0.05, h), cerceve, (xk, yc, zc))
        blok((0.05, w, 0.05), cerceve, (xk, yc, za + h * 0.64))
    pah = 0.02 if detay >= 1 else 0.0
    blok((0.36, w + 0.26, 0.09), sus, (xf - s * 0.05, yc, za - 0.045), bevel=pah)     # denizlik
    blok((0.40, w + 0.22, 0.17), sus, (xf + s * 0.03, yc, zu + 0.085), bevel=pah)     # lento
    if detay >= 1:
        for yy in (yc - w / 2 - 0.055, yc + w / 2 + 0.055):
            blok((0.36, 0.11, h), sus, (xf + s * 0.04, yy, zc), bevel=0.015)           # yan soveler
    if panjur is not None:
        pmat = panjur_mat(panjur)
        pw = w / 2
        for yy in (yc - w / 2 - 0.13 - pw / 2, yc + w / 2 + 0.13 + pw / 2):
            blok((0.05, pw, h + 0.04), pmat, (xf - s * 0.035, yy, zc), bevel=0.01)


def balkon(s, xf, yc, w, z, sus, detay):
    """Tas doseme, iki konsol, dovme demir korkuluk (ust ve alt ray, cubuklar)."""
    d = 0.95
    blok((d, w, 0.13), sus, (xf - s * d / 2, yc, z - 0.065), bevel=0.02)
    for yy in (yc - w / 2 + 0.18, yc + w / 2 - 0.18):
        blok((d * 0.75, 0.13, 0.24), sus, (xf - s * d * 0.375, yy, z - 0.25), bevel=0.04)
    demir = M('#1B1B20', 0.45, 0.4)
    xo = xf - s * (d - 0.06)
    for zz in (z + 0.10, z + 1.0):
        cyl(0.022, w - 0.08, demir, (xo, yc, zz), axis='Y', bevel=0.0, segs=12)
        for yy in (yc - w / 2 + 0.04, yc + w / 2 - 0.04):
            cyl(0.022, d - 0.06, demir, (xf - s * (d - 0.06) / 2, yy, zz), axis='X', bevel=0.0, segs=12)
    for yy in (yc - w / 2 + 0.04, yc + w / 2 - 0.04):
        cyl(0.026, 1.02, demir, (xo, yy, z + 0.51), bevel=0.0, segs=12)
    if detay >= 1:
        adim = 0.11 if detay >= 2 else 0.22
        n = max(2, int((w - 0.16) / adim))
        for i in range(1, n):
            cyl(0.010, 0.90, demir, (xo, yc - w / 2 + 0.04 + (w - 0.08) * i / n, z + 0.55), bevel=0.0, segs=8)
        m_ = max(2, int((d - 0.1) / (adim * 1.4)))
        for yy in (yc - w / 2 + 0.04, yc + w / 2 - 0.04):
            for i in range(1, m_):
                cyl(0.010, 0.90, demir, (xf - s * (d - 0.06) * i / m_, yy, z + 0.55), bevel=0.0, segs=8)


def cicek_kasasi(s, xf, yc, w, z, rnd):
    blok((0.22, w * 0.9, 0.18), M(rnd.choice(['#6E4A36', '#3A3A40', '#7A5A44']), 0.7, 0.1), (xf - s * 0.20, yc, z + 0.06), bevel=0.02)
    for i in range(3):
        bitki(xf - s * 0.20, yc + (i - 1) * w * 0.28, z + 0.18, 0.13, rnd, rnd.choice(['#E8506A', '#F2C14E', '#F4F0E8', '#C86AD0']))


def klima(s, xf, y, z):
    beyaz = M('#D8D6D0', 0.5, 0.2)
    blok((0.34, 0.82, 0.58), beyaz, (xf - s * 0.20, y, z), bevel=0.03)
    cyl(0.22, 0.02, M('#2A2C30', 0.6, 0.1), (xf - s * 0.375, y - 0.12, z), axis='X', bevel=0.004, segs=24)
    for yy in (y - 0.30, y + 0.30):
        blok((0.30, 0.04, 0.05), M('#3A3A40', 0.5, 0.2), (xf - s * 0.16, yy, z - 0.32))


def kornis(s, xf, y0, gen, z, sus, detay):
    """Catı kornizi: uc kademeli tas silme, altinda dis sirasi (dentil)."""
    yc = y0 + gen / 2
    pah = 0.025 if detay >= 1 else 0.0
    blok((0.34, gen, 0.16), sus, (xf - s * 0.02, yc, z + 0.08), bevel=pah)
    blok((0.56, gen, 0.14), sus, (xf - s * 0.13, yc, z + 0.23), bevel=pah)
    blok((0.70, gen, 0.10), sus, (xf - s * 0.20, yc, z + 0.35), bevel=pah)
    if detay >= 1:
        adim = 0.30 if detay >= 2 else 0.46
        n = max(2, int(gen / adim))
        for i in range(n):
            blok((0.13, 0.13, 0.13), sus, (xf - s * 0.30, y0 + gen * (i + 0.5) / n, z + 0.085), bevel=0.012 if detay >= 2 else 0.0)


def vitrin_ici(s, xf, y, vw, rnd, detay):
    """Dukkanin ici: arka duvarda raflar ve urunler (kutu, kavanoz, sise, meyve), camin dibinde alcak sergi sehpasi."""
    raf = M('#3A2A22', 0.6, 0.1)
    urun = ['#C8473A', '#E0A030', '#2F7D5B', '#22507A', '#8C5A6E', '#D9C7A6', '#F2E6D0', '#B86A3A']
    xr = xf + s * 1.25
    for z in (1.05, 1.70, 2.35):
        blok((0.30, vw * 0.96, 0.04), raf, (xr, y, z))
        if detay <= 0:
            continue
        n = max(2, int(vw / (0.30 if detay >= 2 else 0.5)))
        for i in range(n):
            if rnd.random() < 0.78:
                yy = y - vw * 0.46 + (i + 0.5) * vw * 0.92 / n
                tur_ = rnd.random()
                h = rnd.uniform(0.16, 0.34)
                if tur_ < 0.45:
                    blok((0.16, 0.20, h), M(rnd.choice(urun), 0.55, 0.2), (xr - s * 0.04, yy, z + 0.02 + h / 2), bevel=0.012 if detay >= 2 else 0.0)
                elif tur_ < 0.8:
                    cyl(0.07, h, M(rnd.choice(urun), 0.25, 0.6), (xr - s * 0.04, yy, z + 0.02 + h / 2), bevel=0.012 if detay >= 2 else 0.0, segs=16)
                else:
                    sph(0.09, M(rnd.choice(['#E0902A', '#C8473A', '#8AA83A']), 0.5, 0.3), (xr - s * 0.04, yy, z + 0.11))
    for yy in (y - vw * 0.48, y, y + vw * 0.48):
        blok((0.30, 0.04, 2.3), raf, (xr, yy, 1.85))
    # camin dibinde sergi sehpasi ve ustunde birkac urun
    blok((0.50, vw * 0.90, 0.10), M('#5A4030', 0.55, 0.2), (xf + s * 0.50, y, 0.86), bevel=0.02 if detay >= 1 else 0.0)
    if detay >= 1:
        n = max(2, int(vw / 0.7))
        for i in range(n):
            yy = y - vw * 0.40 + (i + 0.5) * vw * 0.80 / n
            if rnd.random() < 0.5:
                cyl(0.11, 0.26, M(rnd.choice(urun), 0.3, 0.6), (xf + s * 0.50, yy, 1.04), bevel=0.02, segs=20)
            else:
                blok((0.24, 0.30, 0.22), M(rnd.choice(urun), 0.5, 0.3), (xf + s * 0.50, yy, 1.02), (0, 0, rnd.uniform(-0.4, 0.4)), bevel=0.02)


def tabela_yazisi(s, xf, y, z, gen, boy, metin, mat, cikinti=0.26, bevel=0.0):
    """Cepheye dik yazi: sol taraftaki cephe +X'e, sagdaki -X'e bakar; okuma yonu sokaktan bakana gore soldan saga."""
    o = yazi_nesne(metin, 1.0, mat, (0, 0, 0), (0, 0, 0), kalinlik=0.02, bevel=bevel)
    (x0, y0_, _), (x1, y1_, _) = sinirlar([o])
    gw, gh = max(1e-3, x1 - x0), max(1e-3, y1_ - y0_)
    k = min(gen / gw, boy / gh)
    o.scale = (k, k, k)
    o.location = (xf - s * cikinti, y, z)
    o.rotation_euler = (math.pi / 2, 0.0, (math.pi / 2) if s < 0 else (-math.pi / 2))
    return o


def tente(s, xf, y, w, rnd, ust=3.22):
    """Kumas tente: hafif sarkan, eni boyunca dalgali cizgili kumas; onde dalgali etek; demir on cubuk ve iki kol."""
    r1, r2 = rnd.choice(TENTE)
    mat = serit_mat(r1, r2, 2.2)
    derin, aci = 1.55, 0.34
    dalga = rnd.uniform(0.0, 6.28)

    def ust_yuzey(u, v):
        x = xf - s * (v * derin * math.cos(aci))
        z = ust - v * derin * math.sin(aci) - 0.07 * math.sin(math.pi * v) + 0.012 * v * math.sin(u * w * 5.2 + dalga)
        return (x, y + (u - 0.5) * w, z)

    nu = max(8, int(w * 6))
    yuzey(nu, 8, ust_yuzey, mat, 0.012, "Tente")
    xo = xf - s * derin * math.cos(aci)
    zo = ust - derin * math.sin(aci)
    dis = max(3, int(w / 0.42))

    def etek(u, v):
        boy = 0.17 + 0.09 * abs(math.sin(math.pi * u * dis))
        return (xo - s * 0.025 * v * math.sin(u * w * 7.0 + dalga), y + (u - 0.5) * w, zo - v * boy)

    yuzey(max(16, dis * 8), 3, etek, mat, 0.010, "Tente_etek")
    demir = M('#22232A', 0.4, 0.4)
    cyl(0.018, w, demir, (xo, y, zo + 0.01), axis='Y', bevel=0.0, segs=10)
    for yy in (y - w / 2 + 0.05, y + w / 2 - 0.05):
        capsule((xf - s * 0.02, yy, ust - 0.75), (xo, yy, zo), 0.014, demir)
        # yan ucgen kumas (yanaklar)
        def yanak(u, v, yy=yy):
            x = xf - s * (v * derin * math.cos(aci))
            zt = ust - v * derin * math.sin(aci) - 0.07 * math.sin(math.pi * v)
            return (x, yy, zt - u * 0.20 * v)
        yuzey(2, 6, yanak, mat, 0.010, "Tente_yan")


def duvar_feneri(s, xf, y, z, isik):
    """Dukkan pilastrindaki kucuk fener: demir kol, sicak cam, (yakindakilerde) nokta isik."""
    demir = M('#1E1F25', 0.4, 0.4)
    capsule((xf - s * 0.02, y, z + 0.18), (xf - s * 0.26, y, z + 0.18), 0.014, demir)
    cyl(0.085, 0.04, demir, (xf - s * 0.26, y, z + 0.13), bevel=0.01, segs=16)
    cyl(0.065, 0.20, isikli('#FFC070', 4.0), (xf - s * 0.26, y, z + 0.01), bevel=0.02, segs=16)
    cyl(0.085, 0.03, demir, (xf - s * 0.26, y, z - 0.10), bevel=0.01, segs=16)
    if isik:
        nokta_isik("Am_fener", (xf - s * 0.42, y, z), 14.0 * AYAR['lamba_isik'], (1.0, 0.70, 0.40), 0.06)


def dukkan(s, xf, y0, gen, rnd, tabela, detay):
    """Zemin kat: boyali ahsap dukkan cephesi. Girintili vitrin (saydam cam, icerde raflar), kapi, pilastrlar, cerceveli
    tabela ve neon yazi, kumas tente, fenerler. detay 2: tam; 1: kol / fener / ic isik yok; 0: yalniz ana hatlar."""
    yc = y0 + gen / 2
    renk = rnd.choice(DUKKAN)
    ahsap = M(renk, 0.42, 0.5)
    ahsap_acik = M(ton(renk, 1.35), 0.42, 0.5)
    pirinc = metal('#C9A24E', 0.3)
    vw = gen * 0.55
    vy = yc - gen * 0.13
    dy = yc + gen * 0.31
    dw = 1.20
    z_esik, z_bas = 0.78, 3.10
    cephe_parcalari(s, xf, y0, gen, 0.0, Z_ZEMIN_KAT, [(vy, vw, z_esik, z_bas), (dy, dw, Z_KALDIRIM, z_bas)], ahsap, kal=0.26)
    # dukkanin ici: zemin, tavan, isikli arka duvar, raflar
    blok((1.6, gen - 0.3, 0.06), M('#5A4636', 0.5, 0.3), (xf + s * 1.0, yc, Z_KALDIRIM + 0.03))
    blok((1.6, gen - 0.3, 0.06), M('#2A2220', 0.8, 0.0), (xf + s * 1.0, yc, z_bas + 0.25))
    blok((0.05, gen - 0.3, 3.3), vitrin_mat(rnd), (xf + s * 1.62, yc, 1.75))
    guvenli("vitrin ici", vitrin_ici, s, xf, vy, vw, rnd, detay)
    if detay >= 2:
        # ic isik: tavandan asagi, hafif sokaga dogru; saydam camdan kaldirima da vurur
        alan_isik("Am_dukkan_ici", (xf + s * 0.75, vy, z_bas + 0.05), (xf - s * 0.6, vy, 0.6), 55 * AYAR['vitrin_isik'], 1.4, (1.0, 0.80, 0.56))
    # vitrin: cam, kasa, dikey kayitlar, ust vasistas kaydi
    xg = xf + s * 0.12
    if detay >= 1:
        blok((0.012, vw, z_bas - z_esik), cam_mat(0.08), (xg, vy, (z_esik + z_bas) / 2))
    t = 0.07
    pah = 0.012 if detay >= 1 else 0.0
    for zz in (z_esik + t / 2, z_bas - t / 2, z_bas - 0.55):
        blok((0.09, vw, t if zz != z_bas - 0.55 else 0.05), ahsap_acik, (xg - s * 0.03, vy, zz), bevel=pah)
    for i in range(4):
        blok((0.09, t if i in (0, 3) else 0.05, z_bas - z_esik), ahsap_acik, (xg - s * 0.03, vy - vw / 2 + t / 2 + (vw - t) * i / 3, (z_esik + z_bas) / 2), bevel=pah)
    # vitrin alti pano (kabartma cerceveli) ve esik
    blok((0.05, vw * 0.94, z_esik - Z_KALDIRIM - 0.20), ahsap_acik, (xf - s * 0.02, vy, (z_esik + Z_KALDIRIM) / 2 + 0.02), bevel=pah)
    blok((0.40, vw + 0.16, 0.07), ahsap_acik, (xf - s * 0.02, vy, z_esik - 0.035), bevel=0.02 if detay >= 1 else 0.0)
    # kapi: kanat (ust yarisi cam), tekmelik, kol, ust pencere, basamak
    xk = xf + s * 0.16
    kapi_r = M(ton(renk, 1.6), 0.40, 0.5)
    z_kanat = 2.45
    blok((0.05, dw - 0.12, z_kanat - Z_KALDIRIM), kapi_r, (xk, dy, (z_kanat + Z_KALDIRIM) / 2), bevel=pah)
    blok((0.03, dw - 0.42, 1.15), vitrin_mat(rnd, 0.55), (xk - s * 0.02, dy, 1.72))
    if detay >= 1:
        blok((0.012, dw - 0.40, 1.17), cam_mat(0.12), (xk - s * 0.045, dy, 1.72))
        blok((0.012, dw - 0.16, 0.26), metal('#8A7448', 0.4), (xk - s * 0.035, dy, Z_KALDIRIM + 0.16), bevel=0.004)
    blok((0.04, dw - 0.14, z_bas - z_kanat - 0.12), vitrin_mat(rnd, 0.7), (xk, dy, (z_bas + z_kanat) / 2))
    blok((0.09, dw, 0.07), ahsap_acik, (xk - s * 0.03, dy, z_kanat + 0.035), bevel=pah)
    for yy in (dy - dw / 2 + 0.03, dy + dw / 2 - 0.03):
        blok((0.09, 0.06, z_bas - Z_KALDIRIM), ahsap_acik, (xk - s * 0.03, yy, (z_bas + Z_KALDIRIM) / 2), bevel=pah)
    if detay >= 2:
        capsule((xk - s * 0.09, dy + dw / 2 - 0.20, 1.05), (xk - s * 0.09, dy + dw / 2 - 0.20, 1.45), 0.016, pirinc)
        for zz in (1.05, 1.45):
            capsule((xk - s * 0.03, dy + dw / 2 - 0.20, zz), (xk - s * 0.09, dy + dw / 2 - 0.20, zz), 0.011, pirinc)
    blok((0.42, dw + 0.20, 0.06), tas_mat('#8C8884'), (xf - s * 0.10, dy, Z_KALDIRIM + 0.03), bevel=0.015 if detay >= 1 else 0.0)
    # pilastrlar (bina kenarlari ve vitrin ile kapi arasi): taban, govde, baslik
    if detay >= 1:
        for yy in (y0 + 0.24, y0 + gen - 0.24, (vy + vw / 2 + dy - dw / 2) / 2):
            blok((0.10, 0.34, z_bas - 0.45), ahsap_acik, (xf - s * 0.05, yy, (z_bas - 0.45) / 2 + 0.45), bevel=0.015)
            blok((0.16, 0.42, 0.45), ahsap, (xf - s * 0.08, yy, 0.225), bevel=0.02)
            blok((0.18, 0.44, 0.12), ahsap_acik, (xf - s * 0.09, yy, z_bas + 0.04), bevel=0.025)
    # tabela: koyu pano, pirinc cerceve, tup neon yazi, duvara renk vuran isik
    tw = min(gen * 0.78, 6.4)
    z_tab = 3.78
    blok((0.10, tw, 0.86), M('#16131A', 0.45, 0.4), (xf - s * 0.05, yc, z_tab), bevel=0.03)
    if detay >= 1:
        for zz in (z_tab - 0.40, z_tab + 0.40):
            blok((0.03, tw - 0.06, 0.035), pirinc, (xf - s * 0.115, yc, zz), bevel=0.008)
        for yy in (yc - tw / 2 + 0.05, yc + tw / 2 - 0.05):
            blok((0.03, 0.035, 0.80), pirinc, (xf - s * 0.115, yy, z_tab), bevel=0.008)
    neon = rnd.choice(NEON)
    guvenli("tabela yazisi", tabela_yazisi, s, xf, yc, z_tab, tw * 0.84, 0.44, tabela, isikli(neon, 5.5 * AYAR['neon_isik']),
            0.15, 0.012 if detay >= 1 else 0.0)
    if detay >= 1:
        alan_isik("Am_neon", (xf - s * 0.55, yc, z_tab), (xf - s * 3.2, yc, 0.4), (26 if detay >= 2 else 14) * AYAR['neon_isik'],
                  min(tw, 3.0), hx(neon))
    blok((0.34, gen, 0.22), tas_mat('#C4B8A0'), (xf - s * 0.04, yc, Z_ZEMIN_KAT - 0.02), bevel=0.03 if detay >= 1 else 0.0)   # kat silmesi
    # tente (dukkanlarin cogunda) ya da fenerler
    if rnd.random() < 0.72:
        guvenli("tente", tente, s, xf, vy, vw + 0.5, rnd)
    if detay >= 1:
        for yy in (y0 + 0.24, y0 + gen - 0.24):
            duvar_feneri(s, xf - s * 0.10, yy, 2.55, detay >= 2)
    # dukkanin isigi kaldirima vursun (yakin ve orta mesafe)
    if detay >= 1:
        alan_isik("Am_vitrin", (xf - s * 0.5, vy, 2.4), (xf - s * 3.6, vy, 0.0), (60 if detay >= 2 else 80) * AYAR['vitrin_isik'], 2.4, (1.0, 0.74, 0.46))
    return vy, vw, dy


def kaldirim_esyasi(s, xf, vy, vw, dy, rnd):
    """Dukkanin onunde (yakin binalarda): menu tahtasi, kasalar ya da saksilar."""
    sec = rnd.random()
    if sec < 0.40:
        # A tipi kara tahta
        x, y = xf - s * 1.15, dy + rnd.uniform(-0.3, 0.3)
        ahsap = M('#6E4A30', 0.6, 0.2)
        egim = 0.28   # iki kanat ustte birlesir: +x'teki kanadin ustu -x'e yatar (Y ekseninde -k_ * egim)
        for k_ in (-1, 1):
            blok((0.04, 0.56, 0.95), ahsap, (x + k_ * 0.14, y, Z_KALDIRIM + 0.46), (0, -k_ * egim, 0), bevel=0.01)
            blok((0.012, 0.46, 0.62), M('#1E2420', 0.8, 0.0), (x + k_ * 0.166, y, Z_KALDIRIM + 0.52), (0, -k_ * egim, 0))
            for i, ww in enumerate((0.30, 0.22, 0.34, 0.18)):
                dz = 0.20 - i * 0.12   # tahtanin ortasindan yukseklik; egim kadar x'te kayar
                blok((0.006, ww, 0.018), M('#E8E4D8', 0.8, 0.0),
                     (x + k_ * (0.174 - dz * math.sin(egim)), y - 0.04 + 0.02 * i, Z_KALDIRIM + 0.52 + dz * math.cos(egim)), (0, -k_ * egim, 0))
    elif sec < 0.75:
        # manav kasalari
        kasa = M('#9A6E42', 0.7, 0.05)
        meyve = ['#E0902A', '#C8473A', '#8AA83A', '#E8C83A', '#7A3A6A']
        for i in range(3):
            y = vy - vw * 0.3 + i * 0.62
            x = xf - s * 0.75
            blok((0.42, 0.56, 0.22), kasa, (x, y, Z_KALDIRIM + 0.36), (0, s * 0.30, 0), bevel=0.012)
            blok((0.38, 0.50, 0.30), M('#4A3A2E', 0.8, 0.0), (x + s * 0.05, y, Z_KALDIRIM + 0.15))
            mm = M(meyve[(i + int(rnd.random() * 5)) % len(meyve)], 0.45, 0.4)
            for _ in range(9):
                sph(0.06, mm, (x + rnd.uniform(-0.14, 0.14), y + rnd.uniform(-0.2, 0.2), Z_KALDIRIM + 0.47 + rnd.uniform(0, 0.05)))
    else:
        for yy in (vy - vw * 0.5, vy + vw * 0.5):
            saksi(xf - s * 0.55, yy, rnd)


def bina(s, y0, gen, kat, rnd, tabela, detay):
    """Sokaga bakan bina: zemin katta dukkan, ustte girintili pencereler (bazi katlarda balkon, panjur, cicek, klima),
    kat silmeleri, disli korniz, parapet, yagmur borusu, catida baca."""
    xf = s * X_CEPHE
    h = Z_ZEMIN_KAT + kat * Z_KAT + 0.9
    yc = y0 + gen / 2
    r1, r2 = rnd.choice(CEPHE)
    tuglali = rnd.random() < 0.5
    mat = tugla_mat(r1, r2, eksen='YZ') if tuglali else siva_mat(r1)
    sus = tas_mat(rnd.choice(['#D6C8AE', '#C4B497', '#B8AE9C', '#8C8478']))
    cerceve = M(rnd.choice(['#ECE6DA', '#2D2A30', '#3C2A22', '#223A33', '#E0D8C8']), 0.45, 0.3)
    # govde (cephe parcalarinin arkasi; yan duvarlar komsudan yuksekse gorunur)
    # ust katlar cephenin 40 cm arkasindan (yanik pencerelerin ic duzlemi arada), zemin kat dukkanin arkasindan baslar
    yan = siva_mat(ton(r1, 0.72))
    blok((10.0, gen, h - Z_ZEMIN_KAT), yan, (s * (X_CEPHE + 0.40 + 5.0), yc, (h + Z_ZEMIN_KAT) / 2))
    blok((8.6, gen, Z_ZEMIN_KAT), yan, (s * (X_CEPHE + 1.70 + 4.3), yc, Z_ZEMIN_KAT / 2))
    ara = M('#2A2422', 0.8, 0.0)
    for yy in (y0 + 0.05, y0 + gen - 0.05):
        blok((1.45, 0.10, Z_ZEMIN_KAT), ara, (xf + s * (0.26 + 0.725), yy, Z_ZEMIN_KAT / 2))   # dukkanlar arasi bolme
    vy, vw, dy = dukkan(s, xf, y0, gen, rnd, tabela, detay)
    if detay >= 2:
        guvenli("kaldirim esyasi", kaldirim_esyasi, s, xf, vy, vw, dy, rnd)
    # ust katlar
    n = max(2, int(gen / 2.6))
    pw = rnd.uniform(1.05, 1.25)
    balkonlu = rnd.random() < 0.45
    panjurlu = (not balkonlu) and rnd.random() < 0.40
    panjur_rengi = rnd.choice(['#2F5D4E', '#3A4E6E', '#6E3A32', '#4A4A52'])
    for k in range(kat):
        z0 = Z_ZEMIN_KAT + k * Z_KAT
        fransiz = balkonlu and k == 0
        za = z0 + (0.20 if fransiz else 0.95)
        zu = z0 + 2.62
        ys = [y0 + gen * (j + 0.5) / n for j in range(n)]
        cephe_parcalari(s, xf, y0, gen, z0, z0 + Z_KAT, [(y, pw, za, zu) for y in ys], mat)
        for y in ys:
            yanik = rnd.random() < 0.42
            guvenli("pencere", pencere, s, xf, y, pw, za, zu, sus, cerceve, rnd, detay, yanik,
                    panjur_rengi if (panjurlu and gen / n > pw * 2.0 + 0.4) else None)
            if fransiz:
                guvenli("balkon", balkon, s, xf, y, pw + 0.7, z0 + 0.20, sus, detay)
                if detay >= 2 and rnd.random() < 0.5:
                    bitki(xf - s * 0.55, y + rnd.uniform(-0.4, 0.4), z0 + 0.40, 0.20, rnd, rnd.choice([None, '#E8506A', '#F2C14E']))
            elif detay >= 1 and rnd.random() < 0.22:
                guvenli("cicek kasasi", cicek_kasasi, s, xf, y, pw, za - 0.02, rnd)
            elif detay >= 1 and not panjurlu and y < y0 + gen - 2.0 and rnd.random() < 0.10:
                klima(s, xf, y + pw / 2 + 0.55, za + 0.2)
        if k > 0 and detay >= 1:
            blok((0.34, gen, 0.10), sus, (xf + s * 0.10, yc, z0), bevel=0.02)   # kat silmesi
    # cati: parapet duvari, korniz, kapak tasi
    z_ust = Z_ZEMIN_KAT + kat * Z_KAT
    blok((0.30, gen, 0.9), mat, (xf + s * 0.15, yc, z_ust + 0.45))
    guvenli("korniz", kornis, s, xf, y0, gen, z_ust + 0.30, sus, detay)
    blok((0.40, gen, 0.08), sus, (xf + s * 0.13, yc, h + 0.04), bevel=0.02 if detay >= 1 else 0.0)
    # yagmur borusu
    if detay >= 1:
        boru = metal('#5A5E66', 0.45)
        cyl(0.05, h - 0.4, boru, (xf - s * 0.07, y0 + 0.07, (h - 0.4) / 2 + 0.2), bevel=0.0, segs=12)
        for zz in (1.2, 4.0, 7.0, h - 1.2):
            if zz < h - 0.5:
                blok((0.10, 0.14, 0.04), boru, (xf - s * 0.05, y0 + 0.07, zz))
    # baca / cati kutusu (ufuk cizgisi dumduz olmasin)
    if rnd.random() < 0.7:
        by = y0 + rnd.uniform(1.0, gen - 1.0)
        blok((0.7, 0.9, 1.3), tugla_mat('#8A4A38', '#7A4030', eksen='YZ'), (xf + s * rnd.uniform(1.2, 2.5), by, h + 0.65))
        blok((0.85, 1.05, 0.10), sus, (xf + s * 1.8, by, h + 1.35))


def karsi_binalar(rnd):
    """Sokagin ucunda (y = 75) karsi sira ve arkasinda daha uzak siluet: gunes arkalarinda, cepheler golgede ve sisin icinde
    (sakin orta). Uzakta olduklari icin ayrinti az: yanik pencereler, korniz, zemin katta lokanta isigi."""
    y = 75.0
    x = -34.0
    while x < 34.0:
        g = rnd.uniform(7.0, 12.0)
        h = rnd.uniform(11.0, 22.0)
        r1, r2 = rnd.choice(CEPHE)
        mat = tugla_mat(r1, r2, eksen='XZ') if rnd.random() < 0.4 else siva_mat(r1)
        blok((g - 0.1, 10.0, h), mat, (x + g / 2, y + 5.0, h / 2))
        blok((g, 0.5, 0.35), tas_mat('#C4B497'), (x + g / 2, y - 0.15, h - 0.4))
        nx, nk = max(2, int(g / 2.6)), int((h - 4.0) / 3.1)
        for k in range(nk):
            for j in range(nx):
                yanik = rnd.random() < 0.30
                blok((1.0, 0.05, 1.5), pencere_mat(rnd, yanik), (x + g * (j + 0.5) / nx, y - 0.03, 5.6 + k * 3.1))
                blok((1.2, 0.12, 0.08), tas_mat('#C4B497'), (x + g * (j + 0.5) / nx, y - 0.06, 4.8 + k * 3.1))
        if -8.0 < x + g / 2 < 8.0:
            blok((g * 0.7, 0.1, 0.5), M('#1F1A24', 0.5, 0.3), (x + g / 2, y - 0.06, 3.6))
            blok((g * 0.6, 0.06, 2.0), vitrin_mat(rnd, 0.6), (x + g / 2, y - 0.04, 1.4))
        x += g
    silu = M('#3A3456', 0.9, 0.0)
    x = -60.0
    while x < 60.0:
        g = rnd.uniform(8.0, 16.0)
        h = rnd.uniform(22.0, 42.0)
        blok((g - 0.2, 8.0, h), silu, (x + g / 2, 104.0, h / 2))
        for _ in range(int(h / 5)):
            if rnd.random() < 0.55:
                blok((0.9, 0.05, 1.2), pencere_mat(rnd, True), (x + rnd.uniform(1.0, g - 1.0), 99.9, rnd.uniform(4.0, h - 2.0)))
        x += g


# ---- sokak donatilari
def lamba(x, y, s, isik=True):
    """Sokak lambasi: halkali dokum taban, incelen direk, kavisli kol, sapkali fener. Isik asagi bakan genis bir spot:
    islak zeminde isik havuzu, siste isik konisi; fenerin cami ayrica hafifce isir."""
    koyu = M('#1C1E24', 0.38, 0.6)
    z0 = Z_KALDIRIM
    cyl(0.17, 0.50, koyu, (x, y, z0 + 0.25), r2=0.12, bevel=0.03, segs=24)
    cyl(0.19, 0.07, koyu, (x, y, z0 + 0.04), bevel=0.02, segs=24)
    cyl(0.135, 0.06, koyu, (x, y, z0 + 0.52), bevel=0.02, segs=24)
    cyl(0.085, 4.75, koyu, (x, y, z0 + 0.50 + 2.375), r2=0.055, bevel=0.0, segs=20)
    cyl(0.075, 0.08, koyu, (x, y, z0 + 5.22), bevel=0.02, segs=20)
    # kavisli kol: direkten yukari cikip sokaga dogru kivrilir
    zt = z0 + 5.25
    kol = 1.15
    pts = []
    for i in range(9):
        a = math.pi * 0.5 * i / 8
        pts.append((x - s * kol * (1 - math.cos(a)) * 0.55, y, zt + 0.42 * math.sin(a)))
    for i in range(1, 6):
        t = i / 5
        pts.append((x - s * kol * (0.55 + 0.45 * t), y, zt + 0.42 - 0.16 * t * t))
    yay(pts, 0.032, koyu)
    hx_ = x - s * kol
    zf = zt + 0.26
    cyl(0.035, 0.14, koyu, (hx_, y, zf - 0.07), bevel=0.0, segs=12)
    cyl(0.30, 0.16, koyu, (hx_, y, zf - 0.20), r2=0.09, bevel=0.02, segs=28)    # sapka
    sph(0.17, isikli('#FFC878', 7.0 * AYAR['lamba_isik']), (hx_, y, zf - 0.31), scale=(1.0, 1.0, 0.62))
    if isik:
        spot_isik("Am_lamba", (hx_, y, zf - 0.42), (hx_ - s * 0.6, y, 0.0), 1000 * AYAR['lamba_isik'], (1.0, 0.70, 0.40), 135.0, 0.85, 0.14)


def ampul_dizisi(y, rnd, z=7.4):
    """Sokagin ustunde bir cepheden karsiya gerili tel ve sicak ampuller (sarkik)."""
    tel = M('#15151A', 0.6, 0.1)
    x0, x1 = -X_CEPHE + 0.05, X_CEPHE - 0.05
    y1 = y + rnd.uniform(-1.6, 1.6)
    sark = rnd.uniform(0.9, 1.4)
    n = 16
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y + (y1 - y) * t, z - sark * 4 * t * (1 - t)))
    yay(pts, 0.008, tel)
    amp = isikli('#FFD08A', 9.0 * AYAR['lamba_isik'])
    for i in range(1, n):
        p = pts[i]
        cyl(0.018, 0.05, tel, (p[0], p[1], p[2] - 0.03), bevel=0.0, segs=8)
        sph(0.05, amp, (p[0], p[1], p[2] - 0.09), scale=(1.0, 1.0, 1.25))
    # tum dizi icin tek yumusak isik (her ampule ayri isik koymak yerine)
    nokta_isik("Am_ampuller", ((x0 + x1) / 2, (y + y1) / 2, z - sark - 0.3), 160 * AYAR['lamba_isik'], (1.0, 0.76, 0.48), 1.2)


def baba(x, y):
    """Kaldirim kenarindaki dokum baba (bollard): yansitici bantli."""
    koyu = M('#22242A', 0.4, 0.5)
    cyl(0.075, 0.85, koyu, (x, y, Z_KALDIRIM + 0.425), bevel=0.02, segs=20)
    cyl(0.095, 0.06, koyu, (x, y, Z_KALDIRIM + 0.03), bevel=0.015, segs=20)
    cyl(0.080, 0.07, M('#D8D4C4', 0.3, 0.6), (x, y, Z_KALDIRIM + 0.66), bevel=0.0, segs=20)
    sph(0.085, koyu, (x, y, Z_KALDIRIM + 0.86), scale=(1.0, 1.0, 0.7))


def bank(x, y, s):
    """Kaldirim banki: dokum ayaklar, ahsap citalar (sokaga bakar)."""
    ahsap = M('#7A5232', 0.55, 0.25)
    demir = M('#1E1F25', 0.4, 0.4)
    for yy in (y - 0.75, y + 0.75):
        blok((0.50, 0.06, 0.44), demir, (x, yy, Z_KALDIRIM + 0.22), bevel=0.015)
        blok((0.06, 0.06, 0.50), demir, (x + s * 0.24, yy, Z_KALDIRIM + 0.68), (0, s * 0.18, 0), bevel=0.015)
    for i in range(4):
        blok((0.10, 1.75, 0.035), ahsap, (x - s * 0.18 + s * i * 0.125, y, Z_KALDIRIM + 0.46), bevel=0.012)
    for i in range(3):
        blok((0.035, 1.75, 0.10), ahsap, (x + s * (0.26 + 0.035 * i), y, Z_KALDIRIM + 0.58 + i * 0.13), (0, s * 0.18, 0), bevel=0.012)


def cop_kutusu(x, y):
    yesil = M('#2A4A3E', 0.45, 0.4)
    cyl(0.24, 0.80, yesil, (x, y, Z_KALDIRIM + 0.42), r2=0.27, bevel=0.02, segs=28)
    cyl(0.285, 0.05, M('#1E1F25', 0.4, 0.4), (x, y, Z_KALDIRIM + 0.84), bevel=0.015, segs=28)
    cyl(0.20, 0.02, M('#0C0C0E', 0.9, 0.0), (x, y, Z_KALDIRIM + 0.865), bevel=0.0, segs=24)


def rogar(x, y):
    dokum = metal('#3A3C42', 0.55)
    cyl(0.40, 0.012, dokum, (x, y, 0.006), bevel=0.004, segs=40)
    torus(0.40, 0.02, metal('#2A2C30', 0.5), (x, y, 0.004), seg=40, rseg=8)
    for i in range(-2, 3):
        blok((0.50 - abs(i) * 0.07, 0.03, 0.006), metal('#2A2C30', 0.5), (x, y + i * 0.12, 0.014))


def scooter(kok, renk='#2FB3A3', kutulu=True, far=True):
    """Kurye scooter'i (klasik govdeli elektrikli): vernikli boya, krom, disli lastik, deri sele, aynalar, plaka;
    arkasinda kumas siparis kutusu (zil amblemli, yansitici bantli), yanan far. Yerel: ileri +Y, yukari +Z, orijin
    iki teker arasinda yerde."""
    global ROOT
    ROOT = kok
    try:
        govde = boya_mat(renk)
        krem = boya_mat('#F1E7D2', 0.30)
        krom = metal('#D0D5DE', 0.12)
        lastik = lastik_mat()
        koyu = M('#222026', 0.5, 0.2)
        deri = kumas_mat('#3A2A24', 0.55)
        for yy in (0.64, -0.58):
            torus(0.215, 0.092, lastik, (0, yy, 0.305), axis='X', seg=48, rseg=16)
            cyl(0.150, 0.10, krom, (0, yy, 0.305), axis='X', bevel=0.02, segs=32)
            cyl(0.100, 0.115, koyu, (0, yy, 0.305), axis='X', bevel=0.01, segs=24)
            cyl(0.045, 0.16, krom, (0, yy, 0.305), axis='X', bevel=0.012, segs=20)
            cyl(0.120, 0.008, metal('#8A8E96', 0.3), (0.062, yy, 0.305), axis='X', bevel=0.0, segs=28)   # fren diski
        # on camurluk ve catal
        rb((0.20, 0.52, 0.15), govde, (0, 0.64, 0.535), r=0.07)
        for xx in (-0.085, 0.085):
            capsule((xx, 0.64, 0.31), (xx * 0.8, 0.53, 0.86), 0.022, krom)
        # ayaklik (paspasli), arka govde, yan krem serit
        rb((0.40, 0.66, 0.10), govde, (0, 0.05, 0.37), r=0.045)
        box((0.30, 0.50, 0.015), M('#1A1A1E', 0.85, 0.0), (0, 0.05, 0.425), bevel=0.005)
        rb((0.46, 0.88, 0.46), govde, (0, -0.44, 0.63), r=0.18)
        for xx in (-0.232, 0.232):
            rb((0.012, 0.56, 0.07), krem, (xx, -0.44, 0.60), r=0.005, sub=0)
        rb((0.30, 0.20, 0.20), koyu, (0, -0.44, 0.39), r=0.05)       # motor / alt kapak
        # sele (deri, iki kademe)
        rb((0.34, 0.50, 0.11), deri, (0, -0.24, 0.925), r=0.05)
        rb((0.32, 0.28, 0.13), deri, (0, -0.58, 0.945), r=0.055)
        # on siperlik, gidon govdesi, direksiyon mili
        rb((0.48, 0.11, 0.76), govde, (0, 0.46, 0.76), (-0.26, 0, 0), r=0.05)
        rb((0.10, 0.05, 0.60), krem, (0, 0.515, 0.78), (-0.26, 0, 0), r=0.02, sub=0)
        cyl(0.038, 0.50, krom, (0, 0.585, 1.12), (-0.26, 0, 0), bevel=0.008, segs=20)
        rb((0.36, 0.20, 0.20), govde, (0, 0.66, 1.39), r=0.075)
        cyl(0.026, 0.74, koyu, (0, 0.63, 1.47), axis='X', bevel=0.008, segs=20)
        cyl(0.055, 0.03, koyu, (0, 0.60, 1.505), bevel=0.008, segs=24)              # gosterge
        cyl(0.045, 0.006, isikli('#9AE0FF', 1.2), (0, 0.60, 1.522), bevel=0.0, segs=24)
        for xx in (-0.34, 0.34):
            cyl(0.034, 0.13, lastik, (xx, 0.63, 1.47), axis='X', bevel=0.012, segs=20)
            capsule((xx * 0.62, 0.66, 1.49), (xx * 1.02, 0.70, 1.47), 0.009, krom)   # fren kolu
            capsule((xx * 0.70, 0.62, 1.49), (xx * 0.92, 0.57, 1.70), 0.010, krom)   # ayna sapi
            cyl(0.065, 0.018, krom, (xx * 0.92, 0.565, 1.74), axis='Y', bevel=0.007, segs=24)
        # far (krom cerceveli) ve stop
        torus(0.092, 0.016, krom, (0, 0.765, 1.39), axis='Y', seg=32, rseg=10)
        cyl(0.085, 0.04, isikli('#FFE2B0', 6.0 if far else 0.4), (0, 0.755, 1.39), axis='Y', bevel=0.01, segs=28)
        rb((0.12, 0.03, 0.05), isikli('#FF3A2A', 5.0), (0, -0.885, 0.74), r=0.012, sub=0)
        box((0.20, 0.012, 0.13), M('#F2F0E8', 0.4, 0.3), (0, -0.90, 0.60), (0.12, 0, 0), bevel=0.006)   # plaka
        if far:
            ld = bpy.data.lights.new("Am_far", 'SPOT')
            ld.energy = 140.0
            ld.color = (1.0, 0.92, 0.78)
            ld.spot_size = math.radians(58)
            ld.spot_blend = 0.6
            ld.shadow_soft_size = 0.05
            _MADE['lights'].append(ld)
            lo = bpy.data.objects.new("Am_far", ld)
            SC.collection.objects.link(lo)
            lo.parent = kok
            lo.location = (0, 0.81, 1.39)
            lo.rotation_euler = (math.pi / 2 - 0.22, 0, 0)
            EKSTRA.append(lo)
        # yan sehpa
        capsule((0.16, -0.10, 0.30), (0.31, -0.02, 0.02), 0.018, krom)
        if kutulu:
            # arka raf (krom boru) ve siparis kutusu
            for xx in (-0.16, 0.16):
                capsule((xx, -0.50, 0.88), (xx, -0.86, 1.00), 0.012, krom)
            box((0.40, 0.44, 0.03), koyu, (0, -0.66, 1.005), bevel=0.01)
            tur = kumas_mat('#F07A1A')
            rb((0.54, 0.52, 0.50), tur, (0, -0.66, 1.27), r=0.055, sub=0)
            box((0.548, 0.528, 0.022), kumas_mat('#B9530F'), (0, -0.66, 1.435), bevel=0.008)       # kapak dikisi
            box((0.548, 0.528, 0.055), M('#E8E6DC', 0.25, 0.7), (0, -0.66, 1.13), bevel=0.008)      # yansitici bant
            for xx in (-0.20, 0.20):
                box((0.05, 0.535, 0.012), koyu, (xx, -0.66, 1.525), bevel=0.004)                    # kapak kayislari
            altin = metal('#F2C14E', 0.25)
            for xx in (-0.275, 0.275):
                cyl(0.115, 0.012, M('#FFF1DA', 0.35, 0.4), (xx, -0.66, 1.30), axis='X', bevel=0.003, segs=32)
                prism([(math.cos(a) * 0.068, math.sin(a) * 0.068) for a in [math.radians(d) for d in range(0, 181, 15)]], 0.012, altin,
                      loc=(xx + (0.008 if xx > 0 else -0.008), -0.66, 1.275), rot=(0, 0, math.pi / 2), bevel=0.0)
                box((0.012, 0.17, 0.016), altin, (xx + (0.008 if xx > 0 else -0.008), -0.66, 1.268), bevel=0.0)
    finally:
        ROOT = None


def termal_canta(kok):
    """Kaldirimda duran sirt cantasi (termal): kumas govde, kapak, yansitici bant, fermuar, askilar, ustunde siparis fisi."""
    global ROOT
    ROOT = kok
    try:
        tur = kumas_mat('#F07A1A')
        rb((0.54, 0.40, 0.58), tur, (0, 0, 0.29), r=0.06, sub=0)
        box((0.548, 0.408, 0.03), kumas_mat('#B9530F'), (0, 0, 0.485), bevel=0.01)
        box((0.548, 0.408, 0.06), M('#E8E6DC', 0.25, 0.7), (0, 0, 0.20), bevel=0.01)
        box((0.50, 0.006, 0.012), metal('#8A8E96', 0.35), (0, -0.203, 0.47), bevel=0.0)             # fermuar
        koyu = kumas_mat('#2B2730', 0.65)
        for xx in (-0.14, 0.14):
            box((0.06, 0.03, 0.48), koyu, (xx, 0.215, 0.29), bevel=0.01)
        cyl(0.115, 0.012, M('#FFF1DA', 0.35, 0.4), (0, -0.204, 0.33), axis='Y', bevel=0.003, segs=32)
        altin = metal('#F2C14E', 0.25)
        prism([(math.cos(a) * 0.068, math.sin(a) * 0.068) for a in [math.radians(d) for d in range(0, 181, 15)]], 0.012, altin,
              loc=(0, -0.213, 0.305), bevel=0.0)
        box((0.17, 0.012, 0.016), altin, (0, -0.213, 0.298), bevel=0.0)
        box((0.16, 0.22, 0.004), M('paper', 0.6, 0.1), (0.05, -0.02, 0.584), (0, 0, 0.3), bevel=0.0)
        torus(0.085, 0.016, koyu, (0, 0.02, 0.585), axis='X')
    finally:
        ROOT = None


def kafe(x, y, rnd):
    """Kafe masasi: mermer tabla, dokum ayak, iki bistro sandalyesi (kavisli arkalik), masada fincan ve sise."""
    beyaz = M('#EDE6DA', 0.25, 0.6)
    koyu = M('#232327', 0.4, 0.4)
    z0 = Z_KALDIRIM
    cyl(0.38, 0.035, beyaz, (x, y, z0 + 0.74), bevel=0.012, segs=40)
    cyl(0.385, 0.02, metal('#B8A078', 0.3), (x, y, z0 + 0.722), bevel=0.006, segs=40)
    cyl(0.028, 0.70, koyu, (x, y, z0 + 0.37), bevel=0.0, segs=14)
    cyl(0.22, 0.03, koyu, (x, y, z0 + 0.015), r2=0.10, bevel=0.01, segs=28)
    cyl(0.045, 0.07, M('#F4F0E8', 0.2, 0.7), (x + 0.12, y - 0.06, z0 + 0.793), r2=0.035, bevel=0.008, segs=20)
    cyl(0.07, 0.008, M('#F4F0E8', 0.2, 0.7), (x + 0.12, y - 0.06, z0 + 0.762), bevel=0.0, segs=20)
    cyl(0.032, 0.20, M('#3A6A4A', 0.08, 0.8), (x - 0.10, y + 0.10, z0 + 0.86), bevel=0.012, segs=16)
    kirmizi = M(rnd.choice(['#B0442E', '#2F6A5A', '#2A4A7A']), 0.4, 0.5)
    for dy in (-0.66, 0.66):
        yon = 1 if dy > 0 else -1
        cyl(0.19, 0.03, kirmizi, (x, y + dy, z0 + 0.46), bevel=0.01, segs=28)
        for ox in (-0.14, 0.14):
            for oy in (-0.14, 0.14):
                capsule((x + ox, y + dy + oy, z0 + 0.45), (x + ox * 1.15, y + dy + oy * 1.15, z0 + 0.02), 0.011, koyu)
        # arkalik: iki dikme ve kavisli ust
        ust_pts = []
        for i in range(7):
            a = math.pi * i / 6
            ust_pts.append((x - 0.16 * math.cos(a), y + dy + yon * (0.17 + 0.03 * math.sin(a)), z0 + 0.80 + 0.07 * math.sin(a)))
        yay(ust_pts, 0.011, koyu)
        for ox in (-0.16, 0.16):
            capsule((x + ox, y + dy + yon * 0.15, z0 + 0.46), (x + ox, y + dy + yon * 0.17, z0 + 0.80), 0.011, koyu)
        blok((0.26, 0.012, 0.10), kirmizi, (x, y + dy + yon * 0.175, z0 + 0.70), bevel=0.004)


def saksi(x, y, rnd):
    kil = M(rnd.choice(['#8A5A40', '#6E5A4E', '#4A4A52']), 0.75, 0.05)
    cyl(0.30, 0.52, kil, (x, y, Z_KALDIRIM + 0.26), r2=0.22, bevel=0.02, segs=28)
    torus(0.30, 0.03, kil, (x, y, Z_KALDIRIM + 0.52), seg=28, rseg=8)
    bitki(x, y, Z_KALDIRIM + 0.62, 0.30, rnd, rnd.choice([None, None, '#E8506A', '#F4F0E8']))


def yaya_gecidi(y0, y1):
    """Yaya gecidi seritleri: hafif asinmis boya (asfalttan biraz parlak)."""
    boya = M('#D4CEB8', 0.45, 0.15)
    x = -3.6
    while x < 3.7:
        blok((0.48, y1 - y0, 0.006), boya, (x, (y0 + y1) / 2, 0.004))
        x += 0.96


def sis_hacmi():
    """Hafif sis (hacim): sokagin ucu sicak bir pusun icinde kalir, lambalarin altinda isik konisi olusur. Yalniz catilarin
    hizasina kadar (ust gokyuzu berrak kalsin). AYAR['sis'] = 0 ise yok (render belirgin hizlanir)."""
    yog = float(AYAR['sis'])
    if yog <= 0:
        return
    m = bpy.data.materials.new("Am_sis")
    try:
        m.use_nodes = True
    except Exception:
        pass
    _MADE['materials'].append(m)
    nt = m.node_tree
    o = cikis_dugumu(nt)
    pb = nt.nodes.get("Principled BSDF")
    if pb is not None:
        nt.nodes.remove(pb)
    try:
        v = nt.nodes.new("ShaderNodeVolumePrincipled")
        v.inputs["Color"].default_value = (*hx('#FFDDBE'), 1)
        v.inputs["Density"].default_value = yog
        v.inputs["Anisotropy"].default_value = 0.55
    except Exception:
        v = nt.nodes.new("ShaderNodeVolumeScatter")
        v.inputs["Density"].default_value = yog
        set_in(v, ("Anisotropy",), 0.55)
    nt.links.new(v.outputs[0], o.inputs["Volume"])
    ob = blok((70.0, 160.0, 17.0), m, (0.0, 48.0, 8.4))
    try:
        ob.display_type = 'WIRE'
    except Exception:
        pass


def gok(world):
    """Gokyuzu: ufukta turuncu, yukari dogru pembe, mor ve koyu lacivert (bakis yonunun Z'si); gunesin battigi yonde
    (sokagin ucu, hafif sag) sicak bir hale; ufka yakin ince, pembe-turuncu bulut seritleri."""
    nt = world.node_tree
    bg = nt.nodes.get("Background")
    if bg is None:
        return
    try:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        yon = nt.nodes.new("ShaderNodeVectorMath")
        yon.operation = 'NORMALIZE'
        nt.links.new(tc.outputs["Generated"], yon.inputs[0])
        ay = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(yon.outputs["Vector"], ay.inputs[0])
        cr = _rampa(nt, [(0.0, '#FFA05C'), (0.05, '#F77E70'), (0.16, '#9A62A0'), (0.40, '#383468'), (1.0, '#14163A')])
        nt.links.new(ay.outputs["Z"], gir(cr, "Fac", "Factor"))
        renk = cr.outputs["Color"]
        try:
            # gunes halesi: bakis yonu ile gunes yonunun nokta carpimi
            g = Vector(GUNES_YONU).normalized()
            nc = nt.nodes.new("ShaderNodeVectorMath")
            nc.operation = 'DOT_PRODUCT'
            nt.links.new(yon.outputs["Vector"], nc.inputs[0])
            nc.inputs[1].default_value = (-g.x, -g.y, -g.z)
            hale = _rampa(nt, [(0.80, '#000000'), (0.95, '#6A2A10'), (0.992, '#FF9A4A'), (1.0, '#FFE2B0')])
            nt.links.new(cik(nc, "Value"), gir(hale, "Fac", "Factor"))
            renk = renk_karistir(nt, 1.0, renk, hale.outputs["Color"], 'ADD')
            # bulut seritleri: yatayda uzamis gurultu, yalniz ufka yakin kusakta
            olc = nt.nodes.new("ShaderNodeVectorMath")
            olc.operation = 'MULTIPLY'
            nt.links.new(yon.outputs["Vector"], olc.inputs[0])
            olc.inputs[1].default_value = (1.0, 1.0, 9.0)
            bulut = aralik(nt, gurultu(nt, olc.outputs["Vector"], 2.6, 5.0, 0.6), 0.52, 0.72, 0.0, 1.0)
            kusak = islem(nt, 'MULTIPLY', aralik(nt, ay.outputs["Z"], 0.03, 0.12, 0.0, 1.0), aralik(nt, ay.outputs["Z"], 0.22, 0.42, 1.0, 0.0))
            renk = renk_karistir(nt, islem(nt, 'MULTIPLY', islem(nt, 'MULTIPLY', bulut, kusak), 0.75), renk, '#FF8E6A')
        except Exception as e:
            log("gokyuzu halesi / bulut kurulamadi (yalniz gecis):", e)
        nt.links.new(renk, bg.inputs["Color"])
    except Exception as e:
        log("gokyuzu gecisi kurulamadi (duz renk):", e)
        bg.inputs[0].default_value = (*hx('#5A4C8C'), 1)
    bg.inputs[1].default_value = 1.0 * AYAR['gok_isik']


GUNES_YONU = (-0.55, -1.0, -0.40)   # isigin gittigi yon: gunes sagda, sokagin ucunda, alcakta (~19 derece)
SCOOTER_YERI = (-2.35, -8.6, 0.0)
KAMERA_YERI = (0.9, -17.0, 1.65)


def arka_ciz(cam, cd):
    rnd = random.Random(int(AYAR['tohum']))
    # zemin: islak asfalt, parke kaldirim, tas bordur, serit cizgileri, yaya gecidi, rogar
    blok((8.2, 190.0, 0.1), asfalt_mat(), (0, 70.0, -0.05))
    kaldirim = kaldirim_mat()
    bordur = tas_mat('#9C9893', 0.6)
    for s in (-1, 1):
        blok((3.3, 190.0, Z_KALDIRIM), kaldirim, (s * 5.65, 70.0, Z_KALDIRIM / 2))
        blok((0.22, 190.0, Z_KALDIRIM + 0.02), bordur, (s * 4.06, 70.0, (Z_KALDIRIM + 0.02) / 2), bevel=0.03)
        blok((0.34, 190.0, 0.012), M('#1C1D20', 0.25, 0.3), (s * 3.80, 70.0, 0.004))   # oluk (islak, koyu)
    serit = M('#D8D2BC', 0.45, 0.15)
    y = 2.0
    while y < 74.0:
        blok((0.14, 2.4, 0.006), serit, (0, y, 0.004))
        y += 5.5
    guvenli("yaya gecidi", yaya_gecidi, -5.2, -2.2)
    guvenli("rogar", rogar, 1.5, -7.6)
    guvenli("rogar", rogar, -1.2, 16.0)
    # iki yanda binalar (ayrinti kameraya uzakliga gore)
    tabelalar = list(TABELALAR)
    rnd.shuffle(tabelalar)
    ti = 0
    for s in (-1, 1):
        y = -20.0 if s < 0 else -19.0
        while y < 72.0:
            g = rnd.uniform(7.5, 11.0)
            kat = rnd.randint(2, 4)
            detay = 2 if y < 14.0 else (1 if y < 40.0 else 0)
            t0 = time.time()
            bina(s, y, min(g, 75.0 - y), kat, rnd, tabelalar[ti % len(tabelalar)], detay)
            log("  bina s=%d y=%.1f kat=%d detay=%d %.1fs (%d nesne)" % (s, y, kat, detay, time.time() - t0, len(OBJS)))
            ti += 1
            y += g
    karsi_binalar(rnd)
    for i, yy in enumerate((-4.0, 12.0, 28.0, 44.0, 60.0)):
        guvenli("lamba", lamba, -4.55, yy, -1, True)
        guvenli("lamba", lamba, 4.55, yy + 8.0, 1, True)
    for yy in (3.0, 15.0, 27.0, 41.0, 56.0):
        guvenli("ampul dizisi", ampul_dizisi, yy, rnd)
    for s in (-1, 1):
        for yy in (-9.0, -6.5, 0.0, 3.0, 7.0, 16.0, 19.0, 23.0):
            yb = yy + (0.0 if s < 0 else 1.5)
            if not (-5.8 < yb < -1.6):   # yaya gecidinin onu acik
                guvenli("baba", baba, s * 4.38, yb)
    # on plan: scooter (solda), canta ve kafe (sagda), saksilar; orta mesafede bank, cop kutusu, ikinci scooter
    guvenli("scooter", scooter, bos_nesne("Am_scooter", SCOOTER_YERI, (0.0, math.radians(4.0), -2.05)))
    guvenli("termal canta", termal_canta, bos_nesne("Am_termal", (4.85, -6.6, Z_KALDIRIM), (0.0, 0.0, 0.55)))
    guvenli("kafe", kafe, 5.75, -2.2, rnd)
    guvenli("kafe", kafe, 5.9, 1.6, rnd)
    guvenli("saksi", saksi, -6.4, -5.0, rnd)
    guvenli("saksi", saksi, 6.5, 4.2, rnd)
    guvenli("saksi", saksi, -6.3, 9.0, rnd)
    guvenli("bank", bank, -5.6, 5.2, -1)
    guvenli("cop kutusu", cop_kutusu, 4.75, 9.0)
    guvenli("scooter 2", scooter, bos_nesne("Am_scooter2", (3.55, 13.5, 0.0), (0.0, math.radians(4.0), 0.35)), '#D8553A', False, False)
    # isik: alcak aksam gunesi (sagdan, sokagin ucundan; ust katlar ve sol cepheler altin), cok hafif soguk on dolgu
    gd = bpy.data.lights.new("Am_gunes", 'SUN')
    gd.energy = 3.4 * AYAR['gunes_isik']
    gd.color = (1.0, 0.60, 0.34)
    try:
        gd.angle = math.radians(2.0)
    except Exception:
        pass
    _MADE['lights'].append(gd)
    go = bpy.data.objects.new("Am_gunes", gd)
    SC.collection.objects.link(go)
    go.rotation_euler = Vector(GUNES_YONU).normalized().to_track_quat('-Z', 'Y').to_euler()
    EKSTRA.append(go)
    alan_isik("Am_dolgu", (1.0, -22.0, 6.0), (0.0, 0.0, 1.0), 700, 8.0, (0.66, 0.74, 1.0))
    # on plan icin yumusak sicak kenar isigi (scooter ve canta govdeden ayrilsin)
    alan_isik("Am_kenar", (-6.0, -3.0, 3.2), SCOOTER_YERI[:2] + (0.9,), 260, 2.5, (1.0, 0.72, 0.44))
    guvenli("sis", sis_hacmi)
    # kamera: goz hizasinda, sokagin ortasindan biraz sagda, ufka bakar; odak scooter'da, genis diyafram (arka plan hafif bulanik)
    cd.type = 'PERSP'
    cd.sensor_fit = 'HORIZONTAL'
    cd.lens = AYAR['lens']
    cd.shift_x = cd.shift_y = 0.0
    cd.clip_start = 0.1
    cd.clip_end = 500.0
    cam.location = KAMERA_YERI
    look_at(cam, (0.0, 60.0, 4.0))
    try:
        fs = float(AYAR['diyafram'])
        cd.dof.use_dof = fs > 0
        if fs > 0:
            odak = float(AYAR['odak'])
            if odak <= 0:
                odak = (Vector(SCOOTER_YERI) - Vector(KAMERA_YERI)).length + 0.8
            cd.dof.focus_distance = odak
            cd.dof.aperture_fstop = fs
            try:
                cd.dof.aperture_blades = 7
            except Exception:
                pass
    except Exception as e:
        log("alan derinligi ayarlanamadi:", e)


# ------------------------------------------------------------------ (c) render sonrasi: parlama, kose karartma, bulanik kopya
def _kutu_bulanik(a, r, np):
    """Kutu bulanikligi (kumulatif toplamla; uc kez ust uste ~Gauss). a: (h, w, k) float32, r: yaricap (piksel)."""
    if r < 1:
        return a
    for eksen in (0, 1):
        dolgu = [(0, 0)] * a.ndim
        dolgu[eksen] = (r + 1, r)
        c = np.cumsum(np.pad(a, dolgu, mode='edge'), axis=eksen, dtype=np.float64)
        n = a.shape[eksen]
        ust = np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), axis=eksen)
        alt = np.take(c, np.arange(0, n), axis=eksen)
        a = ((ust - alt) / (2 * r + 1)).astype(np.float32)
    return a


def _kucult(a, k, np):
    h, w = (a.shape[0] // k) * k, (a.shape[1] // k) * k
    return a[:h, :w].reshape(h // k, k, w // k, k, a.shape[2]).mean(axis=(1, 3))


def _buyut(a, k, h, w, np):
    b = np.repeat(np.repeat(a, k, axis=0), k, axis=1)
    if b.shape[0] < h or b.shape[1] < w:
        b = np.pad(b, ((0, max(0, h - b.shape[0])), (0, max(0, w - b.shape[1])), (0, 0)), mode='edge')
    return b[:h, :w]


def _png_oku(yol, np):
    img = bpy.data.images.load(yol, check_existing=False)
    try:
        w, h = img.size[0], img.size[1]
        a = np.empty(w * h * 4, dtype=np.float32)
        img.pixels.foreach_get(a)
    finally:
        bpy.data.images.remove(img)
    return a.reshape(h, w, 4)[:, :, :3].copy()


def _png_yaz(yol, rgb, np):
    h, w = rgb.shape[0], rgb.shape[1]
    a = np.ones((h, w, 4), dtype=np.float32)
    a[:, :, :3] = np.clip(rgb, 0.0, 1.0)
    img = bpy.data.images.new("Am_son", w, h, alpha=False)
    try:
        img.pixels.foreach_set(a.ravel())
        img.filepath_raw = yol
        img.file_format = 'PNG'
        img.save()
    finally:
        bpy.data.images.remove(img)
    mb = os.path.getsize(yol) / 1048576.0 if os.path.exists(yol) else 0.0
    log("yazildi %s (%dx%d, %.1f MB)" % (yol, w, h, mb) + ("  UYARI: 10 MB'tan buyuk" if mb > 10 else ""))


def son_islem(ham, hedef, bulanik):
    """Ham render'dan (OUT_DIR/arka_ham.png) oyunun kullandigi iki gorsel:
      hedef   (arka.png)          parlama (neon, lamba ve vitrinlerin cevresinde yumusak isik halesi) + hafif kose karartma
      bulanik (arka_bulanik.png)  ayni sahnenin yari boyutta, iyice bulanik ve karartilmis hali: Kayitlar ve Ayarlar ekranlarinin
                                  arka plani (cam panellerin altinda dikkat dagitmaz)
    Derleyici (compositor) yerine numpy: Blender surumleri arasinda degismez. Islem ekran (sRGB) degerleri uzerinde."""
    import numpy as np
    a = _png_oku(ham, np)
    h, w = a.shape[0], a.shape[1]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # kose karartma icin merkezden uzaklik (0 merkez, 1 kose)
    uz = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / 1.4142
    guc = float(AYAR['parlama'])
    if guc > 0:
        parlak = a.max(axis=2, keepdims=True)
        maske = np.clip((parlak - 0.74) / 0.26, 0.0, 1.0) ** 2
        k = 4
        kucuk = _kucult(a * maske, k, np)
        genis = kucuk
        for _ in range(3):
            genis = _kutu_bulanik(genis, max(1, int(round(w / k * 0.022))), np)
        dar = kucuk
        for _ in range(3):
            dar = _kutu_bulanik(dar, max(1, int(round(w / k * 0.006))), np)
        hale = _buyut(genis * 0.65 + dar * 0.55, k, h, w, np)
        for _ in range(2):
            hale = _kutu_bulanik(hale, 2, np)
        a = 1.0 - (1.0 - a) * (1.0 - np.clip(hale * guc, 0.0, 1.0))
    kk = float(AYAR['kose_karartma'])
    son = a * (1.0 - kk * np.clip(uz, 0.0, 1.0)[:, :, None] ** 2.2) if kk > 0 else a
    _png_yaz(hedef, son, np)
    # bulanik, karartilmis kopya (yari boyut)
    b = _kucult(a, 2, np)
    r = max(2, int(round(b.shape[1] * float(AYAR['bulanik_yaricap']))))
    for _ in range(3):
        b = _kutu_bulanik(b, r, np)
    uz2 = _kucult(uz[:, :, None], 2, np)
    # doygunlugu biraz dusur, morumsu geceye cek, kenarlari daha da karart
    gri = b.mean(axis=2, keepdims=True)
    b = gri + (b - gri) * 0.80
    b = b * float(AYAR['bulanik_parlaklik']) * np.array([1.0, 0.93, 1.02], dtype=np.float32)
    b = b * (1.0 - 0.55 * np.clip(uz2, 0.0, 1.0) ** 1.8)
    _png_yaz(bulanik, b, np)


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
    ham = os.path.join(OUT_DIR, "arka_ham.png")   # u196: ham render; arka.png ve arka_bulanik.png bundan (son_islem)
    cizildi = False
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
        # u196: gurultu ve parlak noktalar (ates bocekleri) icin: dolayli isik kirpma, kostik yok, uyarlamali ornekleme
        for ad, deger in (("sample_clamp_indirect", 8.0), ("caustics_reflective", False), ("caustics_refractive", False),
                          ("use_adaptive_sampling", True), ("adaptive_threshold", 0.01), ("volume_bounces", 1),
                          ("transparent_max_bounces", 12)):
            try:
                setattr(SC.cycles, ad, deger)
            except Exception as e:
                log("cycles ayari", ad, e)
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

        # u247: KURYE_LOGO=tema -> yalniz temali logo (logo_tema.png + toon logo); eski logo, arka plan ve son islem atlanir
        if LOGO_TEMA:
            try:
                tema_ana(cam, cd, bg)
            except Exception:
                log("HATA logo tema\n" + traceback.format_exc())
            return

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
                try:
                    SC.view_settings.look = str(AYAR['gorunus'])   # yoksa (Filmic / eski surum) 'None' kalir
                except Exception:
                    pass
                SC.view_settings.exposure = AYAR['arka_pozlama']
                gok(world)
                arka_ciz(cam, cd)
                log("sahne kuruldu: %d nesne %.1fs" % (len(OBJS), time.time() - t1))
                ciz(ham, int(AYAR['arka_gen']), int(AYAR['arka_yuk']), int(AYAR['ornek_arka']))
                log("ok arka %d nesne %.1fs" % (len(OBJS), time.time() - t1))
                cizildi = True
            except Exception:
                log("HATA arka\n" + traceback.format_exc())
            sahneyi_bosalt(cam)

        # (c) render sonrasi: ham render'dan arka.png (parlama, kose karartma) ve arka_bulanik.png
        if cizildi or (istendi("son") and secim):
            if not os.path.exists(ham):
                log("HATA son islem: ham render yok (once arka'yi ciz):", ham)
            else:
                try:
                    son_islem(ham, os.path.join(CIKTI, "arka.png"), os.path.join(CIKTI, "arka_bulanik.png"))
                    log("ok son islem")
                except Exception:
                    log("HATA son islem (ham render oldugu gibi kopyalaniyor; arka_bulanik.png yok)\n" + traceback.format_exc())
                    try:
                        shutil.copyfile(ham, os.path.join(CIKTI, "arka.png"))
                    except Exception as e:
                        log("kopyalanamadi:", e)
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
