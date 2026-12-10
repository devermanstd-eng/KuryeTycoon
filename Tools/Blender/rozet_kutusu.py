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
  yazilar.json             u199: sahnenin ustune bindirilecek yazilarin yeri / boyu / acisi (sahne.png ile birlikte yazilir).
  yazilar.json > canli     u210: arayuzun canlandirdigi noktalar (kahve: fincandaki kahvenin yuzeyi, ustunde buhar;
                           kurye_nokta: telefondaki haritada kuryenin yeri, nabiz). Yazilarla ayni izdusum (canli()); x, y
                           sahne.png'de 0-1, r genisligin orani.
  sahne.png                u190b: ayni kutu calisma masasinin uzerinde (yesil deri altlik, kenarlarda fincan, telefon, fatura,
                           kalem, bozuk paralar, siparis fisleri). Isik "Kurye Sirketini Kur" garajinin isigi (asagida
                           "Garajin isigi"): masa oradaki masa, yukaridan gorunuyor. Opak, 16:9
                           (yerlesim.json > sahne). Kutu cercevesi sahnede sahne.x0/y0/y1 dikdortgenine oturur; Unity panonun
                           tum alanina "cover" serer ve rozetleri ayni donusumle yerlestirir. Varsayilan calisma bunu da uretir.
Tema (u206): kutunun renkleri TEMALAR tablosundan: klasik (koyu ceviz, kirmizi kadife, pirinc), lacivert (bal mese, lacivert,
pirinc), zumrut (siyah lake, zumrut, altin), deri (kahve deri, krem suet, krom), kurye (mat antrasit, turuncu, siyah metal),
bordo (maun, sarap bordosu, eski pirinc), fildisi (fildisi lake, petrol mavisi, roze altin). Secim: cfg.json "kutu_tema" ya da
KURYE_KUTU_TEMA. Onizleme: KURYE_KUTU_ONIZLEME=1 (ya da cfg "onizleme": true) butun temalari 960 px, dusuk ornekle
~/FoxCourier/hud_icons_final/rozet_kutusu/onizleme/<tema>.png ve Tools/Blender/_onizleme/<tema>.png'ye cizer; oyunun dosyalari
(Resources/UI/RozetKutusu) degismez.
Ayar: ~/FoxCourier/hud_icons_final/rozet_kutusu/cfg.json (AYAR anahtarlari; ornek: {"kutu_isik": 1.2, "ornek_kutu": 64}).
Yalniz bir kismi: KURYE_HUD_SADECE=kutu (kutu+sahne) | sahne | rozetler | nesneler | <kod>,<kod> (virgulle).
Eksenler: x saga, z yukari, on -Y (kamera -Y'den +Y'ye bakar).

u192 (gercekci gorunum): butun malzemeler procedural (Cycles dugumleri, harici doku yok): cevizde damar / lif / gozenek ve
puruzsuz cila, kadifede sheen + yatik acida acik ton + ezik kadife lekeleri, pirinc / altinda fircalama (dairesel: anizotropik)
ve kenar asinmasi (Pointiness), rozetlerde emaye (portakal kabugu) + yuvarlak kenarli metal cerceve, seramik kupa (sir,
benek), kagit lifi, dokuma kumas, deri altlik. Masa esyalari gercek oranda (kupa, alti koseli kalem, telefon, A5 fatura,
gercek oranli paralar). Sahnede kutu kucultuldu (yerlesim.json > sahne): cevresinde Unity arayuzu icin masa payi kalir.

u196 (masa ve esyalar; kutu, rozetler ve nesneler ayni): tabla farkli en / boyda ceviz citalar + masa_ahsap (ince damar, yil
halkalari, cila, mikro cizik, parmak izi). Esyalar yeniden modellendi ve oyunda gorunen alana gore yerlestirildi (masa_ciz):
alcak fincan (koyu kahve, krema halkasi, C kulp, altinda kahve lekesi), telefon (gercek metinli kurye uygulamasi ekrani,
kendi isigiyla yanar, cam yansimasi), fatura (gercek metin, tablo, islak "ODENDI" muhuru, kat izi, kivrik kose), kalem,
tirtilli / kabartmali farkli boy bozuk paralar, siparis fisi. Metinler Blender FONT nesnesi (depodaki Inter). Duz (bevel'siz)
parcalar duz golgelenir (duz()): eski sahte yansimalarin (kahvedeki beyaz nokta, ekrandaki gri ucgen) nedeni buydu.
Kutunun dolgu isiklari isik baglamayla (4.0+) yalniz kutuyu aydinlatir: tablada / camda sutlu yansima kalmaz.
Cekmece bolmeleri: yerlesim.json > nesneler x'leri cekmecenin ic genisligine esit dagitildi (surum 2).

u199 (dil): telefon ekrani, fatura ve fisteki yazilar render'da yok; yerleri yazilar.json'a yazilir (sahne.png ile birlikte),
Unity oyunun diliyle bindirir (yaz(), yazilari_kaydet()). Esyalar uc pencere boyuna gore yeniden yerlesti (masa_ciz):
fis fincanin altinda, fatura kucuk ve dikey, kalem ve paralar ayri; bakir para ve kahve lekesi kalkti.

u202: telefon ekraninda grafikler (cubuk, halka, cizgi); fatura yatay ve gercek fatura duzeninde (firma blogu, no / tarih
kutusu, ince cizgili tablo, toplamlar, IBAN satiri, dipnot, QR benzeri kod, duzensiz kenarli islak muhur); bozuk paralarin
yaninda uc banknot (oyunun kendi tasarimi, guilloche benzeri procedural desen); kalemin ucu ince ve sivri.

u203: telefon ekrani sade (koyu kazanc karti + tek alan grafigi, bir siparis satiri, genis dugme); kutunun altindaki deri
sumen (kabarik kenar, dikis, asinma, temas golgesi) ve cekmece agzi (pirinc cita, kosebent, ayna plaka); banknotlar kutu
oyunu parasi tarzinda duz pastel kagit (bes deger, bes renk); bozuk paralar oyunun kendi tek metalli jetonlari ("OP" /
teslimat cantasi kabartmasi; rakam, yildiz, cift metal yok).

u210 (canli noktalar): kahvenin yuzeyi ve telefondaki bir nokta yazilar.json > canli'ya yazilir (canli()): UiRozetPanosu.cs
kahvenin ustune buhar, telefona nabiz bindirir (dosyada "canli" yoksa Unity bugunku yerlesimden hesaplanmis sabitleri kullanir).

Garajin isigi (sahne.png AYNI ODADA): rozet masasi "Kurye Sirketini Kur" sahnesindeki (kurulum_sahne.py) masanin yukaridan
gorunusudur; isik da oradaki isiktir. Eski, goz kararina kurulan duzen (kisilmis "Rk_lamba" + soldan "Rk_kapi" alan isigi +
"Rk_esya" dolgusu) kalkti. Yerine garajin isiklari ve isigi kesen / yansitan kabugu, masanin cercevesine tasinarak AYNEN kurulur
(oda_nokta, oda_isiklari, oda_kabugu): 1 birim = 6.5 cm (ODA_OLCEK; kurulum_sahne.py > RK_OLCEK), garajdaki sumenin ortasi
(-1.22, -0.36, 0.76 m) buradaki sumenin ortasina oturur; garaj (x, y, z) -> burada (X, Y, Z) = (x, -z, y) (saf donme: masanin
ustu kameraya, arka duvar resmin ustune bakar). Uzunluklar 1 / 0.065 ile buyudugu icin noktasal ve alan isiklarinin gucu
1 / 0.065^2 (~237) ile carpilir: masaya dusen aydinlik garajdakiyle ayni kalir (gunes ve gok birimden bagimsiz).
  garajda (m, W)                                              burada (birim; sumenin ortasi X = 0, Z ~ -0.13 iken)
  gunes     SUN 6.0, (1.0, 0.86, 0.66), 25 derece yukseklik,   ayni guc ve renk; gidis yonu (0.821, 0.423, 0.383): soldan
            25 derece azimut, sol duvardaki kapidan            saga, alcak, hafifce arka duvara (resmin ustune) dogru
  ampul     SPOT 40 W, 155 derece, (1.0, 0.80, 0.56),          9467 W, (1.08, -24.3, -9.2): masanin on kenarinin onunde,
            (-1.15, -0.95, 2.445), dik asagi                   1.69 m yukarida (kadrajin disinda), masaya dik
  masa      SPOT 5 W, 115 derece, (1.0, 0.78, 0.52),           1183 W, (-5.07, -3.61, 0.49): telefonla fincanin arasinin
  lambasi   (-1.550, -0.320, 1.099), yon (0.62, -0.42, -0.66)  34 cm ustunde (kadrajin solunda), saga / one / asagi bakar
  kapi      AREA 60 W, 4 x 2.2 m, (0.78, 0.88, 1.0),           14201 W, 61.5 x 33.8, (-41.2, -6.7, -33.1): solda, onde
            (-3.9, -2.5, 1.3) -> (0, -2, 1)                    (kapinin disinda), masa yuksekliginin biraz ustunde
  dolgu     AREA 25 W, 6 x 2.5 m, (1.0, 0.93, 0.84),           5917 W, 92.3 x 38.5, (34.2, -26.7, -126.9): cok onde
            (1.0, -8.6, 2.6) -> (0, 0, 1.2)                    (garaj kamerasinin oldugu taraf), yukarida
  gok       dunya (0.55, 0.72, 1.0) x 0.6                      ayni (odaya yalniz kapidan ve duvar yansimalariyla girer)
Kabuk (oda_kabugu): tavan, duvarlar (arka duvar 0.9 m geride: buradaki masa garajdakinden genis), sol duvarda kapi boslugu (y -4.6 .. -0.55, z 0 .. 2.35), kapi kasasi ve vasistas
citalari, arka duvarin boya kusagi; duz, mat malzemeler (resimde gorunmezler: yalniz isigi keser ve yansitirlar). Gunes masaya
GERCEKTEN duser mi? Evet: 25 derecelik isin masa ustunden (z 0.76) kapi duzlemine z = 0.76 + 0.515 (x + 3.6)'da varir; kapi
2.35 m oldugu icin x < -0.6 (masanin sag ~%15'i disinda her yer; rozet kadrajinin tamami) gunes alir. Kapi kasasi (z 1.95 - 2.0)
masaya x = -1.43 .. -1.23'te ~20 cm'lik dik bir golge seridi dusurur (burada X ~ -3.2 .. -0.2: kutunun sol yarisi); ustundeki
vasistastan gecen isik seridin sagini aydinlatir. Bisiklet ve mont gorunen bolgeyi golgelemez (isin ustlerinden gecer).
Garajda olup burada OLMAYANLAR: masa lambasinin kendisi, dizustu, kalemlik, fis mili, bisiklet (golgeleri yok); havadaki toz.
Gorunum donusumu ve pozlama da garajinki (AgX, 0.35; AYAR sahne_gorunum / sahne_pozlama); kutu.png ve simgeler eski duzeniyle
(Khronos PBR Neutral, kendi isiklari). Kutunun kendi dolgu isiklari (cekmece, dolgu, ust) sahne.png'de yalniz kutuyu aydinlatir
ve yalniz kutu golge dusurur (isik_bagla), kisilir (AYAR kutu_dolgu_sahne): rozet yuvalari ve cekmece gunes kasanin golgesine
girdiginde de okunur, ama ayri bir isik gibi durmaz. Ayar: oda_gunes, oda_gok, oda_kapi, oda_ampul, oda_masa_lambasi, oda_dolgu
(kurulum_sahne.py > AYAR'daki gunes, gok, kapi, ampul, masa_lambasi, dolgu ile AYNI tutulur).

Masa esyalari (ayni surum): kahve gercekci (ms_kupa: menisklu, cok koyu yuzey; kenarda duzensiz krema ve mikro kabarciklar;
sirli seramik, dudakta sir incelmesi ve damla izi); telefonda kurye navigasyon haritasi (ms_telefon: koyu sehir haritasi, rota,
kurye noktasi, varis ignesi, alt kart); siparis fisleri dort tane, dagilmis (fis_ciz, masa_ciz).
"""
import os, random, re, shutil

_kok = os.environ.get("KURYE_TYCOON_KOK", "")
_hud = os.path.join(_kok, "Tools", "Blender", "hud_simgeler.py") if _kok else "hud_simgeler.py"
HUD_SIMGE_KUTUPHANE = True
exec(open(_hud, encoding="utf-8").read())
OUT_DIR = os.path.join(os.path.expanduser("~"), "FoxCourier", "hud_icons_final", "rozet_kutusu")
CIKTI = os.path.join(_kok, "Resources", "UI", "RozetKutusu") if _kok else OUT_DIR
YERLESIM_YOLU = os.path.join(_kok, "Resources", "UI", "RozetKutusu", "yerlesim.json") if _kok else "yerlesim.json"

AYAR = dict(ornek_kutu=160, ornek_sahne=192, ornek_simge=96, simge_px=192, kutu_isik=1.0, lamba_isik=1.0, simge_isik=1.0,
            pozlama=0.2, sahne_pozlama=0.35, png_sikistirma=100,   # sahne_pozlama: garajla ayni (kurulum_sahne.py > pozlama)
            lens=50.0, sahne=6.0,
            # u196: ekran_isik telefon ekraninin parlakligi; cam_parlama ekrandaki capraz cam yansimasi (0: yok); esya_isik
            # sag alttaki esyalarin dolgu isigi (0: yok); isik_bagla kutunun dolgu isiklari yalniz kutuyu aydinlatsin (4.0+)
            ekran_isik=0.85, cam_parlama=0.3,   # u212: koyu harita ekraninda capraz yansima ekrani yikiyordu (1.0 -> 0.3), ekran biraz parlak
            esya_isik=1.0, isik_bagla=True,
            temas_golgesi=1.0,
            # sahne.png'nin isigi garajin isigi (dosya basi "Garajin isigi"). Degerler kurulum_sahne.py > AYAR ile AYNI
            # tutulur (orada degisirse burada da degistir): gunes (W/m2), gok (dunya), kapi / ampul / masa lambasi / dolgu
            # (W, garaj olcusunde; buradaki birime oda_isiklari cevirir). 0: o isik yok.
            oda_gunes=6.0, oda_gok=0.6, oda_kapi=60.0, oda_ampul=40.0, oda_masa_lambasi=5.0, oda_dolgu=25.0,
            # sahne_gorunum: sahne.png'nin gorunum donusumu (garajla ayni: AgX; yoksa Filmic, Standard). kutu_dolgu_sahne:
            # kutunun kendi dolgu isiklarinin (cekmece, dolgu, ust) sahne.png'deki carpani (kutu.png'de 1)
            sahne_gorunum='AgX', kutu_dolgu_sahne=0.5,
            # u206: kutu_tema kutunun renk temasi (TEMALAR; KURYE_KUTU_TEMA ortam degiskeni de olur). onizleme: butun temalari
            # kucuk ve dusuk ornekle cizer (KURYE_KUTU_ONIZLEME=1), oyunun dosyalarina dokunmaz
            kutu_tema='klasik', onizleme=False, onizleme_ornek=40, onizleme_en=960)   # u203: kutunun sumendeki yumusak temas golgesi (0: yok)

# Derinlikler (kamera -Y'de; buyuk y = uzak). Kadife tepsi yuzeyi y = 0.
Y_ON = -0.35          # govdenin on (ust) cercevesi
Y_KADIFE = 0.0        # tepsi kadifesi: yuvalar bu duzlemde
Y_ARKA = 1.6          # govdenin arkasi (gorunmez)
Y_CEK_UST = 0.35      # cekmece duvarlarinin ust kenari
Y_CEK_YUZEY = 0.95    # cekmece kadife tabani: nesneler bu duzlemde (u192: 1.15 -> 0.95, sig cekmece: bolmeler perspektifte
                      # disa kaciyor, nesneler bolmenin ortasinda durmuyordu)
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


# ------------------------------------------------------------------ malzemeler (u192: procedural, gercekci)
# Hepsi Cycles dugumleriyle, harici doku dosyasi yok. Blender 3.x / 4.x: girdi adlari iki surumde de denenir (set_in),
# kurulamayan dugum duz renge duser (log). Doku koordinati nesnenin kendi (Object) koordinati: boy dunya biriminde,
# nesne basina rastgele kayma (Object Info > Random) ayni malzemeli parcalar birbirinin kopyasi gibi durmasin.
def _yeni_mat(ad, renk):
    m = bpy.data.materials.new(ad)
    try:
        m.use_nodes = True
    except Exception:
        pass
    _MADE['materials'].append(m)
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    col = hx(PAL.get(renk, renk)) if isinstance(renk, str) else tuple(renk)
    b.inputs["Base Color"].default_value = (*col, 1)
    m.diffuse_color = (*col, 1)
    return m, nt, b, col


def _d(nt, tip, girdi=None, **oz):
    """Dugum: tip, girdi {ad/sira: deger}, oz (dugum ozellikleri: wave_type, operation...)."""
    n = nt.nodes.new(tip)
    for k, v in oz.items():
        try:
            setattr(n, k, v)
        except Exception:
            pass
    for k, v in (girdi or {}).items():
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


def _bsdf_bag(nt, b, cikis, adlar):
    for a in adlar:
        if a in b.inputs:
            return _bag(nt, cikis, b.inputs[a])
    return False


def _koord(nt, olcek=(1.0, 1.0, 1.0), don=(0.0, 0.0, 0.0), rastgele=True):
    """Object koordinati (+ nesne basina kayma), once dondur, sonra olcekle. Cikis: vektor soketi."""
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
    if any(abs(a) > 1e-6 for a in don):
        m1 = _d(nt, "ShaderNodeMapping", {"Rotation": don})
        _bag(nt, v, m1.inputs["Vector"])
        v = m1.outputs["Vector"]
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


def _islem(nt, op, a, b=None, b_deger=0.0):
    n = _d(nt, "ShaderNodeMath", operation=op)
    if isinstance(a, (int, float)):
        n.inputs[0].default_value = a
    else:
        _bag(nt, a, n.inputs[0])
    if b is not None and not isinstance(b, (int, float)):
        _bag(nt, b, n.inputs[1])
    else:
        n.inputs[1].default_value = b if isinstance(b, (int, float)) else b_deger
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
            giris.default_value = (*deger[:3], 1.0)
        else:
            _bag(nt, deger, giris)
    if isinstance(fac, (int, float)):
        ifac.default_value = fac
    else:
        _bag(nt, fac, ifac)
    return out


def _kabartma(nt, b, yukseklik, guc, mesafe=0.02, kaplama_da=False):
    bp = _d(nt, "ShaderNodeBump", {"Strength": guc, "Distance": mesafe})
    _bag(nt, yukseklik, bp.inputs["Height"])
    _bsdf_bag(nt, b, bp.outputs["Normal"], ("Normal",))
    if kaplama_da:
        _bsdf_bag(nt, b, bp.outputs["Normal"], ("Coat Normal", "Clearcoat Normal"))
    return bp


def _ton(col, k):
    return tuple(min(1.0, c * k) for c in col)


def _asinma(nt, b, col, puruz, guc=1.0):
    """Kenar asinmasi (Cycles Pointiness): keskin kenarlar parlatilmis ve acik, oyuklar koyu (kararma). Lekeli: gurultuyle."""
    g = _d(nt, "ShaderNodeNewGeometry")
    p = g.outputs["Pointiness"]
    v = _koord(nt, (1.0, 1.0, 1.0))
    leke = _aralik(nt, _gurultu(nt, v, 9.0, 3.0, 0.6), 0.35, 0.65, 0.3, 1.0)
    kenar = _islem(nt, 'MULTIPLY', _aralik(nt, p, 0.515, 0.60, 0.0, 1.0), leke)
    kenar = _islem(nt, 'MULTIPLY', kenar, guc)
    oyuk = _islem(nt, 'MULTIPLY', _aralik(nt, p, 0.40, 0.488, 0.55, 0.0), guc)
    return kenar, oyuk


# metal: pirinc / altin. firca: 'Y' / 'Z' (o eksen cevresinde dairesel fircalama: rozet yuzu, para) | 'X' (duz cizgi) | None
def metal(renk, puruz=0.28, firca='Y', asinma=1.0):
    k = ('metal', renk, puruz, firca, asinma)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Rk_metal", renk)
    b.inputs["Roughness"].default_value = puruz
    set_in(b, ("Metallic",), 1.0)
    try:
        v = _koord(nt, (1.0, 1.0, 1.0))
        # renk: hafif lekeli ton farki, kenarda parlak, oyukta kararmis
        renk_s = _karistir(nt, _aralik(nt, _gurultu(nt, v, 3.0, 4.0, 0.55), 0.3, 0.7, 0.0, 1.0), _ton(col, 0.86), _ton(col, 1.06))
        kenar, oyuk = _asinma(nt, b, col, puruz, asinma)
        renk_s = _karistir(nt, kenar, renk_s, _ton(col, 1.22))
        renk_s = _karistir(nt, oyuk, renk_s, _ton(col, 0.38))
        _bag(nt, renk_s, b.inputs["Base Color"])
        # fircalama izleri: bir eksende uzatilmis ince gurultu (puruzlulukta ve cok hafif kabartmada)
        if firca == 'X':
            cizgi = _gurultu(nt, _koord(nt, (0.6, 90.0, 90.0), rastgele=False), 1.0, 2.0, 0.6)
        else:
            cizgi = _gurultu(nt, _koord(nt, (140.0, 140.0, 140.0), rastgele=False), 1.0, 2.0, 0.6)
        pz = _aralik(nt, cizgi, 0.3, 0.7, puruz * 0.8, puruz * 1.25)
        pz = _islem(nt, 'SUBTRACT', pz, _islem(nt, 'MULTIPLY', kenar, puruz * 0.45))
        pz = _islem(nt, 'ADD', pz, _islem(nt, 'MULTIPLY', oyuk, 0.25))
        _bag(nt, pz, b.inputs["Roughness"])
        _kabartma(nt, b, cizgi, 0.04, 0.005)
        if firca in ('Y', 'Z'):
            set_in(b, ("Anisotropic",), 0.65)
            tg = _d(nt, "ShaderNodeTangent", direction_type='RADIAL', axis=firca)
            _bsdf_bag(nt, b, tg.outputs["Tangent"], ("Tangent",))
    except Exception as e:
        log("metal dokusu kurulamadi (duz):", e)
    _MATS[k] = m
    return m


def pirinc_plaka(renk='#B8913F'):
    """u190b: fiyat / levha plakasi. Tam metal ayna gibi lamba yansitiyordu; yari metal saten. u192: yatay fircalanmis,
    kenarlari asinmis pirinc (metalik 0.7, puruz 0.42: yansima dagilir, butun plakalar ayni tonda kalir)."""
    k = ('plaka', renk)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Rk_plaka", renk)
    b.inputs["Roughness"].default_value = 0.42
    set_in(b, ("Metallic",), 0.7)
    set_in(b, ("Specular IOR Level", "Specular"), 0.35)
    try:
        cizgi = _gurultu(nt, _koord(nt, (0.5, 110.0, 110.0), rastgele=False), 1.0, 2.0, 0.6)
        kenar, oyuk = _asinma(nt, b, col, 0.42, 0.8)
        v = _koord(nt, (1.0, 1.0, 1.0))
        renk_s = _karistir(nt, _aralik(nt, _gurultu(nt, v, 4.0, 3.0, 0.5), 0.3, 0.7, 0.0, 1.0), _ton(col, 0.9), _ton(col, 1.05))
        renk_s = _karistir(nt, kenar, renk_s, _ton(col, 1.2))
        renk_s = _karistir(nt, oyuk, renk_s, _ton(col, 0.45))
        _bag(nt, renk_s, b.inputs["Base Color"])
        pz = _aralik(nt, cizgi, 0.3, 0.7, 0.36, 0.5)
        pz = _islem(nt, 'SUBTRACT', pz, _islem(nt, 'MULTIPLY', kenar, 0.15))
        _bag(nt, pz, b.inputs["Roughness"])
        _kabartma(nt, b, cizgi, 0.05, 0.004)
    except Exception as e:
        log("plaka dokusu kurulamadi (duz):", e)
    _MATS[k] = m
    return m


def kadife(renk, puruz=0.92):
    """Kadife: sheen (lif parlamasi), dik bakista koyu / yatik acida acik ton (Layer Weight), ezik kadife lekeleri ve ince
    hav dokusu (kabartma)."""
    k = ('kadife', renk, puruz)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Rk_kadife", renk)
    b.inputs["Roughness"].default_value = puruz
    set_in(b, ("Specular IOR Level", "Specular"), 0.12)
    set_in(b, ("Sheen Weight", "Sheen"), 1.0)
    set_in(b, ("Sheen Roughness",), 0.32)
    # 4.x'te renk; 3.x'te sayi (set_in hatayi yutar). u206: kirmizi kadifede eski pembe parlama; baska renklerde kendi acik tonu
    if col[0] >= col[1] and col[0] >= col[2]:
        set_in(b, ("Sheen Tint",), (1.0, 0.70, 0.74, 1.0))
    else:
        en_ = max(col) or 1.0
        set_in(b, ("Sheen Tint",), (min(1.0, 0.45 + 0.55 * col[0] / en_), min(1.0, 0.45 + 0.55 * col[1] / en_), min(1.0, 0.45 + 0.55 * col[2] / en_), 1.0))
    try:
        v = _koord(nt, (1.0, 1.0, 1.0))
        ezik = _aralik(nt, _gurultu(nt, v, 2.6, 5.0, 0.62, 0.6), 0.3, 0.7, 0.0, 1.0)
        renk_s = _karistir(nt, ezik, _ton(col, 0.72), _ton(col, 1.12))
        lw = _d(nt, "ShaderNodeLayerWeight", {"Blend": 0.45})
        yatik = _islem(nt, 'MULTIPLY', lw.outputs["Facing"], 0.55)
        acik = (min(1.0, col[0] * 1.9 + 0.03), min(1.0, col[1] * 1.5 + 0.01), min(1.0, col[2] * 1.55 + 0.01))
        renk_s = _karistir(nt, yatik, renk_s, acik)
        _bag(nt, renk_s, b.inputs["Base Color"])
        hav = _gurultu(nt, v, 220.0, 1.0, 0.5)
        _kabartma(nt, b, _islem(nt, 'ADD', hav, _islem(nt, 'MULTIPLY', ezik, 0.4)), 0.10, 0.01)
    except Exception as e:
        log("kadife dokusu kurulamadi (duz):", e)
    _MATS[k] = m
    return m


def ahsap(koyu='#2E170C', acik='#5E3219', puruz=0.40, yon='X', olcek=1.0, cila=0.45):
    """Ceviz: duz kesim damar (uzatilmis halka dokusu, kemer desenleri), ince lif / gozenek cizgileri, tahta basina ton farki.
    Cila (coat) puruzsuz kalir, alttaki ahsap gozenekli (kabartma yalniz ahsapta). yon: damarin uzandigi yerel eksen."""
    k = ('ahsap', koyu, acik, puruz, yon, olcek, cila)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Rk_ahsap", koyu)
    b.inputs["Roughness"].default_value = puruz
    set_in(b, ("Coat Weight", "Clearcoat"), cila)
    set_in(b, ("Coat Roughness", "Clearcoat Roughness"), 0.07)
    don = {'X': (0.0, 0.0, 0.0), 'Z': (0.0, math.pi / 2, 0.0), 'Y': (0.0, 0.0, math.pi / 2)}.get(yon, (0.0, 0.0, 0.0))
    try:
        s = olcek
        v = _koord(nt, (0.10 * s, 1.0 * s, 1.0 * s), don)
        wv = _d(nt, "ShaderNodeTexWave", {"Scale": 1.6, "Distortion": 5.5, "Detail": 3.0, "Detail Scale": 1.4,
                                          "Detail Roughness": 0.6}, wave_type='RINGS', rings_direction='SPHERICAL', wave_profile='SAW')
        _bag(nt, v, wv.inputs["Vector"])
        halka = wv.outputs["Fac"]
        lifv = _koord(nt, (0.04 * s, 3.0 * s, 3.0 * s), don)
        lif = _gurultu(nt, lifv, 26.0, 4.0, 0.65)
        cr = _d(nt, "ShaderNodeValToRGB")
        el = cr.color_ramp.elements
        el[0].position, el[0].color = 0.0, (*hx(acik), 1)
        el[1].position, el[1].color = 0.78, (*_ton(hx(koyu), 1.15), 1)
        e2 = el.new(0.93)
        e2.color = (*_ton(hx(koyu), 0.7), 1)
        _bag(nt, halka, cr.inputs["Fac"])
        renk_s = _karistir(nt, _aralik(nt, lif, 0.35, 0.65, 0.0, 0.55), cr.outputs["Color"], _ton(hx(koyu), 0.6))
        tahta = _aralik(nt, _gurultu(nt, _koord(nt, (0.3 * s, 0.3 * s, 0.3 * s)), 1.0, 2.0, 0.5), 0.3, 0.7, 0.0, 1.0)
        renk_s = _karistir(nt, tahta, _karistir(nt, 1.0, renk_s, (0.85, 0.85, 0.85), 'MULTIPLY'), renk_s)
        _bag(nt, renk_s, b.inputs["Base Color"])
        pz = _aralik(nt, lif, 0.3, 0.7, puruz * 0.85, puruz * 1.3)
        _bag(nt, pz, b.inputs["Roughness"])
        yuk = _islem(nt, 'ADD', _islem(nt, 'MULTIPLY', halka, 0.5), lif)
        _kabartma(nt, b, yuk, 0.18, 0.01)
    except Exception as e:
        log("ahsap dokusu kurulamadi (duz renk):", e)
    _MATS[k] = m
    return m


def deri(renk, puruz=0.55):
    """Masa altligi derisi: hucreli tane (Voronoi) kabartmasi, hafif ton ve parlaklik farki."""
    k = ('deri', renk, puruz)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Rk_deri", renk)
    b.inputs["Roughness"].default_value = puruz
    set_in(b, ("Specular IOR Level", "Specular"), 0.4)
    set_in(b, ("Coat Weight", "Clearcoat"), 0.15)
    set_in(b, ("Coat Roughness", "Clearcoat Roughness"), 0.35)
    try:
        v = _koord(nt, (1.0, 1.0, 1.0))
        vr = _d(nt, "ShaderNodeTexVoronoi", {"Scale": 38.0, "Randomness": 1.0})
        _bag(nt, v, vr.inputs["Vector"])
        tane = vr.outputs["Distance"]
        ton = _aralik(nt, _gurultu(nt, v, 1.5, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0)
        renk_s = _karistir(nt, ton, _ton(col, 0.75), _ton(col, 1.15))
        renk_s = _karistir(nt, _aralik(nt, tane, 0.0, 0.5, 0.25, 0.0), renk_s, _ton(col, 0.6))
        _bag(nt, renk_s, b.inputs["Base Color"])
        _bag(nt, _aralik(nt, ton, 0.0, 1.0, puruz - 0.1, puruz + 0.1), b.inputs["Roughness"])
        _kabartma(nt, b, tane, 0.25, 0.01)
    except Exception as e:
        log("deri dokusu kurulamadi (duz):", e)
    _MATS[k] = m
    return m


def mine(renk, puruz=0.12, emit=0.0):
    """Emaye (yaka ignesi dolgusu): cam gibi parlak kaplama, hafif portakal kabugu dalgasi ve ton farki."""
    k = ('mine', renk, puruz, emit)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Rk_mine", renk)
    b.inputs["Roughness"].default_value = puruz
    set_in(b, ("Coat Weight", "Clearcoat"), 1.0)
    set_in(b, ("Coat Roughness", "Clearcoat Roughness"), 0.03)
    set_in(b, ("Specular IOR Level", "Specular"), 0.5)
    if emit > 0:
        set_in(b, ("Emission Color", "Emission"), (*col, 1))
        set_in(b, ("Emission Strength",), emit)
    try:
        v = _koord(nt, (1.0, 1.0, 1.0))
        renk_s = _karistir(nt, _aralik(nt, _gurultu(nt, v, 5.0, 3.0, 0.5), 0.3, 0.7, 0.0, 1.0), _ton(col, 0.9), _ton(col, 1.06))
        _bag(nt, renk_s, b.inputs["Base Color"])
        _kabartma(nt, b, _gurultu(nt, v, 26.0, 2.0, 0.5), 0.03, 0.01, kaplama_da=True)
    except Exception as e:
        log("mine dokusu kurulamadi (duz):", e)
    _MATS[k] = m
    return m


def seramik(renk, puruz=0.16, serit=None, benek=True, dudak=None, damla=None):
    """Sirli seramik (kupa): kalin, cam gibi sir (tam kaplama, cok puruzsuz; alttaki camur biraz mat), elde sirlanmis gibi
    hafif dalgali yuzey (yansimalar duz cizgi degil), ince koyu benekler (stoneware), istege bagli yatay renk seridi
    serit=(z0, z1, renk) yerel z'de. dudak=(z0, z1, renk): agiz kenarinda sirin inceldigi yer (alttaki camurun rengi
    cizgi halinde gorunur). damla=(aci, z0, z1, renk): icilen yerde dudaktan asagi inen soluk kahve izi (yerel z ekseni
    cevresinde 'aci' yonunde, z1'den z0'a dogru silinir)."""
    k = ('seramik', renk, puruz, serit, benek, dudak, damla)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Rk_seramik", renk)
    b.inputs["Roughness"].default_value = puruz
    set_in(b, ("Specular IOR Level", "Specular"), 0.5)
    set_in(b, ("Coat Weight", "Clearcoat"), 1.0)
    set_in(b, ("Coat Roughness", "Clearcoat Roughness"), 0.025)
    set_in(b, ("Coat IOR",), 1.5)
    try:
        v = _koord(nt, (1.0, 1.0, 1.0))
        renk_s = _karistir(nt, _aralik(nt, _gurultu(nt, v, 3.0, 3.0, 0.5), 0.3, 0.7, 0.0, 1.0), _ton(col, 0.93), _ton(col, 1.03))
        z = xs = ys = None
        if serit or dudak or damla:
            tc = _d(nt, "ShaderNodeTexCoord")
            ay = _d(nt, "ShaderNodeSeparateXYZ")
            _bag(nt, tc.outputs["Object"], ay.inputs["Vector"])
            xs, ys, z = ay.outputs["X"], ay.outputs["Y"], ay.outputs["Z"]
        if serit:
            maske = _islem(nt, 'MULTIPLY', _islem(nt, 'GREATER_THAN', z, serit[0]), _islem(nt, 'LESS_THAN', z, serit[1]))
            renk_s = _karistir(nt, maske, renk_s, hx(serit[2]))
        if benek:
            bn = _aralik(nt, _gurultu(nt, v, 70.0, 1.0, 0.5), 0.70, 0.76, 0.0, 0.55)
            renk_s = _karistir(nt, bn, renk_s, _ton(col, 0.35))
        if dudak:   # sir agiz kenarinda incelir: camurun rengi ince, duzensiz bir cizgi
            dm = _islem(nt, 'MULTIPLY', _aralik(nt, z, dudak[0], dudak[1], 0.0, 0.65), _aralik(nt, _gurultu(nt, v, 9.0, 2.0, 0.5), 0.3, 0.7, 0.55, 1.0))
            renk_s = _karistir(nt, dm, renk_s, hx(dudak[2]))
        if damla:   # aci yonundeki dar dilim (~ +-7 derece), asagi dogru silinen soluk iz
            ca, sa = math.cos(damla[0]), math.sin(damla[0])
            r = _islem(nt, 'SQRT', _islem(nt, 'ADD', _islem(nt, 'MULTIPLY', xs, xs), _islem(nt, 'MULTIPLY', ys, ys)))
            ic = _islem(nt, 'ADD', _islem(nt, 'MULTIPLY', xs, ca), _islem(nt, 'MULTIPLY', ys, sa))
            yan = _aralik(nt, _islem(nt, 'DIVIDE', ic, _islem(nt, 'MAXIMUM', r, 0.001)), 0.9925, 0.9995, 0.0, 1.0)
            dik = _islem(nt, 'POWER', _aralik(nt, z, damla[1], damla[2], 0.0, 1.0), 1.6)
            silik = _aralik(nt, _gurultu(nt, v, 16.0, 2.0, 0.6), 0.3, 0.7, 0.35, 1.0)
            dl = _islem(nt, 'MULTIPLY', _islem(nt, 'MULTIPLY', yan, dik), _islem(nt, 'MULTIPLY', silik, 0.6))
            renk_s = _karistir(nt, dl, renk_s, hx(damla[3]))
        _bag(nt, renk_s, b.inputs["Base Color"])
        _kabartma(nt, b, _gurultu(nt, v, 12.0, 2.0, 0.5), 0.02, 0.01)
        # sirin kendi dalgasi (elde sirlama: yansimalar hafifce egrilir); camurun kabartmasindan ayri, cok hafif
        try:
            bp = _d(nt, "ShaderNodeBump", {"Strength": 0.035, "Distance": 0.02})
            _bag(nt, _gurultu(nt, v, 4.5, 2.0, 0.5), bp.inputs["Height"])
            _bsdf_bag(nt, b, bp.outputs["Normal"], ("Coat Normal", "Clearcoat Normal"))
        except Exception:
            pass
    except Exception as e:
        log("seramik dokusu kurulamadi (duz):", e)
    _MATS[k] = m
    return m


def kagit(renk='#F4EFE2', puruz=0.82):
    """Kagit: lif gurultusu (ton + hafif kabartma), mat."""
    k = ('kagit', renk, puruz)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Rk_kagit", renk)
    b.inputs["Roughness"].default_value = puruz
    set_in(b, ("Specular IOR Level", "Specular"), 0.3)
    set_in(b, ("Sheen Weight", "Sheen"), 0.2)
    try:
        v = _koord(nt, (1.0, 1.0, 1.0))
        lif = _gurultu(nt, v, 90.0, 3.0, 0.6)
        renk_s = _karistir(nt, _aralik(nt, _gurultu(nt, v, 2.0, 3.0, 0.5), 0.3, 0.7, 0.0, 1.0), _ton(col, 0.93), col)
        renk_s = _karistir(nt, _aralik(nt, lif, 0.4, 0.7, 0.0, 0.25), renk_s, _ton(col, 0.85))
        _bag(nt, renk_s, b.inputs["Base Color"])
        _kabartma(nt, b, lif, 0.05, 0.005)
    except Exception as e:
        log("kagit dokusu kurulamadi (duz):", e)
    _MATS[k] = m
    return m


def plastik(renk, puruz=0.38, kaplama=0.0):
    """Plastik: hafif puruzlulukta ve tonda fark, ince doku (enjeksiyon kalibinin kumlamasi)."""
    k = ('plastik', renk, puruz, kaplama)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Rk_plastik", renk)
    b.inputs["Roughness"].default_value = puruz
    set_in(b, ("Specular IOR Level", "Specular"), 0.5)
    set_in(b, ("Coat Weight", "Clearcoat"), kaplama)
    set_in(b, ("Coat Roughness", "Clearcoat Roughness"), 0.1)
    try:
        v = _koord(nt, (1.0, 1.0, 1.0))
        g = _gurultu(nt, v, 6.0, 3.0, 0.5)
        _bag(nt, _karistir(nt, _aralik(nt, g, 0.3, 0.7, 0.0, 1.0), _ton(col, 0.92), _ton(col, 1.04)), b.inputs["Base Color"])
        _bag(nt, _aralik(nt, g, 0.3, 0.7, puruz * 0.85, puruz * 1.15), b.inputs["Roughness"])
        _kabartma(nt, b, _gurultu(nt, v, 160.0, 1.0, 0.5), 0.02, 0.004)
    except Exception as e:
        log("plastik dokusu kurulamadi (duz):", e)
    _MATS[k] = m
    return m


def kumas(renk, puruz=0.8):
    """Dokuma kumas (kurye cantasi, kayis): iki yonlu dalga carpimi orgu kabartmasi, hafif sheen."""
    k = ('kumas', renk, puruz)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Rk_kumas", renk)
    b.inputs["Roughness"].default_value = puruz
    set_in(b, ("Sheen Weight", "Sheen"), 0.5)
    set_in(b, ("Sheen Roughness",), 0.5)
    set_in(b, ("Specular IOR Level", "Specular"), 0.25)
    try:
        v = _koord(nt, (1.0, 1.0, 1.0), rastgele=False)
        w1 = _d(nt, "ShaderNodeTexWave", {"Scale": 55.0, "Distortion": 0.0}, wave_type='BANDS', bands_direction='X')
        w2 = _d(nt, "ShaderNodeTexWave", {"Scale": 55.0, "Distortion": 0.0}, wave_type='BANDS', bands_direction='Z')
        _bag(nt, v, w1.inputs["Vector"])
        _bag(nt, v, w2.inputs["Vector"])
        orgu = _islem(nt, 'MULTIPLY', w1.outputs["Fac"], w2.outputs["Fac"])
        ton = _aralik(nt, _gurultu(nt, _koord(nt, (1.0, 1.0, 1.0)), 4.0, 3.0, 0.5), 0.3, 0.7, 0.0, 1.0)
        renk_s = _karistir(nt, ton, _ton(col, 0.85), _ton(col, 1.05))
        renk_s = _karistir(nt, _islem(nt, 'MULTIPLY', orgu, 0.3), renk_s, _ton(col, 0.6))
        _bag(nt, renk_s, b.inputs["Base Color"])
        _kabartma(nt, b, orgu, 0.25, 0.006)
    except Exception as e:
        log("kumas dokusu kurulamadi (duz):", e)
    _MATS[k] = m
    return m


def ekran(renk='#0B1422', isik=0.0):
    """Telefon / tablet ekrani: siyah cam (cok parlak kaplama); isik > 0 ise ekran icerigi hafif yanar."""
    k = ('ekran', renk, isik)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Rk_ekran", renk)
    b.inputs["Roughness"].default_value = 0.25
    set_in(b, ("Specular IOR Level", "Specular"), 0.5)
    set_in(b, ("Coat Weight", "Clearcoat"), 1.0)
    set_in(b, ("Coat Roughness", "Clearcoat Roughness"), 0.02)
    if isik > 0:
        set_in(b, ("Emission Color", "Emission"), (*col, 1))
        set_in(b, ("Emission Strength",), isik)
    _MATS[k] = m
    return m


ALTIN = lambda: metal('#E8B84A', 0.24, 'Y')
ALTIN_K = lambda: metal('#A97C2A', 0.34, 'Y')
ALTIN_Z = lambda: metal('#E2B24A', 0.26, 'Z')       # para, simit (z ekseni cevresinde fircalanmis)
GUMUS = lambda: metal('#C9CED8', 0.22, 'X', 0.6)
KOMUR = lambda: mine('#1E2028', 0.2)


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
    prism(dis, 0.14, ALTIN_K(), loc=(0, 0.06, 0), bevel=0.04, seg=5)
    prism(olcekle(dis, 0.86), 0.10, mine(renk), loc=(0, -0.02, 0), bevel=0.02)
    ring_prism(dis, olcekle(dis, 0.86), 0.16, ALTIN(), loc=(0, -0.03, 0), bevel=0.045, seg=5)   # u192: yuvarlak kenarli cerceve
    ring_prism(olcekle(dis, 0.77), olcekle(dis, 0.735), 0.04, ALTIN(), loc=(0, -0.075, 0), bevel=0.012)


def rz_dakik_odeyici():
    """Dakik odeyici: mavi rozet, beyaz saat kadrani (12'yi gosteren akrep, 3'u gosteren yelkovan)."""
    pin_govde(daire(), '#2F6FD6')
    cyl(0.52, 0.08, mine('white', 0.14), (0, -0.10, 0), axis='Y', bevel=0.02)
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
    box((1.12, 0.06, 0.07), mine('cream', 0.14), (0, -0.13, -0.27), bevel=0.02)
    chain([(-0.30, -0.15, 0.44), (-0.15, -0.15, 0.54), (0.0, -0.15, 0.45), (0.15, -0.15, 0.54), (0.30, -0.15, 0.44)], 0.04, KOMUR())
    return (0.18, 0, 0)


def rz_kart_ustasi():
    """Kart ustasi: mor kalkan, yelpaze gibi acilmis uc oyun karti (ortadakinde kalp)."""
    pin_govde(kalkan(), '#7B4BD8')
    beyaz = mine('white', 0.14)
    kirmizi = mine('#C8202A', 0.12)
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
    kr = mine('#B98A52', 0.32)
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
    rb((0.80, 0.30, 0.80), mine('white', 0.1), (0, -0.12, 0), rot=(0, a, 0), r=0.12)
    nk = mine('#B0222A', 0.12)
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
    sph(0.075, mine('#C0101E', 0.04), (0, -0.22, -0.30), scale=(1, 0.6, 1))
    for x in (-0.32, 0.32):
        sph(0.05, mine('#1F5FD0', 0.04), (x, -0.21, -0.30), scale=(1, 0.6, 1))
    return (0.18, 0, 0)


def rz_altin_dokunus():
    """Altin dokunus: kirmizi rozet, kurdeleli altin paket ve pariltilar."""
    pin_govde(daire(), '#C8323A')
    rb((0.78, 0.36, 0.62), ALTIN(), (0, -0.14, -0.08), r=0.08)
    kr = mine('cream', 0.14)
    box((0.12, 0.39, 0.64), kr, (0, -0.14, -0.08), bevel=0.015)
    box((0.80, 0.39, 0.12), kr, (0, -0.14, -0.08), bevel=0.015)
    for sx in (-1, 1):
        torus(0.10, 0.035, kr, (0.10 * sx, -0.14, 0.30), axis='Y', rz=0.03)
    bz = mine('white', 0.1, 0.35)
    for x, z, s in ((0.50, 0.40, 0.15), (-0.50, 0.34, 0.11), (0.42, -0.50, 0.09)):
        prism(star_pts(s, s * 0.28, n=4), 0.05, bz, loc=(x, -0.14, z), bevel=0.01)
    return (0.18, 0, 0)


def rz_saglam_temel():
    """Saglam temel: arduvaz sekizgen, piramit gibi dizilmis tuglalar ve beton temel."""
    pin_govde(cokgen(1.0, 8, math.pi / 8), '#5B6B85')
    tg = mine('#B85A34', 0.42)
    box((1.04, 0.16, 0.10), mine('#A9AFB8', 0.45), (0, -0.12, -0.46), bevel=0.02)
    for z, xs in ((-0.30, (-0.38, 0.0, 0.38)), (-0.08, (-0.19, 0.19)), (0.14, (0.0,))):
        for x in xs:
            box((0.34, 0.16, 0.19), tg, (x, -0.12, z), bevel=0.025)
    return (0.18, 0, 0)


def rz_hizli_ogrenen():
    """Hizli ogrenen: gece mavisi rozet, altin simsek ve kucuk yildizlar."""
    pin_govde(daire(), '#22305E')
    simsek = [(0.10, 0.64), (-0.34, -0.02), (-0.03, -0.02), (-0.15, -0.64), (0.36, 0.10), (0.04, 0.10)]
    prism(simsek, 0.12, ALTIN(), loc=(0, -0.13, 0), bevel=0.03)
    kr = mine('cream', 0.12, 0.25)
    for x, z, s in ((-0.44, 0.38, 0.10), (0.46, 0.40, 0.08), (0.40, -0.42, 0.07)):
        prism(star_pts(s, s * 0.45), 0.05, kr, loc=(x, -0.12, z), bevel=0.01)
    return (0.18, 0, 0)


# ------------------------------------------------------------------ u192: ortak gercekci parcalar
def yuvarlak_dikdortgen(w, h, r, n=8):
    """XZ duzleminde w x h, kose yaricapi r olan dikdortgen (saat yonunun tersine)."""
    r = min(r, w / 2 - 1e-4, h / 2 - 1e-4)
    pts = []
    for cx, cz, a0 in ((w / 2 - r, h / 2 - r, 0.0), (-w / 2 + r, h / 2 - r, 90.0), (-w / 2 + r, -h / 2 + r, 180.0), (w / 2 - r, -h / 2 + r, 270.0)):
        for i in range(n + 1):
            a = math.radians(a0 + 90.0 * i / n)
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return pts


def duz_levha(w, h, r, d, mat, loc, rot_z=0.0, bevel=0.01):
    """Masada yatan yuvarlak koseli levha (telefon, tablet, ekran): w (x) x h (y), kalinlik d (z), alt yuzu loc z'de."""
    ob = prism(yuvarlak_dikdortgen(w, h, r), d, mat, loc=(loc[0], loc[1], loc[2] + d / 2), rot=(math.pi / 2, 0.0, rot_z), bevel=bevel)
    if bevel <= 0:
        _keskin(ob, 30.0)   # u196: bevel yokken duz golgeleme (yumusak golgede duz yuz mercek gibi yansitiyordu: ekrandaki gri ucgen)
    return ob


def madeni_para(r, t, mat, loc=(0, 0, 0), rot=(0, 0, 0), kabartma=True):
    """Gercek oranli para (yaricap / kalinlik ~ 6): kalkik kenar, cukur yuz, ortada kabartma yildiz. loc alt yuzun merkezi."""
    k = t * 0.25
    prof = [(0.0, t - k), (r * 0.80, t - k), (r * 0.84, t), (r * 0.97, t), (r, t * 0.82), (r, t * 0.18), (r * 0.97, 0.0), (0.0, 0.0)]
    ob = lathe(prof, mat, loc, rot, sub=0, bevel=0.0, segs=56)
    _keskin(ob, 35.0)
    if kabartma:
        y = prism(star_pts(r * 0.42, r * 0.19, n=5), k * 0.9, mat, loc=(0, 0, t - k + k * 0.45), rot=(math.pi / 2, 0, 0), bevel=k * 0.3)
        y.parent = ob
        y.location = (0.0, 0.0, t - k + k * 0.45)
    return ob


def para_destesi(x, y, n, r, t, mat, z0=0.0, sapma=0.012):
    for i in range(n):
        madeni_para(r, t, mat, (x + sapma * math.sin(i * 2.3), y + sapma * math.cos(i * 1.7), z0 + i * t * 1.02),
                    (0.0, 0.0, i * 0.9), kabartma=(i == n - 1))


# ------------------------------------------------------------------ marka gelistirmesi nesneleri (z yukari, on -Y)
def ns_sermaye():
    """Sermaye: uc gercek oranli altin para kulesi ve onunde kagit bantli banknot destesi (sayfa sayfa)."""
    au = ALTIN_Z()
    for x, y, n in ((-0.48, 0.10, 11), (0.04, 0.28, 16), (0.52, -0.02, 7)):
        para_destesi(x, y, n, 0.32, 0.055, au, z0=-0.72)
    yesil = kagit('#5E9B66', 0.7)
    for i in range(5):
        box((0.96, 0.46, 0.045), yesil, (-0.06 + 0.012 * math.sin(i * 2.1), -0.52 + 0.01 * i, -0.76 + i * 0.047), rot=(0, 0, 0.12 + 0.015 * math.sin(i)), bevel=0.012)
    box((0.18, 0.48, 0.25), kagit('#EFE4C8', 0.6), (-0.06, -0.52, -0.66), rot=(0, 0, 0.12), bevel=0.015)
    return (-0.06, 0.0, 0.22)


def ns_taninmis_marka():
    """Taninmis marka: turuncu plastik megafon (agiz dudagi, kauçuk sap, tetik), ses dalgalari."""
    tur = plastik('#E8731C', 0.34, 0.2)
    cyl(0.24, 1.20, tur, (0.15, 0, 0.18), axis='X', r2=0.78, bevel=0.05, segs=64)
    torus(0.76, 0.07, plastik('#F59A45', 0.3, 0.2), (0.76, 0, 0.18), axis='X', seg=64)
    cyl(0.74, 0.04, plastik('#2A2C33', 0.6), (0.73, 0, 0.18), axis='X', bevel=0.01, segs=64)   # ic: koyu hoparlor izgarasi
    cyl(0.28, 0.22, plastik('#ECE8E0', 0.45), (-0.52, 0, 0.18), axis='X', bevel=0.06)
    lastik = plastik('#1C1D22', 0.75)
    box((0.20, 0.22, 0.62), lastik, (-0.18, 0, -0.38), rot=(0, 0.25, 0), bevel=0.07, seg=5)
    box((0.08, 0.10, 0.20), plastik('#B33A1A', 0.4), (-0.02, 0, -0.18), rot=(0, 0.25, 0), bevel=0.03)   # tetik
    for i, z in enumerate((0.70, 0.18, -0.34)):
        box((0.26, 0.08, 0.08), ALTIN(), (1.18, -0.05, z), rot=(0, (0.5 - i * 0.5), 0), bevel=0.035)
    return (-0.10, 0.0, 0.30)


def ns_kurye_agi():
    """Kurye agi: dokuma kumas termal kurye cantasi (fermuar, reflektor serit, dokuma kayislar), ustunde harita ignesi."""
    kr, krd = kumas('#C8392B'), kumas('#8E2219')
    rb((1.20, 0.90, 1.08), kr, (0, 0, -0.30), r=0.14)
    box((1.24, 0.94, 0.07), krd, (0, 0, 0.12), bevel=0.03)
    box((1.10, 0.03, 0.025), metal('#3A3C42', 0.35, 'X', 0.3), (0, -0.465, 0.07), bevel=0.008)   # fermuar
    box((1.00, 0.04, 0.10), metal('#D8DDE3', 0.3, 'X', 0.2), (0, -0.46, -0.40), bevel=0.015)       # reflektor
    for x in (-0.36, 0.36):
        box((0.14, 0.10, 0.80), kumas('#1E1F24', 0.85), (x, 0.48, -0.30), bevel=0.03)
    rd = plastik('#E0322A', 0.28, 0.3)
    cyl(0.001, 0.34, rd, (0.10, -0.05, 0.42), r2=0.20, bevel=0.0)
    sph(0.22, rd, (0.10, -0.05, 0.66))
    sph(0.08, plastik('white', 0.3), (0.10, -0.25, 0.68))
    return (-0.08, 0.0, 0.30)


def ns_pazarlik_gucu():
    """Pazarlik gucu: ceviz tokmak ve ses takozu (fircalanmis pirinc bilezikli)."""
    ah = ahsap('#5A2E14', '#9A5A2C', 0.38, 'X', 2.5, 0.5)
    ahk = ahsap('#2E170C', '#5E3219', 0.42, 'X', 2.5, 0.45)
    cyl(0.56, 0.18, ahk, (0.20, 0, -0.80), bevel=0.05)
    torus(0.50, 0.025, ALTIN_Z(), (0.20, 0, -0.71), rz=0.02)
    bas_m = Vector((0.0, 0.0, 0.10))
    sap = Vector((-0.42, 0.0, -1.0)).normalized()
    eks = Vector((1.0, 0.0, -0.42)).normalized()
    rot = eks.to_track_quat('Z', 'Y').to_euler()
    cyl(0.26, 0.92, ah, tuple(bas_m), rot=tuple(rot), bevel=0.06)
    for s_ in (-0.30, 0.30):
        p = bas_m + eks * s_
        torus(0.265, 0.03, ALTIN_Z(), tuple(p), rot=tuple(rot))
    capsule(tuple(bas_m), tuple(bas_m + sap * 0.95), 0.07, ah)
    return (-0.08, 0.0, 0.35)


def ns_deneyimli_yonetim():
    """Deneyimli yonetim: sunta pano (clipboard), kagit, celik kiskac, mürekkeple uc yesil tik."""
    rb((1.20, 0.10, 1.60), ahsap('#6E4524', '#9A6A3A', 0.5, 'Z', 3.0, 0.1), (0, 0, 0), r=0.06, sub=0)
    box((1.00, 0.04, 1.32), kagit('#F6F2E8'), (0, -0.07, -0.07), bevel=0.008)
    box((0.50, 0.14, 0.20), GUMUS(), (0, -0.07, 0.78), bevel=0.04)
    cyl(0.05, 0.56, GUMUS(), (0, -0.15, 0.70), axis='X', bevel=0.01)
    gr, gl = mine('#2E9A4A', 0.3), plastik('#7C8494', 0.6)
    for z in (0.34, -0.06, -0.46):
        chain([(-0.36, -0.11, z + 0.02), (-0.28, -0.11, z - 0.07), (-0.13, -0.11, z + 0.12)], 0.035, gr)
        box((0.44, 0.02, 0.05), gl, (0.17, -0.095, z), bevel=0.01)
    return (0.10, 0.0, 0.32)


def ns_hazir_sistemler():
    """Hazir sistemler: aluminyum govdeli tablet, siyah cam cerceve, yanan ekranda altin disli ve yesil cubuklar."""
    box((1.56, 0.12, 1.08), metal('#9EA3AB', 0.32, 'X', 0.4), (0, 0, 0), bevel=0.09, seg=6)
    box((1.50, 0.04, 1.02), ekran('#07090D'), (0, -0.05, 0), bevel=0.04)
    box((1.36, 0.02, 0.88), ekran('#1E73B8', 0.6), (0, -0.07, 0), bevel=0.01)
    ring_prism(dislicark(0.30, 0.24, 8), daire(0.10, 32), 0.08, ALTIN(), loc=(-0.24, -0.11, 0.02), bevel=0.015)
    gr = mine('#3CCB5A', 0.2, 0.25)
    for i, h in enumerate((0.22, 0.36, 0.50)):
        box((0.11, 0.04, h), gr, (0.26 + i * 0.16, -0.10, -0.30 + h / 2), bevel=0.012)
    return (0.22, 0.0, 0.28)


ROZETLER = {"dakik_odeyici": rz_dakik_odeyici, "erken_kus": rz_erken_kus, "kart_ustasi": rz_kart_ustasi,
            "tefecinin_dostu": rz_tefecinin_dostu, "sansli_zar": rz_sansli_zar, "vip_agi": rz_vip_agi,
            "altin_dokunus": rz_altin_dokunus, "saglam_temel": rz_saglam_temel, "hizli_ogrenen": rz_hizli_ogrenen}
NESNELER = {"sermaye": ns_sermaye, "taninmis_marka": ns_taninmis_marka, "kurye_agi": ns_kurye_agi,
            "pazarlik_gucu": ns_pazarlik_gucu, "deneyimli_yonetim": ns_deneyimli_yonetim, "hazir_sistemler": ns_hazir_sistemler}


# ------------------------------------------------------------------ u206: kutu temalari
# Kutunun renkleri tek tablodan. govde / ic: ('ahsap', koyu, acik, puruz, cila) | ('lake', renk) | ('deri', renk, puruz) |
# ('mat', renk). kadife: ic doseme (tepsi, kapak, cekmece tabani) ve koyusu (yuva cukuru, kapitone dugmeler). metal: kosebent,
# mentese, cita, yuva halkasi; metal_koyu: vida, plaka cercevesi; plaka: fiyat / levha plakalari. sumen: kutunun altindaki
# deri altlik ve kenar bandi. Arayuzdeki fiyat hapi ve levha yazisi renkleri RozetKutusu.uss'te ".rk-tema-<ad>" kurallarinda;
# tam kalite uretimde tema adi yerlesim.json > tema'ya yazilir, UiRozetPanosu.cs o sinifi ekler.
TEMALAR = {
    # koyu ceviz + kirmizi kadife + pirinc (u190'dan beri)
    "klasik": dict(govde=('ahsap', '#2E170C', '#5E3219', 0.40, 0.45), ic=('ahsap', '#1E0F07', '#3C2010', 0.5, 0.2),
                   kadife='#6A1426', kadife_koyu='#3E0A16', metal='#D6AE5C', metal_puruz=0.26, metal_koyu='#8E6C2E',
                   plaka='#B8913F', sumen='#1F382B', sumen_bant='#1A3024'),
    # bal rengi mese + lacivert kadife + pirinc; konyak deri altlik
    "lacivert": dict(govde=('ahsap', '#8A5A2B', '#C99A5B', 0.42, 0.40), ic=('ahsap', '#5E3B1C', '#8E6234', 0.5, 0.2),
                     kadife='#14254F', kadife_koyu='#0B1530', metal='#D6AE5C', metal_puruz=0.26, metal_koyu='#8E6C2E',
                     plaka='#B8913F', sumen='#5A3620', sumen_bant='#4A2C1A'),
    # siyah piyano lakesi + zumrut kadife + altin; siyah deri altlik
    "zumrut": dict(govde=('lake', '#0A0A0C'), ic=('mat', '#111214'),
                   kadife='#0C5A3C', kadife_koyu='#06301F', metal='#E6BE55', metal_puruz=0.22, metal_koyu='#9A7A2E',
                   plaka='#C9A548', sumen='#15171A', sumen_bant='#101113'),
    # koyu kahve deri kapli, dikisli + krem suet + krom; arduvaz altlik
    "deri": dict(govde=('deri', '#3A2416', 0.50), ic=('ahsap', '#2A1A10', '#4A2E1C', 0.5, 0.2),
                 kadife='#CDBE9E', kadife_koyu='#A8987A', metal='#C9CED6', metal_puruz=0.20, metal_koyu='#8A9099',
                 plaka='#B4BAC3', sumen='#2B3138', sumen_bant='#22272D', dikis='#CDBB8C'),
    # oyunun kimligi: mat antrasit + turuncu kadife + mat siyah metal; siyah altlik
    "kurye": dict(govde=('mat', '#2A2C31'), ic=('mat', '#1C1D21'),
                  kadife='#D9641A', kadife_koyu='#8E3C0C', metal='#2B2C30', metal_puruz=0.45, metal_koyu='#17181B',
                  plaka='#1F2023', sumen='#1A1B1E', sumen_bant='#141518'),
    # maun + sarap bordosu + eskitilmis pirinc; koyu yesil altlik
    "bordo": dict(govde=('ahsap', '#3A1208', '#7A2E18', 0.38, 0.55), ic=('ahsap', '#220A05', '#48180C', 0.5, 0.2),
                  kadife='#4E0C24', kadife_koyu='#2C0612', metal='#A8843E', metal_puruz=0.38, metal_koyu='#6A5226',
                  plaka='#9A7B3C', sumen='#1C3327', sumen_bant='#16291F'),
    # fildisi lake + petrol mavisi kadife + roze altin; vizon altlik
    "fildisi": dict(govde=('lake', '#E4DCCB'), ic=('mat', '#CFC6B4'),
                    kadife='#1F5A66', kadife_koyu='#113840', metal='#D9A07A', metal_puruz=0.24, metal_koyu='#9A6A4C',
                    plaka='#C4906C', sumen='#5A4A3A', sumen_bant='#4A3C2E'),
}
TEMA = dict(TEMALAR["klasik"])


def tema_sec(ad):
    """Etkin temayi kur (bilinmeyen ad: klasik). Etkin adi dondurur."""
    if ad not in TEMALAR:
        log("UYARI: bilinmeyen kutu temasi '%s'; klasik kullaniliyor. Temalar: %s" % (ad, ", ".join(TEMALAR)))
        ad = "klasik"
    TEMA.clear()
    TEMA.update(TEMALAR[ad])
    return ad


def lake(renk, puruz=0.2):
    """Piyano lakesi: duz renk, ayna gibi kalin cila (hafif portakal kabugu dalgasi), kenarlarda incecik acilma."""
    k = ('lake', renk, puruz)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Rk_lake", renk)
    b.inputs["Roughness"].default_value = puruz
    set_in(b, ("Specular IOR Level", "Specular"), 0.5)
    set_in(b, ("Coat Weight", "Clearcoat"), 1.0)
    set_in(b, ("Coat Roughness", "Clearcoat Roughness"), 0.035)
    try:
        v = _koord(nt, (1.0, 1.0, 1.0))
        kenar, oyuk = _asinma(nt, b, col, puruz, 0.5)
        acik = (min(1.0, col[0] * 1.3 + 0.03), min(1.0, col[1] * 1.3 + 0.03), min(1.0, col[2] * 1.3 + 0.03))
        _bag(nt, _karistir(nt, kenar, col, acik), b.inputs["Base Color"])
        _kabartma(nt, b, _gurultu(nt, v, 22.0, 2.0, 0.5), 0.012, 0.01, kaplama_da=True)
    except Exception as e:
        log("lake dokusu kurulamadi (duz):", e)
    _MATS[k] = m
    return m


def mat_boya(renk, puruz=0.58):
    """Mat toz boya (antrasit govde, cekmece ici): cilasiz, ince kumlu doku, hafif ton farki, kenarlarda acilma."""
    k = ('mat_boya', renk, puruz)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Rk_mat_boya", renk)
    b.inputs["Roughness"].default_value = puruz
    set_in(b, ("Specular IOR Level", "Specular"), 0.35)
    try:
        v = _koord(nt, (1.0, 1.0, 1.0))
        renk_s = _karistir(nt, _aralik(nt, _gurultu(nt, v, 3.0, 3.0, 0.5), 0.3, 0.7, 0.0, 1.0), _ton(col, 0.9), _ton(col, 1.08))
        kenar, oyuk = _asinma(nt, b, col, puruz, 0.7)
        acik = (min(1.0, col[0] * 1.6 + 0.04), min(1.0, col[1] * 1.6 + 0.04), min(1.0, col[2] * 1.6 + 0.04))
        _bag(nt, _karistir(nt, kenar, renk_s, acik), b.inputs["Base Color"])
        _kabartma(nt, b, _gurultu(nt, v, 180.0, 1.0, 0.5), 0.03, 0.004)
    except Exception as e:
        log("mat boya dokusu kurulamadi (duz):", e)
    _MATS[k] = m
    return m


def govde_mat(yon='X', ic=False):
    """Etkin temanin govde (ic=True: cekmece ici, bolmeler) malzemesi. yon: ahsapta damarin uzandigi eksen."""
    t = TEMA['ic' if ic else 'govde']
    if t[0] == 'ahsap':
        return ahsap(t[1], t[2], t[3], yon, 1.0, t[4])
    if t[0] == 'lake':
        return lake(t[1])
    if t[0] == 'deri':
        return sumen_deri(t[1], t[2])
    return mat_boya(t[1])


# ------------------------------------------------------------------ kutu
def etiket_plakasi(u, v, y_on, w, h, mat, kenar, vida=True):
    """Pirinc fiyat / ad plakasi; on yuzu y_on'da, resimde (u, v) merkezli w x h (oran). u192: iki ucunda vida basi
    (Unity'deki koyu fiyat hapi plakanin ortasinda, vidalar disinda kalir)."""
    p = nokta(u, v, y_on)
    W, H = genislik(w, y_on), yukseklik(h, y_on)
    box((W + 0.035, 0.03, H + 0.035), kenar, (p.x, y_on + 0.03, p.z), bevel=0.012)
    box((W, 0.03, H), mat, (p.x, y_on + 0.015, p.z), bevel=0.01)
    if vida:
        r = min(0.018, H * 0.22)
        for sx in (-1, 1):
            vida_basi(p.x + sx * (W / 2 - 2.2 * r), y_on - 0.001, p.z, r, kenar)


def vida_basi(x, y, z, r, mat):
    """Yassi yuvarlak vida basi ve yarigi (yuzu -Y'ye)."""
    sph(r, mat, (x, y, z), scale=(1, 0.45, 1))
    box((r * 1.5, 0.01, r * 0.28), KOMUR(), (x, y - r * 0.42, z), rot=(0, 0.6, 0), bevel=0.0)


def kutu_ciz():
    Lk, Lt, Lc = YER['kutu'], YER['tepsi'], YER['cekmece']
    eb = YER['etiketBoy']
    # u192: ahsap damari parcanin uzun ekseninde (yatay cubuk X, dikey cubuk Z); koyu ahsap (cekmece ici, bolmeler) daha mat
    # u206: renkler etkin temadan (TEMALAR; klasik: koyu ceviz, kirmizi kadife, pirinc)
    AH = {'X': govde_mat('X'), 'Z': govde_mat('Z')}
    AHK = {'X': govde_mat('X', True), 'Z': govde_mat('Z', True), 'Y': govde_mat('Y', True)}
    ah, ahk = AH['X'], AHK['X']
    kd, kdk = kadife(TEMA['kadife']), kadife(TEMA['kadife_koyu'])
    pr, prk = metal(TEMA['metal'], TEMA['metal_puruz'], 'X'), metal(TEMA['metal_koyu'], TEMA['metal_puruz'] + 0.10, 'X')
    plk = pirinc_plaka(TEMA['plaka'])   # u190b: fiyat ve levha plakalari: saten (ayna gibi isik yansitmasin, hepsi esit parlak)

    def cubuk(x0, x1, z0, z1, mat=None, y0=Y_ON, y1=Y_ARKA, bevel=0.05, koyu=False):
        if mat is None:   # damar yonu: en uzun kenar
            dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
            yon = 'X' if dx >= max(dy, dz) else ('Z' if dz >= dy else 'Y')
            mat = (AHK if koyu else AH).get(yon, ahk if koyu else ah)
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
    if TEMA.get('dikis'):   # u206: deri kapli govde: ust cercevenin dis ve ic kenarinda dikis (tek tek ilmekler)
        ilmek = []
        boy, ara, en = 0.060, 0.032, 0.010
        for x0, x1, z0, z1 in ((X0 + 0.06, X1 - 0.06, Z0 + 0.06, Z1 - 0.06), (Xi0 - 0.055, Xi1 + 0.055, Zi0 - 0.055, Zi1 + 0.055)):
            x = x0 + 0.26
            while x + boy < x1 - 0.26:
                ilmek += [(x, z0 - en / 2, x + boy, z0 + en / 2), (x, z1 - en / 2, x + boy, z1 + en / 2)]
                x += boy + ara
            z = z0 + 0.26
            while z + boy < z1 - 0.26:
                ilmek += [(x0 - en / 2, z, x0 + en / 2, z + boy), (x1 - en / 2, z, x1 + en / 2, z + boy)]
                z += boy + ara
        altta((0.0, Y_ON - 0.0015, 0.0), (math.pi / 2, 0.0, 0.0), lambda: duz_kareler(ilmek, plastik(TEMA['dikis'], 0.7), 0.0, name="KutuDikis"))
    # kadife tepsi
    box((Xi1 - Xi0 + 0.12, 0.30, Zi1 - Zi0 + 0.12), kd, ((Xi0 + Xi1) / 2, Y_KADIFE + 0.15, (Zi0 + Zi1) / 2), bevel=0.02)
    # çerçevenin iç kenarında ince pirinç çıta, dış köşelerde pirinç köşebent
    t = 0.035
    for x0, x1, z0, z1 in ((Xi0, Xi1, Zi1 - t, Zi1), (Xi0, Xi1, Zi0, Zi0 + t), (Xi0, Xi0 + t, Zi0, Zi1), (Xi1 - t, Xi1, Zi0, Zi1)):
        cubuk(x0, x1, z0, z1, pr, Y_ON - 0.012, Y_ON + 0.02, 0.008)
    c = 0.24
    for x, z in ((X0, Z1), (X1, Z1), (X0, Z0), (X1, Z0)):
        sx = 1 if x == X0 else -1
        sz = -1 if z == Z1 else 1
        box((c, 0.03, c), pr, (x + sx * c / 2, Y_ON - 0.012, z + sz * c / 2), bevel=0.014)
        for dx, dz in ((0.055, 0.12), (0.12, 0.055)):   # u192: köşebent vidaları
            vida_basi(x + sx * dx, Y_ON - 0.03, z + sz * dz, 0.018, prk)
    for sx in (-1, 1):   # u192: menteşe: üç boğum, aralarında ince yarık, iki ucunda pim başı
        mx = sx * (X1 - X0) * 0.32
        for i in (-1, 0, 1):
            cyl(0.07, 0.13, pr, (mx + i * 0.142, Y_ON + 0.02, Z1 + 0.02), axis='X', bevel=0.02)
        for ux in (-1, 1):
            sph(0.035, prk, (mx + ux * 0.215, Y_ON + 0.02, Z1 + 0.02), scale=(0.5, 1, 1))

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
    cubuk(Xd0, Xd1, Zd0, Zd0 + w, None, Y_CEK_UST, Y_CEK_ALT, 0.035)
    cubuk(Xd0, Xd0 + w, Zd0 + w, Zd1, None, Y_CEK_UST, Y_CEK_ALT, 0.035)
    cubuk(Xd1 - w, Xd1, Zd0 + w, Zd1, None, Y_CEK_UST, Y_CEK_ALT, 0.035)
    cubuk(Xd0 + w, Xd1 - w, Zd1 - w, Zd1, None, Y_CEK_UST, Y_CEK_ALT, 0.035)
    cubuk(Xd0 + w, Xd1 - w, Zd0 + w, Zd1 - w, ahk, Y_CEK_YUZEY + 0.05, Y_CEK_ALT, 0.01)
    box((Xd1 - Xd0 - 2 * w, 0.05, Zd1 - Zd0 - 2 * w), kd, ((Xd0 + Xd1) / 2, Y_CEK_YUZEY + 0.025, (Zd0 + Zd1) / 2), bevel=0.012)
    # tutamak (u192): ön duvarın üst kenarında, iki ayaklı yuvarlak pirinç çubuk (eski düz plaka resmin altında kesik görünüyordu)
    tx, tz = (Xd0 + Xd1) / 2, Zd0 + w / 2
    capsule((tx - 0.24, Y_CEK_UST - 0.075, tz), (tx + 0.24, Y_CEK_UST - 0.075, tz), 0.026, pr)
    for sx in (-1, 1):
        cyl(0.03, 0.07, prk, (tx + sx * 0.24, Y_CEK_UST - 0.035, tz), axis='Y', bevel=0.01)
    # u203: cekmece agzi (yukaridan gorunen kisim) ciplak tahtaydi: tutamagin altinda vidali pirinc ayna plaka, agzin ic
    # kenarinda ince pirinc cita (tepsideki gibi), on iki kosede vidali pirinc kosebent
    box((0.76, 0.014, 0.074), prk, (tx, Y_CEK_UST - 0.004, tz), bevel=0.006)
    for sx in (-1, 1):
        vida_basi(tx + sx * 0.335, Y_CEK_UST - 0.012, tz, 0.014, pr)
    ct = 0.020
    for x0, x1, z0, z1 in ((Xd0 + w - ct, Xd1 - w + ct, Zd0 + w - ct, Zd0 + w), (Xd0 + w - ct, Xd0 + w, Zd0 + w, Zd1 - w),
                           (Xd1 - w, Xd1 - w + ct, Zd0 + w, Zd1 - w)):
        cubuk(x0, x1, z0, z1, pr, Y_CEK_UST - 0.008, Y_CEK_UST + 0.014, 0.005)
    ck = 0.17
    for sx, x in ((1, Xd0), (-1, Xd1)):
        box((ck, 0.022, ck), pr, (x + sx * ck / 2, Y_CEK_UST - 0.006, Zd0 + ck / 2), bevel=0.010)
        for dx, dz in ((0.045, 0.115), (0.115, 0.045)):
            vida_basi(x + sx * dx, Y_CEK_UST - 0.019, Zd0 + dz, 0.014, prk)
    # bölmeler: resimde iki nesnenin ortasına, bölmenin üst kenarı ile taban arasındaki derinlikte (perspektifte üst kenar
    # dışa, taban içe kayar; ikisinin ortası nesnelerin ortasına denk gelir)
    us = [n['x'] for n in YER['nesneler']]
    y_bolme = (Y_CEK_UST + 0.12 + Y_CEK_YUZEY) / 2
    for i in range(len(us) - 1):
        x = nokta((us[i] + us[i + 1]) / 2, 0.8, y_bolme).x
        cubuk(x - 0.025, x + 0.025, Zd0 + w, Zd1 - w, AHK['Z'], Y_CEK_UST + 0.12, Y_CEK_YUZEY, 0.012)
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


def _keskin(ob, aci=40.0):
    """Duz golgelemede keskin kenarlar (yumusak golgeleme yuzeyler arasinda kirli gecis yapmasin). Blender surumune gore."""
    me = ob.data
    try:
        me.set_sharp_from_angle(angle=math.radians(aci))          # 4.1+
        return
    except Exception:
        pass
    try:
        me.use_auto_smooth = True                                 # 4.0 ve oncesi
        me.auto_smooth_angle = math.radians(aci)
    except Exception:
        pass


# ------------------------------------------------------------------ u196: masa esyalari icin ortak parcalar
# Masa esyalari gercek olcude: kutu ~35 cm (5.4 birim) -> 1 birim ~ 6.5 cm. Sahne 1920 px'te ~124 px / birim; oyunda kutu
# ekranin boyuna gore buyudugu icin 1080p'de ~170 px / birim (asagidaki "ekran px" hesaplari buna gore).
_FONTLAR = {}
YAZI_EGRI = []        # metin egrileri (datablock); yazi_temizle siler


def yazi_fontu(kalin=False):
    """Oyunun yazi tipi (depodaki Inter), yoksa sistem fontu, o da yoksa Blender'in kendi fontu (None)."""
    k = bool(kalin)
    if k in _FONTLAR:
        return _FONTLAR[k]
    adaylar = []
    if _kok:
        adaylar.append(os.path.join(_kok, "Resources", "Fonts", "Inter-SemiBold.ttf" if k else "Inter-Regular.ttf"))
    if k:
        adaylar += [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"]
    else:
        adaylar += [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf"]
    f = None
    for yol in adaylar:
        if os.path.isfile(yol):
            try:
                f = bpy.data.fonts.load(yol, check_existing=True)
                log("yazi tipi:", yol)
                break
            except Exception as e:
                log("yazi tipi acilamadi:", yol, e)
    _FONTLAR[k] = f
    return f


def yazi(metin, boy, mat, x=0.0, y=0.0, z=0.0, hiza='LEFT', kalin=False, rz=0.0, ust=None, kalinlik=0.0, aralik=1.0):
    """Gercek metin nesnesi (Blender FONT egrisi): XY duzleminde yatar, +Z'ye bakar (masada: kameraya). (x, y) hizaya gore
    sol / orta / sag nokta, dikeyde orta. ust: ebeveyn (yoksa ROOT). kalinlik > 0: kabartma (para rakami). Egriler OBJS'e
    girmez (orasi mesh bekler), EKSTRA'ya girer; datablock'lari yazi_temizle siler."""
    cv = bpy.data.curves.new("Rk_yazi", 'FONT')
    cv.body = metin
    cv.size = boy
    for ad, deger in (("align_x", hiza), ("align_y", 'CENTER'), ("space_character", aralik), ("extrude", kalinlik)):
        try:
            setattr(cv, ad, deger)
        except Exception:
            pass
    f = yazi_fontu(kalin)
    if f is not None:
        try:
            cv.font = f
        except Exception as e:
            log("yazi tipi atanamadi:", e)
    cv.materials.append(mat)
    YAZI_EGRI.append(cv)
    ob = bpy.data.objects.new("Rk_yazi", cv)
    SC.collection.objects.link(ob)
    ob.location = (x, y, z)
    ob.rotation_euler = (0.0, 0.0, rz)
    p = ust if ust is not None else ROOT
    if p is not None:
        ob.parent = p
    EKSTRA.append(ob)
    return ob


def yazi_temizle():
    for cv in list(YAZI_EGRI):
        try:
            if cv.users == 0:
                bpy.data.curves.remove(cv)
        except Exception:
            pass
    YAZI_EGRI.clear()


def altta(loc, rot, fn):
    """fn()'i ROOT'un altinda, loc / rot'ta duran bir alt kokun icinde cizer (egik para, faturanin ustundeki kalem)."""
    global ROOT
    ust = ROOT
    o = bos_nesne("Rk_alt", loc, rot)
    if ust is not None:
        o.parent = ust
    ROOT = o
    try:
        fn()
    finally:
        ROOT = ust


def duz(ob, aci=30.0):
    """Kenari yuvarlatilmamis (bevel = 0) duz parcada duz golgeleme. finish() her seyi yumusak golgeler; bevel ve agirlikli
    normal yokken kapak yuzunun normalleri yan yuzlerle ortalanir, duz yuzey mercek gibi yansitir (u195'te kahvenin
    ortasindaki beyaz nokta ve telefon ekranindaki gri ucgen buydu)."""
    _keskin(ob, aci)
    return ob


def _dunya(nt, olcek=(1.0, 1.0, 1.0), don=(0.0, 0.0, 0.0)):
    """Dunya koordinati (Geometry > Position): tahtadan tahtaya kesintisiz izler (cizik, leke) icin."""
    g = _d(nt, "ShaderNodeNewGeometry")
    v = g.outputs["Position"]
    if any(abs(a) > 1e-6 for a in don):
        m1 = _d(nt, "ShaderNodeMapping", {"Rotation": don})
        _bag(nt, v, m1.inputs["Vector"])
        v = m1.outputs["Vector"]
    m2 = _d(nt, "ShaderNodeMapping", {"Scale": olcek})
    _bag(nt, v, m2.inputs["Vector"])
    return m2.outputs["Vector"]


def masa_ahsap(koyu='#24130A', acik='#5C3820', cila=0.7):
    """u196: cilali ceviz masa tablasi (damar yerel X'te, tabla XZ duzleminde). Eski doku (halka dalgasi, buyuk kemerler)
    kaba ve tekrarliydi. Burada: duz kesim damari = cok uzatilmis gurultunun esyukselti cizgileri (yil halkalari: yavas
    koyulasip birden acilan ince cizgiler), ince lif, gozenek cizgileri, tahta basina ton farki (Object Info > Random).
    Ustunde cila (coat): puruzsuz ama kullanilmis; dunya koordinatinda (tahtalar arasinda kesintisiz) parmak / bez izi
    (cila puruzu degisir) ve uc yonde kil gibi mikro cizikler. Kabartma yalniz ahsapta, cila duz kalir."""
    k = ('masa_ahsap', koyu, acik, cila)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Rk_masa_ahsap", koyu)
    b.inputs["Roughness"].default_value = 0.42
    set_in(b, ("Coat Weight", "Clearcoat"), cila)
    set_in(b, ("Coat Roughness", "Clearcoat Roughness"), 0.14)
    try:
        ck, ca = hx(koyu), hx(acik)
        # yil halkalari: 1:20 uzatilmis gurultunun esyukselti cizgileri (aralik ~6 mm)
        fig = _gurultu(nt, _koord(nt, (0.045, 0.9, 0.9)), 1.0, 1.5, 0.45, 0.8)
        halka = _islem(nt, 'FRACT', _islem(nt, 'MULTIPLY', fig, 11.0))
        yil = _islem(nt, 'POWER', halka, 2.5)
        renk_s = _karistir(nt, _aralik(nt, yil, 0.0, 1.0, 0.15, 0.80), ca, _ton(ck, 1.25))
        # ince lif (1:60) ve gozenek cizgileri
        lif = _gurultu(nt, _koord(nt, (1.0, 60.0, 60.0)), 1.0, 3.0, 0.6)
        renk_s = _karistir(nt, _aralik(nt, lif, 0.35, 0.70, 0.0, 0.45), renk_s, _ton(ck, 0.75))
        goz = _aralik(nt, _gurultu(nt, _koord(nt, (6.0, 90.0, 90.0)), 1.0, 1.0, 0.5), 0.66, 0.72, 0.0, 0.6)
        renk_s = _karistir(nt, goz, renk_s, _ton(ck, 0.45))
        # tahta basina ton (her tahta ayri agactan) ve genis, yumusak renk dalgasi
        oi = _d(nt, "ShaderNodeObjectInfo")
        renk_s = _karistir(nt, _aralik(nt, oi.outputs["Random"], 0.0, 1.0, 0.0, 0.55), renk_s, (0.60, 0.56, 0.52), 'MULTIPLY')
        dalga = _aralik(nt, _gurultu(nt, _dunya(nt, (0.22, 0.22, 0.22)), 1.0, 2.0, 0.5), 0.3, 0.7, 0.0, 0.35)
        renk_s = _karistir(nt, dalga, renk_s, (0.72, 0.70, 0.68), 'MULTIPLY')
        # kullanim izleri: mikro cizikler (uc yon) ve parmak / bez izi
        cizik = None
        for a, esik in ((0.35, 0.70), (-0.85, 0.72), (1.95, 0.73)):
            g = _gurultu(nt, _dunya(nt, (0.9, 1.0, 42.0), (0.0, a, 0.0)), 1.0, 1.0, 0.5)
            c = _aralik(nt, g, esik, esik + 0.04, 0.0, 1.0)
            cizik = c if cizik is None else _islem(nt, 'MAXIMUM', cizik, c)
        renk_s = _karistir(nt, _islem(nt, 'MULTIPLY', cizik, 0.10), renk_s, _ton(ca, 1.3))
        _bag(nt, renk_s, b.inputs["Base Color"])
        _bag(nt, _aralik(nt, lif, 0.3, 0.7, 0.36, 0.52), b.inputs["Roughness"])
        iz = _aralik(nt, _gurultu(nt, _dunya(nt, (0.55, 0.55, 0.55)), 1.0, 4.0, 0.6), 0.35, 0.70, 0.0, 0.10)
        cp = _islem(nt, 'ADD', _islem(nt, 'ADD', iz, 0.11), _islem(nt, 'MULTIPLY', cizik, 0.30))
        _bsdf_bag(nt, b, cp, ("Coat Roughness", "Clearcoat Roughness"))
        _kabartma(nt, b, _islem(nt, 'ADD', _islem(nt, 'MULTIPLY', lif, 0.6), _islem(nt, 'MULTIPLY', goz, -1.0)), 0.07, 0.006)
    except Exception as e:
        log("masa ahsabi kurulamadi (duz renk):", e)
    _MATS[k] = m
    return m


def baski(renk, puruz=0.8, alfa=1.0, asinma=0.0, olcek=14.0):
    """Kagida basili murekkep, muhur, leke: mat, incecik. alfa < 1: yari saydam (kahve lekesi); asinma > 0: gurultuyle
    yer yer silik (islak muhur, kopuk)."""
    k = ('baski', renk, puruz, alfa, asinma, olcek)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Rk_baski", renk)
    b.inputs["Roughness"].default_value = puruz
    set_in(b, ("Specular IOR Level", "Specular"), 0.2)
    try:
        if asinma > 0:
            g = _gurultu(nt, _koord(nt, (1.0, 1.0, 1.0), rastgele=False), olcek, 3.0, 0.6)
            s = _islem(nt, 'MULTIPLY', _aralik(nt, g, 0.32, 0.62, 1.0 - asinma, 1.0), alfa)
            _bsdf_bag(nt, b, s, ("Alpha",))
        elif alfa < 1.0:
            set_in(b, ("Alpha",), alfa)
    except Exception as e:
        log("baski saydamligi kurulamadi:", e)
    _MATS[k] = m
    return m


def piksel(renk, guc=None):
    """Yanan ekran ogesi: taban siyah (ekran isigi yansitmaz), rengi kendi isigindan; ustu cam (parlak kaplama). Butun
    ekran ogeleri ayni gucle yanar (arka isik), parlaklik farki renkten gelir. guc: AYAR['ekran_isik']."""
    g = AYAR['ekran_isik'] if guc is None else guc
    k = ('piksel', renk, g)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Rk_piksel", renk)
    b.inputs["Base Color"].default_value = (col[0] * 0.04, col[1] * 0.04, col[2] * 0.04, 1)
    b.inputs["Roughness"].default_value = 0.3
    set_in(b, ("Specular IOR Level", "Specular"), 0.5)
    set_in(b, ("Coat Weight", "Clearcoat"), 1.0)
    set_in(b, ("Coat Roughness", "Clearcoat Roughness"), 0.03)
    set_in(b, ("Emission Color", "Emission"), (*col, 1))
    set_in(b, ("Emission Strength",), g)
    _MATS[k] = m
    return m


def cam_parlama(guc=1.0):
    """Telefon caminin ustundeki capraz, yumusak yansima seridi (genis + ince). Karanlik odada camda yansiyacak bir sey
    yok; gercek bir pencere yansimasini taklit eden yari saydam katman. Levhanin yerel x / z'sinde (prism: kalinlik y)."""
    k = ('cam_parlama', guc)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Rk_cam_parlama", '#FFF6E8')
    b.inputs["Roughness"].default_value = 0.1
    set_in(b, ("Emission Color", "Emission"), (1.0, 0.95, 0.88, 1))
    set_in(b, ("Emission Strength",), 1.0)
    set_in(b, ("Alpha",), 0.0)
    try:
        tc = _d(nt, "ShaderNodeTexCoord")
        ay = _d(nt, "ShaderNodeSeparateXYZ")
        _bag(nt, tc.outputs["Object"], ay.inputs["Vector"])
        t = _islem(nt, 'ADD', ay.outputs["X"], _islem(nt, 'MULTIPLY', ay.outputs["Z"], 0.45))
        genis = _aralik(nt, _islem(nt, 'ABSOLUTE', _islem(nt, 'SUBTRACT', t, 0.18)), 0.0, 0.26, 1.0, 0.0)
        ince = _aralik(nt, _islem(nt, 'ABSOLUTE', _islem(nt, 'SUBTRACT', t, -0.42)), 0.0, 0.07, 0.6, 0.0)
        a = _islem(nt, 'ADD', _islem(nt, 'POWER', genis, 2.0), _islem(nt, 'POWER', ince, 2.0))
        _bsdf_bag(nt, b, _islem(nt, 'MULTIPLY', a, 0.085 * guc), ("Alpha",))
    except Exception as e:
        log("cam parlamasi kurulamadi (gorunmez):", e)
    _MATS[k] = m
    return m


def kahve():
    """Sade kahve (yuzey nesnesinin yerel koordinatinda; merkez fincanin ekseni, r ~ 0.50'de cidar). Cok koyu kahverengi,
    neredeyse siyah; ayna gibi puruzsuz su yuzeyi (IOR 1.34): parlaklik sahte bir leke degil, odanin (tavan, kapi) gercek
    yansimasi. Yalniz cidarin dibindeki son ~2 mm'de sivi inceldigi icin sicak kahverengi. Yuzeyde belli belirsiz, bukulmus
    yag / krema izleri. Kenarda krema: DUZGUN BIR HALKA DEGIL; kalinligi cevre boyunca degisir (yer yer kopar), mikro
    kabarcik hucreleri (Voronoi) ve ince taneyle delik desik, acik ten rengi, mat ve hafif kabarik. Kabarciklarin irileri
    ayri geometri (kabarciklar())."""
    k = ('kahve',)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Rk_kahve", '#0B0503')
    b.inputs["Roughness"].default_value = 0.02
    set_in(b, ("Specular IOR Level", "Specular"), 0.5)
    set_in(b, ("IOR",), 1.34)
    try:
        tc = _d(nt, "ShaderNodeTexCoord")
        ay = _d(nt, "ShaderNodeSeparateXYZ")
        _bag(nt, tc.outputs["Object"], ay.inputs["Vector"])
        xs, ys = ay.outputs["X"], ay.outputs["Y"]
        r = _islem(nt, 'SQRT', _islem(nt, 'ADD', _islem(nt, 'MULTIPLY', xs, xs), _islem(nt, 'MULTIPLY', ys, ys)))
        v = _koord(nt, (1.0, 1.0, 1.0), rastgele=False)
        # sivi: ortasi derin (siyaha yakin), cidarin dibinde sig ve sicak
        sig = _islem(nt, 'MULTIPLY', _islem(nt, 'POWER', _aralik(nt, r, 0.40, 0.505, 0.0, 1.0), 3.0), 0.55)
        renk_s = _karistir(nt, sig, hx('#0B0503'), hx('#3A1C0B'))
        iz = _aralik(nt, _gurultu(nt, v, 3.2, 3.0, 0.6, 2.5), 0.60, 0.80, 0.0, 0.20)
        renk_s = _karistir(nt, iz, renk_s, hx('#2A1509'))
        # krema: kenar bandi; ic siniri cevre boyunca oynar (0.42 - 0.48), yer yer hic yok
        oyna = _aralik(nt, _gurultu(nt, v, 2.3, 2.0, 0.5), 0.25, 0.75, -0.035, 0.030)
        bant = _aralik(nt, _islem(nt, 'ADD', r, oyna), 0.452, 0.494, 0.0, 1.0)
        vr = _d(nt, "ShaderNodeTexVoronoi", {"Scale": 140.0, "Randomness": 1.0})
        _bag(nt, v, vr.inputs["Vector"])
        hucre = vr.outputs["Distance"]
        zar = _aralik(nt, hucre, 0.04, 0.38, 0.40, 1.0)                       # kabarcigin ortasi koyu (ince zar), kenari kopuk
        tane = _aralik(nt, _gurultu(nt, v, 55.0, 2.0, 0.6), 0.34, 0.62, 0.35, 1.0)
        krema = _islem(nt, 'MULTIPLY', _islem(nt, 'MULTIPLY', bant, zar), tane)
        ton = _karistir(nt, _aralik(nt, _gurultu(nt, v, 20.0, 2.0, 0.5), 0.3, 0.7, 0.0, 1.0), hx('#8F6239'), hx('#C29A69'))
        renk_s = _karistir(nt, _islem(nt, 'MULTIPLY', krema, 0.92), renk_s, ton)
        _bag(nt, renk_s, b.inputs["Base Color"])
        _bag(nt, _aralik(nt, krema, 0.0, 1.0, 0.02, 0.50), b.inputs["Roughness"])
        _kabartma(nt, b, _islem(nt, 'MULTIPLY', krema, hucre), 0.30, 0.004)
    except Exception as e:
        log("kahve dokusu kurulamadi (duz):", e)
    _MATS[k] = m
    return m


def kopuk():
    """Kahvenin kenarindaki tek tek secilen mikro kabarciklar (kabarciklar()): ince, islak zar: acik krema rengi, parlak
    (her biri odanin isigindan kucuk bir parilti alir)."""
    k = ('kopuk',)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Rk_kopuk", '#B48C5E')
    b.inputs["Roughness"].default_value = 0.12
    set_in(b, ("Specular IOR Level", "Specular"), 0.5)
    set_in(b, ("IOR",), 1.34)
    set_in(b, ("Coat Weight", "Clearcoat"), 0.6)
    set_in(b, ("Coat Roughness", "Clearcoat Roughness"), 0.04)
    _MATS[k] = m
    return m


def kabarciklar(noktalar, mat, name="Kabarcik"):
    """Tek mesh'te cok sayida basik kubbe (kahvenin kenarindaki mikro kabarciklar): noktalar = [(x, y, z, r), ...]."""
    bm = bmesh.new()
    for x, y, z, r in noktalar:
        mt = Matrix.Translation((x, y, z)) @ Matrix.Diagonal((1.0, 1.0, 0.55, 1.0))
        try:
            bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r, matrix=mt)
        except TypeError:
            bmesh.ops.create_icosphere(bm, subdivisions=2, diameter=r, matrix=mt)       # 2.x
    return finish(bm, name, mat, (0, 0, 0), (0, 0, 0), 0.0)


def kagit_yuzey(w, h, mat, fz=None, nx=40, ny=16, name="Kagit"):
    """Incecik kagit: XY duzleminde w x h izgara (kalinlik yok), z = fz(x, y) (kose kivrimi, fis ucu). Yumusak golgeli."""
    bm = bmesh.new()
    vs = []
    for j in range(ny + 1):
        y = -h / 2 + h * j / ny
        sira = []
        for i in range(nx + 1):
            x = -w / 2 + w * i / nx
            sira.append(bm.verts.new((x, y, fz(x, y) if fz else 0.0)))
        vs.append(sira)
    for j in range(ny):
        for i in range(nx):
            bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return finish(bm, name, mat, (0, 0, 0), (0, 0, 0), 0.0)


def _yukari_bak(ob):
    """Tek yuzlu kagidin normali +z'ye baksin (recalc tek yuzeyde yon secemez)."""
    try:
        me = ob.data
        if len(me.polygons) and me.polygons[0].normal.z < 0:
            me.flip_normals()
    except Exception:
        pass
    return ob


# ------------------------------------------------------------------ u196: masa esyalari
def ms_kupa():
    """Kahve fincani (genis, alcak: 11 cm agiz, 5.3 cm boy). Kalin sirli cidar (3.5 mm), yuvarlak dudak, disaridan
    tutunan C kulp (kulp yerel +x'te). Sir cam gibi (seramik()): dudakta incelip camuru gosterir, icilen yerde dudaktan
    asagi soluk bir damla izi.
    Kahve "yapay" durmasin diye (eskisi: duz disk + kenarda duzgun, tekduze krema halkasi): yuzey menisklu bir donel yuzey
    (cidara degdigi yerde ~1 mm yukari kivrilir; cidar boyunca ince, parlak menisk cizgisi kendiliginden olusur), malzeme
    kahve() (cok koyu, ayna gibi; odanin gercek yansimasi; kenarda duzensiz krema), ustunde uc obekte mikro kabarciklar
    (kabarciklar(): cidara ve birbirine yapisik, bir iki tanesi acikta), ic cidarda kahve seviyesinin hemen ustunde ince,
    kesik kesik kuruma cizgisi. Sahte beyaz nokta / parilti yok."""
    sr = seramik('#EDE7DA', 0.20, serit=(0.30, 0.42, '#E8731C'), dudak=(0.800, 0.832, '#B09068'),
                 damla=(math.radians(-118.0), 0.30, 0.835, '#4A2A14'))
    Z1 = 0.82

    def dis(z):
        return 0.34 + 0.225 * math.sin(min(1.0, max(0.0, z / Z1)) * math.pi / 2) ** 0.75

    ic_z = [0.12, 0.18, 0.26, 0.36, 0.48, 0.60, 0.70, 0.78]
    prof = [(0.0, 0.10)] + [(dis(z) - 0.055, z) for z in ic_z]
    prof += [(0.515, 0.812), (0.538, 0.832), (0.560, 0.820)]
    prof += [(dis(z), z) for z in (0.76, 0.66, 0.54, 0.42, 0.30, 0.20, 0.12, 0.07)]
    prof += [(0.335, 0.03), (0.31, 0.0), (0.0, 0.0)]
    lathe(prof, sr, (0, 0, 0), sub=1, segs=72)
    # kahve: seviye z = 0.660 (ic yaricap ~0.502); menisk son 0.05 birimde 0.016 yukselir, cidarin icine 0.005 girer
    ZK, R0, R1, MH = 0.660, 0.455, 0.507, 0.016

    def menisk(r):
        return MH * max(0.0, (r - R0) / (R1 - R0)) ** 2.2

    yuzey = [(R0 + (R1 - R0) * (1.0 - i / 7.0), menisk(R0 + (R1 - R0) * (1.0 - i / 7.0))) for i in range(8)]
    yuzey += [(0.36, 0.0), (0.20, 0.0), (0.0, 0.0)]
    _yukari_bak(lathe(yuzey, kahve(), (0, 0, ZK), sub=0, segs=96, name="Kahve"))
    canli("kahve", 0.0, 0.0, ZK, 0.500)   # u210: Unity kahvenin ustune buhar bindirir
    # mikro kabarciklar: cidar dibinde uc obek + acikta birkac tane (her calismada ayni: sabit tohum)
    rng = random.Random(23)
    nk = []
    for a0, yay, adet in ((2.25, 0.55, 26), (4.35, 0.35, 16), (0.35, 0.28, 12)):
        for _ in range(adet):
            a = a0 + rng.gauss(0.0, yay * 0.45)
            rb = rng.choice((0.005, 0.006, 0.007, 0.008, 0.010, 0.013))
            rr = min(0.500 - rb, 0.497 - abs(rng.gauss(0.0, 0.016)))
            nk.append((rr * math.cos(a), rr * math.sin(a), ZK + menisk(rr) - rb * 0.12, rb))
    for a, rr, rb in ((2.9, 0.31, 0.007), (2.98, 0.325, 0.005), (5.3, 0.22, 0.006)):
        nk.append((rr * math.cos(a), rr * math.sin(a), ZK - rb * 0.12, rb))
    kabarciklar(nk, kopuk())
    # ic cidarda, menisklin hemen ustunde kurumus ince kahve cizgisi (kesik kesik, yari saydam)
    torus(dis(0.694) - 0.0565, 0.0035, baski('#4A2A14', 0.6, 0.5, 0.8, 22.0), (0, 0, 0.694), rz=0.010, seg=72, rseg=8)
    # kulp: cidarin disindan cikan C (uclari cidarin icine gecmez)
    z0, z1 = 0.66, 0.20
    x0, x1 = dis(z0) + 0.03, dis(z1) + 0.03
    pts = []
    for i in range(11):
        t = i / 10.0
        pts.append((x0 + (x1 - x0) * t + 0.34 * math.sin(math.pi * t) ** 0.8, 0.0, z0 + (z1 - z0) * t))
    chain(pts, 0.052, sr)


# ------------------------------------------------------------------ u199: dile gore degisen yazilar (Unity bindirir)
# Telefon ekrani, fatura ve fisteki yazilar artik render'a GIRMEZ: oyunun diline gore degismeleri icin Unity onlari sahnenin
# ustune UI Toolkit etiketi olarak dizer (UiRozetPanosu.cs > RkYazilariKur, metinler Dil.L ile). Kamera masaya dik baktigi
# icin masada yatan duz bir yuzeydeki yazi resimde yalniz olceklenir ve doner (perspektif bozulmasi yok): konum, boy ve aci
# burada geometriden hesaplanir, Resources/UI/RozetKutusu/yazilar.json'a yazilir. kod: Unity'deki ceviri anahtari
# (RkYaziMetni); metin: cevrilmeyen sabit yazi (marka, numara); "€12.5" ile baslayan metin para tutaridir (Dil.Para).
MASA_CERCEVE = [None]     # masaya() icindeyken (S, px, pz, aci, yukseklik)
YAZILAR = []
CANLI = []                # u210: arayuzun canlandirdigi noktalar (canli())
_HIZA = {'LEFT': 0, 'CENTER': 1, 'RIGHT': 2}


def yaz(kod, boy, renk, x, y, z=0.0, hiza='LEFT', kalin=False, rz=0.0, metin="", alfa=1.0, en=0.0):
    """Bindirilecek yaziyi kaydet. (x, y, z): masaya() cercevesinde yerel nokta (hizaya gore sol / orta / sag, dikeyde orta);
    boy: harf boyu (birim, em); rz: yerel donus (saat yonunun tersi); en: en fazla genislik (birim; uzun ceviri sigmazsa
    Unity kucultur; 0: sinir yok). Cikti sahne.png'ye gore: x, y 0-1, boy sahne yuksekliginin, en genisliginin orani,
    aci derece (saat yonunde)."""
    c = MASA_CERCEVE[0]
    if c is None:
        return
    S, px, pz, aci, yuk = c
    wx = px + x * math.cos(aci) + y * math.sin(aci)
    wz = pz - x * math.sin(aci) + y * math.cos(aci)
    t = (Y_MASA - yuk - z) + D
    YAZILAR.append(dict(kod=kod, metin=metin,
                        x=round((wx / t - S['sol']) / S['Tw'], 5), y=round((S['ust'] - wz / t) / S['Th'], 5),
                        boy=round(boy / (t * S['Th']), 5), aci=round(math.degrees(aci - rz), 2), hiza=_HIZA[hiza],
                        renk=renk, kalin=bool(kalin), alfa=round(alfa, 3), en=round(en / (t * S['Tw']), 5)))


def canli(kod, x, y, z=0.0, r=0.0):
    """u210: arayuzun canlandiracagi bir noktayi kaydet (kahvenin yuzeyi: buhar; grafigin ucu: nabiz). (x, y, z): masaya()
    cercevesinde yerel nokta, r: yaricap (birim). yaz() ile ayni izdusum; cikti sahne.png'ye gore: x, y 0-1, r genisligin
    orani. masaya() disinda (kurulum_sahne.py esyalari kendi cercevesinde cizerken) hicbir sey yapmaz."""
    c = MASA_CERCEVE[0]
    if c is None:
        return
    S, px, pz, aci, yuk = c
    wx = px + x * math.cos(aci) + y * math.sin(aci)
    wz = pz - x * math.sin(aci) + y * math.cos(aci)
    t = (Y_MASA - yuk - z) + D
    CANLI.append(dict(kod=kod, x=round((wx / t - S['sol']) / S['Tw'], 5), y=round((S['ust'] - wz / t) / S['Th'], 5),
                      r=round(r / (t * S['Tw']), 5)))


def yazilari_kaydet(S):
    yol = os.path.join(CIKTI, "yazilar.json")
    veri = dict(aciklama="Rozet panosu sahnesinin ustune bindirilen yazilar. Tools/Blender/rozet_kutusu.py yazar (elle duzenleme); "
                         "UiRozetPanosu.cs okur. x, y: sahne.png'de 0-1; boy: sahne yuksekliginin orani; en: genisliginin orani; "
                         "aci: derece, saat yonunde; hiza 0 sol 1 orta 2 sag. canli: arayuzun canlandirdigi noktalar "
                         "(kahve: buhar; kurye_nokta: telefondaki haritada kurye, nabiz); x, y: sahne.png'de 0-1, r: genisligin orani.",
                surum=1, genislik=S['Sw'], yukseklik=S['Sh'], yazilar=YAZILAR)
    with open(yol, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("{\n")
        for k in ("aciklama", "surum", "genislik", "yukseklik"):
            fh.write('  %s: %s,\n' % (json.dumps(k), json.dumps(veri[k], ensure_ascii=False)))
        fh.write('  "yazilar": [\n')
        fh.write(",\n".join("    " + json.dumps(y, ensure_ascii=False) for y in YAZILAR))
        fh.write("\n  ],\n")
        fh.write('  "canli": [\n')   # u210
        fh.write(",\n".join("    " + json.dumps(c, ensure_ascii=False) for c in CANLI))
        fh.write("\n  ]\n}\n")
    log("yazildi", yol, "(%d yazi, %d canli nokta)" % (len(YAZILAR), len(CANLI)))


def jeton(r, t, renk, desen="OP"):
    """Oyunun kendi jetonu (alt yuzu z = 0): tek metal (altin / pirinc ya da gumus), tirtilli kenar, yuzde kalkik kenar
    halkasi ve ince ic halka, ortada kabartma: "OP" monogrami ya da teslimat cantasi. u203: eski paralar (cift metalli,
    rakamli, yildiz yayli) euroya benziyordu; para birimi isareti, rakam ve yildiz yok. renk: (renk, puruz)."""
    k = 0.006                                      # kabartma yuksekligi
    n = 56
    md = metal(renk[0], renk[1], 'Y')              # prism: eksen yerel Y
    kab = metal(renk[0], max(0.2, renk[1] - 0.07), None, 0.0)
    pts = []
    for i in range(2 * n):
        a = math.pi * i / n
        rr = r if i % 2 == 0 else r - 0.006
        pts.append((rr * math.cos(a), rr * math.sin(a)))
    duz(prism(pts, t, md, loc=(0, 0, t / 2), rot=(math.pi / 2, 0, 0), bevel=0.0), 25.0)
    ring_prism(daire(r - 0.005, 72), daire(r * 0.87, 72), k, md, loc=(0, 0, t + k / 2), rot=(math.pi / 2, 0, 0), bevel=0.002, seg=2)
    duz(ring_prism(daire(r * 0.74, 64), daire(r * 0.70, 64), k * 0.6, kab, loc=(0, 0, t + k * 0.3), rot=(math.pi / 2, 0, 0), bevel=0.0))
    z = t + k / 2
    if desen == "OP":
        yazi("OP", r * 0.74, kab, 0.0, 0.0, z, 'CENTER', True, kalinlik=k / 2)
    else:                                          # teslimat cantasi: govde, kapak cizgisi, sap
        g = r * 0.62
        duz(prism(yuvarlak_dikdortgen(g, g * 0.74, g * 0.14), k, kab, loc=(0, -g * 0.10, z), rot=(math.pi / 2, 0, 0), bevel=0.0))
        duz(box((g * 0.86, g * 0.07, k * 0.5), md, (0, g * 0.06, t + k + k * 0.25), bevel=0.0))
        sap_d = [(g * 0.26 * math.cos(math.pi * i / 16), g * 0.26 * math.sin(math.pi * i / 16)) for i in range(17)]
        sap_i = [(g * 0.16 * math.cos(math.pi * i / 16), g * 0.16 * math.sin(math.pi * i / 16)) for i in range(17)]
        duz(prism([(x, -y) for x, y in sap_d + sap_i[::-1]], k, kab, loc=(0, g * 0.27, z), rot=(math.pi / 2, 0, 0), bevel=0.0))


def duz_kareler(dortgenler, mat, z, name="Kareler"):
    """Tek mesh'te cok sayida duz dikdortgen (QR kodu, barkod): dortgenler = [(x0, y0, x1, y1), ...], XY duzleminde, z'de."""
    bm = bmesh.new()
    for x0, y0, x1, y1 in dortgenler:
        bm.faces.new([bm.verts.new(p) for p in ((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z))])   # +z'ye bakar
    return duz(finish(bm, name, mat, (0, 0, 0), (0, 0, 0), 0.0))


def qr_kareleri(cx, cy, boy, n=21, tohum=7):
    """QR koduna benzeyen kare deseni (uc kosede bulucu kareler, gerisi rastgele; gercek bir kod degil)."""
    rng = random.Random(tohum)
    m = boy / n
    dolu = [[rng.random() < 0.48 for _ in range(n)] for _ in range(n)]
    for bx, by in ((0, 0), (n - 7, 0), (0, n - 7)):
        for i in range(-1, 8):
            for j in range(-1, 8):
                x, y = bx + i, by + j
                if 0 <= x < n and 0 <= y < n:
                    kenar = i in (0, 6) or j in (0, 6)
                    dolu[y][x] = 0 <= i <= 6 and 0 <= j <= 6 and (kenar or (2 <= i <= 4 and 2 <= j <= 4))
    out = []
    for y in range(n):
        for x in range(n):
            if dolu[y][x]:
                x0, y0 = cx - boy / 2 + x * m, cy + boy / 2 - (y + 1) * m
                out.append((x0, y0, x0 + m * 1.02, y0 + m * 1.02))
    return out


def ms_kalem():
    """Kullanilmis kursun kalem (7 mm alti koseli): sari cilali govde, bicakla / kalemtirasla acilmis uzun ahsap koni
    (yontma yuzeyleri duz golgeli), sivri grafit uc, sikilmis aluminyum yuksuk ve silgi; govdede yaldizli marka yazisi.
    Bir duz yuzu masada, ucu yerel +x'te. u202: uc tombikti (koni kisa ve kalin, grafit kutuk): koni boyu capin ~3.5 kati,
    govdenin duz yuzleriyle ayni kalinlikta baslar (alti kosenin koseleri ince bir disli gibi kalir), grafit ince ve sivri."""
    L, R = 1.45, 0.056
    zc = R * 0.866
    prism(cokgen(R, 6, 0.0), L, plastik('#F2B705', 0.3, 0.7), loc=(0.0, 0.0, zc), rot=(0, 0, math.pi / 2), bevel=0.004)
    kb, gb = 0.36, 0.105                              # ahsap koni boyu, acikta kalan grafit
    rk, rg = R * 0.885, 0.0165                        # koni tabani (duz yuzlerin hemen ustu), grafit tabani
    duz(cyl(rk, kb, ahsap('#C79563', '#E6C8A0', 0.62, 'X', 7.0, 0.0), (L / 2 + kb / 2 - 0.002, 0, zc), axis='X', r2=rg, bevel=0.0, segs=11), 20.0)
    cyl(rg, gb, metal('#34353A', 0.38, None, 0.0), (L / 2 + kb + gb / 2 - 0.004, 0, zc), axis='X', r2=0.0018, bevel=0.0, segs=20)
    al = metal('#C9CDD3', 0.3, 'X', 0.5)
    cyl(R * 1.02, 0.17, al, (-L / 2 - 0.085, 0, zc), axis='X', bevel=0.008, segs=32)
    for dx in (-0.04, 0.04):
        torus(R * 1.02, 0.008, al, (-L / 2 - 0.085 + dx, 0, zc), axis='X', seg=32, rseg=8)
    cyl(R * 0.96, 0.15, plastik('#E58A86', 0.75), (-L / 2 - 0.17 - 0.07, 0, zc), axis='X', bevel=0.035, segs=32)
    yazi("ORDER PLEASE  HB 2", 0.042, metal('#D9B45A', 0.35, None, 0.0), -0.45, 0.0, 2 * zc + 0.0008, 'LEFT', True)


def cokgen_kirp(pts, kirpan):
    """Sutherland-Hodgman: 'pts' cokgenini disbukey 'kirpan' cokgeniyle (saat yonunun tersine) kirpar; [(x, y), ...].
    Telefon haritasindaki sokak / nehir / park parcalari ekranin yuvarlak koseli dikdortgeninden tasmasin diye."""
    out = list(pts)
    n = len(kirpan)
    for i in range(n):
        ax, ay = kirpan[i]
        bx, by = kirpan[(i + 1) % n]
        ex, ey = bx - ax, by - ay
        if abs(ex) + abs(ey) < 1e-9 or not out:
            continue
        giris, out = out, []
        ds = [ex * (q[1] - ay) - ey * (q[0] - ax) for q in giris]
        for j in range(len(giris)):
            p, q = giris[j], giris[(j + 1) % len(giris)]
            d1, d2 = ds[j], ds[(j + 1) % len(giris)]
            if d1 >= 0.0:
                out.append(p)
            if (d1 >= 0.0) != (d2 >= 0.0):
                t = d1 / (d1 - d2)
                out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out


def ms_telefon():
    """Akilli telefon (7.2 x 15 x 0.8 cm), yuzu yukari: saten aluminyum cerceve (anten cizgileri, yan dugmeler), ince
    siyah cerceveli cam on yuz, hap bicimli on kamera adasi, capraz cam yansimasi (cam_parlama). Ekran ogeleri piksel()
    ile kendi isigiyla yanar; yazilar render'da yok, Unity bindirir (yaz()). Govde ve ekranin yeri / boyu hep ayni.
    Ekran: kurye navigasyonu (eskisi: acik zeminde koyu kazanc karti, turuncu grafik, siparis satiri ve iri turuncu
    dugme: hos durmuyordu). Koyu sehir haritasi butun ekrani kaplar: egik sokak izgarasi (iki ana cadde genis), capraz
    akan nehir (sokaklar ustunden kopru gibi gecer), iki park, birkac acik yapi adasi. Rota sokaklari izler: dukkan
    (beyaz halka), gecilen kisim soluk, kalan kisim turuncu, ucunda varis ignesi; rotanin ustunde kurye noktasi (mavi,
    beyaz halkali; Unity nabiz bindirir: canli "kurye_nokta"). Ustte durum satiri (saat, sinyal, pil) ve kucuk marka
    cubugu ("Order Please", cevrimici noktasi); altta kart: tahmini varis ve sure, dukkan -> musteri (mesafe), ince
    ilerleme cubugu. Harita parcalari ekranin yuvarlak koseli dikdortgenine kirpilir (cokgen_kirp)."""
    W, H, T = 1.10, 2.30, 0.12
    al = metal('#AEB3BB', 0.30, 'X', 0.5)
    duz_levha(W, H, 0.17, T, al, (0, 0, 0), bevel=0.035)
    box((0.024, 0.26, 0.045), al, (W / 2 + 0.004, 0.32, T * 0.5), bevel=0.008)        # guc dugmesi
    for y, boy in ((0.62, 0.15), (0.40, 0.20)):                                        # ses dugmeleri
        box((0.024, boy, 0.045), al, (-W / 2 - 0.004, y, T * 0.5), bevel=0.008)
    anten = plastik('#6C7078', 0.5)
    for sx, y in ((-1, 0.86), (1, 0.86), (-1, -0.86), (1, -0.86)):                     # anten cizgileri
        box((0.012, 0.018, T * 0.62), anten, (sx * (W / 2 - 0.004), y, T * 0.5), bevel=0.0)
    duz_levha(W - 0.03, H - 0.03, 0.157, 0.012, ekran('#050608'), (0, 0, T), bevel=0.004)
    z0 = T + 0.012
    DK = 0.0008                                   # katman kalinligi
    ew, eh = W - 0.085, H - 0.085                 # ince, esit cerceve
    ust = eh / 2
    zy = z0 + 13 * DK                             # yazilarin (Unity) yuksekligi: butun katmanlarin ustu

    def ek(w, h, r, renk, x, y, kat, rz=0.0):
        return duz_levha(w, h, max(r, 0.004), DK, piksel(renk), (x, y, z0 + kat * DK), rot_z=rz, bevel=0.0)

    def nokta_ek(r, renk, x, y, kat):
        return ek(2 * r, 2 * r, r, renk, x, y, kat)

    def sekil(pts, renk, kat):
        """Serbest cokgen (ekran koordinatinda x, y). prism XZ'de cizer ve yatirilinca y isaret degistirir: -y verilir."""
        return duz(prism([(px, -py) for px, py in pts], DK, piksel(renk), loc=(0, 0, z0 + kat * DK + DK / 2), rot=(math.pi / 2, 0, 0), bevel=0.0))

    def yz(kod, boy, renk, x, y, hiza='LEFT', kalin=False, metin="", en=0.0):
        yaz(kod, boy, renk, x, y, zy, hiza, kalin, 0.0, metin, 1.0, en)

    TUR, BEYAZ, ACIK, GRI, KART = '#FF8A3D', '#FFFFFF', '#E6EBF2', '#93A0B4', '#131922'
    ZEMIN, ADA, SOKAK, CADDE, NEHIR, PARK = '#222C3A', '#2A3646', '#3F4D61', '#55667F', '#1E5C8A', '#2C6A49'
    pay = 0.075                                    # kenar boslugu
    sol, sag = -ew / 2 + pay, ew / 2 - pay
    iw = sag - sol
    cerceve = yuvarlak_dikdortgen(ew, eh, 0.125)   # ekranin siniri (harita parcalari buna kirpilir)

    def harita(pts, renk, kat):
        k = cokgen_kirp(pts, cerceve)
        if len(k) >= 3:
            sekil(k, renk, kat)

    def serit(a, b, en, renk, kat):
        """a -> b dogru parcasi, 'en' genisliginde (ekrana kirpilir)."""
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L * en / 2, dx / L * en / 2
        harita([(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)], renk, kat)

    # --- harita: zemin (kat 0), nehir / park / yapi adalari (1), sokaklar (2), caddeler (3), rota (4 - 5), isaretler (6 - 8)
    ek(ew, eh, 0.125, ZEMIN, 0, 0, 0)
    ACI = -0.30                                    # sokak izgarasinin egimi
    e1, e2 = (math.cos(ACI), math.sin(ACI)), (-math.sin(ACI), math.cos(ACI))

    def G(a, b):
        """Izgara koordinati (a: e1 boyunca, b: e2 boyunca) -> ekran (x, y)."""
        return (a * e1[0] + b * e2[0], a * e1[1] + b * e2[1])

    A_SOKAK = (-0.62, -0.36, -0.08, 0.20, 0.47, 0.74)          # e2 yonunde uzanan sokaklarin a'lari (0.20: cadde)
    B_SOKAK = (-1.05, -0.72, -0.38, -0.02, 0.33, 0.70, 1.02)    # e1 yonunde uzanan sokaklarin b'leri (-0.02: cadde)
    for a0, a1, b0, b1 in ((-0.36, -0.08, 0.33, 0.70), (0.20, 0.47, -0.38, -0.02), (-0.62, -0.36, -0.72, -0.38),
                           (0.20, 0.47, 0.70, 1.02), (-0.08, 0.20, -1.05, -0.72)):           # acik yapi adalari
        g = 0.035
        harita([G(a0 + g, b0 + g), G(a1 - g, b0 + g), G(a1 - g, b1 - g), G(a0 + g, b1 - g)], ADA, 1)
    for a0, a1, b0, b1 in ((-0.36, -0.08, -0.38, -0.02), (0.47, 0.74, 0.33, 0.70)):           # parklar
        g = 0.03
        harita([G(a0 + g, b0 + g), G(a1 - g, b0 + g), G(a1 - g, b1 - g), G(a0 + g, b1 - g)], PARK, 1)

    def nehir_y(x):
        return 0.24 + 0.22 * x + 0.05 * math.sin(5.0 * x + 0.6)

    nx_ = [-0.56 + 1.12 * i / 14.0 for i in range(15)]
    for xa, xb in zip(nx_, nx_[1:]):               # nehir: disbukey dortgen dilimler (kirpma disbukey ister)
        harita([(xa, nehir_y(xa) - 0.062), (xb + 0.002, nehir_y(xb) - 0.062), (xb + 0.002, nehir_y(xb) + 0.062), (xa, nehir_y(xa) + 0.062)], NEHIR, 1)
    for a in A_SOKAK:
        cadde = abs(a - 0.20) < 1e-6
        serit(G(a, -1.6), G(a, 1.6), 0.062 if cadde else 0.030, CADDE if cadde else SOKAK, 3 if cadde else 2)
    for bb in B_SOKAK:
        cadde = abs(bb + 0.02) < 1e-6
        serit(G(-1.0, bb), G(1.0, bb), 0.062 if cadde else 0.030, CADDE if cadde else SOKAK, 3 if cadde else 2)
    # rota: dukkan -> (kurye) -> musteri; sokaklari izler, iki donus
    dukkan, kurye, varis = G(-0.08, -0.30), G(0.06, -0.02), G(0.20, 0.52)
    yol = [dukkan, G(-0.08, -0.02), kurye, G(0.20, -0.02), varis]
    for i, (pa, pb) in enumerate(zip(yol, yol[1:])):
        gecildi = i < 2
        serit(pa, pb, 0.050, '#0E141C', 4)                                   # koyu kenar (rota caddeden ayrilsin)
        serit(pa, pb, 0.030, '#8C6A52' if gecildi else TUR, 5)
    for i, pt in enumerate(yol[1:-1]):                                       # yuvarlak donusler
        nokta_ek(0.025, '#0E141C', pt[0], pt[1], 4)
        nokta_ek(0.015, '#8C6A52' if i < 1 else TUR, pt[0], pt[1], 5)
    nokta_ek(0.042, BEYAZ, dukkan[0], dukkan[1], 6)                          # dukkan: beyaz halka, turuncu ic
    nokta_ek(0.025, TUR, dukkan[0], dukkan[1], 7)
    sekil([(varis[0] - 0.036, varis[1] + 0.078), (varis[0] + 0.036, varis[1] + 0.078), (varis[0], varis[1])], '#FF5A3C', 6)   # varis ignesi
    nokta_ek(0.062, '#FF5A3C', varis[0], varis[1] + 0.105, 6)
    nokta_ek(0.024, BEYAZ, varis[0], varis[1] + 0.105, 7)
    nokta_ek(0.088, '#274B7A', kurye[0], kurye[1], 6)                        # kurye: hale, beyaz halka, mavi nokta
    nokta_ek(0.050, BEYAZ, kurye[0], kurye[1], 7)
    nokta_ek(0.036, '#3D8BFF', kurye[0], kurye[1], 8)
    canli("kurye_nokta", kurye[0], kurye[1], zy, 0.036)   # Unity kurye noktasina nabiz halkasi bindirir
    # --- durum satiri (haritanin ustunde, acik renk)
    yz("", 0.052, ACIK, sol + 0.01, ust - 0.085, 'LEFT', True, "9:41")
    for i, hh in enumerate((0.018, 0.028, 0.038)):
        ek(0.016, hh, 0.004, ACIK, sag - 0.20 + i * 0.026, ust - 0.104 + hh / 2, 9)
    ek(0.078, 0.036, 0.009, ACIK, sag - 0.045, ust - 0.085, 9)
    ek(0.010, 0.016, 0.004, ACIK, sag + 0.002, ust - 0.085, 9)
    # --- marka cubugu: koyu hap, turuncu logo noktasi, "Order Please", sagda cevrimici noktasi
    by0 = ust - 0.275
    ek(iw + 0.012, 0.212, 0.106, '#2B3646', 0, by0, 9)                       # ince acik kenar
    ek(iw, 0.200, 0.100, KART, 0, by0, 10)
    nokta_ek(0.056, TUR, sol + 0.105, by0, 11)
    nokta_ek(0.022, BEYAZ, sol + 0.105, by0, 12)
    yz("", 0.082, BEYAZ, sol + 0.195, by0, 'LEFT', True, "Order Please", en=iw - 0.36)
    nokta_ek(0.030, '#1F4A33', sag - 0.085, by0, 11)
    nokta_ek(0.017, '#5FE08A', sag - 0.085, by0, 12)
    # --- alt kart: tahmini varis + sure, dukkan -> musteri, ilerleme cubugu
    kh = 0.62
    kt = -0.36                                     # kartin ust kenari
    ky = kt - kh / 2
    ek(iw + 0.062, kh + 0.012, 0.086, '#2B3646', 0, ky, 9)
    ek(iw + 0.050, kh, 0.080, KART, 0, ky, 10)
    ek(0.10, 0.014, 0.007, '#3C4859', 0, kt - 0.045, 11)                     # tutamak
    yz("tel_varis", 0.046, GRI, sol + 0.02, kt - 0.135, 'LEFT', False, en=0.42)
    yz("tel_sure", 0.100, BEYAZ, sag - 0.02, kt - 0.150, 'RIGHT', True, en=0.34)
    y1, y2 = kt - 0.275, kt - 0.385
    nokta_ek(0.022, TUR, sol + 0.045, y1, 11)
    for i in range(2):                                                       # iki nokta arasinda ince baglanti
        nokta_ek(0.006, '#5A6678', sol + 0.045, y1 - 0.042 - i * 0.026, 11)
    nokta_ek(0.022, ACIK, sol + 0.045, y2, 11)
    nokta_ek(0.011, KART, sol + 0.045, y2, 12)
    yz("", 0.060, BEYAZ, sol + 0.105, y1, 'LEFT', True, "Burger Queen", en=0.62)
    yz("tel_musteri", 0.056, '#C9D2E0', sol + 0.105, y2, 'LEFT', False, en=0.44)
    yz("tel_km1", 0.046, GRI, sag - 0.02, y2, 'RIGHT')
    cy = kt - 0.495
    cw = iw - 0.04
    ek(cw, 0.022, 0.011, '#2B3646', 0, cy, 11)
    dolu = cw * 0.62
    ek(dolu, 0.022, 0.011, TUR, -cw / 2 + dolu / 2, cy, 12)
    nokta_ek(0.021, BEYAZ, -cw / 2 + dolu, cy, 13)
    ek(0.32, 0.016, 0.008, ACIK, 0, -ust + 0.045, 9)                         # ana ekran cizgisi
    # on kamera adasi (hap) ve cam yansimasi
    ek(0.22, 0.062, 0.031, '#000000', 0, ust - 0.085, 13)
    sph(0.016, ekran('#0A1022'), (0.065, ust - 0.085, zy + DK), scale=(1, 1, 0.05))
    if AYAR['cam_parlama'] > 0:
        duz_levha(ew, eh, 0.125, DK, cam_parlama(AYAR['cam_parlama']), (0, 0, zy + 2 * DK), bevel=0.0)


def ms_fatura():
    """Fatura (13 x 9.4 cm, yatay; ustundeki banknotlarin ucuna binebilsin diye masadan 0.8 mm yukarida). Lifli kagit,
    uce katlanmis mektup gibi iki kat izi (hafif sirt), sag ust kosesi kivrik. Gercek fatura duzeni: solda firma blogu
    (logo, ad, hizmet, iletisim, vergi no), sagda FATURA ve no / tarih / son odeme kutusu, alici blogu, ince cizgili
    tablo (gri zeminli baslik; aciklama, adet, birim fiyat, tutar), saga hizali ara toplam / KDV / TOPLAM seridi, altta
    odeme satiri (IBAN), dipnot ve QR benzeri kod; sol altta egik, yarim saydam, kenari duzensiz islak muhur.
    Basili sekiller render'da, yazilarin hepsi Unity'den oyunun diliyle (yaz()); murekkep koyu, kontrast yuksek.
    u202: dikey kucuk faturada satirlar soluk ve okunmuyordu; yatay duzende harfler ~1.4 kat buyuk."""
    KW, KH = 2.0, 1.45
    kg = kagit('#F6F1E6')
    koyu, acik, ince = baski('#17191E'), baski('#E2DCCD'), baski('#B9B2A2')
    tur = baski('#E8731C', 0.6)
    kirmizi = baski('#B3261E', 0.7, 0.86, 0.60, 26.0)
    leke = baski('#B3261E', 0.8, 0.10, 0.80, 9.0)
    KOYU, GRI, KIRMIZI, BEYAZ = '#17191E', '#4C4F58', '#B3261E', '#FFFFFF'
    zk = 0.014
    zy = zk + 0.0015

    def bicim(x, y):   # iki kat izi (y = +-KH/6) ve sag ust kosede kivrim (0.15 x 0.12; baski yok)
        s = min(1.0, max(0.0, (x - 0.85) / 0.15))
        t = min(1.0, max(0.0, (y - 0.605) / 0.12))
        return zk + 0.010 * (math.exp(-((y - KH / 6) / 0.03) ** 2) + math.exp(-((y + KH / 6) / 0.03) ** 2)) + 0.05 * (s * t) ** 1.6

    _yukari_bak(kagit_yuzey(KW, KH, kg, bicim, 40, 72))

    def cizgi(w, h, mat, x, y, dz=0.0, r=None):
        if r:
            return duz(prism(yuvarlak_dikdortgen(w, h, r), 0.0006, mat, loc=(x, y, zy - 0.0006 + dz), rot=(math.pi / 2, 0, 0), bevel=0.0))
        return duz(box((w, h, 0.0006), mat, (x, y, zy - 0.0006 + dz), bevel=0.0))

    def yz(kod, boy, renk, x, y, hiza='LEFT', kalin=False, metin="", en=0.0, rz=0.0, alfa=1.0):
        yaz(kod, boy, renk, x, y, zy, hiza, kalin, rz, metin, alfa, en)

    sol, sag = -0.90, 0.90
    # firma blogu
    cizgi(0.21, 0.21, tur, sol + 0.105, 0.575, r=0.04)
    yz("", 0.100, BEYAZ, sol + 0.105, 0.575, 'CENTER', True, "OP")
    yz("", 0.088, KOYU, sol + 0.26, 0.625, 'LEFT', True, "Order Please")
    yz("hizmet", 0.040, GRI, sol + 0.26, 0.553, en=0.78)
    yz("", 0.036, GRI, sol + 0.26, 0.503, 'LEFT', False, "orderplease.app  ·  +36 1 555 0142")
    yz("vergi_no", 0.036, GRI, sol + 0.26, 0.458, en=0.78)
    # FATURA ve no / tarih / son odeme kutusu
    yz("fatura", 0.125, KOYU, sag, 0.620, 'RIGHT', True, en=0.66)
    kx0, kx1 = 0.26, sag
    cizgi(kx1 - kx0, 0.150, acik, (kx0 + kx1) / 2, 0.475)
    for i, (kod, deger_kod, deger) in enumerate((("fatura_no", "", "2026-0417"), ("tarih_etiket", "tarih", ""), ("son_odeme", "vade", ""))):
        y = 0.520 - i * 0.045
        yz(kod, 0.034, GRI, kx0 + 0.03, y, en=0.30)
        yz(deger_kod, 0.034, KOYU, kx1 - 0.03, y, 'RIGHT', True, deger)
    cizgi(sag - sol, 0.007, koyu, 0.0, 0.385)
    # alici
    yz("alici", 0.034, GRI, sol, 0.335, en=0.5)
    yz("sirket", 0.062, KOYU, sol, 0.275, 'LEFT', True, en=1.2)
    # tablo: gri zeminli baslik, ince cizgili satirlar
    sx_adet, sx_birim = 0.20, 0.52
    cizgi(sag - sol + 0.04, 0.072, acik, 0.0, 0.180)
    yz("aciklama", 0.040, KOYU, sol, 0.180, 'LEFT', True, en=0.7)
    yz("adet", 0.040, KOYU, sx_adet, 0.180, 'CENTER', True, en=0.22)
    yz("birim", 0.040, KOYU, sx_birim, 0.180, 'RIGHT', True, en=0.30)
    yz("tutar", 0.040, KOYU, sag, 0.180, 'RIGHT', True, en=0.30)
    for i, (kod, adet, birim, tutar) in enumerate((("kalem_kira", "1", "€650", "€650"), ("kalem_maas", "4", "€480", "€1920"),
                                                   ("kalem_komisyon", "1", "€312.4", "€312.4"), ("kalem_vergi", "1", "€246.1", "€246.1"))):
        y = 0.095 - i * 0.078
        yz(kod, 0.046, KOYU, sol, y, en=0.95)
        yz("", 0.046, GRI, sx_adet, y, 'CENTER', False, adet)
        yz("", 0.046, GRI, sx_birim, y, 'RIGHT', False, birim)
        yz("", 0.046, KOYU, sag, y, 'RIGHT', True, tutar)
        cizgi(sag - sol, 0.003, ince, 0.0, y - 0.039)
    for x in (0.07, 0.31, 0.57):                                             # dikey ince cizgiler (sutun aralari)
        cizgi(0.003, 4 * 0.078 + 0.072, ince, x, 0.180 + 0.036 - (4 * 0.078 + 0.072) / 2)
    # toplamlar (saga hizali)
    tx = 0.30
    yz("ara_toplam", 0.040, GRI, tx, -0.262, en=0.30)
    yz("", 0.040, KOYU, sag, -0.262, 'RIGHT', False, "€3128.5")
    yz("kdv", 0.040, GRI, tx, -0.318, en=0.30)
    yz("", 0.040, KOYU, sag, -0.318, 'RIGHT', False, "€625.7")
    cizgi(sag - tx + 0.07, 0.092, koyu, (sag + tx) / 2, -0.400)
    yz("toplam", 0.052, BEYAZ, tx, -0.400, 'LEFT', True, en=0.26)
    yz("", 0.056, BEYAZ, sag, -0.400, 'RIGHT', True, "€3754.2")
    # alt: odeme satiri, dipnot, QR benzeri kod
    cizgi(sag - sol, 0.003, ince, 0.0, -0.500)
    q = 0.20
    duz_kareler(qr_kareleri(sag - q / 2, -0.615, q), koyu, zy)
    yz("odeme", 0.036, KOYU, sol, -0.548, 'LEFT', True, en=0.34)
    yz("", 0.036, KOYU, sol + 0.36, -0.548, 'LEFT', False, "IBAN  OP42 2026 0417 3313 8500")
    yz("tesekkur", 0.034, GRI, sol, -0.668, en=1.0)
    # islak muhur: kenari duzensiz cift halka + icte silik murekkep lekesi (render), ortasinda ODENDI ve tarih (Unity)
    mx, my, mr = -0.42, -0.330, 0.24

    def halka(r, kay):
        return [(r * (1 + 0.012 * math.sin(5 * a + kay) + 0.007 * math.sin(13 * a + 2 * kay)) * math.cos(a),
                 r * (1 + 0.012 * math.sin(5 * a + kay) + 0.007 * math.sin(13 * a + 2 * kay)) * math.sin(a))
                for a in (2 * math.pi * i / 96 for i in range(96))]

    for r0, r1, kay in ((0.250, 0.228, 0.4), (0.205, 0.198, 1.7)):
        duz(ring_prism(halka(r0, kay), halka(r1, kay + 0.6), 0.0006, kirmizi, loc=(mx, my, zy + 0.0008), rot=(math.pi / 2, 0, 0), bevel=0.0))
    duz(prism(halka(0.245, 2.2), 0.0005, leke, loc=(mx + 0.006, my - 0.004, zy + 0.0004), rot=(math.pi / 2, 0, 0), bevel=0.0))
    yz("odendi", 0.090, KIRMIZI, mx - 0.006, my + 0.026, 'CENTER', True, en=0.36, rz=mr, alfa=0.80)
    yz("tarih", 0.036, KIRMIZI, mx + 0.012, my - 0.058, 'CENTER', True, rz=mr, alfa=0.80)


def banknot(deger, renk, z=0.0):
    """Oyun parasi (11.6 x 6 cm; yerel merkezde, z'de yatar), kutu oyunu parasi tarzinda kendi tasarimimiz: duz pastel
    kagit (her degerin kendi rengi), tek renk koyu baski: ince cift cerceve, ortada oval icinde buyuk deger rakami, dort
    kosede kucuk rakam, ust ve alt seritte "ORDER PLEASE", ovalin iki yaninda teslimat cantasi simgesi. Gercek bir para
    birimine ya da bir markanin parasina benzemez (isaret, portre, guvenlik ogesi yok). Sag alt kosesi hafif kalkik."""
    BW, BH = 1.78, 0.93
    kg = kagit(renk, 0.8)
    c = hx(renk)
    mk = baski((c[0] * 0.10, c[1] * 0.10, c[2] * 0.10), 0.65)

    def bicim(x, y):   # sag alt kose (0.12 x 0.10; baski yok; ust kenar faturanin altinda, duz kalmali)
        s = min(1.0, max(0.0, (x - 0.77) / 0.12))
        t = min(1.0, max(0.0, (-y - 0.365) / 0.10))
        return z + 0.035 * (s * t) ** 1.5

    _yukari_bak(kagit_yuzey(BW, BH, kg, bicim, 36, 20, name="Banknot"))
    zb = z + 0.0007

    def cerceve(w, h, kal):
        return [(-w / 2, h / 2 - kal, w / 2, h / 2), (-w / 2, -h / 2, w / 2, -h / 2 + kal), (-w / 2, -h / 2, -w / 2 + kal, h / 2), (w / 2 - kal, -h / 2, w / 2, h / 2)]

    duz_kareler(cerceve(BW - 0.10, BH - 0.10, 0.012) + cerceve(BW - 0.16, BH - 0.16, 0.004)
                + [(-0.50, BH / 2 - 0.215, 0.50, BH / 2 - 0.211), (-0.50, -BH / 2 + 0.211, 0.50, -BH / 2 + 0.215)], mk, zb, name="BanknotCerceve")
    # ortada oval: kalin ve ince halka
    def oval(rx, rz_):
        return [(rx * math.cos(2 * math.pi * i / 64), rz_ * math.sin(2 * math.pi * i / 64)) for i in range(64)]

    duz(ring_prism(oval(0.335, 0.245), oval(0.318, 0.228), 0.0005, mk, loc=(0, 0, zb), rot=(math.pi / 2, 0, 0), bevel=0.0))
    duz(ring_prism(oval(0.300, 0.210), oval(0.295, 0.205), 0.0005, mk, loc=(0, 0, zb), rot=(math.pi / 2, 0, 0), bevel=0.0))
    # ovalin iki yaninda teslimat cantasi simgesi (cizgi resim)
    for sx in (-1, 1):
        cx_ = sx * 0.575
        g = 0.17
        duz_kareler(cerceve(g, g * 0.78, 0.010) + [(-g / 2, g * 0.12, g / 2, g * 0.13)], mk, zb, name="BanknotCanta").location = (cx_, -0.02, 0.0)
        sap_d = [(g * 0.24 * math.cos(math.pi * i / 16), g * 0.24 * math.sin(math.pi * i / 16)) for i in range(17)]
        sap_i = [(g * 0.18 * math.cos(math.pi * i / 16), g * 0.18 * math.sin(math.pi * i / 16)) for i in range(17)]
        duz(prism([(x, -y) for x, y in sap_d + sap_i[::-1]], 0.0005, mk, loc=(cx_, -0.02 + g * 0.39, zb), rot=(math.pi / 2, 0, 0), bevel=0.0))
    # rakamlar ve yazi (rakam ve marka: dile bagli degil, render'da)
    zt = zb + 0.0005
    yazi(deger, 0.30 if len(deger) < 3 else 0.24, mk, 0.0, -0.005, zt, 'CENTER', True)
    for sx, hiza in ((-1, 'LEFT'), (1, 'RIGHT')):
        for sy in (-1, 1):
            yazi(deger, 0.105, mk, sx * (BW / 2 - 0.125), sy * (BH / 2 - 0.150), zt, hiza, True)
    yazi("ORDER PLEASE", 0.062, mk, 0.0, BH / 2 - 0.150, zt, 'CENTER', True, aralik=1.3)
    yazi("ORDER PLEASE", 0.062, mk, 0.0, -BH / 2 + 0.150, zt, 'CENTER', True, aralik=1.3)


def ms_banknotlar():
    """Gevsek bir oyun parasi destesi: bes banknot, her biri biraz donuk ve kayik (alttan uste 100 bej-turuncu, 5 pembe,
    20 yesil, 10 sari, 50 mavi). Faturanin alt kenarinin altina girer, ustlerinde kalem ve bir jeton durur (masa_ciz)."""
    for i, (deger, renk, dx, dy, a) in enumerate((("100", '#F0C79A', -0.045, -0.035, -0.105), ("5", '#F3B8C6', 0.035, -0.045, 0.060),
                                                 ("20", '#A9D8A4', -0.020, 0.000, -0.040), ("10", '#F2DD8A', 0.040, 0.020, 0.095),
                                                 ("50", '#A9CBEA', 0.000, 0.040, 0.020))):
        altta((dx, dy, 0.0), (0.0, 0.0, a), lambda deger=deger, renk=renk, i=i: banknot(deger, renk, 0.002 + i * 0.002))


def ms_paralar():
    """Jetonlar (banknotlarin saginda, alt alta): uclu kule (altin, gumus, altin; farkli boylar) ve tek bir gumus jeton."""
    altin, gumus = ('#D2A84C', 0.30), ('#C5C9CF', 0.28)
    z = 0.0
    for i, (r, t, renk, desen, kay) in enumerate(((0.190, 0.038, altin, "OP", (0.0, 0.0)), (0.165, 0.032, gumus, "canta", (0.018, -0.012)),
                                                  (0.178, 0.036, altin, "OP", (-0.012, 0.014)))):
        altta((kay[0], 0.20 + kay[1], z), (0.0, 0.0, 0.7 + i * 1.9), lambda r=r, t=t, renk=renk, desen=desen: jeton(r, t, renk, desen))
        z += t + 0.006 + 0.001
    altta((0.0, -0.21, 0.0), (0.0, 0.0, 2.1), lambda: jeton(0.150, 0.030, gumus, "canta"))


def ms_para_iki():
    """Banknotlarin ustunde kagit agirligi gibi duran buyuk altin jeton ("OP")."""
    jeton(0.200, 0.036, ('#D2A84C', 0.30), "OP")


def sumen_deri(renk, puruz=0.5):
    """Masa sumeni derisi (u203): ince taneli (kucuk hucreli) deri, genis yumusak kirisiklik ve ton dalgasi, kenar ve
    koselerde asinma (Pointiness: sivri kenarlar acilmis, parlamis), yer yer surtunme izi; hafif cila (yumusak yansima)."""
    k = ('sumen_deri', renk, puruz)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Rk_sumen", renk)
    b.inputs["Roughness"].default_value = puruz
    set_in(b, ("Specular IOR Level", "Specular"), 0.45)
    set_in(b, ("Coat Weight", "Clearcoat"), 0.3)
    set_in(b, ("Coat Roughness", "Clearcoat Roughness"), 0.28)
    try:
        v = _koord(nt, (1.0, 1.0, 1.0), rastgele=False)
        vr = _d(nt, "ShaderNodeTexVoronoi", {"Scale": 95.0, "Randomness": 1.0})
        _bag(nt, v, vr.inputs["Vector"])
        tane = vr.outputs["Distance"]
        kirisik = _gurultu(nt, v, 7.0, 5.0, 0.62, 0.8)
        ton = _aralik(nt, _gurultu(nt, v, 0.8, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0)
        renk_s = _karistir(nt, ton, _ton(col, 0.78), _ton(col, 1.12))
        renk_s = _karistir(nt, _aralik(nt, tane, 0.0, 0.45, 0.30, 0.0), renk_s, _ton(col, 0.55))
        renk_s = _karistir(nt, _aralik(nt, kirisik, 0.55, 0.75, 0.0, 0.22), renk_s, _ton(col, 1.45))
        kenar, oyuk = _asinma(nt, b, col, puruz, 0.9)
        acik = (min(1.0, col[0] * 1.9 + 0.05), min(1.0, col[1] * 1.6 + 0.04), min(1.0, col[2] * 1.5 + 0.03))
        renk_s = _karistir(nt, kenar, renk_s, acik)
        iz = _aralik(nt, _gurultu(nt, _dunya(nt, (0.7, 0.7, 0.7)), 1.0, 4.0, 0.65), 0.58, 0.78, 0.0, 0.16)
        renk_s = _karistir(nt, iz, renk_s, acik)
        _bag(nt, renk_s, b.inputs["Base Color"])
        pz = _islem(nt, 'SUBTRACT', _aralik(nt, ton, 0.0, 1.0, puruz - 0.08, puruz + 0.10), _islem(nt, 'MULTIPLY', kenar, 0.18))
        _bag(nt, pz, b.inputs["Roughness"])
        _kabartma(nt, b, _islem(nt, 'ADD', tane, _islem(nt, 'MULTIPLY', kirisik, 0.35)), 0.22, 0.008)
    except Exception as e:
        log("sumen derisi kurulamadi (duz):", e)
    _MATS[k] = m
    return m


def temas_golgesi(cx, cz, yx, yy, yay=1.2, guc=0.5):
    """Kutunun altliga oturdugu yerde yumusak temas golgesi (AO taklidi): dunya XZ'sinde merkezi (cx, cz), yari genisligi
    (yx, yy) olan ayak izinin disina dogru 'yay' birimde sonen koyu, yari saydam katman. Kutunun yan yuzleri yukaridan
    gorunmedigi icin golge ancak govdenin siluetinin disinda (ust seritte) secilir; genis ve hafif."""
    k = ('temas', round(cx, 3), round(cz, 3), round(yx, 3), round(yy, 3), yay, guc)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Rk_temas", '#000000')
    b.inputs["Roughness"].default_value = 1.0
    set_in(b, ("Specular IOR Level", "Specular"), 0.0)
    set_in(b, ("Alpha",), 0.0)
    try:
        g = _d(nt, "ShaderNodeNewGeometry")
        ay = _d(nt, "ShaderNodeSeparateXYZ")
        _bag(nt, g.outputs["Position"], ay.inputs["Vector"])
        dx = _islem(nt, 'SUBTRACT', _islem(nt, 'ABSOLUTE', _islem(nt, 'SUBTRACT', ay.outputs["X"], cx)), yx)
        dz = _islem(nt, 'SUBTRACT', _islem(nt, 'ABSOLUTE', _islem(nt, 'SUBTRACT', ay.outputs["Z"], cz)), yy)
        d = _islem(nt, 'MAXIMUM', dx, dz)
        a = _islem(nt, 'POWER', _aralik(nt, d, 0.0, yay, 1.0, 0.0), 2.0)
        _bsdf_bag(nt, b, _islem(nt, 'MULTIPLY', a, guc), ("Alpha",))
    except Exception as e:
        log("temas golgesi kurulamadi (gorunmez):", e)
    _MATS[k] = m
    return m


def sumen_ciz(W, H, golgeler):
    """Deri masa sumeni (yerel XY'de W x H, z yukari; alt yuzu z = 0). u203: eskisi duz yesil bir levhaydi. Kutunun
    cevresinde sumenin yalniz ince bir cercevesi gorunur (kutu ustunu kapatir): o cercevede hafif kabarik (dolgulu) kenar
    bandi, bandin sirtinda dikis olugu ve tek tek ilmekler (acik renk iplik), kose ve kenarlarda asinma; ince taneli
    deri (sumen_deri). Ortada kutunun ve cekmecenin oturdugu yerde yumusak temas golgesi. golgeler: dunya XZ'sinde ayak
    izleri [(cx, cz, yx, yy), ...]."""
    koyu, bant_m = sumen_deri(TEMA['sumen']), sumen_deri(TEMA['sumen_bant'], 0.42)
    T, bw, bh = 0.035, 0.11, 0.012                # taban kalinligi, bant eni, bant kabarikligi
    box((W, H, T), koyu, (0, 0, T / 2), bevel=0.012, seg=3)
    for w, h, x, y in ((W, bw, 0, H / 2 - bw / 2), (W, bw, 0, -H / 2 + bw / 2), (bw, H - 2 * bw + 0.02, -W / 2 + bw / 2, 0), (bw, H - 2 * bw + 0.02, W / 2 - bw / 2, 0)):
        box((w, h, bh * 2), bant_m, (x, y, T), bevel=bh * 0.9, seg=4)
    # dikis: bandin sirtinda (kenardan 5.5 mm iceride; kutunun silueti bandin icini kapatir) oluk ve ilmekler
    zd = T + bh + 0.0004
    ex, ey = W / 2 - bw / 2, H / 2 - bw / 2
    kal = 0.011
    oluk = [(-ex, ey - kal, ex, ey + kal), (-ex, -ey - kal, ex, -ey + kal), (-ex - kal, -ey, -ex + kal, ey), (ex - kal, -ey, ex + kal, ey)]
    duz_kareler(oluk, baski('#0E1A13', 0.6, 0.6), zd, name="SumenOluk")
    ilmek = []
    boy, ara, en = 0.055, 0.030, 0.009
    x = -ex + 0.02
    while x + boy < ex - 0.02:
        for y in (ey, -ey):
            ilmek.append((x, y - en / 2, x + boy, y + en / 2))
        x += boy + ara
    y = -ey + 0.02
    while y + boy < ey - 0.02:
        for xx in (ex, -ex):
            ilmek.append((xx - en / 2, y, xx + en / 2, y + boy))
        y += boy + ara
    duz_kareler(ilmek, plastik('#CDBB8C', 0.7), zd + 0.0006, name="SumenDikis")
    # temas golgeleri (bandin icindeki yuzeyde)
    if AYAR['temas_golgesi'] > 0:
        for cx, cz, yx, yy in golgeler:
            g = kagit_yuzey(W - 2 * bw - 0.09, H - 2 * bw - 0.09, temas_golgesi(cx, cz, yx, yy, 1.2, 0.5 * AYAR['temas_golgesi']), None, 2, 2, name="Temas")
            _yukari_bak(g).location = (0.0, 0.0, T + 0.0004)


def fis_ciz(FH, no, satirlar, toplam, kat=0, ust_kivrim=0.07, alt_kivrim=0.0, afiyet=True, barkod=True, gorunen=None,
            basamak=None, leke=None, tohum=5):
    """Siparis fisi (termal rulo kagit, 5.8 cm en, FH boy; yerel y yukari = fisin basi). Butun fisler ayni duzende, icerik ve
    boy farkli: marka, siparis no / saat, kalemler (kod, metin, tutar), ayrac cizgisi, TOPLAM, "Afiyet olsun!", barkod.
    Basili sekiller (cizgi, barkod) render'da; yazilar Unity'den (yaz()).
    no: (kod, metin) siparis no satiri. kat: ust uste binen fislerde yukseklik sirasi (0 en altta; z cakismasin).
    ust_kivrim / alt_kivrim: uclarin rulo kivrimi (birim; ust uc son %20'de, alt uc son %30'da kalkar).
    gorunen=(y0, y1): yalniz bu yerel y araligindaki yazilar kaydedilir. Arayuz yazilari resmin USTUNE bindirir, baska bir
    esyanin (fincan, telefon, ustteki fis) altinda kalan yaziyi gizleyemez: ortulen satirlar burada elenir (masa_ciz).
    basamak(x, y): ek yukseklik (fis sumenin kenarina binmisse sumenin ustune cikar). leke=(x, y, r): kagitta soluk,
    kesik kahve halkasi (fincan bir ara orada durmus)."""
    FW = 0.90
    kg = kagit('#F6F3EC', 0.7)
    koyu, gri = baski('#2A2C33'), baski('#70737B')
    KOYU, GRI = '#2A2C33', '#70737B'
    taban = 0.004 + 0.0022 * kat

    def kivrim(x, y):
        t = max(0.0, y / (FH / 2) - 0.80) / 0.20
        a = max(0.0, -y / (FH / 2) - 0.70) / 0.30
        return taban + ust_kivrim * t ** 2.2 + alt_kivrim * a ** 2.0 + (basamak(x, y) if basamak else 0.0)

    _yukari_bak(kagit_yuzey(FW, FH, kg, kivrim, 12 if basamak else 10, max(24, int(round(FH * 23)))))
    z = taban + 0.0015
    ust = FH / 2

    def yz(kod, boy, renk, x, y, hiza='LEFT', kalin=False, metin="", en=0.0):
        if gorunen is None or gorunen[0] <= y <= gorunen[1]:
            yaz(kod, boy, renk, x, y, z, hiza, kalin, 0.0, metin, 0.9, en)

    def duz_parca(w, h, mat, x, y):
        """Basili duz parca (cizgi, barkod cubugu): kagidin o noktadaki yuksekligine oturur."""
        return duz(box((w, h, 0.0006), mat, (x, y, kivrim(x, y) + 0.0015), bevel=0.0))

    yz("", 0.085, KOYU, 0, ust - 0.235, 'CENTER', True, "Order Please")
    yz(no[0], 0.044, GRI, 0, ust - 0.335, 'CENTER', False, no[1])
    y = ust - 0.450
    for kod, metin, tutar in satirlar:
        yz(kod, 0.042, KOYU, -0.38, y, 'LEFT', False, metin, en=0.50)
        yz("", 0.042, KOYU, 0.38, y, 'RIGHT', False, tutar)
        y -= 0.090
    yc = y + 0.025                                   # ayrac cizgisi
    duz_parca(0.76, 0.004, gri, 0, yc)
    yz("toplam", 0.055, KOYU, -0.38, yc - 0.070, 'LEFT', True, en=0.40)
    yz("", 0.055, KOYU, 0.38, yc - 0.070, 'RIGHT', True, toplam)
    if afiyet:
        yz("afiyet", 0.042, GRI, 0, yc - 0.170, 'CENTER', False, en=0.78)
    if barkod and yc - 0.365 - 0.08 > -ust + 0.05:
        rng = random.Random(tohum)
        x = -0.30
        while x < 0.30:
            w = rng.choice((0.006, 0.006, 0.012, 0.018))
            duz_parca(w, 0.16, koyu, x + w / 2, yc - 0.365)
            x += w + rng.choice((0.006, 0.010, 0.014))
    if leke:
        lx, ly, lr = leke
        duz(ring_prism(daire(lr, 72), daire(lr - 0.034, 72), 0.0005, baski('#6B4424', 0.7, 0.34, 0.80, 7.0),
                       loc=(lx, ly, kivrim(lx, ly) + 0.0022), rot=(math.pi / 2, 0, 0), bevel=0.0))


def ms_fis():
    """Fincanin altindaki uzun fis (5.8 x 12 cm): ust ucu ruloya dogru kivrik, alt yarisinin ustunde fincan durur
    (masa_ciz). Fislerin en ustteki: yazilarinin hepsi gorunur (barkodun alt yarisi fincanin altinda)."""
    fis_ciz(1.90, ("fis_no", ""), (("", "2 × Burger", "€13.8"), ("fis_ayran", "", "€2.6"), ("fis_teslimat", "", "€1.5")), "€17.9", kat=2)


def ms_fis_kisa():
    """Telefonla ilk fisin arasinda, yana yatik kisa fis (pizza siparisi); iki ucu hafif kivrik."""
    fis_ciz(1.25, ("", "#4831 · 13:05"), (("", "1 × Pizza", "€9.9"), ("fis_teslimat", "", "€1.5")), "€11.4", kat=1,
            ust_kivrim=0.05, alt_kivrim=0.04, afiyet=False, barkod=False, tohum=8)


def ms_fis_kivrik():
    """Fincanin sag altinda, ust ucu fincanin altinda kalan, alt ucu ruloya donmus fis (doner siparisi). Ust satirlari
    fincanin altinda: yalniz gorunen yazilari kaydedilir. Kagitta soluk bir kahve halkasi."""
    fis_ciz(1.15, ("", "#4826 · 12:18"), (("", "1 × Döner", "€7.2"), ("fis_ayran", "", "€2.6")), "€9.8", kat=0,
            ust_kivrim=0.0, alt_kivrim=0.11, afiyet=False, barkod=False, gorunen=(-0.60, 0.16), leke=(0.12, -0.18, 0.30), tohum=13)


def masaya(S, u, v, aci, fn, yukseklik=0.0):
    """Masaya bir nesne koy: fn() yerel z-yukari ciziminde (z = 0 masa ustu), masanin normali kameraya (-Y). aci resim
    duzleminde donus (yerel +x: aci = 0 saga, pi/2 asagi, -pi/2 yukari). yukseklik: baska bir esyanin ustunde (fatura).
    u199: fn icindeki yaz() cagrilari icin cerceveyi (MASA_CERCEVE) de kurar."""
    global ROOT
    p = snokta(S, u, v, Y_MASA)
    ROOT = bos_nesne("Rk_masa_nesne", (p.x, Y_MASA - yukseklik, p.z), (math.pi / 2, aci, 0))
    MASA_CERCEVE[0] = (S, p.x, p.z, aci, yukseklik)
    try:
        fn()
    finally:
        ROOT = None
        MASA_CERCEVE[0] = None


def masa_ciz(S):
    """Calisma masasi, kutunun altinda yesil deri altlik ve kurye esyalari. Cizilenleri (kutu.png cizilirken gizlenecekler)
    dondurur.
    u196: tabla farkli en ve boyda ceviz citalar (ek yerleri kaydirilmis, aralarinda ince derz); malzeme masa_ahsap.
    Esyalarin yeri oyundaki gorunen alana gore: Unity kutuyu ekranin boyuna oturtur, sahnenin yanlari kirpilir (16:9'da
    sahnenin u = 0.11 - 0.84 araligi gorunur; ust %11 ve alt %16 hic gorunmez).
    u199: uc pencere boyunda (1920x1080, 1928x900, 1456x680) hicbir esya ekran kenarinda kesilmez, arayuzun altina girmez.
    Sol sutun (altligin solundaki 1.8 birim; baslik ile "Puanlari geri al" arasi): ustte telefon, altinda siparis fisi ve
    fisin alt ucunda fincan. Sag sutun: "Nasil calisir?" karti sabit pikselde oldugu icin kucuk pencerede sahnenin v = 0.48'e
    kadar iner; fatura onun altinda (v 0.52 - 0.76), saginda dik duran kalem ve bozuk para sutunu (1080p'de ekranin sag kenarina kadar)."""
    n0, e0 = len(OBJS), len(EKSTRA)
    del YAZILAR[:]
    del CANLI[:]
    t = Y_MASA + D
    xa, xb = S['sol'] * t, (S['sol'] + S['Tw']) * t
    za, zb = (S['ust'] - S['Th']) * t, S['ust'] * t
    gw, gh = (xb - xa) + 6.0, (zb - za) + 6.0
    cx, cz = (xa + xb) / 2, (za + zb) / 2
    tahta = masa_ahsap()
    rng = random.Random(11)
    z = cz - gh / 2
    while z < cz + gh / 2:
        h = rng.uniform(1.05, 1.45)                   # cita eni 7 - 9.5 cm
        x = cx - gw / 2 - rng.uniform(0.0, 3.0)
        while x < cx + gw / 2:
            L = rng.uniform(5.0, 9.5)
            box((L - 0.008, 0.30, h - 0.008), tahta, (x + L / 2, Y_MASA + 0.15, z + h / 2), bevel=0.006, seg=2)
            x += L
        z += h
    box((gw + 8.0, 0.10, gh + 4.0), M('#0B0705', 0.8, 0.0), (cx, Y_MASA + 0.36, cz), bevel=0.0)
    # kutunun altindaki deri altlik
    Lk, Lc = YER['kutu'], YER['cekmece']
    a, b = nokta(Lk['x0'], Lk['y0'], Y_ON), nokta(Lk['x1'], Lk['y1'], Y_ON)
    zalt = nokta(0.5, Lc['y1'], Y_CEK_UST).z
    c0, c1 = nokta(Lc['x0'], Lc['y0'], Y_CEK_UST), nokta(Lc['x1'], Lc['y1'], Y_CEK_UST)
    golgeler = [((a.x + b.x) / 2, (a.z + b.z) / 2, (b.x - a.x) / 2, (a.z - b.z) / 2),
                ((c0.x + c1.x) / 2, (b.z + c1.z) / 2, (c1.x - c0.x) / 2, (b.z - c1.z) / 2)]
    mw, mh = b.x - a.x + 1.6, a.z - zalt + 2.6
    ODA_MERKEZ[0] = ((a.x + b.x) / 2, (a.z + zalt) / 2 + 0.5)   # garajdaki sumenin ortasi buraya oturur (oda_isiklari)
    try:   # u203: deri sumen (kabarik kenar, dikis, asinma) ve temas golgesi; yerel z kameraya
        altta(((a.x + b.x) / 2, Y_MASA, (a.z + zalt) / 2 + 0.5), (math.pi / 2, 0.0, 0.0), lambda: sumen_ciz(mw, mh, golgeler))
    except Exception:
        log("HATA sumen\n" + traceback.format_exc())
    # kurye esyalari (sahne.png koordinati u, v; aci: yerel +x'in resimdeki yonu, 0 saga, pi/2 asagi)
    # u202: sag sutun (v 0.52 - 0.79, 16:9'da u <= 0.84): yatay fatura, alt kenarinin altindan cikan banknot yelpazesi,
    # ustlerinde capraz kalem ve 2'lik; saglarinda bozuk para sutunu. yuk: masadan yukseklik (banknotlarin ustu).
    for ad, u, v, aci, fn, yuk in (("telefon", 0.1716, 0.321, 0.06, ms_telefon, 0.0),
                                   ("fis_kisa", 0.2060, 0.4650, -1.32, ms_fis_kisa, 0.0),
                                   ("fis_kivrik", 0.2120, 0.7480, 0.28, ms_fis_kivrik, 0.0),
                                   ("fis", 0.1700, 0.590, -0.10, ms_fis, 0.0),
                                   ("fincan", 0.1765, 0.664, -0.9, ms_kupa, 0.0),
                                   ("banknotlar", 0.7440, 0.7190, -0.05, ms_banknotlar, 0.0),
                                   ("fatura", 0.7464, 0.6053, 0.03, ms_fatura, 0.0),
                                   ("jeton", 0.7120, 0.7200, 0.4, ms_para_iki, 0.013),
                                   ("kalem", 0.7367, 0.7677, -0.488, ms_kalem, 0.013),
                                   ("paralar", 0.8205, 0.7400, 0.0, ms_paralar, 0.0)):
        try:
            masaya(S, u, v, aci, fn, yuk)
        except Exception:
            log("HATA masa esyasi", ad, "\n" + traceback.format_exc())
    return list(OBJS[n0:]) + list(EKSTRA[e0:])


def isik_bagla(isiklar, alicilar):
    """Isik baglama (Blender 4.0+, Cycles): verilen isiklar yalniz alicilari aydinlatir. Kutunun dolgu isiklari masayi ve
    esyalari aydinlatmasin diye: cilali tablada ve telefon caminda bu genis isiklarin yansimasi sol altta sutlu bir leke
    yapiyordu. Eski Blender'da yoksa atlanir (isiklar herkesi aydinlatir). Koleksiyonu dondurur (temizlik icin) ya da None."""
    kol = None
    try:
        kol = bpy.data.collections.new("Rk_isik_alici")
        for o in alicilar:
            kol.objects.link(o)
        for lo in isiklar:
            lo.light_linking.receiver_collection = kol
        log("isik baglama: %d isik yalniz kutuyu (%d nesne) aydinlatir" % (len(isiklar), len(alicilar)))
        return kol
    except Exception as e:
        log("isik baglama yok (dolgu isiklari masayi da aydinlatir):", e)
        try:
            if kol is not None:
                bpy.data.collections.remove(kol)
        except Exception:
            pass
        return None


def sahne_isiklari():
    """u210: bunlar kutunun isiklari (kutu.png bunlarla cizilir); sahne.png'de lamba kisilir, konisi genisler ve gun isigi
    (sahne.png kendi isigiyla degil, garajin isigiyla cizilir: oda_isiklari, ana()). Lamba rengi garajdaki ampulle ayni.
    Sicak masa lambasi (spot: ortada isik havuzu, kenarlara dogru karanlik), cok hafif soguk dolgu, kapaga ust isik ve
    u192: cekmeceye yandan yumusak sicak dolgu (bolmeler ve nesneler okunsun). Isiklar plakalarin ayna yansima konisinin
    (kameranin cevresi) disinda: plakalar esit parlak kalir. Golgeler yumusak (genis isik kaynaklari).
    u196: sira [lamba, cekmece, dolgu, ust, esya]; cekmece ve dolgu isik baglamayla yalniz kutuya (ana()). "Rk_esya": sag
    alttaki esyalar (fatura, paralar) icin sicak dolgu; masadaki ayna goruntusu resmin alt kenarinin disinda kalir
    (oyunda gorunmeyen serit), tablada yalniz yumusak bir parlama birakir. AYAR['esya_isik'] = 0 ise yok."""
    k, kl = AYAR['kutu_isik'], AYAR['lamba_isik']
    ld = bpy.data.lights.new("Rk_lamba", 'SPOT')
    ld.energy = 4200 * kl
    ld.color = (1.0, 0.80, 0.56)
    ld.spot_size = math.radians(95)
    ld.spot_blend = 0.85
    ld.shadow_soft_size = 0.9
    _MADE['lights'].append(ld)
    lo = bpy.data.objects.new("Rk_lamba", ld)
    SC.collection.objects.link(lo)
    lo.location = (-3.2, -5.2, 4.2)
    look_at(lo, (0.0, 1.0, 0.2))
    cek = add_area("Rk_cekmece", (-7.0, -2.6, -4.6), 160 * k, 4.0, (1.0, 0.86, 0.68))
    look_at(cek, (0.0, 1.0, -2.6))
    liste = [lo, cek,
             add_area("Rk_dolgu", (-12.0, -6.0, -7.0), 250 * k, 6.0, (0.85, 0.90, 1.0)),
             add_area("Rk_ust", (1.0, -1.5, 12.0), 500 * k, 5.0, (1.0, 0.92, 0.82))]
    if AYAR['esya_isik'] > 0:
        es = add_area("Rk_esya", (8.3, -5.0, -9.3), 540 * AYAR['esya_isik'], 5.0, (1.0, 0.88, 0.72))   # u202: 420 -> 540 (fatura soluk kaliyordu)
        look_at(es, (4.5, Y_MASA, -1.5))
        liste.append(es)
    return liste


ODA_OLCEK = 0.065                        # 1 birim kac metre (kurulum_sahne.py > RK_OLCEK)
ODA_SUMEN = (-1.22, -0.36, 0.76)          # garajda sumenin ortasi ve masanin ustu (m)
ODA_MERKEZ = [None]                       # buradaki sumenin ortasi (X, Z); masa_ciz yazar


def oda_nokta(g):
    """Garaj noktasi (x, y, z; m) -> buradaki dunya noktasi. Garajin x'i resmin sagi, y'si (arka duvara dogru) resmin ustu,
    z'si (yukari) kameraya dogru (-Y). Masanin ustu Y_MASA, sumenin ortasi ODA_MERKEZ."""
    cx, cz = ODA_MERKEZ[0] or (0.0, 0.0)
    s = ODA_OLCEK
    return Vector((cx + (g[0] - ODA_SUMEN[0]) / s, Y_MASA - (g[2] - ODA_SUMEN[2]) / s, cz + (g[1] - ODA_SUMEN[1]) / s))


def oda_yon(d):
    return Vector((d[0], -d[2], d[1])).normalized()


def oda_isiklari():
    """sahne.png'nin isigi: "Kurye Sirketini Kur" garajinin isiklari (kurulum_sahne.py > isiklar_kur, ampul_ciz, masa
    lambasi) masanin cercevesine tasinmis olarak: konum, yon, renk, koni ve yumusaklik ayni; uzunluk 1 / ODA_OLCEK ile
    buyudugu icin noktasal ve alan isiklarinin gucu 1 / ODA_OLCEK^2 ile carpilir (masaya dusen aydinlik ayni kalir; gunes
    birimden bagimsiz). Degerler AYAR oda_* (kurulum_sahne.py > AYAR ile ayni tutulur). Olusturulan isik nesnelerini dondurur."""
    s = ODA_OLCEK
    k = 1.0 / (s * s)
    liste = []

    def ekle(ad, tip, guc, renk):
        ld = bpy.data.lights.new(ad, tip)
        ld.energy = guc
        ld.color = renk
        _MADE['lights'].append(ld)
        lo = bpy.data.objects.new(ad, ld)
        SC.collection.objects.link(lo)
        liste.append(lo)
        return ld, lo

    def yonelt(lo, d):
        lo.rotation_euler = oda_yon(d).to_track_quat('-Z', 'Y').to_euler()

    if AYAR['oda_gunes'] > 0:   # sabah gunesi: sol duvardaki kapidan, alcak ve sicak
        ld, lo = ekle("Rk_oda_gunes", 'SUN', AYAR['oda_gunes'], (1.0, 0.86, 0.66))
        try:
            ld.angle = math.radians(1.6)
        except Exception:
            pass
        yuk, az = math.radians(25.0), math.radians(25.0)
        yonelt(lo, (math.cos(yuk) * math.cos(az), math.cos(yuk) * math.sin(az), -math.sin(yuk)))
        lo.location = oda_nokta((-8.0, -4.0, 5.0))
    if AYAR['oda_ampul'] > 0:   # tavandan sarkan yesil emaye abajurlu ampul (masanin onunde)
        ld, lo = ekle("Rk_oda_ampul", 'SPOT', AYAR['oda_ampul'] * k, (1.0, 0.80, 0.56))
        ld.spot_size, ld.spot_blend, ld.shadow_soft_size = math.radians(155), 0.5, 0.04 / s
        lo.location = oda_nokta((-1.15, -0.95, 2.445))
        yonelt(lo, (0.0, 0.0, -1.0))
    if AYAR['oda_masa_lambasi'] > 0:   # masanin solundaki yayli masa lambasi (kendisi kadrajda yok, isigi masaya duser)
        hd = Vector((0.62, -0.42, -0.66)).normalized()
        lp = Vector((-1.74 + 0.125, -0.22 - 0.056, 0.76 + 0.408)) + hd * 0.105
        ld, lo = ekle("Rk_oda_masa_lambasi", 'SPOT', AYAR['oda_masa_lambasi'] * k, (1.0, 0.78, 0.52))
        ld.spot_size, ld.spot_blend, ld.shadow_soft_size = math.radians(115), 0.6, 0.03 / s
        lo.location = oda_nokta(tuple(lp))
        yonelt(lo, tuple(hd))
    for ad, guc, renk, yer, hedef, en, boy in (
            ("Rk_oda_kapi", AYAR['oda_kapi'], (0.78, 0.88, 1.0), (-3.9, -2.5, 1.3), (0.0, -2.0, 1.0), 4.0, 2.2),
            ("Rk_oda_dolgu", AYAR['oda_dolgu'], (1.0, 0.93, 0.84), (1.0, -8.6, 2.6), (0.0, 0.0, 1.2), 6.0, 2.5)):
        if guc <= 0:
            continue
        ld, lo = ekle(ad, 'AREA', guc * k, renk)
        ld.shape = 'RECTANGLE'
        ld.size, ld.size_y = en / s, boy / s
        lo.location = oda_nokta(yer)
        yonelt(lo, tuple(hedef[i] - yer[i] for i in range(3)))
    return liste


def oda_kabugu():
    """Garajin isigi kesen / yansitan kabugu (kurulum_sahne.py > oda_ciz): tavan, sag duvar, kameranin arkasindaki duvar, sol
    duvar (kapi boslugu y -4.6 .. -0.55, z 0 .. 2.35), kapi kasasi ve vasistas citalari. Kameraya gorunmez (yalniz isigi
    keser, yansitir; gok yalniz kapidan girer). Arka duvar garajda y = 0'da; buradaki masa garajinkinden genis oldugu icin
    resmin ust kismini golgelemesin diye 0.9 m geride. Olusturulan nesneleri dondurur."""
    sv, tv = M('#C9BEAA', 0.9, 0.0), M('#D6D0C4', 0.9, 0.0)
    kasa = M('#3A3D40', 0.6, 0.0)
    nes = []

    def kutu_g(x0, x1, y0, y1, z0, z1, mat):
        a, b = oda_nokta((x0, y0, z0)), oda_nokta((x1, y1, z1))
        lo, hi = Vector([min(a[i], b[i]) for i in range(3)]), Vector([max(a[i], b[i]) for i in range(3)])
        ob = box(tuple(hi - lo), mat, tuple((lo + hi) / 2), bevel=0.0, name="Rk_oda")
        try:
            ob.visible_camera = False
        except Exception:
            try:
                ob.cycles_visibility.camera = False
            except Exception:
                pass
        nes.append(ob)

    kutu_g(-3.78, 4.4, -9.5, 1.2, 3.0, 3.2, tv)          # tavan
    kutu_g(-3.78, 4.4, 0.9, 1.2, -0.3, 3.2, sv)          # arka duvar (geride)
    kutu_g(-3.78, 4.4, -9.5, -9.2, -0.3, 3.2, sv)        # kameranin arkasindaki duvar
    kutu_g(4.2, 4.4, -9.5, 1.2, -0.3, 3.2, sv)           # sag duvar
    kutu_g(-3.78, -3.6, -0.55, 1.2, -0.3, 3.2, sv)       # sol duvar: kapinin arkasi
    kutu_g(-3.78, -3.6, -9.5, -4.6, -0.3, 3.2, sv)       # sol duvar: kapinin onu
    kutu_g(-3.78, -3.6, -4.6, -0.55, 2.35, 3.2, sv)      # kapinin ustu
    kutu_g(-3.74, -3.64, -4.6, -0.55, 1.95, 2.0, kasa)   # kasa
    for y in (-3.75, -2.9, -2.05, -1.2):                 # vasistas citalari
        kutu_g(-3.72, -3.66, y - 0.018, y + 0.018, 2.0, 2.35, kasa)
    return nes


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


def tema_yaz(ad):
    """Tam kalite uretimden sonra etkin temanin adini yerlesim.json > tema'ya yazar (yalniz o alan; dosyanin gerisi aynen
    kalir). UiRozetPanosu.cs panoya "rk-tema-<ad>" sinifini ekler, RozetKutusu.uss fiyat hapi / levha renklerini uydurur."""
    try:
        with open(YERLESIM_YOLU, encoding="utf-8") as fh:
            metin = fh.read()
        yeni, n = re.subn(r'("tema"\s*:\s*")[^"]*(")', lambda m: m.group(1) + ad + m.group(2), metin, count=1)
        if n == 0:
            yeni, n = re.subn(r'("surum"\s*:\s*\d+\s*,)', lambda m: m.group(1) + '\n  "tema": "%s",' % ad, metin, count=1)
        if n and yeni != metin:
            with open(YERLESIM_YOLU, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(yeni)
            log("yerlesim.json > tema:", ad)
        elif not n:
            log("UYARI: yerlesim.json'a tema yazilamadi (surum alani yok)")
    except Exception as e:
        log("UYARI: yerlesim.json'a tema yazilamadi:", e)


def ana():
    global SC, ROOT, K, D, ORAN
    ayar_oku()
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(CIKTI, exist_ok=True)
    with open(YERLESIM_YOLU, encoding="utf-8") as fh:
        YER.update(json.load(fh))
    secim = set(s.strip() for s in os.environ.get("KURYE_HUD_SADECE", "").split(",") if s.strip())
    # u206: kutu temasi ve tema onizlemeleri
    tema_adi = (os.environ.get("KURYE_KUTU_TEMA", "").strip() or str(AYAR.get('kutu_tema') or "klasik")).lower()
    onizleme = bool(AYAR.get('onizleme')) or os.environ.get("KURYE_KUTU_ONIZLEME", "").strip().lower() not in ("", "0", "false", "hayir")
    oniz_klasor = os.path.join(OUT_DIR, "onizleme")
    oniz_kopya = os.path.join(_kok, "Tools", "Blender", "_onizleme") if _kok else None
    if onizleme:   # butun temalar, kucuk ve dusuk ornekli; oyunun dosyalari degismez
        isler = [(ad, os.path.join(oniz_klasor, ad + ".png")) for ad in TEMALAR]
        os.makedirs(oniz_klasor, exist_ok=True)
    else:
        isler = [(tema_adi, None)]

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
        # u192: dokular agirlasti; sekme sayilari ve uyarlamali ornekleme render suresini AYAR'daki ornek sayilariyla makul tutar
        for ad, deger in (("use_adaptive_sampling", True), ("adaptive_threshold", 0.02), ("max_bounces", 8),
                          ("diffuse_bounces", 3), ("glossy_bounces", 4), ("transmission_bounces", 4),
                          ("transparent_max_bounces", 8), ("caustics_reflective", False), ("caustics_refractive", False)):
            try:
                setattr(SC.cycles, ad, deger)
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
        if onizleme:
            kutu_iste, sahne_iste = False, True
        for is_tema, oniz_yol in (isler if (kutu_iste or sahne_iste) else []):
            etkin_tema = tema_sec(is_tema)
            log("kutu temasi:", etkin_tema, "(onizleme)" if oniz_yol else "")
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
            alici_kol = None
            try:
                kutu_ciz()
                kutu_nesneleri = list(OBJS)
                S = sahne_kamera()
                masa = masa_ciz(S)
                if AYAR['isik_bagla']:   # u196: cekmece ve dolgu isiklari yalniz kutuya (masada / camda yansimalari kalmasin)
                    alici_kol = isik_bagla(isiklar[1:3], kutu_nesneleri)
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
                    # garajin isigi (dosya basi "Garajin isigi"): kutunun lambasi, ust ve esya isiklari kapanir; cekmece
                    # ve dolgu (yalniz kutuya bagli) kisilir; garajin isiklari, kabugu, goku ve gorunum donusumu gelir
                    eski_guc = [lo.data.energy for lo in isiklar]
                    for ix, lo in enumerate(isiklar):
                        lo.data.energy = eski_guc[ix] * (float(AYAR['kutu_dolgu_sahne']) if ix in (1, 2) else 0.0)
                    oda = oda_isiklari() + oda_kabugu()
                    if bg:
                        bg.inputs[0].default_value = (0.55, 0.72, 1.0, 1)
                        bg.inputs[1].default_value = AYAR['oda_gok']
                    eski_vt = SC.view_settings.view_transform
                    for vt in (AYAR['sahne_gorunum'], 'Filmic', 'Standard'):
                        try:
                            SC.view_settings.view_transform = vt
                            break
                        except Exception:
                            pass
                    if oniz_yol:   # u206: tema onizlemesi (yazilar Unity'den bindirildigi icin burada yok)
                        en = int(AYAR['onizleme_en'])
                        ciz(oniz_yol, en, int(round(en * S['Sh'] / float(S['Sw']))), int(AYAR['onizleme_ornek']))
                        if oniz_kopya:
                            try:
                                os.makedirs(oniz_kopya, exist_ok=True)
                                shutil.copyfile(oniz_yol, os.path.join(oniz_kopya, etkin_tema + ".png"))
                            except Exception as e:
                                log("onizleme kopyalanamadi:", e)
                    else:
                        yol = os.path.join(CIKTI, "sahne.png")
                        ciz(yol, S['Sw'], S['Sh'], AYAR['ornek_sahne'])
                        yazilari_kaydet(S)   # u199: dile gore degisen yazilarin yeri (Unity bindirir)
                        tema_yaz(etkin_tema)   # u206: arayuz renkleri temaya uysun (yerlesim.json > tema)
                        mb = os.path.getsize(yol) / 1048576.0
                        log("sahne.png %.1f MB" % mb + ("  UYARI: 10 MB'tan buyuk, cfg.json'da sahne boyunu kucult" if mb > 10 else ""))
                    r.film_transparent = True
                    r.image_settings.color_mode = 'RGBA'
                    SC.view_settings.exposure = AYAR['pozlama']
                    cd.lens, cd.shift_x, cd.shift_y = AYAR['lens'], 0.0, 0.0
                    for ix, lo in enumerate(isiklar):
                        lo.data.energy = eski_guc[ix]
                    for o in oda:
                        o.hide_render = True
                    try:
                        SC.view_settings.view_transform = eski_vt
                    except Exception:
                        pass
                    if bg:
                        bg.inputs[0].default_value = (0.25, 0.20, 0.16, 1)
                        bg.inputs[1].default_value = 0.06
                log("ok kutu/sahne %d nesne %.1fs" % (len(OBJS), time.time() - t1))
            except Exception:
                log("HATA kutu/sahne\n" + traceback.format_exc())
            clear_icon()
            ekstra_temizle()
            yazi_temizle()
            isiklari_sil(isiklar)
            try:
                if alici_kol is not None:
                    bpy.data.collections.remove(alici_kol)
            except Exception as e:
                log("isik koleksiyonu silinemedi:", e)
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
            if onizleme or not istendi(kod, "rozetler"):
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
            if onizleme or not istendi(kod, "nesneler"):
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
        yazi_temizle()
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
        log("ROZET KUTUSU BITTI ->", (oniz_klasor + (" ve " + oniz_kopya if oniz_kopya else "")) if onizleme else CIKTI)


try:
    ana()
except Exception:
    log("FATAL\n" + traceback.format_exc())
    raise
