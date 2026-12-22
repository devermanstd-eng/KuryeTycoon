# -*- coding: utf-8 -*-
"""Order Please (Kurye Tycoon) - ana menudeki AYARLAR ekraninin sahnesi: garajin atolye kosesi.
Unity: Kurye Tycoon > Blender > Ayarlar sahnesini üret (Editor/BlenderCalistir.cs). Blender arka planda (-b) calisir; Text
Editor'den de olur. Oyunda gercek zamanli 3D yok: UiAyarlarSahne.cs bu PNG'leri ust uste dizer.

Sahne: ana menudeki, kurulumdaki ve odul duvarindaki AYNI garajin atolye kosesi; kamera arka duvara DUZ bakar (duvar y = 0,
resim duzlemine paralel: defter sayfasi ve etiketler resimde duz dikdortgendir, perspektif gerekmez).
  - ortada, duvarda buyuk AYAR DEFTERI (kullanim kilavuzu): USTTEN HALKALI, yatay, acik duran bir dosya. Duvardaki ahsap
    rafa oturur, duvara yaslidir; kameraya duz bakan tek buyuk kagit sayfa. Ustte metal halkalar ve mekanizma sirti, sayfanin
    altinda arkadaki sayfalarin kat kat kenarlari, sag kenarda alti renkli AYRAC (yukaridan asagi ayar bolumlerinin sirasi),
    sag alt kosede kahve halkasi, solda ipe bagli kursun kalem, rafta bir kalem ve silgi. Ayar icerigi sayfanin yazi alanina
    oturur (yerlesim.json > tahta: anahtarin adi eski kara tahtadan kaldi, yapisi ayni). Kagit, "Kayitli oyunlar" ekranindaki
    klips panolarin kagidiyla ayni malzeme (kagit('#F4EFE3')): arayuz ustune koyu murekkeple yazar (AyarlarSahne.uss).
    Neden ustten halkali tek sayfa: ayar icerigi genis (dil listesi 4 sutun, kaydiricilar); ortadan halka gecen iki sayfalik
    acilim icerigi ikiye bolerdi.
  - defterin altinda ahsap tezgah; ustunde ALTI SEKME NESNESI yan yana (soldan saga, ayar bolumlerinin sirasi):
    MODERN masa nesneleri: dil = masa kuresi (ceviz taban, celik yay) ve iki dil karti, sehir = standinda tablet (ekraninda
    harita uygulamasi: sokak agi, caddeler, parklar, nehir ve kopruler, rota, pinler, arama cubugu), ses = HomePod mini tarzi
    kure hoparlor (beyaz elmas orgu kumas, ustte renkli isikli dokunmatik yuzey) ve standinda AirPods Max tarzi gok mavisi
    kulaklik (orgu file kanopi, celik teleskopik kollar, anodize aluminyum kaplar, orgu kumas yastiklar), ekran = BUYUK, ince cerceveli monitor (ayakli; 16:9, ekrani ~47 cm: tezgahla raf arasina
    sigan en buyuk boy, defterin kagidini ortmez), grafik = mini tripodda kucuk AKSIYON KAMERASI (referans urun fotograflarina
    gore, markasiz: koyu antrasit govde, onde solda canli goruntulu kare on ekran, sagda tirtikli halkali buyuk lens, ustte
    kirmizi halkali kayit dugmesi; hizli birakma adaptoru ve kelebek vidali mafsal; AYS_KAMERA_STIL = "aksiyon", olculer
    AYS_AKS. AYS_KAMERA_STIL = "eski": onceki aynasiz fotograf makinesi aynen: buyuk objektif, renkli
    mercek yansimasi), klavye = standinda egik duran retro gri-beyaz %60 mekanik klavye (acik gri aluminyum kasa, kirik beyaz
    alfa ve koyu gri modifier PBT tuslar, gercek tus yazilari; arka isik yok) ve sag yaninda altliginda fare. Ses ve klavye nesneleri
    referans fotograflara gore gercek olculerde (AYS_HP, AYS_KULAKLIK, AYS_KLAVYE). Her nesnenin altindaki cekmecenin onunde pirinc
    cerceveli koyu bir ETIKET LEVHASI var: arayuz sekme dugmesini tam ustune koyar (yerlesim.json > sekmeler[].etiket).
  - secili sekmenin nesnesine isik duser: her nesne icin ayri bir spot; sahne.png'de hepsi SONUK. Her spot icin yalniz o
    bolge yanik ve sonuk cizilir, yama = sahne + (yanik - sonuk) (ana menu garajindaki floresan yamasinin fark yontemi:
    degismeyen pikseller sahneyle birebir ayni, dikis olmaz), kenarlari yumusak saydam -> vurgu_<kod>.png.
  - iki yanda delikli alet panolari. Delikler gercek geometri (derinligi var), her alet deliklere oturan tel kancada asili,
    panodan 6 mm onde (dogal golge; ic ice gecme yok). Sol pano: alti kombine anahtar (boylari kademeli), catal cekic, iki
    pense, askiliginda bes tornavida, kangal uzatma kablosu, dort vidalik kavanozlu raf, su terazisi, serit metre; dis
    bolgede (yalniz genis ekranda gorunur) testere, ic lastikler, zincir, parca kutulari. Sag pano: pense, dort anahtar, is
    eldiveni, testere, dort tornavida, mini pompa, bakim rafi (zincir yagi spreyi, lastik tamir kiti, kavanoz); dis bolgede
    disli dis lastik ve ic lastik. Panolarda yer yer yag lekesi; aletlerde kenar asinmasi. Sagda sigorta kutusu, tezgahta
    mengene, alet cantasi, kucuk teslimat kolisi (bantli, etiketli, kosesi ezik), coklu priz ve kablolar,
    kupa, bant; duvarda ayni yesil yagli boya kusak, z 2.52'deki elektrik borusu, defterin ustunde ayni atolye floresani,
    kadrajin disinda (sol ustte) ayni emaye abajurlu ampul. Isik ve pozlama ana menu garajinin ic isiklariyla ayni dil.
  - ustte (duvarin ust seridi) baslik ve "Ana menu" dugmesi icin yer bos: arayuz oraya yazar.

GENIS RESIM: resim 16:9'dan genis cizilir (varsayilan 2400 x 1080, 20:9); onemli her sey ortadaki 16:9'un da icinde
(yerlesim.json > guvenli). Arayuz resmi ekrana "cover" serer: 16:9'da iki yan kirpilir, daha genis ekranda yanlardaki
panolar acilir; guvenli alan hic kirpilmaz (cok dar / cok genis ekranda resim kuculur, kenarda koyu serit kalir).

Malzemeler ve yardimcilar ana_menu_garaj.py'den (o da kurulum_sahne.py ve hud_simgeler.py'yi yukler): o dosyanin sonundaki
"ana()" cagrisindan onceki kismi BU betigin ad alaninda calistirilir (dosyalar degismez; orada yapilan malzeme degisikligi
buraya da yansir). Beton, siva, yesil kusak, ahsap, metal, delikli pano, sac boya, floresan ve ampul oradan.

Ciktilar (Resources/UI/Ayarlar/; PNG .meta'larini Unity uretir, ice aktarma ayari Editor/ArayuzDokuAyari.cs):
  sahne.png          opak sahne (AYAR genislik x yukseklik), spotlar sonuk
  vurgu_<kod>.png    kod = dil | sehir | ses | ekran | grafik | klavye: o nesnenin spotu yanarken bolgenin yamasi (kenari yumusak)
  yerlesim.json      BU BETIK YAZAR: defter sayfasinin yazi alani, ayraclarin, nesnelerin, etiket levhalarinin ve yamalarin yeri
                     (0-1; x saga, y asagi), guvenli alan, kamera. UiAyarlarSahne.cs okur. Elle degistirme.
                     "canli": hareketli arayuz katmanlarinin (UiAyarlarCanli.cs) tutundugu yerler: floresan, kupa, priz
                     dugmesi, sigorta kutusu, kure, tabletin ekrani ve rotasi, hoparlor, monitorun ekrani ve isigi,
                     fotograf makinesinin objektifi ve isigi, klavyenin tus alani (ays_canli).
  alet_<n>.png, alet_<n>_yok.png, kutu_<k>.png, aletler.json
                     CANLI ALETLER (UiAyarlarAletler.cs): delikli panoda tiklayinca kancasinda sallanan aletlerin saydam
                     katmanlari (alet + golgesi) ve aletsiz pano yamalari; kirmizi alet cantasinin kapak kareleri (kare 0
                     kapali). Ayrinti: asagida "asili aletler ve alet kutusu". aletler.json ayri dosya (yerlesim.json degismez).
  kure_yanik.png, kure_sonuk.png, kure.json
                     DONEN KURE (UiAyarlarKure.cs): masa kuresinin (gercek Dunya: NASA Blue Marble, Tools/Blender/dokular/
                     dunya_2048.jpg; yoksa indirilir) 72 karelik atlaslari (5 derece adim; Dil spotu yanik / sonuk) ve yerleri.
                     Dil secilince kure o dilin ulkesine doner. Ayrinti: asagida "donen kure" (+ ~3-5 dk; toon ~4-7 dk).
Ayar: ~/FoxCourier/hud_icons_final/ayarlar_sahne/cfg.json (AYAR anahtarlari; ornek: {"pozlama": 0.5, "vurgu": 18, "ornek": 128}).
Sure: varsayilan ayarla (GPU) ~15-25 dk hedef; uzarsa cfg.json'da "ornek" dusur (96) ya da "genislik" 1920 yap.
Hizli deneme: KURYE_HUD_SADECE=hizli (yari boy, az ornek; ayni dosyalara yazar).
YALNIZ YERLESIM (render yok): KURYE_AYARLAR_SADECE=yerlesim (Unity: Kurye Tycoon > Blender > Ayarlar sahnesi: yalnız
yerleşim). Hicbir sey kurulmaz ve cizilmez: yerlesim.json yalniz asagidaki sabitlerden (kamera, defter, tezgah, nesne
yerleri) hesaplanir; boy diskteki sahne.png'den (yoksa AYAR). Bu kip Blender'siz da calisir:
    KURYE_AYARLAR_SADECE=yerlesim KURYE_TYCOON_KOK=<Assets/KuryeTycoon> python3 Tools/Blender/ayarlar_sahne.py
Sahnede nesne / defter / kamera sabiti degistiyse yerlesim yetmez: tam uretim gerekir (resim eski kalir). (Yalniz Grafik
nesnesi, yani masadaki kamera degistiyse tam uretim yerine "YALNIZ KAMERA" kipi yeter.)
YALNIZ KAMERA (Grafik nesnesi degistiyse; sahne kurulur, yalniz kameranin bolgesi cizilir; ~4-8 dk): KURYE_AYARLAR_SADECE=kamera
(Unity: Kurye Tycoon > Blender > Ayarlar sahnesi: yalnız kamera; toon icin "(toon deneme)" ekli olani). Diskteki sahne.png'nin
kamera dikdortgeni, o dikdortgenle kesisen vurgu yamalari (ekran, grafik, klavye) ve yerlesim.json guncellenir; gerisi (kure
atlaslari, aletler) aynen kalir. Kosullar ve sinirlar: asagida "yalniz kamera". Kamera stilini AYS_KAMERA_STIL secer.
YALNIZ ASILI ALETLER VE ALET CANTASI (sahne kurulur, tam kare ve vurgu yamalari cizilmez; ~5-10 dk): KURYE_AYARLAR_SADECE=aletler
(Unity: Kurye Tycoon > Blender > Ayarlar sahnesi: yalnız asılı aletler ve alet kutusu; toon icin "(toon deneme)" ekli olani).
Diskteki sahne.png, vurgu yamalari ve yerlesim.json korunur; diskteki sahne.png bu betigin ayni haliyle uretilmis olmali.
TOON DENEMESI: KURYE_AYARLAR_STIL=toon (Unity: Kurye Tycoon > Blender > Ayarlar sahnesini üret (toon deneme)). Ayni sahne duz
renkli, dort sert isik kademeli cizilir ve AYRI klasore yazilir: Resources/UI/AyarlarToon/ (sahne.png, vurgu_<kod>.png,
yerlesim.json; adlar ayni). Orijinal cizime ve Resources/UI/Ayarlar/'a dokunmaz. Ayari ~/FoxCourier/hud_icons_final/
ayarlar_sahne_toon/cfg.json (AYAR + ana_menu_garaj.py > AYAR_TOON + AYS_AYAR_TOON anahtarlari). Ayrinti: "toon stili" bolumu.
Olcu metre; x saga, z yukari, kamera -Y'den +Y'ye dik bakar (arka duvar y = 0).
"""
import os
import sys
import json
import math
import time
import struct
import traceback

_kok = os.environ.get("KURYE_TYCOON_KOK", "")
AYS_YALNIZ_YERLESIM = "yerlesim" in set(s.strip() for s in os.environ.get("KURYE_AYARLAR_SADECE", "").split(",") if s.strip())
# Stil (toon deneme): KURYE_AYARLAR_STIL=toon -> ayni sahnenin duz renkli, sert kademeli ikinci hali AYRI klasore yazilir
# (Resources/UI/AyarlarToon/; dosya adlari ayni). Orijinal cizime ve dosyalarina dokunulmaz. Ayrinti: asagida "toon stili".
AYS_TOON = os.environ.get("KURYE_AYARLAR_STIL", "").strip().lower() == "toon"
# Hizli kip (canli aletler): KURYE_AYARLAR_SADECE=aletler -> sahne kurulur, yalniz asili aletlerin katmanlari / yamalari ve alet
# cantasinin kareleri cizilir (bkz. "asili aletler ve alet kutusu"); sahne.png, vurgu yamalari ve yerlesim.json korunur.
AYS_YALNIZ_ALETLER = (not AYS_YALNIZ_YERLESIM) and "aletler" in set(
    s.strip() for s in os.environ.get("KURYE_AYARLAR_SADECE", "").split(",") if s.strip())
# Hizli kip (donen kure): KURYE_AYARLAR_SADECE=kure -> sahne kurulur, yalniz donen kurenin atlaslari ve kure.json (bkz. "donen
# kure"); "aletler,kure" ikisini birden yapar. sahne.png, vurgu yamalari ve yerlesim.json korunur.
AYS_YALNIZ_KURE = (not AYS_YALNIZ_YERLESIM) and "kure" in set(
    s.strip() for s in os.environ.get("KURYE_AYARLAR_SADECE", "").split(",") if s.strip())
# Hizli kip (kamera): KURYE_AYARLAR_SADECE=kamera -> sahne kurulur, yalniz Grafik nesnesinin (kamera) bolgesi yeniden cizilir ve
# diskteki sahne.png'ye yama gibi islenir; bolgeyle kesisen vurgu yamalari ve yerlesim.json yeniden yazilir (bkz. "yalniz kamera").
AYS_YALNIZ_KAMERA = (not AYS_YALNIZ_YERLESIM) and "kamera" in set(
    s.strip() for s in os.environ.get("KURYE_AYARLAR_SADECE", "").split(",") if s.strip())

if not AYS_YALNIZ_YERLESIM:
    # ------------------------------------------------------------------ ana_menu_garaj.py'nin yardimcilari (ayni ad alaninda)
    # Dosyanin sonundaki "try: ana()" cagrisindan onceki kisim: kurulum_sahne.py ve hud_simgeler.py (kutuphane kipinde),
    # malzemeler, geometri yardimcilari, delikli pano, sac boya, duvar kusagi, floresan, yama yazicilari. Hicbir sey cizmez.
    # Asagida bizim sabitlerimiz (AYAR, cikti klasoru, floresanin yeri) onlarin ustune yazilir.
    _amg_yol = os.path.join(_kok, "Tools", "Blender", "ana_menu_garaj.py") if _kok else "ana_menu_garaj.py"
    with open(_amg_yol, encoding="utf-8") as _fh:
        _amg_kaynak = _fh.read()
    _amg_son = _amg_kaynak.rfind("\ntry:\n    ana()")
    if _amg_son < 0:
        raise RuntimeError("ana_menu_garaj.py'nin sonunda ana() cagrisi bulunamadi (yardimcilar yuklenemedi)")
    exec(compile(_amg_kaynak[:_amg_son] + "\n", _amg_yol, 'exec'))
    del _amg_kaynak
else:
    def log(*a):
        print(" ".join(str(x) for x in a))

OUT_DIR = os.path.join(os.path.expanduser("~"), "FoxCourier", "hud_icons_final", "ayarlar_sahne_toon" if AYS_TOON else "ayarlar_sahne")
CIKTI = os.path.join(_kok, "Resources", "UI", "AyarlarToon" if AYS_TOON else "Ayarlar") if _kok else OUT_DIR

AYAR = dict(genislik=2400, yukseklik=1080, ornek=160, ornek_kare=64, pozlama=0.35, png_sikistirma=90,
            ampul=55.0,          # emaye abajurlu ampul (W; kadrajin disinda, sol ustte: sol panoya ve tezgaha sicak havuz)
            floresan=6.0,        # defterin ustundeki floresan tupun isimasi
            floresan_isik=36.0,  # floresanin altindaki sicak beyaz alan isigi (W): defteri ve tezgahi yikar (kagit patlarsa dusur)
            dolgu=22.0,          # kamera tarafindan cok hafif dolgu (W)
            vurgu=14.0,          # secili sekmenin nesnesine dusen spot (W)
            toz=0.0,             # havadaki toz (bu kosede gunes huzmesi yok: kapali, render hizli)
            fstop=2.8, odak=4.0,
            # canli kure (Dil nesnesi; bkz. "donen kure"): kare dizisi acik mi, kare sayisi (360 / kare derece adim), cizim olcegi
            # (sahneye gore; toon'da hep 1), Dunya dokusu indirilsin mi, elle doku yolu, klasik cizimde sepya / krem tonun payi
            kure=True, kure_kare=72, kure_olcek=1.5, kure_indir=True, kure_doku="", kure_sepya=0.08,
            kure_toon_kontur=2)  # toon dokusunda kiyi cizgisinin yari kalinligi (1024 x 512 dokuda piksel)

# ------------------------------------------------------------------ sahnenin olculeri (yerlesim bunlardan hesaplanir)
# Kamera: AYS_KAM'da, +Y'ye dik bakar. AYS_TW169: ortadaki 16:9'luk kadrajin yatay tanjant genisligi (resim daha genisse
# yanlara eklenir, dikey ayni kalir); AYS_A_UST: resmin ust kenarinin egimi (duvarda z = 2.70).
AYS_KAM = (0.0, -4.2, 1.6)
AYS_TW169 = 0.94
AYS_A_UST = (2.70 - AYS_KAM[2]) / (0.0 - AYS_KAM[1])
AYS_TH = AYS_TW169 * 9.0 / 16.0

# Ayar defteri (arka duvarda, ustten halkali yatay dosya). DEFTER: en ustteki kagit sayfa x0..x1, z0..z1; yuzu y = DEFTER_Y
# (duvara paralel: resimde duz dikdortgen). DEFTER_PAY: yazi alani sayfanin kenarlarindan bu kadar iceride (metre; ustte
# halka delikleri, sagda ayraclarin dibi). KAPAK: sayfalarin arkasindaki arka kapak (rafa oturur). RAF_Z: defterin oturdugu
# ahsap rafin ust yuzunun hemen alti (eski tebesir rafinin yeri).
DEFTER = dict(x0=-1.13, x1=1.07, z0=1.215, z1=2.40)
DEFTER_Y = -0.0218
DEFTER_PAY = dict(sol=0.05, sag=0.045, alt=0.035, ust=0.065)
KAPAK = dict(x0=-1.17, x1=1.11, z0=1.164, z1=2.45)
KAPAK_Y = -0.012             # kapagin on yuzu (sayfa yigini bununla DEFTER_Y arasinda)
RAF_Z = 1.16
# Halkalar: sayfanin ust kenarinda HALKA_SAYI tane; merkez z = sayfanin ustu - HALKA_INIS, yaricap HALKA_R (delik sayfada
# merkezden HALKA_R asagida: yazi alaninin ust payi bunun altinda kalir).
HALKA_SAYI, HALKA_R, HALKA_INIS = 7, 0.030, 0.012
# Ayraclar (sayfanin sag kenarindan tasan renkli tirnaklar; yukaridan asagi AYS_SEKMELER sirasi): ilkinin ustu sayfanin
# ustunden AYRAC_UST asagida, her biri AYRAC_BOY yuksek, AYRAC_ADIM arayla; sayfa kenarindan AYRAC_CIKINTI tasar.
# Alti ayrac: 0.06 + 5 * 0.187 + 0.15 = 1.145 < sayfanin boyu (1.185).
AYRAC_UST, AYRAC_BOY, AYRAC_ADIM, AYRAC_CIKINTI = 0.06, 0.15, 0.187, 0.075
AYRAC_Y = -0.0208            # ayraclarin on yuzu (en ustteki sayfanin hemen arkasi)
AYRAC_RENK = {"dil": '#C8452F', "sehir": '#E2A21E', "ses": '#4E8A5A', "ekran": '#3F74A8', "grafik": '#8A5AA0', "klavye": '#3FA39C'}
# Ipe bagli kalem (defterin solunda, kapakla sol pano arasinda sarkar): x merkezi; guvenli alan / tahtaDis bunu da kapsar.
IP_KALEM_X = -1.197

# Tezgah: tablanin ust yuzu z = TEZGAH_Z, on kenari y = TEZGAH_ON; x -TEZGAH_X .. TEZGAH_X (kadrajdan tasar).
TEZGAH_Z = 0.90
TEZGAH_ON = -0.70
TEZGAH_X = 3.0

# Sekme nesneleri (ayar bolumlerinin sirasi: UiAnaMenu.AyarBolumu 0..5): kod, tezgahtaki x merkezi. Alti nesne 0.50 m
# arayla: en distaki etiket levhasinin kenari x = -+1.42 (ortadaki 16:9 kadraj etiket derinliginde -+1.646'ya kadar gorur).
AYS_SEKMELER = (("dil", -1.25), ("sehir", -0.75), ("ses", -0.25), ("ekran", 0.25), ("grafik", 0.75), ("klavye", 1.25))
NESNE_Y = -0.36              # nesnelerin tezgahtaki y merkezi
NESNE_YARI_EN, NESNE_YARI_DERIN, NESNE_BOY = 0.17, 0.14, 0.27   # her nesnenin sigdigi kutu (cizimler bunu asmaz)
# Kutusu farkli olan nesneler: kod -> (yari en, boy). Monitor buyuk: komsu kutulara (ses x <= -0.08, grafik x >= 0.58) degmez.
NESNE_KUTU = {"ekran": (0.245, 0.335), "klavye": (0.17, 0.17)}
CEKMECE_YARI_EN = 0.235      # cekmece onunun yari eni (alti cekmece 0.50 m arayla: aralarinda 3 cm)
AYS_NESNE_RZ = {"dil": 0.0, "sehir": 0.04, "ses": 0.0, "ekran": -0.05, "grafik": 0.35, "klavye": 0.0}   # yerel z donusu (radyan)
# Vurgu spotunun konisi (derece); yazilmayan 24. Monitor genis: konisi de genis (yama yine VURGU_YARI_EN'in icinde).
AYS_VURGU_ACI = {"ekran": 31.0, "klavye": 26.0}

# Tezgahin ustundeki ufak esyalar ve sigorta kutusu (cizimleri: tezgah_ustu_ciz, panolar_ciz AYNI sabitleri kullanir)
KUPA_X, KUPA_Y, KUPA_BOY = -1.01, -0.20, 0.09   # kure ile tabletin arasinda, arkada
PRIZ = (0.97, -0.11, 0.05)                  # coklu priz: x, y, yerel z donusu (fotograf makinesi ile klavyenin arasinda, duvar dibinde)
DUVAR_PRIZI_X = 0.97                        # duvardaki prizin x merkezi (coklu prizin ustu; monitorun arkasinda kalmasin)
PRIZ_DUGME = (0.112, 0.0, 0.044)            # isikli dugmesi (prizin yerel koordinati)
SIGORTA = (1.44, 1.78, 2.06, 2.46)          # sigorta kutusu: x0, x1, z0, z1
# Kirmizi alet cantasi (tezgahin sol ucu; tezgah_ustu_ciz): x, y, yerel z donusu. Kapagi arka ust kenarindaki menteseden acilir:
# AYH_MENTESE mentese ekseninin yerel (y, z)'si (kapagin arka alt kenari), AYH_KUTU_ACI kapagin karelerdeki acilari (derece;
# kare 0 kapali = sahnedeki hali). Arayuz (UiAyarlarAletler.cs) kareleri kutu_<k>.png'den oynatir.
AYH_KUTU_YER = (-1.66, -0.38, 0.08)
AYH_MENTESE = (0.0875, 0.1305)
AYH_KUTU_ACI = (0.0, 6.0, 13.0, 21.0, 30.0, 40.0, 51.0, 62.0, 73.0, 84.0, 93.0, 100.0)   # u253: 6 -> 12 kare (akici)
AYH_KUTU = {}                                # tezgah_ustu_ciz doldurur: 'dolu', 'acik' (nesne listeleri), 'mente' (kapagin koku)
# Hareketli arayuz katmanlarinin (UiAyarlarCanli.cs) tutundugu yerler, nesnenin YEREL koordinatinda (cizimler ayni sabitleri
# kullanir: kure_ciz, tablet_ciz, ses_ciz, monitor_ciz, kamera_ciz).
AYS_KURE = (0.0, 0.0, 0.145)                # kurenin merkezi (yaricap AYS_KURE_R)
AYS_KURE_R = 0.085
AYS_KURE_EGIM = 23.4                        # Dunya'nin eksen egikligi (derece): kuzey kutbu saga (+x) yatik, yayin pimine
AYS_KURE_BOYLAM = 35.0                      # sahne.png'de (statik resimde) kurenin onunde duran boylam (derece, dogu +): Turkiye
# Gercek Dunya dokusu: NASA Visible Earth "Blue Marble: Land Surface, Shallow Water, and Shaded Topography" (kamu mali),
# 2048 x 1024 esdikdortgen. Repoda Tools/Blender/dokular/dunya_2048.jpg; yoksa betik (Blender'da) YALNIZ bu https adresinden
# indirir (30 sn zaman asimi, 20 MB sinir, JPEG imzasi denetlenir). Indirilemezse UYARI yazilir, kure eski cizimiyle (kure_mat)
# cizilir: render bozulmaz. Elle: dosyayi oraya koy ya da cfg.json'da "kure_doku": "<jpg yolu>".
# u370b: eoimages.gsfc.nasa.gov ilk denemede baglanti zaman asimina dustu; sirayla denenen kaynaklar (adres, kabul edilen kok):
# NASA SVS "Blue Marble" 2048 PNG, Wikimedia Commons'taki ayni NASA dosyasinin 2560 px kucuk resmi, eski NASA adresi.
# (svs.gsfc.nasa.gov artik assets.science.nasa.gov'a yonlendiriyor; Wikimedia kucuk resimleri yalniz standart enlerde: 1920 px.)
AYS_DUNYA_KAYNAKLAR = (
    ("https://assets.science.nasa.gov/dynamicimage/assets/science/cds/svs/a000000/a002900/a002915/bluemarble-2048.png",
     "https://assets.science.nasa.gov/"),
    ("https://upload.wikimedia.org/wikipedia/commons/thumb/9/91/Land_shallow_topo_2048.jpg/1920px-Land_shallow_topo_2048.jpg",
     "https://upload.wikimedia.org/"),
    ("https://eoimages.gsfc.nasa.gov/images/imagerecords/57000/57752/land_shallow_topo_2048.jpg", "https://eoimages.gsfc.nasa.gov/"),
)
AYS_DUNYA_URL, AYS_DUNYA_KAYNAK = AYS_DUNYA_KAYNAKLAR[-1]
AYS_DUNYA_DOSYA = "dunya_2048.jpg"           # indirilen PNG ise ayni adla .png (ays_dunya_yolu ikisine de bakar)
AYS_DUNYA_SINIR = 20 * 1024 * 1024
AYS_KURE_DURUM = {}                         # kure_ciz doldurur: 'kure' (donen nesne), 'gercek' (Dunya dokusu var mi); 'resimler'
AYS_TABLET = dict(merkez=(0.0, 0.020, 0.108), egim=0.26, g=0.282, y=0.186, kal=0.0065)   # tablet: govde merkezi, arkaya yatma
                                            # acisi (radyan), ekranin eni ve boyu, govde kalinligi
AYS_TABLET_ON = 0.0012                      # ekran yuzeyinin (harita katmanlarinin onu) govdenin on yuzunden uzakligi
# Tabletteki harita (ekran duzleminde, metre; merkez ekranin ortasi). Sokak izgarasi AYS_HARITA_ACI derece donuk: (a, b) =
# izgara koordinati (a sokak boyunca saga, b yukari). SOKAK: (b'leri sabit yatay sokaklar, a'lari sabit dikey sokaklar);
# CADDE: bunlardan sari ana cadde olanlarin sirasi; ROTA: mavi rota cizgisinin koseleri (son nokta varis pini).
AYS_HARITA_ACI = 9.0
AYS_HARITA_SOKAK = ((-0.100, -0.080, -0.062, -0.043, -0.021, 0.000, 0.019, 0.040, 0.058, 0.079, 0.100),
                    (-0.152, -0.128, -0.104, -0.078, -0.055, -0.030, -0.006, 0.018, 0.041, 0.066, 0.090, 0.114, 0.138, 0.160))
AYS_HARITA_CADDE = ((8,), (5, 9))
AYS_HARITA_ROTA = ((-0.078, -0.021), (-0.030, -0.021), (-0.030, 0.040), (0.066, 0.040), (0.066, 0.058))
# Hoparlor (HomePod mini tarzi kure; gercek olcu: cap 9.8 cm, boy 8.4 cm): kesik kure, yaricap AYS_HP['R'], merkez z 'zc';
# ustte r_ust yaricapli duz dokunmatik yuzey (z = 'boy'), altta tabana oturan kesik. x: AYS_HOPARLOR[0].
AYS_HP = dict(R=0.049, r_ust=0.022, boy=0.084, zc=0.0402, ust_cukur=0.0006)
AYS_HOPARLOR = (-0.095, 0.0, 0.0834)        # hoparlorun ust yuzunun merkezi (dokunmatik yuzeyin isigi; notalar buradan yukselir)
AYS_HOPARLOR_ON = (-0.095, -0.049, 0.0402)  # hoparlorun on yuzunun ortasi (kurenin ekvatoru; ses dalgalari buradan yayilir)
# Kulaklik (AirPods Max tarzi; gercek olcu: boy ~19 cm, kap ~10 x 8 cm): kendi kokunde (ses nesnesinin yerelinde 'yer', z
# donusu 'rz'); yerel x kulak ekseni (kaplar -+x'te, yastiklar iceri bakar), z yukari. kap_a / kap_b: kabin yari derinligi (y) ve
# yari boyu (z); kap_kal / yastik_kal: kalinliklar (x); kap_dis: kabin dis yuzunun x'i; kap_z: kabin merkezi; bant_a / bant_z0
# / bant_b: bas bandinin yarim genisligi, baslangic yuksekligi ve kemerin yuksekligi; bant_w: file kanopinin yari eni (y).
AYS_KULAKLIK = dict(yer=(0.072, 0.0, 0.0), rz=0.6, kap_a=0.040, kap_b=0.050, kap_n=3.0, kap_kal=0.0285, kap_dis=0.0845,
                    yastik_kal=0.027, kap_z=0.080, bant_a=0.070, bant_z0=0.158, bant_b=0.062, bant_n=2.2, bant_w=0.021,
                    ray_r=0.0040)
# Monitor: 16:9 ekran 0.468 x 0.2633 m (kosegeni ~21", gorunusu 24-27" masa monitoru; daha buyugu defterin kagidini orter:
# kameradan bakinca y = -0.36'da z 1.246'nin ustu sayfanin alt kenarina biner; panelin ustu z = 0.90 + 0.3257 = 1.2257).
AYS_MONITOR_EKRAN = (0.0, -0.0063, 0.189, 0.468, 0.26325)  # monitorun ekrani: merkez x, y, z; en, boy
AYS_MONITOR_CERCEVE = (0.005, 0.013)                       # ince cerceve: yanlarda ve ustte, altta (cene)
AYS_MONITOR_ISIK = (0.215, -0.0058, 0.0508)                # guc isigi (alt cenede, sagda)
# Klavye (%60 mekanik, retro gri-beyaz; gercek olcu ~30 x 11 cm; kendi standinda arkaya yatik, tablet gibi). Yerel eksenler:
# x saga, z tus alaninda yukari, -y izleyiciye (tuslarin ustu). Yerel y = 0: tus plakasi (kasanin cebinin tabani); merkez
# plakanin ortasinin nesnedeki yeri, egim arkaya yatma acisi (radyan). g / y: kasanin eni ve boyu (x, z); cerceve: kasanin
# ust yuzu (cebin agzi) plakadan bu kadar onde; alt_on / alt_arka: kasanin alt yuzu plakadan bu kadar arkada (onde ince,
# arkada kalin: hafif egim); tuslar adim araliginda satir x sutun birimlik izgarada (5 satir, 15 birim), tus ustu plakadan
# tus_ust kadar onde, tus eteginin dibi plakadan tus_alt kadar onde (kasanin agzinin altinda: anahtarlar gorunmez).
# Arayuzun canli katmani tus izgarasini buradan bilir (yerlesim.json > canli.klavyeKose / klavyeSatir / klavyeSutun).
AYS_KLAVYE = dict(merkez=(0.0, 0.0, 0.0715), egim=0.42, g=0.300, y=0.109, kose=0.010, cerceve=0.0065, alt_on=0.014,
                  alt_arka=0.024, adim=0.0190, satir=5, sutun=15, tus_ust=0.0115, tus_alt=0.0035, cukur=0.0006)
# Dizilim: "hhkb" (referans fotograftaki: sayi satirinda \ ve `, Backspace Q satirinin sonunda, sag Shift'in yaninda Fn,
# alt satirda iki yanda bos yer: Control, Alt, uzun bosluk, Alt, Control) ya da "ansi" (klasik %60 ANSI). Her tus:
# (etiket, birim genislik, renk); etiket None = bos yer (kasanin cebi gorunur); renk "acik" (kirik beyaz alfa tuslar),
# "koyu" (koyu gri modifier), "komur" (en koyu: Esc ve Enter). Iki karakterli etiket = ust sembol + alt karakter (sayi satiri).
AYS_KLAVYE_DUZEN = "hhkb"


def _KL_HARF(s):
    """Bir birimlik acik (alfa) tuslar."""
    return [(h, 1, "acik") for h in s]


AYS_KLAVYE_DIZILIM = {
    "hhkb": (
        [("Esc", 1, "komur")] + _KL_HARF(["!1", "@2", "#3", "$4", "%5", "^6", "&7", "*8", "(9", ")0", "_-", "+=", "|\\", "~`"]),
        [("Tab", 1.5, "koyu")] + _KL_HARF("QWERTYUIOP") + _KL_HARF(["{[", "}]"]) + [("Backspace", 1.5, "koyu")],
        [("Caps Lock", 1.75, "koyu")] + _KL_HARF("ASDFGHJKL") + _KL_HARF([":;", "\"'"]) + [("Enter", 2.25, "komur")],
        [("Shift", 2.25, "koyu")] + _KL_HARF("ZXCVBNM") + _KL_HARF(["<,", ">.", "?/"]) + [("Shift", 1.75, "koyu"), ("Fn", 1, "koyu")],
        [("Control", 1.5, "koyu"), (None, 1, ""), ("Alt", 1.5, "koyu"), ("", 7, "acik"), ("Alt", 1.5, "koyu"), (None, 1, ""),
         ("Control", 1.5, "koyu")]),
    "ansi": (
        [("Esc", 1, "komur")] + _KL_HARF(["!1", "@2", "#3", "$4", "%5", "^6", "&7", "*8", "(9", ")0", "_-", "+="]) + [("Backspace", 2, "koyu")],
        [("Tab", 1.5, "koyu")] + _KL_HARF("QWERTYUIOP") + _KL_HARF(["{[", "}]"]) + [("|\\", 1.5, "acik")],
        [("Caps Lock", 1.75, "koyu")] + _KL_HARF("ASDFGHJKL") + _KL_HARF([":;", "\"'"]) + [("Enter", 2.25, "komur")],
        [("Shift", 2.25, "koyu")] + _KL_HARF("ZXCVBNM") + _KL_HARF(["<,", ">.", "?/"]) + [("Shift", 2.75, "koyu")],
        [("Control", 1.25, "koyu"), ("Win", 1.25, "koyu"), ("Alt", 1.25, "koyu"), ("", 6.25, "acik"), ("Alt", 1.25, "koyu"),
         ("Win", 1.25, "koyu"), ("Menu", 1.25, "koyu"), ("Control", 1.25, "koyu")]),
}
AYS_FARE = (0.245, -0.075)                                 # fare ve altligi (klavyenin yerel koordinati: SAGINDA, onde; oyuncu
                                                           # sag elini kullanir). Dunyada x 1.495 -+0.0725: klavyeden (x <= 1.40)
                                                           # ~2 cm, mengeneden (x >= 1.595) ~2.5 cm acik; kolinin (y >= -0.30)
                                                           # onunde (altlik y <= -0.345). Klavyenin vurgu yamasinin icinde.
# ---- Grafik nesnesinin kamerasi. AYS_KAMERA_STIL:
#   "aksiyon"  mini tripodda kucuk aksiyon kamerasi (referans urun fotograflarina gore: koyu antrasit govde, onde solda kare on
#              ekran, sagda tirtikli halkali buyuk lens; aksiyon_kamera_ciz, olculer AYS_AKS)
#   "eski"     onceki nesne AYNEN: mini tripodda aynasiz fotograf makinesi (kamera_eski_ciz; kodu ve sabitleri silinmedi)
# Degistirince: bu sabiti degistir, sonra Unity'de "Ayarlar sahnesi: yalniz kamera" (klasik ve toon) ya da tam uretim. Deneme
# icin sabite dokunmadan: KURYE_AYARLAR_KAMERA=eski | aksiyon (ortam degiskeni sabiti ezer; yerlesim de ona gore yazilir).
AYS_KAMERA_STIL = "aksiyon"
_ays_kamera_ortam = os.environ.get("KURYE_AYARLAR_KAMERA", "").strip().lower()
if _ays_kamera_ortam in ("aksiyon", "eski"):
    AYS_KAMERA_STIL = _ays_kamera_ortam
AYS_KAMERA_ESKI_RZ = AYS_NESNE_RZ["grafik"]                # eski fotograf makinesinin yerel z donusu (0.35)
# eski fotograf makinesi (AYS_KAMERA_STIL = "eski"):
AYS_KAMERA_OBJEKTIF = (0.0, -0.0865, 0.168)                # fotograf makinesi: on mercegin merkezi
AYS_KAMERA_OBJEKTIF_R = 0.036                              # on mercegin gorunen yaricapi
AYS_KAMERA_ISIK = (0.066, 0.0005, 0.2120)                  # govdenin onundeki kucuk kirmizi isik (kayit / netleme)
# Aksiyon kamerasi (AYS_KAMERA_STIL = "aksiyon"). Uzunluklar GERCEK metre (urun: 70,5 x 44,2 x 32,8 mm, lens cikintisi dahil);
# butun takim (mini tripod + hizli birakma adaptoru + kamera) 'olcek' kat buyuk cizilir: 1.0 gercek boy (7 cm; resimde ~37
# piksel, sekme nesnesi olarak okunmuyor), 1.8'de govde 12,7 cm (eski fotograf makinesi 17,6 cm, hoparlor ~10 cm, klavye 30 cm:
# masada hala kucuk bir kamera ama on ekrani ve lensi secilir).
#   yer: tripodun ekseninin Grafik nesnesinin kokune gore DUNYA eksenlerinde (x, y) kaymasi (y eksi: tezgahin onune dogru;
#        oteki nesnelerden ~7 cm onde; nesnenin donusunden bagimsiz: aks_yer nesne yereline cevirir)
#   rz: nesnenin yerel z donusu (radyan; eksi = on yuz izleyicinin sagina doner: lens tarafindaki yan yuz de gorunur, urun
#       fotografindaki 3/4 durus). egim: kameranin mafsaldan arkaya yatmasi (radyan; lens hafifce yukari, izleyiciye bakar)
#   mafsal_z: tripod basindaki catalli mafsalin ekseni; taban_z: govdenin alt yuzu (ikisi de tezgahtan, egimsiz)
#   g / b / d: govdenin eni, boyu, derinligi (lens haric); kose: on gorunusteki kose yaricapi
#   ekran: on ekran (merkez x, z; camin kenari; canli goruntunun kenari). lens: (merkez x, z; tirtikli halkanin yaricapi;
#          gorunen camin yaricapi; govdenin on yuzunden cikinti). led: on ekranin altindaki durum isigi (x, z)
#   Govde koordinati: merkez govdenin ortasi, x saga (izleyiciye gore), -y on yuz, z yukari (aks_yerel nesne yereline cevirir).
AYS_AKS = dict(olcek=1.8, yer=(0.0, -0.07), rz=-0.52, egim=0.10, mafsal_z=0.078, taban_z=0.094,
               g=0.0705, b=0.0442, d=0.0275, kose=0.0058,
               ekran=(-0.0153, 0.0021, 0.0310, 0.0255), lens=(0.0195, 0.0068, 0.0145, 0.0110, 0.0053), led=(-0.0016, -0.0158))


def aks_yer():
    """Tripodun ekseninin Grafik nesnesinin yerelindeki (x, y)'si (AYS_AKS['yer'] dunya kaymasi, nesnenin donusu geri alinmis)."""
    dx, dy = AYS_AKS['yer']
    c, s = math.cos(AYS_AKS['rz']), math.sin(AYS_AKS['rz'])
    return (dx * c + dy * s, -dx * s + dy * c)


def aks_yerel(p):
    """Aksiyon kamerasinin govde koordinati (gercek metre) -> grafik nesnesinin yerel 3B noktasi (olcekli; govde mafsalin x
    ekseni etrafinda AYS_AKS['egim'] kadar arkaya yatik). Cizim (aksiyon_kamera_ciz) ayni donusumu kok nesneleriyle kurar."""
    A = AYS_AKS
    ce, se = math.cos(A['egim']), math.sin(A['egim'])
    y, z = p[1], p[2] + A['taban_z'] - A['mafsal_z'] + A['b'] / 2.0
    yx, yy = aks_yer()
    return (yx + A['olcek'] * p[0], yy + A['olcek'] * (y * ce + z * se),
            A['olcek'] * (A['mafsal_z'] - y * se + z * ce))


if AYS_KAMERA_STIL == "aksiyon":
    AYS_NESNE_RZ["grafik"] = AYS_AKS['rz']
    NESNE_KUTU["grafik"] = (0.125, 0.26)                   # tripodun ayaklari -+0.11, dugmenin ustu 0.255
    _aks_l = AYS_AKS['lens']
    AYS_KAMERA_OBJEKTIF = aks_yerel((_aks_l[0], -AYS_AKS['d'] / 2.0 - _aks_l[4], _aks_l[1]))   # lens caminin onu
    AYS_KAMERA_OBJEKTIF_R = AYS_AKS['olcek'] * _aks_l[3]                                        # gorunen camin yaricapi
    AYS_KAMERA_ISIK = aks_yerel((AYS_AKS['led'][0], -AYS_AKS['d'] / 2.0 - 0.0012, AYS_AKS['led'][1]))   # durum isigi (kayitta kirmizi)

# Etiket levhasi (cekmecenin onunde, yuzu y = ETIKET_Y): x merkez -+ ETIKET_YARI_EN, z ETIKET_Z0 .. ETIKET_Z1.
ETIKET_Y = -0.6975
ETIKET_YARI_EN = 0.17
ETIKET_Z0, ETIKET_Z1 = 0.745, 0.825

# Vurgu spotu ve yamasi: spot (x merkez, VURGU_ISIK_Y, VURGU_ISIK_Z)'den nesneye bakar; yama x merkez -+ VURGU_YARI_EN.
VURGU_ISIK_Y, VURGU_ISIK_Z = -1.25, 2.05
VURGU_YARI_EN = 0.42

# Floresan (ana_menu_garaj.py > floresan_ciz bu adlari kullanir): defterin ustunde, ortada.
FL_X, FL_Y, FL_Z = 0.0, -0.075, 2.60
FL_BOY = 1.24

YERLESIM_SURUM = 4
YERLESIM_ACIKLAMA = (
    "Ayarlar sahnesinin (atolye kosesi) yerlesimi. Tools/Blender/ayarlar_sahne.py YAZAR (elle degistirme), "
    "UiAyarlarSahne.cs okur. Koordinatlar sahne.png'ye gore 0-1 (x saga, y asagi; sol ust 0,0). genislik / yukseklik: "
    "resmin cizildigi boy (ice aktarmada kuculse de oran bundan). tahta: ayar defterinin (ustten halkali dosya) kagit "
    "sayfasindaki yazi alani (ayar icerigi buraya oturur; anahtarin adi eski kara tahtadan kaldi); tahtaDis: defterin "
    "butunu (kapak, halkalar, ayraclar, raf, ipli kalem); sayfa: en ustteki kagit sayfanin kendisi. sekmeler: ayar "
    "bolumlerinin sirasiyla (dil, sehir, ses, ekran, grafik, klavye) tezgahtaki nesneler; nesne: nesnenin kutusu (tiklanir alan), "
    "etiket: cekmecedeki etiket levhasi (sekme dugmesi tam ustune konur), vurgu: vurgu_<kod>.png yamasinin yeri (o nesnenin "
    "spotu yanarken; piksele yuvarlanmis), ayrac: defterin sag kenarinda o bolumun renkli ayracinin gorunen kismi. guvenli: her "
    "ekranda gorunmesi gereken alan (arayuz resmi 'cover' serer ama bu alani kirpmaz). kamera: sahnenin kamerasi (metre; "
    "tw169 ortadaki 16:9 kadrajin yatay tanjant genisligi, ust resmin ust kenarinin egimi). canli: hareketli katmanlarin "
    "(UiAyarlarCanli.cs) tutundugu yerler: kutular (floresan, harita = tabletin ekrani, monitor = monitorun ekrani, "
    "objektifKutu = fotograf makinesinin on mercegi) ve noktalar (kupa, prizDugme, sigorta, kure, hoparlor = hoparlorun "
    "ustu, hoparlorOn = on yuzu, monitorIsik, objektif = on mercegin merkezi, kameraIsik, rota = tabletteki rotanin uc "
    "kosesi ve varis pini; klavye = klavyenin tus alaninin kutusu, klavyeKose = tus alaninin koseleri (sol ust, sag ust, sol "
    "alt, sag alt: arayuz tuslarin arka isigini bunlarin arasina dizer), klavyeSatir / klavyeSutun = tus izgarasi; m: o "
    "derinlikte 1 metrenin resim genisligine orani). surum 3: sekme nesneleri kure + dil kartlari, harita uygulamali tablet, "
    "hoparlor + kulaklik, monitor, aynasiz fotograf makinesi. surum 4: altinci sekme (klavye), buyuk monitor, nesneler 0.50 m "
    "arayla yeniden dizildi.")
if AYS_KAMERA_STIL == "aksiyon":
    YERLESIM_ACIKLAMA += (" Grafik nesnesi mini tripodda aksiyon kamerasi (ayarlar_sahne.py > AYS_KAMERA_STIL = aksiyon): objektif / "
                          "objektifKutu lensin gorunen cami, kameraIsik on ekranin altindaki durum isigi.")

VURGU = {}       # kod -> spot nesnesi


def ays_ayar_oku():
    cp = os.path.join(OUT_DIR, "cfg.json")
    if os.path.exists(cp):
        with open(cp, encoding="utf-8") as fh:
            AYAR.update(json.load(fh))


# ------------------------------------------------------------------ yerlesim (yalniz hesap: Blender gerekmez)
def ays_tw(px_x, px_y):
    """Resmin yatay tanjant genisligi: dikey kadraj sabit (AYS_TH), genislik resmin oraniyla."""
    return AYS_TH * float(px_x) / float(px_y)


def ays_resimde(p, px_x, px_y):
    """Dunya noktasi -> resim koordinati (u saga, v asagi, 0-1). Kamera +Y'ye dik bakar (kurulum_sahne.py > resimde ile ayni
    hesap; resim 16:9'dan genisse u ortadaki 16:9'a gore daralir)."""
    t = max(1e-4, p[1] - AYS_KAM[1])
    return (0.5 + (p[0] - AYS_KAM[0]) / (ays_tw(px_x, px_y) * t), (AYS_A_UST - (p[2] - AYS_KAM[2]) / t) / AYS_TH)


def ays_kutu(noktalar, px_x, px_y):
    """Dunya noktalarinin resimdeki sinir dikdortgeni (u0, v0, u1, v1), resme kirpilmis."""
    uv = [ays_resimde(p, px_x, px_y) for p in noktalar]
    us, vs = [q[0] for q in uv], [q[1] for q in uv]
    return (max(0.0, min(us)), max(0.0, min(vs)), min(1.0, max(us)), min(1.0, max(vs)))


def ays_alan(k):
    return {"x0": round(k[0], 5), "y0": round(k[1], 5), "x1": round(k[2], 5), "y1": round(k[3], 5)}


def sayfa_noktalari(yazi=False):
    """En ustteki sayfanin (yazi: yalniz yazi alaninin, DEFTER_PAY kadar iceride) sol ust ve sag alt kosesi."""
    D, P = DEFTER, DEFTER_PAY
    if not yazi:
        return [(D['x0'], DEFTER_Y, D['z1']), (D['x1'], DEFTER_Y, D['z0'])]
    return [(D['x0'] + P['sol'], DEFTER_Y, D['z1'] - P['ust']), (D['x1'] - P['sag'], DEFTER_Y, D['z0'] + P['alt'])]


def defter_dis_noktalari():
    """Defterin butunu: kapak, ustte halkalar, sagda ayraclar, altta raf, solda ipe bagli kalem."""
    K = KAPAK
    x0 = min(K['x0'], IP_KALEM_X - 0.012)
    x1 = max(K['x1'], DEFTER['x1'] + AYRAC_CIKINTI)
    z1 = max(K['z1'], DEFTER['z1'] - HALKA_INIS + HALKA_R + 0.005)
    return [(x0, KAPAK_Y, z1), (x1, KAPAK_Y, RAF_Z - 0.012)]


def ayrac_z(i):
    """i. ayracin (0 = en ustteki) alt ve ust z'si."""
    ust = DEFTER['z1'] - AYRAC_UST - i * AYRAC_ADIM
    return ust - AYRAC_BOY, ust


def ayrac_noktalari(i):
    """i. ayracin sayfanin kenarindan tasan (gorunen) kismi."""
    z0, z1 = ayrac_z(i)
    return [(DEFTER['x1'], AYRAC_Y, z1), (DEFTER['x1'] + AYRAC_CIKINTI, AYRAC_Y, z0)]


def nesne_noktalari(kod, cx):
    yari_en, boy = NESNE_KUTU.get(kod, (NESNE_YARI_EN, NESNE_BOY))
    return [(cx + sx * yari_en, NESNE_Y + sy * NESNE_YARI_DERIN, z)
            for sx in (-1, 1) for sy in (-1, 1) for z in (TEZGAH_Z, TEZGAH_Z + boy)]


def etiket_noktalari(cx):
    return [(cx - ETIKET_YARI_EN, ETIKET_Y, ETIKET_Z1), (cx + ETIKET_YARI_EN, ETIKET_Y, ETIKET_Z0)]


def vurgu_noktalari(cx):
    """Spotun aydinlattigi bolge: tezgahin on kenarindan duvara, nesnenin iki yani; duvarda defterin alt kenarinin biraz
    ustune kadar (z 1.32: eski tahtadaki degerle ayni, yamalarin yeri degismedi)."""
    return [(cx + sx * VURGU_YARI_EN, y, z) for sx in (-1, 1)
            for (y, z) in ((TEZGAH_ON, TEZGAH_Z - 0.06), (TEZGAH_ON, TEZGAH_Z + NESNE_BOY + 0.03), (0.0, TEZGAH_Z), (0.0, 1.32))]


def vurgu_alani_px(cx, px_x, px_y):
    """Vurgu yamasinin piksel dikdortgeni (x0, y0, x1, y1; sol ustten), resme kirpilmis."""
    k = ays_kutu(vurgu_noktalari(cx), px_x, px_y)
    return (max(0, int(math.floor(k[0] * px_x))), max(0, int(math.floor(k[1] * px_y))),
            min(px_x, int(math.ceil(k[2] * px_x))), min(px_y, int(math.ceil(k[3] * px_y))))


def ayh_kutu_noktalari(aci):
    """Alet cantasinin dunya noktalari: govde ve aci derece acik kapak (sapiyla; mentese AYH_MENTESE, yerel x ekseni)."""
    x0, y0, rz = AYH_KUTU_YER
    c, s = math.cos(rz), math.sin(rz)
    my, mz = AYH_MENTESE
    ca, sa = math.cos(-math.radians(aci)), math.sin(-math.radians(aci))

    def dunya(p):
        return (x0 + p[0] * c - p[1] * s, y0 + p[0] * s + p[1] * c, TEZGAH_Z + p[2])
    out = [dunya((sx * 0.1725, sy * 0.0875, z)) for sx in (-1, 1) for sy in (-1, 1) for z in (0.0, 0.135)]
    for sx in (-1, 1):
        for (py, pz) in ((-0.175, 0.0), (0.0, 0.0), (-0.175, 0.072), (0.0, 0.072)):
            out.append(dunya((sx * 0.1725, my + py * ca - pz * sa, mz + py * sa + pz * ca)))
    return out


def ayh_kutu_alanlari(px_x, px_y, pay=8):
    """Alet cantasinin piksel dikdortgenleri (x0, y0, x1, y1; sol ustten): (kare, kapali, acik). kare: butun acilarda govde,
    kapak ve dusen golgeleri (sola 9 cm: floresanin golgesi; saga 3,5 cm: sagdaki Dil nesnesinin spot havuzuna az girsin, kareler
    vurgu yamasinin ustunde durur; yukari 6 cm, arkada duvara kadar; kenarinda yama_yaz'in yumusak payi bos kalir);
    kapali: kapali cantanin kendisi (tiklama alani); acik: butun acilarin birlesimi (acikken tiklama alani)."""
    def px(k, p):
        return (max(0, int(math.floor(k[0] * px_x)) - p), max(0, int(math.floor(k[1] * px_y)) - p),
                min(px_x, int(math.ceil(k[2] * px_x)) + p), min(px_y, int(math.ceil(k[3] * px_y)) + p))
    hepsi = [q for aci in AYH_KUTU_ACI for q in ayh_kutu_noktalari(aci)]
    xs, ys, zs = [q[0] for q in hepsi], [q[1] for q in hepsi], [q[2] for q in hepsi]
    kose = [(x, y, z) for x in (min(xs) - 0.09, max(xs) + 0.035) for y in (min(ys) - 0.03, 0.0) for z in (TEZGAH_Z - 0.01, max(zs) + 0.06)]
    return (px(ays_kutu(kose, px_x, px_y), pay), px(ays_kutu(ayh_kutu_noktalari(0.0), px_x, px_y), 0),
            px(ays_kutu(hepsi, px_x, px_y), 0))


def ays_dunya(kod, yerel):
    """Sekme nesnesinin yerel noktasi -> dunya (nesnenin koku tezgahta, yerel z donusu AYS_NESNE_RZ)."""
    cx = dict(AYS_SEKMELER)[kod]
    c, s = math.cos(AYS_NESNE_RZ[kod]), math.sin(AYS_NESNE_RZ[kod])
    return (cx + yerel[0] * c - yerel[1] * s, NESNE_Y + yerel[0] * s + yerel[1] * c, TEZGAH_Z + yerel[2])


def harita_nokta(a, b):
    """Tabletteki haritanin izgara koordinati (a, b) -> ekran duzlemi (x saga, z yukari; metre, merkez ekranin ortasi)."""
    ca, sa = math.cos(math.radians(AYS_HARITA_ACI)), math.sin(math.radians(AYS_HARITA_ACI))
    return (a * ca - b * sa, a * sa + b * ca)


def tablet_yuzey(x2, z2):
    """Tabletin ekran duzlemindeki (x2, z2) noktasi -> nesnenin yerel 3B noktasi (ekran AYS_TABLET['egim'] kadar arkaya yatik)."""
    T = AYS_TABLET
    c, e = T['merkez'], T['egim']
    dn = T['kal'] / 2.0 + AYS_TABLET_ON
    return (c[0] + x2, c[1] + math.sin(e) * z2 - math.cos(e) * dn, c[2] + math.cos(e) * z2 + math.sin(e) * dn)


def klavye_yuzey(x2, z2):
    """Klavyenin tus ustu duzlemindeki (x2, z2) noktasi (merkez tus plakasinin ortasi) -> nesnenin yerel 3B noktasi."""
    K = AYS_KLAVYE
    c, e = K['merkez'], K['egim']
    dn = K['tus_ust']
    return (c[0] + x2, c[1] + math.sin(e) * z2 - math.cos(e) * dn, c[2] + math.cos(e) * z2 + math.sin(e) * dn)


def ays_canli(px_x, px_y):
    """Hareketli arayuz katmanlarinin (UiAyarlarCanli.cs) tutundugu yerler; hepsi resimde 0-1 (x saga, y asagi).
    Noktalarda m: o derinlikte 1 metrenin resim genisligine orani (arayuz metreyi piksele bununla cevirir).
      floresan: tupun kutusu. kupa: kupanin agzi (buhar). prizDugme: coklu prizin isikli dugmesi. sigorta: sigorta kutusunun
      cam penceresinin sol alt kosesi (kucuk isik). kure: masa kuresinin merkezi. harita: tabletin ekrani (rota ve pin).
      hoparlor: hoparlorun ustu (isik halkasi, notalar); hoparlorOn: on yuzunun ortasi (ses dalgalari). monitor: monitorun
      ekrani; monitorIsik: guc isigi. rota: tabletteki mavi rotanin uc ara kosesi ve varis pininin basi. objektif: fotograf
      makinesinin on merceginin merkezi; objektifKutu: mercegin kutusu (elips); kameraIsik: govdedeki kucuk kirmizi isik.
      klavye: klavyenin tus alaninin kutusu; klavyeKose: tus alaninin dort kosesi (sol ust, sag ust, sol alt, sag alt);
      klavyeSatir, klavyeSutun: tus izgarasi (arayuz arka isik hucrelerini koselerin arasina bununla dizer)."""
    tw = ays_tw(px_x, px_y)

    def nokta(p):
        u, v = ays_resimde(p, px_x, px_y)
        return {"x": round(u, 5), "y": round(v, 5), "m": round(1.0 / (tw * max(1e-4, p[1] - AYS_KAM[1])), 5)}

    def kutu_(kod, k):
        """Nesnenin on yuzundeki dikdortgen (merkez x, y, z; en, boy)."""
        return ays_alan(ays_kutu([ays_dunya(kod, (k[0] + sx * k[3] / 2.0, k[1], k[2] + sz * k[4] / 2.0)) for sx in (-1, 1) for sz in (-1, 1)],
                                 px_x, px_y))

    pc, ps = math.cos(PRIZ[2]), math.sin(PRIZ[2])
    dugme = (PRIZ[0] + PRIZ_DUGME[0] * pc - PRIZ_DUGME[1] * ps, PRIZ[1] + PRIZ_DUGME[0] * ps + PRIZ_DUGME[1] * pc, TEZGAH_Z + PRIZ_DUGME[2] + 0.006)
    T = AYS_TABLET
    tablet = [ays_dunya("sehir", tablet_yuzey(sx * T['g'] / 2.0, sz * T['y'] / 2.0)) for sx in (-1, 1) for sz in (-1, 1)]
    # rota: mavi cizginin uc ara kosesi ve varis pininin basi (arayuz sirayla yakar; pin nabiz atar)
    rota = [harita_nokta(a, b) for a, b in AYS_HARITA_ROTA[1:]]
    rota[-1] = (rota[-1][0], rota[-1][1] + 0.0125)
    KL = AYS_KLAVYE
    kx, kz = KL['sutun'] * KL['adim'] / 2.0, KL['satir'] * KL['adim'] / 2.0
    klavye = [ays_dunya("klavye", klavye_yuzey(sx * kx, sz * kz)) for sz in (1, -1) for sx in (-1, 1)]   # sol ust, sag ust, sol alt, sag alt
    return {
        "floresan": ays_alan(ays_kutu([(FL_X - FL_BOY / 2.0 + 0.02, FL_Y, FL_Z - 0.009), (FL_X + FL_BOY / 2.0 - 0.02, FL_Y, FL_Z - 0.035)], px_x, px_y)),
        "kupa": nokta((KUPA_X, KUPA_Y, TEZGAH_Z + KUPA_BOY)),
        "prizDugme": nokta(dugme),
        "sigorta": nokta((SIGORTA[0] + 0.125, -0.12, SIGORTA[3] - 0.115)),
        "kure": nokta(ays_dunya("dil", AYS_KURE)),
        "harita": ays_alan(ays_kutu(tablet, px_x, px_y)),
        "hoparlor": nokta(ays_dunya("ses", AYS_HOPARLOR)),
        "hoparlorOn": nokta(ays_dunya("ses", AYS_HOPARLOR_ON)),
        "monitor": kutu_("ekran", AYS_MONITOR_EKRAN),
        "monitorIsik": nokta(ays_dunya("ekran", AYS_MONITOR_ISIK)),
        "rota": [nokta(ays_dunya("sehir", tablet_yuzey(q[0], q[1]))) for q in rota],
        "objektif": nokta(ays_dunya("grafik", AYS_KAMERA_OBJEKTIF)),
        "objektifKutu": kutu_("grafik", (AYS_KAMERA_OBJEKTIF[0], AYS_KAMERA_OBJEKTIF[1], AYS_KAMERA_OBJEKTIF[2], 2.0 * AYS_KAMERA_OBJEKTIF_R,
                                         2.0 * AYS_KAMERA_OBJEKTIF_R)),
        "kameraIsik": nokta(ays_dunya("grafik", AYS_KAMERA_ISIK)),
        "klavye": ays_alan(ays_kutu(klavye, px_x, px_y)),
        "klavyeKose": [nokta(p) for p in klavye],
        "klavyeSatir": int(KL['satir']),
        "klavyeSutun": int(KL['sutun']),
    }


def yerlesim_veri(px_x, px_y):
    sekmeler = []
    us, vs = [], []
    for i, (kod, cx) in enumerate(AYS_SEKMELER):
        n = ays_kutu(nesne_noktalari(kod, cx), px_x, px_y)
        e = ays_kutu(etiket_noktalari(cx), px_x, px_y)
        v = vurgu_alani_px(cx, px_x, px_y)
        sekmeler.append({"kod": kod, "nesne": ays_alan(n), "etiket": ays_alan(e),
                         "vurgu": ays_alan((v[0] / float(px_x), v[1] / float(px_y), v[2] / float(px_x), v[3] / float(px_y))),
                         "ayrac": ays_alan(ays_kutu(ayrac_noktalari(i), px_x, px_y))})
        us += [n[0], n[2], e[0], e[2]]
        vs += [n[1], n[3], e[1], e[3]]
    dis = ays_kutu(defter_dis_noktalari(), px_x, px_y)
    us += [dis[0], dis[2]]
    vs += [dis[1], dis[3]]
    guvenli = (max(0.0, min(us) - 0.012), max(0.0, min(vs) - 0.02), min(1.0, max(us) + 0.012), min(1.0, max(vs) + 0.015))
    return {
        "aciklama": YERLESIM_ACIKLAMA,
        "surum": YERLESIM_SURUM,
        "genislik": int(px_x),
        "yukseklik": int(px_y),
        "guvenli": ays_alan(guvenli),
        "tahta": ays_alan(ays_kutu(sayfa_noktalari(True), px_x, px_y)),
        "tahtaDis": ays_alan(dis),
        "sayfa": ays_alan(ays_kutu(sayfa_noktalari(False), px_x, px_y)),
        "sekmeler": sekmeler,
        "kamera": {"x": AYS_KAM[0], "y": AYS_KAM[1], "z": AYS_KAM[2], "tw169": AYS_TW169, "ust": round(AYS_A_UST, 5)},
        "canli": ays_canli(px_x, px_y),
    }


def ays_yerlesim_yaz(px_x, px_y):
    yol = os.path.join(CIKTI, "yerlesim.json")
    with open(yol, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(yerlesim_veri(px_x, px_y), fh, indent=2)
        fh.write("\n")
    log("yazildi", yol)


def png_boyu(yol):
    """PNG'nin boyu (genislik, yukseklik) dosya basligindan; okunamazsa None (Blender gerekmez)."""
    try:
        with open(yol, "rb") as fh:
            b = fh.read(24)
        if len(b) < 24 or b[:8] != b"\x89PNG\r\n\x1a\n":
            return None
        w, h = struct.unpack(">II", b[16:24])
        return (int(w), int(h)) if w > 0 and h > 0 else None
    except Exception:
        return None


# ------------------------------------------------------------------ ek malzemeler
def kure_mat():
    """Modern masa kuresi: mat lacivert deniz (ton farki), krem kitalar (keskin kiyi), ince vernik."""
    def kur(nt, b, col):
        v = _koord(nt, (1.0, 1.0, 1.0), rastgele=False)
        kara = _aralik(nt, _gurultu(nt, v, 24.0, 5.0, 0.62, 0.4), 0.525, 0.54, 0.0, 1.0)
        deniz = _karistir(nt, _aralik(nt, _gurultu(nt, v, 9.0, 3.0, 0.5), 0.3, 0.7, 0.0, 1.0), _ton(col, 0.8), _ton(col, 1.15))
        toprak = _karistir(nt, _aralik(nt, _gurultu(nt, v, 60.0, 3.0, 0.6), 0.3, 0.7, 0.0, 1.0), hx('#E6D9B8'), hx('#CDB98A'))
        _bag(nt, _karistir(nt, kara, deniz, toprak), b.inputs["Base Color"])
        _bag(nt, _aralik(nt, kara, 0.0, 1.0, 0.32, 0.55), b.inputs["Roughness"])
    return _mat(('ays_kure_modern',), "Ays_kure", '#1F3F66', 0.35, kur, kaplama=0.25)


# ------------------------------------------------------------------ gercek Dunya dokusu (kure)
def _ays_dokular_klasoru():
    """Repodaki doku klasoru (Tools/Blender/dokular); kok bilinmiyorsa betigin yaninda, o da yoksa OUT_DIR."""
    if _kok:
        return os.path.join(_kok, "Tools", "Blender", "dokular")
    try:
        return os.path.join(os.path.dirname(os.path.abspath(__file__)), "dokular")
    except Exception:
        return os.path.join(OUT_DIR, "dokular")


def _ays_jpg_gecerli(yol):
    """Dosya JPEG mi (imza FF D8 FF, sonda FF D9) ve akla yatkin boyda mi (50 KB - AYS_DUNYA_SINIR)."""
    try:
        boy = os.path.getsize(yol)
        if boy < 50 * 1024 or boy > AYS_DUNYA_SINIR:
            return False
        with open(yol, "rb") as fh:
            bas = fh.read(3)
            fh.seek(max(0, boy - 1024))
            son = fh.read()
        if bas == b"\x89PN":                       # u370b: PNG de kabul (imza 89 50 4E 47, sonda IEND)
            return b"IEND" in son
        return bas == b"\xff\xd8\xff" and b"\xff\xd9" in son
    except Exception:
        return False


def ays_dunya_indir(hedef):
    """u370b: AYS_DUNYA_KAYNAKLAR sirayla denenir; ilk basarili inen dosyanin yolu (jpg ya da png) dondurulur, hicbiri olmazsa None."""
    global AYS_DUNYA_URL, AYS_DUNYA_KAYNAK
    for url, kok in AYS_DUNYA_KAYNAKLAR:
        AYS_DUNYA_URL, AYS_DUNYA_KAYNAK = url, kok
        h = os.path.splitext(hedef)[0] + (".png" if url.lower().endswith(".png") else ".jpg")
        if _ays_dunya_indir_tek(h):
            return h
    return None


def _ays_dunya_indir_tek(hedef):
    """Blue Marble dokusunu YALNIZ AYS_DUNYA_URL'den (https; yonlendirme sonrasi da AYS_DUNYA_KAYNAK altinda) hedef'e indirir.
    Zaman asimi 30 sn (baglanti / okuma), toplam 120 sn; AYS_DUNYA_SINIR'dan buyukse ya da JPEG degilse kabul edilmez. Once
    gecici dosyaya yazar, dogrulayinca yerine koyar. -> basarili mi (hata log'a UYARI olarak; istisna firlatmaz)."""
    import urllib.request
    url = AYS_DUNYA_URL
    gecici = hedef + ".indiriliyor"
    if not url.startswith(AYS_DUNYA_KAYNAK) or not url.startswith("https://"):
        log("UYARI kure: indirme adresi beklenen NASA adresi degil, indirilmedi:", url)
        return False
    try:
        os.makedirs(os.path.dirname(hedef), exist_ok=True)
        log("kure: Dunya dokusu indiriliyor:", url)
        t0 = time.time()
        istek = urllib.request.Request(url, headers={"User-Agent": "KuryeTycoon-Blender/1.0"})
        with urllib.request.urlopen(istek, timeout=30) as yanit:
            son = str(yanit.geturl() if hasattr(yanit, "geturl") else url)
            if not son.startswith(AYS_DUNYA_KAYNAK):
                raise RuntimeError("beklenmeyen yonlendirme: %s" % son)
            uzunluk = yanit.headers.get("Content-Length")
            if uzunluk is not None and int(uzunluk) > AYS_DUNYA_SINIR:
                raise RuntimeError("dosya cok buyuk: %s bayt" % uzunluk)
            parcalar, top = [], 0
            while True:
                p = yanit.read(65536)
                if not p:
                    break
                top += len(p)
                if top > AYS_DUNYA_SINIR:
                    raise RuntimeError("dosya %d MB sinirini asti" % (AYS_DUNYA_SINIR // 1048576))
                if time.time() - t0 > 120.0:
                    raise RuntimeError("indirme 120 sn'den uzun surdu")
                parcalar.append(p)
        veri = b"".join(parcalar)
        png = veri[:4] == b"\x89PNG"
        if len(veri) < 50 * 1024 or (png and b"IEND" not in veri[-1024:]) or \
                (not png and (veri[:3] != b"\xff\xd8\xff" or b"\xff\xd9" not in veri[-1024:])):
            raise RuntimeError("inen dosya JPEG / PNG degil ya da eksik (%d bayt)" % len(veri))
        with open(gecici, "wb") as fh:
            fh.write(veri)
        os.replace(gecici, hedef)
        log("kure: Dunya dokusu indirildi -> %s (%.2f MB, %.1f sn)" % (hedef, len(veri) / 1048576.0, time.time() - t0))
        return True
    except Exception as e:
        log("UYARI kure: Dunya dokusu indirilemedi (%s). Kure eski cizimiyle cizilecek. Elle: %s adresindeki dosyayi %s olarak "
            "kaydet (ya da cfg.json'da \"kure_doku\") ve yeniden uret." % (e, url, hedef))
        try:
            if os.path.exists(gecici):
                os.remove(gecici)
        except Exception:
            pass
        return False


def ays_dunya_yolu():
    """Gercek Dunya dokusunun yolu ya da None (yok ve indirilemedi). Sira: cfg.json > kure_doku, repodaki dokular/dunya_2048.jpg,
    (kure_indir ise) indirme. Bir kez aranir."""
    if 'doku_yol' in AYS_KURE_DURUM:
        return AYS_KURE_DURUM['doku_yol']
    yol = None
    elle = str(AYAR.get('kure_doku') or "").strip()
    if elle:
        if os.path.isfile(elle):
            yol = elle
        else:
            log("UYARI kure: cfg.json > kure_doku bulunamadi:", elle)
    if yol is None:
        hedef = os.path.join(_ays_dokular_klasoru(), AYS_DUNYA_DOSYA)
        hedef_png = os.path.splitext(hedef)[0] + ".png"
        if _ays_jpg_gecerli(hedef):
            yol = hedef
        elif _ays_jpg_gecerli(hedef_png):
            yol = hedef_png
        elif bool(AYAR.get('kure_indir', True)):
            inen = ays_dunya_indir(hedef)
            if inen and _ays_jpg_gecerli(inen):
                yol = inen
        elif not bool(AYAR.get('kure_indir', True)):
            log("UYARI kure: %s yok ve indirme kapali (kure_indir = false): kure eski cizimiyle" % hedef)
    AYS_KURE_DURUM['doku_yol'] = yol
    return yol


def _ays_resim_yukle(yol):
    """Resmi Blender'a yukler (temizlikte silinir: AYS_KURE_DURUM['resimler'])."""
    img = bpy.data.images.load(yol, check_existing=False)
    AYS_KURE_DURUM.setdefault('resimler', []).append(img)
    return img


# Toon dokusunun renkleri (goruntu degeri, sRGB): derin / sig deniz, buz, col, kuru bozkir, cayir, orman, kiyi cizgisi
AYS_KURE_TOON_RENK = {"derin": '#3A70B4', "sig": '#68A8DA', "buz": '#F2F5FA', "col": '#E8D196', "kuru": '#C4A468',
                      "cayir": '#88B758', "orman": '#4E8C46', "kontur": '#232F5C'}


def ays_dunya_toon(img):
    """Toon icin dokunun sinirli renk kademeli hali (OUT_DIR/dunya_toon.png, 1024 x 512): her piksel siniflanir (derin / sig deniz,
    buz, col, kuru, cayir, orman: AYS_KURE_TOON_RENK), siniflar 3 x 3 cogunlukla temizlenir (kum gibi benek kalmasin), kiyilara
    koyu lacivert cizgi (kure_toon_kontur; boylamda donerek: tarih cizgisinde kesilmez). Kitalar yerinde, duz renkli. -> yol"""
    import numpy as np
    w, h = int(img.size[0]), int(img.size[1])
    a = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    a = a.reshape(h, w, 4)[:, :, :3]                               # satirlar alttan yukari (guneyden kuzeye); goruntu degeri
    try:
        if img.is_float:
            a = np.clip(a, 0.0, 1.0) ** (1.0 / 2.2)
    except Exception:
        pass
    # 1024 x 512'ye ortalamayla kucult (2048'lik dokuda 2 x 2 blok); hafif bulaniklik: golgeli rolyef benek yapmasin
    hw, hh = 1024, 512
    if w >= 2 * hw and h >= 2 * hh and w % hw == 0 and h % hh == 0:
        fx, fy = w // hw, h // hh
        a = a.reshape(hh, fy, hw, fx, 3).mean(axis=(1, 3))
    else:
        ys = (np.arange(hh) * h // hh).astype(np.int64)
        xs = (np.arange(hw) * w // hw).astype(np.int64)
        a = a[ys][:, xs]

    def yatay_bulanik(d, r):
        """Boylamda donen kutu bulaniklik (enlemde kenar tekrarlanir)."""
        if r <= 0:
            return d
        t = d.copy()
        for k in range(1, r + 1):
            t += np.roll(d, k, axis=1) + np.roll(d, -k, axis=1)
        t /= (2 * r + 1)
        p = np.pad(t, ((r, r), (0, 0)) + ((0, 0),) * (d.ndim - 2), mode='edge')
        return sum(p[k:k + d.shape[0]] for k in range(2 * r + 1)) / (2 * r + 1)
    a = yatay_bulanik(a, 1)
    r_, g_, b_ = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    l = 0.2126 * r_ + 0.7152 * g_ + 0.0722 * b_
    en, ek = a.max(axis=2), a.min(axis=2)
    doy = np.where(en > 1e-4, (en - ek) / np.maximum(en, 1e-4), 0.0)
    su = (b_ > r_ * 1.25 + 0.02) & (b_ > g_ * 0.92) & (l < 0.55)

    def cogunluk(m, tekrar=2):
        """3 x 3 cogunluk suzgeci (boylamda donerek)."""
        m = m.astype(np.float32)
        for _ in range(tekrar):
            p = np.pad(m, ((1, 1), (0, 0)), mode='edge')
            s = sum(np.roll(p[1 + dy:1 + dy + m.shape[0]], dx, axis=1) for dy in (-1, 0, 1) for dx in (-1, 0, 1))
            m = (s >= 5.0).astype(np.float32)
        return m > 0.5
    su = cogunluk(su)
    kara = ~su
    buz = kara & (l > 0.70) & (doy < 0.20)
    col = kara & ~buz & (r_ > g_ * 1.02) & (l > 0.40)
    kuru = kara & ~buz & ~col & (r_ > g_ * 0.97)
    orman = kara & ~buz & ~col & ~kuru & (l < 0.20)
    sig = su & (l > 0.13)

    def renk(hexs):
        hs = hexs.lstrip('#')
        return np.array([int(hs[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], dtype=np.float32)
    R = {k: renk(v) for k, v in AYS_KURE_TOON_RENK.items()}
    cik = np.empty((hh, hw, 4), dtype=np.float32)
    cik[:, :, 3] = 1.0
    cik[:, :, :3] = R['cayir']
    for ad, m in (("orman", orman), ("kuru", kuru), ("col", col), ("buz", buz), ("derin", su & ~sig), ("sig", sig)):
        cik[m, :3] = R[ad]
    # kiyi cizgisi: karanin r piksel genisletilmisi ile daraltilmisinin farki (cizgi kiyinin iki yanina esit tasar)
    rk = max(0, int(AYAR.get('kure_toon_kontur', 2)))
    if rk > 0:
        def genislet(m, r):
            p = np.pad(m, ((r, r), (0, 0)), mode='edge')
            o = np.zeros_like(m)
            for dy in range(-r, r + 1):
                sat = p[r + dy:r + dy + m.shape[0]]
                for dx in range(-r, r + 1):
                    if dx * dx + dy * dy <= r * r + r:
                        o |= np.roll(sat, dx, axis=1)
            return o
        kiyi = genislet(kara, rk) & genislet(su, rk)
        cik[kiyi, :3] = R['kontur']
    yol = os.path.join(OUT_DIR, "dunya_toon.png")
    _yaz(cik, yol)
    log("kure: toon dokusu yazildi %s (%dx%d; deniz %%%.0f, kiyi cizgisi %d px)" % (yol, hw, hh, 100.0 * float(su.mean()), 2 * rk + 1))
    return yol


def kure_dunya_mat():
    """Gercek Dunya: kurenin yerel koordinatindan (Object; z kutup ekseni, onu -y) esdikdortgen doku (boylam = atan2(x, -y),
    enlem = asin(z / |p|); doku u = boylam / 360 + 0,5, v = enlem / 180 + 0,5). Duz bir UV acilimi yok: dikis ve kutup
    buzusmesi olmaz. Klasik: eski masa kuresi gibi hafif sepya / krem tonlu (kure_sepya), cilali (vernik: kaplama), kitalar net.
    Toon: dokunun sinirli renk kademeli, kiyi cizgili hali (ays_dunya_toon) dogrudan temel renge (toon donusturucusu desenli
    malzemeyi kademeleyerek kullanir). Doku yoksa None (cagiran eski cizime doner)."""
    yol = ays_dunya_yolu()
    if yol is None:
        return None
    img = _ays_resim_yukle(yol)
    w, h = int(img.size[0]), int(img.size[1])
    if w < 256 or h < 128 or abs(w - 2 * h) > 2:
        log("UYARI kure: Dunya dokusu esdikdortgen (2:1) degil (%dx%d): eski cizim" % (w, h))
        return None
    if AYS_TOON:
        try:
            img = _ays_resim_yukle(ays_dunya_toon(img))
        except Exception:
            log("UYARI kure: toon dokusu uretilemedi (ham doku kademelenir)\n" + traceback.format_exc())
    log("kure: Dunya dokusu", img.filepath, "%dx%d" % (int(img.size[0]), int(img.size[1])), "(toon)" if AYS_TOON else "")
    sepya = max(0.0, min(1.0, float(AYAR.get('kure_sepya', 0.08))))

    def kur(nt, b, col):
        tc = _d(nt, "ShaderNodeTexCoord")
        ay = _d(nt, "ShaderNodeSeparateXYZ")
        _bag(nt, tc.outputs["Object"], ay.inputs[0])
        boy = _d(nt, "ShaderNodeVectorMath", operation='LENGTH')
        _bag(nt, tc.outputs["Object"], boy.inputs[0])
        eksi_y = _islem(nt, 'MULTIPLY', ay.outputs["Y"], -1.0)
        lon = _islem(nt, 'ARCTAN2', ay.outputs["X"], eksi_y)                      # atan2(x, -y): onde 0, saga (+x) dogu
        u = _islem(nt, 'ADD', _islem(nt, 'MULTIPLY', lon, 0.5 / math.pi), 0.5)
        sz = _islem(nt, 'MINIMUM', _islem(nt, 'MAXIMUM', _islem(nt, 'DIVIDE', ay.outputs["Z"], _islem(nt, 'MAXIMUM', boy.outputs["Value"], 1e-6)), -1.0), 1.0)
        v = _islem(nt, 'ADD', _islem(nt, 'MULTIPLY', _islem(nt, 'ARCSINE', sz), 1.0 / math.pi), 0.5)
        uv = _d(nt, "ShaderNodeCombineXYZ")
        _bag(nt, u, uv.inputs["X"])
        _bag(nt, v, uv.inputs["Y"])
        t = _d(nt, "ShaderNodeTexImage")
        t.image = img
        for ad, deger in (("interpolation", 'Linear'), ("extension", 'REPEAT'), ("projection", 'FLAT')):
            try:
                setattr(t, ad, deger)
            except Exception:
                pass
        _bag(nt, uv.outputs[0], t.inputs["Vector"])
        if AYS_TOON:
            _bag(nt, t.outputs["Color"], b.inputs["Base Color"])
            return
        # klasik: koyu okyanus biraz acilir (gamma), sicak sepya carpimi ve krem pus (eski kure kagidi); kitalar net kalir
        c = t.outputs["Color"]
        try:
            gm = _d(nt, "ShaderNodeGamma", {"Gamma": 0.82})
            _bag(nt, c, gm.inputs["Color"])
            c = gm.outputs["Color"]
        except Exception:
            pass
        # u370b: okyanuslar gercek kure gibi MAVI okunsun (ilk render'da koyu lacivert doku + sepya kahverengiye donuyordu):
        # mavisi kirmizisindan belirgin fazla olan yerler (deniz) acik okyanus mavisine cekilir; kara ve buz degismez.
        try:
            ayr = _d(nt, "ShaderNodeSeparateColor")
            _bag(nt, c, ayr.inputs[0])
            fark = _islem(nt, 'SUBTRACT', ayr.outputs[2], ayr.outputs[0])
            deniz = _aralik(nt, fark, 0.04, 0.20, 0.0, 0.85)
            c = _karistir(nt, deniz, c, hx('#2E6EA6'))
        except Exception:
            log("UYARI kure: okyanus tonu eklenemedi\n" + traceback.format_exc())
        c = _karistir(nt, sepya, c, (1.0, 0.86, 0.64), 'MULTIPLY')
        c = _karistir(nt, 0.35 * sepya, c, hx('#E9DCB6'))
        _bag(nt, c, b.inputs["Base Color"])
    anahtar = ('ays_kure_dunya', 'toon' if AYS_TOON else 'klasik', yol)
    return _mat(anahtar, "Ays_kure_harita_dunya", '#3C6A9A', 0.36 if not AYS_TOON else 0.6, kur, kaplama=0.0 if AYS_TOON else 0.38)


def ays_kure_cevir(boylam):
    """Kureyi kutup ekseni cevresinde dondurur: boylam (derece, dogu +) kameraya (-y) bakar. Kure yoksa bir sey yapmaz."""
    o = AYS_KURE_DURUM.get('kure')
    if o is not None:
        o.rotation_euler = (0.0, 0.0, -math.radians(float(boylam)))


def _ekran_isisin(nt, b, renk_s, guc):
    """Ekran malzemesi: renk hem yuzey rengi hem isima (ekran karanlikta da okunur)."""
    _bag(nt, renk_s, b.inputs["Base Color"])
    _bsdf_bag(nt, b, renk_s, ("Emission Color", "Emission"))
    set_in(b, ("Emission Strength",), guc)


def monitor_ekran_mat():
    """Monitorun ekrani (yerel x-z duzleminde): sakin, koyu soyut duvar kagidi (gece mavisi zemin, yumusak turkuaz dalga);
    cok hafif isir (ekran gozu almasin: secilince parlamasini arayuz, olculu, ekler)."""
    def kur(nt, b, col):
        v = _koord(nt, (1.0, 1.0, 1.0), don=(math.pi / 2, 0.0, 0.0), rastgele=False)
        a = _aralik(nt, _gurultu(nt, v, 4.0, 2.0, 0.45, 1.6), 0.30, 0.70, 0.0, 1.0)
        c = _aralik(nt, _gurultu(nt, v, 6.0, 1.0, 0.4, 2.2), 0.52, 0.76, 0.0, 0.7)
        renk_s = _karistir(nt, a, hx('#0F1A3A'), hx('#1F3F7A'))
        renk_s = _karistir(nt, c, renk_s, hx('#2A8F9E'))
        _ekran_isisin(nt, b, renk_s, 0.42)
    return _mat(('ays_monitor_ekran',), "Ays_monitor_ekran", '#1A2F66', 0.10, kur, kaplama=0.3)


# ------------------------------------------------------------------ oda: ayni garajin duvari
def atolye_oda_ciz():
    """Beton zemin, sivali arka duvar (yesil yagli boya kusak, cizgi, supurgelik: ana menu garajindaki duvar_kusagi), yan
    duvarlar, tavan ve kameranin arkasindaki duvar (isik sizmasin, yansima olsun); arka duvarda z 2.52'de elektrik borusu,
    kelepceleri ve tezgahin ustunde bir priz."""
    bt, sv = beton(), siva()
    kutu(-6.7, 6.7, -8.2, 0.3, -0.25, 0.0, bt, bevel=0.0)
    kutu(-6.5, 6.5, 0.0, 0.3, 0.0, 3.2, sv, bevel=0.0)
    kutu(-6.7, -6.5, -8.2, 0.3, 0.0, 3.2, sv, bevel=0.0)
    kutu(6.5, 6.7, -8.2, 0.3, 0.0, 3.2, sv, bevel=0.0)
    kutu(-6.7, 6.7, -8.2, 0.3, 3.0, 3.2, siva('#D6D0C4', 0.5), bevel=0.0)
    kutu(-6.7, 6.7, -8.2, -8.0, 0.0, 3.2, sv, bevel=0.0)
    duvar_kusagi(-6.5, 6.5, 0.0, 0.0, 'x')
    gal = metal('#9A9DA1', 0.45)
    kel_m = metal('#6E7176', 0.4)
    boru((-6.5, -0.03, 2.52), (6.5, -0.03, 2.52), 0.011, gal, segs=16)
    for i in range(13):
        x = -5.4 + i * 0.9
        yol_boru([(x, -0.002, 2.495), (x, -0.036, 2.50), (x, -0.043, 2.52), (x, -0.036, 2.54), (x, -0.002, 2.545)], 0.006, gal,
                 segs=6, yassi=0.35, ad="Kelepce")
        cyl(0.004, 0.003, kel_m, (x, -0.004, 2.553), axis='Y', bevel=0.0008, segs=8)
    # buat (borunun ustunde, solda) ve tezgahin ustundeki priz (kablosu coklu prize iner: tezgah_ustu_ciz)
    kutu(-0.66, -0.56, -0.05, 0.0, 2.47, 2.57, plastik('#D8D4CA', 0.5), bevel=0.006)
    kutu(DUVAR_PRIZI_X - 0.045, DUVAR_PRIZI_X + 0.045, -0.016, 0.0, 1.04, 1.13, plastik('#E4E0D6', 0.45), bevel=0.005)


# ------------------------------------------------------------------ ayar defteri (ayar icerigi sayfasina yazilir)
def kursun_kalem(p_arka, p_uc, renk='#E2B21E', r=0.0042):
    """Kursun kalem p_arka'dan (silgili uc) p_uc'a (sivri uc): silgi, metal bilezik, alti kose govde, acilmis ahsap, grafit."""
    boru(p_arka, ara(p_arka, p_uc, 0.05), r * 0.95, plastik('#D98A8A', 0.7), segs=10)
    boru(ara(p_arka, p_uc, 0.05), ara(p_arka, p_uc, 0.11), r * 1.06, metal('#B9BCC0', 0.30, 0.6), segs=10)
    boru(ara(p_arka, p_uc, 0.11), ara(p_arka, p_uc, 0.86), r, plastik(renk, 0.4, 0.2), segs=6)
    boru(ara(p_arka, p_uc, 0.86), ara(p_arka, p_uc, 0.97), r, duz('#D9B88A', 0.7), segs=6, r2=r * 0.28)
    boru(ara(p_arka, p_uc, 0.97), p_uc, r * 0.28, duz('#2A2A2E', 0.5), segs=6, r2=0.0003)


def defter_ciz():
    """Ayar defteri: duvardaki ahsap rafa oturan, duvara yasli, ustten halkali yatay dosya. Arkadan one: vinil arka kapak,
    arkadaki sayfalar (alt kenarlari kat kat gorunur), renkli ayraclar (sag kenardan tasar), en ustte DUZ kagit sayfa (yazi
    alani bos: arayuz yazar; yeri yerlesim.json > tahta). Ustte mekanizma sirti ve sayfayi delip gecen halkalar, sag alt
    kosede kahve halkasi, solda ipe bagli kalem, rafta kursun kalem ve silgi. Sayfa kameraya paralel: resimde duz dikdortgen."""
    D, K = DEFTER, KAPAK
    # raf (eski tebesir rafinin yerinde): tabla, ondeki alcak kenar, altinda iki konsol
    cy_ = ahsap('#5A3A1E', '#9A6A3A', 0.55, 'X', 12.0, 0.12, 0.7)
    kutu(-1.06, 1.06, -0.10, -0.004, RAF_Z - 0.012, RAF_Z + 0.004, cy_, bevel=0.003, seg=2)
    kutu(-1.06, 1.06, -0.104, -0.096, RAF_Z - 0.012, RAF_Z + 0.016, cy_, bevel=0.003, seg=2)
    for x in (-0.80, 0.80):
        kutu(x - 0.012, x + 0.012, -0.075, -0.004, RAF_Z - 0.050, RAF_Z - 0.012, metal('#6E7176', 0.42), bevel=0.002, seg=2)
    # arka kapak (petrol mavisi vinil) ve arkadaki sayfalar: arkadaki daha asagi iner, hafif saga sola kayik
    kutu(K['x0'], K['x1'], KAPAK_Y, -0.003, K['z0'], K['z1'], plastik('#2F4B52', 0.55), bevel=0.003, seg=2)
    for j, (renk, dx) in enumerate((('#E2DAC6', 0.004), ('#EDE6D5', -0.003), ('#E6DFCC', 0.002))):
        kutu(D['x0'] + dx, D['x1'] + dx, KAPAK_Y - 0.003 * (j + 1), KAPAK_Y - 0.003 * j, D['z0'] - 0.011 * (3 - j), D['z1'],
             kagit(renk), bevel=0.0)
    # ayraclar: sag kenardan tasan renkli tirnaklar (yukaridan asagi: dil, sehir, ses, ekran, grafik, klavye); koseleri pahli
    w, c = AYRAC_CIKINTI + 0.015, 0.012
    for i, (kod, cx) in enumerate(AYS_SEKMELER):
        z0, z1 = ayrac_z(i)
        h = (z1 - z0) / 2.0
        pts = [(0.0, -h), (w - c, -h), (w, -h + c), (w, h - c), (w - c, h), (0.0, h)]
        prism(pts, 0.0013, plastik(AYRAC_RENK[kod], 0.5), loc=(D['x1'] - 0.015, AYRAC_Y + 0.00065, (z0 + z1) / 2.0), bevel=0.0)
    # en ustteki sayfa: DUZ kagit ("Kayitli oyunlar" klips panolarindaki kagitla ayni malzeme)
    kutu(D['x0'], D['x1'], DEFTER_Y, DEFTER_Y + 0.0008, D['z0'], D['z1'], kagit('#F4EFE3'), bevel=0.0)
    # kahve halkasi (sag alt kose): soluk ic leke, koyu dis halka, yaninda ikinci soluk yay; kagidin yuzunde 0.3-0.6 mm
    kx, kz = D['x1'] - 0.19, D['z0'] + 0.15
    cyl(0.055, 0.0002, duz('#EADFC6', 0.85), (kx, DEFTER_Y - 0.0003, kz), axis='Y', bevel=0.0, segs=40)
    torus(0.055, 0.0030, duz('#C9AE84', 0.8), (kx, DEFTER_Y - 0.0005, kz), axis='Y', seg=56, rseg=6, rz=0.0002)
    torus(0.052, 0.0012, duz('#D9C6A2', 0.8), (kx + 0.028, DEFTER_Y - 0.0004, kz - 0.013), axis='Y', seg=56, rseg=6, rz=0.0002)
    # mekanizma sirti (kapagin ustunde, sayfanin ust kenarinin hemen ustu), iki percin, halkalar ve sayfadaki delikleri
    krom = metal('#C6CACF', 0.25, 0.4)
    kutu(D['x0'] + 0.06, D['x1'] - 0.06, KAPAK_Y - 0.005, KAPAK_Y, D['z1'] + 0.006, D['z1'] + 0.040, krom, bevel=0.0015, seg=2)
    for x in (D['x0'] + 0.09, D['x1'] - 0.09):
        cyl(0.006, 0.003, metal('#8E9196', 0.4, 0.9), (x, KAPAK_Y - 0.006, D['z1'] + 0.023), axis='Y', bevel=0.0008, segs=12)
    hz = D['z1'] - HALKA_INIS
    for i in range(HALKA_SAYI):
        x = D['x0'] + 0.17 + i * (D['x1'] - D['x0'] - 0.34) / float(HALKA_SAYI - 1)
        torus(HALKA_R, 0.0045, krom, (x, -0.020, hz), axis='X', seg=40, rseg=10)
        cyl(0.0085, 0.0004, duz('#15120F', 0.9), (x, DEFTER_Y - 0.0002, hz - HALKA_R), axis='Y', bevel=0.0, segs=20)
    # ipe bagli kalem: kapagin sol ust kosesindeki halka vidadan sarkar (kapakla sol alet panosunun arasinda)
    torus(0.006, 0.0012, metal('#8E9196', 0.4), (K['x0'] + 0.002, KAPAK_Y - 0.004, K['z1'] - 0.058), axis='Y', seg=20, rseg=6)
    yol_boru(egri([(K['x0'] + 0.002, KAPAK_Y - 0.004, K['z1'] - 0.062), (IP_KALEM_X + 0.014, -0.020, 2.20),
                   (IP_KALEM_X + 0.001, -0.027, 1.95), (IP_KALEM_X, -0.028, 1.862)], 8), 0.0011, duz('#D8CFB8', 0.8), segs=6, ad="Kalem_ipi")
    kursun_kalem((IP_KALEM_X, -0.028, 1.862), (IP_KALEM_X + 0.004, -0.028, 1.672), '#B3261E')
    # rafta: sari kursun kalem ve silgi
    kursun_kalem((0.50, -0.060, RAF_Z + 0.0082), (0.69, -0.052, RAF_Z + 0.0082), '#E2B21E')
    box((0.05, 0.022, 0.012), plastik('#E8E2D6', 0.6), (-0.72, -0.058, RAF_Z + 0.010), rot=(0, 0, 0.12), bevel=0.003, seg=2)


# ------------------------------------------------------------------ tezgah, cekmeceler, etiket levhalari
def tezgah_ciz():
    """Ahsap tezgah: uc kalasli kalin tabla, on alinlik, her sekme nesnesinin altinda bir cekmece; cekmecenin onunde pirinc
    cerceveli koyu etiket levhasi (arayuz sekme dugmesini ustune koyar) ve altinda pirinc kulp; iki ucta ve ortada ayaklar."""
    ust = ahsap('#5A3A1E', '#A87A48', 0.55, 'X', 9.0, 0.08, 0.9)
    govde = ahsap('#3E2A18', '#7A5632', 0.6, 'X', 10.0, 0.05, 0.8)
    cek = ahsap('#4A321C', '#8A6238', 0.55, 'X', 11.0, 0.10, 0.7)
    for ya, yb in ((TEZGAH_ON, -0.47), (-0.468, -0.238), (-0.236, -0.006)):
        kutu(-TEZGAH_X, TEZGAH_X, ya, yb, TEZGAH_Z - 0.045, TEZGAH_Z, ust, bevel=0.004, seg=2)
    kutu(-TEZGAH_X, TEZGAH_X, -0.684, -0.66, 0.58, TEZGAH_Z - 0.045, govde, bevel=0.003, seg=2)
    for x in (-2.9, -1.45, 0.0, 1.45, 2.9):
        kutu(x - 0.045, x + 0.045, -0.655, -0.565, 0.0, TEZGAH_Z - 0.045, govde, bevel=0.004, seg=2)
        kutu(x - 0.045, x + 0.045, -0.10, -0.01, 0.0, TEZGAH_Z - 0.045, govde, bevel=0.004, seg=2)
    pir = metal('#B9A56A', 0.35, 0.8)
    levha = plastik('#1E2422', 0.45, 0.2)
    zc = (ETIKET_Z0 + ETIKET_Z1) / 2.0
    for kod, cx in AYS_SEKMELER:
        kutu(cx - CEKMECE_YARI_EN, cx + CEKMECE_YARI_EN, -0.695, -0.684, 0.60, 0.85, cek, bevel=0.004, seg=2)
        kutu(cx - ETIKET_YARI_EN, cx + ETIKET_YARI_EN, ETIKET_Y, -0.695, ETIKET_Z0, ETIKET_Z1, levha, bevel=0.0)
        c = 0.008                                                      # pirinc cerceve (levhanin cevresinde, biraz onde)
        kutu(cx - ETIKET_YARI_EN - c, cx + ETIKET_YARI_EN + c, -0.702, -0.695, ETIKET_Z1, ETIKET_Z1 + c, pir, bevel=0.0015, seg=2)
        kutu(cx - ETIKET_YARI_EN - c, cx + ETIKET_YARI_EN + c, -0.702, -0.695, ETIKET_Z0 - c, ETIKET_Z0, pir, bevel=0.0015, seg=2)
        kutu(cx - ETIKET_YARI_EN - c, cx - ETIKET_YARI_EN, -0.702, -0.695, ETIKET_Z0, ETIKET_Z1, pir, bevel=0.0015, seg=2)
        kutu(cx + ETIKET_YARI_EN, cx + ETIKET_YARI_EN + c, -0.702, -0.695, ETIKET_Z0, ETIKET_Z1, pir, bevel=0.0015, seg=2)
        for s in (-1, 1):
            cyl(0.0035, 0.003, pir, (cx + s * (ETIKET_YARI_EN + c + 0.012), -0.6965, zc), axis='Y', bevel=0.0005, segs=10)
        cyl(0.011, 0.10, pir, (cx, -0.706, 0.685), axis='X', bevel=0.003, segs=16)                               # kulp
        for s in (-1, 1):
            cyl(0.006, 0.014, pir, (cx + s * 0.04, -0.700, 0.685), axis='Y', bevel=0.001, segs=10)


# ------------------------------------------------------------------ sekme nesneleri (yerel koordinat: tezgahin ustu z = 0)
# Modern masa nesneleri; her biri NESNE kutusuna sigar (x -+0.17, y -+0.14, z 0..0.27; monitor daha buyuk: NESNE_KUTU; fare
# ve altligi klavyenin kutusunun saginda, klavye ile mengenenin arasinda, kolinin onunde). Arayuzun tutundugu yerler ustteki
# AYS_ sabitlerinden (ays_canli ayni sabitleri kullanir).
def dil_karti(x, y, renk, rz, nokta=3):
    """Dil karti: kucuk ahsap ayakta, hafif arkaya yatik renkli kart; ustunde beyaz konusma balonu ve noktalar (yazi yok:
    dile bagli metin resme gomulmez)."""
    kok_ac_alt("Ays_dil_karti", (x, y, 0.0), (0, 0, rz))
    try:
        e = -0.14
        rot = (e, 0, 0)
        n = (0.0, -math.cos(e), -math.sin(e))
        box((0.072, 0.022, 0.008), ahsap('#4A2E18', '#9A6A3A', 0.4, 'X', 14.0, 0.3, 0.3), (0, 0, 0.004), bevel=0.002, seg=2)
        c = (0.0, 0.001, 0.030)
        box((0.064, 0.0014, 0.046), plastik(renk, 0.45, 0.2), c, rot=rot, bevel=0.0)

        def on(dx, dz, d):
            return (c[0] + dx, c[1] + n[1] * d - math.sin(e) * dz, c[2] + n[2] * d + math.cos(e) * dz)
        beyaz = plastik('#F4F1EA', 0.5)
        prism(yuvarlak_dikdortgen(0.038, 0.022, 0.008, 6), 0.0006, beyaz, on(0.0, 0.004, 0.0010), rot=rot, bevel=0.0)
        prism([(-0.008, -0.006), (0.000, -0.006), (-0.010, -0.014)], 0.0006, beyaz, on(0.0, 0.004, 0.0010), rot=rot, bevel=0.0)
        for i in range(nokta):
            cyl(0.0022, 0.0006, plastik(renk, 0.45), on((i - (nokta - 1) / 2.0) * 0.009, 0.004, 0.0016), rot=rot, axis='Y', bevel=0.0, segs=12)
    finally:
        kok_kapat_ust()


def kure_ciz():
    """Dil: modern masa kuresi (ceviz taban, fircalanmis celik meridyen yayi, AYS_KURE_EGIM derece egik kure) ve iki yaninda birer
    dil karti (konusma balonlu). Kurenin yuzu GERCEK Dunya (NASA Blue Marble dokusu: kure_dunya_mat); doku yoksa eski cizim
    (kure_mat). Kure iki kokte: egim koku (yerel y ekseninde AYS_KURE_EGIM derece; kuzey kutbu yayin pimine bakar) ve icinde
    kendi ekseni (yerel z = kutup ekseni) cevresinde donen kure: ays_kure_cevir(boylam) onune gelecek boylami ayarlar (canli
    kure kareleri; sahne.png'de AYS_KURE_BOYLAM)."""
    cel = aluminyum('#C9CCD0', 0.30)
    lathe([(0.0, 0.016), (0.052, 0.016), (0.058, 0.011), (0.058, 0.0), (0.0, 0.0)], ahsap('#4A2E18', '#9A6A3A', 0.4, 'X', 14.0, 0.3, 0.3),
          (0, 0, 0), sub=1, segs=40)
    cz, R, egim = AYS_KURE[2], 0.095, math.radians(AYS_KURE_EGIM)
    a0, a1 = math.pi / 2 - egim - 0.10, 3 * math.pi / 2 - egim + 0.10
    yay = [(R * math.cos(a0 + (a1 - a0) * i / 28.0), 0.0, cz + R * math.sin(a0 + (a1 - a0) * i / 28.0)) for i in range(29)]
    yol_boru(yay, 0.0035, cel, segs=8, ad="Kure_yay", yassi=2.0)
    boru((0.0, 0.0, 0.012), yay[-1], 0.0055, cel, segs=12)
    ex = (math.sin(egim), 0.0, math.cos(egim))
    for s in (-1, 1):
        boru((s * ex[0] * 0.083, 0.0, cz + s * ex[2] * 0.083), (s * ex[0] * 0.097, 0.0, cz + s * ex[2] * 0.097), 0.003, cel, segs=8)
    mat = None
    try:
        mat = kure_dunya_mat()
    except Exception:
        log("UYARI kure: Dunya malzemesi kurulamadi (eski cizim)\n" + traceback.format_exc())
    AYS_KURE_DURUM['gercek'] = mat is not None
    kok_ac_alt("Ays_kure_eksen", (0.0, 0.0, cz), (0.0, egim, 0.0))
    try:
        AYS_KURE_DURUM['kure'] = sph(AYS_KURE_R, mat if mat is not None else kure_mat(), (0, 0, 0), name="Ays_kure_yuzu")
    finally:
        kok_kapat_ust()
    ays_kure_cevir(AYS_KURE_BOYLAM)
    dil_karti(-0.122, -0.085, '#2F8C8A', 0.28, 3)
    dil_karti(0.124, -0.075, '#E2674A', -0.32, 2)


def tablet_ciz():
    """Sehir: standinda arkaya yatik duran tablet; ekraninda harita uygulamasi. Harita DUZ GEOMETRI (ince, isiyan katmanlar;
    doku degil: bu olcekte keskin kalir): acik gri yapi adalari, bina izleri ve golgeleri, beyaz ara sokaklar (duzensiz
    aralikli, hafif donuk izgara), sari ana caddeler ve capraz bulvar, yesil parklar, kivrilan mavi nehir ve ustunde kopruler,
    mavi rota cizgisi, baslangic noktasi ve kirmizi varis pini, ilgi noktalari; ustte arama cubugu, sagda konum ve
    yakinlastirma dugmeleri, altta rota karti (hepsi yazisiz: dile bagli metin resme gomulmez). Tablet: ince cerceve, kamera
    noktasi, ust kenarda tuslar; stand: taban, on dudak, kaucuk yastik, menteseli arka destek. Onunde kalem. Arayuz rota
    noktalarini ve pinin nabzini ekranin ustune cizer (yerlesim.json > canli.harita, rota)."""
    T = AYS_TABLET
    c, e, kal = T['merkez'], T['egim'], T['kal']
    G, Yb = T['g'], T['y']
    rot = (-e, 0, 0)
    u, n = (0.0, math.sin(e), math.cos(e)), (0.0, -math.cos(e), math.sin(e))

    def p(dx, du, dn):
        return (c[0] + dx, c[1] + u[1] * du + n[1] * dn, c[2] + u[2] * du + n[2] * dn)
    al = aluminyum('#6A6D72', 0.34)
    prism(yuvarlak_dikdortgen(G + 0.014, Yb + 0.014, 0.011), kal, al, p(0, 0, 0), rot=rot, bevel=0.0015, seg=2, name="Tablet")
    for dx, en in ((0.085, 0.020), (0.112, 0.010)):
        box((en, 0.0030, 0.0020), al, p(dx, Yb / 2.0 + 0.0075, 0.0), rot=rot, bevel=0.0006, seg=2, name="Tablet_tus")
    # ---- ekran: kendi kokunde (yerel x saga, z ekranda yukari, -y izleyiciye; katmanlar 0.05 mm arayla ust uste)
    kok_ac_alt("Ays_tablet_ekran", p(0, 0, kal / 2.0 + AYS_TABLET_ON - 0.0007), rot)
    try:
        hx_, hz_ = G / 2.0, Yb / 2.0
        kat = [0]

        def yk():
            kat[0] += 1
            return -0.00005 * kat[0]

        def em(renk, guc=0.5):
            return M(renk, 0.4, 0.0, guc)

        def serit(pts, w):
            """Yol boyunca w genisliginde serit cokgeni; koselerde gonye birlesim (genislik koseyi donerken daralmaz)."""
            def dik(a, b):
                dx, dz = b[0] - a[0], b[1] - a[1]
                l = math.hypot(dx, dz) or 1.0
                return (-dz / l, dx / l)
            sol, sag = [], []
            for i, (x, z) in enumerate(pts):
                n1 = dik(pts[i - 1], pts[i]) if i > 0 else dik(pts[0], pts[1])
                n2 = dik(pts[i], pts[i + 1]) if i < len(pts) - 1 else n1
                mx, mz = n1[0] + n2[0], n1[1] + n2[1]
                l = math.hypot(mx, mz) or 1.0
                mx, mz = mx / l, mz / l
                k = w / 2.0 / max(0.5, mx * n1[0] + mz * n1[1])
                sol.append((x + mx * k, z + mz * k))
                sag.append((x - mx * k, z - mz * k))
            return sol + sag[::-1]

        def kirp(p0, p1, pay=0.002):
            """Dogru parcasini ekran dikdortgenine (pay kadar tasarak; cerceve orter) kirpar; disindaysa None."""
            t0, t1 = 0.0, 1.0
            dx, dz = p1[0] - p0[0], p1[1] - p0[1]
            for pp, q in ((-dx, p0[0] + hx_ + pay), (dx, hx_ + pay - p0[0]), (-dz, p0[1] + hz_ + pay), (dz, hz_ + pay - p0[1])):
                if abs(pp) < 1e-12:
                    if q < 0:
                        return None
                    continue
                r = q / pp
                if pp < 0:
                    t0 = max(t0, r)
                else:
                    t1 = min(t1, r)
            if t0 >= t1:
                return None
            return (p0[0] + dx * t0, p0[1] + dz * t0), (p0[0] + dx * t1, p0[1] + dz * t1)

        def cizgi_kutu(p0, p1, w, y):
            k = kirp(p0, p1)
            if k is None:
                return None
            (x0, z0), (x1, z1) = k
            return (((x0 + x1) / 2.0, y, (z0 + z1) / 2.0), (math.hypot(x1 - x0, z1 - z0), 0.00004, w), (0, -math.atan2(z1 - z0, x1 - x0), 0))

        def egri2(noktalar, n=10):
            return [(q[0], q[2]) for q in egri([(a, 0.0, b) for a, b in noktalar], n)]
        S, Tt = AYS_HARITA_SOKAK
        # zemin (yapi adalari)
        box((G + 0.004, 0.00004, Yb + 0.004), em('#E4E6EA'), (0, 0, 0), bevel=0.0, name="Harita_zemin")
        # parklar: iki ada parki ve nehir kiyisinda buyuk park
        y = yk()
        yesil = em('#BCE3B0')
        for (i, j) in ((1, 8), (5, 2), (6, 9)):
            a0, a1, b0, b1 = Tt[j] + 0.0013, Tt[j + 1] - 0.0013, S[i] + 0.0013, S[i + 1] - 0.0013
            prism([harita_nokta(a0, b0), harita_nokta(a1, b0), harita_nokta(a1, b1), harita_nokta(a0, b1)], 0.00004, yesil, (0, y, 0), bevel=0.0, name="Harita_park")
        prism(egri2([(-0.020, -0.024), (0.012, -0.016), (0.034, -0.030), (0.054, -0.046), (0.046, -0.068), (0.012, -0.070), (-0.012, -0.050), (-0.020, -0.024)], 6)[:-1],
              0.00004, yesil, (0, y, 0), bevel=0.0, name="Harita_park")
        # bina izleri ve golgeleri (adalarin icinde)
        golge, bina = [], []
        for i in range(len(S) - 1):
            for j in range(len(Tt) - 1):
                if (i, j) in ((1, 8), (5, 2), (6, 9)):
                    continue
                for k in range(2):
                    if _rs(i * 13 + k, j, 21) < 0.30:
                        continue
                    da, db = Tt[j + 1] - Tt[j] - 0.0036, S[i + 1] - S[i] - 0.0036
                    ga, gb = da * (0.30 + 0.25 * _rs(i, j, 22 + k)), db * (0.45 + 0.4 * _rs(i, j, 24 + k))
                    ca = Tt[j] + 0.0018 + ga / 2.0 + (da - ga) * (k * 0.5 + 0.45 * _rs(i, j, 26 + k))
                    cb = S[i] + 0.0018 + gb / 2.0 + (db - gb) * _rs(i, j, 28 + k)
                    mx, mz = harita_nokta(ca, cb)
                    if abs(mx) > hx_ - 0.004 or abs(mz) > hz_ - 0.004:
                        continue
                    aci = (0, -math.radians(AYS_HARITA_ACI), 0)
                    golge.append(((mx + 0.0008, 0.0, mz - 0.0008), (ga, 0.00004, gb), aci))
                    bina.append(((mx, 0.0, mz), (ga, 0.00004, gb), aci))
        y = yk()
        kutular([(((q[0][0], y, q[0][2])), q[1], q[2]) for q in golge], em('#B4B9C1'), ad="Harita_golge", bevel=0.0)
        y = yk()
        kutular([(((q[0][0], y, q[0][2])), q[1], q[2]) for q in bina], em('#D2D6DC'), ad="Harita_bina", bevel=0.0)
        # ara sokaklar (beyaz), sonra nehir, sonra ana caddeler ve kopruler
        y = yk()
        sokak = []
        for i, b in enumerate(S):
            if i not in AYS_HARITA_CADDE[0]:
                sokak.append(cizgi_kutu(harita_nokta(-0.4, b), harita_nokta(0.4, b), 0.0026 if i % 3 else 0.0034, y))
        for j, a in enumerate(Tt):
            if j not in AYS_HARITA_CADDE[1]:
                sokak.append(cizgi_kutu(harita_nokta(a, -0.4), harita_nokta(a, 0.4), 0.0026 if j % 2 else 0.0032, y))
        kutular([q for q in sokak if q], em('#FFFFFF'), ad="Harita_sokak", bevel=0.0)
        # nehir: iki ucu ekran kenarina DIK biter (yatay kisa parca): serit uclari cerceveden tasmaz
        nehir = [(-hx_ - 0.003, 0.022)] + egri2([(-hx_ + 0.006, 0.022), (-0.100, 0.016), (-0.055, 0.026), (-0.008, 0.000), (0.030, -0.036),
                                                  (0.078, -0.050), (hx_ - 0.006, -0.078)], 10) + [(hx_ + 0.003, -0.078)]
        y = yk()
        prism(serit(nehir, 0.0185), 0.00004, em('#F2F3F5'), (0, y, 0), bevel=0.0, name="Harita_kiyi")
        y = yk()
        prism(serit(nehir, 0.0150), 0.00004, em('#8FC6F2'), (0, y, 0), bevel=0.0, name="Harita_nehir")
        y = yk()
        sari = em('#F7D774')
        cadde, kopru = [], []
        hatlar = [(harita_nokta(-0.4, S[i]), harita_nokta(0.4, S[i])) for i in AYS_HARITA_CADDE[0]] + \
                 [(harita_nokta(Tt[j], -0.4), harita_nokta(Tt[j], 0.4)) for j in AYS_HARITA_CADDE[1]] + [((-0.20, -0.118), (0.20, 0.112))]
        for p0, p1 in hatlar:
            cadde.append(cizgi_kutu(p0, p1, 0.0054, y))
            # kopru: caddenin nehri kestigi yer (nehir eksenine en yakin nokta), nehrin ustunde
            dx, dz = p1[0] - p0[0], p1[1] - p0[1]
            l = math.hypot(dx, dz)
            en_iyi = min(nehir, key=lambda q: abs((q[0] - p0[0]) * dz - (q[1] - p0[1]) * dx) / l)
            if abs(en_iyi[0]) < hx_ - 0.012 and abs(en_iyi[1]) < hz_ - 0.012:
                tt = ((en_iyi[0] - p0[0]) * dx + (en_iyi[1] - p0[1]) * dz) / (l * l)
                m = (p0[0] + dx * tt, p0[1] + dz * tt)
                kopru.append((m, (dx / l, dz / l)))
        kutular([q for q in cadde if q], sari, ad="Harita_cadde", bevel=0.0)
        y = yk()
        y2 = yk()
        kl, kc = [], []
        for m, d in kopru:
            aci = (0, -math.atan2(d[1], d[0]), 0)
            kl.append(((m[0], y, m[1]), (0.027, 0.00004, 0.0078), aci))
            kc.append(((m[0], y2, m[1]), (0.029, 0.00004, 0.0054), aci))
        if kl:
            kutular(kl, em('#9AA0A8'), ad="Harita_kopru_kenar", bevel=0.0)
            kutular(kc, sari, ad="Harita_kopru", bevel=0.0)
        # rota: beyaz kenarli mavi cizgi, baslangic noktasi (haleli mavi nokta), varis pini
        rota = [harita_nokta(a, b) for a, b in AYS_HARITA_ROTA]
        y = yk()
        prism(serit(rota, 0.0062), 0.00004, em('#FFFFFF'), (0, y, 0), bevel=0.0, name="Harita_rota_kenar")
        y = yk()
        prism(serit(rota, 0.0040), 0.00004, em('#2F7BF2', 0.7), (0, y, 0), bevel=0.0, name="Harita_rota")
        y = yk()
        cyl(0.0105, 0.00004, em('#BBD6FA'), (rota[0][0], y, rota[0][1]), axis='Y', bevel=0.0, segs=28)
        y = yk()
        cyl(0.0052, 0.00004, em('#FFFFFF'), (rota[0][0], y, rota[0][1]), axis='Y', bevel=0.0, segs=20)
        for k, (ia, ib, renk) in enumerate(((-0.118, 0.066, '#F29A2E'), (0.100, -0.030, '#2FA88A'), (0.020, 0.074, '#8A5AD0'), (-0.052, -0.070, '#F29A2E'))):
            mx, mz = harita_nokta(ia, ib)
            cyl(0.0034, 0.00004, em(renk, 0.6), (mx, y, mz), axis='Y', bevel=0.0, segs=14, name="Harita_ilgi")
        y = yk()
        cyl(0.0038, 0.00004, em('#2F7BF2', 0.7), (rota[0][0], y, rota[0][1]), axis='Y', bevel=0.0, segs=20)
        vx, vz = rota[-1]
        pin = [(0.0070 * math.cos(math.radians(a)), 0.0125 + 0.0070 * math.sin(math.radians(a))) for a in range(-30, 211, 20)] + [(0.0, 0.0)]
        prism(pin, 0.00004, em('#E5392B', 0.7), (vx, y, vz), bevel=0.0, name="Harita_pin")
        y = yk()
        cyl(0.0027, 0.00004, em('#FFFFFF'), (vx, y, vz + 0.0125), axis='Y', bevel=0.0, segs=14)
        # arayuz: arama cubugu (golgeli), buyutec, yer tutucu cizgi, profil; konum ve yakinlastirma dugmeleri; rota karti
        beyaz, gri, koyu_gri = em('#FFFFFF'), em('#C3C7CE'), em('#7C828C')
        ya, yb, yc = yk(), yk(), yk()

        def kart(cx, cz, w, h, r):
            prism(yuvarlak_dikdortgen(w + 0.0016, h + 0.0016, r + 0.0008, 5), 0.00004, em('#AEB3BB'), (cx + 0.0005, ya, cz - 0.0007), bevel=0.0, name="Harita_ui_golge")
            prism(yuvarlak_dikdortgen(w, h, r, 5), 0.00004, beyaz, (cx, yb, cz), bevel=0.0, name="Harita_ui")
        kart(-0.050, hz_ - 0.0145, 0.150, 0.0155, 0.0075)
        n_ = 16
        ring_prism([(0.0036 * math.cos(2 * math.pi * i / n_), 0.0036 * math.sin(2 * math.pi * i / n_)) for i in range(n_)],
                   [(0.0024 * math.cos(2 * math.pi * i / n_), 0.0024 * math.sin(2 * math.pi * i / n_)) for i in range(n_)],
                   0.00004, koyu_gri, (-0.115, yc, hz_ - 0.0140), bevel=0.0, name="Harita_buyutec")
        box((0.0042, 0.00004, 0.0012), koyu_gri, (-0.1113, yc, hz_ - 0.0178), rot=(0, 0.785, 0), bevel=0.0)
        prism(yuvarlak_dikdortgen(0.058, 0.0036, 0.0018, 3), 0.00004, gri, (-0.074, yc, hz_ - 0.0145), bevel=0.0)
        cyl(0.0052, 0.00004, em('#2FA88A', 0.6), (0.0155, yc, hz_ - 0.0145), axis='Y', bevel=0.0, segs=18)
        for k, cz in enumerate((-hz_ + 0.034, -hz_ + 0.0155)):
            kart(hx_ - 0.0145, cz, 0.0165, 0.0165, 0.004)
            box((0.0085, 0.00004, 0.0017), koyu_gri, (hx_ - 0.0145, yc, cz), bevel=0.0)
            if k == 0:
                box((0.0017, 0.00004, 0.0085), koyu_gri, (hx_ - 0.0145, yc, cz), bevel=0.0)
        prism(yuvarlak_dikdortgen(0.0182, 0.0182, 0.0095, 6), 0.00004, em('#AEB3BB'), (hx_ - 0.0140, ya, -hz_ + 0.0563), bevel=0.0)
        cyl(0.0086, 0.00004, beyaz, (hx_ - 0.0145, yb, -hz_ + 0.057), axis='Y', bevel=0.0, segs=24)
        ring_prism([(0.0046 * math.cos(2 * math.pi * i / n_), 0.0046 * math.sin(2 * math.pi * i / n_)) for i in range(n_)],
                   [(0.0032 * math.cos(2 * math.pi * i / n_), 0.0032 * math.sin(2 * math.pi * i / n_)) for i in range(n_)],
                   0.00004, em('#2F7BF2', 0.7), (hx_ - 0.0145, yc, -hz_ + 0.057), bevel=0.0)
        cyl(0.0016, 0.00004, em('#2F7BF2', 0.7), (hx_ - 0.0145, yc, -hz_ + 0.057), axis='Y', bevel=0.0, segs=10)
        kart(-hx_ + 0.052, -hz_ + 0.0170, 0.090, 0.0230, 0.005)
        prism(yuvarlak_dikdortgen(0.020, 0.0090, 0.0045, 4), 0.00004, em('#2F7BF2', 0.7), (-hx_ + 0.0800, yc, -hz_ + 0.0170), bevel=0.0)
        prism(yuvarlak_dikdortgen(0.046, 0.0040, 0.0020, 3), 0.00004, koyu_gri, (-hx_ + 0.0355, yc, -hz_ + 0.0215), bevel=0.0)
        prism(yuvarlak_dikdortgen(0.032, 0.0030, 0.0015, 3), 0.00004, gri, (-hx_ + 0.0285, yc, -hz_ + 0.0130), bevel=0.0)
        # cerceve cami (haritadan tasan uclari orter) ve kamera noktasi
        ring_prism(yuvarlak_dikdortgen(G + 0.0105, Yb + 0.0105, 0.0095), yuvarlak_dikdortgen(G, Yb, 0.0022), 0.0004, plastik('#0B0C0E', 0.12, 0.6),
                   (0, -0.0009, 0), bevel=0.0, name="Tablet_cerceve")
        sph(0.0013, M('#1E2A4A', 0.05, 1.0), (0, -0.0011, hz_ + 0.0027), scale=(1.0, 0.4, 1.0))
    finally:
        kok_kapat_ust()
    # stand: taban, on dudak, kaucuk yastik, mentese ve arka destek
    sal = aluminyum('#C3C6CA', 0.32)
    box((0.150, 0.100, 0.006), sal, (c[0], 0.030, 0.003), bevel=0.0025, seg=2, name="Stand_taban")
    box((0.150, 0.006, 0.016), sal, (c[0], -0.0165, 0.008), bevel=0.002, seg=2)
    box((0.130, 0.012, 0.0055), kaucuk(), (c[0], -0.0065, 0.0087), bevel=0.0)
    cyl(0.0060, 0.074, sal, (c[0], 0.075, 0.0085), axis='X', bevel=0.001, segs=16, seg=2, name="Stand_mentese")
    for s in (-1, 1):
        cyl(0.0064, 0.004, metal('#8E9196', 0.35), (c[0] + s * 0.039, 0.075, 0.0085), axis='X', bevel=0.0008, segs=16)
    box((0.060, 0.0045, 0.1292), sal, (c[0], 0.0517, 0.0663), rot=(0.3697, 0, 0), bevel=0.0015, seg=2, name="Stand_destek")
    box((0.040, 0.0052, 0.012), kaucuk(), p(0, 0.020, -kal / 2.0 - 0.0026), rot=rot, bevel=0.0)
    # kalem
    cyl(0.0042, 0.140, plastik('#ECE9E2', 0.35, 0.3), (-0.030, -0.100, 0.0042), rot=(0, 0, 0.14), axis='X', bevel=0.002, segs=16, seg=2)
    cyl(0.0043, 0.012, aluminyum('#C3C6CA', 0.3), (0.0335, -0.0911, 0.0042), rot=(0, 0, 0.14), axis='X', bevel=0.0, segs=16)


# ------------------------------------------------------------------ ses ve klavye: ortak yardimcilar (geometri, malzeme)
def _ays_nesne_koord(nt, uv=False):
    """Object (uv=True: UV) koordinatinin vektoru ve x, y, z'si (kayma yok; desen nesnenin kendi olcusunde)."""
    tc = _d(nt, "ShaderNodeTexCoord")
    v = tc.outputs["UV" if uv else "Object"]
    sp = _d(nt, "ShaderNodeSeparateXYZ")
    _bag(nt, v, sp.inputs[0])
    return v, sp.outputs["X"], sp.outputs["Y"], sp.outputs["Z"]


def _ays_elmas(nt, u, v):
    """Elmas orgu deseni: (u, v) hucre biriminde; iplikler u + v ve u - v'nin tam sayi oldugu capraz cizgiler. Cikis m: en
    yakin iplige uzaklik (0 ipligin ustu, 1 elmas hucrenin ortasi: delik)."""
    a = _islem(nt, 'ABSOLUTE', _islem(nt, 'SINE', _islem(nt, 'MULTIPLY', _islem(nt, 'ADD', u, v), math.pi)))
    b = _islem(nt, 'ABSOLUTE', _islem(nt, 'SINE', _islem(nt, 'MULTIPLY', _islem(nt, 'SUBTRACT', u, v), math.pi)))
    return _islem(nt, 'MINIMUM', a, b)


def ays_akustik_orgu(renk='#EEEDE9', hucre=64):
    """HomePod mini'nin akustik kumasi: kureyi saran elmas orgu (capraz iplikler, aralarinda kucuk koyu delikler). Desen kurenin
    kendi koordinatinda: cevrede 'hucre' tane elmas (dikis yok: hucre tam sayi), dikeyde ayni adim. Iplik tepeleri hafif acik,
    delikler golgeli koyu; kabartma iplik / delik; hafif kumas tuylenmesi (sheen)."""
    R, zc = AYS_HP['R'], AYS_HP['zc']

    def kur(nt, b, col):
        v, x, y, z = _ays_nesne_koord(nt)
        u = _islem(nt, 'MULTIPLY', _islem(nt, 'ARCTAN2', y, x), hucre / (2.0 * math.pi))
        w = _islem(nt, 'MULTIPLY', _islem(nt, 'SUBTRACT', z, zc), hucre / (2.0 * math.pi * R))
        m = _ays_elmas(nt, u, w)
        delik = _aralik(nt, m, 0.70, 0.93, 0.0, 1.0)
        ton = _aralik(nt, _gurultu(nt, _koord(nt, (1.0, 1.0, 1.0)), 45.0, 3.0, 0.6), 0.3, 0.7, 0.0, 1.0)
        renk_s = _karistir(nt, ton, _ton(col, 0.95), _ton(col, 1.0))
        renk_s = _karistir(nt, _aralik(nt, m, 0.0, 0.70, 0.0, 1.0), renk_s, _ton(col, 0.88))      # iplik tepeden yana koyulasir
        renk_s = _karistir(nt, delik, renk_s, _ton(col, 0.50))                                   # delik: icerisi golgede
        _bag(nt, renk_s, b.inputs["Base Color"])
        _bag(nt, _aralik(nt, delik, 0.0, 1.0, 0.86, 1.0), b.inputs["Roughness"])
        yuk = _islem(nt, 'SUBTRACT', _islem(nt, 'SUBTRACT', 1.0, _islem(nt, 'MULTIPLY', m, 0.6)), delik)
        _kabartma(nt, b, yuk, 0.40, 0.0006)
    return _mat(('ays_akustik', renk, hucre), "Ays_akustik_orgu", renk, 0.9, kur, yansima=0.3, sheen=0.6)


def ays_dokunmatik_ust():
    """HomePod mini'nin ust yuzu: parlak beyaz cam (kaplamali), altinda yanan renkli isik: soldan saga mavi -> mor -> pembe ->
    turuncu gradyan, ortada yumusak leke, kenara dogru soner (hafif ısıma). Isimasi doku bagli (toon'da 'isikli', ekran gibi)."""
    r = AYS_HP['r_ust']

    def kur(nt, b, col):
        v, x, y, z = _ays_nesne_koord(nt)
        g = _aralik(nt, _islem(nt, 'ADD', x, _islem(nt, 'MULTIPLY', y, 0.45)), -0.8 * r, 0.8 * r, 0.0, 1.0)
        cr = _d(nt, "ShaderNodeValToRGB")
        el = cr.color_ramp.elements
        el[0].position, el[0].color = 0.10, (*hx('#3A78FF'), 1)
        el[1].position, el[1].color = 0.90, (*hx('#FF9A38'), 1)
        for konum, h in ((0.38, '#8A58FF'), (0.63, '#FF5C9C')):
            e = el.new(konum)
            e.color = (*hx(h), 1)
        _bag(nt, g, cr.inputs["Fac"])
        uz = _d(nt, "ShaderNodeVectorMath", operation='LENGTH')
        _bag(nt, v, uz.inputs[0])
        kivrim = _aralik(nt, _gurultu(nt, _koord(nt, (1.0, 1.0, 1.0), rastgele=False), 90.0, 2.0, 0.5), 0.3, 0.7, -0.12 * r, 0.12 * r)
        leke = _aralik(nt, _islem(nt, 'ADD', uz.outputs["Value"], kivrim), 0.15 * r, 0.82 * r, 1.0, 0.0)
        leke = _islem(nt, 'MULTIPLY', leke, leke)
        em = _karistir(nt, leke, (0.0, 0.0, 0.0), cr.outputs["Color"])
        _bsdf_bag(nt, b, em, ("Emission Color", "Emission"))
        set_in(b, ("Emission Strength",), 2.4)
    return _mat(('ays_dokunmatik',), "Ays_hoparlor_ust", '#E9E9EC', 0.10, kur, kaplama=1.0, yansima=0.5)


def ays_file_orgu(renk, adim=0.0017):
    """AirPods Max'in bas bandi kanopisi: orgu file (elmas hucreli, delikli; UV metre: u bant boyunca, v enine). Delikler koyu
    (alttaki golge), iplik tepeleri hafif acik; puruzlu, hafif tuylu."""
    def kur(nt, b, col):
        v, x, y, z = _ays_nesne_koord(nt, uv=True)
        m = _ays_elmas(nt, _islem(nt, 'MULTIPLY', x, 1.0 / adim), _islem(nt, 'MULTIPLY', y, 1.0 / adim))
        delik = _aralik(nt, m, 0.60, 0.90, 0.0, 1.0)
        renk_s = _karistir(nt, _aralik(nt, m, 0.0, 0.6, 0.0, 1.0), _ton(col, 1.07), _ton(col, 0.90))
        renk_s = _karistir(nt, delik, renk_s, _ton(col, 0.38))
        _bag(nt, renk_s, b.inputs["Base Color"])
        _bag(nt, _aralik(nt, delik, 0.0, 1.0, 0.72, 0.95), b.inputs["Roughness"])
        _kabartma(nt, b, _islem(nt, 'SUBTRACT', 1.0, _islem(nt, 'ADD', _islem(nt, 'MULTIPLY', m, 0.5), delik)), 0.45, 0.0005)
    return _mat(('ays_file', renk, adim), "Ays_kanopi_file", renk, 0.8, kur, yansima=0.3, sheen=0.4)


def ays_pbt(renk):
    """PBT tus kapagi: kuru, ince taneli mat yuzey (kumlama kabartmasi; ABS gibi parlamaz), hafif ton farki, kenarlarda
    (Pointiness) cok hafif acilma, oyuklarda kir."""
    def kur(nt, b, col):
        v = _koord(nt, (1.0, 1.0, 1.0))
        ton = _aralik(nt, _gurultu(nt, v, 30.0, 3.0, 0.5), 0.3, 0.7, 0.0, 1.0)
        renk_s = _karistir(nt, ton, _ton(col, 0.96), _ton(col, 1.02))
        geo = _d(nt, "ShaderNodeNewGeometry")
        renk_s = _karistir(nt, _aralik(nt, geo.outputs["Pointiness"], 0.40, 0.48, 0.25, 0.0), renk_s, _ton(col, 0.70))
        _bag(nt, renk_s, b.inputs["Base Color"])
        tane = _gurultu(nt, v, 2600.0, 2.0, 0.6)
        _bag(nt, _aralik(nt, tane, 0.3, 0.7, 0.56, 0.68), b.inputs["Roughness"])
        _kabartma(nt, b, tane, 0.08, 0.0002)
    return _mat(('ays_pbt', renk), "Ays_pbt", renk, 0.62, kur, yansima=0.42)


def _ays_superelips(a, b, n, N=72, ust_dar=0.0):
    """XZ duzleminde superelips hat (|x/a|^n + |z/b|^n = 1), saat yonunun tersine N nokta; ust_dar: ust kenar o oranda dar."""
    pts = []
    for i in range(N):
        t = 2.0 * math.pi * i / N
        c, s = math.cos(t), math.sin(t)
        x = a * math.copysign(abs(c) ** (2.0 / n), c)
        z = b * math.copysign(abs(s) ** (2.0 / n), s)
        pts.append((x * (1.0 - ust_dar * (z / b + 1.0) * 0.5), z))
    return pts


def ays_lof_blok(cerceve, kal, kenar0, kenar1, sis0, sis1, mat, loc, rot, n_kenar=6, n_ic=4, ad="Blok", sub=0):
    """Yuvarlatilmis kalin levha (kulaklik kabi, yastik ici): cerceve(d) -> d kadar iceri cekilmis kapali dis hat [(x, z)]
    (her d'de ayni sayida nokta, saat yonunun tersine). Levha yerel y boyunca kal kalin; -y yuzunun kenari kenar0, +y
    yuzununki kenar1 yaricapla ceyrek daire yuvarlanir; yuzler sis0 / sis1 kadar disari bombeli. Tek parca kapali ag."""
    bm = bmesh.new()
    halkalar = []

    def halka(pts, y, s=1.0):
        return [bm.verts.new((x * s, y, z * s)) for x, z in pts]
    on, arka = cerceve(kenar0), cerceve(kenar1)
    m0 = bm.verts.new((0.0, -kal / 2.0 - sis0, 0.0))
    for k in range(1, n_ic + 1):
        s = k / float(n_ic + 1)
        halkalar.append(halka(on, -kal / 2.0 - sis0 * (1.0 - s * s), s))
    for j in range(0, n_kenar + 1):
        a = 0.5 * math.pi * j / n_kenar
        halkalar.append(halka(cerceve(kenar0 * (1.0 - math.sin(a))), -kal / 2.0 + kenar0 * (1.0 - math.cos(a))))
    for j in range(n_kenar, -1, -1):
        a = 0.5 * math.pi * j / n_kenar
        halkalar.append(halka(cerceve(kenar1 * (1.0 - math.sin(a))), kal / 2.0 - kenar1 * (1.0 - math.cos(a))))
    for k in range(n_ic, 0, -1):
        s = k / float(n_ic + 1)
        halkalar.append(halka(arka, kal / 2.0 + sis1 * (1.0 - s * s), s))
    m1 = bm.verts.new((0.0, kal / 2.0 + sis1, 0.0))
    N = len(halkalar[0])
    for i in range(N):
        bm.faces.new((m0, halkalar[0][i], halkalar[0][(i + 1) % N]))
        bm.faces.new((m1, halkalar[-1][(i + 1) % N], halkalar[-1][i]))
    for h0, h1 in zip(halkalar, halkalar[1:]):
        for i in range(N):
            i2 = (i + 1) % N
            bm.faces.new((h0[i], h1[i], h1[i2], h0[i2]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-7)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return _finish_hud(bm, ad, mat, loc, rot, 0.0, 2, sub, False)


def ays_halka_supur(orta, ra, rb, us, mat, loc, rot, M=18, ad="Halka"):
    """Kapali hat boyunca yuvarlatilmis kesitli halka (kulak yastigi): orta [(x, z)] kesitin merkez hatti (saat yonunun
    tersine); kesit hat duzleminde ra yari en, yerel y boyunca rb yari kalinlik, superelips usu us (2 elips, buyudukce koseli)."""
    N = len(orta)
    bm = bmesh.new()
    g = []
    for i in range(N):
        (xa, za), (xb, zb) = orta[i - 1], orta[(i + 1) % N]
        tx, tz = xb - xa, zb - za
        L = math.hypot(tx, tz) or 1.0
        nx, nz = tz / L, -tx / L                                          # disa dogru normal
        px, pz = orta[i]
        sira = []
        for j in range(M):
            t = 2.0 * math.pi * j / M
            c, s = math.cos(t), math.sin(t)
            ce, se = math.copysign(abs(c) ** (2.0 / us), c), math.copysign(abs(s) ** (2.0 / us), s)
            sira.append(bm.verts.new((px + nx * ra * ce, rb * se, pz + nz * ra * ce)))
        g.append(sira)
    for i in range(N):
        i2 = (i + 1) % N
        for j in range(M):
            j2 = (j + 1) % M
            bm.faces.new((g[i][j], g[i2][j], g[i2][j2], g[i][j2]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return _finish_hud(bm, ad, mat, loc, rot, 0.0, 2, 1, False)


# ------------------------------------------------------------------ ses: HomePod mini tarzi hoparlor, AirPods Max tarzi kulaklik
def _kk_bant(K, teta):
    """Kulakligin bas bandinin orta hattinda nokta (x, z) ve iceri (basa dogru) normal (nx, nz); teta -pi/2 (sol uc) .. pi/2."""
    A, B, z0, p = K['bant_a'], K['bant_b'], K['bant_z0'], K['bant_n']

    def nk(t):
        s, c = math.sin(t), math.cos(t)
        return A * math.copysign(abs(s) ** (2.0 / p), s), z0 + B * abs(c) ** (2.0 / p)
    x, z = nk(teta)
    (x1, z1), (x2, z2) = nk(teta - 1e-4), nk(teta + 1e-4)
    tx, tz = x2 - x1, z2 - z1
    L = math.hypot(tx, tz) or 1.0
    return x, z, tz / L, -tx / L


def _kk_en(K, teta):
    """Bas bandinin iki rayinin arasi (yari, y): tepede kanopinin eni, uclara dogru daralir ve sapta birlesir (Y catal)."""
    q = abs(teta) / (0.5 * math.pi)
    return max(0.0008, K['bant_w'] * (1.0 - yumusak(0.55, 1.0, q)))


def _kk_kanopi(K, mat):
    """Iki ray arasinda gerili orgu file kanopi: raylarin altindan basa dogru hafif sarkar (ortada en cok), UV metre."""
    nu, nv, q_max = 80, 10, 0.90
    tetalar = [(-1.0 + 2.0 * i / nu) * q_max * 0.5 * math.pi for i in range(nu + 1)]
    bm = bmesh.new()
    uvk = bm.loops.layers.uv.new("UVMap")
    g, uv, s_top, onceki = [], [], 0.0, None
    for t in tetalar:
        x, z, nx, nz = _kk_bant(K, t)
        if onceki is not None:
            s_top += math.hypot(x - onceki[0], z - onceki[1])
        onceki = (x, z)
        w = _kk_en(K, t)
        sira, uvs = [], []
        for j in range(nv + 1):
            v = -1.0 + 2.0 * j / nv
            sark = (0.0020 + 0.0075 * (1.0 - v * v)) * (w / K['bant_w'])
            yy = v * max(0.0, w - 0.5 * K['ray_r'])
            sira.append(bm.verts.new((x + nx * sark, yy, z + nz * sark)))
            uvs.append((s_top, yy))
        g.append(sira)
        uv.append(uvs)
    for i in range(nu):
        for j in range(nv):
            f = bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
            for lp, (a, b_) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                lp[uvk].uv = uv[a][b_]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ob = _finish_hud(bm, "Kulaklik_kanopi", mat, (0, 0, 0), (0, 0, 0), 0.0, 2, 1, False)
    try:
        sm = ob.modifiers.new("Kalinlik", 'SOLIDIFY')
        sm.thickness = 0.0012
        sm.offset = 0.0
    except Exception as e:
        log("solidify yok:", e)
    return ob


def homepod_ciz():
    """HomePod mini tarzi kure hoparlor (cap 9.8 cm, boy 8.4 cm; marka yok): ustu ve alti kesik kure. Beyaz akustik orgu
    kumas kureyi sarar ve ustte dokunmatik yuzeyin kenarina kivrilir (ince dudak); ustte 0.6 mm iceride parlak cam yuzey,
    altinda renkli isik (mavi -> mor -> pembe -> turuncu, hafif ışıma); altta beyaz plastik taban; tabanin arkasindan
    beyaz orgu kablo tezgahta duvara gider. Arayuz ustunde isik lekesi ve notalar, onunde ses dalgalari cizer
    (AYS_HOPARLOR, AYS_HOPARLOR_ON)."""
    H = AYS_HP
    sx = AYS_HOPARLOR[0]
    R, ru, zc = H['R'], H['r_ust'], H['zc']
    zu = zc + math.sqrt(R * R - ru * ru)                               # kesik ustun yuksekligi (= H['boy'])
    bt, zb = math.asin(ru / R), 0.0030
    bb = math.acos((zb - zc) / R)
    profil = [(ru - 0.0019, zu - 0.0011), (ru - 0.0011, zu - 0.0001)]
    for i in range(48):
        b = bt + (bb - bt) * i / 47.0
        profil.append((R * math.sin(b), zc + R * math.cos(b)))
    rb = R * math.sin(bb)
    profil += [(rb - 0.0012, 0.0019), (0.0270, 0.0017)]
    lathe(profil, ays_akustik_orgu(), (sx, 0, 0), sub=0, segs=96, name="Hoparlor")
    cyl(ru - 0.0010, 0.0016, ays_dokunmatik_ust(), (sx, 0, zu - H['ust_cukur'] - 0.0008), bevel=0.0004, segs=64, seg=2,
        name="Hoparlor_ust")
    cyl(0.0285, 0.0026, plastik('#E7E6E2', 0.5), (sx, 0, 0.0013), bevel=0.0007, segs=56, seg=2, name="Hoparlor_taban")
    kablo = egri([(sx, 0.012, 0.0021), (sx + 0.004, 0.040, 0.0020), (sx - 0.006, 0.12, 0.0020), (sx - 0.030, 0.26, 0.0020),
                  (sx - 0.034, 0.348, 0.0020), (sx - 0.034, 0.357, -0.020)], 10)
    yol_boru(kablo, 0.0019, kumas('#ECEBE7', 0.8, 2200.0), segs=8, ad="Hoparlor_kablo")


def kulaklik_ciz():
    """AirPods Max tarzi kulak ustu kulaklik (gok mavisi; boy ~19 cm, kap 10 x 8 cm; logo yok), ceviz tabanli aluminyum
    standda asili: kanopisi standin egik semerine oturur, kaplar iki yanda sarkar. Bas bandi: iki yanda yumusak dokulu
    mavi-gri ray (tepede kanopinin iki kenari, uclarda Y catal gibi birlesip sapa iner), aralarinda gerili orgu file kanopi.
    Sap: kisa kaplamali boyun, paslanmaz celik bilezik ve teleskopik kol, kabin ustunde celik mafsal. Kaplar: yuvarlatilmis
    dikdortgen (superelips) mat anodize aluminyum, dis yuzu hafif bombeli, kenarlari genis yuvarlak; ice bakan orgu kumas
    yastik (yumusak koseli halka) ve ortasinda koyu file. Sag kabin ustunde dijital tac (tirtilli) ve uzun dugme, altinda
    sarj girisi. Olculer AYS_KULAKLIK'tan."""
    K = AYS_KULAKLIK
    kok_ac_alt("Ays_kulaklik", K['yer'], (0, 0, K['rz']))
    try:
        kap_m = aluminyum('#96C2DE', 0.52)   # u368b: daha belirgin gok mavisi (koyu odada griye kaciyordu)
        ray_m = plastik('#6C93AE', 0.62)
        file_m = ays_file_orgu('#6A90A8')
        yastik_m = kumas('#9CC2D8', 0.92, 700.0)
        ic_m = kumas('#7A9DB2', 0.95, 900.0)
        celik = metal('#D4D7DA', 0.12, 0.25)
        koyu = plastik('#17191C', 0.5)
        a, b, n = K['kap_a'], K['kap_b'], K['kap_n']
        A, z0 = K['bant_a'], K['bant_z0']
        # stand: ceviz taban, aluminyum direk, kanopinin altina oturan egik semer (bandin ic egrisini izler)
        lathe([(0.0, 0.012), (0.040, 0.012), (0.046, 0.008), (0.046, 0.0), (0.0, 0.0)], ahsap('#4A2E18', '#9A6A3A', 0.4, 'X', 14.0, 0.3, 0.3),
              (0, 0, 0), sub=1, segs=40)
        al = aluminyum('#C9CCD0', 0.30)
        ic0, ic1 = 0.0102, 0.0162                                      # semerin ust ve alt yuzu: bandin orta hattindan iceri
        dis = [_kk_bant(K, t) for t in [(-0.55 + 1.1 * i / 16.0) for i in range(17)]]
        semer = [(x + nx * ic0, z + nz * ic0) for x, z, nx, nz in dis] + [(x + nx * ic1, z + nz * ic1) for x, z, nx, nz in dis[::-1]]
        prism(semer, 0.020, al, (0, 0, 0), bevel=0.0018, seg=2, name="Kulaklik_semer")
        direk_ust = K['bant_z0'] + K['bant_b'] - ic1 + 0.001
        cyl(0.0055, direk_ust - 0.012, al, (0, 0, (direk_ust + 0.012) / 2.0), bevel=0.0, segs=20, name="Kulaklik_direk")
        # bas bandi: iki ray, kanopi
        tet = [(-0.5 + i / 96.0) * math.pi for i in range(97)]
        for ty in (-1, 1):
            pts = [(-A, 0.0, z0 - 0.004)] + [(x, ty * _kk_en(K, t), z) for t in tet for (x, z, _, _) in [_kk_bant(K, t)]] + [(A, 0.0, z0 - 0.004)]
            yol_boru(pts, K['ray_r'], ray_m, segs=12, ad="Kulaklik_ray")
        _kk_kanopi(K, file_m)
        kap_ust = K['kap_z'] + b
        for s in (-1, 1):
            # sap: kaplamali boyun, celik bilezik, teleskopik kol, kabin ustundeki mafsal
            cyl(0.0047, 0.011, ray_m, (s * A, 0, z0 - 0.0015), bevel=0.0016, segs=24, seg=2, name="Kulaklik_boyun")
            cyl(0.0040, 0.0035, celik, (s * A, 0, z0 - 0.0085), bevel=0.0008, segs=24, seg=2)
            boru((s * A, 0, kap_ust + 0.001), (s * A, 0, z0 - 0.009), 0.0030, celik, segs=20)
            cyl(0.0052, 0.0030, celik, (s * A, 0, kap_ust + 0.0010), bevel=0.0010, segs=28, seg=2, name="Kulaklik_mafsal")
            # kap (dis yuzu +y yerelinde: donusle disa bakar), yastik ve ortasindaki file
            dr = (0, 0, -s * 0.5 * math.pi)
            ays_lof_blok(lambda d: _ays_superelips(a - d, b - d, n, 72, 0.05), K['kap_kal'], 0.003, 0.0105, 0.0, 0.0022, kap_m,
                         (s * (K['kap_dis'] - K['kap_kal'] / 2.0), 0, K['kap_z']), dr, ad="Kulaklik_kap")
            ra, rb = 0.0115, K['yastik_kal'] / 2.0
            xc = K['kap_dis'] - K['kap_kal'] - rb + 0.0012
            ays_halka_supur(_ays_superelips(a - ra - 0.0006, b - ra - 0.0006, n, 72, 0.05), ra, rb, 2.6, yastik_m, (s * xc, 0, K['kap_z']), dr,
                            ad="Kulaklik_yastik")
            ays_lof_blok(lambda d: _ays_superelips(a - 2 * ra + 0.0009 - d, b - 2 * ra + 0.0009 - d, n, 72, 0.05), 0.0016, 0.0006, 0.0006, 0.0, 0.0,
                         ic_m, (s * (xc + 0.004), 0, K['kap_z']), dr, n_kenar=2, n_ic=2, ad="Kulaklik_ic_file")
        # sag kap (+x): ustte dijital tac (one yakin, tirtilli) ve gurultu dugmesi (arkada, uzun), altta sarj girisi
        xk = K['kap_dis'] - K['kap_kal'] / 2.0 - 0.0002
        zt = K['kap_z'] + b * (1.0 - (0.021 / (a * 0.96)) ** n) ** (1.0 / n)   # kabin ust yuzu o noktada (yaklasik)
        cyl(0.0058, 0.0050, kap_m, (xk, -0.021, zt + 0.0018), bevel=0.0008, segs=36, seg=2, name="Kulaklik_tac")
        kutular([((xk + 0.0059 * math.cos(2 * math.pi * i / 32.0), -0.021 + 0.0059 * math.sin(2 * math.pi * i / 32.0), zt + 0.0018),
                  (0.0007, 0.0008, 0.0040), (0, 0, 2 * math.pi * i / 32.0)) for i in range(32)], kap_m, ad="Kulaklik_tac_tirtil", bevel=0.0)
        box((0.0045, 0.011, 0.0032), kap_m, (xk, 0.021, zt + 0.0006), bevel=0.0014, seg=3, name="Kulaklik_dugme")
        box((0.0026, 0.0085, 0.0016), koyu, (xk, -0.006, K['kap_z'] - b + 0.0005), bevel=0.0006, seg=2, name="Kulaklik_sarj")
    finally:
        kok_kapat_ust()


def ses_ciz():
    """Ses: HomePod mini tarzi kure hoparlor (solda) ve standinda asili AirPods Max tarzi kulaklik (sagda, hafif donuk: kaplar
    capraz gorunur). Ikisi de referans fotograflara gore, gercek olculerde (homepod_ciz, kulaklik_ciz)."""
    homepod_ciz()
    kulaklik_ciz()


def monitor_ciz():
    """Ekran: BUYUK, ince cerceveli modern monitor (16:9; genis aluminyum taban, ince boyun, koyu panel, yanlarda ve ustte
    5 mm cerceve, alt cenede ince serit ve guc isigi; ekran hafifce isir, parlamasini arayuz cizer). Olculer
    AYS_MONITOR_EKRAN / AYS_MONITOR_CERCEVE'den: panelin ustu tezgahtan 0.326 m (defterin kagidinin altinda kalir, rafin onunu
    orter). Klavye artik kendi sekmesinin nesnesi (klavye_ciz)."""
    al = aluminyum('#B9BCC0', 0.32)
    koyu = plastik('#111215', 0.35, 0.2)
    E = AYS_MONITOR_EKRAN
    yan, cene = AYS_MONITOR_CERCEVE
    pg, pb = E[3] + 2.0 * yan, E[4] + yan + cene                   # panelin eni ve boyu
    pz = E[2] + (yan - cene) / 2.0                                  # panelin merkezi (cene altta: merkez ekranin biraz alti)
    alt = pz - pb / 2.0                                             # panelin alt kenari
    # ayak: genis taban (onu pahli), ince boyun, panelin arkasinda baglanti
    box((0.230, 0.150, 0.006), al, (0, 0.020, 0.003), bevel=0.0025, seg=2, name="Monitor_taban")
    box((0.044, 0.012, 0.150), al, (0, 0.022, 0.081), bevel=0.002, seg=2, name="Monitor_boyun")
    box((0.080, 0.012, 0.070), koyu, (0, 0.0105, 0.150), bevel=0.002, seg=2)
    prism(yuvarlak_dikdortgen(pg, pb, 0.005), 0.011, koyu, (0, 0, pz), bevel=0.0015, seg=2, name="Monitor_panel")
    box((E[3], 0.0010, E[4]), monitor_ekran_mat(), (E[0], -0.0058, E[2]), bevel=0.0, name="Monitor_ekran")
    box((E[3] - 0.010, 0.0008, 0.0016), al, (0, -0.0057, alt + cene / 2.0), bevel=0.0)
    sph(0.0016, M('#BFE4FF', 0.3, 0.0, 4.0), AYS_MONITOR_ISIK)


# ------------------------------------------------------------------ klavye: %60 mekanik (retro gri-beyaz), PBT tuslar ve yazilari
AYS_KL_TUS_RENK = {"acik": '#DDDBD3', "koyu": '#5E6064', "komur": '#38393C'}
AYS_KL_YAZI_RENK = {"koyu_yazi": '#3E4044', "acik_yazi": '#D6D6D1', "mavi": '#2F7BC8', "yesil": '#3D9E58', "kirmizi": '#D03E2E'}
# Tus yazisindaki semboller (yazi boyu biriminde; sol ust kose 0, 0, asagi eksi): ('dolu', hat) ya da ('cerceve', hat, cizgi kalinligi).
AYS_KL_SEKIL = {
    "shift": [('cerceve', [(0.45, 0.0), (0.9, -0.5), (0.66, -0.5), (0.66, -1.0), (0.24, -1.0), (0.24, -0.5), (0.0, -0.5)], 0.12)],
    "enter": [('dolu', [(0.0, -0.67), (0.32, -1.0), (0.32, -0.78), (1.0, -0.78), (1.0, 0.0), (0.86, 0.0), (0.86, -0.56), (0.32, -0.56),
                        (0.32, -0.34)])],
    "tab_sol": [('dolu', [(0.0, -1.0), (0.09, -1.0), (0.09, 0.0), (0.0, 0.0)]),
                ('dolu', [(0.14, -0.5), (0.5, -0.85), (0.5, -0.6), (1.3, -0.6), (1.3, -0.4), (0.5, -0.4), (0.5, -0.15)])],
}
AYS_KL_SEKIL["tab_sag"] = [(t, [(1.3 - x, z) for x, z in h]) + tuple(r) for (t, h, *r) in AYS_KL_SEKIL["tab_sol"]]
AYS_KL_SEKIL_EN = {"shift": 0.9, "enter": 1.0, "tab_sol": 1.3, "tab_sag": 1.3}
AYS_YAZI_ONBELLEK = {}
AYS_FONT = [None, False]


def _ays_font():
    """Depodaki Inter SemiBold (Resources/Fonts); yoksa Blender'in kendi yazi tipi (None)."""
    if AYS_FONT[1]:
        return AYS_FONT[0]
    AYS_FONT[1] = True
    yol = os.path.join(_kok, "Resources", "Fonts", "Inter-SemiBold.ttf") if _kok else ""
    if yol and os.path.isfile(yol):
        try:
            AYS_FONT[0] = bpy.data.fonts.load(yol, check_existing=True)
        except Exception as e:
            log("yazi tipi acilamadi (Blender'in yazi tipi kullanilir):", yol, e)
    return AYS_FONT[0]


def ays_yazi_cokgen(metin):
    """Yazinin duz cokgenleri, yazi tipi biriminde (boy 1, taban cizgisi y = 0): (koseler [(x, y)], yuzler, en soldaki x).
    Gecici bir yazi egrisinden uretilir (sahnede kalmaz), onbellekli. Olmazsa None (log'a yazar; tus yazisiz kalir)."""
    if metin in AYS_YAZI_ONBELLEK:
        return AYS_YAZI_ONBELLEK[metin]
    sonuc, cv, ob = None, None, None
    try:
        cv = bpy.data.curves.new("Ays_tus_yazi", 'FONT')
        cv.body = metin
        cv.size, cv.extrude = 1.0, 0.0
        try:
            cv.resolution_u = 4
        except Exception:
            pass
        f = _ays_font()
        if f is not None:
            cv.font = f
        ob = bpy.data.objects.new("Ays_tus_yazi_gecici", cv)
        bpy.context.scene.collection.objects.link(ob)
        bpy.context.view_layer.update()
        ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        me = ev.to_mesh()
        try:
            vs = [(float(v.co[0]), float(v.co[1])) for v in me.vertices]
            yz = [[int(i) for i in pl.vertices] for pl in me.polygons]
        finally:
            ev.to_mesh_clear()
        if vs and yz:
            sonuc = (vs, yz, min(q[0] for q in vs))
        else:
            log("UYARI tus yazisi bos uretildi:", metin)
    except Exception:
        log("UYARI tus yazisi uretilemedi (yazisiz devam):", metin, "\n" + traceback.format_exc())
    finally:
        try:
            if ob is not None:
                bpy.data.objects.remove(ob, do_unlink=True)
            if cv is not None:
                bpy.data.curves.remove(cv)
        except Exception:
            pass
    AYS_YAZI_ONBELLEK[metin] = sonuc
    return sonuc


def _ays_buyuk_harf():
    """Yazi tipinin buyuk harf boyu (yazi tipi biriminde; 'H'nin tepesi): tus yazilarinin boyu buna gore."""
    h = ays_yazi_cokgen("H")
    return max(q[1] for q in h[0]) if h else 0.72


def _kl_etiket(etiket, renk):
    """Tusun yazilari: [(tur, veri, boy, dx, dz, renk_kodu)]; tur 'y' yazi, 's' sembol (AYS_KL_SEKIL). dx, dz: ogenin sol ust
    kosesi, tus ustunun sol ust capasindan (metre; dz asagi eksi). Alfa tuslar koyu, modifier'lar acik yazili; Shift ve Fn
    mavi (Shift'te ok), Control yesil, Alt kirmizi (referanstaki gibi)."""
    if not etiket:
        return []
    ana = "koyu_yazi" if renk == "acik" else "acik_yazi"
    if renk == "acik":
        if len(etiket) == 1:
            return [('y', etiket, 0.0028, 0.0, 0.0, ana)]
        if len(etiket) == 2:
            return [('y', etiket[0], 0.0021, 0.0, 0.0, ana), ('y', etiket[1], 0.0021, 0.0, -0.0021 * 1.75, ana)]
        return [('y', etiket, 0.0018, 0.0, 0.0, ana)]
    b = 0.0015
    if etiket == "Tab":
        return [('s', "tab_sol", b * 0.8, 0.0, 0.0, ana), ('y', "Tab", b, 0.0, -b * 1.35, ana), ('s', "tab_sag", b * 0.8, 0.0, -b * 2.85, ana)]
    if etiket == "Caps Lock":
        return [('y', "Caps", b, 0.0, 0.0, ana), ('y', "Lock", b, 0.0, -b * 1.6, ana)]
    if etiket == "Enter":
        return [('s', "enter", b * 1.1, 0.0, 0.0, ana), ('y', "Enter", b, b * 1.1 + b * 0.5, -b * 0.05, ana)]
    if etiket == "Shift":
        return [('s', "shift", b * 1.25, 0.0, 0.0, "mavi"), ('y', "Shift", b, 0.9 * b * 1.25 + b * 0.45, -b * 0.15, "mavi")]
    kod = {"Control": "yesil", "Alt": "kirmizi", "Fn": "mavi"}.get(etiket, ana)
    return [('y', etiket, b, 0.0, 0.0, kod)]


def _kl_alan(h):
    """Hattin isaretli alani (x saga, z yukari; artisi saat yonunun tersi)."""
    return 0.5 * sum(h[i][0] * h[(i + 1) % len(h)][1] - h[(i + 1) % len(h)][0] * h[i][1] for i in range(len(h)))


def _kl_iceri(h, d):
    """Saat yonunun tersine hattin d kadar iceri kaydirilmis hali (her kenar d iceride; koseler kenarlarin kesisimi)."""
    N, out = len(h), []
    for i in range(N):
        (x0, z0), (x1, z1), (x2, z2) = h[i - 1], h[i], h[(i + 1) % N]
        n = []
        for (ax, az), (bx, bz) in (((x0, z0), (x1, z1)), ((x1, z1), (x2, z2))):
            L = math.hypot(bx - ax, bz - az) or 1.0
            n.append((-(bz - az) / L, (bx - ax) / L))                 # sol normal = iceri (saat yonunun tersi)
        k = 1.0 + n[0][0] * n[1][0] + n[0][1] * n[1][1]
        out.append((x1 + (n[0][0] + n[1][0]) * d / max(k, 0.2), z1 + (n[0][1] + n[1][1]) * d / max(k, 0.2)))
    return out


def _kl_yazi_ekle(bm, oge, ax, az, fn, cap):
    """Bir yazi ogesini (_kl_etiket) bm'ye ekler: duz koordinat (px, pz) fn ile tus ustunun yuzeyine tasinir."""
    tur, veri, boy, dx, dz, _ = oge
    if tur == 'y':
        y = ays_yazi_cokgen(veri)
        if y is None:
            return
        vs, yz, xmin = y
        s = boy / cap
        kose = [bm.verts.new(fn(ax + dx + (x - xmin) * s, az + dz - (cap - yy) * s)) for x, yy in vs]
        for f in yz:
            try:
                bm.faces.new([kose[i] for i in f])
            except Exception:
                pass                                                          # ayni yuz iki kez (yazi egrisinin dolgusu)
        return
    for parca in AYS_KL_SEKIL.get(veri, ()):
        h = parca[1] if _kl_alan(parca[1]) > 0 else parca[1][::-1]
        dis = [bm.verts.new(fn(ax + dx + u * boy, az + dz + w * boy)) for u, w in h]
        if parca[0] == 'dolu':
            bm.faces.new(dis)
            continue
        ic = [bm.verts.new(fn(ax + dx + u * boy, az + dz + w * boy)) for u, w in _kl_iceri(h, parca[2])]
        for i in range(len(h)):
            i2 = (i + 1) % len(h)
            bm.faces.new((dis[i], dis[i2], ic[i2], ic[i]))


def _kl_tus_ag(bm, kx, kz, bw, bh, tw, th, D, yt, ya):
    """Tek tus kapagi bm'ye (klavyenin yerelinde; -y izleyiciye): alt etek bw x bh, ust yuz tw x th (konik, yuvarlak koseli),
    ustte silindirik cukur (soldan saga D derin; on ve arka kenar bu yuzden hafif kavisli), ust kenar yuvarlatilmis. Alt yuz
    yok (kasanin icinde, gorunmez). Halkalar merkezden disa: yuzler izleyiciye / disa bakar (normal hesabi gerekmez)."""
    ust = yuvarlak_dikdortgen(tw, th, 0.0019, 3)
    duvar = yuvarlak_dikdortgen(tw + 0.0012, th + 0.0012, 0.0024, 3)
    alt = yuvarlak_dikdortgen(bw, bh, 0.0010, 3)
    hw = tw / 2.0

    def cuk(x):
        return D * max(0.0, 1.0 - (x / hw) ** 2)
    m = bm.verts.new((kx, yt + D, kz))
    hal = [[bm.verts.new((kx + x * s, yt + cuk(x * s), kz + z * s)) for x, z in ust] for s in (0.34, 0.67, 0.92, 1.0)]
    hal.append([bm.verts.new((kx + x, yt + 0.0009 + 0.5 * cuk(x * tw / (tw + 0.0012)), kz + z)) for x, z in duvar])
    hal.append([bm.verts.new((kx + x, ya, kz + z)) for x, z in alt])
    N = len(ust)
    for i in range(N):
        bm.faces.new((m, hal[0][i], hal[0][(i + 1) % N]))
    for h0, h1 in zip(hal, hal[1:]):
        for i in range(N):
            i2 = (i + 1) % N
            bm.faces.new((h0[i], h1[i], h1[i2], h0[i2]))


def _kl_kasa(K):
    """Klavyenin kasasi (klavyenin yerelinde): acik gri aluminyum, kalin kenarli tepsi. Ustu (cebin agzi) plakadan K['cerceve']
    onde, alti onde K['alt_on'] arkada K['alt_arka'] (hafif egim); ortada tus alanini saran cep (tabani tus plakasi, y = 0).
    Kenarlari pahli (Bevel), koseleri yuvarlak."""
    G, Hh, adim = K['g'], K['y'], K['adim']
    dis = yuvarlak_dikdortgen(G, Hh, K['kose'], 6)
    cep = yuvarlak_dikdortgen(K['sutun'] * adim + 0.0016, K['satir'] * adim + 0.0016, 0.0025, 6)
    yt = -K['cerceve']
    bm = bmesh.new()
    P = [bm.verts.new((x, 0.0, z)) for x, z in cep]
    Iw = [bm.verts.new((x, yt, z)) for x, z in cep]
    Ot = [bm.verts.new((x, yt, z)) for x, z in dis]
    Ob = [bm.verts.new((x, K['alt_on'] + (K['alt_arka'] - K['alt_on']) * (z / Hh + 0.5), z)) for x, z in dis]
    N = len(dis)
    bm.faces.new(P)
    for i in range(N):
        i2 = (i + 1) % N
        bm.faces.new((P[i], Iw[i], Iw[i2], P[i2]))
        bm.faces.new((Iw[i], Ot[i], Ot[i2], Iw[i2]))
        bm.faces.new((Ot[i], Ob[i], Ob[i2], Ot[i2]))
    bm.faces.new(Ob[::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return _finish_hud(bm, "Klavye_kasa", aluminyum('#E2E3DF', 0.55), (0, 0, 0), (0, 0, 0), 0.0020, 3, 0, True, 35.0)


def _kl_tuslar(K):
    """Tus kapaklari (renk basina tek ag) ve yazilari (yazi rengi basina tek ag; tus ustunun cukurunu izler, 0.12 mm onde)."""
    adim = K['adim']
    ag_, ab_ = K['sutun'] * adim, K['satir'] * adim
    satirlar = AYS_KLAVYE_DIZILIM.get(AYS_KLAVYE_DUZEN) or AYS_KLAVYE_DIZILIM["hhkb"]
    yt, ya = -K['tus_ust'], -K['tus_alt']
    cap = _ays_buyuk_harf()
    tuslar, yazilar = {}, {}
    pay = 0.0016                                                       # yazinin tus ustunun sol ust kosesinden uzakligi
    for r, satir in enumerate(satirlar):
        kz = ab_ / 2.0 - (r + 0.5) * adim
        x = -ag_ / 2.0
        for etiket, w, renk in satir:
            g = w * adim
            if etiket is not None:
                kx = x + g / 2.0
                bw, bh = g - 0.0009, adim - 0.0009
                tw, th = bw - 0.0048, bh - 0.0052
                D = K['cukur'] * (0.5 if w >= 4 else 1.0)
                _kl_tus_ag(tuslar.setdefault(renk, bmesh.new()), kx, kz, bw, bh, tw, th, D, yt, ya)

                def fn(px, pz, kx=kx, hw=tw / 2.0, D=D):
                    return (px, yt + D * max(0.0, 1.0 - ((px - kx) / hw) ** 2) - 0.00012, pz)
                for oge in _kl_etiket(etiket, renk):
                    _kl_yazi_ekle(yazilar.setdefault(oge[5], bmesh.new()), oge, kx - tw / 2.0 + pay, kz + th / 2.0 - pay, fn, cap)
            x += g
    for renk, bm in tuslar.items():
        _finish_hud(bm, "Klavye_tus_" + renk, ays_pbt(AYS_KL_TUS_RENK[renk]), (0, 0, 0), (0, 0, 0), 0.0, 2, 0, False)
    for kod, bm in yazilar.items():
        if len(bm.faces) == 0:
            bm.free()
            continue
        ob = _finish_hud(bm, "Klavye_yazi_" + kod, M(AYS_KL_YAZI_RENK[kod], 0.6, 0.0), (0, 0, 0), (0, 0, 0), 0.0, 2, 0, False)
        _keskin(ob, 30.0)


def klavye_ciz():
    """Klavye: referanstaki retro gri-beyaz %60 mekanik klavye (gercek olcu ~30 x 11 cm), aluminyum standinda arkaya yatik
    (tus alani kameraya donuk; tablet gibi). Acik gri aluminyum kasa: kalin kenar, onde ince arkada kalin (hafif egim), tus
    alanini saran cep, koyu tus plakasi. PBT tus kapaklari: silindirik cukurlu, konik, yuvarlak kenarli; alfa tuslar kirik
    beyaz / krem, modifier'lar koyu gri, Esc ve Enter en koyu. Tus yazilari gercek dizilim (AYS_KLAVYE_DIZILIM; sayi satirinda
    sembol ustte, QWERTY; Shift mavi ok ve yazi, Control yesil, Alt kirmizi, Tab oklu, Enter oklu). RGB / arka isik YOK.
    Stand: aluminyum taban, kasanin on alt kenarinin oturdugu raf ve onunde dudak, kasanin altina dayanan arka destek;
    kasanin arkasindaki USB girisinden kablo standin arkasindan tezgaha iner (tezgah_ustu_ciz oradan prize goturur).
    Saginda, onde: altliginda fare (sag el; AYS_FARE). Kablosuz: kablosu yok. Arayuzun canli katmani tus izgarasini AYS_KLAVYE'den bilir (klavye_yuzey, ays_canli)."""
    K = AYS_KLAVYE
    c, e, Hh = K['merkez'], K['egim'], K['y']
    ce, se = math.cos(e), math.sin(e)

    def yer(y, z):
        """Klavyenin yerel (y, z)'si -> nesnenin (y, z)'si (klavye x ekseni etrafinda -egim donuk)."""
        return c[1] + y * ce + z * se, c[2] - y * se + z * ce

    def alt_y(z):
        return K['alt_on'] + (K['alt_arka'] - K['alt_on']) * (z / Hh + 0.5)
    siyah = plastik('#141416', 0.5)
    # ---- klavye: kendi kokunde (yerel x saga, z tus alaninda yukari, -y izleyiciye; y = 0 tus plakasi)
    kok_ac_alt("Ays_klavye_govde", c, (-e, 0, 0))
    try:
        _kl_kasa(K)
        ag_, ab_ = K['sutun'] * K['adim'], K['satir'] * K['adim']
        box((ag_ + 0.0010, 0.0008, ab_ + 0.0010), plastik('#232427', 0.55), (0, -0.0004, 0), bevel=0.0, name="Klavye_plaka")
        _kl_tuslar(K)
        box((0.0090, 0.0032, 0.0012), siyah, (-0.02, 0.0088, Hh / 2.0 + 0.0004), bevel=0.0004, seg=2, name="Klavye_usb")
    finally:
        kok_kapat_ust()
    # ---- stand: taban, raf (kasanin on alt kenari oturur) ve dudak, arka destek (kasanin altina dayanir)
    sal = aluminyum('#B9BCC0', 0.32)
    yf, zf = yer(K['alt_on'], -Hh / 2.0)                               # kasanin en alt noktasi
    box((0.200, 0.120, 0.006), sal, (c[0], 0.020, 0.003), bevel=0.0025, seg=2, name="Klavye_stand")
    box((0.200, 0.036, zf - 0.006), sal, (c[0], yf - 0.006, (zf + 0.006) / 2.0), bevel=0.0015, seg=2, name="Klavye_stand_raf")
    box((0.200, 0.006, zf + 0.009 - 0.006), sal, (c[0], yf - 0.027, (zf + 0.009 + 0.006) / 2.0), bevel=0.0015, seg=2, name="Klavye_stand_dudak")
    t = 0.005
    yb_, zb_ = yer(alt_y(0.02) + 0.25 * t, 0.02)                       # destegin ust ucu: kasanin alt yuzune dayanir
    ay, az = 0.068, 0.006
    dy, dz = yb_ - ay, zb_ - az
    L = math.hypot(dy, dz)
    box((0.090, t, L), sal, (c[0], (ay + yb_) / 2.0, (az + zb_) / 2.0), rot=(math.atan2(-dy, dz), 0, 0), bevel=0.0015, seg=2, name="Klavye_destek")
    # ---- kablo: USB girisinden yukari-geri, standin arkasindan tezgaha (tezgah_ustu_ciz'in kablosunun basina: x -0.02, y 0.075)
    p0 = yer(0.0088, Hh / 2.0 + 0.003)
    yol_boru(egri([(c[0] - 0.02, p0[0], p0[1]), (c[0] - 0.02, p0[0] + 0.022, p0[1] - 0.004), (c[0] - 0.02, 0.092, 0.070), (c[0] - 0.02, 0.088, 0.020),
                   (c[0] - 0.02, 0.075, 0.010)], 8), 0.0030, siyah, segs=7, ad="Klavye_kablo")
    # ---- fare ve altligi
    fx, fy = AYS_FARE
    box((0.145, 0.180, 0.003), kumas('#23262B', 0.9, 520.0), (fx, fy, 0.0015), bevel=0.0012, seg=2, name="Fare_altligi")
    siyah_f = plastik('#24262B', 0.4, 0.2)
    # hafif sola donuk (onu klavyeye bakar: sag elle tutulan farenin dogal durusu)
    sph(0.030, siyah_f, (fx, fy, 0.0195), scale=(1.0, 1.75, 0.62), rot=(0, 0, 0.12), name="Fare")
    # teker farenin onunde (duvar tarafi: kullanici kameranin oldugu yandan tutar)
    cyl(0.0042, 0.0050, kaucuk(), (fx - 0.0031, fy + 0.0258, 0.0338), rot=(0, 0, 0.12), axis='X', bevel=0.0008, segs=16, seg=2, name="Fare_teker")


def kamera_eski_ciz():
    """ESKI Grafik nesnesi (AYS_KAMERA_STIL = "eski"; kod aynen duruyor): mini tripodda modern aynasiz fotograf makinesi (capraz durur: buyuk objektif one ve hafif sola bakar). Mat siyah
    govde, kaucuk tutamak, grafit ust kapak, vizor tumsegi ve flas kizagi, kadranlar, deklansor; bayonet halkasi; buyuk
    objektif (yivli zum ve netleme halkalari, turuncu ince halka, parasoley dudagi), on mercekte ic ice renkli kaplama
    yansimalari (mor, yesil); govdenin onunde kucuk kirmizi isik. Arayuz objektifte donen yansimayi, netleme halkasini ve
    kayit isigini cizer (yerlesim.json > canli.objektif, kameraIsik)."""
    siyah = plastik('#1B1C1F', 0.5)
    grafit = aluminyum('#4A4D52', 0.36)
    gumus = aluminyum('#C3C6CA', 0.30)
    kc = kaucuk()
    # tripod
    for a in (90.0, 210.0, 330.0):
        r = math.radians(a)
        ayak = (0.082 * math.cos(r), 0.020 + 0.082 * math.sin(r), 0.007)
        boru((0.0, 0.020, 0.088), ayak, 0.0048, grafit, segs=12)
        sph(0.0068, kc, ayak)
    cyl(0.014, 0.020, grafit, (0, 0.020, 0.094), bevel=0.002, segs=20, seg=2)
    sph(0.0115, gumus, (0, 0.020, 0.109))
    box((0.050, 0.040, 0.006), grafit, (0, 0.022, 0.1175), bevel=0.0015, seg=2)
    # govde
    zl = AYS_KAMERA_OBJEKTIF[2]
    box((0.176, 0.056, 0.104), siyah, (0, 0.030, 0.1725), bevel=0.008, seg=3, name="Kamera_govde")
    box((0.036, 0.074, 0.098), kc, (-0.072, 0.020, 0.1715), bevel=0.012, seg=3, name="Kamera_tutamak")
    box((0.176, 0.056, 0.012), grafit, (0, 0.030, 0.2295), bevel=0.004, seg=2, name="Kamera_ust")
    box((0.054, 0.052, 0.026), grafit, (0.006, 0.030, 0.2460), bevel=0.006, seg=2, name="Kamera_vizor")
    box((0.022, 0.022, 0.003), gumus, (0.006, 0.030, 0.2600), bevel=0.0006, seg=2)
    cyl(0.0150, 0.011, grafit, (0.060, 0.032, 0.2405), bevel=0.0015, segs=28, seg=2, name="Kamera_kadran")
    kutular([((0.060 + 0.0152 * math.cos(2 * math.pi * i / 28.0), 0.032 + 0.0152 * math.sin(2 * math.pi * i / 28.0), 0.2405), (0.0012, 0.0016, 0.008),
              (0, 0, 2 * math.pi * i / 28.0)) for i in range(28)], grafit, ad="Kamera_kadran_yiv", bevel=0.0)
    cyl(0.0100, 0.008, grafit, (-0.040, 0.034, 0.2390), bevel=0.0012, segs=24, seg=2)
    cyl(0.0080, 0.006, gumus, (-0.072, 0.004, 0.2380), bevel=0.0015, segs=20, seg=2, name="Kamera_deklansor")
    cyl(0.0105, 0.004, grafit, (-0.072, 0.004, 0.2350), bevel=0.001, segs=20, seg=2)
    sph(0.0030, M('#FF3B2A', 0.3, 0.0, 2.5), AYS_KAMERA_ISIK)
    box((0.030, 0.0008, 0.0050), gumus, (0.050, 0.0016, 0.1420), bevel=0.0)       # govde onunde ince metal plaka (yazisiz)
    # bayonet ve objektif (ekseni -y; torna profili yerel z'de, x ekseninde 90 derece donuk: z -> -y)
    cyl(0.0500, 0.006, gumus, (0, -0.001, zl), axis='Y', bevel=0.001, segs=48, seg=2, name="Kamera_bayonet")
    govde_y = -0.004
    lathe([(0.0440, 0.0880), (0.0500, 0.0880), (0.0505, 0.0840), (0.0505, 0.0700), (0.0470, 0.0680), (0.0470, 0.0640), (0.0490, 0.0620), (0.0490, 0.0360),
           (0.0465, 0.0340), (0.0465, 0.0290), (0.0485, 0.0270), (0.0485, 0.0100), (0.0460, 0.0080), (0.0460, 0.0)], siyah, (0, govde_y, zl),
          rot=(math.pi / 2, 0, 0), sub=0, segs=56, name="Objektif")
    yiv = []
    for (y0, y1, R, adet) in ((0.0375, 0.0605, 0.0492, 56), (0.0115, 0.0255, 0.0487, 40)):
        for i in range(adet):
            a = 2 * math.pi * i / adet
            ca, sa = math.cos(a), math.sin(a)
            yiv.append(((R * ca, govde_y - (y0 + y1) / 2.0, zl + R * sa), (0.0030, y1 - y0, 0.0014), [[-sa, 0.0, ca], [0.0, 1.0, 0.0], [ca, 0.0, sa]]))
    kutular(yiv, kc, ad="Objektif_yiv", bevel=0.0)
    torus(0.0473, 0.0011, M('#F28A1E', 0.35, 0.2), (0, govde_y - 0.0660, zl), axis='Y', seg=56, rseg=6, name="Objektif_halka")
    oy = AYS_KAMERA_OBJEKTIF[1]
    lathe([(0.0440, 0.0880), (0.0375, 0.0880 - (govde_y - 0.0880 - oy) * -1.0)], duz('#0C0D0F', 0.5), (0, govde_y, zl), rot=(math.pi / 2, 0, 0), sub=0, segs=48,
          name="Objektif_ic")
    cam_m = M('#141C30', 0.03, 1.0)
    sph(0.0380, cam_m, (0, oy + 0.0035, zl), scale=(1.0, 0.16, 1.0), name="Objektif_mercek")
    torus(0.0250, 0.0022, M('#6A3FB8', 0.05, 1.0), (0, oy - 0.0018, zl), axis='Y', seg=48, rseg=6, rz=0.0006, name="Objektif_kaplama")
    torus(0.0150, 0.0020, M('#2FA88A', 0.05, 1.0), (0.002, oy - 0.0022, zl - 0.001), axis='Y', seg=40, rseg=6, rz=0.0006, name="Objektif_kaplama")
    cyl(0.0060, 0.0006, duz('#05060A', 0.2), (0.001, oy - 0.0026, zl - 0.001), axis='Y', bevel=0.0, segs=20)


def _aks_yazi(metin, boy, sol_x, y, taban_z, mat, ad="Aksiyon_yazi"):
    """Kucuk duz yazi (x-z duzleminde, -y'ye bakar; boy = buyuk harf boyu, metre). Yazi tipi yoksa sessizce atlanir."""
    try:
        yz = ays_yazi_cokgen(metin)
        if yz is None:
            return None
        vs, yuzler, xmin = yz
        s = boy / max(1e-6, _ays_buyuk_harf())
        bm = bmesh.new()
        kose = [bm.verts.new((sol_x + (x - xmin) * s, y, taban_z + yy * s)) for x, yy in vs]
        for f in yuzler:
            try:
                bm.faces.new([kose[i] for i in f])
            except Exception:
                pass
        ob = _finish_hud(bm, ad, mat, (0, 0, 0), (0, 0, 0), 0.0, 2, 0, False)
        _keskin(ob, 30.0)
        return ob
    except Exception:
        log("UYARI aksiyon kamerasi: yazi cizilemedi (yazisiz devam):", metin)
        return None


def _aks_on_ekran(cx, y0, cz, kenar):
    """On ekrandaki canli goruntu: atolyeden kucuk bir kare (duvar, yesil kusak, tezgah, delikli pano, ayar defteri, floresan,
    kure, monitor) ve kayit arayuzu (kirmizi nokta, pil, cubuklar; YAZISIZ). Duz, isiyan katmanlar (tabletteki harita gibi;
    doku degil: bu olcekte keskin kalir, toon'da duz renk olarak cizilir). (cx, cz) goruntunun merkezi, y0 on yuzu."""
    h = kenar / 2.0
    kat = [0]

    def yk():
        kat[0] += 1
        return y0 - 0.00004 * kat[0]

    def em(renk, guc=0.9):
        return M(renk, 0.4, 0.0, guc)

    def dik(renk, x, z, w, hh, guc=0.9, r=0.0, ad="Aksiyon_goruntu"):
        if r > 0:
            prism(yuvarlak_dikdortgen(w, hh, r, 3), 0.00003, em(renk, guc), (cx + x, yk(), cz + z), bevel=0.0, name=ad)
        else:
            box((w, 0.00003, hh), em(renk, guc), (cx + x, yk(), cz + z), bevel=0.0, name=ad)
    dik('#CDBB9A', 0.0, 0.0, kenar, kenar)                                   # siva duvar
    dik('#4F7358', 0.0, -0.0032, kenar, 0.0052)                              # yesil yagli boya kusak
    dik('#3C5744', 0.0, -0.0054, kenar, 0.0008)                              # kusagin alt cizgisi
    dik('#B9783C', 0.0, -0.0102, kenar, 0.0051)                              # tezgah
    dik('#8A5528', 0.0, -0.0122, kenar, 0.0011)                              # tezgahin on kenari
    dik('#B98850', -0.0092, 0.0042, 0.0060, 0.0100)                          # delikli pano (solda)
    dik('#8C5F30', -0.0092, 0.0042, 0.0060, 0.0008)                          # panonun rafi (ince cizgi)
    cyl(0.0014, 0.00003, em('#F28A1E', 1.0), (cx - 0.0092, yk(), cz + 0.0030), axis='Y', bevel=0.0, segs=14, name="Aksiyon_goruntu")   # kablo kangali
    dik('#6B6F76', -0.0092, 0.0074, 0.0036, 0.0007)                          # anahtarlar
    dik('#3A3F47', 0.0018, 0.0050, 0.0142, 0.0090)                           # defterin kapagi
    dik('#F3EEE2', 0.0014, 0.0050, 0.0128, 0.0078, 1.1)                      # defterin sayfasi
    for i, renk in enumerate(('#C8452F', '#E2A21E', '#4E8A5A', '#3F74A8')):   # ayraclar (sayfanin sag kenari)
        dik(renk, 0.0084, 0.0078 - i * 0.0018, 0.0010, 0.0012, 1.0)
    dik('#FFFFFF', 0.0014, 0.0112, 0.0080, 0.0008, 1.6)                      # floresan
    cyl(0.0016, 0.00003, em('#3F86D8', 1.0), (cx - 0.0040, yk(), cz - 0.0066), axis='Y', bevel=0.0, segs=16, name="Aksiyon_goruntu")   # kure
    dik('#6A4A2C', -0.0040, -0.0086, 0.0022, 0.0006)                         # kurenin tabani
    dik('#16284F', 0.0046, -0.0062, 0.0062, 0.0036, 1.0)                     # monitor
    dik('#2A8F9E', 0.0052, -0.0066, 0.0030, 0.0014, 1.0)                     # monitordeki dalga
    dik('#C3C6CA', 0.0046, -0.0084, 0.0026, 0.0005)                          # monitorun tabani
    # kayit arayuzu (yazisiz): kirmizi nokta, pil, alt cubuk
    cyl(0.0009, 0.00003, em('#FF3B2A', 1.6), (cx - h + 0.0020, yk(), cz + h - 0.0019), axis='Y', bevel=0.0, segs=12, name="Aksiyon_goruntu")
    dik('#FFFFFF', -h + 0.0052, h - 0.0019, 0.0030, 0.0007, 1.3)
    dik('#FFFFFF', h - 0.0026, h - 0.0019, 0.0026, 0.0012, 1.3, r=0.0003)
    dik('#3BE06A', h - 0.0028, h - 0.0019, 0.0016, 0.0007, 1.3)
    dik('#FFFFFF', -h + 0.0046, -h + 0.0017, 0.0062, 0.0008, 1.3)
    dik('#FFFFFF', h - 0.0024, -h + 0.0017, 0.0022, 0.0008, 1.3)


def aksiyon_kamera_ciz():
    """Grafik: mini tripodda kucuk aksiyon kamerasi (AYS_KAMERA_STIL = "aksiyon"; urun fotograflarina gore, MARKASIZ: logo ve
    model yazisi yok, lensin altinda yalniz cok kucuk "OP"). Olculer AYS_AKS (gercek metre), butun takim 'olcek' kat buyuk.
      - kamera: koyu antrasit, ince kumlanmis dikdortgen govde (koseleri yuvarlak, kenarlari pahli), biraz acik on yuz plakasi;
        onde solda kare on ekran (parlak siyah cam, icinde canli goruntu: atolyeden bir kare, _aks_on_ekran), altinda yesil
        durum isigi; sagda buyuk lens: tirtikli (disli) doner koruma halkasi, on yuzunde ince pirinc halka cizgisi ve kucuk
        beyaz isaretler, icinde koyu bombeli cam ve mor / yesil kaplama yansimalari; lensin altinda yazi alani (mikrofon
        deligi, "OP", kirmizi nokta); ustte kirmizi halkali buyuk kayit dugmesi; yanlarda pil ve USB kapaklari (kapak cizgisi,
        mandal cikintisi, puruzlu kaplama), solda hizli gecis dugmesi; arkada buyuk arka ekran; altta hizli birakma yuvalari.
      - montaj: miknatisli hizli birakma adaptoru (iki yaninda mandal dugmesi, altinda iki catal), kelebek vidali uc catalli
        mafsal, bilyeli bas, uc ayakli mini tripod (kaucuk pabuclar, kirmizi halka).
    Kamera mafsaldan AYS_AKS['egim'] kadar arkaya yatik; nesnenin donusu AYS_AKS['rz'] (on yuz ve lens izleyiciye, lens
    tarafindaki yan yuz de gorunur). Arayuz lensin caminda donen yansimayi, netleme halkasini ve durum isiginin kayit
    yanip sonmesini cizer (yerlesim.json > canli.objektif, objektifKutu, kameraIsik; aks_yerel ayni donusum)."""
    A = AYS_AKS
    G, B, D = A['g'], A['b'], A['d']
    govde_m = plastik('#26272B', 0.62)
    on_m = plastik('#2F3035', 0.55)
    koyu = plastik('#17181B', 0.70)
    cam_siyah = plastik('#07080A', 0.08, 0.8)
    grafit = aluminyum('#4A4D52', 0.36)
    gumus = aluminyum('#C3C6CA', 0.30)
    kc = kaucuk()
    yx, yy = aks_yer()
    kok = kok_ac_alt("Ays_aksiyon", (yx, yy, 0.0), (0, 0, 0))
    kok.scale = (A['olcek'], A['olcek'], A['olcek'])
    try:
        # ---- mini tripod: uc ayak (govdeye dogru kalinlasir), kaucuk pabuc, gobek, kirmizi halka, bilyeli bas, tabla
        for a in (90.0, 210.0, 330.0):
            r = math.radians(a)
            ca, sa = math.cos(r), math.sin(r)
            boru((0.0100 * ca, 0.0100 * sa, 0.0290), (0.0560 * ca, 0.0560 * sa, 0.0072), 0.0066, grafit, bevel=0.0012, segs=14, r2=0.0050)
            boru((0.0540 * ca, 0.0540 * sa, 0.0088), (0.0606 * ca, 0.0606 * sa, 0.0042), 0.0058, kc, segs=14, r2=0.0050)
            sph(0.0052, kc, (0.0606 * ca, 0.0606 * sa, 0.0050), scale=(1.0, 1.0, 0.92))
        cyl(0.0128, 0.0150, grafit, (0, 0, 0.0315), bevel=0.0022, segs=28, seg=3, name="Aksiyon_tripod_gobek")
        torus(0.0128, 0.0011, M('#C8322A', 0.35, 0.3), (0, 0, 0.0370), seg=32, rseg=8, name="Aksiyon_tripod_halka")
        cyl(0.0108, 0.0060, koyu, (0, 0, 0.0420), bevel=0.0012, segs=24, seg=2)
        sph(0.0088, grafit, (0, 0, 0.0505), name="Aksiyon_tripod_bilye")
        cyl(0.0040, 0.0060, grafit, (0, 0, 0.0595), bevel=0.0006, segs=14, seg=2)
        cyl(0.0125, 0.0040, grafit, (0, 0, 0.0630), bevel=0.0010, segs=28, seg=2, name="Aksiyon_tripod_tabla")
        # ---- uc catalli mafsal tabani (tablaya vidali) ve kelebek vida (mafsalin x ekseni boyunca; topuzu lens tarafinda)
        mz = A['mafsal_z']
        box((0.0220, 0.0170, 0.0050), koyu, (0, 0, 0.0675), bevel=0.0012, seg=2, name="Aksiyon_mafsal_taban")
        for x in (-0.0062, 0.0, 0.0062):
            box((0.0030, 0.0140, mz - 0.0700), koyu, (x, 0, (mz + 0.0700) / 2.0), bevel=0.0004, seg=2)
            cyl(0.0070, 0.0030, koyu, (x, 0, mz), axis='X', bevel=0.0004, segs=20, seg=2)
        cyl(0.0022, 0.0300, gumus, (0.0040, 0, mz), axis='X', bevel=0.0003, segs=12, seg=2, name="Aksiyon_vida")
        cyl(0.0040, 0.0030, gumus, (-0.0100, 0, mz), axis='X', bevel=0.0005, segs=6, seg=2)
        cyl(0.0082, 0.0080, koyu, (0.0215, 0, mz), axis='X', bevel=0.0012, segs=24, seg=2, name="Aksiyon_vida_topuz")
        kutular([((0.0215, 0.0084 * math.cos(2 * math.pi * i / 12.0), mz + 0.0084 * math.sin(2 * math.pi * i / 12.0)), (0.0064, 0.0022, 0.0014),
                  (2 * math.pi * i / 12.0 + math.pi / 2.0, 0, 0)) for i in range(12)], koyu, ad="Aksiyon_vida_tirtik", bevel=0.0)
        # ---- mafsaldan yukarisi: kendi kokunde, arkaya yatik (yerel orijin mafsalin ekseni)
        kok_ac_alt("Ays_aksiyon_ust", (0, 0, mz), (-A['egim'], 0, 0))
        try:
            # hizli birakma adaptoru: iki catal (mafsala girer), govde, iki yaninda mandal dugmesi
            for x in (-0.0031, 0.0031):
                cyl(0.0070, 0.0030, koyu, (x, 0, 0.0), axis='X', bevel=0.0004, segs=20, seg=2)
                box((0.0030, 0.0140, 0.0080), koyu, (x, 0, 0.0040), bevel=0.0004, seg=2)
            tz = A['taban_z'] - mz                                             # govdenin alt yuzu (bu kokte)
            box((0.0400, 0.0240, 0.0080), koyu, (0, 0, tz - 0.0050), bevel=0.0020, seg=3, name="Aksiyon_adaptor")
            for s in (-1, 1):
                box((0.0040, 0.0120, 0.0056), grafit, (s * 0.0208, 0, tz - 0.0050), bevel=0.0012, seg=2, name="Aksiyon_adaptor_mandal")
            # ---- kamera govdesi: kendi kokunde (merkez govdenin ortasi; x saga, -y on yuz, z yukari)
            kok_ac_alt("Ays_aksiyon_govde", (0, 0, tz + B / 2.0), (0, 0, 0))
            try:
                yf = -D / 2.0                                                  # on yuz
                prism(yuvarlak_dikdortgen(G, B, A['kose'], 8), D, govde_m, (0, 0, 0), bevel=0.0022, seg=3, name="Aksiyon_govde")
                prism(yuvarlak_dikdortgen(G - 0.0050, B - 0.0050, A['kose'] - 0.0016, 8), 0.0012, on_m, (0, yf - 0.0001, 0), bevel=0.0005, seg=2,
                      name="Aksiyon_on_yuz")
                # altta hizli birakma yuvalari (onden gorunen iki centik) ve tabandaki tirnaklar
                for s in (-1, 1):
                    box((0.0085, 0.0016, 0.0034), duz('#0B0C0E', 0.6), (s * 0.0150, yf - 0.0002, -B / 2.0 + 0.0024), bevel=0.0004, seg=2)
                    box((0.0070, 0.0180, 0.0012), koyu, (s * 0.0120, 0, -B / 2.0 - 0.0004), bevel=0.0003, seg=2)
                # on ekran: parlak siyah cam, canli goruntu
                ex, ez, ecam, egor = A['ekran']
                prism(yuvarlak_dikdortgen(ecam, ecam, 0.0030, 6), 0.0010, cam_siyah, (ex, yf - 0.0008, ez), bevel=0.0003, seg=2, name="Aksiyon_on_ekran")
                _aks_on_ekran(ex, yf - 0.00135, ez, egor)
                # durum isigi (yesil; arayuz secilince ustune kirmizi kayit isigini cizer)
                lx, lz = A['led']
                sph(0.0008, M('#3BE06A', 0.3, 0.0, 3.0), (lx, yf - 0.0008, lz), scale=(1.0, 0.5, 1.6), name="Aksiyon_led")
                # lens: taban bilezigi, tirtikli koruma halkasi (torna profili yerel z'de, x ekseninde 90 derece donuk: z -> -y)
                cx_, cz_, rh, rc, cik = A['lens']
                cyl(rh + 0.0006, 0.0030, koyu, (cx_, yf - 0.0010, cz_), axis='Y', bevel=0.0005, segs=48, seg=2, name="Aksiyon_lens_bilezik")
                lathe([(rc + 0.0008, cik), (rh - 0.0008, cik), (rh, cik - 0.0008), (rh, 0.0022), (rh + 0.0004, 0.0016), (rh + 0.0004, 0.0)],
                      plastik('#1D1E22', 0.45), (cx_, yf, cz_), rot=(math.pi / 2, 0, 0), sub=0, segs=64, name="Aksiyon_lens_halka")
                dis = []
                for i in range(44):
                    a = 2 * math.pi * i / 44.0
                    ca, sa = math.cos(a), math.sin(a)
                    dis.append(((cx_ + (rh + 0.0002) * ca, yf - (0.0022 + cik - 0.0008) / 2.0, cz_ + (rh + 0.0002) * sa), (0.0011, cik - 0.0034, 0.0008),
                                [[-sa, 0.0, ca], [0.0, 1.0, 0.0], [ca, 0.0, sa]]))
                kutular(dis, plastik('#1D1E22', 0.45), ad="Aksiyon_lens_tirtik", bevel=0.0)
                # halkanin on yuzu: iceri egimli koyu yuz, ince pirinc cizgi, kucuk beyaz isaretler (yazi yerine uc kisa yay)
                lathe([(rc + 0.0008, cik), (rc + 0.0003, cik - 0.0003), (rc - 0.0006, cik - 0.0014)], duz('#0C0D0F', 0.5), (cx_, yf, cz_),
                      rot=(math.pi / 2, 0, 0), sub=0, segs=64, name="Aksiyon_lens_ic")
                torus(rc + 0.0006, 0.00030, metal('#C9A450', 0.28, 0.0), (cx_, yf - cik - 0.00005, cz_), axis='Y', seg=64, rseg=6, name="Aksiyon_lens_pirinc")
                isaret = []
                for a0 in (52.0, 128.0, 300.0):
                    for k in range(5):
                        a = math.radians(a0 + (k - 2) * 5.0)
                        ca, sa = math.cos(a), math.sin(a)
                        isaret.append(((cx_ + (rh - 0.0016) * ca, yf - cik - 0.00006, cz_ + (rh - 0.0016) * sa), (0.0011, 0.00008, 0.0007),
                                       [[-sa, 0.0, ca], [0.0, 1.0, 0.0], [ca, 0.0, sa]]))
                kutular(isaret, duz('#D8D8D4', 0.5), ad="Aksiyon_lens_isaret", bevel=0.0)
                # cam: koyu bombeli mercek, ic ice kaplama yansimalari (mor, yesil), gozbebegi
                yc = yf - cik + 0.0012
                sph(rc - 0.0005, M('#0B101E', 0.03, 1.0), (cx_, yc + 0.0008, cz_), scale=(1.0, 0.22, 1.0), name="Aksiyon_lens_cam")
                torus(rc * 0.66, 0.0008, M('#6A3FB8', 0.05, 1.0), (cx_, yc - 0.0010, cz_), axis='Y', seg=40, rseg=6, rz=0.0003, name="Aksiyon_lens_kaplama")
                torus(rc * 0.40, 0.0007, M('#2FA88A', 0.05, 1.0), (cx_ + 0.0004, yc - 0.0013, cz_ - 0.0003), axis='Y', seg=32, rseg=6, rz=0.0003,
                      name="Aksiyon_lens_kaplama")
                cyl(rc * 0.20, 0.0003, duz('#030407', 0.2), (cx_ + 0.0003, yc - 0.0015, cz_ - 0.0003), axis='Y', bevel=0.0, segs=20)
                # lensin altindaki yazi alani: mikrofon deligi, cok kucuk "OP" (marka / model yazisi YOK), kirmizi nokta
                cyl(0.0005, 0.0004, duz('#050506', 0.5), (cx_ - 0.0115, yf - 0.0006, lz), axis='Y', bevel=0.0, segs=10)
                _aks_yazi("OP", 0.0030, cx_ - 0.0045, yf - 0.00075, lz - 0.0015, duz('#C9CBCF', 0.5))
                cyl(0.0006, 0.0003, M('#D8322A', 0.4, 0.0), (cx_ + 0.0060, yf - 0.00075, lz), axis='Y', bevel=0.0, segs=10)
                # ust: kirmizi halkali buyuk kayit dugmesi (on ekranin ustunde), mikrofon deligi
                cyl(0.0064, 0.0010, koyu, (ex - 0.0030, 0.0005, B / 2.0 + 0.0002), bevel=0.0003, segs=28, seg=2)
                torus(0.0056, 0.0006, M('#D8322A', 0.35, 0.3), (ex - 0.0030, 0.0005, B / 2.0 + 0.0008), seg=32, rseg=8, name="Aksiyon_kayit_halka")
                cyl(0.0051, 0.0026, plastik('#2B2C30', 0.5), (ex - 0.0030, 0.0005, B / 2.0 + 0.0010), bevel=0.0007, segs=28, seg=3, name="Aksiyon_kayit")
                cyl(0.0005, 0.0004, duz('#050506', 0.5), (cx_ - 0.0040, -0.0040, B / 2.0), bevel=0.0, segs=10)
                # yanlar: lens tarafinda USB kapagi, ekran tarafinda pil kapagi (puruzlu kaplama, kapak cizgisi, mandal), hizli gecis dugmesi
                for s, (ky, kz) in ((1, (0.0170, 0.0240)), (-1, (0.0190, 0.0300))):
                    xs = s * G / 2.0
                    box((0.0010, ky, kz), koyu, (xs, 0.0008, 0.0010), bevel=0.0004, seg=2, name="Aksiyon_kapak")
                    box((0.0003, ky + 0.0012, kz + 0.0012), duz('#0B0C0E', 0.6), (xs - s * 0.0003, 0.0008, 0.0010), bevel=0.0)
                    box((0.0016, 0.0050, 0.0070), on_m, (xs + s * 0.0005, -0.0040, -0.0050), bevel=0.0006, seg=2, name="Aksiyon_mandal")
                    kutular([((xs + s * 0.0005, 0.0050, 0.0010 + (k - 2.5) * 0.0026), (0.0007, 0.0056, 0.0011), (0, 0, 0)) for k in range(6)], kc,
                            ad="Aksiyon_yan_doku", bevel=0.0)
                box((0.0014, 0.0080, 0.0048), on_m, (-G / 2.0 - 0.0004, 0.0008, B / 2.0 - 0.0052), bevel=0.0005, seg=2, name="Aksiyon_hizli_gecis")
                # arka ekran (buyuk dokunmatik; izleyiciye gorunmez, golgede / yansimada dogru dursun)
                prism(yuvarlak_dikdortgen(0.0540, 0.0370, 0.0030, 6), 0.0010, cam_siyah, (-0.0030, D / 2.0 + 0.0003, 0.0008), bevel=0.0003, seg=2,
                      name="Aksiyon_arka_ekran")
            finally:
                kok_kapat_ust()
        finally:
            kok_kapat_ust()
    finally:
        kok_kapat_ust()


def kamera_ciz():
    """Grafik nesnesi: AYS_KAMERA_STIL'e gore aksiyon kamerasi ya da eski fotograf makinesi (kamera_eski_ciz, aynen)."""
    if AYS_KAMERA_STIL == "aksiyon":
        aksiyon_kamera_ciz()
    else:
        kamera_eski_ciz()


NESNE_CIZ = {"dil": (kure_ciz, AYS_NESNE_RZ["dil"]), "sehir": (tablet_ciz, AYS_NESNE_RZ["sehir"]), "ses": (ses_ciz, AYS_NESNE_RZ["ses"]),
             "ekran": (monitor_ciz, AYS_NESNE_RZ["ekran"]), "grafik": (kamera_ciz, AYS_NESNE_RZ["grafik"]),
             "klavye": (klavye_ciz, AYS_NESNE_RZ["klavye"])}


def sekme_nesneleri_ciz():
    """Alti sekme nesnesi tezgahta, AYS_SEKMELER'deki x'lerde (her biri kendi kokunde; ikinci deger yerel z donusu, radyan)."""
    for kod, cx in AYS_SEKMELER:
        fn, rz = NESNE_CIZ[kod]
        kok_ac("Ays_nesne_" + kod, (cx, NESNE_Y, TEZGAH_Z), (0, 0, rz))
        try:
            fn()
        except Exception:
            log("HATA nesne", kod, "(atlandi)\n" + traceback.format_exc())
        finally:
            kok_kapat()


# ------------------------------------------------------------------ delikli panolar ve aletler
# Olcek: pano duzleminde 1 m ~ 490 piksel (2400 x 1080). Aletler gercek boyda; 1 mm'den ince ayrinti (kabartma rakam vb.)
# resimde gorunmez, onun yerine okunabilen ayrinti cizilir (saten girinti, agiz profili, dis sirasi, kanca teli).
# Yerlesim kurali: her alet bir KANCAYA asilir. kanca() en yakin delige oturur ve deligin yerini dondurur; aletin yeri
# o delikten hesaplanir (kancanin kolu aletin tasidigi noktanin tam altinda). Aletlerin arka yuzu ALET_Y'de (panodan 6 mm
# onde: kancanin dik teli arkada kalir, alet panoya dogal golge dusurur); hicbir alet panonun ya da baska bir aletin icine girmez.
PY = -0.030            # delikli panonun on yuzu (y)
PANO_KAL = 0.006       # levhanin kalinligi (delik derinligi)
PANO_ADIM = 0.025      # delik araligi
DELIK_R = 0.0034       # delik yaricapi
TEL_R = 0.0022         # kanca telinin yaricapi
ALET_Y = PY - 0.006    # aletlerin arka yuzu
PANOLAR = []           # alet_panosu'nun cizdigi panolar: dict(x0, x1, z0, z1, ox, oz, nx, nz); ox, oz ilk deligin merkezi
# Canli aletler (UiAyarlarAletler.cs; ayrinti: asagida "asili aletler ve alet kutusu"): panolar_ciz, oyuncunun tiklayinca
# sallanacak aletleri _ayh_asili ile cizer ve buraya yazar: dict(kod, tur, grup, pano, nesneler, kx, kz). Kancalar aletle
# birlikte gizlenmez (AYH_KANCA: kanca() nesnelerinin adlari): 'yok' yamasinda kalirlar, alet onlarin ustunde sallanir.
AYH_ALETLER = []
AYH_KANCA = set()


def _rs(i, j=0, k=0):
    """Tekrarlanabilir sozde rastgele sayi, 0-1 (her calismada ayni sahne)."""
    return _hash3(int(i), int(j), int(k), 7)


def pano_mat(ox, oz):
    """Delikli pano levhasi (mazonit). Delikler GERCEK geometri (alet_panosu); burada delik cevresinde hafif acik, tuylenmis
    kenar, delik icinde koyu lif, ton lekeleri, yer yer yag / el izi (daha koyu ve daha parlak), dip kiri (AO). ox, oz: ilk
    deligin merkezi (dunya; pano nesnesinin koku orijinde, Object koordinati = dunya)."""
    def kur(nt, b, col):
        tc = _d(nt, "ShaderNodeTexCoord")
        ay = _d(nt, "ShaderNodeSeparateXYZ")
        _bag(nt, tc.outputs["Object"], ay.inputs[0])
        k = 1.0 / PANO_ADIM
        fx = _islem(nt, 'SUBTRACT', _islem(nt, 'FRACT', _islem(nt, 'MULTIPLY', _islem(nt, 'SUBTRACT', ay.outputs["X"], ox - PANO_ADIM / 2.0), k)), 0.5)
        fz = _islem(nt, 'SUBTRACT', _islem(nt, 'FRACT', _islem(nt, 'MULTIPLY', _islem(nt, 'SUBTRACT', ay.outputs["Z"], oz - PANO_ADIM / 2.0), k)), 0.5)
        d = _islem(nt, 'SQRT', _islem(nt, 'ADD', _islem(nt, 'MULTIPLY', fx, fx), _islem(nt, 'MULTIPLY', fz, fz)))
        rk = DELIK_R / PANO_ADIM
        ic = _aralik(nt, d, rk * 0.90, rk * 1.06, 1.0, 0.0)                     # deligin ici (cidar)
        v = _koord(nt, (1.0, 1.0, 1.0), rastgele=False)
        lif = _gurultu(nt, v, 300.0, 2.0, 0.6)
        halka = _islem(nt, 'MULTIPLY', _aralik(nt, d, rk * 1.05, rk * 1.9, 0.55, 0.0), _aralik(nt, lif, 0.3, 0.7, 0.4, 1.0))
        ton = _aralik(nt, _gurultu(nt, v, 3.0, 5.0, 0.6), 0.3, 0.7, 0.0, 1.0)
        renk_s = _karistir(nt, ton, _ton(col, 0.84), _ton(col, 1.08))
        renk_s = _karistir(nt, _aralik(nt, lif, 0.4, 0.7, 0.0, 0.15), renk_s, _ton(col, 0.7))
        yag = _aralik(nt, _gurultu(nt, v, 2.4, 4.0, 0.65, 0.6), 0.60, 0.76, 0.0, 0.42)   # yag / el izi lekeleri
        renk_s = _karistir(nt, yag, renk_s, _ton(col, 0.42))
        renk_s = _karistir(nt, halka, renk_s, _ton(col, 1.32))
        renk_s = _ao_kir(nt, b, renk_s, col, 0.45, 0.10)
        renk_s = _karistir(nt, ic, renk_s, _ton(col, 0.22))
        _bag(nt, renk_s, b.inputs["Base Color"])
        _bag(nt, _aralik(nt, yag, 0.0, 0.42, 0.82, 0.50), b.inputs["Roughness"])
        _kabartma(nt, b, _islem(nt, 'ADD', _islem(nt, 'MULTIPLY', lif, 0.2), _islem(nt, 'MULTIPLY', halka, 0.5)), 0.35, 0.0015)
    return _mat(('ays_pano', round(ox, 4), round(oz, 4)), "Ays_delikli_pano", '#9C7C58', 0.8, kur, yansima=0.3)


def cam_isikli(renk='#E9F1ED', puruz=0.03):
    """Cam (kavanoz, su terazisi tupu, saydam tornavida sapi): gecirgen; GOLGE isinlarina saydam (camin icindeki vida, sivi,
    sap gobegi dogrudan isik alir; kurulum_sahne.py > cam'da ici karanlik kaliyordu). Karisim kurulamazsa duz cam kalir."""
    k = ('ays_cam', renk, puruz)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Ays_cam", renk)
    b.inputs["Roughness"].default_value = puruz
    set_in(b, ("Transmission Weight", "Transmission"), 1.0)
    set_in(b, ("IOR",), 1.45)
    try:
        cik = None
        for n in nt.nodes:
            if n.bl_idname == "ShaderNodeOutputMaterial":
                cik = n
        if cik is not None:
            yol = _d(nt, "ShaderNodeLightPath")
            say = _d(nt, "ShaderNodeBsdfTransparent")
            say.inputs["Color"].default_value = (*tuple(0.45 + 0.55 * c for c in col), 1.0)
            kar = _d(nt, "ShaderNodeMixShader")
            _bag(nt, yol.outputs["Is Shadow Ray"], kar.inputs[0])
            _bag(nt, b.outputs[0], kar.inputs[1])
            _bag(nt, say.outputs[0], kar.inputs[2])
            _bag(nt, kar.outputs[0], cik.inputs["Surface"])
    except Exception as e:
        log("cam golge karisimi kurulamadi (duz cam):", e)
    _MATS[k] = m
    return m


def asinmis_metal(koyu='#3A3D42', acik='#C2C6CB', puruz=0.40):
    """Dovme / karartilmis celik (cekic basi, pense, zincir): koyu govde, kenarlarda ve ciziklerde parlamis ciplak metal
    (Pointiness + gurultu), hafif yagli ton farki."""
    def kur(nt, b, col):
        v = _koord(nt, (1.0, 1.0, 1.0))
        geo = _d(nt, "ShaderNodeNewGeometry")
        kenar = _islem(nt, 'MULTIPLY', _aralik(nt, geo.outputs["Pointiness"], 0.52, 0.60, 0.0, 1.0),
                       _aralik(nt, _gurultu(nt, v, 55.0, 3.0, 0.6), 0.25, 0.6, 0.35, 1.0))
        cizik = _aralik(nt, _gurultu(nt, _koord(nt, (3.0, 160.0, 160.0)), 1.0, 2.0, 0.5), 0.69, 0.74, 0.0, 0.55)
        m = _islem(nt, 'MAXIMUM', kenar, cizik)
        ton = _aralik(nt, _gurultu(nt, v, 12.0, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0)
        renk_s = _karistir(nt, ton, _ton(col, 0.78), _ton(col, 1.18))
        renk_s = _karistir(nt, m, renk_s, hx(acik))
        _bag(nt, renk_s, b.inputs["Base Color"])
        _bag(nt, _islem(nt, 'SUBTRACT', _aralik(nt, ton, 0.0, 1.0, puruz * 0.85, min(1.0, puruz * 1.25)), _islem(nt, 'MULTIPLY', m, puruz * 0.5)),
             b.inputs["Roughness"])
        _kabartma(nt, b, _gurultu(nt, v, 300.0, 2.0, 0.5), 0.04, 0.0006)
    return _mat(('ays_asinmis', koyu, acik, puruz), "Ays_asinmis_metal", koyu, puruz, kur, metalik=1.0)


def pasli_celik(renk='#B4B8BD', puruz=0.30, pas=0.5):
    """Testere bicagi: firca izli celik, yer yer hafif pas lekesi (kahverengi, mat) ve ince benek."""
    def kur(nt, b, col):
        v = _koord(nt, (1.0, 1.0, 1.0), rastgele=False)
        ton = _aralik(nt, _gurultu(nt, v, 7.0, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0)
        renk_s = _karistir(nt, ton, _ton(col, 0.82), _ton(col, 1.06))
        leke_ = _aralik(nt, _gurultu(nt, v, 11.0, 5.0, 0.72, 0.4), 0.57, 0.74, 0.0, pas)
        benek = _aralik(nt, _gurultu(nt, v, 140.0, 3.0, 0.6), 0.62, 0.78, 0.0, 0.45 * pas)
        pm = _islem(nt, 'MAXIMUM', leke_, benek)
        renk_s = _karistir(nt, pm, renk_s, hx('#7A4A28'))
        _bag(nt, renk_s, b.inputs["Base Color"])
        _bag(nt, _islem(nt, 'ADD', _aralik(nt, ton, 0.0, 1.0, puruz * 0.8, min(1.0, puruz * 1.3)), _islem(nt, 'MULTIPLY', pm, 0.55)), b.inputs["Roughness"])
        _bsdf_bag(nt, b, _aralik(nt, pm, 0.0, 0.5, 1.0, 0.25), ("Metallic",))
        _kabartma(nt, b, _gurultu(nt, _koord(nt, (2.0, 500.0, 500.0), rastgele=False), 1.0, 2.0, 0.6), 0.06, 0.0006)
    return _mat(('ays_pasli', renk, puruz, pas), "Ays_pasli_celik", renk, puruz, kur, metalik=1.0)


def hirdavat_mat(renk='#8E9196'):
    """Kavanozun icindeki vida / somun yigini: hucre hucre ton ve derin kabartma (tek tek parcalar ustune ayrica cizilir)."""
    def kur(nt, b, col):
        v = _koord(nt, (1.0, 1.0, 1.0))
        vr = _d(nt, "ShaderNodeTexVoronoi", {"Scale": 230.0, "Randomness": 1.0})
        _bag(nt, v, vr.inputs["Vector"])
        yuk = _aralik(nt, vr.outputs["Distance"], 0.0, 0.65, 1.0, 0.0)
        _bag(nt, _karistir(nt, yuk, _ton(col, 0.22), _ton(col, 1.25)), b.inputs["Base Color"])
        _bag(nt, _aralik(nt, yuk, 0.0, 1.0, 0.6, 0.28), b.inputs["Roughness"])
        _kabartma(nt, b, yuk, 0.9, 0.003)
    return _mat(('ays_hirdavat', renk), "Ays_hirdavat", renk, 0.35, kur, metalik=1.0)


def pano_delik(x, z):
    """(x, z)'ye en yakin delik merkezi (x hangi panonun icindeyse; ustunde bir delik daha kalacak sekilde). Pano yoksa aynen."""
    for p in PANOLAR:
        if p['x0'] <= x <= p['x1']:
            i = max(0, min(p['nx'] - 1, int(round((x - p['ox']) / PANO_ADIM))))
            j = max(0, min(p['nz'] - 2, int(round((z - p['oz']) / PANO_ADIM))))
            return (p['ox'] + i * PANO_ADIM, p['oz'] + j * PANO_ADIM)
    return (x, z)


def alet_panosu(x0, x1, z0, z1):
    """Delikli pano: delikleri GERCEK (levhayi delip gecer: derinligi ve ic golgesi var, kancalar deliklere girer), arkasinda
    koyu bosluk, cevresinde vidali ahsap cerceve. Levha tek ag: her delik hucresi sekizgen delik + cidar."""
    nx = int((x1 - x0 - 0.02) / PANO_ADIM) + 1
    nz = int((z1 - z0 - 0.02) / PANO_ADIM) + 1
    ox = x0 + (x1 - x0 - (nx - 1) * PANO_ADIM) / 2.0
    oz = z0 + (z1 - z0 - (nz - 1) * PANO_ADIM) / 2.0
    PANOLAR.append(dict(x0=x0, x1=x1, z0=z0, z1=z1, ox=ox, oz=oz, nx=nx, nz=nz))

    def X(k):          # yari izgara: cift = hucre siniri, tek = delik merkezi
        if k % 2:
            return ox + (k // 2) * PANO_ADIM
        i = k // 2
        return x0 if i == 0 else (x1 if i == nx else ox + (i - 0.5) * PANO_ADIM)

    def Z(k):
        if k % 2:
            return oz + (k // 2) * PANO_ADIM
        j = k // 2
        return z0 if j == 0 else (z1 if j == nz else oz + (j - 0.5) * PANO_ADIM)

    bm = bmesh.new()
    kose = {}

    def kv(kx, kz):
        t = (kx, kz)
        if t not in kose:
            kose[t] = bm.verts.new((X(kx), PY, Z(kz)))
        return kose[t]
    cevre = ((2, 1), (2, 2), (1, 2), (0, 2), (0, 1), (0, 0), (1, 0), (2, 0))    # +x'ten baslayip saat yonunun tersine, 45 derece arayla
    rr = DELIK_R * 1.04
    for j in range(nz):
        for i in range(nx):
            cx, cz = X(2 * i + 1), Z(2 * j + 1)
            dis = [kv(2 * i + a, 2 * j + b_) for a, b_ in cevre]
            on = [bm.verts.new((cx + rr * math.cos(math.radians(45.0 * k)), PY, cz + rr * math.sin(math.radians(45.0 * k)))) for k in range(8)]
            ar = [bm.verts.new((cx + rr * math.cos(math.radians(45.0 * k)), PY + PANO_KAL, cz + rr * math.sin(math.radians(45.0 * k)))) for k in range(8)]
            for k in range(8):
                k2 = (k + 1) % 8
                bm.faces.new((dis[k], dis[k2], on[k2], on[k]))
                bm.faces.new((on[k], on[k2], ar[k2], ar[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    finish(bm, "Delikli_pano", pano_mat(ox, oz), (0, 0, 0), (0, 0, 0), 0.0)
    # deliklerin arkasi: koyu, mat bosluk (duvarin acik sivasi deliklerden parlamasin)
    kutu(x0, x1, PY + PANO_KAL + 0.008, PY + PANO_KAL + 0.010, z0, z1, duz('#0D0B09', 0.95), bevel=0.0)
    cita = ahsap('#5A3A1E', '#9A6A3A', 0.6, 'X', 12.0, 0.05, 0.7)
    cita_d = ahsap('#5A3A1E', '#9A6A3A', 0.6, 'Z', 12.0, 0.05, 0.7)
    k = 0.03
    kutu(x0 - k, x1 + k, -0.038, -0.002, z1, z1 + k, cita, bevel=0.004, seg=2)
    kutu(x0 - k, x1 + k, -0.038, -0.002, z0 - k, z0, cita, bevel=0.004, seg=2)
    kutu(x0 - k, x0, -0.038, -0.002, z0, z1, cita_d, bevel=0.004, seg=2)
    kutu(x1, x1 + k, -0.038, -0.002, z0, z1, cita_d, bevel=0.004, seg=2)
    vida = metal('#8E9196', 0.38, 0.9)
    xm, zm = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    for vx, vz in ((x0 - k / 2, z0 - k / 2), (x1 + k / 2, z0 - k / 2), (x0 - k / 2, z1 + k / 2), (x1 + k / 2, z1 + k / 2),
                   (xm, z0 - k / 2), (xm, z1 + k / 2), (x0 - k / 2, zm), (x1 + k / 2, zm)):
        cyl(0.0048, 0.0022, vida, (vx, -0.0388, vz), axis='Y', bevel=0.0007, segs=12)
        box((0.0072, 0.0006, 0.0011), duz('#2A2A2E', 0.6), (vx, -0.0401, vz), rot=(0, 0.6 + 2.0 * _rs(int(vx * 100), int(vz * 100)), 0), bevel=0.0)


def tel_yolu(noktalar, yay=0.004, n=4):
    """Kose noktalarindan gecen tel yolu: her ic kose yay kadar geriden baslayan kucuk bir kavisle yuvarlatilir."""
    P = [Vector(p) for p in noktalar]
    out = [tuple(P[0])]
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]
        q0 = b + (a - b).normalized() * min(yay, (a - b).length * 0.45)
        q1 = b + (c - b).normalized() * min(yay, (c - b).length * 0.45)
        for k in range(n + 1):
            t = k / float(n)
            out.append(tuple(q0 * ((1 - t) * (1 - t)) + b * (2 * t * (1 - t)) + q1 * (t * t)))
    out.append(tuple(P[-1]))
    return out


def kanca(x, z, boy=0.035, uc=0.010, r=TEL_R):
    """Delikli pano kancasi (galvaniz tel), (x, z)'ye en yakin delikte: ustteki delikten girip panonun arkasinda yukari
    kivrilir, on yuzde bir delik asagi iner (orada sabitleme pimi alt delige girer) ve boy kadar one uzanan kol olur; ucu
    yukari kivrik. Doner: (kx, kz) kolun ciktigi deligin merkezi. Kolun ust yuzu kz + r: alet oraya oturur."""
    n0 = len(OBJS)
    kx, kz = pano_delik(x, z)
    m = metal('#A9ADB2', 0.30, 0.7)
    ya, yv = PY + PANO_KAL + 0.003, PY - r - 0.0006
    yol_boru(tel_yolu([(kx, ya, kz + PANO_ADIM + 0.007), (kx, ya, kz + PANO_ADIM), (kx, yv, kz + PANO_ADIM), (kx, yv, kz),
                       (kx, PY - boy, kz), (kx, PY - boy - 0.0035, kz + uc)]), r, m, segs=8, ad="Kanca")
    boru((kx, yv, kz), (kx, PY + PANO_KAL + 0.002, kz), r * 0.9, m, segs=8)
    AYH_KANCA.update(o.name for o in OBJS[n0:])      # canli aletler: kanca aletle birlikte gizlenmez
    return kx, kz


def kutupsal(tablo, n=96, merkez=(0.0, 0.0)):
    """Kutupsal tablodan ((aci derece, yaricap), ...) kapali, yumusak cevre (cevrimsel kubik Hermite): n nokta, esit aci
    araligiyla (ring_prism'de ic ve dis cevre ayni acilarda oldugundan yuzler capraz dusmez)."""
    T = sorted(tablo)
    m = len(T)
    A = [t[0] for t in T] + [T[0][0] + 360.0]
    R = [t[1] for t in T] + [T[0][1]]
    egim = []
    for k in range(m + 1):
        ao, ro = (A[k - 1], R[k - 1]) if k > 0 else (A[m - 1] - 360.0, R[m - 1])
        an, rn = (A[k + 1], R[k + 1]) if k < m else (A[1] + 360.0, R[1])
        egim.append((rn - ro) / max(1e-9, an - ao))
    out = []
    for i in range(n):
        a = 360.0 * i / n
        aa = a if a >= A[0] else a + 360.0
        r = R[0]
        for k in range(m):
            if A[k] <= aa <= A[k + 1]:
                h = A[k + 1] - A[k]
                t = (aa - A[k]) / max(1e-9, h)
                t2, t3 = t * t, t * t * t
                r = ((2 * t3 - 3 * t2 + 1) * R[k] + (t3 - 2 * t2 + t) * h * egim[k] + (-2 * t3 + 3 * t2) * R[k + 1] + (t3 - t2) * h * egim[k + 1])
                break
        out.append((merkez[0] + r * math.cos(math.radians(a)), merkez[1] + r * math.sin(math.radians(a))))
    return out


def sarkik_halka(x, ust, y, A, B, r, mat, yassi=1.0, n=72, oynak=0.0, tohum=0, segs=8, ad="Halka"):
    """Kancaya asili kapali halka (kablo sarimi, ic lastik, zincir): damla bicimi (ustte dar, altta genis), XZ duzleminde.
    ust: eksen cizgisinin en ust noktasi; A yari genislik, B yari boy; r kesitin y yaricapi, r * yassi duzlem ici yaricapi.
    Doner: eksen noktalari."""
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        w = oynak * math.sin(3 * t + tohum * 1.7)
        pts.append((x + A * math.sin(t) * (1.0 - 0.16 * math.cos(t)) + w, y + oynak * 0.8 * math.sin(2 * t + tohum * 2.3), ust - B * (1.0 - math.cos(t)) + w * 0.5))
    yol_boru(pts, r, mat, segs=segs, kapali=True, ad=ad, yassi=yassi)
    return pts


# ---- anahtarlar
def kombine_anahtar(x, z, af, egim=0.0):
    """Kombine anahtar (bir ucu yildiz, bir ucu acik agiz), yildiz agzindan kancaya asili. af: agiz acikligi (metre); boy ve
    kalinlik ondan (8 mm -> 12 cm, 19 mm -> 23 cm). Dovme govde: ortada daralan sap, sapin ortasinda saten girinti (olcunun
    yazildigi yer), 15 derece donuk acik agiz, 12 koseli yildiz agiz. Parlak krom."""
    kx, kz = kanca(x, z, boy=0.026)
    krom = metal('#D2D6DB', 0.15, 0.45)
    saten = metal('#8F9398', 0.5, 0.9)
    L = 0.035 + af * 10.5
    Ro, ri, Rh = af * 0.78 + 0.0015, af * 0.56, af * 1.06 + 0.001
    kal_h, kal_g = 0.0035 + af * 0.22, 0.0028 + af * 0.10
    kok_ac("Ays_anahtar", (kx, ALET_Y - kal_h / 2.0, kz + TEL_R), (0, egim, 0))
    try:
        n = 48
        dis = [(Ro * math.cos(2 * math.pi * i / n), Ro * math.sin(2 * math.pi * i / n)) for i in range(n)]
        ic = [(ri * (1.0 - 0.07 * (0.5 + 0.5 * math.cos(12 * 2 * math.pi * i / n))) * math.cos(2 * math.pi * i / n),
               ri * (1.0 - 0.07 * (0.5 + 0.5 * math.cos(12 * 2 * math.pi * i / n))) * math.sin(2 * math.pi * i / n)) for i in range(n)]
        ring_prism(dis, ic, kal_h, krom, (0, 0, -ri), bevel=0.0009, seg=2, name="Yildiz_agiz")
        zt = -ri - Ro * 0.80                      # sapin ustu (yildiz agzin cidarinda)
        zc = -ri - (L - Ro - Rh)                  # acik agzin merkezi
        zb = zc + Rh * 0.70
        Ls = zt - zb
        w1, wm, w2 = af * 0.62 + 0.002, af * 0.48 + 0.0025, af * 0.72 + 0.002
        sag = [(w1 / 2, zt), (wm / 2, zt - 0.22 * Ls), (wm / 2, zt - 0.72 * Ls), (w2 / 2, zb)]
        prism(sag + [(-px, pz) for px, pz in reversed(sag)], kal_g, krom, (0, 0, 0), bevel=0.0009, seg=2, name="Anahtar_sap")
        prism(yuvarlak_dikdortgen(wm * 0.52, Ls * 0.50, wm * 0.25, 5), 0.0004, saten, (0, -kal_g / 2.0 - 0.0001, zt - 0.47 * Ls), bevel=0.0,
              name="Anahtar_girinti")
        h = af / 2.0
        c = math.sqrt(Rh * Rh - h * h)
        a0 = math.atan2(-c, h)
        a1 = math.pi - a0
        agiz = [(Rh * math.cos(a0 + (a1 - a0) * i / 30.0), Rh * math.sin(a0 + (a1 - a0) * i / 30.0)) for i in range(31)]
        d = af * 0.20
        agiz += [(-h, d * 0.4), (-h * 0.75, d), (h * 0.75, d), (h, d * 0.4)]
        ca, sa = math.cos(math.radians(15.0)), math.sin(math.radians(15.0))
        prism([(px * ca - pz * sa, px * sa + pz * ca) for px, pz in agiz], kal_h * 0.85, krom, (0, 0, zc), bevel=0.0009, seg=2, name="Acik_agiz")
    finally:
        kok_kapat()
    return kx, kz


def anahtar_takimi(x, z, boylar, adim=0.05, kod=None, pano=None):
    """Kombine anahtar takimi: soldan saga buyuyen, her biri kendi kancasinda (boylar: agiz acikliklari, mm). kod verilirse her
    anahtar canli alet olarak kaydedilir (kod1, kod2, ...; ayni grup: tiklanan anahtar komsularini da hafifce iter)."""
    for i, af in enumerate(boylar):
        if kod:
            _ayh_asili("%s%d" % (kod, i + 1), "metal", pano, kombine_anahtar, x + i * adim, z, af * 0.001,
                       egim=0.012 * math.sin(i * 2.3 + x * 7.0), grup=kod)
        else:
            kombine_anahtar(x + i * adim, z, af * 0.001, egim=0.012 * math.sin(i * 2.3 + x * 7.0))


# ---- cekic
def cekic(x, z):
    """Catal cekic, basinin yanaklari iki kancanin (yan yana iki delik) ustunde, sapi aralarindan asagi sarkar. Dovme bas:
    sekizgen boyun, pahli vurma yuzu (parlamis), kivrik catal, yanak; gozden cikan sap ucu ve celik kama; ceviz sap
    (kavrama yerinde sisen, ucu genisleyen torna profil)."""
    kx, kz = kanca(x, z, boy=0.047)
    kanca(kx + PANO_ADIM, kz, boy=0.047)
    govde = asinmis_metal('#34373B', '#C2C6CB', 0.38)
    kok_ac("Ays_cekic", (kx + PANO_ADIM / 2.0, ALET_Y - 0.014, kz + TEL_R + 0.017), (0, 0, 0))
    try:
        prism([(-0.015, -0.017), (0.015, -0.017), (0.016, -0.008), (0.014, 0.012), (0.010, 0.017), (-0.010, 0.017), (-0.014, 0.012), (-0.016, -0.008)],
              0.026, govde, (0, 0, 0), bevel=0.003, seg=2, name="Cekic_yanak")
        cyl(0.0105, 0.024, govde, (0.024, 0, 0.001), axis='X', bevel=0.001, segs=8, seg=2, name="Cekic_boyun")
        cyl(0.0135, 0.014, govde, (0.041, 0, 0.001), axis='X', bevel=0.0025, segs=28, seg=2, name="Cekic_kafa")
        cyl(0.0105, 0.0008, metal('#C9CDD2', 0.20, 0.8), (0.0483, 0, 0.001), axis='X', bevel=0.0, segs=28, name="Cekic_yuz")
        prism([(-0.012, 0.016), (-0.030, 0.015), (-0.047, 0.007), (-0.059, -0.008), (-0.066, -0.026), (-0.060, -0.022), (-0.050, -0.008),
               (-0.038, 0.000), (-0.024, 0.002), (-0.012, -0.004)], 0.022, govde, (0, 0, 0), bevel=0.002, seg=2, name="Cekic_catal")
        lathe([(0.0, 0.0185), (0.0085, 0.0185), (0.0090, 0.016), (0.0090, -0.030), (0.0086, -0.090), (0.0105, -0.160), (0.0125, -0.220),
               (0.0128, -0.270), (0.0136, -0.292), (0.0110, -0.302), (0.0, -0.304)],
              ahsap('#6A4526', '#B8894E', 0.45, 'Z', 12.0, 0.25, 0.7), (0, 0, 0), sub=1, segs=24, name="Cekic_sap")
        box((0.012, 0.0026, 0.0016), metal('#B9BDC2', 0.3), (0, 0, 0.0190), rot=(0, 0, 0.5), bevel=0.0, name="Cekic_kama")
    finally:
        kok_kapat()
    return kx, kz


# ---- pense
def pense(x, z, renk='#B3261E', uzun=False, acik=7.0):
    """Pense, mafsalinin altindan kancaya asili (kanca iki sapin arasinda): ust uste binen iki dovme parca (her biri cene +
    capraz sap), mafsal pimi, cenelerde disler ve kesici oyuk, saplarda kaucuk kilif. uzun: kargaburun (ince, uzun cene)."""
    kx, kz = kanca(x, z, boy=0.030)
    celik = asinmis_metal('#4A4D52', '#C6CACF', 0.36)
    kilif = plastik(renk, 0.55)
    a = math.radians(acik)
    jl = 0.074 if uzun else 0.058
    cene = [(0.0005, 0.010), (0.0030, 0.014), (0.0030, 0.019), (0.0005, 0.023)]
    adim = 0.004
    nd = int((jl - 0.028) / adim)
    for k in range(nd):
        cene += [(0.0005, 0.026 + k * adim), (0.0017, 0.026 + (k + 0.5) * adim)]
    cene += [(0.0005, jl), (0.0030 if uzun else 0.0052, jl), (0.0080 if uzun else 0.0105, 0.020), (0.0118, 0.006), (0.0118, -0.004), (0.0060, -0.0125)]
    sap = [(-0.0015, -0.014), (-0.0115, -0.045), (-0.0165, -0.085), (-0.0185, -0.140), (-0.0275, -0.140), (-0.0255, -0.085),
           (-0.0205, -0.045), (-0.0125, -0.012), (-0.0115, 0.0), (-0.0080, 0.008), (-0.0020, 0.0115)]
    pz = kz + TEL_R + 0.0140
    for s in (1, -1):
        kok_ac("Ays_pense", (kx, ALET_Y - 0.0046 - s * 0.00225, pz), (0, s * a, 0))
        try:
            prism([(s * px, pz_) for px, pz_ in cene + sap], 0.0045, celik, (0, 0, 0), bevel=0.0009, seg=2, name="Pense_yari")
            yol = egri([(s * -0.0165, 0.0, -0.052), (s * -0.0208, 0.0, -0.085), (s * -0.0230, 0.0, -0.120), (s * -0.0230, 0.0, -0.147)], 8)
            yol_boru(yol, 0.0052, kilif, segs=12, ad="Pense_kilif", yassi=1.32,
                     r_fn=lambda t: 1.10 if t < 0.05 else (1.0 - 0.45 * yumusak(0.90, 1.0, t)))
        finally:
            kok_kapat()
    cyl(0.0044, 0.0106, metal('#B9BDC2', 0.25, 0.7), (kx, ALET_Y - 0.0046, pz), axis='Y', bevel=0.0009, segs=16, seg=2, name="Pense_pim")
    return kx, kz


# ---- tornavidalar
def tornavida(x, z, renk, tur='saydam', uc='duz', mil=0.11, r=0.0125, boy=0.095):
    """Tornavida, sapi yukarida, alti z'de (askiligin ustune oturur), mili asagi. Sap: alti boyunlu, 6 yivli govde, kubbe tepe.
    tur 'saydam': renkli saydam asetat sap, icinde koyu gobek (klasik atolye tornavidasi); 'ikili': iki tonlu (renkli govde,
    siyah kaucuk kavrama). uc: 'duz' (yassi agiz) | 'yildiz' (konik uc). Milin ucu karartilmis."""
    y = PY - 0.024
    cel = metal('#C2C6CB', 0.22, 0.5)
    kara = metal('#3A3D42', 0.4)

    def profil(v):
        if v < 0.08:
            return 0.52 + 0.10 * (v / 0.08)
        if v < 0.20:
            return 0.62 + 0.38 * yumusak(0.08, 0.20, v)
        if v < 0.80:
            return 1.0 - 0.07 * math.sin(math.pi * (v - 0.20) / 0.60)
        return max(0.03, math.sqrt(max(0.0, 1.0 - ((v - 0.80) / 0.20) ** 2)))

    def sap_fn(v0, v1, olcek):
        def fn(u, v):
            vv = v0 + (v1 - v0) * v
            a = 2 * math.pi * u
            yiv = 0.09 * yumusak(0.20, 0.30, vv) * (1.0 - yumusak(0.74, 0.84, vv))
            rr = r * olcek * profil(vv) * (1.0 - yiv * (0.5 + 0.5 * math.cos(6 * a)))
            return (x + rr * math.cos(a), y + rr * math.sin(a), z + vv * boy)
        return fn
    if tur == 'saydam':
        ag(sap_fn(0.0, 1.0, 1.0), 36, 22, cam_isikli(renk, 0.06), kapali_u=True, ad="Tornavida_sap")
        cyl(r * 0.40, boy * 0.66, plastik(renk, 0.35), (x, y, z + boy * 0.42), bevel=r * 0.15, segs=12, seg=2, name="Tornavida_gobek")
    else:
        ag(sap_fn(0.0, 1.0, 1.0), 36, 22, plastik(renk, 0.42, 0.2), kapali_u=True, ad="Tornavida_sap")
        ag(sap_fn(0.26, 0.76, 1.035), 36, 10, plastik('#1C1D21', 0.7), kapali_u=True, ad="Tornavida_kavrama")
    cyl(r * 0.58, 0.004, cel, (x, y, z + 0.0022), bevel=0.0008, segs=16, seg=2, name="Tornavida_bilezik")
    rm = 0.0027
    cyl(rm, mil, cel, (x, y, z + 0.002 - mil / 2.0), bevel=0.0, segs=10, name="Tornavida_mil")
    zu = z + 0.002 - mil
    if uc == 'duz':
        prism([(-rm, 0.004), (rm, 0.004), (rm * 1.3, -0.011), (-rm * 1.3, -0.011)], 0.0013, kara, (x, y, zu), bevel=0.0, name="Tornavida_uc")
    else:
        boru((x, y, zu + 0.003), (x, y, zu - 0.009), rm, kara, segs=10, r2=0.0007)


def tornavida_askisi(x, z, liste, adim=0.05):
    """Tornavida askiligi: boyali sac raf (yatay tabla, on dudak, panoya iki vidayla tutturulmus arka kanat). Tornavidalar
    tablanin deliklerinden gecer, saplari tablaya oturur. x: ilk tornavidanin deligi, z: tablanin ust yuzu (delik hizasina
    oturur). liste: [(renk, tur, uc, mil boyu)]."""
    kx, kz = pano_delik(x, z)
    n = len(liste)
    xa, xb = kx - 0.030, kx + (n - 1) * adim + 0.030
    sac = sac_boya('#46525E', 0.45, 0.45)
    kutu(xa, xb, PY - 0.047, PY - 0.0004, kz - 0.002, kz, sac, bevel=0.0006, seg=2)
    kutu(xa, xb, PY - 0.047, PY - 0.0452, kz - 0.011, kz, sac, bevel=0.0006, seg=2)
    kutu(xa, xb, PY - 0.0022, PY - 0.0004, kz - 0.002, kz + 0.036, sac, bevel=0.0006, seg=2)
    vida = metal('#A9ADB2', 0.32, 0.8)
    for vx in (xa + 0.0175, xb - 0.0175):
        dx, dz = pano_delik(vx, kz + PANO_ADIM)
        cyl(0.0046, 0.002, vida, (dx, PY - 0.0030, dz), axis='Y', bevel=0.0007, segs=12)
    for i, (renk, tur, uc, mil) in enumerate(liste):
        tornavida(kx + i * adim, kz, renk, tur, uc, mil)
    return kx, kz


# ---- testere
TESTERE_KABZA = ((0.0, 0.078), (25.0, 0.080), (48.0, 0.086), (70.0, 0.074), (90.0, 0.068), (112.0, 0.066), (135.0, 0.064), (158.0, 0.053),
                 (180.0, 0.049), (202.0, 0.051), (222.0, 0.068), (240.0, 0.076), (258.0, 0.071), (275.0, 0.069), (300.0, 0.073), (325.0, 0.083),
                 (345.0, 0.080))      # (aci, yaricap): tutma deliginin merkezinden; 135 ve 222-240 derecede ust ve alt boynuz


def testere(x, z, boy=0.40):
    """El testeresi, yatay: kabzasinin tutma deligi bir kancada, bicaginin dis kenari uca yakin ikinci bir kancanin ustunde
    (ikinci kanca en yakin delik sirasina oturur; testere ona degecek kadar, birkac derece egik durur). Kapali ahsap kabza
    (tutma delikli, boynuzlu), uc pirinc vida, sac bicak: alt kenarda dis sirasi, yuzunde hafif pas ve daglama madalyon."""
    k1x, k1z = kanca(x, z, boy=0.038)
    b = 0.044                                     # tutma deliginin yari boyu (delik merkezi kancanin b altinda)
    x0, x1 = 0.038, 0.038 + boy                   # bicak (yerel x)
    dis_adim, dis_derin = 0.0045, 0.0032

    def alt(px):                                  # bicagin alt kenari (dis dipleri)
        return -0.100 + 0.010 * (px - x0) / (x1 - x0)
    k2x0 = k1x + x1 - 0.085
    k2x = pano_delik(k2x0, z)[0]
    zw = k1z + TEL_R + alt(k2x - k1x) - dis_derin         # bicagin o noktadaki alt ucu (egimsiz)
    k2z = pano_delik(k2x, zw - TEL_R - PANO_ADIM / 2.0)[1]
    egim = math.asin(max(0.0, min(0.2, (zw - TEL_R - k2z) / (k2x - k1x))))
    kanca(k2x, k2z, boy=0.032)
    kok_ac("Ays_testere", (k1x, ALET_Y - 0.011, k1z + TEL_R), (0, egim, 0))
    try:
        pts = [(x0, 0.004), (x1, -0.054), (x1 + 0.004, -0.066), (x1, alt(x1))]
        px = x1 - dis_adim
        while px > 0.080:
            pts += [(px + dis_adim * 0.25, alt(px) - dis_derin), (px, alt(px))]
            px -= dis_adim
        pts += [(x0, alt(x0))]
        prism(pts, 0.0011, pasli_celik('#B4B8BD', 0.30, 0.5), (0, 0, 0), bevel=0.0, name="Testere_bicak")
        # daglama madalyon (yazi yok: dile bagli metin resme gomulmez) ve iki cizgi
        iz = duz('#5E6267', 0.55)
        n = 40
        ring_prism([(0.034 * math.cos(2 * math.pi * i / n), 0.015 * math.sin(2 * math.pi * i / n)) for i in range(n)],
                   [(0.031 * math.cos(2 * math.pi * i / n), 0.0125 * math.sin(2 * math.pi * i / n)) for i in range(n)],
                   0.0003, iz, (x0 + boy * 0.36, -0.00055, -0.052), bevel=0.0, name="Testere_daglama")
        for dz in (-0.004, 0.004):
            box((0.036, 0.0003, 0.0022), iz, (x0 + boy * 0.36, -0.00055, -0.052 + dz), bevel=0.0)
        n = 96
        ring_prism(kutupsal(TESTERE_KABZA, n), [(0.026 * math.cos(2 * math.pi * i / n), b * math.sin(2 * math.pi * i / n)) for i in range(n)],
                   0.022, ahsap('#5E3C1E', '#B07E46', 0.45, 'Z', 11.0, 0.3, 0.8), (0, 0, -b), bevel=0.0035, seg=3, name="Testere_kabza")
        pir = metal('#B9A56A', 0.32, 0.8)
        for vx, vz in ((0.048, -0.010), (0.057, -0.045), (0.046, -0.080)):
            cyl(0.0058, 0.0236, pir, (vx, 0, vz), axis='Y', bevel=0.0012, segs=16, seg=2, name="Testere_vida")
            box((0.0085, 0.0240, 0.0011), duz('#4A3A1E', 0.6), (vx, 0, vz), rot=(0, 0.5 + vz * 30.0, 0), bevel=0.0)
    finally:
        kok_kapat()
    return k1x, k1z


# ---- serit metre
def serit_metre(x, z):
    """Serit metre, bilek ipinden kancaya asili: sari govde, cevresinde siyah kaucuk tampon kusagi, onunde etiket diski,
    ustunde kilit dugmesi, alt kosesinden cikan serit ucu ve celik kancasi."""
    kx, kz = kanca(x, z, boy=0.036)
    cx, cz, y = kx, kz - 0.062, ALET_Y - 0.0185
    sari, siyah = plastik('#E2B21E', 0.38, 0.25), plastik('#1C1D21', 0.65)
    prism(yuvarlak_dikdortgen(0.074, 0.068, 0.024), 0.030, sari, (cx, y, cz), bevel=0.004, seg=3, name="Metre_govde")
    prism(yuvarlak_dikdortgen(0.079, 0.073, 0.0265), 0.017, siyah, (cx, y, cz), bevel=0.003, seg=2, name="Metre_tampon")
    cyl(0.021, 0.0012, siyah, (cx - 0.002, y - 0.0153, cz + 0.001), axis='Y', bevel=0.0, segs=32, name="Metre_etiket")
    cyl(0.0135, 0.0012, metal('#C6CACF', 0.3), (cx - 0.002, y - 0.0158, cz + 0.001), axis='Y', bevel=0.0, segs=28)
    rb((0.016, 0.013, 0.009), plastik('#B3261E', 0.4), (cx + 0.014, y - 0.004, cz + 0.0375), r=0.003)
    box((0.012, 0.019, 0.0012), duz('#F0D03A', 0.45), (cx + 0.0425, y, cz - 0.0290), bevel=0.0)
    box((0.0015, 0.021, 0.013), metal('#C6CACF', 0.3), (cx + 0.0488, y, cz - 0.0345), bevel=0.0)
    yol_boru(egri([(cx - 0.006, y, cz + 0.0335), (kx - 0.0065, y, kz - 0.011), (kx, y, kz + TEL_R + 0.0013), (kx + 0.0065, y, kz - 0.011),
                   (cx + 0.006, y, cz + 0.0335)], 8), 0.0013, siyah, segs=6, ad="Metre_ipi")
    return kx, kz


# ---- su terazisi
def su_terazisi(x, z, L=0.5):
    """Su terazisi, iki kancanin ustunde yatay durur (x, z: sol kancanin deligi). Aluminyum I profil (alt ve ust basluk, ince
    govde; govdesi sari boyali), uclarda kaucuk kapak, ustte yatay ve iki yanda dik kabarcik tupu: cam tup, icinde sari
    yesil sivi, kabarcik ve iki olcu cizgisi."""
    k1x, kz = kanca(x, z, boy=0.047)
    k2x, _ = kanca(k1x + round(L * 0.62 / PANO_ADIM) * PANO_ADIM, kz, boy=0.047)
    xc, zc, y = (k1x + k2x) / 2.0, kz + TEL_R + 0.026, ALET_Y - 0.0125
    al = aluminyum('#C6C9CD', 0.34)
    box((L, 0.018, 0.050), al, (xc, y, zc), bevel=0.001, seg=2, name="Terazi_govde")
    for s in (-1, 1):
        box((L, 0.025, 0.006), al, (xc, y, zc + s * 0.023), bevel=0.0012, seg=2, name="Terazi_basluk")
        box((0.012, 0.027, 0.055), plastik('#1C1D21', 0.65), (xc + s * (L / 2.0 + 0.004), y, zc), bevel=0.003, seg=2, name="Terazi_kapak")
    box((L - 0.02, 0.0006, 0.038), sac_boya('#D9A91E', 0.4, 0.25), (xc, y - 0.0093, zc), bevel=0.0, name="Terazi_boya")
    koyu, cizgi = duz('#131416', 0.5), duz('#16171A', 0.5)
    g = cam_isikli('#F2F6F0', 0.03)
    sivi, kabarcik = M('#C6EE3A', 0.15, 0.3, 0.45), duz('#F6FBE6', 0.2)
    box((0.062, 0.0204, 0.019), koyu, (xc, y - 0.0002, zc + 0.0095), bevel=0.0, name="Terazi_pencere")
    cyl(0.0064, 0.050, g, (xc, y - 0.0045, zc + 0.0095), axis='X', bevel=0.002, segs=16, seg=2, name="Terazi_tup")
    cyl(0.0046, 0.044, sivi, (xc, y - 0.0045, zc + 0.0095), axis='X', bevel=0.0, segs=12)
    sph(0.0030, kabarcik, (xc + 0.0015, y - 0.0045, zc + 0.0118), scale=(1.9, 1.0, 0.7))
    for s in (-1, 1):
        torus(0.0066, 0.0005, cizgi, (xc + s * 0.0075, y - 0.0045, zc + 0.0095), axis='X', seg=16, rseg=4)
        px = xc + s * L * 0.36
        cyl(0.0150, 0.0204, koyu, (px, y - 0.0002, zc), axis='Y', bevel=0.0, segs=28, name="Terazi_pencere")
        torus(0.0152, 0.0016, plastik('#B3261E', 0.45), (px, y - 0.0104, zc), axis='Y', seg=32, rseg=6)
        cyl(0.0052, 0.025, g, (px, y - 0.0045, zc), bevel=0.0018, segs=16, seg=2, name="Terazi_tup")
        cyl(0.0037, 0.021, sivi, (px, y - 0.0045, zc), bevel=0.0, segs=12)
        sph(0.0026, kabarcik, (px, y - 0.0045, zc + 0.0075), scale=(0.8, 1.0, 1.4))
    return k1x, kz


# ---- lastikler
def sibop(p0, yon, boy=0.036):
    """Ic lastik sibobu: p0'dan yon dogrultusunda; pirinc govde, somun, siyah kapak."""
    v = Vector(yon).normalized()
    p1 = tuple(Vector(p0) + v * boy)
    pir = metal('#B9A56A', 0.32, 0.6)
    boru(p0, ara(p0, p1, 0.74), 0.0028, pir, segs=10)
    boru(ara(p0, p1, 0.16), ara(p0, p1, 0.28), 0.0050, pir, segs=6)
    boru(ara(p0, p1, 0.70), p1, 0.0037, plastik('#1C1D21', 0.5), segs=10)


def dis_lastik(x, z, R=0.280, r=0.021):
    """Yedek dis lastik (bisiklet), kalin bir kancada ust ic kenarindan asili: kaucuk govde, sirtinda uc sira dis (orta sira
    ve iki omuz sirasi, saskin), yanaginda acik renkli ince serit. Icinde ayni kancada sarkan ic lastik (sibobu ile)."""
    kx, kz = kanca(x, z, boy=0.082, uc=0.014, r=0.003)
    ust = kz + 0.003
    cz, y = ust - (R - r), ALET_Y - 0.0245
    kc = kaucuk()
    torus(R, r, kc, (kx, y, cz), axis='Y', seg=112, rseg=14, rz=0.0195, name="Dis_lastik")
    n = 88
    liste = []
    for i in range(n):
        for sira, (dy, rr, boyut) in enumerate(((0.0, R + r + 0.0012, (0.0115, 0.0100, 0.0050)), (-0.0125, R + r * 0.72 + 0.0012, (0.0090, 0.0075, 0.0045)),
                                                 (0.0125, R + r * 0.72 + 0.0012, (0.0090, 0.0075, 0.0045)))):
            a = 2 * math.pi * (i + (0.5 if sira else 0.0)) / n
            ca, sa = math.cos(a), math.sin(a)
            liste.append(((kx + rr * ca, y + dy, cz + rr * sa), boyut, [[-sa, 0.0, ca], [0.0, 1.0, 0.0], [ca, 0.0, sa]]))
    kutular(liste, kc, ad="Lastik_disleri", bevel=0.0)
    torus(R - 0.004, 0.0013, duz('#C9B88E', 0.7), (kx, y - 0.0192, cz), axis='Y', seg=96, rseg=6, name="Lastik_serit")
    # ic lastik: havasi inik, yassi kesit; ayni kancada, dis lastigin onunde
    yi = y - 0.0195 - 0.0085
    ic_lastik_halka(kx, ust, yi, 0.165, 0.205, 215.0, tohum=3)
    return kx, kz


def ic_lastik_halka(x, ust, y, A, B, sibop_aci, tohum=0):
    """Kancadan sarkan havasi inik ic lastik (damla bicimi, yassi kesit) ve sibobu. ust: kancanin ust yuzu."""
    ry, rd = 0.0065, 0.0125
    pts = sarkik_halka(x, ust + rd, y, A, B, ry, kaucuk(), yassi=rd / ry, n=80, oynak=0.003, tohum=tohum, segs=10, ad="Ic_lastik")
    i = int(len(pts) * ((90.0 - sibop_aci) % 360.0) / 360.0) % len(pts)
    p = pts[i]
    mer = (x, y, ust + rd - B)
    yon = (mer[0] - p[0], 0.0, mer[2] - p[2])
    u = Vector(yon).normalized()
    sibop((p[0] + u.x * rd * 0.7, y, p[2] + u.z * rd * 0.7), yon)


def ic_lastikler(x, z):
    """Bir kancada ust uste asili iki yedek ic lastik (sibobu ile)."""
    kx, kz = kanca(x, z, boy=0.050, uc=0.012, r=0.003)
    ust = kz + 0.003
    ic_lastik_halka(kx, ust, ALET_Y - 0.0075, 0.150, 0.172, 200.0, tohum=1)
    ic_lastik_halka(kx + 0.004, ust, ALET_Y - 0.0225, 0.128, 0.150, 150.0, tohum=5)
    return kx, kz


def zincir(x, z, boy=0.42):
    """Kancaya asili yedek bisiklet zinciri (dar, uzun halka): makara ekseni ve on yuzde sirali dis baklalar; yagli koyu celik."""
    kx, kz = kanca(x, z, boy=0.030)
    y = ALET_Y - 0.0045
    m = asinmis_metal('#2E3034', '#A9ADB2', 0.34)
    pts = sarkik_halka(kx, kz + TEL_R + 0.0022, y, 0.011, boy / 2.0, 0.0022, m, yassi=1.0, n=90, segs=6, ad="Zincir")
    yol_tekrar(pts + [pts[0]], lambda i: (0.0, -1.0, 0.0), 0.0127, (0.0108, 0.0074, 0.0012), m, ad="Zincir_bakla", kayma=0.0022)
    return kx, kz


# ---- kablo
def kablo_kangali(x, z):
    """Kangal yapilmis turuncu uzatma kablosu, kalin bir kancada: sarimlar ayri ayri halkalar (dokuz sarim, uc sira uc kat;
    her biri biraz farkli boyda ve yerde), iki cirt bantla bagli; bir ucunda fis (govde, gerilim alma konisi, iki pim),
    obur ucunda priz basligi."""
    kx, kz = kanca(x, z, boy=0.072, uc=0.014, r=0.003)
    ust = kz + 0.003
    m = plastik('#E8731C', 0.45, 0.1)
    siyah = plastik('#1C1D21', 0.55)
    rk = 0.0045
    y0 = ALET_Y - 0.0165
    A0, B0 = 0.098, 0.116
    for i in range(9):
        sy, sr = i % 3 - 1, i // 3
        dr = sr * 0.0088
        sarkik_halka(kx + 0.002 * math.sin(i * 2.1), ust + rk + dr, y0 + sy * 0.0090 + 0.0012 * math.sin(i * 1.9),
                     A0 + dr + 0.0025 * math.sin(i * 2.7), B0 + dr + 0.002 * math.cos(i * 1.3), rk, m, n=72, oynak=0.0016, tohum=i, segs=8, ad="Kablo_sarim")
    # cirt bantlar: demetin kesitini saran iki halka (alt yanlarda)
    for aci in (128.0, 236.0):
        t = math.radians(aci)
        A, B = A0 + 0.0088, B0 + 0.0088
        c = (kx + A * math.sin(t) * (1.0 - 0.16 * math.cos(t)), y0, ust + rk + 0.0088 - B * (1.0 - math.cos(t)))
        nx_, nz_ = math.sin(t), math.cos(t)          # demetin disa dogru (duzlem ici) normali, yaklasik
        yol_boru([(c[0] + nx_ * 0.0152 * math.cos(2 * math.pi * k / 20.0), c[1] + 0.0172 * math.sin(2 * math.pi * k / 20.0),
                   c[2] + nz_ * 0.0152 * math.cos(2 * math.pi * k / 20.0)) for k in range(20)], 0.0020, siyah, segs=6, kapali=True, ad="Cirt_bant")
    # fisli uc (sagda asagi sarkar)
    zf = ust - 0.292
    yol_boru(egri([(kx + 0.070, y0 - 0.009, ust - 0.222), (kx + 0.084, y0 - 0.006, ust - 0.255), (kx + 0.080, y0 - 0.005, zf)], 8), rk, m, segs=8, ad="Kablo")
    boru((kx + 0.080, y0 - 0.005, zf + 0.002), (kx + 0.080, y0 - 0.005, zf - 0.018), 0.0048, siyah, segs=12, r2=0.0075)
    rb((0.034, 0.022, 0.038), siyah, (kx + 0.080, y0 - 0.005, zf - 0.036), r=0.007)
    for s in (-1, 1):
        cyl(0.0022, 0.018, metal('#C6CACF', 0.25), (kx + 0.080 + s * 0.0095, y0 - 0.005, zf - 0.063), bevel=0.0008, segs=10, seg=2)
    # prizli uc (solda, kisa)
    zp = ust - 0.262
    yol_boru(egri([(kx - 0.072, y0 + 0.006, ust - 0.218), (kx - 0.083, y0 + 0.004, ust - 0.240), (kx - 0.080, y0 + 0.003, zp)], 8), rk, m, segs=8, ad="Kablo")
    boru((kx - 0.080, y0 + 0.003, zp + 0.002), (kx - 0.080, y0 + 0.003, zp - 0.014), 0.0048, siyah, segs=12, r2=0.0080)
    rb((0.038, 0.026, 0.046), m, (kx - 0.080, y0 + 0.003, zp - 0.036), r=0.008)
    box((0.030, 0.0262, 0.008), siyah, (kx - 0.080, y0 + 0.003, zp - 0.056), bevel=0.0)
    return kx, kz


# ---- raflar, kavanozlar, raf esyalari
def raf(x0, x1, z, derin=0.105):
    """Kucuk ahsap raf (z: ust yuzu), iki metal L braketin ustunde: braketin dik kolu panoya iki vidayla (deliklere) bagli,
    yatay kolu tablanin altinda, arada capraz payanda."""
    kutu(x0, x1, PY - derin, PY - 0.0008, z - 0.016, z, ahsap('#5A3A1E', '#9A6A3A', 0.6, 'X', 12.0, 0.05, 0.8), bevel=0.003, seg=2)
    sac = sac_boya('#C9CBC6', 0.4, 0.5)
    vida = metal('#8E9196', 0.35, 0.8)
    for xb in (x0 + 0.035, x1 - 0.035):
        kx, kz = pano_delik(xb, z - 0.040)
        kutu(kx - 0.010, kx + 0.010, PY - 0.0026, PY - 0.0004, z - 0.092, z - 0.016, sac, bevel=0.0007, seg=2)
        kutu(kx - 0.010, kx + 0.010, PY - derin + 0.012, PY - 0.0004, z - 0.0185, z - 0.016, sac, bevel=0.0007, seg=2)
        boru((kx, PY - 0.0035, z - 0.082), (kx, PY - derin + 0.022, z - 0.0195), 0.0032, sac, segs=8)
        for dz in (0.0, -PANO_ADIM):
            cyl(0.0044, 0.002, vida, (kx, PY - 0.0034, kz + dz), axis='Y', bevel=0.0007, segs=12)


def kavanoz(x, y, z, r=0.031, boy=0.085, kapak='#B3261E', icerik=0, dolu=0.5, tohum=0):
    """Vidalik cam kavanoz (z: tabani): omuzlu cam govde, renkli sac kapak, icinde hirdavat yigini ve ustunde tek tek
    parcalar (icerik 0: somun, 1: vida, 2: pul), onunde bant etiket (yazisiz)."""
    lathe([(0.0, boy), (r * 0.80, boy), (r * 0.82, boy - 0.010), (r * 0.97, boy - 0.019), (r, boy - 0.030), (r, 0.006), (r * 0.93, 0.0), (0.0, 0.0)],
          cam_isikli('#E9F1ED', 0.03), (x, y, z), sub=1, segs=28, name="Kavanoz")
    renk = ('#9A9DA1', '#B9A56A', '#6E7176')[icerik % 3]
    hf = (boy - 0.035) * dolu
    cyl(r * 0.83, hf, hirdavat_mat(renk), (x, y, z + 0.006 + hf / 2.0), bevel=0.0, segs=18, name="Kavanoz_dolgu")
    pm = metal(renk, 0.3, 0.6)
    for k in range(9):
        a, d = 2 * math.pi * _rs(k, tohum, 1), r * 0.62 * math.sqrt(_rs(k, tohum, 2))
        p = (x + d * math.cos(a), y + d * math.sin(a), z + 0.006 + hf + 0.001 + 0.004 * _rs(k, tohum, 3))
        rot = (1.2 * (_rs(k, tohum, 4) - 0.5), 1.2 * (_rs(k, tohum, 5) - 0.5), 6.28 * _rs(k, tohum, 6))
        if icerik % 3 == 0:
            cyl(0.0052, 0.0036, pm, p, rot=rot, bevel=0.0, segs=6, name="Somun")
        elif icerik % 3 == 1:
            cyl(0.0016, 0.018, pm, p, rot=(1.57 + rot[0] * 0.4, 0.0, rot[2]), bevel=0.0, segs=6, name="Vida")
            sph(0.0032, pm, (p[0] + 0.009 * math.sin(rot[2]), p[1] - 0.009 * math.cos(rot[2]), p[2]), scale=(1.0, 1.0, 0.6))
        else:
            torus(0.0048, 0.0013, pm, p, rot=rot, seg=14, rseg=5, rz=0.0006, name="Pul")
    cyl(r * 0.86, 0.014, sac_boya(kapak, 0.4, 0.35), (x, y, z + boy + 0.005), bevel=0.002, segs=28, seg=2, name="Kavanoz_kapak")
    rr = r * 1.0 + 0.0003
    ag(lambda u, v: (x + rr * math.sin((u - 0.5) * 1.1), y - rr * math.cos((u - 0.5) * 1.1), z + 0.022 + v * 0.020), 8, 1, kagit('#E6DCC2'), ad="Kavanoz_etiket")


def kavanoz_rafi(x, z, n=3, adim=0.078, kapaklar=('#B3261E', '#2F5E8C', '#3E6B4A', '#D9A91E')):
    """Raf (z: ust yuzu) ve ustunde n vidalik kavanoz (farkli doluluk, icerik ve kapak rengi)."""
    raf(x, x + (n - 1) * adim + 0.090, z)
    for i in range(n):
        kavanoz(x + 0.045 + i * adim, PY - 0.055, z, kapak=kapaklar[i % len(kapaklar)], icerik=i, dolu=0.38 + 0.4 * _rs(i, int(abs(x) * 100)),
                tohum=i + int(abs(x) * 100))


def sprey(x, y, z):
    """Zincir yagi spreyi (z: tabani): boyali teneke govde, acik renk etiket kusagi ve renkli serit (yazisiz), kubbe ust,
    kirmizi dugme ve ince puskurtme borusu."""
    lathe([(0.0, 0.150), (0.011, 0.150), (0.013, 0.146), (0.0235, 0.138), (0.0255, 0.130), (0.0255, 0.004), (0.0235, 0.0), (0.0, 0.0)],
          plastik('#2E5F8C', 0.3, 0.5), (x, y, z), sub=1, segs=28, name="Sprey")
    cyl(0.0256, 0.052, plastik('#E8E2D6', 0.45), (x, y, z + 0.066), bevel=0.0, segs=28, name="Sprey_etiket")
    cyl(0.0258, 0.008, plastik('#E2A21E', 0.4), (x, y, z + 0.098), bevel=0.0, segs=28)
    cyl(0.012, 0.004, metal('#C6CACF', 0.3), (x, y, z + 0.150), bevel=0.001, segs=20)
    cyl(0.0085, 0.017, plastik('#B3261E', 0.4), (x, y, z + 0.159), bevel=0.002, segs=16, seg=2)
    boru((x + 0.006, y - 0.004, z + 0.162), (x + 0.050, y - 0.012, z + 0.166), 0.0011, plastik('#C9342A', 0.4), segs=6)


def tamir_kiti(x, y, z):
    """Lastik tamir kiti (z: tabani): yesil teneke kutu (kapak cizgisi, onunde acik etiket ve yama simgesi: yazisiz), ustunde
    yuvarlak kaucuk yama ve yaninda yapistirici tupu."""
    sac = sac_boya('#3E6B4A', 0.4, 0.4)
    rb((0.088, 0.058, 0.026), sac, (x, y, z + 0.013), r=0.006)
    box((0.0885, 0.0585, 0.0012), duz('#22402C', 0.6), (x, y, z + 0.0185), bevel=0.0)
    box((0.050, 0.0006, 0.013), kagit('#EDE6D2'), (x - 0.006, y - 0.0292, z + 0.0095), bevel=0.0)
    cyl(0.0045, 0.0008, duz('#C8452F', 0.5), (x - 0.020, y - 0.0296, z + 0.0095), axis='Y', bevel=0.0, segs=16)
    cyl(0.013, 0.0016, kaucuk(), (x + 0.012, y + 0.004, z + 0.0268), bevel=0.0, segs=24)
    cyl(0.0085, 0.0018, duz('#D9772B', 0.6), (x + 0.012, y + 0.004, z + 0.0285), bevel=0.0, segs=20)
    boru((x + 0.058, y - 0.020, z + 0.007), (x + 0.094, y + 0.012, z + 0.007), 0.0068, aluminyum('#C9CCD0', 0.3), segs=12, r2=0.0050)
    boru((x + 0.094, y + 0.012, z + 0.007), (x + 0.102, y + 0.019, z + 0.007), 0.0045, plastik('#B3261E', 0.4), segs=10)


def kucuk_raf(x, z):
    """Sag panodaki bakim rafi (x: sol ucu, z: ust yuzu): zincir yagi spreyi, lastik tamir kiti ve bir vidalik kavanoz."""
    raf(x, x + 0.32, z)
    sprey(x + 0.042, PY - 0.052, z)
    tamir_kiti(x + 0.135, PY - 0.058, z)
    kavanoz(x + 0.272, PY - 0.055, z, r=0.029, boy=0.078, kapak='#D9A91E', icerik=2, dolu=0.55, tohum=11)


def parca_kutulari(x, z, n=3, adim=0.115):
    """Panoya asili plastik parca kutulari (on agzi acik, egik dudakli; x: ilk kutunun merkezi, z: alt yuzu). Genis ekranda
    acilan dis bolgede."""
    for i in range(n):
        renk = ('#B3261E', '#2F5E8C', '#D9A91E')[i % 3]
        cx = pano_delik(x + i * adim, z)[0]
        m = plastik(renk, 0.45, 0.1)
        kutu(cx - 0.050, cx + 0.050, PY - 0.085, PY - 0.0006, z, z + 0.004, m, bevel=0.001, seg=2)
        kutu(cx - 0.050, cx + 0.050, PY - 0.004, PY - 0.0006, z, z + 0.075, m, bevel=0.001, seg=2)
        for s in (-1, 1):
            prism([(0.0, 0.0), (0.0, 0.075), (-0.035, 0.075), (-0.085, 0.034), (-0.085, 0.0)], 0.003, m, (cx + s * 0.0485, PY - 0.0006, z),
                  rot=(0, 0, math.pi / 2), bevel=0.0, name="Kutu_yan")
        kutu(cx - 0.050, cx + 0.050, PY - 0.088, PY - 0.085, z, z + 0.034, m, bevel=0.001, seg=2)
        box((0.060, 0.0006, 0.018), kagit('#EDE6D2'), (cx, PY - 0.0884, z + 0.017), bevel=0.0)
        kutu(cx - 0.047, cx + 0.047, PY - 0.083, PY - 0.005, z + 0.004, z + 0.020 + 0.006 * (i % 2), hirdavat_mat(('#9A9DA1', '#6E7176', '#B9A56A')[i % 3]),
             bevel=0.0)


# ---- eldiven, pompa
def eldiven(x, z):
    """Bir cift is eldiveni, bileklerindeki askidan ayni kancaya asili (parmaklar asagi): orgu bilek, deri avuc, dort parmak
    ve basparmak; arkadaki eldiven biraz donuk ve kayik."""
    kx, kz = kanca(x, z, boy=0.068, uc=0.012)
    deri = kumas('#C39A5E', 0.78, 240.0, 0.5)
    orgu = kumas('#D8CDB4', 0.9, 160.0)
    for k, (dy, egim, dx) in enumerate(((ALET_Y - 0.0135, 0.10, 0.006), (ALET_Y - 0.0405, -0.07, -0.004))):
        kok_ac("Ays_eldiven", (kx, dy, kz + TEL_R), (0, egim, 0))
        try:
            s = 1 if k == 0 else -1
            torus(0.0080, 0.0015, plastik('#1C1D21', 0.6), (0, 0, -0.0065), axis='Y', seg=20, rseg=6, name="Eldiven_aski")
            rb((0.074, 0.022, 0.056), orgu, (dx, 0, -0.040), r=0.008)
            rb((0.098, 0.025, 0.094), deri, (dx, 0, -0.108), r=0.011)
            for (fx, boy_) in ((-0.036, 0.058), (-0.012, 0.072), (0.012, 0.068), (0.036, 0.052)):
                capsule((dx + s * fx, 0, -0.150), (dx + s * fx * 1.12, 0, -0.150 - boy_), 0.0115, deri)
            capsule((dx + s * 0.050, 0, -0.092), (dx + s * 0.074, 0, -0.140), 0.0120, deri)
            box((0.098, 0.0255, 0.004), plastik('#8A3A1E', 0.7), (dx, 0, -0.066), bevel=0.001, seg=2, name="Eldiven_bant")
        finally:
            kok_kapat()
    return kx, kz


def pompa(x, z):
    """Mini bisiklet pompasi, T tutamagi iki kancanin (yan yana iki delik) ustunde, govdesi aralarindan asagi sarkar:
    kaucuk uclu tutamak, piston mili, bilezik, eloksal govde, altta sibop basligi ve mandali."""
    kx, kz = kanca(x, z, boy=0.040)
    kanca(kx + PANO_ADIM, kz, boy=0.040)
    siyah = plastik('#1C1D21', 0.6)
    kok_ac("Ays_pompa", (kx + PANO_ADIM / 2.0, ALET_Y - 0.0135, kz + TEL_R), (0, 0, 0))
    try:
        cyl(0.0085, 0.050, aluminyum('#B9BCC0', 0.35), (0, 0, 0.0085), axis='X', bevel=0.001, segs=20, seg=2, name="Pompa_tutamak")
        for s in (-1, 1):
            cyl(0.0095, 0.014, siyah, (s * 0.031, 0, 0.0085), axis='X', bevel=0.003, segs=20, seg=2)
        cyl(0.0036, 0.030, metal('#C6CACF', 0.2), (0, 0, -0.013), bevel=0.0, segs=12, name="Pompa_mil")
        cyl(0.0138, 0.012, siyah, (0, 0, -0.030), bevel=0.002, segs=24, seg=2)
        cyl(0.0122, 0.172, aluminyum('#2F5E8C', 0.3), (0, 0, -0.120), bevel=0.001, segs=28, seg=2, name="Pompa_govde")
        rb((0.030, 0.026, 0.030), siyah, (0, 0, -0.218), r=0.006)
        box((0.008, 0.008, 0.026), plastik('#8E9196', 0.4), (0.019, -0.004, -0.212), rot=(0, -0.35, 0), bevel=0.002, seg=2)
    finally:
        kok_kapat()
    return kx, kz


def pano_lekesi(x, z, R, guc=0.35):
    """Panoda yag / is lekesi (ana menu garajindaki zemin lekesinin malzemesi: yirtik kenarli, yari saydam, hafif parlak)."""
    ob = cyl(1.08 * R, 0.0002, leke_mat('#17120E', R, guc), (x, PY - 0.0003, z), axis='Y', bevel=0.0, segs=40, name="Pano_lekesi")
    try:
        ob.visible_shadow = False
    except Exception:
        pass
    return ob


def sigorta_kutusu(x0, x1, z0, z1):
    """Sigorta kutusu (ana menu garajindakinin aynisi): sac kutu, kapak, cam pencere, uyari etiketi, ustte borular."""
    sac = sac_boya('#A9ABA6', 0.4, 0.3)
    kutu(x0, x1, -0.11, 0.0, z0, z1, sac, bevel=0.008)
    kutu(x0 + 0.01, x1 - 0.01, -0.118, -0.11, z0 + 0.01, z1 - 0.01, sac_boya('#B6B8B2', 0.4, 0.35), bevel=0.003)
    kutu(x0 + 0.10, x1 - 0.10, -0.121, -0.118, z1 - 0.14, z1 - 0.06, cam('#9AA3A8', 0.08), bevel=0.0)
    box((0.07, 0.002, 0.06), duz('#E2B21E', 0.5), (x1 - 0.08, -0.1195, z0 + 0.10), bevel=0.0)
    box((0.03, 0.002, 0.025), duz('#1A1A1A', 0.5), (x1 - 0.08, -0.1205, z0 + 0.10), bevel=0.0)
    cyl(0.01, 0.02, plastik('#1A1A1C', 0.5), (x0 + 0.04, -0.128, z0 + 0.20), axis='Y', bevel=0.002, segs=12)
    gal = metal('#9A9DA1', 0.45)
    for dx in (0.07, 0.17, 0.27):
        boru((x0 + dx, -0.05, z1), (x0 + dx, -0.05, 2.52), 0.009, gal, segs=12)


def panolar_ciz():
    """Sol pano (tam boy) ve sag pano (ustunde sigorta kutusu). Her alet bir kancada asili (kanca en yakin delige oturur,
    aletin yeri delikten hesaplanir). Ortadaki 16:9'da panolarin IC bolgesi gorunur (sol: x > -1.96, sag: x < 1.96): asil
    aletler orada; daha genis ekranda dis bolgedeki testere, ic lastikler, zincir, parca kutulari ve dis lastik de acilir."""
    PANOLAR.clear()
    AYH_ALETLER.clear()
    AYH_KANCA.clear()
    # ---- sol pano (_ayh_asili: oyuncu tiklayinca kancasinda sallanan aletler; cizim ayni, yalniz nesneleri kaydedilir)
    alet_panosu(-2.62, -1.26, 1.20, 2.40)
    anahtar_takimi(-1.9275, 2.3375, (8, 10, 12, 14, 17, 19), kod="anahtar_sol", pano="sol")
    cekic(-1.5525, 2.3125)
    _ayh_asili("pense_mavi", "metal", "sol", pense, -1.4525, 2.2875, '#2F5E8C', uzun=True, acik=6.0)
    _ayh_asili("pense_kirmizi", "metal", "sol", pense, -1.3275, 2.2875, '#B3261E')
    tornavida_askisi(-1.9025, 1.8125, (('#D9A21E', 'saydam', 'duz', 0.125), ('#B3261E', 'saydam', 'yildiz', 0.105), ('#D9A91E', 'ikili', 'duz', 0.095),
                                       ('#3E8A5A', 'saydam', 'yildiz', 0.115), ('#2F5E8C', 'ikili', 'duz', 0.080)))
    _ayh_asili("kablo", "yumusak", "sol", kablo_kangali, -1.4775, 1.9125)
    kavanoz_rafi(-1.945, 1.47, 4)
    su_terazisi(-1.8275, 1.2875, 0.5)
    _ayh_asili("metre", "plastik", "sol", serit_metre, -1.4025, 1.4875)
    testere(-2.4525, 2.2625, 0.40)
    ic_lastikler(-2.2775, 1.9875)
    zincir(-2.0525, 2.0375)
    parca_kutulari(-2.4025, 1.36, 3)
    for lx, lz, lr, lg in ((-1.545, 2.09, 0.035, 0.22), (-1.78, 2.06, 0.030, 0.16), (-2.05, 1.72, 0.040, 0.26), (-1.47, 1.63, 0.030, 0.15)):
        pano_lekesi(lx, lz, lr, lg)
    # ---- sag pano
    alet_panosu(1.26, 2.62, 1.20, 1.98)
    _ayh_asili("pense_sari", "metal", "sag", pense, 1.3525, 1.89, '#D9A91E')
    anahtar_takimi(1.4775, 1.94, (10, 13, 15, 17), kod="anahtar_sag", pano="sag")
    _ayh_asili("eldiven", "yumusak", "sag", eldiven, 1.8275, 1.915)
    testere(1.5025, 1.665, 0.40)
    tornavida_askisi(1.3275, 1.39, (('#2F5E8C', 'saydam', 'duz', 0.110), ('#B3261E', 'ikili', 'yildiz', 0.090), ('#D9A21E', 'saydam', 'duz', 0.125),
                                    ('#1C1D21', 'ikili', 'yildiz', 0.075)))
    pompa(1.5525, 1.49)
    kucuk_raf(1.635, 1.33)
    dis_lastik(2.3025, 1.865)
    for lx, lz, lr, lg in ((1.60, 1.70, 0.030, 0.16), (1.72, 1.42, 0.035, 0.22)):
        pano_lekesi(lx, lz, lr, lg)
    sigorta_kutusu(*SIGORTA)


# ------------------------------------------------------------------ tezgahin ustu: mengene, alet cantasi, priz ve kablolar
def tezgah_ustu_ciz():
    """Sekme nesnelerinin arasinda ve iki ucta: sagda tezgah mengenesi, solda kirmizi sac alet cantasi, fotograf makinesi ile
    klavyenin arasinda, duvar dibinde coklu priz (duvardaki prizden inen kablo; monitorun ve klavyenin fisleri), kupa, bant
    rulosu, kursun kalem, vida kavanozu. Yerler alti nesnelik dizilime gore (nesneler x = -+0.25, -+0.75, -+1.25)."""
    cel = metal('#8E9196', 0.35)
    # mengene (sag uc)
    kok_ac("Ays_mengene", (1.66, -0.50, TEZGAH_Z), (0, 0, 0.0))
    dok = sac_boya('#3F5E7A', 0.45, 0.4)
    box((0.13, 0.17, 0.02), dok, (0, 0.03, 0.01), bevel=0.004, seg=2)
    box((0.07, 0.09, 0.07), dok, (0, 0.06, 0.055), bevel=0.006, seg=2)
    box((0.045, 0.12, 0.04), dok, (0, -0.02, 0.07), bevel=0.004, seg=2)
    box((0.12, 0.025, 0.06), dok, (0, 0.012, 0.105), bevel=0.004, seg=2)
    box((0.12, 0.025, 0.06), dok, (0, -0.068, 0.105), bevel=0.004, seg=2)
    box((0.12, 0.004, 0.02), cel, (0, -0.0025, 0.125), bevel=0.0008, seg=2)
    box((0.12, 0.004, 0.02), cel, (0, -0.0535, 0.125), bevel=0.0008, seg=2)
    cyl(0.008, 0.10, cel, (0, -0.125, 0.07), axis='Y', bevel=0.001, segs=12)
    cyl(0.005, 0.14, cel, (0, -0.165, 0.07), rot=(0, 0.6, 0), bevel=0.001, segs=10)
    kok_kapat()
    # alet cantasi (sol uc): kapagi arka ust kenarindaki menteseden acilir (arayuz tiklayinca acar / kapatir: ayh_kutu_kareleri).
    # Kapali hali (sahne.png ve kare 0) eskisiyle birebir ayni: dolu govde + kapak + sap + mandallar. Acik karelerde dolu govde
    # yerine oyuk govde (duvarlar, taban), icindeki tepsi ve aletler, kapagin ic yuzu gorunur (AYH_KUTU['acik']; sahnede gizli).
    AYH_KUTU.clear()
    kok_ac("Ays_alet_cantasi", (AYH_KUTU_YER[0], AYH_KUTU_YER[1], TEZGAH_Z), (0, 0, AYH_KUTU_YER[2]))
    kirmizi = sac_boya('#A32A1E', 0.4, 0.4)
    n0 = len(OBJS)
    box((0.34, 0.17, 0.13), kirmizi, (0, 0, 0.065), bevel=0.008, seg=2)
    AYH_KUTU['dolu'] = list(OBJS[n0:])
    n0 = len(OBJS)
    try:
        ayh_kutu_ici_ciz(kirmizi, cel)
    except Exception:
        log("HATA alet cantasinin ici (kapak acilinca ici bos gorunur)\n" + traceback.format_exc())
    AYH_KUTU['acik'] = list(OBJS[n0:])
    # kapak: menteseye bagli alt kok (yerel y = arka kenar, z = govdenin ustu); kapali (0 derece) dunya yeri eskisiyle ayni
    my, mz = AYH_MENTESE
    AYH_KUTU['mente'] = kok_ac_alt("Ays_canta_kapak", (0.0, my, mz), (0.0, 0.0, 0.0))
    try:
        box((0.345, 0.175, 0.035), sac_boya('#8E2419', 0.4, 0.5), (0, -my, 0.148 - mz), bevel=0.008, seg=2)
        yol_boru(egri([(-0.07, -my, 0.165 - mz), (-0.06, -my, 0.195 - mz), (0.06, -my, 0.195 - mz), (0.07, -my, 0.165 - mz)], 8), 0.006, cel,
                 segs=10, ad="Canta_sap")
        n0 = len(OBJS)
        # kapagin ic yuzu (yalniz acikken gorunur): koyu boyali sac ve kenarinda lastik conta
        box((0.325, 0.155, 0.0016), sac_boya('#6A1A12', 0.55, 0.6), (0, -my, -0.0009), bevel=0.0006, seg=2)
        box((0.335, 0.165, 0.0012), plastik('#1C1D21', 0.7), (0, -my, -0.0003), bevel=0.0004, seg=2)
        AYH_KUTU['acik'] += list(OBJS[n0:])
    finally:
        kok_kapat_ust()
    for s in (-1, 1):
        box((0.03, 0.006, 0.04), cel, (s * 0.10, -0.089, 0.125), bevel=0.002, seg=2)
    kok_kapat()
    for o in AYH_KUTU['acik']:
        o.hide_render = True
    # coklu priz (fotograf makinesi ile klavyenin arasinda, duvara yakin) ve kablolar
    kok_ac("Ays_coklu_priz", (PRIZ[0], PRIZ[1], TEZGAH_Z), (0, 0, PRIZ[2]))
    box((0.26, 0.06, 0.04), plastik('#ECE8DE', 0.4), (0, 0, 0.02), bevel=0.01)
    for k in range(3):
        cyl(0.018, 0.004, plastik('#D8D4CA', 0.4), (-0.085 + k * 0.065, 0, 0.041), bevel=0.001, segs=20)
    box((0.022, 0.03, 0.012), M('#E0301E', 0.3, 0.0, 1.5), PRIZ_DUGME, bevel=0.003)
    kok_kapat()
    beyaz, siyah = plastik('#E8E4DA', 0.5), plastik('#141416', 0.5)
    z = TEZGAH_Z
    px, py = PRIZ[0], PRIZ[1]
    yol_boru(egri([(DUVAR_PRIZI_X, -0.03, 1.085), (px + 0.01, -0.06, 1.0), (px + 0.04, -0.075, z + 0.012), (px + 0.11, -0.10, z + 0.02)], 10),
             0.0045, beyaz, segs=7, ad="Uzatma")
    # monitorun (boynunun arkasindan) ve klavyenin (standinin arkasindan) kablolari coklu prize; ikisi de tezgahin arkasindan
    # dolasir (fotograf makinesinin tripodunun ve bant rulosunun arkasindan)
    mx, kx_ = dict(AYS_SEKMELER)["ekran"], dict(AYS_SEKMELER)["klavye"]
    f1, f2 = px - 0.085, px + 0.045                                    # prizin birinci ve ucuncu yuvasi
    yol_boru(egri([(mx + 0.005, -0.325, z + 0.022), (mx + 0.14, -0.215, z + 0.004), (mx + 0.38, -0.150, z + 0.004), (f1 - 0.02, -0.128, z + 0.006),
                   (f1, -0.115, z + 0.045)], 8), 0.003, siyah, segs=6, ad="Kablo")
    yol_boru(egri([(kx_ - 0.02, -0.285, z + 0.010), (kx_ - 0.09, -0.190, z + 0.004), (f2 + 0.05, -0.135, z + 0.005), (f2 + 0.008, -0.120, z + 0.012),
                   (f2, -0.113, z + 0.045)], 8), 0.003, siyah, segs=6, ad="Kablo")
    for x in (f1, f2):
        box((0.03, 0.03, 0.025), siyah, (x, -0.112, z + 0.053), bevel=0.005, seg=2)
    # kupa (kure ile tabletin arasinda), bant rulosu ve kalem, vida kavanozu
    kx, ky = KUPA_X, KUPA_Y
    lathe([(0.0, 0.0), (0.038, 0.0), (0.041, KUPA_BOY), (0.036, KUPA_BOY), (0.034, 0.008), (0.0, 0.008)], plastik('#E8E2D6', 0.25, 0.6), (kx, ky, z), sub=1, segs=28)
    torus(0.024, 0.006, plastik('#E8E2D6', 0.25, 0.6), (kx + 0.046, ky, z + 0.048), axis='Y', seg=20, rseg=8)
    cyl(0.034, 0.003, duz('#2A160A', 0.2), (kx, ky, z + 0.075), bevel=0.0, segs=24)
    # bant rulosu (coklu prizin onunde, klavyenin solunda), kalem (tablet ile hoparlorun arasinda, onde), kavanoz
    # (tablet ile hoparlorun arasinda, arkada)
    torus(0.042, 0.011, kagit('#D9C48A', 0.6), (0.93, -0.24, z + 0.011), seg=40, rseg=10, rz=0.011)
    cyl(0.0036, 0.16, plastik('#E2B21E', 0.4, 0.2), (-0.50, -0.47, z + 0.0036), rot=(0, 0, 0.5), axis='X', bevel=0.0008, segs=6)
    kavanoz(-0.50, -0.15, z, r=0.030, boy=0.075, kapak='#2F5E8C', icerik=1, dolu=0.5, tohum=23)
    # kucuk teslimat kolisi (klavye ile mengenenin arasinda, duvara yakin; onunde fare altligi: AYS_FARE)
    teslimat_kolisi(1.50, -0.19)


def oluk_mat(renk='#B48A58'):
    """Oluklu mukavvanin kesik kenari: yerel x boyunca acik / koyu oluk dalgalari."""
    def kur(nt, b, col):
        w = _d(nt, "ShaderNodeTexWave", {"Scale": 50.0, "Distortion": 0.0}, wave_type='BANDS', bands_direction='X')
        _bag(nt, _koord(nt, (1.0, 1.0, 1.0), rastgele=False), w.inputs["Vector"])
        _bag(nt, _karistir(nt, _aralik(nt, w.outputs["Fac"], 0.35, 0.65, 0.0, 1.0), _ton(col, 0.42), _ton(col, 1.25)), b.inputs["Base Color"])
    return _mat(('ays_oluk', renk), "Ays_oluk", renk, 0.9, kur, yansima=0.2)


def teslimat_kolisi(cx, cy, w=0.20, d=0.15, h=0.115, rz=0.5):
    """Tezgahta kucuk bir teslimat kolisi (taban merkezi cx, cy; capraz durur: kisa ucu ve uzun yani gorunur). Oluklu
    mukavva govde: iki kosesi ezik (govde, kapak ve bant AYNI ezilme alanindan gecer: aralarinda bosluk olmaz), ustte iki
    kapak ve aralarinda birlesim cizgisi, biri hafif kalkik; birlesimin ustunden gecip kisa uclara inen koli bandi (uclari
    duzensiz); kapaklarin kesik kenarinda oluk dalgalari; uzun yanda uretici ek yeri (kat cizgisi); kargo etiketi (barkod,
    kare kod, yazi yerine gri cizgiler: dile bagli metin yok) ve kisa ucta 'bu taraf yukari' oklari."""
    kok_ac("Ays_koli", (cx, cy, TEZGAH_Z), (0, 0, rz))
    try:
        kt = karton('#B48A58')
        ezik = (((-w / 2, -d / 2, h), 0.013, 0.055), ((w / 2, -d / 2, 0.0), 0.007, 0.040), ((-w / 2, d / 2, h), 0.008, 0.045))

        def ez(q):
            x, y, z = q
            for (kx, ky, kz), der, yar in ezik:
                uz = math.sqrt((x - kx) ** 2 + (y - ky) ** 2 + (z - kz) ** 2) / yar
                if uz < 1.0:
                    f = der * (1.0 - uz) ** 2 * (0.7 + 0.6 * gurultu3(x * 90.0, y * 90.0, z * 90.0, 3))
                    mx, my, mz = -kx, -ky, h / 2.0 - kz
                    l = math.sqrt(mx * mx + my * my + mz * mz)
                    x, y, z = x + mx / l * f, y + my / l * f, z + mz / l * f
            return (x, y, z)
        cevre = yuvarlak_dikdortgen(w, d, 0.003, 3)

        def yan(u, v):
            px, py = kenar_noktasi(cevre, u)
            return ez((px, py, v * h))
        ag(yan, 112, 10, kt, kapali_u=True, ad="Koli_govde")
        ust = h + 0.0030
        # kapaklar (birlesim uzun eksen boyunca), biri hafif kalkik; aralarinda koyu birlesim
        ag(lambda u, v: ez(((u - 0.5) * w, -d / 2.0 + v * (d / 2.0 - 0.0012), ust)), 20, 8, kt, ad="Koli_kapak")
        ag(lambda u, v: ez(((u - 0.5) * w, 0.0012 + v * (d / 2.0 - 0.0012), ust + 0.0022 * (1.0 - v))), 20, 8, kt, ad="Koli_kapak")
        ag(lambda u, v: ez(((u - 0.5) * w, (v - 0.5) * 0.0026, ust - 0.0012)), 12, 1, duz('#3A2A18', 0.9), ad="Koli_birlesim")
        # kapaklarin kesik kenari (oluklu): on uzun kenar ve gorunen kisa uc
        ol = oluk_mat('#B48A58')
        ag(lambda u, v: ez(((u - 0.5) * w, -d / 2.0 - 0.0002, h + v * 0.0030)), 20, 1, ol, ad="Koli_oluk")
        ag(lambda u, v: ez((-w / 2.0 - 0.0002, (u - 0.5) * d, h + v * 0.0030)), 16, 1, oluk_mat('#A67C4C'), ad="Koli_oluk")
        # koli bandi: ustte birlesim boyunca, iki kisa uca iner (uclari duzensiz)
        bt = _mat(('bant', '#C9B58C'), "Ks_bant", '#C9B58C', 0.28, None, kaplama=0.4)
        ag(lambda u, v: ez(((u - 0.5) * (w + 0.0012), (v - 0.5) * 0.048, ust + 0.0026 - 0.0010 * abs(v - 0.5) * 2.0)), 24, 4, bt, ad="Koli_bant")
        for s, inis in ((-1, 0.058), (1, 0.047)):
            ag(lambda u, v, s=s, inis=inis: ez((s * (w / 2.0 + 0.0007), (u - 0.5) * 0.048,
                                                 ust + 0.0026 - v * (inis + 0.006 * math.sin(u * 9.0 + s)))), 6, 8, bt, ad="Koli_bant")
        # uretici ek yeri (uzun yanda, sag koseye yakin dik cizgi) ve alt / ust kat izleri
        box((0.0014, 0.0005, h - 0.012), duz('#7A5A36', 0.9), (w / 2.0 - 0.028, -d / 2.0 - 0.0002, h / 2.0), bevel=0.0)
        box((w - 0.03, 0.0005, 0.0010), duz('#8A6840', 0.9), (-0.004, -d / 2.0 - 0.0002, h - 0.0115), bevel=0.0)
        # kargo etiketi: beyaz kagit, barkod, kare kod, gri yazi cizgileri
        ex, ez_ = 0.018, h * 0.50
        ef = -d / 2.0 - 0.0004
        box((0.086, 0.0006, 0.058), kagit('#F4F1EA'), (ex, ef, ez_), rot=(0, 0.035, 0), bevel=0.0, name="Koli_etiket")
        kara, gri = duz('#17181C', 0.6), duz('#8A8D92', 0.7)
        cubuk = []
        xk = -0.034
        k = 0
        while xk < 0.012:
            en = 0.0008 + 0.0014 * (_rs(k, 5, 41) > 0.55) + 0.0008 * (_rs(k, 6, 41) > 0.8)
            cubuk.append(((ex + xk + en / 2.0, ef - 0.0005, ez_ - 0.013), (en, 0.0004, 0.018), (0, 0, 0)))
            xk += en + 0.0009 + 0.0009 * (_rs(k, 7, 41) > 0.6)
            k += 1
        kutular(cubuk, kara, ad="Koli_barkod", bevel=0.0)
        kare = [((ex + 0.022 + 0.0026 * i, ef - 0.0005, ez_ - 0.020 + 0.0026 * j), (0.0026, 0.0004, 0.0026), (0, 0, 0)) for i in range(6) for j in range(6)
                if _rs(i, j, 43) > 0.45 or (i in (0, 5) and j in (0, 5))]
        kutular(kare, kara, ad="Koli_kare_kod", bevel=0.0)
        kutular([((ex - 0.036 + bw / 2.0, ef - 0.0005, ez_ + 0.022 - 0.0065 * j), (bw, 0.0004, 0.0022), (0, 0, 0))
                 for j, bw in enumerate((0.046, 0.060, 0.034))], gri, ad="Koli_yazi_cizgi", bevel=0.0)
        box((0.016, 0.0004, 0.016), kara, (ex + 0.030, ef - 0.0005, ez_ + 0.017), bevel=0.0)
        # 'bu taraf yukari' oklari (kisa ucta, bandin saginda; baski)
        ok = [(-0.0045, 0.0), (0.0045, 0.0), (0.0045, 0.016), (0.0095, 0.016), (0.0, 0.028), (-0.0095, 0.016), (-0.0045, 0.016)]
        for dy in (0.040, 0.062):
            prism(ok, 0.0004, duz('#4A2E18', 0.85), (-w / 2.0 - 0.0003, dy - 0.0, 0.030), rot=(0, 0, -math.pi / 2), bevel=0.0, name="Koli_ok")
        box((0.0004, 0.050, 0.0022), duz('#4A2E18', 0.85), (-w / 2.0 - 0.0003, 0.051, 0.024), bevel=0.0)
    finally:
        kok_kapat()


# ------------------------------------------------------------------ isiklar
def atolye_isiklari_kur():
    """Ana menu garajinin ic isik dili: defterin ustunde floresan (floresan_ciz'de), kadrajin disinda sicak ampul
    (ampul_ciz, yerlestir ile), kamera tarafindan cok hafif ilik dolgu. Her sekme nesnesi icin bir spot (sahnede sonuk;
    vurgu yamalari cizilirken sirayla yanar)."""
    ld = isik('AREA', "Ays_dolgu", (AYS_KAM[0], -6.6, 2.4), (0.0, 0.0, 1.3), float(AYAR['dolgu']), (1.0, 0.92, 0.82),
              shape='RECTANGLE', size=5.0, size_y=2.5)
    try:
        ld.visible_camera = False
    except Exception:
        pass
    for kod, cx in AYS_SEKMELER:
        lo = isik('SPOT', "Ays_vurgu_" + kod, (cx, VURGU_ISIK_Y, VURGU_ISIK_Z), (cx, NESNE_Y, TEZGAH_Z + 0.10), 0.0, (1.0, 0.84, 0.62),
                  spot_size=math.radians(AYS_VURGU_ACI.get(kod, 24.0)), spot_blend=0.9, shadow_soft_size=0.04)
        try:
            lo.visible_camera = False
        except Exception:
            pass
        VURGU[kod] = lo
    if float(AYAR.get('toz', 0.0)) > 0:
        try:
            h = kutu(-6.1, 6.1, -7.6, -0.85, 0.35, 2.65, hacim_mat(float(AYAR['toz'])), bevel=0.0)
            h.name = "Ays_hacim"
            HACIM.append(h)
        except Exception as e:
            log("toz hacmi kurulamadi:", e)


def vurgu_ayarla(kod):
    """Yalniz verilen kodun spotu yanar (None: hepsi sonuk)."""
    for k, lo in VURGU.items():
        lo.data.energy = float(AYAR['vurgu']) if k == kod else 0.0


def vurgu_yamalari_ciz(sahne, px_x, px_y, ornek, kodlar=None):
    """Her sekme nesnesi icin: bolge spot sonuk ve yanik cizilir (az ornek, tozsuz), yama = sahne + (yanik - sonuk).
    kodlar: yalniz bu sekmelerin yamalari (None: hepsi; yalniz-kamera kipi)."""
    import numpy as np
    for h in HACIM:
        h.hide_render = True
    try:
        for kod, cx in AYS_SEKMELER:
            if kodlar is not None and kod not in kodlar:
                continue
            t2 = time.time()
            try:
                alan = vurgu_alani_px(cx, px_x, px_y)
                y0, y1 = os.path.join(OUT_DIR, "vurgu_%s_0.png" % kod), os.path.join(OUT_DIR, "vurgu_%s_1.png" % kod)
                vurgu_ayarla(None)
                ciz(y0, px_x, px_y, ornek, alan)
                vurgu_ayarla(kod)
                ciz(y1, px_x, px_y, ornek, alan)
                k0, k1 = _oku(y0), _oku(y1)
                taban = _kirp(sahne, alan, sahne.shape[0])
                hh, ww = min(taban.shape[0], k0.shape[0], k1.shape[0]), min(taban.shape[1], k0.shape[1], k1.shape[1])
                renk = np.clip(taban[:hh, :ww, :3] + (k1[:hh, :ww, :3] - k0[:hh, :ww, :3]), 0.0, 1.0)
                n = yama_yaz(renk, os.path.join(CIKTI, "vurgu_%s.png" % kod), yumusak=max(8, int(26 * px_y / 1080)))
                log("vurgu yamasi", kod, "%.2f MB, %.0f sn" % (n / 1048576.0, time.time() - t2), alan)
            except Exception:
                log("HATA vurgu yamasi", kod, "(atlandi)\n" + traceback.format_exc())
    finally:
        vurgu_ayarla(None)
        for h in HACIM:
            h.hide_render = False


# ------------------------------------------------------------------ asili aletler ve alet kutusu (canli; UiAyarlarAletler.cs)
# Oyuncu delikli panodaki aletlere (pense, anahtarlar, kablo kangali, serit metre, eldiven) tiklayinca alet kancasinda sallanir;
# tezgahtaki kirmizi alet cantasina tiklayinca kapagi acilir / kapanir. Sahne cizimi DEGISMEZ (sahne.png'de aletler ve kapali
# canta yerinde); bu bolum yalniz ek resimler yazar (CIKTI klasorune):
#   alet_<n>_yok.png  opak yama (kenari AYH_YUMUSAK piksel yumusak): aletin dikdortgeninde, secili aletlerin HEPSI gizliyken pano
#                     (kancalar yerinde). Arayuz sahnenin ustune koyar: sahnedeki sabit alet ve golgesi silinir.
#   alet_<n>.png      saydam katman: alet ve panoya dusen golgesi (kayitlar_sahne.py > anahtar katmanlarinin yontemi: 'yok',
#                     'var', 'golge' (alet kameraya gorunmez ama golge dusurur) kareleri + maske; alfa = 1 - (1 - m) d, renk =
#                     aletin katkisi). Arayuz yamalarin ustunde, kancanin cevresinde dondurur (arkasinda bosluk kalmaz).
#   kutu_<k>.png      alet cantasinin k. karesi (kapak AYH_KUTU_ACI[k] derece acik; kare 0 kapali), opak yama, kenari yumusak.
#   aletler.json      dikdortgenler (0-1), kancalar (donme noktasi), aletlerin boyu ve turu (ses), cantanin kareleri ve tiklama
#                     alanlari. AYRI dosya: yerlesim.json'a (ve "yalniz yerlesim" kipine) dokunulmaz.
# Yan yana aletlerin dikdortgenleri ust uste binebilir: aletler kumelere ayrilir (bir kumedeki dikdortgenler kesismez); 'var' ve
# 'golge' kume basina, yalniz o kumenin aletleri gorunurken cizilir (komsunun govdesi / golgesi katmana girmez). 'yok' pano basina
# bir kez (butun secili aletler gizli). Maske alet basina (ucuz: isik yok, az ornek).
# Toon: kareler toon_ciz ile (esikler tam uretimin toon_esik.json'undan; yamalar tabanin isiginin cevresinde birlesir), golge
# karesi cizilmez (kademeli golge katmanda koseli leke gibi durur: kayitlar u246); yerine aletin biciminden kucuk yumusak golge.
# Hizli kip: KURYE_AYARLAR_SADECE=aletler (sahne kurulur, yalniz bu bolum cizilir; diskteki sahne.png, vurgu yamalari ve
# yerlesim.json korunur). Diskteki sahne.png bu betigin ayni haliyle uretilmis olmali (yamalar tabana oturmaz yoksa).
AYH_SURUM = 1
AYH_PAY = dict(sol=0.025, sag=0.025, alt=0.04, ust=0.015)  # aletin kutusunun cevresi (m): panoya dusen golgesi icin (aletler
                                                           # panodan 6-40 mm onde; anahtarlar 5 cm arayla: iki kumeye sigar)
AYH_YUMUSAK = 4         # alet yamasinin kenarindaki yumusak gecis (piksel); dikdortgenin payi bundan genis
AYH_GOLGE_US = 1.0      # katmandaki golgenin koyulugu (ussu; > 1 daha acik)
AYH_ACIKLAMA = (
    "Ayarlar sahnesindeki canli aletler (UiAyarlarAletler.cs okur). Tools/Blender/ayarlar_sahne.py YAZAR (elle degistirme). "
    "Koordinatlar sahne.png'ye gore 0-1 (x saga, y asagi). genislik / yukseklik: resmin cizildigi boy (sahneninkiyle ayni "
    "degilse arayuz bu dosyayi kullanmaz). aletler: delikli panoda tiklayinca sallanan aletler; dosya: katman (dosya.png: alet "
    "ve golgesi, saydam) ve yama (dosya_yok.png: aletsiz pano, opak); x0..y1 ikisinin de dikdortgeni, tx0..ty1 tiklama alani, "
    "px / py kanca (donme noktasi), boy: aletin kancanin altindaki boyu (m; sarkacin frekansi), tur: ses (metal / plastik / "
    "yumusak), grup: ayni gruptakiler (anahtar takimi) birbirini iter. kutu: kirmizi alet cantasi; x0..y1 karelerin (kutu_<k>.png) "
    "dikdortgeni, tx0..ty1 kapaliyken, ax0..ay1 acikken tiklama alani, kare: kare sayisi, acilar: kapagin karelerdeki acisi.")


def _ayh_asili(kod, tur, pano, fn, *args, grup="", **kw):
    """Bir aleti cizer (fn: pense, kablo_kangali...; kancasi dahil; (kx, kz) dondurur) ve canli alet olarak kaydeder: fn'in
    cizdigi nesnelerden kancanin disindakiler (kanca() adlarini AYH_KANCA'ya yazar)."""
    n0 = len(OBJS)
    kx, kz = fn(*args, **kw)
    yeni = [o for o in OBJS[n0:] if o.name not in AYH_KANCA]
    if yeni:
        AYH_ALETLER.append(dict(kod=kod, tur=tur, grup=grup or "", pano=pano or "", nesneler=yeni, kx=kx, kz=kz))
    return kx, kz


def ayh_kutu_ici_ciz(kirmizi, cel):
    """Alet cantasinin acikken gorunen ici (cantanin yerel koordinatinda; kok acik): oyuk govde (dort duvar ve taban; on yuzu
    dolu govdeninkiyle ayni boyda), arkada gri tepsi, ustunde sari tornavida, siyah bant rulosu ve mavi bits kutusu. Hepsi
    govdenin ust kenarinin (z 0.13) altinda: kapak kapanirken hicbir seye degmez. Kamera cantaya ~8 derece yukaridan bakar:
    acikken arka duvarin ici, tepsinin ustu ve kapagin ic yuzu gorunur."""
    t = 0.012
    box((0.34, t, 0.13), kirmizi, (0, -0.085 + t / 2.0, 0.065), bevel=0.005, seg=2, name="Canta_on")
    box((0.34, t, 0.13), kirmizi, (0, 0.085 - t / 2.0, 0.065), bevel=0.005, seg=2, name="Canta_arka")
    for s in (-1, 1):
        box((t, 0.17 - 2 * t, 0.13), kirmizi, (s * (0.17 - t / 2.0), 0, 0.065), bevel=0.004, seg=2, name="Canta_yan")
    box((0.34 - 2 * t, 0.17 - 2 * t, 0.008), kirmizi, (0, 0, 0.004), bevel=0.002, seg=2, name="Canta_taban")
    gri = plastik('#7E848A', 0.55)
    box((0.30, 0.066, 0.026), gri, (0, 0.032, 0.090), bevel=0.003, seg=2, name="Canta_tepsi")
    box((0.004, 0.066, 0.006), gri, (0.045, 0.032, 0.106), bevel=0.001, seg=2, name="Canta_bolme")
    cyl(0.0095, 0.075, plastik('#E2B21E', 0.35, 0.2), (-0.085, 0.030, 0.1125), axis='X', bevel=0.002, segs=16, seg=2, name="Canta_tornavida")
    cyl(0.0025, 0.080, metal('#C2C6CB', 0.22, 0.5), (-0.0075, 0.030, 0.1125), axis='X', bevel=0.0, segs=10, name="Canta_mil")
    torus(0.020, 0.007, plastik('#1C1D21', 0.5), (0.095, 0.034, 0.110), seg=28, rseg=8, name="Canta_bant")
    box((0.035, 0.022, 0.012), plastik('#2F5E8C', 0.4), (0.0, 0.050, 0.109), bevel=0.002, seg=2, name="Canta_bits")


def ayh_kutu_ayarla(aci):
    """Cantanin kapagi aci derece acik; acikken dolu govde gizli, oyuk govde ve ici gorunur (0: sahnedeki kapali hal)."""
    K = AYH_KUTU
    if K.get('mente') is not None:
        K['mente'].rotation_euler = (-math.radians(aci), 0.0, 0.0)
    acik = aci > 0.01
    for o in K.get('dolu', []):
        o.hide_render = acik
    for o in K.get('acik', []):
        o.hide_render = not acik


def _ayh_px(noktalar, px_x, px_y, pay=0):
    """Dunya noktalarinin piksel dikdortgeni (x0, y0, x1, y1; sol ustten), pay piksel genisletilmis, resme kirpilmis."""
    k = ays_kutu(noktalar, px_x, px_y)
    return (max(0, int(math.floor(k[0] * px_x)) - pay), max(0, int(math.floor(k[1] * px_y)) - pay),
            min(px_x, int(math.ceil(k[2] * px_x)) + pay), min(px_y, int(math.ceil(k[3] * px_y)) + pay))


def _ayh_oran(r, px_x, px_y, onek=""):
    """Piksel dikdortgeni -> 0-1 sozluk (anahtarlar onek + x0, y0, x1, y1)."""
    return {onek + "x0": round(r[0] / float(px_x), 5), onek + "y0": round(r[1] / float(px_y), 5),
            onek + "x1": round(r[2] / float(px_x), 5), onek + "y1": round(r[3] / float(px_y), 5)}


def _ayh_kesisir(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def _ayh_birlesim(liste):
    return (min(r[0] for r in liste), min(r[1] for r in liste), max(r[2] for r in liste), max(r[3] for r in liste))


def _ayh_kes(dizi, cerceve, r):
    """cerceve dikdortgeninde cizilmis diziden (satirlar alttan yukari) r dikdortgenini (ikisi de piksel, sol ustten) keser."""
    return _kirp(dizi, (r[0] - cerceve[0], r[1] - cerceve[1], r[2] - cerceve[0], r[3] - cerceve[1]), dizi.shape[0])


def _ayh_dunya_matrisi(o):
    """Nesnenin dunya matrisi, ebeveyn zincirinden (matrix_world bagimlilik grafigi guncellenmeden eski kalabilir)."""
    m = o.matrix_parent_inverse @ o.matrix_basis
    return _ayh_dunya_matrisi(o.parent) @ m if o.parent is not None else o.matrix_basis.copy()


def _ayh_sinir(nesneler):
    """Nesnelerin dunya sinir kutusu (x0, x1, y0, y1, z0, z1): ag koselerinden (pah ve yuzey bolme kutunun icinde kalir)."""
    xs, ys, zs = [], [], []
    for o in nesneler:
        me = getattr(o, 'data', None)
        if o.type != 'MESH' or me is None:
            continue
        mw = _ayh_dunya_matrisi(o)
        for v in me.vertices:
            p = mw @ v.co
            xs.append(p.x)
            ys.append(p.y)
            zs.append(p.z)
    if not xs:
        return None
    return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))


def _ayh_ciz(ad, px_x, px_y, ornek, sinir):
    """Bir dikdortgenin cizimi (toon'da toon_ciz, tabanin isiginin cevresinde birlesir) -> dizi (satirlar alttan yukari)."""
    yol = os.path.join(OUT_DIR, ad + ".png")
    if AYS_TOON:
        toon_ciz(yol, px_x, px_y, ornek, sinir)
        ks_toon_yama_cevreli(yol, sinir, px_x, px_y, toon_birlestir)
    else:
        ciz(yol, px_x, px_y, ornek, sinir)
    return _oku(yol)


def _ayh_maske(nesneler, sinir, px_x, px_y):
    """Aletin kaplamasi (maske_ciz: alet kirmizi isik yayar, gerisi holdout: onundeki kanca maskeyi keser; saydam film, gurultu
    giderme ve sekme yok). Cizim ayarlari sonra geri alinir. -> (h, w) dizi, satirlar alttan yukari."""
    r = SC.render
    eski_r = (r.film_transparent, r.image_settings.color_mode)
    eski_c = {}
    for ad in ("use_denoising", "max_bounces", "use_adaptive_sampling"):
        try:
            eski_c[ad] = getattr(SC.cycles, ad)
        except Exception:
            pass
    ana_eski, iki_eski = list(ANA), list(IKINCIL)
    try:
        r.film_transparent = True
        r.image_settings.color_mode = 'RGBA'
        for ad, v in (("use_denoising", False), ("max_bounces", 0), ("use_adaptive_sampling", False)):
            try:
                setattr(SC.cycles, ad, v)
            except Exception:
                pass
        AYAR.setdefault('ornek_maske', 40)
        ANA[:] = list(nesneler)
        IKINCIL[:] = []
        yol = os.path.join(OUT_DIR, "alet_maske.png")
        maske_ciz(yol, px_x, px_y, sinir)
        return maske_oku(yol)[0]
    finally:
        ANA[:] = ana_eski
        IKINCIL[:] = iki_eski
        r.film_transparent = eski_r[0]
        r.image_settings.color_mode = eski_r[1]
        for ad, v in eski_c.items():
            try:
                setattr(SC.cycles, ad, v)
            except Exception:
                pass


def _ayh_goster(gorunur, eski):
    """Yalniz gorunur kumesindeki (AYH_ALETLER indeksi) aletler cizilir. eski: nesnenin ilk hide_render'i (gizli olan gizli kalir)."""
    for i, a in enumerate(AYH_ALETLER):
        for o in a['nesneler']:
            o.hide_render = bool(eski.get(o.name, False)) or (i not in gorunur)


def _ayh_kamera(idx, gorunur):
    """Aletler kameraya gorunur / gorunmez (gorunmezken golge dusurur). Eski Blender'da ozellik yoksa False."""
    for i in idx:
        for o in AYH_ALETLER[i]['nesneler']:
            try:
                o.visible_camera = bool(gorunur)
            except Exception as e:
                log("visible_camera yok:", e)
                return False
    return True


def _ayh_katman(B, W, S, m):
    """'yok' (B), 'var' (W), 'golge' (S) kareleri ve maskeden (m) saydam katman (h, w, 4): alet opak, golgesi yari saydam siyah
    (kayitlar_sahne.py > ky_anahtar_katmanlari_yaz ile ayni hesap). Kenarda 2 piksel yumusak gecis (donerken cizgi olmasin)."""
    import numpy as np
    hh = min(B.shape[0], W.shape[0], S.shape[0], m.shape[0])
    ww = min(B.shape[1], W.shape[1], S.shape[1], m.shape[1])
    B, W, S = B[:hh, :ww, :3], W[:hh, :ww, :3], S[:hh, :ww, :3]
    m = np.clip(m[:hh, :ww], 0.0, 1.0)
    d = np.clip(S.max(axis=2) / np.maximum(B.max(axis=2), 1e-3), 0.0, 1.0)
    d = _bulanik(d.astype(np.float32), 1)
    koyu = np.clip((1.0 - d - 0.03) / 0.97, 0.0, 1.0) ** float(AYH_GOLGE_US)
    d = 1.0 - koyu
    alfa = 1.0 - (1.0 - m) * d
    on = np.clip(W - ((1.0 - m) * d)[:, :, None] * B, 0.0, 1.0) * np.clip(m * 40.0, 0.0, 1.0)[:, :, None]
    renk = np.clip(on / np.maximum(alfa, 1e-3)[:, :, None], 0.0, 1.0)
    ys = np.minimum(np.arange(hh), np.arange(hh)[::-1]).astype(np.float32)[:, None]
    xs = np.minimum(np.arange(ww), np.arange(ww)[::-1]).astype(np.float32)[None, :]
    alfa = alfa * np.clip((np.minimum(ys, xs) + 0.5) / 2.0, 0.0, 1.0)
    cik = np.empty((hh, ww, 4), dtype=np.float32)
    cik[:, :, :3] = renk
    cik[:, :, 3] = alfa
    return cik


def ayh_toon_golge(cik, dx=-2, dy=-3, guc=0.38, r=1):
    """Toon: katmana aletin kendi biciminden kucuk, yumusak golge (kayitlar_sahne.py > ky_anahtar_toon_golge'nin kopyasi; o
    dosyaya bagimli olmasin diye burada). cik: (h, w, 4), satirlar alttan yukari (dy < 0: golge asagi)."""
    import numpy as np

    def bul(a, rr):
        for _ in range(3):
            k = 2 * rr + 1
            pp = np.pad(a, ((rr, rr), (rr, rr)), mode='edge')
            c = np.pad(np.cumsum(np.cumsum(pp, 0), 1), ((1, 0), (1, 0)))
            a = (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / (k * k)
        return a
    renk, alfa = cik[:, :, :3], cik[:, :, 3]
    alet = alfa * np.clip((renk.max(axis=2) - 0.012) / 0.03, 0.0, 1.0)
    g = np.roll(np.roll(alet, dy, 0), dx, 1)
    if dy > 0:
        g[:dy, :] = 0
    elif dy < 0:
        g[dy:, :] = 0
    if dx > 0:
        g[:, :dx] = 0
    elif dx < 0:
        g[:, dx:] = 0
    g = bul(g, r) * guc
    oa = alet + g * (1.0 - alet)
    out = np.zeros_like(cik)
    out[:, :, 3] = oa
    out[:, :, :3] = renk * (alet / np.maximum(oa, 1e-4))[:, :, None]
    return out


def ayh_aletleri_ciz(px_x, px_y, ornek):
    """Asili aletlerin yamalari ve katmanlari (bkz. bolumun basi). -> aletler.json'un "aletler" listesi (yazilanlar)."""
    if not AYH_ALETLER:
        log("UYARI: canli alet kaydedilmedi (panolar cizilemedi mi?): alet katmani yok")
        return []
    P = AYH_PAY
    for a in AYH_ALETLER:
        a['T'] = None
        s = _ayh_sinir(a['nesneler'])
        if s is None:
            continue
        x0, x1, y0, y1, z0, z1 = s
        kose = [(x, y, z) for x in (x0 - P['sol'], x1 + P['sag']) for y in (y0, PY) for z in (z0 - P['alt'], z1 + P['ust'])]
        T = _ayh_px(kose, px_x, px_y, 1)
        if T[2] - T[0] < 6 or T[3] - T[1] < 6:
            log("UYARI alet resmin disinda:", a['kod'])
            continue
        a['T'] = T
        a['tik'] = _ayh_px([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], px_x, px_y, 2)
        a['pivot'] = ays_resimde((a['kx'], ALET_Y - 0.012, a['kz'] + TEL_R), px_x, px_y)
        a['boy'] = max(0.03, a['kz'] + TEL_R - z0)
    eski = {o.name: o.hide_render for a in AYH_ALETLER for o in a['nesneler']}
    cikti = {}
    paneller = {}
    for i, a in enumerate(AYH_ALETLER):
        if a['T'] is not None:
            paneller.setdefault(a['pano'], []).append(i)
    try:
        for pano, idx in sorted(paneller.items()):
            t1 = time.time()
            kumeler = []
            for i in sorted(idx, key=lambda j: AYH_ALETLER[j]['T'][0]):
                for k in kumeler:
                    if not any(_ayh_kesisir(AYH_ALETLER[i]['T'], AYH_ALETLER[j]['T']) for j in k):
                        k.append(i)
                        break
                else:
                    kumeler.append([i])
            U = _ayh_birlesim([AYH_ALETLER[i]['T'] for i in idx])
            _ayh_goster(set(), eski)
            B = _ayh_ciz("alet_%s_yok" % pano, px_x, px_y, ornek, U)
            for kn, k in enumerate(kumeler):
                Uk = _ayh_birlesim([AYH_ALETLER[i]['T'] for i in k])
                _ayh_goster(set(k), eski)
                W = _ayh_ciz("alet_%s_%d_var" % (pano, kn), px_x, px_y, ornek, Uk)
                S = None
                if not AYS_TOON:
                    try:
                        if _ayh_kamera(k, False):
                            S = _ayh_ciz("alet_%s_%d_golge" % (pano, kn), px_x, px_y, ornek, Uk)
                    finally:
                        _ayh_kamera(k, True)
                for i in k:
                    a = AYH_ALETLER[i]
                    T = a['T']
                    dosya = "alet_%d" % (i + 1)
                    try:
                        _ayh_goster({i}, eski)
                        m = _ayh_maske(a['nesneler'], T, px_x, px_y)
                        Bt = _ayh_kes(B, U, T)
                        Wt = _ayh_kes(W, Uk, T)
                        St = _ayh_kes(S, Uk, T) if S is not None else Bt
                        cik = _ayh_katman(Bt, Wt, St, m)
                        if AYS_TOON:
                            cik = ayh_toon_golge(cik, dx=2 if pano == "sag" else -2)
                        _yaz(cik, os.path.join(CIKTI, dosya + ".png"))
                        yama_yaz(Bt, os.path.join(CIKTI, dosya + "_yok.png"), yumusak=AYH_YUMUSAK)
                        e = dict(kod=a['kod'], tur=a['tur'], grup=a['grup'], dosya=dosya)
                        e.update(_ayh_oran(T, px_x, px_y))
                        e.update(_ayh_oran(a['tik'], px_x, px_y, "t"))
                        e.update(px=round(a['pivot'][0], 5), py=round(a['pivot'][1], 5), boy=round(a['boy'], 4))
                        cikti[i] = e
                        log("alet katmani", a['kod'], dosya, "%dx%d" % (T[2] - T[0], T[3] - T[1]), "kume", kn)
                    except Exception:
                        log("HATA alet katmani", a['kod'], "(atlandi: o alet sallanmaz)\n" + traceback.format_exc())
            log("alet panosu %s: %d alet, %d kume, %.0f sn" % (pano, len(idx), len(kumeler), time.time() - t1))
    finally:
        for a in AYH_ALETLER:
            for o in a['nesneler']:
                o.hide_render = bool(eski.get(o.name, False))
        _ayh_kamera(range(len(AYH_ALETLER)), True)
    return [cikti[i] for i in sorted(cikti)]


def ayh_kutu_kareleri(px_x, px_y, ornek):
    """Alet cantasinin kareleri (kutu_<k>.png: kapak AYH_KUTU_ACI[k] derece acik). -> aletler.json'un "kutu"su ya da None.
    u253: FARK YONTEMI (kurulum_sahne.py > etkilesim_yamalari_yaz): kare = sahne.png + (kare k - kare 0), alfa YALNIZ kapagin ve
    golgesinin degistirdigi yerde (eskiden butun dikdortgen opak ve ayri cizildigi icin cevresi sahneden ayrisiyordu: isik
    havuzu, gurultu). Kare 0 (kapali) bos (saydam): sahnenin kendisi gorunur."""
    import numpy as np
    K = AYH_KUTU
    if K.get('mente') is None or not K.get('dolu'):
        log("UYARI: alet cantasi kaydedilmedi: canta kareleri yok")
        return None
    kare, kapali, acik = ayh_kutu_alanlari(px_x, px_y)
    t1 = time.time()
    yazilan = 0
    try:
        sahne = _oku(os.path.join(CIKTI, "sahne.png"))
    except Exception:
        log("HATA: alet cantasi icin sahne.png okunamadi\n" + traceback.format_exc())
        return None
    try:
        hamlar = []
        for k, aci in enumerate(AYH_KUTU_ACI):
            ayh_kutu_ayarla(aci)
            hamlar.append(_ayh_ciz("kutu_%d_ham" % k, px_x, px_y, ornek, kare))
    finally:
        ayh_kutu_ayarla(0.0)
    try:
        S = _kirp(sahne, kare, sahne.shape[0])[:, :, :3]
        hh = min([S.shape[0]] + [h.shape[0] for h in hamlar])
        ww = min([S.shape[1]] + [h.shape[1] for h in hamlar])
        S = S[:hh, :ww]
        k0 = hamlar[0][:hh, :ww, :3]
        s = px_x / 1920.0
        ys = np.minimum(np.arange(hh), np.arange(hh)[::-1]).astype(np.float32)[:, None]
        xs = np.minimum(np.arange(ww), np.arange(ww)[::-1]).astype(np.float32)[None, :]
        kenar = np.clip((np.minimum(ys, xs) + 0.5) / max(1.0, 4.0 * s), 0.0, 1.0)
        for k in range(len(AYH_KUTU_ACI)):
            cik = np.zeros((hh, ww, 4), dtype=np.float32)
            if k > 0:
                ki = hamlar[k][:hh, :ww, :3]
                w = degisen_agirlik(ki, k0, esik=0.02 if AYS_TOON else 0.035)
                w = np.clip(_bulanik(w.astype(np.float32), max(1, int(round(1.5 * s)))) * 1.15, 0.0, 1.0) * kenar
                renk = np.clip(S + (ki - k0), 0.0, 1.0)
                renk = renk * (1.0 - w[:, :, None]) + np.clip(ki, 0.0, 1.0) * w[:, :, None]
                cik[:, :, :3] = renk
                cik[:, :, 3] = w
            _yaz(cik, os.path.join(CIKTI, "kutu_%d.png" % k))
            yazilan += 1
    except Exception:
        log("HATA alet cantasi (birlestirme)\n" + traceback.format_exc())
        return None
    # eski (artik yazilmayan) kareler
    for ad in os.listdir(CIKTI):
        temel = ad[:-5] if ad.endswith(".meta") else ad
        if temel.startswith("kutu_") and temel.endswith(".png"):
            try:
                n = int(temel[5:-4])
            except ValueError:
                continue
            if n >= len(AYH_KUTU_ACI):
                try:
                    os.remove(os.path.join(CIKTI, ad))
                except Exception:
                    pass
    log("alet cantasi: %d kare %dx%d, %.0f sn" % (yazilan, kare[2] - kare[0], kare[3] - kare[1], time.time() - t1))
    if yazilan != len(AYH_KUTU_ACI):
        return None
    v = _ayh_oran(kare, px_x, px_y)
    v.update(_ayh_oran(kapali, px_x, px_y, "t"))
    v.update(_ayh_oran(acik, px_x, px_y, "a"))
    v.update(kare=len(AYH_KUTU_ACI), acilar=[float(a) for a in AYH_KUTU_ACI])
    return v


def ayh_toon_esik_yukle():
    """Toon hizli kip: kademe esikleri tam uretimin yazdigi toon_esik.json'dan (yoksa ilk yamadan bulunur: tabanla tutmayabilir)."""
    if AYAR.get('toon_esik'):
        return
    try:
        with open(_toon_esik_yolu(), "r", encoding="utf-8") as fh:
            TOON_DURUM['esik'] = tuple(float(x) for x in json.load(fh)["esik"])
        log("toon esikleri (diskten):", TOON_DURUM['esik'])
    except Exception as e:
        log("UYARI toon: %s okunamadi (once tam toon uretimi calismali); esikler ilk yamadan bulunacak" % _toon_esik_yolu(), e)


def ays_aletler_yaz(px_x, px_y, ornek):
    """Canli aletlerin ve alet cantasinin resimleri ve aletler.json (bkz. bolumun basi). Hata bir parcayi atlar, gerisi yazilir."""
    t0 = time.time()
    veri = {"aciklama": AYH_ACIKLAMA, "surum": AYH_SURUM, "genislik": int(px_x), "yukseklik": int(px_y), "aletler": []}
    try:
        k = ayh_kutu_kareleri(px_x, px_y, ornek)
        if k:
            veri["kutu"] = k
    except Exception:
        log("HATA alet cantasi kareleri (canta tiklanmaz)\n" + traceback.format_exc())
    try:
        veri["aletler"] = ayh_aletleri_ciz(px_x, px_y, ornek)
    except Exception:
        log("HATA asili aletler (aletler sallanmaz)\n" + traceback.format_exc())
    yol = os.path.join(CIKTI, "aletler.json")
    with open(yol, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(veri, fh, indent=2)
        fh.write("\n")
    log("yazildi", yol, "aletler", [a["kod"] for a in veri["aletler"]], "canta", "var" if "kutu" in veri else "YOK",
        "%.0f sn" % (time.time() - t0))


# ------------------------------------------------------------------ donen kure (canli; UiAyarlarKure.cs)
# Oyuncu bir dil secince masa kuresi o dilin ulkesi one gelecek sekilde doner (kisa yoldan, yumusak); kureye tiklayinca bir tur
# atar, surukleyince elle doner. Sahne cizimi DEGISMEZ (sahne.png'de kure AYS_KURE_BOYLAM'da); bu bolum yalniz ek resimler yazar:
#   kure_yanik.png   ATLAS: kurenin AYK kare (varsayilan 72: 5 derece adim) karesi, Dil nesnesinin spotu YANIKKEN (Dil sekmesi
#                    secili: dil secilirken gorunen hal). Kare k'da onde boylam0 + k x adim (dogu +). Her kare kurenin ekrandaki
#                    dikdortgeninin kirpilmis, saydam cizimi: renk butun sahneyle (isik, golge, yay, alan derinligi ayni:
#                    statik resmin ustune birebir oturur), alfa kurenin maskesi (maske_ciz: onundeki yay pimleri, dil kartlari
#                    holdout: maske onlarda kesilir, onler statik resimde kalir). Kurenin bicimi donerken degismez: maske tek.
#   kure_sonuk.png   ayni kareler spot SONUKKEN (oteki sekmeler). Ayrica cizilmez: kare 0 bir kez sonuk cizilir, oran = sonuk /
#                    yanik (piksel basina; isigin farki dokudan bagimsiz: renk = yansitma x isik) bu atlasin karelerine uygulanir
#                    (cizim sayisi yariya iner; toon'da kademe sinirlari ekranda sabit kalir, yine dogru).
#   kure.json        kirpma dikdortgeni (0-1), tiklama alani (kurenin kutusu), merkez ve yaricap, atlasin izgarasi (sutun x satir,
#                    hucre ve kare boyu, pay), boylam0 / adim, sahneBoylam, gercek (Dunya dokusu mu). AYRI dosya: yerlesim.json'a
#                    (ve "yalniz yerlesim" kipine) dokunulmaz. Uretim basinda silinir: yarim kalirsa arayuz kureyi canlandirmaz.
# Arayuz (UiAyarlarKure.cs): sonuk atlas vurgu yamasinin ustunde (kure hep dolu), yanik atlas onun ustunde, vurgu_dil
# yamasiyla AYNI saydamlikta (spot yanip sonerken birlikte); iki komsu kare arasinda capraz gecis (donerken akici), dururken tam kare.
# Olcek: klasikte kure_olcek (1,5: kare sahnenin 1,5 kati cozunurlukte; ekranda keskin), toon'da 1 (kareler tabanin isik
# ciziminin cevresinde birlestirilir: ks_toon_yama_cevreli; boyu sahneyle ayni olmali). Atlas toon'da en cok 2048 piksel
# (Editor/ArayuzDokuAyari.cs: AyarlarToon'da 4096 siniri yok), klasikte 4096.
# Hizli kip: KURYE_AYARLAR_SADECE=kure (sahne kurulur, yalniz bu bolum; diskteki sahne.png ve yerlesim korunur). Komut satiri:
#   blender -b -P Tools/Blender/ayarlar_sahne.py (KURYE_TYCOON_KOK=<Assets/KuryeTycoon>, KURYE_AYARLAR_SADECE=kure; toon icin
#   ayrica KURYE_AYARLAR_STIL=toon). "aletler" ile birlikte de olur: KURYE_AYARLAR_SADECE=aletler,kure.
AYK_SURUM = 1
AYK_SUTUN = 9           # atlasin sutun sayisi (72 kare: 9 x 8)
AYK_PAY = 2             # atlas hucresinin her kenarindaki bos (saydam) pay: bilinear suzgec komsu kareden sizmasin
AYK_KIRP = 3            # kurenin kutusunun cevresindeki pay (sahne pikseli; yumusak kenar ve alan derinligi)
AYK_ACIKLAMA = (
    "Ayarlar sahnesindeki donen masa kuresi (UiAyarlarKure.cs okur). Tools/Blender/ayarlar_sahne.py YAZAR (elle degistirme). "
    "Koordinatlar sahne.png'ye gore 0-1 (x saga, y asagi). genislik / yukseklik: sahnenin cizildigi boy (sahneninkiyle ayni "
    "degilse arayuz bu dosyayi kullanmaz). x0..y1: karelerin sahnedeki yeri; tx0..ty1: kurenin kutusu (tiklama ve surukleme); "
    "cx, cy: kurenin merkezi; r: ekrandaki yaricapi (resim genisligine oran). yanik / sonuk: atlaslarin adi (Dil spotu yanik / "
    "sonuk). Atlas: sutun x satir hucre, her hucre hucreG x hucreY piksel, kare hucrenin icinde pay kadar iceride (kareG x kareY); "
    "kare k satir k / sutun (ustten), sutun k % sutun. Kare k'da kameraya bakan boylam = boylam0 + k x adim (derece, dogu +). "
    "sahneBoylam: sahne.png'deki duragan kurenin boylami. egim: eksen egikligi (derece). gercek: yuzey gercek Dunya dokusu mu.")


def ays_kure_kutusu(px_x, px_y):
    """Kurenin resimdeki kutusu (u0, v0, u1, v1; 0-1), yuzeyinden orneklenen noktalarin izdusumunden (perspektifte kure elips
    gorunur: uc noktalar yeterince sik ornekle), merkezi ve yaricapi (0-1, resim genisligine oran)."""
    c = ays_dunya("dil", AYS_KURE)
    R = AYS_KURE_R
    nok = []
    for i in range(1, 36):
        t = math.pi * i / 36.0
        for j in range(72):
            f = 2.0 * math.pi * j / 72.0
            nok.append((c[0] + R * math.sin(t) * math.cos(f), c[1] + R * math.sin(t) * math.sin(f), c[2] + R * math.cos(t)))
    nok += [(c[0], c[1], c[2] + R), (c[0], c[1], c[2] - R)]
    k = ays_kutu(nok, px_x, px_y)
    m = ays_resimde(c, px_x, px_y)
    return k, m, (k[2] - k[0]) / 2.0


def ays_kure_kareleri(px_x, px_y, ornek):
    """Donen kurenin atlaslari ve kure.json (bkz. bolumun basi). -> yazildi mi. Hata log'a; sahne ve oteki ciktilar etkilenmez."""
    import numpy as np
    t0 = time.time()
    js = os.path.join(CIKTI, "kure.json")
    try:
        if os.path.exists(js):
            os.remove(js)                    # yarim kalirsa arayuz eski karelerle yanlis kureyi gostermesin
    except Exception:
        pass
    o = AYS_KURE_DURUM.get('kure')
    if o is None:
        log("UYARI kure: donen kure cizilmedi (kure_ciz?): kure kareleri yok")
        return False
    if not AYS_KURE_DURUM.get('gercek'):
        log("UYARI kure: Dunya dokusu yok; kareler eski cizimle (donen desen) uretilir")
    n = max(8, min(144, int(AYAR.get('kure_kare', 72))))
    adim = 360.0 / n
    s = 1.0 if AYS_TOON else max(1.0, min(2.0, float(AYAR.get('kure_olcek', 1.5))))
    PX, PY = int(round(px_x * s)), int(round(px_y * s))
    kutu, merkez, yaricap = ays_kure_kutusu(px_x, px_y)
    pay = int(math.ceil(AYK_KIRP * s))
    alan = (max(0, int(math.floor(kutu[0] * PX)) - pay), max(0, int(math.floor(kutu[1] * PY)) - pay),
            min(PX, int(math.ceil(kutu[2] * PX)) + pay), min(PY, int(math.ceil(kutu[3] * PY)) + pay))
    kw, kh = alan[2] - alan[0], alan[3] - alan[1]
    if kw < 8 or kh < 8:
        log("UYARI kure: kure resmin disinda:", alan)
        return False
    sutun = min(AYK_SUTUN, n)
    satir = int(math.ceil(n / float(sutun)))
    hg, hy = kw + 2 * AYK_PAY, kh + 2 * AYK_PAY
    sinir = 2048 if AYS_TOON else 4096
    if sutun * hg > sinir or satir * hy > sinir:
        log("UYARI kure: atlas %dx%d, %d sinirini asiyor: cfg.json'da kure_olcek'i ya da kure_kare'yi dusur" % (sutun * hg, satir * hy, sinir))
        return False
    kare_ornek = max(16, int(ornek))
    log("kure: %d kare (%.1f derece), olcek %.2f, kirpma %dx%d, ornek %d" % (n, adim, s, kw, kh, kare_ornek))
    eski_don = tuple(o.rotation_euler)
    try:
        # 1) maske (kurenin kaplamasi; onundekiler holdout): bicim donerken degismez, tek cizim
        m = _ayh_maske([o], alan, PX, PY)
        hh, ww = min(kh, m.shape[0]), min(kw, m.shape[1])
        # 2) kare 0 spot sonukken (sonuk atlasin isik orani icin)
        vurgu_ayarla(None)
        ays_kure_cevir(0.0)
        s0 = _ayh_ciz("kure_sonuk_0", PX, PY, kare_ornek, alan)
        # 3) kareler spot yanikken
        vurgu_ayarla("dil")
        kareler = []
        for k in range(n):
            ays_kure_cevir(k * adim)
            kareler.append(_ayh_ciz("kure_%03d" % k, PX, PY, kare_ornek, alan))
            if k == 0 or (k + 1) % 12 == 0:
                log("kure: kare %d / %d (%.0f sn)" % (k + 1, n, time.time() - t0))
    finally:
        vurgu_ayarla(None)
        o.rotation_euler = eski_don
    for d in [s0] + kareler:
        hh, ww = min(hh, d.shape[0]), min(ww, d.shape[1])
    m = np.clip(m[:hh, :ww], 0.0, 1.0).astype(np.float32)
    m[m < 0.004] = 0.0
    # isik orani (sonuk / yanik), kare 0'dan; koyu (derin deniz) piksellerde gurultu buyumesin: kucuk pay ve sinir
    e = 0.02
    oran = (s0[:hh, :ww, :3] + e) / (kareler[0][:hh, :ww, :3] + e)
    if not AYS_TOON:
        oran = _bulanik(oran.astype(np.float32), max(1, int(round(s))))
    oran = np.clip(oran, 0.0, 1.05).astype(np.float32)
    ah, aw = satir * hy, sutun * hg
    yanik = np.zeros((ah, aw, 4), dtype=np.float32)
    sonuk = np.zeros((ah, aw, 4), dtype=np.float32)
    for k, d in enumerate(kareler):
        c, r = k % sutun, k // sutun
        x0 = c * hg + AYK_PAY
        y0 = ah - (r + 1) * hy + AYK_PAY             # dizi satirlari alttan yukari; r ustten sayilir
        renk = np.clip(d[:hh, :ww, :3], 0.0, 1.0)
        yanik[y0:y0 + hh, x0:x0 + ww, :3] = renk
        yanik[y0:y0 + hh, x0:x0 + ww, 3] = m
        sonuk[y0:y0 + hh, x0:x0 + ww, :3] = np.clip(renk * oran, 0.0, 1.0)
        sonuk[y0:y0 + hh, x0:x0 + ww, 3] = m
    _yaz(yanik, os.path.join(CIKTI, "kure_yanik.png"))
    _yaz(sonuk, os.path.join(CIKTI, "kure_sonuk.png"))
    # kirpma dikdortgeni sahnenin 0-1'inde (gercek kare boyuyla)
    veri = {
        "aciklama": AYK_ACIKLAMA, "surum": AYK_SURUM, "genislik": int(px_x), "yukseklik": int(px_y),
        "x0": round(alan[0] / float(PX), 6), "y0": round(alan[1] / float(PY), 6),
        "x1": round((alan[0] + ww) / float(PX), 6), "y1": round((alan[1] + hh) / float(PY), 6),
        "tx0": round(kutu[0], 6), "ty0": round(kutu[1], 6), "tx1": round(kutu[2], 6), "ty1": round(kutu[3], 6),
        "cx": round(merkez[0], 6), "cy": round(merkez[1], 6), "r": round(yaricap, 6),
        "yanik": "kure_yanik", "sonuk": "kure_sonuk", "kare": n, "sutun": sutun, "satir": satir,
        "hucreG": hg, "hucreY": hy, "kareG": ww, "kareY": hh, "pay": AYK_PAY, "atlasG": aw, "atlasY": ah,
        "boylam0": 0.0, "adim": round(adim, 6), "sahneBoylam": float(AYS_KURE_BOYLAM), "egim": float(AYS_KURE_EGIM),
        "gercek": bool(AYS_KURE_DURUM.get('gercek')),
    }
    with open(js, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(veri, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    mb = sum(os.path.getsize(os.path.join(CIKTI, f)) for f in ("kure_yanik.png", "kure_sonuk.png")) / 1048576.0
    log("kure: atlaslar %dx%d (%.1f MB ikisi), %d kare, %.0f sn -> %s" % (aw, ah, mb, n, time.time() - t0, js))
    ayri = os.path.normcase(os.path.abspath(OUT_DIR)) != os.path.normcase(os.path.abspath(CIKTI))
    for ad in (os.listdir(OUT_DIR) if ayri else []):
        if ad.startswith("kure_") and ad.endswith(".png") and ad not in ("kure_yanik.png", "kure_sonuk.png"):
            try:
                os.remove(os.path.join(OUT_DIR, ad))   # ara cizimler (kure_000.png ...): ~/FoxCourier'da birikmesin
            except Exception:
                pass
    return True


# ------------------------------------------------------------------ toon stili (KURYE_AYARLAR_STIL=toon; deneme)
# Ana menu garajinin toon yontemi (ana_menu_garaj.py > "toon stili", TUR 3) bu sahneye: her cizim iki gecisten birlestirilir
# (RENK: butun malzemeler kendi boya rengini / kademelenmis desenini isik olarak yayar; ISIK: mat beyaz + AO temas golgesi,
# sahnenin isiklari; SONUC = RENK x dort kademe(ISIK), isik cizimi esikten once ~2 px bulanik, golgeler lacivert-mor, notr
# renkler hafifce lavantaya kayar). Fonksiyonlar (toon_ciz, toon_cift, toon_birlestir, _toon_incele, _toon_renk_mat...) ve
# varsayilanlar (AYAR_TOON) ana_menu_garaj.py'den, bu betigin ad alanina zaten yuklu (dosyanin basindaki exec): KOPYALANMADI,
# oradaki duzeltme buraya da yansir. Burada yalniz bu sahneye ozel kisim var:
#   - ays_toon_hazirla: isiklar sertlesir, dolgu kisilir; RENKLI saydam saplar (asetat tornavida sapi) duz renkli opak cizilir
#     (garajda saydam her sey gizlenir; burada sap kaybolurdu); renksiz cam (kavanoz, su terazisi tupu, sigorta kutusunun
#     penceresi) gizlenir: icindekiler gorunur, AO isinlarini kesmez.
#   - ays_toon_vurgu_yamalari_ciz: sekme nesnelerinin spot yamalari. Orijinaldeki fark yontemi (sahne + (yanik - sonuk)) kademe
#     sinirlarinda benek birakir; burada yama = sahnenin kendisi, yalniz spotun GERCEKTEN aydinlattigi piksellerde (isik
#     ciziminde yanik - sonuk > toon_vurgu_esik; sert kenarli havuz) yanik kademeli cizim, hafif sicak ve parlak
#     (toon_vurgu_renk: nesne zaten en aydinlik kademedeyse de havuz gorunsun). Degismeyen pikseller sahneyle birebir ayni
#     (dikis olmaz); arayuz toon'da yamayi TAM opak gosterir (AyarlarToon.uss), ara ton olusmaz.
# Toz hacmi ve alan derinligi kapali. Esikler tam karenin isik dagilimindan (toon_yuzde); OUT_DIR/toon_esik.json'a yazilir.
AYS_AYAR_TOON = dict(
    toon_vurgu_esik=0.05,               # spot havuzu: isik cizimindeki parlaklik artisi bunun ustundeyse piksel "aydinlanmis"
    toon_vurgu_renk=(1.10, 1.06, 0.97), # havuzun icindeki renk carpani (sicak, hafif parlak); (1, 1, 1) = yalniz kademe degisimi
    toon_cam_doygun=0.30,               # saydam malzemenin rengi bundan doygunsa (asetat sap) duz renkli opak cizilir
)


def _ays_doygunluk(c):
    en, ek = max(c[:3]), min(c[:3])
    return (en - ek) / en if en > 1e-4 else 0.0


def ays_toon_hazirla():
    """Sahne ve isiklar kurulduktan sonra, cizimden once (ana_menu_garaj.py > toon_hazirla'nin bu sahnedeki hali)."""
    kd, kb = float(AYAR['toon_dolgu']), float(AYAR['toon_isik_boy'])
    for lo in ISIKLAR:
        try:
            ld = lo.data
            if lo.name.startswith("Ays_dolgu"):
                ld.energy = ld.energy * kd
            if ld.type in ('POINT', 'SPOT'):
                ld.shadow_soft_size = ld.shadow_soft_size * kb
        except Exception as e:
            log("toon: isik ayarlanamadi:", getattr(lo, 'name', '?'), e)
    TOON_DURUM['boyanir'] = set()        # bu sahnede sirket rengine boyanan parca yok: butun notr renkler lavantaya kayabilir
    slotlar = _toon_slotlar()
    # renkli saydam malzemeler: duz renkli opak cift (toon_cift onbellegine onceden yazilir)
    ciftler = TOON_DURUM.setdefault('cift', {})
    renkli = 0
    for me, mats in slotlar:
        for m in mats:
            if m is None or m.name in ciftler:
                continue
            try:
                oz = _toon_incele(m)
                if oz['tur'] == 'saydam' and _ays_doygunluk(oz['renk']) >= float(AYAR['toon_cam_doygun']):
                    oz2 = dict(oz, tur='duz', desenli=False, alfa_bagli=False, b=None)
                    ciftler[m.name] = (_toon_renk_mat(m, oz2)[0], _toon_ortak('beyaz'))
                    renkli += 1
            except Exception:
                log("HATA toon: renkli cam cevrilemedi (gizlenecek):", m.name, "\n" + traceback.format_exc())
    n = 0
    for me, mats in slotlar:
        for m in mats:
            if m is not None:
                toon_cift(m)
                n += 1
    for m in (FLORESAN.get('yanik'), FLORESAN.get('sonuk')):
        if m is not None:
            toon_cift(m)
    # butun malzemesi saydam kalan nesneler (kavanoz cami, terazi tupu, pencere) hic cizilmez
    sy, gizlenen = TOON_DURUM.get('saydam'), 0
    if sy is not None:
        for o in SC.objects:
            me = getattr(o, 'data', None)
            if me is None or not hasattr(me, 'materials') or len(me.materials) == 0:
                continue
            if all(m is not None and toon_cift(m)[0] is sy for m in me.materials):
                o.hide_render = True
                gizlenen += 1
    log("toon malzemeleri: %d yuva, %d malzeme, %d isik yayan, %d renkli cam opak, %d saydam nesne gizlendi"
        % (n, len(ciftler), len(TOON_DURUM.get('isikli', [])), renkli, gizlenen))
    log("toon stili: toz ve alan derinligi kapali, dolgu x%.2f, isik boyu x%.2f" % (kd, kb))


def ays_toon_sayfa_denetle(sahne, px_x, px_y):
    """Defter sayfasinin yazi alani toon'da yeterince acik mi (arayuz ustune koyu murekkeple yazar)? Yalniz log'a uyari."""
    try:
        x0, y0, x1, y1 = ays_kutu(sayfa_noktalari(True), px_x, px_y)
        h, w = sahne.shape[0], sahne.shape[1]
        kes = sahne[int(h * (1.0 - y1)):int(h * (1.0 - y0)), int(w * x0):int(w * x1), :3]      # satirlar alttan yukari
        if kes.size == 0:
            return
        l = float((kes[:, :, 0] * 0.2126 + kes[:, :, 1] * 0.7152 + kes[:, :, 2] * 0.0722).mean())
        log("toon: defter sayfasinin ortalama parlakligi %.2f" % l + ("" if l >= 0.55 else
            "  UYARI: sayfa koyu kademede kaliyor, koyu yazi zor okunur. cfg.json'da floresan_isik'i artir ya da toon_yuzde'yi "
            "dusur (or. [14, 32, 54]) ve yeniden uret."))
    except Exception as e:
        log("toon: sayfa denetlenemedi:", e)


def ays_toon_vurgu_yamalari_ciz(sahne, px_x, px_y, ornek, kodlar=None):
    """vurgu_yamalari_ciz'in toon hali (bkz. "toon stili"): yama = sahne, spotun aydinlattigi sert kenarli havuzda yanik cizim.
    kodlar: yalniz bu sekmelerin yamalari (None: hepsi; yalniz-kamera kipi)."""
    import numpy as np
    y_isik = os.path.join(OUT_DIR, "toon_isik.png")          # toon_ciz'in her cagrida yazdigi isik cizimi
    esik = max(1e-3, float(AYAR['toon_vurgu_esik']))
    carpan = np.array([float(x) for x in AYAR['toon_vurgu_renk'][:3]], dtype=np.float32)
    r = int(round(float(AYAR['toon_isik_bulanik']) * px_x / 1920.0))
    try:
        for kod, cx in AYS_SEKMELER:
            if kodlar is not None and kod not in kodlar:
                continue
            t2 = time.time()
            try:
                alan = vurgu_alani_px(cx, px_x, px_y)
                y0, y1 = os.path.join(OUT_DIR, "vurgu_%s_0.png" % kod), os.path.join(OUT_DIR, "vurgu_%s_1.png" % kod)
                vurgu_ayarla(None)
                toon_ciz(y0, px_x, px_y, ornek, alan)
                i0 = _oku(y_isik)
                vurgu_ayarla(kod)
                toon_ciz(y1, px_x, px_y, ornek, alan)
                # LEKE (ana_menu_garaj.py TUR 4): yanik kare tabanin ham isiginin cevresinde yeniden birlesir (genis suzgecin kenar
                # etkisi havuzda tabandan farkli kademe birakmasin; kurulum_sahne.py > ks_toon_cevreli). toon_isik.png degismez.
                ks_toon_yama_cevreli(y1, alan, px_x, px_y, toon_birlestir)
                i1 = _oku(y_isik)
                k1 = _oku(y1)
                taban = _kirp(sahne, alan, sahne.shape[0])
                hh = min(taban.shape[0], k1.shape[0], i0.shape[0], i1.shape[0])
                ww = min(taban.shape[1], k1.shape[1], i0.shape[1], i1.shape[1])
                a0, a1 = i0[:hh, :ww, :3].astype(np.float32), i1[:hh, :ww, :3].astype(np.float32)
                # isik yayanlar isik ciziminde macenta (toon_birlestir): havuzun carpani onlara uygulanmaz
                m = np.clip((np.minimum(a1[:, :, 0], a1[:, :, 2]) - a1[:, :, 1] - 0.3) / 0.5, 0.0, 1.0)[:, :, None]
                fark = (_toon_parlaklik(a1, np) - _toon_parlaklik(a0, np))[:, :, None]
                if r >= 1:
                    fark = _kutu_bulanik(fark, r, np)        # esikten once: havuzun kenari keskin kalir, benek gider
                w = np.clip((fark - esik) / 0.01 + 0.5, 0.0, 1.0)
                yanik = np.clip(k1[:hh, :ww, :3] * (1.0 + (carpan - 1.0) * (1.0 - m)), 0.0, 1.0)
                renk = taban[:hh, :ww, :3] * (1.0 - w) + yanik * w
                n = yama_yaz(renk, os.path.join(CIKTI, "vurgu_%s.png" % kod), yumusak=max(8, int(26 * px_y / 1080)))
                log("vurgu yamasi (toon)", kod, "%.2f MB, %.0f sn, havuz %%%.1f" % (n / 1048576.0, time.time() - t2, 100.0 * float(w.mean())), alan)
                if float(w.mean()) < 0.002:
                    log("UYARI toon: %s spotu isik ciziminde fark yaratmadi (yama sahneyle ayni); cfg.json'da vurgu'yu artir ya da "
                        "toon_vurgu_esik'i dusur" % kod)
            except Exception:
                log("HATA vurgu yamasi", kod, "(atlandi)\n" + traceback.format_exc())
    finally:
        vurgu_ayarla(None)


# ------------------------------------------------------------------ yalniz kamera (hizli kip; KURYE_AYARLAR_SADECE=kamera)
# Grafik nesnesi (kamera) degisince tam uretim (25+ dk) yerine yalniz kameranin bolgesi yeniden cizilir, diskteki resimlere
# YAMA gibi islenir (odul duvarindaki "yalniz ust kisim" gibi). Bolge = Grafik nesnesinin vurgu yamasinin dikdortgeni
# (vurgu_alani_px: nesnenin iki yaninda 0.42 m, tezgahin on kenarindan duvara; kamera, tripod ve golgeleri icinde kalir).
#   1) sahne.png: bolge spotlar sonukken cizilir (tam uretimdeki ornek sayisi), kenari yumusak (yama_yaz'in gecisi) eski
#      sahnenin ustune islenir; gerisi piksel piksel ayni kalir. Toon: toon_ciz + tabanin isiginin cevresinde birlesim
#      (ks_toon_yama_cevreli; esikler tam uretimin toon_esik.json'undan), sonra tabanin ham isik cizimi (toon_isik_taban.png)
#      bolgede guncellenir: sonraki vurgu yamalari yeni kameranin isigini gorur.
#   2) vurgu_<kod>.png: dikdortgeni bolgeyle kesisen BUTUN sekmelerin yamalari yeniden (grafik + iki komsusu ekran ve klavye:
#      onlarin yamalarinin kenarinda da kamera var; yoksa o sekme secilince eski kameranin parcasi gorunurdu).
#   3) yerlesim.json yeniden yazilir (nesne kutusu, canli.objektif / objektifKutu / kameraIsik yeni kameraya gore).
# Donen kurenin atlaslari, asili aletler ve alet cantasi bu bolgenin disinda: dokunulmaz (kesisirse log'a UYARI).
# Degisen dosyalarin eski halleri OUT_DIR/kamera_yedek_<tarih>/ altina kopyalanir.
# Kosullar: diskteki sahne.png bu betigin (kamera disinda) ayni haliyle uretilmis olmali; toon'da OUT_DIR'de tam toon
# uretiminin toon_esik.json ve toon_isik_taban.png dosyalari olmali (yoksa hicbir seye dokunmadan durur: tam uretim gerekir).
# Sinir: bolgenin kenarindaki yumusak gecis seridinde (26 piksel) eski ve yeni cizimin gurultusu karisir (klasikte gozle
# gorulmez; toon'da kademe siniri bir iki piksel oynayabilir). Kusursuz sonuc icin tam uretim.
def ays_kamera_alani_px(px_x, px_y):
    """Yalniz-kamera kipinin yeniden cizdigi dikdortgen (piksel; x0, y0, x1, y1 sol ustten): Grafik'in vurgu yamasinin alani."""
    return vurgu_alani_px(dict(AYS_SEKMELER)["grafik"], px_x, px_y)


def ays_kamera_kodlari(px_x, px_y):
    """Vurgu yamasi kamera bolgesiyle kesisen sekmelerin kodlari (AYS_SEKMELER sirasiyla)."""
    a = ays_kamera_alani_px(px_x, px_y)
    out = []
    for kod, cx in AYS_SEKMELER:
        b = vurgu_alani_px(cx, px_x, px_y)
        if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
            out.append(kod)
    return out


def ays_kamera_yumusak(px_y):
    """Yamalarin kenarindaki yumusak gecisin genisligi (piksel; vurgu yamalarininkiyle ayni)."""
    return max(8, int(26 * px_y / 1080))


def ays_yama_isle(taban, yama, alan, yumusak):
    """taban (h, w, 3+; satirlar alttan yukari) dizisine yama'yi (alan dikdortgeninin cizimi; ayni sira) kenari yumusak isler
    (yama_yaz'in alfa egrisi: kenarda 0, yumusak piksel iceride 1). Yerinde degistirir; islenen (yukseklik, genislik) doner.
    Yalniz numpy: Blender'siz denenebilir."""
    import numpy as np
    x0, y0, x1, y1 = alan
    h_tam = taban.shape[0]
    hedef = taban[h_tam - y1:h_tam - y0, x0:x1]
    hh, ww = min(hedef.shape[0], yama.shape[0]), min(hedef.shape[1], yama.shape[1])
    if hh < 2 or ww < 2:
        return (0, 0)
    ys = np.minimum(np.arange(hh), np.arange(hh)[::-1]).astype(np.float32)[:, None]
    xs = np.minimum(np.arange(ww), np.arange(ww)[::-1]).astype(np.float32)[None, :]
    al = np.clip((np.minimum(ys, xs) + 0.5) / float(max(1, yumusak)), 0.0, 1.0)
    al = (al * al * (3 - 2 * al))[:, :, None]
    hedef[:hh, :ww, :3] = hedef[:hh, :ww, :3] * (1.0 - al) + yama[:hh, :ww, :3] * al
    return (hh, ww)


def ays_kamera_yamala(px_x, px_y, ornek, ornek_vurgu):
    """Yalniz-kamera kipi (bkz. bolumun basi). -> yazildi mi. Kosul saglanmiyorsa hicbir dosyaya dokunmaz."""
    import numpy as np
    import shutil
    t0 = time.time()
    sahne_yol = os.path.join(CIKTI, "sahne.png")
    alan = ays_kamera_alani_px(px_x, px_y)
    kodlar = ays_kamera_kodlari(px_x, px_y)
    log("yalniz kamera: stil", AYS_KAMERA_STIL, "bolge", alan, "vurgu yamalari", kodlar)
    if alan[2] - alan[0] < 16 or alan[3] - alan[1] < 16:
        log("HATA yalniz kamera: bolge resmin disinda", alan)
        return False
    if AYS_TOON:
        eksik = [y for y in (_toon_esik_yolu(), _ks_toon_taban_yolu()) if not os.path.exists(y)]
        if AYAR.get('toon_esik'):
            eksik = [y for y in eksik if y != _toon_esik_yolu()]
        if eksik or ('esik' not in TOON_DURUM and not AYAR.get('toon_esik')):
            log("HATA yalniz kamera (toon): tam toon uretiminin dosyalari yok:", eksik, "-> hicbir seye dokunulmadi. Once "
                "'Ayarlar sahnesini uret (toon deneme)' (tam uretim) calismali.")
            return False
    # kesisim denetimi: kure ve alet cantasi kareleri bu bolgenin disinda olmali (oyleyse dokunmaya gerek yok)
    try:
        kk = ays_kure_kutusu(px_x, px_y)[0]
        kure_px = (int(kk[0] * px_x) - AYK_KIRP, int(kk[1] * px_y) - AYK_KIRP, int(kk[2] * px_x) + AYK_KIRP, int(kk[3] * px_y) + AYK_KIRP)
        for ad, r in (("donen kure", kure_px), ("alet cantasi", ayh_kutu_alanlari(px_x, px_y)[0])):
            if _ayh_kesisir(alan, r):
                log("UYARI yalniz kamera: %s kareleri kamera bolgesiyle kesisiyor %s: onlar da yeniden uretilmeli (tam uretim)" % (ad, r))
    except Exception as e:
        log("yalniz kamera: kesisim denetlenemedi:", e)
    # yedek
    try:
        yedek = os.path.join(OUT_DIR, "kamera_yedek_" + time.strftime("%Y%m%d_%H%M%S"))
        os.makedirs(yedek, exist_ok=True)
        for ad in ["sahne.png", "yerlesim.json"] + ["vurgu_%s.png" % k for k in kodlar]:
            if os.path.exists(os.path.join(CIKTI, ad)):
                shutil.copyfile(os.path.join(CIKTI, ad), os.path.join(yedek, ad))
        if AYS_TOON and os.path.exists(_ks_toon_taban_yolu()):
            shutil.copyfile(_ks_toon_taban_yolu(), os.path.join(yedek, os.path.basename(_ks_toon_taban_yolu())))
        log("yalniz kamera: eski dosyalarin yedegi", yedek)
    except Exception as e:
        log("UYARI yalniz kamera: yedek alinamadi (devam):", e)
    sahne = np.array(_oku(sahne_yol), dtype=np.float32)
    if sahne.shape[0] != px_y or sahne.shape[1] != px_x:
        log("HATA yalniz kamera: sahne.png'nin boyu beklenenden farkli", sahne.shape, (px_y, px_x))
        return False
    # 1) bolge, spotlar sonuk
    vurgu_ayarla(None)
    y_k = os.path.join(OUT_DIR, "kamera_bolge.png")
    if AYS_TOON:
        toon_ciz(y_k, px_x, px_y, ornek, alan)
        isik = np.array(_oku(os.path.join(OUT_DIR, "toon_isik.png")), dtype=np.float32)
        if not ks_toon_yama_cevreli(y_k, alan, px_x, px_y, toon_birlestir):
            log("UYARI yalniz kamera (toon): bolge tabanin cevresinde birlestirilemedi; kenarda kademe farki olabilir")
        # tabanin ham isik cizimi bolgede yenilenir (vurgu yamalari bunun cevresinde birlesir)
        try:
            taban = ks_toon_taban_isik()
            if taban is not None and taban.shape[0] == px_y and taban.shape[1] == px_x:
                taban = np.array(taban, dtype=np.float32)
                hedef = taban[px_y - alan[3]:px_y - alan[1], alan[0]:alan[2]]
                hh, ww = min(hedef.shape[0], isik.shape[0]), min(hedef.shape[1], isik.shape[1])
                hedef[:hh, :ww, :3] = isik[:hh, :ww, :3]
                _yaz(taban, _ks_toon_taban_yolu())
                _KS_TOON_TABAN[_ks_toon_taban_yolu()] = taban
                log("yalniz kamera (toon): tabanin isik cizimi bolgede guncellendi")
        except Exception:
            log("UYARI yalniz kamera (toon): tabanin isik cizimi guncellenemedi\n" + traceback.format_exc())
    else:
        ciz(y_k, px_x, px_y, ornek, alan)
    bolge = _oku(y_k)
    n = ays_yama_isle(sahne, bolge, alan, ays_kamera_yumusak(px_y))
    if n[0] < 2:
        log("HATA yalniz kamera: bolge cizimi bos", bolge.shape)
        return False
    sahne[:, :, 3] = 1.0
    _yaz(sahne, sahne_yol)
    log("yalniz kamera: sahne.png'ye islendi %dx%d, %.2f MB, %.0f sn" % (n[1], n[0], os.path.getsize(sahne_yol) / 1048576.0, time.time() - t0))
    # 2) bolgeyle kesisen vurgu yamalari (yeni sahnenin ustune)
    t2 = time.time()
    if AYS_TOON:
        ays_toon_vurgu_yamalari_ciz(sahne, px_x, px_y, ornek_vurgu, kodlar)
    else:
        vurgu_yamalari_ciz(sahne, px_x, px_y, ornek_vurgu, kodlar)
    log("yalniz kamera: vurgu yamalari %.0f sn" % (time.time() - t2))
    # 3) yerlesim
    ays_yerlesim_yaz(px_x, px_y)
    return True


# ------------------------------------------------------------------ ana
def ays_yalniz_yerlesim():
    """Render yok: yerlesim.json yalniz sabitlerden. Boy diskteki sahne.png'den (yoksa AYAR)."""
    os.makedirs(CIKTI, exist_ok=True)
    try:
        ays_ayar_oku()
    except Exception as e:
        log("cfg.json okunamadi:", e)
    px_x, px_y = int(AYAR['genislik']), int(AYAR['yukseklik'])
    boy = png_boyu(os.path.join(CIKTI, "sahne.png"))
    if boy is not None:
        px_x, px_y = boy
    log("YALNIZ YERLESIM (render yok); boy", px_x, px_y, "(diskteki sahne.png)" if boy is not None else "(AYAR; sahne.png yok)")
    ays_yerlesim_yaz(px_x, px_y)
    log("AYARLAR SAHNESI YERLESIMI BITTI ->", CIKTI)


def ana():
    global SC, ROOT
    os.makedirs(OUT_DIR, exist_ok=True)
    if AYS_TOON:
        AYAR.update(AYAR_TOON)          # toon varsayilanlari (ana_menu_garaj.py) + bu sahnenin ekleri; cfg.json hepsini ezebilir
        AYAR.update(AYS_AYAR_TOON)
    ays_ayar_oku()
    if AYS_TOON:
        AYAR['toz'] = 0.0               # toon: toz hacmi yok (duz renkli cizimde hacim kullanilmaz)
        TOON_DURUM.clear()
    os.makedirs(CIKTI, exist_ok=True)
    secim = set(s.strip() for s in os.environ.get("KURYE_HUD_SADECE", "").split(",") if s.strip())
    px_x, px_y, ornek = int(AYAR['genislik']), int(AYAR['yukseklik']), int(AYAR['ornek'])
    if "hizli" in secim:
        px_x, px_y, ornek = px_x // 2, px_y // 2, max(16, ornek // 6)
    yalniz_aletler, yalniz_kure, yalniz_kamera = AYS_YALNIZ_ALETLER, AYS_YALNIZ_KURE, AYS_YALNIZ_KAMERA
    if yalniz_aletler or yalniz_kure or yalniz_kamera:
        # canli aletlerin / kurenin / kameranin hizli kipi: boy diskteki sahne.png'den (yamalar ona oturur); sahne yoksa tam uretim
        boy = png_boyu(os.path.join(CIKTI, "sahne.png"))
        if boy is None:
            log("UYARI: sahne.png yok; KURYE_AYARLAR_SADECE=aletler / kure / kamera icin once tam uretim gerekir (tam uretime geciliyor)")
            yalniz_aletler = yalniz_kure = yalniz_kamera = False
        else:
            px_x, px_y = boy
    tw = ays_tw(px_x, px_y)
    log("blender", bpy.app.version_string, "ayar", AYAR, "secim", sorted(secim), "boy", px_x, px_y, "ornek", ornek)
    win = bpy.context.window
    prev = win.scene if win else None
    SC = bpy.data.scenes.new("AyarlarSahne_tmp")
    if win:
        win.scene = SC
    world = bpy.data.worlds.new("AyarlarSahne_World")
    try:
        try:
            world.use_nodes = True
        except Exception:
            pass
        SC.world = world
        bg = world.node_tree.nodes.get("Background")
        if bg:
            bg.inputs[0].default_value = (0.02, 0.018, 0.016, 1)      # kapali oda: dunya isigi yok denecek kadar
            bg.inputs[1].default_value = 0.05
        cd = bpy.data.cameras.new("AyarlarSahne_Cam")
        cd.sensor_width = 36
        cd.sensor_fit = 'HORIZONTAL'
        cd.type = 'PERSP'
        cd.lens = 36.0 / tw
        cd.shift_x = 0.0
        cd.shift_y = (AYS_A_UST - AYS_TH / 2.0) / tw
        cd.clip_start = 0.1
        cd.clip_end = 60.0
        try:
            cd.dof.use_dof = True
            cd.dof.focus_distance = float(AYAR['odak'])
            cd.dof.aperture_fstop = float(AYAR['fstop'])
        except Exception as e:
            log("alan derinligi yok:", e)
        if AYS_TOON:
            try:
                cd.dof.use_dof = False      # toon: her sey keskin ve duz (bulanik kenar ara ton uretir)
            except Exception:
                pass
        _MADE['cameras'].append(cd)
        cam_o = bpy.data.objects.new("AyarlarSahne_Cam", cd)
        SC.collection.objects.link(cam_o)
        SC.camera = cam_o
        cam_o.location = AYS_KAM
        cam_o.rotation_euler = (math.pi / 2, 0.0, 0.0)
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
        log("sahne hazir, gorunum", SC.view_settings.view_transform, "aygit", SC.cycles.device)

        t1 = time.time()
        ROOT = None
        parcalar = (
            ("oda", atolye_oda_ciz),
            ("ayar defteri", defter_ciz),
            ("tezgah", tezgah_ciz),
            ("sekme nesneleri", sekme_nesneleri_ciz),
            ("panolar ve aletler", panolar_ciz),
            ("tezgahin ustu", tezgah_ustu_ciz),
            ("floresan", floresan_ciz),
            # kurulumdaki emaye abajurlu ampul (-1.15, -0.95): sola ve biraz one tasinir (kadrajin ustunde kalir; sol
            # panoya ve tezgaha sicak havuz, defterin kagidini sarartmaz)
            ("ampul", lambda: yerlestir(ampul_ciz, d=(-0.75, -0.25, 0.0))),
        )
        for ad, fn in parcalar:
            try:
                fn()
            except Exception:
                kok_kapat()
                log("HATA", ad, "(atlandi)\n" + traceback.format_exc())
        atolye_isiklari_kur()
        vurgu_ayarla(None)
        if AYS_TOON:
            ays_toon_hazirla()          # isiklar sertlesir, toon malzeme ciftleri kurulur
            if yalniz_aletler or yalniz_kure or yalniz_kamera:
                ayh_toon_esik_yukle()   # hizli kip: tam karenin esikleri diskten (yamalar tabanla ayni kademede)
        log("kuruldu: %d nesne %.1fs" % (len(OBJS), time.time() - t1))
        kure_ornek = max(16, int(AYAR['ornek_kare']) * ornek // max(1, int(AYAR['ornek'])))

        if yalniz_aletler or yalniz_kure or yalniz_kamera:
            # KURYE_AYARLAR_SADECE=aletler: yalniz canli aletler ve alet cantasi; =kure: yalniz donen kure; =kamera: yalniz Grafik
            # nesnesinin bolgesi (once o: sahne.png degisir) (diskteki sahne.png bu betikle uretilmis olmali)
            if yalniz_kamera:
                try:
                    tamam = ays_kamera_yamala(px_x, px_y, ornek, max(16, int(AYAR['ornek_kare']) * ornek // max(1, int(AYAR['ornek']))))
                except Exception:
                    tamam = False
                    log("HATA yalniz kamera\n" + traceback.format_exc())
                log("YALNIZ KAMERA %s %.1fs" % ("bitti" if tamam else "YAPILAMADI (tam uretim gerekir; yukaridaki HATA satirina bak)", time.time() - t1))
            if yalniz_aletler:
                ays_aletler_yaz(px_x, px_y, ornek)
                log("YALNIZ ASILI ALETLER VE ALET CANTASI bitti %.1fs" % (time.time() - t1))
            if yalniz_kure:
                try:
                    ays_kure_kareleri(px_x, px_y, kure_ornek)
                except Exception:
                    log("HATA donen kure (kure donmez)\n" + traceback.format_exc())
                log("YALNIZ DONEN KURE bitti %.1fs" % (time.time() - t1))
            return

        # 1) sahne (opak; spotlar sonuk)
        sahne_yol = os.path.join(CIKTI, "sahne.png")
        if AYS_TOON:
            toon_ciz(sahne_yol, px_x, px_y, ornek)
            ks_toon_taban_isik_kaydet(os.path.join(OUT_DIR, "toon_isik.png"))     # vurgu yamalari bunun cevresinde birlesir
        else:
            ciz(sahne_yol, px_x, px_y, ornek)
        mb = os.path.getsize(sahne_yol) / 1048576.0
        log("sahne.png %.1f MB, %.0f sn" % (mb, time.time() - t1) + ("  UYARI: 10 MB'tan buyuk, cfg.json'da boyu kucult" if mb > 10 else ""))

        # 2) vurgu yamalari (her sekme nesnesinin spotu)
        t2 = time.time()
        try:
            sahne = _oku(sahne_yol)
            if AYS_TOON:
                ays_toon_sayfa_denetle(sahne, px_x, px_y)
                ays_toon_vurgu_yamalari_ciz(sahne, px_x, px_y, max(16, int(AYAR['ornek_kare']) * ornek // max(1, int(AYAR['ornek']))))
            else:
                vurgu_yamalari_ciz(sahne, px_x, px_y, max(16, int(AYAR['ornek_kare']) * ornek // max(1, int(AYAR['ornek']))))
        except Exception:
            log("HATA vurgu yamalari (atlandi)\n" + traceback.format_exc())
        log("vurgu yamalari %.0f sn" % (time.time() - t2))

        # 2b) canli aletler (asili aletlerin katmanlari ve yamalari, alet cantasinin kareleri; aletler.json)
        try:
            ays_aletler_yaz(px_x, px_y, ornek)
        except Exception:
            log("HATA canli aletler (atlandi)\n" + traceback.format_exc())

        # 2c) donen kure (kure_yanik.png / kure_sonuk.png atlaslari, kure.json); cfg.json'da "kure": false kapatir
        if bool(AYAR.get('kure', True)):
            t3 = time.time()
            try:
                ays_kure_kareleri(px_x, px_y, kure_ornek)
            except Exception:
                log("HATA donen kure (atlandi: kure donmez)\n" + traceback.format_exc())
            log("donen kure %.0f sn" % (time.time() - t3))

        # 3) yerlesim
        ays_yerlesim_yaz(px_x, px_y)
        log("ok ayarlar sahnesi %.1fs" % (time.time() - t1))
    finally:
        temizle()
        FLORESAN.clear()
        VURGU.clear()
        for img in AYS_KURE_DURUM.get('resimler', []):
            try:
                bpy.data.images.remove(img)
            except Exception:
                pass
        AYS_KURE_DURUM.clear()
        if AYS_TOON:
            TOON_DURUM.clear()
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
        log("AYARLAR SAHNESI BITTI ->", CIKTI)


try:
    if AYS_YALNIZ_YERLESIM:
        ays_yalniz_yerlesim()
    else:
        ana()
except Exception:
    log("FATAL\n" + traceback.format_exc())
    raise
