using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Krem saatin camının ardındaki gökyüzünün hareketi: hangi katman nerede, ne kadar görünür, hangi tonda (katmanlar ve yazılar: SaatKrem.cs).
    ///  • Resimler ışın izlemeli 3B çizimlerdir (Resources/UI/Ikonlar/Krem/Saat; kaynağı Tools/KremSaat~). Burada çizim yoktur.
    ///  • Güneş 06:00'da soldan doğar, 19:36'da sağda batar (DayNight.Sunrise / Sunset); kalan saatlerde ay aynı yayda yürür.
    ///  • Her bulutun gündüz, sabah, akşam ve gece ışığında çizimi vardır; ağırlıkla kaynaşırlar. Hava 1,5 sn'de geçer.
    ///  • Bulutlar soldan sağa süzülür (yakın hızlı, uzak yavaş); camın dışında başa döner.
    /// "sahne" işaretleri arasındaki kod Tools/krem_saat_onizleme.py ile JavaScript'e çevrilip önizlenir: orada yalnız sayı, dizi, for, if ve
    /// buradaki yardımcılar kullanılır (vektör ya da renk işlemi yok).
    /// </summary>
    static class SaatSahnesi
    {
        static Color Hx(int h) => new Color(((h >> 16) & 255) / 255f, ((h >> 8) & 255) / 255f, (h & 255) / 255f, 1f);
        static Color Karis(Color a, Color b, float t) => Color.Lerp(a, b, t);
        internal static bool Farkli(Color a, Color b) =>
            Mathf.Abs(a.r - b.r) + Mathf.Abs(a.g - b.g) + Mathf.Abs(a.b - b.b) > 0.012f;

        // <sahne>
        internal const float M = 104f, GokR = 91f, Ufuk = 104f;   // kadranın merkezi, camın yarıçapı, camın alt kenarı

        // hava sırası WeatherKind ile aynı: güneşli, sıcak, bulutlu, yağmurlu, soğuk, karlı, fırtına
        static readonly float[] ham = { 1f, 0f, 0f, 0f, 0f, 0f, 0f };
        static readonly float[] w = { 1f, 0f, 0f, 0f, 0f, 0f, 0f };

        /// <summary>Gün ışığı katmanlarının saydamlığı, alttan üste (gündüz, sabah, akşam, gece); en alttaki görünen tam örter.</summary>
        internal static readonly float[] isik = { 1f, 0f, 0f, 0f };

        internal static float saat = 12f, zaman = 0f, gece = 0f, alaca = 0f, kapali = 0f;
        internal static float gunX = 0f, gunY = 0f, gunOlcek = 1f, gunOp = 1f, isiltiOp = 0f, isiltiBoy = 1f, ayX = 0f, ayY = 0f, ayOp = 1f;
        internal static float aX = 0f, aOp = 0f, bX = 0f, bOp = 0f, cX = 0f, cOp = 0f, eX = 0f, eOp = 0f, denizX = 0f, tavanY = 0f, yiginY = 0f;
        internal static float yildiz1 = 0f, yildiz2 = 0f;
        internal static float yagX = 0f, yagY = 0f, yagOp = 0f, sagX = 0f, sagY = 0f, sagOp = 0f;
        internal static float kar1X = 0f, kar1Y = 0f, kar2X = 0f, kar2Y = 0f, karOp = 0f;
        internal static float buzOp = 0f, damlaOp = 0f, altinOp = 0f, simsekX = 0f, simsekOp = 0f, parlama = 0f;
        internal static Color gokUst, gokOrta, gokAlt, gunRenk, bulutRenk, denizRenk, tavanRenk, yagisRenk, yiginRenk;

        // gök: saat, üst renk, ufuk rengi
        static readonly float[] gokSaat = { 0f, 4.4f, 5.3f, 6.1f, 7.2f, 9.5f, 13f, 16.2f, 18f, 19.1f, 19.9f, 21f, 24f };
        static readonly int[] gokU = { 0x14143A, 0x1A1948, 0x3E3D7E, 0x6E79BE, 0x5C9FDB, 0x3F92DA, 0x3088D6, 0x4493D6, 0x5D8FCE, 0x6A5BAA, 0x413888, 0x1B1B4C, 0x14143A };
        static readonly int[] gokA = { 0x34336F, 0x46418A, 0xC9799F, 0xFFB394, 0xFFE6C0, 0xCDEBF6, 0xB9E3F8, 0xD8ECEF, 0xFFDA9C, 0xFFA068, 0xE37690, 0x453E88, 0x34336F };

        static float Yumusak(float a, float b, float x) { float t = Mathf.Clamp01((x - a) / (b - a)); return t * t * (3f - 2f * t); }
        static float Kesir(float x) { return x - Mathf.Floor(x); }

        /// <summary>Yayın yüksekliği: doğuş ve batışta alttaki bulut denizinin hizasında, sonra hızla onun arkasına iner.</summary>
        static float Yay(float s) { return s >= 0f ? 80f - 36f * s : 80f - 170f * s; }

        /// <summary>Süzülen bulutun yeri: camın solundan girer, sağından çıkar. yari: bulutun yarı eni.</summary>
        static float Suzul(float bas, float hiz, float yari) { return 8f - yari + Kesir(bas + zaman * hiz / (192f + 2f * yari)) * (192f + 2f * yari); }

        /// <summary>Hava anında bu olsun (ilk açılış, kayıttan yükleme).</summary>
        internal static void HavaKoy(int hava)
        {
            for (int i = 0; i < 7; i++) ham[i] = i == hava ? 1f : 0f;
        }

        static float Topla(float g, float s, float b, float y, float so, float k, float f)
        {
            return w[0] * g + w[1] * s + w[2] * b + w[3] * y + w[4] * so + w[5] * k + w[6] * f;
        }

        /// <summary>dt: geçen gerçek süre (duraklatınca 0). Sahnenin bütün konum, renk ve saydamlıkları.</summary>
        internal static void Hesapla(float yeniSaat, int hava, float dt)
        {
            saat = yeniSaat;
            zaman += dt;
            float toplam = 0f;
            for (int i = 0; i < 7; i++)
            {
                ham[i] = Mathf.MoveTowards(ham[i], i == hava ? 1f : 0f, dt / 1.5f);
                w[i] = Yumusak(0f, 1f, ham[i]);
                toplam += w[i];
            }
            for (int i = 0; i < 7; i++) w[i] = w[i] / Mathf.Max(0.001f, toplam);
            float sicak = w[1], yagmur = w[3], soguk = w[4], kar = w[5], firtina = w[6];

            gece = saat >= 12f ? Yumusak(19.3f, 21f, saat) : 1f - Yumusak(5.0f, 6.2f, saat);
            alaca = Mathf.Max(Mathf.Clamp01(1f - Mathf.Abs(saat - 6.2f) / 1.3f), Mathf.Clamp01(1f - Mathf.Abs(saat - 19f) / 1.4f));
            kapali = Topla(0f, 0f, 0.55f, 0.88f, 0.22f, 0.80f, 1f);

            // ---- şimşek: 6,5 sn'de bir çift parlama, yumuşak (göz yormasın)
            float c1 = Kesir(zaman / 6.5f) * 6.5f;
            float vur = Mathf.Max(Mathf.Clamp01(1f - Mathf.Abs(c1 - 1.5f) / 0.18f), 0.8f * Mathf.Clamp01(1f - Mathf.Abs(c1 - 1.95f) / 0.28f));
            simsekOp = firtina * Mathf.Clamp01(vur * 2.2f);
            parlama = firtina * vur;
            float sira = Mathf.Floor(zaman / 6.5f);
            simsekX = 68f + 36f * (sira - 3f * Mathf.Floor(sira / 3f));

            // ---- gök
            int k = 0;
            while (k < 11 && saat >= gokSaat[k + 1]) k++;
            float t = Mathf.Clamp01((saat - gokSaat[k]) / (gokSaat[k + 1] - gokSaat[k]));
            Color ust = Karis(Hx(gokU[k]), Hx(gokU[k + 1]), t), alt = Karis(Hx(gokA[k]), Hx(gokA[k + 1]), t);
            Color griUst = Karis(Hx(0x7488AC), Hx(0x20214A), gece), griAlt = Karis(Hx(0xC6D0DC), Hx(0x44466F), gece);
            griUst = Karis(griUst, Karis(Hx(0x3B4463), Hx(0x161633), gece), firtina);
            griAlt = Karis(griAlt, Karis(Hx(0x8590AB), Hx(0x32335A), gece), firtina);
            ust = Karis(ust, griUst, kapali * 0.86f);
            alt = Karis(alt, griAlt, kapali * (0.84f - 0.3f * alaca));
            ust = Karis(ust, Hx(0x9CC4E2), soguk * 0.5f * (1f - gece));
            alt = Karis(alt, Hx(0xF1F6FA), soguk * 0.6f * (1f - gece) * (1f - 0.6f * alaca));
            alt = Karis(alt, Karis(Hx(0xFFD48A), Hx(0x8E4A72), gece), sicak * 0.75f);
            gokUst = Karis(ust, Hx(0xB9C4F2), parlama * 0.35f);
            gokAlt = Karis(alt, Hx(0xDDE4FF), parlama * 0.35f);
            gokOrta = Karis(Karis(gokUst, gokAlt, 0.42f), Hx(0xFFF0D2), sicak * 0.3f * (1f - gece));

            // ---- güneş ve ay: aynı yay; yer saati anlatır
            float u = (saat - DayNight.Sunrise) / (DayNight.Sunset - DayNight.Sunrise);
            float a = Mathf.Clamp(u, -0.1f, 1.1f) * Mathf.PI;
            gunX = M - 56f * Mathf.Cos(a);
            gunY = Yay(Mathf.Sin(a));
            float gizli = Mathf.Max(yagmur, Mathf.Max(kar, firtina));
            gunOlcek = 1f + 0.2f * sicak - 0.1f * soguk;
            gunOp = (1f - Yumusak(0.2f, 0.9f, gizli)) * Mathf.Clamp01((u + 0.075f) * 40f) * Mathf.Clamp01((1.075f - u) * 40f);
                        isiltiOp = gunOp * (0.90f + 0.10f * sicak - 0.20f * soguk);
            isiltiBoy = 1.12f + 0.50f * sicak + 0.25f * alaca + 0.03f * Mathf.Sin(zaman * 0.9f);
            gunRenk = Karis(Hx(0xFFF4CF), Hx(0xFFB47A), alaca);
            altinOp = sicak * (0.34f + 0.05f * Mathf.Sin(zaman * 0.8f)) * (1f - 0.75f * gece);
            float tam = 24f / (24f - DayNight.Sunset + DayNight.Sunrise);
            float v = Kesir((saat - DayNight.Sunset) / 24f) * tam;
            if (v > 1.2f) v -= tam;
            float am = Mathf.Clamp(v, -0.1f, 1.1f) * Mathf.PI;
            ayX = M - 56f * Mathf.Cos(am);
            ayY = Yay(Mathf.Sin(am));
            ayOp = (1f - Yumusak(0.2f, 0.9f, gizli)) * Mathf.Clamp01((v + 0.075f) * 40f) * Mathf.Clamp01((1.075f - v) * 40f);

            // ---- gün ışığı: ağırlıktan saydamlığa; alttan üste bindirince toplam tam 1 olur
            float tg = saat >= 12f ? Yumusak(19.4f, 20.8f, saat) : 1f - Yumusak(4.7f, 5.9f, saat);
            float ts = saat < 12f ? (1f - tg) * (1f - Yumusak(6.8f, 8.8f, saat)) : 0f;
            float ta = saat >= 12f ? (1f - tg) * Yumusak(16.8f, 18.7f, saat) : 0f;
            float ort = 1f - 0.94f * Mathf.Max(yagmur, firtina);   // kalın bulutta doğuş ve batışın rengi azalır
            ts *= ort;
            ta *= ort;
            isik[0] = Mathf.Max(0f, 1f - tg - ts - ta);
            isik[1] = ts;
            isik[2] = ta;
            isik[3] = tg;
            float yig = 0f;
            for (int i = 0; i < 4; i++)
            {
                yig += isik[i];
                isik[i] = isik[i] < 0.002f ? 0f : isik[i] / yig;
            }

            // ---- bulutlar: A, B yakın; C, E orta; deniz alttaki uzak küme; tavan yağış getiren tabaka
            aX = Suzul(0.40f, 2.6f, 54f);
            bX = Suzul(0.86f, 2.0f, 41f);
            cX = Suzul(0.70f, 1.3f, 31f);
            eX = Suzul(0.16f, 1.0f, 25f);
            denizX = 104f + 5f * Mathf.Sin(zaman * 0.07f);
            aOp = Topla(0f, 0f, 1f, 1f, 0f, 1f, 1f);
            bOp = Topla(0f, 0f, 1f, 1f, 0f, 1f, 1f);
            cOp = Topla(1f, 0f, 0.95f, 0f, 1f, 0f, 0f);
            eOp = Topla(1f, 0.85f, 0.9f, 0f, 0.8f, 0f, 0f);
            tavanY = Topla(-46f, -46f, -46f, 33f, -46f, 31f, 35f);
            Color bul = Karis(Karis(Karis(Hx(0xFFFFFF), Hx(0x8E99AF), yagmur), Hx(0xE2E9F3), kar), Hx(0x5E6780), firtina);
            bul = Karis(bul, Karis(bul, Hx(0x5A5A8C), 0.55f), alaca * (1f - gece) * Mathf.Max(yagmur, firtina));
            bulutRenk = Karis(Karis(bul, Hx(0xFFFFFF), 0.25f * gece), Hx(0xFFF4E2), 0.6f * sicak);
            denizRenk = Karis(bulutRenk, gokAlt, 0.25f);
            tavanRenk = Karis(bulutRenk, Hx(0x3A4266), 0.16f + 0.10f * firtina);
            yiginY = 126f - 32f * kar;
            yiginRenk = Karis(Karis(Hx(0xF4F8FF), Hx(0xFFD6CC), alaca), Hx(0x7079B0), gece);

            float acik = Mathf.Clamp01((gece - 0.4f) / 0.5f) * (1f - Mathf.Clamp01(kapali * 1.1f));
            yildiz1 = acik * (0.8f + 0.2f * Mathf.Sin(zaman * 1.3f));
            yildiz2 = acik * (0.7f + 0.3f * Mathf.Sin(zaman * 1.9f + 2f));

            // ---- yağış: desen bir karo boyu kayıp başa döner
            float d1 = Kesir(zaman * 1.35f), d2 = Kesir(zaman * 1.9f);
            yagX = -9f * d1; yagY = 40f * d1; yagOp = yagmur;
            sagX = -20f * d2; sagY = 40f * d2; sagOp = firtina;
            kar1X = 4f * Mathf.Sin(zaman * 0.9f); kar1Y = 48f * Kesir(zaman * 0.21f);
            kar2X = 3f * Mathf.Sin(zaman * 0.7f + 2f); kar2Y = 48f * Kesir(zaman * 0.13f);
            karOp = kar;
            yagisRenk = Karis(Hx(0xFFFFFF), Hx(0xA9B6E0), gece);
            damlaOp = Mathf.Max(yagmur, firtina) * 0.95f;
            buzOp = Mathf.Max(soguk, 0.45f * kar) * (1f - 0.25f * gece);
        }

        // ------------------------------------------------------------------ yağış desenleri (dikeyde bir karo boyunda aynı)

        internal static float yX = 0f, yY = 0f, yEn = 0f, yBoy = 0f, yEgim = 0f;
        internal const int DamlaSayisi = 24, KarSayisi = 14;

        /// <summary>Tekrarlanabilir 0–1 sayı.</summary>
        static float Zar(float i) { return Kesir(Mathf.Sin(i * 12.9898f + 4.1f) * 4375.85f); }

        /// <summary>i'nci damlanın yeri (merkezi) ve boyu; s: karo sırası, sert: fırtına.</summary>
        internal static void DamlaYeri(int i, int s, int sert)
        {
            float ex = sert == 1 ? -20f : -9f, boy = (sert == 1 ? 17f : 13f) * (0.75f + 0.5f * Zar(i + 31f));
            yX = i * (250f / DamlaSayisi) + 9f * Zar(i + 11f) + ex * s;
            yY = 40f * s + 40f * Zar(i * 1.3f + 2f) + 20f;
            yEn = (sert == 1 ? 3.0f : 3.6f) * (0.8f + 0.4f * Zar(i + 31f));
            yBoy = boy;
            yEgim = ex / 40f;
        }

        internal static void KarYeri(int i, int s, int yakin)
        {
            yX = i * (216f / KarSayisi) + 14f * Zar(i + 21f + yakin * 40f);
            yY = 48f * s + 48f * Zar(i * 1.7f + 5f + yakin);
            yEn = yakin == 1 ? 3.6f + 7.4f * Zar(i + 31f) * Zar(i + 31f) : 1.9f + 2.4f * Zar(i + 41f);
            yBoy = yEn;
            yEgim = 0f;
        }
        // </sahne>
    }
}
