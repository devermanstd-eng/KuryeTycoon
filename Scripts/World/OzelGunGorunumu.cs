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
    ///    ekran yüksekliğine göre büyük patlamalar (zoom'dan bağımsız). Roket ıslığı ve patlama sesleri koddan üretilir (u316).
    ///  • Gece yarısı (u316): son 10 saniye ekranın üstünde altın geri sayım (tik sesiyle); 00:00'da "Mutlu yıllar" bildirimi, kutlama sesi
    ///    ve 12 saniye sık atışlı havai fişek finali. Saniye gerçek zamandır: oyun hızına (gece hızlanması dahil) göre hesaplanır.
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
        static void Sifirla() { Zorla = -1; glow = null; sonDakika = -1f; sonSayi = -1; kutlamaBas = -99f; islikKlip = null; patlamaKlip = null; sayiDoku = null; sayiDokuDenendi = false; }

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
            YeniYil(havai);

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
                GeriSayim(ciz, sw, sh, isik);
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
            float carp = t - kutlamaBas < 12f ? 0.45f : 1f;                 // gece yarısından sonra 12 sn sık atış (final)

            for (int k = 0; k < Slot; k++)
            {
                float donguSure = (3.4f + 0.31f * k) * carp;
                float ph = t + k * 1.37f;
                int dongu = Mathf.FloorToInt(ph / donguSure);
                float u = ph - dongu * donguSure;                           // bu atışın saniyesi
                if (dongu != sonDongu[k]) { sonDongu[k] = dongu; sesDurum[k] = 0; }
                if (u > Yukselme + Omur) continue;                          // atışlar arası sessiz süre
                if (sesDurum[k] < 1 && u < Yukselme) { sesDurum[k] = 1; if (u < 0.35f) RoketSesi(k, dongu); }                       // roket ıslığı
                if (sesDurum[k] < 2 && u >= Yukselme) { sesDurum[k] = 2; if (u - Yukselme < 0.35f) PatlamaSesi(k, dongu); }       // patlama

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

        // ---------------------------------------------------------------- Yılbaşı gecesi: geri sayım, gece yarısı, sesler (u316)

        static float sonDakika = -1f, kutlamaBas = -99f;
        static int sonSayi = -1;
        static readonly int[] sonDongu = new int[12];
        static readonly int[] sesDurum = new int[12];
        static AudioClip islikKlip;
        static AudioClip[] patlamaKlip;

        /// <summary>Gece yarısını (24:00 → 00:00) yakalar: bildirim, kutlama sesi ve 12 saniyelik sık havai fişek (final).</summary>
        static void YeniYil(bool havai)
        {
            var c = GameClock.I;
            float dk = c.TotalMinutes;
            if (sonDakika >= 0f && havai && dk > sonDakika
                && sonDakika % 1440f > 1380f && dk % 1440f < 120f
                && Mathf.FloorToInt(dk / 1440f) == Mathf.FloorToInt(sonDakika / 1440f) + 1)
            {
                kutlamaBas = Time.unscaledTime;
                GameSounds.Play(Sfx.Kutlama);
                if (EventManager.I != null) EventManager.I.Notify(Dil.L("Şehir: Mutlu yıllar! Yeni yıl herkese bol teslimat getirsin."));
            }
            sonDakika = dk;
        }

        // Geri sayım rakamları: Resources/GeriSayim/sayi_01..sayi_10.png (altın pırıltı, yıldız ve konfeti; tek rakam 280x350, "10" 500x350).
        // Resim bulunamazsa aşağıdaki 7 parçalı çizime düşer.
        static Texture2D[] sayiDoku;
        static bool sayiDokuDenendi;

        static Texture2D SayiDoku(int n)
        {
            if (!sayiDokuDenendi)
            {
                sayiDokuDenendi = true;
                var d = new Texture2D[11];
                for (int i = 1; i <= 10; i++) d[i] = Resources.Load<Texture2D>("GeriSayim/sayi_" + i.ToString("00"));
                sayiDoku = d;
            }
            return sayiDoku != null && n >= 1 && n <= 10 ? sayiDoku[n] : null;
        }

        // Yedi parçalı rakam: bit 0..6 = a (üst), b (sağ üst), c (sağ alt), d (alt), e (sol alt), f (sol üst), g (orta)
        static readonly int[] YediParca = { 0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x07, 0x7F, 0x6F };

        static void Rakam(Ciz2D ciz, float x0, float y0, float w, float h, int rakam, Color c, float a)
        {
            int m = YediParca[Mathf.Clamp(rakam, 0, 9)];
            float t = h * 0.13f, orta = y0 + h * 0.5f, dikey = h * 0.5f - t * 1.5f;
            for (int i = 0; i < 7; i++)
            {
                if ((m & (1 << i)) == 0) continue;
                Rect r;
                switch (i)
                {
                    case 0: r = new Rect(x0 + t, y0, w - 2f * t, t); break;                 // a
                    case 1: r = new Rect(x0 + w - t, y0 + t, t, dikey); break;              // b
                    case 2: r = new Rect(x0 + w - t, orta + t * 0.5f, t, dikey); break;     // c
                    case 3: r = new Rect(x0 + t, y0 + h - t, w - 2f * t, t); break;         // d
                    case 4: r = new Rect(x0, orta + t * 0.5f, t, dikey); break;             // e
                    case 5: r = new Rect(x0, y0 + t, t, dikey); break;                      // f
                    default: r = new Rect(x0 + t, orta - t * 0.5f, w - 2f * t, t); break;   // g
                }
                ciz.Doldur(new Rect(r.x - t * 0.5f, r.y - t * 0.5f, r.width + t, r.height + t), c, 0.22f * a);   // parıltı
                ciz.Doldur(r, c, a);
            }
        }

        /// <summary>Gece yarısına son 10 saniye (gerçek saniye; oyun hızına göre hesaplanır): ekranın üstünde büyük altın rakamlar.</summary>
        static void GeriSayim(Ciz2D ciz, float sw, float sh, float isik)
        {
            var c = GameClock.I;
            if (c == null) return;
            if (Zorla >= 0)
            {
                if (Zorla != 2) { sonSayi = -1; return; }
            }
            else
            {
                AyGun(c.TotalMinutes, out int ay, out int gun);
                if (ay != 12 || gun != 31) { sonSayi = -1; return; }
            }
            float kalanDk = 1440f - c.TotalMinutes % 1440f;
            float dkSn = Mathf.Max(0.01f, c.minutesPerSecond * Mathf.Max(0.01f, c.EffectiveSpeed));
            float kalanSn = kalanDk / dkSn;
            if (kalanSn > 10f) { sonSayi = -1; return; }

            int n = Mathf.Clamp(Mathf.CeilToInt(kalanSn), 1, 10);
            if (n != sonSayi) { sonSayi = n; GameSounds.Play(Sfx.Tik); }
            float puls = 1f - Mathf.Clamp01(n - kalanSn);                   // saniyenin başında 1, sonunda 0
            float a = isik * (0.55f + 0.45f * puls);
            float h = sh * 0.17f * (1f + 0.10f * puls), w = h * 0.56f, bosluk = h * 0.18f;
            int basamak = n >= 10 ? 2 : 1;
            float x = sw * 0.5f - (basamak * w + (basamak - 1) * bosluk) * 0.5f, y = sh * 0.12f;
            var altin = new Color(1f, 0.82f, 0.30f);
            Nokta(ciz, Glow(), sw * 0.5f, y + h * 0.5f, h * 2.2f, altin, 0.20f * a);
            var doku = SayiDoku(n);
            if (doku != null)
            {
                // Rakamın kendisi resmin yaklaşık %57'si; resmin merkezi eski rakamın merkezinde dursun, puls resmi büyütüp küçültsün.
                float rh = sh * 0.30f * (1f + 0.10f * puls), rw = rh * doku.width / doku.height;
                ciz.Renk = new Color(1f, 1f, 1f, Mathf.Clamp01(a));
                ciz.Doku(new Rect(sw * 0.5f - rw * 0.5f, y + sh * 0.17f * 0.5f - rh * 0.5f, rw, rh), doku);
                return;
            }
            if (n >= 10) { Rakam(ciz, x, y, w, h, 1, altin, a); Rakam(ciz, x + w + bosluk, y, w, h, 0, altin, a); }
            else Rakam(ciz, x, y, w, h, n, altin, a);
        }

        static void RoketSesi(int k, int dongu)
        {
            SesleriHazirla();
            if (islikKlip != null) GameSounds.PlayKlip(islikKlip, 0.22f, 0.92f + 0.16f * R01(k, dongu, 70));
        }

        static void PatlamaSesi(int k, int dongu)
        {
            SesleriHazirla();
            if (patlamaKlip == null || patlamaKlip[0] == null) return;
            var klip = patlamaKlip[(int)(Hash(k, dongu, 71) % (uint)patlamaKlip.Length)];
            GameSounds.PlayKlip(klip, 0.5f, 0.85f + 0.3f * R01(k, dongu, 72));
        }

        /// <summary>Sesler dosyasız, koddan üretilir (SesSentez.Klip); ilk havai fişekte bir kez.</summary>
        static void SesleriHazirla()
        {
            if (islikKlip != null && patlamaKlip != null && patlamaKlip[0] != null) return;
            if (Application.isBatchMode) return;
            const int Hz = 22050;
            // Roket: yükselen ıslık
            var w = new float[(int)(0.8f * Hz)];
            var rr = new System.Random(7);
            float faz = 0f;
            for (int i = 0; i < w.Length; i++)
            {
                float t = i / (float)Hz, f = t / 0.8f;
                faz += SesSentez.Pi2 * (650f + 1700f * f * f) / Hz;
                float zarf = Mathf.Min(1f, t / 0.05f) * Mathf.Pow(Mathf.Max(0f, 1f - f), 0.6f);
                float gurultu = (float)(rr.NextDouble() * 2.0 - 1.0);
                w[i] = (Mathf.Sin(faz) * 0.7f + gurultu * 0.15f) * zarf * 0.35f;
            }
            islikKlip = SesSentez.Klip("YilbasiRoket", w, Hz);
            patlamaKlip = new AudioClip[3];
            for (int v = 0; v < 3; v++) patlamaKlip[v] = SesSentez.Klip("YilbasiPatlama" + v, PatlamaUret(v, Hz), Hz);
        }

        /// <summary>Patlama: alçalan tok vuruş + kararan gürültü + seyrek çıtırtı. Üç çeşit.</summary>
        static float[] PatlamaUret(int cesit, int hz)
        {
            float sure = 1.7f + 0.2f * cesit;
            var d = new float[(int)(sure * hz)];
            var rr = new System.Random(100 + cesit * 13);
            float faz = 0f, suz = 0f, tik = 0f, kalin = 1f - 0.12f * cesit;
            for (int i = 0; i < d.Length; i++)
            {
                float t = i / (float)hz;
                faz += SesSentez.Pi2 * (42f + 95f * Mathf.Exp(-t * 14f)) / hz;
                float vurus = Mathf.Sin(faz) * Mathf.Exp(-t * 5.2f) * 0.85f * kalin;
                float beyaz = (float)(rr.NextDouble() * 2.0 - 1.0);
                suz += (beyaz - suz) * (0.04f + 0.5f * Mathf.Exp(-t * 9f));
                float patir = suz * Mathf.Exp(-t * 3f) * 1.4f;
                if (t > 0.12f && t < sure - 0.3f && rr.NextDouble() < 0.0025 * (1f - t / sure))
                    tik = (float)(rr.NextDouble() * 0.7 + 0.3) * (rr.Next(2) == 0 ? 1f : -1f);
                float citir = tik * 0.35f;
                tik *= 0.82f;
                float son = Mathf.Clamp01((sure - t) / 0.15f);
                d[i] = Mathf.Clamp((vurus + patir + citir) * 0.7f, -1f, 1f) * son;
            }
            return d;
        }
    }
}
