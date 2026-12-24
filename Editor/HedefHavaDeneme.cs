using UnityEditor;
using UnityEngine;

namespace KuryeTycoon.EditorTools
{
    /// <summary>
    /// Hedef şehir havasının nadir anlarını beklemeden görmek için (Play'de; kayda girmez). Hava türü "Deneme: Hava ve saat" menüsünden
    /// seçilir, buradakiler onun ayrıntısını zorlar.
    /// </summary>
    public static class HedefHavaDeneme
    {
        const string Kok = "Kurye Tycoon/Deneme: Hava ayrıntısı/";

        [MenuItem(Kok + "Hafif (çisenti, seyrek kar)")] static void Hafif() { HedefHava.DeneSiddet = 0f; Yaz("hafif yağış"); }
        [MenuItem(Kok + "Yoğun (sağanak, tipi)")] static void Yogun() { HedefHava.DeneSiddet = 1f; Yaz("yoğun yağış"); }
        [MenuItem(Kok + "Sis")] static void Sis() { HedefHava.DeneSis = 0.85f; Yaz("sis"); }
        [MenuItem(Kok + "Dolu")] static void Dolu() { HedefHava.DeneDolu = 1f; Yaz("dolu"); }
        [MenuItem(Kok + "Kırağı")] static void Kiragi() { HedefHava.DeneKiragi = 1f; Yaz("kırağı"); }
        [MenuItem(Kok + "Gökkuşağı")] static void Gokkusagi() { HedefHava.DeneGokkusagi = 1f; Yaz("gökkuşağı"); }
        [MenuItem(Kok + "Su birikintisi (kuru havada)")] static void Birikinti() { HedefHava.DeneBirikinti = 0.8f; Yaz("su birikintisi"); }
        [MenuItem(Kok + "Hepsini bırak (kendi hâline)")]
        static void Birak()
        {
            HedefHava.DeneSiddet = HedefHava.DeneSis = HedefHava.DeneDolu = HedefHava.DeneKiragi = HedefHava.DeneGokkusagi = HedefHava.DeneBirikinti = -1f;
            Yaz("kendi hâline");
        }
        [MenuItem(Kok + "Durumu Console'a yaz")]
        static void Durum() => Debug.Log($"Kurye Tycoon · hava: açık {HedefHava.Acik}, yağmur {HedefHava.Yagmur:0.00} (çisenti {HedefHava.Cisenti:0.00}), kar {HedefHava.Kar:0.00}, " +
            $"tipi {HedefHava.Tipi:0.00}, sis {HedefHava.Sis:0.00}, rüzgâr {HedefHava.Ruzgar:0.00}, ıslak {HedefHava.Islaklik:0.00}, birikinti {HedefHava.Birikinti:0.00}, " +
            $"kar örtüsü {HedefHava.KarOrtusu:0.00}, erime {HedefHava.Erime:0.00}, kırağı {HedefHava.Kiragi:0.00}, buz {HedefHava.Buz:0.00}, gölgesiz {HedefHava.Golgesiz:0.00}, far {HedefHava.Far:0.00}");

        static void Yaz(string ne) => Debug.Log(HedefHava.Acik ? "Kurye Tycoon: hava ayrıntısı: " + ne + " (deneme)" : "Kurye Tycoon: hedef şehir açık değil, bu menü etkisiz.");
    }
}
