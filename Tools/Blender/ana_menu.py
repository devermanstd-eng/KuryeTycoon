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
