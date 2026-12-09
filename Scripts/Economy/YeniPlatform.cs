using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// u186: yeni platformun tanınırlığı. Gerçek hayatta yeni kurulan bir kurye platformunu kimse tanımaz: dükkân listelense de
    /// müşteri uygulamayı bilmez, siparişler yavaş gelir (kurucusu dağıtım yapan yerel bir servis oturmuş halde günde ~20 teslimat;
    /// yeni bir markanın ilk 100 siparişi genelde bir aya yayılır). Eskiden 1. günden tam talep geliyordu: 2 dükkândan günde ~150
    /// sipariş, 2–4 kuryeyle yarısından çoğu iptal ya da kaçan (toplu test u161–u164, 1. gün: 57 teslimat, 63 iptal, 28 kaçan).
    /// Talep çarpanı düşük başlar ve 5 gün boyunca saat saat, düzgünce tama çıkar (6. gün başında %100). İyi teslimat ağızdan
    /// ağıza yayılır: her 400 teslimat +%1 öne geçirir, en fazla +%15. (u187: u186'da teslimatla artış 3–4 günde birden tama
    /// çıkarıyor, kuryeler yetişemiyor, 4–6. günlerde iptal patlıyordu; toplu test toplu_20261209_154649.)
    ///  • Başlangıç %45; markanın tanınırlık geliştirmesi (tecrübe) ve yeni şehre taşınmış marka her seviye için +%10.
    /// Kayda girmez: şirket günü ve toplam teslimattan hesaplanır. İptal ve kaçan siparişin itibar cezası değişmez.
    /// </summary>
    public static class YeniPlatform
    {
        public const float Baslangic = 0.45f;
        public const float TamGun = 5f;            // kaç günde tama çıkar
        public const float TeslimatBasina = 400f;  // her bu kadar teslimat +%1
        public const float TeslimatEnFazla = 0.15f;

        static int onbellekGun = -1;
        static long gecmisTeslimat;
        static float onceki = -1f;

        static long ToplamTeslimat
        {
            get
            {
                int gun = GameClock.I != null ? GameClock.I.CompanyDay : 0;
                if (gun != onbellekGun)
                {
                    onbellekGun = gun;
                    gecmisTeslimat = 0;
                    if (StatsHistory.I != null) foreach (var d in StatsHistory.I.Days) gecmisTeslimat += d.deliveries;
                }
                return gecmisTeslimat + (EconomyManager.I != null ? EconomyManager.I.Today.deliveries : 0);
            }
        }

        /// <summary>Başlangıç tanınırlığı: marka geliştirmesi ve taşınılan şehirler yükseltir.</summary>
        public static float Taban => Mathf.Clamp01(Baslangic + 0.10f * Marka.Seviye(MarkaPerk.Taninirlik) + 0.10f * Marka.AktifSehir);

        /// <summary>Şu anki tanınırlık (0–1): OrderManager sipariş hızını bununla çarpar.</summary>
        public static float Taninirlik
        {
            get
            {
                if (GameClock.I == null) return 1f;
                int gun = GameClock.I.CompanyDay;
                if (gun > TamGun) return 1f;
                float t = Taban;
                float gunKesri = (GameClock.I.TotalMinutes % 1440f) / 1440f;
                float ilerleme = Mathf.Clamp01((gun - 1 + gunKesri) / TamGun);
                float agizdan = Mathf.Min(TeslimatEnFazla, ToplamTeslimat / TeslimatBasina * 0.01f);
                return Mathf.Clamp01(Mathf.Lerp(t, 1f, ilerleme) + agizdan);
            }
        }

        /// <summary>Sipariş hızı çarpanı; tama çıkınca bir kez bildirir.</summary>
        public static float TalepCarpani
        {
            get
            {
                float v = Taninirlik;
                if (onceki >= 0f && onceki < 1f && v >= 1f && EventManager.I != null && !TestModu.Aktif)
                    EventManager.I.Notify(Dil.L("Kilometre taşı: şehirde artık tanınıyorsun. Siparişler tam hızında geliyor."));
                onceki = v;
                return v;
            }
        }
    }
}
