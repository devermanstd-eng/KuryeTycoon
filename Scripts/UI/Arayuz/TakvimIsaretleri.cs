using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>Duvar takviminde bir günün işaretleri (birden çoğu birlikte olabilir).</summary>
    [Flags]
    public enum TakvimIsaret
    {
        Yok = 0,
        /// <summary>Ayın 1'i: kira (ev simgesi).</summary>
        Kira = 1,
        /// <summary>Ayın 15'i: kurye maaşları (zarf).</summary>
        Maas = 2,
        /// <summary>Ayın son günü: vergi / KDV ("€" damgası).</summary>
        Vergi = 4,
        /// <summary>Her cuma: fatura günü (çok küçük kırmızı nokta). Tatile denk gelen cumada yok.</summary>
        Fatura = 8,
        /// <summary>Resmî / genel tatil (rakam kırmızı, köşede küçük yıldız).</summary>
        Tatil = 16,
    }

    /// <summary>
    /// Duvar takvimlerindeki "önemli gün" işaretleri: Kayıtlı oyunlar sahnesindeki takvim (UiKayitlarYazi.cs > KyzTakvimCiz) ve ana
    /// menü garajındaki / yükleme perdesindeki takvim (UiAnaMenuTakvim.cs > AmgTakvimCiz) aynı kuralları ve aynı çizimi kullanır.
    ///  • Ödeme günleri (oyunun dünyası; panodaki notlarla aynı: "Kira: ayın 1'i", "Kurye maaşları 15'inde", "Faturayı cuma öde!"):
    ///    ayın 1'i kira (ev), 15'i maaş (zarf), son günü vergi / KDV ("€" damgası), her cuma fatura (çok küçük kırmızı nokta).
    ///  • Tatiller: herkes için 1 Ocak, 1 Mayıs, 25–26 Aralık, 31 Aralık; ayrıca seçili dile göre birkaç sabit tarihli ulusal gün
    ///    ve Batı kiliselerinin Paskalya'sına bağlı günler (Paskalya pazarı, dile göre Kutsal Cuma / Paskalya pazartesisi / Göğe
    ///    Yükseliş / Pentekost pazartesisi / Corpus Christi); İngilizce'de (ABD) birkaç "ayın n. pazartesisi" günü.
    ///    Ay takvimine bağlı bayramlar (Ramazan / Kurban bayramı, Çin yeni yılı, Chuseok…) hesaplanmaz.
    /// Çizim: simgeler koddan bir kez üretilen küçük beyaz dokulardır (keçeli kalem kalınlığında çizgi; yazı tipinde ★ / ⌂ / ✉
    /// olup olmadığına güvenilmez), mürekkep rengiyle boyanır; her işaret gününe göre hep aynı küçük eğimle durur (elle çizilmiş).
    /// Stiller satır içi: hem Kayıtlar ekranında hem ayrı panel olan yükleme perdesinde aynı görünür. Hepsi çağıranın kabına
    /// eklenir: Kayıtlar'da ışık kapanınca karanlık örtünün altında kalır; garajda renkler kâğıdın ışığıyla (isik) çarpılır.
    /// </summary>
    public static class TakvimIsaretleri
    {
        enum Simge { Ev, Zarf, Euro, Yildiz, Nokta }

        /// <summary>Keçeli kalem yeşili (ödeme) ve kırmızısı (tatil, fatura).</summary>
        static readonly Color Yesil = new Color(0.07f, 0.47f, 0.25f, 0.92f), Kirmizi = new Color(0.76f, 0.15f, 0.12f, 0.92f);

        static readonly Dictionary<Simge, Texture2D> dokular = new Dictionary<Simge, Texture2D>();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi() { dokular.Clear(); }

        // ------------------------------------------------------------------ hangi gün ne

        /// <summary>Günün işaretleri (dil: ulusal günler buna göre seçilir).</summary>
        public static TakvimIsaret Gun(int yil, int ay, int gun, Dil.Tur dil)
        {
            var i = TakvimIsaret.Yok;
            if (ay < 1 || ay > 12 || gun < 1 || gun > DateTime.DaysInMonth(yil, ay)) return i;
            if (gun == 1) i |= TakvimIsaret.Kira;
            if (gun == 15) i |= TakvimIsaret.Maas;
            if (gun == DateTime.DaysInMonth(yil, ay)) i |= TakvimIsaret.Vergi;
            if (TatilMi(yil, ay, gun, dil)) i |= TakvimIsaret.Tatil;
            else if (new DateTime(yil, ay, gun).DayOfWeek == DayOfWeek.Friday) i |= TakvimIsaret.Fatura;
            return i;
        }

        /// <summary>Ödeme simgesi olan gün (kira, maaş ya da vergi).</summary>
        public static bool OdemeMi(TakvimIsaret i) => (i & (TakvimIsaret.Kira | TakvimIsaret.Maas | TakvimIsaret.Vergi)) != 0;

        public static bool TatilMi(TakvimIsaret i) => (i & TakvimIsaret.Tatil) != 0;

        /// <summary>Batı (Gregoryen) Paskalya pazarı: Meeus / Jones / Butcher yöntemi.</summary>
        public static DateTime Paskalya(int yil)
        {
            int a = yil % 19, b = yil / 100, c = yil % 100, d = b / 4, e = b % 4;
            int f = (b + 8) / 25, g = (b - f + 1) / 3, h = (19 * a + b - d - g + 15) % 30;
            int i = c / 4, k = c % 4, l = (32 + 2 * e + 2 * i - h - k) % 7, m = (a + 11 * h + 22 * l) / 451;
            int n = h + l - 7 * m + 114;
            return new DateTime(yil, n / 31, n % 31 + 1);
        }

        /// <summary>Ayın n. (1–4) ya da son (n = -1) "hg" günü o ayın kaçı.</summary>
        static int AyinGunu(int yil, int ay, DayOfWeek hg, int n)
        {
            int gunSayisi = DateTime.DaysInMonth(yil, ay);
            int ilk = 1 + (((int)hg - (int)new DateTime(yil, ay, 1).DayOfWeek) % 7 + 7) % 7;
            if (n > 0) return ilk + 7 * (n - 1);
            int son = ilk;
            while (son + 7 <= gunSayisi) son += 7;
            return son;
        }

        /// <summary>Sabit tarihli ulusal günler: ay * 100 + gün.</summary>
        static int[] UlusalGunler(Dil.Tur dil)
        {
            switch (dil)
            {
                case Dil.Tur.Turkce: return new[] { 423, 519, 830, 1029 };
                case Dil.Tur.Magyar: return new[] { 315, 820, 1023, 1101 };
                case Dil.Tur.English: return new[] { 619, 704, 1111 };
                case Dil.Tur.Deutsch: return new[] { 1003 };
                case Dil.Tur.Francais: return new[] { 508, 714, 815, 1101, 1111 };
                case Dil.Tur.Espanol: return new[] { 106, 815, 1012, 1101, 1206, 1208 };
                case Dil.Tur.Italiano: return new[] { 106, 425, 602, 815, 1101, 1208 };
                case Dil.Tur.Portugues: return new[] { 421, 907, 1012, 1102, 1115, 1120 };
                case Dil.Tur.Russkiy: return new[] { 107, 223, 308, 509, 612, 1104 };
                case Dil.Tur.Polski: return new[] { 106, 503, 815, 1101, 1111 };
                case Dil.Tur.Nihongo: return new[] { 211, 223, 429, 503, 504, 505, 811, 1103, 1123 };
                case Dil.Tur.Zhongwen: return new[] { 1001, 1002, 1003 };
                case Dil.Tur.Hangugeo: return new[] { 301, 505, 606, 815, 1003, 1009 };
                default: return new int[0];
            }
        }

        /// <summary>Paskalya pazarına göre gün kaymaları (0 = Paskalya pazarı); Paskalya kutlanmayan dillerde boş.</summary>
        static int[] PaskalyaGunleri(Dil.Tur dil)
        {
            switch (dil)
            {
                case Dil.Tur.English: return new[] { 0 };
                case Dil.Tur.Deutsch: return new[] { -2, 0, 1, 39, 50 };
                case Dil.Tur.Francais: return new[] { 0, 1, 39, 50 };
                case Dil.Tur.Espanol: return new[] { -2, 0 };
                case Dil.Tur.Italiano: return new[] { 0, 1 };
                case Dil.Tur.Portugues: return new[] { -2, 0 };
                case Dil.Tur.Polski: return new[] { 0, 1, 60 };
                case Dil.Tur.Magyar: return new[] { -2, 0, 1, 50 };
                default: return new int[0];
            }
        }

        static bool TatilMi(int yil, int ay, int gun, Dil.Tur dil)
        {
            int kod = ay * 100 + gun;
            if (kod == 101 || kod == 501 || kod == 1225 || kod == 1226 || kod == 1231) return true;
            foreach (int u in UlusalGunler(dil)) if (u == kod) return true;
            var kaymalar = PaskalyaGunleri(dil);
            if (kaymalar.Length > 0 && ay >= 3 && ay <= 6)
            {
                var p = Paskalya(yil);
                var bu = new DateTime(yil, ay, gun);
                foreach (int k in kaymalar) if (p.AddDays(k) == bu) return true;
            }
            if (dil == Dil.Tur.English)
            {
                // ABD: Anma Günü (mayısın son pazartesisi), İşçi Bayramı (eylülün ilk pazartesisi), Şükran Günü (kasımın 4. perşembesi)
                if (ay == 5 && gun == AyinGunu(yil, 5, DayOfWeek.Monday, -1)) return true;
                if (ay == 9 && gun == AyinGunu(yil, 9, DayOfWeek.Monday, 1)) return true;
                if (ay == 11 && gun == AyinGunu(yil, 11, DayOfWeek.Thursday, 4)) return true;
            }
            return false;
        }

        // ------------------------------------------------------------------ çizim

        /// <summary>Günden üretilen sabit "rastgele" (0–1): işaretin küçük eğimi ve kayması her çizimde aynı kalır.</summary>
        static float Karma(int i, float carpan) => Mathf.Repeat(Mathf.Sin(i * carpan) * 43758.5453f, 1f);

        static Color Carp(Color c, Color isik) => new Color(c.r * isik.r, c.g * isik.g, c.b * isik.b, c.a);

        /// <summary>
        /// Ödeme simgesi olan hücrede rakamın kayması (sol üste; simge sağ altta: üst üste gelmesinler). Tatil yıldızı sol üstte
        /// olduğu için tatilde kaymaz.
        /// </summary>
        public static Vector2 RakamKaymasi(TakvimIsaret i, float sutun, float satir)
            => OdemeMi(i) && !TatilMi(i) ? new Vector2(-0.10f * sutun, -0.09f * satir) : Vector2.zero;

        /// <summary>
        /// Bir gün hücresinin işaretlerini çizer. (hx, hy): hücrenin sol üst köşesi, sutun × satir: boyu (kabın pikseli). isik:
        /// kâğıdın ışığı (renkler bununla çarpılır; aydınlık kâğıtta Color.white). buyutme: simge boyu çarpanı (ekranda çok küçük
        /// kalan takvimde &gt; 1). Geçmiş günlerin çiziği sol alttan sağ üste gider: yıldız sol üst, ödeme simgesi sağ alt köşede
        /// (çiziğin değmediği köşeler), fatura noktası altta ortanın solunda.
        /// </summary>
        public static void HucreCiz(VisualElement kap, TakvimIsaret i, int gun, float hx, float hy, float sutun, float satir, Color isik, float buyutme = 1f)
        {
            if (kap == null || i == TakvimIsaret.Yok) return;
            float kisa = Mathf.Min(sutun, satir);
            if (OdemeMi(i))
            {
                var s = (i & TakvimIsaret.Kira) != 0 ? Simge.Ev : (i & TakvimIsaret.Maas) != 0 ? Simge.Zarf : Simge.Euro;
                float boy = Mathf.Min(kisa * 0.40f * buyutme, kisa * 0.52f);
                SimgeKoy(kap, s, hx + sutun * 0.97f - boy * 0.5f, hy + satir * 0.96f - boy * 0.5f, boy, -7f + 14f * Karma(gun + 5, 5.371f), Carp(Yesil, isik));
            }
            if (TatilMi(i))
            {
                float boy = Mathf.Min(kisa * 0.34f * buyutme, kisa * 0.46f);
                SimgeKoy(kap, Simge.Yildiz, hx + sutun * 0.04f + boy * 0.5f, hy + satir * 0.04f + boy * 0.5f, boy, -12f + 24f * Karma(gun + 2, 9.173f), Carp(Kirmizi, isik));
            }
            if ((i & TakvimIsaret.Fatura) != 0)
            {
                float boy = Mathf.Min(kisa * 0.12f * buyutme, kisa * 0.18f);
                SimgeKoy(kap, Simge.Nokta, hx + sutun * (0.30f + 0.08f * Karma(gun + 7, 3.331f)), hy + satir * 0.90f, boy, 0f, Carp(Kirmizi, isik));
            }
        }

        /// <summary>
        /// Açıklama satırı ("€ ödeme · • fatura · ★ tatil"): (x, y, g × yuk) kutusuna ortalı, tek satır; sığmazsa yazı küçülür.
        /// yaziTipi: el yazısı (null: arayüzün yazı tipi kalır). renk: yazının mürekkebi (ışıkla çarpılmış verilir).
        /// </summary>
        public static void LejantCiz(VisualElement kap, float x, float y, float g, float yuk, Color renk, Color isik, Font yaziTipi)
        {
            if (kap == null || g < 4f || yuk < 2f) return;
            string odeme = Dil.L("ödeme"), fatura = Dil.L("fatura"), tatil = Dil.L("tatil");
            const string ayrac = "·";   // dil:yok (ayraç)
            // yaklaşık en: harfler (Latin ~0,56, tam kare harflerde ~1,02 yazı boyu) + üç simge + iki ayraç + boşluklar
            string hepsi = odeme + fatura + tatil;
            int genis = 0;
            foreach (char c in hepsi) if (c >= 0x2E80) genis++;
            float harf = Mathf.Lerp(0.56f, 1.02f, hepsi.Length > 0 ? genis / (float)hepsi.Length : 0f);
            float birim = hepsi.Length * harf + 3f * 1.25f + 2f * 1.3f;   // yazı boyu cinsinden toplam en
            float fs = Mathf.Max(1f, Mathf.Min(yuk * 0.74f, g * 0.97f / birim));

            var satir = U.Gecirgen(kap, "tki-lejant");
            satir.style.position = Position.Absolute;
            satir.style.left = x;
            satir.style.top = y;
            satir.style.width = g;
            satir.style.height = yuk;
            satir.style.flexDirection = FlexDirection.Row;
            satir.style.alignItems = Align.Center;
            satir.style.justifyContent = Justify.Center;
            satir.style.flexWrap = Wrap.NoWrap;
            satir.style.overflow = Overflow.Visible;
            satir.style.rotate = new Rotate(new Angle(-0.8f, AngleUnit.Degree));   // elle yazılmış: çok hafif eğik

            LejantSimge(satir, Simge.Euro, fs * 1.05f, Carp(Yesil, isik));
            LejantYazi(satir, odeme, fs, renk, yaziTipi);
            LejantYazi(satir, ayrac, fs, renk, yaziTipi).style.marginLeft = fs * 0.35f;
            LejantSimge(satir, Simge.Nokta, fs * 0.42f, Carp(Kirmizi, isik)).style.marginLeft = fs * 0.4f;
            LejantYazi(satir, fatura, fs, renk, yaziTipi);
            LejantYazi(satir, ayrac, fs, renk, yaziTipi).style.marginLeft = fs * 0.35f;
            LejantSimge(satir, Simge.Yildiz, fs * 1.0f, Carp(Kirmizi, isik)).style.marginLeft = fs * 0.35f;
            LejantYazi(satir, tatil, fs, renk, yaziTipi);
        }

        static VisualElement LejantSimge(VisualElement satir, Simge s, float boy, Color renk)
        {
            var e = U.Gecirgen(satir, "tki-simge");
            e.style.width = boy;
            e.style.height = boy;
            e.style.flexShrink = 0f;
            e.style.marginRight = Mathf.Max(0.5f, boy * 0.22f);
            e.style.backgroundImage = new StyleBackground(Doku(s));
            e.style.unityBackgroundImageTintColor = renk;
            return e;
        }

        static Label LejantYazi(VisualElement satir, string metin, float boy, Color renk, Font yaziTipi)
        {
            var l = U.Yazi(satir, metin, "tki-yazi");
            l.style.marginLeft = l.style.marginRight = l.style.marginTop = l.style.marginBottom = 0f;
            l.style.paddingLeft = l.style.paddingRight = l.style.paddingTop = l.style.paddingBottom = 0f;
            l.style.whiteSpace = WhiteSpace.NoWrap;
            l.style.flexShrink = 0f;
            l.style.unityTextAlign = TextAnchor.MiddleLeft;
            l.style.fontSize = boy;
            l.style.color = renk;
            if (yaziTipi != null) l.style.unityFontDefinition = new StyleFontDefinition(FontDefinition.FromFont(yaziTipi));
            return l;
        }

        /// <summary>Simgeyi merkezi (cx, cy) olacak biçimde koyar (kare; eğim derece).</summary>
        static VisualElement SimgeKoy(VisualElement kap, Simge s, float cx, float cy, float boy, float aci, Color renk)
        {
            var e = U.Gecirgen(kap, "tki-simge");
            e.style.position = Position.Absolute;
            e.style.left = cx - boy * 0.5f;
            e.style.top = cy - boy * 0.5f;
            e.style.width = boy;
            e.style.height = boy;
            e.style.backgroundImage = new StyleBackground(Doku(s));
            e.style.unityBackgroundImageTintColor = renk;
            if (Mathf.Abs(aci) > 0.01f) e.style.rotate = new Rotate(new Angle(aci, AngleUnit.Degree));
            return e;
        }

        // ------------------------------------------------------------------ simge dokuları (koddan, bir kez)

        /// <summary>Simgenin beyaz, saydam zeminli dokusu (64 px, küçültmede titremesin diye mip haritalı); rengi öğenin tonundan.</summary>
        static Texture2D Doku(Simge s)
        {
            if (dokular.TryGetValue(s, out var t) && t != null) return t;
            const int n = 64;
            t = new Texture2D(n, n, TextureFormat.RGBA32, true)
            {
                name = "Takvim_isaret_" + s,   // dil:yok
                wrapMode = TextureWrapMode.Clamp,
                filterMode = FilterMode.Trilinear,
                hideFlags = HideFlags.DontSave,
            };
            var px = new Color32[n * n];
            const float aa = 1.2f / n;   // kenar yumuşatma (birim kare cinsinden)
            for (int y = 0; y < n; y++)
            {
                float v = 1f - (y + 0.5f) / n;   // 0 üst, 1 alt (dokunun ilk satırı alttadır)
                for (int x = 0; x < n; x++)
                {
                    float u = (x + 0.5f) / n;
                    float a = Mathf.Clamp01(0.5f - Uzaklik(s, u, v) / aa);
                    px[y * n + x] = new Color32(255, 255, 255, (byte)Mathf.RoundToInt(a * 255f));
                }
            }
            t.SetPixels32(px);
            t.Apply(true, true);
            dokular[s] = t;
            return t;
        }

        /// <summary>Noktanın simgenin mürekkebine işaretli uzaklığı (birim kare; eksi: mürekkebin içinde).</summary>
        static float Uzaklik(Simge s, float x, float y)
        {
            switch (s)
            {
                case Simge.Ev:
                {
                    // çatı (iki eğik çizgi) ve gövde (üç kenar); elle çizilmiş: tam simetrik değil
                    const float k = 0.068f;
                    float d = Parca(x, y, 0.10f, 0.52f, 0.49f, 0.13f);
                    d = Mathf.Min(d, Parca(x, y, 0.49f, 0.13f, 0.91f, 0.50f));
                    d = Mathf.Min(d, Parca(x, y, 0.22f, 0.45f, 0.23f, 0.86f));
                    d = Mathf.Min(d, Parca(x, y, 0.23f, 0.86f, 0.79f, 0.85f));
                    d = Mathf.Min(d, Parca(x, y, 0.79f, 0.85f, 0.78f, 0.44f));
                    d = Mathf.Min(d, Parca(x, y, 0.50f, 0.85f, 0.50f, 0.64f));   // kapı
                    return d - k;
                }
                case Simge.Zarf:
                {
                    const float k = 0.062f;
                    float d = Parca(x, y, 0.09f, 0.25f, 0.91f, 0.24f);
                    d = Mathf.Min(d, Parca(x, y, 0.91f, 0.24f, 0.90f, 0.78f));
                    d = Mathf.Min(d, Parca(x, y, 0.90f, 0.78f, 0.10f, 0.79f));
                    d = Mathf.Min(d, Parca(x, y, 0.10f, 0.79f, 0.09f, 0.25f));
                    d = Mathf.Min(d, Parca(x, y, 0.09f, 0.25f, 0.50f, 0.56f));   // kapak
                    d = Mathf.Min(d, Parca(x, y, 0.50f, 0.56f, 0.91f, 0.24f));
                    return d - k;
                }
                case Simge.Euro:
                {
                    // damga halkası ve içinde "€": sağı açık yay + iki yatay çizgi
                    float halka = Mathf.Abs(Mathf.Sqrt((x - 0.5f) * (x - 0.5f) + (y - 0.5f) * (y - 0.5f)) - 0.42f) - 0.05f;
                    float d = Yay(x, y, 0.55f, 0.50f, 0.20f, 52f);
                    d = Mathf.Min(d, Parca(x, y, 0.25f, 0.44f, 0.56f, 0.44f));
                    d = Mathf.Min(d, Parca(x, y, 0.25f, 0.56f, 0.54f, 0.56f));
                    return Mathf.Min(halka, d - 0.052f);
                }
                case Simge.Yildiz:
                {
                    // beş köşeli dolu yıldız (köşeler hafif düzensiz: keçeli kalemle doldurulmuş)
                    const int kose = 10;
                    float enYakin = 10f;
                    bool icinde = false;
                    float ox = 0f, oy = 0f, ilkX = 0f, ilkY = 0f;
                    for (int i = 0; i <= kose; i++)
                    {
                        float px, py;
                        if (i == kose) { px = ilkX; py = ilkY; }
                        else
                        {
                            float r = i % 2 == 0 ? 0.47f - 0.03f * Karma(i + 1, 2.117f) : 0.205f + 0.02f * Karma(i + 4, 6.113f);
                            float aci = (-90f + 36f * i) * Mathf.Deg2Rad;
                            px = 0.5f + r * Mathf.Cos(aci);
                            py = 0.53f + r * Mathf.Sin(aci);
                            if (i == 0) { ilkX = px; ilkY = py; }
                        }
                        if (i > 0)
                        {
                            enYakin = Mathf.Min(enYakin, Parca(x, y, ox, oy, px, py));
                            if ((oy > y) != (py > y) && x < ox + (px - ox) * (y - oy) / (py - oy)) icinde = !icinde;
                        }
                        ox = px;
                        oy = py;
                    }
                    return icinde ? -enYakin : enYakin;
                }
                default:
                    return Mathf.Sqrt((x - 0.5f) * (x - 0.5f) + (y - 0.5f) * (y - 0.5f)) - 0.42f;
            }
        }

        /// <summary>Noktanın (a → b) doğru parçasına uzaklığı.</summary>
        static float Parca(float x, float y, float ax, float ay, float bx, float by)
        {
            float dx = bx - ax, dy = by - ay, l2 = dx * dx + dy * dy;
            float t = l2 > 1e-9f ? Mathf.Clamp01(((x - ax) * dx + (y - ay) * dy) / l2) : 0f;
            float ex = x - (ax + t * dx), ey = y - (ay + t * dy);
            return Mathf.Sqrt(ex * ex + ey * ey);
        }

        /// <summary>Noktanın, sağ yanında ±acik derecelik boşluk bırakılmış çembere ("C" biçimi) uzaklığı.</summary>
        static float Yay(float x, float y, float cx, float cy, float r, float acik)
        {
            float dx = x - cx, dy = y - cy;
            float aci = Mathf.Abs(Mathf.Atan2(dy, dx)) * Mathf.Rad2Deg;   // 0 = sağ; yukarı / aşağı simetrik
            if (aci >= acik) return Mathf.Abs(Mathf.Sqrt(dx * dx + dy * dy) - r);
            float ux = cx + r * Mathf.Cos(acik * Mathf.Deg2Rad), uy = r * Mathf.Sin(acik * Mathf.Deg2Rad);
            float ex = x - ux, ey = Mathf.Abs(dy) - uy;
            return Mathf.Sqrt(ex * ex + ey * ey);
        }
    }
}
