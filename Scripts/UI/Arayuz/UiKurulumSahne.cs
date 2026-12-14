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

        public static KurulumSahneYerlesim Yukle()
        {
            KurulumSahneYerlesim y = null;
            var ta = Resources.Load<TextAsset>("UI/Kurulum/yerlesim");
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
    /// </summary>
    public static class KurulumSahneGorselleri
    {
        static bool arandi;
        static Texture2D sahne;
        static StyleSheet stil;
        static KurulumSahneYerlesim yerlesim;
        static readonly Dictionary<string, Texture2D> katmanlar = new Dictionary<string, Texture2D>();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi() { arandi = false; sahne = null; stil = null; yerlesim = null; katmanlar.Clear(); }

        static void Ara()
        {
            if (arandi) return;
            arandi = true;
            sahne = Resources.Load<Texture2D>("UI/Kurulum/sahne");
            stil = Resources.Load<StyleSheet>("UI/Arayuz/Kurulum3D");
            if (sahne == null) return;   // sessizce: eski görünüm
            if (stil == null) { Debug.LogWarning("Kurye Tycoon · kurulum sahnesi stili bulunamadı: Resources/UI/Arayuz/Kurulum3D.uss"); sahne = null; return; }   // dil:yok
            yerlesim = KurulumSahneYerlesim.Yukle();
        }

        public static Texture2D Sahne { get { Ara(); return sahne; } }
        public static StyleSheet Stil { get { Ara(); return stil; } }
        public static KurulumSahneYerlesim Yerlesim { get { Ara(); return yerlesim; } }

        /// <summary>Resources/UI/Kurulum/katman_&lt;kod&gt;.png (yoksa null: o katman çizilmez).</summary>
        public static Texture2D Katman(string kod)
        {
            if (string.IsNullOrEmpty(kod)) return null;
            if (katmanlar.TryGetValue(kod, out var t)) return t;
            t = Resources.Load<Texture2D>("UI/Kurulum/katman_" + kod);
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
        VisualElement ksKok, ksTuval, ksTabela, ksTabelaLogo, ksTabelaArma;
        Label ksTabelaAd;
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
            kok.style.backgroundColor = new Color(0.047f, 0.035f, 0.027f);   // açık temadaki mavi-gri zemini ezer (sahnenin altında)
            ksKok = kok;

            // Sahne ve boyanan katmanlar (yer ve boy KsOlcekle'den; katmanlar tuvalin içinde yüzdeyle)
            ksTuval = U.Gecirgen(kok, "ks-tuval");
            ksTuval.style.backgroundImage = new StyleBackground(doku);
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
            ksTabela = U.Gecirgen(ksTuval, "ks-tabela");
            KsYuzdeYer(ksTabela, ksYer.tabela.x0, ksYer.tabela.y0, ksYer.tabela.x1, ksYer.tabela.y1);
            // tabela logosu: ince ikincil renk çerçeve (ks-tabela-logo) içinde tam arma (zemin + desen + simge / harf; UiArma)
            ksTabelaLogo = U.Gecirgen(ksTabela, "ks-tabela-logo");
            ksTabelaArma = UiArma.Kur(ksTabelaLogo, "ks-tabela-arma");
            ksTabelaArma.pickingMode = PickingMode.Ignore;
            ksTabelaAd = U.Kalin(ksTabela, "", "ks-tabela-ad");
            ksTabelaAd.style.whiteSpace = WhiteSpace.NoWrap;   // ".yazi" (Kurye.uss) satır kırar; tabelada tek satır
            // şirket adı kumaşa basılı (çanta, mont): armaların altında çizilsin diye önce
            ksYazilar.Clear();
            ksAltYazilar.Clear();
            foreach (var a in ksYer.yazilar)
            {
                var k = KsYaziKur(ksTuval, a, "ks-yazi");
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
            KeKur();   // etkileşimler: sıcak noktalar, kare yamaları, saat ibreleri, toz (UiKurulumEtkilesim.cs)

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
            kurulumKok = kok;
            return true;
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
            a.simge == b.simge && a.desen == b.desen && a.ana == b.ana && a.ikincil == b.ikincil && a.simgeRenk == b.simgeRenk && a.ad == b.ad;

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
            ksTabelaAd.style.fontSize = yazi;
            ksTabelaAd.style.marginLeft = ara;
        }

        /// <summary>Katmanı boyayan renk: şirket rengi, tam siyahta bile gölge / parlama biraz seçilsin diye tabanı hafif kaldırılmış.</summary>
        static Color KsTon(Color c) => new Color(c.r * 0.94f + 0.06f, c.g * 0.94f + 0.06f, c.b * 0.94f + 0.06f, 1f);

        /// <summary>KurulumYaz'dan her kare: renk, arma (simge / desen / simge rengi) ya da ad değiştiyse sahnedeki katmanları, tabelayı, basılı armaları ve adları günceller.</summary>
        void KsYaz()
        {
            if (!ksAktif || ksTuval == null) return;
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
                ksTabelaAd.style.color = yazi;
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
                UiArma.Boya(ksTabelaArma, t);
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
                U.Metin(ksTabelaAd, ad);
                KsTabelaBoy();
                KsYaziMetin(ksYazilar, ad);
            }
            KeYaz();   // etkileşim kareleri (UiKurulumEtkilesim.cs)
        }

        /// <summary>KurulumKaldir'dan: sahne elemanları ekranla birlikte yok edildi.</summary>
        void KsSifirla()
        {
            ksAktif = false;
            ksKok = ksTuval = ksTabela = ksTabelaLogo = ksTabelaArma = null;
            ksTabelaAd = null;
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
