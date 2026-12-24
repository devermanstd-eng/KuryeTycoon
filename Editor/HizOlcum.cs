using System.Collections.Generic;
using System.IO;
using System.Text;
using Unity.Profiling;
using Unity.Profiling.LowLevel.Unsafe;
using UnityEditor;
using UnityEngine;

namespace KuryeTycoon.EditorTools
{
    /// <summary>
    /// "Kurye Tycoon > Hız ölçümü (oyun açıkken)": üç sabit kamerada (yakın 0,8 · orta 0,45 · bütün şehir 0,1) 120'şer kare ölçer ve
    /// Console'a, &lt;proje&gt;/Temp/hiz_olcum.txt'ye yazar. İki sürümü karşılaştırmak için: aynı kayıt, aynı pencere boyu, aynı saat.
    ///  • Her kamerada önce oturma (küme geçişleri, bina kurma), sonra 30 kare tarama (en pahalı işaretler seçilir; tarama bütün işaretleri
    ///    dinlediği için yavaştır, ölçüme girmez), sonra 120 kare ölçüm (yalnız seçilen işaretler).
    ///  • Loading/ ve Jobs/ işaretleri sayılmaz (sayaçları süre değil).
    /// Oyunun hiçbir ayarını değiştirmez; kamera bitince eski yerine döner.
    /// </summary>
    public static class HizOlcum
    {
        const string MenuYolu = "Kurye Tycoon/Hız ölçümü (oyun açıkken)";
        const int OlcKare = 120, TaramaKare = 30, EnCokIsaret = 25, Aday = 40;
        const double EnAzOturma = 3.0, EnCokOturma = 12.0;

        static readonly (string ad, float zoom)[] Kameralar = { ("yakın", 0.8f), ("orta", 0.45f), ("bütün şehir", 0.1f) };
        static readonly (string ad, ProfilerCategory kat, string sayac)[] Sayaclar =
        {
            ("batch", ProfilerCategory.Render, "Batches Count"), ("SetPass", ProfilerCategory.Render, "SetPass Calls Count"),
            ("üçgen", ProfilerCategory.Render, "Triangles Count"), ("gölge düşüren", ProfilerCategory.Render, "Shadow Casters Count"),
            ("çöp (bayt)", ProfilerCategory.Memory, "GC Allocated In Frame")
        };

        enum Asama { Oturma, Tarama, Olcme }

        class Isaret { public string ad; public ProfilerRecorderHandle h; public ProfilerRecorder r; public double toplam; }

        static bool calisiyor;
        static int kamera, kare, sonKare;
        static Asama asama;
        static double asamaBas;
        static Vector2 eskiYer, yer;
        static float eskiZoom;
        static readonly List<Isaret> isaretler = new List<Isaret>();
        static ProfilerRecorder[] sayacR;
        static double[] sayacT;
        static readonly List<double> sureler = new List<double>();
        static readonly FrameTiming[] zaman = new FrameTiming[1];
        static double ana, cizim, gpu, anaIsaret;
        static int zamanKare;
        static ProfilerRecorder anaR;
        static StringBuilder rapor, ozet;

        [MenuItem(MenuYolu, true)]
        static bool Gecerli() => EditorApplication.isPlaying && !calisiyor;

        [MenuItem(MenuYolu)]
        static void Baslat()
        {
            var mc = MapCamera.I;
            if (mc == null || CityMap.I == null || City3D.I == null || GameBootstrap.I == null || !GameBootstrap.I.Started || YuklemePerdesi.Acik)
            {
                EditorUtility.DisplayDialog("Hız ölçümü", "Önce bir oyun aç; şehir görününce yeniden dene.", "Tamam");
                return;
            }
            EditorApplication.isPaused = false;
            eskiYer = mc.Odak; eskiZoom = mc.Zoom;
            yer = City3D.I.MerkezYeri;            // hep aynı yer: şirketin garajı / merkez ofis
            rapor = new StringBuilder(); ozet = new StringBuilder();
            rapor.AppendLine("Kurye Tycoon · hız ölçümü · " + System.DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss"));
            rapor.AppendLine("Kod: " + DebugReport.CodeVersion);
            rapor.AppendLine($"{SystemInfo.graphicsDeviceName} · {Screen.width}x{Screen.height} · kalite {GrafikKalitesi.Adlar[GrafikKalitesi.Seviye]} · saat {(GameClock.I != null ? GameClock.I.Hour : 0)}");
            calisiyor = true; kamera = -1; sonKare = -1;
            EditorApplication.update += Adim;
            EditorApplication.playModeStateChanged += Durum;
            SonrakiKamera();
            Debug.Log("Kurye Tycoon · hız ölçümü başladı (~40 sn): fareye dokunma, Scene ve Profiler pencereleri kapalı olsun.");
        }

        static void Durum(PlayModeStateChange d) { if (d == PlayModeStateChange.ExitingPlayMode) Bitir(false); }

        static void SonrakiKamera()
        {
            kamera++;
            if (kamera >= Kameralar.Length) { Bitir(true); return; }
            asama = Asama.Oturma; kare = 0;
            asamaBas = EditorApplication.timeSinceStartup;
        }

        static void Adim()
        {
            if (!calisiyor) return;
            if (!EditorApplication.isPlaying || MapCamera.I == null) { Bitir(false); return; }
            if (EditorApplication.isPaused || Time.frameCount == sonKare) return;
            sonKare = Time.frameCount;
            try
            {
                MapCamera.I.OlcumYeri(yer, Kameralar[kamera].zoom);
                FrameTimingManager.CaptureFrameTimings();
                kare++;
                switch (asama)
                {
                    case Asama.Oturma:
                        double gecen = EditorApplication.timeSinceStartup - asamaBas;
                        if (gecen < EnAzOturma || (City3D.I != null && City3D.I.KumeCalisiyor && gecen < EnCokOturma)) return;
                        TaramaBaslat();
                        break;
                    case Asama.Tarama:
                        if (kare > 1) foreach (var i in isaretler) i.toplam += i.r.LastValue;
                        if (kare > TaramaKare) OlcmeBaslat();
                        break;
                    default:
                        if (kare > 2) Ornekle();
                        if (kare >= OlcKare + 2) { KameraYaz(); SonrakiKamera(); }
                        break;
                }
            }
            catch (System.Exception e) { Debug.LogException(e); Bitir(false); }
        }

        static void Birak()
        {
            foreach (var i in isaretler) if (i.r.Valid) i.r.Dispose();
            isaretler.Clear();
            if (sayacR != null) foreach (var r in sayacR) if (r.Valid) r.Dispose();
            sayacR = null;
            if (anaR.Valid) anaR.Dispose();
            anaR = default;
        }

        static void TaramaBaslat()
        {
            Birak();
            var hepsi = new List<ProfilerRecorderHandle>();
            ProfilerRecorderHandle.GetAvailable(hepsi);
            foreach (var h in hepsi)
            {
                var d = ProfilerRecorderHandle.GetDescription(h);
                if (d.UnitType != ProfilerMarkerDataUnit.TimeNanoseconds) continue;
                string kat = d.Category.Name;
                if (kat == "Loading" || kat == "Jobs") continue;
                var i = new Isaret { ad = kat + "/" + d.Name, h = h, r = new ProfilerRecorder(h) };
                i.r.Start();
                isaretler.Add(i);
            }
            asama = Asama.Tarama; kare = 0;
        }

        static void OlcmeBaslat()
        {
            isaretler.Sort((a, b) => b.toplam.CompareTo(a.toplam));
            for (int i = isaretler.Count - 1; i >= 0; i--)
            {
                if (i < Aday) { isaretler[i].toplam = 0; continue; }
                if (isaretler[i].r.Valid) isaretler[i].r.Dispose();
                isaretler.RemoveAt(i);
            }
            sayacR = new ProfilerRecorder[Sayaclar.Length];
            sayacT = new double[Sayaclar.Length];
            for (int i = 0; i < Sayaclar.Length; i++) sayacR[i] = ProfilerRecorder.StartNew(Sayaclar[i].kat, Sayaclar[i].sayac);
            anaR = ProfilerRecorder.StartNew(ProfilerCategory.Internal, "Main Thread");
            sureler.Clear();
            ana = cizim = gpu = anaIsaret = 0; zamanKare = 0;
            asama = Asama.Olcme; kare = 0;
        }

        static void Ornekle()
        {
            sureler.Add(Time.unscaledDeltaTime * 1000.0);
            foreach (var i in isaretler) i.toplam += i.r.LastValue;
            for (int i = 0; i < sayacR.Length; i++) if (sayacR[i].Valid) sayacT[i] += sayacR[i].LastValue;
            if (anaR.Valid) anaIsaret += anaR.LastValue / 1e6;
            if (FrameTimingManager.GetLatestTimings(1, zaman) == 0 || zaman[0].cpuFrameTime <= 0.0) return;
            zamanKare++;
            ana += zaman[0].cpuMainThreadFrameTime;
            cizim += zaman[0].cpuRenderThreadFrameTime;
            gpu += zaman[0].gpuFrameTime;
        }

        static void KameraYaz()
        {
            int n = Mathf.Max(1, sureler.Count), z = Mathf.Max(1, zamanKare);
            double top = 0;
            foreach (double d in sureler) top += d;
            sureler.Sort();
            double kotu = sureler.Count > 0 ? sureler[Mathf.Min(sureler.Count - 1, (int)(sureler.Count * 0.95f))] : 0;
            var k = Kameralar[kamera];
            string bas = $"{k.ad} ({k.zoom:0.00}): kare {top / n:0.0} ms (en kötü %5: {kotu:0.0}), ana iş parçacığı {ana / z:0.0} ms (işaret {anaIsaret / n:0.0}), " +
                         $"çizim iş parçacığı {cizim / z:0.0} ms, GPU {gpu / z:0.0} ms";
            for (int i = 0; i < Sayaclar.Length; i++) bas += $", {Sayaclar[i].ad} {sayacT[i] / n:N0}";
            ozet.AppendLine(bas);
            rapor.AppendLine().AppendLine(bas);
            isaretler.Sort((a, b) => b.toplam.CompareTo(a.toplam));
            for (int i = 0; i < isaretler.Count && i < EnCokIsaret; i++) rapor.AppendLine($"  {isaretler[i].toplam / 1e6 / n,8:0.00} ms  {isaretler[i].ad}");
            Birak();
        }

        static void Bitir(bool tamam)
        {
            if (!calisiyor) return;
            calisiyor = false;
            EditorApplication.update -= Adim;
            EditorApplication.playModeStateChanged -= Durum;
            Birak();
            if (MapCamera.I != null) MapCamera.I.OlcumYeri(eskiYer, eskiZoom);
            if (!tamam) { Debug.LogWarning("Kurye Tycoon · hız ölçümü yarıda kaldı."); return; }
            if (City3D.I != null) rapor.AppendLine().AppendLine("Şehir kümeleri: " + City3D.I.KumeOzeti());
            string yol = Path.GetFullPath(Path.Combine(Application.dataPath, "..", "Temp", "hiz_olcum.txt"));
            Directory.CreateDirectory(Path.GetDirectoryName(yol));
            File.WriteAllText(yol, rapor.ToString());
            Debug.Log("Kurye Tycoon · hız ölçümü (" + yol + ")\n" + ozet + "\n" + rapor);
        }
    }
}
