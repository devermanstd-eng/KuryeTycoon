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
  rozet_<kod>_buyuk.png    u214: odak gorunumu (tiklayinca one gelen rozet / nesne, UiRozetPanosu.cs > RkOdakAc) icin ayni
  nesne_<kod>_buyuk.png    kare buyuk_px boyunda; <ad>_parlak.png ayni kare, ikinci sert isikla (Unity ikisini harmanlar).
  yazilar.json             u199: sahnenin ustune bindirilecek yazilarin yeri / boyu / acisi (sahne.png ile birlikte yazilir).
  yazilar.json > ekranlar  arayuzun icini canli doldurdugu dortgenler (ekran_yaz): telefonun kilit ekrani ve parcalari
                           (telefon, tel_tarih, tel_saat, tel_kart0-2), kimlik kartindaki sirket armasi (kimlik_arma);
                           dort kose sahne.png'de 0-1.
  kimlik_ana.png,          yaka kartinin sirket rengine boyanan katmanlari (kimlik_katmanlari): sahne.png'den kesilmis saydam,
  kimlik_ikincil.png       gri tonlu resimler (yalniz boyanacak yerler); yeri yazilar.json > katmanlar. sahne.png ile birlikte yazilir.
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
Yalniz kalem katmani (rozet masasinda tiklaninca yuvarlanan kalem; sahne.png cizilmez): KURYE_ROZET_SADECE=kalem
(asagida "yalniz kalem katmani"; kalem.png, kalem_yok.png, kalem_yer.json).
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

u214 (masa lambasi, ayrinti, odak):
  * Isik: sahne.png artik garajin esit isigiyla degil, tek baskin MASA LAMBASIYLA (AYAR sahne_isik 'lamba'; 'garaj' eskisi):
    kadrajin sol onunde, 80 cm yukarida, sicak (1.0, 0.78, 0.52), abajurlu (7.5 cm agiz: yumusak golge) spot; isik havuzu
    kutunun ortasinda, kenarlara dogru dogal sonum (merkez 1, telefon ~0.8, fatura ~0.5, koseler ~0.3); cok zayif soguk tavan
    dolgusu (golgeler simsiyah degil, mavimsi), gok yalniz kapidan. Golgeler lambadan uzaga, saga yukari (kutunun arkasina):
    lamba solda ortada ya da arkada olsaydi kutunun golgesi faturayi / fisleri kaplardi (kutunun 12.7 cm boyu; elle hesap).
    Kabuk yansimalarda gorunmez (camda / kahvede sutlu bej alan kalkti).
  * Masa: cilada seyrek uzun cizikler ve vuruklar (masa_ahsap), eski fincan izi; yapiskan not (el yazisi karalama) ve
    ustunde tukenmez, sarj kablosu, anahtarlik, kurye kimligi ve boyun askisi, lastik bant, faturada atac, tek jeton,
    kirintilar. Esyalar katli: arayuz yazilari ustune esya binen yerde cizilmez (ortucu(), yazilari_kaydet). Kisa fis kalkti
    (telefonun fisi ve kablosu ayni yere dusuyordu).
  * Telefon: grafit saten govde, yuvarlak yan, ince cerceve, net koyu cam (capraz sutlu katman yok), USB-C, temas golgesi.
  * Fisler: enine hafif cukur, iri ve koyu yazi, kat araligi 6 (kenarlar ustteki fisin icinden cikmaz), sumene / kutuya girmez.
  * Rozetler bastan (pin_govde, kloazone, mine_gilyos) ve marka gelistirmeleri bastan (ns_*: tornalanmis / dikisli / fermuarli
    ayrintili modeller); her biri icin odak gorunumunun buyuk ve parlak kareleri.

Detay turu (beyazlik, yaka karti, cilekli aski, kalem, kilit ekrani):
  * Beyazlik: sahne soluk / sutluydu. Kadifenin sheen'i kisildi ve tonu kirmiziya cekildi (AYAR kadife_sheen, kadife_yatik),
    AgX'e kontrast gorunumu eklendi (sahne_look; pozlama 0.35 -> 0.42: karanlik kalmasin), soguk dolgular kisildi (lamba_ortam,
    lamba_kutu_dolgu), masa cilasindaki beyaz cizikler yumusadi (masa_cizik). Ayrinti AYAR'daki "Beyazlik" notunda.
  * Yaka karti (ms_kimlik): seffaf PVC kilif (kaynak dikisi, aski yarigi, hafif yansima), yeni baski (marka bandi, kurye
    avatari, QR, temas cipi, hologram seridi ve muhru, unvan / sirket / numara / gecerlilik), tel halka + karabina + kiskac.
    Sirket adinin onundeki kare arayuzde oyuncunun sirket rengine boyanir (yazilar.json > ekranlar > kimlik_renk).
  * Aski (aski_ciz): acik pembe dokuma zeminde kucuk, sik, cesitli acilarda kirmizi cilekler (yesil canak ve sap), kenar
    orgusu ve kesik dikis; kivrimi eskisi gibi.
  * Kalem: tukenmez notun kivrik kenarinin icinden geciyordu; kagit kalemin altinda duzlesir (NOT_BASKI), kalem kagidin ustunde.
  * Telefon: rozet masasinda kilit ekrani (ms_telefon > kilit_ekrani). Render'da yazi yok; ekranin ve parcalarinin dort kosesi
    yazilar.json > ekranlar'a yazilir (ekran_yaz), arayuz gercek saati, tarihi ve bildirimleri perspektifli bindirir
    (UiRozetPanosu.cs > RkKilitKur). Kurulum garajindaki telefon (kurulum_sahne.py ayni fonksiyonu cagirir) haritali kalir.

Yakin cekim turu (rozetler ve marka gelistirmeleri; odak gorunumunde ~1000 px): ic ice gecen parcalar ayrildi, ayrinti artti.
  * Rozetler: erken kus (katmanlar derinlikte ayri, egri tepeler, marti siluetleri, duzgun isinlar), kart ustasi (ince, ust
    uste binen ama birbirine girmeyen uc kart: A maca, K kupa, Q karo; kose harfleri), tefecinin dostu (buzgulu kese, ip,
    kumas kivrimlari, para isareti, tirtilli para kulesi), hizli ogrenen (kavisli acik kitap, sayfa blogu, ince yazi satirlari),
    altin dokunus (duzgun kurdele ve fiyonk), saglam temel (mala tek eksende), sansli zar (yonca kenar bandindan iceri).
    Yeni yardimcilar: yumusak, emaye, klz, tel, rozet_yazi.
  * Gelistirmeler: sermaye (bes para kulesi, uc kalin bantli banknot destesi, cuval kese; para_kulesi, banknot_destesi,
    buzgulu), taninmis marka (hunideki "pati" etiket kalkti; tetik korkulugu, parmak kabartmalari, kayis halkasi, mikrofon
    izgarasi), pazarlik gucu (tokmak takoza oturur, sap masaya dayanir; torna_ahsap), deneyimli yonetim (dort kutu isaretli,
    cizgili kagit, el yazisi, imza, muhur; kalem tam oranli ve panonun disinda).

Sirket renkli yaka karti ve erken kus duzeltmesi:
  * Yaka karti artik "Order Please" turuncusu degil, OYUNCUNUN SIRKETININ renklerinde: marka bandi, kuryenin montu, ayrinti
    cizgisi ve kilifin kenar seridi ana renk; bandin altindaki cizgi ve vesikaligin fonu ikinci renk; bantta sirketin armasi ve
    adi. Render'da bu yerler notr gri (boyanir()); sahne.png'den sonra maskeleri cizilir (kimlik_maske_ciz: tek cizim, ana
    kirmizi / ikinci yesil, gerisi holdout) ve sahnenin o pikselleri saydam katmanlara kesilir (kimlik_katmanlari). Arayuz
    katmani sirket rengiyle carpar: isik, golge, kilifin yansimasi render'dan kalir. kurulum_sahne.py'deki katmanlarla ayni
    yontem. Ayar: ornek_maske, katman_kazanc.
  * Erken kus rozeti: gunesin ortasindaki ince koyu cizgi (kesik yarim diskin dar koselerinde kendini kesen ic cokgen) gitti;
    gunes tam, tek parca disk, tepeler iki ucu sivri temiz bicimler (mercek, mercek_ic, klz2). Ayrinti rz_erken_kus'ta.

TOON DENEMESI: KURYE_ROZET_STIL=toon (Unity: Kurye Tycoon > Blender > Rozet kutusunu uret (toon deneme)). Ayni kutu, masa, rozetler
ve gelistirmeler duz renkli, sert kademeli isikla cizilir ve AYRI klasore yazilir (Resources/UI/RozetKutusuToon/; dosya adlari
ayni, yerlesim.json'un kopyasiyla); buradaki dosyalara dokunmaz. Ayari ~/FoxCourier/hud_icons_final/rozet_kutusu_toon/cfg.json
(once orijinal rozet_kutusu/cfg.json, sonra bu; AYAR + AYAR_TOON anahtarlari). KURYE_HUD_SADECE toon'da da gecerli. Ayrinti: "toon stili" bolumu.

Masa esyalari (ayni surum): kahve gercekci (ms_kupa: menisklu, cok koyu yuzey; kenarda duzensiz krema ve mikro kabarciklar;
sirli seramik, dudakta sir incelmesi ve damla izi); telefonda kurye navigasyon haritasi (ms_telefon: koyu sehir haritasi, rota,
kurye noktasi, varis ignesi, alt kart); siparis fisleri dort tane, dagilmis (fis_ciz, masa_ciz).
"""
import os, random, re, shutil

_kok = os.environ.get("KURYE_TYCOON_KOK", "")
_hud = os.path.join(_kok, "Tools", "Blender", "hud_simgeler.py") if _kok else "hud_simgeler.py"
HUD_SIMGE_KUTUPHANE = True
exec(open(_hud, encoding="utf-8").read())
# Stil (toon deneme): KURYE_ROZET_STIL=toon -> ayni kutu, masa, rozetler ve gelistirmelerin duz renkli, sert kademeli ikinci hali AYRI
# klasore yazilir (Resources/UI/RozetKutusuToon/; dosya adlari ayni). Ayarli degilse hicbir sey degismez (ayni klasor, ayni
# malzemeler, ayni cizim). yerlesim.json hep orijinal klasorden OKUNUR (tek kaynak). Ayrinti: asagida "toon stili" bolumu.
TOON = os.environ.get("KURYE_ROZET_STIL", "").strip().lower() == "toon"
OUT_DIR = os.path.join(os.path.expanduser("~"), "FoxCourier", "hud_icons_final", "rozet_kutusu_toon" if TOON else "rozet_kutusu")
CIKTI = os.path.join(_kok, "Resources", "UI", "RozetKutusuToon" if TOON else "RozetKutusu") if _kok else OUT_DIR
YERLESIM_YOLU = os.path.join(_kok, "Resources", "UI", "RozetKutusu", "yerlesim.json") if _kok else "yerlesim.json"

# u214: simge_px 192 -> 256 (yuvadaki kucuk resimler; 1440p'de yuva ~170 px)
AYAR = dict(ornek_kutu=160, ornek_sahne=192, ornek_simge=96, simge_px=256, kutu_isik=1.0, lamba_isik=1.0, simge_isik=1.0,
            pozlama=0.2, sahne_pozlama=0.42, png_sikistirma=100,   # sahne_pozlama: garajda 0.35; burada kontrastli gorunumle 0.42 (asagida "beyazlik")
            lens=50.0, sahne=6.0,
            # u196: ekran_isik telefon ekraninin parlakligi; cam_parlama ekrandaki capraz cam yansimasi (0: yok); esya_isik
            # sag alttaki esyalarin dolgu isigi (0: yok); isik_bagla kutunun dolgu isiklari yalniz kutuyu aydinlatsin (4.0+)
            ekran_isik=0.85, cam_parlama=0.0,   # u212: 1.0 -> 0.3; u214: 0 (sutlu serit "cam" gibi degil, lekeydi; cam artik gercek yansima)
            esya_isik=1.0, isik_bagla=True,
            temas_golgesi=1.0,
            # sahne.png'nin isigi garajin isigi (dosya basi "Garajin isigi"). Degerler kurulum_sahne.py > AYAR ile AYNI
            # tutulur (orada degisirse burada da degistir): gunes (W/m2), gok (dunya), kapi / ampul / masa lambasi / dolgu
            # (W, garaj olcusunde; buradaki birime oda_isiklari cevirir). 0: o isik yok.
            oda_gunes=6.0, oda_gok=0.6, oda_kapi=60.0, oda_ampul=40.0, oda_masa_lambasi=5.0, oda_dolgu=25.0,
            # sahne_gorunum: sahne.png'nin gorunum donusumu (garajla ayni: AgX; yoksa Filmic, Standard). kutu_dolgu_sahne:
            # kutunun kendi dolgu isiklarinin (cekmece, dolgu, ust) sahne.png'deki carpani (kutu.png'de 1)
            sahne_gorunum='AgX', kutu_dolgu_sahne=0.5,
            # Beyazlik (sahne soluk / sutlu duruyordu): AgX parlak, doygun renkleri beyaza cekiyor, kadifenin sheen'i (agirlik 1,
            # pembe-beyaz ton) lambanin egik isiginda butun kadifeyi pembe bir pusla ortuyordu, soguk dolgular (tavan, kutunun
            # kendi dolgusu) ustune mavi-beyaz bir perde ekliyordu, masanin cilasindaki cizikler de beyaz cizgiler gibi parliyordu.
            # sahne_look: AgX'in kontrast gorunumu (orta gri ayni kalir; golgeler derin, renkler doygun; '' ya da 'None': yok).
            # kadife_sheen / kadife_yatik: kadifenin lif parlamasi ve yatik acidaki acilmasi (eskisi 1.0 / 0.55).
            # masa_cizik: masa cilasindaki cizik / vuruklarin gucu (1: eskisi; yalniz bu sahnede, kurulum masasi ayni kalir).
            sahne_look='AgX - Medium High Contrast', kadife_sheen=0.45, kadife_yatik=0.35, masa_cizik=0.5,
            # kilif_parlama: kimlik kartinin PVC kilifindaki capraz, yumusak yansima seridinin gucu (0: yok)
            kilif_parlama=0.9,
            # kimlik_portre: yaka kartindaki vesikalik. 'ozgun': oyunun kendi kurye karakteri (kimlik_portre_sekilleri: daginik,
            # yukari taranmis koyu kahve sac, solgun ten, acik montun altinda antrasit tisort, ciddi ve sakin bakis; hicbir gercek
            # kisiye ya da baska bir yapimin karakterine benzetilmedi). 'eski': onceki sapkali, yuzsuz vesikalik (yedekte durur;
            # cfg.json'da "kimlik_portre": "eski" ile geri gelir).
            kimlik_portre='ozgun',
            # yaka kartinin sirket rengi katmanlari (kimlik_katmanlari): ornek_maske maske ciziminin ornek sayisi (isik yok: hizli),
            # katman_kazanc katmanin parlakligi en cok bu kadar yukseltilir (carpilan sirket rengi canli kalsin)
            ornek_maske=32, katman_kazanc=1.6,
            # u206: kutu_tema kutunun renk temasi (TEMALAR; KURYE_KUTU_TEMA ortam degiskeni de olur). onizleme: butun temalari
            # kucuk ve dusuk ornekle cizer (KURYE_KUTU_ONIZLEME=1), oyunun dosyalarina dokunmaz
            kutu_tema='klasik', onizleme=False, onizleme_ornek=40, onizleme_en=960,   # u203: kutunun sumendeki yumusak temas golgesi (0: yok)
            # u214: sahne.png'nin isigi. 'lamba': kadrajin sol onunde (resmin sol alt kosesinin disinda), masadan lamba_yukseklik
            # (m) yukarida sicak masa lambasi; isik havuzu kutunun ortasinda, kenarlara dogru dogal sonumle kararir, golgeler
            # saga / yukari (kutunun arkasina) duser: sag ve sol sutundaki kagitlar golgede kalmaz. 'garaj': eski garaj isiklari
            # (oda_*). lamba_uv / lamba_hedef: sahne.png'de 0-1 (lamba kadraj disinda: v > 1 resmin altinda). lamba_aydinlik: hedefteki
            # aydinlik (gunes birimi, W/m2; garajin gunesi masaya ~2.5 dusuruyordu). lamba_cap: abajur agzinin yaricapi (m; golge
            # yumusakligi). lamba_ortam: tavandan cok yumusak, soguk dolgu (golgeler simsiyah olmasin; ayni birim). lamba_gok: kapidan
            # giren gok. lamba_kutu_dolgu: kutunun kendi (yalniz kutuya bagli) dolgu isiklarinin carpani.
            sahne_isik='lamba', lamba_uv=(0.15, 1.05), lamba_yukseklik=0.80, lamba_hedef=(0.43, 0.45), lamba_koni=62.0,
            lamba_yumusak=1.0, lamba_cap=0.075, lamba_aydinlik=4.0, lamba_renk=(1.0, 0.78, 0.52), lamba_ortam=0.36,
            lamba_ortam_renk=(0.82, 0.87, 1.0), lamba_gok=0.10, lamba_kutu_dolgu=0.26,   # beyazlik: ortam 0.45 -> 0.36 ve daha az mavi, kutu dolgusu 0.35 -> 0.26
            # u214: rozet / marka gelistirmesi odak gorunumu (UiRozetPanosu.cs > RkOdakAc): her biri icin ayrica buyuk_px karelik
            # yakin cekim (<ad>_buyuk.png) ve ayni karede parlama isigi gezinmis hali (<ad>_parlak.png; odak_parlak False: yok).
            buyuk_px=640, ornek_buyuk=128, ornek_parlak=64, odak_parlak=True)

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
    if TOON:
        # toon: once orijinal uretimin ayari (sahne boyu, tema, pozlama ... ayni kalsin), sonra toon'un kendi cfg.json'u
        op = os.path.join(os.path.dirname(OUT_DIR), "rozet_kutusu", "cfg.json")
        if os.path.exists(op):
            with open(op, encoding="utf-8") as fh:
                AYAR.update({k: v for k, v in json.load(fh).items() if not str(k).startswith("toon_")})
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
    sheen, yatik_k = float(AYAR.get('kadife_sheen', 1.0)), float(AYAR.get('kadife_yatik', 0.55))
    k = ('kadife', renk, puruz, sheen, yatik_k)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Rk_kadife", renk)
    b.inputs["Roughness"].default_value = puruz
    set_in(b, ("Specular IOR Level", "Specular"), 0.12)
    # Beyazlik: sheen agirligi 1.0 ve pembe-beyaz tonuyla (1, 0.70, 0.74) masa lambasinin egik isiginda kadifenin kendi
    # renginden cok daha parlak, soluk pembe bir katman veriyordu (sarap kirmizisi kadife somon pembesi gorunuyordu). Agirlik
    # AYAR kadife_sheen (0.45), ton kadifenin kendi kirmizisina yakin: lif parlamasi kalir, renk doygun kalir.
    set_in(b, ("Sheen Weight", "Sheen"), sheen)
    set_in(b, ("Sheen Roughness",), 0.40)
    # 4.x'te renk; 3.x'te sayi (set_in hatayi yutar). Baska renklerde kendi acik tonu
    if col[0] >= col[1] and col[0] >= col[2]:
        set_in(b, ("Sheen Tint",), (1.0, 0.44, 0.48, 1.0))
    else:
        en_ = max(col) or 1.0
        set_in(b, ("Sheen Tint",), (min(1.0, 0.45 + 0.55 * col[0] / en_), min(1.0, 0.45 + 0.55 * col[1] / en_), min(1.0, 0.45 + 0.55 * col[2] / en_), 1.0))
    try:
        v = _koord(nt, (1.0, 1.0, 1.0))
        ezik = _aralik(nt, _gurultu(nt, v, 2.6, 5.0, 0.62, 0.6), 0.3, 0.7, 0.0, 1.0)
        renk_s = _karistir(nt, ezik, _ton(col, 0.72), _ton(col, 1.12))
        lw = _d(nt, "ShaderNodeLayerWeight", {"Blend": 0.45})
        yatik = _islem(nt, 'MULTIPLY', lw.outputs["Facing"], yatik_k)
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
# u214: rozetler bastan. Gercek emaye madalyon gibi: dokme / basma metal govde (arkada plaka), yuvarlak profilli, iki kademeli
# parlak cerceve; cercevenin icinde ikinci renk emaye kenar bandi ve uzerinde boncuk dizisi (milled), ince kabarik ic halka;
# zemin gilyoslu (motorla oyulmus metal) USTUNE dokulmus saydam emaye (mine_gilyos: oluklar emayenin altinda kalir, yuzey cam
# gibi duz ve parlak); simge KLOAZONE: kabarik cilali metal cizgiler (cizgi kalinligi esit: iceri()) ve aralarina dokulmus sert
# emaye (mine). Metalde kenar asinmasi (Pointiness), emaye kaplamasinda mikro cizik. Her rozetin kendi bicimi, renkleri ve
# zemin deseni var. Derinlik (on -Y): cerceve onu y -0.12, emaye zemin -0.05, simge metali -0.10 .. -0.17.
ALTIN_P = lambda: metal('#F0C25A', 0.13, 'Y', 0.7)       # cilali altin (kabartma cizgiler, cerceve)


def mine_gilyos(renk, desen='gunes', puruz=0.06):
    """u214: gilyoslu (guilloche) metal zemin ustune dokulmus saydam emaye. Yuz XZ duzleminde (nesne koordinati), merkez 0.
    desen: 'gunes' (36 isin), 'halka' (es merkezli halkalar), 'dalga' (sarmal). Oluklar renkte (emaye olukta koyu, sirtta acik
    ve isiltili) ve yalniz alttaki metalin normalinde: kaplama (emaye yuzeyi) duz kalir, cam gibi yansitir. Ortada hafif acik
    ton (emaye ince), kenara dogru koyu; kaplamada cok ince kullanim cizikleri."""
    k = ('mine_gilyos', renk, desen, puruz)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Rk_mine_gilyos", renk)
    b.inputs["Roughness"].default_value = puruz
    set_in(b, ("Metallic",), 0.35)
    set_in(b, ("Specular IOR Level", "Specular"), 0.6)
    set_in(b, ("Coat Weight", "Clearcoat"), 1.0)
    set_in(b, ("Coat Roughness", "Clearcoat Roughness"), 0.02)
    set_in(b, ("Coat IOR",), 1.52)
    try:
        tc = _d(nt, "ShaderNodeTexCoord")
        ay = _d(nt, "ShaderNodeSeparateXYZ")
        _bag(nt, tc.outputs["Object"], ay.inputs["Vector"])
        xs, zs = ay.outputs["X"], ay.outputs["Z"]
        r = _islem(nt, 'SQRT', _islem(nt, 'ADD', _islem(nt, 'MULTIPLY', xs, xs), _islem(nt, 'MULTIPLY', zs, zs)))
        aci = _islem(nt, 'ARCTAN2', zs, xs)
        if desen == 'halka':
            faz = _islem(nt, 'MULTIPLY', r, 95.0)
        elif desen == 'dalga':
            faz = _islem(nt, 'ADD', _islem(nt, 'MULTIPLY', aci, 22.0), _islem(nt, 'MULTIPLY', r, 26.0))
        else:
            faz = _islem(nt, 'MULTIPLY', aci, 36.0)
        oluk = _islem(nt, 'ADD', _islem(nt, 'MULTIPLY', _islem(nt, 'SINE', faz), 0.5), 0.5)
        oluk = _islem(nt, 'POWER', oluk, 1.6)
        renk_s = _karistir(nt, oluk, _ton(col, 0.72), _ton(col, 1.30))
        merkez = _aralik(nt, r, 0.0, 0.85, 0.30, 0.0)
        renk_s = _karistir(nt, merkez, renk_s, _ton(col, 1.45))
        v = _koord(nt, (1.0, 1.0, 1.0), rastgele=False)
        renk_s = _karistir(nt, _aralik(nt, _gurultu(nt, v, 6.0, 3.0, 0.5), 0.3, 0.7, 0.0, 0.25), renk_s, _ton(col, 0.85))
        _bag(nt, renk_s, b.inputs["Base Color"])
        _kabartma(nt, b, oluk, 0.35, 0.01)                          # yalniz alttaki metal (kaplama duz)
        cizik = _aralik(nt, _gurultu(nt, _koord(nt, (1.0, 1.0, 60.0), (0.0, 0.0, 0.6), rastgele=False), 1.0, 1.0, 0.5), 0.70, 0.74, 0.02, 0.10)
        _bsdf_bag(nt, b, cizik, ("Coat Roughness", "Clearcoat Roughness"))
    except Exception as e:
        log("gilyos emaye kurulamadi (duz):", e)
    _MATS[k] = m
    return m


def _alan(pts):
    return 0.5 * sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))


def iceri(pts, w):
    """Kapali cokgeni w kadar iceri kaydirir (kose acisina gore: cizgi kalinligi her yerde ayni). Nokta sayisi ayni kalir
    (ring_prism dis / ic cokgen ister). Sivri koselerde kayma 3w ile sinirli."""
    n = len(pts)
    yon = 1.0 if _alan(pts) > 0 else -1.0
    out = []
    for i in range(n):
        ax, az = pts[i - 1]
        bx, bz = pts[i]
        cx, cz = pts[(i + 1) % n]
        d1x, d1z = bx - ax, bz - az
        d2x, d2z = cx - bx, cz - bz
        l1 = math.hypot(d1x, d1z) or 1e-9
        l2 = math.hypot(d2x, d2z) or 1e-9
        n1 = (-d1z / l1 * yon, d1x / l1 * yon)
        n2 = (-d2z / l2 * yon, d2x / l2 * yon)
        mx, mz = n1[0] + n2[0], n1[1] + n2[1]
        ml = math.hypot(mx, mz)
        if ml < 1e-6:
            mx, mz, ml = n1[0], n1[1], 1.0
        mx, mz = mx / ml, mz / ml
        c = max(mx * n1[0] + mz * n1[1], 1.0 / 3.0)
        out.append((bx + mx * w / c, bz + mz * w / c))
    return out


def cevre_noktalari(pts, adet):
    """Kapali cokgenin cevresinde esit aralikli 'adet' nokta (boncuk dizisi)."""
    n = len(pts)
    uz = [math.hypot(pts[(i + 1) % n][0] - pts[i][0], pts[(i + 1) % n][1] - pts[i][1]) for i in range(n)]
    top = sum(uz)
    out = []
    for k in range(adet):
        s = top * k / adet
        i = 0
        while s > uz[i] and i < n - 1:
            s -= uz[i]
            i += 1
        t = s / (uz[i] or 1e-9)
        a, b = pts[i], pts[(i + 1) % n]
        out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


def tasi(pts, dx=0.0, dz=0.0, aci=0.0, s=1.0):
    """Cokgeni olcekle, (y ekseni cevresinde) dondur, kaydir."""
    out = []
    for x, z in pts:
        x, z = dondur_xz(x * s, z * s, aci)
        out.append((x + dx, z + dz))
    return out


def kloazone(pts, renk, y_on=-0.10, cizgi=0.04, kalin=0.06, puruz=0.10, metal_mat=None, emit=0.0):
    """Kloazone parca: cilali metal cizgi (dis cerceve, esit kalinlikta) ve icine dokulmus sert emaye. Metalin onu y_on'da,
    emaye yuzeyi ondan 0.006 geride (emaye cizginin hemen altinda, parmakla hissedilir)."""
    mm = metal_mat or ALTIN_P()
    ic = iceri(pts, cizgi)
    ring_prism(pts, ic, kalin, mm, loc=(0, y_on + kalin / 2, 0), bevel=min(0.014, cizgi * 0.32), seg=3)
    return prism(ic, kalin * 0.9, mine(renk, puruz, emit), loc=(0, y_on + 0.006 + kalin * 0.45, 0), bevel=0.004, seg=2)


def kabarik(pts, y_on=-0.11, kalin=0.06, mat=None, bevel=0.02):
    """Dolu, kabarik cilali metal parca (akrep, isin, kus): onu y_on'da, arkasi emaye zeminin icine kadar iner (havada durmaz;
    kalin yalniz zeminden uzakta, kadranin ustundeki akrep gibi parcalarda alt sinir)."""
    d = max(kalin, -0.045 - y_on)
    return prism(pts, d, mat or ALTIN_P(), loc=(0, y_on + d / 2, 0), bevel=bevel, seg=3)


def tas(r, renk, x, z, y_on=-0.13):
    """Kabosin tas (yakut, safir, inci): metal tirnakli yuvada parlak yarim kure. y_on: oturdugu yuzeyin onu."""
    torus(r * 1.05, r * 0.28, ALTIN_P(), (x, y_on - r * 0.15, z), axis='Y', seg=32, rseg=10)
    sph(r, mine(renk, 0.03), (x, y_on + r * 0.10, z), scale=(1, 0.62, 1))


def pin_govde(dis, renk, bant='#F1E7D2', desen='gunes', boncuk=True):
    """u214: emaye madalyon govdesi (dis: XZ'de dis bicim, R ~ 1). Arkada metal plaka; yuvarlak profilli, iki kademeli cilali
    cerceve; cerceve ile ic halka arasinda ikinci renk emaye bandi ve uzerinde boncuk dizisi; ince kabarik ic halka; zemin
    gilyoslu saydam emaye (mine_gilyos)."""
    au, auk = ALTIN_P(), ALTIN_K()
    prism(dis, 0.12, auk, loc=(0, 0.07, 0), bevel=0.03, seg=3)                                    # arka plaka
    d1 = olcekle(dis, 0.90)
    ring_prism(dis, d1, 0.20, au, loc=(0, -0.02, 0), bevel=0.06, seg=6)                            # dis cerceve (onu -0.12)
    ring_prism(d1, olcekle(dis, 0.875), 0.16, ALTIN(), loc=(0, -0.01, 0), bevel=0.02, seg=3)       # cercevenin ic pahi
    d2, d3 = olcekle(dis, 0.79), olcekle(dis, 0.75)
    prism(olcekle(dis, 0.88), 0.10, mine(bant, 0.08), loc=(0, 0.003, 0), bevel=0.0)               # kenar bandi (onu -0.047)
    ring_prism(d2, d3, 0.13, au, loc=(0, -0.025, 0), bevel=0.02, seg=3)                            # ic halka (onu -0.09)
    prism(d3, 0.10, mine_gilyos(renk, desen), loc=(0, 0.0, 0), bevel=0.006, seg=2)                # zemin (onu -0.05)
    if boncuk:
        orta = olcekle(dis, 0.835)
        cevre = sum(math.hypot(orta[(i + 1) % len(orta)][0] - orta[i][0], orta[(i + 1) % len(orta)][1] - orta[i][1]) for i in range(len(orta)))
        for x, z in cevre_noktalari(orta, max(24, int(cevre / 0.085))):
            sph(0.021, au, (x, -0.055, z), scale=(1, 0.8, 1))


def yumusak(pts, k=6):
    """Kapali cokgeni Catmull-Rom ile yumusatir (kose noktalarindan gecen kavisli kenar: tepe, bulut, kese). k: ara nokta."""
    return [(p.x, p.z) for p in _catmull([Vector((x, 0.0, z)) for x, z in pts], k, True)]


def emaye(pts, renk, y_on, kalin=0.0, puruz=0.10, bevel=0.005):
    """Metal cizgisiz duz emaye parca (kart simgesi, kurdele): onu y_on'da, arkasi zemine kadar (ya da 'kalin' kadar)."""
    d = kalin if kalin > 0 else max(0.02, -0.045 - y_on)
    return prism(pts, d, mine(renk, puruz), loc=(0, y_on + d / 2, 0), bevel=bevel, seg=2)


def klz(pts, renk, y_on, cizgi=0.03, puruz=0.10, metal_mat=None):
    """kloazone(); kalinligi emaye zemine (y -0.045) kadar: one alinan katman havada durmaz, arkasinda bosluk kalmaz."""
    return kloazone(pts, renk, y_on=y_on, cizgi=cizgi, kalin=max(0.05, -0.045 - y_on), puruz=puruz, metal_mat=metal_mat)


def tel(pts, r, y, mat=None, kapali=False, yumusat=0):
    """Rozet yuzunde (XZ) ince kabarik cizgi: [(x, z), ...] boyunca r yaricapli tel, ekseni y'de (yazi satiri, kumas kivrimi,
    ip). Yuzeyin tam ustune konursa yarisi gomulu, yarisi kabarik durur."""
    return boru_yol([(x, y, z) for x, z in pts], r, mat or ALTIN_P(), kapali=kapali, segs=8, yumusat=yumusat)


def rozet_yazi(metin, boy, mat, x, z, y_on, aci=0.0, kabartma=0.004):
    """Rozet yuzune (XZ, on -Y) kabartma harf / isaret: merkezi (x, z), onu y_on'da, aci dondur_xz ile ayni yonde."""
    t = yazi(metin, boy, mat, 0.0, 0.0, 0.0, 'CENTER', True, kalinlik=kabartma)
    t.location = (x, y_on + kabartma, z)
    t.rotation_euler = (math.pi / 2, aci, 0.0)
    return t


def rz_dakik_odeyici():
    """Dakik odeyici: mavi gunes gilyoslu zemin, krem kadranli altin kronometre (tepede kurma tacı, iki yanda dugme), 12
    kabarik saat cizgisi, 10.10'u gosteren cilali akrep ve yelkovan, ortada yakut gobek."""
    pin_govde(daire(), '#1F5FC8', '#F3E9D6', 'gunes')
    au = ALTIN_P()
    kloazone(daire(0.50, 72), '#F7F0E2', y_on=-0.10, cizgi=0.05, puruz=0.14)
    torus(0.475, 0.012, ALTIN(), (0, -0.098, 0), axis='Y', seg=72, rseg=8)                        # kadranin ic cizgisi
    cyl(0.07, 0.10, au, (0, -0.06, 0.585), bevel=0.02)                                             # kurma tacı (yukari)
    box((0.18, 0.08, 0.07), au, (0, -0.08, 0.665), bevel=0.025)
    for s in (-1, 1):                                                                              # yan dugmeler
        x, z = 0.56 * math.sin(s * 0.75), 0.56 * math.cos(0.75)
        box((0.07, 0.08, 0.12), au, (x, -0.075, z), rot=(0, s * 0.75, 0), bevel=0.02)
    for k in range(12):
        a = 2 * math.pi * k / 12
        uzun = k % 3 == 0
        box((0.035 if uzun else 0.022, 0.03, 0.10 if uzun else 0.06), au, (0.37 * math.sin(a), -0.115, 0.37 * math.cos(a)), rot=(0, a, 0), bevel=0.008)
    akrep = [(-0.035, -0.06), (0.035, -0.06), (0.022, 0.20), (0.0, 0.26), (-0.022, 0.20)]
    yelkovan = [(-0.025, -0.08), (0.025, -0.08), (0.014, 0.34), (0.0, 0.39), (-0.014, 0.34)]
    kabarik(tasi(akrep, aci=-math.radians(55)), y_on=-0.13, kalin=0.03, bevel=0.01)
    kabarik(tasi(yelkovan, aci=math.radians(60)), y_on=-0.135, kalin=0.03, bevel=0.01)
    tas(0.045, '#B3121E', 0.0, 0.0, y_on=-0.15)
    return (0.18, 0, 0)


def _kok_ara(fn, a, b, adim=60):
    """fn'in [a, b] araligindaki isaret degisimi (ikiye bolme). fn(a) ve fn(b) ayni isaretliyse b'ye en yakin degisim aranir
    (adim: tarama sayisi); hic yoksa None."""
    fa, fb = fn(a), fn(b)
    if fa * fb > 0:
        once = b
        for i in range(1, adim + 1):
            x = b + (a - b) * i / adim
            if fn(x) * fb <= 0:
                a, fa = x, fn(x)
                b = once
                break
            once = x
        else:
            return None
    for _ in range(60):
        m = (a + b) / 2
        fm = fn(m)
        if fa * fm <= 0:
            b = m
        else:
            a, fa = m, fm
    return (a + b) / 2


def mercek(ust, altf, x0, x1, n=48):
    """Iki egrinin arasinda kalan, iki ucu SIVRI kapali bolge (tepe, dalga): ust(x) ust kenar, altf(x) alt kenar; uclar
    egrilerin kesistigi yerde ([x0, x1] icinde aranir: ortadan disari). Saat yonunun tersine 2n nokta: alt kenar soldan saga
    (n + 1), ust kenar sagdan sola (n - 1; uc noktalar ortak). Kut uc (dik kenar) yok: 'iceri()' kut uclarda ve ince
    dilimlerde kendini kesen ic cokgen uretiyordu; mercek_ic ile ayni sayida noktali, temiz bir ic cokgen cizilir."""
    xm = (x0 + x1) / 2.0
    fark = lambda x: ust(x) - altf(x)
    xa = _kok_ara(fark, x0, xm)
    xb = _kok_ara(fark, x1, xm)
    xa = x0 if xa is None else xa
    xb = x1 if xb is None else xb
    xs = [xa + (xb - xa) * i / n for i in range(n + 1)]
    alt_k = [(x, altf(x)) for x in xs]
    alt_k[0] = (xa, (ust(xa) + altf(xa)) / 2.0)
    alt_k[-1] = (xb, (ust(xb) + altf(xb)) / 2.0)
    return alt_k + [(x, ust(x)) for x in reversed(xs[1:-1])]


def mercek_ic(ust, altf, x0, x1, w, n=48, alt_ic=None):
    """mercek(ust, altf) bolgesinin w kadar iceri cekilmis hali (kloazone cizgisinin ic kenari; nokta sayisi ayni: 2n). Ust
    kenar egrinin normali boyunca w iner (egim hesaba katilir: cizgi kalinligi her yerde w), alt kenar w cikar; alt_ic verilirse
    alt kenarin ic hali odur (daire yayi: yaricapi w kucuk daire). Uclar iki ic egrinin kesistigi yerde: sivri uc temiz kalir."""
    e = 1e-4
    egim = lambda f, x: (f(x + e) - f(x - e)) / (2 * e)
    u2 = lambda x: ust(x) - w * math.sqrt(1.0 + egim(ust, x) ** 2)
    a2 = alt_ic if alt_ic is not None else (lambda x: altf(x) + w * math.sqrt(1.0 + egim(altf, x) ** 2))
    return mercek(u2, a2, x0, x1, n)


def klz2(dis, ic, renk, y_on, cizgi=0.03, puruz=0.10, metal_mat=None):
    """klz() gibi (cilali metal cizgi + icinde emaye, kalinlik zemine kadar), ama ic cokgen DISARIDAN verilir (dis ile ayni
    sayida nokta, sirayla karsilikli): sivri uclu / ince bicimlerde 'iceri()' yerine bicime ozel hesaplanmis temiz ic kenar."""
    mm = metal_mat or ALTIN_P()
    kalin = max(0.05, -0.045 - y_on)
    ring_prism(dis, ic, kalin, mm, loc=(0, y_on + kalin / 2, 0), bevel=min(0.014, cizgi * 0.32), seg=3)
    return prism(ic, kalin * 0.9, mine(renk, puruz), loc=(0, y_on + 0.006 + kalin * 0.45, 0), bevel=0.004, seg=2)


def rz_erken_kus():
    """Erken kus: turuncu dalgali rozet, gunes isinli gilyos. Katmanlar arkadan one, her biri ayri derinlikte (ust uste
    binen iki parcanin on yuzleri arasinda en az 0.02): dogan gunes (sari emaye, y -0.085) < isinlar (cilali, -0.10; gunesten
    ve tepelerden ayrik, yedi tane, uzun / kisa) < arka tepe (koyu yesil, -0.105) < on tepe (yesil, -0.125); gokte beyaz emaye
    bulut ve uc cilali marti.
    Gunesin ortasindaki ince koyu cizgi (duzeltildi): gunes, alti tepelerin ust cizgisini izleyen KESIK bir yarim diskti;
    kesigin iki ucundaki dar koselerde 'iceri()' kendini kesen bir ic cokgen uretiyordu (iki kosede birer ilmek). Kendini kesen
    cok kenarli emaye yuzu Blender iki ilmegi birlestiren ince, ters donmus ucgenlerle dolduruyor; bu ucgenler gunesin
    ortasindan soldan saga hafif egik, koyu bir cizgi olarak gorunuyordu (tepelerin ustunde kalan kismi). Ayni hata iki tepenin
    kut uclarinda da vardi. Simdi:
      * Gunes TAM, tek parca bir disk (kosesiz, disbukey: ic kenari es merkezli temiz bir daire). Alt yarisi tepelerin
        arkasinda kalir; kesik kenar, kose, dikis yok. Tepelerin govdesi zemine kadar dolu oldugu icin diskin gizli kismi
        tepelerin icinde kalir, hicbir yuzu disari cikmaz.
      * Tepeler iki ucu sivri 'mercek' bicimleri (mercek / mercek_ic / klz2): ic kenarlar bicime gore hesaplanir, kendini
        kesmez. On tepe: ust kenari egri, alti rozetin ic halkasina paralel yay. Arka tepe: tam bir tumsek; iki ucu on tepenin
        ust cizgisinin 0.035 altinda, on tepenin arkasinda biter (eskiden on tepenin cizgisinin hemen ustunde kut bir ucla
        bitiyor, gunesin onunde kucuk bir basamak birakiyordu). Gunesin onunden gecen tek sey iki tepenin kendi ust cizgisi."""
    pin_govde(tirtikli(), '#E06A1C', '#FBE6BC', 'gunes')
    R0 = 0.655
    on_t = lambda x: -0.30 + 0.16 * math.exp(-((x - 0.28) / 0.30) ** 2) - 0.05 * x
    arka_t = lambda x: -0.40 + 0.30 * math.exp(-((x + 0.26) / 0.26) ** 2)
    yay_f = lambda r: (lambda x: -math.sqrt(max(0.0, r * r - x * x)))

    # gunes: tam disk (merkezi tepelerin ust cizgisinin biraz ustunde: gorunen kisim yarim daireden az buyuk, dogan gunes)
    gx, gz, gr = 0.02, -0.20, 0.30
    klz([(gx + x, gz + z) for x, z in daire(gr, 96)], '#FFC93A', -0.085, 0.035, 0.10)
    for i, a in enumerate(range(30, 151, 20)):                                      # isinlar
        ar = math.radians(a)
        boy = (0.47 if i % 2 == 0 else 0.42) - 0.345
        kabarik(tasi([(-0.028, 0.0), (0.028, 0.0), (0.0, boy)], gx + 0.345 * math.cos(ar), gz + 0.345 * math.sin(ar), math.pi / 2 - ar),
                y_on=-0.10, kalin=0.04, bevel=0.008)
    # arka tepe: tam tumsek; alti ve iki ucu on tepenin arkasinda (ust cizgisinin 0.035 altinda)
    arka_alt = lambda x: on_t(x) - 0.035
    klz2(mercek(arka_t, arka_alt, -0.60, 0.10), mercek_ic(arka_t, arka_alt, -0.60, 0.10, 0.028), '#2F7E3E', -0.105, 0.028, 0.12)
    # on tepe: ust kenar egri, alt kenar ic halkaya paralel yay; iki uc egriyle yayin kesistigi yerde sivri
    klz2(mercek(on_t, yay_f(R0), -0.65, 0.65, 56), mercek_ic(on_t, yay_f(R0), -0.65, 0.65, 0.032, 56, yay_f(R0 - 0.032)),
         '#3E9B4F', -0.125, 0.032, 0.12)
    # bulut: uc dairenin birlesimi, alti duz
    bx, bz = 0.36, 0.36
    daireler = ((-0.10, 0.0, 0.07), (0.0, 0.035, 0.10), (0.11, 0.0, 0.075))
    bulut = []
    for k in range(60):
        a = 2 * math.pi * k / 60
        dx, dz = math.cos(a), math.sin(a)
        r = 0.0
        for ox, oz, rr in daireler:
            oz -= 0.01
            dc = dx * ox + dz * oz
            disk = dc * dc - (ox * ox + oz * oz) + rr * rr
            if disk >= 0:
                r = max(r, dc + math.sqrt(disk))
        bulut.append((bx + dx * r, max(bz + 0.01 + dz * r, bz - 0.05)))
    klz(bulut, '#FBF7EE', -0.10, 0.026, 0.14)
    # martilar: kanatlari acik ucan kus silueti (ust kenar iki kavis, ortada govde ve kuyruk), dolu cilali metal
    marti = [(-0.50, 0.02), (-0.38, 0.13), (-0.24, 0.17), (-0.10, 0.10), (0.0, 0.03), (0.10, 0.10), (0.24, 0.17), (0.38, 0.13),
             (0.50, 0.02), (0.38, 0.065), (0.25, 0.085), (0.12, 0.02), (0.045, -0.06), (0.0, -0.11), (-0.045, -0.06), (-0.12, 0.02),
             (-0.25, 0.085), (-0.38, 0.065)]
    for x, z, s, a in ((-0.36, 0.32, 0.34, -0.20), (-0.07, 0.46, 0.22, 0.15), (0.06, 0.34, 0.15, -0.10)):
        kabarik(tasi(marti, x, z, a, s), y_on=-0.115, kalin=0.03, bevel=min(0.006, 0.02 * s))
    return (0.18, 0, 0)


def rz_kart_ustasi():
    """Kart ustasi: mor kalkan, sarmal gilyos; yelpaze gibi acilmis uc oyun karti: A maca (arkada, solda), K kupa (ortada),
    Q karo (onde, sagda). Kartlar INCE levhalar (0.02), her biri bir oncekinin 0.03 onunde: ust uste biner ama hacimleri
    birbirine girmez (aralarinda 0.006 bosluk; eskisinde uc kart da zemine kadar iniyor, birbirinin icinden geciyordu).
    Her kartta krem emaye yuz ve cilali ince kenar, sol ust ve (ters) sag alt kosede harf ve kucuk simge, ortada buyuk simge."""
    pin_govde(kalkan(), '#6A3FC8', '#221636', 'dalga')
    KW, KH = 0.50, 0.70
    kart = yuvarlak_dikdortgen(KW, KH, 0.05, 6)
    KIRMIZI, SIYAH = '#C8202A', '#1E1C24'

    def simge(tur, s):
        """Simgenin cokgenleri (merkez 0, 0; boyu ~2s)."""
        if tur == 'karo':
            return [[(0.0, 1.05 * s), (-0.74 * s, 0.0), (0.0, -1.05 * s), (0.74 * s, 0.0)]]
        if tur == 'kupa':
            return [[(x, z - 0.05 * s) for x, z in kalp(s)]]
        return [[(x, -z + 0.22 * s) for x, z in kalp(s * 0.92)],                                      # maca: ters kalp + sap
                [(-0.30 * s, -0.98 * s), (0.30 * s, -0.98 * s), (0.0, -0.20 * s)]]

    for i, (a, harf, tur, renk) in enumerate(((-0.42, "A", 'maca', SIYAH), (0.0, "K", 'kupa', KIRMIZI), (0.42, "Q", 'karo', KIRMIZI))):
        cx, cz = 0.52 * math.sin(a), -0.60 + 0.52 * math.cos(a)
        y = -0.085 - 0.03 * i
        kloazone(tasi(kart, cx, cz, a), '#FBF6EA', y_on=y, cizgi=0.02, kalin=(0.04 if i == 0 else 0.02), puruz=0.14)
        ym = y - 0.004                                                                                # simgelerin onu
        for parca in simge(tur, 0.10):                                                               # ortadaki buyuk simge
            emaye(tasi(parca, cx, cz, a), renk, ym, 0.012, 0.08, 0.003)
        for yon in (1, -1):                                                                           # kose: harf + kucuk simge
            ex, ez = dondur_xz(yon * (-KW / 2 + 0.075), yon * (KH / 2 - 0.095), a)
            rozet_yazi(harf, 0.12, mine(renk, 0.08), cx + ex, cz + ez, ym, a + (0.0 if yon > 0 else math.pi), 0.006)
            ex, ez = dondur_xz(yon * (-KW / 2 + 0.075), yon * (KH / 2 - 0.198), a)
            for parca in simge(tur, 0.034):
                emaye(tasi(parca, cx + ex, cz + ez, a + (0.0 if yon > 0 else math.pi)), renk, ym, 0.012, 0.08, 0.002)
    return (0.18, 0, 0)


def rz_tefecinin_dostu():
    """Tefecinin dostu: turkuaz altigen, halka gilyos. Solda para kesesi: yumusak kavisli govde (ten rengi emaye, cilali
    kenar), boynunun ustunde buzgulu agiz (dalgali firfir), boyunda altin ip (burgulu bant, ortada dugum, iki ilmek, ucu
    boncuklu iki sarkan uc; ilmekler dolu kloazone, havada durmaz), govdede boyundan asagi inen kabarik kumas kivrimlari ve onde koyu yesil emaye madalyonda kabartma
    para isareti. Sagda duzgun para kulesi: alti para (her biri yuvarlak kenarli, kenari tirtilli, aralarinda bosluk);
    kulenin ustunde yuzu donuk tek para (kalkik kenar, ic halka, kabartma isaret)."""
    pin_govde(cokgen(1.0, 6, 0.0), '#14897A', '#EADFC6', 'halka')
    au, auk = ALTIN_P(), ALTIN_K()
    ox, oz = -0.17, -0.05
    T = lambda pts: [(ox + x, oz + z) for x, z in pts]
    # agiz (buzgu): boynun arkasinda
    klz(T([(-0.09, 0.24), (-0.17, 0.40), (-0.10, 0.36), (-0.05, 0.45), (0.0, 0.37), (0.05, 0.45), (0.10, 0.36), (0.17, 0.40), (0.09, 0.24)]),
        '#B5854A', -0.092, 0.024, 0.30)
    govde = yumusak([(0.0, -0.46), (0.20, -0.43), (0.31, -0.30), (0.33, -0.12), (0.24, 0.06), (0.12, 0.18), (0.08, 0.25), (-0.08, 0.25),
                     (-0.12, 0.18), (-0.24, 0.06), (-0.33, -0.12), (-0.31, -0.30), (-0.20, -0.43)], 5)
    klz(T(govde), '#C89A5A', -0.11, 0.032, 0.30)
    yk = -0.106                                                                     # kesenin emaye yuzu (kivrimlar burada)
    for kiv in ([(-0.07, 0.16), (-0.17, 0.05), (-0.24, -0.10)], [(0.07, 0.16), (0.17, 0.05), (0.24, -0.10)],
                [(-0.02, 0.16), (-0.03, 0.07)], [(0.03, 0.16), (0.035, 0.08)]):
        tel(T(kiv), 0.007, yk, au, yumusat=5)
    # madalyon ve para isareti
    klz(T([(x, z - 0.19) for x, z in daire(0.125, 48)]), '#0E5A50', -0.13, 0.022, 0.08)
    rozet_yazi("€", 0.17, au, ox + 0.002, oz - 0.195, -0.131, 0.0, 0.005)
    # ip: bant, burgu cizgileri, dugum, ilmekler, sarkan uclar
    nz = 0.215
    kabarik(T([(x, z + nz) for x, z in yuvarlak_dikdortgen(0.25, 0.052, 0.025, 4)]), y_on=-0.135, kalin=0.04, bevel=0.012)
    for k in range(-4, 5):
        if k != 0:
            tel(T([(k * 0.024 - 0.008, nz - 0.018), (k * 0.024 + 0.008, nz + 0.018)]), 0.004, -0.136, auk)
    for s in (-1, 1):
        ilmek = yumusak([(s * 0.02, nz), (s * 0.09, nz + 0.06), (s * 0.165, nz + 0.04), (s * 0.16, nz - 0.035), (s * 0.07, nz - 0.03)], 4)
        klz(T(ilmek), '#8A6238', -0.15, 0.02, 0.30)                                 # ilmek (ici koyu emaye; zemine kadar dolu)
        uc = T([(s * 0.015, nz - 0.02), (s * 0.04, nz - 0.10), (s * 0.085, nz - 0.17)])
        tel(uc, 0.010, -0.120, au, yumusat=4)                                       # sarkan uc: kesenin yuzunde
        sph(0.020, au, (uc[-1][0], -0.122, uc[-1][1]))
    sph(0.030, au, (ox, -0.168, oz + nz), scale=(1.15, 0.7, 0.9))
    # para kulesi
    kx, kz0, pw, ph = 0.335, -0.44, 0.22, 0.05
    for i in range(6):
        z = kz0 + ph / 2 + i * 0.056
        x = kx + 0.008 * math.sin(i * 2.1)
        rb((pw, 0.09, ph), au, (x, -0.09, z), r=0.022)
        for k in range(8):
            box((0.007, 0.008, ph * 0.62), auk, (x - pw / 2 + 0.033 + k * 0.022, -0.1365, z), bevel=0.0)
    # tek para (yuzu donuk)
    tx, tz, tr = kx - 0.005, 0.10, 0.105
    kabarik([(tx + x, tz + z) for x, z in daire(tr, 56)], y_on=-0.12, kalin=0.04, bevel=0.010)
    torus(tr - 0.016, 0.009, au, (tx, -0.122, tz), axis='Y', seg=56, rseg=8)
    torus(tr - 0.040, 0.004, auk, (tx, -0.121, tz), axis='Y', seg=48, rseg=6)
    rozet_yazi("€", 0.105, auk, tx + 0.001, tz - 0.003, -0.125, 0.0, 0.004)
    return (0.18, 0, 0)


def rz_sansli_zar():
    """Sansli zar: yesil yuvarlak kare, gunes gilyos; hafif egik beyaz emaye zar yuzu (cilali kenar), kirmizi emaye alti nokta
    (u232: bes yerine alti, zarin en iyisi; iki sutun uc sira, her biri metal yuvada), sag ustte acik yesil emaye dort
    yaprakli yonca."""
    pin_govde(yuvarlak_kare(), '#23934A', '#F2EBDA', 'gunes')
    a = 0.22
    # Yonca rozetin boncuklu kenar bandinin ustune tasiyordu (yapraklarin ucu ic halkanin disindaydi): zar biraz kuculdu ve
    # sola asagi kaydi, yonca kuculup iceri alindi; zarla yonca arasinda bosluk var.
    kloazone(tasi(yuvarlak_dikdortgen(0.66, 0.66, 0.125, 8), -0.09, -0.09, a), '#FAF8F2', y_on=-0.10, cizgi=0.04, puruz=0.10)
    for px, pz in ((-0.17, 0.196), (0.17, 0.196), (-0.17, 0.0), (0.17, 0.0), (-0.17, -0.196), (0.17, -0.196)):
        x, z = dondur_xz(px, pz, a)
        kloazone([(x - 0.09 + p[0], z - 0.09 + p[1]) for p in daire(0.068, 32)], '#B0222A', y_on=-0.11, cizgi=0.018, kalin=0.03, puruz=0.06)
    for k in range(4):
        aa = math.pi / 4 + k * math.pi / 2
        kloazone(tasi(kalp(0.092), 0.42 + 0.072 * math.cos(aa), 0.42 + 0.072 * math.sin(aa), math.pi / 2 - aa), '#5CC872',
                 y_on=-0.105, cizgi=0.018, kalin=0.06, puruz=0.10)
    box((0.026, 0.05, 0.12), ALTIN_P(), (0.405, -0.08, 0.285), rot=(0, 0.4, 0), bevel=0.008)       # yonca sapi
    return (0.18, 0, 0)


def rz_vip_agi():
    """VIP agi: lacivert sekiz koseli yildiz, gunes gilyos, bordo emaye band; cilali altin tac (bant ve uc tepe), tepelerde
    inci, bantta yakut ve iki safir, tacin altinda defne dallari."""
    pin_govde(star_pts(1.0, 0.82, n=8), '#1B2550', '#7A1424', 'gunes')
    tac = [(-0.44, -0.20), (0.44, -0.20), (0.50, 0.24), (0.25, 0.04), (0.0, 0.34), (-0.25, 0.04), (-0.50, 0.24)]
    kloazone(tac, '#E8B84A', y_on=-0.12, cizgi=0.035, kalin=0.06, puruz=0.20, metal_mat=ALTIN_P())
    box((0.98, 0.10, 0.13), ALTIN_P(), (0, -0.135, -0.27), bevel=0.035)
    for x, z in ((-0.50, 0.26), (0.0, 0.36), (0.50, 0.26)):
        sph(0.06, mine('#F4EEE4', 0.05), (x, -0.15, z))
    tas(0.07, '#C0101E', 0.0, -0.27, y_on=-0.185)
    for x in (-0.30, 0.30):
        tas(0.05, '#1F5FD0', x, -0.27, y_on=-0.185)
    for s in (-1, 1):                                                                              # defne dallari
        for i in range(4):
            t = i / 3.0
            x, z = s * (0.18 + 0.30 * t), -0.44 + 0.06 * math.sin(t * 2.5)
            kloazone(tasi([(0, 0.07), (-0.03, 0.0), (0, -0.07), (0.03, 0.0)], x, z, s * (0.9 - 0.5 * t)), '#2F8A4C',
                     y_on=-0.105, cizgi=0.012, kalin=0.03, puruz=0.12)
    return (0.18, 0, 0)


def rz_altin_dokunus():
    """Altin dokunus: kirmizi rozet, halka gilyos; cilali altin hediye paketi (kapak ve govde ayri, kapak tasiyor), krem emaye
    kurdele (govdede ve kapakta dik serit; duz dort koseli: eskisinde serit carpik ciziliyordu) ve fiyonk: iki yumusak ilmek,
    ortada dugum, kapaga sarkan iki kisa uc; cevrede cilali dort koseli pariltilar."""
    pin_govde(daire(), '#B8232E', '#F6E7C8', 'halka')
    au = ALTIN_P()
    KREM = '#F7ECD6'
    rb((0.72, 0.10, 0.50), au, (0, -0.10, -0.20), r=0.035)                                         # govde (onu -0.15)
    rb((0.82, 0.12, 0.16), au, (0, -0.115, 0.10), r=0.035)                                         # kapak (onu -0.175)
    dk = lambda x0, z0, x1, z1: [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    kloazone(dk(-0.065, -0.44, 0.065, 0.015), KREM, y_on=-0.162, cizgi=0.016, kalin=0.02, puruz=0.14)
    kloazone(dk(-0.065, 0.025, 0.065, 0.175), KREM, y_on=-0.187, cizgi=0.016, kalin=0.02, puruz=0.14)
    for s in (-1, 1):
        ilmek = yumusak([(s * 0.02, 0.20), (s * 0.10, 0.30), (s * 0.23, 0.37), (s * 0.31, 0.30), (s * 0.24, 0.215), (s * 0.11, 0.19)], 4)
        kloazone(ilmek, KREM, y_on=-0.15, cizgi=0.02, kalin=0.05, puruz=0.14)
        kloazone([(s * 0.03, 0.185), (s * 0.085, 0.185), (s * 0.17, 0.06), (s * 0.135, 0.085), (s * 0.10, 0.05)], KREM, y_on=-0.199,
                 cizgi=0.014, kalin=0.02, puruz=0.14)                                               # sarkan uc (kapagin onunde)
    rb((0.085, 0.07, 0.085), au, (0, -0.19, 0.205), r=0.03)                                        # dugum
    for x, z, s in ((0.48, 0.34, 0.13), (-0.52, 0.30, 0.12), (0.42, -0.44, 0.09), (-0.40, -0.52, 0.07)):
        kabarik(tasi(star_pts(s, s * 0.26, n=4), x, z), y_on=-0.12, kalin=0.04, bevel=0.01)
    return (0.18, 0, 0)


def rz_saglam_temel():
    """Saglam temel: arduvaz sekizgen, halka gilyos; piramit gibi dizilmis tugla (kiremit emaye, araları cilali metal harc),
    altta gri emaye beton temel; sag ustte mala: elmas bicimli cilali agiz, ince boyun, pirinc bilezik ve ahsap sap ayni
    eksende (eskisinde sap ile agiz ayri yonlere bakiyor, mala havada kirik duruyordu)."""
    pin_govde(cokgen(1.0, 8, math.pi / 8), '#4F5D78', '#D8D2C4', 'halka')
    kloazone([(x, z - 0.47) for x, z in yuvarlak_dikdortgen(0.80, 0.15, 0.03, 3)], '#A9AFB8', y_on=-0.10, cizgi=0.025, puruz=0.45)
    tonlar = ('#B5552F', '#A84A28', '#C0603A')
    i = 0
    for z, xs in ((-0.30, (-0.36, 0.0, 0.36)), (-0.12, (-0.18, 0.18)), (0.06, (0.0,))):
        for x in xs:
            kloazone([(px + x, pz + z) for px, pz in yuvarlak_dikdortgen(0.35, 0.17, 0.025, 3)], tonlar[i % 3], y_on=-0.11,
                     cizgi=0.025, kalin=0.06, puruz=0.40)
            i += 1
    hx_, hz_, ux, uz = 0.12, 0.47, 0.871, -0.492                 # sapin ucu ve malanin ekseni (sag asagi)
    nx, nz = -uz, ux
    P = lambda t, w: (hx_ + ux * t + nx * w, hz_ + uz * t + nz * w)
    kabarik([P(0.27, 0.0), P(0.33, 0.075), P(0.53, 0.0), P(0.33, -0.075)], y_on=-0.11, kalin=0.03, bevel=0.008)
    a, b = P(0.195, 0.0), P(0.285, 0.0)
    capsule((a[0], -0.092, a[1]), (b[0], -0.092, b[1]), 0.013, ALTIN_P())                           # boyun
    a, b = P(0.155, 0.0), P(0.185, 0.0)
    capsule((a[0], -0.084, a[1]), (b[0], -0.084, b[1]), 0.027, ALTIN_P())                           # bilezik
    a, b = P(0.03, 0.0), P(0.125, 0.0)
    capsule((a[0], -0.084, a[1]), (b[0], -0.084, b[1]), 0.034, ahsap('#5A2E14', '#9A5A2C', 0.4, 'X', 6.0, 0.5))
    return (0.18, 0, 0)


def rz_hizli_ogrenen():
    """Hizli ogrenen: gece mavisi rozet, sarmal gilyos, sari emaye band. Altta gercek bir acik kitap: iki sayfa sirttan
    kabarip disa dogru inen KAVISLI ust kenarla (alt kenar ayni kavis), krem emaye, ince cilali kenar; sayfalarin altinda ve
    dis yaninda sayfa blogu (kagit kalinligi: uc ince katman cizgisi), en arkada bordo kapak (sayfalardan tasar), ortada cilali
    sirt, sag sayfanin altindan sarkan kirmizi ayrac. Her sayfada kavisi izleyen bes INCE yazi satiri (tel; sonuncusu kisa).
    Ustunde sari emaye simsek (kitaptan ayrik), cevresinde cilali yildizlar. Derinlik: kapak -0.075 < blok -0.088 < ayrac
    -0.096 < sayfa -0.105 < sirt -0.118 < simsek -0.13."""
    pin_govde(daire(), '#1A2552', '#E7C35A', 'dalga')
    au = ALTIN_P()
    HW, PH, Z0 = 0.37, 0.20, -0.30                # sayfanin eni, boyu; sirtin ust ucu
    ust = lambda u: Z0 + 0.075 * math.sin(math.pi * (0.06 + 0.80 * u))
    N = 18
    us = [i / float(N) for i in range(N + 1)]
    murekkep = mine('#5A5246', 0.3)
    kat_mat = mine('#B9AB8C', 0.3)
    for s in (-1, 1):
        X = lambda u, g=HW: s * (0.016 + g * u)
        serit = lambda z_ust, z_alt, g=HW: [(X(u, g), ust(u) + z_ust) for u in us] + [(X(u, g), ust(u) + z_alt) for u in reversed(us)]
        klz(serit(0.014, -PH - 0.058, HW + 0.045), '#7E2430', -0.075, 0.022, 0.25)             # kapak
        klz(serit(-0.02, -PH - 0.034, HW + 0.020), '#E6DAC0', -0.088, 0.012, 0.22)             # sayfa blogu
        for k in range(3):                                                                      # kagit katmanlari
            tel([(X(u, HW + 0.012), ust(u) - PH - 0.007 - 0.008 * k) for u in us[1:]], 0.0026, -0.0825, kat_mat)
        klz(serit(0.0, -PH), '#FBF6EA', -0.105, 0.018, 0.16)                                   # sayfa
        for k in range(5):                                                                      # yazi satirlari
            u1 = 0.52 if k == 4 else 0.90
            tel([(X(0.13 + (u1 - 0.13) * j / 10.0), ust(0.13 + (u1 - 0.13) * j / 10.0) - 0.038 - 0.033 * k) for j in range(11)],
                0.0042, -0.0995, murekkep)
    zs = ust(0.0)
    kabarik([(-0.016, zs + 0.02), (0.016, zs + 0.02), (0.016, zs - PH - 0.06), (-0.016, zs - PH - 0.06)], y_on=-0.118, kalin=0.03, bevel=0.007)
    ax_, az_ = 0.016 + HW * 0.30, ust(0.30) - PH                                                # ayrac
    emaye([(ax_ - 0.022, az_ + 0.01), (ax_ + 0.022, az_ + 0.01), (ax_ + 0.022, az_ - 0.105), (ax_, az_ - 0.082), (ax_ - 0.022, az_ - 0.105)],
          '#C8202A', -0.096, 0.0, 0.10, 0.003)
    simsek = [(0.09, 0.664), (-0.27, 0.106), (-0.027, 0.106), (-0.126, -0.11), (0.306, 0.25), (0.054, 0.25)]
    klz(simsek, '#FFD23A', -0.13, 0.033, 0.08)
    for x, z, s in ((-0.44, 0.36, 0.10), (0.46, 0.40, 0.08), (0.44, 0.02, 0.06), (-0.50, 0.0, 0.05)):
        kabarik(tasi(star_pts(s, s * 0.45), x, z), y_on=-0.11, kalin=0.04, bevel=0.01)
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
# u214: alti nesne bastan, ayni dilde: gercek oranli, ayrintili modeller (dokme / tornalanmis parcalar lathe ile, dikis,
# fermuar, perçin, vida, yay gibi kucuk parcalar ayri), masadaki esyalarla ayni malzemeler (jeton(), banknot(), kagit, deri,
# kumas, fircalanmis metal). Kamera on-sag-yukaridan (fit_camera); odak gorunumunde 640 px'te de ayrinti tasir.
def _eksene(eks):
    """Yerel Z eksenini 'eks' yonune ceviren Euler (lathe / cyl'yi istenen eksene yatirmak icin)."""
    return tuple(Vector(eks).normalized().to_track_quat('Z', 'Y').to_euler())


def altta_olcekli(loc, rot, s, fn):
    """altta() gibi; alt kok s ile olceklenir (masadaki banknotu kucultup desteye koymak icin)."""
    global ROOT
    ust = ROOT
    o = bos_nesne("Rk_alt", loc, rot)
    o.scale = (s, s, s)
    if ust is not None:
        o.parent = ust
    ROOT = o
    try:
        fn()
    finally:
        ROOT = ust


def torna_ahsap(koyu='#3E1E0E', acik='#8A4E26', cila=0.6, sik=1.0):
    """Tornalanmis ceviz (tokmak, ses takozu): damar parcanin torna ekseni (yerel Z) boyunca uzanir. Yil halkalari eksen
    boyunca cok uzatilmis gurultunun esyukselti cizgileri (masa_ahsap ile ayni yontem: ince, duzgun, yer yer kivrilan
    damar), ustunde ince lif cizgileri ve hafif ton dalgasi; cilali. Eski ahsap() kuresel halka dokusu tornalanmis kucuk
    parcada iri, lekeli duruyordu."""
    k = ('torna_ahsap', koyu, acik, cila, sik)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Rk_torna_ahsap", koyu)
    b.inputs["Roughness"].default_value = 0.40
    set_in(b, ("Coat Weight", "Clearcoat"), cila)
    set_in(b, ("Coat Roughness", "Clearcoat Roughness"), 0.08)
    try:
        ck, ca = hx(koyu), hx(acik)
        fig = _gurultu(nt, _koord(nt, (2.4 * sik, 2.4 * sik, 0.12 * sik)), 1.0, 1.5, 0.45, 0.6)
        yil = _islem(nt, 'POWER', _islem(nt, 'FRACT', _islem(nt, 'MULTIPLY', fig, 9.0)), 2.2)
        renk_s = _karistir(nt, _aralik(nt, yil, 0.0, 1.0, 0.10, 0.85), ca, ck)
        lif = _gurultu(nt, _koord(nt, (70.0 * sik, 70.0 * sik, 1.4 * sik)), 1.0, 3.0, 0.6)
        renk_s = _karistir(nt, _aralik(nt, lif, 0.35, 0.70, 0.0, 0.40), renk_s, _ton(ck, 0.7))
        dalga = _aralik(nt, _gurultu(nt, _koord(nt, (0.9, 0.9, 0.9)), 1.0, 2.0, 0.5), 0.3, 0.7, 0.0, 0.30)
        renk_s = _karistir(nt, dalga, renk_s, (0.70, 0.66, 0.62), 'MULTIPLY')
        _bag(nt, renk_s, b.inputs["Base Color"])
        _bag(nt, _aralik(nt, lif, 0.3, 0.7, 0.34, 0.48), b.inputs["Roughness"])
        _kabartma(nt, b, lif, 0.05, 0.004)
    except Exception as e:
        log("torna ahsabi kurulamadi (duz renk):", e)
    _MATS[k] = m
    return m


def buzgulu(prof, mat, loc, dalga=9, guc=0.06, z0=0.30, z1=0.56, segs=72, name="Kese"):
    """Buzgulu kumas kese: Z cevresinde donel yuzey (prof = [(r, z), ...]), yaricapi cevre boyunca dalgalanir (kumas
    kivrimlari). Dalga z0'in altinda yok, z1'de tam guc (boyna dogru buzulur), agizdaki firfirda iki kat. Uclarda r = 0."""
    bm = bmesh.new()
    halkalar = []
    for r, z in prof:
        if r < 1e-6:
            halkalar.append([bm.verts.new((0.0, 0.0, z))])
            continue
        w = min(1.0, max(0.0, (z - z0) / (z1 - z0)))
        w = w * w * (3.0 - 2.0 * w) * (2.0 if z > z1 + 0.04 else 1.0)
        halka = []
        for i in range(segs):
            a = 2 * math.pi * i / segs
            f = 1.0 + guc * w * (math.sin(dalga * a + 2.0 * z) + 0.35 * math.sin((2 * dalga + 1) * a + 1.3))
            halka.append(bm.verts.new((r * f * math.cos(a), r * f * math.sin(a), z)))
        halkalar.append(halka)
    for a, b in zip(halkalar, halkalar[1:]):
        for i in range(segs):
            j = (i + 1) % segs
            if len(a) == 1 and len(b) == 1:
                continue
            if len(a) == 1:
                bm.faces.new((a[0], b[i], b[j]))
            elif len(b) == 1:
                bm.faces.new((a[i], a[j], b[0]))
            else:
                bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return finish(bm, name, mat, loc, (0, 0, 0), 0.0, 4, 1, wn=False)


def jeton_govde(r, t, renk):
    """Kulenin icindeki para (alt yuzu z = 0): jeton() ile ayni tirtilli kenar ve kalkik kenar halkasi, kabartmasiz (ustu bir
    sonraki paranin altinda kalir). Alt / ust kenarlari hafif pahli: kuledeki paralar tek tek secilir."""
    md = metal(renk[0], renk[1], 'Y')
    n = 56
    pts = []
    for i in range(2 * n):
        a = math.pi * i / n
        rr = r if i % 2 == 0 else r - 0.006
        pts.append((rr * math.cos(a), rr * math.sin(a)))
    prism(pts, t, md, loc=(0, 0, t / 2), rot=(math.pi / 2, 0, 0), bevel=0.004, seg=2)


def para_kulesi(x, y, z, n, r, t, renk, desen="OP"):
    """n paralik kule: paralar 0.006 aralikla ust uste (birbirine girmez), her biri biraz kayik ve donuk; en ustteki
    kabartmali jeton() (OP monogrami ya da teslimat cantasi)."""
    for i in range(n):
        yer = (x + 0.010 * math.sin(i * 2.3 + x * 7.0), y + 0.010 * math.cos(i * 1.7 + y * 5.0), z + i * (t + 0.006))
        if i == n - 1:
            altta(yer, (0.0, 0.0, i * 0.9), lambda: jeton(r, t, renk, desen))
        else:
            altta(yer, (0.0, 0.0, i * 0.9), lambda: jeton_govde(r, t, renk))


def banknot_destesi(deger, renk, kat=16):
    """Bantli kalin banknot destesi (yerel: banknot boyu 1.78 x 0.93, alti z = 0): 'kat' kagit tabakasi (her biri 0.014;
    kenarlari bir ileri bir geri: yandan yaprak yaprak gorunur), en ustte baskili banknot (banknot(): cerceve, oval, deger,
    "ORDER PLEASE"), ortasinda desteyi saran kagit bant (ustunde "OP" ve iki ince cizgi). Yuksekligi dondurur."""
    BW, BH = 1.78, 0.93
    c = hx(renk)
    tonlar = (kagit(renk, 0.8), kagit((c[0] * 0.86, c[1] * 0.86, c[2] * 0.86), 0.8))
    for i in range(kat):
        box((BW - 0.006 * ((i * 7) % 3), BH - 0.006 * ((i * 5) % 3), 0.0128), tonlar[i % 2],
            (0.004 * math.sin(i * 1.9), 0.003 * math.cos(i * 2.7), 0.007 + i * 0.014), rot=(0, 0, 0.004 * math.sin(i * 3.1)), bevel=0.002, seg=2)
    H = kat * 0.014
    banknot(deger, renk, H + 0.0015)
    bant = kagit('#EFE4C8', 0.7)
    box((0.36, BH + 0.016, H + 0.014), bant, (0.0, 0.0, H / 2 + 0.001), bevel=0.004, seg=2)
    zb = H + 0.0085
    for sx in (-1, 1):
        duz(box((0.006, BH + 0.017, 0.0008), baski('#8A6A3A', 0.7), (sx * 0.145, 0.0, zb), bevel=0.0))
    yazi("OP", 0.17, baski('#7A5A2A', 0.6), 0.0, 0.0, zb + 0.0002, 'CENTER', True)
    return H + 0.008


def ns_sermaye():
    """Sermaye: masaya yigilmis para. Arkada bes para kulesi (altin ve gumus oyun jetonlari: tirtilli kenar, kalkik kenar
    halkasi, en ustte "OP" / teslimat cantasi kabartmasi; 6 - 20 para, hepsi farkli boyda), sol arkada agzi iple buzulmus
    cuval kese (buzgulu(): kumas kivrimlari, firfirli agiz, cift tur ip ve dugum, onunde para isareti baskisi), onde uc kalin
    bantli banknot destesi (banknot_destesi(): yaprak yaprak kenar, baskili ust banknot, "OP" bandi; ikisi yan yana, biri
    soldakinin ustunde capraz) ve onde ust uste iki gevsek para. Eski sahnedeki dik duran, arkasi bos tek para kalkti."""
    altin, gumus = ('#D9AC4A', 0.24), ('#C9CDD3', 0.26)
    r, t = 0.26, 0.05
    z0 = -0.74
    for x, y, n, renk, desen in ((-0.42, 0.44, 14, altin, "OP"), (0.22, 0.56, 20, altin, "canta"), (0.76, 0.40, 11, gumus, "OP"),
                                 (1.05, -0.10, 6, altin, "canta"), (0.52, -0.08, 9, altin, "OP")):
        para_kulesi(x, y, z0, n, r, t, renk, desen)
    para_kulesi(-0.25, -1.07, z0, 2, r, t, gumus, "OP")                                        # onde iki gevsek para
    # banknot desteleri
    S = 0.62
    yuk = [0.0]

    def deste(deger, renk):
        yuk[0] = banknot_destesi(deger, renk)
    altta_olcekli((-0.58, -0.42, z0), (0.0, 0.0, 0.12), S, lambda: deste("50", '#A9CBEA'))
    altta_olcekli((-0.52, -0.40, z0 + S * yuk[0] + 0.004), (0.0, 0.0, 0.62), S, lambda: deste("100", '#F0C79A'))
    altta_olcekli((0.62, -0.72, z0), (0.0, 0.0, -0.08), S, lambda: deste("20", '#A9D8A4'))
    # cuval kese
    kx, ky = -1.04, 0.50
    cuval = kumas('#C2A26A', 0.9)
    buzgulu([(0.0, 0.0), (0.24, 0.0), (0.32, 0.05), (0.36, 0.16), (0.35, 0.30), (0.28, 0.44), (0.17, 0.54), (0.105, 0.585), (0.105, 0.625),
             (0.17, 0.70), (0.21, 0.76), (0.19, 0.775), (0.10, 0.70), (0.0, 0.67)], cuval, (kx, ky, z0))
    ip = kumas('#7A5A32', 0.85)
    torus(0.138, 0.020, ip, (kx, ky, z0 + 0.595), seg=48, rseg=10)
    torus(0.138, 0.020, ip, (kx, ky, z0 + 0.630), seg=48, rseg=10)
    for s in (-1, 1):                                                                           # dugum ve sarkan uclar (onde)
        boru_yol([(kx + s * 0.02, ky - 0.165, z0 + 0.61), (kx + s * 0.07, ky - 0.20, z0 + 0.56), (kx + s * 0.09, ky - 0.235, z0 + 0.46)],
                 0.016, ip, segs=10, yumusat=5)
        sph(0.026, ip, (kx + s * 0.09, ky - 0.235, z0 + 0.45))
    sph(0.04, ip, (kx, ky - 0.172, z0 + 0.612), scale=(1.2, 0.8, 0.9))
    isaret = yazi("€", 0.26, baski('#5A3E1E', 0.8), 0.0, 0.0, 0.0, 'CENTER', True, kalinlik=0.003)
    isaret.location = (kx, ky - 0.352, z0 + 0.235)
    isaret.rotation_euler = (math.pi / 2, 0.0, 0.0)
    return (-0.06, 0.0, 0.22)


def _torna_dis_kesit(prof, segs):
    """lathe(prof, sub=1, segs) yuzeyinin gercek kesiti: (r, z) kose noktalarindan alt bolumleme (Catmull-Clark) sonrasi
    yuzeyin uzerindeki noktalar, artan z sirasinda. prof'un ilk ve son noktasi yalniz komsu olarak kullanilir. Yuzeye bir sey
    yapistirirken (megafonun plakasi) kontrol cokgeni degil bu kesit izlenir: alt bolumleme koseleri yuvarlatir, cevrede
    yaricapi (4 + 2 cos d) / 6 kadar kisar."""
    kis = (4.0 + 2.0 * math.cos(2.0 * math.pi / segs)) / 6.0
    nk = []
    for k in range(1, len(prof) - 1):
        (ra, za), (rb, zb), (rc, zc) = prof[k - 1], prof[k], prof[k + 1]
        nk.append(((ra + 4 * rb + rc) / 6.0 * kis, (za + 4 * zb + zc) / 6.0))                      # kose noktasi
        if k + 2 < len(prof):
            rd, zd = prof[k + 2]
            nk.append(((ra + 23 * rb + 23 * rc + rd) / 48.0 * kis, (za + 23 * zb + 23 * zc + zd) / 48.0))   # kenar ortasi
    return sorted(nk, key=lambda n: n[1])


def _sarili_levha(sar, satirlar, h0, h1, mat, kolon=10, ad="Levha"):
    """Egri yuzeye sarili levha. satirlar: [(b, a_sol, a_sag)] artan b; sar(a, b, h) -> (x, y, z). Ust yuz h1'de, alt yuz
    h0'da (yuzeyin icinde kalirsa levha gomulu durur). Kapali govde; ust yuz yumusak, kenarlar keskin."""
    bm = bmesh.new()
    ust = [[bm.verts.new(sar(al + (ar - al) * i / kolon, b, h1)) for i in range(kolon + 1)] for b, al, ar in satirlar]
    alt = [[bm.verts.new(sar(al + (ar - al) * i / kolon, b, h0)) for i in range(kolon + 1)] for b, al, ar in satirlar]
    n = len(satirlar)
    for j in range(n - 1):
        for i in range(kolon):
            bm.faces.new((ust[j][i], ust[j][i + 1], ust[j + 1][i + 1], ust[j + 1][i]))
            bm.faces.new((alt[j][i], alt[j + 1][i], alt[j + 1][i + 1], alt[j][i + 1]))
        bm.faces.new((ust[j][0], ust[j + 1][0], alt[j + 1][0], alt[j][0]))                          # sol kenar
        bm.faces.new((ust[j][kolon], alt[j][kolon], alt[j + 1][kolon], ust[j + 1][kolon]))          # sag kenar
    for i in range(kolon):
        bm.faces.new((ust[0][i], alt[0][i], alt[0][i + 1], ust[0][i + 1]))                          # alt kenar
        bm.faces.new((ust[n - 1][i], ust[n - 1][i + 1], alt[n - 1][i + 1], alt[n - 1][i]))          # ust kenar
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return duz(finish(bm, ad, mat, bevel=0.0))


def _sarili_serit(sar, yol, en, h0, h1, mat, kapali=False, adim=0.008, ad="Serit"):
    """Egri yuzeye sarili cizgi (harf govdesi): yol [(a, b)] boyunca en genisliginde, h0-h1 arasinda dikdortgen kesitli
    kapali govde. Uzun parcalar adim'a bolunur (yuzeyin egrisini izlesin). kapali: yol halka (O harfi)."""
    nk = []
    cift = list(zip(yol, yol[1:] + yol[:1])) if kapali else list(zip(yol, yol[1:]))
    for (a0, b0), (a1, b1) in cift:
        p = max(1, int(math.ceil(math.hypot(a1 - a0, b1 - b0) / adim)))
        nk += [(a0 + (a1 - a0) * i / p, b0 + (b1 - b0) * i / p) for i in range(p)]
    if not kapali:
        nk.append(yol[-1])
    n = len(nk)
    bm = bmesh.new()
    halkalar = []
    for i in range(n):
        o = nk[(i - 1) % n] if (kapali or i > 0) else nk[i]
        s = nk[(i + 1) % n] if (kapali or i < n - 1) else nk[i]
        tx, ty = s[0] - o[0], s[1] - o[1]
        tl = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / tl * en / 2, tx / tl * en / 2                                                # yolun solu
        a, b = nk[i]
        halkalar.append([bm.verts.new(sar(a + nx, b + ny, h0)), bm.verts.new(sar(a + nx, b + ny, h1)),
                         bm.verts.new(sar(a - nx, b - ny, h1)), bm.verts.new(sar(a - nx, b - ny, h0))])
    for i in range(n if kapali else n - 1):
        A, B = halkalar[i], halkalar[(i + 1) % n]
        for k in range(4):
            bm.faces.new((A[k], A[(k + 1) % 4], B[(k + 1) % 4], B[k]))
    if not kapali:
        bm.faces.new(tuple(reversed(halkalar[0])))
        bm.faces.new(tuple(halkalar[-1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return duz(finish(bm, ad, mat, bevel=0.0))


def ns_taninmis_marka():
    """Taninmis marka: turuncu megafon. Ince cidarli huni (lathe; dis yuzde iki takviye kaburgasi, agizda beyaz lastik dudak),
    icte koyu hoparlor izgarasi, arkada beyaz surucu govdesi (havalandirma yariklari, pil kapagi cizgisi, kubbe kapak,
    arkasinda mikrofon izgarasi), altta kauçuk kaplı tabanca kabza (on yuzunde uc parmak kabartmasi, kirmizi tetik ve tetik
    korkulugu), kabzanin dibinde celik halka ve ondan gecen bilek kayisi.
    "OP" plakasi huninin kameraya bakan dis yuzunde, iki kaburganin arasinda: huniye sarili (koni acilimi) koseleri yuvarlak
    krem plaka, ustunde turuncu kabartma O ve P (mesh; FONT egrisi egri yuzeye saramaz). Plaka yuzeyden 0.005, harfler 0.009
    yuksekte, tabanlari gomulu: bosluk / cakisma yok. Onceki denemeler: huninin ustunde beyaz yuvarlak etiket (pati gibi
    duruyordu), sonra govdenin yaninda duz turuncu plaka (silindire teget kutu: kenari gomuluyor, pil kapagi cizgisi ustunden
    geciyor, yukaridan bakan kamerada alta ve arkaya kaciyordu). Kabzadaki parmak oluklari eskiden disari tasan halkalardi."""
    tur, tur_k = plastik('#E8731C', 0.30, 0.3), plastik('#C95A10', 0.38, 0.2)
    beyaz, lastik = plastik('#F1EEE8', 0.36, 0.25), plastik('#1C1D22', 0.78)
    koyu = metal('#2A2C31', 0.5, None, 0.2)
    celik = metal('#C9CED6', 0.22, None, 0.4)
    ax = _eksene((1.0, 0.0, 0.0))
    # huni: dudak -> dis yuzey -> bogaz -> ic yuzey (ince kabuk)
    prof = [(0.80, 0.66), (0.86, 0.66), (0.84, 0.58), (0.62, 0.28), (0.44, 0.02), (0.31, -0.24), (0.31, -0.30),
            (0.27, -0.30), (0.27, -0.24), (0.40, 0.02), (0.58, 0.28), (0.79, 0.58), (0.80, 0.66)]
    lathe(prof, tur, (0.12, 0.0, 0.18), ax, sub=1, segs=72)
    torus(0.835, 0.045, beyaz, (0.12 + 0.66, 0.0, 0.18), axis='X', seg=72, rseg=14)            # agiz dudagi
    for zz, rr in ((0.10, 0.51), (0.40, 0.705)):                                                 # kaburgalar
        torus(rr, 0.022, tur_k, (0.12 + zz, 0.0, 0.18), axis='X', seg=72, rseg=10)
    cyl(0.265, 0.02, koyu, (0.12 - 0.20, 0.0, 0.18), axis='X', bevel=0.004, segs=48)             # izgara (bogazin icinde)
    for k in range(-3, 4):
        box((0.012, 0.46 * math.sqrt(max(0.0, 1 - (k / 4.0) ** 2)), 0.016), metal('#4A4D53', 0.4, None, 0.2),
            (0.12 - 0.186, 0.0, 0.18 + k * 0.062), bevel=0.0)
    lathe([(0.0, 0.70), (0.20, 0.69), (0.30, 0.62), (0.34, 0.55), (0.34, 0.10), (0.36, 0.06), (0.36, 0.0), (0.0, 0.0)], beyaz,
          (-0.16, 0.0, 0.18), _eksene((-1.0, 0.0, 0.0)), sub=1, segs=56)
    torus(0.345, 0.012, plastik('#C9C5BD', 0.5), (-0.52, 0.0, 0.18), axis='X', seg=56, rseg=8)    # pil kapagi cizgisi
    for k in range(5):                                                                            # havalandirma yariklari
        a = math.radians(-60 + k * 30)
        box((0.14, 0.03, 0.018), koyu, (-0.64, 0.34 * math.sin(a), 0.18 + 0.34 * math.cos(a)), rot=(a, 0, 0), bevel=0.006)
    # arka kapakta mikrofon izgarasi
    cyl(0.15, 0.014, koyu, (-0.858, 0.0, 0.18), axis='X', bevel=0.003, segs=40)
    for rr in (0.05, 0.10):
        torus(rr, 0.006, metal('#4A4D53', 0.4, None, 0.2), (-0.866, 0.0, 0.18), axis='X', seg=40, rseg=6)
    # "OP" plakasi: huninin kameraya bakan dis yuzunde, iki kaburganin arasinda, huniye sarili krem plaka ve ustunde turuncu
    # kabartma harfler. Yazi huni ekseni boyunca (resimde yatay) okunur, harflerin ustu cevrede yukari bakar.
    donus = (-0.10, 0.0, 0.30)                              # megafonun durusu (asagida donen deger)
    ys = _torna_dis_kesit(prof[1:7], 72)                    # agiz kenari -> bogaz arasinin gercek (alt bolunmus) dis yuzeyi
    uz = [0.0]
    for (r0_, z0_), (r1_, z1_) in zip(ys, ys[1:]):
        uz.append(uz[-1] + math.hypot(r1_ - r0_, z1_ - z0_))

    def kesit(sv):
        """Dis yuzey kesitinde yay uzunlugu sv'deki (r, z)."""
        for i in range(len(ys) - 1):
            if sv <= uz[i + 1] or i == len(ys) - 2:
                t = (sv - uz[i]) / (uz[i + 1] - uz[i])
                return (ys[i][0] + (ys[i + 1][0] - ys[i][0]) * t, ys[i][1] + (ys[i + 1][1] - ys[i][1]) * t)

    Z_ORTA, PL_EN, PL_BOY = 0.247, 0.27, 0.17               # plakanin ortasi (huni ekseninde), eni (eksen boyunca), boyu (cevrede)
    i0 = max(i for i in range(len(ys) - 1) if ys[i][1] <= Z_ORTA)
    s0 = uz[i0] + (uz[i0 + 1] - uz[i0]) * (Z_ORTA - ys[i0][1]) / (ys[i0 + 1][1] - ys[i0][1])
    (ra, za), (rb_, zb) = kesit(s0 - PL_EN / 2), kesit(s0 + PL_EN / 2)
    alfa = math.atan2(rb_ - ra, zb - za)                    # huninin plaka boyunca yari acisi
    sin_a, cos_a = math.sin(alfa), math.cos(alfa)
    ro0 = kesit(s0)[0] / sin_a                              # koni acilimindaki tepe uzakligi
    # kameraya bakan meridyen: nesne kamerasinin yonu (ana() > fit_camera cam_dir) megafonun yerel eksenlerinde
    kx_, ky_, kz_ = 0.40, -1.0, 0.42
    ky_, kx_ = ky_ * math.cos(donus[2]) - kx_ * math.sin(donus[2]), kx_ * math.cos(donus[2]) + ky_ * math.sin(donus[2])
    ky_, kz_ = ky_ * math.cos(donus[0]) + kz_ * math.sin(donus[0]), kz_ * math.cos(donus[0]) - ky_ * math.sin(donus[0])
    psi0 = math.atan2(kz_, -ky_)                            # -Y'den yukari dogru aci (~15.6 derece)

    def sar(a, b, h):
        """Etiket duzlemindeki nokta -> huni yuzeyi. a: eksen boyunca agza dogru, b: cevrede yukari, h: yuzeyden disari.
        Koni acilimi (uzunluk korunur: harfler carpilmaz); yaricap huninin gercek kesitinden, h koni normalinde."""
        ro = math.hypot(ro0 + a, b)
        fi = psi0 + math.atan2(b, ro0 + a) / sin_a
        r, z = kesit(s0 + ro - ro0)
        r, z = r + h * cos_a, z - h * sin_a
        return (0.12 + z, -r * math.cos(fi), 0.18 + r * math.sin(fi))

    PL_H, HARF_H = 0.005, 0.009                             # plakanin ve harflerin yuzeyden yuksekligi (tabanlari gomulu)
    kose, satirlar = 0.03, []
    for k in range(9):                                      # alt koseler
        t = math.radians(k * 10.0)
        satirlar.append((-PL_BOY / 2 + kose * (1 - math.cos(t)), kose * (1 - math.sin(t))))
    n_orta = 14
    for k in range(1, n_orta):                              # duz kenar
        satirlar.append((-PL_BOY / 2 + kose + (PL_BOY - 2 * kose) * k / n_orta, 0.0))
    satirlar += [(-b_, ic) for b_, ic in reversed(satirlar[:9])]                                  # ust koseler
    _sarili_levha(sar, [(b_, -PL_EN / 2 + ic, PL_EN / 2 - ic) for b_, ic in satirlar], -0.006, PL_H, beyaz, 12, "OP_plaka")
    # harfler: O (elips halka) ve P (govde + kavis). Huni kameraya ~40 derece yatik durdugu icin biraz genis cizilir.
    HB, KAL = 0.11, 0.022                                   # harf boyu, cizgi kalinligi
    O_EN, P_EN, ARA = 0.105, 0.090, 0.022
    ax0 = -(O_EN + ARA + P_EN) / 2
    hk = dict(h0=PL_H - 0.002, h1=HARF_H, mat=tur)
    ocx = ax0 + O_EN / 2
    _sarili_serit(sar, [(ocx + (O_EN - KAL) / 2 * math.cos(2 * math.pi * k / 56), (HB - KAL) / 2 * math.sin(2 * math.pi * k / 56))
                        for k in range(56)], KAL, kapali=True, ad="OP_O", **hk)
    px = ax0 + O_EN + ARA
    _sarili_serit(sar, [(px + KAL / 2, -HB / 2), (px + KAL / 2, HB / 2)], KAL, ad="OP_P_govde", **hk)
    kv_boy = 0.064                                          # P'nin kavisinin dis boyu
    kr = (kv_boy - KAL) / 2                                 # kavisin orta cizgi yaricapi
    kcx, kcz = px + P_EN - kv_boy / 2, HB / 2 - kv_boy / 2
    kavis = [(px + KAL, kcz + kr)] + [(kcx + kr * math.sin(math.radians(k * 10.0)), kcz + kr * math.cos(math.radians(k * 10.0)))
                                      for k in range(19)] + [(px + KAL, kcz - kr)]
    _sarili_serit(sar, kavis, KAL, ad="OP_P_kavis", **hk)   # uclari govdenin yan yuzune dayanir (ust uste binme yok)
    # kabza (on tarafa egik): govdenin altindan baslar, on yuzunde uc parmak kabartmasi
    egim = 0.28
    rot_k = (0.0, egim, 0.0)
    gx, gz = -0.52, -0.335
    rb((0.20, 0.24, 0.63), lastik, (gx, 0.0, gz), rot=rot_k, r=0.08)
    for k in range(3):
        x, z = dondur_xz(0.088, 0.02 - k * 0.15, egim)
        rb((0.06, 0.19, 0.105), plastik('#121316', 0.85), (gx + x, 0.0, gz + z), rot=rot_k, r=0.028)
    # tetik (kirmizi) ve korkulugu
    tx, tz = dondur_xz(0.155, 0.235, egim)
    rb((0.07, 0.09, 0.17), plastik('#B3261E', 0.38, 0.2), (gx + tx, 0.0, gz + tz), rot=rot_k, r=0.03)
    kork = [dondur_xz(0.11, 0.115, egim), dondur_xz(0.20, 0.10, egim), dondur_xz(0.255, 0.17, egim), dondur_xz(0.262, 0.30, egim)]
    boru_yol([(gx + x, 0.0, gz + z) for x, z in kork], 0.016, lastik, segs=10, yumusat=5)
    # kabzanin dibinde celik halka ve bilek kayisi
    dx_, dz_ = dondur_xz(0.0, -0.315, egim)
    hx0, hz0 = gx + dx_, gz + dz_ - 0.058
    torus(0.046, 0.010, celik, (hx0, 0.0, hz0), axis='Y', seg=32, rseg=10)
    kayis = [(hx0, 0.0, hz0 - 0.046), (hx0 - 0.09, -0.07, hz0 - 0.17), (hx0 - 0.08, -0.14, hz0 - 0.36), (hx0 + 0.05, -0.12, hz0 - 0.42),
             (hx0 + 0.10, -0.05, hz0 - 0.26), (hx0 + 0.03, 0.01, hz0 - 0.08)]
    boru_yol(kayis, 0.020, kumas('#1E1F24', 0.85), kapali=True, segs=10, yumusat=6, basik=0.45)
    return donus


def ns_kurye_agi():
    """Kurye agi (u232, bastan): masada egik duran sehir haritasi panosu. Cilali ceviz cerceve (ic kenarda pirinc fileto),
    arkada katlanir ayak; krem kagit harita: beyaz sokak izgarasi, sari ana caddeler, kivrilan mavi nehir, yesil parklar.
    Ortada turuncu "OP" igneli merkez, cevresinde renkli toplu igneler (cam bas, celik igne) ve hepsini birbirine baglayan
    kirmizi ip: kuryelerin agi. Altta pirinc isim levhasi."""
    TH = math.radians(-14.0)                                # pano arkaya yaslanir
    W, H = 1.62, 1.18                                       # cerceve dis olcusu
    ah = ahsap('#3A1C0C', '#7A4220', 0.32, 'X', 2.5, 0.6)
    pr = metal('#D6AE5C', 0.22, 'X', 0.5)
    yon = -0.022                                            # kagidin on yuzu
    pinler = [(0.04, 0.02, '#E8731C', 0.062), (-0.52, 0.30, '#D7322B', 0.046), (0.50, 0.33, '#2F6FD6', 0.046),
              (-0.46, -0.28, '#2E9A4A', 0.046), (0.46, -0.27, '#F2B23A', 0.046), (-0.06, 0.40, '#8E44C9', 0.042),
              (0.08, -0.40, '#D7322B', 0.042)]

    def pano():
        ring_prism(yuvarlak_dikdortgen(W, H, 0.05, 6), yuvarlak_dikdortgen(W - 0.16, H - 0.16, 0.02, 6), 0.10, ah,
                   loc=(0, 0.0, 0), bevel=0.012)
        ring_prism(yuvarlak_dikdortgen(W - 0.16, H - 0.16, 0.02, 6), yuvarlak_dikdortgen(W - 0.19, H - 0.19, 0.012, 6), 0.03, pr,
                   loc=(0, -0.03, 0), bevel=0.004)
        duz(box((W - 0.15, 0.02, H - 0.15), kagit('#ECE3CC', 0.85), (0, yon + 0.01, 0), bevel=0.0))
        box((W - 0.10, 0.03, H - 0.10), ahsap('#2E170C', '#5E3219', 0.6, 'X', 2.0, 0.1), (0, 0.035, 0), bevel=0.0)
        hw, hh = (W - 0.15) / 2, (H - 0.15) / 2
        bs = lambda renk: baski(renk, 0.85)

        def serit(x0, z0, x1, z1, en, mat, kat):
            L = math.hypot(x1 - x0, z1 - z0)
            duz(box((L, 0.002, en), mat, ((x0 + x1) / 2, yon - 0.001 - kat * 0.0015, (z0 + z1) / 2),
                    rot=(0, -math.atan2(z1 - z0, x1 - x0), 0), bevel=0.0))
        # parklar
        for x0, z0, x1, z1 in ((-0.70, 0.08, -0.34, 0.44), (0.20, -0.50, 0.52, -0.12), (0.56, 0.14, 0.70, 0.46)):
            duz(box((x1 - x0, 0.002, z1 - z0), bs('#B5D69B'), ((x0 + x1) / 2, yon - 0.001, (z0 + z1) / 2), bevel=0.0))
        # nehir: soldan saga kivrilan mavi serit
        nh = [(-hw + 2 * hw * i / 48, -0.03 + 0.07 * math.sin(i / 48 * 2.6 * math.pi) + 0.03 * math.sin(i / 48 * 7.0))
              for i in range(49)]                                                                  # u232: yumusak kivrim
        ust_k = [(x, z + 0.035) for x, z in nh]                                                      # tek parca serit (ust ust
        alt_k = [(x, z - 0.035) for x, z in nh][::-1]                                                # binen kutular cizgili gorunuyordu)
        duz(prism(ust_k + alt_k, 0.002, bs('#8EC3E0'), loc=(0, yon - 0.0025, 0), bevel=0.0))
        # sokak izgarasi (beyaz, ince) ve ana caddeler (sari)
        for x in (-0.58, -0.40, -0.22, 0.22, 0.40, 0.58):
            serit(x, -hh, x, hh, 0.022, bs('#FBF8F0'), 2)
        for z in (-0.40, -0.24, 0.18, 0.34):
            serit(-hw, z, hw, z, 0.022, bs('#FBF8F0'), 2)
        serit(0.0, -hh, 0.0, hh, 0.042, bs('#F2C14E'), 3)
        serit(-hw, 0.02, hw, 0.02, 0.042, bs('#F2C14E'), 3)
        serit(-0.70, -0.52, 0.70, 0.50, 0.032, bs('#F2C14E'), 3)
        # igneler: celik igne, cam bas, bas altinda pul
        for x, z, renk, r in pinler:
            cyl(0.007, 0.07, metal('#C9CED6', 0.25, None, 0.2), (x, yon - 0.035, z), axis='Y', bevel=0.0, segs=12)
            cyl(r * 0.55, 0.012, plastik(renk, 0.3, 0.3), (x, yon - 0.072, z), axis='Y', bevel=0.004, segs=32)
            sph(r, plastik(renk, 0.14, 0.6), (x, yon - 0.072 - r * 0.85, z))
        # kirmizi ip: merkezden her igneye, disaridakiler de halka halinde
        ip = kumas('#B3261E', 0.7)
        cx, cz = pinler[0][0], pinler[0][1]
        yy = yon - 0.045
        for x, z, _, _ in pinler[1:]:
            boru_yol([(cx, yy, cz), (x, yy, z)], 0.006, ip, segs=8)
        halka = [1, 5, 2, 4, 6, 3]
        for i in range(len(halka)):
            p0, p1 = pinler[halka[i]], pinler[halka[(i + 1) % len(halka)]]
            boru_yol([(p0[0], yy - 0.004, p0[1]), (p1[0], yy - 0.004, p1[1])], 0.0045, ip, segs=8)
        # pirinc isim levhasi (alt cerceve)
        box((0.36, 0.02, 0.06), pr, (0, -0.058, -H / 2 + 0.04), bevel=0.006)
        y = yazi("OP", 0.042, baski('#3A2A12', 0.6), 0.0, 0.0, 0.0, 'CENTER', True, kalinlik=0.003)
        y.location = (0.0, -0.069, -H / 2 + 0.04)
        y.rotation_euler = (math.pi / 2, 0.0, 0.0)
        for x in (-0.15, 0.15):
            cyl(0.012, 0.01, metal('#B08A3C', 0.3, None, 0.4), (x, -0.069, -H / 2 + 0.04), axis='Y', bevel=0.003, segs=16)

    z0 = -H / 2 * math.cos(TH)                              # pano alt kenari masada
    altta((0.0, 0.0, 0.0), (TH, 0.0, 0.0), pano)
    # arka katlanir ayak: panonun arkasindaki mentese -> masa
    my, mz = 0.05 * math.cos(TH) - 0.22 * math.sin(TH), 0.05 * math.sin(TH) + 0.22 * math.cos(TH)
    fy, fz = 0.56, -H / 2 * math.cos(TH) + 0.03
    L = math.hypot(fy - my, fz - mz)
    phi = math.atan2(fy - my, -(fz - mz))
    box((0.12, 0.03, L), ah, (0.0, (my + fy) / 2, (mz + fz) / 2), rot=(phi, 0.0, 0.0), bevel=0.008)
    box((0.10, 0.04, 0.05), pr, (0.0, my + 0.02, mz), bevel=0.006)                              # mentese
    return (0.0, 0.0, 0.14)


def ns_pazarlik_gucu():
    """Pazarlik gucu: tornalanmis ceviz tokmak ve ses takozu, gercek bir tokmak gibi DURUR: basi yan yatmis olarak takozun
    ustundeki pirinc halkaya oturur, sapi egik iner ve ucundaki topuz masaya dayanir (egim, topuzun masaya degdigi yerden
    hesaplanir). Parcalar birbirine girmez: takozun altinda yesil keçe (ayri katman), ustunde pirinc halkanin oturdugu oluk;
    tokmak basinda pirinc bileziklerin oturdugu iki yuva (bilezik icı bos halka); sap basin yuzeyinden baslar, birlesimde
    pirinc bilezik; sap takozun kenarindan 5 cm yukaridan gecer. Eskisinde bas havadaydi, sapin topuzu takozun icine giriyordu.
    Ahsap torna_ahsap(): damar parcanin ekseni boyunca (eski doku iri ve lekeliydi)."""
    ah = torna_ahsap('#3E1E0E', '#8A4E26', 0.6)
    ahk = torna_ahsap('#2A150A', '#643619', 0.6)
    pr = metal('#D6AE5C', 0.20, 'Z', 0.6)
    zt = -0.62                                           # masa
    bx, by = 0.14, 0.12                                  # takozun merkezi
    # ses takozu: keçe (0 - 0.012), govde (0.012 - 0.18), ustte halka olugu (r 0.40 - 0.44)
    cyl(0.585, 0.012, kumas('#1F4A33', 0.9), (bx, by, zt + 0.006), bevel=0.003, segs=72)
    _keskin(lathe([(0.0, 0.18), (0.398, 0.18), (0.402, 0.158), (0.438, 0.158), (0.442, 0.18), (0.50, 0.18), (0.54, 0.165), (0.565, 0.13),
                   (0.565, 0.06), (0.59, 0.038), (0.59, 0.0125), (0.0, 0.0125)], ahk, (bx, by, zt), sub=0, segs=96), 30.0)
    torus(0.42, 0.0175, pr, (bx, by, zt + 0.1785), seg=96, rseg=12)                               # alti 0.161, ustu 0.196
    # tokmak
    ex, ey = math.cos(math.radians(-25.0)), math.sin(math.radians(-25.0))
    eks = Vector((ex, ey, 0.0))                          # basin ekseni (yatay)
    hv = Vector((ey, -ex, 0.0))                          # sapin yatay yonu (one, sola)
    RB = 0.26                                            # basin en genis yaricapi
    hc = 0.198 + RB                                      # bas merkezinin masadan yuksekligi (halkaya oturur)
    bas_m = Vector((bx, by, zt + hc)) + hv * 0.12
    bas = [(0.0, 0.46), (0.19, 0.46), (0.235, 0.445), (0.255, 0.42), (0.26, 0.38), (0.26, 0.30), (0.250, 0.288), (0.250, 0.274),
           (0.26, 0.262), (0.26, 0.215), (0.228, 0.210), (0.228, 0.130), (0.24, 0.125), (0.24, 0.045), (0.236, 0.040), (0.236, 0.030),
           (0.24, 0.025), (0.24, -0.025), (0.236, -0.030), (0.236, -0.040), (0.24, -0.045)]
    bas = bas + [(r_, -s_) for r_, s_ in reversed(bas[:13])]
    _keskin(lathe(bas, ah, tuple(bas_m), _eksene(eks), sub=0, segs=96), 30.0)
    bilezik = [(0.2295, 0.2055), (0.250, 0.2055), (0.2535, 0.199), (0.2535, 0.141), (0.250, 0.1345), (0.2295, 0.1345), (0.2295, 0.2055)]
    for yon in (1, -1):
        _keskin(lathe([(r_, yon * s_) for r_, s_ in bilezik], pr, tuple(bas_m), _eksene(eks), sub=0, segs=96), 30.0)
    # sap: basin yuzeyinden (0.238) baslar; topuzun en genis yeri eksende 0.84'te, yaricapi 0.092
    S0, SK, RK = 0.238, 0.84, 0.092
    teta = 0.33
    for _ in range(6):
        teta = math.asin(min(0.9, (hc - (RK * math.cos(teta) + 0.003)) / (S0 + SK)))
    sap = (hv * math.cos(teta) + Vector((0.0, 0.0, -1.0)) * math.sin(teta)).normalized()
    sp = [(0.0, 0.0), (0.060, 0.0), (0.056, 0.10), (0.052, 0.45), (0.060, 0.56), (0.050, 0.62), (0.058, 0.70), (0.080, 0.78),
          (0.092, 0.84), (0.088, 0.90), (0.060, 0.935), (0.0, 0.94)]
    lathe(sp, ah, tuple(bas_m + sap * S0), _eksene(sap), sub=1, segs=48)
    lathe([(0.064, 0.0), (0.082, 0.0), (0.086, 0.010), (0.086, 0.030), (0.078, 0.042), (0.064, 0.042), (0.064, 0.0)], pr,
          tuple(bas_m + sap * (S0 - 0.006)), _eksene(sap), sub=0, segs=48)                        # birlesim bilezigi (duz golgeli degil: kucuk)
    log("tokmak: sap egimi %.1f derece" % math.degrees(teta))
    return (0.0, 0.0, 0.25)


def ns_deneyimli_yonetim():
    """Deneyimli yonetim: sunta pano (yuvarlak koseli, asma delikli), uc yaprak kagit, celik kiskac (taban plakasi, yay
    sarmali, kavisli kol, iki perçin) ve panonun sag kenarindaki iki lastik halkaya takili tukenmez kalem.
    Ustteki kagit doldurulmus bir kontrol listesi: acik mavi satir cizgileri ve kirmizi kenar cizgisi (cizgili kagit), ustte
    koyu baslik seridi (turuncu marka karesi, beyaz baslik cizgisi), DORT kutunun dordu de yesil tukenmezle isaretli (eskisinde
    son kutu bostu: eksik gibi duruyordu), her kutunun yaninda mavi murekkeple iki satir el yazisi (duz gri cubuklar yerine
    dalgali, boyu degisen karalama), altta imza ve kirmizi onay muhru (halka + tik).
    Kalem: eskisinde ms_tukenmez(0.95) ile cagriliyordu; kalemin parcalari sabit boyda oldugu icin kisa ve ezik cikiyor, panonun
    kenarinin icine giriyordu. Simdi tam boy kalem 0.6 olcekle (altta_olcekli), panonun 2 cm saginda, klipsi one bakar; iki
    lastik halka (ici kalemden genis) kalemi panonun kenarina baglar."""
    duz(prism(yuvarlak_dikdortgen(1.20, 1.62, 0.07, 6), 0.06, ahsap('#7A4E2A', '#A0703E', 0.55, 'Z', 3.0, 0.15), loc=(0, 0.0, 0.0),
              bevel=0.015), 30.0)
    cyl(0.07, 0.065, plastik('#1A1A1C', 0.9), (0, 0.0, 0.70), axis='Y', bevel=0.0, segs=32)       # asma deligi (koyu)
    kg = kagit('#F6F2E8', 0.8)
    for i, (dx, dz, a) in enumerate(((0.010, -0.012, 0.012), (-0.008, -0.006, -0.008), (0.0, 0.0, 0.0))):
        box((1.00, 0.006, 1.32), kg, (dx, -0.034 - i * 0.007, -0.07 + dz), rot=(0, a, 0), bevel=0.002)
    yon = -0.0535                                         # baskinin ortasi (kagidin on yuzu -0.051)
    koyu = baski('#2A2C33', 0.6)
    cizgi_m, kenar_m = baski('#BCD0E8', 0.8), baski('#E3A4A0', 0.8)
    for k in range(11):                                                                           # satir cizgileri
        duz(box((0.96, 0.002, 0.004), cizgi_m, (0.0, -0.0518, 0.30 - k * 0.095), bevel=0.0))
    duz(box((0.004, 0.002, 1.02), kenar_m, (-0.415, -0.0518, -0.19), bevel=0.0))                  # kenar cizgisi
    box((0.84, 0.004, 0.075), koyu, (0, yon, 0.42), bevel=0.0)                                    # baslik seridi
    duz(box((0.045, 0.004, 0.045), baski('#E8731C', 0.5), (-0.375, yon - 0.0015, 0.42), bevel=0.0))
    duz(box((0.34, 0.004, 0.012), baski('#F4F1EA', 0.6), (-0.15, yon - 0.0015, 0.42), bevel=0.0))
    murekkep, yesil = baski('#23408E', 0.5), mine('#2E9A4A', 0.3)
    rng = random.Random(7)

    def karalama(x0, z0, w, h, r=0.0055, mat=None):
        """Tukenmezle yazilmis bir satir: sola yatik, boyu ve araligi degisen dalgalar (okunmaz; dile bagli degil)."""
        pts = []
        n = max(8, int(w / 0.012))
        faz = rng.uniform(0.0, 3.0)
        for i in range(n + 1):
            t = i / float(n)
            f = 2 * math.pi * t * w / 0.05
            bosluk = 0.35 + 0.65 * min(1.0, abs(math.sin(f * 0.11 + faz)) * 3.0)                  # kelime araliklarinda alcalir
            pts.append((x0 + w * t + 0.008 * math.sin(f * 0.5), yon - 0.002,
                        z0 + h * bosluk * (0.5 * math.sin(f) + 0.2 * math.sin(f * 2.3 + faz))))
        boru_yol(pts, r, mat or murekkep, segs=6)

    for k, z in enumerate((0.235, 0.045, -0.145, -0.335)):
        ring_prism(yuvarlak_dikdortgen(0.12, 0.12, 0.015, 2), yuvarlak_dikdortgen(0.096, 0.096, 0.008, 2), 0.004, koyu,
                   loc=(-0.33, yon, z), bevel=0.0)
        karalama(-0.21, z + 0.028, 0.56 - 0.05 * (k % 2), 0.030)
        karalama(-0.21, z - 0.045, 0.36 + 0.06 * (k % 3), 0.026)
        boru_yol([(-0.39, yon - 0.006, z + 0.012), (-0.34, yon - 0.006, z - 0.048), (-0.23, yon - 0.006, z + 0.115)], 0.017,
                 yesil, segs=8, basik=1.0)                                                        # dort kutu da isaretli
    karalama(0.06, -0.575, 0.34, 0.07, 0.0065)                                                    # imza
    duz(box((0.38, 0.003, 0.004), koyu, (0.23, yon, -0.635), bevel=0.0))
    muhur = baski('#B3261E', 0.7, 0.85, 0.5, 30.0)
    duz(ring_prism([(x - 0.26, z - 0.575) for x, z in daire(0.095, 48)], [(x - 0.26, z - 0.575) for x, z in daire(0.080, 48)], 0.003,
                   muhur, loc=(0, yon - 0.0005, 0), bevel=0.0))
    boru_yol([(-0.305, yon - 0.003, -0.57), (-0.272, yon - 0.003, -0.607), (-0.212, yon - 0.003, -0.535)], 0.009, muhur, segs=6)
    # kiskac
    cl = metal('#C9CED6', 0.24, 'X', 0.5)
    rb((0.54, 0.05, 0.18), cl, (0, -0.05, 0.62), r=0.02)
    cyl(0.045, 0.50, cl, (0, -0.09, 0.56), axis='X', bevel=0.01, segs=32)
    for k in range(9):
        torus(0.05, 0.008, metal('#9AA0A8', 0.3, None, 0.3), (-0.20 + k * 0.05, -0.09, 0.56), axis='X', seg=24, rseg=6)
    kol = [(-0.22, -0.13, 0.56), (-0.22, -0.16, 0.66), (-0.16, -0.17, 0.80), (0.16, -0.17, 0.80), (0.22, -0.16, 0.66), (0.22, -0.13, 0.56)]
    boru_yol(kol, 0.022, cl, segs=10, yumusat=5)
    for x in (-0.18, 0.18):
        sph(0.03, metal('#8A9099', 0.3, None, 0.4), (x, -0.08, 0.66), scale=(1, 0.5, 1))
    # tukenmez kalem: panonun sag kenarinin 2 cm saginda dik (ucu yukari, klipsi onde), iki lastik halkada
    KS, KR = 0.60, 0.066                                  # kalemin olcegi, yaricapi (ms_tukenmez)
    kxs = 0.62                                            # kalemin panoya bakan yuzu
    altta_olcekli((kxs, 0.0, -0.12), (math.pi, -math.pi / 2, 0.0), KS, lambda: ms_tukenmez(2.15))
    lastik = kumas('#1E1F24', 0.85)
    for z in (0.16, -0.40):
        torus(KR * KS + 0.011, 0.010, lastik, (kxs + KR * KS, 0.0, z), seg=32, rseg=8)
        box((0.03, 0.05, 0.03), lastik, (0.607, 0.0, z), bevel=0.006)                             # halkanin panoya dikildigi yer
    return (0.10, 0.0, 0.32)


def ns_hazir_sistemler():
    """Hazir sistemler (u232, bastan; otomasyon): saat makinesi gibi kendi kendine donen disli takimi. Ceviz kaide uzerinde
    dik duran mavi celik plaka (kosede pirinc vidalar); onde birbirine gecen uc pirinc disli (dis cember, kollar, gobek,
    ortada kirmizi yakut tas), buyuk dislinin onunde celik pinyon, celik miller. Kaidenin onunde "OP" pirinc levha."""
    br = metal('#D6AE5C', 0.20, None, 0.5)
    brk = metal('#B08A3C', 0.30, None, 0.4)
    celik = metal('#C9CED6', 0.22, None, 0.3)
    plaka = metal('#2B3442', 0.34, 'X', 0.3)
    ah = ahsap('#2E170C', '#6A3A1C', 0.32, 'X', 2.5, 0.65)
    PW, PH = 1.84, 1.24
    pcx = 0.03
    rb((PW + 0.30, 0.80, 0.16), ah, (pcx, 0.06, -PH / 2 - 0.08), r=0.05)
    rb((PW + 0.42, 0.94, 0.06), ah, (pcx, 0.06, -PH / 2 - 0.19), r=0.025)                     # alt basamak
    duz(prism(yuvarlak_dikdortgen(PW, PH, 0.12, 6), 0.04, plaka, loc=(pcx, 0.12, 0.0), bevel=0.012), 30.0)
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = pcx + sx * (PW / 2 - 0.10), sz * (PH / 2 - 0.10)
            cyl(0.035, 0.02, br, (x, 0.095, z), axis='Y', bevel=0.006, segs=24)
            box((0.05, 0.004, 0.008), brk, (x, 0.084, z), rot=(0, 0.6 * sx * sz, 0), bevel=0.0)

    def disli(cx, cz, R, n, don, y=0.0, mat=br, kol=5, kalin=0.05, yakut=True):
        dp = [(px * math.cos(don) - pz * math.sin(don), px * math.sin(don) + pz * math.cos(don)) for px, pz in dislicark(R, R - 0.06, n)]
        ri = R - 0.13
        dp = [(cx + px, cz + pz) for px, pz in dp]
        ic = [(cx + ri * math.cos(don + 2 * math.pi * i / len(dp)), cz + ri * math.sin(don + 2 * math.pi * i / len(dp)))
              for i in range(len(dp))]
        ring_prism(dp, ic, kalin, mat, loc=(0, y, 0), bevel=0.006)
        rh = max(0.07, R * 0.20)
        cyl(rh, kalin + 0.02, mat, (cx, y, cz), axis='Y', bevel=0.008, segs=40)
        torus(rh * 0.72, 0.006, brk, (cx, y - kalin / 2 - 0.012, cz), axis='Y', seg=40, rseg=6)
        for k in range(kol):
            a = don + 2 * math.pi * k / kol
            L = ri - rh + 0.02
            rm = (ri + rh) / 2
            box((L, kalin * 0.7, 0.05 + R * 0.04), mat, (cx + rm * math.cos(a), y, cz + rm * math.sin(a)), rot=(0, -a, 0), bevel=0.006)
        cyl(0.03, 0.14, celik, (cx, 0.04, cz), axis='Y', bevel=0.004, segs=24)                      # mil (plakaya)
        if yakut:
            sph(0.026, mine('#B0222A', 0.08), (cx, y - kalin / 2 - 0.02, cz), scale=(1, 0.6, 1))

    # birbirine gecen uc disli: bosluk karsisinda dis
    R1, n1, c1 = 0.50, 24, (-0.28, -0.05)
    R2, n2 = 0.34, 16
    R3, n3 = 0.22, 11
    a12 = math.radians(20)
    a23 = a12 + math.pi + 3.5 * 2 * math.pi / n2 - 2 * math.pi       # orta dislinin bosluguna (yaklasik -81 derece)
    d12, d23 = R1 + R2 - 0.065, R2 + R3 - 0.065
    c2 = (c1[0] + d12 * math.cos(a12), c1[1] + d12 * math.sin(a12))
    c3 = (c2[0] + d23 * math.cos(a23), c2[1] + d23 * math.sin(a23))
    disli(c1[0], c1[1], R1, n1, a12 + math.pi / n1, kol=6, yakut=False)
    disli(c2[0], c2[1], R2, n2, a12 + math.pi, kol=5)
    d3 = a23 + math.pi
    disli(c3[0], c3[1], R3, n3, d3 + 0.0, kol=4, kalin=0.045)
    # ikinci (on) katta: buyuk dislinin milinde celik pinyon ve ona gecen kucuk pirinc disli
    pdp = dislicark(0.15, 0.11, 8)
    ring_prism([(c1[0] + x, c1[1] + z) for x, z in pdp], [(c1[0] + x, c1[1] + z) for x, z in daire(0.05, len(pdp))], 0.06, celik,
               loc=(0, -0.09, 0), bevel=0.005)
    cyl(0.05, 0.24, celik, (c1[0], -0.01, c1[1]), axis='Y', bevel=0.006, segs=32)                  # pinyon mili
    sph(0.03, mine('#B0222A', 0.08), (c1[0], -0.13, c1[1]), scale=(1, 0.6, 1))
    # pirinc levha (kaide onu)
    box((0.42, 0.02, 0.09), br, (pcx, -0.35, -PH / 2 - 0.08), bevel=0.006)
    t = yazi("OP", 0.06, baski('#3A2A12', 0.6), 0.0, 0.0, 0.0, 'CENTER', True, kalinlik=0.003)
    t.location = (pcx, -0.362, -PH / 2 - 0.08)
    t.rotation_euler = (math.pi / 2, 0.0, 0.0)
    return (0.0, 0.0, 0.18)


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


def masa_ahsap(koyu='#24130A', acik='#5C3820', cila=0.7, cizik_guc=1.0):
    """u196: cilali ceviz masa tablasi (damar yerel X'te, tabla XZ duzleminde). Eski doku (halka dalgasi, buyuk kemerler)
    kaba ve tekrarliydi. Burada: duz kesim damari = cok uzatilmis gurultunun esyukselti cizgileri (yil halkalari: yavas
    koyulasip birden acilan ince cizgiler), ince lif, gozenek cizgileri, tahta basina ton farki (Object Info > Random).
    Ustunde cila (coat): puruzsuz ama kullanilmis; dunya koordinatinda (tahtalar arasinda kesintisiz) parmak / bez izi
    (cila puruzu degisir) ve uc yonde kil gibi mikro cizikler. Kabartma yalniz ahsapta, cila duz kalir.
    cizik_guc: cizik ve vuruklarin rengi / cila matlasmasi icin carpan (1: eskisi). Rozet masasinda lambanin egik isiginda
    cizikler beyaz cizgiler gibi parliyordu (masa_ciz AYAR masa_cizik ile kisar); kurulum masasi 1 ile ayni kalir."""
    k = ('masa_ahsap', koyu, acik, cila, cizik_guc)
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
        renk_s = _karistir(nt, _islem(nt, 'MULTIPLY', cizik, 0.10 * cizik_guc), renk_s, _ton(ca, 1.3))
        # u219: cizikler inceltildi ve seyreltildi (oyunda yagmur cizgisi gibi duruyordu).
        # u214: belirgin, seyrek kullanim izleri: uzun ince cizikler (uzatilmis gurultunun esyukselti cizgisi, ikinci bir
        # gurultuyle yer yer kesilir: her yerde degil) ve kucuk vuruk / ezikler (Voronoi hucre ortasi, seyrek). Cizikte cila
        # matlasir ve alttaki acik ahsap gorunur; vurukta koyu, ezik. Dunya koordinatinda: tahtadan tahtaya kesintisiz.
        uzun = None
        for olc, don_, esik in (((0.10, 1.0, 1.4), 0.35, 0.0022), ((0.07, 1.0, 1.1), -1.05, 0.0018), ((0.14, 1.0, 1.8), 2.25, 0.002)):
            g = _gurultu(nt, _dunya(nt, olc, (0.0, don_, 0.0)), 1.0, 1.0, 0.5)
            c = _aralik(nt, _islem(nt, 'ABSOLUTE', _islem(nt, 'SUBTRACT', g, 0.5)), 0.0, esik, 1.0, 0.0)
            maske = _aralik(nt, _gurultu(nt, _dunya(nt, (0.18, 0.18, 0.18), (0.0, don_, 0.0)), 1.0, 1.0, 0.5), 0.63, 0.69, 0.0, 1.0)
            c = _islem(nt, 'MULTIPLY', c, maske)
            uzun = c if uzun is None else _islem(nt, 'MAXIMUM', uzun, c)
        renk_s = _karistir(nt, _islem(nt, 'MULTIPLY', uzun, 0.20 * cizik_guc), renk_s, _ton(ca, 1.25))
        vr = _d(nt, "ShaderNodeTexVoronoi", {"Scale": 2.2, "Randomness": 1.0})
        _bag(nt, _dunya(nt, (1.0, 1.0, 1.0)), vr.inputs["Vector"])
        vuruk = _islem(nt, 'MULTIPLY', _aralik(nt, vr.outputs["Distance"], 0.0, 0.026, 1.0, 0.0),
                       _aralik(nt, _gurultu(nt, _dunya(nt, (0.4, 0.4, 0.4)), 1.0, 1.0, 0.5), 0.62, 0.66, 0.0, 1.0))
        renk_s = _karistir(nt, _islem(nt, 'MULTIPLY', vuruk, 0.35), renk_s, _ton(ck, 0.55))
        _bag(nt, renk_s, b.inputs["Base Color"])
        _bag(nt, _aralik(nt, lif, 0.3, 0.7, 0.36, 0.52), b.inputs["Roughness"])
        iz = _aralik(nt, _gurultu(nt, _dunya(nt, (0.55, 0.55, 0.55)), 1.0, 4.0, 0.6), 0.35, 0.70, 0.0, 0.10)
        cp = _islem(nt, 'ADD', _islem(nt, 'ADD', iz, 0.11), _islem(nt, 'MULTIPLY', cizik, 0.30 * cizik_guc))
        cp = _islem(nt, 'ADD', cp, _islem(nt, 'MULTIPLY', _islem(nt, 'MAXIMUM', uzun, vuruk), 0.15 * cizik_guc))
        _bsdf_bag(nt, b, cp, ("Coat Roughness", "Clearcoat Roughness"))
        yuk = _islem(nt, 'ADD', _islem(nt, 'MULTIPLY', lif, 0.6), _islem(nt, 'MULTIPLY', goz, -1.0))
        yuk = _islem(nt, 'SUBTRACT', yuk, _islem(nt, 'MULTIPLY', _islem(nt, 'MAXIMUM', uzun, vuruk), 0.35))
        _kabartma(nt, b, yuk, 0.07, 0.006)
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
    ortucu(daire(0.57, 32), 0.83)                             # u214: fincanin ve kulpun izdusumu (agiz yuksekliginde: perspektif)
    ortucu([(0.50, -0.10), (0.98, -0.10), (0.98, 0.10), (0.50, 0.10)], 0.6)


# ------------------------------------------------------------------ u199: dile gore degisen yazilar (Unity bindirir)
# Telefon ekrani, fatura ve fisteki yazilar artik render'a GIRMEZ: oyunun diline gore degismeleri icin Unity onlari sahnenin
# ustune UI Toolkit etiketi olarak dizer (UiRozetPanosu.cs > RkYazilariKur, metinler Dil.L ile). Kamera masaya dik baktigi
# icin masada yatan duz bir yuzeydeki yazi resimde yalniz olceklenir ve doner (perspektif bozulmasi yok): konum, boy ve aci
# burada geometriden hesaplanir, Resources/UI/RozetKutusu/yazilar.json'a yazilir. kod: Unity'deki ceviri anahtari
# (RkYaziMetni); metin: cevrilmeyen sabit yazi (marka, numara); "€12.5" ile baslayan metin para tutaridir (Dil.Para).
MASA_CERCEVE = [None]     # masaya() icindeyken (S, px, pz, aci, yukseklik, kat); u214: kat (ust uste binme sirasi) eklendi
YAZILAR = []
CANLI = []                # u210: arayuzun canlandirdigi noktalar (canli())
EKRANLAR = []             # arayuzun icini doldurdugu dortgenler (ekran_yaz()): telefonun kilit ekrani ve parcalari, kimlikteki renk
_HIZA = {'LEFT': 0, 'CENTER': 1, 'RIGHT': 2}


def yaz(kod, boy, renk, x, y, z=0.0, hiza='LEFT', kalin=False, rz=0.0, metin="", alfa=1.0, en=0.0):
    """Bindirilecek yaziyi kaydet. (x, y, z): masaya() cercevesinde yerel nokta (hizaya gore sol / orta / sag, dikeyde orta);
    boy: harf boyu (birim, em); rz: yerel donus (saat yonunun tersi); en: en fazla genislik (birim; uzun ceviri sigmazsa
    Unity kucultur; 0: sinir yok). Cikti sahne.png'ye gore: x, y 0-1, boy sahne yuksekliginin, en genisliginin orani,
    aci derece (saat yonunde)."""
    c = MASA_CERCEVE[0]
    if c is None:
        return
    S, px, pz, aci, yuk, kat = c
    wx = px + x * math.cos(aci) + y * math.sin(aci)
    wz = pz - x * math.sin(aci) + y * math.cos(aci)
    t = (Y_MASA - yuk - z) + D
    YAZILAR.append(dict(kod=kod, metin=metin,
                        x=round((wx / t - S['sol']) / S['Tw'], 5), y=round((S['ust'] - wz / t) / S['Th'], 5),
                        boy=round(boy / (t * S['Th']), 5), aci=round(math.degrees(aci - rz), 2), hiza=_HIZA[hiza],
                        renk=renk, kalin=bool(kalin), alfa=round(alfa, 3), en=round(en / (t * S['Tw']), 5), kat=kat))


def canli(kod, x, y, z=0.0, r=0.0):
    """u210: arayuzun canlandiracagi bir noktayi kaydet (kahvenin yuzeyi: buhar; grafigin ucu: nabiz). (x, y, z): masaya()
    cercevesinde yerel nokta, r: yaricap (birim). yaz() ile ayni izdusum; cikti sahne.png'ye gore: x, y 0-1, r genisligin
    orani. masaya() disinda (kurulum_sahne.py esyalari kendi cercevesinde cizerken) hicbir sey yapmaz."""
    c = MASA_CERCEVE[0]
    if c is None:
        return
    S, px, pz, aci, yuk, _kat = c
    wx = px + x * math.cos(aci) + y * math.sin(aci)
    wz = pz - x * math.sin(aci) + y * math.cos(aci)
    t = (Y_MASA - yuk - z) + D
    CANLI.append(dict(kod=kod, x=round((wx / t - S['sol']) / S['Tw'], 5), y=round((S['ust'] - wz / t) / S['Th'], 5),
                      r=round(r / (t * S['Tw']), 5)))


def ekran_yaz(kod, x0, y0, x1, y1, z=0.0):
    """Arayuzun icini canli dolduracagi bir dikdortgeni kaydet (telefonun ekrani, ekrandaki saat / tarih / bildirim kartlari,
    kimlik kartindaki sirket rengi). (x0, y0) sol alt, (x1, y1) sag ust: masaya() cercevesinde yerel (y yukari), z: masadan
    yukseklik. Cikti yazilar.json > ekranlar: dort kose sahne.png'de 0-1, sirayla sol ust (x0, y0), sag ust (x1, y1), sag alt
    (x2, y2), sol alt (x3, y3). yaz() ile ayni izdusum; arayuz dort koseden perspektifli (egik) yerlestirir
    (UiRozetPanosu.cs > RkEkranYerles; ana menu garajindaki saat gibi). masaya() disinda hicbir sey yapmaz."""
    c = MASA_CERCEVE[0]
    if c is None:
        return
    S, px, pz, aci, yuk, _kat = c
    t = (Y_MASA - yuk - z) + D
    k = []
    for x, y in ((x0, y1), (x1, y1), (x1, y0), (x0, y0)):
        wx = px + x * math.cos(aci) + y * math.sin(aci)
        wz = pz - x * math.sin(aci) + y * math.cos(aci)
        k += [round((wx / t - S['sol']) / S['Tw'], 5), round((S['ust'] - wz / t) / S['Th'], 5)]
    EKRANLAR.append(dict(kod=kod, x0=k[0], y0=k[1], x1=k[2], y1=k[3], x2=k[4], y2=k[5], x3=k[6], y3=k[7]))


def yazilari_kaydet(S):
    # u214: ustune baska bir esya binen yazilar arayuzde cizilmesin (ortucu(), _yazi_ortuluyor)
    kalan = []
    for y in YAZILAR:
        if _yazi_ortuluyor(y, S['Sw'], S['Sh']):
            log("yazi ortuluyor, cizilmeyecek:", y.get('kod') or y.get('metin'))
            continue
        y = dict(y)
        y.pop('kat', None)
        kalan.append(y)
    YAZILAR[:] = kalan
    yol = os.path.join(CIKTI, "yazilar.json")
    veri = dict(aciklama="Rozet panosu sahnesinin ustune bindirilen yazilar. Tools/Blender/rozet_kutusu.py yazar (elle duzenleme); "
                         "UiRozetPanosu.cs okur. x, y: sahne.png'de 0-1; boy: sahne yuksekliginin orani; en: genisliginin orani; "
                         "aci: derece, saat yonunde; hiza 0 sol 1 orta 2 sag. canli: arayuzun canlandirdigi noktalar "
                         "(kahve: buhar); x, y: sahne.png'de 0-1, r: genisligin orani. ekranlar: arayuzun icini canli doldurdugu dortgenler "
                         "(telefon: kilit ekrani; tel_tarih, tel_saat, tel_kart0-2: ekrandaki parcalar; kimlik_arma: yaka kartinda "
                         "sirket armasinin yeri, r / g / b oradaki isik); koseler sahne.png'de 0-1: sol ust (x0, y0), sag ust (x1, y1), "
                         "sag alt (x2, y2), sol alt (x3, y3). katmanlar: sirket rengine boyanan saydam, gri tonlu PNG'ler (<kod>.png: "
                         "kimlik_ana, kimlik_ikincil; renk 0 = ana, 1 = ikinci); yeri sahne.png'de 0-1 (x0, y0 sol ust; x1, y1 sag alt).",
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
        fh.write("\n  ],\n")
        fh.write('  "ekranlar": [\n')
        fh.write(",\n".join("    " + json.dumps(e, ensure_ascii=False) for e in EKRANLAR))
        fh.write("\n  ],\n")
        fh.write('  "katmanlar": [\n')
        fh.write(",\n".join("    " + json.dumps(k, ensure_ascii=False) for k in KATMANLAR))
        fh.write("\n  ]\n}\n")
    log("yazildi", yol, "(%d yazi, %d canli nokta, %d ekran, %d katman)" % (len(YAZILAR), len(CANLI), len(EKRANLAR), len(KATMANLAR)))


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
    ortucu([(-L / 2 - 0.33, -0.07), (L / 2 + 0.47, -0.07), (L / 2 + 0.47, 0.07), (-L / 2 - 0.33, 0.07)])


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


def ms_telefon(ekran_turu=None):
    """Akilli telefon (7.2 x 15 x 0.8 cm), yuzu yukari: saten aluminyum cerceve (anten cizgileri, yan dugmeler), ince
    siyah cerceveli cam on yuz, hap bicimli on kamera adasi, capraz cam yansimasi (cam_parlama). Ekran ogeleri piksel()
    ile kendi isigiyla yanar; yazilar render'da yok, Unity bindirir (yaz()). Govde ve ekranin yeri / boyu hep ayni.
    Ekran: kurye navigasyonu (eskisi: acik zeminde koyu kazanc karti, turuncu grafik, siparis satiri ve iri turuncu
    dugme: hos durmuyordu). Koyu sehir haritasi butun ekrani kaplar: egik sokak izgarasi (iki ana cadde genis), capraz
    akan nehir (sokaklar ustunden kopru gibi gecer), iki park, birkac acik yapi adasi. Rota sokaklari izler: dukkan
    (beyaz halka), gecilen kisim soluk, kalan kisim turuncu, ucunda varis ignesi; rotanin ustunde kurye noktasi (mavi,
    beyaz halkali; Unity nabiz bindirir: canli "kurye_nokta"). Ustte durum satiri (saat, sinyal, pil) ve kucuk marka
    cubugu ("Order Please", cevrimici noktasi); altta kart: tahmini varis ve sure, dukkan -> musteri (mesafe), ince
    ilerleme cubugu. Harita parcalari ekranin yuvarlak koseli dikdortgenine kirpilir (cokgen_kirp).
    u214 (telefonda ufak hatalar): govde grafit saten aluminyum (eskisi parlak gumus: lambadan genis, beyaz bir serit
    yansitiyordu), yan yuzu yuvarlak (kalin pah), cercevesi ince ve esit; on cam koyu ve net (sutlu capraz yansima katmani
    kalkti: cam_parlama 0, camda odanin gercek yansimasi), cam kenarinda incecik pah isigi; alt kenarda USB-C girisi ve
    hoparlor delikleri; altinda telefonun kagida / masaya oturdugu yerde yumusak temas golgesi (masaya() icinde). Telefon
    kisa fisin ust ucuna biner: masa_ciz'de 1.1 mm yukarida, fisin yazilari telefonun altinda kalirsa cizilmez (ortucu()).
    Ekran (ekran_turu parametresi): rozet masasinda KILIT EKRANI (kilit_ekrani: buyuk gercek saat ve tarih, uc bildirim karti; yazilari
    arayuz canli yazar), baska sahnelerde (kurulum garaji) yukarida anlatilan navigasyon haritasi (harita_ekrani)."""
    W, H, T = 1.10, 2.30, 0.12
    al = metal('#5C6068', 0.36, 'X', 0.35)
    duz_levha(W, H, 0.17, T, al, (0, 0, 0), bevel=0.05)
    box((0.024, 0.26, 0.045), al, (W / 2 + 0.004, 0.32, T * 0.5), bevel=0.008)        # guc dugmesi
    for y, boy in ((0.62, 0.15), (0.40, 0.20)):                                        # ses dugmeleri
        box((0.024, boy, 0.045), al, (-W / 2 - 0.004, y, T * 0.5), bevel=0.008)
    anten = plastik('#3A3D43', 0.5)
    for sx, y in ((-1, 0.86), (1, 0.86), (-1, -0.86), (1, -0.86)):                     # anten cizgileri
        box((0.012, 0.018, T * 0.62), anten, (sx * (W / 2 - 0.004), y, T * 0.5), bevel=0.0)
    koyu_ = plastik('#0B0C0E', 0.6)
    rb((0.12, 0.03, 0.035), koyu_, (0.0, -H / 2 + 0.006, T * 0.5), r=0.014)            # USB-C girisi
    for sx in (-1, 1):                                                                  # hoparlor delikleri
        for k in range(4):
            cyl(0.008, 0.03, koyu_, (sx * (0.13 + k * 0.035), -H / 2 + 0.006, T * 0.5), axis='Y', bevel=0.0, segs=10)
    cam = ekran('#030405')
    duz_levha(W - 0.035, H - 0.035, 0.152, 0.014, cam, (0, 0, T - 0.002), bevel=0.006)
    c = MASA_CERCEVE[0]
    if c is not None and AYAR['temas_golgesi'] > 0:   # temas golgesi: telefonun ayak izinin cevresinde ~1.5 cm'de sonen
        g = kagit_yuzey(W + 0.5, H + 0.5, temas_golgesi(c[1], c[2], W / 2 - 0.06, H / 2 - 0.06, 0.24, 0.55 * AYAR['temas_golgesi']), None, 2, 2, name="Temas")
        _yukari_bak(g).location = (0.0, 0.0, 0.005)   # alttaki fisin ustunde (telefon fise 1.1 mm yukaridan oturur)
    ortucu(yuvarlak_dikdortgen(W, H, 0.17, 4))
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

    def harita_ekrani():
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
        yz("tel_varis", 0.052, GRI, sol + 0.02, kt - 0.135, 'LEFT', False, en=0.42)
        yz("tel_sure", 0.100, BEYAZ, sag - 0.02, kt - 0.150, 'RIGHT', True, en=0.34)
        y1, y2 = kt - 0.275, kt - 0.385
        nokta_ek(0.022, TUR, sol + 0.045, y1, 11)
        for i in range(2):                                                       # iki nokta arasinda ince baglanti
            nokta_ek(0.006, '#5A6678', sol + 0.045, y1 - 0.042 - i * 0.026, 11)
        nokta_ek(0.022, ACIK, sol + 0.045, y2, 11)
        nokta_ek(0.011, KART, sol + 0.045, y2, 12)
        yz("", 0.060, BEYAZ, sol + 0.105, y1, 'LEFT', True, "Burger Queen", en=0.62)
        yz("tel_musteri", 0.056, '#C9D2E0', sol + 0.105, y2, 'LEFT', False, en=0.44)
        yz("tel_km1", 0.050, GRI, sag - 0.02, y2, 'RIGHT')
        cy = kt - 0.495
        cw = iw - 0.04
        ek(cw, 0.022, 0.011, '#2B3646', 0, cy, 11)
        dolu = cw * 0.62
        ek(dolu, 0.022, 0.011, TUR, -cw / 2 + dolu / 2, cy, 12)
        nokta_ek(0.021, BEYAZ, -cw / 2 + dolu, cy, 13)
        ek(0.32, 0.016, 0.008, ACIK, 0, -ust + 0.045, 9)                         # ana ekran cizgisi

    def kilit_ekrani():
        """Kilit ekrani (rozet masasi). Render'da YAZI YOK: sade degrade duvar kagidi (koyu lacivertten mora; ustunde iki
        yumusak halka), durum satiri (sinyal, pil), kucuk kilit simgesi, uc bildirim karti (buzlu cam; solda uygulama
        simgesi: turuncu "Order Please" noktasi, yesil onay, altin yildiz), altta fener ve kamera dugmeleri, ana ekran
        cizgisi. Saat, tarih ve bildirim yazilari arayuzden, canli ve oyunun diliyle: ekranin ve parcalarinin dortgenleri
        yazilar.json > ekranlar'a yazilir (ekran_yaz): "telefon" butun ekran (arayuz ustune sirketin rengini ve cam
        yansimasini da bindirir), "tel_tarih", "tel_saat", "tel_kart0..2"."""
        def ara(c0, c1, k):
            a_, b_ = c0.lstrip('#'), c1.lstrip('#')
            return '#' + ''.join('%02X' % int(round(int(a_[i:i + 2], 16) * (1 - k) + int(b_[i:i + 2], 16) * k)) for i in (0, 2, 4))

        ALT, UST, KARTR, KENAR = '#1A2140', '#3B3F78', '#3A4566', '#5C6A90'
        ek(ew, eh, 0.125, ara(ALT, UST, 0.5), 0, 0, 0)                       # taban (bantlarin arasinda kil payi gorunmesin)
        n = 16
        for i in range(n):                                                   # dikey degrade: alttan uste 16 bant (kat 1)
            ya, yb = -eh / 2 + eh * i / n, -eh / 2 + eh * (i + 1) / n
            harita([(-ew / 2, ya), (ew / 2, ya), (ew / 2, yb), (-ew / 2, yb)], ara(ALT, UST, (i + 0.5) / n), 1)
        # iki yumusak halka (duvar kagidinin deseni): ic ice uc daire, her biri bir ton acik
        for cx_, cy_, rr, c0 in ((0.30, 0.62, 0.62, '#474A8C'), (-0.34, -0.72, 0.56, '#2C3A6E')):
            for j, kk in enumerate((1.0, 0.72, 0.44)):
                taban = ara(ALT, UST, (cy_ + eh / 2) / eh)
                harita([(cx_ + rr * kk * math.cos(2 * math.pi * q / 40), cy_ + rr * kk * math.sin(2 * math.pi * q / 40)) for q in range(40)],
                       ara(taban, c0, 0.30 + 0.30 * j), 2 + j)
        # durum satiri (sinyal cubuklari ve pil): u298'den beri arayuz cizer (UiRozetKilitDurum.cs: wifi cubuklari ara sira
        # degisir, pil sarjda yesil ve yildirimli); burada yalniz yeri. Eskiden render'a basiliydi (sabit, beyaz).
        ekran_yaz("tel_durum", sag - 0.215, ust - 0.106, sag + 0.012, ust - 0.064, zy)
        # kilit simgesi (adanin altinda): govde + halka
        ky_ = ust - 0.205
        nokta_ek(0.026, ACIK, 0.0, ky_ + 0.024, 9)
        nokta_ek(0.014, ara(ALT, UST, 0.9), 0.0, ky_ + 0.024, 10)
        ek(0.064, 0.048, 0.012, ACIK, 0.0, ky_, 11)
        # tarih ve saat: yalniz yerleri (arayuz yazar)
        ekran_yaz("tel_tarih", -ew / 2 + 0.03, ust - 0.365, ew / 2 - 0.03, ust - 0.265, zy)
        ekran_yaz("tel_saat", -ew / 2 + 0.03, ust - 0.70, ew / 2 - 0.03, ust - 0.39, zy)
        # bildirim kartlari
        kw_, kh_, ara_ = iw + 0.05, 0.25, 0.03
        for i, (simge_renk, tur_) in enumerate((('#FF8A3D', 'op'), ('#2FA866', 'onay'), ('#E8B13A', 'yildiz'))):
            yt_ = ust - 0.80 - i * (kh_ + ara_)                              # kartin ust kenari
            yc = yt_ - kh_ / 2
            ek(kw_ + 0.012, kh_ + 0.012, 0.066, KENAR, 0, yc, 5)
            ek(kw_, kh_, 0.060, KARTR, 0, yc, 6)
            sx_ = -kw_ / 2 + 0.035 + 0.065                                   # uygulama simgesi (0.13 kare)
            ek(0.13, 0.13, 0.034, simge_renk, sx_, yc, 7)
            if tur_ == 'op':
                nokta_ek(0.040, BEYAZ, sx_, yc, 8)
                nokta_ek(0.021, simge_renk, sx_, yc, 9)
            elif tur_ == 'onay':
                sekil([(sx_ - 0.042, yc + 0.002), (sx_ - 0.026, yc + 0.018), (sx_ - 0.010, yc + 0.002), (sx_ + 0.030, yc + 0.042),
                       (sx_ + 0.046, yc + 0.026), (sx_ - 0.010, yc - 0.034)], BEYAZ, 8)
            else:
                sekil([(sx_ + px_, yc + py_ - 0.003) for px_, py_ in star_pts(0.046, 0.020)], BEYAZ, 8)
            ekran_yaz("tel_kart%d" % i, -kw_ / 2, yt_ - kh_, kw_ / 2, yt_, zy)
        # alttaki yuvarlak dugmeler: fener (sol), kamera (sag)
        by_ = -ust + 0.215
        for sx_ in (-1, 1):
            nokta_ek(0.088, KENAR, sx_ * (ew / 2 - 0.175), by_, 5)
            nokta_ek(0.082, KARTR, sx_ * (ew / 2 - 0.175), by_, 6)
        fx = -(ew / 2 - 0.175)
        sekil([(fx - 0.030, by_ + 0.044), (fx + 0.030, by_ + 0.044), (fx + 0.018, by_ + 0.012), (fx - 0.018, by_ + 0.012)], ACIK, 7)   # fener basi
        ek(0.036, 0.052, 0.008, ACIK, fx, by_ - 0.018, 7)                                                                              # fener govdesi
        kx_ = ew / 2 - 0.175
        ek(0.086, 0.060, 0.014, ACIK, kx_, by_ - 0.004, 7)                    # kamera govdesi
        ek(0.034, 0.018, 0.006, ACIK, kx_ - 0.012, by_ + 0.030, 7)            # vizor
        nokta_ek(0.019, KARTR, kx_, by_ - 0.004, 8)                           # mercek
        ek(0.32, 0.016, 0.008, ACIK, 0, -ust + 0.045, 9)                      # ana ekran cizgisi
        ekran_yaz("telefon", -ew / 2, -eh / 2, ew / 2, eh / 2, zy)

    # Rozet masasinda (masaya() icinde: yazilar ve dortgenler arayuze yazilir) kilit ekrani; baska sahnede (kurulum garaji
    # telefonu kendi cercevesinde, yazisiz cizer) eski harita. ekran_turu: 'kilit' | 'harita' ile zorlanabilir.
    if ekran_turu is None:
        ekran_turu = 'kilit' if MASA_CERCEVE[0] is not None else 'harita'
    if ekran_turu == 'kilit':
        kilit_ekrani()
    else:
        harita_ekrani()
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
    ortucu([(-KW / 2, -KH / 2), (KW / 2, -KH / 2), (KW / 2, KH / 2), (-KW / 2, KH / 2)])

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
    ortucu([(x, y + 0.20) for x, y in daire(0.20, 16)])
    ortucu([(x, y - 0.21) for x, y in daire(0.16, 16)])


def ms_para_iki():
    """Banknotlarin ustunde kagit agirligi gibi duran buyuk altin jeton ("OP")."""
    jeton(0.200, 0.036, ('#D2A84C', 0.30), "OP")
    ortucu(daire(0.21, 16))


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
    kesik kahve halkasi (fincan bir ara orada durmus).
    u214: termal kagit enine de hafif cukurlasir (kenarlar ~0.3 mm kalkik: rulodan gelen kivrim); kat yuksekligi 2.2 -> 6
    (kivrik kenarlar ustteki fisin icinden cikmasin); yazilar ~%20 iri (okunsun); fis ortucu() ile ayak izini kaydeder;
    kahve lekesi kahverengi, kenari koyu (kurumus), ici cok soluk, yer yer kopuk (eskisi gri, duz bir halkaydi)."""
    FW = 0.90
    kg = kagit('#F6F3EC', 0.7)
    koyu, gri = baski('#2A2C33'), baski('#70737B')
    KOYU, GRI = '#22242A', '#5E616A'
    taban = 0.004 + 0.006 * kat

    def kivrim(x, y):
        t = max(0.0, y / (FH / 2) - 0.80) / 0.20
        a = max(0.0, -y / (FH / 2) - 0.70) / 0.30
        enine = 0.005 * (abs(x) / (FW / 2)) ** 2
        return taban + enine + ust_kivrim * t ** 2.2 + alt_kivrim * a ** 2.0 + (basamak(x, y) if basamak else 0.0)

    _yukari_bak(kagit_yuzey(FW, FH, kg, kivrim, 12 if basamak else 10, max(24, int(round(FH * 23)))))
    ortucu([(-FW / 2, -FH / 2), (FW / 2, -FH / 2), (FW / 2, FH / 2), (-FW / 2, FH / 2)])
    z = taban + 0.0015
    ust = FH / 2

    def yz(kod, boy, renk, x, y, hiza='LEFT', kalin=False, metin="", en=0.0):
        if gorunen is None or gorunen[0] <= y <= gorunen[1]:
            yaz(kod, boy, renk, x, y, z + kivrim(x, y) - taban, hiza, kalin, 0.0, metin, 0.92, en)

    def duz_parca(w, h, mat, x, y):
        """Basili duz parca (cizgi, barkod cubugu): kagidin o noktadaki yuksekligine oturur."""
        return duz(box((w, h, 0.0006), mat, (x, y, kivrim(x, y) + 0.0015), bevel=0.0))

    yz("", 0.100, KOYU, 0, ust - 0.235, 'CENTER', True, "Order Please", en=0.80)
    yz(no[0], 0.052, GRI, 0, ust - 0.345, 'CENTER', False, no[1], en=0.80)
    y = ust - 0.470
    for kod, metin, tutar in satirlar:
        yz(kod, 0.052, KOYU, -0.38, y, 'LEFT', False, metin, en=0.48)
        yz("", 0.052, KOYU, 0.38, y, 'RIGHT', False, tutar)
        y -= 0.100
    yc = y + 0.030                                   # ayrac cizgisi
    duz_parca(0.76, 0.005, gri, 0, yc)
    yz("toplam", 0.064, KOYU, -0.38, yc - 0.078, 'LEFT', True, en=0.38)
    yz("", 0.064, KOYU, 0.38, yc - 0.078, 'RIGHT', True, toplam)
    if afiyet:
        yz("afiyet", 0.050, GRI, 0, yc - 0.185, 'CENTER', False, en=0.78)
    if barkod and yc - 0.385 - 0.08 > -ust + 0.05:
        rng = random.Random(tohum)
        x = -0.30
        while x < 0.30:
            w = rng.choice((0.006, 0.006, 0.012, 0.018))
            duz_parca(w, 0.16, koyu, x + w / 2, yc - 0.385)
            x += w + rng.choice((0.006, 0.010, 0.014))
    if leke:
        lx, ly, lr = leke

        def lh(r, kay):
            return [(lx + r * (1 + 0.02 * math.sin(4 * a + kay) + 0.01 * math.sin(9 * a + kay)) * math.cos(a),
                     ly + r * (1 + 0.02 * math.sin(4 * a + kay) + 0.01 * math.sin(9 * a + kay)) * math.sin(a))
                    for a in (2 * math.pi * i / 96 for i in range(96))]
        zl = kivrim(lx, ly) + 0.0022
        duz(ring_prism(lh(lr, 0.5), lh(lr - 0.022, 1.1), 0.0005, baski('#7A4A26', 0.7, 0.42, 0.65, 9.0),
                       loc=(0, 0, zl), rot=(math.pi / 2, 0, 0), bevel=0.0))
        duz(prism(lh(lr - 0.02, 2.0), 0.0004, baski('#9A6A3E', 0.7, 0.08, 0.7, 4.0), loc=(0, 0, zl - 0.0004), rot=(math.pi / 2, 0, 0), bevel=0.0))


def ms_fis():
    """Fincanin altindaki uzun fis (5.8 x 12 cm): ust ucu ruloya dogru kivrik, alt yarisinin ustunde fincan durur
    (masa_ciz). Fislerin en ustteki: yazilarinin hepsi gorunur (barkodun alt yarisi fincanin altinda)."""
    fis_ciz(1.90, ("fis_no", ""), (("", "2 × Burger", "€13.8"), ("fis_ayran", "", "€2.6"), ("fis_teslimat", "", "€1.5")), "€17.9", kat=2,
            ust_kivrim=0.05)


def ms_fis_kisa():
    """Telefonun altindaki kisa fis (pizza siparisi): ust ucu telefonun alt kenarinin altinda (telefon ustune biner, golgesi
    fise duser), alt ucu hafif kivrik."""
    fis_ciz(1.25, ("", "#4831 · 13:05"), (("", "1 × Pizza", "€9.9"), ("fis_teslimat", "", "€1.5")), "€11.4", kat=1,
            ust_kivrim=0.0, alt_kivrim=0.05, afiyet=False, barkod=False, tohum=8)


def ms_fis_kivrik():
    """Fincanin solunda, ustu fincanin ve uzun fisin altinda kalan, alt ucu ruloya donmus fis (doner siparisi). Ortulen
    yazilari arayuz cizmez (ortucu()). u214: kahve halkasi kalkti (gri halka yazilarin ustunde garip duruyordu)."""
    fis_ciz(1.15, ("", "#4826 · 12:18"), (("", "1 × Döner", "€7.2"), ("fis_ayran", "", "€2.6")), "€9.8", kat=0,
            ust_kivrim=0.0, alt_kivrim=0.11, afiyet=False, barkod=False, tohum=13)


# ------------------------------------------------------------------ u214: boru, serit ve yeni masa esyalari
def _catmull(P, k, kapali):
    """Catmull-Rom: noktalar arasina k ara nokta (yumusak kablo / tel / kayis)."""
    out = []
    n = len(P)
    for i in (range(n) if kapali else range(n - 1)):
        p0 = P[i - 1] if (kapali or i > 0) else P[i]
        p1, p2 = P[i], P[(i + 1) % n]
        p3 = P[(i + 2) % n] if (kapali or i + 2 < n) else p2
        for j in range(k):
            t = j / float(k)
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2.0 * p1) + (p2 - p0) * t + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2 + (3.0 * p1 - p0 - 3.0 * p2 + p3) * t3))
    if not kapali:
        out.append(P[-1])
    return out


def boru_yol(pts, r, mat, kapali=False, segs=12, yumusat=0, basik=1.0, name="Boru"):
    """pts [(x, y, z), ...] boyunca r yaricapli boru (kablo, tel, lastik bant, biye). yumusat: noktalar arasina Catmull-Rom
    ara nokta sayisi; kapali: halka; basik: kesitin dunya z'sindeki olcegi (masada yatan yassi lastik / kayis). Cerceve
    paralel tasima ile (boru kendi etrafinda burulmaz); halkada dikis kesiti en yakin eslemeyle kapanir."""
    P = [Vector(p) for p in pts]
    if yumusat > 0:
        P = _catmull(P, int(yumusat), kapali)
    n = len(P)
    if n < 2:
        return None
    bm = bmesh.new()
    halkalar = []
    x_once = None
    for i in range(n):
        a, b = (P[i - 1], P[(i + 1) % n]) if kapali else (P[max(0, i - 1)], P[min(n - 1, i + 1)])
        t = b - a
        t = t.normalized() if t.length > 1e-9 else Vector((1.0, 0.0, 0.0))
        ref = x_once if x_once is not None else (Vector((0.0, 0.0, 1.0)) if abs(t.z) < 0.9 else Vector((1.0, 0.0, 0.0)))
        x = ref - t * ref.dot(t)
        x = x.normalized() if x.length > 1e-6 else t.orthogonal().normalized()
        y = t.cross(x)
        x_once = x
        halka = []
        for k in range(segs):
            a_ = 2 * math.pi * k / segs
            o = (x * math.cos(a_) + y * math.sin(a_)) * r
            o.z *= basik
            halka.append(bm.verts.new(P[i] + o))
        halkalar.append(halka)
    for i in range(n if kapali else n - 1):
        h1, h2 = halkalar[i], halkalar[(i + 1) % n]
        kay = 0
        if kapali and i == n - 1:   # dikis: en yakin kose eslemesi
            kay = min(range(segs), key=lambda o: sum((h1[k].co - h2[(k + o) % segs].co).length for k in range(segs)))
        for k in range(segs):
            bm.faces.new((h1[k], h1[(k + 1) % segs], h2[(k + 1 + kay) % segs], h2[(k + kay) % segs]))
    if not kapali:
        bm.faces.new(halkalar[0][::-1])
        bm.faces.new(halkalar[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return finish(bm, name, mat, (0, 0, 0), (0, 0, 0), 0.0)


def serit_yol(pts, en, mat, z=0.0, name="Serit"):
    """XY duzleminde pts [(x, y), ...] boyunca 'en' genisliginde yassi serit (murekkep cizgisi, boyun askisi). z: sabit ya da
    z(x, y) (kivrik kagidin ustu). Yuzu +z'ye bakar, duz golgelenir."""
    bm = bmesh.new()
    sol, sag = [], []
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L * en / 2, dx / L * en / 2
        for (px, py), lst in (((x + nx, y + ny), sol), ((x - nx, y - ny), sag)):
            lst.append(bm.verts.new((px, py, z(px, py) if callable(z) else z)))
    for i in range(n - 1):
        bm.faces.new((sol[i], sag[i], sag[i + 1], sol[i + 1]))
    ob = finish(bm, name, mat, (0, 0, 0), (0, 0, 0), 0.0)
    return duz(_yukari_bak(ob))


def el_yazisi(x0, y0, w, h, tohum):
    """Tukenmezle karalanmis bir satir (okunmayan, dile bagli olmayan el yazisi): sola yatik, boyu degisen dalgalar."""
    rng = random.Random(tohum)
    pts = []
    n = int(w / 0.012)
    for i in range(n + 1):
        t = i / float(n)
        f = 2 * math.pi * t * w / 0.055
        pts.append((x0 + w * t + 0.010 * math.sin(f * 0.5), y0 + h * (0.45 * math.sin(f) + 0.18 * math.sin(f * 2.3 + rng.uniform(0, 3)))))
    return pts


# ------------------------------------------------------------------ u214: arayuz yazilarinin ortulmesi
# Yazilar render'da degil, arayuzde resmin USTUNE cizilir (yaz()): ustune baska bir esya (telefon, fincan, kablo, ust fis, kutu,
# sumen) binen bir yazi arayuzde yine de en ustte gorunur (u212'de fincanin altindaki fisin yazisi kutunun cercevesinin, sumenin
# ve telefonun ustunden okunuyordu). Her esya ayak izini ortucu() ile kaydeder (kat: ust uste binme sirasi; masa_ciz'deki
# tablo); yazilari_kaydet() kendi esyasindan daha ust kattaki bir ortucunun altina dusen yaziyi atar.
ORTUCULER = []


def ortucu(pts, z=0.0, kat=None):
    """masaya() cercevesinde yerel cokgen [(x, y), ...] (z: masadan yukseklik). masaya() disinda hicbir sey yapmaz."""
    c = MASA_CERCEVE[0]
    if c is None:
        return
    S, px, pz, aci, yuk, kat0 = c
    t = (Y_MASA - yuk - z) + D
    out = []
    for x, y in pts:
        wx = px + x * math.cos(aci) + y * math.sin(aci)
        wz = pz - x * math.sin(aci) + y * math.cos(aci)
        out.append(((wx / t - S['sol']) / S['Tw'], (S['ust'] - wz / t) / S['Th']))
    ORTUCULER.append((kat0 if kat is None else kat, out))


def _icinde(p, poli):
    x, y = p
    ic = False
    n = len(poli)
    for i in range(n):
        x1, y1 = poli[i]
        x2, y2 = poli[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / ((y2 - y1) or 1e-12):
            ic = not ic
    return ic


# kod'lu yazilarin Turkce hali: arayuzde ne kadar yer tutacaginin tahmini (ortulme denetimi icin; ceviri daha uzunsa 'en'e
# sigdirilir, o da sinir olarak kullanilir)
TAHMIN = {"tel_varis": "Tahmini varış", "tel_sure": "8 dk", "tel_musteri": "Müşteri", "tel_km1": "1,4 km", "tel_km2": "2,1 km",
          "hizmet": "Kurye ve teslimat hizmetleri", "fatura": "FATURA", "tarih": "12.03.2026", "vade": "26.03.2026",
          "vergi_no": "Vergi No: 482 019 3371", "fatura_no": "Fatura No", "tarih_etiket": "Tarih", "son_odeme": "Son ödeme",
          "birim": "Birim fiyat", "odeme": "Ödeme:", "tesekkur": "Teşekkür ederiz!", "alici": "Alıcı", "sirket": "Swift Courier",
          "aciklama": "Açıklama", "adet": "Adet", "tutar": "Tutar", "kalem_kira": "Ofis kirası", "kalem_maas": "Maaş",
          "kalem_komisyon": "Komisyon", "kalem_vergi": "Vergi", "ara_toplam": "Ara toplam", "kdv": "KDV %20", "toplam": "TOPLAM",
          "odendi": "ÖDENDİ", "fis_no": "#4827 · 19:42", "fis_ayran": "1 × Ayran", "fis_teslimat": "Teslimat ücreti",
          "afiyet": "Afiyet olsun!", "kimlik_kurye": "KURYE", "kimlik_gecerlilik": "Geçerlilik 12/28"}


def _yazi_ortuluyor(y, Sw, Sh):
    boy = y['boy'] * Sh
    m = y.get('metin') or TAHMIN.get(y.get('kod', ''), "x" * 12)
    if m.startswith("€"):
        m = m[1:] + ",00 €"
    w = len(m) * boy * (0.60 if y.get('kalin') else 0.55)
    if y.get('en', 0) > 0:
        w = min(w, y['en'] * Sw)
    x0 = {0: 0.0, 1: -0.5, 2: -1.0}[y.get('hiza', 0)] * w
    a = math.radians(y.get('aci', 0.0))
    dx, dy = math.cos(a), math.sin(a)
    px, py = -dy, dx
    cx, cy = y['x'] * Sw, y['y'] * Sh
    noktalar = []
    for i in range(7):
        s = x0 + w * i / 6.0
        for j in (-0.38, 0.0, 0.38):
            q = j * boy
            noktalar.append(((cx + dx * s + px * q) / Sw, (cy + dy * s + py * q) / Sh))
    kat = y.get('kat', 0)
    for k, poli in ORTUCULER:
        if k > kat and any(_icinde(p, poli) for p in noktalar):
            return True
    return False


# ------------------------------------------------------------------ u214: yeni masa esyalari
def ms_tukenmez(L=2.15):
    """Tukenmez kalem (14 cm), masada yatar, ucu yerel +x'te: lacivert govde, krom arka kapak ve basma dugmesi, yandaki krom
    klips (masaya degen taraf), siyah kaucuk tutma yeri (ince oluklar), krom koni uc ve bilye; govdede beyaz "ORDER PLEASE"."""
    R = 0.066
    ax = _eksene((1.0, 0.0, 0.0))
    krom = metal('#D3D7DD', 0.16, None, 0.5)
    x0 = -L / 2

    def parca(prof, mat, segs=40):
        return lathe([(r, s) for r, s in prof], mat, (x0, 0.0, R), ax, sub=1, segs=segs)

    parca([(0.0, 0.10), (0.038, 0.10), (0.040, 0.06), (0.040, 0.015), (0.030, 0.0), (0.0, 0.0)], krom)
    parca([(0.0, 0.24), (0.064, 0.24), (0.066, 0.20), (0.062, 0.12), (0.050, 0.10), (0.0, 0.10)], krom)
    parca([(0.0, L - 0.60), (0.064, L - 0.60), (0.066, L - 0.66), (R, 0.26), (0.064, 0.24), (0.0, 0.24)], plastik('#1E2F5E', 0.28, 0.6))
    parca([(0.0, L - 0.15), (0.058, L - 0.15), (0.062, L - 0.20), (0.062, L - 0.56), (0.064, L - 0.60), (0.0, L - 0.60)], plastik('#17181C', 0.7))
    for k in range(6):
        torus(0.0625, 0.004, plastik('#0D0E10', 0.8), (x0 + L - 0.22 - k * 0.055, 0.0, R), axis='X', seg=32, rseg=6)
    parca([(0.0, L - 0.012), (0.012, L - 0.012), (0.030, L - 0.06), (0.055, L - 0.13), (0.058, L - 0.15), (0.0, L - 0.15)], krom)
    sph(0.008, metal('#9EA3AA', 0.2, None, 0.0), (x0 + L - 0.006, 0.0, R))
    klips = [(x0 + 0.16, R * 0.9, R), (x0 + 0.20, R + 0.026, R * 0.9), (x0 + 0.62, R + 0.024, R * 0.75), (x0 + 0.68, R + 0.010, R * 0.70)]
    boru_yol(klips, 0.014, krom, segs=10, yumusat=4, basik=1.0)
    sph(0.02, krom, (x0 + 0.68, R + 0.008, R * 0.70))
    yazi("ORDER PLEASE", 0.042, plastik('#F4F1EA', 0.5), x0 + 0.40, 0.0, 2 * R + 0.0006, 'LEFT', True)
    ortucu(yuvarlak_dikdortgen(L, 0.16, 0.07, 3))


NOT_BASKI = [None]        # notun ustunde yatan kalemin ekseni, notun yerel cercevesinde: (x0, y0, x1, y1, yaricap); masa_ciz yazar


def ms_yapiskan_not():
    """Yapiskan not (7.6 cm kare, sari): ustteki yapiskan serit masaya yapisik, serbest alt kenar yukari kivrilmis. Ustunde
    mavi tukenmezle karalanmis kisa bir liste (kutu, tik, okunmayan el yazisi satirlari; dile bagli yazi yok) ve kosede
    daire icine alinmis bir unlem.
    Kalem: tukenmez notun kivrik alt kenarinin uzerinden geciyor; kagit orada 4.8 mm'ye kadar kalktigi icin kalemin (govdesi
    masadan 0 - 8.6 mm) ICINDEN geciyordu. Kalem kagidi bastirir: kalemin ekseni (NOT_BASKI; masa_ciz iki esyanin yerinden
    hesaplar) cevresinde kivrim sifira iner (eksenden yaricap kadar tam duz, sonraki 0.30 birimde yumusakca eski kivrimina
    doner). Kalem kagidin ustunde (masa_ciz: 0.0045 yukarida; kagit 0.002, murekkep 0.0029), kagit kalemin iki yaninda kalkar."""
    w = h = 1.17
    bk = NOT_BASKI[0]

    def baski_k(x, y):
        """Kalemin bastirdigi yerde 0, uzaginda 1 (kivrimin carpani)."""
        if bk is None:
            return 1.0
        ax, ay, bx, by, rr = bk
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / ((dx * dx + dy * dy) or 1e-9)))
        d = math.hypot(x - (ax + t * dx), y - (ay + t * dy))
        q = min(1.0, max(0.0, (d - rr) / 0.30))
        return q * q * (3.0 - 2.0 * q)

    def fz(x, y):
        s = max(0.0, (-y / (h / 2)) - 0.15) / 0.85
        return 0.002 + (0.075 * s ** 2.4 + 0.006 * (x / (w / 2)) ** 2 * s) * baski_k(x, y)
    _yukari_bak(kagit_yuzey(w, h, kagit('#F4DC5C', 0.78), fz, 44, 44, name="Not"))
    murekkep = baski('#23408E', 0.5)
    zf = lambda x, y: fz(x, y) + 0.0009
    for i, yy in enumerate((0.30, 0.06, -0.18)):
        x = -0.40
        kutu = [(x, yy - 0.05), (x + 0.10, yy - 0.05), (x + 0.10, yy + 0.05), (x, yy + 0.05), (x, yy - 0.05)]
        serit_yol(kutu, 0.012, murekkep, zf)
        if i < 2:
            serit_yol([(x + 0.015, yy), (x + 0.045, yy - 0.04), (x + 0.12, yy + 0.08)], 0.016, murekkep, zf)
        serit_yol(el_yazisi(x + 0.16, yy, 0.42 - 0.08 * i, 0.07, 30 + i), 0.010, murekkep, zf)
    halka = [(0.30 + 0.09 * math.cos(2 * math.pi * k / 30), -0.40 + 0.09 * math.sin(2 * math.pi * k / 30) + 0.006 * k / 30) for k in range(32)]
    serit_yol(halka, 0.012, murekkep, zf)
    serit_yol([(0.30, -0.36), (0.30, -0.42)], 0.018, murekkep, zf)
    serit_yol([(0.30, -0.448), (0.30, -0.452)], 0.02, murekkep, zf)
    ortucu(yuvarlak_dikdortgen(w, h, 0.01, 2))


def _anahtar(uzun, mat, tohum):
    """Duz anahtar (yerel x boyunca; delik merkezi 0, 0): yuvarlak bas, ortasinda delik, dili tirtilli."""
    rng = random.Random(tohum)
    ring_prism([(x + 0.06, y) for x, y in daire(0.15, 40)], daire(0.04, 40), 0.03, mat, loc=(0.0, 0.0, 0.015), rot=(math.pi / 2, 0, 0), bevel=0.006)
    dil = [(0.12, 0.05), (0.18, 0.05), (0.20, 0.07), (0.24, 0.07), (0.26, 0.05), (uzun, 0.05), (uzun + 0.05, 0.0)]
    x = uzun
    while x > 0.30:
        d = rng.choice((0.02, 0.035, 0.05))
        dil.append((x - 0.02, -0.05 - d))
        dil.append((x - 0.05, -0.05))
        x -= 0.07
    dil += [(0.26, -0.05), (0.24, -0.07), (0.20, -0.07), (0.18, -0.05), (0.12, -0.05)]
    duz(prism([(px, -py) for px, py in dil], 0.026, mat, loc=(0.0, 0.0, 0.015), rot=(math.pi / 2, 0, 0), bevel=0.004), 30.0)
    duz(box((uzun - 0.30, 0.012, 0.004), metal('#6E6F72', 0.5, None, 0.2), (0.16 + (uzun - 0.30) / 2 + 0.12, 0.0, 0.0305), bevel=0.0))


def ms_anahtarlar():
    """Anahtarlik: celik halka, iki anahtar (pirinc ve nikel, farkli dis), deri etiket (metal kuslu, damgali "OP"). Anahtarlar
    sola (kadrajin kenarina), etiket asagi sarkar: fislerin yazilarinin ustune binmez."""
    torus(0.17, 0.014, metal('#B9BEC5', 0.22, None, 0.5), (0.0, 0.0, 0.014), seg=48, rseg=10)
    torus(0.17, 0.014, metal('#B9BEC5', 0.22, None, 0.5), (0.008, 0.004, 0.030), seg=48, rseg=10)   # ikinci tur
    for a, uzun, mat, dz, t in ((2.84, 0.62, metal('#C9A55A', 0.30, 'X', 0.6), 0.0, 3), (3.64, 0.55, metal('#C3C8CE', 0.26, 'X', 0.6), 0.03, 7)):
        cx, cy = 0.17 * math.cos(a), 0.17 * math.sin(a)
        altta((cx, cy, dz), (0.0, 0.0, a), lambda uzun=uzun, mat=mat, t=t: _anahtar(uzun, mat, t))
    a = -2.0
    cx, cy = 0.17 * math.cos(a), 0.17 * math.sin(a)

    def etiket():
        deri_ = sumen_deri('#6B3A1E', 0.5)
        duz_levha(0.48, 0.22, 0.10, 0.03, deri_, (0.34, 0.0, 0.0), bevel=0.01)
        torus(0.035, 0.012, metal('#C9A55A', 0.25, None, 0.6), (0.15, 0.0, 0.032), seg=24, rseg=8)
        yazi("OP", 0.10, baski('#3A1E0E', 0.7), 0.38, 0.0, 0.0315, 'CENTER', True)
        torus(0.05, 0.008, metal('#B9BEC5', 0.22, None, 0.5), (0.06, 0.0, 0.01), seg=24, rseg=6)
    altta((cx, cy, 0.0), (0.0, 0.0, a), etiket)
    ortucu(daire(0.22, 16))
    for a, d0, d1 in ((2.84, -0.10, 0.70), (3.64, -0.10, 0.63), (-2.0, 0.02, 0.60)):   # anahtarlar ve etiket
        c, s_ = math.cos(a), math.sin(a)
        ortucu([(0.17 * c + d * c - e * s_, 0.17 * s_ + d * s_ + e * c) for d, e in ((d0, -0.15), (d1, -0.13), (d1, 0.13), (d0, 0.15))])


def duz_cokgenler(cokgenler, mat, z, name="Cokgenler"):
    """Tek mesh'te cok sayida duz cokgen (askidaki cilekler, dikis): [[(x, y), ...], ...], XY duzleminde, z'de, +z'ye bakar
    (saat yonunde verilen cokgen cevrilir). Icbukey cokgen de olur (yaprak yildizi)."""
    bm = bmesh.new()
    for pts in cokgenler:
        if len(pts) < 3:
            continue
        alan = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
        if alan < 0:
            pts = pts[::-1]
        try:
            bm.faces.new([bm.verts.new((x, y, z)) for x, y in pts])
        except Exception:
            pass
    return duz(finish(bm, name, mat, (0, 0, 0), (0, 0, 0), 0.0))


def pvc(alfa=0.10, puruz=0.07, renk='#9FB0B8'):
    """Seffaf yumusak PVC (kart kilifi): cok parlak, neredeyse tamamen saydam katman (Alpha: golge isinlari gecer, alttaki
    kart kararmaz; cam / transmission kullanilsaydi kostik kapali oldugu icin kilif karta koyu golge dusururdu). Hafif
    dalgali yuzey (yansima duz bir ayna gibi degil, yumusak plastik gibi kirilir). alfa buyudukce buzlu (kaynak dikisi)."""
    k = ('pvc', alfa, puruz, renk)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Rk_pvc", renk)
    b.inputs["Roughness"].default_value = puruz
    set_in(b, ("Specular IOR Level", "Specular"), 0.5)
    set_in(b, ("Coat Weight", "Clearcoat"), 1.0)
    set_in(b, ("Coat Roughness", "Clearcoat Roughness"), 0.04)
    set_in(b, ("Alpha",), alfa)
    try:
        dalga = _gurultu(nt, _koord(nt, (1.0, 1.0, 1.0)), 2.6, 2.0, 0.5)
        _kabartma(nt, b, dalga, 0.06, 0.02, True)
    except Exception as e:
        log("pvc dalgasi kurulamadi (duz):", e)
    _MATS[k] = m
    return m


def hologram():
    """Hologram folyosu (kimlikteki guvenlik seridi ve muhru): metalik, rengi yuzey boyunca gokkusagi gibi doner (uc kanalda
    120 derece kaymis sinus; bakis acisiyla da kayar). Dugum kurulamazsa duz gumus folyo."""
    k = ('hologram',)
    if k in _MATS:
        return _MATS[k]
    m, nt, b, col = _yeni_mat("Rk_hologram", '#C9D4E0')
    b.inputs["Roughness"].default_value = 0.22
    set_in(b, ("Metallic",), 1.0)
    try:
        tc = _d(nt, "ShaderNodeTexCoord")
        ay = _d(nt, "ShaderNodeSeparateXYZ")
        _bag(nt, tc.outputs["Object"], ay.inputs["Vector"])
        t = _islem(nt, 'ADD', _islem(nt, 'MULTIPLY', ay.outputs["X"], 46.0), _islem(nt, 'MULTIPLY', ay.outputs["Z"], 27.0))
        lw = _d(nt, "ShaderNodeLayerWeight", {"Blend": 0.5})
        t = _islem(nt, 'ADD', t, _islem(nt, 'MULTIPLY', lw.outputs["Facing"], 6.0))
        cc = _d(nt, "ShaderNodeCombineColor")
        for i, faz in enumerate((0.0, 2.094, 4.189)):
            _bag(nt, _aralik(nt, _islem(nt, 'SINE', _islem(nt, 'ADD', t, faz)), -1.0, 1.0, 0.38, 1.0), cc.inputs[i])
        _bag(nt, cc.outputs[0], b.inputs["Base Color"])
    except Exception as e:
        log("hologram rengi kurulamadi (duz gumus):", e)
    _MATS[k] = m
    return m


def _yol_olc(yol):
    """Kirik cizginin birikimli uzunluklari ([0, ..., toplam])."""
    kum = [0.0]
    for (x0, y0), (x1, y1) in zip(yol, yol[1:]):
        kum.append(kum[-1] + math.hypot(x1 - x0, y1 - y0))
    return kum


def _yol_nokta(yol, kum, d, yanal=0.0):
    """Yol boyunca d uzakligindaki nokta, 'yanal' kadar sola (gidis yonune gore) kaydirilmis: (x, y, gidis acisi)."""
    d = max(0.0, min(kum[-1], d))
    i = 0
    while i < len(kum) - 2 and kum[i + 1] < d:
        i += 1
    (x0, y0), (x1, y1) = yol[i], yol[i + 1]
    L = (kum[i + 1] - kum[i]) or 1e-9
    k = (d - kum[i]) / L
    tx, ty = (x1 - x0) / L, (y1 - y0) / L
    return (x0 + (x1 - x0) * k - ty * yanal, y0 + (y1 - y0) * k + tx * yanal, math.atan2(ty, tx))


def aski_ciz(yol, en=0.30, z=0.006, tohum=23):
    """Cilek desenli dokuma boyun askisi (yol: [(x, y), ...] orta cizgi; XY duzleminde yatar). Acik pembe dokuma zemin
    (kumas: orgu kabartmasi), iki kenarda bir ton koyu pembe kenar orgusu ve icinde beyaz iplikle kesik dikis; zeminde kucuk,
    sik, her biri baska acida duran kirmizi cilekler: govde (asagi dogru sivrilen), ustunde bes yaprakli yesil canak, kisa sap,
    acik sari cekirdekler. Desen dokunmus gibi dursun diye cilekler de dokuma malzemeden ve zeminin hemen ustunde (0.05 mm)
    ayri duz cokgenler: goruntu dokusu / UV yok, her boyda keskin. Desen askinin kivrimini izler (cilekler yol boyunca iki /
    bir / iki dizilir). Ozgun desen: gercek bir markanin askisi degil."""
    PEMBE, KENAR, KIRMIZI, YAPRAK, SAP, CEKIRDEK, DIKIS = '#F6C6D4', '#EBA1BA', '#D2202E', '#3E9A44', '#2C7434', '#F7E28E', '#FFF6F8'
    rng = random.Random(tohum)
    kum = _yol_olc(yol)
    L = kum[-1]
    serit_yol(yol, en, kumas(PEMBE, 0.85), z, name="Aski")
    N = max(8, int(L / 0.04))
    for s_ in (-1, 1):   # kenar orgusu
        serit_yol([_yol_nokta(yol, kum, L * i / N, s_ * (en / 2 - 0.012))[:2] for i in range(N + 1)], 0.024, kumas(KENAR, 0.85), z + 0.0004, name="AskiKenar")
    dikis = []
    d = 0.02
    while d < L - 0.03:   # kesik dikis: 0.028 iplik, 0.022 bosluk
        for s_ in (-1, 1):
            p, q = _yol_nokta(yol, kum, d, s_ * (en / 2 - 0.031)), _yol_nokta(yol, kum, d + 0.028, s_ * (en / 2 - 0.031))
            nx, ny = -math.sin(p[2]) * 0.0045, math.cos(p[2]) * 0.0045
            dikis.append([(p[0] - nx, p[1] - ny), (q[0] - nx, q[1] - ny), (q[0] + nx, q[1] + ny), (p[0] + nx, p[1] + ny)])
        d += 0.05
    duz_cokgenler(dikis, baski(DIKIS, 0.8), z + 0.0016, name="AskiDikis")
    # cilek (yerel: boy ~1, ucu asagida; (0, 0) govdenin ortasi)
    GOVDE = [(0.0, -0.62), (0.20, -0.50), (0.38, -0.25), (0.46, 0.02), (0.42, 0.24), (0.28, 0.36), (0.10, 0.39), (0.0, 0.35),
             (-0.10, 0.39), (-0.28, 0.36), (-0.42, 0.24), (-0.46, 0.02), (-0.38, -0.25), (-0.20, -0.50)]
    CANAK = [(x, 0.33 + y * 0.6) for x, y in star_pts(0.31, 0.11, 5)]
    SAPI = [(-0.035, 0.40), (0.035, 0.40), (0.065, 0.63), (-0.005, 0.63)]
    TOHUM = [(-0.17, 0.10), (0.17, 0.12), (0.0, -0.06), (-0.14, -0.26), (0.13, -0.24), (0.02, -0.42)]
    govdeler, canaklar, saplar, cekirdekler = [], [], [], []
    d, sira = 0.07, 0
    while d < L - 0.03:
        for yanal in ((-0.060, 0.060) if sira % 2 == 0 else (0.0,)):
            cx, cy, _a = _yol_nokta(yol, kum, d + rng.uniform(-0.008, 0.008), yanal + rng.uniform(-0.008, 0.008))
            aci = rng.uniform(0.0, 2 * math.pi)
            b_ = 0.072 * rng.uniform(0.90, 1.08)
            c_, s2 = math.cos(aci) * b_, math.sin(aci) * b_
            cevir = lambda pts: [(cx + px * c_ - py * s2, cy + px * s2 + py * c_) for px, py in pts]
            govdeler.append(cevir(GOVDE))
            canaklar.append(cevir(CANAK))
            saplar.append(cevir(SAPI))
            for tx, ty in TOHUM:
                cekirdekler.append(cevir([(tx - 0.028, ty - 0.040), (tx + 0.028, ty - 0.040), (tx + 0.028, ty + 0.040), (tx - 0.028, ty + 0.040)]))
        d += 0.062
        sira += 1
    duz_cokgenler(govdeler, kumas(KIRMIZI, 0.75), z + 0.0008, name="AskiCilek")
    duz_cokgenler(saplar, kumas(SAP, 0.8), z + 0.0010, name="AskiSap")
    duz_cokgenler(canaklar, kumas(YAPRAK, 0.8), z + 0.0012, name="AskiYaprak")
    duz_cokgenler(cekirdekler, baski(CEKIRDEK, 0.7), z + 0.0012, name="AskiCekirdek")
    log("aski: %.2f birim, %d cilek" % (L, len(govdeler)))


# Yaka karti oyuncunun sirketinin renklerinde (ms_kimlik, kimlik_katmanlari): sirket rengine boyanacak parcalar render'da notr
# gri; arayuz, sahneden kesilmis gri tonlu katmani sirketin rengiyle carpar (kurulum_sahne.py'deki katmanlarla ayni yontem).
KIMLIK_ANA, KIMLIK_IKINCIL = [], []   # ana / ikinci renge boyanacak nesneler
KIMLIK_SAYDAM = []                    # kartin onundeki saydam parcalar (kilifin on yuzu, yansima): maske cizilirken gizlenir
KATMANLAR = []                        # yazilan katmanlar (yazilar.json > katmanlar): kod, renk (0 ana, 1 ikinci), x0, y0, x1, y1
KATMAN_KAZANC = {}                    # katman dosyasi -> parlaklik carpani (armanin isigi ana katmanla ayni carpani kullanir)


def boyanir(gri=0.80, puruz=0.5, tur='baski'):
    """Sirket rengine boyanacak parcanin malzemesi: NOTR gri (renk yok; arayuz katmani sirket rengiyle carpar, isik ve golge
    render'dan kalir). gri: 0-1 parlaklik (ayni katmanda bir parca digerinden acik / koyu dursun diye: bant 0.80, serit 0.96,
    fermuar 0.52); tur: 'baski' (karta basili murekkep) | 'plastik' (kilifin vinil kenari)."""
    g = max(0, min(255, int(round(gri * 255))))
    renk = '#%02X%02X%02X' % (g, g, g)
    return plastik(renk, puruz, 0.25) if tur == 'plastik' else baski(renk, puruz)


def kimlik_portre_sekilleri(fc, fy0):
    """Yaka kartindaki vesikaligin OZGUN kurye karakteri (AYAR kimlik_portre='ozgun'): duz, ust uste basili sekiller.
    Karakter oyunun kendisine ait; hicbir gercek kisiye, oyuncuya ya da film / dizi / oyun karakterine benzetilmedi:
    genc yetiskin, solgun ten, daginik ve yukari taranmis hacimli koyu kahve sac (tepede duzensiz tutamlar), duz ve hafif
    alcak kaslar, ust kapagi duz sakin gozler, duz agiz (ciddi, sakin bakis); onu acik kurye montunun (sirketin ana rengi)
    altinda antrasit, sifir yaka tisort.
    fc: vesikaligin yatay ortasi, fy0: alt kenari (kart koordinati; vesikalik 0.34 x 0.42). Saf Python (bpy yok):
    Tools/kimlik_portre_onizleme.py ayni fonksiyonu bu dosyadan okuyup PIL ile 2B taslagini cizer.
    -> [(ad, noktalar, renk, kat, grup)]: renk '#RRGGBB' (basili murekkep) ya da 0-1 gri (sirket rengine boyanir: boyanir());
    kat ust uste sira (ms_kimlik > bas; 2 - 7.5: kilifin on yuzunun altinda kalir); grup 'A' (sirketin ana rengi) ya da None."""
    hy = fy0 + 0.255                                   # basin ortasi (cene hy - 0.070, sacin tepesi hy + 0.132)
    TEN, TEN_GOLGE, BOYUN, KULAK = '#ECD6C6', '#C9A593', '#DDC0AE', '#E0C5B3'
    SAC, SAC_ARKA, SAC_ISIK = '#33221A', '#261913', '#523828'
    TISORT, TISORT_YAKA, GOZ, KAS, AGIZ = '#1C1D22', '#2C2E35', '#1E1A1A', '#2B1D17', '#9A6A5E'

    def g(pts):                                        # govde: fy0'a gore
        return [(fc + px, fy0 + py) for px, py in pts]

    def b(pts):                                        # bas: basin ortasina gore
        return [(fc + px, hy + py) for px, py in pts]

    def el(cx, cy, rx, ry, a0=0.0, a1=360.0, n=24):
        kapali = abs(a1 - a0) >= 360.0
        return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
                for i in range(n if kapali else n + 1)]

    def ayna(pts):
        return [(-px, py) for px, py in reversed(pts)]

    S = []
    # --- govde: mont (sirket rengi), onu acik; icinde antrasit tisort; montun yakalari bir ton koyu
    mont = [(-0.155, 0.012), (0.155, 0.012), (0.155, 0.062), (0.142, 0.108), (0.110, 0.138), (0.056, 0.158),
            (-0.056, 0.158), (-0.110, 0.138), (-0.142, 0.108), (-0.155, 0.062)]
    S.append(("mont", g(mont), 0.80, 2, 'A'))
    S.append(("tisort", g([(-0.030, 0.012), (0.030, 0.012), (0.050, 0.158), (-0.050, 0.158)]), TISORT, 3, None))
    yaka_sol = [(-0.050, 0.158), (-0.074, 0.152), (-0.058, 0.092), (-0.030, 0.012), (-0.022, 0.012), (-0.038, 0.100)]
    S.append(("mont_yaka_sol", g(yaka_sol), 0.60, 3.5, 'A'))
    S.append(("mont_yaka_sag", g(ayna(yaka_sol)), 0.60, 3.5, 'A'))
    S.append(("tisort_yaka", g(el(0.0, 0.158, 0.040, 0.034, 180.0, 360.0, 14)), TISORT_YAKA, 3.5, None))   # sifir yaka bandi
    # --- boyun (alti yuvarlak: tisortun yakasina oturur), cenenin golgesi
    S.append(("boyun", g([(-0.027, 0.205)] + el(0.0, 0.160, 0.027, 0.026, 180.0, 360.0, 12) + [(0.027, 0.205)]), BOYUN, 4, None))
    S.append(("cene_golgesi", b([(-0.027, -0.040), (0.027, -0.040), (0.027, -0.080), (0.0, -0.092), (-0.027, -0.080)]), TEN_GOLGE, 4.5, None))
    # --- sacin arkasi: basin cevresinde hacim, tepede duzensiz (daginik) tutamlar
    arka = [(-0.064, -0.014), (-0.071, 0.020), (-0.073, 0.048), (-0.079, 0.066), (-0.069, 0.074), (-0.070, 0.092),
            (-0.056, 0.097), (-0.050, 0.114), (-0.036, 0.112), (-0.024, 0.127), (-0.010, 0.120), (0.006, 0.132),
            (0.020, 0.121), (0.036, 0.126), (0.046, 0.110), (0.062, 0.106), (0.064, 0.090), (0.077, 0.076),
            (0.071, 0.058), (0.075, 0.030), (0.064, -0.014)]
    S.append(("sac_arka", b(arka), SAC_ARKA, 3, None))
    # --- kulaklar, yuz (ustu oval, cenesi hafif daralan)
    S.append(("kulak_sol", b(el(-0.057, -0.006, 0.010, 0.016)), KULAK, 4, None))
    S.append(("kulak_sag", b(el(0.057, -0.006, 0.010, 0.016)), KULAK, 4, None))
    yuz = []
    for i in range(32):
        a = 2.0 * math.pi * i / 32
        cx_, sy = math.cos(a), math.sin(a)
        dar = 1.0 - 0.20 * sy * sy if sy < 0.0 else 1.0          # cene: alt yarida daralir
        yuz.append((0.056 * cx_ * dar, 0.070 * sy))
    S.append(("yuz", b(yuz), TEN, 5, None))
    # --- yuz ayrintilari: duz, ic ucu hafif alcak kaslar; ust kapagi duz, sakin gozler; burun golgesi; duz agiz
    kas = [(-0.041, 0.022), (-0.012, 0.0195), (-0.012, 0.0265), (-0.040, 0.0285)]
    S.append(("kas_sol", b(kas), KAS, 6, None))
    S.append(("kas_sag", b(ayna(kas)), KAS, 6, None))
    for ad, ex in (("goz_sol", -0.026), ("goz_sag", 0.026)):
        S.append((ad, b([(px, min(py, 0.0075)) for px, py in el(ex, 0.004, 0.0095, 0.0085, 0.0, 360.0, 16)]), GOZ, 6, None))   # ustu kapakla duz kesik
    S.append(("burun", b([(0.001, -0.004), (0.008, -0.024), (-0.003, -0.024)]), TEN_GOLGE, 6, None))
    S.append(("agiz", b([(-0.015, -0.042), (0.015, -0.042), (0.014, -0.0375), (-0.014, -0.0375)]), AGIZ, 6, None))
    # --- sacin onu: alni acik birakan, yukari ve hafif saga taranmis percem; sac cizgisi dalgali, favoriler kisa
    on = [(-0.059, -0.004), (-0.066, 0.030), (-0.064, 0.060), (-0.050, 0.088), (-0.028, 0.104), (0.000, 0.110),
          (0.028, 0.104), (0.050, 0.088), (0.064, 0.060), (0.066, 0.030), (0.059, -0.004), (0.053, 0.014),
          (0.054, 0.034), (0.043, 0.053), (0.031, 0.045), (0.020, 0.060), (0.005, 0.049), (-0.009, 0.062),
          (-0.025, 0.047), (-0.039, 0.056), (-0.051, 0.034), (-0.052, 0.014)]
    S.append(("sac_on", b(on), SAC, 7, None))
    # --- sacta yukari taranmis acik tutam cizgileri (hacim)
    for i, (x0, y0, x1, y1, w) in enumerate(((-0.040, 0.064, -0.050, 0.092, 0.006), (-0.016, 0.070, -0.020, 0.116, 0.007),
                                             (0.010, 0.066, 0.014, 0.120, 0.007), (0.034, 0.064, 0.044, 0.108, 0.006),
                                             (0.054, 0.052, 0.068, 0.078, 0.005))):
        S.append(("sac_isik%d" % i, b([(x0 - w / 2, y0), (x0 + w / 2, y0), (x1, y1)]), SAC_ISIK, 7.5, None))
    return S


def ms_kimlik():
    """Kurye kimlik karti (5.4 x 8.6 cm, dik), seffaf PVC kilifinda, cilek desenli boyun askisiyla.
    Kart OYUNCUNUN SIRKETININ renklerinde: sirket rengine boyanacak parcalar render'da NOTR gri basilir (boyanir(): renk yok,
    yalniz isik ve golge) ve KIMLIK_ANA / KIMLIK_IKINCIL listelerine girer; sahne.png'den sonra bu parcalarin maskesi cizilir,
    sahnenin o pikselleri saydam, kirpilmis katmanlara yazilir (kimlik_katmanlari: kimlik_ana.png, kimlik_ikincil.png; yeri
    yazilar.json > katmanlar). Arayuz katmanlari sahnenin ustune ayni yere koyup sirketin ana / ikinci rengiyle CARPAR
    (UiRozetPanosu.cs > RkKimlikKur): isik, golge, kilifin yansimasi render'dan, renk oyuncudan.
      ana renk:    marka bandi (ustunde bir ton acik capraz seritler), kuryenin montu (eski vesikalikta sapkasindaki arma da), sirket satirinin
                   onundeki kare, ayrinti cizgisi, kilifin cevresindeki vinil kenar seridi
      ikinci renk: bandin altindaki ince cizgi, vesikaligin fonu (ustu bir ton acik)
    Kart (beyaz PVC, baskili): ustte marka bandi; bandin solunda sirketin ARMASI (render'da beyaz zemin; arayuz dort kosesinden
    perspektifli oturtur: yazilar.json > ekranlar > kimlik_arma, r / g / b oradaki isik), yaninda sirketin adi (arayuzden,
    ikinci renkte: "kimlik_sirket"); solda vesikalik (oyunun ozgun kurye karakteri: kimlik_portre_sekilleri; AYAR kimlik_portre='eski'
    ile onceki sirket renginde montlu, beyaz yakali, koyu sapkali kurye), saginda QR benzeri kod, altinda altin temas cipi, en sagda dikey hologram seridi; fotografin altinda
    unvan ("KURYE", arayuzde ana renkte), birim satiri (onunde ana renkte kucuk kare), ince cizgi, kart numarasi ve gecerlilik
    tarihi; en altta barkod ve yildizli yuvarlak hologram muhru. Yazilarin hepsi arayuzden.
    Kilif: karttan biraz buyuk, koseleri yuvarlak, cok saydam parlak PVC (pvc()); cevresinde sirket renginde vinil kenar seridi
    (eskiden buzlu kaynak dikisi), ustte aski yarigi (gercek delik), ustunde capraz hafif yansima seridi (cam_parlama; AYAR
    kilif_parlama, 0: yok). Kartin onundeki saydam parcalar (kilifin on yuzu, yansima) KIMLIK_SAYDAM'a girer: maske cizilirken
    gizlenir (kart maskede ortulmesin; parlakliklari katmana sahneden gelir).
    Aski takimi: yariktan gecen oval tel halka, krom karabina govdesi, firdondu, halka ve askinin ucunu sikan percinli metal
    kiskac; oradan kadrajin ustune kivrilarak giden cilek desenli dokuma aski (aski_ciz)."""
    w, h, r = 0.83, 1.317, 0.05
    duz_levha(w, h, r, 0.012, plastik('#F7F5F0', 0.35, 0.4), (0.0, 0.0, 0.0), bevel=0.003)
    z = 0.0128
    kart = yuvarlak_dikdortgen(w, h, r, 6)

    def bas(pts, mat, kat=0, kirp=False, grup=None):
        """Kartin ustune basili duz sekil (kart koordinatinda x, y; kat: ust uste sira). grup: KIMLIK_ANA / KIMLIK_IKINCIL
        (sirket rengine boyanacak parca; malzemesi boyanir())."""
        if kirp:
            pts = cokgen_kirp(pts, kart)
        if len(pts) < 3:
            return None
        ob = duz(prism([(px, -py) for px, py in pts], 0.0006, mat, loc=(0, 0, z + kat * 0.0004), rot=(math.pi / 2, 0, 0), bevel=0.0))
        if grup is not None:
            grup.append(ob)
        return ob

    def dk(x0, y0, x1, y1):
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

    def yd(cx, cy, gw, gh, rr):
        return [(cx + px, cy + py) for px, py in yuvarlak_dikdortgen(gw, gh, rr, 4)]

    def elips(cx, cy, rx, ry, a0=0.0, a1=360.0, n=28):
        return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

    KOYU, GRI = '#17191E', '#4C4F58'
    A, I = KIMLIK_ANA, KIMLIK_IKINCIL
    sol, sag = -w / 2 + 0.06, w / 2 - 0.06
    # --- marka bandi (ana renk; seritler bir ton acik), altinda ikinci renkte ince cizgi; solda armanin beyaz zemini
    by = h / 2 - 0.25
    bas(dk(-w, by, w, h), boyanir(0.80, 0.5), 0, True, A)
    bas([(-0.02, by), (0.16, by), (0.34, h), (0.16, h)], boyanir(0.96, 0.5), 1, True, A)       # acik capraz seritler
    bas([(0.22, by), (0.28, by), (0.46, h), (0.40, h)], boyanir(0.96, 0.5), 1, True, A)
    bas(dk(-w, by - 0.016, w, by), boyanir(0.86, 0.5), 0, True, I)
    ab = 0.17                                                                                    # armanin kenari
    lx, ly = sol + ab / 2, h / 2 - 0.125
    bas(yd(lx, ly, ab, ab, 0.03), baski('#FFFFFF', 0.5), 2)
    # --- vesikalik: fon, mont, yaka, boyun, bas, sapka
    fx0, fx1, fy0, fy1 = sol, sol + 0.34, -0.045, 0.375
    fc = (fx0 + fx1) / 2
    bas(yd(fc, (fy0 + fy1) / 2, fx1 - fx0, fy1 - fy0, 0.026), boyanir(0.78, 0.7), 0, False, I)
    bas(yd(fc, fy1 - 0.11, fx1 - fx0 - 0.03, 0.19, 0.02), boyanir(0.90, 0.7), 1, False, I)     # fonun ustu bir ton acik
    if str(AYAR.get('kimlik_portre', 'ozgun')).strip().lower() != 'eski':
        # ozgun kurye karakteri (kimlik_portre_sekilleri): sacli, yuzu cizili; mont ve yakalari sirketin ana renginde
        murekkep = {}
        for _ad, pts, renk, kat, grup in kimlik_portre_sekilleri(fc, fy0):
            if isinstance(renk, str):
                if renk not in murekkep:
                    murekkep[renk] = baski(renk, 0.7)
                bas(pts, murekkep[renk], kat)
            else:
                bas(pts, boyanir(renk, 0.6), kat, False, A if grup == 'A' else (I if grup == 'I' else None))
    else:
        # YEDEK (AYAR kimlik_portre='eski'): onceki sapkali, yuzsuz vesikalik
        mont = [(-0.155, fy0 + 0.012), (0.155, fy0 + 0.012), (0.155, fy0 + 0.065), (0.140, fy0 + 0.115), (0.105, fy0 + 0.145),
                (0.050, fy0 + 0.163), (-0.050, fy0 + 0.163), (-0.105, fy0 + 0.145), (-0.140, fy0 + 0.115), (-0.155, fy0 + 0.065)]
        bas([(fc + px, py) for px, py in mont], boyanir(0.80, 0.6), 2, False, A)
        bas([(fc - 0.050, fy0 + 0.163), (fc, fy0 + 0.085), (fc + 0.050, fy0 + 0.163)], baski('#F4F2EE', 0.6), 3)        # yaka (V)
        bas([(fc - 0.004, fy0 + 0.012), (fc + 0.004, fy0 + 0.012), (fc + 0.004, fy0 + 0.085), (fc - 0.004, fy0 + 0.085)], boyanir(0.52, 0.6), 3, False, A)   # fermuar (ana rengin koyusu)
        bas([(fc - 0.034, fy0 + 0.135), (fc + 0.034, fy0 + 0.135), (fc + 0.030, fy0 + 0.215), (fc - 0.030, fy0 + 0.215)], baski('#C99A72', 0.7), 4)   # boyun
        hy = fy0 + 0.262                                                                             # basin ortasi
        bas(elips(fc, hy, 0.062, 0.076)[:-1], baski('#E2B48C', 0.7), 5)
        bas(elips(fc, hy + 0.012, 0.068, 0.074, 0.0, 180.0, 18), baski('#252A36', 0.6), 6)          # sapka (basin ust yarisi)
        bas(yd(fc + 0.012, hy + 0.014, 0.160, 0.020, 0.009), baski('#252A36', 0.6), 6)              # siperlik
        bas(yd(fc, hy + 0.050, 0.040, 0.022, 0.008), boyanir(0.80, 0.6), 7, False, A)                # sapkadaki arma
    # --- QR benzeri kod, temas cipi, hologram seridi
    duz_kareler(qr_kareleri(sag - 0.165, 0.265, 0.21, 21, 19), baski(KOYU), z + 0.0004, name="KimlikQR")
    cx_, cy_ = sag - 0.165, 0.045
    altin = metal('#D8B560', 0.30, None, 0.3)
    duz_levha(0.135, 0.10, 0.02, 0.0010, altin, (cx_, cy_, z), bevel=0.0)
    cizgi = baski('#7A5E22', 0.6)
    for pts in (dk(cx_ - 0.0675, cy_ - 0.003, cx_ + 0.0675, cy_ + 0.003), dk(cx_ - 0.024, cy_ - 0.05, cx_ - 0.019, cy_ + 0.05),
                dk(cx_ + 0.019, cy_ - 0.05, cx_ + 0.024, cy_ + 0.05), dk(cx_ - 0.0675, cy_ + 0.026, cx_ - 0.024, cy_ + 0.031),
                dk(cx_ + 0.024, cy_ - 0.031, cx_ + 0.0675, cy_ - 0.026)):
        bas(pts, cizgi, 3)
    holo = hologram()
    bas(dk(sag - 0.045, fy0, sag, fy1), holo, 0)
    # --- unvan, sirket, numara ve gecerlilik (yazilar arayuzden)
    yu, ys_, yn = -0.135, -0.237, -0.345
    bas(yd(sol + 0.025, ys_, 0.05, 0.05, 0.012), boyanir(0.80, 0.5), 0, False, A)                # birim satirinin karesi
    bas(dk(sol, -0.297, sag, -0.290), boyanir(0.80, 0.7), 0, False, A)                           # ayrinti cizgisi
    # --- barkod ve hologram muhru
    rng = random.Random(41)
    x = sol
    cubuk = []
    while x < sol + 0.44:
        bw = rng.choice((0.006, 0.006, 0.012, 0.018))
        cubuk.append((x, -h / 2 + 0.06, x + bw, -h / 2 + 0.19))
        x += bw + rng.choice((0.006, 0.010))
    duz_kareler(cubuk, baski(KOYU), z + 0.0004, name="KimlikBarkod")
    mx_, my_ = sag - 0.085, -h / 2 + 0.125
    bas([(mx_ + px, my_ + py) for px, py in daire(0.082, 36)], holo, 0)
    bas([(mx_ + px, my_ + py) for px, py in daire(0.064, 36)], metal('#DDE3EA', 0.2, None, 0.0), 1)
    bas([(mx_ + px, my_ + py) for px, py in star_pts(0.05, 0.021)], holo, 2)
    # --- seffaf PVC kilif: karttan 4.5 mm tasar, ustte aski yarigi icin 17 mm pay. Yukseklikler: kart 0 - 0.012, baski
    # 0.0128 - 0.016 (8 kat), kilifin on yuzu 0.017 - 0.023, kenar seridi 0 - 0.024, yansima 0.0247, tel halka 0.026'dan yukari
    kw_, kh_, kyo = w + 0.09, h + 0.215, 0.0625
    kilif = [(px, py + kyo) for px, py in yuvarlak_dikdortgen(kw_, kh_, 0.075, 6)]
    yy = h / 2 + 0.095                                                                           # yarigin ortasi
    yarik = [(px, py + yy) for px, py in yuvarlak_dikdortgen(0.20, 0.05, 0.0249, 6)]
    KIMLIK_SAYDAM.append(duz(ring_prism([(px, -py) for px, py in kilif], [(px, -py) for px, py in yarik], 0.006, pvc(0.10, 0.07),
                                        loc=(0, 0, 0.020), rot=(math.pi / 2, 0, 0), bevel=0.0, name="KimlikKilif")))
    ic = [(px, py + kyo) for px, py in yuvarlak_dikdortgen(kw_ - 0.05, kh_ - 0.05, 0.05, 6)]
    # kenar seridi: sirket renginde yumusak vinil (opak, yari mat; kilifin on yuzu ustunden gecer). Eskiden buzlu saydam kaynak
    # dikisiydi: saydam parca carpimla boyaninca alttaki masanin rengi de boyaniyordu.
    A.append(duz(ring_prism([(px, -py) for px, py in kilif], [(px, -py) for px, py in ic], 0.024, boyanir(0.80, 0.42, 'plastik'),
                            loc=(0, 0, 0.012), rot=(math.pi / 2, 0, 0), bevel=0.0, name="KimlikKilifKenar")))
    yk = [(px, py + yy) for px, py in yuvarlak_dikdortgen(0.23, 0.08, 0.0399, 6)]
    duz(ring_prism([(px, -py) for px, py in yk], [(px, -py) for px, py in yarik], 0.0245, pvc(0.34, 0.28, '#C9D4DA'),
                   loc=(0, 0, 0.01225), rot=(math.pi / 2, 0, 0), bevel=0.0, name="KimlikYarik"))      # yarigin guclendirilmis kenari
    if AYAR.get('kilif_parlama', 0) > 0:
        KIMLIK_SAYDAM.append(duz_levha(kw_ - 0.06, kh_ - 0.06, 0.05, 0.0006, cam_parlama(float(AYAR['kilif_parlama'])),
                                       (0.0, kyo, 0.0247), bevel=0.0))
    zy = 0.026
    # arma ve sirket adi bandin ustunde (arayuzden): arma dort kosesinden, ad ikinci renkte. "kimlik_birim": birim satiri
    ekran_yaz("kimlik_arma", lx - ab / 2, ly - ab / 2, lx + ab / 2, ly + ab / 2, zy)
    yaz("kimlik_sirket", 0.066, '#FFFFFF', lx + ab / 2 + 0.03, ly, zy, 'LEFT', True, 0.0, "", 1.0, sag - (lx + ab / 2 + 0.03))
    yaz("kimlik_kurye", 0.085, KOYU, sol, yu, zy, 'LEFT', True, 0.0, "", 1.0, sag - sol)
    yaz("kimlik_birim", 0.054, GRI, sol + 0.07, ys_, zy, 'LEFT', False, 0.0, "", 1.0, sag - sol - 0.07)
    yaz("", 0.046, GRI, sol, yn, zy, 'LEFT', False, 0.0, "No 0417", 1.0, 0.24)
    yaz("kimlik_gecerlilik", 0.040, GRI, sag, yn, zy, 'RIGHT', False, 0.0, "", 1.0, 0.44)
    # --- aski takimi: tel halka (yariktan gecer), karabina, firdondu, halka, kiskac
    krom = metal('#C9CED6', 0.20, None, 0.5)
    zt = 0.037
    # u296: tel halka yariktan GECER: alt yayi yarigin alt kenarinin altina iner ve kilifin on yuzunun ALTINDAN dolasir
    # (z 0.008; seffaf PVC'nin ardindan hafif gorunur), yarigin icinde yukari kivrilir, ust yayi kilifin ustunde (zt).
    # Eskiden halkanin tamami kilifin ustunde duruyordu (alt ucu yarigin ortasinda bitiyordu): yariktan gecmiyordu.
    def _halka_z(y):
        a = max(0.0, min(1.0, (y - (yy - 0.018)) / 0.05))
        a = a * a * (3.0 - 2.0 * a)
        return 0.008 + (zt - 0.008) * a
    _hn = 40
    _hy = [yy + 0.075 + 0.130 * math.sin(2 * math.pi * k / _hn) for k in range(_hn)]
    boru_yol([(0.058 * math.cos(2 * math.pi * k / _hn), _hy[k], _halka_z(_hy[k])) for k in range(_hn)],
             0.011, krom, kapali=True, segs=10)
    rb((0.075, 0.15, 0.042), krom, (0.0, yy + 0.265, zt), r=0.018)                               # karabina govdesi
    box((0.012, 0.085, 0.012), metal('#8E949C', 0.3, None, 0.2), (0.046, yy + 0.25, zt), bevel=0.004)   # yayli dil
    cyl(0.030, 0.055, krom, (0.0, yy + 0.362, zt), axis='Y', bevel=0.008, segs=28)               # firdondu
    torus(0.050, 0.010, krom, (0.0, yy + 0.425, 0.022), seg=36, rseg=10)                         # halka
    kiskac = metal('#B9BEC6', 0.30, 'X', 0.5)
    box((0.35, 0.115, 0.034), kiskac, (0.0, yy + 0.512, 0.019), bevel=0.010)
    for sx_ in (-0.12, 0.12):
        sph(0.017, krom, (sx_, yy + 0.512, 0.036), scale=(1, 1, 0.5))                            # percinler
    yol = [(0.0, yy + 0.50), (0.04, yy + 0.95), (-0.06, yy + 1.45), (0.03, yy + 2.0), (0.10, yy + 2.8), (0.13, yy + 3.6)]
    yol = [(p.x, p.y) for p in _catmull([Vector((x, y, 0.0)) for x, y in yol], 10, False)]
    aski_ciz(yol)
    ortucu(kilif)
    ortucu(dk(-0.18, yy, 0.18, yy + 0.58))
    for (x0, y0), (x1, y1) in zip(yol, yol[1:]):
        ortucu([(x0 - 0.16, y0), (x1 - 0.16, y1), (x1 + 0.16, y1), (x0 + 0.16, y0)])


def ms_kablo():
    """Telefonun sarj kablosu (telefonun masaya() cercevesinde cizilir): alt kenardaki USB-C girisine takili beyaz fis ve
    gerilim kilifi; kablo telefonun hemen altindan, uzun fisin ust ucunun ustunden gecmeden, kadrajin soluna kivrilarak cikar."""
    H, T = 2.30, 0.12
    b = plastik('#ECEAE5', 0.42, 0.2)
    rb((0.11, 0.22, 0.07), b, (0.0, -H / 2 - 0.105, T * 0.5), r=0.025)
    cyl(0.036, 0.12, b, (0.0, -H / 2 - 0.26, T * 0.5), axis='Y', r2=0.03, bevel=0.01, segs=24)
    r = 0.028
    yol = [(0.0, -H / 2 - 0.30, T * 0.5), (-0.01, -H / 2 - 0.37, r + 0.004), (-0.12, -1.55, r + 0.002), (-0.45, -1.56, r + 0.002),
           (-0.85, -1.53, r + 0.002), (-1.30, -1.49, r + 0.002), (-2.00, -1.46, r + 0.002), (-2.80, -1.47, r + 0.002)]
    boru_yol(yol, r, plastik('#ECEAE5', 0.5, 0.1), segs=14, yumusat=8)
    for (x0, y0, _), (x1, y1, _) in zip(yol[1:], yol[2:]):
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L * 0.06, dx / L * 0.06
        ortucu([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)])
    ortucu([(-0.06, -H / 2), (0.06, -H / 2), (0.06, -H / 2 - 0.34), (-0.06, -H / 2 - 0.34)])


def ms_lastik():
    """Masada gevsek duran kirmizi lastik bant: duzensiz, bir yerde kendi ustune kivrilmis halka; yassi kesit."""
    pts = []
    for k in range(28):
        a = 2 * math.pi * k / 28
        rr = 0.24 * (1 + 0.14 * math.sin(2 * a + 0.4) + 0.07 * math.sin(3 * a + 1.3))
        pts.append((rr * math.cos(a) * 1.15, rr * math.sin(a) * 0.85, 0.009 + 0.008 * max(0.0, math.cos(a - 0.6)) ** 8))
    boru_yol(pts, 0.016, plastik('#B8452E', 0.55), kapali=True, segs=10, yumusat=3, basik=0.5)
    ortucu(daire(0.30, 20))


def ms_atac(KW=2.0, KH=1.45):
    """Faturanin ust kenarina takilmis tel atac (gem clip): uc ic ice U; faturanin masaya() cercevesinde, ust kenarin
    ortasinin biraz saginda (yazilarin arasinda bos kalan yerde)."""
    def yay(cx, cy, r, a0, a1, n=10):
        return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    y0, y1, y2, y3, y4 = -0.12, 0.10, 0.16, -0.20, 0.10
    p = [(-0.025, y1)] + yay(0.0, y0, 0.025, 180, 360) + yay(-0.015, y2, 0.04, 0, 180) + yay(0.0, y3, 0.055, 180, 360) + [(0.055, y4)]
    ox, oy = 0.215, 0.70
    zz = 0.014 + 0.0012 + 0.0075
    boru_yol([(ox + x, oy + y, zz) for x, y in p], 0.0075, metal('#C9CED6', 0.18, None, 0.4), segs=10, yumusat=2)
    ortucu([(ox - 0.07, oy - 0.26), (ox + 0.07, oy - 0.26), (ox + 0.07, oy + 0.21), (ox - 0.07, oy + 0.21)], zz)


def ms_kirintilar():
    """Fincanin sag altina dusmus kurabiye kirintilari (bir ikisi fisin ustunde): duzensiz, kucuk, mat parcaciklar."""
    rng = random.Random(77)
    bm = bmesh.new()
    for _ in range(26):
        a = rng.uniform(-1.9, -0.6)
        d = rng.uniform(0.62, 1.05)
        x, y = d * math.cos(a), d * math.sin(a)
        r = rng.choice((0.008, 0.010, 0.012, 0.016, 0.022))
        mt = (Matrix.Translation((x, y, 0.017 + r * 0.4)) @ Matrix.Rotation(rng.uniform(0, 6.3), 4, 'Z') @
              Matrix.Diagonal((rng.uniform(0.7, 1.4), rng.uniform(0.6, 1.1), rng.uniform(0.4, 0.7), 1.0)))
        try:
            bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r, matrix=mt)
        except TypeError:
            bmesh.ops.create_icosphere(bm, subdivisions=1, diameter=r, matrix=mt)
    duz(finish(bm, "Kirinti", plastik('#C08A52', 0.85), (0, 0, 0), (0, 0, 0), 0.0), 20.0)


def ms_masa_halkasi():
    """Masanin cilasinda eski bir kahve fincani izi: kuruyup matlasmis, kenari koyu, yer yer kopuk halka ve icinde cok soluk
    bir dolgu. Cilali ceviz uzerinde parlaklik farkiyla okunur (lamba isigi halkada sonuk)."""
    def halka(r, kay):
        return [(r * (1 + 0.015 * math.sin(5 * a + kay) + 0.008 * math.sin(11 * a + 2 * kay)) * math.cos(a),
                 r * (1 + 0.015 * math.sin(5 * a + kay) + 0.008 * math.sin(11 * a + 2 * kay)) * math.sin(a))
                for a in (2 * math.pi * i / 96 for i in range(96))]
    duz(ring_prism(halka(0.335, 0.3), halka(0.312, 0.9), 0.0006, baski('#5A3A22', 0.85, 0.55, 0.55, 11.0),
                   loc=(0, 0, 0.0006), rot=(math.pi / 2, 0, 0), bevel=0.0))
    duz(prism(halka(0.318, 1.7), 0.0005, baski('#5A3A22', 0.75, 0.10, 0.7, 4.0), loc=(0, 0, 0.0004), rot=(math.pi / 2, 0, 0), bevel=0.0))


def ms_tek_jeton():
    """Telefonla kutunun arasinda tek basina duran gumus jeton (canta kabartmasi)."""
    jeton(0.150, 0.030, ('#C5C9CF', 0.28), "canta")
    ortucu(daire(0.16, 16))


def masaya(S, u, v, aci, fn, yukseklik=0.0, kat=0):
    """Masaya bir nesne koy: fn() yerel z-yukari ciziminde (z = 0 masa ustu), masanin normali kameraya (-Y). aci resim
    duzleminde donus (yerel +x: aci = 0 saga, pi/2 asagi, -pi/2 yukari). yukseklik: baska bir esyanin ustunde (fatura).
    u199: fn icindeki yaz() cagrilari icin cerceveyi (MASA_CERCEVE) de kurar. u214: kat: ust uste binme sirasi (buyuk ustte);
    esyanin yazilari, daha ust kattaki bir esyanin ortucu()'su altinda kalirsa arayuzde cizilmez."""
    global ROOT
    p = snokta(S, u, v, Y_MASA)
    ROOT = bos_nesne("Rk_masa_nesne", (p.x, Y_MASA - yukseklik, p.z), (math.pi / 2, aci, 0))
    MASA_CERCEVE[0] = (S, p.x, p.z, aci, yukseklik, kat)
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
    kadar iner; fatura onun altinda (v 0.52 - 0.76), saginda dik duran kalem ve bozuk para sutunu (1080p'de ekranin sag kenarina kadar).
    u214: masa daha ayrintili ve esyalar katli (kat: ust uste binme sirasi; yazilar ustlerine binen esyanin altinda
    cizilmez, ortucu()). Sol sutun: telefonun solunda yapiskan not ve ustunde tukenmez, telefonun altinda sarj kablosu
    (kadrajin soluna cikar), telefonun alt kenari kisa fisin ust ucuna biner; uzun fis ve kivrik fis fincanin altinda, fincanin
    yaninda kirintilar; solda anahtarlik, fisle kutu arasinda tek jeton. Fisler sumene / kutunun altina girmez (u212'de kivrik
    fisin ucu cercevenin altindaydi, yazisi cizginin ustunden okunuyordu). Sag sutun: kutuyla "Nasil calisir?" karti
    arasindaki aralikta boyun askili kurye kimligi, altinda lastik bant ve masanin cilasinda eski fincan izi, faturanin ust
    kenarinda atac; fatura, banknotlar, jeton, kalem ve paralar 0.008 saga (kutunun cercevesi faturanin kenarini kesiyordu)."""
    n0, e0 = len(OBJS), len(EKSTRA)
    MASA_ESYA.clear()
    del YAZILAR[:]
    del CANLI[:]
    del EKRANLAR[:]
    del KIMLIK_ANA[:]
    del KIMLIK_IKINCIL[:]
    del KIMLIK_SAYDAM[:]
    del KATMANLAR[:]
    del ORTUCULER[:]
    t = Y_MASA + D
    xa, xb = S['sol'] * t, (S['sol'] + S['Tw']) * t
    za, zb = (S['ust'] - S['Th']) * t, S['ust'] * t
    gw, gh = (xb - xa) + 6.0, (zb - za) + 6.0
    cx, cz = (xa + xb) / 2, (za + zb) / 2
    tahta = masa_ahsap(cizik_guc=float(AYAR.get('masa_cizik', 1.0)))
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
    # u214: sumen ve kutu her seyin ustunde (kat 100): altlarina giren yazi cizilmez. Sumen masada (Y_MASA - 0.05);
    # kutu.png'nin cercevesi sahnede yerlesim.json > sahne dikdortgeninde, kutu kapagin ucundan cekmecenin dibine kadar.
    sx_, sy_ = (mw / 2, mh / 2)
    smx, smz, ty = (a.x + b.x) / 2, (a.z + zalt) / 2 + 0.5, Y_MASA - 0.05 + D
    ORTUCULER.append((100, [(((smx + dx * sx_) / ty - S['sol']) / S['Tw'], (S['ust'] - (smz + dz * sy_) / ty) / S['Th'])
                            for dx, dz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]))
    sh = YER.get('sahne') or {}
    kx0, ky0, ky1 = float(sh.get('x0', 0.218)), float(sh.get('y0', 0.17)), float(sh.get('y1', 0.83))
    kw = K / S['Tw']
    ORTUCULER.append((100, [(kx0 + kw * u_, ky0 + (ky1 - ky0) * v_) for u_, v_ in
                            ((Lk['x0'], YER['kapakUcu']), (Lk['x1'], YER['kapakUcu']), (Lk['x1'], Lc['y1']), (Lk['x0'], Lc['y1']))]))
    # kurye esyalari (sahne.png koordinati u, v; aci: yerel +x'in resimdeki yonu, 0 saga, pi/2 asagi)
    # u202: sag sutun (v 0.52 - 0.79, 16:9'da u <= 0.84): yatay fatura, alt kenarinin altindan cikan banknot yelpazesi,
    # ustlerinde capraz kalem ve 2'lik; saglarinda bozuk para sutunu. yuk: masadan yukseklik (banknotlarin ustu).
    # u214: kat (son sutun) ust uste binme sirasi; yuk: alttaki kagitlarin ustu (fis_ciz: taban 0.004 + 0.006 x fis kati)
    # Kalem notun ustunde: kalemin ekseni notun yerel cercevesine cevrilir (ms_yapiskan_not kagidi orada duzler). Yerel ->
    # dunya (yaz() ile ayni): wx = px + x cos + y sin, wz = pz - x sin + y cos; tersi asagida. Kalem 2.15 birim (ms_tukenmez).
    not_yer, tuk_yer, tuk_boy = (0.121, 0.250, 0.22), (0.113, 0.335, 1.38), 2.15
    pn, pt = snokta(S, not_yer[0], not_yer[1], Y_MASA), snokta(S, tuk_yer[0], tuk_yer[1], Y_MASA)
    cn, sn_ = math.cos(not_yer[2]), math.sin(not_yer[2])
    uclar = []
    for yon in (-1.0, 1.0):
        d = yon * (tuk_boy / 2 + 0.03)
        dx, dz = pt.x + d * math.cos(tuk_yer[2]) - pn.x, pt.z - d * math.sin(tuk_yer[2]) - pn.z
        uclar += [dx * cn - dz * sn_, dx * sn_ + dz * cn]
    NOT_BASKI[0] = tuple(uclar) + (0.115,)   # 0.115: govde yaricapi 0.066 + yandaki klips (0.106'ya kadar)
    for ad, u, v, aci, fn, yuk, kat in (("not",) + not_yer + (ms_yapiskan_not, 0.0, 1),
                                        ("tukenmez",) + tuk_yer + (ms_tukenmez, 0.0045, 2),
                                        ("fis_kivrik", 0.122, 0.668, 0.40, ms_fis_kivrik, 0.0, 0),
                                        ("fis", 0.168, 0.615, 0.07, ms_fis, 0.0, 2),
                                        ("anahtarlar", 0.112, 0.540, 0.0, ms_anahtarlar, 0.005, 3),
                                        ("tek_jeton", 0.210, 0.545, 0.6, ms_tek_jeton, 0.0, 3),
                                        ("kablo", 0.1716, 0.315, 0.06, ms_kablo, 0.0, 4),
                                        ("telefon", 0.1716, 0.315, 0.06, ms_telefon, 0.0, 5),
                                        ("fincan", 0.150, 0.718, -0.9, ms_kupa, 0.0165, 6),
                                        ("kirintilar", 0.150, 0.718, 0.0, ms_kirintilar, 0.0, 7),
                                        ("halka", 0.735, 0.488, 0.0, ms_masa_halkasi, 0.0, 0),
                                        ("lastik", 0.700, 0.452, 0.3, ms_lastik, 0.0, 0),
                                        ("kimlik", 0.712, 0.300, 0.06, ms_kimlik, 0.0, 1),
                                        ("banknotlar", 0.752, 0.7190, -0.05, ms_banknotlar, 0.0, 0),
                                        ("fatura", 0.754, 0.6053, 0.03, ms_fatura, 0.0, 1),
                                        ("atac", 0.754, 0.6053, 0.03, ms_atac, 0.0, 2),
                                        ("jeton", 0.720, 0.7200, 0.4, ms_para_iki, 0.013, 2),
                                        ("kalem", 0.7447, 0.7677, -0.488, ms_kalem, 0.013, 3),
                                        ("paralar", 0.8235, 0.7400, 0.0, ms_paralar, 0.0, 0)):
        n1, e1 = len(OBJS), len(EKSTRA)
        try:
            masaya(S, u, v, aci, fn, yuk, kat)
        except Exception:
            log("HATA masa esyasi", ad, "\n" + traceback.format_exc())
        MASA_ESYA[ad] = dict(nesne=list(OBJS[n1:]) + list(EKSTRA[e1:]), u=u, v=v, aci=aci)   # yalniz-kalem kipi (kalem_katmani)
    NOT_BASKI[0] = None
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


def masa_lambasi_isiklari(S):
    """u214: sahne.png'nin isigi masa lambasi (AYAR sahne_isik = 'lamba'). Garajin isiklari (gunes, kapi, ampul, dolgu) esit,
    duz bir aydinlik veriyordu; lamba okunmuyordu. Burada tek baskin isik: sicak, abajurlu masa lambasi (SPOT, yumusak
    kenarli koni, abajur agzi kadar genis kaynak: golgeler yumusak). Lamba kadrajin disinda, sol onde (resmin sol alt
    kosesinin altinda; garajdaki lamba da masanin solunda) ve yuksekte: isik havuzu kutunun ortasinda; uzaklikla (1/d^2),
    egik gelisle ve koninin kenariyla dogal olarak sonup sag ust / sol ust koselere dogru kararir. Golgeler lambadan uzaga:
    saga yukari, kutunun arkasina ve "Nasil calisir?" kartinin altina duser; iki sutundaki kagitlar (fatura, fisler)
    golgede kalmaz (golge hesabi: rozet_kutusu.py u214 notu). Gucu hedefteki aydinliktan hesaplanir (Cycles nokta / spot
    isigi: E = P cos / (4 pi^2 d^2), gunes birimi). Ayrica cok zayif, soguk, cok genis tavan dolgusu (golgeler simsiyah
    olmasin) ve kapidan giren gok (ana()). Isik nesnelerini dondurur."""
    liste = []

    def ekle(ad, tip, renk):
        ld = bpy.data.lights.new(ad, tip)
        ld.color = tuple(renk)[:3]
        _MADE['lights'].append(ld)
        lo = bpy.data.objects.new(ad, ld)
        SC.collection.objects.link(lo)
        liste.append(lo)
        return ld, lo

    s = ODA_OLCEK
    lu, lv = tuple(AYAR['lamba_uv'])[:2]
    hu, hv = tuple(AYAR['lamba_hedef'])[:2]
    h = float(AYAR['lamba_yukseklik']) / s
    p = snokta(S, lu, lv, Y_MASA)
    q = snokta(S, hu, hv, Y_MASA)
    lp = Vector((p.x, Y_MASA - h, p.z))
    ld, lo = ekle("Rk_masa_lambasi", 'SPOT', AYAR['lamba_renk'])
    ld.spot_size = math.radians(float(AYAR['lamba_koni']))
    ld.spot_blend = float(AYAR['lamba_yumusak'])
    ld.shadow_soft_size = float(AYAR['lamba_cap']) / s
    lo.location = lp
    look_at(lo, tuple(q))
    d = (q - lp).length
    cos = max(0.2, h / d)
    ld.energy = float(AYAR['lamba_aydinlik']) * 4.0 * math.pi * math.pi * d * d / cos
    log("masa lambasi: (%.2f, %.2f) %.2f m yukarida, hedef (%.2f, %.2f), %.0f W, koni %.0f" % (lu, lv, AYAR['lamba_yukseklik'], hu, hv, ld.energy, AYAR['lamba_koni']))
    if AYAR['lamba_ortam'] > 0:   # tavanin altinda cok genis, soguk dolgu (golgeler simsiyah olmasin)
        ld, lo = ekle("Rk_ortam", 'POINT', AYAR['lamba_ortam_renk'])
        hh = 1.5 / s
        lo.location = (q.x + 2.0, Y_MASA - hh, q.z + 3.0)
        ld.shadow_soft_size = 1.2 / s
        ld.energy = float(AYAR['lamba_ortam']) * 4.0 * math.pi * math.pi * hh * hh
        try:
            lo.visible_glossy = False   # camda / cilada leke yapmasin
        except Exception:
            pass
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
    if AYAR.get('sahne_isik') == 'lamba':
        # u214: lambali odada tavan ve duvarlar yansimalarda gorunmesin (telefon caminda, kahvede, masanin cilasinda bej,
        # sutlu bir alan yapiyordu); yalniz isigi geri sektirir. Yansimalarda karanlik oda (gok cok zayif) gorunur.
        for ob in nes:
            try:
                ob.visible_glossy = False
            except Exception:
                pass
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


# ------------------------------------------------------------------ yaka kartinin sirket rengi katmanlari
def _oku(yol):
    """PNG -> (h, w, 4) float dizisi (satirlar alttan yukari, Blender sirasi)."""
    import numpy as np
    img = bpy.data.images.load(yol)
    try:
        w, h = img.size[0], img.size[1]
        a = np.empty(w * h * 4, dtype=np.float32)
        img.pixels.foreach_get(a)
        return a.reshape(h, w, 4)
    finally:
        bpy.data.images.remove(img)


def _yaz(dizi, hedef):
    import numpy as np
    h, w = dizi.shape[0], dizi.shape[1]
    img = bpy.data.images.new("Rk_katman", w, h, alpha=True)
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


def _emisyon_mat(ad, renk):
    m = bpy.data.materials.new(ad)
    try:
        m.use_nodes = True
    except Exception:
        pass
    _MADE['materials'].append(m)
    nt = m.node_tree
    cik = nt.nodes.get("Material Output")
    for n in nt.nodes:
        if n.bl_idname == "ShaderNodeOutputMaterial":
            cik = n
    b = nt.nodes.get("Principled BSDF")
    if b is not None:
        nt.nodes.remove(b)
    em = _d(nt, "ShaderNodeEmission", {"Color": (renk[0], renk[1], renk[2], 1.0), "Strength": 1.0})
    nt.links.new(em.outputs[0], cik.inputs["Surface"])
    return m


def kimlik_maske_ciz(yol, px_x, px_y):
    """Yaka kartinin iki boyama katmaninin maskesi TEK cizimde: KIMLIK_ANA nesneleri saf kirmizi, KIMLIK_IKINCIL nesneleri saf
    yesil isik yayar; gerisi "holdout" (onlerini kapatan esyalar maskeyi de keser), zemin saydam. Kartin onundeki saydam
    parcalar (KIMLIK_SAYDAM: kilifin on yuzu, yansima) gizlenir: holdout olsalardi butun karti keserlerdi; parlakliklari katmana
    sahne.png'den gelir. Isik hesabi yok (sekme 0, gurultu giderme kapali), gorunum 'Standard' (renkler bozulmasin). Butun
    render ayarlari cikista eski haline doner."""
    r, vs, cy = SC.render, SC.view_settings, SC.cycles
    mk = _emisyon_mat("Rk_maske_ana", (1.0, 0.0, 0.0))
    my = _emisyon_mat("Rk_maske_ikincil", (0.0, 1.0, 0.0))
    eski_mat, adlar = [], set()
    eski_gizli = [(o, o.hide_render) for o in KIMLIK_SAYDAM]
    onceki = dict(film=r.film_transparent, mod=r.image_settings.color_mode, vt=vs.view_transform, look=vs.look, poz=vs.exposure)
    cy_adlar = ("use_denoising", "max_bounces", "use_adaptive_sampling")
    cy_eski = {}
    for ad in cy_adlar:
        try:
            cy_eski[ad] = getattr(cy, ad)
        except Exception:
            pass
    try:
        for grup, mat in ((KIMLIK_ANA, mk), (KIMLIK_IKINCIL, my)):
            for o in grup:
                adlar.add(o.name)
                me = o.data
                eski_mat.append((me, [me.materials[i] for i in range(len(me.materials))]))
                for i in range(len(me.materials)):
                    me.materials[i] = mat
        for o in KIMLIK_SAYDAM:
            o.hide_render = True
        for o in SC.objects:
            if o.type in ('MESH', 'FONT', 'CURVE'):
                o.is_holdout = o.name not in adlar
        r.film_transparent = True
        r.image_settings.color_mode = 'RGBA'
        try:
            vs.view_transform = 'Standard'
            vs.look = 'None'
        except Exception:
            pass
        vs.exposure = 0.0
        for ad, deger in (("use_denoising", False), ("max_bounces", 0), ("use_adaptive_sampling", False)):
            try:
                setattr(cy, ad, deger)
            except Exception:
                pass
        ciz(yol, px_x, px_y, int(AYAR['ornek_maske']))
    finally:
        for o in SC.objects:
            if o.type in ('MESH', 'FONT', 'CURVE'):
                o.is_holdout = False
        for o, g in eski_gizli:
            o.hide_render = g
        for me, mats in eski_mat:
            for i, mt in enumerate(mats):
                me.materials[i] = mt
        r.film_transparent = onceki['film']
        r.image_settings.color_mode = onceki['mod']
        try:
            vs.view_transform = onceki['vt']
        except Exception:
            pass
        try:
            vs.look = onceki['look']
        except Exception:
            pass
        vs.exposure = onceki['poz']
        for ad, deger in cy_eski.items():
            try:
                setattr(cy, ad, deger)
            except Exception:
                pass


def katman_yaz(sahne, alfa, hedef, pay=3):
    """Sahnenin (dizi) maskedeki piksellerini saydam, kirpilmis bir PNG'ye yazar (renk sahneden, alfa maskeden; parlaklik
    AYAR['katman_kazanc'] ile sinirli yukseltilir: carpilan renk canli kalsin). Donus: resimdeki yeri (x0, y0, x1, y1; 0-1,
    y asagi) ya da maske bossa None."""
    import numpy as np
    h, w = sahne.shape[0], sahne.shape[1]
    if alfa.shape[0] != h or alfa.shape[1] != w:
        raise RuntimeError("maske boyu sahneyle ayni degil")
    ys, xs = np.where(alfa > 0.004)
    if len(xs) == 0:
        log("UYARI: maske bos:", hedef)
        return None
    x0, x1 = max(0, int(xs.min()) - pay), min(w, int(xs.max()) + 1 + pay)
    y0, y1 = max(0, int(ys.min()) - pay), min(h, int(ys.max()) + 1 + pay)
    renk = sahne[y0:y1, x0:x1, :3].copy()
    al = alfa[y0:y1, x0:x1]
    ic = al > 0.95
    kazanc = 1.0
    if ic.any():
        p97 = float(np.percentile(renk[ic].max(axis=1), 97.0))
        if p97 > 1e-3:
            kazanc = max(1.0, min(float(AYAR['katman_kazanc']), 0.96 / p97))
    cik = np.empty((y1 - y0, x1 - x0, 4), dtype=np.float32)
    cik[:, :, :3] = renk * kazanc
    cik[:, :, 3] = al
    _yaz(cik, hedef)
    log("yazildi", hedef, "%dx%d kazanc %.2f" % (x1 - x0, y1 - y0, kazanc))
    KATMAN_KAZANC[os.path.basename(hedef)] = kazanc
    return (x0 / w, 1.0 - y1 / h, x1 / w, 1.0 - y0 / h)


def kimlik_katmanlari(S, sahne_yol):
    """sahne.png cizildikten sonra: yaka kartinin sirket rengi katmanlari (kimlik_ana.png, kimlik_ikincil.png) ve armanin
    oturdugu yerdeki isik. Katman = sahne.png'nin maskedeki pikselleri (notr gri: isik, golge, kilifin yansimasi), saydam ve
    kirpilmis; yeri KATMANLAR'a (yazilar.json > katmanlar) yazilir, arayuz sirketin rengiyle carpar. Armanin isigi: karttaki
    beyaz arma zemininin sahnedeki rengi x ana katmanin parlaklik carpani (ekranlar > kimlik_arma > r, g, b; arayuz armanin
    renklerini bununla carpar: arma, yanindaki boyali bantla ayni isikta durur). Hata olursa katmansiz devam edilir (arayuz karti render'daki notr haliyle gosterir)."""
    import numpy as np
    del KATMANLAR[:]
    if not KIMLIK_ANA and not KIMLIK_IKINCIL:
        return
    sahne = _oku(sahne_yol)
    h, w = sahne.shape[0], sahne.shape[1]
    maske_yol = os.path.join(OUT_DIR, "kimlik_maske.png")
    kimlik_maske_ciz(maske_yol, S['Sw'], S['Sh'])
    a = _oku(maske_yol)
    top = a[:, :, 0] + a[:, :, 1]
    pay = np.where(top > 1e-4, a[:, :, 0] / np.maximum(top, 1e-4), 0.0)
    al = a[:, :, 3]
    for kod, renk, alfa in (("kimlik_ana", 0, al * pay), ("kimlik_ikincil", 1, al * (1.0 - pay) * (top > 1e-4))):
        k = katman_yaz(sahne, alfa, os.path.join(CIKTI, kod + ".png"))
        if k is not None:
            KATMANLAR.append(dict(kod=kod, renk=renk, x0=round(k[0], 5), y0=round(k[1], 5), x1=round(k[2], 5), y1=round(k[3], 5)))
    for e in EKRANLAR:
        if e.get('kod') != "kimlik_arma":
            continue
        cx = (e['x0'] + e['x1'] + e['x2'] + e['x3']) / 4.0
        cy_ = (e['y0'] + e['y1'] + e['y2'] + e['y3']) / 4.0
        px, py = int(round(cx * w)), h - 1 - int(round(cy_ * h))
        if 1 <= px < w - 1 and 1 <= py < h - 1:
            orta = np.median(sahne[py - 1:py + 2, px - 1:px + 2, :3].reshape(-1, 3), axis=0) * KATMAN_KAZANC.get("kimlik_ana.png", 1.0)
            e['r'], e['g'], e['b'] = [round(min(1.0, float(c)), 3) for c in orta]
            log("kimlik armasinin isigi:", e['r'], e['g'], e['b'])


def simge_isiklari():
    k = AYAR['simge_isik']
    return [add_area("Rk_Key", (-3.2, -4.6, 3.4), 420 * k, 3.6, (1.0, 0.97, 0.93)),
            add_area("Rk_Fill", (4.6, -3.2, 0.9), 110 * k, 4.2, (0.90, 0.95, 1.0)),
            add_area("Rk_Rim", (2.1, 4.2, 2.6), 330 * k, 2.5, (1.0, 0.98, 0.95)),
            add_area("Rk_RimL", (-3.9, 2.8, 1.2), 160 * k, 2.1, (0.92, 0.96, 1.0)),
            add_area("Rk_Top", (0.0, -0.35, 4.3), 70 * k, 3.5)]


def tema_yaz(ad):
    """Tam kalite uretimden sonra etkin temanin adini yerlesim.json > tema'ya yazar (yalniz o alan; dosyanin gerisi aynen
    kalir). UiRozetPanosu.cs panoya "rk-tema-<ad>" sinifini ekler, RozetKutusu.uss fiyat hapi / levha renklerini uydurur.
    Toon'da orijinal dosyaya degil toon klasorundeki kopyasina yazar (toon_yerlesim_kopyala)."""
    if TOON:
        return _toon_tema_yaz(ad)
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


# ------------------------------------------------------------------ toon stili (KURYE_ROZET_STIL=toon; deneme)
# Rozet panosunun "Crossroad" tarzi ikinci hali (ana menu garajinin toon denemesiyle ayni yontem: ana_menu_garaj.py > "toon stili",
# tur 3): duz renkli yuzeyler, isik DORT sert kademe (koyu / ara / orta / aydinlik), golgeler siyah degil lacivert-mor, desenler
# (ahsap damari, ezik kadife, gilyos, kenar asinmasi) kademelenmis halde korunur, kose ve nesne altlarinda AO temas golgesi.
# Kenar disleri ve gren arayuz filtresinden gelir (FircaFiltre); burada cizgi yok. Cikti AYRI klasore (Resources/UI/RozetKutusuToon/;
# dosya adlari ayni: sahne.png, kutu.png, rozet_*.png, nesne_*.png, kimlik_*.png, yazilar.json, yerlesim.json), ara dosyalar ve
# cfg.json ~/FoxCourier/hud_icons_final/rozet_kutusu_toon/. TOON kapaliyken bu bolumun hicbir satiri calismaz.
#
# YONTEM (Cycles'ta kalir): her resim iki cizimden numpy ile birlestirilir (toon_ciz):
#   RENK  : butun malzemeler kendi temel renklerini isik olarak yayar (isik, golge, yansima yok; sekme 0, az ornek). Temel rengi
#           dugum agacina bagli malzemeler (hemen hepsi: procedural) kendi desenleriyle, parlakligi kademelenmis halde: kademeler
#           malzemenin DUZ rengine ortalanir (duz renk bir kademenin ortasinda: hafif leke / ton oynamasi duz kalir, yalniz belirgin
#           ayrinti (asinmis kenar, oyuk, damar, gilyos olugu, ezik kadife) ayri kademeye duser; garajdaki sabit izgara yerine).
#           Isik yayanlar (telefon ekrani) kendi renginde. Saydamlar (PVC kilif) ve yumusak temas golgesi katmani cizilmez.
#   ISIK  : butun yuzeyler ayni mat beyaz (AO ile kose / nesne altinda koyu), sahnenin isiklari aynen (masa lambasi sert).
#   SONUC = RENK x kademe(ISIK). Isik cizimi esiklemeden once ~2 px bulaniklastirilir (sinir keskin kalir, benek gider). Esikler her
#           resmin kendi isik dagilimindan yuzdelikle (toon_yuzde; rozet / gelistirme resimlerinde toon_simge_yuzde: daha aydinlik).
# Saydam zeminli resimler (kutu.png, rozetler, gelistirmeler): alfa RENK ciziminden (yalniz nesne); bulaniklik alfa agirlikli
# (kenarda koyu sacak olmaz); yuzdelikler yalniz nesnenin piksellerinden.
#   kucuk resim (yuvadaki): golge yakalayicinin golgesi DUZ, sert kenarli lacivert leke olur (toon_golge_*).
#   <ad>_parlak.png: buyuk resmin aynisi + parlama isiginin (tek basina cizilir) en cok vurdugu yerlerde sert kenarli parlak leke
#           (toon_parlama_*): arayuz iki kareyi harmanlayinca isik rozetin ustunde "yanip soner".
# Yaka kartinin sirket rengi katmanlari toon sahne.png'den ayni yolla kesilir (boyanan parcalar notr gri kalir, lavantaya kaymaz).
# yerlesim.json: orijinali okunur (tek kaynak), toon klasorune kopyasi yazilir (tema alani oraya islenir); orijinal dosya degismez.
AYAR_TOON = dict(
    toon_golge=(0.36, 0.33, 0.44),        # 15.12: (0.33, 0.34, 0.58) lacivert-mor cok maviydi -> hafif mor, az doygun | koyu golge kademesi: temel renk x bu (lacivert-mor)
    toon_ara=(0.56, 0.53, 0.62),          # 15.12: eski (0.53, 0.53, 0.75) | ara kademe
    toon_orta=(0.80, 0.78, 0.82),         # 15.12: eski (0.77, 0.76, 0.92); neredeyse notr | orta kademe
    toon_acik=(1.08, 1.05, 1.02),       # aydinlik kademe (temel rengin kendisi; hafif parlak ve sicak)
    toon_yuzde=(20.0, 42.0, 66.0),      # sahne.png / kutu.png esikleri: isik parlakliginin yuzdelikleri (uc deger = dort kademe; iki deger = uc)
    toon_simge_yuzde=(10.0, 26.0, 50.0),    # rozet / gelistirme resimlerinin yuzdelikleri (nesnenin yarisi aydinlik kademede)
    toon_esik=None,                     # sahne icin elle esik (isik cizimindeki parlaklik, 0-1; 2 ya da 3 deger); None: yuzdelik
    toon_gecis=0.004,                   # kademe sinirinin yari genisligi (parlaklik birimi; kucuk = keskin sinir)
    toon_doygunluk=1.25,                # sahnede temel renklerin doygunlugu (1 = aynen)
    toon_simge_doygunluk=1.15,          # rozet / gelistirme resimlerinde (emaye zaten canli)
    toon_taban=(0.040, 0.034, 0.050),     # 15.12: eski (0.030, 0.032, 0.075) koyu lacivert -> notr koyu | en koyu renk (siyah yerine koyu lacivert): sonuc = s + (1 - s) x bu
    toon_isik_renk=0.2,                 # aydinlik kademede isigin renginin (sicak lamba) payi (0 = tamamen duz)
    toon_isik_poz=0.0,                  # isik ciziminin pozlamasi (o resmin pozlamasina eklenir)
    toon_isik_bulanik=2.0,              # isik cizimine ESIKLEMEDEN ONCE kutu bulanikligi (piksel, 1920 genislikte; kucuk resimde orantili)
    toon_simge_bulanik=1.0,             # ... rozet / gelistirme resimlerinde (piksel, 640 px'lik karede)
    toon_yumusat=56.0,                  # LEKE: isigin kenar korumali dusuk frekans suzgecinin yaricapi (piksel, 1920 genislikte; 0 = kapali).
                                        # Esikten once, sahne.png ve kutu.png'de (rozet resimlerinde yok); duz yuzeyde kademe siniri temiz egri
    toon_yumusat_esik=0.10,             # ... kenar esigi (en ust kademe esiginin orani): pencerede bundan kucuk isik oynamasi duzlenir,
                                        # buyuk sicrama (nesne siniri, yuz yonu, golge kenari) yerinde kalir. Buyuk = daha cok duzler
    toon_yumusat_tekrar=2,              # ... suzgecin ust uste uygulanma sayisi
    toon_yumusat_ayrinti=(0.03, 0.08),  # ... ayrinti maskesi: ~2 px pencerede isik oynamasi (en ust esige oranla) ilk degerin altinda
                                        # = duz yuzey (tam duzlenir), ikincinin ustunde = ayrinti (dikis, oyuk, kenar: aynen)
    toon_ao=0.65,                       # temas golgesi: isik cizimindeki mat beyazin kose / nesne altinda koyulasma payi (0 = kapali)
    toon_ao_tavan=0.0,                  # LEKE: asagi bakan yuzlerde temas golgesinin payi (1 = digerleri gibi, 0 = yok)
    toon_ao_mesafe=0.45,                # ... AO isinlarinin boyu, sahnede (birim; 1 birim = 6.5 cm -> ~3 cm)
    toon_simge_ao_mesafe=0.16,          # ... rozet / gelistirme resimlerinde (rozetin yaricapi 1 birim)
    toon_beyaz=0.6,                     # isik cizimindeki mat beyazin yansitmasi
    toon_emisyon=1.0,                   # isik yayan malzemelerin cevreye verdigi isik carpani
    toon_dolgu=0.35,                    # dolgu isiklarinin (soguk tavan dolgusu, kutunun kendi dolgulari) guc carpani
    toon_isik_boy=0.35,                 # masa lambasinin yumusaklik boyu carpani (sert golge)
    toon_ornek_renk=48,                 # renk ciziminin ornek sayisi (kenar yumusatma)
    toon_alfa_esik=0.3,                 # alfa dokulu baskilar (asinmis muhur): bu degerin ustu DUZ opak, alti yok
    toon_lavanta=0.15,                    # 15.12: eski 0.40 | notr (doygunlugu dusuk) malzeme renklerinin lavantaya kayma payi (0 = kapali)
    toon_lavanta_renk=(0.92, 0.92, 1.06),  # 15.12: eski (0.80, 0.84, 1.18)
    toon_desenli=None,                  # deseni korunan malzemeler (ad on ekleri); None = temel rengi dugume bagli HEPSI
    toon_duz=(),                        # deseni olsa da tek duz renk kalacak malzemeler (ad on ekleri; or. ["Rk_kadife"])
    toon_gizle=("Rk_temas", "Rk_cam_parlama"),   # toon'da hic cizilmeyen malzemeler (yumusak, yari saydam golge / yansima katmanlari)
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
    toon_golge_esik=0.22,               # kucuk resimde yakalanan golgenin (alfa) esigi: ustu duz golge
    toon_golge_renk=(0.07, 0.06, 0.17), # ... golgenin rengi (goruntu degeri) ve opakligi
    toon_golge_alfa=0.55,
    toon_parlama_yuzde=72.0,            # <ad>_parlak.png: parlama isiginin nesnedeki dagiliminin bu yuzdeliginin ustu parlar
    toon_parlama_renk=(1.32, 1.27, 1.14),   # ... parlayan yerde temel renk x bu + toon_parlama_beyaz
    toon_parlama_beyaz=0.10,
    toon_parlama_poz=-2.5,              # ... parlama isigi ciziminin pozlamasi (patlamasin: dagilim okunur kalsin)
    # TUR 6 (14.12, "detaylar cok gitmis"): YENI YONTEM "pass" (varsayilan; ayrinti: Tools/Blender/toon_gecis.py). Malzemelere
    # dokunulmaz: orijinal malzemelerle tek cizim, render pass'leri; RENK = DiffCol (emaye, gilyos, kadife, kagit, yazi aynen) x
    # isigin kucuk olcekli ayrintisi + kademeli parlama; ISIK = gercek isik x AO. Ayni dosyalara (toon_renk*.png / toon_isik*.png)
    # yazilir, alfa = Combined'in alfasi (saydam zeminde duz alfa; DiffCol alfaya bolunur): kademe birlesimi, esikler, parlak kare
    # AYNEN. Golge yakalayicili kucuk resimde ISIK eski yolla (golgenin alfasi ondan), RENK pass'ten. Desen / gurultu / lavanta
    # ayarlari yalniz "eski" yolda.
    toon_yontem="pass",                 # "pass" (varsayilan) | "eski"
    toon_pass_doygunluk=1.15,           # pass: DiffCol'un toplam doygunlugu (sahnede; rozet resimleri toon_simge_doygunluk oraninda)
    toon_ayrinti_isik=0.5,              # pass: isigin yuksek frekansli bileseninin geri eklenen payi
    toon_parlak=0.6,                    # pass: kademeli parlama (Glossy) payi
    toon_renk_sade=0.0,                 # pass: istege bagli hafif renk sadelestirme (0 = KAPALI)
    toon_pass_isik_kaynak="karma",      # pass: "karma" | "goruntu" | "ham"
)
if TOON:
    AYAR.update(AYAR_TOON)      # toon varsayilanlari (toon'un kendi cfg.json'u bunlari da ezebilir: OUT_DIR)
TOON_DURUM = {}      # 'cift': malzeme adi -> (renk malzemesi, isik malzemesi); 'isikli': guc eslemesi; ortak malzemeler; 'boyanir'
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
    _MADE['materials'].append(m)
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


def _toon_soket_rengi(sok, derinlik=0):
    """Bir renk girdisine bagli dugum agacini makul TEK renge indirir (dogrusal r, g, b); indirilemezse None (yalniz malzemenin
    adli rengi yokken yedek: bu betigin malzemeleri duz renklerini diffuse_color'a da yazar)."""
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
        return tuple(x * (1.0 - f) + y * f for x, y in zip(a, b))
    for ad in ("Color", "Color1", "Image"):
        if ad in n.inputs:
            return _toon_soket_rengi(n.inputs[ad], derinlik + 1)
    return None


def _toon_incele(mat):
    """Malzemenin toon icin ozeti: tur ('duz' | 'isikli' | 'saydam' | 'aynen'), renk (duz temel renk, dogrusal), em_renk ve
    em_bagli (isima rengi dugume bagli mi), alfa_bagli (alfa dokulu: asinmis baski), guc okuma yeri (dugum adi, girdi adi)."""
    oz = dict(tur='duz', renk=(0.5, 0.5, 0.5), em_renk=None, em_bagli=False, alfa_bagli=False, b=None, guc_yer=None, desenli=False)
    if any(mat.name.startswith(a) for a in (AYAR.get('toon_gizle') or ())):
        oz['tur'] = 'saydam'
        return oz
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
        r = _toon_soket_rengi(yuzey.inputs["Color"]) or dc
        oz.update(tur='isikli', renk=r, em_renk=r, em_bagli=yuzey.inputs["Color"].is_linked, guc_yer=(yuzey.name, "Strength"))
        return oz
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
    renk = dc if isaretli else (_toon_soket_rengi(temel) or dc)
    oz['renk'] = tuple(max(0.0, min(1.0, float(x))) for x in renk)
    secili = AYAR.get('toon_desenli')
    oz['desenli'] = bool(temel.is_linked and (secili is None or any(mat.name.startswith(a) for a in secili))
                         and not any(mat.name.startswith(a) for a in (AYAR.get('toon_duz') or ())))
    if oz['desenli'] and _toon_gk_ad_duz(mat.name):
        oz['desenli'] = False          # TUR 5 ad kurali: kagit / not / fis... desensiz duz renk
    # saydam: gecirgen cam ya da sabit dusuk alfa (PVC kilif): toon'da gorunmez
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
    # isik yayan (telefon ekraninin ogeleri): guc > 0 ve renk siyah degil
    er, eg = _toon_gir(b, _TOON_EM_RENK), _toon_gir(b, ("Emission Strength",))
    try:
        guc = float(eg.default_value) if eg is not None else (1.0 if er is not None else 0.0)
        if er is not None and guc > 1e-4:
            if er.is_linked:
                oz.update(tur='isikli', em_bagli=True, em_renk=_toon_soket_rengi(er) or oz['renk'])
            else:
                c = tuple(float(x) for x in er.default_value[:3])
                if max(c) > 1e-4:
                    oz.update(tur='isikli', em_renk=c)
            if oz['tur'] == 'isikli' and eg is not None:
                oz['guc_yer'] = (b.name, eg.name)
    except Exception as e:
        log("toon: isima okunamadi (duz sayildi):", mat.name, e)
    return oz


def _toon_lavanta(c):
    """Notr (doygunlugu dusuk) duz rengi lavantaya kaydirir (dogrusal -> dogrusal; hesap goruntu degerinde): beyaz kagit, seramik
    ve gumus periwinkle'a doner; canli renkler (kirmizi kadife, altin) aynen, sicak notrler (ahsap, krem) ceyrek payla."""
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


def _toon_ortak(ad):
    """Ortak malzemeler: 'beyaz' (isik cizimindeki mat beyaz; kose ve nesne altlarinda AO ile koyulasir), 'saydam' (gorunmez)."""
    if ad in TOON_DURUM:
        return TOON_DURUM[ad]
    m, nt, cik = _toon_bos_mat("Toon_" + ad)
    if ad == 'saydam':
        d = nt.nodes.new("ShaderNodeBsdfTransparent")
    else:
        k = float(AYAR['toon_beyaz'])
        d = nt.nodes.new("ShaderNodeBsdfDiffuse")
        d.inputs["Color"].default_value = (k, k, k, 1.0)
        g = float(AYAR.get('toon_ao', 0.0))
        if g > 1e-4:
            try:
                ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
                ao.inputs["Distance"].default_value = float(AYAR['toon_ao_mesafe'])
                try:
                    ao.samples = 8
                except Exception:
                    pass
                r = nt.nodes.new("ShaderNodeMapRange")
                for gad, v in (("From Min", 0.35), ("From Max", 0.95), ("To Min", k * (1.0 - g)), ("To Max", k)):
                    r.inputs[gad].default_value = v
                nt.links.new(ao.outputs["AO"], r.inputs["Value"])
                rc = _toon_ao_tavan(nt, r.outputs[0], k)
                nt.links.new(rc, d.inputs["Color"])
                TOON_DURUM['ao_dugum'] = ao.name
            except Exception as e:
                log("toon: AO dugumu kurulamadi (temas golgesi yok):", e)
    nt.links.new(d.outputs[0], cik.inputs["Surface"])
    TOON_DURUM[ad] = m
    return m


def _toon_ao_tavan(nt, sok, k):
    """LEKE (ana_menu_garaj.py > _toon_ao_renk ile ayni dugumler): asagi bakan yuzlerde AO payi: sonuc = sok + (k - sok) x tavan x
    pay; pay = 1 - toon_ao_tavan. pay 0 ise sok aynen (eski davranis). -> soket"""
    pay = 1.0 - float(AYAR.get('toon_ao_tavan', 1.0))
    if pay <= 1e-6:
        return sok
    try:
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
        nt.links.new(sok, fark.inputs[1])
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
        nt.links.new(sok, top.inputs[0])
        nt.links.new(pd.outputs[0], top.inputs[1])
        return top.outputs[0]
    except Exception as e:
        log("toon: tavan AO ayari kurulamadi (AO her yerde):", e)
        return sok


def _toon_ao_mesafe(mesafe):
    """Mat beyazin AO isin boyu (sahnede ve rozet resimlerinde olcu farkli)."""
    m = _toon_ortak('beyaz')
    try:
        ad = TOON_DURUM.get('ao_dugum')
        if ad:
            m.node_tree.nodes[ad].inputs["Distance"].default_value = float(mesafe)
    except Exception as e:
        log("toon: AO mesafesi ayarlanamadi:", e)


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
            log("toon: resim", img.name, "kontrast %.3f, keskin kenar %.5f ->" % (kontrast, oran), "yumusak" if sonuc else "yapisal")
    except Exception as e:
        log("toon: resim incelenemedi (yapisal sayildi):", img.name, e)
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
            r = _toon_gk_resim_rengi(n.image)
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
            log("toon: gurultu duzlenemedi (aynen):", ad, n.name, e)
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
        log("toon: yumusak gurultu", "duzlendi" if duz else "kisildi", ad, sayi, "baglanti;", "yapisal desen var" if yapisal else "desen yok")
    return yapisal

def _toon_gk_resim_rengi(img):
    """Goruntu dokusunun ortalama rengi (dogrusal r, g, b; yumusak resmin duzlenecegi renk); okunamazsa None. Bir kez hesaplanir."""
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
        log("toon: doku ortalamasi alinamadi:", img.name, e)
    onb[img.name] = renk
    return renk


def _toon_renk_mat(mat, oz):
    """RENK cizimindeki malzeme: duz rengini (isik yayan: isima rengini) isik olarak yayar. Alfa, desen ya da isima rengi dugume
    bagliysa malzemenin KOPYASI uzerinde (bagli dugumler kopyada durur); degilse tek dugumlu yeni malzeme. -> (malzeme, isima dugumu adi)"""
    isikli = oz['tur'] == 'isikli'
    desenli = bool(oz.get('desenli')) and not isikli
    if oz['b'] is not None and (oz['alfa_bagli'] or desenli or (isikli and oz['em_bagli'])):
        m = mat.copy()
        m.name = "Toon_renk_" + mat.name
        _MADE['materials'].append(m)
        nt = m.node_tree
        b = nt.nodes.get(oz['b'])
        cik = _toon_cikis_dugumu(nt)
    else:
        m, nt, cik = _toon_bos_mat("Toon_renk_" + mat.name)
        b = None
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.0
    c = oz['em_renk'] if isikli and oz['em_renk'] is not None else oz['renk']
    boyanir = mat.name in TOON_DURUM.get('boyanir', ())
    if not isikli and not boyanir:
        c = _toon_lavanta(c)
    em.inputs["Color"].default_value = (c[0], c[1], c[2], 1.0)
    if b is not None and isikli and oz['em_bagli']:
        nt.links.new(_toon_gir(b, _TOON_EM_RENK).links[0].from_socket, em.inputs["Color"])
    elif b is not None and desenli:
        try:
            # deseni kademele: parlaklik goruntu (gamma) uzayinda, malzemenin DUZ renginin parlakligina ortalanmis izgarada en yakin
            # kademeye yuvarlanir, renk ayni oranla carpilir (ton korunur). En koyu kademe adimin dortte biri (tam siyah yok).
            yapisal = _toon_gurultu_duzle(nt, b, mat.name)    # TUR 5: yumusak gurultu ortalamaya (kamuflaj lekesi yok)
            adim = 1.0 / max(1, int(AYAR['toon_desen_kademe']) - 1)
            p0 = sum(oz['renk'][i] * TOON_PARLAKLIK[i] for i in range(3))
            lg0 = max(1e-3, p0) ** (1.0 / 2.2)
            kay = b.inputs["Base Color"].links[0].from_socket
            son_renk = kay                 # desen tamamen yumusakti (duzlendi): kademeleme yok
            if yapisal:
                bw = nt.nodes.new("ShaderNodeRGBToBW")
                nt.links.new(kay, bw.inputs[0])
                lg = _islem(nt, 'POWER', _islem(nt, 'MAXIMUM', bw.outputs[0], 1e-4), 1.0 / 2.2)
                q = _islem(nt, 'ADD', _islem(nt, 'SNAP', _islem(nt, 'ADD', lg, adim * 0.5 - lg0), adim), lg0)
                q = _islem(nt, 'MAXIMUM', q, adim * 0.25)
                f = _islem(nt, 'POWER', _islem(nt, 'DIVIDE', q, lg), 2.2)
                son_renk = _karistir(nt, 1.0, kay, f, 'MULTIPLY')
            if not boyanir:
                lv = _toon_lavanta(oz['renk'])
                oran = tuple(lv[i] / max(1e-4, oz['renk'][i]) for i in range(3))
                if any(abs(x - 1.0) > 1e-3 for x in oran):
                    son_renk = _karistir(nt, 1.0, son_renk, oran, 'MULTIPLY')
            nt.links.new(son_renk, em.inputs["Color"])
        except Exception as e:
            log("toon: desen kademelenemedi (duz renk):", mat.name, e)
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
    return m, em.name


def _toon_isik_mat(mat, oz):
    """ISIK cizimindeki isik yayan malzeme: sahneye kendi rengiyle isik verir (mat beyaz + isima), kameraya MACENTA gorunur
    (toon_birlestir isik yayani bundan tanir: kademe rengi uygulanmaz, kendi parlak renginde kalir). -> (malzeme, isima dugumu adi)"""
    m, nt, cik = _toon_bos_mat("Toon_isik_" + mat.name)
    k = float(AYAR['toon_beyaz'])
    df = nt.nodes.new("ShaderNodeBsdfDiffuse")
    df.inputs["Color"].default_value = (k, k, k, 1.0)
    em = nt.nodes.new("ShaderNodeEmission")
    c = oz['em_renk'] if oz['em_renk'] is not None else oz['renk']
    em.inputs["Color"].default_value = (c[0], c[1], c[2], 1.0)
    em.inputs["Strength"].default_value = 0.0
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
    return m, em.name


def toon_cift(mat):
    """Malzemenin toon karsiliklari: (RENK cizimindeki, ISIK cizimindeki). Ilk istendiginde kurulur; kurulamazsa malzemenin
    kendisi (o parca orijinal gorunumuyle kalir, log'a yazilir)."""
    ciftler = TOON_DURUM.setdefault('cift', {})
    if mat.name in ciftler:
        return ciftler[mat.name]
    cift = (mat, mat)
    try:
        oz = _toon_incele(mat)
        if oz['tur'] == 'saydam':
            cift = (_toon_ortak('saydam'), _toon_ortak('saydam'))
        elif oz['tur'] == 'isikli':
            rm = _toon_renk_mat(mat, oz)[0]
            im, i_em = _toon_isik_mat(mat, oz)
            guc = 1.0
            if oz['guc_yer'] is not None:
                guc = float(mat.node_tree.nodes[oz['guc_yer'][0]].inputs[oz['guc_yer'][1]].default_value)
            im.node_tree.nodes[i_em].inputs["Strength"].default_value = guc * float(AYAR['toon_emisyon'])
            TOON_DURUM['isikli'] = TOON_DURUM.get('isikli', 0) + 1
            cift = (rm, im)
        elif oz['tur'] == 'duz':
            cift = (_toon_renk_mat(mat, oz)[0], _toon_ortak('beyaz'))
    except Exception as e:
        log("UYARI toon malzemesi kurulamadi (orijinal kaldi):", mat.name, repr(e))
        cift = (mat, mat)
    ciftler[mat.name] = cift
    return cift


def _toon_slotlar():
    """Sahnedeki butun ag / egri / yazi verilerinin malzeme yuvalari: [(veri, [malzemeler])] (o anki, yani ORIJINAL malzemeler)."""
    liste, gorulen = [], set()
    for o in SC.objects:
        me = getattr(o, 'data', None)
        if me is None or not hasattr(me, 'materials'):
            continue
        anahtar = (o.type, me.name)
        if anahtar in gorulen:
            continue
        gorulen.add(anahtar)
        liste.append((me, [me.materials[i] for i in range(len(me.materials))]))
    return liste


def _toon_uygula(slotlar, hangi):
    """Yuvalara toon karsiliklarini koyar (hangi: 0 RENK, 1 ISIK)."""
    for me, mats in slotlar:
        for i, m in enumerate(mats):
            if m is not None:
                me.materials[i] = toon_cift(m)[hangi]


def _toon_geri(slotlar):
    for me, mats in slotlar or ():
        for i, m in enumerate(mats):
            try:
                me.materials[i] = m
            except Exception:
                pass


def _toon_saydamlari_gizle(slotlar):
    """Butun malzemesi toon'da gorunmez olan nesneler (PVC kilif, kilifin yansimasi, yumusak temas golgesi) hic cizilmez:
    gorunmezlerdi ama isik ciziminde AO isinlarini keserlerdi (altlarindaki kart kararirdi). Gizli kalirlar (toon'da hep)."""
    sy = _toon_ortak('saydam')
    saydam_veri = set()
    for me, mats in slotlar:
        if mats and all(m is not None and toon_cift(m)[0] is sy for m in mats):
            saydam_veri.add(me.name)
    n = 0
    for o in SC.objects:
        me = getattr(o, 'data', None)
        if me is not None and hasattr(me, 'materials') and me.name in saydam_veri and not o.hide_render:
            o.hide_render = True
            n += 1
    if n:
        log("toon: %d saydam nesne gizlendi" % n)


def toon_boyanirlari_isaretle():
    """Sirket rengine boyanan parcalarin (yaka karti) malzemeleri notr gri KALIR (lavantaya kaydirilmaz; arayuz sirket rengiyle
    carpar). Malzemelerin toon karsiliklari kurulmadan ONCE cagrilir (masa_ciz'den hemen sonra)."""
    boyanir = TOON_DURUM.setdefault('boyanir', set())
    for o in list(KIMLIK_ANA) + list(KIMLIK_IKINCIL):
        try:
            for m in o.data.materials:
                if m is not None:
                    boyanir.add(m.name)
        except Exception:
            pass


def toon_isiklari_sertlestir(lamba_isiklari, dolgular):
    """sahne.png'nin isiklari: masa lambasinin kaynagi kuculur (sert golge), soguk tavan dolgusu ve kutunun kendi dolgulari kisilir
    (golge tek, duz bir kademe olsun). Yalniz o cizimin isiklarina dokunur (cizimden sonra zaten silinir / eski gucune doner)."""
    kd, kb = float(AYAR['toon_dolgu']), float(AYAR['toon_isik_boy'])
    for lo in lamba_isiklari:
        try:
            if getattr(lo, 'type', '') != 'LIGHT':
                continue
            ld = lo.data
            if lo.name.startswith("Rk_masa_lambasi"):
                ld.shadow_soft_size = ld.shadow_soft_size * kb
            elif ld.type == 'SUN':
                ld.angle = min(ld.angle, math.radians(0.6))
            else:
                ld.energy = ld.energy * kd
        except Exception as e:
            log("toon: isik ayarlanamadi:", getattr(lo, 'name', '?'), e)
    for lo in dolgular:
        try:
            lo.data.energy = lo.data.energy * kd
        except Exception:
            pass
    log("toon isiklari: lamba boyu x%.2f, dolgular x%.2f" % (kb, kd))


def _kutu_bulanik(a, r, np):
    """Kutu bulanikligi (kumulatif toplamla). a: (h, w, k) float32, r: yaricap (piksel)."""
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


def _toon_bulanik(a, r, np, w=None):
    """Kutu bulanikligi; w (h, w) verilirse agirlikli (saydam zeminde nesnenin disi hesaba girmez: kenar kararmaz)."""
    if r < 1:
        return a
    if w is None:
        return _kutu_bulanik(a, r, np)
    w3 = w[:, :, None].astype(np.float32)
    pay = _kutu_bulanik(a * w3, r, np)
    payda = _kutu_bulanik(w3, r, np)
    return np.where(payda > 1e-4, pay / np.maximum(payda, 1e-4), a).astype(np.float32)


# LEKE DUZELTMESI (ana_menu_garaj.py > TUR 4 ile ayni; commit ad1ede37): genis duz yuzeyde isik cok yavas degisir; isik
# ciziminin dusuk frekansli gurultusu (az ornek + denoiser lekesi) ve kose AO'su bu gecisin kademe sinirini amip gibi
# dalgalandirir. sahne.png ve kutu.png'de (toon_ciz) esikten once isik parlakligi kenar korumali dusuk frekans suzgecinden gecer
# (kendi kendine rehberli suzgec; toon_yumusat / _esik / _tekrar); kucuk ayrinti (toon_yumusat_ayrinti) suzulmemis isigi
# kullanir; asagi bakan yuzlerde AO yok (toon_ao_tavan). Rozet / gelistirme resimleri (kucuk, yalniz nesne) aynen. Yama yok:
# her resim tek parca birlesir (dikis sorunu yok). toon_yumusat 0 iken birlesim eskisiyle bayt bayt ayni.
def _toon_kutu2(a, r, np):
    """Iki kez ust uste kutu bulanikligi (yaricap r / 2 + r / 2: cadir cekirdek; tek kutunun kare izi kalmaz)."""
    h = max(1, int(round(r / 2.0)))
    return _kutu_bulanik(_kutu_bulanik(a, h, np), h, np)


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
    aynisi; ayarlar AYAR'dan). birim: esiklerin olcusu (en ust esik)."""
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
    mo = _kutu_bulanik(l, rs, np)
    d = np.sqrt(np.maximum(_kutu_bulanik(l * l, rs, np) - mo * mo, 0.0)) / birim
    d0, d1 = [float(x) for x in AYAR['toon_yumusat_ayrinti']]
    x = np.clip((d - d0) / max(1e-6, d1 - d0), 0.0, 1.0)
    w = 1.0 - x * x * (3.0 - 2.0 * x)
    w = np.clip(_kutu_bulanik(w, 2 * rs, np), 0.0, 1.0) ** 2      # ayrintinin cevresi de korunur (yumusak gecis)
    return (l + (q - l) * w).astype(np.float32)


def _toon_parlaklik(a):
    return a[:, :, 0] * TOON_PARLAKLIK[0] + a[:, :, 1] * TOON_PARLAKLIK[1] + a[:, :, 2] * TOON_PARLAKLIK[2]


def _toon_esik_bul(l, np, yuzde, sec=None):
    """Kademe esikleri (isik parlakligi; kucukten buyuge, 2 ya da 3 deger): l'nin (sec verilirse yalniz o piksellerin) yuzdelikleri.
    Uclar sinirlanir: cok karanlik / cok patlamis resimde de butun kademeler kalir."""
    v = l[sec] if sec is not None else l.ravel()
    if v.size < 16:
        v = l.ravel()
    t = [float(np.percentile(v, float(x))) for x in yuzde]
    n = len(t)
    t[-1] = max(0.04 * n, min(0.90, t[-1]))
    for i in range(n - 2, -1, -1):
        t[i] = min(t[i], t[i + 1] - 0.03)
    t[0] = max(0.03, t[0])
    for i in range(1, n):
        t[i] = max(t[i], t[i - 1] + 0.01)
    return tuple(min(0.999, x) for x in t)


def _toon_adim(x, esik, g, np):
    """Sert (g yari genislikli) basamak: x < esik - g -> 0, x > esik + g -> 1."""
    y = np.clip((x - (esik - g)) / (2.0 * g), 0.0, 1.0)
    return y * y * (3.0 - 2.0 * y)


def toon_birlestir(renk, isik, np, bulanik=0, alfa=None, yuzde=None, esik=None, doygunluk=None, yumusat_px=None):
    """RENK x kademe(ISIK). renk, isik: (h, w, 4) goruntu degerleri. alfa: (h, w) nesnenin alfasi (saydam zeminli resim; None: opak).
    esik: hazir kademe sinirlari (None: yuzde ile bu resimden). -> dict(rgb sonuc, a doygunlastirilmis duz renk, m isik yayan
    maskesi, l bulanik isik parlakligi, esik)."""
    hh, ww = min(renk.shape[0], isik.shape[0]), min(renk.shape[1], isik.shape[1])
    a = renk[:hh, :ww, :3].astype(np.float32)
    ham = isik[:hh, :ww, :3].astype(np.float32)
    w = alfa[:hh, :ww].astype(np.float32) if alfa is not None else None
    # isik yayanlar kameraya macenta gorunur: m = 1. Isik hesabinda beyaz sayilir, kademe rengi uygulanmaz.
    m = np.clip((np.minimum(ham[:, :, 0], ham[:, :, 2]) - ham[:, :, 1] - 0.3) / 0.5, 0.0, 1.0)[:, :, None]
    li = ham * (1.0 - m) + m
    li = _toon_bulanik(li, int(bulanik), np, w)      # esikten once: sinir keskin kalir, benek gider
    l0 = _toon_parlaklik(li)
    l = np.maximum(l0, m[:, :, 0])
    if esik is None:
        e = AYAR.get('toon_esik') if yuzde is None else None
        if e:
            esik = tuple(float(x) for x in e)
        else:
            sec = (m[:, :, 0] < 0.5)
            if w is not None:
                sec = sec & (w > 0.5)
            esik = _toon_esik_bul(l, np, yuzde if yuzde is not None else AYAR['toon_yuzde'], sec)
    esikler = sorted(float(x) for x in esik)[:3]
    g = max(1e-4, float(AYAR['toon_gecis']))
    if yumusat_px:
        # LEKE: esikler suzulmemis isikla bulundu (yuzdelikler degismez); kademe suzulmus isiktan (yumusat_px: resmin eni)
        l = np.maximum(_toon_yumusat(l0, yumusat_px, esikler[-1], np), m[:, :, 0])

    def vek(ad):
        return np.array([float(x) for x in AYAR[ad][:3]], dtype=np.float32)
    renkler = [vek('toon_golge'), vek('toon_ara'), vek('toon_orta'), vek('toon_acik')] if len(esikler) >= 3 \
        else [vek('toon_golge'), vek('toon_orta'), vek('toon_acik')]
    k = float(AYAR['toon_isik_renk'])
    if k > 1e-4:
        # isigin rengi (sicak lamba): genis bulanik, yalniz aydinlik kademede ve kisik (yuzey duz kalsin)
        lb = _toon_bulanik(li, max(2, int(round(0.012 * ww))), np, w)
        kro = np.clip(lb / np.maximum(_toon_parlaklik(lb), 1e-3)[:, :, None], 0.75, 1.25)
        renkler[-1] = renkler[-1] * (1.0 + k * (kro - 1.0))
    gri = a.mean(axis=2, keepdims=True)
    a = np.clip(gri + (a - gri) * float(AYAR['toon_doygunluk'] if doygunluk is None else doygunluk), 0.0, 1.0)
    s = np.zeros_like(a)
    onceki = None
    for i, c in enumerate(renkler):
        if i < len(esikler):
            wk = _toon_adim(l, esikler[i], g, np)[:, :, None]
            if onceki is not None:
                wk = np.minimum(onceki, wk)
        else:
            wk = 0.0
        pay = (1.0 if onceki is None else onceki) - wk          # bu kademenin payi
        s = s + a * c * pay
        onceki = wk
    s = np.clip(s, 0.0, 1.0)
    tb = vek('toon_taban')
    s = s + (1.0 - s) * tb
    s = s * (1.0 - m) + a * m          # isik yayanlar: kendi renkleri
    return dict(rgb=np.clip(s, 0.0, 1.0), a=a, m=m, l=l, esik=tuple(esikler))


def _toon_yaz(rgb, alfa, hedef, np):
    """(h, w, 3) renk + (h, w) alfa (None: opak, alfasiz PNG) -> hedef."""
    h, w = rgb.shape[0], rgb.shape[1]
    cik = np.ones((h, w, 4), dtype=np.float32)
    cik[:, :, :3] = np.clip(rgb, 0.0, 1.0)
    if alfa is not None:
        cik[:, :, 3] = np.clip(alfa[:h, :w], 0.0, 1.0)
    img = bpy.data.images.new("Rk_toon", w, h, alpha=alfa is not None)
    try:
        try:
            img.alpha_mode = 'STRAIGHT'
        except Exception:
            pass
        img.pixels.foreach_set(cik.ravel())
        img.filepath_raw = hedef
        img.file_format = 'PNG'
        img.save()
    finally:
        bpy.data.images.remove(img)
    log("yazildi (toon)", hedef, "%dx%d" % (w, h))


def _toon_tg():
    """toon_gecis.py'nin ad alani (pass yontemi; ilk istendiginde ayri bir ad alaninda calistirilir, sonra bellekte)."""
    g = globals()
    if g.get('_TOON_TG') is None:
        adaylar = [os.path.join(_kok, "Tools", "Blender", "toon_gecis.py")] if _kok else []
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


def toon_gecisler(px_x, px_y, ornek, ao_mesafe, renk_gizle=(), yalniz_isik=False, isik_poz=None, ek="", saydam=None):
    """Toon gecisleri (imza, dosyalar, donus eskisiyle ayni): pass yonteminde (varsayilan) _toon_pass_gecisler, olmazsa / "eski"de
    _toon_gecisler_eski. -> (renk dizisi ya da None, isik dizisi)"""
    if _toon_pass_mi():
        try:
            return _toon_pass_gecisler(px_x, px_y, ornek, ao_mesafe, renk_gizle, yalniz_isik, isik_poz, ek, saydam)
        except Exception:
            log("UYARI toon pass: bu ve SONRAKI cizimler eski yontemle (RENK + ISIK; yontemler karismasin)\n"
            + traceback.format_exc().replace("Traceback (most recent call last):", "Iz (en son cagri sonda):"))
            AYAR['toon_yontem'] = "eski"
    return _toon_gecisler_eski(px_x, px_y, ornek, ao_mesafe, renk_gizle, yalniz_isik, isik_poz, ek, saydam)


def _toon_pass_gecisler(px_x, px_y, ornek, ao_mesafe, renk_gizle=(), yalniz_isik=False, isik_poz=None, ek="", saydam=None):
    """YENI YONTEM (toon_gecis.py): orijinal malzemelerle tek cizim (saydam nesneler eskisi gibi gizli), render pass'leri ->
    OUT_DIR/toon_renk<ek>.png ve toon_isik<ek>.png (eski gecislerle ayni anlam; alfa = Combined'in alfasi). renk_gizle verilirse
    (golge yakalayici: ISIK'in alfasi nesne + golge olmali) RENK o nesneler gizliyken pass'ten, ISIK eski yolla. Film, gorunum ve
    pozlama cikista eski haline doner. -> (renk dizisi ya da None, isik dizisi)"""
    import numpy as np
    y_renk, y_isik = os.path.join(OUT_DIR, "toon_renk%s.png" % ek), os.path.join(OUT_DIR, "toon_isik%s.png" % ek)
    r, vs = SC.render, SC.view_settings
    onceki = (vs.exposure, r.film_transparent, r.image_settings.color_mode)
    poz = float(isik_poz) if isik_poz is not None else float(onceki[0]) + float(AYAR['toon_isik_poz'])
    tg = _toon_tg()
    ay = tg['tg_ayar'](AYAR)
    doy = float(ay('toon_pass_doygunluk')) / max(1e-3, float(AYAR.get('toon_doygunluk', 1.0)))
    slotlar = _toon_slotlar()
    gizli = []
    t0 = time.time()
    bilgi = None
    try:
        for me, mats in slotlar:      # karsiliklar (saydam turu) yuvalar degismeden once kurulur
            for m in mats:
                if m is not None:
                    toon_cift(m)
        _toon_saydamlari_gizle(slotlar)
        if saydam is not None:
            r.film_transparent = bool(saydam)
        yalniz_renk = bool(renk_gizle) and not yalniz_isik
        if yalniz_renk:
            for o in renk_gizle:
                if o is not None and not o.hide_render:
                    o.hide_render = True
                    gizli.append(o)
        g = tg['tg_ciz'](SC, lambda y: ciz(y, px_x, px_y, ornek), os.path.join(OUT_DIR, "toon_gecis%s.exr" % ek), ao_mesafe, ay, log)
        renk, isik, bilgi = tg['tg_renk_isik'](g, ay, poz, px_x, doy, AYAR.get('toon_ao_tavan', 1.0), log)
        if not yalniz_isik:
            _yaz(renk, y_renk)
        if not yalniz_renk:
            _yaz(isik, y_isik)
    finally:
        for o in gizli:
            o.hide_render = False
        vs.exposure = onceki[0]
        r.film_transparent = onceki[1]
        r.image_settings.color_mode = onceki[2]
    if bool(renk_gizle) and not yalniz_isik:
        # golge yakalayicili ISIK eski yolla (alfa = nesne + golge); RENK yukarida pass'ten
        _toon_gecisler_eski(px_x, px_y, ornek, ao_mesafe, (), True, poz, ek, saydam)
    log("toon pass%s: %.0f sn" % (ek, time.time() - t0), bilgi if bilgi is not None else "")
    return (None if yalniz_isik else _oku(y_renk)), _oku(y_isik)


def _toon_gecisler_eski(px_x, px_y, ornek, ao_mesafe, renk_gizle=(), yalniz_isik=False, isik_poz=None, ek="", saydam=None):
    """ESKI YONTEM. RENK ve ISIK cizimleri (OUT_DIR/toon_renk<ek>.png, toon_isik<ek>.png) -> (renk dizisi ya da None, isik dizisi).
    renk_gizle: yalniz RENK ciziminde gizlenen nesneler (golge yakalayici: alfa yalniz nesneden gelsin). yalniz_isik: RENK cizilmez
    (parlama isigi). isik_poz: isik ciziminin pozlamasi (None: o anki pozlama + toon_isik_poz). saydam: film (None: o anki).
    Malzeme yuvalari, gorunum donusumu, pozlama ve Cycles ayarlari cikista eski haline doner."""
    y_renk, y_isik = os.path.join(OUT_DIR, "toon_renk%s.png" % ek), os.path.join(OUT_DIR, "toon_isik%s.png" % ek)
    r, vs, cy = SC.render, SC.view_settings, SC.cycles
    onceki = (vs.view_transform, vs.look, vs.exposure, r.film_transparent, r.image_settings.color_mode)
    ayarlar = {}
    for ad in ("use_denoising", "max_bounces", "use_adaptive_sampling"):
        try:
            ayarlar[ad] = getattr(cy, ad)
        except Exception:
            pass
    slotlar = _toon_slotlar()
    gizli = []
    try:
        _toon_ao_mesafe(ao_mesafe)
        for me, mats in slotlar:      # karsiliklar yuvalar degismeden once kurulur
            for m in mats:
                if m is not None:
                    toon_cift(m)
        _toon_saydamlari_gizle(slotlar)
        if saydam is not None:
            r.film_transparent = bool(saydam)
        r.image_settings.color_mode = 'RGBA' if r.film_transparent else 'RGB'
        try:
            vs.view_transform = 'Standard'       # renkler ve isik miktari bozulmadan (AgX / Khronos egri uygular)
        except Exception:
            pass
        try:
            vs.look = 'None'
        except Exception:
            pass
        if not yalniz_isik:
            # 1) RENK: duz renkler isik olarak; isik, golge, sekme yok
            vs.exposure = 0.0
            _toon_uygula(slotlar, 0)
            for ad, deger in (("use_denoising", False), ("max_bounces", 0), ("use_adaptive_sampling", False)):
                try:
                    setattr(cy, ad, deger)
                except Exception:
                    pass
            for o in renk_gizle:
                if o is not None and not o.hide_render:
                    o.hide_render = True
                    gizli.append(o)
            ciz(y_renk, px_x, px_y, max(8, min(int(ornek), int(AYAR['toon_ornek_renk']))))
            for o in gizli:
                o.hide_render = False
            del gizli[:]
            for ad, deger in ayarlar.items():
                try:
                    setattr(cy, ad, deger)
                except Exception:
                    pass
        # 2) ISIK: mat beyaz yuzeyler, sahnenin isiklari
        _toon_uygula(slotlar, 1)
        vs.exposure = float(isik_poz) if isik_poz is not None else float(onceki[2]) + float(AYAR['toon_isik_poz'])
        ciz(y_isik, px_x, px_y, ornek)
    finally:
        _toon_geri(slotlar)
        for o in gizli:
            o.hide_render = False
        for ad, deger in ayarlar.items():
            try:
                setattr(cy, ad, deger)
            except Exception:
                pass
        try:
            vs.view_transform = onceki[0]
        except Exception:
            pass
        try:
            vs.look = onceki[1]
        except Exception:
            pass
        vs.exposure = onceki[2]
        r.film_transparent = onceki[3]
        r.image_settings.color_mode = onceki[4]
    return (None if yalniz_isik else _oku(y_renk)), _oku(y_isik)


def toon_ciz(yol, px_x, px_y, ornek, saydam=False):
    """ciz'in toon hali (sahne.png: opak; kutu.png: saydam zeminli): RENK ve ISIK cizimleri, sonra kademeli birlesim yol'a yazilir."""
    import numpy as np
    renk, isik = toon_gecisler(px_x, px_y, ornek, AYAR['toon_ao_mesafe'], saydam=saydam)
    alfa = renk[:, :, 3] if saydam else None
    b = toon_birlestir(renk, isik, np, int(round(float(AYAR['toon_isik_bulanik']) * px_x / 1920.0)), alfa, yumusat_px=px_x)
    log("toon esikleri (kademe sinirlari, koyudan aciga):", tuple(round(x, 4) for x in b['esik']))
    _toon_yaz(b['rgb'], alfa[:b['rgb'].shape[0], :b['rgb'].shape[1]] if alfa is not None else None, yol, np)


def toon_simge_ciz(ad, parlama_yeri, golge, isiklar):
    """simge_ciz'in toon hali: yuvadaki kucuk resim (duz, sert kenarli golgeyle), odak gorunumunun buyuk resmi ve parlak karesi
    (buyuk resim + parlama isiginin vurdugu yerlerde sert kenarli parlak leke). isiklar: simge isiklari (parlama cizilirken gizlenir)."""
    import numpy as np
    px, bp = int(AYAR['simge_px']), int(AYAR['buyuk_px'])
    ao = AYAR['toon_simge_ao_mesafe']
    yz, dy = AYAR['toon_simge_yuzde'], AYAR['toon_simge_doygunluk']
    g = max(1e-4, float(AYAR['toon_gecis']))

    def yaricap(p):
        return int(round(float(AYAR['toon_simge_bulanik']) * p / 640.0))

    # 1) kucuk resim: golge yakalayici yalniz isik ciziminde (alfasi = nesne + golge); nesnenin alfasi renk ciziminden
    renk, isik = toon_gecisler(px, px, AYAR['ornek_simge'], ao, renk_gizle=[golge] if golge is not None else (), saydam=True)
    hh, ww = min(renk.shape[0], isik.shape[0]), min(renk.shape[1], isik.shape[1])
    alfa = renk[:hh, :ww, 3]
    b = toon_birlestir(renk, isik, np, yaricap(px), alfa, yz, None, dy)
    rgb, cikis_alfa = b['rgb'], alfa
    if golge is not None and not golge.hide_render:
        gl = np.clip(isik[:hh, :ww, 3] - alfa, 0.0, 1.0)
        gl = _kutu_bulanik(gl[:, :, None], max(1, int(round(px / 256.0))), np)[:, :, 0]
        gl = _toon_adim(gl, float(AYAR['toon_golge_esik']), 0.04, np) * float(AYAR['toon_golge_alfa']) * (1.0 - alfa)
        gr = np.array([float(x) for x in AYAR['toon_golge_renk'][:3]], dtype=np.float32)
        cikis_alfa = np.clip(alfa + gl, 0.0, 1.0)
        rgb = (rgb * alfa[:, :, None] + gr * gl[:, :, None]) / np.maximum(cikis_alfa, 1e-4)[:, :, None]
    _toon_yaz(rgb, cikis_alfa, os.path.join(CIKTI, ad + ".png"), np)
    if bp <= 0:
        return
    # 2) buyuk resim: golge yakalayici yok (odakta nesne havada durur)
    if golge is not None:
        golge.hide_render = True
    renk, isik = toon_gecisler(bp, bp, AYAR['ornek_buyuk'], ao, saydam=True)
    hh, ww = min(renk.shape[0], isik.shape[0]), min(renk.shape[1], isik.shape[1])
    alfa = renk[:hh, :ww, 3]
    b = toon_birlestir(renk, isik, np, yaricap(bp), alfa, yz, None, dy)
    _toon_yaz(b['rgb'], alfa, os.path.join(CIKTI, ad + "_buyuk.png"), np)
    if not AYAR['odak_parlak']:
        return
    # 3) parlak kare: parlama isigi TEK BASINA (obur isiklar gizli, dusuk pozlama) -> en cok vurdugu yerler sert kenarli parlar
    pl = add_area("Rk_parlama", parlama_yeri, 1100 * AYAR['simge_isik'], 0.7, (1.0, 0.96, 0.88))
    eski = [(lo, lo.hide_render) for lo in isiklar]
    try:
        for lo in isiklar:
            lo.hide_render = True
        _, pi = toon_gecisler(bp, bp, AYAR['ornek_parlak'], ao, yalniz_isik=True, ek="_parlama", saydam=True,
                              isik_poz=float(AYAR['pozlama']) + float(AYAR['toon_parlama_poz']))
    finally:
        for lo, gz in eski:
            lo.hide_render = gz
        isiklari_sil([pl])
    h2, w2 = min(hh, pi.shape[0]), min(ww, pi.shape[1])
    al = alfa[:h2, :w2]
    lp = _toon_parlaklik(_toon_bulanik(pi[:h2, :w2, :3].astype(np.float32), yaricap(bp), np, al))
    sec = al > 0.5
    es = float(np.percentile(lp[sec], float(AYAR['toon_parlama_yuzde']))) if int(sec.sum()) > 16 else 2.0
    es = max(es, 0.02)
    pm = (_toon_adim(lp, es, g, np) * (1.0 - b['m'][:h2, :w2, 0]))[:, :, None]
    pr = np.array([float(x) for x in AYAR['toon_parlama_renk'][:3]], dtype=np.float32)
    parlak = np.clip(b['a'][:h2, :w2] * pr + float(AYAR['toon_parlama_beyaz']), 0.0, 1.0)
    rgb = b['rgb'][:h2, :w2] * (1.0 - pm) + parlak * pm
    _toon_yaz(rgb, al, os.path.join(CIKTI, ad + "_parlak.png"), np)


def _toon_tema_yaz(ad):
    """tema_yaz'in toon hali: tema adini toon klasorundeki yerlesim.json kopyasina yazar (orijinal dosya degismez)."""
    yol = os.path.join(CIKTI, "yerlesim.json")
    try:
        with open(yol, encoding="utf-8") as fh:
            metin = fh.read()
        yeni, n = re.subn(r'("tema"\s*:\s*")[^"]*(")', lambda m: m.group(1) + ad + m.group(2), metin, count=1)
        if n == 0:
            yeni, n = re.subn(r'("surum"\s*:\s*\d+\s*,)', lambda m: m.group(1) + '\n  "tema": "%s",' % ad, metin, count=1)
        if n and yeni != metin:
            with open(yol, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(yeni)
            log("yerlesim.json (toon) > tema:", ad)
    except Exception as e:
        log("UYARI: toon yerlesim.json'a tema yazilamadi:", e)


def toon_yerlesim_kopyala():
    """Toon klasorune yerlesim.json'un kopyasi (orijinali tek kaynak; kutu ona gore kurulur). Toon kopyada daha once yazilmis tema
    varsa korunur (kismi uretim, or. yalniz rozetler, temayi degistirmesin)."""
    hedef = os.path.join(CIKTI, "yerlesim.json")
    eski_tema = None
    try:
        if os.path.exists(hedef):
            with open(hedef, encoding="utf-8") as fh:
                eski_tema = json.load(fh).get("tema")
    except Exception:
        eski_tema = None
    try:
        if os.path.abspath(hedef) != os.path.abspath(YERLESIM_YOLU):
            shutil.copyfile(YERLESIM_YOLU, hedef)
            log("yerlesim (toon):", hedef)
            if eski_tema:
                tema_yaz(str(eski_tema))
    except Exception as e:
        log("UYARI: toon yerlesim.json yazilamadi (arayuz orijinal yerlesimi kullanir):", e)


# ------------------------------------------------------------------ yalniz kalem katmani (rozet masasinda yuvarlanan kalem)
# KURYE_ROZET_SADECE=kalem (Unity: Kurye Tycoon > Blender > Rozet panosu: yalniz kalem katmani; toon icin "Rozet panosu (toon
# deneme): yalniz kalem katmani"). Sahne (kutu, masa, isiklar) tam kurulur ama sahne.png CIZILMEZ; yalniz kalemin cevresindeki
# kucuk dikdortgen cizilir: 'yok' (kalem gizli), 'var' (kalem gorunur) ve maske (yalniz kalem, saydam film, az ornek). Ciktilar
# (CIKTI klasorune; sahne.png, yazilar.json, yerlesim.json ve obur resimler degismez):
#   kalem.png       kalem + masaya dusen golgesi, saydam (arayuz tiklaninca bunu yuvarlar: UiRozetMasaCanli.cs)
#   kalem_yok.png   ayni dikdortgende kalemsiz masa; alfa kalemin ve golgesinin izi (yumusak kenarli). Kalem yerinden oynayinca
#                   sahne.png'deki eski kalemi ortsun.
#   kalem_yer.json  dikdortgenin yeri (0-1), kalemin ekseni (ucuna dogru), yuvarlanma yonu (resimde yukari), yaricapi, boyu
# Golge (ky_anahtar_katmanlari_yaz'daki gibi): kalemin cevresindeki kalem_bant piksellik seritte 'var' / 'yok' parlaklik orani d;
# katman alfa = 1 - (1 - m) d (m: maske), kalem pikseli opak kalem rengi, golge pikseli yari saydam koyu.
# Toon: kademe esikleri tam karenin yuzdeliklerinden bulunur; kucuk bir dikdortgenin yuzdelikleri onlarla ayni olmaz. Bu yuzden
# 'var' toon gecisleri diskteki toon sahne.png'nin ayni dikdortgenine uydurulur (kalem_toon_esik): her pikselin kademesi
# sahne.png'den okunur, esikler bu kademeleri en iyi ayiran isik degerleridir; 'yok' bu esiklerle birlesir. Rehberli suzgec
# (toon_yumusat) dikdortgenin kenarinda farkli davranmasin diye toon cizimi kalem_toon_pay piksel genis cizilip kirpilir.
# Toon katmanin kalem pikselleri diskteki sahne.png'den: duran kalem bire bir ayni. Tahmini sure: sahnenin kurulmasi 1-2 dk +
# uc kucuk cizim (klasik ~1 dk, toon ~2 dk).
KALEM_KIPI = os.environ.get("KURYE_ROZET_SADECE", "").strip().lower() == "kalem"
MASA_ESYA = {}            # masa_ciz yazar: esya adi -> dict(nesne=[...], u, v, aci)
# kalem_pay: kalemin cevresinde cizilen pay (piksel; golge sigsin); kalem_bant: golgenin arandigi serit (piksel);
# kalem_ornek_maske: maske ciziminin ornek sayisi; kalem_toon_pay: toon ciziminin ek payi (rehberli suzgecin yaricapi kadar)
AYAR_KALEM = dict(kalem_pay=26, kalem_bant=12, kalem_ornek_maske=24, kalem_toon_pay=80)
KALEM_YARICAP = 0.056     # ms_kalem > R (alti koseli govdenin kose yaricapi; bir yuz = bir yaricap yuvarlanma)


def _kalem_ayar(ad):
    return AYAR.get(ad, AYAR_KALEM[ad])


def _kalem_noktalari(nesneler):
    """Nesnelerin dunya koordinatinda noktalari (mesh kose orneklemi; yazi egrilerinin kutu koseleri)."""
    pts = []
    for ob in nesneler:
        try:
            if ob.type == 'MESH':
                mw, vs = ob.matrix_world, ob.data.vertices
                adim = max(1, len(vs) // 800)
                for i in range(0, len(vs), adim):
                    pts.append(mw @ vs[i].co)
            elif ob.type in ('FONT', 'CURVE'):
                for c in ob.bound_box:
                    pts.append(ob.matrix_world @ Vector(c))
        except Exception as e:
            log("kalem noktalari:", getattr(ob, 'name', '?'), e)
    return pts


def _kalem_sinir(sinir, Sw, Sh):
    x0, y0, x1, y1 = sinir
    return (max(0, int(x0)), max(0, int(y0)), min(int(Sw), int(x1)), min(int(Sh), int(y1)))


def _kalem_ciz(yol, Sw, Sh, ornek, sinir, toon=False):
    """Yalniz sinir (x0, y0, x1, y1; piksel, sol ustten) dikdortgeni cizilir, cikti ona kirpilir. -> dizi (h, w, 4; satirlar alttan
    yukari) ya da toon'da toon_gecisler'in (renk, isik) ikilisi. Cikista kenar ayari kapanir."""
    r = SC.render
    x0, y0, x1, y1 = sinir
    r.resolution_x, r.resolution_y = int(Sw), int(Sh)
    r.use_border = True
    r.use_crop_to_border = True
    r.border_min_x = (x0 + 0.01) / Sw
    r.border_max_x = (x1 + 0.01) / Sw
    r.border_min_y = (Sh - y1 + 0.01) / Sh
    r.border_max_y = (Sh - y0 + 0.01) / Sh
    try:
        if toon:
            return toon_gecisler(int(Sw), int(Sh), ornek, AYAR['toon_ao_mesafe'], saydam=False)
        ciz(yol, int(Sw), int(Sh), ornek)
        return _oku(yol)
    finally:
        r.use_border = False
        r.use_crop_to_border = False


def _kalem_maske(Sw, Sh, sinir, kalem):
    """Yalniz kalem gorunur, saydam film, gurultu giderme kapali: alfa = kalemin kaplamasi (h, w). Ayarlar cikista geri doner."""
    r, cy = SC.render, SC.cycles
    adlar = set(o.name for o in kalem)
    gizli = []
    onceki = (r.film_transparent, r.image_settings.color_mode)
    cy_eski = {}
    for ad in ("use_denoising", "use_adaptive_sampling"):
        try:
            cy_eski[ad] = getattr(cy, ad)
        except Exception:
            pass
    try:
        for o in SC.objects:
            if o.type in ('MESH', 'FONT', 'CURVE', 'SURFACE', 'META') and o.name not in adlar and not o.hide_render:
                o.hide_render = True
                gizli.append(o)
        r.film_transparent = True
        r.image_settings.color_mode = 'RGBA'
        for ad in cy_eski:
            try:
                setattr(cy, ad, False)
            except Exception:
                pass
        a = _kalem_ciz(os.path.join(OUT_DIR, "kalem_maske.png"), Sw, Sh, int(_kalem_ayar('kalem_ornek_maske')), sinir)
        return a[:, :, 3].copy()
    finally:
        for o in gizli:
            o.hide_render = False
        r.film_transparent = onceki[0]
        r.image_settings.color_mode = onceki[1]
        for ad, deger in cy_eski.items():
            try:
                setattr(cy, ad, deger)
            except Exception:
                pass


def kalem_toon_esik(renk, isik, hedef, Sw, np):
    """Toon kademe esiklerini diskteki toon sahne.png'nin bir parcasina (hedef: ayni dikdortgen, (h, w, 3+); satirlar alttan
    yukari) uydurur. renk / isik: ayni dikdortgenin toon gecisleri (kalem gorunur). Her kademe zorlanarak birlestirilir
    (butun pikseller o kademede), her piksel sahne.png'ye en yakin oldugu kademeye atanir; her esik, alttaki ve ustteki
    kademeleri isik parlakliginda (toon_birlestir'in suzulmus l'si) en az hatayla ayiran deger olur. Iki tur (en ust esik
    suzgecin olcusu). -> esikler (kucukten buyuge)"""
    bul = int(round(float(AYAR['toon_isik_bulanik']) * Sw / 1920.0))
    b0 = toon_birlestir(renk, isik, np, bul, yumusat_px=Sw)
    esik = [float(x) for x in b0['esik']]
    n = len(esik)
    hh, ww = b0['rgb'].shape[0], b0['rgb'].shape[1]
    T = hedef[:hh, :ww, :3].astype(np.float32)
    if T.shape[0] != hh or T.shape[1] != ww:
        log("UYARI kalem toon: sahne.png parcasi kisa (%s / %dx%d); esikler bu dikdortgenin yuzdeliklerinden" % (T.shape, ww, hh))
        return tuple(esik)
    farklar = []
    for k in range(n + 1):
        zorla = tuple(-5.0 if i < k else 5.0 for i in range(n))      # k'dan kucuk esikler hep asilir: herkes k. kademede
        c = toon_birlestir(renk, isik, np, bul, esik=zorla, yumusat_px=Sw)['rgb']
        farklar.append(((c - T) ** 2).sum(axis=2))
    sinif = np.stack(farklar, axis=0).argmin(axis=0)
    sec = b0['m'][:, :, 0] < 0.5
    for tur in range(2):
        l = b0['l'] if tur == 0 else toon_birlestir(renk, isik, np, bul, esik=tuple(esik), yumusat_px=Sw)['l']
        lv, sv = l[sec].astype(np.float64), sinif[sec]
        if lv.size < 64:
            break
        aday = np.unique(np.percentile(lv, np.linspace(0.25, 99.75, 320)))
        for i in range(n):
            alt = np.sort(lv[sv <= i])
            ust = np.sort(lv[sv > i])
            if alt.size < 24 or ust.size < 24:
                continue          # bu dikdortgende sinirin iki yani yok: eski esik kalir
            hata = (alt.size - np.searchsorted(alt, aday, side='right')) + np.searchsorted(ust, aday, side='left')
            esik[i] = float(aday[int(np.argmin(hata))])
        for i in range(1, n):
            esik[i] = max(esik[i], esik[i - 1] + 0.01)
    son = toon_birlestir(renk, isik, np, bul, esik=tuple(esik), yumusat_px=Sw)['rgb']
    fark = np.abs(son - T).max(axis=2)
    log("kalem toon esikleri:", tuple(round(float(x), 4) for x in b0['esik']), "->", tuple(round(x, 4) for x in esik),
        "sahne.png'den ortalama fark %.4f, %.1f%% piksel > 0.06" % (float(fark.mean()), 100.0 * float((fark > 0.06).mean())))
    return tuple(esik)


def _kalem_esle(diziler, sinir):
    """Cizimlerin boyu dikdortgenle bir iki piksel tutmazsa (kenar yuvarlamasi) hepsi ortak boya kirpilir (sol alt kosede
    sabit: satirlar alttan yukari). -> (diziler, sinir) ya da (None, None): fark buyuk."""
    x0, y0, x1, y1 = sinir
    h, w = y1 - y0, x1 - x0
    hh = min([h] + [d.shape[0] for d in diziler])
    ww = min([w] + [d.shape[1] for d in diziler])
    if h - hh > 2 or w - ww > 2:
        log("HATA kalem: cizim boyu tutmadi (%dx%d bekleniyordu):" % (w, h), [d.shape[:2] for d in diziler])
        return None, None
    if hh != h or ww != w or any(d.shape[0] != hh or d.shape[1] != ww for d in diziler):
        log("UYARI kalem: cizim boylari ortak boya kirpildi:", [d.shape[:2] for d in diziler], "->", (hh, ww))
    return [d[:hh, :ww] for d in diziler], (x0, y1 - hh, x0 + ww, y1)



def _kalem_iz_sert(iz, np):
    """u254: kalem_yok'un izi sert: izin tamami (ve 3 piksel disi) tam ortulur, yalniz en dis 2 pikselde yumusar. Yumusak kenarda
    sahne.png'deki kalemin dis cizgisi yamanin altindan sizip kalem yuvarlaninca hayalet gibi kaliyordu."""
    m = iz > 0.02
    for _ in range(3):
        g = m.copy()
        g[1:, :] |= m[:-1, :]; g[:-1, :] |= m[1:, :]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]
        m = g
    m = m.astype(np.float32)
    return np.maximum(m, _kutu_bulanik(m, 2, np)).astype(np.float32)


def kalem_katmani(S, cam, oda, isiklar):
    """Yalniz kalem kipi (bolum basi): kalem.png, kalem_yok.png, kalem_yer.json. Sahne ve isiklar hazir (sahne.png'nin
    ciziminden hemen once cagrilir: kamera, pozlama, gorunum donusumu ayni)."""
    import numpy as np
    from bpy_extras.object_utils import world_to_camera_view
    t0 = time.time()
    esya = MASA_ESYA.get("kalem")
    kalem = [o for o in (esya or {}).get('nesne', []) if o.type in ('MESH', 'FONT', 'CURVE')]
    if not kalem:
        log("HATA kalem: masada kalem yok (masa_ciz > 'kalem'); hicbir sey yazilmadi")
        return
    Sw, Sh = int(S['Sw']), int(S['Sh'])
    r = SC.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = Sw, Sh, 100
    bpy.context.view_layer.update()
    pts = _kalem_noktalari(kalem)
    if len(pts) < 8:
        log("HATA kalem: kalemin noktalari bulunamadi")
        return

    def piks(p):
        q = world_to_camera_view(SC, cam, p)
        return (float(q.x) * Sw, (1.0 - float(q.y)) * Sh)

    pp = np.array([piks(p) for p in pts], dtype=np.float64)
    aci = float(esya['aci'])
    ex, ey = math.cos(aci), math.sin(aci)            # kalemin ekseni (ucuna dogru; masaya: aci resimde, y asagi)
    nx, ny = -ey, ex
    if ny > 0.0:
        nx, ny = -nx, -ny                            # yuvarlanma yonu: resimde yukari (banknotlarin ustune)
    c0 = pp.mean(axis=0)
    s = (pp - c0) @ np.array([ex, ey])
    t = (pp - c0) @ np.array([nx, ny])
    merkez = c0 + np.array([ex, ey]) * (s.min() + s.max()) * 0.5 + np.array([nx, ny]) * (t.min() + t.max()) * 0.5
    boy = float(s.max() - s.min())
    m3 = Vector((0.0, 0.0, 0.0))
    for p in pts:
        m3 += p
    m3 /= len(pts)
    a_, b_ = piks(m3), piks(m3 + Vector((1.0, 0.0, 0.0)))
    yaricap = KALEM_YARICAP * math.hypot(b_[0] - a_[0], b_[1] - a_[1])
    pay = int(_kalem_ayar('kalem_pay'))
    sinir = _kalem_sinir((math.floor(pp[:, 0].min()) - pay, math.floor(pp[:, 1].min()) - pay,
                          math.ceil(pp[:, 0].max()) + pay, math.ceil(pp[:, 1].max()) + pay), Sw, Sh)
    log("kalem: dikdortgen", sinir, "merkez (%.1f, %.1f) boy %.1f px yaricap %.2f px" % (merkez[0], merkez[1], boy, yaricap))
    ornek = int(AYAR['ornek_sahne'])

    def gizle(g):
        for o in kalem:
            o.hide_render = bool(g)

    if TOON:
        sahne_yol = os.path.join(CIKTI, "sahne.png")
        if not os.path.exists(sahne_yol):
            log("HATA kalem (toon): %s yok; once toon sahne uretilmeli (Rozet panosu (toon deneme): yalniz masa ve kutu)" % sahne_yol)
            return
        tam = _oku(sahne_yol)
        if tam.shape[0] != Sh or tam.shape[1] != Sw:
            log("HATA kalem (toon): sahne.png %dx%d, beklenen %dx%d" % (tam.shape[1], tam.shape[0], Sw, Sh))
            return
        toon_isiklari_sertlestir(oda, isiklar[1:3])
        tp = int(_kalem_ayar('kalem_toon_pay'))
        dis = _kalem_sinir((sinir[0] - tp, sinir[1] - tp, sinir[2] + tp, sinir[3] + tp), Sw, Sh)
        gizle(True)
        try:
            renk_y, isik_y = _kalem_ciz(None, Sw, Sh, ornek, dis, True)
        finally:
            gizle(False)
        renk_v, isik_v = _kalem_ciz(None, Sw, Sh, ornek, dis, True)
        dx0, dy0, dx1, dy1 = dis
        hedef = tam[Sh - dy1:Sh - dy0, dx0:dx1, :]            # satirlar alttan yukari
        esik = kalem_toon_esik(renk_v, isik_v, hedef, Sw, np)
        bul = int(round(float(AYAR['toon_isik_bulanik']) * Sw / 1920.0))
        B_dis = toon_birlestir(renk_y, isik_y, np, bul, esik=esik, yumusat_px=Sw)['rgb']
        x0, y0, x1, y1 = sinir
        iy, ix = dy1 - y1, x0 - dx0
        B = B_dis[iy:iy + (y1 - y0), ix:ix + (x1 - x0), :3]
        W = tam[Sh - y1:Sh - y0, x0:x1, :3]
        m = _kalem_maske(Sw, Sh, sinir, kalem)
    else:
        gizle(True)
        try:
            B = _kalem_ciz(os.path.join(OUT_DIR, "kalem_yok_ham.png"), Sw, Sh, ornek, sinir)[:, :, :3]
        finally:
            gizle(False)
        W = _kalem_ciz(os.path.join(OUT_DIR, "kalem_var_ham.png"), Sw, Sh, ornek, sinir)[:, :, :3]
        m = _kalem_maske(Sw, Sh, sinir, kalem)
    esli, sinir = _kalem_esle([B, W, m], sinir)
    if esli is None:
        return
    B, W, m = [np.asarray(d, dtype=np.float32) for d in esli]
    x0, y0, x1, y1 = sinir
    h, w = y1 - y0, x1 - x0
    if not TOON:
        # denetim: diskteki sahne.png bu betikle (ayni masa, ayni isik) uretilmis mi
        sahne_yol = os.path.join(CIKTI, "sahne.png")
        try:
            if os.path.exists(sahne_yol):
                tam = _oku(sahne_yol)
                if tam.shape[0] == Sh and tam.shape[1] == Sw:
                    fark = float(np.abs(tam[Sh - y1:Sh - y0, x0:x1, :3] - W).mean())
                    log("kalem: sahne.png ile ortalama fark %.4f%s" % (fark, "  UYARI: buyuk; sahne.png bu betikle uretilmemis olabilir"
                                                                     if fark > 0.04 else ""))
        except Exception as e:
            log("kalem: sahne.png karsilastirilamadi:", e)
    m = np.clip(m, 0.0, 1.0)

    def parlaklik(a):
        return a[:, :, 0] * 0.2126 + a[:, :, 1] * 0.7152 + a[:, :, 2] * 0.0722

    d = np.clip(parlaklik(W) / np.maximum(parlaklik(B), 1e-3), 0.0, 1.0).astype(np.float32)
    if not TOON:
        d = _kutu_bulanik(d, 1, np)                                   # iki cizimin gurultu farki
    bant = _kutu_bulanik(m.astype(np.float32), int(_kalem_ayar('kalem_bant')), np) > 0.004
    d = np.where(bant & (m < 0.5), d, 1.0)
    koyu = np.clip((1.0 - d - 0.04) / 0.96, 0.0, 1.0)              # kucuk farklar (gurultu) golge sayilmaz
    d = 1.0 - koyu
    d_iz = d                                                        # kalem_yok'un izi: sahne.png'deki ESKI golgeyi ortsun
    # u253: kalem.png'nin golgesi oran golgesinden degil, kalemin kendi seklinden. Oran golgesi kalemin ucunda ve kagidin kenarinda
    # lekeli, hayalet izler birakiyordu (yuvarlaninca kalemle birlikte gidiyordu). Yeni golge: govde maskesi, golgenin dustugu
    # yone (oran golgesinin agirlik merkezinden, kalemin eksenine dik) birkac piksel suruklenir, yumusatilir; toon'da esiklenir.
    govde = (m > 0.5).astype(np.float32)
    if govde.sum() > 20:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        gs = float(govde.sum())
        c0 = ((yy * govde).sum() / gs, (xx * govde).sum() / gs)
        sec = govde > 0.5
        P = np.stack([yy[sec] - c0[0], xx[sec] - c0[1]], 1)
        _, _, vt = np.linalg.svd(P, full_matrices=False)
        nr = np.array([-vt[0][1], vt[0][0]], dtype=np.float32)
        pn = (yy - c0[0]) * nr[0] + (xx - c0[1]) * nr[1]
        isaret = 1.0 if float((pn * koyu * (m < 0.3)).sum()) >= 0.0 else -1.0
        kay = nr * isaret * (5.0 if TOON else 4.0)
        sh = np.zeros_like(govde)
        for f in np.linspace(0.0, 1.0, 6):
            sh = np.maximum(sh, np.roll(np.roll(govde, int(round(kay[0] * f)), 0), int(round(kay[1] * f)), 1))
        sh = _kutu_bulanik(sh, 1 if TOON else 2, np)
        if TOON:
            sh = np.clip((sh - 0.4) * 5.0, 0.0, 1.0)
        d = (1.0 - sh * (0.5 if TOON else 0.45)).astype(np.float32)
    alfa = 1.0 - (1.0 - m) * d
    kalem_mi = np.clip(m * 40.0, 0.0, 1.0)
    on = np.clip(W - ((1.0 - m) * d)[:, :, None] * B, 0.0, 1.0) * kalem_mi[:, :, None]
    renk = np.clip(on / np.maximum(alfa, 1e-3)[:, :, None], 0.0, 1.0)
    if TOON:   # toon golgesi siyah degil, sahnenin golge rengi
        gr = np.array([float(x) for x in AYAR.get('toon_golge_renk', (0.07, 0.06, 0.17))[:3]], dtype=np.float32)
        renk = renk * kalem_mi[:, :, None] + gr[None, None, :] * (1.0 - kalem_mi)[:, :, None]
    cik = np.empty((h, w, 4), dtype=np.float32)
    cik[:, :, :3] = renk
    cik[:, :, 3] = alfa
    _yaz(cik, os.path.join(CIKTI, "kalem.png"))
    iz = np.maximum(m, np.maximum(1.0 - d_iz, 1.0 - d)).astype(np.float32)   # kalemin ve (eski + yeni) golgesinin izi
    iz = np.clip(_kutu_bulanik(iz, 2, np) * 5.0, 0.0, 1.0)
    iz = _kalem_iz_sert(iz, np)
    yama = np.empty((h, w, 4), dtype=np.float32)
    yama[:, :, :3] = B
    yama[:, :, 3] = iz
    _yaz(yama, os.path.join(CIKTI, "kalem_yok.png"))
    cx, cy_ = float(merkez[0]), float(merkez[1])
    yer = dict(aciklama="Rozet masasindaki kalemin katmani (rozet_kutusu.py > kalem_katmani; UiRozetMasaCanli.cs okur). "
                        "x0-y1: kalem.png ve kalem_yok.png'nin sahne.png'deki yeri (0-1); cx, cy: kalemin ortasi; ex, ey: ekseni "
                        "(ucuna dogru, resimde, y asagi); nx, ny: yuvarlanma yonu; r: alti koseli govdenin yaricapi, boy: kalemin "
                        "boyu (genisligin orani).",
               surum=1, genislik=Sw, yukseklik=Sh, toon=bool(TOON),
               x0=round(x0 / Sw, 6), y0=round(y0 / Sh, 6), x1=round(x1 / Sw, 6), y1=round(y1 / Sh, 6),
               cx=round(cx / Sw, 6), cy=round(cy_ / Sh, 6), ex=round(ex, 5), ey=round(ey, 5), nx=round(nx, 5), ny=round(ny, 5),
               r=round(yaricap / Sw, 6), boy=round(boy / Sw, 6))
    yol = os.path.join(CIKTI, "kalem_yer.json")
    with open(yol, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(yer, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    log("yazildi", yol, "kalem katmani %dx%d, %.0f sn" % (w, h, time.time() - t0))


def ana():
    global SC, ROOT, K, D, ORAN
    ayar_oku()
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(CIKTI, exist_ok=True)
    with open(YERLESIM_YOLU, encoding="utf-8") as fh:
        YER.update(json.load(fh))
    if TOON:
        toon_yerlesim_kopyala()
    secim = set(s.strip() for s in os.environ.get("KURYE_HUD_SADECE", "").split(",") if s.strip())
    if KALEM_KIPI:
        secim = {"kalem"}   # rozet / gelistirme resimleri cizilmez
    # u206: kutu temasi ve tema onizlemeleri
    tema_adi = (os.environ.get("KURYE_KUTU_TEMA", "").strip() or str(AYAR.get('kutu_tema') or "klasik")).lower()
    onizleme = bool(AYAR.get('onizleme')) or os.environ.get("KURYE_KUTU_ONIZLEME", "").strip().lower() not in ("", "0", "false", "hayir")
    if KALEM_KIPI:
        onizleme = False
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
        elif KALEM_KIPI:   # yalniz kalem katmani: sahne kurulur, sahne.png cizilmez (kalem_katmani)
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
                if TOON:
                    toon_boyanirlari_isaretle()   # yaka kartinin boyanan parcalari notr gri kalsin (karsiliklar kurulmadan once)
                if AYAR['isik_bagla']:   # u196: cekmece ve dolgu isiklari yalniz kutuya (masada / camda yansimalari kalmasin)
                    alici_kol = isik_bagla(isiklar[1:3], kutu_nesneleri)
                if kutu_iste:
                    for o in masa:
                        o.hide_render = True
                    cd.lens, cd.shift_x, cd.shift_y = AYAR['lens'], 0.0, 0.0
                    if TOON:
                        toon_ciz(os.path.join(CIKTI, "kutu.png"), int(YER['genislik']), int(YER['yukseklik']), AYAR['ornek_kutu'], True)
                    else:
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
                    lamba = AYAR.get('sahne_isik') == 'lamba'
                    if lamba:   # u214: masa lambasi (baskin) + soguk dolgu; kutunun kendi dolgusu daha da kisik
                        for ix, lo in enumerate(isiklar):
                            lo.data.energy = eski_guc[ix] * (float(AYAR['lamba_kutu_dolgu']) if ix in (1, 2) else 0.0)
                        oda = masa_lambasi_isiklari(S) + oda_kabugu()
                    else:
                        oda = oda_isiklari() + oda_kabugu()
                    if bg:
                        bg.inputs[0].default_value = (0.55, 0.72, 1.0, 1)
                        bg.inputs[1].default_value = AYAR['lamba_gok'] if lamba else AYAR['oda_gok']
                    eski_vt = SC.view_settings.view_transform
                    for vt in (AYAR['sahne_gorunum'], 'Filmic', 'Standard'):
                        try:
                            SC.view_settings.view_transform = vt
                            break
                        except Exception:
                            pass
                    # beyazlik: kontrast gorunumu (AgX tek basina parlak renkleri soluklastiriyor). Ad Blender surumune / gorunum
                    # donusumune gore degisir ("AgX - Medium High Contrast" ya da "Medium High Contrast"): sirayla denenir.
                    istenen = str(AYAR.get('sahne_look') or '').strip()
                    if istenen and istenen.lower() != 'none':
                        kisa = istenen.split(' - ')[-1]
                        vt_ad = str(SC.view_settings.view_transform)
                        for lk in (istenen, vt_ad + ' - ' + kisa, kisa):
                            try:
                                SC.view_settings.look = lk
                                log("sahne gorunumu:", vt_ad, "+", lk)
                                break
                            except Exception:
                                pass
                        else:
                            log("UYARI: sahne_look '%s' bu Blender'da yok; kontrast gorunumu uygulanmadi" % istenen)
                    if oniz_yol:   # u206: tema onizlemesi (yazilar Unity'den bindirildigi icin burada yok)
                        en = int(AYAR['onizleme_en'])
                        ciz(oniz_yol, en, int(round(en * S['Sh'] / float(S['Sw']))), int(AYAR['onizleme_ornek']))
                        if oniz_kopya:
                            try:
                                os.makedirs(oniz_kopya, exist_ok=True)
                                shutil.copyfile(oniz_yol, os.path.join(oniz_kopya, etkin_tema + ".png"))
                            except Exception as e:
                                log("onizleme kopyalanamadi:", e)
                    elif KALEM_KIPI:   # yalniz kalem katmani (kalem.png, kalem_yok.png, kalem_yer.json); sahne.png'ye dokunulmaz
                        try:
                            kalem_katmani(S, cam, oda, isiklar)
                        except Exception:
                            log("HATA kalem katmani\n" + traceback.format_exc())
                    else:
                        yol = os.path.join(CIKTI, "sahne.png")
                        if TOON:   # toon: sert lamba, kisik dolgu; RENK + ISIK cizimi, kademeli birlesim (opak)
                            toon_isiklari_sertlestir(oda, isiklar[1:3])
                            toon_ciz(yol, S['Sw'], S['Sh'], AYAR['ornek_sahne'], False)
                        else:
                            ciz(yol, S['Sw'], S['Sh'], AYAR['ornek_sahne'])
                        try:   # yaka kartinin sirket rengi katmanlari (sahne.png'den kesilir; yeri yazilar.json'a)
                            kimlik_katmanlari(S, yol)
                        except Exception:
                            del KATMANLAR[:]
                            log("HATA kimlik katmanlari (kart notr kalir)\n" + traceback.format_exc())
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
                        SC.view_settings.look = 'None'
                    except Exception:
                        pass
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
        try:
            r.image_settings.compression = int(AYAR['png_sikistirma'])
        except Exception:
            pass

        def simge_ciz(ad, parlama_yeri, golge=None):
            """u214: yuvadaki kucuk resim (simge_px), odak gorunumunun buyuk resmi (<ad>_buyuk.png) ve ayni karede ikinci bir
            sert isikla parlayan hali (<ad>_parlak.png; Unity ikisini yavasca harmanlar: isik rozetin uzerinde gezinir).
            u220: buyuk ve parlak karelerde golge yakalayici YOK: Cycles'in golge yakalayicisi saydam filmde nesneden sekip
            duzleme dusen isigi da "yakalar"; ozellikle parlama isigiyla butun karede yari saydam, acik bir perde birakiyordu
            (odakta nesnenin arkasinda kenarlari sert, egik, acik bir dikdortgen). Odakta nesne havada durur, golge gerekmez."""
            if TOON:
                return toon_simge_ciz(ad, parlama_yeri, golge, isiklar)
            ciz(os.path.join(CIKTI, ad + ".png"), px, px, AYAR['ornek_simge'])
            bp = int(AYAR['buyuk_px'])
            if bp <= 0:
                return
            if golge is not None:
                golge.hide_render = True
            ciz(os.path.join(CIKTI, ad + "_buyuk.png"), bp, bp, AYAR['ornek_buyuk'])
            if AYAR['odak_parlak']:
                pl = add_area("Rk_parlama", parlama_yeri, 1100 * AYAR['simge_isik'], 0.7, (1.0, 0.96, 0.88))
                try:
                    ciz(os.path.join(CIKTI, ad + "_parlak.png"), bp, bp, AYAR['ornek_parlak'])
                finally:
                    isiklari_sil([pl])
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
                gy = golge_yakalayici(8.0, (0.0, 0.45, 0.0), (math.pi / 2, 0, 0))
                simge_ciz("rozet_%s" % kod, (3.4, -3.0, 2.6), gy)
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
                gy = golge_yakalayici(10.0, (0.0, 0.0, min(p.z for p in pts) - 0.005), (0, 0, 0))
                simge_ciz("nesne_%s" % kod, (-3.6, -2.4, 3.2), gy)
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
