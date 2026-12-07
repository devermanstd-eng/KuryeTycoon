using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    public enum Sfx { Teslimat, Iyi, Kotu, Buyuk, Tik, SatinAl }

    /// <summary>
    /// Oyun efektleri. Ses dosyası gerekmez: kısa tonlar ilk açılışta koddan üretilir (SesSentez); Resources/Ses/Efekt/&lt;ad&gt; varsa o çalar.
    ///  • Teslimat: yumuşak "ding" (çok hızlı oyunda ve art arda gelince susar)
    ///  • İyi / kötü bildirim: yükselen / alçalan iki nota
    ///  • Büyük an (kilometre taşı): kısa arpej
    ///  • Tik (u162): arayüzdeki her düğme tıklaması (ButonSesiBagla)
    ///  • SatinAl (u162): yatırım harcaması (geliştirme, bölge, sözleşme, ağaç düğümü…): "ka-çing"
    /// Müzik Muzik.cs'te, şehir / hava sesleri OrtamSesleri.cs'te; üçünün de ayarı Ayarlar > Ses'te (bu bilgisayarda kalıcı).
    /// Unity'de ses kapalıysa (Project Settings > Audio > Disable Unity Audio) hiçbir şey çalmaz, hata da vermez.
    /// </summary>
    public class GameSounds : MonoBehaviour
    {
        public static GameSounds I { get; private set; }

        const int Rate = 44100;
        AudioSource source;
        static AudioClip[] clips;   // u162: oyunlar arası tutulur (yeni oyunda yeniden üretilmez)
        readonly float[] lastPlayed = { -9f, -9f, -9f, -9f, -9f, -9f };
        static readonly float[] MinGap = { 0.35f, 0.5f, 0.5f, 0.8f, 0.04f, 0.15f };   // aynı ses art arda en az bu kadar arayla
        static readonly float[] BaseVolume = { 0.22f, 0.35f, 0.35f, 0.45f, 0.16f, 0.34f };

        // ---------------------------------------------------------------- ayarlar
        const string OnKey = "KuryeTycoon.Sesler";
        const string VolumeKey = "KuryeTycoon.SesSeviyesi";
        static int onCache = -1;
        static float volumeCache = -1f;

        /// <summary>Efekt sesleri açık mı (eski "Sesler" ayarı).</summary>
        public static bool Enabled
        {
            get
            {
                if (onCache < 0) onCache = PlayerPrefs.GetInt(OnKey, 1);
                return onCache == 1;
            }
            set
            {
                onCache = value ? 1 : 0;
                PlayerPrefs.SetInt(OnKey, onCache);
                PlayerPrefs.Save();
            }
        }

        /// <summary>Efekt ses seviyesi, 0–1.</summary>
        public static float Volume
        {
            get
            {
                if (volumeCache < 0f) volumeCache = PlayerPrefs.GetFloat(VolumeKey, 0.6f);
                return volumeCache;
            }
            set
            {
                volumeCache = Mathf.Clamp01(value);
                PlayerPrefs.SetFloat(VolumeKey, volumeCache);   // kaydırırken her kare diske yazmasın: Unity çıkışta kaydeder
            }
        }

        void Awake()
        {
            I = this;
            if (Application.isBatchMode) return;   // toplu test: ses yok
            // Sesin duyulması için sahnede bir dinleyici olmalı (kamera kodla kurulduysa yoktur)
            if (FindAnyObjectByType<AudioListener>() == null) gameObject.AddComponent<AudioListener>();
            source = gameObject.AddComponent<AudioSource>();
            source.playOnAwake = false;
            source.spatialBlend = 0f;   // 2D ses: kameranın yerinden bağımsız
            if (clips == null || clips[0] == null || clips[4] == null) clips = Uret();   // editörde Play'ler arası yok edilmiş olabilir
        }

        void OnDestroy() { if (I == this) I = null; }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi() { clips = null; }

        static AudioClip[] Uret()
        {
            var adlar = System.Enum.GetNames(typeof(Sfx));
            var c = new AudioClip[adlar.Length];
            for (int i = 0; i < c.Length; i++) c[i] = Resources.Load<AudioClip>("Ses/Efekt/" + adlar[i]);
            if (c[0] == null) c[0] = Make("Teslimat", new[] { 1318.5f }, 0.28f, 0f, 9f);
            if (c[1] == null) c[1] = Make("Iyi", new[] { 1046.5f, 1568f }, 0.13f, 0.11f, 7f);
            if (c[2] == null) c[2] = Make("Kotu", new[] { 440f, 329.6f }, 0.16f, 0.14f, 6f);
            if (c[3] == null) c[3] = Make("Buyuk", new[] { 523.3f, 659.3f, 784f, 1046.5f }, 0.2f, 0.09f, 5f);
            if (c[4] == null) c[4] = TikUret();
            if (c[5] == null) c[5] = KasaUret();
            return c;
        }

        /// <summary>Sesi çalar (ayar kapalıysa ya da aynı ses az önce çaldıysa çalmaz).</summary>
        public static void Play(Sfx s)
        {
            if (I == null || !Enabled || I.source == null || clips == null) return;
            // Çok hızlı oyunda teslimat sesi sürekli çalmasın
            if (s == Sfx.Teslimat && GameClock.I != null && GameClock.I.SpeedMultiplier > 16f) return;
            int i = (int)s;
            float now = Time.unscaledTime;
            if (now - I.lastPlayed[i] < MinGap[i]) return;
            I.lastPlayed[i] = now;
            I.source.PlayOneShot(clips[i], BaseVolume[i] * Volume);
        }

        /// <summary>
        /// u162: bir UI Toolkit kökündeki bütün düğmelere (Button, Toggle) tıklama sesi bağlar. Kök başına bir kez çağrılır;
        /// tıklama kökte yakalanır (TrickleDown), sonradan eklenen düğmeler de ses verir.
        /// </summary>
        public static void ButonSesiBagla(VisualElement kok)
        {
            if (kok == null || kok.ClassListContains("ses-bagli")) return;
            kok.AddToClassList("ses-bagli");
            kok.RegisterCallback<ClickEvent>(e =>
            {
                for (var v = e.target as VisualElement; v != null && v != kok; v = v.parent)
                    if (v is Button || v is Toggle)
                    {
                        if (v.enabledInHierarchy) Play(Sfx.Tik);
                        return;
                    }
            }, TrickleDown.TrickleDown);
        }

        /// <summary>
        /// Notaları sırayla çalan kısa bir klip üretir. Her nota zil gibi: temel ton + biraz üst ton, üstel sönüm.
        /// </summary>
        static AudioClip Make(string name, float[] notes, float noteLength, float step, float decay)
        {
            float total = step * (notes.Length - 1) + noteLength;
            int n = Mathf.CeilToInt(total * Rate);
            var data = new float[n];
            for (int k = 0; k < notes.Length; k++)
            {
                int start = Mathf.RoundToInt(k * step * Rate);
                int len = Mathf.Min(n - start, Mathf.CeilToInt(noteLength * Rate));
                float f = notes[k];
                for (int j = 0; j < len; j++)
                {
                    float t = j / (float)Rate;
                    float env = Mathf.Exp(-t * decay / noteLength * 0.25f) * Mathf.Clamp01(t / 0.004f); // yumuşak başlangıç, sönüm
                    env *= Mathf.Clamp01((len - j) / (0.01f * Rate));                                  // sonda tık olmasın
                    float w = Mathf.Sin(2f * Mathf.PI * f * t) + 0.3f * Mathf.Sin(4f * Mathf.PI * f * t) + 0.12f * Mathf.Sin(6f * Mathf.PI * f * t);
                    data[start + j] += w * env * 0.5f;
                }
            }
            var clip = AudioClip.Create(name, n, 1, Rate, false);
            clip.SetData(data, 0);
            return clip;
        }

        /// <summary>Kısa, yumuşak tık: tahta düğme gibi (yüksek sinüs + azıcık gürültü, 30 ms).</summary>
        static AudioClip TikUret()
        {
            int n = (int)(0.035f * Rate);
            var d = new float[n];
            var r = new System.Random(7);
            for (int j = 0; j < n; j++)
            {
                float t = j / (float)Rate;
                float zarf = Mathf.Exp(-t * 180f) * Mathf.Clamp01(t / 0.0008f);
                d[j] = (0.7f * Mathf.Sin(SesSentez.Pi2 * 1750f * t) + 0.3f * Mathf.Sin(SesSentez.Pi2 * 3100f * t)
                        + 0.25f * (float)(r.NextDouble() * 2 - 1)) * zarf * 0.6f;
            }
            return SesSentez.Klip("Tik", d, Rate);
        }

        /// <summary>"Ka-çing": kısa madeni para hışırtısı + iki metalik zil notası.</summary>
        static AudioClip KasaUret()
        {
            int n = (int)(0.75f * Rate);
            var d = new float[n];
            var r = new System.Random(11);
            for (int j = 0; j < (int)(0.06f * Rate); j++)   // para hışırtısı
            {
                float t = j / (float)Rate;
                d[j] += (float)(r.NextDouble() * 2 - 1) * Mathf.Exp(-t * 60f) * 0.25f;
            }
            float[] ust = { 2.76f, 5.4f }, ustSes = { 0.35f, 0.15f };   // zilin uyumsuz üst tonları: metalik
            SesSentez.Vurmali(d, Rate, 0.035, 1568f, 0.45f, 0.18f, ust, ustSes, false);
            SesSentez.Vurmali(d, Rate, 0.105, 2093f, 0.5f, 0.28f, ust, ustSes, false);
            SesSentez.Normallestir(d, 0.8f);
            return SesSentez.Klip("SatinAl", d, Rate);
        }
    }
}
