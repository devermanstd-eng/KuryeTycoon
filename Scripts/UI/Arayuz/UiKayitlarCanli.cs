using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Kayıtlı oyunlar sahnesindeki bir klips pano (yerlesim.json > canli > panolar): levha (x0..y1), asıldığı çivi (px, py: fare
    /// üstündeyken ölçeğin sabit noktası), klipsin ortası (kx, ky), dosyanın levhadan taşan tırnağı (tx0..ty1), levhanın köşe
    /// yarıçapı (kose) ve 1 metrenin boyu (m); kose ve m resim genişliğine oran, gerisi resimde 0–1.
    /// </summary>
    [Serializable]
    public class KycPano
    {
        public float x0, y0, x1, y1, px, py, kx, ky, tx0, ty0, tx1, ty1, kose, m;
        public bool Gecerli => x1 - x0 > 0.01f && y1 - y0 > 0.01f && m > 0f;
    }

    /// <summary>Kayıtlı oyunlar sahnesinde hareketli katmanların tutunduğu yerler (Tools/Blender/kayitlar_sahne.py > kys_canli).</summary>
    [Serializable]
    public class KycYerler
    {
        /// <summary>Çalışma lambasının abajurunun ağzı ve ışığın duvarda baktığı nokta.</summary>
        public ScNokta lamba, lambaHedef;
        /// <summary>Askılıktaki anahtarlar (her biri gölgesiyle; dönme noktası kanca) ve takvim sayfasının kıvrılan sağ alt köşesi
        /// (x1 / y1 = px / py kâğıdın köşesi; x0 / y0 kıvrımın en çok uzandığı yer).</summary>
        public ScKesit[] anahtarlar;
        /// <summary>u374: anahtar askılığının ahşap tahtası ve üstüne kazınan başlığın yazı alanı (UiKayitlarKazima.cs). Dosyada
        /// yoksa (u374 öncesi üretim) geçersiz kalır: yer kanca aralığından hesaplanır.</summary>
        public KycAskilik askilik;
        public ScKesit takvim;
        public KycPano[] panolar;
        /// <summary>Duvardaki ışık anahtarının kutusu (tıklama alanı; px / py kolun ortası). Dosyada yoksa anahtar tıklanmaz.</summary>
        public ScKesit isikAnahtari;
        /// <summary>Işık kapalıyken sahnenin üstüne konan küçük yamaların yeri: kolun "kapalı" hâli (yama_anahtar_kapali.png) ve
        /// sönük çalışma lambası (yama_lamba_sonuk.png). Resim yoksa yama çizilmez (oda yine kararır).</summary>
        public KsAlan anahtarYama, lambaYama;
        /// <summary>Duvar takvimi (render'da boş kâğıt; UiKayitlarYazi.cs gerçek tarihi çizer): kâğıdın tamamı, ay / yıl başlığının
        /// yeri, gün adları + gün ızgarasının yeri. takvimKoseler: kâğıdın dört köşesi (sol üst, sağ üst, sağ alt, sol alt; x, y
        /// çiftleri): kamera duvara dik baktığı için takvimSayfa ile aynı dikdörtgen (betik ikisini de yazar).</summary>
        public KsAlan takvimSayfa, takvimBaslik, takvimIzgara;
        /// <summary>Takvimin üstündeki aylık resmin yeri (render'da boş kâğıt; arayüz o ayın takvim_&lt;ay&gt;.png'sini koyar).</summary>
        public KsAlan takvimGorsel;
        /// <summary>Işık anahtarının kapağındaki küçük gösterge penceresi (LED: ışık açıkken yeşil, kapalıyken turuncu). Dosyada
        /// yoksa eski davranış: yalnız ışık kapalıyken kolun üstünde turuncu parıltı.</summary>
        public ScKesit gosterge;
        public float[] takvimKoseler;
        /// <summary>Panodaki boş kâğıtlar (arayüz dile göre yazar) ve klasör sırt etiketleri. Dosyada yoksa yazı çizilmez.</summary>
        public KyzNot[] notlar;
        public KyzEtiket[] klasorler;
        /// <summary>Duvardaki kasketin katmanı (sallanır) ve sigorta kutusu (kıvılcım): UiKayitlarDokunus.cs. Dosyada yoksa kurulmaz.</summary>
        public KycSapka sapka;
        public ScKesit sigorta;
    }

    /// <summary>yerlesim.json'un yalnız "canli" bölümü (dosyanın gerisini UiKayitlarSahne.cs > KayitlarSahneYerlesim okur).</summary>
    [Serializable]
    public class KycDosya
    {
        public KycYerler canli;

        /// <summary>Okur; dosya ya da "canli" bölümü yoksa null (ekran çalışır, yalnız sahne hareketsiz kalır).</summary>
        public static KycYerler Yukle()
        {
            var ta = Resources.Load<TextAsset>(KayitlarSahneGorselleri.Onek + "yerlesim");   // seçili stilin klasöründen (orijinal / toon)
            if (ta == null) return null;
            try { return JsonUtility.FromJson<KycDosya>(ta.text)?.canli; }
            catch (Exception) { return null; }
        }
    }

    /// <summary>
    /// Kayıtlı oyunlar sahnesinin "canlılığı" (UiKayitlarSahne.cs çağırır: KycKur, KycYerles, KycSifirla). Ana menü garajındaki
    /// dil (UiAnaMenuCanli.cs): yeni render yok, hepsi arayüz öğesi; yerleri Blender betiğinin yazdığı yerlesim.json > canli'dan.
    ///  • Çalışma lambası (sağ üst): abajurun ağzındaki sıcak parıltı ve duvardaki ışık havuzu nefes alır, hafifçe titrer; ışık
    ///    konisinin içinde toz zerreleri süzülür (UiToz; kartların ALTINDA: yazının üstüne tane gelmez). Akşam / gece daha belirgin.
    ///  • Anahtarlar (sol): kendiliğinden KIPIRDAMAZ; oyuncu bir takıma tıklayınca o takım bir itişle sallanır (sönümlü sarkaç:
    ///    ~3 sn'de durulur), yanındakiler de biraz gecikmeyle ve daha az sallanır; anahtar şıkırtısı çalar (u248: KurulumSesleri
    ///    "anahtar": koddan sentez, ilk itişte birkaç parlak metal vuruş, sonra salınım uçlarında seyrek; eskiden Sfx.Para). Fare üstündeyken sıcak nokta imleci ve hafif parıltı. Her takım gölgesiyle
    ///    birlikte ayrı bir saydam katmandır (anahtar_&lt;n&gt;.png; sahne.png'de anahtar yok, yalnız çıta ve kancalar): kancanın
    ///    çevresinde döner, arkasında boşluk kalmaz, gölge de onunla salınır. (Eski üretimde katman yoksa sahneden kesit.)
    ///  • Takvim (sağ): sayfanın sağ alt köşesi ara sıra hava akımıyla KIVRILIP kalkar: kâğıt ağ olarak eğilir (eğri, gölgeli;
    ///    UiKayitlarKivrim.cs), ~10–21 sn'de bir; rüzgârlı havada daha sık.
    ///  • Kasket (askıda; tıklanınca sallanır), pano kâğıtları (dokununca alt kenarı kalkar), sigorta kutusu (ara sıra kıvılcım):
    ///    UiKayitlarDokunus.cs. Takvimin
    ///    gün ızgarası, panodaki notlar ve klasör etiketleri render'da boştur: UiKayitlarYazi.cs seçili dilde ve gerçek tarihle yazar.
    ///  • Fare bir klips panonun üstündeyken pano öne gelir: levha (kesit), şirket rengi katmanları ve kart birlikte çivinin
    ///    çevresinde %0,7 büyür, altına hafif gölge düşer, klipsin çevresinde soluk sıcak bir ışık yanar (sakin: göz almaz). Geçiş koddan (yumuşak), USS'siz.
    ///  • Günün saatine göre ince renk tonu (AnaMenuIsik; ana menüyle aynı dönem). 22.12: akşam / gece düz ton yerine iç ışık
    ///    haritaları (lamba havuzu render'daki rengiyle kalır, dışı koyulaşır: kycIcIsik; UiSahneCanli.cs > ScIcIsik); yağmurda duvarda
    ///    oynayan serin ışık KAPALI (KycYagmurIsigi: bu köşede pencere yok).
    ///  • Işık anahtarı (solda, borunun altındaki beyaz kutu) ÇALIŞIR: tıklayınca oda ışıkları söner (hızlı, yumuşak), tekrar
    ///    tıklayınca floresan gibi kısa bir titremeyle yanar; anahtar tıkı (KurulumSesleri "tik"). Karanlıkta sahnenin, şirket
    ///    rengi katmanlarının ve kartların üstüne koyu lacivert bir örtü gelir (kâğıtların olduğu orta bölüm daha az karanlık:
    ///    kapı aralığından gelen soğuk ışık; kartlar okunur ve kullanılır), lambanın parıltısı / ışık havuzu / tozu kapanır,
    ///    kolun "kapalı" hâli ve sönük lamba önceden çizilmiş küçük yamalarla gösterilir (varsa). Kapağındaki küçük gösterge
    ///    penceresinde LED hep yanar: ışık açıkken yeşil, kapalıyken turuncu (karanlıkta bulunsun; ödül duvarıyla aynı renkler). Durum oturum boyunca hatırlanır (statik; kaydedilmez). Fare üstündeyken sıcak nokta imleci ve
    ///    hafif parıltı (kurulum sahnesindeki dil).
    /// Ekran açık değilken adım hemen döner (hiçbir şey yazılmaz). Grafik kalitesi Düşük'ken adımların yarısı atlanır, toz
    /// yarıya iner, yağmur ışığı yoktur. Görünüm: Resources/UI/Arayuz/KayitlarSahne.uss ("kyc-").
    /// </summary>
    public partial class GameUI
    {
        const int KycTozAdet = 22;
        /// <summary>
        /// 22.12 (kullanıcı: "dışarıda yağmur yağdığında içeride de yağıyor; tüm sahnelerin ışıklarını düzelt"): yağmurlu /
        /// fırtınalı havada duvarda oynayan iki büyük serin ışık lekesi ("dışarıdaki yağmurun yansıması"). Bu köşede pencere ya
        /// da kapı yok: yansıyacak bir dış ışık yok, toon'da da sert kenarlı iki mavi disk olarak duvarın ve panonun üstünde
        /// geziyordu. KAPALI (kod duruyor; öğeler kurulmaz).
        /// </summary>
        static readonly bool KycYagmurIsigi = false;
        /// <summary>22.12: akşam / gece iç ışık haritaları (ScIcIsik) ve ışık haritasının rengi (çalışma lambası: az doygun
        /// ılık beyaz) ile akşam / gece gücü. Yalnız haritası olan klasörde (toon) kurulur.</summary>
        ScIcIsik kycIcIsik;
        AnaMenuIsik.Donem kycDonem = AnaMenuIsik.Donem.Ogle;
        static readonly Color KycIcIsikRenk = new Color(1f, 0.90f, 0.78f);
        // çok düşük (kullanıcı: "ışık fazla sarı; ilk hâlindeki ışığın rengi gerçeğe daha yakın"): havuz render'daki rengiyle kalır
        const float KycIcIsikAksam = 0.05f, KycIcIsikGece = 0.08f;
        /// <summary>Fare üstündeyken panonun büyümesi (oran) ve geçiş hızı (1 / sn).</summary>
        const float KycBuyume = 0.007f, KycGecisHizi = 6f;
        /// <summary>
        /// Fare üstündeyken klipsin çevresindeki sıcak ışığın ve panonun altına düşen gölgelerin (iç, dış) en büyük saydamlığı.
        /// Vurgu göz almasın diye yarıya indirildi (ışık 0,22 → 0,11; gölgeler 0,26 / 0,12 → 0,15 / 0,06; büyüme %1,2 → %0,7).
        /// </summary>
        const float KycKlipsIsik = 0.11f, KycGolgeIc = 0.15f, KycGolgeDis = 0.06f;

        /// <summary>Kesilip döndürülen parça (anahtar, takvim köşesi): en son yazılan açı (derece; 0 = gizli).</summary>
        /// katman: parça sahne resminden kesilmiş değil, kendi saydam resmi (anahtar_&lt;n&gt;.png: anahtarlar + gölgeleri; sahnede
        /// anahtar yok): hep görünür, yalnız döner; arkasında boşluk kalmaz.
        /// hiz: sarkacın açısal hızı (derece / sn); hedefAci: sarkacın o anki açısı (yazılan aci'dan ayrı: küçük açı yazılmaz);
        /// itisZamani / itisHiz: bekleyen itiş (komşu takım tıklanınca gecikmeyle gelir; itisZamani &lt; 0: yok).
        class KycKesitEl { public ScKesit k; public VisualElement e; public float aci; public bool katman; public float hiz, hedefAci, itisZamani = -1f, itisHiz; }
        /// <summary>Bir klips panonun hareketli parçaları: gölgeler, levha ve tırnak kesitleri, klips ışığı; sev: öne gelme (0–1).</summary>
        class KycPanoEl { public KycPano p; public VisualElement golge, golgeDis, levha, tirnak, isik; public float sev, yazilan = -1f; }

        KycYerler kycYer;
        VisualElement kycAlt, kycUst, kycTon, kycLamba, kycHavuz, kycTozKap;
        readonly List<VisualElement> kycToz = new List<VisualElement>(), kycYagmur = new List<VisualElement>();
        readonly List<KycKesitEl> kycAnahtarlar = new List<KycKesitEl>();
        readonly List<KycPanoEl> kycPanolar = new List<KycPanoEl>();
        UiToz.Isik kycTozIsik;
        System.Random kycRastgele;
        Vector2 kycFare;
        bool kycFareVar, kycAcik, kycAtla, kycKaranlik;
        float kycSon, kycKontrol, kycYagmurSev, kycYagmurHedef, kycRuzgar;
        /// <summary>Anahtar takımlarının tıklama alanlarının kabı (kartların üstünde, karanlık örtünün altında).</summary>
        VisualElement kycTikKap;
        /// <summary>
        /// Anahtar sarkacı: salınım frekansı (Hz), sönüm süresi (sn: genlik bu sürede 1/e'ye iner; ~3 sn'de durulur), tıklanan
        /// takımın ilk genliği (derece), komşuya geçen pay (her kanca uzaklığında çarpılır) ve gecikme (sn), en büyük açı.
        /// </summary>
        const float KycAnahtarFrekans = 1.35f, KycAnahtarSonum = 0.72f, KycAnahtarGenlik = 6.5f, KycAnahtarKomsu = 0.45f,
                    KycAnahtarGecikme = 0.09f, KycAnahtarEnCok = 13f;

        // ---- ışık anahtarı
        /// <summary>Oda ışığı kapalı mı (oyuncu duvardaki anahtarla kapattı). Oturum boyunca hatırlanır; kayda girmez.</summary>
        static bool kycIsikKapali;
        /// <summary>Karanlık örtünün dokusu (koddan, bir kez): kenarlarda koyu, kâğıtların olduğu ortada daha saydam.</summary>
        static Texture2D kycOrtuDoku;
        /// <summary>Toon: karanlık örtünün kademeli hâli ve yumuşak lekelerin yerine geçen sert kenarlı düz disk (koddan, bir kez).</summary>
        static Texture2D kycOrtuDokuToon, kycToonDisk;
        /// <summary>Toon: sıcak ışık lekelerinin (lamba, ışık havuzu, klips ışığı, fare vurgusu) düz rengi; yağmur ışığı; karanlık örtü.</summary>
        static readonly Color KycToonSicak = new Color(1f, 0.84f, 0.46f), KycToonYagmur = new Color(0.62f, 0.70f, 1f);
        static readonly Color32 KycToonGece = new Color32(20, 18, 20, 255);   // 15.12: lacivert (18, 16, 44) → nötr koyu (ekran fazla maviydi)

        /// <summary>
        /// Toon: yumuşak parıltı dokularının (Pus, Parilti) yerine DÜZ, sert kenarlı beyaz disk (kenarı yalnız 1–2 piksel yumuşak);
        /// rengi koddan boyanır, saydamlığı orijinaldeki gibi yazılır: ışık lekeleri duvarda düz renkli, keskin sınırlı durur.
        /// </summary>
        static Texture2D KycToonDisk()
        {
            if (kycToonDisk != null) return kycToonDisk;
            const int n = 128;
            kycToonDisk = new Texture2D(n, n, TextureFormat.RGBA32, false)
            {
                name = "Kayitlar_toon_disk",   // dil:yok
                wrapMode = TextureWrapMode.Clamp,
                filterMode = FilterMode.Bilinear,
                hideFlags = HideFlags.DontSave,
            };
            var px = new Color32[n * n];
            float yari = n * 0.5f, r = yari - 2f;
            for (int y = 0; y < n; y++)
                for (int x = 0; x < n; x++)
                {
                    float dx = x + 0.5f - yari, dy = y + 0.5f - yari;
                    float a = Mathf.Clamp01(r - Mathf.Sqrt(dx * dx + dy * dy) + 0.5f);
                    px[y * n + x] = new Color32(255, 255, 255, (byte)Mathf.RoundToInt(a * 255f));
                }
            kycToonDisk.SetPixels32(px);
            kycToonDisk.Apply(false, true);
            return kycToonDisk;
        }
        /// <summary>Toon: günün dönemi tonu (klasikteki ScDonemTonu'nun sabahı mavi, akşamı mor: toon render zaten serin gölgeli,
        /// üstüne binince ekran "mor-mavi tül" altında gibiydi, 15.12). Sabah / ikindi hafif sıcak, akşam / gece az doygun koyu.</summary>
        static Color KycToonDonemTonu(AnaMenuIsik.Donem d)
        {
            switch (d)
            {
                case AnaMenuIsik.Donem.Sabah: return new Color(1f, 0.93f, 0.80f, 0.03f);
                case AnaMenuIsik.Donem.Ikindi: return new Color(1f, 0.76f, 0.46f, 0.04f);
                case AnaMenuIsik.Donem.Aksam: return new Color(0.42f, 0.32f, 0.40f, 0.06f);
                case AnaMenuIsik.Donem.Gece: return new Color(0.12f, 0.10f, 0.14f, 0.10f);
                default: return new Color(1f, 1f, 1f, 0f);
            }
        }

        /// <summary>En üstteki kap (kartların da üstünde): karanlık örtü, anahtarın gösterge ışığı ve tıklama alanı.</summary>
        VisualElement kycTepe, kycIsikOrtu, kycIsikNeon, kycIsikSicak, kycIsikKolYama, kycIsikLambaYama;
        /// <summary>Anahtarın kapağındaki gösterge LED'i (ödül duvarındaki anahtarla aynı dil ve renkler: UiAlbumCanli.cs):
        /// oval çekirdek (ortası açık), yumuşak hale ve duvara sızan ışık. Işık açıkken yeşil, kapalıyken turuncu.</summary>
        VisualElement kycLed, kycLedHale, kycLedSizma;
        float kycLedYazilan = -1f;
        static readonly Color KycLedYesil = new Color(0.27f, 0.86f, 0.43f), KycLedYesilIc = new Color(0.78f, 1f, 0.84f),
                              KycLedTuruncu = new Color(1f, 0.50f, 0.14f), KycLedTuruncuIc = new Color(1f, 0.84f, 0.59f);
        /// <summary>Oda ışığının o anki seviyesi (1 = yanık, 0 = sönük) ve son tıklamanın zamanı (yanma titremesi buradan sayılır).</summary>
        float kycIsikSev = 1f, kycIsikBas = -100f;
        /// <summary>Işığın sönme hızı (1 / sn): ~0,15 sn'de söner (yumuşak ama hızlı).</summary>
        const float KycSonmeHizi = 7f;

        /// <summary>
        /// KysEkranKur'dan (katmanlardan sonra, kartların kabından önce): hareketli katmanları kurar. Alt kap (gölgeler ve
        /// sahne kesitleri) şirket rengi katmanlarının ALTINA, üst kap (ton, ışık, toz) katmanlarla kartların ARASINA girer.
        /// </summary>
        void KycKur()
        {
            KycSifirla();
            if (!kysAktif || kysKok == null || kysTuval == null || kysDoku == null) return;
            kycYer = KycDosya.Yukle();
            kycRastgele = new System.Random();
            // toon: yumuşak parıltılar yerine düz, sert kenarlı diskler (renkleri düz: KycToonSicak / KycToonYagmur)
            var pus = kysToon ? KycToonDisk() : AnaMenuGaraj.Pus;
            var sicak = AnaMenuGorselleri.Parilti;   // yumuşak parıltı (toon'da düz disk beğenilmedi, 14.12)
            Color sicakRenk = kysToon ? KycToonSicak : Color.white;
            var kap = kysSahneKap ?? kysTuval;   // resim katmanlarının kabı (toon'da fırça filtreli kap; orijinalde tuvalin kendisi)

            kycAlt = U.Gecirgen(kap, "kyc-kap");
            kycAlt.SendToBack();   // kabın ilk çocuğu: katmanların altında
            kycUst = U.Gecirgen(kap, "kyc-kap");
            kycTon = U.Gecirgen(kycUst, "kyc-ton");
            // 22.12: akşam / gece iç ışık haritaları (tonun hemen üstünde, lekelerin ve tozun altında); harita yoksa null
            kycIcIsik = ScIcIsikKur(kycTon, KayitlarSahneGorselleri.Onek, "kyc-ic-isik", KycIcIsikRenk);
            KyzKur();   // KANCA: dile / tarihe bağlı yazılar (UiKayitlarYazi.cs): alt kabın ilk çocuğu, kesitlerin ve gölgelerin altında

            var y = kycYer;
            if (y != null && y.anahtarlar != null)
                for (int ai = 0; ai < y.anahtarlar.Length; ai++)
                {
                    var a = y.anahtarlar[ai];
                    if (a == null || !a.Gecerli) continue;
                    // u291: toon'da orta kancada "← Ana menü" etiketi asılı (UiKayitlarSahne.cs > KysAnaMenuYer); oradaki anahtar
                    // takımı kurulmaz (etiketin arkasında görünüyor, tıklaması etiketinkini engelliyordu). Kanca boş kalır, etiket ona asılır.
                    if (kysToon && ai == KysAsiliKanca) continue;
                    // yeni üretim: anahtar takımı (gölgesiyle) ayrı saydam katman, sahnede anahtar yok. Katman dosyası yoksa
                    // (eski üretim: anahtarlar sahne.png'de) eski yöntem: sahneden kesit, yalnız oynarken görünür.
                    var ad = Resources.Load<Texture2D>(KayitlarSahneGorselleri.Onek + "anahtar_" + (ai + 1));
                    if (ad != null)
                    {
                        var ke = U.Gecirgen(kycAlt, "kyc-anahtar-katman");
                        ke.style.backgroundImage = new StyleBackground(ad);
                        kycAnahtarlar.Add(new KycKesitEl { k = a, e = ke, katman = true });
                    }
                    else kycAnahtarlar.Add(new KycKesitEl { k = a, e = ScKesitKur(kycAlt, "kyc-kesit", kysDoku) });
                }
            if (y != null && y.takvim != null && y.takvim.Gecerli) KkvKur(y.takvim);   // KANCA: takvim köşesinin kıvrımı (UiKayitlarKivrim.cs)
            if (y != null && y.panolar != null)
                for (int i = 0; i < y.panolar.Length && i < SaveSystem.SlotCount; i++)
                {
                    var p = y.panolar[i];
                    if (p == null || !p.Gecerli) { kycPanolar.Add(null); continue; }
                    var el = new KycPanoEl { p = p };
                    el.golgeDis = U.Gecirgen(kycAlt, "kyc-golge", "dis");
                    el.golge = U.Gecirgen(kycAlt, "kyc-golge");
                    el.levha = ScKesitKur(kycAlt, "kyc-kesit", kysDoku);
                    if (p.tx1 > p.tx0 && p.ty1 > p.ty0) el.tirnak = ScKesitKur(kycAlt, "kyc-kesit", kysDoku);
                    el.isik = ScLeke(kycUst, "kyc-leke", sicak, sicakRenk);
                    kycPanolar.Add(el);
                }

            // yağmurda duvarda oynayan serin ışık (iki büyük leke), lambanın ışık havuzu, konideki toz, ağızdaki parıltı
            if (KycYagmurIsigi)   // 22.12: kapalı (pencere yok); liste boş kalır, KycCanlandir'daki döngü hiçbir şey yazmaz
                for (int i = 0; i < 2; i++) kycYagmur.Add(ScLeke(kycUst, "kyc-leke", pus, kysToon ? KycToonYagmur : new Color(0.70f, 0.82f, 1f)));
            if (y != null && y.lamba != null && y.lamba.Gecerli && y.lambaHedef != null && y.lambaHedef.Gecerli)
            {
                kycHavuz = ScLeke(kycUst, "kyc-leke", sicak, sicakRenk);
                kycTozKap = U.Gecirgen(kycUst, "kyc-toz");
                UiToz.Kur(kycTozKap, kycToz, KycTozAdet, "kyc-toz-tane");
                kycLamba = ScLeke(kycUst, "kyc-leke", sicak, sicakRenk);
                // tanenin koni eksenine uzaklığı: ağızda dar, duvara doğru genişler ve söner
                var a = y.lamba;
                var b = y.lambaHedef;
                float oran = kysYer != null && kysYer.genislik > 0 ? kysYer.yukseklik / (float)kysYer.genislik : 0.5625f;
                KycTozKutusu(out float kx0, out float ky0, out float kx1, out float ky1);
                kycTozIsik = (tx, ty) =>
                {
                    float px = kx0 + tx * (kx1 - kx0) - a.x, py = (ky0 + ty * (ky1 - ky0) - a.y) * oran;
                    float dx = b.x - a.x, dy = (b.y - a.y) * oran;
                    float l2 = dx * dx + dy * dy;
                    float s = l2 > 1e-6f ? (px * dx + py * dy) / l2 : 0f;
                    if (s < 0f || s > 1f) return 0f;
                    float ex = px - s * dx, ey = py - s * dy;
                    float k = Mathf.Clamp01(1f - Mathf.Sqrt(ex * ex + ey * ey) / (0.016f + 0.085f * s));
                    return k * k * Mathf.Lerp(1f, 0.2f, s);
                };
            }

            KycIsikKur(y, sicak);
            KycAnahtarTikKur(sicak);
            KdkKur(y, sicak);   // KANCA: kasket, pano kâğıtları, sigorta kutusu (UiKayitlarDokunus.cs)

            kysKok.RegisterCallback<PointerMoveEvent>(KycFareOynadi, TrickleDown.TrickleDown);
            kysKok.RegisterCallback<PointerLeaveEvent>(_ => kycFareVar = false);
            kysKok.schedule.Execute(KycCanlandir).Every(ScAdimMs);
        }

        /// <summary>
        /// Anahtar takımlarının tıklama alanları (KycKur'dan): her takımın GÖRÜNEN bölgesi (katmanın üst ~%70'i ve sağ ~%90'ı:
        /// gerisi duvara düşen gölge; eski üretimde kesitin tamamı). Kartların üstündeki ayrı bir kapta (KycYerles öne alır),
        /// karanlık örtünün altında: ışık kapalıyken vurgu da kararır. Fare üstündeyken sıcak nokta imleci ve hafif parıltı.
        /// </summary>
        void KycAnahtarTikKur(Texture2D sicak)
        {
            if (kycAnahtarlar.Count == 0) return;
            kycTikKap = U.Gecirgen(kysTuval, "kyc-kap");
            // u290: askıdaki "← Ana menü" etiketi (UiKayitlarSahne.cs > KysToonUstEsyalar, .kys-asili) anahtarların tıklama alanının
            // ÜSTÜNDE kalsın; yoksa etiketin üst yarısına tıklayınca anahtar sallanıyor, düğme yalnız alt ucundan basılıyordu.
            var asili = kysTuval.Q(className: "kys-asili");
            if (asili != null && asili.parent == kysTuval) kycTikKap.PlaceBehind(asili);
            for (int i = 0; i < kycAnahtarlar.Count; i++)
            {
                var a = kycAnahtarlar[i];
                float g = a.k.x1 - a.k.x0, b = a.k.y1 - a.k.y0;
                var alan = U.El(kycTikKap, "kyc-anahtar", "takim");
                if (a.katman) KsYuzdeYer(alan, a.k.x0 + g * 0.10f, a.k.y0, a.k.x1, a.k.y0 + b * 0.70f);
                else KsYuzdeYer(alan, a.k.x0, a.k.y0, a.k.x1, a.k.y1);
                alan.style.cursor = new StyleCursor(new UnityEngine.UIElements.Cursor { texture = KeImlecDoku(), hotspot = new Vector2(11f, 11f) });
                var vurgu = U.Gecirgen(alan, "kyc-anahtar-vurgu");
                vurgu.style.backgroundImage = new StyleBackground(sicak);
                if (kysToon) vurgu.style.unityBackgroundImageTintColor = KycToonSicak;
                int sira = i;
                alan.RegisterCallback<PointerEnterEvent>(_ => alan.AddToClassList("ust"));
                alan.RegisterCallback<PointerLeaveEvent>(_ => alan.RemoveFromClassList("ust"));
                alan.RegisterCallback<ClickEvent>(ev =>
                {
                    if (ev.button != 0) return;
                    float en = alan.layout.width;
                    KycAnahtarTikla(sira, en > 1f ? ev.localPosition.x / en : 0.5f);
                    ev.StopPropagation();
                });
            }
        }

        /// <summary>
        /// Bir anahtar takımına tıklandı (yer: tıklamanın alandaki yatay yeri, 0 sol – 1 sağ): takım tıklanan yanın tersine
        /// itilir (ortaya yakınsa rastgele yöne), öteki takımlar kanca uzaklığına göre gecikmeyle ve azalarak aynı yöne.
        /// İtiş açısal hız olarak eklenir (ilk genlik ≈ hız / açısal frekans): sallanırken yeniden tıklanırsa üstüne biner.
        /// </summary>
        void KycAnahtarTikla(int sira, float yer)
        {
            if (panoAcik || sira < 0 || sira >= kycAnahtarlar.Count) return;
            // arayüzde artı açı saat yönü: kanca üstte olduğu için anahtarların ucu SOLA gider. Soldan itilen takım sağa (eksi açı).
            float yon = yer < 0.4f ? -1f : yer > 0.6f ? 1f : (kycRastgele != null && kycRastgele.NextDouble() < 0.5 ? -1f : 1f);
            float simdi = Time.unscaledTime;
            float guc = 0.85f + 0.3f * (kycRastgele != null ? (float)kycRastgele.NextDouble() : 0.5f);
            for (int i = 0; i < kycAnahtarlar.Count; i++)
            {
                var a = kycAnahtarlar[i];
                int uzak = Mathf.Abs(i - sira);
                float w = 2f * Mathf.PI * KycAnahtarFrekans;
                a.itisHiz = yon * guc * KycAnahtarGenlik * w * Mathf.Pow(KycAnahtarKomsu, uzak);
                a.itisZamani = simdi + KycAnahtarGecikme * uzak;
            }
            // anahtar şıkırtısı (u248; eskiden Sfx.Para "tink"i alakasızdı). Hafif itişte biraz kısık. Ayarlar > Ses kapalıysa çalmaz.
            KurulumSesleri.Cal("anahtar", 0.75f + 0.25f * Mathf.InverseLerp(0.85f, 1.15f, guc));
        }

        /// <summary>
        /// Her adımda: anahtar takımlarının sönümlü sarkacı (θ'' = −w²θ − (2 / τ)θ'). Bekleyen itiş zamanı gelince hıza eklenir;
        /// açı ve hız çok küçülünce takım tam durur (0: render'daki duruşu; kendiliğinden hareket yok). Adım uzunsa (Düşük
        /// kalite, takılma) küçük alt adımlara bölünür.
        /// </summary>
        void KycAnahtarlariYaz(float simdi, float dt)
        {
            for (int i = 0; i < kycAnahtarlar.Count; i++)
            {
                var a = kycAnahtarlar[i];
                if (a.itisZamani >= 0f && simdi >= a.itisZamani)
                {
                    float sinir = KycAnahtarEnCok * 2f * Mathf.PI * KycAnahtarFrekans;
                    a.hiz = Mathf.Clamp(a.hiz + a.itisHiz, -sinir, sinir);
                    a.itisZamani = -1f;
                }
                if (a.hiz == 0f && a.hedefAci == 0f) continue;   // duruyor
                // her takım biraz farklı tempoda (anahtar sayısı / boyu farklı): birlikte başlayıp yavaşça ayrışırlar
                float w = 2f * Mathf.PI * KycAnahtarFrekans * (0.93f + 0.14f * AmgKarma(i + 3, 12.9898f));
                float kalan = dt;
                while (kalan > 1e-5f)
                {
                    float h = Mathf.Min(kalan, 0.016f);
                    kalan -= h;
                    a.hiz += (-w * w * a.hedefAci - 2f / KycAnahtarSonum * a.hiz) * h;
                    a.hedefAci += a.hiz * h;
                }
                a.hedefAci = Mathf.Clamp(a.hedefAci, -KycAnahtarEnCok, KycAnahtarEnCok);
                if (Mathf.Abs(a.hedefAci) < 0.03f && Mathf.Abs(a.hiz) < 0.6f && a.itisZamani < 0f) { a.hedefAci = 0f; a.hiz = 0f; }
                KycKesitYaz(a, a.hedefAci);
            }
        }

        /// <summary>
        /// Işık anahtarının öğeleri (KycKur'dan). Yamalar alt kapta (sahnenin hemen üstünde, şirket rengi katmanlarının altında);
        /// karanlık örtü, gösterge ışığı ve tıklama alanı en üstteki kapta (kycTepe; kartların da üstünde: KycYerles öne alır).
        /// Yerleşimde anahtar yoksa (eski yerlesim.json) hiçbiri kurulmaz: oda hep aydınlık.
        /// </summary>
        void KycIsikKur(KycYerler y, Texture2D sicak)
        {
            kycIsikSev = kycIsikKapali ? 0f : 1f;
            kycIsikBas = -100f;
            if (y == null || y.isikAnahtari == null || !y.isikAnahtari.Gecerli) return;
            kycIsikKolYama = KycYamaKur(KayitlarSahneGorselleri.Onek + "yama_anahtar_kapali", y.anahtarYama);
            kycIsikLambaYama = KycYamaKur(KayitlarSahneGorselleri.Onek + "yama_lamba_sonuk", y.lambaYama);

            kycTepe = U.Gecirgen(kysTuval, "kyc-kap");
            kycIsikOrtu = U.Gecirgen(kycTepe, "kyc-ortu");
            kycIsikOrtu.style.backgroundImage = new StyleBackground(kysToon ? KycOrtuDokuToon() : KycOrtuDoku());
            if (y.gosterge != null && y.gosterge.Gecerli)
            {
                // gösterge penceresi var (yeni üretim): LED hep yanar (yeşil / turuncu); örtünün ÜSTÜNDE: karanlıkta da parlak
                // toon (15.12, "anahtarın çevresinde büyük turuncu / yeşil daire"): duvara sızan büyük ışık yok, yalnız LED'in
                // hemen çevresinde küçük, ince, yumuşak bir ışıma (sert disk değil). Klasik aynı.
                if (!kysToon) kycLedSizma = ScLeke(kycTepe, "kyc-leke", AnaMenuGaraj.Pus, KycLedYesil);
                kycLedHale = ScLeke(kycTepe, "kyc-leke", AnaMenuGaraj.Pus, KycLedYesil);
                kycLed = U.Gecirgen(kycTepe, "kyc-led");
                U.Gecirgen(kycLed, "kyc-led-ic");
            }
            else kycIsikNeon = ScLeke(kycTepe, "kyc-leke", sicak, new Color(1f, 0.52f, 0.18f));   // eski üretim: kolun üstünde turuncu parıltı (toon'da küçük ve soluk: KycYerles / KycIsikYaz)

            // tıklama alanı: anahtar kutusu, çevresinde küçük payla (yüzdeyle: tuvalle birlikte ölçeklenir)
            var a = y.isikAnahtari;
            float pg = (a.x1 - a.x0) * 0.18f, py = (a.y1 - a.y0) * 0.12f;
            kycIsikSicak = U.El(kycTepe, "kyc-anahtar");
            KsYuzdeYer(kycIsikSicak, a.x0 - pg, a.y0 - py, a.x1 + pg, a.y1 + py);
            kycIsikSicak.style.cursor = new StyleCursor(new UnityEngine.UIElements.Cursor { texture = KeImlecDoku(), hotspot = new Vector2(11f, 11f) });
            var vurgu = U.Gecirgen(kycIsikSicak, "kyc-anahtar-vurgu");
            vurgu.style.backgroundImage = new StyleBackground(sicak);
            if (kysToon) vurgu.style.unityBackgroundImageTintColor = KycToonSicak;
            var alan = kycIsikSicak;
            alan.RegisterCallback<PointerEnterEvent>(_ => alan.AddToClassList("ust"));
            alan.RegisterCallback<PointerLeaveEvent>(_ => alan.RemoveFromClassList("ust"));
            alan.RegisterCallback<ClickEvent>(ev => { if (ev.button == 0) { KycIsikTikla(); ev.StopPropagation(); } });

            // ekran ışık kapalıyken açıldıysa (oturumda daha önce kapatılmış): ilk karede karanlık
            ScOpak(kycIsikOrtu, 1f - kycIsikSev);
            ScOpak(kycIsikKolYama, kycIsikKapali ? 1f : 0f);
            ScOpak(kycIsikLambaYama, 1f - kycIsikSev);
            KycLedYaz(1f - kycIsikSev);
        }

        /// <summary>
        /// Gösterge LED'i: k = karanlık (0 ışık açık: yeşil, 1 kapalı: turuncu; arası geçiş). Çekirdek hep görünür; hale ve
        /// duvara sızan ışık turuncuda daha güçlü (karanlıkta anahtar bulunsun). Yalnız değişince yazar.
        /// </summary>
        void KycLedYaz(float k)
        {
            if (kycLed == null || Mathf.Abs(k - kycLedYazilan) < 0.004f) return;
            kycLedYazilan = k;
            Color renk = Color.Lerp(KycLedYesil, KycLedTuruncu, k);
            kycLed.style.backgroundColor = renk;
            kycLed.style.borderTopColor = kycLed.style.borderBottomColor = kycLed.style.borderLeftColor =
                kycLed.style.borderRightColor = new Color(renk.r * 0.55f, renk.g * 0.55f, renk.b * 0.45f, 0.85f);
            if (kycLed.childCount > 0)
                kycLed[0].style.backgroundColor = Color.Lerp(KycLedYesilIc, KycLedTuruncuIc, k) * new Color(1f, 1f, 1f, 0.85f);
            kycLedHale.style.unityBackgroundImageTintColor = renk;
            if (kycLedSizma != null) kycLedSizma.style.unityBackgroundImageTintColor = renk;
            ScOpak(kycLed, 1f);
            // toon: hale küçük (KycYerles) ve opaklığı yarı; sızma yok
            ScOpak(kycLedHale, Mathf.Lerp(0.34f, 0.62f, k) * (kysToon ? 0.5f : 1f));
            if (kycLedSizma != null) ScOpak(kycLedSizma, Mathf.Lerp(0.035f, 0.13f, k));
        }

        /// <summary>Işık kapalıyken görünen yama (Resources'taki resim; yoksa ya da yeri yazılmamışsa null: yama çizilmez).</summary>
        VisualElement KycYamaKur(string yol, KsAlan alan)
        {
            if (alan == null || alan.x1 - alan.x0 < 0.001f || alan.y1 - alan.y0 < 0.001f) return null;
            var doku = Resources.Load<Texture2D>(yol);
            if (doku == null) return null;   // henüz render edilmedi (Kurye Tycoon > Blender > Kayıtlar sahnesini üret)
            var e = U.Gecirgen(kycAlt, "kyc-yama");
            e.style.backgroundImage = new StyleBackground(doku);
            KsYuzdeYer(e, alan.x0, alan.y0, alan.x1, alan.y1);
            return e;
        }

        /// <summary>Anahtara tıklandı: ışık söner / yanar, anahtar tıkı çalar, kol hemen öteki yana yatar.</summary>
        void KycIsikTikla()
        {
            if (panoAcik || !MasaTikSerbest()) return;   // çift tık iki kez çevirmesin
            kycIsikKapali = !kycIsikKapali;
            kycIsikBas = Time.unscaledTime;
            KurulumSesleri.Cal("tik");
            ScOpak(kycIsikKolYama, kycIsikKapali ? 1f : 0f);
        }

        /// <summary>
        /// Her adımda: oda ışığının seviyesi (kapanırken hızla ama yumuşak söner; açılırken floresan gibi kısa titreyip yanar:
        /// AmgYanma) ve ona bağlı öğeler. Dönüş: seviye (0–1); lambanın parıltısı, ışık havuzu ve tozu bununla çarpılır.
        /// </summary>
        float KycIsikYaz(float simdi, float dt)
        {
            if (kycIsikKapali) kycIsikSev = Mathf.MoveTowards(kycIsikSev, 0f, dt * KycSonmeHizi);
            else kycIsikSev = Mathf.Clamp01(AmgYanma(simdi - kycIsikBas));   // tıklanmadıysa (kycIsikBas çok eski) tam yanık
            if (kycTepe == null) return 1f;
            float kar = 1f - kycIsikSev;
            ScOpak(kycIsikOrtu, kar);
            ScOpak(kycIsikLambaYama, kar);
            // anahtarın gösterge ışığı: yalnız ışık kapalıyken, çok hafif nefes alır (karanlıkta anahtar bulunsun)
            ScOpak(kycIsikNeon, kycIsikKapali ? kar * (0.5f + 0.08f * Mathf.Sin(simdi * 2.4f)) * (kysToon ? 0.5f : 1f) : 0f);   // toon: yarı opak
            KycLedYaz(kar);
            return kycIsikSev;
        }

        /// <summary>
        /// Karanlık örtü: koyu lacivert, alfası yere göre değişen küçük doku (tuvale gerilir; çift doğrusal süzme yumuşatır).
        /// Kenarlar koyu (~0,95); üç kâğıdın olduğu orta bölüm daha saydam (~0,55: kartlar okunur) ve sol üstten sağ alta inen
        /// soluk bir ışık şeridi (aralık kapıdan giren soğuk ışık).
        /// </summary>
        static Texture2D KycOrtuDoku()
        {
            if (kycOrtuDoku != null) return kycOrtuDoku;
            const int w = 64, h = 36;
            kycOrtuDoku = new Texture2D(w, h, TextureFormat.RGBA32, false)
            {
                name = "Kayitlar_karanlik_ortu",
                wrapMode = TextureWrapMode.Clamp,
                filterMode = FilterMode.Bilinear,
                hideFlags = HideFlags.DontSave,
            };
            var px = new Color32[w * h];
            for (int y = 0; y < h; y++)
            {
                float v = 1f - (y + 0.5f) / h;   // 0 üst, 1 alt (dokunun ilk satırı alttadır)
                for (int x = 0; x < w; x++)
                {
                    float u = (x + 0.5f) / w;
                    float dx = (u - 0.49f) / 0.50f, dy = (v - 0.50f) / 0.42f;
                    float orta = Mathf.Exp(-0.5f * (dx * dx + dy * dy));
                    float s = (v - (0.12f + 0.80f * u)) / 0.17f;
                    float serit = Mathf.Exp(-s * s) * (1f - 0.6f * u);
                    float a = Mathf.Clamp(0.95f - 0.40f * orta - 0.08f * serit, 0.52f, 0.97f);
                    px[y * w + x] = new Color32(9, 15, 38, (byte)Mathf.RoundToInt(a * 255f));
                }
            }
            kycOrtuDoku.SetPixels32(px);
            kycOrtuDoku.Apply(false, true);
            return kycOrtuDoku;
        }

        /// <summary>
        /// Karanlık örtünün toon hâli: aynı dağılım (kenarlar koyu, kâğıtların olduğu orta daha saydam, sol üstten inen ışık şeridi)
        /// ama alfa ÜÇ düz kademeye indirilmiş ve doku büyük (256×144; çift doğrusal süzme yalnız kademe sınırını yumuşatır):
        /// karanlıkta oda sert sınırlı lacivert bölgelere ayrılır (toon gece), yumuşak geçiş yok. Renk toon gece laciverdi.
        /// </summary>
        static Texture2D KycOrtuDokuToon()
        {
            if (kycOrtuDokuToon != null) return kycOrtuDokuToon;
            const int w = 256, h = 144;
            kycOrtuDokuToon = new Texture2D(w, h, TextureFormat.RGBA32, false)
            {
                name = "Kayitlar_karanlik_ortu_toon",   // dil:yok
                wrapMode = TextureWrapMode.Clamp,
                filterMode = FilterMode.Bilinear,
                hideFlags = HideFlags.DontSave,
            };
            var px = new Color32[w * h];
            for (int y = 0; y < h; y++)
            {
                float v = 1f - (y + 0.5f) / h;   // 0 üst, 1 alt (dokunun ilk satırı alttadır)
                for (int x = 0; x < w; x++)
                {
                    float u = (x + 0.5f) / w;
                    float dx = (u - 0.49f) / 0.50f, dy = (v - 0.50f) / 0.42f;
                    float orta = Mathf.Exp(-0.5f * (dx * dx + dy * dy));
                    float s = (v - (0.12f + 0.80f * u)) / 0.17f;
                    float serit = Mathf.Exp(-s * s) * (1f - 0.6f * u);
                    float a = Mathf.Clamp(0.95f - 0.40f * orta - 0.08f * serit, 0.52f, 0.97f);
                    a = a < 0.66f ? 0.56f : a < 0.82f ? 0.74f : 0.90f;   // üç düz kademe
                    px[y * w + x] = new Color32(KycToonGece.r, KycToonGece.g, KycToonGece.b, (byte)Mathf.RoundToInt(a * 255f));
                }
            }
            kycOrtuDokuToon.SetPixels32(px);
            kycOrtuDokuToon.Apply(false, true);
            return kycOrtuDokuToon;
        }

        /// <summary>Toz kabının resimdeki kutusu (0–1): lambanın ağzından ışığın baktığı noktaya, yanlarda payla.</summary>
        void KycTozKutusu(out float x0, out float y0, out float x1, out float y1)
        {
            var a = kycYer.lamba;
            var b = kycYer.lambaHedef;
            x0 = Mathf.Clamp01(Mathf.Min(a.x, b.x) - 0.05f);
            x1 = Mathf.Clamp01(Mathf.Max(a.x, b.x) + 0.05f);
            y0 = Mathf.Clamp01(Mathf.Min(a.y, b.y) - 0.01f);
            y1 = Mathf.Clamp01(Mathf.Max(a.y, b.y));
        }

        /// <summary>Farenin tuvaldeki yeri (piksel; panoların üstünde mi diye KycCanlandir bakar). Düğmelerin üstündeyken de gelir.</summary>
        void KycFareOynadi(PointerMoveEvent e)
        {
            if (kysTuval == null) return;
            kycFare = kysTuval.WorldToLocal((Vector2)e.position);
            kycFareVar = true;
        }

        /// <summary>
        /// KysKartYerles'in sonunda (ekran boyu değişti ya da kartlar yeniden kuruldu): yeri sabit öğeler (kesitler, gölgeler,
        /// parıltılar, toz kabı) tuvalin yeni boyuna oturur; kartların ölçeği yeniden yazıldığı için öne gelme baştan uygulanır.
        /// </summary>
        void KycYerles()
        {
            if (kycUst == null || kysDg < 2f || kysDy < 2f) return;
            float dg = kysDg, dy = kysDy;
            foreach (var a in kycAnahtarlar)
            {
                if (!a.katman) { ScKesitYerles(a.e, a.k.x0, a.k.y0, a.k.x1, a.k.y1, a.k.px, a.k.py, dg, dy); continue; }
                // saydam katman: dikdörtgenine gerilir, kancanın çevresinde döner
                float sol = a.k.x0 * dg, ust = a.k.y0 * dy;
                a.e.style.left = sol;
                a.e.style.top = ust;
                a.e.style.width = (a.k.x1 - a.k.x0) * dg;
                a.e.style.height = (a.k.y1 - a.k.y0) * dy;
                a.e.style.transformOrigin = new TransformOrigin(a.k.px * dg - sol, a.k.py * dy - ust, 0f);
            }
            KkvYerles(dg, dy);   // KANCA: takvim köşesinin kıvrımı
            foreach (var el in kycPanolar)
            {
                if (el == null) continue;
                var p = el.p;
                float kose = p.kose * dg, pm = p.m * dg;
                ScKesitYerles(el.levha, p.x0, p.y0, p.x1, p.y1, p.px, p.py, dg, dy);
                el.levha.style.borderTopLeftRadius = el.levha.style.borderTopRightRadius = kose;
                el.levha.style.borderBottomLeftRadius = el.levha.style.borderBottomRightRadius = kose;
                if (el.tirnak != null) ScKesitYerles(el.tirnak, p.tx0, p.ty0, p.tx1, p.ty1, p.px, p.py, dg, dy);
                foreach (var g in new[] { el.golge, el.golgeDis })
                {
                    g.style.left = p.x0 * dg;
                    g.style.top = p.y0 * dy;
                    g.style.width = (p.x1 - p.x0) * dg;
                    g.style.height = (p.y1 - p.y0) * dy;
                    g.style.borderTopLeftRadius = g.style.borderTopRightRadius = g.style.borderBottomLeftRadius = g.style.borderBottomRightRadius = kose;
                    g.style.transformOrigin = new TransformOrigin((p.px - p.x0) * dg, (p.py - p.y0) * dy, 0f);
                }
                ScKoy(el.isik, p.kx * dg, p.ky * dy, 0.46f * pm, 0.26f * pm);
                el.yazilan = -1f;   // kartın ölçeği KysKartYerles'te sıfırlandı: yeniden yaz
            }
            if (kycLamba != null)
            {
                var a = kycYer.lamba;
                var b = kycYer.lambaHedef;
                float pm = a.m * dg;
                ScKoy(kycLamba, a.x * dg, a.y * dy, 0.44f * pm, 0.44f * pm);
                ScKoy(kycHavuz, Mathf.Lerp(a.x, b.x, 0.62f) * dg, Mathf.Lerp(a.y, b.y, 0.62f) * dy, 1.15f * pm, 1.0f * pm);
                KycTozKutusu(out float x0, out float y0, out float x1, out float y1);
                kycTozKap.style.left = x0 * dg;
                kycTozKap.style.top = y0 * dy;
                kycTozKap.style.width = (x1 - x0) * dg;
                kycTozKap.style.height = (y1 - y0) * dy;
            }
            for (int i = 0; i < kycYagmur.Count; i++)
                ScKoy(kycYagmur[i], (0.22f + 0.5f * i) * dg, (0.30f + 0.12f * i) * dy, 0.62f * dg, 0.8f * dy);
            if (kycTikKap != null)
            {
                // anahtarların tıklama alanları kartların kabının üstünde, karanlık örtünün (kycTepe) hemen altında durmalı
                int hedef = kysTuval.childCount - 1 - (kycTepe != null ? 1 : 0);
                if (kysTuval.IndexOf(kycTikKap) != hedef)
                {
                    kycTikKap.BringToFront();
                    if (kycTepe != null) kycTepe.BringToFront();
                }
            }
            if (kycTepe != null)
            {
                // karanlık örtü kartların da üstünde olmalı (kartların kabı KycKur'dan sonra eklenir): en öne al
                if (kysTuval.IndexOf(kycTepe) != kysTuval.childCount - 1) kycTepe.BringToFront();
                var a = kycYer.isikAnahtari;
                float boy = (a.x1 - a.x0) * dg * (kysToon ? 0.25f : 0.9f);   // toon: anahtarın hemen çevresinde küçük ışıma
                ScKoy(kycIsikNeon, a.px * dg, a.py * dy, boy, boy);
                if (kycLed != null)
                {
                    // LED: gösterge penceresinin dikdörtgeni (oval); hale ve sızma ödül duvarındaki oranlarla (metre × m × tuval eni)
                    var gs = kycYer.gosterge;
                    float gx = (gs.x0 + gs.x1) * 0.5f * dg, gy = (gs.y0 + gs.y1) * 0.5f * dy;
                    float gen = (gs.x1 - gs.x0) * dg, gboy = (gs.y1 - gs.y0) * dy;
                    float pm = (a.x1 - a.x0) * dg / 0.08f;   // anahtar kutusu 8 cm: 1 metrenin pikseli
                    ScKoy(kycLed, gx, gy, gen, gboy);
                    kycLed.style.borderTopLeftRadius = kycLed.style.borderTopRightRadius =
                        kycLed.style.borderBottomLeftRadius = kycLed.style.borderBottomRightRadius = gboy * 0.5f;
                    if (kysToon)
                    {
                        // toon: yalnız LED'in hemen çevresinde ince ışıma (eski sızmanın çapının ~%25'i; LED'den biraz büyük)
                        ScKoy(kycLedHale, gx, gy, Mathf.Max(gen * 1.8f, Mathf.Max(11f, 0.055f * pm)), Mathf.Max(gboy * 2.2f, Mathf.Max(10f, 0.050f * pm)));
                    }
                    else
                    {
                        ScKoy(kycLedHale, gx, gy, Mathf.Max(16f, 0.060f * pm), Mathf.Max(12f, 0.044f * pm));
                        ScKoy(kycLedSizma, gx, gy + 0.01f * pm, Mathf.Max(44f, 0.22f * pm), Mathf.Max(40f, 0.20f * pm));
                    }
                }
            }
            KyzYerles();   // KANCA: yazıların kabı tuvalin yeni enine ölçeklenir (UiKayitlarYazi.cs)
            KdkYerles(dg, dy);   // KANCA: kasket, pano kâğıtları, kıvılcım (UiKayitlarDokunus.cs)
            KycPanolariYaz(true);
        }

        /// <summary>KysSifirla'dan (ve KycKur'un başında): öğeler ekranla birlikte gitti.</summary>
        void KycSifirla()
        {
            kycYer = null;
            kycAlt = kycUst = kycTon = kycLamba = kycHavuz = kycTozKap = null;
            kycIcIsik = null;
            kycDonem = AnaMenuIsik.Donem.Ogle;
            kycTepe = kycIsikOrtu = kycIsikNeon = kycIsikSicak = kycIsikKolYama = kycIsikLambaYama = null;
            kycTikKap = null;
            kycLed = kycLedHale = kycLedSizma = null;
            kycLedYazilan = -1f;
            kycIsikSev = kycIsikKapali ? 0f : 1f;   // kycIsikKapali statik: ekran yeniden kurulunca da hatırlanır
            kycIsikBas = -100f;
            kycToz.Clear();
            kycYagmur.Clear();
            kycAnahtarlar.Clear();
            KkvSifirla();   // KANCA: takvim köşesinin kıvrımı (UiKayitlarKivrim.cs)
            KdkSifirla();   // KANCA: kasket, pano kâğıtları, sigorta kutusu (UiKayitlarDokunus.cs)
            kycPanolar.Clear();
            kycTozIsik = null;
            kycFareVar = kycAcik = kycAtla = kycKaranlik = false;
            kycSon = kycKontrol = kycYagmurSev = kycYagmurHedef = kycRuzgar = 0f;
            KyzSifirla();   // KANCA: yazılar (UiKayitlarYazi.cs)
        }

        /// <summary>Her ~33 ms; yalnız Kayıtlı oyunlar ekranı açıkken iş yapar.</summary>
        void KycCanlandir()
        {
            if (!kysAktif || kycUst == null || kysDg < 2f || kysDy < 2f) return;
            if (anaEkran != AnaEkran.Kayitlar)
            {
                kycAcik = false; kycFareVar = false;
                if (kysToon) FircaFiltre.Kaldir(kysFiltreKap);   // ekran görünmüyor: filtre boşa çalışmasın
                return;
            }
            float simdi = Time.unscaledTime;
            // toon: render tuvaline (kartlara / yazılara değil) fırça filtresi; kendi içinde 6/sn kaynatır, kapalıysa söker
            if (kysToon) FircaFiltre.Uygula(kysFiltreKap, simdi);   // ekran boyundaki kap (sahne kabı onun içinde)
            if (!kycAcik)
            {
                // ekran yeni açıldı: hava / dönem hemen okunur (anahtarlar kendiliğinden sallanmaz: yalnız tıklanınca)
                kycAcik = true;
                kycSon = 0f;
                kycKontrol = 0f;
                KkvBekle(simdi);
                KdkBekle(simdi);
            }
            kycAtla = !kycAtla;
            bool dusuk = ScDusuk;
            if (dusuk && kycAtla) return;
            float dt = kycSon > 0f ? Mathf.Clamp(simdi - kycSon, 0f, 0.2f) : 0f;
            kycSon = simdi;

            if (simdi >= kycKontrol)
            {
                // saniyede bir: günün dönemi (ton, lambanın gücü) ve hava (yağmur ışığı, rüzgârda daha sık kıpırtı)
                kycKontrol = simdi + 1f;
                var donem = AnaMenuIsik.SimdikiDonem();
                var g = AnaMenuIsik.Coz(donem, AnaMenuIsik.SimdikiHava());
                kycKaranlik = donem == AnaMenuIsik.Donem.Aksam || donem == AnaMenuIsik.Donem.Gece;
                kycYagmurHedef = dusuk ? 0f : g.yagmur;
                kycRuzgar = g.ruzgar;
                kycDonem = donem;
                // 22.12: haritalar varsa akşam / gece düz ton yok (bütün resmi aynı oranda solduruyordu); haritalar boyar
                if (kycIcIsik != null && ScIcIsikDonemi(donem)) kycTon.style.backgroundColor = new Color(1f, 1f, 1f, 0f);
                else kycTon.style.backgroundColor = kysToon ? KycToonDonemTonu(donem) : ScDonemTonu(donem);
                KyzGunKontrol();   // KANCA: gün değiştiyse takvim yeniden çizilir (UiKayitlarYazi.cs)
            }

            // fare hangi panonun üstünde (levha ve klipsin kolu); rozet panosu açıkken hiçbiri
            int ustunde = -1;
            if (kycFareVar && !panoAcik)
            {
                float fx = kycFare.x / kysDg, fy = kycFare.y / kysDy;
                for (int i = 0; i < kycPanolar.Count; i++)
                {
                    var el = kycPanolar[i];
                    if (el != null && fx >= el.p.x0 && fx <= el.p.x1 && fy >= el.p.py && fy <= el.p.y1) { ustunde = i; break; }
                }
            }
            for (int i = 0; i < kycPanolar.Count; i++)
                if (kycPanolar[i] != null) kycPanolar[i].sev = Mathf.MoveTowards(kycPanolar[i].sev, i == ustunde ? 1f : 0f, dt * KycGecisHizi);
            KycPanolariYaz(false);
            // oda ışığı (duvardaki anahtar): 1 yanık, 0 sönük; sönükken lamba, ışık havuzu ve toz kapanır, klips ışığı kısılır
            float oda = KycIsikYaz(simdi, dt);
            // 22.12: iç ışık haritaları: oda ışığı kapalıyken ikisi de söner (lamba sönük; karanlık örtü zaten var)
            ScIcIsikYaz(kycIcIsik, kycDonem, dt, KycIcIsikAksam, KycIcIsikGece, oda, oda);
            foreach (var el in kycPanolar)
                if (el != null) ScOpak(el.isik, el.sev <= 0f ? 0f : KycKlipsIsik * Mathf.SmoothStep(0f, 1f, el.sev) * (0.96f + 0.04f * Mathf.Sin(simdi * 2.2f)) * (0.35f + 0.65f * oda));

            // lamba: yavaş nefes ve çok hafif titreme (ana menüdeki masa lambası gibi); karanlıkta biraz daha güçlü
            float nefes = Mathf.Sin(simdi * 0.8f), titreme = Mathf.PerlinNoise(simdi * 6f, 1.3f) - 0.5f;
            float guc = (kycKaranlik ? 1.25f : 1f) * oda;
            ScOpak(kycLamba, (0.15f + 0.035f * nefes + 0.03f * titreme) * guc);
            ScOpak(kycHavuz, (0.05f + 0.014f * Mathf.Sin(simdi * 0.8f - 0.6f) + 0.01f * titreme) * guc);
            if (kycTozKap != null)
                UiToz.Yaz(kycTozKap, kycToz, simdi, kycTozIsik, (0.8f + 0.2f * nefes) * guc, 307, dusuk ? KycTozAdet / 2 : -1);

            // yağmur: duvarda serin, oynak ışık
            kycYagmurSev = Mathf.MoveTowards(kycYagmurSev, kycYagmurHedef, dt * 0.5f);
            for (int i = 0; i < kycYagmur.Count; i++)
                ScOpak(kycYagmur[i], kycYagmurSev <= 0.01f ? 0f
                    : kycYagmurSev * 0.06f * (0.35f + 0.65f * Mathf.PerlinNoise(simdi * 1.3f, 3.7f + i * 5.1f)));

            // anahtarlar: yalnız tıklanınca sallanır (sönümlü sarkaç); tıklanmadıkça render'daki duruşlarında sabit
            KycAnahtarlariYaz(simdi, dt);
            // takvim: sayfanın sağ alt köşesi ara sıra hava akımıyla kıvrılıp kalkar (seyrek, yavaş; UiKayitlarKivrim.cs)
            KkvCanlandir(simdi, kycRuzgar);
            // kasket sarkacı, dokunulan kâğıtlar, sigorta kutusunun kıvılcımı (UiKayitlarDokunus.cs)
            KdkCanlandir(simdi, dt, oda);
        }

        /// <summary>Kesiti açısıyla döndürür (derece); açı sıfıra inince kesit gizlenir (altındaki resim aynısı: dikiş kalmaz).</summary>
        static void KycKesitYaz(KycKesitEl k, float aci)
        {
            if (k == null || k.e == null) return;
            if (Mathf.Abs(aci) < 0.01f) aci = 0f;
            if (aci == k.aci) return;
            k.aci = aci;
            if (k.katman) { k.e.style.rotate = new Rotate(new Angle(aci, AngleUnit.Degree)); return; }   // katman hep görünür
            ScOpak(k.e, aci == 0f ? 0f : 1f);
            if (aci != 0f) k.e.style.rotate = new Rotate(new Angle(aci, AngleUnit.Degree));
        }

        /// <summary>
        /// Panoların öne gelmesi: levha ve tırnak kesitleri, gölgeler, o yuvanın şirket rengi katmanları ve kartı çivinin
        /// çevresinde birlikte büyür (hepsi aynı noktaya göre: üst üste kalırlar). Yalnız değişince yazar; zorla: hepsini baştan.
        /// </summary>
        void KycPanolariYaz(bool zorla)
        {
            if (kysYer == null || kysDg < 2f || kysDy < 2f) return;
            for (int i = 0; i < kycPanolar.Count; i++)
            {
                var el = kycPanolar[i];
                if (el == null) continue;
                float e = Mathf.SmoothStep(0f, 1f, el.sev);
                if (!zorla && Mathf.Abs(e - el.yazilan) < 0.0005f) continue;
                el.yazilan = e;
                var p = el.p;
                float f = 1f + KycBuyume * e;
                float Px = p.px * kysDg, Py = p.py * kysDy;
                var olcek = new Scale(new Vector3(f, f, 1f));
                bool acik = e > 0f;

                // levha ve tırnak (dönüşüm noktaları çivide: ScKesitYerles), gölgeler (biraz aşağıda ve sağda: ışık soldan, üstten)
                ScOpak(el.levha, acik ? 1f : 0f);
                ScOpak(el.tirnak, acik ? 1f : 0f);
                ScOpak(el.golge, KycGolgeIc * e);
                ScOpak(el.golgeDis, KycGolgeDis * e);
                if (acik)
                {
                    float kay = p.m * kysDg * 0.012f * e;   // gölgenin kayması: ~1,2 cm
                    el.levha.style.scale = olcek;
                    if (el.tirnak != null) el.tirnak.style.scale = olcek;
                    el.golge.style.scale = olcek;
                    el.golge.style.translate = new Translate(kay * 0.45f, kay);
                    el.golgeDis.style.scale = new Scale(new Vector3(f * 1.012f, f * 1.008f, 1f));
                    el.golgeDis.style.translate = new Translate(kay * 0.8f, kay * 1.9f);
                }

                // şirket rengi katmanları (dönüşüm noktası kendi ortası: çiviye göre büyüme = ölçek + kaydırma)
                for (int n = 0; n < kysKatmanEl.Count; n++)
                {
                    var b = kysKatmanBilgi[n];
                    if (b.yuva != i) continue;
                    var ke = kysKatmanEl[n];
                    if (!acik) { ke.style.scale = StyleKeyword.Null; ke.style.translate = StyleKeyword.Null; continue; }
                    float cx = (b.x0 + b.x1) * 0.5f * kysDg, cy = (b.y0 + b.y1) * 0.5f * kysDy;
                    ke.style.scale = olcek;
                    ke.style.translate = new Translate((cx - Px) * (f - 1f), (cy - Py) * (f - 1f));
                }

                // kart (dönüşüm noktası sol üst köşesi; kendi ölçeği KysKartYerles'teki gibi kâğıdın eninden)
                var kart = i < kysKartlar.Length ? kysKartlar[i] : null;
                if (kart == null || i >= kysYer.yuvalar.Length) continue;
                var k = kysYer.yuvalar[i];
                float pg = (k.x1 - k.x0) * kysDg;
                if (pg < 1f) continue;
                float s = pg / Mathf.Clamp(pg, KysTasarimEnAz, KysTasarimG);
                kart.style.scale = new Scale(new Vector3(s * f, s * f, 1f));
                if (acik) kart.style.translate = new Translate((k.x0 * kysDg - Px) * (f - 1f), (k.y0 * kysDy - Py) * (f - 1f));
                else kart.style.translate = StyleKeyword.Null;
            }
        }
    }
}
