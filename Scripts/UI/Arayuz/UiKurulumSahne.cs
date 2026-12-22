using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>Resimde bir dikdörtgen (0–1; x sağa, y aşağı).</summary>
    [Serializable]
    public class KsAlan { public float x0, y0, x1, y1; }

    /// <summary>Şirket rengine boyanan katman: katman_&lt;kod&gt;.png, renk 0 = ana / 1 = ikincil, sahne.png içindeki yeri (0–1).</summary>
    [Serializable]
    public class KsKatman { public string kod; public int renk; public float x0, y0, x1, y1; }

    /// <summary>
    /// Sahnedeki basılı arma (teslimat çantasının önü / yanı, montun göğsü): arayüz şirketin simgesini (ya da harfini) bu dörtgene
    /// yazar. cx, cy merkez; ux, uy merkezden sağ kenarın ortasına, vx, vy merkezden alt kenarın ortasına (0–1; x resmin
    /// genişliğine, y yüksekliğine göre). r, g, b: armanın ışığı (ikincil katmanın parlaklığı); simgenin rengi ana renk × bu ışık.
    /// </summary>
    [Serializable]
    public class KsArma { public string kod; public float cx, cy, ux, uy, vx, vy; public float r = 1f, g = 1f, b = 1f; }

    /// <summary>
    /// Şirket adının kumaşa basıldığı düz bölge (çantanın ön cebi / sağ yanı, montun göğsü): KsArma ile aynı dörtgen alanları +
    /// oran (bölgenin eni / boyu, metre: ad bu orandaki kutuya tek satır sığdırılır, kutu dörtgene oturtulur). r, g, b: kumaşın
    /// (ana katman) ışığı; yazının rengi ikincil renk × bu ışık. Ana menü garajı da aynı sınıfı kullanır (garaj_yerlesim.json).
    /// </summary>
    [Serializable]
    public class KsYazi { public string kod; public float cx, cy, ux, uy, vx, vy, oran = 1f; public float r = 1f, g = 1f, b = 1f; }

    /// <summary>
    /// Kurulum sahnesinin yerleşimi (Resources/UI/Kurulum/yerlesim.json). Dosyayı Blender betiği (Tools/Blender/kurulum_sahne.py)
    /// yazar: tabelanın yeri kameradan, katmanların yeri maskenin kırpıldığı dikdörtgenden. Dosya yoksa tabela varsayılan yerde,
    /// katman yok (sahne beyaz parçalarla görünür).
    /// </summary>
    [Serializable]
    public class KurulumSahneYerlesim
    {
        public int surum, genislik, yukseklik;
        /// <summary>Pencere oranı resimden farklıyken taşan kısmın ne kadarı soldan / üstten kırpılır (0–1).</summary>
        public float hizaX = 0.08f, hizaY = 0.30f;
        public KsAlan tabela;
        public KsKatman[] katmanlar;
        /// <summary>Tıklanabilir nesneler ve kare dizileri (UiKurulumEtkilesim.cs); eski yerlesim.json'da yok (boş).</summary>
        public KsEtkilesim[] etkilesimler;
        /// <summary>Güneş hüzmesinin resimdeki alanı (toz parıltıları); yoksa toz çizilmez.</summary>
        public KsAlan toz;
        /// <summary>Çantadaki ve monttaki armalar (şirketin simgesi / harfi yazılır); eski yerlesim.json'da yok (boş).</summary>
        public KsArma[] armalar;
        /// <summary>Şirket adının basıldığı yerler (çanta, mont); eski yerlesim.json'da yok (boş: ad yazılmaz).</summary>
        public KsYazi[] yazilar;
        /// <summary>Montun ayrı katmanı (u250; UiKurulumMont.cs > KeMontKatmanKur); eski yerlesim.json'da yok (null ya da boş: eski yol).</summary>
        public KsMontKatman montKatman;
        /// <summary>Şirket tabelasının sallanan katmanları (u263; UiKurulumTabela.cs); yoksa tabela sabit.</summary>
        public KsTabelaKatman tabelaKatman;

        /// <param name="onek">Görsellerin Resources ön eki: "UI/Kurulum/" (orijinal) ya da "UI/KurulumToon/" (toon render; KurulumSahneGorselleri.Onek).</param>
        public static KurulumSahneYerlesim Yukle(string onek = "UI/Kurulum/")
        {
            KurulumSahneYerlesim y = null;
            var ta = Resources.Load<TextAsset>(onek + "yerlesim");
            if (ta != null)
            {
                try { y = JsonUtility.FromJson<KurulumSahneYerlesim>(ta.text); }
                catch (Exception ex) { Debug.LogWarning("Kurulum sahnesi: yerlesim.json okunamadı, varsayılan yerleşim: " + ex.Message); }   // dil:yok
            }
            if (y == null) y = new KurulumSahneYerlesim();
            if (y.tabela == null || y.tabela.x1 <= y.tabela.x0 || y.tabela.y1 <= y.tabela.y0)
                y.tabela = new KsAlan { x0 = 0.1854f, y0 = 0.2072f, x1 = 0.4528f, y1 = 0.333f };
            if (y.katmanlar == null) y.katmanlar = new KsKatman[0];
            if (y.etkilesimler == null) y.etkilesimler = new KsEtkilesim[0];
            if (y.armalar == null) y.armalar = new KsArma[0];
            if (y.yazilar == null) y.yazilar = new KsYazi[0];
            y.hizaX = Mathf.Clamp01(y.hizaX);
            y.hizaY = Mathf.Clamp01(y.hizaY);
            return y;
        }
    }

    /// <summary>
    /// "Kurye Şirketini Kur" ekranının 3D sahnesi: Resources/UI/Kurulum/sahne.png (garaj ofisi, 1920×1080), şirket rengine boyanan
    /// katman_*.png ve yerlesim.json. Unity'de Kurye Tycoon > Blender > Kurulum sahnesini üret (Tools/Blender/kurulum_sahne.py).
    /// sahne.png ya da stil (Resources/UI/Arayuz/Kurulum3D.uss) yoksa Sahne null döner ve ekran eski düz görünümle kurulur.
    /// TOON DENEMESİ: toon açıkken (AnaMenuGaraj.ToonEtkin; tek anahtar, ana menüyle ortak) görseller Resources/UI/KurulumToon/'dan
    /// (aynı dosya adları; Kurye Tycoon > Blender > Kurulum sahnesini üret (toon deneme)); o klasörde sahne.png yoksa orijinal
    /// klasöre düşülür. Ekranın toon stili (KurulumToon.uss, el yazısı) render'dan bağımsız: <see cref="Toon"/>. Stil değişince
    /// (AnaMenuGaraj.Surum) önbellek bırakılır; kurulum ekranı zaten baştan kurulur (UiKurulum.cs > KurulumGuncelle).
    /// </summary>
    public static class KurulumSahneGorselleri
    {
        const string OrijinalOnek = "UI/Kurulum/";
        const string ToonOnek = "UI/KurulumToon/";

        static bool arandi;
        static int arananSurum;
        static string onek = OrijinalOnek;
        static Texture2D sahne;
        static StyleSheet stil, toonStil;
        static KurulumSahneYerlesim yerlesim;
        static readonly Dictionary<string, Texture2D> katmanlar = new Dictionary<string, Texture2D>();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi() { arandi = false; sahne = null; stil = null; toonStil = null; yerlesim = null; onek = OrijinalOnek; katmanlar.Clear(); }

        static void Ara()
        {
            if (arandi && arananSurum == AnaMenuGaraj.Surum) return;
            arandi = true;
            arananSurum = AnaMenuGaraj.Surum;
            sahne = null;
            yerlesim = null;
            onek = OrijinalOnek;
            katmanlar.Clear();
            if (AnaMenuGaraj.ToonEtkin)
            {
                // toon açık: toon render'ı üretilmişse bütün dosyalar o klasörden; üretilmemişse sessizce orijinal render
                sahne = Resources.Load<Texture2D>(ToonOnek + "sahne");
                if (sahne != null) onek = ToonOnek;
            }
            if (sahne == null) sahne = Resources.Load<Texture2D>(OrijinalOnek + "sahne");
            if (stil == null) stil = Resources.Load<StyleSheet>("UI/Arayuz/Kurulum3D");
            if (sahne == null) return;   // sessizce: eski görünüm
            if (stil == null) { Debug.LogWarning("Kurye Tycoon · kurulum sahnesi stili bulunamadı: Resources/UI/Arayuz/Kurulum3D.uss"); sahne = null; return; }   // dil:yok
            yerlesim = KurulumSahneYerlesim.Yukle(onek);
        }

        public static Texture2D Sahne { get { Ara(); return sahne; } }
        public static StyleSheet Stil { get { Ara(); return stil; } }
        public static KurulumSahneYerlesim Yerlesim { get { Ara(); return yerlesim; } }

        /// <summary>Kurulum görsellerinin (sahne, katman_*, e_*, yerlesim) Resources ön eki: toon açık VE toon render'ı varsa
        /// "UI/KurulumToon/", yoksa "UI/Kurulum/".</summary>
        public static string Onek { get { Ara(); return onek; } }

        /// <summary>Şu an toon render gösteriliyor (toon açık ve Resources/UI/KurulumToon/sahne var).</summary>
        public static bool ToonRender { get { Ara(); return onek == ToonOnek; } }

        /// <summary>Kurulum ekranı toon görünümle kurulacak mı: toon açık (AnaMenuGaraj.ToonEtkin) ve KurulumToon.uss var. Render'dan
        /// bağımsız: toon render'ı henüz üretilmediyse orijinal render'ın üstünde de toon arayüz ve fırça filtresi olur.</summary>
        public static bool Toon => AnaMenuGaraj.ToonEtkin && ToonStil != null;

        /// <summary>Toon ekran stili (Resources/UI/Arayuz/KurulumToon.uss; köke "toon" sınıfıyla eklenir). Yoksa null.</summary>
        public static StyleSheet ToonStil
        {
            get
            {
                if (toonStil == null) toonStil = Resources.Load<StyleSheet>("UI/Arayuz/KurulumToon");
                return toonStil;
            }
        }

        /// <summary>katman_&lt;kod&gt;.png (seçili klasörden; yoksa null: o katman çizilmez).</summary>
        public static Texture2D Katman(string kod)
        {
            if (string.IsNullOrEmpty(kod)) return null;
            Ara();
            if (katmanlar.TryGetValue(kod, out var t)) return t;
            t = Resources.Load<Texture2D>(onek + "katman_" + kod);
            katmanlar[kod] = t;
            return t;
        }
    }

    /// <summary>
    /// Yeni oyun ("Kurye Şirketini Kur") ekranının 3D sahneli görünümü. Blender'da önceden render edilmiş garaj ofisi
    /// (sahne.png) bütün ekranı kaplar ("cover"); form sağda koyu cam + pirinç kenarlı panellerde, sol yarı sahneye kalır.
    /// ŞİRKET RENGİ CANLI: boyanabilir parçalar (montun gövdesi ana, omuzları / kolları / yakası ikincil; çanta, tabela; bisiklet sabit turuncu) ayrı saydam katmanlarda (gri tonlu ışık);
    /// katman sahnenin üstüne birebir oturur ve -unity-background-image-tint-color ile ana / ikincil renge boyanır. Tabelaya
    /// şirketin arması (UiArma: zemin + desen + simge / harf) ve adı yazılır (arka duvar kameraya dik: tabela resimde düz bir
    /// dikdörtgen). Teslimat çantasının basılı armalarına (ikincil renk) armanın simgesi (ya da harf) yazılır; arma
    /// eğik durduğu için simge armanın dörtgenine oturtulur. Şirketin adı da çantaya ve monta basılı gibi yazılır (yerlesim.json
    /// > yazilar; aynı dörtgen yöntemi, ikincil renk × kumaşın ışığı; montta beyaz baskı ve altında küçük sabit satır: mont_alt).
    /// Form parçaları UiKurulum.cs'tekilerle aynı (SirketKutusuKur, OyunKutusuKur, RenkSatiriKur, KurSecimKur...): işlev birebir,
    /// yalnız yerleşim ve görünüm (Resources/UI/Arayuz/Kurulum3D.uss) farklı. Görseller yoksa KsKokKur false döner ve
    /// KurulumKokKur eski görünümü kurar.
    /// </summary>
    public partial class GameUI
    {
        /// <summary>Kurulum ekranı 3D sahneyle kuruldu (form parçaları renkleri USS'ten alır, satır içi boyamaz).</summary>
        bool ksAktif;
        /// <summary>Ekran toon görünümle kuruldu (KurulumSahneGorselleri.Toon: "toon" sınıfı + KurulumToon.uss, el yazısı, tuvalde fırça filtresi).</summary>
        bool ksToon;
        VisualElement ksKok, ksTuval, ksTabela, ksTabelaLogo, ksTabelaArma, ksTabelaAdKap;
        /// <summary>Toon: sıcak noktaların (parıltı çerçevesi, ipucu yazısı) kabı. Tuvalle aynı yerde ve boyda ama onun dışında:
        /// fırça filtresi yalnız render'a (tuval) uygulanır, ipucu yazıları net kalır. Orijinal görünümde null (sıcak noktalar tuvalde).</summary>
        VisualElement ksSicakKap;
        /// <summary>Toon: fırça filtresinin takıldığı ekran boyundaki kırpan kap (ksTuval bunun içinde). Filtre doğrudan ekrandan
        /// büyük / kaydırılmış tuvale takılınca altta filtresiz bir şerit kalıyordu (ana menüdeki amgFiltreKap düzeltmesi).</summary>
        VisualElement ksFiltreKap;
        /// <summary>
        /// Tabeladaki adın bir harfi (ayrı etiket). dogum: yerine oturmaya başladığı an (toplu yazımda harfler sırayla gecikir);
        /// olum &gt;= 0: silindi, kalkarak soluyor; oturdu: doğuş canlandırması bitti (stili artık yazılmaz).
        /// </summary>
        class KsHarf { public Label el; public string c; public float dogum, olum = -1f; public bool oturdu; }
        /// <summary>Tabeladaki adın yaşayan harfleri (soldan sağa) ve kalkmakta olanlar.</summary>
        readonly List<KsHarf> ksHarfler = new List<KsHarf>();
        readonly List<KsHarf> ksOlenHarfler = new List<KsHarf>();
        float ksTabelaYaziBoy = 12f;
        Color ksTabelaYaziRenk = Color.white;
        /// <summary>Harfin yerine oturma ve kalkma süresi (sn); en çok bu kadar kalkan harf aynı anda çizilir (hızlı silmede birikmesin).</summary>
        const float KsHarfDogumSn = 0.26f, KsHarfOlumSn = 0.2f;
        const int KsHarfEnCokOlen = 14;
        readonly List<VisualElement> ksKatmanEl = new List<VisualElement>();
        readonly List<int> ksKatmanRenk = new List<int>();
        Texture2D ksDoku;
        KurulumSahneYerlesim ksYer;
        Color ksSonAna, ksSonIkincil;
        string ksSonAd;
        bool ksBoyandi;
        /// <summary>Sahneye en son yazılan arma (simge, desen, renkler, ad): değişince tabela logosu ve basılı armalar yeniden boyanır.</summary>
        ArmaVeri ksSonArma;
        float ksTabelaG, ksTabelaY;   // tabelanın ekrandaki boyu (panel px)
        float ksTuvalG, ksTuvalY;     // tuvalin (sahne resminin) ekrandaki boyu (panel px): baskılar kare değişince yeniden oturtulur

        /// <summary>Basılı armaya yazılan simge / harf: dış (döndür) > orta (ölçekle) > iç (döndür) > simge (UiArma.KurSimge).</summary>
        class KsArmaEl { public KsArma a; public VisualElement dis, orta, ic, simge; }
        readonly List<KsArmaEl> ksArmalar = new List<KsArmaEl>();
        /// <summary>
        /// Kumaşa basılı şirket adı: dış (döndür) > orta (ölçekle) > iç (döndür) > yazı. kutuG, kutuY: yerel kutunun boyu (px;
        /// bölgenin metre oranında), gorunur: bölge kameraya okunacak kadar dönük (KsYaziYerles). Ana menü garajı da kullanır.
        /// </summary>
        class KsYaziEl
        {
            public KsYazi a; public VisualElement dis, orta, ic; public Label yazi; public float kutuG, kutuY; public bool gorunur;
            /// <summary>Etkileşim karesindeki dörtgen (mont sallanırken; UiKurulumEtkilesim.cs > KeYaziKare); null: taban yeri (a).</summary>
            public KsDortgen kare;
        }
        readonly List<KsYaziEl> ksYazilar = new List<KsYaziEl>();
        /// <summary>Montta şirket adının altındaki küçük sabit satır (yerlesim.json > yazilar > "mont_alt"; metni ve rengi ana menüdekiyle ortak).</summary>
        readonly List<KsYaziEl> ksAltYazilar = new List<KsYaziEl>();

        /// <summary>
        /// KurulumKokKur'dan: sahne görselleri varsa yeni oyun ekranını 3D sahneyle kurar (kurulumKok ve bütün "kur*" alanları
        /// dolar) ve true döner. Yoksa hiçbir şey kurmadan false döner.
        /// </summary>
        bool KsKokKur(VisualElement root)
        {
            ksAktif = false;
            var doku = KurulumSahneGorselleri.Sahne;
            var stil = KurulumSahneGorselleri.Stil;
            if (doku == null || stil == null) return false;
            ksAktif = true;
            ksDoku = doku;
            ksYer = KurulumSahneGorselleri.Yerlesim;
            ksBoyandi = false;
            ksSonAd = null;
            ksKatmanEl.Clear();
            ksKatmanRenk.Clear();

            var kok = U.El(root, "kurulum-zemin", "ks-kok");
            kok.styleSheets.Add(stil);
            // toon denemesi (AnaMenuGaraj.ToonEtkin): düz renkli / el yazılı arayüz (KurulumToon.uss; Kurulum3D.uss'ten sonra eklenir)
            ksToon = KurulumSahneGorselleri.Toon;
            if (ksToon) kok.styleSheets.Add(KurulumSahneGorselleri.ToonStil);
            kok.EnableInClassList("toon", ksToon);
            KsEvrakKokKur(kok);   // evrak görünümü (deneme; UiKurulumEvrak.cs > KrlEvrak): stil ve "evrak" sınıfı
            kok.style.backgroundColor = ksToon ? new Color(0.071f, 0.063f, 0.173f)
                                               : new Color(0.047f, 0.035f, 0.027f);   // açık temadaki mavi-gri zemini ezer (sahnenin altında)
            ksKok = kok;

            // Sahne ve boyanan katmanlar (yer ve boy KsOlcekle'den; katmanlar tuvalin içinde yüzdeyle)
            ksFiltreKap = null;
            if (ksToon)
            {
                ksFiltreKap = U.Gecirgen(kok, "ks-filtre-kap");
                ksFiltreKap.style.position = Position.Absolute;
                ksFiltreKap.style.left = 0; ksFiltreKap.style.top = 0; ksFiltreKap.style.right = 0; ksFiltreKap.style.bottom = 0;
                ksFiltreKap.style.overflow = Overflow.Hidden;
            }
            ksTuval = U.Gecirgen(ksFiltreKap ?? kok, "ks-tuval");
            ksTuval.style.backgroundImage = new StyleBackground(doku);
            ksSicakKap = ksToon ? U.Gecirgen(kok, "ks-sicak-kap") : null;   // toon: sıcak noktalar filtreli tuvalin dışında (KeKur)
            foreach (var k in ksYer.katmanlar)
            {
                if (k == null || k.x1 <= k.x0 || k.y1 <= k.y0) continue;
                var kd = KurulumSahneGorselleri.Katman(k.kod);
                if (kd == null) continue;
                var e = U.Gecirgen(ksTuval, "ks-katman");
                e.style.backgroundImage = new StyleBackground(kd);
                KsYuzdeYer(e, k.x0, k.y0, k.x1, k.y1);
                ksKatmanEl.Add(e);
                ksKatmanRenk.Add(k.renk == 1 ? 1 : 0);
            }
            // toon: okunması gereken yazılar (tabela, çanta / mont yazısı) fırça filtresinin dışında, tuvalle aynı yer ve boydaki
            // filtresiz kapta (ksSicakKap; sıcak noktalar KeKur'da sonra eklenir: yazıların üstünde kalır). Klasikte tuvalde.
            var yaziKap = ksSicakKap ?? ksTuval;
            ksTabela = U.Gecirgen(yaziKap, "ks-tabela");
            KsYuzdeYer(ksTabela, ksYer.tabela.x0, ksYer.tabela.y0, ksYer.tabela.x1, ksYer.tabela.y1);
            // tabela logosu: ince ikincil renk çerçeve (ks-tabela-logo) içinde tam arma (zemin + desen + simge / harf; UiArma)
            ksTabelaLogo = U.Gecirgen(ksTabela, "ks-tabela-logo");
            ksTabelaArma = UiArma.Kur(ksTabelaLogo, "ks-tabela-arma");
            ksTabelaArma.pickingMode = PickingMode.Ignore;
            // ad harf harf (KsTabelaAdYaz): yazarken her harf yerine oturur, silinen kalkar; arma (logo) canlandırılmaz
            ksTabelaAdKap = U.Gecirgen(ksTabela, "ks-tabela-ad-kap");
            KtKur(yaziKap);   // u263: tabela ana menüdeki gibi sallanır (UiKurulumTabela.cs)
            ksHarfler.Clear();
            ksOlenHarfler.Clear();
            // şirket adı kumaşa basılı (çanta, mont): armaların altında çizilsin diye önce
            ksYazilar.Clear();
            ksAltYazilar.Clear();
            foreach (var a in ksYer.yazilar)
            {
                // u265: montun göğsündeki baskı render tuvalinde (toon'da fırça filtresinin içinde): sallanırken bükülen montla
                // aynı çizimden geçer. Filtrenin dışındayken montun filtrelenmiş görüntüsüyle aynı karede oturmuyor, yazı
                // kumaşın üstünde sallanıyordu (Erman). Çanta yazıları okunurluk için filtrenin dışında kalır.
                bool montYazisi = a != null && a.kod != null && a.kod.StartsWith("mont");   // dil:yok
                var k = KsYaziKur(montYazisi ? ksTuval : yaziKap, a, "ks-yazi");
                if (k == null) continue;
                if (AmgMontAltMi(a)) ksAltYazilar.Add(k);   // montta adın altındaki küçük sabit satır (şirket adı yazılmaz; ana menüdeki gibi)
                else ksYazilar.Add(k);
            }
            KsYaziMetin(ksAltYazilar, AmgMontAltMetin);
            ksArmalar.Clear();
            foreach (var a in ksYer.armalar)
            {
                if (a == null || (Mathf.Abs(a.ux) + Mathf.Abs(a.uy)) < 1e-5f || (Mathf.Abs(a.vx) + Mathf.Abs(a.vy)) < 1e-5f) continue;
                var k = new KsArmaEl { a = a, dis = U.Gecirgen(ksTuval, "ks-arma") };
                k.orta = U.Gecirgen(k.dis, "ks-arma-orta");
                k.ic = U.Gecirgen(k.orta, "ks-arma-ic");
                k.simge = UiArma.KurSimge(k.ic, "ks-arma-simge");
                k.simge.pickingMode = PickingMode.Ignore;
                ksArmalar.Add(k);
            }
            if (ksToon || ksEvrak) kok.schedule.Execute(() => KsKagitKur(kok));   // u265: panellere bant ve eğiklik (UiKurulumKagit.cs); evrak: UiKurulumEvrak.cs
            keKaskUst = null;
            KeKur();   // etkileşimler: sıcak noktalar, kare yamaları, saat ibreleri, toz (UiKurulumEtkilesim.cs)
            // u358: kaskın yanındaki ad, montun üstüne çizilen kask katmanının (mont_kask / kask_yama ve boyanan çocukları) hemen
            // üstünde (klasikte ikisi de tuvalde; yoksa katmanın altında kalırdı). Toon'da yazı zaten filtresiz kapta, en üstte.
            if (keKaskUst != null && keKaskUst.parent != null)
                foreach (var k in ksYazilar)
                    if (k != null && AmgKaskMi(k.a) && k.dis.parent == keKaskUst.parent) k.dis.PlaceInFront(keKaskUst);

            // Sol: geri, "Nasıl oynanır?", yükleme hatası, tecrübe kutusu (varsa)
            var sol = U.Gecirgen(kok, "ks-sol");
            var solUst = U.Gecirgen(sol, "ks-sol-ust");
            U.Dugme(solUst, Dil.L("← Kayıtlar"), () => AnaEkranaGec(AnaEkran.Kayitlar), "anamenu-geri");
            NasilKutusuKur(solUst);
            kurHata = U.Yazi(sol, "", "kurulum-hata");
            TecrubeKutusuKur(sol);   // UiRozetPanosu.cs
            U.Gecirgen(kok, "ks-bos");

            // Sağ: başlık ve hikâye, form (iki panel), kayıt yuvası ve başlat
            var sag = U.Gecirgen(kok, "ks-sag");
            if (ksEvrak) sag.AddToClassList("ev-sag");   // KurulumEvrak.uss yalnız bu sütunu biçimler
            var baslik = U.El(sag, "ks-cam", "ks-baslik");
            var basliklar = U.Gecirgen(baslik, "kurulum-ust-yazilar");
            U.Kalin(basliklar, Dil.L("ORDER PLEASE · YENİ OYUN"), "masa-etiket", "kurulum-ust-etiket");
            U.Kalin(basliklar, Dil.L("Kurye Şirketini Kur"), "kurulum-baslik");
            kurHikaye = U.Yazi(basliklar, "", "kurulum-hikaye");
            bool gelistirici = Application.isEditor || Debug.isDebugBuild;
            if (gelistirici) U.Dugme(baslik, Dil.L("Geliştirici testi"), () => testBolumuAcik = true, "kucuk-dg", "kurulum-gelistirici");

            var form = KurKaydir(sag, "ks-form");
            var sira = U.El(form, "kurulum-form-sira");
            SirketKutusuKur(sira);
            OyunKutusuKur(sira);

            var alt = U.El(sag, "ks-cam", "ks-alt");
            var altSira = U.El(alt, "ks-alt-sira");
            var yuva = U.El(altSira, "kurulum-yuva");
            U.Kalin(yuva, Dil.L("YENİ OYUNUN KAYIT YUVASI"), "masa-etiket");
            var yuvalar = new string[SaveSystem.SlotCount];
            for (int i = 0; i < yuvalar.Length; i++) yuvalar[i] = Dil.F("{0}. yuva", i + 1);
            kurYuva = KurSecimKur(yuva, yuvalar, i => newGameSlot = i, false, 0);
            kurBaslaAlt = KurVurguDugme(altSira, Dil.L("Şirketi Kur ve Başla"), "", KurulumBasla, false, "kurulum-dg", "kurulum-basla").alt;
            kurYuvaUyari = U.Yazi(alt, "", "kurulum-yuva-uyari");

            // Pencereler (ekranın üstünde)
            kurNasilPerde = NasilPenceresiKur(kok);
            kurTestPerde = gelistirici ? TestPenceresiKur(kok) : null;

            kok.RegisterCallback<GeometryChangedEvent>(_ => KsOlcekle());
            if (ksEvrak) KsEvrakYaziKur(kok);   // evrak: basılı yazı daktilo, gerisi el yazısı (toon taramasının yerine)
            else if (ksToon)
            {
                // bütün yazılar el yazısı (Comic Relief; dilin kendi yazı tipi varsa dokunulmaz: AmToonYaziUygula). Sonradan kurulan
                // yazılar (tecrübe kutusu, pencere içerikleri) için saniyede bir yinelenir; tabela harfleri kurulurken (KsToonYazi).
                AmToonYaziUygula(kok);
                var tk = kok;
                kok.schedule.Execute(() => AmToonYaziUygula(tk)).Every(1000);
            }
            kurulumKok = kok;
            return true;
        }

        /// <summary>Toon: sonradan kurulan kalın yazıyı (tabela harfi) hemen el yazısına çevirir (saniyelik taramayı beklemesin).</summary>
        void KsToonYazi(TextElement t)
        {
            if (!ksToon || t == null) return;
            var f = AnaMenuGorselleri.ToonYaziKalin;
            if (f != null) t.style.unityFontDefinition = new StyleFontDefinition(FontDefinition.FromFont(f));
        }

        static void KsYuzdeYer(VisualElement e, float x0, float y0, float x1, float y1)
        {
            e.style.left = Length.Percent(x0 * 100f);
            e.style.top = Length.Percent(y0 * 100f);
            e.style.width = Length.Percent((x1 - x0) * 100f);
            e.style.height = Length.Percent((y1 - y0) * 100f);
        }

        /// <summary>
        /// Sahneyi ekrana "cover" serer: oranı korur, ekranı tam kaplar; taşan kısım yerlesim.json'daki hizaya göre kırpılır
        /// (yatayda çoğu sağdan: sağ taraf zaten formun arkasında; dikeyde çoğu alttan: zemin). Katmanlar ve tabela tuvalin
        /// içinde yüzdeyle durduğu için birlikte ölçeklenir. Ekranın boyu değişince (GeometryChangedEvent).
        /// </summary>
        void KsOlcekle()
        {
            if (ksKok == null || ksTuval == null || ksDoku == null || ksYer == null) return;
            var r = ksKok.contentRect;
            if (float.IsNaN(r.width) || float.IsNaN(r.height) || r.width < 1f || r.height < 1f) return;
            float dg0 = Mathf.Max(1, ksDoku.width), dy0 = Mathf.Max(1, ksDoku.height);
            float s = Mathf.Max(r.width / dg0, r.height / dy0);
            float dg = dg0 * s, dy = dy0 * s;
            ksTuval.style.left = -(dg - r.width) * ksYer.hizaX;
            ksTuval.style.top = -(dy - r.height) * ksYer.hizaY;
            ksTuval.style.width = dg;
            ksTuval.style.height = dy;
            if (ksSicakKap != null)
            {
                ksSicakKap.style.left = ksTuval.style.left;
                ksSicakKap.style.top = ksTuval.style.top;
                ksSicakKap.style.width = dg;
                ksSicakKap.style.height = dy;
            }
            ksTuvalG = dg;
            ksTuvalY = dy;
            ksTabelaG = (ksYer.tabela.x1 - ksYer.tabela.x0) * dg;
            ksTabelaY = (ksYer.tabela.y1 - ksYer.tabela.y0) * dy;
            KsTabelaBoy();
            KsArmaYerles(dg, dy);
            KsYaziYerles(ksYazilar, dg, dy, ksSonAd);
            KsYaziYerles(ksAltYazilar, dg, dy, AmgMontAltMetin);
        }

        /// <summary>
        /// Bir öğeyi resimdeki paralelkenara oturtur (arma, marka adı, tabela harfi). Yerel kutu (g x y px; merkezi mx, my) →
        /// yerel x ekseni U'ya (ux, uy: paralelkenarın yatay kenarı, px), y ekseni V'ye (vx, vy: dikey kenarı, px) gider.
        /// UI Toolkit'te eğme yok; dönüşüm 2x2 tekil değer ayrışımıyla döndür(θ) · ölçekle(s1, s2) · döndür(φ) yazılır ve iç içe
        /// üç elemana dağıtılır (dış: döndür, orta: ölçekle, iç: döndür; üçü de aynı boyda, dönme noktası merkez).
        /// </summary>
        static void KsEgikYerles(VisualElement dis, VisualElement orta, VisualElement ic, float mx, float my, float g, float y,
                                 float ux, float uy, float vx, float vy)
        {
            g = Mathf.Max(1f, g);
            y = Mathf.Max(1f, y);
            float m00 = ux / g, m01 = vx / y, m10 = uy / g, m11 = vy / y;      // yerel (1,0) -> (m00, m10), (0,1) -> (m01, m11)
            float e = (m00 + m11) * 0.5f, f = (m00 - m11) * 0.5f, gg = (m10 + m01) * 0.5f, h = (m10 - m01) * 0.5f;
            float q = Mathf.Sqrt(e * e + h * h), r = Mathf.Sqrt(f * f + gg * gg);
            float a1 = Mathf.Atan2(gg, f), a2 = Mathf.Atan2(h, e);
            float teta = (a2 + a1) * 0.5f, fi = (a2 - a1) * 0.5f;
            dis.style.left = mx - g * 0.5f;
            dis.style.top = my - y * 0.5f;
            dis.style.width = g;
            dis.style.height = y;
            dis.style.rotate = new Rotate(new Angle(teta * Mathf.Rad2Deg, AngleUnit.Degree));
            orta.style.scale = new Scale(new Vector3(q + r, q - r, 1f));
            ic.style.rotate = new Rotate(new Angle(fi * Mathf.Rad2Deg, AngleUnit.Degree));
        }

        /// <summary>Basılı armadaki simgenin kenarı / armanın kenarı (kenarda baskı payı kalsın).</summary>
        const float KsArmaSimgeOran = 0.72f;

        /// <summary>
        /// Basılı armalardaki simgeyi armanın perspektifine oturtur. Arma resimde bir paralelkenar: yerel kare (L x L px; L yatay
        /// kenarın boyu) armanın dörtgenine gider (KsEgikYerles), simge karenin ortasında.
        /// </summary>
        void KsArmaYerles(float dg, float dy)
        {
            foreach (var k in ksArmalar)
            {
                var a = k.a;
                float ux = 2f * a.ux * dg, uy = 2f * a.uy * dy, vx = 2f * a.vx * dg, vy = 2f * a.vy * dy;
                float L = Mathf.Max(1f, Mathf.Sqrt(ux * ux + uy * uy));
                KsEgikYerles(k.dis, k.orta, k.ic, a.cx * dg, a.cy * dy, L, L, ux, uy, vx, vy);
                k.simge.style.width = L * KsArmaSimgeOran;
                k.simge.style.height = L * KsArmaSimgeOran;
            }
        }

        /// <summary>Bölge bundan fazla yan duruyorsa (resimdeki eni / gerçek oranına göre olması gereken eni) ad yazılmaz: okunmaz.</summary>
        const float KsYaziEnAzDonukluk = 0.6f;

        /// <summary>
        /// Kumaşa basılı şirket adının öğeleri (tuvalde; sınıflar onek, onek-orta, onek-ic, onek-metin: kurulumda "ks-yazi",
        /// ana menü garajında "am-garaj-yazi"). Bölge geçersizse (eski / bozuk yerleşim) null.
        /// </summary>
        static KsYaziEl KsYaziKur(VisualElement tuval, KsYazi a, string onek)
        {
            if (tuval == null || a == null || a.oran < 0.05f) return null;
            if ((Mathf.Abs(a.ux) + Mathf.Abs(a.uy)) < 1e-5f || (Mathf.Abs(a.vx) + Mathf.Abs(a.vy)) < 1e-5f) return null;
            var k = new KsYaziEl { a = a, dis = U.Gecirgen(tuval, onek) };
            k.orta = U.Gecirgen(k.dis, onek + "-orta");
            k.ic = U.Gecirgen(k.orta, onek + "-ic");
            k.yazi = U.Kalin(k.ic, "", onek + "-metin");
            k.yazi.style.whiteSpace = WhiteSpace.NoWrap;   // ".yazi" (Kurye.uss) satır kırar; baskı tek satır
            // u358: kaskın yanındaki ad referans fotoğraftaki logo gibi eğik (el yazısı havası; toon'da el yazısı yazı tipiyle);
            // kask katmanının üstüne taşındığı için tıklamayı tutmaz (montun sıcak noktası altında kalabilir)
            if (AmgKaskMi(a))
            {
                k.yazi.style.unityFontStyleAndWeight = FontStyle.BoldAndItalic;
                k.yazi.pickingMode = PickingMode.Ignore;
            }
            k.dis.style.display = DisplayStyle.None;      // yeri belli olana kadar
            return k;
        }

        /// <summary>
        /// Şirket adlarını bölgelerinin perspektifine oturtur ve yazı boyunu ayarlar. Yerel kutu: boyu dörtgenin dikey kenarı (px),
        /// eni boy × oran (bölgenin gerçek oranı: ad kumaşta nasıl duruyorsa öyle dizilir, perspektif kutuyu daraltır / eğer).
        /// Kameraya çok yan duran ya da çok küçük bölge gizlenir. dg, dy: tuvalin boyu (px).
        /// </summary>
        static void KsYaziYerles(List<KsYaziEl> yazilar, float dg, float dy, string ad)
        {
            foreach (var k in yazilar) KsYaziTekYerles(k, dg, dy, ad);
        }

        /// <summary>
        /// Tek bir baskıyı dörtgenine oturtur (KsYaziYerles'in gövdesi). Dörtgen: etkileşim karesi veriliyse (k.kare; mont
        /// sallanırken) o, yoksa yerleşimdeki taban yeri (k.a). Oran ve ışık hep tabandan.
        /// </summary>
        static void KsYaziTekYerles(KsYaziEl k, float dg, float dy, string ad)
        {
            if (k == null || dg < 1f || dy < 1f) return;
            var a = k.a;
            var q = k.kare;
            float cx = q != null ? q.cx : a.cx, cy = q != null ? q.cy : a.cy;
            float ux = 2f * (q != null ? q.ux : a.ux) * dg, uy = 2f * (q != null ? q.uy : a.uy) * dy;
            float vx = 2f * (q != null ? q.vx : a.vx) * dg, vy = 2f * (q != null ? q.vy : a.vy) * dy;
            float en = Mathf.Sqrt(ux * ux + uy * uy), boy = Mathf.Sqrt(vx * vx + vy * vy);
            k.kutuY = boy;
            k.kutuG = boy * a.oran;
            k.gorunur = boy >= 4f && en >= k.kutuG * KsYaziEnAzDonukluk;
            k.dis.style.display = k.gorunur ? DisplayStyle.Flex : DisplayStyle.None;
            if (!k.gorunur) return;
            KsEgikYerles(k.dis, k.orta, k.ic, cx * dg, cy * dy, k.kutuG, k.kutuY, ux, uy, vx, vy);
            KsYaziBoy(k, ad);
        }

        /// <summary>Adı kutuya tek satır sığdıran yazı boyu: en çok kutunun boyunun 0,72'si; uzun ad küçülür (harf enleri AmgHarfEni).</summary>
        static void KsYaziBoy(KsYaziEl k, string ad)
        {
            float birim = 0f;
            foreach (char c in ad ?? "") birim += AmgHarfEni(c);
            float boy = Mathf.Min(k.kutuY * 0.72f, k.kutuG * 0.94f / Mathf.Max(birim, 1.6f));
            k.yazi.style.fontSize = Mathf.Max(1f, boy);
        }

        /// <summary>Adı yazar ve yazı boyunu yeniler (ad değişince).</summary>
        static void KsYaziMetin(List<KsYaziEl> yazilar, string ad)
        {
            foreach (var k in yazilar)
            {
                U.Metin(k.yazi, ad ?? "");
                if (k.gorunur) KsYaziBoy(k, ad);
            }
        }

        /// <summary>Baskı rengi: ikincil renk (katman tonuyla) × kumaşın o bölgedeki ışığı.</summary>
        static void KsYaziBoya(List<KsYaziEl> yazilar, Color ikincilTon)
        {
            foreach (var k in yazilar)
                k.yazi.style.color = new Color(ikincilTon.r * k.a.r, ikincilTon.g * k.a.g, ikincilTon.b * k.a.b, 0.92f);
        }

        /// <summary>İki arma aynı mı (simge, desen, renkler, ad): sahne yalnız değişince yeniden boyanır.</summary>
        static bool KsArmaAyni(ArmaVeri a, ArmaVeri b) =>
            a.simge == b.simge && a.desen == b.desen && a.sekil == b.sekil && a.ana == b.ana && a.ikincil == b.ikincil && a.simgeRenk == b.simgeRenk &&
            a.zeminRenk == b.zeminRenk && a.desenRenk == b.desenRenk && a.ad == b.ad;

        /// <summary>
        /// Kurulum ekranında o an seçili arma: simge, desen ve simge rengi CompanyProfile'dan (ArmaVeri.Simdiki; kurulum formu
        /// seçimi oraya yazar), renkler ve ad formun canlı değerlerinden (henüz CompanyProfile'a yazılmamış olabilir).
        /// </summary>
        ArmaVeri KsArmaVerisi()
        {
            var v = ArmaVeri.Simdiki;
            v.ana = primary;
            v.ikincil = secondary;
            v.ad = (companyName ?? "").Trim();
            return v;
        }

        /// <summary>Tabeladaki logo ve yazının boyu: tabelanın ekrandaki boyuna ve adın uzunluğuna göre (uzun ad küçülür, taşmaz).</summary>
        void KsTabelaBoy()
        {
            if (ksTabela == null || ksTabelaG < 1f || ksTabelaY < 1f) return;
            float ic = ksTabelaG * 0.84f;                    // kenardaki çizginin içi
            float logo = ksTabelaY * 0.50f;
            float ara = ksTabelaY * 0.14f;
            int n = Mathf.Max(5, (ksSonAd ?? "").Length);
            float yazi = Mathf.Min(ksTabelaY * 0.40f, (ic - logo - ara) / (n * 0.62f));
            yazi = Mathf.Max(6f, yazi);
            ksTabelaLogo.style.width = logo;
            ksTabelaLogo.style.height = logo;
            float yay = logo * 0.22f;
            ksTabelaLogo.style.borderTopLeftRadius = yay;
            ksTabelaLogo.style.borderTopRightRadius = yay;
            ksTabelaLogo.style.borderBottomLeftRadius = yay;
            ksTabelaLogo.style.borderBottomRightRadius = yay;
            float cerceve = Mathf.Max(1f, logo * 0.05f);   // ince ikincil renk çerçeve: ana renkli arma ana renkli levhada seçilsin
            ksTabelaLogo.style.borderLeftWidth = cerceve;
            ksTabelaLogo.style.borderRightWidth = cerceve;
            ksTabelaLogo.style.borderTopWidth = cerceve;
            ksTabelaLogo.style.borderBottomWidth = cerceve;
            ksTabelaArma.style.width = logo - 2f * cerceve;    // arma çerçevenin içini doldurur (boy satır içi: armanın kendi USS'ini ezer)
            ksTabelaArma.style.height = logo - 2f * cerceve;
            ksTabelaYaziBoy = yazi;
            ksTabelaAdKap.style.marginLeft = ara;
            foreach (var h in ksHarfler) KsHarfBoy(h);
            foreach (var h in ksOlenHarfler) KsHarfBoy(h);
        }

        /// <summary>Harfin yazı boyu (boşluk: bölünmez boşluk + en az en, etiket sıfır enli ölçülmesin).</summary>
        void KsHarfBoy(KsHarf h)
        {
            h.el.style.fontSize = ksTabelaYaziBoy;
            if (h.c == " ") h.el.style.minWidth = ksTabelaYaziBoy * 0.28f;
        }

        /// <summary>
        /// Adı tabelada harf harf dizilecek parçalara böler: her parça bir "yazı öğesi" (vekil çiftler ve birleşen işaretler
        /// bölünmez). Harfleri birbirine bağlanan ya da sağdan sola yazılan yazılarda (Arapça, İbranice, Hint yazıları, Tayca…)
        /// ad tek parça kalır: harf harf bölmek biçimlendirmeyi bozar (o zaman ad bütün olarak yerine oturur).
        /// </summary>
        static List<string> KsHarflereBol(string ad)
        {
            var liste = new List<string>();
            if (string.IsNullOrEmpty(ad)) return liste;
            foreach (char c in ad)
                if ((c >= 0x0590 && c <= 0x08FF) || (c >= 0x0900 && c <= 0x0EFF) || (c >= 0xFB1D && c <= 0xFDFF) || (c >= 0xFE70 && c <= 0xFEFF))
                {
                    liste.Add(ad);
                    return liste;
                }
            var e = System.Globalization.StringInfo.GetTextElementEnumerator(ad);
            while (e.MoveNext()) liste.Add(e.GetTextElement());
            return liste;
        }

        /// <summary>
        /// Tabeladaki adı yeniler (ad değişince): eskiyle ortak baş ve son yerinde kalır; aradaki eski harfler kalkar (yerinde,
        /// akıştan çıkarak: solar ve yükselir), yeni harfler yukarıdan düşüp yerine oturur. Her harfin kendi zamanı var: hızlı
        /// yazarken önceki harf oturmasını beklemeden sıradaki başlar. Birden çok harf birden gelince (ekran açılışı, yapıştırma)
        /// sırayla, kısa gecikmeyle düşerler.
        /// </summary>
        void KsTabelaAdYaz(string ad)
        {
            if (ksTabelaAdKap == null) return;
            var yeni = KsHarflereBol(ad);
            int eski = ksHarfler.Count, bas = 0, son = 0;
            while (bas < eski && bas < yeni.Count && ksHarfler[bas].c == yeni[bas]) bas++;
            while (son < eski - bas && son < yeni.Count - bas && ksHarfler[eski - 1 - son].c == yeni[yeni.Count - 1 - son]) son++;
            float simdi = Time.unscaledTime;
            for (int i = eski - son - 1; i >= bas; i--)
            {
                var h = ksHarfler[i];
                ksHarfler.RemoveAt(i);
                var r = h.el.layout;
                // yeri henüz hesaplanmamış (aynı karede yazılıp silinmiş) ya da hiç görünmemiş harf doğrudan kalkar
                if (float.IsNaN(r.x) || float.IsNaN(r.y) || r.width <= 0f || simdi < h.dogum) { h.el.RemoveFromHierarchy(); continue; }
                h.el.style.position = Position.Absolute;
                h.el.style.left = r.x;
                h.el.style.top = r.y;
                h.olum = simdi;
                ksOlenHarfler.Add(h);
            }
            while (ksOlenHarfler.Count > KsHarfEnCokOlen)
            {
                ksOlenHarfler[0].el.RemoveFromHierarchy();
                ksOlenHarfler.RemoveAt(0);
            }
            int adet = yeni.Count - son - bas;
            float kademe = adet > 1 ? Mathf.Min(0.03f, 0.36f / adet) : 0f;
            for (int k = 0; k < adet; k++)
            {
                string c = yeni[bas + k];
                var h = new KsHarf { c = c, dogum = simdi + k * kademe };
                h.el = U.Kalin(ksTabelaAdKap, c == " " ? "\u00A0" : c, "ks-tabela-ad", "ks-tabela-harf");
                h.el.pickingMode = PickingMode.Ignore;
                h.el.enableRichText = false;                   // "<" gibi harfler etiket sanılmasın
                h.el.style.whiteSpace = WhiteSpace.NoWrap;     // ".yazi" (Kurye.uss) satır kırar
                h.el.style.color = ksTabelaYaziRenk;
                h.el.style.opacity = 0f;
                KsToonYazi(h.el);
                KsHarfBoy(h);
                if (bas + k < ksHarfler.Count) h.el.PlaceBehind(ksHarfler[bas + k].el);   // akışta sıradaki yaşayan harfin önüne
                ksHarfler.Insert(bas + k, h);
            }
        }

        /// <summary>
        /// Her kare: oturmakta olan harfler (yukarıdan düşer, büyükten küçülür, hafifçe aşıp yerine oturur) ve kalkanlar (yükselir,
        /// solar; bitince kaldırılır). Oturmuş harflere dokunulmaz.
        /// </summary>
        void KsHarfYaz()
        {
            float simdi = Time.unscaledTime, boy = ksTabelaYaziBoy;
            foreach (var h in ksHarfler)
            {
                if (h.oturdu) continue;
                float t = (simdi - h.dogum) / KsHarfDogumSn;
                if (t < 0f) continue;                          // sırası gelmedi (görünmez bekler)
                if (t >= 1f)
                {
                    h.oturdu = true;
                    h.el.style.translate = new Translate(0f, 0f);
                    h.el.style.scale = new Scale(Vector3.one);
                    h.el.style.opacity = 1f;
                    continue;
                }
                float g = t - 1f;
                float y = 1f + 2.70158f * g * g * g + 1.70158f * g * g;      // geri tepmeli yavaşlama: hedefi biraz aşar, oturur
                float s = 1f + 0.38f * (1f - Mathf.Clamp01(y));
                h.el.style.translate = new Translate(0f, -(1f - y) * boy * 0.55f);
                h.el.style.scale = new Scale(new Vector3(s, s, 1f));
                h.el.style.opacity = Mathf.Clamp01(t * 3.5f);
            }
            for (int i = ksOlenHarfler.Count - 1; i >= 0; i--)
            {
                var h = ksOlenHarfler[i];
                float t = (simdi - h.olum) / KsHarfOlumSn;
                if (t >= 1f)
                {
                    h.el.RemoveFromHierarchy();
                    ksOlenHarfler.RemoveAt(i);
                    continue;
                }
                float s = 1f + 0.12f * t;
                h.el.style.translate = new Translate(0f, -t * t * boy * 0.5f);
                h.el.style.scale = new Scale(new Vector3(s, s, 1f));
                h.el.style.opacity = (1f - t) * (1f - t);
            }
        }

        /// <summary>Katmanı boyayan renk: şirket rengi, tam siyahta bile gölge / parlama biraz seçilsin diye tabanı hafif kaldırılmış.</summary>
        static Color KsTon(Color c) => new Color(c.r * 0.94f + 0.06f, c.g * 0.94f + 0.06f, c.b * 0.94f + 0.06f, 1f);

        /// <summary>KurulumYaz'dan her kare: renk, arma (simge / desen / simge rengi) ya da ad değiştiyse sahnedeki katmanları, tabelayı, basılı armaları ve adları günceller.</summary>
        void KsYaz()
        {
            if (!ksAktif || ksTuval == null) return;
            KtYaz();
            var arma = KsArmaVerisi();
            bool renk = !ksBoyandi || ksSonAna != primary || ksSonIkincil != secondary;
            if (renk)
            {
                ksSonAna = primary;
                ksSonIkincil = secondary;
                for (int i = 0; i < ksKatmanEl.Count; i++)
                    ksKatmanEl[i].style.unityBackgroundImageTintColor = KsTon(ksKatmanRenk[i] == 1 ? secondary : primary);
                // Tabela yazısı boyanmış (ışık almış) levhanın üstünde: düz arayüz rengi biraz kısılır, sahneye otursun
                Color yazi = U.A(Color.Lerp(secondary, Color.black, 0.10f), 0.96f);
                ksTabelaYaziRenk = yazi;
                foreach (var h in ksHarfler) h.el.style.color = yazi;
                foreach (var h in ksOlenHarfler) h.el.style.color = yazi;
                ksTabelaLogo.style.borderLeftColor = yazi;
                ksTabelaLogo.style.borderRightColor = yazi;
                ksTabelaLogo.style.borderTopColor = yazi;
                ksTabelaLogo.style.borderBottomColor = yazi;
                // armanın köşesi çerçeveninkinden yuvarlaksa arada levha değil armanın zemini görünsün
                ksTabelaLogo.style.backgroundColor = U.A(Color.Lerp(primary, Color.black, 0.12f), 1f);
                // kumaşa basılı ad: ikincil renk, kumaşın ışığıyla (ana katman da aynı ışıkla boyanır)
                KsYaziBoya(ksYazilar, KsTon(secondary));
                // montun göğsündeki ad ve altındaki satır beyaz baskı (gövde çok açıksa koyu; ana menüdekiyle aynı: UiAnaMenuTakvim.cs)
                AmgMontYaziBoya(ksYazilar, ksAltYazilar, primary);
            }
            if (renk || !KsArmaAyni(arma, ksSonArma))
            {
                ksSonArma = arma;
                // tabela logosu: tam arma; renkler levhadaki yazı gibi biraz kısılır (sahneye otursun)
                var t = arma;
                t.ana = U.A(Color.Lerp(arma.ana, Color.black, 0.12f), 1f);
                t.ikincil = U.A(Color.Lerp(arma.ikincil, Color.black, 0.10f), 1f);
                t.simgeRenk = U.A(Color.Lerp(arma.simgeRenk, Color.black, 0.10f), 1f);
                // seçilmiş zemin / desen rengi de aynı oranda kısılır (otomatikse kısılmış ana / ikincil renkten gelir)
                if (arma.ZeminSecili) t.zeminRenk = U.A(Color.Lerp(arma.zeminRenk, Color.black, 0.12f), 1f);
                if (arma.DesenSecili) t.desenRenk = U.A(Color.Lerp(arma.desenRenk, Color.black, 0.10f), 1f);
                UiArma.Boya(ksTabelaArma, t);
                // şekilli armada (kalkan, rozet...) kare çerçeve ve zemini gizlenir: arma levhada kendi konturuyla durur
                bool sekilli = UiArma.Sekilli(t);
                Color cerceve = sekilli ? Color.clear : ksTabelaYaziRenk;
                ksTabelaLogo.style.borderLeftColor = cerceve;
                ksTabelaLogo.style.borderRightColor = cerceve;
                ksTabelaLogo.style.borderTopColor = cerceve;
                ksTabelaLogo.style.borderBottomColor = cerceve;
                ksTabelaLogo.style.backgroundColor = sekilli ? Color.clear : UiArma.ZeminRengi(t);   // armanın (kısılmış) zemini
                // basılı armalardaki simge / harf: baskı gibi ana renk, armanın ışığıyla (ikincil katman da aynı ışıkla boyanır)
                var ton = KsTon(primary);
                foreach (var k in ksArmalar)
                    UiArma.BoyaSimge(k.simge, arma, new Color(ton.r * k.a.r, ton.g * k.a.g, ton.b * k.a.b, 0.96f));
            }
            ksBoyandi = true;
            string ad = arma.ad;
            if (ad != ksSonAd)
            {
                ksSonAd = ad;
                KsTabelaAdYaz(ad);
                KsTabelaBoy();
                KsYaziMetin(ksYazilar, ad);
            }
            KsHarfYaz();   // tabeladaki harfler: yerine oturanlar ve kalkanlar
            KeYaz();   // etkileşim kareleri (UiKurulumEtkilesim.cs)
            // toon: render tuvaline fırça filtresi (kaynayan kenar, gren; yazı ve düğmelere değil). Kendi içinde saniyede 6 kez
            // yenilenir, filtre kapalıysa söker. Ekran görünmüyorken (ana menü, kayıtlar) boşuna takılmasın.
            if (ksToon)
            {
                var hedef = ksFiltreKap ?? ksTuval;   // ekran boyundaki kap
                if (anaEkran == AnaEkran.Kurulum) FircaFiltre.Uygula(hedef, Time.unscaledTime);
                else FircaFiltre.Kaldir(hedef);
            }
        }

        /// <summary>KurulumKaldir'dan: sahne elemanları ekranla birlikte yok edildi.</summary>
        void KsSifirla()
        {
            ksAktif = false;
            if (ksToon) FircaFiltre.Kaldir(ksFiltreKap ?? ksTuval);
            ksToon = false;
            ksEvrak = false;
            ksEvrakImza = ksEvrakDosyaNo = null;
            ksEvrakNasil = null;
            ksEvrakTest = null;
            ksEvrakDaireler.Clear();
            ksEvrakKarolar.Clear();
            ksFiltreKap = null;
            ksKok = ksTuval = ksTabela = ksTabelaLogo = ksTabelaArma = ksTabelaAdKap = ksSicakKap = null;
            ksHarfler.Clear();
            ksOlenHarfler.Clear();
            ksKatmanEl.Clear();
            ksKatmanRenk.Clear();
            ksArmalar.Clear();
            ksYazilar.Clear();
            ksAltYazilar.Clear();
            ksDoku = null;
            ksYer = null;
            ksTuvalG = ksTuvalY = 0f;
            ksSonAd = null;
            ksBoyandi = false;
            KeSifirla();
        }
    }
}
