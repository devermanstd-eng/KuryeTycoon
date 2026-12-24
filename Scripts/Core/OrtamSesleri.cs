using System.Collections.Generic;
using System.Threading.Tasks;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// u162: şehrin ve havanın sesi. Dosya yoksa ilk açılışta arka planda koddan üretilir (SesSentez):
    ///  • Şehir uğultusu: derin trafik uğultusu + ara ara geçen araç. Gündüz yüksek, gece kısık; kamera yaklaştıkça artar.
    ///  • Yağmur: tıslayan yağmur + tek tük damla (Yağmurlu, Fırtına).
    ///  • Rüzgâr: fırtına, kar ve soğuk havada.
    ///  • Cırcır böcekleri: yaz gecesi (ilkbahar ve sonbaharda az), yağmurda susar.
    ///  • Kuşlar: gündüz, açık havada birkaç saniyede bir (kışın seyrek).
    /// Sesler yalnız oyun sürerken (ana menüde değil) çalar, değişimler yumuşak geçer. Oyun duraklayınca şehir uğultusu yarıya iner.
    /// Resources/Ses/Ortam/ altında aynı adla (sehir, yagmur, ruzgar, circir, kus1, kus2, kus3) dosya varsa o çalar.
    /// Ayar: Ayarlar > Ses > Şehir ve hava sesleri (açık/kapalı, seviye; PlayerPrefs). Toplu testte (batchmode) hiçbir şey yapmaz.
    /// </summary>
    public class OrtamSesleri : MonoBehaviour
    {
        static OrtamSesleri I;

        const string AcikAnahtar = "KuryeTycoon.OrtamSesi";
        const string SeviyeAnahtar = "KuryeTycoon.OrtamSesSeviyesi";
        static int acikOnbellek = -1;
        static float seviyeOnbellek = -1f;

        public static bool Acik
        {
            get { if (acikOnbellek < 0) acikOnbellek = PlayerPrefs.GetInt(AcikAnahtar, 1); return acikOnbellek == 1; }
            set { acikOnbellek = value ? 1 : 0; PlayerPrefs.SetInt(AcikAnahtar, acikOnbellek); PlayerPrefs.Save(); }
        }

        /// <summary>0–1</summary>
        public static float Seviye
        {
            get { if (seviyeOnbellek < 0f) seviyeOnbellek = PlayerPrefs.GetFloat(SeviyeAnahtar, 0.6f); return seviyeOnbellek; }
            set { seviyeOnbellek = Mathf.Clamp01(value); PlayerPrefs.SetFloat(SeviyeAnahtar, seviyeOnbellek); }
        }

        const int Hiz = 22050;
        static readonly string[] Katmanlar = { "sehir", "yagmur", "ruzgar", "circir" };
        const int Sehir = 0, Yagmur = 1, Ruzgar = 2, Circir = 3;

        readonly AudioSource[] kaynak = new AudioSource[4];
        readonly float[] hedef = new float[4];      // katmanların istenen sesi (her karede yeniden hesaplanır)
        readonly AudioClip[] klip = new AudioClip[4];
        readonly List<AudioClip> kuslar = new List<AudioClip>();
        AudioSource kusKaynak;
        Task<Dictionary<string, float[]>> uretim;
        readonly List<AudioClip> uretilen = new List<AudioClip>();
        bool hazir;
        float uretimBas;
        float sonrakiKus;
        readonly System.Random r = new System.Random();

        // Ana menüde (garaj) hava görünürken yağmur ve rüzgâr sesi: UiAnaMenuGaraj her ~33 ms seviyeleri (0–1) bildirir; yarım
        // saniye bildirim gelmezse (menü kapandı, başka ekran) ses kısılır.
        static float anaMenuYagmur, anaMenuRuzgar, anaMenuHavaZaman = -10f;

        /// <summary>Ana menüdeki yağmurun ve rüzgârın gücü (0–1); sesleri buna göre (Ayarlar > Ses > Şehir ve hava sesleri).</summary>
        public static void AnaMenuHava(float yagmur, float ruzgar)
        {
            anaMenuYagmur = Mathf.Clamp01(yagmur);
            anaMenuRuzgar = Mathf.Clamp01(ruzgar);
            anaMenuHavaZaman = Time.realtimeSinceStartup;
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi() { I = null; acikOnbellek = -1; seviyeOnbellek = -1f; anaMenuYagmur = 0f; anaMenuRuzgar = 0f; anaMenuHavaZaman = -10f; }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Boot()
        {
            if (I != null || Application.isBatchMode) return;
            var go = new GameObject("Ortam sesleri");
            DontDestroyOnLoad(go);
            I = go.AddComponent<OrtamSesleri>();
        }

        void Awake()
        {
            for (int i = 0; i < kaynak.Length; i++)
            {
                var s = gameObject.AddComponent<AudioSource>();
                s.playOnAwake = false; s.loop = true; s.spatialBlend = 0f; s.volume = 0f; s.priority = 64;
                kaynak[i] = s;
            }
            kusKaynak = gameObject.AddComponent<AudioSource>();
            kusKaynak.playOnAwake = false; kusKaynak.spatialBlend = 0f;

            bool eksik = false;
            for (int i = 0; i < Katmanlar.Length; i++)
            {
                klip[i] = Resources.Load<AudioClip>("Ses/Ortam/" + Katmanlar[i]);
                eksik |= klip[i] == null;
            }
            for (int i = 1; i <= 3; i++) { var k = Resources.Load<AudioClip>("Ses/Ortam/kus" + i); if (k != null) kuslar.Add(k); }
            eksik |= kuslar.Count == 0;
            for (int i = 1; i <= 2; i++) { var k = Resources.Load<AudioClip>("Ses/Ortam/gok" + i); if (k != null) gokler.Add(k); }
            eksik |= gokler.Count == 0;
            uretimBas = Time.realtimeSinceStartup;
            if (eksik) uretim = Task.Run(Uret);
            else hazir = true;
        }

        void OnDestroy()
        {
            if (I == this) I = null;
            foreach (var k in uretilen) if (k != null) Destroy(k);
        }

        void Update()
        {
            if (!hazir)
            {
                if (uretim == null || !uretim.IsCompleted) return;
                if (uretim.IsFaulted) { Debug.LogWarning("Kurye Tycoon · ortam sesleri üretilemedi: " + uretim.Exception?.GetBaseException().Message); enabled = false; return; }
                var v = uretim.Result;
                for (int i = 0; i < Katmanlar.Length; i++)
                    if (klip[i] == null && v.TryGetValue(Katmanlar[i], out var d)) { klip[i] = SesSentez.Klip("Ortam " + Katmanlar[i], d, Hiz); uretilen.Add(klip[i]); }
                if (kuslar.Count == 0)
                    for (int i = 1; i <= 3; i++)
                        if (v.TryGetValue("kus" + i, out var d)) { var k = SesSentez.Klip("Kuş " + i, d, Hiz); kuslar.Add(k); uretilen.Add(k); }
                for (int i = 1; i <= 2 && gokler.Count < 2; i++)
                    if (v.TryGetValue("gok" + i, out var g)) { var k = SesSentez.Klip("Gök gürültüsü " + i, g, Hiz); gokler.Add(k); uretilen.Add(k); }
                uretim = null;
                hazir = true;
                Debug.Log($"Kurye Tycoon · ortam sesleri hazır: {uretilen.Count} klip, {(Time.realtimeSinceStartup - uretimBas) * 1000f:0} ms (arka planda)");
                for (int i = 0; i < kaynak.Length; i++)
                    if (klip[i] != null)
                    {
                        kaynak[i].clip = klip[i];
                        kaynak[i].time = (float)(r.NextDouble() * klip[i].length * 0.9);   // katmanlar aynı anda dönmesin
                    }
            }

            var gb = GameBootstrap.I;
            var clk = GameClock.I;
            var hava = WeatherSystem.I;
            bool oyunda = Acik && gb != null && gb.Started && clk != null;
            float genel = oyunda ? Seviye : 0f;

            System.Array.Clear(hedef, 0, hedef.Length);
            if (!oyunda && Acik && (anaMenuYagmur > 0f || anaMenuRuzgar > 0f) && Time.realtimeSinceStartup - anaMenuHavaZaman < 0.5f)
            {
                genel = Seviye;   // ana menüde hava (yalnız yağmur ve rüzgâr katmanları, kısık)
                hedef[Yagmur] = 0.3f * anaMenuYagmur;
                hedef[Ruzgar] = 0.3f * anaMenuRuzgar;
            }
            if (oyunda)
            {
                float saat = (clk.TotalMinutes % 1440f) / 60f;
                // Gündüz: 07–21 tam, gece kısık; sabah ve akşam bir saatlik geçiş
                float gunduz = Mathf.Clamp01(Mathf.Min(saat - 6f, 22f - saat));
                var kind = hava != null ? hava.Current : WeatherKind.Gunesli;
                float yakin = MapCamera.I != null ? MapCamera.I.Zoom : 0.5f;
                hedef[Sehir] = Mathf.Lerp(0.12f, 0.32f, gunduz) * (0.6f + 0.4f * yakin) * (clk.Paused ? 0.5f : 1f);
                hedef[Yagmur] = kind == WeatherKind.Firtina ? 0.55f : kind == WeatherKind.Yagmurlu ? 0.4f : 0f;
                hedef[Ruzgar] = kind == WeatherKind.Firtina ? 0.35f : kind == WeatherKind.Karli ? 0.25f : kind == WeatherKind.Soguk ? 0.14f : 0f;
                bool gece = saat >= 21.5f || saat < 4.5f;
                bool yagisli = kind == WeatherKind.Yagmurlu || kind == WeatherKind.Firtina || kind == WeatherKind.Karli;
                if (HedefHava.Acik)      // hedef şehirde ses görünen havayla aynı yoğunlukları izler (çisenti kısık, sağanak yüksek, kar sessiz)
                {
                    float yg = HedefHava.Yagmur;
                    hedef[Yagmur] = 0.55f * Mathf.Pow(yg, 0.75f) + 0.12f * HedefHava.Dolu;
                    hedef[Ruzgar] = 0.40f * Mathf.Clamp01((HedefHava.Ruzgar - 0.22f) / 0.78f);
                    hedef[Sehir] *= 1f - 0.5f * Mathf.Clamp01(HedefHava.Kar * 0.6f + HedefHava.KarOrtusu * 0.5f);     // kar sesi yutar
                    yagisli = yg > 0.05f || HedefHava.Kar > 0.05f;
                }
                var mevsim = clk.Season;
                hedef[Circir] = gece && !yagisli ? (mevsim == Season.Yaz ? 0.16f : mevsim == Season.Kis ? 0f : 0.07f) : 0f;

                // Kuşlar: gündüz, açık havada, birkaç saniyede bir (gerçek saat; oyun hızından bağımsız)
                if (kuslar.Count > 0 && gunduz > 0.5f && !yagisli && kind != WeatherKind.Soguk && Time.unscaledTime >= sonrakiKus)
                {
                    bool kis = mevsim == Season.Kis;
                    sonrakiKus = Time.unscaledTime + Mathf.Lerp(3f, 12f, (float)r.NextDouble()) * (kis ? 3f : 1f);
                    if (genel > 0f && !clk.Paused)
                    {
                        kusKaynak.panStereo = Mathf.Lerp(-0.6f, 0.6f, (float)r.NextDouble());
                        kusKaynak.pitch = Mathf.Lerp(0.9f, 1.15f, (float)r.NextDouble());
                        kusKaynak.PlayOneShot(kuslar[r.Next(kuslar.Count)], 0.2f * genel * (0.7f + 0.3f * yakin));
                    }
                }
            }

            GokGurultusu(genel, oyunda && !clk.Paused);

            float dt = Time.unscaledDeltaTime;
            for (int i = 0; i < kaynak.Length; i++)
            {
                var s = kaynak[i];
                if (s.clip == null) continue;
                float h = hedef[i] * genel;
                s.volume = Mathf.MoveTowards(s.volume, h, dt * 0.25f);
                if (s.volume > 0.0005f) { if (!s.isPlaying) s.Play(); }
                else if (s.isPlaying && h <= 0f) s.Pause();
            }
        }

        // ------------------------------------------------------------------ gök gürültüsü (hedef şehir): görünen şimşekle eşzamanlı

        readonly List<AudioClip> gokler = new List<AudioClip>();
        int sonSimsek = -1;
        float gokZaman = -1f, gokGuc;

        /// <summary>Şimşek çakınca uzaklığına göre gecikerek (ses hızı; en çok 2,4 sn) gürler. Yakın olan yüksek ve tiz, uzak olan boğuk.</summary>
        void GokGurultusu(float genel, bool surer)
        {
            int n = HedefHava.SimsekSayisi;
            if (sonSimsek < 0 || n < sonSimsek) sonSimsek = n;
            if (n != sonSimsek)
            {
                sonSimsek = n;
                if (HedefHava.Acik && gokZaman < 0f)
                {
                    float sn = Mathf.Clamp(HedefHava.SimsekUzaklik * 14f / 340f * 1.5f, 0.12f, 2.4f);
                    gokZaman = Time.unscaledTime + sn;
                    gokGuc = Mathf.Lerp(1f, 0.45f, sn / 2.4f);
                }
            }
            if (gokZaman < 0f || Time.unscaledTime < gokZaman) return;
            gokZaman = -1f;
            if (!surer || genel <= 0f || gokler.Count == 0) return;
            kusKaynak.panStereo = Mathf.Lerp(-0.4f, 0.4f, (float)r.NextDouble());
            kusKaynak.pitch = Mathf.Lerp(0.75f, 1.05f, gokGuc) * Mathf.Lerp(0.95f, 1.05f, (float)r.NextDouble());
            kusKaynak.PlayOneShot(gokler[r.Next(gokler.Count)], 0.75f * genel * gokGuc);
        }

        /// <summary>Gök gürültüsü: kısa çatlama, ardından inip kabaran boğuk gürleme (koddan; dosya yok).</summary>
        static float[] GokUret(System.Random r)
        {
            float sure = 4.5f;
            int n = (int)(sure * Hiz);
            var d = SesSentez.Kahverengi(n, r);
            SesSentez.AlcakGecir(d, Hiz, 240f);
            SesSentez.Normallestir(d, 1f);
            var catla = SesSentez.Beyaz(n, r);
            SesSentez.AlcakGecir(catla, Hiz, 1500f);
            SesSentez.Normallestir(catla, 1f);
            float b1 = 0.35f + 0.3f * (float)r.NextDouble(), b2 = 1.2f + 0.7f * (float)r.NextDouble();
            for (int i = 0; i < n; i++)
            {
                float t = i / (float)Hiz;
                float gur = Mathf.Clamp01(t * 14f) * Mathf.Exp(-t * 1.15f)
                          + 0.55f * Mathf.Exp(-(t - b1) * (t - b1) * 26f) + 0.40f * Mathf.Exp(-(t - b2) * (t - b2) * 9f);
                d[i] = d[i] * gur * Mathf.Clamp01((sure - t) * 1.5f) + catla[i] * 0.5f * Mathf.Exp(-t * 17f) * Mathf.Clamp01(t * 300f);
            }
            SesSentez.Normallestir(d, 0.8f);
            return d;
        }

        // ------------------------------------------------------------------ üretim (arka plan iş parçacığı)

        static Dictionary<string, float[]> Uret()
        {
            var v = new Dictionary<string, float[]>
            {
                ["sehir"] = SehirUret(new System.Random(31)),
                ["yagmur"] = YagmurUret(new System.Random(32)),
                ["ruzgar"] = RuzgarUret(new System.Random(33)),
                ["circir"] = CircirUret(new System.Random(34)),
            };
            for (int i = 1; i <= 3; i++) v["kus" + i] = KusUret(i, new System.Random(40 + i));
            for (int i = 1; i <= 2; i++) v["gok" + i] = GokUret(new System.Random(50 + i));
            return v;
        }

        /// <summary>Uzak trafik: süzülmüş kahverengi gürültü, yavaş dalgalanma, ara ara yaklaşıp uzaklaşan araç.</summary>
        static float[] SehirUret(System.Random r)
        {
            float sure = 14f;
            int n = (int)(sure * Hiz);
            var d = SesSentez.Kahverengi(n, r);
            SesSentez.AlcakGecir(d, Hiz, 380f);
            for (int i = 0; i < n; i++)
            {
                float t = i / (float)Hiz;
                d[i] *= 0.75f + 0.15f * Mathf.Sin(SesSentez.Pi2 * t / sure * 2f) + 0.1f * Mathf.Sin(SesSentez.Pi2 * t / sure * 5f + 1.3f);
            }
            // Geçen araçlar: daha parlak gürültü, çan eğrisi zarfla
            var arac = SesSentez.Beyaz(n, r);
            SesSentez.AlcakGecir(arac, Hiz, 900f);
            SesSentez.AlcakGecir(arac, Hiz, 900f);
            var zarf = new float[n];
            for (int k = 0; k < 4; k++)
            {
                float orta = (float)r.NextDouble() * sure, gen = 1.2f + 0.8f * (float)r.NextDouble(), guc = 0.5f + 0.5f * (float)r.NextDouble();
                for (int i = 0; i < n; i++)
                {
                    float t = i / (float)Hiz, fark = Mathf.Abs(t - orta);
                    fark = Mathf.Min(fark, sure - fark);   // döngüde başa sarar
                    zarf[i] += guc * Mathf.Exp(-fark * fark / (gen * gen * 0.5f));
                }
            }
            for (int i = 0; i < n; i++) d[i] = d[i] * 0.7f + arac[i] * zarf[i] * 0.9f;
            SesSentez.Normallestir(d, 0.7f);
            return SesSentez.DonguYap(d, Hiz / 2);
        }

        /// <summary>Yağmur: yüksek geçirilmiş gürültü + rastgele küçük damlalar.</summary>
        static float[] YagmurUret(System.Random r)
        {
            int n = (int)(8f * Hiz);
            var g = SesSentez.Beyaz(n, r);
            var alcak = (float[])g.Clone();
            SesSentez.AlcakGecir(alcak, Hiz, 1100f);
            var d = new float[n];
            for (int i = 0; i < n; i++) d[i] = (g[i] - alcak[i]) * 0.5f;
            SesSentez.AlcakGecir(d, Hiz, 7000f);
            int damla = (int)(8f * 45f);
            for (int k = 0; k < damla; k++)
            {
                int bas = r.Next(n);
                float f = 1800f + 3200f * (float)r.NextDouble(), ses = 0.08f + 0.3f * (float)r.NextDouble();
                int uz = (int)(0.012f * Hiz);
                for (int j = 0; j < uz; j++)
                {
                    float t = j / (float)Hiz;
                    d[(bas + j) % n] += Mathf.Sin(SesSentez.Pi2 * f * t) * Mathf.Exp(-t * 420f) * ses;
                }
            }
            SesSentez.Normallestir(d, 0.6f);
            return SesSentez.DonguYap(d, Hiz / 3);
        }

        /// <summary>Rüzgâr: derin gürültü, yavaş esintiler.</summary>
        static float[] RuzgarUret(System.Random r)
        {
            float sure = 12f;
            int n = (int)(sure * Hiz);
            var d = SesSentez.Beyaz(n, r);
            SesSentez.AlcakGecir(d, Hiz, 520f);
            SesSentez.AlcakGecir(d, Hiz, 520f);
            for (int i = 0; i < n; i++)
            {
                float t = i / (float)Hiz;
                float esinti = 0.55f + 0.3f * Mathf.Sin(SesSentez.Pi2 * t / sure * 3f) + 0.15f * Mathf.Sin(SesSentez.Pi2 * t / sure * 7f + 2f);
                d[i] *= esinti * esinti;
            }
            SesSentez.Normallestir(d, 0.6f);
            return SesSentez.DonguYap(d, Hiz / 2);
        }

        /// <summary>Cırcır böcekleri: farklı perdelerde üç böcek, her biri kendi aralığıyla üçlü "cırr".</summary>
        static float[] CircirUret(System.Random r)
        {
            int n = (int)(6f * Hiz);
            var d = new float[n];
            float[] frekans = { 4300f, 4700f, 3900f }, ses = { 0.5f, 0.32f, 0.22f }, aralik = { 0.52f, 0.61f, 0.73f };
            for (int b = 0; b < 3; b++)
            {
                float t0 = (float)r.NextDouble() * aralik[b];
                for (float t = t0; t < 6f; t += aralik[b] * (0.92f + 0.16f * (float)r.NextDouble()))
                    for (int p = 0; p < 3; p++)
                    {
                        int bas = (int)((t + p * 0.022f) * Hiz), uz = (int)(0.013f * Hiz);
                        for (int j = 0; j < uz; j++)
                        {
                            float tt = j / (float)Hiz;
                            float pencere = Mathf.Sin(Mathf.PI * j / uz);
                            d[(bas + j) % n] += Mathf.Sin(SesSentez.Pi2 * frekans[b] * tt) * pencere * ses[b];
                        }
                    }
            }
            SesSentez.Normallestir(d, 0.5f);
            return d;
        }

        /// <summary>Kuş ötüşü (tek seferlik): 1 kısa yükselen cıvıltılar, 2 iki notalı ıslık, 3 hızlı titreşim.</summary>
        static float[] KusUret(int tur, System.Random r)
        {
            var d = new float[(int)(1.1f * Hiz)];
            double faz = 0;
            void Ton(float basSn, float sureSn, float f0, float f1, float titres, float ses)
            {
                int bas = (int)(basSn * Hiz), uz = (int)(sureSn * Hiz);
                for (int j = 0; j < uz && bas + j < d.Length; j++)
                {
                    float t = j / (float)Hiz, k = j / (float)uz;
                    float f = Mathf.Lerp(f0, f1, k) + titres * Mathf.Sin(SesSentez.Pi2 * 28f * t);
                    faz += SesSentez.Pi2 * f / Hiz;
                    float zarf = Mathf.Sin(Mathf.PI * k);
                    d[bas + j] += (float)System.Math.Sin(faz) * zarf * zarf * ses;
                }
            }
            if (tur == 1)
            {
                int adet = 3 + r.Next(3);
                for (int i = 0; i < adet; i++) Ton(i * 0.11f, 0.055f, 2700f + 150f * i, 4100f + 120f * i, 0f, 0.8f);
            }
            else if (tur == 2)
            {
                Ton(0f, 0.16f, 2600f, 2700f, 90f, 0.7f);
                Ton(0.22f, 0.24f, 3400f, 3250f, 90f, 0.8f);
            }
            else
            {
                for (int i = 0; i < 12; i++) Ton(i * 0.045f, 0.032f, i % 2 == 0 ? 3600f : 3950f, i % 2 == 0 ? 3800f : 3700f, 0f, 0.6f);
            }
            SesSentez.Normallestir(d, 0.8f);
            return d;
        }
    }
}
