# Hedef şehir üreticisi

Oyundaki hedef şehir görünümünün (`Scripts/World/HedefSehir.cs`, u401) verisini üretir. Kaynağı Erman'ın 23.12'de onayladığı örnek şehir.
Klasör adı `~` ile biter: Unity içe aktarmaz (`.cpp` dosyaları derlemeye girmesin), `.meta` gerekmez.

- `yapilar.h`: bina, ağaç, araç, lamba üreticileri (örnektekiler; bütün yüzler ayrıntılı, üç LOD).
- `ozel.h`: özel yapılar (benzinlik, hastane, stadyum, okul, belediye, pub, gölet, türbin ...). Kaçar tane ve ne aralıkla: `uret.cpp > OZ`; yerleşim `ozelYapilar()`.
- `arazi.h`: tepeler ve zemin bölme; `yol.h`: kavşak, şerit, ok, ışık, kaldırım eşyası; `donel.h`: dönel kavşaklar; `buyuk.h`: havalimanı, çevre yolu, bölünmüş yollar.
- `trafik.h`: canlı trafiğin şerit ağı (yollar, kavşak bağlantıları, çatışmalar, ışıklar, park cepleri); oyunda `Scripts/World/HedefTrafik.cs`.
- `uret.cpp > tasmaDuzelt()`: yola taşan binayı geri çeker / küçültür; `tasmaDenet()` sonunda kaç yapının taştığını yazar (0 olmalı).
- `dolgu.h`: boşluk doldurma (bina, otopark, avlu); `park.h`: yapıların otoparkına gerçek araç; `arac.h`: araç modelleri (kurgusal markalar), `arac_hizmet.h`: taksi, uygulama aracı, polis, `arac_otobus.h`, `arac_ambulans.h`.
- `dukkan.h`, `anit.h`, `sokak.h`: restoran / market, büyük yapılar, sokak eşyası.
- `uret.cpp > yerlesimler()`: şehirden uzaktaki köy ve kasabalar; `kir()`: tarla, otlak, koru.
- `uret.cpp`: şablon listesi, arsalara yerleşim, sabit çevre (bahçe, bordür, yol çizgisi, rıhtım, köprü, park, meydan), dosya yazımı.
- `render.cpp`: önizleme çizeri. Yüzeyleri **oyunun gölgelendirici koduyla** boyar (`Resources/Gorsel/HedefToon.hlsl`).
- `veri.py`: `oyun.json`, `yerlesim.json`, `plan.json` → düz metin.

```
./uret.sh                        # Resources/YeniSehir/hedef_sehir + hedef_cevre + hedef_yakin (.bytes, her biri 10 MB altında kalmalı)
./uret.sh resim 835 700 300 47   # önizleme: merkez x, y (metre = kare × 14), uzaklık, eğim
```

`oyun.json` değişirse (arsa sayısı / sırası) yeniden üretilmeli; oyun arsa sayısı tutmazsa Console'a yazar ve Atölye binalarına döner.
Tohum sabit: aynı veri aynı şehri verir. Bina çeşidi eklemek için `uret.cpp > sablonlar()`; hangi arsaya ne konacağı `binalar()`.

## Nehir, köprüler ve yamaç (u406)

- `kopru.h`: `SUD` suyun zeminden aşağısı (m); `gecisBul` yol × nehir geçişlerini, `kopruCiz` köprü türlerini, `kiyiKur` rıhtım duvarlarını kurar; `nehirYaz` oyunun zemini kestiği maskeyi yazar.
- `uret.cpp` `arsaDuzle` çok eğimli arsayı düzler, `oturt` yapının tabanını ayak izinin en yüksek noktasına çıkarır (`Yer.dz`). `YERLER=1` ile `@dik` satırları 2,6 m'den çok fark kalan yapıları verir (şu an yok).
- `citler` / `engel`: bahçe parçaları yol, kaldırım, su ve komşu yapıda kesilir.

## Bahçe ve ağaç düzeni (u408)

- `bahce.h`: bahçe / avlu eşyası (`BAHCE` listesi, ad `b_` ile başlar). `bahce()` ile `OR` listesine girer; oyunda `HedefOrman` çizer, `SusOran`'dan uzakta gizler.
- Ev bahçesi düzeni `cevre()` 1. bölümde (`esy`), bina dipleri aynı bölümün sonunda, boş taş yüzeyler `acikAlan()`'da.
- `turSec`: semtin ağaç türleri; `agac()` binaya ve asfalta yakın yere büyük ağaç koymaz.

## Garaj, otopark, yeni yapılar (u410)

- `bahce.h` `bh_garaj` (`g_garaj`, 8 çeşit): müstakil evin garajı; `cevre()` eve göre yer ve araç yolu açar. `YERLER=1` ile `@garaj` satırları.
- `dolgu.h` `Otopark`: girişli otoparklar; `binaPark` büyük binanın yanına kendi otoparkını koyar (`@bpark`). `otoparkta()` ağaç ve çalıyı otoparktan uzak tutar.
- `tesis.h`: itfaiye, eczane, banka, ATM, fabrikalar, atölyeler (`ts_*`); yerleri `uret.cpp` `OZ` tablosunda. `fn` boş olan satırlar (`y_konak_blok`, `y_modern_apart`, `y_blok60`) YAPI şablonlarını merkeze apartman olarak koyar.

## Sokak düzeni: sağdan akış, ışıklar, geçitler, duraklar (u411)

- `core.h` `SAG` (−1): sürüş yönü d iken kaldırım yanı `perp(d) * SAG`. Bütün yönler buradan; soldan akışa göre çizilmiş arsalar (`dukkan.h`, `anit.h`, `tesis.h`) `uret.cpp` `AYNA` listesiyle aynada kurulur.
- `kavsak.h`: çizimden önce plan. `TKISA` / `TREP` çok kısa kenarla bağlı en çok üç kavşağı tek düğüm sayar; `GC` yaya geçitleri, `DR` otobüs durakları, `seritKay` sığınağın yanında şeridi dışa açar.
- `trafik.h` `evreKur`: ışık evreleri. Yolları kesişen iki kol aynı evreye giremez (karşıdan gelene yol veren sola dönüş dışında); sonda yaya evresi. Süreler `HedefTrafik.cs`'teki sabitlerle aynı olmalı.
- Lambalar: sinyal şablonları (`sokak.h`) merceklerini `mercek()` ile bildirir; yerleri veriye yazılır, oyunda tek mesh çizilir.
- Kapaklar (`bahce.h` `b_yer_*`): toplu çizilir, zemine yatar.
- Denetimler (`yonDenet`, `evreKur`), 0 olmalı: ters akan şerit, ters dönen ada, ters park cebi, meydana giren, çakışan yeşil. `YERLER=1`: `@ters`, `@tasan`, `@adada`, `@isikli`, `@durak`, `@siginak`.
- `hedef_sehir.bytes` imzası `HDS7` (u420: yolların türü; u423–u425: taksi, uygulama aracı, polis, otobüs, körüklü parçaları ve ambulans listeleri); eski kodla okunmaz.

## Şirket garajı, kültür evi, çiçek bahçeleri (u412)

- `garaj.h`: `gr_sirket` (şirketin garajı; yeri `uret.cpp` `merkezYaz` ile `hedef_merkez.json`'a yazılır, `CityMap.HQTile` oradan okur), `gr_kosk` (meydandaki kitap köşkü), `gr_kultur` (kiliselerin yerini alan kültür evi).
- Plandaki `mezarlik` çokgenleri artık çiçek bahçesidir (`uret.cpp` `kir()`: halka ve çapraz yollar, tarhlar, köşk, çardak). Alan adı veri uyumu için değişmedi.

## Yol alanı ve denetim (u412)

- `yolag.h`: şehir çokgenleri + bağlantı yolları + dönel kavşak + dönüş yayları → uzaklık alanı (0,35 m ızgara, mm); kapama 1,8 m (sivri ada yuvarlanır), açma 0,9 m. `asfaltta()` ve `kaldirimda()` bu alanı okur.
- `yolson.h` (trafik ağı kurulduktan sonra): `yolAlanSon` köşe açar ve kopuk yolu birleştirir, `bordurCiz` sınırı izler, `cizgiKirp` asfalt dışına taşan boyayı keser, `esyaDuzelt` bordüre basan direği / aracı kaydırır, `yolUcgenle` + `yolYaz` → `hedef_yol.bytes` (oyunda `OrganikSehir3D.HedefYollar`).
- Boya katmanları: yama 9,4 cm, renkli şerit 9,95, beyaz 10,5, sarı 11. Yeni boya `YB2`'de olsun; asfalt 8,4 cm.
- `denet.h` her üretimde yazar: `YOL DENETİMİ` (oyunun çizdiği yüzeyler 0,5 m ızgarada üst üste: gömülen, havada kalan, titreyen alan) ve `KAVŞAK DENETİMİ`. `DENET=1` en kötü yerleri `@gomuk @hava @titre @cizgi @ust` satırlarıyla, `YERLER=1` `@kaldirimsiz @tasanyay @kopuk` ile döker; `DENET=0` yüzey denetimini atlar.
- `birlesme.h` (`ekCiz` ile `kenarTemiz` arasında): şehir dışındaki yol birleşmeleri. Yolların birleşimi 0,35 m ızgarada yuvarlak köşeyle kapatılır, içinden geçen kenar çizgisi silinir, ağza kesikli çizgi gelir; boşta biten kır yoluna ve sanayi yoluna dönüş cebi çizilir. `YERLER=1` her birleşmeyi `@birlesme tür x z` ile döker.
- `kenar.h`, `kenar_kayit.h`: çit, bahçe, ev, ağaç ve sokak eşyası çizilmeden önce kaydedilir; `kenarTemiz` bitmiş yol yüzeyine göre geri çeker, kırpar ya da kaldırır (tekil ev asfalttan 3 m, kaldırımdan 0,5 m).
- `ustuste.h`: `ÜST ÜSTE DENETİMİ` (yolda / kaldırımda / otoparkta yapı, çit, ağaç, eşya) ve `YOL ÖRTÜSÜ` (yolda delik, yolun üstüne çizilen çim / taş, araziye oturtulurken eksilen yüzey). `YERLER=1` yerleri `@ust… @ortulu0/1/2` ile döker.
- `giren.h` (`kenarTemiz` içinde): yapıların LOD0 üçgenlerinden 0,1 m'lik dört katlı plan kesiti çıkarılır; başka gövdeye 15 cm'den çok giren, penceresi kapanan ya da arkasında 2,5 m avlu kalmayan yapı kayar, küçülür, daha küçük modele döner; olmazsa kalkar (yola yaklaşmaz). `GİREN YAPI DENETİMİ`; `YERLER=1`: `@giren1` (giren), `@giren0` (yalnız pencere / avlu), `@girensil`, `@bina`.
- `avlu.h` (`kenarTemiz`'den sonra): blok içindeki büyük boş döşemeye bordürlü yeşil ada, ağaç ve bank. `YERLER=1`: `@avlu x z m²`.
- Önizleme oyundaki çizimi taklit eder: yakın plan katmanı, kontur, temas gölgesi, MSAA, yumuşak gölge (`oyunCiz`). `SADE=1` bunları kapatır (önce / sonra), `ESKI=1` onaylanan örneğin eski çizeri.
- Yüzey türleri `METAL`, `PLASTIK`, `BOYALI` (boyalı ahşap), `TOPRAK`, `KUMAS` (tente gibi, şeritsiz): yakında `HedefDetay.hlsl` işler, uzakta düz renktir. `KUMAS` metre cinsinden uv ister, ötekiler konumdan çizilir.
- `GOR=liste.txt`: art arda önizleme, satır başına `dosya.ppm x z uzaklık eğim yarıçap`. Önizleme oyunun C# yüzeylerini çizer (`csOturt` = `HedefSehir.AraziyeOturt`; biri değişirse öbürü de değişmeli).
- Zemine yatan her katman `araziBol`'da 6,5 mm payla bölünür. Pay yükselirse alttaki katman üsttekinin içinden çıkar (üst geçit rampasındaki toprak lekeleri buydu).

## Levhalar, çıkmaz sokaklar, bisiklet yolları, reklam panoları (u417)

- Modeller `tabela.h` (`tb_*`), yerleşim `levha.h`. Levha şablonları `b_lv_<ad>` (yalnız yakında), büyükleri `g_lv_<ad>`, aynı direkte iki levha `b_lc_<ad>`; hepsi `OR` listesinde, toplu çizilir. Kullanılmayan çeşitler `levhaSablon` > `KL` ile dosyaya girmez.
- `levhaYerlestir` şehir, `kirLevha` kır ve çevre yolu kuralları: sağda, bordürden 0,5 m, aynı yöne bakan iki levha arası 11 m, önünde ağaç ya da direk yok. Yeni kural `yolLevha(kenar, s, yön, ad, çeşit)` ile eklenir.
- Çıkmaz: `cikmazBul` tek kollu sokak uçları; ağzında levha, yer varsa dipte 6,7 m yarıçaplı dönüş cebi (`cikmazCiz`).
- Bisiklet: `bisSec` kavşaktan düz süren toplayıcı yolları zincir yapıp seçer (o yollarda sığınak ve kenar parkı yok); `bisKavsak` kavşak geçidi ve bisiklet ışığı; `bisSahil` nehir boyu yolu. Kurye yol bulmasına girmez.
- Reklam: `rekYol`, `rekKir`, `rekBina` gövdeleri koyar; `reklamYaz` yüzleri `TB_YUZ` tablosundan `hedef_reklam.bytes`'a (`RKL1`) yazar. Duvar ve çatı panosu yalnız dükkân kurulamayan (arsasız) ya da büyük özel yapılarda.
- `cevre()` sonunda ve `kir()` başında `rs` sabitlenir: sokaktaki değişiklik parkların ve kırdaki yapıların yerini oynatmaz.
- `COK="x z uzaklık eğim yarıçap;..."`: tek çalıştırmada birden çok önizleme. `YERLER=1`: `@lv`, `@cikmaz1` (cepli), `@cikmaz0`, `@sahil`, `@rek<tür>`.

## Demiryolu, tramvay, oto yıkama, sanayi (u419)

- `ulasim.h`, `fabrika.h`: modeller. `yerlesim_plan.h` (`ulPlan`, yapılardan önce): hat, tünel ağızları (`UL_TUN`, 7 m arazi ızgarasının üstünde olmalı), gar, tramvay yolu ve durakları, sanayi bölgeleri (`ULB`); yerleri `OZP` ile ayırır.
- `yerlesim_ulasim.h`: `ulCevre` (tramvay rayı, duraklar, bölge yolları), `rayArazi` (boy kesiti, yarma ve dolgu), `rayCiz` (ray, tel, tünel ağzı, hemzemin geçit), `ulTrafik` (rayla kesişen şerit düğüme bölünür: tren varken araç girmez), `ulYaz` (`hedef_ray`, `hedef_yikama`, `hedef_baca`; `bol.py` sıkıştırmadan kopyalar).
- Günlükte bakılacaklar: `tramvay denetimi` (kurp en az 22 m, binaya giren 0, binaya giren peron 0), `demiryolu kesiti` (eğim en çok %3), her `oto yıkama` satırı şeritten 1,8-12 m. Dosya denetimi: `python3 -I ray_yikama_dene.py ../../Resources/YeniSehir/hedef_ray.bytes ../../Resources/YeniSehir/hedef_yikama.bytes`.
- Demiryolu koridoru (`ulHatta`): en yakın ray ekseninden 12 m içinde ve tünel ağzında yapı, ağaç, çit, tarla olmaz; `demiryolu denetimi` satırında hepsi 0 olmalı. Çiftlik, kır evi ve tarla ayrılan yere düşerse kurulmaz.
- Sanayi bölgesi ve durak yolları `KY`'nin sonundadır (`ulYolu`): çizilir, trafik girmez.
- Önizlemede `YW=90` bakış yönünü derece olarak çevirir.

## Park denetimi, fabrika ve gar trafiği (u420)

- `parkson.h` `parkSon`: park eden bütün araçların son denetimi (araç araca 0,6 m yanal, 0,3 m uç; direğe 0,2 m). `YERLER=1`: `@parkkalkan`, `@parkcarp`.
- `direkson.h` `direkSon` (`avluCiz` ve `gorevKoy`dan sonra): levha, pano ve lambanın altındaki en üst zemin üçgeni yol asfaltıysa direk en yakın asfalt dışı yere kayar; kapı önü, ev önü parkı ve garaj yolu açık kalır. `YERLER=1`: `@direkyolda`.
- Atölye arsasının arka park gözü yalnız araç yapının yanından geçebiliyorsa ve göz boşsa çizilir; hiç göz yoksa arkası çimdir (`arkası çim atölye`).
- Yazı: `TbIri` kapsamındaki levhalar (otoyol, kavşak öncesi, şehir adı) her uzaklıkta gerçek harfle çizilir. Üreticideki bütün yazılar İngilizcedir.
- `kn_catiodasi`: düz çatıdaki merdiven / asansör odası (kapı, menfez, başlık); çıplak kutu yerine kullanılır.
- `trafik_ek.h` `ekYollar`: bölge, gar ve durak yollarının şeritleri; `seritBol` ana şeridi kavşak bağlantısına böler, `ucDonus` uçtaki dönüş. `ekCiz` köşe asfaltını ve çakıl cebi çizer. `Yl.tur` (1 sanayi, 2 gar) oyunda `Yol.tur` olur. `YERLER=1`: `@sanayiyolu`, `@ekyol`.
- Camlar: `AR_CAMY` / `AR_CAM2Y` yansıma bandı. Yeni cam rengi eklenirse `AracKiri.ParcaTuru` da bilmeli. Camın ardına insan, koltuk, direksiyon çizilmez.
- `isikson.h` `isikSon` (u422): ışık direği yapıya 0,5 m'den yakınsa kaldırım boyunca kayar (önce kavşaktan geriye), mercekleri birlikte gider. `YERLER=1`: `@isikkaydi`, `@isikyapida` (0,5 m'den yakın kalan).

## Taksi, uygulama aracı, polis (u423)

- `arac_hizmet.h`: gövde `ArO` ile, boya `ArO.ek` ile (`ar_kapla` şerit, `ar_yazi` yazı; ikisi de sacın eğrisini izler). `AR_TABELA` ve `AR_ETIKET` renkleri gece yanar (`AracKiri.ParcaTuru` 4); başka yüzeyde kullanma.
- Tablodaki yeni satırların park sıklığı 0: `arabaSec` zarı ve şehrin geri kalanı değişmez. Park yerleri: `ts_ar(..., 2)` taksi, `pkKayit` türü 52 (otomobil zarı çekip taksi koyar), 12 ambulans, 13 polis.
- `gorev.h` `gorevKoy` (parkSon'dan hemen önce): sokaktaki polis sivile döner, belediye / meydan / gar / otogar önündeki en yakın araç polis olur. `YERLER=1`: `@polis`. `hizmetYaz` üç listeyi trafik verisine ekler.
- Polis çubuğunun yeri `HZ_CAKAR`; `HedefTrafik.LambaCiz` aynı sayıyı kullanır.

## Yakın plan bina ayrıntısı (LOD0)

- `detay.h`: yuvarlak kenarlı çıta, çerçeve, tabla, silme profili (`kn_profil`: (v, y) noktaları aşağıdan yukarı), mahya, fener. `pencere.h`: `kn_pen` / `kn_kapi` / `kn_garaj` ile eski `window` / `door` / `chimney` / `skylight` yardımcılarının LOD0 hâli. LOD1 ve LOD2 `yapilar.h`'de, değişmedi.
- `kn_b` LOD0'da kutunun görünen kenarlarını kendisi yuvarlar (kısa kenarı 3,2 cm'den büyükse); `kn_cb` yuvarlak çubuktur. Koyu demir rengi `kn_tur` ile `METAL` olur, doğrama ve kapı `BOYALI`.
- Tuğla derzi, kiremit, perde ve cam yansıması geometriyle yapılmaz: `HedefDetay.hlsl` çizer. Cam saydam değildir; iç denizlikteki eşya (`kn_iceri`) için cam 20 cm geri alınır, ışığı yanan odanın içi `kn_isikli`.
- Bir pencerenin bütün camları aynı gece grubundadır (`Tri.cg`, `CamG`). `cg = -2`: dar ama eteği uzayan duvar köşesi (`etek`).
- Perde pencereye bağlıdır: `kn_camyer` camın uv'sine pencere içindeki yeri, ölçüyü ve perde türünü yazar (`Tri.cy`, yalnız LOD0; veri biçimi aynı), `HD_Cam` oradan okur. uv'si 0 olan camda perde çizilmez.
- `SADE`: arka cephede ucuz doğrama. Üst üste iki yüz arasında en az 2 cm bırak.

## Otobüs, ambulans, yumuşak gövde (u424–u425)

- `arac_otobus.h` `ob_govde`: 12 m, midibüs, körüklünün önü ve arkası. Körüklünün parçaları `otobuskoruk` grubundadır, tek başına konmaz; ölçüleri `HedefTrafik.cs` `Koruk*` sabitleriyle aynı olmalı. `OB_LED` gece yanar, `OB_CAM` içi ılık ışıklı görünür (`AracKiri.ParcaTuru` 4 ve 5).
- Yazılar: `ar_yazi` yuvarlak harf (`harf.h`, dükkân tabelalarıyla aynı takım), `ar_led` çizgi harf (yalnız plaka ve LED). Tur otobüsü `ObO.tur` ile aynı gövdeden çıkar.
- `arac_ambulans.h`: tavan çubuğu burundan `AM_CUBUK` geride ve aracın en yüksek yeri; `HedefTrafik` aynı sayıyı kullanır. Park türü 12 ambulans, 62: zar çekilir, araç konmaz.
- Yakın düzeyde yumuşaklık: `ar_kabuk` belirgin kırıkları pahlar ve normalleri birleştirir, `ar_yk` yuvarlak kenarlı kutu, `ar_bom` üst yüzeyin kabarması. Köşe tablosu `AR_V0 / AR_D0` ortaktır: yüze oturan parçalar (`ar_yuzP`) da onu okur.  Araçlarda `box` ve `frus` da `ar_yf` ile yuvarlanır (`core.h` `YUVF`, yalnız `ar_son` içinde açık); 6,5 cm'den ince çıta olduğu gibi kalır.

## Eşyalar: yumuşak hat (24.12)

- `yumusak.h` (`ys_`): yuvarlak kenarlı kutu, gövde, torna, boru, küre, kumaş; normaller birleşik. `{ Ys_Mat m(METAL); ... }` bloğunda düz yüzler o türden olur.
- `esya_yakin.h` (kutu, bank, çit, lamba, durak ...) ve `esya_mobilya.h` (bahçe, bisiklet, kapı ...): `es_` üreticileri LOD0 ve LOD1'i çizer; LOD2 `sokak.h` / `bahce.h`'deki eski sade biçim. Bitkiler henüz eski.
- `cit_cizim.h` `citKutu`: çit yerleşimi (`citler`, `bahcecit.h` `citCiz`) kutu yerine bunu çağırır; ince çekirdek çevreye, tahta / harpuşta modülleri (`b_cit_t`, `b_cit_d`) `OR` listesine girer.
- `esya_park.h`: büfe, pano, şarj, oyun parkı, moloz, anıt, fıskiye, bariyer, pergola, yol çalışması, garaj, levha sırtı, logar ve ızgara kabartması.
- Çit yamaçta: modüllerin beş eğim çeşidi var (`ES_EGIM`); `citEgim` arazi kurulduktan sonra çeşidi seçer. LOD1 üçgeni eski değerin 2 katını geçmesin.
- `SK_CEVRE`: sabit çevreye çizilen eşya (her uzaklıkta aynı mesh) orta ayrıntıda kalır.
- `e_telkulube` artık bilet otomatı çizer, `e_posta` sarı / mavi posta kutusu; adlar yerleşim bozulmasın diye aynı.

## Arsa ve yapı yerleşimi (u425)

- `arsason.h`: oyunun arsasına bağlı olmayan (`a0 < 0`) dolgu yapıları. `arsaBagla`: dükkân kaldırıma en çok 6 m, ön yüzü sokağa dönük; büyük blok düz ya da dolanan yolla (`ABG`, tur 0-3) sokağa bağlanır, bağlanamayan yapı konmaz. Yol ev bahçesinden (`BAH`) geçmez. `girisKur`: hazır arsaların otopark ağzından yola asfalt (`AGY`); ağızlar şablonun ön kenarından okunur (`agizlar`), bordür orada alçalır, önüne durak gelmez.
- `bahcecit.h`: arka bahçe sıra sıra bulunan kapalı alandır (`bahceBul`); zemin (`bahceZemin`) ve çit (`citCiz`) aynı kenarı izler, evin gerçek duvarına değer (`duvarMi`), 0,9 m'den yakın koşut çit ortaktır ve bir kez çizilir. Ön kapıların yeri şablondan gelir (`Sablon::kapi`); çit ve bitki kapının önünü kapatmaz.
- `arsadenet.h`: `evOnuSon` ev önündeki aracı duvardan ve çitten 0,4 m açar, sığmazsa kısa modele çevirir ya da kaldırır; araç yerine giren ağacı siler. `yolaBagla` yola ulaşmayan arsasız yapıya (köy ve kır evleri dahil) yaya yolu çizer.
- Günlükte `ARSA DENETİMİ` ve `BAHÇE DENETİMİ`; `YERLER=1`: `@bagsiz @ters_dukkan @taban @girissiz @evonu @kapali @acikcit @kapikapali`.
- Araç şablonu ortalıdır: `Yer` aracın orta noktasıdır (`pkIz`, `aracIz`). Bina şablonunda ise ön kenarın ortasıdır.

## Dükkân cepheleri ve yakın ayrıntı takımı (vt_)

- `vitrin.h` (`vt_*`, yalnız LOD0): kabartma tabela yazısı, tente (`vt_tente`, `vt_etek`), spot, teşhir malları (`vt_teshir`: tür `VT_FIRIN` … `VT_HIRDAVAT`), sandalye / masa, meyve sandığı, pazar tezgâhı, kemerli kapı, çatı ünitesi. Eğim ve pah araçları kendi içinde; `ys_*` için `yumusak.h`.
- Tabela yazısı: `harf2.h` (`harf2_uret.py` üretir, elle düzenlenmez): Comic Relief, Lora eğik, Gelasio düz/eğik, Poppins, Montserrat SemiBold/Bold; küçük harf, kuyruk, kern. Biçimi `vt_yt(ad)` addan seçer (resmî yapılar Montserrat Bold), dükkân vitrininde `VT_ADYT` tablosu verir. `vt_bas` yazılışı düzeltir: Montserrat büyük, ötekiler Baş Harf Büyük. `YT_ESKI` eski dar seti zorlar (tren). `harf.h` artık yalnız araç yazılarında. `dk_yaz`, `ts_yaz`, `anit_yazi`, `kn_yazi` hepsi `vt_yaz`'a gider; sığmayan yazı küçülür. Tabela çerçevesi `vt_cizgi`, zemine göre renk `vt_yaziRenk`.
- Şehirdeki bütün tabelalar İngilizcedir; yeni ad eklerken Türkçe yazma.
- `vt_fabcephe` fabrika duvarına oluk inişi, menfez, vantilatör, projektör, pano dolabı koyar; duvar açıklıklarından ve `VT_ENGEL` kutularından (rampa, numara) kaçar. `VT_ARA` 1.3 üstü "seyrek" mal demektir (pazar). `tb_arka` reklam panosunun çelik arka yüzü, `ahirKapi` ahır kapısı, `vt_kemerSove` taş kemer, `oz_balkon` dökme demir balkon.
- `ozel.h` … `garaj.h` arasında `box`, `kn_b`, `kn_cb` yakında yuvarlak kenarlı sürüme (`vt_box`, `vt_knb`, `vt_cubuk`) çevrilir; `garaj.h` sonunda kalkar. Duvar türleri (tuğla, sıva, taş), zemin ve yaprak eski hâliyle çizilir.
- `kn_vitrin`: cam arkası gerçek kutudur; dükkân türü ve adı `VT_AD`'dan, yapının tohumuyla seçilir. Tabela dışarıdan yazılıyorsa önce `VT_ZOR` türe eşitlenir.
- Işıklı vitrinde (`VTM=EMIT`) gölge renge işlenir (`vt_r` yuvarlakta yalnız eğime, `vt_rk` kutuda yüze göre).
- İş yeri camı `vt_iscam` ile hafif yeşile çalar: `HD_Cam` bu camda ev perdesi yerine salon ve yansıma çizer.
- `dk_sahanlik`: dükkân önü taş sahanlık; kapı hizasındaki basamaklar düz arsada toprağın altında kalır, yokuşta görünür.

## Bitkiler: yumuşak hat (24.12)

- `bitki.h` (`bt_`): ağaç, çalı, çalı çit, çiçek, ot, saz, sarmaşık. Her bitki üç katman: yumuşak normalli pürüzlü **iç kütle** (`bt_kutle`), yüzeyine dizilen küçük **yapraklar** (`bt_ortu`; normali yaprağın yüzünden değil hacimden gelir, ışık tacın üstünde yumuşak akar), kavisli **gövde** (`bt_govde`, `bt_boru`). `bt_` işlevleri `R()` çekmez, tohumdan türetir.
- Eski adlar (`agac_*`, `sk_tac`, `sk_kume`, `sk_yigin`, `sk_cali`, `sk_cit`, `sk_cicek`, `sk_sarmasik`, `oz_agac`, `oz_cali`, `oz_cicek`, `anit_agac`, `anit_cali`, `anit_cit`, `ts_agac`, `dk_ot`, `tree` ...) tek satırlık sarmalayıcıdır. Gövdesi `R()` çeken eskiler `bt_zar(n)` ile aynı sayıda zar atlar: şablonun geri kalanı ve yerleşim oynamaz. Yeni sarmalayıcı yazarken bunu koru.
- Türler `bt_tur` (`BT_MESE` … `BT_KURU`): siluet lob halkalarından (`Bt_Halka`) ya da hazır lob listesinden (ladin katları, kavak sütunu) gelir. Yapı şablonuna gömülü ağaç `bt_agacG` (ucuz: tek gövde hacmi + sekizgen çıkıntılar, `BT_GOMULU` yaprak).
- Yaprak yüzeyli kutu (`frus` / `box` / `kn_b` ... `LEAF`) kendiliğinden yumuşak hacme döner: `core.h` `YPRF` → `bt_kutu` → `bt_hacim` (kemer kesit, planda yuvarlak uç, hafif dalga, seyrek yaprak; tepe rengi gövdeden farklıysa çiçek). Sabit çevrede (`BT_SABIT`, `SK_CEVRE` ile birlikte açılır) orta ayrıntıda kalır.
- Çalı çit: `cit_cizim.h` `citCali` çevreye ince çekirdek, `OR` listesine `b_cit_c` modülleri koyar (2,4 ve 0,8 m; çeşit = eğim·16 + renk·8 + uç·2 + kısa). Kesit 0,8 m'de yinelenir: uç uca dikiş olmaz; baş ve son modülün ucu yuvarlak kapalıdır. Eğim `citCaliEgim` (`BT_CITEG`).
- LOD: LOD1'de en iri altı lob yuvarlak (80 üçgen), ötekiler sekizgen kesitli (`BT_DIL`); lob başına tek ton ve hacimden normal (`lobTon`), üstünde ~110 iri açık yaprak (`lod1Yaprak`): yakındaki benekli görünümü tutar, "kaya yığını" gibi durmaz. Sokak ağacı LOD1 ~460-820 üçgen. LOD2 tek hacim. Oyunda ağaç, kendi boyu ekranın 0,13'ünü (1080 satırda ~140 piksel) geçince LOD0 olur (`HedefOrman.AgacYakin`). `bt_esle` düşük ayrıntının yaprak rengini LOD0'ın alanla tartılı ortalamasına çeker (`UYARI ... renk farkı`).
- Veri: yaprak köşeleri 2 cm ızgarada, renk ve normal basamaklı (rastgele yaprak verisi kötü sıkışır). Yakın veriyi büyüten ayarlar: `Bt_Ortu::azami` (sokak ağacı 820 yaprak), `BT_GOMULU`, `bt_kutu` içindeki metre başına yaprak, `bt_citmodul` `azami`.
- Renk: türlerin yeşilleri ilkbahara göre ayrı ayrı seçildi (`bt_tur`); yapı şablonlarının ortak zeytin yeşili (`GRN`) bitkide `bt_canli` ile canlı yeşile çekilir.
- Çiçek: `bt_tacyaprak` (yuvarlak uçlu, çanak), `bt_cicekbasi`, `bt_tarh` (öbek öbek: alçak yeşil tümsek + kısa saplı çiçekler), `bt_ciceklik` (pencere çiçekliği). Geniş yaprak `bt_genisyaprak`, ot / sap `bt_serit`.
- `HedefDetay.hlsl` yaprak dokusu: hücre 17 cm, ikinci kat 37° dönük (küçük yapraklı taçta örgü gibi yinelenmiyordu).

## Ağaç tacı, boş çim, tarla kenarı (24.12)

- `tac.h` (`main`: `evOnuSon` → `dogaDolgu` → `tacSon`). `tacSon`: ağacın uzaklığı gövdeye değil **taç yarıçapına** göre (`kTac` × ölçek): tacı yapıya giren, asfaltın üstüne 1,45 m'den çok sarkan, raya 2,5 m'den yakın gelen ağaç küçülür; %75'ten çok küçülmesi gerekiyorsa dar taçlı türe (kavak, huş, fidan) döner, o da sığmazsa kalkar; gövdesi çitin üstündeyse 1,6 m yana çekilir. Günlükte `TAÇ DENETİMİ: ... önce → sonra`.
- Asfalt için iki ızgara var: `kAsf` yalnız yol alanı, `kSert` (`sertKur`, `evOnuSon`'un başında) çizilen bütün asfalt: otopark, giriş ve araç yolu, dönüş cebi, hazır arsanın otoparkı. Taç kaldırımlı yola en çok 1,45 m, araç yoluna 0,45 m, kaldırımsız kır yoluna 0,25 m sarkar; fazlası önce 6 m'ye kadar geri çekilir. Dar kır yolunun sıra ağaçları 26 m arayla, şaşırtmalı (`kir()`).
- `kKuleKir` (`kenar.h`): türbin yapıya, otoparka, otoyola ve raya 60 m'den (değirmen 30 m) yakınsa açık kıra taşınır, yer yoksa kalkar. Günlükte `KULE DENETİMİ`; `YERLER=1`: `@kule`.
- `dogaDolgu`: sabit çevre 2 m ızgaraya dökülür (tarla, dik şey, eşya, çim dışı zemin). 13 m yarıçapı tamamen boş 30 m gözlerine koru öbeği, çalı ve kır çiçekli çayır tutamı konur (hepsi `OR` listesinde: kopyalı çizim, uzakta çizilmez); bazı açıklıklar çayır kalır. Tarlanın çitsiz kenarına ot / çalı bordürü. Günlükte `DOĞA DOLGUSU`.
- Sarkan sürgünler (söğüt, huş) LOD1'de iki ucu dar yumuşak şerit, LOD2'de yok (sivri levhalara kırılıyordu).
- Çim (`HS_CIM`, `HedefToon.hlsl` + `HedefDetay.hlsl`): leke deseninin kontrastı yarıya indi, ölçeği iki katına çıktı, ton taze yeşile çekildi.

## Tarla, rıhtım dikişi, tünel çatısı, kır çiti (25.12)

- `TARLA DENETİMİ` (`main`, `araziBol`dan sonra): ekilen çokgen alanı ile çizilen tarla alanının farkı, m²; 0 olmalı (yuvarlama ±1). `araziBol`daki `kes` ile `csKes` / oyundaki `Kes` aynı kuralı izler: çizginin kıl payı dışındaki köşe de alınır.
- `kopru.h` `kenarSinir`: şehir nehri çokgeninin yalnız ortası kır kolunun içinde kalan kenarı dikiştir (duvar yok); uçtaki öbür kenarlar gerçek kıyıdır.
- `ulM` ile kurulan yüzeyde `quad` normali araziye GÖRE bulur; eğimli zeminin üstünde ışık yanlış olur. Çim yüzlerde normal ayrıca verilir (`cimYuz`).
- `KIR ÇİTİ DENETİMİ` (`kCitler`): tarla boyunda durmayan duvar / ahşap çit iki ucundan bağlanmıyorsa kalkar; boşta duran 0 olmalı. `YERLER=1`: `@bostacit`. Ekilmemiş arsanın sınırı varsa bütün kenarları kapanır (`kir` > `inceCit`).
