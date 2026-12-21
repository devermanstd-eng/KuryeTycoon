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
    /// ASILI DEĞİL, askılığın hemen altında duvara YAPIŞTIRILMIŞ (<see cref="KysBezIpli"/> = false; true → yukarıda anlatılan
    /// u377 ipli hâl, birebir). Yapışık hâlde yukarıdakilerden farklı olan:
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

        // ---- u378: duvara yapıştırılmış hâl (KysBezIpli = false)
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

        VisualElement kbzKok, kbzKutu, kbzKumas, kbzIpler, kbzEski, kbzEtiket;
        readonly VisualElement[] kbzBant = new VisualElement[4];   // u378: köşe bantları (sol üst, sağ üst, sol alt, sağ alt)
        float kbzIcX = KbzIcX;   // yazının yan iç boşluğu (dar panoda küçülür)
        Label kbzYazi;
        Texture2D kbzDoku;
        /// <summary>Askılık tahtası ve iki vidası (tasarım px).</summary>
        float kbzTahtaX0, kbzTahtaX1, kbzTahtaAlt, kbzKancaY;
        Vector2 kbzVidaSol, kbzVidaSag;
        /// <summary>Panonun yeri (tasarım px): sol, üst, en, boy ve boyun üst sınırı.</summary>
        float kbzX, kbzY, kbzG, kbzH, kbzEnCokH, kbzTercihH;
        float kbzYaziBoy, kbzFaz, kbzT;
        float kbzTuvalX, kbzTuvalY;
        bool kbzSigdi, kbzGorunur;
        string kbzSigAnahtar, kbzKararAnahtar;
        Vector2 kbzYaziKay, kbzIpSolKay, kbzIpSagKay;
        Vertex[] kbzNokta;
        ushort[] kbzDizin;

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
            // u378: yapışık hâlde kuşgözsüz doku (yoksa kuşgözlüsü: yine çizilir, yalnız köşelerde kuşgözü bandın altından görünür)
            Texture2D doku = KysBezIpli ? null : Resources.Load<Texture2D>("UI/ArayuzToon/bez_pano_duz");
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
            kbzKumas.generateVisualContent += KysBezKumasCiz;
            kbzYazi.RegisterCallback<GeometryChangedEvent>(_ => { KysBezSigdir(); KysBezGoster(); });
            if (KysBezIpli)
            {
                kbzIpler = U.Gecirgen(kbzKok, "kys-bez-katman");   // ipler bezin ÜSTÜNDE: ucu kuşgözüne düğümlü
                kbzIpler.generateVisualContent += KysBezIpCiz;
                kbzKok.schedule.Execute(() =>
                {
                    if (kbzKumas == null || !kbzGorunur) return;
                    kbzT = Time.realtimeSinceStartup;
                    kbzKumas.MarkDirtyRepaint();
                    kbzIpler.MarkDirtyRepaint();
                    kbzYazi.style.translate = new Translate(kbzYaziKay.x, kbzYaziKay.y);
                }).Every(16);
            }
            else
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
            ust += KysBezIpli ? KbzUstBosluk : KbzUstBoslukYapisik;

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
            if (!KysBezIpli)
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
                if (KysBezIpli) kbzTercihH = Mathf.Clamp(Mathf.Lerp(sg.y0, sg.y1, KbzSigortaBant) * ty - ust, KbzEnAzBoy, kbzTercihH);
                // u378: yapışık bez kutunun ÜSTÜNDE biter (kutuya değmez); yer en az boydan kısaysa (eski üretim: askılık
                // aşağıda) eskisi gibi kutunun boş üst bandına kadar iner
                else if (sg.y0 * ty - KbzSigortaPay - ust >= KbzEnAzBoy) kbzTercihH = Mathf.Min(kbzEnCokH, sg.y0 * ty - KbzSigortaPay - ust);
                else kbzTercihH = Mathf.Clamp(Mathf.Lerp(sg.y0, sg.y1, KbzSigortaBant) * ty - ust, KbzEnAzBoy, kbzTercihH);
            }
            kbzIcX = !KysBezIpli && kbzG < KbzDarEn ? KbzIcXDar : KbzIcX;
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
                if (!KysBezIpli)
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
            float ex0 = kbzTuvalX + kbzX * olcek, ey0 = kbzTuvalY + kbzY * olcek;
            float ex1 = kbzTuvalX + (kbzX + kbzG) * olcek, ey1 = kbzTuvalY + (kbzY + kbzH) * olcek;
            bool gorunur = kbzSigdi
                && kbzYaziBoy * olcek >= KbzYaziEnAzEkran
                && ex0 >= -1f && ey0 >= 0f && ex1 <= g + 1f && ey1 <= y + 1f
                && (!KysBezIpli || (kbzTuvalX + kbzVidaSol.x * olcek >= 0f && kbzTuvalY + kbzVidaSol.y * olcek >= 0f));   // ipli: asıldığı tahta da ekranda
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
            if (!KysBezIpli) return Vector2.zero;   // u378: duvara yapışık, kıpırdamaz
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

        /// <summary>Kıvrım gölgesi: dalganın sağa eğimi (ışık sol üstten): aşağı eğimli yüz koyu, yukarı eğimli çok az koyu.</summary>
        byte KysBezTon(float x, float y, float g, float h)
        {
            const float adim = 6f;
            float egim = (KysBezKayma(x + adim, y, g, h).y - KysBezKayma(x, y, g, h).y) / adim;
            float ton = Mathf.Clamp(1f - 6f * Mathf.Max(0f, egim) - 2f * Mathf.Max(0f, -egim), 0.86f, 1f);
            return (byte)Mathf.RoundToInt(ton * 255f);
        }

        // ------------------------------------------------------------------ çizim

        /// <summary>Kumaş: 9 dilimli ızgara ağ (köşeler olduğu gibi, orta gerilir) + tek tek dikiş dörtgenleri; her karede kaydırılır.</summary>
        void KysBezKumasCiz(MeshGenerationContext mgc)
        {
            if (kbzKumas == null || kbzDoku == null) return;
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
            var md = mgc.Allocate(nv, ni, kbzDoku);
            var uvb = md.uvRegion;

            // doku pikseli → uv (dokuda y aşağı, uv'de yukarı)
            Vector2 Uv(float px, float py) => new Vector2(uvb.xMin + px / KbzDokuG * uvb.width, uvb.yMin + (1f - py / KbzDokuY) * uvb.height);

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
                    if (i < sx - 1 && j < sy - 1)
                    {
                        ushort a = (ushort)(j * sx + i), b = (ushort)(a + 1), d = (ushort)(a + sx), c = (ushort)(d + 1);
                        // ekran y aşağı: sol üst, sağ üst, sağ alt (saat yönü) + sol üst, sağ alt, sol alt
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

            md.SetAllVertices(kbzNokta);
            md.SetAllIndices(kbzDizin);
            // basılı yazı kumaşın ortasıyla, ipler kuşgözleriyle birlikte kayar
            kbzYaziKay = KysBezKayma(g * 0.5f, h * 0.5f, g, h);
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
            kbzKok = kbzKutu = kbzKumas = kbzIpler = kbzEski = kbzEtiket = null;
            for (int i = 0; i < kbzBant.Length; i++) kbzBant[i] = null;
            kbzIcX = KbzIcX;
            kbzYazi = null;
            kbzDoku = null;
            kbzTahtaX0 = kbzTahtaX1 = kbzTahtaAlt = kbzKancaY = 0f;
            kbzVidaSol = kbzVidaSag = Vector2.zero;
            kbzX = kbzY = kbzG = kbzH = kbzEnCokH = 0f;
            kbzYaziBoy = kbzFaz = kbzT = 0f;
            kbzTuvalX = kbzTuvalY = 0f;
            kbzSigdi = kbzGorunur = false;
            kbzSigAnahtar = kbzKararAnahtar = null;
            kbzYaziKay = kbzIpSolKay = kbzIpSagKay = Vector2.zero;
            kbzNokta = null;
            kbzDizin = null;
        }
    }
}
