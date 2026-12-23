# Resources/YeniSehir

`yerlesim.json`: yeni şehrin yol yerleşimi (C4-1, C4_PLAN.md). `arsalar.json`: arsalar ve bina yönü (C4-2). `oyun.json`: ikisinin
C#'ın JsonUtility ile okuduğu düz dizi hâli + kapı eşlemesi (C4-3, `Tools/YeniSehir/c4_oyun.py`). **Üçü de elle düzenlenmez**; `Tools/YeniSehir/c4_yerlesim.py` (arsaları `c4_arsalar.py` ile) `Resources/Sehir/plan.json`'dan aynı çalıştırmada
üretir (plan.json değişmez; `arsalar.json > kenar_sayisi` ve `k` alanları aynı çalıştırmanın `yerlesim.json > kenarlar`
sırasıdır). C# yalnız okur ve mesh kurar (C4-3 / C4-4). Şemaların tamamı betiklerin başındaki açıklamada.

## Çalıştırma
Repo kökünden (Assets/KuryeTycoon), Unity gerekmez (numpy + Pillow):

    python3 Tools/YeniSehir/c4_yerlesim.py                 # ~30 s; yerlesim.json + arsalar.json + YeniSehirTest/c4/*.png + denetim.txt
    python3 Tools/YeniSehir/c4_yerlesim.py --pencere 58 82 10   # ek yakın önizleme (x, y, yarıçap): pencere.png + arsa_pencere.png
    python3 Tools/YeniSehir/c4_yerlesim.py --arsa-yok           # yalnız yollar (C4-1)
    python3 Tools/YeniSehir/c4_yerlesim.py --dolgu-kare         # eski davranış: kaldırım dışı her yol kare merkezine döşeme bağı
    python3 Tools/YeniSehir/c4_yerlesim.py --genis-kaldirim     # eski deneme: kaldırım kare ağına kadar genişler

Çıktı tekrarlanabilir (aynı plan → bayt bayt aynı dosya). Önizlemeler (`sehir.png`, `merkez.png`, `capraz.png`, `arsa_sehir.png`,
`arsa_merkez.png`, `arsa_capraz.png`, `arsa_sanayi.png`, `arsa_banliyo.png`, `arsa_park.png`) depoya girmez.

## Kısa şema
- Birim **kare** (1 kare = 10 oyun birimi = 14 m görünür boy), x doğu, y kuzey; kare (x, y)'nin merkezi (x, y). Atölye hücresi:
  1 kare = 5 hücre, kare (x, y)'nin merkez hücresi (5x, 5y).
- `dugumler` `[x, y, tür, derece, halka]` (tür 0 çıkmaz, 1 geçiş, 2 T, 3 dörtyol, 4 diğer), `kenarlar` (orta çizgi, sınıf 1–4,
  kavşak kırpması `t`, köprü aralıkları), `seritler` (taşıt yolu, değişken enli kaldırım, kavşak, kavşak köşesi kaldırımı, dolgu
  çokgenleri), `isaretler` (yalnız konum), `kopruler` (tür, açıklık, tabla eni, kareler, ayak / kule konumları), `kapsama`.
- Sınıflar: 1 Ana 4 × 2,8 m + 1,4 m kaldırım; 2 Cadde 2 × 2,8 + 2 × 1,4 m park şeridi + 2,8 m; 3 Sokak 2 × 2,8 + 2,8 m;
  4 Ara (mews) 2,8 m + 0,7 m ortak küp taş yüzey, bordürsüz. Bordür yarıçapı 4,2 / 4,2 / 2,8 / 1,4 m.
- Kaldırımlar dar, sınıf tablosu eninde (Erman, 20.12). Yol kare merkezleri kaplanmak zorunda değil (C4-2, 20.12): CityMap'in açılı
  yollar boyunca merdiven biçimli kareleri yüzünden 3 981 merkezin 1 052'si kaldırım dışında kalıyordu ve her birine en yakın
  kaldırımdan kısa bir döşeme bağı (`dolgu`) gidiyordu; gerçek sokakta olmayan bu çıkıntılar kalktı (`seritler.dolgu` boş;
  `--dolgu-kare` eskisini üretir). Merkezlerin %100'ü bir sürüş şeridinin oturtma menzilinde (en uzak 1,21 kare;
  `kapsama.merkez_oturt`), çoğu arsaların ön bahçesinde / avlusunda. Kurye ve araç görüntüsü yol şeridine oturtulur (YolOturt,
  C4-3); oyun mantığı (CityMap, FindPath, Yumusat) değişmez.

## YolOturt (C4-3, u362: oyunda, `Scripts/World/YolOturt.cs`)
- `siniflar[s].ileri`: a → b yönünde sürüş şeritlerinin orta çizgiden sol ofsetleri (kare). Veri soldan akışa göredir; oyun u411'den beri sağdan akar, YolOturt işareti çevirir: araç yolun sağında;
  b → a yönünde ofsetlerin eksisi. İlk değer en soldaki şerit (kurye ve yavaş araç). Ana yol [0,3, 0,1]; cadde [0,1]
  (`park` [0,25]); sokak [0,1]; mews [0] (tek ortak şerit).
- `oturt.dizin` (CSR): kare (x, y) için yakın kenarlar `k[bas[y*W+x] : bas[y*W+x+1]]` (kare merkezine 1,5 kareden yakın
  geçenler). Çalışma anında: mantık konumunun karesi → aday kenarlar → her birinin orta çizgisine izdüşüm, en yakını →
  hareket yönü kenar yönüyle aynıysa +ofset, değilse −ofset → şerit noktası. `oturt.menzil` (1,6 kare) ötesi oturtulmaz.
- Ölçü (2 000 doğrulama yolculuğu, 0,25 adımlı örnekler, en yakın sürüş şeridine uzaklık): `kapsama.oturt`.
- Oyunda (u362): kurye (`Courier`), rakip kurye (`RivalCourierAgent`), araba ve otobüs (`Traffic`; ana yolda araçların yarısı iç
  şeritte) yeni şehir açıkken oturur; yayalar ve robotlar eskisi gibi. Kenar değişiminde önceki kenar 0,12 kare yakınlığa kadar korunur,
  harekete dik ya da duran konumda yön değişmez; görüntü kayması gerçek zamanda yumuşar (kavşakta sıçramasın). Kapalıyken satır
  birebir eskisi (`CityMap.ToWorld`). Python kopyası `c4_oyun.py > Oturt`: yol kare merkezlerinin ve 600 yolculuğun bütün örnekleri
  menzil içinde, şerit noktası hareketin solunda (`YeniSehirTest/c4/oyun_denetim.txt`).

## oyun.json (C4-3, `c4_oyun.py`)
yerlesim.json / arsalar.json'daki `[k, [x0, y0, ...]]` gibi karışık türlü dizileri JsonUtility okuyamıyor: c4_oyun.py düz dizilere
çevirir (şema betiğin başında; alanlar `Scripts/World/YeniSehir.cs > Veri / Arsa / Sinif` ile aynı ve betik bunu sınar). c4_yerlesim.py
her çalıştırmada sonunda çağırır; tek başına `python3 Tools/YeniSehir/c4_oyun.py` (~6 s). Çokgenler: ardışık eş ve doğrusal noktalar
atılır, kendini kesen üreteç çokgenleri (150; kaldırım şeridi iç dönemeçte katlanıyor) kesişim noktalarından basit halkalara bölünür;
hepsi C#'taki kulak kesme kuralıyla (OrganikSehir3D.Poligon) Python'da sınanır: alan eksiği ve çokgen dışına taşan üçgen 0.
Kapı eşlemesi: her adresin `adres_kapi` arsası, kare satırındaki arsalardan yolu GetDoor'un kapı karesinden geçen ilki (%93,0 ana arsa,
%1,1 satırdaki başka arsa, %3,1 köşe arsasının yan cephesi; %2,8'de kapı arka / yan sokakta: bina ana yoluna bakar, kurye arka girişe
gelir). Dükkân ve merkez ofis binası bu arsanın cephe hattındaki satır arsalarının ön yüzü ortasına kurulur (`adres_kx`, `adres_ky`,
`adres_ken`, `adres_kaci`); satırın öbür arsaları boş kalır.

## Binalar (C4-3, u362; u364: elle tasarımlar önce — `Scripts/World/City3D.YeniSehir.cs`)
Her arsaya türüne göre bir Atölye tasarımı (geniş kule / kampüs / sanayi / AVM arsasında yan yana 1–3), ön yönü `aci`, blok sınırının
ön yüzü bina çizgisinden `geri` içeride, eni ortasında. 1 kare = 14 m (eski şehrin 12,5 m sıkıştırması ve 1,32 boy çarpanı yok).

**u364: önce elle tasarlanmış örnek binalar** (`Resources/Atolye/Tasarimlar/atolye_<ad>.json`, Bina Atölyesi'nin u338–u361
ayrıntılarıyla: gömme pencere / kapı, vitrin, saçak, oluk, 3,6 m zemin kat ...), sığan yoksa genel havuz (yedek). u362'de bütün havuzlar
`sehir_paketi.json`'un 1 005 üretilmiş tasarımıydı (`Tools/Blender/sehir_tasarimlari.py`; sıra ev / çarşı şeritleri `s_<bölge>_m<x0><w>`):
teras / çarşı / mews / parka bakan sıra evde (5 773 arsanın 3 773'ü) hiç elle tasarım yoktu, öbür havuzlarda 24 tasarımın en çok 1–4'ü.
- **Şerit kuralı** (teras, park_teras, mews, çarşı): aynı cephe hattında bitişik arsalar (aynı kenar `k` ve yan, `s1` = sonrakinin `s0`,
  yön farkı < 4°, aynı tür; dükkân / merkez ofis satırı diziyi keser) birlikte ele alınır. Her adımda art arda 1–3 arsanın toplam enine
  0,85–1,12 ölçekle sığan elle tasarımlar aday (14 m'lik `terrace_houses` ~3 sıra ev arsasına, 5,6 m'lik `dutch_gable` bir arsaya);
  önce tasarım eşit olasılıkla, sonra sığdığı arsa sayısı seçilir; bina bu arsaların ortak ön yüzünün ortasına kurulur. Komşusuyla aynı
  tasarım seçilmez; aday kalmazsa o arsaya genel şerit modülü (u362 kuralı).
- Yarı (ikiz): yarının enine 0,8–1,05 ölçekle sığan; çiftin ikinci yarısı aynı tasarım. Villa / şehir kenarı: iki yanda ≥ 1 m kalacak
  kadar dar (0,8 ölçekle). Kule / sanayi / AVM / mansion block: her bina payına 0,8 ölçekle sığan. Hepsinde derinlik `bina`'yı 1,5 m'den
  çok aşmaz; adresli arsada `Addresses.Floors`'a ±1 kat yakın olan yeğlenir.
- Zincir dükkânların tasarımları (corner_shop, burger_queen, starbocks ...) ve kamu yapıları (library, school, town_hall ...) arsalara
  konmaz: gerçek dükkân / kamu binası sanılmasın (dükkânlar kapı arsasında kendi binasıyla).
- Tanı: şehir kurulunca Console'da `yeni şehir binaları: N elle tasarım, M genel modül; tür elle/genel: ...` (Python sınaması, rastgelelik
  dışında aynı kural: teras 1 523 / 627, çarşı 994 / 297, ikiz 1 974 / 677, villa 200 / 18, sanayi 127 / 12, kule 18 / 1, kampüs 0 / 31).

Şablonlar yalın sürüm (`AtolyeUretici.YalinSurumu`): arsa süsleri (çit, ağaç, bank, kasa, `arsa_` zeminleri) ve arsa zemini (parsel)
atılır; **u364: binanın parçası olan süsler kalır** (`GercekciMalzeme.BinaSusu`: taş baca, çıkma tabela, akaryakıt kanopisi / pompası,
drive-thru penceresi; garaj stilindeki tam şablonla aynı bina). Tente, tabela yazısı, pencere, kapı, oluk, korkuluk blok / üslup
parçasıdır, yalın sürümde de vardı. Önbellek eki `yalin2`. Genel havuz başına ad sırasıyla eşit aralıklı en çok 24 tasarım; elle tasarım
havuzu sınırsız. Rastgelelik `System.Random(20261221)` (UnityEngine.Random yok).
| arsa türü | elle tasarım (önce) | genel havuz (yedek) | yerleşim |
|---|---|---|---|
| `teras` | terrace_houses, kaideli_ev, kemerli_gecit, dutch_gable, fachwerk_ev, tas_kule | `Bolge_eski` şeritleri (Londra sıra evi) | şerit kuralı (1–3 arsa, 0,85–1,12) |
| `park_teras` | kaideli_ev, terrace_houses, tas_kule, dutch_gable, mansion_block (3+ kat) | `Bolge_eski` şeritleri, 3+ kat | aynı |
| `mews` | kemerli_gecit, fachwerk_ev, kucuk_ev (en çok 2 kat) | `Bolge_eski` şeritleri, en çok 2 kat | aynı |
| `carsi` | old_pub, books, butcher, bakery, flowers, kose_apartmani, pastel_kuleler, ince_kule, konut_blogu, mansion_block | `Bolge_karma` şeritleri (zemin katı dükkân) | aynı |
| `ikiz` | kucuk_ev, villa, fachwerk_ev, koy_tudor, koy_beyaz, koy_kulubesi, odunluklu_ev, yari_ahsap_kir_evi | `Bolge_ev` + `Bolge_banliyo`, en çok 3 hücre | çiftin iki yarısı aynı tasarım, ortak sınıra yaslı |
| `villa`, `park_villa` | villa, georgian_kosk, victoria_kosku, cam_villa, edwardian_malikane, hampstead_evi, bahceli_ev | `Bolge_villa` + 4–5 hücrelik `Bolge_ev` | ortada, iki yanda ≥ 1 m |
| `ucra` | ciftlik_evi, odunluklu_ev, tas_kulube, yari_ahsap_kir_evi, koy_tas_ev, koy_tudor, koy_ikiz, ciftlik_evi_beyaz / _tas / _tugla, bahceli_ev | `Bolge_ucra` + `Bolge_banliyo` + `Bolge_ev` | aynı |
| `kule` | cam_kule, ikiz_kule, basamakli_kule, ince_kule, tas_kule, grand_hotel, kose_blok, konut_blogu | `Bolge_kule` | geniş arsada yan yana (her 15 m'ye bir, en çok 3) |
| `kampus` | — (elle tasarlanmış kampüs binası yok) | `Bolge_kampus` | aynı |
| `sanayi` | factory, depot, garage, greenhouse | `Bolge_sanayi` + `Sanayi_depo` / `fabrika` / `garaj` | aynı |
| `avm` | galleria, mall_otopark, retail_park, department_store, swan_centre | `Bolge_avm` | aynı |
| `park_apartman` | mansion_block, kose_blok, avlulu_blok, konut_blogu, kaideli_ev | `Bolge_eski` / `Bolge_karma` 4+ kat bloklar | aynı (şimdiki arsalarda yok) |
| dükkân, merkez ofis | dükkânın kendi Atölye binası (`ShopModel`), merkez ofis modeli | — | kapı arsasının satırına (yukarıda) |
Eşleme kodda `City3D.YeniSehir.cs > ElEsleme`; bu tabloyla aynı tutulmalı (bulunamayan ad Console'da uyarıyla atlanır).
Eski döngüden yalnız park ve meydan parçaları kalır (C4-6 yeniden yapar); sokak donatıları kurulmaz. AVM semtindeki dükkânların ayrı
binası yok (eskisi gibi). Bilinen eksikler: köşe arsasının yan cephesi ayrı bina değil; elle tasarım sayısı az (teras 6, ikiz 8): aynı tasarım sık tekrarlanır (art arda değil); dar blokta (arsa `bina` < 5,6 m) şerit binası
arkadaki arsaya taşabilir; kavşak ve bordür ayrıntısı, köprü korkuluğu, işaretler C4-4 / C4-5.

## İşaretler (C4-5 çizer; burada yalnız konum)
| tür | kural | referans |
|---|---|---|
| `zebra` | kalabalık semtte (O, M, H, Z, A, C) her kavşakta en çok bir zebra, en uzun ana yol / cadde kolunda, bordür kavsinden 1,4 m sonra; ayrıca uzun düz caddede adanın yanında. 3 m boy; iki yanda 1 m geride kesikli durma çizgisi; iki bordür boyunca her yaklaşımda 12,6 m zikzak; bordürde kabartmalı (kırmızı, dokunsal) döşeme | 59cf7f89, a91ab551, dcb1aecc |
| `yolver` | T / çok kollu kavşakta sınıfı en büyük koldan küçük her kolun ağzında çift kesikli beyaz çizgi | 59cf7f89 |
| `sari_kutu` | dörtyolda en az üç kol ana yol / cadde ve biri ana yol: sarı taralı kutu (kavşak çokgeni) | 2971cd17 |
| `cift_sari` | ana yol ve caddede, yanı eski şehir (O) ya da çarşı (M) olan bölümlerde bordür boyunca çift sarı (köprüde yok) | 2b70c4ca, 2971cd17 |
| `tek_sari`, `oluk` | ara sokakta (mews) ev cepheleri boyunca tek sarı çizgi; ortada düz küp taştan su oluğu | 12fb2048, 1a390488, 42b77ad4 |
| `ada` | ana yol / caddede 3 kareden (42 m) uzun düz bölümün ortasında 8,4 × 1,8 m yaya sığınağı adası (ana yolda 1,2 kat en), iki bordürde dokunsal döşeme; 6 kareden uzunsa yanında zebra | 2b70c4ca, 9b075dcd, 33c8687c |
Sınıftan türeyen sürekli çizgiler (her kenarda, ayrı kayıt yok): ana yolda kesikli beyaz şerit çizgileri ve orta çizgi; caddede
kesikli beyaz orta çizgi, park şeridi; sokakta orta çizgi yok; mews'te çizgi yok (küp taş). Kenar çizgisi yalnız köprülerde.

## Köprüler (`kopruler`, C4-4 kurar)
Erman'ın tercihi Budapeşte köprüleri. Tür açıklığa ve sınıfa göre:
| tür | kural | referans |
|---|---|---|
| `tas_kemer` | sokak / ara sokak ya da 21 m'den kısa açıklık: taş kemerler (ayak arası ~1,5 kare), taş korkuluk | 3811a4de (Charles Köprüsü) |
| `celik_kemer` | ana yol / caddede 70 m'den kısa açıklık: taş ayaklar üstünde sarı çelik kemerler (ayak arası ~3 kare) | 92915bda (Margit Köprüsü) |
| `zincir`, `beyaz_asma`, `celik_kafes` | ana yol / caddede ≥ 70 m açıklık (ana nehir geçişleri), batıdan doğuya sırayla: taş kemerli kuleler + zincirli asma + çelik kafes korkuluk; beyaz kuleli asma, geniş tabla; yeşil çelik kafes, taş ayak | 6dffc377 (Széchenyi), b3c3cd58 (Erzsébet), 9783ba87 (Szabadság) |
Yüksek beton viyadük (514faa97) gerekmiyor: şehirde derin vadi geçen yol yok.

## Referanslar (Erman, 20.12; `/mnt/user-data/uploads/`, depoda değil)
İnsan, araç, bayrak, reklam, ağaç ve sokak donatıları yok sayılır (dekor sonra).
| dosya | ne gösteriyor | kullanım |
|---|---|---|
| 65e849c6-image.png | çok şeritli bölünmüş yol: kesikli beyaz şerit çizgileri, düz kenar çizgisi, orta refüj | yalnız ana yolun işaret düzeni (ana yol şehir içi kalır, kaldırımlı) |
| 2b70c4ca-image.png | Streatham ana caddesi: dükkânlı kırmızı tuğla sıra binalar, kesikli beyaz orta çizgi, bordürde çift sarı, korkuluklu orta ada | cadde (sınıf 2) |
| b2940a72-image.png, 33c8687c-image.png, 9b075dcd-image.png | Regent Street: geniş açık renk taş plak kaldırım, granit bordür, kavisli cadde, ortada yaya sığınağı | cadde: geniş kaldırım, `ada` |
| 2971cd17-image.png | Piccadilly kavşağı: sarı kutu / tarama, çift sarı, geniş döşeli köşeler | `sari_kutu`, kavşak köşe kaldırımı |
| 1d59c4f6-image.png | City'de dar geçit: granit küp taş, kenarda taş plak, bordür yok | yaya geçidi / ara sokak yüzeyi |
| 12fb2048-image.png, 1a390488-image.png, 42b77ad4-image.png | mews: granit küp taş yüzey, ev cepheleri boyunca tek sarı çizgi, ortada düz taş su oluğu, çoğu kez kemerli giriş | ara sokak (sınıf 4): `tek_sari`, `oluk` |
| 59cf7f89-image.png | Abbey Road zebrası: iki yanda kesikli durma çizgisi, yaklaşımda beyaz zikzak, granit bordürlü geniş plak kaldırım, alçaltılmış bordür (Belisha fenerleri dekor: atlandı) | `zebra` |
| a91ab551-image.png | kavşağa yakın ana cadde zebrası, zikzaklar | `zebra` |
| dcb1aecc-image.png | bordürde kırmızı kabartmalı (dokunsal) döşemeli zebra, plak kaldırım | `zebra.dokunsal` |
| 3811a4de-image.png | Charles Köprüsü (Prag): çok kemerli taş köprü, korkuluklu | `tas_kemer` |
| 514faa97-image.png | yüksek ayaklar üstünde beton otoyol viyadüğü | gerekmiyor (derin vadi yok) |
| 9783ba87-image.png | Szabadság Köprüsü (Budapeşte): yeşil çelik kafes, taş ayak | `celik_kafes` |
| 6dffc377-image.png | Széchenyi Zincirli Köprüsü: taş kemerli kule, asma zincirler, çelik kafes korkuluk | `zincir` |
| 92915bda-image.png | Margit Köprüsü: taş ayaklar üstünde sarı çelik kemer açıklıkları | `celik_kemer` |
| b3c3cd58-image.png | Erzsébet Köprüsü: beyaz asma kuleleri, geniş tabla | `beyaz_asma` |
| ee5129ad-image.png | kuşbakışı: yollu, ağaçlı park; yanında sık yapı adalı cadde | ada / park kenarı ilişkisi (C4-2, C4-6) |

## Arsalar (`arsalar.json`, C4-2; C4-3 binaları buraya koyar)
Erman referans resim yerine araştırma istedi (20.12). Kaynaklar: Urban Design Compendium (dar arsa ~5 × 20 m; ticari / sanayi /
kamu 15–20 × 30–40 m, küçük arsalarla sarılır), Surrey Healthy Streets 4.6 (blok 50–150 m; binalar sokağa bakar, sağır cephe yok),
Wikipedia: Byelaw terraced house (1,8 m'lik ön bahçe, uzun dar arka avlu, 8–12 evlik sıralar), Mews (sıra evlerin arkasındaki
servis sokağı, iki yanda ahır, arkası evlerin bahçesine yaslanır), Historic England "Town Houses" (dar cephe, çift derinlikli
plan, ana caddelerde zemin katı dükkân, mews evleri evlere avlu / bahçeyle bağlı).
- **Mahalle tipi** CityMap semtinden: M çarşı (high street), O sıra ev, E / B ikiz ev, V villa, U şehir kenarı evi, H kule, C kampüs,
  W sanayi, A AVM. Sınıf 4 (ara sokak) kenarında konut / çarşı → mews. Yolun karşısı park / mezarlıksa konut ve kule → park kenarı
  (parka bakan büyük sıra ev, müstakil ev, mansion block). P, Z, R, G, D, kır, su: arsa yok.
- **Ölçüler** (`turler`, m; en: en az / tipik / en çok): çarşı 5 / 6 / 7,5, derinlik ≤ 30, bina 15, bina çizgisinde · sıra ev
  4,5 / 5,2 / 6, ≤ 28, bina 10, 1,8 m ön bahçe · mews 4 / 5 / 6, ≤ 9, bahçesiz · ikiz ev 7 / 8 / 9 (çiftin yarısı), ≤ 40, 6 m
  ön bahçe · villa 15 / 19 / 25, ≤ 50 · şehir kenarı 12 / 15 / 20 · kule 25 / 30 / 40 · kampüs 30 / 40 / 60 · sanayi 20 / 30 / 45,
  ≤ 60, önde yükleme avlusu · AVM 40 / 60 / 90 · parka bakan sıra ev 6 / 7 / 8. CityMap blokları çoğu yerde 2–3 kare (28–42 m)
  derin: sırt sırta iki arsa bloğu ortadan böler; dar blokta `bina` ≤ derinliğin %65'i, `geri` kalanın ≤ %35'i (arkada bahçe kalır).
- **Ön yön**: her arsa kendi cephe hattının yoluna bakar (`aci`: arsadan yola). Köşe arsası iki yoldan sınıfı büyük olana bakar
  (`kose` yan cephe); küçük yolun ilk 0,5–1,2 karesi köşe binasının yan cephesidir. İki yola bakan kareler (arka sokaklı arsa)
  büyük yola bakar; kapısı (CityMap.GetDoor) arka / yan sokakta kalabilir (kurye arka girişe gelir).
- **Kareler**: `adres` her yola bakan yapı karesini (3 125) arsalarına bağlar (ilki ana arsa: kare merkezinin cephe izdüşümü onda;
  sıra evde öbürleri aynı karenin cephe payındaki komşu evler). `kareler` boş ve `sahip` null olan arsa adressiz dolgudur (sokak
  sırası kesilmesin diye; oyunda sipariş yok). `arka`: arsanın içinde kalan iç kareler (arka bahçe / avlu); listede olmayan iç
  kareler blok içidir (C4-6 dolgu).
- **Denetim** (`denetim`, `YeniSehirTest/c4/denetim.txt`): arsasız yapı karesi 0 / 3 125; arsa ön yüzünün %99,2'si kaldırım
  kenarında; kapı karesi arsanın yolunda %93,0, köşe arsasının yan yolunda %2,7, kalan %4,3 iki yola bakan karede öbür yolda; arsalar
  arası örtüşme %0,02; kare merkezlerinin %76'sı kendi ana arsasının içinde, %95'i 0,38 kareden yakın. Önizleme: `arsa_*.png`
  (renk türü, koyu şerit önerilen bina, ok ön yön, halka köşe arsası, beyaz nokta arsalı yapı karesi).
