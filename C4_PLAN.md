# C4: eski şehir düzeninde yeni şehir (plan, 20.12.2026)

Bu plan bir planlama ajanının kod incelemesinden çıktı; uygulamadan önce Erman'ın onayı ve her adımda referans resimleri istenecek.
Kararlar (Erman, 20.12): görünüm ana menü sahnelerinin toon tarzı; yollar İngiltere / Londra; eski semtler, bölge açılış sırası ve
denge korunur; binaların altında zemin yok; şimdilik dekor yok.

## İki temel bulgu
1. Şehir planında 377 yol çizgisi var; yol uzunluğunun ~%90'ı eksenlere 5°'den fazla açılı. Bütün şehri 2,8 m Sahne Atölyesi
   hücrelerine dökmek her sokağı merdivene çevirir. Atölyenin parçaları, malzemeleri, Londra kuralları ve bina tasarımları kullanılır;
   hücre ızgarası yalnız yerel alanlarda (otopark, benzinlik avlusu, tarla).
2. Mantık ızgarası ile çizilen yollar tam örtüşmüyor: 3 981 yol karesinin %20'sinin merkezi en yakın yol çizgisinden 0,5 kareden uzak,
   50 karenin yakınında hiç çizgi yok. Yeni yol ağı karelerle sınanmalı (kuryeler çimde, binalar yolda kalmasın).

Şehir: CityMap 144 × 134 kare (1 kare = 10 m oyun birimi); 3 981 yol karesi (44 köprü), 3 383 yola bakan + 2 627 arka parsel,
679 su karesi, 802 tarla.

## Mimari (önerilen: C seçeneği)
plan.json'dan üretim, Atölye parçaları ve tasarımlarıyla. plan.json hiç değişmez (SehirPlani.Kimlik ve oyun mantığı aynı kalır).
- L0 arazi + çayır (Arazi.Z üstüne örtü, Cim malzemesi), L1 blok dolguları (çim / avlu döşemesi / sanayi asfaltı), L2 vektör alanlar
  (park, meydan, mezarlık, nehir + rıhtım, demiryolu balastı), L3 yollar (plan.yollar + yetim kareler için bağlantı yolları; şerit,
  kaldırım, bordür, kavşak çokgenleri, köprüler; C2-b Londra kuralları yolun kendi çerçevesinde), L4 parseller (her kareye 14 m'lik
  bir Atölye tasarımı, altında zemin yok), L5 yerel Atölye sahneleri (otopark, benzinlik, perakende parkı, şehre yakın tarlalar).
- Yerleşim tek kaynak Python: Tools/YeniSehir/c4_yerlesim.py → Resources/YeniSehir/yerlesim.json (+ PNG önizleme, denetim raporu).
  C# yalnız okur ve mesh kurar.
- Parçalar: 16 × 16 karelik zemin parçaları (81), bölgeye göre ayrık (kilitli semt rengi çalışsın), yakın LOD0 / uzak LOD1 /
  harita zoom'unda tek düşük poligon; binalar mevcut boru hattıyla (AddPrefab, SanalBinalar, SehirKumeleri taşınır, yeniden yazılmaz).
- Bütçe: yollar ~0,6 M üçgen LOD0, dolgular ~0,5 M, tarlalar gölgelendirici şeridiyle (yalnız yakında parça), ~4 500 bina,
  zemin belleği ≤ 60 MB, kurulum ≤ 1,5 s (yükleme ekranında bölünmüş), önbellekli.

## Eşleme
1 kare = 5 Atölye hücresi = 14 m görünür boy (City3D'deki 12,5 m sıkıştırma ve AtolyeBoyCarpani bırakılır; oyun mantığı değişmez).
| Sınıf | Taşıt yolu | Kaldırım (her yan) | Toplam | İşaretler |
|---|---|---|---|---|
| 1 Ana | 4 × 2,8 m | 1,4 m | 1,00 kare | kesikli beyaz şerit + orta çizgi, kavşak kollarında zebra, O/M'de bordür boyunca çift sarı |
| 2 Cadde | 2 × 2,8 + 2 × 1,4 park şeridi | 2,8 m | 1,00 | kesikli orta çizgi, ana caddelerde çift sarı |
| 3 Sokak | 2 × 2,8 m | 2,8 m | 0,80 | orta çizgi yok; büyük yola çıkışta çift kesikli "yol ver" |
| 4 Ara (mews) | 2,8 m | 0–0,7 m | 0,2–0,3 | ortak küp taş yüzey, bordürsüz |
Kavşak bordür yarıçapı 1,4 / 2,8 / 4,2 m. Kaldırımlar tablodaki dar enlerde (Erman, 20.12); kurye ve araç görüntüsü en yakın sürüş
şeridine oturtulur (YolOturt, soldan akış), 2 000 rastgele FindPath + Yumusat yolculuğunun örneklerinin ve bütün yol kare
merkezlerinin %100'ü oturtma menzilinde. Yol kare merkezlerine döşeme bağı yok (C4-2, 20.12: kaldırım dışında kalan 1 052 merkeze
giden kısa çıkıntılar kalktı; merkezler arsaların ön bahçesinde / avlusunda kalır). Binalar arsalarının cephe hattına bakar (C4-2,
`Resources/YeniSehir/arsalar.json`): köşe ve iki yola bakan karede büyük yola; GetDoor'un kapı karesi %93 aynı yolda, %2,7 köşenin
yan yolunda, kalanında arka / yan sokakta (arka giriş). Bina izdüşümü yol şeridine değmez (arsa ön yüzü bina çizgisinde, kaldırımın
dış kenarında). CityMap değişmez.

## Bina seçimi
Kat sayısı Addresses.Floors(t)'ye uyar (asansör ve sipariş kat bilgisi ona bağlı); HighRise 6–12 ve Mixed 7 kat için AtolyeKurucu'ya
"orta katı tekrarla" seçeneği. Semt havuzları: eski şehir / sıra evler (sehir_paketi eski, terrace_houses, kose_blok, kaideli_ev ...),
ana cadde (karma, kose_apartmani, mansion_block; yeni: dükkânlı ana cadde sıra binaları), kuleler (kule, cam_kule, ikiz_kule,
basamakli_kule, grand_hotel), banliyö (ev, banliyo, bahceli_ev, kucuk_ev; yeni: 1930'lar ikiz ev, bungalov), villalar, kır, kampüs
(yeni: fakülte binası), sanayi / liman (yeni: Victoria tuğla liman deposu), AVM / istasyon, kamu yapıları (her biri bir kez).
Zincir dükkânlar çalışma anında PlaceShops'tan sonra tasarımla değiştirilir (24 zincirin hepsinin tasarımı var; arka parsel varsa
drive-thru / müstakil / otoparklı sürüm). Merkez ofis ve kendi dükkânlar (yeni: dark_store, sanal_mutfak) şirket rengi bantlı.

## Adımlar (her biri bir ajan + bir denetim)
C4-0 sözleşme imzası (CityMap çıktılarının özeti, 5 tohum) + toplu_test taban ölçümü · C4-1 Python çekirdek: eşleme, yol grafiği,
kavşaklar, yetim kare bağlantıları, şeritler (referans: Londra sokak kesitleri, kavşak bordürleri, köprüler) · C4-2 parseller ve
yönler (yapıldı, 20.12: referans resim yerine araştırma; arsalar.json, mahalle tipi CityMap semtinden, köşe arsası büyük yola,
Resources/YeniSehir/OKU.md > Arsalar) · C4-3 Unity'de yalnız binalar (KuryeTycoon.YeniSehir bayrağı arkasında); kurye / araç görüntüsünü yol şeridine oturt
(YolOturt), mantık aynı (CityMap / FindPath / Yumusat değişmez; yerlesim.json > oturt dizini ve siniflar.ileri şerit ofsetleri)
(yapıldı, 21.12, u362; Unity'de derlenmedi: kontrol listesi PR'da) ·
C4-4 yol şeritleri, kavşaklar, bordürler, köprüler · C4-5 Londra işaretleri · C4-6 dolgular, park, meydan, nehir + rıhtım
(referans: Thames rıhtımı, Londra park kenarı) · C4-7 kırsal (referans: İngiliz tarlaları) · C4-8 dükkânlar, merkez ofis, kendi
dükkânlar (referans: otoparklı süpermarket, drive-thru, dark store, sanal mutfak) · C4-9 akış ve LOD, performans ölçümü ·
C4-10 denge: toplu_test --hiz 32 ve --gun 120 sonuçları taban ölçümüyle aynı olmalı · C4-11 eski şehir kodunun silinmesi (ayrı PR,
Erman onayıyla) · C4-12 belgeler.

## C4-3 (yapıldı, 21.12, u362)
- Seçenek: PlayerPrefs `KuryeTycoon.YeniSehir` (varsayılan kapalı), menü **Kurye Tycoon > Yeni şehir > C4: yeni şehir görüntüsü
  (aç - kapat)** ya da `YeniSehirTest/bos_sehir.txt` = `yeni ac`. Kapalıyken eski kod yolu birebir (yeni dallar `YeniSehir.Acik` ile).
- Veri: `Tools/YeniSehir/c4_oyun.py` → `Resources/YeniSehir/oyun.json` (JsonUtility düz dizileri; c4_yerlesim.py çağırır) ve Python
  sınaması (C# alanları, kulak kesme, YolOturt kapsaması, soldan akış, kapı eşlemesi).
- Görüntü: yollar / kaldırımlar / kavşaklar / mews yüzeyi (`OrganikSehir3D.YeniSehir.cs`; kır yolları eskisi gibi), 6 989 arsaya Atölye
  binası (`City3D.YeniSehir.cs`, eşleme tablosu `Resources/YeniSehir/OKU.md` > Binalar), dükkân ve merkez ofis kapı arsasına, YolOturt
  (`YolOturt.cs`: kurye, rakip kurye, araba, otobüs). Atölye'ye `BlokSiniri` ve `YalinSurumu` eklendi (önbellek eki "yalin").
- u364 (21.12, Erman: "binaların çoğu eski tip"): arsalara önce elle tasarlanmış Atölye örnek binaları (`atolye_*.json`; u362'de
  havuzlar sehir_paketi.json'un üretilmiş tasarımlarıydı, sıra ev / çarşı şeritlerinde hiç elle tasarım yoktu), genel modüller yedek;
  sıra ev / çarşıda bitişik 1–3 arsa tek elle tasarıma birleşir (şerit kuralı). Yalın sürümde binanın kendi süsleri (baca, çıkma tabela,
  kanopi) kalır. Eşleme: `Resources/YeniSehir/OKU.md` > Binalar. Toon / renk paleti ayrı iş (aynı sürüm).
- Kalanlar (C4-3 içinden sonraya): Erman'ın Unity'de bakması ve referans resimleri (kurye / araç 14 m karede büyük mü; bina
  yoğunluğu); köşe arsasının yan cephe binası; dar blokta şerit binası derinliği; park ve meydan eski kare parçalarıyla (C4-6);
  Bolum ölçümleriyle açılış süresi ve ilk açılıştaki şablon kurulum süresi (C4-9); robot ve yaya görüntüsü kare yolunda.

## Riskler ve kayıtlar
UnityEngine.Random hiç kullanılmaz (oyunun rastgele akışı kayar, denge sayıları değişir). Kurye ve araçlar 14 m karede görece büyük
görünebilir (C4-3'te sorulacak). Eski kayıtlar: düzen korunduğu için plan.json / SehirPlani.Kimlik / CityMap / SaveSystem değişmez,
eski kayıtlar olduğu gibi açılır; kural: plan.json asla yeniden üretilmez. Silme listesi YENI_SEHIR.md A7'den düzeltildi:
SehirPlani.cs, plan.json ve sehir_uret.py kalır; CityMap ızgara dalları, OrganikSehir3D, OrganikZemin, KirOrman, Cim, SuKiyisi,
NehirHayati, BosSehir / YesilSiz / TamBos bayrakları ve Resources/SehirPaketi (Araclar ve Insanlar hariç) gider.
