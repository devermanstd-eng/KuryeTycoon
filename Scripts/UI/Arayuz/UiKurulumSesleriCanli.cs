using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// KurulumSesleri'nin u252 sesleri (koddan sentez; Cal'ın başındaki CanliCal yönlendirir, eski Zil / Pedal yerine bunlar çalar):
    ///  • zil: gerçek bisiklet zili. Başparmak kolu çekilir (mekanizma tıkı), çekiç metal kubbeye iki kez vurur ("çın çın", ~0,17 sn
    ///    arayla); kubbe uyumsuz üst tonlarla çınlar (ana ~2,4 kHz; 2,32 / 2,98 / 4,18 / 5,62 katları), her ton ikiye ayrılmış
    ///    (birkaç Hz): kubbenin hafif asimetrisinden gelen titreşimli "çınnn". Kol geri dönerken küçük tık. İki çeşit.
    ///  • pedal: aynakol dönerken serbest makaranın (freewheel) tıkırtısı: tık sıklığı dönüş hızıyla orantılı (kol turunda 30 tık;
    ///    hız UiKurulumEtkilesim.cs'deki çark fiziğiyle aynı hesapla düşer), yavaşladıkça seyrekleşir; kol durunca arka tekerlek
    ///    biraz daha döner: tıklar kısılarak seyrekleşir. Altında hafif zincir sesi (makaraların dişlere oturması: hızla orantılı
    ///    tıkırtı dizisi, ~0,7 / 1,8 kHz). CalPedal ilk hıza göre dokuz kademeden birini çalar.
    ///  • kasket (Kayıtlı oyunlar: kasket askısında sallanırken): pamuklu kumaş sürtünmesi (itişte, geri salınımda hafif) ve
    ///    ahşap askıda yumuşak "tok".
    ///  • kagit (pano kâğıdının alt kenarı kalkınca): çok hafif kâğıt hışırtısı (ince kırışma tanecikleri, ~3 / 6,5 kHz). Üç çeşit.
    ///  • kivilcim (sigorta kutusu): 2–4 hızlı elektrik çıtırtısı, kısa cızırtı ve çok hafif 100 Hz uğultu. Üç çeşit.
    /// </summary>
    public static partial class KurulumSesleri
    {
        /// <summary>Cal'dan: bu dosyanın seslerinden biriyse çalar ve true döner (yoksa false: eski yol).</summary>
        static bool CanliCal(string ad, float carpan)
        {
            int cesit;
            float duzey;
            switch (ad)
            {
                case "zil": cesit = 2; duzey = 0.5f; break;
                case "pedal": cesit = 1; duzey = 0.45f; break;   // hızı bilinmeyen çağrı: ortalama itiş
                case "kasket": cesit = 2; duzey = 0.36f; break;
                case "kagit": cesit = 3; duzey = 0.22f; break;   // u314: yumuşak
                case "kivilcim": cesit = 3; duzey = 0.22f; break;
                default: return false;
            }
            int c = cesit > 1 ? UnityEngine.Random.Range(0, cesit) : 0;
            string anahtar = "canli_" + ad + "#" + c;
            if (!klipler.TryGetValue(anahtar, out var k) || k == null)
            {
                float[] d;
                switch (ad)
                {
                    case "zil": d = CsZil(c); break;
                    case "pedal": d = CsPedal(1250f, 0.5f, 1100f, 230f); break;
                    case "kasket": d = CsKasket(c); break;
                    case "kagit": d = CsKagit(c); break;
                    default: d = CsKivilcim(c); break;
                }
                k = SesSentez.Klip("Kurulum_" + anahtar, d, Hiz);
                klipler[anahtar] = k;
            }
            GameSounds.PlayKlip(k, duzey * Mathf.Clamp01(carpan));
            return true;
        }

        /// <summary>
        /// Pedal sesi, aynakolun ilk hızına göre (derece / sn; sürtünme, fren, durma: çark fiziğinin sabitleri). Hız 150'şer
        /// derecelik dokuz kademeye yuvarlanır (her kademe bir kez sentezlenir).
        /// </summary>
        public static void CalPedal(float hiz, float surtunme, float fren, float durma)
        {
            if (!GameSounds.Enabled || Application.isBatchMode) return;
            int b = Mathf.Clamp(Mathf.RoundToInt((hiz - 900f) / 150f), 0, 8);
            string anahtar = "canli_pedal@" + b;
            if (!klipler.TryGetValue(anahtar, out var k) || k == null)
            {
                k = SesSentez.Klip("Kurulum_" + anahtar, CsPedal(900f + 150f * b, surtunme, fren, durma), Hiz);
                klipler[anahtar] = k;
            }
            GameSounds.PlayKlip(k, 0.45f);
        }

        /// <summary>d'ye kısa keskin gürültü vuruşu ekler (sn: başlangıç, uz: süre sn, ses): kaba yüksek geçirgenden geçmiş.</summary>
        static void CsVurus(float[] d, System.Random r, double sn, float uz, float ses)
        {
            int b = (int)(sn * Hiz), L = Mathf.Max(2, (int)(uz * Hiz));
            float onceki = 0f;
            for (int j = 0; j < L && b + j < d.Length; j++)
            {
                if (b + j < 0) continue;
                float g = (float)r.NextDouble() * 2f - 1f;
                d[b + j] += (g - onceki) * 0.5f * ses * Mathf.Exp(-j / (L * 0.35f));
                onceki = g;
            }
        }

        /// <summary>
        /// Bisiklet zili (çeşit c): kol tıkı, çekicin kubbeye iki vuruşu, kolun dönüş tıkı. Kubbenin üst tonları uyumsuz ve her biri
        /// birkaç Hz ayrık iki bileşen (titreşimli çınlama); yüksek tonlar hızlı, ana ton yavaş söner (~0,6 sn). ~1,7 sn.
        /// </summary>
        static float[] CsZil(int c)
        {
            var d = new float[(int)(1.7f * Hiz)];
            var r = new System.Random(41 + c);
            float f0 = 2380f + 90f * c;
            float[] oran = { 1f, 2.32f, 2.98f, 4.18f, 5.62f }, us = { 1f, 0.5f, 0.32f, 0.2f, 0.1f }, tau = { 0.6f, 0.32f, 0.22f, 0.13f, 0.08f };
            double[] vurus = { 0.022, 0.022 + 0.165 + 0.02 * c };
            float[] guc = { 1f, c == 0 ? 0.82f : 0.74f };
            for (int v = 0; v < vurus.Length; v++)
            {
                double bas = vurus[v];
                // başparmak kolu: çekilirken tık, çekiç vurduktan sonra yayla geri dönerken daha hafif tık
                Tikirti(d, r, bas - 0.018, 1500f, 0.16f, 750f);
                Tikirti(d, r, bas + 0.07, 1900f, 0.08f, 850f);
                // çekicin çarpması: çok kısa geniş bantlı vuruş
                CsVurus(d, r, bas, 0.0006f, 0.45f * guc[v]);
                int b = (int)(bas * Hiz);
                for (int m = 0; m < oran.Length; m++)
                {
                    float f = f0 * oran[m], ayrik = 2.5f + 1.5f * m;
                    if (f + ayrik > Hiz * 0.43f) continue;
                    float faz1 = (float)r.NextDouble() * SesSentez.Pi2, faz2 = (float)r.NextDouble() * SesSentez.Pi2;
                    int L = Mathf.Min(d.Length - b, (int)(tau[m] * 6f * Hiz));
                    for (int j = 0; j < L; j++)
                    {
                        float t = j / (float)Hiz;
                        float s = 0.5f * (Mathf.Sin(SesSentez.Pi2 * (f - ayrik) * t + faz1) + Mathf.Sin(SesSentez.Pi2 * (f + ayrik) * t + faz2));
                        d[b + j] += s * us[m] * guc[v] * Mathf.Exp(-t / tau[m]) * Mathf.Min(1f, t / 0.0004f);
                    }
                }
            }
            int son = (int)(0.08f * Hiz);
            for (int j = 0; j < son; j++) d[d.Length - 1 - j] *= j / (float)son;
            SesSentez.Normallestir(d, 0.85f);
            return d;
        }

        /// <summary>
        /// Serbest makara + zincir (h0: aynakolun ilk hızı, derece / sn). Hız UiKurulumEtkilesim.cs'deki gibi düşer
        /// (h' = −(h · surtunme + fren)); kol turunda 30 tık (12°'de bir, ±%8 oynak). Kol durunca (h &lt; durma) arka tekerlek
        /// ~0,3 sn daha döner: tık hızı üstel düşer, tıklar kısılır. Tık: çok kısa gürültü vuruşu üç rezonanstan (mandal ~3,3 kHz,
        /// ~6,8 kHz parlaklık, göbek ~1,25 kHz). Zincir: makaralar dişlere oturur (kol turunda 42), hafif tıkırtı dizisi ~0,7 / 1,8 kHz.
        /// </summary>
        static float[] CsPedal(float h0, float surtunme, float fren, float durma)
        {
            var r = new System.Random(5 + Mathf.RoundToInt(h0));
            float dt = 1f / Hiz;
            // önce süre: kolun durduğu an
            float h = h0, t = 0f;
            while (h > durma && t < 3f) { h -= (h * surtunme + fren) * dt; t += dt; }
            float tDur = t;
            var d = new float[(int)((tDur + 0.6f) * Hiz)];
            var imp = new float[d.Length];
            var zin = new float[d.Length];
            const float TikDerece = 12f, DisDerece = 360f / 42f;
            float aci = 0f, sonrakiTik = TikDerece * (float)r.NextDouble(), aciZ = 0f, sonrakiDis = DisDerece;
            h = h0;
            for (int i = 0; i < d.Length; i++)
            {
                t = i * dt;
                bool donuyor = t < tDur;
                if (donuyor) h -= (h * surtunme + fren) * dt;
                else h = durma * Mathf.Exp(-(t - tDur) / 0.22f);   // kuyruk: tekerleğin dönüşü
                if (h < 40f) break;
                aci += h * dt;
                if (aci >= sonrakiTik)
                {
                    sonrakiTik += TikDerece * (0.92f + 0.16f * (float)r.NextDouble());
                    float a = (0.7f + 0.3f * (float)r.NextDouble()) * (donuyor ? 0.75f + 0.25f * h / h0 : 0.7f * h / durma);
                    int L = (int)(0.0009f * Hiz);
                    for (int j = 0; j < L && i + j < imp.Length; j++)
                        imp[i + j] += ((float)r.NextDouble() * 2f - 1f) * a * Mathf.Exp(-j / (L * 0.3f));
                }
                if (donuyor)
                {
                    aciZ += h * dt;
                    if (aciZ >= sonrakiDis)
                    {
                        sonrakiDis += DisDerece;
                        float a = 0.25f * (0.6f + 0.4f * (float)r.NextDouble()) * (h / h0);
                        int L = (int)(0.002f * Hiz);
                        for (int j = 0; j < L && i + j < zin.Length; j++)
                            zin[i + j] += ((float)r.NextDouble() * 2f - 1f) * a * Mathf.Exp(-j / (L * 0.4f));
                    }
                }
            }
            var r1 = Kopya(imp);
            Bant(r1, 3300f, 6f);
            var r2 = Kopya(imp);
            Bant(r2, 6800f, 5f);
            var r3 = Kopya(imp);
            Bant(r3, 1250f, 3f);
            var z1 = Kopya(zin);
            Bant(z1, 700f, 1.2f);
            var z2 = zin;
            Bant(z2, 1800f, 1.4f);
            for (int i = 0; i < d.Length; i++)
                d[i] = r1[i] * 1.0f + r2[i] * 0.45f + r3[i] * 0.55f + imp[i] * 0.12f + (z1[i] * 0.8f + z2[i] * 0.5f) * 0.45f;
            SesSentez.Normallestir(d, 0.8f);
            return d;
        }

        /// <summary>Kısa yarım sinüs tanecikleri (kırışma / çıtırtı dokusu): aralık ve süre sn cinsinden aralıklar.</summary>
        static float[] CsTanecik(int n, System.Random r, float surEnAz, float surEnCok, float araEnAz, float araEnCok)
        {
            var c = new float[n];
            int i = 0;
            while (i < n)
            {
                int L = Mathf.Max(2, (int)((surEnAz + (surEnCok - surEnAz) * (float)r.NextDouble()) * Hiz));
                float a = 0.3f + 0.7f * (float)r.NextDouble();
                for (int j = 0; j < L && i + j < n; j++) c[i + j] += a * Mathf.Sin(Mathf.PI * j / (L - 1));
                i += (int)((araEnAz + (araEnCok - araEnAz) * (float)r.NextDouble()) * Hiz);
            }
            return c;
        }

        /// <summary>
        /// Kasket askısında sallanırken (çeşit c; u253, eski: parlak kumaş hışırtısı beğenilmedi): kalın pamuklu kasketin
        /// ahşap askıya yaslanırken çıkardığı boğuk, kısa "tup" (gövde ~210 Hz + ahşap ~560 Hz, hızlı sönüm) ve kumaşın çok
        /// kısık, koyu sürtünmesi (~650 Hz'in altı; tıs yok); ~0,45 sn sonra geri salınımda daha hafif ikinci "tup". ~0,8 sn.
        /// </summary>
        static float[] CsKasket(int c)
        {
            var r = new System.Random(61 + c);
            int n = (int)(0.8f * Hiz);
            var d = new float[n];
            var g = SesSentez.Kahverengi(n, r);
            Bant(g, 520f, 0.7f);
            float geri = 0.43f + 0.03f * c;
            for (int j = 0; j < n; j++)
            {
                float t = j / (float)Hiz;
                d[j] = g[j] * 0.22f * (Kabarma(t, 0f, 0.05f, 0.14f) + 0.35f * Kabarma(t, geri, 0.07f, 0.12f));
            }
            foreach (var (bas, ses) in new[] { (0.008f, 1f), (geri + 0.015f, 0.38f) })
            {
                int b = (int)(bas * Hiz);
                float f0 = 205f * (1f + 0.04f * c);
                for (int j = 0; j < (int)(0.12f * Hiz) && b + j < n; j++)
                {
                    float u = j / (float)Hiz;
                    float k = Mathf.Min(1f, u / 0.002f);
                    d[b + j] += (Mathf.Sin(SesSentez.Pi2 * f0 * u) * Mathf.Exp(-u * 38f) * 0.7f
                               + Mathf.Sin(SesSentez.Pi2 * 560f * u) * Mathf.Exp(-u * 75f) * 0.22f) * k * ses;
                }
            }
            SesSentez.AlcakGecir(d, Hiz, 2400f);
            SesSentez.Normallestir(d, 0.5f);
            return d;
        }

        /// <summary>
        /// Kâğıt hışırtısı (çeşit c). u314: kısa ve yumuşak (Erman: "istediğim efekt olmuyor"; eskisi 0,42 sn, ~3 / 6,5 kHz'de
        /// cızırtılı ve iki kabarmalıydı). Parmak ucu kâğıdın yüzeyine sürtünüyor gibi: ~1,6–3,2 kHz arasında aşağı kayan geniş bant
        /// (sürtünme), az ve hafif kırışma tanecikleri, altında çok hafif ~700 Hz kâğıt gövdesi; tek yumuşak kabarma (atak ~30 ms,
        /// sönüm ~70 ms), ~0,2 sn. Yüksekler alçak geçirgenle törpülenir (tıslama yok).
        /// </summary>
        static float[] CsKagit(int c)
        {
            var r = new System.Random(171 + c);
            float uz = 0.19f + 0.02f * c;
            int n = (int)(uz * Hiz);
            var g = SesSentez.Beyaz(n, r);
            var surtunme = Kopya(g);
            Bant(surtunme, 3200f - 250f * c, 0.7f, 1700f - 150f * c);
            var govde = Kopya(g);
            Bant(govde, 700f + 60f * c, 1.2f);
            var tane = CsTanecik(n, r, 0.0015f, 0.004f, 0.012f, 0.03f);
            var d = new float[n];
            for (int j = 0; j < n; j++)
            {
                float t = j / (float)Hiz;
                float zarf = Kabarma(t, 0.004f, 0.03f, 0.07f);
                float kuyruk = Mathf.Clamp01((uz - t) / 0.03f);   // sonda tıksız biter
                d[j] = (surtunme[j] * (0.75f + 0.25f * tane[j]) + govde[j] * 0.35f) * zarf * kuyruk;
            }
            SesSentez.AlcakGecir(d, Hiz, 4200f);
            SesSentez.Normallestir(d, 0.42f);
            return d;
        }

        /// <summary>
        /// Sigorta kutusunda kıvılcım (çeşit c): 2–4 çok kısa elektrik çıtırtısı (8–25 ms arayla, gittikçe hafif), ~4 kHz'de kısa
        /// cızırtı ve çok hafif şebeke uğultusu (100 / 200 Hz, ~35 ms). ~0,28 sn.
        /// </summary>
        static float[] CsKivilcim(int c)
        {
            var r = new System.Random(81 + c);
            int n = (int)(0.28f * Hiz);
            var d = new float[n];
            int adet = 2 + c;
            double t = 0.002;
            float ses = 1f;
            for (int i = 0; i < adet; i++)
            {
                CsVurus(d, r, t, 0.00035f, ses);
                CsVurus(d, r, t + 0.0012, 0.0003f, ses * 0.45f);
                ses *= 0.55f + 0.15f * (float)r.NextDouble();
                t += 0.008 + 0.017 * r.NextDouble();
            }
            var cz = SesSentez.Beyaz(n, r);
            Bant(cz, 4200f, 0.8f);
            for (int j = 0; j < n; j++)
            {
                float u = j / (float)Hiz - 0.002f;
                if (u < 0f) continue;
                d[j] += cz[j] * 0.3f * Mathf.Exp(-u / 0.02f)
                      + (Mathf.Sin(SesSentez.Pi2 * 100f * u) + 0.5f * Mathf.Sin(SesSentez.Pi2 * 200f * u)) * 0.05f * Mathf.Exp(-u / 0.035f);
            }
            SesSentez.Normallestir(d, 0.6f);
            return d;
        }
    }
}
