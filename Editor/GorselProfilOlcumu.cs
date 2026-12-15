using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Reflection;
using System.Text;
using Unity.Profiling;
using UnityEditor;
using UnityEngine;

namespace KuryeTycoon.EditorTools
{
    /// <summary>
    /// u255: "Kurye Tycoon > Görsel Profil Ölçümü (oyun açıkken)". Görsel ayar denemelerini aynı açılarda ölçer: her deneme
    /// (eski görünüm, u254 en üst kalite, u255 TAA, u255 STP, u255 fırçasız) için gündüz uzak / orta / yakın ve gece orta
    /// açısına geçer, sahne otursun diye bekler, sonra 120 kare ölçer: ortalama ve en uzun kare süresi, GPU ve ana iş parçacığı
    /// süresi (okunabiliyorsa), çizim / batch / SetPass sayısı, üçgen. Her ölçümün ekran görüntüsü de alınır.
    /// Çıktı: &lt;proje&gt;/GorselKontrol/perf_&lt;tarih&gt;/rapor.txt (+ .csv, + png). Ölçüm sırasında hava kapalı (bulut ışığı
    /// değiştirmesin), saat durur. Bitince saat, hava, görünüm ve kalite eski hâline döner. ~4–6 dakika.
    /// Editör sayıları derlemedekinden düşüktür (editörün kendi yükü); denemeleri birbiriyle karşılaştırmak içindir.
    /// Scene penceresi kapalı ya da arkada olsun; Game penceresi büyük olsun.
    /// </summary>
    public static class GorselProfilOlcumu
    {
        const string MenuYolu = "Kurye Tycoon/Görsel Profil Ölçümü (oyun açıkken)";
        const int OturmaKaresi = 150, OlcumKaresi = 120;

        struct Aci
        {
            public string ad;
            public float saat, zoom;
            public Aci(string a, float s, float z) { ad = a; saat = s; zoom = z; }
        }

        static readonly Aci[] Acilar =
        {
            new Aci("gunduz_uzak", 12.5f, 0.12f),
            new Aci("gunduz_orta", 12.5f, 0.55f),
            new Aci("gunduz_yakin", 10.5f, 0.9f),
            new Aci("gece_orta", 22.5f, 0.55f),
        };

        struct Deneme
        {
            public string ad;
            public bool yeni, fircasiz;
            public GrafikKalitesi.UstProfil profil;
        }

        static Deneme[] Denemeler() => new[]
        {
            // u259: u254 (10 FPS, bilinen) ve fırçasız (fırça ölçülemeyecek kadar ucuz) çıkarıldı: ölçüm ~3 dakika
            // u259: TAA çıktı (STP her açıda eşit ya da hızlı); LOD çarpanı denemeleri eklendi
            new Deneme { ad = "eski", yeni = false },
            new Deneme { ad = "stp", yeni = true, profil = GrafikKalitesi.ProfilStp },
            new Deneme { ad = "stp_lod1", yeni = true, profil = GrafikKalitesi.ProfilStpLod1 },
            new Deneme { ad = "stp_lod08", yeni = true, profil = GrafikKalitesi.ProfilStpLod08 },
        };

        enum Evre { Uygula, Otur, Olc }

        static bool calisiyor;
        static Deneme[] denemeler;
        static int di, ai;
        static Evre evre;
        static int hedefKare, baslangicKare, sonKare;
        static double baslangicZaman;
        static double gpuToplam, cpuToplam, enUzun;
        static int gpuSayi, cpuSayi, ornekSayi;
        static long cizimToplam, batchToplam, setPassToplam, ucgenToplam;
        static string klasor;
        static readonly StringBuilder rapor = new StringBuilder(), csv = new StringBuilder();
        static readonly FrameTiming[] zaman = new FrameTiming[1];
        // Sayaçlar: ProfilerRecorder (UnityStats Unity 6.6'da batch vermiyor; PerformansOlcumu ile aynı adlar)
        static ProfilerRecorder rCizim, rBatch, rSetPass, rUcgen, rAna;

        static ProfilerRecorder Kaydedici(ProfilerCategory k, string ad)
        {
            try { return ProfilerRecorder.StartNew(k, ad); }
            catch { return default; }
        }

        static void Birak(ref ProfilerRecorder r)
        {
            if (r.Valid) r.Dispose();
            r = default;
        }

        // eski hâl
        static float eskiDakika;
        static int eskiBaslangic;
        static bool eskiDuraklama, eskiYeni, eskiHava;
        static GrafikKalitesi.UstProfil eskiProfil;

        [MenuItem(MenuYolu, true)]
        static bool Gecerli() => EditorApplication.isPlaying && !calisiyor;

        [MenuItem(MenuYolu)]
        static void Baslat()
        {
            var clk = GameClock.I;
            if (clk == null || MapCamera.I == null || CityMap.I == null)
            {
                EditorUtility.DisplayDialog("Görsel Profil Ölçümü", "Önce oyunu başlat (şehir görünsün), sonra tekrar dene.", "Tamam");
                return;
            }
            klasor = Path.Combine(Directory.GetCurrentDirectory(), "GorselKontrol", "perf_" + System.DateTime.Now.ToString("yyyyMMdd_HHmmss"));
            Directory.CreateDirectory(klasor);
            eskiDakika = clk.TotalMinutes;
            eskiBaslangic = clk.StartDay;
            eskiDuraklama = clk.Paused;
            eskiYeni = YeniGorunum.Acik;
            eskiHava = WeatherFx.Enabled;
            eskiProfil = GrafikKalitesi.Ust;

            denemeler = Denemeler();
            di = ai = 0;
            evre = Evre.Uygula;
            rapor.Clear();
            csv.Clear();
            rapor.AppendLine("Kurye Tycoon · görsel profil ölçümü · " + System.DateTime.Now.ToString("yyyy-MM-dd HH:mm"));
            rapor.AppendLine("Kod: " + DebugReport.CodeVersion + " · " + SystemInfo.graphicsDeviceName + " · " + SystemInfo.processorType);
            rapor.AppendLine($"Game penceresi: {Screen.width}×{Screen.height} · dpi {Screen.dpi:0} · oyuncunun kalite ayarı: {GrafikKalitesi.Ayar} (−1 otomatik)");
            rapor.AppendLine($"Her ölçüm: {OturmaKaresi} kare bekleme, {OlcumKaresi} kare ölçüm. Süreler ms. GPU / CPU: FrameTimingManager (okunamazsa —).");
            rapor.AppendLine();
            rapor.AppendLine(string.Format("{0,-20} {1,-13} {2,6} {3,8} {4,9} {5,7} {6,7} {7,8} {8,7} {9,8} {10,8}",
                "deneme", "açı", "FPS", "ort ms", "en uzun", "GPU", "CPU", "çizim", "batch", "SetPass", "üçgen M"));
            csv.AppendLine("deneme,aci,fps,ort_ms,en_uzun_ms,gpu_ms,cpu_ms,cizim,batch,setpass,ucgen");

            rCizim = Kaydedici(ProfilerCategory.Render, "Draw Calls Count");
            rBatch = Kaydedici(ProfilerCategory.Render, "Batches Count");
            rSetPass = Kaydedici(ProfilerCategory.Render, "SetPass Calls Count");
            rUcgen = Kaydedici(ProfilerCategory.Render, "Triangles Count");
            rAna = Kaydedici(ProfilerCategory.Internal, "Main Thread");
            WeatherFx.Enabled = false;          // bulut ışığı ve yağmur ölçümü bozmasın
            clk.Paused = true;
            calisiyor = true;
            EditorApplication.update += Adim;
            Debug.Log("Kurye Tycoon · görsel profil ölçümü başladı → " + klasor);
        }

        static void Adim()
        {
            if (!calisiyor) return;
            if (!EditorApplication.isPlaying) { Bitir(); return; }
            try
            {
                switch (evre)
                {
                    case Evre.Uygula:
                    {
                        var d = denemeler[di];
                        if (ai == 0)
                        {
                            if (d.profil != null) GrafikKalitesi.Ust = d.profil;
                            YeniGorunum.FircaKapali = d.fircasiz;
                            if (YeniGorunum.Acik != d.yeni) YeniGorunum.Acik = d.yeni;
                            GrafikKalitesi.Uygula();
                        }
                        Ayarla(Acilar[ai]);
                        hedefKare = Time.frameCount + OturmaKaresi;
                        evre = Evre.Otur;
                        break;
                    }
                    case Evre.Otur:
                        if (Time.frameCount < hedefKare) break;
                        baslangicKare = sonKare = Time.frameCount;
                        baslangicZaman = Time.realtimeSinceStartupAsDouble;
                        gpuToplam = cpuToplam = enUzun = 0;
                        gpuSayi = cpuSayi = ornekSayi = 0;
                        cizimToplam = batchToplam = setPassToplam = ucgenToplam = 0;
                        evre = Evre.Olc;
                        break;
                    case Evre.Olc:
                        if (Time.frameCount == sonKare) break;   // aynı kare: editör güncellemesi oyun karesinden sık olabilir
                        sonKare = Time.frameCount;
                        Ornekle();
                        if (Time.frameCount - baslangicKare < OlcumKaresi) break;
                        Kaydet();
                        ai++;
                        if (ai >= Acilar.Length) { ai = 0; di++; }
                        if (di >= denemeler.Length) { Bitir(); return; }
                        evre = Evre.Uygula;
                        break;
                }
            }
            catch (System.Exception ex)
            {
                Debug.LogWarning("Kurye Tycoon · görsel profil ölçümü: " + ex);
                Bitir();
            }
        }

        static void Ornekle()
        {
            ornekSayi++;
            enUzun = System.Math.Max(enUzun, Time.unscaledDeltaTime * 1000.0);
            if (rCizim.Valid) cizimToplam += rCizim.LastValue;
            if (rBatch.Valid) batchToplam += rBatch.LastValue;
            if (rSetPass.Valid) setPassToplam += rSetPass.LastValue;
            if (rUcgen.Valid) ucgenToplam += rUcgen.LastValue;
            FrameTimingManager.CaptureFrameTimings();
            bool cpuVar = false;
            if (FrameTimingManager.GetLatestTimings(1, zaman) > 0)
            {
                if (zaman[0].gpuFrameTime > 0.0) { gpuToplam += zaman[0].gpuFrameTime; gpuSayi++; }
                if (zaman[0].cpuMainThreadFrameTime > 0.0) { cpuToplam += zaman[0].cpuMainThreadFrameTime; cpuSayi++; cpuVar = true; }
            }
            if (!cpuVar && rAna.Valid && rAna.LastValue > 0) { cpuToplam += rAna.LastValue / 1e6; cpuSayi++; }   // ns → ms
        }

        static void Kaydet()
        {
            var d = denemeler[di];
            var a = Acilar[ai];
            int kare = Mathf.Max(1, Time.frameCount - baslangicKare);
            double ort = (Time.realtimeSinceStartupAsDouble - baslangicZaman) * 1000.0 / kare;
            double fps = ort > 0 ? 1000.0 / ort : 0;
            int n = Mathf.Max(1, ornekSayi);
            string gpu = gpuSayi > 0 ? (gpuToplam / gpuSayi).ToString("0.0", CultureInfo.InvariantCulture) : "—";
            string cpu = cpuSayi > 0 ? (cpuToplam / cpuSayi).ToString("0.0", CultureInfo.InvariantCulture) : "—";
            long cizim = cizimToplam / n, batch = batchToplam / n, sp = setPassToplam / n;
            double ucgen = ucgenToplam / (double)n / 1e6;
            rapor.AppendLine(string.Format(CultureInfo.InvariantCulture, "{0,-20} {1,-13} {2,6:0.0} {3,8:0.0} {4,9:0.0} {5,7} {6,7} {7,8} {8,7} {9,8} {10,8:0.00}",
                d.ad, a.ad, fps, ort, enUzun, gpu, cpu, cizim, batch, sp, ucgen));
            csv.AppendLine(string.Format(CultureInfo.InvariantCulture, "{0},{1},{2:0.0},{3:0.0},{4:0.0},{5},{6},{7},{8},{9},{10:0.00}",
                d.ad, a.ad, fps, ort, enUzun, gpu, cpu, cizim, batch, sp, ucgen));
            ScreenCapture.CaptureScreenshot(Path.Combine(klasor, $"{di + 1}{(char)('a' + ai)}_{d.ad}_{a.ad}.png"));
            File.WriteAllText(Path.Combine(klasor, "rapor.txt"), rapor.ToString());     // yarıda kalırsa da elde olsun
        }

        static void Ayarla(Aci a)
        {
            var clk = GameClock.I;
            float gun = Mathf.Floor(clk.TotalMinutes / 1440f) * 1440f;
            clk.RestoreTime(gun + a.saat * 60f, clk.StartDay);
            var mc = MapCamera.I;
            var cm = CityMap.I;
            Vector2 odak = cm != null ? (Vector2)cm.HQTile : Vector2.zero;
            var tip = typeof(MapCamera);
            tip.GetField("targetZoom", BindingFlags.Instance | BindingFlags.NonPublic)?.SetValue(mc, a.zoom);
            tip.GetField("targetFocus", BindingFlags.Instance | BindingFlags.NonPublic)?.SetValue(mc, odak);
            tip.GetField("focus", BindingFlags.Instance | BindingFlags.NonPublic)?.SetValue(mc, odak);
            tip.GetProperty("Zoom", BindingFlags.Instance | BindingFlags.Public)?.SetValue(mc, a.zoom);
        }

        // ---------------------------------------------------------------- u257: darboğaz ölçümü (uzak + orta)
        // Var olan Performans Ölçümü (Editor/PerformansOlcumu.cs: gölge, SSAO, efektler, çözünürlük, binalar, ağaçlar, orman,
        // donatı, canlılar, en ağır gruplar tek tek kapatılır) yeni görünüm açıkken gündüz uzak ve orta açıda arka arkaya çalışır.
        // Raporlar: <proje>/Logs/KuryePerformans_*.txt; yolları <proje>/GorselKontrol/darbogaz_<tarih>.txt'ye yazılır. ~5 dakika.

        const string DarbogazMenu = "Kurye Tycoon/Darboğaz Ölçümü (uzak + orta, oyun açıkken)";
        static readonly Aci[] DarbogazAcilari = { new Aci("gunduz_uzak", 12.5f, 0.12f), new Aci("gunduz_orta", 12.5f, 0.55f) };
        static bool dbCalisiyor, dbBasladi;
        static int dbAci, dbHedefKare;
        static readonly StringBuilder dbRapor = new StringBuilder();

        [MenuItem(DarbogazMenu, true)]
        static bool DbGecerli() => EditorApplication.isPlaying && !calisiyor && !dbCalisiyor && !PerformansOlcumu.Calisiyor;

        [MenuItem(DarbogazMenu)]
        static void DbBaslat()
        {
            var clk = GameClock.I;
            if (clk == null || MapCamera.I == null || CityMap.I == null)
            {
                EditorUtility.DisplayDialog("Darboğaz Ölçümü", "Önce oyunu başlat (şehir görünsün), sonra tekrar dene.", "Tamam");
                return;
            }
            eskiDakika = clk.TotalMinutes;
            eskiBaslangic = clk.StartDay;
            eskiDuraklama = clk.Paused;
            eskiYeni = YeniGorunum.Acik;
            eskiHava = WeatherFx.Enabled;
            eskiProfil = GrafikKalitesi.Ust;
            if (!YeniGorunum.Acik) YeniGorunum.Acik = true;
            GrafikKalitesi.Uygula();
            WeatherFx.Enabled = false;
            clk.Paused = true;
            dbRapor.Clear();
            dbRapor.AppendLine("Kurye Tycoon · darboğaz ölçümü · " + System.DateTime.Now.ToString("yyyy-MM-dd HH:mm") + " · " + DebugReport.CodeVersion);
            dbRapor.AppendLine($"Profil: {GrafikKalitesi.Ust.ad} · Game {Screen.width}×{Screen.height}");
            dbAci = 0;
            dbBasladi = false;
            dbHedefKare = -1;
            dbCalisiyor = true;
            PerformansOlcumu.Sessiz = true;
            EditorApplication.update += DbAdim;
            Debug.Log("Kurye Tycoon · darboğaz ölçümü başladı (uzak + orta, ~5 dakika; kamerayı oynatma)");
        }

        static void DbAdim()
        {
            if (!dbCalisiyor) return;
            if (!EditorApplication.isPlaying) { DbBitir(); return; }
            try
            {
                if (dbHedefKare < 0)
                {
                    Ayarla(DarbogazAcilari[dbAci]);
                    dbHedefKare = Time.frameCount + OturmaKaresi;
                    dbBasladi = false;
                    return;
                }
                if (!dbBasladi)
                {
                    if (Time.frameCount < dbHedefKare) return;
                    PerformansOlcumu.SonRapor = null;
                    EditorApplication.ExecuteMenuItem("Kurye Tycoon/Performans Ölçümü (oyun açıkken)");
                    dbBasladi = true;
                    return;
                }
                if (PerformansOlcumu.Calisiyor) return;
                dbRapor.AppendLine($"{DarbogazAcilari[dbAci].ad}: {PerformansOlcumu.SonRapor ?? "(rapor yok: ölçüm başlamadı ya da yarıda kaldı, Console'a bak)"}");
                dbAci++;
                dbHedefKare = -1;
                if (dbAci >= DarbogazAcilari.Length) DbBitir();
            }
            catch (System.Exception ex)
            {
                Debug.LogWarning("Kurye Tycoon · darboğaz ölçümü: " + ex);
                DbBitir();
            }
        }

        static void DbBitir()
        {
            dbCalisiyor = false;
            EditorApplication.update -= DbAdim;
            PerformansOlcumu.Sessiz = false;
            WeatherFx.Enabled = eskiHava;
            if (EditorApplication.isPlaying)
            {
                GrafikKalitesi.Ust = eskiProfil;
                YeniGorunum.Acik = eskiYeni;
                GrafikKalitesi.Uygula();
                if (GameClock.I != null) { GameClock.I.RestoreTime(eskiDakika, eskiBaslangic); GameClock.I.Paused = eskiDuraklama; }
            }
            string k = Path.Combine(Directory.GetCurrentDirectory(), "GorselKontrol");
            Directory.CreateDirectory(k);
            string yol = Path.Combine(k, "darbogaz_" + System.DateTime.Now.ToString("yyyyMMdd_HHmmss") + ".txt");
            File.WriteAllText(yol, dbRapor.ToString());
            Debug.Log("Kurye Tycoon · darboğaz ölçümü bitti → " + yol + "\n" + dbRapor);
            EditorUtility.DisplayDialog("Darboğaz Ölçümü", "Bitti. Raporlar:\n" + dbRapor, "Tamam");
        }

        static void Bitir()
        {
            calisiyor = false;
            EditorApplication.update -= Adim;
            Birak(ref rCizim); Birak(ref rBatch); Birak(ref rSetPass); Birak(ref rUcgen); Birak(ref rAna);
            if (EditorApplication.isPlaying)
            {
                YeniGorunum.FircaKapali = false;
                GrafikKalitesi.Ust = eskiProfil;
                YeniGorunum.Acik = eskiYeni;
                GrafikKalitesi.Uygula();
                WeatherFx.Enabled = eskiHava;
                if (GameClock.I != null) { GameClock.I.RestoreTime(eskiDakika, eskiBaslangic); GameClock.I.Paused = eskiDuraklama; }
            }
            else WeatherFx.Enabled = eskiHava;
            if (!string.IsNullOrEmpty(klasor))
            {
                File.WriteAllText(Path.Combine(klasor, "rapor.txt"), rapor.ToString());
                File.WriteAllText(Path.Combine(klasor, "rapor.csv"), csv.ToString());
                Debug.Log("Kurye Tycoon · görsel profil ölçümü bitti → " + klasor + "\n" + rapor);
                EditorUtility.RevealInFinder(Path.Combine(klasor, "rapor.txt"));
            }
        }
    }
}
