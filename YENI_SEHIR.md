# Yeni şehir: altyapı planı

> **16.12 22:37 — PLAN YİNE DEĞİŞTİ (Erman, en güncel):** Şehir, Bina / Sahne Atölyesi aracıyla EN BAŞTAN kurulacak. Önce araç ve
> parçaları menü sahnelerinin kalitesine çıkarılacak; zemin (toprak, çim, tarla, kaldırım, yol, su), binalar ve bütün yapılar araçta en
> üst düzeyde üretilecek. Eski çim / tarla / bina / yapılardaki görsel kusurlar ve mantık hataları eksiksiz düzeltilecek.
> Şimdilik oyundaki şehir "Tamamen boş" deneme ayarıyla gizli (Kurye Tycoon > Yeni şehir menüsü; PlayerPrefs KuryeTycoon.TamBos,
> BosSehir, YesilSiz). Sıra:
> - **Kurallar (Erman, 22:42):** canlı şeyler (insan, hayvan: kuğu, ördek, koyun vb.) MODELLENMEZ; asset olarak alınacak.
>   Hiçbir binanın altında zemin olmaz (arsa levhası, bahçe tabanı, kaldırım parçası yok): bina yalnız kendisi; zemin her zaman
>   Sahne Atölyesi'nin zemininden gelir.
>   Market / dükkân adlarının tabela tasarımları kötü (22:43): tabelalar, yazı biçimi ve yerleşimiyle menü sahnelerindeki tabela
>   kalitesinde yeniden yapılacak (C3).
>   Gerçeklik en üst düzeyde (22:43): hiçbir bina gerçek dışı görünmeyecek; ölçüler, oranlar ve yapı mantığı gerçek binalarla
>   uyumlu olacak (kat yüksekliği, pencere / kapı ölçüleri, çatıların ve bacaların duvarlara oturması, merdiven ve giriş kotları,
>   saçak, yağmur oluğu, iniş borusu gibi gerçek ayrıntılar). Mantık hatası ve kusur kalmayacak; her parça ve birleştirme kuralı
>   bu ölçütle denetlenir (C1).
>   Renkler gerçekçi (22:47): karman çorman, ütopik / pastel şeker renkleri yok. Gerçek Londra malzemelerinin renkleri: sarı-kahve
>   ve kırmızı tuğla, Portland taşı, krem ve beyaz sıva, koyu arduvaz, kiremit; kapı ve dükkân cephesinde ölçülü koyu tonlar
>   (lacivert, koyu yeşil, bordo, siyah). Bir sokakta renk çeşitliliği gerçek bir sokaktaki kadar.
>   Ticari yapı çeşitliliği (22:49): dükkânların hepsi konut binasının alt katı değil. Gerçek hayattaki gibi: kendi binası ve
>   otoparkı olan süpermarket (tek katlı büyük kutu, giriş saçağı, sepet / araba alanı), drive-thru'lu zincir fast food binası,
>   akaryakıt istasyonu, perakende parkı (retail park), müstakil tek katlı dükkân ve kafe, köşe dükkânı, kiosk; ayrıca konut
>   altı dükkânlar (high street). Otopark bir zemin türü olarak Sahne Atölyesi'nde (çizgili park yerleri, araç yolu, bordür);
>   binanın parçası değil (binanın altında zemin olmaz kuralı).
>   Şu an YALNIZ BİNA üretiliyor (22:47): tasarımlardaki ağaç, çit, çalı, bahçe duvarı, bank, saksı vb. çevre öğeleri kaldırılır.
> - **C1 Denetim:** mevcut parça kütüphanesinin (Tools/Blender/pastel_parcalar.py → Resources/Atolye/*.json) ve AtolyeKurucu'nun
>   bütün parça / zemin / birleştirme kurallarının önizlemesi; görsel kusurlar ve mantık hataları listesi (bu dosyaya).
> - **C2 Zemin:** Sahne Atölyesi zemin türleri (çim, toprak / tarla, patika, kaldırım + bordür, yol + şerit + yaya geçidi, meydan,
>   su + rıhtım, kademe / istinat) Blender kalitesinde. Önce Blender hedef render'ı (doğa örneği gibi), sonra araçta aynısı, A0 gibi
>   yan yana karşılaştırma.
> - **C3 Binalar:** parçalar (cephe, pencere, kapı, vitrin, çatı, baca, süs) aynı kalitede; birleştirme kurallarındaki hatalar.
> - **C4 Şehir:** araçla semtler, oyuna bağlantı (yollar, adresler, dükkânlar), toplu testle denge.

> **16.12 21:48 — PLAN DEĞİŞTİ (Erman):** Şehir sıfırdan KURULMAYACAK. Mevcut altyapı (yol ağı, semtler, dükkânlar, adresler,
> yol bulma) ve Bina / Sahne Atölyesi'nin binaları ve donatıları kalır. Değişenler:
> 1. Görünüm, menü sahnelerininkiyle BİREBİR aynı olacak:
>    - GarajToon.shader ve garajın ışık dili.
>    - Menüdeki fırça filtresi (`FircaFiltre.shader`, `UiAnaMenuFirca.cs` ayarlarıyla), şehirde tam ekran.
>    - Şehre özel bütün filtre ve shader'lar kalkar: Pastel, PastelCizgi / CizgiSalinim konturları, BoyaliYaprak, Cim / CimKart,
>      Su, şehir atmosferi ve renk düzeltmesi. YerIsigi (far ışığı) oyun efekti olarak kalır.
> 2. Çevre (arazi, tepeler, nehir ve kıyılar, ağaçlar, çimen, kırsal alan) doğa örneği kalitesinde yeniden yapılır.
>
> Yeni sıra:
> - **A0:** GarajToon ile Blender karşılaştırması.
> - **B1:** Binalar, yollar ve dükkânlar GarajToon + fırça filtresine geçer, önce/sonra görüntüleriyle.
> - **B2:** Çevre yeniden yapılır.
> - **B3:** Eski shader ve kodlar silinir; toplu testle denge kontrolü.
>
> Aşağıdaki "sıfırdan şehir" planı (A1–A7) geçersiz. Yalnız kayıt yapısı değişmediği için "Açık karar" da kalktı.

16.12.2026, Erman'ın kararları:
- Şehir sıfırdan, altyapısıyla birlikte yeniden kurulacak. Eski şehir (ızgara şehir ve organik şehir) artık kullanılmayacak.
- Eski şehir, yeni şehir oynanabilir olana kadar yerinde kalacak; oyun bu sürede eskisi gibi çalışır. Yeni şehir çalışınca
  eski şehrin kodu ve varlıkları tamamen silinecek. Ayarlar'da eski şehir seçeneği kalmayacak.
- Görünüm: ana menü garajının toon dili, gerçek zamanlı (`Resources/Gorsel/GarajToon.shader`). Hedef görüntü
  `YeniSehirOnizleme/doga_kucuk.png` (Blender, `kurulum_form.py > doga_kucuk_cek`).
- Modeller Blender'da üretilir (gerçek oranlı, ayrıntılı; toon yalnız çizim dili). Plan organik, Londra tipi.

## Neden "sözleşme" katmanı
Oyunun World dışındaki 88 dosyası şehri `CityMap` üzerinden kullanıyor (en çok: `CityMap.I.Shops`, `Width/Height`,
`DistrictNames`, `ToWorld`, `UnlockLevel/IsUnlocked`, `RoadAt`, `RegionOf`, `ZoneOf`, `WaterAt`, `FindPath`).
Bugün de `CityMap` iki şehir arasında geçiş yapıyor (`Organik` → `SehirPlani`). Yeni şehir de bu genel API'yi
karşılar. Böylece siparişler, kuryeler, ekonomi ve arayüz ilk günden çalışır. Ardından bu sistemler adım adım yeni
şehrin zengin verisine geçer: yol grafiği, şeritler ve parseller. En sonda kare ızgarası yalnız bir yardımcı olarak kalır.

## Katmanlar
1. **Plan (veri)**: `Tools/YeniSehir/sehir_plani.py`, tohumlu ve tekrarlanabilir. Üretilenler:
   - Arazi yüksekliği; nehirler ve dereler (doğa örneğinin `_dg_nehir_kur` / `_dg_yuk` fonksiyonlarıyla ortak).
   - Yol grafiği: düğümler, kenarlar, yol sınıfı (ana yol / cadde / sokak / ara sokak), şerit sayısı, kaldırım genişliği, ad.
   - Köprüler, semt sınırları.
   - Yapı adaları ve parseller: cephe, derinlik, kullanım (konut, dükkân, restoran, sanayi, park, meydan).
   - Yer adları.
   Çıktılar: `Resources/YeniSehir/plan.json` ve 2B önizleme.
2. **Modeller (Blender)**:
   - Plandan yollar, kavşaklar, köprüler, kaldırımlar, bordürler ve yaya geçitleri. Semt semt parçalara bölünmüş FBX olarak.
   - Bina kiti (cephe modülleri, çatılar, vitrinler).
   - Ağaç kiti: doğa örneğindeki gerçekçi ağaçlar, taç normalleriyle.
   - Sokak donatıları.
   - Malzeme adları GarajToon malzemelerine eşlenir.
3. **Unity**:
   - `YeniSehirVeri`: planı okur, kare ızgarasına işler (sözleşme), yol grafiğinde A* çalıştırır.
   - `YeniSehir3D`: parçaları yerleştirir, LOD ve örnekleme (instancing) yapar.
   - GarajToon malzemeleri; ışık, gölge, SSAO ve sis ayarları `Resources` altında.
   - Gün, gece ve hava sistemlerine bağlanır (`DayNight`, `WeatherSystem`, `GeceIsiklari`).
4. **Oyun bağlantıları**:
   - Kuryeler yol grafiğinde sürer (şerit, kavşak).
   - Siparişler ve adresler parsellerden gelir.
   - Dükkânlar, restoranlar, semt kilitleri, rakipler, trafik.
   - Kayıt sistemi (aşağıda "Açık karar").

## Aşamalar (her biri Blender hedef görüntüsü ya da oyun içi görüntüyle onaylanır)
| # | İş | Onay |
|---|----|------|
| A0 | GarajToon doğrulama: doğa köşesi Unity'de, Blender render'ıyla yan yana | görünüm tutuyor |
| A1 | Plan üretici + 2B önizleme (nehir, tepe, yol ağı, semtler, parseller) | plan beğenildi |
| A2 | Arazi, su ve doğa oyunda (gerçek zamanlı) | doğa örneği gibi |
| A3 | Yollar, kavşaklar, köprüler, kaldırımlar; kuryeler yeni yollarda sürüyor | sürüş ve görünüm |
| A4 | Parseller, bina kiti, dükkânlar, restoranlar, adresler | sokak görünümü |
| A5 | Semtler ve kilitleri; denge: toplu test (pazar payı %45–55, paketler 9–12 gün, son semt ~45–55. gün) | test özeti |
| A6 | Ayrıntı: sokak donatıları, trafik, gece ışıkları, hava | oyun içi |
| A7 | Kayıt uyumu; eski şehrin silinmesi | temiz derleme, toplu test |

## Açık karar (A4–A7 öncesi Erman'a sorulacak)
- **Eski kayıtlar:** Kayıtlar eski şehrin kare koordinatlarını (dükkânlar, merkez ofis) tutuyor. Yeni şehirde bu konumlar
  geçersiz olacak. Seçenekler:
  - Eski kayıtları yeni şehre taşı: dükkânları en yakın uygun parsele koy.
  - Eski kayıtları "eski sürüm" diye işaretle.
  Karar verilmeden kayıt koduna dokunulmaz.

## Silinecek eski şehir (A7)
- Izgara ve organik plan kodu: `CityMap` içindeki ızgara dalları, `SehirPlani`, `Tools/SehirPlani`.
- 3B şehir: `City3D` (+ partial dosyaları), `OrganikSehir3D`, `OrganikZemin`, `SehirKumeleri`, `SanalBinalar`.
- Kır ve kıyı: `KirOrman`, `KirMevsim`, `SuKiyisi`, `NehirHayati`.
- Varlıklar: `Resources/Sehir`, `Resources/SehirPaketi`, kullanılmayan `AnimeToon` malzemeleri.
Kesin liste A7'de derleme ve referans taramasıyla çıkarılır; hâlâ kullanılan bir şey silinmez.
