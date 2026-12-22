# -*- coding: utf-8 -*-
"""Kurye Tycoon - Odul duvari: Ustalik albumunun kartlari garaj ofisinin odul duvarinda.
Unity: Kurye Tycoon > Blender > Odul duvarini uret. Blender 4.x arka planda (-b) calisir; Text Editor'den de olur.

Sahne: yeni oyun ekranindaki garaj ofisinin (Tools/Blender/kurulum_sahne.py) KARSI duvari; malzemeler oradakilerle ayni
kurulur. Eski boyali siva duvar (ustu kirli beyaz / bej, catlak ve akinti izli; altta 1 m yer yer soyulmus yesil-gri yagli boya
kusak ve ustunde koyu cizgi), koyu asinmis profilli supurgelik (ek yerleri ince koyu derz), tavana yakin galvaniz elektrik borusu (kelepceli; solda buat, inen boru
ve anahtar), yag lekeli catlak beton zemin. Her sayfa grubu duvara vidalanmis cam citali bir delikli panoda (sunta / duralit):
odul civileri panoya cakili. Her panonun hemen ustunde, duvarda bir floresan armatur (atolye tipi: iki kisa galvaniz kolla
duvara tutturulmus, panoya dogru egik firin boyali sac govde (katlanmis kanal, uc kapaklari) ve acik kanatli yansitici, altinda tek ciplak T8 tup, uclarinda duylar; kablosu duvardan
yukari, yatay galvaniz borudaki buata gider) ve gorunmeyen, golgesiz bir tavan dolgu spotu. Solda ust uste teslimat kolileri ve
duvara dayali firca supurge, sagda boyali celik raf: ustunde kucuk bir kupa ve klasorler, alt katlarda koliler.
Cevre bilerek daginik ve simetrisiz ("simge gibi" tek tek duran esya yok): soldaki koliler farkli boyda ve carpik, usttekinin
agzi acik; supurgenin yaninda galvaniz kova; supurgeyle pano arasinda civide yirtmali (gunluk) duvar takvimi: karton arkalikta
manzara baskisi, sac zimba seridi, yaprak destesi; gunun yapragi BOS (bugunun tarihini arayuz yazar). Rafin ust tablasi bir "ani
kosesi": hafif donuk kupa (kaidesinde yazi plakasi), cerceveli fotograf, ust uste eski madalya kutulari (biri acik), farkli renk
ve kalinlikta, sararmis el yazili etiketli klasorler (biri otekilere yaslanmis); orta katta koli, kagit desteleri, bant rulosu ve
bir kurye kaski; rafin ustundeki duvarda selobantla tutturulmus "ORDER PLEASE" sirket afisi (A2; motosikletli kurye, sehir silueti,
gunes; kat izli, solmus, bir kosesi kalkik). Afisin ve takvimin baskilari resim: Tools/Blender/odul_resim.py (numpy ile boyanir;
bu betik ice aktarir). Uc pano, yuvalar, plakalar, oduller AYNI yerde.
Isik anahtari (solda) iki konumlu: sahne ACIK konumla cizilir; KAPALI konumun kucuk yamasi anahtar_kapali.png (arayuzde anahtara
tiklaninca oda isiklari soner). Kapaginda oval gosterge penceresi: isiklar acikken yesil, kapaliyken turuncu yanar. Arayuzun hareketli katmanlarinin yerleri canli.json'da (asagida "canlilik" bolumu).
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
  belge   - gonyeli dort citali profilli cerceve (ceviz / eskimis yaldiz / abanoz lake / mese, altin boncuklu, sirtinda ince yaldiz
            cizgi), Fresnel yansimali cam, 45 derece kesikli paspartu, lifli kagit: baski cerceve ve kose suslemeleri, gomme
            kabartma cizgi, altin varak kabartma simge, susleme, imza, kabartmali muhur (tirtikli altin rozet, kirmizi mum ya da
            altin madalyon) ve kurdeleler. YAZI YOK: basligi, odulun adini, sirketi, bonusu ve tarihi arayuz dile gore yazar
            (belgeler.json; UiAlbumBelge.cs). Arkadaki tel civinin govdesinden gecer, cerceve hafif egik asili
  plaket  - ogee frezeli koyu cilali ceviz kaide, kenari kirik (bevel) kalin pirinc levha: cilali yuvarlak kenar citasi, ince
            fircalanmis zemin (leke yok), kazinmis ic cerceve ve susleme, kalin yastik profilli kabartma simge (ustunde ince
            ayrinti cizgileri), fincan pullu yarikli vidalar; altinda kazinmis yazili, kenari kirik isim levhasi
  madalya - civinin govdesinden sarkan grogren dokulu cizgili kumas kurdele, atlama halkasi ve kulp, torna profilli basilmis madalya:
            iki tonlu (alan saten mat; kenar bandi, boncuk dizisi, yay yazisi, yildiz ayiraclar, defne dallari ve kabartma simge
            ayna cilali); "ay" gumus, digerleri altin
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
  kupa_isik.png        - raftaki kupanin dikdortgeni, isik katmani kupayi KAPSAMAYAN lambalar yanarken (kupadaki yansima;
                         sahne.png'den fark). "sahne" ya da "kupa" istenince cizilir
  kupa_karanlik.png    - ayni dikdortgen, isiklar kapaliyken (yansima sonmus, soldan cok zayif turuncu kenar isigi; fark)
  ust.png, ust_isik.png, ust_parlak.png, ust_sonuk.png, ust_kart.png - ekranin ust kismi SAHNENIN PARCASI (u382, u383): baslik
                         duvara asili cerceveli belge (muhurlu), Geri duvara monte ici aydinlatmali yesil ACIL CIKIS tabelasi
                         (u385; ust_sonuk.png: tabelanin isigi kesikken farki, arayuz ara sira kirpistirir), aciklama civiye asili
                         "?" kargo etiketi ve onun one gelmis hali. sahne.png'ye girmezler: sahnenin kucuk bir dikdortgeninin yamalari (lambalar
                         sonuk / en yakin lamba yanik / ustune gelince parlak). Yazilari arayuz yazar (canli.json > ust).
                         Tam uretimde ya da "ust" istenince ("ust_kart": yalniz iri etiket). Ayrintisi: "ust kisim" bolumleri
  ust_kart2.png        - "?"ye tiklayinca ortada acilan odak kartinin YENI hali: gercek 3B kraft kargo etiketi (kalin pahli
                         karton, koseleri kivrik, pirinc kusgozu, arkadan gelen bukulmus sicim; yazi alani duz ve bos).
                         canli.json > ust > kart2 / kart2Yazi. Tam uretimde, "ust" ya da "ust_kart2" istenince (yalniz o:
                         Unity: Kurye Tycoon > Blender > Odul duvari: yalniz soru karti ...). Eski ust_kart.png yedekte
                         durur. Ayrintisi: "ust kisim: 3B kraft soru karti" bolumu
  canli.json           - arayuz canliliginin yerleri (anahtar, tus, gosterge, yama, tupler, kupa, kupaYama, kupaLamba, orumcek,
                         fare cizgisi, fareOn, takvim, orumcekYerler / orumcekBolgeler, kedi); render'siz yazilir
  fare.png             - supurgeligin dibinden kosan farenin kareleri (atlas: 8 kosu + 4 bakis pozu; saydam, golgeli). Tam uretimde
                         ya da "fare" istenince cizilir (yerleri canli.json > fare)
  kedi.png             - fareyi kovalayan sarman yavru kedinin kareleri (atlas: 6 kuyruk + 4 pati + 4 bakis + 5 zipla + 1 donus;
                         saydam, golgeli; model Tools/Blender/odul_kedi.py). Tam uretimde ya da "kedi" istenince (canli.json > kedi)
  fare_on.png          - farenin kostugu seritte fareden ONDE duran esyalar (koliler, supurge, kova, rafin on dikmesi ve alt
                         tablasi): arayuz farenin ustune koyar, fare arkalarindan gecer. fare_on_isik_<sayfa>.png: ayni seridin
                         o sayfanin lambasi yanarkenki isigi. "fare", "sahne" ya da "isik" istenince ve tam uretimde (isik
                         katmanlarindan sonra; diskteki sahne.png ve isik_*.png'den)
  belgeler.json        - cerceveli belgelerin kagit penceresinin koseleri (duvar kirpintisinda ve yakin cekimde): arayuz belgenin
                         yazilarini dile gore buraya yazar. Yalniz butun belgeler yeniden cizilince yazilir
  (eski duvar.png artik kullanilmiyor: sahne.png yazilinca silinir)
Oduller, izler ve levha BUTUN LAMBALAR YANARKEN cizilir (asili odulun sayfasi zaten yanar; sonuk sayfadaki izleri arayuz hafifce
karartir).
Sahne degisince HEPSI yeniden uretilmeli (odul golgeleri ve izler yeni isiga gore; isik katmanlari sahne.png'nin farki).
Ayar: ~/FoxCourier/hud_icons_final/odul_duvari/cfg.json (AYAR anahtarlari; ornek: {"floresan_isik": 1.3, "pozlama": 0.5}).
Ortam degiskenleri: KURYE_TYCOON_KOK (Unity verir), KURYE_ODUL_SADECE (virgulle: sahne, isik, isik_<sayfa>, anahtar, canli, levha,
<kart id>, yakin, yakin_<kart id>; "sahne" isik katmanlarini ve anahtar yamasini da yeniden cizer, "isik" yalniz katmanlari:
diskteki sahne.png guncel olmali; "anahtar" yalniz anahtar_kapali.png, "kupa" yalniz kupa_isik.png ve kupa_karanlik.png
(diskteki sahne.png guncel olmali), "fare" fare.png ve farenin ortme yamalari (fare_on*.png), "fare_on" yalniz ortme yamalari, "kedi" yalniz kedi.png,
"canli" yalniz canli.json (render yok); "ust" yalniz ust kisim yamalari ve canli.json (hizli; diskteki sahne.png guncel olmali);
<kart id> o kartin duvar kirpintilarini ve yakin cekimini, "yakin" yalniz yakin cekimleri cizer),
KURYE_ODUL_ORNEK (odul render ornek sayisi), KURYE_ODUL_POZ (pozlama; cfg'dekini ezer).
TOON DENEMESI: KURYE_ODUL_STIL=toon (Unity: Kurye Tycoon > Blender > Odul duvarini uret (toon deneme)). Ayni sahne duz renkli,
sert kademeli isikla cizilir (ana menu garajinin toon haliyle ayni tarz); butun ciktilar AYNI adlarla AYRI klasore yazilir:
Resources/UI/OdulDuvariToon/ (canli.json ve belgeler.json dahil; yerlesim.txt orijinal klasorden okunur). Orijinal klasore ve
bu betigin orijinal kipine dokunmaz. KURYE_ODUL_SADECE toon'da da gecerli. Ayar: ~/FoxCourier/hud_icons_final/odul_duvari_toon/
cfg.json (orijinal cfg.json'un ustune okunur; toon_* anahtarlari AYAR_TOON'da). Ayrintisi asagida "toon stili" bolumunde.
Eksenler: x saga, z yukari, odul duzlemi y = 0, nesneler onunde (y < 0), kamera -Y'den bakar.
"""
import bpy, bmesh, math, os, time, json, random, zlib
from mathutils import Vector, Matrix

_T0 = time.time()
kok = os.environ.get("KURYE_TYCOON_KOK") or r"C:\UnityProjectsSSD\KuryeTycoon\Assets\KuryeTycoon"
TOON = os.environ.get("KURYE_ODUL_STIL", "").strip().lower() == "toon"      # toon denemesi (asagida "toon stili" bolumu)
CIKTI_ASIL = os.path.join(kok, "Resources", "UI", "OdulDuvari")
CIKTI = CIKTI_ASIL + "Toon" if TOON else CIKTI_ASIL       # toon ciktilari ayri klasore (ayni dosya adlari); orijinale dokunulmaz
TABLO = os.path.join(CIKTI_ASIL, "yerlesim.txt")           # yerlesim tablosu tek: hep orijinal klasorden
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
    parlama_guc=7.0,      # pariltiyi veren ince, kenarlari eriyen seridin parlakligi (yalniz yansimada gorunur)
    # Canlilik ayrintilari (kupa ve isik anahtarinin gostergesi)
    kupa_yansima=1.0,     # lambalar yanarken kupanin govdesinde yansiyan yumusak serit (floresan yansimasi; 0: yok)
    kupa_kenar=1.0,       # karanlikta kupanin sol kenarindaki cok zayif turuncu isik (anahtarin gostergesinden sizan; 0: yok)
    gosterge_isik=1.0,    # anahtar kapaliyken yanan turuncu gostergenin parlakligi ve cevresine sizmasi
    # Ust kisim (onur levhasi, Geri plakasi, "?" etiketi; render_ust)
    ornek_ust=128,        # ust yamalarinin ornek sayisi (kucuk dikdortgen: ucuz)
    ust_esik=0.02,        # ust maskesi: nesneli / nesnesiz cizim farki bundan kucukse gurultu sayilir (goruntu degeri)
    ust_parlak=30.0,      # ustune gelince yanan spotlarin gucu (ust_parlak.png)
    ust_metal_isik=1.0,   # yalniz metal parcalara (Geri madalyasi, cercevenin boncugu, muhur folyosu) bagli dolgu spotu; madalya
                          # donuksa artir (1.5-2), patliyorsa azalt (0: yok)
    ust_isik=0.0,         # etiketlerin kendi (yalniz onlara bagli) dolgu spotunun carpani. 0: yok (varsayilan: kagit los duvarda da
                          # acik kaliyor, "?" etiketi boyle begenildi); etiketler los kalirsa 0.3-0.6 dene
    ust_kart_olcek=3.0,   # iri aciklama etiketinin (ust_kart.png) sahneye gore cozunurluk carpani (u389: 2 -> 3; etiket artik
                          # ekranin ortasinda, boyunun ~%80'i kadar iri gosteriliyor)
    ust_kart_soru=0.0,    # iri etiketin ustune "?" basilsin mi. 0 (u389): basilmaz; etiket "?"ye TIKLAYINCA ekranin ortasinda
                          # odakta acilir, ustunde yalniz aciklama durur: kirmizi cift cizgi kusgozunun hemen altina cikar, yazi
                          # alani (kartYazi) 11,5 cm yukari uzar. 1: u383'teki gibi (kusgozu, "?", cizgi, yazi)
    ust_kart2_olcek=3.0,  # yeni 3B kraft soru kartinin (ust_kart2.png) cozunurluk carpani (ust_kart_olcek gibi)
    ust_kart2_renk='#DDBD86',   # ... kraft kartonun rengi (yazi koyu lacivert: fazla koyulastirma)
    ust_kart2_duzle=1.0,  # ... TOON'da kagidin duz bolgesi (cift cizginin alti) baskin kagit rengine duzlensin mi: yazi alanindan
                          # isik kademesi siniri (bant / leke) gecmez. 0: dokunulmaz (kademeler render'dan aynen)
    # Geri = acil cikis tabelasi (u385; USTK["geri_stil"] == "cikis")
    cikis_isik=1.6,       # tabelanin isikli yuzunun isima gucu, KLASIK render (yuz soluksa artir, patliyorsa azalt)
    cikis_isik_toon=1.0,  # ... TOON render (toon'da isik yayan yuzey kendi renginde cizilir: 1 = dokunun rengi aynen)
    cikis_parlak=1.5,     # ustune gelince (ust_parlak.png) halenin kac kat guclendigi (yuz 'parlak' dokusuna gecer)
    cikis_hale=1.0,       # tabelanin duvara verdigi yesil halenin carpani (kasanin cevresine sizan isik; 0: yok)
    fare_boy=64,          # fare karelerinin yuksekligi (piksel; eni iki kati). 12 kare, 4 sutun: atlas 512 x 192
    ornek_fare=64,        # fare karelerinin ornek sayisi
    # Kedi (odul_kedi.py; render_kedi): kedi.png atlasi
    kedi_boy=384,         # kedi karelerinin yuksekligi (piksel; eni 4:3 = 512). 20 kare, 4 sutun: atlas 2048 x 1920
                          # (2. tur: 288 -> 384; oyunda kedi iri gorunuyor. Atlasin kenari Unity'nin 2048 sinirini asmasin)
    ornek_kedi=160,       # kedi karelerinin ornek sayisi (2. tur: 96 -> 160)
    kedi_tuy=True,        # klasik render'da sac parcacigi (tuy). False: tuysuz, sisirilmis kabuk (toon'da hep boyle)
    kedi_tuy_adet=1.0,    # tel sayisi carpani (1: govdede 26 bin ana tel x 5 cocuk). Seyrekse artir, render yavassa azalt
    kedi_tuy_boy=1.0,     # tuy boyu carpani. DIKKAT: Blender'da tel boyu "boy x hiz" ile olcekleniyor; tuyler cok uzun / kisa
                          # cikarsa (kirpi ya da kel) once bunu ayarla (ornek 0.5 ya da 2)
    kedi_voksel=0.003,    # kabugun yeniden orgu adimi (m): kucuk = ayrintili ama yavas (parmaklar 3 mm'de secilir)
    kedi_sisir=0.25,      # tuysuz kabugun (toon) tuy boyunun ne kadari kadar sisirilecegi (gerisini tutamlar verir)
    kedi_tutam=1.0,       # toon'da tuy tutami sayisinin carpani (1: ~2600 tutam; siluet az tuyluyse artir, kirpi gibiyse azalt)
    kedi_toon_kademe=((0.72, 0.62, 0.58), (0.72, 0.62, 0.58), (0.88, 0.82, 0.78), (0.88, 0.82, 0.78), (1.0, 1.0, 1.0), (1.0, 1.0, 1.0)),
                          # kedinin TUYSUZ parcalari (goz, burun, biyik, kulak ici) icin toon kademeleri: uc kademe, sicak golge.
                          # None: sahnenin toon_kademe'si. (Tuylu parcalar bunlari kullanmaz: kedi_toon_palet)
    kedi_toon_palet=True, # 3. tur: tuylu parcalar (govde, tutamlar, kuyruk, kulak) sahnenin toon gecisi yerine KENDI paletiyle
                          # boyanir (odul_kedi.toon_boya: turuncu / koyu turuncu cizgi / krem, uc kademe; mor yok). Sahnenin
                          # gecisinde temas golgesi (AO) ve lavanta kademeler tutamlari camurlu pembe-mora ceviriyordu.
                          # False: eski yol (yalniz sahnenin toon gecisi)
    kedi_golge_renk=(0.11, 0.08, 0.08),   # kedinin zemindeki golgesinin rengi (toon; sahnenin laciverti yerine notr sicak koyu)
)
try:
    if os.path.exists(AYAR_YOLU):
        with open(AYAR_YOLU, encoding="utf-8") as _fh:
            AYAR.update(json.load(_fh))
except Exception as _e:
    print("[odul_duvari] cfg.json okunamadi:", _e)
TOON_TMP = os.path.join(os.path.expanduser("~"), "FoxCourier", "hud_icons_final", "odul_duvari_toon")   # toon gecisleri, esikler, cfg
if TOON:
    try:
        _ty = os.path.join(TOON_TMP, "cfg.json")       # toon'a ozel ayar (orijinal cfg.json'un ustune; toon_* anahtarlari da burada)
        if os.path.exists(_ty):
            with open(_ty, encoding="utf-8") as _fh:
                AYAR.update(json.load(_fh))
    except Exception as _e:
        print("[odul_duvari] toon cfg.json okunamadi:", _e)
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


def supurgelik_mal():
    """Supurgelik: koyu boyali ahsap. Boyunca (x) uzun damar, parcadan parcaya hafif ton farki (ek yerleri okunur), ust profilde
    boyasi asinip acilmis yerler, dipte paspas / ayakkabi surtmesi ve toz, zemin birlesiminde kir (AO)."""
    def kur(nt, b, col):
        tc = _d(nt, "ShaderNodeTexCoord")
        ayir = _d(nt, "ShaderNodeSeparateXYZ")
        _bag(nt, tc.outputs["Object"], ayir.inputs[0])
        yuk_z = ayir.outputs["Z"]                                   # dunya z (nesneler dunya merkezli kurulur)
        v = _koord(nt)
        damar = _gurultu(nt, _koord(nt, (1.2, 45.0, 45.0), True), 3.0, 8.0, 0.6, 1.8)
        renk = _karistir(nt, _aralik(nt, damar, 0.32, 0.76, 0.0, 1.0), _ton(col, 0.72), _ton(col, 1.30))
        oi = _d(nt, "ShaderNodeObjectInfo")                         # parcadan parcaya hafif ton farki
        parca_ton = _aralik(nt, oi.outputs["Random"], 0.0, 1.0, 0.0, 0.22)
        renk = _karistir(nt, parca_ton, renk, _ton(col, 1.55))
        # ust profil: boya asinmis, alttan acik ahsap gorunur (yer yer)
        ust_m = _aralik(nt, yuk_z, ZEMIN + 0.070, ZEMIN + 0.092, 0.0, 1.0)
        asinma = _islem(nt, 'MULTIPLY', ust_m, _aralik(nt, _gurultu(nt, _koord(nt, (7.0, 30.0, 30.0)), 1.0, 5.0, 0.65), 0.46, 0.66, 0.0, 0.75))
        renk = _karistir(nt, asinma, renk, hx('#6E5B47')[:3])
        # dip: surtme izleri (yatay, kisa) ve toz
        dip_m = _aralik(nt, yuk_z, ZEMIN + 0.004, ZEMIN + 0.040, 1.0, 0.0)
        surtme = _islem(nt, 'MULTIPLY', dip_m, _aralik(nt, _gurultu(nt, _koord(nt, (5.0, 60.0, 60.0)), 1.0, 4.0, 0.6), 0.50, 0.72, 0.0, 0.55))
        renk = _karistir(nt, surtme, renk, hx('#58534B')[:3])
        cizik = _aralik(nt, _gurultu(nt, _koord(nt, (2.0, 2.0, 160.0)), 1.0, 2.0, 0.5), 0.70, 0.76, 0.0, 0.35)   # ince yatay cizikler
        renk = _karistir(nt, cizik, renk, _ton(col, 1.9))
        renk = _ao_kir(nt, renk, col, 0.6, 0.06)
        _bag(nt, renk, b.inputs["Base Color"])
        pz = _aralik(nt, damar, 0.0, 1.0, 0.46, 0.62)
        pz = _islem(nt, 'ADD', pz, _islem(nt, 'MULTIPLY', _islem(nt, 'ADD', asinma, surtme), 0.30))
        _bag(nt, pz, b.inputs["Roughness"])
        yuk = _islem(nt, 'SUBTRACT', _islem(nt, 'MULTIPLY', damar, 0.6), _islem(nt, 'MULTIPLY', cizik, 1.5))
        _kabartma(nt, b, yuk, 0.14, 0.0012)
    m = dokulu("supurgelik", '#2A2825', 0.55, kur, 0.35)
    girdi(m.node_tree.nodes.get("Principled BSDF"), ("Coat Weight", "Clearcoat"), 0.06)
    return m


def kupa_altin_mal():
    """Raftaki kupanin altini: cilali ama kullanilmis metal. Puruzlulukte ince el cilasi izleri (yansimalar ayna gibi keskin
    degil, yumusak ve yuzeyin egrisini izler), kivrim diplerinde koyu-sicak kararma (AO), tonda cok hafif dalgalanma."""
    def kur(nt, b, col):
        b.inputs["Metallic"].default_value = 1.0
        v = _koord(nt)
        ton = _aralik(nt, _gurultu(nt, v, 22.0, 3.0, 0.55), 0.3, 0.7, 0.0, 1.0)
        renk = _karistir(nt, ton, _ton(col, 0.92), _ton(col, 1.05))
        try:
            ao = _d(nt, "ShaderNodeAmbientOcclusion", {"Distance": 0.012}, samples=8)
            dip = _aralik(nt, ao.outputs["AO"], 0.30, 0.90, 0.55, 0.0)
            renk = _karistir(nt, dip, renk, hx('#4A2C08')[:3])
        except Exception as e:
            yaz("AO dugumu yok:", e)
            dip = None
        _bag(nt, renk, b.inputs["Base Color"])
        cila = _gurultu(nt, _koord(nt, (60.0, 60.0, 9.0)), 1.0, 3.0, 0.6)          # cevresel (yatay) cila izleri
        pz = _aralik(nt, cila, 0.3, 0.7, 0.13, 0.24)
        if dip is not None:
            pz = _islem(nt, 'ADD', pz, _islem(nt, 'MULTIPLY', dip, 0.35))
        _bag(nt, pz, b.inputs["Roughness"])
        _kabartma(nt, b, cila, 0.03, 0.0002)
    return dokulu("kupa_altin", '#D99E22', 0.17, kur, 0.5)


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
        # tasinma izleri: acik renk kisa surtunme cizikleri ve yer yer el kiri; dipte ve bitisen yuzlerde kir (AO)
        surtme = _aralik(nt, _gurultu(nt, _koord(nt, (2.5, 2.5, 55.0), True), 1.0, 3.0, 0.6), 0.68, 0.74, 0.0, 0.30)
        renk_s = _karistir(nt, surtme, renk_s, _ton(col, 1.5))
        kir = _aralik(nt, _gurultu(nt, v, 11.0, 4.0, 0.65), 0.62, 0.80, 0.0, 0.35)
        renk_s = _karistir(nt, kir, renk_s, _ton(col, 0.55))
        renk_s = _ao_kir(nt, renk_s, col, 0.40, 0.07)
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


def profil_x(kesit, x0, x1, mat, ad="profil_x"):
    """YZ duzleminde kapali kesit [(y, z), ...] x0'dan x1'e uzatilir (supurgelik gibi boyuna profil); uclari kapali."""
    bm = bmesh.new()
    a = [bm.verts.new((x0, y, z)) for y, z in kesit]
    b = [bm.verts.new((x1, y, z)) for y, z in kesit]
    n = len(kesit)
    for i in range(n):
        j = (i + 1) % n
        try:
            bm.faces.new((a[i], a[j], b[j], b[i]))
        except ValueError:
            pass
    for uc in (a, b[::-1]):
        try:
            bm.faces.new(uc)
        except ValueError:
            pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return nesne(ad, bm, mat)


def boru(noktalar, r, mat, yan=(0.0, 1.0, 0.0), kesit=14, ad="boru"):
    """Noktalar boyunca suprulmus yuvarlak kesitli, tek parca egri boru (kupa kulpu). r: yaricap ya da nokta basina yaricap
    listesi; yan: egrinin duzlemine dik yon (kesit donmesin diye)."""
    P = [Vector(p) for p in noktalar]
    n = len(P)
    rr = list(r) if isinstance(r, (list, tuple)) else [r] * n
    ref = Vector(yan)
    bm = bmesh.new()
    halkalar = []
    for i, p in enumerate(P):
        t = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized()
        a = t.cross(ref)
        if a.length < 1e-6:
            a = t.cross(Vector((0.0, 0.0, 1.0)))
        a = a.normalized()
        b = t.cross(a).normalized()
        hal = []
        for j in range(kesit):
            q = 2 * math.pi * j / kesit
            hal.append(bm.verts.new(p + (a * math.cos(q) + b * math.sin(q)) * rr[i]))
        halkalar.append(hal)
    for k in range(n - 1):
        A, B = halkalar[k], halkalar[k + 1]
        for j in range(kesit):
            j2 = (j + 1) % kesit
            try:
                bm.faces.new((A[j], A[j2], B[j2], B[j]))
            except ValueError:
                pass
    for hal in (halkalar[0], halkalar[-1]):
        try:
            bm.faces.new(hal)
        except ValueError:
            pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return nesne(ad, bm, mat, True)


def egri_profil(p, ara=3):
    """Torna profilini (yaricap, yukseklik) Catmull-Rom ile yumusatir: her iki nokta arasina 'ara' nokta ekler (verilen
    noktalardan gecer). Kirik cizgili profil yansimalari bant bant boler; yumusak profilde yansima yuzeyin egrisini izler."""
    out = []
    n = len(p)
    for i in range(n - 1):
        p0, p1, p2, p3 = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, n - 1)]
        for k in range(ara + 1):
            t = k / float(ara + 1)
            t2, t3 = t * t, t * t * t
            c = []
            for e in (0, 1):
                c.append(0.5 * ((2.0 * p1[e]) + (-p0[e] + p2[e]) * t + (2.0 * p0[e] - 5.0 * p1[e] + 4.0 * p2[e] - p3[e]) * t2 +
                                (-p0[e] + 3.0 * p1[e] - 3.0 * p2[e] + p3[e]) * t3))
            out.append((max(0.0008, c[0]), c[1]))
    out.append((max(0.0008, p[-1][0]), p[-1][1]))
    return out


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


class SeritKontur(list):
    """serit()'in dondurdugu kapali kontur; yaninda cizginin orta hatti ve eni (ayni birimde). Simge.parca yastik profilli
    kabartmada (dilim > 2) konturu degil orta hatti kullanir: bkz. kabarik_serit."""

    def __init__(self, kontur, orta, w):
        list.__init__(self, kontur)
        self.orta, self.w = [(float(p[0]), float(p[1])) for p in orta], float(w)


def serit(noktalar, w, bas=None):
    """Kalin cizgi (gonyeli kose) ve istenirse ucunda ok basi: kapali kontur. bas = (uzunluk, genislik).
    Ok bassiz cizgide donen liste SeritKontur'dur (orta hat ve en yaninda)."""
    ham = list(noktalar)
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
    kontur = [(v.x, v.y) for v in out]
    return kontur if bas else SeritKontur(kontur, ham, w)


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
M_SUPURGELIK = supurgelik_mal()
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
# Rafin ve duvarin daginikligi (eski etiketler, madalya kutulari, fotograf, kurye kaski, kova, takvim, afis)
M_ETIKET_ESKI = [malzeme("etiket_eski_%d" % i, c, 0.85) for i, c in enumerate(('#D9CDAE', '#CFC6B2', '#E0D2A4'))]   # sararmis
M_TUKENMEZ = malzeme("tukenmez", '#27356B', 0.6)
M_KADIFE = malzeme("kadife", '#5A1420', 0.95, parlak=0.7)
M_KUTU = [malzeme("madalya_kutu_%d" % i, c, 0.55, 0.0, 0.15) for i, c in enumerate(('#1B2238', '#4A1719'))]
M_SATEN = malzeme("saten", '#E9E0CC', 0.45, parlak=0.5)
M_FOTO_CERCEVE = ahsap("foto_cerceve", '#3A2414', '#6A4526', 'z', 0.5, 0.2, 60.0)
M_FOTO = [malzeme("foto_%d" % i, c, 0.45, 0.0, 0.3) for i, c in enumerate(('#8A7558', '#C9B594', '#4A3A2A'))]   # sepya: orta, acik, koyu
M_KASK = malzeme("kask_kabuk", '#D7602A', 0.26, 0.0, 0.55)                # kurye kaski: parlak turuncu kabuk
M_KASK_SERIT = malzeme("kask_serit", '#E9E5DA', 0.45, 0.0, 0.1)           # cevresindeki acik renk serit
M_KASK_KOYU = malzeme("kask_koyu", '#1B1B1D', 0.55)                       # kenar lastigi, havalandirma, siperlik, kayis
# Koli ayrintilari: saydam-kahve koli bandi (parlak), oluklu mukavvanin kesiti, kat izi, baski murekkebi
M_KOLI_BANDI = malzeme("koli_bandi", '#B99A62', 0.16, 0.0, 0.65)
M_KARTON_KESIT = malzeme("karton_kesit", '#D2B288', 0.9)
M_KARTON_IZ = malzeme("karton_kat_izi", '#7A5A36', 0.9)
M_KOLI_BASKI = malzeme("koli_baski", '#3A2A1E', 0.85)
M_KOLI_BANT = malzeme("koli_bandi_rulo", '#8E6A3C', 0.3, 0.0, 0.4)
# Oduller (garajda da ayni; cerceve ve plaket zemini eskisinden mat: cilali ceviz luks duruyordu)
M_CAM = cam_mal()
M_PLAKET = ahsap("plaket", '#2B160B', '#5A341B', 'z', 0.45, 0.22, 80.0)
M_CERCEVE = ahsap("cerceve", '#120905', '#2A160B', 'z', 0.42, 0.28, 110.0)
M_ALTIN = metal_mal("altin", '#D99A1E', 0.22)
M_ALTIN_P = metal_mal("altin_p", '#F2BA2E', 0.12)
M_KUPA = kupa_altin_mal()
# Isik anahtarinin gosterge penceresi: isiklar acikken YESIL, kapaliyken TURUNCU yanar (iki renkli gosterge)
M_GOSTERGE_CERCEVE = malzeme("gosterge_cerceve", '#8F8B80', 0.5)
M_GOSTERGE_SONUK = malzeme("gosterge_yesil", '#46DC6E', 0.3, isik=5.0 * float(AYAR["gosterge_isik"]), isik_renk='#30E060')
M_GOSTERGE_YANIK = malzeme("gosterge_yanik", '#FF7A1E', 0.3, isik=10.0 * float(AYAR["gosterge_isik"]), isik_renk='#FF6410')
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
# Supurgelik: uc parca, profilli (duz yuz, ince olukla ayrilan yuvarlak ust pervaz, dipte ince pah). Parcalar alin alina
# durur: ek yeri ince, koyu bir derz (arkasinda koyu dolgu: eskiden 3 mm aralik + uclardaki pahlar duvarin yesil yagli boyasini
# gosteriyor, "yesil silikon" gibi duruyordu).
SUP_H = 0.094                                   # supurgeligin yuksekligi
_sy = DUVAR_Y - 0.018                           # on yuzu
_sup = [(DUVAR_Y, ZEMIN), (_sy + 0.002, ZEMIN), (_sy, ZEMIN + 0.002), (_sy, ZEMIN + 0.064), (_sy + 0.0025, ZEMIN + 0.0665),
        (_sy + 0.0025, ZEMIN + 0.070)]
for _i in range(9):                             # ust pervaz: ceyrek yuvarlak (yaricap 12 mm)
    _t = math.pi / 2 * _i / 8.0
    _sup.append((_sy + 0.0145 - 0.012 * math.cos(_t), ZEMIN + 0.082 + 0.012 * math.sin(_t)))
_sup.append((DUVAR_Y, ZEMIN + SUP_H))
_ek = (SX_A, CAMX - 1.05, CAMX + 1.62, SX_B)
for a, b in zip(_ek, _ek[1:]):
    profil_x(_sup, a + (0.0005 if a > SX_A else 0.0), b - (0.0005 if b < SX_B else 0.0), M_SUPURGELIK, ad="supurgelik")
for _ex in _ek[1:-1]:
    kutu(_ex - 0.012, ZEMIN, _ex + 0.012, ZEMIN + SUP_H - 0.0015, DUVAR_Y - 0.0065, 0.0065, M_DERZ, ad="supurgelik_derz")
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
# Gosterge: tusun altinda, kapakta kucuk oval pencere (iki renkli LED). Ince gri cerceve ve hafif bombeli mercek. Isiklar
# ACIKKEN yesil yanar (sahne.png; GOSTERGE["sonuk"] adi eskiden kaldi: "acik konumun mercegi"), isiklar KAPALIYKEN turuncu:
# turuncu mercek ayri grupta, yalniz anahtar_kapali.png yamasinda gorunur (render_anahtar; cevresine sizan isik icin kucuk bir
# nokta isik da orada yanar). Arayuz ikisinin de ustune yumusak hale ekler (canli.json > gosterge).
GOSTERGE_Z = ZEMIN + 1.2365
GOSTERGE_R = (0.0085, 0.0038)                   # mercegin yari eni ve yari yuksekligi
prizma(daire(ANAHTAR_X, GOSTERGE_Z, GOSTERGE_R[0] + 0.0013, 28, GOSTERGE_R[1] + 0.0013), ANAHTAR_Y - 0.0007, 0.0012,
       M_GOSTERGE_CERCEVE, ad="gosterge_cerceve")
GOSTERGE = {}
for _ad, _mat in (("sonuk", M_GOSTERGE_SONUK), ("yanik", M_GOSTERGE_YANIK)):
    if _ad == "yanik":
        grup("anahtar_kapali")
    GOSTERGE[_ad] = kure(ANAHTAR_X, ANAHTAR_Y - 0.0006, GOSTERGE_Z, GOSTERGE_R[0], _mat,
                         (1.0, 0.0024 / GOSTERGE_R[0], GOSTERGE_R[1] / GOSTERGE_R[0]), ad="gosterge_" + _ad)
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


def _kare(u0, v0, u1, v1):
    """Dikdortgenin dort kosesi (baski icin; simgelerdeki 'dik' daha asagida tanimli)."""
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def baski(M, pts, ly, mat, kal=0.0003, ad="koli_baski"):
    """Kutunun on yuzune basili duz sekil: yerel XZ'de kapali cizgi (pts), yerel y = ly'den kameraya dogru 'kal' kabarik."""
    bm = bmesh.new()
    on = [bm.verts.new((x, ly - kal, z)) for x, z in pts]
    ar = [bm.verts.new((x, ly, z)) for x, z in pts]
    n = len(pts)
    try:
        bm.faces.new(on)
        bm.faces.new(ar[::-1])
    except ValueError:
        pass
    for i in range(n):
        j = (i + 1) % n
        try:
            bm.faces.new((on[i], ar[i], ar[j], on[j]))
        except ValueError:
            pass
    bm.transform(M)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return golgesiz(nesne(ad, bm, mat))


def koli_etiketi(M, lx, ly, lz, ew, eh, rng):
    """Kargo etiketi (merkezi lx, lz; kutunun on yuzunde, yerel y = ly): beyaz kagit, ustte iki gri adres satiri, altta farkli
    kalinlikta cizgilerden barkod, kosede kucuk kare kod. Yazi yok (dilden bagimsiz)."""
    parca(M, lx, ly - 0.0006, lz, ew, 0.0012, eh, M_ETIKET, ad="koli_etiket")
    yb_ = ly - 0.0012
    for i, gen in enumerate((0.62, 0.44)):                      # adres satirlari
        baski(M, _kare(lx - ew * 0.42, lz + eh * (0.34 - 0.14 * i) - eh * 0.03, lx - ew * 0.42 + ew * gen, lz + eh * (0.34 - 0.14 * i) + eh * 0.03),
              yb_, M_ETIKET_ESKI[1], 0.0002, ad="koli_etiket_satir")
    x = lx - ew * 0.42
    son = lx + ew * 0.16
    while x < son:                                              # barkod
        g_ = ew * (0.012 + 0.022 * rng.random())
        baski(M, _kare(x, lz - eh * 0.40, min(x + g_, son), lz - eh * 0.02), yb_, M_BARKOD, 0.0002, ad="koli_barkod")
        x += g_ + ew * (0.010 + 0.018 * rng.random())
    kk = eh * 0.34                                              # kare kod: dis cerceve ve icinde benekler
    kx0, kz0 = lx + ew * 0.42 - kk, lz - eh * 0.40
    for (a0, b0, a1, b1) in ((0, 0, 1, 0.16), (0, 0.84, 1, 1), (0, 0, 0.16, 1), (0.84, 0, 1, 1), (0.34, 0.34, 0.66, 0.66)):
        baski(M, _kare(kx0 + kk * a0, kz0 + kk * b0, kx0 + kk * a1, kz0 + kk * b1), yb_, M_BARKOD, 0.0002, ad="koli_karekod")


def koli_isaretleri(M, lx, ly, lz, boy, mat, kirilir):
    """Kutunun on yuzune basili tasima isaretleri (yazi yok): ince cerceve icinde iki "bu yuz yukari" oku ve, kirilirsa, kadeh
    (kirilacak esya). lx, lz: cercevenin merkezi; boy: cercevenin yuksekligi."""
    adet = 3 if kirilir else 2
    gen = boy * 0.62 * adet
    x0, z0 = lx - gen / 2.0, lz - boy / 2.0
    c = boy * 0.045
    for (a0, b0, a1, b1) in ((0, 0, gen, c), (0, boy - c, gen, boy), (0, 0, c, boy), (gen - c, 0, gen, boy)):
        baski(M, _kare(x0 + a0, z0 + b0, x0 + a1, z0 + b1), ly, mat)
    h_ = boy / 2.0

    def ok(ox):
        u = boy * 0.5                                           # birim
        pts = [(-0.11, -0.52), (0.11, -0.52), (0.11, 0.10), (0.30, 0.10), (0.0, 0.58), (-0.30, 0.10), (-0.11, 0.10)]
        baski(M, [(ox + px_ * u, z0 + h_ + pz_ * u) for px_, pz_ in pts], ly, mat)
        baski(M, _kare(ox - 0.36 * u, z0 + h_ - 0.70 * u, ox + 0.36 * u, z0 + h_ - 0.60 * u), ly, mat)

    ok(x0 + gen * (0.5 / adet))
    ok(x0 + gen * (1.5 / adet))
    if kirilir:
        ox, u = x0 + gen * (2.5 / adet), boy * 0.5
        kadeh = [(-0.30, 0.60), (0.30, 0.60), (0.26, 0.30), (0.12, 0.06), (0.045, -0.02), (0.045, -0.50), (0.24, -0.58), (0.24, -0.66),
                 (-0.24, -0.66), (-0.24, -0.58), (-0.045, -0.50), (-0.045, -0.02), (-0.12, 0.06), (-0.26, 0.30)]
        baski(M, [(ox + px_ * u, z0 + h_ + pz_ * u) for px_, pz_ in kadeh], ly, mat)


def koli(cx, cy, z0, w, d, h, rz=0.0, mat=None, kirmizi=False):
    """Karton teslimat kolisi (taban merkezi cx, cy, z0). Govdenin iki ust kosesi ezik (koseler iceri gocuk: duz kutu durmaz).
    Ustte kapaklarin birlestigi yeri kapatan parlak koli bandi: one ve arkaya iner, on ucu kalkmis; altta da tabani kapatan
    bandin one cikan ucu. Kapak kenarlarinda oluklu mukavvanin acik renk kesiti, on yuzde kapaklarin kat izleri ve yapistirma
    payinin dikey izi. Onde kargo etiketi (adres satirlari, barkod, kare kod) ve basili tasima isaretleri: iki "bu yuz yukari"
    oku; kirmizi=True ise kirmizi baski ve yaninda kadeh (kirilir)."""
    mat = mat or M_KARTON[0]
    M = _T(cx, cy, z0) @ _R(rz, 'Z')
    rng = random.Random(zlib.crc32(("koli %.3f %.3f %.3f" % (cx, cy, z0)).encode("utf-8")))
    # govde: ust on koselerden biri ve arka koselerden biri ezik
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    ezik = rng.choice((-1.0, 1.0))
    for v in bm.verts:
        kx, ky, kz = v.co.x, v.co.y, v.co.z
        px_, py_, pz_ = kx * w, ky * d, kz * h + h / 2.0
        if kz > 0 and ky < 0 and kx * ezik > 0:                  # on ust kose: iceri ve asagi gocuk
            px_ -= ezik * 0.012
            py_ += 0.007
            pz_ -= 0.014
        elif kz > 0 and ky > 0 and kx * ezik < 0:                # capraz arka ust kose: hafif
            px_ += ezik * 0.006
            pz_ -= 0.008
        v.co = Vector((px_, py_, pz_))
    bm.transform(M)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    pahla(nesne("koli", bm, mat), 0.0035)
    yo = -d / 2.0                                               # on yuz (yerel y)
    # kapak kenarlarinda oluklu kesit (ustte, iki yan kenar boyunca) ve ustte kapaklarin birlestigi cizgi
    for sx in (-1.0, 1.0):
        parca(M, sx * (w / 2.0 - 0.0045), 0.0, h + 0.0002, 0.004, d - 0.02, 0.0008, M_KARTON_KESIT, ad="koli_kesit")
    parca(M, 0.0, 0.0, h + 0.0002, 0.0016, d - 0.006, 0.0006, M_KARTON_IZ, ad="koli_kapak_cizgi")
    # on yuzde kat izleri (kapaklarin kivrildigi yer) ve yapistirma payinin dikey izi
    for lz in (h - 0.011, 0.011):
        parca(M, 0.0, yo - 0.0002, lz, w - 0.012, 0.0006, 0.0014, M_KARTON_IZ, ad="koli_kat_izi")
    parca(M, w / 2.0 - 0.034, yo - 0.0002, h / 2.0, 0.0012, 0.0006, h - 0.03, M_KARTON_IZ, ad="koli_ek_izi")
    # ust bant: kapaklarin birlesimini kapatir, one ve arkaya iner; on ucu kalkmis (kenari kalkik), yaninda ince kirisik
    bg = 0.05
    u_on = 0.055 + 0.03 * random.random()
    parca(M, 0.0, 0.0, h + 0.0009, bg, d + 0.003, 0.0012, M_KOLI_BANDI, ad="koli_bant")
    parca(M, 0.0, yo - 0.0008, h - (u_on - 0.012) / 2.0 + 0.001, bg, 0.0012, u_on - 0.012, M_KOLI_BANDI, ad="koli_bant")
    parca(M @ _T(0.0, yo - 0.0008, h - u_on + 0.012) @ _R(0.42, 'X'), 0.0, 0.0, -0.006, bg, 0.0008, 0.012, M_KOLI_BANDI, ad="koli_bant_uc")
    parca(M, 0.0, d / 2.0 + 0.0008, h - 0.03 + 0.001, bg, 0.0012, 0.06, M_KOLI_BANDI, ad="koli_bant")
    parca(M @ _T(bg / 2.0, 0.0, h + 0.0015) @ _R(0.30, 'Y'), 0.003, -d * 0.18, 0.0, 0.007, d * 0.22, 0.0006, M_KOLI_BANDI, ad="koli_bant_kenar")
    # alt bant: tabandan one cikan uc (biraz carpik)
    parca(M @ _T(0.006, yo - 0.0008, 0.0) @ _R(0.05, 'Y'), 0.0, 0.0, 0.024, bg, 0.0012, 0.048, M_KOLI_BANDI, ad="koli_bant")
    # etiket (solda) ve basili isaretler (sagda)
    ew, eh = min(0.11, w * 0.42), min(0.075, h * 0.42)
    koli_etiketi(M, -w / 2.0 + ew / 2.0 + 0.03, yo, h * 0.42, ew, eh, rng)
    ib = min(0.06, h * 0.30)
    koli_isaretleri(M, w / 2.0 - 0.045 - ib * 0.62 * (3 if kirmizi else 2) / 2.0, yo - 0.0001, h * 0.66, ib,
                    M_KIRMIZI if kirmizi else M_KOLI_BASKI, kirmizi)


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
    koli_etiketi(M, -w / 2.0 + ew / 2.0 + 0.025, -d / 2.0, h * 0.40, ew, eh, rng)
    koli_isaretleri(M, w / 2.0 - 0.062, -d / 2.0 - 0.0001, h * 0.62, min(0.05, h * 0.30), M_KOLI_BASKI, False)
    # kesilmis koli bandinin kalintilari: sarkan on kanadin ustunde ve yan duvarin ust kenarinda; kanat kenarlarinda oluklu kesit
    parca(M @ _T(0.0, -d / 2.0, h) @ _R(2.05, 'X'), 0.0, -t * 0.7, d * 0.40, 0.05, 0.0008, d * 0.14, M_KOLI_BANDI, ad="koli_bant")
    parca(M, 0.0, -d / 2.0 - 0.0008, h - 0.02, 0.05, 0.0012, 0.04, M_KOLI_BANDI, ad="koli_bant")
    parca(M @ _T(0.0, d / 2.0, h) @ _R(-0.22, 'X'), 0.0, 0.0, d * 0.48, w - 0.008, t * 0.72, 0.0016, M_KARTON_KESIT, ad="koli_kesit")
    parca(M @ _T(w / 2.0, 0.0, h) @ _R(0.55, 'Y'), 0.0, 0.0, w * 0.48, t * 0.72, d - 0.008, 0.0016, M_KARTON_KESIT, ad="koli_kesit")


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


KUPA_BOY = 0.3005        # kupanin kaidenin ustunden agzina yuksekligi (k = 1 icin; kaide 0.055)


def kupa(x, y, z, k=0.85, rz=0.0):
    """Kucuk altin kupa (hafif donuk durur: rz): siyah plastik kaide, on yuzunde kazima satirli pirinc yazi plakasi, tornali ayak
    ve bogum, yumusak egrili govde (omzu hafif iceri doner, agzi disa kivrik dudak; ici oyuk) ve tek parca egri iki kulp.
    Profil Catmull-Rom ile yumusatilir: yansimalar bant bant kirilmaz, yuzeyin egrisini izler."""
    M = _T(x, y, z) @ _R(rz, 'Z')
    parca(M, 0.0, 0.0, 0.0275 * k, 0.12 * k, 0.12 * k, 0.055 * k, M_PLASTIK_S, 0.004, ad="kupa_kaide")
    parca(M, 0.0, -0.0606 * k, 0.028 * k, 0.082 * k, 0.0022 * k, 0.034 * k, M_PIRINC, 0.0006, ad="kupa_plaka")
    for gen, dz in ((0.056, 0.0085), (0.040, 0.0), (0.050, -0.0085)):          # plakadaki kazima yazi satirlari
        parca(M, 0.0, -0.0619 * k, (0.028 + dz) * k, gen * k, 0.0005, 0.0034 * k, M_MUREKKEP, ad="kupa_yazi")
    # ayak ve bogum (taban tablasi ayri: kenari keskin kalsin)
    taban = [(0.050, 0.0), (0.050, 0.0090), (0.0492, 0.0112), (0.0470, 0.0125), (0.0300, 0.0125), (0.0010, 0.0125)]
    torna([(r * k, h * k) for r, h in taban], x, y, z + 0.055 * k, M_KUPA, 64, ad="kupa_taban")
    ayak = [(0.046, 0.0115), (0.034, 0.017), (0.020, 0.028), (0.0125, 0.045), (0.0110, 0.068), (0.0125, 0.088), (0.0215, 0.097),
            (0.0225, 0.102), (0.0140, 0.109), (0.0135, 0.115), (0.0200, 0.125)]
    govde = [(0.0200, 0.125), (0.0400, 0.136), (0.0580, 0.156), (0.0720, 0.186), (0.0800, 0.222), (0.0835, 0.255), (0.0835, 0.276),
             (0.0850, 0.288), (0.0885, 0.2950), (0.0885, 0.2990), (0.0845, KUPA_BOY), (0.0800, 0.2965), (0.0775, 0.280),
             (0.0740, 0.240), (0.0660, 0.190), (0.0500, 0.157), (0.0250, 0.141), (0.0040, 0.138)]            # ici oyuk
    torna([(r * k, h * k) for r, h in egri_profil(ayak, 3)], x, y, z + 0.055 * k, M_KUPA, 64, ad="kupa_ayak", kapak=False)
    torna([(r * k, h * k) for r, h in egri_profil(govde, 3)], x, y, z + 0.055 * k, M_KUPA, 72, ad="kupa")
    # kulplar: dudagin altindan cikip govdenin ortasina donen kulak (kubik Bezier), uclari govdenin icine girer
    yan = (M @ Vector((0.0, 1.0, 0.0))) - (M @ Vector((0.0, 0.0, 0.0)))
    b0, b1, b2, b3 = (0.0835, 0.268), (0.150, 0.292), (0.142, 0.192), (0.0715, 0.187)
    for sx in (-1, 1):
        pts, rr = [], []
        for i in range(19):
            t = i / 18.0
            u = 1.0 - t
            br = u * u * u * b0[0] + 3 * u * u * t * b1[0] + 3 * u * t * t * b2[0] + t * t * t * b3[0]
            bh = u * u * u * b0[1] + 3 * u * u * t * b1[1] + 3 * u * t * t * b2[1] + t * t * t * b3[1]
            pts.append(M @ Vector((sx * br * k, 0.0, (0.055 + bh) * k)))
            rr.append((0.0064 - 0.0016 * t) * k)                    # asagi dogru hafif incelir
        boru(pts, rr, M_KUPA, yan, 14, ad="kupa_kulp")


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


def kask(x, y, z, rz):
    """Rafta duran kurye kaski (bisiklet / motor kuryesinin acik kaski): one dogru uzun, parlak turuncu kabuk, cevresinde acik
    renk serit, altinda koyu kenar lastigi, tepesinde uc koyu havalandirma olugu, onde kisa koyu siperlik, yanlardan rafa sarkan
    kayis ve tokasi. Yerel eksen: on -y, tepe +z."""
    M = _T(x, y, z) @ _R(rz, 'Z')
    OLC = Matrix.Diagonal((1.0, 1.22, 1.0, 1.0))               # one dogru uzun
    kabuk = egri_profil([(0.1180, 0.0), (0.1210, 0.020), (0.1200, 0.050), (0.1120, 0.085), (0.0950, 0.115), (0.0680, 0.138),
                         (0.0350, 0.150), (0.0010, 0.153)], 3)

    def yuk(r_):
        """Kabugun, eksenden r_ uzaktaki yuksekligi (profilden)."""
        for (r0, h0), (r1, h1) in zip(kabuk, kabuk[1:]):
            if r1 <= r_ <= r0 and r0 > r1:
                return h0 + (h1 - h0) * (r0 - r_) / (r0 - r1)
        return kabuk[-1][1] if r_ < kabuk[-1][0] else 0.0

    def don(profil, mat, ad, parca_=56):
        bm = bmesh.new()
        hal = [[bm.verts.new((r_ * math.cos(2 * math.pi * i / parca_), r_ * math.sin(2 * math.pi * i / parca_), h_)) for i in range(parca_)]
               for (r_, h_) in profil]
        for A, B in zip(hal, hal[1:]):
            for i in range(parca_):
                j = (i + 1) % parca_
                try:
                    bm.faces.new((A[i], A[j], B[j], B[i]))
                except ValueError:
                    pass
        try:
            bm.faces.new(hal[-1])
        except ValueError:
            pass
        bm.transform(M @ OLC)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        return nesne(ad, bm, mat, True)

    don(kabuk, M_KASK, "kask")
    don([(0.1186, 0.0), (0.1228, 0.004), (0.1228, 0.012), (0.1212, 0.016)], M_KASK_KOYU, "kask_lastik")
    don([(0.1213, 0.030), (0.1218, 0.038), (0.1212, 0.047)], M_KASK_SERIT, "kask_serit")
    # havalandirma oluklari: kabugun yuzeyini izleyen, yariya gomulu koyu cubuklar (ortada uzun, yanlarda kisa)
    for vx, y0_, y1_ in ((0.0, -0.085, 0.075), (-0.040, -0.060, 0.050), (0.040, -0.060, 0.050)):
        pts = []
        for k in range(13):
            ly = y0_ + (y1_ - y0_) * k / 12.0
            pts.append(M @ Vector((vx, ly, yuk(math.hypot(vx, ly / 1.22)) + 0.0006)))
        boru(pts, 0.0042, M_KASK_KOYU, (M @ Vector((1.0, 0.0, 0.0))) - (M @ Vector((0.0, 0.0, 0.0))), 10, ad="kask_havalandirma")
    # siperlik: onde, hafif asagi egik kisa koyu plaka
    parca(M @ _T(0.0, -0.138, 0.020) @ _R(-0.20, 'X'), 0.0, -0.022, 0.0, 0.150, 0.060, 0.006, M_KASK_KOYU, 0.0028, ad="kask_siperlik")
    # kayis: iki yandan rafa sarkar, onde tokada bulusur
    toka = M @ Vector((0.015, -0.235, 0.004))
    for sx in (-1.0, 1.0):
        p0 = M @ Vector((sx * 0.112, -0.02, 0.012))
        p1 = M @ Vector((sx * 0.118, -0.06, 0.003))
        p2 = M @ Vector((sx * 0.070, -0.19, 0.003))
        for a, b in ((p0, p1), (p1, p2), (p2, toka)):
            cubuk(a, b, 0.0026, M_KASK_KOYU, ad="kask_kayis", parca=8)
    parca(M, 0.015, -0.235, 0.004, 0.022, 0.014, 0.007, M_KASK_KOYU, 0.0015, ad="kask_toka")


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
SUPURGE = (SOL + 0.66, -0.24)
supurge(SUPURGE[0], SUPURGE[1])
kova(SOL + 0.95, -0.17)
# Sagda: raf. Ust tabla daginik bir "ani kosesi": hafif donuk kupa, yaninda cerceveli fotograf, ust uste iki eski madalya kutusu
# (usttekinin kapagi acik), farkli renk ve kalinlikta klasorler (ikisi dik, biri onlara yaslanmis; etiketleri sararmis, el
# yazili). Orta katta carpik bir koli (ustunde kagit desteleri ve bant rulosu) ve bir kurye kaski; alt katta buyuk koli. Kupanin yeri ayni (arayuz
# pariltisini oraya koyar: canli.json > kupa).
KUPA = (X(DW) + 0.30, -0.27)
ust = raf(X(DW) + 0.17, SOL + WM + 0.9, -0.50, DUVAR_Y - 0.03, (0.12, 0.48, 0.84))
KUPA_K, KUPA_Z = 0.85, ust                       # kupanin olcegi ve oturdugu tabla
KUPA_UST = KUPA_Z + KUPA_K * (0.055 + KUPA_BOY)   # agzinin yuksekligi
KUPA_SERIT = None                                 # lambalarla yanan yansima seridi ("canlilik" bolumunde kurulur)
kupa(KUPA[0], KUPA[1], KUPA_Z, KUPA_K, 0.45)
foto_cercevesi(X(DW) + 0.445, -0.235, ust, 0.12, 0.165, -0.32)
madalya_kutusu(_T(X(DW) + 0.57, -0.37, ust) @ _R(0.20, 'Z'), 0.115, 0.115, 0.034, M_KUTU[1])
madalya_kutusu(_T(X(DW) + 0.565, -0.36, ust + 0.0345) @ _R(-0.28, 'Z'), 0.10, 0.10, 0.032, M_KUTU[0], acik=True)
_krng = random.Random(2611)
klasor(_T(X(DW) + 0.655, -0.40, ust), 0.076, 0.29, 0.32, M_KLASOR[0], _krng, 0)
klasor(_T(X(DW) + 0.734, -0.385, ust), 0.050, 0.28, 0.29, M_KLASOR[3], _krng, 1)
klasor(_T(X(DW) + 0.837, -0.395, ust) @ _R(-0.17, 'Y'), 0.062, 0.29, 0.31, M_KLASOR[2], _krng, 2)      # soldakilere yaslanmis
koli(X(DW) + 0.35, -0.27, ZEMIN + 0.48, 0.30, 0.27, 0.20, 0.16, M_KARTON[1])
kagit_yigini(X(DW) + 0.36, -0.285, ZEMIN + 0.48 + 0.2016, 8, _krng)          # kolinin ustunde (ust tablaya ~7 cm bosluk kalir)
kask(X(DW) + 0.72, -0.29, ZEMIN + 0.48, 0.55)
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


def antik_metal(ad, renk, puruz=0.22, patina='#2A1A08', cukur=0.85, firca=False, kumlu=False, saten=False):
    """Basilmis / dokulmus metal: kabartmanin oyuklari koyu patinali (AO; kabartmayi okutan asil sey), sivri kenarlar cilali ve
    acik, puruzlulukte el cilasi izleri (firca: x boyunca fircalanmis cizgiler; kumlu: kumlanmis mat zemin; saten: duzgun mat
    zemin: puruzluluk ve kabartma neredeyse duz, yansimalar lekelenmez (madalyanin alani, "frosted" zemin))."""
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
        pz = _aralik(nt, cizik, 0.3, 0.7, puruz * (0.92 if kumlu else 0.95 if saten else 0.7),
                     puruz * (1.08 if kumlu else 1.06 if saten else 1.4))
        pz = _islem(nt, 'ADD', pz, _islem(nt, 'MULTIPLY', oyuk, 0.45))
        pz = _islem(nt, 'SUBTRACT', pz, _islem(nt, 'MULTIPLY', kenar, 0.2))
        _bag(nt, pz, b.inputs["Roughness"])
        yuk = _islem(nt, 'MULTIPLY', cizik, 0.3)
        if kumlu:
            yuk = _islem(nt, 'ADD', yuk, _gurultu(nt, v, 900.0, 1.0, 0.5))
        _kabartma(nt, b, yuk, 0.06 if kumlu else 0.02 if saten else 0.08, 0.0002)   # u222: kumlu 0.25 -> 0.06 (ince saten mat)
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
M_CEVIZ_PANO = ahsap2("plaket_ceviz", '#1F1008', '#57311B', 'z', 0.26, 0.85)      # koyu, cilali (piyano cilasi gibi) kaide
# Plaketin zemini: lekeli kumlama yerine ince, duzgun fircalanmis sampanya altini (kabartmanin dibinde hafif patina)
M_PIRINC_ZEMIN = antik_metal("pirinc_zemin", '#C9A24E', 0.27, '#3A2608', 0.40, firca=True)
M_PIRINC_FIRCA = antik_metal("pirinc_firca", '#B98A35', 0.30, '#3A2608', 0.7, firca=True)
M_PIRINC_CILA = antik_metal("pirinc_cila", '#DDAE48', 0.14, '#2E1C05', 0.60)
M_PIRINC_KUM = antik_metal("pirinc_kum", '#A27A30', 0.55, '#3A2608', 0.6, kumlu=True)
M_VIDA_PIRINC = antik_metal("vida_pirinc", '#C69A45', 0.22, '#2E1C05', 0.8)
M_KAZIMA = malzeme("kazima2", '#17100A', 0.7)
# Madalya iki tonlu (basilmis para gibi): alan duzgun saten mat, kabartmalar ve kenar bandi ayna cilali
M_MADALYA_ALTIN = antik_metal("madalya_altin", '#D2A034', 0.30, '#3A2306', 0.55, saten=True)
M_MADALYA_GUMUS = antik_metal("madalya_gumus", '#C6CACF', 0.30, '#1C1F24', 0.55, saten=True)
M_MADALYA_ALTIN_P = antik_metal("madalya_altin_p", '#E8B744', 0.13, '#3A2306', 0.50)
M_MADALYA_GUMUS_P = antik_metal("madalya_gumus_p", '#E6E9EC', 0.13, '#1C1F24', 0.50)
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
    """Bombe basli yarikli vida ve altinda fincan pul (havsa pulu): pulun disa egimli halkasi, basin ustu duz, kenari yuvarlak;
    rastgele acida koyu yarik."""
    torna_y([(1.50 * r, 0.0), (1.46 * r, 0.09 * r), (1.24 * r, 0.17 * r), (1.04 * r, 0.11 * r), (1.0 * r, 0.0)], x, z, y_yuzey, mat, 32,
            ad="vida_pul")
    torna_y([(0.0, 0.34 * r), (0.70 * r, 0.34 * r), (0.86 * r, 0.28 * r), (0.96 * r, 0.16 * r), (r, 0.0), (0.0, 0.0)], x, z, y_yuzey, mat, 32,
            ad="vida")
    prizma(donmus_dik(x, z, 1.34 * r, 0.17 * r, rng.random() * math.pi), y_yuzey - 0.34 * r - 0.00006, 0.00008, M_KAZIMA, ad="vida_yarik")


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


# ------------------------------------------------------------------ kabarik cizgi (simgelerin ince ayrinti cizgileri)
def serit_halkalari(orta, w, d, r, m=6, uc=4):
    """Kabarik cizginin kesit halkalari (bpy'siz, saf hesap): orta hat [(x, z)] boyunca, her durakta ayni sayida (t, h) noktasi
    olan kapali kesit; doner: [[(x, z, h), ...], ...] (h: tabandan yukseklik, 0 .. d). Kesit: dik yanlar, ustte r yaricapli
    iki ceyrek yay (r = w / 2 ise tek yarim daire), altta duz taban. Uclar: son r'lik kisimda kesit hem enden hem yukseklikten
    ceyrek daire boyunca daralir (ustten bakinca yuvarlak uc, yandan bakinca yuvarlak alin). Koselerde gonye: serit() ile ayni."""
    P = []
    for p in orta:
        p = (float(p[0]), float(p[1]))
        if not P or math.hypot(p[0] - P[-1][0], p[1] - P[-1][1]) > 1e-9:
            P.append(p)
    n = len(P)
    if n < 2 or w <= 0 or d <= 0:
        return []
    yari = w / 2.0
    r = min(r, yari, 0.98 * d)
    r = max(r, 0.02 * min(yari, d))
    tek = (yari - r) < 0.02 * yari            # yarim daire kesit: iki yay tepede birlesir (cakisik nokta olmasin diye tek yay)
    if tek:
        r = yari

    def kesit(q):
        hw, H, rr = yari - q, d - q, r - q
        k_ = [(-hw, 0.0)]
        if tek:
            for i in range(2 * m + 1):
                a = math.pi - math.pi * i / (2 * m)
                k_.append((hw * math.cos(a), H - hw + hw * math.sin(a)))
        else:
            for i in range(m + 1):
                a = math.pi - (math.pi / 2) * i / m
                k_.append((-hw + rr + rr * math.cos(a), H - rr + rr * math.sin(a)))
            for i in range(m + 1):
                a = math.pi / 2 - (math.pi / 2) * i / m
                k_.append((hw - rr + rr * math.cos(a), H - rr + rr * math.sin(a)))
        k_.append((hw, 0.0))
        return k_

    def yon(a, b):
        u, v = b[0] - a[0], b[1] - a[1]
        L = math.hypot(u, v)
        return (u / L, v / L), L

    def halka(p, nrm, kat, q):
        return [(p[0] + t * kat * nrm[0], p[1] + t * kat * nrm[1], h) for t, h in kesit(q)]

    yonler = [yon(P[i], P[i + 1]) for i in range(n - 1)]
    a0 = math.radians(12.0)                    # uctaki ilk halka: sifir enli olmasin (kapak yuzu dejenere olmasin)

    def uc_halkalari(p, dv, L):
        """Uctan (p) cizginin icine dogru (dv) dizili halkalar: en dar (kapak) -> tam kesit."""
        nrm = (-dv[1], dv[0])
        sinir = (0.45 if n == 2 else 0.9) * L
        olcek = min(1.0, sinir / (r * math.cos(a0)))
        out = []
        for k in range(uc + 1):
            a = a0 + (math.pi / 2 - a0) * k / uc
            x = r * (math.cos(a0) - math.cos(a)) * olcek
            out.append(halka((p[0] + dv[0] * x, p[1] + dv[1] * x), nrm, 1.0, r * (1.0 - math.sin(a))))
        return out

    (d0, L0), (d1, L1) = yonler[0], yonler[-1]
    halkalar = uc_halkalari(P[0], d0, L0)
    for i in range(1, n - 1):
        da, db = yonler[i - 1][0], yonler[i][0]
        n1, n2 = (-da[1], da[0]), (-db[1], db[0])
        mx, mz = n1[0] + n2[0], n1[1] + n2[1]
        ml = math.hypot(mx, mz)
        mt = (mx / ml, mz / ml) if ml > 1e-9 else n1
        halkalar.append(halka(P[i], mt, 1.0 / max(0.35, mt[0] * n1[0] + mt[1] * n1[1]), 0.0))
    # son uc: ayni halkalar, yonu ters cevrilmis cizgiye gore kurulur; sol / sag yer degistirmesin diye kesit ters cevrilir
    son = uc_halkalari(P[-1], (-d1[0], -d1[1]), L1)
    halkalar.extend([h[::-1] for h in son[::-1]])
    return halkalar


def kabarik_serit(orta, w, y_on, d, mat, pah, dilim=6, ad="simge"):
    """Yastik profilli kabarik cizgi: orta hat (dunya, XZ) boyunca suprulmus kesit; tabani y_on'da, tepesi y_on - d'de.
    NEDEN: eskiden cizginin konturu tek cokgen (n-gen) olarak kaldirilip BEVEL ile yuvarlaniyordu. Yastik kabartmada pah
    eni (kalinligin ~0,9'u, ~4-5 mm) cizginin kendi eninden (~3-4 mm) buyuk; egri (icbukey) ince cokgende pah iceri tasip ust
    yuzu ters ceviriyor, yuz yayin iki ucunu birlestiren kirise kadar yayiliyordu: yayin icbukey tarafinda (bulutun kumesi,
    gunesin ici, kasenin ici, hilalin ici, bayragin dalgalari) simsiyah yama. Burada n-gen ve bevel yok: yalniz dortgenler."""
    H = serit_halkalari(orta, w, d, pah, max(2, int(dilim)))
    if len(H) < 2:
        return None
    bm = bmesh.new()
    V = [[bm.verts.new((x, y_on - h, z)) for x, z, h in hal] for hal in H]
    m = len(V[0])
    for a in range(len(V) - 1):
        A, B = V[a], V[a + 1]
        for k in range(m):
            k2 = (k + 1) % m
            try:
                bm.faces.new((A[k], A[k2], B[k2], B[k]))
            except ValueError:
                pass
    for kapak in (V[0], V[-1][::-1]):          # uc kapaklari: kucuk, disbukey kesit cokgeni
        try:
            bm.faces.new(kapak)
        except ValueError:
            pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return yumusat(nesne(ad, bm, mat, True))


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
        if self.dilim > 2 and isinstance(pts, SeritKontur):
            # ince cizgi: n-gen + bevel yerine suprulmus kesit (bevel egri ince cokgende ust yuzu ters cevirip siyah yama yapiyordu)
            o = kabarik_serit(self.W(pts.orta), pts.w * self.yari, self.y_on, d, mat or self.mat,
                              d * (self.pah if pah is None else pah), self.dilim)
            if o is not None:
                return o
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


def _yay(cu, cv, r, a0, a1, n=14):
    """Cember yayi (derece): simgelerdeki ince kabarik cizgiler icin nokta dizisi."""
    return [(cu + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cv + r * math.sin(math.radians(a0 + (a1 - a0) * k / n)))
            for k in range(n + 1)]


def s_firtina(s):
    # bulut: uc kume ve taban; kumelerin icinde ince kabarik kivrim cizgileri (hacim)
    s.parca(daire(-0.42, 0.18, 0.32, 40), 1.00)
    s.parca(daire(0.0, 0.36, 0.42, 48), 1.03)
    s.parca(daire(0.42, 0.14, 0.32, 40), 1.06)
    s.parca(yuvarlak_dikdortgen(-0.70, -0.16, 0.70, 0.16, 0.15), 1.09)
    s.parca(serit(_yay(-0.42, 0.18, 0.20, 95, 205), 0.045), 1.22)
    s.parca(serit(_yay(0.0, 0.36, 0.29, 40, 150), 0.05), 1.25)
    s.parca(serit(_yay(0.42, 0.14, 0.20, -15, 85), 0.045), 1.28)
    s.parca(serit([(-0.52, -0.02), (0.50, -0.02)], 0.04), 1.30)
    # yagmur: simsegin iki yaninda egik kisa cizgiler
    for (u, v) in ((-0.56, -0.34), (-0.36, -0.52), (0.50, -0.36), (0.66, -0.56), (-0.60, -0.74)):
        s.parca(serit([(u, v), (u - 0.07, v - 0.20)], 0.05), 0.55)
    # simsek: govde ve ustunde ince sirt cizgisi
    bolt = [(-0.10, 1.0), (0.52, 1.0), (0.16, 0.22), (0.62, 0.22), (-0.30, -1.0), (-0.04, -0.10), (-0.56, -0.10)]
    s.parca([(u * 0.46 + 0.10, v * 0.46 - 0.48) for u, v in bolt], 1.6)
    sirt = [(0.20, 0.90), (0.02, 0.07), (0.34, 0.07), (-0.22, -0.86)]
    s.parca(serit([(u * 0.46 + 0.10, v * 0.46 - 0.48) for u, v in sirt], 0.035), 1.85)


def s_kask(s):
    n = 32
    dome = [(0.70 * math.cos(math.pi * k / n), -0.10 + 0.70 * math.sin(math.pi * k / n)) for k in range(n + 1)]
    s.parca(dome)
    # siperlik (one uzanan, ucu yuvarlak), alt kenar bandi, orta sirt ve iki yaninda havalandirma yariklari
    s.parca(yuvarlak_dikdortgen(0.22, -0.27, 0.99, -0.10, 0.08), 1.3)
    s.parca(yuvarlak_dikdortgen(-0.72, -0.17, 0.72, -0.05, 0.05), 1.22)
    s.parca(yuvarlak_dikdortgen(-0.075, -0.06, 0.075, 0.585, 0.07), 1.34)
    for sx in (-1, 1):
        s.parca(serit(_yay(0.0, -0.10, 0.36, 90 + sx * 28, 90 + sx * 62, 8), 0.06), 1.25)
        s.parca(serit(_yay(0.0, -0.10, 0.52, 90 + sx * 24, 90 + sx * 66, 10), 0.05), 1.25)
    # kayis: kulakliktan ceneye inen bant ve tokasi
    s.parca(serit([(-0.52, -0.14), (-0.30, -0.60), (0.20, -0.62), (0.42, -0.30)], 0.085), 1.0)
    s.parca(yuvarlak_dikdortgen(-0.14, -0.70, 0.06, -0.54, 0.04), 1.35)
    s.parca(daire(-0.52, -0.14, 0.085, 20), 1.4)


def s_kase(s):
    n = 28
    kase = [(0.72 * math.cos(math.pi + math.pi * k / n), -0.05 + 0.62 * math.sin(math.pi + math.pi * k / n)) for k in range(n + 1)]
    s.parca(kase)
    # agiz bandi, govdede iki ince susleme cizgisi, ayak
    s.parca(yuvarlak_dikdortgen(-0.82, -0.10, 0.82, 0.05, 0.06), 1.3)
    s.parca(serit([(0.56 * math.cos(math.radians(a)), -0.12 + 0.44 * math.sin(math.radians(a))) for a in range(200, 341, 10)], 0.045), 1.25)
    s.parca(serit([(0.40 * math.cos(math.radians(a)), -0.16 + 0.30 * math.sin(math.radians(a))) for a in range(205, 336, 10)], 0.035), 1.25)
    s.parca(yuvarlak_dikdortgen(-0.30, -0.87, 0.30, -0.69, 0.05), 1.0)
    # buhar: yukari dogru incelen uc kivrim
    for u0, faz in ((-0.36, 0.0), (0.0, 1.6), (0.36, 0.7)):
        pts = [(u0 + 0.075 * math.sin(k * 0.62 + faz), 0.20 + 0.062 * k) for k in range(12)]
        s.parca(serit(pts, 0.085), 1.0)
        s.parca(serit(pts[2:10], 0.03), 1.3)
    # yemek cubuklari: agiz bandina yaslanmis iki ince cubuk
    for dv in (0.0, 0.085):
        s.parca(serit([(0.34, 0.03 + dv), (0.98, 0.40 + dv)], 0.045), 1.5)


def s_aksam(s):
    n = 28
    yari = [(0.50 * math.cos(math.pi * k / n), -0.22 + 0.50 * math.sin(math.pi * k / n)) for k in range(n + 1)]
    s.parca(yari)
    s.parca(serit(_yay(0.0, -0.22, 0.34, 12, 168, 20), 0.045), 1.25)        # gunesin icinde ince halka
    # isinlar: bir uzun bir kisa, uclari sivri
    for k in range(9):
        a = math.radians(10 + 20 * k)
        uzun = 0.30 if k % 2 == 0 else 0.18
        r0, r1 = 0.60, 0.60 + uzun
        ca, sa = math.cos(a), math.sin(a)
        s.parca([(r0 * ca + 0.045 * sa, -0.22 + r0 * sa - 0.045 * ca), (r1 * ca, -0.22 + r1 * sa),
                 (r0 * ca - 0.045 * sa, -0.22 + r0 * sa + 0.045 * ca)], 1.0)
    # ufuk ve suda yansiyan cizgiler (asagi dogru kisalir, uclari yuvarlak)
    s.parca(yuvarlak_dikdortgen(-0.94, -0.33, 0.94, -0.20, 0.05), 1.3)
    s.parca(yuvarlak_dikdortgen(-0.64, -0.50, 0.64, -0.42, 0.035), 1.0)
    s.parca(yuvarlak_dikdortgen(-0.40, -0.65, 0.40, -0.58, 0.03), 1.0)
    s.parca(yuvarlak_dikdortgen(-0.20, -0.79, 0.20, -0.73, 0.025), 1.0)


def s_grafik(s):
    for u, h in ((-0.62, 0.30), (-0.14, 0.55), (0.34, 0.85)):
        s.parca(dik(u - 0.15, -0.85, u + 0.15, -0.85 + h), 1.0)
    s.parca(serit([(-0.88, -0.30), (-0.38, -0.62), (0.08, -0.06), (0.80, 0.78)], 0.15, (0.30, 0.40)), 1.6)
    s.parca(yuvarlak_dikdortgen(-0.92, -0.95, 0.92, -0.87, 0.03), 1.2)           # taban cizgisi
    for u, h in ((-0.62, 0.30), (-0.14, 0.55), (0.34, 0.85)):                  # sutunlarin ustunde ince kabarik cizgi
        s.parca(dik(u - 0.10, -0.85 + h - 0.09, u + 0.10, -0.85 + h - 0.05), 1.3)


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
    s.parca(yildiz_pts(0.30, 0.10, 0.09, 0.04), 1.2)
    # hilalin sirtinda ince kabarik cizgi (hacim)
    ic = [(0.69 * math.cos(math.radians(a)), 0.69 * math.sin(math.radians(a))) for a in range(110, 251, 10)]
    s.parca(serit([(x * math.cos(t) - z * math.sin(t) - 0.12, x * math.sin(t) + z * math.cos(t)) for x, z in ic], 0.04), 1.3)


def s_bayrak(s):
    s.parca(dik(-0.72, -0.92, -0.62, 0.80), 1.0)
    s.parca(daire(-0.67, 0.86, 0.10, 20), 1.3)
    ust_ = [(-0.62 + 1.44 * k / 12, 0.74 + 0.07 * math.sin(k * 0.9)) for k in range(13)]
    alt_ = [(-0.62 + 1.44 * k / 12, 0.04 + 0.07 * math.sin(k * 0.9)) for k in range(13)]
    s.parca(ust_ + alt_[::-1], 1.15)
    s.parca(yildiz_pts(0.08, 0.40, 0.20, 0.08), 1.5)
    for dv in (0.20, 0.60):                                                    # bayragin dalgasini izleyen iki ince cizgi
        s.parca(serit([(-0.56 + 1.32 * k / 12, dv + 0.07 * math.sin(k * 0.9)) for k in range(13)], 0.035), 1.32)
    s.parca(yuvarlak_dikdortgen(-0.86, -0.97, -0.48, -0.90, 0.03), 1.2)          # diregin tabani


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
        # dis yuvarlagin bittigi yerden olugun basina kadar duz sirt: ince yaldiz cizgi (malzeme 1; cercevenin tepesinde isik yakalar)
        p.append((0.004 - 0.004 * math.cos(a), 0.016 + 0.004 * math.sin(a), 1 if k == 5 else 0))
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


BELGE_KOSE = {}          # kart id -> kagidin paspartu penceresinde gorunen yuzunun dort kosesi (dunya; sol ust, sag ust, sag alt, sol alt)


def belge_icerik(o, rng, wx0, wz0, wx1, wz1, yp, stil):
    """Kagidin paspartu penceresinde gorunen yuzu. YAZI YOK: belgenin yazilari (baslik, odulun adi, sirket, kalici bonus,
    tarih) dile bagli oldugu icin arayuz yazar (UiAlbumBelge.cs; koseler belgeler.json). Burada yalniz dilden bagimsiz
    baski: cift cizgili cerceve ve kose suslemeleri, kagida gomme kabartma cizgi, ustte altin varak kabartma simge, basligin
    altina gelecek susleme cizgisi, solda imza cizgisi ve murekkep imza, sagda kabartmali muhur ve kurdele kuyruklari.
    Yerler (pencerenin ustunden, yuksekligin kesri; arayuzdeki yazi satirlari bunlarin arasina oturur: UiAlbumBelge.cs):
    simge 0.19, [baslik 0.36], susleme 0.425, [ad 0.51], [sirket 0.60], [bonus 0.675], imza cizgisi 0.845, [tarih 0.90].
    yp: kagidin on yuzu. Doner: pencerenin dort kosesi (x, z): sol ust, sag ust, sag alt, sol alt."""
    W, H = wx1 - wx0, wz1 - wz0
    ccx = (wx0 + wx1) / 2.0
    ince = 0.00004
    for a, b, mat in ((0.011, 0.0122, M_ALTIN_MUREKKEP), (0.0148, 0.0153, M_MUREKKEP2)):
        halka_prizma(dik_halka(wx0 + a, wz0 + a, wx1 - a, wz1 - a), dik_halka(wx0 + b, wz0 + b, wx1 - b, wz1 - b), yp - ince, ince, mat,
                     ad="baski_cerceve")
    # kagida gomme (murekkepsiz) kabartma cizgi: baski cercevesinin icinde, isikta ince bir golge / parlaklik verir
    halka_prizma(dik_halka(wx0 + 0.0185, wz0 + 0.0185, wx1 - 0.0185, wz1 - 0.0185),
                 dik_halka(wx0 + 0.0193, wz0 + 0.0193, wx1 - 0.0193, wz1 - 0.0193), yp - 0.00018, 0.00018, M_KAGIT2, 0.00008,
                 ad="gomme_cizgi")
    for ks, (kx, kz) in enumerate(((wx0 + 0.0135, wz0 + 0.0135), (wx1 - 0.0135, wz0 + 0.0135), (wx1 - 0.0135, wz1 - 0.0135),
                                   (wx0 + 0.0135, wz1 - 0.0135))):
        prizma(donmus_dik(kx, kz, 0.0042, 0.0042, math.pi / 4), yp - 2 * ince, 2 * ince, M_ALTIN_MUREKKEP, ad="baski_kose")
        # kose suslemesi: kosenin ice bakan yaninda ceyrek yay (altin murekkep)
        a0 = 90.0 * ks
        yay = [(kx + 0.0105 * math.cos(math.radians(a0 + 90.0 * k / 10)), kz + 0.0105 * math.sin(math.radians(a0 + 90.0 * k / 10)))
               for k in range(11)]
        prizma(serit(yay, 0.0005), yp - ince, ince, M_ALTIN_MUREKKEP, ad="baski_kose_yay")
    # altin varak simge (yastik profilli kabartma) ve cevresinde ince altin halka
    sz_ = wz1 - 0.19 * H
    simge_ciz(o["simge"], ccx, sz_, 0.24 * W / S, yp, M_FOLYO, 0.0006, pah=0.9, parca=4)
    halka_prizma(daire(ccx, sz_, 0.165 * W, 64), daire(ccx, sz_, 0.165 * W - 0.0006, 64), yp - ince, ince, M_ALTIN_MUREKKEP,
                 ad="simge_halka")
    # basligin altindaki susleme: iki ince cizgi, ortada baklava, uclarda nokta
    zs = wz1 - 0.425 * H
    for sx_ in (-1, 1):
        xa, xb = sorted((ccx + sx_ * 0.035 * W, ccx + sx_ * 0.22 * W))
        kutu(xa, zs - 0.0003, xb, zs + 0.0003, yp - ince, ince, M_ALTIN_MUREKKEP, ad="susleme")
        prizma(daire(ccx + sx_ * 0.235 * W, zs, 0.0011, 12), yp - ince, ince, M_ALTIN_MUREKKEP, ad="susleme")
    prizma(donmus_dik(ccx, zs, 0.0062, 0.0062, math.pi / 4), yp - 2 * ince, 2 * ince, M_ALTIN_MUREKKEP, ad="susleme")
    # imza: cizgi ve ustunde murekkep kivrimi (tarihi arayuz yazar)
    iz_z = wz0 + 0.155 * H
    ix0, ix1 = wx0 + 0.07 * W, wx0 + 0.42 * W
    kutu(ix0, iz_z - 0.0003, ix1, iz_z + 0.0003, yp - ince, ince, M_MUREKKEP2, ad="imza_cizgi")
    faz = rng.random() * 3.0
    nok = []
    for k in range(64):
        t = k / 63.0
        nok.append((ix0 + 0.02 * W + t * (ix1 - ix0 - 0.05 * W),
                    iz_z + 0.035 * H + 0.028 * H * math.sin(2 * math.pi * 1.3 * t + faz) * (1.0 - 0.6 * t)
                    + 0.010 * H * math.sin(2 * math.pi * 4.6 * t)))
    prizma(serit(nok, 0.0009), yp - ince, ince, M_MUREKKEP2, ad="imza")
    # muhur: arkada iki kurdele kuyrugu (V kesik uclu), ust uste iki tirtikli altin folyo rozet, ortada kabartmali madalyon
    # (kirmizi mum ya da altin: cercevenin stiline gore), halka sirtlari arasinda boncuk dizisi, ustunde altin yildiz
    sx, sz = wx0 + 0.745 * W, wz0 + 0.205 * H
    Rm = 0.108 * W
    kirmizi = stil.get("kurdele", 0) % len(M_MUHUR_K) == 0
    kmat = M_MUHUR_K[stil.get("kurdele", 0) % len(M_MUHUR_K)]
    for s_ in (-1, 1):
        dx, dz = math.sin(math.radians(s_ * 24.0)), -math.cos(math.radians(24.0))
        px_, pz_ = -dz, dx
        wd, L = 0.42 * Rm, 1.60 * Rm

        def P(u, v):
            return (sx + px_ * u + dx * v, sz + pz_ * u + dz * v)

        prizma([P(-wd / 2, 0.0), P(wd / 2, 0.0), P(wd / 2, L), P(0.0, L - 0.32 * wd), P(-wd / 2, L)], yp - 0.0003, 0.0003, kmat, 0.0001,
               ad="muhur_kurdele")
        prizma([P(-0.05 * wd, 0.0), P(0.05 * wd, 0.0), P(0.05 * wd, L - 0.30 * wd), P(-0.05 * wd, L - 0.30 * wd)], yp - 0.00036, 0.00006,
               M_ALTIN_MUREKKEP, ad="muhur_kurdele_cizgi")
    # (kagitla cam arasi 1.7 mm: muhurun butun katlari 1.45 mm'yi gecmez)
    prizma(yildiz_pts(sx, sz, Rm, 0.90 * Rm, 44), yp - 0.0004, 0.0004, M_FOLYO, 0.00015, ad="muhur", parca=2)
    ust_rozet = yildiz_pts(0.0, 0.0, 0.94 * Rm, 0.86 * Rm, 44)
    ca_, sa_ = math.cos(math.pi / 44.0), math.sin(math.pi / 44.0)                  # yarim dis kaydirilmis ikinci kat
    prizma([(sx + u * ca_ - v * sa_, sz + u * sa_ + v * ca_) for u, v in ust_rozet], yp - 0.0006, 0.0002, M_FOLYO, 0.0001,
           ad="muhur_ust", parca=2)
    mad = [(0.0, 0.00042), (0.40, 0.00042), (0.50, 0.00048), (0.56, 0.00072), (0.61, 0.00072), (0.66, 0.00042), (0.73, 0.00036),
           (0.78, 0.00060), (0.82, 0.00060), (0.855, 0.0003), (0.86, 0.0)]
    torna_y([(rr * Rm, hh) for rr, hh in mad], sx, sz, yp - 0.0006, M_MUHUR if kirmizi else M_FOLYO, 72, ad="muhur_madalyon")
    for k in range(30):
        aa = 2 * math.pi * k / 30
        kure(sx + 0.695 * Rm * math.cos(aa), yp - 0.00098, sz + 0.695 * Rm * math.sin(aa), 0.028 * Rm, M_FOLYO, (1, 0.5, 1),
             ad="muhur_boncuk")
    simge_ciz("yildiz", sx, sz, 0.86 * Rm / S, yp - 0.00102, M_FOLYO, 0.0004, pah=0.85, parca=3)
    return [(wx0, wz1), (wx1, wz1), (wx1, wz0), (wx0, wz0)]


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
    pencere = belge_icerik(o, rng, fx0 + w0, fz0 + w0, fx1 - w0, fz1 - w0, yb - 0.0051, stil)
    # asis: alt arka kenarin etrafinda ustu one egik (tel cercevenin ust ceyreginden tutar), civinin etrafinda hafif yamuk
    egim = math.radians(1.1 + 0.8 * rng.random())
    yamuk = math.radians((rng.random() * 2.0 - 1.0) * 0.8)
    Mx = Matrix.Translation((cx, yb, fz0)) @ Matrix.Rotation(egim, 4, 'X') @ Matrix.Translation((-cx, -yb, -fz0))
    M = _y_donme(cx, nz, yamuk) @ Mx
    _don(GRUP[_grup][n0:], M)
    BELGE_KOSE[o["id"]] = [M @ Vector((px_, yb - 0.0051, pz_)) for px_, pz_ in pencere]      # asili (egik) haliyle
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
    t = 0.0024
    # levha kalin ve kenari 45 derece kirik (bevel: tek dilim pah; kirik yuz isigi ayri yakalar)
    prizma(yuvarlak_dikdortgen(px0, pz0, px1, pz1, 3 * S), yuz - t, t, M_PIRINC_FIRCA, 0.0011, ad="plaka", parca=1)
    yf = yuz - t
    # cilali kabarik kenar citasi (yuvarlak sirtli) ve icinde ince fircalanmis zemin (leke yok: duzgun firca izi)
    halka_prizma(dik_halka(px0 + 3.2 * S, pz0 + 3.2 * S, px1 - 3.2 * S, pz1 - 3.2 * S),
                 dik_halka(px0 + 6 * S, pz0 + 6 * S, px1 - 6 * S, pz1 - 6 * S), yf - 0.0009, 0.0009, M_PIRINC_CILA, 0.00042,
                 ad="plaka_kenar", parca=3)
    kutu(px0 + 6 * S, pz0 + 6 * S, px1 - 6 * S, pz1 - 6 * S, yf - 0.0001, 0.0001, M_PIRINC_ZEMIN, ad="plaka_zemin")
    # zeminde kazinmis ince ic cerceve cizgisi (vidalar bu cizgiyle kenar citasi arasindaki bantta kalir)
    halka_prizma(dik_halka(px0 + 19.5 * S, pz0 + 19.5 * S, px1 - 19.5 * S, pz1 - 19.5 * S),
                 dik_halka(px0 + 20.1 * S, pz0 + 20.1 * S, px1 - 20.1 * S, pz1 - 20.1 * S), yf - 0.00014, 0.00004, M_KAZIMA,
                 ad="plaka_cizgi")
    # simgenin altinda kazinmis susleme: ince cizgi, ortasinda baklava
    sus_z = pz0 + 31 * S
    for sx_ in (-1, 1):
        xa, xb = sorted((cx + sx_ * 6 * S, cx + sx_ * 30 * S))
        kutu(xa, sus_z - 0.3 * S, xb, sus_z + 0.3 * S, yf - 0.00014, 0.00004, M_KAZIMA, ad="plaka_susleme")
    prizma(donmus_dik(cx, sus_z, 3.4 * S, 3.4 * S, math.pi / 4), yf - 0.00014, 0.00004, M_KAZIMA, ad="plaka_susleme")
    # kabartma simge: kalin, kenarlari genis yuvarlak (yastik profili), ustunde ince kabarik ayrinti cizgileri (s_<simge>)
    simge_ciz(o["simge"], cx, (pz0 + pz1) / 2 + 6 * S, 96, yf - 0.0001, M_PIRINC_CILA, 0.0042, pah=0.92, parca=6)
    for vx in (px0 + 12 * S, px1 - 12 * S):
        for vz in (pz0 + 12 * S, pz1 - 12 * S):
            vida(vx, vz, yf - 0.0001, 3.4 * S, M_VIDA_PIRINC, rng)
    # isim levhasi: kazinmis yazi, cizgi ve yil; iki vida
    lz1, lz0 = bz0 + 38 * S, bz0 + 12 * S
    lzm = (lz0 + lz1) / 2
    prizma(yuvarlak_dikdortgen(cx - 60 * S, lz0, cx + 60 * S, lz1, 3 * S), yuz - 0.0018, 0.0018, M_PIRINC_FIRCA, 0.0008, ad="isim_levha",
           parca=1)
    yl = yuz - 0.0018
    halka_prizma(dik_halka(cx - 57.6 * S, lz0 + 2.4 * S, cx + 57.6 * S, lz1 - 2.4 * S),
                 dik_halka(cx - 57.1 * S, lz0 + 2.9 * S, cx + 57.1 * S, lz1 - 2.9 * S), yl - 0.00004, 0.00004, M_KAZIMA, ad="kazima_cerceve")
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
    gumus = o["simge"] == "ay"
    metal = M_MADALYA_GUMUS if gumus else M_MADALYA_ALTIN                 # alan: saten mat
    cila = M_MADALYA_GUMUS_P if gumus else M_MADALYA_ALTIN_P              # kabartmalar ve kenar bandi: ayna cilali
    yb = -0.0045
    mz = Z(y + 200)
    R = 56 * S
    simit(cx, -0.0085, Z(y + 140), 4.0 * S, 0.9 * S, cila, eksen='X', ad="atlama_halkasi")
    simit(cx, yb - 0.0033, mz + R + 3.0 * S, 4.2 * S, 1.3 * S, cila, eksen='Y', ad="kulp")
    prof = [(0.0, 0.0034), (0.70, 0.0034), (0.79, 0.0034), (0.83, 0.0056), (0.86, 0.0063), (0.90, 0.0066), (0.94, 0.0063),
            (0.975, 0.0055), (1.0, 0.0042), (1.0, 0.0012), (0.985, 0.0), (0.0, 0.0)]
    torna_y([(rr * R, hh) for rr, hh in prof], cx, mz, yb, metal, 160, ad="madalya")
    yf = yb - 0.0034           # madalyanin alan (zemin) yuzu
    # kenarin sirtinda cilali ince bant (sirtin hemen ustunde: profildeki yuksekliklerden ~0.15 mm kabarik)
    torna_y([(0.885 * R, 0.0066), (0.905 * R, 0.00675), (0.940 * R, 0.00665), (0.965 * R, 0.0060), (0.972 * R, 0.0056)], cx, mz, yb, cila, 160,
            ad="madalya_bant")
    for k in range(56):
        a = 2 * math.pi * k / 56
        kure(cx + 0.755 * R * math.cos(a), yf, mz + 0.755 * R * math.sin(a), 0.017 * R, cila, (1, 0.55, 1), ad="boncuk")
    yay_yazi("ORDER PLEASE", cx, mz, 0.655 * R, 90.0, 9.6, 0.10 * R, yf, cila, 0.0007, font_al("serif"))
    defne(cx, mz, 0.655 * R, yf, cila, R)
    # yazinin iki ucunda kucuk yildiz ayiraclar
    for sx_ in (-1, 1):
        aa = math.radians(90.0 + sx_ * 68.0)
        prizma(yildiz_pts(cx + 0.655 * R * math.cos(aa), mz + 0.655 * R * math.sin(aa), 0.035 * R, 0.015 * R), yf - 0.0006, 0.0006, cila,
               0.0003, ad="madalya_yildiz", parca=2)
    simge_ciz(o["simge"], cx, mz + 0.02 * R, 0.98 * R / S, yf, cila, 0.0032, pah=0.9, parca=6)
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


# ------------------------------------------------------------------ oda: duvardaki yirtmali takvim ve sirket afisi
# Sahnenin simetrisini kirar: solda supurgeyle pano arasinda civiye asili yirtmali (gunluk) duvar takvimi, sagda rafin ustundeki
# duvarda bantla tutturulmus "ORDER PLEASE" sirket afisi. Ikisi de panolarin disinda, sivali duvarin yuzunde (DUVAR_Y).
# Baskilar (afisin illustrasyonu, takvim kartonunun manzarasi) geometri degil RESIM: Tools/Blender/odul_resim.py numpy ile boyar
# (kurye motosikleti, sehir silueti, gunes, marka adi; solma, kat izi, leke), burada kagidin dokusu olur. Kagidin kendisi
# gercek nesne: afis hafif bombeli ve dalgali, kat yerlerinden kirik, sag alt kosesi bantsiz ve one kivrik (bandi duvarda
# kalmis), oteki uc kose yari saydam selobantla tutturulmus; takvim gri karton arkalik + sac zimba seridi (percinli) + yaprak
# destesi (kenarinda sayfa cizgileri, seridin altinda yirtilmis yapraklarin kalintilari) + en ustte sag alt kosesi kalkik gunun yapragi.
# Gunun yapragi render'da BOS: gun sayisini, ayi ve gun adini arayuz BUGUNUN tarihine ve dile gore yazar (tatilse kirmizi;
# Scripts/UI/Arayuz/UiAlbumTakvim.cs). Yapragin yazi alaninin koseleri canli.json > takvim (TAKVIM_KOSE).
# Afis dilden bagimsiz: yalniz oyunun adi, rakam ve simgeler (slogan yok: ceviri gerekmesin).
grup("oda")
TAKVIM_KOSE = []           # gunun yapraginin yazi alani (dunya): sol ust, sag ust, sag alt, sol alt
try:
    import sys as _sys
    for _yol in (os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else None, os.path.join(kok, "Tools", "Blender")):
        if _yol and os.path.isdir(_yol) and _yol not in _sys.path:
            _sys.path.insert(0, _yol)
    import odul_resim
except Exception as _e:
    odul_resim = None
    yaz("UYARI: odul_resim.py ice aktarilamadi (afis ve takvim baskisiz, duz kagit olur):", _e)


def baski_dokusu(ad, boya):
    """odul_resim'deki boyama islevinin sonucu ((boy, en, 4) dizi, ustten asagi) -> Blender resmi (bellekte, paketli). Olmazsa None."""
    if odul_resim is None:
        return None
    try:
        import numpy as np
        dizi = boya()
        h, w = dizi.shape[0], dizi.shape[1]
        img = bpy.data.images.new("odul_baski_" + ad, w, h, alpha=True)
        try:
            img.alpha_mode = 'STRAIGHT'
        except Exception:
            pass
        img.pixels.foreach_set(np.ascontiguousarray(dizi[::-1], dtype=np.float32).ravel())      # Blender: satirlar alttan yukari
        try:
            img.update()
            img.pack()
        except Exception as e:
            yaz("baski dokusu paketlenemedi (bellekteki haliyle kullanilir):", ad, e)
        return img
    except Exception as e:
        yaz("UYARI: baski dokusu uretilemedi (duz kagit):", ad, e)
        return None


def baski_mal(ad, img, kagit='#DDD2B8', arka='#CFC6AE', puruz=0.84):
    """Baskili kagit: on yuzde resim (UV; alfasi kagidin yirtigi), arka yuzde duz kagit; ince lif kabartmasi, hafif ton
    dalgasi, duvara degdigi kenarlarda cok hafif kir (AO). img None ise duz kagit."""
    def kur(nt, b, col):
        v = _koord(nt)
        if img is not None:
            tex = _d(nt, "ShaderNodeTexImage")
            tex.image = img
            for oz, deger in (("extension", 'EXTEND'), ("interpolation", 'Cubic')):
                try:
                    setattr(tex, oz, deger)
                except Exception:
                    pass
            on = tex.outputs["Color"]
            if "Alpha" in b.inputs:
                _bag(nt, tex.outputs["Alpha"], b.inputs["Alpha"])
        else:
            on = _karistir(nt, 0.0, col, col)
        geo = _d(nt, "ShaderNodeNewGeometry")
        renk_s = _karistir(nt, geo.outputs["Backfacing"], on, hx(arka)[:3])
        dalga = _aralik(nt, _gurultu(nt, v, 9.0, 3.0, 0.6), 0.3, 0.7, 0.0, 0.10)
        renk_s = _karistir(nt, dalga, renk_s, (0.55, 0.48, 0.36), 'MULTIPLY')
        _bag(nt, renk_s, b.inputs["Base Color"])
        _kabartma(nt, b, _gurultu(nt, v, 700.0, 3.0, 0.65, 1.0), 0.07, 0.0002)
    m = dokulu(ad, kagit, puruz, kur, 0.3)
    try:
        m.blend_method = 'HASHED'
    except Exception:
        pass
    return m


def kagit_levha(M, w, h, mat, nx, nz, sekil=None, ad="kagit"):
    """M'nin yerelinde, x-z duzleminde duran w x h kagit (merkezi baslangic noktasi; on yuzu -y'ye, kameraya bakar). nx x nz
    kare; UV: u soldan saga, v ALTTAN uste (resim duz durur). sekil(u, v) -> (dx, dy, dz) (m): kagidin bukulmesi (dy < 0: one)."""
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    vs = []
    for j in range(nz + 1):
        v = j / float(nz)
        sira = []
        for i in range(nx + 1):
            u = i / float(nx)
            dx, dy, dz = sekil(u, v) if sekil else (0.0, 0.0, 0.0)
            sira.append((bm.verts.new(M @ Vector(((u - 0.5) * w + dx, dy, (v - 0.5) * h + dz))), u, v))
        vs.append(sira)
    for j in range(nz):
        for i in range(nx):
            kose = (vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i])
            f = bm.faces.new([k[0] for k in kose])
            for lp, k in zip(f.loops, kose):
                lp[uvl].uv = (k[1], k[2])
    return nesne(ad, bm, mat, True)


M_TAKVIM_KARTON = dokulu("takvim_gri_karton", '#8F8873', 0.9, lambda nt, b, col: _kabartma(nt, b, _gurultu(nt, _koord(nt), 420.0, 3.0, 0.6), 0.10, 0.0003), 0.25)


def _yaprak_kur(nt, b, col):
    v = _koord(nt)
    renk_s = _karistir(nt, _aralik(nt, _gurultu(nt, v, 30.0, 3.0, 0.6), 0.3, 0.7, 0.0, 1.0), _ton(col, 0.965), _ton(col, 1.02))
    _bag(nt, renk_s, b.inputs["Base Color"])
    _kabartma(nt, b, _gurultu(nt, v, 600.0, 3.0, 0.6), 0.05, 0.0002)


def _deste_kur(nt, b, col):
    # yapraklarin kenari: destenin kalinligi boyunca (y) sik ince cizgiler; one bakan yuzde gorunmez (orada gunun yapragi var)
    cizgi = _gurultu(nt, _koord(nt, (3.0, 9000.0, 3.0)), 1.0, 2.0, 0.5)
    renk_s = _karistir(nt, _aralik(nt, cizgi, 0.35, 0.65, 0.0, 1.0), _ton(col, 0.74), _ton(col, 1.0))
    _bag(nt, renk_s, b.inputs["Base Color"])
    _kabartma(nt, b, cizgi, 0.25, 0.0003)


M_TAKVIM_YAPRAK = dokulu("takvim_yaprak", '#EEE8D8', 0.82, _yaprak_kur, 0.3)
M_TAKVIM_DESTE = dokulu("takvim_deste", '#E2DAC6', 0.88, _deste_kur, 0.25)
M_TAKVIM_BASKI = baski_mal("takvim_baski", baski_dokusu("takvim", (lambda: odul_resim.takvim(448))), '#E2D9C0')
def _afis_logo():
    """Toon afisi icin temali logo (Resources/UI/AnaMenu/logo_tema.png) -> (h, w, 4) dizi, satirlar USTTEN asagi (odul_resim
    sirasi), 0-1, duz alfa. Yoksa / okunamazsa None (afis_tema yedek harflere duser)."""
    yol = os.path.join(kok, "Resources", "UI", "AnaMenu", "logo_tema.png")
    if not os.path.isfile(yol):
        yaz("UYARI: temali logo yok (afis yedek harflerle):", yol)
        return None
    try:
        import numpy as np
        img = bpy.data.images.load(yol, check_existing=False)
        try:
            try:
                img.alpha_mode = 'STRAIGHT'
            except Exception:
                pass
            w, h = img.size[0], img.size[1]
            n = len(img.pixels) // max(1, w * h)
            a = np.empty(w * h * n, dtype=np.float32)
            img.pixels.foreach_get(a)
            a = a.reshape(h, w, n)[::-1]                                     # Blender alttan yukari -> ustten asagi
            if n == 3:
                a = np.concatenate([a, np.ones((h, w, 1), dtype=np.float32)], axis=2)
            return np.ascontiguousarray(a[:, :, :4])
        finally:
            bpy.data.images.remove(img)
    except Exception as e:
        yaz("UYARI: temali logo okunamadi (afis yedek harflerle):", e)
        return None


# Afis: klasik render eski afis (bayt bayt ayni); toon denemesinde temali afis (odul_resim.afis_tema: logo, gun batimi, scooter'li kurye)
if TOON and odul_resim is not None and hasattr(odul_resim, "afis_tema"):
    M_AFIS_BASKI = baski_mal("afis_baski", baski_dokusu("afis", (lambda: odul_resim.afis_tema(768, _afis_logo()))), '#E6DCC2')
else:
    M_AFIS_BASKI = baski_mal("afis_baski", baski_dokusu("afis", (lambda: odul_resim.afis(640))), '#E6DCC2')
M_SELOBANT2 = malzeme("selobant_saydam", '#E6D9A6', 0.16, 0.0, 0.7, alfa=0.55)
M_PERCIN = metal_mal("takvim_percin", '#B9BCC0', 0.3)

TAKVIM_W, TAKVIM_H = 0.30, 0.46                    # karton arkalik (odul_resim.TAKVIM_ORAN ile ayni oran)
TAKVIM_DESTE = (0.24, 0.235, 0.007)                # yaprak destesi: en, boy, kalinlik (yil sonuna dogru incelmis)


def duvar_takvimi(cx, cz, aci):
    """Yirtmali (gunluk) duvar takvimi: bkz. bolum basi. (cx, cz) kartonun ortasi, aci: civide hafif yamuk durusu."""
    M = _T(cx, DUVAR_Y, cz) @ _R(aci, 'Y')
    W_, H_ = TAKVIM_W, TAKVIM_H
    dw, dh, dk = TAKVIM_DESTE
    rng = random.Random(1712)
    # karton arkalik (3 mm gri karton) ve on yuzundeki baski (manzara, marka seridi)
    parca(M, 0.0, -0.0018, 0.0, W_, 0.003, H_, M_TAKVIM_KARTON, 0.0008, ad="takvim_karton")
    kagit_levha(M @ _T(0.0, -0.0035, 0.0), W_ - 0.0016, H_ - 0.0016, M_TAKVIM_BASKI, 2, 2, ad="takvim_baski")
    # yaprak destesi: marka seridinin hemen altindan baslar
    ust = H_ / 2.0 - 0.205                          # destenin ust kenari (baskidaki seridin alti: 0.660 * W = 0.198)
    yd = -0.0036                                    # destenin arkasi (baskinin onu)
    parca(M, 0.0, yd - dk / 2.0, ust - dh / 2.0, dw, dk, dh, M_TAKVIM_DESTE, 0.0006, ad="takvim_deste")
    # gunun yapragi: destenin onunde, zimba seridinin altindan cikar; sag alt kosesi kalkik, ortasi cok hafif bombeli
    yh = dh - 0.016
    ym = ust - 0.016 - yh / 2.0

    def yaprak(u, v):
        t = max(0.0, 1.0 - math.hypot((1.0 - u) * dw, v * yh) / 0.050)
        return (-0.006 * t * t, -(0.0004 + 0.0009 * math.sin(math.pi * u) * math.sin(math.pi * min(1.0, v * 1.15)) + 0.013 * t * t), 0.006 * t * t)

    kagit_levha(M @ _T(0.0, yd - dk - 0.0002, ym), dw - 0.001, yh, M_TAKVIM_YAPRAK, 16, 16, yaprak, ad="takvim_yaprak")
    # zimba seridi: destenin ustunu sikan galvaniz sac, iki percin
    parca(M, 0.0, yd - dk - 0.0012, ust - 0.010, dw + 0.004, 0.0030, 0.022, M_GALVANIZ, 0.0009, ad="takvim_zimba")
    for sx in (-1.0, 1.0):
        p = M @ Vector((sx * dw * 0.36, 0.0, ust - 0.010))
        silindir(p.x, p.z, 0.0042, DUVAR_Y + yd - dk - 0.0040, 0.0014, M_PERCIN, 0.0006, ad="takvim_percin", parca=16)
    # seridin altinda yirtilmis yapraklarin kalintilari (duzensiz, kisa kagit parcalari)
    x = -dw / 2.0 + 0.004
    while x < dw / 2.0 - 0.012:
        g_ = 0.010 + 0.030 * rng.random()
        g_ = min(g_, dw / 2.0 - 0.004 - x)
        boy = 0.0012 + 0.0050 * rng.random() ** 2
        parca(M @ _T(x + g_ / 2.0, yd - dk - 0.0006 - 0.0004 * rng.random(), ust - 0.021 - boy / 2.0) @ _R((rng.random() - 0.5) * 0.05, 'Y'),
              0.0, 0.0, 0.0, g_, 0.0004, boy, M_TAKVIM_YAPRAK, ad="takvim_kalinti")
        x += g_ + 0.001 + 0.006 * rng.random()
    # aski deligi ve civi (kartonun ust ortasinda)
    c = M @ Vector((0.0, 0.0, H_ / 2.0 - 0.016))
    silindir(c.x, c.z, 0.0062, DUVAR_Y - 0.0040, 0.0004, M_PERCIN, ad="takvim_kus_gozu", parca=20)
    silindir(c.x, c.z, 0.0040, DUVAR_Y - 0.0043, 0.0004, M_DELIK, ad="takvim_delik", parca=16)
    silindir(c.x, c.z + 0.0012, 0.0034, DUVAR_Y - 0.0105, 0.0014, M_VIDA, 0.0005, ad="takvim_civi_bas", parca=14)
    cubuk((c.x, DUVAR_Y - 0.0095, c.z + 0.0012), (c.x, DUVAR_Y + 0.004, c.z + 0.0030), 0.0013, M_VIDA, ad="takvim_civi", parca=8)
    # arayuzun yazi alani: yapragin duz kalan kismi (zimbanin ve kalintilarin altindan alt kenarin biraz ustune)
    yy = yd - dk - 0.0010
    x0, x1 = -dw / 2.0 + 0.010, dw / 2.0 - 0.010
    z1, z0 = ust - 0.031, ust - dh + 0.008
    del TAKVIM_KOSE[:]
    for px_, pz_ in ((x0, z1), (x1, z1), (x1, z0), (x0, z0)):
        TAKVIM_KOSE.append(M @ Vector((px_, yy, pz_)))


def duvar_afisi(cx, cz, aci):
    """Sirket afisi (A2 dik: 42 x 59,4 cm): bkz. bolum basi. (cx, cz) kagidin ortasi, aci: hafif yamuk asili."""
    M = _T(cx, DUVAR_Y, cz) @ _R(aci, 'Y')
    w, h = 0.42, 0.594

    def bukum(u, v):
        # duvardan uzaklik: koseler bantla duvarda, ortasi hafif bombeli; uzun dalgalar; kat yerlerinde ince sirt
        y = 0.0009 + 0.0042 * (max(0.0, math.sin(math.pi * u)) ** 0.7) * (max(0.0, math.sin(math.pi * v)) ** 0.7)
        y += 0.0011 * math.sin(2.0 * math.pi * (1.25 * u + 0.35 * v) + 0.6) * math.sin(math.pi * v)
        y += 0.0014 * math.exp(-((u - 0.5) / 0.018) ** 2) + 0.0012 * math.exp(-((v - 0.5) / 0.013) ** 2)
        # sag alt kose bantsiz: one ve iceri kivrik
        t = max(0.0, 1.0 - math.hypot((1.0 - u) * w, v * h) / 0.115)
        t2 = t * t * (3.0 - 2.0 * t)
        # sol alt kenar da hafif kalkik (alt kenar ortasinda bant yok)
        alt = max(0.0, 1.0 - v / 0.16) ** 2 * math.sin(math.pi * min(1.0, u * 1.1)) * 0.0035
        return (-0.016 * t2 * t, -(y + alt + 0.034 * t2 * t), 0.020 * t2 * t)

    kagit_levha(M, w, h, M_AFIS_BASKI, 40, 56, bukum, ad="afis")
    # selobantlar: ust iki kose ve sol alt kose kagidin ustunde (capraz); sag alttaki bant kagidi birakmis, duvarda kalmis
    by = 0.0017
    for u_, w_, a in ((-w / 2.0 + 0.012, h / 2.0 - 0.012, 0.80), (w / 2.0 - 0.012, h / 2.0 - 0.012, -0.76), (-w / 2.0 + 0.012, -h / 2.0 + 0.014, -0.72)):
        parca(M @ _T(u_, -by, w_) @ _R(a, 'Y'), 0.0, 0.0, 0.0, 0.074, 0.0003, 0.023, M_SELOBANT2, ad="afis_selobant")
    parca(M @ _T(w / 2.0 - 0.004, -0.0022, -h / 2.0 + 0.004) @ _R(0.92, 'Y') @ _R(0.10, 'X'), 0.0, 0.0, 0.0, 0.070, 0.0003, 0.023, M_SELOBANT2,
          ad="afis_selobant_bos")
    # ust kenarin ortasinda eski bir bant izi daha (kagit bir kez dusmus, yeniden yapistirilmis)
    parca(M @ _T(0.015, -by - 0.0006, h / 2.0 - 0.004) @ _R(0.06, 'Y'), 0.0, 0.0, 0.0, 0.058, 0.0003, 0.021, M_SELOBANT2, ad="afis_selobant")


duvar_takvimi(SOL + 0.88, 0.30, 0.03)
duvar_afisi(X(DW) + 0.55, 0.37, -0.035)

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

# ------------------------------------------------------------------ ust kisim: sahnenin parcasi olan baslik esyalari (u382-u384)
# Odul duvari ekraninin ust kismi (baslik, Geri, aciklama) duz arayuz resmi degil, DUVARDAKI GERCEK NESNELER.
# u382: ceviz + pirinc onur levhasi ve zincirli pirinc Geri plakasi (pirinc los duvarda donuk, kazima yazi okunmuyordu).
# u383: hepsi krem karton kargo etiketi (net ve sahneye oturdu; ama oyuncu: "baslik ve Geri ODULLE alakali olmali": kargo
#       etiketi kurye dunyasinin, odul duvarinin degil). "?" etiketi ve acilmis hali begenildi: AYNEN kaldi.
# u384: baslik ve Geri sahnedeki ODUL ailesinden, ayni yapim ve ayni malzemelerle:
#  baslik belgesi - en soldaki panonun solunda, takvimin ustunde duvara asili CERCEVELI BELGE (panodaki belgelerin yatay esi):
#                 ayni gonyeli ceviz cerceve profili (CER_PROFIL, altin boncuklu), krem paspartu, lifli krem kagit; kagitta
#                 altin murekkep ince cerceve cizgisi ve sagda belgelerdeki MUHUR (tirtikli altin folyo rozet, kirmizi mum
#                 madalyon, altin yildiz, iki kirmizi kurdele kuyrugu). Cam yok (yansima yazinin ustune dusmesin). Yazi alani
#                 BOS: "Odul duvari" ve alt satiri arayuz murekkeple yazar (canli.json > ust > levhaYazi). Kagit yaygin
#                 (diffuse): los duvarda da acik ve okunur (u383'te kanitlandi).
#  Geri (u384)  - [USTK["geri_stil"] = "madalya"; u385'te yerini acil cikis tabelasi aldi, kodu duruyor: ustk_geri_madalya]
#                 belgenin altinda civiye asili kucuk ALTIN MADALYA: panodaki madalyanin yesil-sari grogren kurdelesi
#                 (KURDELE['grafik'] renkleri), atlama halkasi, torna profilli saten altin madalya; yuzunde ayna cilali kabartma
#                 SOLA OK (dilden bagimsiz; yazi yok: arayuz ipucu "Geri don (Esc)"). Altin los duvarda donmasin diye YALNIZ
#                 metal parcalara (madalya, cercevenin boncugu, muhurun folyosu) bagli kucuk bir spot hep yanar (ust_metal_isik).
#  "?" etiketi  - civiye sicimle asili kucuk dik kargo etiketi, ustunde basili "?" (u383 ile ayni): aciklamayi acar. Aciklama AYNI
#                 etiketin one gelmis hali (grup "ust_kart": ust_kart.png; dik, kusgozlu, sicimli, kagidi bukulmus; kusgozunun
#                 altinda kirmizi cift cizgi, altinda yazi alani: kartYazi; sahnenin isiklariyla, saydam zeminde, golgesiz).
#                 u389: ustunde "?" YOK (AYAR["ust_kart_soru"] = 0): arayuz onu "?"ye tiklayinca ekranin ortasinda, odakta
#                 acar (UiAlbumYardimOdak.cs); acilan metnin ustunde soru isareti istenmedi. 1 yapinca u383'teki "?" geri gelir.
# u385: oyuncu madalyayi (ve odul rozeti / yildiz / mini kupa / krem hap seceneklerini) istemedi: "geri donmeyle alakali ama
#       sahneyle uyumlu bir sey olmasi sart". Geri = garajlarda gercekten bulunan, duvara monte, ICI AYDINLATMALI kucuk yesil
#       ACIL CIKIS TABELASI (USTK["geri_stil"] = "cikis"; ustk_geri_cikis):
#  Geri (u385)  - belgenin altinda, madalyanin yerinde (takvimin ustu). Yatay isikli kutu (44 x 14,4 x 4,6 cm): hafif sararmis
#                 beyaz plastik kasa (ince taneli), onunde 13 mm cerceve (iki yaninda vida), cercevenin icinde 2,5 mm gomuk
#                 DIFUZOR: yesil zemin, solda beyaz SOLA OK, yaninda kapi ve kapiya kosan adam (ISO 7010; ana menudeki "Cikis"
#                 simgesinin dili), sag yarisi BOS: "Geri" yazisini arayuz dile gore yazar (canli.json > ust > geriYazi).
#                 Difuzorun resmi odul_resim.cikis_tabela (numpy: icten aydinlanma kenarlara dogru hafifce duser, LED
#                 seridinin cok hafif sicak noktalari); ISIMAYA bagli (toon gecisinde 'isik yayan' sinifi: kademe uygulanmaz,
#                 kendi renginde kalir). Kasanin solundan cikan ince beyaz kablo, isik anahtarina inen galvaniz borunun
#                 ustundeki kucuk plastik buata gider (elektrikli tabela). Duvara yesil HALE: kasanin hemen onunde, duvara
#                 bakan, yalniz duvara / odaya bagli kucuk yesil alan isigi (kasa ortasini golgeler: isik yalniz kenarlardan
#                 sizar; cfg.json > cikis_hale).
#                 Uc hal ayni yerde uc yuz nesnesi (USTK_CIKIS; her cizimde yalniz biri gorunur):
#                   yanik  - ust.png, ust_isik.png (hep yanar: los duvarda da; arayuz oda karanlikken yuzu karartmanin ustunde tutar)
#                   parlak - ust_parlak.png (ustune gelince: daha parlak yuz + guclu hale; spot YOK)
#                   sonuk  - ust_sonuk.png (isima kesik: koyu yesil plastik, hale yok): ust.png'den FARKI; arayuz 6-14 sn'de
#                            bir kisa bir kirpisma dizisinde bu katmani acar (arizali tabela)
# sahne.png'ye GIRMEZLER (grup "ust": yalniz render_ust'te gorunur): sahne, isik katmanlari ve oduller yeniden cizilmez.
# Sahnenin kucuk bir dikdortgeni (canli.json > ust > yama) nesnelerle birlikte yeniden cizilir ve yama olarak yazilir:
#  ust.png        - lambalar sonukken (sahne.png ile ayni kosul); alfa = nesneler + duvara dusen golgeleri (kenari yumusak)
#  ust_isik.png   - en yakin sayfa lambasi (ust > lamba) yanarken ayni dikdortgen, AYNI alfa (arayuz lambanin seviyesiyle acar)
#  ust_parlak.png - Geri tabelasi 'parlak' halindeyken ve "?" etiketine dar bir spot vururken ust.png'den FARKI (ustune gelince)
#  ust_sonuk.png  - Geri tabelasinin isigi kesikken ust.png'den FARKI (yalniz tabelanin cevresi; kirpisma)
# Yerler duvar pikseli (tablodaki birim; duvar duzleminin disina, sola tasar: x < 0), USTK'de.
USTK = dict(
    levha=(-352.0, -14.0, 340.0, 134.0),     # baslik belgesinin cercevesi (dis kenar): x, y, g, h (duvar pikseli)
    geri_stil="cikis",                       # Geri nesnesi: "cikis" = acil cikis tabelasi (u385), "madalya" = oklu altin madalya (u384)
    cikis=(-352.0, 142.0, 220.0, 72.0),      # acil cikis tabelasinin kasasi: x, y, g, h (duvar pikseli; 44 x 14,4 cm; belgenin sol kenarina hizali)
    geri=(-262.0, 133.0, 0.075, 0.034, 0.085),   # Geri madalyasi: civi (x, y; duvar pikseli), madalya yaricapi, kurdele yari eni ve boyu (m)
    kanca=-62.0,                             # "?" etiketinin civisi (x; baslik etiketinin alt kenarinin hemen altinda)
    etiket=(38.0, 66.0, 20.0),               # "?" etiketi: en, boy, sicimin boyu (duvar pikseli)
    etiket_aci=5.0,                          # "?" etiketi civinin etrafinda bu kadar yamuk asili (derece)
    kart=(352.0, 470.0, 0.62, 0.80),         # one gelmis "?" etiketi: ortasi (duvar pikseli), eni ve boyu (m)
)
USTK_BELGE_YB = DUVAR_Y - 0.0006  # baslik belgesinin cercevesinin arkasi (duvara dayali)
USTK_BASLIK_Y = USTK_BELGE_YB - 0.0051   # belgenin kagidinin yuzu (panodaki belgelerle ayni derinlik)
USTK_BELGE_PAS = 0.012            # paspartunun gorunen eni (panodakilerden dar: yazi alani genis kalsin)
USTK_GERI_Y = DUVAR_Y - 0.0079    # Geri madalyasinin alan yuzu (kurdelenin onu)
USTK_ETIKET_Y = DUVAR_Y - 0.006   # "?" etiketinin on yuzu
USTK_KART_Y = -0.08               # one gelmis etiketin on yuzu (panolarin onunde)
USTK_CIKIS_D = 0.046              # acil cikis tabelasinin duvardan cikintisi (cercevenin on yuzu)
USTK_CIKIS_CER = 0.013            # ... cercevenin eni (kasanin kenarindan difuzore)
USTK_CIKIS_Y = DUVAR_Y - USTK_CIKIS_D + 0.0025   # ... difuzorun (isikli yuzun) duzlemi: cercevenin 2,5 mm icinde
USTK_CIKIS_YAZI = tuple(getattr(odul_resim, "CIKIS_YAZI", None) or (0.535, 0.16, 0.965, 0.84))   # yuzde "Geri" alani (kesir; y ustten)
USTK_CIKIS_VAR = USTK.get("geri_stil") == "cikis"
USTK_KART_SORU = float(AYAR.get("ust_kart_soru", 0.0)) > 0.0   # iri etikette "?" baskisi (u389: varsayilan yok)


def ustk_cikis_buat(o=None):
    """Tabelanin kablosunun gittigi buat: isik anahtarina inen borunun ustunde (x0, z0, x1, z1). Borunun kelepcesine binmez."""
    g = (o or ustk_olcu())["geri"]
    bz = (g[1] + g[3]) / 2 - 0.070
    if abs(bz - (BORU_Z - 0.45)) < 0.055:
        bz = BORU_Z - 0.45 - 0.075
    return (ANAHTAR_X - 0.0275, bz - 0.0275, ANAHTAR_X + 0.0275, bz + 0.0275)


def ustk_olcu():
    """Ust kisim nesnelerinin dunya olculeri (saf hesap; bpy yok): her biri (x0, z0, x1, z1, y) = sol, alt, sag, ust, on yuz."""
    lx, ly, lg, lh = USTK["levha"]
    bx0, bx1, bz1, bz0 = X(lx), X(lx + lg), Z(ly), Z(ly + lh)
    gx, gy, gR, gw, gl = USTK["geri"]
    gcx, gnz = X(gx), Z(gy)
    guc = gnz - gl                       # kurdelenin V ucu
    gmz = guc - 0.004 - gR               # madalyanin ortasi
    w0 = CER_IC + USTK_BELGE_PAS + 0.0015          # cercevenin dis kenarindan kagit penceresine
    wx0, wz0, wx1, wz1 = bx0 + w0, bz0 + w0, bx1 - w0, bz1 - w0
    mR = 0.036                           # muhurun yaricapi
    msx, msz = wx1 - 0.058, (wz0 + wz1) / 2 + 0.024
    ew, eh, ip = [v * S for v in USTK["etiket"]]
    hx, hz = X(USTK["kanca"]), bz0 - 0.014
    ez1 = hz - ip
    kx, ky, kw, kh = USTK["kart"]
    kcx, kcz = X(kx), Z(ky)
    kx0, kz0, kx1, kz1 = kcx - kw / 2, kcz - kh / 2, kcx + kw / 2, kcz + kh / 2
    geri_kutu = (gcx - gR, gmz - gR, gcx + gR, gnz + 0.009, USTK_GERI_Y)
    ek = {}
    if USTK_CIKIS_VAR:
        tx, ty, tg, th = USTK["cikis"]
        tx0, tx1, tz1, tz0 = X(tx), X(tx + tg), Z(ty), Z(ty + th)
        c = USTK_CIKIS_CER
        fx0, fz0, fx1, fz1 = tx0 + c, tz0 + c, tx1 - c, tz1 - c
        yx0, yy0, yx1, yy1 = USTK_CIKIS_YAZI
        fw, fh = fx1 - fx0, fz1 - fz0
        geri_kutu = (tx0, tz0, tx1, tz1, DUVAR_Y - USTK_CIKIS_D)
        ek = dict(geri_isik=(fx0, fz0, fx1, fz1, USTK_CIKIS_Y),
                  geri_yazi=(fx0 + yx0 * fw, fz1 - yy1 * fh, fx0 + yx1 * fw, fz1 - yy0 * fh, USTK_CIKIS_Y))
    return dict(
        **ek,
        kaide=(bx0, bz0, bx1, bz1, USTK_BELGE_YB),
        levha=(bx0, bz0, bx1, bz1, USTK_BASLIK_Y),
        pencere=(wx0, wz0, wx1, wz1, USTK_BASLIK_Y),
        muhur=(msx, msz, mR),
        levha_yazi=(wx0 + 0.022, wz0 + 0.020, msx - mR - 0.016, wz1 - 0.020, USTK_BASLIK_Y),
        geri=geri_kutu,
        geri_m=(gcx, gmz, gR, gnz, guc, gw),
        kanca=(hx, hz),
        etiket=(hx - ew / 2, ez1 - eh, hx + ew / 2, ez1, USTK_ETIKET_Y),
        kart=(kx0, kz0, kx1, kz1, USTK_KART_Y),
        kart_yazi=(kx0 + 0.060, kz0 + 0.060, kx1 - 0.060, kz1 - (0.325 if USTK_KART_SORU else 0.210), USTK_KART_Y),
    )


def ustk_donmus_kutu(k, mx, mz, aci):
    """(x0, z0, x1, z1, y) dikdortgeninin (mx, mz) etrafinda aci (radyan; saat yonunun tersine) donmus halini kapsayan kutu."""
    ca, sa = math.cos(aci), math.sin(aci)
    xs, zs = [], []
    for x, z in ((k[0], k[1]), (k[2], k[1]), (k[2], k[3]), (k[0], k[3])):
        dx, dz = x - mx, z - mz
        xs.append(mx + dx * ca - dz * sa)
        zs.append(mz + dx * sa + dz * ca)
    return (min(xs), min(zs), max(xs), max(zs), k[4])


def ustk_etiket_kutu(o=None):
    """Yamuk asili "?" etiketini kapsayan kutu (dunya)."""
    o = o or ustk_olcu()
    # _y_donme(+aci) kameradan bakinca saat yonunde dondurur (x-z duzleminde -aci)
    return ustk_donmus_kutu(o["etiket"], o["kanca"][0], o["kanca"][1], -math.radians(float(USTK["etiket_aci"])))


def ustk_yama_dunya(o=None):
    """Yamanin dunya dikdortgeni (x0, z0, x1, z1): uc nesne + duvara dusen golgelerinin payi."""
    o = o or ustk_olcu()
    e = ustk_etiket_kutu(o)
    # pay genis: toon'da kirpinti tabana gomulup tam kare yeniden kademelenir; kirpintinin kenari nesnelerden uzak dursun
    sol = o["kaide"][0] - 0.10
    alt = min(o["geri"][1], e[1]) - 0.10
    if USTK_CIKIS_VAR:                    # tabelanin buati (borunun ustunde) ve halesi de yamanin icinde
        b = ustk_cikis_buat(o)
        sol, alt = min(sol, b[0] - 0.06), min(alt, b[1] - 0.06)
    return (sol, alt, max(o["kaide"][2], e[2]) + 0.06, o["kaide"][3] + 0.10)


M_USTK_KAGIT = kagit_mal("ustk_etiket", '#E6D3A3')
M_USTK_TAKVIYE = malzeme("ustk_etiket_takviye", '#B5683F', 0.85)
M_USTK_BASKI = malzeme("ustk_etiket_baski", '#A3352B', 0.8)
M_USTK_SICIM = malzeme("ustk_sicim", '#B9A27C', 0.92)


def ustk_kusgozu(x, z, y_on, r, pirinc=False):
    """Kusgozu: kizil-kahve karton takviye halkasi ve koyu delik (y_on: kagidin on yuzu). pirinc: ortasinda pirinc halka (iri etiket)."""
    silindir(x, z, r, y_on - 0.0002, 0.0002, M_USTK_TAKVIYE, ad="ustk_takviye", parca=32)
    silindir(x, z, r * 0.37, y_on - 0.0003, 0.0001, M_DELIK, ad="ustk_delik", parca=24)
    if pirinc:
        simit(x, y_on - 0.0003 - r * 0.09, z, r * 0.40, r * 0.10, M_PIRINC_CILA, 'Y', 40, 12, ad="ustk_kusgozu")


def ustk_civi(x, z, y_kagit, r=0.0058):
    """Duvara cakili yuvarlak bombeli basli civi (basi kagidin / sicimin onunde)."""
    torna_y([(0.0, 0.42 * r), (0.55 * r, 0.40 * r), (0.85 * r, 0.30 * r), (r, 0.14 * r), (r, 0.0), (0.0, 0.0)], x, z, y_kagit, M_CIVI, 28,
            ad="ustk_civi")
    cubuk((x, y_kagit, z), (x, DUVAR_Y + 0.004, z - 0.002), r * 0.3, M_CIVI, ad="ustk_civi_govde")


def ustk_kart_bukum(u, v, w, h):
    """One gelmis etiketin kagidinin kameradan uzaga (>= 0) bukulmesi (m): genis dalga, ortasinda yatay bir kat izi, sag alt
    kosesi belirgin, sol alt kosesi hafif geriye kivrik. Duz levha tek kademe (duz kagit) kaliyordu; egimler toon'da isik
    kademesi / golge verir. Hep >= 0: ustundeki duz baski ("?", cizgi, kusgozu) kagidin ONUNDE kalir (golge dusurmezler)."""
    b = 0.010 * (0.5 + 0.5 * math.sin(2.0 * math.pi * (0.35 * u + 0.8 * v) + 0.8))
    b += 0.007 * math.exp(-((v - 0.47) / 0.022) ** 2)
    d1 = max(0.0, 1.0 - math.hypot((1.0 - u) * w, v * h) / 0.17)
    d2 = max(0.0, 1.0 - math.hypot(u * w, v * h) / 0.10)
    return b + 0.038 * d1 * d1 + 0.015 * d2 * d2


def ustk_kart_dugum(x0, z0, x1, z1, c, i, j, nx, nz):
    """Izgaranin (i, j) dugumu: (x, z, u, v). Ust iki kose c kadar kesik: kesimin disinda kalan dugum kesim cizgisine iner."""
    u, v = i / float(nx), j / float(nz)
    x, z = x0 + u * (x1 - x0), z0 + v * (z1 - z0)
    z = min(z, z1 - c + min(x - x0, x1 - x))
    return x, z, u, (z - z0) / (z1 - z0)


def ustk_kart_kagit(x0, z0, x1, z1, y_on, c, nx=48, nz=62):
    """One gelmis etiketin kagidi: ust iki kosesi c kadar kesik, ustk_kart_bukum kadar bukulmus izgara (tek yuz, kameraya bakar).
    Alani kalmayan yuzler atilir."""
    w, h = x1 - x0, z1 - z0
    bm = bmesh.new()
    vs = []
    for j in range(nz + 1):
        sira = []
        for i in range(nx + 1):
            x, z, u, v = ustk_kart_dugum(x0, z0, x1, z1, c, i, j, nx, nz)
            sira.append(bm.verts.new((x, y_on + ustk_kart_bukum(u, v, w, h), z)))
        vs.append(sira)
    for j in range(nz):
        for i in range(nx):
            kose = []
            for vv in (vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]):
                if all((vv.co - k.co).length > 1e-6 for k in kose):
                    kose.append(vv)
            if len(kose) < 3:
                continue
            try:
                f = bm.faces.new(kose)
                if f.calc_area() < 1e-10:
                    bm.faces.remove(f)
            except ValueError:
                pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    o = nesne("ustk_kart", bm, M_USTK_KAGIT, True)
    try:
        me = o.data                      # yuz kameraya (-y) baksin
        if sum(p.normal.y for p in me.polygons) > 0.0:
            me.flip_normals()
    except Exception:
        pass
    return o


def ustk_cerceve(x0, z0, x1, z1, y_on, paylar):
    """Basili cift cizgi cerceve (kirmizi baski murekkebi): (x0..z1) yazi alaninin cevresinde, paylar = ((pay, kalinlik), ...)."""
    out = []
    for pay_, kal_ in paylar:
        out.append(halka_prizma(dik_halka(x0 - pay_, z0 - pay_, x1 + pay_, z1 + pay_),
                                dik_halka(x0 - pay_ + kal_, z0 - pay_ + kal_, x1 + pay_ - kal_, z1 + pay_ - kal_),
                                y_on - 0.00006, 0.00006, M_USTK_BASKI, ad="ustk_cerceve"))
    return out


USTK_METAL = []      # yalniz metal dolgu spotunun aydinlattigi parcalar (madalya, cerceve, muhurun folyosu)
USTK_CIKIS = {}      # acil cikis tabelasinin uc hali: 'yanik' / 'parlak' / 'sonuk' -> yuz nesnesi (her cizimde yalniz biri gorunur)


def _cikis_kasa_kur(nt, b, col):
    # eski beyaz plastik: cok hafif sararma dalgasi ve ince puruz (enjeksiyon kalibinin tanesi)
    v = _koord(nt)
    renk_s = _karistir(nt, _aralik(nt, _gurultu(nt, v, 14.0, 3.0, 0.6), 0.3, 0.7, 0.0, 1.0), _ton(col, 0.93), _ton(col, 1.02))
    _bag(nt, renk_s, b.inputs["Base Color"])
    _kabartma(nt, b, _gurultu(nt, v, 1400.0, 2.0, 0.6), 0.05, 0.0001)
    girdi(b, ("Coat Weight", "Clearcoat"), 0.25)
    girdi(b, ("Coat Roughness", "Clearcoat Roughness"), 0.30)


def cikis_yuz_mal(ad, hal, guc):
    """Tabelanin difuzoru: temel renk 'sonuk' resmi (isik kesikken gorunen koyu yesil plastik), isima 'hal' resmi (guc > 0 ise).
    Resimler odul_resim.cikis_tabela; uretilemezse duz renk (isimali duz yesil)."""
    taban = baski_dokusu("cikis_sonuk", (lambda: odul_resim.cikis_tabela(1104, "sonuk")))
    isik = baski_dokusu("cikis_" + hal, (lambda: odul_resim.cikis_tabela(1104, hal))) if guc > 0.0 else None
    if taban is None or (guc > 0.0 and isik is None):
        yaz("UYARI: acil cikis tabelasinin resmi yok (duz yesil yuz):", ad)
        return malzeme("cikis_duz_" + ad, '#124A2F', 0.35, isik=guc, isik_renk=('#40E68F' if hal == "parlak" else '#1BBB69'))

    def doku(nt, img):
        tex = _d(nt, "ShaderNodeTexImage")
        tex.image = img
        for oz, deger in (("extension", 'EXTEND'), ("interpolation", 'Cubic')):
            try:
                setattr(tex, oz, deger)
            except Exception:
                pass
        return tex.outputs["Color"]

    def kur(nt, b, col):
        _bag(nt, doku(nt, taban), b.inputs["Base Color"])
        if isik is not None:
            em = b.inputs.get("Emission Color") or b.inputs.get("Emission")
            if em is None or not _bag(nt, doku(nt, isik), em):
                raise RuntimeError("isima girisi yok")
            girdi(b, ("Emission Strength",), guc)
        girdi(b, ("Coat Weight", "Clearcoat"), 0.15)

    return dokulu(ad, '#124A2F', 0.38, kur, 0.4)


def ustk_geri_cikis(o):
    """Geri = duvara monte, ici aydinlatmali acil cikis tabelasi (bkz. bolum basi, u385). Grup "ust"."""
    D = DUVAR_Y
    x0, z0, x1, z1, y_on = o["geri"]
    fx0, fz0, fx1, fz1, yf = o["geri_isik"]
    zc = (z0 + z1) / 2
    m_kasa = dokulu("cikis_kasa", '#E9E6DC', 0.42, _cikis_kasa_kur, 0.5)
    m_kablo = malzeme("cikis_kablo", '#E6E3DA', 0.5)
    # kasa: duvardan cerceveye kadar govde (kenarlari yuvarlak), onunde cerceve (ic kenari pahli), cercevenin icinde gomuk difuzor
    kutu(x0 + 0.0015, z0 + 0.0015, x1 - 0.0015, z1 - 0.0015, y_on + 0.0055, D - y_on - 0.0055, m_kasa, 0.004, ad="ustk_cikis_kasa", parca=4)
    halka_prizma(yuvarlak_dikdortgen(x0, z0, x1, z1, 0.006, 6), yuvarlak_dikdortgen(fx0, fz0, fx1, fz1, 0.0025, 6),
                 y_on, 0.0062, m_kasa, 0.0012, ad="ustk_cikis_cerceve")
    # difuzorun arkasi (cercevenin ic kenarindan isik kacmasin) ve uc hal: ayni yerde uc yuz
    kutu(fx0 - 0.001, fz0 - 0.001, fx1 + 0.001, fz1 + 0.001, yf + 0.0004, 0.002, malzeme("cikis_arka", '#0C2A1C', 0.6), ad="ustk_cikis_arka")
    guc = float(AYAR["cikis_isik_toon"] if TOON else AYAR["cikis_isik"])
    M = _T((fx0 + fx1) / 2, yf, (fz0 + fz1) / 2)
    for hal, g_ in (("yanik", guc), ("parlak", guc * (1.0 if TOON else 1.35)), ("sonuk", 0.0)):
        yuz = kagit_levha(M, fx1 - fx0, fz1 - fz0, cikis_yuz_mal("cikis_yuz_" + hal, hal, g_), 1, 1, ad="ustk_cikis_yuz_" + hal)
        golgesiz(yuz)
        try:
            # isikli yuz sahneyi kendisi aydinlatmaz (one bakar: duvara isigi zaten dusmez; kasanin ic kenarinda gurultu olmasin):
            # duvardaki hale ayri alan isigi (_ustk_cikis_hale)
            yuz.visible_diffuse = False
        except Exception:
            pass
        USTK_CIKIS[hal] = yuz
    # cercevenin iki yaninda kucuk vidalar
    for vx in (x0 + USTK_CIKIS_CER * 0.5, x1 - USTK_CIKIS_CER * 0.5):
        silindir(vx, zc, 0.0026, y_on - 0.0005, 0.0006, M_VIDA, ad="ustk_cikis_vida", parca=16)
    # kablo: kasanin sol yanindan, hafif sarkarak borunun ustundeki buata
    bx0, bz0, bx1, bz1 = ustk_cikis_buat(o)
    kutu(bx0, bz0, bx1, bz1, BORU_Y - 0.016, D - BORU_Y + 0.016, M_PLASTIK, 0.005, ad="ustk_cikis_buat", parca=3)
    silindir((bx0 + bx1) / 2, (bz0 + bz1) / 2, 0.0025, BORU_Y - 0.0165, 0.0006, M_VIDA, ad="ustk_cikis_buat_vida", parca=12)
    zk, bzc = z0 + 0.30 * (z1 - z0), (bz0 + bz1) / 2
    yol = [(x0 + 0.003, D - 0.018, zk), (x0 - 0.012, D - 0.007, zk - 0.004), ((x0 + bx1) / 2, D - 0.0045, (zk + bzc) / 2 - 0.006),
           (bx1 + 0.010, D - 0.007, bzc + 0.004), (bx1 - 0.003, D - 0.018, bzc + 0.003)]
    for p0, p1 in zip(yol, yol[1:]):
        cubuk(p0, p1, 0.0030, m_kablo, ad="ustk_cikis_kablo", parca=10)
    for p_ in yol[1:-1]:
        kure(p_[0], p_[1], p_[2], 0.0030, m_kablo, ad="ustk_cikis_kablo_ek")
    # kablo kroseleri (duvara civili plastik klips)
    px_, py_, pz_ = yol[2]
    kutu(px_ - 0.0045, pz_ - 0.0050, px_ + 0.0045, pz_ + 0.0050, D - 0.0085, 0.0085, M_PLASTIK_A, 0.0015, ad="ustk_cikis_krose")


def ustk_geri_madalya(o):
    """u384'un Geri nesnesi (USTK["geri_stil"] = "madalya"): civiye asili yesil-sari kurdeleli, kabartma sola oklu altin madalya."""
    gcx, gmz, gR, gnz, guc, gw = o["geri_m"]
    ny = DUVAR_Y - 0.005
    ustk_civi(gcx, gnz, DUVAR_Y - 0.0098, 0.0072)
    kurdele_serit(gcx, gw, guc + 0.014 * (gw / 0.06), guc, ny, gnz, kurdele_mal("ustk_kurdele", KURDELE['grafik'][0], KURDELE['grafik'][1]),
                  ad="ustk_kurdele")
    m0 = len(GRUP["ust"])
    ybm = DUVAR_Y - 0.0045
    simit(gcx, DUVAR_Y - 0.0085, guc + 0.002, 0.0052, 0.0012, M_MADALYA_ALTIN_P, eksen='X', ad="ustk_atlama_halkasi")
    simit(gcx, ybm - 0.0033, gmz + gR + 0.004, 0.0056, 0.0017, M_MADALYA_ALTIN_P, eksen='Y', ad="ustk_kulp")
    prof = [(0.0, 0.0034), (0.70, 0.0034), (0.79, 0.0034), (0.83, 0.0056), (0.86, 0.0063), (0.90, 0.0066), (0.94, 0.0063),
            (0.975, 0.0055), (1.0, 0.0042), (1.0, 0.0012), (0.985, 0.0), (0.0, 0.0)]
    torna_y([(rr * gR, hh) for rr, hh in prof], gcx, gmz, ybm, M_MADALYA_ALTIN, 128, ad="ustk_madalya")
    yf = ybm - 0.0034
    torna_y([(0.885 * gR, 0.0066), (0.905 * gR, 0.00675), (0.940 * gR, 0.00665), (0.965 * gR, 0.0060), (0.972 * gR, 0.0056)], gcx, gmz, ybm,
            M_MADALYA_ALTIN_P, 128, ad="ustk_madalya_bant")
    for k in range(44):
        a = 2 * math.pi * k / 44
        kure(gcx + 0.755 * gR * math.cos(a), yf, gmz + 0.755 * gR * math.sin(a), 0.020 * gR, M_MADALYA_ALTIN_P, (1, 0.55, 1), ad="ustk_boncuk")
    # yuzunde kalin, kenarlari yuvarlak (yastik profilli) kabartma SOLA OK: ayna cilali
    prizma(serit([(gcx + 0.46 * gR, gmz), (gcx - 0.56 * gR, gmz)], 0.26 * gR, (0.50 * gR, 0.78 * gR)), yf - 0.0030, 0.0030,
           M_MADALYA_ALTIN_P, 0.0011, ad="ustk_madalya_ok", parca=4)
    USTK_METAL.extend(GRUP["ust"][m0:])
    try:
        bpy.context.view_layer.update()
    except Exception:
        pass
    _don(GRUP["ust"][m0:], _y_donme(gcx, guc + 0.002, math.radians(-1.0)))


def ustk_muhur(sx, sz, Rm, yp):
    """Belgelerdeki muhur (belge_icerik'teki ile ayni kurulus): arkada iki kirmizi kurdele kuyrugu (V kesik uclu), ust uste iki
    tirtikli altin folyo rozet, ortada kirmizi mum madalyon, boncuk dizisi, ustunde altin yildiz. yp: kagidin yuzu."""
    kmat = M_MUHUR_K[0]
    for s_ in (-1, 1):
        dx, dz = math.sin(math.radians(s_ * 24.0)), -math.cos(math.radians(24.0))
        px_, pz_ = -dz, dx
        wd, L = 0.42 * Rm, 1.60 * Rm

        def P(u, v):
            return (sx + px_ * u + dx * v, sz + pz_ * u + dz * v)

        prizma([P(-wd / 2, 0.0), P(wd / 2, 0.0), P(wd / 2, L), P(0.0, L - 0.32 * wd), P(-wd / 2, L)], yp - 0.0003, 0.0003, kmat, 0.0001,
               ad="ustk_muhur_kurdele")
        prizma([P(-0.05 * wd, 0.0), P(0.05 * wd, 0.0), P(0.05 * wd, L - 0.30 * wd), P(-0.05 * wd, L - 0.30 * wd)], yp - 0.00036, 0.00006,
               M_ALTIN_MUREKKEP, ad="ustk_muhur_kurdele_cizgi")
    prizma(yildiz_pts(sx, sz, Rm, 0.90 * Rm, 44), yp - 0.0004, 0.0004, M_FOLYO, 0.00015, ad="ustk_muhur_folyo", parca=2)
    ust_rozet = yildiz_pts(0.0, 0.0, 0.94 * Rm, 0.86 * Rm, 44)
    ca_, sa_ = math.cos(math.pi / 44.0), math.sin(math.pi / 44.0)
    prizma([(sx + u * ca_ - v * sa_, sz + u * sa_ + v * ca_) for u, v in ust_rozet], yp - 0.0006, 0.0002, M_FOLYO, 0.0001,
           ad="ustk_muhur_folyo", parca=2)
    mad = [(0.0, 0.00042), (0.40, 0.00042), (0.50, 0.00048), (0.56, 0.00072), (0.61, 0.00072), (0.66, 0.00042), (0.73, 0.00036),
           (0.78, 0.00060), (0.82, 0.00060), (0.855, 0.0003), (0.86, 0.0)]
    torna_y([(rr * Rm, hh) for rr, hh in mad], sx, sz, yp - 0.0006, M_MUHUR, 72, ad="ustk_muhur_madalyon")
    for k in range(30):
        aa = 2 * math.pi * k / 30
        kure(sx + 0.695 * Rm * math.cos(aa), yp - 0.00098, sz + 0.695 * Rm * math.sin(aa), 0.028 * Rm, M_FOLYO, (1, 0.5, 1),
             ad="ustk_muhur_folyo_boncuk")
    simge_ciz("yildiz", sx, sz, 0.86 * Rm / S, yp - 0.00102, M_FOLYO, 0.0004, pah=0.85, parca=3)


def ustk_kur():
    """Baslik belgesini, Geri nesnesini (acil cikis tabelasi / madalya) ve "?" etiketini (grup "ust"), one gelmis "?" etiketini
    (grup "ust_kart") kurar."""
    o = ustk_olcu()
    grup("ust")
    # --- baslik belgesi: cerceveli belge (panodaki belgelerle ayni profil ve malzemeler; cam yok)
    bx0, bz0, bx1, bz1, yb = o["kaide"]
    m0 = len(GRUP["ust"])
    profil_cerceve(bx0, bz0, bx1, bz1, yb, CER_PROFIL, ((M_CER_CEVIZ[0], M_FOLYO), (M_CER_CEVIZ[1], M_FOLYO)), ad="ustk_cerceve")
    USTK_METAL.extend(GRUP["ust"][m0:])
    ic, m = CER_IC, USTK_BELGE_PAS
    profil_loft(lambda d: dik_halka(bx0 + d, bz0 + d, bx1 - d, bz1 - d), yb,
                [(ic, 0.0066, 0), (ic + m, 0.0066, 1), (ic + m + 0.0015, 0.0051, 1)], [M_PAS_KREM, M_PASPARTU_IC], ad="ustk_paspartu")
    yp = o["levha"][4]
    kutu(bx0 + ic, bz0 + ic, bx1 - ic, bz1 - ic, yp, 0.0004, M_KAGIT2, ad="ustk_kagit")
    wx0, wz0, wx1, wz1, _y = o["pencere"]
    # kagitta altin murekkep ince cerceve cizgisi (cift)
    for pay_, kal_ in ((0.0065, 0.0011), (0.0095, 0.0004)):
        halka_prizma(dik_halka(wx0 + pay_, wz0 + pay_, wx1 - pay_, wz1 - pay_),
                     dik_halka(wx0 + pay_ + kal_, wz0 + pay_ + kal_, wx1 - pay_ - kal_, wz1 - pay_ - kal_),
                     yp - 0.00005, 0.00005, M_ALTIN_MUREKKEP, ad="ustk_belge_cizgi")
    m0 = len(GRUP["ust"])
    ustk_muhur(o["muhur"][0], o["muhur"][1], o["muhur"][2], yp)
    USTK_METAL.extend(p_ for p_ in GRUP["ust"][m0:] if p_.name.startswith("ustk_muhur_folyo"))
    # --- Geri: acil cikis tabelasi (u385) ya da oklu altin madalya (u384)
    if USTK_CIKIS_VAR:
        ustk_geri_cikis(o)
    else:
        ustk_geri_madalya(o)
    # --- "?" etiketi: civi + sicim + krem karton kargo etiketi (u382 ile ayni yer, boy, aci)
    hx, hz = o["kanca"]
    yk = USTK_ETIKET_Y - 0.001
    ustk_civi(hx, hz + 0.002, yk - 0.0012, 0.0045)
    n0 = len(GRUP["ust"])
    ex0, ez0, ex1, ez1, ey = o["etiket"]
    c_ = 8 * S
    prizma([(ex0, ez0), (ex1, ez0), (ex1, ez1 - c_), (ex1 - c_, ez1), (ex0 + c_, ez1), (ex0, ez1 - c_)], ey, 0.0008, M_USTK_KAGIT,
           ad="ustk_etiket")
    dz_ = ez1 - 9 * S                    # kusgozu
    silindir(hx, dz_, 6.5 * S, ey - 0.0002, 0.0002, M_USTK_TAKVIYE, ad="ustk_etiket_takviye", parca=28)
    silindir(hx, dz_, 2.4 * S, ey - 0.0003, 0.0001, M_DELIK, ad="ustk_etiket_delik", parca=20)
    for sx_ in (-1.0, 1.0):
        cubuk((hx + sx_ * 0.0012, yk, hz + 0.0005), (hx + sx_ * 1.6 * S, ey - 0.0006, dz_), 0.0007, M_USTK_SICIM, ad="ustk_sicim", parca=8)
    yazi("?", hx, ey, (ez0 + dz_) / 2 - 3 * S, 34 * S, M_MUREKKEP, 0.00004, font_al("serif"), ad="ustk_soru")
    try:
        bpy.context.view_layer.update()      # yazinin yeri matrix_world'e islesin (_don onu carpar)
    except Exception:
        pass
    _don(GRUP["ust"][n0:], _y_donme(hx, hz, math.radians(float(USTK["etiket_aci"]))))
    # --- one gelmis "?" etiketi (ayri grup; golgesiz: PNG'de yalniz etiket). Kucuk etiketle ayni kurulus, kagidi bukulmus
    grup("ust_kart")
    kx0, kz0, kx1, kz1, ky = o["kart"]
    kcx = (kx0 + kx1) / 2
    golgesiz(ustk_kart_kagit(kx0, kz0, kx1, kz1, ky, 0.085))
    kez = kz1 - 0.085
    n1 = len(GRUP["ust_kart"])
    ustk_kusgozu(kcx, kez, ky, 0.052, True)
    for sx_ in (-1.0, 1.0):
        cubuk((kcx + sx_ * 0.008, ky - 0.007, kez + 0.006), (kcx + sx_ * 0.003, ky - 0.010, kz1 + 0.135), 0.0040, M_USTK_SICIM,
              ad="ustk_kart_sicim", parca=12)
    if USTK_KART_SORU:
        yazi("?", kcx, ky, kz1 - 0.215, 0.135, M_MUREKKEP, 0.00004, font_al("serif"), ad="ustk_kart_soru")
    fx0, fz0, fx1, fz1, _y = o["kart_yazi"]
    zc_ = fz1 + 0.030                    # yazi alaninin ustunde kirmizi baski cift cizgi ("?" varsa onunla yazinin arasinda)
    kutu(fx0, zc_ - 0.0022, fx1, zc_ + 0.0022, ky - 0.00006, 0.00006, M_USTK_BASKI, ad="ustk_kart_cizgi")
    kutu(fx0, zc_ - 0.0105, fx1, zc_ - 0.0090, ky - 0.00006, 0.00006, M_USTK_BASKI, ad="ustk_kart_cizgi")
    for p_ in GRUP["ust_kart"][n1:]:
        golgesiz(p_)


try:
    ustk_kur()
except Exception as _e:
    yaz("UYARI: ust kisim nesneleri kurulamadi (ust.png / ust_kart.png cizilmez):", _e)
    for _g in ("ust", "ust_kart"):
        for _o in GRUP.get(_g, ()):
            try:
                _o.hide_render = True
            except Exception:
                pass
        GRUP[_g] = []

# ------------------------------------------------------------------ ust kisim: 3B kraft soru karti (ust_kart2.png)
# "?"ye tiklayinca ortada acilan odak karti (UiAlbumYardimOdak.cs). Eski iri etiket (yukarida grup "ust_kart": tek yuzlu,
# bukulmus izgara) oyuncuya "dandik" gorundu: duz, sahte bir kagit; ortasinda da yatay bir bant vardi (ustk_kart_bukum'daki
# genis dalga + v = 0,47'deki kat izi toon'da isik kademesine donusuyordu). Yenisi (grup "ust_kart2") GERCEK 3B bir kraft
# kargo etiketi; eskisi silinmedi (ust_kart.png de cizilmeye devam eder; arayuzde yedek: GameUI.OdYrdYeniKart = false):
#  Kagit    - KALIN kraft karton: 14 mm kalinlikta KAPALI govde (on yuz + 8 mm PAHLI kenar + yan duvar + arka). Onden bakan
#             kamerada kalinligi yan duvar degil PAH gosterir: pahin normali on yuzden ~37 derece farkli, klasikte kenar boyunca
#             isik cizgisi, toon'da AYRI kademe (etrafinda duz bir kenar bandi) olur. Ust iki kose kesik (8,5 cm), alt koseler
#             yuvarlak (2,2 cm).
#  Kivrim   - yalniz KOSELERDE: sag alt kose kameraya dogru kalkik (3 cm), sol alt kose hafif geriye, sag ust kesik kose cok
#             hafif geriye. Ortasi (yazi alani, kirmizi cizgiler, kusgozu) TAM DUZ: yazi alaninda egim yok = toon'da kademe
#             siniri yok (yatay bant buradan geliyordu). Kat izi ve dalga YOK.
#  Kusgozu  - kizil-kahve elyaf takviye pulu (1,6 mm kalin, kenari pahli) + torna profilli PIRINC kusgozu (bombeli flans,
#             deligine inen govde) + koyu delik.
#  Sicim    - iki kat BUKULMUS (iki tel birbirine sarili) kenevir sicim, etiketin deliginden geciyor: ON kol delikten cikip
#             kusgozunun ustunden asarak kagidin onunden yukari gider; ARKA kol kagidin ARKASINDAN gelir, yalniz ust kenarin
#             ustunde gorunur. Ikisi resmin ust kenarinda yan yana biter (arayuz oradan ekranin ustune kadar uzatir:
#             OdulDuvari.uss > .od-yrd-sicim; yeri ve eni eski etiketle ayni).
#  Baski    - kusgozunun altinda kirmizi cift cizgi; altindaki yazi alani BOS (yaziyi arayuz yazar: canli.json > kart2Yazi).
#  Golge    - kagit ve sicimin kagit disindaki parcalari duvara golge dusurmez (PNG'de yalniz etiket; kayan golgeyi arayuz
#             cizer). Kusgozu, takviye ve sicimin kagit ustundeki parcasi kagida GERCEK golge dusurur.
# Toon: ayni akis (toon_saydam_ciz: pass yontemi, alti kademe). Ek guvence (AYAR["ust_kart2_duzle"]): toon'da kagidin duz
# bolgesi (cift cizginin alti, koselerdeki kivrimlar haric) baskin kagit rengine duzlenir; sahnenin isigi kartin ustunde
# degisip bir kademe siniri yazi alanindan gecse de leke / bant kalmaz. Klasikte dokunulmaz (dogal isik gecisi).
# Yer ve dis olculer eski etiketle AYNI (USTK["kart"]): resmin orani ve sicimin yeri degismez.
USTK2 = dict(
    kalinlik=0.014,          # kartonun kalinligi (m; etiket 62 cm: gercek etiketin ~10 kati, kalin karton gibi)
    pah=0.008,               # on kenardaki pahin onden gorunen eni
    pah_derin=0.006,         # ... derinligi (on yuzden geriye)
    kesik=0.085,             # ust koselerin kesigi
    kose=0.022,              # alt koselerin yaricapi
    kusgozu=0.085,           # ust kenardan kusgozunun merkezine
    yazi_pay=(0.065, 0.075, 0.205),   # yazi alani: yanlardan, alttan, ustten bosluk
    cizgi=0.030,             # kirmizi cift cizgi: yazi alaninin ust kenarindan yukari
    # koselerdeki kivrimlar: (kose: 'sag_alt' / 'sol_alt' / 'sag_ust', yaricap, miktar; miktar < 0 = kameraya dogru)
    kivrim=(("sag_alt", 0.105, -0.030), ("sol_alt", 0.080, 0.012), ("sag_ust", 0.070, 0.007)),
    sicim_r=0.0022,          # sicimin tek telinin yaricapi
    sicim_sapma=0.0019,      # ... telin kolun ekseninden uzakligi (iki tel birbirine sarili)
    sicim_hatve=0.024,       # ... bir tam sarimin boyu
    sicim_ust=0.135,         # sicimin ust kenarin ustune ciktigi boy (resmin ust kenarina kadar; eski etiketle ayni)
)
USTK2_Y = USTK_KART_Y        # yeni etiketin on yuzu (eski etiketle ayni derinlik)


def ustk2_olcu():
    """Yeni soru kartinin dunya olculeri (saf hesap): kart / yazi = (x0, z0, x1, z1, y); goz = kusgozunun merkezi (x, z);
    cizgi = kirmizi cift cizginin ust cizgisinin ortasi (z)."""
    kx, ky, kw, kh = USTK["kart"]
    cx, cz = X(kx), Z(ky)
    x0, z0, x1, z1 = cx - kw / 2, cz - kh / 2, cx + kw / 2, cz + kh / 2
    yan, alt, ust = USTK2["yazi_pay"]
    yazi = (x0 + yan, z0 + alt, x1 - yan, z1 - ust, USTK2_Y)
    return dict(kart=(x0, z0, x1, z1, USTK2_Y), yazi=yazi, goz=(cx, z1 - USTK2["kusgozu"]), cizgi=yazi[3] + USTK2["cizgi"])


def ustk2_kivrim_merkez(ad, x0, z0, x1, z1):
    if ad == "sag_alt":
        return x1, z0
    if ad == "sol_alt":
        return x0, z0
    if ad == "sag_ust":
        return x1, z1 - USTK2["kesik"]
    return x0, z1 - USTK2["kesik"]


def ustk2_bukum(x, z, x0, z0, x1, z1):
    """Kagidin (x, z) noktasinin on yuz duzleminden sapmasi (m; < 0 kameraya dogru). Yalniz koselerde sifirdan farkli:
    kosenin merkezinden yaricap kadar uzakta sifira (egimi de sifir) iner; ortasi tam duz."""
    b = 0.0
    for ad, yar, mik in USTK2["kivrim"]:
        mx, mz = ustk2_kivrim_merkez(ad, x0, z0, x1, z1)
        d = max(0.0, 1.0 - math.hypot(x - mx, z - mz) / yar)
        b += mik * d * d
    return b


def _ustk2_cizgiler(a, b, n, ekler):
    """a..b arasinda n esit aralik + ek cizgiler (kose / kesik hizalari); birbirine 0,2 mm'den yakin olanlar tek sayilir."""
    hepsi = sorted([a + (b - a) * i / float(n) for i in range(n + 1)] + [e for e in ekler if a < e < b])
    cik = []
    for v in hepsi:
        if not cik or v - cik[-1] > 2e-4:
            cik.append(v)
    cik[-1] = b
    return cik


def ustk2_ag(x0, z0, x1, z1, y_on, nx=44, nz=56):
    """Kalin kartonun KAPALI agi (saf hesap; bpy yok): (noktalar [(x, y, z)], yuzler [dizin demeti], on yuzun nokta sayisi).
    On yuz: pah kadar iceri cekilmis cevrenin icinde izgara (ust koseler kesik, alt koseler yuvarlak: disarida kalan dugum
    cevre cizgisine iner; ustk2_bukum kadar bukulmus). Cevre boyunca: pah halkasi (disari pah, geriye pah_derin), yan duvar
    (kalinliga kadar geriye), arka yuz (ortadaki noktaya yelpaze)."""
    p, pd, t = USTK2["pah"], USTK2["pah_derin"], USTK2["kalinlik"]
    ax0, az0, ax1, az1 = x0 + p, z0 + p, x1 - p, z1 - p          # on yuzun (pahin ic kenarinin) dikdortgeni
    cc = max(0.004, USTK2["kesik"] - (2.0 - math.sqrt(2.0)) * p)  # ic cevrede kesigin boyu (kesik cizgisi p kadar iceride)
    rk = max(0.002, USTK2["kose"] - p)                            # ic cevrede alt kosenin yaricapi

    def sinir(x):
        """x sutununda on yuzun alt ve ust siniri (z)."""
        dx = max(0.0, min(x - ax0, ax1 - x))
        ust = az1 - cc + dx if dx < cc else az1
        alt = az0 + rk - math.sqrt(max(0.0, rk * rk - (rk - dx) ** 2)) if dx < rk else az0
        return alt, ust

    yay = [rk * (1.0 - math.cos(math.radians(a))) for a in (15, 30, 45, 60, 75, 90)]
    xs = _ustk2_cizgiler(ax0, ax1, nx, [ax0 + cc, ax1 - cc] + [ax0 + v for v in yay] + [ax1 - v for v in yay])
    zs = _ustk2_cizgiler(az0, az1, nz, [az1 - cc, az0 + rk])
    noktalar, dizin = [], {}

    def nokta(i, j):
        x = xs[i]
        alt, ust = sinir(x)
        z = min(max(zs[j], alt), ust)
        k = (int(round(x * 1e5)), int(round(z * 1e5)))
        if k not in dizin:
            dizin[k] = len(noktalar)
            noktalar.append((x, y_on + ustk2_bukum(x, z, x0, z0, x1, z1), z))
        return dizin[k]

    yuzler = []
    for j in range(len(zs) - 1):
        for i in range(len(xs) - 1):
            kose = []
            for q in (nokta(i, j), nokta(i + 1, j), nokta(i + 1, j + 1), nokta(i, j + 1)):
                if q not in kose:
                    kose.append(q)
            if len(kose) < 3:
                continue
            alan = 0.0                                   # x-z duzleminde alan (ayakkabi bagi): cizgiye inmis yuz atilir
            for a_, b_ in zip(kose, kose[1:] + kose[:1]):
                alan += noktalar[a_][0] * noktalar[b_][2] - noktalar[b_][0] * noktalar[a_][2]
            if abs(alan) < 2e-9:
                continue
            yuzler.append(tuple(kose))
    n_on = len(noktalar)
    # cevre: tek yuzde gecen kenarlar; sirali halka (saat yonunun tersine: x saga, z yukari)
    say = {}
    for f in yuzler:
        for a_, b_ in zip(f, f[1:] + f[:1]):
            say[(min(a_, b_), max(a_, b_))] = say.get((min(a_, b_), max(a_, b_)), 0) + 1
    komsu = {}
    for (a_, b_), n_ in say.items():
        if n_ == 1:
            komsu.setdefault(a_, []).append(b_)
            komsu.setdefault(b_, []).append(a_)
    if not komsu or any(len(v) != 2 for v in komsu.values()):
        raise ValueError("ustk2_ag: on yuzun cevresi tek kapali halka degil")
    bas = min(komsu)
    halka, once = [bas], None
    while True:
        s = [q for q in komsu[halka[-1]] if q != once]
        once = halka[-1]
        if not s or s[0] == bas:
            break
        halka.append(s[0])
        if len(halka) > len(komsu):
            raise ValueError("ustk2_ag: cevre halkasi kapanmadi")
    if len(halka) != len(komsu):
        raise ValueError("ustk2_ag: cevre birden fazla halka")
    m = len(halka)
    alan = sum(noktalar[halka[i]][0] * noktalar[halka[(i + 1) % m]][2] - noktalar[halka[(i + 1) % m]][0] * noktalar[halka[i]][2]
               for i in range(m))
    if alan < 0.0:
        halka.reverse()
    # disa dogru (x-z duzleminde) kayma: iki komsu kenarin normallerinin ortalamasi, kosede gonye payiyla
    dis = []
    for i in range(m):
        ax, _ay, az = noktalar[halka[i - 1]]
        bx, _by, bz = noktalar[halka[i]]
        cx_, _cy, cz_ = noktalar[halka[(i + 1) % m]]
        l1, l2 = math.hypot(bx - ax, bz - az) or 1.0, math.hypot(cx_ - bx, cz_ - bz) or 1.0
        n1 = ((bz - az) / l1, -(bx - ax) / l1)
        n2 = ((cz_ - bz) / l2, -(cx_ - bx) / l2)
        sx, sz = n1[0] + n2[0], n1[1] + n2[1]
        l = math.hypot(sx, sz) or 1.0
        sx, sz = sx / l, sz / l
        gonye = 1.0 / max(0.6, sx * n1[0] + sz * n1[1])
        dis.append((sx * p * gonye, sz * p * gonye))
    r1, r2 = [], []
    for i in range(m):
        x, y, z = noktalar[halka[i]]
        r1.append(len(noktalar))
        noktalar.append((x + dis[i][0], y + pd, z + dis[i][1]))
    for i in range(m):
        x, y, z = noktalar[halka[i]]
        r2.append(len(noktalar))
        noktalar.append((x + dis[i][0], y + t, z + dis[i][1]))
    orta = len(noktalar)
    noktalar.append(((x0 + x1) / 2, y_on + t, (z0 + z1) / 2))
    for i in range(m):
        k = (i + 1) % m
        yuzler.append((halka[i], halka[k], r1[k], r1[i]))
        yuzler.append((r1[i], r1[k], r2[k], r2[i]))
        yuzler.append((r2[i], r2[k], orta))
    return noktalar, yuzler, n_on


def _ustk2_egri(noktalar, adim=0.0015):
    """Noktalardan gecen yumusak egri (Catmull-Rom), yaklasik 'adim' aralikla orneklenmis nokta listesi (saf hesap)."""
    P = [tuple(float(v) for v in q) for q in noktalar]
    if len(P) < 2:
        return P
    Q = [P[0]] + P + [P[-1]]
    cik = [P[0]]
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1], Q[i], Q[i + 1], Q[i + 2]
        boy = math.sqrt(sum((c[k] - b[k]) ** 2 for k in range(3)))
        n = max(1, int(math.ceil(boy / adim)))
        for s in range(1, n + 1):
            t = s / float(n)
            t2, t3 = t * t, t * t * t
            cik.append(tuple(0.5 * ((2.0 * b[k]) + (-a[k] + c[k]) * t + (2.0 * a[k] - 5.0 * b[k] + 4.0 * c[k] - d[k]) * t2
                                    + (-a[k] + 3.0 * b[k] - 3.0 * c[k] + d[k]) * t3) for k in range(3)))
    return cik


def ustk2_teller(yol, sapma, hatve, tel=2, faz=0.0):
    """Bukulmus sicim: 'yol' (sik orneklenmis eksen) etrafinda sarmal donen 'tel' adet telin nokta listeleri (saf hesap).
    Cerceve: x eksenine en yakin dik yon ve ona dik yon (yol x eksenine hic paralel olmadigi icin donmez)."""
    n = len(yol)
    teller = [[] for _ in range(tel)]
    s = 0.0
    for i in range(n):
        a, b = yol[max(i - 1, 0)], yol[min(i + 1, n - 1)]
        tx, ty, tz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        l = math.sqrt(tx * tx + ty * ty + tz * tz) or 1.0
        tx, ty, tz = tx / l, ty / l, tz / l
        ux, uy, uz = 1.0 - tx * tx, -tx * ty, -tx * tz          # (1, 0, 0)'in yola dik bileseni
        l = math.sqrt(ux * ux + uy * uy + uz * uz) or 1.0
        ux, uy, uz = ux / l, uy / l, uz / l
        vx, vy, vz = ty * uz - tz * uy, tz * ux - tx * uz, tx * uy - ty * ux
        if i > 0:
            s += math.sqrt(sum((yol[i][k] - yol[i - 1][k]) ** 2 for k in range(3)))
        for k in range(tel):
            q = faz + 2.0 * math.pi * (s / hatve + k / float(tel))
            c_, s_ = math.cos(q) * sapma, math.sin(q) * sapma
            teller[k].append((yol[i][0] + ux * c_ + vx * s_, yol[i][1] + uy * c_ + vy * s_, yol[i][2] + uz * c_ + vz * s_))
    return teller


def ustk2_sicim_yollari(o=None):
    """Sicimin iki kolunun eksenleri (saf hesap): (on_alt, on_ust, arka). On kol delikten cikar, kusgozunun ustunden asar,
    kagidin onunden ust kenara ve yukari gider; on_alt kagidin ustundeki parca (golge dusurur), on_ust ust kenarin ustu.
    Arka kol kagidin arkasindan gelir, ust kenarin ustunde one gelip on kolun yanina yanasir."""
    o = o or ustk2_olcu()
    gx, gz = o["goz"]
    z1, y = o["kart"][3], USTK2_Y
    t, tepe = USTK2["kalinlik"], o["kart"][3] + USTK2["sicim_ust"]
    dx = USTK2["sicim_r"] + USTK2["sicim_sapma"] - 0.0004         # kollarin eksenden yana kaymasi (ustte yan yana, degerek)
    on = _ustk2_egri([(gx + 0.0015, y + 0.006, gz - 0.006), (gx + 0.002, y - 0.004, gz - 0.001), (gx + 0.003, y - 0.0125, gz + 0.008),
                      (gx + dx, y - 0.0150, gz + 0.020), (gx + dx, y - 0.0130, gz + 0.032), (gx + dx, y - 0.0075, gz + 0.052),
                      (gx + dx, y - 0.0060, z1 - 0.012), (gx + dx, y - 0.0058, z1 + 0.010), (gx + dx, y - 0.0055, z1 + 0.060),
                      (gx + dx, y - 0.0055, tepe)])
    bol = 0
    for i, q in enumerate(on):
        if q[2] <= z1 - 0.004:
            bol = i
    arka = _ustk2_egri([(gx - 0.002, y + t + 0.0045, gz - 0.004), (gx - dx, y + t + 0.0045, gz + 0.030),
                        (gx - dx, y + t + 0.0045, z1 + 0.004), (gx - dx, y + 0.004, z1 + 0.040), (gx - dx, y - 0.0050, z1 + 0.075),
                        (gx - dx, y - 0.0055, tepe)])
    return on[:bol + 1], on[bol:], arka


def kraft_etiket_mal(ad, renk):
    """Kraft etiket kartonu: duz kraft rengi, cok hafif genis ton oynamasi ve ince elyaf (renk + kabartma). Leke / pas YOK:
    yazi alani temiz kalsin (toon'da renk bu dokudan gelir)."""
    def kur(nt, b, col):
        v = _koord(nt, rastgele=True)
        renk_s = _karistir(nt, _aralik(nt, _gurultu(nt, v, 3.0, 3.0, 0.5), 0.3, 0.7, 0.0, 1.0), _ton(col, 0.975), _ton(col, 1.02))
        lif = _gurultu(nt, _koord(nt, (1.0, 1.0, 1.0), True), 420.0, 4.0, 0.7, 1.5)
        renk_s = _karistir(nt, _aralik(nt, lif, 0.6, 0.85, 0.0, 0.05), renk_s, _ton(col, 0.88))
        _bag(nt, renk_s, b.inputs["Base Color"])
        _kabartma(nt, b, lif, 0.06, 0.0003)
    return dokulu(ad, renk, 0.88, kur, 0.3)


M_USTK2_KRAFT = kraft_etiket_mal("ustk2_kraft", str(AYAR.get("ust_kart2_renk", '#DDBD86')))


def ustk2_kur():
    """Yeni soru kartini (grup "ust_kart2") kurar: kalin kraft karton, takviye pulu, pirinc kusgozu, delik, bukulmus sicim,
    kirmizi cift cizgi."""
    o = ustk2_olcu()
    x0, z0, x1, z1, y = o["kart"]
    grup("ust_kart2")
    # --- karton
    noktalar, yuzler, _n = ustk2_ag(x0, z0, x1, z1, y)
    bm = bmesh.new()
    vs = [bm.verts.new(q) for q in noktalar]
    for f in yuzler:
        try:
            bm.faces.new([vs[i] for i in f])
        except ValueError:
            pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    golgesiz(yumusat(nesne("ustk2_karton", bm, M_USTK2_KRAFT, True), 30.0))
    # --- takviye pulu, delik, pirinc kusgozu (kagida golge dusururler)
    gx, gz = o["goz"]
    torna_y([(0.0165, 0.0), (0.0165, 0.0016), (0.0480, 0.0016), (0.0500, 0.0008), (0.0500, 0.0)], gx, gz, y, M_USTK_TAKVIYE, 64,
            ad="ustk2_takviye")
    silindir(gx, gz, 0.0170, y - 0.0003, 0.0002, M_DELIK, ad="ustk2_delik", parca=40)
    torna_y([(0.0122, -0.0012), (0.0124, 0.0022), (0.0136, 0.0046), (0.0158, 0.0062), (0.0190, 0.0068), (0.0228, 0.0060),
             (0.0256, 0.0040), (0.0270, 0.0016), (0.0272, 0.0)], gx, gz, y - 0.0016, M_PIRINC_CILA, 72, ad="ustk2_kusgozu")
    # --- bukulmus sicim: on kol (kagidin ustundeki parcasi golgeli), arka kol
    on_alt, on_ust, arka = ustk2_sicim_yollari(o)
    rt, sp, ht = USTK2["sicim_r"], USTK2["sicim_sapma"], USTK2["sicim_hatve"]
    on_tel = ustk2_teller(on_alt[:-1] + on_ust, sp, ht)
    n_alt = len(on_alt)
    for tel in on_tel:
        boru(tel[:n_alt], rt, M_USTK_SICIM, yan=(1.0, 0.0, 0.0), kesit=10, ad="ustk2_sicim_on")
        golgesiz(boru(tel[n_alt - 1:], rt, M_USTK_SICIM, yan=(1.0, 0.0, 0.0), kesit=10, ad="ustk2_sicim_on_ust"))
    for tel in ustk2_teller(arka, sp, ht, faz=1.3):
        golgesiz(boru(tel, rt, M_USTK_SICIM, yan=(1.0, 0.0, 0.0), kesit=10, ad="ustk2_sicim_arka"))
    # --- kirmizi baski cift cizgi (yazi alaninin ustunde; kagida yapisik, golgesiz)
    fx0, _fz0, fx1, _fz1, _y = o["yazi"]
    zc = o["cizgi"]
    for a_, b_ in ((-0.0022, 0.0022), (-0.0105, -0.0090)):
        golgesiz(kutu(fx0, zc + a_, fx1, zc + b_, y - 0.00006, 0.00006, M_USTK_BASKI, ad="ustk2_cizgi"))


try:
    ustk2_kur()
except Exception as _e:
    yaz("UYARI: yeni soru karti kurulamadi (ust_kart2.png cizilmez; arayuz eski ust_kart.png'ye duser):", _e)
    for _o in GRUP.get("ust_kart2", ()):
        try:
            _o.hide_render = True
        except Exception:
            pass
    GRUP["ust_kart2"] = []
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


def _serit_sonme(nt, em, guc, kenar=0.08):
    """Isik yayan panelin parlakligini eninin (Generated x: 0-1) ortasindan kenarlarina dogru yumusakca sondurur: yansimasi
    keskin kenarli beyaz bir bant degil, ortasi parlak, kenarlari eriyen yumusak bir isik olur. kenar: ortadaki tam parlak
    bolgenin yari eni (0-0.5)."""
    try:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ayir = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Generated"], ayir.inputs[0])
        uzak = _islem(nt, 'ABSOLUTE', _islem(nt, 'SUBTRACT', ayir.outputs["X"], 0.5))
        sonme = _d(nt, "ShaderNodeMapRange", {"From Min": kenar, "From Max": 0.5, "To Min": 1.0, "To Max": 0.0},
                   interpolation_type='SMOOTHSTEP')
        _bag(nt, uzak, sonme.inputs["Value"])
        _bag(nt, _islem(nt, 'MULTIPLY', sonme.outputs["Result"], guc), em.inputs[1])
    except Exception as e:
        yaz("serit yumusatmasi kurulamadi (duz serit):", e)


def yansima_paneli(ad, konum, boyut, guc, aci_y=None, yumusak=False):
    """Kameraya ve dagilan isiga gorunmeyen, yalniz metalde ve camda yansiyan parlak panel. yumusak: parlakligi eninin
    ortasindan kenarlarina dogru soner (_serit_sonme)."""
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
    if yumusak:
        _serit_sonme(nt, em, guc * AYAR["yansima"])
    me.materials.append(m)
    for ozellik in ("visible_camera", "visible_diffuse", "visible_shadow", "visible_transmission", "visible_volume_scatter"):
        try:
            setattr(p, ozellik, False)
        except Exception:
            pass
    return p


# YANSIMA_PANEL: hep duran paneller (kupanin karanlik yamasinda gizlenir: isik sonunce metaldeki yansima da soner)
YANSIMA_PANEL = [yansima_paneli("panel_ust", (CAMX - 1.2, -4.5, 3.2), (6.0, 1.4), 4.0),
                 yansima_paneli("panel_yan", (CAMX + 4.5, -4.0, 0.6), (1.2, 3.5), 2.0),
                 # Cerceve camlarinda soldan saga inen pencere yansimasi (kameranin arkasinda, egik). Eskiden 0.9 m eninde, keskin
                 # kenarli tek serit camda kalin beyaz bir bant gibi duruyordu: simdi ince, kenarlari eriyen ana isik ve yaninda
                 # daha da ince, soluk ikinci bir cizgi (pencere kayitinin ayirdigi iki cam gibi).
                 yansima_paneli("cam_seridi", (CAMX - 1.6, -DIST - 0.6, CAMZ + 0.6), (0.42, 9.0), 1.0, aci_y=0.55, yumusak=True),
                 yansima_paneli("cam_seridi_ince", (CAMX - 1.05, -DIST - 0.6, CAMZ + 0.6), (0.14, 9.0), 0.55, aci_y=0.55, yumusak=True)]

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
    if TOON:
        toon_sahne_ciz(yol)
    else:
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


def isik_katmani_yaz(yol, kutu_px, yumusak=None, esik=0.0):
    """Yanan render'in kirpintisini (yol; opak) isik katmanina cevirir ve ayni dosyaya yazar.
    taban = sahne.png'nin ayni dikdortgeni (lambalar sonuk), fark = yanan - taban. Katman tabanin ustune konunca (alfa ile)
    yanan goruntuyu vermeli: taban + alfa * (renk - taban) = yanan. Alfa bunu saglayan en kucuk degerin 1.5 kati (renk 0-1
    araliginda kalsin diye gereken; lambanin etkilemedigi yerde 0), renk = taban + fark / alfa. Alfa kucuk kaldikca alttaki
    komsu sayfanin isigi (onun katmani) silinmez. Sonra alfa kenar yumusatmasiyla carpilir (isik kenara dogru soner; sahnenin
    kendi kenarina dayanan kenarlar yumusatilmaz). Taban yoksa: duz yama (renk = yanan, alfa = kenar yumusatmasi).
    yumusak: kenar yumusatmasi (sahne pikseli; None: isik_yumusak). esik: bundan kucuk farklar atilir (kucuk yamalarda iki
    render arasindaki gurultu farki benek benek alfa birakmasin; fark koyulasma da olabilir: kupanin karanlik yamasi)."""
    import numpy as np
    x0, y0, x1, y1 = kutu_px
    yanan = _oku(yol)
    h, w = min(yanan.shape[0], y1 - y0), min(yanan.shape[1], x1 - x0)
    if (yanan.shape[0], yanan.shape[1]) != (y1 - y0, x1 - x0):
        yaz("UYARI: kirpinti boyu beklenenden farkli:", yanan.shape[1], "x", yanan.shape[0], "beklenen", x1 - x0, "x", y1 - y0)
    yanan = yanan[:h, :w, :3].astype(np.float32)
    # Kenar yumusatmasi (satirlar alttan yukari: dizinin ilk satiri resmin alt kenari)
    yum = float(max(1, int(AYAR["isik_yumusak"] if yumusak is None else yumusak)))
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
        if esik > 0.0:
            gerek = np.where(gerek > esik, gerek, 0.0) * np.clip((gerek - esik) / esik, 0.0, 1.0)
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
    if TOON:
        toon_yama_ciz(yol, kutu_px)
    else:
        bpy.ops.render.render(write_still=True)
    try:
        if TOON:
            isik_katmani_yaz(yol, kutu_px, None, float(AYAR["toon_katman_esik"]))
        else:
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
    if KUPA_SERIT is not None:
        KUPA_SERIT.hide_render = True          # kupanin yansima seridi yalniz sahnenin isik katmanlarinda (odullere yansimasin)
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
    if TOON:
        toon_saydam_ciz(r.filepath)
    else:
        bpy.ops.render.render(write_still=True)
    yaz("yazildi", dosya, "~%dx%d" % (round((u1 - u0) * r.resolution_x), round((v1 - v0) * r.resolution_y)))


# ------------------------------------------------------------------ canlilik: yerler (canli.json) ve anahtarin kapali yamasi
# Arayuz (Scripts/UI/Arayuz/UiAlbumCanli.cs) sahnenin ustune hareketli katmanlar koyar; yerlerini bu dosyadan okur.
# canli.json > canli (hepsi sahne.png'de 0-1; x saga, y asagi; m: o derinlikte 1 metrenin resim genisligine orani):
#   anahtar  - isik anahtarinin govdesi (tiklanan yer)            tus   - anahtarin tusu
#   gosterge - anahtarin kapagindaki oval gosterge penceresi (karanlikta turuncu yanar; arayuz halesini buraya koyar)
#   yama     - anahtar_kapali.png'nin sahnedeki dikdortgeni       tupler - floresan tuplerin dikdortgenleri (sayfa sirasiyla)
#   kupa     - raftaki kupanin dudaginda isigin vurdugu nokta     orumcek - yatay borunun altinda, orumcegin indigi nokta
#   kupaYama - kupa_isik.png / kupa_karanlik.png'nin dikdortgeni  kupaLamba - isik katmani kupayi kapsayan sayfalar
#   aglar    - orumcek aglarinin koseleri (kose ve iki kolunun ucu; arayuz cizer)
#   fare     - fare.png atlasinin duzeni (kosu / bakis kare sayisi, sutun, satir), karenin eni (m), zemin cizgisi ve govde yeri
#   fareOn   - farenin onundeki esyalarin ortme yamasinin (fare_on.png) seridi (sahnenin butun eni)
#   orumcekYerler, orumcekBolgeler - orumcegin cikip girebildigi yerler ve yuruyebildigi bos duvar bolgeleri (orumcek_yerleri)
#   kedi     - kedi.png atlasinin duzeni, karenin olculeri, kedinin zemin cizgisi ve olcegi, gozlerin karedeki yeri (kedi_canli)
#   takvim   - yirtmali takvimde gunun yapraginin yazi alani: dort kose (a sol ust, b sag ust, c sag alt, d sol alt)
# Belgelerin kagit penceresinin koseleri ayri dosyada: belgeler.json (belgeler_yaz; yazilari arayuz yazar).
#   fareSol, fareSag - supurgeligin dibinde ACIK zeminin iki ucu (kovanin sagi, rafin solu): fare bu aralikta durup bakar; cizgi
#                      iki yana sahnenin disina kadar uzatilir (fare kenardan girer, oteki kenardan cikar; ortme yamasi yoksa
#                      yalniz bu iki nokta arasinda kosar)
# anahtar_kapali.png: sahnenin "yama" dikdortgeni, butun lambalar sonuk ve anahtarin tusu KAPALI konumdayken (sahne.png ile ayni
# kamera, cozunurluk ve isik; kenarlari saydama yumusar; gosterge penceresi turuncu yanar). Arayuz isik kapaliyken sahnenin ustune koyar.
ANAHTAR_PAY = 0.04          # yamanin govdenin cevresinde aldigi duvar (m; tusun golgesi ve gostergenin sizan isigi icinde kalsin)
ANAHTAR_YUMUSAK = 5         # yamanin kenar yumusatmasi (sahne pikseli)
KUPA_YUMUSAK = 7            # kupa yamalarinin kenar yumusatmasi (sahne pikseli)
KUPA_ESIK = 0.012           # kupa yamalarinda bundan kucuk fark atilir (iki render arasindaki gurultu)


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


def _piksel_kutu(x0, z0, x1, z1, y):
    """Dunya dikdortgeni (y derinliginde) -> sahne.png'de tam piksel dikdortgen (sol ustten; sahnenin icine kirpilmis)."""
    u0, v0, _m = sahne_uv(x0, y, z1)
    u1, v1, _m = sahne_uv(x1, y, z0)
    return (max(0, int(math.floor(u0 * SG))), max(0, int(math.floor(v0 * SY))),
            min(SG, int(math.ceil(u1 * SG))), min(SY, int(math.ceil(v1 * SY))))


def _kesir_kutu(k):
    return dict(x0=round(k[0] / float(SG), 5), y0=round(k[1] / float(SY), 5), x1=round(k[2] / float(SG), 5), y1=round(k[3] / float(SY), 5))


def anahtar_kutusu():
    """Anahtar yamasinin sahne.png'deki dikdortgeni (sahne pikseli, sol ustten; tam piksel): (x0, y0, x1, y1)."""
    return _piksel_kutu(ANAHTAR_X - 0.05 - ANAHTAR_PAY, ANAHTAR_Z[0] - ANAHTAR_PAY, ANAHTAR_X + 0.05 + ANAHTAR_PAY,
                        ANAHTAR_Z[1] + ANAHTAR_PAY, ANAHTAR_Y)


def kupa_kutusu():
    """Kupa yamalarinin (kupa_isik.png, kupa_karanlik.png) sahne.png'deki dikdortgeni: kupa, kulplari ve biraz cevresi."""
    return _piksel_kutu(KUPA[0] - 0.17, KUPA_Z - 0.03, KUPA[0] + 0.17, KUPA_UST + 0.05, KUPA[1])


# Kupa ve isik. Kupa sahnenin sag ucunda: yalniz en sagdaki sayfanin isik katmani (isik_<sayfa>.png) onu kapsar.
#  KUPA_KAPSAYAN - isik katmani kupanin dikdortgenini butunuyle iceren sayfalar: o lambalarin kupadaki yansimasi kendi
#                  katmanlarinda zaten var.
#  KUPA_SERIT    - lambalar yanarken kupanin govdesinde yansiyan yumusak, genis serit (yalniz yansimada gorunur; kenarlari
#                  sonerek biter). Govdenin sol on yaninda, profilin egrisini izleyen yumusak bir parlaklik verir: floresanlarin
#                  aydinlattigi odanin metaldeki yansimasi. Kapsayan sayfanin lambasiyla birlikte yanar / soner (lamba_yak).
#  kupa_isik.png - kupanin dikdortgeni, yalniz KAPSAMAYAN lambalar (ve serit) yanarken; sahne.png'den farki. Arayuz, kapsayan
#                  lamba sonukken ama baska bir lamba yanarken koyar (kapsayan lamba yaniyorsa yansima onun katmaninda).
#  kupa_karanlik.png - kupanin dikdortgeni, isiklar KAPALIYKEN: lambalar sonuk, yansima panelleri (metalde parlayan hep acik
#                  paneller) gizli, soldan (anahtarin turuncu gostergesinin yonunden) cok zayif turuncu bir kenar isigi;
#                  sahne.png'den farki (koyulasma + turuncu kenar). Arayuz karanlikta, karartma katmaninin ALTINA koyar.
def _kupa_kapsayan():
    kx0, ky0, kx1, ky1 = kupa_kutusu()
    out = []
    for s_no in sorted(T["isik"]):
        d = T["isik"][s_no]
        if (s_no in SAYFA_ISIK or s_no in LAMBA_TUP) and d[0] <= kx0 and d[1] <= ky0 and d[0] + d[2] >= kx1 and d[1] + d[3] >= ky1:
            out.append(s_no)
    return out


def yumusak_serit(ad, konum, hedef, en, boy, guc, renk):
    """Kameraya, dagilan isiga ve golgeye gorunmeyen, yalniz parlak yuzeylerde yansiyan dik serit; parlakligi eninin ortasindan
    kenarlarina dogru yumusakca soner (yansimanin kenari keskin cizgi olmasin). Yuzu hedefe bakar, boyu dikey."""
    me = bpy.data.meshes.new(ad)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    bm.to_mesh(me)
    bm.free()
    p = bpy.data.objects.new(ad, me)
    sc.collection.objects.link(p)
    p.location = konum
    p.scale = (en, boy, 1.0)
    p.rotation_euler = (Vector(hedef) - Vector(konum)).to_track_quat('Z', 'Y').to_euler()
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
    _serit_sonme(nt, em, guc)
    me.materials.append(m)
    for ozellik in ("visible_camera", "visible_diffuse", "visible_shadow", "visible_transmission", "visible_volume_scatter"):
        try:
            setattr(p, ozellik, False)
        except Exception:
            pass
    return p


KUPA_KAPSAYAN = _kupa_kapsayan()
KUPA_GOVDE = (KUPA[0], KUPA[1], KUPA_Z + KUPA_K * (0.055 + 0.235))          # govdenin ortasi
if float(AYAR["kupa_yansima"]) > 0:
    # adi "panel_" ile baslar: yakin cekimlerde oteki sahne panelleriyle birlikte gizlenir (SAHNE_ISIKLARI)
    KUPA_SERIT = yumusak_serit("panel_kupa", (KUPA_GOVDE[0] - 1.45, KUPA_GOVDE[1] - 0.50, KUPA_GOVDE[2] - 0.20), KUPA_GOVDE,
                               0.45, 0.75, 2.4 * float(AYAR["kupa_yansima"]), FL_RENK)
    for _s in KUPA_KAPSAYAN:
        SAYFA_ISIK.setdefault(_s, []).append(KUPA_SERIT)
# Karanlikta kupanin sol kenarini yalayan cok zayif turuncu isik: anahtarin gostergesinin yonunden (solda, ayni yukseklikte,
# kupanin biraz arkasindan: kenar isigi). Yalniz kupa_karanlik.png cizilirken yanar.
KUPA_KENAR = spot("kupa_kenar", 10.0 * float(AYAR["kupa_kenar"]), (KUPA[0] - 2.4, KUPA[1] + 0.15, ZEMIN + 1.275), KUPA_GOVDE,
                  16.0, 0.6, (1.0, 0.50, 0.16), 0.03)
KUPA_KENAR.hide_render = True
# Gostergenin cevresine sizan isigi: mercegin hemen onunde cok kucuk turuncu nokta isik (kapaga ve duvara hafif turuncu
# vurur). Yalniz anahtar_kapali.png cizilirken yanar.
_gl = bpy.data.lights.new("gosterge_isik", "POINT")
_gl.energy = 0.012 * float(AYAR["gosterge_isik"])
_gl.color = (1.0, 0.45, 0.12)
_gl.shadow_soft_size = 0.004
GOSTERGE_ISIK = bpy.data.objects.new("gosterge_isik", _gl)
sc.collection.objects.link(GOSTERGE_ISIK)
GOSTERGE_ISIK.location = (ANAHTAR_X, ANAHTAR_Y - 0.012, GOSTERGE_Z)
GOSTERGE_ISIK.hide_render = True
try:
    GOSTERGE_ISIK.visible_camera = False
except Exception:
    pass


def _kirpinti_uv(od, q):
    """Dunya noktasi -> odulun duvar kirpintisinda (odul_<id>.png; render_kirp'in kadraji) 0-1 (x saga, y asagi)."""
    u, v, _m = sahne_uv(q[0], q[1], q[2])
    u0, u1 = (X(od["x"]) - SOL) / WM, (X(od["x"] + od["g"]) - SOL) / WM
    v0, v1 = (UST - Z(od["y"])) / HM, (UST - Z(od["y"] + od["h"])) / HM
    return (u - u0) / (u1 - u0), (v - v0) / (v1 - v0)


def _yakin_uv(od, q):
    """Dunya noktasi -> odulun yakin cekiminde (yakin_<id>.png; yakin_yerlestir'in kamerasi) 0-1 (x saga, y asagi)."""
    x, y, g, h = od["x"], od["y"], od["g"], od["h"]
    C = Vector((X(x + g / 2.0), -0.02, Z(y + h / 2.0)))
    D = float(AYAR["yakin_uzaklik"])
    yw, pt = math.radians(float(AYAR["yakin_yaw"])), math.radians(float(AYAR["yakin_egim"]))
    yon = Vector((-math.sin(yw) * math.cos(pt), math.cos(yw) * math.cos(pt), -math.sin(pt)))
    P = C - yon * D
    sag = yon.cross(Vector((0.0, 0.0, 1.0))).normalized()
    yukari = sag.cross(yon).normalized()
    v = Vector((q[0], q[1], q[2])) - P
    der = max(1e-6, v.dot(yon))
    th = (h * S / 2.0) / D                       # dikey yarim gorus acisinin tanjanti (kadraj: yuvanin yuksekligi)
    return 0.5 + (v.dot(sag) / der) / (2.0 * th * g / float(h)), 0.5 - (v.dot(yukari) / der) / (2.0 * th)


def belgeler_yaz():
    """belgeler.json: cerceveli belgelerin kagit penceresinin dort kosesi (sol ust, sag ust, sag alt, sol alt; x, y ciftleri,
    0-1): "duvar" asili odulun kirpintisinda (odul_<id>.png), "yakin" yakin cekimde (yakin_<id>.png). Arayuz belgenin
    yazilarini (dile gore) bu dortgene oturtur (UiAlbumBelge.cs). Dosya yalniz BUTUN belgeler bu calismada yeniden cizildiyse
    (ya da KURYE_ODUL_SADECE=belgeler ile elle) yazilir: diskte ustunde eski gomulu yazi olan render'lar dururken arayuz
    ustlerine ikinci bir yazi yazmasin."""
    out = []
    for od in T["odul"]:
        k = BELGE_KOSE.get(od["id"])
        if not k:
            continue
        duvar, yakin = [], []
        for q in k:
            a, b = _kirpinti_uv(od, q)
            duvar += [round(a, 5), round(b, 5)]
            a, b = _yakin_uv(od, q)
            yakin += [round(a, 5), round(b, 5)]
        out.append(dict(id=od["id"], duvar=duvar, yakin=yakin))
    yol = os.path.join(CIKTI, "belgeler.json")
    with open(yol, "w", encoding="utf-8") as fh:
        json.dump(dict(belgeler=out), fh, indent=1, sort_keys=True)
        fh.write("\n")
    yaz("yazildi belgeler.json (%d belge)" % len(out))


# ------------------------------------------------------------------ fare (supurgeligin dibinden kosan ev faresi: kare kare)
# Arayuz (UiAlbumFare.cs) supurgeligin dibinden arada bir bir fare gecirir. Fare burada gercek bir model olarak kurulur ve farkli
# pozlarda, kucuk karelere cizilir: fare.png (FARE_SUTUN sutunlu atlas; kareler soldan saga, ustten asagi):
#   0 .. FARE_KOSU-1            kosu dongusu (bacaklar, govdenin uzayip toplanmasi, kuyruk dalgasi)
#   FARE_KOSU .. +FARE_BAKIS-1  durup kameraya bakma: 0 basini cevirirken, 1 bakiyor, 2 ve 3 koklarken (burun, biyiklar oynar)
# Fare sahnedeki gercek yerinde (zeminde, supurgeligin 5 cm onunde) durur: sahnenin isiklariyla (lambalar yanik) aydinlanir,
# zemin ve supurgelik golge yakalayici (karede yumusak golgesi de var). Kamera sahne kamerasinin o noktaya baktigi yonde,
# ortografik (kucuk kare; perspektif gerekmez). Fare saga (+x) bakar; arayuz sola kosarken kareyi aynalar.
# Model: govde ust uste binen uc elipsoit (sagri, bel, gogus), bas (kafatasi + uzun burun), pembe burun ucu, parlak siyah
# gozler, disa donuk yuvarlak kulaklar (ici pembe), ince biyiklar, dort ince bacak ve pembe ayaklar, incelen pembe kuyruk.
FARE_KOSU, FARE_BAKIS, FARE_SUTUN = 8, 4, 4
FARE_EN = 0.26                                   # karenin sahnedeki eni (m); boyu yarisi
FARE_YER = (CAMX + 0.30, DUVAR_Y - 0.05, ZEMIN)  # modelin durdugu yer (zeminde; derzlerden ve supurgelik eklerinden uzak)
FARE_KAYMA = -0.028                              # karenin ortasi farenin govdesine gore (kuyruk arkada: kare geriye kayik)


def fare_tuy_mal():
    """Ev faresinin tuyu: gri-kahve, sirtta koyu, altta acik; boyuna ince tuy cizgileri (renk ve kabartma), mat ve kadifemsi."""
    def kur(nt, b, col):
        tc = _d(nt, "ShaderNodeTexCoord")
        ayir = _d(nt, "ShaderNodeSeparateXYZ")
        _bag(nt, tc.outputs["Object"], ayir.inputs[0])
        v = _koord(nt)
        tuy = _gurultu(nt, _koord(nt, (60.0, 500.0, 500.0)), 1.0, 3.0, 0.6)
        renk = _karistir(nt, _aralik(nt, tuy, 0.3, 0.7, 0.0, 1.0), _ton(col, 0.72), _ton(col, 1.25))
        leke = _aralik(nt, _gurultu(nt, v, 90.0, 3.0, 0.6), 0.35, 0.7, 0.0, 0.5)
        renk = _karistir(nt, leke, renk, _ton(col, 0.8))
        alt = _aralik(nt, ayir.outputs["Z"], ZEMIN + 0.006, ZEMIN + 0.020, 0.75, 0.0)       # karin ve bacaklar acik
        renk = _karistir(nt, alt, renk, hx('#B9AC9E')[:3])
        _bag(nt, renk, b.inputs["Base Color"])
        _kabartma(nt, b, tuy, 0.35, 0.0006)
    m = dokulu("fare_tuy", '#6E5E50', 0.92, kur, 0.2)
    p = m.node_tree.nodes.get("Principled BSDF")
    if p:
        girdi(p, ("Sheen Weight", "Sheen"), 0.7)
        girdi(p, ("Sheen Roughness",), 0.5)
    return m


M_FARE_TUY = fare_tuy_mal()
M_FARE_PEMBE = malzeme("fare_pembe", '#D8A39B', 0.55, 0.0, 0.1, parlak=0.3)
M_FARE_KULAK = malzeme("fare_kulak_ici", '#E0AFA6', 0.6, parlak=0.3)
M_FARE_GOZ = malzeme("fare_goz", '#050506', 0.06, 0.0, 1.0)
M_FARE_BIYIK = malzeme("fare_biyik", '#D8D4CC', 0.5)


def elips(M, olcek, mat, ad="fare", u=20, v=12):
    """M ile yerlestirilen elipsoit (yari eksenler olcek: x, y, z; M'nin yerel eksenlerinde)."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=1.0)
    bm.transform(M @ Matrix.Diagonal((olcek[0], olcek[1], olcek[2], 1.0)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return nesne(ad, bm, mat, True)


def fare_ciz(F, kosu=None, bakis=0.0, kokla=0.0):
    """Bir fare (yerel eksen: burun +x, sirt +z, F zemindeki yeri). kosu: kosu dongusunun fazi (radyan) ya da None (duruyor);
    bakis: basin kameraya (-y) donmesi (0-1); kokla: burnun kalkmasi ve biyiklarin oynamasi (-1 .. 1)."""
    kosuyor = kosu is not None
    fz = kosu if kosuyor else 0.0
    es = 0.006 * math.cos(fz) if kosuyor else -0.003          # govde uzar / toplanir
    zb = 0.002 * math.sin(2.0 * fz) if kosuyor else -0.001    # govde hafifce inip kalkar; dururken comelir

    def N(x, y, z):
        return F @ Vector((x, y, z))

    # govde: sagri (iri), bel, gogus
    elips(F @ _T(-0.016 - es * 0.5, 0.0, 0.0235 + zb), (0.0270, 0.0175, 0.0195), M_FARE_TUY)
    elips(F @ _T(0.004, 0.0, 0.0215 + zb), (0.0280, 0.0155, 0.0170), M_FARE_TUY)
    elips(F @ _T(0.022 + es * 0.5, 0.0, 0.0195 + zb), (0.0200, 0.0135, 0.0150), M_FARE_TUY)
    # bas: boyundan doner (kameraya bakarken -y'ye), koklarken burun kalkar
    H = F @ _T(0.034 + es * 0.6, 0.0, 0.0205 + zb + (0.0015 * math.sin(fz) if kosuyor else 0.001)) \
        @ _R(-1.25 * bakis, 'Z') @ _R(-(0.10 * bakis + 0.16 * max(0.0, kokla)), 'Y')
    elips(H @ _T(0.010, 0.0, 0.001), (0.0145, 0.0115, 0.0115), M_FARE_TUY)
    elips(H @ _T(0.024, 0.0, -0.0015), (0.0120, 0.0062, 0.0062), M_FARE_TUY)
    elips(H @ _T(0.0355 + 0.0008 * kokla, 0.0, -0.0012), (0.0019, 0.0019, 0.0017), M_FARE_PEMBE, u=12, v=8)
    for sy in (-1.0, 1.0):
        elips(H @ _T(0.0165, sy * 0.0088, 0.0048), (0.0024, 0.0016, 0.0024), M_FARE_GOZ, u=12, v=8)
        # kulak: disa ve one donuk ince yuvarlak; ici pembe (kosarken biraz geriye yatik)
        K = H @ _T(0.003, sy * 0.0098, 0.0125) @ _R(sy * 0.95, 'Z') @ _R(-0.30 if kosuyor else 0.10, 'Y')
        elips(K, (0.0016, 0.0074, 0.0086), M_FARE_TUY, u=16, v=10)
        elips(K @ _T(0.0010, 0.0, 0.0004), (0.0010, 0.0060, 0.0071), M_FARE_KULAK, u=16, v=10)
        # biyiklar: burnun iki yanindan disa acilan dort ince tel (koklarken yukari asagi oynar)
        for i in range(4):
            oyna = 0.0035 * kokla * (1.0 if i % 2 == 0 else -1.0)
            a = H @ Vector((0.0300, sy * 0.0040, -0.0020 + 0.0011 * (i - 1.5)))
            b = H @ Vector((0.0245 + 0.0042 * i, sy * 0.0255, -0.0020 + 0.0042 * (i - 1.5) + oyna))
            cubuk(a, b, 0.00040, M_FARE_BIYIK, ad="fare_biyik", parca=6)
    # bacaklar: on ve arka ciftler ters fazda (sicrayarak kosu); sag ve sol arasinda kucuk faz farki
    for sy in (-1.0, 1.0):
        ek = 0.5 if sy > 0 else 0.0
        if kosuyor:
            px, pz = 0.024 + 0.020 * math.cos(fz + ek), max(0.0, 0.009 * math.sin(fz + ek))
            ax, az = -0.020 + 0.024 * math.cos(fz + math.pi + ek), max(0.0, 0.010 * math.sin(fz + math.pi + ek))
        else:
            px, pz, ax, az = 0.026, 0.0, -0.014, 0.0
        omuz = (0.020 + es * 0.4, sy * 0.0090, 0.0140 + zb)
        dirsek = ((omuz[0] + px) / 2.0 - 0.004, sy * 0.0090, (omuz[2] + pz) / 2.0 + 0.002)
        cubuk(N(*omuz), N(*dirsek), 0.0032, M_FARE_TUY, ad="fare", parca=8)
        cubuk(N(*dirsek), N(px, sy * 0.0090, pz + 0.0022), 0.0022, M_FARE_TUY, ad="fare", parca=8)
        elips(F @ _T(px + 0.003, sy * 0.0090, pz + 0.0018), (0.0045, 0.0026, 0.0018), M_FARE_PEMBE, u=10, v=6)
        elips(F @ _T(-0.016 - es * 0.5, sy * 0.0110, 0.0160 + zb), (0.0130, 0.0070, 0.0130), M_FARE_TUY, u=14, v=8)
        cubuk(N(-0.014 - es * 0.5, sy * 0.0120, 0.0100 + zb), N(ax - 0.006, sy * 0.0120, az + 0.0040), 0.0026, M_FARE_TUY, ad="fare", parca=8)
        elips(F @ _T(ax, sy * 0.0120, az + 0.0018), (0.0070, 0.0028, 0.0018), M_FARE_PEMBE, u=10, v=6)
    # kuyruk: incelen pembe kuyruk; kosarken yerden kalkik ve dalgali, dururken yerde kivrik
    pts, rr = [], []
    n = 14
    for i in range(n + 1):
        t = i / float(n)
        x = -0.041 - es * 0.5 - 0.0062 * i
        if kosuyor:
            y = 0.0025 * math.sin(fz * 0.5 - 0.5 * i) * t
            z = 0.0150 + zb * (1.0 - t) - 0.0040 * t + 0.0050 * math.sin(fz - 0.75 * i) * t
        else:
            y = -0.00028 * i * i
            z = max(0.0022, 0.0150 - 0.0045 * i)
        pts.append(N(x, y, max(0.0015, z)))
        rr.append(0.0024 - 0.0017 * t)
    boru(pts, rr, M_FARE_PEMBE, (0.0, 1.0, 0.0), 8, ad="fare_kuyruk")


_FM = _T(FARE_YER[0], FARE_YER[1], FARE_YER[2])
for _k in range(FARE_KOSU):
    grup("fare_%d" % _k)
    fare_ciz(_FM, kosu=2.0 * math.pi * _k / FARE_KOSU)
for _k, (_b, _kk) in enumerate(((0.45, 0.0), (1.0, 0.0), (1.0, 1.0), (1.0, -0.6))[:FARE_BAKIS]):
    grup("fare_%d" % (FARE_KOSU + _k))
    fare_ciz(_FM, None, _b, _kk)
grup("duvar")
# Farenin kamerasi: sahne kamerasinin fareye baktigi yonde, ortografik
_fh = Vector((FARE_YER[0] + FARE_KAYMA, FARE_YER[1], FARE_YER[2] + 0.045))
_fd = (_fh - Vector((CAMX, -DIST, CAMZ))).normalized()
_fs = _fd.cross(Vector((0.0, 0.0, 1.0))).normalized()
_fu = _fs.cross(_fd).normalized()
_fk = bpy.data.cameras.new("fare_kamera")
_fk.type = 'ORTHO'
_fk.ortho_scale = FARE_EN
_fk.clip_start = 0.1
_fk.clip_end = 20.0
FARE_KAM = bpy.data.objects.new("fare_kamera", _fk)
sc.collection.objects.link(FARE_KAM)
FARE_KAM.location = _fh - _fd * 2.0
FARE_KAM.rotation_euler = _fd.to_track_quat('-Z', 'Y').to_euler()
_fg = Vector(FARE_YER) - _fh
# canli.json > fare: karede farenin zemine bastigi cizgi (ustten kesir) ve govdesinin (yerel x = 0) yatay yeri
FARE_TABAN = 0.5 - _fg.dot(_fu) / (FARE_EN / 2.0)
FARE_ORTA = 0.5 + _fg.dot(_fs) / FARE_EN


def render_fare():
    """fare.png: farenin butun pozlari tek atlasta (saydam zemin; zemindeki golgesiyle). Kareler kucuk: hizli cizilir."""
    import numpy as np
    kh = max(16, int(AYAR["fare_boy"]))
    kw = kh * 2
    adet = FARE_KOSU + FARE_BAKIS
    satir = (adet + FARE_SUTUN - 1) // FARE_SUTUN
    atlas = np.zeros((satir * kh, FARE_SUTUN * kw, 4), dtype=np.float32)
    r.use_border = False
    r.use_crop_to_border = False
    r.film_transparent = True
    r.image_settings.color_mode = 'RGBA'
    r.resolution_x, r.resolution_y = kw, kh
    r.resolution_percentage = 100
    sc.cycles.samples = int(AYAR["ornek_fare"])
    sc.camera = FARE_KAM
    tamam = 0
    try:
        for k in range(adet):
            goster("fare_%d" % k)
            lamba_yak(None)
            if KUPA_SERIT is not None:
                KUPA_SERIT.hide_render = True
            yol = os.path.join(CIKTI, "fare_kare_%02d.png" % k)
            r.filepath = yol
            if TOON:
                toon_saydam_ciz(yol)
            else:
                bpy.ops.render.render(write_still=True)
            try:
                a = _oku(yol)
                if a.shape[0] == kh and a.shape[1] == kw and a.shape[2] >= 4:
                    sat, sut = k // FARE_SUTUN, k % FARE_SUTUN
                    atlas[(satir - 1 - sat) * kh:(satir - sat) * kh, sut * kw:(sut + 1) * kw, :] = a[:, :, :4]
                    tamam += 1
                else:
                    yaz("UYARI: fare karesi beklenen boyda degil:", k, a.shape)
            except Exception as e:
                yaz("UYARI: fare karesi okunamadi:", k, e)
            for f in (yol, yol + ".meta"):
                try:
                    if os.path.exists(f):
                        os.remove(f)
                except Exception:
                    pass
    finally:
        sc.camera = ko
    if tamam == adet:
        _yaz_png(atlas, os.path.join(CIKTI, "fare.png"))
        yaz("yazildi fare.png %dx%d (%d kare, %dx%d)" % (FARE_SUTUN * kw, satir * kh, adet, kw, kh))
    else:
        yaz("UYARI: fare.png yazilmadi (%d / %d kare cizildi)" % (tamam, adet))


# ------------------------------------------------------------------ kedi (fareyi kovalayan sarman yavru: kare kare)
# Arayuz (UiAlbumKedi.cs) cok seyrek, fare gectikten sonra farenin girdigi kenardan kediyi gosterir. Eskiden kedi arayuzde
# vektorle cizilen bir kuyruk ve patiydi ("cok yapay"); simdi fare gibi gercek bir model: Tools/Blender/odul_kedi.py (pozlar,
# anatomi, tuy deseni, sac parcacigi) burada sahneye kurulup kedi.png atlasina cizilir (odul_kedi.KARELER sirasiyla, SUTUN
# sutun): kuyruk 6 + pati 4 + bakis 4 + zipla 5 + donus 1 = 20 kare.
# Kedi fareden ONDE, acik zeminde durur (duvardan 1,7 m: kolilerin ve rafin onunde); sahnenin isiklariyla (lambalar yanik)
# aydinlanir, zemin golge yakalayici. Kamera sahne kamerasinin o noktaya baktigi yonde, ortografik. Kedi +x'e bakar (kuyruk
# karelerinde -x'e: disari); arayuz sag kenarda kareyi aynalar.
# Her karenin modeli cizilmeden hemen once kurulur, cizilince silinir (20 tuylu model bellekte durmasin; oteki uretimleri
# yavaslatmasin). canli.json > kedi: atlasin duzeni, karenin eni (m) ve oran, zemin cizgisi / govde yeri (karede), kedinin
# sahnedeki zemin cizgisi (zemin; 0-1) ve olcegi (m), "bakis" karesinde gozlerin yeri (karanlikta arayuz parlatir).
try:
    import odul_kedi
except Exception as _e:
    odul_kedi = None
    yaz("UYARI: odul_kedi.py ice aktarilamadi (kedi kareleri cizilmez):", _e)
KEDI_EN, KEDI_ORAN = 0.96, 0.75                   # karenin sahnedeki eni (m) ve boy / en orani
KEDI_YER = (CAMX - 0.40, -1.70, ZEMIN)            # modelin durdugu yer (acik zeminde, derzlerden uzak)
KEDI_TABAN, KEDI_ORTA = 0.88, 0.50                # karede zemin cizgisi (ustten kesir) ve govdenin (yerel x = 0) yatay yeri
_kd = (Vector(KEDI_YER) + Vector((0.0, 0.0, 0.15)) - Vector((CAMX, -DIST, CAMZ))).normalized()
_ks = _kd.cross(Vector((0.0, 0.0, 1.0))).normalized()
_ku = _ks.cross(_kd).normalized()
_kh = Vector(KEDI_YER) + _ku * ((KEDI_TABAN - 0.5) * KEDI_EN * KEDI_ORAN) - _ks * ((KEDI_ORTA - 0.5) * KEDI_EN)
_kk = bpy.data.cameras.new("kedi_kamera")
_kk.type = 'ORTHO'
_kk.ortho_scale = KEDI_EN
_kk.clip_start = 0.1
_kk.clip_end = 20.0
KEDI_KAM = bpy.data.objects.new("kedi_kamera", _kk)
sc.collection.objects.link(KEDI_KAM)
KEDI_KAM.location = _kh - _kd * 3.0
KEDI_KAM.rotation_euler = _kd.to_track_quat('-Z', 'Y').to_euler()
KEDI_EKSEN = (_kh.copy(), _ks.copy(), _ku.copy())    # karenin ortasi, sag ve yukari yonu (kedi_canli: gozlerin karedeki yeri)


def kedi_canli():
    """canli.json > kedi (render gerekmez)."""
    if odul_kedi is None:
        return None
    _u, v, m = sahne_uv(KEDI_YER[0], KEDI_YER[1], KEDI_YER[2])
    veri = dict(sutun=odul_kedi.SUTUN, satir=(odul_kedi.KARE_SAYISI + odul_kedi.SUTUN - 1) // odul_kedi.SUTUN,
                en=KEDI_EN, oran=KEDI_ORAN, taban=KEDI_TABAN, orta=KEDI_ORTA, zemin=round(v, 5), m=round(m, 5))
    for ad_, n_ in odul_kedi.KARELER:
        veri[ad_] = n_
    try:
        goz = []
        for g_ in odul_kedi.goz_yerleri("bakis", 0):
            p_ = Vector(KEDI_YER) + Vector((float(g_[0]), float(g_[1]), float(g_[2]))) - KEDI_EKSEN[0]
            goz.append((0.5 + p_.dot(KEDI_EKSEN[1]) / KEDI_EN, 0.5 - p_.dot(KEDI_EKSEN[2]) / (KEDI_EN * KEDI_ORAN)))
        if len(goz) == 2:
            goz.sort()
            veri.update(gozX0=round(goz[0][0], 5), gozY0=round(goz[0][1], 5), gozX1=round(goz[1][0], 5), gozY1=round(goz[1][1], 5))
    except Exception as e:
        yaz("UYARI: kedinin goz yerleri hesaplanamadi:", e)
    return veri


def kedi_toon_boya(yol, nesneler):
    """Toon kedinin tuylu parcalarini kendi paletiyle boyar (3. tur; neden: AYAR > kedi_toon_palet). yol'daki toon cizimin
    (gozler, burun, biyiklar, zemindeki golge ondan kalir) ustune: ayni kamerayla hizli bir "veri" cizimi (tuylu parcalar isik
    yayan veri malzemesiyle: cizgi, krem, isik; otekiler maske; sahnenin geri kalani gizli; 'Standard' donusum, pozlama 0,
    gurultu giderici kapali) -> odul_kedi.toon_boya -> yol'a yazilir. Butun ayarlar cikista eski haline doner."""
    import numpy as np
    tuy = odul_kedi.kedi_malzemeleri(bpy)["tuy"]
    veri = odul_kedi.veri_malzemesi(bpy)
    kume = set(o.name for o in nesneler)
    degisen, maskeli, gizlenen = [], [], []
    vs = sc.view_settings
    onceki = dict(vt=vs.view_transform, poz=vs.exposure, gama=vs.gamma, look=vs.look, ornek=sc.cycles.samples, yol=r.filepath)
    try:
        onceki["dn"] = sc.cycles.use_denoising
    except Exception:
        onceki["dn"] = None
    gecici = os.path.join(CIKTI, "kedi_veri_gecici.png")
    try:
        A = _oku(yol)
        for o in nesneler:
            try:
                ms = o.data.materials
                if len(ms) > 0 and ms[0] is not None and ms[0].name == tuy.name:
                    ms[0] = veri
                    degisen.append(o)
                else:
                    o.is_holdout = True
                    maskeli.append(o)
            except Exception as e:
                yaz("UYARI kedi veri cizimi: nesne hazirlanamadi:", o.name, e)
        for o in sc.objects:
            if o.name not in kume and o.type not in ('CAMERA', 'LIGHT') and not o.hide_render:
                o.hide_render = True
                gizlenen.append(o)
        for ad_, deger in (("view_transform", 'Standard'), ("look", 'None'), ("exposure", 0.0), ("gamma", 1.0)):
            try:
                setattr(vs, ad_, deger)
            except Exception:
                pass
        try:
            sc.cycles.use_denoising = False
        except Exception:
            pass
        sc.cycles.samples = 48
        r.film_transparent = True
        r.image_settings.color_mode = 'RGBA'
        r.filepath = gecici
        bpy.ops.render.render(write_still=True)
        D = _oku(gecici)
        if D.shape[:2] == A.shape[:2] and D.shape[2] >= 4:
            _yaz_png(odul_kedi.toon_boya(D[:, :, :4], A), yol)
        else:
            yaz("UYARI kedi veri cizimi beklenen boyda degil; kare sahnenin toon gecisiyle kaldi:", D.shape, A.shape)
    except Exception:
        import traceback as _tb
        yaz("UYARI kedi: palet boyamasi yapilamadi; kare sahnenin toon gecisiyle kaldi\n" + _tb.format_exc())
    finally:
        for o in degisen:
            try:
                o.data.materials[0] = tuy
            except Exception:
                pass
        for o in maskeli:
            try:
                o.is_holdout = False
            except Exception:
                pass
        for o in gizlenen:
            o.hide_render = False
        for ad_, deger in (("view_transform", onceki["vt"]), ("look", onceki["look"]), ("exposure", onceki["poz"]), ("gamma", onceki["gama"])):
            try:
                setattr(vs, ad_, deger)
            except Exception:
                pass
        if onceki["dn"] is not None:
            try:
                sc.cycles.use_denoising = onceki["dn"]
            except Exception:
                pass
        sc.cycles.samples = onceki["ornek"]
        r.filepath = onceki["yol"]
        for f in (gecici, gecici + ".meta"):
            try:
                if os.path.exists(f):
                    os.remove(f)
            except Exception:
                pass


def render_kedi():
    """kedi.png: kedinin butun pozlari tek atlasta (saydam zemin; zemindeki golgesiyle). Her kare: model kurulur, cizilir, silinir."""
    global _grup
    import numpy as np
    if odul_kedi is None:
        yaz("UYARI: kedi.png cizilmedi (odul_kedi.py yok)")
        return
    kh = max(32, int(AYAR["kedi_boy"]))
    kw = 2 * int(round(kh / KEDI_ORAN / 2.0))
    kareler = odul_kedi.kare_listesi()
    adet, sutun = len(kareler), odul_kedi.SUTUN
    satir = (adet + sutun - 1) // sutun
    atlas = np.zeros((satir * kh, sutun * kw, 4), dtype=np.float32)
    r.use_border = False
    r.use_crop_to_border = False
    r.film_transparent = True
    r.image_settings.color_mode = 'RGBA'
    r.resolution_x, r.resolution_y = kw, kh
    r.resolution_percentage = 100
    sc.cycles.samples = int(AYAR["ornek_kedi"])
    sc.camera = KEDI_KAM
    onceki_grup = _grup
    yer = _T(KEDI_YER[0], KEDI_YER[1], KEDI_YER[2])
    tamam = 0
    try:
        for i, (ad_, k_) in enumerate(kareler):
            g = "kedi_%d" % i
            grup(g)
            t0 = time.time()
            try:
                odul_kedi.kedi_kur(bpy, bmesh, Matrix, yer, ad_, k_, kaydet, AYAR, TOON, yaz)
            except Exception:
                import traceback as _tb
                yaz("UYARI: kedi karesi kurulamadi:", ad_, k_, "\n" + _tb.format_exc())
            goster(g)
            lamba_yak(None)
            if KUPA_SERIT is not None:
                KUPA_SERIT.hide_render = True
            yol = os.path.join(CIKTI, "kedi_kare_%02d.png" % i)
            r.filepath = yol
            try:
                if TOON:
                    # kediye ozel kademeler (uc kademe, sicak golge); sahnenin kademeleri cizimden sonra geri konur
                    sahne_ayar = dict((k__, AYAR.get(k__)) for k__ in ('toon_kademe', 'toon_taban', 'toon_golge_renk'))
                    try:
                        if AYAR.get("kedi_toon_kademe") and sahne_ayar['toon_kademe'] is not None \
                                and len(AYAR["kedi_toon_kademe"]) == len(sahne_ayar['toon_kademe']):
                            AYAR['toon_kademe'] = AYAR["kedi_toon_kademe"]
                        AYAR['toon_taban'] = (0.0, 0.0, 0.0)                       # en koyu renge lavanta taban eklenmez
                        if AYAR.get("kedi_golge_renk"):
                            AYAR['toon_golge_renk'] = AYAR["kedi_golge_renk"]
                        toon_saydam_ciz(yol)
                    finally:
                        for k__, v__ in sahne_ayar.items():
                            AYAR[k__] = v__
                    if AYAR.get("kedi_toon_palet", True):
                        kedi_toon_boya(yol, list(GRUP.get(g, ())))
                else:
                    bpy.ops.render.render(write_still=True)
                a = _oku(yol)
                if a.shape[0] == kh and a.shape[1] == kw and a.shape[2] >= 4:
                    sat, sut = i // sutun, i % sutun
                    atlas[(satir - 1 - sat) * kh:(satir - sat) * kh, sut * kw:(sut + 1) * kw, :] = a[:, :, :4]
                    tamam += 1
                else:
                    yaz("UYARI: kedi karesi beklenen boyda degil:", i, a.shape)
            except Exception as e:
                yaz("UYARI: kedi karesi cizilemedi / okunamadi:", i, e)
            for f in (yol, yol + ".meta"):
                try:
                    if os.path.exists(f):
                        os.remove(f)
                except Exception:
                    pass
            # model silinir (orguleriyle): sonraki kare temiz sahnede kurulur
            for o in GRUP.pop(g, []):
                try:
                    me = o.data
                    bpy.data.objects.remove(o, do_unlink=True)
                    if me is not None and me.users == 0:
                        bpy.data.meshes.remove(me)
                except Exception:
                    pass
            yaz("kedi karesi %d / %d (%s %d) %.0f sn" % (i + 1, adet, ad_, k_, time.time() - t0))
    finally:
        sc.camera = ko
        _grup = onceki_grup
    if tamam == adet:
        _yaz_png(atlas, os.path.join(CIKTI, "kedi.png"))
        yaz("yazildi kedi.png %dx%d (%d kare, %dx%d)" % (sutun * kw, satir * kh, adet, kw, kh))
    else:
        yaz("UYARI: kedi.png yazilmadi (%d / %d kare cizildi)" % (tamam, adet))


# Farenin ONUNDEKI esyalar (ortme yamasi). Fare artik sahnenin bir kenarindan girip oteki kenarindan cikar (eskiden kovanin
# saginda belirip rafin solunda, acikta kayboluyordu): yolda kolilerin, supurgenin, kovanin ve rafin on dikmelerinin / alt
# tablasinin ARKASINDAN gecer. Arayuzde fare tek bir duz kare; onu dogru ortmek icin sahnenin o seridinde fareden ONDE duran her
# seyin bir kopyasi farenin ustune konur:
#   fare_on.png          - seridin (canli.json > fareOn; sahnenin butun eni, farenin karesinin yuksekligi + pay) yalniz ONDEKI
#                          esyalari: renkler diskteki sahne.png'den (arka planla piksel piksel ayni), alfa = ortme maskesi.
#                          Maske ayni kamerayla, saydam zeminde cizilir: farenin arkasinda kalan her sey (duvar, supurgelik,
#                          rafin duvar dibindeki arka dikmeleri) ve zemin gizlenir, geriye ondekilerin silueti kalir.
#   fare_on_isik_<s>.png - ayni serit, isik_<s>.png'nin (sayfa lambasinin katmani) maskeyle carpilmis hali: lamba yanarken
#                          ondeki esyalar da arka plandaki gibi aydinlanir (arayuz katmanla ayni saydamlikta koyar). Maskenin
#                          icinde isik yoksa dosya yazilmaz (varsa silinir).
# Arayuz bunlari yalniz fare gecerken gosterir (UiAlbumFare.cs). "fare", "sahne" ya da "isik" istenince (ve tam uretimde)
# isik katmanlarindan SONRA uretilir: diskteki sahne.png ve isik_*.png guncel olmali.
FARE_ON_PAY = 8            # seridin farenin karesinin ustunde / altinda aldigi pay (sahne pikseli)
FARE_ON_ESIK = 0.02        # bundan kucuk alfa atilir (render gurultusu)


def fare_on_kutusu():
    """Ortme yamasinin sahne.png'deki dikdortgeni (sahne pikseli, sol ustten): butun en, farenin karesinin yuksekligi + pay."""
    _u, v, m = sahne_uv(FARE_YER[0], FARE_YER[1], FARE_YER[2])
    kh = FARE_EN / 2.0 * m * SG                      # karenin sahnedeki yuksekligi (piksel)
    y0 = int(math.floor(v * SY - FARE_TABAN * kh)) - FARE_ON_PAY
    y1 = int(math.ceil(v * SY + (1.0 - FARE_TABAN) * kh)) + FARE_ON_PAY
    return 0, max(0, y0), SG, min(SY, y1)


def _fare_arkasi():
    """Ortme maskesinde gizlenecek nesneler: butunuyle farenin arkasinda kalanlar (kameraya en yakin noktasi farenin on yanindan
    geride: duvar, yagli boya, supurgelik, rafin arka dikmeleri) ve zemin (ustu doseme hizasinda: beton, derzler)."""
    import numpy as np
    try:
        bpy.context.view_layer.update()
    except Exception:
        pass
    esik_y = FARE_YER[1] - 0.020
    out = []
    for g in ("duvar", "oda", "lamba"):
        for o in GRUP.get(g, ()):
            try:
                if o.type == 'MESH' and len(o.data.vertices) > 0:
                    n = len(o.data.vertices)
                    a = np.empty(n * 3, dtype=np.float32)
                    o.data.vertices.foreach_get("co", a)
                    mw = np.array(o.matrix_world, dtype=np.float32)
                    w = a.reshape(n, 3) @ mw[:3, :3].T + mw[:3, 3]
                    ymin, zmax = float(w[:, 1].min()), float(w[:, 2].max())
                else:
                    ks = [o.matrix_world @ Vector(k) for k in o.bound_box]
                    ymin, zmax = min(k.y for k in ks), max(k.z for k in ks)
            except Exception as e:
                yaz("olculemedi (ortme maskesinde gorunur kalir):", o.name, e)
                continue
            if ymin > esik_y or zmax <= ZEMIN + 0.003:
                out.append(o)
    return out


def render_fare_on():
    """fare_on.png ve fare_on_isik_<s>.png (bkz. yukarida "Farenin ONUNDEKI esyalar")."""
    import numpy as np
    kutu_px = fare_on_kutusu()
    x0, y0, x1, y1 = kutu_px
    taban = taban_oku()
    if taban is None or y1 - y0 < 8:
        yaz("fare ortme yamasi atlandi (sahne.png yok ya da serit sahnenin disinda)")
        return
    goster("sahne")
    lamba_yak(set())
    gizli = [o for o in _fare_arkasi() if not o.hide_render]
    for o in gizli:
        o.hide_render = True
    _kirpinti_ayarla(kutu_px, AYAR["ornek_fare"])
    r.film_transparent = True
    yol = os.path.join(CIKTI, "fare_on.png")
    r.filepath = yol
    try:
        bpy.ops.render.render(write_still=True)
    finally:
        for o in gizli:
            o.hide_render = False
        r.use_border = False
        r.film_transparent = False
    try:
        a = _oku(yol)
        h, w = y1 - y0, x1 - x0
        if a.shape[0] != h or a.shape[1] != w or a.shape[2] < 4:
            yaz("UYARI: fare ortme maskesi beklenen boyda degil (yama yazilmadi):", a.shape)
            _eski_sil("fare_on.png")
            return
        maske = a[:, :, 3].astype(np.float32)
        maske = np.where(maske < FARE_ON_ESIK, 0.0, maske)
        cik = np.empty((h, w, 4), dtype=np.float32)
        cik[:, :, :3] = taban[SY - y1:SY - y0, x0:x1, :3]
        cik[:, :, 3] = maske
        _yaz_png(cik, yol)
        yaz("yazildi fare_on.png %dx%d (ortulen alan %%%.1f, %d nesne gizlendi)" % (w, h, 100.0 * float((maske > 0.5).mean()), len(gizli)))
    except Exception as e:
        yaz("UYARI: fare ortme yamasi islenemedi:", e)
        _eski_sil("fare_on.png")
        return
    # sayfa lambalarinin isik katmanlarinin ayni seridi (maskeyle carpilmis)
    for s_no in sorted(T["isik"]):
        dosya = "fare_on_isik_%d.png" % s_no
        yazildi = False
        kp = isik_dikdortgeni(s_no)
        iyol = os.path.join(CIKTI, "isik_%d.png" % s_no)
        if kp is not None and os.path.exists(iyol):
            try:
                kat = _oku(iyol)
                ix0, iy0, ix1, iy1 = kp
                kx0, kx1, ky0, ky1 = max(x0, ix0), min(x1, ix1), max(y0, iy0), min(y1, iy1)
                if kat.shape[0] == iy1 - iy0 and kat.shape[1] == ix1 - ix0 and kat.shape[2] >= 4 and kx1 > kx0 and ky1 > ky0:
                    tam = np.zeros((h, w, 4), dtype=np.float32)
                    # satirlar alttan yukari: sahne satiri y, (dikdortgenin alti - 1 - y). satira duser
                    tam[y1 - ky1:y1 - ky0, kx0 - x0:kx1 - x0, :] = kat[iy1 - ky1:iy1 - ky0, kx0 - ix0:kx1 - ix0, :4]
                    tam[:, :, 3] *= maske
                    if float(tam[:, :, 3].max()) >= FARE_ON_ESIK:
                        _yaz_png(tam, os.path.join(CIKTI, dosya))
                        yaz("yazildi", dosya)
                        yazildi = True
                elif kx1 > kx0 and ky1 > ky0:
                    yaz("UYARI: isik katmani tablodaki boyda degil, fare ortme isigi yazilmadi:", os.path.basename(iyol), kat.shape)
            except Exception as e:
                yaz("UYARI: fare ortme isigi islenemedi:", dosya, e)
        if not yazildi:
            _eski_sil(dosya)


def aglar():
    """canli.json > aglar: orumcek aglarinin tutundugu koseler (arayuz cizer: UiAlbumAg.cs). Her ag bir kosede acilan yelpaze:
    x, y kosenin yeri (0-1), (ax, ay) ve (bx, by) kosenin iki kolunun ucu (koseye gore, resmin eni / boyu kesri), m olcek.
    Yerler: solda buatin altinda yatay boruyla inen boru arasi; sagdaki lambanin buati ile tavan arasi; rafin ust tablasinin
    altinda on dikmenin kosesi; supurge sapinin duvara dayandigi yer."""
    def ag(o, p1, p2):
        u, v, m = sahne_uv(o[0], o[1], o[2])
        u1, v1, _m = sahne_uv(p1[0], p1[1], p1[2])
        u2, v2, _m = sahne_uv(p2[0], p2[1], p2[2])
        return dict(x=round(u, 5), y=round(v, 5), m=round(m, 5), ax=round(u1 - u, 5), ay=round(v1 - v, 5), bx=round(u2 - u, 5), by=round(v2 - v, 5))

    out = [ag((ANAHTAR_X + 0.05, BORU_Y, BORU_Z - 0.05), (ANAHTAR_X + 0.22, BORU_Y, BORU_Z - 0.011), (ANAHTAR_X + 0.009, BORU_Y, BORU_Z - 0.28))]
    if LAMBALAR:
        wx = LAMBALAR[max(LAMBALAR)][0][0]
        out.append(ag((wx + 0.04, BORU_Y, BORU_Z + 0.011), (wx + 0.25, BORU_Y, BORU_Z + 0.011), (wx + 0.075, DUVAR_Y, TAVAN)))
    rx = X(DW) + 0.17 + 0.03
    out.append(ag((rx, -0.50, KUPA_Z - 0.032), (rx + 0.17, -0.50, KUPA_Z - 0.032), (rx, -0.50, KUPA_Z - 0.032 - 0.12)))
    tepe = Vector((SUPURGE[0] - 0.05, DUVAR_Y - 0.016, ZEMIN + 1.34))
    sap = (Vector((SUPURGE[0], SUPURGE[1], ZEMIN + 0.09)) - tepe).normalized()
    out.append(ag(tuple(tepe), tuple(tepe + sap * 0.21), (tepe.x + 0.12, DUVAR_Y, tepe.z - 0.075)))
    return out


def orumcek_yerleri():
    """canli.json > orumcekYerler / orumcekBolgeler: orumcegin cikip girebildigi yerler ve duvarda yuruyebildigi bolgeler
    (arayuz: UiAlbumOrumcek.cs). Eskiden tek bir nokta vardi (canli.json > orumcek): hep ayni yerden inip cikiyordu.
    Yer: x, y (sahnede 0-1), m (olcek), kenar (orumcegi gizleyen kenarin gorunen yani: 0 asagisi gorunur [borunun / panonun /
    takvimin alti], 1 yukarisi [supurgeligin ustu], 2 sagi [sol kenar, panonun sag kenari], 3 solu), bolge (icinde oldugu
    bolgelerin bit maskesi; 0: yalniz ipe asilir), ip (buradan sarkabilecegi en uzun ip, m; 0: sarkmaz).
    Bolge: bos duvar dikdortgeni (x0, y0, x1, y1; 0-1). Orumcek ayni bolgedeki iki yer arasinda duz yurur; komsu (ust uste
    binen) bolgeler arasinda kesisimin ortasindan gecer. Bolgeler panolarin ve esyalarin DISINDA: sol duvar, sag duvar,
    panolarin altindaki yagli boya kusagi, panolarin arasindaki dar seritler, son panoyla raf arasindaki serit."""
    def uv(x, z, y=DUVAR_Y):
        u, v, m = sahne_uv(x, y, z)
        return u, v, m

    by, bz = BORU_Y, BORU_Z - 0.011
    panolar = [(X(bx), X(bx + bg)) for (bx, bg) in BOLMELER if bx >= 0 and bx + bg <= DW]
    if not panolar:
        return [], []
    pz1, pz0 = Z(KAT["pano_ust"]), Z(KAT["pano_alt"])
    v_boru = uv(0.0, bz, by)[1]
    v_sup = uv(0.0, ZEMIN + SUP_H)[1]
    v_pano_alt = uv(0.0, pz0, -0.012)[1]
    u_pano_sol = uv(panolar[0][0], 0.0, -0.012)[0]
    u_pano_sag = uv(panolar[-1][1], 0.0, -0.012)[0]
    raf_x, raf_y = X(DW) + 0.17, DUVAR_Y - 0.03
    u_raf = uv(raf_x, ZEMIN + 0.25, raf_y)[0]
    bolgeler = [
        dict(x0=0.0, y0=uv(0.0, 0.47)[1], x1=u_pano_sol, y1=uv(0.0, ZEMIN + 0.50)[1]),          # 0 sol duvar
        dict(x0=u_pano_sag, y0=v_boru, x1=1.0, y1=uv(0.0, ZEMIN + 1.20)[1]),                    # 1 sag duvar (rafin ustu)
        dict(x0=uv(SOL + 1.10, 0.0)[0], y0=v_pano_alt, x1=u_raf, y1=v_sup),                     # 2 alt kusak
        dict(x0=u_pano_sag, y0=v_boru, x1=u_raf, y1=v_sup),                                     # 3 son pano ile raf arasi
    ]
    for (a_, b_) in zip(panolar, panolar[1:]):                                                  # 4.. panolarin arasi
        bolgeler.append(dict(x0=uv(a_[1], 0.0, -0.012)[0], y0=v_boru, x1=uv(b_[0], 0.0, -0.012)[0], y1=v_sup))
    bolgeler = [dict((k_, round(v_, 5)) for k_, v_ in b_.items()) for b_ in bolgeler]

    def maske(u, v):
        m_ = 0
        for i_, b_ in enumerate(bolgeler):
            if b_["x0"] - 1e-4 <= u <= b_["x1"] + 1e-4 and b_["y0"] - 1e-4 <= v <= b_["y1"] + 1e-4:
                m_ |= 1 << i_
        return m_

    yerler = []

    def yer(x, z, kenar, ip=0.0, y=DUVAR_Y, u=None):
        uu, vv, mm = uv(x, z, y)
        if u is not None:
            uu = u
        yerler.append(dict(x=round(uu, 5), y=round(vv, 5), m=round(mm, 5), kenar=kenar, bolge=maske(uu, vv), ip=ip))

    # borunun alti: eski nokta (solda), panolarin arasi, son panonun sagi, afisin ustu
    yer(SOL + 0.50, bz, 0, 0.34, by)
    for (a_, b_) in zip(panolar, panolar[1:]):
        yer((a_[1] + b_[0]) / 2.0, bz, 0, 0.34, by)
    yer(X(DW) + 0.22, bz, 0, 0.40, by)
    yer(X(DW) + 0.62, bz, 0, 0.30, by)
    # sol duvar: sahnenin sol kenari, takvimin alti, ilk panonun sol kenari
    yer(SOL, 0.15, 2, u=0.0)
    yer(SOL + 0.88, 0.30 - TAKVIM_H / 2.0, 0)
    yer(panolar[0][0], -0.25, 3, y=-0.012)
    # sag duvar: son panonun sag kenari, afisin sol kenari, sahnenin sag kenari
    yer(panolar[-1][1], 0.0, 2, y=-0.012)
    yer(X(DW) + 0.55 - 0.21, 0.30, 3)
    yer(SOL + WM, 0.75, 3, u=1.0)
    # alt kusak: panolarin alti, supurgeligin ustu (iki yerde), rafin arka dikmesi
    for (a_, b_) in panolar:
        yer(a_ + (b_ - a_) * 0.42, pz0, 0, y=-0.012)
    yer(CAMX - 0.35, ZEMIN + SUP_H, 1)
    yer(CAMX + 1.05, ZEMIN + SUP_H, 1)
    yer(raf_x, ZEMIN + 0.25, 3, y=raf_y)
    return yerler, bolgeler


def canli_yaz():
    """canli.json: arayuzun hareketli katmanlarinin tutundugu yerler (render gerekmez)."""
    tupler = []
    for s_no, (m_, yt_) in sorted(LAMBALAR.items()):
        a = fl_nokta(m_, -(yt_ - 0.014), 0.0, FL_TUP_N)
        b = fl_nokta(m_, yt_ - 0.014, 0.0, FL_TUP_N)
        u0, v0, mm = sahne_uv(a[0], a[1], a[2])
        u1, v1, mm = sahne_uv(b[0], b[1], b[2])
        dv = FL_TUP_R * mm * SG / float(SY)
        tupler.append(dict(x0=round(u0, 5), y0=round(v0 - dv, 5), x1=round(u1, 5), y1=round(v1 + dv, 5)))
    _a = math.radians(40.0)             # kupanin dudaginda, sol onde: floresanin yansidigi kucuk parlak nokta
    veri = dict(canli=dict(
        anahtar=_kutu_uv(ANAHTAR_X - 0.05, ANAHTAR_Z[0], ANAHTAR_X + 0.05, ANAHTAR_Z[1], ANAHTAR_Y),
        tus=_kutu_uv(ANAHTAR_X - 0.015, ANAHTAR_TUS_Z[0], ANAHTAR_X + 0.015, ANAHTAR_TUS_Z[1], ANAHTAR_Y - 0.009),
        gosterge=_kutu_uv(ANAHTAR_X - GOSTERGE_R[0], GOSTERGE_Z - GOSTERGE_R[1], ANAHTAR_X + GOSTERGE_R[0], GOSTERGE_Z + GOSTERGE_R[1],
                          ANAHTAR_Y - 0.003),
        yama=_kesir_kutu(anahtar_kutusu()),
        tupler=tupler,
        kupa=_nokta_uv(KUPA[0] - 0.0885 * KUPA_K * math.sin(_a), KUPA[1] - 0.0885 * KUPA_K * math.cos(_a), KUPA_UST - 0.002 * KUPA_K),
        kupaYama=_kesir_kutu(kupa_kutusu()),
        kupaLamba=list(KUPA_KAPSAYAN),
        orumcek=_nokta_uv(SOL + 0.50, BORU_Y, BORU_Z - 0.011),
        fareSol=_nokta_uv(SOL + 1.16, DUVAR_Y - 0.05, ZEMIN),
        fareSag=_nokta_uv(X(DW) + 0.10, DUVAR_Y - 0.05, ZEMIN),
        aglar=aglar(),
        fare=dict(kosu=FARE_KOSU, bakis=FARE_BAKIS, sutun=FARE_SUTUN, satir=(FARE_KOSU + FARE_BAKIS + FARE_SUTUN - 1) // FARE_SUTUN,
                  en=FARE_EN, taban=round(FARE_TABAN, 5), orta=round(FARE_ORTA, 5)),
        fareOn=_kesir_kutu(fare_on_kutusu()),
    ))
    try:
        veri["canli"]["orumcekYerler"], veri["canli"]["orumcekBolgeler"] = orumcek_yerleri()
    except Exception as e:
        yaz("UYARI: canli.json > orumcekYerler yazilamadi:", e)
    try:
        _kv = kedi_canli()
        if _kv:
            veri["canli"]["kedi"] = _kv
    except Exception as e:
        yaz("UYARI: canli.json > kedi yazilamadi:", e)
    if GRUP.get("ust"):
        try:
            veri["canli"]["ust"] = ustk_canli()      # ust kisim nesnelerinin yerleri (UiAlbumUstSahne.cs)
        except Exception as e:
            yaz("UYARI: canli.json > ust yazilamadi:", e)
    if len(TAKVIM_KOSE) == 4:
        # gunun yapraginin yazi alani: sol ust (a), sag ust (b), sag alt (c), sol alt (d)
        tk = {}
        for ad_, p_ in zip("abcd", TAKVIM_KOSE):
            u_, v_, _m = sahne_uv(p_.x, p_.y, p_.z)
            tk[ad_ + "x"], tk[ad_ + "y"] = round(u_, 5), round(v_, 5)
        veri["canli"]["takvim"] = tk
    yol = os.path.join(CIKTI, "canli.json")
    with open(yol, "w", encoding="utf-8") as fh:
        json.dump(veri, fh, indent=1, sort_keys=True)
        fh.write("\n")
    yaz("yazildi canli.json")


def _kirpinti_ayarla(kutu_px, ornek):
    """Sahneyle ayni kamera ve cozunurlukte, yalniz verilen sahne pikseli dikdortgenini cizecek render ayarlari (opak, RGBA)."""
    x0, y0, x1, y1 = kutu_px
    r.film_transparent = False
    r.image_settings.color_mode = 'RGBA'
    r.resolution_x, r.resolution_y = SG, SY
    r.use_border = True
    r.use_crop_to_border = True
    r.border_min_x, r.border_max_x = (x0 + 0.01) / SG, (x1 + 0.01) / SG
    r.border_min_y, r.border_max_y = (SY - y1 + 0.01) / SY, (SY - y0 + 0.01) / SY
    sc.cycles.samples = int(ornek)


def _anahtar_konum(kapali):
    """Anahtarin iki konumu: tus ve gosterge mercegi (acikken sonuk, kapaliyken yanik) ve gostergenin sizan isigi."""
    ANAHTAR_TUS["acik"].hide_render = kapali
    ANAHTAR_TUS["kapali"].hide_render = not kapali
    GOSTERGE["sonuk"].hide_render = kapali
    GOSTERGE["yanik"].hide_render = not kapali
    GOSTERGE_ISIK.hide_render = not kapali


def render_anahtar():
    """anahtar_kapali.png: sahne.png ile ayni kosullarda (butun lambalar sonuk), tus KAPALI konumdayken anahtarin cevresi;
    gosterge penceresi turuncu yanar ve kapaga, duvara hafifce sizar."""
    import numpy as np
    x0, y0, x1, y1 = anahtar_kutusu()
    if x1 - x0 < 4 or y1 - y0 < 4:
        yaz("anahtar yamasi atlandi (sahnenin disinda)")
        return
    goster("sahne")
    lamba_yak(set())
    _anahtar_konum(True)
    _kirpinti_ayarla((x0, y0, x1, y1), AYAR["ornek_sahne"])
    yol = os.path.join(CIKTI, "anahtar_kapali.png")
    r.filepath = yol
    try:
        if TOON:
            toon_yama_ciz(yol, (x0, y0, x1, y1), True)
        else:
            bpy.ops.render.render(write_still=True)
    finally:
        _anahtar_konum(False)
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


def _eski_sil(dosya):
    for f in (dosya, dosya + ".meta"):
        try:
            fy = os.path.join(CIKTI, f)
            if os.path.exists(fy):
                os.remove(fy)
                yaz("eski dosya silindi:", f)
        except Exception as e:
            yaz("silinemedi:", f, e)


def render_kupa():
    """kupa_isik.png ve kupa_karanlik.png (bkz. yukarida "Kupa ve isik"): ikisi de sahne.png'nin kupa dikdortgeninden fark
    (diskteki sahne.png guncel olmali)."""
    kutu_px = kupa_kutusu()
    x0, y0, x1, y1 = kutu_px
    if x1 - x0 < 8 or y1 - y0 < 8:
        yaz("kupa yamalari atlandi (sahnenin disinda)")
        return
    # 1) lambalar yanarken: kupayi kapsamayan lambalar + yansima seridi
    diger = set(s_no for s_no in (set(SAYFA_ISIK) | set(LAMBA_TUP)) if s_no not in KUPA_KAPSAYAN)
    if diger:
        goster("sahne")
        lamba_yak(diger)
        if KUPA_SERIT is not None:
            KUPA_SERIT.hide_render = False
        _kirpinti_ayarla(kutu_px, AYAR["ornek_isik"])
        yol = os.path.join(CIKTI, "kupa_isik.png")
        r.filepath = yol
        try:
            if TOON:
                toon_yama_ciz(yol, kutu_px)
            else:
                bpy.ops.render.render(write_still=True)
        finally:
            r.use_border = False
        try:
            isik_katmani_yaz(yol, kutu_px, KUPA_YUMUSAK, KUPA_ESIK)
        except Exception as e:
            yaz("UYARI: kupa isik yamasi islenemedi (opak kirpinti olarak kaldi):", e)
        yaz("yazildi kupa_isik.png %dx%d" % (x1 - x0, y1 - y0))
    else:
        _eski_sil("kupa_isik.png")
    # 2) isiklar kapaliyken: yansima sonmus, soldan cok zayif turuncu kenar isigi
    goster("sahne")
    lamba_yak(set())
    for o in YANSIMA_PANEL:
        o.hide_render = True
    KUPA_KENAR.hide_render = float(AYAR["kupa_kenar"]) <= 0
    _kirpinti_ayarla(kutu_px, AYAR["ornek_sahne"])
    yol = os.path.join(CIKTI, "kupa_karanlik.png")
    r.filepath = yol
    try:
        if TOON:
            toon_yama_ciz(yol, kutu_px)
        else:
            bpy.ops.render.render(write_still=True)
    finally:
        for o in YANSIMA_PANEL:
            o.hide_render = False
        KUPA_KENAR.hide_render = True
        r.use_border = False
    try:
        isik_katmani_yaz(yol, kutu_px, KUPA_YUMUSAK, KUPA_ESIK)
    except Exception as e:
        yaz("UYARI: kupa karanlik yamasi islenemedi (opak kirpinti olarak kaldi):", e)
    yaz("yazildi kupa_karanlik.png %dx%d" % (x1 - x0, y1 - y0))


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


def gizli_panel(ad, guc, renk=(1.0, 0.95, 0.88), yumusak=False):
    """Kameraya, dagilan isiga ve golgeye gorunmeyen; yalniz metalde ve camda yansiyan parlak panel (1 x 1, olcekle boyutlanir).
    yumusak: parlakligi eninin ortasindan kenarlarina dogru soner (odulun ustunden gecen parilti keskin bir bant olmasin)."""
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
    if yumusak:
        _serit_sonme(nt, em, guc, 0.03)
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
    YK["parlama"] = gizli_panel("yakin_parlama", float(AYAR["parlama_guc"]), (1.0, 0.97, 0.9), yumusak=True)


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
    if TOON:
        toon_yakin_ciz(yol)
    else:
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
    if taban is not None and TOON:
        try:
            toon_parlama_yaz(od, taban, n)      # toon'da yansima yok: parilti cizimle (render'siz)
        except Exception as e:
            yaz("UYARI: toon parlama katmanlari yazilamadi:", e)
    elif taban is not None:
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


# ------------------------------------------------------------------ toon stili (KURYE_ODUL_STIL=toon; deneme)
# Ayni sahnenin, ana menu garajinin toon denemesiyle (ana_menu_garaj.py > "toon stili", tur 3) ayni tarzda ikinci hali: duz renkli
# yuzeyler (desenli malzemeler kendi desenleriyle, parlakligi birkac kademeye indirilmis), isik SERT kademeler, golgeler siyah
# degil lacivert-mor, yansima / cam / yumusak gecis yok. Kenar disleri ve gren arayuzun firca filtresinden gelir. Cikti AYRI
# klasore (Resources/UI/OdulDuvariToon/; dosya adlari ayni), orijinal render'a dokunulmaz; yerlesim.txt orijinal klasorden okunur.
#
# YONTEM (Cycles'ta kalir; her cizim birden fazla gecisten numpy ile birlestirilir; gecisler TOON_TMP'ye yazilir):
#   RENK : butun malzemeler kendi temel renklerini / desenlerini isik olarak yayar (isik, golge, yansima yok; sekme 0, az ornek).
#   ISIK : butun yuzeyler ayni mat beyaz (kose ve nesne altlarinda AO ile koyulasir: temas golgesi); sahnenin isiklari aynen.
#          Isik yayanlar (yanan tup, anahtarin gostergesi) kameraya macenta gorunur: kademe rengi onlara uygulanmaz.
#   SONUC = RENK x kademe(ISIK'in parlakligi). Isik cizimi esiklemeden once ~2 piksel bulaniklastirilir (sinir yine keskin).
# Bu duvarda sahnenin iki hali var (lambalar sonuk: los gun isigi; sayfa lambasi yanik: parlak pano). Ikisi AYNI esiklerle
# kademelenir ki isik katmanlari (yanik - sonuk farki) yalniz gercekten degisen yerde kalsin: ALTI kademe. Alttaki dort kademe
# sonuk sahnenin dagilimindan (toon_yuzde), ustteki iki esik butun lambalar yanarkenki dagilimin ust kismindan (toon_yuzde_ust).
# Sonuk oda alt dort kademede kalir (los ama ayrintili), lambanin yikadigi pano ust kademelere cikar (isik seritler halinde iner).
# Esikler ve isik ciziminin pozlamasi uretimin basinda dusuk cozunurluklu iki olcum cizimiyle bulunur (toon_hazirla;
# TOON_TMP/toon_esik.json'a yazilir, yalniz-parca kipinde oradan okunur): beyaz yuzeyli isik cizimi orijinal pozlamada patlar.
# Ciktilara gore:
#   sahne.png                  RENK + ISIK (tam kare). Gecisleri TOON_TMP/taban_renk.png, taban_isik.png olarak saklanir.
#   isik_<s>.png, kupa_*.png   kirpintinin RENK + ISIK'i tabanin gecislerine gomulur (isik yalniz gercekten degisen pikselde
#                              alinir: iki cizim arasindaki gurultu kademe sinirini oynatmasin), TAM KARE yeniden kademelenir,
#                              kirpilir; sonra orijinaldeki gibi sahne.png'den farki katmana cevrilir (isik_katmani_yaz).
#                              Yansima toon'da yok: kupa yamalari cogu yerde bos kalir (kupanin pariltisini arayuz cizer).
#   anahtar_kapali.png         ayni gomme, yama opak (orijinaldeki gibi kenarlari yumusak).
#   odul_*, bos_*, levha*, fare  saydam cizimler: RENK'te duvar ve oda kameraya gorunmez (alfa = nesne), ISIK'ta golge yakalayici
#                              (alfa = nesne + golge). Nesne: RENK x kademe; duvara dusen golge: DUZ lacivert, iki sert basamak
#                              (toon_golge_*). Soluk izler (cok saydam katmanlar) duz lacivert leke olarak kalir (toon_iz_*).
#   yakin_<id>.png             RENK + ISIK (yalniz odul, studyo isiklari); dort kademe, esikler o karenin kendi dagilimindan.
#   parlama_<id>_<k>.png       render YOK: yansima olmadigi icin parilti, yakin cekimin alfasiyla kirpilmis duz capraz bir
#                              bant olarak cizilir (cizgi film parlamasi; kalin + ince serit).
#   fare_on*.png               ortme maskesi orijinal malzemelerle cizilir (yalniz alfasi kullanilir), renkler toon sahne.png'den.
# Saydam (cam) nesneler toon'da cizilmez. Isiklar: kapi dolgusu daha kucuk (belirgin golge), kamera dolgusu kisik, spotlar sert.
AYAR_TOON = dict(
    # kademeler (koyudan aciga): temel renk x bu. Alttaki dort sonuk odanin, ustteki iki lambanin yikadigi yerlerin kademesi
    toon_kademe=((0.31, 0.28, 0.38), (0.44, 0.41, 0.52), (0.59, 0.57, 0.66), (0.75, 0.72, 0.78), (0.90, 0.88, 0.92), (1.08, 1.06, 1.02)),   # 15.12: lacivert-mor -> az doygun (eski: (0.27, 0.28, 0.52), (0.41, 0.42, 0.66), (0.56, 0.57, 0.79), (0.71, 0.72, 0.89), (0.89, 0.89, 0.98), ...)
    toon_yuzde=(20.0, 42.0, 66.0),      # alt uc esik: sonuk sahnenin isik parlakliginin yuzdelikleri
    toon_yuzde_ust=(45.0, 80.0),        # ust iki esik: butun lambalar yanarken, ucuncu esigin ustunde kalan piksellerin yuzdelikleri
    toon_esik=None,                     # elle esik (bes deger, kucukten buyuge; isik cizimindeki parlaklik 0-1)
    toon_poz=None,                      # isik ciziminin pozlamasi (None: olcumle bulunur)
    toon_yakin_kademe=((0.49, 0.46, 0.56), (0.72, 0.69, 0.75), (0.89, 0.87, 0.91), (1.08, 1.06, 1.02)),   # 15.12: eski ((0.46, 0.47, 0.70), (0.68, 0.69, 0.87), (0.88, 0.88, 0.97), ...)   # yakin cekimin dort kademesi
    toon_yakin_yuzde=(16.0, 40.0, 68.0),    # ... esikleri: o karenin (yalniz odulun) isik dagiliminin yuzdelikleri
    toon_yakin_poz=None,                # yakin cekimin isik pozlamasi (None: ilk yakin cekimde olcumle bulunur)
    toon_gecis=0.004,                   # kademe sinirinin yari genisligi (parlaklik birimi; kucuk = keskin sinir)
    toon_doygunluk=1.36,                # temel renklerin doygunlugu (1 = aynen)
    toon_taban=(0.040, 0.034, 0.050),     # 15.12: eski (0.030, 0.032, 0.075) koyu lacivert -> notr koyu | en koyu renk (siyah yerine koyu lacivert): sonuc = s + (1 - s) x bu
    toon_isik_bulanik=2.0,              # isik cizimine ESIKLEMEDEN ONCE kutu bulanikligi (piksel, 1920 genislikte)
    toon_yumusat=56.0,                  # LEKE: isigin kenar korumali dusuk frekans suzgecinin yaricapi (piksel, 1920 genislikte; 0 = kapali).
                                        # Esikten once, opak cizimlerde (sahne ve yamalari); genis duz yuzeyde kademe siniri temiz egri olur
    toon_yumusat_esik=0.10,             # ... kenar esigi (sonuk odanin en ust esigine oranla): pencerede bundan kucuk isik oynamasi duzlenir,
                                        # buyuk sicrama (nesne siniri, yuz yonu, golge kenari) yerinde kalir. Buyuk = daha cok duzler
    toon_yumusat_tekrar=2,              # ... suzgecin ust uste uygulanma sayisi
    toon_yumusat_ayrinti=(0.03, 0.08),  # ... ayrinti maskesi: ~2 px pencerede isik oynamasi (ayni olcuyle) ilk degerin altinda = duz yuzey
                                        # (tam duzlenir), ikincinin ustunde = ayrinti (cerceve, vida, yazi: aynen)
    toon_ao=0.65,                       # temas golgesi: isik cizimindeki mat beyazin kose / nesne altinda koyulasma payi (0 = kapali)
    toon_ao_mesafe=0.22,                # ... AO isinlarinin boyu (m)
    toon_ao_tavan=0.0,                  # LEKE: asagi bakan yuzlerde (tavan) temas golgesinin payi (1 = digerleri gibi, 0 = yok)
    toon_beyaz=0.6,                     # isik cizimindeki mat beyazin yansitmasi (sekme isigi miktari)
    toon_emisyon=1.0,                   # isik yayan malzemelerin cevreye verdigi isik carpani
    toon_dolgu=0.6,                     # kamera tarafindaki ilik dolgunun guc carpani
    toon_alan_boy=0.4,                  # kapi ve dolgu alan isiklarinin boy carpani (kucuk = belirgin golge)
    toon_isik_boy=0.35,                 # nokta / spot isiklarin yumusaklik boyu carpani
    toon_ornek_renk=48,                 # renk ciziminin ornek sayisi
    toon_alfa_esik=0.3,                 # alfa dokulu malzemeler (afisin yirtigi): bu degerin ustu DUZ opak, alti yok
    toon_lavanta=0.15,                    # 15.12: eski 0.40 | notr (doygunlugu dusuk) malzeme renklerinin lavantaya kayma payi (sicak renklerde dortte bir)
    toon_lavanta_renk=(0.92, 0.92, 1.06),  # 15.12: eski (0.80, 0.84, 1.18)
    toon_desenli=None,                  # deseni korunan malzemeler (ad on ekleri); None = temel rengi dugume bagli HEPSI
    toon_duz=(),                        # deseni olsa da tek duz renk kalacak malzemeler (ad on ekleri; or. ["odul_beton"])
    toon_desen_kademe=7,                # desenli malzemelerde parlaklik kademesi (kucuk = daha duz; renk tonu korunur)
    toon_gurultu_duz=True,              # TUR 5: yumusak gurultu (kagit lifi, siva lekesi, kir, kumas puruzu) desenden ORTALAMA renge
                                        # duzlenir (yapisal desen: soyulma, catlak, yazi, damar kalir). false: genlik toon_gurultu_genlik, iki kademe
    toon_gurultu_genlik=0.15,           # ... toon_gurultu_duz false iken yumusak gurultunun kalan genligi (1 ve duz false = TUR 4 gibi)
    toon_gurultu_aralik=0.2,            # ... bundan dar Map Range araligi / dik rampa / esik: gurultu keskinlestirilmis = YAPISAL (korunur)
    toon_resim_kontrast=0.22,           # ... resim dokusu: p1-p99 parlaklik araligi bundan kucuk VE
    toon_resim_kenar=0.0005,            #     keskin kenarli piksel orani bundan kucukse yumusak (duzlenir); yazi / logo / etiket kalir
    toon_resim_kenar_esik=0.15,         #     keskin kenar: komsu piksel parlaklik farki (~256 piksel genislikte)
    toon_duz_ad=("kagit", "kagid", "ka\u011f\u0131t", "k\u00e2\u011f\u0131t", "ka\u011f\u0131d", "paper", "not", "notlar", "fis", "fisi",
                 "fi\u015f", "postit"),   # ... ad kurali: adinin bir parcasi bunlardan olan malzeme desensiz DUZ renk
    toon_duz_ad_haric=("cizgili", "yazili", "basili", "baski", "form", "etiket", "harita", "foto", "takvim", "logo", "grafik",
                       "kartvizit", "afis", "tabela", "ekran", "banknot"),   # ... ama adinda bunlardan biri varsa ad kurali yok
    toon_fark=0.02,                     # yamalarda isik ciziminin tabandan bu kadar (parlaklik) oynamasi gurultu sayilir
    toon_katman_esik=0.01,              # isik katmanlarinda bundan kucuk fark atilir (8 bit yuvarlama)
    toon_golge_esik=(0.18, 0.45),       # duvara dusen golge: golge yakalayicinin alfasinda iki basamagin esikleri
    toon_golge_alfa=(0.26, 0.46),       # ... basamaklarin saydamligi
    toon_golge_renk=(0.10, 0.09, 0.26),     # ... rengi (goruntu degeri; duz lacivert)
    toon_iz_renk=(0.13, 0.11, 0.28),    # soluk izlerin (bos yuva) rengi (goruntu degeri)
    toon_iz_carpan=1.6,                 # ... saydamliklarinin carpani
    toon_parlama_alfa=0.5,              # cizilen parlama bandinin saydamligi
    toon_parlama_renk=(1.0, 0.98, 0.90),
    # TUR 6 (14.12, "detaylar cok gitmis"): YENI YONTEM "pass" (varsayilan; ayrinti: Tools/Blender/toon_gecis.py). Malzemelere
    # dokunulmaz: orijinal malzemelerle tek cizim, render pass'leri; RENK = DiffCol (afis, takvim, levha yazilari, ahsap, kir
    # aynen) x isigin kucuk olcekli ayrintisi + kademeli parlama; ISIK = gercek isik x AO. Ayni gecis dosyalarina yazilir:
    # alti kademe, esikler, pozlama olcumu, yamalar, saydam cizimler AYNEN. Saydam cizimlerde (golge yakalayicili) ISIK eski
    # yolla cizilir (golgenin alfasi ondan), RENK pass'ten. Desen / gurultu / lavanta ayarlari yalniz "eski" yolda.
    toon_yontem="pass",                 # "pass" (varsayilan) | "eski"
    toon_pass_doygunluk=1.15,           # pass: DiffCol'un toplam doygunlugu
    toon_ayrinti_isik=0.5,              # pass: isigin yuksek frekansli bileseninin geri eklenen payi
    toon_parlak=0.6,                    # pass: kademeli parlama (Glossy) payi
    toon_renk_sade=0.0,                 # pass: istege bagli hafif renk sadelestirme (0 = KAPALI)
    toon_pass_isik_kaynak="karma",      # pass: "karma" | "goruntu" | "ham"
)
for _k, _v in AYAR_TOON.items():
    AYAR.setdefault(_k, _v)
TOON_DURUM = {}      # 'cift': malzeme adi -> (renk malzemesi, isik malzemesi); 'tur': malzeme adi -> tur; 'esik', 'poz', 'taban'
TOON_PARLAKLIK = (0.2126, 0.7152, 0.0722)
_TOON_EM_RENK = ("Emission Color", "Emission")


def _toon_gir(dugum, adlar):
    """Dugumun adlardan ilk bulunan girdisi (Blender surumune gore ad degisir); yoksa None."""
    if dugum is None:
        return None
    for a in adlar:
        if a in dugum.inputs:
            return dugum.inputs[a]
    return None


def _toon_cikis_dugumu(nt):
    cik = None
    for n in nt.nodes:
        if n.bl_idname == "ShaderNodeOutputMaterial":
            if cik is None or getattr(n, 'is_active_output', False):
                cik = n
    return cik


def _toon_bos_mat(ad):
    """Dugumlu bos malzeme (Principled silinmis). -> (malzeme, dugum agaci, cikis dugumu)"""
    m = bpy.data.materials.new(ad)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    cik = _toon_cikis_dugumu(nt)
    if cik is None:
        cik = nt.nodes.new("ShaderNodeOutputMaterial")
    for n in list(nt.nodes):
        if n.bl_idname == "ShaderNodeBsdfPrincipled":
            nt.nodes.remove(n)
    return m, nt, cik


def _toon_dogrusal(c):
    """sRGB (goruntu) degeri -> dogrusal."""
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _toon_resim_rengi(img):
    """Goruntu dokusunun ortalama rengi (dogrusal r, g, b); okunamazsa None. Bir kez hesaplanir."""
    onb = TOON_DURUM.setdefault('resim', {})
    if img is None:
        return None
    if img.name in onb:
        return onb[img.name]
    renk = None
    try:
        import numpy as np
        w, h = int(img.size[0]), int(img.size[1])
        if w * h > 0:
            a = np.empty(w * h * 4, dtype=np.float32)
            img.pixels.foreach_get(a)
            a = a.reshape(-1, 4)[::max(1, (w * h) // 65536)]
            o = [float(x) for x in a[:, :3].mean(axis=0)]
            srgb = True
            try:
                srgb = (not img.is_float) and img.colorspace_settings.name == 'sRGB'
            except Exception:
                pass
            renk = tuple(_toon_dogrusal(x) for x in o) if srgb else tuple(o)
    except Exception as e:
        yaz("toon: doku ortalamasi alinamadi:", img.name, e)
    onb[img.name] = renk
    return renk


def _toon_soket_rengi(sok, derinlik=0):
    """Bir renk girdisine bagli dugum agacini makul TEK renge indirir (dogrusal r, g, b); indirilemezse None."""
    if sok is None or derinlik > 24:
        return None
    if not sok.is_linked:
        try:
            v = sok.default_value
            return tuple(float(x) for x in v[:3])
        except TypeError:
            try:
                return (float(sok.default_value),) * 3
            except Exception:
                return None
        except Exception:
            return None
    try:
        n = sok.links[0].from_node
    except Exception:
        return None
    tip = n.bl_idname
    if tip == "ShaderNodeTexImage":
        return _toon_resim_rengi(n.image)
    if tip == "ShaderNodeRGB":
        return tuple(float(x) for x in n.outputs[0].default_value[:3])
    if tip in ("ShaderNodeMixRGB", "ShaderNodeMix"):
        if tip == "ShaderNodeMixRGB":
            ifac, ia, ib = n.inputs["Fac"], n.inputs["Color1"], n.inputs["Color2"]
        else:
            if getattr(n, 'data_type', 'RGBA') != 'RGBA':
                return None
            ifac, ia, ib = n.inputs[0], n.inputs[6], n.inputs[7]
        a, b = _toon_soket_rengi(ia, derinlik + 1), _toon_soket_rengi(ib, derinlik + 1)
        if a is None or b is None:
            return a if a is not None else b
        try:
            f = 0.25 if ifac.is_linked else max(0.0, min(1.0, float(ifac.default_value)))
        except Exception:
            f = 0.25
        tur = getattr(n, 'blend_type', 'MIX')
        if tur == 'MULTIPLY':
            return tuple(x * (1.0 - f + f * y) for x, y in zip(a, b))
        if tur == 'ADD':
            return tuple(min(1.0, x + f * y) for x, y in zip(a, b))
        return tuple(x * (1.0 - f) + y * f for x, y in zip(a, b))
    if tip == "ShaderNodeValToRGB":
        try:
            el = [tuple(float(x) for x in e.color[:3]) for e in n.color_ramp.elements]
            return tuple(sum(c[i] for c in el) / len(el) for i in range(3)) if el else None
        except Exception:
            return None
    for ad in ("Color", "Color1", "Image"):
        if ad in n.inputs:
            return _toon_soket_rengi(n.inputs[ad], derinlik + 1)
    return None


def _toon_incele(mat):
    """Malzemenin toon icin ozeti: tur ('duz' | 'isikli' | 'saydam' | 'yari' | 'aynen'), renk (duz temel renk, dogrusal), em_renk,
    em_bagli (isima rengi dokuya bagli mi), alfa_bagli (alfa dokulu: afisin yirtigi), alfa ('yari': sabit saydamlik), guc (isima)."""
    oz = dict(tur='duz', renk=(0.5, 0.5, 0.5), em_renk=None, em_bagli=False, alfa_bagli=False, b=None, guc=1.0, desenli=False, alfa=1.0)
    nt = getattr(mat, 'node_tree', None)
    try:
        dc = tuple(float(x) for x in mat.diffuse_color[:3])
    except Exception:
        dc = (0.8, 0.8, 0.8)
    isaretli = any(abs(x - 0.8) > 1e-4 for x in dc)      # betigin malzemeleri adli renklerini diffuse_color'a da yazar
    if nt is None:
        oz['renk'] = dc
        return oz
    cik = _toon_cikis_dugumu(nt)
    yuzey = None
    try:
        if cik is not None and cik.inputs["Surface"].is_linked:
            yuzey = cik.inputs["Surface"].links[0].from_node
    except Exception:
        yuzey = None
    if yuzey is None:
        oz['tur'] = 'aynen'
        return oz
    b = yuzey if yuzey.bl_idname == "ShaderNodeBsdfPrincipled" else None
    if b is None and yuzey.bl_idname == "ShaderNodeEmission":
        r_ = _toon_soket_rengi(yuzey.inputs["Color"]) or dc
        try:
            guc = float(yuzey.inputs["Strength"].default_value)
        except Exception:
            guc = 1.0
        oz.update(tur='isikli', renk=r_, em_renk=r_, em_bagli=yuzey.inputs["Color"].is_linked, guc=guc)
        return oz
    if b is None and yuzey.bl_idname == "ShaderNodeMixShader":
        # Saydam + baska bir yuzey karisimi: cam (orani Fresnel'e bagli: toon'da gorunmez) ya da soluk iz (sabit, kucuk oran)
        try:
            yan = [(s.links[0].from_node if s.is_linked else None) for s in (yuzey.inputs[1], yuzey.inputs[2])]
            sy = [n is not None and n.bl_idname == "ShaderNodeBsdfTransparent" for n in yan]
            if sy[0] or sy[1]:
                if sy[0] and sy[1]:
                    oz['tur'] = 'saydam'
                    return oz
                oran = yuzey.inputs[0]
                if oran.is_linked:
                    oz['tur'] = 'saydam'
                    return oz
                f = max(0.0, min(1.0, float(oran.default_value)))
                alfa = f if sy[0] else 1.0 - f
                obur = yan[1] if sy[0] else yan[0]
                renk = None
                if obur is not None:
                    renk = _toon_soket_rengi(_toon_gir(obur, ("Color", "Base Color")))
                oz['renk'] = tuple(max(0.0, min(1.0, float(x))) for x in (renk or dc))
                if alfa < 0.5:
                    oz.update(tur='yari', alfa=alfa)
                return oz
        except Exception as e:
            yaz("toon: karisim malzemesi okunamadi (duz sayildi):", mat.name, e)
    if b is None:
        for n in nt.nodes:
            if n.bl_idname == "ShaderNodeBsdfPrincipled":
                b = n
                break
    if b is None:
        oz['renk'] = dc
        return oz
    oz['b'] = b.name
    temel = b.inputs["Base Color"]
    renk = None
    if temel.is_linked:
        try:
            if temel.links[0].from_node.bl_idname == "ShaderNodeTexImage":
                renk = _toon_resim_rengi(temel.links[0].from_node.image)
        except Exception:
            renk = None
    if renk is None and isaretli:
        renk = dc
    if renk is None:
        renk = _toon_soket_rengi(temel) or dc
    oz['renk'] = tuple(max(0.0, min(1.0, float(x))) for x in renk)
    secili = AYAR.get('toon_desenli')
    oz['desenli'] = bool(temel.is_linked and (secili is None or any(mat.name.startswith(a) for a in secili))
                         and not any(mat.name.startswith(a) for a in (AYAR.get('toon_duz') or ())))
    if oz['desenli'] and _toon_gk_ad_duz(mat.name):
        oz['desenli'] = False          # TUR 5 ad kurali: kagit / not / fis... desensiz duz renk
    gec, alfa = _toon_gir(b, ("Transmission Weight", "Transmission")), _toon_gir(b, ("Alpha",))
    try:
        if gec is not None and not gec.is_linked and float(gec.default_value) > 0.5:
            oz['tur'] = 'saydam'
            return oz
        if alfa is not None and not alfa.is_linked and float(alfa.default_value) < 0.5:
            oz['tur'] = 'saydam'
            return oz
    except Exception:
        pass
    oz['alfa_bagli'] = bool(alfa is not None and alfa.is_linked)
    er, eg = _toon_gir(b, _TOON_EM_RENK), _toon_gir(b, ("Emission Strength",))
    try:
        guc = float(eg.default_value) if eg is not None else (1.0 if er is not None else 0.0)
        if er is not None and guc > 1e-4:
            if er.is_linked:
                oz.update(tur='isikli', em_bagli=True, em_renk=_toon_soket_rengi(er) or oz['renk'], guc=guc)
            else:
                c = tuple(float(x) for x in er.default_value[:3])
                if max(c) > 1e-4:
                    oz.update(tur='isikli', em_renk=c, guc=guc)
    except Exception as e:
        yaz("toon: isima okunamadi (duz sayildi):", mat.name, e)
    return oz


def _toon_lavanta(c):
    """Notr (doygunlugu dusuk) duz rengi lavantaya kaydirir (dogrusal -> dogrusal; hesap goruntu degerinde): gri duvar ve zemin
    periwinkle'a doner, canli renkler aynen kalir; sicak renklerde (bej siva, karton, ahsap) pay dortte bir."""
    k = float(AYAR.get('toon_lavanta', 0.0))
    if k <= 1e-4:
        return c
    g = [x * 12.92 if x <= 0.0031308 else 1.055 * (x ** (1.0 / 2.4)) - 0.055 for x in (max(0.0, min(1.0, float(v))) for v in c[:3])]
    en, ek = max(g), min(g)
    doy = (en - ek) / en if en > 1e-4 else 0.0
    w = k * max(0.0, min(1.0, 1.0 - doy / 0.45))
    if g[0] > g[2] * 1.06:
        w *= 0.25
    lr = AYAR['toon_lavanta_renk']
    g = [max(0.0, min(1.0, x * (1.0 + w * (float(lr[i]) - 1.0)))) for i, x in enumerate(g)]
    return tuple(_toon_dogrusal(x) for x in g)


def _toon_ao_renk(nt, k):
    """Isik cizimindeki mat beyazin rengi: k, kose ve nesne altlarinda (AO dugumu) toon_ao kadar koyu. -> soket ya da None."""
    g = float(AYAR.get('toon_ao', 0.0))
    if g <= 1e-4:
        return None
    try:
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.inputs["Distance"].default_value = float(AYAR['toon_ao_mesafe'])
        try:
            ao.samples = 8
        except Exception:
            pass
        mr = nt.nodes.new("ShaderNodeMapRange")
        for ad, v in (("From Min", 0.35), ("From Max", 0.95), ("To Min", k * (1.0 - g)), ("To Max", k)):
            mr.inputs[ad].default_value = v
        nt.links.new(ao.outputs["AO"], mr.inputs["Value"])
        pay = 1.0 - float(AYAR.get('toon_ao_tavan', 1.0))
        if pay <= 1e-6:
            return mr.outputs[0]          # tavan AO'su digerleri gibi (eski davranis, ayni dugumler)
        try:
            # LEKE: asagi bakan yuzlerde (tavan) AO payi: sonuc = mr + (k - mr) x tavan x pay; pay = 1 - toon_ao_tavan
            # (ana_menu_garaj.py > _toon_ao_renk ile ayni dugumler; tavan-duvar kosesinde sarkan koyu bant olmasin)
            geo = nt.nodes.new("ShaderNodeNewGeometry")
            ay = nt.nodes.new("ShaderNodeSeparateXYZ")
            nt.links.new(geo.outputs["Normal"], ay.inputs[0])
            tv = nt.nodes.new("ShaderNodeMapRange")
            for ad, v in (("From Min", -0.85), ("From Max", -0.55), ("To Min", 1.0), ("To Max", 0.0)):
                tv.inputs[ad].default_value = v
            nt.links.new(ay.outputs["Z"], tv.inputs["Value"])
            fark = nt.nodes.new("ShaderNodeMath")
            fark.operation = 'SUBTRACT'
            fark.inputs[0].default_value = k
            nt.links.new(mr.outputs[0], fark.inputs[1])
            t1 = nt.nodes.new("ShaderNodeMath")
            t1.operation = 'MULTIPLY'
            nt.links.new(fark.outputs[0], t1.inputs[0])
            nt.links.new(tv.outputs[0], t1.inputs[1])
            pd = nt.nodes.new("ShaderNodeMath")
            pd.operation = 'MULTIPLY'
            nt.links.new(t1.outputs[0], pd.inputs[0])
            pd.inputs[1].default_value = pay
            top = nt.nodes.new("ShaderNodeMath")
            top.operation = 'ADD'
            nt.links.new(mr.outputs[0], top.inputs[0])
            nt.links.new(pd.outputs[0], top.inputs[1])
            return top.outputs[0]
        except Exception as e:
            yaz("toon: tavan AO ayari kurulamadi (AO her yerde):", e)
            return mr.outputs[0]
    except Exception as e:
        yaz("toon: AO dugumu kurulamadi (temas golgesi yok):", e)
        return None


def _toon_ortak(ad):
    """Ortak malzemeler: 'beyaz' (isik cizimindeki mat beyaz; AO ile temas golgesi), 'saydam' (gorunmez)."""
    if ad in TOON_DURUM:
        return TOON_DURUM[ad]
    m, nt, cik = _toon_bos_mat("Toon_" + ad)
    if ad == 'saydam':
        d = nt.nodes.new("ShaderNodeBsdfTransparent")
    else:
        k = float(AYAR['toon_beyaz'])
        d = nt.nodes.new("ShaderNodeBsdfDiffuse")
        d.inputs["Color"].default_value = (k, k, k, 1.0)
        ao = _toon_ao_renk(nt, k)
        if ao is not None:
            nt.links.new(ao, d.inputs["Color"])
    nt.links.new(d.outputs[0], cik.inputs["Surface"])
    TOON_DURUM[ad] = m
    return m


# ---- TUR 5: yumusak gurultu duzlemesi (kagit "kamuflaj"i) ----------------------------------------------------------------
# Sorun: TUR 3'teki "butun desenli malzemeler kademeli desenle" kurali, yumusak gurultu dokularini (kagit lifi, siva lekesi,
# kir, kumas puruzu: Noise / Voronoi mesafesi / Musgrave / yumusak resim) 7 parlaklik kademesine indirince buyuk beyaz-gri-mor
# es yukselti lekeleri ("kamuflaj") yapiyordu; klipsli panolardaki kagitta yazi okunmuyordu. Videoda kagit duz krem.
# Ayrim (renk ciziminin malzeme KOPYASINDA; orijinal malzemeye dokunulmaz): temel rengin dugum agacinda her yumusak kaynagin
# (gurultu / Voronoi mesafesi / yumusak resim) temel renge giden her baglantisi izlenir. Yolda keskinlestirici varsa (dar
# Map Range: from araligi < toon_gurultu_aralik ya da STEPPED; esikleme / yuvarlama islemleri; CONSTANT ya da dik renk rampasi;
# buyuk kazancli carpma; dokunun Vector girdisi = bozulma) baglanti YAPISAL sayilir ve aynen kalir: soyulmus boya, catlak, yag /
# pas lekesi, cukurcuk, yazi kelimeleri, tugla / ahsap damari (Wave, Brick, Checker zaten kaynak sayilmaz). Keskinlestiricisiz
# (yumusak) baglanti: toon_gurultu_duz ise ORTALAMA degerine sabitlenir (desen duz ortalama renk), degilse genligi
# toon_gurultu_genlik'e iner ve iki kademe olur (ortalama +- kucuk sabit fark). Duzlemeden sonra temel renkte yapisal kaynak
# kalmadiysa kademeleme (toon_desen_kademe) atlanir: duz renk bir kademeye yuvarlanip parlakligi oynamasin.
# Resim dokusu: yerel kontrast (p1-p99 parlaklik araligi < toon_resim_kontrast) VE keskin kenar orani (komsu farki
# toon_resim_kenar_esik'ten buyuk piksellerin orani < toon_resim_kenar) dusukse yumusak (kagit / kumas fotografi); yazi, logo,
# etiket, harita, resim yuksek kontrastli: aynen kalir (kademelenir).
# Ad kurali: adinin bir parcasi toon_duz_ad'dan biri olan malzeme (kagit, paper, not, fis...) desensiz DUZ renk (toon_duz gibi);
# adinda toon_duz_ad_haric'ten biri (cizgili, yazili, form, etiket, harita, foto...) varsa ad kurali uygulanmaz (ayrim gecerli).
# Kapatma: toon_gurultu_duz = false ve toon_gurultu_genlik >= 1 (ad kurali icin toon_duz_ad = []): TUR 4 davranisi aynen.


def _toon_gk_acik():
    """Yumusak gurultu duzlemesi acik mi (cfg ile kapatilabilir)."""
    return bool(AYAR.get('toon_gurultu_duz', True)) or float(AYAR.get('toon_gurultu_genlik', 0.15)) < 0.999


def _toon_gk_ad_duz(ad):
    """Ad kurali: malzeme adinin parcalarindan biri toon_duz_ad'da (uzun anahtar: parca onunla baslar; kisa anahtar, 'not' / 'fis'
    gibi: parca, sondaki rakamlar atilinca, ona esit) ve hicbiri toon_duz_ad_haric'te degilse True (desensiz duz renk)."""
    import re
    if not _toon_gk_acik():
        return False
    anahtarlar = [str(a).lower() for a in (AYAR.get('toon_duz_ad') or ())]
    if not anahtarlar:
        return False
    parcalar = [p for p in re.split(r'[^0-9a-zçğıöşüâîû]+', ad.lower()) if p]
    parcalar = [p.rstrip('0123456789') for p in parcalar]
    haric = [str(a).lower() for a in (AYAR.get('toon_duz_ad_haric') or ())]
    if any(p.startswith(h) for p in parcalar for h in haric if h):
        return False
    for p in parcalar:
        for a in anahtarlar:
            if (len(a) >= 4 and p.startswith(a)) or p == a:
                return True
    return False


def _toon_gk_resim_yumusak(img):
    """Goruntu dokusu yumusak mi (dusuk kontrast, keskin kenarsiz: kagit / kumas fotografi) -> bool. Bir kez hesaplanir."""
    onb = TOON_DURUM.setdefault('resim_yumusak', {})
    if img is None:
        return False
    if img.name in onb:
        return onb[img.name]
    sonuc = False
    try:
        import numpy as np
        w, h = int(img.size[0]), int(img.size[1])
        if w >= 8 and h >= 8:
            a = np.empty(w * h * 4, dtype=np.float32)
            img.pixels.foreach_get(a)
            a = a.reshape(h, w, 4)
            ad = max(1, max(w, h) // 256)          # ~256 piksele indir: kenar olcusu resim boyundan bagimsiz
            a = a[::ad, ::ad]
            l = a[..., 0] * 0.2126 + a[..., 1] * 0.7152 + a[..., 2] * 0.0722
            try:
                if img.is_float:
                    l = np.clip(l, 0.0, 1.0) ** (1.0 / 2.2)      # dogrusal kayan noktali: goruntu degerine
            except Exception:
                pass
            al = a[..., 3]
            gecerli = al > 0.5
            if int(gecerli.sum()) < 64:
                gecerli = np.ones_like(al, dtype=bool)
            p1, p99 = np.percentile(l[gecerli], (1.0, 99.0))
            kontrast = float(p99 - p1)
            gx = np.abs(np.diff(l, axis=1))[gecerli[:, 1:] & gecerli[:, :-1]]
            gy = np.abs(np.diff(l, axis=0))[gecerli[1:, :] & gecerli[:-1, :]]
            es = float(AYAR.get('toon_resim_kenar_esik', 0.15))
            say = float((gx > es).sum() + (gy > es).sum())
            oran = say / max(1.0, float(gx.size + gy.size))
            sonuc = (kontrast < float(AYAR.get('toon_resim_kontrast', 0.22))
                     and oran < float(AYAR.get('toon_resim_kenar', 0.0005)))
            yaz("toon: resim", img.name, "kontrast %.3f, keskin kenar %.5f ->" % (kontrast, oran), "yumusak" if sonuc else "yapisal")
    except Exception as e:
        yaz("toon: resim incelenemedi (yapisal sayildi):", img.name, e)
        sonuc = False
    onb[img.name] = sonuc
    return sonuc


# Esikleme / yuvarlama (yumusak girdiyi sert sinirli maskeye ceviren) islemleri
_toon_GK_KESKIN_ISLEM = ('GREATER_THAN', 'LESS_THAN', 'COMPARE', 'ROUND', 'FLOOR', 'CEIL', 'TRUNC', 'SNAP', 'SIGN', 'MODULO',
                        'FLOORED_MODULO', 'FRACT', 'PINGPONG', 'WRAP')
# Temel renge degisken (yere / nesneye gore degisen) deger getiren dugumler: duzlemeden sonra biri kaldiysa desen YAPISAL
_toon_GK_DEGISKEN = ('ShaderNodeAmbientOcclusion', 'ShaderNodeNewGeometry', 'ShaderNodeAttribute', 'ShaderNodeObjectInfo',
                    'ShaderNodeLayerWeight', 'ShaderNodeFresnel', 'ShaderNodeVertexColor', 'ShaderNodeUVMap', 'ShaderNodeBevel',
                    'ShaderNodeWireframe', 'ShaderNodeLightPath', 'ShaderNodeCameraData', 'ShaderNodeParticleInfo',
                    'ShaderNodePointInfo', 'ShaderNodeHairInfo', 'ShaderNodeTangent', 'ShaderNodeGroup')


def _toon_gk_keskin_mi(n, sok):
    """n dugumu sok girdisinden gelen degeri keskinlestiriyor mu (yumusak gurultuyu sert sinirli maskeye ceviriyor mu)."""
    ar = float(AYAR.get('toon_gurultu_aralik', 0.2))
    tip = n.bl_idname
    try:
        if tip == "ShaderNodeGroup":
            return True                                        # icini bilmiyoruz: dokunma
        if getattr(sok, 'type', '') == 'VECTOR':
            return True                                        # koordinat bozulmasi (desenin yeri): dokunma
        if tip == "ShaderNodeMath":
            op = n.operation
            if op in _toon_GK_KESKIN_ISLEM:
                return True
            if op in ('MULTIPLY', 'DIVIDE', 'POWER'):
                gir = list(n.inputs)
                i = next((k for k, s in enumerate(gir) if s == sok), 0)
                o = gir[1 - i] if i < 2 else None
                if o is not None and not o.is_linked:
                    v = abs(float(o.default_value))
                    if op == 'MULTIPLY' and v >= 1.0 / max(ar, 1e-3):
                        return True                            # buyuk kazanc (sonra kirpilir): sert sinir
                    if op == 'DIVIDE' and i == 0 and v <= max(ar, 1e-3):
                        return True
                    if op == 'POWER' and i == 0 and v >= 4.0:
                        return True
            return False
        if tip == "ShaderNodeMapRange":
            if getattr(n, 'data_type', 'FLOAT') != 'FLOAT':
                return True
            if sok.name != "Value":
                return True                                    # aralik sinirini oynatan gurultu: yapisal say
            if getattr(n, 'interpolation_type', 'LINEAR') == 'STEPPED':
                return True
            a0, a1 = n.inputs["From Min"], n.inputs["From Max"]
            if a0.is_linked or a1.is_linked:
                return True
            return abs(float(a1.default_value) - float(a0.default_value)) < ar
        if tip == "ShaderNodeValToRGB":
            cr = n.color_ramp
            if cr.interpolation == 'CONSTANT':
                return True
            el = sorted(((float(e.position), e.color) for e in cr.elements), key=lambda t: t[0])
            for (p0, c0), (p1, c1) in zip(el, el[1:]):
                fark = abs(sum((c1[i] - c0[i]) * (0.2126, 0.7152, 0.0722)[i] for i in range(3)))
                if fark > 0.08 and (p1 - p0) < ar:
                    return True                                # dik gecis
            return False
    except Exception:
        return True
    return False


def _toon_gk_kaynak_ort(n, cikis):
    """Yumusak kaynagin bu cikisi icin (ortalama, yari salinim) ya da None (kaynak degil / yapisal). Renk cikisinda ortalama renk."""
    tip = n.bl_idname
    ad = cikis.name
    if tip == "ShaderNodeTexNoise" and ad in ("Fac", "Color"):
        return (0.5, 0.2)
    if tip == "ShaderNodeTexMusgrave" and ad in ("Fac", "Height"):
        return (0.0 if getattr(n, 'musgrave_type', 'FBM') == 'FBM' else 0.5, 0.2)
    if tip == "ShaderNodeTexWhiteNoise" and ad in ("Value", "Color"):
        return (0.5, 0.5)
    if tip == "ShaderNodeTexVoronoi" and ad == "Distance":
        if getattr(n, 'feature', 'F1') in ('F1', 'F2', 'SMOOTH_F1'):
            return (0.45, 0.2)
        return None                                            # kenara uzaklik: catlak / derz cizgisi (yapisal)
    if tip == "ShaderNodeTexImage" and ad == "Color":
        if _toon_gk_resim_yumusak(n.image):
            r = _toon_resim_rengi(n.image)
            if r is not None:
                return (tuple(r[:3]), 0.0)
        return None
    return None


def _toon_gurultu_duzle(nt, b, ad=""):
    """Renk ciziminin malzeme KOPYASINDA temel renge giden yumusak gurultu baglantilarini duzler (ustteki TUR 5 aciklamasi).
    -> True: temel renkte hala yapisal desen var (kademele); False: desen tamamen yumusakti (kademeleme atlanir)."""
    temel = b.inputs["Base Color"]
    if not temel.is_linked:
        return False
    if not _toon_gk_acik():
        return True
    # temel rengin yukari akisindaki dugumler
    yukari = set()
    yigin = [temel.links[0].from_node]
    while yigin:
        n = yigin.pop()
        if n.name in yukari:
            continue
        yukari.add(n.name)
        for s in n.inputs:
            for l in s.links:
                if not getattr(l, 'is_muted', False):
                    yigin.append(l.from_node)
    bellek = {}

    def akis(sok, derinlik=0):
        """sok girdisinden temel renge giden yollarin turleri: {'y'} yumusak, 'k' keskinlesen; bos = temel renge ulasmaz."""
        n = sok.node
        if n.name == b.name:
            return {'y'} if sok.name == "Base Color" else set()
        if n.name not in yukari or derinlik > 64:
            return set()
        anahtar = (n.name, sok.identifier)
        if anahtar in bellek:
            return bellek[anahtar]
        bellek[anahtar] = set()                                # dongu korumasi
        alt = set()
        for c in n.outputs:
            for l in c.links:
                if not getattr(l, 'is_muted', False):
                    alt |= akis(l.to_socket, derinlik + 1)
        if alt and _toon_gk_keskin_mi(n, sok):
            alt = {'k'}
        bellek[anahtar] = alt
        return alt

    duz = bool(AYAR.get('toon_gurultu_duz', True))
    g = 0.0 if duz else max(0.0, min(1.0, float(AYAR.get('toon_gurultu_genlik', 0.15))))
    # once butun baglantilar siniflanir (sonra degistirilir: eklenen dugumler siniflamayi bozmasin)
    secilen = []
    for ad_n in list(yukari):
        n = nt.nodes.get(ad_n)
        if n is None:
            continue
        for c in n.outputs:
            ort = _toon_gk_kaynak_ort(n, c)
            if ort is None:
                continue
            for l in list(c.links):
                if not getattr(l, 'is_muted', False) and akis(l.to_socket) == {'y'}:
                    secilen.append((n, c, l, ort))
    sayi = 0
    for n, c, l, ort in secilen:
        hedef = l.to_socket
        try:
            o, yari = ort
            if isinstance(o, tuple) or c.type == 'RGBA':
                oc = o if isinstance(o, tuple) else (o, o, o)
                # renk: ortalama renk ile karistir (duz: oran 0 = ortalama; degilse genlik kadar doku)
                try:
                    k = nt.nodes.new("ShaderNodeMixRGB")
                    k.blend_type = 'MIX'
                    ifac, ia, ib, cik = k.inputs["Fac"], k.inputs["Color1"], k.inputs["Color2"], k.outputs["Color"]
                except Exception:
                    k = nt.nodes.new("ShaderNodeMix")
                    k.data_type = 'RGBA'
                    ifac, ia, ib, cik = k.inputs[0], k.inputs[6], k.inputs[7], k.outputs[2]
                ifac.default_value = g
                ia.default_value = (float(oc[0]), float(oc[1]), float(oc[2]), 1.0)
                nt.links.remove(l)
                nt.links.new(c, ib)
                nt.links.new(cik, hedef)
            elif duz:
                # sayi: ortalamaya sabitlenir (carpan 0)
                k = nt.nodes.new("ShaderNodeMath")
                k.operation = 'MULTIPLY_ADD'
                k.inputs[1].default_value = 0.0
                k.inputs[2].default_value = float(o)
                nt.links.remove(l)
                nt.links.new(c, k.inputs[0])
                nt.links.new(k.outputs[0], hedef)
            else:
                # iki kademe: ortalama +- (yari salinim x genlik)
                f = nt.nodes.new("ShaderNodeMath")
                f.operation = 'SUBTRACT'
                f.inputs[1].default_value = float(o)
                sg = nt.nodes.new("ShaderNodeMath")
                sg.operation = 'SIGN'
                k = nt.nodes.new("ShaderNodeMath")
                k.operation = 'MULTIPLY_ADD'
                k.inputs[1].default_value = float(yari) * g
                k.inputs[2].default_value = float(o)
                nt.links.remove(l)
                nt.links.new(c, f.inputs[0])
                nt.links.new(f.outputs[0], sg.inputs[0])
                nt.links.new(sg.outputs[0], k.inputs[0])
                nt.links.new(k.outputs[0], hedef)
                f.name = "ToonGurultu_fark"
                sg.name = "ToonGurultu_isaret"
            k.name = "ToonGurultu"
            sayi += 1
        except Exception as e:
            yaz("toon: gurultu duzlenemedi (aynen):", ad, n.name, e)
    # duzlemeden sonra temel renkte degisken (yapisal) kaynak kaldi mi
    yapisal = False
    gorulen = set()
    yigin = [temel.links[0].from_node] if temel.is_linked else []
    while yigin and not yapisal:
        n = yigin.pop()
        if n.name in gorulen or n.name.startswith("ToonGurultu"):
            continue
        gorulen.add(n.name)
        if n.bl_idname.startswith("ShaderNodeTex") or n.bl_idname in _toon_GK_DEGISKEN:
            yapisal = True
            break
        for s in n.inputs:
            for l in s.links:
                if not getattr(l, 'is_muted', False):
                    yigin.append(l.from_node)
    if sayi:
        yaz("toon: yumusak gurultu", "duzlendi" if duz else "kisildi", ad, sayi, "baglanti;", "yapisal desen var" if yapisal else "desen yok")
    return yapisal


def _toon_renk_mat(mat, oz):
    """RENK cizimindeki malzeme: duz rengini / kademelenmis desenini (isik yayan: isima rengini) isik olarak yayar. Alfa, desen ya
    da isima rengi dugume bagliysa malzemenin KOPYASI uzerinde (bagli dugumler kopyada durur); degilse tek dugumlu yeni malzeme."""
    isikli = oz['tur'] == 'isikli'
    desenli = bool(oz.get('desenli')) and not isikli
    if oz['b'] is not None and (oz['alfa_bagli'] or desenli or (isikli and oz['em_bagli'])):
        m = mat.copy()
        m.name = "Toon_renk_" + mat.name
        nt = m.node_tree
        b = nt.nodes.get(oz['b'])
        cik = _toon_cikis_dugumu(nt)
    else:
        m, nt, cik = _toon_bos_mat("Toon_renk_" + mat.name)
        b = None
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.0
    c = oz['em_renk'] if isikli and oz['em_renk'] is not None else oz['renk']
    if not isikli and not desenli:
        c = _toon_lavanta(c)
    c = tuple(max(0.0, min(1.0, float(x))) for x in c[:3])
    em.inputs["Color"].default_value = (c[0], c[1], c[2], 1.0)
    if b is not None and isikli and oz['em_bagli']:
        nt.links.new(_toon_gir(b, _TOON_EM_RENK).links[0].from_socket, em.inputs["Color"])
    elif b is not None and desenli:
        try:
            # deseni kademele: parlaklik goruntu (gamma) uzayinda en yakin kademeye yuvarlanir, renk ayni oranla carpilir (ton
            # korunur). En koyu kademe adimin yarisi (tam siyah yok).
            yapisal = _toon_gurultu_duzle(nt, b, mat.name)    # TUR 5: yumusak gurultu ortalamaya (kamuflaj lekesi yok)
            adim = 1.0 / max(1, int(AYAR['toon_desen_kademe']) - 1)
            kay = b.inputs["Base Color"].links[0].from_socket
            son_renk = kay                 # desen tamamen yumusakti (duzlendi): kademeleme yok
            if yapisal:
                bw = nt.nodes.new("ShaderNodeRGBToBW")
                nt.links.new(kay, bw.inputs[0])
                lg = _islem(nt, 'POWER', _islem(nt, 'MAXIMUM', bw.outputs[0], 1e-4), 1.0 / 2.2)
                q = _islem(nt, 'MAXIMUM', _islem(nt, 'SNAP', _islem(nt, 'ADD', lg, adim * 0.5), adim), adim * 0.5)
                f = _islem(nt, 'POWER', _islem(nt, 'DIVIDE', q, lg), 2.2)
                son_renk = _karistir(nt, 1.0, kay, f, 'MULTIPLY')
            lv = _toon_lavanta(oz['renk'])
            oran = tuple(lv[i] / max(1e-4, oz['renk'][i]) for i in range(3))
            if any(abs(x - 1.0) > 1e-3 for x in oran):
                son_renk = _karistir(nt, 1.0, son_renk, oran, 'MULTIPLY')
            nt.links.new(son_renk, em.inputs["Color"])
        except Exception as e:
            yaz("toon: desen kademelenemedi (duz renk):", mat.name, e)
    son = em.outputs[0]
    if b is not None and oz['alfa_bagli']:
        es = nt.nodes.new("ShaderNodeMath")
        es.operation = 'GREATER_THAN'
        nt.links.new(_toon_gir(b, ("Alpha",)).links[0].from_socket, es.inputs[0])
        es.inputs[1].default_value = float(AYAR['toon_alfa_esik'])
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mx = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(es.outputs[0], mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(em.outputs[0], mx.inputs[2])
        son = mx.outputs[0]
    nt.links.new(son, cik.inputs["Surface"])
    m.diffuse_color = (c[0], c[1], c[2], 1.0)
    return m


def _toon_yari_mat(mat, oz):
    """Soluk iz (cok saydam katman) RENK ciziminde: saydam + duz lacivert, sabit oranla (toon_iz_carpan kat). Isik ciziminde gorunmez."""
    m, nt, cik = _toon_bos_mat("Toon_renk_" + mat.name)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    c = [_toon_dogrusal(float(x)) for x in AYAR['toon_iz_renk'][:3]]
    em.inputs["Color"].default_value = (c[0], c[1], c[2], 1.0)
    em.inputs["Strength"].default_value = 1.0
    mx = nt.nodes.new("ShaderNodeMixShader")
    mx.inputs[0].default_value = max(0.0, min(1.0, float(oz['alfa']) * float(AYAR['toon_iz_carpan'])))
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], cik.inputs["Surface"])
    return m


def _toon_isik_mat(mat, oz):
    """ISIK cizimindeki isik yayan malzeme: sahneye kendi rengiyle isik verir (mat beyaz + isima), kameraya MACENTA gorunur
    (_toon_isik_ayir isik yayani bundan tanir: kademe rengi uygulanmaz, kendi parlak renginde kalir)."""
    m, nt, cik = _toon_bos_mat("Toon_isik_" + mat.name)
    k = float(AYAR['toon_beyaz'])
    df = nt.nodes.new("ShaderNodeBsdfDiffuse")
    df.inputs["Color"].default_value = (k, k, k, 1.0)
    em = nt.nodes.new("ShaderNodeEmission")
    c = oz['em_renk'] if oz['em_renk'] is not None else oz['renk']
    em.inputs["Color"].default_value = (c[0], c[1], c[2], 1.0)
    em.inputs["Strength"].default_value = float(oz.get('guc', 1.0)) * float(AYAR['toon_emisyon'])
    top = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(df.outputs[0], top.inputs[0])
    nt.links.new(em.outputs[0], top.inputs[1])
    kam = nt.nodes.new("ShaderNodeEmission")
    kam.inputs["Color"].default_value = (1.0, 0.0, 1.0, 1.0)
    kam.inputs["Strength"].default_value = 4.0
    lp = nt.nodes.new("ShaderNodeLightPath")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
    nt.links.new(top.outputs[0], mx.inputs[1])
    nt.links.new(kam.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], cik.inputs["Surface"])
    return m


def toon_cift(mat):
    """Malzemenin toon karsiliklari: (RENK cizimindeki, ISIK cizimindeki). Ilk istendiginde kurulur; kurulamazsa malzemenin
    kendisi (o parca orijinal gorunumuyle kalir, gunluge yazilir)."""
    ciftler = TOON_DURUM.setdefault('cift', {})
    if mat.name in ciftler:
        return ciftler[mat.name]
    cift, tur = (mat, mat), 'aynen'
    try:
        oz = _toon_incele(mat)
        tur = oz['tur']
        if tur == 'saydam':
            cift = (_toon_ortak('saydam'), _toon_ortak('saydam'))
        elif tur == 'yari':
            cift = (_toon_yari_mat(mat, oz), _toon_ortak('saydam'))
        elif tur == 'isikli':
            cift = (_toon_renk_mat(mat, oz), _toon_isik_mat(mat, oz))
        elif tur == 'duz':
            cift = (_toon_renk_mat(mat, oz), _toon_ortak('beyaz'))
    except Exception as e:
        yaz("HATA toon malzemesi (orijinal kaldi):", mat.name, e)
        cift, tur = (mat, mat), 'aynen'
    ciftler[mat.name] = cift
    TOON_DURUM.setdefault('tur', {})[mat.name] = tur
    return cift


def _toon_slotlar():
    """Sahnedeki ag / egri / yazi verilerinin malzeme yuvalari: [(nesne, veri, [malzemeler])] (o anki, yani ORIJINAL malzemeler).
    Yalniz yansimada gorunen paneller (kameraya ve dagilan isiga gorunmez) atlanir: toon'da hicbir etkileri yok, aynen kalirlar."""
    liste, gorulen = [], set()
    for o in sc.objects:
        me = getattr(o, 'data', None)
        if me is None or not hasattr(me, 'materials') or len(me.materials) == 0:
            continue
        try:
            if not o.visible_camera and not o.visible_diffuse:
                continue
        except Exception:
            pass
        anahtar = (o.type, me.name)
        if anahtar in gorulen:
            continue
        gorulen.add(anahtar)
        liste.append((o, me, [me.materials[i] for i in range(len(me.materials))]))
    return liste


def _toon_uygula(slotlar, hangi):
    """Yuvalara toon karsiliklarini koyar (hangi: 0 RENK, 1 ISIK)."""
    for _o, me, mats in slotlar:
        for i, m in enumerate(mats):
            if m is not None:
                me.materials[i] = toon_cift(m)[hangi]


def _toon_geri(slotlar):
    for _o, me, mats in slotlar or ():
        for i, m in enumerate(mats):
            try:
                me.materials[i] = m
            except Exception:
                pass


def _toon_turdekiler(slotlar, tur):
    """Butun malzemeleri verilen turde ('saydam' | 'yari') olan, o an cizilecek (gizli olmayan) nesneler."""
    turler = TOON_DURUM.setdefault('tur', {})
    out = []
    for o, _me, mats in slotlar:
        if o.hide_render:
            continue
        dolu = [m for m in mats if m is not None]
        if not dolu:
            continue
        for m in dolu:
            toon_cift(m)
        if all(turler.get(m.name) == tur for m in dolu):
            out.append(o)
    return out


def _toon_tmp(ad):
    return os.path.join(TOON_TMP, ad)


def _toon_render(yol):
    r.filepath = yol
    bpy.ops.render.render(write_still=True)


def _toon_tg():
    """toon_gecis.py'nin ad alani (pass yontemi; ilk istendiginde ayri bir ad alaninda calistirilir, sonra bellekte)."""
    g = globals()
    if g.get('_TOON_TG') is None:
        kok_ = os.environ.get("KURYE_TYCOON_KOK", "")
        adaylar = [os.path.join(kok_, "Tools", "Blender", "toon_gecis.py")] if kok_ else []
        try:
            adaylar.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "toon_gecis.py"))
        except Exception:
            pass
        adaylar.append("toon_gecis.py")
        yol = next((a for a in adaylar if os.path.exists(a)), adaylar[0])
        ns = {'__name__': 'toon_gecis', '__file__': yol}
        with open(yol, encoding="utf-8") as fh:
            exec(compile(fh.read(), yol, 'exec'), ns)
        g['_TOON_TG'] = ns
    return g['_TOON_TG']


def _toon_pass_mi():
    """cfg toon_yontem: "pass" (varsayilan) mi, "eski" mi."""
    return str(AYAR.get('toon_yontem', 'pass')).strip().lower() != "eski"


def _toon_gecisler(y_renk, y_isik, poz, renk_gizli=(), y_opak=None):
    """Toon gecisleri (imza ve dosyalar eskisiyle ayni): pass yonteminde (varsayilan) _toon_pass_gecisler, olmazsa / "eski"de
    _toon_gecisler_eski. -> y_opak yazildi mi"""
    if _toon_pass_mi():
        try:
            return _toon_pass_gecisler(y_renk, y_isik, poz, renk_gizli, y_opak)
        except Exception:
            import traceback as _tb
            yaz("UYARI toon pass: bu ve SONRAKI cizimler eski yontemle (RENK + ISIK; yontemler karismasin)\n"
            + _tb.format_exc().replace("Traceback (most recent call last):", "Iz (en son cagri sonda):"))
            AYAR['toon_yontem'] = "eski"
    return _toon_gecisler_eski(y_renk, y_isik, poz, renk_gizli, y_opak)


def _toon_pass_gecisler(y_renk, y_isik, poz, renk_gizli=(), y_opak=None):
    """YENI YONTEM (toon_gecis.py): orijinal malzemelerle tek cizim, render pass'leri -> y_renk / y_isik / y_opak (eski
    gecislerle ayni anlam ve bicim). Saydam (cam) nesneler eskisi gibi cizilmez; soluk izler ('yari') gercek halleriyle cizilir
    (y_opak icin bir kez de izsiz). renk_gizli verilirse (saydam cizim: duvar / oda golge yakalayici) RENK o nesneler kameraya
    gorunmeden pass'ten, ISIK ESKI yolla (golge yakalayicinin alfasi ondan). -> y_opak yazildi mi"""
    tg = _toon_tg()
    ay = tg['tg_ayar'](AYAR)
    px_x = float(r.resolution_x) * float(r.resolution_percentage) / 100.0
    doy = float(ay('toon_pass_doygunluk')) / max(1e-3, float(AYAR.get('toon_doygunluk', 1.0)))
    slotlar = _toon_slotlar()
    saydamlar = _toon_turdekiler(slotlar, 'saydam')
    yarilar = _toon_turdekiler(slotlar, 'yari')
    onceki_yol = r.filepath
    kamera_gizli, opak = [], False
    t0 = time.time()

    def bir(yr, yi):
        g = tg['tg_ciz'](sc, _toon_render, _toon_tmp("toon_gecis.exr"), AYAR.get('toon_ao_mesafe'), ay, yaz)
        renk, isik, bilgi = tg['tg_renk_isik'](g, ay, poz, px_x, doy, AYAR.get('toon_ao_tavan', 1.0), yaz)
        if yr is not None:
            _yaz_png(renk, yr)
        if yi is not None:
            _yaz_png(isik, yi)
        return bilgi
    try:
        for o in saydamlar:
            o.hide_render = True
        bilgi = None
        if renk_gizli:
            if y_renk is not None:
                for o in renk_gizli:
                    try:
                        if o.visible_camera:
                            o.visible_camera = False
                            kamera_gizli.append(o)
                    except Exception:
                        pass
                bilgi = bir(y_renk, None)
                if y_opak is not None and yarilar:
                    for o in yarilar:
                        o.hide_render = True
                    bir(y_opak, None)
                    opak = True
                    for o in yarilar:
                        o.hide_render = False
        else:
            bilgi = bir(y_renk, y_isik)
            if y_opak is not None and yarilar:
                for o in yarilar:
                    o.hide_render = True
                bir(y_opak, None)
                opak = True
    finally:
        for o in kamera_gizli:
            try:
                o.visible_camera = True
            except Exception:
                pass
        for o in saydamlar + yarilar:
            o.hide_render = False
        r.filepath = onceki_yol
    if renk_gizli:
        _toon_gecisler_eski(None, y_isik, poz)        # golge yakalayicili ISIK (alfa = nesne + golge)
    yaz("toon pass: %.0f sn" % (time.time() - t0), bilgi if bilgi is not None else "")
    return opak


def _toon_gecisler_eski(y_renk, y_isik, poz, renk_gizli=(), y_opak=None):
    """ESKI YONTEM. O anki render ayarlariyla (kamera, cozunurluk, kirpma, saydam film, gorunen gruplar) toon gecislerini cizer:
    y_renk (None: cizilmez) RENK, y_isik ISIK (pozlamasi poz). renk_gizli: RENK ciziminde kameraya gorunmeyecek nesneler (saydam
    cizimlerde duvar ve oda). y_opak verilirse ve sahnede soluk iz ('yari') varsa RENK bir kez de izsiz cizilir (opak nesnelerin
    rengi ve alfasi). Saydam (cam) nesneler hicbir geciste cizilmez; soluk izler ISIK'ta cizilmez (AO isinlarini kesmesinler).
    Malzeme yuvalari, gorunurlukler ve render ayarlari cikista eski haline doner. -> y_opak yazildi mi"""
    vs, cy = sc.view_settings, sc.cycles
    onceki = (vs.view_transform, vs.look, vs.exposure, r.filepath, cy.samples)
    ayarlar = {}
    for ad in ("use_denoising", "max_bounces", "use_adaptive_sampling"):
        try:
            ayarlar[ad] = getattr(cy, ad)
        except Exception:
            pass
    slotlar = _toon_slotlar()
    saydamlar = _toon_turdekiler(slotlar, 'saydam')
    yarilar = _toon_turdekiler(slotlar, 'yari')
    kamera_gizli = []
    opak_yazildi = False
    try:
        try:
            vs.view_transform = 'Standard'       # renkler ve isik miktari bozulmadan
            vs.look = 'None'
        except Exception:
            pass
        for o in saydamlar:
            o.hide_render = True
        if y_renk is not None:
            vs.exposure = 0.0
            _toon_uygula(slotlar, 0)
            for ad, deger in (("use_denoising", False), ("max_bounces", 0), ("use_adaptive_sampling", False)):
                try:
                    setattr(cy, ad, deger)
                except Exception:
                    pass
            cy.samples = max(8, min(int(onceki[4]), int(AYAR['toon_ornek_renk'])))
            for o in renk_gizli:
                try:
                    if o.visible_camera:
                        o.visible_camera = False
                        kamera_gizli.append(o)
                except Exception:
                    pass
            _toon_render(y_renk)
            if y_opak is not None and yarilar:
                for o in yarilar:
                    o.hide_render = True
                _toon_render(y_opak)
                opak_yazildi = True
            for o in kamera_gizli:
                o.visible_camera = True
            kamera_gizli = []
            for ad, deger in ayarlar.items():
                try:
                    setattr(cy, ad, deger)
                except Exception:
                    pass
            cy.samples = onceki[4]
        for o in yarilar:
            o.hide_render = True
        _toon_uygula(slotlar, 1)
        vs.exposure = float(poz)
        _toon_render(y_isik)
    finally:
        _toon_geri(slotlar)
        for o in kamera_gizli:
            try:
                o.visible_camera = True
            except Exception:
                pass
        for o in saydamlar + yarilar:
            o.hide_render = False
        for ad, deger in ayarlar.items():
            try:
                setattr(cy, ad, deger)
            except Exception:
                pass
        try:
            vs.view_transform = onceki[0]
            vs.look = onceki[1]
        except Exception:
            pass
        vs.exposure = onceki[2]
        r.filepath = onceki[3]
        cy.samples = onceki[4]
    return opak_yazildi


def _toon_parlaklik(a):
    return a[:, :, 0] * TOON_PARLAKLIK[0] + a[:, :, 1] * TOON_PARLAKLIK[1] + a[:, :, 2] * TOON_PARLAKLIK[2]


def _toon_kutu_toplam(a, rr, np):
    """(h, w[, k]) dizinin her pikselinde (2rr+1) x (2rr+1) kutunun TOPLAMI (kenarlar kenar degeriyle uzatilir). Tam sayi dizide
    sonuc kesindir (yuvarlama yok): ayni girdiler her zaman ayni ciktiyi verir."""
    if rr < 1:
        return a
    for eksen in (0, 1):
        dolgu = [(0, 0)] * a.ndim
        dolgu[eksen] = (rr + 1, rr)
        c = np.cumsum(np.pad(a, dolgu, mode='edge'), axis=eksen, dtype=(np.int64 if a.dtype.kind in 'iu' else np.float64))
        n = a.shape[eksen]
        a = np.take(c, np.arange(2 * rr + 1, 2 * rr + 1 + n), axis=eksen) - np.take(c, np.arange(0, n), axis=eksen)
    return a


def _toon_isik_ayir(ham, np):
    """Isik cizimi (h, w, 3) -> (isik, m): m isik yayanlarin maskesi (kameraya macenta gorunurler; kenarlarda kismi); isikta
    onlarin yeri beyaz."""
    m = np.clip((np.minimum(ham[:, :, 0], ham[:, :, 2]) - ham[:, :, 1] - 0.3) / 0.5, 0.0, 1.0)
    return ham * (1.0 - m[:, :, None]) + m[:, :, None], m


def _toon_isik_bulanik(li, px_x, np, agirlik=None):
    """Isik cizimini esiklemeden once bulaniklastirir ve parlakligini verir (h, w). agirlik yoksa (opak cizim) hesap 8 bit tam
    sayilarla yapilir: tabanla ayni girdiler bit bit ayni sonucu verir (isik katmanlarinda sahte fark kalmasin). agirlik
    (saydam cizimlerde nesnenin alfasi) varsa agirlikli ortalama: nesnenin disindaki bos pikseller isigi karartmaz."""
    rr = int(round(float(AYAR['toon_isik_bulanik']) * px_x / 1920.0))
    if agirlik is None:
        q = np.rint(np.clip(li, 0.0, 1.0) * 255.0).astype(np.int64)
        if rr >= 1:
            q = _toon_kutu_toplam(q, rr, np)
            q = q.astype(np.float64) / float((2 * rr + 1) ** 2 * 255)
        else:
            q = q.astype(np.float64) / 255.0
        return _toon_parlaklik(q).astype(np.float32)
    w = np.clip(agirlik, 0.0, 1.0).astype(np.float64)
    if rr >= 1:
        ust = _toon_kutu_toplam(li.astype(np.float64) * w[:, :, None], rr, np)
        alt = _toon_kutu_toplam(w, rr, np)
        li = np.where(alt[:, :, None] > 1e-3, ust / np.maximum(alt[:, :, None], 1e-3), li)
    return _toon_parlaklik(li).astype(np.float32)


# LEKE DUZELTMESI (ana_menu_garaj.py > TUR 4 ile ayni; commit ad1ede37): genis duz yuzeyde (duvar, tavan) isik cok yavas degisir;
# isik ciziminin dusuk frekansli gurultusu (az ornek + denoiser lekesi) ve kose AO'su bu gecisin kademe sinirini amip gibi
# dalgalandirir. Opak cizimlerde (sahne.png ve ona gomulen yamalar: _toon_birlestir_opak) esikten once isik parlakligi kenar
# korumali dusuk frekans suzgecinden gecer (kendi kendine rehberli suzgec; toon_yumusat / _esik / _tekrar); kucuk ayrinti
# (toon_yumusat_ayrinti) suzulmemis isigi kullanir; asagi bakan yuzlerde AO yok (toon_ao_tavan). Yamalar zaten tabanin
# gecislerine gomulup TAM KARE kademelendigi icin suzgec tabanla ayni cevreyi gorur: dikis olmaz. Olcu (eps ve ayrinti):
# sonuk odanin en ust esigi (toon_yuzde'nin sonuncusu; garajda en ust esik). Saydam cizimler ve yakin cekim (yalniz nesne) aynen.
# toon_yumusat 0 iken birlesim eskisiyle bayt bayt ayni.
def _toon_kutu_ort(a, r, np):
    """Kutu ortalamasi (kenar tekrarlanir; float)."""
    if r < 1:
        return a
    return (_toon_kutu_toplam(a.astype(np.float64), r, np) / float((2 * r + 1) ** 2)).astype(np.float32)


def _toon_kutu2(a, r, np):
    """Iki kez ust uste kutu bulanikligi (yaricap r / 2 + r / 2: cadir cekirdek; tek kutunun kare izi kalmaz)."""
    h = max(1, int(round(r / 2.0)))
    return _toon_kutu_ort(_toon_kutu_ort(a, h, np), h, np)


def _toon_rehberli(p, r, eps, np):
    """Kendi kendine rehberli suzgec (guided filter, He 2010): r yaricapli pencerede degisimi eps'ten kucuk yerler pencerenin
    ortalamasina iner (duz yuzeydeki yavas isik gecisi ve leke gurultusu), buyuk sicramalar (nesne siniri, yuz yonu) yerinde kalir."""
    m = _toon_kutu2(p, r, np)
    v = np.maximum(_toon_kutu2(p * p, r, np) - m * m, 0.0)
    a = v / (v + eps)
    b = m - a * m
    return _toon_kutu2(a, r, np) * p + _toon_kutu2(b, r, np)


def _toon_yumusat(l, px_x, birim, np):
    """Isik parlakligini (h, w) ESIKLEMEDEN ONCE genis duz yuzeylerde dusuk frekansa indirir (ana_menu_garaj.py > _toon_yumusat'in
    aynisi; ayarlar AYAR'dan). birim: esiklerin olcusu."""
    r = int(round(float(AYAR.get('toon_yumusat') or 0.0) * px_x / 1920.0))
    if r < 2:
        return l
    l = l.astype(np.float32)
    birim = max(1e-3, float(birim))
    eps = (float(AYAR['toon_yumusat_esik']) * birim) ** 2
    q = l
    for _ in range(max(1, int(AYAR.get('toon_yumusat_tekrar') or 1))):
        q = _toon_rehberli(q, r, eps, np)
    # ayrinti maskesi: kucuk pencerede (~2 px) parlaklik oynamasi buyukse orasi ayrintidir, isik aynen kalir
    rs = max(1, int(round(2.0 * px_x / 1920.0)))
    mo = _toon_kutu_ort(l, rs, np)
    d = np.sqrt(np.maximum(_toon_kutu_ort(l * l, rs, np) - mo * mo, 0.0)) / birim
    d0, d1 = [float(x) for x in AYAR['toon_yumusat_ayrinti']]
    x = np.clip((d - d0) / max(1e-6, d1 - d0), 0.0, 1.0)
    w = 1.0 - x * x * (3.0 - 2.0 * x)
    w = np.clip(_toon_kutu_ort(w, 2 * rs, np), 0.0, 1.0) ** 2      # ayrintinin cevresi de korunur (yumusak gecis)
    return (l + (q - l) * w).astype(np.float32)


def toon_kademele(a, l, m, esikler, kademeler, np):
    """Duz renkler a (h, w, 3; goruntu degeri) x kademe(l). l: bulaniklastirilmis isik parlakligi (h, w); m: isik yayan maskesi
    (h, w): orada renk aynen kalir. esikler: kademe sinirlari (kucukten buyuge), kademeler: len(esikler) + 1 renk. -> (h, w, 3)"""
    g = max(1e-4, float(AYAR['toon_gecis']))
    l = np.maximum(l, m)
    a = a.astype(np.float32)
    gri = a.mean(axis=2, keepdims=True)
    a = np.clip(gri + (a - gri) * float(AYAR['toon_doygunluk']), 0.0, 1.0)
    renkler = [np.array([float(x) for x in c[:3]], dtype=np.float32) for c in kademeler]
    esikler = list(esikler)[:len(renkler) - 1]
    s = np.zeros_like(a)
    onceki = None
    for i, c in enumerate(renkler):
        if i < len(esikler):
            x = np.clip((l - (esikler[i] - g)) / (2.0 * g), 0.0, 1.0)
            w = (x * x * (3.0 - 2.0 * x))[:, :, None]
            if onceki is not None:
                w = np.minimum(onceki, w)
        else:
            w = 0.0
        pay = (1.0 if onceki is None else onceki) - w          # bu kademenin payi
        s = s + a * c * pay
        onceki = w
    s = np.clip(s, 0.0, 1.0)
    tb = np.array([float(x) for x in AYAR['toon_taban'][:3]], dtype=np.float32)
    s = s + (1.0 - s) * tb
    mm = m[:, :, None]
    return np.clip(s * (1.0 - mm) + a * mm, 0.0, 1.0)


def _toon_birlestir_opak(renk, isik, np):
    """Opak tam kare: RENK (h, w, >=3) ve ISIK (h, w, >=3) -> (h, w, 4) (alfa 1). Esikler tabaninkiler (alti kademe)."""
    hh, ww = min(renk.shape[0], isik.shape[0]), min(renk.shape[1], isik.shape[1])
    li, m = _toon_isik_ayir(isik[:hh, :ww, :3].astype(np.float32), np)
    l = _toon_isik_bulanik(li, ww, np)
    esik = list(TOON_DURUM['esik'])
    birim = esik[max(0, min(len(esik), len(AYAR['toon_yuzde'])) - 1)]      # sonuk odanin en ust esigi
    l = _toon_yumusat(l, SG, birim, np)          # LEKE: genis duz yuzeylerde kademe siniri temiz, buyuk egri (toon_kademele m'yi sonra ekler)
    cik = np.ones((hh, ww, 4), dtype=np.float32)
    cik[:, :, :3] = toon_kademele(renk[:hh, :ww, :3], l, m, TOON_DURUM['esik'], AYAR['toon_kademe'], np)
    return cik


def _toon_taban():
    """Tabanin (sahne.png: lambalar sonuk) gecisleri: (renk, isik) dizileri (SY, SG, 3); bellekte yoksa TOON_TMP'den. Yoksa None."""
    if 'taban' in TOON_DURUM:
        return TOON_DURUM['taban']
    TOON_DURUM['taban'] = None
    try:
        yr, yi = _toon_tmp("taban_renk.png"), _toon_tmp("taban_isik.png")
        if os.path.exists(yr) and os.path.exists(yi):
            a, b = _oku(yr), _oku(yi)
            if a.shape[0] == SY and a.shape[1] == SG and b.shape[0] == SY and b.shape[1] == SG:
                TOON_DURUM['taban'] = (a[:, :, :3].copy(), b[:, :, :3].copy())
            else:
                yaz("UYARI toon: taban gecislerinin boyu tabloyla tutmuyor (once tam uretim ya da 'sahne')")
        else:
            yaz("UYARI toon: taban gecisleri yok (%s); once tam uretim ya da 'sahne'" % TOON_TMP)
    except Exception as e:
        yaz("toon: taban gecisleri okunamadi:", e)
    return TOON_DURUM['taban']


def toon_sahne_ciz(yol):
    """render_sahne'nin cizimi (tam kare, opak): gecisler TOON_TMP/taban_*.png'ye, kademeli birlesim yol'a."""
    import numpy as np
    yr, yi = _toon_tmp("taban_renk.png"), _toon_tmp("taban_isik.png")
    _toon_gecisler(yr, yi, TOON_DURUM['poz'])
    renk, isik = _oku(yr), _oku(yi)
    TOON_DURUM['taban'] = (renk[:, :, :3].copy(), isik[:, :, :3].copy())
    _yaz_png(_toon_birlestir_opak(renk, isik, np), yol)
    _TABAN.pop("dizi", None)        # sahne.png degisti: isik katmanlari yenisinden fark alsin


def toon_yama_ciz(yol, kutu_px, renk_tam=False):
    """Sahnenin bir dikdortgeninin (sahne pikseli, sol ustten) o anki halinin (yanan lamba, kapali anahtar...) toon cizimi: yol'a
    opak kirpinti (orijinal cizimin yazdigi gibi; cagiran sonra farka / yumusak kenarli yamaya cevirir).
    Kirpintinin gecisleri tabanin gecislerine gomulur ve TAM KARE yeniden kademelenir (bulaniklik ve esikler tabanla ayni):
    isik yalniz tabandan gercekten farkli oldugu yerde alinir (toon_fark; iki cizim arasindaki gurultu kademe sinirini
    oynatmasin), renk yalniz isik yayanlarda (yanan tup) ya da renk_tam ise (geometri degisti: anahtarin tusu) butun kirpintida."""
    import numpy as np
    x0, y0, x1, y1 = kutu_px
    yr, yi = _toon_tmp("yama_renk.png"), _toon_tmp("yama_isik.png")
    _toon_gecisler(yr, yi, TOON_DURUM['poz'])
    rk, ik = _oku(yr)[:, :, :3].astype(np.float32), _oku(yi)[:, :, :3].astype(np.float32)
    h, w = min(y1 - y0, rk.shape[0], ik.shape[0]), min(x1 - x0, rk.shape[1], ik.shape[1])
    rk, ik = rk[:h, :w], ik[:h, :w]
    taban = _toon_taban()
    if taban is None:
        yaz("UYARI toon: taban yok, yama tek basina kademelendi (kenarlarinda tabanla tutmayabilir)")
        _yaz_png(_toon_birlestir_opak(rk, ik, np), yol)
        return
    renk, isik = taban[0].astype(np.float32).copy(), taban[1].astype(np.float32).copy()
    # satirlar alttan yukari (Blender): kirpintinin ilk satiri sahnenin SY - y1. satiri
    sy0, sx0 = SY - y1, x0
    tr, ti = renk[sy0:sy0 + h, sx0:sx0 + w], isik[sy0:sy0 + h, sx0:sx0 + w]
    h, w = tr.shape[0], tr.shape[1]
    rk, ik = rk[:h, :w], ik[:h, :w]
    _l1, m1 = _toon_isik_ayir(ik, np)
    _l0, m0 = _toon_isik_ayir(ti, np)
    mm = np.maximum(m0, m1)
    e = max(1e-3, float(AYAR['toon_fark']))
    d = np.abs(_toon_parlaklik(ik) - _toon_parlaklik(ti))
    wi = np.maximum(np.clip((d - e) / e, 0.0, 1.0), (mm > 0.02).astype(np.float32))[:, :, None]
    wr = np.ones((h, w, 1), dtype=np.float32) if renk_tam else (mm > 0.02).astype(np.float32)[:, :, None]
    isik[sy0:sy0 + h, sx0:sx0 + w] = ti + (ik - ti) * wi
    renk[sy0:sy0 + h, sx0:sx0 + w] = tr + (rk - tr) * wr
    tam = _toon_birlestir_opak(renk, isik, np)
    _yaz_png(tam[sy0:sy0 + h, sx0:sx0 + w].copy(), yol)


def _toon_ustune(ust_renk, ust_alfa, alt_renk, alt_alfa, np):
    """Duz alfali iki katman: ust, altin ustune. -> (renk, alfa)"""
    a = ust_alfa + alt_alfa * (1.0 - ust_alfa)
    c = (ust_renk * ust_alfa[:, :, None] + alt_renk * (alt_alfa * (1.0 - ust_alfa))[:, :, None]) / np.maximum(a, 1e-4)[:, :, None]
    return c, a


def toon_saydam_ciz(yol):
    """Saydam cizimler (asili odul, bos yuva, levha, fare karesi; duvar ve oda golge yakalayici): yol'a duz alfali PNG.
    RENK'te duvar, oda ve armaturler kameraya gorunmez (alfa = nesne); ISIK'ta golge yakalayici (alfa = nesne + golge; PNG duz
    alfali oldugu icin nesnenin aldigi isik = renk x alfa / nesnenin alfasi). Katmanlar (ustten alta): nesne (RENK x kademe),
    duvara dusen golge (duz lacivert, iki basamak), soluk izler (duz lacivert, kendi saydamligiyla)."""
    import numpy as np
    yr, yi, yo = _toon_tmp("saydam_renk.png"), _toon_tmp("saydam_isik.png"), _toon_tmp("saydam_opak.png")
    gizli = [o for g in ("duvar", "oda", "lamba") for o in GRUP.get(g, ())]
    opak_var = _toon_gecisler(yr, yi, TOON_DURUM['poz'], gizli, yo)
    R, I = _oku(yr).astype(np.float32), _oku(yi).astype(np.float32)
    O = _oku(yo).astype(np.float32) if opak_var else R
    if R.shape[2] < 4 or I.shape[2] < 4 or O.shape[2] < 4:
        raise ValueError("toon: saydam cizimde alfa kanali yok")
    h, w = min(R.shape[0], I.shape[0], O.shape[0]), min(R.shape[1], I.shape[1], O.shape[1])
    R, I, O = R[:h, :w], I[:h, :w], O[:h, :w]
    a_hep, a_o, A = np.clip(R[:, :, 3], 0.0, 1.0), np.clip(O[:, :, 3], 0.0, 1.0), np.clip(I[:, :, 3], 0.0, 1.0)
    # nesnenin aldigi isik
    lw = np.clip(I[:, :, :3] * A[:, :, None] / np.maximum(a_o, 0.05)[:, :, None], 0.0, 1.0) * (a_o > 0.02)[:, :, None]
    li, m = _toon_isik_ayir(lw, np)
    m = m * (a_o > 0.02)
    px_x = float(r.resolution_x) * float(r.resolution_percentage) / 100.0
    l = _toon_isik_bulanik(li, px_x, np, a_o)
    c_o = toon_kademele(O[:, :, :3], l, m, TOON_DURUM['esik'], AYAR['toon_kademe'], np)
    # duvara dusen golge: yakalayicinin alfasindan nesne cikarilir, hafif bulaniklastirilir, iki sert basamak
    s = np.clip((A - a_o) / np.maximum(1.0 - a_o, 1e-3), 0.0, 1.0) * (a_o < 0.98)
    rr = max(1, int(round(float(AYAR['toon_isik_bulanik']) * px_x / 1920.0)))
    s = (_toon_kutu_toplam(s.astype(np.float64), rr, np) / float((2 * rr + 1) ** 2)).astype(np.float32)
    ge, ga = [float(x) for x in AYAR['toon_golge_esik']], [float(x) for x in AYAR['toon_golge_alfa']]
    a_s = np.zeros((h, w), dtype=np.float32)
    onceki = 0.0
    for esik, alfa in zip(ge, ga):
        x = np.clip((s - (esik - 0.02)) / 0.04, 0.0, 1.0)
        a_s = a_s + (x * x * (3.0 - 2.0 * x)) * (alfa - onceki)
        onceki = alfa
    c_s = np.empty((h, w, 3), dtype=np.float32)
    c_s[:, :] = [float(x) for x in AYAR['toon_golge_renk'][:3]]
    # soluk izler: iki RENK ciziminin alfa farki
    a_z = np.clip((a_hep - a_o) / np.maximum(1.0 - a_o, 1e-3), 0.0, 1.0) * (a_o < 0.98) if opak_var else np.zeros((h, w), dtype=np.float32)
    c_z = np.empty((h, w, 3), dtype=np.float32)
    c_z[:, :] = [float(x) for x in AYAR['toon_iz_renk'][:3]]
    c_alt, a_alt = _toon_ustune(c_s, a_s, c_z, a_z.astype(np.float32), np)
    c, a = _toon_ustune(c_o, a_o, c_alt, a_alt, np)
    cik = np.zeros((h, w, 4), dtype=np.float32)
    cik[:, :, :3] = np.clip(c, 0.0, 1.0) * (a > 0.0)[:, :, None]
    cik[:, :, 3] = np.where(a < 1.5 / 255.0, 0.0, a)
    _yaz_png(cik, yol)


def _toon_poz_bul(poz, etiket):
    """Isik ciziminin pozlamasi: o anki sahne ve kamerayla dusuk cozunurluklu isik cizimleri; parlakligin %99'luk degeri 0.88'e
    (goruntu degeri) gelecek pozlama. Beyaz yuzeyli isik cizimi orijinal pozlamada patlayabilir (ust kademeler birlesir) ya da
    karanlik kalabilir; 'Standard' donusumde pozlama dogrusal carpan oldugu icin tek olcum yeter (patlamissa 2 durak kisilip
    yeniden olculur). Cozunurluk yuzdesi ve ornek sayisi cikista eski haline doner."""
    import numpy as np
    y = _toon_tmp("olcum.png")
    onceki = (r.resolution_percentage, sc.cycles.samples)
    try:
        r.resolution_percentage = 25
        sc.cycles.samples = 24
        for _deneme in range(6):
            _toon_gecisler(None, y, poz)
            a = _oku(y)
            l = _toon_parlaklik(a)
            if a.shape[2] >= 4 and r.film_transparent:
                l = l[a[:, :, 3] > 0.5]
            if l.size < 16:
                yaz("UYARI toon: pozlama olculemedi (%s: bos kare); %.2f kullanildi" % (etiket, poz))
                break
            p = float(np.percentile(l, 99.0))
            if p >= 0.965:
                poz -= 2.0
                continue
            if p <= 0.10:
                poz += 2.0
                continue
            poz += math.log(_toon_dogrusal(0.88) / max(1e-5, _toon_dogrusal(p)), 2.0)
            break
    finally:
        r.resolution_percentage = onceki[0]
        sc.cycles.samples = onceki[1]
    yaz("toon: isik pozlamasi (%s) %.2f" % (etiket, poz))
    return poz


def _toon_esik_duzelt(t):
    """Esikler kucukten buyuge, aralarinda en az 0.02, 0.03-0.96 arasinda."""
    t = [float(x) for x in t]
    n = len(t)
    t[-1] = max(0.03 + 0.02 * (n - 1), min(0.96, t[-1]))
    for i in range(n - 2, -1, -1):
        t[i] = min(t[i], t[i + 1] - 0.02)
    t[0] = max(0.03, t[0])
    for i in range(1, n):
        t[i] = max(t[i], t[i - 1] + 0.02)
    return tuple(min(0.985, x) for x in t)


def toon_hazirla():
    """Sahne ve isiklar kurulduktan sonra, cizimlerden once (bir kez): isiklar sertlesir; malzeme karsiliklari kurulur; isik
    ciziminin pozlamasi ve alti kademenin bes esigi bulunur (ya da TOON_TMP/toon_esik.json'dan okunur: yalniz-parca kipinde,
    'sahne' istenmediyse; boylece parcalar diskteki tabanla ayni kademelere oturur)."""
    import numpy as np
    os.makedirs(TOON_TMP, exist_ok=True)
    kb, ka, kd = float(AYAR['toon_isik_boy']), float(AYAR['toon_alan_boy']), float(AYAR['toon_dolgu'])
    for lo in [o for o in sc.objects if o.type == 'LIGHT']:
        try:
            ld = lo.data
            if lo.name in ("kapi", "dolgu"):
                ld.size = ld.size * ka
                try:
                    ld.size_y = ld.size_y * ka
                except Exception:
                    pass
                if lo.name == "dolgu":
                    ld.energy = ld.energy * kd
            elif ld.type in ('POINT', 'SPOT'):
                ld.shadow_soft_size = ld.shadow_soft_size * kb
        except Exception as e:
            yaz("toon: isik ayarlanamadi:", lo.name, e)
    n = 0
    for _o, _me, mats in _toon_slotlar():
        for m in mats:
            if m is not None:
                toon_cift(m)
                n += 1
    for m in (M_TUP, M_TUP_SONUK):
        toon_cift(m)
    turler = TOON_DURUM.get('tur', {})
    yaz("toon malzemeleri: %d yuva, %d malzeme (%s)" % (n, len(turler), ", ".join(
        "%s %d" % (t, sum(1 for v in turler.values() if v == t)) for t in ('duz', 'isikli', 'saydam', 'yari', 'aynen'))))
    yol = _toon_tmp("toon_esik.json")
    if AYAR.get('toon_esik') and AYAR.get('toon_poz') is not None:
        TOON_DURUM['esik'] = _toon_esik_duzelt(AYAR['toon_esik'])
        TOON_DURUM['poz'] = float(AYAR['toon_poz'])
        yaz("toon esikleri (cfg):", TOON_DURUM['esik'], "poz", TOON_DURUM['poz'])
        return
    if SADECE and "sahne" not in SADECE and os.path.exists(yol):
        try:
            with open(yol, "r", encoding="utf-8") as fh:
                v = json.load(fh)
            TOON_DURUM['esik'] = _toon_esik_duzelt(v["esik"])
            TOON_DURUM['poz'] = float(v["poz"])
            if v.get("yakin_poz") is not None:
                TOON_DURUM['yakin_poz'] = float(v["yakin_poz"])
            yaz("toon esikleri (diskten):", TOON_DURUM['esik'], "poz", TOON_DURUM['poz'])
            return
        except Exception as e:
            yaz("UYARI toon: %s okunamadi, yeniden olculuyor (parcalar diskteki tabanla tutmayabilir):" % yol, e)
    elif SADECE and "sahne" not in SADECE:
        yaz("UYARI toon: esik dosyasi yok, olculuyor (once tam uretim calismaliydi; parcalar diskteki tabanla tutmayabilir)")
    # olcum: tam kare, dusuk cozunurluk; once butun lambalar yanarken pozlama, sonra yanik ve sonuk dagilim
    goster("sahne")
    r.use_border = False
    r.use_crop_to_border = False
    r.film_transparent = False
    r.image_settings.color_mode = 'RGB'
    r.resolution_x, r.resolution_y = SG, SY
    lamba_yak(None)
    poz = AYAR.get('toon_poz')
    poz = float(poz) if poz is not None else _toon_poz_bul(float(AYAR["pozlama"]), "sahne")
    onceki = (r.resolution_percentage, sc.cycles.samples)
    try:
        r.resolution_percentage = 25
        sc.cycles.samples = 32
        y = _toon_tmp("olcum.png")
        _toon_gecisler(None, y, poz)
        l_yanik = _toon_parlaklik(_oku(y))
        lamba_yak(set())
        _toon_gecisler(None, y, poz)
        l_sonuk = _toon_parlaklik(_oku(y))
    finally:
        r.resolution_percentage = onceki[0]
        sc.cycles.samples = onceki[1]
        lamba_yak(None)
    if AYAR.get('toon_esik'):
        t = list(AYAR['toon_esik'])
    else:
        t = [float(np.percentile(l_sonuk, float(x))) for x in AYAR['toon_yuzde']]
        ust = l_yanik[l_yanik > t[-1] + 0.02]
        if ust.size >= 200:
            t += [float(np.percentile(ust, float(x))) for x in AYAR['toon_yuzde_ust']]
        else:
            yaz("UYARI toon: lambalar yanarken ust kademeye cikan piksel az; ust esikler esit aralikla kondu")
            t += [t[-1] + (0.95 - t[-1]) * k for k in (1.0 / 3.0, 2.0 / 3.0)]
    TOON_DURUM['esik'] = _toon_esik_duzelt(t)
    TOON_DURUM['poz'] = poz
    yaz("toon esikleri (kademe sinirlari, koyudan aciga):", TOON_DURUM['esik'], "poz %.2f" % poz)
    _toon_esik_yaz()


def _toon_esik_yaz():
    try:
        with open(_toon_tmp("toon_esik.json"), "w", encoding="utf-8", newline="\n") as fh:
            json.dump({"esik": [round(x, 5) for x in TOON_DURUM['esik']], "poz": round(TOON_DURUM['poz'], 4),
                       "yakin_poz": TOON_DURUM.get('yakin_poz')}, fh)
            fh.write("\n")
    except Exception as e:
        yaz("toon: esikler yazilamadi:", e)


def toon_yakin_ciz(yol):
    """render_yakin'in cizimi (yalniz odul, studyo isiklari, saydam zemin): RENK + ISIK; dort kademe, esikler bu karenin
    (yalniz odulun) isik dagilimindan. Isik pozlamasi ilk yakin cekimde olculur (isiklar odule gore ayni yerde: hepsinde gecerli)."""
    import numpy as np
    if TOON_DURUM.get('yakin_poz') is None:
        p = AYAR.get('toon_yakin_poz')
        TOON_DURUM['yakin_poz'] = float(p) if p is not None else _toon_poz_bul(float(sc.view_settings.exposure), "yakin cekim")
        _toon_esik_yaz()
    yr, yi = _toon_tmp("yakin_renk.png"), _toon_tmp("yakin_isik.png")
    _toon_gecisler(yr, yi, TOON_DURUM['yakin_poz'])
    R, I = _oku(yr).astype(np.float32), _oku(yi).astype(np.float32)
    if R.shape[2] < 4 or I.shape[2] < 4:
        raise ValueError("toon: yakin cekimde alfa kanali yok")
    h, w = min(R.shape[0], I.shape[0]), min(R.shape[1], I.shape[1])
    R, I = R[:h, :w], I[:h, :w]
    a_o = np.clip(R[:, :, 3], 0.0, 1.0)
    lw = np.clip(I[:, :, :3] * np.clip(I[:, :, 3:4], 0.0, 1.0) / np.maximum(a_o, 0.05)[:, :, None], 0.0, 1.0) * (a_o > 0.02)[:, :, None]
    li, m = _toon_isik_ayir(lw, np)
    m = m * (a_o > 0.02)
    l = _toon_isik_bulanik(li, 1920.0, np, a_o)
    sec = l[(a_o > 0.5) & (m < 0.5)]
    if sec.size >= 64:
        esik = _toon_esik_duzelt([float(np.percentile(sec, float(x))) for x in AYAR['toon_yakin_yuzde']])
    else:
        esik = (0.3, 0.5, 0.7)
    cik = np.zeros((h, w, 4), dtype=np.float32)
    cik[:, :, :3] = toon_kademele(R[:, :, :3], l, m, esik, AYAR['toon_yakin_kademe'], np) * (a_o > 0.0)[:, :, None]
    cik[:, :, 3] = a_o
    _yaz_png(cik, yol)


def toon_parlama_yaz(od, taban, n):
    """parlama_<id>_<k>.png (toon): render yok. Yakin cekimin (taban; (h, w, 4), satirlar alttan yukari) alfasiyla kirpilmis duz,
    capraz (35 derece) bir parlama bandi: kalin serit + yaninda ince serit, kenarlari keskin; k. karede odulun bir ucundan obur
    ucuna kayar (orijinaldeki pariltinin gezdigi yerler). Boyu orijinaldeki gibi yakin cekimin parlama_olcek kati."""
    import numpy as np
    olc = max(0.1, min(1.0, float(AYAR["parlama_olcek"])))
    h, w = max(8, int(round(taban.shape[0] * olc))), max(8, int(round(taban.shape[1] * olc)))
    alfa = _boyutla(taban[:, :, 3:4].astype(np.float32), h, w)[:, :, 0]
    kap = np.clip((alfa - 0.5) / 0.1, 0.0, 1.0)
    capraz = math.hypot(w, h)
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    aci = math.radians(35.0)
    # bandin gezdigi yon (resimde sol alttan sag uste dik): satirlar alttan yukari oldugu icin y yukari
    uzak = (-(xs - w / 2.0) * math.sin(aci) + (ys - h / 2.0) * math.cos(aci)) / capraz
    renk = [float(x) for x in AYAR['toon_parlama_renk'][:3]]
    guc = float(AYAR['toon_parlama_alfa'])
    kenar = 1.0 / capraz                      # bir piksellik yumusatma (kenar disi olmasin)
    for k in range(n):
        s_ = 0.0 if n == 1 else -0.36 + 0.72 * k / (n - 1)
        d = uzak - s_
        kalin = np.clip((0.045 - np.abs(d)) / kenar + 0.5, 0.0, 1.0)
        ince = np.clip((0.011 - np.abs(d - 0.078)) / kenar + 0.5, 0.0, 1.0)
        a = np.maximum(kalin, ince) * kap * guc
        cik = np.zeros((h, w, 4), dtype=np.float32)
        cik[:, :, 0], cik[:, :, 1], cik[:, :, 2] = renk[0], renk[1], renk[2]
        cik[:, :, :3] *= (a > 0.0)[:, :, None]
        cik[:, :, 3] = a
        py = os.path.join(CIKTI, "parlama_%s_%d.png" % (od["id"], k))
        _yaz_png(cik, py)
        yaz("yazildi (toon, cizim)", os.path.basename(py))


# ------------------------------------------------------------------ ust kisim yamalari (ust.png, ust_isik.png, ust_parlak.png, ust_kart.png)
# Nesneler ve yontem: yukarida "ust kisim: sahnenin parcasi olan baslik esyalari". Hizli deneme: KURYE_ODUL_SADECE=ust
# (Unity: Kurye Tycoon > Blender > Odul duvari: yalniz ust kisim ...): sahnenin yalniz kucuk bir dikdortgeni bes kez + iri etiket
# bir kez cizilir (tam uretimin kucuk bir kesri). Diskteki sahne.png (toon'da ayrica TOON_TMP'deki taban gecisleri) GUNCEL olmali.
USTK_SPOT = {}


def ustk_lamba():
    """Levhaya en yakin sayfa lambasi (onun isigiyla ust_isik.png acilir); lamba yoksa None."""
    adaylar = sorted(set(SAYFA_ISIK) | set(LAMBA_TUP))
    return adaylar[0] if adaylar else None


def ustk_kutusu():
    """Yamanin sahne.png'deki dikdortgeni (sahne pikseli, sol ustten; tam piksel): (x0, y0, x1, y1)."""
    x0, z0, x1, z1 = ustk_yama_dunya()
    return _piksel_kutu(x0, z0, x1, z1, DUVAR_Y)


def ustk_kart_kutusu():
    """Iri aciklama etiketinin (ust_kart.png) sahnedeki dikdortgeni (sahne pikseli; sicimiyle birlikte)."""
    k = ustk_olcu()["kart"]
    return _piksel_kutu(k[0] - 0.03, k[1] - 0.03, k[2] + 0.03, k[3] + 0.145, k[4])


def ustk_kart2_kutusu():
    """Yeni 3B kraft soru kartinin (ust_kart2.png) sahnedeki dikdortgeni (sahne pikseli; sicimiyle birlikte). Paylar eski
    etiketle ayni: resmin orani ve sicimin resimdeki yeri degismez."""
    k = ustk2_olcu()["kart"]
    return _piksel_kutu(k[0] - 0.03, k[1] - 0.03, k[2] + 0.03, k[3] + 0.010 + USTK2["sicim_ust"], k[4])


def ustk_canli():
    """canli.json > ust: arayuzun (UiAlbumUstSahne.cs) yamalari, yazilari ve tiklanan alanlari koydugu yerler (sahne.png'de 0-1).
    yama: ust*.png'nin dikdortgeni; levha / levhaYazi: baslik belgesi (cercevenin dis kenari) ve kagittaki yazi alani; geri: Geri
    nesnesi (acil cikis tabelasinin kasasi; onunla geriIsik / geriYazi: isikli yuz ve "Geri" alani. Madalyada ikisi de yazilmaz); soru: "?" etiketi; kart / kartYazi: ust_kart.png'nin dikdortgeni ve icindeki yazi alani (arayuz kartin
    yerini kendisi secer: yalniz oranlar kullanilir); lamba: ust_isik.png'yi acan sayfa lambasi (-1: yok)."""
    o = ustk_olcu()

    def kutu_(k):
        return _kutu_uv(k[0], k[1], k[2], k[3], k[4])

    lamba = ustk_lamba()
    cik = dict(yama=_kesir_kutu(ustk_kutusu()), levha=kutu_(o["levha"]), levhaYazi=kutu_(o["levha_yazi"]),
               geri=kutu_(o["geri"]), soru=kutu_(ustk_etiket_kutu(o)),
               kart=_kesir_kutu(ustk_kart_kutusu()), kartYazi=kutu_(o["kart_yazi"]), lamba=-1 if lamba is None else int(lamba))
    if GRUP.get("ust_kart2"):
        # yeni 3B kraft soru karti: kart2 = ust_kart2.png'nin dikdortgeni, kart2Yazi = icindeki bos yazi alani (kart / kartYazi gibi)
        o2 = ustk2_olcu()
        cik["kart2"] = _kesir_kutu(ustk_kart2_kutusu())
        cik["kart2Yazi"] = kutu_(o2["yazi"])
    if USTK_CIKIS_VAR:
        # acil cikis tabelasi (u385): geri = kasa; geriIsik = isikli yuz (arayuz karanlikta da yanik tutar, kirpistirir);
        # geriYazi = yuzun sag yarisindaki bos alan ("Geri" beyaz, isikli)
        cik["geriIsik"] = kutu_(o["geri_isik"])
        cik["geriYazi"] = kutu_(o["geri_yazi"])
    return cik


def _ustk_goster(nesneli):
    goster("sahne")
    for o in GRUP.get("ust", ()):
        o.hide_render = not nesneli


USTK_DOLGU = {}


def ustk_ayna(p, t):
    """Duvara paralel (kameraya bakan) yuzeydeki p noktasini kameraya AYNA yonunden goren yer, p'den t metre uzakta. Fircalanmis
    pirincin parlakligi yansimadan gelir (toon pass'te metalin isigi = yansima): isik bu yonde durunca levha parlar."""
    v = Vector((CAMX - p[0], -DIST - p[1], CAMZ - p[2])).normalized()
    return (p[0] - v.x * t, p[1] + v.y * t, p[2] - v.z * t)


def _ustk_bagla(isik):
    """Isik YALNIZ ust kisim nesnelerini aydinlatsin (Cycles isik baglama, Blender 4.0+): duvar ayni kalir, yamanin cevresinde
    isik havuzu / dikdortgen iz olusmaz. -> baglandi mi"""
    try:
        kol = USTK_DOLGU.get("kol")
        if kol is None:
            kol = bpy.data.collections.new("ustk_alici")
            for o in GRUP.get("ust", ()):
                kol.objects.link(o)
            USTK_DOLGU["kol"] = kol
        isik.light_linking.receiver_collection = kol
        return True
    except Exception as e:
        yaz("UYARI ust: isik baglanamadi (Blender 4.0+ gerekir):", isik.name, e)
        return False


def _ustk_dolgu(acik):
    """Levhanin kendi isigi (raftaki kupanin ve kolilerin hep yanan kose spotlari gibi; ust_isik ile ayarlanir): levha en soldaki
    lambanin isik konisinin DISINDA, los duvarda kaliyordu (pirinc donuk bronz, panodaki plaketlerle ayni aileden gorunmuyordu).
    Notr-ilik, yumusak spot; kameranin ayna yonunden (pirinc parlasin), yalniz ust kisim nesnelerine bagli (duvari aydinlatmaz).
    Lambalar sonukken de yanar; oda isigi kapaninca arayuzun karartmasi levhayi da karartir. Baglanamazsa hic yakilmaz."""
    if "isik" not in USTK_DOLGU:
        USTK_DOLGU["isik"] = None
        guc = 420.0 * float(AYAR["ust_isik"])
        if guc > 0.0 and GRUP.get("ust"):
            o = ustk_olcu()
            k, g = o["kaide"], o["geri"]
            c = ((k[0] + k[2]) / 2, k[4] - 0.02, (g[1] + k[3]) / 2)
            yer = ustk_ayna(c, 2.2)
            yer = (yer[0], yer[1], min(yer[2], TAVAN - 0.30))      # yumusak isik kuresi tavanin icine girmesin
            s = spot("ustk_dolgu", guc, yer, c, 30.0, 0.6, (1.0, 0.97, 0.92), 0.25)
            if _ustk_bagla(s):
                USTK_DOLGU["isik"] = s
            else:
                s.hide_render = True
    if USTK_DOLGU["isik"] is not None:
        USTK_DOLGU["isik"].hide_render = not acik
    # metal dolgusu (u384): YALNIZ metal parcalara bagli (madalya, cercevenin altin boncugu, muhurun folyosu). u382'de pirinc los
    # duvarda donuk bronz kalmisti: toon pass'te metalin isigi yansimadan gelir; kameranin ayna yonunden vuran bu spot madalyayi
    # panodaki (lambanin altindaki) madalyanin altinina yaklastirir. Kagidi ve kumasi aydinlatmaz (onlar oldugu gibi iyi).
    if "metal" not in USTK_DOLGU:
        USTK_DOLGU["metal"] = None
        guc = 160.0 * float(AYAR["ust_metal_isik"])
        if guc > 0.0 and USTK_METAL:
            if USTK_CIKIS_VAR:            # madalya yok: metal yalniz belgede (cercevenin boncugu, muhurun folyosu)
                kb = ustk_olcu()["kaide"]
                c = ((kb[0] + kb[2]) / 2, USTK_BASLIK_Y, (kb[1] + kb[3]) / 2)
            else:
                gm = ustk_olcu()["geri_m"]
                c = (gm[0], USTK_GERI_Y, gm[1] + 0.06)
            s = spot("ustk_metal_dolgu", guc, ustk_ayna(c, 1.2), c, 46.0, 0.7, (1.0, 0.96, 0.88), 0.18)
            try:
                kol = bpy.data.collections.new("ustk_metal_alici")
                for mo in USTK_METAL:
                    kol.objects.link(mo)
                s.light_linking.receiver_collection = kol
                USTK_DOLGU["metal"] = s
            except Exception as e:
                yaz("UYARI ust: metal dolgusu baglanamadi (Blender 4.0+ gerekir), yakilmadi:", e)
                s.hide_render = True
    if USTK_DOLGU["metal"] is not None:
        USTK_DOLGU["metal"].hide_render = not acik


def _ustk_spotlar(acik):
    """Ustune gelince yanan parlaklik: (madalyada) Geri nesnesine ve "?" etiketine birer dar, ilik spot (yalniz ust_parlak.png ciziminde);
    kameranin ayna yonunden, yalniz ust kisim nesnelerine bagli (duvara isik havuzu dusmez: "?" cevresinde dikdortgen iz kalmaz)."""
    if not USTK_SPOT:
        o = ustk_olcu()
        guc = float(AYAR["ust_parlak"])
        if not USTK_CIKIS_VAR:            # acil cikis tabelasina spot vurmaz: ustune gelince kendi isigi artar ('parlak' yuz + hale)
            g = o["geri"]
            gm = o["geri_m"]
            gc = (gm[0], g[4], gm[1])
            USTK_SPOT["geri"] = spot("ustk_spot_geri", guc * 2.0, ustk_ayna(gc, 1.0), gc, 16.0, 0.5, (1.0, 0.92, 0.78), 0.06)
        e = ustk_etiket_kutu(o)
        ec = ((e[0] + e[2]) / 2, e[4], (e[1] + e[3]) / 2)
        USTK_SPOT["soru"] = spot("ustk_spot_soru", guc, ustk_ayna(ec, 1.0), ec, 13.0, 0.5, (1.0, 0.92, 0.78), 0.03)
        for s in USTK_SPOT.values():
            _ustk_bagla(s)
    for s in USTK_SPOT.values():
        s.hide_render = not acik


USTK_HALE = {}


def _ustk_cikis_hal(hal):
    """Acil cikis tabelasinin gorunen yuzu ('yanik' / 'parlak' / 'sonuk'; None: nesneler gizli) ve duvardaki yesil halesi.
    Hale: kasanin on yuzunun hemen onunde, DUVARA bakan, kasadan biraz buyuk yesil alan isigi; yalniz duvara ve odaya bagli
    (ust kisim nesnelerini boyamaz), golgesini herkes dusurur: kasa ortayi kapatir, isik yalniz kenarlardan duvara sizar.
    'sonuk'ta yok, 'parlak'ta cikis_parlak kat."""
    if not USTK_CIKIS:
        return
    for k, yuz in USTK_CIKIS.items():
        yuz.hide_render = (k != hal)
    if "isik" not in USTK_HALE:
        USTK_HALE["isik"] = None
        guc = 0.25 * float(AYAR["cikis_hale"])      # W; kucuk ve duvara 6 cm: yalniz kasanin cevresinde hafif hale
        if guc > 0.0:
            g = ustk_olcu()["geri"]
            w, h = g[2] - g[0], g[3] - g[1]
            c = ((g[0] + g[2]) / 2, g[4] - 0.012, (g[1] + g[3]) / 2)
            s = alan("ustk_cikis_hale", guc, w + 0.10, c, (c[0], DUVAR_Y, c[2] + 0.001), (0.20, 1.0, 0.52), h + 0.10)
            s.rotation_euler = (math.pi / 2.0, 0.0, 0.0)      # -Z ekseni duvara (+Y); eni x'te, boyu z'de (yone tam +Y'de belirsiz)
            try:
                kol = bpy.data.collections.new("ustk_hale_alici")
                for do in DUVAR_NESNE:
                    kol.objects.link(do)
                s.light_linking.receiver_collection = kol
                USTK_HALE["isik"] = s
                USTK_HALE["guc"] = guc
            except Exception as e:
                yaz("UYARI ust: tabelanin halesi baglanamadi (Blender 4.0+ gerekir), yakilmadi:", e)
            s.hide_render = True
    s = USTK_HALE["isik"]
    if s is not None:
        s.hide_render = hal not in ("yanik", "parlak")
        s.data.energy = USTK_HALE["guc"] * (float(AYAR["cikis_parlak"]) if hal == "parlak" else 1.0)


def _ustk_ciz(yol, kutu_px, nesneli, yanan, parlak=False, cikis="yanik"):
    """Yama dikdortgenini o kosulda cizer (opak kirpinti) ve dizisini dondurur (h, w, 3; satirlar alttan yukari).
    cikis: acil cikis tabelasinin hali ('yanik' / 'parlak' / 'sonuk'; nesnesiz cizimde yok sayilir)."""
    _ustk_goster(nesneli)
    lamba_yak(yanan)
    _ustk_dolgu(nesneli)
    _ustk_spotlar(parlak)
    _ustk_cikis_hal(cikis if nesneli else None)
    _kirpinti_ayarla(kutu_px, AYAR["ornek_ust"])
    r.filepath = yol
    try:
        if TOON:
            toon_yama_ciz(yol, kutu_px, nesneli)       # nesneli: geometri degisti, renk butun kirpintida alinir
        else:
            bpy.ops.render.render(write_still=True)
    finally:
        _ustk_spotlar(False)
        _ustk_dolgu(False)
        _ustk_cikis_hal(None)
        r.use_border = False
        for o in GRUP.get("ust", ()):
            o.hide_render = True
    return _oku(yol)[:, :, :3].copy()


def _ustk_kaydir_en(m, n, np, buyut=True):
    """Ikili maskeyi n piksel genisletir (buyut) ya da daraltir: kaydirilmis kopyalarin en buyugu / en kucugu."""
    h, w = m.shape
    dolgu = 0.0 if buyut else 1.0
    p = np.full((h + 2 * n, w + 2 * n), dolgu, dtype=np.float32)
    p[n:n + h, n:n + w] = m
    out = m.copy()
    for dy in range(-n, n + 1):
        for dx in range(-n, n + 1):
            if dx * dx + dy * dy > n * n + 1:
                continue
            k = p[n + dy:n + dy + h, n + dx:n + dx + w]
            out = np.maximum(out, k) if buyut else np.minimum(out, k)
    return out


def _ustk_kutu_ort(m, n, np):
    """Kutu bulanikligi (yaricap n; kenarda kenar degeri tekrarlanir)."""
    h, w = m.shape
    p = np.pad(m.astype(np.float64), n, mode='edge')
    c = np.cumsum(np.cumsum(p, axis=0), axis=1)
    c = np.pad(c, ((1, 0), (1, 0)), mode='constant')
    k = 2 * n + 1
    return ((c[k:k + h, k:k + w] - c[0:h, k:k + w] - c[k:k + h, 0:w] + c[0:h, 0:w]) / float(k * k)).astype(np.float32)


def ustk_maske(ciftler, esik, np):
    """Nesnelerin ve golgelerinin maskesi: (nesneli, nesnesiz) cizim ciftlerinin farki esigi gectigi yer (ciftlerin birlesimi),
    tek tuk gurultu benekleri atilir (1 px daralt-genislet), 3 px genisletilir, kenari 2 px yumusatilir. Nesnenin ustu tam opak."""
    m = None
    for a, b in ciftler:
        d = (np.abs(a - b).max(axis=2) > esik).astype(np.float32)
        m = d if m is None else np.maximum(m, d)
    m = _ustk_kaydir_en(_ustk_kaydir_en(m, 1, np, False), 1, np, True)
    m = _ustk_kaydir_en(m, 3, np, True)
    return np.clip(_ustk_kutu_ort(m, 2, np), 0.0, 1.0)


def ustk_kenar(h, w, yum, np):
    """Dikdortgenin kenarina dogru sonen carpan (yama kenarinda kesin 0)."""
    ix = np.arange(w, dtype=np.float32)
    iy = np.arange(h, dtype=np.float32)
    k = np.clip(np.minimum(np.minimum(ix, ix[::-1])[None, :], np.minimum(iy, iy[::-1])[:, None]) / float(max(1, yum)), 0.0, 1.0)
    return k * k * (3.0 - 2.0 * k)


def ustk_fark_katmani(yanan, tb, esik, np):
    """isik_katmani_yaz'in hesabi, tabani verilmis haliyle: tb'nin ustune konunca (alfa ile) 'yanan'i veren en saydam katman
    -> (h, w, 4). esik: bundan kucuk fark atilir."""
    fark = yanan - tb
    gerek = np.where(fark > 0.0, fark / np.maximum(1.0 - tb, 1e-3), -fark / np.maximum(tb, 0.03)).max(axis=2)
    if esik > 0.0:
        gerek = np.where(gerek > esik, gerek, 0.0) * np.clip((gerek - esik) / esik, 0.0, 1.0)
    alfa = np.clip(gerek * 1.5, 0.0, 1.0)
    alfa = np.ceil(alfa * 255.0 - 1e-4) / 255.0
    guvenli = np.maximum(alfa, 1.0 / 255.0)[:, :, None]
    cik = np.empty(yanan.shape[:2] + (4,), dtype=np.float32)
    cik[:, :, :3] = np.clip(tb + fark / guvenli, 0.0, 1.0)
    cik[:, :, 3] = alfa
    return cik


def render_ust():
    """ust.png, ust_isik.png, ust_parlak.png, ust_sonuk.png (bkz. "ust kisim" bolumu). sahne.png'ye dokunmaz; diskteki sahne.png
    guncel olmali."""
    import numpy as np
    import tempfile
    if not GRUP.get("ust"):
        yaz("ust kisim atlandi (nesneler kurulamadi)")
        return
    kutu_px = ustk_kutusu()
    x0, y0, x1, y1 = kutu_px
    if x1 - x0 < 16 or y1 - y0 < 16:
        yaz("ust kisim atlandi (sahnenin disinda)")
        return
    gecici = os.path.join(tempfile.gettempdir(), "kurye_odul_ust_%s.png" % ("toon" if TOON else "klasik"))
    y_ust, y_isik, y_parlak, y_sonuk = (os.path.join(CIKTI, d) for d in ("ust.png", "ust_isik.png", "ust_parlak.png", "ust_sonuk.png"))
    try:
        a0 = _ustk_ciz(y_ust, kutu_px, True, set())
        taban = taban_oku()
        if taban is not None:
            b0 = taban[SY - y1:SY - y0, x0:x1, :3].astype(np.float32)
        else:
            yaz("ust: sahne.png yok, nesnesiz taban ayrica ciziliyor")
            b0 = _ustk_ciz(gecici, kutu_px, False, set())
        lamba = ustk_lamba()
        a1 = b1 = None
        if lamba is not None:
            a1 = _ustk_ciz(y_isik, kutu_px, True, {lamba})
            b1 = _ustk_ciz(gecici, kutu_px, False, {lamba})
        ap = _ustk_ciz(y_parlak, kutu_px, True, set(), True, "parlak")
        asn = _ustk_ciz(y_sonuk, kutu_px, True, set(), False, "sonuk") if USTK_CIKIS else None
        diziler = [d for d in (a0, b0, a1, b1, ap, asn) if d is not None]
        h, w = min(d.shape[0] for d in diziler), min(d.shape[1] for d in diziler)
        if (h, w) != (y1 - y0, x1 - x0):
            yaz("UYARI: ust yamasinin boyu beklenenden farkli:", w, "x", h, "beklenen", x1 - x0, "x", y1 - y0)
        a0, b0, ap = a0[:h, :w], b0[:h, :w], ap[:h, :w]
        ciftler = [(a0, b0)]
        if a1 is not None:
            a1, b1 = a1[:h, :w], b1[:h, :w]
            ciftler.append((a1, b1))
        esik = float(AYAR["ust_esik"])
        alfa = ustk_maske(ciftler, esik, np) * ustk_kenar(h, w, 3, np)
        yaz("  ust maskesi: kapsama %.0f%%, kenarda en buyuk alfa %.2f" % (
            100.0 * float((alfa > 0.5).mean()), float(max(alfa[0].max(), alfa[-1].max(), alfa[:, 0].max(), alfa[:, -1].max()))))
        for dizi, yol in ((a0, y_ust), (a1, y_isik)):
            if dizi is None:
                _eski_sil(os.path.basename(yol))
                continue
            cik = np.empty((h, w, 4), dtype=np.float32)
            cik[:, :, :3] = dizi
            cik[:, :, 3] = alfa
            _yaz_png(cik, yol)
            yaz("yazildi", os.path.basename(yol), "%dx%d" % (w, h))
        cik = ustk_fark_katmani(ap, a0, max(esik * 0.6, 0.008), np)
        cik[:, :, 3] *= alfa          # yalniz nesnelerin (ve golgelerinin) ustunde: duvarda dikdortgen iz kalmaz
        _yaz_png(cik, y_parlak)
        yaz("yazildi ust_parlak.png %dx%d (en buyuk alfa %.2f)" % (w, h, float(cik[:, :, 3].max())))
        if asn is not None:
            # tabelanin isigi kesikken farki (kirpisma): yalniz tabelanin cevresinde (yuz, kasaya ve duvara vuran hale). Pencerenin
            # disindaki kucuk farklar (iki cizim arasindaki gurultu, toon'da kademe sinirinin oynamasi) alinmaz
            asn = asn[:h, :w]
            g = ustk_olcu()["geri"]
            pay = 0.20
            ix0, iy0, ix1, iy1 = _piksel_kutu(g[0] - pay, g[1] - pay, g[2] + pay, g[3] + pay, DUVAR_Y)
            pen = np.zeros((h, w), dtype=np.float32)
            pen[max(0, y1 - iy1):max(0, min(h, y1 - iy0)), max(0, ix0 - x0):max(0, min(w, ix1 - x0))] = 1.0      # satirlar alttan yukari
            pen = _ustk_kutu_ort(pen, max(2, int(round(0.03 * (ix1 - ix0)))), np)
            cik = ustk_fark_katmani(asn, a0, max(esik * 0.6, 0.008), np)
            cik[:, :, 3] *= pen * ustk_kenar(h, w, 3, np)
            _yaz_png(cik, y_sonuk)
            yaz("yazildi ust_sonuk.png %dx%d (en buyuk alfa %.2f)" % (w, h, float(cik[:, :, 3].max())))
        else:
            _eski_sil("ust_sonuk.png")
    finally:
        _ustk_spotlar(False) if USTK_SPOT else None
        for o in GRUP.get("ust", ()):
            o.hide_render = True
        r.use_border = False
        try:
            if os.path.exists(gecici):
                os.remove(gecici)
        except Exception:
            pass


def render_ust_kart():
    """ust_kart.png: iri aciklama etiketi (saydam zemin, golgesiz; sahnenin isiklari, butun lambalar yanarken). Cozunurluk
    sahnenin ust_kart_olcek kati (etiket ekranda iri gosterilir)."""
    if not GRUP.get("ust_kart"):
        yaz("ust_kart atlandi (nesneler kurulamadi)")
        return
    x0, y0, x1, y1 = ustk_kart_kutusu()
    goster("ust_kart")
    lamba_yak(None)
    if KUPA_SERIT is not None:
        KUPA_SERIT.hide_render = True
    olc = float(AYAR["ust_kart_olcek"])
    r.film_transparent = True
    r.image_settings.color_mode = 'RGBA'
    r.resolution_x, r.resolution_y = int(round(SG * olc)), int(round(SY * olc))
    r.use_border = True
    r.use_crop_to_border = True
    r.border_min_x, r.border_max_x = (x0 + 0.01) / SG, (x1 + 0.01) / SG
    r.border_min_y, r.border_max_y = (SY - y1 + 0.01) / SY, (SY - y0 + 0.01) / SY
    sc.cycles.samples = int(AYAR["ornek_odul"])
    r.filepath = os.path.join(CIKTI, "ust_kart.png")
    try:
        if TOON:
            toon_saydam_ciz(r.filepath)
        else:
            bpy.ops.render.render(write_still=True)
    finally:
        r.use_border = False
        r.film_transparent = False
        r.resolution_x, r.resolution_y = SG, SY
    yaz("yazildi ust_kart.png ~%dx%d" % (round((x1 - x0) * olc), round((y1 - y0) * olc)))


def ustk2_duzle(yol, kutu_px):
    """TOON guvencesi: ust_kart2.png'de kagidin DUZ bolgesini (cift cizginin alti; pahin ici; koselerdeki kivrimlar haric)
    baskin kagit rengine (yazi alaninin ortanca rengi) boyar. Bolgede yalniz duz kagit var (baski, kusgozu, sicim ve golgeleri
    disinda): sahnenin isigi kartin ustunde degisip bir kademe siniri yazi alanindan gecerse bant / leke kalmasin. Sinir cift
    cizgiye, paha ve kivrimlara denk gelir (orada ton degisimi dogal durur). Degisen piksel oranini yazar."""
    import numpy as np
    a = _oku(yol)
    if a.ndim != 3 or a.shape[2] < 4:
        return
    h, w = a.shape[0], a.shape[1]
    o = ustk2_olcu()
    x0, z0, x1, z1, y = o["kart"]
    bx0, by0, bx1, by1 = [float(v) for v in kutu_px]
    f = DIST / (DIST + y)
    # piksel merkezi -> dunya (x, z), kartin on yuzunun derinliginde (satirlar alttan yukari)
    u = (bx0 + (np.arange(w, dtype=np.float64) + 0.5) / w * (bx1 - bx0)) / float(SG)
    v = (by0 + (h - 0.5 - np.arange(h, dtype=np.float64)) / h * (by1 - by0)) / float(SY)
    xw = CAMX + ((SOL + u * WM) - CAMX) / f
    zw = CAMZ + ((UST - v * HM) - CAMZ) / f
    XX, ZZ = np.meshgrid(xw, zw)
    pay = USTK2["pah"] + 0.004
    duz = (XX > x0 + pay) & (XX < x1 - pay) & (ZZ > z0 + pay) & (ZZ < o["cizgi"] - 0.0105 - 0.004)
    for ad, yar, _mik in USTK2["kivrim"]:
        mx, mz = ustk2_kivrim_merkez(ad, x0, z0, x1, z1)
        duz &= np.hypot(XX - mx, ZZ - mz) > yar + 0.004
    duz &= a[:, :, 3] > 0.98
    fx0, fz0, fx1, fz1, _y = o["yazi"]
    ic = duz & (XX > fx0) & (XX < fx1) & (ZZ > fz0) & (ZZ < fz1)
    if int(ic.sum()) < 64:
        yaz("UYARI: ust_kart2 duzlenmedi (yazi alani resimde bulunamadi)")
        return
    renk = np.median(a[:, :, :3][ic], axis=0)
    fark = np.abs(a[:, :, :3] - renk[None, None, :]).max(axis=2)
    degisen = float((duz & (fark > 0.02)).sum()) / float(max(1, int(duz.sum())))
    a[:, :, :3][duz] = renk
    _yaz_png(a, yol)
    yaz("ust_kart2: duz bolge kagit rengine duzlendi (%.1f%% piksel farkliydi)" % (100.0 * degisen))


def render_ust_kart2():
    """ust_kart2.png: yeni 3B kraft soru karti (saydam zemin; sahnenin isiklari, render_ust_kart ile ayni kosul). Cozunurluk
    sahnenin ust_kart2_olcek kati. Toon'da ayni akis (toon_saydam_ciz) + duz bolgenin duzlenmesi (ustk2_duzle)."""
    if not GRUP.get("ust_kart2"):
        yaz("ust_kart2 atlandi (nesneler kurulamadi)")
        return
    kutu_px = ustk_kart2_kutusu()
    x0, y0, x1, y1 = kutu_px
    goster("ust_kart2")
    lamba_yak(None)
    if KUPA_SERIT is not None:
        KUPA_SERIT.hide_render = True
    olc = float(AYAR["ust_kart2_olcek"])
    r.film_transparent = True
    r.image_settings.color_mode = 'RGBA'
    r.resolution_x, r.resolution_y = int(round(SG * olc)), int(round(SY * olc))
    r.use_border = True
    r.use_crop_to_border = True
    r.border_min_x, r.border_max_x = (x0 + 0.01) / SG, (x1 + 0.01) / SG
    r.border_min_y, r.border_max_y = (SY - y1 + 0.01) / SY, (SY - y0 + 0.01) / SY
    sc.cycles.samples = int(AYAR["ornek_odul"])
    r.filepath = os.path.join(CIKTI, "ust_kart2.png")
    try:
        if TOON:
            toon_saydam_ciz(r.filepath)
            if float(AYAR.get("ust_kart2_duzle", 1.0)) > 0.0:
                try:
                    ustk2_duzle(r.filepath, kutu_px)
                except Exception as e:
                    yaz("UYARI: ust_kart2 duzlenemedi (render aynen kaldi):", e)
        else:
            bpy.ops.render.render(write_still=True)
    finally:
        r.use_border = False
        r.film_transparent = False
        r.resolution_x, r.resolution_y = SG, SY
    yaz("yazildi ust_kart2.png ~%dx%d" % (round((x1 - x0) * olc), round((y1 - y0) * olc)))


os.makedirs(CIKTI, exist_ok=True)
if not SADECE or SADECE & {"sahne", "canli", "anahtar", "kupa", "fare", "fare_on", "ust", "ust_kart", "ust_kart2", "kedi"}:
    canli_yaz()
if TOON and (not SADECE or SADECE - {"canli", "belgeler", "fare_on"}):
    toon_hazirla()
if istendi("sahne"):
    render_sahne()
if istendi("sahne") or istendi("anahtar"):
    render_anahtar()
if istendi("sahne") or istendi("kupa"):
    render_kupa()
if istendi("fare"):
    render_fare()
if istendi("kedi"):
    render_kedi()
# Isik katmanlari sahne.png'den sonra (onun farki). Tabloda "isik" satiri olan her sayfa icin.
for s_no in sorted(T["isik"]):
    if istendi("isik") or istendi("isik_%d" % s_no):
        render_isik(s_no)
# Ust kisim (onur levhasi, Geri plakasi, "?" etiketi): sahne.png'den sonra (maskesi onun farki); sahneyi degistirmez
if istendi("ust"):
    render_ust()
if istendi("ust") or istendi("ust_kart"):
    render_ust_kart()
if istendi("ust") or istendi("ust_kart2"):
    render_ust_kart2()     # yeni 3B kraft soru karti (eski ust_kart.png yedekte)
# Farenin onundeki esyalarin ortme yamasi: sahne.png ve isik katmanlarindan sonra (onlarin seridi)
if "fare_on" in SADECE or istendi("fare") or istendi("sahne") or istendi("isik"):
    render_fare_on()
for od in T["odul"]:
    if istendi(od["id"]):
        render_kirp("odul_" + od["id"], "odul_%s.png" % od["id"], od["x"], od["y"], od["g"], od["h"])
        render_kirp("bos_" + od["id"], "bos_%s.png" % od["id"], od["x"], od["y"], od["g"], od["h"])
# Belgelerin yazi yerleri: butun belgeler bu calismada (yazisiz) yeniden cizildiyse
_belge_od = [od for od in T["odul"] if od["tur"] == "belge"]
if _belge_od and (all(istendi(od["id"]) for od in _belge_od) or "belgeler" in SADECE):
    belgeler_yaz()
elif _belge_od:
    yaz("belgeler.json yazilmadi (butun belgeler yeniden cizilmedi; elle: KURYE_ODUL_SADECE=belgeler)")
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
