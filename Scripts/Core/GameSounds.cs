using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    public enum Sfx { Teslimat, Iyi, Kotu, Buyuk, Tik, SatinAl, Ustunde, Ac, Kapat, Kart, Para, Damga, Kutlama }

    /// <summary>
    /// Oyun efektleri, The Sims arayüzü havasında: yuvarlak, "baloncuklu" kısa sesler (perdesi bir anlığına yukarı kayan sinüs = "blup").
    /// Ses dosyası gerekmez: ilk açılışta koddan üretilir (SesSentez); Resources/Ses/Efekt/&lt;ad&gt; varsa o çalar.
    ///  • Tik: arayüzde tıklanan her şey (düğme, onay kutusu, kart, satır) · Ustunde: fare düğmenin üstüne gelince çok hafif "tıp"
    ///  • Ac / Kapat: pencere açılır (yükselen iki baloncuk) / kapanır (alçalan) · Kart: karar kartı belirir
    ///  • SatinAl: yatırım harcaması: parlak "çiling" (üç yükselen zil + para şıngırtısı)
    ///  • Iyi / Kotu: iyi haber (majör üç nota) / kötü haber (yumuşak, alçalan iki nota) · Buyuk: kilometre taşı arpeji
    ///  • Teslimat: küçük, tatlı "ding" (çok hızlı oyunda ve art arda gelince susar)
    /// Her çalışta perde biraz oynar (aynı ses tekrarlanınca makineli gibi gelmesin). Müzik Muzik.cs'te, şehir sesleri OrtamSesleri.cs'te;
    /// ayarlar Ayarlar > Ses'te (bu bilgisayarda kalıcı). Unity'de ses kapalıysa hiçbir şey çalmaz, hata da vermez.
    /// </summary>
    public class GameSounds : MonoBehaviour
    {
        public static GameSounds I { get; private set; }

        const int Rate = 44100;
        const int KaynakSayisi = 6;
        readonly AudioSource[] kaynaklar = new AudioSource[KaynakSayisi];
        int siradaki;
        static AudioClip[] clips;   // oyunlar arası tutulur (yeni oyunda yeniden üretilmez)
        readonly float[] lastPlayed = new float[System.Enum.GetValues(typeof(Sfx)).Length];
        //                                         Teslimat Iyi   Kotu  Buyuk Tik    SatinAl Ustunde Ac    Kapat  Kart   Para   Damga  Kutlama
        static readonly float[] MinGap =         { 0.35f, 0.4f, 0.4f, 0.8f, 0.03f, 0.12f, 0.06f, 0.08f, 0.08f, 0.25f, 0.09f, 0.3f, 1.0f };   // aynı ses art arda en az bu kadar arayla
        static readonly float[] BaseVolume =     { 0.30f, 0.42f, 0.38f, 0.48f, 0.36f, 0.48f, 0.10f, 0.32f, 0.28f, 0.34f, 0.22f, 0.6f, 0.5f };
        static readonly float[] PerdeOynamasi =  { 0.03f, 0.0f, 0.0f, 0.0f, 0.05f, 0.03f, 0.08f, 0.02f, 0.02f, 0.02f, 0.10f, 0.03f, 0.0f };

        // ---------------------------------------------------------------- ayarlar
        const string OnKey = "KuryeTycoon.Sesler";
        const string VolumeKey = "KuryeTycoon.SesSeviyesi";
        static int onCache = -1;
        static float volumeCache = -1f;

        /// <summary>Efekt sesleri açık mı.</summary>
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
            for (int i = 0; i < lastPlayed.Length; i++) lastPlayed[i] = -9f;
            if (Application.isBatchMode) return;   // toplu test: ses yok
            // Sesin duyulması için sahnede bir dinleyici olmalı (kamera kodla kurulduysa yoktur)
            if (FindAnyObjectByType<AudioListener>() == null) gameObject.AddComponent<AudioListener>();
            for (int i = 0; i < KaynakSayisi; i++)
            {
                var s = gameObject.AddComponent<AudioSource>();
                s.playOnAwake = false;
                s.spatialBlend = 0f;   // 2D ses: kameranın yerinden bağımsız
                s.priority = 32;
                kaynaklar[i] = s;
            }
            if (clips == null || clips[0] == null || clips[clips.Length - 1] == null) clips = Uret();   // editörde Play'ler arası yok edilmiş olabilir
        }

        void OnDestroy() { if (I == this) I = null; }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi() { clips = null; }

        /// <summary>Sesi çalar (ayar kapalıysa ya da aynı ses az önce çaldıysa çalmaz).</summary>
        public static void Play(Sfx s)
        {
            if (I == null || !Enabled || clips == null || I.kaynaklar[0] == null) return;
            // Çok hızlı oyunda teslimat sesi sürekli çalmasın
            if (s == Sfx.Teslimat && GameClock.I != null && GameClock.I.SpeedMultiplier > 16f) return;
            int i = (int)s;
            float now = Time.unscaledTime;
            if (now - I.lastPlayed[i] < MinGap[i]) return;
            I.lastPlayed[i] = now;
            var k = I.kaynaklar[I.siradaki];
            I.siradaki = (I.siradaki + 1) % KaynakSayisi;
            k.pitch = 1f + PerdeOynamasi[i] * (Random.value * 2f - 1f);
            k.PlayOneShot(clips[i], BaseVolume[i] * Volume);
        }

        /// <summary>
        /// Listede olmayan (koddan sentezlenmiş) bir klibi efekt kanalından çalar: efekt ses düzeyine ve aç / kapa ayarına uyar.
        /// Kurulum sahnesinin etkileşim sesleri (UiKurulumEtkilesim.cs > KurulumSesleri) buradan çalınır.
        /// </summary>
        public static void PlayKlip(AudioClip klip, float ses = 1f, float perde = 1f)
        {
            if (klip == null || I == null || !Enabled || I.kaynaklar[0] == null) return;
            var k = I.kaynaklar[I.siradaki];
            I.siradaki = (I.siradaki + 1) % KaynakSayisi;
            k.pitch = perde;
            k.PlayOneShot(klip, Mathf.Clamp01(ses) * Volume);
        }

        // ---------------------------------------------------------------- arayüz bağlantısı

        /// <summary>U.Tikla ile tıklanır yapılan elemanların (kart, satır, onay kutusu) sınıfı: tıklama sesi bunlarda da çalar.</summary>
        public const string TiklanirSinifi = "tiklanir";

        /// <summary>
        /// Bir UI Toolkit kökündeki bütün tıklanır elemanlara (Button, Toggle, "tiklanir" sınıfı) tıklama ve üstüne gelme sesi bağlar.
        /// Kök başına bir kez; olaylar kökte yakalanır (TrickleDown), sonradan eklenen elemanlar da ses verir.
        /// </summary>
        public static void ButonSesiBagla(VisualElement kok)
        {
            if (kok == null || kok.ClassListContains("ses-bagli")) return;
            kok.AddToClassList("ses-bagli");
            kok.RegisterCallback<PointerDownEvent>(e =>
            {
                if (e.button != 0) return;
                for (var v = e.target as VisualElement; v != null && v != kok; v = v.parent)
                    if (Tiklanir(v))
                    {
                        if (v.enabledInHierarchy) Play(Sfx.Tik);
                        return;
                    }
            }, TrickleDown.TrickleDown);
            // Üstüne gelme: giriş olayı her elemana ayrı gelir; yalnız tıklanır elemanın kendisine girilince çalar
            kok.RegisterCallback<PointerEnterEvent>(e =>
            {
                if (e.target is VisualElement v && v != kok && Tiklanir(v) && v.enabledInHierarchy) Play(Sfx.Ustunde);
            }, TrickleDown.TrickleDown);
        }

        static bool Tiklanir(VisualElement v) => v is Button || v is Toggle || v.ClassListContains(TiklanirSinifi);

        // ---------------------------------------------------------------- üretim

        static AudioClip[] Uret()
        {
            var adlar = System.Enum.GetNames(typeof(Sfx));
            var c = new AudioClip[adlar.Length];
            for (int i = 0; i < c.Length; i++) c[i] = Resources.Load<AudioClip>("Ses/Efekt/" + adlar[i]);
            void Yoksa(Sfx s, System.Func<float[]> uret) { int i = (int)s; if (c[i] == null) c[i] = SesSentez.Klip(adlar[i], uret(), Rate); }

            Yoksa(Sfx.Tik, () => Seri(0.14f, (0f, 620f, 1f)));
            Yoksa(Sfx.Ustunde, () => Seri(0.08f, (0f, 1180f, 0.6f)));
            Yoksa(Sfx.Ac, () => Seri(0.26f, (0f, 523f, 0.8f), (0.065f, 784f, 1f)));
            Yoksa(Sfx.Kapat, () => Seri(0.26f, (0f, 784f, 0.8f), (0.065f, 523f, 0.9f)));
            Yoksa(Sfx.Kart, () => Seri(0.34f, (0f, 659f, 0.7f), (0.06f, 880f, 0.8f), (0.12f, 1319f, 0.6f)));
            Yoksa(Sfx.Iyi, () => Seri(0.42f, (0f, 784f, 0.8f), (0.08f, 988f, 0.85f), (0.16f, 1175f, 1f)));
            Yoksa(Sfx.Kotu, () => Seri(0.4f, (0f, 466f, 0.9f), (0.13f, 392f, 0.9f)));
            Yoksa(Sfx.Buyuk, () => Seri(0.75f, (0f, 523f, 0.7f), (0.08f, 659f, 0.75f), (0.16f, 784f, 0.8f), (0.24f, 1047f, 1f), (0.36f, 1568f, 0.5f)));
            Yoksa(Sfx.Teslimat, () => Seri(0.3f, (0f, 1047f, 0.7f), (0.07f, 1568f, 0.6f)));
            Yoksa(Sfx.SatinAl, Kasa);
            // u175: oyun hissi efektleri (UiEfektler.cs)
            Yoksa(Sfx.Para, Tink);
            Yoksa(Sfx.Damga, Tok);
            Yoksa(Sfx.Kutlama, () => Seri(0.95f, (0f, 523f, 0.7f), (0.09f, 659f, 0.75f), (0.18f, 784f, 0.8f), (0.27f, 1047f, 1f),
                                           (0.40f, 1319f, 0.7f), (0.48f, 1568f, 0.6f), (0.56f, 2093f, 0.45f)));
            return c;
        }

        /// <summary>Notaları (başlangıç sn, frekans, ses) sırayla baloncuk sesi olarak çalan kısa klip.</summary>
        static float[] Seri(float sure, params (float bas, float f, float ses)[] notalar)
        {
            var d = new float[(int)((sure + 0.05f) * Rate)];
            foreach (var (bas, f, ses) in notalar) Blup(d, bas, f, ses);
            SesSentez.Normallestir(d, 0.85f);
            return d;
        }

        /// <summary>
        /// "Blup": perdesi ilk ~25 ms'de %72'den tam frekansa kayan, yumuşak sönen sinüs + biraz oktav (balon / damla gibi yuvarlak).
        /// The Sims arayüz seslerinin karakteri budur: sert bir tık değil, minik bir baloncuk.
        /// </summary>
        static void Blup(float[] d, float basSn, float f, float ses)
        {
            int bas = (int)(basSn * Rate);
            int uz = Mathf.Min(d.Length - bas, (int)(0.16f * Rate));
            double faz = 0;
            for (int j = 0; j < uz; j++)
            {
                float t = j / (float)Rate;
                float kay = 0.72f + 0.28f * (1f - Mathf.Exp(-t / 0.009f));   // perde yukarı kayar
                faz += SesSentez.Pi2 * f * kay / Rate;
                float zarf = Mathf.Min(1f, t / 0.003f) * Mathf.Exp(-t / 0.045f);
                float w = (float)System.Math.Sin(faz) + 0.22f * (float)System.Math.Sin(2 * faz) * Mathf.Exp(-t / 0.015f);
                d[bas + j] += w * zarf * ses;
            }
        }

        /// <summary>u175: tek madeni para "tink": kısa metalik çarpma + küçük parlak zil (kasaya giren para).</summary>
        static float[] Tink()
        {
            var d = new float[(int)(0.22f * Rate)];
            for (int j = 0; j < (int)(0.025f * Rate); j++)
            {
                float t = j / (float)Rate;
                d[j] += Mathf.Sin(SesSentez.Pi2 * 5600f * t) * Mathf.Exp(-t * 180f) * 0.25f;
            }
            float[] ust = { 2.76f }, ustSes = { 0.25f };
            SesSentez.Vurmali(d, Rate, 0.01, 2637f, 0.5f, 0.09f, ust, ustSes, false);
            SesSentez.Normallestir(d, 0.8f);
            return d;
        }

        /// <summary>u175: damga "tok": alçak, kısa, boğuk vuruş (kâğıda inen lastik damga) + hafif kâğıt hışırtısı.</summary>
        static float[] Tok()
        {
            var d = new float[(int)(0.35f * Rate)];
            var r = new System.Random(7);
            double faz = 0;
            for (int j = 0; j < d.Length; j++)
            {
                float t = j / (float)Rate;
                float f = 70f + 90f * Mathf.Exp(-t * 30f);   // perde düşer: "tok"
                faz += SesSentez.Pi2 * f / Rate;
                d[j] += (float)System.Math.Sin(faz) * Mathf.Exp(-t * 14f) * Mathf.Min(1f, t / 0.002f);
                if (t < 0.06f) d[j] += ((float)r.NextDouble() * 2f - 1f) * 0.35f * Mathf.Exp(-t * 60f);
            }
            SesSentez.AlcakGecir(d, Rate, 1800f);
            SesSentez.Normallestir(d, 0.9f);
            return d;
        }

        /// <summary>"Çiling": para şıngırtısı + üç yükselen parlak zil (madeni para / kasa).</summary>
        static float[] Kasa()
        {
            var d = new float[(int)(0.7f * Rate)];
            var r = new System.Random(11);
            for (int k = 0; k < 5; k++)   // birkaç madeni para çarpışması
            {
                int bas = (int)((0.004f + 0.018f * k) * Rate);
                float f = 5200f + 900f * (float)r.NextDouble();
                for (int j = 0; j < (int)(0.03f * Rate) && bas + j < d.Length; j++)
                {
                    float t = j / (float)Rate;
                    d[bas + j] += Mathf.Sin(SesSentez.Pi2 * f * t) * Mathf.Exp(-t * 160f) * 0.18f;
                }
            }
            float[] ust = { 2.76f, 5.4f }, ustSes = { 0.28f, 0.1f };   // zilin uyumsuz üst tonları: metalik ama yumuşak
            SesSentez.Vurmali(d, Rate, 0.05, 1319f, 0.42f, 0.12f, ust, ustSes, false);
            SesSentez.Vurmali(d, Rate, 0.10, 1760f, 0.46f, 0.14f, ust, ustSes, false);
            SesSentez.Vurmali(d, Rate, 0.15, 2637f, 0.5f, 0.24f, ust, ustSes, false);
            SesSentez.Normallestir(d, 0.8f);
            return d;
        }
    }
}
