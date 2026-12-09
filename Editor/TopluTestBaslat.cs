using System.IO;
using UnityEditor;
using UnityEngine;

namespace KuryeTycoon.EditorTools
{
    /// <summary>
    /// u160: toplu simülasyonu Unity'nin içinden başlatır. Toplu test Unity kapalıyken çalışır (aynı proje iki kez açılamaz):
    /// bu menü Tools/toplu_test.bat'ı ayrı bir pencerede "bekle" argümanıyla açar (bat Unity'nin kapanmasını bekler) ve
    /// Unity'yi kapatır. Ayarlar: 32× (denge onayı), hepsi (5 şehir tohumu + senaryolar), Klasik 60 gün; birkaç saat sürer.
    /// Rapor: &lt;proje&gt;/TopluTest/toplu_*/toplu_ozet.txt. Yalnız Windows (Mac: Tools/toplu_test.sh, Unity kapalıyken).
    /// </summary>
    static class TopluTestBaslat
    {
        [MenuItem("Kurye Tycoon/Toplu test başlat (Unity kapanır)")]
        static void Baslat() => Baslat("hepsi", "5 şehir + senaryolar, 60 gün; birkaç saat");

        /// <summary>u186: yalnız 5 şehir tohumu (Klasik, 60 gün; ~1 saat 45 dk): denge bandı (pazar payı, paket beklemesi) bunlarda ölçülür.</summary>
        [MenuItem("Kurye Tycoon/Toplu test başlat: yalnız 5 şehir (Unity kapanır)")]
        static void BaslatTohum() => Baslat("tohum", "yalnız 5 şehir tohumu, Klasik 60 gün; ~1 saat 45 dk");

        static void Baslat(string secim, string aciklama)
        {
            if (Application.platform != RuntimePlatform.WindowsEditor)
            {
                EditorUtility.DisplayDialog("Toplu test", "Bu menü yalnız Windows'ta. Mac'te Unity kapalıyken Tools/toplu_test.sh.", "Tamam");
                return;
            }
            string bat = Path.GetFullPath(Path.Combine(Application.dataPath, "KuryeTycoon", "Tools", "toplu_test.bat"));
            if (!File.Exists(bat))
            {
                EditorUtility.DisplayDialog("Toplu test", "Bulunamadı: " + bat, "Tamam");
                return;
            }
            if (!EditorUtility.DisplayDialog("Toplu test",
                    $"Unity kapanacak ve toplu test ayrı bir pencerede başlayacak (32×, {aciklama}).\n\n" +
                    "Kaydedilmemiş sahne değişikliği varsa önce kaydet. Bilgisayar uyumasın.",
                    "Başlat", "Vazgeç"))
                return;
            if (EditorApplication.isPlaying) EditorApplication.isPlaying = false;
            var psi = new System.Diagnostics.ProcessStartInfo("cmd.exe",
                $"/c start \"Kurye Tycoon toplu test\" \"{bat}\" 32 {secim} 60 bekle")
            {
                UseShellExecute = true,
                WorkingDirectory = Path.GetDirectoryName(bat)
            };
            System.Diagnostics.Process.Start(psi);
            Debug.Log("Kurye Tycoon · toplu test başlatıldı, Unity kapanıyor: " + bat);
            EditorApplication.Exit(0);
        }
    }
}
