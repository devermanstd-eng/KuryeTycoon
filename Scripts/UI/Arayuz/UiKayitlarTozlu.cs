using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Boş kayıt yuvasının kâğıdının sağ üst köşesindeki küçük örümcek ağı (Painter2D; render yok). Köşeden yelpaze gibi açılan
    /// birkaç taşıyıcı iplik, aralarında köşeye doğru sarkan halka iplikleri (birkaçı kopuk), ucunda toz topağı olan bir sarkan
    /// iplik. İplikler açık renk; kâğıtta seçilsin diye altlarında çok soluk koyu bir iz. Dizilişi yuvaya bağlı sabit sözde
    /// rastgele: her açılışta aynı ağ. Durağan (her kare çizilmez); toz kalkarken saydamlığı ve kayması GameUI'den yazılır.
    /// </summary>
    public class KytAgCizim : VisualElement
    {
        const int Tasiyici = 6, Halka = 5;
        static readonly Color Iplik = new Color(0.86f, 0.84f, 0.80f, 1f), Iz = new Color(0.20f, 0.16f, 0.12f, 1f);
        /// <summary>Toon: iplik düz beyaz-lavanta, iz lacivert; çizgiler biraz daha belirgin (soluk yarı saydam yerine düz çizgi).</summary>
        static readonly Color IplikToon = new Color(0.96f, 0.96f, 1f, 1f), IzToon = new Color(0.16f, 0.14f, 0.36f, 1f);

        readonly float[] aci = new float[Tasiyici], boy = new float[Tasiyici];
        readonly float[,] halkaYer = new float[Halka, Tasiyici];
        readonly float[,] sarkma = new float[Halka, Tasiyici];
        readonly bool[,] kopuk = new bool[Halka, Tasiyici];
        readonly int sarkanTasiyici;
        readonly float sarkanYer, sarkanBoy;

        public KytAgCizim(int tohum)
        {
            pickingMode = PickingMode.Ignore;
            AddToClassList("kyt-ag");
            var rs = new System.Random(4099 * (tohum + 1) + 17);
            float R() => (float)rs.NextDouble();
            for (int i = 0; i < Tasiyici; i++)
            {
                // 0: üst kenar boyunca sola, 90°: sağ kenar boyunca aşağı; uçtakiler kenara yakın ama üstünde değil
                aci[i] = Mathf.Lerp(5f, 85f, (i + (i == 0 || i == Tasiyici - 1 ? 0.5f : R())) / Tasiyici) * Mathf.Deg2Rad;
                boy[i] = 0.70f + 0.30f * R();
            }
            for (int h = 0; h < Halka; h++)
                for (int i = 0; i < Tasiyici; i++)
                {
                    halkaYer[h, i] = Mathf.Clamp01((h + 1f) / (Halka + 0.6f) + (R() - 0.5f) * 0.05f);
                    sarkma[h, i] = 0.10f + 0.14f * R();
                    kopuk[h, i] = R() < (h >= Halka - 2 ? 0.30f : 0.12f);   // dış halkalar daha yırtık
                }
            sarkanTasiyici = 1 + rs.Next(Tasiyici - 2);
            sarkanYer = 0.55f + 0.3f * R();
            sarkanBoy = 0.10f + 0.08f * R();
            generateVisualContent += Ciz;
        }

        void Ciz(MeshGenerationContext mgc)
        {
            var r = contentRect;
            if (!(r.width > 12f) || !(r.height > 12f)) return;
            float yari = Mathf.Min(r.width, r.height);
            var kose = new Vector2(r.xMax, r.yMin);
            var p = mgc.painter2D;
            p.lineCap = LineCap.Round;
            p.lineJoin = LineJoin.Round;

            Vector2 Uc(int i, float t) => kose + new Vector2(-Mathf.Cos(aci[i]), Mathf.Sin(aci[i])) * (yari * boy[i] * t);

            // iki geçiş: önce soluk koyu iz (yarım piksel aşağıda), sonra açık iplik
            for (int gecis = 0; gecis < 2; gecis++)
            {
                var kay = gecis == 0 ? new Vector2(0.4f, 0.8f) : Vector2.zero;
                bool toon = KayitlarSahneGorselleri.Toon;
                Color c = gecis == 0 ? (toon ? IzToon : Iz) : (toon ? IplikToon : Iplik);
                float guc = gecis == 0 ? 0.12f : 0.32f;   // ağ ince ve soluk: parlak beyaz çizgiler yapay duruyordu
                if (toon) guc = gecis == 0 ? 0.34f : 0.80f;   // toon: düz, okunur çizgi (iz lacivert gölge gibi)

                p.lineWidth = 0.6f;
                p.strokeColor = new Color(c.r, c.g, c.b, 0.62f * guc);
                for (int i = 0; i < Tasiyici; i++)
                {
                    p.BeginPath();
                    p.MoveTo(kose + kay);
                    p.LineTo(Uc(i, 1f) + kay);
                    p.Stroke();
                }
                p.lineWidth = 0.5f;
                for (int h = 0; h < Halka; h++)
                    for (int i = 0; i < Tasiyici - 1; i++)
                    {
                        if (kopuk[h, i]) continue;
                        Vector2 a = Uc(i, halkaYer[h, i]), b = Uc(i + 1, halkaYer[h, i + 1]);
                        Vector2 orta = (a + b) * 0.5f;
                        Vector2 denetim = orta + (kose - orta) * sarkma[h, i];   // halka iplikleri köşeye doğru sarkar
                        p.strokeColor = new Color(c.r, c.g, c.b, (0.50f - 0.05f * h) * guc);
                        p.BeginPath();
                        p.MoveTo(a + kay);
                        p.QuadraticCurveTo(denetim + kay, b + kay);
                        p.Stroke();
                    }
                // sarkan iplik ve ucundaki toz topağı
                Vector2 s0 = Uc(sarkanTasiyici, sarkanYer), s1 = s0 + new Vector2(-yari * 0.02f, yari * sarkanBoy);
                p.strokeColor = new Color(c.r, c.g, c.b, 0.45f * guc);
                p.BeginPath();
                p.MoveTo(s0 + kay);
                p.LineTo(s1 + kay);
                p.Stroke();
                p.fillColor = gecis == 0 ? new Color(Iz.r, Iz.g, Iz.b, 0.10f) : new Color(0.62f, 0.58f, 0.52f, 0.55f);
                p.BeginPath();
                p.Arc(s1 + kay, Mathf.Max(1.2f, yari * 0.014f), 0f, 360f);
                p.Fill();
            }
        }
    }

    /// <summary>
    /// Kayıtlı oyunlar ekranı: boş yuvanın tozu (UiKayitlarSahne.cs çağırır: KytKur, KytTozKur, KytUcur, KytSifirla).
    ///  • Boş yuvanın kâğıdının üstünde yarı saydam bir toz tabakası (koddan üretilen doku: kenarlarda ve köşelerde daha yoğun,
    ///    lekeli, birkaç tüy / zerre) ve sağ üst köşede küçük bir örümcek ağı (KytAgCizim). İkisi de kartın çocuğu: kartla
    ///    birlikte ölçeklenir, fare üstündeyken panoyla birlikte öne gelir, ışık kapalıyken örtünün altında kararır; tıklamayı
    ///    geçirir ("+ Yeni şirket kur" tıklanır kalır).
    ///  • "+ Yeni şirket kur"a basılınca toz KALKAR: tabaka ve ağ söner, kâğıdın üstünden toz zerreleri ve birkaç yumuşak toz
    ///    bulutu dışarı doğru savrulup dağılır (KytSure sn), sonra şirket kurulumuna geçilir. Zerreler tuvalin üstündeki ayrı
    ///    bir kaptadır (kartın dışına taşabilsinler). Grafik kalitesi Düşük'ken zerrelerin yarısı.
    ///  • Tozu kalkan yuva o oturumda temiz kalır (kurulumdan geri dönülürse yeniden tozlanmaz); içinde kayıt görülen yuva da
    ///    temiz sayılır (yeni kurulmuş ya da o oturumda silinmiş yuvada toz olmaz). Oyun yeniden açılınca boş yuvalar yine tozlu.
    ///    Durum statik; kayda girmez, kayıt dosyalarına dokunmaz.
    /// Görünüm: Resources/UI/Arayuz/KayitlarSahne.uss ("kyt-").
    /// </summary>
    public partial class GameUI
    {
        const int KytTaneAdet = 46, KytBulutAdet = 6;
        /// <summary>Toz kalkma animasyonunun süresi (sn): bitince şirket kurulumuna geçilir.</summary>
        const float KytSure = 0.62f;

        /// <summary>Bu oturumda tozu kalkmış / içinde kayıt görülmüş yuvalar.</summary>
        static readonly bool[] kytTemiz = new bool[SaveSystem.SlotCount];
        static Texture2D kytDoku;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void KytOyunBasi() { Array.Clear(kytTemiz, 0, kytTemiz.Length); kytDoku = null; kytDokuToon = null; }

        /// <summary>Uçan bir zerrenin / bulutun başlangıç yeri (tuval px), hızı (px / sn), ömrü (sn), gecikmesi, boyu ve saydamlığı.</summary>
        struct KytTane { public Vector2 yer, hiz; public float omur, gecikme, boy, alfa, faz; }

        VisualElement kytKap;
        readonly List<VisualElement> kytTaneEl = new List<VisualElement>(), kytBulutEl = new List<VisualElement>();
        readonly KytTane[] kytTaneler = new KytTane[KytTaneAdet], kytBulutlar = new KytTane[KytBulutAdet];
        readonly VisualElement[] kytTabaka = new VisualElement[SaveSystem.SlotCount], kytAg = new VisualElement[SaveSystem.SlotCount];
        int kytUcan = -1, kytGorunenTane;
        float kytBas;

        /// <summary>
        /// Toz tabakasının dokusu (bir kez, koddan): gri-kahve ince örtü; kenarlara ve köşelere doğru yoğunlaşır, bulut bulut
        /// lekelidir, üstünde seyrek koyu zerreler ve birkaç kısa tüy vardır. Kâğıda gerilir (stretch-to-fill).
        /// </summary>
        static Texture2D KytDoku(bool toon = false)
        {
            if (toon)
            {
                // toon: aynı toz deseni, alfası düz kademelere indirilmiş (sert sınırlı lekeler), rengi lavanta-gri
                if (kytDokuToon != null) return kytDokuToon;
                kytDokuToon = KytDokuUret(true);
                return kytDokuToon;
            }
            if (kytDoku != null) return kytDoku;
            kytDoku = KytDokuUret(false);
            return kytDoku;
        }

        static Texture2D kytDokuToon;

        static Texture2D KytDokuUret(bool toon)
        {
            const int w = 128, h = 192;
            var doku = new Texture2D(w, h, TextureFormat.RGBA32, false)
            {
                name = toon ? "Kayitlar_toz_toon" : "Kayitlar_toz",   // dil:yok
                wrapMode = TextureWrapMode.Clamp,
                filterMode = FilterMode.Bilinear,
                hideFlags = HideFlags.DontSave,
            };
            var px = new Color32[w * h];
            var alfa = new float[w * h];
            var koyu = new float[w * h];
            for (int y = 0; y < h; y++)
                for (int x = 0; x < w; x++)
                {
                    float u = x / (float)(w - 1), v = y / (float)(h - 1);
                    float kenar = Mathf.Max(Mathf.Abs(u - 0.5f), Mathf.Abs(v - 0.5f)) * 2f;
                    kenar = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.52f, 1f, kenar));
                    float kose = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.55f, 1f, Mathf.Abs(u - 0.5f) * 2f)) * Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.55f, 1f, Mathf.Abs(v - 0.5f) * 2f));
                    float leke = Mathf.PerlinNoise(u * 3.6f + 3.1f, v * 5.2f + 7.7f);
                    float leke2 = Mathf.PerlinNoise(u * 9.0f + 11.3f, v * 13.0f + 1.9f);
                    float ince = Mathf.PerlinNoise(u * 41f + 5.5f, v * 61f + 2.5f);
                    float a = 0.07f + 0.15f * leke * leke + 0.06f * leke2 + 0.17f * kenar * (0.45f + 0.55f * leke2) + 0.14f * kose + 0.05f * (ince - 0.5f);
                    alfa[y * w + x] = Mathf.Clamp(a, 0f, 0.52f);
                }
            // seyrek zerreler ve kısa tüyler (sabit tohum: her açılışta aynı)
            var rs = new System.Random(90211);
            for (int k = 0; k < 150; k++)
            {
                int x = rs.Next(w), y = rs.Next(h);
                float g = 0.25f + 0.55f * (float)rs.NextDouble();
                koyu[y * w + x] = Mathf.Max(koyu[y * w + x], g);
                if (rs.Next(4) == 0 && x + 1 < w) koyu[y * w + x + 1] = Mathf.Max(koyu[y * w + x + 1], g * 0.6f);
            }
            for (int k = 0; k < 9; k++)
            {
                float x = rs.Next(w), y = rs.Next(h), ac = (float)rs.NextDouble() * 6.28f, egri = ((float)rs.NextDouble() - 0.5f) * 0.5f;
                int uzun = 5 + rs.Next(9);
                for (int s = 0; s < uzun; s++)
                {
                    int ix = Mathf.RoundToInt(x), iy = Mathf.RoundToInt(y);
                    if (ix >= 0 && ix < w && iy >= 0 && iy < h) koyu[iy * w + ix] = Mathf.Max(koyu[iy * w + ix], 0.42f);
                    x += Mathf.Cos(ac); y += Mathf.Sin(ac); ac += egri;
                }
            }
            for (int i = 0; i < px.Length; i++)
            {
                float k = koyu[i];
                // örtü: gri-kahve; zerre / tüy: daha koyu ve daha opak
                float r = Mathf.Lerp(166f, 96f, k), g = Mathf.Lerp(156f, 86f, k), b = Mathf.Lerp(140f, 72f, k);
                float a = Mathf.Clamp01(alfa[i] + k * 0.42f);
                if (toon)
                {
                    // düz kademeler: örtü üç kademe (0,10 / 0,22 / 0,34), zerre ve tüy tek koyu kademe; renk lavanta-gri / lacivert
                    bool zerre = k > 0.2f;
                    a = zerre ? 0.62f : alfa[i] < 0.16f ? 0.10f : alfa[i] < 0.30f ? 0.22f : 0.34f;
                    r = zerre ? 70f : 150f; g = zerre ? 64f : 146f; b = zerre ? 118f : 196f;
                }
                px[i] = new Color32((byte)r, (byte)g, (byte)b, (byte)Mathf.RoundToInt(a * 255f));
            }
            doku.SetPixels32(px);
            doku.Apply(false, true);
            return doku;
        }

        /// <summary>KysEkranKur'dan (kartların kabından sonra): uçan zerrelerin kabı ve adım. Kap kartların üstünde, karanlık
        /// örtünün altında kalır (KycYerles örtüyü ve anahtar tıklama alanlarını öne alır).</summary>
        void KytKur()
        {
            kytKap = null;
            kytTaneEl.Clear();
            kytBulutEl.Clear();
            Array.Clear(kytTabaka, 0, kytTabaka.Length);
            Array.Clear(kytAg, 0, kytAg.Length);
            kytUcan = -1;
            if (!kysAktif || kysTuval == null || kysKok == null) return;
            kytKap = U.Gecirgen(kysTuval, "kyt-kap");
            var pus = kysToon ? KycToonDisk() : AnaMenuGaraj.Pus;   // toon: toz bulutu düz, sert kenarlı disk
            for (int i = 0; i < KytBulutAdet; i++) kytBulutEl.Add(ScLeke(kytKap, "kyt-bulut", pus, kysToon ? new Color(0.78f, 0.76f, 0.94f) : new Color(0.80f, 0.75f, 0.66f)));
            for (int i = 0; i < KytTaneAdet; i++) kytTaneEl.Add(U.Gecirgen(kytKap, "kyt-tane"));
            kysKok.schedule.Execute(KytCanlandir).Every(16);
        }

        /// <summary>
        /// KysKartlar'dan, kartlar yeniden kurulmadan önce: eski kartların toz öğeleri kartlarla birlikte gitti. İçinde kayıt
        /// olan yuva temiz sayılır (o oturumda silinse de hemen tozlanmaz).
        /// </summary>
        void KytKartlarBasi()
        {
            Array.Clear(kytTabaka, 0, kytTabaka.Length);
            Array.Clear(kytAg, 0, kytAg.Length);
            for (int i = 0; i < SaveSystem.SlotCount; i++)
                if (slotSaves[i] != null) kytTemiz[i] = true;
        }

        /// <summary>KysBosKart'tan (iskelet kurulduktan sonra): boş yuvanın kâğıdına toz tabakasını ve köşedeki ağı koyar.
        /// Yuva temizse (tozu kalktı / kalkıyor) hiçbir şey koymaz.</summary>
        void KytTozKur(int slot)
        {
            if (slot < 0 || slot >= SaveSystem.SlotCount || kytTemiz[slot] || kytUcan == slot) return;
            var kart = kysKartlar[slot];
            if (kart == null) return;
            var tabaka = U.Gecirgen(kart, "kyt-tabaka");
            tabaka.style.backgroundImage = new StyleBackground(KytDoku(kysToon));
            kytTabaka[slot] = tabaka;
            // u274: köşedeki örümcek ağı kaldırıldı (Erman beğenmedi); KytAgCizim sınıfı yerinde, istenirse geri açılır
            kytAg[slot] = null;
        }

        /// <summary>
        /// "+ Yeni şirket kur"dan: yuva tozluysa tozu kaldırmaya başlar ve true döner (kurulum ekranına animasyon bitince
        /// KytCanlandir geçer); toz zaten kalkıyorsa da true (ikinci tık yutulur). Yuva temizse false: çağıran hemen geçer.
        /// </summary>
        bool KytUcur(int slot)
        {
            if (kytUcan >= 0) return true;
            if (slot < 0 || slot >= SaveSystem.SlotCount || kytTemiz[slot] || kytTabaka[slot] == null) return false;
            if (kytKap == null || kysYer == null || kysDg < 2f || kysDy < 2f) return false;
            var k = kysYer.yuvalar[slot];
            float x0 = k.x0 * kysDg, y0 = k.y0 * kysDy, g = (k.x1 - k.x0) * kysDg, y = (k.y1 - k.y0) * kysDy;
            float olcek = g / 369f;   // 1080p'de kâğıdın eni: hızlar ve boylar kâğıtla birlikte ölçeklenir
            var orta = new Vector2(x0 + g * 0.5f, y0 + y * 0.55f);
            var rs = new System.Random(Environment.TickCount);
            float R() => (float)rs.NextDouble();
            for (int i = 0; i < KytTaneAdet; i++)
            {
                var yer = new Vector2(x0 + g * R(), y0 + y * (0.04f + 0.94f * R()));
                Vector2 yon = yer - orta;
                yon = yon.sqrMagnitude > 1f ? yon.normalized : new Vector2(0f, -1f);
                yon = (yon + new Vector2((R() - 0.5f) * 0.9f, -0.35f - 0.5f * R())).normalized;   // dışarı ve biraz yukarı
                kytTaneler[i] = new KytTane
                {
                    yer = yer, hiz = yon * (170f + 430f * R()) * olcek, omur = 0.34f + 0.26f * R(), gecikme = 0.07f * R(),
                    boy = (1.6f + 2.8f * R() * R()) * Mathf.Max(0.7f, olcek), alfa = 0.45f + 0.45f * R(), faz = R() * 6.28f,
                };
            }
            for (int i = 0; i < KytBulutAdet; i++)
            {
                var yer = new Vector2(x0 + g * (0.15f + 0.7f * R()), y0 + y * (0.15f + 0.7f * R()));
                Vector2 yon = (yer - orta).normalized + new Vector2((R() - 0.5f) * 0.5f, -0.45f);
                kytBulutlar[i] = new KytTane
                {
                    yer = yer, hiz = yon * (60f + 90f * R()) * olcek, omur = 0.48f + 0.14f * R(), gecikme = 0.05f * R(),
                    boy = g * (0.34f + 0.26f * R()), alfa = 0.20f + 0.12f * R(), faz = R() * 6.28f,
                };
            }
            kytGorunenTane = ScDusuk ? KytTaneAdet / 2 : KytTaneAdet;
            kytUcan = slot;
            kytBas = Time.unscaledTime;
            return true;
        }

        /// <summary>Her ~16 ms; yalnız toz kalkarken iş yapar.</summary>
        void KytCanlandir()
        {
            if (kytUcan < 0) return;
            // ekran kapandıysa (Esc, ana menü) animasyon kesilir; kurulum ekranına zorla geçilmez
            if (!kysAktif || kytKap == null || anaEkran != AnaEkran.Kayitlar) { KytUcusBitir(false); return; }
            float t = Time.unscaledTime - kytBas;

            // tabaka ve ağ: hızla söner; ağ rüzgârla savrulur gibi biraz kayar ve döner
            float sonme = 1f - Mathf.SmoothStep(0f, 1f, t / (KytSure * 0.55f));
            var tabaka = kytTabaka[kytUcan];
            if (tabaka != null) tabaka.style.opacity = sonme;
            var ag = kytAg[kytUcan];
            if (ag != null)
            {
                float u = Mathf.Clamp01(t / (KytSure * 0.7f));
                ag.style.opacity = 1f - Mathf.SmoothStep(0f, 1f, u);
                ag.style.translate = new Translate(14f * u, -10f * u);
                ag.style.rotate = new Rotate(new Angle(7f * u, AngleUnit.Degree));
            }

            for (int i = 0; i < kytTaneEl.Count; i++)
            {
                var el = kytTaneEl[i];
                if (i >= kytGorunenTane) { ScOpak(el, 0f); continue; }
                KytTaneYaz(el, kytTaneler[i], t, false);
            }
            for (int i = 0; i < kytBulutEl.Count; i++) KytTaneYaz(kytBulutEl[i], kytBulutlar[i], t, true);

            if (t >= KytSure) KytUcusBitir(true);
        }

        /// <summary>
        /// Bir zerrenin / bulutun o anki yeri ve saydamlığı. Hız havada hızla sönümlenir (zerre fırlar, sonra asılı kalır gibi
        /// süzülür), hafifçe yalpalar; ömrünün sonuna doğru söner. Bulut ayrıca büyür.
        /// </summary>
        static void KytTaneYaz(VisualElement el, KytTane z, float t, bool bulut)
        {
            float s = t - z.gecikme;
            if (s <= 0f || z.omur <= 0f) { ScOpak(el, 0f); return; }
            float u = Mathf.Clamp01(s / z.omur);
            const float surtunme = 5.5f;
            float yol = (1f - Mathf.Exp(-surtunme * s)) / surtunme;   // sönümlü hızın aldığı yol (sn cinsinden)
            Vector2 p = z.yer + z.hiz * yol;
            p.x += Mathf.Sin(s * 9f + z.faz) * (bulut ? 0f : 3f) * u;
            p.y -= (bulut ? 10f : 22f) * s;   // hafifçe yükselir
            float boy = bulut ? z.boy * (0.55f + 0.9f * u) : z.boy;
            el.style.width = boy;
            el.style.height = boy;
            el.style.translate = new Translate(p.x - boy * 0.5f, p.y - boy * 0.5f);
            float gir = Mathf.Clamp01(s / 0.06f);
            ScOpak(el, z.alfa * gir * (1f - Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.35f, 1f, u))));
        }

        /// <summary>Toz kalktı (ya da ekran kapandı): zerreler gizlenir, yuva temiz sayılır; gec: şirket kurulumuna geç.</summary>
        void KytUcusBitir(bool gec)
        {
            int slot = kytUcan;
            kytUcan = -1;
            foreach (var el in kytTaneEl) ScOpak(el, 0f);
            foreach (var el in kytBulutEl) ScOpak(el, 0f);
            if (slot >= 0 && slot < SaveSystem.SlotCount)
            {
                kytTemiz[slot] = true;
                kytTabaka[slot]?.RemoveFromHierarchy();
                kytAg[slot]?.RemoveFromHierarchy();
                kytTabaka[slot] = kytAg[slot] = null;
            }
            if (gec && kysAktif && anaEkran == AnaEkran.Kayitlar) AnaEkranaGec(AnaEkran.Kurulum);
        }

        /// <summary>KysSifirla'dan: öğeler ekranla birlikte gitti (kytTemiz statik: oturum boyunca hatırlanır).</summary>
        void KytSifirla()
        {
            kytKap = null;
            kytTaneEl.Clear();
            kytBulutEl.Clear();
            Array.Clear(kytTabaka, 0, kytTabaka.Length);
            Array.Clear(kytAg, 0, kytAg.Length);
            kytUcan = -1;
        }
    }
}
