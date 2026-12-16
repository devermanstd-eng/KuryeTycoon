using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Ayarlar sahnesinin (atölye köşesi) etkileşim sesleri: dosya yok, koddan sentezlenir (SesSentez) ve GameSounds üzerinden
    /// efekt ses düzeyiyle çalınır (Ayarlar &gt; Ses kapalıysa çalmaz). Kurulum seslerinin (UiKurulumEtkilesim.cs &gt; KurulumSesleri)
    /// dili ve düzeyleri; ayrı dosyada ki iki sahnenin sesleri birbirine karışmasın. UiAyarlarAletler.cs çalar.
    ///  • alet_metal: pense / anahtar kancasında sallanırken: itişte kancanın teline iki üç kısa metal tıkırtı ve tahta panoya
    ///    hafif "tok", sonra salınımın uçlarında gittikçe kısık birer tık (üç çeşit, rastgele). ~1,2 sn.
    ///  • alet_plastik: şerit metrenin plastik gövdesi panoya vurur (daha parlak, kuru "tok"), şeridin çelik ucu ince tıklar.
    ///  • alet_yumusak: kablo kangalı / eldiven: panoya yumuşak, alçak vuruş ve kısa hışırtı, geri salınımda daha hafif.
    ///  • kutu_ac: alet çantasının kapağı açılırken menteşe gıcırtısı (sürtünmeli kayma), kapak dayanağa varınca (~0,27 sn) metal tık
    ///    ve küçük geri sekme.
    ///  • kutu_kapa: kapak inerken hafif hava, oturunca (~0,22 sn) tok "klak" (gövdenin alçak sesi, sacın kısa çınlaması, mandal
    ///    tıkı) ve küçük bir sekme.
    /// Zamanlar UiAyarlarAletler.cs'deki kapak eğrisiyle (AyhKutuP) ve sarkaç frekansıyla (~1,6 Hz) uyumlu.
    /// </summary>
    public static class AyarlarSesleri
    {
        const int Hiz = 44100;
        /// <summary>Alet seslerinin çeşit sayısı (her çalışta biri rastgele: aynı ses art arda tekrarlanmasın).</summary>
        const int Cesit = 3;
        static readonly Dictionary<string, AudioClip> klipler = new Dictionary<string, AudioClip>();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi() { klipler.Clear(); }

        /// <param name="carpan">Ses düzeyinin çarpanı (0–1; ör. hafif itişte biraz kısık).</param>
        public static void Cal(string ad, float carpan = 1f)
        {
            if (string.IsNullOrEmpty(ad) || !GameSounds.Enabled || Application.isBatchMode) return;
            bool cesitli = ad.StartsWith("alet_", System.StringComparison.Ordinal);
            string anahtar = cesitli ? ad + "#" + UnityEngine.Random.Range(0, Cesit) : ad;
            if (!klipler.TryGetValue(anahtar, out var klip) || klip == null)
            {
                int c = cesitli ? anahtar[anahtar.Length - 1] - '0' : 0;
                float[] veri = ad switch
                {
                    "alet_metal" => AletMetal(c),
                    "alet_plastik" => AletPlastik(c),
                    "alet_yumusak" => AletYumusak(c),
                    "kutu_ac" => KutuAc(),
                    "kutu_kapa" => KutuKapa(),
                    _ => null,
                };
                if (veri == null) return;
                klip = SesSentez.Klip("Ayarlar_" + anahtar, veri, Hiz);
                klipler[anahtar] = klip;
            }
            float ses = ad == "kutu_kapa" ? 0.55f : ad == "kutu_ac" ? 0.45f : ad == "alet_yumusak" ? 0.40f : ad == "alet_plastik" ? 0.45f : 0.42f;
            GameSounds.PlayKlip(klip, ses * Mathf.Clamp01(carpan));
        }

        /// <summary>Bant geçiren süzgeç (ikinci derece, tepe kazancı 1), yerinde; f0 → f1 merkez frekansı dizi boyunca kayar (f1 &lt;= 0: sabit).</summary>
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

        /// <summary>Dizinin tepe değerini hedefe getirir (karışımdaki payını ayarlamak için; boşsa dokunmaz).</summary>
        static void Olcekle(float[] d, float hedef)
        {
            float tepe = 0f;
            for (int i = 0; i < d.Length; i++) tepe = Mathf.Max(tepe, Mathf.Abs(d[i]));
            if (tepe < 1e-6f) return;
            float k = hedef / tepe;
            for (int i = 0; i < d.Length; i++) d[i] *= k;
        }

        /// <summary>Yumuşak kabarma zarfı: t &lt; bas'ta 0; atak sn'de 1'e çıkar, sonra son sn ile söner.</summary>
        static float Kabarma(float t, float bas, float atak, float son)
        {
            float u = t - bas;
            if (u < 0f) return 0f;
            return Mathf.Min(1f, u / atak) * Mathf.Exp(-Mathf.Max(0f, u - atak) / son);
        }

        /// <summary>
        /// Küçük metal vuruşu ("tink"): ince metalin uyumsuz üst tonları (her biri kendi hızıyla söner, frekanslar her vuruşta biraz
        /// kayar) + çarpmanın çok kısa tıkı. f: temel (Hz), sonum: sönme hızı (1/sn; küçük = uzun çınlama).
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
                    w += (g - onceki) * 0.5f * Mathf.Exp(-t * 2500f);
                    onceki = g;
                }
                d[b + j] += w * ses;
            }
        }

        /// <summary>
        /// Tahta panoya (sert mazonit) hafif vuruş: kısa alçak "tok" (f Hz ve üst tonu, hızlı söner) + bant geçiren gürültü
        /// patlaması (liflerin kuru tıkırtısı). parlak: 0 yumuşak (kumaş, kablo) – 1 kuru ve parlak (sert plastik).
        /// </summary>
        static void Tok(float[] d, System.Random r, double basSn, float f, float ses, float parlak)
        {
            int b = (int)(basSn * Hiz), uz = (int)(0.09f * Hiz);
            var g = new float[uz];
            for (int j = 0; j < uz; j++) g[j] = (float)r.NextDouble() * 2f - 1f;
            Bant(g, 700f + 1600f * parlak, 1.1f);
            for (int j = 0; j < uz && b + j < d.Length; j++)
            {
                if (b + j < 0) continue;
                float t = j / (float)Hiz;
                float atak = Mathf.Min(1f, t / 0.0008f);
                d[b + j] += ses * atak * (Mathf.Sin(SesSentez.Pi2 * f * t) * Mathf.Exp(-t * 55f) * 0.8f
                                          + Mathf.Sin(SesSentez.Pi2 * f * 2.3f * t) * Mathf.Exp(-t * 90f) * 0.25f
                                          + g[j] * Mathf.Exp(-t * 160f) * (0.5f + 0.7f * parlak));
            }
        }

        /// <summary>
        /// Pense / anahtar (çeşit c): itişte kancanın teline 2–3 kısa parlak tık ve panoya hafif tok; sonra salınımın uçlarında
        /// (~0,16 sn sonra, her ~0,31 sn: ~1,6 Hz sarkaç) gittikçe kısık birer tık ve çok hafif pano vuruşu.
        /// </summary>
        static float[] AletMetal(int c)
        {
            var d = new float[(int)(1.3f * Hiz)];
            var r = new System.Random(41 + c);
            double t = 0.004;
            int n = 2 + r.Next(2);
            for (int i = 0; i < n; i++)
            {
                Tink(d, r, t, 2300f + 1800f * (float)r.NextDouble(), (0.75f + 0.25f * (float)r.NextDouble()) * (1f - 0.2f * i), 38f + 18f * (float)r.NextDouble());
                t += 0.012 + 0.03 * r.NextDouble();
            }
            Tok(d, r, 0.018 + 0.02 * r.NextDouble(), 210f + 40f * (float)r.NextDouble(), 0.45f, 0.3f);
            float[] uc = { 0.45f, 0.24f, 0.12f };
            for (int k = 0; k < uc.Length; k++)
            {
                double tt = 0.16 + 0.31 * (k + 1) + 0.03 * (r.NextDouble() * 2.0 - 1.0);
                Tink(d, r, tt, 2600f + 1600f * (float)r.NextDouble(), uc[k] * 0.8f, 45f + 15f * (float)r.NextDouble());
                if (k < 2) Tok(d, r, tt + 0.004, 230f, uc[k] * 0.35f, 0.2f);
            }
            SesSentez.Normallestir(d, 0.62f);
            return d;
        }

        /// <summary>Şerit metre: plastik gövdenin panoya kuru "tok"u (iki vuruş), şeridin çelik ucunun ince tıkı, salınımda iki hafif tok.</summary>
        static float[] AletPlastik(int c)
        {
            var d = new float[(int)(1.0f * Hiz)];
            var r = new System.Random(51 + c);
            Tok(d, r, 0.004, 380f + 60f * (float)r.NextDouble(), 0.9f, 0.8f);
            Tok(d, r, 0.03 + 0.02 * r.NextDouble(), 320f + 40f * (float)r.NextDouble(), 0.4f, 0.6f);
            Tink(d, r, 0.012, 3200f + 800f * (float)r.NextDouble(), 0.18f, 60f);
            for (int k = 0; k < 2; k++)
            {
                double tt = 0.16 + 0.31 * (k + 1) + 0.03 * (r.NextDouble() * 2.0 - 1.0);
                Tok(d, r, tt, 360f, k == 0 ? 0.35f : 0.15f, 0.7f);
            }
            SesSentez.Normallestir(d, 0.6f);
            return d;
        }

        /// <summary>Kablo kangalı / eldiven: panoya yumuşak alçak vuruş ve kısa hışırtı (~1,6 kHz), geri salınımda daha hafif.</summary>
        static float[] AletYumusak(int c)
        {
            var d = new float[(int)(0.9f * Hiz)];
            var r = new System.Random(61 + c);
            var h = SesSentez.Beyaz(d.Length, r);
            Bant(h, 1500f + 300f * (float)r.NextDouble(), 0.8f);
            for (int j = 0; j < d.Length; j++)
            {
                float t = j / (float)Hiz;
                float zarf = Kabarma(t, 0f, 0.02f, 0.09f) + 0.4f * Kabarma(t, 0.36f, 0.04f, 0.08f);
                d[j] = h[j] * zarf * 0.5f;
            }
            Tok(d, r, 0.006, 150f + 30f * (float)r.NextDouble(), 0.9f, 0f);
            Tok(d, r, 0.37, 160f, 0.3f, 0f);
            SesSentez.Normallestir(d, 0.55f);
            return d;
        }

        /// <summary>
        /// Alet çantası açılırken: menteşe gıcırtısı (sürtünmeli kayma: 95 → 170 Hz düzensiz darbe dizisi, ~1,3 ve ~3 kHz
        /// rezonanstan; 0,03–0,25 sn, hafif), kapak dayanağa varınca (0,27 sn) metal tık + küçük alçak tok, geri sekmede ince tık.
        /// </summary>
        static float[] KutuAc()
        {
            int n = (int)(0.75f * Hiz);
            var d = new float[n];
            var r = new System.Random(71);
            const float b0 = 0.03f, b1 = 0.25f;   // u253: kapak daha hızlı açılır
            int j0 = (int)(b0 * Hiz), j1 = Mathf.Min(n, (int)(b1 * Hiz));
            var tr = new float[n];
            float faz = 0f;
            for (int j = j0; j < j1; j++)
            {
                float p = (j / (float)Hiz - b0) / (b1 - b0);
                float f = (95f + 75f * p) * (1f + 0.08f * Mathf.Sin(p * 37f));
                faz += f / Hiz;
                if (faz >= 1f) { faz -= 1f; tr[j] += 0.7f + 0.3f * (float)r.NextDouble(); }
            }
            var r1 = Kopya(tr);
            Bant(r1, 1250f, 9f, 1500f);
            var r2 = Kopya(tr);
            Bant(r2, 2900f, 12f, 3300f);
            var gic = new float[n];
            for (int j = j0; j < j1; j++)
            {
                float p = (j / (float)Hiz - b0) / (b1 - b0);
                gic[j] = (r1[j] + 0.5f * r2[j]) * Mathf.Pow(Mathf.Sin(Mathf.PI * p), 0.8f) * (0.6f + 0.4f * p);
            }
            Olcekle(gic, 0.28f);
            for (int j = 0; j < n; j++) d[j] += gic[j];
            Tink(d, r, 0.27, 1900f, 0.55f, 60f);
            Tok(d, r, 0.272, 180f, 0.5f, 0.4f);
            Tink(d, r, 0.34, 2100f, 0.12f, 70f);
            SesSentez.Normallestir(d, 0.6f);
            return d;
        }

        /// <summary>
        /// Alet çantası kapanırken: kapak inerken hafif hava (kabaran alçak geçirgenli gürültü), oturunca (0,22 sn) tok "klak":
        /// gövdenin alçak sesi (~105 Hz), sacın kısa uyumsuz çınlaması (~780 Hz), mandalın tıkı; 0,12 sn sonra küçük sekme.
        /// </summary>
        static float[] KutuKapa()
        {
            int n = (int)(0.7f * Hiz);
            var d = new float[n];
            var r = new System.Random(73);
            const float vurus = 0.22f;   // u253: 0,30 → 0,22 (kapanış hızlandı)
            var h = SesSentez.Beyaz(n, r);
            SesSentez.AlcakGecir(h, Hiz, 900f);
            for (int j = 0; j < n; j++)
            {
                float t = j / (float)Hiz;
                if (t < vurus)
                {
                    float q = t / vurus;
                    d[j] += h[j] * 0.10f * q * q;
                }
                else
                {
                    float u = t - vurus;
                    d[j] += Mathf.Sin(SesSentez.Pi2 * 105f * u) * Mathf.Exp(-u * 30f) * 0.9f
                          + Mathf.Sin(SesSentez.Pi2 * 240f * u) * Mathf.Exp(-u * 55f) * 0.3f
                          + h[j] * 0.35f * Mathf.Exp(-u * 80f);
                }
            }
            Tink(d, r, vurus + 0.002, 780f, 0.55f, 22f);
            Tink(d, r, vurus + 0.008, 2400f, 0.3f, 90f);
            Tok(d, r, vurus + 0.10, 140f, 0.25f, 0.3f);
            Tink(d, r, vurus + 0.10, 820f, 0.12f, 30f);
            SesSentez.Normallestir(d, 0.75f);
            return d;
        }
    }
}
