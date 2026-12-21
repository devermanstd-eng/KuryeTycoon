using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// u377 DENEME (Erman: "orijinal halini yedekte tutarak kayıtlı oyunlarda açıklama bezini Kayıtlı oyunlar'ın altına
    /// dikdörtgen şekilde ekle, nasıl duracak merak ettim; kalitesinden ödün verme, sadece yer ve şekli değişecek"):
    /// açıklama yazısı ("Bir kaydı yükle ya da…") panonun üstündeki uzun dalgalı bez afiş (UiKayitlarAfis.cs) yerine, başlığın
    /// kazındığı ANAHTAR ASKILIĞININ ALTINA asılı düz kenarlı DİKDÖRTGEN bez panoya yazılır. Tek anahtar:
    /// <see cref="KysAfisBaslikAlti"/> (UiKayitlarSahne.cs; false → bu dosya hiçbir şey kurmaz: toon'da eski dalgalı afiş eski
    /// yerinde, klasikte açıklama üst satırda, birebir eskisi gibi). Eski kod silinmedi.
    ///
    /// YER (hepsi yerlesim.json'dan, tasarım pikselinde: 1920'lik sahne; sabit ekran pikseli yok):
    ///  • Yatay: askılık tahtasının ortasına ortalı, hedef en <see cref="KbzEn"/>. Solda sahnenin kenarı, sağda panonun
    ///    kenarındaki kâğıtlar (canli > notlar: fişler) ve klips panolar sınırdır; pano onlara <see cref="KbzKenarPay"/>
    ///    kadar yaklaşır, üstlerine binmez. Tahta kenara yakınsa (klasik render: askılık kadrajın solunda) pano sağa doğru
    ///    uzar (ortalı kalamaz ama eni korunur).
    ///  • Dikey: anahtar takımlarının görünen ucunun ve (toon) orta kancadaki "Ana menü" etiketinin HEMEN ALTI + küçük boşluk.
    ///    Etiket sahneyle ölçeklenmez (sabit panel pikseli): küçük pencerede göreli olarak uzar, bu yüzden yer her ölçekte
    ///    yeniden hesaplanır (KysOlcekle → KysBezYerles). Alt sınır: ışık anahtarının üstü (örtülmez).
    ///  • Asılma: tahtanın iki VİDASINA birer iple (ip vidaya ilmekli, bezin üst köşelerindeki kuşgözüne düğümlü). İpler
    ///    anahtarların dışından iner; vida yerleri askılığın dosyadaki ölçüsünden (tahtanın ucu ile yazı alanının arası).
    ///
    /// ÇİZİM: Resources/UI/ArayuzToon/bez_pano.png (Tools/kayitlar_bez_pano.py: bez_afis.png'nin kumaşından türetilir; aynı
    /// keten, dokuma, kenar bandı, kuşgözü, lavanta toon gölge; 2× çözünürlük). Afişteki gibi düz arka plan değil ızgara AĞ:
    ///  • 9 dilim: köşeler (gölge payı + bant + kuşgözü) olduğu gibi, orta gerilir (pano her dilde yazıya göre boylanır).
    ///  • Dikişler resimde yok: ağa tek tek dörtgen olarak eklenir (dosyanın altındaki dikiş parçası): pano hangi boyda
    ///    olursa olsun dikiş aralığı ve boyu aynı kalır.
    ///  • Esinti: afişteki aynı esinti şiddeti (bazen durgun, bazen sert), ama küçük: pano iplerinde hafifçe sağa sola
    ///    salınır, çok az döner, alt kenara doğru büyüyen ince bir dalga geçer (en çok ~2 px): kenarlar düz, şekil dikdörtgen
    ///    okunur. Dalganın eğimine göre nokta rengi koyulaşır (kıvrım gölgesi). İplerin üst ucu vidada sabit, alt ucu kuşgözüyle
    ///    birlikte oynar; yazı kumaşın ortasıyla birlikte kayar (basılı gibi).
    ///  • Işık: kazınmış başlıkla aynı kapta (toon: filtresiz tasarım kabı, klasik: alt kap): ışık anahtarının karanlık
    ///    örtüsü (klasikte günün tonu ve lamba ışığı da) üstünden geçer; sahneyle birlikte ölçeklenir.
    ///
    /// YAZI: gerçek yazı tipiyle ölçülür (SigOlc / SigSatir, UiRozetToonArayuz.cs). Önce rahat boy
    /// (<see cref="KbzYaziEnCok"/> → <see cref="KbzYaziRahat"/>) ve altındaki sigorta kutusunun yalnız boş üst bandına inen
    /// pano (uyarı levhası örtülmez); sığmıyorsa <see cref="KbzTercihBoy"/>'a kadar; uzun dillerde yazı
    /// <see cref="KbzYaziEnAz"/>'a kadar küçülür, o da yetmezse pano ışık anahtarının üstüne kadar uzar. Hiçbiri sığmıyorsa,
    /// pano ekranın dışında kalıyorsa (dar pencerede sahnenin solu kırpılır) ya da yazı ekranda okunmayacak kadar
    /// küçülüyorsa pano gizlenir ve ESKİ açıklama geri gelir (toon: dalgalı afiş; klasik: üst satır): açıklamasız kalmaz.
    ///
    /// u378 (Erman: "Bağlı olmasına gerek yok, anahtarlığı daha da yukarı al, altına afişi duvara yapıştır"): bez artık iple
    /// ASILI DEĞİL, askılığın hemen altında duvara YAPIŞTIRILMIŞ (<see cref="KysBezTutturma"/> = KoseBant; Ipli → yukarıda
    /// anlatılan u377 ipli hâl, birebir). Yapışık hâlde yukarıdakilerden farklı olan:
    ///  • İp, ilmek, düğüm yok; kuşgözü yok (doku: bez_pano_duz.png, aynı kumaş; gölgesi bezin dibinde: duvara oturmuş).
    ///  • Dört köşede köşeyi çapraz kesen birer kâğıt bant parçası (ödül duvarındaki notların bandı: OdulArayuz/bant_toon.png,
    ///    klasikte bant.png; her biri biraz farklı açıda, elle yapıştırılmış gibi). Bant dokusu yoksa bantsız çizilir.
    ///  • Esinti yok: bez ve yazı sabit (her karede yeniden çizilmez). Dikişler, 9 dilim, yazı sığdırma, ışık / gece kararması aynı.
    ///  • Yatay: duvara yapışık olduğu için sağındaki DİK BORUNUN önüne geçemez: sağ sınır borunun sol kenarı (boru ışık
    ///    anahtarının ekseninde: canli > isikAnahtari'nın ortası; payı <see cref="KbzBoruPay"/>). Askılığa ortalanır, sığmazsa sola
    ///    kayar; hedef en <see cref="KbzEnYapisik"/> (klasikte askılık kadrajın solunda, boruya kadar ~160 px: pano dar ve boylu).
    ///  • Dikey: anahtarların / "Ana menü" etiketinin altı + <see cref="KbzUstBoslukYapisik"/>; alt sınır önce SİGORTA KUTUSUNUN
    ///    üstü (<see cref="KbzSigortaPay"/> boşlukla; yazı gerekirse en küçük boya iner), ancak o da yetmezse kutunun önüne taşar.
    ///    Askılık u378'de yukarı alındı (Tools/Blender/kayitlar_sahne.py > KYS_ASKI_YUKARI: toon 8 cm, klasik 5 cm): yeni
    ///    üretimde arada ~88 px (toon) / ~114 px (klasik) yer var. Yerler yine yerlesim.json'dan: sahne yeniden üretilince
    ///    kendiliğinden oturur (eski üretimle de çalışır: yer dar olduğu için bez u377'deki gibi kutunun üst bandına iner).
    ///
    /// u379 (Erman: "Tek bantla arkasından duvara yapıştırılmış gibi olsun. Bantlar görünmesin, o yüzden bez sürekli sallanır
    /// hâlde olsun. Köşelerinden bantlı olmasın."): VARSAYILAN hâl <see cref="KysBezTutturma"/> = ArkadanBant. Yer, en, boy,
    /// yazı sığdırma, boru / sigorta kutusu sınırları ve ışık u378 ile AYNI (aynı kod yolu); farklı olan:
    ///  • Köşe bandı, ip, kuşgözü yok: hiçbir tutturma görünmez. Bez üst kenarının ORTASINDAN arkasındaki tek bantla tutulur:
    ///    o nokta sabit, geri kalanı serbest.
    ///  • Sürekli, sakin salınım (KysBezSerbest; u377'nin ağı ve zamanlayıcısı): tutturma noktası çevresinde küçük sarkaç
    ///    dönüşü (en çok ~0,95°; uzak uçlar biraz gecikir: kumaş katı levha gibi dönmez), noktadan uzaklaştıkça büyüyen ince
    ///    dalga (üst kenarın ortası neredeyse sabit, üst köşeler hafif, alt köşeler en çok oynar). Hiçbir nokta
    ///    <see cref="KbzSalPay"/> pikselden fazla kaymaz: sınırlara (boru, sigorta kutusu, etiket) bırakılan boşluklar bundan
    ///    büyük (köşe bandının bezden taşan ~6 px'lik ucu kalktığı için boruya pay aynı kaldı). Ekrana sığma sınaması bu payı sayar.
    ///  • Gölge bezin resminde değil, AYRI AĞ (doku: bez_pano_serbest.png, altındaki beyaz siluet; toon lavanta, klasik nötr
    ///    koyu): bez duvardan kalktıkça (KysBezSerbest > kalk) gölge sağa aşağı kayar ve çok az solar; tutturma noktasında
    ///    bezin dibinde, serbest köşelerde daha açıkta. Kıvrım gölgesi dalganın eğiminden (dönüş ton değiştirmez).
    ///  • Yazı kumaşla birlikte kayar VE döner (bezin ortasının kayması ve dönüşü). Dikişler merkezleriyle taşınır.
    ///
    /// u380 (Erman: "Çok düz durdu gözüme, daha gerçekçi bir bez olması lazım."): VARSAYILAN görünüm GERÇEKÇİ BEZ
    /// (<see cref="KysBezGercekci"/> = true; false → yukarıdaki u379 görünümü, birebir). Yalnız ArkadanBant hâlinde; yer, en,
    /// boy, yazı sığdırma, sınırlar ve salınım formülü (KysBezSerbest) u379 ile AYNI. Farklı olan çizim (dosyanın sonundaki
    /// "gerçekçi bez" bölümü; doku ArayuzToon/bez_kumas_toon.png / bez_kumas_klasik.png, üretici Tools/kayitlar_bez_kumas.py):
    ///  • Kumaş: kenar bandı ve dikiş yok; elle kesilmiş, kenarları saçaklı ham kanvas. Görünür bezayağı dokuma, kalın
    ///    iplikler, lekeler, sağ altta kıvrılmış köşe. Doku GERİLMEZ: bez en büyük boydaki yapraktan kesilir (dört köşeye
    ///    dayalı dört kopya ortada birbirine karışır; desen 4 px'te bir yinelendiği için çizimde en / boy 4'ün katına yuvarlanır).
    ///  • Biçim (KysBezDuragan): tek noktadan tutulduğu için üst kenar ortadan iki yana sarkar (köşeler birkaç px düşer ve
    ///    biraz içe çekilir), alt köşeler hafif kalkık, alt kenar hafif dalgalı, yanlar ortada azıcık içe. Hepsi İÇE doğru:
    ///    bez u379'un dikdörtgeninin dışına çıkmaz (saçak uçları ~2 px), sınır payları aynı kalır.
    ///  • Işık: kırışıkların gölgesi (tutturma noktasından inen çapraz gergi kırışıkları, sarkan köşeler, buruşukluk) ayrı
    ///    bir katman olarak YAZININ ÜSTÜNE çizilir (kbzIsik): kırışıkta yazı da kararır. Salınırken kırışıklar azıcık kayar
    ///    ve derinleşir; dalganın gölgesi de bu katmanda. Aynı katmanda "baskı yenmesi": kumaş rengi benekler yazıyı iplik
    ///    tepelerinde hafifçe yer (basılmış / dokumaya sinmiş mürekkep).
    ///  • Gölge: sahnenin ışığına göre SOLA AŞAĞI (lamba sağ üstte; u379'da sağa aşağıydı), iki kat (dipte keskin + kalktıkça
    ///    uzaklaşan yumuşak); biçimi bezi izler (sarkık üst kenar, kıvrık köşe, saçak).
    ///  • Hareket: aynı salınım; ek olarak alt kenar biraz daha geç gelir (<see cref="KbgAltGecikme"/>).
    ///
    /// u388 (Erman: "Bunun üstünde yazanları örgü gibi yazmak istiyorum, fontla yazınca kötü duruyor, yapay duruyor."):
    /// yazı artık yazı tipiyle çizilen Label değil, kumaşa İPLİKLE İŞLENMİŞ NAKIŞ (<see cref="KysBezNakis"/> = true; false →
    /// yukarıdaki Label yazısı, birebir). Dosyanın sonundaki "nakış yazı" bölümü; resimler ArayuzToon/BezNakis/
    /// nakis_&lt;stil&gt;_&lt;dil&gt;.png + dizin nakis.txt, üretici Tools/kayitlar_bez_nakis.py (sap işi / iğne ardı: harfin orta
    /// çizgisi boyunca uç uca bükümlü iplik dikişleri, noktalar düğüm; her dil × iki stil için önceden üretilir, satır
    /// kırılımı arayüzdeki sığdırmayla aynı kuralla).
    ///  • Bezin boyu yazıdan değil RESİMDEN türetilir (dizindeki yazı bloğu boyu + iç boşluk); resim bezin enine sığmıyorsa
    ///    <see cref="KbnEnAzOlcek"/>'e kadar küçültülür.
    ///  • Resim düz bir öğe değil ızgara AĞ: her noktası kumaşın o noktasıyla birlikte kayar (durgun sarkma + salınım; Label
    ///    yalnız bezin ortasıyla kayıp dönüyordu). Işık katmanının (kırışık ve dalga gölgesi) ALTINDA: gölge ipliğin de
    ///    üstünden geçer; gece kararması aynı kaptan. "Baskı yenmesi" nakışta çizilmez (iplik kumaşın üstünde durur).
    ///  • Eski yazıya (Label) düşer: anahtar kapalıysa; o stil / dil için resim ya da dizin satırı yoksa; dizindeki metin özeti
    ///    ekrandaki metinle uyuşmuyorsa (çeviri değişmiş, resim eski); resim beze sığmıyorsa. Label hep kurulu (gizli) durur.
    /// </summary>
    public partial class GameUI
    {
        // ---- doku düzeni (Tools/kayitlar_bez_pano.py ile aynı; tasarım pikseli = doku pikseli / 2)
        const float KbzDokuG = 640f, KbzDokuY = 224f, KbzDokuPanoY = 200f;
        /// <summary>Bezin çevresindeki gölge payı ve 9 dilimin köşe boyu (pay dahil).</summary>
        const float KbzPay = 10f, KbzKose = 32f;
        /// <summary>Kuşgözünün merkezi (bezin köşesinden) ve dikiş çizgisinin kenardan uzaklığı.</summary>
        const float KbzKusgozuX = 8.8f, KbzKusgozuY = 8.4f, KbzDikisIc = 5.2f;
        /// <summary>Dikiş parçasının dokudaki yeri (doku px) ve çizildiği boy (tasarım px), dikiş aralığı, kuşgözünden uzaklık.</summary>
        const float KbzDikisU0 = 8f, KbzDikisV0 = 208f, KbzDikisUG = 16f, KbzDikisVY = 8f, KbzDikisG = 8f, KbzDikisY = 4f, KbzDikisAralik = 6.8f, KbzDikisBas = 16f;
        const int KbzNx = 16, KbzNy = 4;   // ortadaki (gerilen) bölümün ızgarası
        /// <summary>u379 bez_pano_serbest.png: gölge siluetinin dokudaki başlangıç satırı (doku px; pano ile aynı düzen, 640 × 200).</summary>
        const float KbzGolgeV0 = 224f;

        // ---- yerleşim (tasarım px)
        /// <summary>Panonun hedef eni ve en azı (bundan dar yer kalıyorsa pano kurulmaz: eski açıklama).</summary>
        const float KbzEn = 320f, KbzEnAzEn = 150f;
        /// <summary>Kâğıtlara / panolara / ışık anahtarına bırakılan pay, sahnenin sol kenarına pay, anahtarların altındaki boşluk.</summary>
        const float KbzKenarPay = 10f, KbzSolPay = 6f, KbzUstBosluk = 7f;
        /// <summary>Anahtar katmanının (gölge payıyla kesilen dikdörtgen) görünen kısmı: anahtarın ucu dikdörtgenin ~%76'sında biter.</summary>
        const float KbzAnahtarGorunen = 0.80f;
        /// <summary>Panonun en az / tercih edilen / en çok boyu; yazının kenarlara iç boşluğu.</summary>
        const float KbzEnAzBoy = 44f, KbzTercihBoy = 80f, KbzEnCokBoy = 132f, KbzIcX = 19f, KbzIcY = 8.5f;
        /// <summary>Pano sigorta kutusunun önüne sarkıyorsa tercihen yalnız kutunun boş ÜST BANDINA kadar iner (kutunun boyunun
        /// bu oranı: uyarı levhası örtülmez). Yazı rahat boyda oraya sığmıyorsa pano tercih edilen boya kadar uzar.</summary>
        const float KbzSigortaBant = 0.16f;
        /// <summary>Yazı boyu: en çok, rahat alt sınır (pano tercih edilen boyu aşmadan), en az; ekranda (panel px) okunur alt sınır.</summary>
        const float KbzYaziEnCok = 12.5f, KbzYaziRahat = 10.5f, KbzYaziEnAz = 8.5f, KbzYaziEnAzEkran = 6.5f;
        /// <summary>Sığdırmada her fazladan satırın puan çarpanı (yazı boyu × bu^(satır - 1)): az satır, biraz küçük yazıya yeğlenir.</summary>
        const float KbzSatirCezasi = 0.93f;
        /// <summary>Toon: askıdaki "Ana menü" etiketinin dosyada ölçülemediği ilk karedeki boyu ve halkasının kancadan payı (KayitlarToon.uss > .kys-asili).</summary>
        const float KbzEtiketBoy = 118f, KbzEtiketHalka = 7.5f;

        // ---- u378: duvara yapıştırılmış hâl (KysBezTutturma = KoseBant; yerleşim sabitleri ArkadanBant'ta da geçerli)
        /// <summary>Hedef en, en az en, sahnenin sol kenarına pay (bant ucu da sahnede kalsın), anahtarların / etiketin altındaki boşluk.</summary>
        const float KbzEnYapisik = 256f, KbzEnAzEnYapisik = 130f, KbzSolPayYapisik = 9f, KbzUstBoslukYapisik = 8f;
        /// <summary>Sağ sınır: dik borunun ekseninden (ışık anahtarının ortası) sola, ışık anahtarının eninin bu oranı kadar
        /// (anahtar 8 cm: 0,30 → 2,4 cm; boru yarıçapı 0,9 cm + toon konturu + bandın bezden taşan ucu ~6 px + boşluk).</summary>
        const float KbzBoruPay = 0.30f;
        /// <summary>Bezin altı ile sigorta kutusunun üstü (damlalığı kapağın ~3 px üstünde) arasındaki boşluk.</summary>
        const float KbzSigortaPay = 8f;
        /// <summary>Dar panoda (klasik) yazının yan iç boşluğu: en bu değerin altındaysa KbzIcX yerine KbzIcXDar.</summary>
        const float KbzDarEn = 200f, KbzIcXDar = 13f;
        /// <summary>Köşe bantları: çizildiği boy (doku 132 × 44; görünen bant ~27 × 8 px), merkezinin bezin köşesinden içeri payı
        /// (köşegen boyunca: bezin sivri ucu bandın dışında azıcık görünür) ve dört köşenin açısı (derece, saat yönü; sol üst,
        /// sağ üst, sol alt, sağ alt: köşeyi çapraz keser, hepsi biraz farklı).</summary>
        const float KbzBantG = 30f, KbzBantY = 10f, KbzBantIc = 3.6f;
        static readonly float[] KbzBantAci = { -42f, 47f, 44f, -49f };

        // ---- u379: arkadan tek bantla tutturulmuş, salınan hâl (KysBezTutturma = ArkadanBant)
        /// <summary>Hiçbir noktanın kayması bu kadar pikseli (tasarım px) geçmez: sınır payları buna göre (bkz. sınıf açıklaması).</summary>
        const float KbzSalPay = 3f;
        /// <summary>Sarkaç dönüşü: ana genlik (radyan; ikinci bileşen bunun 0,38'i; esinti en sertken toplam ~0,0165 rad ≈ 0,95°),
        /// açısal hızı (rad/sn: periyot ~4,8 sn; ikinci bileşen 1,83 katı) ve en uzak ucun gecikmesi (sn).</summary>
        const float KbzSalDon = 0.0105f, KbzSalHiz = 1.30f, KbzSalGecikme = 0.30f;
        /// <summary>Kumaş dalgasının düşey genliği (px, en uzak uçta, esinti 1 iken) ve yatay kıpırtısı.</summary>
        const float KbzSalDalga = 0.9f, KbzSalYatay = 0.35f;
        /// <summary>Duvardan kalkma (px, en uzak uçta ortalama; nefes gibi ±%55 değişir) ve dalganın kalkmaya katkısı.</summary>
        const float KbzSalKalk = 2.6f, KbzSalKalkDalga = 0.8f;
        /// <summary>Gölge: bez duvara değerken kayması (x, y), kalkmanın her pikseli için ek kayma (x, y), saydamlığı (toon /
        /// klasik) ve kalkmanın her pikselinde solma oranı.</summary>
        const float KbzGolgeX0 = 1.0f, KbzGolgeY0 = 1.5f, KbzGolgeKalkX = 0.42f, KbzGolgeKalkY = 0.62f;
        const float KbzGolgeAlfaToon = 0.37f, KbzGolgeAlfaKlasik = 0.30f, KbzGolgeSolma = 0.035f;
        /// <summary>Kıvrım gölgesi: ışığa sırtını dönen (sağa bakan) yüz ve ışığa bakan yüz için dalga eğiminin ton çarpanı.</summary>
        const float KbzSalTonKoyu = 2.6f, KbzSalTonAcik = 0.9f;

        static bool KbzIpli => KysBezTutturma == KysBezTut.Ipli;
        static bool KbzKoseBant => KysBezTutturma == KysBezTut.KoseBant;
        static bool KbzSerbest => KysBezTutturma == KysBezTut.ArkadanBant;

        VisualElement kbzKok, kbzKutu, kbzKumas, kbzIpler, kbzEski, kbzEtiket, kbzIsik;
        /// <summary>u380: gerçekçi bez çiziliyor (KysBezGercekci açık, hâl ArkadanBant ve doku var).</summary>
        bool kbzGercek;
        readonly VisualElement[] kbzBant = new VisualElement[4];   // u378: köşe bantları (sol üst, sağ üst, sol alt, sağ alt)
        float kbzIcX = KbzIcX;   // yazının yan iç boşluğu (dar panoda küçülür)
        Label kbzYazi;
        Texture2D kbzDoku;
        /// <summary>Askılık tahtası ve iki vidası (tasarım px).</summary>
        float kbzTahtaX0, kbzTahtaX1, kbzTahtaAlt, kbzKancaY;
        Vector2 kbzVidaSol, kbzVidaSag;
        /// <summary>Panonun yeri (tasarım px): sol, üst, en, boy ve boyun üst sınırı.</summary>
        float kbzX, kbzY, kbzG, kbzH, kbzEnCokH, kbzTercihH;
        float kbzYaziBoy, kbzFaz, kbzT, kbzYaziDon;
        bool kbzGolgeVar;   // u379: dokuda gölge silueti var (bez_pano_serbest.png): gölge ayrı ağ
        Vertex[] kbzGNokta;
        ushort[] kbzGDizin;
        float kbzTuvalX, kbzTuvalY;
        bool kbzSigdi, kbzGorunur;
        string kbzSigAnahtar, kbzKararAnahtar;
        Vector2 kbzYaziKay, kbzIpSolKay, kbzIpSagKay;
        Vertex[] kbzNokta;
        ushort[] kbzDizin;

        // ---- u388: nakış yazı (KysBezNakis; dosyanın sonundaki bölüm)
        /// <summary>Resim küçültülebildiği en küçük oran (bundan dar bezde dikişler seçilmez: eski yazı) ve ağın ızgarası (hücre).</summary>
        const float KbnEnAzOlcek = 0.86f;
        const int KbnNx = 20, KbnNy = 6;
        VisualElement kbzNakis;
        Texture2D kbnDoku;
        /// <summary>Dizinden (tasarım px): resmin eni / boyu (çevresindeki payla), yazı bloğunun eni / boyu, harf boyu.</summary>
        float kbnEn, kbnBoy, kbnBlokEn, kbnBlokBoy, kbnYaziBoy;
        /// <summary>Nakış şu an gösteriliyor (resim var ve beze sığdı) ve çizildiği oran (1: dosyadaki boy).</summary>
        bool kbnAktif;
        float kbnOlcek = 1f;
        Vertex[] kbnNokta;
        ushort[] kbnDizin;

        /// <summary>
        /// KysEkranKur'dan, üst satır ve kazıma başlık kurulduktan sonra. eski: açıklamanın bugünkü öğesi (toon: dalgalı afişin
        /// içindeki yazı; klasik: üst satırdaki yazı); pano görünürken gizlenir. etiket: toon'da orta kancaya asılı "Ana menü"
        /// etiketi (pano onun altına iner). Anahtar kapalıysa, yerleşimde kanca yoksa, doku yoksa ya da yer dar ise hiçbir şey
        /// yapmaz: eski açıklama kalır.
        /// </summary>
        void KysBezKur(Label eski, VisualElement etiket)
        {
            KysBezSifirla();
            if (!KysAfisBaslikAlti || !kysAktif || eski == null || string.IsNullOrEmpty(eski.text)) return;
            var kap = kyzNotKap ?? kyzKap;   // kazınmış başlıkla aynı kap (toon: filtresiz tasarım kabı; klasik: alt kaptaki)
            var y = kycYer;
            var a = y != null ? y.anahtarlar : null;
            if (kap == null || a == null || a.Length < 2 || a[0] == null || a[a.Length - 1] == null) return;
            // u379: serbest hâlde gölgesi ayrı doku (yoksa u378'inki: gölgesi resimde, kıpırdamaz); u378: yapışık hâlde kuşgözsüz
            // doku (yoksa kuşgözlüsü: yine çizilir, yalnız köşelerde kuşgözü görünür)
            // u380: gerçekçi bez (yalnız serbest hâlde; dokusu yoksa u379 görünümü)
            Texture2D doku = null;
            bool gercek = false;
            if (KbzSerbest && KysBezGercekci)
            {
                doku = Resources.Load<Texture2D>(kysToon ? "UI/ArayuzToon/bez_kumas_toon" : "UI/ArayuzToon/bez_kumas_klasik");
                if (doku == null) doku = Resources.Load<Texture2D>(kysToon ? "UI/ArayuzToon/bez_kumas_klasik" : "UI/ArayuzToon/bez_kumas_toon");
                gercek = doku != null;
            }
            if (doku == null && KbzSerbest) doku = Resources.Load<Texture2D>("UI/ArayuzToon/bez_pano_serbest");
            bool golgeVar = !gercek && doku != null && doku.height >= KbzGolgeV0 + KbzDokuPanoY - 0.5f;
            if (doku == null && !KbzIpli) doku = Resources.Load<Texture2D>("UI/ArayuzToon/bez_pano_duz");
            if (doku == null) doku = Resources.Load<Texture2D>("UI/ArayuzToon/bez_pano");
            if (doku == null) return;   // doku üretilmemiş (Tools/kayitlar_bez_pano.py): eski açıklama

            // askılık tahtası ve vidaları: dosyadan (u374 üretimi); yoksa kanca aralığından (UiKayitlarKazima.cs'teki oranlar)
            float tg = KyzTasarimG, ty = KyzTasarimY;
            ScKesit ilk = a[0], son = a[a.Length - 1];
            float d = (son.px - ilk.px) * tg / (a.Length - 1);
            if (float.IsNaN(d) || d < 8f) return;
            kbzKancaY = (ilk.py + son.py) * 0.5f * ty;
            float tx0 = ilk.px * tg - KysKazimaTahtaSol * d, tx1 = son.px * tg + 0.61f * d;
            float tUst = kbzKancaY - 0.88f * d, tAlt = kbzKancaY + 0.06f * d;
            float yx0 = ilk.px * tg - KysKazimaSol * d, yx1 = son.px * tg + KysKazimaSag * d;
            var ask = y.askilik;
            if (ask != null && ask.Gecerli)
            {
                tx0 = ask.x0 * tg; tx1 = ask.x1 * tg; tUst = ask.y0 * ty; tAlt = ask.y1 * ty;
                yx0 = ask.yx0 * tg; yx1 = ask.yx1 * tg;
            }
            kbzTahtaX0 = tx0; kbzTahtaX1 = tx1; kbzTahtaAlt = tAlt;
            // vidalar: tahtanın ucu ile yazı alanının arasında (yazı alanına yakın), tahtanın boyunun %40'ında (iki render'da ölçüldü)
            float vy = Mathf.Lerp(tUst, tAlt, 0.40f);
            kbzVidaSol = new Vector2(Mathf.Lerp(tx0, yx0, 0.62f), vy);
            kbzVidaSag = new Vector2(Mathf.Lerp(tx1, yx1, 0.62f), vy);

            kbzDoku = doku;
            kbzGercek = gercek;
            kbzGolgeVar = golgeVar;
            kbzEtiket = kysToon ? etiket : null;
            // toon: afiş kurulduysa yazı "kys-afis" kabının içinde (UiKayitlarAfis.cs): gizlenen o kap; klasik: yazının kendisi
            kbzEski = eski.parent != null && eski.parent.name == "kys-afis" ? eski.parent : eski;
            kbzFaz = Random.Range(0f, 50f);
            kbzT = Time.realtimeSinceStartup;

            kbzKok = U.Gecirgen(kap, "kyz-katman");
            kbzKutu = U.Gecirgen(kbzKok, "kys-bez-kutu");
            kbzKumas = U.Gecirgen(kbzKutu, "kys-bez-katman");
            kbzYazi = U.Yazi(kbzKutu, eski.text, "kyz-yazi", "kys-bez-yazi");
            kbzYazi.style.fontSize = 12f;
            kbzYazi.style.left = KbzIcX; kbzYazi.style.right = KbzIcX;
            kbzYazi.style.top = KbzIcY - 1f; kbzYazi.style.bottom = KbzIcY + 1f;   // kumaşın gölgesi altta: yazı gözle ortada dursun
            if (kysToon) AmToonYaziUygula(kbzKutu);   // el yazısı (Comic Relief; dil kendi yazı tipini istiyorsa dokunmaz)
            // u388: nakış yazı (resmi varsa): yazının üstünde, ışık katmanının altında; Label yedek olarak kurulu kalır
            if (KysBezNakis && KysBezNakisYukle(eski.text))
            {
                kbzNakis = U.Gecirgen(kbzKutu, "kys-bez-katman");
                kbzNakis.generateVisualContent += KysBezNakisCiz;
            }
            if (kbzGercek)
            {
                // u380: mürekkep (kumaşa basılmış: tam örtmez); kırışık gölgesi ve baskı yenmesi yazının ÜSTÜNDEKİ katmanda
                kbzYazi.style.color = kysToon ? (Color)new Color32(52, 37, 28, 247) : (Color)new Color32(36, 27, 22, 252);
                kbzIsik = U.Gecirgen(kbzKutu, "kys-bez-katman");
                kbzIsik.generateVisualContent += KysBezIsikCiz;
            }
            kbzKumas.generateVisualContent += KysBezKumasCiz;
            kbzYazi.RegisterCallback<GeometryChangedEvent>(_ => { KysBezSigdir(); KysBezGoster(); });
            if (KbzIpli)
            {
                kbzIpler = U.Gecirgen(kbzKok, "kys-bez-katman");   // ipler bezin ÜSTÜNDE: ucu kuşgözüne düğümlü
                kbzIpler.generateVisualContent += KysBezIpCiz;
            }
            if (KbzIpli || KbzSerbest)
            {
                // esinti: her karede yeniden çizilir (u377 ipli; u379 arkadan tek bantlı: ip yok, yazı kumaşla birlikte döner de)
                kbzKok.schedule.Execute(() =>
                {
                    if (kbzKumas == null || kbzYazi == null || !kbzGorunur) return;
                    kbzT = Time.realtimeSinceStartup;
                    kbzKumas.MarkDirtyRepaint();
                    kbzIpler?.MarkDirtyRepaint();
                    kbzIsik?.MarkDirtyRepaint();
                    if (kbnAktif) kbzNakis?.MarkDirtyRepaint();
                    kbzYazi.style.translate = new Translate(kbzYaziKay.x, kbzYaziKay.y);
                    if (KbzSerbest) kbzYazi.style.rotate = new Rotate(new Angle(kbzYaziDon, AngleUnit.Degree));
                }).Every(16);
            }
            if (KbzKoseBant)
            {
                // u378: duvara yapışık: ip ve esinti yok (bez bir kez çizilir); dört köşede kâğıt bant (ödül duvarındaki notların bandı)
                var bantDoku = Resources.Load<Texture2D>(kysToon ? "UI/OdulArayuz/bant_toon" : "UI/OdulArayuz/bant");
                if (bantDoku == null) bantDoku = Resources.Load<Texture2D>(kysToon ? "UI/OdulArayuz/bant" : "UI/OdulArayuz/bant_toon");
                for (int i = 0; bantDoku != null && i < kbzBant.Length; i++)
                {
                    var b = U.Gecirgen(kbzKutu, "kys-bez-bant");   // kumaşın ve yazının üstünde (yazı köşelere uzanmaz)
                    b.style.backgroundImage = new StyleBackground(bantDoku);
                    b.style.width = KbzBantG;
                    b.style.height = KbzBantY;
                    b.style.rotate = new Rotate(new Angle(KbzBantAci[i], AngleUnit.Degree));
                    kbzBant[i] = b;
                }
                KysBezBantYerles();
            }

            // ilk kare: henüz ölçülmedi, pano gizli (KysBezGoster karar verir). Toon'da eski afiş de o ana kadar gizli (ekran
            // açılırken bir kare görünüp kaybolmasın; sahnede serbest durduğu için yerleşimi etkilemez); klasikte açıklama üst
            // satırın boyunu belirlediği için karar verilene kadar yerinde kalır.
            kbzKok.style.visibility = Visibility.Hidden;
            if (kysToon) kbzEski.style.display = DisplayStyle.None;
            KysBezYerHesapla();
        }

        /// <summary>
        /// Panonun yeri ve eni (tasarım px) yerleşimden: askılığın altı, anahtarların ve etiketin altı, sağda kâğıtlar. Sahnenin
        /// ekrandaki ölçeği değişince yeniden (etiket ölçeklenmez). Yer darsa false (pano gösterilmez).
        /// </summary>
        bool KysBezYerHesapla()
        {
            var y = kycYer;
            if (kbzKutu == null || y == null) return false;
            float tg = KyzTasarimG, ty = KyzTasarimY;
            float olcek = kysDg > 2f ? kysDg / tg : 1f;

            // üst: tahtanın, anahtar takımlarının (görünen ucu) ve asılı etiketin altı
            float ust = kbzTahtaAlt;
            if (y.anahtarlar != null)
                foreach (var a in y.anahtarlar)
                    if (a != null && a.Gecerli) ust = Mathf.Max(ust, Mathf.Lerp(a.y0, a.y1, KbzAnahtarGorunen) * ty);
            if (kbzEtiket != null)
            {
                // etiket kancadan aşağı sarkar (90° dönük: boyu eni kadar), panel pikselinde: tasarım pikseline çevrilir
                float eb = kbzEtiket.layout.width;
                if (float.IsNaN(eb) || eb < 8f) eb = KbzEtiketBoy;
                float kanca = kbzKancaY;
                var k = y.anahtarlar;
                if (k != null && KysAsiliKanca < k.Length && k[KysAsiliKanca] != null && k[KysAsiliKanca].Gecerli) kanca = k[KysAsiliKanca].py * ty;
                ust = Mathf.Max(ust, kanca + (eb - KbzEtiketHalka) / Mathf.Max(0.05f, olcek));
            }
            ust += KbzIpli ? KbzUstBosluk : KbzUstBoslukYapisik;

            // alt sınır: ışık anahtarının üstü
            float alt = ust + KbzEnCokBoy;
            var ia = y.isikAnahtari;
            if (ia != null && ia.Gecerli && ia.y0 * ty > ust + KbzEnAzBoy) alt = Mathf.Min(alt, ia.y0 * ty - KbzKenarPay);

            // yatay: tahtaya ortalı; sağda klips panolar ve o yükseklikteki kâğıtlar sınır
            float cx = (kbzTahtaX0 + kbzTahtaX1) * 0.5f;
            float sol = KbzSolPay, sag = tg * 0.5f;
            if (y.panolar != null)
                foreach (var p in y.panolar)
                    if (p != null && p.Gecerli && p.x0 * tg > cx) sag = Mathf.Min(sag, p.x0 * tg - KbzKenarPay);
            if (y.notlar != null)
                foreach (var n in y.notlar)
                {
                    if (n == null || !n.Gecerli) continue;
                    float nx0 = (n.x - n.g * 0.5f) * tg, ny0 = n.y * ty - n.b * tg * 0.5f, ny1 = n.y * ty + n.b * tg * 0.5f;
                    if (nx0 > cx && ny1 > ust - KbzKenarPay && ny0 < alt + KbzKenarPay) sag = Mathf.Min(sag, nx0 - KbzKenarPay);
                }
            float hedefEn = KbzEn, enAzEn = KbzEnAzEn;
            if (!KbzIpli)
            {
                // u378: duvara yapışık bez dik borunun önüne geçemez (boru ışık anahtarının ekseninde iner)
                hedefEn = KbzEnYapisik; enAzEn = KbzEnAzEnYapisik; sol = KbzSolPayYapisik;
                if (ia != null && ia.Gecerli && (ia.x0 + ia.x1) * 0.5f * tg > cx)
                    sag = Mathf.Min(sag, ((ia.x0 + ia.x1) * 0.5f - (ia.x1 - ia.x0) * KbzBoruPay) * tg);
            }
            float x0 = Mathf.Max(sol, cx - hedefEn * 0.5f);
            float x1 = Mathf.Min(sag, x0 + hedefEn);
            if (x1 - x0 < hedefEn) x0 = Mathf.Max(sol, x1 - hedefEn);   // sağda yer azsa sola doğru tamamla
            float en = x1 - x0;
            bool oldu = en >= enAzEn && alt - ust >= KbzEnAzBoy;

            kbzX = Mathf.Round(x0);
            kbzY = Mathf.Round(ust);
            kbzG = Mathf.Round(en);
            kbzEnCokH = alt - ust;
            // tercih edilen boy: pano sigorta kutusunun önüne geliyorsa kutunun üst bandını geçmesin (uyarı levhası görünsün)
            kbzTercihH = Mathf.Min(KbzTercihBoy, kbzEnCokH);
            var sg = y.sigorta;
            if (sg != null && sg.Gecerli && sg.x1 * tg > x0 && sg.x0 * tg < x1 && sg.y1 * ty > ust)
            {
                if (KbzIpli) kbzTercihH = Mathf.Clamp(Mathf.Lerp(sg.y0, sg.y1, KbzSigortaBant) * ty - ust, KbzEnAzBoy, kbzTercihH);
                // u378: yapışık bez kutunun ÜSTÜNDE biter (kutuya değmez); yer en az boydan kısaysa (eski üretim: askılık
                // aşağıda) eskisi gibi kutunun boş üst bandına kadar iner
                else if (sg.y0 * ty - KbzSigortaPay - ust >= KbzEnAzBoy) kbzTercihH = Mathf.Min(kbzEnCokH, sg.y0 * ty - KbzSigortaPay - ust);
                else kbzTercihH = Mathf.Clamp(Mathf.Lerp(sg.y0, sg.y1, KbzSigortaBant) * ty - ust, KbzEnAzBoy, kbzTercihH);
            }
            kbzIcX = !KbzIpli && kbzG < KbzDarEn ? KbzIcXDar : KbzIcX;
            if (kbzYazi != null) { kbzYazi.style.left = kbzIcX; kbzYazi.style.right = kbzIcX; }
            kbzKutu.style.left = kbzX;
            kbzKutu.style.top = kbzY;
            kbzKutu.style.width = Mathf.Max(1f, kbzG);
            if (kbzH < 1f) { kbzH = Mathf.Max(KbzEnAzBoy, kbzTercihH); kbzKutu.style.height = kbzH; }
            if (!oldu) { kbzSigdi = false; kbzSigAnahtar = "dar"; }   // dil:yok
            else if (kbzSigAnahtar == "dar") kbzSigAnahtar = null;   // dil:yok
            KysBezBantYerles();
            return oldu;
        }

        /// <summary>
        /// Yazıyı panoya sığdırır ve panonun boyunu yazıya göre verir (tasarım px). Metin, en, boy sınırı ya da yazı tipi
        /// değişmedikçe yeniden ölçülmez (boy değişince gelen yerleşim olayı döngüye girmez).
        /// </summary>
        void KysBezSigdir()
        {
            var l = kbzYazi;
            if (l == null || l.panel == null || kbzKutu == null || kbzSigAnahtar == "dar") return;   // dil:yok
            if (KysBezNakisSigdir()) return;   // u388: nakış resmi beze sığdı (boy resimden); sığmadıysa aşağıdaki eski yazı
            var fd = l.resolvedStyle.unityFontDefinition;
            string yaziTipi = (fd.fontAsset != null ? fd.fontAsset.name : "") + "/" + (fd.font != null ? fd.font.name : "");
            string anahtar = l.text + "|" + kbzG.ToString("F0") + "|" + kbzEnCokH.ToString("F0") + "|" + kbzTercihH.ToString("F0") + "|" + yaziTipi;
            if (anahtar == kbzSigAnahtar) return;
            var o = SigOlc(l);
            if (o == null) return;   // henüz yerleşmedi: sonraki yerleşim olayında yeniden
            kbzSigAnahtar = anahtar;
            float en = (kbzG - 2f * kbzIcX) * 0.96f;   // ölçü payı: yazı tipinin iç boşlukları ve yuvarlama
            float satirOran = o.satirY / o.f0;
            float secilen = 0f;
            int satir = 0;
            // 1) rahat boyda, sigorta kutusunun üst bandını geçmeden; 2) rahat boyda, tercih edilen boyu aşmadan;
            // 3) tercih edilen boyda, yazı en aza kadar küçülerek; 4) pano uzayabildiği kadar (ışık anahtarının üstüne dek)
            float tercih = Mathf.Min(KbzTercihBoy, kbzEnCokH);
            // u378 yapışık: 1) rahat boyda, sigorta kutusunun üstünde; 2) yazı en aza kadar küçülerek yine kutunun üstünde;
            // 3) rahat boyda kutunun önüne taşarak; 4) en küçük yazıyla, uzayabildiği kadar
            for (int tur = 0; tur < 4 && secilen <= 0f; tur++)
            {
                float altBoy = tur < 2 ? KbzYaziRahat : KbzYaziEnAz;
                float enCokH = tur == 0 ? kbzTercihH : tur < 3 ? tercih : kbzEnCokH;
                if (!KbzIpli)
                {
                    altBoy = tur == 0 || tur == 2 ? KbzYaziRahat : KbzYaziEnAz;
                    enCokH = tur < 2 ? kbzTercihH : kbzEnCokH;
                }
                // sığan boylar içinde en iyisi: büyük yazı, ama çeyrek punto için fazladan satır açılmaz (satır başına ceza)
                float enIyi = 0f;
                for (float f = KbzYaziEnCok; f >= altBoy - 0.01f; f -= 0.25f)
                {
                    int n = SigSatir(o, f, en);
                    if (n < 1 || n * satirOran * f + 2f * KbzIcY > enCokH) continue;
                    float puan = f * Mathf.Pow(KbzSatirCezasi, n - 1);
                    if (puan > enIyi) { enIyi = puan; secilen = f; satir = n; }
                }
            }
            kbzSigdi = secilen > 0f;
            kbzYaziBoy = secilen;
            if (!kbzSigdi) return;
            kbzH = Mathf.Round(Mathf.Max(KbzEnAzBoy, satir * satirOran * secilen + 2f * KbzIcY));
            kbzKutu.style.height = kbzH;
            l.style.fontSize = secilen;
            kbzKumas.MarkDirtyRepaint();
            kbzIpler?.MarkDirtyRepaint();
            kbzIsik?.MarkDirtyRepaint();
            KysBezBantYerles();
        }

        /// <summary>u378: köşe bantlarını bezin o anki boyuna göre yerleştirir (merkezleri köşeden KbzBantIc kadar içeride; bant
        /// kendi merkezinde döner). Bant yoksa (ipli hâl, doku yok) bir şey yapmaz.</summary>
        void KysBezBantYerles()
        {
            if (kbzBant[0] == null || kbzG < 2f || kbzH < 2f) return;
            for (int i = 0; i < kbzBant.Length; i++)
            {
                var b = kbzBant[i];
                if (b == null) continue;
                float mx = (i & 1) == 0 ? KbzBantIc : kbzG - KbzBantIc;
                float my = i < 2 ? KbzBantIc : kbzH - KbzBantIc;
                b.style.left = mx - KbzBantG * 0.5f;
                b.style.top = my - KbzBantY * 0.5f;
            }
        }

        /// <summary>KysOlcekle'den (sahnenin ekrandaki yeri: tuvalin sol üst köşesi, panel px): yer yeniden hesaplanır (ölçek
        /// değişmiş olabilir), yazı sığdırılır, pano mu eski açıklama mı gösterilecek karar verilir.</summary>
        void KysBezYerles(float sol, float tepe)
        {
            if (kbzKutu == null) return;
            kbzTuvalX = sol;
            kbzTuvalY = tepe;
            KysBezYerHesapla();
            KysBezSigdir();
            KysBezGoster();
        }

        /// <summary>
        /// Pano yalnız şunlar birlikte doğruysa görünür: yer var ve yazı sığdı; pano bütünüyle ekranın içinde (dar pencerede
        /// sahnenin solu kırpılır); yazı ekranda okunacak boyda. Değilse eski açıklama geri gelir. Klasikte açıklamayı gizlemek
        /// üst satırı kısaltıp sahneyi kaydırabilir: karar ekran boyu ve pano yeri değişmedikçe bir kez verilir (gidip gelmesin).
        /// </summary>
        void KysBezGoster()
        {
            if (kbzKok == null || kbzEski == null || kysKok == null || kysTuval == null) return;
            if (kbzSigAnahtar == null) return;   // henüz ölçülmedi
            float g = kysKok.layout.width, y = kysKok.layout.height;
            if (float.IsNaN(g) || float.IsNaN(y) || kysDg < 2f) return;
            string anahtar = g.ToString("F0") + "|" + y.ToString("F0") + "|" + kbzYaziBoy.ToString("F2") + "|" + (kbzSigdi ? "1" : "0")
                + "|" + kbzX.ToString("F0") + "|" + kbzY.ToString("F0") + "|" + kbzG.ToString("F0") + "|" + kbzH.ToString("F0");
            if (anahtar == kbzKararAnahtar) return;
            kbzKararAnahtar = anahtar;
            float olcek = kysDg / KyzTasarimG;
            float sp = KbzSerbest ? KbzSalPay : 0f;   // u379: salınım payı da ekranda kalsın
            float ex0 = kbzTuvalX + (kbzX - sp) * olcek, ey0 = kbzTuvalY + (kbzY - sp) * olcek;
            float ex1 = kbzTuvalX + (kbzX + kbzG + sp) * olcek, ey1 = kbzTuvalY + (kbzY + kbzH + sp) * olcek;
            bool gorunur = kbzSigdi
                && kbzYaziBoy * olcek >= KbzYaziEnAzEkran
                && ex0 >= -1f && ey0 >= 0f && ex1 <= g + 1f && ey1 <= y + 1f
                && (!KbzIpli || (kbzTuvalX + kbzVidaSol.x * olcek >= 0f && kbzTuvalY + kbzVidaSol.y * olcek >= 0f));   // ipli: asıldığı tahta da ekranda
            kbzGorunur = gorunur;
            kbzKok.style.visibility = gorunur ? Visibility.Visible : Visibility.Hidden;
            kbzEski.style.display = gorunur ? DisplayStyle.None : DisplayStyle.Flex;
        }

        // ------------------------------------------------------------------ esinti

        /// <summary>
        /// Bezin (x, y) noktasının (tasarım px; sol üst köşe 0, 0) o anki kayması. Afişteki esinti şiddetinin aynısı, genliği
        /// küçük: pano iplerinde sağa sola salınır (üst kenar az, alt kenar biraz fazla), çok az döner, alt kenara doğru büyüyen
        /// ince dalga; sert esintide alt kenar hafifçe kalkar.
        /// </summary>
        Vector2 KysBezKayma(float x, float y, float g, float h)
        {
            if (KbzSerbest) { KysBezSerbest(x, y, g, h, out var serbest, out _, out _, out _); return serbest; }
            if (!KbzIpli) return Vector2.zero;   // u378: duvara yapışık, kıpırdamaz
            float t = kbzT, faz = kbzFaz;
            float es = 0.55f + 0.30f * Mathf.Sin(t * 0.13f) * Mathf.Sin(t * 0.07f + 1.3f) + 0.25f * Mathf.Max(0f, Mathf.Sin(t * 0.09f + 0.7f)) * Mathf.Max(0f, Mathf.Sin(t * 0.42f));
            float v = Mathf.Clamp01(y / Mathf.Max(1f, h));
            float s = Mathf.Lerp(0.25f, 1f, v);
            float dx = es * 1.1f * Mathf.Sin(t * 0.62f + faz) * (0.55f + 0.45f * v)
                     + es * s * 0.45f * Mathf.Sin(y * 0.06f - t * 0.6f + 1.7f);
            float don = es * 0.0035f * Mathf.Sin(t * 0.47f + 0.6f * faz);   // radyan: bir köşe inerken öbürü kalkar
            float dy = (x - g * 0.5f) * don;
            float d1 = Mathf.Sin(x * 0.024f - t * 0.75f + faz);
            float d2 = Mathf.Sin(x * 0.041f + t * 0.48f + 0.8f * faz);
            dy += es * s * s * (0.85f * d1 + 0.45f * d2);
            dy -= es * es * s * s * 0.9f * (0.5f + 0.5f * Mathf.Sin(t * 0.35f + x * 0.006f));
            return new Vector2(dx, dy);
        }

        /// <summary>
        /// u379: üst kenarının ortasından (g / 2, 0) arkadan tek bantla tutturulmuş bezin (x, y) noktası. kay: ekrandaki kayma
        /// (en çok KbzSalPay); kalk: duvardan kalkma (px, ≥ 0: gölgenin kayması); kivrim: dalganın o noktadaki değeri (kıvrım
        /// gölgesi bunun eğiminden); don: o noktadaki sarkaç açısı (radyan, saat yönü artı).
        ///  • Esinti şiddeti hiç sıfıra inmez (0,50–1,14): bez sürekli, ama sakin oynar; ara sıra biraz canlanır.
        ///  • Dönüş tutturma noktası çevresinde: iki sinüsün toplamı (yinelenmez); uzak uçlar KbzSalGecikme kadar geriden gelir.
        ///  • Dalga ve kalkma tutturma noktasına uzaklıkla büyür (r^1,5): noktanın yanında bez duvara yapışık ve kıpırtısız.
        /// </summary>
        void KysBezSerbest(float x, float y, float g, float h, out Vector2 kay, out float kalk, out float kivrim, out float don)
        {
            float t = kbzT, faz = kbzFaz;
            float es = 0.72f + 0.22f * Mathf.Sin(t * 0.13f) * Mathf.Sin(t * 0.07f + 1.3f) + 0.20f * Mathf.Max(0f, Mathf.Sin(t * 0.09f + 0.7f)) * Mathf.Max(0f, Mathf.Sin(t * 0.42f));
            float u = x - g * 0.5f;
            float r = Mathf.Clamp01(Mathf.Sqrt(u * u + y * y) / Mathf.Max(1f, Mathf.Sqrt(g * g * 0.25f + h * h)));
            float s = r * Mathf.Sqrt(r);
            float tg = t - KbzSalGecikme * r;
            if (kbzGercek) tg -= KbgAltGecikme * Mathf.Clamp01(y / Mathf.Max(1f, h));   // u380: alt kenar biraz daha geç gelir
            don = es * KbzSalDon * (Mathf.Sin(tg * KbzSalHiz + faz) + 0.38f * Mathf.Sin(tg * KbzSalHiz * 1.83f + 1.9f * faz));
            kivrim = es * s * (0.62f * Mathf.Sin(u * 0.030f - t * 1.25f + faz) + 0.38f * Mathf.Sin(u * 0.052f + t * 0.90f + 0.8f * faz));
            float dx = -don * y + es * s * KbzSalYatay * Mathf.Sin(y * 0.07f - t + 1.7f + 0.5f * faz);
            float dy = don * u + KbzSalDalga * kivrim;
            kay = Vector2.ClampMagnitude(new Vector2(dx, dy), KbzSalPay);
            kalk = Mathf.Max(0f, es * s * KbzSalKalk * (1f + 0.55f * Mathf.Sin(t * 0.80f + 0.7f * faz - 2.2f * r)) + KbzSalKalkDalga * kivrim);
        }

        /// <summary>Kıvrım gölgesi: dalganın sağa eğimi (ışık sol üstten): aşağı eğimli yüz koyu, yukarı eğimli çok az koyu.
        /// u379 serbest bez: dalganın (kivrim) eğimi; sağa doğru alçalan yüz ışığa sırtını döner (koyu). Dönüş tonu değiştirmez.</summary>
        byte KysBezTon(float x, float y, float g, float h)
        {
            const float adim = 6f;
            if (KbzSerbest)
            {
                KysBezSerbest(x + adim, y, g, h, out _, out _, out float k1, out _);
                KysBezSerbest(x, y, g, h, out _, out _, out float k0, out _);
                float e = (k1 - k0) / adim;
                float st = Mathf.Clamp(1f - KbzSalTonKoyu * Mathf.Max(0f, -e) - KbzSalTonAcik * Mathf.Max(0f, e), 0.86f, 1f);
                return (byte)Mathf.RoundToInt(st * 255f);
            }
            float egim = (KysBezKayma(x + adim, y, g, h).y - KysBezKayma(x, y, g, h).y) / adim;
            float ton = Mathf.Clamp(1f - 6f * Mathf.Max(0f, egim) - 2f * Mathf.Max(0f, -egim), 0.86f, 1f);
            return (byte)Mathf.RoundToInt(ton * 255f);
        }

        // ------------------------------------------------------------------ çizim

        /// <summary>Kumaş: 9 dilimli ızgara ağ (köşeler olduğu gibi, orta gerilir) + tek tek dikiş dörtgenleri; her karede kaydırılır.</summary>
        void KysBezKumasCiz(MeshGenerationContext mgc)
        {
            if (kbzKumas == null || kbzDoku == null) return;
            if (kbzGercek) { KysBezGercekCiz(mgc); return; }   // u380
            var r = kbzKumas.contentRect;
            float g = r.width, h = r.height;
            if (float.IsNaN(g) || float.IsNaN(h) || g < 2f * KbzKose || h < 2f * (KbzKose - KbzPay)) return;

            // ızgara: x / y çizgileri bezin köşesine göre (gölge payı eksi tarafta); köşe dilimi KbzKose - KbzPay kadar içeride
            float ic = KbzKose - KbzPay;
            int sx = KbzNx + 3, sy = KbzNy + 3;   // sütun / satır çizgisi sayısı
            // dikişler: üst ve alt kenarda yatay, sol ve sağ kenarda dikey; kuşgözlerinin arasında eşit aralıklı
            float yatayBoy = g - 2f * KbzDikisBas, dikeyBoy = h - 2f * KbzDikisBas;
            int ny = yatayBoy > KbzDikisAralik ? Mathf.Max(1, Mathf.RoundToInt(yatayBoy / KbzDikisAralik)) : 0;
            int nd = dikeyBoy > KbzDikisAralik ? Mathf.Max(1, Mathf.RoundToInt(dikeyBoy / KbzDikisAralik)) : 0;
            int dikis = 2 * ny + 2 * nd;
            int nv = sx * sy + dikis * 4, ni = (sx - 1) * (sy - 1) * 6 + dikis * 6;
            if (nv > 60000) return;
            if (kbzNokta == null || kbzNokta.Length != nv) kbzNokta = new Vertex[nv];
            if (kbzDizin == null || kbzDizin.Length != ni) kbzDizin = new ushort[ni];
            // u379: duvardaki gölge ayrı ağ, kumaştan ÖNCE ayrılır (altında çizilir); aynı ızgara, dikişsiz
            bool golgeCiz = KbzSerbest && kbzGolgeVar;
            int gnv = sx * sy, gni = (sx - 1) * (sy - 1) * 6;
            MeshWriteData gmd = null;
            Rect guvb = default;
            Color32 golgeRenk = default;
            float golgeAlfa = 0f;
            if (golgeCiz)
            {
                if (kbzGNokta == null || kbzGNokta.Length != gnv) kbzGNokta = new Vertex[gnv];
                if (kbzGDizin == null || kbzGDizin.Length != gni) kbzGDizin = new ushort[gni];
                gmd = mgc.Allocate(gnv, gni, kbzDoku);
                guvb = gmd.uvRegion;
                // toon: afişin lavanta gölgesi; klasik: iplerin gölgesindeki nötr koyu
                golgeRenk = kysToon ? new Color32(55, 46, 75, 255) : new Color32(18, 13, 10, 255);
                golgeAlfa = kysToon ? KbzGolgeAlfaToon : KbzGolgeAlfaKlasik;
            }
            var md = mgc.Allocate(nv, ni, kbzDoku);
            var uvb = md.uvRegion;
            float dokuY = kbzDoku.height > 8 ? kbzDoku.height : KbzDokuY;   // serbest doku daha boylu (altında gölge silueti)

            // doku pikseli → uv (dokuda y aşağı, uv'de yukarı)
            Vector2 Uv(float px, float py) => new Vector2(uvb.xMin + px / KbzDokuG * uvb.width, uvb.yMin + (1f - py / dokuY) * uvb.height);

            int k = 0;
            for (int j = 0; j < sy; j++)
            {
                // satır çizgisi: yer (bezin üstünden) ve dokudaki satır
                float y, ty;
                if (j == 0) { y = -KbzPay; ty = 0f; }
                else if (j == sy - 1) { y = h + KbzPay; ty = KbzDokuPanoY; }
                else
                {
                    float o = (j - 1) / (float)(sy - 3);
                    y = Mathf.Lerp(ic, h - ic, o);
                    ty = Mathf.Lerp(KbzKose * 2f, KbzDokuPanoY - KbzKose * 2f, o);
                }
                float yb = Mathf.Clamp(y, 0f, h);
                for (int i = 0; i < sx; i++)
                {
                    float x, tx;
                    if (i == 0) { x = -KbzPay; tx = 0f; }
                    else if (i == sx - 1) { x = g + KbzPay; tx = KbzDokuG; }
                    else
                    {
                        float o = (i - 1) / (float)(sx - 3);
                        x = Mathf.Lerp(ic, g - ic, o);
                        tx = Mathf.Lerp(KbzKose * 2f, KbzDokuG - KbzKose * 2f, o);
                    }
                    float xb = Mathf.Clamp(x, 0f, g);
                    var kay = KysBezKayma(xb, yb, g, h);   // gölge payı bezin kenarıyla birlikte gider
                    byte tb = KysBezTon(xb, yb, g, h);
                    kbzNokta[j * sx + i] = new Vertex
                    {
                        position = new Vector3(x + kay.x, y + kay.y, Vertex.nearZ),
                        tint = new Color32(tb, tb, tb, 255),
                        uv = Uv(tx, ty)
                    };
                    if (golgeCiz)
                    {
                        // gölge: bezin o noktası duvardan ne kadar kalkıksa o kadar sağa aşağı düşer ve biraz solar
                        KysBezSerbest(xb, yb, g, h, out _, out float kalk, out _, out _);
                        var gr = golgeRenk;
                        gr.a = (byte)Mathf.RoundToInt(255f * golgeAlfa * Mathf.Clamp(1f - KbzGolgeSolma * kalk, 0.7f, 1f));
                        kbzGNokta[j * sx + i] = new Vertex
                        {
                            position = new Vector3(x + kay.x + KbzGolgeX0 + KbzGolgeKalkX * kalk, y + kay.y + KbzGolgeY0 + KbzGolgeKalkY * kalk, Vertex.nearZ),
                            tint = gr,
                            uv = new Vector2(guvb.xMin + tx / KbzDokuG * guvb.width, guvb.yMin + (1f - (KbzGolgeV0 + ty) / dokuY) * guvb.height)
                        };
                    }
                    if (i < sx - 1 && j < sy - 1)
                    {
                        ushort a = (ushort)(j * sx + i), b = (ushort)(a + 1), d = (ushort)(a + sx), c = (ushort)(d + 1);
                        // ekran y aşağı: sol üst, sağ üst, sağ alt (saat yönü) + sol üst, sağ alt, sol alt
                        if (golgeCiz)
                        {
                            kbzGDizin[k] = a; kbzGDizin[k + 1] = b; kbzGDizin[k + 2] = c;
                            kbzGDizin[k + 3] = a; kbzGDizin[k + 4] = c; kbzGDizin[k + 5] = d;
                        }
                        kbzDizin[k++] = a; kbzDizin[k++] = b; kbzDizin[k++] = c;
                        kbzDizin[k++] = a; kbzDizin[k++] = c; kbzDizin[k++] = d;
                    }
                }
            }

            // dikişler: her biri kendi dörtgeni (merkezinin kaymasıyla taşınır: boyu ve kalınlığı hiç değişmez)
            int v0 = sx * sy;
            Vector2 uv00 = Uv(KbzDikisU0, KbzDikisV0), uv10 = Uv(KbzDikisU0 + KbzDikisUG, KbzDikisV0);
            Vector2 uv11 = Uv(KbzDikisU0 + KbzDikisUG, KbzDikisV0 + KbzDikisVY), uv01 = Uv(KbzDikisU0, KbzDikisV0 + KbzDikisVY);
            void Dikis(float cx, float cy, bool dik)
            {
                var kay = KysBezKayma(cx, cy, g, h);
                byte tb = KysBezTon(cx, cy, g, h);
                var ton = new Color32(tb, tb, tb, 255);
                float yg = (dik ? KbzDikisY : KbzDikisG) * 0.5f, yy = (dik ? KbzDikisG : KbzDikisY) * 0.5f;
                float x = cx + kay.x, y = cy + kay.y;
                // dik dikişte parça 90° döner: köşelerin uv'si bir kaydırılır
                kbzNokta[v0] = new Vertex { position = new Vector3(x - yg, y - yy, Vertex.nearZ), tint = ton, uv = dik ? uv01 : uv00 };
                kbzNokta[v0 + 1] = new Vertex { position = new Vector3(x + yg, y - yy, Vertex.nearZ), tint = ton, uv = dik ? uv00 : uv10 };
                kbzNokta[v0 + 2] = new Vertex { position = new Vector3(x + yg, y + yy, Vertex.nearZ), tint = ton, uv = dik ? uv10 : uv11 };
                kbzNokta[v0 + 3] = new Vertex { position = new Vector3(x - yg, y + yy, Vertex.nearZ), tint = ton, uv = dik ? uv11 : uv01 };
                kbzDizin[k++] = (ushort)v0; kbzDizin[k++] = (ushort)(v0 + 1); kbzDizin[k++] = (ushort)(v0 + 2);
                kbzDizin[k++] = (ushort)v0; kbzDizin[k++] = (ushort)(v0 + 2); kbzDizin[k++] = (ushort)(v0 + 3);
                v0 += 4;
            }
            for (int i = 0; i < ny; i++)
            {
                float cx = KbzDikisBas + (i + 0.5f) * yatayBoy / ny;
                Dikis(cx, KbzDikisIc, false);
                Dikis(cx, h - KbzDikisIc, false);
            }
            for (int i = 0; i < nd; i++)
            {
                float cy = KbzDikisBas + (i + 0.5f) * dikeyBoy / nd;
                Dikis(KbzDikisIc, cy, true);
                Dikis(g - KbzDikisIc, cy, true);
            }

            if (golgeCiz)
            {
                gmd.SetAllVertices(kbzGNokta);
                gmd.SetAllIndices(kbzGDizin);
            }
            md.SetAllVertices(kbzNokta);
            md.SetAllIndices(kbzDizin);
            // basılı yazı kumaşın ortasıyla (u379: ortasının dönüşüyle de), ipler kuşgözleriyle birlikte kayar
            kbzYaziKay = KysBezKayma(g * 0.5f, h * 0.5f, g, h);
            kbzYaziDon = 0f;
            if (KbzSerbest)
            {
                KysBezSerbest(g * 0.5f, h * 0.5f, g, h, out _, out _, out _, out float don);
                kbzYaziDon = don * Mathf.Rad2Deg;
            }
            kbzIpSolKay = KysBezKayma(KbzKusgozuX, KbzKusgozuY, g, h);
            kbzIpSagKay = KysBezKayma(g - KbzKusgozuX, KbzKusgozuY, g, h);
        }

        /// <summary>İpler: tahtanın vidasına ilmek, altında düğüm, bezin kuşgözüne düz ip ve uçta düğüm; duvara düşen ince gölgesiyle.</summary>
        void KysBezIpCiz(MeshGenerationContext mgc)
        {
            if (kbzIpler == null || kbzKutu == null || kbzG < 2f || kbzH < 2f) return;
            var p = mgc.painter2D;
            p.lineCap = LineCap.Round;
            p.lineJoin = LineJoin.Round;
            // afişin ipinin renkleri (bez_afis.png): açık keten, koyu kenar; gölge toon'da lavanta, klasikte nötr koyu
            Color acik = new Color32(226, 212, 188, 255), koyu = new Color32(140, 118, 90, 255);
            Color golge = kysToon ? new Color(55f / 255f, 46f / 255f, 75f / 255f, 0.34f) : new Color(0.07f, 0.05f, 0.04f, 0.30f);
            var gk = new Vector2(1.6f, 2.2f);   // gölgenin kayması (ışık sol üstten)
            const float ilmek = 3.3f;

            void Cizgi(Vector2 a, Vector2 b, Color renk, float kalin)
            {
                p.strokeColor = renk;
                p.lineWidth = kalin;
                p.BeginPath();
                p.MoveTo(a);
                p.LineTo(b);
                p.Stroke();
            }
            void Halka(Vector2 m, float yari, Color renk, float kalin)
            {
                p.strokeColor = renk;
                p.lineWidth = kalin;
                p.BeginPath();
                p.Arc(m, yari, 0f, 360f);
                p.ClosePath();
                p.Stroke();
            }
            void Benek(Vector2 m, float yari, Color renk)
            {
                p.fillColor = renk;
                p.BeginPath();
                p.Arc(m, yari, 0f, 360f);
                p.ClosePath();
                p.Fill();
            }
            void Ip(Vector2 vida, Vector2 kusgozu)
            {
                var bas = vida + new Vector2(0f, ilmek);   // ilmeğin altı: ip buradan iner
                var yon = kusgozu - bas;
                float boy = yon.magnitude;
                if (boy < 1f) return;
                yon /= boy;
                var dugum = bas + yon * 3.4f;
                // duvardaki gölge (tahtanın üstünde gölge yok: ilmek tahtaya yapışık)
                Cizgi(dugum + gk, kusgozu + gk * 0.5f, golge, 2.0f);
                // ilmek ve ip: koyu kenar + açık öz
                Halka(vida, ilmek, koyu, 2.2f);
                Cizgi(bas, kusgozu, koyu, 2.3f);
                Halka(vida, ilmek, acik, 1.15f);
                Cizgi(bas, kusgozu, acik, 1.25f);
                // düğümler: ilmeğin hemen altında ve kuşgözünde
                Benek(dugum, 2.3f, koyu);
                Benek(dugum, 1.6f, acik);
                Benek(kusgozu, 2.5f, koyu);
                Benek(kusgozu + new Vector2(-0.2f, -0.3f), 1.75f, acik);
            }
            Ip(kbzVidaSol, new Vector2(kbzX + KbzKusgozuX, kbzY + KbzKusgozuY) + kbzIpSolKay);
            Ip(kbzVidaSag, new Vector2(kbzX + kbzG - KbzKusgozuX, kbzY + KbzKusgozuY) + kbzIpSagKay);
        }

        /// <summary>KysSifirla'dan ve yeniden kurulurken.</summary>
        void KysBezSifirla()
        {
            kbzKok = kbzKutu = kbzKumas = kbzIpler = kbzEski = kbzEtiket = kbzIsik = null;
            kbzGercek = false;
            kbgYer = null; kbgKalk = null;
            kbgNokta = kbgGNokta = kbgINokta = null;
            kbgDizin = kbgGDizin = kbgIDizin = null;
            for (int i = 0; i < kbzBant.Length; i++) kbzBant[i] = null;
            kbzIcX = KbzIcX;
            kbzYazi = null;
            kbzDoku = null;
            kbzTahtaX0 = kbzTahtaX1 = kbzTahtaAlt = kbzKancaY = 0f;
            kbzVidaSol = kbzVidaSag = Vector2.zero;
            kbzX = kbzY = kbzG = kbzH = kbzEnCokH = 0f;
            kbzYaziBoy = kbzFaz = kbzT = kbzYaziDon = 0f;
            kbzGolgeVar = false;
            kbzGNokta = null;
            kbzGDizin = null;
            kbzTuvalX = kbzTuvalY = 0f;
            kbzSigdi = kbzGorunur = false;
            kbzSigAnahtar = kbzKararAnahtar = null;
            kbzYaziKay = kbzIpSolKay = kbzIpSagKay = Vector2.zero;
            kbzNokta = null;
            kbzDizin = null;
            kbzNakis = null;
            kbnDoku = null;
            kbnEn = kbnBoy = kbnBlokEn = kbnBlokBoy = kbnYaziBoy = 0f;
            kbnAktif = false;
            kbnOlcek = 1f;
            kbnNokta = null;
            kbnDizin = null;
        }

        // ================================================================== u380: gerçekçi bez (KysBezGercekci)

        // ---- doku düzeni (Tools/kayitlar_bez_kumas.py ile aynı; doku px)
        /// <summary>Doku pikseli / tasarım pikseli; kumaş yaprağının çevresindeki pay (tasarım px: saçak ve yumuşak kenar);
        /// yaprağın boyu (bezin olabileceği en büyük boy); dokuma deseninin yinelenme adımı (tasarım px).</summary>
        const float KbgK = 2f, KbgPay = 8f, KbgEn0 = 288f, KbgBoy0 = 144f, KbgAdim = 4f;
        const float KbgDokuG = 1024f, KbgDokuY = 592f;
        /// <summary>Gölge silueti (1×: tasarım pikseli = doku pikseli), düz beyaz karenin ortası, ışık haritası (bezin tamamına
        /// gerilir), baskı yenmesi (bezin sol üst köşesinden başlar, gerilmez; kapladığı alan tasarım px).</summary>
        const float KbgSilX = 616f, KbgSilY = 0f, KbgBeyazX = 624f, KbgBeyazY = 176f;
        const float KbgIsikX = 0f, KbgIsikY = 328f, KbgIsikG = 512f, KbgIsikH = 192f;
        const float KbgBaskiX = 520f, KbgBaskiY = 328f, KbgBaskiEn = 248f, KbgBaskiBoy = 128f;
        /// <summary>Sağ alttaki kıvrık köşenin kenarı (tasarım px): kat çizgisinin ötesinde kumaş yok, ışık katmanı da çizilmez.</summary>
        const float KbgKulak = 14f;
        /// <summary>Izgara (hücre): kumaş ve gölge payıyla birlikte bu kadar hücreye bölünür; ikisi de çift olmalı (gölge dört
        /// çeyrek olarak çizilir).</summary>
        const int KbgNx = 24, KbgNy = 12;
        /// <summary>Dört köşeye dayalı kumaş kopyalarının birbirine karıştığı aralık (bezin eninin / boyunun oranı).</summary>
        const float KbgKarisim0 = 0.30f, KbgKarisim1 = 0.70f;

        // ---- durgun biçim (tasarım px; hepsi içe doğru)
        /// <summary>Üst köşelerin sarkması: enin oranı, en azı, sağ köşenin sola oranı (iki yan eşit sarkmaz) ve sarkan köşenin
        /// ortaya doğru çekilmesi (sarkmanın oranı).</summary>
        const float KbgSark = 0.022f, KbgSarkEnAz = 3.2f, KbgSarkSag = 0.80f, KbgSarkIce = 0.32f;
        /// <summary>Alt köşelerin kalkması, alt kenarın dalgası, yan kenarların ortada içe çekilmesi.</summary>
        const float KbgAltKivrik = 1.8f, KbgAltDalga = 0.6f, KbgYanIc = 0.8f;
        /// <summary>Duvardan durgun kalkıklık (px): tutturma noktasında, uzaklıkla, sarkan üst köşelerde, kalkık alt köşelerde.</summary>
        const float KbgKalk0 = 0.5f, KbgKalkUzak = 2.0f, KbgKalkUst = 2.6f, KbgKalkAlt = 1.8f;
        /// <summary>Alt kenarın salınımda fazladan gecikmesi (sn; KbzSalGecikme'ye ek).</summary>
        const float KbgAltGecikme = 0.24f;

        // ---- gölge (sahnenin ışığı sağ üstte: gölge sola aşağı)
        /// <summary>Bez duvara değerken kayma (x, y), kalkıklığın her pikseli için ek kayma (x, y), dipteki ikinci (keskin) katın
        /// kaymasının oranı; saydamlıklar (uzak / dip; toon, klasik) ve kalkıklığın her pikselinde solma.</summary>
        const float KbgGolgeX0 = -0.5f, KbgGolgeY0 = 0.9f, KbgGolgeKalkX = -0.48f, KbgGolgeKalkY = 0.66f, KbgGolgeDip = 0.30f;
        const float KbgGolgeAlfaToon = 0.36f, KbgGolgeDipAlfaToon = 0.30f, KbgGolgeAlfaKlasik = 0.34f, KbgGolgeDipAlfaKlasik = 0.30f, KbgGolgeSolma = 0.03f;

        // ---- ışık katmanı (yazının üstünde)
        /// <summary>Işık haritasının saydamlık çarpanı (doku alfası iki katı yazılı; gama / doğrusal renk uzayı), salınırken
        /// kırışıkların kayması (px, en sert dönüşte) ve dalgayla derinleşmesi; dalga gölgesinin gücü; baskı yenmesi (toon / klasik)
        /// ve doğrusal renk uzayındaki çarpanı.</summary>
        const float KbgIsikAlfa = 0.5f, KbgIsikAlfaDogrusal = 0.92f, KbgKirKay = 1.6f, KbgKirNefes = 0.35f, KbgDalgaTon = 1.5f;
        const float KbgBaskiToon = 0.70f, KbgBaskiKlasik = 0.60f, KbgBaskiDogrusal = 0.6f;

        Vector2[] kbgYer;      // ızgara noktalarının o anki yeri (kumaş katmanına göre)
        float[] kbgKalk;       // ızgara noktalarının duvardan kalkıklığı
        Vertex[] kbgNokta, kbgGNokta, kbgINokta;
        ushort[] kbgDizin, kbgGDizin, kbgIDizin;

        static bool KbgDogrusal => QualitySettings.activeColorSpace == ColorSpace.Linear;
        /// <summary>Koyu örtünün saydamlığı: önizlemeler gama uzayında ayarlandı; doğrusal renk uzayında aynı kararmayı verir.</summary>
        static float KbgKoyuAlfa(float a) => KbgDogrusal ? 1f - Mathf.Pow(1f - Mathf.Clamp01(a), 2.2f) : Mathf.Clamp01(a);
        static float KbgYumusak(float a, float b, float x) { float t = Mathf.Clamp01((x - a) / (b - a)); return t * t * (3f - 2f * t); }

        /// <summary>Çizimdeki en / boy: dokuma deseni KbgAdim'de bir yinelendiği için 4'ün katına yuvarlanır (köşelere dayalı
        /// kopyaların iplikleri üst üste binsin); en farkı iki yana eşit dağılır (x0), boy farkı altta.</summary>
        static void KysBezGercekOlcu(float g, float h, out float gq, out float hq, out float x0)
        {
            gq = Mathf.Clamp(Mathf.Round(g / KbgAdim) * KbgAdim, KbgAdim * 8f, KbgEn0);
            hq = Mathf.Clamp(Mathf.Round(h / KbgAdim) * KbgAdim, KbgAdim * 6f, KbgBoy0);
            x0 = (g - gq) * 0.5f;
        }

        /// <summary>
        /// Bezin DURGUN biçimi: (x, y) noktasının (bezin sol üst köşesi 0, 0) düz dikdörtgene göre kayması ve duvardan
        /// kalkıklığı. Tek noktadan (üst kenarın ortası) tutulan kumaş: üst kenar ortadan yanlara sarkar, sarkan köşe biraz
        /// ortaya çekilir; alt köşeler hafif kalkık, alt kenar hafif dalgalı; yanlar ortada azıcık içe. Hepsi içe doğrudur.
        /// </summary>
        static void KysBezDuragan(float x, float y, float g, float h, out Vector2 kay, out float kalk)
        {
            float u = (x - g * 0.5f) / Mathf.Max(1f, g * 0.5f), au = Mathf.Abs(u), yon = u < 0f ? -1f : 1f;
            float v = Mathf.Clamp01(y / Mathf.Max(1f, h));
            float sark = Mathf.Max(KbgSarkEnAz, KbgSark * g) * (u < 0f ? 1f : KbgSarkSag);
            float ust = Mathf.Pow(1f - v, 1.5f);
            float alt = v * v * v;
            float dy = sark * Mathf.Pow(au, 1.7f) * ust;
            float dx = -yon * KbgSarkIce * sark * au * au * ust;
            dy -= KbgAltKivrik * Mathf.Pow(au, 2.5f) * alt * (u < 0f ? 0.7f : 1f);
            dy -= KbgAltDalga * alt * (0.5f + 0.5f * Mathf.Sin(u * 4.2f + 0.9f));
            dx -= yon * KbgYanIc * au * au * au * Mathf.Sin(Mathf.PI * v);
            kay = new Vector2(dx, dy);
            float r = Mathf.Clamp01(Mathf.Sqrt((x - g * 0.5f) * (x - g * 0.5f) + y * y) / Mathf.Max(1f, Mathf.Sqrt(g * g * 0.25f + h * h)));
            kalk = KbgKalk0 + KbgKalkUzak * r * Mathf.Sqrt(r) + KbgKalkUst * au * au * (1f - v) + KbgKalkAlt * Mathf.Pow(au, 2.5f) * alt;
        }

        /// <summary>Gerçekçi bezin (x, y) noktası: durgun biçim + u379 salınımı. kay: toplam kayma; kalk: duvardan kalkıklık;
        /// kivrim: dalganın değeri; don: sarkaç açısı (radyan).</summary>
        void KysBezGercekNokta(float x, float y, float g, float h, out Vector2 kay, out float kalk, out float kivrim, out float don)
        {
            KysBezDuragan(x, y, g, h, out var d, out float k0);
            KysBezSerbest(x, y, g, h, out var s, out float k1, out kivrim, out don);
            kay = d + s;
            kalk = k0 + k1;
        }

        /// <summary>
        /// Gölge (iki kat) ve kumaş (dört köşeye dayalı dört kopya; ortada birbirine karışır). Izgara bezin çevresindeki payla
        /// birlikte KbgNx × KbgNy hücre; pay bezin kenarıyla birlikte gider.
        /// </summary>
        void KysBezGercekCiz(MeshGenerationContext mgc)
        {
            var r = kbzKumas.contentRect;
            float g = r.width, h = r.height;
            if (float.IsNaN(g) || float.IsNaN(h) || g < 32f || h < 24f) return;
            KysBezGercekOlcu(g, h, out float gq, out float hq, out float x0);
            int sx = KbgNx + 1, sy = KbgNy + 1, n = sx * sy;
            if (kbgYer == null || kbgYer.Length != n) { kbgYer = new Vector2[n]; kbgKalk = new float[n]; }
            float hx = (gq + 2f * KbgPay) / KbgNx, hy = (hq + 2f * KbgPay) / KbgNy;
            for (int j = 0; j < sy; j++)
                for (int i = 0; i < sx; i++)
                {
                    float x = -KbgPay + i * hx, y = -KbgPay + j * hy;
                    KysBezGercekNokta(Mathf.Clamp(x, 0f, gq), Mathf.Clamp(y, 0f, hq), gq, hq, out var kay, out float kalk, out _, out _);
                    kbgYer[j * sx + i] = new Vector2(x0 + x + kay.x, y + kay.y);
                    kbgKalk[j * sx + i] = kalk;
                }
            float kayX = Mathf.Max(0f, KbgEn0 - gq), kayY = Mathf.Max(0f, KbgBoy0 - hq);   // sağa / alta dayalı kopyanın yapraktaki kayması

            // ---- gölge: iki kat × dört çeyrek (her çeyrek kendi köşesine dayalı: siluetin içi dolu, ek yeri görünmez)
            int cx = KbgNx / 2 + 1, cy = KbgNy / 2 + 1;
            int gnv = 2 * 4 * cx * cy, gni = 2 * 4 * (cx - 1) * (cy - 1) * 6;
            if (kbgGNokta == null || kbgGNokta.Length != gnv) kbgGNokta = new Vertex[gnv];
            if (kbgGDizin == null || kbgGDizin.Length != gni) kbgGDizin = new ushort[gni];
            var gmd = mgc.Allocate(gnv, gni, kbzDoku);
            var guv = gmd.uvRegion;
            // toon: sahnenin lavanta gölgesi; klasik: nötr sıcak koyu
            Color32 golgeRenk = kysToon ? new Color32(58, 48, 78, 255) : new Color32(20, 14, 10, 255);
            int gv = 0, gk = 0;
            for (int kat = 0; kat < 2; kat++)
            {
                float oran = kat == 0 ? 1f : KbgGolgeDip;
                float alfa = kat == 0 ? (kysToon ? KbgGolgeAlfaToon : KbgGolgeAlfaKlasik) : (kysToon ? KbgGolgeDipAlfaToon : KbgGolgeDipAlfaKlasik);
                for (int c = 0; c < 4; c++)
                {
                    bool sag = (c & 1) != 0, alt = c >= 2;
                    int i0 = sag ? KbgNx / 2 : 0, j0 = alt ? KbgNy / 2 : 0, taban = gv;
                    for (int j = 0; j < cy; j++)
                        for (int i = 0; i < cx; i++)
                        {
                            int ix = (j0 + j) * sx + i0 + i;
                            float x = -KbgPay + (i0 + i) * hx, y = -KbgPay + (j0 + j) * hy, kalk = kbgKalk[ix];
                            float px = KbgSilX + KbgPay + x + (sag ? kayX : 0f), py = KbgSilY + KbgPay + y + (alt ? kayY : 0f);
                            var gr = golgeRenk;
                            gr.a = (byte)Mathf.RoundToInt(255f * KbgKoyuAlfa(alfa * Mathf.Clamp(1f - KbgGolgeSolma * kalk, 0.6f, 1f)));
                            kbgGNokta[gv++] = new Vertex
                            {
                                position = new Vector3(kbgYer[ix].x + oran * (KbgGolgeX0 + KbgGolgeKalkX * kalk), kbgYer[ix].y + oran * (KbgGolgeY0 + KbgGolgeKalkY * kalk), Vertex.nearZ),
                                tint = gr,
                                uv = new Vector2(guv.xMin + px / KbgDokuG * guv.width, guv.yMin + (1f - py / KbgDokuY) * guv.height)
                            };
                            if (i < cx - 1 && j < cy - 1)
                            {
                                ushort a = (ushort)(taban + j * cx + i), b = (ushort)(a + 1), d = (ushort)(a + cx), e = (ushort)(d + 1);
                                kbgGDizin[gk++] = a; kbgGDizin[gk++] = b; kbgGDizin[gk++] = e;
                                kbgGDizin[gk++] = a; kbgGDizin[gk++] = e; kbgGDizin[gk++] = d;
                            }
                        }
                }
            }
            gmd.SetAllVertices(kbgGNokta);
            gmd.SetAllIndices(kbgGDizin);

            // ---- kumaş: dört kopya (sol üst, sağ üst, sol alt, sağ alt köşeye dayalı), sırayla üst üste; saydamlıkları
            // toplamda çift doğrusal karışım verir (sağ üst: wx; sol alt: (1 - wx)·wy / (1 - wx·wy); sağ alt: wx·wy).
            // Her kopya yalnız kendi köşesinin kenarlarını taşır: karşı kenara varmadan (öbür kopyalar tam örttükten sonra)
            // söner (sx / sy), yoksa yaprağın içi bezin kenarından dışarı taşardı.
            int nv = 4 * n, ni = 4 * KbgNx * KbgNy * 6;
            if (kbgNokta == null || kbgNokta.Length != nv) kbgNokta = new Vertex[nv];
            if (kbgDizin == null || kbgDizin.Length != ni) kbgDizin = new ushort[ni];
            var md = mgc.Allocate(nv, ni, kbzDoku);
            var uvb = md.uvRegion;
            int k = 0;
            for (int c = 0; c < 4; c++)
            {
                bool sag = (c & 1) != 0, alt = c >= 2;
                int taban = c * n;
                for (int j = 0; j < sy; j++)
                    for (int i = 0; i < sx; i++)
                    {
                        int ix = j * sx + i;
                        float x = -KbgPay + i * hx, y = -KbgPay + j * hy;
                        float wx = KbgYumusak(KbgKarisim0, KbgKarisim1, Mathf.Clamp(x, 0f, gq) / gq);
                        float wy = KbgYumusak(KbgKarisim0, KbgKarisim1, Mathf.Clamp(y, 0f, hq) / hq);
                        float sonX = 1f - KbgYumusak(KbgKarisim1, KbgKarisim1 + 0.1f, Mathf.Clamp(x, 0f, gq) / gq);
                        float sonY = 1f - KbgYumusak(KbgKarisim1, KbgKarisim1 + 0.1f, Mathf.Clamp(y, 0f, hq) / hq);
                        float a = c == 0 ? sonX * sonY : c == 1 ? wx * sonY : c == 2 ? (1f - wx) * wy / Mathf.Max(1e-4f, 1f - wx * wy) : wx * wy;
                        float px = KbgK * (KbgPay + x + (sag ? kayX : 0f)), py = KbgK * (KbgPay + y + (alt ? kayY : 0f));
                        kbgNokta[taban + ix] = new Vertex
                        {
                            position = new Vector3(kbgYer[ix].x, kbgYer[ix].y, Vertex.nearZ),
                            tint = new Color32(255, 255, 255, (byte)Mathf.RoundToInt(255f * Mathf.Clamp01(a))),
                            uv = new Vector2(uvb.xMin + px / KbgDokuG * uvb.width, uvb.yMin + (1f - py / KbgDokuY) * uvb.height)
                        };
                        if (i < sx - 1 && j < sy - 1)
                        {
                            ushort p = (ushort)(taban + ix), q = (ushort)(p + 1), s = (ushort)(p + sx), t = (ushort)(s + 1);
                            kbgDizin[k++] = p; kbgDizin[k++] = q; kbgDizin[k++] = t;
                            kbgDizin[k++] = p; kbgDizin[k++] = t; kbgDizin[k++] = s;
                        }
                    }
            }
            md.SetAllVertices(kbgNokta);
            md.SetAllIndices(kbgDizin);

            // basılı yazı kumaşın ortasıyla birlikte kayar ve döner (u379 ile aynı; durgun biçim ortada kaymaz)
            KysBezSerbest(g * 0.5f, h * 0.5f, g, h, out kbzYaziKay, out _, out _, out float don);
            kbzYaziDon = don * Mathf.Rad2Deg;
        }

        /// <summary>
        /// Işık katmanı (YAZININ ÜSTÜNDE): 1) dalganın gölgesi (düz renk, nokta saydamlığı dalganın eğiminden); 2) ışık
        /// haritası (kırışıkların gölgesi; bezin tamamına gerilir, salınırken azıcık kayar ve derinleşir); 3) baskı yenmesi
        /// (yalnız yazı alanında). Izgara bezin dikdörtgeninde biter; son sütun / satır kıvrık köşenin kenarı kadardır ve sağ
        /// alt hücrenin yalnız kat çizgisinin berisindeki üçgeni çizilir (kat çizgisinin ötesinde kumaş yok).
        /// </summary>
        void KysBezIsikCiz(MeshGenerationContext mgc)
        {
            if (!kbzGercek || kbzIsik == null || kbzDoku == null) return;
            var r = kbzIsik.contentRect;
            float g = r.width, h = r.height;
            if (float.IsNaN(g) || float.IsNaN(h) || g < 32f || h < 24f) return;
            KysBezGercekOlcu(g, h, out float gq, out float hq, out float x0);
            int sx = KbgNx + 1, sy = KbgNy + 1, n = sx * sy;
            // baskı yenmesi: yazı alanı (bezin köşesine göre), dokunun kapladığı alanla sınırlı
            float bx0 = Mathf.Max(1f, kbzIcX - 3f - x0), bx1 = Mathf.Min(Mathf.Min(gq - 1f, g - kbzIcX + 3f - x0), KbgBaskiEn);
            float by0 = 3f, by1 = Mathf.Min(hq - 3f, KbgBaskiBoy);
            const int bnx = 12, bny = 4;
            bool baski = !kbnAktif && bx1 - bx0 > 8f && by1 - by0 > 8f;   // u388: nakışta yok (iplik kumaşın üstünde: yenmez)
            int bn = baski ? (bnx + 1) * (bny + 1) : 0;
            int hucre = KbgNx * KbgNy;
            int nv = 2 * n + bn, ni = 2 * ((hucre - 1) * 6 + 3) + (baski ? bnx * bny * 6 : 0);
            if (kbgINokta == null || kbgINokta.Length != nv) kbgINokta = new Vertex[nv];
            if (kbgIDizin == null || kbgIDizin.Length != ni) kbgIDizin = new ushort[ni];
            var md = mgc.Allocate(nv, ni, kbzDoku);
            var uvb = md.uvRegion;
            Vector2 Uv(float px, float py) => new Vector2(uvb.xMin + px / KbgDokuG * uvb.width, uvb.yMin + (1f - py / KbgDokuY) * uvb.height);

            Color32 golgeRenk = kysToon ? new Color32(70, 56, 92, 255) : new Color32(34, 25, 20, 255);
            float isikAlfa = KbgDogrusal ? KbgIsikAlfaDogrusal : KbgIsikAlfa;
            float enCokDon = KbzSalDon * 1.38f * 1.14f;   // sarkaç açısının en büyük değeri (esinti en sertken)
            var beyaz = Uv(KbgBeyazX, KbgBeyazY);
            int k = 0;
            for (int kat = 0; kat < 2; kat++)
            {
                int taban = kat * n;
                for (int j = 0; j < sy; j++)
                    for (int i = 0; i < sx; i++)
                    {
                        // son sütun / satır kıvrık köşenin kenarında başlar
                        float x = i < KbgNx ? i * (gq - KbgKulak) / (KbgNx - 1) : gq;
                        float y = j < KbgNy ? j * (hq - KbgKulak) / (KbgNy - 1) : hq;
                        KysBezGercekNokta(x, y, gq, hq, out var kay, out _, out float kivrim, out float don);
                        var yer = new Vector3(x0 + x + kay.x, y + kay.y, Vertex.nearZ);
                        if (kat == 0)
                        {
                            // dalganın gölgesi: sağa doğru alçalan yüz koyu (u379'daki kıvrım tonu; burada yazıyı da karartır)
                            const float adim = 6f;
                            KysBezSerbest(x + adim, y, gq, hq, out _, out _, out float k1, out _);
                            float e = (k1 - kivrim) / adim;
                            float st = Mathf.Clamp(1f - KbzSalTonKoyu * Mathf.Max(0f, -e) - KbzSalTonAcik * Mathf.Max(0f, e), 0.86f, 1f);
                            var gr = golgeRenk;
                            gr.a = (byte)Mathf.RoundToInt(255f * KbgKoyuAlfa(KbgDalgaTon * (1f - st)));
                            kbgINokta[taban + j * sx + i] = new Vertex { position = yer, tint = gr, uv = beyaz };
                        }
                        else
                        {
                            // ışık haritası: salınırken kırışıklar dönüşün tersine azıcık kayar (alt kenarda en çok), dalgayla derinleşir
                            float v = y / hq;
                            float ox = -KbgKirKay * Mathf.Clamp(don / enCokDon, -1f, 1f) * (0.25f + 0.75f * v);
                            float px = KbgIsikX + Mathf.Clamp((x + ox) / gq, 0f, 1f) * (KbgIsikG - 1f) + 0.5f;
                            float py = KbgIsikY + v * (KbgIsikH - 1f) + 0.5f;
                            float a = Mathf.Clamp01(isikAlfa * Mathf.Clamp(1f + KbgKirNefes * kivrim, 0.7f, 1.25f));
                            kbgINokta[taban + j * sx + i] = new Vertex { position = yer, tint = new Color32(255, 255, 255, (byte)Mathf.RoundToInt(255f * a)), uv = Uv(px, py) };
                        }
                        if (i < sx - 1 && j < sy - 1)
                        {
                            ushort p = (ushort)(taban + j * sx + i), q = (ushort)(p + 1), s = (ushort)(p + sx), t = (ushort)(s + 1);
                            kbgIDizin[k++] = p; kbgIDizin[k++] = q;
                            if (i == KbgNx - 1 && j == KbgNy - 1) { kbgIDizin[k++] = s; continue; }   // kıvrık köşe: yalnız kat çizgisinin berisi
                            kbgIDizin[k++] = t;
                            kbgIDizin[k++] = p; kbgIDizin[k++] = t; kbgIDizin[k++] = s;
                        }
                    }
            }
            if (baski)
            {
                int taban = 2 * n;
                float ba = (kysToon ? KbgBaskiToon : KbgBaskiKlasik) * (KbgDogrusal ? KbgBaskiDogrusal : 1f);
                var ton = new Color32(255, 255, 255, (byte)Mathf.RoundToInt(255f * Mathf.Clamp01(ba)));
                for (int j = 0; j <= bny; j++)
                    for (int i = 0; i <= bnx; i++)
                    {
                        float x = Mathf.Lerp(bx0, bx1, i / (float)bnx), y = Mathf.Lerp(by0, by1, j / (float)bny);
                        KysBezGercekNokta(x, y, gq, hq, out var kay, out _, out _, out _);
                        kbgINokta[taban + j * (bnx + 1) + i] = new Vertex
                        {
                            position = new Vector3(x0 + x + kay.x, y + kay.y, Vertex.nearZ),
                            tint = ton,
                            uv = Uv(KbgBaskiX + x * KbgK, KbgBaskiY + y * KbgK)
                        };
                        if (i < bnx && j < bny)
                        {
                            ushort p = (ushort)(taban + j * (bnx + 1) + i), q = (ushort)(p + 1), s = (ushort)(p + bnx + 1), t = (ushort)(s + 1);
                            kbgIDizin[k++] = p; kbgIDizin[k++] = q; kbgIDizin[k++] = t;
                            kbgIDizin[k++] = p; kbgIDizin[k++] = t; kbgIDizin[k++] = s;
                        }
                    }
            }
            md.SetAllVertices(kbgINokta);
            md.SetAllIndices(kbgIDizin);
        }

        // ================================================================== u388: nakış yazı (KysBezNakis)

        /// <summary>
        /// O anki stil ve dil için nakış resmini ve ölçülerini yükler (Resources/UI/ArayuzToon/BezNakis: nakis.txt dizini +
        /// nakis_&lt;stil&gt;_&lt;dil&gt;.png; Tools/kayitlar_bez_nakis.py). Dizin satırı: stil, dil, metnin özeti, resmin eni, boyu,
        /// yazı bloğunun eni, boyu, harf boyu (tasarım px; sekmeyle ayrılmış). Resim ya da satır yoksa, ya da özet ekrandaki
        /// metinle uyuşmuyorsa (çeviri değişti, resim yeniden üretilmedi) false: eski yazı (Label) kalır.
        /// </summary>
        bool KysBezNakisYukle(string metin)
        {
            kbnDoku = null;
            kbnAktif = false;
            if (string.IsNullOrEmpty(metin)) return false;
            var dizin = Resources.Load<TextAsset>("UI/ArayuzToon/BezNakis/nakis");
            if (dizin == null) return false;
            string stil = kysToon ? "toon" : "klasik";   // dil:yok
            string kod = Dil.AktifBilgi.kod;
            // metnin özeti: FNV-1a 32 bit, UTF-16 kod birimleri (üreticideki fnv() ile aynı)
            uint ozet = 2166136261u;
            unchecked
            {
                foreach (char c in metin) { ozet ^= c; ozet *= 16777619u; }
            }
            string ozetYazi = ozet.ToString("x8");   // dil:yok
            var kultur = System.Globalization.CultureInfo.InvariantCulture;
            var sayi = System.Globalization.NumberStyles.Float;
            foreach (var ham in dizin.text.Split('\n'))
            {
                if (ham.Length == 0 || ham[0] == '#') continue;
                var p = ham.TrimEnd('\r').Split('\t');
                if (p.Length < 8 || p[0] != stil || p[1] != kod) continue;
                if (p[2] != ozetYazi) return false;   // metin değişmiş: resim eski
                if (!float.TryParse(p[3], sayi, kultur, out float en) || !float.TryParse(p[4], sayi, kultur, out float boy)
                    || !float.TryParse(p[5], sayi, kultur, out float blokEn) || !float.TryParse(p[6], sayi, kultur, out float blokBoy)
                    || !float.TryParse(p[7], sayi, kultur, out float yaziBoy)) return false;
                if (en < 8f || boy < 8f || blokEn < 4f || blokBoy < 4f || yaziBoy < 1f) return false;
                var doku = Resources.Load<Texture2D>("UI/ArayuzToon/BezNakis/nakis_" + stil + "_" + kod);   // dil:yok
                if (doku == null) return false;
                kbnDoku = doku;
                kbnEn = en; kbnBoy = boy; kbnBlokEn = blokEn; kbnBlokBoy = blokBoy; kbnYaziBoy = yaziBoy;
                kbnOlcek = 1f;
                return true;
            }
            return false;
        }

        /// <summary>
        /// KysBezSigdir'den: nakış resmi bezin enine sığıyor mu (gerekirse KbnEnAzOlcek'e kadar küçülerek) ve bezin boyu
        /// (resimden) sınırın içinde mi. Evet → bezin boyunu verir, Label'ı gizler, true. Hayır → nakışı kapatır, Label'ı
        /// geri açar, false (çağıran eski sığdırmayı yapar). Bezin eni / boy sınırı değişmedikçe yeniden hesaplanmaz.
        /// </summary>
        bool KysBezNakisSigdir()
        {
            if (kbzNakis == null || kbnDoku == null || kbzYazi == null) return false;
            float alan = kbzG - 2f * kbzIcX;
            float olcek = Mathf.Min(1f, alan / Mathf.Max(1f, kbnBlokEn));
            float h = Mathf.Round(Mathf.Max(KbzEnAzBoy, kbnBlokBoy * olcek + 2f * KbzIcY));
            if (olcek < KbnEnAzOlcek || h > kbzEnCokH + 0.5f)
            {
                if (kbnAktif)
                {
                    kbnAktif = false;
                    kbzYazi.style.visibility = StyleKeyword.Null;   // kabın görünürlüğünü izlesin (Visible yazılırsa kap gizliyken de görünür)
                    kbzNakis.MarkDirtyRepaint();
                    kbzIsik?.MarkDirtyRepaint();
                }
                return false;
            }
            string anahtar = "nakis|" + kbzG.ToString("F0") + "|" + kbzEnCokH.ToString("F0");   // dil:yok
            if (kbnAktif && anahtar == kbzSigAnahtar) return true;
            kbnAktif = true;
            kbnOlcek = olcek;
            kbzSigAnahtar = anahtar;
            kbzSigdi = true;
            kbzYaziBoy = kbnYaziBoy * olcek;   // ekranda okunurluk sınaması (KysBezGoster) harf boyuna bakar
            kbzH = h;
            kbzKutu.style.height = h;
            kbzYazi.style.visibility = Visibility.Hidden;   // Label yerleşimde kalır (ölçü olayları sürsün), yalnız çizilmez
            kbzKumas.MarkDirtyRepaint();
            kbzIpler?.MarkDirtyRepaint();
            kbzIsik?.MarkDirtyRepaint();
            kbzNakis.MarkDirtyRepaint();
            KysBezBantYerles();
            return true;
        }

        /// <summary>
        /// Nakış yazı: resim bezin ortasına (Label gibi 1 px yukarıda: kumaşın gölgesi altta) KbnNx × KbnNy hücrelik ağ olarak
        /// çizilir; her nokta kumaşın o noktasının kaymasıyla taşınır (gerçekçi bez: durgun biçim + salınım; öbür hâller:
        /// KysBezKayma). Işık katmanı bunun üstünde.
        /// </summary>
        void KysBezNakisCiz(MeshGenerationContext mgc)
        {
            if (!kbnAktif || kbnDoku == null || kbzNakis == null) return;
            var r = kbzNakis.contentRect;
            float g = r.width, h = r.height;
            if (float.IsNaN(g) || float.IsNaN(h) || g < 32f || h < 24f) return;
            float en = kbnEn * kbnOlcek, boy = kbnBoy * kbnOlcek;
            float sol = (g - en) * 0.5f, ust = (h - boy) * 0.5f - 1f;
            float gq = g, hq = h, x0 = 0f;
            if (kbzGercek) KysBezGercekOlcu(g, h, out gq, out hq, out x0);
            int sx = KbnNx + 1, sy = KbnNy + 1, nv = sx * sy, ni = KbnNx * KbnNy * 6;
            if (kbnNokta == null || kbnNokta.Length != nv) kbnNokta = new Vertex[nv];
            if (kbnDizin == null || kbnDizin.Length != ni) kbnDizin = new ushort[ni];
            var md = mgc.Allocate(nv, ni, kbnDoku);
            var uvb = md.uvRegion;
            var beyaz = new Color32(255, 255, 255, 255);
            int k = 0;
            for (int j = 0; j < sy; j++)
                for (int i = 0; i < sx; i++)
                {
                    float u = i / (float)KbnNx, v = j / (float)KbnNy;
                    float x = sol + en * u, y = ust + boy * v;
                    Vector2 kay;
                    if (kbzGercek) KysBezGercekNokta(Mathf.Clamp(x - x0, 0f, gq), Mathf.Clamp(y, 0f, hq), gq, hq, out kay, out _, out _, out _);
                    else kay = KysBezKayma(Mathf.Clamp(x, 0f, g), Mathf.Clamp(y, 0f, h), g, h);
                    kbnNokta[j * sx + i] = new Vertex
                    {
                        position = new Vector3(x + kay.x, y + kay.y, Vertex.nearZ),
                        tint = beyaz,
                        uv = new Vector2(uvb.xMin + u * uvb.width, uvb.yMin + (1f - v) * uvb.height)
                    };
                    if (i < KbnNx && j < KbnNy)
                    {
                        ushort a = (ushort)(j * sx + i), b = (ushort)(a + 1), d = (ushort)(a + sx), c = (ushort)(d + 1);
                        kbnDizin[k++] = a; kbnDizin[k++] = b; kbnDizin[k++] = c;
                        kbnDizin[k++] = a; kbnDizin[k++] = c; kbnDizin[k++] = d;
                    }
                }
            md.SetAllVertices(kbnNokta);
            md.SetAllIndices(kbnDizin);
        }
    }
}
