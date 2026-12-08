using System.Collections.Generic;
using System.Diagnostics;
using System.Text;
using Unity.Profiling;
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
        public enum Bolum { Siparis, Atama, Kurye, Trafik, Arayuz, Etiket, Arac, Paket, Far, Sehir3D, GeceIsik, ArayuzGec, Cim, Rakip, Gorsel }
        static readonly string[] Adlar = { "sipariş", "atama", "kurye", "trafik", "arayüz", "etiket", "araç", "paket", "far", "şehir3D", "gece ışık", "arayüz(geç)", "çim", "rakip kurye", "görsel" };
        static readonly long[] tik = new long[15];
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
                sb.Append(MotorSatiri());
                sonuc = sb.ToString();
            }
            for (int i = 0; i < tik.Length; i++) tik[i] = 0;
            MotorBaslat();
            ilkKare = kare;
            ilkZaman = zaman;
            return sonuc;
        }
    
        // ------------------------------------------------------------------ u171: motorun kendi sayaçları (çizim yükü)
        // Unity'nin profil sayaçları (Editor ve geliştirme sürümü): ana iş parçacığı, betik Update'leri, çizim (FinishFrameRendering),
        // UI Toolkit, çizim çağrısı / SetPass / üçgen / gölge düşüren sayısı. Pencere boyunca kare ortalaması; geçersiz sayaç yazılmaz.
        struct Sayac { public string ad; public ProfilerRecorder r; public bool sure; public double top; public int n; }
        static List<Sayac> sayaclar;

        static void Ekle(ProfilerCategory k, string ad, string kisa, bool sure)
        {
            var r = ProfilerRecorder.StartNew(k, ad, 1);
            sayaclar.Add(new Sayac { ad = kisa, r = r, sure = sure });
        }

        static void MotorBaslat()
        {
            if (sayaclar == null)
            {
                sayaclar = new List<Sayac>();
                Ekle(ProfilerCategory.Internal, "Main Thread", "ana", true);
                Ekle(ProfilerCategory.Scripts, "BehaviourUpdate", "Update", true);
                Ekle(ProfilerCategory.Scripts, "LateBehaviourUpdate", "LateUpdate", true);
                Ekle(ProfilerCategory.Render, "PostLateUpdate.FinishFrameRendering", "çizim", true);
                Ekle(ProfilerCategory.Render, "RenderPipelineManager.DoRenderLoop_Internal()", "URP", true);
                Ekle(ProfilerCategory.Render, "Inl_UniversalRenderPipeline.RenderSingleCameraInternal", "URP kamera", true);
                Ekle(ProfilerCategory.Render, "CullScriptable", "ayıklama", true);
                Ekle(ProfilerCategory.Gui, "UIElementsUpdatePanels", "UITK", true);
                Ekle(ProfilerCategory.Gui, "UIElements.UpdatePanels", "UITK2", true);
                Ekle(ProfilerCategory.Gui, "UpdateRuntimePanels", "UITK3", true);
                Ekle(ProfilerCategory.Animation, "Director.ProcessFrame", "animasyon", true);
                Ekle(ProfilerCategory.Animation, "PreLateUpdate.DirectorUpdateAnimationBegin", "anim2", true);
                Ekle(ProfilerCategory.Physics, "FixedUpdate.PhysicsFixedUpdate", "fizik", true);
                Ekle(ProfilerCategory.Internal, "Gfx.WaitForPresentOnGfxThread", "GPU bekle", true);
                Ekle(ProfilerCategory.Render, "Batches Count", "batch", false);
                Ekle(ProfilerCategory.Render, "SetPass Calls Count", "setpass", false);
                Ekle(ProfilerCategory.Render, "Draw Calls Count", "çağrı", false);
                Ekle(ProfilerCategory.Render, "Triangles Count", "üçgen(bin)", false);
                Ekle(ProfilerCategory.Render, "Shadow Casters Count", "gölge", false);
            }
            for (int i = 0; i < sayaclar.Count; i++) { var x = sayaclar[i]; x.top = 0; x.n = 0; sayaclar[i] = x; }
        }

        /// <summary>Test modu her karede çağırır: sayaçların son değeri toplanır.</summary>
        public static void MotorKare()
        {
            if (sayaclar == null) return;
            for (int i = 0; i < sayaclar.Count; i++)
            {
                var x = sayaclar[i];
                if (!x.r.Valid || x.r.Count == 0) continue;
                x.top += x.r.LastValue; x.n++;
                sayaclar[i] = x;
            }
        }

        static string MotorSatiri()
        {
            if (sayaclar == null) return "";
            var sb = new StringBuilder();
            foreach (var x in sayaclar)
            {
                if (x.n == 0) continue;
                double ort = x.top / x.n;
                if (x.sure) sb.Append($" · {x.ad} {ort / 1e6:0.0} ms");
                else if (x.ad.StartsWith("üçgen")) sb.Append($" · {x.ad} {ort / 1000.0:0}");
                else sb.Append($" · {x.ad} {ort:0}");
            }
            return sb.Length > 0 ? "\n        motor:" + sb.ToString().Substring(2) : "";
        }
}
}
