using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Özel günlerde harita görüntüsü (u235). Oyun dengesine yalnız Noel kar şansı dokunur, gerisi görüntü:
    ///  • Sokak ışık dizileri (led): sokakların üstünde yanıp sönen ampuller, geceleri; renkler günün temasına göre:
    ///    Cadılar Bayramı (24–31 Ekim) turuncu-mor-yeşil, Noel (1–26 Aralık) kırmızı-yeşil-sıcak beyaz, Yılbaşı (27 Aralık – 6 Ocak) altın-gümüş-mavi,
    ///    Şehir Günü (18–20 Ağustos) karışık.
    ///  • Havai fişek ve konfeti: yalnız Yılbaşı gecesi (31 Aralık 21:00 – 1 Ocak 02:00). Ekranın her yerinde,
    ///    ekran yüksekliğine göre büyük patlamalar (zoom'dan bağımsız).
    ///  • Işık tonu: Noel altın, Yılbaşı mor-mavi, Cadılar Bayramı turuncu; yalnız akşam ve gecede, hafif.
    ///  • Kar şansı: 24–26 Aralık ve 1 Ocak'ta hava kış ise karlı hava çekilişi daha olası (WeatherSystem.Ciz).
    /// DayNight.Draw'dan çağrılır (WeatherFx'in Ciz2D.Hava kaydı): arayüzün altında kalır. "Gece ve gündüz" kapalıysa çizilmez.
    /// Ayarlar > Harita > "Özel gün görünümünü dene" (yalnız Editor ve geliştirme sürümü) takvimi atlayıp temayı zorlar.
    /// </summary>
    public static class OzelGunGorunumu
    {
        /// <summary>Deneme: -1 takvime göre, 0 hiçbiri, 1 Noel, 2 Yılbaşı, 3 Şehir Günü, 4 Cadılar Bayramı. Kayda yazılmaz.</summary>
        public static int Zorla = -1;

        public static readonly string[] DeneAdlari = { "Takvime göre", "Kapalı", "Noel", "Yılbaşı gecesi", "Şehir Günü", "Cadılar Bayramı" };
        public static readonly string[] SaatAdlari = { "12:00", "18:30", "22:00", "23:30" };
        static readonly float[] SaatDegerleri = { 12f, 18.5f, 22f, 23.5f };

        enum Tema { Yok, Cadilar, Noel, Yilbasi, SehirGunu }

        const float DiziYuksekligi = 0.45f;       // ampullerin yerden yüksekliği (kare; dünyada yukarı −Z)
        const int EnFazlaAmpul = 2600;            // bir karede en çok çizilen ampul (ağır görünümde kare süresi için)

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Sifirla() { Zorla = -1; glow = null; }

        // ---------------------------------------------------------------- takvim

        /// <summary>Oyun dakikasından ay (1–12) ve ay günü; GameClock.Month / DayOfMonth ile aynı hesap.</summary>
        static void AyGun(float dakika, out int ay, out int gun)
        {
            int yilGunu = (int)(dakika / 1440f) % GameClock.DaysPerYear + 1;
            for (int m = 1; m <= 12; m++)
            {
                int uz = GameClock.MonthLength(m);
                if (yilGunu <= uz) { ay = m; gun = yilGunu; return; }
                yilGunu -= uz;
            }
            ay = 12; gun = yilGunu;
        }

        /// <summary>O dakikada karlı hava çekilişinin ek ihtimali (0 = yok). WeatherSystem.Ciz çağırır.</summary>
        public static float KarOlasiligi(float dakika)
        {
            if (Zorla >= 0) return Zorla == 1 ? 0.55f : 0f;
            if (dakika < 0f) return 0f;
            AyGun(dakika, out int ay, out int gun);
            return (ay == 12 && gun >= 24 && gun <= 26) || (ay == 1 && gun == 1) ? 0.55f : 0f;
        }

        /// <summary>Şu anki tema: tema, led (ışık dizisi) var mı, havai fişek (yalnız Yılbaşı gecesi), ton rengi (tonGuc 0 = ton yok).</summary>
        static void Simdi(out Tema tema, out bool dizi, out bool havai, out Color ton, out float tonGuc)
        {
            tema = Tema.Yok; dizi = false; havai = false; ton = Color.white; tonGuc = 0f;
            var saatYeri = GameClock.I;
            float saat = DayNight.HourF;
            if (Zorla >= 0)
            {
                switch (Zorla)
                {
                    case 1: tema = Tema.Noel; dizi = true; ton = new Color(1.00f, 0.78f, 0.35f); tonGuc = 1f; break;
                    case 2: tema = Tema.Yilbasi; dizi = true; havai = true; ton = new Color(0.45f, 0.35f, 0.95f); tonGuc = 1f; break;
                    case 3: tema = Tema.SehirGunu; dizi = true; break;
                    case 4: tema = Tema.Cadilar; dizi = true; ton = new Color(1.00f, 0.45f, 0.12f); tonGuc = 1f; break;
                }
                return;
            }
            AyGun(saatYeri.TotalMinutes, out int ay, out int gun);
            havai = (ay == 12 && gun == 31 && saat >= 21f) || (ay == 1 && gun == 1 && saat < 2f);
            if (ay == 10 && gun >= 24) tema = Tema.Cadilar;
            else if (ay == 12 && gun <= 26) tema = Tema.Noel;
            else if ((ay == 12 && gun >= 27) || (ay == 1 && gun <= 2)) tema = Tema.Yilbasi;
            else if (ay == 8 && gun >= 18 && gun <= 20) tema = Tema.SehirGunu;
            dizi = tema != Tema.Yok || ay == 12 || (ay == 1 && gun <= 6);
            if (ay == 12 && (gun == 24 || gun == 25)) { ton = new Color(1.00f, 0.78f, 0.35f); tonGuc = 1f; }
            else if ((ay == 12 && gun == 31) || (ay == 1 && gun == 1)) { ton = new Color(0.45f, 0.35f, 0.95f); tonGuc = 1f; }
            else if (ay == 10 && gun == 31) { ton = new Color(1.00f, 0.45f, 0.12f); tonGuc = 1f; }
        }

        // ---------------------------------------------------------------- deneme

        public static void Dene(int tema)
        {
            Zorla = Mathf.Clamp(tema, -1, 4);
            // Noel'de kar çekilişi planlı havaya yetişmez: denemede karı hemen getir
            if (Zorla == 1 && WeatherSystem.I != null) WeatherSystem.I.Restore(WeatherKind.Karli);
            Debug.Log("Kurye Tycoon · özel gün görünümü: " + DeneAdlari[Zorla + 1]);
        }

        /// <summary>Deneme: saati bugünün seçilen saatine (geçmişse yarına) atlar. Gün sonu olayları tetiklenmez.</summary>
        public static void SaatAtla(int sira)
        {
            if (GameClock.I == null) return;
            float simdi = GameClock.I.TotalMinutes;
            float hedef = Mathf.Floor(simdi / 1440f) * 1440f + SaatDegerleri[Mathf.Clamp(sira, 0, SaatDegerleri.Length - 1)] * 60f;
            if (hedef <= simdi) hedef += 1440f;
            GameClock.I.RestoreTime(hedef, GameClock.I.StartDay);
        }

        // ---------------------------------------------------------------- yardımcılar

        static Texture2D glow;

        static Texture2D Glow()
        {
            if (glow != null) return glow;
            const int n = 32;
            var t = new Texture2D(n, n, TextureFormat.RGBA32, false)
            {
                wrapMode = TextureWrapMode.Clamp,
                filterMode = FilterMode.Bilinear,
                hideFlags = HideFlags.HideAndDontSave
            };
            var px = new Color[n * n];
            for (int y = 0; y < n; y++)
                for (int x = 0; x < n; x++)
                {
                    float d = Vector2.Distance(new Vector2(x + 0.5f, y + 0.5f), new Vector2(n / 2f, n / 2f)) / (n / 2f);
                    float a = Mathf.Clamp01(1f - d);
                    px[y * n + x] = new Color(1f, 1f, 1f, a * a);
                }
            t.SetPixels(px);
            t.Apply(false, false);
            glow = t;
            return t;
        }

        static uint Hash(int a, int b, int c)
        {
            unchecked
            {
                uint h = 2166136261u;
                h = (h ^ (uint)a) * 16777619u;
                h = (h ^ (uint)b) * 16777619u;
                h = (h ^ (uint)c) * 16777619u;
                h ^= h >> 15; h *= 2246822519u; h ^= h >> 13;
                return h;
            }
        }

        static float R01(int a, int b, int c) => (Hash(a, b, c) & 0xFFFF) / 65535f;

        static readonly Color[] Palet =
        {
            new Color(1.00f, 0.30f, 0.28f), new Color(1.00f, 0.84f, 0.30f), new Color(0.35f, 0.80f, 1.00f),
            new Color(0.50f, 1.00f, 0.50f), new Color(0.92f, 0.50f, 1.00f), new Color(1.00f, 0.97f, 0.88f)
        };

        static readonly Color[] PalCadilar =
        {
            new Color(1.00f, 0.50f, 0.08f), new Color(0.62f, 0.28f, 0.95f), new Color(0.50f, 1.00f, 0.30f), new Color(1.00f, 0.62f, 0.15f)
        };
        static readonly Color[] PalNoel =
        {
            new Color(1.00f, 0.22f, 0.22f), new Color(0.20f, 0.85f, 0.35f), new Color(1.00f, 0.95f, 0.75f), new Color(1.00f, 0.80f, 0.30f)
        };
        static readonly Color[] PalYilbasi =
        {
            new Color(1.00f, 0.82f, 0.30f), new Color(0.90f, 0.95f, 1.00f), new Color(0.35f, 0.60f, 1.00f), new Color(1.00f, 0.45f, 0.75f)
        };

        /// <summary>Led renkleri günün temasına göre. Tema yokken ışık dizisi yalnız 3–6 Ocak'ta çıkar (Yılbaşı renkleri).</summary>
        static Color[] LedPaleti(Tema tema)
        {
            switch (tema)
            {
                case Tema.Cadilar: return PalCadilar;
                case Tema.Noel: return PalNoel;
                case Tema.SehirGunu: return Palet;
                default: return PalYilbasi;
            }
        }

        static void Nokta(Ciz2D ciz, Texture g, float x, float y, float boy, Color c, float a)
        {
            if (a <= 0.01f) return;
            ciz.Renk = new Color(c.r, c.g, c.b, Mathf.Clamp01(a));
            ciz.Doku(new Rect(x - boy * 0.5f, y - boy * 0.5f, boy, boy), g);
        }

        static bool Ekranda(Rect vp, Vector3 sp, float pay) =>
            sp.z > 0f && sp.x > vp.xMin - pay && sp.x < vp.xMax + pay && sp.y > vp.yMin - pay && sp.y < vp.yMax + pay;

        // ---------------------------------------------------------------- çizim

        /// <summary>DayNight.Draw'dan: ton, ledler, havai fişek. night / dusk: DayNight.Night01 / Dusk01.</summary>
        public static void Ciz(Ciz2D ciz, float sw, float sh, float night, float dusk)
        {
            if (GameClock.I == null) return;
            Simdi(out Tema tema, out bool dizi, out bool havai, out Color ton, out float tonGuc);

            if (tonGuc > 0f)
            {
                float a = Mathf.Max(dusk, night * 0.8f) * 0.12f * tonGuc;
                ciz.Doldur(new Rect(0, 0, sw, sh), ton, a);
            }

            if (tema == Tema.Yok && !dizi && !havai) return;
            var cam = Camera.main;
            if (cam == null || CityMap.I == null) return;

            var merkez = new Vector3(CityMap.Width / 2f, CityMap.Height / 2f, 0f);
            Vector3 a0 = cam.WorldToScreenPoint(merkez), a1 = cam.WorldToScreenPoint(merkez + Vector3.right);
            float tilePx = Mathf.Max(2f, Vector2.Distance(a0, a1));

            if (night < 0.2f) return;
            float isik = Mathf.Clamp01((night - 0.2f) / 0.4f);
            if (dizi) IsikDizileri(ciz, cam, tilePx, isik, LedPaleti(tema));
            if (havai)
            {
                Konfeti(ciz, sw, sh, isik);
                HavaiFisek(ciz, sw, sh, isik);
            }
        }

        // ---------------------------------------------------------------- ışık dizileri

        static void IsikDizileri(Ciz2D ciz, Camera cam, float tilePx, float isik, Color[] pal)
        {
            if (tilePx < 4f) return;                      // uzaktan görünmez, kare süresine de yük olmasın
            var g = Glow();
            var vp = cam.pixelRect;
            float ekranY = Screen.height;
            float zaman = Time.unscaledTime;
            float boy = Mathf.Clamp(tilePx * 0.20f, 3.5f, 10f);
            int sayac = 0, W = CityMap.Width, H = CityMap.Height;
            var yukari = new Vector3(0f, 0f, -DiziYuksekligi);

            for (int y = 0; y < H; y += 2)
                for (int x = 0; x < W; x += 2)
                {
                    if (!CityMap.RoadAt(x, y) || CityMap.WaterAt(x, y)) continue;
                    for (int yon = 0; yon < 2; yon++)
                    {
                        int x2 = x + (yon == 0 ? 2 : 0), y2 = y + (yon == 1 ? 2 : 0);
                        if (x2 >= W || y2 >= H) continue;
                        if (!CityMap.RoadAt(x2, y2) || CityMap.WaterAt(x2, y2)) continue;
                        if (!CityMap.RoadAt((x + x2) / 2, (y + y2) / 2)) continue;
                        if (R01(x, y, 31 + yon) > 0.88f) continue;                      // her sokak donanmaz

                        Vector3 p0 = cam.WorldToScreenPoint(CityMap.ToWorld(new Vector2(x, y)) + yukari);
                        Vector3 p1 = cam.WorldToScreenPoint(CityMap.ToWorld(new Vector2(x2, y2)) + yukari);
                        if (!Ekranda(vp, p0, 40f) && !Ekranda(vp, p1, 40f)) continue;

                        float uz = Vector2.Distance(p0, p1);
                        int n = Mathf.Clamp(Mathf.RoundToInt(uz / (boy * 2.2f)), 2, 12);
                        for (int i = 0; i < n; i++)
                        {
                            if (++sayac > EnFazlaAmpul) return;
                            float t = (i + 0.5f) / n;
                            float px = Mathf.Lerp(p0.x, p1.x, t);
                            float py = Mathf.Lerp(p0.y, p1.y, t);
                            float sark = Mathf.Sin(Mathf.PI * t) * uz * 0.09f;          // iki direk arasında sarkma (ekranda aşağı)
                            float gy = ekranY - py + sark;
                            float faz = R01(x * 7 + i, y * 13 + yon, 41) * 6.28f;
                            float hiz = 1.6f + R01(x, y * 3 + i, 43) * 2.2f;
                            float k = 0.60f + 0.40f * Mathf.Sin(zaman * hiz + faz);
                            var c = pal[Hash(x * 5 + i, y * 11 + yon, 47) % (uint)pal.Length];
                            Nokta(ciz, g, px, gy, boy * 3.2f, c, 0.42f * isik * k);     // hale
                            Nokta(ciz, g, px, gy, boy, c, 0.98f * isik * k);            // ampul
                        }
                    }
                }
        }

        // ---------------------------------------------------------------- havai fişek ve konfeti (ekran uzayında)

        static void Konfeti(Ciz2D ciz, float sw, float sh, float isik)
        {
            float t = Time.unscaledTime;
            var beyaz = Texture2D.whiteTexture;
            const int N = 150;
            for (int i = 0; i < N; i++)
            {
                float hiz = sh * (0.10f + R01(i, 1, 61) * 0.14f);
                float y = (R01(i, 2, 61) * (sh + 40f) + t * hiz) % (sh + 40f) - 20f;
                float x = R01(i, 3, 61) * sw + Mathf.Sin(t * (0.8f + R01(i, 4, 61)) + i) * 18f;
                float ph = t * (4f + R01(i, 5, 61) * 5f) + i;
                float w = (3f + R01(i, 6, 61) * 5f) * Mathf.Abs(Mathf.Cos(ph));
                float h = 4f + R01(i, 7, 61) * 5f;
                var c = Palet[Hash(i, 8, 61) % (uint)Palet.Length];
                ciz.Renk = new Color(c.r, c.g, c.b, 0.9f * isik);
                ciz.Doku(new Rect(x, y, Mathf.Max(w, 1f), h), beyaz);
            }
        }

        static void HavaiFisek(Ciz2D ciz, float sw, float sh, float isik)
        {
            var g = Glow();
            float t = Time.unscaledTime;
            var tamEkran = new Rect(0, 0, sw, sh);
            const int Slot = 12;
            const float Yukselme = 0.85f, Omur = 2.3f;
            float cekirdek = Mathf.Max(3.5f, sh * 0.0085f);

            for (int k = 0; k < Slot; k++)
            {
                float donguSure = 3.4f + 0.31f * k;
                float ph = t + k * 1.37f;
                int dongu = Mathf.FloorToInt(ph / donguSure);
                float u = ph - dongu * donguSure;                           // bu atışın saniyesi
                if (u > Yukselme + Omur) continue;                          // atışlar arası sessiz süre

                float hx = sw * (0.08f + 0.84f * R01(k, dongu, 1));        // patlama yeri: ekranın her yeri, üst yarı ağırlıklı
                float hy = sh * (0.10f + 0.45f * R01(k, dongu, 2));
                float bx = hx + (R01(k, dongu, 3) - 0.5f) * sw * 0.12f;     // fırlatma noktası
                float by = sh * 0.98f;
                Color renk = Palet[Hash(k, dongu, 5) % (uint)Palet.Length];

                if (u < Yukselme)
                {
                    // Roket: hızlı çıkar, arkasında uzun iz
                    float f0 = u / Yukselme;
                    for (int i = 0; i < 9; i++)
                    {
                        float f = Mathf.Max(0f, f0 - i * 0.04f);
                        f = 1f - (1f - f) * (1f - f);
                        float px = Mathf.Lerp(bx, hx, f), py = Mathf.Lerp(by, hy, f);
                        Nokta(ciz, g, px, py, cekirdek * (3.2f - i * 0.28f), new Color(1f, 0.9f, 0.6f), (0.95f - i * 0.10f) * isik);
                    }
                    continue;
                }

                float s = u - Yukselme;                                     // patlamadan beri geçen saniye
                float solma = 1f - s / Omur;
                solma = solma * Mathf.Sqrt(solma);

                if (s < 0.22f)                                              // patlama anı: büyük parlama ve gökyüzü ışıması
                {
                    float f = 1f - s / 0.22f;
                    float yaricap = sh * 0.20f;
                    Nokta(ciz, g, hx, hy, yaricap * 2.2f * f, renk, 0.9f * f * isik);
                    Nokta(ciz, g, hx, hy, yaricap * 0.9f * f, Color.white, 0.95f * f * isik);
                    ciz.Doldur(tamEkran, renk, 0.04f * f * isik);
                }

                float R = sh * (0.13f + 0.08f * R01(k, dongu, 4));
                int tip = dongu % 3;                                        // 0 halka, 1 küre, 2 çift halka
                const int Kivilcim = 44;
                for (int i = 0; i < Kivilcim; i++)
                {
                    float aci = (i + R01(k, dongu, 10 + i) * 0.5f) / Kivilcim * 6.2832f;
                    float hizCarpan = tip == 0 ? 1f : tip == 1 ? 0.5f + 0.5f * R01(k, dongu, 60 + i) : (i % 2 == 0 ? 0.62f : 1f);
                    float r = R * hizCarpan * (1f - Mathf.Exp(-3f * s));    // sürtünmeli açılma
                    float rOnce = R * hizCarpan * (1f - Mathf.Exp(-3f * Mathf.Max(0f, s - 0.07f)));
                    float dusme = sh * 0.05f * s * s;                       // yerçekimi
                    float px = hx + Mathf.Cos(aci) * r;
                    float py = hy + Mathf.Sin(aci) * r * 0.92f + dusme;
                    float qx = hx + Mathf.Cos(aci) * rOnce;
                    float qy = hy + Mathf.Sin(aci) * rOnce * 0.92f + sh * 0.05f * Mathf.Max(0f, s - 0.07f) * Mathf.Max(0f, s - 0.07f);
                    Color c = i % 5 == 0 ? Color.Lerp(renk, Color.white, 0.7f) : renk;
                    float pirilti = s > 0.9f ? 0.65f + 0.35f * Mathf.Sin(t * 40f + i * 3.1f) : 1f;
                    float a = solma * pirilti * isik;
                    Nokta(ciz, g, px, py, cekirdek * 4.4f, c, 0.40f * a);         // hale
                    Nokta(ciz, g, qx, qy, cekirdek * 1.6f, c, 0.55f * a);         // iz
                    Nokta(ciz, g, px, py, cekirdek * 1.9f, Color.Lerp(c, Color.white, 0.5f), 1f * a);   // kıvılcım
                }
            }
        }
    }
}
