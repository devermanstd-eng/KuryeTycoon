using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace KuryeTycoon
{
    /// <summary>
    /// u269 (yeni görünüm): bulut gölgeleri. Güneşe (ana yönlü ışık) döşenebilir bir ışık maskesi (URP light cookie) konur ve
    /// rüzgârla kaydırılır: gölgeler dünyaya bağlıdır, şehrin üstünden yavaşça geçer. Uzaktan bakınca haritaya derinlik ve
    /// canlılık verir (bütün şehir aynı düz ışıkta kalınca ayrıntı gürültü gibi okunuyordu).
    /// Maskeyi okuyan gölgelendiriciler: Pastel, AnimeToon, BoyaliYaprak, Cim, CimKart, Su (_LIGHT_COOKIES); URP/Lit zaten okur.
    /// Bulutluluk hava durumundan (WeatherFx.CloudAmt); yağışlı / kapalı havada gölge yok (ışık zaten yaygın).
    /// Yeni görünüm kapalıyken maske kaldırılır: eski görünüm aynen.
    /// </summary>
    public class BulutGolgesi : MonoBehaviour
    {
        [Tooltip("Maskenin dünyadaki boyu (birim; 1 birim = 1 kare = 14 m). Şehir ~140 birim.")]
        public float boy = 120f;
        [Tooltip("Bulut gölgesinin koyuluğu (0 yok, 1 güneşi tamamen keser)")]
        [Range(0f, 1f)] public float koyuluk = 0.45f;
        [Tooltip("Rüzgârla kayma hızı (birim / gerçek saniye; oyun hızından bağımsız)")]
        public float hiz = 0.5f;
        public Vector2 yon = new Vector2(0.82f, 0.57f);
        [Tooltip("Açık havada bile bu kadar bulut (0–1, kaplanan alan payı)")]
        [Range(0f, 0.6f)] public float enAzKaplama = 0.2f;
        [Range(0f, 0.8f)] public float enCokKaplama = 0.5f;

        public static bool Kapali;   // ölçüm / deneme için elle kapatma

        const int Boyut = 256;
        readonly Dictionary<int, Texture2D> dokular = new Dictionary<int, Texture2D>();
        Light isik;           // maskeyi koyduğumuz güneş
        Texture eskiMaske;
        Vector2 kayma;
        int anahtar = -1;

        void LateUpdate()
        {
            var gunes = RenderSettings.sun;
            int k = Etkin(gunes) ? Anahtar() : -1;
            if (k < 0) { Kaldir(); return; }
            if (isik != gunes)
            {
                Kaldir();
                isik = gunes;
                eskiMaske = gunes.cookie;
            }
            if (k != anahtar || isik.cookie == null)
            {
                isik.cookie = Doku(k);
                anahtar = k;
            }
            var ek = isik.GetUniversalAdditionalLightData();
            if (ek == null) return;
            Vector2 y = yon.sqrMagnitude > 1e-4f ? yon.normalized : Vector2.right;
            kayma += y * hiz * Time.unscaledDeltaTime;
            // maske boy kadar tekrar eder: kaymayı küçük tut (kayan nokta hassasiyeti)
            if (Mathf.Abs(kayma.x) > boy) kayma.x %= boy;
            if (Mathf.Abs(kayma.y) > boy) kayma.y %= boy;
            ek.lightCookieSize = new Vector2(boy, boy);
            ek.lightCookieOffset = kayma;
        }

        static bool Etkin(Light gunes)
        {
            if (Kapali || !YeniGorunum.Acik || !Gorsel3D.Active) return false;
            if (gunes == null || gunes.type != LightType.Directional || !gunes.isActiveAndEnabled) return false;
            var mc = MapCamera.I;
            return mc == null || !mc.FlatMode;
        }

        /// <summary>Kaplama seviyesi (0–4) ve koyuluk: doku önbelleğinin anahtarı. -1: gölge yok (yağış).</summary>
        int Anahtar()
        {
            var w = WeatherFx.I;
            float bulut = 0.3f, yagis = 0f;
            if (w != null && WeatherFx.Enabled)
            {
                bulut = Mathf.Clamp01(w.CloudAmt);
                yagis = Mathf.Max(w.RainAmt, Mathf.Max(w.StormAmt, w.SnowAmt));
            }
            if (yagis > 0.55f) return -1;
            int seviye = Mathf.Clamp(Mathf.RoundToInt(bulut * 4f), 0, 4);
            return seviye * 1000 + Mathf.RoundToInt(koyuluk * 100f);
        }

        Texture2D Doku(int k)
        {
            if (dokular.TryGetValue(k, out var t) && t != null) return t;
            float kaplama = Mathf.Lerp(enAzKaplama, enCokKaplama, (k / 1000) / 4f);
            float koyu = (k % 1000) / 100f;
            t = Uret(kaplama, koyu);
            t.name = "Bulut gölgesi " + k;
            dokular[k] = t;
            return t;
        }

        /// <summary>Döşenebilir bulut maskesi: periyodik değer gürültüsü (fBm), istenen kaplamaya göre eşik, yumuşak kenar.</summary>
        static Texture2D Uret(float kaplama, float koyu)
        {
            var n = new float[Boyut * Boyut];
            for (int y = 0; y < Boyut; y++)
                for (int x = 0; x < Boyut; x++)
                {
                    float u = x / (float)Boyut, v = y / (float)Boyut;
                    // hafif alan bükme: bulut kenarları düz çizgi gibi durmasın
                    float bx = u + 0.08f * (Gurultu(u, v, 3, 91) - 0.5f), by = v + 0.08f * (Gurultu(u, v, 3, 57) - 0.5f);
                    n[y * Boyut + x] = Gurultu(bx, by, 4, 11) * 0.5f + Gurultu(bx, by, 8, 23) * 0.27f +
                                       Gurultu(bx, by, 16, 37) * 0.15f + Gurultu(bx, by, 32, 43) * 0.08f;
                }
            // eşik: değerlerin (1 - kaplama) yüzdeliği (kaplama tam istenen kadar)
            var sirali = (float[])n.Clone();
            System.Array.Sort(sirali);
            float esik = sirali[Mathf.Clamp(Mathf.RoundToInt((1f - kaplama) * (sirali.Length - 1)), 0, sirali.Length - 1)];
            var px = new Color32[n.Length];
            for (int i = 0; i < n.Length; i++)
            {
                float b = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(esik - 0.035f, esik + 0.05f, n[i]));
                byte d = (byte)Mathf.RoundToInt(Mathf.Clamp01(1f - b * koyu) * 255f);
                px[i] = new Color32(d, d, d, d);
            }
            var t = new Texture2D(Boyut, Boyut, TextureFormat.RGBA32, true, true)
            {
                wrapMode = TextureWrapMode.Repeat,
                filterMode = FilterMode.Trilinear,
                anisoLevel = 0,
                hideFlags = HideFlags.DontSave,
            };
            t.SetPixels32(px);
            t.Apply(true, true);
            return t;
        }

        /// <summary>Periyodik değer gürültüsü: [0,1)² dokusunda p hücre, kenarları eşleşir (doku döşenince dikiş yok).</summary>
        static float Gurultu(float u, float v, int p, int tohum)
        {
            float fx = u * p, fy = v * p;
            int x0 = Mathf.FloorToInt(fx), y0 = Mathf.FloorToInt(fy);
            float tx = fx - x0, ty = fy - y0;
            tx = tx * tx * (3f - 2f * tx);
            ty = ty * ty * (3f - 2f * ty);
            float a = Karma(x0, y0, p, tohum), b = Karma(x0 + 1, y0, p, tohum);
            float c = Karma(x0, y0 + 1, p, tohum), d = Karma(x0 + 1, y0 + 1, p, tohum);
            return Mathf.Lerp(Mathf.Lerp(a, b, tx), Mathf.Lerp(c, d, tx), ty);
        }

        static float Karma(int x, int y, int p, int tohum)
        {
            x = ((x % p) + p) % p;
            y = ((y % p) + p) % p;
            unchecked
            {
                uint h = (uint)(x * 374761393 + y * 668265263 + tohum * 1442695041);
                h = (h ^ (h >> 13)) * 1274126177u;
                h ^= h >> 16;
                return (h & 0xffffff) / 16777216f;
            }
        }

        void Kaldir()
        {
            if (isik != null && isik.cookie != null && dokular.ContainsValue(isik.cookie as Texture2D)) isik.cookie = eskiMaske;
            isik = null;
            eskiMaske = null;
            anahtar = -1;
        }

        void OnDisable() => Kaldir();

        void OnDestroy()
        {
            Kaldir();
            foreach (var t in dokular.Values)
                if (t != null) Destroy(t);
            dokular.Clear();
        }
    }
}
