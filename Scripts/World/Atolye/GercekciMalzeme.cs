using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// C3 (YENI_SEHIR.md, Erman: "karman çorman, ütopik renk yok; gerçekçi"): Bina Atölyesi malzemelerinin garaj stilindeki hali.
    ///  • Renk: malzeme adındaki renk (Pastel_&lt;etiket&gt;_rrggbb) gerçek bir yapı malzemesinin rengine çekilir. Duvar: sarı Londra stok
    ///    tuğlası, kırmızı tuğla, krem / beyaz sıva, Portland taşı; çatı: arduvaz ya da kil kiremit; vurgu (kapı, dükkân cephesi,
    ///    panjur): lacivert, koyu yeşil, bordo, siyah, kirli beyaz; taş / silme: Portland ve Bath taşı; cam: koyu (iç karanlık).
    ///    Pembe, mint, lila, açık mavi gibi tonlar en yakın gerçek malzemeye gider; aynı ad hep aynı renge (kararlı).
    ///    Birleşik malzemelerde (köşe rengi, "_Kose_") de aynı dönüşüm: AtolyeKurucu.AddanRenk bu sınıftan geçer.
    ///  • Örgü (GarajToon _Orgu): tuğla duvar, arduvaz / kiremit çatı, taş silme / kaide; nesne uzayı metre.
    ///  • Açık / kapalı: GarajStil.Etkin (ana iş parçacığında okunur, burada önbellek: iş parçacıklarından da çağrılır).
    /// Unity'de derlenmeden yazıldı (u338).
    /// </summary>
    public static class GercekciMalzeme
    {
        static bool acik;
        static bool okundu;

        /// <summary>Ayarı ana iş parçacığında okur (AtolyeKurucu.Malzeme ve oyun başı).</summary>
        public static void Yenile() { acik = GarajStil.Etkin; okundu = true; }
        public static bool Acik => okundu && acik;

        /// <summary>u342: binanın kendi parçası sayılan süsler (garaj stilinde yalnız bunlar kalır).</summary>
        // u350: müstakil ticari yapıların parçaları da binanın parçası (akaryakıt kanopisi ve pompaları, drive-thru penceresi).
        // pastel_parcalar.py: BINA_SUSLERI ile aynı.
        public static bool BinaSusu(string ad) => ad == "tas_baca" || ad == "akaryakit_kanopi" || ad == "akaryakit_pompa" || ad == "drive_thru_penceresi" || ad == "cikma_tabela";

        public static string Etiket(string ad)
        {
            if (!ad.StartsWith("Pastel_")) return "";
            int b = 7, s = ad.IndexOf('_', b);
            if (s < 0) return ad.Substring(b);
            string e = ad.Substring(b, s - b);
            // Cam1_, Cam2_ ... → Cam
            if (e.StartsWith("Cam")) return "Cam";
            return e;
        }

        // ---- palet (sRGB)
        static readonly Color[] TuglaSari = { H("#B8986A"), H("#AE8E62"), H("#C2A476") };
        static readonly Color[] TuglaKirmizi = { H("#9A5440"), H("#8E4C3A"), H("#A65E48") };
        static readonly Color[] Siva = { H("#E9E4D8"), H("#E6DCC6"), H("#DDD6C8"), H("#EFEBE2") };
        static readonly Color[] TasPortland = { H("#D6CFC0"), H("#CFC6B4"), H("#DCD5C6") };
        static readonly Color[] Arduvaz = { H("#4A4F58"), H("#535860"), H("#454A52") };
        static readonly Color[] Kiremit = { H("#8E4A35"), H("#9A5540"), H("#7F4330") };
        static readonly Color[] Vurgu = { H("#1F2A44"), H("#1F3A2E"), H("#1B1C1E"), H("#4A1C22"), H("#2E3B33") };
        static readonly Color CamKoyu = H("#2B3440");

        static Color H(string h) => ColorUtility.TryParseHtmlString(h, out var c) ? c : Color.magenta;

        static int Karma(Color c) => ((int)(c.r * 255f) * 73856093) ^ ((int)(c.g * 255f) * 19349663) ^ ((int)(c.b * 255f) * 83492791);
        static Color Sec(Color[] p, Color c) => p[(Karma(c) & 0x7fffffff) % p.Length];

        /// <summary>Etiketin ve ham rengin gerçek malzeme rengi (sRGB).</summary>
        public static Color Renk(string ad, Color ham)
        {
            string e = Etiket(ad);
            Color.RGBToHSV(ham, out float h, out float s, out float v);
            float hd = h * 360f;
            switch (e)
            {
                case "Duvar":
                case "Tugla":
                    if (s > 0.22f && v < 0.85f && (hd < 22f || hd > 340f)) return Sec(TuglaKirmizi, ham);
                    if (s > 0.22f && v < 0.85f && hd >= 22f && hd < 55f) return Sec(TuglaSari, ham);
                    if (v > 0.8f && s < 0.25f) return Sec(Siva, ham);
                    // pastel / ütopik tonlar (pembe, mint, lila, mavi): sıva ya da taş
                    return (Karma(ham) & 1) == 0 ? Sec(Siva, ham) : Sec(TasPortland, ham);
                case "Siva": return Sec(Siva, ham);
                case "Tas":
                case "Silme":
                    return Sec(TasPortland, ham);
                case "Cati":
                    return (hd < 40f || hd > 340f) && s > 0.3f ? Sec(Kiremit, ham) : Sec(Arduvaz, ham);
                case "Kursun": return H("#7C8286");
                case "Vurgu":
                case "Kepenk":
                case "Panel":
                    return Sec(Vurgu, ham);
                case "Cam":
                case "Vitrin":
                    return CamKoyu;
                default: return ham;
            }
        }

        /// <summary>GarajToon malzemesini adına göre ayarlar (renk, köşe rengi, örgü, ışıma).</summary>
        public static void Uygula(Material m, string ad, Color ham)
        {
            string e = Etiket(ad);
            bool kose = ad.Contains("_Kose_");
            // birleşik malzemede renk köşede (zaten paletten geçmiş): taban beyaz
            var renk = kose ? Color.white : Renk(ad, ham);
            m.SetColor("_BaseColor", renk);
            m.SetFloat("_KoseRenk", kose ? 1f : 0f);
            // örgü: tuğla duvar / arduvaz çatı / taş
            if (e == "Duvar" || e == "Tugla")
            {
                Color.RGBToHSV(renk, out _, out float s2, out float v2);
                if (kose || (s2 > 0.18f && v2 < 0.8f))
                {
                    m.SetFloat("_Orgu", 1f);
                    m.SetVector("_OrguBoyut", new Vector4(0.215f, 0.075f, 0f, 0f));
                    m.SetColor("_OrguHarc", H("#D8CFBF"));
                    m.SetColor("_OrguRenk2", kose ? new Color(0.9f, 0.9f, 0.9f) : renk * 0.9f);
                    if (kose) m.SetColor("_OrguHarc", new Color(1.1f, 1.08f, 1.04f));   // köşe rengiyle çarpılır: harç açık
                }
            }
            else if (e == "Cati")
            {
                m.SetFloat("_Orgu", 2f);
                m.SetVector("_OrguBoyut", new Vector4(0.3f, 0.12f, 0f, 0f));
                m.SetColor("_OrguHarc", renk * 0.7f);
                m.SetColor("_OrguRenk2", renk * 1.08f);
            }
            else if (e == "Tas" || e == "Silme")
            {
                m.SetFloat("_Orgu", 3f);
                m.SetVector("_OrguBoyut", new Vector4(0.6f, 0.3f, 0f, 0f));
                m.SetColor("_OrguHarc", renk * 0.86f);
                m.SetColor("_OrguRenk2", renk * 0.96f);
            }
            // gece ışık verenler (GeceIsiklari adları tanır): gündüz ışıma siyah
            bool cam = e == "Cam" || e == "Vitrin";
            if (cam || e == "Isik" || e == "Yazi") m.SetColor("_EmissionColor", Color.black);
        }
    }
}
