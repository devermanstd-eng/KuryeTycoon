using System.IO;
using UnityEditor;
using UnityEngine;

namespace KuryeTycoon.EditorTools
{
    /// <summary>
    /// u319: "Kurye Tycoon > Kalite Turu": arayüzün her ekranının görüntüsünü tek seferde alır (GameUI.KaliteTuruCek:
    /// Scripts/UI/KaliteTuruUI.cs). Oyun açıkken (Play) çalışır; ana menüdeyse kaydı kendisi yükler. Çıktı:
    /// &lt;proje&gt;/KaliteTuru/&lt;tarih&gt;/ (repo dışı): 000_ana_menu.jpg, &lt;görünüm&gt;/pencere_*.jpg, telefon_*.jpg, esc_menusu.jpg,
    /// notlar.txt (son satırı "bitti"). Oyuncunun kayıtlarına yazmaz. Haritanın açıları için: Görsel Kontrol.
    ///  • "Arka planda çalış": Unity öndeki uygulama değilken de Play sürsün (Application.runInBackground; yalnız bu Unity
    ///    oturumu, proje ayarına dokunmaz). Uzaktan denetimde Unity arkada kalır; kapalıyken oyun arkada durur.
    /// </summary>
    [InitializeOnLoad]
    public static class KaliteTuru
    {
        const string Kok = "Kurye Tycoon/Kalite Turu/";
        const string SimdikiYol = Kok + "Ekranları çek: şimdiki görünüm (oyun açıkken)";
        const string HepsiYol = Kok + "Ekranları çek: açık + karanlık + toon (oyun açıkken)";
        const string HaritaYol = Kok + "Haritayı çek: 7 açı (oyun açıkken; ana menüdeyse yeni oyun)";
        const string ArkaPlanYol = Kok + "Arka planda çalış (bu Unity oturumu)";
        const string ArkaPlanAnahtar = "KuryeTycoon.KaliteTuru.ArkaPlan";

        static KaliteTuru()
        {
            EditorApplication.playModeStateChanged -= DurumDegisti;
            EditorApplication.playModeStateChanged += DurumDegisti;
        }

        static void DurumDegisti(PlayModeStateChange d)
        {
            if (d == PlayModeStateChange.EnteredPlayMode && SessionState.GetBool(ArkaPlanAnahtar, false)) Application.runInBackground = true;
            if (d == PlayModeStateChange.ExitingPlayMode) GameUI.KaliteTuruYuvaGeriAl();
        }

        [MenuItem(ArkaPlanYol, false, 200)]
        static void ArkaPlan()
        {
            bool yeni = !SessionState.GetBool(ArkaPlanAnahtar, false);
            SessionState.SetBool(ArkaPlanAnahtar, yeni);
            if (EditorApplication.isPlaying && yeni) Application.runInBackground = true;
        }

        [MenuItem(ArkaPlanYol, true)]
        static bool ArkaPlanGecerli()
        {
            Menu.SetChecked(ArkaPlanYol, SessionState.GetBool(ArkaPlanAnahtar, false));
            return true;
        }

        [MenuItem(SimdikiYol, true)]
        static bool SimdikiGecerli() => EditorApplication.isPlaying;

        [MenuItem(HepsiYol, true)]
        static bool HepsiGecerli() => EditorApplication.isPlaying;

        [MenuItem(SimdikiYol, false, 201)]
        static void Simdiki() => Baslat(false);

        [MenuItem(HepsiYol, false, 202)]
        static void Hepsi() => Baslat(true);

        [MenuItem(HaritaYol, true)]
        static bool HaritaGecerli() => EditorApplication.isPlaying;

        [MenuItem(HaritaYol, false, 203)]
        static void Harita()
        {
            var ui = Object.FindAnyObjectByType<GameUI>();
            if (ui == null || ui.KaliteTuruSuruyor)
            {
                Debug.LogWarning("Kurye Tycoon · kalite turu: arayüz yok ya da tur sürüyor.");
                return;
            }
            string klasor = Path.Combine(Directory.GetCurrentDirectory(), "KaliteTuru", "harita_" + System.DateTime.Now.ToString("yyyyMMdd_HHmmss"));
            Debug.Log("Kurye Tycoon · harita açıları başladı → " + klasor);
            ui.StartCoroutine(ui.KaliteTuruHaritaCek(klasor));
        }

        static void Baslat(bool butunGorunumler)
        {
            var ui = Object.FindAnyObjectByType<GameUI>();
            if (ui == null)
            {
                Debug.LogWarning("Kurye Tycoon · kalite turu: arayüz bulunamadı (oyun açık mı?).");
                return;
            }
            if (ui.KaliteTuruSuruyor)
            {
                Debug.LogWarning("Kurye Tycoon · kalite turu zaten sürüyor.");
                return;
            }
            string klasor = Path.Combine(Directory.GetCurrentDirectory(), "KaliteTuru", System.DateTime.Now.ToString("yyyyMMdd_HHmmss"));
            Debug.Log("Kurye Tycoon · kalite turu başladı → " + klasor);
            ui.StartCoroutine(ui.KaliteTuruCek(klasor, butunGorunumler, 30));   // kayıt yoksa bot 30 gün oynar
        }
    }
}
