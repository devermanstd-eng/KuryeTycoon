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

## C2-a zemin malzemeleri (u358)
Amaç: Sahne Atölyesi zemini (sonra yeni şehir) menü sahneleri gibi garaj toon görünümünde; yol ve kaldırım Londra gibi.
Unity'de derlenmeden yazıldı.

**GarajToon yeni özellikleri** (hepsi 0 iken eski davranış; döşeme, agrega ve su nesne uzayı metresinde: konum × `_OrguOlcek`,
yatay düzlem nesnenin x-z'si):
| Özellik | Anlamı |
|---|---|
| `_Doseme` | Yukarı bakan yüzde döşeme: 1 kare plak (sıra kaymasız), 2 küp taş (yarım kaydırmalı, ara sıra koyu taş), 3 büyük taş plak (sıralar rastgele kaymalı) |
| `_DosemeBoyut` | x en, y boy, z derz genişliği (m), w birim başına ton çeşitliliği |
| `_DosemeDerz` | derz rengi = taban × bu |
| `_Agrega`, `_AgregaRenk`, `_AgregaOlcek` | asfaltta ince açık taneler (+ biraz koyu tane); 1/m ölçek |
| `_Su`, `_SuAcik`, `_SuKoyu`, `_SuParilti`, `_SuOlcek`, `_SuHiz`, `_SuYon` | toon su: akışla kayan keskin sınırlı üç ton bant + seyrek ince parıltı; saydamlık yok |
| `_DesenGoreli` | 1: `_DesenB`, `_DesenC`, `_BenekRenk` tabanın çarpanı (birleşik `_Kose_` malzemede her yüzey kendi tonunda lekelenir) |
| `_DesenNesne` | 1: yapısal desen dünya yerine nesne metresinde |
| `_OrguGoreli` | 1: `_OrguHarc`, `_OrguRenk2` tabanın çarpanı (birleşik malzemede taşlar beyaza çekilmez) |
Birim ya da derz ekranda birkaç pikselden küçülünce desenler ortalama tona söner (`_Orgu` gibi): uzakta titreşme yok.

**Etiket → malzeme** (GercekciMalzeme.Renk + ZeminAyarla; desenler göreli, nesne metresinde):
| Etiket | Renk | Desen |
|---|---|---|
| Cim | menü çayırı #7F9459 (açık #869A5E, koyu #788D53, #71874F; ham tonların sırası korunur) | leke 0.09/m (#8A9C62, #71874F), benek 1.6/m #9AA86E |
| Toprak, Patika | menü patikası #B49A76 / #A38968; tarh toprağı #6E5644 | leke 0.5/m (#A38968, #C2A984), çakıl beneği 9/m #857260 |
| Asfalt | koyu gri #3C3C3F, yama #333336 | hafif iki ton (0.15/m) + agrega #6C6A67, 30/m |
| Kaldirim | gri beton #A6A39C / #A09D96 | `_Doseme` 1: 0.7 × 0.7 m plak, 12 mm derz (taban × 0.55) |
| Meydan | gri-kahve küp taş (#8C8378, #837A70, #958C80, #7C746A) | `_Doseme` 2: 18 × 10 cm, 14 mm derz |
| Su | donuk yeşil-mavi #4D6B66 | `_Su` 1: #5E7F78 / #3F5A56 bant, #B9CCC4 parıltı |
| Serit (yeni) | beyaz #EEEDE8; sarı tonlu ise #E2BC3A | — |
| Bordur (yeni) | granit #8E8D89 / #979591 / #86857F | `_Orgu` 3 (0.9 m blok, göreli derz) |
| Cicek | menü çiçekleri (#D25A6E, #EBC844, #F2EEE4, #A985C4) | — |
| Tas | Portland (değişmedi) | `_Orgu` 3, artık göreli harç (tek renkli malzemede aynı sonuç) |
| Iz | ham renk (çift sarı çizgi sarı kalır) | — |

**Bekleyen (başka dosyalar):**
- Yol çizgileri bugün `Pastel_Silme_fbf7ee` (bina silmesiyle aynı ad): ayırt edilemiyor, Portland rengine dönüyor.
  `pastel_parcalar.py`'de zemin çizgileri (`z_serit`, `z_serit_kenar`, iki `z_gecit`) `SILME` yerine `PM("Serit", "#fbf7ee")` olmalı.
  Bordür taşı (`_kaldirim_seridi` ve `z_bordur_kose`'deki `TAS3`) `PM("Bordur", "#9a9894")` olmalı.
- `AtolyeKurucu.BirlesikAd`: zemin etiketleri kanonik gruba (Duz, Tas) karışıyor. `GercekciMalzeme.KendiGrubu(et)` ise
  `"Pastel_" + et + "_Kose_ffffff"` dönmeli. Ardından `AtolyeOnbellek.UreticiSurum` bir artmalı.

## C2-b zemin türleri ve Londra yol kuralları (u359)
Amaç: Sahne Atölyesi'nde bir Londra kasabası kurulabilsin (görünüm menü sahnelerinin toon dili; yol ve kaldırım İngiltere kuralıyla).
Eski şehrin plan ve dengesi değişmedi (C4'e kaldı). Unity'de derlenmeden yazıldı. Kurallar `pastel_parcalar.py: zemin_yerlesim` =
`AtolyeKurucu.ZeminYerlesim` (alanlar: `zemin_alanlari` = `ZeminAlanlari`).

**Yeni zemin türleri** (ZEMIN_TUR sonuna eklendi, fırça sırası eski türlerde aynı; `otopark`, `rihtim` sert zemin: kademede istinat):
| Tür | Parçalar | Kural |
|---|---|---|
| `tarla` | `z_tarla_<surum / bugday / yesil>_<tam / uc / iki>`, `z_tarla_kenar` | Bağlı alan başına (alanın ilk hücresi) Karma ile sıra yönü (9) ve ekin (10): sürülmüş toprak sırtları, 0,55 m buğday sıraları, yeşil ekin öbekleri; 0,6 m sıra adımı, hücre sınırında iz yolu. Sıranın bittiği uçta 0,4 m baş (`uc` / `iki`), tarla olmayan her kenarda 0,25 m çim payı |
| `otopark` | `z_otopark`, `z_otopark_<d0 / i / d1>_<0…5>`, `z_otopark_bordur` | Alan başına: araç yolu sınır kutusunun uzun kenarı boyunca (eşitse Karma 12). Dik yönde 6 hücrelik modül: dış park (2 m çizgi + arka çizgi), iç park, 2 hücre araç yolu, iç, dış; park yeri 2,4 × 4,8 m, araç yoluna bakar. Çizgiler alan boyunca 2,4 m arayla (hücre başına 6 evre). Yol ve otopark dışındaki komşuya granit bordür. Yol hücresi otoparka bakan kenarına kaldırım koymaz (giriş), köşede yuvarlatılmış bordür. En iyi derinlik 6 ya da 3 hücre (park, park, araç yolu) |
| `rihtim` | `z_rihtim`, `z_rihtim_kenar / _baba / _halka` | Döşeli gezinti yolu (Kaldirim plağı); suya bakan kenarda granit harpuşta (suya 6 cm taşar) ve granit rıhtım duvarı, Karma (11 + yön) % 6: 0 bağlama babası, 1 duvarda bağlama halkası. Su hücresi rıhtıma bakan kenara taş kenar koymaz; köşe babası çevresi yalnız rıhtım olan köşede yok |

**Yol (Londra):** zebra 0,35 m beyaz şerit / 0,35 m koyu asfalt, hücreye tam oturur; iki şeritli yolda öbür şerit kavşağa değiyorsa
zebra yolun bütün eninde (T kavşağında karşı şerit de). T kavşağının ağzında, tali yolda çift kesikli beyaz "yol ver" çizgisi (`z_yolver`;
o hücrede zebra, orta çizgi ve rögar yok). Kavşak köşesinde (iki kenar yol, köşegen yol değil) yuvarlatılmış bordür (`z_bordur_kavis`,
0,6 m çeyrek daire; daha büyük yarıçap komşu kaldırım şeritlerini değiştirmeyi gerektirir). Çift sarı çizgi yalnız bordür boyunca
(değişmedi). Belisha feneri ve zikzak çizgi donatı / sonraki tur.
**Kaldırım:** `z_kaldirim` ve `_kaldirim_seridi` düz üst, tek ton: Londra plağı ve derzi malzemeden (`Kaldirim` → `_Doseme 1`,
0,7 m). Eski dama karolar kalktı (derzler ikileniyordu).
**Malzeme:** `Tarla` (#8E6440 toprak, #6E4A2E karık, #9C7350 sırt; leke 0,5/m + kesek beneği 7/m), `Ekin` (buğday #E2BE52 / başak
#E8C766, yeşil ekin #5E9A3C / #79AD4A; hafif leke 0,35/m) GercekciMalzeme.Renk / ZeminAyarla / KendiGrubu; Python önizlemesi
`gercekci_hex` artık zemin etiketlerini de çeviriyor, `sahne_ciz` oyundaki paletle çiziyor.
**Örnek sahne:** `sahne_londra_ornek.json` (16 × 16): nehir + rıhtım, iki şeritli cadde, T kavşağı (yol ver, zebra), sıra evler, köşe
dükkânı, meydana bakan pub, perakende parkı ve benzinlik ortak otoparkın araç yoluna, Sparx Express kendi otoparkına bakar, tarla şeridi.
Eski örnek sahnelerde zemin kuralı değişikliği: T kavşaklarında yol ver çizgisi, zebra iki şeritte, yuvarlatılmış kavşak köşesi
(`nehir_kenari`).
