using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Kimlik kartları ve kurye tablosu: sayı okumak yerine göz gezdirerek anlaşılsın.
    ///  • Kart: solda profil resmi (sağ altında tecrübe rozeti), sağda isim, araç simgesi ve durum etiketleri.
    ///    İşe Alım'daki başvurular ve Kuryeler penceresi aynı kartı kullanır.
    ///  • Beceriler "0.85 / 1.12" gibi sayılar yerine 1–5 yıldız (her beceri kendi aralığına göre). Üstüne gelince ne işe yaradığı yazar.
    ///  • Moral yüz simgesiyle (gülen / düz / üzgün); profil resmindeki yüz ifadesi de moralle değişir.
    ///  • Kuryeler penceresinde "Kartlar / Tablo": tabloda sütun başlığına tıklayınca sıralanır, satıra tıklayınca kartı açılır.
    /// </summary>
    public partial class GameUI
    {
        static readonly Color StarOn = new Color(1f, 0.79f, 0.3f);
        static readonly Color StarOff = new Color(1f, 1f, 1f, 0.14f);
        static readonly Color FatigueColor = new Color(1f, 0.6f, 0.2f);

        // ---------------------------------------------------------------- yıldızlar ve beceriler

        static int Stars(float v, float min, float max) => Mathf.Clamp(1 + Mathf.RoundToInt(Mathf.Clamp01((v - min) / (max - min)) * 4f), 1, 5);
        static int SpeedStars(float v) => Stars(v, 0.85f, 1.3f);
        static int CareStars(float v) => Stars(v, 0.55f, 1f);
        static int StaminaStars(float v) => Stars(v, 0.7f, 1.3f);

        /// <summary>Durum sırası: önce sorunlular, en sonda çevrimdışı.</summary>
        static int StateRank(Courier c)
        {
            if (c.cashBlocked) return 0;
            switch (c.State)
            {
                case CourierState.Izinli: return 1;
                case CourierState.AdresSorunu: return 2;
                case CourierState.Mola: return 3;
                case CourierState.Bosta: return 4;
                case CourierState.DukkanaGidiyor: case CourierState.Bekliyor: return 5;
                case CourierState.MusteriyeGidiyor: case CourierState.KataCikiyor: return 6;
                default: return 7;
            }
        }

        static string ShortState(Courier c)
        {
            if (c.cashBlocked) return Dil.L("Hesap kilitli");
            switch (c.State)
            {
                case CourierState.Cevrimdisi: return Dil.L("Çevrimdışı");
                case CourierState.Bosta: return Dil.L("Boşta");
                case CourierState.DukkanaGidiyor: return Dil.L("Dükkana");
                case CourierState.Bekliyor: return Dil.L("Dükkanda");
                case CourierState.MusteriyeGidiyor: return Dil.L("Müşteriye");
                case CourierState.AdresSorunu: return Dil.L("Adres sorunu");
                case CourierState.KataCikiyor: return Dil.L("Teslim ediyor");
                case CourierState.Mola: return Dil.L("Molada");
                case CourierState.Izinli: return Dil.L("İzinli");
                default: return c.StateName;
            }
        }
    }
}
