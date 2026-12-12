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
Cevre bilerek daginik ve simetrisiz ("simge gibi" tek tek duran esya yok): soldaki koliler farkli boyda ve carpik, usttekinin
agzi acik; supurgenin yaninda galvaniz kova; supurgeyle pano arasinda civide yirtmali duvar takvimi. Rafin ust tablasi bir "ani
kosesi": hafif donuk kupa (kaidesinde yazi plakasi), cerceveli fotograf, ust uste eski madalya kutulari (biri acik), farkli renk
ve kalinlikta, sararmis el yazili etiketli klasorler (biri otekilere yaslanmis); orta katta koli, kagit desteleri, bant rulosu ve
eski bir radyo; rafin ustundeki duvarda bantla tutturulmus solmus afis. Uc pano, yuvalar, plakalar, oduller AYNI yerde.
Isik anahtari (solda) iki konumlu: sahne ACIK konumla cizilir; KAPALI konumun kucuk yamasi anahtar_kapali.png (arayuzde anahtara
tiklaninca oda isiklari soner). Arayuzun hareketli katmanlarinin yerleri canli.json'da (asagida "canlilik" bolumu).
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

Kamera biraz geride (uzaklik 8 m; tablodaki "sahne" 0.17 0.12 0.83: duvar sahnenin %66'si): ustte tavan kenari ve boru, altta
zemin, yanlarda koliler, supurge ve raf da gorunur. "sahne" satiri degisince "isik" satirlari (sahne pikseli) da yeniden hesaplanir.
Odul turleri (tablodaki tur; ayrintisi "oduller" bolumunun basinda):
  belge   - gonyeli dort citali profilli cerceve (ceviz / eskimis yaldiz / abanoz lake / mese, altin boncuklu), Fresnel yansimali cam,
            45 derece kesikli paspartu, lifli kagit: baski cerceve, altin varak kabartma simge, "ORDER PLEASE" basligi, Latince
            satirlar, imza, kabartmali folyo muhur ve kurdeleler; arkadaki tel civinin govdesinden gecer, cerceve hafif egik asili
  plaket  - ogee frezeli ceviz pano, fircalanmis pirinc plaka (cilali kenar, kumlanmis zemin, yastik profilli kabartma simge, antik
            oyuklar, yarikli vidalar), kazinmis yazili isim levhasi
  madalya - civinin govdesinden sarkan grogren dokulu cizgili kumas kurdele, atlama halkasi ve kulp, torna profilli basilmis madalya
            (kenar, boncuk dizisi, yay yazisi, defne dallari, kabartma simge; "ay" gumus, digerleri altin)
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
  yakin_<id>.png       - odak gorunumu icin odulun ayri, keskin yakin cekimi (saydam; kendi studyo isiklari; kadraj yuvanin
                         dikdortgeni, boyu yakin_boy). Kilitli odulde arayuz bunu koyu siluet olarak boyar
  parlama_<id>_<k>.png - yakin cekimin ustunde gezen pariltinin k. karesi (yalniz parlama farki; yakin_parlama kadar kare)
  anahtar_kapali.png   - isik anahtarinin KAPALI konumu: sahnenin kucuk bir yamasi (canli.json > yama; lambalar sonuk, kenarlari
                         yumusak). "sahne" ya da "anahtar" istenince cizilir
  canli.json           - arayuz canliliginin yerleri (anahtar, tus, yama, tupler, kupa, orumcek, fare cizgisi); render'siz yazilir
  (eski duvar.png artik kullanilmiyor: sahne.png yazilinca silinir)
Oduller, izler ve levha BUTUN LAMBALAR YANARKEN cizilir (asili odulun sayfasi zaten yanar; sonuk sayfadaki izleri arayuz hafifce
karartir).
Sahne degisince HEPSI yeniden uretilmeli (odul golgeleri ve izler yeni isiga gore; isik katmanlari sahne.png'nin farki).
Ayar: ~/FoxCourier/hud_icons_final/odul_duvari/cfg.json (AYAR anahtarlari; ornek: {"floresan_isik": 1.3, "pozlama": 0.5}).
Ortam degiskenleri: KURYE_TYCOON_KOK (Unity verir), KURYE_ODUL_SADECE (virgulle: sahne, isik, isik_<sayfa>, anahtar, canli, levha,
<kart id>, yakin, yakin_<kart id>; "sahne" isik katmanlarini ve anahtar yamasini da yeniden cizer, "isik" yalniz katmanlari:
diskteki sahne.png guncel olmali; "anahtar" yalniz anahtar_kapali.png, "canli" yalniz canli.json (render yok);
<kart id> o kartin duvar kirpintilarini ve yakin cekimini, "yakin" yalniz yakin cekimleri cizer),
KURYE_ODUL_ORNEK (odul render ornek sayisi), KURYE_ODUL_POZ (pozlama; cfg'dekini ezer).
Eksenler: x saga, z yukari, odul duzlemi y = 0, nesneler onunde (y < 0), kamera -Y'den bakar.
"""
import bpy, bmesh, math, os, time, json, random, zlib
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
    uzaklik=8.0,          # kameranin duvara uzakligi (m); kucukse perspektif artar. (7 -> 8: kamera biraz geri; kadraj tablodaki
                          # "sahne" satirindan: duvar sahnenin %66'si, etrafta tavan kenari, boru, zemin ve kenardaki esyalar)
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
    # Yakin cekimler (odak gorunumu; UiAlbum.cs > OdOdak): yakin_<id>.png ve parlama_<id>_<k>.png
    yakin_cek=True,       # False: yakin cekimler hic cizilmez
    yakin_boy=900,        # yakin cekimin yuksekligi (piksel; genislik yuvanin oranindan). Ekranda ~650-800 piksele kadar keskin
    ornek_yakin=128,      # yakin cekim ornek sayisi
    yakin_uzaklik=1.6,    # yakin kameranin odule uzakligi (m; ~75 mm portre objektifi gibi)
    yakin_yaw=9.0,        # yakin kameranin saga donuklugu (derece; 0: tam karsi). Az bir 3/4 bakis kenar profillerini gosterir
    yakin_egim=4.0,       # yakin kameranin yukaridan bakisi (derece)
    yakin_isik=1.0,       # yakin cekim isiklarinin carpani (anahtar, dolgu, tepe)
    yakin_pozlama=None,   # yakin cekimin pozlamasi (None: "pozlama" ile ayni)
    yakin_parlama=3,      # pariltinin gezdigi kare sayisi (0: parlama katmani yok)
    parlama_olcek=0.5,    # parlama katmanlarinin cozunurlugu (yakin cekime gore; yumusak isik, yarim boy yeter)
    ornek_parlama=48,     # parlama karelerinin ornek sayisi
    parlama_guc=9.0,      # pariltiyi veren ince seridin parlakligi (yalniz yansimada gorunur)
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


def parca(M, cx, cy, cz, w, d, h, mat, pah=0.0, ad="parca"):
    """M (4x4) ile dunyaya tasinan yerel kutu: merkezi (cx, cy, cz), boyu (w: x, d: y, h: z). Egik / donuk esyalar (yaslanmis
    klasor, acik koli kanadi, afis) parcalarini kendi eksenlerinde kurup tek matrisle yerlestirir."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.transform(M @ Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((w, d, h, 1.0)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return pahla(nesne(ad, bm, mat), pah)


def parca_silindir(M, r, h, mat, r2=None, n=32, ad="parca_silindir", pah=0.0):
    """M ile tasinan silindir / kesik koni: ekseni yerel Z, merkezi M'nin baslangic noktasi (altta r, ustte r2)."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=n, radius1=r, radius2=(r if r2 is None else r2), depth=h)
    bm.transform(M)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return pahla(nesne(ad, bm, mat, True), pah, 2, 40.0)


def _T(x, y, z):
    return Matrix.Translation((x, y, z))


def _R(aci, eksen):
    """Donme matrisi (4x4). 'X': +aci ust ucu kameraya (-Y) yatirir; 'Y': +aci ust ucu saga (+X) yatirir (kameradan saat yonu);
    'Z': yukaridan bakinca saat yonunun tersine."""
    return Matrix.Rotation(aci, 4, eksen)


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
M_KLASOR = [malzeme("klasor_%d" % i, c, 0.6) for i, c in enumerate(('#2B3A55', '#1F2224', '#6B2A26', '#2F4A3A', '#A8842E'))]
# Rafin ve duvarin daginikligi (eski etiketler, madalya kutulari, fotograf, radyo, kova, takvim, afis)
M_ETIKET_ESKI = [malzeme("etiket_eski_%d" % i, c, 0.85) for i, c in enumerate(('#D9CDAE', '#CFC6B2', '#E0D2A4'))]   # sararmis
M_TUKENMEZ = malzeme("tukenmez", '#27356B', 0.6)
M_KADIFE = malzeme("kadife", '#5A1420', 0.95, parlak=0.7)
M_KUTU = [malzeme("madalya_kutu_%d" % i, c, 0.55, 0.0, 0.15) for i, c in enumerate(('#1B2238', '#4A1719'))]
M_SATEN = malzeme("saten", '#E9E0CC', 0.45, parlak=0.5)
M_FOTO_CERCEVE = ahsap("foto_cerceve", '#3A2414', '#6A4526', 'z', 0.5, 0.2, 60.0)
M_FOTO = [malzeme("foto_%d" % i, c, 0.45, 0.0, 0.3) for i, c in enumerate(('#8A7558', '#C9B594', '#4A3A2A'))]   # sepya: orta, acik, koyu
M_RADYO = malzeme("radyo_govde", '#6E4A32', 0.36, 0.0, 0.35)             # bakalit kahve
M_RADYO_IZGARA = malzeme("radyo_izgara", '#2A211B', 0.85)
M_RADYO_KADRAN = malzeme("radyo_kadran", '#E2D3A8', 0.4, 0.0, 0.4)
M_KOLI_BANT = malzeme("koli_bandi_rulo", '#8E6A3C', 0.3, 0.0, 0.4)
M_AFIS = malzeme("afis_kagit", '#D8CBA6', 0.86)
M_AFIS_RENK = malzeme("afis_renk", '#A9553C', 0.82)                       # solmus kiremit
M_AFIS_KOYU = malzeme("afis_koyu", '#3B3A3A', 0.82)
M_AFIS_KRAFT = malzeme("afis_kraft", '#A07A4C', 0.82)
M_SELOBANT = malzeme("selobant", '#D9CFA8', 0.22, 0.0, 0.5)
M_TAKVIM = malzeme("takvim_karton", '#5E7F86', 0.8)
M_TAKVIM_RESIM = [malzeme("takvim_resim_%d" % i, c, 0.8) for i, c in enumerate(('#E4D7B4', '#D08A3E', '#3F5A4A'))]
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
# Anahtarin tusu iki konumlu (arayuzde tiklaninca oda isiklari soner / yanar: UiAlbumCanli.cs). Tus ortasindan menteseli kama:
# ACIK (isiklar yanik; sahne.png ve butun katmanlar bu konumla cizilir) ust yarisi iceri basili, KAPALI alt yarisi iceri basili.
# Kapali tus ayri grupta: yalniz anahtar_kapali.png yamasi cizilirken gorunur (render_anahtar).
ANAHTAR_Z = (ZEMIN + 1.22, ZEMIN + 1.33)
ANAHTAR_Y = DUVAR_Y - 0.035                    # govdenin on yuzu
ANAHTAR_TUS_Z = (ZEMIN + 1.25, ZEMIN + 1.30)
ANAHTAR_TUS = {}
for _ad, _aci in (("acik", -0.24), ("kapali", 0.24)):
    if _ad == "kapali":
        grup("anahtar_kapali")
    ANAHTAR_TUS[_ad] = parca(_T(ANAHTAR_X, ANAHTAR_Y - 0.003, ZEMIN + 1.275) @ _R(_aci, 'X'), 0.0, 0.0, 0.0, 0.030, 0.012, 0.050,
                             M_PLASTIK_A, 0.003, ad="anahtar_tus_" + _ad)
grup("duvar")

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


def acik_koli(cx, cy, z0, w, d, h, rz=0.0, mat=None):
    """Ustu acik karton koli: dort yan duvar ve taban (ici bos, koyu gorunur), dort kanat disari acik (on kanat sarkmis, arka kanat
    dik, yanlar yarim acik), icinden tasan burusuk ambalaj kagitlari, onunde kargo etiketi."""
    mat = mat or M_KARTON[0]
    M = _T(cx, cy, z0) @ _R(rz, 'Z')
    t = 0.004
    parca(M, 0.0, 0.0, t / 2.0, w, d, t, mat, ad="koli_taban")
    for sy in (-1.0, 1.0):
        parca(M, 0.0, sy * (d - t) / 2.0, h / 2.0, w, t, h, mat, 0.001, ad="koli_duvar")
    for sx in (-1.0, 1.0):
        parca(M, sx * (w - t) / 2.0, 0.0, h / 2.0, t, d - 2 * t, h, mat, 0.001, ad="koli_duvar")
    # kanatlar: menteseleri ust kenarda; aci 0 = dik yukari
    parca(M @ _T(0.0, -d / 2.0, h) @ _R(2.05, 'X'), 0.0, 0.0, d * 0.24, w - 0.004, t * 0.7, d * 0.48, mat, ad="koli_kanat")     # on: sarkmis
    parca(M @ _T(0.0, d / 2.0, h) @ _R(-0.22, 'X'), 0.0, 0.0, d * 0.24, w - 0.004, t * 0.7, d * 0.48, mat, ad="koli_kanat")     # arka: dik
    parca(M @ _T(w / 2.0, 0.0, h) @ _R(0.55, 'Y'), 0.0, 0.0, w * 0.24, t * 0.7, d - 0.004, w * 0.48, mat, ad="koli_kanat")      # sag: yarim acik
    parca(M @ _T(-w / 2.0, 0.0, h) @ _R(-1.85, 'Y'), 0.0, 0.0, w * 0.24, t * 0.7, d - 0.004, w * 0.48, mat, ad="koli_kanat")    # sol: sarkmis
    # icinden tasan burusuk ambalaj kagidi
    rng = random.Random(4107)
    for i in range(5):
        Mk = M @ _T((rng.random() - 0.5) * w * 0.5, (rng.random() - 0.5) * d * 0.4, h - 0.02 + rng.random() * 0.03) \
            @ _R((rng.random() - 0.5) * 1.4, 'Z') @ _R((rng.random() - 0.5) * 1.1, 'X') @ _R((rng.random() - 0.5) * 0.9, 'Y')
        parca(Mk, 0.0, 0.0, 0.0, w * (0.30 + 0.2 * rng.random()), 0.0015, 0.06 + 0.05 * rng.random(), M_KAGIT, ad="koli_kagit")
    ew, eh = min(0.10, w * 0.4), min(0.065, h * 0.42)
    parca(M, -w / 2.0 + ew / 2.0 + 0.025, -d / 2.0 - 0.0006, h * 0.40, ew, 0.0012, eh, M_ETIKET, ad="koli_etiket")
    parca(M, -w / 2.0 + ew / 2.0 + 0.025, -d / 2.0 - 0.0012, h * 0.40 - eh * 0.2, ew * 0.8, 0.0012, eh * 0.22, M_BARKOD, ad="koli_barkod")


def kova(x, y):
    """Supurgenin yanindaki eski galvaniz kova: ustu acik kesik koni (ici oyuk), agiz kenari kivrik, on yuzune sarkmis tel sap."""
    z = ZEMIN
    p = [(0.100, 0.0), (0.104, 0.004), (0.130, 0.252), (0.136, 0.256), (0.136, 0.262), (0.128, 0.262), (0.100, 0.012), (0.0, 0.012)]
    torna(p, x, y, z, M_GALVANIZ, 48, ad="kova", kapak=False)
    dik_silindir(x, y, z, z + 0.004, 0.100, 0.100, M_GALVANIZ, 48, ad="kova_taban")
    for hz in (0.07, 0.19):                                  # govdeyi saran kabartma halkalar
        r = 0.104 + (0.130 - 0.104) * (hz - 0.004) / 0.248 + 0.0015
        dik_silindir(x, y, z + hz - 0.004, z + hz + 0.004, r, r + 0.0008, M_GALVANIZ, 48, ad="kova_halka")
    # sap: iki yandaki kulaklardan one sarkan yarim cember tel (govdenin disinda kalir)
    R, zt = 0.138, z + 0.242
    onceki = None
    for i in range(13):
        a = math.pi * i / 12
        hx_ = R * math.cos(a)
        hz_ = zt - R * math.sin(a) * 0.96
        rr = 0.104 + (0.130 - 0.104) * max(0.0, (hz_ - z - 0.004)) / 0.248 + 0.006
        pt = Vector((x + hx_, y - math.sqrt(max(0.0, rr * rr - hx_ * hx_)) - 0.003 * math.sin(a), hz_))
        if onceki is not None:
            cubuk(onceki, pt, 0.0028, M_VIDA, ad="kova_sap", parca=8)
        onceki = pt
    for sx in (-1.0, 1.0):
        kutu(x + sx * R - 0.008, zt - 0.014, x + sx * R + 0.008, zt + 0.014, y - 0.004, 0.008, M_GALVANIZ, 0.001, ad="kova_kulak")


def kupa(x, y, z, k=0.85, rz=0.0):
    """Kucuk altin kupa (hafif donuk durur: rz): siyah plastik kaide, on yuzunde kazima satirli pirinc yazi plakasi, ayak, govde
    ve iki kulp."""
    M = _T(x, y, z) @ _R(rz, 'Z')
    parca(M, 0.0, 0.0, 0.0275 * k, 0.12 * k, 0.12 * k, 0.055 * k, M_PLASTIK_S, 0.004, ad="kupa_kaide")
    parca(M, 0.0, -0.0606 * k, 0.028 * k, 0.082 * k, 0.0022 * k, 0.034 * k, M_PIRINC, 0.0006, ad="kupa_plaka")
    for gen, dz in ((0.056, 0.0085), (0.040, 0.0), (0.050, -0.0085)):          # plakadaki kazima yazi satirlari
        parca(M, 0.0, -0.0619 * k, (0.028 + dz) * k, gen * k, 0.0005, 0.0034 * k, M_MUREKKEP, ad="kupa_yazi")
    p = [(0.05, 0.0), (0.05, 0.012), (0.03, 0.02), (0.012, 0.04), (0.011, 0.09), (0.022, 0.10), (0.012, 0.11), (0.02, 0.125),
         (0.055, 0.15), (0.075, 0.20), (0.082, 0.26), (0.085, 0.29), (0.078, 0.29), (0.072, 0.22)]   # ici oyuk
    torna([(r * k, h * k) for r, h in p], x, y, z + 0.055 * k, M_ALTIN, 64, ad="kupa")
    for sx in (-1, 1):
        onceki = None
        for i in range(9):
            a = -math.pi / 2 + math.pi * i / 8
            pt = M @ Vector((sx * (0.082 + 0.045 * math.cos(a)) * k, 0.0, (0.055 + 0.225 + 0.045 * math.sin(a)) * k))
            if onceki is not None:
                cubuk(onceki, pt, 0.0065 * k, M_ALTIN, ad="kupa_kulp")
            onceki = pt


def klasor(M, kal, der, yuk, mat, rng, etiket=0):
    """Klasor (yerel: sirti x 0..kal, y = 0'da kameraya bakar; derinlik y 0..der; z 0..yuk). M ile dik, egik ya da yatik konur.
    Sirtinda sararmis, hafif yamuk yapistirilmis etiket (ustunde el yazisi gibi kisa murekkep cizgileri) ve parmak deligi."""
    parca(M, kal / 2.0, der / 2.0, yuk / 2.0, kal, der, yuk, mat, 0.003, ad="klasor")
    Me = M @ _T(kal / 2.0 + (rng.random() - 0.5) * kal * 0.08, -0.0006, yuk * (0.66 + 0.06 * rng.random())) \
        @ _R((rng.random() - 0.5) * 0.12, 'Y')
    eg, ey = kal * 0.68, yuk * (0.24 + 0.08 * rng.random())
    parca(Me, 0.0, 0.0, 0.0, eg, 0.0012, ey, M_ETIKET_ESKI[etiket % len(M_ETIKET_ESKI)], ad="klasor_etiket")
    murekkep = M_TUKENMEZ if rng.random() < 0.5 else M_MUREKKEP
    satir = 2 + int(rng.random() * 2.0)
    for j in range(satir):                                   # el yazisi: her satir birkac kisa, hafif egik cizgi
        zs = ey * (0.30 - 0.60 * (j + 0.5) / satir)
        u = -eg * 0.40
        while u < eg * (0.10 + 0.28 * rng.random()):
            ln = eg * (0.10 + 0.16 * rng.random())
            parca(Me @ _T(u + ln / 2.0, -0.0009, zs + (rng.random() - 0.5) * 0.002) @ _R((rng.random() - 0.5) * 0.5, 'Y'),
                  0.0, 0.0, 0.0, ln, 0.0006, 0.0022, murekkep, ad="klasor_yazi")
            u += ln + eg * 0.05
    parca_silindir(M @ _T(kal / 2.0, -0.0006, yuk * 0.19) @ _R(math.pi / 2.0, 'X'), kal * 0.17, 0.0012, M_DELIK, n=16, ad="klasor_delik")


def madalya_kutusu(M, w, d, h, mat, acik=False):
    """Eski madalya kutusu (yerel: taban merkezi baslangicta). Kapali: govde, kapak, onde pirinc klips. Acik: kapak arkaya
    dayanmis (ici saten), govdede kameraya egik kadife yatak ve ustunde eski bir madalya."""
    parca(M, 0.0, 0.0, h * 0.3, w, d, h * 0.6, mat, 0.002, ad="madalya_kutu")
    if not acik:
        parca(M, 0.0, 0.0, h * 0.8 + 0.0004, w + 0.002, d + 0.002, h * 0.4, mat, 0.002, ad="madalya_kutu_kapak")
        parca(M, 0.0, -d / 2.0 - 0.0014, h * 0.58, w * 0.18, 0.002, h * 0.22, M_PIRINC, 0.0004, ad="madalya_kutu_klips")
        return
    Mi = M @ _T(0.0, 0.0, h * 0.62) @ _R(0.5, 'X')
    parca(Mi, 0.0, 0.0, 0.0, w * 0.88, d * 0.88, 0.005, M_KADIFE, 0.001, ad="madalya_kutu_yatak")
    parca_silindir(Mi @ _T(0.0, 0.0, 0.0045), w * 0.27, 0.004, M_ALTIN, n=40, ad="madalya_kutu_madalya", pah=0.0008)
    parca_silindir(Mi @ _T(0.0, 0.0, 0.0068), w * 0.19, 0.0012, M_PIRINC, n=40, ad="madalya_kutu_madalya_ic")
    Mk = M @ _T(0.0, d / 2.0, h * 0.6) @ _R(-0.22, 'X')
    parca(Mk, 0.0, h * 0.2, d / 2.0, w + 0.002, h * 0.4, d + 0.002, mat, 0.002, ad="madalya_kutu_kapak")
    parca(Mk, 0.0, -0.0006, d / 2.0, w * 0.86, 0.0012, d * 0.86, M_SATEN, ad="madalya_kutu_saten")


def foto_cercevesi(x, y, z, w, h, rz):
    """Rafta duran kucuk cerceveli fotograf: arkaya yaslanmis ahsap cerceve, paspartu, sepya fotograf (ufuk, iki kisi ve bir motor
    silueti: uzaktan okunan lekeler), arkasinda ayak."""
    M = _T(x, y, z) @ _R(rz, 'Z') @ _R(-0.20, 'X')
    parca(M, 0.0, 0.0, h / 2.0, w, 0.012, h, M_FOTO_CERCEVE, 0.003, ad="foto_cerceve")
    parca(M, 0.0, -0.0064, h / 2.0, w - 0.026, 0.001, h - 0.026, M_PASPARTU, ad="foto_paspartu")
    fw, fh = w - 0.050, h - 0.056
    parca(M, 0.0, -0.0071, h / 2.0, fw, 0.001, fh, M_FOTO[0], ad="foto")
    parca(M, 0.0, -0.0077, h / 2.0 + fh * 0.24, fw, 0.0006, fh * 0.52, M_FOTO[1], ad="foto_gok")
    for u, gen, boy in ((-0.26, 0.11, 0.42), (-0.10, 0.10, 0.36), (0.20, 0.34, 0.26)):   # iki kisi, bir motor
        parca(M, fw * u, -0.0082, h / 2.0 - fh * 0.5 + fh * (0.10 + boy / 2.0), fw * gen, 0.0005, fh * boy, M_FOTO[2], 0.0, ad="foto_siluet")
    cubuk(M @ Vector((0.0, 0.006, h * 0.72)), M @ Vector((0.0, 0.075, 0.004)), 0.003, M_PLASTIK_S, ad="foto_ayak", parca=8)


def radyo(x, y, z, rz):
    """Eski bakalit el radyosu: yuvarlak koseli govde, solda citali hoparlor izgarasi, sagda krem kadran ve kirmizi ibre, iki
    dugme, ustte tasima kayisi, egik teleskopik anten."""
    M = _T(x, y, z) @ _R(rz, 'Z')
    w, d, h = 0.22, 0.085, 0.14
    yo = -d / 2.0
    parca(M, 0.0, 0.0, h / 2.0, w, d, h, M_RADYO, 0.012, ad="radyo")
    parca(M, -0.045, yo - 0.0006, h * 0.5, 0.105, 0.002, 0.10, M_RADYO_IZGARA, ad="radyo_izgara")
    for i in range(7):
        parca(M, -0.045, yo - 0.0022, h * 0.5 - 0.042 + i * 0.014, 0.105, 0.0026, 0.0045, M_RADYO, 0.0008, ad="radyo_cita")
    parca(M, 0.058, yo - 0.0008, 0.096, 0.076, 0.002, 0.040, M_RADYO_KADRAN, 0.001, ad="radyo_kadran")
    for i in range(6):
        parca(M, 0.028 + i * 0.012, yo - 0.002, 0.104, 0.0012, 0.0006, 0.010, M_MUREKKEP, ad="radyo_kadran_cizgi")
    parca(M, 0.071, yo - 0.0022, 0.096, 0.0018, 0.0008, 0.034, M_KIRMIZI, ad="radyo_ibre")
    for u in (0.036, 0.082):
        parca_silindir(M @ _T(u, yo - 0.006, 0.040) @ _R(math.pi / 2.0, 'X'), 0.013, 0.012, M_PLASTIK_A, r2=0.011, n=24, ad="radyo_dugme")
    parca(M, 0.0, 0.0, h + 0.0015, 0.13, 0.022, 0.003, M_RADYO_IZGARA, 0.001, ad="radyo_kayis")
    cubuk(M @ Vector((0.085, 0.022, h - 0.004)), M @ Vector((0.185, 0.03, h + 0.135)), 0.0018, M_TEL, ad="radyo_anten", parca=8)
    kure(*(M @ Vector((0.185, 0.03, h + 0.135))), 0.0032, M_TEL, ad="radyo_anten_uc")


def kagit_yigini(x, y, z, adet, rng):
    """Ust uste, kenarlari tasan kagit desteleri (her biri birkac milimetre); ustune koli bandi rulosu birakilmis. Ust z doner."""
    renkler = (M_KAGIT, M_ETIKET_ESKI[0], M_PASPARTU, M_ETIKET_ESKI[1])
    zz = z
    for i in range(adet):
        kal = 0.003 + 0.004 * rng.random()
        M = _T(x + (rng.random() - 0.5) * 0.03, y + (rng.random() - 0.5) * 0.04, zz) @ _R((rng.random() - 0.5) * 0.36, 'Z')
        parca(M, 0.0, 0.0, kal / 2.0, 0.21, 0.297, kal, renkler[int(rng.random() * len(renkler)) % len(renkler)], ad="kagit_deste")
        zz += kal + 0.0003
    torna([(0.036, 0.0), (0.052, 0.0), (0.052, 0.048), (0.036, 0.048), (0.036, 0.0)], x + 0.035, y - 0.07, zz, M_KOLI_BANT, 40,
          ad="koli_bandi", kapak=False)
    return zz


# Solda: ust uste uc koli (farkli boyda, carpik dizili; en usttekinin agzi acik), duvara dayali supurge ve yaninda galvaniz kova
# (hepsi duvar dikdortgeninin solunda: panolara tasmaz)
KOLI = (SOL + 0.26, -0.30)
koli(KOLI[0], KOLI[1], ZEMIN, 0.44, 0.34, 0.30, 0.10, M_KARTON[0], kirmizi=True)
koli(KOLI[0] - 0.035, KOLI[1] + 0.01, ZEMIN + 0.3012, 0.33, 0.27, 0.20, -0.24, M_KARTON[1])
acik_koli(KOLI[0] + 0.045, KOLI[1] + 0.015, ZEMIN + 0.5024, 0.27, 0.21, 0.17, 0.30, M_KARTON[2])
supurge(SOL + 0.66, -0.24)
kova(SOL + 0.95, -0.17)
# Sagda: raf. Ust tabla daginik bir "ani kosesi": hafif donuk kupa, yaninda cerceveli fotograf, ust uste iki eski madalya kutusu
# (usttekinin kapagi acik), farkli renk ve kalinlikta klasorler (ikisi dik, biri onlara yaslanmis; etiketleri sararmis, el
# yazili). Orta katta carpik bir koli (ustunde kagit desteleri ve bant rulosu) ve eski bir radyo; alt katta buyuk koli. Kupanin yeri ayni (arayuz
# pariltisini oraya koyar: canli.json > kupa).
KUPA = (X(DW) + 0.30, -0.27)
ust = raf(X(DW) + 0.17, SOL + WM + 0.9, -0.50, DUVAR_Y - 0.03, (0.12, 0.48, 0.84))
kupa(KUPA[0], KUPA[1], ust, 0.85, 0.45)
foto_cercevesi(X(DW) + 0.445, -0.235, ust, 0.12, 0.165, -0.32)
madalya_kutusu(_T(X(DW) + 0.57, -0.37, ust) @ _R(0.20, 'Z'), 0.115, 0.115, 0.034, M_KUTU[1])
madalya_kutusu(_T(X(DW) + 0.565, -0.36, ust + 0.0345) @ _R(-0.28, 'Z'), 0.10, 0.10, 0.032, M_KUTU[0], acik=True)
_krng = random.Random(2611)
klasor(_T(X(DW) + 0.655, -0.40, ust), 0.076, 0.29, 0.32, M_KLASOR[0], _krng, 0)
klasor(_T(X(DW) + 0.734, -0.385, ust), 0.050, 0.28, 0.29, M_KLASOR[3], _krng, 1)
klasor(_T(X(DW) + 0.837, -0.395, ust) @ _R(-0.17, 'Y'), 0.062, 0.29, 0.31, M_KLASOR[2], _krng, 2)      # soldakilere yaslanmis
koli(X(DW) + 0.35, -0.27, ZEMIN + 0.48, 0.30, 0.27, 0.20, 0.16, M_KARTON[1])
kagit_yigini(X(DW) + 0.36, -0.285, ZEMIN + 0.48 + 0.2016, 8, _krng)          # kolinin ustunde (ust tablaya ~7 cm bosluk kalir)
radyo(X(DW) + 0.70, -0.30, ZEMIN + 0.48, -0.14)
koli(X(DW) + 0.47, -0.26, ZEMIN + 0.12, 0.46, 0.32, 0.26, -0.10, M_KARTON[2], kirmizi=True)


# ------------------------------------------------------------------ oduller: yakin plan kalitesinde gercek nesneler
# Odak gorunumunde (UiAlbum.cs) her odul ekranin ortasinda iri gosterilir (yakin_<id>.png): odullerin hepsi metre olcusunde,
# gercek nesneler gibi kurulur (duvar pikseli 2 mm; oduller okunsun diye gercekte oldugundan iri).
#  belge   - dort ayri gonyeli citadan profilli cerceve (dis yuvarlak, oluk, altin boncuk, cam yuvasi; damar yonu her citada
#            boyuna, koselerde ince gonye cizgisi). Stiller sirayla: ceviz, eskimis yaldiz (kenarlarda kirmizi astar), abanoz lake,
#            mese. 2 mm cam (Fresnel yansimali, hafif silme izi; golgeyi gecirir), 45 derece kesik kenarli paspartu (kesikte beyaz
#            oz), lifli krem kagit: baski cerceve, altin varak kabartma simge, "ORDER PLEASE" basligi, Latince satirlar (dilden
#            bagimsiz), imza ve tarih, kabartmali altin folyo muhur ve iki kurdele kuyrugu. Arkadaki tel civinin govdesinden gecer;
#            cerceve ustten hafif one egik ve bir tik yamuk asili.
#  plaket  - ogee frezeli ceviz pano (damar, gozenek, kenar asinmasi, vernik); fircalanmis pirinc plaka: cilali kabarik kenar,
#            kumlanmis zemin, ustunde yastik profilli kabartma simge (oyuklari antik karartmali); dort yassi basli yarikli vida;
#            altta kazinmis yazili isim levhasi.
#  madalya - torna profilli basilmis madalya (yukseltilmis kenar, boncuk dizisi, ust yayda kabartma harfler, altta defne dallari,
#            ortada kabartma simge; oyuklar koyu patinali; "ay" gumus, digerleri altin), kulp ve atlama halkasi; civinin
#            govdesinin ustunden sarkan, grogren dokulu, cizgili, hafif bombeli kumas kurdele (UV'li, kalinlikli).
# Bos yuva: civi ve panoda odulun izi (gunesten korunmus, biraz koyu ve doygun leke; kenari yumusak, ustunde toz cizgisi).


def _rng(anahtar):
    """Karta ozel sabit rastgele dizi (Python'un str hash'i her calismada degisir: crc32)."""
    return random.Random(zlib.crc32(str(anahtar).encode("utf-8")))


def _ao(nt, mesafe, yerel=False):
    ao = _d(nt, "ShaderNodeAmbientOcclusion", {"Distance": mesafe}, samples=8, only_local=yerel)
    return ao.outputs["AO"]


def _sivri(nt):
    return _d(nt, "ShaderNodeNewGeometry").outputs["Pointiness"]


def ahsap2(ad, koyu, acik, yon='z', puruz=0.42, cila=0.3, damar=1.0, asinma=0.6):
    """Gercekci ahsap: 'yon' boyunca uzun damar figuru, sik yillik halka cizgileri, gozenekler (koyu benek ve kabartma), sivri
    kenarlarda asinmis acik ton, oyuklarda kir (AO), vernik (coat). Nesne koordinati: dondurulen parcada doku da doner."""
    def kur(nt, b, col):
        k = hx(koyu)[:3]
        a = hx(acik)[:3]
        uz = {'x': (0.8, 22.0, 22.0), 'y': (22.0, 0.8, 22.0), 'z': (22.0, 22.0, 0.8)}[yon]
        v = _koord(nt, uz, rastgele=True)
        figur = _gurultu(nt, v, 0.9, 6.0, 0.62, 3.5)
        lif = _gurultu(nt, v, 9.0, 8.0, 0.7, 1.2)
        cizgi = _aralik(nt, lif, 0.46, 0.56, 0.0, 1.0)
        renk = _karistir(nt, _aralik(nt, figur, 0.3, 0.75, 0.0, 1.0), k, a)
        renk = _karistir(nt, _islem(nt, 'MULTIPLY', cizgi, 0.55 * damar), renk, _ton(k, 0.55))
        gz = _gurultu(nt, _koord(nt, tuple(c * 6.0 for c in uz), True), 6.0, 2.0, 0.5)
        gozenek = _aralik(nt, gz, 0.66, 0.74, 0.0, 1.0)
        renk = _karistir(nt, _islem(nt, 'MULTIPLY', gozenek, 0.5), renk, _ton(k, 0.4))
        kenar = _islem(nt, 'MULTIPLY', _aralik(nt, _sivri(nt), 0.52, 0.60, 0.0, asinma),
                       _aralik(nt, _gurultu(nt, v, 40.0, 3.0, 0.6), 0.35, 0.65, 0.2, 1.0))
        renk = _karistir(nt, kenar, renk, _ton(a, 1.25))
        oyuk = _aralik(nt, _ao(nt, 0.006), 0.3, 0.95, 0.6, 0.0)
        renk = _karistir(nt, oyuk, renk, _ton(k, 0.35))
        _bag(nt, renk, b.inputs["Base Color"])
        pz = _aralik(nt, cizgi, 0.0, 1.0, puruz, puruz + 0.15)
        pz = _islem(nt, 'ADD', pz, _islem(nt, 'MULTIPLY', kenar, 0.25))
        _bag(nt, pz, b.inputs["Roughness"])
        yuk = _islem(nt, 'SUBTRACT', _islem(nt, 'MULTIPLY', lif, 0.4), _islem(nt, 'MULTIPLY', gozenek, 0.8))
        _kabartma(nt, b, yuk, 0.18, 0.0008)
    m = dokulu(ad, koyu, puruz, kur, 0.5)
    p = m.node_tree.nodes.get("Principled BSDF")
    if p:
        girdi(p, ("Coat Weight", "Clearcoat"), cila)
        girdi(p, ("Coat Roughness", "Clearcoat Roughness"), 0.16)
    return m


def yaldiz_mal(ad, renk='#C9962F'):
    """Eskimis yaldiz: altin varak (ince ek yerleri, ton dalgasi), sivri kenarlarda varak asinmis ve altindan kirmizi astar (bol)
    gorunur, oyuklarda koyu kir. Asinan ve kirli yerde metal degil, mat."""
    def kur(nt, b, col):
        v = _koord(nt, rastgele=True)
        ton = _aralik(nt, _gurultu(nt, v, 25.0, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0)
        altin = _karistir(nt, ton, _ton(col, 0.82), _ton(col, 1.08))
        varak = _kenar_cizgi(nt, v, 60.0, 0.02)
        altin = _karistir(nt, _islem(nt, 'MULTIPLY', varak, 0.35), altin, _ton(col, 0.6))
        asin = _islem(nt, 'MULTIPLY', _aralik(nt, _sivri(nt), 0.52, 0.62, 0.0, 1.0),
                      _aralik(nt, _gurultu(nt, v, 30.0, 4.0, 0.65), 0.45, 0.62, 0.0, 1.0))
        renk_s = _karistir(nt, asin, altin, hx('#7A3322')[:3])
        oyuk = _aralik(nt, _ao(nt, 0.008), 0.35, 0.95, 0.75, 0.0)
        renk_s = _karistir(nt, oyuk, renk_s, (0.10, 0.07, 0.035))
        _bag(nt, renk_s, b.inputs["Base Color"])
        mat_ = _islem(nt, 'ADD', asin, oyuk)
        _bag(nt, _aralik(nt, mat_, 0.0, 1.0, 1.0, 0.0), b.inputs["Metallic"])
        _bag(nt, _aralik(nt, mat_, 0.0, 1.0, 0.26, 0.7), b.inputs["Roughness"])
        _kabartma(nt, b, _islem(nt, 'ADD', _gurultu(nt, v, 300.0, 2.0, 0.5), varak), 0.12, 0.0004)
    return dokulu(ad, renk, 0.28, kur, 0.5)


def antik_metal(ad, renk, puruz=0.22, patina='#2A1A08', cukur=0.85, firca=False, kumlu=False):
    """Basilmis / dokulmus metal: kabartmanin oyuklari koyu patinali (AO; kabartmayi okutan asil sey), sivri kenarlar cilali ve
    acik, puruzlulukte el cilasi izleri (firca: x boyunca fircalanmis cizgiler; kumlu: kumlanmis mat zemin)."""
    def kur(nt, b, col):
        b.inputs["Metallic"].default_value = 1.0
        v = _koord(nt, rastgele=True)
        ton = _aralik(nt, _gurultu(nt, v, 8.0, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0)
        renk_s = _karistir(nt, ton, _ton(col, 0.88), _ton(col, 1.06))
        # u224: kumlu zemin duz bir yuzey: AO kumlama kabartmasiyla gurultulu cikiyor, gurultu giderici onu patina lekelerine
        # (granit gibi) ceviriyordu. Kumluda oyuk / patina yok; renk ve puruz yalniz ince, duzgun kumlama.
        oyuk = 0.0 if kumlu else _aralik(nt, _ao(nt, 0.004), 0.25, 0.92, cukur, 0.0)
        renk_s = _karistir(nt, oyuk, renk_s, hx(patina)[:3])
        kenar = _aralik(nt, _sivri(nt), 0.52, 0.60, 0.0, 0.5)
        renk_s = _karistir(nt, kenar, renk_s, _ton(col, 1.18))
        _bag(nt, renk_s, b.inputs["Base Color"])
        if firca:
            cizik = _gurultu(nt, _koord(nt, (3.0, 900.0, 900.0), True), 1.0, 2.0, 0.5)
        else:
            cizik = _gurultu(nt, _koord(nt, (1.0, 1.0, 1.0), True), 160.0, 3.0, 0.6)
        pz = _aralik(nt, cizik, 0.3, 0.7, puruz * (0.92 if kumlu else 0.7), puruz * (1.08 if kumlu else 1.4))
        pz = _islem(nt, 'ADD', pz, _islem(nt, 'MULTIPLY', oyuk, 0.45))
        pz = _islem(nt, 'SUBTRACT', pz, _islem(nt, 'MULTIPLY', kenar, 0.2))
        _bag(nt, pz, b.inputs["Roughness"])
        yuk = _islem(nt, 'MULTIPLY', cizik, 0.3)
        if kumlu:
            yuk = _islem(nt, 'ADD', yuk, _gurultu(nt, v, 900.0, 1.0, 0.5))
        _kabartma(nt, b, yuk, 0.06 if kumlu else 0.08, 0.0002)   # u222: kumlu 0.25 -> 0.06 (ince saten mat)
    return dokulu(ad, renk, puruz, kur, 0.5)


def kurdele_mal(ad, kenar, orta):
    """Madalya kurdelesi: grogren (enine siki kaburgali) kumas, UV'den cizgiler (kenar | ince orta | kenar | orta | kenar...),
    kumas parlamasi (sheen). UV: x enine 0-1, y boyuna (kurdele eni biriminde)."""
    def kur(nt, b, col):
        tc = _d(nt, "ShaderNodeTexCoord")
        ay = _d(nt, "ShaderNodeSeparateXYZ")
        _bag(nt, tc.outputs["UV"], ay.inputs[0])
        u, vv = ay.outputs["X"], ay.outputs["Y"]
        rp = _d(nt, "ShaderNodeValToRGB")
        cr = rp.color_ramp
        cr.interpolation = 'CONSTANT'
        dur = [(0.0, kenar), (0.045, orta), (0.075, kenar), (0.33, orta), (0.67, kenar), (0.925, orta), (0.955, kenar)]
        cr.elements[0].position = dur[0][0]
        cr.elements[0].color = hx(dur[0][1])
        cr.elements[1].position = dur[1][0]
        cr.elements[1].color = hx(dur[1][1])
        for p_, c_ in dur[2:]:
            e = cr.elements.new(p_)
            e.color = hx(c_)
        _bag(nt, u, rp.inputs["Fac"])
        kab = _islem(nt, 'SINE', _islem(nt, 'MULTIPLY', vv, 2.0 * math.pi * 130.0))
        ipl = _islem(nt, 'SINE', _islem(nt, 'MULTIPLY', u, 2.0 * math.pi * 90.0))
        renk_s = _karistir(nt, _aralik(nt, kab, -1.0, 1.0, 0.0, 0.16), rp.outputs["Color"], (0.0, 0.0, 0.0))
        _bag(nt, renk_s, b.inputs["Base Color"])
        _kabartma(nt, b, _islem(nt, 'ADD', _islem(nt, 'MULTIPLY', kab, 0.6), _islem(nt, 'MULTIPLY', ipl, 0.25)), 0.35, 0.0002)
    m = dokulu(ad, kenar, 0.55, kur, 0.35)
    p = m.node_tree.nodes.get("Principled BSDF")
    if p:
        girdi(p, ("Sheen Weight", "Sheen"), 0.8)
        girdi(p, ("Sheen Roughness",), 0.35)
    return m


def kagit_mal(ad, renk):
    """Kalin krem belge kagidi: lif dokusu (renk ve kabartma), seyrek pas lekeleri, paspartunun golgesinde hafif sararma."""
    def kur(nt, b, col):
        v = _koord(nt, rastgele=True)
        renk_s = _karistir(nt, _aralik(nt, _gurultu(nt, v, 6.0, 5.0, 0.6), 0.3, 0.7, 0.0, 1.0), _ton(col, 0.95), _ton(col, 1.03))
        lif = _gurultu(nt, _koord(nt, (1.0, 1.0, 1.0), True), 380.0, 4.0, 0.7, 1.5)
        renk_s = _karistir(nt, _aralik(nt, lif, 0.55, 0.8, 0.0, 0.08), renk_s, _ton(col, 0.86))
        lek = _aralik(nt, _gurultu(nt, v, 14.0, 3.0, 0.6), 0.70, 0.76, 0.0, 0.25)
        renk_s = _karistir(nt, lek, renk_s, hx('#B08A5A')[:3])
        renk_s = _karistir(nt, _aralik(nt, _ao(nt, 0.03), 0.5, 1.0, 0.25, 0.0), renk_s, _ton(col, 0.8))
        _bag(nt, renk_s, b.inputs["Base Color"])
        _kabartma(nt, b, lif, 0.10, 0.0003)
    m = dokulu(ad, renk, 0.85, kur, 0.35)
    p = m.node_tree.nodes.get("Principled BSDF")
    if p:
        girdi(p, ("Sheen Weight", "Sheen"), 0.3)
    return m


def paspartu_mal(ad, renk):
    """Mat paspartu kartonu: cok ince lif kabartmasi, hafif ton dalgasi."""
    def kur(nt, b, col):
        v = _koord(nt, rastgele=True)
        renk_s = _karistir(nt, _aralik(nt, _gurultu(nt, v, 40.0, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0), _ton(col, 0.95), _ton(col, 1.04))
        _bag(nt, renk_s, b.inputs["Base Color"])
        _kabartma(nt, b, _gurultu(nt, v, 500.0, 2.0, 0.6), 0.12, 0.0003)
    return dokulu(ad, renk, 0.92, kur, 0.3)


def cam_mal2():
    """Cerceve cami: saydam + Fresnel'e gore (IOR 1.52) yansima; silme izi ve parmak lekelerinde yansima biraz bulanik ve fazla.
    Golge isinlari saydam kisimdan gecer (cam kagidi karartmaz)."""
    m = yeni_malzeme("cam2")
    nt = m.node_tree
    try:
        for nd in list(nt.nodes):
            nt.nodes.remove(nd)
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        gl = nt.nodes.new("ShaderNodeBsdfGlossy")
        gl.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
        fr = nt.nodes.new("ShaderNodeFresnel")
        fr.inputs["IOR"].default_value = 1.52
        v = _koord(nt, rastgele=True)
        leke = _aralik(nt, _gurultu(nt, v, 9.0, 5.0, 0.65), 0.55, 0.75, 0.0, 1.0)
        _bag(nt, _aralik(nt, leke, 0.0, 1.0, 0.01, 0.12), gl.inputs["Roughness"])
        yans = _islem(nt, 'ADD', _islem(nt, 'MULTIPLY', fr.outputs["Fac"], 1.3), _islem(nt, 'MULTIPLY', leke, 0.025))
        yans.node.use_clamp = True
        mx = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(yans, mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(gl.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs["Surface"])
        try:
            m.blend_method = 'BLEND'
        except Exception:
            pass
    except Exception as e:
        yaz("cam2 malzemesi kurulamadi:", e)
    m.diffuse_color = (0.8, 0.85, 0.9, 0.2)
    return m


def iz_mal2(ad, renk, alfa):
    """Bos yuvadaki iz: odulun arkasinda gunesten korunmus pano (biraz koyu ve doygun). Saydam + koyu kahve dagitici karisimi:
    sahnenin isigiyla aydinlanir (lambanin altinda da pano gibi davranir, gri kagit gibi parlamaz)."""
    m = yeni_malzeme(ad)
    nt = m.node_tree
    try:
        for nd in list(nt.nodes):
            nt.nodes.remove(nd)
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        df = nt.nodes.new("ShaderNodeBsdfDiffuse")
        df.inputs[0].default_value = hx(renk)
        mx = nt.nodes.new("ShaderNodeMixShader")
        mx.inputs[0].default_value = alfa
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(df.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs["Surface"])
        try:
            m.blend_method = 'BLEND'
        except Exception:
            pass
    except Exception as e:
        yaz("iz malzemesi kurulamadi:", e)
    m.diffuse_color = (0.1, 0.06, 0.03, alfa)
    return m


# Odul malzemeleri
M_CAM2 = cam_mal2()
M_KAGIT2 = kagit_mal("kagit2", '#F1E7CC')
M_PAS_KREM = paspartu_mal("paspartu_krem", '#E8DFC9')
M_PAS_YESIL = paspartu_mal("paspartu_yesil", '#23392C')
M_PAS_LACI = paspartu_mal("paspartu_laci", '#1F2B45')
M_PAS_FILDISI = paspartu_mal("paspartu_fildisi", '#EFE9DA')
M_PASPARTU_IC = malzeme("paspartu_ic", '#F7F3EA', 0.9)          # 45 derece kesikte gorunen beyaz oz
M_CER_CEVIZ = (ahsap2("cer_ceviz_y", '#24140A', '#5E3B20', 'x', 0.40, 0.30), ahsap2("cer_ceviz_d", '#24140A', '#5E3B20', 'z', 0.40, 0.30))
M_CER_ABANOZ = (ahsap2("cer_abanoz_y", '#0B0908', '#231B16', 'x', 0.30, 0.75, 0.5, 0.8),
                ahsap2("cer_abanoz_d", '#0B0908', '#231B16', 'z', 0.30, 0.75, 0.5, 0.8))
M_CER_MESE = (ahsap2("cer_mese_y", '#7B5229', '#C29458', 'x', 0.45, 0.25), ahsap2("cer_mese_d", '#7B5229', '#C29458', 'z', 0.45, 0.25))
M_YALDIZ = yaldiz_mal("yaldiz", '#C9962F')
M_YALDIZ_K = yaldiz_mal("yaldiz_koyu", '#A87A24')
M_FOLYO = antik_metal("folyo", '#E2AE40', 0.22, '#5A3A0C', 0.55)
M_ALTIN_MUREKKEP = malzeme("altin_murekkep", '#B38A3A', 0.38, 0.75)
M_MUREKKEP2 = malzeme("murekkep2", '#1F1B18', 0.55)
M_MUHUR_K = [malzeme("muhur_kurdele_k", '#8C1D25', 0.42, 0.0, 0.0, parlak=0.9),
             malzeme("muhur_kurdele_l", '#1E3768', 0.42, 0.0, 0.0, parlak=0.9)]
M_CEVIZ_PANO = ahsap2("plaket_ceviz", '#321C0F', '#7E5130', 'z', 0.42, 0.32)
M_PIRINC_FIRCA = antik_metal("pirinc_firca", '#B98A35', 0.30, '#3A2608', 0.7, firca=True)
M_PIRINC_CILA = antik_metal("pirinc_cila", '#D6A642', 0.15, '#2E1C05', 0.95)
M_PIRINC_KUM = antik_metal("pirinc_kum", '#A27A30', 0.55, '#3A2608', 0.6, kumlu=True)
M_VIDA_PIRINC = antik_metal("vida_pirinc", '#C69A45', 0.22, '#2E1C05', 0.8)
M_KAZIMA = malzeme("kazima2", '#17100A', 0.7)
M_MADALYA_ALTIN = antik_metal("madalya_altin", '#D9A532', 0.17, '#3A2306', 0.95)
M_MADALYA_GUMUS = antik_metal("madalya_gumus", '#CDD0D4', 0.19, '#1C1F24', 0.95)
M_CIVI2 = antik_metal("civi2", '#80868E', 0.33, '#2A2622', 0.6)
M_IZ2 = iz_mal2("iz2", '#2B1A0D', 0.045)
# Cerceve stilleri (Faturalar sayfasindaki belgelere tablodaki sirayla)
CERCEVE_STIL = [
    dict(yatay=M_CER_CEVIZ[0], dikey=M_CER_CEVIZ[1], boncuk=M_FOLYO, paspartu=M_PAS_KREM, kurdele=0),
    dict(yatay=M_YALDIZ, dikey=M_YALDIZ, boncuk=M_YALDIZ_K, paspartu=M_PAS_YESIL, kurdele=0),
    dict(yatay=M_CER_ABANOZ[0], dikey=M_CER_ABANOZ[1], boncuk=M_FOLYO, paspartu=M_PAS_LACI, kurdele=1),
    dict(yatay=M_CER_MESE[0], dikey=M_CER_MESE[1], boncuk=M_FOLYO, paspartu=M_PAS_FILDISI, kurdele=1),
]
BELGE_SIRA = {}
for _od in T["odul"]:
    if _od["tur"] == "belge":
        BELGE_SIRA[_od["id"]] = len(BELGE_SIRA)


# ------------------------------------------------------------------ odul geometri yardimcilari
def yumusat(o, aci=32.0):
    """Yumusak golgeleme, 'aci'dan keskin kenarlar keskin kalir (Blender 4.1+: set_sharpness_by_angle; eskisinde auto smooth)."""
    me = o.data
    try:
        for p in me.polygons:
            p.use_smooth = True
    except Exception:
        pass
    try:
        me.set_sharpness_by_angle(angle=math.radians(aci))
    except Exception:
        try:
            me.use_auto_smooth = True
            me.auto_smooth_angle = math.radians(aci)
        except Exception:
            pass
    return o


def nesne_cok(ad, bm, mats):
    """Birden cok malzemeli nesne (yuzlerin material_index'i bm'de verilmis olmali)."""
    me = bpy.data.meshes.new(ad)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    return kaydet(bpy.data.objects.new(ad, me))


def profil_cerceve(x0, z0, x1, z1, y_arka, profil, mats, ad="cerceve", bosluk=0.00025):
    """Gonyeli dort citadan cerceve. Dis kenar dikdortgeni (x0, z0)-(x1, z1); profil [(d, h, mi)]: d dis kenardan ice, h arkadan
    (y_arka) kameraya dogru yukseklik, mi o noktadan baslayan seridin malzemesi. mats: (yatay citanin, dikey citanin malzeme
    listesi). Her cita ayri nesne (damar yonu), koselerde 'bosluk' kadar ince gonye araligi. Yuz yonleri elle dogru (disa)."""
    def kose(d):
        return [Vector((x0 + d, z0 + d)), Vector((x1 - d, z0 + d)), Vector((x1 - d, z1 - d)), Vector((x0 + d, z1 - d))]
    out = []
    for i in range(4):
        bm = bmesh.new()
        A, B = [], []
        for (d, h, mi) in profil:
            k = kose(d)
            a, b = k[i], k[(i + 1) % 4]
            yon = (b - a).normalized()
            a2, b2 = a + yon * bosluk, b - yon * bosluk
            A.append(bm.verts.new((a2.x, y_arka - h, a2.y)))
            B.append(bm.verts.new((b2.x, y_arka - h, b2.y)))
        for j in range(len(profil) - 1):
            try:
                f = bm.faces.new((A[j], B[j], B[j + 1], A[j + 1]))
                f.material_index = profil[j][2]
            except ValueError:
                pass
        out.append(yumusat(nesne_cok(ad, bm, mats[i % 2]), 32.0))
    return out


def profil_loft(kontur, y_arka, profil, mats, ad="loft", kapak=None, aci=32.0):
    """Kapali konturun (kontur(d) -> [(x, z)], saat yonunun tersine, her d'de ayni nokta sayisi) profil boyunca icine dogru
    cekilmesi: frezeli pano kenari, paspartu. kapak: son halkanin on yuzu (malzeme indisi) ya da None (delik kalir)."""
    bm = bmesh.new()
    hal = [[bm.verts.new((x, y_arka - h, z)) for x, z in kontur(d)] for (d, h, mi) in profil]
    n = len(hal[0])
    for j in range(len(hal) - 1):
        A, B = hal[j], hal[j + 1]
        for k in range(n):
            k2 = (k + 1) % n
            try:
                f = bm.faces.new((A[k], A[k2], B[k2], B[k]))
                f.material_index = profil[j][2]
            except ValueError:
                pass
    if kapak is not None:
        try:
            f = bm.faces.new(hal[-1])
            f.material_index = kapak
        except ValueError:
            pass
    return yumusat(nesne_cok(ad, bm, mats), aci)


def torna_y(profil, cx, cz, y_arka, mat, parca=96, ad="torna_y"):
    """Y ekseni (kameraya bakan) etrafinda dondurulmus profil [(r, h)]: h arkadan kameraya dogru; r = 0 olan uc merkez noktadir."""
    bm = bmesh.new()
    hal = []
    for (r_, h_) in profil:
        y = y_arka - h_
        if r_ <= 1e-7:
            hal.append([bm.verts.new((cx, y, cz))])
        else:
            hal.append([bm.verts.new((cx + r_ * math.cos(2 * math.pi * i / parca), y, cz + r_ * math.sin(2 * math.pi * i / parca)))
                        for i in range(parca)])
    for j in range(len(hal) - 1):
        A, B = hal[j], hal[j + 1]
        for i in range(parca):
            i2 = (i + 1) % parca
            try:
                if len(A) == 1 and len(B) == 1:
                    continue
                if len(A) == 1:
                    bm.faces.new((A[0], B[i], B[i2]))
                elif len(B) == 1:
                    bm.faces.new((A[i], B[0], A[i2]))
                else:
                    bm.faces.new((A[i], B[i], B[i2], A[i2]))
            except ValueError:
                pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return yumusat(nesne(ad, bm, mat), 30.0)


def simit(cx, cy, cz, R, r, mat, eksen='Y', parca=32, kesit=12, ad="simit"):
    """Simit (halka): eksen 'Y' kameraya bakan halka, 'X' yandan (kameradan ince dikey cizgi gibi gorunur)."""
    bm = bmesh.new()
    hal = []
    for i in range(parca):
        a = 2 * math.pi * i / parca
        hal.append([])
        for j in range(kesit):
            bb = 2 * math.pi * j / kesit
            rr, w = R + r * math.cos(bb), r * math.sin(bb)
            p, q = rr * math.cos(a), rr * math.sin(a)
            if eksen == 'X':
                v = (cx + w, cy + p, cz + q)
            elif eksen == 'Z':
                v = (cx + p, cy + q, cz + w)
            else:
                v = (cx + p, cy + w, cz + q)
            hal[-1].append(bm.verts.new(v))
    for i in range(parca):
        i2 = (i + 1) % parca
        for j in range(kesit):
            j2 = (j + 1) % kesit
            bm.faces.new((hal[i][j], hal[i2][j], hal[i2][j2], hal[i][j2]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return nesne(ad, bm, mat, True)


def tel_ciz(noktalar, r=0.0008):
    """Orgulu resim teli: noktalar arasinda ince celik tel, dirseklerde kure."""
    for a, b in zip(noktalar, noktalar[1:]):
        cubuk(tuple(a), tuple(b), r, M_TEL, ad="tel", parca=8)
    for p in noktalar[1:-1]:
        kure(p[0], p[1], p[2], r, M_TEL, ad="tel_dirsek")


def vida(x, z, y_yuzey, r, mat, rng):
    """Yassi (pan) basli yarikli vida: torna bas ve rastgele acida koyu yarik."""
    torna_y([(0.0, 0.30 * r), (0.72 * r, 0.30 * r), (0.90 * r, 0.25 * r), (r, 0.13 * r), (r, 0.0), (0.0, 0.0)], x, z, y_yuzey, mat, 32,
            ad="vida")
    prizma(donmus_dik(x, z, 1.35 * r, 0.16 * r, rng.random() * math.pi), y_yuzey - 0.30 * r - 0.00006, 0.00008, M_KAZIMA, ad="vida_yarik")


_FONT = {}


def font_al(tur):
    """Yazi tipi: 'serif' / 'italik' (sistemdeki Georgia / Times / DejaVu Serif), 'sans' (projenin Inter SemiBold'u); bulunamazsa
    Inter, o da yoksa Blender'in yerlesik yazisi (None)."""
    if tur in _FONT:
        return _FONT[tur]
    wf = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
    mac = "/System/Library/Fonts/Supplemental"
    dj = "/usr/share/fonts/truetype/dejavu"
    inter = os.path.join(kok, "Resources", "Fonts", "Inter-SemiBold.ttf")
    adaylar = {
        'serif': [os.path.join(wf, "georgiab.ttf"), os.path.join(wf, "georgia.ttf"), os.path.join(wf, "timesbd.ttf"),
                  os.path.join(mac, "Georgia Bold.ttf"), os.path.join(mac, "Georgia.ttf"), "/Library/Fonts/Georgia.ttf",
                  os.path.join(dj, "DejaVuSerif-Bold.ttf"), os.path.join(dj, "DejaVuSerif.ttf")],
        'italik': [os.path.join(wf, "georgiai.ttf"), os.path.join(wf, "timesi.ttf"), os.path.join(mac, "Georgia Italic.ttf"),
                   os.path.join(dj, "DejaVuSerif-Italic.ttf"), os.path.join(wf, "georgia.ttf"), os.path.join(dj, "DejaVuSerif.ttf")],
        'sans': [],
    }
    f = None
    for yol in adaylar.get(tur, []) + [inter]:
        try:
            if os.path.exists(yol):
                f = bpy.data.fonts.load(yol, check_existing=True)
                break
        except Exception as e:
            yaz("yazi tipi yuklenemedi:", yol, e)
    if f is None:
        yaz("yazi tipi bulunamadi (yerlesik yazi):", tur)
    _FONT[tur] = f
    return f


def yazi(metin, x, y_yuzey, z, boy, mat, kalinlik=0.00004, font=None, aci=0.0, en_genis=None, aralik=1.0, ad="yazi"):
    """Kameraya bakan yazi nesnesi (Blender metni): (x, z) ortasi, arkasi y_yuzey'de, 'kalinlik' kadar kabarik. boy: yazi tipi
    boyu (m). aci: yazinin kendi duzleminde donmesi (Y ekseni; madalyanin yay yazisinda). en_genis: daha genisse kucultulur."""
    cu = bpy.data.curves.new(ad, 'FONT')
    cu.body = metin
    if font is not None:
        cu.font = font
    cu.size = boy
    for ozellik, deger in (("align_x", 'CENTER'), ("align_y", 'CENTER'), ("space_character", aralik), ("resolution_u", 6)):
        try:
            setattr(cu, ozellik, deger)
        except Exception:
            pass
    cu.extrude = kalinlik / 2.0
    cu.materials.append(mat)
    o = kaydet(bpy.data.objects.new(ad, cu))
    o.location = (x, y_yuzey - kalinlik / 2.0, z)
    o.rotation_euler = (math.pi / 2.0, aci, 0.0)
    if en_genis:
        try:
            bpy.context.view_layer.update()
            gx = o.dimensions.x
            if gx > en_genis > 0:
                k = en_genis / gx
                o.scale = (k, k, 1.0)
        except Exception as e:
            yaz("yazi olculemedi:", metin, e)
    return o


def yay_yazi(metin, cx, cz, r, aci_orta, aci_adim, boy, y_yuzey, mat, kalinlik, font):
    """Madalyanin ust yayinda harf harf, soldan saga okunan kabartma yazi (harflerin ustu disa bakar)."""
    n = len(metin)
    for i, ch in enumerate(metin):
        if ch == ' ':
            continue
        t = math.radians(aci_orta + (n - 1) / 2.0 * aci_adim - i * aci_adim)
        yazi(ch, cx + r * math.cos(t), y_yuzey, cz + r * math.sin(t), boy, mat, kalinlik, font, aci=math.pi / 2.0 - t, ad="harf")


def defne(cx, cz, r, y_yuzey, mat, R):
    """Madalyanin alt yayinda iki defne dali: ince sap ve ikiser ikiser, disa ve ice acilan yastik profilli yapraklar."""
    for s in (-1, 1):
        sap = [(cx + r * math.cos(math.radians(270 + s * (8 + k * 14))), cz + r * math.sin(math.radians(270 + s * (8 + k * 14))))
               for k in range(7)]
        prizma(serit(sap, 0.012 * R), y_yuzey - 0.0005, 0.0005, mat, 0.0003, ad="defne_sap", parca=2)
        for i in range(6):
            th = math.radians(270 + s * (16 + i * 14))
            olc = 1.0 - 0.06 * i
            for dr, sap_aci in ((-0.045, -0.5), (0.045, 0.5)):
                rr = r + dr * R
                px_, pz_ = cx + rr * math.cos(th), cz + rr * math.sin(th)
                yaprak = th + s * math.pi / 2.0 + s * sap_aci
                prizma(daire(px_, pz_, 0.072 * R * olc, 14, 0.028 * R * olc, yaprak), y_yuzey - 0.0009, 0.0009, mat, 0.0007,
                       ad="defne", parca=3, yumusak=True)


def kurdele_serit(cx, w, zb, uc, ny, nz, mat, ad="kurdele"):
    """Civinin govdesinin (merkez y = ny, z = nz) ustunden arkadan one sarilip sarkan kurdele; alt kenari V (kenarlarda zb, ortada
    uc). Hafif bombeli (ortasi one), asagi dogru cok hafif dalgali ve one sarkan; UV: x enine 0-1, y boyuna (en biriminde).
    0,5 mm kalinlikli (Solidify)."""
    rs = 0.0029
    NU, NT = 20, 36
    us = [-1.0 + 2.0 * i / NU for i in range(NU + 1)]
    bm = bmesh.new()
    uvk = bm.loops.layers.uv.new("UVMap")
    uvd = {}
    satirlar = []
    en = 2.0 * w

    def zalt(u):
        return zb - (1.0 - abs(u)) * (zb - uc)

    sarim = [math.radians(150.0 - 150.0 * k / 8.0) for k in range(9)]       # 150 derece (arkada) -> 0 (onde)
    for k, f in enumerate(sarim):
        s_ = rs * (math.radians(150.0) - f)
        satir = []
        for u in us:
            v = bm.verts.new((cx + u * w * 0.9, ny - rs * math.cos(f), nz + rs * math.sin(f)))
            uvd[v] = ((u + 1.0) / 2.0, s_ / en)
            satir.append(v)
        satirlar.append(satir)
    s0 = rs * math.radians(150.0)
    for k in range(1, NT + 1):
        t = k / float(NT)
        satir = []
        for u in us:
            bombe = 0.0016 * (1.0 - u * u) * min(1.0, t * 6.0) + 0.0005 * math.sin(2 * math.pi * 1.3 * t + 1.7 * u) * t + 0.0009 * t
            z = nz + t * (zalt(u) - nz)
            v = bm.verts.new((cx + u * w * (0.9 + 0.1 * min(1.0, t * 4.0)), ny - rs - bombe, z))
            uvd[v] = ((u + 1.0) / 2.0, (s0 + t * (nz - zalt(0.0))) / en)
            satir.append(v)
        satirlar.append(satir)
    for a, b in zip(satirlar, satirlar[1:]):
        for i in range(NU):
            f = bm.faces.new((a[i], b[i], b[i + 1], a[i + 1]))
            for lp in f.loops:
                lp[uvk].uv = uvd[lp.vert]
    o = nesne(ad, bm, mat, True)
    try:
        sm = o.modifiers.new("kalinlik", 'SOLIDIFY')
        sm.thickness = 0.0005
        sm.offset = -1.0
        sm.use_even_offset = True
    except Exception as e:
        yaz("kurdele kalinligi verilemedi:", e)
    return o


def _don(parcalar, M):
    for p in parcalar:
        p.matrix_world = M @ p.matrix_world


def _y_donme(cx, cz, aci):
    """Kameraya bakan duzlemde (Y ekseni) (cx, cz) etrafinda donme matrisi."""
    return Matrix.Translation((cx, 0.0, cz)) @ Matrix.Rotation(aci, 4, 'Y') @ Matrix.Translation((-cx, 0.0, -cz))


# ------------------------------------------------------------------ simgeler (birim kare [-1, 1], u saga, v yukari)
class Simge:
    """Birim karedeki simge parcalarini dunyaya tasir; her parca bir onceki katmanin onune hafifce kabarir.
    pah: kalinliga gore pah orani; dilim > 2: yastik profilli (yuvarlak kenarli, yumusak golgeli) kabartma."""

    def __init__(self, cx, cz, yari, y_on, d, mat, pah=0.3, dilim=2):
        self.cx, self.cz, self.yari, self.y_on, self.d, self.mat = cx, cz, yari, y_on, d, mat
        self.pah, self.dilim = pah, dilim

    def W(self, pts):
        return [(self.cx + u * self.yari, self.cz + v * self.yari) for u, v in pts]

    def parca(self, pts, kat=1.0, mat=None, pah=None):
        d = self.d * kat
        return prizma(self.W(pts), self.y_on - d, d, mat or self.mat, pah=d * (self.pah if pah is None else pah), ad="simge",
                      yumusak=self.dilim > 2, parca=self.dilim)

    def halka(self, dis, ic, kat=1.0, mat=None):
        d = self.d * kat
        o = halka_prizma(self.W(dis), self.W(ic), self.y_on - d, d, mat or self.mat, pah=d * self.pah, ad="simge", parca=self.dilim)
        if self.dilim > 2:
            for p in o.data.polygons:
                p.use_smooth = True
        return o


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


def simge_ciz(ad, cx, cz, boy, y_on, mat, d=None, pah=0.3, parca=2):
    """boy: simgenin birim karesinin kenari (duvar pikseli). parca > 2: yastik profilli kabartma."""
    f = SIMGELER.get(ad)
    if f is None:
        yaz("bilinmeyen simge (yildiz cizildi):", ad)
        f = s_yildiz
    f(Simge(cx, cz, boy * S / 2, y_on, d if d is not None else 0.0035, mat, pah, parca))


# ------------------------------------------------------------------ oduller
def civi(cx, cz):
    """Panoya hafif asagi egik cakili tel civi: bombeli yuvarlak bas (kenari pahli) ve govde."""
    R = 4.2 * S
    torna_y([(0.0, 0.0019), (0.55 * R, 0.0018), (0.85 * R, 0.0014), (R, 0.0007), (R, 0.0), (0.0, 0.0)], cx, cz, -0.0098, M_CIVI2, 28,
            ad="civi_bas")
    cubuk((cx, -0.0099, cz), (cx, 0.004, cz - 0.003), 1.25 * S, M_CIVI2, ad="civi_govde")


def cerceve_profili():
    """Belge cercevesinin kesiti [(d, h, malzeme)]: dis kenar, 4 mm dis yuvarlak, duz, 7 mm oluk, duz, altin boncuk (malzeme 1),
    cam yuvasinin dudagi ve arkadaki lamba (cam, paspartu ve kagit buraya oturur). d dis kenardan ice, h arkadan one (m)."""
    p = [(0.0, 0.0, 0), (0.0, 0.016, 0)]
    for k in range(1, 6):
        a = math.radians(90.0 * k / 5)
        p.append((0.004 - 0.004 * math.cos(a), 0.016 + 0.004 * math.sin(a), 0))
    p.append((0.0062, 0.020, 0))
    for k in range(1, 8):
        a = math.radians(90.0 * k / 7)
        p.append((0.013 - 0.0068 * math.cos(a), 0.020 - 0.007 * math.sin(a), 0))
    p.append((0.0160, 0.013, 1))
    for k in range(1, 9):
        a = math.pi * k / 8
        p.append((0.0178 - 0.0018 * math.cos(a), 0.013 + 0.0018 * math.sin(a), 1 if k < 8 else 0))
    p += [(0.0200, 0.0125, 0), (0.0200, 0.0090, 0), (0.0185, 0.0090, 0), (0.0185, 0.0, 0)]
    return p


def plaket_profili():
    """Plaket panosunun ogee freze kesiti [(d, h, 0)]: dik kenar, ice bombeli oluk, disa bombeli yuvarlak, on yuz."""
    p = [(0.0, 0.0, 0), (0.0, 0.007, 0)]
    for k in range(1, 7):
        a = math.radians(90.0 * k / 6)
        p.append((0.005 * math.sin(a), 0.012 - 0.005 * math.cos(a), 0))
    p.append((0.0062, 0.012, 0))
    for k in range(1, 9):
        a = math.radians(90.0 * k / 8)
        p.append((0.0122 - 0.006 * math.cos(a), 0.012 + 0.006 * math.sin(a), 0))
    p.append((0.0135, 0.0182, 0))
    return p


CER_PROFIL = cerceve_profili()
PLAKET_PROFIL = plaket_profili()
CER_IC = 0.0188          # cam, paspartu ve kagidin cercevenin dis kenarindan iceri girdigi yer (lamba)
PASPARTU_PAY = 0.022     # paspartunun cercevenin gorus kenarindan pencereye eni


def belge_icerik(o, rng, wx0, wz0, wx1, wz1, yp, stil):
    """Kagidin paspartu penceresinde gorunen yuzu: baski cerceve, simge, baslik, satirlar, imza, muhur. yp: kagidin on yuzu."""
    W, H = wx1 - wx0, wz1 - wz0
    ccx = (wx0 + wx1) / 2.0
    ince = 0.00004
    for a, b, mat in ((0.011, 0.0122, M_ALTIN_MUREKKEP), (0.0148, 0.0153, M_MUREKKEP2)):
        halka_prizma(dik_halka(wx0 + a, wz0 + a, wx1 - a, wz1 - a), dik_halka(wx0 + b, wz0 + b, wx1 - b, wz1 - b), yp - ince, ince, mat,
                     ad="baski_cerceve")
    for kx, kz in ((wx0 + 0.0135, wz0 + 0.0135), (wx1 - 0.0135, wz0 + 0.0135), (wx1 - 0.0135, wz1 - 0.0135), (wx0 + 0.0135, wz1 - 0.0135)):
        prizma(donmus_dik(kx, kz, 0.0042, 0.0042, math.pi / 4), yp - 2 * ince, 2 * ince, M_ALTIN_MUREKKEP, ad="baski_kose")
    # altin varak simge (kabartma)
    simge_ciz(o["simge"], ccx, wz1 - 0.235 * H, 0.27 * W / S, yp, M_FOLYO, 0.0005, pah=0.8, parca=3)
    # baslik (oyunun adi: dilden bagimsiz) ve altinda susleme
    yazi("ORDER PLEASE", ccx, yp, wz1 - 0.445 * H, 0.072 * W, M_MUREKKEP2, ince, font_al("serif"), en_genis=0.74 * W, aralik=1.12,
         ad="baslik")
    zs = wz1 - 0.512 * H
    kutu(ccx - 0.17 * W, zs - 0.0004, ccx + 0.17 * W, zs + 0.0004, yp - ince, ince, M_ALTIN_MUREKKEP, ad="susleme")
    prizma(donmus_dik(ccx, zs, 0.006, 0.006, math.pi / 4), yp - 2 * ince, 2 * ince, M_ALTIN_MUREKKEP, ad="susleme")
    for i, satir in enumerate(("pro meritis singularibus", "in arte celeriter tradendi")):
        yazi(satir, ccx, yp, wz1 - (0.585 + 0.062 * i) * H, 0.050 * W, M_MUREKKEP2, ince, font_al("italik"), en_genis=0.62 * W, ad="satir")
    # imza: cizgi, ustunde murekkep kivrimi, altinda yil
    iz_z = wz0 + 0.155 * H
    ix0, ix1 = wx0 + 0.07 * W, wx0 + 0.42 * W
    kutu(ix0, iz_z - 0.0003, ix1, iz_z + 0.0003, yp - ince, ince, M_MUREKKEP2, ad="imza_cizgi")
    faz = rng.random() * 3.0
    nok = []
    for k in range(48):
        t = k / 47.0
        nok.append((ix0 + 0.02 * W + t * (ix1 - ix0 - 0.05 * W),
                    iz_z + 0.035 * H + 0.028 * H * math.sin(2 * math.pi * 1.3 * t + faz) * (1.0 - 0.6 * t)
                    + 0.010 * H * math.sin(2 * math.pi * 4.6 * t)))
    prizma(serit(nok, 0.0010), yp - ince, ince, M_MUREKKEP2, ad="imza")
    yazi("MMXXVI", (ix0 + ix1) / 2.0, yp, iz_z - 0.032 * H, 0.030 * W, M_MUREKKEP2, ince, font_al("serif"), aralik=1.3, ad="yil")
    # altin folyo muhur: arkada iki kurdele kuyrugu (V kesik uclu), tirtikli disk, kabarik halka, boncuklar ve yildiz
    sx, sz = wx0 + 0.745 * W, wz0 + 0.205 * H
    Rm = 0.105 * W
    kmat = M_MUHUR_K[stil.get("kurdele", 0) % len(M_MUHUR_K)]
    for s in (-1, 1):
        dx, dz = math.sin(math.radians(s * 24.0)), -math.cos(math.radians(24.0))
        px_, pz_ = -dz, dx
        wd, L = 0.42 * Rm, 1.55 * Rm

        def P(u, v):
            return (sx + px_ * u + dx * v, sz + pz_ * u + dz * v)

        prizma([P(-wd / 2, 0.0), P(wd / 2, 0.0), P(wd / 2, L), P(0.0, L - 0.32 * wd), P(-wd / 2, L)], yp - 0.0003, 0.0003, kmat, 0.0001,
               ad="muhur_kurdele")
    prizma(yildiz_pts(sx, sz, Rm, 0.935 * Rm, 36), yp - 0.0009, 0.0006, M_FOLYO, 0.00022, ad="muhur", parca=2)
    halka_prizma(daire(sx, sz, 0.80 * Rm, 72), daire(sx, sz, 0.71 * Rm, 72), yp - 0.0013, 0.0004, M_FOLYO, 0.00015, ad="muhur_halka")
    for k in range(28):
        aa = 2 * math.pi * k / 28
        kure(sx + 0.62 * Rm * math.cos(aa), yp - 0.0009, sz + 0.62 * Rm * math.sin(aa), 0.028 * Rm, M_FOLYO, (1, 0.45, 1), ad="muhur_boncuk")
    simge_ciz("yildiz", sx, sz, 1.05 * Rm / S, yp - 0.0009, M_FOLYO, 0.0004, pah=0.8, parca=3)


def belge(o):
    """Cerceveli sertifika (bkz. bolum basi). Dis olculer eskisiyle ayni (bos yuvanin izi ve yazilar ona gore)."""
    x, y, g, h = o["x"], o["y"], o["g"], o["h"]
    rng = _rng(o["id"])
    stil = CERCEVE_STIL[BELGE_SIRA.get(o["id"], 0) % len(CERCEVE_STIL)]
    cx = X(x + g / 2)
    nz = Z(y + CIVI)
    fx0, fx1 = X(x + 12), X(x + g - 12)
    fz1, fz0 = Z(y + 52), Z(y + h - 8)
    yb = -0.004                                     # cercevenin arkasi panodan 4 mm onde (telde asili)
    n0 = len(GRUP[_grup])
    profil_cerceve(fx0, fz0, fx1, fz1, yb, CER_PROFIL, ((stil["yatay"], stil["boncuk"]), (stil["dikey"], stil["boncuk"])), ad="cerceve")
    ic, m = CER_IC, PASPARTU_PAY
    kutu(fx0 + ic, fz0 + ic, fx1 - ic, fz1 - ic, yb - 0.0088, 0.002, M_CAM2, ad="cam")
    profil_loft(lambda d: dik_halka(fx0 + d, fz0 + d, fx1 - d, fz1 - d), yb,
                [(ic, 0.0066, 0), (ic + m, 0.0066, 1), (ic + m + 0.0015, 0.0051, 1)], [stil["paspartu"], M_PASPARTU_IC], ad="paspartu")
    kutu(fx0 + ic, fz0 + ic, fx1 - ic, fz1 - ic, yb - 0.0051, 0.0004, M_KAGIT2, ad="kagit")
    w0 = ic + m + 0.0015
    belge_icerik(o, rng, fx0 + w0, fz0 + w0, fx1 - w0, fz1 - w0, yb - 0.0051, stil)
    # asis: alt arka kenarin etrafinda ustu one egik (tel cercevenin ust ceyreginden tutar), civinin etrafinda hafif yamuk
    egim = math.radians(1.1 + 0.8 * rng.random())
    yamuk = math.radians((rng.random() * 2.0 - 1.0) * 0.8)
    Mx = Matrix.Translation((cx, yb, fz0)) @ Matrix.Rotation(egim, 4, 'X') @ Matrix.Translation((-cx, -yb, -fz0))
    M = _y_donme(cx, nz, yamuk) @ Mx
    _don(GRUP[_grup][n0:], M)
    # civi ve tel: tel cercevenin arkasindaki iki halkadan civinin govdesinin ustune (yalniz civiyle cerceve arasi gorunur)
    civi(cx, nz)
    tepe = Vector((cx, -0.0062, nz + 0.0034))
    for sx in (-1, 1):
        uc = M @ Vector((cx + sx * (fx1 - fx0) * 0.30, yb + 0.0005, fz1 - 0.045))
        omuz = Vector((cx + sx * 0.007, -0.0060, nz + 0.0022))
        tel_ciz([uc, omuz, tepe])


def plaket(o):
    """Frezeli ceviz panoda pirinc plaket (bkz. bolum basi). Dis olculer eskisiyle ayni."""
    x, y, g, h = o["x"], o["y"], o["g"], o["h"]
    rng = _rng(o["id"])
    cx = X(x + g / 2)
    nz = Z(y + CIVI)
    civi(cx, nz)       # plaketin arkasinda kalir (bos haliyle ayni yerde)
    n0 = len(GRUP[_grup])
    bx0, bx1, bz1, bz0 = X(x + 15), X(x + g - 15), Z(y + 8), Z(y + h - 12)
    yb = -0.003
    r = 12 * S
    profil_loft(lambda d: yuvarlak_dikdortgen(bx0 + d, bz0 + d, bx1 - d, bz1 - d, max(r - d, 0.002), 8), yb, PLAKET_PROFIL,
                [M_CEVIZ_PANO], ad="plaket_zemin", kapak=0)
    yuz = yb - PLAKET_PROFIL[-1][1]
    # ana plaka: fircalanmis pirinc, cilali kabarik kenar, kumlanmis zemin, kabartma simge, dort vida
    p = 17 * S
    px0, px1, pz0, pz1 = bx0 + p, bx1 - p, bz0 + 46 * S, bz1 - p
    t = 0.0016
    prizma(yuvarlak_dikdortgen(px0, pz0, px1, pz1, 3 * S), yuz - t, t, M_PIRINC_FIRCA, 0.0005, ad="plaka")
    yf = yuz - t
    halka_prizma(dik_halka(px0 + 3 * S, pz0 + 3 * S, px1 - 3 * S, pz1 - 3 * S), dik_halka(px0 + 6 * S, pz0 + 6 * S, px1 - 6 * S, pz1 - 6 * S),
                 yf - 0.0008, 0.0008, M_PIRINC_CILA, 0.0003, ad="plaka_kenar")
    kutu(px0 + 6 * S, pz0 + 6 * S, px1 - 6 * S, pz1 - 6 * S, yf - 0.0001, 0.0001, M_PIRINC_KUM, ad="plaka_zemin")
    simge_ciz(o["simge"], cx, (pz0 + pz1) / 2 + 4 * S, 92, yf - 0.0001, M_PIRINC_CILA, 0.0035, pah=0.85, parca=4)
    for vx in (px0 + 12 * S, px1 - 12 * S):
        for vz in (pz0 + 12 * S, pz1 - 12 * S):
            vida(vx, vz, yf - 0.0001, 3.4 * S, M_VIDA_PIRINC, rng)
    # isim levhasi: kazinmis yazi, cizgi ve yil; iki vida
    lz1, lz0 = bz0 + 38 * S, bz0 + 12 * S
    lzm = (lz0 + lz1) / 2
    prizma(yuvarlak_dikdortgen(cx - 60 * S, lz0, cx + 60 * S, lz1, 3 * S), yuz - 0.0014, 0.0014, M_PIRINC_FIRCA, 0.0005, ad="isim_levha")
    yl = yuz - 0.0014
    yazi("ORDER PLEASE", cx, yl, lzm + 3.0 * S, 8.5 * S, M_KAZIMA, 0.00004, font_al("sans"), en_genis=92 * S, aralik=1.25, ad="kazima_yazi")
    kutu(cx - 34 * S, lzm - 3.6 * S, cx + 34 * S, lzm - 3.1 * S, yl - 0.00004, 0.00004, M_KAZIMA, ad="kazima")
    yazi("MMXXVI", cx, yl, lzm - 7.6 * S, 5.5 * S, M_KAZIMA, 0.00004, font_al("sans"), aralik=1.4, ad="kazima_yazi")
    for vx in (cx - 53 * S, cx + 53 * S):
        vida(vx, lzm, yl, 2.6 * S, M_VIDA_PIRINC, rng)
    _don(GRUP[_grup][n0:], _y_donme(cx, nz, math.radians((rng.random() * 2.0 - 1.0) * 0.45)))


def madalya(o):
    """Civiye asili kurdeleli madalya (bkz. bolum basi). Kurdelenin ve madalyanin yeri eskisiyle ayni."""
    x, y, g, h = o["x"], o["y"], o["g"], o["h"]
    rng = _rng(o["id"])
    cx = X(x + g / 2)
    nz = Z(y + CIVI)
    civi(cx, nz)
    n0 = len(GRUP[_grup])
    kenar, orta = KURDELE.get(o["simge"], ('#A3262B', '#F3EAD3'))
    w = 30 * S
    zb, uc = Z(y + 128), Z(y + 142)
    kurdele_serit(cx, w, zb, uc, -0.005, nz, kurdele_mal("kurdele_" + o["id"], kenar, orta))
    metal = M_MADALYA_GUMUS if o["simge"] == "ay" else M_MADALYA_ALTIN
    yb = -0.0045
    mz = Z(y + 200)
    R = 56 * S
    simit(cx, -0.0085, Z(y + 140), 4.0 * S, 0.9 * S, metal, eksen='X', ad="atlama_halkasi")
    simit(cx, yb - 0.0033, mz + R + 3.0 * S, 4.2 * S, 1.3 * S, metal, eksen='Y', ad="kulp")
    prof = [(0.0, 0.0034), (0.70, 0.0034), (0.79, 0.0034), (0.83, 0.0056), (0.86, 0.0063), (0.90, 0.0066), (0.94, 0.0063),
            (0.975, 0.0055), (1.0, 0.0042), (1.0, 0.0012), (0.985, 0.0), (0.0, 0.0)]
    torna_y([(rr * R, hh) for rr, hh in prof], cx, mz, yb, metal, 160, ad="madalya")
    yf = yb - 0.0034           # madalyanin alan (zemin) yuzu
    for k in range(56):
        a = 2 * math.pi * k / 56
        kure(cx + 0.755 * R * math.cos(a), yf, mz + 0.755 * R * math.sin(a), 0.017 * R, metal, (1, 0.55, 1), ad="boncuk")
    yay_yazi("ORDER PLEASE", cx, mz, 0.655 * R, 90.0, 9.6, 0.10 * R, yf, metal, 0.0007, font_al("serif"))
    defne(cx, mz, 0.655 * R, yf, metal, R)
    simge_ciz(o["simge"], cx, mz + 0.02 * R, 0.98 * R / S, yf, metal, 0.0026, pah=0.85, parca=4)
    _don(GRUP[_grup][n0:], _y_donme(cx, nz, math.radians((rng.random() * 2.0 - 1.0) * 1.2)))


TURLER = dict(belge=belge, plaket=plaket, madalya=madalya)


# ------------------------------------------------------------------ izler (bos civi ve soluk iz)
def iz_sekli(pts, ad, toz_ust=True, katlar=5):
    """Panoda odulun ardinda kalan iz: gunesten korunmus pano biraz koyu ve doygun. Ust uste 'katlar' kat cok saydam koyu kahve
    leke (her kat biraz kucuk: kenar yumusak), istenirse ust kenarinda ince toz cizgisi. Golge birakmaz."""
    c = Vector((sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)))
    yari = min(max(abs(p[0] - c.x) for p in pts), max(abs(p[1] - c.y) for p in pts))
    for kat in range(katlar):
        k = max(0.0, 1.0 - (kat * 1.8) * S / max(yari, 1e-4))
        sek = [tuple(c + (Vector(p) - c) * k) for p in pts]
        golgesiz(prizma(sek, -0.0006 - 0.0002 * kat, 0.0001, M_IZ2, ad=ad + "_ic"))
    if toz_ust:
        ust_z = max(p[1] for p in pts)
        xs = [p[0] for p in pts if abs(p[1] - ust_z) < 3 * S]
        if len(xs) >= 2:
            golgesiz(kutu(min(xs) + 2 * S, ust_z - 0.6 * S, max(xs) - 2 * S, ust_z + 1.2 * S, -0.0018, 0.0002, M_TOZ, ad=ad + "_toz"))


def iz(o):
    x, y, g, h, tur = o["x"], o["y"], o["g"], o["h"], o["tur"]
    cx = X(x + g / 2)
    civi(cx, Z(y + CIVI))
    if tur == "belge":
        iz_sekli(dik_halka(X(x + 12), Z(y + h - 8), X(x + g - 12), Z(y + 52)), "iz")
        for sx in (X(x + 16), X(x + g - 16)):     # cercevenin alt koselerinin panoya surttugu yer
            golgesiz(prizma(daire(sx, Z(y + h - 9), 5 * S, 16, 2.2 * S), -0.0018, 0.0001, M_IZ2, ad="iz_surtunme"))
    elif tur == "plaket":
        iz_sekli(yuvarlak_dikdortgen(X(x + 15), Z(y + h - 12), X(x + g - 15), Z(y + 8), 12 * S, 8), "iz", False)
    else:
        w = 30 * S
        iz_sekli([(cx - w, Z(y + CIVI - 4)), (cx + w, Z(y + CIVI - 4)), (cx + w, Z(y + 128)), (cx, Z(y + 142)), (cx - w, Z(y + 128))],
                 "iz_kurdele", False)
        iz_sekli(daire(cx, Z(y + 200), 56 * S, 48), "iz_madalya", False)


def levha_ciz(lx, ly, lg, lh, bos):
    """Sayfa bonusu: koyu zemin sahnede (plaka). Tamamlaninca ustune fircalanmis pirinc levha (kazinmis kenar cizgisi, iki yassi
    basli vida) vidalanir; bossa yalniz vida delikleri ve soluk iz."""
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
    prizma(yuvarlak_dikdortgen(x0, z0, x1, z1, 3 * S), y_on - 0.004, 0.004, M_PIRINC_FIRCA, 0.0012, ad="levha")
    m = 4 * S
    halka_prizma(dik_halka(x0 + m, z0 + m, x1 - m, z1 - m), dik_halka(x0 + m + S * 1.2, z0 + m + S * 1.2, x1 - m - S * 1.2, z1 - m - S * 1.2),
                 y_on - 0.00405, 0.00005, M_KAZIMA, ad="kazima")
    rng = _rng("levha")
    for vx, vz_ in vidalar:
        vida(vx, vz_, y_on - 0.004, 3.2 * S, M_VIDA_PIRINC, rng)


# ------------------------------------------------------------------ oda: duvara ignelenmis eski takvim ve afis (yazi gerekir)
# Sahnenin simetrisini kirar: solda supurgeyle pano arasinda civiye asili yirtmali duvar takvimi (hafif yamuk; alt yapragi
# kalkik), sagda rafin ustundeki duvarda solmus, bantla tutturulmus bir "ORDER PLEASE" afisi. Ikisi de panolarin disinda,
# sivali duvarin yuzunde (DUVAR_Y); dilden bagimsiz (rakam ve oyunun adi).
grup("oda")


def duvar_takvimi(cx, cz, aci):
    M = _T(cx, DUVAR_Y, cz) @ _R(aci, 'Y')
    parca(M, 0.0, -0.0016, 0.0, 0.26, 0.003, 0.40, M_TAKVIM, 0.001, ad="takvim_karton")
    # ust yarida solmus resim: gok, gunes, tepe
    parca(M, 0.0, -0.0036, 0.105, 0.22, 0.001, 0.15, M_TAKVIM_RESIM[0], ad="takvim_resim")
    parca_silindir(M @ _T(0.045, -0.0044, 0.125) @ _R(math.pi / 2.0, 'X'), 0.028, 0.0006, M_TAKVIM_RESIM[1], n=32, ad="takvim_gunes")
    parca(M, 0.0, -0.0048, 0.052, 0.22, 0.0006, 0.044, M_TAKVIM_RESIM[2], ad="takvim_tepe")
    parca(M @ _T(-0.05, -0.0052, 0.074) @ _R(0.5, 'Y'), 0.0, 0.0, 0.0, 0.085, 0.0006, 0.05, M_TAKVIM_RESIM[2], ad="takvim_tepe")
    # yirtmali yapraklar: deste, ustte zimba seridi, buyuk kirmizi gun rakami, ay ve gun satirlari (cizgi)
    parca(M, 0.0, -0.0072, -0.085, 0.20, 0.008, 0.19, M_KAGIT, 0.0008, ad="takvim_deste")
    parca(M, 0.0, -0.0118, 0.002, 0.204, 0.0016, 0.018, M_KIRMIZI, 0.0005, ad="takvim_zimba")
    p = M @ Vector((0.0, 0.0, -0.082))
    yazi("17", p.x, DUVAR_Y - 0.0113, p.z, 0.105, M_KIRMIZI, 0.0003, font_al('sans'), aci, 0.15, ad="takvim_gun")
    for gen, w_ in ((0.09, -0.028), (0.12, -0.150), (0.07, -0.163)):
        parca(M, 0.0, -0.0114, w_, gen, 0.0005, 0.005, M_AFIS_KOYU, ad="takvim_satir")
    # alt yaprak kalkik (yarisindan asagisi one dogru kivrilmis)
    parca(M @ _T(0.0, -0.0116, -0.105) @ _R(-0.16, 'X'), 0.0, 0.0, -0.0375, 0.20, 0.0006, 0.075, M_KAGIT, ad="takvim_yaprak")
    # civi ve aski deligi
    c = M @ Vector((0.0, 0.0, 0.178))
    silindir(c.x, c.z, 0.0045, DUVAR_Y - 0.0075, 0.0075, M_VIDA, 0.0006, ad="takvim_civi", parca=14)


def duvar_afisi(cx, cz, aci):
    M = _T(cx, DUVAR_Y, cz) @ _R(aci, 'Y')
    w, h = 0.40, 0.56
    parca(M, 0.0, -0.0008, 0.0, w, 0.0012, h, M_AFIS, ad="afis")
    parca(M, 0.0, -0.0017, 0.195, w - 0.04, 0.0006, 0.115, M_AFIS_RENK, ad="afis_bant")
    p = M @ Vector((0.0, 0.0, 0.195))
    yazi("ORDER PLEASE", p.x, DUVAR_Y - 0.0021, p.z, 0.05, M_AFIS, 0.0002, font_al('sans'), aci, w - 0.09, ad="afis_baslik")
    # ortada koli resmi: govde, bant, golge cizgisi
    parca(M, 0.0, -0.0017, -0.035, 0.21, 0.0006, 0.17, M_AFIS_KRAFT, ad="afis_koli")
    parca(M, 0.0, -0.0022, -0.035, 0.034, 0.0005, 0.17, M_AFIS, ad="afis_koli_bant")
    parca(M, 0.0, -0.0022, 0.035, 0.21, 0.0005, 0.006, M_AFIS_KOYU, ad="afis_koli_kapak")
    parca(M, 0.0, -0.0017, -0.128, 0.26, 0.0006, 0.007, M_AFIS_KOYU, ad="afis_zemin")
    for gen, w_ in ((0.30, -0.178), (0.22, -0.202), (0.26, -0.226)):
        parca(M, -(0.30 - gen) / 2.0, -0.0017, w_, gen, 0.0005, 0.008, M_AFIS_KOYU, ad="afis_satir")
    # bantlar: ust iki kose ve sol alt (sag alt kose bantsiz: kagit oradan hafifce kalkik)
    for u, w_, a in ((-w / 2.0 + 0.008, h / 2.0 - 0.006, 0.75), (w / 2.0 - 0.008, h / 2.0 - 0.006, -0.75), (-w / 2.0 + 0.008, -h / 2.0 + 0.006, -0.75)):
        parca(M @ _T(u, -0.0022, w_) @ _R(a, 'Y'), 0.0, 0.0, 0.0, 0.06, 0.0005, 0.02, M_SELOBANT, ad="afis_selobant")
    parca(M @ _T(w / 2.0 - 0.05, -0.0016, -h / 2.0) @ _R(0.55, 'X'), 0.0, 0.0, 0.03, 0.10, 0.0012, 0.06, M_AFIS, ad="afis_kivrik")


duvar_takvimi(SOL + 0.88, 0.30, 0.035)
duvar_afisi(X(DW) + 0.55, 0.37, -0.045)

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


# ------------------------------------------------------------------ canlilik: yerler (canli.json) ve anahtarin kapali yamasi
# Arayuz (Scripts/UI/Arayuz/UiAlbumCanli.cs) sahnenin ustune hareketli katmanlar koyar; yerlerini bu dosyadan okur.
# canli.json > canli (hepsi sahne.png'de 0-1; x saga, y asagi; m: o derinlikte 1 metrenin resim genisligine orani):
#   anahtar  - isik anahtarinin govdesi (tiklanan yer)            tus   - anahtarin tusu
#   yama     - anahtar_kapali.png'nin sahnedeki dikdortgeni       tupler - floresan tuplerin dikdortgenleri (sayfa sirasiyla)
#   kupa     - raftaki kupanin govdesinde parlayan nokta          orumcek - yatay borunun altinda, orumcegin indigi nokta
#   fareSol, fareSag - supurgeligin dibinde farenin kostugu cizginin iki ucu (kovanin sagi, rafin solu)
# anahtar_kapali.png: sahnenin "yama" dikdortgeni, butun lambalar sonuk ve anahtarin tusu KAPALI konumdayken (sahne.png ile ayni
# kamera, cozunurluk ve isik; kenarlari saydama yumusar). Arayuz isik kapaliyken sahnenin ustune koyar.
ANAHTAR_PAY = 0.03          # yamanin govdenin cevresinde aldigi duvar (m; tusun golgesi icinde kalsin)
ANAHTAR_YUMUSAK = 5         # yamanin kenar yumusatmasi (sahne pikseli)


def sahne_uv(x, y, z):
    """Dunya noktasi -> sahne.png'de (u, v, m): 0-1 (x saga, y asagi) ve o derinlikte 1 m'nin resim genisligine orani."""
    f = DIST / (DIST + y)
    return (CAMX + (x - CAMX) * f - SOL) / WM, (UST - (CAMZ + (z - CAMZ) * f)) / HM, f / WM


def _kutu_uv(x0, z0, x1, z1, y):
    u0, v0, _m = sahne_uv(x0, y, z1)
    u1, v1, _m = sahne_uv(x1, y, z0)
    return dict(x0=round(u0, 5), y0=round(v0, 5), x1=round(u1, 5), y1=round(v1, 5))


def _nokta_uv(x, y, z):
    u, v, m = sahne_uv(x, y, z)
    return dict(x=round(u, 5), y=round(v, 5), m=round(m, 5))


def anahtar_kutusu():
    """Anahtar yamasinin sahne.png'deki dikdortgeni (sahne pikseli, sol ustten; tam piksel): (x0, y0, x1, y1)."""
    u0, v0, _m = sahne_uv(ANAHTAR_X - 0.05 - ANAHTAR_PAY, ANAHTAR_Y, ANAHTAR_Z[1] + ANAHTAR_PAY)
    u1, v1, _m = sahne_uv(ANAHTAR_X + 0.05 + ANAHTAR_PAY, ANAHTAR_Y, ANAHTAR_Z[0] - ANAHTAR_PAY)
    return (max(0, int(math.floor(u0 * SG))), max(0, int(math.floor(v0 * SY))),
            min(SG, int(math.ceil(u1 * SG))), min(SY, int(math.ceil(v1 * SY))))


def canli_yaz():
    """canli.json: arayuzun hareketli katmanlarinin tutundugu yerler (render gerekmez)."""
    ax0, ay0, ax1, ay1 = anahtar_kutusu()
    tupler = []
    for s_no, (m_, yt_) in sorted(LAMBALAR.items()):
        a = fl_nokta(m_, -(yt_ - 0.014), 0.0, FL_TUP_N)
        b = fl_nokta(m_, yt_ - 0.014, 0.0, FL_TUP_N)
        u0, v0, mm = sahne_uv(a[0], a[1], a[2])
        u1, v1, mm = sahne_uv(b[0], b[1], b[2])
        dv = FL_TUP_R * mm * SG / float(SY)
        tupler.append(dict(x0=round(u0, 5), y0=round(v0 - dv, 5), x1=round(u1, 5), y1=round(v1 + dv, 5)))
    veri = dict(canli=dict(
        anahtar=_kutu_uv(ANAHTAR_X - 0.05, ANAHTAR_Z[0], ANAHTAR_X + 0.05, ANAHTAR_Z[1], ANAHTAR_Y),
        tus=_kutu_uv(ANAHTAR_X - 0.015, ANAHTAR_TUS_Z[0], ANAHTAR_X + 0.015, ANAHTAR_TUS_Z[1], ANAHTAR_Y - 0.009),
        yama=dict(x0=round(ax0 / float(SG), 5), y0=round(ay0 / float(SY), 5), x1=round(ax1 / float(SG), 5), y1=round(ay1 / float(SY), 5)),
        tupler=tupler,
        kupa=_nokta_uv(KUPA[0] - 0.026, KUPA[1] - 0.06, ust + 0.262),
        orumcek=_nokta_uv(SOL + 0.50, BORU_Y, BORU_Z - 0.011),
        fareSol=_nokta_uv(SOL + 1.16, DUVAR_Y - 0.05, ZEMIN),
        fareSag=_nokta_uv(X(DW) + 0.10, DUVAR_Y - 0.05, ZEMIN),
    ))
    yol = os.path.join(CIKTI, "canli.json")
    with open(yol, "w", encoding="utf-8") as fh:
        json.dump(veri, fh, indent=1, sort_keys=True)
        fh.write("\n")
    yaz("yazildi canli.json")


def render_anahtar():
    """anahtar_kapali.png: sahne.png ile ayni kosullarda (butun lambalar sonuk), tus KAPALI konumdayken anahtarin cevresi."""
    import numpy as np
    x0, y0, x1, y1 = anahtar_kutusu()
    if x1 - x0 < 4 or y1 - y0 < 4:
        yaz("anahtar yamasi atlandi (sahnenin disinda)")
        return
    goster("sahne")
    lamba_yak(set())
    ANAHTAR_TUS["acik"].hide_render = True
    ANAHTAR_TUS["kapali"].hide_render = False
    r.film_transparent = False
    r.image_settings.color_mode = 'RGBA'
    r.resolution_x, r.resolution_y = SG, SY
    r.use_border = True
    r.use_crop_to_border = True
    r.border_min_x, r.border_max_x = (x0 + 0.01) / SG, (x1 + 0.01) / SG
    r.border_min_y, r.border_max_y = (SY - y1 + 0.01) / SY, (SY - y0 + 0.01) / SY
    sc.cycles.samples = int(AYAR["ornek_sahne"])
    yol = os.path.join(CIKTI, "anahtar_kapali.png")
    r.filepath = yol
    try:
        bpy.ops.render.render(write_still=True)
    finally:
        ANAHTAR_TUS["acik"].hide_render = False
        ANAHTAR_TUS["kapali"].hide_render = True
        r.use_border = False
    try:
        a = _oku(yol)
        h, w = a.shape[0], a.shape[1]
        cik = np.ones((h, w, 4), dtype=np.float32)
        cik[:, :, :3] = a[:, :, :3]
        yum = float(max(1, ANAHTAR_YUMUSAK))
        ix = np.arange(w, dtype=np.float32)
        iy = np.arange(h, dtype=np.float32)
        k = np.clip((np.minimum(np.minimum(ix, ix[::-1])[None, :], np.minimum(iy, iy[::-1])[:, None]) + 0.5) / yum, 0.0, 1.0)
        cik[:, :, 3] = k * k * (3.0 - 2.0 * k)
        _yaz_png(cik, yol)
    except Exception as e:
        yaz("UYARI: anahtar yamasi islenemedi (opak kirpinti olarak kaldi):", e)
    yaz("yazildi anahtar_kapali.png %dx%d" % (x1 - x0, y1 - y0))


# ------------------------------------------------------------------ yakin cekimler (odak gorunumu)
# Oyunda bir odule tiklayinca odul duvardaki yerinden ekranin ortasina ucar ve iri gosterilir (UiAlbum.cs > OdOdak). Duvardaki
# kirpinti orada bulanik kalacagi icin her odulun ayri, keskin bir yakin cekimi cizilir:
#  yakin_<id>.png         - yalniz odul (civi, tel / kurdele dahil; duvar, oda ve sahnenin isiklari yok), saydam zemin, kendi
#                           "studyo" isiklariyla (sol ustten anahtar, sagdan serin dolgu, tepeden kenar isigi; metal ve camda
#                           yalniz yansimada gorunen yumusak paneller). Kadraj tam olarak yuvanin dikdortgeni (x, y, g, h; duvardaki
#                           odul_<id>.png ile ayni oran ve ayni yer), kamera hafif sagdan ve yukaridan bakar (yakin_yaw, yakin_egim).
#                           Boyu yakin_boy (yukseklik).
#  parlama_<id>_<k>.png   - ayni kamerayla, yalniz yansimada gorunen ince capraz bir serit isik k. konumdayken cizilip yakin
#                           cekimden farki (isik_<sayfa>.png gibi: renk + alfa; yalniz parlayan yer). Arayuz bunlari sirayla
#                           acip kapatarak odulun ustunden bir parilti gezdirir. parlama_olcek kadar kucuk (yumusak isik).
# Kilitli odulun odak gorunumu ayni yakin cekimin koyu silueti (arayuz boyar): ayri render yok.
SAHNE_ISIKLARI = [ob for ob in bpy.data.objects if ob.type == 'LIGHT' or ob.name.startswith(("panel_", "cam_seridi"))]
YK = dict(kamera=None, isiklar=[], paneller=[], parlama=None)


def gizli_panel(ad, guc, renk=(1.0, 0.95, 0.88)):
    """Kameraya, dagilan isiga ve golgeye gorunmeyen; yalniz metalde ve camda yansiyan parlak panel (1 x 1, olcekle boyutlanir)."""
    me = bpy.data.meshes.new(ad)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    bm.to_mesh(me)
    bm.free()
    p = bpy.data.objects.new(ad, me)
    sc.collection.objects.link(p)
    m = bpy.data.materials.new(ad)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    for nd in list(nt.nodes):
        nt.nodes.remove(nd)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = (renk[0], renk[1], renk[2], 1.0)
    em.inputs[1].default_value = guc
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], out.inputs[0])
    me.materials.append(m)
    for ozellik in ("visible_camera", "visible_diffuse", "visible_shadow", "visible_transmission", "visible_volume_scatter"):
        try:
            setattr(p, ozellik, False)
        except Exception:
            pass
    p.hide_render = True
    return p


def yonlendir(o, hedef, eksen=None):
    """Duzlemin normalini (yerel +Z) hedefe cevirir; eksen verilirse yerel +Y o yone (duzlemde) yatar."""
    n = (Vector(hedef) - Vector(o.location)).normalized()
    if eksen is not None:
        ey = Vector(eksen) - n * Vector(eksen).dot(n)
        if ey.length > 1e-6:
            ey.normalize()
            ex = ey.cross(n)
            o.rotation_euler = Matrix((ex, ey, n)).transposed().to_euler()
            return
    o.rotation_euler = n.to_track_quat('Z', 'Y').to_euler()


def yakin_kur():
    """Yakin cekim kamerasi, isiklari ve yansima panelleri (bir kez; ilk yakin cekimde). Hepsi yalniz yakin cekimde gorunur."""
    if YK["kamera"] is not None:
        return
    kc = bpy.data.cameras.new("yakin_kamera")
    kc.type = 'PERSP'
    kc.sensor_fit = 'VERTICAL'
    kc.sensor_height = 24.0
    kc.clip_start = 0.05
    kc.clip_end = 20.0
    YK["kamera"] = bpy.data.objects.new("yakin_kamera", kc)
    sc.collection.objects.link(YK["kamera"])
    g = float(AYAR["yakin_isik"])
    for ad, enerji, boy, renk in (("yakin_anahtar", 40.0, 0.9, (1.0, 0.95, 0.88)), ("yakin_dolgu", 10.0, 1.6, (0.88, 0.94, 1.0)),
                                  ("yakin_tepe", 10.0, 0.5, (1.0, 0.97, 0.92))):
        o = alan(ad, enerji * g, boy, (0.0, -2.0, 0.0), (0.0, 0.0, 0.0), renk)
        o.hide_render = True
        YK["isiklar"].append(o)
    YK["paneller"] = [gizli_panel("yakin_softbox", 1.6), gizli_panel("yakin_serit", 2.2)]
    YK["parlama"] = gizli_panel("yakin_parlama", float(AYAR["parlama_guc"]), (1.0, 0.97, 0.9))


def yakin_yerlestir(od):
    """Kamerayi ve isiklari odule gore yerlestirir. Kadraj: yuvanin dikdortgeni (dikey olarak tam; yatay orandan). Doner:
    (hedef, kamera konumu, bakis yonu, sag, ust)."""
    x, y, g, h = od["x"], od["y"], od["g"], od["h"]
    C = Vector((X(x + g / 2.0), -0.02, Z(y + h / 2.0)))
    D = float(AYAR["yakin_uzaklik"])
    yw, pt = math.radians(float(AYAR["yakin_yaw"])), math.radians(float(AYAR["yakin_egim"]))
    yon = Vector((-math.sin(yw) * math.cos(pt), math.cos(yw) * math.cos(pt), -math.sin(pt)))
    P = C - yon * D
    kam = YK["kamera"]
    kam.location = P
    kam.rotation_euler = yon.to_track_quat('-Z', 'Y').to_euler()
    kam.data.lens = 24.0 * D / (h * S)
    sag = yon.cross(Vector((0.0, 0.0, 1.0))).normalized()
    ust = sag.cross(yon).normalized()
    yerler = (C - yon * 1.1 - sag * 0.9 + ust * 0.9,       # anahtar: sol ust onden
              C - yon * 1.3 + sag * 1.2 - ust * 0.15,      # dolgu: sagdan, serin
              C - yon * 0.15 + ust * 0.75)                 # tepe: ustten, kenarlari yalar
    for o, p in zip(YK["isiklar"], yerler):
        o.location = p
        yone(o, C)
    sb, sr = YK["paneller"]
    sb.location = C - yon * 1.2 + ust * 1.1
    sb.scale = (1.6, 0.9, 1.0)
    yonlendir(sb, C)
    sr.location = C - yon * 1.0 - sag * 1.3 + ust * 0.2
    sr.scale = (0.35, 1.8, 1.0)
    yonlendir(sr, C, ust)
    return C, P, yon, sag, ust


def _boyutla(dizi, h, w):
    """(H, W, n) -> (h, w, n): tam iki kat buyukse 2 x 2 ortalama, degilse en yakin komsu."""
    import numpy as np
    H, W = dizi.shape[0], dizi.shape[1]
    if (H, W) == (h, w):
        return dizi
    if H == 2 * h and W == 2 * w:
        return dizi.reshape(h, 2, w, 2, dizi.shape[2]).mean(axis=(1, 3))
    yi = np.clip(((np.arange(h) + 0.5) * H / h).astype(int), 0, H - 1)
    xi = np.clip(((np.arange(w) + 0.5) * W / w).astype(int), 0, W - 1)
    return dizi[yi][:, xi]


def parlama_katmani_yaz(yol, taban):
    """Parlama karesini (yol) yakin cekime (taban, tam boy) gore farka cevirir ve ayni dosyaya yazar: yalniz parlayan yer, renk +
    alfa (taban + alfa * (renk - taban) = parlayan). Kucuk farklar (render gurultusu) atilir; odulun disi saydam."""
    import numpy as np
    p = _oku(yol).astype(np.float32)
    h, w = p.shape[0], p.shape[1]
    tb = _boyutla(taban.astype(np.float32), h, w)
    if p.shape[2] < 4 or tb.shape[2] < 4:
        raise ValueError("alfa kanali yok")
    kapsama = np.clip(np.minimum(tb[:, :, 3], p[:, :, 3]), 0.0, 1.0)
    fark = np.maximum(p[:, :, :3] - tb[:, :, :3], 0.0)
    gerek = (fark / np.maximum(1.0 - tb[:, :, :3], 1e-3)).max(axis=2)
    esik = np.clip((gerek - 0.04) / 0.06, 0.0, 1.0)
    esik = esik * esik * (3.0 - 2.0 * esik)
    alfa = np.ceil(np.clip(gerek * 1.4, 0.0, 1.0) * 255.0 - 1e-4) / 255.0
    guvenli = np.maximum(alfa, 1.0 / 255.0)[:, :, None]
    cik = np.zeros((h, w, 4), dtype=np.float32)
    cik[:, :, :3] = np.clip(tb[:, :, :3] + fark / guvenli, 0.0, 1.0)
    cik[:, :, 3] = alfa * esik * kapsama
    cik[:, :, :3] *= (cik[:, :, 3:4] > 0.0)
    _yaz_png(cik, yol)
    yaz("  parlama: ortalama alfa %.3f, en buyuk %.2f" % (float(cik[:, :, 3].mean()), float(cik[:, :, 3].max())))


def render_yakin(od):
    """yakin_<id>.png ve parlama_<id>_<k>.png (bkz. bolum basi)."""
    yakin_kur()
    C, P, yon, sag, ust = yakin_yerlestir(od)
    ad = "odul_" + od["id"]
    for g_, nesneler in GRUP.items():
        for o in nesneler:
            o.hide_render = g_ != ad
            try:
                o.is_shadow_catcher = False
            except Exception:
                pass
    for o in SAHNE_ISIKLARI:
        o.hide_render = True
    for o in YK["isiklar"] + YK["paneller"]:
        o.hide_render = False
    YK["parlama"].hide_render = True
    sc.camera = YK["kamera"]
    r.use_border = False
    r.use_crop_to_border = False
    r.film_transparent = True
    r.image_settings.color_mode = 'RGBA'
    r.resolution_percentage = 100
    r.resolution_y = int(AYAR["yakin_boy"])
    r.resolution_x = max(16, int(round(r.resolution_y * od["g"] / float(od["h"]))))
    sc.cycles.samples = int(AYAR["ornek_yakin"])
    poz = AYAR.get("yakin_pozlama")
    sc.view_settings.exposure = float(AYAR["pozlama"] if poz is None else poz)
    yol = os.path.join(CIKTI, "yakin_%s.png" % od["id"])
    r.filepath = yol
    bpy.ops.render.render(write_still=True)
    mb = os.path.getsize(yol) / 1048576.0 if os.path.exists(yol) else 0.0
    yaz("yazildi yakin_%s.png %dx%d %.1f MB" % (od["id"], r.resolution_x, r.resolution_y, mb))
    n = max(0, int(AYAR["yakin_parlama"]))
    taban = None
    if n > 0:
        try:
            taban = _oku(yol)
        except Exception as e:
            yaz("UYARI: yakin cekim okunamadi, parlama yok:", e)
    if taban is not None:
        r.resolution_percentage = max(10, min(100, int(round(100 * float(AYAR["parlama_olcek"])))))
        sc.cycles.samples = int(AYAR["ornek_parlama"])
        serit_ = YK["parlama"]
        serit_.hide_render = False
        capraz = math.hypot(od["g"], od["h"]) * S
        serit_.scale = (0.10 * capraz, 3.0 * capraz, 1.0)
        aci = math.radians(35.0)
        eksen = sag * math.cos(aci) + ust * math.sin(aci)      # seridin boyu (capraz)
        dik = -sag * math.sin(aci) + ust * math.cos(aci)       # seridin gezdigi yon
        for k in range(n):
            s_ = 0.0 if n == 1 else -0.36 + 0.72 * k / (n - 1)
            # duz yuzeyde yansima kamerayla serit arasinin ortasinda gorunur: serit iki kat uzakta
            serit_.location = P - yon * 0.1 + dik * (2.0 * s_ * capraz)
            yonlendir(serit_, C, eksen)
            py = os.path.join(CIKTI, "parlama_%s_%d.png" % (od["id"], k))
            r.filepath = py
            bpy.ops.render.render(write_still=True)
            try:
                parlama_katmani_yaz(py, taban)
                yaz("yazildi", os.path.basename(py))
            except Exception as e:
                yaz("UYARI: parlama katmani islenemedi:", os.path.basename(py), e)
        serit_.hide_render = True
        r.resolution_percentage = 100
    for k in range(n if taban is not None else 0, 8):         # eski (artik cizilmeyen) parlama kareleri
        for f in ("parlama_%s_%d.png" % (od["id"], k), "parlama_%s_%d.png.meta" % (od["id"], k)):
            try:
                fy = os.path.join(CIKTI, f)
                if os.path.exists(fy):
                    os.remove(fy)
                    yaz("eski dosya silindi:", f)
            except Exception as e:
                yaz("silinemedi:", f, e)


os.makedirs(CIKTI, exist_ok=True)
if not SADECE or SADECE & {"sahne", "canli", "anahtar"}:
    canli_yaz()
if istendi("sahne"):
    render_sahne()
if istendi("sahne") or istendi("anahtar"):
    render_anahtar()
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
# Yakin cekimler en sonda (kendi kamerasi ve isiklariyla; sahnenin isiklari bu sirada kapali)
if AYAR.get("yakin_cek", True):
    for od in T["odul"]:
        if istendi("yakin") or istendi(od["id"]) or istendi("yakin_" + od["id"]):
            render_yakin(od)
    for o in SAHNE_ISIKLARI:
        o.hide_render = False
    sc.camera = ko
    sc.view_settings.exposure = float(AYAR["pozlama"])
r.use_border = False
r.resolution_percentage = 100
lamba_yak(None)

print("ODUL DUVARI BITTI %.0f sn -> %s" % (time.time() - _T0, CIKTI))
