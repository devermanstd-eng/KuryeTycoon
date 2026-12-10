using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Kurulum sahnesinde tıklanabilir bir nesne (yerlesim.json > etkilesimler; Tools/Blender/kurulum_sahne.py yazar).
    /// x0..y1: sıcak nokta; kx0..ky1: karelerin (e_&lt;kod&gt;_&lt;k&gt;.png, varsa _ana / _ikincil) sahnedeki yeri (0–1).
    /// tur: "dizi" (kareler oynar, tabana döner) | "anahtar" (tıkla: yama kalır; yine tıkla: kalkar) | "saat" (ibresiz kadran
    /// yaması hep durur, ibreleri arayüz çizer; cx, cy merkez, r yarıçap = resim genişliğinin oranı).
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
    }

    /// <summary>
    /// Kurulum sahnesinin etkileşim sesleri: dosya yok, koddan sentezlenir (SesSentez) ve GameSounds üzerinden efekt ses
    /// düzeyiyle çalınır (Ayarlar > Ses kapalıysa çalmaz). zil: iki vuruşlu çan ("çın çın"); pedal: zincir / serbest dişli
    /// tıkırtısı; tik: anahtar tıkı; mont: kumaş hışırtısı; saat: hızlanan tik taklar.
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
                    _ => Tik(),
                };
                k = SesSentez.Klip("Kurulum_" + ad, d, Hiz);
                klipler[ad] = k;
            }
            float ses = ad == "zil" ? 0.55f : ad == "mont" ? 0.5f : ad == "tik" ? 0.6f : 0.45f;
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
    ///   pedal (aynakol iki tur) · zil (çın çın) · mont (askıda sallanır) · lamba ve dizüstü (aç / kapat) · saat (ibreler gerçek
    ///   saati gösterir; tıklayınca hızlı tur) · güneş hüzmesinde süzülen toz parıltıları (tıklanmaz).
    /// Katman sırası: sahne, boyanan katmanlar, yama (opak, kenarı yumuşak), yamanın boyanan katmanları (şirket rengiyle):
    /// hareket eden parça boyalı parçanın önünden geçse de doğru görünür, renk seçimi bozulmaz. Kareler ilk kez üstüne
    /// gelindiğinde yüklenir; kare dosyaları yoksa (henüz üretilmedi) yalnız ses çalar. Sıcak noktalar formun altındadır.
    /// </summary>
    public partial class GameUI
    {
        class KeDurum
        {
            public KsEtkilesim e;
            public VisualElement sicak, yama, yamaAna, yamaIki, akrep, yelkovan;
            public Texture2D[] kare, kareAna, kareIki;
            public bool yuklendi, oynuyor, acik;
            public float bas = -99f;
            public int sonKare = -2;
        }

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
            "dizustu" => Dil.L("Dizüstünü aç / kapat"),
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
                for (int i = 0; i < 18; i++) keTozlar.Add(U.Gecirgen(keToz, "ke-toz-tane"));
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
                    var kadran = U.Gecirgen(ksTuval, "ke-kadran");
                    KsYuzdeYer(kadran, e.cx - e.r, e.cy - e.r * oran, e.cx + e.r, e.cy + e.r * oran);
                    d.akrep = U.Gecirgen(kadran, "ke-ibre", "akrep");
                    d.yelkovan = U.Gecirgen(kadran, "ke-ibre", "yelkovan");
                    U.Gecirgen(kadran, "ke-ibre-gobek");
                    U.Goster(d.akrep, false);
                    U.Goster(d.yelkovan, false);
                    KeYukle(d);                 // ibresiz kadran yaması baştan görünür
                }
                keListe.Add(d);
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
            KurulumSesleri.Cal(d.e.ses);
            float simdi = Time.unscaledTime;
            switch (d.e.tur)
            {
                case "anahtar":
                    d.acik = !d.acik;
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
                if (e.tur == "anahtar") { KeKareGoster(d, d.acik ? 0 : -1); continue; }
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

        /// <summary>Saat: ibresiz kadran yaması varsa arayüz ibreleri gerçek saati gösterir; tıklanınca 1,6 sn hızlı tur.</summary>
        void KeSaatYaz(KeDurum d, float simdi)
        {
            bool yama = d.kare != null && d.kare.Length > 0 && d.kare[0] != null;
            KeKareGoster(d, yama ? 0 : -1);
            if (d.akrep == null) return;
            U.Goster(d.akrep, yama);
            U.Goster(d.yelkovan, yama);
            if (!yama) return;
            var t = DateTime.Now;
            float dk = t.Minute + t.Second / 60f;
            float yel = dk * 6f, akr = ((t.Hour % 12) + dk / 60f) * 30f;
            if (d.oynuyor)
            {
                float p = (simdi - d.bas) / 1.6f;
                if (p >= 1f) d.oynuyor = false;
                else
                {
                    float y = 1f - Mathf.Pow(1f - Mathf.Clamp01(p), 3f);
                    yel += 1080f * y;
                    akr += 360f * y;
                }
            }
            d.yelkovan.style.rotate = new Rotate(new Angle(yel, AngleUnit.Degree));
            d.akrep.style.rotate = new Rotate(new Angle(akr, AngleUnit.Degree));
        }

        /// <summary>Güneş hüzmesinde süzülen toz taneleri: yavaşça kayar, parlayıp söner (yerleşimi değil, yalnız kaydırmayı değiştirir).</summary>
        void KeTozYaz(float simdi)
        {
            if (keToz == null || keTozlar.Count == 0) return;
            float w = keToz.resolvedStyle.width, h = keToz.resolvedStyle.height;
            if (float.IsNaN(w) || float.IsNaN(h) || w < 2f || h < 2f) return;
            for (int i = 0; i < keTozlar.Count; i++)
            {
                float a = i * 12.9898f, b = i * 78.233f;
                float fx = Mathf.Repeat(Mathf.Sin(a) * 43758.5453f, 1f), fy = Mathf.Repeat(Mathf.Sin(b) * 24634.6345f, 1f);
                float hiz = 0.006f + 0.010f * fy;
                float x = Mathf.Repeat(fx + simdi * hiz * 0.6f + 0.02f * Mathf.Sin(simdi * 0.4f + a), 1f);
                float y = Mathf.Repeat(fy + simdi * hiz + 0.015f * Mathf.Sin(simdi * 0.55f + b), 1f);
                // hüzme sol üstten sağ alta iner: köşegenin çevresinde parlak, uzakta sönük
                float huzme = Mathf.Clamp01(1f - Mathf.Abs((y - 0.15f) - x * 0.85f) * 2.2f);
                float pir = 0.5f + 0.5f * Mathf.Sin(simdi * (0.9f + fx) + a);
                var el = keTozlar[i];
                el.style.translate = new Translate(x * w, y * h);
                el.style.opacity = huzme * (0.15f + 0.55f * pir * pir);
            }
        }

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
