using System.Diagnostics;
using System.Text;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// u133: geç oyun performansı için hafif simülasyon ölçümü. Kare başına en pahalı sistemlerin süresi (Stopwatch zaman damgası;
    /// kurye başına iki çağrı, maliyeti ölçülemeyecek kadar küçük) toplanır; test modu 30 günde bir "Performans" satırı yazar
    /// (TestModu.GunSonu → ozet.txt). Oyuncu oyununda da çalışır ama hiçbir yere yazmaz.
    /// </summary>
    public static class SimOlcum
    {
        public enum Bolum { Siparis, Atama, Kurye, Trafik, Arayuz, Etiket }
        static readonly string[] Adlar = { "sipariş", "atama", "kurye", "trafik", "arayüz", "etiket" };
        static readonly long[] tik = new long[6];
        static int ilkKare = -1;
        static float ilkZaman;

        public static long Basla() => Stopwatch.GetTimestamp();
        public static void Bitir(Bolum b, long t0) => tik[(int)b] += Stopwatch.GetTimestamp() - t0;

        /// <summary>Son çağrıdan bu yana kare başına ortalama (ms) ve sıfırlar. İlk çağrı yalnız başlatır (boş döner).</summary>
        public static string AlVeSifirla()
        {
            int kare = Time.frameCount;
            float zaman = Time.realtimeSinceStartup;
            string sonuc = "";
            if (ilkKare >= 0 && kare > ilkKare)
            {
                int n = kare - ilkKare;
                double ms(long t) => t * 1000.0 / Stopwatch.Frequency / n;
                var sb = new StringBuilder();
                sb.Append($"kare {(zaman - ilkZaman) * 1000f / n:0.0} ms ({n / Mathf.Max(0.001f, zaman - ilkZaman):0} FPS)");
                for (int i = 0; i < tik.Length; i++) sb.Append($" · {Adlar[i]} {ms(tik[i]):0.00}");
                sonuc = sb.ToString();
            }
            for (int i = 0; i < tik.Length; i++) tik[i] = 0;
            ilkKare = kare;
            ilkZaman = zaman;
            return sonuc;
        }
    }
}
