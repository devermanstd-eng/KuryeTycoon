using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Kurulum sahnesinde tıklanabilir bir nesne (yerlesim.json > etkilesimler; Tools/Blender/kurulum_sahne.py yazar).
    /// x0..y1: sıcak nokta; kx0..ky1: karelerin (e_&lt;kod&gt;_&lt;k&gt;.png, varsa _ana / _ikincil) sahnedeki yeri (0–1).
    /// tur: "dizi" (kareler oynar, tabana döner) | "cark" (döngüsel: kare + 1 eşit duruş tam tur eder; tıklayınca döner,
    /// yavaşlayarak durur ve durduğu karede kalır: pedal) | "anahtar" (tıkla: yama kalır; yine tıkla: kalkar. kare &gt; 1 ise kareler
    /// ileri oynar ve son karede kalır, yine tıklayınca geri oynar: dizüstünün kapağı) | "saat" (ibresiz kadran yaması hep durur,
    /// ibreleri arayüz çizer; cx, cy merkez, r kadran yarıçapı = resim genişliğinin oranı) | "secim" (tıklanmaz; kareyi arayüz
    /// seçer ve yumuşak geçişle gösterir. "kupa": kurulum formundaki zorluğa göre masadaki fincan: kare 1 Kolay (dolu), 2 Zor
    /// (boş, devrik + faturalar), 3 / 4 aynı ikisi masa lambası sönükken; Normal'de yama yok. cx, cy, r: fincanın ağzı, buhar).
    /// yazilar: karelerle birlikte yer değiştiren baskılar (mont sallanırken göğsündeki şirket adı ve altındaki satır); eski
    /// yerlesim.json'da yok (boş: yazı taban yerinde kalır ama yamanın üstünde görünür).
    /// </summary>
    [Serializable]
    public class KsEtkilesim
    {
        public string kod, tur, ses;
        public int kare, tekrar;
        public float fps;
        public float x0, y0, x1, y1, kx0, ky0, kx1, ky1;
        public bool ana, ikincil;
        public float cx, cy, r;
        public KsKareYazi[] yazilar;
    }

    /// <summary>Bir baskı bölgesinin bir karedeki dörtgeni (KsYazi ile aynı alanlar: merkez, sağ ve alt kenar ortasına vektörler; 0–1).</summary>
    [Serializable]
    public class KsDortgen { public float cx, cy, ux, uy, vx, vy; }

    /// <summary>Etkileşimin kareleriyle birlikte hareket eden baskı: kod = yerlesim.json &gt; yazilar'daki kod; kare[k] = (k + 1). karedeki dörtgen.</summary>
    [Serializable]
    public class KsKareYazi { public string kod; public KsDortgen[] kare; }

    /// <summary>
    /// Kurulum sahnesinin etkileşim sesleri: dosya yok, koddan sentezlenir (SesSentez) ve GameSounds üzerinden efekt ses
    /// düzeyiyle çalınır (Ayarlar > Ses kapalıysa çalmaz). zil: iki vuruşlu çan ("çın çın"); pedal: zincir / serbest dişli
    /// tıkırtısı; tik: anahtar tıkı; mont: naylon mont hışırtısı (itişte, geri salınımda daha hafif) + askının kancada hafif
    /// gıcırtısı (u248); saat: hızlanan tik taklar; kapak: dizüstü kapağının kapanışı (hava + yumuşak "tok"); fermuar /
    /// fermuar_ac: teslimat çantasının kapağı açılırken / kapanırken gerçek fermuar ("zzzrrt": hızlanıp yavaşlayan düzensiz diş
    /// tıkırtıları, kumaş sürtünmesi, sonunda sürgünün duruş tıkı; açılırken tizleşir, kapanırken pesleşir; u248);
    /// anahtar: anahtar şıkırtısı (Kayıtlı oyunlar ekranındaki askılık, u248; ilk itişte birkaç parlak metal vuruş + halka,
    /// sonra salınımın uçlarında seyrek; üç çeşit, rastgele). Bilinmeyen ad (ör. "kapak_ac": kapak açılırken) tık sesi çalar.
    /// </summary>
    public static partial class KurulumSesleri
    {
        const int Hiz = 44100;
        static readonly Dictionary<string, AudioClip> klipler = new Dictionary<string, AudioClip>();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi() { klipler.Clear(); }

        /// <summary>Anahtar şıkırtısının çeşit sayısı (her çalışta biri rastgele: aynı ses art arda tekrarlanmasın).</summary>
        const int AnahtarCesit = 3;

        /// <param name="carpan">Ses düzeyinin çarpanı (0–1; ör. anahtarlara hafif dokunuş daha kısık).</param>
        public static void Cal(string ad, float carpan = 1f)
        {
            if (string.IsNullOrEmpty(ad) || !GameSounds.Enabled || Application.isBatchMode) return;
            if (CanliCal(ad, carpan)) return;   // u252: gerçekçi zil / pedal ve canlı sahne sesleri (UiKurulumSesleriCanli.cs)
            string anahtar = ad == "anahtar" ? "anahtar#" + UnityEngine.Random.Range(0, AnahtarCesit) : ad;
            if (!klipler.TryGetValue(anahtar, out var k) || k == null)
            {
                float[] d = ad switch
                {
                    "zil" => Zil(),
                    "pedal" => Pedal(),
                    "mont" => Mont(),
                    "saat" => Saat(),
                    "kapak" => Kapak(),
                    "fermuar" => Fermuar(true),
                    "fermuar_ac" => Fermuar(false),
                    "anahtar" => Anahtar(anahtar[anahtar.Length - 1] - '0'),
                    _ => Tik(),
                };
                k = SesSentez.Klip("Kurulum_" + anahtar, d, Hiz);
                klipler[anahtar] = k;
            }
            float ses = ad == "zil" ? 0.55f : ad == "mont" ? 0.42f : ad == "tik" ? 0.6f : ad == "kapak" ? 0.55f
                      : ad == "anahtar" ? 0.5f : 0.45f;
            GameSounds.PlayKlip(k, ses * Mathf.Clamp01(carpan));
        }

        /// <summary>
        /// Bant geçiren süzgeç (ikinci derece, tepe kazancı 1), yerinde. f0 → f1: merkez frekansı dizi boyunca kayar (f1 &lt;= 0: sabit).
        /// SesSentez.AlcakGecir döngü için başı sondan ısıtır; tek seferlik seslerde başa kuyruk taşımasın diye ayrı.
        /// </summary>
        static void Bant(float[] d, float f0, float q, float f1 = 0f)
        {
            float b0 = 0f, b2 = 0f, a1 = 0f, a2 = 0f, x1 = 0f, x2 = 0f, y1 = 0f, y2 = 0f;
            int n = d.Length;
            for (int i = 0; i < n; i++)
            {
                if ((i & 31) == 0)
                {
                    float f = f1 > 0f ? Mathf.Lerp(f0, f1, i / (float)Mathf.Max(1, n - 1)) : f0;
                    float w = SesSentez.Pi2 * Mathf.Min(f, Hiz * 0.45f) / Hiz, al = Mathf.Sin(w) / (2f * q), a0 = 1f + al;
                    b0 = al / a0; b2 = -al / a0; a1 = -2f * Mathf.Cos(w) / a0; a2 = (1f - al) / a0;
                }
                float x = d[i], y = b0 * x + b2 * x2 - a1 * y1 - a2 * y2;
                x2 = x1; x1 = x; y2 = y1; y1 = y;
                d[i] = y;
            }
        }

        static float[] Kopya(float[] d) => (float[])d.Clone();

        /// <summary>
        /// Küçük metal vuruşu ("tink"): ince metal plakanın uyumsuz üst tonları (her biri kendi hızıyla söner, frekanslar her
        /// vuruşta biraz kayar) + çarpmanın çok kısa tıkı. f: temel (Hz), sonum: sönme hızı (1/sn; küçük = uzun çınlama, halka).
        /// </summary>
        static void Tink(float[] d, System.Random r, double basSn, float f, float ses, float sonum)
        {
            float[] oran = { 1f, 1.52f, 2.11f, 2.79f, 3.93f }, us = { 1f, 0.55f, 0.42f, 0.28f, 0.16f };
            var fk = new float[oran.Length];
            var faz = new float[oran.Length];
            for (int k = 0; k < oran.Length; k++)
            {
                fk[k] = f * oran[k] * (1f + 0.03f * ((float)r.NextDouble() * 2f - 1f));
                faz[k] = (float)r.NextDouble() * SesSentez.Pi2;
            }
            int b = (int)(basSn * Hiz), uz = (int)(Mathf.Min(0.5f, 5f / sonum) * Hiz), tik = (int)(0.0015f * Hiz);
            float onceki = 0f;
            for (int j = 0; j < uz && b + j < d.Length; j++)
            {
                if (b + j < 0) continue;
                float t = j / (float)Hiz, w = 0f;
                for (int k = 0; k < oran.Length; k++)
                    if (fk[k] < Hiz * 0.43f) w += us[k] * Mathf.Sin(SesSentez.Pi2 * fk[k] * t + faz[k]) * Mathf.Exp(-t * sonum * (1f + 0.7f * k));
                w *= Mathf.Min(1f, t / 0.0006f);
                if (j < tik)
                {
                    float g = (float)r.NextDouble() * 2f - 1f;
                    w += (g - onceki) * 0.5f * Mathf.Exp(-t * 2500f);   // kaba yüksek geçiren: çarpmanın tıkı
                    onceki = g;
                }
                d[b + j] += w * ses;
            }
        }

        /// <summary>
        /// Anahtar şıkırtısı (çeşit c): ilk itişte 4–6 parlak vuruş art arda (anahtarlar birbirine; her üçüncüsü halka: daha pes,
        /// uzun çınlar), sonra takım salınırken dönüş uçlarında (ilk uç ~0,18 sn, sonra her ~0,37 sn: UiKayitlarCanli.cs > KycAnahtarFrekans
        /// 1,35 Hz; genlik ~0,7 sn'de 1/e) gittikçe kısık birer ikişer şıkırtı. ~1,5 sn.
        /// </summary>
        static float[] Anahtar(int c)
        {
            var d = new float[(int)(1.6f * Hiz)];
            var r = new System.Random(31 + c);
            double t = 0.004;
            int n = 4 + r.Next(3);
            for (int i = 0; i < n; i++)
            {
                bool halka = i % 3 == 2;
                float f = halka ? 1700f + 600f * (float)r.NextDouble() : 2700f + 2600f * (float)r.NextDouble();
                float ses = 0.6f + 0.4f * (float)r.NextDouble() * (1f - i / (float)(n + 1));
                Tink(d, r, t, f, ses, halka ? 16f : 30f + 20f * (float)r.NextDouble());
                t += 0.016 + 0.045 * r.NextDouble();
            }
            float[] uc = { 0.42f, 0.22f, 0.11f };
            for (int k = 0; k < uc.Length; k++)
            {
                int m = k == uc.Length - 1 ? 1 : 1 + r.Next(2);
                for (int j = 0; j < m; j++)
                {
                    double tt = 0.18 + 0.37 * (k + 1) + 0.05 * (r.NextDouble() * 2.0 - 1.0) + j * 0.03;
                    Tink(d, r, tt, 2600f + 2700f * (float)r.NextDouble(), uc[k] * (0.7f + 0.3f * (float)r.NextDouble()), 30f + 20f * (float)r.NextDouble());
                }
            }
            SesSentez.Normallestir(d, 0.7f);
            return d;
        }

        /// <summary>Bisiklet zili: iki vuruş, her biri kısa metalik çarpma + uyumsuz üst tonlu çan.</summary>
        static float[] Zil()
        {
            var d = new float[(int)(1.1f * Hiz)];
            float[] ust = { 2.76f, 5.4f, 8.93f }, ustSes = { 0.45f, 0.22f, 0.08f };
            foreach (double bas in new[] { 0.0, 0.17 })
            {
                int b = (int)(bas * Hiz);
                for (int j = 0; j < (int)(0.02f * Hiz) && b + j < d.Length; j++)
                {
                    float t = j / (float)Hiz;
                    d[b + j] += Mathf.Sin(SesSentez.Pi2 * 6200f * t) * Mathf.Exp(-t * 220f) * 0.3f;
                }
                SesSentez.Vurmali(d, Hiz, bas + 0.004, 2093f, 0.6f, 0.16f, ust, ustSes, false);
                SesSentez.Vurmali(d, Hiz, bas + 0.004, 2110f, 0.25f, 0.2f, ust, ustSes, false);   // hafif vuru: çan titreşimi
            }
            SesSentez.Normallestir(d, 0.85f);
            return d;
        }

        static void Tikirti(float[] d, System.Random r, double basSn, float f, float ses, float sonum)
        {
            int b = (int)(basSn * Hiz);
            for (int j = 0; j < (int)(0.03f * Hiz) && b + j < d.Length; j++)
            {
                float t = j / (float)Hiz;
                float g = (float)r.NextDouble() * 2f - 1f;
                d[b + j] += (g * 0.55f + Mathf.Sin(SesSentez.Pi2 * f * t) * 0.6f) * Mathf.Exp(-t * sonum) * ses;
            }
        }

        /// <summary>Pedal iki tur: serbest dişlinin tıkırtısı (hızlanıp yavaşlar) ve altında hafif zincir hışırtısı.</summary>
        static float[] Pedal()
        {
            var d = new float[(int)(1.5f * Hiz)];
            var r = new System.Random(5);
            double t = 0.01;
            int n = 0;
            while (t < 1.38)
            {
                Tikirti(d, r, t, 3100f + 500f * (float)r.NextDouble(), n % 2 == 0 ? 0.9f : 0.6f, 260f);
                float p = (float)(t / 1.4);
                t += 0.085 - 0.045 * Mathf.Sin(p * Mathf.PI);     // ortada sık, başta ve sonda seyrek
                n++;
            }
            var h = SesSentez.Beyaz(d.Length, r);
            SesSentez.AlcakGecir(h, Hiz, 1400f);
            for (int j = 0; j < d.Length; j++)
            {
                float p = j / (float)d.Length;
                d[j] += h[j] * 0.12f * Mathf.Sin(p * Mathf.PI);
            }
            SesSentez.Normallestir(d, 0.8f);
            return d;
        }

        /// <summary>Anahtar tıkı: çok kısa parlak çarpma + alçak "tok".</summary>
        static float[] Tik()
        {
            var d = new float[(int)(0.12f * Hiz)];
            var r = new System.Random(3);
            Tikirti(d, r, 0.0, 2400f, 1f, 420f);
            for (int j = 0; j < d.Length; j++)
            {
                float t = j / (float)Hiz;
                d[j] += Mathf.Sin(SesSentez.Pi2 * 190f * t) * Mathf.Exp(-t * 70f) * 0.5f;
            }
            Tikirti(d, r, 0.022, 1700f, 0.45f, 500f);
            SesSentez.Normallestir(d, 0.85f);
            return d;
        }

        /// <summary>Yumuşak kabarma zarfı: t &lt; bas'ta 0; atak sn'de 1'e çıkar, sonra son sn ile söner.</summary>
        static float Kabarma(float t, float bas, float atak, float son)
        {
            float u = t - bas;
            if (u < 0f) return 0f;
            return Mathf.Min(1f, u / atak) * Mathf.Exp(-Mathf.Max(0f, u - atak) / son);
        }

        /// <summary>
        /// Mont (u248, eski: alçak geçirgenden geçmiş düz gürültü, üç eşit dalga: "garip"). Şişme montun naylon kumaşı: iki bantta
        /// (~2,4 ve ~5,2 kHz) süzülmüş gürültü, düzensiz kısa çıtırtı tanecikleriyle (naylon kırışması) dokulanır; altında
        /// alçak (~420 Hz) yumuşak kumaş / hava kütlesi. Zarf sallanmaya uyar: itişte hızlı kabarır (~0,03 sn), geri salınımda
        /// (~0,4 sn) daha hafif, üçüncüsü çok hafif. Askının tel kancası iki kez hafifçe gıcırdar (sürtünmeli kayma: 150 → 200 Hz
        /// darbe dizisi, ~1,15 ve ~2,65 kHz rezonans). ~0,95 sn.
        /// </summary>
        static float[] Mont()
        {
            var r = new System.Random(9);
            int n = (int)(0.95f * Hiz);
            var g = SesSentez.Beyaz(n, r);
            var ust = Kopya(g);
            Bant(ust, 2400f, 0.7f);
            var tiz = Kopya(g);
            Bant(tiz, 5200f, 0.9f);
            var alt = SesSentez.Beyaz(n, r);
            Bant(alt, 420f, 0.6f);
            // naylon çıtırtısı: 2–8 ms'lik yarım sinüs tanecikleri, 4–24 ms aralıkla
            var cit = new float[n];
            int i = 0;
            while (i < n)
            {
                int L = (int)((0.002f + 0.006f * (float)r.NextDouble()) * Hiz);
                float a = 0.3f + 0.7f * (float)r.NextDouble();
                for (int j = 0; j < L && i + j < n; j++) cit[i + j] += a * Mathf.Sin(Mathf.PI * j / Mathf.Max(1, L - 1));
                i += (int)((0.004f + 0.02f * (float)r.NextDouble()) * Hiz);
            }
            var d = new float[n];
            for (int j = 0; j < n; j++)
            {
                float t = j / (float)Hiz;
                float zarf = Kabarma(t, 0f, 0.03f, 0.13f) + 0.38f * Kabarma(t, 0.40f, 0.07f, 0.13f) + 0.13f * Kabarma(t, 0.78f, 0.07f, 0.10f);
                d[j] = (ust[j] * 0.8f + tiz[j] * 0.5f) * (0.45f + 0.55f * cit[j]) * zarf + alt[j] * zarf * 0.55f;
            }
            // askının gıcırtısı: kancada sürtünmeli kayma (darbe dizisi) iki rezonanstan geçer
            float[][] gic = { new[] { 0.15f, 0.16f }, new[] { 0.55f, 0.07f } };
            foreach (var gg in gic)
            {
                var tr = new float[n];
                int b = (int)(gg[0] * Hiz), L = (int)(0.12f * Hiz);
                float faz = 0f;
                for (int j = 0; j < L && b + j < n; j++)
                {
                    faz += (150f + 50f * j / (float)L) / Hiz;
                    if (faz >= 1f) { faz -= 1f; tr[b + j] += 1f; }
                }
                var r1 = Kopya(tr);
                Bant(r1, 1150f, 14f);
                var r2 = tr;
                Bant(r2, 2650f, 16f);
                for (int j = 0; j < L && b + j < n; j++)
                {
                    float zarf = Mathf.Pow(Mathf.Sin(Mathf.PI * j / (float)L), 0.7f);
                    d[b + j] += (r1[b + j] + 0.6f * r2[b + j]) * zarf * gg[1] * 40f;
                }
            }
            SesSentez.Normallestir(d, 0.65f);
            return d;
        }

        /// <summary>
        /// Dizüstü kapağı kapanırken: kısa hava hışırtısı, kapak oturduğunda (~0,18 sn; kapanış kareleri 7 kare / 40 fps) yumuşak alçak
        /// "tok" ve mıknatısın küçük tıkı.
        /// </summary>
        static float[] Kapak()
        {
            var d = new float[(int)(0.48f * Hiz)];
            var r = new System.Random(17);
            var h = SesSentez.Beyaz(d.Length, r);
            SesSentez.AlcakGecir(h, Hiz, 1100f);
            const float vurus = 0.18f;   // kapağın oturduğu an: kare sayısı / fps (yerlesim.json > dizustu)
            for (int j = 0; j < d.Length; j++)
            {
                float t = j / (float)Hiz;
                float hava = Mathf.Clamp01(t / vurus);
                d[j] += h[j] * 0.10f * hava * hava * (t < vurus ? 1f : Mathf.Exp(-(t - vurus) * 60f));
                if (t >= vurus)
                {
                    float u = t - vurus;
                    d[j] += Mathf.Sin(SesSentez.Pi2 * 118f * u) * Mathf.Exp(-u * 36f) * 0.8f
                          + Mathf.Sin(SesSentez.Pi2 * 236f * u) * Mathf.Exp(-u * 60f) * 0.25f
                          + h[j] * 0.3f * Mathf.Exp(-u * 70f);
                }
            }
            Tikirti(d, r, vurus + 0.006, 2100f, 0.22f, 650f);
            SesSentez.Normallestir(d, 0.75f);
            return d;
        }

        /// <summary>
        /// Fermuar (u248; eski: eşit aralıklı tıkırtı dizisi, "çıt çıt"). Gerçek fermuarda sürgü dişleri çok hızlı ve düzensiz
        /// geçer ("zzzrrt"): diş tıkları çok kısa gürültü vuruşlarıdır; hızı çekiş boyunca artıp azalır (saniyede ~110 → ~410 → ~110),
        /// aralıkları ve güçleri ±%25 düzensiz. Diş dizisi bir rezonanstan geçer (çantanın kumaşı ve sürgü): açılırken 1,5 → 2,7 kHz
        /// tizleşir, kapanırken 2,6 → 1,5 kHz pesleşir; ayrıca ~4,2 kHz parlaklık ve hafif kumaş sürtünmesi (~3 kHz hışırtı). Sonda
        /// sürgünün duruşa çarpma tıkı ve küçük "tok" (kapanışta daha hafif). Diş dizisi ~0,25 sn: kapak kareleri 5 kare / 24 fps
        /// (0,21 sn; yerlesim.json > canta) ile birlikte başlar, biraz sonra biter. ~0,36 sn.
        /// </summary>
        static float[] Fermuar(bool acilis)
        {
            const float T = 0.25f;
            int n = (int)(0.36f * Hiz);
            var r = new System.Random(acilis ? 21 : 22);
            var dis = new float[n];
            double t = 0.003;
            while (t < T)
            {
                float p = (float)(t / T);
                float hiz = 110f + 300f * Mathf.Pow(Mathf.Sin(Mathf.PI * Mathf.Min(1f, p)), 0.8f);   // diş / sn
                int b = (int)(t * Hiz), L = (int)(0.0012f * Hiz);
                float a = (0.5f + 0.5f * (float)r.NextDouble()) * (0.6f + 0.4f * Mathf.Sin(Mathf.PI * p));
                for (int j = 0; j < L && b + j < n; j++)
                    dis[b + j] += ((float)r.NextDouble() * 2f - 1f) * a * Mathf.Exp(-j / (0.00035f * Hiz));
                t += (1.0 / hiz) * (0.75 + 0.5 * r.NextDouble());
            }
            var ton = Kopya(dis);
            Bant(ton, acilis ? 1500f : 2600f, 3f, acilis ? 2700f : 1500f);
            var parlak = Kopya(dis);
            Bant(parlak, 4200f, 1.2f);
            var sur = SesSentez.Beyaz(n, r);
            Bant(sur, 3000f, 0.8f);
            var d = new float[n];
            for (int j = 0; j < n; j++)
            {
                float u = j / (float)Hiz;
                d[j] = ton[j] * 1.6f + parlak[j] * 0.6f + dis[j] * 0.15f + sur[j] * 0.10f * Mathf.Sin(Mathf.PI * Mathf.Clamp01(u / T));
            }
            // sürgü duruşa çarpar: kısa metal tık + küçük alçak "tok"
            int vb = (int)((T + 0.008f) * Hiz);
            float fTik = acilis ? 1700f : 1400f, gTik = acilis ? 0.55f : 0.35f, gTok = acilis ? 0.3f : 0.18f;
            for (int j = 0; j < (int)(0.04f * Hiz) && vb + j < n; j++)
            {
                float u = j / (float)Hiz;
                d[vb + j] += (Mathf.Sin(SesSentez.Pi2 * fTik * u) * 0.5f + ((float)r.NextDouble() * 2f - 1f) * 0.4f) * Mathf.Exp(-u * 700f) * gTik
                           + Mathf.Sin(SesSentez.Pi2 * 260f * u) * Mathf.Exp(-u * 90f) * gTok;
            }
            SesSentez.Normallestir(d, 0.7f);
            return d;
        }

        /// <summary>Saat kurma: hızlanıp yavaşlayan tik taklar.</summary>
        static float[] Saat()
        {
            var d = new float[(int)(1.7f * Hiz)];
            var r = new System.Random(13);
            double t = 0.01;
            int n = 0;
            while (t < 1.6)
            {
                Tikirti(d, r, t, n % 2 == 0 ? 2300f : 1750f, 0.8f, 340f);
                float p = (float)(t / 1.6);
                t += 0.16 - 0.11 * Mathf.Sin(p * Mathf.PI);
                n++;
            }
            SesSentez.Normallestir(d, 0.7f);
            return d;
        }
    }

    /// <summary>
    /// Kurulum sahnesinin etkileşimleri (UiKurulumSahne.cs'e ek). Sahne önceden çizilmiş bir resim; Blender betiği her etkileşimli
    /// nesnenin resimdeki dikdörtgenini ve hareketli kısımların küçük kare dizilerini üretir. Burada: görünmez sıcak noktalar
    /// (fare üstüne gelince yumuşak parıltı, imleç ve kısa ipucu), tıklayınca ses ve kareler:
    ///   pedal (aynakol döner, yavaşlayarak durur ve durduğu açıda kalır; sonraki çevirme oradan sürer) · zil (çın çın) ·
    ///   mont (askıda sallanır: sahne resmi ağ olarak bükülür, gölgesi ve göğsündeki baskılarla birlikte; UiKurulumMont.cs) · lamba (aç / kapat) · dizüstü (kapak kapanır, ekran
    ///   söner; yine tıklayınca açılır) · saat (ibreler ve saniye gerçek saati gösterir; tıklayınca hızlı tur) · güneş hüzmesinde
    ///   süzülen toz parıltıları (tıklanmaz) · teslimat çantası (kapağı açılır, içindeki koli görünür; yine tıklayınca kapanır) ·
    ///   kupa (tıklanmaz: formdaki zorluğa göre değişir; Kolay'da dolu ve buharı tüter, Normal'de ince buhar, Zor'da boş + faturalar).
    /// Katman sırası: sahne, boyanan katmanlar, yama (opak, kenarı yumuşak), yamanın boyanan katmanları (şirket rengiyle):
    /// hareket eden parça boyalı parçanın önünden geçse de doğru görünür, renk seçimi bozulmaz. Kareler ilk kez üstüne
    /// gelindiğinde yüklenir; kare dosyaları yoksa (henüz üretilmedi) yalnız ses çalar. Sıcak noktalar formun altındadır.
    /// </summary>
    public partial class GameUI
    {
        class KeDurum
        {
            public KsEtkilesim e;
            public VisualElement sicak, yama, yamaAna, yamaIki, kadran;
            /// <summary>Saat ibreleri: [0] akrep, [1] yelkovan, [2] saniye; gölgeleri aynı sırada.</summary>
            public VisualElement[] ibre, ibreGolge;
            public Texture2D[] kare, kareAna, kareIki;
            public bool yuklendi, oynuyor, acik;
            public float bas = -99f;
            /// <summary>Çok kareli anahtar: kare konumu (0 taban … kare son kare) ve son güncelleme zamanı.</summary>
            public float konum, sonZaman;
            public int sonKare = -2;
            /// <summary>Çark (pedal): açı (derece, 0–360; 0 = taban duruş) ve açısal hız (derece / sn).</summary>
            public float aci, hiz;
            /// <summary>Yamanın örttüğü baskılar (yamanın üstüne alınır; kare verisi varsa karelerle birlikte yer değiştirir).</summary>
            public List<KeYaziBag> yazilar;
            /// <summary>
            /// Seçim (kupa): üstteki geçiş yaması (yama altta); alttaki / üstteki / hedef kare (0 tabanlı; -1 yok), alttakinin
            /// saydamlığı, üsttekinin geçişi (0–1), lamba sönük müydü, ilk kare yazıldı mı; buhar lekeleri ve gücü (0–1).
            /// </summary>
            public VisualElement yama2;
            public int altKare = -1, ustKare = -1, hedefKare = -2;
            public float altOpak, gecis, buharGuc;
            public bool sonuk, secimBasladi;
            public List<VisualElement> buhar;
            /// <summary>Askıdaki mont: kare yerine sahneyi büken ağ ve sarkaç (UiKurulumMont.cs); başka etkileşimde null.</summary>
            public KeMont mont;
        }

        /// <summary>Seçim yamasının (kupa) geçiş süresi (sn) ve buhar lekesi sayısı.</summary>
        const float KeSecimGecisSn = 0.35f;
        const int KeBuharAdet = 4;

        /// <summary>Yamanın üstünde duran bir baskı: öğesi, kare dörtgenleri (yoksa null: taban yerinde kalır) ve alt satır mı.</summary>
        class KeYaziBag { public KsYaziEl el; public KsKareYazi veri; public bool alt; }

        /// <summary>
        /// Çark fiziği (pedal): tıklama KeCarkItme kadar hız verir (rastgele: her seferinde başka açıda dursun). Yavaşlama çoğunlukla
        /// SABİT (KeCarkFren: rulman / göbek sürtünmesi) + az bir oransal pay (KeCarkSurtunme): gerçek aynakol gibi akıcı döner ve
        /// kısa sürede, sünmeden durur. (u241'de oransal pay büyüktü: son ~0,65 sn yavaş çekim gibi kare kare sürünüyordu.)
        /// KeCarkDurma'nın altında İLERİDEKİ duruşa oturur. Ortalama itmede ~0,7 sn ve ~1,4 tur. Tam tur 36 duruş (10°).
        /// </summary>
        const float KeCarkSurtunme = 0.5f, KeCarkFren = 1100f, KeCarkDurma = 230f, KeCarkEnCokHiz = 1900f;
        static readonly Vector2 KeCarkItme = new Vector2(1000f, 1500f);
        /// <summary>Çarkların son açısı (kod → derece): ekran yeniden kurulunca pedal bıraktığın yerde durur (oturum boyunca).</summary>
        static readonly Dictionary<string, float> keCarkAci = new Dictionary<string, float>();

        /// <summary>Çark mı: yeni yerleşimde tur = "cark"; eski yerleşimde pedal "dizi" yazılıydı (9 kare = 10 duruş), o da çark sayılır.</summary>
        static bool KeCarkMi(KsEtkilesim e) => e != null && (e.tur == "cark" || (e.tur == "dizi" && e.kod == "pedal"));

        readonly List<KeDurum> keListe = new List<KeDurum>();
        VisualElement keToz;
        readonly List<VisualElement> keTozlar = new List<VisualElement>();
        Color keSonAna, keSonIkincil;
        bool keBoyandi;
        static Texture2D keImlec;

        static string KeIpucu(string kod) => kod switch
        {
            "pedal" => Dil.L("Pedalı çevir"),
            "zil" => Dil.L("Zili çal"),
            "mont" => Dil.L("Montu salla"),
            "lamba" => Dil.L("Lambayı aç / kapat"),
            "dizustu" => Dil.L("Dizüstünü kapat / aç"),
            "saat" => Dil.L("Saati kur"),
            "canta" => Dil.L("Çantayı aç / kapat"),
            _ => "",
        };

        /// <summary>KsKokKur'dan (katmanlar ve tabeladan sonra): yamalar, saat ibreleri, toz ve sıcak noktalar tuvalin içinde.</summary>
        void KeKur()
        {
            keListe.Clear();
            keTozlar.Clear();
            keToz = null;
            keBoyandi = false;
            if (ksTuval == null || ksYer == null) return;
            float oran = ksDoku != null && ksDoku.height > 0 ? ksDoku.width / (float)ksDoku.height : 16f / 9f;

            // güneş hüzmesinde süzülen toz (tıklanmaz; yeri ve boyu KeYaz'da)
            if (ksYer.toz != null && ksYer.toz.x1 > ksYer.toz.x0 && ksYer.toz.y1 > ksYer.toz.y0)
            {
                keToz = U.Gecirgen(ksTuval, "ke-toz");
                KsYuzdeYer(keToz, ksYer.toz.x0, ksYer.toz.y0, ksYer.toz.x1, ksYer.toz.y1);
                UiToz.Kur(keToz, keTozlar, 18, "ke-toz-tane");
            }

            if (ksYer.etkilesimler == null) return;
            var imlec = new UnityEngine.UIElements.Cursor { texture = KeImlecDoku(), hotspot = new Vector2(11f, 11f) };
            // önce bütün yamalar (altta), sonra sıcak noktalar (üstte)
            foreach (var e in ksYer.etkilesimler)
            {
                if (e == null || string.IsNullOrEmpty(e.kod) || e.x1 <= e.x0 || e.y1 <= e.y0) continue;
                var d = new KeDurum { e = e };
                // mont (u248): kareler yerine sahne resmi ağ olarak bükülür (gölgesiyle birlikte); ağ kurulamazsa eski kareler
                if (KeMontMi(e)) d.mont = KeMontKur(e);
                if (d.mont == null && e.kare > 0 && e.kx1 > e.kx0 && e.ky1 > e.ky0)
                {
                    d.yama = KeYamaEl(e, "ke-yama");
                    if (e.ana) d.yamaAna = KeYamaEl(e, "ke-yama", "ks-katman");
                    if (e.ikincil) d.yamaIki = KeYamaEl(e, "ke-yama", "ks-katman");
                }
                if (e.tur == "saat" && e.r > 0f)
                {
                    // kadran: ibrelerin gölgesi (biraz sağ altta, saydam), akrep, yelkovan, saniye (ucu yuvarlak), göbekler.
                    // Oranlar Blender'daki ibrelerle aynı (Kurulum3D.uss .ke-ibre); r kadranın yarıçapı.
                    var kadran = U.Gecirgen(ksTuval, "ke-kadran");
                    KsYuzdeYer(kadran, e.cx - e.r, e.cy - e.r * oran, e.cx + e.r, e.cy + e.r * oran);
                    var golge = U.Gecirgen(kadran, "ke-ibre-golge");
                    d.ibreGolge = KeIbreler(golge);
                    d.ibre = KeIbreler(kadran);
                    U.Gecirgen(kadran, "ke-ibre-gobek");
                    U.Gecirgen(kadran, "ke-ibre-gobek", "saniye");
                    d.kadran = kadran;
                    U.Goster(kadran, false);
                    KeYukle(d);                 // ibresiz kadran yaması baştan görünür
                }
                if (KeCarkMi(e) && keCarkAci.TryGetValue(e.kod, out float aci) && aci > 0.01f)
                {
                    d.aci = aci;
                    KeYukle(d);                 // pedal bırakıldığı açıda: karesi baştan görünür
                }
                if (e.tur == "secim" && d.yama != null)
                {
                    // kupa: ikinci yama (geçişte üstte belirir) ve buhar lekeleri; kareler baştan yüklenir (seçili zorluk hemen görünsün)
                    d.yama2 = KeYamaEl(e, "ke-yama");
                    KeYukle(d);
                    if (e.kod == "kupa" && e.r > 0f)
                    {
                        d.buhar = new List<VisualElement>();
                        for (int i = 0; i < KeBuharAdet; i++)
                        {
                            var b = U.Gecirgen(ksTuval, "ke-buhar");
                            // toon: yumuşak leke yerine düz daire (KurulumToon.uss .ke-buhar; satır içi resim USS'i ezerdi)
                            if (!ksToon) b.style.backgroundImage = new StyleBackground(AnaMenuGaraj.Pus);
                            d.buhar.Add(b);
                        }
                    }
                }
                keListe.Add(d);
            }
            // Yamanın örttüğü basılı armalar (çantanın önü / yanı: kapak açılınca yama çantayı örter) yamaların üstüne
            foreach (var d in keListe)
            {
                if (d.yama == null) continue;
                foreach (var k in ksArmalar)
                    if (k != null && k.a != null && k.a.cx >= d.e.kx0 && k.a.cx <= d.e.kx1 && k.a.cy >= d.e.ky0 && k.a.cy <= d.e.ky1)
                        k.dis.BringToFront();
            }
            // Yamanın örttüğü baskılar (montun göğsündeki ad ve altındaki satır) yamaların üstüne, sıcak noktaların altına
            foreach (var d in keListe)
            {
                KeYaziBagla(d, ksYazilar, false);
                KeYaziBagla(d, ksAltYazilar, true);
            }
            foreach (var d in keListe)
            {
                if (d.e.tur == "secim") continue;   // tıklanmaz: sıcak noktası yok
                var dd = d;
                // toon: sıcak noktalar tuvalin dışındaki kapta (aynı yer ve boy): fırça filtresi ipucu yazısını bozmasın
                var s = U.El(ksSicakKap ?? ksTuval, "ke-sicak");
                if (d.mont != null) s.AddToClassList("ke-mont");   // montta parıltı hafif, sallanırken yok (Kurulum3D.uss)
                KsYuzdeYer(s, d.e.x0, d.e.y0, d.e.x1, d.e.y1);
                s.style.cursor = new StyleCursor(imlec);
                var par = U.Gecirgen(s, "ke-parilti");
                // üstüne gelince yumuşak parıltı (toon'da da: düz çerçeve beğenilmedi, 14.12)
                par.style.backgroundImage = new StyleBackground(AnaMenuGorselleri.Parilti);
                U.Yazi(s, KeIpucu(d.e.kod), "ke-ipucu");
                s.RegisterCallback<PointerEnterEvent>(ev =>
                {
                    dd.sicak.AddToClassList("ust");
                    KeYukle(dd);
                    if (dd.mont != null) KeMontDokun(dd, KeYatayYer(dd.sicak, ev.localPosition.x));   // mont: değince hafifçe kıpırdar
                });
                s.RegisterCallback<PointerLeaveEvent>(_ => dd.sicak.RemoveFromClassList("ust"));
                s.RegisterCallback<ClickEvent>(ev =>
                {
                    if (ev.button != 0) return;
                    if (dd.mont != null) KeMontTikla(dd, KeYatayYer(dd.sicak, ev.localPosition.x));
                    else KeTikla(dd);
                    ev.StopPropagation();
                });
                d.sicak = s;
            }
        }

        /// <summary>Sıcak noktada yatay yer (0 sol – 1 sağ; boyu henüz yoksa orta).</summary>
        static float KeYatayYer(VisualElement s, float x)
        {
            float en = s != null ? s.layout.width : 0f;
            return en > 1f && !float.IsNaN(en) ? Mathf.Clamp01(x / en) : 0.5f;
        }

        /// <summary>
        /// Merkezi yamanın dikdörtgenine düşen baskıları yamaya bağlar ve öne alır: yama (opak kare) gösterilirken baskı altında
        /// kalıp kaybolmasın. Yerleşimde o baskının kare dörtgenleri varsa (etkilesimler &gt; yazilar) kareyle birlikte oynar.
        /// </summary>
        void KeYaziBagla(KeDurum d, List<KsYaziEl> liste, bool alt)
        {
            if ((d.yama == null && d.mont == null) || liste == null) return;   // mont: ağla birlikte bükülür (KeMontYazilar)
            var e = d.e;
            foreach (var k in liste)
            {
                if (k == null || k.a == null || k.a.cx < e.kx0 || k.a.cx > e.kx1 || k.a.cy < e.ky0 || k.a.cy > e.ky1) continue;
                KsKareYazi veri = null;
                if (e.yazilar != null)
                    foreach (var y in e.yazilar)
                        if (y != null && y.kod == k.a.kod && y.kare != null && y.kare.Length > 0) { veri = y; break; }
                if (d.yazilar == null) d.yazilar = new List<KeYaziBag>();
                d.yazilar.Add(new KeYaziBag { el = k, veri = veri, alt = alt });
                k.dis.BringToFront();
            }
        }

        /// <summary>Bağlı baskıları k. karenin (0 tabanlı; k &lt; 0: taban) dörtgenine oturtur.</summary>
        void KeYaziKare(KeDurum d, int k)
        {
            if (d.yazilar == null) return;
            foreach (var b in d.yazilar)
            {
                var yeni = b.veri != null && k >= 0 && k < b.veri.kare.Length ? b.veri.kare[k] : null;
                if (ReferenceEquals(b.el.kare, yeni)) continue;
                b.el.kare = yeni;
                KsYaziTekYerles(b.el, ksTuvalG, ksTuvalY, b.alt ? AmgMontAltMetin : ksSonAd);
            }
        }

        static VisualElement[] KeIbreler(VisualElement ust)
        {
            var saniye = U.Gecirgen(ust, "ke-ibre", "saniye");
            U.Gecirgen(saniye, "ke-ibre-ucu");
            var dizi = new[] { U.Gecirgen(ust, "ke-ibre", "akrep"), U.Gecirgen(ust, "ke-ibre", "yelkovan"), saniye };
            saniye.BringToFront();      // saniye en üstte
            return dizi;
        }

        VisualElement KeYamaEl(KsEtkilesim e, params string[] siniflar)
        {
            var y = U.Gecirgen(ksTuval, siniflar);
            KsYuzdeYer(y, e.kx0, e.ky0, e.kx1, e.ky1);
            U.Goster(y, false);
            return y;
        }

        /// <summary>Etkileşimin karelerini yükler (bir kez; ilk üstüne gelişte ya da tıklamada). Dosya yoksa kare boş kalır.</summary>
        void KeYukle(KeDurum d)
        {
            if (d.yuklendi) return;
            d.yuklendi = true;
            if (d.mont != null) return;   // ağla sallanan mont kare yüklemez
            int n = Mathf.Max(0, d.e.kare);
            d.kare = new Texture2D[n];
            d.kareAna = new Texture2D[n];
            d.kareIki = new Texture2D[n];
            for (int i = 0; i < n; i++)
            {
                string ad = KurulumSahneGorselleri.Onek + "e_" + d.e.kod + "_" + (i + 1);   // toon render varsa UI/KurulumToon/
                d.kare[i] = Resources.Load<Texture2D>(ad);
                if (d.e.ana) d.kareAna[i] = Resources.Load<Texture2D>(ad + "_ana");
                if (d.e.ikincil) d.kareIki[i] = Resources.Load<Texture2D>(ad + "_ikincil");
            }
        }

        void KeTikla(KeDurum d)
        {
            KeYukle(d);
            // çok kareli anahtarın geri dönüşü (dizüstü açılırken) ayrı ses: "<ses>_ac" (yoksa tık)
            bool geri = d.e.tur == "anahtar" && d.e.kare > 1 && d.acik;
            float simdi = Time.unscaledTime;
            // dönen çarka yine tıklanınca tıkırtı üst üste binmesin: ses en çok 0,6 sn'de bir
            if (!KeCarkMi(d.e) || simdi - d.bas > 0.6f)
            {
                // pedal (u252): serbest makara tıkırtısı dönüş hızına göre (itişin ortalamasıyla tahmin; fizik KeCarkYaz'daki gibi)
                if (KeCarkMi(d.e) && d.e.ses == "pedal")
                    KurulumSesleri.CalPedal(Mathf.Min(KeCarkEnCokHiz, d.hiz + (KeCarkItme.x + KeCarkItme.y) * 0.5f), KeCarkSurtunme, KeCarkFren, KeCarkDurma);
                else
                    KurulumSesleri.Cal(geri ? d.e.ses + "_ac" : d.e.ses);
                if (KeCarkMi(d.e)) d.bas = simdi;
            }
            if (KeCarkMi(d.e))
            {
                // pedal: bulunduğu açıdan itilir; dönerken yine tıklanırsa hızlanır
                d.hiz = Mathf.Min(KeCarkEnCokHiz, d.hiz + UnityEngine.Random.Range(KeCarkItme.x, KeCarkItme.y));
                if (!d.oynuyor) d.sonZaman = simdi;
                d.oynuyor = true;
                return;
            }
            switch (d.e.tur)
            {
                case "anahtar":
                    d.acik = !d.acik;
                    d.sonZaman = simdi;
                    break;
                default:      // dizi, saat: baştan oynar
                    d.oynuyor = true;
                    d.bas = simdi;
                    break;
            }
        }

        /// <summary>Yamayı k. kareye (0 tabanlı) çeker; k &lt; 0: gizler (taban görünür).</summary>
        void KeKareGoster(KeDurum d, int k)
        {
            if (d.sonKare == k) return;
            d.sonKare = k;
            bool varMi = k >= 0 && d.kare != null && k < d.kare.Length && d.kare[k] != null;
            KeYamaAyarla(d.yama, varMi ? d.kare[k] : null);
            KeYamaAyarla(d.yamaAna, varMi ? d.kareAna[k] : null);
            KeYamaAyarla(d.yamaIki, varMi ? d.kareIki[k] : null);
            KeYaziKare(d, varMi ? k : -1);
        }

        static void KeYamaAyarla(VisualElement y, Texture2D t)
        {
            if (y == null) return;
            if (t != null) y.style.backgroundImage = new StyleBackground(t);
            U.Goster(y, t != null);
        }

        /// <summary>KsYaz'dan her kare: oynayan kareler, açık / kapalı yamalar, saat ibreleri, toz ve yama katmanlarının rengi.</summary>
        void KeYaz()
        {
            if (!ksAktif || ksTuval == null) return;
            float simdi = Time.unscaledTime;
            if (!keBoyandi || keSonAna != primary || keSonIkincil != secondary)
            {
                keBoyandi = true;
                keSonAna = primary;
                keSonIkincil = secondary;
                foreach (var d in keListe)
                {
                    if (d.yamaAna != null) d.yamaAna.style.unityBackgroundImageTintColor = KsTon(primary);
                    if (d.yamaIki != null) d.yamaIki.style.unityBackgroundImageTintColor = KsTon(secondary);
                    if (d.mont != null) KeMontBoya(d.mont);
                }
            }
            foreach (var d in keListe)
            {
                var e = d.e;
                if (d.mont != null) { KeMontYaz(d, simdi); continue; }
                if (e.tur == "saat") { KeSaatYaz(d, simdi); continue; }
                if (e.tur == "secim") { KeSecimYaz(d, simdi); continue; }
                if (e.tur == "anahtar") { KeAnahtarYaz(d, simdi); continue; }
                if (KeCarkMi(e)) { KeCarkYaz(d, simdi); continue; }
                if (!d.oynuyor) { KeKareGoster(d, -1); continue; }
                // dizi: tek turda kareler 1..n; birden çok turda her turun sonunda bir taban karesi (tam dönüş)
                int tur = Mathf.Max(1, e.tekrar);
                int donem = tur > 1 ? e.kare + 1 : e.kare;
                int idx = Mathf.FloorToInt((simdi - d.bas) * Mathf.Max(1f, e.fps));
                if (idx >= donem * tur || e.kare <= 0) { d.oynuyor = false; KeKareGoster(d, -1); continue; }
                int k = idx % donem;
                KeKareGoster(d, k < e.kare ? k : -1);
            }
            KeTozYaz(simdi);
        }

        /// <summary>
        /// Anahtar: tek kareli (lamba) açıkken yama durur. Çok kareli (dizüstü): açılınca kareler ileri oynar (kapak kapanır) ve
        /// son karede kalır; yine tıklanınca geri oynar ve taban görünür. Yarıda tıklanırsa olduğu yerden döner.
        /// </summary>
        void KeAnahtarYaz(KeDurum d, float simdi)
        {
            int n = d.e.kare;
            if (n <= 1) { KeKareGoster(d, d.acik ? 0 : -1); return; }
            float dt = Mathf.Clamp(simdi - d.sonZaman, 0f, 0.1f);
            d.sonZaman = simdi;
            d.konum = Mathf.MoveTowards(d.konum, d.acik ? n : 0f, dt * Mathf.Max(1f, d.e.fps));
            KeKareGoster(d, Mathf.Clamp(Mathf.RoundToInt(d.konum) - 1, -1, n - 1));
        }

        /// <summary>
        /// Seçim (kupa): kurulum formundaki zorluğa göre kare: Kolay 1. kare (dolu fincan), Normal taban (yama yok), Zor 2. kare
        /// (boş, devrik fincan + fatura yığını). Masa lambası sönükken (lamba etkileşimi açık) aynı karelerin lambasız çizilmişi
        /// (3. ve 4.; dosyası yoksa yama gizlenir: lamba yamasındaki taban fincan görünür). Zorluk değişince yeni kare eskisinin
        /// üstünde KeSecimGecisSn'de belirir (tabana dönerken eskisi söner); lamba açılıp kapanınca geçişsiz (lamba yaması da öyle).
        /// Buhar: Kolay'da belirgin, Normal'de ince, Zor'da yok.
        /// </summary>
        void KeSecimYaz(KeDurum d, float simdi)
        {
            int tur = setupDifficulty == DifficultyLevel.Kolay ? 0 : setupDifficulty == DifficultyLevel.Zor ? 1 : -1;
            bool sonuk = false;
            foreach (var o in keListe)
                if (o.e.kod == "lamba") { sonuk = o.acik; break; }
            int k = tur < 0 ? -1 : (sonuk ? tur + 2 : tur);
            if (k >= 0 && (d.kare == null || k >= d.kare.Length || d.kare[k] == null)) k = -1;
            float dt = Mathf.Clamp(simdi - d.sonZaman, 0f, 0.1f);
            d.sonZaman = simdi;
            if (k != d.hedefKare || sonuk != d.sonuk)
            {
                bool aniden = !d.secimBasladi || sonuk != d.sonuk;
                d.secimBasladi = true;
                d.sonuk = sonuk;
                d.hedefKare = k;
                // süren geçiş yarıyı geçtiyse üstteki alta iner; yenisi onun üstünde belirir (hızlı art arda seçimde takılmaz)
                if (d.ustKare >= 0 && d.gecis >= 0.5f) { d.altKare = d.ustKare; d.altOpak = 1f; }
                d.ustKare = -1;
                d.gecis = 0f;
                if (aniden) { d.altKare = k; d.altOpak = k >= 0 ? 1f : 0f; }
                else if (k >= 0 && !(k == d.altKare && d.altOpak >= 1f)) d.ustKare = k;
            }
            float adim = dt / KeSecimGecisSn;
            if (d.ustKare >= 0)
            {
                d.gecis += adim;
                if (d.gecis >= 1f) { d.altKare = d.ustKare; d.altOpak = 1f; d.ustKare = -1; d.gecis = 0f; }
            }
            else if (d.hedefKare < 0 && d.altKare >= 0)
            {
                d.altOpak -= adim;
                if (d.altOpak <= 0f) { d.altKare = -1; d.altOpak = 0f; }
            }
            KeSecimEl(d, d.yama, d.altKare, d.altOpak);
            KeSecimEl(d, d.yama2, d.ustKare, Mathf.SmoothStep(0f, 1f, d.gecis));

            // buhar: küçük yumuşak lekeler fincanın ağzından yükselir, büyür, söner (ana menü garajındaki fincan gibi)
            if (d.buhar == null) return;
            float hedef = tur == 0 ? 1f : tur < 0 ? 0.45f : 0f;
            d.buharGuc = Mathf.MoveTowards(d.buharGuc, hedef, dt / 0.6f);
            float rpx = d.e.r * ksTuvalG;
            for (int i = 0; i < d.buhar.Count; i++)
            {
                var b = d.buhar[i];
                if (d.buharGuc <= 0.001f || rpx < 1f) { b.style.opacity = 0f; continue; }
                float u = Mathf.Repeat(simdi / 3.2f + i / (float)d.buhar.Count, 1f);
                float x = d.e.cx * ksTuvalG + rpx * (0.55f * Mathf.Sin(u * 5f + i * 2.1f) + 0.5f * u);
                float y = d.e.cy * ksTuvalY - rpx * (0.4f + 4.6f * u);
                float boy = rpx * (1.3f + 2.2f * u);
                b.style.translate = new Translate(x - 8f, y - 8f);
                b.style.scale = new Scale(new Vector3(boy / 16f, boy * 1.25f / 16f, 1f));
                b.style.opacity = (sonuk ? 0.11f : 0.2f) * d.buharGuc * Mathf.Sin(Mathf.PI * u);
            }
        }

        /// <summary>Seçim yamasını k. kareye (0 tabanlı; k &lt; 0: gizli) ve saydamlığa çeker; resim yalnız değişince yazılır.</summary>
        static void KeSecimEl(KeDurum d, VisualElement y, int k, float opak)
        {
            if (y == null) return;
            var t = k >= 0 && opak > 0.001f && d.kare != null && k < d.kare.Length ? d.kare[k] : null;
            if (!ReferenceEquals(y.userData, t))
            {
                y.userData = t;
                if (t != null) y.style.backgroundImage = new StyleBackground(t);
            }
            U.Goster(y, t != null);
            if (t != null) y.style.opacity = opak;
        }

        /// <summary>
        /// Çark (pedal): kare + 1 duruş tam tur eder (duruş 0 = taban resim, p. duruş = p. kare). Açı hızla ilerler, hız sürtünmeyle
        /// düşer; durunca en yakın duruşa oturur ve ORADA KALIR (tabana dönmez). Sonraki tıklama aynı açıdan devam eder.
        /// </summary>
        void KeCarkYaz(KeDurum d, float simdi)
        {
            int n = d.e.kare + 1;
            if (d.e.kare <= 0) return;
            float adim = 360f / n;
            if (d.oynuyor)
            {
                float dt = Mathf.Clamp(simdi - d.sonZaman, 0f, 0.1f);
                d.sonZaman = simdi;
                d.aci += d.hiz * dt;
                d.hiz -= (d.hiz * KeCarkSurtunme + KeCarkFren) * dt;
                if (d.hiz <= KeCarkDurma)
                {
                    d.hiz = 0f;
                    d.oynuyor = false;
                    // ileriye, bir sonraki duruşa oturur: bu hızda kalan doğal yol ~bir duruş kadar. Böylece son birkaç kare tek tek,
                    // uzun aralıklarla gelmez (eskiden en yakına yuvarlanırdı ve sona doğru yavaş çekim gibi kare kare sürünürdü)
                    d.aci = Mathf.Ceil(d.aci / adim - 0.001f) * adim;
                }
                d.aci = Mathf.Repeat(d.aci, 360f);
                keCarkAci[d.e.kod] = d.aci;
            }
            int p = Mathf.RoundToInt(d.aci / adim) % n;
            KeKareGoster(d, p - 1);   // p = 0: taban (yama gizli)
        }

        /// <summary>Saat: ibresiz kadran yaması varsa arayüz ibreleri gerçek saati gösterir (saniye atar); tıklanınca 1,6 sn hızlı tur.</summary>
        void KeSaatYaz(KeDurum d, float simdi)
        {
            bool yama = d.kare != null && d.kare.Length > 0 && d.kare[0] != null;
            KeKareGoster(d, yama ? 0 : -1);
            if (d.kadran == null) return;
            U.Goster(d.kadran, yama);
            if (!yama) return;
            var t = DateTime.Now;
            float dk = t.Minute + t.Second / 60f;
            float yel = dk * 6f, akr = ((t.Hour % 12) + dk / 60f) * 30f, sn = t.Second * 6f;
            if (d.oynuyor)
            {
                float p = (simdi - d.bas) / 1.6f;
                if (p >= 1f) d.oynuyor = false;
                else
                {
                    float y = 1f - Mathf.Pow(1f - Mathf.Clamp01(p), 3f);
                    yel += 1080f * y;
                    akr += 360f * y;
                    sn += 2160f * y;
                }
            }
            float[] acilar = { akr, yel, sn };
            for (int i = 0; i < 3; i++)
            {
                var a = new Rotate(new Angle(acilar[i], AngleUnit.Degree));
                if (d.ibre != null && i < d.ibre.Length) d.ibre[i].style.rotate = a;
                if (d.ibreGolge != null && i < d.ibreGolge.Length) d.ibreGolge[i].style.rotate = a;
            }
        }

        /// <summary>Hüzme sol üstten sağ alta iner: toz alanının köşegeni çevresinde parlak, uzakta sönük.</summary>
        static readonly UiToz.Isik keHuzme = (x, y) => Mathf.Clamp01(1f - Mathf.Abs((y - 0.15f) - x * 0.85f) * 2.2f);

        /// <summary>Güneş hüzmesinde süzülen toz taneleri (hareket UiToz'da; ödül duvarı da aynısını kullanır).</summary>
        void KeTozYaz(float simdi) => UiToz.Yaz(keToz, keTozlar, simdi, keHuzme);

        /// <summary>Sıcak noktaların imleci: sıcak renkli küçük halka (koddan, bir kez).</summary>
        static Texture2D KeImlecDoku()
        {
            if (keImlec != null) return keImlec;
            const int n = 24;
            keImlec = new Texture2D(n, n, TextureFormat.RGBA32, false) { name = "Kurulum_imlec", filterMode = FilterMode.Bilinear, hideFlags = HideFlags.DontSave };
            var px = new Color32[n * n];
            float m = (n - 1) * 0.5f;
            for (int y = 0; y < n; y++)
                for (int x = 0; x < n; x++)
                {
                    float r = Mathf.Sqrt((x - m) * (x - m) + (y - m) * (y - m));
                    float halka = Mathf.Clamp01(1.6f - Mathf.Abs(r - 7.5f));
                    float golge = Mathf.Clamp01(2.6f - Mathf.Abs(r - 7.5f)) * 0.55f;
                    float nokta = Mathf.Clamp01(2.2f - r);
                    float af = Mathf.Max(Mathf.Max(halka, nokta), golge);
                    float ac = Mathf.Max(halka, nokta);
                    px[y * n + x] = new Color32((byte)(40 + 215 * ac), (byte)(26 + 190 * ac), (byte)(10 + 130 * ac), (byte)Mathf.RoundToInt(af * 255f));
                }
            keImlec.SetPixels32(px);
            keImlec.Apply(false, false);
            return keImlec;
        }

        /// <summary>KsSifirla'dan: elemanlar ekranla birlikte yok edildi.</summary>
        void KeSifirla()
        {
            keListe.Clear();
            keTozlar.Clear();
            keToz = null;
            keBoyandi = false;
        }
    }
}
