# -*- coding: utf-8 -*-
"""Order Please (Kurye Tycoon) - "Kayitli oyunlar" ekraninin sahnesi (uc klips pano = uc kayit yuvasi).
Unity: Kurye Tycoon > Blender > Kayitlar sahnesini uret (Editor/BlenderCalistir.cs). Blender arka planda (-b) calisir; Text
Editor'den de olur. Oyunda gercek zamanli 3D yok: UiKayitlarSahne.cs bu PNG'leri ust uste dizer, kayit kartlarinin icerigini
(arma, ad, gun, kasa, dugmeler) kagitlarin ustune yazar.

Sahne: ana menu, kurulum ekrani ve odul duvariyla AYNI kucuk kurye garaji; bu duvar ana menu kamerasinin ARKASINDAKI duvar
(garaj planinda y = ODA_Y_ON: oteki uc duvar kepenk, kurulum duvari ve odul duvari). Kamera duvara DIK bakar (kagitlar resimde
duz dikdortgen: arayuz yazisi perspektifsiz, tam kenarlara oturur) ve yakin plandir (kagit ~365 x 547 piksel: kart okunur).
  - duvarda yatay tahtalardan ahsap pano, ustunde civilere asili uc klips pano (sunta levha, metal klips, tel aski).
    Her klipste bir dosya (kagittan biraz buyuk karton, sag kenarinda tirnak) ve ustunde duz bir kagit; kagidin ustunde klipsin
    hemen altinda basili bir bant ve ince bir cizgi.
  - solda: duvarda anahtar askiligi (farkli boyda, etiketli anahtarlar), altinda eski sigorta kutusu, galvaniz elektrik borusu
    ve ISIK ANAHTARI (arayuzde tiklanir), onde sac dosya dolabinin ustu (yaslanmis dik klasorler, yatik klasor yigini, kagitlar,
    bant rulosu, kalem, termos); sagda: duvar takvimi, altinda civide kasket, priz ve kablo kanali, sag ustte emaye abajurlu
    calisma lambasi (sicak isik havuzu), onde koli yigini (en usttekinin agzi acik, icinden evrak tasiyor); panonun altinda duvar
    boyunca sarkan kablo, ortada alttan giren ofis sandalyesinin arkaligi (ustunde is yelegi), en altta yesil yagli boya kusagi.
  - DAGINIKLIK: ahsap panonun kenarlarinda ignelenmis / bantlanmis post-it'ler, kartvizitler, fisler, fotograf, yirtik
    kagit koseleri, bant parcalari, bos raptiyeler, zimba telleri; tahtalarin uclari ayni hizada degil, bir vida eksik; duvarda
    catlaklar ve boya yamasi. Yerleri GEOMETRI'deki sabitlerde (KYS_NOTLAR ...); kys_daginik_kontrol hicbirinin klips panolara,
    klipslere, tirnaklara, anahtar / takvim kesitlerine, guvenli alana girmedigine sayisal olarak bakar (Blender'siz de).
  Yer (zemin) kadrajda yok: kartlarin okunmasi icin yakin plan secildi; "yerde koli" kadraja alttan giren koli yigini oldu
  (cop kovasi gibi yerde duran alcak esya bu kadraja giremez).

ISIK ANAHTARI: arayuz odayi kendisi karartir (ikinci tam kare yok: cizim suresi ayni kalir); betik yalniz iki kucuk yama cizer
(ky_yamalari_ciz, saniyeler): kolun "kapali" hali ve sonuk calisma lambasi. Yerleri yerlesim.json > canli (isikAnahtari,
anahtarYama, lambaYama).

SIRKET RENGI (yuva basina): dosya + bant ANA, bandin altindaki cizgi IKINCIL malzeme (notr gri: kurulum_sahne.py > boyanir).
Kurulumdaki maske cizimi (maske_ciz: ana kirmizi, ikincil yesil, gerisi holdout) bir kez yapilir, maske yuvalara SUTUN olarak
bolunur (yuvalar yatayda ayrik) ve alti saydam katman yazilir. Arayuz dolu yuvayi kaydin sirket renklerine, bos yuvayi notr
karton rengine boyar (bos dosya, bos kagit).

Malzemeler, geometri yardimcilari, koli, isik / cizim / maske / katman yazicilari kurulum_sahne.py'den; boyali sac, takvim
cizgisi (cizgi), duvar kusagi (duvar_kusagi) ana_menu_garaj.py'den gelir: ana_menu_garaj.py'nin sonundaki "ana()" cagrisindan
onceki kismi BU betigin ad alaninda calistirilir (o da kurulum_sahne.py'yi ayni sekilde yukler; iki dosya da degismez, orada
yapilan malzeme degisikligi buraya da yansir). Kamera ve isik dili ayni (Cycles, AgX, pozlama, alan derinligi, gurultu giderme).

Ciktilar (Resources/UI/Kayitlar/; PNG .meta'larini Unity uretir, ice aktarma ayari Editor/ArayuzDokuAyari.cs):
  sahne.png                       opak sahne (AYAR genislik x yukseklik; varsayilan 1920 x 1080)
  katman_yuva<N>_ana.png          saydam, kirpilmis: N. yuvanin dosyasi ve bandi (N = 1..3)
  katman_yuva<N>_ikincil.png      saydam, kirpilmis: N. yuvanin bant cizgisi
  yama_anahtar_kapali.png         isik anahtarinin kolu "kapali" konumda (kucuk yama, kenarlari yumusak saydam)
  yama_lamba_sonuk.png            calisma lambasi sonuk (kucuk yama)
  yerlesim.json                   BU BETIK YAZAR: kagitlarin, bantlarin, katmanlarin resimdeki yeri (0-1; x saga, y asagi),
                                  "cover" hizasi, guvenli alan. UiKayitlarSahne.cs okur. Elle degistirme.
                                  "canli": hareketli arayuz katmanlarinin (UiKayitlarCanli.cs) tutundugu yerler: calisma
                                  lambasi, anahtarlar, takvimin kosesi, klips panolar (kys_canli).
Ayar: ~/FoxCourier/hud_icons_final/kayitlar_sahne/cfg.json (AYAR anahtarlari; ornek: {"pozlama": 0.45, "ampul": 90, "ornek": 128}).
Hizli deneme: KURYE_HUD_SADECE=hizli (yari boy, az ornek; ayni dosyalara yazar).
YALNIZ YERLESIM (render yok, saniyeler): KURYE_KAYITLAR_SADECE=yerlesim (Unity: Kurye Tycoon > Blender > Kayitlar sahnesi:
yalniz yerlesim). Sahne kurulmaz; kagit / bant dikdortgenleri ve guvenli alan asagidaki sabitlerden yeniden hesaplanir,
diskteki yerlesim.json'un katmanlar dizisi ve bant isiklari oldugu gibi kalir. Klips panolarin yeri / kamera degistiyse
resimler eskir: tam uretim gerekir. GEOMETRI bolumu saf Python oldugu icin ayni is Blender'siz de yapilir (bolumu calistirip
kys_eski_yerlesim + kys_yerlesim_yaz cagirmak yeter).
YALNIZ ISIK ANAHTARI YAMALARI (sahne kurulur, tam kare ve maske cizilmez; ~1 dk): KURYE_KAYITLAR_SADECE=anahtar. Diskteki
sahne.png bu betigin AYNI haliyle uretilmis olmali (yama tabana oturmaz yoksa).
Olcu metre; x saga, z yukari, kamera -Y'den +Y'ye dik bakar (duvar y = 0).
"""
import os
import math
import json

# ================================================================== GEOMETRI (saf Python; Blender gerekmez)
# Bu bolum (KYS-GEOMETRI-BASLA .. KYS-GEOMETRI-BITTI) yalniz math kullanir: Blender'siz sayisal kontrol bu bolumu calistirir
# (kamera izdusumu ile kagit dikdortgenleri dogru mu, guvenli alan 4:3'e sigiyor mu). Sahne cizimi AYNI sabitleri kullanir.
# KYS-GEOMETRI-BASLA
KYS_YUVA = 3
# Kamera: (x, y, z), +Y'ye dik bakar. KYS_TW: yatay tanjant genisligi (duvarda ~1.89 m); KYS_A_UST: ust kenarin egimi.
KYS_KAM = (0.0, -3.2, 1.60)
KYS_TW = 0.592
KYS_A_UST = 0.1344
# Ahsap pano (duvarda): x, z sinirlari; on yuzu y = KYS_PANO_Y
KYS_PANO = dict(x0=-0.70, x1=0.70, z0=1.13, z1=1.93)
KYS_PANO_Y = -0.026
# Klips panolar: merkez x'leri; levha (sunta), dosya, kagit (merkez z = KYS_KAGIT_Z)
KYS_YUVA_X = (-0.44, 0.0, 0.44)
KYS_LEVHA = dict(g=0.40, z0=1.195, z1=1.815)
KYS_KAGIT = dict(g=0.36, y=0.54)
KYS_KAGIT_Z = 1.495
KYS_DOSYA = dict(yan=0.0125, alt=0.0125, ust=0.005, tirnak_g=0.020, tirnak_z0=0.105, tirnak_z1=0.205)
# y duzlemleri (kameraya dogru eksi): levha onu, dosya onu, kagit onu, baski (bant ve cizgi) onu
KYS_Y_LEVHA = KYS_PANO_Y - 0.007
KYS_Y_DOSYA = KYS_Y_LEVHA - 0.0015
KYS_Y_KAGIT = KYS_Y_DOSYA - 0.0030
KYS_Y_BASKI = KYS_Y_KAGIT - 0.0002
# Bant (kagidin ust kenarindan asagi; klipsin cenesinin altinda) ve altindaki ince cizgi
KYS_BANT = dict(ust=0.045, alt=0.097)
KYS_CIZGI = dict(ust=0.1000, alt=0.1055)
KYS_KLIPS_UST = 1.862        # klipsin kolunun ust ucu (guvenli alanin ust siniri)
KYS_HIZA = (0.5, 0.25)       # pencere resimden genis / darken tasan kismin ne kadari soldan / ustten kirpilir
# Cevredeki esyalar (cizimleri asagida: ky_anahtarlik_ciz, ky_takvim_ciz, ky_lamba_ciz AYNI sabitleri kullanir). Arayuzun
# hareketli katmanlari (UiKayitlarCanli.cs) yerlerini bunlardan alir: kys_canli -> yerlesim.json > canli.
KYS_LEVHA_KOSE = 0.014       # sunta levhanin kose yaricapi
KYS_CIVI_Z = 0.036           # klips panonun asildigi civi: levhanin ust kenarindan bu kadar yukarida (panonun sallanma / olcek ekseni)
# Anahtar askiligi: ahsap cita (x0, x1, z0, z1; on yuzu y = KYS_ASKI_Y) ve kancalardaki anahtarlar (x, etiket rengi, egim, boy)
KYS_ASKI = dict(x0=-0.94, x1=-0.80, z0=1.790, z1=1.826)
KYS_ASKI_Y = -0.016
KYS_ANAHTARLAR = ((-0.915, '#C8331F', 0.10, 0.062), (-0.870, '#2F5E8C', -0.07, 0.036), (-0.825, '#D9A22E', 0.05, 0.050))
KYS_ANAHTAR_Y = -0.0325      # anahtarlarin ve etiketlerin durdugu duzlem
# Duvar takvimi: sayfa (x0, x1, z0, z1; on yuzu y = KYS_TAKVIM_Y). Gun izgarasi 7 x 5: kys_takvim_izgara.
KYS_TAKVIM = dict(x0=0.745, x1=0.925, z0=1.46, z1=1.74)
KYS_TAKVIM_Y = -0.017
# Calisma lambasi: abajurun tepesi ve isigin baktigi nokta (duvarda); ampul tepeden 0.04, abajurun agzi 0.095 m ileride
KYS_LAMBA = (0.80, -0.30, 1.905)
KYS_LAMBA_HEDEF = (0.50, -0.02, 1.36)
KYS_LAMBA_AGIZ = 0.095
# Isik anahtari (duvarda, galvaniz borunun altindaki beyaz kutu; arayuzde TIKLANIR: UiKayitlarCanli.cs odayi karartir).
# Kutu (x0, x1, z0, z1; duvardan KYS_SALTER_D kadar cikik) ve kol (rocker: g x y, merkezi z; egim: radyan, acikken ustu
# iceride). "Kapali" kol ve sonuk lamba tam uretimde kucuk yamalar olarak ayrica cizilir (kys_yama_alanlari).
KYS_BORU_X = -0.75
KYS_SALTER = dict(x0=-0.79, x1=-0.71, z0=1.40, z1=1.51)
KYS_SALTER_D = 0.035
KYS_SALTER_KOL = dict(g=0.030, y=0.050, z=1.455, egim=0.14)
KYS_YAMA_PAY = 0.014         # yamalarin nesnenin cevresindeki payi (m)

# ------------------------------------------------------------------ daginiklik: yerler burada, cizim asagida
# Hepsi korunan yerlerin DISINDA durur (kys_daginik_kontrol sayisal olarak bakar; Blender'siz de calisir): klips panolarin
# levhalari (fare ustundeyken %1,2 buyur), klipsler, dosya tirnaklari, anahtar ve takvim kesitleri, isik anahtari, lamba yamasi;
# kameraya yakin esyalar (dolabin ustu, sandalye, koliler) guvenli alanin (uc klips pano) altinda kalir.
# Ahsap panoya ve kenarlarina ignelenmis / bantlanmis kagitlar: (tur, x, z, en, boy, aci derece, renk, tutturma). x, z merkez;
# tur: 'postit' | 'kart' (kartvizit) | 'fis' (kasa fisi) | 'liste' (yazili kagit) | 'foto' | 'yirtik' (ignenin altinda kalmis
# kagit kosesi) | 'bant' (bant parcasi). tutturma: raptiye rengi (hud PAL adi) ya da 'bant' / '' (yok).
KYS_NOTLAR = (
    ('postit', -0.615, 1.877, 0.075, 0.075, -5.0, '#F5E27A', 'red'),
    ('kart', -0.270, 1.868, 0.085, 0.050, 4.0, '#F1ECE0', 'blue'),
    ('foto', -0.155, 1.886, 0.078, 0.092, -7.0, '#FAF8F2', 'bant'),
    ('postit', 0.165, 1.873, 0.075, 0.075, 8.0, '#F2A9B8', 'gold'),
    ('kart', 0.300, 1.890, 0.085, 0.050, -3.0, '#E9E2CF', 'green'),
    ('yirtik', 0.585, 1.895, 0.046, 0.040, 12.0, '#EDE7D8', 'red'),
    ('bant', 0.622, 1.852, 0.050, 0.018, -20.0, '#D8C9A0', ''),
    ('fis', -0.676, 1.600, 0.040, 0.130, 2.0, '#F6F3EC', 'gold'),
    ('yirtik', -0.675, 1.445, 0.034, 0.030, -15.0, '#F5E27A', 'blue'),
    ('bant', -0.674, 1.330, 0.016, 0.040, 6.0, '#D8C9A0', ''),
    ('postit', 0.690, 1.745, 0.070, 0.070, 6.0, '#BFE0C2', 'red'),
    ('kart', 0.688, 1.370, 0.050, 0.085, -4.0, '#F1ECE0', 'bant'),
    ('fis', 0.679, 1.240, 0.042, 0.110, -3.0, '#F6F3EC', 'blue'),
    ('fis', -0.260, 1.105, 0.058, 0.150, 3.0, '#F6F3EC', 'red'),
    ('fis', -0.215, 1.095, 0.052, 0.120, -6.0, '#F2EDE0', 'green'),
    ('postit', 0.020, 1.142, 0.075, 0.075, -4.0, '#F5E27A', 'bant'),
    ('liste', 0.360, 1.100, 0.105, 0.148, 2.0, '#F4EFE3', 'gold'),
)
# Tahtada bos duran raptiyeler (x, z, renk) ve eski zimba telleri (x, z, aci derece)
KYS_IGNELER = ((-0.220, 1.300, 'green'), (0.221, 1.455, 'red'), (-0.545, 1.905, 'blue'), (0.455, 1.160, 'gold'), (-0.668, 1.215, 'red'))
KYS_ZIMBALAR = ((-0.44, 1.905, 10.0), (-0.41, 1.898, -35.0), (0.03, 1.905, 80.0), (0.47, 1.900, 5.0), (-0.672, 1.74, 60.0),
                (0.676, 1.50, -20.0), (-0.52, 1.160, 15.0), (0.19, 1.165, -50.0), (0.61, 1.158, 30.0))
# Duvar: eski sigorta kutusu (anahtarlarin altinda; D: duvardan cikintisi), priz (kablo buna takili) ve altinda kablo kanali,
# civide asili kasket (civinin yeri; kasket asagi sarkar), panonun ustunde yatay kablo kanali (z)
KYS_SIGORTA = dict(x0=-0.935, x1=-0.815, z0=1.455, z1=1.635)
KYS_SIGORTA_D = 0.065
KYS_PRIZ = dict(x=0.760, z=1.180, b=0.070)
KYS_SAPKA = dict(x=0.862, z=1.415, r=0.085)
KYS_KANAL_Z = 1.978
# Sac dolabin ustu (z = KYS_DOLAP_UST). Dik klasorler: (donme kosesinin x'i, sirtin y'si, boy, en, yatis derece (+: ustu saga),
# kapak rengi, etiket rengi, etiket egimi derece, etiket turu 'kagit' | 'bant' | 'yok'). Yatik klasor yigini: (merkez x, y, taban z,
# uzunluk, en (kalinlik), donus derece, renk). Termos: (x, y, yaricap, boy).
KYS_DOLAP_UST = 1.02
KYS_KLASOR_D = 0.245
KYS_KLASORLER = (
    (-0.8895, -0.285, 0.305, 0.055, -1.2, '#1F3A5C', '#F3EEDF', 2.5, 'kagit'),
    (-0.7765, -0.272, 0.292, 0.055, 1.0, '#1C1D21', '#D8C9A0', -4.0, 'bant'),
    (-0.7240, -0.292, 0.310, 0.055, -9.0, '#6E1F24', '#EFE6CC', 5.0, 'kagit'),
)
KYS_YATIK = (
    (-0.522, -0.175, KYS_DOLAP_UST, 0.270, 0.058, 4.0, '#3F5B4A'),
    (-0.515, -0.168, KYS_DOLAP_UST + 0.058, 0.270, 0.045, -6.0, '#8C7A55'),
)
KYS_TERMOS = (-0.445, -0.370, 0.036, 0.175)
# Ofis sandalyesi (sirti kameraya; yalniz arkaliginin ustu kadraja alttan girer, ustune is yelegi atilmis): arkaligin merkezi,
# en, boy, kalinlik, arkaya yatis ve donus (radyan)
KYS_SANDALYE = dict(x=0.27, y=-0.58, z=0.995, g=0.46, b=0.35, k=0.045, yatis=0.12, rz=0.17)
# Sagdaki koli yigininin en ustundeki ACIK koli: taban merkezi, en, derinlik, boy, donus (radyan), kapak boyu ve iceriginin
# koli agzindan tasmasi
KYS_ACIK_KOLI = dict(x=0.80, y=-0.34, z=0.788, w=0.36, d=0.30, h=0.30, rz=0.08, kapak=0.13, tasma=0.085)


def kys_th(px_x, px_y):
    return KYS_TW * float(px_y) / float(px_x)


def kys_resimde(x, y, z, th):
    """Dunya noktasi -> resim koordinati (u saga, v asagi, 0-1). kurulum_sahne.py > resimde ile ayni hesap."""
    t = y - KYS_KAM[1]
    return (0.5 + (x - KYS_KAM[0]) / (KYS_TW * t), (KYS_A_UST - (z - KYS_KAM[2]) / t) / th)


def kys_yuva_kutulari(i):
    """i. yuvanin dunya dikdortgenleri (x0, x1, z0, z1): levha, dosya, kagit, bant, cizgi."""
    cx = KYS_YUVA_X[i]
    kg, ky = KYS_KAGIT['g'], KYS_KAGIT['y']
    kx0, kx1 = cx - kg / 2.0, cx + kg / 2.0
    kz0, kz1 = KYS_KAGIT_Z - ky / 2.0, KYS_KAGIT_Z + ky / 2.0
    d = KYS_DOSYA
    return dict(
        levha=(cx - KYS_LEVHA['g'] / 2.0, cx + KYS_LEVHA['g'] / 2.0, KYS_LEVHA['z0'], KYS_LEVHA['z1']),
        dosya=(kx0 - d['yan'], kx1 + d['yan'], kz0 - d['alt'], kz1 + d['ust']),
        kagit=(kx0, kx1, kz0, kz1),
        bant=(kx0, kx1, kz1 - KYS_BANT['alt'], kz1 - KYS_BANT['ust']),
        cizgi=(kx0, kx1, kz1 - KYS_CIZGI['alt'], kz1 - KYS_CIZGI['ust']))


def kys_alan(k, y, th):
    """Duvara paralel dunya dikdortgeni (x0, x1, z0, z1; duzlemi y) -> resimdeki yeri (u0, v0, u1, v1)."""
    u0, v0 = kys_resimde(k[0], y, k[3], th)
    u1, v1 = kys_resimde(k[1], y, k[2], th)
    return (u0, v0, u1, v1)


def kys_sutunlar(th):
    """Maskeyi yuvalara bolen sutun sinirlari (u; KYS_YUVA + 1 deger): bir dosyanin sag ucu (tirnak dahil) ile sonraki
    dosyanin sol kenari arasindaki boslugun ortasi, uclarda 0 ve 1."""
    sinir = [0.0]
    for i in range(KYS_YUVA - 1):
        sag = kys_yuva_kutulari(i)['dosya'][1] + KYS_DOSYA['tirnak_g']
        sol = kys_yuva_kutulari(i + 1)['dosya'][0]
        sinir.append(kys_resimde((sag + sol) / 2.0, KYS_Y_DOSYA, KYS_KAGIT_Z, th)[0])
    return sinir + [1.0]


def kys_guvenli(th):
    """Her pencere oraninda gorunmesi gereken alan: uc levha (klipsin ustunden levhanin altina), kucuk payla."""
    a = kys_yuva_kutulari(0)['levha']
    b = kys_yuva_kutulari(KYS_YUVA - 1)['levha']
    u0, v0 = kys_resimde(a[0], KYS_Y_LEVHA, KYS_KLIPS_UST, th)
    u1, v1 = kys_resimde(b[1], KYS_Y_LEVHA, a[2], th)
    return (u0 - 0.006, v0 - 0.006, u1 + 0.006, v1 + 0.008)


def kys_takvim_izgara():
    """Takvimin gun izgarasi (gx0, gx1, gz0, gz1) ve hucre boyu (cw, ch): 7 sutun x 5 satir, ust satir gz1'de."""
    T = KYS_TAKVIM
    h = T['z1'] - T['z0']
    gx0, gx1, gz0, gz1 = T['x0'] + 0.01, T['x1'] - 0.01, T['z0'] + 0.012, T['z1'] - h * 0.50
    return gx0, gx1, gz0, gz1, (gx1 - gx0) / 7.0, (gz1 - gz0) / 5.0


def _kys_kirp(a):
    return min(1.0, max(0.0, a))


def kys_canli(px_x, px_y):
    """Hareketli arayuz katmanlarinin (UiKayitlarCanli.cs) tutundugu yerler; hepsi resimde 0-1 (x saga, y asagi).
    m: o derinlikte 1 metrenin resim genisligine orani (arayuz metreyi piksele bununla cevirir).
      lamba / lambaHedef: abajurun agzinin ortasi ve isigin duvarda baktigi nokta (toz zerreleri bu eksenin cevresinde).
      anahtarlar: her anahtarin (halka, anahtar, etiket, duvardaki golgesi) kesilecek dikdortgeni ve kancadaki donme noktasi.
      takvim: sayfanin sag alt kosesi (kenarlari hucre ortalarinda: izgara cizgisi dikis yerine denk gelmez), donme noktasi
              sol ust kosesi.
      panolar: her klips panonun levhasi (x0..y1; kose: kose yaricapi, resim genisligine oran), asildigi civi (px, py: fare
               ustundeyken olcegin sabit noktasi), klipsin ortasi (kx, ky) ve dosyanin levhadan tasan tirnagi (tx0..ty1).
      isikAnahtari: duvardaki isik anahtarinin kutusu (tiklama alani; px / py kolun ortasi). anahtarYama / lambaYama: kolun
              "kapali" halinin ve sonuk lambanin yamalarinin (yama_anahtar_kapali.png, yama_lamba_sonuk.png) resimdeki yeri."""
    th = kys_th(px_x, px_y)

    def nokta(x, y, z):
        u, v = kys_resimde(x, y, z, th)
        return {"x": round(u, 5), "y": round(v, 5), "m": round(1.0 / (KYS_TW * (y - KYS_KAM[1])), 5)}

    def kesit(x0, x1, z0, z1, y, px, pz):
        a = kys_alan((x0, x1, z0, z1), y, th)
        p = kys_resimde(px, y, pz, th)
        return {"x0": round(_kys_kirp(a[0]), 5), "y0": round(_kys_kirp(a[1]), 5), "x1": round(_kys_kirp(a[2]), 5), "y1": round(_kys_kirp(a[3]), 5),
                "px": round(p[0], 5), "py": round(p[1], 5)}

    # calisma lambasi: agiz = tepe + yon * KYS_LAMBA_AGIZ
    lp, lh = KYS_LAMBA, KYS_LAMBA_HEDEF
    d = [lh[k] - lp[k] for k in range(3)]
    boy = math.sqrt(sum(c * c for c in d))
    agiz = [lp[k] + d[k] / boy * KYS_LAMBA_AGIZ for k in range(3)]
    # anahtarlar: kesit citanin hemen altindan golgenin ucuna; yanlarda komsu anahtarin kesitine dayanir (aralik 0.045 m)
    z0 = KYS_ASKI['z0']
    anahtarlar = [kesit(x - 0.027, x + 0.018, z0 - 0.118, z0 - 0.0015, KYS_ANAHTAR_Y, x, z0 - 0.003) for (x, _r, _a, _b) in KYS_ANAHTARLAR]
    # takvim: sag alt kose (sutun 4.5'ten, satir 2.5'ten itibaren), disarida duvar payi (sayfanin golgesi de doner)
    T = KYS_TAKVIM
    gx0, _gx1, _gz0, gz1, cw, ch = kys_takvim_izgara()
    tx, tz = gx0 + 4.5 * cw, gz1 - 2.5 * ch
    takvim = kesit(tx, T['x1'] + 0.012, T['z0'] - 0.012, tz, KYS_TAKVIM_Y, tx, tz)
    panolar = []
    for i in range(KYS_YUVA):
        K = kys_yuva_kutulari(i)
        lv, ds = K['levha'], K['dosya']
        cx = KYS_YUVA_X[i]
        a = kys_alan(lv, KYS_Y_LEVHA, th)
        civi = kys_resimde(cx, KYS_Y_LEVHA, lv[3] + KYS_CIVI_Z, th)
        klips = kys_resimde(cx, KYS_Y_KAGIT, lv[3] - 0.02, th)
        zc, h2 = (ds[2] + ds[3]) / 2.0, (ds[3] - ds[2]) / 2.0
        t = kys_alan((lv[1], ds[1] + KYS_DOSYA['tirnak_g'] + 0.005, zc + h2 - KYS_DOSYA['tirnak_z1'] - 0.006, zc + h2 - KYS_DOSYA['tirnak_z0'] + 0.006),
                     KYS_Y_DOSYA, th)
        m = 1.0 / (KYS_TW * (KYS_Y_LEVHA - KYS_KAM[1]))
        panolar.append({"x0": round(a[0], 5), "y0": round(a[1], 5), "x1": round(a[2], 5), "y1": round(a[3], 5),
                        "px": round(civi[0], 5), "py": round(civi[1], 5), "kx": round(klips[0], 5), "ky": round(klips[1], 5),
                        "tx0": round(t[0], 5), "ty0": round(t[1], 5), "tx1": round(t[2], 5), "ty1": round(t[3], 5),
                        "kose": round(KYS_LEVHA_KOSE * m, 5), "m": round(m, 5)})
    # isik anahtari: kutunun on yuzu (tiklama alani), px / py kolun ortasi; yamalar: "kapali" kol ve sonuk lamba (piksele oturur)
    S, K = KYS_SALTER, KYS_SALTER_KOL
    salter = kesit(S['x0'], S['x1'], S['z0'], S['z1'], -KYS_SALTER_D, (S['x0'] + S['x1']) / 2.0, K['z'])
    ya = kys_yama_alanlari(px_x, px_y)
    return {"lamba": nokta(*agiz), "lambaHedef": nokta(*lh), "anahtarlar": anahtarlar, "takvim": takvim, "panolar": panolar,
            "isikAnahtari": salter, "anahtarYama": ya["anahtar"]["alan"], "lambaYama": ya["lamba"]["alan"]}


def kys_kutu_alani(x0, x1, y0, y1, z0, z1, th):
    """Dunya kutusunun (sekiz kose) resimde kapladigi dikdortgen (u0, v0, u1, v1)."""
    us, vs = [], []
    for x in (x0, x1):
        for y in (y0, y1):
            for z in (z0, z1):
                u, v = kys_resimde(x, y, z, th)
                us.append(u)
                vs.append(v)
    return (min(us), min(vs), max(us), max(vs))


def kys_lamba_kutusu():
    """Calisma lambasinin abajuru (tepe, agiz, ampul) icin dunya kutusu (x0, x1, y0, y1, z0, z1)."""
    lp, lh = KYS_LAMBA, KYS_LAMBA_HEDEF
    d = [lh[k] - lp[k] for k in range(3)]
    boy = math.sqrt(sum(c * c for c in d))
    m = [lp[k] + d[k] / boy * KYS_LAMBA_AGIZ * 0.5 for k in range(3)]
    r = 0.105
    return (m[0] - r, m[0] + r, m[1] - r, m[1] + r, m[2] - r, m[2] + r)


def kys_yama_alanlari(px_x, px_y):
    """Isik anahtarinin iki durumu icin ayrica cizilen kucuk yamalar: 'anahtar' (kol "kapali" konumda) ve 'lamba' (calisma
    lambasi sonuk). Donus: kod -> {"px": (x0, y0, x1, y1) piksel (sol ustten; ciz(..., sinir)), "alan": ayni dikdortgen 0-1}."""
    th = kys_th(px_x, px_y)
    S, p = KYS_SALTER, KYS_YAMA_PAY
    kutular = {"anahtar": kys_kutu_alani(S['x0'] - p, S['x1'] + p, -KYS_SALTER_D - 0.02, 0.0, S['z0'] - p, S['z1'] + p, th),
               "lamba": kys_kutu_alani(*(kys_lamba_kutusu() + (th,)))}
    out = {}
    for kod, a in kutular.items():
        x0, y0 = max(0, int(math.floor(a[0] * px_x))), max(0, int(math.floor(a[1] * px_y)))
        x1, y1 = min(int(px_x), int(math.ceil(a[2] * px_x))), min(int(px_y), int(math.ceil(a[3] * px_y)))
        out[kod] = {"px": (x0, y0, x1, y1),
                    "alan": {"x0": round(x0 / float(px_x), 5), "y0": round(y0 / float(px_y), 5),
                             "x1": round(x1 / float(px_x), 5), "y1": round(y1 / float(px_y), 5)}}
    return out


def kys_not_yari(n):
    """Notun (KYS_NOTLAR satiri) egimiyle birlikte kapladigi yari en ve yari boy (m)."""
    a = math.radians(n[5])
    c, s_ = abs(math.cos(a)), abs(math.sin(a))
    return (n[3] * c + n[4] * s_) / 2.0, (n[3] * s_ + n[4] * c) / 2.0


def kys_not_y(i):
    """i. notun durdugu duzlem (ahsap panonun onu; ust uste gelenler birbirine girmesin diye her biri biraz daha onde)."""
    return KYS_PANO_Y - 0.0016 - 0.0003 * i


def kys_esya_kutulari():
    """Daginikligin dunya kutulari: [(ad, tur, x0, x1, y0, y1, z0, z1)]. tur 'duvar': panoda / duvarda (korunan kesitlere
    girmemeli); 'on': kameraya yakin esya (guvenli alana ve isik anahtarina girmemeli). Cizim AYNI sabitleri kullanir."""
    out = []
    for i, n in enumerate(KYS_NOTLAR):
        hx_, hz = kys_not_yari(n)
        y = kys_not_y(i)
        out.append(("not%d_%s" % (i, n[0]), 'duvar', n[1] - hx_, n[1] + hx_, y - 0.012, y, n[2] - hz, n[2] + hz))
    for i, (x, z, _r) in enumerate(KYS_IGNELER):
        out.append(("igne%d" % i, 'duvar', x - 0.006, x + 0.006, KYS_PANO_Y - 0.013, KYS_PANO_Y, z - 0.006, z + 0.006))
    for i, (x, z, _a) in enumerate(KYS_ZIMBALAR):
        out.append(("zimba%d" % i, 'duvar', x - 0.007, x + 0.007, KYS_PANO_Y - 0.001, KYS_PANO_Y, z - 0.007, z + 0.007))
    G = KYS_SIGORTA
    out.append(("sigorta", 'duvar', G['x0'], G['x1'] + 0.012, -KYS_SIGORTA_D - 0.012, 0.0, G['z0'], G['z1']))
    P = KYS_PRIZ
    out.append(("priz", 'duvar', P['x'] - P['b'] / 2.0, P['x'] + P['b'] / 2.0, -0.05, 0.0, P['z'] - P['b'] / 2.0, P['z'] + P['b'] / 2.0))
    C = KYS_SAPKA
    out.append(("kasket", 'duvar', C['x'] - C['r'] * 1.1, C['x'] + C['r'] * 1.1, -0.11, 0.0, C['z'] - 2.0 * C['r'] - 0.085, C['z'] + 0.008))
    u = KYS_DOLAP_UST
    for i, k in enumerate(KYS_KLASORLER):
        px, y0, h, en, yat = k[0], k[1], k[2], k[3], math.radians(k[4])
        kay = h * math.sin(yat)
        x0, x1 = (px, px + en) if yat < 0 else (px - en, px)
        out.append(("klasor%d" % i, 'on', min(x0, x0 + kay), max(x1, x1 + kay), y0, y0 + KYS_KLASOR_D, u, u + h + 0.01))
    for i, (cx, cy, z0, L, en, _rz, _r) in enumerate(KYS_YATIK):
        out.append(("yatik%d" % i, 'on', cx - L / 2.0 - 0.015, cx + L / 2.0 + 0.015, cy - KYS_KLASOR_D / 2.0 - 0.015,
                    cy + KYS_KLASOR_D / 2.0 + 0.015, z0, z0 + en))
    ys = KYS_YATIK[-1]
    out.append(("yigin_ustu", 'on', ys[0] - 0.13, ys[0] + 0.13, ys[1] - 0.10, ys[1] + 0.10, ys[2] + ys[4], ys[2] + ys[4] + 0.026))
    tx, ty, tr, tb = KYS_TERMOS
    out.append(("termos", 'on', tx - tr, tx + tr, ty - tr, ty + tr, u, u + tb))
    D = KYS_SANDALYE
    yari = D['g'] / 2.0 * math.cos(D['rz']) + 0.04
    out.append(("sandalye", 'on', D['x'] - yari, D['x'] + yari, D['y'] - 0.13, D['y'] + 0.10, D['z'], D['z'] + D['b'] / 2.0 + 0.04))
    A = KYS_ACIK_KOLI
    out.append(("acik_koli", 'on', A['x'] - A['w'] / 2.0 - A['kapak'] * 0.85, A['x'] + A['w'] / 2.0 + A['kapak'] * 0.6, A['y'] - A['d'] / 2.0 - 0.03,
                A['y'] + A['d'] / 2.0 + 0.03, A['z'], A['z'] + A['h'] + max(A['tasma'], A['kapak'] * 0.85)))
    return out


def kys_daginik_kontrol(px_x=1920, px_y=1080):
    """Daginiklik korunan yerlere giriyor mu (resimde; saf Python). Donus: ihlal satirlari (bos liste = temiz).
    'duvar' esyalari: levhalar (fare ustundeyken civinin cevresinde %1,2 buyur: o kadar payla), klipsler, tirnaklar, anahtar ve
    takvim kesitleri, takvim. 'on' esyalari: guvenli alan (uc klips pano), isik anahtari, anahtar kesitleri."""
    th = kys_th(px_x, px_y)
    c = kys_canli(px_x, px_y)
    korunan = []
    for i, p in enumerate(c["panolar"]):
        f = 0.012
        korunan.append(("levha%d" % (i + 1), (p["x0"] - (p["px"] - p["x0"]) * f - 0.001, p["y0"] - 0.001, p["x1"] + (p["x1"] - p["px"]) * f + 0.001,
                                              p["y1"] + (p["y1"] - p["py"]) * f + 0.002)))
        korunan.append(("tirnak%d" % (i + 1), (p["tx0"], p["ty0"], p["tx1"] + 0.001, p["ty1"])))
        cx = KYS_YUVA_X[i]
        korunan.append(("klips%d" % (i + 1), kys_alan((cx - 0.082, cx + 0.082, KYS_LEVHA['z1'], KYS_KLIPS_UST + 0.004), KYS_Y_KAGIT - 0.02, th)))
    for i, a in enumerate(c["anahtarlar"]):
        korunan.append(("anahtar%d" % (i + 1), (a["x0"], a["y0"], a["x1"], a["y1"])))
    t = c["takvim"]
    korunan.append(("takvim kosesi", (t["x0"], t["y0"], t["x1"], t["y1"])))
    T = KYS_TAKVIM
    korunan.append(("takvim", kys_alan((T['x0'], T['x1'], T['z0'], T['z1'] + 0.03), KYS_TAKVIM_Y, th)))
    g = kys_guvenli(th)
    a = c["anahtarYama"]   # onundeki esya isik anahtarini kapatmasin (duvardaki esya yamaya girebilir: yamada o da cizilir)
    on_korunan = [("guvenli alan", g), ("isik anahtari", (a["x0"], a["y0"], a["x1"], a["y1"]))] + [k for k in korunan if k[0].startswith("anahtar")]

    def kesisir(a, b):
        return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]

    ihlal = []
    for ad, tur, x0, x1, y0, y1, z0, z1 in kys_esya_kutulari():
        a = kys_kutu_alani(x0, x1, y0, y1, z0, z1, th)
        for kad, k in (korunan if tur == 'duvar' else on_korunan):
            if kesisir(a, k):
                ihlal.append("%s (%.4f %.4f %.4f %.4f) <-> %s (%.4f %.4f %.4f %.4f)" % ((ad,) + tuple(a) + (kad,) + tuple(k)))
    return ihlal


KYS_SURUM = 1
KYS_ACIKLAMA = (
    "Kayitli oyunlar sahnesinin yerlesimi. Tools/Blender/kayitlar_sahne.py YAZAR (elle degistirme), UiKayitlarSahne.cs okur. "
    "Koordinatlar sahne.png'ye gore 0-1 (x saga, y asagi; sol ust 0,0). yuvalar: her kayit yuvasinin kagidi (x0, y0, x1, y1; "
    "arayuz kart icerigini buraya yazar), kagida basili bant (bx0, by0, bx1, by1; yuva numarasi buraya) ve bandin isigi "
    "(r, g, b: ana katmanin o bolgedeki parlakligi; bant yazisi ikincil renk x bu isik). katmanlar: sirket rengine boyanan "
    "saydam PNG'ler (katman_<kod>.png; yuva 0 tabanli, renk 0 = ana, 1 = ikincil). hizaX / hizaY: pencere orani resimden "
    "farkliyken tasan kismin ne kadari soldan / ustten kirpilir (0-1). guvenli: her oranda gorunmesi gereken alan (uc klips "
    "pano); arayuz sahneyi buna gore kaydirir / kucultur. kamera: sahnenin kamerasi (metre; kontrol icin). canli: hareketli "
    "katmanlarin (UiKayitlarCanli.cs) tutundugu yerler: lamba / lambaHedef (abajurun agzi, isigin baktigi nokta; m: o "
    "derinlikte 1 metrenin resim genisligine orani), anahtarlar ve takvim (kesilip dondurulen dikdortgen ve donme noktasi "
    "px, py), panolar (levha, civi px / py, klips kx / ky, tirnak tx0..ty1, kose yaricapi), isikAnahtari (duvardaki isik "
    "anahtarinin kutusu: tiklaninca oda kararir; px / py kolun ortasi), anahtarYama / lambaYama (yama_anahtar_kapali.png ve "
    "yama_lamba_sonuk.png'nin resimdeki yeri: kolun kapali hali, sonuk lamba).")


def kys_yerlesim(px_x, px_y, katmanlar=(), isiklar=None):
    """yerlesim.json'un icerigi. katmanlar: [{'kod', 'yuva', 'renk', 'x0', 'y0', 'x1', 'y1'}]; isiklar: yuva -> [r, g, b]."""
    th = kys_th(px_x, px_y)
    yuvalar = []
    for i in range(KYS_YUVA):
        k = kys_yuva_kutulari(i)
        ka = kys_alan(k['kagit'], KYS_Y_KAGIT, th)
        ba = kys_alan(k['bant'], KYS_Y_BASKI, th)
        isik = (isiklar or {}).get(i) or [1.0, 1.0, 1.0]
        yuvalar.append({"x0": round(ka[0], 5), "y0": round(ka[1], 5), "x1": round(ka[2], 5), "y1": round(ka[3], 5),
                        "bx0": round(ba[0], 5), "by0": round(ba[1], 5), "bx1": round(ba[2], 5), "by1": round(ba[3], 5),
                        "r": round(float(isik[0]), 4), "g": round(float(isik[1]), 4), "b": round(float(isik[2]), 4)})
    g = kys_guvenli(th)
    return {
        "aciklama": KYS_ACIKLAMA,
        "surum": KYS_SURUM,
        "genislik": int(px_x),
        "yukseklik": int(px_y),
        "hizaX": KYS_HIZA[0],
        "hizaY": KYS_HIZA[1],
        "guvenli": {"x0": round(g[0], 5), "y0": round(g[1], 5), "x1": round(g[2], 5), "y1": round(g[3], 5)},
        "yuvalar": yuvalar,
        "katmanlar": list(katmanlar),
        "kamera": {"x": KYS_KAM[0], "y": KYS_KAM[1], "z": KYS_KAM[2], "yaw": 0.0, "tw": KYS_TW, "ust": KYS_A_UST},
        "canli": kys_canli(px_x, px_y),
    }


def kys_yerlesim_yaz(yol, px_x, px_y, katmanlar=(), isiklar=None):
    veri = kys_yerlesim(px_x, px_y, katmanlar, isiklar)
    with open(yol, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(veri, fh, indent=2)
        fh.write("\n")
    return veri


def kys_eski_yerlesim(yol):
    """Diskteki yerlesim.json'dan (varsa) katmanlar ve bant isiklari: yalniz-yerlesim kipi bunlari korur."""
    try:
        with open(yol, encoding="utf-8") as fh:
            eski = json.load(fh)
    except Exception:
        return [], {}
    katmanlar = [k for k in (eski.get("katmanlar") or []) if isinstance(k, dict) and k.get("kod")]
    isiklar = {}
    for i, y in enumerate(eski.get("yuvalar") or []):
        if isinstance(y, dict) and all(a in y for a in ("r", "g", "b")):
            isiklar[i] = [y["r"], y["g"], y["b"]]
    return katmanlar, isiklar
# KYS-GEOMETRI-BITTI


# ================================================================== Blender
_kok = os.environ.get("KURYE_TYCOON_KOK", "")

# ana_menu_garaj.py'nin yardimcilari (o da kurulum_sahne.py'ninkileri yukler): dosyanin sonundaki "try: ana()" cagrisindan
# onceki kisim bu ad alaninda calistirilir. Hicbir sey cizmez. Asagida bizim sabitlerimiz (kamera, AYAR, cikti) ustune yazilir.
_amg_yol = os.path.join(_kok, "Tools", "Blender", "ana_menu_garaj.py") if _kok else "ana_menu_garaj.py"
with open(_amg_yol, encoding="utf-8") as _fh:
    _amg_kaynak = _fh.read()
_amg_son = _amg_kaynak.rfind("\ntry:\n    ana()")
if _amg_son < 0:
    raise RuntimeError("ana_menu_garaj.py'nin sonunda ana() cagrisi bulunamadi (yardimcilar yuklenemedi)")
exec(compile(_amg_kaynak[:_amg_son] + "\n", _amg_yol, 'exec'))
del _amg_kaynak

import random
from mathutils import Vector, Matrix

OUT_DIR = os.path.join(os.path.expanduser("~"), "FoxCourier", "hud_icons_final", "kayitlar_sahne")
CIKTI = os.path.join(_kok, "Resources", "UI", "Kayitlar") if _kok else OUT_DIR

# Pozlama, ampul rengi, calisma lambasi ve alan derinligi kurulum / ana menu garajiyla ayni dilde (tonlar tutsun). Gunes ve toz
# hacmi yok (kapali kose; cizim hizli): tek tam kare + tek maske cizimi.
AYAR = dict(genislik=1920, yukseklik=1080, ornek=192, ornek_maske=40, pozlama=0.35, png_sikistirma=90,
            ampul=70.0,         # tavandaki emaye abajurlu ampul (kadraj disinda; W): panoyu ustten, hafif soldan aydinlatir
            masa_lambasi=5.0,   # sag ustteki calisma lambasi (W): takvime ve sagdaki kagida sicak isik havuzu
            dolgu=12.0,         # kamera tarafindan cok hafif ilik dolgu (W)
            gok=0.02,           # dunya arka plani (kapali oda: neredeyse karanlik)
            fstop=2.4, odak=3.16,
            katman_kazanc=1.6)

# Kamera (kurulum_sahne.py ile ayni duzen; ana_menu_garaj.py'nin resimde'si KAM_YAW = 0 ile dik bakar). Degerler GEOMETRI'den.
KAM_X, KAM_Y, KAM_Z = KYS_KAM
KAM_YAW = 0.0
TW, A_UST = KYS_TW, KYS_A_UST
TH = TW * 9.0 / 16.0

ODA = dict(x0=-3.0, x1=3.0, y_on=-6.0)      # kose: duvarin kadraja giren kismi ~1.9 m; oda isik yansisin diye kapali


def ayar_oku():
    cp = os.path.join(OUT_DIR, "cfg.json")
    if os.path.exists(cp):
        with open(cp, encoding="utf-8") as fh:
            AYAR.update(json.load(fh))


# ------------------------------------------------------------------ duvar ve oda
KY_DURUM = {}     # isik anahtarinin oynattigi parcalar: 'kol' (nesne), 'ampul' (nesne), 'yanik' / 'sonuk' (malzeme), 'spot' (isik)


def ky_oda_ciz():
    """Sivali duvar (garajla ayni siva, yesil yagli boya kusak, cizgi, supurgelik), beton zemin, tavan ve cevre duvarlar
    (kadrajda yalniz arka duvar var; otekiler isik yansimasi icin), duvarda galvaniz boru ve isik anahtari (kolu KY_DURUM'da:
    "kapali" yamasi icin cevrilir), panonun altinda sarkan kablo (prize takili), priz ve kablo kanallari."""
    bt, sv = beton(), siva()
    x0, x1, yo = ODA['x0'], ODA['x1'], ODA['y_on']
    kutu(x0 - 0.3, x1 + 0.3, yo - 0.3, 0.3, -0.25, 0.0, bt, bevel=0.0)
    kutu(x0 - 0.2, x1 + 0.2, 0.0, 0.3, 0.0, 3.2, sv, bevel=0.0)                              # arka duvar (yuzu y = 0)
    kutu(x0 - 0.2, x0, yo - 0.2, 0.3, 0.0, 3.2, sv, bevel=0.0)
    kutu(x1, x1 + 0.2, yo - 0.2, 0.3, 0.0, 3.2, sv, bevel=0.0)
    kutu(x0 - 0.2, x1 + 0.2, yo - 0.2, yo, 0.0, 3.2, sv, bevel=0.0)
    kutu(x0 - 0.2, x1 + 0.2, yo - 0.2, 0.3, 3.0, 3.2, siva('#D6D0C4', 0.5), bevel=0.0)       # tavan
    duvar_kusagi(x0, x1, 0.0, 0.0, 'x')
    # elektrik borusu (yukaridan iner) ve isik anahtari: panonun solunda
    gal = metal('#9A9DA1', 0.45)
    xb = KYS_BORU_X
    S, K = KYS_SALTER, KYS_SALTER_KOL
    boru((xb, -0.03, 2.20), (xb, -0.03, S['z1']), 0.009, gal, segs=14)
    for z in (1.98, 1.62):
        yol_boru([(xb - 0.025, -0.002, z), (xb - 0.02, -0.036, z), (xb, -0.041, z), (xb + 0.02, -0.036, z), (xb + 0.025, -0.002, z)],
                 0.006, gal, segs=6, yassi=0.35, ad="Kelepce")
    cyl(0.0125, 0.014, gal, (xb, -0.03, S['z1'] + 0.006), bevel=0.001, segs=14)                 # rakor
    kutu(S['x0'], S['x1'], -KYS_SALTER_D, 0.0, S['z0'], S['z1'], plastik('#E4E0D6', 0.45), bevel=0.006)
    xm = (S['x0'] + S['x1']) / 2.0
    kutu(xm - K['g'] / 2.0 - 0.004, xm + K['g'] / 2.0 + 0.004, -KYS_SALTER_D - 0.0015, -KYS_SALTER_D + 0.001,
         K['z'] - K['y'] / 2.0 - 0.004, K['z'] + K['y'] / 2.0 + 0.004, plastik('#D3CFC3', 0.5), bevel=0.001)            # kolun cercevesi
    KY_DURUM['kol'] = box((K['g'], 0.010, K['y']), plastik('#F4F1EA', 0.35), (xm, -KYS_SALTER_D - 0.004, K['z']),
                          rot=(-K['egim'], 0, 0), bevel=0.003, seg=3, name="Ky_anahtar_kolu")                           # acik: ustu iceride
    for sx in (-1, 1):                                                                        # kutunun vidalari (biri egri)
        cyl(0.003, 0.0015, metal('#8E9196', 0.4, 0.9), (xm + sx * 0.028, -KYS_SALTER_D - 0.0005, S['z0'] + 0.012 + (0.086 if sx > 0 else 0.0)),
            axis='Y', bevel=0.0004, segs=10)
    # panonun altinda duvar boyunca sarkan uzatma kablosu: anahtar kutusundan saga, prizdeki fise
    P = KYS_PRIZ
    yol_boru(egri([(xb, -0.02, S['z0']), (xb + 0.01, -0.016, 1.26), (-0.70, -0.014, 1.12), (-0.52, -0.012, 1.075), (-0.20, -0.012, 1.092),
                   (0.12, -0.012, 1.066), (0.42, -0.012, 1.088), (0.66, -0.016, 1.058), (P['x'] - 0.03, -0.03, 1.085),
                   (P['x'] + 0.004, -0.044, P['z'] - 0.035), (P['x'] + 0.002, -0.044, P['z'] - 0.004)], 8),
             0.0038, plastik('#141416', 0.5), segs=7, ad="Kablo")
    for x in (-0.36, 0.27):                                                                   # kablo kroseleri
        kutu(x - 0.006, x + 0.006, -0.019, 0.0, 1.07, 1.10, plastik('#E9E6DE', 0.4), bevel=0.002)
    # priz (siva ustu, hafif egri takilmis), icinde fis; altinda kisa kablo kanali
    pb = P['b'] / 2.0
    box((P['b'], 0.022, P['b']), plastik('#E9E6DE', 0.45), (P['x'], -0.011, P['z']), rot=(0, 0.035, 0), bevel=0.005, seg=3)
    cyl(0.022, 0.003, plastik('#D9D5CA', 0.5), (P['x'], -0.0225, P['z'] + 0.003), axis='Y', bevel=0.0008, segs=24)
    cyl(0.0175, 0.026, plastik('#1A1A1C', 0.5), (P['x'], -0.036, P['z'] + 0.003), axis='Y', bevel=0.004, segs=18)   # fis
    kanal = plastik('#E4E0D5', 0.45)
    kutu(P['x'] - 0.009, P['x'] + 0.009, -0.012, 0.0, 0.90, P['z'] - pb - 0.001, kanal, bevel=0.002)
    # panonun ustunde yatay kablo kanali (borudan lambaya), ek yerleri ve bir ucu ayrik kapak
    kz = KYS_KANAL_Z
    kutu(xb + 0.012, 0.36, -0.014, 0.0, kz - 0.009, kz + 0.009, kanal, bevel=0.002)
    box((0.66, 0.014, 0.018), kanal, (0.692, -0.007, kz - 0.0035), rot=(0, 0.011, 0), bevel=0.002)                   # ikinci parca hafif dusuk
    for x in (-0.31, 0.362):
        kutu(x - 0.0012, x + 0.0012, -0.0146, 0.0, kz - 0.0095, kz + 0.0095, duz('#8C887C', 0.8), bevel=0.0)


def ky_sigorta_ciz():
    """Eski sigorta kutusu (anahtarlarin altinda, duvarda): pasli boyali sac, mentese, kilit, yipranmis uyari etiketi, el
    yazili bant; yandan cikan boru dik elektrik borusuna baglanir."""
    G, d = KYS_SIGORTA, KYS_SIGORTA_D
    x0, x1, z0, z1 = G['x0'], G['x1'], G['z0'], G['z1']
    xm, zm = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    kutu(x0, x1, -d, 0.0, z0, z1, sac_boya('#8D948E', 0.5, 0.85), bevel=0.005)
    box((x1 - x0 - 0.016, 0.004, z1 - z0 - 0.016), sac_boya('#9AA19A', 0.45, 0.7), (xm, -d - 0.002, zm), rot=(0, 0, 0.012), bevel=0.002)   # kapak (tam kapanmamis)
    gal = metal('#9A9DA1', 0.45)
    for z in (z0 + 0.03, z1 - 0.03):
        cyl(0.004, 0.022, gal, (x0 + 0.004, -d - 0.003, z), bevel=0.0008, segs=10)                                    # menteseler
    cyl(0.0065, 0.006, metal('#6E7176', 0.42), (x1 - 0.02, -d - 0.006, zm - 0.01), axis='Y', bevel=0.001, segs=12)     # kilit
    box((0.042, 0.0006, 0.036), duz('#D2A422', 0.65), (xm - 0.012, -d - 0.0046, z1 - 0.05), rot=(0, 0.07, 0), bevel=0.0)   # uyari etiketi
    prism([(0.0, 0.012), (0.009, -0.008), (-0.009, -0.008)], 0.0005, duz('#1A1A1A', 0.6), loc=(xm - 0.012, -d - 0.0052, z1 - 0.05), rot=(0, 0.07, 0), bevel=0.0)
    box((0.062, 0.0005, 0.017), _mat(('bant', '#D8C9A0'), "Ks_bant", '#D8C9A0', 0.28, None, kaplama=0.4), (xm + 0.004, -d - 0.0046, z0 + 0.04),
        rot=(0, -0.05, 0), bevel=0.0)
    yol_boru([(xm - 0.022 + 0.05 * t / 10.0, -d - 0.0056, z0 + 0.04 + 0.0025 * math.sin(t * 2.4) + 0.0025 * (t / 10.0 - 0.5)) for t in range(11)],
             0.0008, duz('#1E2A55', 0.6), segs=4, ad="Karalama")
    boru((x1, -0.03, 1.585), (KYS_BORU_X, -0.03, 1.585), 0.008, gal, segs=12)
    cyl(0.0115, 0.012, gal, (x1 + 0.006, -0.03, 1.585), axis='X', bevel=0.001, segs=14)


def ky_duvar_izleri_ciz():
    """Duvarda yasanmislik: sivada kilcal catlaklar (panonun sag ustu, alti, kasketin yani) ve panonun altinda sonradan
    macunlanip boyanmis (tonu tutmayan) bir yama."""
    rnd = random.Random(77)
    cat = duz('#4A4338', 0.9)
    for (x, z, dx, dz, n) in ((0.714, 2.025, 0.0015, -0.021, 11), (-0.34, 1.120, 0.021, -0.005, 10), (0.936, 1.44, -0.002, -0.019, 9)):
        pts = []
        for i in range(n):
            pts.append((x, -0.0006, z))
            yatay = abs(dx) > abs(dz)
            x += dx * (0.5 + rnd.random()) + (0.0 if yatay else rnd.uniform(-0.007, 0.007))
            z += dz * (0.5 + rnd.random()) + (rnd.uniform(-0.006, 0.006) if yatay else 0.0)
        yol_boru(pts, 0.0008, cat, segs=4, r_fn=lambda t: 1.0 - 0.75 * t, ad="Catlak", yassi=0.4)
        k = n // 2                                                                            # kisa bir yan dal
        yol_boru([pts[k], (pts[k][0] + 0.012, -0.0006, pts[k][2] - 0.011), (pts[k][0] + 0.016, -0.0006, pts[k][2] - 0.026)],
                 0.0006, cat, segs=4, r_fn=lambda t: 1.0 - 0.8 * t, ad="Catlak", yassi=0.4)
    w, h = 0.17, 0.07
    pts = []
    for i in range(30):
        a = 2 * math.pi * i / 30.0
        c, s_ = math.cos(a), math.sin(a)
        f = 1.0 / max(abs(c), abs(s_)) ** 0.75                                                # koseleri yuvarlak dikdortgen
        j = 1.0 + 0.10 * (rnd.random() - 0.5)
        pts.append((c * f * j * w / 2.0, s_ * f * j * h / 2.0))
    prism(pts, 0.0005, siva('#D9D2C2', 0.35), loc=(-0.10, -0.0003, 1.078), rot=(0, 0.04, 0), bevel=0.0, name="Ky_boya_yamasi")


def ky_pano_ciz():
    """Ahsap pano: bes yatay tahta (aralari derzli, uclari vidali), duvara iki dikme ile bagli."""
    P = KYS_PANO
    n = 5
    ara = 0.0025
    h = (P['z1'] - P['z0'] - ara * (n - 1)) / n
    tonlar = (('#5A3A1E', '#9A6A3A'), ('#553619', '#946435'), ('#5E3E22', '#A06E3E'), ('#58381C', '#986838'), ('#5C3C20', '#9C6C3C'))
    vida = metal('#8E9196', 0.4, 0.9)
    # tahtalar birbirinin aynisi degil: uclari ayni hizada bitmez, ikisi biraz one cikik, eskimeleri farkli; bir vida eksik
    uc = ((0.004, -0.003), (-0.005, 0.006), (0.0, -0.006), (0.007, 0.002), (-0.003, -0.002))
    cik = (0.0, 0.0012, 0.0, 0.0, 0.0008)
    for i in range(n):
        z0 = P['z0'] + i * (h + ara)
        koyu, acik = tonlar[i % len(tonlar)]
        kutu(P['x0'] + uc[i][0], P['x1'] + uc[i][1], KYS_PANO_Y - cik[i], -0.006, z0, z0 + h,
             ahsap(koyu, acik, 0.55, 'X', 12.0 + i, 0.10, 0.62 + 0.09 * i), bevel=0.0025, seg=2)
        for sx, x in ((0, P['x0'] + 0.035), (1, P['x1'] - 0.035)):
            for dz in (0.3, 0.7):
                if i == 3 and sx == 1 and dz == 0.7:                                          # eksik vida: bos delik
                    cyl(0.0028, 0.0012, duz('#17100A', 0.9), (x, KYS_PANO_Y - cik[i] - 0.0001, z0 + h * dz), axis='Y', bevel=0.0, segs=10)
                    continue
                cyl(0.0045, 0.002, vida, (x + 0.0015 * math.sin(i * 2.3 + sx + dz * 5.0), KYS_PANO_Y - cik[i] - 0.0008,
                                          z0 + h * dz + 0.002 * math.sin(i * 1.7 + sx * 2.0 + dz * 9.0)), axis='Y', bevel=0.0005, segs=10)
    dikme = ahsap('#3A2414', '#6A4626', 0.6, 'Z', 10.0, 0.05, 0.8)
    for x in (P['x0'] + 0.035, P['x1'] - 0.035):
        kutu(x - 0.03, x + 0.03, -0.006, 0.0, P['z0'] + 0.01, P['z1'] - 0.01, dikme, bevel=0.0)


def ky_not_nokta(n, lx, lz, y):
    """Notun (KYS_NOTLAR satiri) kendi duzlemindeki (lx saga, lz yukari; merkezden) noktasi -> dunya (not egimiyle doner)."""
    a = math.radians(n[5])
    c, s_ = math.cos(a), math.sin(a)
    return (n[1] + lx * c + lz * s_, y, n[2] - lx * s_ + lz * c)


def ky_karalama(n, y, satir, renk, ust=0.26, ara_=0.17, en=0.36, kalin=0.0007):
    """Notun ust yarisina el yazisi gibi dalgali satirlar (her biri biraz daha kisa)."""
    w, h = n[3], n[4]
    for r_ in range(satir):
        adim = 12 - r_ * 2
        yol_boru([ky_not_nokta(n, -w * en + 2.0 * w * en * t / 12.0, h * (ust - r_ * ara_) + 0.0022 * math.sin(t * 2.3 + r_ * 1.7 + n[1] * 40.0), y)
                  for t in range(adim + 1)], kalin, duz(renk, 0.7), segs=4, ad="Karalama")


def ky_pano_notlari_ciz():
    """Ahsap panonun kenarlarina yillar icinde ignelenmis / bantlanmis ufak tefek (KYS_NOTLAR): post-it'ler (el yazili, alt
    kenarlari kalkik), kartvizitler, kasa fisleri (panonun kenarindan sarkar), bir fotograf, ignenin altinda kalmis yirtik
    kagit koseleri, bant parcalari; bos raptiyeler ve eski zimba telleri. Klips panolarin levhalarina, klipslere ve tirnaklara
    degmez (kys_daginik_kontrol)."""
    bant = _mat(('bant', '#D8C9A0'), "Ks_bant", '#D8C9A0', 0.28, None, kaplama=0.4)
    murekkep = ('#2E3140', '#7A2A3A', '#1E2A55', '#2A4A32')
    for i, n in enumerate(KYS_NOTLAR):
        tur, x, z, w, h, aci, renk, tut = n
        y = kys_not_y(i)
        a = math.radians(aci)
        if tur in ('postit', 'fis', 'liste'):
            mat = kagit(renk) if tur == 'postit' else yazili_kagit(renk, '#3A3C46', 190.0 if tur == 'fis' else 130.0, 'Z')
            kiv = {'postit': 0.006, 'fis': 0.010, 'liste': 0.007}[tur]

            def fn(u, v, w=w, h=h, kiv=kiv, i=i):
                # ustten tutturulmus: alt kenar ve koseler tahtadan kalkar (golgesi duser)
                asagi = (1.0 - v) ** 1.6
                kalk = kiv * asagi * (0.55 + 0.9 * abs(u - 0.5) * 2 * gurultu3(u * 1.5, i * 3.1, 0.0, 7) + 0.3 * fbm(u * 2.0, v * 2.0, i, 2, 9))
                return ((u - 0.5) * w, -max(0.0, kalk), (v - 0.5) * h)
            ag(fn, 8, 12, mat, ad="Not", loc=(x, y, z), rot=(0, a, 0), kalinlik=0.00018)
            if tur == 'postit':
                ky_karalama(n, y - 0.003, 3, murekkep[i % len(murekkep)])
        elif tur == 'kart':
            box((w, 0.0006, h), kagit(renk, 0.6), (x, y, z), rot=(0, a, 0), bevel=0.0)
            yatay = w >= h
            lx, lz = (-w * 0.28, h * 0.2) if yatay else (0.0, h * 0.3)
            box((min(w, h) * 0.36, 0.0003, min(w, h) * 0.16), duz(('#E8731C', '#2F5E8C', '#3F7D4E')[i % 3], 0.6), ky_not_nokta(n, lx, lz, y - 0.0005),
                rot=(0, a, 0), bevel=0.0)
            for r_ in range(2):
                box((min(w, h) * 0.62, 0.0003, 0.0016), duz('#4A4C55', 0.7), ky_not_nokta(n, 0.0, -h * (0.08 + 0.16 * r_), y - 0.0005), rot=(0, a, 0), bevel=0.0)
        elif tur == 'foto':
            box((w, 0.0008, h), kagit(renk, 0.5), (x, y, z), rot=(0, a, 0), bevel=0.0)
            box((w * 0.84, 0.0004, h * 0.68), _mat(('foto',), "Ks_foto", '#5A7E96', 0.2, _foto_kur, kaplama=0.6), ky_not_nokta(n, 0.0, h * 0.09, y - 0.0006),
                rot=(0, a, 0), bevel=0.0)
        elif tur == 'yirtik':
            pts = [(-w / 2, h / 2), (w / 2, h / 2), (w * 0.34, h * 0.02), (w * 0.12, -h * 0.30), (-w * 0.06, -h * 0.5), (-w * 0.22, -h * 0.12), (-w / 2, -h * 0.02)]
            prism(pts, 0.0003, kagit(renk), loc=(x, y, z), rot=(0, a, 0), bevel=0.0, name="Yirtik")
        elif tur == 'bant':
            box((w, 0.0003, h), bant, (x, y, z), rot=(0, a, 0), bevel=0.0)
        if tut == 'bant':
            box((0.032, 0.0003, 0.014), bant, ky_not_nokta(n, 0.004, h / 2.0 - 0.002, y - 0.0007), rot=(0, a + 0.16, 0), bevel=0.0)
        elif tut:
            ig = ky_not_nokta(n, 0.003 * math.sin(i * 1.9), h / 2.0 - (0.012 if h > 0.045 else h * 0.3), y - 0.0005)
            igne(ig[0], ig[1], ig[2], tut)
    for x, z, renk in KYS_IGNELER:
        igne(x, KYS_PANO_Y - 0.001, z, renk, 0.011)
    kutular([((x, KYS_PANO_Y - 0.0014, z), (0.011, 0.0007, 0.0011), (0.0, math.radians(aci), 0.0)) for (x, z, aci) in KYS_ZIMBALAR],
            metal('#B9BCC0', 0.30, 0.6), ad="Zimba")


# ------------------------------------------------------------------ klips pano (yuva)
def ky_klips_pano_ciz(i):
    """i. kayit yuvasi: civide tel askiyla asili sunta levha, metal klips, dosya (ANA), duz kagit, kagida basili bant (ANA) ve
    cizgi (IKINCIL). Kagit ve bant kameraya paralel duz yuzeyler: resimdeki yerleri kys_yuva_kutulari'ndan (yerlesim.json)."""
    K = kys_yuva_kutulari(i)
    cx = KYS_YUVA_X[i]
    rnd = random.Random(31 + i)
    # levha (koseleri yuvarlak sunta)
    lv = K['levha']
    lw, lh = lv[1] - lv[0], lv[3] - lv[2]
    prism(yuvarlak_dikdortgen(lw, lh, KYS_LEVHA_KOSE), 0.005, ahsap('#4E361F', '#80603A', 0.62, 'Z', 16.0, 0.0, 0.5),
          loc=(cx, KYS_Y_LEVHA + 0.0025, (lv[2] + lv[3]) / 2.0), bevel=0.0012, seg=2)
    # dosya (ANA): kagittan biraz buyuk karton, sag kenarinda tirnak
    ds = K['dosya']
    d = KYS_DOSYA
    zc = (ds[2] + ds[3]) / 2.0
    w2, h2 = (ds[1] - ds[0]) / 2.0, (ds[3] - ds[2]) / 2.0
    t0, t1 = h2 - d['tirnak_z1'], h2 - d['tirnak_z0']
    pts = [(-w2, -h2), (w2, -h2), (w2, t0), (w2 + d['tirnak_g'], t0 + 0.006), (w2 + d['tirnak_g'], t1 - 0.006), (w2, t1), (w2, h2), (-w2, h2)]
    ana_boya(prism(pts, 0.0015, boyanir('mat'), loc=(cx, KYS_Y_DOSYA + 0.00075, zc), bevel=0.0))
    # alttaki yaprak (hafif donuk, koseleri dosyanin kenar payinda gorunur) ve ustteki DUZ kagit
    kg = K['kagit']
    kw, kh = kg[1] - kg[0], kg[3] - kg[2]
    kz = (kg[2] + kg[3]) / 2.0
    yaprak(kw, kh, kagit('#EDE7D8'), (cx + rnd.uniform(-0.002, 0.002), KYS_Y_DOSYA - 0.0007, kz - 0.002), rz=rnd.choice((-1, 1)) * rnd.uniform(0.008, 0.014),
           kivrik=0.0008, tohum=7 + i, yatay=False)
    kutu(kg[0], kg[1], KYS_Y_KAGIT, KYS_Y_KAGIT + 0.0004, kg[2], kg[3], kagit('#F4EFE3'), bevel=0.0)
    # basili bant (ANA) ve cizgi (IKINCIL): kagidin yuzeyinde, 0.2 mm
    bn, cz = K['bant'], K['cizgi']
    ana_boya(kutu(bn[0], bn[1], KYS_Y_BASKI, KYS_Y_KAGIT, bn[2], bn[3], boyanir('mat'), bevel=0.0))
    iki_boya(kutu(cz[0], cz[1], KYS_Y_BASKI, KYS_Y_KAGIT, cz[2], cz[3], boyanir('mat'), bevel=0.0))
    # klips: yayli rulo, kagidi tutan cene, kol, iki percin; ustte tel aski ve civi
    krom = metal('#B9BCC0', 0.30, 0.6)
    zt = lv[3]
    cyl(0.0085, 0.13, krom, (cx, KYS_Y_KAGIT - 0.0095, zt - 0.014), axis='X', bevel=0.001, segs=20)
    box((0.15, 0.0025, 0.056), krom, (cx, KYS_Y_KAGIT - 0.0042, zt - 0.042), rot=(0.10, 0, 0), bevel=0.001)
    box((0.11, 0.0025, 0.046), krom, (cx, KYS_Y_KAGIT - 0.0135, zt + 0.012), rot=(0.32, 0, 0), bevel=0.001)
    box((0.15, 0.004, 0.006), krom, (cx, KYS_Y_KAGIT - 0.0025, zt - 0.0685), bevel=0.0015)                 # cenenin kivrik ucu
    for s in (-1, 1):
        cyl(0.0042, 0.002, metal('#8E9196', 0.4, 0.9), (cx + s * 0.052, KYS_Y_KAGIT - 0.0062, zt - 0.03), axis='Y', bevel=0.0005, segs=10)
    civi_z = zt + KYS_CIVI_Z
    torus(0.013, 0.0014, metal('#6E7176', 0.42), (cx, KYS_Y_LEVHA - 0.004, civi_z - 0.012), axis='Y', seg=28, rseg=6)
    cyl(0.0028, 0.03, metal('#6E7176', 0.42), (cx, KYS_PANO_Y - 0.013, civi_z), axis='Y', bevel=0.0, segs=8)
    cyl(0.006, 0.0018, metal('#8E9196', 0.4), (cx, KYS_PANO_Y - 0.0285, civi_z), axis='Y', bevel=0.0005, segs=12)


# ------------------------------------------------------------------ cevre: anahtarlar, takvim, dolap, koliler, lamba
def ky_anahtarlik_ciz():
    """Duvarda ahsap anahtar askiligi (uc kanca): halkali anahtarlar FARKLI boyda; etiketleri de ayni degil (biri yuvarlak,
    biri kopuk koseli), ortadaki halkada kucuk bir yedek anahtar. Her sey kys_canli'daki anahtar kesitlerinin icinde kalir."""
    x0, x1, z0, z1 = KYS_ASKI['x0'], KYS_ASKI['x1'], KYS_ASKI['z0'], KYS_ASKI['z1']
    kutu(x0, x1, KYS_ASKI_Y, 0.0, z0, z1, ahsap('#5A3A1E', '#9A6A3A', 0.55, 'X', 14.0, 0.12, 0.85), bevel=0.003, seg=2)
    pirinc = metal('#B9A56A', 0.35, 0.8)
    celik = metal('#A7A9AC', 0.35, 0.8)
    for sx in (x0 + 0.012, x1 - 0.012):                                                       # askiligin vidalari
        cyl(0.0035, 0.0016, metal('#8E9196', 0.4, 0.9), (sx, KYS_ASKI_Y - 0.0006, (z0 + z1) / 2.0 + 0.004), axis='Y', bevel=0.0004, segs=10)
    for k, (x, renk, aci, boy) in enumerate(KYS_ANAHTARLAR):
        yol_boru([(x, -0.016, z0 + 0.014), (x, -0.030, z0 + 0.010), (x, -0.034, z0 + 0.002), (x, -0.030, z0 - 0.004), (x, -0.026, z0 - 0.002)],
                 0.0016, celik, segs=6, ad="Kanca")
        zh = z0 - 0.014
        torus(0.011, 0.0011, celik, (x, -0.031, zh), axis='Y', seg=24, rseg=6)
        # anahtar: bas (disk) + govde; halkadan hafif egik sarkar
        mt = pirinc if k != 1 else celik
        cyl(0.0095 if k != 1 else 0.0082, 0.0018, mt, (x + 0.004, -0.0325, zh - 0.016), axis='Y', bevel=0.0005, segs=16)
        box((0.0065 if k != 1 else 0.0055, 0.0018, boy), mt, (x + 0.004 + math.sin(aci) * boy * 0.5, -0.0325, zh - 0.022 - boy * 0.5), rot=(0, aci, 0), bevel=0.0006)
        if k == 1:
            # ayni halkada kucuk yedek anahtar (oteki yone egik) ve yuvarlak etiket
            box((0.005, 0.0016, 0.028), pirinc, (x + 0.010, -0.0342, zh - 0.030), rot=(0, 0.20, 0), bevel=0.0006)
            cyl(0.0105, 0.003, plastik(renk, 0.4, 0.2), (x - 0.009, -0.0345, zh - 0.027), axis='Y', bevel=0.001, segs=20)
            cyl(0.0068, 0.0006, kagit('#EFE9DA'), (x - 0.009, -0.0362, zh - 0.027), axis='Y', bevel=0.0, segs=16)
            continue
        # plastik etiket (ucuncununki uzun ve kagidi sararmis)
        eh = 0.034 if k == 0 else 0.040
        box((0.020 if k == 0 else 0.017, 0.003, eh), plastik(renk, 0.4, 0.2), (x - 0.008, -0.0345, zh - 0.030 - (eh - 0.034) * 0.5), rot=(0, -aci * 1.5, 0), bevel=0.003)
        box((0.013 if k == 0 else 0.011, 0.0006, 0.016 if k == 0 else 0.022), kagit('#F7F4EC' if k == 0 else '#E6D9B8'),
            (x - 0.008, -0.0362, zh - 0.032 - (eh - 0.034) * 0.5), rot=(0, -aci * 1.5, 0), bevel=0.0)


def ky_takvim_ciz():
    """Civide asili kucuk duvar takvimi (ana menu garajindaki takvimin kucugu): ustte fotograf, altta gun izgarasi; iki gun
    kirmizi halkali (fatura gunleri), gecen gunler carpili. Panonun saginda, calisma lambasinin isiginda."""
    x0, x1, z0, z1 = KYS_TAKVIM['x0'], KYS_TAKVIM['x1'], KYS_TAKVIM['z0'], KYS_TAKVIM['z1']
    xm = (x0 + x1) / 2
    w, h = x1 - x0, z1 - z0
    cyl(0.003, 0.04, metal('#8E9196', 0.35), (xm, -0.02, z1 + 0.018), axis='Y', bevel=0.0, segs=8)
    yaprak(0.11, 0.15, yazili_kagit('#F2EDE0', '#3A3C46', 150.0, 'Z'), (x0 + 0.03, -0.012, z0 + 0.06), rz=0.10, kivrik=0.003, tohum=5, yatay=False)
    kutu(x0, x1, -0.017, -0.015, z0, z1, kagit('#FBF8EF'), bevel=0.0)
    foto = _mat(('am_takvim_foto',), "Am_takvim_foto", '#5C86A8', 0.6, None)
    kutu(x0 + 0.01, x1 - 0.01, -0.0185, -0.017, z1 - h * 0.40, z1 - 0.01, foto, bevel=0.0)
    kutu(x0 + 0.01, x1 - 0.01, -0.0186, -0.0172, z1 - h * 0.40, z1 - h * 0.30, duz('#C9A15A', 0.6), bevel=0.0)
    kutu(x0 + 0.01, x1 - 0.01, -0.0186, -0.0172, z1 - h * 0.47, z1 - h * 0.43, duz('#B3261E', 0.6), bevel=0.0)
    for k in range(7):
        cyl(0.003, 0.009, metal('#4A4F55', 0.4), (x0 + 0.02 + k * (w - 0.04) / 6.0, -0.019, z1 + 0.001), axis='X', bevel=0.0, segs=8)
    ink = duz('#55575E', 0.7)
    gx0, gx1, gz0, gz1, cw, ch = kys_takvim_izgara()
    for i in range(8):
        x = gx0 + (gx1 - gx0) * i / 7.0
        cizgi(x, gz0, x, gz1, ink, y=-0.0178, kal=0.0009)
    for j in range(6):
        z = gz0 + (gz1 - gz0) * j / 5.0
        cizgi(gx0, z, gx1, z, ink, y=-0.0178, kal=0.0009)
    kirmizi = duz('#B3261E', 0.5)
    for (c, r) in ((2, 1), (5, 3)):
        torus(min(cw, ch) * 0.36, 0.0009, kirmizi, (gx0 + (c + 0.5) * cw, -0.0182, gz1 - (r + 0.5) * ch), axis='Y', seg=24, rseg=6, rz=0.0004)
    for c in range(7):
        for r in range(2):
            if r == 1 and c > 2:
                continue
            ccx, ccz = gx0 + (c + 0.5) * cw, gz1 - (r + 0.5) * ch
            cizgi(ccx - cw * 0.3, ccz - ch * 0.3, ccx + cw * 0.3, ccz + ch * 0.3, ink, y=-0.0182, kal=0.0009)


def ky_sirt_yazisi(xm, y, z, en, egim, renk, satir=3, kalin=0.0007):
    """Klasor sirtindaki etikete el yazisi: kisa, dalgali satirlar (etiketin egimini izler). Gecerli kokun yerel koordinatinda."""
    for r_ in range(satir):
        adim = 9 - r_ * 2
        yol_boru([(xm + (-0.5 + t / 9.0) * en, y, z - r_ * 0.017 + 0.0016 * math.sin(t * 2.1 + r_ * 1.3 + xm * 50.0) - (-0.5 + t / 9.0) * en * math.sin(egim))
                  for t in range(adim + 1)], kalin, duz(renk, 0.7), segs=4, ad="Karalama")


def ky_klasor_dik(i, k):
    """Dik duran klasor (sirti kameraya), alt kosesinin cevresinde hafif yatik (komsusuna yaslanir): plastik kapli karton,
    kenarlari asinmis, parmak deligi; sirtinda egri yapistirilmis el yazili etiket (kagit ya da kagit bant), renkli nokta."""
    px, y0, h, en, yat, renk, et_renk, et_aci, et_tur = k
    kok_ac("Ky_klasor", (px, y0, KYS_DOLAP_UST), (0.0, math.radians(yat), 0.0))
    try:
        xa, xb_ = (0.0, en) if yat < 0 else (-en, 0.0)
        xm = (xa + xb_) / 2.0
        kutu(xa, xb_, 0.0, KYS_KLASOR_D, 0.0, h, plastik(renk, 0.5, 0.1), bevel=0.003)
        acik_karton = karton('#A8946C')
        kutu(xa + 0.0015, xb_ - 0.0015, -0.0004, 0.0, 0.0008, 0.007 + 0.003 * (i % 2), acik_karton, bevel=0.0)       # dibi asinmis: karton cikmis
        kutu(xa + 0.0015, xa + 0.006, -0.0004, 0.0, h - 0.02 - 0.01 * i, h - 0.002, acik_karton, bevel=0.0)          # ust kose
        torus(0.0095, 0.002, metal('#C6CACF', 0.3), (xm, -0.0008, h * 0.16), axis='Y', seg=20, rseg=6)
        cyl(0.0085, 0.001, duz('#0E0F10', 0.9), (xm, -0.0006, h * 0.16), axis='Y', bevel=0.0, segs=16)
        ea = math.radians(et_aci)
        murekkep = ('#1E2A55', '#1A1A1A', '#7A2A3A')[i % 3]
        if et_tur == 'kagit':
            ez = h * (0.66 - 0.03 * i)
            box((en * 0.72, 0.0005, h * (0.27 + 0.03 * i)), kagit(et_renk, 0.8), (xm + 0.001, -0.0004, ez), rot=(0, ea, 0), bevel=0.0)
            ky_sirt_yazisi(xm + 0.001, -0.0012, ez + 0.024, en * 0.5, ea, murekkep, 3)
            cyl(0.0065, 0.0005, duz(('#B3261E', '#3F7D4E', '#D9A22E')[i % 3], 0.5), (xm - 0.008 + 0.005 * i, -0.001, ez - h * 0.10), axis='Y', bevel=0.0, segs=14)
        elif et_tur == 'bant':
            ez = h * 0.70
            bant = _mat(('bant', et_renk), "Ks_bant", et_renk, 0.28, None, kaplama=0.4)
            box((en * 0.94, 0.0004, 0.024), bant, (xm, -0.0004, ez), rot=(0, ea, 0), bevel=0.0)
            box((en * 0.60, 0.0004, 0.020), bant, (xm - 0.004, -0.0004, ez - 0.075), rot=(0, -ea * 0.6, 0), bevel=0.0)
            ky_sirt_yazisi(xm, -0.0012, ez + 0.002, en * 0.62, ea, murekkep, 1, 0.0011)
            ky_sirt_yazisi(xm - 0.004, -0.0012, ez - 0.073, en * 0.36, -ea * 0.6, murekkep, 1, 0.0010)
    finally:
        kok_kapat()


def ky_klasor_yatik(i, k):
    """Yatik klasor (yigin; sirti kameraya, hafif donuk): sirtinda yan yazilmis etiket ve parmak deligi."""
    cx, cy, z0, L, en, rz, renk = k
    D = KYS_KLASOR_D
    kok_ac("Ky_klasor_yatik", (cx, cy, z0), (0.0, 0.0, math.radians(rz)))
    try:
        kutu(-L / 2.0, L / 2.0, -D / 2.0, D / 2.0, 0.0, en, plastik(renk, 0.5, 0.1), bevel=0.003)
        ys = -D / 2.0
        box((L * 0.34, 0.0005, en * 0.62), kagit('#EFE8D6', 0.8), (-L * 0.16, ys - 0.0004, en * 0.5), rot=(0, 0.03 - 0.07 * i, 0), bevel=0.0)
        for r_ in range(2):
            yol_boru([(-L * 0.16 + (-0.5 + t / 10.0) * L * 0.26, ys - 0.0012, en * (0.62 - 0.26 * r_) + 0.0015 * math.sin(t * 2.2 + r_ + i)) for t in range(11 - 3 * r_)],
                     0.0007, duz('#1E2A55' if i == 0 else '#1A1A1A', 0.7), segs=4, ad="Karalama")
        torus(0.0095, 0.002, metal('#C6CACF', 0.3), (L * 0.34, ys - 0.0008, en * 0.5), axis='Y', seg=20, rseg=6)
        cyl(0.0085, 0.001, duz('#0E0F10', 0.9), (L * 0.34, ys - 0.0006, en * 0.5), axis='Y', bevel=0.0, segs=16)
        kutu(-L / 2.0 + 0.002, -L / 2.0 + 0.03, ys - 0.0004, ys, 0.0015, 0.006, karton('#A8946C'), bevel=0.0)        # asinmis kose
    finally:
        kok_kapat()


def ky_dolap_ciz():
    """Sol onde sac dosya dolabi (yalniz ustu kadrajda). Ustu daginik: uc dik klasor (boylari farkli, biri komsusuna
    yaslanmis, sirtlari ayni hizada degil), yaninda ust uste iki yatik klasor (her biri baska yone donuk), aralarindan tasan
    kagitlar, ustlerinde bant rulosu ve kursun kalem, onde kisa bir celik termos. Hepsi guvenli alanin altinda kalir."""
    ust = KYS_DOLAP_UST
    kutu(-1.30, -0.40, -0.46, -0.01, 0.0, ust, sac_boya('#5E6B66', 0.42, 0.45), bevel=0.004)
    kutu(-1.31, -0.39, -0.47, -0.005, ust - 0.012, ust, sac_boya('#566360', 0.40, 0.4), bevel=0.003)          # ust tabla kenari
    for i, k in enumerate(KYS_KLASORLER):
        ky_klasor_dik(i, k)
    # yatik yigin; arasina sikismis ve ustune birakilmis kagitlar (kenarlardan tasar)
    for i, k in enumerate(KYS_YATIK):
        ky_klasor_yatik(i, k)
    alt, ustk = KYS_YATIK[0], KYS_YATIK[-1]
    yaprak(0.148, 0.21, kagit('#EFE9DA'), (alt[0] + 0.085, alt[1] - 0.035, alt[2] + alt[4] + 0.0006), rz=math.radians(alt[5]) + 0.5, kivrik=0.002, tohum=11)
    zt = ustk[2] + ustk[4]
    yaprak(0.148, 0.21, yazili_kagit('#F4EFE3', '#3A3C46', 120.0, 'Y'), (ustk[0] + 0.035, ustk[1] - 0.005, zt + 0.0008), rz=0.22, kivrik=0.004, tohum=3)
    yaprak(0.148, 0.21, yazili_kagit('#F7F4EC', '#4A4C55', 150.0, 'Y'), (ustk[0] + 0.050, ustk[1] + 0.012, zt + 0.0018), rz=-0.12, kivrik=0.005, tohum=4)
    bant = _mat(('bant', '#C9B58C'), "Ks_bant", '#C9B58C', 0.28, None, kaplama=0.4)
    torus(0.040, 0.011, bant, (ustk[0] - 0.070, ustk[1] - 0.045, zt + 0.0145), seg=32, rseg=10, rz=0.012)
    torus(0.029, 0.004, karton('#8A6A3C'), (ustk[0] - 0.070, ustk[1] - 0.045, zt + 0.0145), seg=24, rseg=6, rz=0.012)
    # kursun kalem (kagitlarin ustunde, capraz)
    ka, ku = (ustk[0] + 0.005, ustk[1] - 0.075, zt + 0.007), (ustk[0] + 0.105, ustk[1] - 0.030, zt + 0.007)
    boru(ka, ara(ka, ku, 0.07), 0.0036, plastik('#D98A8A', 0.7), segs=10)
    boru(ara(ka, ku, 0.07), ara(ka, ku, 0.86), 0.0038, plastik('#E2B21E', 0.4, 0.2), segs=6)
    boru(ara(ka, ku, 0.86), ku, 0.0038, duz('#D9B88A', 0.7), segs=6, r2=0.0006)
    # termos: celik govde, plastik kapak / bardak, govdesinde bant (ad yazili)
    tx, ty, tr, tb = KYS_TERMOS
    gz = tb * 0.68
    lathe([(0.0, gz), (tr, gz), (tr, 0.005), (tr - 0.004, 0.0), (0.0, 0.0)], metal('#AEB2B6', 0.30, 0.7), (tx, ty, ust), sub=0, bevel=0.0015, segs=32)
    lathe([(0.0, tb), (tr * 0.74, tb), (tr * 0.80, tb - 0.006), (tr * 0.80, gz + 0.012), (tr * 0.93, gz + 0.004), (tr * 0.93, gz), (0.0, gz)],
          plastik('#1E2023', 0.45), (tx, ty, ust), sub=0, bevel=0.0015, segs=32)
    lathe([(tr + 0.0004, gz * 0.62), (tr + 0.0004, gz * 0.45)], bant, (tx, ty, ust), sub=0, segs=32)


def ky_acik_koli_ciz():
    """Agzi acik koli (sagdaki yiginin en ustu): dort duvar, taban, dort kapak (ondeki disari sarkmis, yandakiler yari acik,
    arkadaki duvara dogru yatik: guvenli alana girmesin), icinden tasan evrak: dik duran kagit destesi, bir dosya gomlegi, karton rulo."""
    A = KYS_ACIK_KOLI
    w, d, h, kp, ts = A['w'], A['d'], A['h'], A['kapak'], A['tasma']
    kt, ic = karton('#C09A68'), karton('#A88458')
    t = 0.004
    kok_ac("Ky_acik_koli", (A['x'], A['y'], A['z']), (0.0, 0.0, A['rz']))
    try:
        box((w, t, h), kt, (0, -d / 2.0 + t / 2.0, h / 2.0), bevel=0.0012, seg=2)
        box((w, t, h), kt, (0, d / 2.0 - t / 2.0, h / 2.0), bevel=0.0012, seg=2)
        box((t, d - 2 * t, h), kt, (-w / 2.0 + t / 2.0, 0, h / 2.0), bevel=0.0012, seg=2)
        box((t, d - 2 * t, h), kt, (w / 2.0 - t / 2.0, 0, h / 2.0), bevel=0.0012, seg=2)
        box((w - 2 * t, d - 2 * t, t), ic, (0, 0, t / 2.0), bevel=0.0)
        # kapaklar: mentese (koli agzinin kenari) + yon * boy / 2; kutu o yonu iceren duzlemde
        for (hy, yon, aci) in ((-d / 2.0, (0.0, -math.sin(math.radians(14.0)), -math.cos(math.radians(14.0))), math.radians(76.0)),
                               (d / 2.0, (0.0, math.sin(math.radians(50.0)), math.cos(math.radians(50.0))), math.radians(40.0))):
            box((w - 0.008, kp, 0.003), kt, (0.0, hy + yon[1] * kp / 2.0, h + yon[2] * kp / 2.0), rot=(aci, 0, 0), bevel=0.0008)
        for (hx_, yuk, aci) in ((w / 2.0, 55.0, -55.0), (-w / 2.0, 35.0, 35.0)):
            sx = 1.0 if hx_ > 0 else -1.0
            box((kp, d - 0.008, 0.003), kt, (hx_ + sx * math.cos(math.radians(yuk)) * kp / 2.0, 0.0, h + math.sin(math.radians(yuk)) * kp / 2.0),
                rot=(0, math.radians(aci), 0), bevel=0.0008)
        # kapagin ustunde kalmis yirtik bant ve on yuzde kargo etiketi (kapagin altindan gorunur)
        bt = _mat(('bant', '#C9B58C'), "Ks_bant", '#C9B58C', 0.28, None, kaplama=0.4)
        box((0.05, 0.0012, 0.09), bt, (0.02, -d / 2.0 - 0.0008, h * 0.45), rot=(0, 0.05, 0), bevel=0.0)
        box((0.10, 0.0008, 0.07), yazili_kagit('#F6F3EC', '#2A2C33', 150.0, 'Z'), (-w / 2.0 + 0.085, -d / 2.0 - 0.0008, h * 0.36), rot=(0, 0.03, 0), bevel=0.0)
        # icindekiler (koli agzindan en cok 'tasma' kadar yukari)
        for j, (lx, ly, rz_, ek, mat) in enumerate(((0.02, -0.035, 0.05, 1.0, yazili_kagit('#F4EFE3', '#3A3C46', 120.0, 'Z')),
                                                    (0.035, -0.022, -0.04, 0.8, kagit('#EFE9DA')),
                                                    (0.01, -0.008, 0.09, 0.9, yazili_kagit('#F7F4EC', '#4A4C55', 150.0, 'Z')),
                                                    (0.05, 0.006, -0.07, 0.55, kagit('#F5E27A')))):
            yaprak(0.21, 0.27, mat, (lx, ly, h + ts * ek - 0.135), rz=rz_, kivrik=0.004, tohum=20 + j, yatay=False)
        box((0.24, 0.005, 0.30), kagit('#D6BF86', 0.8), (0.03, 0.035, h + ts * 0.7 - 0.15), rot=(0.07, 0.05, 0), bevel=0.001, seg=2)   # dosya gomlegi
        cyl(0.021, 0.30, karton('#B9976A'), (-0.115, 0.02, h + ts - 0.155), rot=(0.16, -0.20, 0), bevel=0.001, segs=20)             # karton rulo
    finally:
        kok_kapat()


def ky_koliler_ciz():
    """Sag onde ust uste uc koli (en usttekinin agzi ve on yuzu kadraja alttan girer): alttaki ikisi bantli, usttekinin agzi
    acik ve icinden evrak tasiyor (ky_acik_koli_ciz)."""
    koli(0.80, -0.36, 0.0, 0.52, 0.44, 0.42, '#B48A58', 0.05, True, '#C9B58C', True)
    koli(0.79, -0.35, 0.424, 0.44, 0.38, 0.36, '#A87E50', -0.10)
    ky_acik_koli_ciz()


def ky_kasket_ciz():
    """Civide, arka bandindan asili kasket (panonun saginda, takvimin altinda): kumas tepe (kameraya bombeli), dugme, asagi
    bakan siperlik."""
    C = KYS_SAPKA
    r = C['r']
    cx, cz = C['x'], C['z'] - r - 0.012                                                      # tepenin merkezi
    km = kumas('#2C3E57', 0.85, 420.0)
    civi = metal('#6E7176', 0.42)
    cyl(0.003, 0.03, civi, (C['x'], -0.013, C['z']), axis='Y', bevel=0.0, segs=8)
    cyl(0.006, 0.0018, civi, (C['x'], -0.0285, C['z']), axis='Y', bevel=0.0005, segs=12)

    def tepe(u, v):
        th_ = u * 2 * math.pi
        ph = v * math.pi / 2.0
        return (cx + r * math.sin(ph) * math.cos(th_), -(0.010 + 0.075 * math.cos(ph)) - 0.004 * math.sin(th_ * 3.0) * math.sin(ph * 2.0),
                cz + 0.95 * r * math.sin(ph) * math.sin(th_) - 0.012 * math.cos(ph))
    ag(tepe, 40, 12, km, kapali_u=True, ad="Kasket_tepe", sub=1, kalinlik=0.002)
    sph(0.0065, km, (cx, -0.087, cz - 0.012))

    def siper(u, v):
        a = math.pi + 0.35 + u * (math.pi - 0.70)
        uz = math.sin(u * math.pi) ** 0.6
        return (cx + r * math.cos(a) * (1.0 + 0.10 * v), -0.012 - 0.045 * v * uz, cz + 0.95 * r * math.sin(a) - 0.070 * v * uz)
    ag(siper, 16, 5, kumas('#22303F', 0.8, 420.0), ad="Kasket_siper", sub=1, kalinlik=0.003)
    zr = cz + 0.93 * r
    yol_serit(egri([(C['x'] - 0.036, -0.012, zr), (C['x'] - 0.018, -0.017, C['z'] - 0.004), (C['x'], -0.019, C['z'] + 0.0035),
                    (C['x'] + 0.018, -0.017, C['z'] - 0.004), (C['x'] + 0.036, -0.012, zr)], 6), (0, -1, 0), 0.014, 0.0015, km, ad="Kasket_bant")


def ky_sandalye_ciz():
    """Ofis sandalyesi (sirti kameraya; yalniz arkaliginin ustu kadraja alttan girer, hafif donuk): file arkalik, plastik
    cerceve, ustune atilmis turuncu is yelegi (kivrimli, yansitici seritli). Guvenli alanin (uc klips pano) altinda kalir."""
    D = KYS_SANDALYE
    g, b_, k = D['g'], D['b'], D['k']
    kok_ac("Ky_sandalye", (D['x'], D['y'], D['z']), (D['yatis'], 0.0, D['rz']))
    try:
        prism(yuvarlak_dikdortgen(g, b_, 0.07), k, kumas('#2A2C30', 0.9, 300.0), loc=(0, 0, 0), bevel=0.012, seg=3, name="Sandalye_arkalik")
        prism(yuvarlak_dikdortgen(g + 0.012, b_ + 0.012, 0.076), k * 0.5, plastik('#141517', 0.5), loc=(0, k * 0.3, 0), bevel=0.004, seg=2, name="Sandalye_cerceve")
        ust, yr = b_ / 2.0, k / 2.0 + 0.004

        def yelek(u, v, ek=0.0):
            # arkaligin ustunden atilmis kumas: on yuz (kamera tarafi) -> ustten donus -> arka yuz
            x = -0.20 + 0.30 * u + 0.006 * math.sin(v * 5.0 + 1.0)
            kir = 0.006 * fbm(u * 3.0, v * 4.0, 2.0, 2, 5) + 0.004 * math.sin(u * 17.0)
            if v < 0.4:
                t_ = v / 0.4
                return (x, -yr - ek - abs(kir) * (1.0 - t_), ust - 0.22 * (1.0 - t_))
            if v < 0.6:
                f = math.pi * (1.0 - (v - 0.4) / 0.2)
                return (x, (yr + ek) * math.cos(f), ust + (yr + ek) * math.sin(f))
            t_ = (v - 0.6) / 0.4
            return (x, yr + ek + abs(kir) * t_, ust - 0.14 * t_)
        ag(yelek, 14, 30, kumas('#D4641C', 0.7, 420.0, 0.0, 0.3), ad="Yelek", sub=1, kalinlik=0.002)
        ag(lambda u, v: yelek(u, 0.27 + 0.09 * v, 0.003), 14, 3, plastik('#C8CBD0', 0.35, 0.3), ad="Yelek_serit")
    finally:
        kok_kapat()


def ky_lamba_ciz():
    """Sag ustte duvar kollu calisma lambasi (ana menu garajindaki kiskacli lambanin aynisi abajur): kol kadrajin ustunden
    gelir, emaye abajur asagi ve panoya donuk; sicak isik havuzu takvime ve sagdaki klips panoya duser."""
    em = emaye('#2E4A40')
    dm = metal('#3A3D42', 0.4)
    lp = Vector(KYS_LAMBA)
    hd = (Vector(KYS_LAMBA_HEDEF) - lp).normalized()
    boru((0.93, -0.01, 2.16), (0.93, -0.06, 2.10), 0.007, dm, segs=10)
    boru((0.93, -0.06, 2.10), tuple(lp - hd * 0.02), 0.007, dm, segs=10)
    kok_ac("Ky_calisma_lambasi", tuple(lp), hd.to_track_quat('-Z', 'Y').to_euler())
    try:
        lathe([(0.0, 0.0), (0.03, 0.0), (0.075, -0.09), (0.078, -0.095), (0.0, -0.02)], em, (0, 0, 0.0), sub=1, segs=28)
        KY_DURUM['yanik'] = isikli('#FFD79A', 60.0)
        KY_DURUM['sonuk'] = M('#D8D2C2', 0.3, 0.0)
        KY_DURUM['ampul'] = sph(0.014, KY_DURUM['yanik'], (0, 0, -0.04))
    finally:
        kok_kapat()
    KY_DURUM['spot'] = isik('SPOT', "Ky_calisma_lambasi", tuple(lp + hd * 0.05), tuple(lp + hd), float(AYAR['masa_lambasi']), (1.0, 0.78, 0.52),
                            spot_size=math.radians(80), spot_blend=0.6, shadow_soft_size=0.03)
    yol_boru(egri([tuple(lp), (0.87, -0.20, 2.02), (0.93, -0.05, 2.13), (0.95, -0.02, 2.22)], 8), 0.003, plastik('#141416', 0.5), segs=6, ad="Kablo")


def ky_isiklari_kur():
    """Garajin dili: tavandaki sicak ampul (kadraj disinda; kurulumdaki ampulun rengi) panoyu ustten ve hafif soldan aydinlatir
    (klipslerin golgesi kagida duser), kamera tarafindan cok hafif ilik dolgu. Calisma lambasi kendi fonksiyonunda."""
    isik('SPOT', "Ky_ampul", (-0.35, -1.25, 2.55), (0.0, 0.0, 1.45), float(AYAR['ampul']), (1.0, 0.80, 0.56),
         spot_size=math.radians(120), spot_blend=0.6, shadow_soft_size=0.05)
    ld = isik('AREA', "Ky_dolgu", (0.6, -3.0, 2.35), (0.0, 0.0, 1.4), float(AYAR['dolgu']), (1.0, 0.92, 0.82), shape='RECTANGLE', size=3.0, size_y=1.5)
    try:
        ld.visible_camera = False
    except Exception:
        pass


# ------------------------------------------------------------------ isik anahtari: "kapali" yamalari
def ky_durum_ayarla(kod, kapali):
    """Isik anahtarinin oynattigi parca: 'anahtar' (kol oteki yana yatar) | 'lamba' (calisma lambasinin ampulu ve isigi soner)."""
    if kod == 'anahtar':
        e = KYS_SALTER_KOL['egim']
        KY_DURUM['kol'].rotation_euler = ((e if kapali else -e), 0.0, 0.0)
    elif kod == 'lamba':
        KY_DURUM['ampul'].data.materials[0] = KY_DURUM['sonuk'] if kapali else KY_DURUM['yanik']
        KY_DURUM['spot'].data.energy = 0.0 if kapali else float(AYAR['masa_lambasi'])


def ky_yamalari_ciz(px_x, px_y, ornek):
    """Isik anahtari kapaliyken arayuzun sahnenin ustune koydugu iki kucuk yama (kys_yama_alanlari; sahneyle AYNI ayarlarla,
    yalniz o dikdortgen cizilir: saniyeler): yama_anahtar_kapali.png (kol "kapali" konumda) ve yama_lamba_sonuk.png (calisma
    lambasi sonuk: ampul isik yaymaz, spot kapali). Kenarlari yumusak saydam (tabana dikissiz oturur). Odanin kararmasi
    arayuzde (UiKayitlarCanli.cs): ikinci bir tam kare cizilmez. -> yazilan kodlar"""
    alanlar = kys_yama_alanlari(px_x, px_y)
    yazilan = []
    t0 = time.time()
    for kod, dosya in (("anahtar", "yama_anahtar_kapali.png"), ("lamba", "yama_lamba_sonuk.png")):
        try:
            ky_durum_ayarla(kod, True)
            gecici = os.path.join(OUT_DIR, "yama_%s.png" % kod)
            ciz(gecici, px_x, px_y, ornek, alanlar[kod]["px"])
            n = yama_yaz(_oku(gecici), os.path.join(CIKTI, dosya), yumusak=max(3, int(6 * px_x / 1920)))
            yazilan.append(kod)
            log("yama", dosya, alanlar[kod]["px"], "%.0f KB" % (n / 1024.0))
        except Exception:
            log("HATA yama", kod, "(atlandi)\n" + traceback.format_exc())
        finally:
            try:
                ky_durum_ayarla(kod, False)
            except Exception:
                log("HATA durum geri alinamadi", kod, "\n" + traceback.format_exc())
    log("isik anahtari yamalari %.0f sn" % (time.time() - t0), yazilan)
    return yazilan


# ------------------------------------------------------------------ katmanlar (yuva basina) ve yerlesim
def ky_katmanlari_yaz(sahne, m_ana, m_iki, px_x, px_y):
    """Maskeyi (ana, ikincil; tam kare) yuvalara sutun olarak boler ve alti katmani yazar. Donus: (katman kayitlari, bant
    isiklari {yuva: [r, g, b]}). Bandin isigi az once yazilan ana katmandan (katman = sahne x kazanc)."""
    import numpy as np
    th = kys_th(px_x, px_y)
    sut = kys_sutunlar(th)
    w = sahne.shape[1]
    katmanlar, isiklar = [], {}
    for i in range(KYS_YUVA):
        xa, xb = max(0, int(round(sut[i] * w))), min(w, int(round(sut[i + 1] * w)))
        for kod, renk_no, maske in (("ana", 0, m_ana), ("ikincil", 1, m_iki)):
            ad = "yuva%d_%s" % (i + 1, kod)
            yol = os.path.join(CIKTI, "katman_%s.png" % ad)
            try:
                alfa = np.zeros_like(maske)
                alfa[:, xa:xb] = maske[:, xa:xb]
                k = katman_yaz(sahne, alfa, yol)
            except Exception:
                log("HATA katman", ad, "\n" + traceback.format_exc())
                k = None
            if k is None:
                continue
            katmanlar.append({"kod": ad, "yuva": i, "renk": renk_no,
                              "x0": round(k[0], 5), "y0": round(k[1], 5), "x1": round(k[2], 5), "y1": round(k[3], 5)})
            if renk_no == 0:
                try:
                    ba = kys_alan(kys_yuva_kutulari(i)['bant'], KYS_Y_BASKI, th)
                    isik_ = katman_isigi(_oku(yol), k, (ba[0] + ba[2]) / 2.0, (ba[1] + ba[3]) / 2.0, (ba[2] - ba[0]) * 0.35, (ba[3] - ba[1]) * 0.3)
                    if isik_ is not None:
                        isiklar[i] = isik_
                except Exception:
                    log("HATA bant isigi", ad, "\n" + traceback.format_exc())
    return katmanlar, isiklar


def ky_izdusum_kontrol():
    """Blender kamerasinin izdusumu (ana_menu_garaj.py > resimde, KAM_YAW = 0) ile GEOMETRI bolumundeki kys_resimde ayni mi."""
    th = TH
    en_buyuk = 0.0
    for p in ((-0.62, KYS_Y_KAGIT, 1.765), (0.62, KYS_Y_KAGIT, 1.225), (0.0, 0.0, 1.0), (0.9, -0.3, 1.9)):
        a, b = resimde(*p), kys_resimde(p[0], p[1], p[2], th)
        en_buyuk = max(en_buyuk, abs(a[0] - b[0]), abs(a[1] - b[1]))
    if en_buyuk > 1e-6:
        log("UYARI: izdusum farki %.6f (resimde / kys_resimde): yerlesim kagitlara oturmayabilir" % en_buyuk)
    else:
        log("izdusum kontrolu tamam (fark %.2e)" % en_buyuk)


# ------------------------------------------------------------------ ana
def ana():
    global SC, ROOT, TH
    os.makedirs(OUT_DIR, exist_ok=True)
    ayar_oku()
    os.makedirs(CIKTI, exist_ok=True)
    secim = set(s.strip() for s in os.environ.get("KURYE_HUD_SADECE", "").split(",") if s.strip())
    sadece = set(s.strip() for s in os.environ.get("KURYE_KAYITLAR_SADECE", "").split(",") if s.strip())
    yalniz_yerlesim = "yerlesim" in sadece
    yalniz_yama = "anahtar" in sadece and not yalniz_yerlesim
    px_x, px_y, ornek = int(AYAR['genislik']), int(AYAR['yukseklik']), int(AYAR['ornek'])
    if "hizli" in secim:
        px_x, px_y, ornek = px_x // 2, px_y // 2, max(16, ornek // 6)
    sahne_yol = os.path.join(CIKTI, "sahne.png")
    yer_yol = os.path.join(CIKTI, "yerlesim.json")
    if yalniz_yerlesim:
        # render yok, sahne kurulmaz: dikdortgenler sabitlerden; katmanlar ve bant isiklari diskteki yerlesim.json'dan
        boy = resim_boyu(sahne_yol) if os.path.exists(sahne_yol) else None
        if boy is not None:
            px_x, px_y = boy
        else:
            log("UYARI: sahne.png yok; yerlesim varsayilan boyla (%d x %d) yaziliyor, arayuz sahne.png olmadan eski gorunumu kullanir" % (px_x, px_y))
        katmanlar, isiklar = kys_eski_yerlesim(yer_yol)
        veri = kys_yerlesim_yaz(yer_yol, px_x, px_y, katmanlar, isiklar)
        log("YALNIZ YERLESIM (render yok) yazildi", yer_yol, "boy", px_x, px_y, "kagitlar",
            [(y["x0"], y["y0"], y["x1"], y["y1"]) for y in veri["yuvalar"]], "katmanlar", [k["kod"] for k in katmanlar])
        log("KAYITLAR SAHNESI BITTI ->", CIKTI)
        return
    if yalniz_yama:
        # yalniz isik anahtari yamalari: sahne kurulur ama tam kare ve maske cizilmez; boy diskteki sahne.png'den
        boy = resim_boyu(sahne_yol) if os.path.exists(sahne_yol) else None
        if boy is None:
            log("UYARI: sahne.png yok; KURYE_KAYITLAR_SADECE=anahtar icin once tam uretim gerekir (tam uretime geciliyor)")
            yalniz_yama = False
        else:
            px_x, px_y = boy
    TH = TW * float(px_y) / float(px_x)
    for satir in kys_daginik_kontrol(px_x, px_y):
        log("UYARI daginiklik korunan yere giriyor:", satir)
    log("blender", bpy.app.version_string, "ayar", AYAR, "secim", sorted(secim), "boy", px_x, px_y, "ornek", ornek)
    win = bpy.context.window
    prev = win.scene if win else None
    SC = bpy.data.scenes.new("KayitlarSahne_tmp")
    if win:
        win.scene = SC
    world = bpy.data.worlds.new("KayitlarSahne_World")
    try:
        try:
            world.use_nodes = True
        except Exception:
            pass
        SC.world = world
        bg = world.node_tree.nodes.get("Background")
        if bg:
            bg.inputs[0].default_value = (1.0, 0.82, 0.62, 1)
            bg.inputs[1].default_value = float(AYAR['gok'])
        cd = bpy.data.cameras.new("KayitlarSahne_Cam")
        cd.sensor_width = 36
        cd.sensor_fit = 'HORIZONTAL'
        cd.type = 'PERSP'
        cd.lens = 36.0 / TW
        cd.shift_x = 0.0
        cd.shift_y = (A_UST - TH / 2.0) / TW
        cd.clip_start = 0.1
        cd.clip_end = 60.0
        try:
            cd.dof.use_dof = True
            cd.dof.focus_distance = float(AYAR['odak'])
            cd.dof.aperture_fstop = float(AYAR['fstop'])
        except Exception as e:
            log("alan derinligi yok:", e)
        _MADE['cameras'].append(cd)
        cam = bpy.data.objects.new("KayitlarSahne_Cam", cd)
        SC.collection.objects.link(cam)
        SC.camera = cam
        cam.location = (KAM_X, KAM_Y, KAM_Z)
        cam.rotation_euler = (math.pi / 2, 0.0, 0.0)
        r = SC.render
        r.engine = 'CYCLES'
        r.film_transparent = False
        r.resolution_percentage = 100
        r.image_settings.file_format = 'PNG'
        r.image_settings.color_mode = 'RGB'
        try:
            r.image_settings.color_depth = '8'
            r.image_settings.compression = int(AYAR['png_sikistirma'])
        except Exception:
            pass
        for vt in ('AgX', 'Filmic', 'Standard'):
            try:
                SC.view_settings.view_transform = vt
                break
            except Exception:
                pass
        try:
            SC.view_settings.look = 'None'
        except Exception:
            pass
        SC.view_settings.exposure = float(AYAR['pozlama'])
        try:
            SC.cycles.use_denoising = True
        except Exception:
            pass
        for ad, deger in (("use_adaptive_sampling", True), ("adaptive_threshold", 0.025), ("adaptive_min_samples", 32), ("max_bounces", 6),
                          ("diffuse_bounces", 3), ("glossy_bounces", 4), ("transmission_bounces", 2),
                          ("transparent_max_bounces", 4), ("caustics_reflective", False), ("caustics_refractive", False),
                          ("sample_clamp_indirect", 8.0), ("volume_bounces", 0)):
            try:
                setattr(SC.cycles, ad, deger)
            except Exception:
                pass
        try:
            r.use_persistent_data = True
        except Exception:
            pass
        try:
            prefs = bpy.context.preferences.addons['cycles'].preferences
            if prefs.compute_device_type and prefs.compute_device_type != 'NONE':
                SC.cycles.device = 'GPU'
        except Exception as e:
            log("gpu:", e)
        log("sahne hazir, gorunum", SC.view_settings.view_transform, "aygit", SC.cycles.device)
        ky_izdusum_kontrol()

        t1 = time.time()
        ROOT = None
        KY_DURUM.clear()
        parcalar = [("oda", ky_oda_ciz), ("duvar izleri", ky_duvar_izleri_ciz), ("pano", ky_pano_ciz), ("pano notlari", ky_pano_notlari_ciz)]
        for i in range(KYS_YUVA):
            parcalar.append(("klips pano %d" % (i + 1), (lambda i_=i: ky_klips_pano_ciz(i_))))
        parcalar += [("anahtarlik", ky_anahtarlik_ciz), ("sigorta kutusu", ky_sigorta_ciz), ("takvim", ky_takvim_ciz), ("kasket", ky_kasket_ciz),
                     ("dolap", ky_dolap_ciz), ("koliler", ky_koliler_ciz), ("sandalye", ky_sandalye_ciz), ("lamba", ky_lamba_ciz)]
        for ad, fn in parcalar:
            try:
                fn()
            except Exception:
                kok_kapat()
                log("HATA", ad, "(atlandi)\n" + traceback.format_exc())
        ky_isiklari_kur()
        log("kuruldu: %d nesne (ana %d, ikincil %d) %.1fs" % (len(OBJS), len(ANA), len(IKINCIL), time.time() - t1))

        if yalniz_yama:
            # KURYE_KAYITLAR_SADECE=anahtar: yalniz yamalar (diskteki sahne.png BU betikle uretilmis olmali); katmanlar ve bant
            # isiklari diskteki yerlesim.json'dan
            ky_yamalari_ciz(px_x, px_y, ornek)
            katmanlar, isiklar = kys_eski_yerlesim(yer_yol)
            kys_yerlesim_yaz(yer_yol, px_x, px_y, katmanlar, isiklar)
            log("YALNIZ ISIK ANAHTARI YAMALARI yazildi; yerlesim", yer_yol, "%.1fs" % (time.time() - t1))
            return

        # 1) sahne (opak)
        ciz(sahne_yol, px_x, px_y, ornek)
        mb = os.path.getsize(sahne_yol) / 1048576.0
        log("sahne.png %.1f MB, %.0f sn" % (mb, time.time() - t1) + ("  UYARI: 10 MB'tan buyuk, cfg.json'da boyu kucult" if mb > 10 else ""))

        # 1b) isik anahtarinin "kapali" yamalari (ayni ayarlarla iki kucuk dikdortgen; maskeden once: isik / gurultu ayarlari ayni)
        try:
            ky_yamalari_ciz(px_x, px_y, ornek)
        except Exception:
            log("HATA isik anahtari yamalari (yamasiz devam)\n" + traceback.format_exc())

        # 2) maske (saydam; isik yok, gurultu giderme kapali; ana ve ikincil tek cizimde) ve yuva basina sirket rengi katmanlari
        t2 = time.time()
        sahne = _oku(sahne_yol)
        r.film_transparent = True
        r.image_settings.color_mode = 'RGBA'
        try:
            SC.cycles.use_denoising = False
            SC.cycles.max_bounces = 0
            SC.cycles.use_adaptive_sampling = False
        except Exception:
            pass
        katmanlar, isiklar = [], {}
        try:
            maske_yol = os.path.join(OUT_DIR, "maske.png")
            maske_ciz(maske_yol, px_x, px_y)
            m_ana, m_iki = maske_oku(maske_yol)
            katmanlar, isiklar = ky_katmanlari_yaz(sahne, m_ana, m_iki, px_x, px_y)
        except Exception:
            log("HATA maskeler (katmansiz devam)\n" + traceback.format_exc())
        log("maske ve katmanlar %.0f sn" % (time.time() - t2), [k["kod"] for k in katmanlar])
        if len(katmanlar) != KYS_YUVA * 2:
            log("UYARI: %d katman yazildi (beklenen %d): eksik yuva notr gri kalir" % (len(katmanlar), KYS_YUVA * 2))
        veri = kys_yerlesim_yaz(yer_yol, px_x, px_y, katmanlar, isiklar)
        log("yazildi", yer_yol, "kagitlar", [(y["x0"], y["y0"], y["x1"], y["y1"]) for y in veri["yuvalar"]], "guvenli", veri["guvenli"])
        log("ok kayitlar sahnesi %.1fs" % (time.time() - t1))
    finally:
        temizle()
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
        log("KAYITLAR SAHNESI BITTI ->", CIKTI)


try:
    ana()
except Exception:
    log("FATAL\n" + traceback.format_exc())
    raise
