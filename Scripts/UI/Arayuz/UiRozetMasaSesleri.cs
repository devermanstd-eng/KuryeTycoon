using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Rozet masasının (tecrübe ekranı) dokunma sesleri: dosya yok, koddan sentezlenir (SesSentez) ve GameSounds üzerinden efekt
    /// ses düzeyiyle çalınır (Ayarlar &gt; Ses kapalıysa çalmaz). KurulumSesleri'nin yanında ayrı sınıf (birleştirme kolay olsun).
    ///   titresim  telefon masada titrer: iki kısa atım; motorun alçak uğultusu (~160 Hz) ve tahtaya vuran gövdenin vızıltısı
    ///   kalem     altı köşeli kalem tahtada yuvarlanır: her yüzde küçük tahta "tok"u (yavaşladıkça seyrekleşir, hafifler) ve
    ///             altında yumuşak yuvarlanma hışırtısı. Çeşit = yüz sayısı (3, 4); zamanlama UiRozetMasaCanli.cs'teki hareketle
    ///             aynı (KalemSure; konum = 1 - (1 - u)^2: j. yüz u = 1 - √(1 - j / yüz)'de)
    ///   para      bozuk paralar şıngırdar: dokunuşta jetonların birbirine çarpması, sıçrayan jetonun düşüşü ve küçük sekmesi,
    ///             yanındakilerin gecikmeli düşüşü. Çeşit = zıplayan komşu sayısı (0–2) ve rastgele üç ses
    ///   sip       kahvenin yüzeyine dokunma: kısa, yukarı kayan yumuşak "şıp" ve arkasından daha küçüğü
    /// </summary>
    public static class RozetMasaSesleri
    {
        const int Hiz = 44100;
        static readonly Dictionary<string, AudioClip> klipler = new Dictionary<string, AudioClip>();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi() { klipler.Clear(); }

        /// <summary>Kalemin c yüz yuvarlanma süresi (sn): hareket (UiRozetMasaCanli.cs) ve ses aynı süreyi kullanır.</summary>
        public static float KalemSure(int yuz) => 0.55f + 0.16f * Mathf.Clamp(yuz, 1, 6);

        /// <param name="cesit">Sesin çeşidi: kalemde yüz sayısı, parada zıplayan komşu sayısı.</param>
        public static void Cal(string ad, int cesit = 0)
        {
            if (string.IsNullOrEmpty(ad) || !GameSounds.Enabled || Application.isBatchMode) return;
            string anahtar;
            switch (ad)
            {
                case "kalem": anahtar = "kalem#" + Mathf.Clamp(cesit, 1, 6); break;                                         // dil:yok
                case "para": anahtar = "para#" + Mathf.Clamp(cesit, 0, 2) + "." + Random.Range(0, 3); break;                 // dil:yok
                case "sip": anahtar = "sip#" + Random.Range(0, 2); break;                                                    // dil:yok
                default: anahtar = ad; break;
            }
            if (!klipler.TryGetValue(anahtar, out var k) || k == null)
            {
                float[] d;
                switch (ad)
                {
                    case "titresim": d = Titresim(); break;                                                                 // dil:yok
                    case "kalem": d = Kalem(Mathf.Clamp(cesit, 1, 6)); break;                                                // dil:yok
                    case "para": d = Para(Mathf.Clamp(cesit, 0, 2), anahtar[anahtar.Length - 1] - '0'); break;             // dil:yok
                    case "sip": d = Sip(anahtar[anahtar.Length - 1] - '0'); break;                                           // dil:yok
                    default: return;
                }
                k = SesSentez.Klip("RozetMasa_" + anahtar, d, Hiz);
                klipler[anahtar] = k;
            }
            float ses = ad == "titresim" ? 0.40f : ad == "kalem" ? 0.42f : ad == "para" ? 0.45f : 0.30f;
            GameSounds.PlayKlip(k, ses, ad == "sip" ? Random.Range(0.94f, 1.08f) : 1f);
        }

        /// <summary>İkinci derece bant geçiren süzgeç (tepe kazancı 1), yerinde; KurulumSesleri.Bant'ın eşi (orası özel).</summary>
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

        /// <summary>Yumuşak atım zarfı: bas'tan sure sn; uçlarda 15 / 40 ms geçiş.</summary>
        static float Atim(float t, float bas, float sure)
        {
            float u = t - bas;
            if (u <= 0f || u >= sure + 0.04f) return 0f;
            float gir = Mathf.Clamp01(u / 0.015f);
            float cik = u > sure ? 1f - (u - sure) / 0.04f : 1f;
            return gir * cik;
        }

        /// <summary>
        /// Telefon titreşimi (~0,8 sn): iki atım (0–0,30 ve 0,45–0,75 sn; UiRozetMasaCanli.cs > RkTitresimSure ile aynı). Motorun
        /// alçak uğultusu (temel ~160 Hz, birkaç üst ton, hafif dalgalanan) ve gövdenin tahtaya her turda hafifçe vurması: motor
        /// frekansında kısa gürültü vuruşları, ~900 Hz çevresinde süzülmüş (vızıltı). Yumuşak, uzaktan.
        /// </summary>
        static float[] Titresim()
        {
            var r = new System.Random(41);
            int n = (int)(0.82f * Hiz);
            var d = new float[n];
            var vurus = new float[n];
            float faz = 0f;
            for (int j = 0; j < n; j++)
            {
                float t = j / (float)Hiz;
                float zarf = Atim(t, 0f, 0.30f) + Atim(t, 0.45f, 0.30f);
                if (zarf <= 0f) continue;
                float f = 158f + 6f * Mathf.Sin(t * 23f);
                faz += f / Hiz;
                if (faz >= 1f) faz -= 1f;
                float s = Mathf.Sin(SesSentez.Pi2 * faz) + 0.45f * Mathf.Sin(SesSentez.Pi2 * 2f * faz + 0.4f)
                        + 0.22f * Mathf.Sin(SesSentez.Pi2 * 3f * faz + 1.1f) + 0.1f * Mathf.Sin(SesSentez.Pi2 * 5f * faz);
                d[j] = s * 0.35f * zarf;
                // her turun başında gövde tahtaya değer: kısa gürültü
                if (faz < 0.18f) vurus[j] = ((float)r.NextDouble() * 2f - 1f) * (1f - faz / 0.18f) * zarf;
            }
            Bant(vurus, 900f, 1.4f);
            var tiz = (float[])vurus.Clone();
            Bant(tiz, 2300f, 2f);
            for (int j = 0; j < n; j++) d[j] += vurus[j] * 1.6f + tiz[j] * 0.5f;
            SesSentez.AlcakGecir(d, Hiz, 3200f);
            SesSentez.Normallestir(d, 0.7f);
            return d;
        }

        /// <summary>
        /// Kalem yuvarlanması (yüz sayısı c; süre KalemSure(c)): j. yüzün köşesi tahtaya j. yüzün sonunda değer. Her değişte
        /// tahtanın kısa, kuru "tok"u (~1,8 kHz bant gürültü + ~380 Hz kısa gövde), yavaşladıkça biraz kısılır; aralarda hıza
        /// bağlı çok hafif yuvarlanma hışırtısı (alçak geçiren gürültü).
        /// </summary>
        static float[] Kalem(int c)
        {
            float sure = KalemSure(c);
            var r = new System.Random(60 + c);
            int n = (int)((sure + 0.18f) * Hiz);
            var d = new float[n];
            var tok = new float[n];
            for (int j = 1; j <= c; j++)
            {
                float t = sure * (1f - Mathf.Sqrt(1f - j / (float)c));
                if (j == c) t = sure - 0.01f;
                float hiz = 2f * Mathf.Sqrt(Mathf.Max(0f, 1f - j / (float)c)) + 0.35f;   // o andaki hız (0,35: son değiş de duyulsun)
                float g = Mathf.Lerp(0.55f, 1f, Mathf.Clamp01(hiz / 2f)) * (0.85f + 0.3f * (float)r.NextDouble());
                int b = (int)(t * Hiz);
                for (int k = 0; k < (int)(0.035f * Hiz) && b + k < n; k++)
                {
                    float u = k / (float)Hiz;
                    tok[b + k] += ((float)r.NextDouble() * 2f - 1f) * Mathf.Exp(-u * 260f) * g;
                    d[b + k] += Mathf.Sin(SesSentez.Pi2 * (360f + 40f * (float)r.NextDouble()) * u) * Mathf.Exp(-u * 95f) * 0.55f * g;
                }
            }
            Bant(tok, 1800f, 1.2f);
            var his = SesSentez.Beyaz(n, r);
            SesSentez.AlcakGecir(his, Hiz, 700f);
            for (int j = 0; j < n; j++)
            {
                float t = j / (float)Hiz;
                float u = Mathf.Clamp01(t / sure);
                float hiz = t < sure ? 2f * (1f - u) : 0f;   // konum 1 - (1 - u)^2'nin türevi
                d[j] += tok[j] * 1.5f + his[j] * 0.07f * hiz * Mathf.Clamp01(t / 0.03f);
            }
            SesSentez.Normallestir(d, 0.7f);
            return d;
        }

        /// <summary>
        /// Küçük metal vuruşu (jeton): uyumsuz üst tonlar (her biri kendi hızıyla söner), çarpmanın çok kısa tıkı ve masaya
        /// değen jetonun boğuk "tak"ı (tak &gt; 0). f: temel (Hz), sonum: sönme hızı (1/sn).
        /// </summary>
        static void Tink(float[] d, System.Random r, double basSn, float f, float ses, float sonum, float tak)
        {
            float[] oran = { 1f, 1.59f, 2.14f, 2.83f, 3.71f }, us = { 1f, 0.6f, 0.38f, 0.22f, 0.12f };
            var fk = new float[oran.Length];
            var faz = new float[oran.Length];
            for (int k = 0; k < oran.Length; k++)
            {
                fk[k] = f * oran[k] * (1f + 0.025f * ((float)r.NextDouble() * 2f - 1f));
                faz[k] = (float)r.NextDouble() * SesSentez.Pi2;
            }
            int b = (int)(basSn * Hiz), uz = (int)(Mathf.Min(0.45f, 5f / sonum) * Hiz), tik = (int)(0.0015f * Hiz);
            float onceki = 0f;
            for (int j = 0; j < uz && b + j < d.Length; j++)
            {
                if (b + j < 0) continue;
                float t = j / (float)Hiz, w = 0f;
                for (int k = 0; k < oran.Length; k++)
                    if (fk[k] < Hiz * 0.43f) w += us[k] * Mathf.Sin(SesSentez.Pi2 * fk[k] * t + faz[k]) * Mathf.Exp(-t * sonum * (1f + 0.6f * k));
                w *= Mathf.Min(1f, t / 0.0006f);
                if (j < tik)
                {
                    float g = (float)r.NextDouble() * 2f - 1f;
                    w += (g - onceki) * 0.5f * Mathf.Exp(-t * 2500f);
                    onceki = g;
                }
                if (tak > 0f) w += Mathf.Sin(SesSentez.Pi2 * 620f * t) * Mathf.Exp(-t * 140f) * tak;
                d[b + j] += w * ses;
            }
        }

        /// <summary>
        /// Bozuk para şıngırtısı (~0,6 sn): dokunuşta iki jeton birbirine çarpar (parlak, kısa), sıçrayan jeton ~0,22 sn'de masaya
        /// düşer (daha pes, "tak"lı), ~0,34 sn'de küçük sekme; komşu jetonlar (0–2) 0,27 / 0,31 sn'de daha hafif. Çeşit c2: tohum.
        /// UiRozetMasaCanli.cs > RkParaSicrama / RkParaSekme ile aynı zamanlama.
        /// </summary>
        static float[] Para(int komsu, int c2)
        {
            var d = new float[(int)(0.62f * Hiz)];
            var r = new System.Random(77 + 7 * c2 + 31 * komsu);
            Tink(d, r, 0.004, 3300f + 900f * (float)r.NextDouble(), 0.55f, 38f, 0f);
            Tink(d, r, 0.020 + 0.01 * r.NextDouble(), 2600f + 900f * (float)r.NextDouble(), 0.4f, 34f, 0f);
            Tink(d, r, 0.222, 2300f + 700f * (float)r.NextDouble(), 0.8f, 26f, 0.35f);
            Tink(d, r, 0.342, 2400f + 700f * (float)r.NextDouble(), 0.35f, 32f, 0.15f);
            for (int i = 0; i < komsu; i++)
                Tink(d, r, 0.272 + 0.04 * i, 2700f + 1200f * (float)r.NextDouble(), 0.38f, 30f, 0.12f);
            SesSentez.Normallestir(d, 0.7f);
            return d;
        }

        /// <summary>
        /// Kahveye dokunma: ~60 ms'de 420 → 1300 Hz'e üstel kayan, hızlı sönen yumuşak sinüs ("şıp", su damlası gibi) ve 0,09 sn
        /// sonra daha küçük, daha tiz ikincisi; altında çok kısa sıvı hışırtısı. Çeşit c: biraz farklı perde ve aralık.
        /// </summary>
        static float[] Sip(int c)
        {
            var d = new float[(int)(0.24f * Hiz)];
            var r = new System.Random(90 + c);
            float[] bas = { 0.004f, 0.085f + 0.02f * c }, us = { 1f, 0.38f }, f0 = { 420f + 40f * c, 620f + 60f * c }, f1 = { 1300f, 1750f };
            for (int i = 0; i < 2; i++)
            {
                int b = (int)(bas[i] * Hiz);
                float faz = 0f;
                for (int j = 0; j < (int)(0.09f * Hiz) && b + j < d.Length; j++)
                {
                    float t = j / (float)Hiz;
                    float f = f0[i] * Mathf.Pow(f1[i] / f0[i], Mathf.Clamp01(t / 0.06f));
                    faz += f / Hiz;
                    float zarf = Mathf.Min(1f, t / 0.003f) * Mathf.Exp(-t * 48f);
                    d[b + j] += Mathf.Sin(SesSentez.Pi2 * faz) * zarf * us[i];
                }
            }
            var h = SesSentez.Beyaz(d.Length, r);
            SesSentez.AlcakGecir(h, Hiz, 2400f);
            for (int j = 0; j < d.Length; j++)
            {
                float t = j / (float)Hiz;
                d[j] += h[j] * 0.06f * Mathf.Exp(-t * 60f);
            }
            SesSentez.Normallestir(d, 0.6f);
            return d;
        }
    }
}
