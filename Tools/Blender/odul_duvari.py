# -*- coding: utf-8 -*-
"""Kurye Tycoon - Odul duvari: Ustalik albumunun kartlari garaj ofisinin odul duvarinda.
Unity: Kurye Tycoon > Blender > Odul duvarini uret. Blender 4.x arka planda (-b) calisir; Text Editor'den de olur.

Sahne: yeni oyun ekranindaki garaj ofisinin (Tools/Blender/kurulum_sahne.py) KARSI duvari; malzemeler oradakilerle ayni
kurulur. Eski boyali siva duvar (ustu kirli beyaz / bej, catlak ve akinti izli; altta 1 m yer yer soyulmus yesil-gri yagli boya
kusak ve ustunde koyu cizgi), koyu asinmis supurgelik, tavana yakin galvaniz elektrik borusu (kelepceli; solda buat, inen boru
ve anahtar), yag lekeli catlak beton zemin. Her sayfa grubu duvara vidalanmis cam citali bir delikli panoda (sunta / duralit):
odul civileri panoya cakili. Her panonun hemen ustunde, duvarda bir floresan armatur (atolye tipi: iki kisa galvaniz kolla
duvara tutturulmus, panoya dogru egik firin boyali sac govde (katlanmis kanal, uc kapaklari) ve acik kanatli yansitici, altinda tek ciplak T8 tup, uclarinda duylar; kablosu duvardan
yukari, yatay galvaniz borudaki buata gider) ve gorunmeyen, golgesiz bir tavan dolgu spotu. Solda ust uste teslimat kolileri ve
duvara dayali firca supurge, sagda boyali celik raf: ustunde kucuk bir kupa ve klasorler, alt katlarda koliler.
Isik (kurulum sahnesiyle ayni hava): oda ayni sabah isiginda. Bu duvar kapinin karsisinda oldugu icin gunes dusmez; kapi
tarafindan (bu bakista sagda; AYAR kapi_taraf) soguk gok dolgusu (0.78, 0.88, 1.0), dunya arka plani ayni soguk ton, kamera
tarafindan cok hafif ilik dolgu (1.0, 0.93, 0.84). Sayfa lambalari serin beyaz floresan (~4000 K; (0.93, 0.97, 1.0)): isik
yayan tup + tupun hemen altinda, panoya dogru egik ince uzun ALAN isigi (tablo lambasi gibi: panonun ustu parlak, asagi dogru
yumusakca soner; tup ayrica arkasindaki duvara hafifce vurur) + isigi alt siraya ve zemine tasiyan golgesiz tavan dolgu spotu.
Yanan panoda notr-serin beyaz ve belirgin aydinlik, sonuk panoda serin ve los gun isigi (tup gri, buzlu cam).
Sayfa lambalari: bir sayfada acik kart yoksa o sayfanin lambasi SONUK. sahne.png butun lambalar sonukken cizilir; her sayfa icin
yalniz o sayfanin lambasi yanarken sahnenin tablodaki "isik" dikdortgeni yeniden cizilir ve sahne.png'den farki isik_<sayfa>.png
olarak yazilir (asagida). Arayuz, sayfada en az bir acik kart varsa o katmani sahnenin ustune koyar.
Sayfa adlari, odul adlari ve sayfa bonusu zemini kara tahta boyali mat koyu plakalar (sayfa adi ve bonus zemini galvaniz
vidali): yazilari Unity yazar (krem yazi, koyu zemin). Plakalarin dikdortgenleri tablodan, eskisiyle ayni.

Yerlesim: Resources/UI/OdulDuvari/yerlesim.txt (Scripts/UI/Arayuz/UiAlbum.cs de ayni tabloyu okur; birim duvar pikseli).
Tablodaki "bolme" satirlari panolarin x araligi (duvarin disina tasanlar cizilmez: orada ciplak duvar ve esyalar), "lamba"
satirlari floresan armaturlerin yeri (x ve genislik: govdenin duvardaki yeri ve boyu; y ve yukseklik: resimde gorundugu yer;
arayuz toz tanelerini bu satirdan panonun onune koyar), "isik" satirlari sayfa lambasinin isik katmaninin sahne.png'deki
dikdortgeni (birimi SAHNE pikseli; duvar pikseli degil); "aplik" satirlari artik kullanilmiyor.
Kamera: perspektif, duvara dik. Odul duzlemi (y = 0, panolarin on yuzu) resimde dogrusal: "duvar" dikdortgeni (2048 x 1024
duvar pikseli) sahne.png'de tablodaki "sahne" kesrine (x0, y0, x1; y1 orandan) birebir oturur. Sivali duvar panolarin
arkasinda (y = DUVAR_Y). Unity sahneyi perdeye "cover" serer, duvar katmanini (oduller, yazilar) ayni donusumle yerlestirir.
Oduller ve izler AYNI kamerayla, sahnenin o dikdortgeni kirpilarak (border render) cizilir: PNG'ler sahnenin ustune piksel
piksel oturur. Duvar, panolar ve oda bu render'larda "golge yakalayici": PNG'de yalniz nesne ve panoya dusen golgesi kalir.

Odul turleri (tablodaki tur):
  belge   - cerceveli sertifika: sade koyu ahsap cerceve, altin ic cita, paspartu, cam (yansima seridi), krem kagit, altin varak
            simge, muhur ve kurdele; tel ile civide
  plaket  - mat ahsap zemin uzerinde pirinc plaket (kabartma simge, kazinmis satirlar, dort vida)
  madalya - civiye asili cizgili kurdele, halka ve altin madalya (kenar seridi, boncuklar, kabartma simge)
Simgeler (tablodaki simge): fatura, zincir, takvim, buyutec, firtina, kask, kase, aksam, grafik, ay, bayrak.

Ciktilar Resources/UI/OdulDuvari/ (.meta dosyalarini Unity uretir):
  sahne.png            - opak garaj duvari (odulsuz; panolar, plakalar, floresanlar, koliler, supurge, raf), BUTUN LAMBALAR SONUK:
                         yalniz serin gun isigi (los ama okunur). Boyu tablodaki "sahne"
  isik_<sayfa>.png     - o sayfanin lambasi yanarken sahnenin "isik" dikdortgeni (yanan tup, armatur, pano, duvardaki ve
                         zemindeki isik). Yalniz isik farki: renk ve alfa, sahne.png'nin ustune konunca yanan goruntuyu verecek kadar
                         (alfa = fark buyudukce artar, lambanin etkilemedigi yerde 0); kenarlari ayrica yumusak saydam. Boylece
                         yan yana iki sayfanin katmanlari ust uste binince birbirinin isigini silmez. sahne.png diskte yoksa ya
                         da boyu tutmuyorsa duz yama (opak, kenarlari yumusak) yazilir.
  odul_<id>.png        - asili odul (civi, tel / kurdele ve golgesiyle), yuvanin dikdortgeni (saydam)
  bos_<id>.png         - bos civi ve panoda odulun soluk izi (saydam)
  levha.png, levha_iz.png - sayfa bonusunun pirinc levhasi / bos zeminin vida delikleri (saydam)
  (eski duvar.png artik kullanilmiyor: sahne.png yazilinca silinir)
Oduller, izler ve levha BUTUN LAMBALAR YANARKEN cizilir (asili odulun sayfasi zaten yanar; sonuk sayfadaki izleri arayuz hafifce
karartir).
Sahne degisince HEPSI yeniden uretilmeli (odul golgeleri ve izler yeni isiga gore; isik katmanlari sahne.png'nin farki).
Ayar: ~/FoxCourier/hud_icons_final/odul_duvari/cfg.json (AYAR anahtarlari; ornek: {"floresan_isik": 1.3, "pozlama": 0.5}).
Ortam degiskenleri: KURYE_TYCOON_KOK (Unity verir), KURYE_ODUL_SADECE (virgulle: sahne, isik, isik_<sayfa>, levha, <kart id>;
"sahne" isik katmanlarini da yeniden cizer, "isik" yalniz katmanlari: diskteki sahne.png guncel olmali),
KURYE_ODUL_ORNEK (odul render ornek sayisi), KURYE_ODUL_POZ (pozlama; cfg'dekini ezer).
Eksenler: x saga, z yukari, odul duzlemi y = 0, nesneler onunde (y < 0), kamera -Y'den bakar.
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
if "sahne" in SADECE:
    SADECE.add("isik")     # isik katmanlari sahne.png'nin farki: sahne degisince onlar da yeniden
AYAR_YOLU = os.path.join(os.path.expanduser("~"), "FoxCourier", "hud_icons_final", "odul_duvari", "cfg.json")

AYAR = dict(
    ornek_sahne=160,      # sahne.png Cycles ornek sayisi (gurultu giderici acik)
    ornek_odul=64,        # her odul / iz / levha kirpintisi
    ornek_isik=96,        # sayfa lambasi isik katmanlari (isik_<sayfa>.png; sahnenin yalniz "isik" dikdortgeni cizilir:
                          # uc katman toplam ~1.7 sahne alani, bu ornekle kabaca bir sahne render'i kadar surer)
    isik_yumusak=160,     # isik katmaninin kenar yumusatmasi (sahne pikseli; sahnenin kenarina dayanan kenarlar yumusatilmaz)
    odul_olcek=1.5,       # odul PNG'lerinin sahneye gore cozunurluk carpani (1.5: sahnedekinden %50 keskin)
    uzaklik=7.0,          # kameranin duvara uzakligi (m); kucukse perspektif artar
    pozlama=0.35,         # Khronos PBR Neutral pozlamasi (kurulum sahnesiyle ayni deger; sahne karanliksa artir)
    gok=0.10,             # dunya arka plani: soguk gok isigi (her yone esit, cok yumusak ortam isigi)
    kapi_isik=0.45,       # kapi tarafindan gelen soguk gun isigi dolgusu (lambalar sonukken odayi bu aydinlatir)
    kapi_taraf=1.0,       # kapi hangi yanda: 1 sag (kurulum sahnesindeki sol duvar kapisi bu bakista sagda kalir), -1 sol
    floresan_isik=1.0,    # sayfa lambasi: floresan tupun parlakligi ve altindaki alan isigi (panoyu yukaridan yikar)
    floresan_dolgu=1.0,   # sayfa lambasinin gorunmeyen, golgesiz tavan dolgu spotu (isik alt siraya ve zemine de ulassin;
                          # lambayla birlikte yanar / soner). Eski spot_isik / lamba_isik anahtarlari artik okunmuyor
    floresan_egim=22.0,   # armaturun panoya dogru egimi (derece; 0: isik duz asagi)
    dolgu_isik=0.6,       # kamera tarafindan hafif ilik oda isigi (kenarlar simsiyah kalmasin)
    kose_isik=1.0,        # kolilerin ve raftaki kupanin uzerindeki hafif spotlar (hep yanar)
    yansima=1.0,          # metal ve camda yansiyan (kameraya gorunmeyen) parlak paneller
    pano_renk='#8A7052',  # delikli panolarin rengi (boyasiz duralit: notr kahve; acik gri boyali icin ornek '#B4B2A4')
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
             bolme=[], aplik=[], lamba={}, isik={}, baslik={}, levha={}, odul=[])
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
                elif k in ("lamba", "isik", "baslik", "levha"):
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
KAT = dict(tavan=-112, boru=-48, pano_ust=46, pano_alt=934, doseme=1226)
ZEMIN = Z(KAT["doseme"])
TAVAN = Z(KAT["tavan"])
DUVAR_Y = 0.012    # sivali duvarin yuzu. Panolarin on yuzu y = 0: oduller, civiler ve izler o duzleme gore (eskisiyle ayni)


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


def boyali_sac_mal(ad, renk, kir='#ABA79A', puruz=0.36):
    """Firin boyali sac (floresan armatur): plastik gibi duz durmasin diye boyada portakal kabugu kabartmasi, tonda hafif
    sararma / toz lekeleri, puruzlulukte dalgalanma ve cok az metal parlamasi (ince boya altindan sac)."""
    m = yeni_malzeme(ad)
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = hx(renk)
    p.inputs["Metallic"].default_value = 0.12
    p.inputs["Roughness"].default_value = puruz
    girdi(p, ("Coat Weight", "Clearcoat"), 0.12)
    girdi(p, ("Coat Roughness", "Clearcoat Roughness"), 0.3)
    try:
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        # ton: genis toz / sararma lekeleri
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 5.0
        girdi(nz, ("Detail",), 4.0)
        rp = nt.nodes.new("ShaderNodeValToRGB")
        rp.color_ramp.elements[0].position = 0.58   # u213b: lekeler ilk render'da beton gibi bulutlu duruyordu; seyrek ve soluk
        rp.color_ramp.elements[0].color = hx(renk)
        rp.color_ramp.elements[1].position = 0.92
        rp.color_ramp.elements[1].color = hx(kir)
        nt.links.new(geo.outputs["Position"], nz.inputs["Vector"])
        nt.links.new(nz.outputs["Fac"], rp.inputs["Fac"])
        nt.links.new(rp.outputs["Color"], p.inputs["Base Color"])
        # puruzluluk: lekelerde daha mat
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = puruz * 0.8
        mr.inputs["To Max"].default_value = puruz * 1.6
        nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], p.inputs["Roughness"])
        # portakal kabugu: ince boya kabartmasi
        nz2 = nt.nodes.new("ShaderNodeTexNoise")
        nz2.inputs["Scale"].default_value = 420.0
        girdi(nz2, ("Detail",), 2.0)
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = 0.06
        bp.inputs["Distance"].default_value = 0.0004
        nt.links.new(geo.outputs["Position"], nz2.inputs["Vector"])
        nt.links.new(nz2.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    except Exception as e:
        yaz("boyali sac dokusu kurulamadi:", e)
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
    """Yalniz isik yayan yuzey (yanan floresan tup)."""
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


# ------------------------------------------------------------------ garaj malzemeleri (kurulum_sahne.py'dekilerle ayni kurulus)
def _d(nt, tip, gir=None, **oz):
    n = nt.nodes.new(tip)
    for k, v in oz.items():
        try:
            setattr(n, k, v)
        except Exception:
            pass
    for k, v in (gir or {}).items():
        try:
            n.inputs[k].default_value = v
        except Exception:
            pass
    return n


def _bag(nt, cikis, giris):
    try:
        nt.links.new(cikis, giris)
        return True
    except Exception:
        return False


def _koord(nt, olcek=(1.0, 1.0, 1.0), rastgele=False):
    """Object koordinati (nesneler dunya merkezli kuruldugu icin dunya konumu); rastgele: nesne basina kayma. Cikis: vektor."""
    tc = _d(nt, "ShaderNodeTexCoord")
    v = tc.outputs["Object"]
    if rastgele:
        oi = _d(nt, "ShaderNodeObjectInfo")
        ka = _d(nt, "ShaderNodeVectorMath", operation='MULTIPLY')
        _bag(nt, oi.outputs["Random"], ka.inputs[0])
        ka.inputs[1].default_value = (17.31, 5.93, 11.17)
        top = _d(nt, "ShaderNodeVectorMath", operation='ADD')
        _bag(nt, v, top.inputs[0])
        _bag(nt, ka.outputs[0], top.inputs[1])
        v = top.outputs[0]
    m2 = _d(nt, "ShaderNodeMapping", {"Scale": olcek})
    _bag(nt, v, m2.inputs["Vector"])
    return m2.outputs["Vector"]


def _gurultu(nt, v, olcek, detay=2.0, puruz=0.5, bozulma=0.0):
    n = _d(nt, "ShaderNodeTexNoise", {"Scale": olcek, "Detail": detay, "Roughness": puruz, "Distortion": bozulma})
    _bag(nt, v, n.inputs["Vector"])
    return n.outputs["Fac"]


def _aralik(nt, deger, a0, a1, b0, b1):
    r = _d(nt, "ShaderNodeMapRange", {"From Min": a0, "From Max": a1, "To Min": b0, "To Max": b1})
    _bag(nt, deger, r.inputs["Value"])
    return r.outputs["Result"]


def _islem(nt, op, a, b=None):
    n = _d(nt, "ShaderNodeMath", operation=op)
    if isinstance(a, (int, float)):
        n.inputs[0].default_value = a
    else:
        _bag(nt, a, n.inputs[0])
    if isinstance(b, (int, float)):
        n.inputs[1].default_value = b
    elif b is not None:
        _bag(nt, b, n.inputs[1])
    return n.outputs[0]


def _karistir(nt, fac, a, b, tur='MIX'):
    """Renk karisimi; a, b soket ya da (r, g, b). Cikis renk soketi."""
    try:
        n = nt.nodes.new("ShaderNodeMixRGB")
        n.blend_type = tur
        ia, ib, out = n.inputs["Color1"], n.inputs["Color2"], n.outputs["Color"]
        ifac = n.inputs["Fac"]
    except Exception:
        n = nt.nodes.new("ShaderNodeMix")
        n.data_type = 'RGBA'
        n.blend_type = tur
        ia, ib, out, ifac = n.inputs[6], n.inputs[7], n.outputs[2], n.inputs[0]
    for giris, deger in ((ia, a), (ib, b)):
        if isinstance(deger, tuple):
            giris.default_value = (deger[0], deger[1], deger[2], 1.0)
        else:
            _bag(nt, deger, giris)
    if isinstance(fac, (int, float)):
        ifac.default_value = fac
    else:
        _bag(nt, fac, ifac)
    return out


def _kabartma(nt, b, yukseklik, guc, mesafe=0.002):
    bp = _d(nt, "ShaderNodeBump", {"Strength": guc, "Distance": mesafe})
    _bag(nt, yukseklik, bp.inputs["Height"])
    if "Normal" in b.inputs:
        _bag(nt, bp.outputs["Normal"], b.inputs["Normal"])
    return bp


def _ton(col, k):
    return tuple(min(1.0, c * k) for c in col[:3])


def _kenar_cizgi(nt, v, olcek, kalinlik):
    """Voronoi hucre kenarlarina uzaklik -> ince cizgi maskesi (catlak). 1 = cizgi."""
    vr = _d(nt, "ShaderNodeTexVoronoi", {"Scale": olcek, "Randomness": 1.0}, feature='DISTANCE_TO_EDGE')
    _bag(nt, v, vr.inputs["Vector"])
    return _aralik(nt, vr.outputs["Distance"], 0.0, kalinlik, 1.0, 0.0)


def _ao_kir(nt, renk_s, col, guc=0.55, mesafe=0.22):
    """Kose ve dip kirlenmesi (Cycles AO dugumu): duvar-zemin birlesimi, esyalarin arkasi koyulasir."""
    try:
        ao = _d(nt, "ShaderNodeAmbientOcclusion", {"Distance": mesafe}, samples=4)
        maske = _aralik(nt, ao.outputs["AO"], 0.35, 0.95, guc, 0.0)
        return _karistir(nt, maske, renk_s, _ton(col, 0.32))
    except Exception as e:
        yaz("AO dugumu yok:", e)
        return renk_s


def dokulu(ad, renk, puruz, kur, yansima=0.5):
    """Dugumlu malzeme: temel degerler + kur(nt, b, col); kurulamazsa duz renk kalir."""
    m = yeni_malzeme(ad)
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    col = hx(renk)[:3]
    b.inputs["Base Color"].default_value = (col[0], col[1], col[2], 1.0)
    b.inputs["Roughness"].default_value = puruz
    girdi(b, ("Specular IOR Level", "Specular"), yansima)
    try:
        kur(nt, b, col)
    except Exception as e:
        yaz("malzeme dokusu kurulamadi (duz renk):", ad, e)
    m.diffuse_color = (col[0], col[1], col[2], 1.0)
    return m


def garaj_siva(ad, renk='#C9BEAA', leke=1.0, soyulma=0.0, alt_renk='#B4AD9E'):
    """Eski boyali siva duvar (kurulum sahnesindeki 'siva'): ton lekeleri, mala izi kabartmasi, kilcal catlaklar, yukaridan akan
    kir izleri, dipte ve koselerde kir (AO). soyulma > 0: yagli boya yer yer kalkmis, altindan eski siva gorunur."""
    def kur(nt, b, col):
        v = _koord(nt)
        buyuk = _aralik(nt, _gurultu(nt, v, 0.7, 6.0, 0.62, 0.7), 0.3, 0.7, 0.0, 1.0)
        renk_s = _karistir(nt, buyuk, _ton(col, 1.0 - 0.24 * leke), _ton(col, 1.05))
        kir = _aralik(nt, _gurultu(nt, v, 3.5, 5.0, 0.68), 0.56, 0.78, 0.0, 0.5 * leke)
        renk_s = _karistir(nt, kir, renk_s, _ton(col, 0.58))
        ak = _gurultu(nt, _koord(nt, (9.0, 9.0, 0.35)), 1.0, 4.0, 0.6)          # akinti izleri: dikeyde uzamis gurultu
        akm = _islem(nt, 'MULTIPLY', _aralik(nt, ak, 0.56, 0.74, 0.0, 1.0),
                     _aralik(nt, _gurultu(nt, v, 0.5, 2.0, 0.5), 0.42, 0.62, 0.0, 0.45 * leke))
        renk_s = _karistir(nt, akm, renk_s, _ton(col, 0.60))
        catlak = _islem(nt, 'MULTIPLY', _kenar_cizgi(nt, v, 2.4, 0.004), _aralik(nt, _gurultu(nt, v, 0.8, 2.0, 0.5), 0.50, 0.62, 0.0, 1.0))
        renk_s = _karistir(nt, _islem(nt, 'MULTIPLY', catlak, 0.7 * leke), renk_s, _ton(col, 0.35))
        mala = _gurultu(nt, v, 14.0, 4.0, 0.6, 2.2)
        yuk = _islem(nt, 'ADD', _islem(nt, 'MULTIPLY', _gurultu(nt, v, 70.0, 3.0, 0.6), 0.35), _islem(nt, 'MULTIPLY', mala, 0.9))
        yuk = _islem(nt, 'SUBTRACT', yuk, _islem(nt, 'MULTIPLY', catlak, 1.2))
        if soyulma > 0:
            sm = _aralik(nt, _gurultu(nt, v, 2.6, 6.0, 0.70, 0.3), 0.70 - 0.12 * soyulma, 0.705 - 0.12 * soyulma, 0.0, 1.0)
            alt = hx(alt_renk)[:3]
            alt_s = _karistir(nt, _aralik(nt, _gurultu(nt, v, 20.0, 3.0, 0.6), 0.3, 0.7, 0.0, 1.0), _ton(alt, 0.82), _ton(alt, 1.05))
            renk_s = _karistir(nt, sm, renk_s, alt_s)
            yuk = _islem(nt, 'SUBTRACT', yuk, _islem(nt, 'MULTIPLY', sm, 1.6))
            _bag(nt, _aralik(nt, sm, 0.0, 1.0, 0.62, 0.92), b.inputs["Roughness"])
        renk_s = _ao_kir(nt, renk_s, col, 0.55 * leke, 0.25)
        _bag(nt, renk_s, b.inputs["Base Color"])
        _kabartma(nt, b, yuk, 0.30, 0.004)
    return dokulu(ad, renk, 0.88, kur, 0.25)


def beton_mal():
    """Garaj zemini (kurulum sahnesindeki 'beton'): perdahli eski beton. Buyuk nem / yag lekeleri, kilcal catlaklar, gozenekler,
    yer yer parlamis yuzey, duvar dibinde kir."""
    def kur(nt, b, col):
        v = _koord(nt)
        leke = _aralik(nt, _gurultu(nt, v, 0.9, 7.0, 0.65, 0.5), 0.30, 0.70, 0.0, 1.0)
        orta = _aralik(nt, _gurultu(nt, v, 4.5, 5.0, 0.6), 0.35, 0.65, 0.0, 1.0)
        ince = _gurultu(nt, v, 38.0, 3.0, 0.6)
        renk = _karistir(nt, leke, _ton(col, 0.66), _ton(col, 1.10))
        renk = _karistir(nt, _islem(nt, 'MULTIPLY', orta, 0.35), renk, _ton(col, 0.80))
        renk = _karistir(nt, _aralik(nt, ince, 0.38, 0.75, 0.0, 0.35), renk, _ton(col, 0.60))
        yag = _aralik(nt, _gurultu(nt, v, 0.55, 4.0, 0.55, 0.8), 0.60, 0.68, 0.0, 0.7)
        renk = _karistir(nt, yag, renk, _ton(col, 0.30))
        catlak = _islem(nt, 'MULTIPLY', _kenar_cizgi(nt, _koord(nt), 1.15, 0.006), _aralik(nt, _gurultu(nt, v, 0.6, 2.0, 0.5), 0.45, 0.6, 0.0, 1.0))
        renk = _karistir(nt, _islem(nt, 'MULTIPLY', catlak, 0.8), renk, _ton(col, 0.25))
        cukur = _aralik(nt, _gurultu(nt, v, 120.0, 1.0, 0.5), 0.72, 0.80, 0.0, 1.0)
        renk = _karistir(nt, _islem(nt, 'MULTIPLY', cukur, 0.5), renk, _ton(col, 0.4))
        renk = _ao_kir(nt, renk, col, 0.6, 0.30)
        _bag(nt, renk, b.inputs["Base Color"])
        pz = _aralik(nt, leke, 0.0, 1.0, 0.36, 0.80)
        pz = _islem(nt, 'SUBTRACT', pz, _islem(nt, 'MULTIPLY', yag, 0.30))
        pz = _islem(nt, 'ADD', pz, _islem(nt, 'MULTIPLY', orta, 0.10))
        _bag(nt, pz, b.inputs["Roughness"])
        yuk = _islem(nt, 'ADD', _islem(nt, 'MULTIPLY', ince, 0.6), _islem(nt, 'MULTIPLY', _gurultu(nt, v, 260.0, 1.0, 0.5), 0.4))
        yuk = _islem(nt, 'SUBTRACT', yuk, _islem(nt, 'ADD', _islem(nt, 'MULTIPLY', catlak, 1.5), _islem(nt, 'MULTIPLY', cukur, 0.8)))
        _kabartma(nt, b, yuk, 0.30, 0.003)
    return dokulu("beton", '#8C8780', 0.65, kur, 0.4)


def karton_mal(ad, renk='#B48A58'):
    """Oluklu mukavva koli (kurulum sahnesindeki 'karton'): kraft tonu, lekeler, asinmis acik kenarlar, nem izi, ince oluklar."""
    def kur(nt, b, col):
        v = _koord(nt, rastgele=True)
        g = _aralik(nt, _gurultu(nt, v, 6.0, 5.0, 0.65), 0.3, 0.7, 0.0, 1.0)
        renk_s = _karistir(nt, g, _ton(col, 0.80), _ton(col, 1.08))
        lif = _gurultu(nt, _koord(nt, (3.0, 3.0, 120.0), True), 1.0, 2.0, 0.6)
        renk_s = _karistir(nt, _aralik(nt, lif, 0.4, 0.7, 0.0, 0.18), renk_s, _ton(col, 0.7))
        geo = _d(nt, "ShaderNodeNewGeometry")
        kenar = _islem(nt, 'MULTIPLY', _aralik(nt, geo.outputs["Pointiness"], 0.52, 0.62, 0.0, 0.8),
                       _aralik(nt, _gurultu(nt, v, 30.0, 3.0, 0.6), 0.3, 0.6, 0.3, 1.0))
        renk_s = _karistir(nt, kenar, renk_s, _ton(col, 1.45))
        nem = _aralik(nt, _gurultu(nt, v, 2.2, 3.0, 0.6), 0.66, 0.72, 0.0, 0.4)
        renk_s = _karistir(nt, nem, renk_s, _ton(col, 0.6))
        _bag(nt, renk_s, b.inputs["Base Color"])
        w = _d(nt, "ShaderNodeTexWave", {"Scale": 160.0, "Distortion": 0.4}, wave_type='BANDS', bands_direction='Z')
        _bag(nt, _koord(nt), w.inputs["Vector"])
        _kabartma(nt, b, _islem(nt, 'ADD', _islem(nt, 'MULTIPLY', w.outputs["Fac"], 0.5),
                                _islem(nt, 'MULTIPLY', _gurultu(nt, v, 14.0, 3.0, 0.6), 2.0)), 0.10, 0.0012)
    return dokulu(ad, renk, 0.86, kur, 0.25)


PANO_ARALIK = 0.032      # delikli panonun delik araligi (m; 16 duvar pikseli)


def delikli_pano_mal(renk):
    """Delikli pano (duralit / sunta): mat, hafif lekeli yuzey; PANO_ARALIK'ta bir kucuk koyu delik (dunya x, z izgarasi), delik
    cevresinde hafif cukur. Delikler geometri degil malzeme: odul render'larinda pano golge yakalayici, delikler sahne.png'de."""
    def kur(nt, b, col):
        v = _koord(nt)
        ton = _aralik(nt, _gurultu(nt, v, 1.6, 5.0, 0.6), 0.3, 0.7, 0.0, 1.0)
        renk_s = _karistir(nt, ton, _ton(col, 0.84), _ton(col, 1.08))
        renk_s = _karistir(nt, _aralik(nt, _gurultu(nt, v, 60.0, 3.0, 0.6), 0.35, 0.75, 0.0, 0.25), renk_s, _ton(col, 0.72))
        el = _aralik(nt, _gurultu(nt, v, 5.0, 4.0, 0.65), 0.60, 0.80, 0.0, 0.35)      # el ve toz lekeleri
        renk_s = _karistir(nt, el, renk_s, _ton(col, 0.62))
        izg = _d(nt, "ShaderNodeVectorMath", operation='FRACTION')
        _bag(nt, _koord(nt, (1.0 / PANO_ARALIK, 0.0, 1.0 / PANO_ARALIK)), izg.inputs[0])
        orta = _d(nt, "ShaderNodeVectorMath", operation='SUBTRACT')
        _bag(nt, izg.outputs[0], orta.inputs[0])
        orta.inputs[1].default_value = (0.5, 0.0, 0.5)
        uz = _d(nt, "ShaderNodeVectorMath", operation='LENGTH')
        _bag(nt, orta.outputs[0], uz.inputs[0])
        delik = _aralik(nt, uz.outputs["Value"], 0.105, 0.150, 1.0, 0.0)             # delik yaricapi ~4 mm
        renk_s = _karistir(nt, delik, renk_s, (0.012, 0.009, 0.007))
        renk_s = _ao_kir(nt, renk_s, col, 0.35, 0.12)
        _bag(nt, renk_s, b.inputs["Base Color"])
        _bag(nt, _aralik(nt, ton, 0.0, 1.0, 0.62, 0.80), b.inputs["Roughness"])
        yuk = _islem(nt, 'SUBTRACT', _islem(nt, 'MULTIPLY', _gurultu(nt, v, 140.0, 2.0, 0.6), 0.25),
                     _aralik(nt, uz.outputs["Value"], 0.105, 0.20, 1.0, 0.0))
        _kabartma(nt, b, yuk, 0.35, 0.0015)
    return dokulu("delikli_pano", renk, 0.72, kur, 0.25)


# ------------------------------------------------------------------ sahne ve geometri yardimcilari
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene
random.seed(1907)
GRUP = {}            # grup adi -> nesneler (render'da gizle / goster)
DUVAR_NESNE = []     # duvar ve oda (odul render'larinda golge yakalayici)
LAMBA_NESNE = []     # floresan armaturler (odul render'larinda kameraya gorunmez; isiklari ve golgeleri ayni)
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


def torna(profil, x, y, z, mat, parca=48, ad="torna", kapak=True):
    """Z ekseni etrafinda dondurulmus profil: [(yaricap, yukseklik), ...] alttan uste. kapak: uclar kapatilir (abajurda acik)."""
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
    for hal in ((halkalar[0], halkalar[-1]) if kapak else ()):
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
    """Golge dusurmesin (soluk izler)."""
    try:
        o.visible_shadow = False
    except Exception:
        pass
    return o


# ------------------------------------------------------------------ malzemeler
# Garaj (kurulum_sahne.py'deki oda ile ayni renkler): siva, yagli boya kusak, cizgi, supurgelik, tavan, beton, galvaniz
M_SIVA = garaj_siva("siva", '#C9BEAA')
M_YAGLI = garaj_siva("yagli_boya", '#55655F', 0.9, 1.0)
M_YAGLI_CIZGI = garaj_siva("yagli_cizgi", '#34403C', 0.7, 0.6)
M_TAVAN = garaj_siva("tavan", '#D6D0C4', 0.5)
M_SUPURGELIK = ahsap("supurgelik", '#1E1D1B', '#3A3835', 'x', 0.6, 0.05, 10.0)
M_BETON = beton_mal()
M_DERZ = malzeme("derz", '#2E2B28', 0.95)
M_GALVANIZ = metal_mal("galvaniz", '#9A9DA1', 0.45)
M_VIDA = metal_mal("vida", '#6E7176', 0.4)
M_PLASTIK = malzeme("plastik_krem", '#E4E0D6', 0.45)                # buat, anahtar, tavan gobegi
M_PLASTIK_A = malzeme("plastik_acik", '#F4F1EA', 0.35)
M_PLASTIK_S = malzeme("plastik_siyah", '#161618', 0.5)              # kablo, kupa kaidesi
M_BAKALIT = malzeme("bakalit", '#2B2420', 0.32, 0.0, 0.2)           # floresan duyunun yuvasi (eski tip, kahverengi-siyah)
# Panolar: delikli duralit, cam (cam agaci) cita
M_PANO = delikli_pano_mal(str(AYAR["pano_renk"]))
M_CITA_D = ahsap("cam_dik", '#A57F4C', '#D2B27C', 'z', 0.62, 0.0, 30.0)
M_CITA_Y = ahsap("cam_yatay", '#A57F4C', '#D2B27C', 'x', 0.62, 0.0, 30.0)
# Yazi plakalari: kara tahta boyali, mat. (u192b: cilali yuzey lambayi genis bir parlama olarak yansitip plakayi aciyordu, krem
# yazi okunmuyordu; bu yuzden verniksiz ve yansimasi dusuk.)
M_TAHTA = siva("kara_tahta", '#121614', '#1B201E', 0.9)
_p = M_TAHTA.node_tree.nodes.get("Principled BSDF")
if _p:
    girdi(_p, ("Specular IOR Level", "Specular"), 0.12)
# Floresan armatur: firin boyali beyaz-gri sac govde, daha beyaz yansitici, serin beyaz isik yayan tup (sonukken buzlu cam)
# (u213: duz renkli plastik gibi duruyordu: artik boyali sac dokusu, katlanmis profil, sac kapaklar ve metal duylar)
M_FL_SAC = boyali_sac_mal("floresan_sac", '#D3D5CF', '#BDBAAE', 0.34)
M_FL_YANSITICI = boyali_sac_mal("floresan_yansitici", '#ECEDE8', '#D6D3C7', 0.26)
M_TUP = isik_mal("floresan_tup", '#F4FAFF', 9.0 * AYAR["floresan_isik"])
M_TUP_SONUK = malzeme("floresan_tup_sonuk", '#DADDDB', 0.28, 0.0, 0.45)
# Esyalar: koliler, bant, etiket, supurge, raf, klasorler
M_KARTON = [karton_mal("karton_%d" % i, c) for i, c in enumerate(('#B48A58', '#A87E50', '#BC9462'))]
M_BANT = malzeme("bant", '#C9B58C', 0.28, 0.0, 0.4)
M_ETIKET = malzeme("etiket", '#F6F3EC', 0.8)
M_BARKOD = malzeme("barkod", '#1A1B20', 0.6)
M_KIRMIZI = malzeme("kirilir", '#B3261E', 0.7)
M_SAP = ahsap("supurge_sap", '#8A6436', '#B98F58', 'z', 0.6, 0.0, 40.0)
M_KIL = malzeme("supurge_kil", '#3A3A36', 0.9)
M_SUPURGE = malzeme("supurge_govde", '#A6352A', 0.5)
M_RAF = malzeme("raf_boya", '#6F777E', 0.5, 0.0, 0.1)               # boyali celik raf
M_KLASOR = [malzeme("klasor_%d" % i, c, 0.6) for i, c in enumerate(('#2B3A55', '#1F2224', '#6B2A26'))]
# Oduller (garajda da ayni; cerceve ve plaket zemini eskisinden mat: cilali ceviz luks duruyordu)
M_CAM = cam_mal()
M_PLAKET = ahsap("plaket", '#2B160B', '#5A341B', 'z', 0.45, 0.22, 80.0)
M_CERCEVE = ahsap("cerceve", '#120905', '#2A160B', 'z', 0.42, 0.28, 110.0)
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
KURDELE = {   # madalya kurdelesi: (kenar, orta)
    'grafik': ('#1F6B43', '#F0C766'), 'ay': ('#1B2550', '#C9A043'), 'bayrak': ('#A3262B', '#F3EAD3'),
}

# ------------------------------------------------------------------ duvar: garaj ofisinin karsi duvari
grup("duvar")
SX_A, SX_B = SOL - 0.6, SOL + WM + 0.6          # odanin genisligi (cercevenin biraz disina tasar)
kutu(SX_A, ZEMIN - 0.05, SX_B, TAVAN + 0.05, DUVAR_Y, 0.03, M_SIVA, ad="duvar_siva")
blok(SX_A, -4.5, TAVAN, SX_B, DUVAR_Y + 0.02, TAVAN + 0.1, M_TAVAN, ad="tavan")
# Yagli boya kusak (zeminden 1 m, yer yer soyulmus) ve ustundeki koyu cizgi: kurulum sahnesindeki olculer
kutu(SX_A, ZEMIN, SX_B, ZEMIN + 1.0, DUVAR_Y - 0.004, 0.004, M_YAGLI, ad="yagli_boya")
kutu(SX_A, ZEMIN + 1.0, SX_B, ZEMIN + 1.035, DUVAR_Y - 0.006, 0.006, M_YAGLI_CIZGI, ad="yagli_cizgi")
# Supurgelik: uc parca, aralari derzli, ustu pahli
_ek = (SX_A, CAMX - 1.05, CAMX + 1.62, SX_B)
for a, b in zip(_ek, _ek[1:]):
    kutu(a + 0.0015, ZEMIN, b - 0.0015, ZEMIN + 0.092, DUVAR_Y - 0.018, 0.018, M_SUPURGELIK, 0.005, ad="supurgelik")
# Elektrik borusu (tavana yakin, yatay), vidali kelepceler
BORU_Z = Z(KAT["boru"])
BORU_Y = DUVAR_Y - 0.03
cubuk((SX_A, BORU_Y, BORU_Z), (SX_B, BORU_Y, BORU_Z), 0.011, M_GALVANIZ, ad="boru", parca=16)


def kelepce(x, z, dikey=False):
    """Boruyu duvara tutan sac kelepce (U) ve vidasi; dikey: asagi inen boruda."""
    D = DUVAR_Y
    yay = ((-0.026, D - 0.002), (-0.020, D - 0.036), (0.0, D - 0.043), (0.020, D - 0.036), (0.026, D - 0.002))
    for (u0, y0), (u1, y1) in zip(yay, yay[1:]):
        if dikey:
            cubuk((x + u0, y0, z), (x + u1, y1, z), 0.004, M_GALVANIZ, ad="kelepce", parca=6)
        else:
            cubuk((x, y0, z + u0), (x, y1, z + u1), 0.004, M_GALVANIZ, ad="kelepce", parca=6)
    if dikey:
        silindir(x + 0.034, z, 0.004, D - 0.003, 0.003, M_VIDA, ad="kelepce_vida", parca=10)
    else:
        silindir(x, z + 0.034, 0.004, D - 0.003, 0.003, M_VIDA, ad="kelepce_vida", parca=10)


_kx = SX_A + 0.35
while _kx < SX_B:
    kelepce(_kx, BORU_Z)
    _kx += 0.82
# Buat, asagi inen boru ve anahtar (solda, kolilerin ustunde)
ANAHTAR_X = SOL + 0.27
kutu(ANAHTAR_X - 0.05, BORU_Z - 0.05, ANAHTAR_X + 0.05, BORU_Z + 0.05, DUVAR_Y - 0.05, 0.05, M_PLASTIK, 0.006, ad="buat")
cubuk((ANAHTAR_X, BORU_Y, BORU_Z - 0.05), (ANAHTAR_X, BORU_Y, ZEMIN + 1.33), 0.009, M_GALVANIZ, ad="boru_inen", parca=14)
for _kz in (BORU_Z - 0.45, ZEMIN + 1.55):
    kelepce(ANAHTAR_X, _kz, True)
kutu(ANAHTAR_X - 0.05, ZEMIN + 1.22, ANAHTAR_X + 0.05, ZEMIN + 1.33, DUVAR_Y - 0.035, 0.035, M_PLASTIK, 0.006, ad="anahtar")
kutu(ANAHTAR_X - 0.015, ZEMIN + 1.25, ANAHTAR_X + 0.015, ZEMIN + 1.30, DUVAR_Y - 0.042, 0.012, M_PLASTIK_A, 0.003, ad="anahtar_tus")

# Delikli panolar: her sayfa grubunun arkasinda, cam citali, duvara vidali. On yuzleri y = 0 (odul duzlemi).
# Duvar dikdortgeninin disina tasan bolmeler cizilmez: sahnenin kenarlarinda ciplak duvar, koliler ve raf.
BOLMELER = sorted(T["bolme"])
CITA = 0.028
for (bx, bg) in BOLMELER:
    if bx < 0 or bx + bg > DW:
        continue
    x0, x1 = X(bx), X(bx + bg)
    z1, z0 = Z(KAT["pano_ust"]), Z(KAT["pano_alt"])
    kutu(x0 + 0.004, z0 + 0.004, x1 - 0.004, z1 - 0.004, 0.0, DUVAR_Y, M_PANO, ad="pano")
    d = 0.012 + DUVAR_Y
    kutu(x0, z0, x0 + CITA, z1, -0.012, d, M_CITA_D, 0.003, ad="pano_cita")
    kutu(x1 - CITA, z0, x1, z1, -0.012, d, M_CITA_D, 0.003, ad="pano_cita")
    kutu(x0 + CITA + 0.0006, z1 - CITA, x1 - CITA - 0.0006, z1, -0.012, d, M_CITA_Y, 0.003, ad="pano_cita")
    kutu(x0 + CITA + 0.0006, z0, x1 - CITA - 0.0006, z0 + CITA, -0.012, d, M_CITA_Y, 0.003, ad="pano_cita")
    for vx in (x0 + CITA / 2, x1 - CITA / 2):                      # citalari duvara tutan vidalar
        for t in (0.04, 0.5, 0.96):
            silindir(vx, z0 + (z1 - z0) * t, 0.0045, -0.0132, 0.0014, M_VIDA, 0.0004, ad="pano_vida", parca=12)
    for t in (0.33, 0.67):
        for vz in (z0 + CITA / 2, z1 - CITA / 2):
            silindir(x0 + (x1 - x0) * t, vz, 0.0045, -0.0132, 0.0014, M_VIDA, 0.0004, ad="pano_vida", parca=12)

# Zemin: eski beton (kameraya dogru), derzli
grup("oda")
blok(SX_A - 1.0, -5.0, ZEMIN - 0.06, SX_B + 1.0, DUVAR_Y, ZEMIN, M_BETON, ad="zemin")
blok(SX_A - 1.0, -1.107, ZEMIN - 0.002, SX_B + 1.0, -1.093, ZEMIN + 0.0005, M_DERZ, ad="derz")
for _dx in (CAMX - 0.85, CAMX + 1.9):
    blok(_dx - 0.007, -5.0, ZEMIN - 0.002, _dx + 0.007, DUVAR_Y - 0.02, ZEMIN + 0.0005, M_DERZ, ad="derz")


# ------------------------------------------------------------------ yazi plakalari (yazilari Unity yazar)
def plaka(px0, py0, pg, ph, y_on, d, vida=False, ad="plaka"):
    """Kara tahta boyali mat koyu plaka; on yuzu odul duzleminde tablodaki dikdortgene oturur (perspektif duzeltmeli).
    vida: iki ucunda galvaniz vida basi (panoya vidali)."""
    x0, z1 = duz(X(px0), Z(py0), y_on)
    x1, z0 = duz(X(px0 + pg), Z(py0 + ph), y_on)
    prizma(yuvarlak_dikdortgen(x0, z0, x1, z1, 3 * S), y_on, d, M_TAHTA, 0.0015, ad=ad, parca=2)
    if vida:
        for vx in (x0 + 12 * S, x1 - 12 * S):
            silindir(vx, (z0 + z1) / 2, 3.4 * S, y_on - 0.0016, 0.002, M_VIDA, 0.0007, ad="vida")


grup("duvar")
for s, (bx, by, bg, bh) in sorted(T["baslik"].items()):
    plaka(bx, by, bg, bh, -0.016, 0.014, vida=True, ad="baslik_plaka")
ED, EY, EG, EH = T["etiket"]
for od in T["odul"]:
    plaka(od["x"] + ED, od["y"] + od["h"] + EY, od["g"] + EG, EH, -0.016, 0.012, ad="ad_plaka")
for s, (lx, ly, lg, lh) in sorted(T["levha"].items()):
    plaka(lx, ly, lg, lh, -0.014, 0.012, ad="levha_zemin")

# ------------------------------------------------------------------ floresan armaturler (her panonun ustunde, duvarda)
# Atolye tipi tek tuplu armatur: beyaz sac govde + genis yansitici, altinda ciplak T8 tup (yaricap 13 mm) ve uclarinda duylar.
# Iki kisa galvaniz kolla duvara tutturulmus, panoya dogru FL_EGIM kadar egik (isik asagi ve duvara: tablo lambasi gibi). Tup
# duvardan FL_Y kadar onde: pano yukaridan, cok siyirmadan aydinlanir. Kablo govdenin arkasindan duvara, oradan yatay galvaniz
# borudaki buata cikar. Tablodaki "lamba" satiri: x ve genislik govdenin duvardaki yeri ve boyu (pano ortali; one ciktigi icin
# yandaki panolarda resimde birkac piksel disa kayar), y ve yukseklik armaturun RESIMDE gorundugu yer (dusey perspektif
# duzeltmeli): sayfa adi plakasinin ve panonun ust citasinin ustunde, yatay borunun altinda kalmali.
# Kamera armature asagidan baktigi icin tup govdenin altinda gorunur: sonukken gri-beyaz buzlu cam, yanarken parlak beyaz.
# Her sayfanin lambasi ayri yanar / soner (lamba_yak): LAMBALAR sayfa -> (merkez, tupun yari boyu), LAMBA_TUP sayfa -> tup.
# Yerel eksenler: u = x (boy), a = govdenin eni (duvara ve yukari), n = isik yonu (asagi ve duvara).
grup("lamba")
FL_Y = -0.24
FL_EGIM = math.radians(float(AYAR["floresan_egim"]))
_FA = (0.0, math.cos(FL_EGIM), math.sin(FL_EGIM))
_FN = (0.0, math.sin(FL_EGIM), -math.cos(FL_EGIM))
FL_TUP_N = 0.022       # tupun ekseni yansiticinin yuzunden bu kadar asagida
FL_TUP_R = 0.013


def fl_nokta(m, u, a, n):
    """Armaturun yerel (u, a, n) noktasi -> dunya."""
    return (m[0] + u, m[1] + a * _FA[1] + n * _FN[1], m[2] + a * _FA[2] + n * _FN[2])


def fl_blok(m, u0, u1, a0, a1, n0, n1, mat, pah=0.0, ad="fl_blok"):
    """Armaturun yerel eksenlerinde kutu (egik)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector(fl_nokta(m, (u0 + u1) / 2.0 + v.co.x * (u1 - u0), (a0 + a1) / 2.0 + v.co.y * (a1 - a0),
                               (n0 + n1) / 2.0 + v.co.z * (n1 - n0)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return pahla(nesne(ad, bm, mat), pah, 2)


def fl_plaka(m, u0, u1, an0, an1, kal, mat, ad="fl_plaka"):
    """Armaturun yerel eksenlerinde egik sac: u boyunca u0..u1, kesiti (a, n) an0'dan an1'e giden kal kalinliginda serit."""
    a0, n0 = an0
    a1, n1 = an1
    da, dn = a1 - a0, n1 - n0
    ln = math.hypot(da, dn) or 1.0
    na, nn = -dn / ln * kal / 2.0, da / ln * kal / 2.0      # kesitte dik yon (kalinlik)
    bm = bmesh.new()
    vs = []
    for u in (u0, u1):
        for (a, n) in ((a0 + na, n0 + nn), (a1 + na, n1 + nn), (a1 - na, n1 - nn), (a0 - na, n0 - nn)):
            vs.append(bm.verts.new(Vector(fl_nokta(m, u, a, n))))
    for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
        bm.faces.new([vs[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return nesne(ad, bm, mat)


LAMBALAR = {}
LAMBA_TUP = {}
for s, (lx, ly, lg, lh) in sorted(T["lamba"].items()):
    wx = X(lx + lg / 2.0)
    wz = duz(wx, Z(ly + lh / 2.0), FL_Y)[1]
    m = (wx, FL_Y, wz)
    yb = max(0.25, lg * S / 2.0)          # govdenin yari boyu
    yt = yb - 0.035                       # tupun yari boyu (duylarin arasi)
    # govde (balast kutusu): katlanmis sac kanal (sirt + iki yan, kenarlari pahli) ve icinde balast
    sk = 0.0012                           # sac kalinligi
    fl_blok(m, -yb, yb, -0.030, 0.030, -0.044, -0.044 + sk, M_FL_SAC, 0.0015, ad="fl_govde")
    for ya in (-1.0, 1.0):
        a0, a1 = sorted((ya * 0.030, ya * (0.030 - sk)))
        fl_blok(m, -yb, yb, a0, a1, -0.044, -0.004, M_FL_SAC, 0.0008, ad="fl_govde_yan")
    fl_blok(m, -yb * 0.45, yb * 0.45, -0.018, 0.018, -0.042, -0.016, M_VIDA, 0.002, ad="fl_balast")
    # yansitici: ortada duz sac, iki yanda asagi ve disa acilan kanatlar (isigi yayar); uclari kivrik
    fl_blok(m, -yb + 0.004, yb - 0.004, -0.031, 0.031, -0.005, -0.004 + sk, M_FL_YANSITICI, 0.0008, ad="fl_yansitici")
    for ya in (-1.0, 1.0):
        fl_plaka(m, -yb + 0.004, yb - 0.004, (ya * 0.031, -0.004), (ya * 0.060, 0.016), sk, M_FL_YANSITICI, ad="fl_kanat")
        fl_plaka(m, -yb + 0.004, yb - 0.004, (ya * 0.060, 0.016), (ya * 0.064, 0.0145), sk, M_FL_YANSITICI, ad="fl_kanat_kivrik")
    # uc kapaklari: govdeyi ve kanatlari kapatan sac kapak, iki vidali
    for yu in (-1.0, 1.0):
        u0, u1 = sorted((yu * yb, yu * (yb + 0.002)))
        fl_blok(m, u0, u1, -0.062, 0.062, -0.045, 0.012, M_FL_SAC, 0.0012, ad="fl_kapak")
        for va in (-0.018, 0.018):
            vp = fl_nokta(m, yu * (yb + 0.0022), va, -0.026)
            kure(vp[0], vp[1], vp[2], 0.0026, M_VIDA, ad="fl_kapak_vida")
    # tup: iki ucunda aluminyum basliklar ve duylar
    uc = 0.014
    LAMBA_TUP[s] = cubuk(fl_nokta(m, -yt + uc, 0.0, FL_TUP_N), fl_nokta(m, yt - uc, 0.0, FL_TUP_N), FL_TUP_R, M_TUP,
                         ad="fl_tup", parca=20)
    for yon in (-1.0, 1.0):
        cubuk(fl_nokta(m, yon * (yt - uc), 0.0, FL_TUP_N), fl_nokta(m, yon * yt, 0.0, FL_TUP_N), FL_TUP_R + 0.0006, M_TEL,
              ad="fl_tup_baslik", parca=20)
        u0, u1 = sorted((yon * yt, yon * (yt + 0.018)))
        # duy: yansiticiya percinli galvaniz sac ayak ve tupun pimlerini tutan kucuk koyu bakalit yuva
        fl_blok(m, u0, u1, -0.010, 0.010, 0.0, FL_TUP_N - 0.004, M_GALVANIZ, 0.0008, ad="fl_duy_ayak")
        fl_blok(m, u0, u1, -0.009, 0.009, FL_TUP_N - 0.010, FL_TUP_N + 0.010, M_BAKALIT, 0.0015, ad="fl_duy")
        # duvar kolu: duvarda vidali sac taban, oradan govdenin sirtina galvaniz kol ve alttan capraz destek
        bu = yon * min(yb * 0.66, yb - 0.08)
        sirt = fl_nokta(m, bu, 0.0, -0.044)
        zk = sirt[2] + 0.028
        kutu(wx + bu - 0.019, zk - 0.05, wx + bu + 0.019, zk + 0.022, DUVAR_Y - 0.004, 0.004, M_GALVANIZ, 0.001, ad="fl_kol_taban")
        for vz in (zk - 0.038, zk + 0.01):
            silindir(wx + bu, vz, 0.0042, DUVAR_Y - 0.0055, 0.0016, M_VIDA, 0.0004, ad="fl_kol_vida", parca=12)
        cubuk((wx + bu, DUVAR_Y - 0.004, zk), sirt, 0.006, M_GALVANIZ, ad="fl_kol", parca=10)
        cubuk((wx + bu, DUVAR_Y - 0.004, zk - 0.04), fl_nokta(m, bu, 0.02, -0.044), 0.004, M_GALVANIZ, ad="fl_kol_destek", parca=8)
    # kablo: govdenin sirtindan hafif sarkarak duvara, duvardan yukari yatay borudaki buata
    k0 = fl_nokta(m, 0.0, 0.0, -0.044)
    k2 = (wx, DUVAR_Y - 0.006, min(k0[2] + 0.06, BORU_Z - 0.05))
    k1 = ((k0[0] + k2[0]) / 2.0, (k0[1] + k2[1]) / 2.0, min(k0[2], k2[2]) - 0.012)
    k3 = (wx, DUVAR_Y - 0.006, BORU_Z - 0.03)
    for p0, p1 in ((k0, k1), (k1, k2), (k2, k3)):
        cubuk(p0, p1, 0.004, M_PLASTIK_S, ad="fl_kablo", parca=8)
    kure(k1[0], k1[1], k1[2], 0.004, M_PLASTIK_S, ad="fl_kablo_ek")
    kure(k2[0], k2[1], k2[2], 0.004, M_PLASTIK_S, ad="fl_kablo_ek")
    kutu(wx - 0.011, (k2[2] + k3[2]) / 2.0 - 0.005, wx + 0.011, (k2[2] + k3[2]) / 2.0 + 0.005, DUVAR_Y - 0.011, 0.011,
         M_GALVANIZ, 0.001, ad="fl_kablo_kroseli")
    kutu(wx - 0.04, BORU_Z - 0.04, wx + 0.04, BORU_Z + 0.04, DUVAR_Y - 0.047, 0.047, M_PLASTIK, 0.006, ad="fl_buat")
    LAMBALAR[s] = (m, yt)


# ------------------------------------------------------------------ oda: solda koliler ve supurge, sagda raf, kupa, klasorler
grup("oda")


def egik_blok(cx, cy, z0, w, d, h, rz, mat, pah=0.0, ad="blok"):
    """Taban merkezi (cx, cy, z0) olan, Z etrafinda rz donmus kutu (w: x, d: y, h: z)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.transform(Matrix.Translation((cx, cy, z0 + h / 2.0)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Diagonal((w, d, h, 1.0)))
    return pahla(nesne(ad, bm, mat), pah)


def koli(cx, cy, z0, w, d, h, rz=0.0, mat=None, kirmizi=False):
    """Karton teslimat kolisi (taban merkezi cx, cy, z0): govde, ustten one ve arkaya inen bant (uclari farkli boyda), kargo
    etiketi ve barkod zemini, istege bagli kirmizi 'kirilir' baskisi."""
    ca, sa = math.cos(rz), math.sin(rz)

    def yer(lx, ly):
        return cx + lx * ca - ly * sa, cy + lx * sa + ly * ca

    egik_blok(cx, cy, z0, w, d, h, rz, mat or M_KARTON[0], 0.0035, ad="koli")
    egik_blok(cx, cy, z0 + h, 0.05, d + 0.003, 0.0012, rz, M_BANT, ad="koli_bant")
    for sy, u in ((-1, 0.055 + 0.03 * random.random()), (1, 0.06)):
        px_, py_ = yer(0.0, sy * (d / 2.0 + 0.0008))
        egik_blok(px_, py_, z0 + h - u + 0.002, 0.05, 0.0012, u, rz, M_BANT, ad="koli_bant")
    ew, eh = min(0.11, w * 0.42), min(0.075, h * 0.42)
    ex = -w / 2.0 + ew / 2.0 + 0.03
    px_, py_ = yer(ex, -d / 2.0 - 0.0006)
    egik_blok(px_, py_, z0 + h * 0.42 - eh / 2.0, ew, 0.0012, eh, rz, M_ETIKET, ad="koli_etiket")
    px_, py_ = yer(ex, -d / 2.0 - 0.0012)
    egik_blok(px_, py_, z0 + h * 0.42 - eh * 0.41, ew * 0.8, 0.0012, eh * 0.22, rz, M_BARKOD, ad="koli_barkod")
    if kirmizi:
        px_, py_ = yer(w / 2.0 - 0.07, -d / 2.0 - 0.0006)
        egik_blok(px_, py_, z0 + h * 0.68 - 0.0175, 0.07, 0.0012, 0.035, rz, M_KIRMIZI, ad="koli_kirilir")


def supurge(bx, by):
    """Duvara dayali firca supurge: kil, plastik govde, ahsap sap."""
    blok(bx - 0.115, by - 0.035, ZEMIN, bx + 0.115, by + 0.035, ZEMIN + 0.065, M_KIL, 0.004, ad="supurge_kil")
    blok(bx - 0.12, by - 0.03, ZEMIN + 0.062, bx + 0.12, by + 0.03, ZEMIN + 0.10, M_SUPURGE, 0.006, ad="supurge_govde")
    cubuk((bx, by, ZEMIN + 0.09), (bx - 0.05, DUVAR_Y - 0.016, ZEMIN + 1.34), 0.012, M_SAP, ad="supurge_sap")


def raf(x0, x1, y0, y1, katlar):
    """Boyali celik raf: dort kose dikmesi ve sac tablalar (yukseklikler zeminden; son kat en ust tabla). Ust tablanin z'si doner."""
    z0 = ZEMIN
    for px_ in (x0, x1 - 0.03):
        for py_ in (y0, y1 - 0.03):
            blok(px_, py_, z0, px_ + 0.03, py_ + 0.03, z0 + katlar[-1] + 0.012, M_RAF, 0.002, ad="raf_dikme")
    for k in katlar:
        blok(x0 - 0.004, y0 - 0.004, z0 + k - 0.032, x1 + 0.004, y1, z0 + k, M_RAF, 0.003, ad="raf_tabla")
    return z0 + katlar[-1]


def kupa(x, y, z, k=0.85):
    """Kucuk altin kupa: siyah plastik kaide, pirinc etiket, ayak, govde ve iki kulp."""
    blok(x - 0.06 * k, y - 0.06 * k, z, x + 0.06 * k, y + 0.06 * k, z + 0.055 * k, M_PLASTIK_S, 0.004, ad="kupa_kaide")
    blok(x - 0.035 * k, y - 0.0615 * k, z + 0.014 * k, x + 0.035 * k, y - 0.059 * k, z + 0.042 * k, M_PIRINC, 0.0006, ad="kupa_etiket")
    p = [(0.05, 0.0), (0.05, 0.012), (0.03, 0.02), (0.012, 0.04), (0.011, 0.09), (0.022, 0.10), (0.012, 0.11), (0.02, 0.125),
         (0.055, 0.15), (0.075, 0.20), (0.082, 0.26), (0.085, 0.29), (0.078, 0.29), (0.072, 0.22)]   # ici oyuk
    torna([(r * k, h * k) for r, h in p], x, y, z + 0.055 * k, M_ALTIN, 64, ad="kupa")
    for sx in (-1, 1):
        onceki = None
        for i in range(9):
            a = -math.pi / 2 + math.pi * i / 8
            pt = Vector((x + sx * (0.082 + 0.045 * math.cos(a)) * k, y, z + (0.055 + 0.225 + 0.045 * math.sin(a)) * k))
            if onceki is not None:
                cubuk(onceki, pt, 0.0065 * k, M_ALTIN, ad="kupa_kulp")
            onceki = pt


def klasor(x, y0, y1, z, kal, yuk, mat):
    """Dik duran klasor: sirti kameraya bakar; sirt etiketi ve parmak deligi."""
    blok(x, y0, z, x + kal, y1, z + yuk, mat, 0.003, ad="klasor")
    blok(x + kal * 0.18, y0 - 0.0012, z + yuk * 0.52, x + kal * 0.82, y0, z + yuk * 0.86, M_ETIKET, 0.0, ad="klasor_etiket")
    silindir(x + kal / 2.0, z + yuk * 0.2, kal * 0.17, y0 - 0.0012, 0.0012, M_DELIK, ad="klasor_delik", parca=16)


# Solda: ust uste uc koli ve supurge (duvar dikdortgeninin soluna tasmaz)
KOLI = (SOL + 0.26, -0.30)
koli(KOLI[0], KOLI[1], ZEMIN, 0.44, 0.34, 0.30, 0.10, M_KARTON[0], kirmizi=True)
koli(KOLI[0] - 0.02, KOLI[1] + 0.01, ZEMIN + 0.3012, 0.36, 0.28, 0.22, -0.16, M_KARTON[1])
koli(KOLI[0] + 0.03, KOLI[1] + 0.02, ZEMIN + 0.5224, 0.26, 0.21, 0.15, 0.22, M_KARTON[2])
supurge(SOL + 0.66, -0.24)
# Sagda: raf; ust tablada kupa ve klasorler, alt katlarda koliler
KUPA = (X(DW) + 0.30, -0.27)
ust = raf(X(DW) + 0.17, SOL + WM + 0.9, -0.50, DUVAR_Y - 0.03, (0.12, 0.48, 0.84))
kupa(KUPA[0], KUPA[1], ust)
for i in range(3):
    klasor(X(DW) + 0.41 + i * 0.07, -0.40, -0.11, ust, 0.066, 0.31 - 0.012 * (i % 2), M_KLASOR[i])
koli(X(DW) + 0.42, -0.26, ZEMIN + 0.48, 0.36, 0.30, 0.24, 0.05, M_KARTON[1])
koli(X(DW) + 0.47, -0.26, ZEMIN + 0.12, 0.46, 0.32, 0.26, -0.04, M_KARTON[2], kirmizi=True)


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
# Kurulum sahnesiyle (kurulum_sahne.py > isiklar_kur, ampul_ciz) ayni hava ve ayni renkler. Orada sabah gunesi sol duvardaki
# kapidan girip arka duvara duser; bu duvar onun karsisi (kamera oteki yone bakar): gunes dusmez, kapi bu bakista sagda kalir.
# Hep yanan ortam isigi serin: dunya (gok), kapi tarafindan genis soguk alan isigi, kamera tarafindan cok hafif ilik dolgu.
# Sayfa lambalari serin beyaz floresan (FL_RENK): isik yayan tup + altinda panoya egik ince uzun alan isigi + golgesiz tavan
# dolgu spotu. Hedef (hesapla; render'da bakilip cfg.json'daki floresan_isik / floresan_dolgu ile ayarlanir): yanan panonun ustu
# ortamin 2-3 kati, ortasi ortam ~%40 + lamba ~%60, alti biraz daha los (asagi dogru yumusak sonme); sonuk pano serin ve los.
GOK_RENK = (0.78, 0.88, 1.0)
dunya = sc.world or bpy.data.worlds.new("dunya")
sc.world = dunya
try:
    dunya.use_nodes = True
except Exception:
    pass
bg = dunya.node_tree.nodes.get("Background")
if bg:
    bg.inputs[0].default_value = (GOK_RENK[0], GOK_RENK[1], GOK_RENK[2], 1.0)
    bg.inputs[1].default_value = float(AYAR["gok"])


def yone(o, hedef):
    o.rotation_euler = (Vector(hedef) - Vector(o.location)).to_track_quat('-Z', 'Y').to_euler()


def alan(ad, enerji, boy, konum, hedef, renk=(1.0, 0.93, 0.84), boy_y=None):
    l = bpy.data.lights.new(ad, "AREA")
    l.energy, l.size, l.color = enerji, boy, renk
    if boy_y is not None:
        try:
            l.shape = 'RECTANGLE'
            l.size_y = boy_y
        except Exception:
            pass
    o = bpy.data.objects.new(ad, l)
    sc.collection.objects.link(o)
    o.location = konum
    yone(o, hedef)
    try:
        o.visible_camera = False
    except Exception:
        pass
    return o


def spot(ad, enerji, konum, hedef, aci=60.0, harman=0.7, renk=(1.0, 0.90, 0.76), yumusak=0.12, golge=True):
    """golge=False: golge dusurmeyen dolgu (onundeki armaturun golgesi panoya dusmesin)."""
    l = bpy.data.lights.new(ad, "SPOT")
    if not golge:
        try:
            l.use_shadow = False
        except Exception:
            pass
        try:
            l.cycles.cast_shadow = False
        except Exception:
            pass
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


# Kapidan giren soguk gok isigi (kurulumdaki "Ks_kapi" rengi): kapi tarafindan, capraz; kapiya yakin pano biraz daha aydinlik
_kt = 1.0 if float(AYAR["kapi_taraf"]) >= 0 else -1.0
alan("kapi", 260.0 * AYAR["kapi_isik"], 3.2, (CAMX + _kt * 3.5, -5.5, CAMZ + 0.6), (CAMX, 0.0, CAMZ), GOK_RENK, 2.2)
# Kamera tarafindan cok hafif ilik dolgu (kurulumdaki "Ks_dolgu" rengi; odaya dusen gunesin yansimasi gibi)
alan("dolgu", 90.0 * AYAR["dolgu_isik"], 4.0, (CAMX - _kt * 0.8, -DIST - 1.0, CAMZ + 0.9), (CAMX, 0.0, CAMZ), (1.0, 0.93, 0.84))
# Sayfa lambalari: SAYFA_ISIK sayfa -> o lambanin isiklari (lamba_yak ile birlikte yanar / soner)
SAYFA_ISIK = {}
# Floresan: tupun hemen altinda (tup ve govde golge dusurmesin diye onun otesinde), tup boyunda ince dikdortgen alan isigi;
# armaturun egimiyle asagi ve duvara bakar. Pano yukaridan yikanir (ustu parlak, asagi dogru yumusakca soner). Tupun kendisi de
# isik yayar (M_TUP): yansiticiyi, duylari ve arkasindaki duvari aydinlatir.
FL_RENK = (0.93, 0.97, 1.0)
for s_no, (m_, yt_) in sorted(LAMBALAR.items()):
    SAYFA_ISIK.setdefault(s_no, []).append(
        alan("floresan_%d" % s_no, 4.0 * AYAR["floresan_isik"], 2.0 * yt_ - 0.04, fl_nokta(m_, 0.0, 0.0, FL_TUP_N + FL_TUP_R + 0.008),
             fl_nokta(m_, 0.0, 0.0, 1.0), FL_RENK, 0.03))
# Her panonun ustunde tavandan gorunmeyen, golgesiz bir dolgu spotu (floresanla ayni renk): isigi grubun ortasina ve alt siraya,
# biraz da zemine tasir (alt siradaki oduller de okunur). Golgesiz: armaturun golgesi panonun ustune dusmesin; odullerin golgesi
# floresandan (yukaridan asagi, yumusak) ve ortamdan gelir. Lambasi olmayan sayfaya spot konmaz.
for s_no in sorted(LAMBALAR):
    yuvalar = [od for od in T["odul"] if od["sayfa"] == s_no]
    if not yuvalar:
        continue
    gx_ = (min(od["x"] for od in yuvalar) + max(od["x"] + od["g"] for od in yuvalar)) / 2.0
    gy_ = (min(od["y"] for od in yuvalar) + max(od["y"] + od["h"] for od in yuvalar)) / 2.0
    SAYFA_ISIK.setdefault(s_no, []).append(
        spot("floresan_dolgu_%d" % s_no, 200.0 * AYAR["floresan_dolgu"], (X(gx_), -1.5, TAVAN - 0.02), (X(gx_), 0.0, Z(gy_) - 0.10),
             64.0, 0.75, FL_RENK, 0.25, golge=False))
# Kose spotlari: kolilere ve rafin ustundeki kupaya; hafif ve ilik-notr (hep yanar: lambalar sonukken de koseler okunur)
spot("koli_spot", 35.0 * AYAR["kose_isik"], (KOLI[0] + 0.7, -1.6, TAVAN - 0.02), (KOLI[0], KOLI[1], ZEMIN + 0.6), 40.0, 0.8, (1.0, 0.93, 0.84))
spot("kupa_spot", 45.0 * AYAR["kose_isik"], (KUPA[0] + 0.1, -1.3, TAVAN - 0.02), (KUPA[0], KUPA[1], ust + 0.12), 36.0, 0.8, (1.0, 0.93, 0.84))


def lamba_yak(yanan=None):
    """Sayfa lambalarini yakar / sondurur. yanan: yanacak sayfalarin kumesi (None: hepsi; bos kume: hepsi sonuk).
    Sonuk lambanin isiklari render'a girmez, tupu isik yaymayan gri-beyaz buzlu cama doner."""
    for s_no in set(SAYFA_ISIK) | set(LAMBA_TUP):
        acik = yanan is None or s_no in yanan
        for o in SAYFA_ISIK.get(s_no, ()):
            o.hide_render = not acik
        tup = LAMBA_TUP.get(s_no)
        if tup is not None:
            try:
                tup.data.materials[0] = M_TUP if acik else M_TUP_SONUK
            except Exception as e:
                yaz("tup malzemesi degistirilemedi:", s_no, e)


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
    r.image_settings.color_depth = '8'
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
            o.visible_camera = sahne_modu   # odul render'inda armaturler gorunmez ama isiklari ayni
        except Exception:
            pass


def render_sahne():
    """sahne.png: butun sayfa lambalari SONUK (yalniz serin gun isigi). Yanan lambalar isik_<sayfa>.png katmanlarinda."""
    goster("sahne")
    lamba_yak(set())
    r.use_border = False
    r.use_crop_to_border = False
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


# ------------------------------------------------------------------ sayfa lambalarinin isik katmanlari (isik_<sayfa>.png)
def _oku(yol):
    """PNG -> (h, w, kanal) float dizisi (satirlar alttan yukari, Blender sirasi; 8 bit resimde degerler ekran uzayinda)."""
    import numpy as np
    img = bpy.data.images.load(yol, check_existing=False)
    try:
        w, h = img.size[0], img.size[1]
        n = len(img.pixels) // max(1, w * h)
        a = np.empty(w * h * n, dtype=np.float32)
        img.pixels.foreach_get(a)
        return a.reshape(h, w, n)
    finally:
        bpy.data.images.remove(img)


def _yaz_png(dizi, hedef):
    """(h, w, 4) float dizisi (satirlar alttan yukari, duz alfa) -> 8 bit RGBA PNG."""
    import numpy as np
    h, w = dizi.shape[0], dizi.shape[1]
    img = bpy.data.images.new("odul_isik_katmani", w, h, alpha=True)
    try:
        try:
            img.alpha_mode = 'STRAIGHT'
        except Exception:
            pass
        img.pixels.foreach_set(np.clip(dizi, 0.0, 1.0).astype(np.float32).ravel())
        img.filepath_raw = hedef
        img.file_format = 'PNG'
        img.save()
    finally:
        bpy.data.images.remove(img)


def isik_dikdortgeni(s_no):
    """Tablodaki "isik" satiri (sahne pikseli, sol ustten), sahnenin icine kirpilmis: (x0, y0, x1, y1) ya da None."""
    d = T["isik"].get(s_no)
    if d is None:
        return None
    x0, y0 = max(0, d[0]), max(0, d[1])
    x1, y1 = min(SG, d[0] + d[2]), min(SY, d[1] + d[3])
    if (x0, y0, x1 - x0, y1 - y0) != tuple(d):
        yaz("UYARI: isik %d dikdortgeni sahnenin disina tasiyor, kirpildi (tabloyu duzelt: arayuz tablodaki degeri kullanir)" % s_no)
    if x1 - x0 < 8 or y1 - y0 < 8:
        return None
    return x0, y0, x1, y1


_TABAN = {}


def taban_oku():
    """Diskteki sahne.png (lambalar sonuk) -> (SY, SG, >=3) dizi; yoksa ya da boyu tutmuyorsa None. Bir kez okunur."""
    if "dizi" not in _TABAN:
        _TABAN["dizi"] = None
        yol = os.path.join(CIKTI, "sahne.png")
        try:
            if os.path.exists(yol):
                a = _oku(yol)
                if a.shape[0] == SY and a.shape[1] == SG and a.shape[2] >= 3:
                    _TABAN["dizi"] = a
                else:
                    yaz("UYARI: sahne.png boyu tabloyla tutmuyor:", a.shape[1], "x", a.shape[0])
            else:
                yaz("UYARI: sahne.png yok")
        except Exception as e:
            yaz("sahne.png okunamadi:", e)
    return _TABAN["dizi"]


def isik_katmani_yaz(yol, kutu_px):
    """Yanan render'in kirpintisini (yol; opak) isik katmanina cevirir ve ayni dosyaya yazar.
    taban = sahne.png'nin ayni dikdortgeni (lambalar sonuk), fark = yanan - taban. Katman tabanin ustune konunca (alfa ile)
    yanan goruntuyu vermeli: taban + alfa * (renk - taban) = yanan. Alfa bunu saglayan en kucuk degerin 1.5 kati (renk 0-1
    araliginda kalsin diye gereken; lambanin etkilemedigi yerde 0), renk = taban + fark / alfa. Alfa kucuk kaldikca alttaki
    komsu sayfanin isigi (onun katmani) silinmez. Sonra alfa kenar yumusatmasiyla carpilir (isik kenara dogru soner; sahnenin
    kendi kenarina dayanan kenarlar yumusatilmaz). Taban yoksa: duz yama (renk = yanan, alfa = kenar yumusatmasi)."""
    import numpy as np
    x0, y0, x1, y1 = kutu_px
    yanan = _oku(yol)
    h, w = min(yanan.shape[0], y1 - y0), min(yanan.shape[1], x1 - x0)
    if (yanan.shape[0], yanan.shape[1]) != (y1 - y0, x1 - x0):
        yaz("UYARI: kirpinti boyu beklenenden farkli:", yanan.shape[1], "x", yanan.shape[0], "beklenen", x1 - x0, "x", y1 - y0)
    yanan = yanan[:h, :w, :3].astype(np.float32)
    # Kenar yumusatmasi (satirlar alttan yukari: dizinin ilk satiri resmin alt kenari)
    yum = float(max(1, int(AYAR["isik_yumusak"])))
    buyuk = 1e9
    ix = np.arange(w, dtype=np.float32)
    iy = np.arange(h, dtype=np.float32)
    sol = ix if x0 > 0 else np.full(w, buyuk, dtype=np.float32)
    sag = ix[::-1] if x1 < SG else np.full(w, buyuk, dtype=np.float32)
    alt = iy if y1 < SY else np.full(h, buyuk, dtype=np.float32)
    ustk = iy[::-1] if y0 > 0 else np.full(h, buyuk, dtype=np.float32)
    k = np.clip((np.minimum(np.minimum(sol, sag)[None, :], np.minimum(alt, ustk)[:, None]) + 0.5) / yum, 0.0, 1.0)
    k = k * k * (3.0 - 2.0 * k)
    cik = np.empty((h, w, 4), dtype=np.float32)
    taban = taban_oku()
    if taban is None:
        yaz("UYARI: taban (sahne.png) yok: duz yama yaziliyor (komsu sayfanin isigini ortebilir)")
        cik[:, :, :3] = yanan
        cik[:, :, 3] = k
    else:
        tb = taban[SY - y1:SY - y0, x0:x1, :3][:h, :w].astype(np.float32)
        fark = yanan - tb
        # payda tabani 0.03: cok koyu yerde (delik, kara tahta) render gurultusu alfayi sisirmesin
        gerek = np.where(fark > 0.0, fark / np.maximum(1.0 - tb, 1e-3), -fark / np.maximum(tb, 0.03)).max(axis=2)
        alfa = np.clip(gerek * 1.5, 0.0, 1.0)
        alfa = np.ceil(alfa * 255.0 - 1e-4) / 255.0              # dosyadaki 8 bit alfa: renk ona gore hesaplanir
        guvenli = np.maximum(alfa, 1.0 / 255.0)[:, :, None]
        cik[:, :, :3] = np.clip(tb + fark / guvenli, 0.0, 1.0)
        cik[:, :, 3] = alfa * k
        yaz("  isik farki: ortalama alfa %.2f, en buyuk %.2f" % (float(alfa.mean()), float(alfa.max())))
    _yaz_png(cik, yol)


def render_isik(s_no):
    """isik_<sayfa>.png: yalniz bu sayfanin lambasi yanarken sahnenin tablodaki "isik" dikdortgeni (sahneyle ayni kamera ve
    cozunurluk, border render), sonra sahne.png'den farki katmana cevrilir (isik_katmani_yaz)."""
    kutu_px = isik_dikdortgeni(s_no)
    dosya = "isik_%d.png" % s_no
    if kutu_px is None:
        yaz("isik katmani atlandi (tabloda 'isik %d' satiri yok ya da bos):" % s_no, dosya)
        return
    if s_no not in SAYFA_ISIK and s_no not in LAMBA_TUP:
        yaz("isik katmani atlandi (sayfanin lambasi yok):", dosya)
        return
    x0, y0, x1, y1 = kutu_px
    goster("sahne")
    lamba_yak({s_no})
    r.film_transparent = False
    r.image_settings.color_mode = 'RGBA'          # alfa 1; katman ayni dosyaya RGBA yazilacak
    r.resolution_x, r.resolution_y = SG, SY
    r.use_border = True
    r.use_crop_to_border = True
    r.border_min_x, r.border_max_x = (x0 + 0.01) / SG, (x1 + 0.01) / SG
    r.border_min_y, r.border_max_y = (SY - y1 + 0.01) / SY, (SY - y0 + 0.01) / SY
    sc.cycles.samples = int(AYAR["ornek_isik"])
    yol = os.path.join(CIKTI, dosya)
    r.filepath = yol
    bpy.ops.render.render(write_still=True)
    try:
        isik_katmani_yaz(yol, kutu_px)
    except Exception as e:
        yaz("UYARI: isik katmani islenemedi (dosya opak kirpinti olarak kaldi):", dosya, e)
    mb = os.path.getsize(yol) / 1048576.0 if os.path.exists(yol) else 0.0
    yaz("yazildi", dosya, "%dx%d %.1f MB" % (x1 - x0, y1 - y0, mb))


def render_kirp(ad, dosya, x, y, g, h):
    """Ayni kamerayla sahnenin (x, y, g, h) duvar dikdortgenini kirparak cizer (saydam; duvar golge yakalayici).
    Butun sayfa lambalari yanar (asili odulun sayfasi arayuzde de yanar)."""
    goster(ad)
    lamba_yak(None)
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
# Isik katmanlari sahne.png'den sonra (onun farki). Tabloda "isik" satiri olan her sayfa icin.
for s_no in sorted(T["isik"]):
    if istendi("isik") or istendi("isik_%d" % s_no):
        render_isik(s_no)
for od in T["odul"]:
    if istendi(od["id"]):
        render_kirp("odul_" + od["id"], "odul_%s.png" % od["id"], od["x"], od["y"], od["g"], od["h"])
        render_kirp("bos_" + od["id"], "bos_%s.png" % od["id"], od["x"], od["y"], od["g"], od["h"])
if lv and istendi("levha"):
    render_kirp("levha", "levha.png", *lv)
    render_kirp("levha_iz", "levha_iz.png", *lv)
r.use_border = False
lamba_yak(None)

print("ODUL DUVARI BITTI %.0f sn -> %s" % (time.time() - _T0, CIKTI))
