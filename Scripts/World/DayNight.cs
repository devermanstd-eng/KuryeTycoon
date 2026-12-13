using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Gece / gündüz döngüsü (sadece görüntü):
    ///  • Gün doğumu ve batımı mevsime göre değişir (Northbrook: Aralık'ta ~07:30–15:50, Haziran'da ~04:45–20:45).
    ///  • Şafakta pembe, akşamüstü turuncu ışık; gece şehir kararır (lacivert ton).
    ///  • Akşam binaların pencerelerinde ışıklar yanar (gece ilerledikçe azalır), kavşaklarda ve yollarda sokak lambaları yanar.
    /// WeatherFx'in kaydının (Ciz2D.Hava) başında çizilir: arayüzün altında, yağmur/karın altında kalır.
    /// Ayarlar > Harita > "Gece ve gündüz" ile kapatılabilir.
    /// </summary>
    public static class DayNight
    {
        const string PrefKey = "KuryeTycoon.GeceGunduz";
        static int enabledCache = -1;
        public static bool Enabled
        {
            get
            {
                if (enabledCache < 0) enabledCache = PlayerPrefs.GetInt(PrefKey, 1);
                return enabledCache == 1;
            }
            set
            {
                enabledCache = value ? 1 : 0;
                PlayerPrefs.SetInt(PrefKey, enabledCache);
                PlayerPrefs.Save();
            }
        }

        // ---------------------------------------------------------------- saat ve mevsim

        public static float HourF => GameClock.I == null ? 12f : (GameClock.I.TotalMinutes % 1440f) / 60f;

        // ---------------------------------------------------------------- günün dört bölümü (referanstaki gibi sabit saatler)
        // Sabah 06–11 · Gündüz 11–17 · Akşam 17–21 · Gece 21–06. Işık (Gorsel3D) ve gece ışıkları bu saatlere göre ayarlanır.
        public const float SabahBaslar = 6f, GunduzBaslar = 11f, AksamBaslar = 17f, GeceBaslar = 21f;

        public enum Bolum { Sabah, Gunduz, Aksam, Gece }

        public static Bolum BolumOf(float h)
        {
            h = ((h % 24f) + 24f) % 24f;
            if (h >= SabahBaslar && h < GunduzBaslar) return Bolum.Sabah;
            if (h >= GunduzBaslar && h < AksamBaslar) return Bolum.Gunduz;
            if (h >= AksamBaslar && h < GeceBaslar) return Bolum.Aksam;
            return Bolum.Gece;
        }

        public static Bolum CurrentBolum => BolumOf(HourF);

        public static string BolumAdi(Bolum b) =>
            b == Bolum.Sabah ? Dil.L("Sabah") : b == Bolum.Gunduz ? Dil.L("Gündüz") : b == Bolum.Aksam ? Dil.L("Akşam") : Dil.L("Gece");

        /// <summary>Güneş sabahın başında doğar, akşamın ortasında batar (gece 21'de tam karanlık).</summary>
        public static float Sunrise => SabahBaslar;
        public static float Sunset => 19.6f;

        /// <summary>0 = gündüz, 1 = tam gece. Akşam 19:20'den sonra kararır, 21:00'de tam gece; sabah 05:15–06:50 arası aydınlanır.</summary>
        public static float Night01
        {
            get
            {
                float h = HourF;
                if (h >= 12f) return Smooth(19.3f, GeceBaslar, h);
                return 1f - Smooth(5.25f, 6.8f, h);
            }
        }

        /// <summary>Güneşin görünürlüğü (hava efektlerindeki güneş parlaması bununla çarpılır).</summary>
        public static float Daylight01 => Enabled ? 1f - Night01 : 1f;

        /// <summary>Gün batımı renkleri: akşamın ortasında (19:00) en güçlü.</summary>
        public static float Dusk01
        {
            get
            {
                float h = HourF;
                if (h < 12f) return 0f;
                return Mathf.Clamp01(1f - Mathf.Abs(h - 19f) / 1.6f);
            }
        }

        /// <summary>Şafak renkleri: sabahın başında (06:00) en güçlü.</summary>
        public static float Dawn01
        {
            get
            {
                float h = HourF;
                if (h >= 12f) return 0f;
                return Mathf.Clamp01(1f - Mathf.Abs(h - 6f) / 1.1f);
            }
        }

        /// <summary>Penceresi yanan binaların oranı: akşam çok, gece yarısından sonra azalır, sabaha karşı biraz artar.</summary>
        static float LitFraction
        {
            get
            {
                float h = HourF;
                if (h >= 12f) return 0.55f;
                if (h < 5f) return Mathf.Lerp(0.38f, 0.12f, h / 5f);   // gece yarısından sonra çoğu ev uyur
                return 0.32f;
            }
        }

        static float Smooth(float a, float b, float x) => Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(a, b, x));

        public static string PhaseName => BolumAdi(CurrentBolum);

        // ---------------------------------------------------------------- çizim

        static Texture2D glow, dotTex;

        static Texture2D Glow()
        {
            if (glow != null) return glow;
            int n = 64;
            glow = new Texture2D(n, n, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear };
            var px = new Color[n * n];
            for (int y = 0; y < n; y++)
                for (int x = 0; x < n; x++)
                {
                    float d = Vector2.Distance(new Vector2(x + 0.5f, y + 0.5f), new Vector2(n / 2f, n / 2f)) / (n / 2f);
                    float a = Mathf.Clamp01(1f - d);
                    px[y * n + x] = new Color(1f, 1f, 1f, a * a);
                }
            glow.SetPixels(px);
            glow.Apply();
            return glow;
        }

        static Texture2D Dot()
        {
            if (dotTex != null) return dotTex;
            int n = 8;
            dotTex = new Texture2D(n, n, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear };
            var px = new Color[n * n];
            for (int y = 0; y < n; y++)
                for (int x = 0; x < n; x++)
                {
                    bool edge = x == 0 || y == 0 || x == n - 1 || y == n - 1;
                    px[y * n + x] = new Color(1f, 1f, 1f, edge ? 0.35f : 1f);
                }
            dotTex.SetPixels(px);
            dotTex.Apply();
            return dotTex;
        }

        static uint Hash(int x, int y, int salt)
        {
            unchecked
            {
                uint h = (uint)(x * 73856093) ^ (uint)(y * 19349663) ^ (uint)(salt * 83492791);
                h ^= h >> 13; h *= 0x5bd1e995; h ^= h >> 15;
                return h;
            }
        }

        static float Rand01(int x, int y, int salt) => (Hash(x, y, salt) & 0xFFFF) / 65535f;

        /// <summary>Ekran pikseli cinsinden kaydeder (Ciz2D). WeatherFx.LateUpdate çağırır.</summary>
        public static void Draw(Ciz2D ciz, float sw, float sh)
        {
            if (!Enabled || GameClock.I == null) return;
            var full = new Rect(0, 0, sw, sh);
            float night = Night01, dusk = Dusk01, dawn = Dawn01;

            // Işık tonu. Gerçek güneş ışığı açıksa (Gorsel3D) binalar zaten renklenip kararıyor: ekran tonu hafif kalır,
            // sadece ışıktan etkilenmeyen 2D zemini akşama ve geceye uydurur.
            bool lit3D = Gorsel3D.Active;
            // Minyatür maket renk derecelendirmesi açıksa (Diorama) ekrana ton bindirilmez: akşam, şafak ve gece tonu ekran
            // efektlerinde. Yarı saydam perde kontrastı ve doygunluğu düşürüp haritayı grileştiriyordu.
            if (!Diorama.RenkAktif)
            {
                ciz.Doldur(full, new Color(1f, 0.48f, 0.18f), dusk * (lit3D ? 0.08f : 0.20f));
                ciz.Doldur(full, new Color(1f, 0.62f, 0.72f), dawn * (lit3D ? 0.05f : 0.13f));
                // 3D ışıkta zemin ve kır kendisi kararır (CityMap.SetNight): ekran tonu sadece hafif bir gece havası katar
                ciz.Doldur(full, new Color(0.02f, 0.035f, 0.11f), night * (lit3D ? 0.16f : 0.56f));
            }

            OzelGunGorunumu.Ciz(ciz, sw, sh, night, dusk);   // u235: özel günlerde ton, ışık dizileri ve havai fişek

            if (night < 0.15f) return;
            var cam = Camera.main;
            if (cam == null || City3D.I == null || CityMap.I == null) return;
            float lights = Mathf.Clamp01((night - 0.15f) / 0.5f);

            // Bir karenin ekrandaki boyu (lamba ve pencere ölçüsü için)
            var center = new Vector3(CityMap.Width / 2f, CityMap.Height / 2f, 0f);
            Vector3 a0 = cam.WorldToScreenPoint(center), a1 = cam.WorldToScreenPoint(center + Vector3.right);
            float tilePx = Mathf.Max(2f, Vector2.Distance(a0, a1));
            var vp = cam.pixelRect;

            // 3D görünümde lambalar ve pencereler modellerin kendisinde yanar (GeceIsiklari): ekrana ayrıca çizilmez
            if (GeceIsiklari.Showing) return;
            DrawStreetLamps(ciz, cam, vp, tilePx, lights);
            DrawWindows(ciz, cam, vp, tilePx, lights);
        }

        static bool OnScreen(Rect vp, Vector3 sp, float margin) =>
            sp.z > 0f && sp.x > vp.xMin - margin && sp.x < vp.xMax + margin && sp.y > vp.yMin - margin && sp.y < vp.yMax + margin;

        /// <summary>
        /// Sokak lambaları. 14.11 testinde gece (04:21) uzaktan bakınca her kavşakta ve yarım blokta 1,5 kare büyüklüğünde
        /// sarı hale vardı: harita sarı lekelerle kaplanıyor, kurye ve dükkan etiketleri zor okunuyordu. Şimdi:
        ///  • Hale ~0,8 kare (en fazla 22 piksel) ve daha soluk; uzaklaştıkça daha da sönükleşir.
        ///  • Ara yol lambaları sadece yakından (kare ≥ 18 piksel) görünür; uzaktan kavşakların ~yarısı yanar.
        /// </summary>
        static void DrawStreetLamps(Ciz2D ciz, Camera cam, Rect vp, float tilePx, float lights)
        {
            var g = Glow();
            float yakin = Mathf.InverseLerp(6f, 22f, tilePx);              // 0 uzak, 1 yakın
            float size = Mathf.Min(tilePx * 0.8f, 22f);
            float haleA = 0.26f * Mathf.Lerp(0.55f, 1f, yakin);
            float seyrek = Mathf.Lerp(0.45f, 1f, Mathf.InverseLerp(8f, 18f, tilePx));   // uzaktan yanan kavşak oranı
            bool araYol = tilePx >= 18f;
            float sh = Screen.height;
            int b = CityMap.Block;
            for (int y = 0; y < CityMap.Height; y += 2)
                for (int x = 0; x < CityMap.Width; x += 2)
                {
                    if (!CityMap.RoadAt(x, y)) continue;
                    bool cross;
                    if (CityMap.Organik)
                    {
                        // Organik şehir: kavşaklarda (3+ yol komşusu) ve yakından bakınca yol boyunca seyrek lamba
                        int k = (CityMap.RoadAt(x + 1, y) ? 1 : 0) + (CityMap.RoadAt(x - 1, y) ? 1 : 0) + (CityMap.RoadAt(x, y + 1) ? 1 : 0) + (CityMap.RoadAt(x, y - 1) ? 1 : 0);
                        cross = k >= 3;
                        if (cross) { if (Rand01(x, y, 19) > seyrek) continue; }
                        else if (!araYol || Rand01(x, y, 23) > 0.35f) continue;
                    }
                    else
                    {
                        cross = x % b == 0 && y % b == 0;
                        // Kavşaklarda (uzaktan bir kısmında), yakından ara yollarda yarım blokta bir lamba
                        if (cross) { if (Rand01(x, y, 19) > seyrek) continue; }
                        else if (!araYol || !((x % b == 2 && y % b == 0) || (y % b == 2 && x % b == 0))) continue;
                    }
                    if (CityMap.WaterAt(x, y)) continue;
                    var sp = cam.WorldToScreenPoint(CityMap.ToWorld(new Vector2(x, y)) + new Vector3(0f, 0f, -0.05f));
                    if (!OnScreen(vp, sp, size)) continue;
                    // Yer yer yanıp sönen, sıcak sarı lambalar
                    float flicker = Rand01(x, y, 7) < 0.04f ? (0.5f + 0.5f * Mathf.Sin(Time.unscaledTime * 9f + x)) : 1f;
                    float s = size * (cross ? 1f : 0.75f);
                    ciz.Renk = new Color(1f, 0.80f, 0.45f, haleA * lights * flicker);
                    ciz.Doku(new Rect(sp.x - s / 2f, sh - sp.y - s / 2f, s, s), g);
                    float c = Mathf.Clamp(tilePx * 0.09f, 1.5f, 4f);
                    ciz.Renk = new Color(1f, 0.95f, 0.80f, 0.75f * lights * flicker);
                    ciz.Doku(new Rect(sp.x - c / 2f, sh - sp.y - c / 2f, c, c), g);
                }
        }

        static void DrawWindows(Ciz2D ciz, Camera cam, Rect vp, float tilePx, float lights)
        {
            var heights = City3D.I.BuildingHeights;
            if (heights == null || heights.Count == 0) return;
            var d = Dot();
            var g = Glow();
            float grow = MapCamera.I != null ? MapCamera.I.Tilt01 : 0f;
            float lit = LitFraction;
            float sh = Screen.height;
            float win = Mathf.Clamp(tilePx * 0.07f, 1.5f, 6f);
            // Gece kararınca her gün farklı binalar yansın diye günün tohumu
            int daySalt = GameClock.I.Day;
            bool detail = tilePx > 14f;

            foreach (var kv in heights)
            {
                var t = kv.Key;
                if (Rand01(t.x, t.y, daySalt) > lit) continue;
                if (!CityMap.I.IsUnlocked(t) && Rand01(t.x, t.y, 3) > 0.5f) continue;   // kilitli bölge daha sönük
                float h = kv.Value * grow;
                var basePos = CityMap.ToWorld(t);
                var top = cam.WorldToScreenPoint(basePos + new Vector3(0f, 0f, -h));
                if (!OnScreen(vp, top, tilePx)) continue;
                var bottom = cam.WorldToScreenPoint(basePos);
                bool warm = Rand01(t.x, t.y, 11) < 0.75f;
                var col = warm ? new Color(1f, 0.83f, 0.45f) : new Color(0.75f, 0.88f, 1f);

                // Hafif hale (uzaktan bakınca bina ışıl ışıl görünsün). Küçük ve soluk: lekeler etiketleri kapatmasın.
                float hs = Mathf.Min(tilePx * 0.55f, 18f);
                ciz.Renk = new Color(col.r, col.g, col.b, 0.10f * lights);
                ciz.Doku(new Rect(top.x - hs / 2f, sh - top.y - hs / 2f, hs, hs), g);
                if (!detail) continue;

                // Pencereler: zeminden çatıya kat kat, cephe boyunca birkaç sütun
                float px = bottom.y - top.y;                         // binanın ekrandaki boyu (piksel)
                int floors = Mathf.Clamp(Mathf.RoundToInt(px / (win * 3.2f)), 1, 8);
                int cols = tilePx > 34f ? 3 : 2;
                for (int f = 0; f < floors; f++)
                {
                    float k = (f + 0.6f) / (floors + 0.4f);
                    float wy = Mathf.Lerp(bottom.y, top.y, k);
                    float wx = Mathf.Lerp(bottom.x, top.x, k);
                    for (int c = 0; c < cols; c++)
                    {
                        if (Rand01(t.x * 7 + c, t.y * 13 + f, daySalt + 5) > 0.55f) continue;
                        float off = (c - (cols - 1) / 2f) * tilePx * 0.2f;
                        ciz.Renk = new Color(col.r, col.g, col.b, 0.9f * lights);
                        ciz.Doku(new Rect(wx + off - win / 2f, sh - wy - win * 0.6f, win, win * 1.2f), d);
                    }
                }
            }
        }
    }
}
