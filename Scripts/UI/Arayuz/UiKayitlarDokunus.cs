using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Kayıtlı oyunlar sahnesinde duvardaki kasketin katmanı (yerlesim.json &gt; canli &gt; sapka; Tools/Blender/kayitlar_sahne.py
    /// &gt; kys_sapka_alani): sapka_arka.png ve sapka_katman.png'nin resimdeki dikdörtgeni (x0..y1), askıdaki dönme noktası
    /// (px, py), tıklama alanı (tx0..ty1: kasketin kendisi) ve askının derinliğinde 1 metrenin resim genişliğine oranı (m). 0–1.
    /// </summary>
    [Serializable]
    public class KycSapka
    {
        public float x0, y0, x1, y1, px, py, tx0, ty0, tx1, ty1, m;
        public bool Gecerli => x1 - x0 > 0.005f && y1 - y0 > 0.005f && tx1 - tx0 > 0.002f && ty1 - ty0 > 0.002f;
    }

    /// <summary>
    /// Panodaki iğneli kâğıtların (notlar, fişler) alt kenarının hafifçe kalkıp inmesi: kâğıt ağ (mesh) olarak eğilir, dokusu sahne
    /// resminin o bölgesi (render'daki kâğıdın kendisi). Takvim köşesindeki kıvrımın (UiKayitlarKivrim.cs) küçük kardeşi:
    ///  • Kâğıt iğnenin hemen altından (boyunun ~%32'si) menteşe gibi eğilir; eğim uca doğru artar (θ = Θ · f^1,5). Kamera karşıdan
    ///    baktığı için kalkan kısım kısalır: alt kenar birkaç piksel yukarı çekilir.
    ///  • Altında kalan şerit (kâğıdın kalkınca açtığı yer) gölgede: kâğıdın sahnedeki hâli uca doğru koyulaşır; alt kenarın
    ///    altına, panoya yumuşak bir gölge düşer (ışık üstten ve hafif soldan: aşağı, biraz sağa). Kalkan yüz uca doğru hafif
    ///    aydınlanır (ışığa döner), menteşede çok hafif bir kırışık gölgesi.
    ///  • Fişin sağı yandaki fişin altındaysa (sag &lt; 1) yalnız görünen kısmı eğilir.
    /// Bütün kâğıtlar tek öğede, sırayla (öndeki kâğıt sonra) çizilir; kalkma 0 olan kâğıt çizilmez (sahne render'daki hâliyle).
    /// </summary>
    public class KdkNotlarEl : VisualElement
    {
        /// <summary>Menteşeden uca şerit sayısı ve kâğıdın eninde bölme sayısı.</summary>
        public const int N = 8, M = 4;
        /// <summary>Tam kalkmada uçtaki eğim (radyan; ~31°) ve menteşenin kâğıdın üstünden uzaklığı (boya oran: iğnenin altı).</summary>
        public const float AciEnCok = 0.55f, Mentese = 0.32f;

        /// <summary>Bir kâğıt (tuval pikseli): merkez, yerel eksenler (ux sağa, uy aşağı; kâğıdın eğimiyle), en, boy, sağdan görünen
        /// oran, kalkma (0–1). p / h: menteşeden s kadar ötedeki noktanın görünen uzaklığı ve kâğıttan yüksekliği (Profil yazar).</summary>
        public class Not
        {
            public Vector2 c, ux = Vector2.right, uy = Vector2.up;
            public float g, b, sag = 1f, kalk;
            /// <summary>u316: solu altında kaldığı öndeki kâğıt (yerleşimde arkada = 1; KdkGorunenKenar bulur; null: tam en). Render'da
            /// kasa fişi dükkân fişinin ÜSTÜNDE: dükkân fişi kalkınca kasanın parçasını da kaldırıp üst üste bindiriyordu.</summary>
            public Not onde;
            /// <summary>Kâğıdın yerel ly yüksekliğinde görünen sağ kenarı (yerel x; sabit sag oranı).</summary>
            public float Xb(float ly) => -g * 0.5f + g * Mathf.Clamp(sag, 0.2f, 1f);
            /// <summary>Kâğıdın yerel ly yüksekliğinde görünen sol kenarı (yerel x): öndeki kâğıdın eğik sağ kenarı, 1,5 px pay;
            /// öndekinin boyunun dışında kâğıdın kendi sol kenarı.</summary>
            public float Xa(float ly)
            {
                float sol = -g * 0.5f;
                if (onde == null) return sol;
                float dLy = Vector2.Dot(onde.uy, uy);
                if (Mathf.Abs(dLy) < 0.2f) return sol;
                Vector2 p0 = onde.c + onde.ux * (onde.g * 0.5f);
                float t = (ly - Vector2.Dot(p0 - c, uy)) / dLy;
                if (t < -onde.b * 0.5f - 2f || t > onde.b * 0.5f + 2f) return sol;
                return Mathf.Clamp(Vector2.Dot(p0 + onde.uy * t - c, ux) + 1.5f, sol, sol + g * 0.8f);
            }
            public readonly float[] p = new float[N + 1], h = new float[N + 1];
            public float yh, L;
        }

        public Texture2D doku;
        /// <summary>Tuvalin boyu (px): doku koordinatı = x / dg, 1 − y / dy (öğe tuvalin sol üst köşesinde, tuval boyunda).</summary>
        public float dg = 1f, dy = 1f;
        public bool toon;
        public readonly List<Not> notlar = new List<Not>();
        readonly List<Vertex> kv = new List<Vertex>(96);
        readonly List<ushort> ki = new List<ushort>(384);

        public KdkNotlarEl()
        {
            pickingMode = PickingMode.Ignore;
            style.position = Position.Absolute;
            style.left = 0f;
            style.top = 0f;
            generateVisualContent += Ciz;
        }

        public void Yenile() => MarkDirtyRepaint();

        /// <summary>Kâğıdın kesiti (kalkmaya göre): menteşenin yeri (yh: merkezden, aşağı +), eğilen boy (L), p ve h örnekleri.</summary>
        public static void Profil(Not n)
        {
            n.yh = -n.b * 0.5f + n.b * Mentese;
            n.L = n.b * 0.5f - n.yh;
            float aci = Mathf.Clamp01(n.kalk) * AciEnCok, adim = n.L / N;
            n.p[0] = 0f;
            n.h[0] = 0f;
            for (int i = 1; i <= N; i++)
            {
                float f = (i - 0.5f) / N, th = aci * Mathf.Pow(f, 1.5f);
                n.p[i] = n.p[i - 1] + Mathf.Cos(th) * adim;
                n.h[i] = n.h[i - 1] + Mathf.Sin(th) * adim;
            }
        }

        /// <summary>Kâğıdın yerel y'sinin (merkezden, aşağı +) eğildikten sonraki yeri (menteşenin üstü yerinde kalır).</summary>
        public static float Esle(Not n, float ly)
        {
            if (ly <= n.yh || n.L <= 0f) return ly;
            float s = Mathf.Min(ly - n.yh, n.L) / n.L * N;
            int i = Mathf.Min(N - 1, Mathf.FloorToInt(s));
            float t = s - i, e = n.yh + Mathf.Lerp(n.p[i], n.p[i + 1], t);
            return ly > n.yh + n.L ? e + (ly - n.yh - n.L) : e;
        }

        static Color32 Gri(float ton, float alfa = 1f)
        {
            byte c = (byte)Mathf.RoundToInt(Mathf.Clamp01(ton) * 255f);
            return new Color32(c, c, c, (byte)Mathf.RoundToInt(Mathf.Clamp01(alfa) * 255f));
        }

        Vector2 Yer(Not n, float lx, float ly) => n.c + n.ux * lx + n.uy * ly;

        void Ekle(Vector2 yer, Vector2 asil, Color32 renk)
        {
            kv.Add(new Vertex
            {
                position = new Vector3(yer.x, yer.y, Vertex.nearZ),
                tint = renk,
                uv = new Vector2(asil.x / dg, 1f - asil.y / dy),
            });
        }

        /// <summary>Üçgen; köşe sırası ekranda saat yönü olacak biçimde düzeltilir (y aşağı).</summary>
        void Ucgen(int a, int b, int c)
        {
            Vector3 A = kv[a].position, B = kv[b].position, C = kv[c].position;
            float capraz = (B.x - A.x) * (C.y - A.y) - (B.y - A.y) * (C.x - A.x);
            ki.Add((ushort)a);
            if (capraz >= 0f) { ki.Add((ushort)b); ki.Add((ushort)c); }
            else { ki.Add((ushort)c); ki.Add((ushort)b); }
        }

        /// <summary>Satır satır dizilmiş köşelerden (satır başına 'sutun' köşe) ızgara üçgenleri.</summary>
        void Izgara(int satir, int sutun)
        {
            for (int i = 0; i < satir - 1; i++)
                for (int j = 0; j < sutun - 1; j++)
                {
                    int a0 = i * sutun + j, b0 = a0 + sutun;
                    Ucgen(a0, a0 + 1, b0 + 1);
                    Ucgen(a0, b0 + 1, b0);
                }
        }

        void Yaz(MeshGenerationContext mgc, Texture2D d)
        {
            if (kv.Count >= 3 && ki.Count >= 3)
            {
                var md = mgc.Allocate(kv.Count, ki.Count, d);
                for (int i = 0; i < kv.Count; i++) md.SetNextVertex(kv[i]);
                for (int i = 0; i < ki.Count; i++) md.SetNextIndex(ki[i]);
            }
            kv.Clear();
            ki.Clear();
        }

        void Ciz(MeshGenerationContext mgc)
        {
            if (doku == null || dg < 2f || dy < 2f) return;
            foreach (var n in notlar)
                if (n != null && n.kalk > 0.002f && n.g > 2f && n.b > 2f) NotCiz(mgc, n);
        }

        void NotCiz(MeshGenerationContext mgc, Not n)
        {
            float k = Mathf.Clamp01(n.kalk);
            Profil(n);
            float xa = n.Xa(n.b * 0.5f), xb = n.Xb(n.b * 0.5f), alt = n.b * 0.5f;   // alt kenarda (gölge); satırlar Xa / Xb(ly)
            bool tam = n.sag >= 0.999f;
            kv.Clear();
            ki.Clear();

            // 1) altta kalan yer: kâğıdın sahnedeki hâli, uca doğru gölgede (kalkan kâğıdın altı)
            float koyu = (toon ? 0.42f : 0.50f) * k;
            // u314: satır satır (görünen sağ kenar yüksekliğe göre değişebilir: Xb)
            for (int i = 0; i <= N; i++)
            {
                float f = (float)i / N, ly = n.yh + n.L * f, xr = n.Xb(ly), xl = n.Xa(ly);
                Ekle(Yer(n, xl, ly), Yer(n, xl, ly), Gri(1f - koyu * f));
                Ekle(Yer(n, xr, ly), Yer(n, xr, ly), Gri(1f - koyu * f));
            }
            Izgara(N + 1, 2);
            Yaz(mgc, doku);

            // 2) panoya düşen gölge: alt kenarın altında yumuşak şerit (aşağı, biraz sağa); yanlarda saçak
            float sh = n.h[N] * 0.5f + 0.6f, ga = (toon ? 0.30f : 0.34f) * k;
            Color32 gr = toon ? new Color32(34, 28, 52, 255) : new Color32(0, 0, 0, 255);
            Vector2 kay = n.ux * (sh * 0.3f);
            float[] xs = { xa - 1.5f, xa + 1.2f, xb - (tam ? 1.2f : 0f), xb + (tam ? 1.5f : 0f) };
            for (int r = 0; r < 2; r++)
                for (int j = 0; j < 4; j++)
                {
                    float a = r == 1 || j == 0 || (j == 3 && tam) ? 0f : ga;
                    Vector2 y = r == 0 ? Yer(n, xs[j], alt - 0.5f) : Yer(n, xs[j], alt + sh) + kay;
                    gr.a = (byte)Mathf.RoundToInt(a * 255f);
                    Ekle(y, y, gr);
                }
            Izgara(2, 4);
            Yaz(mgc, null);

            // 3) kalkan yüz: satırlar menteşeye paralel, her satır görünen yerine (p) çekilir, dokusu düzkenki yerinden. Menteşenin
            //    yanında çok hafif kırışık gölgesi; iki yanda (görünen kenarlarda) ve altta 0,8 px saydam saçak.
            int S = M + 3;
            for (int i = 0; i <= N + 1; i++)
            {
                bool sacak = i == N + 1;
                int ii = Mathf.Min(i, N);
                float f = (float)ii / N, s = n.L * f;
                float yCiz = n.yh + n.p[ii] + (sacak ? 0.8f : 0f), yAsil = n.yh + s;
                float ton = 1f - 0.07f * k * Mathf.Sin(Mathf.PI * Mathf.Min(1f, f * 1.6f));
                float xbS = n.Xb(yAsil), xaS = n.Xa(yAsil);   // u316: bu satırda görünen kenarlar (öndeki fişin altına girmez)
                for (int j = 0; j < S; j++)
                {
                    float u, alfa = sacak ? 0f : 1f;
                    if (j == 0) { u = xaS - (n.onde == null ? 0.8f : 0f); if (n.onde == null) alfa = 0f; }
                    else if (j == S - 1) { u = xbS + (tam ? 0.8f : 0f); if (tam) alfa = 0f; }
                    else u = Mathf.Lerp(xaS, xbS, (j - 1f) / M);
                    float uAsil = Mathf.Clamp(u, xaS, xbS);
                    Ekle(Yer(n, u, yCiz), Yer(n, uAsil, yAsil), Gri(ton, alfa));
                }
            }
            Izgara(N + 2, S);
            Yaz(mgc, doku);

            // 4) parlaklık: kalkan yüz uca doğru ışığa döner (beyaz, uca doğru artan saydamlık)
            int S2 = M + 1;
            float pa = (toon ? 0.10f : 0.15f) * k;
            for (int i = 0; i <= N; i++)
            {
                float f = (float)i / N, y = n.yh + n.p[i], xbP = n.Xb(n.yh + n.L * f), xaP = n.Xa(n.yh + n.L * f);
                for (int j = 0; j < S2; j++)
                {
                    Vector2 yer = Yer(n, Mathf.Lerp(xaP, xbP, (float)j / M), y);
                    Ekle(yer, yer, Gri(1f, pa * Mathf.Pow(f, 1.5f)));
                }
            }
            Izgara(N + 1, S2);
            Yaz(mgc, null);
        }
    }

    /// <summary>
    /// Kayıtlı oyunlar sahnesinde dokununca canlanan eşyalar (UiKayitlarCanli.cs çağırır: KdkKur, KdkYerles, KdkCanlandir,
    /// KdkSifirla; UiKayitlarYazi.cs kâğıtların yazılarını KdkNotOgeleriKaydet ile bildirir):
    ///  • Kasket (sağda, ahşap askıda): tıklanınca askısında sallanır (anahtarlardaki gibi sönümlü sarkaç, ~2,5 sn'de durulur):
    ///    kasket gölgesiyle birlikte ayrı saydam katman (sapka_katman.png), arkasında kasketsiz duvar yaması (sapka_arka.png;
    ///    ikisi de Blender'da: Kurye Tycoon &gt; Blender &gt; Kayıtlar sahnesi: yalnız kasket katmanı). Hafif kumaş + ahşap askı sesi
    ///    (KurulumSesleri "kasket"). Dosyalar ya da yerleşimde "sapka" yoksa kasket render'daki hâliyle durur, tıklanmaz.
    ///  • Panodaki notlar ve fişler: fare üstüne gelince ya da tıklanınca kâğıdın alt kenarı hafifçe kalkıp iner (KdkNotlarEl;
    ///    ~1,2 sn, küçük bir çırpınmayla), çok hafif kâğıt hışırtısı ("kagit"). Ara sıra (rüzgârlı havada daha sık) bir kâğıt
    ///    kendiliğinden kıpırdar (Düşük kalitede yok; u302: sessiz, hışırtı yalnız fareyle). Kâğıdın üstündeki arayüz yazısı kâğıtla birlikte kısalır.
    ///  • Sigorta kutusu (solda): 30–90 sn'de bir kapağın aralığından küçük bir kıvılcım: kısa mavimsi-beyaz parlama, 2–3 kıvılcım
    ///    tanesi (yerçekimiyle düşen kısa çizgiler), çok kısık "çıt" ("kivilcim"). Tıklanınca da bir kez. Öğeler karanlık örtünün
    ///    ÜSTÜNDE: ışık kapalıyken daha belirgin (parlama daha güçlü, duvara soluk ışık vurur).
    /// Hepsi yeni render gerektirmez, yalnız kasket katmanı (yoksa kasket durur); yerler yerlesim.json &gt; canli &gt; sapka / sigorta /
    /// notlar (eski yerleşimde yoksa o parça kurulmaz).
    /// </summary>
    public partial class GameUI
    {
        /// <summary>Sigorta kutusundaki kıvılcım (u253: kapalı).</summary>
        static readonly bool KdkSigortaAcik = false;

        // ---- kasket
        /// <summary>Kasketin sarkacı: frekans (Hz), sönüm süresi (sn), ilk genlik ve en büyük açı (derece).</summary>
        const float KdkSapkaFrekans = 1.15f, KdkSapkaSonum = 0.85f, KdkSapkaGenlik = 3.4f, KdkSapkaEnCok = 7.5f;
        KycSapka kdkSapka;
        /// <summary>u314: son kâğıt hışırtısının zamanı (Time.unscaledTime).</summary>
        float kdkKagitSesSon = -10f;
        VisualElement kdkAltKap, kdkTikKap, kdkTepe, kdkSapkaArka, kdkSapkaKatman;
        float kdkSapkaAci, kdkSapkaHiz, kdkSapkaYazilan;

        // ---- notlar
        class KdkNot
        {
            public KyzNot n;
            public KdkNotlarEl.Not el;
            public float bas = -100f, sure = 1.25f, tepe = 1f, son = -100f, yazilan = -1f;
        }
        KdkNotlarEl kdkNotEl;
        readonly List<KdkNot> kdkNotlar = new List<KdkNot>();
        /// <summary>Kâğıtların üstündeki arayüz yazıları (UiKayitlarYazi.cs > KyzNotlariKur bildirir): kâğıtla birlikte kısalır.</summary>
        readonly Dictionary<KyzNot, List<VisualElement>> kdkNotOgeleri = new Dictionary<KyzNot, List<VisualElement>>();
        int kdkUstundeki = -1;
        float kdkNotSonraki;

        // ---- sigorta kutusu
        ScKesit kdkSigorta;
        VisualElement kdkParlama, kdkIsilti, kdkCekirdek;
        readonly VisualElement[] kdkTaneler = new VisualElement[3];
        readonly Vector4[] kdkTaneHiz = new Vector4[3];   // x, y: ilk hız (px / sn), z: ömür (sn), w: gecikme (sn)
        float kdkKivBas = -100f, kdkKivSonraki, kdkKivGuc = 1f;
        static readonly Color KdkKivRenk = new Color(0.78f, 0.88f, 1f), KdkKivSicak = new Color(1f, 0.86f, 0.52f);

        /// <summary>KycKur'dan (takvim kıvrımından sonra): kasket katmanları, kâğıtların ağı (alt kabın EN ALTINDA: yazıların altında),
        /// tıklama alanları (kartların üstünde) ve kıvılcım (en üstte, karanlık örtünün de üstünde).</summary>
        void KdkKur(KycYerler y, Texture2D sicak)
        {
            KdkSifirla();
            if (y == null || kycAlt == null || kysTuval == null) return;
            kdkAltKap = U.Gecirgen(kycAlt, "kyc-kap");
            kdkAltKap.SendToBack();   // alt kabın ilk çocuğu: dile bağlı yazıların (KyzKur) altında, yazılar kâğıtla birlikte eğilir
            kdkTikKap = U.Gecirgen(kysTuval, "kyc-kap");
            kdkTepe = U.Gecirgen(kysTuval, "kyc-kap");

            // kâğıtlar: yalnız tamamı görünenler (önünde eşya olan kâğıt eğilmez); sırası yerleşimdeki gibi (öndeki sonra)
            if (y.notlar != null && kysDoku != null)
            {
                kdkNotEl = new KdkNotlarEl { doku = kysDoku, toon = kysToon };
                kdkAltKap.Add(kdkNotEl);
                foreach (var n in y.notlar)
                {
                    if (n == null || !n.Gecerli || (n.gorunen > 0.01f && n.gorunen < 0.999f)) continue;
                    var e = new KdkNotlarEl.Not { sag = n.sag > 0.01f ? Mathf.Min(1f, n.sag) : 1f };
                    kdkNotEl.notlar.Add(e);
                    kdkNotlar.Add(new KdkNot { n = n, el = e });
                }
            }

            // kasket: iki katman da varsa (yoksa render'daki hâli; tıklanmaz)
            var sp = y.sapka;
            Texture2D arka = null, katman = null;
            if (sp != null && sp.Gecerli)
            {
                arka = Resources.Load<Texture2D>(KayitlarSahneGorselleri.Onek + "sapka_arka");
                katman = Resources.Load<Texture2D>(KayitlarSahneGorselleri.Onek + "sapka_katman");
            }
            if (arka != null && katman != null)
            {
                kdkSapka = sp;
                kdkSapkaArka = U.Gecirgen(kdkAltKap, "kyc-anahtar-katman");
                kdkSapkaArka.style.backgroundImage = new StyleBackground(arka);
                kdkSapkaKatman = U.Gecirgen(kdkAltKap, "kyc-anahtar-katman");
                kdkSapkaKatman.style.backgroundImage = new StyleBackground(katman);
                var alan = KdkTikAlani(sp.tx0, sp.ty0, sp.tx1, sp.ty1, sicak);
                alan.AddToClassList("sapka");   // u314: üstüne gelince parıltısı çok soluk (KayitlarSahne.uss)
                alan.RegisterCallback<ClickEvent>(ev =>
                {
                    if (ev.button != 0) return;
                    float en = alan.layout.width;
                    KdkSapkaTikla(en > 1f ? ev.localPosition.x / en : 0.5f);
                    ev.StopPropagation();
                });
            }

            // sigorta kutusu: kıvılcım öğeleri en üstte (karanlıkta da parlak), tıklama alanı kapağın üstü
            // u253: sigorta kutusunun kıvılcımı kapalı (hep aynı şey oluyordu); açmak için KdkSigortaAcik = true
            if (KdkSigortaAcik && y.sigorta != null && y.sigorta.Gecerli)
            {
                kdkSigorta = y.sigorta;
                kdkIsilti = ScLeke(kdkTepe, "kyc-leke", AnaMenuGaraj.Pus, KdkKivRenk);
                kdkParlama = ScLeke(kdkTepe, "kyc-leke", sicak, KdkKivRenk);
                kdkCekirdek = ScLeke(kdkTepe, "kyc-leke", AnaMenuGaraj.Pus, Color.white);
                for (int i = 0; i < kdkTaneler.Length; i++)
                {
                    var t = U.Gecirgen(kdkTepe, "kyc-leke");
                    t.style.backgroundColor = Color.Lerp(KdkKivSicak, Color.white, 0.45f);
                    t.style.borderTopLeftRadius = t.style.borderTopRightRadius = t.style.borderBottomLeftRadius = t.style.borderBottomRightRadius = 1.5f;
                    kdkTaneler[i] = t;
                }
                var alan = KdkTikAlani(kdkSigorta.x0, kdkSigorta.y0, kdkSigorta.x1, kdkSigorta.y1, sicak);
                alan.RegisterCallback<ClickEvent>(ev =>
                {
                    if (ev.button != 0) return;
                    if (Time.unscaledTime - kdkKivBas > 0.45f) KdkKivilcim(Time.unscaledTime, true);
                    ev.StopPropagation();
                });
            }

            if (kdkNotlar.Count > 0) kysKok.RegisterCallback<PointerDownEvent>(KdkFareBasti, TrickleDown.TrickleDown);
        }

        /// <summary>Tıklama alanı (yüzdeyle: tuvalle ölçeklenir): sıcak nokta imleci ve fare üstündeyken hafif parıltı (anahtarlardaki gibi).</summary>
        VisualElement KdkTikAlani(float x0, float y0, float x1, float y1, Texture2D sicak)
        {
            var alan = U.El(kdkTikKap, "kyc-anahtar", "takim");
            KsYuzdeYer(alan, x0, y0, x1, y1);
            alan.style.cursor = new StyleCursor(new UnityEngine.UIElements.Cursor { texture = KeImlecDoku(), hotspot = new Vector2(11f, 11f) });
            var vurgu = U.Gecirgen(alan, "kyc-anahtar-vurgu");
            vurgu.style.backgroundImage = new StyleBackground(sicak);
            if (kysToon) vurgu.style.unityBackgroundImageTintColor = KycToonSicak;
            alan.RegisterCallback<PointerEnterEvent>(_ => alan.AddToClassList("ust"));
            alan.RegisterCallback<PointerLeaveEvent>(_ => alan.RemoveFromClassList("ust"));
            return alan;
        }

        /// <summary>
        /// UiKayitlarYazi.cs &gt; KyzNotlariKur'dan: bir kâğıdın yazı öğeleri (kabın 'once' sırasından sonuna kadar eklenenler).
        /// once &lt; 0: liste baştan (yazılar yeniden kuruluyor).
        /// </summary>
        void KdkNotOgeleriKaydet(KyzNot n, VisualElement kap, int once)
        {
            if (once < 0) { kdkNotOgeleri.Clear(); return; }
            if (n == null || kap == null || once >= kap.childCount) return;
            var liste = new List<VisualElement>();
            for (int i = once; i < kap.childCount; i++) liste.Add(kap[i]);
            kdkNotOgeleri[n] = liste;
            foreach (var kn in kdkNotlar) if (kn.n == n) kn.yazilan = -1f;   // yeni öğeler: dönüşüm yeniden yazılsın
        }

        /// <summary>KycYerles'in sonunda (ekran boyu değişti): yerler, kaplar öne.</summary>
        /// <summary>
        /// u316: yerleşimde arkada = 1 olan kâğıdın (render'da solundaki kâğıdın altında: dükkân fişi kasa fişinin altında) önündeki
        /// kâğıdı bulur (listede kendinden önce gelen, üst üste binen son kâğıt): kalkan şerit her yükseklikte onun eğik sağ
        /// kenarından başlar (KdkNotlarEl.Not.Xa). u314–u315'te tersi sanılıyordu.
        /// </summary>
        void KdkGorunenKenar()
        {
            for (int i = 0; i < kdkNotlar.Count; i++)
            {
                var a = kdkNotlar[i].el;
                a.onde = null;
                if (kdkNotlar[i].n.arkada == 0 || a.g < 2f) continue;
                for (int j = i - 1; j >= 0; j--)
                {
                    var o = kdkNotlar[j].el;
                    if (o.g < 2f || (o.c - a.c).magnitude > (a.g + o.g + a.b + o.b) * 0.5f) continue;
                    a.onde = o;
                    break;
                }
            }
        }

        void KdkYerles(float dg, float dy)
        {
            if (kdkAltKap == null) return;
            if (kdkSapka != null && kdkSapkaKatman != null)
            {
                var s = kdkSapka;
                float sol = s.x0 * dg, ust = s.y0 * dy;
                foreach (var e in new[] { kdkSapkaArka, kdkSapkaKatman })
                {
                    e.style.left = sol;
                    e.style.top = ust;
                    e.style.width = (s.x1 - s.x0) * dg;
                    e.style.height = (s.y1 - s.y0) * dy;
                }
                kdkSapkaKatman.style.transformOrigin = new TransformOrigin(s.px * dg - sol, s.py * dy - ust, 0f);
            }
            if (kdkNotEl != null)
            {
                kdkNotEl.style.width = dg;
                kdkNotEl.style.height = dy;
                kdkNotEl.dg = dg;
                kdkNotEl.dy = dy;
                foreach (var kn in kdkNotlar)
                {
                    var n = kn.n;
                    float a = n.aci * Mathf.Deg2Rad;
                    kn.el.c = new Vector2(n.x * dg, n.y * dy);
                    kn.el.ux = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                    kn.el.uy = new Vector2(-Mathf.Sin(a), Mathf.Cos(a));
                    kn.el.g = n.g * dg;
                    kn.el.b = n.b * dg;
                    kn.yazilan = -1f;
                }
                KdkGorunenKenar();
                kdkNotEl.Yenile();
            }
            if (kdkSigorta != null)
            {
                float pm = (kdkSigorta.x1 - kdkSigorta.x0) * dg / 0.122f;   // kapağın eni 12,2 cm: 1 metrenin pikseli
                float x = kdkSigorta.px * dg, y = kdkSigorta.py * dy;
                ScKoy(kdkIsilti, x, y, 0.42f * pm, 0.42f * pm);
                ScKoy(kdkParlama, x, y, 0.11f * pm, 0.11f * pm);
                ScKoy(kdkCekirdek, x, y, 0.022f * pm, 0.022f * pm);
            }
            // tıklama alanları kartların üstünde, karanlık örtünün altında; kıvılcım en üstte
            kdkTikKap?.BringToFront();
            kycTepe?.BringToFront();
            kdkTepe?.BringToFront();
        }

        /// <summary>KycSifirla'dan: öğeler ekranla birlikte gitti.</summary>
        void KdkSifirla()
        {
            kdkSapka = null;
            kdkAltKap = kdkTikKap = kdkTepe = kdkSapkaArka = kdkSapkaKatman = null;
            kdkSapkaAci = kdkSapkaHiz = 0f;
            kdkSapkaYazilan = 0f;
            kdkNotEl = null;
            kdkNotlar.Clear();
            kdkUstundeki = -1;
            kdkNotSonraki = 0f;
            kdkSigorta = null;
            kdkParlama = kdkIsilti = kdkCekirdek = null;
            for (int i = 0; i < kdkTaneler.Length; i++) kdkTaneler[i] = null;
            kdkKivBas = -100f;
            kdkKivSonraki = 0f;
        }

        /// <summary>Ekran yeni açıldı (KycCanlandir): ilk kıvılcım ve ilk kendiliğinden kıpırtı birkaç saniye sonra.</summary>
        void KdkBekle(float simdi)
        {
            var r = kycRastgele ?? new System.Random();
            kdkKivSonraki = simdi + 8f + (float)r.NextDouble() * 22f;
            kdkNotSonraki = simdi + 12f + (float)r.NextDouble() * 18f;
            kdkUstundeki = -1;
        }

        /// <summary>KycCanlandir'dan her adımda (oda: ışığın seviyesi, 1 yanık – 0 sönük).</summary>
        void KdkCanlandir(float simdi, float dt, float oda)
        {
            if (kdkAltKap == null) return;
            KdkSapkaYaz(dt);
            KdkNotlariYaz(simdi);
            KdkKivilcimYaz(simdi, oda);
        }

        // ------------------------------------------------------------------ kasket

        /// <summary>Kaskete tıklandı (yer: tıklamanın alandaki yatay yeri): tıklanan yanın tersine itilir (ortada rastgele yön).</summary>
        void KdkSapkaTikla(float yer)
        {
            if (panoAcik || kdkSapkaKatman == null) return;
            var r = kycRastgele ?? new System.Random();
            float yon = yer < 0.4f ? -1f : yer > 0.6f ? 1f : (r.NextDouble() < 0.5 ? -1f : 1f);
            float guc = 0.85f + 0.3f * (float)r.NextDouble();
            float w = 2f * Mathf.PI * KdkSapkaFrekans, sinir = KdkSapkaEnCok * w;
            kdkSapkaHiz = Mathf.Clamp(kdkSapkaHiz + yon * guc * KdkSapkaGenlik * w, -sinir, sinir);
            KurulumSesleri.Cal("kasket", 0.75f + 0.25f * Mathf.InverseLerp(0.85f, 1.15f, guc));
        }

        /// <summary>Kasketin sönümlü sarkacı (θ'' = −w²θ − (2 / τ)θ'); durunca 0 (render'daki duruşu).</summary>
        void KdkSapkaYaz(float dt)
        {
            if (kdkSapkaKatman == null || (kdkSapkaHiz == 0f && kdkSapkaAci == 0f)) return;
            float w = 2f * Mathf.PI * KdkSapkaFrekans, kalan = dt;
            while (kalan > 1e-5f)
            {
                float h = Mathf.Min(kalan, 0.016f);
                kalan -= h;
                kdkSapkaHiz += (-w * w * kdkSapkaAci - 2f / KdkSapkaSonum * kdkSapkaHiz) * h;
                kdkSapkaAci += kdkSapkaHiz * h;
            }
            kdkSapkaAci = Mathf.Clamp(kdkSapkaAci, -KdkSapkaEnCok, KdkSapkaEnCok);
            if (Mathf.Abs(kdkSapkaAci) < 0.02f && Mathf.Abs(kdkSapkaHiz) < 0.4f) { kdkSapkaAci = 0f; kdkSapkaHiz = 0f; }
            if (Mathf.Abs(kdkSapkaAci - kdkSapkaYazilan) < 0.004f) return;
            kdkSapkaYazilan = kdkSapkaAci;
            kdkSapkaKatman.style.rotate = new Rotate(new Angle(kdkSapkaAci, AngleUnit.Degree));
        }

        // ------------------------------------------------------------------ notlar

        /// <summary>Tuvaldeki nokta (px) hangi kâğıdın üstünde (öndeki önce); yoksa −1.</summary>
        int KdkNotBul(Vector2 yer)
        {
            for (int i = kdkNotlar.Count - 1; i >= 0; i--)
            {
                var e = kdkNotlar[i].el;
                if (e.g < 1f) continue;
                Vector2 d = yer - e.c;
                float lx = Vector2.Dot(d, e.ux), ly = Vector2.Dot(d, e.uy);
                if (lx >= e.Xa(ly) && lx <= e.Xb(ly) && Mathf.Abs(ly) <= e.b * 0.5f) return i;   // u316: eğik görünen kenarlar
            }
            return -1;
        }

        void KdkFareBasti(PointerDownEvent e)
        {
            if (kysTuval == null || panoAcik || anaEkran != AnaEkran.Kayitlar || e.button != 0) return;
            int i = KdkNotBul(kysTuval.WorldToLocal((Vector2)e.position));
            if (i >= 0) KdkNotKaldir(i, Time.unscaledTime, 1f, true);
        }

        /// <summary>i. kâğıdın alt kenarını kaldırır (guc: tepe kalkması çarpanı; ses: hışırtı çalsın mı). Kalkarken yeniden
        /// tetiklenmez (yarısını geçince yeni dokunuş yeniden başlatır).</summary>
        void KdkNotKaldir(int i, float simdi, float guc, bool ses)
        {
            if (i < 0 || i >= kdkNotlar.Count) return;
            var kn = kdkNotlar[i];
            if (simdi - kn.bas < kn.sure * 0.5f) return;
            var r = kycRastgele ?? new System.Random();
            kn.bas = simdi;
            kn.son = simdi;
            kn.sure = 2.6f + 0.5f * (float)r.NextDouble();   // u253: 1,1–1,4 → 2,6–3,1 sn (sallanma çok kısaydı)
            kn.tepe = Mathf.Clamp01(guc * (0.7f + 0.3f * (float)r.NextDouble()));
            // u314: fare kâğıtların üstünde gezerken hışırtı art arda çalmasın (en az 0,35 sn arayla)
            if (ses && simdi - kdkKagitSesSon >= 0.35f)
            {
                kdkKagitSesSon = simdi;
                KurulumSesleri.Cal("kagit", 0.55f + 0.45f * kn.tepe);
            }
        }

        /// <summary>Kalkmanın zamana göre biçimi (t: sn, T: süre): yumuşak kalkış (~0,22 sn), sonra kâğıt iğnesinde birkaç kez
        /// sallanarak (~2,2 Hz, yavaş sönüm) iner (u253: eskisi ~0,5 sn'de bitiyordu).</summary>
        static float KdkNotEgri(float t, float T)
        {
            if (t <= 0f || t >= T) return 0f;
            float k;
            if (t < 0.22f) k = Mathf.SmoothStep(0f, 1f, t / 0.22f);
            else
            {
                float u = t - 0.22f;
                k = Mathf.Exp(-u / 0.85f) * (0.62f + 0.38f * Mathf.Cos(2f * Mathf.PI * 2.2f * u));
            }
            return k * Mathf.SmoothStep(0f, 1f, (T - t) / 0.35f);
        }

        void KdkNotlariYaz(float simdi)
        {
            if (kdkNotEl == null || kdkNotlar.Count == 0) return;
            // fare bir kâğıdın üstüne geldi: o kâğıt kalkar (yalnız girerken; panoyu açıkken ya da kâğıt daha yeni oynadıysa değil)
            int ustunde = kycFareVar && !panoAcik ? KdkNotBul(kycFare) : -1;
            if (ustunde != kdkUstundeki)
            {
                kdkUstundeki = ustunde;
                if (ustunde >= 0 && simdi - kdkNotlar[ustunde].son > 0.8f) KdkNotKaldir(ustunde, simdi, 0.8f, true);
            }
            // ara sıra kendiliğinden (hava akımı): rüzgârlı havada daha sık; Düşük kalitede yok
            if (simdi >= kdkNotSonraki)
            {
                var r = kycRastgele ?? new System.Random();
                kdkNotSonraki = simdi + (25f + (float)r.NextDouble() * 35f) * (kycRuzgar >= 0.3f ? 0.45f : 1f);
                // u302: kendiliğinden kıpırdama SESSİZ (fare kâğıtta değilken hışırtı duyuluyordu; ses yalnız dokununca)
                if (!ScDusuk) KdkNotKaldir(r.Next(kdkNotlar.Count), simdi, 0.45f + 0.2f * (float)r.NextDouble(), false);
            }
            bool degisti = false;
            foreach (var kn in kdkNotlar)
            {
                float k = kn.tepe * KdkNotEgri(simdi - kn.bas, kn.sure);
                if (k < 0.003f) k = 0f;
                if (Mathf.Abs(k - kn.yazilan) < 0.002f) continue;
                kn.yazilan = k;
                kn.el.kalk = k;
                degisti = true;
                KdkNotYazilari(kn);
            }
            if (degisti) kdkNotEl.Yenile();
        }

        /// <summary>
        /// Kâğıdın üstündeki arayüz yazıları kâğıtla birlikte kısalır: her öğenin kâğıt boyunca üst ve alt kenarı eğilmiş
        /// yerine eşlenir (KdkNotlarEl.Esle); öğe aradaki farka göre dikeyde ölçeklenir ve kaydırılır (tasarım pikseli).
        /// </summary>
        void KdkNotYazilari(KdkNot kn)
        {
            if (!kdkNotOgeleri.TryGetValue(kn.n, out var ogeler) || ogeler == null || kysDg < 2f) return;
            var e = kn.el;
            KdkNotlarEl.Profil(e);
            float q = KyzTasarimG / kysDg;   // tuval pikseli → tasarım pikseli
            foreach (var o in ogeler)
            {
                if (o == null) continue;
                if (e.kalk <= 0f) { o.style.translate = StyleKeyword.Null; o.style.scale = StyleKeyword.Null; continue; }
                float sol = o.style.left.value.value, ust = o.style.top.value.value, en = o.style.width.value.value, boy = o.style.height.value.value;
                Vector2 merkez = new Vector2(sol + en * 0.5f, ust + boy * 0.5f) / q;
                float ly = Vector2.Dot(merkez - e.c, e.uy), yari = boy * 0.5f / q;
                float ust2 = KdkNotlarEl.Esle(e, ly - yari), alt2 = KdkNotlarEl.Esle(e, ly + yari);
                float olcek = yari > 0.01f ? (alt2 - ust2) / (2f * yari) : 1f, kay = (ust2 + alt2) * 0.5f - ly;
                o.style.translate = new Translate(e.uy.x * kay * q, e.uy.y * kay * q);
                o.style.scale = new Scale(new Vector3(1f, olcek, 1f));
            }
        }

        // ------------------------------------------------------------------ sigorta kutusu

        /// <summary>Kıvılcım başlar: parlama, 2–3 tane (Düşük kalitede 2), çok kısık çıt. tik: oyuncu tıkladı (ses biraz daha duyulur).</summary>
        void KdkKivilcim(float simdi, bool tik)
        {
            if (kdkSigorta == null || kdkParlama == null) return;
            var r = kycRastgele ?? new System.Random();
            kdkKivBas = simdi;
            kdkKivGuc = 0.75f + 0.25f * (float)r.NextDouble();
            float pm = (kdkSigorta.x1 - kdkSigorta.x0) * kysDg / 0.122f;
            int adet = ScDusuk ? 2 : 2 + r.Next(2);
            for (int i = 0; i < kdkTaneler.Length; i++)
            {
                if (i >= adet) { kdkTaneHiz[i] = Vector4.zero; continue; }
                // kapağın sağ aralığından dışarı (sağa) ve aşağı; hızı 0,15–0,4 m/sn
                float aci = Mathf.Lerp(-35f, 70f, (float)r.NextDouble()) * Mathf.Deg2Rad, hiz = (0.15f + 0.25f * (float)r.NextDouble()) * pm;
                kdkTaneHiz[i] = new Vector4(Mathf.Cos(aci) * hiz, Mathf.Sin(aci) * hiz - 0.08f * pm, 0.16f + 0.22f * (float)r.NextDouble(), 0.03f * i * (float)r.NextDouble());
            }
            KurulumSesleri.Cal("kivilcim", tik ? 0.75f : 0.45f);
        }

        void KdkKivilcimYaz(float simdi, float oda)
        {
            if (kdkSigorta == null || kdkParlama == null) return;
            if (simdi >= kdkKivSonraki)
            {
                var r = kycRastgele ?? new System.Random();
                kdkKivSonraki = simdi + 30f + (float)r.NextDouble() * 60f;
                KdkKivilcim(simdi, false);
            }
            float t = simdi - kdkKivBas;
            if (t < 0f || t > 0.6f)
            {
                ScOpak(kdkParlama, 0f);
                ScOpak(kdkIsilti, 0f);
                ScOpak(kdkCekirdek, 0f);
                foreach (var e in kdkTaneler) ScOpak(e, 0f);
                return;
            }
            // parlama: iki kısa çakış (0–40 ms, 70–100 ms), sonra hızla söner; karanlıkta daha güçlü, duvara soluk ışık vurur
            float kar = 1f - oda;
            float p = t < 0.04f ? 1f : t < 0.07f ? 0.3f : t < 0.10f ? 0.85f : 0.85f * Mathf.Exp(-(t - 0.10f) / 0.06f);
            p *= kdkKivGuc;
            ScOpak(kdkParlama, p * Mathf.Lerp(0.55f, 0.95f, kar));
            ScOpak(kdkCekirdek, p * 0.9f);
            ScOpak(kdkIsilti, p * Mathf.Lerp(0.05f, 0.24f, kar));
            // taneler: yerçekimiyle düşen kısa parlak çizgiler (hız yönünde uzun), ömürleri sonunda söner
            float pm = (kdkSigorta.x1 - kdkSigorta.x0) * kysDg / 0.122f, g = 2.6f * pm;
            float x0 = kdkSigorta.px * kysDg, y0 = kdkSigorta.py * kysDy, kalin = Mathf.Max(1.2f, 0.0022f * pm);
            for (int i = 0; i < kdkTaneler.Length; i++)
            {
                var e = kdkTaneler[i];
                var v = kdkTaneHiz[i];
                float u = t - v.w;
                if (e == null || v.z <= 0f || u < 0f || u > v.z) { ScOpak(e, 0f); continue; }
                float vx = v.x, vy = v.y + g * u;
                float x = x0 + v.x * u, y = y0 + v.y * u + 0.5f * g * u * u;
                float hizBoy = Mathf.Sqrt(vx * vx + vy * vy), uzun = Mathf.Max(kalin * 1.6f, hizBoy * 0.022f);
                ScKoy(e, x, y, uzun, kalin);
                e.style.rotate = new Rotate(new Angle(Mathf.Atan2(vy, vx) * Mathf.Rad2Deg, AngleUnit.Degree));
                float f = u / v.z;
                e.style.backgroundColor = Color.Lerp(Color.Lerp(KdkKivSicak, Color.white, 0.6f), new Color(1f, 0.55f, 0.18f), f);
                ScOpak(e, (1f - f * f) * Mathf.Lerp(0.85f, 1f, kar));
            }
        }
    }
}
