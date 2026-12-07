using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// u100: müşterinin oturduğu muhitin siparişe etkisi (organik şehir planındaki bölge harfi; ızgara şehirde hep Normal).
    ///  • Zengin muhit ('V': City Park çevresi ve Green Hill villaları): sepet ~%25 büyük, cömert müşteri daha çok,
    ///    bahşiş şansı ×1,4 ve tavanı +600 Ft.
    ///  • Ücra yer ('U': şehir lekesinin en dış kenarındaki evler): bahşiş şansı ×1,4 ("bu kadar yolu geldin").
    /// Kurye uzun yolu zaten mesafe ücretiyle alır; ücra yerde ayrıca ücret yok.
    /// </summary>
    public static class Muhit
    {
        public enum Tur { Normal, Zengin, Ucra }

        public const float ZenginSepet = 1.25f;
        public const float BahsisSansi = 1.4f;
        public const float ZenginBahsisTavani = 600f;

        public static Tur Of(Vector2Int t)
        {
            if (!CityMap.Organik) return Tur.Normal;
            switch (SehirPlani.ZoneHarf(t.x, t.y))
            {
                case 'V': return Tur.Zengin;
                case 'U': return Tur.Ucra;
                default: return Tur.Normal;
            }
        }

        public static float SepetCarpani(Vector2Int t) => Of(t) == Tur.Zengin ? ZenginSepet : 1f;

        /// <summary>Zengin muhitte cömert müşteri iki kat sık (%15 → %30), aceleci biraz daha çok; normal müşteri azalır.</summary>
        public static CustomerType MusteriTuru(Vector2Int t)
        {
            float r = Random.value;
            if (Of(t) == Tur.Zengin)
            {
                if (r < 0.40f) return CustomerType.Normal;
                if (r < 0.60f) return CustomerType.Aceleci;
                if (r < 0.90f) return CustomerType.Comert;
                return CustomerType.Zor;
            }
            if (r < 0.55f) return CustomerType.Normal;
            if (r < 0.75f) return CustomerType.Aceleci;
            if (r < 0.90f) return CustomerType.Comert;
            return CustomerType.Zor;
        }

        public static float BahsisSansCarpani(Vector2Int t) => Of(t) != Tur.Normal ? BahsisSansi : 1f;
        public static float BahsisTavanEki(Vector2Int t) => Of(t) == Tur.Zengin ? ZenginBahsisTavani : 0f;

        /// <summary>Bahşiş haberinde neden ("villadan", "ücra evden"); normal muhitte boş.</summary>
        public static string Neden(Vector2Int t) =>
            Of(t) == Tur.Zengin ? Dil.L(" (villa muhiti)") : Of(t) == Tur.Ucra ? Dil.L(" (ücra ev)") : "";
    }
}
