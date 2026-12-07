using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>Normal = 0: eski kayıtlarda alan yok, Normal sayılır.</summary>
    public enum DifficultyLevel { Normal = 0, Kolay = 1, Zor = 2 }

    /// <summary>
    /// Zorluk seviyesi: kurulum ekranında seçilir, kayda yazılır, oyun içinde değişmez.
    /// Birkaç denge çarpanını değiştirir (Normal'de hepsi 1, yani oyun eskisi gibi):
    ///  • Sipariş sıklığı (OrderManager)          Kolay ×1,15  Zor ×0,88
    ///  • Kurye seçiciliği / teklif beklentisi    Kolay ×0,85  Zor ×1,12   (Courier.OfferThreshold)
    ///  • Kurye başvurusu sıklığı                  Kolay ×1,3   Zor ×0,8    (CourierManager)
    ///  • Sürpriz vergi/harç arası (gün)           Kolay ×1,5   Zor ×0,75   (EconomyManager)
    ///  • Başlangıç kasası                          Kolay 3 000 €  Normal 1 625 €  Zor 1 375 €   (GameBootstrap)
    ///    (2026-11 testi: 2 500 € ile akıllı bot ilk 2 haftada serbest kasanın en dibinde bile 1 240 € tutuyordu;
    ///     Normal'de ilk 2 hafta kasanın sıfıra yaklaşması hedeflendi.)
    /// </summary>
    public static class Difficulty
    {
        public static DifficultyLevel Level = DifficultyLevel.Normal;

        public static readonly DifficultyLevel[] Levels = { DifficultyLevel.Kolay, DifficultyLevel.Normal, DifficultyLevel.Zor };

        static bool Easy => Level == DifficultyLevel.Kolay;
        static bool Hard => Level == DifficultyLevel.Zor;

        public static float OrderRate => Easy ? 1.15f : Hard ? 0.88f : 1f;
        public static float OfferThreshold => Easy ? 0.85f : Hard ? 1.12f : 1f;
        public static float ApplicationRate => Easy ? 1.3f : Hard ? 0.8f : 1f;
        public static float SurpriseInterval => Easy ? 1.5f : Hard ? 0.75f : 1f;
        /// <summary>Başlangıç kasasının çarpanı (taban 2 500 €).</summary>
        public static float StartCash => StartCashFor(Level);
        public static float StartCashFor(DifficultyLevel d) => d == DifficultyLevel.Kolay ? 1.2f : d == DifficultyLevel.Zor ? 0.55f : 0.65f;

        public static string Name(DifficultyLevel d) =>
            d == DifficultyLevel.Kolay ? Dil.L("Kolay") : d == DifficultyLevel.Zor ? Dil.L("Zor") : Dil.L("Normal");

        /// <summary>Kurulum ekranında gösterilen başlangıç kasası (Klasik oyunda tecrübe çarpanı ve Sermaye dahil).</summary>
        static string Kasa(DifficultyLevel d) =>
            GameBootstrap.I != null ? GameData.Ft(GameBootstrap.I.BaslangicKasasi(d)) : GameData.Ft((long)(1000000 * StartCashFor(d)));

        public static string Description(DifficultyLevel d)
        {
            switch (d)
            {
                case DifficultyLevel.Kolay:
                    return Dil.L("Oyunu öğrenmek için: daha çok sipariş (+%15), kuryeler daha az seçici, kurye kayıtları daha sık, başlangıç kasası ") + Kasa(d) + ".";
                case DifficultyLevel.Zor:
                    return Dil.L("Deneyimliler için: daha az sipariş (−%12), kuryeler daha seçici, kurye kayıtları daha seyrek, başlangıç kasası ") + Kasa(d) + ".";
                default:
                    return Dil.L("Oyunun dengelendiği seviye. Başlangıç kasası ") + Kasa(d) + Dil.L(": ilk iki hafta kasa dar, her harcamayı düşün.");
            }
        }

        // Kurulum ekranında son seçilen (bu bilgisayarda hatırlanır)
        const string PrefKey = "KuryeTycoon.Zorluk";

        public static DifficultyLevel LastChoice
        {
            get => (DifficultyLevel)Mathf.Clamp(PlayerPrefs.GetInt(PrefKey, 0), 0, 2);
            set { PlayerPrefs.SetInt(PrefKey, (int)value); PlayerPrefs.Save(); }
        }
    }

    /// <summary>Kurulum ekranındaki zorluk seçimi.</summary>
    public partial class GameUI
    {
        DifficultyLevel setupDifficulty;
        bool setupDifficultyLoaded;   // PlayerPrefs alan başlatıcısında okunamaz (Unity izin vermez), ilk çizimde okunur
    }
}
