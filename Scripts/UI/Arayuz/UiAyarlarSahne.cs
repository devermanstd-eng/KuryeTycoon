using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Ayarlar sahnesindeki bir sekme nesnesi (tezgâhtaki küre, tablet, hoparlör ve kulaklık, monitör, fotoğraf makinesi, klavye). kod: dil |
    /// sehir | ses | ekran | grafik | klavye. nesne: nesnenin resimdeki kutusu (tıklanır), etiket: çekmecedeki etiket levhası (sekme düğmesi tam
    /// üstüne konur), vurgu: vurgu_&lt;kod&gt;.png yamasının yeri (nesnenin spotu yanarken o bölge), ayrac: ayar defterinin sağ
    /// kenarında o bölümün renkli ayracı (isteğe bağlı: eski yerleşimde yok, o zaman ayraç vurgusu kurulmaz). Hepsi 0–1; x sağa,
    /// y aşağı.
    /// </summary>
    [Serializable]
    public class AysSekme { public string kod; public KsAlan nesne, etiket, vurgu, ayrac; }

    /// <summary>
    /// Ayarlar sahnesinin yerleşimi (Resources/UI/Ayarlar/yerlesim.json). Dosyayı Blender betiği (Tools/Blender/ayarlar_sahne.py)
    /// yazar; "yalnız yerleşim" kipi render'sız, betikteki sabitlerden hesaplar. Dosya yoksa ya da eksikse sahne kullanılmaz
    /// (Ayarlar eski cam panelle kurulur).
    /// </summary>
    [Serializable]
    public class AyarlarSahneYerlesim
    {
        /// <summary>Resmin çizildiği boy (içe aktarmada küçülse de oran bundan alınır).</summary>
        public int surum, genislik, yukseklik;
        /// <summary>Her ekranda görünmesi gereken alan: resim ekrana "cover" serilir ama bu alan kırpılmaz.</summary>
        public KsAlan guvenli;
        /// <summary>Ayar defterinin (üstten halkalı dosya) kâğıt sayfasındaki yazı alanı: ayar içeriği buraya oturur. Anahtarın
        /// adı eski kara tahtadan kaldı (yerlesim.json'un yapısı değişmesin diye).</summary>
        public KsAlan tahta;
        public AysSekme[] sekmeler;

        public static bool Gecerli(KsAlan a) => a != null && a.x1 > a.x0 && a.y1 > a.y0;

        /// <summary>Bölümün (0 Dil … 5 Klavye) sahnedeki nesnesi; yoksa null.</summary>
        public AysSekme Sekme(int bolum)
        {
            if (sekmeler == null || bolum < 0 || bolum >= AyarlarSahneGorselleri.Kodlar.Length) return null;
            foreach (var s in sekmeler)
                if (s != null && s.kod == AyarlarSahneGorselleri.Kodlar[bolum]) return s;
            return null;
        }

        /// <summary>Okur ve doğrular; dosya yoksa, okunamazsa ya da tahta / altı sekmeden biri eksikse null (eski, beş sekmeli
        /// yerleşimde Ayarlar cam panelle kurulur: sahne yeniden üretilmeli).</summary>
        public static AyarlarSahneYerlesim Yukle()
        {
            var ta = Resources.Load<TextAsset>("UI/Ayarlar/yerlesim");
            if (ta == null) return null;
            AyarlarSahneYerlesim y;
            try { y = JsonUtility.FromJson<AyarlarSahneYerlesim>(ta.text); }
            catch (Exception ex) { Debug.LogWarning("Ayarlar sahnesi: yerlesim.json okunamadı, eski görünüm: " + ex.Message); return null; }   // dil:yok
            if (y == null || !Gecerli(y.tahta)) return null;
            for (int i = 0; i < AyarlarSahneGorselleri.Kodlar.Length; i++)
            {
                var s = y.Sekme(i);
                if (s == null || !Gecerli(s.etiket) || !Gecerli(s.nesne)) return null;
            }
            if (!Gecerli(y.guvenli)) y.guvenli = new KsAlan { x0 = 0.15f, y0 = 0.08f, x1 = 0.85f, y1 = 0.98f };
            return y;
        }
    }

    /// <summary>
    /// Ana menüdeki Ayarlar ekranının sahnesi: Resources/UI/Ayarlar/sahne.png (garajın atölye köşesi, 2400×1080), seçili sekmenin
    /// nesnesine düşen ışığın yamaları (vurgu_&lt;kod&gt;.png) ve yerlesim.json. Unity'de Kurye Tycoon > Blender > Ayarlar sahnesini
    /// üret (Tools/Blender/ayarlar_sahne.py). sahne.png, yerlesim.json ya da stil (Resources/UI/Arayuz/AyarlarSahne.uss) yoksa
    /// Sahne null döner ve Ayarlar eski cam panelle kurulur.
    /// </summary>
    public static class AyarlarSahneGorselleri
    {
        /// <summary>Sekme nesnelerinin kodları, ayar bölümlerinin sırasıyla (GameUI.AyarBolumu: 0 Dil, 1 Şehir, 2 Ses, 3 Ekran, 4 Grafik,
        /// 5 Klavye).</summary>
        public static readonly string[] Kodlar = { "dil", "sehir", "ses", "ekran", "grafik", "klavye" };   // dil:yok (dosya adları)

        static bool arandi;
        static Texture2D sahne;
        static StyleSheet stil;
        static AyarlarSahneYerlesim yerlesim;
        static readonly Dictionary<string, Texture2D> vurgular = new Dictionary<string, Texture2D>();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi() { arandi = false; sahne = null; stil = null; yerlesim = null; vurgular.Clear(); }

        static void Ara()
        {
            if (arandi) return;
            arandi = true;
            sahne = Resources.Load<Texture2D>("UI/Ayarlar/sahne");
            if (sahne == null) return;   // henüz render edilmedi: sessizce eski görünüm
            stil = Resources.Load<StyleSheet>("UI/Arayuz/AyarlarSahne");
            if (stil == null) { Debug.LogWarning("Kurye Tycoon · ayarlar sahnesi stili bulunamadı: Resources/UI/Arayuz/AyarlarSahne.uss"); sahne = null; return; }   // dil:yok
            yerlesim = AyarlarSahneYerlesim.Yukle();
            if (yerlesim == null) { Debug.LogWarning("Kurye Tycoon · ayarlar sahnesi yerleşimi yok ya da eksik: Resources/UI/Ayarlar/yerlesim.json"); sahne = null; }   // dil:yok
        }

        public static Texture2D Sahne { get { Ara(); return sahne; } }
        public static StyleSheet Stil { get { Ara(); return stil; } }
        public static AyarlarSahneYerlesim Yerlesim { get { Ara(); return yerlesim; } }

        /// <summary>Resources/UI/Ayarlar/vurgu_&lt;kod&gt;.png (yoksa null: o nesnede ışık yaması gösterilmez, sekme yine çalışır).</summary>
        public static Texture2D Vurgu(string kod)
        {
            if (string.IsNullOrEmpty(kod)) return null;
            if (vurgular.TryGetValue(kod, out var t)) return t;
            t = Resources.Load<Texture2D>("UI/Ayarlar/vurgu_" + kod);
            vurgular[kod] = t;
            return t;
        }
    }

    /// <summary>
    /// Ana menüdeki Ayarlar ekranının sahneli görünümü: ana menü, şirket kurma, ödül duvarı ve rozet panosuyla aynı garajın
    /// atölye köşesi (Blender'da önceden render edilmiş; kamera duvara düz bakar).
    ///  • Sahne (sahne.png) ekrana "cover" serilir; resim 16:9'dan geniş çizildiği için 16:9'da iki yanı kırpılır, daha geniş
    ///    ekranda yanlardaki alet panoları açılır. yerlesim.json > guvenli alanı hiç kırpılmaz (çok dar ya da çok geniş ekranda
    ///    resim küçülür, kenarda koyu şerit kalır).
    ///  • Ayar içeriği duvardaki ayar defterinin (üstten halkalı, açık duran dosya) kâğıt sayfasına oturur (yerlesim.json >
    ///    tahta). İçerik eskisiyle aynı Yazici ve aynı AyarBolumu çağrıları (UiAnaMenu.cs > AnaMenuYaz); kontroller kâğıt
    ///    diline çevrilir (AyarlarSahne.uss > ".gs.ays .ays-ayar": koyu mürekkep yazı, kalem çizgisi çerçeve, seçili öğe turuncu
    ///    fosforlu kalem; "Kayıtlı oyunlar" ekranındaki kâğıtla aynı dil). Defterin sağ kenarındaki renkli ayraçlar da sekmedir:
    ///    tıklanır, seçili bölümünki ince bir çerçeveyle öne çıkar (yerlesim.json > sekmeler[].ayrac).
    ///  • Sekmeler tezgâhtaki nesnelerdir: Dil = masa küresi ve dil kartları, Şehir = haritası açık tablet, Ses = bluetooth
    ///    hoparlör ve kablosuz kulaklık, Ekran = büyük, ince çerçeveli monitör, Grafik = aynasız fotoğraf makinesi, Klavye =
    ///    standında mekanik klavye ve fare (kısayollar ve tuş atama: UiAyarlarKlavye.cs). Sekme düğmesi nesnenin altındaki
    ///    çekmecenin etiket levhasının tam üstünde durur; nesnenin
    ///    kendisi de tıklanır. Seçili sekmenin nesnesine (yarı güçte, göz almayan) ışık düşer: o nesnenin önceden render edilmiş yaması (vurgu_&lt;kod&gt;.png)
    ///    sahnenin üstünde yumuşakça belirir; fare üstündeyken yarı parlak.
    ///  • Üstte "← Ana menü", küçük etiket, başlık ve (yer varsa) açıklama arayüzde kalır.
    /// Yalnız garaj arka planı kullanılırken (amGaraj) ve görseller varken kurulur; yoksa AysKur false döner ve UiAnaMenu.cs
    /// bugünkü cam paneli kurar. Oyun içi Esc > Ayarlar (UiAyarlar.cs) etkilenmez. Görünüm: Resources/UI/Arayuz/AyarlarSahne.uss.
    /// </summary>
    public partial class GameUI
    {
        VisualElement aysKok, aysTuval;
        Label aysAciklama;
        AyarlarSahneYerlesim aysYer;
        Texture2D aysDoku;

        /// <summary>Bir sekmenin sahnedeki parçaları: ışık yaması (yoksa null), nesnenin tıklanır alanı, etiket düğmesi.</summary>
        class AysSekmeEl { public AysSekme s; public int bolum; public VisualElement vurgu, sicak, ayrac; public Button etiket; }
        readonly List<AysSekmeEl> aysSekmeler = new List<AysSekmeEl>();

        /// <summary>
        /// AnaMenuKur'dan (cam temada): sahne görselleri varsa Ayarlar ekranını atölye sahnesiyle kurar (amAyar, amSekmeler,
        /// amAyarKaydir ve ay dolar; AnaMenuYaz bunları eskisi gibi kullanır) ve true döner. Yoksa hiçbir şey kurmadan false.
        /// </summary>
        bool AysKur(VisualElement root)
        {
            aysKok = aysTuval = null;
            aysAciklama = null;
            aysYer = null;
            aysDoku = null;
            aysSekmeler.Clear();
            if (!amGaraj) return false;   // sahne garaj dünyasının parçası: eski sokak görünümünde cam panel kalır
            var doku = AyarlarSahneGorselleri.Sahne;
            var stil = AyarlarSahneGorselleri.Stil;
            var yer = AyarlarSahneGorselleri.Yerlesim;
            if (doku == null || stil == null || yer == null) return false;
            aysDoku = doku;
            aysYer = yer;

            var kok = U.El(root, "gs-zemin", "gs", "ays");
            var amStil = AnaMenuGorselleri.Stil;   // "gs" dili: düğmeler ve ayar kontrolleri
            if (amStil != null) kok.styleSheets.Add(amStil);
            kok.styleSheets.Add(stil);
            aysKok = kok;

            // Sahne ve ışık yamaları (yer ve boy AysOlcekle'den; yamalar, defter sayfası ve etiketler tuvalin içinde yüzdeyle)
            aysTuval = U.Gecirgen(kok, "ays-tuval");
            aysTuval.style.backgroundImage = new StyleBackground(doku);
            for (int i = 0; i < AmAyarBolumSayisi; i++)
            {
                var k = new AysSekmeEl { s = yer.Sekme(i), bolum = i };
                var vd = AyarlarSahneGorselleri.Vurgu(k.s.kod);
                if (vd != null && AyarlarSahneYerlesim.Gecerli(k.s.vurgu))
                {
                    k.vurgu = U.Gecirgen(aysTuval, "ays-vurgu");
                    k.vurgu.style.backgroundImage = new StyleBackground(vd);
                    KsYuzdeYer(k.vurgu, k.s.vurgu.x0, k.s.vurgu.y0, k.s.vurgu.x1, k.s.vurgu.y1);
                }
                aysSekmeler.Add(k);
            }

            AycKur();   // KANCA: sahnenin canlılığı (UiAyarlarCanli.cs): yamaların üstünde, defterin ve düğmelerin altında
            // Defter sayfası: kaydırılan ayar içeriği kâğıdın yazı alanında (kontroller kâğıt dilinde: AyarlarSahne.uss)
            var tahta = U.El(aysTuval, "ays-tahta");
            KsYuzdeYer(tahta, yer.tahta.x0, yer.tahta.y0, yer.tahta.x1, yer.tahta.y1);
            amAyarKaydir = KurKaydir(tahta, "ays-govde");
            ay = new Yazici(this, U.El(amAyarKaydir, "gs-ayar", "ays-ayar")) { SinifliSecim = true };

            // Sekmeler: nesnenin tıklanır alanı ve çekmecedeki etiket levhasının üstünde düğme (sıra AyarBolumu'ndaki gibi)
            amAyarBolum = Mathf.Clamp(amAyarBolum, 0, AmAyarBolumSayisi - 1);
            string[] bolumAdlari = { Dil.L("Dil"), Dil.L("Şehir"), Dil.L("Ses"), Dil.L("Ekran"), Dil.L("Grafik"), Dil.L("Klavye") };
            foreach (var k in aysSekmeler)
            {
                var sekme = k;
                k.sicak = U.El(aysTuval, "ays-sicak");
                KsYuzdeYer(k.sicak, k.s.nesne.x0, k.s.nesne.y0, k.s.nesne.x1, k.s.nesne.y1);
                U.Tikla(k.sicak, () => AysSekmeSec(sekme.bolum));
                k.etiket = GsDugme(aysTuval, BuyukHarf(bolumAdlari[k.bolum]), () => AysSekmeSec(sekme.bolum), "ays-etiket");
                KsYuzdeYer(k.etiket, k.s.etiket.x0, k.s.etiket.y0, k.s.etiket.x1, k.s.etiket.y1);
                // defterin sağ kenarındaki renkli ayraç (sahnede render): tıklanır, seçiliyken ince çerçeve
                if (AyarlarSahneYerlesim.Gecerli(k.s.ayrac))
                {
                    k.ayrac = U.El(aysTuval, "ays-ayrac");
                    KsYuzdeYer(k.ayrac, k.s.ayrac.x0, k.s.ayrac.y0, k.s.ayrac.x1, k.s.ayrac.y1);
                    U.Tikla(k.ayrac, () => AysSekmeSec(sekme.bolum));
                }
                foreach (var e in new VisualElement[] { k.sicak, k.etiket, k.ayrac })
                {
                    if (e == null) continue;
                    e.RegisterCallback<PointerEnterEvent>(_ => AysUstunde(sekme, true));
                    e.RegisterCallback<PointerLeaveEvent>(_ => AysUstunde(sekme, false));
                }
                amSekmeler.Add(k.etiket);
            }

            // Üst satır (ekran koordinatında; sahnede duvarın üst şeridi buna ayrıldı)
            var ust = U.Gecirgen(kok, "ays-ust");
            GsDugme(ust, Dil.L("← Ana menü"), () => AnaEkranaGec(AnaEkran.Menu), "gs-geri");
            var yazilar = U.Gecirgen(ust, "gs-ust-yazilar");
            U.Kalin(yazilar, Dil.L("ORDER PLEASE · AYARLAR"), "gs-ust-etiket");
            U.Kalin(yazilar, Dil.L("Ayarlar"), "gs-baslik", "ays-baslik");
            aysAciklama = U.Yazi(yazilar, Dil.L("Bu bilgisayarda kalıcı. Oyun sırasında Esc > Ayarlar'da daha fazla ayar var."), "gs-aciklama", "ays-aciklama");

            kok.RegisterCallback<GeometryChangedEvent>(_ => AysOlcekle());
            kok.schedule.Execute(AysVurguYaz).Every(50);
            AysVurguYaz();
            amAyar = kok;
            return true;
        }

        /// <summary>Sekme seçimi (etiket düğmesi ya da nesnenin kendisi): eski cam paneldeki sekme düğmesiyle aynı iş.</summary>
        void AysSekmeSec(int bolum)
        {
            amAyarBolum = Mathf.Clamp(bolum, 0, AmAyarBolumSayisi - 1);
            if (amAyarKaydir != null) amAyarKaydir.scrollOffset = Vector2.zero;
            AysVurguYaz();
        }

        /// <summary>Fare nesnenin, etiketinin ya da ayracının üstünde: ışık yaması yarı parlak, etiket ve ayraç üstüne gelinmiş gibi.</summary>
        static void AysUstunde(AysSekmeEl k, bool ustunde)
        {
            k.vurgu?.EnableInClassList("ustunde", ustunde);
            k.etiket?.EnableInClassList("ustunde", ustunde);
            k.ayrac?.EnableInClassList("ustunde", ustunde);
        }

        /// <summary>Seçili bölümün nesnesinde ışık yaması görünür, defterdeki ayracı çerçevelenir (geçiş AyarlarSahne.uss'te);
        /// ~50 ms'de bir ve seçim değişince.</summary>
        void AysVurguYaz()
        {
            if (aysKok == null) return;
            foreach (var k in aysSekmeler)
            {
                bool sec = k.bolum == amAyarBolum;
                k.vurgu?.EnableInClassList("secili", sec);
                k.ayrac?.EnableInClassList("secili", sec);
                // seçili etiket turuncu zeminde koyu yazı (genel gs-dg kuralı yazıyı açık bırakıyordu; satır içi stil USS'i ezer)
                if (k.etiket != null)
                    k.etiket.style.color = sec ? new StyleColor(new Color32(46, 24, 10, 255)) : new StyleColor(StyleKeyword.Null);
            }
        }

        /// <summary>Ekran, resimden farklı orandayken: boşta kalan / taşan kısmın başlangıcı. Resim ekrandan küçükse ortalanır;
        /// büyükse güvenli alanın merkezi (0–1) ekranın ortasına gelecek kadar kayar, ama resmin kenarı ekranın içine girmez.</summary>
        static float AysHiza(float ekran, float resim, float merkez) =>
            resim <= ekran ? (ekran - resim) * 0.5f : Mathf.Clamp(ekran * 0.5f - merkez * resim, ekran - resim, 0f);

        /// <summary>
        /// Sahneyi ekrana "cover" serer (oran korunur, ekran tam kaplanır), ama güvenli alan (defter, nesneler, etiketler) kırpılacaksa
        /// resmi o alan sığacak kadar küçültür (kenarda kökün koyu zemini kalır). Yamalar, defter sayfası ve etiketler tuvalin içinde
        /// yüzdeyle durduğu için birlikte ölçeklenir. Etiket yazısının boyu levhanın ekrandaki boyuna göre. Ekranın boyu değişince.
        /// </summary>
        void AysOlcekle()
        {
            if (aysKok == null || aysTuval == null || aysDoku == null || aysYer == null) return;
            var r = aysKok.contentRect;
            if (float.IsNaN(r.width) || float.IsNaN(r.height) || r.width < 1f || r.height < 1f) return;
            // oran yerleşimdeki boydan: doku içe aktarmada küçülmüş olabilir
            float dg0 = aysYer.genislik > 0 ? aysYer.genislik : Mathf.Max(1, aysDoku.width);
            float dy0 = aysYer.yukseklik > 0 ? aysYer.yukseklik : Mathf.Max(1, aysDoku.height);
            var g = aysYer.guvenli;
            float s = Mathf.Max(r.width / dg0, r.height / dy0);
            s = Mathf.Min(s, r.width / ((g.x1 - g.x0) * dg0), r.height / ((g.y1 - g.y0) * dy0));
            float dg = dg0 * s, dy = dy0 * s;
            float sol = AysHiza(r.width, dg, (g.x0 + g.x1) * 0.5f), ust = AysHiza(r.height, dy, (g.y0 + g.y1) * 0.5f);
            aysTuval.style.left = sol;
            aysTuval.style.top = ust;
            aysTuval.style.width = dg;
            aysTuval.style.height = dy;
            foreach (var k in aysSekmeler)
            {
                float levha = (k.s.etiket.y1 - k.s.etiket.y0) * dy;
                k.etiket.style.fontSize = Mathf.Clamp(levha * 0.40f, 9f, 18f);
            }
            // açıklama yalnız başlıkla defterin arasına sığıyorsa
            if (aysAciklama != null) U.Goster(aysAciklama, ust + aysYer.tahta.y0 * dy >= 132f);
            AycOlcekle(dg, dy);   // KANCA: canlılık katmanları tuvalin yeni boyuna oturur (UiAyarlarCanli.cs)
        }
    }
}
