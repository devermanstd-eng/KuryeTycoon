using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Krem saatin üst yarısındaki küçük gökyüzü sahnesinin geometrisi ve hareketi (elemanlar ve yazılar: SaatKrem.cs).
    ///  • Güneş 06:00'da soldan doğar, 19:36'da sağda batar (DayNight.Sunrise / Sunset); kalan saatlerde ay aynı yayda yürür.
    ///  • Gök rengi saat tablosundan kesintisiz geçer; hava kapattıkça grileşir. Havanın 7 türünün ağırlığı 1,5 sn'de değişir.
    ///  • Şekiller yalnız doğru, daire yayı ve çokgendir: eğri konturu Painter2D'de sivri uç taşırıyordu.
    ///  • Her katman ayrı elemandır: hareket kaydırma ve saydamlıkla yapılır, şekil yalnız rengi değişince yeniden çizilir.
    /// "cizim" işaretleri arasındaki kod Tools/krem_saat_onizleme.py ile JavaScript'e çevrilip önizlenir: orada yalnız sayı, dizi, for, if ve
    /// buradaki yardımcılar kullanılır (vektör ya da renk işlemi yok).
    /// </summary>
    static class SaatSahnesi
    {
        static Painter2D p;

        static float kayX, kayY;   // katmanın (0,0)'ının elemandaki yeri

        static Vector2 V(float x, float y) => new Vector2(x + kayX, y + kayY);
        static Color Hx(int h) => new Color(((h >> 16) & 255) / 255f, ((h >> 8) & 255) / 255f, (h & 255) / 255f, 1f);
        static Color Karis(Color a, Color b, float t) => Color.Lerp(a, b, t);
        static Color Saydam(Color c, float a) { c.a = a; return c; }
        internal static bool Farkli(Color a, Color b) =>
            Mathf.Abs(a.r - b.r) + Mathf.Abs(a.g - b.g) + Mathf.Abs(a.b - b.b) > 0.012f;

        internal static void Basla(Painter2D painter, float x, float y) { p = painter; kayX = x; kayY = y; }

        // <cizim>
        internal const float M = 104f, GokR = 95f, Ufuk = 104f;   // kadranın merkezi, gökyüzünün yarıçapı, ufuk çizgisi

        // hava sırası WeatherKind ile aynı: güneşli, sıcak, bulutlu, yağmurlu, soğuk, karlı, fırtına
        static readonly float[] ham = { 1f, 0f, 0f, 0f, 0f, 0f, 0f };
        static readonly float[] w = { 1f, 0f, 0f, 0f, 0f, 0f, 0f };

        internal static float saat = 12f, zaman = 0f, gece = 0f, alaca = 0f, kapali = 0f;
        internal static float gunX = 0f, gunY = 0f, gunOlcek = 1f, isinDon = 0f, ayX = 0f, ayY = 0f, ayOlcek = 1f;
        internal static float aX = 0f, aY = 0f, bX = 0f, bY = 0f, cX = 0f, cY = 0f, tavanY = 0f;
        internal static float yildiz1 = 0f, yildiz2 = 0f, pencere1 = 0f, pencere2 = 0f, catiKar = 0f;
        internal static float yagX = 0f, yagY = 0f, yagOp = 0f, sagX = 0f, sagY = 0f, sagOp = 0f;
        internal static float kar1X = 0f, kar1Y = 0f, kar2X = 0f, kar2Y = 0f, karOp = 0f;
        internal static float ruzgarX = 0f, ruzgarOp = 0f, buzY = 0f, buzOp = 0f, titremeY = 0f, titremeOp = 0f;
        internal static float simsekX = 0f, simsekOp = 0f, parlama = 0f;
        internal static Color gokUst, gokOrta, gokAlt, gunRenk, bulutOn, bulutGolge, uzakRenk, sehirTon;
        internal static float sehirKaranlik = 0f, sehirGri = 0f;

        // gök: saat, üst renk, ufuk rengi
        static readonly float[] gokSaat = { 0f, 4.4f, 5.3f, 6.1f, 7.2f, 9.5f, 13f, 16.2f, 18f, 19.1f, 19.9f, 21f, 24f };
        static readonly int[] gokU = { 0x1D1C4A, 0x232257, 0x47458F, 0x7C86CC, 0x74B4E8, 0x55A9E8, 0x429FE6, 0x57A9E4, 0x6FA0DA, 0x7C6CB8, 0x4F4594, 0x25245C, 0x1D1C4A };
        static readonly int[] gokA = { 0x39387C, 0x4A4590, 0xC9799F, 0xFFAE8E, 0xFFE3B8, 0xCBEAF6, 0xB2E0F8, 0xD5EBF0, 0xFFD795, 0xFF9A62, 0xE37690, 0x4B4390, 0x39387C };

        static float Yumusak(float a, float b, float x) { float t = Mathf.Clamp01((x - a) / (b - a)); return t * t * (3f - 2f * t); }
        static float Kesir(float x) { return x - Mathf.Floor(x); }

        /// <summary>Yayın yüksekliği: doğuş ve batışta çatıların hizasında, sonra hızla ufkun altına iner.</summary>
        static float Yay(float s) { return s >= 0f ? 79f - 45f * s : 79f - 190f * s; }

        static float ortX = 100f, yanX = 54f;
        static bool yerles = true;

        /// <summary>Hava ve bulutlar anında yerinde olsun (ilk açılış, kayıttan yükleme).</summary>
        internal static void HavaKoy(int hava)
        {
            for (int i = 0; i < 7; i++) ham[i] = i == hava ? 1f : 0f;
            yerles = true;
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
            float sicak = w[1], bulut = w[2], yagmur = w[3], soguk = w[4], kar = w[5], firtina = w[6];

            gece = saat >= 12f ? Yumusak(19.3f, 21f, saat) : 1f - Yumusak(5.25f, 6.8f, saat);
            alaca = Mathf.Max(Mathf.Clamp01(1f - Mathf.Abs(saat - 6.1f) / 1.2f), Mathf.Clamp01(1f - Mathf.Abs(saat - 19f) / 1.4f));
            kapali = Topla(0f, 0f, 0.55f, 0.88f, 0.25f, 0.78f, 1f);

            // ---- gök
            int k = 0;
            while (k < 11 && saat >= gokSaat[k + 1]) k++;
            float t = Mathf.Clamp01((saat - gokSaat[k]) / (gokSaat[k + 1] - gokSaat[k]));
            Color ust = Karis(Hx(gokU[k]), Hx(gokU[k + 1]), t), alt = Karis(Hx(gokA[k]), Hx(gokA[k + 1]), t);
            Color griUst = Karis(Hx(0x7F8FAE), Hx(0x2A2B52), gece), griAlt = Karis(Hx(0xC4CEDB), Hx(0x4B4D7A), gece);
            griUst = Karis(griUst, Karis(Hx(0x47506F), Hx(0x1D1D3C), gece), firtina);
            griAlt = Karis(griAlt, Karis(Hx(0x8E99B3), Hx(0x3A3B66), gece), firtina);
            ust = Karis(ust, griUst, kapali * 0.86f);
            alt = Karis(alt, griAlt, kapali * (0.84f - 0.3f * alaca));
            ust = Karis(ust, Hx(0xA9CDE6), soguk * 0.5f * (1f - gece));
            alt = Karis(alt, Hx(0xF1F6FA), soguk * 0.6f * (1f - gece) * (1f - 0.6f * alaca));
            ust = Karis(ust, Hx(0x4FA6DC), sicak * 0.3f * (1f - gece));
            alt = Karis(alt, Karis(Hx(0xFFC978), Hx(0x8E4A72), gece), sicak * 0.72f);
            gokUst = ust;
            gokAlt = alt;
            gokOrta = Karis(Karis(ust, alt, 0.42f), Hx(0xFFEBC8), sicak * 0.3f * (1f - gece));

            // ---- güneş ve ay: aynı yay; yer saati anlatır
            float u = (saat - DayNight.Sunrise) / (DayNight.Sunset - DayNight.Sunrise);
            float a = Mathf.Clamp(u, -0.1f, 1.1f) * Mathf.PI;
            gunX = M - 70f * Mathf.Cos(a);
            gunY = Yay(Mathf.Sin(a));
            float gizli = Mathf.Max(yagmur, Mathf.Max(kar, firtina));
            gunOlcek = (1f + 0.2f * sicak - 0.12f * soguk) * (1f - gizli);
            isinDon = Kesir(zaman / 60f) * 360f;
            gunRenk = Karis(Karis(Hx(0xFFC93C), Hx(0xFF8F4D), alaca), Hx(0xFFE9A8), soguk * 0.6f);
            float v = Kesir((saat - DayNight.Sunset) / 24f) * 24f / (24f - DayNight.Sunset + DayNight.Sunrise);
            float am = Mathf.Clamp(v > 1.2f ? v - 24f / (24f - DayNight.Sunset + DayNight.Sunrise) : v, -0.1f, 1.1f) * Mathf.PI;
            ayX = M - 70f * Mathf.Cos(am);
            ayY = Yay(Mathf.Sin(am));
            ayOlcek = 1f - gizli;

            // ---- bulutlar: ağırlıklı konum; olmayan hava ekranın dışında bekler, geçişte kayarak gelir
            bool gunduz = u > 0f && u < 1f;
            float cisimX = gunduz ? gunX : ayX, cisimY = gunduz ? gunY : ayY;   // bulutluda büyük bulut güneşi (ayı) yarım örter
            float hedefX = Mathf.Clamp(cisimX + 17f, 62f, 136f), hedefYan = hedefX > 99f ? 54f : 152f;
            ortX = yerles ? hedefX : Mathf.MoveTowards(ortX, hedefX, dt * 20f);   // güneşten aya geçerken sıçramaz, süzülür
            yanX = yerles ? hedefYan : Mathf.MoveTowards(yanX, hedefYan, dt * 20f);
            yerles = false;
            float ortY = Mathf.Clamp(cisimY + 15f, 48f, 62f);
            float s1 = Mathf.Sin(zaman * 0.35f), s2 = Mathf.Sin(zaman * 0.27f + 1.7f), s3 = Mathf.Sin(zaman * 0.22f + 3.1f);
            aX = Topla(-60f, -60f, ortX, 76f, -60f, 78f, 72f) + 2.6f * s1;
            aY = Topla(48f, 48f, ortY, 47f, 48f, 47f, 48f);
            bX = Topla(270f, 270f, yanX, 138f, 270f, 137f, 141f) + 3f * s2;
            bY = Topla(44f, 44f, 60f, 45f, 44f, 46f, 45f);
            cX = Topla(150f, 270f, 270f, 270f, 58f, 270f, 22f) + 4.5f * s3;
            cY = Topla(63f, 60f, 60f, 60f, 60f, 60f, 68f);
            tavanY = Topla(-46f, -46f, -46f, 0f, -46f, -4f, 3f);
            Color on = Karis(Karis(Karis(Hx(0xFFFFFF), Hx(0xCBD4E2), yagmur), Hx(0xE9EEF5), kar), Hx(0x7E88A6), firtina);
            Color go = Karis(Karis(Karis(Hx(0xCADAEE), Hx(0x9AA8C3), yagmur), Hx(0xB9C6DA), kar), Hx(0x58617F), firtina);
            on = Karis(Karis(on, Hx(0xF3F3F8), bulut * 0.5f), Hx(0xFFDCC4), alaca * 0.6f * (1f - gece) * (1f - 0.7f * kapali));
            go = Karis(go, Hx(0xE9A3A4), alaca * 0.6f * (1f - gece) * (1f - 0.7f * kapali));
            bulutOn = Karis(on, Hx(0x7279AC), gece * 0.72f);
            bulutGolge = Karis(go, Hx(0x4A4F86), gece * 0.78f);

            // ---- yıldız, şehir
            float acik = Mathf.Clamp01((gece - 0.4f) / 0.5f) * (1f - Mathf.Clamp01(kapali * 1.1f));
            yildiz1 = acik * (0.8f + 0.2f * Mathf.Sin(zaman * 1.3f));
            yildiz2 = acik * (0.7f + 0.3f * Mathf.Sin(zaman * 1.9f + 2f));
            sehirKaranlik = gece * 0.8f;
            sehirGri = kapali * 0.3f;
            uzakRenk = Karis(Karis(alt, Hx(0x6E84B8), 0.5f), Hx(0x34326E), gece * 0.85f);
            sehirTon = Karis(Hx(0xFFFFFF), Hx(0xFFB48A), alaca * (1f - gece) * 0.45f);
            pencere1 = Mathf.Max(gece, Mathf.Max(0.85f * firtina, 0.5f * yagmur));
            pencere2 = gece * (saat >= 12f ? 1f : Mathf.Clamp01(1f - saat / 2.5f) + Yumusak(4.6f, 5.4f, saat));   // gece yarısından sonra çoğu söner
            catiKar = Mathf.Max(kar, 0.75f * soguk);

            // ---- yağış: desen bir karo boyu kayıp başa döner
            float d1 = Kesir(zaman * 1.15f), d2 = Kesir(zaman * 1.75f);
            yagX = -9f * d1; yagY = 40f * d1; yagOp = yagmur;
            sagX = -20f * d2; sagY = 40f * d2; sagOp = firtina;
            kar1X = 4f * Mathf.Sin(zaman * 0.9f); kar1Y = 48f * Kesir(zaman * 0.21f);
            kar2X = 3f * Mathf.Sin(zaman * 0.7f + 2f); kar2Y = 48f * Kesir(zaman * 0.13f);
            karOp = kar;

            // ---- rüzgâr (soğuk, fırtına), buz tanesi, sıcak titremesi
            float r1 = Kesir(zaman * 0.24f);
            ruzgarX = -130f + 330f * r1;
            ruzgarOp = Mathf.Max(soguk, 0.8f * firtina) * Mathf.Clamp01(4f * r1) * Mathf.Clamp01(4f * (1f - r1));
            buzY = 2.5f * Mathf.Sin(zaman * 0.8f);
            buzOp = soguk * (0.75f + 0.25f * Mathf.Sin(zaman * 1.6f));
            float h1 = Kesir(zaman * 0.22f);
            titremeY = -11f * h1;
            titremeOp = sicak * 0.75f * Mathf.Clamp01(4f * h1) * Mathf.Clamp01(2f * (1f - h1));

            // ---- şimşek: 6,5 sn'de bir çift parlama, yumuşak (göz yormasın)
            float c1 = Kesir(zaman / 6.5f) * 6.5f;
            float vur = Mathf.Max(Mathf.Clamp01(1f - Mathf.Abs(c1 - 1.5f) / 0.16f), 0.8f * Mathf.Clamp01(1f - Mathf.Abs(c1 - 1.95f) / 0.26f));
            simsekOp = firtina * Mathf.Clamp01(vur * 2.2f);
            parlama = firtina * vur * 0.2f;
            float sira = Mathf.Floor(zaman / 6.5f);
            simsekX = 74f + 35f * (sira - 3f * Mathf.Floor(sira / 3f));
        }

        // ------------------------------------------------------------------ şekil yardımcıları

        static void Daire(float x, float y, float r, Color c) { p.fillColor = c; p.BeginPath(); p.Arc(V(x, y), r, 0f, 360f); p.Fill(); }

        static void Kutu(float x, float y, float en, float boy, Color c)
        {
            p.fillColor = c;
            p.BeginPath(); p.MoveTo(V(x, y)); p.LineTo(V(x + en, y)); p.LineTo(V(x + en, y + boy)); p.LineTo(V(x, y + boy)); p.ClosePath(); p.Fill();
        }

        static void Ucgen(float x0, float y0, float x1, float y1, float x2, float y2, Color c)
        {
            p.fillColor = c;
            p.BeginPath(); p.MoveTo(V(x0, y0)); p.LineTo(V(x1, y1)); p.LineTo(V(x2, y2)); p.ClosePath(); p.Fill();
        }

        static void Cizgi(float x0, float y0, float x1, float y1, float kalin, Color c)
        {
            p.strokeColor = c; p.lineWidth = kalin; p.lineCap = LineCap.Round;
            p.BeginPath(); p.MoveTo(V(x0, y0)); p.LineTo(V(x1, y1)); p.Stroke();
        }

        /// <summary>Tekrarlanabilir 0–1 sayı (yıldız, pencere, damla yerleri).</summary>
        static float Zar(float i) { return Kesir(Mathf.Sin(i * 12.9898f + 4.1f) * 4375.85f); }

        // ------------------------------------------------------------------ katmanlar (kendi (0,0)'ına göre çizilen: güneş, ay, bulutlar, şimşek)

        internal static void YildizCiz(int grup)
        {
            for (int i = grup; i < 34; i += 2)
            {
                float a = (0.06f + 0.88f * Zar(i)) * Mathf.PI, r = 34f + 56f * Zar(i + 50f);
                Daire(M - r * Mathf.Cos(a), M - r * Mathf.Sin(a), 0.7f + 0.75f * Zar(i + 90f), Hx(0xFFF6D8));
            }
            // iri dört köşeli yıldızlar
            for (int i = grup; i < 6; i += 2)
            {
                float a = (0.16f + 0.136f * i) * Mathf.PI, r = 62f + 20f * Zar(i + 7f), b = 3.4f + 1.4f * Zar(i + 3f);
                float x = M - r * Mathf.Cos(a), y = M - r * Mathf.Sin(a);
                Ucgen(x - b, y, x, y - b * 0.26f, x, y + b * 0.26f, Hx(0xFFF1C2));
                Ucgen(x + b, y, x, y + b * 0.26f, x, y - b * 0.26f, Hx(0xFFF1C2));
                Ucgen(x, y - b, x + b * 0.26f, y, x - b * 0.26f, y, Hx(0xFFF1C2));
                Ucgen(x, y + b, x - b * 0.26f, y, x + b * 0.26f, y, Hx(0xFFF1C2));
            }
        }

        /// <summary>Güneşin arkasındaki ışıma ve ışınlar (döner).</summary>
        internal static void IsinCiz()
        {
            Daire(0f, 0f, 38f, Saydam(gunRenk, 0.13f));
            Daire(0f, 0f, 28f, Saydam(gunRenk, 0.2f));
            for (int i = 0; i < 10; i++)
            {
                float a = i * Mathf.PI / 5f, b = 0.15f, uc = i % 2 == 0 ? 23.5f : 20.5f;
                float c = Mathf.Cos(a), s = Mathf.Sin(a);
                Ucgen(uc * c, uc * s, 14f * Mathf.Cos(a + b), 14f * Mathf.Sin(a + b), 14f * Mathf.Cos(a - b), 14f * Mathf.Sin(a - b), gunRenk);
            }
        }

        internal static void GunesCiz()
        {
            Daire(0f, 0f, 13.6f, Hx(0x2B1D3A));
            Daire(0f, 0f, 11.2f, Karis(gunRenk, Hx(0xE8762C), 0.42f));
            Daire(-1.1f, -1.1f, 9.6f, gunRenk);
            Daire(-3.6f, -3.8f, 3f, Karis(gunRenk, Hx(0xFFFFFF), 0.55f));
        }

        internal static void AyCiz()
        {
            Daire(0f, 0f, 27f, Saydam(Hx(0xDDE2FF), 0.1f));
            Daire(0f, 0f, 20f, Saydam(Hx(0xDDE2FF), 0.14f));
            Daire(0f, 0f, 13.6f, Hx(0x2B1D3A));
            Daire(0f, 0f, 11.2f, Hx(0xB9BFE3));
            Daire(-1.2f, -1.2f, 9.5f, Hx(0xF4F1E4));
            Daire(2.6f, -3f, 2.5f, Hx(0xD5D5E4));
            Daire(-4f, 1.6f, 1.9f, Hx(0xD5D5E4));
            Daire(1.6f, 3.9f, 1.5f, Hx(0xD5D5E4));
        }

        // bulut: x, y, yarıçap; taban y = 11
        static readonly float[] buyukBulut = { -24f, 2f, 9f, -10f, -7f, 13f, 9f, -10f, 15f, 24f, 0f, 11f };
        static readonly float[] ortaBulut = { -17f, 3f, 8f, -4f, -5f, 12f, 11f, -2f, 10f, 20f, 4f, 7f };
        static readonly float[] kucukBulut = { -11f, 4f, 6f, -2f, -1f, 9f, 9f, 3f, 7f };

        internal static void BulutCiz(int tur)
        {
            float[] d = tur == 0 ? buyukBulut : tur == 1 ? ortaBulut : kucukBulut;
            float x0 = d[0], x1 = d[d.Length - 3], taban = tur == 2 ? 10f : 11f;
            Color cizgi = Karis(Hx(0x2B1D3A), Hx(0x17122E), gece);
            // kontur, gölge tonu, ışık alan üst; üst daireler gölgenin içinde kalır, altta hacim veren koyu pay bırakır
            for (int kat = 0; kat < 2; kat++)
            {
                float e = kat == 0 ? 2.5f : 0f;
                Color c = kat == 0 ? cizgi : bulutGolge;
                for (int i = 0; i < d.Length; i += 3) Daire(d[i], d[i + 1], d[i + 2] + e, c);
                Kutu(x0, 0f, x1 - x0, taban + e, c);
                // iki uç: tabanla dairenin arası dolsun
                Daire(x0, taban - 5f, 5f + e, c); Daire(x1, taban - 5f, 5f + e, c);
            }
            for (int i = 0; i < d.Length; i += 3) Daire(d[i] - 0.9f, d[i + 1] - 1.5f, d[i + 2] - 2f, bulutOn);
            float ust = tur == 2 ? -1f : -5f;
            Kutu(x0 + 1f, ust, x1 - x0 - 3f, 5f - ust, bulutOn);
        }

        static readonly float[] tavan = { 24f, 40f, 16f, 46f, 24f, 18f, 72f, 14f, 20f, 100f, 11f, 21f, 128f, 13f, 20f, 156f, 21f, 19f, 183f, 38f, 17f };

        /// <summary>Yağış getiren havada tepeyi kaplayan bulut tabakası.</summary>
        internal static void TavanCiz()
        {
            Color c = Karis(bulutGolge, gokUst, 0.3f), a = Karis(bulutGolge, bulutOn, 0.3f);
            for (int i = 0; i < tavan.Length; i += 3) Daire(tavan[i], tavan[i + 1], tavan[i + 2], c);
            for (int i = 0; i < tavan.Length; i += 3) Daire(tavan[i], tavan[i + 1] - 5f, tavan[i + 2] - 3f, a);
        }

        // ------------------------------------------------------------------ şehir

        // uzak kat: x, en, boy
        static readonly float[] uzak = { 8f, 17f, 21f, 29f, 13f, 33f, 45f, 18f, 27f, 68f, 12f, 40f, 98f, 15f, 36f, 117f, 13f, 45f, 134f, 19f, 30f, 157f, 13f, 38f, 173f, 20f, 24f };
        // yakın kat: x, en, boy, çatı (0 düz, 1 beşik, 2 mansart, 3 kule), duvar rengi
        static readonly float[] yakin =
        {
            4f, 24f, 13f, 0f, 1f, 28f, 21f, 17f, 1f, 0f, 49f, 25f, 21f, 2f, 2f, 74f, 14f, 31f, 3f, 0f, 88f, 26f, 16f, 1f, 1f,
            114f, 24f, 24f, 0f, 2f, 138f, 23f, 17f, 2f, 0f, 161f, 21f, 20f, 1f, 1f, 182f, 22f, 12f, 0f, 2f
        };
        static readonly int[] duvar = { 0xF6E7C6, 0xE79A74, 0xA8BEDA }, cati = { 0xC65B49, 0x5F6A9C, 0x6A4E72 };

        static Color SehirRengi(int h)
        {
            Color c = Karis(Hx(h), sehirTon, 0.22f);
            return Karis(Karis(c, Hx(0x8B93A8), sehirGri), Hx(0x2C295C), sehirKaranlik);
        }

        internal static void UzakCiz()
        {
            for (int i = 0; i < uzak.Length; i += 3)
            {
                float x = uzak[i], en = uzak[i + 1], y = Ufuk - uzak[i + 2];
                Kutu(x, y, en, uzak[i + 2] + 4f, uzakRenk);
                if (i % 2 == 0) Kutu(x + 3f, y - 3f, en - 6f, 3.5f, uzakRenk);
                else Kutu(x + en * 0.5f - 0.7f, y - 7f, 1.4f, 8f, uzakRenk);
            }
        }

        internal static void SehirCiz()
        {
            Color cizgi = Karis(Hx(0x2B1D3A), Hx(0x17122E), gece);
            for (int i = 0; i < yakin.Length; i += 5)
            {
                float x = yakin[i], en = yakin[i + 1], boy = yakin[i + 2], tur = yakin[i + 3], y = Ufuk - boy, sag = x + en, o = x + en * 0.5f;
                int renk = Mathf.RoundToInt(yakin[i + 4]);
                Color d = SehirRengi(duvar[renk]), g = Karis(d, Hx(0x2B1D3A), 0.2f), ct = SehirRengi(cati[renk]);
                const float K = 1.9f;   // kontur
                if (tur == 1f)
                {
                    Kutu(sag - 8f, y - 8.5f, 5.6f, 8f, cizgi); Kutu(sag - 6.6f, y - 7f, 2.8f, 7f, g);   // baca
                    Ucgen(x - 3.4f, y + 1.8f, o, y - 10.6f, sag + 3.4f, y + 1.8f, cizgi);
                }
                else if (tur == 2f) { Kutu(x + 1.4f, y - 8f, en - 2.8f, 9f, cizgi); }
                else if (tur == 3f)
                {
                    Ucgen(x - 1.6f, y + 1.6f, o, y - 15f, sag + 1.6f, y + 1.6f, cizgi);
                    Kutu(o - 0.8f, y - 18f, 1.6f, 6f, cizgi);
                }
                else Kutu(x - 1.6f, y - 3.4f, en + 3.2f, 4.6f, cizgi);
                Kutu(x - K * 0.5f, y - K * 0.5f, en + K, boy + 6f, cizgi);
                Kutu(x + K * 0.5f, y + K * 0.5f, en - K, boy + 4f, d);
                Kutu(sag - 5.4f, y + K * 0.5f, 5.4f - K * 0.5f, boy + 4f, g);   // tek gölge tonu: sağ yüz
                if (tur == 1f) { Ucgen(x - 0.2f, y + 0.4f, o, y - 8.2f, sag + 0.2f, y + 0.4f, ct); }
                else if (tur == 2f) { Kutu(x + 2.9f, y - 6.5f, en - 5.8f, 6f, ct); Kutu(o - 2.4f, y - 5f, 4.8f, 4.4f, d); }
                else if (tur == 3f)
                {
                    Ucgen(x + 1.4f, y, o, y - 11.4f, sag - 1.4f, y, ct);
                    Daire(o, y + 7.5f, 4.6f, cizgi); Daire(o, y + 7.5f, 3.3f, Karis(Hx(0xFFF8E6), Hx(0xFFD66B), gece));
                    Cizgi(o, y + 7.5f, o, y + 5.4f, 0.9f, cizgi); Cizgi(o, y + 7.5f, o + 1.6f, y + 7.5f, 0.9f, cizgi);
                }
                else Kutu(x - 0.3f, y - 2.1f, en + 0.6f, 2f, ct);
                PencereCiz(i, 0);
            }
        }

        /// <summary>Bir binanın pencereleri. grup 0: sönük camların hepsi; 1 ve 2: geceleri yanan iki küme (ayrı katman).</summary>
        static void PencereCiz(int i, int grup)
        {
            float x = yakin[i], en = yakin[i + 1], y = Ufuk - yakin[i + 2];
            float ust = yakin[i + 3] == 3f ? 15.5f : 4.5f;
            int n = Mathf.FloorToInt((en - 5f) / 5.4f);
            float bas = x + (en - 4.4f - (n * 5.4f - 2.6f)) * 0.5f + 0.4f;
            for (int s = 0; y + ust + s * 6.2f + 4f < Ufuk - 1f; s++)
                for (int k = 0; k < n; k++)
                {
                    float z = Zar(i * 7f + s * 3.1f + k * 1.7f);
                    if (grup == 1 && z > 0.34f || grup == 2 && (z <= 0.34f || z > 0.7f)) continue;
                    Kutu(bas + k * 5.4f, y + ust + s * 6.2f, 2.8f, 3.6f, grup == 0 ? Karis(SehirRengi(0x55628F), Hx(0x1D1A44), gece * 0.5f) : Hx(0xFFD25E));
                }
        }

        internal static void IsiklarCiz(int grup) { for (int i = 0; i < yakin.Length; i += 5) PencereCiz(i, grup); }

        /// <summary>Çatılardaki kar (karlı) ya da kırağı (soğuk: aynı katman, saydam).</summary>
        internal static void CatiKarCiz()
        {
            Color c = Karis(Hx(0xFFFFFF), Hx(0xAEB6DE), gece * 0.7f);
            for (int i = 0; i < yakin.Length; i += 5)
            {
                float x = yakin[i], en = yakin[i + 1], y = Ufuk - yakin[i + 2], tur = yakin[i + 3], sag = x + en, o = x + en * 0.5f;
                if (tur == 1f) { Cizgi(x + 0.6f, y - 1.2f, o, y - 8.6f, 2.8f, c); Cizgi(o, y - 8.6f, sag - 0.6f, y - 1.2f, 2.8f, c); }
                else if (tur == 2f) Cizgi(x + 3.4f, y - 7f, sag - 3.4f, y - 7f, 3.2f, c);
                else if (tur == 3f) { Cizgi(o - 3f, y - 6.6f, o, y - 12f, 2.4f, c); Cizgi(o, y - 12f, o + 3f, y - 6.6f, 2.4f, c); }
                else Cizgi(x + 0.8f, y - 3f, sag - 0.8f, y - 3f, 3.2f, c);
            }
        }

        // ------------------------------------------------------------------ yağış, rüzgâr, sıcak, şimşek

        /// <summary>Damla deseni; dikeyde 40 birimde bir aynı (kayma başa dönünce iz kalmaz). sert: fırtına.</summary>
        internal static void YagmurCiz(int sert)
        {
            float ex = sert == 1 ? -20f : -9f, boy = sert == 1 ? 0.27f : 0.2f;
            int n = sert == 1 ? 23 : 25;
            for (int s = -2; s < 3; s++)
                for (int i = 0; i < n; i++)
                {
                    float x = i * (250f / n) + 9f * Zar(i + 11f) + ex * s, y = 40f * s + 40f * Zar(i * 1.3f + 2f) + 20f;
                    Cizgi(x, y, x + ex * boy, y + 40f * boy, sert == 1 ? 1.9f : 2.1f, Karis(Hx(0x3F7FC4), Hx(0xCFE4FF), i % 3 == 0 ? 0.75f : 0.25f + 0.3f * gece));
                }
        }

        internal static void KarCiz(int yakinKat)
        {
            int n = yakinKat == 1 ? 9 : 13;
            for (int s = -1; s < 3; s++)
                for (int i = 0; i < n; i++)
                {
                    float x = i * (216f / n) + 14f * Zar(i + 21f), y = 48f * s + 48f * Zar(i * 1.7f + 5f + yakinKat), r = yakinKat == 1 ? 1.9f + 0.9f * Zar(i + 31f) : 1.1f + 0.4f * Zar(i + 41f);
                    if (yakinKat == 1) Daire(x, y + 0.5f, r + 0.6f, Saydam(Hx(0x5E6C98), 0.55f));
                    Daire(x, y, r, Hx(0xFFFFFF));
                }
        }

        /// <summary>Esen rüzgâr: uçları yuvarlak üç uzun çizgi.</summary>
        internal static void RuzgarCiz()
        {
            Color c = Karis(Hx(0xFFFFFF), Hx(0xBFC8F0), gece);
            Cizgi(0f, 40f, 40f, 40f, 2.2f, c); Cizgi(48f, 40f, 54f, 40f, 2.2f, c);
            Cizgi(26f, 53f, 74f, 53f, 2.2f, c); Cizgi(-6f, 66f, 22f, 66f, 2.2f, c); Cizgi(30f, 66f, 35f, 66f, 2.2f, c);
        }

        /// <summary>Soğukta havada asılı altı kollu buz taneleri.</summary>
        internal static void BuzCiz()
        {
            Color c = Karis(Hx(0x5D8FC9), Hx(0xDDE8FF), gece);
            for (int i = 0; i < 6; i++)
            {
                float x = 30f + 27f * i + 16f * Zar(i + 61f), y = 32f + 38f * Zar(i * 2.3f + 71f), r = 3.4f + 1.8f * Zar(i + 81f);
                if (Mathf.Abs(x - M) * Mathf.Abs(x - M) + (M - y) * (M - y) > 82f * 82f) y = 66f;
                for (int k = 0; k < 3; k++)
                {
                    float a = k * Mathf.PI / 3f + 0.4f, dx = r * Mathf.Cos(a), dy = r * Mathf.Sin(a);
                    Cizgi(x - dx, y - dy, x + dx, y + dy, 1.5f, c);
                }
            }
        }

        /// <summary>Sıcakta çatıların üstünde yükselen dalgalı hava.</summary>
        internal static void TitremeCiz()
        {
            Color c = Karis(Hx(0xFFF3D6), Hx(0xFFB08A), gece * 0.6f);
            for (int k = 0; k < 6; k++)
            {
                float x = 32f + 28f * k, y = 74f - 5f * (k % 2);
                p.strokeColor = c; p.lineWidth = 2.1f; p.lineCap = LineCap.Round; p.lineJoin = LineJoin.Round;
                p.BeginPath();
                p.MoveTo(V(x, y));
                for (int i = 1; i <= 12; i++) p.LineTo(V(x + 2.6f * Mathf.Sin(i * 0.785f), y - i * 1.5f));
                p.Stroke();
            }
        }

        internal static void SimsekCiz()
        {
            Color c = Hx(0x2B1D3A), s = Hx(0xFFD94A);
            // kontur: aynı iki üçgen, kenarları çizgiyle kalınlaşır
            for (int kat = 0; kat < 2; kat++)
            {
                Color r = kat == 0 ? c : s;
                if (kat == 0)
                {
                    Cizgi(4f, 0f, -7f, 19f, 4.6f, c); Cizgi(-7f, 19f, 4f, 19f, 4.6f, c); Cizgi(7f, 14f, -4f, 36f, 4.6f, c); Cizgi(4f, 0f, 2f, 14f, 4.6f, c); Cizgi(2f, 14f, 7f, 14f, 4.6f, c); Cizgi(0f, 19f, -4f, 36f, 4.6f, c);
                }
                Ucgen(4f, 0f, 2.4f, 16f, -7f, 19f, r);
                Ucgen(2.6f, 13f, -7f, 19f, 1f, 19f, r);
                Ucgen(2f, 14f, 7f, 14f, -4f, 36f, r);
            }
        }

        // ------------------------------------------------------------------ kadranın kendisi (bir kez çizilir)

        /// <summary>Gökyüzünün altındaki gölge, koyu disk ve kâğıt zemin.</summary>
        internal static void ZeminCiz()
        {
            Daire(M, M + 6f, 102f, Saydam(Hx(0x2B1D3A), 0.55f));
            Daire(M, M, 102f, Hx(0x2B1D3A));
            Daire(M, M, 98.6f, Hx(0xF7EEDB));
        }

        /// <summary>Gökyüzünün üstü: alt yarının kâğıdı, ufuk çizgisi, iç halka ve cam parıltısı. Kırpmanın pürüzlü kenarını halka örter.</summary>
        internal static void CerceveCiz()
        {
            p.fillColor = Hx(0xF7EEDB);
            p.BeginPath(); p.Arc(V(M, M), 95f, 0f, 180f); p.ClosePath(); p.Fill();
            p.lineCap = LineCap.Butt;
            p.strokeColor = Hx(0xF7EEDB); p.lineWidth = 5f; p.BeginPath(); p.Arc(V(M, M), 96.6f, 0f, 360f); p.Stroke();
            p.strokeColor = Hx(0x2B1D3A); p.lineWidth = 2.4f; p.BeginPath(); p.Arc(V(M, M), 94f, 180f, 360f); p.Stroke();
            Kutu(M - 98.4f, Ufuk, 196.8f, 5f, Hx(0xE9DCBC));
            Kutu(M - 99f, Ufuk - 1.3f, 198f, 2.6f, Hx(0x2B1D3A));
            p.strokeColor = Hx(0xE3D4B0); p.lineWidth = 2f; p.BeginPath(); p.Arc(V(M, M), 97.4f, 20f, 160f); p.Stroke();
            p.lineCap = LineCap.Round;
            p.strokeColor = Saydam(Hx(0xFFFFFF), 0.5f); p.lineWidth = 3f; p.BeginPath(); p.Arc(V(M, M), 87f, 206f, 232f); p.Stroke();
            p.BeginPath(); p.Arc(V(M, M), 87f, 237f, 240f); p.Stroke();
        }
        // </cizim>
    }
}
