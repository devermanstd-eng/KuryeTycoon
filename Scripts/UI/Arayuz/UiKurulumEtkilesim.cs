using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Kurulum sahnesinde tıklanabilir bir nesne (yerlesim.json > etkilesimler; Tools/Blender/kurulum_sahne.py yazar).
    /// x0..y1: sıcak nokta; kx0..ky1: karelerin (e_&lt;kod&gt;_&lt;k&gt;.png, varsa _ana / _ikincil) sahnedeki yeri (0–1).
    /// tur: "dizi" (kareler oynar, tabana döner) | "cark" (döngüsel: kare + 1 eşit duruş tam tur eder; tıklayınca döner,
    /// yavaşlayarak durur ve durduğu karede kalır: pedal) | "anahtar" (tıkla: yama kalır; yine tıkla: kalkar. kare &gt; 1 ise kareler
    /// ileri oynar ve son karede kalır, yine tıklayınca geri oynar: dizüstünün kapağı) | "saat" (ibresiz kadran yaması hep durur,
    /// ibreleri arayüz çizer; cx, cy merkez, r kadran yarıçapı = resim genişliğinin oranı).
    /// yazilar: karelerle birlikte yer değiştiren baskılar (mont sallanırken göğsündeki şirket adı ve altındaki satır); eski
    /// yerlesim.json'da yok (boş: yazı taban yerinde kalır ama yamanın üstünde görünür).
    /// </summary>
    [Serializable]
    public class KsEtkilesim
    {
        public string kod, tur, ses;
        public int kare, tekrar;
        public float fps;
        public float x0, y0, x1, y1, kx0, ky0, kx1, ky1;
        public bool ana, ikincil;
        public float cx, cy, r;
        public KsKareYazi[] yazilar;
    }

    /// <summary>Bir baskı bölgesinin bir karedeki dörtgeni (KsYazi ile aynı alanlar: merkez, sağ ve alt kenar ortasına vektörler; 0–1).</summary>
    [Serializable]
    public class KsDortgen { public float cx, cy, ux, uy, vx, vy; }

    /// <summary>Etkileşimin kareleriyle birlikte hareket eden baskı: kod = yerlesim.json &gt; yazilar'daki kod; kare[k] = (k + 1). karedeki dörtgen.</summary>
    [Serializable]
    public class KsKareYazi { public string kod; public KsDortgen[] kare; }

    /// <summary>
    /// Kurulum sahnesinin etkileşim sesleri: dosya yok, koddan sentezlenir (SesSentez) ve GameSounds üzerinden efekt ses
    /// düzeyiyle çalınır (Ayarlar > Ses kapalıysa çalmaz). zil: iki vuruşlu çan ("çın çın"); pedal: zincir / serbest dişli
    /// tıkırtısı; tik: anahtar tıkı; mont: kumaş hışırtısı; saat: hızlanan tik taklar; kapak: dizüstü kapağının kapanışı
    /// (hava + yumuşak "tok"). Bilinmeyen ad (ör. "kapak_ac": kapak açılırken) tık sesi çalar.
    /// </summary>
    public static class KurulumSesleri
    {
        const int Hiz = 44100;
        static readonly Dictionary<string, AudioClip> klipler = new Dictionary<string, AudioClip>();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi() { klipler.Clear(); }

        public static void Cal(string ad)
        {
            if (string.IsNullOrEmpty(ad) || !GameSounds.Enabled || Application.isBatchMode) return;
            if (!klipler.TryGetValue(ad, out var k) || k == null)
            {
                float[] d = ad switch
                {
                    "zil" => Zil(),
                    "pedal" => Pedal(),
                    "mont" => Mont(),
                    "saat" => Saat(),
                    "kapak" => Kapak(),
                    _ => Tik(),
                };
                k = SesSentez.Klip("Kurulum_" + ad, d, Hiz);
                klipler[ad] = k;
            }
            float ses = ad == "zil" ? 0.55f : ad == "mont" ? 0.5f : ad == "tik" ? 0.6f : ad == "kapak" ? 0.55f : 0.45f;
            GameSounds.PlayKlip(k, ses);
        }

        /// <summary>Bisiklet zili: iki vuruş, her biri kısa metalik çarpma + uyumsuz üst tonlu çan.</summary>
        static float[] Zil()
        {
            var d = new float[(int)(1.1f * Hiz)];
            float[] ust = { 2.76f, 5.4f, 8.93f }, ustSes = { 0.45f, 0.22f, 0.08f };
            foreach (double bas in new[] { 0.0, 0.17 })
            {
                int b = (int)(bas * Hiz);
                for (int j = 0; j < (int)(0.02f * Hiz) && b + j < d.Length; j++)
                {
                    float t = j / (float)Hiz;
                    d[b + j] += Mathf.Sin(SesSentez.Pi2 * 6200f * t) * Mathf.Exp(-t * 220f) * 0.3f;
                }
                SesSentez.Vurmali(d, Hiz, bas + 0.004, 2093f, 0.6f, 0.16f, ust, ustSes, false);
                SesSentez.Vurmali(d, Hiz, bas + 0.004, 2110f, 0.25f, 0.2f, ust, ustSes, false);   // hafif vuru: çan titreşimi
            }
            SesSentez.Normallestir(d, 0.85f);
            return d;
        }

        static void Tikirti(float[] d, System.Random r, double basSn, float f, float ses, float sonum)
        {
            int b = (int)(basSn * Hiz);
            for (int j = 0; j < (int)(0.03f * Hiz) && b + j < d.Length; j++)
            {
                float t = j / (float)Hiz;
                float g = (float)r.NextDouble() * 2f - 1f;
                d[b + j] += (g * 0.55f + Mathf.Sin(SesSentez.Pi2 * f * t) * 0.6f) * Mathf.Exp(-t * sonum) * ses;
            }
        }

        /// <summary>Pedal iki tur: serbest dişlinin tıkırtısı (hızlanıp yavaşlar) ve altında hafif zincir hışırtısı.</summary>
        static float[] Pedal()
        {
            var d = new float[(int)(1.5f * Hiz)];
            var r = new System.Random(5);
            double t = 0.01;
            int n = 0;
            while (t < 1.38)
            {
                Tikirti(d, r, t, 3100f + 500f * (float)r.NextDouble(), n % 2 == 0 ? 0.9f : 0.6f, 260f);
                float p = (float)(t / 1.4);
                t += 0.085 - 0.045 * Mathf.Sin(p * Mathf.PI);     // ortada sık, başta ve sonda seyrek
                n++;
            }
            var h = SesSentez.Beyaz(d.Length, r);
            SesSentez.AlcakGecir(h, Hiz, 1400f);
            for (int j = 0; j < d.Length; j++)
            {
                float p = j / (float)d.Length;
                d[j] += h[j] * 0.12f * Mathf.Sin(p * Mathf.PI);
            }
            SesSentez.Normallestir(d, 0.8f);
            return d;
        }

        /// <summary>Anahtar tıkı: çok kısa parlak çarpma + alçak "tok".</summary>
        static float[] Tik()
        {
            var d = new float[(int)(0.12f * Hiz)];
            var r = new System.Random(3);
            Tikirti(d, r, 0.0, 2400f, 1f, 420f);
            for (int j = 0; j < d.Length; j++)
            {
                float t = j / (float)Hiz;
                d[j] += Mathf.Sin(SesSentez.Pi2 * 190f * t) * Mathf.Exp(-t * 70f) * 0.5f;
            }
            Tikirti(d, r, 0.022, 1700f, 0.45f, 500f);
            SesSentez.Normallestir(d, 0.85f);
            return d;
        }

        /// <summary>Mont hışırtısı: alçak geçirgenden geçmiş gürültü, iki üç yumuşak dalga hâlinde.</summary>
        static float[] Mont()
        {
            var r = new System.Random(9);
            int n = (int)(0.75f * Hiz);
            var d = SesSentez.Beyaz(n, r);
            SesSentez.AlcakGecir(d, Hiz, 3200f);
            for (int j = 0; j < n; j++)
            {
                float p = j / (float)n;
                float dalga = Mathf.Pow(Mathf.Abs(Mathf.Sin(p * Mathf.PI * 3f)), 1.5f);
                d[j] *= dalga * (1f - p) * Mathf.Min(1f, p / 0.03f);
            }
            SesSentez.Normallestir(d, 0.7f);
            return d;
        }

        /// <summary>
        /// Dizüstü kapağı kapanırken: kısa hava hışırtısı, kapak oturduğunda (~0,18 sn; kapanış kareleri 7 kare / 40 fps) yumuşak alçak
        /// "tok" ve mıknatısın küçük tıkı.
        /// </summary>
        static float[] Kapak()
        {
            var d = new float[(int)(0.48f * Hiz)];
            var r = new System.Random(17);
            var h = SesSentez.Beyaz(d.Length, r);
            SesSentez.AlcakGecir(h, Hiz, 1100f);
            const float vurus = 0.18f;   // kapağın oturduğu an: kare sayısı / fps (yerlesim.json > dizustu)
            for (int j = 0; j < d.Length; j++)
            {
                float t = j / (float)Hiz;
                float hava = Mathf.Clamp01(t / vurus);
                d[j] += h[j] * 0.10f * hava * hava * (t < vurus ? 1f : Mathf.Exp(-(t - vurus) * 60f));
                if (t >= vurus)
                {
                    float u = t - vurus;
                    d[j] += Mathf.Sin(SesSentez.Pi2 * 118f * u) * Mathf.Exp(-u * 36f) * 0.8f
                          + Mathf.Sin(SesSentez.Pi2 * 236f * u) * Mathf.Exp(-u * 60f) * 0.25f
                          + h[j] * 0.3f * Mathf.Exp(-u * 70f);
                }
            }
            Tikirti(d, r, vurus + 0.006, 2100f, 0.22f, 650f);
            SesSentez.Normallestir(d, 0.75f);
            return d;
        }

        /// <summary>Saat kurma: hızlanıp yavaşlayan tik taklar.</summary>
        static float[] Saat()
        {
            var d = new float[(int)(1.7f * Hiz)];
            var r = new System.Random(13);
            double t = 0.01;
            int n = 0;
            while (t < 1.6)
            {
                Tikirti(d, r, t, n % 2 == 0 ? 2300f : 1750f, 0.8f, 340f);
                float p = (float)(t / 1.6);
                t += 0.16 - 0.11 * Mathf.Sin(p * Mathf.PI);
                n++;
            }
            SesSentez.Normallestir(d, 0.7f);
            return d;
        }
    }

    /// <summary>
    /// Kurulum sahnesinin etkileşimleri (UiKurulumSahne.cs'e ek). Sahne önceden çizilmiş bir resim; Blender betiği her etkileşimli
    /// nesnenin resimdeki dikdörtgenini ve hareketli kısımların küçük kare dizilerini üretir. Burada: görünmez sıcak noktalar
    /// (fare üstüne gelince yumuşak parıltı, imleç ve kısa ipucu), tıklayınca ses ve kareler:
    ///   pedal (aynakol döner, yavaşlayarak durur ve durduğu açıda kalır; sonraki çevirme oradan sürer) · zil (çın çın) ·
    ///   mont (askıda sallanır; göğsündeki şirket adı ve altındaki satır karelerle birlikte oynar) · lamba (aç / kapat) · dizüstü (kapak kapanır, ekran
    ///   söner; yine tıklayınca açılır) · saat (ibreler ve saniye gerçek saati gösterir; tıklayınca hızlı tur) · güneş hüzmesinde
    ///   süzülen toz parıltıları (tıklanmaz).
    /// Katman sırası: sahne, boyanan katmanlar, yama (opak, kenarı yumuşak), yamanın boyanan katmanları (şirket rengiyle):
    /// hareket eden parça boyalı parçanın önünden geçse de doğru görünür, renk seçimi bozulmaz. Kareler ilk kez üstüne
    /// gelindiğinde yüklenir; kare dosyaları yoksa (henüz üretilmedi) yalnız ses çalar. Sıcak noktalar formun altındadır.
    /// </summary>
    public partial class GameUI
    {
        class KeDurum
        {
            public KsEtkilesim e;
            public VisualElement sicak, yama, yamaAna, yamaIki, kadran;
            /// <summary>Saat ibreleri: [0] akrep, [1] yelkovan, [2] saniye; gölgeleri aynı sırada.</summary>
            public VisualElement[] ibre, ibreGolge;
            public Texture2D[] kare, kareAna, kareIki;
            public bool yuklendi, oynuyor, acik;
            public float bas = -99f;
            /// <summary>Çok kareli anahtar: kare konumu (0 taban … kare son kare) ve son güncelleme zamanı.</summary>
            public float konum, sonZaman;
            public int sonKare = -2;
            /// <summary>Çark (pedal): açı (derece, 0–360; 0 = taban duruş) ve açısal hız (derece / sn).</summary>
            public float aci, hiz;
            /// <summary>Yamanın örttüğü baskılar (yamanın üstüne alınır; kare verisi varsa karelerle birlikte yer değiştirir).</summary>
            public List<KeYaziBag> yazilar;
        }

        /// <summary>Yamanın üstünde duran bir baskı: öğesi, kare dörtgenleri (yoksa null: taban yerinde kalır) ve alt satır mı.</summary>
        class KeYaziBag { public KsYaziEl el; public KsKareYazi veri; public bool alt; }

        /// <summary>
        /// Çark fiziği (pedal): tıklama KeCarkItme kadar hız verir (rastgele: her seferinde başka açıda dursun). Yavaşlama çoğunlukla
        /// SABİT (KeCarkFren: rulman / göbek sürtünmesi) + az bir oransal pay (KeCarkSurtunme): gerçek aynakol gibi akıcı döner ve
        /// kısa sürede, sünmeden durur. (u241'de oransal pay büyüktü: son ~0,65 sn yavaş çekim gibi kare kare sürünüyordu.)
        /// KeCarkDurma'nın altında en yakın duruşa oturur. Ortalama itmede ~0,8 sn ve ~1,4 tur.
        /// </summary>
        const float KeCarkSurtunme = 0.5f, KeCarkFren = 1100f, KeCarkDurma = 120f, KeCarkEnCokHiz = 1900f;
        static readonly Vector2 KeCarkItme = new Vector2(1000f, 1500f);
        /// <summary>Çarkların son açısı (kod → derece): ekran yeniden kurulunca pedal bıraktığın yerde durur (oturum boyunca).</summary>
        static readonly Dictionary<string, float> keCarkAci = new Dictionary<string, float>();

        /// <summary>Çark mı: yeni yerleşimde tur = "cark"; eski yerleşimde pedal "dizi" yazılıydı (9 kare = 10 duruş), o da çark sayılır.</summary>
        static bool KeCarkMi(KsEtkilesim e) => e != null && (e.tur == "cark" || (e.tur == "dizi" && e.kod == "pedal"));

        readonly List<KeDurum> keListe = new List<KeDurum>();
        VisualElement keToz;
        readonly List<VisualElement> keTozlar = new List<VisualElement>();
        Color keSonAna, keSonIkincil;
        bool keBoyandi;
        static Texture2D keImlec;

        static string KeIpucu(string kod) => kod switch
        {
            "pedal" => Dil.L("Pedalı çevir"),
            "zil" => Dil.L("Zili çal"),
            "mont" => Dil.L("Montu salla"),
            "lamba" => Dil.L("Lambayı aç / kapat"),
            "dizustu" => Dil.L("Dizüstünü kapat / aç"),
            "saat" => Dil.L("Saati kur"),
            _ => "",
        };

        /// <summary>KsKokKur'dan (katmanlar ve tabeladan sonra): yamalar, saat ibreleri, toz ve sıcak noktalar tuvalin içinde.</summary>
        void KeKur()
        {
            keListe.Clear();
            keTozlar.Clear();
            keToz = null;
            keBoyandi = false;
            if (ksTuval == null || ksYer == null) return;
            float oran = ksDoku != null && ksDoku.height > 0 ? ksDoku.width / (float)ksDoku.height : 16f / 9f;

            // güneş hüzmesinde süzülen toz (tıklanmaz; yeri ve boyu KeYaz'da)
            if (ksYer.toz != null && ksYer.toz.x1 > ksYer.toz.x0 && ksYer.toz.y1 > ksYer.toz.y0)
            {
                keToz = U.Gecirgen(ksTuval, "ke-toz");
                KsYuzdeYer(keToz, ksYer.toz.x0, ksYer.toz.y0, ksYer.toz.x1, ksYer.toz.y1);
                UiToz.Kur(keToz, keTozlar, 18, "ke-toz-tane");
            }

            if (ksYer.etkilesimler == null) return;
            var imlec = new UnityEngine.UIElements.Cursor { texture = KeImlecDoku(), hotspot = new Vector2(11f, 11f) };
            // önce bütün yamalar (altta), sonra sıcak noktalar (üstte)
            foreach (var e in ksYer.etkilesimler)
            {
                if (e == null || string.IsNullOrEmpty(e.kod) || e.x1 <= e.x0 || e.y1 <= e.y0) continue;
                var d = new KeDurum { e = e };
                if (e.kare > 0 && e.kx1 > e.kx0 && e.ky1 > e.ky0)
                {
                    d.yama = KeYamaEl(e, "ke-yama");
                    if (e.ana) d.yamaAna = KeYamaEl(e, "ke-yama", "ks-katman");
                    if (e.ikincil) d.yamaIki = KeYamaEl(e, "ke-yama", "ks-katman");
                }
                if (e.tur == "saat" && e.r > 0f)
                {
                    // kadran: ibrelerin gölgesi (biraz sağ altta, saydam), akrep, yelkovan, saniye (ucu yuvarlak), göbekler.
                    // Oranlar Blender'daki ibrelerle aynı (Kurulum3D.uss .ke-ibre); r kadranın yarıçapı.
                    var kadran = U.Gecirgen(ksTuval, "ke-kadran");
                    KsYuzdeYer(kadran, e.cx - e.r, e.cy - e.r * oran, e.cx + e.r, e.cy + e.r * oran);
                    var golge = U.Gecirgen(kadran, "ke-ibre-golge");
                    d.ibreGolge = KeIbreler(golge);
                    d.ibre = KeIbreler(kadran);
                    U.Gecirgen(kadran, "ke-ibre-gobek");
                    U.Gecirgen(kadran, "ke-ibre-gobek", "saniye");
                    d.kadran = kadran;
                    U.Goster(kadran, false);
                    KeYukle(d);                 // ibresiz kadran yaması baştan görünür
                }
                if (KeCarkMi(e) && keCarkAci.TryGetValue(e.kod, out float aci) && aci > 0.01f)
                {
                    d.aci = aci;
                    KeYukle(d);                 // pedal bırakıldığı açıda: karesi baştan görünür
                }
                keListe.Add(d);
            }
            // Yamanın örttüğü baskılar (montun göğsündeki ad ve altındaki satır) yamaların üstüne, sıcak noktaların altına
            foreach (var d in keListe)
            {
                KeYaziBagla(d, ksYazilar, false);
                KeYaziBagla(d, ksAltYazilar, true);
            }
            foreach (var d in keListe)
            {
                var dd = d;
                var s = U.El(ksTuval, "ke-sicak");
                KsYuzdeYer(s, d.e.x0, d.e.y0, d.e.x1, d.e.y1);
                s.style.cursor = new StyleCursor(imlec);
                var par = U.Gecirgen(s, "ke-parilti");
                par.style.backgroundImage = new StyleBackground(AnaMenuGorselleri.Parilti);
                U.Yazi(s, KeIpucu(d.e.kod), "ke-ipucu");
                s.RegisterCallback<PointerEnterEvent>(_ => { dd.sicak.AddToClassList("ust"); KeYukle(dd); });
                s.RegisterCallback<PointerLeaveEvent>(_ => dd.sicak.RemoveFromClassList("ust"));
                s.RegisterCallback<ClickEvent>(ev => { if (ev.button == 0) { KeTikla(dd); ev.StopPropagation(); } });
                d.sicak = s;
            }
        }

        /// <summary>
        /// Merkezi yamanın dikdörtgenine düşen baskıları yamaya bağlar ve öne alır: yama (opak kare) gösterilirken baskı altında
        /// kalıp kaybolmasın. Yerleşimde o baskının kare dörtgenleri varsa (etkilesimler &gt; yazilar) kareyle birlikte oynar.
        /// </summary>
        void KeYaziBagla(KeDurum d, List<KsYaziEl> liste, bool alt)
        {
            if (d.yama == null || liste == null) return;
            var e = d.e;
            foreach (var k in liste)
            {
                if (k == null || k.a == null || k.a.cx < e.kx0 || k.a.cx > e.kx1 || k.a.cy < e.ky0 || k.a.cy > e.ky1) continue;
                KsKareYazi veri = null;
                if (e.yazilar != null)
                    foreach (var y in e.yazilar)
                        if (y != null && y.kod == k.a.kod && y.kare != null && y.kare.Length > 0) { veri = y; break; }
                if (d.yazilar == null) d.yazilar = new List<KeYaziBag>();
                d.yazilar.Add(new KeYaziBag { el = k, veri = veri, alt = alt });
                k.dis.BringToFront();
            }
        }

        /// <summary>Bağlı baskıları k. karenin (0 tabanlı; k &lt; 0: taban) dörtgenine oturtur.</summary>
        void KeYaziKare(KeDurum d, int k)
        {
            if (d.yazilar == null) return;
            foreach (var b in d.yazilar)
            {
                var yeni = b.veri != null && k >= 0 && k < b.veri.kare.Length ? b.veri.kare[k] : null;
                if (ReferenceEquals(b.el.kare, yeni)) continue;
                b.el.kare = yeni;
                KsYaziTekYerles(b.el, ksTuvalG, ksTuvalY, b.alt ? AmgMontAltMetin : ksSonAd);
            }
        }

        static VisualElement[] KeIbreler(VisualElement ust)
        {
            var saniye = U.Gecirgen(ust, "ke-ibre", "saniye");
            U.Gecirgen(saniye, "ke-ibre-ucu");
            var dizi = new[] { U.Gecirgen(ust, "ke-ibre", "akrep"), U.Gecirgen(ust, "ke-ibre", "yelkovan"), saniye };
            saniye.BringToFront();      // saniye en üstte
            return dizi;
        }

        VisualElement KeYamaEl(KsEtkilesim e, params string[] siniflar)
        {
            var y = U.Gecirgen(ksTuval, siniflar);
            KsYuzdeYer(y, e.kx0, e.ky0, e.kx1, e.ky1);
            U.Goster(y, false);
            return y;
        }

        /// <summary>Etkileşimin karelerini yükler (bir kez; ilk üstüne gelişte ya da tıklamada). Dosya yoksa kare boş kalır.</summary>
        void KeYukle(KeDurum d)
        {
            if (d.yuklendi) return;
            d.yuklendi = true;
            int n = Mathf.Max(0, d.e.kare);
            d.kare = new Texture2D[n];
            d.kareAna = new Texture2D[n];
            d.kareIki = new Texture2D[n];
            for (int i = 0; i < n; i++)
            {
                string ad = "UI/Kurulum/e_" + d.e.kod + "_" + (i + 1);
                d.kare[i] = Resources.Load<Texture2D>(ad);
                if (d.e.ana) d.kareAna[i] = Resources.Load<Texture2D>(ad + "_ana");
                if (d.e.ikincil) d.kareIki[i] = Resources.Load<Texture2D>(ad + "_ikincil");
            }
        }

        void KeTikla(KeDurum d)
        {
            KeYukle(d);
            // çok kareli anahtarın geri dönüşü (dizüstü açılırken) ayrı ses: "<ses>_ac" (yoksa tık)
            bool geri = d.e.tur == "anahtar" && d.e.kare > 1 && d.acik;
            float simdi = Time.unscaledTime;
            // dönen çarka yine tıklanınca tıkırtı üst üste binmesin: ses en çok 0,6 sn'de bir
            if (!KeCarkMi(d.e) || simdi - d.bas > 0.6f)
            {
                KurulumSesleri.Cal(geri ? d.e.ses + "_ac" : d.e.ses);
                if (KeCarkMi(d.e)) d.bas = simdi;
            }
            if (KeCarkMi(d.e))
            {
                // pedal: bulunduğu açıdan itilir; dönerken yine tıklanırsa hızlanır
                d.hiz = Mathf.Min(KeCarkEnCokHiz, d.hiz + UnityEngine.Random.Range(KeCarkItme.x, KeCarkItme.y));
                if (!d.oynuyor) d.sonZaman = simdi;
                d.oynuyor = true;
                return;
            }
            switch (d.e.tur)
            {
                case "anahtar":
                    d.acik = !d.acik;
                    d.sonZaman = simdi;
                    break;
                default:      // dizi, saat: baştan oynar
                    d.oynuyor = true;
                    d.bas = simdi;
                    break;
            }
        }

        /// <summary>Yamayı k. kareye (0 tabanlı) çeker; k &lt; 0: gizler (taban görünür).</summary>
        void KeKareGoster(KeDurum d, int k)
        {
            if (d.sonKare == k) return;
            d.sonKare = k;
            bool varMi = k >= 0 && d.kare != null && k < d.kare.Length && d.kare[k] != null;
            KeYamaAyarla(d.yama, varMi ? d.kare[k] : null);
            KeYamaAyarla(d.yamaAna, varMi ? d.kareAna[k] : null);
            KeYamaAyarla(d.yamaIki, varMi ? d.kareIki[k] : null);
            KeYaziKare(d, varMi ? k : -1);
        }

        static void KeYamaAyarla(VisualElement y, Texture2D t)
        {
            if (y == null) return;
            if (t != null) y.style.backgroundImage = new StyleBackground(t);
            U.Goster(y, t != null);
        }

        /// <summary>KsYaz'dan her kare: oynayan kareler, açık / kapalı yamalar, saat ibreleri, toz ve yama katmanlarının rengi.</summary>
        void KeYaz()
        {
            if (!ksAktif || ksTuval == null) return;
            float simdi = Time.unscaledTime;
            if (!keBoyandi || keSonAna != primary || keSonIkincil != secondary)
            {
                keBoyandi = true;
                keSonAna = primary;
                keSonIkincil = secondary;
                foreach (var d in keListe)
                {
                    if (d.yamaAna != null) d.yamaAna.style.unityBackgroundImageTintColor = KsTon(primary);
                    if (d.yamaIki != null) d.yamaIki.style.unityBackgroundImageTintColor = KsTon(secondary);
                }
            }
            foreach (var d in keListe)
            {
                var e = d.e;
                if (e.tur == "saat") { KeSaatYaz(d, simdi); continue; }
                if (e.tur == "anahtar") { KeAnahtarYaz(d, simdi); continue; }
                if (KeCarkMi(e)) { KeCarkYaz(d, simdi); continue; }
                if (!d.oynuyor) { KeKareGoster(d, -1); continue; }
                // dizi: tek turda kareler 1..n; birden çok turda her turun sonunda bir taban karesi (tam dönüş)
                int tur = Mathf.Max(1, e.tekrar);
                int donem = tur > 1 ? e.kare + 1 : e.kare;
                int idx = Mathf.FloorToInt((simdi - d.bas) * Mathf.Max(1f, e.fps));
                if (idx >= donem * tur || e.kare <= 0) { d.oynuyor = false; KeKareGoster(d, -1); continue; }
                int k = idx % donem;
                KeKareGoster(d, k < e.kare ? k : -1);
            }
            KeTozYaz(simdi);
        }

        /// <summary>
        /// Anahtar: tek kareli (lamba) açıkken yama durur. Çok kareli (dizüstü): açılınca kareler ileri oynar (kapak kapanır) ve
        /// son karede kalır; yine tıklanınca geri oynar ve taban görünür. Yarıda tıklanırsa olduğu yerden döner.
        /// </summary>
        void KeAnahtarYaz(KeDurum d, float simdi)
        {
            int n = d.e.kare;
            if (n <= 1) { KeKareGoster(d, d.acik ? 0 : -1); return; }
            float dt = Mathf.Clamp(simdi - d.sonZaman, 0f, 0.1f);
            d.sonZaman = simdi;
            d.konum = Mathf.MoveTowards(d.konum, d.acik ? n : 0f, dt * Mathf.Max(1f, d.e.fps));
            KeKareGoster(d, Mathf.Clamp(Mathf.RoundToInt(d.konum) - 1, -1, n - 1));
        }

        /// <summary>
        /// Çark (pedal): kare + 1 duruş tam tur eder (duruş 0 = taban resim, p. duruş = p. kare). Açı hızla ilerler, hız sürtünmeyle
        /// düşer; durunca en yakın duruşa oturur ve ORADA KALIR (tabana dönmez). Sonraki tıklama aynı açıdan devam eder.
        /// </summary>
        void KeCarkYaz(KeDurum d, float simdi)
        {
            int n = d.e.kare + 1;
            if (d.e.kare <= 0) return;
            float adim = 360f / n;
            if (d.oynuyor)
            {
                float dt = Mathf.Clamp(simdi - d.sonZaman, 0f, 0.1f);
                d.sonZaman = simdi;
                d.aci += d.hiz * dt;
                d.hiz -= (d.hiz * KeCarkSurtunme + KeCarkFren) * dt;
                if (d.hiz <= KeCarkDurma)
                {
                    d.hiz = 0f;
                    d.oynuyor = false;
                    d.aci = Mathf.Round(d.aci / adim) * adim;   // gösterilen kareyle aynı duruş: sonraki çevirme sıçramadan başlar
                }
                d.aci = Mathf.Repeat(d.aci, 360f);
                keCarkAci[d.e.kod] = d.aci;
            }
            int p = Mathf.RoundToInt(d.aci / adim) % n;
            KeKareGoster(d, p - 1);   // p = 0: taban (yama gizli)
        }

        /// <summary>Saat: ibresiz kadran yaması varsa arayüz ibreleri gerçek saati gösterir (saniye atar); tıklanınca 1,6 sn hızlı tur.</summary>
        void KeSaatYaz(KeDurum d, float simdi)
        {
            bool yama = d.kare != null && d.kare.Length > 0 && d.kare[0] != null;
            KeKareGoster(d, yama ? 0 : -1);
            if (d.kadran == null) return;
            U.Goster(d.kadran, yama);
            if (!yama) return;
            var t = DateTime.Now;
            float dk = t.Minute + t.Second / 60f;
            float yel = dk * 6f, akr = ((t.Hour % 12) + dk / 60f) * 30f, sn = t.Second * 6f;
            if (d.oynuyor)
            {
                float p = (simdi - d.bas) / 1.6f;
                if (p >= 1f) d.oynuyor = false;
                else
                {
                    float y = 1f - Mathf.Pow(1f - Mathf.Clamp01(p), 3f);
                    yel += 1080f * y;
                    akr += 360f * y;
                    sn += 2160f * y;
                }
            }
            float[] acilar = { akr, yel, sn };
            for (int i = 0; i < 3; i++)
            {
                var a = new Rotate(new Angle(acilar[i], AngleUnit.Degree));
                if (d.ibre != null && i < d.ibre.Length) d.ibre[i].style.rotate = a;
                if (d.ibreGolge != null && i < d.ibreGolge.Length) d.ibreGolge[i].style.rotate = a;
            }
        }

        /// <summary>Hüzme sol üstten sağ alta iner: toz alanının köşegeni çevresinde parlak, uzakta sönük.</summary>
        static readonly UiToz.Isik keHuzme = (x, y) => Mathf.Clamp01(1f - Mathf.Abs((y - 0.15f) - x * 0.85f) * 2.2f);

        /// <summary>Güneş hüzmesinde süzülen toz taneleri (hareket UiToz'da; ödül duvarı da aynısını kullanır).</summary>
        void KeTozYaz(float simdi) => UiToz.Yaz(keToz, keTozlar, simdi, keHuzme);

        /// <summary>Sıcak noktaların imleci: sıcak renkli küçük halka (koddan, bir kez).</summary>
        static Texture2D KeImlecDoku()
        {
            if (keImlec != null) return keImlec;
            const int n = 24;
            keImlec = new Texture2D(n, n, TextureFormat.RGBA32, false) { name = "Kurulum_imlec", filterMode = FilterMode.Bilinear, hideFlags = HideFlags.DontSave };
            var px = new Color32[n * n];
            float m = (n - 1) * 0.5f;
            for (int y = 0; y < n; y++)
                for (int x = 0; x < n; x++)
                {
                    float r = Mathf.Sqrt((x - m) * (x - m) + (y - m) * (y - m));
                    float halka = Mathf.Clamp01(1.6f - Mathf.Abs(r - 7.5f));
                    float golge = Mathf.Clamp01(2.6f - Mathf.Abs(r - 7.5f)) * 0.55f;
                    float nokta = Mathf.Clamp01(2.2f - r);
                    float af = Mathf.Max(Mathf.Max(halka, nokta), golge);
                    float ac = Mathf.Max(halka, nokta);
                    px[y * n + x] = new Color32((byte)(40 + 215 * ac), (byte)(26 + 190 * ac), (byte)(10 + 130 * ac), (byte)Mathf.RoundToInt(af * 255f));
                }
            keImlec.SetPixels32(px);
            keImlec.Apply(false, false);
            return keImlec;
        }

        /// <summary>KsSifirla'dan: elemanlar ekranla birlikte yok edildi.</summary>
        void KeSifirla()
        {
            keListe.Clear();
            keTozlar.Clear();
            keToz = null;
            keBoyandi = false;
        }
    }
}
