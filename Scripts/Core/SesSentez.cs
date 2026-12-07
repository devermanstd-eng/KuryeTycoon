using System;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// u162: koddan ses üretimi (dosyasız). Müzik (Muzik.cs), ortam sesleri (OrtamSesleri.cs) ve efektler (GameSounds.cs) bunu kullanır.
    /// Bütün fonksiyonlar saf hesap: float dizisine yazar, Unity API'si çağırmaz; bu yüzden arka planda (Task) çalışabilir.
    /// AudioClip'e çevirmek (Klip) ana iş parçacığında yapılır.
    ///
    /// Gerçek ses dosyası konursa o kullanılır (bu sınıfın ürettiği yer tutucudur):
    ///   Resources/Ses/Efekt/&lt;Sfx adı&gt;       (ör. Teslimat, Tik, SatinAl)
    ///   Resources/Ses/Muzik/*                  (hepsi çalma listesine girir)
    ///   Resources/Ses/Ortam/sehir, yagmur, ruzgar, circir, kus1..kus3
    /// </summary>
    public static class SesSentez
    {
        public const float Pi2 = Mathf.PI * 2f;

        /// <summary>Ana iş parçacığında: örneklerden tek kanallı klip.</summary>
        public static AudioClip Klip(string ad, float[] veri, int hiz)
        {
            var c = AudioClip.Create(ad, Mathf.Max(1, veri.Length), 1, hiz, false);
            c.SetData(veri, 0);
            return c;
        }

        /// <summary>Notanın frekansı (MIDI numarası: 60 = do, 261,6 Hz).</summary>
        public static float Frekans(int midi) => 440f * Mathf.Pow(2f, (midi - 69) / 12f);

        /// <summary>
        /// Zil / marimba gibi vurmalı nota: temel ton + üst tonlar, her biri kendi hızıyla söner. Diziye eklenir (karışır);
        /// sona taşan kısım döngü için başa sarılır (sarmal = true).
        /// </summary>
        public static void Vurmali(float[] d, int hiz, double baslangicSn, float frekans, float ses, float sonumSn,
                                   float[] ustTonlar, float[] ustSesler, bool sarmal)
        {
            int bas = (int)(baslangicSn * hiz);
            int uz = (int)(sonumSn * 5f * hiz);
            float atak = 0.004f * hiz;
            for (int j = 0; j < uz; j++)
            {
                float t = j / (float)hiz;
                float zarf = Mathf.Exp(-t / sonumSn) * Mathf.Min(1f, j / atak);
                if (zarf < 0.0005f && j > atak) break;
                float w = Mathf.Sin(Pi2 * frekans * t);
                if (ustTonlar != null)
                    for (int k = 0; k < ustTonlar.Length; k++)
                        w += ustSesler[k] * Mathf.Sin(Pi2 * frekans * ustTonlar[k] * t) * Mathf.Exp(-t * (k + 2) * 2.2f / sonumSn);
                Ekle(d, bas + j, w * zarf * ses, sarmal);
            }
        }

        /// <summary>
        /// Yumuşak dolgu (pad) notası: iki hafif kaydırılmış sinüs (koro), yavaş giriş ve çıkış. Akorlar için.
        /// </summary>
        public static void Dolgu(float[] d, int hiz, double baslangicSn, double sureSn, float frekans, float ses, bool sarmal)
        {
            int bas = (int)(baslangicSn * hiz);
            float giris = 0.35f, cikis = 0.7f;
            int uz = (int)((sureSn + cikis) * hiz);
            float sure = (float)sureSn;
            float f1 = frekans * 0.9985f, f2 = frekans * 1.0015f;
            for (int j = 0; j < uz; j++)
            {
                float t = j / (float)hiz;
                float zarf = Mathf.Min(1f, t / giris) * (t < sure ? 1f : Mathf.Max(0f, 1f - (t - sure) / cikis));
                float w = 0.5f * Mathf.Sin(Pi2 * f1 * t) + 0.5f * Mathf.Sin(Pi2 * f2 * t) + 0.18f * Mathf.Sin(Pi2 * 2f * frekans * t);
                Ekle(d, bas + j, w * zarf * ses, sarmal);
            }
        }

        /// <summary>Yumuşak davul (kick): 105 → 48 Hz kayan sinüs, kısa.</summary>
        public static void Davul(float[] d, int hiz, double baslangicSn, float ses, bool sarmal)
        {
            int bas = (int)(baslangicSn * hiz);
            int uz = (int)(0.22f * hiz);
            double faz = 0;
            for (int j = 0; j < uz; j++)
            {
                float t = j / (float)hiz;
                float f = 48f + 57f * Mathf.Exp(-t * 28f);
                faz += Pi2 * f / hiz;
                float zarf = Mathf.Exp(-t * 16f) * Mathf.Min(1f, j / (0.002f * hiz));
                Ekle(d, bas + j, (float)Math.Sin(faz) * zarf * ses, sarmal);
            }
        }

        /// <summary>Hafif çıngırak (shaker): süzülmüş kısa gürültü.</summary>
        public static void Cingirak(float[] d, int hiz, double baslangicSn, float ses, System.Random r, bool sarmal)
        {
            int bas = (int)(baslangicSn * hiz);
            int uz = (int)(0.05f * hiz);
            float onceki = 0f;
            for (int j = 0; j < uz; j++)
            {
                float t = j / (float)hiz;
                float g = (float)(r.NextDouble() * 2 - 1);
                float yuksek = g - onceki; onceki = g;   // kaba yüksek geçiren: tıs
                float zarf = Mathf.Min(1f, t / 0.008f) * Mathf.Exp(-t * 70f);
                Ekle(d, bas + j, yuksek * zarf * ses, sarmal);
            }
        }

        static void Ekle(float[] d, int i, float v, bool sarmal)
        {
            if (i < d.Length) { if (i >= 0) d[i] += v; }
            else if (sarmal) d[i % d.Length] += v;
        }

        /// <summary>Tek kutuplu alçak geçiren süzgeç (sıcaklık için). kesim Hz.</summary>
        public static void AlcakGecir(float[] d, int hiz, float kesim)
        {
            float a = 1f - Mathf.Exp(-Pi2 * kesim / hiz);
            float y = 0f;
            // Döngü dikişsiz kalsın: süzgeci bir tur ısıt
            for (int i = d.Length - Mathf.Min(d.Length, hiz); i < d.Length; i++) y += a * (d[i] - y);
            for (int i = 0; i < d.Length; i++) { y += a * (d[i] - y); d[i] = y; }
        }

        /// <summary>Tepe değeri hedefe çeker, yumuşak doyum (tanh) ile sert kırpmayı önler.</summary>
        public static void Normallestir(float[] d, float tepe)
        {
            float m = 1e-6f;
            for (int i = 0; i < d.Length; i++) m = Mathf.Max(m, Mathf.Abs(d[i]));
            float k = tepe / m;
            for (int i = 0; i < d.Length; i++) d[i] = (float)Math.Tanh(d[i] * k * 1.1f) / 1.1f;
        }

        /// <summary>
        /// Döngüyü dikişsiz yapar: dizinin son kesimi baştaki kesimle çapraz geçişli karışır (gürültü tabanlı ortam sesleri için).
        /// Sonuç örtüşme kadar kısalır.
        /// </summary>
        public static float[] DonguYap(float[] d, int ortusme)
        {
            ortusme = Mathf.Clamp(ortusme, 1, d.Length / 2);
            int n = d.Length - ortusme;
            var s = new float[n];
            Array.Copy(d, s, n);
            for (int i = 0; i < ortusme; i++)
            {
                float w = i / (float)ortusme;
                s[i] = d[i] * w + d[n + i] * (1f - w);
            }
            return s;
        }

        // ------------------------------------------------------------------ gürültüler

        /// <summary>Kahverengi gürültü (derin uğultu): beyaz gürültünün sızdıran toplamı.</summary>
        public static float[] Kahverengi(int n, System.Random r)
        {
            var d = new float[n];
            float y = 0f;
            for (int i = 0; i < n; i++)
            {
                y = y * 0.997f + (float)(r.NextDouble() * 2 - 1) * 0.06f;
                d[i] = y;
            }
            return d;
        }

        /// <summary>Beyaz gürültü.</summary>
        public static float[] Beyaz(int n, System.Random r)
        {
            var d = new float[n];
            for (int i = 0; i < n; i++) d[i] = (float)(r.NextDouble() * 2 - 1);
            return d;
        }
    }
}
