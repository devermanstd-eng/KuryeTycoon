using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Bir kayıt yuvasının sahnedeki klips panosu: kâğıdın (x0..y1) ve kâğıda basılı bandın (bx0..by1) resimdeki yeri (0–1;
    /// x sağa, y aşağı). r, g, b: bandın ışığı (ana katmanın o bölgedeki parlaklığı; bant yazısı ikincil renk × bu ışık).
    /// </summary>
    [Serializable]
    public class KysYuva { public float x0, y0, x1, y1, bx0, by0, bx1, by1; public float r = 1f, g = 1f, b = 1f; }

    /// <summary>Yuvanın şirket rengine boyanan katmanı: katman_&lt;kod&gt;.png, yuva 0 tabanlı, renk 0 = ana / 1 = ikincil, sahne.png içindeki yeri (0–1).</summary>
    [Serializable]
    public class KysKatman { public string kod; public int yuva, renk; public float x0, y0, x1, y1; }

    /// <summary>
    /// Kayıtlı oyunlar sahnesinin yerleşimi (Resources/UI/Kayitlar/yerlesim.json). Dosyayı Blender betiği
    /// (Tools/Blender/kayitlar_sahne.py) yazar: kâğıtların yeri kameradan, katmanların yeri maskenin kırpıldığı dikdörtgenden.
    /// Dosya yoksa ya da yuva sayısı tutmuyorsa Yukle null döner (ekran eski görünümle kurulur).
    /// </summary>
    [Serializable]
    public class KayitlarSahneYerlesim
    {
        public int surum, genislik, yukseklik;
        /// <summary>Pencere oranı resimden farklıyken taşan kısmın ne kadarı soldan / üstten kırpılır (0–1).</summary>
        public float hizaX = 0.5f, hizaY = 0.25f;
        /// <summary>Her pencere oranında görünmesi gereken alan (üç klips pano).</summary>
        public KsAlan guvenli;
        public KysYuva[] yuvalar;
        public KysKatman[] katmanlar;

        public static KayitlarSahneYerlesim Yukle()
        {
            var ta = Resources.Load<TextAsset>(KayitlarSahneGorselleri.Onek + "yerlesim");   // seçili stilin klasöründen (orijinal / toon)
            if (ta == null) return null;
            KayitlarSahneYerlesim y;
            try { y = JsonUtility.FromJson<KayitlarSahneYerlesim>(ta.text); }
            catch (Exception ex) { Debug.LogWarning("Kayıtlar sahnesi: yerlesim.json okunamadı, eski görünüm: " + ex.Message); return null; }   // dil:yok
            if (y == null || y.yuvalar == null || y.yuvalar.Length < SaveSystem.SlotCount)
            {
                Debug.LogWarning("Kayıtlar sahnesi: yerlesim.json'da " + SaveSystem.SlotCount + " yuva yok, eski görünüm.");   // dil:yok
                return null;
            }
            for (int i = 0; i < SaveSystem.SlotCount; i++)
            {
                var k = y.yuvalar[i];
                if (k == null || k.x1 - k.x0 < 0.01f || k.y1 - k.y0 < 0.01f)
                {
                    Debug.LogWarning("Kayıtlar sahnesi: yerlesim.json'da " + (i + 1) + ". yuvanın kâğıdı geçersiz, eski görünüm.");   // dil:yok
                    return null;
                }
            }
            if (y.katmanlar == null) y.katmanlar = new KysKatman[0];
            if (y.guvenli == null || y.guvenli.x1 <= y.guvenli.x0 || y.guvenli.y1 <= y.guvenli.y0)
            {
                // eski / eksik dosya: güvenli alan kâğıtların kapsadığı dikdörtgen, küçük payla
                var g = new KsAlan { x0 = 1f, y0 = 1f, x1 = 0f, y1 = 0f };
                for (int i = 0; i < SaveSystem.SlotCount; i++)
                {
                    var k = y.yuvalar[i];
                    g.x0 = Mathf.Min(g.x0, k.x0 - 0.02f); g.y0 = Mathf.Min(g.y0, k.y0 - 0.09f);
                    g.x1 = Mathf.Max(g.x1, k.x1 + 0.02f); g.y1 = Mathf.Max(g.y1, k.y1 + 0.04f);
                }
                y.guvenli = g;
            }
            y.hizaX = Mathf.Clamp01(y.hizaX);
            y.hizaY = Mathf.Clamp01(y.hizaY);
            return y;
        }
    }

    /// <summary>
    /// "Kayıtlı oyunlar" ekranının sahnesi: Resources/UI/Kayitlar/sahne.png (garajın bir köşesi: ahşap panoda üç klips pano,
    /// 1920×1080), yuva başına şirket rengine boyanan katman_yuva&lt;N&gt;_ana / _ikincil.png ve yerlesim.json. Unity'de
    /// Kurye Tycoon > Blender > Kayıtlar sahnesini üret (Tools/Blender/kayitlar_sahne.py). sahne.png, yerleşim ya da stil
    /// (Resources/UI/Arayuz/KayitlarSahne.uss) yoksa Aktif false: ekran bugünkü cam kartlarla kurulur.
    /// </summary>
    /// <remarks>
    /// TOON DENEMESİ (toon turu): toon garaj seçiliyken (AnaMenuGaraj.ToonEtkin; tek anahtar) bu ekran da toon kurulur: görseller
    /// Resources/UI/KayitlarToon/'dan (Kurye Tycoon > Blender > Kayıtlar sahnesini üret (toon deneme); aynı dosya adları; klasör
    /// boşsa ya da yerleşimi okunamıyorsa orijinal render), üstüne KayitlarToon.uss ("kys-toon": düz kart / düğme, el yazısı) ve
    /// render tuvaline fırça filtresi. Toon kapalıyken hiçbir şey değişmez. Stil değişince (AnaMenuGaraj.Surum) önbellek bırakılır.
    /// </remarks>
    public static class KayitlarSahneGorselleri
    {
        const string OrijinalOnek = "UI/Kayitlar/", ToonOnek = "UI/KayitlarToon/";

        static bool arandi, toonRender;
        static int stilSurum = -1;
        static string onek = OrijinalOnek;
        static Texture2D sahne, ustGolge;
        static StyleSheet stil, toonStil;
        static KayitlarSahneYerlesim yerlesim;
        static readonly Dictionary<string, Texture2D> katmanlar = new Dictionary<string, Texture2D>();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi() { Sifirla(); ustGolge = null; stilSurum = -1; }

        static void Sifirla()
        {
            arandi = false; toonRender = false; onek = OrijinalOnek;
            sahne = null; stil = null; toonStil = null; yerlesim = null; katmanlar.Clear();
        }

        static void Ara()
        {
            // garaj stili değişti (orijinal / toon): dokular ve yerleşim seçili stilin klasöründen yeniden yüklenir
            if (arandi && stilSurum != AnaMenuGaraj.Surum) Sifirla();
            if (arandi) return;
            arandi = true;
            stilSurum = AnaMenuGaraj.Surum;
            onek = OrijinalOnek;
            toonRender = false;
            bool toonIste = AnaMenuGaraj.ToonEtkin;
            if (toonIste)
            {
                // toon seçili: bu ekranın toon render'ı varsa bütün dosyalar o klasörden; yoksa (henüz üretilmedi) sessizce orijinal
                sahne = Resources.Load<Texture2D>(ToonOnek + "sahne");
                if (sahne != null) { onek = ToonOnek; toonRender = true; }
            }
            if (sahne == null) sahne = Resources.Load<Texture2D>(OrijinalOnek + "sahne");
            if (sahne == null) return;   // henüz render edilmedi: sessizce eski görünüm
            stil = Resources.Load<StyleSheet>("UI/Arayuz/KayitlarSahne");
            if (stil == null) { Debug.LogWarning("Kurye Tycoon · kayıtlar sahnesi stili bulunamadı: Resources/UI/Arayuz/KayitlarSahne.uss"); sahne = null; return; }   // dil:yok
            yerlesim = KayitlarSahneYerlesim.Yukle();   // Onek belli (Yukle, Onek üzerinden okur; arandi = true: yeniden girmez)
            if (yerlesim == null && toonRender)
            {
                // toon klasörünün yerleşimi yok / bozuk: orijinal render'a düş
                onek = OrijinalOnek;
                toonRender = false;
                sahne = Resources.Load<Texture2D>(OrijinalOnek + "sahne");
                if (sahne == null) return;
                yerlesim = KayitlarSahneYerlesim.Yukle();
            }
            if (yerlesim == null) { sahne = null; return; }
            if (toonIste) toonStil = Resources.Load<StyleSheet>("UI/Arayuz/KayitlarToon");
        }

        /// <summary>Bu ekranın dosyalarının (sahne, katman_*, anahtar_*, yama_*, takvim_*, yerlesim) Resources ön eki: toon etkin VE
        /// Resources/UI/KayitlarToon/sahne varsa o klasör, yoksa orijinal.</summary>
        public static string Onek { get { Ara(); return onek; } }
        /// <summary>Ekran toon arayüzle kurulur (toon garaj seçili ve KayitlarToon.uss var). Render toon olmayabilir (bkz. ToonRender).</summary>
        public static bool Toon { get { Ara(); return toonStil != null && sahne != null; } }
        /// <summary>Gösterilen render toon klasöründen (Resources/UI/KayitlarToon/).</summary>
        public static bool ToonRender { get { Ara(); return toonRender; } }
        public static StyleSheet ToonStil { get { Ara(); return toonStil; } }

        /// <summary>Kayıtlı oyunlar ekranı sahneyle kurulabilir mi: sahne.png, yerlesim.json ve stil var.</summary>
        public static bool Aktif { get { Ara(); return sahne != null && stil != null && yerlesim != null; } }
        public static Texture2D Sahne { get { Ara(); return sahne; } }
        public static StyleSheet Stil { get { Ara(); return stil; } }
        public static KayitlarSahneYerlesim Yerlesim { get { Ara(); return yerlesim; } }

        /// <summary>Resources/UI/Kayitlar/katman_&lt;kod&gt;.png (yoksa null: o katman çizilmez, parça sahnedeki nötr griyle kalır).</summary>
        public static Texture2D Katman(string kod)
        {
            if (string.IsNullOrEmpty(kod)) return null;
            Ara();
            if (katmanlar.TryGetValue(kod, out var t)) return t;
            t = Resources.Load<Texture2D>(onek + "katman_" + kod);
            katmanlar[kod] = t;
            return t;
        }

        /// <summary>
        /// Başlığın arkasındaki yumuşak gölge (UI Toolkit'te USS geçişi yok; kodda üretilen 4×64 doku, şeride gerilir): üstte koyu,
        /// aşağı doğru saydam. Krem başlık ahşap panonun üstünde okunur kalır, sahne kesilmiş gibi görünmez.
        /// </summary>
        public static Texture2D UstGolge
        {
            get
            {
                if (ustGolge != null) return ustGolge;
                const int w = 4, h = 64;
                ustGolge = new Texture2D(w, h, TextureFormat.RGBA32, false)
                {
                    name = "Kayitlar_ust_golge",
                    wrapMode = TextureWrapMode.Clamp,
                    filterMode = FilterMode.Bilinear,
                    hideFlags = HideFlags.DontSave,
                };
                var px = new Color32[w * h];
                for (int y = 0; y < h; y++)
                {
                    float t = y / (float)(h - 1);   // 0 alt, 1 üst
                    float a = t * t * (3f - 2f * t) * 0.74f;
                    var c = new Color32(10, 7, 5, (byte)Mathf.RoundToInt(a * 255f));
                    for (int x = 0; x < w; x++) px[y * w + x] = c;
                }
                ustGolge.SetPixels32(px);
                ustGolge.Apply(false, true);
                return ustGolge;
            }
        }
    }

    /// <summary>
    /// Kayıtlı oyunlar ekranının sahneli görünümü. Blender'da önceden render edilmiş garaj köşesi (sahne.png) bütün ekranı
    /// kaplar ("cover"); üç kayıt yuvası duvardaki üç klips panodur ve kayıt kartının içeriği (arma, şirket adı, gün, kasa,
    /// kayıt zamanı, tecrübe, Yükle / Sil / + Yeni şirket kur) kâğıtların üstüne koyu mürekkeple yazılır. Kâğıtlar kameraya dik
    /// baktığı için resimde düz dikdörtgendir (perspektif yok): kart, kâğıdın yerlesim.json'daki dikdörtgenine birebir oturur.
    /// Kartın içi sabit bir tasarım eninde dizilir ve kâğıdın ekrandaki boyuna ölçeklenir (yazı sahneyle birlikte büyür / küçülür).
    /// ŞİRKET RENGİ: her yuvanın dosyası ve kâğıttaki bandı (ana) ile bant çizgisi (ikincil) ayrı saydam katmanlardadır;
    /// -unity-background-image-tint-color ile o yuvadaki kaydın renklerine boyanır (kurulum sahnesindeki yöntem). Boş yuva nötr
    /// karton rengine boyanır: boş dosya, boş kâğıt.
    /// Davranış UiAnaMenu.cs > KayitKartlariCam ile birebir aynı (eski sürüm uyarısı ve "Yine de aç", silme / sıfırlama onayı,
    /// tecrübe ve Rozetler, yeni şirket o yuvaya); yalnız yerleşim ve görünüm (Resources/UI/Arayuz/KayitlarSahne.uss, "kys-")
    /// farklı. Orada bir davranış değişirse burada KysKartlar / KysBosKart da güncellenmeli.
    /// Yalnız garaj ana menüsüyle (amGaraj) kullanılır: aynı garajın başka bir duvarı. Görseller yoksa KysEkranKur false döner
    /// ve UiAnaMenu.cs bugünkü cam kartlı ekranı kurar. Üstteki "← Ana menü", etiket, başlık ve açıklama cam temadaki sınıflarla
    /// (AnaMenu.uss: gs-ust, gs-geri, gs-baslik…) arayüzde kalır. Ekran yalnız ana menüden açılır (oyun içi Esc menüsünün
    /// kaydet / yükle pencereleri UiModal.cs'te, bu ekranı kullanmaz).
    /// </summary>
    public partial class GameUI
    {
        /// <summary>Kayıtlı oyunlar ekranı sahneyle kuruldu (kartlar KysKartlar'dan).</summary>
        bool kysAktif;
        /// <summary>u314: toon yuva kâğıtlarında "Yükle" sarı, "+ Yeni şirket kur" kraft kargo etiketi (3B model + toon; rozet
        /// panosundaki etiketlerle aynı: UI/ArayuzToon/etiket_sari / etiket_kraft). false: önceki düz sarı / lacivert düğmeler
        /// (KayitlarToon.uss > "kys-etiketli" kuralları uygulanmaz; Erman beğenmezse diye eskisi korunur).</summary>
        static readonly bool KysEtiketDugmeler = true;
        /// <summary>u377 DENEME: açıklama yazısı ("Bir kaydı yükle ya da…") başlığın kazındığı anahtar askılığının ALTINA asılı
        /// düz kenarlı DİKDÖRTGEN bez panoda (UiKayitlarBez.cs; doku ArayuzToon/bez_pano.png). false → ORİJİNAL hâl, birebir:
        /// toon'da panonun üstündeki dalgalı bez afiş (UiKayitlarAfis.cs, bez_afis.png), klasikte üst satırdaki açıklama. Eski
        /// kod duruyor; Erman beğenmezse yalnız bunu false yapmak yeter. (const değil: "erişilemeyen kod" uyarısı vermesin.)</summary>
        static readonly bool KysAfisBaslikAlti = true;
        /// <summary>Açıklama bezinin (UiKayitlarBez.cs) duvara nasıl tutturulduğu; yalnız KysAfisBaslikAlti açıkken anlamlı.
        /// Üç hâlin de kodu ve dokusu duruyor; geri dönmek için yalnız <see cref="KysBezTutturma"/> değişir.</summary>
        enum KysBezTut
        {
            /// <summary>u379 (Erman: "Tek bantla arkasından duvara yapıştırılmış gibi olsun. Bantlar görünmesin, o yüzden bez
            /// sürekli sallanır hâlde olsun. Köşelerinden bantlı olmasın."): üst kenarının ORTASINDAN, arkasındaki tek (görünmeyen)
            /// bantla tutturulmuş; geri kalanı serbest: hava akımında sürekli, sakin salınır (tutturma noktası çevresinde küçük
            /// sarkaç dönüşü, kumaşta ince dalga, duvardaki gölgesi bez kalktıkça kayar). Bant, ip, kuşgözü görünmez.
            /// Doku ArayuzToon/bez_pano_serbest.png. Yer, boy, yazı sığdırma ve sınırlar KoseBant ile aynı.</summary>
            ArkadanBant = 0,
            /// <summary>u378 (Erman: "Bağlı olmasına gerek yok, anahtarlığı daha da yukarı al, altına afişi duvara yapıştır"):
            /// duvara YAPIŞIK, kıpırdamaz; dört köşesinde görünür kâğıt bant, kuşgözsüz doku (ArayuzToon/bez_pano_duz.png),
            /// sağındaki dik boruya ve altındaki sigorta kutusuna değmez.</summary>
            KoseBant = 1,
            /// <summary>u377: tahtanın iki vidasına iple asılı, kuşgözlü, esintide salınan pano (ArayuzToon/bez_pano.png).</summary>
            Ipli = 2
        }
        /// <summary>Açıklama bezinin tutturulma hâli: 0 = ArkadanBant (u379, varsayılan), 1 = KoseBant (u378), 2 = Ipli (u377).
        /// (const değil: "erişilemeyen kod" uyarısı vermesin.)</summary>
        static readonly KysBezTut KysBezTutturma = KysBezTut.ArkadanBant;
        /// <summary>u380 (Erman: "Çok düz durdu gözüme, daha gerçekçi bir bez olması lazım."): açıklama bezi GERÇEKÇİ kumaş olarak
        /// çizilir: saçaklı ham kanvas, görünür dokuma, sarkık üst kenar, gergi kırışıkları, kıvrık köşe, yazıya da düşen kırışık
        /// gölgesi (UiKayitlarBez.cs > "gerçekçi bez"; doku ArayuzToon/bez_kumas_toon.png / bez_kumas_klasik.png). Yalnız
        /// KysBezTutturma = ArkadanBant iken anlamlı. false → u379 görünümü, birebir (düz kenarlı, kenar bantlı, dikişli pano;
        /// bez_pano_serbest.png). (const değil: "erişilemeyen kod" uyarısı vermesin.)</summary>
        static readonly bool KysBezGercekci = true;
        /// <summary>u388 (Erman: "Bunun üstünde yazanları örgü gibi yazmak istiyorum, fontla yazınca kötü duruyor, yapay duruyor."):
        /// açıklama bezinin yazısı kumaşa iplikle işlenmiş NAKIŞ olarak çizilir (sap işi; UiKayitlarBez.cs > "nakış yazı"; resimler
        /// ArayuzToon/BezNakis/nakis_&lt;stil&gt;_&lt;dil&gt;.png, üretici Tools/kayitlar_bez_nakis.py). false → eski, yazı tipiyle çizilen
        /// yazı (Label), birebir. O dilin resmi yoksa, çeviri resimden sonra değişmişse ya da resim beze sığmıyorsa da kendiliğinden
        /// eski yazıya düşer. (const değil: "erişilemeyen kod" uyarısı vermesin.)</summary>
        static readonly bool KysBezNakis = true;

        /// <summary>Toon denemesi (KayitlarSahneGorselleri.Toon): ekran "kys-toon" sınıfı ve KayitlarToon.uss ile kuruldu.</summary>
        bool kysToon;
        /// <summary>Sahnenin RESİM katmanlarının kabı (render, şirket rengi katmanları, canlılık katmanları: kycAlt / kycUst).
        /// Orijinalde tuvalin kendisi; toon'da ekran boyundaki filtre kabının (kysFiltreKap) içinde, tuvalle aynı yer ve boyda
        /// (KysOlcekle ikisini birlikte yazar): kartlar (yazılar, düğmeler) tuvalin çocuklarıdır ve net kalır.</summary>
        VisualElement kysSahneKap;
        /// <summary>Toon: fırça filtresinin takıldığı ekran boyundaki kırpan kap (left/top/right/bottom 0, overflow hidden).
        /// Filtre doğrudan ekrandan büyük ve kaydırılmış sahne kabına takılınca UI Toolkit filtreyi ekran boyunda bir alana
        /// uyguluyor, altta filtresiz bir şerit kalıyordu (ana menüdeki düzeltmenin aynısı: amgFiltreKap).</summary>
        VisualElement kysFiltreKap;
        /// <summary>Üst satırın arkasındaki şerit (orijinalde yumuşak gölge dokusu; toon'da düz lacivert şerit, boyu KysOlcekle'den).</summary>
        VisualElement kysUstGolge;
        VisualElement kysKok, kysTuval, kysUst;
        Texture2D kysDoku;
        KayitlarSahneYerlesim kysYer;
        float kysDg, kysDy;   // tuvalin ekrandaki boyu (panel px)
        readonly List<VisualElement> kysKatmanEl = new List<VisualElement>();
        readonly List<KysKatman> kysKatmanBilgi = new List<KysKatman>();
        readonly VisualElement[] kysKartlar = new VisualElement[SaveSystem.SlotCount];

        /// <summary>Kartın tasarım eni (px): kâğıt bu ende dizilir, sonra kâğıdın ekrandaki enine ölçeklenir. Küçük pencerede en
        /// KysTasarimEnAz'a kadar daralır (yazı o kadar küçülmez), daha küçüğünde ölçek küçülür.</summary>
        const float KysTasarimG = 384f, KysTasarimEnAz = 300f;
        /// <summary>Boş yuvanın dosyası / bandı (nötr karton) ve bant çizgisi (soluk kahve).</summary>
        static readonly Color KysBosAna = new Color(0.80f, 0.73f, 0.58f), KysBosIkincil = new Color(0.52f, 0.46f, 0.38f);
        /// <summary>Toon: boş yuvanın dosyası / bandı biraz daha doygun karton, çizgisi lacivert-mor (toon gölge tonu).</summary>
        static readonly Color KysBosAnaToon = new Color(0.90f, 0.76f, 0.50f), KysBosIkincilToon = new Color(0.42f, 0.38f, 0.62f);
        Color KysBosRenk(bool ikincil) => kysToon ? (ikincil ? KysBosIkincilToon : KysBosAnaToon) : (ikincil ? KysBosIkincil : KysBosAna);
        /// <summary>Toon: şirket rengi kısılmaz, biraz daha doygun (düz renkli sahnede soluk kalmasın); orijinalde KysSakin.</summary>
        Color KysYuvaRengi(Color c)
        {
            if (!kysToon) return KysSakin(c);
            Color.RGBToHSV(c, out float h, out float s, out float v);
            return Color.HSVToRGB(h, Mathf.Clamp01(s * 1.08f), Mathf.Clamp01(v * 0.96f));
        }

        /// <summary>
        /// AnaMenuKur'dan (cam temalı kayıtlar ekranının yerine): sahne görselleri varsa Kayıtlı oyunlar ekranını sahneyle kurar
        /// (amKayit, amKayitHata, kurKayitKap dolar) ve true döner. Yoksa hiçbir şey kurmadan false döner.
        /// </summary>
        bool KysEkranKur(VisualElement root)
        {
            kysAktif = false;
            if (!amGaraj || !amCam || !KayitlarSahneGorselleri.Aktif) return false;
            kysAktif = true;
            kysDoku = KayitlarSahneGorselleri.Sahne;
            kysYer = KayitlarSahneGorselleri.Yerlesim;
            kysDg = kysDy = 0f;
            kysKatmanEl.Clear();
            kysKatmanBilgi.Clear();
            Array.Clear(kysKartlar, 0, kysKartlar.Length);

            var ekran = U.El(root, "gs-zemin", "gs", "kys-kok");
            var amStil = AnaMenuGorselleri.Stil;   // üst satır ve "← Ana menü" düğmesi cam temanın kurallarıyla
            if (amStil != null) ekran.styleSheets.Add(amStil);
            ekran.styleSheets.Add(KayitlarSahneGorselleri.Stil);
            kysToon = KayitlarSahneGorselleri.Toon;
            if (kysToon) ekran.styleSheets.Add(KayitlarSahneGorselleri.ToonStil);   // KayitlarSahne.uss'in üstüne (aynı seçiciler + kys-toon)
            ekran.EnableInClassList("kys-toon", kysToon);
            ekran.EnableInClassList("kys-etiketli", kysToon && KysEtiketDugmeler);   // u314: Yükle / + Yeni şirket kur kargo etiketi
            kysKok = ekran;

            // Sahne ve yuva başına boyanan katmanlar (yer ve boy KysOlcekle'den; katmanlar tuvalin içinde yüzdeyle)
            if (kysToon)
            {
                // toon: render ve resim katmanları ayrı bir kapta (fırça filtresi yalnız ona: KycCanlandir); kartlar dışında kalır.
                // Filtre ekran boyundaki kırpan kaba takılır, sahne kabı onun içinde tuvalle aynı yerde (KysOlcekle); tuval
                // (kartlar, tıklama alanları, karanlık örtü) bu kabın ÜSTÜNDE ayrı kardeştir: sıralama eskisiyle aynı.
                kysFiltreKap = U.Gecirgen(ekran, "kys-filtre-kap");
                kysFiltreKap.style.position = Position.Absolute;
                kysFiltreKap.style.left = 0; kysFiltreKap.style.top = 0; kysFiltreKap.style.right = 0; kysFiltreKap.style.bottom = 0;
                kysFiltreKap.style.overflow = Overflow.Hidden;
                kysSahneKap = U.Gecirgen(kysFiltreKap, "kys-sahne-kap");
                kysSahneKap.style.right = StyleKeyword.Auto;   // yer ve boy KysOlcekle'den (left/top/width/height)
                kysSahneKap.style.bottom = StyleKeyword.Auto;
                kysSahneKap.style.backgroundImage = new StyleBackground(kysDoku);
                kysTuval = U.Gecirgen(ekran, "kys-tuval");
            }
            else
            {
                kysTuval = U.Gecirgen(ekran, "kys-tuval");
                kysSahneKap = kysTuval;
                kysTuval.style.backgroundImage = new StyleBackground(kysDoku);
            }
            foreach (var k in kysYer.katmanlar)
            {
                if (k == null || k.x1 <= k.x0 || k.y1 <= k.y0 || k.yuva < 0 || k.yuva >= SaveSystem.SlotCount) continue;
                var kd = KayitlarSahneGorselleri.Katman(k.kod);
                if (kd == null) continue;
                var e = U.Gecirgen(kysSahneKap, "kys-katman");
                e.style.backgroundImage = new StyleBackground(kd);
                KsYuzdeYer(e, k.x0, k.y0, k.x1, k.y1);
                e.style.unityBackgroundImageTintColor = KsTon(KysBosRenk(k.renk == 1));
                kysKatmanEl.Add(e);
                kysKatmanBilgi.Add(k);
            }
            KycKur();   // KANCA: sahnenin canlılığı (UiKayitlarCanli.cs): katmanların altına kesitler, üstüne ışık ve toz
            // kartlar tuvalin içinde: sahneyle birlikte kayar ve ölçeklenir (liste KysKartlar'da; UiKurulum.KayitlariYenile temizler)
            kurKayitKap = U.Gecirgen(kysTuval, "kys-kartlar");
            KytKur();   // KANCA: boş yuvanın tozu kalkarken uçan zerrelerin kabı (UiKayitlarTozlu.cs): kartların üstünde

            // Üst satır (arayüzde kalır): arkasında yumuşak gölge, "← Ana menü", küçük etiket, başlık, açıklama
            var golge = kysUstGolge = U.Gecirgen(ekran, "kys-ust-golge");
            if (!kysToon) golge.style.backgroundImage = new StyleBackground(KayitlarSahneGorselleri.UstGolge);   // toon: yumuşak gölge yok, düz şerit (KayitlarToon.uss)
            kysUst = U.El(ekran, "gs-ust", "kys-ust");
            kysUst.pickingMode = PickingMode.Ignore;   // boş yerinden alttaki sahneye tıklanabilsin; düğme kendi tıklamasını tutar
            var geriDg = GsDugme(kysUst, Dil.L("← Ana menü"), () => AnaEkranaGec(AnaEkran.Menu), "gs-geri");
            var yazilar = U.Gecirgen(kysUst, "gs-ust-yazilar");
            U.Kalin(yazilar, Dil.L("ORDER PLEASE · KAYITLAR"), "gs-ust-etiket");
            var baslikYazi = U.Kalin(yazilar, Dil.L("Kayıtlı oyunlar"), "gs-baslik");
            var aciklamaYazi = U.Yazi(yazilar, Dil.L("Bir kaydı yükle ya da boş bir yuvada yeni şirket kur. Oyun her gece kendini o yuvaya kaydeder."), "gs-aciklama");
            if (kysToon) KysToonUstEsyalar(geriDg, baslikYazi, aciklamaYazi);   // u286: sahnedeki yerlerine (anahtarlar, post-it)
            // u372 deneme: başlık anahtar askısının tahtasına kazınır, eski başlık / tabela gizlenir (UiKayitlarKazima.cs >
            // KysBaslikKazima; sığmazsa ya da tahta görünmüyorsa eski başlık kalır)
            KysKazimaKur(baslikYazi, Dil.L("Kayıtlı oyunlar"));
            // u377 deneme: açıklama askılığın altında dikdörtgen bez panoda (u379: üst ortasından arkadan tek bantla
            // tutturulmuş, salınır; KysBezTutturma); eski açıklama (toon: dalgalı afiş, klasik: üst satır) gizlenir (UiKayitlarBez.cs; anahtar:
            // KysAfisBaslikAlti; yer yoksa ya da pano ekrana sığmıyorsa eskisi kalır)
            KysBezKur(aciklamaYazi, geriDg);
            amKayitHata = U.Yazi(ekran, "", "gs-hata", "kys-hata");
            if (kysToon) { AmToonYaziUygula(kysUst); AmToonYaziUygula(amKayitHata); }   // el yazısı (Comic Relief; dil kendi yazı tipini istiyorsa dokunmaz)

            ekran.RegisterCallback<GeometryChangedEvent>(_ => KysOlcekle());
            kysUst.RegisterCallback<GeometryChangedEvent>(_ => KysOlcekle());
            amKayit = ekran;
            return true;
        }

        // u286: toon'da üstteki üç eşya (anahtar etiketi, tahta levha, dosya etiketliği) üst satırda değil, sahnedeki yerlerinde
        // (tuvalin içinde, sahne.png'ye göre 0-1): "← Ana menü" duvardaki anahtar askısının üstünde; u287: başlık sol üstte pencere
        // pervazının önünde, açıklama sağ üstte (Erman'ın ekran görüntüsünde işaretlediği yerler). Tuvalle birlikte ölçeklenip kayar (KysOlcekle). Üst satırın boyu
        // eskisi gibi kalsın diye KayitlarToon.uss en az yükseklik verir (sahne aynı yere oturur).
        // u289: "← Ana menü" anahtar etiketi askının ORTA kancasına asılı (yerlesim.json > canli > anahtarlar[1] px, py: kanca);
        // halkası kancada, gövdesi aşağı sarkar (KayitlarToon.uss > .kys-asili: 90° döner, üstüne gelince halkasından sallanır).
        // u374: yer artık dosyadan okunur (askılık genişleyip yukarı taşındı: kanca yeri üretime göre değişir); bu sabit yalnız
        // dosyada kanca yoksa kullanılır (u373'e kadarki toon üretiminin orta kancası).
        static readonly Vector2 KysAnaMenuYer = new Vector2(0.10638f, 0.19005f);   // kanca (halkanın iç tepesi buraya)
        /// <summary>u291: etiketin asılı olduğu kancanın sırası (yerlesim.json > canli > anahtarlar; 0 sol). O kancadaki anahtar
        /// takımı toon'da kurulmaz (UiKayitlarCanli.cs).</summary>
        const int KysAsiliKanca = 1;
        static readonly Vector2 KysBaslikYer = new Vector2(0.078f, 0.10f);    // merkez (u301: soldaki boş duvar, anahtar askısının üstü; eskiden 0.205, 0.05)
        static readonly Vector2 KysAciklamaYer = new Vector2(0.40f, 0.081f);   // u301: x 0.485 → 0.40 (başlık sola gidince afiş de sola). u291: afişin üst kenarı (ip uçları) duvardaki beyaz kablo kanalının üstüne gelir (kanal y ≈ 0.028–0.044); merkez: 30 px + 115 / 2

        void KysToonUstEsyalar(VisualElement geri, VisualElement baslik, VisualElement aciklama)
        {
            if (kysTuval == null) return;
            void Yerlestir(VisualElement e, Vector2 yer, bool ortala)
            {
                if (e == null) return;
                kysTuval.Add(e);
                e.AddToClassList("kys-ust-esya");
                e.style.position = Position.Absolute;
                e.style.left = Length.Percent(yer.x * 100f);
                e.style.top = Length.Percent(yer.y * 100f);
                e.style.translate = new Translate(Length.Percent(ortala ? -50f : 0f), Length.Percent(-50f));
            }
            // u374: etiket yerlesim.json'daki kancaya asılır (KycKur bu noktada dosyayı okumuş olur); yoksa eski sabit
            Vector2 anaMenuYer = KysAnaMenuYer;
            var kancalar = kycYer != null ? kycYer.anahtarlar : null;
            if (kancalar != null && KysAsiliKanca < kancalar.Length && kancalar[KysAsiliKanca] != null && kancalar[KysAsiliKanca].Gecerli)
                anaMenuYer = new Vector2(kancalar[KysAsiliKanca].px, kancalar[KysAsiliKanca].py);
            Yerlestir(geri, anaMenuYer, true);
            if (geri != null)
            {
                // u290: halkanın iç tepesi (anahtarlik.png 300x120'de 22, 60; 9-slice 0.34 ve 40 px boyla elemanda 7.5 px, 20 px)
                // kancaya gelsin (KayitlarToon.uss > .kys-asili transform-origin ile aynı nokta)
                geri.AddToClassList("kys-asili");
                // u304: askıdaki etikette ok yok (Erman: "ana menüdeki oka gerek yok"); çeviriden gelen metnin başındaki ok atılır
                if (geri is Button gb) gb.text = gb.text.TrimStart('←', ' ', '\u2190').Trim();
                geri.style.translate = new Translate(-7.5f, -20f);
                // u314: basıldığı anda ana menüye döner (Erman: "bazen ilk tıkta çalışmıyor"). Etiket üstüne gelince ve basınca
                // halkasından döndüğü için (KayitlarToon.uss > .kys-asili:hover / :active) fare bırakılırken çoğu zaman artık
                // etiketin dışında kalıyor, Button'ın tıklaması (aynı öğede bas + bırak) düşmüyordu. Yalnız sol tuşla basınca;
                // üstüne gelmek bir şey yapmaz.
                geri.RegisterCallback<PointerDownEvent>(ev =>
                {
                    if (ev.button != 0 || !kysAktif) return;
                    ev.StopImmediatePropagation();
                    AnaEkranaGec(AnaEkran.Menu);
                }, TrickleDown.TrickleDown);
                // anahtarların tıklama alanı (UiKayitlarCanli.cs) önceden kurulduysa etiket onun üstünde kalsın
                geri.BringToFront();
            }
            // u378: askılık yukarı alındı (toon 8 cm); eski tabela (yalnız kazıma başlık sığmaz / görünmezse geri gelir) eski yerinde
            // tahtanın üstüne binerdi: tahta dosyada varsa tabela onun üstündeki duvara çıkar (merkezi tahtanın üst kenarından
            // sahne boyunun %3,4'ü yukarıda; eski üretimde 0,140 - 0,034 > 0,10: yer değişmez)
            Vector2 baslikYer = KysBaslikYer;
            var askTahta = kycYer != null ? kycYer.askilik : null;
            if (askTahta != null && askTahta.Gecerli) baslikYer.y = Mathf.Clamp(askTahta.y0 - 0.034f, 0.03f, KysBaslikYer.y);
            Yerlestir(baslik, baslikYer, true);
            Yerlestir(aciklama, KysAciklamaYer, true);
            if (aciklama != null) KysAfisKumasKur(aciklama);   // u293: bez afiş gerçek kumaş gibi dalgalanır (UiKayitlarAfis.cs)
        }

        /// <summary>
        /// Sahneyi ekrana "cover" serer (oranı korur, ekranı kaplar; taşan kısım yerlesim.json'daki hizaya göre kırpılır) ve üç
        /// klips panonun (güvenli alan) her pencere oranında görünmesini sağlar: dikeyde tuval, klipsler üst satırın altında ve
        /// kâğıtların altı ekranın içinde kalacak kadar kaydırılır; çok geniş / çok dar pencerede güvenli alan sığmıyorsa sahne
        /// sığacak kadar küçültülür (kenarda koyu zemin kalır). Katmanlar ve kartlar tuvalin içinde durduğu için birlikte gider.
        /// </summary>
        void KysOlcekle()
        {
            if (!kysAktif || kysKok == null || kysTuval == null || kysDoku == null || kysYer == null) return;
            float g = kysKok.layout.width, y = kysKok.layout.height;
            if (float.IsNaN(g) || float.IsNaN(y) || g < 1f || y < 1f) return;
            float ust = kysUst != null ? kysUst.layout.height : 0f;
            if (float.IsNaN(ust) || ust < 1f) ust = 118f;
            if (kysToon && kysUstGolge != null) kysUstGolge.style.height = ust;   // toon: düz şerit tam üst satır kadar
            float dg0 = Mathf.Max(1, kysDoku.width), dy0 = Mathf.Max(1, kysDoku.height);
            var gv = kysYer.guvenli;
            float gg = (gv.x1 - gv.x0) * dg0, gy = (gv.y1 - gv.y0) * dy0;   // güvenli alan (resim px)
            float s = Mathf.Max(g / dg0, y / dy0);
            float yer = Mathf.Max(1f, y - ust * 0.5f);   // klipslerin üstü başlığın alt yarısına kadar girebilir
            if (gg * s > g || gy * s > yer) s = Mathf.Min(s, Mathf.Min(g / gg, yer / gy));
            float dg = dg0 * s, dy = dy0 * s;
            float sol = dg >= g ? -(dg - g) * kysYer.hizaX : (g - dg) * 0.5f;
            float tepe = dy >= y ? -(dy - y) * kysYer.hizaY : (y - dy) * 0.5f;
            // güvenli alan: üstü başlığın altında, altı ekranın içinde (ikisi birden olmuyorsa hiza kalır)
            float enAz = ust - gv.y0 * dy, enCok = y - gv.y1 * dy;
            if (enAz <= enCok) tepe = Mathf.Clamp(tepe, enAz, enCok);
            if (dy >= y) tepe = Mathf.Clamp(tepe, -(dy - y), 0f);   // ekranın üstünde / altında boşluk kalmasın
            float solEnAz = -gv.x0 * dg, solEnCok = g - gv.x1 * dg;   // güvenli alan yatayda ekranın içinde
            if (solEnAz <= solEnCok) sol = Mathf.Clamp(sol, solEnAz, solEnCok);
            kysTuval.style.left = sol;
            kysTuval.style.top = tepe;
            kysTuval.style.width = dg;
            kysTuval.style.height = dy;
            if (kysSahneKap != null && kysSahneKap != kysTuval)
            {
                // toon: sahne kabı filtre kabının içinde, tuvalle aynı yer ve boy (kesitler, katmanlar tuval pikseliyle yazılır)
                kysSahneKap.style.left = sol;
                kysSahneKap.style.top = tepe;
                kysSahneKap.style.width = dg;
                kysSahneKap.style.height = dy;
            }
            kysDg = dg;
            kysDy = dy;
            KysKazimaYerles(sol, tepe);   // u372: tahtaya kazınmış başlık görünsün mü (UiKayitlarKazima.cs)
            KysBezYerles(sol, tepe);   // u377: askılığın altındaki bez pano: yeri, yazısı, görünsün mü (UiKayitlarBez.cs)
            KysKartYerles();
        }

        /// <summary>
        /// Kartları kâğıtlarına oturtur: kartın sol üst köşesi kâğıdın sol üst köşesi, eni tasarım eni, boyu kâğıdın oranı;
        /// sonra kâğıdın ekrandaki enine ölçeklenir (dönüşüm noktası sol üst: KayitlarSahne.uss). Ekran boyu değişince ve kartlar
        /// yeniden kurulunca.
        /// </summary>
        void KysKartYerles()
        {
            if (!kysAktif || kysYer == null || kysDg < 1f || kysDy < 1f) return;
            for (int i = 0; i < kysKartlar.Length; i++)
            {
                var kart = kysKartlar[i];
                if (kart == null) continue;
                var k = kysYer.yuvalar[i];
                float pg = (k.x1 - k.x0) * kysDg, py = (k.y1 - k.y0) * kysDy;
                if (pg < 1f || py < 1f) continue;
                float tg = Mathf.Clamp(pg, KysTasarimEnAz, KysTasarimG);
                float s = pg / tg;
                kart.style.left = k.x0 * kysDg;
                kart.style.top = k.y0 * kysDy;
                kart.style.width = tg;
                kart.style.height = py / s;
                kart.style.scale = new Scale(new Vector3(s, s, 1f));
            }
            KycYerles();   // KANCA: canlılık katmanları yeni boya oturur, öne gelen pano yeniden yazılır (UiKayitlarCanli.cs)
        }

        // ------------------------------------------------------------------ kart parçaları (kâğıda yazılan / iliştirilen)

        /// <summary>
        /// Kâğıttaki düğme (KayitlarSahne.uss, "Button.kys-dg"): U.Dugme gibi (odak almaz, tıklama üst elemana geçmez) ama "dg" /
        /// "gs-dg" sınıfı yok: Kurye.uss, HudV2.uss ve cam temanın düğme kuralları karışmaz. Sınıflar: kys-yukle (iliştirilmiş
        /// turuncu etiket), kys-yeni (mürekkep çerçeveli davet), kys-kucuk, kys-tehlike (kırmızı damga), dolu.
        /// </summary>
        static Button KysDugme(VisualElement ust, string metin, Action tik, params string[] siniflar)
        {
            var b = new Button(tik) { text = metin ?? "" };
            b.AddToClassList("kys-dg");
            foreach (var s in siniflar) if (!string.IsNullOrEmpty(s)) b.AddToClassList(s);
            b.focusable = false;
            b.RegisterCallback<ClickEvent>(e => e.StopPropagation());
            U.Kalinlastir(b);
            ust?.Add(b);
            return b;
        }

        /// <summary>Kâğıttaki simgeli bilgi satırı (simge + yazı); yazıyı döndürür. ek: "soluk", "para", "eksi".</summary>
        static Label KysBilgi(VisualElement ust, Icons.Kind simge, string metin, string ek = null)
        {
            var s = U.Gecirgen(ust, "kys-bilgi");
            U.Simge(s, simge, Color.white, 0f, "kys-bilgi-simge");
            return U.Yazi(s, metin, "kys-bilgi-yazi", ek);
        }

        /// <summary>Yuvanın tecrübe puanı ve "Rozetler" düğmesi (GsTecrube'nin kâğıttaki hâli). Tecrübe yoksa çizmez (false).</summary>
        bool KysTecrube(VisualElement ust, int slot)
        {
            var t = Tecrube.Oku(slot);
            if (t == null || (t.puan <= 0 && t.toplamPuan <= 0)) return false;
            var s = U.Gecirgen(ust, "kys-bilgi");
            U.Simge(s, Icons.Kind.Star, Color.white, 0f, "kys-bilgi-simge");
            U.Kalin(s, Dil.F("{0} tecrübe", t.puan), "kys-bilgi-yazi", "tecrube");
            KysDugme(s, Dil.L("Rozetler"), () =>
            {
                if (!MasaTikSerbest()) return;
                Tecrube.YuvayaGec(slot);
                panoAcik = true;
                panoSifirlaOnay = false;
            }, "kys-kucuk", "kys-rozetler");
            return true;
        }

        /// <summary>
        /// Kartın iskeleti: kâğıdı kaplayan kök (yeri KysKartYerles'ten), kâğıda basılı bandın üstünde yuva numarası (ve en yeni
        /// kayıtta "SON OYUN"), bandın altında gövde. Bant yazısının rengi: dolu yuvada ikincil renk × bandın ışığı (bant ana
        /// renge boyanır), boş yuvada USS'teki koyu mürekkep. Gövdeyi döndürür.
        /// </summary>
        VisualElement KysKartIskeleti(int i, bool bos, bool son, Color bantYazi)
        {
            var k = kysYer.yuvalar[i];
            float kagG = Mathf.Max(1e-4f, k.x1 - k.x0), kagY = Mathf.Max(1e-4f, k.y1 - k.y0);
            var kart = U.Gecirgen(kurKayitKap, "kys-kart");
            kart.EnableInClassList("bos", bos);
            kart.EnableInClassList("son", son);
            kysKartlar[i] = kart;
            float bantUst = Mathf.Clamp01((k.by0 - k.y0) / kagY), bantAlt = Mathf.Clamp01((k.by1 - k.y0) / kagY);
            bool bantVar = bantAlt - bantUst > 0.01f;
            if (!bantVar) { bantUst = 0.085f; bantAlt = 0.18f; }   // bantsız (eski) yerleşim: yazı yine klipsin altında
            var bant = U.Gecirgen(kart, "kys-bant");
            KsYuzdeYer(bant, Mathf.Clamp01((k.bx0 - k.x0) / kagG), bantUst, bantVar ? Mathf.Clamp01((k.bx1 - k.x0) / kagG) : 1f, bantAlt);
            var yuva = U.Kalin(bant, BuyukHarf(Dil.F("{0}. yuva", i + 1)), "kys-bant-yuva");
            Label sonYazi = son ? U.Kalin(bant, Dil.L("SON OYUN"), "kys-bant-son") : null;
            if (!bos)
            {
                yuva.style.color = bantYazi;
                if (sonYazi != null)
                {
                    sonYazi.style.color = bantYazi;
                    sonYazi.style.borderLeftColor = sonYazi.style.borderRightColor = sonYazi.style.borderTopColor = sonYazi.style.borderBottomColor = bantYazi;
                }
            }
            var govde = U.Gecirgen(kart, "kys-govde");
            govde.style.top = Length.Percent((bantAlt + 0.032f) * 100f);   // bandın altındaki ince çizginin altı
            return govde;
        }

        /// <summary>
        /// Dolu yuvanın şirket rengi, odanın loş ışığına oturtulmuş: doygunluk ve parlaklık kısılır (canlı sarı / yeşil gibi renkler
        /// kâğıdın çevresinde ışık saçan bir çerçeve gibi parlıyordu; boş yuvanın nötr kartonuyla aynı aydınlıkta dursun). Renk
        /// tonu değişmez: şirket yine renginden tanınır. Yalnız katmanlar; bant yazısı ve arma kaydın asıl renkleriyle kalır.
        /// </summary>
        static Color KysSakin(Color c)
        {
            Color.RGBToHSV(c, out float h, out float s, out float v);
            return Color.HSVToRGB(h, s * KysRenkDoygunluk, v * KysRenkParlaklik);
        }
        /// <summary>Dolu yuvanın katman renginde doygunluk ve parlaklık çarpanı (1 = şirket rengi olduğu gibi).</summary>
        const float KysRenkDoygunluk = 0.78f, KysRenkParlaklik = 0.80f;

        /// <summary>Yuvanın katmanlarını boyar: dolu yuvada kaydın renkleri, boş yuvada nötr karton.</summary>
        void KysYuvaBoya(int i, bool dolu, Color ana, Color ikincil)
        {
            for (int n = 0; n < kysKatmanEl.Count; n++)
            {
                var b = kysKatmanBilgi[n];
                if (b.yuva != i) continue;
                Color c = b.renk == 1 ? (dolu ? KysYuvaRengi(ikincil) : KysBosRenk(true)) : (dolu ? KysYuvaRengi(ana) : KysBosRenk(false));
                kysKatmanEl[n].style.unityBackgroundImageTintColor = KsTon(c);
            }
        }

        // ------------------------------------------------------------------ kartlar

        /// <summary>
        /// KayitKartlariCam'dan (UiKurulum.KayitlariYenile çağırır; kap temizlenmiş, imza değişmiş): sahne kuruluysa kartları
        /// kâğıtların üstüne kurar, katmanları boyar ve true döner. Dolu yuva: bantta yuva numarası, iliştirilmiş arma etiketi
        /// (UiArma), şirket adı, simgeli satırlar (gün ve oyun tarihi · kasa · kayıt zamanı · tecrübe), altta "Yükle" etiketi ve
        /// küçük "Sil" damgası. Davranış KayitKartlariCam ile aynı.
        /// </summary>
        bool KysKartlar()
        {
            if (!kysAktif || kysYer == null || kurKayitKap == null) return false;
            Array.Clear(kysKartlar, 0, kysKartlar.Length);
            KytKartlarBasi();   // KANCA: eski kartların toz öğeleri gitti; dolu yuva temiz sayılır (UiKayitlarTozlu.cs)
            int enYeni = EnYeniYuva();
            for (int i = 0; i < SaveSystem.SlotCount; i++)
            {
                int slot = i;
                var sd = slotSaves[i];
                if (sd == null) { KysYuvaBoya(i, false, default, default); KysBosKart(slot); continue; }
                bool eski = SaveSystem.IsOld(sd);
                string ad = string.IsNullOrEmpty(sd.companyName) ? "?" : sd.companyName;
                var arma = ArmaVeri.Kayittan(sd);   // kaydın kendi arması ve renkleri (rengi yazılmamış çok eski kayıtta varsayılan)
                KysYuvaBoya(i, true, arma.ana, arma.ikincil);
                var kk = kysYer.yuvalar[i];
                var ton = KsTon(arma.ikincil);
                var govde = KysKartIskeleti(i, false, i == enYeni, new Color(ton.r * kk.r, ton.g * kk.g, ton.b * kk.b, 0.95f));

                var bas = U.Gecirgen(govde, "kys-bas");
                var logo = UiArma.Kur(bas, "kys-arma");
                logo.pickingMode = PickingMode.Ignore;
                UiArma.Boya(logo, arma);
                var adKap = U.Gecirgen(bas, "kys-ad-kap");
                U.Kalin(adKap, ad, "kys-ad");
                if (eski) U.Kalin(adKap, Dil.L("ESKİ SÜRÜM"), "kys-damga");

                if (confirmOldSlot == i)
                    // uyarı kâğıda sığsın: bilgi satırları bu sırada gizli (ad ve arma kalır)
                    U.Yazi(govde, Dil.L("Bu kayıt oyunun eski bir sürümünden: o zamandan beri şehir planı ve bazı kurallar değişti. Açılır ama dükkanlar ve kuryeler ") +
                                  Dil.L("yanlış yerde çıkabilir, denge tutmayabilir. Yeni oyun önerilir; yine de açmak için \"Yine de aç\"a bas."),
                           "kys-uyari");
                else
                {
                    var bilgiler = U.Gecirgen(govde, "kys-bilgiler");
                    KysBilgi(bilgiler, Icons.Kind.Calendar, Dil.F("{0}. gün", sd.companyDay) + " · " + KayitTarihi(sd));   // dil:yok (ayraç)
                    bool ekside = sd.economy != null && sd.economy.money < 0;
                    U.Kalinlastir(KysBilgi(bilgiler, Icons.Kind.Coins, sd.economy != null ? Ft(sd.economy.money) : "?", ekside ? "eksi" : "para"));
                    KysBilgi(bilgiler, Icons.Kind.Save, Dil.F("{0}. yuva · kaydedildi: {1}", i + 1, sd.savedAt), "soluk");
                    KysTecrube(bilgiler, slot);   // u98
                    KygKur(govde, sd);   // KANCA: son günlerin net kârı, mini sütun grafik (UiKayitlarGrafik.cs)
                }

                U.Gecirgen(govde, "kys-esnek");
                var alt = U.Gecirgen(govde, "kys-alt");
                if (confirmDeleteSlot == i)
                {
                    var tv = Tecrube.Oku(slot);
                    U.Yazi(alt, tv != null && (tv.puan > 0 || tv.toplamPuan > 0)
                        ? Dil.F("Kayıt ve bu yuvanın tecrübesi ({0} puan, rozetler) silinsin mi?", tv.puan) : Dil.L("Bu kayıt silinsin mi?"), "kys-soru");
                    var onay = U.Gecirgen(alt, "kys-onay");
                    KysSilDugme(onay, Dil.L("Evet, sil"), () =>   // u367: dolu kırmızı damga (UiKayitlarDugme.cs)
                    {
                        if (!MasaTikSerbest()) return;   // "Sil"in çift tıkı onayı da geçmesin
                        deferred = () =>
                        {
                            SaveSystem.DeleteSlot(slot);
                            Tecrube.YuvayiSifirla(slot);   // u98: "Sil" yuvayı tamamen sıfırlar (kayıt + tecrübe + rozetler)
                            kurKayitImza = null;
                            confirmDeleteSlot = -1;
                            newGameSlot = -1;
                            setupSaveChecked = false;
                        };
                    }, true);
                    KysVazgecDugme(onay, Dil.L("Vazgeç"), () => confirmDeleteSlot = -1);
                }
                else
                {
                    bool sor = eski && confirmOldSlot != slot;
                    // u367: kâğıdın altına basılı, yuvanın şirket renginde lastik damga (UiKayitlarDugme.cs)
                    KysYukleDugme(alt, sor || !eski ? Dil.L("Yükle") : Dil.L("Yine de aç"), () =>
                    {
                        if (!MasaTikSerbest()) return;   // eski kayıtta "Yükle"nin çift tıkı "Yine de aç" sayılmasın
                        if (sor) { confirmOldSlot = slot; return; }
                        deferred = () => YuklemePerdesi.Baslat(() =>   // u143: yükleme ekranı
                        {
                            confirmOldSlot = -1;
                            SaveSystem.Slot = slot;
                            if (!GameBootstrap.I.LoadGame()) setupSaveChecked = false;
                        }, PerdeSirketi(slotSaves[slot]));   // yükleme ekranındaki garaj bu kaydın şirket renginde
                    }, arma.ana);
                    KysSilDugme(alt, Dil.L("Sil"), () => { if (MasaTikSerbest()) confirmDeleteSlot = slot; }, false);   // u367: küçük kırmızı damga
                }
            }
            if (kysToon) AmToonYaziUygula(kurKayitKap);   // yeni kurulan kartların yazıları da el yazısı
            KysKartYerles();
            return true;
        }

        /// <summary>Boş yuva: boş kâğıtta "Boş yuva" ve "+ Yeni şirket kur" (yeni oyun bu yuvaya kaydedilir). Kaydı gitmiş ama
        /// tecrübesi kalan yuvada puan, Rozetler ve Sıfırla (BosYuvaKartiCam ile aynı davranış).</summary>
        void KysBosKart(int slot)
        {
            var govde = KysKartIskeleti(slot, true, false, default);
            KytTozKur(slot);   // KANCA: tozlu boş kâğıt: toz tabakası ve köşede örümcek ağı (UiKayitlarTozlu.cs)
            var bas = U.Gecirgen(govde, "kys-bas", "bos");
            U.Kalin(bas, Dil.L("Boş yuva"), "kys-ad");
            U.Yazi(bas, Dil.L("Yeni şirket bu yuvaya kaydedilir."), "kys-bos-not");
            var bilgiler = U.Gecirgen(govde, "kys-bilgiler");
            bool tecrubeVar = KysTecrube(bilgiler, slot);   // u98: kaydı gitse de yuvanın tecrübesi kalır; istenirse sıfırlanır
            if (!tecrubeVar) U.Goster(bilgiler, false);
            var esnek = U.Gecirgen(govde, "kys-esnek");
            var alt = U.Gecirgen(govde, "kys-alt");
            if (confirmDeleteSlot == slot)
            {
                // u98: kaydı olmayan ama tecrübesi kalan yuva: tecrübeyi de sil
                U.Yazi(alt, Dil.L("Bu yuvanın tecrübesi ve rozetleri silinsin mi?"), "kys-soru");
                var onay = U.Gecirgen(alt, "kys-onay");
                KysSilDugme(onay, Dil.L("Evet, sıfırla"), () =>
                {
                    if (!MasaTikSerbest()) return;
                    deferred = () => { Tecrube.YuvayiSifirla(slot); confirmDeleteSlot = -1; kurKayitImza = null; };
                }, true);
                KysVazgecDugme(onay, Dil.L("Vazgeç"), () => confirmDeleteSlot = -1);
                return;
            }
            // u97: boş yuvada yeni şirket kur (yeni oyun bu yuvaya kaydedilir). u367: boş kâğıdın ortasında kalemle çizilmiş
            // kutu ve "+" (UiKayitlarDugme.cs); kutu kâğıdın boş ortasını doldurur
            KysBosAltYay(esnek, alt);
            KysYeniDugme(alt, Dil.L("+ Yeni şirket kur"), () =>
            {
                if (!MasaTikSerbest()) return;
                newGameSlot = slot;
                if (KytUcur(slot)) return;   // toz kalkar; animasyon bitince kurulum ekranına KytCanlandir geçer
                AnaEkranaGec(AnaEkran.Kurulum);
            });
            if (tecrubeVar) KysSilDugme(alt, Dil.L("Sıfırla"), () => { if (MasaTikSerbest()) confirmDeleteSlot = slot; }, false);
        }

        /// <summary>AnaMenuKaldir'dan: sahne elemanları ekranla birlikte yok edildi.</summary>
        void KysSifirla()
        {
            kysAktif = false;
            kysToon = false;
            FircaFiltre.Kaldir(kysFiltreKap);   // toon: sahnenin fırça filtresi (takılı değilse bir şey yapmaz)
            kysKok = kysTuval = kysUst = kysSahneKap = kysFiltreKap = kysUstGolge = null;
            kysDoku = null;
            kysYer = null;
            kysDg = kysDy = 0f;
            kysKatmanEl.Clear();
            kysKatmanBilgi.Clear();
            Array.Clear(kysKartlar, 0, kysKartlar.Length);
            KysKazimaSifirla();   // u372: tahtaya kazınmış başlık (UiKayitlarKazima.cs)
            KysBezSifirla();   // u377: askılığın altındaki bez pano (UiKayitlarBez.cs)
            KycSifirla();   // KANCA: canlılık katmanları (UiKayitlarCanli.cs)
            KytSifirla();   // KANCA: boş yuvanın tozu (UiKayitlarTozlu.cs)
        }
    }
}
