# Resources/YeniSehir

`yerlesim.json`: yeni şehrin yol yerleşimi (C4-1, C4_PLAN.md). **Elle düzenlenmez**; `Tools/YeniSehir/c4_yerlesim.py`
`Resources/Sehir/plan.json`'dan üretir (plan.json değişmez). C# yalnız okur ve mesh kurar (C4-3 / C4-4). Şemanın tamamı betiğin
başındaki açıklamada.

## Çalıştırma
Repo kökünden (Assets/KuryeTycoon), Unity gerekmez (numpy + Pillow):

    python3 Tools/YeniSehir/c4_yerlesim.py                 # ~16 s; yerlesim.json + YeniSehirTest/c4/*.png + denetim.txt
    python3 Tools/YeniSehir/c4_yerlesim.py --pencere 58 82 10   # ek yakın önizleme (x, y, yarıçap)
    python3 Tools/YeniSehir/c4_yerlesim.py --genis-kaldirim     # eski deneme: kaldırım kare ağına kadar genişler

Çıktı tekrarlanabilir (aynı plan → bayt bayt aynı dosya). Önizlemeler (`sehir.png`, `merkez.png`, `capraz.png`) depoya girmez.

## Kısa şema
- Birim **kare** (1 kare = 10 oyun birimi = 14 m görünür boy), x doğu, y kuzey; kare (x, y)'nin merkezi (x, y). Atölye hücresi:
  1 kare = 5 hücre, kare (x, y)'nin merkez hücresi (5x, 5y).
- `dugumler` `[x, y, tür, derece, halka]` (tür 0 çıkmaz, 1 geçiş, 2 T, 3 dörtyol, 4 diğer), `kenarlar` (orta çizgi, sınıf 1–4,
  kavşak kırpması `t`, köprü aralıkları), `seritler` (taşıt yolu, değişken enli kaldırım, kavşak, kavşak köşesi kaldırımı, dolgu
  çokgenleri), `isaretler` (yalnız konum), `kopruler` (tür, açıklık, tabla eni, kareler, ayak / kule konumları), `kapsama`.
- Sınıflar: 1 Ana 4 × 2,8 m + 1,4 m kaldırım; 2 Cadde 2 × 2,8 + 2 × 1,4 m park şeridi + 2,8 m; 3 Sokak 2 × 2,8 + 2,8 m;
  4 Ara (mews) 2,8 m + 0,7 m ortak küp taş yüzey, bordürsüz. Bordür yarıçapı 4,2 / 4,2 / 2,8 / 1,4 m.
- Kaldırımlar dar, sınıf tablosu eninde (Erman, 20.12). Kaplama kuralı: her yol karesinin merkezi taşıt yolu ya da kaldırım
  üstünde; değilse en yakın kaldırımdan kısa döşeme bağı (`dolgu`). Kurye ve araç görüntüsü yol şeridine oturtulur (YolOturt,
  C4-3); oyun mantığı (CityMap, FindPath, Yumusat) değişmez.

## YolOturt (C4-3)
- `siniflar[s].ileri`: a → b yönünde sürüş şeritlerinin orta çizgiden sol ofsetleri (kare). Soldan akış: araç yolun solunda;
  b → a yönünde ofsetlerin eksisi. İlk değer en soldaki şerit (kurye ve yavaş araç). Ana yol [0,3, 0,1]; cadde [0,1]
  (`park` [0,25]); sokak [0,1]; mews [0] (tek ortak şerit).
- `oturt.dizin` (CSR): kare (x, y) için yakın kenarlar `k[bas[y*W+x] : bas[y*W+x+1]]` (kare merkezine 1,5 kareden yakın
  geçenler). Çalışma anında: mantık konumunun karesi → aday kenarlar → her birinin orta çizgisine izdüşüm, en yakını →
  hareket yönü kenar yönüyle aynıysa +ofset, değilse −ofset → şerit noktası. `oturt.menzil` (1,6 kare) ötesi oturtulmaz.
- Ölçü (2 000 doğrulama yolculuğu, 0,25 adımlı örnekler, en yakın sürüş şeridine uzaklık): `kapsama.oturt`.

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
