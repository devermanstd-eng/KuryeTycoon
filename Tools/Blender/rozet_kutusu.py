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
                           sicak masa lambasi isik havuzu, kenarlarda kask, kupa, fatura, bozuk paralar). Opak, 16:9
                           (yerlesim.json > sahne). Kutu cercevesi sahnede sahne.x0/y0/y1 dikdortgenine oturur; Unity panonun
                           tum alanina "cover" serer ve rozetleri ayni donusumle yerlestirir. Varsayilan calisma bunu da uretir.
Ayar: ~/FoxCourier/hud_icons_final/rozet_kutusu/cfg.json (AYAR anahtarlari; ornek: {"kutu_isik": 1.2, "ornek_kutu": 64}).
Yalniz bir kismi: KURYE_HUD_SADECE=kutu (kutu+sahne) | sahne | rozetler | nesneler | <kod>,<kod> (virgulle).
Eksenler: x saga, z yukari, on -Y (kamera -Y'den +Y'ye bakar).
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
Y_CEK_YUZEY = 1.15    # cekmece kadife tabani: nesneler bu duzlemde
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


# ------------------------------------------------------------------ malzemeler
def metal(renk, puruz=0.28):
    k = ('metal', renk, puruz)
    if k in _MATS:
        return _MATS[k]
    m = bpy.data.materials.new("Rk_metal")
    try:
        m.use_nodes = True
    except Exception:
        pass
    b = m.node_tree.nodes.get("Principled BSDF")
    col = hx(PAL.get(renk, renk))
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = puruz
    set_in(b, ("Metallic",), 1.0)
    m.diffuse_color = (*col, 1)
    _MATS[k] = m
    _MADE['materials'].append(m)
    return m


def kadife(renk, puruz=0.88):
    k = ('kadife', renk, puruz)
    if k in _MATS:
        return _MATS[k]
    m = bpy.data.materials.new("Rk_kadife")
    try:
        m.use_nodes = True
    except Exception:
        pass
    b = m.node_tree.nodes.get("Principled BSDF")
    col = hx(PAL.get(renk, renk))
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = puruz
    set_in(b, ("Specular IOR Level", "Specular"), 0.2)
    set_in(b, ("Sheen Weight", "Sheen"), 1.0)
    set_in(b, ("Sheen Roughness",), 0.35)
    set_in(b, ("Sheen Tint",), (1.0, 0.72, 0.74, 1.0))   # 4.x'te renk; 3.x'te sayi (set_in hatayi yutar)
    m.diffuse_color = (*col, 1)
    _MATS[k] = m
    _MADE['materials'].append(m)
    return m


def ahsap(koyu='#2E170C', acik='#5E3219', puruz=0.40):
    """Koyu ceviz: dalga dokusuyla yatay damar (doku kurulamazsa duz renk)."""
    k = ('ahsap', koyu, acik, puruz)
    if k in _MATS:
        return _MATS[k]
    m = bpy.data.materials.new("Rk_ahsap")
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*hx(koyu), 1)
    b.inputs["Roughness"].default_value = puruz
    set_in(b, ("Coat Weight", "Clearcoat"), 0.35)
    set_in(b, ("Coat Roughness", "Clearcoat Roughness"), 0.14)
    try:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (0.35, 0.35, 2.4)
        wv = nt.nodes.new("ShaderNodeTexWave")
        wv.wave_type = 'BANDS'
        wv.bands_direction = 'Z'
        wv.inputs["Scale"].default_value = 3.0
        wv.inputs["Distortion"].default_value = 7.0
        wv.inputs["Detail"].default_value = 3.0
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].color = (*hx(koyu), 1)
        cr.color_ramp.elements[1].color = (*hx(acik), 1)
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
        nt.links.new(wv.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
    except Exception as e:
        log("ahsap dokusu kurulamadi (duz renk):", e)
    m.diffuse_color = (*hx(koyu), 1)
    _MATS[k] = m
    _MADE['materials'].append(m)
    return m


def pirinc_plaka():
    """u190b: fiyat / levha plakasi. Tam metal ve parlak pirinc, kameranin karsisindaki bir isigi ayna gibi yansitiyordu
    (sagdaki "500" plakasi dolgu isiginin yansimasiyla bembeyaz cikti). Yari metal, mat saten: lamba isigini dagitarak alir,
    butun plakalar ayni tonda."""
    k = ('plaka',)
    if k in _MATS:
        return _MATS[k]
    m = bpy.data.materials.new("Rk_plaka")
    try:
        m.use_nodes = True
    except Exception:
        pass
    b = m.node_tree.nodes.get("Principled BSDF")
    col = hx('#B8913F')
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = 0.55
    set_in(b, ("Metallic",), 0.45)
    set_in(b, ("Specular IOR Level", "Specular"), 0.3)
    m.diffuse_color = (*col, 1)
    _MATS[k] = m
    _MADE['materials'].append(m)
    return m


def mine(renk):
    """Emaye: parlak cilali renk."""
    return M(renk, 0.16, 0.9)


ALTIN = lambda: metal('#E8B84A', 0.24)
ALTIN_K = lambda: metal('#A97C2A', 0.34)
GUMUS = lambda: metal('#C9CED8', 0.22)
KOMUR = lambda: M('char', 0.45, 0.2)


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
    prism(dis, 0.14, ALTIN_K(), loc=(0, 0.06, 0), bevel=0.03)
    prism(olcekle(dis, 0.86), 0.10, mine(renk), loc=(0, -0.02, 0), bevel=0.02)
    ring_prism(dis, olcekle(dis, 0.86), 0.16, ALTIN(), loc=(0, -0.03, 0), bevel=0.025)
    ring_prism(olcekle(dis, 0.77), olcekle(dis, 0.735), 0.04, ALTIN(), loc=(0, -0.075, 0), bevel=0.008)


def rz_dakik_odeyici():
    """Dakik odeyici: mavi rozet, beyaz saat kadrani (12'yi gosteren akrep, 3'u gosteren yelkovan)."""
    pin_govde(daire(), '#2F6FD6')
    cyl(0.52, 0.08, M('white', 0.25, 0.6), (0, -0.10, 0), axis='Y', bevel=0.02)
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
    box((1.12, 0.06, 0.07), M('cream', 0.3, 0.6), (0, -0.13, -0.27), bevel=0.02)
    chain([(-0.30, -0.15, 0.44), (-0.15, -0.15, 0.54), (0.0, -0.15, 0.45), (0.15, -0.15, 0.54), (0.30, -0.15, 0.44)], 0.04, KOMUR())
    return (0.18, 0, 0)


def rz_kart_ustasi():
    """Kart ustasi: mor kalkan, yelpaze gibi acilmis uc oyun karti (ortadakinde kalp)."""
    pin_govde(kalkan(), '#7B4BD8')
    beyaz = M('white', 0.25, 0.6)
    kirmizi = M('red', 0.25, 0.7)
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
    kr = M('kraft', 0.55, 0.15)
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
    rb((0.80, 0.30, 0.80), M('white', 0.2, 0.8), (0, -0.12, 0), rot=(0, a, 0), r=0.12)
    nk = M('#B0222A', 0.3, 0.7)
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
    sph(0.075, M('red', 0.1, 1.0), (0, -0.22, -0.30), scale=(1, 0.6, 1))
    for x in (-0.32, 0.32):
        sph(0.05, M('blue', 0.1, 1.0), (x, -0.21, -0.30), scale=(1, 0.6, 1))
    return (0.18, 0, 0)


def rz_altin_dokunus():
    """Altin dokunus: kirmizi rozet, kurdeleli altin paket ve pariltilar."""
    pin_govde(daire(), '#C8323A')
    rb((0.78, 0.36, 0.62), ALTIN(), (0, -0.14, -0.08), r=0.08)
    kr = M('cream', 0.3, 0.6)
    box((0.12, 0.39, 0.64), kr, (0, -0.14, -0.08), bevel=0.015)
    box((0.80, 0.39, 0.12), kr, (0, -0.14, -0.08), bevel=0.015)
    for sx in (-1, 1):
        torus(0.10, 0.035, kr, (0.10 * sx, -0.14, 0.30), axis='Y', rz=0.03)
    bz = M('white', 0.2, 0.8, 0.4)
    for x, z, s in ((0.50, 0.40, 0.15), (-0.50, 0.34, 0.11), (0.42, -0.50, 0.09)):
        prism(star_pts(s, s * 0.28, n=4), 0.05, bz, loc=(x, -0.14, z), bevel=0.01)
    return (0.18, 0, 0)


def rz_saglam_temel():
    """Saglam temel: arduvaz sekizgen, piramit gibi dizilmis tuglalar ve beton temel."""
    pin_govde(cokgen(1.0, 8, math.pi / 8), '#5B6B85')
    tg = M('#C9653A', 0.6, 0.1)
    box((1.04, 0.16, 0.10), M('grey_l', 0.5, 0.2), (0, -0.12, -0.46), bevel=0.02)
    for z, xs in ((-0.30, (-0.38, 0.0, 0.38)), (-0.08, (-0.19, 0.19)), (0.14, (0.0,))):
        for x in xs:
            box((0.34, 0.16, 0.19), tg, (x, -0.12, z), bevel=0.025)
    return (0.18, 0, 0)


def rz_hizli_ogrenen():
    """Hizli ogrenen: gece mavisi rozet, altin simsek ve kucuk yildizlar."""
    pin_govde(daire(), '#22305E')
    simsek = [(0.10, 0.64), (-0.34, -0.02), (-0.03, -0.02), (-0.15, -0.64), (0.36, 0.10), (0.04, 0.10)]
    prism(simsek, 0.12, ALTIN(), loc=(0, -0.13, 0), bevel=0.03)
    kr = M('cream', 0.3, 0.6, 0.3)
    for x, z, s in ((-0.44, 0.38, 0.10), (0.46, 0.40, 0.08), (0.40, -0.42, 0.07)):
        prism(star_pts(s, s * 0.45), 0.05, kr, loc=(x, -0.12, z), bevel=0.01)
    return (0.18, 0, 0)


# ------------------------------------------------------------------ marka gelistirmesi nesneleri (z yukari, on -Y)
def ns_sermaye():
    """Sermaye: uc altin para kulesi ve onunde bantli banknot destesi."""
    au = ALTIN()
    for x, y, n in ((-0.48, 0.10, 6), (0.04, 0.28, 9), (0.52, -0.02, 4)):
        for i in range(n):
            cyl(0.32, 0.10, au, (x + 0.015 * math.sin(i * 1.7), y, -0.72 + i * 0.105), bevel=0.02, segs=40)
    box((0.96, 0.46, 0.24), M('#4FA35A', 0.5, 0.2), (-0.06, -0.52, -0.66), rot=(0, 0, 0.12), bevel=0.04)
    box((0.18, 0.48, 0.26), M('cream', 0.4, 0.3), (-0.06, -0.52, -0.66), rot=(0, 0, 0.12), bevel=0.02)
    return (-0.06, 0.0, 0.22)


def ns_taninmis_marka():
    """Taninmis marka: turuncu megafon, ses dalgalari."""
    cyl(0.24, 1.20, M('orange'), (0.15, 0, 0.18), axis='X', r2=0.78, bevel=0.05)
    torus(0.76, 0.07, M('orange_l'), (0.76, 0, 0.18), axis='X')
    cyl(0.75, 0.04, M('cream'), (0.74, 0, 0.18), axis='X', bevel=0.0)
    cyl(0.28, 0.22, M('white', 0.3, 0.4), (-0.52, 0, 0.18), axis='X', bevel=0.06)
    box((0.20, 0.22, 0.62), KOMUR(), (-0.18, 0, -0.38), rot=(0, 0.25, 0), bevel=0.06)
    for i, z in enumerate((0.70, 0.18, -0.34)):
        box((0.26, 0.08, 0.08), ALTIN(), (1.18, -0.05, z), rot=(0, (0.5 - i * 0.5), 0), bevel=0.03)
    return (-0.10, 0.0, 0.30)


def ns_kurye_agi():
    """Kurye agi: termal kurye cantasi, reflektor serit ve ustunde harita ignesi."""
    kr, krd = M('#E84B3A'), M('#B8322A')
    rb((1.20, 0.90, 1.08), kr, (0, 0, -0.30), r=0.14)
    box((1.24, 0.94, 0.07), krd, (0, 0, 0.12), bevel=0.03)
    box((1.00, 0.04, 0.10), M('#E8EEF5', 0.12, 0.9), (0, -0.46, -0.40), bevel=0.02)
    for x in (-0.36, 0.36):
        box((0.14, 0.10, 0.80), KOMUR(), (x, 0.48, -0.30), bevel=0.03)
    rd = M('red', 0.25, 0.6)
    cyl(0.001, 0.34, rd, (0.10, -0.05, 0.42), r2=0.20, bevel=0.0)
    sph(0.22, rd, (0.10, -0.05, 0.66))
    sph(0.08, M('white', 0.3, 0.4), (0.10, -0.25, 0.68))
    return (-0.08, 0.0, 0.30)


def ns_pazarlik_gucu():
    """Pazarlik gucu: ahsap tokmak ve ses takozu (pirinc bilezikli)."""
    ah, ahk = M('#8A4B22', 0.4, 0.4), M('#5A2E14', 0.45, 0.3)
    cyl(0.56, 0.18, ahk, (0.20, 0, -0.80), bevel=0.05)
    torus(0.50, 0.025, ALTIN(), (0.20, 0, -0.71), rz=0.02)
    bas_m = Vector((0.0, 0.0, 0.10))
    sap = Vector((-0.42, 0.0, -1.0)).normalized()
    eks = Vector((1.0, 0.0, -0.42)).normalized()
    rot = eks.to_track_quat('Z', 'Y').to_euler()
    cyl(0.26, 0.92, ah, tuple(bas_m), rot=tuple(rot), bevel=0.05)
    for s in (-0.30, 0.30):
        p = bas_m + eks * s
        torus(0.265, 0.03, ALTIN(), tuple(p), rot=tuple(rot))
    capsule(tuple(bas_m), tuple(bas_m + sap * 0.95), 0.07, ah)
    return (-0.08, 0.0, 0.35)


def ns_deneyimli_yonetim():
    """Deneyimli yonetim: kontrol listeli pano (clipboard), uc yesil tik."""
    rb((1.20, 0.10, 1.60), M('#A8743E', 0.45, 0.3), (0, 0, 0), r=0.06, sub=0)
    box((1.00, 0.04, 1.32), M('paper', 0.45, 0.2), (0, -0.07, -0.07), bevel=0.01)
    box((0.50, 0.14, 0.20), GUMUS(), (0, -0.07, 0.78), bevel=0.03)
    gr, gl = M('green', 0.25, 0.6), M('grey', 0.5, 0.2)
    for z in (0.34, -0.06, -0.46):
        chain([(-0.36, -0.11, z + 0.02), (-0.28, -0.11, z - 0.07), (-0.13, -0.11, z + 0.12)], 0.035, gr)
        box((0.44, 0.02, 0.05), gl, (0.17, -0.095, z), bevel=0.01)
    return (0.10, 0.0, 0.32)


def ns_hazir_sistemler():
    """Hazir sistemler: tablet, ekranda altin disli ve yesil cubuklar."""
    box((1.56, 0.12, 1.08), M('navy', 0.3, 0.5), (0, 0, 0), bevel=0.08, seg=5)
    box((1.36, 0.04, 0.88), M('#3BA7E8', 0.15, 0.9, 0.35), (0, -0.06, 0), bevel=0.02)
    ring_prism(dislicark(0.30, 0.24, 8), daire(0.10, 32), 0.08, ALTIN(), loc=(-0.24, -0.11, 0.02), bevel=0.015)
    gr = M('green', 0.25, 0.6, 0.2)
    for i, h in enumerate((0.22, 0.36, 0.50)):
        box((0.11, 0.04, h), gr, (0.26 + i * 0.16, -0.10, -0.30 + h / 2), bevel=0.012)
    return (0.22, 0.0, 0.28)


ROZETLER = {"dakik_odeyici": rz_dakik_odeyici, "erken_kus": rz_erken_kus, "kart_ustasi": rz_kart_ustasi,
            "tefecinin_dostu": rz_tefecinin_dostu, "sansli_zar": rz_sansli_zar, "vip_agi": rz_vip_agi,
            "altin_dokunus": rz_altin_dokunus, "saglam_temel": rz_saglam_temel, "hizli_ogrenen": rz_hizli_ogrenen}
NESNELER = {"sermaye": ns_sermaye, "taninmis_marka": ns_taninmis_marka, "kurye_agi": ns_kurye_agi,
            "pazarlik_gucu": ns_pazarlik_gucu, "deneyimli_yonetim": ns_deneyimli_yonetim, "hazir_sistemler": ns_hazir_sistemler}


# ------------------------------------------------------------------ kutu
def etiket_plakasi(u, v, y_on, w, h, mat, kenar):
    """Pirinc fiyat / ad plakasi; on yuzu y_on'da, resimde (u, v) merkezli w x h (oran)."""
    p = nokta(u, v, y_on)
    W, H = genislik(w, y_on), yukseklik(h, y_on)
    box((W + 0.035, 0.03, H + 0.035), kenar, (p.x, y_on + 0.03, p.z), bevel=0.01)
    box((W, 0.03, H), mat, (p.x, y_on + 0.015, p.z), bevel=0.008)


def kutu_ciz():
    Lk, Lt, Lc = YER['kutu'], YER['tepsi'], YER['cekmece']
    eb = YER['etiketBoy']
    ah = ahsap()
    ahk = ahsap('#1E0F07', '#3C2010', 0.5)
    kd, kdk = kadife('#6A1426'), kadife('#3E0A16')
    pr, prk = metal('#D6AE5C', 0.26), metal('#8E6C2E', 0.36)
    plk = pirinc_plaka()   # u190b: fiyat ve levha plakalari: saten pirinc (ayna gibi isik yansitmasin, hepsi esit parlak)

    def cubuk(x0, x1, z0, z1, mat=ah, y0=Y_ON, y1=Y_ARKA, bevel=0.05):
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
    box((Xi1 - Xi0 + 0.12, 0.30, Zi1 - Zi0 + 0.12), kd, ((Xi0 + Xi1) / 2, Y_KADIFE + 0.15, (Zi0 + Zi1) / 2), bevel=0.0)
    # çerçevenin iç kenarında ince pirinç çıta, dış köşelerde pirinç köşebent
    t = 0.035
    for x0, x1, z0, z1 in ((Xi0, Xi1, Zi1 - t, Zi1), (Xi0, Xi1, Zi0, Zi0 + t), (Xi0, Xi0 + t, Zi0, Zi1), (Xi1 - t, Xi1, Zi0, Zi1)):
        cubuk(x0, x1, z0, z1, pr, Y_ON - 0.012, Y_ON + 0.02, 0.008)
    c = 0.24
    for x, z in ((X0, Z1), (X1, Z1), (X0, Z0), (X1, Z0)):
        sx = 1 if x == X0 else -1
        sz = -1 if z == Z1 else 1
        box((c, 0.03, c), pr, (x + sx * c / 2, Y_ON - 0.012, z + sz * c / 2), bevel=0.012)
    for sx in (-1, 1):
        cyl(0.07, 0.42, pr, (sx * (X1 - X0) * 0.32, Y_ON + 0.02, Z1 + 0.02), axis='X', bevel=0.015)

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
    cubuk(Xd0, Xd1, Zd0, Zd0 + w, ah, Y_CEK_UST, Y_CEK_ALT, 0.03)
    cubuk(Xd0, Xd0 + w, Zd0 + w, Zd1, ah, Y_CEK_UST, Y_CEK_ALT, 0.03)
    cubuk(Xd1 - w, Xd1, Zd0 + w, Zd1, ah, Y_CEK_UST, Y_CEK_ALT, 0.03)
    cubuk(Xd0 + w, Xd1 - w, Zd1 - w, Zd1, ah, Y_CEK_UST, Y_CEK_ALT, 0.03)
    cubuk(Xd0 + w, Xd1 - w, Zd0 + w, Zd1 - w, ahk, Y_CEK_YUZEY + 0.05, Y_CEK_ALT, 0.0)
    box((Xd1 - Xd0 - 2 * w, 0.05, Zd1 - Zd0 - 2 * w), kd, ((Xd0 + Xd1) / 2, Y_CEK_YUZEY + 0.025, (Zd0 + Zd1) / 2), bevel=0.0)
    box((0.50, 0.05, 0.05), pr, ((Xd0 + Xd1) / 2, Y_CEK_UST - 0.02, Zd0 + w / 2), bevel=0.015)   # tutamak
    us = [n['x'] for n in YER['nesneler']]
    for i in range(len(us) - 1):
        x = nokta((us[i] + us[i + 1]) / 2, 0.8, Y_CEK_YUZEY).x
        cubuk(x - 0.025, x + 0.025, Zd0 + w, Zd1 - w, ahk, Y_CEK_UST + 0.12, Y_CEK_YUZEY, 0.012)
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


def masaya(S, u, v, aci, fn):
    """Masaya bir nesne koy: fn() yerel z-yukari ciziminde (z = 0 masa ustu), masanin normali kameraya (-Y)."""
    global ROOT
    p = snokta(S, u, v, Y_MASA)
    ROOT = bos_nesne("Rk_masa_nesne", (p.x, Y_MASA, p.z), (math.pi / 2, aci, 0))
    try:
        fn()
    finally:
        ROOT = None


def ms_kupa():
    """Kahve kupasi (ustten: kahve, kenar, kulp)."""
    sr = M('#E9E2D4', 0.3, 0.6)
    cyl(0.62, 1.10, sr, (0, 0, 0.55), bevel=0.05)
    cyl(0.63, 0.22, M('#F07A1A', 0.35, 0.5), (0, 0, 0.62), bevel=0.02)
    cyl(0.54, 0.04, M('#3A2214', 0.12, 0.8), (0, 0, 1.04), bevel=0.0)
    torus(0.58, 0.045, sr, (0, 0, 1.10))
    torus(0.30, 0.08, sr, (0.72, 0, 0.58), axis='Y')


def ms_telefon():
    """Kurye telefonu (u191: kaskin yerine; kubbe ustten bakista kameraya tasip sag altta dev gorunuyordu). Duz, masada yatar:
    siyah govde, koyu lacivert ekran, ustte turuncu uygulama seridi, ortada iki siparis karti ve yesil 'teslim' dugmesi."""
    box((1.05, 2.05, 0.09), KOMUR(), (0, 0, 0.045), bevel=0.06)
    box((0.93, 1.85, 0.01), M('#14233A', 0.2, 0.6, emit=0.25), (0, 0, 0.095), bevel=0.0)
    box((0.93, 0.26, 0.012), M('#F07A1A', 0.35, 0.4, emit=0.35), (0, 0.78, 0.1), bevel=0.0)
    for k in range(2):
        box((0.80, 0.38, 0.012), M('#E9E2D4', 0.5, 0.2, emit=0.15), (0, 0.38 - k * 0.48, 0.1), bevel=0.01)
    box((0.62, 0.20, 0.014), M('#3DAA5C', 0.35, 0.4, emit=0.35), (0, -0.70, 0.1), bevel=0.02)


def ms_fatura():
    """Katlanmis fatura zarfi ve kirmizi 'odendi' muhru, ustunde iki bozuk para."""
    box((3.2, 1.9, 0.05), M('paper', 0.6, 0.1), (0, 0, 0.03), bevel=0.01)
    box((3.1, 0.02, 0.012), M('grey_l', 0.6, 0.1), (0, 0, 0.06), bevel=0.0)
    for i, w in enumerate((1.9, 1.5, 1.7)):
        box((w, 0.07, 0.01), M('grey', 0.6, 0.1), (-0.45 + (w - 1.9) / 2, -0.55 + i * 0.18, 0.06), bevel=0.0)
    ring_prism(daire(0.42, 48), daire(0.34, 48), 0.02, M('#B8322A', 0.5, 0.2), loc=(0.95, 0.45, 0.065), rot=(math.pi / 2, 0, 0), bevel=0.0)
    cyl(0.20, 0.05, ALTIN(), (-0.9, 0.35, 0.09), bevel=0.012)
    cyl(0.20, 0.05, ALTIN(), (-0.62, 0.52, 0.11), rot=(0.12, 0, 0), bevel=0.012)


def ms_paralar():
    for x, y, n in ((0.0, 0.0, 3), (0.55, 0.30, 1), (0.35, -0.45, 1)):
        for i in range(n):
            cyl(0.20, 0.05, ALTIN(), (x + 0.02 * i, y, 0.025 + i * 0.052), bevel=0.012)


def ms_kalem():
    capsule((-1.1, 0, 0.09), (0.95, 0, 0.09), 0.08, M('#F2C230', 0.4, 0.4))
    cyl(0.08, 0.22, M('kraft', 0.6, 0.1), (1.06, 0, 0.09), axis='X', r2=0.001, bevel=0.0)   # +x ucu sivri
    cyl(0.085, 0.16, GUMUS(), (-1.12, 0, 0.09), axis='X', bevel=0.01)


def masa_ciz(S):
    """Calisma masasi (tahta tabla), kutunun altinda yesil deri altlik ve kenarlarda kurye esyalari. Cizilenleri dondurur."""
    n0 = len(OBJS)
    t = Y_MASA + D
    xa, xb = S['sol'] * t, (S['sol'] + S['Tw']) * t
    za, zb = (S['ust'] - S['Th']) * t, S['ust'] * t
    gw, gh = (xb - xa) + 6.0, (zb - za) + 6.0
    cx, cz = (xa + xb) / 2, (za + zb) / 2
    tahta = ahsap('#2A180D', '#5C3A20', 0.35)
    n = 5
    ph = gh / n
    for i in range(n):
        box((gw, 0.30, ph - 0.04), tahta, (cx, Y_MASA + 0.15, cz - gh / 2 + ph * (i + 0.5)), bevel=0.012)
    box((gw, 0.10, gh), M('#0B0705', 0.8, 0.0), (cx, Y_MASA + 0.36, cz), bevel=0.0)
    # kutunun altindaki deri altlik
    Lk, Lc = YER['kutu'], YER['cekmece']
    a, b = nokta(Lk['x0'], Lk['y0'], Y_ON), nokta(Lk['x1'], Lk['y1'], Y_ON)
    zalt = nokta(0.5, Lc['y1'], Y_CEK_UST).z
    box((b.x - a.x + 1.6, 0.04, a.z - zalt + 2.6), M('#1F382B', 0.55, 0.25), ((a.x + b.x) / 2, Y_MASA - 0.02, (a.z + zalt) / 2 + 0.5), bevel=0.02)
    # kurye esyalari (kutuyu golgede birakmayacak kadar kenarda)
    masaya(S, 0.055, 0.50, 0.3, ms_kupa)
    masaya(S, 0.050, 0.20, 1.25, ms_kalem)
    masaya(S, 0.865, 0.15, 0.22, ms_fatura)
    masaya(S, 0.880, 0.80, -0.35, ms_telefon)
    masaya(S, 0.740, 0.90, 0.4, ms_paralar)
    masaya(S, 0.045, 0.86, -0.3, ms_paralar)
    return list(OBJS[n0:])


def sahne_isiklari():
    """Sicak masa lambasi (spot: ortada isik havuzu, kenarlara dogru karanlik), cok hafif soguk dolgu ve kapaga ust isik.
    Isiklar plakalarin ayna yansima konisinin (kameranin cevresi) disinda: plakalar esit parlak kalir."""
    k, kl = AYAR['kutu_isik'], AYAR['lamba_isik']
    ld = bpy.data.lights.new("Rk_lamba", 'SPOT')
    ld.energy = 4200 * kl
    ld.color = (1.0, 0.80, 0.56)
    ld.spot_size = math.radians(95)
    ld.spot_blend = 0.85
    ld.shadow_soft_size = 0.35
    _MADE['lights'].append(ld)
    lo = bpy.data.objects.new("Rk_lamba", ld)
    SC.collection.objects.link(lo)
    lo.location = (-3.2, -5.2, 4.2)
    look_at(lo, (0.0, 1.0, 0.2))
    return [lo,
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
