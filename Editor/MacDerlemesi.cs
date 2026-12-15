using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEngine;

namespace KuryeTycoon.EditorTools
{
    /// <summary>
    /// u244: Mac derlemesi (Windows derlemesinin eşi). M2 Air'de editör yükü olmadan kare hızını ölçmek ve Mac'li arkadaşlara
    /// denetmek için. Çıktı proje klasöründe "Derleme/Mac/KuryeTycoon.app" (repo dışı); bitince oyun açılır ve Finder'da gösterilir
    /// (arkadaşa göndermek için: sağ tık > Sıkıştır, zip'i gönder). Derleme profili gerekmez, profil dosyası projeye yazılmaz.
    /// Oyun editördeki şehir ayarıyla başlar ("-organik" / "-izgara"); çift tıklayınca organik şehir (varsayılan).
    /// İmzasız: başka bir Mac'te ilk açılışta Sistem Ayarları > Gizlilik ve Güvenlik > "Yine de Aç" gerekir.
    /// Oyunun günlüğü: ~/Library/Logs/&lt;şirket&gt;/&lt;ürün adı&gt;/Player.log. Windows'ta da derlenir (Unity Hub'da Mac Build Support kuruluysa).
    /// </summary>
    static class MacDerlemesi
    {
        [MenuItem("Kurye Tycoon/Mac derlemesi (deneme)")]
        static void Derle() => Derle(false);

        /// <summary>Geliştirme derlemesi: açılınca editörün Profiler'ına bağlanır (yavaş yerleri bulmak için).</summary>
        [MenuItem("Kurye Tycoon/Mac derlemesi (profil, geliştirme)")]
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
                Debug.LogError("Kurye Tycoon · Mac derlemesi: sahne yok (Build Settings'te ya da açık kayıtlı sahne gerekli).");
                return;
            }
            string kok = Path.GetDirectoryName(Application.dataPath);
            string yol = Path.Combine(kok, "Derleme", "Mac", "KuryeTycoon.app");
            // u262: proje ayarı 3D render ayarına bağlı olsun (yoksa derlenen oyun siyah ekranda kalıyordu: DerlemeHazirlik)
            if (!DerlemeHazirlik.Hazirla(BuildTarget.StandaloneOSX, out var geriAl))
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
                    target = BuildTarget.StandaloneOSX,
                    options = profil ? BuildOptions.Development | BuildOptions.ConnectWithProfiler : BuildOptions.None
                });
            }
            finally { geriAl(); }
            var o = rapor.summary;
            Debug.Log($"Kurye Tycoon · Mac derlemesi: {o.result}, {o.totalTime.TotalSeconds:0} sn, {o.totalSize / (1024 * 1024)} MB, " +
                      $"{o.totalErrors} hata → {yol}");
            if (o.result != BuildResult.Succeeded) return;
            EditorUtility.RevealInFinder(yol);
            if (Application.platform == RuntimePlatform.OSXEditor)
                System.Diagnostics.Process.Start("open", $"\"{yol}\" --args {(SehirPlani.Aktif ? "-organik" : "-izgara")}");
        }
    }
}
