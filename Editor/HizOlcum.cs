using System.Collections.Generic;
using System.IO;
using System.Text;
using Unity.Profiling;
using Unity.Profiling.LowLevel;
using Unity.Profiling.LowLevel.Unsafe;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.UIElements;

namespace KuryeTycoon.EditorTools
{
    /// <summary>
    /// "Kurye Tycoon > Hız ölçümü (oyun açıkken)": üç sabit kamerada (yakın 0,8 · orta 0,45 · bütün şehir 0,1) 120'şer kare ölçer ve
    /// Console'a, &lt;proje&gt;/Temp/hiz_olcum.txt'ye yazar. İki sürümü karşılaştırmak için: aynı kayıt, aynı pencere boyu, aynı saat.
    ///  • Her kamerada önce oturma (küme geçişleri, bina kurma), sonra 30 kare tarama (en pahalı işaretler seçilir; tarama bütün işaretleri
    ///    dinlediği için yavaştır, ölçüme girmez), sonra 120 kare ölçüm (yalnız seçilen işaretler).
    ///  • Loading/ ve Jobs/ işaretleri sayılmaz (sayaçları süre değil).
    ///  • Geçiş başına GPU süresi: ölçümden sonra ayrı 40 karede, GPU süresi veren işaretler (gölge, derinlik, opak, SSAO, bloom, UI …)
    ///    dinlenir (dinlemek geçişleri bölüp yavaşlatabilir: ölçülen kareye karışmaz).
    ///    Ekran kartı / sürücü vermiyorsa (Metal'de olabilir) raporda yazar.
    ///  • Aç-kapa denemesi: her kamerada gölge, SSAO, son işleme … sırayla kapatılıp GPU süresindeki fark yazılır; işaret olmasa da çalışır.
    ///    "yarım çözünürlük" satırı piksel yükünü gösterir: süre az düşüyorsa yük üçgende / gölgede demektir.
    /// Denemeler ayarları yalnız bellekte ve geçici değiştirir, her adımda geri alır; kamera bitince eski yerine döner.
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

        enum Asama { Oturma, Tarama, Olcme, Gpu, Deneme }

        // Aç-kapa denemesi: ilk ve son satır hiçbir şey kapatmaz (taban; ölçüm sırasındaki kayma ikisinin farkından görülür)
        static readonly string[] Denemeler = { "taban", "gölge", "ortam gölgesi", "yakın plan", "kenar yumuşatma", "kontur", "fırça", "arayüz", "bütün son işleme", "yarım çözünürlük", "taban (son)" };
        const int DenemeOturma = 12, DenemeKare = 40, GpuTopla = 40, EnCokGpuIsaret = 20;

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
        static int zamanKare, gpuKare;
        static readonly List<Isaret> gpuIsaretler = new List<Isaret>();
        static int deneme, denemeSay;
        static double denemeT;
        static readonly double[] denemeSonuc = new double[Denemeler.Length];
        static readonly List<(VisualElement kok, StyleEnum<Visibility> eski)> gizlenen = new List<(VisualElement, StyleEnum<Visibility>)>();
        static UniversalAdditionalCameraData kamVeri;
        static bool eGolge, eSon;
        static AntialiasingMode eKenar;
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
            rapor.AppendLine($"{SystemInfo.graphicsDeviceName} · {Screen.width}x{Screen.height} · kalite {GrafikKalitesi.Adlar[GrafikKalitesi.Seviye]} · çözünürlük ölçeği %{GrafikKalitesi.GecerliOlcek} · saat {(GameClock.I != null ? GameClock.I.Hour : 0)}");
            calisiyor = true; kamera = -1; sonKare = -1; asama = Asama.Oturma;
            EditorApplication.update += Adim;
            EditorApplication.playModeStateChanged += Durum;
            SonrakiKamera();
            Debug.Log("Kurye Tycoon · hız ölçümü başladı (~1,5 dk): fareye dokunma, Scene ve Profiler pencereleri kapalı olsun.");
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
                    case Asama.Olcme:
                        if (kare > 2) Ornekle();
                        if (kare >= OlcKare + 2) { KameraYaz(); GpuIsaretleriAc(); asama = Asama.Gpu; kare = 0; }
                        break;
                    case Asama.Gpu:
                        if (kare > DenemeOturma) foreach (var i in gpuIsaretler) if (i.r.Valid) i.toplam += i.r.LastValue;
                        if (kare >= DenemeOturma + GpuTopla) { GpuYaz(GpuTopla); Birak(); DenemeBaslat(0); }
                        break;
                    case Asama.Deneme:
                        DenemeAdimi();
                        break;
                }
            }
            catch (System.Exception e) { Debug.LogException(e); Bitir(false); }
        }

        static void Birak()
        {
            foreach (var i in isaretler) if (i.r.Valid) i.r.Dispose();
            isaretler.Clear();
            foreach (var i in gpuIsaretler) if (i.r.Valid) i.r.Dispose();
            gpuIsaretler.Clear();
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
            ana = cizim = gpu = anaIsaret = 0; zamanKare = gpuKare = 0;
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
            if (zaman[0].gpuFrameTime > 0.0) { gpu += zaman[0].gpuFrameTime; gpuKare++; }     // ekran kartı süresi henüz gelmemiş kare ortalamayı düşürmesin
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
                         $"çizim iş parçacığı {cizim / z:0.0} ms, GPU {gpu / Mathf.Max(1, gpuKare):0.0} ms";
            for (int i = 0; i < Sayaclar.Length; i++) bas += $", {Sayaclar[i].ad} {sayacT[i] / n:N0}";
            ozet.AppendLine(bas);
            rapor.AppendLine().AppendLine(bas);
            isaretler.Sort((a, b) => b.toplam.CompareTo(a.toplam));
            for (int i = 0; i < isaretler.Count && i < EnCokIsaret; i++) rapor.AppendLine($"  {isaretler[i].toplam / 1e6 / n,8:0.00} ms  {isaretler[i].ad}");
            Birak();
        }

        // ---------------------------------------------------------------- geçiş başına GPU süresi

        static readonly string[] GpuAdlari = { "shadow", "depth", "opaque", "transparent", "ssao", "ambientocclusion", "bloom", "smaa", "fxaa", "uber", "post", "final", "skybox", "fsr", "upscal", "blit", "uir.", "çizgi", "fırça" };

        // GPU ölçümü destekleyen işaretler (SampleGPU bayrağı) ve adı çizim geçişine benzeyen Render işaretleri
        static void GpuIsaretleriAc()
        {
            if (!SystemInfo.supportsGpuRecorder) return;
            var hepsi = new List<ProfilerRecorderHandle>();
            ProfilerRecorderHandle.GetAvailable(hepsi);
            foreach (var h in hepsi)
            {
                var d = ProfilerRecorderHandle.GetDescription(h);
                if (d.UnitType != ProfilerMarkerDataUnit.TimeNanoseconds) continue;
                bool al = (d.Flags & MarkerFlags.SampleGPU) != 0;
                if (!al && d.Category.Name == "Render")
                {
                    string ad = d.Name.ToLowerInvariant();
                    foreach (string g in GpuAdlari) if (ad.Contains(g)) { al = true; break; }
                }
                if (!al) continue;
                var i = new Isaret { ad = d.Category.Name + "/" + d.Name, h = h, r = new ProfilerRecorder(h, 1, ProfilerRecorderOptions.Default | ProfilerRecorderOptions.GpuRecorder) };
                i.r.Start();
                gpuIsaretler.Add(i);
            }
        }

        static void GpuYaz(int n)
        {
            gpuIsaretler.Sort((a, b) => b.toplam.CompareTo(a.toplam));
            if (gpuIsaretler.Count == 0 || gpuIsaretler[0].toplam <= 0.0)
            {
                rapor.AppendLine(SystemInfo.supportsGpuRecorder ? $"  Geçiş başına GPU: {gpuIsaretler.Count} işaret dinlendi, hiçbiri süre vermedi (aşağıdaki aç-kapa farkına bak)."
                                                                : "  Geçiş başına GPU: bu ekran kartında yok (aşağıdaki aç-kapa farkına bak).");
                return;
            }
            rapor.AppendLine("  Geçiş başına GPU (iç içe olanlar üst üste sayılır):");
            for (int i = 0; i < gpuIsaretler.Count && i < EnCokGpuIsaret && gpuIsaretler[i].toplam > 0.0; i++)
                rapor.AppendLine($"  {gpuIsaretler[i].toplam / 1e6 / n,8:0.00} ms GPU  {gpuIsaretler[i].ad}");
        }

        // ---------------------------------------------------------------- aç-kapa denemesi

        static void DenemeBaslat(int sira)
        {
            DenemeGeriAl();
            deneme = sira;
            if (deneme >= Denemeler.Length) { DenemeYaz(); SonrakiKamera(); return; }
            denemeT = 0; denemeSay = 0;
            var cam = Camera.main;
            kamVeri = cam != null ? cam.GetUniversalAdditionalCameraData() : null;
            if (kamVeri != null) { eGolge = kamVeri.renderShadows; eSon = kamVeri.renderPostProcessing; eKenar = kamVeri.antialiasing; }
            switch (Denemeler[deneme])
            {
                case "gölge": if (kamVeri != null) kamVeri.renderShadows = false; break;
                case "ortam gölgesi":
                    if (HedefSehir.Acik) Shader.SetGlobalFloat("_HD_Temas", 0f); else SsaoAc(false);
                    break;
                case "yakın plan": Shader.SetGlobalFloat("_HD_Ayrinti", 0f); break;
                case "kenar yumuşatma": if (kamVeri != null) kamVeri.antialiasing = AntialiasingMode.None; break;
                case "kontur": GarajStil.OlcumCizgisiz = true; break;
                case "fırça": GarajStil.OlcumFircasiz = true; break;
                case "arayüz":
                    foreach (var d in Resources.FindObjectsOfTypeAll<UIDocument>())
                    {
                        if (!d.isActiveAndEnabled || d.rootVisualElement == null) continue;
                        gizlenen.Add((d.rootVisualElement, d.rootVisualElement.style.visibility));
                        d.rootVisualElement.style.visibility = Visibility.Hidden;
                    }
                    break;
                case "bütün son işleme": if (kamVeri != null) kamVeri.renderPostProcessing = false; break;
                case "yarım çözünürlük":
                    var a = GraphicsSettings.currentRenderPipeline as UniversalRenderPipelineAsset;
                    if (a != null) a.renderScale *= 0.5f;
                    break;
            }
            asama = Asama.Deneme; kare = 0;
        }

        static void SsaoAc(bool acik)
        {
            var data = Resources.Load<ScriptableRendererData>("Gorsel/KuryeURP_Renderer");
            if (data == null) return;
            foreach (var f in data.rendererFeatures)
                if (f != null && f.GetType().Name.Contains("AmbientOcclusion")) f.SetActive(acik);
        }

        static void DenemeAdimi()
        {
            if (kare <= DenemeOturma) return;
            if (FrameTimingManager.GetLatestTimings(1, zaman) > 0 && zaman[0].gpuFrameTime > 0.0) { denemeT += zaman[0].gpuFrameTime; denemeSay++; }
            if (kare < DenemeOturma + DenemeKare) return;
            denemeSonuc[deneme] = denemeSay > 0 ? denemeT / denemeSay : double.NaN;
            DenemeBaslat(deneme + 1);
        }

        // Yarıda kalsa da çağrılır (Bitir): kapatılan her şey geri açılır
        static void DenemeGeriAl()
        {
            GarajStil.OlcumCizgisiz = GarajStil.OlcumFircasiz = false;
            foreach (var g in gizlenen) g.kok.style.visibility = g.eski;
            gizlenen.Clear();
            if (kamVeri != null) { kamVeri.renderShadows = eGolge; kamVeri.renderPostProcessing = eSon; kamVeri.antialiasing = eKenar; }
            kamVeri = null;
            if (asama != Asama.Deneme) return;
            string d = Denemeler[Mathf.Min(deneme, Denemeler.Length - 1)];
            // Uygula, Gorsel3D'ye kamera ayarını da yeniden yazdırır (sıradaki denemeyi bozar): yalnız ardından taban gelen ölçekte
            if (d == "ortam gölgesi" && !HedefSehir.Acik) SsaoAc(GrafikKalitesi.OrtamGolgesi);
            else if (d == "ortam gölgesi" || d == "yakın plan") GrafikKalitesi.YakinPlanUygula();
            else if (d == "yarım çözünürlük") GrafikKalitesi.Uygula();
        }

        static void DenemeYaz()
        {
            double taban = (denemeSonuc[0] + denemeSonuc[Denemeler.Length - 1]) * 0.5;
            rapor.AppendLine($"  Aç-kapa (GPU; taban {denemeSonuc[0]:0.0} → {denemeSonuc[Denemeler.Length - 1]:0.0} ms, bu farktan küçük sonuçlar gürültü):");
            for (int i = 1; i < Denemeler.Length - 1; i++)
                rapor.AppendLine($"  {taban - denemeSonuc[i],8:0.0} ms  {Denemeler[i]}{(Denemeler[i] == "yarım çözünürlük" ? " kazancı" : " kapanınca kazanç")} (GPU {denemeSonuc[i]:0.0} ms)");
        }

        static void Bitir(bool tamam)
        {
            if (!calisiyor) return;
            calisiyor = false;
            DenemeGeriAl();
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
