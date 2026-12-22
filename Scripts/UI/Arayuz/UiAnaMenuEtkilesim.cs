using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Ana menü garajındaki bir canlı nesnenin yerleşimi (garaj_yerlesim.json > canli > nesneler; Tools/Blender/ana_menu_garaj.py >
    /// "canli nesneler" yazar). kod: teker, canta, mont, tabela, zil. tur: "teker" (döner), "sallanan" (sarkaç), "zil" (yalnız sıcak
    /// nokta). x0..y1: Canli/&lt;kod&gt;*.png katmanlarının resimdeki yeri (0–1); px, py: dönme noktası; ux, uy / vx, vy: hareket
    /// düzleminde 1 m'nin resimdeki karşılığı (teker: tekerin düzlemi, sallananlar: duvarın / çantanın ön yüzünün düzlemi; dönme bu
    /// düzlemde yapılır, resimde elips / eğik görünür); sicak: tıklanan dikdörtgen; dosya / golge / ana / ikincil / on: hangi
    /// katmanlar var; varyantlar: hangi ışık varyantlarının (garaj_isik_&lt;kod&gt;) katmanları var.
    /// </summary>
    [Serializable]
    public class AmoNesneVeri
    {
        public string kod, tur;
        public float x0, y0, x1, y1, px, py, ux, uy, vx, vy;
        public AmgAlan sicak;
        public bool dosya, golge, ana, ikincil, on;
        /// <summary>u358: ön / arka katmanında görünen, nesneye ait olmayan boyanan parçalar (montun önündeki / arkasındaki kaskın
        /// kabuğu: &lt;kod&gt;_on_ana, _on_ikincil, _arka_ana, _arka_ikincil); eski dosyada yok (false).</summary>
        public bool on_ana, on_ikincil, arka_ana, arka_ikincil;
        public string[] varyantlar;
    }

    [Serializable]
    public class AmoCanliVeri { public int surum; public AmoNesneVeri[] nesneler; }

    /// <summary>garaj_yerlesim.json'dan yalnız "canli" kaydını okumak için (AnaMenuGarajYerlesim'e dokunmadan; JsonUtility gerisini atlar).</summary>
    [Serializable]
    public class AmoYerlesimSarici { public AmoCanliVeri canli; }

    /// <summary>
    /// Ana menü garajının tıklanabilir eşyalarının sesleri (kodla sentezlenir; KurulumSesleri ile aynı yöntem, ayrı sınıf: o dosyaya
    /// başka sesler de eklenebildiği için birleştirme çakışmasın). Zil, mont ve saat KurulumSesleri'nden ("zil", "mont", "saat").
    /// teker: serbest dişlinin tıkırtısı (dönüş yavaşladıkça seyrekleşir) ve tellerin hafif hışırtısı; tabela: askının iki kısa
    /// gıcırtısı, sacın hafif tınısı; canta: yumuşak "pof" ve naylon hışırtısı; kepenk: sac kepengin kısa, kısık tıkırtısı (üç çeşit).
    /// </summary>
    public static class AnaMenuCanliSesleri
    {
        const int Hiz = 44100;
        const int KepenkCesit = 3;
        static readonly Dictionary<string, AudioClip> klipler = new Dictionary<string, AudioClip>();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi() { klipler.Clear(); }

        /// <param name="carpan">Ses düzeyinin çarpanı (0–1; rüzgârın kendiliğinden tıkırdattığı kepenk daha kısık).</param>
        public static void Cal(string ad, float carpan = 1f)
        {
            if (string.IsNullOrEmpty(ad) || !GameSounds.Enabled || Application.isBatchMode) return;
            string anahtar = ad == "kepenk" ? "kepenk#" + UnityEngine.Random.Range(0, KepenkCesit) : ad;   // dil:yok
            if (!klipler.TryGetValue(anahtar, out var k) || k == null)
            {
                float[] d = ad switch
                {
                    "teker" => Teker(),
                    "tabela" => Tabela(),
                    "canta" => Canta(),
                    "kepenk" => Kepenk(anahtar[anahtar.Length - 1] - '0'),
                    _ => null,
                };
                if (d == null) return;
                k = SesSentez.Klip("AnaMenu_" + anahtar, d, Hiz);
                klipler[anahtar] = k;
            }
            float ses = ad == "teker" ? 0.42f : ad == "tabela" ? 0.36f : ad == "canta" ? 0.40f : 0.34f;
            float perde = ad == "kepenk" ? UnityEngine.Random.Range(0.94f, 1.06f) : 1f;
            GameSounds.PlayKlip(k, ses * Mathf.Clamp01(carpan), perde);
        }

        /// <summary>Bant geçiren süzgeç (ikinci derece, tepe kazancı 1), yerinde (KurulumSesleri.Bant'ın aynısı).</summary>
        static void Bant(float[] d, float f0, float q)
        {
            float w = SesSentez.Pi2 * Mathf.Min(f0, Hiz * 0.45f) / Hiz, al = Mathf.Sin(w) / (2f * q), a0 = 1f + al;
            float b0 = al / a0, b2 = -al / a0, a1 = -2f * Mathf.Cos(w) / a0, a2 = (1f - al) / a0;
            float x1 = 0f, x2 = 0f, y1 = 0f, y2 = 0f;
            for (int i = 0; i < d.Length; i++)
            {
                float x = d[i], y = b0 * x + b2 * x2 - a1 * y1 - a2 * y2;
                x2 = x1; x1 = x; y2 = y1; y1 = y;
                d[i] = y;
            }
        }

        /// <summary>İnce sac vuruşu: uyumsuz üst tonlar (her biri kendi hızıyla söner) + çok kısa çarpma tıkı.</summary>
        static void Sac(float[] d, System.Random r, double basSn, float f, float ses, float sonum)
        {
            float[] oran = { 1f, 1.61f, 2.37f, 3.12f, 4.4f }, us = { 1f, 0.6f, 0.38f, 0.22f, 0.12f };
            var fk = new float[oran.Length];
            for (int k = 0; k < oran.Length; k++) fk[k] = f * oran[k] * (1f + 0.04f * ((float)r.NextDouble() * 2f - 1f));
            int b = (int)(basSn * Hiz), uz = (int)(Mathf.Min(0.4f, 5f / sonum) * Hiz);
            for (int j = 0; j < uz && b + j < d.Length; j++)
            {
                if (b + j < 0) continue;
                float t = j / (float)Hiz, w = 0f;
                for (int k = 0; k < oran.Length; k++)
                    if (fk[k] < Hiz * 0.43f) w += us[k] * Mathf.Sin(SesSentez.Pi2 * fk[k] * t) * Mathf.Exp(-t * sonum * (1f + 0.6f * k));
                w *= Mathf.Min(1f, t / 0.0005f);
                if (j < (int)(0.0012f * Hiz)) w += ((float)r.NextDouble() * 2f - 1f) * 0.5f * Mathf.Exp(-t * 3000f);
                d[b + j] += w * ses;
            }
        }

        /// <summary>
        /// Arka teker elle çevrildi: serbest dişlinin tırnakları (tur başına ~30 tık) hızla başlar, teker yavaşladıkça seyrekleşir
        /// (arayüzdeki dönüşle aynı yavaşlama: ω' = −(35 + 0,35 ω) derece/sn², ~600 °/sn'den); tık kısa, kuru (2,8–3,8 kHz),
        /// altında tellerin havayı yaran hafif hışırtısı. ~4 sn.
        /// </summary>
        static float[] Teker()
        {
            const float T = 4.0f;
            var d = new float[(int)(T * Hiz)];
            var r = new System.Random(41);
            double faz = 0.0;
            float w = 600f, onceki = 0f;
            int n = d.Length;
            for (int i = 0; i < n; i++)
            {
                float dt = 1f / Hiz;
                w = Mathf.Max(0f, w - dt * (35f + 0.35f * w));
                faz += w / 360.0 * 30.0 * dt;               // tık / sn = tur / sn × 30
                if (faz >= 1.0)
                {
                    faz -= 1.0;
                    float a = (0.55f + 0.45f * (float)r.NextDouble()) * (0.35f + 0.65f * Mathf.Clamp01(w / 600f));
                    int L = (int)(0.0016f * Hiz);
                    float f = 2800f + 1000f * (float)r.NextDouble();
                    for (int j = 0; j < L && i + j < n; j++)
                    {
                        float t = j / (float)Hiz;
                        float g = (float)r.NextDouble() * 2f - 1f;
                        d[i + j] += ((g - onceki) * 0.6f + Mathf.Sin(SesSentez.Pi2 * f * t) * 0.5f) * Mathf.Exp(-t * 2600f) * a;
                        onceki = g;
                    }
                }
            }
            var h = SesSentez.Beyaz(n, r);
            Bant(h, 900f, 0.7f);
            float w2 = 600f;
            for (int i = 0; i < n; i++)
            {
                w2 = Mathf.Max(0f, w2 - (35f + 0.35f * w2) / Hiz);
                d[i] += h[i] * 0.10f * Mathf.Clamp01(w2 / 600f) * Mathf.Clamp01(i / (0.05f * Hiz));
            }
            SesSentez.Normallestir(d, 0.75f);
            return d;
        }

        /// <summary>
        /// Tabela iki L demirinin üstünde sallandı (u253; eski: askı gıcırtısı, beğenilmedi): levhanın duvara / demire hafifçe
        /// vurduğu iki üç boğuk "tok" (kontrplak levha: alçak gövde ~150 Hz + tahta tınısı ~430 / 760 Hz, hızlı sönüm; her
        /// geri dönüşte daha hafif) ve demirin altında çok kısık, kısa bir metal "tık". Gıcırtı yok. ~0,9 sn.
        /// </summary>
        static float[] Tabela()
        {
            var r = new System.Random(57);
            int n = (int)(0.9f * Hiz);
            var d = new float[n];
            float[][] vurus = { new[] { 0.01f, 1f }, new[] { 0.36f, 0.5f }, new[] { 0.66f, 0.22f } };
            foreach (var v in vurus)
            {
                int b = (int)(v[0] * Hiz), L = (int)(0.22f * Hiz);
                float f0 = 148f * (1f + 0.03f * ((float)r.NextDouble() * 2f - 1f));
                var tik = SesSentez.Beyaz(L, r);
                Bant(tik, 1300f, 1.4f);
                for (int j = 0; j < L && b + j < n; j++)
                {
                    float t = j / (float)Hiz;
                    float govde = Mathf.Sin(SesSentez.Pi2 * f0 * t) * Mathf.Exp(-t * 30f);
                    float tahta = 0.45f * Mathf.Sin(SesSentez.Pi2 * 430f * t) * Mathf.Exp(-t * 55f)
                                + 0.22f * Mathf.Sin(SesSentez.Pi2 * 762f * t) * Mathf.Exp(-t * 80f);
                    float temas = tik[j] * Mathf.Exp(-t * 260f) * 0.9f;
                    d[b + j] += (govde + tahta + temas) * Mathf.Min(1f, t / 0.0015f) * v[1];
                }
            }
            // L demirinde kısık metal tık (yalnız ilk vuruşta)
            Sac(d, r, 0.018, 2900f, 0.05f, 120f);
            SesSentez.AlcakGecir(d, Hiz, 5200f);
            SesSentez.Normallestir(d, 0.55f);
            return d;
        }

        /// <summary>Çanta yerinde sallandı: yumuşak alçak "pof" (dibi zemine), naylonun kısa hışırtısı, geri salınımda hafif ikinci "pof". ~0,6 sn.</summary>
        static float[] Canta()
        {
            var r = new System.Random(63);
            int n = (int)(0.6f * Hiz);
            var d = new float[n];
            var h = SesSentez.Beyaz(n, r);
            Bant(h, 2600f, 0.8f);
            for (int j = 0; j < n; j++)
            {
                float t = j / (float)Hiz;
                float pof = Mathf.Sin(SesSentez.Pi2 * 86f * t) * Mathf.Exp(-t * 28f) * Mathf.Min(1f, t / 0.004f);
                float u = t - 0.24f;
                float pof2 = u > 0f ? Mathf.Sin(SesSentez.Pi2 * 92f * u) * Mathf.Exp(-u * 34f) * Mathf.Min(1f, u / 0.004f) * 0.4f : 0f;
                float his = h[j] * (Mathf.Exp(-t * 14f) * Mathf.Min(1f, t / 0.01f) + (u > 0f ? 0.35f * Mathf.Exp(-u * 18f) : 0f));
                d[j] = pof * 0.9f + pof2 + his * 0.35f;
            }
            SesSentez.Normallestir(d, 0.65f);
            return d;
        }

        /// <summary>Kepenk (çeşit c): rüzgârda / dokununca sac şeritler raylarında 3–5 kez hızlıca tıkırdar (kısa, kuru sac vuruşları
        /// ve alçak gövde sesi); kısık. ~0,4 sn.</summary>
        static float[] Kepenk(int c)
        {
            var r = new System.Random(71 + c);
            int n = (int)(0.42f * Hiz);
            var d = new float[n];
            int adet = 3 + r.Next(3);
            double t = 0.003;
            for (int i = 0; i < adet; i++)
            {
                float ses = (0.55f + 0.45f * (float)r.NextDouble()) * (1f - 0.12f * i);
                Sac(d, r, t, 420f + 260f * (float)r.NextDouble(), ses, 70f + 40f * (float)r.NextDouble());
                int b = (int)(t * Hiz);
                for (int j = 0; j < (int)(0.05f * Hiz) && b + j < n; j++)
                {
                    float u = j / (float)Hiz;
                    d[b + j] += Mathf.Sin(SesSentez.Pi2 * 140f * u) * Mathf.Exp(-u * 60f) * ses * 0.5f;
                }
                t += 0.035 + 0.05 * r.NextDouble();
            }
            SesSentez.Normallestir(d, 0.6f);
            return d;
        }
    }

    /// <summary>
    /// Ana menü garajının tıklanabilir eşyaları (UiAnaMenuGaraj.cs çağırır: AmoKur, AmoYerles, AmoCanlandir, AmoSifirla). Menü
    /// düğmeleri her zaman önde: sıcak noktalar tuvalin hemen üstündeki kendi kaplarındadır (menünün altında); düğmelerin arasında
    /// kalan boşlukta tıklanır.
    ///  • Bisiklet: arka teker tıklanınca döner ve yavaşlayarak durur (serbest dişli: kaset ve pedallar durur; tıkırtısı gelir);
    ///    dönerken yine tıklanınca hızlanır. Gidondaki zile tıklanınca "çın çın" (KurulumSesleri "zil").
    ///  • Askıdaki mont ve şirket tabelası duvarın düzleminde, yerdeki çanta kendi ön yüzünün düzleminde sönümlü sallanır (sarkaç);
    ///    tabelanın ışığı bir an kırpışır. Montun / çantanın üstündeki şirket adı ve armalar, tabeladaki logo ve harfler de onlarla
    ///    birlikte döner (öğeler sallanan kabın içine taşınır; durunca kabın dönüşümü birim olur).
    ///  • Duvar saati: ibreler gerçek saati gösterir (UiAnaMenuGaraj.cs); tıklanınca 1,6 sn hızlı tur (kurulumdaki gibi).
    ///  • Kepenk: rüzgârlı / fırtınalı havada ara sıra kendiliğinden, tıklanınca bir kez hafifçe tıkırdar (küçük titreme).
    /// Nesneler ayrı katmanlardır (render: Kurye Tycoon > Blender > Ana menü garajı: yalnız canlı nesneler): arka (nesnesiz sahne),
    /// gölge, nesne, şirket rengi katmanları, öndekiler (kadro / kask: yerinde durur) ve her ışık varyantının katmanları (üstteki
    /// yamanın o anki saydamlığıyla). Katmanlar yalnız fare üstündeyken ve oynarken görünür; dururken sahne resmi aynen kalır.
    /// Dosyaları ya da canli kaydı yoksa o eşya oynamaz (sesi ve vurgusu kalır); saat, kepenk ve zil render istemez.
    /// Fare üstüne gelince: imleç (kurulumdaki halka), kısa ipucu ve renkleri soldurmayan vurgu (klasik: nesnenin ARKASINDA yumuşak
    /// hale; toon: arkasında sert kenarlı açık çizgi; saat / zil: ince halka; kepenk: alt kenarında ince ışık çizgisi).
    /// </summary>
    public partial class GameUI
    {
        /// <summary>Yedi iç içe kap: A·R(açı)·A⁻¹ (A = döndür · ölçekle · döndür: hareket düzleminin resimdeki karşılığı); hepsi tuval
        /// boyunda, dönüşüm noktası pivot. Dururken birim (kimlik).</summary>
        class AmoZincir
        {
            public readonly VisualElement[] el = new VisualElement[7];
            public VisualElement Ic => el[6];
            public bool kimlik = true;
        }

        /// <summary>Bir katman ve ışık varyantları: taban resmi + varyantların kabı (yamaların sırasıyla, saydamlıklarıyla).</summary>
        class AmoSet
        {
            public VisualElement kap, taban, vKap;
            public string ad;
            public readonly Dictionary<string, VisualElement> vel = new Dictionary<string, VisualElement>();
            public string sira = "";
        }

        class AmoParca
        {
            public AmoNesneVeri v;
            public string kod;
            public bool teker, katmanli;
            public VisualElement kok, sicak, hale, cizgi, yedekVurgu, karart, karartYazi, ana, iki, resimKap;
            public AmoSet arka, nesne, on;
            public VisualElement golge;
            /// <summary>u358: ön / arka katmanının şirket rengi çocukları (kaskın kabuğu): ana ve ikincil.</summary>
            public readonly List<VisualElement> disAna = new List<VisualElement>(), disIki = new List<VisualElement>();
            public AmoZincir zNesne, zGolge, zYazi;
            public readonly List<AmoZincir> zHayalet = new List<AmoZincir>();
            public readonly List<AmoSet> hayalet = new List<AmoSet>();
            public readonly List<VisualElement> hayaletKap = new List<VisualElement>();
            // dönüşüm (px): A'nın ayrışımı ve pivot
            public float teta, sx = 1f, sy = 1f, fi, pX, pY, detIsaret = 1f;
            // durum
            public float aci, hiz, gor, ustSev, kirpBas = -10f, sonSes = -10f;
            public bool ust, oynuyor;
        }

        // sarkaç ayarları: frekans (Hz), sönüm oranı, tıklamada açısal hız (derece / sn)
        const float AmoMontF = 0.85f, AmoMontS = 0.10f, AmoMontItme = 15f;
        const float AmoTabelaF = 1.25f, AmoTabelaS = 0.15f, AmoTabelaItme = 9f;
        const float AmoCantaF = 1.9f, AmoCantaS = 0.22f, AmoCantaItme = 22f;
        // teker: tıklamada eklenen hız (derece / sn), en çok, sürtünme (ω' = −(a + b ω))
        const float AmoTekerItme = 560f, AmoTekerEnCok = 1150f, AmoTekerSurtA = 35f, AmoTekerSurtB = 0.35f;
        // kepenk (ana_menu_garaj.py: KAPI_X0 / KAPI_X1, KEPENK_ALT / KEPENK_UST; ray 6 cm; perde y ≈ −0.05 m)
        const float AmoKapiX0 = 0.25f, AmoKapiX1 = 2.20f, AmoKepenkAlt = 0.90f, AmoKepenkUst = 2.28f;

        readonly List<AmoParca> amoParcalar = new List<AmoParca>();
        VisualElement amoSicakKap, amoSicakTuval;
        AmoCanliVeri amoVeri;
        float amoSon;
        bool amoToon;
        readonly List<string> amoYamaKod = new List<string>();
        readonly List<float> amoYamaOp = new List<float>();
        string amoYamaSira = "";
        // saat
        VisualElement amoSaatSicak, amoSaatHalka;
        float amoSaatBas = -10f;
        bool amoSaatOynuyor;
        // zil
        VisualElement amoZilSicak, amoZilHalka;
        // kepenk
        VisualElement amoKepSicak, amoKepKap, amoKepIc, amoKepTaban, amoKepKapi, amoKepFl, amoKepCizgi, amoKepIsikKap;
        readonly Dictionary<string, VisualElement> amoKepYama = new Dictionary<string, VisualElement>();
        float amoKepBas = -10f, amoKepGuc, amoKepSonraki, amoKepU0, amoKepV0, amoKepU1, amoKepV1;
        bool amoKepUst;

        static readonly bool AmoCizgiAcik = false;   // u254: toon vurgu çizgisi kapalı

        static string AmoIpucu(string kod) => kod switch
        {
            "pedal" => Dil.L("Pedalı çevir"),
            "zil" => Dil.L("Zili çal"),
            "mont" => Dil.L("Montu salla"),
            "tabela" => Dil.L("Tabelayı salla"),
            "canta" => Dil.L("Çantayı aç / kapat"),
            "lamba" => Dil.L("Lambayı aç / kapat"),
            "dizustu" => Dil.L("Dizüstünü aç / kapat"),
            "saat" => Dil.L("Saati kur"),
            "kepenk" => Dil.L("Kepengi yokla"),
            _ => "",
        };

        static Texture2D AmoDoku(string ad) => string.IsNullOrEmpty(ad) ? null : Resources.Load<Texture2D>(AnaMenuGaraj.Onek + "Canli/" + ad);

        /// <summary>garaj_yerlesim.json'un "canli" kaydı (seçili stilin klasöründen); yoksa null.</summary>
        static AmoCanliVeri AmoVeriYukle()
        {
            var ta = Resources.Load<TextAsset>(AnaMenuGaraj.Onek + "garaj_yerlesim");
            if (ta == null) return null;
            try
            {
                var s = JsonUtility.FromJson<AmoYerlesimSarici>(ta.text);
                return s != null && s.canli != null && s.canli.nesneler != null ? s.canli : null;
            }
            catch (Exception ex)
            {
                Debug.LogWarning("Ana menü garajı: canlı nesneler okunamadı: " + ex.Message);   // dil:yok
                return null;
            }
        }

        // ------------------------------------------------------------------ kurulum

        /// <summary>AmgKur'un sonunda (AmcKur ve AmdKur'dan sonra: kamera izdüşümü hazır). kok: ana menü kökü.</summary>
        void AmoKur(VisualElement kok)
        {
            AmoSifirla();
            if (amgTuval == null || amgYer == null) return;
            amoToon = AnaMenuGaraj.ToonEtkin;
            amoVeri = AmoVeriYukle();
            amoSon = 0f;

            // sıcak noktaların kabı: tuvalin (ve toon'da yazı kabının) üstünde, karartmanın ve menünün altında
            amoSicakKap = U.Gecirgen(kok, "am-oy-sicakkap");
            amoSicakTuval = U.Gecirgen(amoSicakKap, "am-garaj-tuval", "am-oy-sicaktuval");

            // katmanların yeri: şirket rengi katmanlarının ve armaların hemen üstü (katmanlar sahnedeki nesneyi örter)
            int yer = 0;
            foreach (var e in amgKatmanEl) yer = Mathf.Max(yer, amgTuval.IndexOf(e) + 1);
            foreach (var a in amgArmalar) if (a != null && a.dis != null && a.dis.parent == amgTuval) yer = Mathf.Max(yer, amgTuval.IndexOf(a.dis) + 1);
            if (yer <= 0 && amgIsikKap != null) yer = amgTuval.IndexOf(amgIsikKap) + 1;

            AmoKepenkKur();
            if (amoVeri != null)
            {
                // u253: arka teker ve sallanan çanta kalktı; pedal, zil ve çanta kapağı Blender'da oynatılmış kareler (UiAnaMenuKareler.cs);
                // u254: masa lambası (aç / kapat) ve dizüstü kapağı da
                string[] sira = { "mont", "tabela" };   // dil:yok
                foreach (var kod in sira)
                    foreach (var v in amoVeri.nesneler)
                        if (v != null && v.kod == kod) { var p = AmoParcaKur(v, yer); if (p != null) { amoParcalar.Add(p); yer = amgTuval.IndexOf(p.kok) + 1; } break; }
            }
            yer = AmkKur(yer);
            AmoSaatKur();
            if (amoVeri != null && !AmkZilVar())
                foreach (var v in amoVeri.nesneler)
                    if (v != null && v.kod == "zil") { AmoZilKur(v); break; }   // dil:yok
        }

        /// <summary>Görünmez sıcak nokta: imleç, ipucu, üstüne gelme / tıklama.</summary>
        VisualElement AmoSicakKur(string kod, float x0, float y0, float x1, float y1, Action<bool> ustte, Action<float, float> tikla)
        {
            var s = U.El(amoSicakTuval, "am-oy-sicak");
            AmgYuzde(s, x0, y0, x1, y1);
            s.style.cursor = new StyleCursor(new UnityEngine.UIElements.Cursor { texture = KeImlecDoku(), hotspot = new Vector2(11f, 11f) });
            string ip = AmoIpucu(kod);
            if (!string.IsNullOrEmpty(ip)) U.Yazi(s, ip, "am-oy-ipucu").pickingMode = PickingMode.Ignore;   // görünmezken sıcak noktayı büyütmesin
            s.RegisterCallback<PointerEnterEvent>(_ => { s.AddToClassList("ust"); ustte?.Invoke(true); });
            s.RegisterCallback<PointerLeaveEvent>(_ => { s.RemoveFromClassList("ust"); ustte?.Invoke(false); });
            s.RegisterCallback<ClickEvent>(ev =>
            {
                if (ev.button != 0) return;
                // tıklanan yer tuvalin pikseliyle (sıcak noktanın yeri + olayın yerel konumu)
                tikla?.Invoke(s.layout.x + ev.localPosition.x, s.layout.y + ev.localPosition.y);
                ev.StopPropagation();
            });
            return s;
        }

        /// <summary>Tuval boyunda (yüzde 100) geçirgen kap.</summary>
        static VisualElement AmoTam(VisualElement ust) => U.Gecirgen(ust, "am-oy-tam");

        static AmoZincir AmoZincirKur(VisualElement ust)
        {
            var z = new AmoZincir();
            var e = ust;
            for (int i = 0; i < 7; i++) { e = AmoTam(e); z.el[i] = e; }
            return z;
        }

        AmoSet AmoSetKur(VisualElement ust, AmoNesneVeri v, string ad, Texture2D taban)
        {
            var s = new AmoSet { ad = ad, kap = AmoTam(ust) };
            s.taban = U.Gecirgen(s.kap, "am-oy-katman");
            s.taban.style.backgroundImage = new StyleBackground(taban);
            AmgYuzde(s.taban, v.x0, v.y0, v.x1, v.y1);
            s.vKap = AmoTam(s.kap);
            return s;
        }

        AmoParca AmoParcaKur(AmoNesneVeri v, int yer)
        {
            if (v.sicak == null || !v.sicak.Gecerli) return null;
            var p = new AmoParca { v = v, kod = v.kod, teker = v.tur == "teker" };   // dil:yok
            p.kok = AmoTam(null);
            amgTuval.Insert(Mathf.Clamp(yer, 0, amgTuval.childCount), p.kok);
            var nesneDoku = v.dosya && v.x1 > v.x0 && v.y1 > v.y0 ? AmoDoku(v.kod) : null;
            var arkaDoku = nesneDoku != null ? AmoDoku(v.kod + "_arka") : null;
            p.katmanli = nesneDoku != null && arkaDoku != null;
            if (p.katmanli)
            {
                p.arka = AmoSetKur(p.kok, v, v.kod + "_arka", arkaDoku);
                // u358: arkada görünen boyanan parçalar (montun arkasında kalan kask kabuğu); ışık varyantlarının üstünde
                AmoDisBoyaEkle(p, p.arka, v, v.arka_ana, v.arka_ikincil, "_arka");
                // vurgu (klasik): nesnenin arkasında yumuşak sıcak hale (renkleri soldurmaz: nesne önünde)
                if (!amoToon)
                {
                    p.hale = U.Gecirgen(p.kok, "am-oy-hale");
                    p.hale.style.backgroundImage = new StyleBackground(AnaMenuGorselleri.Parilti);
                    AmgYuzdeGenis(p.hale, v.sicak, 1.35f, 1.25f);
                }
                if (v.golge)
                {
                    var gd = AmoDoku(v.kod + "_golge");
                    if (gd != null)
                    {
                        p.zGolge = AmoZincirKur(p.kok);
                        p.golge = U.Gecirgen(p.zGolge.Ic, "am-oy-katman");
                        p.golge.style.backgroundImage = new StyleBackground(gd);
                        AmgYuzde(p.golge, v.x0, v.y0, v.x1, v.y1);
                    }
                }
                p.zNesne = AmoZincirKur(p.kok);
                // vurgu (toon): nesnenin arkasında, biraz büyütülmüş açık renkli silueti (sert kenarlı çizgi). u254: kapalı
                // (Erman: montun çevresindeki açık çizgi istenmedi); üstüne gelince yalnız imleç ve ipucu
                if (amoToon && AmoCizgiAcik)
                {
                    p.cizgi = U.Gecirgen(p.zNesne.Ic, "am-oy-katman", "am-oy-cizgi");
                    p.cizgi.style.backgroundImage = new StyleBackground(nesneDoku);
                    AmgYuzde(p.cizgi, v.x0, v.y0, v.x1, v.y1);
                }
                p.resimKap = AmoTam(p.zNesne.Ic);
                p.nesne = AmoSetKur(p.resimKap, v, v.kod, nesneDoku);
                if (v.ana) p.ana = AmoKatmanEl(p.resimKap, v, AmoDoku(v.kod + "_ana"));
                if (v.ikincil) p.iki = AmoKatmanEl(p.resimKap, v, AmoDoku(v.kod + "_ikincil"));
                // tekerde hareket bulanıklığı: iki soluk kopya (geride kalan açılarda); Düşük kalitede yok
                if (p.teker && !ScDusuk)
                    for (int i = 0; i < 2; i++)
                    {
                        var z = AmoZincirKur(p.kok);
                        var hk = AmoTam(z.Ic);
                        p.zHayalet.Add(z);
                        p.hayaletKap.Add(hk);
                        p.hayalet.Add(AmoSetKur(hk, v, v.kod, nesneDoku));
                    }
                if (v.on)
                {
                    var od = AmoDoku(v.kod + "_on");
                    if (od != null) p.on = AmoSetKur(p.kok, v, v.kod + "_on", od);
                    if (p.on != null) AmoDisBoyaEkle(p, p.on, v, v.on_ana, v.on_ikincil, "_on");   // u358: öndeki kaskın kabuğu
                }
                if (v.kod == "tabela")   // dil:yok
                {
                    // ışığın kırpışması: levhanın kendi biçiminde karartma (logo ve harflerin de üstünde)
                    p.karart = AmoKarartKur(p.zNesne.Ic, v, nesneDoku);
                    if (amoToon && amgYaziTuval != null && amgYaziTuval != amgTuval)
                    {
                        p.zYazi = AmoZincirKur(amgYaziTuval);
                        p.karartYazi = AmoKarartKur(p.zYazi.Ic, v, nesneDoku);
                    }
                }
                else if (amoToon && amgYaziTuval != null && amgYaziTuval != amgTuval && (v.kod == "mont" || v.kod == "canta"))   // dil:yok
                    p.zYazi = AmoZincirKur(amgYaziTuval);
                AmoSahiplen(p);
                AmoKatmanGoster(p, false);
            }
            else
            {
                // katman yok (render edilmedi): renkleri soldurmayan ince çerçeve
                p.yedekVurgu = U.Gecirgen(p.kok, "am-oy-yedek");
                AmgYuzdeGenis(p.yedekVurgu, v.sicak, 1.08f, 1.06f);
            }
            var pp = p;
            p.sicak = AmoSicakKur(v.kod, v.sicak.x0, v.sicak.y0, v.sicak.x1, v.sicak.y1, u => AmoUstte(pp, u), (x, y) => AmoTikla(pp, x, y));
            return p;
        }

        /// <summary>
        /// u358: ön / arka katmanının (s) içine, nesneye ait olmayan boyanan parçaların katmanları (&lt;kod&gt;&lt;ek&gt;_ana / _ikincil;
        /// askıdaki kaskın kabuğu artık şirket ana renginde). Setin sonunda: ışık varyantlarının üstünde (renkleri AmgTonla ile
        /// varyantın tonunu alır, AmoParcaYaz).
        /// </summary>
        static void AmoDisBoyaEkle(AmoParca p, AmoSet s, AmoNesneVeri v, bool ana, bool iki, string ek)
        {
            if (s == null) return;
            if (ana) { var e = AmoKatmanEl(s.kap, v, AmoDoku(v.kod + ek + "_ana")); if (e != null) p.disAna.Add(e); }
            if (iki) { var e = AmoKatmanEl(s.kap, v, AmoDoku(v.kod + ek + "_ikincil")); if (e != null) p.disIki.Add(e); }
        }

        static VisualElement AmoKatmanEl(VisualElement ust, AmoNesneVeri v, Texture2D d)
        {
            if (d == null) return null;
            var e = U.Gecirgen(ust, "am-oy-katman");
            e.style.backgroundImage = new StyleBackground(d);
            AmgYuzde(e, v.x0, v.y0, v.x1, v.y1);
            return e;
        }

        static VisualElement AmoKarartKur(VisualElement ust, AmoNesneVeri v, Texture2D d)
        {
            var e = U.Gecirgen(ust, "am-oy-katman", "am-oy-karart");
            e.style.backgroundImage = new StyleBackground(d);
            e.style.unityBackgroundImageTintColor = new Color(0.02f, 0.02f, 0.03f, 1f);
            e.style.opacity = 0f;
            AmgYuzde(e, v.x0, v.y0, v.x1, v.y1);
            return e;
        }

        /// <summary>
        /// Nesnenin üstüne basılı / yazılı arayüz öğelerini (montun ve çantanın üstündeki şirket adı, çantanın armaları, tabelanın
        /// logosu ve harfleri) sallanan kaba taşır: nesneyle birlikte dönerler. Kapların yeri ve boyu tuvalinkiyle aynı olduğundan
        /// öğelerin yeri değişmez. Tabelanın harfleri ad değişince yeniden kurulur (tuvale): her oynatmada yeniden denetlenir.
        /// </summary>
        void AmoSahiplen(AmoParca p)
        {
            if (p == null || p.zNesne == null) return;
            var resimKabi = p.zNesne.Ic;
            var yaziKabi = p.zYazi != null ? p.zYazi.Ic : resimKabi;
            void Tasi(VisualElement e, VisualElement hedef)
            {
                if (e == null || hedef == null || e.parent == hedef) return;
                hedef.Add(e);
            }
            if (p.kod == "mont")   // dil:yok
            {
                foreach (var k in amgYazilar) if (k != null && k.a != null && k.a.kod != null && k.a.kod.StartsWith("mont")) Tasi(k.dis, yaziKabi);   // dil:yok
                foreach (var k in amgAltYazilar) if (k != null) Tasi(k.dis, yaziKabi);
                // u358: kaskın yanındaki ad kımıldamaz ama montun "on" katmanında (kask) kalmamalı: klasikte montun kabının hemen
                // üstüne (toon'da filtresiz yazı kabında, zaten en üstte)
                foreach (var k in amgYazilar)
                    if (k != null && AmgKaskMi(k.a) && k.dis.parent == amgTuval && p.kok.parent == amgTuval
                        && amgTuval.IndexOf(k.dis) < amgTuval.IndexOf(p.kok))
                        k.dis.PlaceInFront(p.kok);
            }
            else if (p.kod == "canta")   // dil:yok
            {
                foreach (var k in amgYazilar) if (k != null && k.a != null && k.a.kod != null && k.a.kod.StartsWith("canta")) Tasi(k.dis, yaziKabi);   // dil:yok
                foreach (var a in amgArmalar) if (a != null) Tasi(a.dis, resimKabi);   // armalar (çantanın önü / yanı) tuvalde
            }
            else if (p.kod == "tabela")   // dil:yok
            {
                if (amgTabLogo != null) Tasi(amgTabLogo.dis, yaziKabi);
                foreach (var k in amgTabHarfler) if (k != null) Tasi(k.dis, yaziKabi);
                p.karart?.BringToFront();
                p.karartYazi?.BringToFront();
            }
        }

        // ------------------------------------------------------------------ saat, zil, kepenk

        void AmoSaatKur()
        {
            amoSaatSicak = amoSaatHalka = null;
            var a = amgYer.saat;
            if (amgSaat == null || a == null || !a.Gecerli) return;
            float ex = (Mathf.Abs(a.ux) + Mathf.Abs(a.vx)) * 1.12f, ey = (Mathf.Abs(a.uy) + Mathf.Abs(a.vy)) * 1.12f;
            // kadranın çevresinde ince halka (kadranla birlikte elipse oturur; renkleri soldurmaz)
            amoSaatHalka = U.Gecirgen(amgSaat.kadran, "am-oy-halka", "saat");
            amoSaatSicak = AmoSicakKur("saat", a.cx - ex, a.cy - ey, a.cx + ex, a.cy + ey,   // dil:yok
                u => amoSaatHalka?.EnableInClassList("acik", u),
                (x, y) =>
                {
                    amoSaatBas = Time.unscaledTime;
                    amoSaatOynuyor = true;
                    KurulumSesleri.Cal("saat");   // dil:yok
                });
        }

        void AmoZilKur(AmoNesneVeri v)
        {
            if (v.sicak == null || !v.sicak.Gecerli) return;
            amoZilHalka = U.Gecirgen(amgTuval, "am-oy-halka", "zil");
            AmgYuzdeGenis(amoZilHalka, v.sicak, 1.0f, 1.0f);
            float sonCal = -10f;
            amoZilSicak = AmoSicakKur("zil", v.sicak.x0, v.sicak.y0, v.sicak.x1, v.sicak.y1,   // dil:yok
                u => amoZilHalka?.EnableInClassList("acik", u),
                (x, y) =>
                {
                    float simdi = Time.unscaledTime;
                    if (simdi - sonCal < 0.35f) return;   // art arda tıklamada çan üst üste binmesin
                    sonCal = simdi;
                    KurulumSesleri.Cal("zil");   // dil:yok
                });
        }

        /// <summary>
        /// Kepenk: perdenin (raylar arası) resimdeki dikdörtgeni kamerayla hesaplanır (render gerekmez). Titreme için perdenin
        /// kırpılmış bir kopyası (sahne resmi + o anki ışık yamaları + kapı parıltısı + sönük floresan yaması, hepsi aynı saydamlıkla)
        /// floresan yamasının hemen üstüne konur ve 1–2 piksel oynatılır; dururken gizli. Sıcak nokta perdenin alt kısmında
        /// (menü sütunu ortasını örtüyor; alt kenara tıklanır).
        /// </summary>
        void AmoKepenkKur()
        {
            amoKepYama.Clear();
            float y = -0.05f;
            if (!AmcIzdusum(AmoKapiX0 + 0.06f, y, AmoKepenkUst, out float u0, out float v0, out _)) return;
            if (!AmcIzdusum(AmoKapiX1 - 0.06f, y, AmoKepenkAlt - 0.014f, out float u1, out float v1, out _)) return;
            AmcIzdusum(AmoKapiX0 + 0.06f, y, AmoKepenkAlt - 0.014f, out float u2, out float v2, out _);
            AmcIzdusum(AmoKapiX1 - 0.06f, y, AmoKepenkUst, out float u3, out float v3, out _);
            amoKepU0 = Mathf.Min(u0, u2); amoKepU1 = Mathf.Max(u1, u3);
            amoKepV0 = Mathf.Min(v0, v3); amoKepV1 = Mathf.Max(v1, v2);
            if (amoKepU1 - amoKepU0 < 0.01f || amoKepV1 - amoKepV0 < 0.01f) return;

            // titreyen kopya: floresan yamasının hemen üstüne (yoksa kapı parıltısının üstüne)
            amoKepKap = U.Gecirgen(null, "am-oy-kepenk");
            int yer = amgFlYama != null ? amgTuval.IndexOf(amgFlYama) + 1 : (amgKapiParilti != null ? amgTuval.IndexOf(amgKapiParilti) + 1 : amgTuval.childCount);
            amgTuval.Insert(Mathf.Clamp(yer, 0, amgTuval.childCount), amoKepKap);
            AmgYuzde(amoKepKap, amoKepU0, amoKepV0, amoKepU1, amoKepV1);
            amoKepIc = U.Gecirgen(amoKepKap, "am-oy-kepenk-ic");
            amoKepTaban = U.Gecirgen(amoKepIc, "am-oy-katman");
            amoKepTaban.style.backgroundImage = new StyleBackground(amgDoku);
            amoKepTaban.style.left = 0; amoKepTaban.style.top = 0;
            amoKepTaban.style.width = Length.Percent(100f); amoKepTaban.style.height = Length.Percent(100f);
            amoKepIsikKap = U.Gecirgen(amoKepIc, "am-oy-katman");
            var ia = amgYer.isik;
            if (ia != null && ia.Gecerli) AmgYuzde(amoKepIsikKap, ia.x0, ia.y0, ia.x1, ia.y1);
            else U.Goster(amoKepIsikKap, false);
            if (amgKapiParilti != null)
            {
                amoKepKapi = U.Gecirgen(amoKepIc, "am-garaj-parilti", "kapi");
                amoKepKapi.style.backgroundImage = new StyleBackground(AnaMenuGorselleri.Parilti);
                AmgYuzdeGenis(amoKepKapi, amgYer.kapi, 1.5f, 1.7f);
            }
            var sonuk = AnaMenuGaraj.FloresanSonuk;
            if (amgFlYama != null && sonuk != null && amgYer.floresan.Gecerli)
            {
                amoKepFl = U.Gecirgen(amoKepIc, "am-garaj-yama");
                amoKepFl.style.backgroundImage = new StyleBackground(sonuk);
                AmgYuzde(amoKepFl, amgYer.floresan.x0, amgYer.floresan.y0, amgYer.floresan.x1, amgYer.floresan.y1);
            }
            U.Goster(amoKepKap, false);
            // u253: kepenge tıklanmaz (vurgu çizgisi ve sıcak nokta yok); rüzgârlı havada kendiliğinden tıkırdar
            amoKepSonraki = Time.unscaledTime + 6f;
        }

        void AmoKepenkTikirdat(float guc, bool ses)
        {
            if (amoKepKap == null) return;
            float simdi = Time.unscaledTime;
            if (simdi - amoKepBas < 0.12f) return;
            amoKepBas = simdi;
            amoKepGuc = guc;
            if (ses) AnaMenuCanliSesleri.Cal("kepenk", guc);   // dil:yok
            else AnaMenuCanliSesleri.Cal("kepenk", 0.55f * guc);   // dil:yok
        }

        // ------------------------------------------------------------------ yerleşim (ekran boyu değişince)

        /// <summary>AmgOlcekle'den: sıcak noktaların tuvali, dönüşümlerin pivotu ve ayrışımı, kepengin çizgisi.</summary>
        void AmoYerles()
        {
            if (amoSicakTuval == null || amgTuval == null || amgDg < 2f || amgDy < 2f) return;
            amoSicakTuval.style.left = amgTuval.style.left;
            amoSicakTuval.style.top = amgTuval.style.top;
            amoSicakTuval.style.width = amgDg;
            amoSicakTuval.style.height = amgDy;
            foreach (var p in amoParcalar)
            {
                if (!p.katmanli) continue;
                var v = p.v;
                p.pX = v.px * amgDg;
                p.pY = v.py * amgDy;
                // A: hareket düzleminin iki birim yönünün resimdeki karşılığı (px); ölçeği önemsiz (A·R·A⁻¹)
                float a = v.ux * amgDg, c = v.uy * amgDy, b = v.vx * amgDg, d = v.vy * amgDy;
                float L = Mathf.Max(1e-4f, Mathf.Sqrt(a * a + c * c));
                a /= L; b /= L; c /= L; d /= L;
                float e = (a + d) * 0.5f, f = (a - d) * 0.5f, g = (c + b) * 0.5f, h = (c - b) * 0.5f;
                float qq = Mathf.Sqrt(e * e + h * h), rr = Mathf.Sqrt(f * f + g * g);
                float a1 = Mathf.Atan2(g, f), a2 = Mathf.Atan2(h, e);
                p.teta = (a2 + a1) * 0.5f * Mathf.Rad2Deg;
                p.fi = (a2 - a1) * 0.5f * Mathf.Rad2Deg;
                p.sx = qq + rr;
                p.sy = qq - rr;
                if (Mathf.Abs(p.sy) < 0.02f) p.sy = p.sy < 0f ? -0.02f : 0.02f;   // düzlem kameraya tam yan: aşırı ölçek olmasın
                p.detIsaret = p.sy < 0f ? -1f : 1f;
                var to = new TransformOrigin(new Length(p.pX, LengthUnit.Pixel), new Length(p.pY, LengthUnit.Pixel), 0f);
                foreach (var z in AmoZincirler(p))
                {
                    foreach (var el in z.el) el.style.transformOrigin = to;
                    z.kimlik = false;
                    AmoZincirYaz(z, p, 0f);   // açı 0: birim (ölçek dahil yeniden yazılır)
                }
                if (p.cizgi != null)
                {
                    // toon vurgusu: siluet sıcak noktanın ortasından %4 büyür
                    float cx = ((p.v.sicak.x0 + p.v.sicak.x1) * 0.5f - v.x0) * amgDg, cy = ((p.v.sicak.y0 + p.v.sicak.y1) * 0.5f - v.y0) * amgDy;
                    p.cizgi.style.transformOrigin = new TransformOrigin(new Length(cx, LengthUnit.Pixel), new Length(cy, LengthUnit.Pixel), 0f);
                    p.cizgi.style.scale = new Scale(new Vector3(1.04f, 1.04f, 1f));
                }
            }
            // kepengin alt kenarındaki çizgi: iki ucun arası (döndürülmüş ince öğe)
            if (amoKepCizgi != null
                && AmcIzdusum(AmoKapiX0 + 0.04f, -0.07f, AmoKepenkAlt + 0.03f, out float cu0, out float cv0, out _)
                && AmcIzdusum(AmoKapiX1 - 0.04f, -0.07f, AmoKepenkAlt + 0.03f, out float cu1, out float cv1, out _))
            {
                float x0 = cu0 * amgDg, y0 = cv0 * amgDy, x1 = cu1 * amgDg, y1 = cv1 * amgDy;
                float uz = Mathf.Sqrt((x1 - x0) * (x1 - x0) + (y1 - y0) * (y1 - y0));
                amoKepCizgi.style.left = x0;
                amoKepCizgi.style.top = y0 - 1f;
                amoKepCizgi.style.width = uz;
                amoKepCizgi.style.transformOrigin = new TransformOrigin(new Length(0f, LengthUnit.Pixel), new Length(1f, LengthUnit.Pixel), 0f);
                amoKepCizgi.style.rotate = new Rotate(new Angle(Mathf.Atan2(y1 - y0, x1 - x0) * Mathf.Rad2Deg, AngleUnit.Degree));
            }
            if (amoKepIc != null)
            {
                // kopyanın içi tuval boyunda, kırpılan dikdörtgenin sol üstüne kaydırılmış
                amoKepIc.style.left = -amoKepU0 * amgDg;
                amoKepIc.style.top = -amoKepV0 * amgDy;
                amoKepIc.style.width = amgDg;
                amoKepIc.style.height = amgDy;
            }
        }

        static IEnumerable<AmoZincir> AmoZincirler(AmoParca p)
        {
            if (p.zNesne != null) yield return p.zNesne;
            if (p.zGolge != null) yield return p.zGolge;
            if (p.zYazi != null) yield return p.zYazi;
            foreach (var z in p.zHayalet) yield return z;
        }

        /// <summary>Zincire açıyı yazar (derece; hareket düzleminde). Açı 0 ve zincir zaten birimse dokunmaz.</summary>
        static void AmoZincirYaz(AmoZincir z, AmoParca p, float aci)
        {
            if (z == null) return;
            bool sifir = Mathf.Abs(aci) < 1e-4f;
            if (sifir)
            {
                if (z.kimlik) return;
                // birim: bütün dönüşümler sıfır (yazılar dururken sayısal hata olmadan yerinde)
                foreach (var el in z.el)
                {
                    el.style.rotate = new Rotate(new Angle(0f, AngleUnit.Degree));
                    el.style.scale = new Scale(Vector3.one);
                }
                z.kimlik = true;
                return;
            }
            z.el[0].style.rotate = new Rotate(new Angle(p.teta, AngleUnit.Degree));
            z.el[1].style.scale = new Scale(new Vector3(p.sx, p.sy, 1f));
            z.el[2].style.rotate = new Rotate(new Angle(p.fi, AngleUnit.Degree));
            z.el[3].style.rotate = new Rotate(new Angle(aci, AngleUnit.Degree));
            z.el[4].style.rotate = new Rotate(new Angle(-p.fi, AngleUnit.Degree));
            z.el[5].style.scale = new Scale(new Vector3(1f / p.sx, 1f / p.sy, 1f));
            z.el[6].style.rotate = new Rotate(new Angle(-p.teta, AngleUnit.Degree));
            z.kimlik = false;
        }

        // ------------------------------------------------------------------ etkileşim

        void AmoUstte(AmoParca p, bool u)
        {
            p.ust = u;
            if (u)
            {
                AmoSahiplen(p);
                // u399: mont değince artık kıpırdamaz (katman açılıp parlıyordu); tıklayınca sallanır
            }
        }

        void AmoTikla(AmoParca p, float x, float y)
        {
            float simdi = Time.unscaledTime;
            AmoSahiplen(p);
            if (p.teker)
            {
                // ileri dönüş (tekerin düzleminde saat yönü: üstü öne gider); dönerken yine tıklanınca hızlanır
                p.hiz = -Mathf.Min(AmoTekerEnCok, Mathf.Abs(p.hiz) + AmoTekerItme * UnityEngine.Random.Range(0.85f, 1.1f));
                p.oynuyor = p.katmanli;
                if (simdi - p.sonSes > 0.6f) { p.sonSes = simdi; AnaMenuCanliSesleri.Cal("teker"); }   // dil:yok
                return;
            }
            float itme = p.kod == "mont" ? AmoMontItme : p.kod == "tabela" ? AmoTabelaItme : AmoCantaItme;   // dil:yok
            // itme yönü: tıklanan yer pivotun hangi yanında ve altında / üstünde (yatay itiş: torku = −ry · Fx)
            float rx = x - p.pX, ry = y - p.pY;
            float fx = rx >= 0f ? -1f : 1f;
            float tork = -ry * fx;
            float isaret = (tork >= 0f ? 1f : -1f) * p.detIsaret;
            p.hiz += isaret * itme * UnityEngine.Random.Range(0.85f, 1.1f);
            p.hiz = Mathf.Clamp(p.hiz, -itme * 2.2f, itme * 2.2f);
            p.oynuyor = p.katmanli;
            if (p.kod == "tabela") p.kirpBas = simdi + 0.04f;   // dil:yok
            if (simdi - p.sonSes > 0.35f)
            {
                p.sonSes = simdi;
                if (p.kod == "mont") KurulumSesleri.Cal("mont");   // dil:yok
                else AnaMenuCanliSesleri.Cal(p.kod);
            }
        }

        // ------------------------------------------------------------------ her kare

        /// <summary>AmgCanlandir'ın sonunda (her ~33 ms).</summary>
        void AmoCanlandir(float simdi)
        {
            if (amoSicakTuval == null || amgTuval == null) return;
            float dt = amoSon > 0f ? Mathf.Clamp(simdi - amoSon, 0f, 0.1f) : 0f;
            amoSon = simdi;
            amoSicakTuval.style.scale = amgTuval.style.scale;   // yavaş yakınlaşma tuvalle birlikte
            AmoYamaListesi();
            foreach (var p in amoParcalar) AmoParcaYaz(p, simdi, dt);
            AmoSaatYaz(simdi);
            AmkYaz(simdi);
            AmoKepenkYaz(simdi, dt);
        }

        /// <summary>Görünen ışık yamaları (alttan üste; kod ve o anki saydamlık): katmanların varyantları bu sırayla ve saydamlıkla.</summary>
        void AmoYamaListesi()
        {
            amoYamaKod.Clear();
            amoYamaOp.Clear();
            if (amgIsikKap == null) { amoYamaSira = ""; return; }
            string sira = "";
            for (int i = 0; i < amgIsikKap.childCount; i++)
            {
                var el = amgIsikKap[i];
                string kod = null;
                foreach (var kv in amgIsikEl) if (kv.Value == el) { kod = kv.Key; break; }
                if (kod == null) continue;
                float op = el.style.opacity.value;
                if (op <= 0.001f) continue;
                amoYamaKod.Add(kod);
                amoYamaOp.Add(op);
                sira += kod + ",";
            }
            amoYamaSira = sira;
        }

        /// <summary>Katmanın varyantlarını görünen yamalara göre yazar (yalnız dosyası olanlar; ilk gerekişte yüklenir).</summary>
        void AmoSetVaryant(AmoSet s, AmoNesneVeri v)
        {
            if (s == null) return;
            foreach (var kv in s.vel) if (kv.Value != null) U.Goster(kv.Value, false);
            U.Goster(s.taban, true);
            if (v.varyantlar == null || v.varyantlar.Length == 0) return;
            for (int i = 0; i < amoYamaKod.Count; i++)
            {
                string kod = amoYamaKod[i];
                if (Array.IndexOf(v.varyantlar, kod) < 0) continue;
                if (!s.vel.TryGetValue(kod, out var el))
                {
                    var d = AmoDoku(s.ad + "_v_" + kod);
                    el = null;
                    if (d != null)
                    {
                        el = U.Gecirgen(s.vKap, "am-oy-katman");
                        el.style.backgroundImage = new StyleBackground(d);
                        AmgYuzde(el, v.x0, v.y0, v.x1, v.y1);
                    }
                    s.vel[kod] = el;
                    s.sira = "";   // yeni öğe: sıra yeniden
                }
                if (el == null) continue;
                U.Goster(el, true);
                el.style.opacity = amoYamaOp[i];
            }
            if (s.sira != amoYamaSira)
            {
                s.sira = amoYamaSira;
                foreach (var kod in amoYamaKod)
                    if (s.vel.TryGetValue(kod, out var el) && el != null) el.BringToFront();
            }
            AmoSetSizintiKes(s);
        }

        /// <summary>Üstteki varyant en az bu kadar opaksa altındaki taban ve varyantlar çizilmez (AmoSetSizintiKes).</summary>
        const float AmoVaryantTam = 0.9f;

        /// <summary>
        /// 23.12 (kullanıcı: "tıklanabilir şeylere tıkladığımda çıkan izleri düzelt": mont, tabela, çanta, teker açılınca
        /// çevrelerinde ince açık renkli kontur, masa ayağının yanında açık şerit). Neden: katman = taban resmi (GÜNDÜZ ışığı)
        /// + üstünde ışık varyantı (akşam / gece), ikisi de AYNI saydam kenarlı. Kenarda (alfa a) varyant tabanı tam örtmez:
        /// gündüz tabanından a × (1 − a) kadarı sızar; koyu gece sahnesinde bu, katmanın sınırı boyunca açık renkli bir çizgi
        /// (doku büyütülünce kenar genişler: çizgi kalınlaşır). Üstteki varyant (neredeyse) opaksa taban ve alttaki varyantlar
        /// gizlenir: kenarda yalnız varyant × a + sahne × (1 − a) kalır (sahne zaten aynı varyantın yaması). Geçişte / klasik
        /// stilin derin titremesinde (varyant &lt; AmoVaryantTam) eskisi gibi hepsi çizilir (içi doğru karışsın).
        /// AmoSetVaryant / AmkSetVaryant'ın sonunda çağrılır (ikisi de önce hepsini görünür yapar).
        /// </summary>
        void AmoSetSizintiKes(AmoSet s)
        {
            if (s == null) return;
            bool kes = false;
            for (int i = amoYamaKod.Count - 1; i >= 0; i--)
            {
                if (!s.vel.TryGetValue(amoYamaKod[i], out var el) || el == null || el.style.display == DisplayStyle.None) continue;
                if (kes) U.Goster(el, false);
                else if (amoYamaOp[i] >= AmoVaryantTam) kes = true;
                else break;   // üstteki yarı saydam: altındakiler gerekli
            }
            U.Goster(s.taban, !kes);
        }

        void AmoKatmanGoster(AmoParca p, bool goster)
        {
            if (p.arka != null) U.Goster(p.arka.kap, goster);
            if (p.zGolge != null) U.Goster(p.zGolge.el[0], goster);
            if (p.resimKap != null) U.Goster(p.resimKap, goster);
            if (p.on != null) U.Goster(p.on.kap, goster);
            if (p.hale != null) U.Goster(p.hale, goster);
            if (p.cizgi != null) U.Goster(p.cizgi, goster);
            foreach (var z in p.zHayalet) U.Goster(z.el[0], goster);
            if (p.karart != null) U.Goster(p.karart, goster);
            if (p.karartYazi != null) U.Goster(p.karartYazi, goster);
        }

        /// <summary>Tabelanın ışığı: tıklanınca iki kısa sönme (t: başından beri geçen süre) → karartmanın saydamlığı.</summary>
        static float AmoKirpisma(float t)
        {
            if (t < 0f || t > 0.32f) return 0f;
            if (t < 0.05f) return 0.42f;
            if (t < 0.10f) return 0.05f;
            if (t < 0.14f) return 0.26f;
            if (t < 0.22f) return 0f;
            return 0.12f * (1f - (t - 0.22f) / 0.10f);
        }

        void AmoParcaYaz(AmoParca p, float simdi, float dt)
        {
            // fare üstündeyken vurgu (yedek çerçeve: katman yoksa)
            p.ustSev = Mathf.MoveTowards(p.ustSev, p.ust ? 1f : 0f, dt / 0.16f);
            if (p.yedekVurgu != null) p.yedekVurgu.style.opacity = 0.55f * p.ustSev;
            if (!p.katmanli) return;

            // hareket
            if (p.oynuyor && dt > 0f)
            {
                if (p.teker)
                {
                    float w = Mathf.Abs(p.hiz);
                    w = Mathf.Max(0f, w - dt * (AmoTekerSurtA + AmoTekerSurtB * w));
                    p.hiz = -w;
                    p.aci = Mathf.Repeat(p.aci + p.hiz * dt, 360f);
                    if (w <= 0.01f) { p.oynuyor = false; p.hiz = 0f; }
                }
                else
                {
                    float f = p.kod == "mont" ? AmoMontF : p.kod == "tabela" ? AmoTabelaF : AmoCantaF;   // dil:yok
                    float z = p.kod == "mont" ? AmoMontS : p.kod == "tabela" ? AmoTabelaS : AmoCantaS;   // dil:yok
                    float om = 2f * Mathf.PI * f;
                    int n = Mathf.Max(1, Mathf.CeilToInt(dt * 240f));
                    float h = dt / n;
                    for (int i = 0; i < n; i++)
                    {
                        p.hiz += (-om * om * p.aci - 2f * z * om * p.hiz) * h;
                        p.aci += p.hiz * h;
                    }
                    if (Mathf.Abs(p.aci) < 0.015f && Mathf.Abs(p.hiz) < 0.25f) { p.oynuyor = false; p.aci = 0f; p.hiz = 0f; }
                }
            }
            // katmanlar: üstündeyken ve oynarken görünür (dururken teker hangi açıda kaldıysa: teller dairesel, fark görünmez)
            // u399 (Erman: "tabela ve montun üstüne gelince parlama oluyor, kaldır; pedal, zil, çantada yok ve daha iyi"): yalnız
            // üstüne gelmek katmanı açmaz (katman sahneden ayrı render, üstüne gelince sahne açılmış gibi görünüyordu); tıklayıp
            // oynatınca açılır
            bool gerek = p.oynuyor || (p.teker ? false : Mathf.Abs(p.aci) > 0.001f);
            float onceki = p.gor;
            p.gor = Mathf.MoveTowards(p.gor, gerek ? 1f : 0f, dt / 0.15f);
            if (p.gor <= 0f)
            {
                if (onceki > 0f)
                {
                    AmoKatmanGoster(p, false);
                    if (p.teker) p.aci = 0f;   // gizliyken birime dön (sonraki gösterim tabandan)
                    foreach (var zz in AmoZincirler(p)) AmoZincirYaz(zz, p, 0f);
                }
                return;
            }
            if (onceki <= 0f) { AmoSahiplen(p); AmoKatmanGoster(p, true); }
            float g = p.gor;
            p.arka.kap.style.opacity = g;
            p.resimKap.style.opacity = g;
            if (p.on != null) p.on.kap.style.opacity = g;
            if (p.zGolge != null) p.zGolge.el[0].style.opacity = g;
            if (p.hale != null) p.hale.style.opacity = 0.38f * p.ustSev * g;
            if (p.cizgi != null) p.cizgi.style.opacity = 0.85f * p.ustSev * g;
            AmoSetVaryant(p.arka, p.v);
            AmoSetVaryant(p.nesne, p.v);
            AmoSetVaryant(p.on, p.v);
            // şirket rengi (toon'da varyantın tonuyla: AmgKatmanTonGuncelle ile aynı)
            Color ana = amgBoyandi ? amgSonAna : AmgVarsayilanAna, iki = amgBoyandi ? amgSonIkinci : AmgVarsayilanIkinci;
            if (p.ana != null) p.ana.style.unityBackgroundImageTintColor = AmgTonla(KsTon(ana), amgKatTon);
            if (p.iki != null) p.iki.style.unityBackgroundImageTintColor = AmgTonla(KsTon(iki), amgKatTon);
            foreach (var e in p.disAna) e.style.unityBackgroundImageTintColor = AmgTonla(KsTon(ana), amgKatTon);   // u358: kask kabuğu
            foreach (var e in p.disIki) e.style.unityBackgroundImageTintColor = AmgTonla(KsTon(iki), amgKatTon);
            // dönüş (gölge biraz gecikir)
            AmoZincirYaz(p.zNesne, p, p.aci);
            AmoZincirYaz(p.zYazi, p, p.aci);
            AmoZincirYaz(p.zGolge, p, p.aci * 0.92f);
            // tekerde hareket bulanıklığı: geride kalan iki açıda soluk kopyalar
            for (int i = 0; i < p.zHayalet.Count; i++)
            {
                float bul = Mathf.Clamp01((Mathf.Abs(p.hiz) - 150f) / 350f);
                var hk = p.hayaletKap[i];
                if (bul <= 0f || !p.oynuyor) { U.Goster(p.zHayalet[i].el[0], false); continue; }
                U.Goster(p.zHayalet[i].el[0], true);
                AmoZincirYaz(p.zHayalet[i], p, p.aci - p.hiz * 0.033f * (i + 1) / 3f);
                hk.style.opacity = g * bul * (i == 0 ? 0.45f : 0.25f);
                AmoSetVaryant(p.hayalet[i], p.v);
            }
            // tabelanın ışığı kırpışır
            if (p.karart != null)
            {
                float k = AmoKirpisma(simdi - p.kirpBas) * g;
                p.karart.style.opacity = k;
                if (p.karartYazi != null) p.karartYazi.style.opacity = k;
            }
        }

        /// <summary>Saat: tıklanınca 1,6 sn hızlı tur (kurulumdaki KeSaatYaz'ın hesabı); bitince gerçek saate döner.</summary>
        void AmoSaatYaz(float simdi)
        {
            if (amoSaatHalka != null) amoSaatHalka.EnableInClassList("acik", amoSaatSicak != null && amoSaatSicak.ClassListContains("ust"));
            if (!amoSaatOynuyor || amgSaat == null) return;
            float p = (simdi - amoSaatBas) / 1.6f;
            if (p >= 1f)
            {
                amoSaatOynuyor = false;
                amgSaat.sonSn = -1;   // AmgSaatYaz bir sonraki karede gerçek saati yazar
                AmgSaatYaz(amgSaat);
                return;
            }
            var t = DateTime.Now;
            float dk = t.Minute + t.Second / 60f;
            float yel = dk * 6f, akr = ((t.Hour % 12) + dk / 60f) * 30f, sn = t.Second * 6f;
            float y = 1f - Mathf.Pow(1f - Mathf.Clamp01(p), 3f);
            yel += 1080f * y;
            akr += 360f * y;
            sn += 2160f * y;
            float[] acilar = { akr, yel, sn };
            for (int i = 0; i < 3; i++)
            {
                var r = new Rotate(new Angle(acilar[i], AngleUnit.Degree));
                if (amgSaat.ibre != null && i < amgSaat.ibre.Length) amgSaat.ibre[i].style.rotate = r;
                if (amgSaat.golge != null && i < amgSaat.golge.Length) amgSaat.golge[i].style.rotate = r;
            }
            amgSaat.sonSn = -1;
        }

        /// <summary>Kepenk: rüzgârda ara sıra kendiliğinden tıkırdar; tıkırtıda kırpılmış kopya birkaç piksel titrer ve söner.</summary>
        void AmoKepenkYaz(float simdi, float dt)
        {
            if (amoKepKap == null) return;
            // rüzgârlı / fırtınalı hava: 6–20 sn'de bir (fırtınada sık), kısık
            float ruzgar = Mathf.InverseLerp(0.45f, 1f, amgRuzgarSev);
            if (ruzgar > 0f)
            {
                if (simdi >= amoKepSonraki)
                {
                    amoKepSonraki = simdi + Mathf.Lerp(20f, 6f, ruzgar) * UnityEngine.Random.Range(0.6f, 1.3f);
                    AmoKepenkTikirdat(Mathf.Lerp(0.5f, 0.85f, ruzgar), false);
                }
            }
            else if (amoKepSonraki < simdi + 4f) amoKepSonraki = simdi + 4f;
            float t = simdi - amoKepBas;
            const float Sure = 0.38f;
            if (t < 0f || t > Sure)
            {
                U.Goster(amoKepKap, false);
                return;
            }
            U.Goster(amoKepKap, true);
            // kopyanın içi: o anki yamalar (aynı saydamlıkla), kapı parıltısı ve sönük floresan (aynı renk / saydamlık)
            if (amoKepIsikKap != null)
            {
                foreach (var kv in amoKepYama) if (kv.Value != null) U.Goster(kv.Value, false);
                for (int i = 0; i < amoYamaKod.Count; i++)
                {
                    string kod = amoYamaKod[i];
                    if (!amoKepYama.TryGetValue(kod, out var el))
                    {
                        var d = AnaMenuGaraj.IsikYamasi(kod);
                        el = null;
                        if (d != null)
                        {
                            el = U.Gecirgen(amoKepIsikKap, "am-oy-katman");
                            el.style.backgroundImage = new StyleBackground(d);
                            el.style.left = 0; el.style.top = 0;
                            el.style.width = Length.Percent(100f); el.style.height = Length.Percent(100f);
                        }
                        amoKepYama[kod] = el;
                    }
                    if (el == null) continue;
                    U.Goster(el, true);
                    el.style.opacity = amoYamaOp[i];
                    el.BringToFront();
                }
            }
            if (amoKepKapi != null && amgKapiParilti != null)
            {
                amoKepKapi.style.opacity = amgKapiParilti.style.opacity;
                amoKepKapi.style.unityBackgroundImageTintColor = amgKapiParilti.style.unityBackgroundImageTintColor;
            }
            if (amoKepFl != null && amgFlYama != null) amoKepFl.style.opacity = amgFlYama.style.opacity;
            // titreme: sönen, hızlı dikey sarsıntı (1920 genişlikte ~1,3 px), biraz da yana
            float olcek = amgDg / 1920f;
            float zarf = Mathf.Exp(-t / 0.09f) * amoKepGuc;
            float dy = 1.3f * olcek * zarf * Mathf.Sin(t * 2f * Mathf.PI * 26f);
            float dx = 0.35f * olcek * zarf * Mathf.Sin(t * 2f * Mathf.PI * 17f + 1.1f);
            if (amoKepIc != null) amoKepIc.style.translate = new Translate(dx, dy);
        }

        // ------------------------------------------------------------------ sıfırla

        /// <summary>AmgSifirla'dan ve AmoKur'un başında: öğeler ekranla birlikte gitti.</summary>
        void AmoSifirla()
        {
            amoParcalar.Clear();
            AmkSifirla();
            amoSicakKap = amoSicakTuval = null;
            amoVeri = null;
            amoSon = 0f;
            amoYamaKod.Clear();
            amoYamaOp.Clear();
            amoYamaSira = "";
            amoSaatSicak = amoSaatHalka = null;
            amoSaatOynuyor = false;
            amoZilSicak = amoZilHalka = null;
            amoKepSicak = amoKepKap = amoKepIc = amoKepTaban = amoKepKapi = amoKepFl = amoKepCizgi = amoKepIsikKap = null;
            amoKepYama.Clear();
            amoKepBas = -10f;
            amoKepUst = false;
        }
    }
}
