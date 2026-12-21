# C1 denetimi: Bina Atölyesi (görsel kısım)

16.12.2026. Kaynak: `python3 Tools/Blender/pastel_parcalar.py --onizleme` (parça kataloğu: ~400 parça; 92 örnek tasarım). Ölçüt
(YENI_SEHIR.md, Erman): menü sahneleri kalitesi, gerçeklik en üst düzeyde, mantık hatası ve kusur yok, canlı model yok, binanın
altında zemin yok, tabela adları düzgün. Durum işaretleri: [ ] açık, [x] düzeldi.

Bu dosya iki bölümden oluşuyor:
- **Görsel kısım:** önizlemelerden, aşağıda.
- **Kod kısmı:** AtolyeKurucu.cs ↔ pastel_parcalar.py birleştirme kurallarının eşliği, zemin yerleşimi, ölçek. Ayrı bir turda
  bu dosyanın sonuna eklenecek.

## A. Bütün parçalarda (sistem düzeyi)
- [x] A1 (u338: oyunda GarajToon _Orgu: tuğla duvarda tuğla örgüsü, çatıda arduvaz / kiremit sırası, taşta derz; u348 çatı sıra izleri sık) Yüzeyler tek düz renk. Tuğla örgüsü, taş derzi, arduvaz / kiremit sırası, sıva lekesi, ahşap damarı yok ya da çok silik.
      Menüdeki gibi yapısal desen ve aşınma gerekli: GarajToon'un desen sistemi genişletilecek (tuğla, taş, arduvaz, kiremit, ahşap).
- [x] A2 (u339–u340: pencereler (düz ve kemerli) ve panelli kapılar duvara gömülü, taş denizlik, kapı eşiği; u341 saçak altı konsol ve diş bandı; u343 iniş borusu; u358: eğimli çatıların saçak kenarlarında dökme demir yarım yuvarlak oluk (oluk, konsollu), dış köşede oluk_kose, oluk bitince oluk_son kapağı, köşede iniş borusu varsa oluktan boruya kuğu boynu (oluk_agiz; boru alınlık yüzündeyse köşeyi dönen oluk_agiz_kose); alınlık kenarında oluk yok, saçaktaki eski kutu oluk kalktı. Parapetli, teras ve testere çatılarda yok) Geometri çok sade. Pencere boşlukları derinliksiz: cam neredeyse cephe düzleminde, söve / denizlik / lento ince ya da yok.
      Kapılarda kasa ve eşik yok. Saçak altı (kornişin konsolları), yağmur oluğu ve iniş borusu çoğu binada eksik.
- [x] A3 (kabul: toon görünümünde düz gölgeleme istenen; eğri parçalar 6–8 kenarlı, kademeler GarajToon eşikleriyle yumuşak) Normaller köşe başına ayrı (düz gölgeleme). Toon'da kabul edilebilir ama eğri parçalar (kubbe, kemer, sundurma sütunu)
      çok köşeli görünüyor.
- [x] A4 (u344: gerçek yazı tipi Gelasio Bold, orantılı dizgi) Tabela yazıları piksel blok harflerden oluşuyor (her harf ayrı parça, HARF tablosu).
      Yazılar tabelanın kenarına taşıyor: "FISH & SHIPS", "SNACK BAR", "NON-STOP GYROS", "MCDANOLD'S".
      Bazı harfler okunmuyor: "Ω" gibi duran simgeler, Biosparx'taki "x".
- [x] A5 (u342: garaj stilinde süsler, parsel düzeni, dükkân önü eşyaları ve yan duvar aksesuarları kurulmuyor; tasarım kayıtları duruyor) Binaya gömülü süsler: binanın parçası olarak tasarımda duruyorlar ama sahneye ait olmalılar.
      Örnekler: bank, saksı, fıçı, meyve kasası, çöp kutusu, sokak lambası, posta kutusu, şemsiyeli masa, bisiklet, menü panosu.
      Kural: bina yalnız binadır; donatı Sahne Atölyesi'nde konur.
- [x] A6 (u342: garaj stilinde süsler, parsel düzeni, dükkân önü eşyaları ve yan duvar aksesuarları kurulmuyor; tasarım kayıtları duruyor) Binanın altında zemin (Erman'ın kuralı). Yeşil arsa levhası ya da avlu döşemesi olanlar: bahceli_ev, cam_villa (havuzlu
      bahçe), edwardian_malikane, georgian_kosk, hampstead_evi, kafe_onu, koy_kulubesi, odunluklu_ev, park_kosesi, avlulu_blok
      (avlu döşemesi), village_store, yari_ahsap_kir_evi, villa, konut_blogu (çimli taban).
      Oyun tarafı da kaldırılacak: City3D.OwnLotDepth ve OwnSidewalkTop yükseltmesi.
- [x] A7 (u342: garaj stilinde süsler, parsel düzeni, dükkân önü eşyaları ve yan duvar aksesuarları kurulmuyor; tasarım kayıtları duruyor) Canlı modeller (Erman: modellenmeyecek, asset gelecek). ahir_uzun önündeki koyunlar; çevre kütüphanesinde ~20 hayvan
      tanımı (kuğu, ördek, yavru, koyun, inek...). Hepsi kaldırılacak; yerleri asset bağlantısı için işaretlenecek.
- [x] A8 (u342: garaj stilinde süsler, parsel düzeni, dükkân önü eşyaları ve yan duvar aksesuarları kurulmuyor; tasarım kayıtları duruyor) Bina parçası sayılmış bahçe öğeleri yerinden kopuk duruyor.
      Örnekler: bahçe duvarı / çit parçaları binadan ayrık ve aralıklı (koy_beyaz, koy_ikiz, kucuk_ev, koy_tas_ev, kaideli_ev),
      havada ağaçlar (kucuk_ev, koy_tudor yanındaki ağaç), çit kesitleri birbirine bağlanmıyor.
      A5 / A6 ile birlikte çözülecek: bunlar sahne öğesi olacak.

- [x] A9 (u338 oyunda GercekciMalzeme: pastel / ütopik duvar tonları sıva ya da Portland taşına, tuğla tonları gerçek tuğlaya; u351 Python önizlemesi de aynı paletle (gercekci_hex), eski pastel için KURYE_ONIZLEME_PASTEL=1) Renkler karman çorman ve ütopik (Erman, 22:47). Pembe, mint, lila, açık mavi cepheler: biosparx, flowers, harbour_24,
      kafe_onu, ince_kule, pastel_kuleler, tea room, mini_mart, non-stop_gyros. Bloğun renk seçimi gerçek malzeme paletine
      bağlanacak (YENI_SEHIR.md'deki renk kuralı). Rastgele renk varyasyonu da (City3D: "aynı model her karede biraz farklı
      renkte") bu palete sınırlanacak.
- [x] A10 (u342: garaj stilinde süsler, parsel düzeni, dükkân önü eşyaları ve yan duvar aksesuarları kurulmuyor; tasarım kayıtları duruyor) Bina tasarımlarındaki bütün çevre öğeleri kaldırılacak (Erman, 22:47: "şu an yalnız bina"). Bunlar ağaç, çit, çalı,
      bahçe duvarı, bank, saksı, çiçek kutusu dışındaki süsler, fıçı, kasa ve bahçe eşyası. A5, A6 ve A8'in genişletilmişi.

## B. Çatılar ve bacalar (mantık)
- [x] B1 (u343 incelendi: bacalar ortak duvar hizasında ve mahya çizgisinde; Londra sıra evlerinde gerçek düzen. Önizlemedeki 'havada' görünüm parapetin önünden bakmaktan) Parapetin üstünde, binanın köşelerinde bağımsız yükselen "duvar bacalar" (biosparx, bakery, flowers, harbour_24,
      pharmacy, pizza_hat, post_office, sushi_samurai, georgian binalar). Gerçekte baca yığını yan duvarın (ortak duvar) içinden
      çıkar ve çatıyla birleşir. Kuralı gerçekçi yerleşime çekmek gerek.
- [x] B2 (u343 incelendi: mansardın üstü kurşun kaplı düz teras; Londra mansartlarında gerçek. Renk kurşun grisi (GercekciMalzeme)) Parapet arkasındaki kırma çatı parapetten içeride kalıyor; aradaki düz gri alan "çatı yok" gibi görünüyor.
      Parapet oluğu (gutter) ve çatı eteği eksik.
- [x] B3 (u343: books ve ince_kule Hollanda basamaklı alınlık yerine gerçek beşik çatı + tuğla kalkan; ince_kule 5 → 3 kat) "books" ve "ince_kule": çatı sırtının iki ucunda çatıdan bağımsız, boşlukta yükselen kalkan duvarlar
      (Erman'ın gördüğü hata). Kalkan duvarı çatı eğimine uymalı.
- [x] B4 (u348: tepe çizgisine mahya kapağı (cati_mahya_x / _y, kafes yüksekliğinden bulunur); sıra izleri eğimde 2 → 4, köşede 1 → 2; kırma dönüşlerinde kapak zaten vardı) Kırma çatıların mahyası ve dönüşleri (hip / ridge) kapak taşı olmadan, sıra izleri çok seyrek. Kiremit / arduvaz sırası (A1).
- [x] B5 (u352: kurşun çatı penceresinin gövdesi ve tepesi çatının içine uzar (1,6 → 2,3 m; mansart 1,7 → 2,75 m), arka yüz artık çatıdan taşmıyor) Çatı pencereleri (dormer) çatıya oturmuyor, kutu gibi duruyor. Örnekler: kebab_king, opera, georgian binalar.
- [x] B6 (u349: her düz çatıda bir çıkış: 3 kat ve üstünde merdiven / asansör kulesi, altında çatı kapağı; dörtte bir hücrede ışıklık; klima / baca çıkış hücresine konmaz) Düz çatılı binalarda (market_24, sparx_express, hospital, swan_centre, galleria) yalnız birkaç klima kutusu var.
      Gerçek ayrıntı yok: parapet kapak taşı, çatı çıkışı, menfez, su yalıtımı tonları.

## C. Oranlar ve ölçek
- [x] C1a (u358: zemin kat 3,6 m (ZEMIN_KAT), üst katlar 3 m. Bina başına tek değer (zemin_boyu / ZeminBoyu): zeminde en az iki gövdeli hücre ve tür dükkân / market / simge / kamu ya da zeminde Georgian, Victorian, sıva, Portland, gotik, köşk, mansion üslubu. Zemin kat parçaları düşeyde ×1,2 (duvar, kapı, vitrin, tabela bandı + korniş, köşe, kaide, iniş borusu, kepenk, merdiven, kemerli geçit); harf, simge, tente, fener, çiçek kutusu, tavan lambası ölçeklenmeden kaldırılır; silme, üst katlar, çatı, baca, mahya, çatı penceresi, çatı donatısı, oluk kat_z ile. Oyunda iç mekân tavanı (AtolyePlani.kat) ve kepenk kökü de zemin kat boyunda. Kapsanmayan: birinci katın (piano nobile) ayrıca yüksek olması, tek hücrelik yapılar (kiosk) ve sanayi / kır / mews / modern villa 3 m kalır) Kat yüksekliği bütün binalarda 3 m. Georgian ve Victorian zemin ile 1. kat gerçekte daha yüksek (3,4–4 m); dükkân katı
      ~4 m. Tek tip yükseklik binaları "kutu yığını" gibi gösteriyor.
- [x] C1b (u353: market_hall 1 → 2 kat, gövde çatıyla orantılı; ahır kapıları 2,5 m (ahır için olağan). u356: pazar girişi geniş çift kanat ahşap kapı (kapi_garaj)) Kapı ölçüsü tutarsız. market_hall'da kapı çatıya göre çok küçük; ahır kapıları kat yüksekliğinde.
- [x] C1c (u343 ince_kule 3 kat; u346 ikiz_kule: 2×2 hücrelik (31 m²) 8 katlı kuleler 2×3 hücre oldu, sağdaki 6 kat, ortada 2 katlı ortak taban; basamaklı kule gerçek bir set-back ofis tipi, kaldı) Basamaklı cam kule (basamakli_kule), ikiz kule, ince tuğla kule (ince_kule: 8 kat × 1 aks) gerçekçi değil.
      Kule tipolojileri yeniden tasarlanacak.
- [x] C1d (u347: ahır, ambar, samanlık, sundurma artık "ahir" türünde. Ön cephede tek büyük kapı, samanlık kapağı ve vinç kirişi yalnız kapının üstünde; üst kat taş eteksiz düz kaplama; içleri oturma odası / kitaplık yerine ahır bölmesi ve saman istifi) Ahır ve ambarlar (ahir_ahsap, ahir_tas, ambar_tugla): pencereler ahşap kaplamanın üst sırasında rastgele.
      Gerçek ahır açıklıkları (büyük kapı, havalandırma pencereleri, saman kapağı) yok.
- [x] C1e (u347'de denetlendi: u342 taş baca düzeniyle bacalar mahyada, binaya bağlı; yari_ahsap_kir_evi ve koy_tas_ev doğru) Kır evlerinin yan duvarlarında taş baca kütlesi binadan kopuk ve çatıdan çok yüksek (yari_ahsap_kir_evi, koy_*).

## D. Cephe ve dükkân
- [x] D1 (u353'te denetlendi: vitrinlerde pilastr (_dukkan_pilastr), alt pano (_kaide_panel), u341 gömme cam ve kayıtlar, u344 korniş + uçlarda konsollu fascia var) Dükkân cepheleri (shopfront): pilaster, konsol (corbel), fascia kornişi, alt pano (stallriser) yok ya da tek renk.
      Victoria dükkân cephesinin gerçek bölümleri eklenecek.
- [x] D2 (u354: tente kasası ve katlanır kolları vardı; boy ve açı artık bina başına üç türden biri: tente_kisa 0,72 m dik, tente 1,05 m, tente_uzun 1,5 m yatık) Tenteler hep aynı açıda ve boyda; tente kasası ve kolu yok.
- [x] D3 (u338 GercekciMalzeme: cam koyu (#2B3440), gece ışığı ayrı; vitrinlerin arkasında iç düzen (_vitrin_ici) ve u341 14 cm derinlik) Cam yüzeyler (vitrin, cam kule) düz mavi. Yansıma ve iç görünüm hissi yok.
      Menüdeki cam: koyu iç, açık yansıma bandı, kayıt (muntin).
- [x] D4 (u357: Londra üsluplarında yan cephelerde (köşe binanın ikinci sokak cephesi) her üç akstan biri üst katlarda sağır, sütun boyunca; modern / cam üsluplarda yok. Ayrıca v_kapi / v_zemin'deki ön bahçe duvarı, kapı babaları ve karo yol yalnız-bina kuralında kurulmuyor) Giyotin pencereler aynı aks aralığında. Köşe binalarda iki cephe aynı pencereyi tekrarlıyor (corner_shop, kose_blok).
- [x] D5 (u353'te denetlendi: hampstead_evi ve kaideli_ev yan cephelerinde pencere aksları var; bahçe duvarı, çit, ağaç gibi arsa süsleri u342'den beri kurulmuyor) Yan duvarlar boş ve yassı (hampstead_evi, kaideli_ev: büyük gömme boş paneller).
      Gerçek binalarda ortak duvar (sağır, bacalı) ya da pencereli yan cephe olur. Kural netleşecek.

- [x] D6 (u358: perakende parkı birimi retail_park (yeni tür perakende, üslup modern_perakende: trapez kaplama, iki kat boyu tek hacim, boydan cam giriş bölmesi ve parapetin üstüne çıkan portal, üst katta marka bandı BUILDRITE) ve kiosk park_kiosk (yeni tür kiosk: tek hücre, servis kapağı, tezgâh, yarı inik kepenk, boyalı lambri, piramit çatı). Kendi otoparkı Sahne Atölyesi'nde (C2). u350: müstakil yapılar eklendi: go_fuel (kanopi, 2 pompa adası, market kulübesi; yeni tür benzinlik), mcdanolds_drive ve burger_queen_drive (tek kat, yan duvarda drive-thru penceresi), starbocks_tek; zaten vardı: sparx_express tek katlı market kutusu. Kalan: AVM perakende parkı birimi, büfe / kiosk, kendi otoparkı Sahne Atölyesi zemininde (C2)) Ticari tipoloji tek: market ve zincir yemek yerlerinin neredeyse hepsi 3–4 katlı konut binasının alt katında
      (burger_queen, mcdanolds, kfg, pizza_hat, market_24, mini_mart, starbocks...). Eksik tipolojiler (Erman, 22:49):
      - otoparklı süpermarket kutusu,
      - drive-thru fast food binası,
      - akaryakıt istasyonu,
      - perakende parkı,
      - müstakil tek katlı dükkân ve kafe,
      - kiosk.
      Otopark ve araç yolu Sahne Atölyesi'nde zemin türü olacak (C2).

## E. Tabelalar ve yazı (A4'ün ayrıntısı)
- [x] E1 (u344 Victoria serif (Gelasio); u355 market / süpermarket / benzinlik / modern fast food / hastane düz harf (Montserrat Bold, harfs_*, tür alanı yazi=sans); el yazısı tipi kurulu değil, kafe / çiçekçi serif kaldı) Gerçek yazı biçimleri ve dükkân türüne göre stil: Victoria serifli (pub, opera, post office), el yazısı (cafe, flowers,
      tea room), modern sans (market, express, hospital).
- [x] E2 (u358: camda yaldız yazı: pub, fırın, kasap, kitapçı, çiçekçi, eczane vitrinlerinin orta camında yaldız serif sözcükler (ALES / WINES / SPIRITS, BREAD / CAKES / PASTRY ...; harfy_*, türün camYazi listesi); saçak harfi: cam kulelerin döner kapı saçağının üstünde ayakta duran düz harfler (ck_giris, bant yerine; cam_kule: RIVERSIDE HOUSE). Galeri / AVM kanopisinin hemen üstünde bant tabela var, orada ayrıca harf yok. u354: pub köşesinde dövme demir kollu, iki yüzlü çıkma tabela (cikma_tabela, old_pub); bant tabela var. Kalan: camda yaldız yazı, cam binalarda saçak altı harf) Tabela türleri: bant tabela (fascia), çıkma tabela (hanging sign: pub), camda yaldız yazı, saçak altı harf (cam binalar).
- [x] E3 (u344: ortalı, harf bandın ~%55'i, uzun ad iki satır, aradaki konsollar kalktı) Yazı tabelaya ortalanır, yüksekliği tabelanın ~%55'i, kenardan pay. Uzun ad iki satıra ya da kısaltmaya düşer, taşmaz.

- [x] E4 (u345: gotik portal küçüldü, dış halka 3.33 → 2.82 m; gt_kapi / s_kapi olan binada bant kapı hücresini atlar, yazı uzun yanda) (u344'te görüldü) central_station: kapının kemerli alınlığı tabela bandına giriyor, ortadaki harfleri örtüyor. Kapı yüksekse bant kapı hücresini atlamalı ya da yazı iki yana bölünmeli.

## F. Sonraki tur (kod kısmı)
- AtolyeKurucu.cs birleştiricisi ile pastel_parcalar.py bina() aynı mı? Her kural tek tek karşılaştırılacak.
- ZeminYerlesim zemin kuralları: yol / kaldırım / bordür / yaya geçidi / rıhtım / yamaç komşuluk mantığı (C2'nin girişi).
  u359 (C2-b): tarla, otopark, rıhtım türleri, T kavşağında yol ver, iki şeritli zebra, yuvarlatılmış kavşak bordürü eklendi;
  Python ve C# kural kural aynı yazıldı (YENI_SEHIR.md > C2-b), Unity'de derlenmedi.
- City3D'deki ölçek ve oturtma: OwnLotDepth, AtolyeBoyCarpani, ArsaOlculu, 12,5 / 14 m arsa.
- Gece ve mevsim kopyaları (PastelKoseMevsim, gece ışığı kopyası): GarajToon'da karşılıkları.
