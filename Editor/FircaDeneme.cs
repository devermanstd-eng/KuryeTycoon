using UnityEditor;
using UnityEngine;

namespace KuryeTycoon.EditorTools
{
    /// <summary>
    /// Fırça filtresi denemesi (u245): ana menü garajındaki "elle boyanmış" filtreyi açar / kapatır ve şiddetini seçer
    /// (FircaFiltre, PlayerPrefs). Play'de ana menü açıkken seçilirse bir kare içinde değişir. Seçili olan işaretli görünür.
    /// Garaj: orijinal / toon render (u246): filtrenin altındaki render'ı seçer (AnaMenuGaraj.Stil). Toon render
    /// Kurye Tycoon > Blender > Ana menü garajını üret (toon deneme) ile üretilir (Resources/UI/AnaMenuToon/); üretilmemişse
    /// toon seçili olsa da orijinal gösterilir. Play'de ana menü açıkken seçilirse menü bir sonraki karede yeni render'la kurulur.
    /// Logo: yeni (temalı) / eski (u247): AnaMenuGorselleri.LogoEski. Yeni logo Kurye Tycoon > Blender > Logoyu üret (temalı harfler)
    /// ile üretilir (Resources/UI/AnaMenu/logo_tema.png ve toon hâli AnaMenuToon/logo.png); üretilmemişse eski logo gösterilir.
    /// </summary>
    public static class FircaDeneme
    {
        const string Kok = "Kurye Tycoon/Deneme: Fırça efekti/";

        [MenuItem(Kok + "Açık", false, 0)] static void Ac() => FircaFiltre.Acik = true;
        [MenuItem(Kok + "Açık", true)] static bool AcDogrula() { Menu.SetChecked(Kok + "Açık", FircaFiltre.Acik); return true; }
        [MenuItem(Kok + "Kapalı (orijinal)", false, 1)] static void Kapat() => FircaFiltre.Acik = false;
        [MenuItem(Kok + "Kapalı (orijinal)", true)] static bool KapatDogrula() { Menu.SetChecked(Kok + "Kapalı (orijinal)", !FircaFiltre.Acik); return true; }

        [MenuItem(Kok + "Şiddet: hafif", false, 20)] static void Hafif() { FircaFiltre.Siddet = 0; FircaFiltre.Acik = true; }
        [MenuItem(Kok + "Şiddet: hafif", true)] static bool HafifD() { Menu.SetChecked(Kok + "Şiddet: hafif", FircaFiltre.Siddet == 0); return true; }
        [MenuItem(Kok + "Şiddet: orta", false, 21)] static void Orta() { FircaFiltre.Siddet = 1; FircaFiltre.Acik = true; }
        [MenuItem(Kok + "Şiddet: orta", true)] static bool OrtaD() { Menu.SetChecked(Kok + "Şiddet: orta", FircaFiltre.Siddet == 1); return true; }
        [MenuItem(Kok + "Şiddet: güçlü", false, 22)] static void Guclu() { FircaFiltre.Siddet = 2; FircaFiltre.Acik = true; }
        [MenuItem(Kok + "Şiddet: güçlü", true)] static bool GucluD() { Menu.SetChecked(Kok + "Şiddet: güçlü", FircaFiltre.Siddet == 2); return true; }

        [MenuItem(Kok + "Garaj: orijinal render", false, 40)] static void GarajOrijinal() => AnaMenuGaraj.Stil = 0;
        [MenuItem(Kok + "Garaj: orijinal render", true)] static bool GarajOrijinalD() { Menu.SetChecked(Kok + "Garaj: orijinal render", AnaMenuGaraj.Stil == 0); return true; }
        [MenuItem(Kok + "Garaj: toon render", false, 41)]
        static void GarajToon()
        {
            AnaMenuGaraj.Stil = 1;
            if (!AnaMenuGaraj.ToonVar)
                Debug.LogWarning("Kurye Tycoon: toon garaj render'ı yok (Resources/UI/AnaMenuToon/garaj.png); orijinal gösterilir. " +
                                 "Üretmek için: Kurye Tycoon > Blender > Ana menü garajını üret (toon deneme).");
        }
        [MenuItem(Kok + "Garaj: toon render", true)] static bool GarajToonD() { Menu.SetChecked(Kok + "Garaj: toon render", AnaMenuGaraj.Stil == 1); return true; }

        [MenuItem(Kok + "Logo: yeni (temalı)", false, 60)]
        static void LogoYeni()
        {
            AnaMenuGorselleri.LogoEski = false;
            if (!AnaMenuGorselleri.LogoTemaVar)
                Debug.LogWarning("Kurye Tycoon: temalı logo yok (Resources/UI/AnaMenu/logo_tema.png); eski logo gösterilir. " +
                                 "Üretmek için: Kurye Tycoon > Blender > Logoyu üret (temalı harfler).");
        }
        [MenuItem(Kok + "Logo: yeni (temalı)", true)] static bool LogoYeniD() { Menu.SetChecked(Kok + "Logo: yeni (temalı)", !AnaMenuGorselleri.LogoEski); return true; }
        [MenuItem(Kok + "Logo: eski", false, 61)] static void LogoEski() => AnaMenuGorselleri.LogoEski = true;
        [MenuItem(Kok + "Logo: eski", true)] static bool LogoEskiD() { Menu.SetChecked(Kok + "Logo: eski", AnaMenuGorselleri.LogoEski); return true; }
    }
}
