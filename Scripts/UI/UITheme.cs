using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Arayüz teması: yuvarlak köşeli kartlar, düğmeler, çipler ve sistem yazı tipi.
    /// IMGUI ile çalışır; dokular çalışma anında üretilir (dosya gerekmez).
    /// </summary>
    public static class UITheme
    {
        // ---------- Kâğıt teması (CityRT tarzı): krem paneller, koyu kahve mürekkep çerçeve ve yazı ----------
        // Oyunun tek teması koyu tema (iki temayı birden bakımlı tutmak yerine biri seçildi). Kâğıt temasının kodu duruyor:
        // burayı true yapınca krem paneller ve elle çizilmiş simgeler geri gelir.
        public static bool Kagit => false;
        static bool KagitAcik => Kagit;

        public static readonly Color Ink = new Color(0.227f, 0.173f, 0.145f);            // mürekkep (çerçeve, yazı)
        public static readonly Color Paper = new Color(0.984f, 0.953f, 0.886f);          // krem panel
        public static readonly Color PaperCard = new Color(1f, 0.979f, 0.94f);           // açık kart
        public static readonly Color PaperHi = new Color(1f, 0.94f, 0.82f);              // üstüne gelince

        static readonly Color DarkBg = new Color(0.075f, 0.082f, 0.10f, 0.98f);
        static readonly Color DarkCard = new Color(0.135f, 0.145f, 0.175f, 1f);
        static readonly Color DarkCardHi = new Color(0.17f, 0.18f, 0.215f, 1f);

        // ---------- Renkler ----------
        public static Color Bg => KagitAcik ? Paper : DarkBg;                             // sol panel
        public static Color Card => KagitAcik ? PaperCard : DarkCard;                     // kart
        public static Color CardHi => KagitAcik ? PaperHi : DarkCardHi;                   // üstüne gelince
        public static Color Line => KagitAcik ? new Color(Ink.r, Ink.g, Ink.b, 0.22f) : new Color(1f, 1f, 1f, 0.07f);   // ince çizgi
        public static Color Text => KagitAcik ? Ink : new Color(0.93f, 0.94f, 0.96f);
        public static Color TextDim => KagitAcik ? new Color(0.47f, 0.39f, 0.33f) : new Color(0.62f, 0.65f, 0.71f);
        public static Color Warn => KagitAcik ? new Color(0.86f, 0.45f, 0.10f) : new Color(1f, 0.66f, 0.28f);
        public static Color Good => KagitAcik ? new Color(0.22f, 0.58f, 0.30f) : new Color(0.35f, 0.82f, 0.52f);
        public static Color Bad => KagitAcik ? new Color(0.84f, 0.26f, 0.22f) : new Color(0.95f, 0.38f, 0.36f);
        /// <summary>Vurgulu yazı (eskiden beyaz): kâğıt temada mürekkep.</summary>
        public static Color Strong => KagitAcik ? Ink : Color.white;

        static float Lum(Color c) => 0.2126f * c.r + 0.7152f * c.g + 0.0722f * c.b;
        static float Sat(Color c) => Mathf.Max(c.r, Mathf.Max(c.g, c.b)) - Mathf.Min(c.r, Mathf.Min(c.g, c.b));

        /// <summary>Koyu, renksiz bir zemin rengi mi (eski panel / kart / düğme)?</summary>
        static bool KoyuZemin(Color c) => c.a > 0.5f && Lum(c) < 0.33f && Sat(c) < 0.13f;

        /// <summary>Eski koyu zemin rengini kâğıt tonuna çevirir: en koyu → krem panel, orta → açık kart, açığa yakın → sıcak vurgu.</summary>
        public static Color Zemin(Color c)
        {
            if (!KagitAcik || !KoyuZemin(c)) return c;
            float l = Lum(c);
            Color k = l < 0.12f ? Color.Lerp(Paper, PaperCard, Mathf.InverseLerp(0.05f, 0.12f, l))
                                : Color.Lerp(PaperCard, PaperHi, Mathf.InverseLerp(0.14f, 0.27f, l));
            k.a = c.a;
            return k;
        }

        /// <summary>
        /// Yazı rengi: kâğıt temada açık renksiz yazılar mürekkebe, açık renkli yazılar okunur koyu tona döner
        /// (krem zemin üstünde beyaz yazı kaybolmasın). Renkli zemindeki (şirket rengi düğme) yazılar için kullanılmaz.
        /// </summary>
        public static Color Yazi(Color c)
        {
            if (!KagitAcik) return c;
            float l = Lum(c), sat = Sat(c);
            Color r;
            if (sat < 0.2f)
            {
                if (l < 0.45f) return c;                                              // zaten koyu
                r = Color.Lerp(TextDim, Ink, Mathf.InverseLerp(0.6f, 0.9f, l));
            }
            else
            {
                if (l < 0.5f) return c;
                r = Color.Lerp(c, new Color(c.r * 0.55f, c.g * 0.55f, c.b * 0.55f), Mathf.InverseLerp(0.5f, 0.9f, l));
            }
            r.a = c.a;
            return r;
        }

        /// <summary>Stilin bütün durumlarındaki yazı rengini kâğıt temaya çevirir (arka planı koyu olanlar hariç).</summary>
        public static void KagitYazi(GUIStyle s)
        {
            if (s == null || !Kagit) return;
            foreach (var st in new[] { s.normal, s.hover, s.active, s.focused })
                if (st.background == null || !st.background.name.StartsWith("renkli")) st.textColor = Yazi(st.textColor);
        }

        /// <summary>Şirketin ana rengi (kurulumda seçilen). Zemin olarak kullanılır (başlık şeridi, seçili seçenek, ana düğme).</summary>
        public static Color Accent => CompanyProfile.Primary;

        /// <summary>
        /// u312: şirket rengi zeminin üstündeki yazı / simge. İkincil renk ana renkle yeterince ayrışıyorsa (WCAG kontrastı 3:1)
        /// o; değilse beyaz ya da koyu mürekkepten hangisi daha okunursa (ör. sarı ana renk + beyaz ikincil: yazı koyu olur).
        /// </summary>
        public static Color AccentText
        {
            get
            {
                Color p = CompanyProfile.Primary, s = CompanyProfile.Secondary;
                if (Kontrast(p, s) >= 3f) return s;
                return Kontrast(p, Color.white) >= Kontrast(p, Murekkep) ? Color.white : Murekkep;
            }
        }

        /// <summary>
        /// u312: şirket rengi panelin üstünde çizgi, çubuk, nokta ya da kenar olarak (zemin değil). Panelle en az 2,4:1 ayrışır:
        /// ana renk panele çok yakınsa (krem panelde beyaz / açık sarı, koyu panelde siyah / lacivert) tonu korunarak koyulaştırılır
        /// ya da açılır. Panel rengi o anki temadan (açık, karanlık, toon: U.PanelRengi).
        /// </summary>
        public static Color AccentCizgi
        {
            get
            {
                Color p = CompanyProfile.Primary;
                p.a = 1f;
                Color zemin = U.PanelRengi;
                if (Kontrast(p, zemin) >= 2.4f) return p;
                Color hedef = GoreliParlaklik(zemin) < 0.25f ? Color.white : Murekkep;
                for (int i = 1; i <= 10; i++)
                {
                    var c = Color.Lerp(p, hedef, i * 0.1f);
                    if (Kontrast(c, zemin) >= 2.4f) return c;
                }
                return hedef;
            }
        }

        static readonly Color Murekkep = new Color32(43, 29, 58, 255);

        /// <summary>WCAG göreli parlaklık (sRGB → doğrusal).</summary>
        public static float GoreliParlaklik(Color c)
        {
            float D(float v) => v <= 0.03928f ? v / 12.92f : Mathf.Pow((v + 0.055f) / 1.055f, 2.4f);
            return 0.2126f * D(c.r) + 0.7152f * D(c.g) + 0.0722f * D(c.b);
        }

        /// <summary>WCAG kontrast oranı (1 … 21).</summary>
        public static float Kontrast(Color a, Color b)
        {
            float la = GoreliParlaklik(a), lb = GoreliParlaklik(b);
            if (la < lb) { var t = la; la = lb; lb = t; }
            return (la + 0.05f) / (lb + 0.05f);
        }

        // ---------- Dokular (GUIStyle arka planları için 9-dilimli) ----------

        static readonly Dictionary<string, Texture2D> cache = new Dictionary<string, Texture2D>();

        /// <summary>Kenarları yumuşatılmış yuvarlak köşeli doku; GUIStyle.border = radius ile kullanılır.</summary>
        public static Texture2D RoundTex(Color fill, int radius = 8, Color? border = null)
        {
            // Kâğıt tema: koyu zeminler krem olur ve mürekkep çerçeve alır; renkli (şirket rengi) dokular "renkli" adını taşır
            bool kagit = KagitAcik && KoyuZemin(fill);
            if (kagit) { fill = Zemin(fill); border = border ?? Ink; }
            string key = $"{fill}{radius}{border}{kagit}";
            if (cache.TryGetValue(key, out var cached) && cached != null) return cached;
            int size = radius * 2 + 4;
            var t = new Texture2D(size, size, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear };
            var px = new Color[size * size];
            Color b = border ?? fill;
            for (int y = 0; y < size; y++)
                for (int x = 0; x < size; x++)
                {
                    // Köşe merkezine uzaklık
                    float cx = Mathf.Clamp(x + 0.5f, radius, size - radius);
                    float cy = Mathf.Clamp(y + 0.5f, radius, size - radius);
                    float d = Vector2.Distance(new Vector2(x + 0.5f, y + 0.5f), new Vector2(cx, cy));
                    float a = Mathf.Clamp01(radius - d + 0.5f);          // kenar yumuşatma
                    var c = (border.HasValue && d > radius - (kagit ? 1.8f : 1.2f)) ? b : fill;
                    c.a *= a;
                    px[y * size + x] = c;
                }
            t.SetPixels(px);
            t.Apply();
            t.hideFlags = HideFlags.HideAndDontSave;
            t.name = kagit || Lum(fill) > 0.8f ? "kagit" : "renkli";
            cache[key] = t;
            return t;
        }

        public static void SetBg(GUIStyleState s, Color c, int radius) => s.background = RoundTex(c, radius);

        // ---------- Onay kutusu ----------
        public const int KutuW = 26, KutuH = 24;

        /// <summary>
        /// Açık/kapalı belli olan onay kutusu dokusu (varsayılan IMGUI kutusu koyu zeminde neredeyse görünmüyordu).
        /// Sol tarafta 16×16 yuvarlak kutu, sağı saydam; GUIStyle.border.left = KutuW ile yalnızca kutu çizilir.
        /// Dolu: şirket rengi + beyaz tik. Boş: ince açık çerçeve.
        /// </summary>
        public static Texture2D KutuTex(bool dolu, bool ustunde, Color renk)
        {
            string key = $"kutu{dolu}{ustunde}{renk}";
            if (cache.TryGetValue(key, out var cached) && cached != null) return cached;
            var t = new Texture2D(KutuW, KutuH, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear };
            var px = new Color[KutuW * KutuH];
            const float x0 = 3f, y0 = 4f, s = 16f, r = 4f;
            var cerceve = ustunde ? new Color(0.85f, 0.88f, 0.95f) : new Color(0.62f, 0.66f, 0.74f);
            var ic = dolu ? renk : new Color(1f, 1f, 1f, ustunde ? 0.10f : 0.05f);
            for (int y = 0; y < KutuH; y++)
                for (int x = 0; x < KutuW; x++)
                {
                    float px0 = x + 0.5f, py0 = y + 0.5f;
                    float cx = Mathf.Clamp(px0, x0 + r, x0 + s - r), cy = Mathf.Clamp(py0, y0 + r, y0 + s - r);
                    float d = Vector2.Distance(new Vector2(px0, py0), new Vector2(cx, cy));
                    float a = Mathf.Clamp01(r - d + 0.5f);
                    if (a <= 0f) { px[y * KutuW + x] = Color.clear; continue; }
                    Color c = (!dolu && d > r - 1.6f) ? cerceve : ic;
                    if (dolu)
                    {
                        // Tik: (6,9) → (9,6) → (14,13) kutu içinde, y yukarı
                        float lx = px0 - x0, ly = py0 - y0;
                        float d1 = UzaklikDogru(lx, ly, 4f, 8.5f, 7f, 5.5f), d2 = UzaklikDogru(lx, ly, 7f, 5.5f, 12.5f, 11f);
                        float tik = Mathf.Clamp01(1.4f - Mathf.Min(d1, d2));
                        c = Color.Lerp(c, Color.white, tik);
                    }
                    c.a *= a;
                    px[y * KutuW + x] = c;
                }
            t.SetPixels(px);
            t.Apply();
            t.hideFlags = HideFlags.HideAndDontSave;
            cache[key] = t;
            return t;
        }

        static float UzaklikDogru(float x, float y, float ax, float ay, float bx, float by)
        {
            var p = new Vector2(x, y); var a = new Vector2(ax, ay); var b = new Vector2(bx, by);
            var ab = b - a;
            float k = Mathf.Clamp01(Vector2.Dot(p - a, ab) / ab.sqrMagnitude);
            return Vector2.Distance(p, a + ab * k);
        }

        // ---------- Yazı tipi ----------

        static Font font;
        static bool fontTried;

        /// <summary>
        /// Arayüz yazı tipi: oyunla gelen Inter (Resources/Fonts, SIL OFL lisanslı; Türkçe ve Avrupa dillerinin bütün harfleri var),
        /// böylece Mac'te ve Windows'ta aynı görünür. Bulunamazsa sistemin modern yazı tipi (Segoe UI, Helvetica Neue / SF).
        /// </summary>
        public static Font UIFont
        {
            get
            {
                if (fontTried) return font;
                fontTried = true;
                font = DilYaziTipi(Dil.Aktif);   // u165: Japonca, Çince, Korece, Arapça: sistemin yazı tipi (Inter bu harfleri içermez)
                if (font != null) return font;
                font = Resources.Load<Font>("Fonts/Inter-Regular");
                if (font != null) return font;
                try
                {
                    var installed = new HashSet<string>(Font.GetOSInstalledFontNames());
                    foreach (var n in new[] { Dil.L("Segoe UI"), Dil.L("SF Pro Text"), Dil.L("Helvetica Neue"), Dil.L("Inter"), Dil.L("Roboto"), Dil.L("Arial") })
                        if (installed.Contains(n)) { font = Font.CreateDynamicFontFromOSFont(n, 14); break; }
                }
                catch { font = null; }
                return font;
            }
        }

        static readonly Dictionary<Dil.Tur, Font> dilFontlari = new Dictionary<Dil.Tur, Font>();
        static HashSet<string> kuruluFontlar;

        /// <summary>
        /// u165: Inter'in içermediği harfler (Japonca, Çince, Korece, Arapça) için sistemde kurulu yazı tipi; dilin listesindeki kurulu
        /// olanların hepsi sırayla yedek. Latin / Kiril dillerde null (Inter yeter). Dil seçimindeki dil adları da bununla yazılır.
        /// </summary>
        /// <summary>u165: Play'ler arasında (alan yeniden yüklenmeden) sistem yazı tipleri yok edilir; önbellek her oyun başında boşalır.</summary>
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void YaziTipiOnbellekSifirla()
        {
            dilFontlari.Clear();
            fontTried = false; font = null;
            boldTried = false; boldFont = null;
        }

        /// <summary>u167: dil oyun içinde değişti: arayüz yazı tipi yeniden seçilir (Japonca ↔ Latin geçişi). Sistem yazı tipleri saklı kalır.</summary>
        public static void DilDegisti()
        {
            fontTried = false; font = null;
            boldTried = false; boldFont = null;
        }

        public static Font DilYaziTipi(Dil.Tur tur)
        {
            if (dilFontlari.TryGetValue(tur, out var f)) return f;
            f = null;
            var adlar = Dil.Bul(tur).yaziTipleri;
            if (adlar != null)
            {
                try
                {
                    if (kuruluFontlar == null) kuruluFontlar = new HashSet<string>(Font.GetOSInstalledFontNames());
                    var bulunan = new List<string>();
                    foreach (var n in adlar) if (kuruluFontlar.Contains(n)) bulunan.Add(n);
                    if (bulunan.Count > 0) f = Font.CreateDynamicFontFromOSFont(bulunan.ToArray(), 14);
                    else Debug.LogWarning($"Kurye Tycoon · {Dil.Bul(tur).ad} için sistem yazı tipi bulunamadı ({string.Join(", ", adlar)}); harfler kutu görünebilir.");
                }
                catch (System.Exception e) { Debug.LogWarning("Kurye Tycoon · sistem yazı tipi açılamadı: " + e.Message); f = null; }
            }
            dilFontlari[tur] = f;
            return f;
        }

        static Font boldFont;
        static bool boldTried;

        /// <summary>Kalın yazılar için Inter SemiBold (yoksa null: kalınlığı Unity taklit eder).</summary>
        public static Font UIFontBold
        {
            get
            {
                if (boldTried) return boldFont;
                boldTried = true;
                if (DilYaziTipi(Dil.Aktif) != null) return boldFont = null;   // u165: sistem yazı tipiyle Unity'nin kalın stili
                boldFont = Resources.Load<Font>("Fonts/Inter-SemiBold");
                return boldFont;
            }
        }

        /// <summary>
        /// Kalın stili gerçek kalın harfe (Inter SemiBold) çevirir; Unity'nin taklit kalınlığı küçük yazıda bulanık görünür.
        /// Aynı stile iki kez uygulamak zararsız.
        /// </summary>
        public static GUIStyle Semi(GUIStyle s)
        {
            var b = UIFontBold;
            if (s == null || b == null) return s;
            if (s.fontStyle == FontStyle.Bold) { s.font = b; s.fontStyle = FontStyle.Normal; }
            else if (s.fontStyle == FontStyle.BoldAndItalic) { s.font = b; s.fontStyle = FontStyle.Italic; }
            return s;
        }

        public static Color WithAlpha(Color c, float a) { c.a = a; return c; }
    }
}
