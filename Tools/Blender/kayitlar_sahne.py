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
  - solda: duvarda anahtar askiligi (kancalarda halkalar; halkalardan gecen disli anahtarlar ve plastik etiketler), altinda
    eski sigorta kutusu, galvaniz elektrik borusu ve ISIK ANAHTARI (arayuzde tiklanir), onde sac dosya dolabinin ustu (yaslanmis
    dik kollu klasorler: etiket cebi, parmak deligi, metal kenar koruma, kagit destesi; yatik klasor yigini, kagitlar, bant
    rulosu, kalem, termos); sagda: Order Please duvar takvimi (ustu marka gorseli, alti BOS: gun izgarasini arayuz gercek
    tarihe gore cizer), altinda ahsap askida islemeli yamali kasket, priz ve kablo kanali, sag ustte emaye abajurlu
    calisma lambasi (sicak isik havuzu), onde koli yigini (en usttekinin agzi acik, icinden evrak tasiyor); panonun altinda duvar
    boyunca sarkan kablo, ortada alttan giren ofis sandalyesinin arkaligi (ustunde is yelegi), en altta yesil yagli boya kusagi.
  - DAGINIKLIK: ahsap panonun kenarlarinda ignelenmis / bantlanmis post-it'ler, kartvizitler, fisler, fotograf, yirtik
    kagit koseleri, bant parcalari, bos raptiyeler, zimba telleri; tahtalarin uclari ayni hizada degil, bir vida eksik; duvarda
    catlaklar ve boya yamasi. DILE BAGLI YAZI RENDER'DA YOK: post-it'ler, kartvizitler, "yapilacaklar" kagidi, klasor sirt
    etiketleri ve takvimin gun izgarasi bos cizilir; arayuz (UiKayitlarYazi.cs) yerlesim.json > canli > notlar / klasorler /
    takvim*'deki yerlere secili dilde yazar. Render'a yalniz ozel adlar gomulur (kasket yamasi ve takvimdeki "ORDER PLEASE",
    "BUDAPEST": ky_yazi_ag). Yerleri GEOMETRI'deki sabitlerde (KYS_NOTLAR ...); kys_daginik_kontrol hicbirinin klips panolara,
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
                                  lambasi, anahtarlar, takvimin kosesi, klips panolar; arayuzun yazdigi yerler
                                  (UiKayitlarYazi.cs): takvim sayfasi / basligi / izgarasi, pano kagitlari, klasor
                                  etiketleri (kys_canli).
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
# Anahtar askiligi: ince ahsap cita (x0, x1, z0, z1; on yuzu y = KYS_ASKI_Y), altinda uc kucuk pirinc kanca. Her kancada bir
# halka (duvara gore donuk durur: KYS_ANAHTARLAR'daki aci), halkada anahtarlar ve plastik etiket. Kanca kisa, cita ince: anahtarlar
# duvardan 1-2 cm uzakta sarkar (golgeleri hemen yanlarina duser). KYS_ANAHTARLAR: (kancanin x'i, etiket rengi, halkanin donusu
# derece). Ne asili oldugu ky_anahtarlik_ciz'de (kanca basina farkli takim).
KYS_ASKI = dict(x0=-0.94, x1=-0.80, z0=1.790, z1=1.826)
KYS_ASKI_Y = -0.010
KYS_ANAHTARLAR = ((-0.915, '#C8331F', 40.0), (-0.870, '#2F5E8C', -38.0), (-0.825, '#D9A22E', 44.0))
KYS_KANCA = dict(y=-0.0165, dz=-0.0045, r=0.0011)   # kancanin dibi (halkanin oturdugu yer): y, citanin alt kenarindan z farki, tel yaricapi
KYS_HALKA = dict(R=0.0105, r=0.0010)                # anahtar halkasi
# Duvar takvimi: sayfa (x0, x1, z0, z1; on yuzu y = KYS_TAKVIM_Y). Ustte basili marka gorseli (render'da), altinda BOS kagit: ay / yil
# basligi, gun adlari, gun izgarasi ve isaretler ARAYUZDE cizilir (gercek tarih; UiKayitlarYazi.cs). Bolgeler: kys_takvim_bolgeleri.
KYS_TAKVIM = dict(x0=0.745, x1=0.925, z0=1.46, z1=1.74)
KYS_TAKVIM_Y = -0.017
KYS_TAKVIM_GORSEL = 0.104    # marka gorselinin alt kenari (sayfanin ustunden)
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
# Isik anahtarinin kapagindaki kucuk oval gosterge penceresi (kolun altinda; en, boy, merkezinin z'si). Render'da sonuk fume
# plastik; arayuz ustune LED'i cizer: isik ACIKKEN yesil, KAPALIYKEN turuncu (odul duvarindaki anahtarla ayni dil).
KYS_GOSTERGE = dict(g=0.014, y=0.0056, z=1.4135)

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
    ('liste', -0.105, 1.098, 0.105, 0.148, -2.0, '#F4EFE3', 'gold'),     # cizgili "yapilacaklar" kagidi: tamami gorunen yerde (arayuz yazar)
    ('fis', 0.360, 1.108, 0.052, 0.120, 2.0, '#F2EDE0', 'gold'),            # alti sandalyenin arkasinda kalir (yazisiz: basili fis)
)
# Tahtada bos duran raptiyeler (x, z, renk) ve eski zimba telleri (x, z, aci derece)
KYS_IGNELER = ((-0.220, 1.300, 'green'), (0.221, 1.455, 'red'), (-0.545, 1.905, 'blue'), (0.455, 1.160, 'gold'), (-0.668, 1.215, 'red'))
KYS_ZIMBALAR = ((-0.44, 1.905, 10.0), (-0.41, 1.898, -35.0), (0.03, 1.905, 80.0), (0.47, 1.900, 5.0), (-0.672, 1.74, 60.0),
                (0.676, 1.50, -20.0), (-0.52, 1.160, 15.0), (0.19, 1.165, -50.0), (0.61, 1.158, 30.0))
# Duvar: eski sigorta kutusu (anahtarlarin altinda; D: duvardan cikintisi), priz (kablo buna takili) ve altinda kablo kanali,
# ahsap askidaki kasket (askinin yeri; kasket onu kameraya donuk durur: ky_kasket_ciz), panonun ustunde yatay kablo kanali (z)
KYS_SIGORTA = dict(x0=-0.935, x1=-0.815, z0=1.455, z1=1.635)
KYS_SIGORTA_D = 0.065
KYS_PRIZ = dict(x=0.760, z=1.180, b=0.070)
KYS_SAPKA = dict(x=0.816, z=1.392, r=0.088, egim=17.0, yatis=4.0, donus=-16.0)   # askinin yeri, kasketin yari eni; one egim / yana yatis / donus (derece)
KYS_KANAL_Z = 1.978
# Sac dolabin ustu (z = KYS_DOLAP_UST). Dik klasorler: (donme kosesinin x'i, sirtin y'si, boy, en, yatis derece (+: ustu saga),
# kapak rengi, etiket rengi, etiket egimi derece, etiket turu 'cep' (seffaf cep, kagit) | 'bant' (kagit bant) | 'yok'). Etiketler
# YAZISIZ cizilir; yazilari arayuz yazar (kys_klasor_etiketleri -> yerlesim.json > canli > klasorler). Yatik klasor yigini: (merkez x, y, taban z,
# uzunluk, en (kalinlik), donus derece, renk). Termos: (x, y, yaricap, boy).
KYS_DOLAP_UST = 1.02
KYS_KLASOR_D = 0.245
KYS_KLASORLER = (
    (-0.9015, -0.285, 0.305, 0.075, -1.2, '#1F3A5C', '#F3EEDF', 0.0, 'cep'),
    (-0.7775, -0.272, 0.292, 0.045, 1.0, '#1C1D21', '#D8C9A0', -4.0, 'bant'),
    (-0.7240, -0.292, 0.310, 0.058, -9.0, '#6E1F24', '#EFE6CC', 0.0, 'cep'),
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


def kys_takvim_bolgeleri():
    """Takvim sayfasinin dunya dikdortgenleri (x0, x1, z0, z1): 'sayfa' (kagidin tamami), 'gorsel' (ustteki aylik resmin yeri:
    render'da BOS kagit; arayuz o ayin takvim_<ay>.png'sini koyar), 'baslik' (gorselin altinda
    ay / yil yazisinin yeri), 'izgara' (gun adlari satiri + gun izgarasi; bos kagit) ve 'kose' (ara sira kipirdayan sag alt
    kose: kenarlari bos kagitta). Arayuz basligi ve izgarayi gercek tarihe gore cizer."""
    T = KYS_TAKVIM
    alt = T['z1'] - KYS_TAKVIM_GORSEL
    return dict(sayfa=(T['x0'], T['x1'], T['z0'], T['z1']),
                gorsel=(T['x0'] + 0.008, T['x1'] - 0.008, alt, T['z1'] - 0.0125),
                baslik=(T['x0'] + 0.010, T['x1'] - 0.010, alt - 0.0325, alt - 0.0065),
                izgara=(T['x0'] + 0.010, T['x1'] - 0.010, T['z0'] + 0.010, alt - 0.0360),
                kose=(T['x1'] - 0.058, T['x1'] + 0.012, T['z0'] - 0.012, T['z0'] + 0.062))


KYS_LISTE_SATIR = 0.0165     # "yapilacaklar" kagidinin cizgi araligi (m); arayuz el yazisini bu cizgilere oturtur
KYS_NOT_YAZILI = ('postit', 'kart', 'liste', 'fis')   # arayuzun yazi yazdigi (ya da damga bastigi) kagit turleri


def kys_notlar(th):
    """Arayuzun yazi yazdigi pano kagitlari (KYS_NOTLAR'dan; sira ayni): tur, merkez (x, y), en / boy (g, b: resim GENISLIGINE
    oran), egim (aci: derece, saat yonu +). Listede satir: cizgi araliginin kagit boyuna orani, ilk: ilk yazilabilir satirin ustu
    (kagidin ustunden, boya oran; ignenin altindaki satir atlanir)."""
    out = []
    for i, n in enumerate(KYS_NOTLAR):
        if n[0] not in KYS_NOT_YAZILI:
            continue
        y = kys_not_y(i)
        u, v = kys_resimde(n[1], y, n[2], th)
        m = 1.0 / (KYS_TW * (y - KYS_KAM[1]))
        kayit = {"tur": n[0], "x": round(u, 5), "y": round(v, 5), "g": round(n[3] * m, 5), "b": round(n[4] * m, 5), "aci": round(float(n[5]), 2),
                 "satir": 0.0, "ilk": 0.0}
        if n[0] == 'liste':
            h = n[4]
            ust = math.floor((h / 2.0 - 0.018) / KYS_LISTE_SATIR) * KYS_LISTE_SATIR          # ignenin altindaki ilk cizgi (merkezden yukari)
            kayit["satir"] = round(KYS_LISTE_SATIR / h, 5)
            kayit["ilk"] = round((h / 2.0 - ust) / h, 5)
        out.append(kayit)
    return out


def kys_klasor_etiketi_yerel(k):
    """Dik klasorun (KYS_KLASORLER satiri) sirtindaki etiketin yeri, klasorun yerel duzleminde (x saga, z yukari; donme
    kosesinden): merkez (x, z), en, boy. 'cep': dik seffaf cep; 'bant': yatay kagit bant."""
    en = k[3]
    xa, xb = (0.0, en) if k[4] < 0 else (-en, 0.0)
    xm = (xa + xb) / 2.0
    if k[8] == 'bant':
        return dict(x=xm, z=k[2] * 0.70, en=en * 0.94, boy=0.026)
    return dict(x=xm, z=k[2] * 0.60, en=min(en - 0.016, 0.046), boy=0.150)


def kys_yatik_etiketi_yerel(k):
    """Yatik klasorun (KYS_YATIK satiri) sirtindaki yatay etiket cebi, klasorun yerel duzleminde (x sirt boyunca, z yukari)."""
    return dict(x=-k[3] * 0.16, z=k[4] * 0.5, en=k[3] * 0.40, boy=k[4] * 0.56)


def kys_klasor_etiketleri(th):
    """Klasor sirtlarindaki etiketlerin resimdeki yeri (arayuz yazar): once dik klasorler, sonra yatik yigin. x, y merkez;
    g, b en / boy (resim GENISLIGINE oran); aci: egim (derece, saat yonu +); dik: 1 ise yazi etiketin uzun (dik) kenari boyunca
    asagidan yukari yazilir. Kadrajin kenarinda kesilen etiketi arayuz yazmaz."""
    out = []
    for k in KYS_KLASORLER:
        if k[8] not in ('cep', 'bant'):
            out.append({"x": 0.0, "y": 0.0, "g": 0.0, "b": 0.0, "aci": 0.0, "dik": 0})
            continue
        e = kys_klasor_etiketi_yerel(k)
        a = math.radians(k[4])
        c, s_ = math.cos(a), math.sin(a)
        y = k[1] - 0.001
        u, v = kys_resimde(k[0] + e['x'] * c + e['z'] * s_, y, KYS_DOLAP_UST - e['x'] * s_ + e['z'] * c, th)
        m = 1.0 / (KYS_TW * (y - KYS_KAM[1]))
        out.append({"x": round(u, 5), "y": round(v, 5), "g": round(e['en'] * m, 5), "b": round(e['boy'] * m, 5),
                    "aci": round(k[4] + (k[7] if k[8] == 'bant' else 0.0), 2), "dik": 1 if k[8] == 'cep' else 0})
    for k in KYS_YATIK:
        e = kys_yatik_etiketi_yerel(k)
        a = math.radians(k[5])
        ly = -KYS_KLASOR_D / 2.0 - 0.001
        x, y = k[0] + e['x'] * math.cos(a) - ly * math.sin(a), k[1] + e['x'] * math.sin(a) + ly * math.cos(a)
        u, v = kys_resimde(x, y, k[2] + e['z'], th)
        m = 1.0 / (KYS_TW * (y - KYS_KAM[1]))
        out.append({"x": round(u, 5), "y": round(v, 5), "g": round(e['en'] * m * math.cos(a), 5), "b": round(e['boy'] * m, 5), "aci": 0.0, "dik": 0})
    return out


def _kys_kirp(a):
    return min(1.0, max(0.0, a))


def kys_canli(px_x, px_y):
    """Hareketli arayuz katmanlarinin (UiKayitlarCanli.cs) tutundugu yerler; hepsi resimde 0-1 (x saga, y asagi).
    m: o derinlikte 1 metrenin resim genisligine orani (arayuz metreyi piksele bununla cevirir).
      lamba / lambaHedef: abajurun agzinin ortasi ve isigin duvarda baktigi nokta (toz zerreleri bu eksenin cevresinde).
      anahtarlar: her anahtarin (halka, anahtar, etiket, duvardaki golgesi) kesilecek dikdortgeni ve kancadaki donme noktasi.
      takvim: sayfanin kipirdayan sag alt kosesi (kenarlari bos kagitta), donme noktasi sol ust kosesi.
      takvimSayfa / takvimKoseler: takvim kagidinin tamami (dikdortgen; koseler sol ust, sag ust, sag alt, sol alt: x, y ciftleri.
              Kamera duvara dik baktigi icin sayfa resimde duz dikdortgendir). takvimBaslik: ay / yil yazisinin yeri.
              takvimIzgara: gun adlari satiri + gun izgarasi (render'da BOS kagit; arayuz gercek tarihe gore cizer).
      notlar: arayuzun yazi yazdigi pano kagitlari (kys_notlar). klasorler: klasor sirt etiketleri (kys_klasor_etiketleri).
      panolar: her klips panonun levhasi (x0..y1; kose: kose yaricapi, resim genisligine oran), asildigi civi (px, py: fare
               ustundeyken olcegin sabit noktasi), klipsin ortasi (kx, ky) ve dosyanin levhadan tasan tirnagi (tx0..ty1).
      gosterge: isik anahtarinin kapagindaki kucuk gosterge penceresi (arayuz LED'i cizer: acikken yesil, kapaliyken turuncu).
      takvimGorsel: takvimin ustundeki aylik resmin yeri (render'da bos kagit; arayuz takvim_<ay>.png'yi koyar).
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
    # anahtarlar: kesit citanin hemen altindan golgenin ucuna; yanlarda komsu anahtarin kesitine dayanir (aralik 0.045 m).
    # Donme noktasi kancanin dibi (halkanin oturdugu yer).
    z0 = KYS_ASKI['z0']
    # Kesitler PIKSELE oturur (kys_anahtar_alanlari): tam uretimde anahtarlar sahne.png'de YOKTUR, her takim golgesiyle ayri saydam
    # katmandir (anahtar_<n>.png, bu dikdortgenin boyunda); arayuz katmani kancanin cevresinde dondurur (arkada bosluk kalmaz).
    anahtarlar = []
    for (x, _r, _d), a in zip(KYS_ANAHTARLAR, kys_anahtar_alanlari(px_x, px_y)):
        p = kys_resimde(x, KYS_KANCA['y'], z0 + KYS_KANCA['dz'], th)
        anahtarlar.append({"x0": round(a[0] / float(px_x), 5), "y0": round(a[1] / float(px_y), 5), "x1": round(a[2] / float(px_x), 5),
                           "y1": round(a[3] / float(px_y), 5), "px": round(p[0], 5), "py": round(p[1], 5)})
    # takvim: kipirdayan sag alt kose (kenarlari bos kagitta; disarida duvar payi: sayfanin golgesi de doner), sayfanin tamami,
    # ay / yil basliginin ve gun izgarasinin yeri (arayuz gercek tarihe gore cizer)
    B = kys_takvim_bolgeleri()

    def alan(k, y):
        a = kys_alan(k, y, th)
        return {"x0": round(a[0], 5), "y0": round(a[1], 5), "x1": round(a[2], 5), "y1": round(a[3], 5)}
    ks = B['kose']
    takvim = kesit(ks[0], ks[1], ks[2], ks[3], KYS_TAKVIM_Y, ks[0], ks[3])
    sf = B['sayfa']
    koseler = []
    for (x, z) in ((sf[0], sf[3]), (sf[1], sf[3]), (sf[1], sf[2]), (sf[0], sf[2])):          # sol ust, sag ust, sag alt, sol alt
        u, v = kys_resimde(x, KYS_TAKVIM_Y, z, th)
        koseler += [round(u, 5), round(v, 5)]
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
    G, xm = KYS_GOSTERGE, (S['x0'] + S['x1']) / 2.0
    gosterge = kesit(xm - G['g'] / 2.0, xm + G['g'] / 2.0, G['z'] - G['y'] / 2.0, G['z'] + G['y'] / 2.0, -KYS_SALTER_D - 0.0012, xm, G['z'])
    ya = kys_yama_alanlari(px_x, px_y)
    return {"lamba": nokta(*agiz), "lambaHedef": nokta(*lh), "anahtarlar": anahtarlar, "takvim": takvim, "panolar": panolar,
            "isikAnahtari": salter, "anahtarYama": ya["anahtar"]["alan"], "lambaYama": ya["lamba"]["alan"],
            "takvimSayfa": alan(B['sayfa'], KYS_TAKVIM_Y), "takvimGorsel": alan(B['gorsel'], KYS_TAKVIM_Y - 0.0003),
            "gosterge": gosterge, "takvimKoseler": koseler, "takvimBaslik": alan(B['baslik'], KYS_TAKVIM_Y),
            "takvimIzgara": alan(B['izgara'], KYS_TAKVIM_Y), "notlar": kys_notlar(th), "klasorler": kys_klasor_etiketleri(th)}


def kys_anahtar_alanlari(px_x, px_y):
    """Her anahtar takiminin (halka, anahtarlar, etiket, duvardaki golgesi) piksel dikdortgeni (x0, y0, x1, y1; sol ustten):
    citanin hemen altindan golgenin ucuna; yanlarda komsu takimin dikdortgenine dayanir (kanca araligi 0.045 m)."""
    th = kys_th(px_x, px_y)
    z0 = KYS_ASKI['z0']
    out = []
    for (x, _r, _d) in KYS_ANAHTARLAR:
        a = kys_alan((x - 0.027, x + 0.018, z0 - 0.118, z0 - 0.0015), KYS_KANCA['y'], th)
        out.append((max(0, int(round(a[0] * px_x))), max(0, int(round(a[1] * px_y))), min(int(px_x), int(round(a[2] * px_x))), min(int(px_y), int(round(a[3] * px_y)))))
    return out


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
    out.append(("kasket", 'duvar', C['x'] - C['r'] * 1.12, C['x'] + C['r'] * 1.12, -0.235, 0.0, C['z'] - C['r'] * 1.80, C['z'] + 0.040))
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


KYS_SURUM = 3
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
    "yama_lamba_sonuk.png'nin resimdeki yeri: kolun kapali hali, sonuk lamba), takvimSayfa / takvimKoseler / takvimBaslik / "
    "takvimIzgara (duvar takviminin kagidi, ay-yil basliginin ve gun izgarasinin yeri: render'da bos, arayuz gercek tarihi "
    "cizer), notlar (panodaki bos kagitlar: arayuz dile gore el yazisi yazar; x, y merkez, g / b en ve boy resim genisligine "
    "oran, aci derece), klasorler (klasor sirt etiketleri; dik = 1: yazi asagidan yukari), takvimGorsel (takvimin ustundeki "
    "aylik resmin yeri: takvim_01..12.png), gosterge (isik anahtarinin LED penceresi). anahtarlar: tam uretimde sahne.png'de "
    "anahtar YOKTUR; her takim golgesiyle anahtar_<n>.png katmanidir (bu dikdortgenin boyunda, saydam).")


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


# KYS-TAKVIM-BASLA
# ================================================================== TAKVIM RESIMLERI (saf Python + numpy; Blender gerekmez)
# Duvar takviminin ust resmi AYA GORE degisir: on iki kucuk stilize (duz renkli) cizim, hepsi ayni dilde: gokyuzu, sehir silueti
# ya da doga, yol, motorlu Order Please kuryesi (turuncu teslimat kutusu) ve sol ustte "ORDER PLEASE" rozeti; aya ozgu olan
# hava, bitki ve esya. Cycles ile cizilmez (render maliyeti yok): kyt_resim numpy ile uretir (3x ust ornekleme, sonra kucultme).
# Tam uretimde her resim sahnedeki BOS takvim kagidinin o bolgedeki isigi ile carpilip (ky_takvim_resimleri_yaz) takvim_01..12.png
# olarak yazilir: resim sahnenin isigini, golgesini ve tonunu tasir. Arayuz (UiKayitlarYazi.cs) o anki ayin resmini
# yerlesim.json > canli > takvimGorsel dikdortgenine koyar.
# Depodaki takvim_*.png'ler (render alinmadan once) ayni cizimin duz, isiksiz hali: tam uretim ustlerine yazar.
KYT_BOY = (360, 200)         # resim (piksel): takvimdeki yerinin (0.164 x 0.0915 m) yaklasik 2 kati
KYT_UST = 3                  # ust ornekleme (kenar yumusatma)
KYT_TURUNCU, KYT_KREM, KYT_KOYU = '#E8731C', '#FFF3DF', '#2B2A33'
# 5 x 7 nokta harfler (rozet yazisi; yalniz gereken harfler)
KYT_HARF = {
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    ' ': ("00000",) * 7,
}


def kyt_rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


class KytTuval:
    """Kucuk yazilim tuvali: koordinatlar tasarim pikseli (x saga, y ASAGI; KYT_BOY), cizim KYT_UST kat buyuk dizide."""

    def __init__(self, tohum=1):
        import numpy as np
        import random as _r
        self.np = np
        self.w, self.h = KYT_BOY
        self.s = KYT_UST
        self.a = np.zeros((self.h * self.s, self.w * self.s, 3), dtype=np.float32)
        self.rnd = _r.Random(tohum)

    def _kutu(self, x0, y0, x1, y1):
        """Tasarim dikdortgeni -> dizi dilimi ve o dilimin ornek merkezleri (X, Y; tasarim pikseli). Bos ise None."""
        np, s = self.np, self.s
        ix0, ix1 = max(0, int(math.floor(x0 * s))), min(self.w * s, int(math.ceil(x1 * s)))
        iy0, iy1 = max(0, int(math.floor(y0 * s))), min(self.h * s, int(math.ceil(y1 * s)))
        if ix1 <= ix0 or iy1 <= iy0:
            return None
        X = (np.arange(ix0, ix1, dtype=np.float32) + 0.5)[None, :] / s
        Y = (np.arange(iy0, iy1, dtype=np.float32) + 0.5)[:, None] / s
        return (slice(iy0, iy1), slice(ix0, ix1)), X, Y

    def _boya(self, dilim, maske, renk, alfa=1.0):
        c = self.np.array(kyt_rgb(renk) if isinstance(renk, str) else renk, dtype=self.np.float32)
        m = (maske.astype(self.np.float32) * alfa)[:, :, None]
        self.a[dilim] = self.a[dilim] * (1.0 - m) + c * m

    def dik(self, x0, y0, x1, y1, renk, alfa=1.0):
        k = self._kutu(x0, y0, x1, y1)
        if k:
            self._boya(k[0], (k[1] >= x0) & (k[1] < x1) & (k[2] >= y0) & (k[2] < y1), renk, alfa)

    def elips(self, cx, cy, rx, ry, renk, alfa=1.0):
        k = self._kutu(cx - rx, cy - ry, cx + rx, cy + ry)
        if k:
            self._boya(k[0], ((k[1] - cx) / rx) ** 2 + ((k[2] - cy) / ry) ** 2 <= 1.0, renk, alfa)

    def daire(self, cx, cy, r, renk, alfa=1.0):
        self.elips(cx, cy, r, r, renk, alfa)

    def cizgi(self, x0, y0, x1, y1, kal, renk, alfa=1.0):
        np = self.np
        k = self._kutu(min(x0, x1) - kal, min(y0, y1) - kal, max(x0, x1) + kal, max(y0, y1) + kal)
        if not k:
            return
        dx, dy = x1 - x0, y1 - y0
        l2 = max(1e-9, dx * dx + dy * dy)
        t = np.clip(((k[1] - x0) * dx + (k[2] - y0) * dy) / l2, 0.0, 1.0)
        self._boya(k[0], (k[1] - x0 - t * dx) ** 2 + (k[2] - y0 - t * dy) ** 2 <= (kal / 2.0) ** 2, renk, alfa)

    def yol(self, pts, kal, renk, alfa=1.0):
        for p, q in zip(pts, pts[1:]):
            self.cizgi(p[0], p[1], q[0], q[1], kal, renk, alfa)

    def cokgen(self, pts, renk, alfa=1.0):
        np = self.np
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        k = self._kutu(min(xs), min(ys), max(xs), max(ys))
        if not k:
            return
        X, Y = k[1], k[2]
        ic = np.zeros((Y.shape[0], X.shape[1]), dtype=bool)
        n = len(pts)
        for i in range(n):
            (xa, ya), (xb, yb) = pts[i], pts[(i + 1) % n]
            if ya == yb:
                continue
            kes = ((ya > Y) != (yb > Y)) & (X < (xb - xa) * (Y - ya) / (yb - ya) + xa)
            ic ^= kes
        self._boya(k[0], ic, renk, alfa)

    def degrade(self, y0, y1, ust, alt):
        np = self.np
        k = self._kutu(0, y0, self.w, y1)
        if not k:
            return
        t = np.clip((k[2] - y0) / max(1e-6, y1 - y0), 0.0, 1.0)[:, :, None]
        a, b = np.array(kyt_rgb(ust), dtype=np.float32), np.array(kyt_rgb(alt), dtype=np.float32)
        self.a[k[0]] = np.broadcast_to(a * (1.0 - t) + b * t, self.a[k[0]].shape)

    def sonuc(self):
        """-> (h, w, 3) dizi, satirlar USTTEN asagi."""
        s = self.s
        return self.a.reshape(self.h, s, self.w, s, 3).mean(axis=(1, 3))


# ------------------------------------------------------------------ ortak parcalar
def kyt_siluet(t, taban, renk, en_az, en_cok, pencere=None, kar=None, x0=0.0, x1=None, tohum=3, oran=0.5):
    """Sehir silueti: tabandan yukari farkli boyda binalar; pencere: isikli pencere rengi; kar: catilarda kar rengi."""
    r = __import__('random').Random(tohum)
    x = x0
    x1 = t.w if x1 is None else x1
    while x < x1:
        w = 16 + 22 * r.random()
        h = en_az + (en_cok - en_az) * r.random()
        t.dik(x, taban - h, x + w, taban, renk)
        if r.random() < 0.3:
            t.dik(x + w * 0.3, taban - h - 7, x + w * 0.5, taban - h, renk)                    # baca / asansor kulesi
        if kar:
            t.dik(x - 1, taban - h - 2.5, x + w + 1, taban - h + 1.5, kar)
        if pencere:
            for wy in range(int(h // 11)):
                for wx in range(int((w - 5) // 8)):
                    if r.random() < oran:
                        t.dik(x + 4 + wx * 8, taban - h + 5 + wy * 11, x + 8 + wx * 8, taban - h + 11 + wy * 11, pencere)
        x += w + 2


def kyt_tepe(t, taban, yuk, renk, faz=0.0, dalga=1.0):
    pts = [(0, t.h), (0, taban)]
    for i in range(0, 37):
        x = i * t.w / 36.0
        pts.append((x, taban - yuk * (0.5 + 0.5 * math.sin(x * 0.021 * dalga + faz)) - yuk * 0.25 * math.sin(x * 0.053 * dalga + faz * 2.0)))
    pts += [(t.w, taban), (t.w, t.h)]
    t.cokgen(pts, renk)


def kyt_yol(t, y0=168.0, renk='#3B3A40', serit='#F2E7CF', kenar=None):
    t.dik(0, y0, t.w, t.h, renk)
    if kenar:
        t.dik(0, y0, t.w, y0 + 3, kenar)
    for i in range(8):
        t.dik(10 + i * 48, y0 + 15, 34 + i * 48, y0 + 18, serit)


def kyt_rozet(t):
    """Sol ustte marka rozeti: turuncu yuvarlak koseli serit, krem cerceve, nokta harflerle ORDER PLEASE."""
    x0, y0, w, h = 9.0, 8.0, 118.0, 23.0
    for (dx, renk) in ((0.0, KYT_KREM), (1.8, KYT_TURUNCU)):
        t.dik(x0 + dx + 5, y0 + dx, x0 + w - dx - 5, y0 + h - dx, renk)
        t.dik(x0 + dx, y0 + dx + 5, x0 + w - dx, y0 + h - dx - 5, renk)
        for (cx, cy) in ((x0 + 5 + dx, y0 + 5 + dx), (x0 + w - 5 - dx, y0 + 5 + dx), (x0 + 5 + dx, y0 + h - 5 - dx), (x0 + w - 5 - dx, y0 + h - 5 - dx)):
            t.daire(cx, cy, 5.0, renk)
    p = 1.45
    x = x0 + (w - 12 * 6 * p + p) / 2.0
    for ch in "ORDER PLEASE":
        for j, satir in enumerate(KYT_HARF[ch]):
            for i, b in enumerate(satir):
                if b == '1':
                    t.dik(x + i * p, y0 + 6.4 + j * p, x + (i + 1) * p + 0.25, y0 + 6.4 + (j + 1) * p + 0.25, KYT_KREM)
        x += 6 * p


def kyt_kurye(t, x, zemin, mont='#2F5E8C', kask='#F2F2F2', atki=None, semsiye=None, bot=None, kol_kisa=False, gozluk=False):
    """Motorlu kurye (saga gider): iki teker, govde, arkada turuncu teslimat kutusu, surucu. x: arka tekerin merkezi; zemin: yolun
    ustu (y). Aya gore: atki (renk), semsiye (renk), bot (kalin kar botu rengi), kol_kisa (yazlik), gozluk (gunes gozlugu)."""
    koyu, ten = KYT_KOYU, '#E9B48A'
    yt = zemin - 9.0                                                                           # teker merkezi
    for cx in (x, x + 46):
        t.daire(cx, yt, 9.0, koyu)
        t.daire(cx, yt, 4.6, '#B9BCC0')
        t.daire(cx, yt, 1.8, koyu)
    t.cokgen([(x - 6, yt - 9), (x + 20, yt - 9), (x + 26, yt - 2), (x + 38, yt - 2), (x + 43, yt - 22), (x + 47, yt - 22), (x + 44, yt + 2), (x + 2, yt + 2)], '#C9483A')   # govde
    t.dik(x - 4, yt - 13, x + 19, yt - 9, koyu)                                                # sele
    t.cizgi(x + 44, yt - 22, x + 41, yt - 33, 2.6, koyu)                                       # gidon mili
    t.cizgi(x + 37, yt - 34, x + 45, yt - 32, 2.6, koyu)
    t.daire(x + 49, yt - 17, 2.6, '#FFE28A')                                                   # far
    # teslimat kutusu (arkada): turuncu, krem serit, koyu kapak cizgisi
    t.dik(x - 20, yt - 38, x + 4, yt - 13, KYT_TURUNCU)
    t.dik(x - 20, yt - 38, x + 4, yt - 34, '#B4520F')
    t.dik(x - 20, yt - 24, x + 4, yt - 20, KYT_KREM)
    # surucu: bacak, govde, kol, bas
    t.cizgi(x + 12, yt - 15, x + 27, yt - 9, 6.0, koyu)                                        # uyluk
    t.cizgi(x + 27, yt - 9, x + 27, yt - 1, 5.0, koyu)                                         # baldir
    if bot:
        t.dik(x + 23, yt - 8, x + 33, yt + 1, bot)
        t.dik(x + 23, yt - 9, x + 31, yt - 6.5, KYT_KREM)
    else:
        t.dik(x + 24, yt - 2.5, x + 33, yt + 1, '#1A1A1E')
    t.cokgen([(x + 6, yt - 15), (x + 18, yt - 15), (x + 24, yt - 40), (x + 13, yt - 42)], mont)  # govde
    t.cizgi(x + 21, yt - 37, x + 31, yt - 29, 5.0, ten if kol_kisa else mont)                  # kol
    t.cizgi(x + 31, yt - 29, x + 39, yt - 33, 4.2, ten if kol_kisa else mont)
    if kol_kisa:
        t.cizgi(x + 20, yt - 38, x + 25, yt - 34, 5.4, mont)
    t.daire(x + 39.5, yt - 33.5, 2.4, koyu if not kol_kisa else ten)                           # el / eldiven
    t.daire(x + 22, yt - 47, 6.4, ten)                                                         # bas
    t.cokgen([(x + 14.5, yt - 47), (x + 15.5, yt - 53), (x + 21, yt - 55.5), (x + 27, yt - 54), (x + 29.5, yt - 48.5), (x + 24, yt - 49.5)], kask)   # kask
    if gozluk:
        t.dik(x + 23.5, yt - 49, x + 29, yt - 46.4, koyu)
    if atki:
        t.dik(x + 15, yt - 43, x + 26, yt - 39.5, atki)
        t.cokgen([(x + 15, yt - 42), (x + 5, yt - 40), (x + 3, yt - 36), (x + 14, yt - 39)], atki)   # ruzgarda ucusan uc
    if semsiye:
        t.cizgi(x + 30, yt - 30, x + 30, yt - 66, 1.6, koyu)
        pts = [(x + 4, yt - 64)] + [(x + 30 + 26 * math.cos(a), yt - 64 - 15 * math.sin(a)) for a in [math.pi * i / 12.0 for i in range(12, -1, -1)]]
        t.cokgen(pts, semsiye)
        for i in range(1, 4):
            t.cizgi(x + 4 + i * 13, yt - 64, x + 30, yt - 79, 0.8, KYT_KREM, 0.55)


def kyt_agac(t, x, zemin, boy, yaprak, govde='#6B4A2E', yapraksiz=False, cicek=None, tohum=1):
    r = __import__('random').Random(tohum)
    t.dik(x - boy * 0.045, zemin - boy * 0.5, x + boy * 0.045, zemin, govde)
    if yapraksiz:
        for (dx, dy) in ((-0.22, 0.78), (0.2, 0.84), (-0.08, 0.98), (0.1, 0.66), (-0.3, 0.6)):
            t.cizgi(x, zemin - boy * 0.45, x + boy * dx, zemin - boy * dy, max(1.0, boy * 0.03), govde)
        return
    for (dx, dy, rr) in ((0.0, 0.74, 0.30), (-0.2, 0.60, 0.22), (0.2, 0.62, 0.23), (0.0, 0.56, 0.24)):
        t.daire(x + boy * dx, zemin - boy * dy, boy * rr, yaprak)
    if cicek:
        for _ in range(int(boy * 0.5)):
            a, d = r.random() * 6.283, r.random() ** 0.5 * boy * 0.3
            t.daire(x + d * math.cos(a), zemin - boy * 0.68 + d * math.sin(a) * 0.8, max(0.9, boy * 0.028), cicek)


def kyt_cam(t, x, zemin, boy, renk='#1F5B45', kar=None):
    for i, (y0, y1, g) in enumerate(((1.0, 0.62, 0.20), (0.74, 0.34, 0.27), (0.48, 0.08, 0.34))):
        t.cokgen([(x, zemin - boy * y0), (x + boy * g, zemin - boy * y1), (x - boy * g, zemin - boy * y1)], renk)
        if kar:
            t.cokgen([(x, zemin - boy * y0), (x + boy * g * 0.42, zemin - boy * (y0 - (y0 - y1) * 0.42)), (x - boy * g * 0.42, zemin - boy * (y0 - (y0 - y1) * 0.42))], kar)
    t.dik(x - boy * 0.04, zemin - boy * 0.08, x + boy * 0.04, zemin, '#6B4A2E')


def kyt_serpistir(t, adet, fn, tohum, x0=0.0, x1=None, y0=0.0, y1=None):
    r = __import__('random').Random(tohum)
    x1 = t.w if x1 is None else x1
    y1 = t.h if y1 is None else y1
    for _ in range(adet):
        fn(x0 + (x1 - x0) * r.random(), y0 + (y1 - y0) * r.random(), r)


def kyt_kalp(t, x, y, b, renk, alfa=1.0):
    t.daire(x - b * 0.25, y - b * 0.12, b * 0.29, renk, alfa)
    t.daire(x + b * 0.25, y - b * 0.12, b * 0.29, renk, alfa)
    t.cokgen([(x - b * 0.52, y - 0.02 * b), (x + b * 0.52, y - 0.02 * b), (x, y + b * 0.55)], renk, alfa)


def kyt_cicek(t, x, zemin, boy, renk, orta='#FFD34D'):
    t.cizgi(x, zemin, x, zemin - boy, 1.1, '#3F7D4E')
    for i in range(5):
        a = i * 1.2566
        t.daire(x + boy * 0.22 * math.cos(a), zemin - boy + boy * 0.22 * math.sin(a), boy * 0.17, renk)
    t.daire(x, zemin - boy, boy * 0.13, orta)


def kyt_yaprak(t, x, y, b, renk, aci):
    c, s_ = math.cos(aci), math.sin(aci)
    t.cokgen([(x + b * c, y + b * s_), (x - b * 0.5 * s_, y + b * 0.5 * c), (x - b * c, y - b * s_), (x + b * 0.5 * s_, y - b * 0.5 * c)], renk)


def kyt_bulut(t, x, y, b, renk='#FFFFFF', alfa=1.0):
    for (dx, dy, r) in ((-0.9, 0.1, 0.55), (-0.3, -0.25, 0.75), (0.45, -0.1, 0.65), (1.0, 0.15, 0.45)):
        t.daire(x + dx * b, y + dy * b, r * b, renk, alfa)
    t.dik(x - 1.2 * b, y + 0.1 * b, x + 1.3 * b, y + 0.6 * b, renk, alfa)
    t.daire(x - 1.2 * b, y + 0.35 * b, 0.25 * b, renk, alfa)
    t.daire(x + 1.3 * b, y + 0.35 * b, 0.25 * b, renk, alfa)


# ------------------------------------------------------------------ aylar
def kyt_resim(ay):
    """ay (1-12) -> (h, w, 3) dizi (0-1; satirlar USTTEN asagi). Her ay ayni duzende: gok, arka plan, yol, kurye, aya ozgu ogeler, rozet."""
    t = KytTuval(ay * 17 + 3)
    Z = 168.0                                                                                  # yolun ustu
    if ay == 1:      # Ocak: karli sehir, kar yagiyor, kurye kar botlu ve atkili
        t.degrade(0, Z, '#8FB4D9', '#DCE9F5')
        kyt_siluet(t, Z, '#6E88A8', 40, 95, pencere='#FFE7A8', kar='#FFFFFF', tohum=11, oran=0.35)
        t.dik(0, Z - 7, t.w, Z, '#FFFFFF')
        for x in (0, 70, 150, 215, 300):
            t.elips(x + 20, Z - 6, 34, 9, '#FFFFFF')
        kyt_yol(t, Z, '#55606E', '#E8EEF5', kenar='#FFFFFF')
        kyt_kurye(t, 150, Z + 14, mont='#B8232F', atki='#F2C744', bot='#7A4A22')
        kyt_serpistir(t, 90, lambda x, y, r: t.daire(x, y, 1.0 + 1.3 * r.random(), '#FFFFFF', 0.95), 5, y1=Z + 20)
    elif ay == 2:    # Subat: soguk, pembe gok, kalpler
        t.degrade(0, Z, '#F3B6C6', '#FBE3E6')
        kyt_siluet(t, Z, '#B5708A', 35, 90, pencere='#FFE7EC', kar='#FFF6F8', tohum=23, oran=0.4)
        kyt_yol(t, Z, '#5B4A58', '#F7E3E8', kenar='#FFF6F8')
        kyt_kurye(t, 60, Z + 14, mont='#7A3B69', atki='#FFFFFF')
        kyt_serpistir(t, 16, lambda x, y, r: kyt_kalp(t, x, y, 9 + 13 * r.random(), ('#D7263D', '#FF6F91', '#FFFFFF')[r.randrange(3)], 0.92), 8, x0=130, y0=14, y1=Z - 52)
        kyt_kalp(t, 44, 118, 11, '#D7263D')                                                    # kutudan ucan kalp
        kyt_serpistir(t, 30, lambda x, y, r: t.daire(x, y, 1.0 + r.random(), '#FFFFFF', 0.9), 2, y1=Z)
    elif ay == 3:    # Mart: bahar, cicek acmis agaclar, cicekler
        t.degrade(0, Z, '#9AD4F0', '#E6F6FF')
        kyt_bulut(t, 250, 34, 15)
        kyt_bulut(t, 160, 52, 9)
        kyt_tepe(t, Z - 18, 34, '#9CCB7A', 0.6)
        kyt_tepe(t, Z, 16, '#7DB661', 2.0, 1.6)
        for i, x in enumerate((36, 118, 300, 338)):
            kyt_agac(t, x, Z - 4, 62 + 10 * (i % 2), '#F7B7CF', cicek='#FFFFFF', tohum=i)
        kyt_yol(t, Z, '#4A4A52')
        kyt_serpistir(t, 26, lambda x, y, r: kyt_cicek(t, x, Z + 1, 7 + 6 * r.random(), ('#FFFFFF', '#FF7FA8', '#FFD34D', '#B28DFF')[r.randrange(4)]), 4)
        kyt_kurye(t, 180, Z + 14, mont='#3F7D4E')
    elif ay == 4:    # Nisan: yagmur, semsiyeli kurye, su birikintileri
        t.degrade(0, Z, '#7D93A8', '#C5D3DD')
        kyt_bulut(t, 70, 58, 24, '#5E7186')
        kyt_bulut(t, 215, 30, 28, '#5E7186')
        kyt_bulut(t, 320, 62, 20, '#6B7F94')
        kyt_siluet(t, Z, '#5D7389', 35, 80, pencere='#FFE7A8', tohum=41, oran=0.3)
        kyt_yol(t, Z, '#3E4A57', '#C9D6E0')
        for (x, w) in ((60, 30), (250, 38), (322, 22)):
            t.elips(x, Z + 22, w, 4.5, '#8FB0CC', 0.8)
        kyt_serpistir(t, 120, lambda x, y, r: t.cizgi(x, y, x - 4, y + 11, 1.0, '#E4F0FA', 0.75), 6, y0=40, y1=Z + 24)
        kyt_kurye(t, 150, Z + 14, mont='#E2B21E', semsiye='#D7263D')
    elif ay == 5:    # Mayis: cicekli park
        t.degrade(0, Z, '#7CC7F2', '#DDF3FF')
        t.daire(304, 40, 19, '#FFE066')
        kyt_bulut(t, 150, 36, 12)
        kyt_tepe(t, Z - 12, 44, '#7CC46B', 1.2)
        kyt_tepe(t, Z, 22, '#5FAE55', 3.0, 1.4)
        for i, (x, b) in enumerate(((30, 78), (96, 60), (268, 70), (335, 84))):
            kyt_agac(t, x, Z - 3, b, '#3F9A4A', cicek=('#FFFFFF', '#FF9EC4')[i % 2], tohum=i + 5)
        t.dik(200, Z - 20, 246, Z - 17, '#8A5A32')                                             # park banki
        t.dik(200, Z - 30, 246, Z - 27, '#8A5A32')
        for x in (204, 240):
            t.dik(x, Z - 30, x + 3, Z - 6, '#5E3D22')
        kyt_yol(t, Z, '#4A4A52')
        kyt_serpistir(t, 46, lambda x, y, r: kyt_cicek(t, x, y, 6 + 6 * r.random(), ('#FFFFFF', '#FF5E8A', '#FFD34D', '#FF9B42', '#B28DFF')[r.randrange(5)]), 9, y0=Z - 8, y1=Z + 2)
        kyt_kurye(t, 128, Z + 14, mont='#E8731C', kol_kisa=True)
    elif ay == 6:    # Haziran: gunesli sahil yolu
        t.degrade(0, 96, '#4FB3F0', '#BFE8FF')
        t.daire(292, 44, 24, '#FFE066')
        t.dik(0, 96, t.w, Z, '#1E88C8')
        for i in range(5):
            for j in range(9):
                t.dik(j * 44 + (i % 2) * 20, 106 + i * 9, j * 44 + (i % 2) * 20 + 20, 107.6 + i * 9, '#CFF0FF', 0.8)
        t.cokgen([(214, 96), (232, 70), (236, 96)], '#FFFFFF')                                 # yelkenli
        t.cokgen([(238, 96), (238, 76), (252, 96)], '#FFE9C9')
        t.dik(208, 96, 258, 100, '#B8232F')
        t.dik(0, Z - 16, t.w, Z, '#F2DBA0')                                                    # kum
        kyt_yol(t, Z, '#4A4A52')
        for x in (24, 330):                                                                    # palmiyeler
            t.yol([(x, Z - 4), (x + 4, Z - 40), (x + 2, Z - 76)], 4.0, '#8A5A32')
            for a in (-2.6, -2.1, -1.5, -0.9, -0.4):
                t.yol([(x + 2, Z - 76), (x + 2 + 20 * math.cos(a), Z - 76 + 14 * math.sin(a)), (x + 2 + 34 * math.cos(a), Z - 70 + 20 * math.sin(a) + 8)], 3.6, '#2E8B4E')
        kyt_kurye(t, 120, Z + 14, mont='#FFFFFF', kol_kisa=True, gozluk=True)
    elif ay == 7:    # Temmuz: sicak, dondurma
        t.degrade(0, Z, '#FF9B42', '#FFE7A0')
        t.daire(84, 62, 30, '#FFF2B0')
        for i in range(14):
            a = i * 6.283 / 14.0
            t.cizgi(84 + 36 * math.cos(a), 62 + 36 * math.sin(a), 84 + 50 * math.cos(a), 62 + 50 * math.sin(a), 3.0, '#FFF2B0')
        kyt_siluet(t, Z, '#D9702E', 30, 70, pencere='#FFE7A8', tohum=71, oran=0.3, x0=150)
        # dondurma arabasi: tente, govde, kocaman kulah
        t.dik(238, Z - 46, 318, Z - 6, '#FFFFFF')
        for i in range(5):
            t.dik(234 + i * 18, Z - 60, 243 + i * 18, Z - 46, '#FF6F91')
            t.dik(243 + i * 18, Z - 60, 252 + i * 18, Z - 46, '#FFFFFF')
        t.daire(254, Z - 2, 7, KYT_KOYU)
        t.daire(304, Z - 2, 7, KYT_KOYU)
        t.cokgen([(264, Z - 30), (292, Z - 30), (278, Z - 8)], '#D9A05B')
        t.daire(270, Z - 33, 8.5, '#FF8FB1')
        t.daire(286, Z - 33, 8.5, '#FFF3C4')
        t.daire(278, Z - 42, 8.5, '#8B5A3C')
        kyt_yol(t, Z, '#5A4A44')
        kyt_kurye(t, 120, Z + 14, mont='#2FA4A0', kol_kisa=True, gozluk=True)
    elif ay == 8:    # Agustos: tatil; plaj semsiyesi, bavul, ucak
        t.degrade(0, 100, '#3FA9F5', '#C9EEFF')
        kyt_bulut(t, 96, 60, 12)
        t.cokgen([(236, 40), (286, 34), (292, 38), (240, 46)], '#FFFFFF')                     # ucak
        t.cokgen([(256, 40), (270, 24), (276, 26), (268, 40)], '#D9E4EE')
        t.cokgen([(238, 42), (232, 30), (238, 30), (246, 41)], '#D9E4EE')
        t.cizgi(120, 49, 232, 43, 1.2, '#FFFFFF', 0.7)
        t.dik(0, 100, t.w, Z, '#18A0C8')
        for i in range(4):
            for j in range(9):
                t.dik(j * 44 + (i % 2) * 22, 110 + i * 9, j * 44 + (i % 2) * 22 + 18, 111.6 + i * 9, '#CFF4FF', 0.8)
        t.dik(0, Z - 26, t.w, Z, '#F5DFA6')
        t.cizgi(288, Z - 4, 284, Z - 58, 2.4, '#8A5A32')                                       # plaj semsiyesi
        for i in range(6):
            a0, a1 = math.pi * (1.0 - i / 6.0), math.pi * (1.0 - (i + 1) / 6.0)
            t.cokgen([(284, Z - 58), (284 + 40 * math.cos(a0), Z - 58 - 22 * math.sin(a0)), (284 + 40 * math.cos(a1), Z - 58 - 22 * math.sin(a1))], ('#D7263D', '#FFFFFF')[i % 2])
        t.dik(300, Z - 14, 340, Z - 10, '#2F8FD0')                                             # sezlong
        t.cizgi(300, Z - 12, 290, Z - 26, 3.6, '#2F8FD0')
        t.dik(214, Z - 26, 246, Z - 4, '#C9483A')                                              # bavul
        t.dik(224, Z - 31, 236, Z - 26, KYT_KOYU)
        t.dik(214, Z - 17, 246, Z - 14, '#FFD34D')
        kyt_yol(t, Z, '#4A4A52')
        kyt_kurye(t, 100, Z + 14, mont='#FFD34D', kol_kisa=True, gozluk=True)
    elif ay == 9:    # Eylul: okul, yaprak dokumunun baslangici
        t.degrade(0, Z, '#8CC6EA', '#F2EBD2')
        kyt_bulut(t, 300, 36, 12)
        kyt_tepe(t, Z, 14, '#9DB85C', 1.0, 1.5)
        t.dik(196, Z - 62, 322, Z - 2, '#D98E5F')                                              # okul
        t.cokgen([(190, Z - 62), (259, Z - 92), (328, Z - 62)], '#9C4A32')
        t.daire(259, Z - 72, 7.5, '#FFFFFF')
        t.cizgi(259, Z - 72, 259, Z - 77, 1.2, KYT_KOYU)
        t.cizgi(259, Z - 72, 263, Z - 71, 1.2, KYT_KOYU)
        t.dik(250, Z - 30, 268, Z - 2, '#6B3A22')
        for i in range(2):
            for x in (206, 226, 278, 298):
                t.dik(x, Z - 54 + i * 24, x + 12, Z - 40 + i * 24, '#CFEAFF')
        t.cizgi(259, Z - 92, 259, Z - 112, 1.6, KYT_KOYU)                                      # bayrak diregi
        t.dik(259, Z - 112, 277, Z - 102, KYT_TURUNCU)
        for i, (x, renk) in enumerate(((28, '#7FAE4A'), (88, '#C9B23C'), (346, '#D99A3A'))):
            kyt_agac(t, x, Z - 3, 70 - 6 * i, renk, tohum=i)
        kyt_yol(t, Z, '#4A4A52')
        kyt_serpistir(t, 16, lambda x, y, r: kyt_yaprak(t, x, y, 3.5 + 2 * r.random(), ('#D99A3A', '#C9B23C', '#C96A2E')[r.randrange(3)], r.random() * 3.1), 12, y0=60, y1=Z + 6)
        kyt_kurye(t, 112, Z + 14, mont='#2F5E8C')
    elif ay == 10:   # Ekim: turuncu sonbahar yapraklari
        t.degrade(0, Z, '#F2C078', '#FBEBCB')
        kyt_tepe(t, Z - 14, 40, '#D98A3A', 0.4)
        kyt_tepe(t, Z, 18, '#B9652A', 2.4, 1.5)
        for i, (x, b, renk) in enumerate(((26, 84, '#E2572B'), (92, 64, '#F29F3A'), (236, 72, '#D9442A'), (296, 90, '#F2B43A'), (346, 66, '#C9541E'))):
            kyt_agac(t, x, Z - 3, b, renk, tohum=i)
        kyt_yol(t, Z, '#4F4640')
        kyt_serpistir(t, 60, lambda x, y, r: kyt_yaprak(t, x, y, 3.5 + 3 * r.random(), ('#E2572B', '#F29F3A', '#D9442A', '#F2B43A', '#8A3A1E')[r.randrange(5)], r.random() * 3.1), 14, y0=46, y1=t.h - 4)
        kyt_kurye(t, 140, Z + 14, mont='#6B3A22', atki='#F2C744')
    elif ay == 11:   # Kasim: sisli, yagmurlu sehir; sokak lambasi
        t.degrade(0, Z, '#6F7C8A', '#B9C2C9')
        kyt_siluet(t, Z, '#8E99A4', 60, 110, tohum=111)
        kyt_siluet(t, Z, '#5C6875', 30, 78, pencere='#FFD98A', tohum=112, oran=0.45)
        for (y, a) in ((Z - 70, 0.35), (Z - 44, 0.45), (Z - 20, 0.5)):
            for x in (40, 150, 260, 350):
                t.elips(x + (y % 37), y, 78, 9, '#D5DBE0', a)
        t.cizgi(300, Z, 300, Z - 86, 2.6, KYT_KOYU)                                            # sokak lambasi
        t.cizgi(300, Z - 86, 282, Z - 90, 2.6, KYT_KOYU)
        t.daire(280, Z - 86, 17, '#FFE7A8', 0.28)
        t.daire(280, Z - 86, 9, '#FFE7A8', 0.5)
        t.daire(280, Z - 87, 4.2, '#FFF6D8')
        kyt_yol(t, Z, '#38424C', '#AEB9C2')
        for (x, w) in ((84, 34), (286, 30)):
            t.elips(x, Z + 22, w, 4.5, '#8A9CAC', 0.8)
        t.elips(286, Z + 22, 12, 2.2, '#FFE7A8', 0.5)
        kyt_serpistir(t, 100, lambda x, y, r: t.cizgi(x, y, x - 3, y + 10, 1.0, '#E4ECF2', 0.6), 16, y0=40, y1=Z + 24)
        kyt_kurye(t, 150, Z + 14, mont='#E8731C', atki='#2B2A33')
    else:            # Aralik: kar, yilbasi isiklari, suslu cam
        t.degrade(0, Z, '#16264F', '#3A4F8C')
        kyt_serpistir(t, 40, lambda x, y, r: t.daire(x, y, 0.8, '#FFFFFF', 0.8), 20, y1=70)
        kyt_siluet(t, Z, '#243561', 40, 96, pencere='#FFD98A', kar='#F2F6FF', tohum=121, oran=0.6)
        t.dik(0, Z - 6, t.w, Z, '#F2F6FF')
        for x in (10, 120, 210, 330):
            t.elips(x, Z - 5, 36, 8, '#F2F6FF')
        kyt_cam(t, 292, Z - 2, 96, '#1F6B4A', kar='#F2F6FF')
        for i, (dx, dy) in enumerate(((0, 84), (-9, 62), (10, 56), (-16, 36), (2, 40), (18, 30), (-24, 14), (-6, 18), (12, 12), (27, 10))):
            t.daire(292 + dx, Z - 2 - dy, 2.8, ('#FFD34D', '#D7263D', '#4FC3F7', '#FFFFFF')[i % 4])
        kyt_kalp(t, 292, Z - 103, 1.0, '#FFD34D')
        t.cokgen([(292, Z - 110), (295, Z - 101), (304, Z - 101), (297, Z - 95), (300, Z - 86), (292, Z - 92), (284, Z - 86), (287, Z - 95), (280, Z - 101), (289, Z - 101)], '#FFD34D')   # yildiz
        for (xa, xb, ya) in ((130, 262, 40), (0, 132, 46)):                                    # isik dizileri
            for i in range(13):
                f = i / 12.0
                x, y = xa + (xb - xa) * f, ya + 34 * f * (1.0 - f) * 1.3
                if i < 12:
                    f2 = (i + 1) / 12.0
                    t.cizgi(x, y, xa + (xb - xa) * f2, ya + 34 * f2 * (1.0 - f2) * 1.3, 0.9, '#0E1730')
                t.daire(x, y + 2.5, 5.0, ('#FFD34D', '#D7263D', '#4FC3F7', '#7CE08A')[i % 4], 0.3)
                t.daire(x, y + 2.5, 2.6, ('#FFD34D', '#D7263D', '#4FC3F7', '#7CE08A')[i % 4])
        kyt_yol(t, Z, '#3C4764', '#DDE6F5', kenar='#F2F6FF')
        kyt_kurye(t, 120, Z + 14, mont='#B8232F', atki='#FFFFFF', bot='#5E3D22', kask='#B8232F')
        t.daire(142, Z - 60.5, 2.6, '#FFFFFF')                                                 # kaskin ponponu
        kyt_serpistir(t, 80, lambda x, y, r: t.daire(x, y, 0.9 + 1.2 * r.random(), '#FFFFFF', 0.95), 22, y1=Z + 20)
    kyt_rozet(t)
    return t.sonuc()
# KYS-TAKVIM-BITTI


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
            katman_kazanc=1.6,
            anahtar_golge_us=1.0)   # anahtar katmanindaki golgenin koyulugu (ussu; > 1: daha acik golge, < 1: daha koyu)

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
KY_ANAHTAR = []   # kanca basina anahtar takiminin nesneleri (halka, anahtarlar, etiketler): sahne.png'de gizli, ayri katmana cizilir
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
    # gosterge penceresi (kolun altinda): gri cerceve, icinde sonuk fume mercek; LED'i arayuz yakar (yesil / turuncu)
    G = KYS_GOSTERGE
    prism(yuvarlak_dikdortgen(G['g'] + 0.0036, G['y'] + 0.0036, (G['y'] + 0.0036) / 2.0), 0.0016, plastik('#B9B5A9', 0.5), loc=(xm, -KYS_SALTER_D - 0.0004, G['z']),
          bevel=0.0004, seg=2, name="Ky_gosterge_cercevesi")
    prism(yuvarlak_dikdortgen(G['g'], G['y'], G['y'] / 2.0), 0.0012, plastik('#3A3F3C', 0.18, 0.7), loc=(xm, -KYS_SALTER_D - 0.0010, G['z']),
          bevel=0.0003, seg=2, name="Ky_gosterge_mercegi")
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


def ky_cizgili_kagit(renk='#F4EFE3', cizgi='#8FA9C8', aralik=KYS_LISTE_SATIR):
    """Cizgili not kagidi: yerel z boyunca esit aralikli ince mavi cizgiler (yazi YOK: arayuz yazar). Cizgiler yerel z = k * aralik'ta."""
    def kur(nt, b, col):
        tc = _d(nt, "ShaderNodeTexCoord")
        ay = _d(nt, "ShaderNodeSeparateXYZ")
        _bag(nt, tc.outputs["Object"], ay.inputs[0])
        sat = _islem(nt, 'FRACT', _islem(nt, 'MULTIPLY', ay.outputs['Z'], 1.0 / aralik))
        cz = _islem(nt, 'LESS_THAN', sat, 0.07)
        v = _koord(nt, (1.0, 1.0, 1.0))
        zemin = _karistir(nt, _aralik(nt, _gurultu(nt, v, 30.0, 3.0, 0.5), 0.3, 0.7, 0.0, 1.0), _ton(col, 0.90), col)
        _bag(nt, _karistir(nt, _islem(nt, 'MULTIPLY', cz, 0.6), zemin, hx(cizgi)), b.inputs["Base Color"])
        _kabartma(nt, b, _gurultu(nt, v, 900.0, 2.0, 0.6), 0.04, 0.0005)
    return _mat(('ky_cizgili', renk, cizgi, aralik), "Ky_cizgili_kagit", renk, 0.85, kur, yansima=0.3)


def ky_pano_notlari_ciz():
    """Ahsap panonun kenarlarina yillar icinde ignelenmis / bantlanmis ufak tefek (KYS_NOTLAR): post-it'ler (alt kenarlari
    kalkik), kartvizitler (kosede kucuk renkli logo), kasa fisleri (basili; panonun kenarindan sarkar), cizgili bir "yapilacaklar"
    kagidi, bir fotograf, ignenin altinda kalmis yirtik kagit koseleri, bant parcalari; bos raptiyeler ve eski zimba telleri.
    KAGITLAR BOS: post-it'lerdeki, kartvizitlerdeki ve listedeki yazi dile bagli oldugu icin arayuzde yazilir (UiKayitlarYazi.cs;
    yerleri kys_canli > notlar). Klips panolarin levhalarina, klipslere ve tirnaklara degmez (kys_daginik_kontrol)."""
    bant = _mat(('bant', '#D8C9A0'), "Ks_bant", '#D8C9A0', 0.28, None, kaplama=0.4)
    for i, n in enumerate(KYS_NOTLAR):
        tur, x, z, w, h, aci, renk, tut = n
        y = kys_not_y(i)
        a = math.radians(aci)
        if tur in ('postit', 'fis', 'liste'):
            mat = kagit(renk) if tur == 'postit' else (ky_cizgili_kagit(renk) if tur == 'liste' else yazili_kagit(renk, '#3A3C46', 190.0, 'Z'))
            kiv = {'postit': 0.006, 'fis': 0.010, 'liste': 0.007}[tur]

            def fn(u, v, w=w, h=h, kiv=kiv, i=i):
                # ustten tutturulmus: alt kenar ve koseler tahtadan kalkar (golgesi duser)
                asagi = (1.0 - v) ** 1.6
                kalk = kiv * asagi * (0.55 + 0.9 * abs(u - 0.5) * 2 * gurultu3(u * 1.5, i * 3.1, 0.0, 7) + 0.3 * fbm(u * 2.0, v * 2.0, i, 2, 9))
                return ((u - 0.5) * w, -max(0.0, kalk), (v - 0.5) * h)
            ag(fn, 8, 12, mat, ad="Not", loc=(x, y, z), rot=(0, a, 0), kalinlik=0.00018)
        elif tur == 'kart':
            box((w, 0.0006, h), kagit(renk, 0.6), (x, y, z), rot=(0, a, 0), bevel=0.0)
            # kucuk renkli logo (sol ust kosede yuvarlak koseli kare) ve altta ince renkli serit; yazi arayuzde
            lr = duz(('#E8731C', '#2F5E8C', '#3F7D4E')[i % 3], 0.6)
            kk = min(w, h) * 0.20
            p_ = ky_not_nokta(n, -w / 2.0 + kk * 0.95, h / 2.0 - kk * 0.95, y - 0.0005)
            prism(yuvarlak_dikdortgen(kk, kk, kk * 0.25), 0.0003, lr, loc=p_, rot=(0, a, 0), bevel=0.0, name="Kart_logo")
            box((w, 0.0003, min(w, h) * 0.06), lr, ky_not_nokta(n, 0.0, -h / 2.0 + min(w, h) * 0.03, y - 0.0005), rot=(0, a, 0), bevel=0.0)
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
def ky_bas_kenari(n, cx, cz, a, b, us=2.0, dalga=0.0, dis=0):
    """Anahtar basi / etiket kenari: (cx, cz) merkezli super elips (yari eksenler a, b; us = 2 elips, buyudukce koseli); dalga:
    kenardaki yonca girintisi (dis adet). n nokta, acilari esit: ring_prism'de ayni acilardaki delik cemberiyle eslesir."""
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        c, s_ = math.cos(t), math.sin(t)
        r = (abs(c / a) ** us + abs(s_ / b) ** us) ** (-1.0 / us)
        if dalga and dis:
            r *= 1.0 + dalga * math.cos(dis * t)
        pts.append((cx + r * c, cz + r * s_))
    return pts


def ky_cember(n, r, cx=0.0, cz=0.0):
    return [(cx + r * math.cos(2 * math.pi * i / n), cz + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def ky_dis_profili(en, z0, z1, tohum, derin=0.0022, uc=0.004, adim=0.0034, cift=False):
    """Anahtar agzinin kenar cizgisi (yerel x saga, z yukari; agiz z0'dan (ust, omuz) z1'e (uc) iner): sirt (sol) duz, dis tarafi
    (sag) farkli derinlikte V kertikli, ucu sivri. cift: iki kenar da (otomobil anahtari) hafif dalgali. -> saat yonunun tersine."""
    rnd = random.Random(tohum)
    sag = [(en / 2.0, z0)]
    z = z0 - 0.004
    while z - adim > z1 + uc:
        d = derin * (0.35 + 0.65 * rnd.random())
        sag += [(en / 2.0, z), (en / 2.0 - d, z - adim * 0.5), (en / 2.0 - d * 0.9, z - adim * 0.72)]
        z -= adim
    sag += [(en / 2.0, z), (en / 2.0, z1 + uc), (en * 0.12, z1)]
    if cift:
        sol = [(-x, zz) for (x, zz) in sag]
    else:
        sol = [(-en / 2.0, z0), (-en / 2.0, z1 + uc * 0.6), (-en * 0.12, z1)]
    return sol + sag[::-1]


def ky_anahtarlik_ciz():
    """Duvarda ince ahsap anahtar askiligi (uc kucuk pirinc kanca). Her kancada, kancanin dibine oturmus bir halka (duvara gore
    donuk durur: elips gorunur) ve halkadan sarkan takim; hepsi halkanin telinden GECER (delikleri telin ustunde), yerleri halka
    boyunca dizilir (ust uste gelenler farkli derinlikte: birbirine girmez), hafif farkli acilarda sarkar:
      1. kanca: pirinc kapi anahtari (yuvarlak bas, disli agiz) + kirmizi plastik etiket (kagit pencereli, kucuk halkayla bagli)
      2. kanca: siyah plastik basli otomobil anahtari + kucuk pirinc asma kilit anahtari + mavi yuvarlak etiket
      3. kanca: eski tip uzun kapi anahtari (halka bas, mil, dil) + uzun sari etiket (kagidi sararmis, bir kosesi kirik)
    Anahtarlar duvardan 1-2 cm uzakta: golgeleri hemen sol altlarina duser (isik sag ustten). Her sey kys_canli'daki anahtar
    kesitlerinin icinde kalir (kesit kancanin cevresinde sallanir)."""
    x0, x1, z0, z1 = KYS_ASKI['x0'], KYS_ASKI['x1'], KYS_ASKI['z0'], KYS_ASKI['z1']
    kutu(x0, x1, KYS_ASKI_Y, 0.0, z0, z1, ahsap('#5A3A1E', '#9A6A3A', 0.55, 'X', 14.0, 0.12, 0.85), bevel=0.002, seg=2)
    pirinc = metal('#B9A56A', 0.35, 0.8)
    celik = metal('#A7A9AC', 0.35, 0.8)
    demir = metal('#5E6064', 0.5, 1.0)
    kagit_m = kagit('#F4F0E4')
    murekkep = duz('#27336B', 0.7)
    for sx in (x0 + 0.012, x1 - 0.012):                                                       # askiligin vidalari
        cyl(0.0035, 0.0016, metal('#8E9196', 0.4, 0.9), (sx, KYS_ASKI_Y - 0.0006, (z0 + z1) / 2.0 + 0.004), axis='Y', bevel=0.0004, segs=10)
    KC, HL = KYS_KANCA, KYS_HALKA
    R = HL['R']
    zb = z0 + KC['dz']                                                                        # kancanin dibi (tel ekseni)
    zr = zb + KC['r'] + HL['r'] - R                                                           # halkanin merkezi: ust ici kancanin teline oturur
    N = 28

    for k, (x, renk, donus) in enumerate(KYS_ANAHTARLAR):
        # kanca: citadan cikar, asagi iner, one ve yukari kivrilir (bardak kancasi); dibinde pul
        cyl(0.0032, 0.0012, pirinc, (x, KYS_ASKI_Y - 0.0006, z0 + 0.010), axis='Y', bevel=0.0003, segs=12)
        yol_boru(egri([(x, KYS_ASKI_Y + 0.001, z0 + 0.010), (x, KYS_ASKI_Y - 0.0030, z0 + 0.0095), (x, KYS_ASKI_Y - 0.0042, z0 + 0.003),
                       (x, KC['y'], zb), (x, KC['y'] - 0.0030, z0 - 0.0015), (x, KC['y'] - 0.0036, z0 + 0.0025)], 5), KC['r'], pirinc, segs=8, ad="Kanca")
        ps = math.radians(donus)
        n0 = len(OBJS)                                                                        # buradan sonrasi (halka + takim) ayri katmana cizilir
        torus(R, HL['r'], celik, (x, KC['y'], zr), rot=(0.0, 0.0, -ps), axis='Y', seg=36, rseg=8, name="Anahtar_halkasi")

        def halkada(beta, x=x, ps=ps):
            """Halkanin dibinden beta derece (+: saga) uzaktaki nokta (telin ekseni)."""
            s_ = R * math.sin(math.radians(beta))
            return (x + s_ * math.cos(ps), KC['y'] - s_ * math.sin(ps), zr - R * math.cos(math.radians(beta)))

        def yer(p, aci, lx, lz):
            """p'den (delik) sarkan parcanin yerel (lx saga, lz yukari) noktasi -> dunya (aci: sarkma egimi, radyan; + ucu sola)."""
            c, s_ = math.cos(aci), math.sin(aci)
            return (p[0] + lx * c + lz * s_, p[1], p[2] - lx * s_ + lz * c)

        def anahtar(beta, aci, mat, bas, delik, agiz_en, agiz_boy, tohum, bas_mat=None, kalin=0.0020, cift=False, omuz=True):
            """Duz anahtar: delikli bas (ring_prism; delik halkanin telinde) + disli agiz + omuz + agiz boyunca freze olugu."""
            p = halkada(beta)
            bz = min(q[1] for q in bas)                                                       # basin alt kenari
            ring_prism(bas, ky_cember(N, delik), kalin, bas_mat or mat, loc=p, rot=(0, aci, 0), bevel=0.0005, seg=2, name="Anahtar_basi")
            prism(ky_dis_profili(agiz_en, bz + 0.0025, bz - agiz_boy, tohum, derin=agiz_en * (0.16 if cift else 0.30), cift=cift),
                  kalin * 0.8, mat, loc=p, rot=(0, aci, 0), bevel=0.0003, seg=2, name="Anahtar_agzi")
            if omuz:
                box((agiz_en + 0.0034, kalin * 0.9, 0.0030), mat, yer(p, aci, 0.0, bz - 0.0006), rot=(0, aci, 0), bevel=0.0004, seg=2)
            box((agiz_en * 0.16, kalin * 0.8 + 0.0003, agiz_boy * 0.72), mat, yer(p, aci, -agiz_en * 0.12, bz - agiz_boy * 0.46), rot=(0, aci, 0), bevel=0.0)
            return p

        def baglanti(beta, donuk):
            """Etiketi halkaya baglayan kucuk halka; -> etiketin deliginin yeri."""
            p = halkada(beta)
            rs = 0.0042
            torus(rs, 0.0006, celik, (p[0], p[1], p[2] - rs + 0.0012), rot=(0.0, 0.0, math.radians(donuk)), axis='Y', seg=20, rseg=6, name="Etiket_halkasi")
            return (p[0], p[1], p[2] - 2.0 * rs + 0.0024)

        def etiket_kagidi(p, aci, en, boy, mz, kagit_mat, satir=2):
            """Etiketin penceresindeki kagit (onde) ve ustunde iki uc kalem cizgisi (yazi niyetine; okunmaz kucuklukte)."""
            box((en, 0.0004, boy), kagit_mat, yer((p[0], p[1] - 0.0015, p[2]), aci, 0.0, mz), rot=(0, aci, 0), bevel=0.0)
            for r_ in range(satir):
                box((en * (0.70 - 0.22 * r_), 0.0003, 0.0008), murekkep, yer((p[0], p[1] - 0.0018, p[2]), aci, -en * 0.11 * r_, mz + boy * (0.20 - 0.34 * r_)),
                    rot=(0, aci + 0.05 * (r_ - 0.5), 0), bevel=0.0)

        pl = plastik(renk, 0.4, 0.2)
        if k == 0:
            # kirmizi dikdortgen etiket (arkada, solda) + pirinc kapi anahtari (onde, saga dogru sarkar)
            p = baglanti(-24.0, 62.0)
            ring_prism(ky_cember(N, 0.0042), ky_cember(N, 0.0017), 0.0024, pl, loc=p, rot=(0, 0.17, 0), bevel=0.0005, seg=2, name="Etiket_kulak")
            prism(yuvarlak_dikdortgen(0.0200, 0.0310, 0.0030), 0.0024, pl, loc=yer(p, 0.17, 0.0, -0.0180), rot=(0, 0.17, 0), bevel=0.0006, seg=2, name="Etiket")
            etiket_kagidi(p, 0.17, 0.0140, 0.0170, -0.0195, kagit_m)
            anahtar(20.0, -0.10, pirinc, ky_bas_kenari(N, 0.0, -0.0052, 0.0108, 0.0100, 2.6), 0.0026, 0.0078, 0.0340, 11)
        elif k == 1:
            # mavi yuvarlak etiket (arkada, sagda) + otomobil anahtari (ortada) + kucuk asma kilit anahtari (onde, capraz)
            p = baglanti(26.0, -58.0)
            ring_prism(ky_cember(N, 0.0115, 0.0, -0.0088), ky_cember(N, 0.0017), 0.0024, pl, loc=p, rot=(0, -0.30, 0), bevel=0.0006, seg=2, name="Etiket")
            cyl(0.0076, 0.0004, kagit_m, yer((p[0], p[1] - 0.0015, p[2]), -0.30, 0.0, -0.0098), axis='Y', bevel=0.0, segs=20)
            box((0.0085, 0.0003, 0.0008), murekkep, yer((p[0], p[1] - 0.0018, p[2]), -0.30, 0.0, -0.0090), rot=(0, -0.27, 0), bevel=0.0)
            box((0.0060, 0.0003, 0.0008), murekkep, yer((p[0], p[1] - 0.0018, p[2]), -0.30, -0.0008, -0.0118), rot=(0, -0.34, 0), bevel=0.0)
            anahtar(-2.0, 0.07, celik, ky_bas_kenari(N, 0.0, -0.0050, 0.0118, 0.0088, 3.4), 0.0024, 0.0066, 0.0400, 23,
                    bas_mat=plastik('#1B1C1F', 0.5, 0.1), kalin=0.0030, cift=True, omuz=False)
            anahtar(-27.0, 0.16, pirinc, ky_bas_kenari(N, 0.0, -0.0030, 0.0064, 0.0062, 2.0, 0.05, 6), 0.0019, 0.0048, 0.0165, 37, kalin=0.0016)
        else:
            # uzun sari etiket (arkada, solda; kagidi sararmis, alt kosesi kirik) + eski tip uzun kapi anahtari (onde, saga sarkar)
            p = baglanti(-24.0, 64.0)
            ring_prism(ky_cember(N, 0.0040), ky_cember(N, 0.0017), 0.0024, pl, loc=p, rot=(0, 0.13, 0), bevel=0.0005, seg=2, name="Etiket_kulak")
            w, h = 0.0160, 0.0380
            pts = [(-w / 2, h / 2 - 0.003), (-w / 2 + 0.003, h / 2), (w / 2 - 0.003, h / 2), (w / 2, h / 2 - 0.003), (w / 2, -h / 2 + 0.0065),
                   (w / 2 - 0.0050, -h / 2), (-w / 2 + 0.002, -h / 2), (-w / 2, -h / 2 + 0.002)]
            prism(pts, 0.0024, pl, loc=yer(p, 0.13, 0.0, -0.0215), rot=(0, 0.13, 0), bevel=0.0006, seg=2, name="Etiket")
            etiket_kagidi(p, 0.13, 0.0108, 0.0225, -0.0215, kagit('#E6D9B8'), satir=3)
            # eski anahtar: oval halka bas (halka icinden gecer: basin ust ici telde), bilezik, mil, dil
            p = halkada(22.0)
            aci = -0.11
            ring_prism(ky_bas_kenari(N, 0.0, -0.0060, 0.0098, 0.0082, 2.0), ky_bas_kenari(N, 0.0, -0.0048, 0.0058, 0.0046, 2.0), 0.0026, demir,
                       loc=p, rot=(0, aci, 0), bevel=0.0007, seg=2, name="Eski_anahtar_basi")
            cyl(0.0027, 0.0030, demir, yer(p, aci, 0.0, -0.0150), rot=(0, aci, 0), bevel=0.0005, segs=14)
            cyl(0.0017, 0.0400, demir, yer(p, aci, 0.0, -0.0340), rot=(0, aci, 0), bevel=0.0004, segs=12)
            cyl(0.0022, 0.0016, demir, yer(p, aci, 0.0, -0.0425), rot=(0, aci, 0), bevel=0.0003, segs=12)
            dil = [(0.0, 0.0), (0.0090, 0.0), (0.0090, -0.0030), (0.0064, -0.0030), (0.0064, -0.0052), (0.0090, -0.0052), (0.0090, -0.0100),
                   (0.0046, -0.0100), (0.0046, -0.0078), (0.0024, -0.0078), (0.0024, -0.0100), (0.0, -0.0100)]
            prism([(q[0], q[1] - 0.0430) for q in dil], 0.0020, demir, loc=p, rot=(0, aci, 0), bevel=0.0003, seg=2, name="Eski_anahtar_dili")
        KY_ANAHTAR.append(list(OBJS[n0:]))


# ------------------------------------------------------------------ basili / islemeli yazi (ozel adlar: render'a gomulur)
KY_FONT = [None, False]   # [yazi tipi, arandi mi]


def ky_yazi_fontu():
    """Depodaki Inter SemiBold (Resources/Fonts); yoksa Blender'in kendi yazi tipi (None)."""
    if KY_FONT[1]:
        return KY_FONT[0]
    KY_FONT[1] = True
    yol = os.path.join(_kok, "Resources", "Fonts", "Inter-SemiBold.ttf") if _kok else ""
    if yol and os.path.isfile(yol):
        try:
            KY_FONT[0] = bpy.data.fonts.load(yol, check_existing=True)
        except Exception as e:
            log("yazi tipi acilamadi (Blender'in yazi tipi kullanilir):", yol, e)
    return KY_FONT[0]


def ky_yazi_ag(metin, boy, en_cok, fn, mat, ad="Yazi", kabartma=0.0, aralik=1.0):
    """Ortalanmis yazi, AG olarak (egri nesnesi sahnede kalmaz): metin duz bir yazi egrisinden uretilir, harf yuksekligi 'boy'a
    (genislik en_cok'u asarsa ona) olceklenir ve her kose noktasi fn(sx, sz) ile (sx saga, sz yukari; metre, yazinin ortasindan)
    yerine tasinir: duz yuzeyde duzlem, kumasta yuzeyi izleyen bir fonksiyon. kabartma > 0: iki yana kalinlik (isleme).
    Yalniz OZEL ADLAR icin (marka, sehir): dile bagli yazi render'a gomulmez, arayuzde cizilir. Olmazsa (yazi tipi, surum) None
    doner ve sahne yazisiz kurulur (log'a yazar)."""
    cv = ob = None
    try:
        cv = bpy.data.curves.new("Ky_yazi", 'FONT')
        cv.body = metin
        cv.align_x, cv.align_y = 'CENTER', 'CENTER'
        cv.size, cv.extrude = 1.0, 0.0
        try:
            cv.resolution_u = 3
            cv.space_character = aralik
        except Exception:
            pass
        f = ky_yazi_fontu()
        if f is not None:
            cv.font = f
        ob = bpy.data.objects.new("Ky_yazi_gecici", cv)
        bpy.context.scene.collection.objects.link(ob)
        bpy.context.view_layer.update()
        ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        me = ev.to_mesh()
        try:
            vs = [(float(v.co[0]), float(v.co[1])) for v in me.vertices]
            yuzler = [[int(i) for i in pl.vertices] for pl in me.polygons]
        finally:
            ev.to_mesh_clear()
        if not vs or not yuzler:
            log("UYARI yazi bos uretildi:", metin)
            return None
        xs, ys = [q[0] for q in vs], [q[1] for q in vs]
        w, h = max(xs) - min(xs), max(ys) - min(ys)
        s_ = min(boy / max(h, 1e-6), en_cok / max(w, 1e-6))
        mx, my = (max(xs) + min(xs)) / 2.0, (max(ys) + min(ys)) / 2.0
        bm = bmesh.new()
        kose = [bm.verts.new(fn((x - mx) * s_, (y - my) * s_)) for (x, y) in vs]
        for yz in yuzler:
            try:
                bm.faces.new([kose[i] for i in yz])
            except Exception:
                pass                                                                           # ayni yuz iki kez (on / arka dolgu)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        cikti = _finish_hud(bm, ad, mat, (0, 0, 0), (0, 0, 0), 0.0, 2, 0, False)
        _keskin(cikti, 30.0)
        if kabartma > 0:
            try:
                sm = cikti.modifiers.new("Kalinlik", 'SOLIDIFY')
                sm.thickness = kabartma
                sm.offset = 0.0
            except Exception as e:
                log("solidify yok:", e)
        return cikti
    except Exception:
        log("UYARI yazi uretilemedi (yazisiz devam):", metin, "\n" + traceback.format_exc())
        return None
    finally:
        try:
            if ob is not None:
                bpy.data.objects.remove(ob, do_unlink=True)
            if cv is not None:
                bpy.data.curves.remove(cv)
        except Exception:
            pass


def ky_takvim_ciz():
    """Civide asili duvar takvimi (Order Please'in kendi promosyon takvimi): spiralli sayfa; ustteki resmin yeri BOS kagit (aya
    gore degisen on iki resim ayri dosyalarda: kyt_resim), altinda ince turuncu cizgi ve yine BOS kagit. Ay / yil basligi, gun
    adlari, gun izgarasi, bugunun halkasi ve gecen gunlerin cizikleri render'da YOK: arayuz gercek
    tarihe gore cizer (UiKayitlarYazi.cs; yerleri kys_takvim_bolgeleri -> yerlesim.json > canli > takvimSayfa / takvimBaslik /
    takvimIzgara). Arkasina sikistirilmis bir kagit kenarindan tasar. Panonun saginda, calisma lambasinin isiginda."""
    x0, x1, z0, z1 = KYS_TAKVIM['x0'], KYS_TAKVIM['x1'], KYS_TAKVIM['z0'], KYS_TAKVIM['z1']
    xm = (x0 + x1) / 2
    w = x1 - x0
    Y = KYS_TAKVIM_Y
    cyl(0.003, 0.04, metal('#8E9196', 0.35), (xm, -0.02, z1 + 0.018), axis='Y', bevel=0.0, segs=8)
    yaprak(0.11, 0.15, yazili_kagit('#F2EDE0', '#3A3C46', 150.0, 'Z'), (x0 + 0.03, -0.012, z0 + 0.06), rz=0.10, kivrik=0.003, tohum=5, yatay=False)
    kutu(x0, x1, Y, Y + 0.002, z0, z1, kagit('#FBF8EF'), bevel=0.0)
    kutu(x0 + 0.0015, x1 + 0.0010, Y + 0.002, Y + 0.0032, z0 - 0.0012, z1 - 0.004, kagit('#EFEADC'), bevel=0.0)   # alttaki yapraklar (sonraki aylar)
    # spiral: tel halkalar ve sayfadaki delikler
    tel = metal('#3F4449', 0.4)
    n_sp = 13
    for k in range(n_sp):
        sx = x0 + 0.012 + k * (w - 0.024) / (n_sp - 1.0)
        torus(0.0042, 0.0006, tel, (sx, Y - 0.0006, z1 - 0.0012), axis='X', seg=14, rseg=5)
        cyl(0.0016, 0.0003, duz('#2A2622', 0.9), (sx, Y - 0.0001, z1 - 0.0052), axis='Y', bevel=0.0, segs=8)
    # ustteki resim RENDER'DA YOK (bos kagit): aya gore degisir, arayuz takvim_<ay>.png'yi koyar (kyt_resim; sahnenin bu
    # bolgedeki isigiyla carpilarak yazilir: ky_takvim_resimleri_yaz). Altinda ince turuncu cizgi basili.
    gx0, gx1, gz0 = x0 + 0.008, x1 - 0.008, z1 - KYS_TAKVIM_GORSEL
    kutu(gx0, gx1, Y - 0.0003, Y, gz0 - 0.0030, gz0 - 0.0018, duz('#E8731C', 0.55), bevel=0.0)                                                  # ince cizgi


def ky_etiket_cebi(xm, zm, en, boy, y, kagit_renk, dik=True):
    """Klasor sirtindaki seffaf etiket cebi: hafif parlak plastik cerceve, icinde kagit (BOS: yazi arayuzde), bir ucunda parmak
    centigi. Gecerli kokun yerel koordinatinda; sirt yuzeyi y'de, cep kameraya (-y) bakar. dik: uzun kenari z boyunca."""
    cep = plastik('#DDE3E8', 0.22, 0.6)
    box((en + 0.006, 0.0006, boy + 0.006), cep, (xm, y - 0.0003, zm), bevel=0.0002, seg=1)
    box((en, 0.0004, boy), kagit(kagit_renk, 0.8), (xm, y - 0.0008, zm), bevel=0.0)
    if dik:
        cyl(0.0050, 0.0005, plastik('#C9CED3', 0.3, 0.4), (xm, y - 0.0009, zm + boy / 2.0), axis='Y', bevel=0.0, segs=14)
    else:
        cyl(0.0050, 0.0005, plastik('#C9CED3', 0.3, 0.4), (xm + en / 2.0, y - 0.0009, zm), axis='Y', bevel=0.0, segs=14)


def ky_klasor_dik(i, k):
    """Dik duran klasor (sirti kameraya), alt kosesinin cevresinde hafif yatik (komsusuna yaslanir). Gercek bir kollu klasor
    gibi parcali: sirt + iki kapak + taban (plastik kapli karton), arasinda ustten gorunen kagit destesi (farkli boyda iki
    blok, arasindan renkli ayrac cikar); sirtta seffaf etiket cebi ya da kagit bant (YAZISIZ: yazi arayuzde, kys_klasor_etiketleri),
    metal cerceveli parmak deligi, altta iki metal kenar koruma, asinmis koseler (karton cikmis), renkli nokta etiket.
    Kalinliklar farkli (KYS_KLASORLER)."""
    px, y0, h, en, yat, renk, et_renk, et_aci, et_tur = k
    D, t = KYS_KLASOR_D, 0.003
    kok_ac("Ky_klasor", (px, y0, KYS_DOLAP_UST), (0.0, math.radians(yat), 0.0))
    try:
        xa, xb_ = (0.0, en) if yat < 0 else (-en, 0.0)
        xm = (xa + xb_) / 2.0
        pl = plastik(renk, 0.5, 0.1)
        kutu(xa, xb_, 0.0, t, 0.0, h, pl, bevel=0.0012)                                       # sirt
        kutu(xa, xa + t, 0.0, D, 0.0, h, pl, bevel=0.0010)                                    # kapaklar
        kutu(xb_ - t, xb_, 0.0, D, 0.0, h, pl, bevel=0.0010)
        kutu(xa, xb_, 0.0, D, 0.0, t, pl, bevel=0.0)                                          # taban
        # kagit destesi (ustten gorunur): iki blok, biri biraz kisa; arasinda renkli ayrac
        ic = xb_ - xa - 2 * t
        bol = xa + t + ic * (0.55 - 0.1 * (i % 2))
        kutu(xa + t + 0.001, bol, 0.020, D - 0.010, t, h - 0.014 - 0.004 * i, kagit('#F1ECDF'), bevel=0.0)
        kutu(bol + 0.0008, xb_ - t - 0.002 - ic * 0.12, 0.024, D - 0.016, t, h - 0.021, kagit('#E9E3D2'), bevel=0.0)
        kutu(bol - 0.0002, bol + 0.0008, 0.040, 0.075, h - 0.03, h - 0.006, duz(('#D9A22E', '#3F7D4E', '#2F5E8C')[i % 3], 0.6), bevel=0.0)
        # asinma: dipte ve ust kosede karton cikmis; altta metal kenar korumalar (kapaklarin alt koseleri)
        acik_karton = karton('#A8946C')
        kutu(xa + 0.005, xb_ - 0.005, -0.0004, 0.0, 0.0008, 0.005 + 0.003 * (i % 2), acik_karton, bevel=0.0)
        kutu(xa + 0.0015, xa + 0.006, -0.0004, 0.0, h - 0.02 - 0.01 * i, h - 0.002, acik_karton, bevel=0.0)
        kutu(xb_ - 0.0045, xb_ - 0.001, -0.0004, 0.0, h - 0.008, h - 0.001, acik_karton, bevel=0.0)
        krom = metal('#C6CACF', 0.3)
        for (ka, kb) in ((xa - 0.0004, xa + 0.0042), (xb_ - 0.0042, xb_ + 0.0004)):
            kutu(ka, kb, -0.0006, 0.014, -0.0002, 0.013, krom, bevel=0.0004, seg=1)
        # parmak deligi: metal cerceve, ici koyu
        torus(0.0095, 0.002, krom, (xm, -0.0008, h * 0.14), axis='Y', seg=20, rseg=6)
        cyl(0.0085, 0.001, duz('#0E0F10', 0.9), (xm, -0.0006, h * 0.14), axis='Y', bevel=0.0, segs=16)
        e = kys_klasor_etiketi_yerel(k)
        if et_tur == 'cep':
            ky_etiket_cebi(e['x'], e['z'], e['en'], e['boy'], 0.0, et_renk, dik=True)
            cyl(0.0065, 0.0005, duz(('#B3261E', '#3F7D4E', '#D9A22E')[i % 3], 0.5), (xm - 0.004 + 0.004 * i, -0.0005, e['z'] - e['boy'] / 2.0 - 0.016), axis='Y', bevel=0.0, segs=14)
        elif et_tur == 'bant':
            ea = math.radians(et_aci)
            bant = _mat(('bant', et_renk), "Ks_bant", et_renk, 0.28, None, kaplama=0.4)
            box((e['en'], 0.0004, e['boy']), bant, (e['x'], -0.0004, e['z']), rot=(0, ea, 0), bevel=0.0)
            box((en * 0.60, 0.0004, 0.018), bant, (xm - 0.004, -0.0004, e['z'] - 0.085), rot=(0, -ea * 0.6, 0), bevel=0.0)      # eski bant parcasi (bos)
    finally:
        kok_kapat()


def ky_klasor_yatik(i, k):
    """Yatik klasor (yigin; sirti kameraya, hafif donuk): sirtinda yatay seffaf etiket cebi (YAZISIZ: yazi arayuzde), metal
    cerceveli parmak deligi, uclarda metal kenar korumalar, asinmis kose."""
    cx, cy, z0, L, en, rz, renk = k
    D = KYS_KLASOR_D
    kok_ac("Ky_klasor_yatik", (cx, cy, z0), (0.0, 0.0, math.radians(rz)))
    try:
        kutu(-L / 2.0, L / 2.0, -D / 2.0, D / 2.0, 0.0, en, plastik(renk, 0.5, 0.1), bevel=0.003)
        ys = -D / 2.0
        e = kys_yatik_etiketi_yerel(k)
        ky_etiket_cebi(e['x'], e['z'], e['en'], e['boy'], ys, '#EFE8D6', dik=False)
        krom = metal('#C6CACF', 0.3)
        torus(0.0095, 0.002, krom, (L * 0.34, ys - 0.0008, en * 0.5), axis='Y', seg=20, rseg=6)
        cyl(0.0085, 0.001, duz('#0E0F10', 0.9), (L * 0.34, ys - 0.0006, en * 0.5), axis='Y', bevel=0.0, segs=16)
        for zk in (0.0, en - 0.004):                                                          # kapaklarin uc koseleri: metal koruma
            kutu(L / 2.0 - 0.013, L / 2.0 + 0.0004, ys - 0.0006, ys + 0.014, zk - 0.0002, zk + 0.0042, krom, bevel=0.0004, seg=1)
        kutu(-L / 2.0 + 0.002, -L / 2.0 + 0.03, ys - 0.0004, ys, 0.0015, 0.006, karton('#A8946C'), bevel=0.0)        # asinmis kose
        kutu(-L / 2.0 + 0.001, -L / 2.0 + 0.012, ys - 0.0004, ys, en - 0.006, en - 0.0015, karton('#A8946C'), bevel=0.0)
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


def ky_ezik_kutu(w, d, h, mat, ezikler=(), n=6, ad="Koli_govde", bevel=0.0025):
    """Karton kutu govdesi (taban merkezi yerel orijinde), bir ya da birkac kosesi EZIK: alti yuz (n x n) izgaradir, ezik
    koselerin cevresindeki noktalar kutunun icine dogru cekilir. ezikler: [(sx, sy, sz, yaricap, derinlik)]; sx, sy, sz kosenin
    isaretleri (-1 / +1; sz = +1 ust). Yuzeyde cok hafif dalga (karton tam duz degildir)."""
    bm = bmesh.new()
    kose = {}

    def nokta(i, j, k):
        an = (i, j, k)
        if an not in kose:
            p = Vector(((i / float(n) - 0.5) * w, (j / float(n) - 0.5) * d, k / float(n) * h))
            for (sx, sy, sz, R, derin) in ezikler:
                c = Vector((sx * w / 2.0, sy * d / 2.0, h if sz > 0 else 0.0))
                t = max(0.0, 1.0 - (p - c).length / R)
                if t > 0:
                    ic = Vector((0.0, 0.0, h / 2.0)) - c
                    p = p + ic.normalized() * (derin * t * t * (0.75 + 0.5 * gurultu3(i * 1.7, j * 2.3, k * 1.3, 4)))
            kose[an] = bm.verts.new(tuple(p))
        return kose[an]
    for a_ in range(n):
        for b_ in range(n):
            for (f0, f1) in ((lambda u, v: (u, v, 0), lambda u, v: (u, v, n)), (lambda u, v: (u, 0, v), lambda u, v: (u, n, v)),
                             (lambda u, v: (0, u, v), lambda u, v: (n, u, v))):
                for fn in (f0, f1):
                    bm.faces.new((nokta(*fn(a_, b_)), nokta(*fn(a_ + 1, b_)), nokta(*fn(a_ + 1, b_ + 1)), nokta(*fn(a_, b_ + 1))))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return finish(bm, ad, mat, (0, 0, 0), (0, 0, 0), bevel, 2, angle=50.0)


def ky_barkod(x0, x1, y, z0, z1, mat, tohum=3):
    """Barkod: farkli kalinlikta dik cizgiler (tek nesne); gecerli kokun yerel koordinatinda, -y'ye bakan yuzde."""
    rnd = random.Random(tohum)
    liste, x = [], x0
    while x < x1:
        g = 0.0006 + 0.0011 * rnd.random()
        if rnd.random() < 0.72:
            liste.append(((x + g / 2.0, y, (z0 + z1) / 2.0), (g, 0.0002, z1 - z0), (0.0, 0.0, 0.0)))
        x += g + 0.0005
    return kutular(liste, mat, ad="Barkod")


def ky_paket_ciz(loc, rot, w=0.17, d=0.10, h=0.21):
    """Kapali kargo paketi (acik kolinin icinde dik durur, ust yarisi gorunur): karton govde (ust on kosesi EZIK), ustte kat
    yerinin ustunden gecen ve yanlara inen koli bandi (H bicimi: kenar bantlari da), on yuzde kat cizgisi, kargo etiketi
    (barkod, uc satir baski, turuncu marka karesi), kirmizi "bu yuz yukari" etiketi (iki ok: dilden bagimsiz), surtunme izi.
    Gecerli kokun ALTINDA kendi kokunu acar."""
    kok_ac_alt("Ky_paket", loc, rot)
    try:
        kt = karton('#B98F5E')
        ky_ezik_kutu(w, d, h, kt, ezikler=((1, -1, 1, 0.060, 0.022), (-1, 1, 1, 0.035, 0.008)), ad="Paket_govde")
        bt = _mat(('bant', '#B58A4E'), "Ks_bant", '#B58A4E', 0.25, None, kaplama=0.5)
        yf = -d / 2.0
        # ust kat yeri ve ustunden gecen bant (yanlara 5-6 cm iner, uclari egri kesik)
        box((w - 0.004, 0.0012, 0.0006), duz('#5A4226', 0.9), (0, 0, h + 0.0002), bevel=0.0)
        box((w + 0.0016, 0.048, 0.0008), bt, (0, 0, h + 0.0006), bevel=0.0)
        for sx, boy_ in ((-1, 0.058), (1, 0.047)):
            box((0.0008, 0.048, boy_), bt, (sx * (w / 2.0 + 0.0006), 0.0015 * sx, h - boy_ / 2.0), rot=(0.02 * sx, 0, 0), bevel=0.0)
        # H bandinin kenar parcalari: ust yuzun kisa kenarlari boyunca, on / arka yuze 3 cm iner
        for sx in (-1, 1):
            box((0.040, d + 0.0016, 0.0008), bt, (sx * (w / 2.0 - 0.016), 0, h + 0.0010), bevel=0.0)
            box((0.040, 0.0008, 0.030 + 0.006 * sx), bt, (sx * (w / 2.0 - 0.016) - 0.002 * sx, yf - 0.0006, h - 0.015 - 0.003 * sx), rot=(0, 0.03 * sx, 0), bevel=0.0)
        box((w - 0.05, 0.0004, 0.0010), duz('#7A5C36', 0.9), (-0.004, yf - 0.0003, h - 0.0045), bevel=0.0)             # kapagin kat cizgisi
        box((0.0010, 0.0004, h - 0.02), duz('#8A6A40', 0.9), (-w / 2.0 + 0.012, yf - 0.0003, h / 2.0), bevel=0.0)      # yapistirma payi
        # kargo etiketi: on yuzun ust solunda (hafif egri yapistirilmis)
        ew, eh = 0.078, 0.052
        ex, ez = -w / 2.0 + ew / 2.0 + 0.020, h - eh / 2.0 - 0.040
        kok_ac_alt("Ky_paket_etiketi", (ex, yf - 0.0004, ez), (0.0, 0.035, 0.0))
        try:
            box((ew, 0.0004, eh), kagit('#F6F3EC', 0.7), (0, 0, 0), bevel=0.0)
            murekkep = duz('#1E1F24', 0.6)
            box((0.012, 0.0002, 0.012), duz('#E8731C', 0.6), (-ew / 2.0 + 0.010, -0.0003, eh / 2.0 - 0.010), bevel=0.0)
            for r_ in range(3):
                box((ew * (0.52 - 0.10 * r_), 0.0002, 0.0018), murekkep, (0.006 - ew * 0.05 * r_, -0.0003, eh / 2.0 - 0.006 - 0.0050 * r_), bevel=0.0)
            box((ew - 0.008, 0.0002, 0.0007), murekkep, (0, -0.0003, 0.0035), bevel=0.0)
            ky_barkod(-ew / 2.0 + 0.006, ew / 2.0 - 0.006, -0.0003, -eh / 2.0 + 0.006, -0.002, murekkep, 7)
        finally:
            kok_kapat_ust()
        # "bu yuz yukari" etiketi: kirmizi kare, iki beyaz ok
        kx, kz, kb = w / 2.0 - 0.036, h - 0.078, 0.036
        box((kb, 0.0004, kb), duz('#C0392B', 0.6), (kx, yf - 0.0004, kz), rot=(0, -0.05, 0), bevel=0.0)
        for sx in (-1, 1):
            ok = [(-0.0022, -0.011), (0.0022, -0.011), (0.0022, 0.001), (0.0062, 0.001), (0.0, 0.011), (-0.0062, 0.001), (-0.0022, 0.001)]
            prism(ok, 0.0003, duz('#FFFFFF', 0.6), loc=(kx + sx * 0.0085, yf - 0.0007, kz + 0.001), rot=(0, -0.05, 0), bevel=0.0, name="Ok")
        box((kb * 0.72, 0.0003, 0.0016), duz('#FFFFFF', 0.6), (kx, yf - 0.0007, kz - 0.0145), rot=(0, -0.05, 0), bevel=0.0)
        # surtunme izi ve kose asinmasi (acik karton)
        box((0.050, 0.0003, 0.004), karton('#D2B588'), (0.01, yf - 0.0003, h - 0.118), rot=(0, 0.22, 0), bevel=0.0)
    finally:
        kok_kapat_ust()


def ky_acik_koli_ciz():
    """Agzi acik koli (sagdaki yiginin en ustu): dort duvar (ust kenarlarinda oluklu mukavva kesiti), taban, dort kapak (ondeki
    disari sarkmis, yandakiler yari acik, arkadaki duvara dogru yatik: guvenli alana girmesin); kapaklarda kat yeri cizgisi,
    kesilmis koli bandinin iki yarisi (on ve arka kapakta, uclari egri), yan kapakta bant artigi. Icinden tasan evrak: dik duran
    kagit destesi, dosya gomlegi, karton rulo ve onde KAPALI bir kargo paketi (ky_paket_ciz: bant, kat yeri, ezik kose, etiket,
    barkod)."""
    A = KYS_ACIK_KOLI
    w, d, h, kp, ts = A['w'], A['d'], A['h'], A['kapak'], A['tasma']
    kt, ic = karton('#C09A68'), karton('#A88458')
    oluk = karton('#D9C096')
    kat = duz('#6E5230', 0.9)
    bt = _mat(('bant', '#C9B58C'), "Ks_bant", '#C9B58C', 0.28, None, kaplama=0.4)
    t = 0.004
    kok_ac("Ky_acik_koli", (A['x'], A['y'], A['z']), (0.0, 0.0, A['rz']))
    try:
        box((w, t, h), kt, (0, -d / 2.0 + t / 2.0, h / 2.0), bevel=0.0012, seg=2)
        box((w, t, h), kt, (0, d / 2.0 - t / 2.0, h / 2.0), bevel=0.0012, seg=2)
        box((t, d - 2 * t, h), kt, (-w / 2.0 + t / 2.0, 0, h / 2.0), bevel=0.0012, seg=2)
        box((t, d - 2 * t, h), kt, (w / 2.0 - t / 2.0, 0, h / 2.0), bevel=0.0012, seg=2)
        box((w - 2 * t, d - 2 * t, t), ic, (0, 0, t / 2.0), bevel=0.0)
        # kapaklar: her biri mentesesinde (koli agzinin kenari) kendi kokunde; gorunen yuzu yerel +z
        # on kapak (disari sarkmis): yerel -y boyunca kp; arka kapak (duvara yatik): yerel +y boyunca kp
        for (hy, aci, yon, sx) in ((-d / 2.0, math.radians(76.0), -1.0, 1.0), (d / 2.0, math.radians(40.0), 1.0, -1.0)):
            kok_ac_alt("Ky_kapak", (0.0, hy, h), (aci, 0.0, 0.0))
            try:
                box((w - 0.008, kp, 0.003), kt, (0.0, yon * kp / 2.0, 0.0), bevel=0.0008)
                box((w - 0.010, 0.0012, 0.0005), kat, (0.0, yon * 0.004, 0.0017), bevel=0.0)                              # kat yeri
                box((w - 0.008, 0.0016, 0.0032), oluk, (0.0, yon * (kp - 0.0006), 0.0), bevel=0.0)                        # kesik kenar: oluklu mukavva
                # kesilmis koli bandinin yarisi: kapagin serbest kenarinda, ortada; kesik ucu egri
                boy_ = 0.050 + 0.014 * sx
                box((0.050, boy_, 0.0006), bt, (0.012 * sx, yon * (kp - boy_ / 2.0), 0.0019), rot=(0, 0, 0.03 * sx), bevel=0.0)
                box((0.050, 0.010, 0.0006), bt, (0.012 * sx - 0.004, yon * (kp - boy_ - 0.003), 0.0019), rot=(0, 0, 0.35 * sx), bevel=0.0)
            finally:
                kok_kapat_ust()
        # yan kapaklar (yari acik): sagdaki yerel +x, soldaki yerel -x boyunca kp
        for (hx_, aci, yon) in ((w / 2.0, -55.0, 1.0), (-w / 2.0, 35.0, -1.0)):
            kok_ac_alt("Ky_kapak", (hx_, 0.0, h), (0.0, math.radians(aci), 0.0))
            try:
                box((kp, d - 0.008, 0.003), kt, (yon * kp / 2.0, 0.0, 0.0), bevel=0.0008)
                box((0.0012, d - 0.010, 0.0005), kat, (yon * 0.004, 0.0, 0.0017), bevel=0.0)
                box((0.0016, d - 0.008, 0.0032), oluk, (yon * (kp - 0.0006), 0.0, 0.0), bevel=0.0)
                box((0.030, 0.050, 0.0006), bt, (yon * (kp - 0.020), -0.02 * yon, 0.0019), rot=(0, 0, 0.2), bevel=0.0)   # bant artigi
            finally:
                kok_kapat_ust()
        # duvarlarin ust kenari: oluklu mukavva kesiti (acik renk ince serit)
        for (bx, by, bw, bd) in ((0.0, -d / 2.0 + t / 2.0, w, t * 0.6), (0.0, d / 2.0 - t / 2.0, w, t * 0.6),
                                 (-w / 2.0 + t / 2.0, 0.0, t * 0.6, d - 2 * t), (w / 2.0 - t / 2.0, 0.0, t * 0.6, d - 2 * t)):
            box((bw, bd, 0.0006), oluk, (bx, by, h + 0.0002), bevel=0.0)
        # on yuzde (kapagin altinda kalir) eski bant ve kargo etiketi
        box((0.05, 0.0012, 0.09), bt, (0.02, -d / 2.0 - 0.0008, h * 0.45), rot=(0, 0.05, 0), bevel=0.0)
        box((0.10, 0.0008, 0.07), yazili_kagit('#F6F3EC', '#2A2C33', 150.0, 'Z'), (-w / 2.0 + 0.085, -d / 2.0 - 0.0008, h * 0.36), rot=(0, 0.03, 0), bevel=0.0)
        # icindekiler (koli agzindan en cok 'tasma' kadar yukari)
        for j, (lx, ly, rz_, ek, mat) in enumerate(((0.02, -0.030, 0.05, 1.0, yazili_kagit('#F4EFE3', '#3A3C46', 120.0, 'Z')),
                                                    (0.035, -0.018, -0.04, 0.8, kagit('#EFE9DA')),
                                                    (0.01, -0.004, 0.09, 0.9, yazili_kagit('#F7F4EC', '#4A4C55', 150.0, 'Z')),
                                                    (0.05, 0.010, -0.07, 0.55, kagit('#F5E27A')))):
            yaprak(0.21, 0.27, mat, (lx, ly, h + ts * ek - 0.135), rz=rz_, kivrik=0.004, tohum=20 + j, yatay=False)
        box((0.24, 0.005, 0.30), kagit('#D6BF86', 0.8), (0.03, 0.040, h + ts * 0.7 - 0.15), rot=(0.07, 0.05, 0), bevel=0.001, seg=2)   # dosya gomlegi
        cyl(0.021, 0.30, karton('#B9976A'), (-0.125, 0.02, h + ts - 0.155), rot=(0.16, -0.20, 0), bevel=0.001, segs=20)             # karton rulo
        # onde kapali kargo paketi (ust yarisi koli agzindan tasar)
        ky_paket_ciz((-0.040, -0.092, h + ts * 0.95 - 0.21), (0.035, -0.05, 0.09))
    finally:
        kok_kapat()


def ky_koliler_ciz():
    """Sag onde ust uste uc koli (en usttekinin agzi ve on yuzu kadraja alttan girer): alttaki ikisi bantli, usttekinin agzi
    acik ve icinden evrak tasiyor (ky_acik_koli_ciz)."""
    koli(0.80, -0.36, 0.0, 0.52, 0.44, 0.42, '#B48A58', 0.05, True, '#C9B58C', True)
    koli(0.79, -0.35, 0.424, 0.44, 0.38, 0.36, '#A87E50', -0.10)
    ky_acik_koli_ciz()


def ky_kasket_ciz():
    """Duvardaki ahsap askiya gecirilmis pamuklu kasket (panonun saginda, takvimin altinda; onu kameraya, hafif sola donuk ve
    one egik): antrasit-lacivert alti panelli yumusak tepe (paneller hafif sisik, kumas burusuk, arkasi duvara yaslanip
    cokmus), panel dikisleri (kabarik dikis yeri + iki yaninda kesik iplik), tepede kumas kapli dugme, her panelde islemeli
    havalandirma deligi, etekte biye; egri siperlik (ustu kumas, alti gri, kenari biyeli, dort sira dikis). Onde islemeli
    dikdortgen yama: kenari sarma dikisli, ustte beyaz "ORDER PLEASE", ortada kirmizi-beyaz-yesil uc ince serit, altta kirmizi
    "BUDAPEST" (ozel adlar: render'da; ky_yazi_ag yuzeyi izler). Yandan ipiyle sarkan karton fiyat etiketi (barkodlu).
    Olculer KYS_SAPKA'dan; kapladigi yer kys_esya_kutulari > kasket."""
    C = KYS_SAPKA
    a_, bf, bb, h = C['r'], C['r'] * 1.11, C['r'] * 0.41, C['r'] * 1.18
    km = kumas('#262E3F', 0.9, 520.0, 0.45)
    km_koyu = kumas('#1E2533', 0.9, 520.0, 0.3)
    iplik = duz('#4C566C', 0.8)
    # aski: duvardan cikan ahsap civi (kasketin icinde kalir) ve ucundaki topuz
    cyl(0.0070, 0.050, ahsap('#5A3A1E', '#9A6A3A', 0.5, 'Y', 14.0, 0.2, 0.5), (C['x'], -0.025, C['z']), axis='Y', bevel=0.001, segs=14)
    sph(0.0090, ahsap('#5A3A1E', '#9A6A3A', 0.5, 'Y', 14.0, 0.2, 0.5), (C['x'], -0.050, C['z']))
    merkez = (0.0, 0.0, h * 0.3)

    def rr_(v):
        return max(0.0, math.cos(v * math.pi / 2.0)) ** 0.8

    def tepe(u, v):
        th_ = u * 2 * math.pi
        ph = v * math.pi / 2.0
        dx, dy = math.sin(th_), -math.cos(th_)
        by = bb + (bf - bb) * (1.0 + math.cos(th_)) / 2.0
        rr = rr_(v)
        orta = math.sin(ph * 2.0)
        # paneller dikisler arasinda hafif sisik, kumas burusuk, sag on panelde yumusak bir cokuntu
        d = orta * (0.0014 * abs(math.sin(3.0 * th_)) + 0.0018 * fbm(u * 7.0, v * 3.0, 2.0, 3, 5))
        d -= 0.0032 * math.exp(-((th_ - 1.0) / 0.26) ** 2) * math.exp(-((v - 0.56) / 0.17) ** 2)
        d -= 0.0022 * math.exp(-((th_ - 5.2) / 0.22) ** 2) * math.exp(-((v - 0.70) / 0.14) ** 2)
        return (a_ * rr * dx + d * dx, by * rr * dy + d * dy, h * math.sin(ph) ** 0.92 + d * 0.3)

    def ust(u, v, k):
        return tuple(Vector(tepe(u, v)) + yuzey_normal(tepe, u, v, merkez) * k)

    kok_ac("Ky_kasket", (C['x'], -bb - 0.006, C['z'] - h * 0.74), (math.radians(C['egim']), math.radians(C['yatis']), math.radians(C['donus'])))
    try:
        ag(tepe, 72, 18, km, kapali_u=True, ad="Kasket_tepe", sub=1, kalinlik=0.0018)
        sph(0.0078, km_koyu, (0.0, 0.0, h + 0.0012), scale=(1.0, 1.0, 0.55))
        yol_boru([ust(i / 60.0, 0.012, 0.0008) for i in range(60)], 0.0017, km_koyu, segs=6, kapali=True, ad="Kasket_biye")
        # yama: yuzeydeki yerel koordinat (sx saga, sz yukari; metre) -> nokta
        v0 = 0.40
        lv = (Vector(tepe(0.0, v0 + 0.01)) - Vector(tepe(0.0, v0 - 0.01))).length / 0.02

        def yama(sx, sz, k):
            v = v0 + sz / lv
            return ust(sx / (a_ * rr_(v)) / (2 * math.pi), v, k)
        yw, yh = 0.076, 0.050
        # panel dikisleri: on ortadaki dikis yamanin altinda kalir (iki parca)
        for k in range(6):
            araliklar = ((0.03, 0.20), (0.62, 0.96)) if k == 0 else ((0.03, 0.96),)
            for (va, vb) in araliklar:
                vs_ = [va + (vb - va) * j / 15.0 for j in range(16)]
                yol_boru([ust(k / 6.0, v, 0.0005) for v in vs_], 0.0008, km_koyu, segs=5, ad="Kasket_dikis_yeri")
                for yan in (-1, 1):
                    def du(v, yan=yan):
                        return yan * 0.0030 / (2 * math.pi * a_ * max(0.30, rr_(v)))
                    pts = [ust(k / 6.0 + du(v), v, 0.0002) for v in vs_ if v <= 0.90]
                    nrm = [tuple(yuzey_normal(tepe, k / 6.0 + du(v), v, merkez)) for v in vs_ if v <= 0.90]
                    if len(pts) >= 2:
                        yol_tekrar(pts, lambda i, nrm=nrm: nrm[i], 0.0030, (0.0020, 0.0005, 0.0003), iplik, "Kasket_dikis", kayma=0.0001, bosluk=0.0012)
            # havalandirma deligi: panelin ortasinda islemeli halka, ici koyu
            uu, vv = (k + 0.5) / 6.0, 0.62
            P = Vector(tepe(uu, vv))
            Nn = yuzey_normal(tepe, uu, vv, merkez)
            T1 = (Vector(tepe(uu + 0.004, vv)) - Vector(tepe(uu - 0.004, vv))).normalized()
            T2 = Nn.cross(T1).normalized()
            yol_boru([tuple(P + Nn * 0.0006 + (T1 * math.cos(2 * math.pi * j / 14.0) + T2 * math.sin(2 * math.pi * j / 14.0)) * 0.0034) for j in range(14)],
                     0.0008, iplik, segs=5, kapali=True, ad="Kasket_delik_islemesi")
            disk_ag(lambda a, t, P=P, Nn=Nn, T1=T1, T2=T2: tuple(P + Nn * 0.0004 + (T1 * math.cos(2 * math.pi * a) + T2 * math.sin(2 * math.pi * a)) * (0.0027 * t)),
                    12, 1, duz('#0B0D12', 0.9), ad="Kasket_delik")
        # siperlik: on etekten one uzar, yanlari asagi egik; ustu kumas, alti gri, kenari biyeli, dort sira dikis
        def siper(u, v, k):
            th_ = math.radians(-72.0 + 144.0 * u)
            by = bb + (bf - bb) * (1.0 + math.cos(th_)) / 2.0
            uz = max(0.0, math.sin(u * math.pi)) ** 0.5
            x = a_ * math.sin(th_) * (1.0 + 0.16 * v * uz)
            return (x, -by * math.cos(th_) - 0.076 * uz * v, -2.8 * x * x * (0.15 + 0.85 * max(0.0, v) ** 0.8) - 0.0042 * uz * v + k)
        ag(lambda u, v: siper(u, -0.06 + 1.06 * v, 0.0016), 30, 8, km_koyu, ad="Kasket_siper_ust", sub=1)
        ag(lambda u, v: siper(u, -0.06 + 1.06 * v, -0.0016), 30, 8, kumas('#8E9299', 0.9, 520.0, 0.2), ad="Kasket_siper_alt", sub=1)
        yol_boru([siper(j / 44.0, 1.0, 0.0) for j in range(45)], 0.0022, km_koyu, segs=6, ad="Kasket_siper_biye")
        for vv in (0.34, 0.54, 0.74, 0.90):
            yol_boru([siper(0.05 + 0.90 * j / 40.0, vv, 0.0019) for j in range(41)], 0.00035, iplik, segs=4, ad="Kasket_siper_dikis")
        # islemeli yama
        kenar = yuvarlak_dikdortgen(yw, yh, 0.004, 6)

        def yama_fn(a, t):
            q = kenar_noktasi(kenar, a)
            return yama(q[0] * t, q[1] * t, 0.0010)
        disk_ag(yama_fn, 72, 6, kumas('#182033', 0.8, 760.0), ad="Kasket_yama")
        beyaz, kirmizi, yesil = duz('#ECE7DA', 0.75), duz('#B8232F', 0.75), duz('#2E6B45', 0.75)
        yol_boru([yama(q[0], q[1], 0.0013) for q in (kenar_noktasi(kenar, j / 90.0) for j in range(90))], 0.0010, beyaz, segs=5, kapali=True, ad="Kasket_yama_kenari")
        for (t0, t1, m_) in ((0.0015, 0.0045, kirmizi), (-0.0015, 0.0015, beyaz), (-0.0045, -0.0015, yesil)):
            ag(lambda u, v, t0=t0, t1=t1: yama(-0.031 + 0.062 * u, t0 + (t1 - t0) * v, 0.0015), 14, 1, m_, ad="Kasket_yama_serit")
        ky_yazi_ag("ORDER PLEASE", 0.0082, 0.064, lambda sx, sz: yama(sx, 0.0128 + sz, 0.0017), beyaz, ad="Kasket_yazi", kabartma=0.0006, aralik=1.06)
        ky_yazi_ag("BUDAPEST", 0.0074, 0.052, lambda sx, sz: yama(sx, -0.0130 + sz, 0.0017), kirmizi, ad="Kasket_yazi", kabartma=0.0006, aralik=1.12)
        # fiyat etiketinin ipinin kaskete baglandigi yer (yan dikis, etege yakin) -> dunya
        Rk, tk = _dunya(ROOT)
        q = ust(0.205, 0.07, 0.0012)
        bag = tuple(tk[i] + Rk[i][0] * q[0] + Rk[i][1] * q[1] + Rk[i][2] * q[2] for i in range(3))
    finally:
        kok_kapat()
    # karton fiyat etiketi: ipiyle asagi sarkar (yer cekimi: dunya ekseninde), hafif donuk; ustunde barkod ve iki satir baski
    delik = (bag[0] + 0.002, bag[1] - 0.006, bag[2] - 0.030)
    yol_boru(egri([bag, (bag[0] + 0.002, bag[1] - 0.005, bag[2] - 0.012), delik], 6), 0.00045, plastik('#EDEAE2', 0.5), segs=5, ad="Etiket_ipi")
    kok_ac("Ky_kasket_etiketi", delik, (0.05, 0.10, 0.42))
    try:
        ew, eh = 0.030, 0.050
        pts = [(-ew / 2, -eh + 0.004), (-ew / 2, -0.004), (-ew / 2 + 0.006, 0.004), (ew / 2 - 0.006, 0.004), (ew / 2, -0.004), (ew / 2, -eh + 0.004)]
        prism(pts, 0.0007, karton('#D8C49A'), loc=(0, 0, 0), bevel=0.0, name="Fiyat_etiketi")
        cyl(0.0016, 0.0009, duz('#15120F', 0.9), (0, 0, 0), axis='Y', bevel=0.0, segs=10)
        murekkep = duz('#2A2622', 0.7)
        box((ew * 0.62, 0.0002, 0.0022), murekkep, (0, -0.0005, -0.0105), bevel=0.0)
        box((ew * 0.44, 0.0002, 0.0012), murekkep, (-ew * 0.09, -0.0005, -0.0150), bevel=0.0)
        kutular([((-ew * 0.32 + ew * 0.64 * j / 13.0, -0.0005, -0.0300), (0.0007 + 0.0006 * ((j * 7) % 3 == 0), 0.0002, 0.0110), (0.0, 0.0, 0.0)) for j in range(14)],
                murekkep, ad="Barkod")
        box((ew * 0.5, 0.0002, 0.0030), duz('#B8232F', 0.7), (0, -0.0005, -0.0420), bevel=0.0)
    finally:
        kok_kapat()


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


# ------------------------------------------------------------------ anahtar takimlari: ayri saydam katmanlar
# Arayuz anahtarlari kancalarinda sallar. Eskiden sahne resminden kesilen parca donduruluyordu: parca oynayinca altindaki
# resimde anahtarin eski hali gorunuyordu (arkasinda "oyuk"). Simdi anahtarlar sahne.png'de YOK (yalniz cita ve kancalar);
# her takim, duvara dusen golgesiyle birlikte ayri bir saydam PNG'dir (anahtar_<n>.png) ve arayuzde hep o cizilir: hangi
# aciya donerse donsun arkasinda bosluk kalmaz, golge de anahtarla birlikte salinir.
# Uc kucuk cizim (yalniz anahtarlarin dikdortgeni; saniyeler): 'yok' (anahtarsiz duvar), 'var' (anahtarli), 'golge' (anahtarlar
# kameraya gorunmez ama golge dusurur) + maske (anahtarlarin kaplamasi). Katman: alfa = 1 - (1 - m) * d, renk = anahtarin katkisi
# (var - (1 - m) * d * yok) / alfa; m: maske, d: golgenin duvari karartma orani (golge / yok). Yani anahtar pikseli opak
# anahtar rengi, golge pikseli yari saydam siyah.
def ky_anahtar_gizle(gizli):
    for grup in KY_ANAHTAR:
        for o in grup:
            o.hide_render = bool(gizli)


def ky_anahtar_kamera(gorunur):
    for grup in KY_ANAHTAR:
        for o in grup:
            try:
                o.visible_camera = bool(gorunur)
            except Exception as e:
                log("visible_camera yok:", e)
                return False
    return True


def ky_anahtar_birlesik(px_x, px_y):
    """Uc takimin dikdortgenlerini kapsayan piksel dikdortgeni (x0, y0, x1, y1; sol ustten)."""
    al = kys_anahtar_alanlari(px_x, px_y)
    return (min(a[0] for a in al), min(a[1] for a in al), max(a[2] for a in al), max(a[3] for a in al))


def ky_anahtar_kareleri_ciz(px_x, px_y, ornek):
    """Opak asamada (sahne.png'den sonra; anahtarlar gizliyken cagrilir): 'yok', 'var', 'golge' kareleri. -> {ad: dizi} ya da None.
    Cikista anahtarlar GORUNUR ve kameraya acik kalir (maske cizimi icin)."""
    if not KY_ANAHTAR:
        return None
    sinir = ky_anahtar_birlesik(px_x, px_y)
    kare = {}
    try:
        yol = os.path.join(OUT_DIR, "anahtar_yok.png")
        ciz(yol, px_x, px_y, ornek, sinir)
        kare['yok'] = _oku(yol)
        ky_anahtar_gizle(False)
        yol = os.path.join(OUT_DIR, "anahtar_var.png")
        ciz(yol, px_x, px_y, ornek, sinir)
        kare['var'] = _oku(yol)
        if ky_anahtar_kamera(False):
            yol = os.path.join(OUT_DIR, "anahtar_golge.png")
            ciz(yol, px_x, px_y, ornek, sinir)
            kare['golge'] = _oku(yol)
        else:
            kare['golge'] = kare['yok']                                                        # golgesiz katman (eski Blender)
        return kare
    except Exception:
        log("HATA anahtar kareleri (anahtar katmani yazilmaz)\n" + traceback.format_exc())
        return None
    finally:
        ky_anahtar_gizle(False)
        ky_anahtar_kamera(True)


def ky_anahtar_maskesi_ciz(px_x, px_y):
    """Maske asamasinda (saydam film, gurultu giderme kapali): anahtarlarin kaplamasi (onlerindeki kanca maskeyi keser). -> dizi"""
    sinir = ky_anahtar_birlesik(px_x, px_y)
    ana_eski, iki_eski = list(ANA), list(IKINCIL)
    try:
        ANA[:] = [o for grup in KY_ANAHTAR for o in grup]
        IKINCIL[:] = []
        yol = os.path.join(OUT_DIR, "anahtar_maske.png")
        maske_ciz(yol, px_x, px_y, sinir)
        return maske_oku(yol)[0]
    finally:
        ANA[:] = ana_eski
        IKINCIL[:] = iki_eski


def ky_anahtar_katmanlari_yaz(kare, maske, px_x, px_y):
    """'yok' / 'var' / 'golge' karelerinden ve maskeden her takimin saydam katmanini (anahtar_<n>.png) yazar. -> yazilan sayi"""
    import numpy as np
    B, W, S = kare['yok'][:, :, :3], kare['var'][:, :, :3], kare['golge'][:, :, :3]
    if not (B.shape == W.shape == S.shape) or maske.shape[:2] != B.shape[:2]:
        raise RuntimeError("anahtar kareleri ayni boyda degil: %s %s %s %s" % (B.shape, W.shape, S.shape, maske.shape))
    m = np.clip(maske, 0.0, 1.0)
    # golgenin duvari karartma orani; golgesiz yerde cizimler arasi gurultu farki (d ~ 0.98-1.0) tam 1 sayilir
    d = np.clip(S.max(axis=2) / np.maximum(B.max(axis=2), 1e-3), 0.0, 1.0)
    d = _bulanik(d.astype(np.float32), 1)
    koyu = np.clip((1.0 - d - 0.03) / 0.97, 0.0, 1.0) ** float(AYAR['anahtar_golge_us'])
    d = 1.0 - koyu
    alfa = 1.0 - (1.0 - m) * d
    on = np.clip(W - ((1.0 - m) * d)[:, :, None] * B, 0.0, 1.0) * np.clip(m * 40.0, 0.0, 1.0)[:, :, None]
    renk = np.clip(on / np.maximum(alfa, 1e-3)[:, :, None], 0.0, 1.0)
    ux0, uy0, ux1, uy1 = ky_anahtar_birlesik(px_x, px_y)
    hu = B.shape[0]
    n = 0
    for k, (x0, y0, x1, y1) in enumerate(kys_anahtar_alanlari(px_x, px_y)):
        kutu_ = (x0 - ux0, y0 - uy0, x1 - ux0, y1 - uy0)
        r_, a_ = _kirp(renk, kutu_, hu), _kirp(alfa, kutu_, hu).copy()
        h, w = a_.shape[0], a_.shape[1]
        # kenarlarda 2 piksel yumusak gecis: katman donerken kenarinda cizgi gorunmesin
        ys = np.minimum(np.arange(h), np.arange(h)[::-1]).astype(np.float32)[:, None]
        xs = np.minimum(np.arange(w), np.arange(w)[::-1]).astype(np.float32)[None, :]
        a_ *= np.clip((np.minimum(ys, xs) + 0.5) / 2.0, 0.0, 1.0)
        cik = np.empty((h, w, 4), dtype=np.float32)
        cik[:, :, :3] = r_
        cik[:, :, 3] = a_
        hedef = os.path.join(CIKTI, "anahtar_%d.png" % (k + 1))
        _yaz(cik, hedef)
        log("yazildi", hedef, "%dx%d kaplama %.0f%%" % (w, h, 100.0 * float((a_ > 0.5).mean())))
        n += 1
    return n


# ------------------------------------------------------------------ takvimin aylik resimleri
def ky_takvim_resimleri_yaz(sahne, px_x, px_y):
    """On iki aylik resmi (kyt_resim) sahnedeki BOS takvim kagidinin o bolgedeki isigi ile carpip takvim_01..12.png yazar
    (resim sahnenin isigini, spiralin golgesini ve tonunu tasir; beyaz = kagidin rengi). sahne None ise duz, ilik bir isik."""
    import numpy as np
    w, h = KYT_BOY
    isik = np.empty((h, w, 3), dtype=np.float32)
    isik[:, :] = (0.86, 0.82, 0.74)
    if sahne is not None:
        a = kys_alan(kys_takvim_bolgeleri()['gorsel'], KYS_TAKVIM_Y - 0.0003, kys_th(px_x, px_y))
        x0, y0, x1, y1 = int(round(a[0] * px_x)), int(round(a[1] * px_y)), int(round(a[2] * px_x)), int(round(a[3] * px_y))
        k = _bulanik(_kirp(sahne, (x0, y0, x1, y1), sahne.shape[0])[:, :, :3].astype(np.float32), 1)[::-1]   # ustten asagi
        kh, kw = k.shape[0], k.shape[1]
        if kh >= 2 and kw >= 2:
            # cift dogrusal buyutme (kirpilan bolge resmin yaklasik yarisi boyunda)
            fy = np.clip((np.arange(h) + 0.5) / h * kh - 0.5, 0.0, kh - 1.001)
            fx = np.clip((np.arange(w) + 0.5) / w * kw - 0.5, 0.0, kw - 1.001)
            iy, ix = fy.astype(int), fx.astype(int)
            ty, tx = (fy - iy)[:, None, None], (fx - ix)[None, :, None]
            ust = k[iy][:, ix] * (1.0 - tx) + k[iy][:, ix + 1] * tx
            alt = k[iy + 1][:, ix] * (1.0 - tx) + k[iy + 1][:, ix + 1] * tx
            isik = np.clip((ust * (1.0 - ty) + alt * ty) / 0.97, 0.0, 1.0).astype(np.float32)
    n = 0
    for ay in range(1, 13):
        cik = np.ones((h, w, 4), dtype=np.float32)
        cik[:, :, :3] = kyt_resim(ay) * isik
        _yaz(cik[::-1], os.path.join(CIKTI, "takvim_%02d.png" % ay))
        n += 1
    log("takvim resimleri yazildi:", n, "(%d x %d)" % (w, h))
    return n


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
        KY_ANAHTAR[:] = []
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
        ky_anahtar_gizle(True)        # anahtarlar sahne.png'de ve yamalarda YOK: ayri katmanlara cizilir (ky_anahtar_kareleri_ciz)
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

        # 1c) anahtar takimlarinin kareleri (anahtarsiz / anahtarli / yalniz golge; kucuk dikdortgen) ve takvimin aylik resimleri
        t2 = time.time()
        anahtar_kare = ky_anahtar_kareleri_ciz(px_x, px_y, ornek)
        log("anahtar kareleri %.0f sn" % (time.time() - t2), sorted(anahtar_kare) if anahtar_kare else "YOK")

        # 2) maske (saydam; isik yok, gurultu giderme kapali; ana ve ikincil tek cizimde) ve yuva basina sirket rengi katmanlari
        t2 = time.time()
        sahne = _oku(sahne_yol)
        try:
            ky_takvim_resimleri_yaz(sahne, px_x, px_y)
        except Exception:
            log("HATA takvim resimleri (depodaki eski resimler kalir)\n" + traceback.format_exc())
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
        if anahtar_kare:
            try:
                n_an = ky_anahtar_katmanlari_yaz(anahtar_kare, ky_anahtar_maskesi_ciz(px_x, px_y), px_x, px_y)
                log("anahtar katmanlari:", n_an)
            except Exception:
                log("HATA anahtar katmanlari (anahtarlar oyunda GORUNMEZ: yeniden uret)\n" + traceback.format_exc())
        else:
            log("UYARI: anahtar katmanlari yazilmadi; sahne.png'de anahtar yok: anahtarlar oyunda gorunmez")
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
