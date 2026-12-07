using System.Collections.Generic;
using System.Threading.Tasks;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// u162: arka plan müziği. Ses dosyası yoksa dört kısa parça ilk açılışta arka planda koddan bestelenir (SesSentez): yumuşak akorlar,
    /// bas, marimba ezgisi (pentatonik, motif + çeşitleme), hafif davul. Her parça ~40 sn ve dikişsiz döner; birkaç turdan sonra
    /// 4 sn'lik çapraz geçişle başka parçaya geçer. Gece (21:00–06:00) sakin parçalar seçilir.
    /// Resources/Ses/Muzik/ altında ses dosyası varsa onlar çalar (bu bestelerin yerini alır).
    /// Ayar: Ayarlar > Ses > Müzik (açık/kapalı, seviye; PlayerPrefs). Oyunlar arası yaşar (yeni oyunda müzik kesilmez).
    /// Toplu testte (batchmode) hiçbir şey yapmaz.
    /// </summary>
    public class Muzik : MonoBehaviour
    {
        static Muzik I;

        const string AcikAnahtar = "KuryeTycoon.Muzik";
        const string SeviyeAnahtar = "KuryeTycoon.MuzikSeviyesi";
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
            get { if (seviyeOnbellek < 0f) seviyeOnbellek = PlayerPrefs.GetFloat(SeviyeAnahtar, 0.5f); return seviyeOnbellek; }
            set { seviyeOnbellek = Mathf.Clamp01(value); PlayerPrefs.SetFloat(SeviyeAnahtar, seviyeOnbellek); }
        }

        const int Hiz = 22050;
        const float TemelSes = 0.55f;
        const float GecisSn = 4f;

        struct Parca { public string ad; public AudioClip klip; public bool gece; }
        readonly List<Parca> parcalar = new List<Parca>();
        Task<List<(string ad, bool gece, float[] veri)>> uretim;

        AudioSource a, b;          // çapraz geçiş için iki kaynak; "a" çalan
        int calan = -1;
        float calmaSn, gecisSn = -1f, sonenBas;
        bool uretildi;
        float uretimBas;
        System.Random secici = new System.Random();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi() { I = null; acikOnbellek = -1; seviyeOnbellek = -1f; }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Boot()
        {
            if (I != null || Application.isBatchMode) return;
            var go = new GameObject("Müzik");
            DontDestroyOnLoad(go);
            I = go.AddComponent<Muzik>();
        }

        void Awake()
        {
            a = Kaynak(); b = Kaynak();
            var dosyalar = Resources.LoadAll<AudioClip>("Ses/Muzik");
            if (dosyalar != null && dosyalar.Length > 0)
            {
                foreach (var k in dosyalar)
                    parcalar.Add(new Parca { ad = k.name, klip = k, gece = k.name.ToLowerInvariant().Contains("gece") });
                return;
            }
            uretimBas = Time.realtimeSinceStartup;
            uretim = Task.Run(Besteler);
        }

        AudioSource Kaynak()
        {
            var s = gameObject.AddComponent<AudioSource>();
            s.playOnAwake = false; s.loop = true; s.spatialBlend = 0f; s.volume = 0f; s.priority = 0;
            return s;
        }

        void OnDestroy()
        {
            if (I == this) I = null;
            if (uretildi) foreach (var p in parcalar) if (p.klip != null) Destroy(p.klip);
        }

        void Update()
        {
            if (uretim != null)
            {
                if (!uretim.IsCompleted) return;
                if (uretim.IsFaulted) { Debug.LogWarning("Kurye Tycoon · müzik üretilemedi: " + uretim.Exception?.GetBaseException().Message); uretim = null; enabled = false; return; }
                foreach (var (ad, gece, veri) in uretim.Result) parcalar.Add(new Parca { ad = ad, klip = SesSentez.Klip("Müzik " + ad, veri, Hiz), gece = gece });
                uretim = null;
                uretildi = true;
                float topSn = 0f; foreach (var p in parcalar) topSn += p.klip.length;
                Debug.Log($"Kurye Tycoon · müzik hazır: {parcalar.Count} parça ({topSn:0} sn), {(Time.realtimeSinceStartup - uretimBas) * 1000f:0} ms (arka planda)");
            }
            if (parcalar.Count == 0) return;

            float hedef = Acik ? TemelSes * Seviye : 0f;
            float dt = Time.unscaledDeltaTime;
            if (calan < 0)
            {
                if (hedef <= 0f) return;
                Basla(Sec(), a);
                gecisSn = 0f; sonenBas = 0f;
            }
            calmaSn += dt;

            // Parça değişimi: en az iki tur ve 80 sn çaldıysa
            var klip = parcalar[calan].klip;
            if (gecisSn < 0f && parcalar.Count > 1 && calmaSn > Mathf.Max(80f, klip.length * 2f) - GecisSn)
            {
                (a, b) = (b, a);   // yeni parça "a"ya, eski "b"de söner
                sonenBas = b.volume;
                Basla(Sec(), a);
                gecisSn = 0f;
            }

            if (gecisSn >= 0f)
            {
                gecisSn += dt;
                float k = Mathf.Clamp01(gecisSn / GecisSn);
                a.volume = hedef * k;
                b.volume = Mathf.Min(sonenBas, hedef) * (1f - k);
                if (k >= 1f) { gecisSn = -1f; b.Stop(); b.volume = 0f; }
            }
            else a.volume = Mathf.MoveTowards(a.volume, hedef, dt * 0.5f);

            // Kapatılınca sonunda dur (ayar açılınca kaldığı yerden değil, yeni parçayla başlar)
            if (hedef <= 0f && a.volume <= 0.001f && gecisSn < 0f && a.isPlaying) { a.Stop(); calan = -1; }
        }

        void Basla(int i, AudioSource s)
        {
            calan = i; calmaSn = 0f;
            s.clip = parcalar[i].klip;
            s.volume = 0f;
            s.Play();
        }

        int Sec()
        {
            var clk = GameClock.I;
            bool oyunda = GameBootstrap.I != null && GameBootstrap.I.Started && clk != null;
            bool gece = oyunda && (clk.Hour >= 21 || clk.Hour < 6);
            var aday = new List<int>();
            for (int i = 0; i < parcalar.Count; i++)
                if (i != calan && (parcalar.Count <= 2 || parcalar[i].gece == gece || (!gece && !parcalar[i].gece))) aday.Add(i);
            if (aday.Count == 0) for (int i = 0; i < parcalar.Count; i++) if (i != calan) aday.Add(i);
            if (aday.Count == 0) return 0;
            return aday[secici.Next(aday.Count)];
        }

        // ------------------------------------------------------------------ besteler (arka plan iş parçacığı)

        struct Akor { public int kok; public int[] tonlar; public Akor(int k, params int[] t) { kok = k; tonlar = t; } }

        static readonly int[] Maj7 = { 0, 4, 7, 11 }, Min7 = { 0, 3, 7, 10 }, Maj = { 0, 4, 7 }, Add9 = { 0, 4, 7, 14 };
        static readonly int[] PentaMajor = { 0, 2, 4, 7, 9 }, PentaMinor = { 0, 3, 5, 7, 10 };

        static List<(string, bool, float[])> Besteler()
        {
            var l = new List<(string, bool, float[])>
            {
                (Dil.L("Sabah"), false, Beste(60, 88, false, false, 101, new Akor(0, Maj7), new Akor(9, Min7), new Akor(5, Maj7), new Akor(7, Add9))),
                (Dil.L("Öğle"), false, Beste(65, 92, false, false, 202, new Akor(5, Maj7), new Akor(7, Maj), new Akor(4, Min7), new Akor(9, Min7))),
                (Dil.L("Akşam"), true, Beste(62, 80, false, true, 303, new Akor(0, Maj7), new Akor(4, Min7), new Akor(9, Min7), new Akor(5, Maj7))),
                (Dil.L("Gece"), true, Beste(57, 72, true, true, 404, new Akor(0, Min7), new Akor(8, Maj7), new Akor(3, Maj7), new Akor(10, Maj))),
            };
            return l;
        }

        /// <summary>
        /// 16 ölçülük parça: 4 akor × 2 ölçü, iki tur. Ezgi 4 ölçülük motif; 2. ve 4. dörtlükte çeşitlenir, son ölçü köke iner.
        /// </summary>
        static float[] Beste(int ton, float bpm, bool minor, bool sakin, int tohum, params Akor[] akorlar)
        {
            var r = new System.Random(tohum);
            float vurus = 60f / bpm, olcu = vurus * 4f;
            const int olcuSayisi = 16;
            int n = (int)(olcu * olcuSayisi * Hiz);
            var mix = new float[n];
            var ezgi = new float[n];
            var penta = minor ? PentaMinor : PentaMajor;

            // Akor dolgusu ve bas
            for (int o = 0; o < olcuSayisi; o += 2)
            {
                var ak = akorlar[(o / 2) % akorlar.Length];
                double bas = o * olcu;
                foreach (int t in ak.tonlar)
                {
                    int m = ton + ak.kok + t;
                    while (m >= 66) m -= 12;
                    while (m < 52) m += 12;
                    SesSentez.Dolgu(mix, Hiz, bas, olcu * 2f - 0.05f, SesSentez.Frekans(m), sakin ? 0.075f : 0.065f, true);
                }
                int kokNota = ton + ak.kok;
                while (kokNota >= 48) kokNota -= 12;
                while (kokNota < 36) kokNota += 12;
                for (int oo = 0; oo < 2; oo++)
                    for (int v = 0; v < 4; v += 2)
                    {
                        int nota = v == 2 && r.NextDouble() < 0.4 ? kokNota + 7 : kokNota;
                        SesSentez.Vurmali(mix, Hiz, bas + (oo * 4 + v) * vurus, SesSentez.Frekans(nota), sakin ? 0.22f : 0.28f, 0.55f,
                                          new[] { 2f, 3f }, new[] { 0.3f, 0.08f }, true);
                        if (!sakin && v == 0 && r.NextDouble() < 0.35)   // senkoplu ara nota
                            SesSentez.Vurmali(mix, Hiz, bas + (oo * 4 + 1.5) * vurus, SesSentez.Frekans(nota), 0.16f, 0.35f,
                                              new[] { 2f }, new[] { 0.25f }, true);
                    }
            }

            // Ezgi: motif (4 ölçü × 8 sekizlik) üret, dörtlüklere çeşitleyerek yay
            int sekizlik = 8;
            var motif = new int[4 * sekizlik];   // -1 = sus, yoksa pentatonik sıra (0 = ezgi tabanı)
            int sira = 5;
            double susma = sakin ? 0.55 : 0.38;
            for (int i = 0; i < motif.Length; i++)
            {
                bool guclu = i % 4 == 0;
                if (!guclu && r.NextDouble() < susma) { motif[i] = -1; continue; }
                if (guclu && r.NextDouble() < 0.15) { motif[i] = -1; continue; }
                sira = Mathf.Clamp(sira + r.Next(-2, 3), 2, 9);
                motif[i] = sira;
            }
            for (int dortluk = 0; dortluk < 4; dortluk++)
                for (int i = 0; i < motif.Length; i++)
                {
                    int s = motif[i];
                    if (dortluk % 2 == 1 && i >= motif.Length / 2 && s >= 0 && r.NextDouble() < 0.5) s = Mathf.Clamp(s + r.Next(-2, 3), 1, 10);   // çeşitleme
                    bool son = dortluk == 3 && i >= motif.Length - sekizlik;
                    if (son) s = i == motif.Length - sekizlik ? 5 : -1;   // son ölçü: köke in, sonra sus
                    if (s < 0) continue;
                    int nota = ton + penta[s % 5] + 12 * (s / 5);
                    double t = (dortluk * 4 + i / (double)sekizlik) * olcu;
                    t += (i % 2 == 1 ? 0.06 : 0.0) * vurus;   // hafif sallantı (swing)
                    float ses = (i % 4 == 0 ? 0.20f : 0.15f) * (0.85f + 0.3f * (float)r.NextDouble());
                    SesSentez.Vurmali(ezgi, Hiz, t, SesSentez.Frekans(nota), ses, sakin ? 0.5f : 0.38f,
                                      new[] { 3.99f, 9.2f }, new[] { 0.22f, 0.06f }, true);
                }
            // Ezgi + 3/8 vuruş gecikmeli yankı
            int gecikme = (int)(vurus * 0.75f * Hiz);
            for (int i = 0; i < n; i++) mix[i] += ezgi[i] + 0.28f * ezgi[(i - gecikme + n) % n];

            // Davul ve çıngırak (sakin parçalarda yok / az)
            for (int o = 0; o < olcuSayisi; o++)
                for (int v = 0; v < 8; v++)
                {
                    double t = o * olcu + v * vurus / 2f;
                    if (!sakin && (v == 0 || v == 4)) SesSentez.Davul(mix, Hiz, t, 0.32f, true);
                    if (v % 2 == 1 && (!sakin || v == 3 || v == 7)) SesSentez.Cingirak(mix, Hiz, t, sakin ? 0.03f : 0.05f, r, true);
                }

            SesSentez.AlcakGecir(mix, Hiz, sakin ? 3800f : 5200f);
            SesSentez.Normallestir(mix, 0.7f);
            return mix;
        }
    }
}
