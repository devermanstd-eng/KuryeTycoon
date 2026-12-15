using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEngine;

namespace KuryeTycoon.EditorTools
{
    /// <summary>
    /// u144: derlenmiş oyunu denemek için Windows derlemesi. Derleme profili gerekmez (Unity 6'da File > Build And Run profil
    /// ister, profil dosyası projeye yazılır). Çıktı proje klasöründe "Derleme/KuryeTycoon.exe" (repo dışı); bitince oyun açılır.
    /// Oyun editördeki şehir ayarıyla başlar ("-organik" / "-izgara"). Oyunun günlüğü: %USERPROFILE%/AppData/LocalLow/DefaultCompany/KuryeTycoon/Player.log (kayıtlar editörle ortak).
    /// </summary>
    static class WindowsDerlemesi
    {
        [MenuItem("Kurye Tycoon/Windows derlemesi (deneme)")]
        static void Derle() => Derle(false);

        /// <summary>u146: geliştirme derlemesi, açılınca editörün Profiler'ına bağlanır (yükleme ölçümü için).</summary>
        [MenuItem("Kurye Tycoon/Windows derlemesi (profil, geliştirme)")]
        static void DerleProfil() => Derle(true);

        static void Derle(bool profil)
        {
            var sahneler = EditorBuildSettings.scenes.Where(s => s.enabled && File.Exists(s.path)).Select(s => s.path).ToArray();
            if (sahneler.Length == 0)
            {
                var acik = UnityEditor.SceneManagement.EditorSceneManager.GetActiveScene().path;
                if (!string.IsNullOrEmpty(acik)) sahneler = new[] { acik };
            }
            if (sahneler.Length == 0)
            {
                Debug.LogError("Kurye Tycoon · derleme: sahne yok (Build Settings'te ya da açık kayıtlı sahne gerekli).");
                return;
            }
            string kok = Path.GetDirectoryName(Application.dataPath);
            string yol = Path.Combine(kok, "Derleme", "KuryeTycoon.exe");
            // u262: proje ayarı 3D render ayarına bağlı olsun (yoksa derlenen oyun siyah ekranda kalıyordu: DerlemeHazirlik)
            if (!DerlemeHazirlik.Hazirla(BuildTarget.StandaloneWindows64, out var geriAl))
            {
                EditorUtility.DisplayDialog("Derleme", "3D render ayarı derlemeye girmiyor; derleme yapılmadı (oyun siyah ekranda kalırdı). Ayrıntı Console'da.", "Tamam");
                return;
            }
            BuildReport rapor;
            try
            {
                rapor = BuildPipeline.BuildPlayer(new BuildPlayerOptions
                {
                    scenes = sahneler,
                    locationPathName = yol,
                    target = BuildTarget.StandaloneWindows64,
                    options = profil ? BuildOptions.Development | BuildOptions.ConnectWithProfiler : BuildOptions.None
                });
            }
            finally { geriAl(); }
            var o = rapor.summary;
            Debug.Log($"Kurye Tycoon · derleme: {o.result}, {o.totalTime.TotalSeconds:0} sn, {o.totalSize / (1024 * 1024)} MB, " +
                      $"{o.totalErrors} hata → {yol}");
            // organik şehir editörde PlayerPrefs ayarı: derlenmiş oyuna komut satırıyla geçer (SehirPlani.Aktif)
            if (o.result == BuildResult.Succeeded) System.Diagnostics.Process.Start(yol, SehirPlani.Aktif ? "-organik" : "-izgara");
        }
    }
}
