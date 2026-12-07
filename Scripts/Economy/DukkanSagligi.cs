using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Dükkânın batması: anlaşmalı dükkânlar da birer işletme; görünmeyen bir "kasa"ları (Shop.kasa, 0–100) var.
    ///  • Her gece kasa bir hedefe yaklaşır (günde farkın %8'i): senin üzerinden aldığı sipariş (son günlerin ortalaması,
    ///    sözleşmeli dükkânların ortalamasına göre), memnuniyet, münhasırlık (+8), rakiple paylaşım (−10), destek (+20).
    ///    Sözleşmenin ilk 14 günü değişmez. Az sipariş alan, hizmetinden memnun olmayan, rakiple bölüşen dükkân zayıflar.
    ///  • Durum: Sağlam (35+) · Zorlanıyor (18–35) · Batmak üzere (18 altı). 18'in altına inince oyuncuya karar kartı:
    ///    30 gün komisyonu %5 indir / reklamını yap / bir şey yapma.
    ///  • 8'in altında her gece %25 ihtimalle kapanır: sözleşme biter, sipariş gelmez, haritada "Kapandı"; 20 gün sonra
    ///    yerine yeni işletme açılır (memnuniyet ve kasa sıfırdan, sadakat ve seviye yok) ve yeniden sözleşme yapılabilir.
    /// Alanlar ShopSave'e girer.
    /// </summary>
    public static class DukkanSagligi
    {
        public const int KapaliGun = 20;
        const int IlkGunler = 14;
        const float Zorlaniyor = 35f, BatmakUzere = 18f, Kapanis = 8f;

        static string Ft(long v) => GameData.Ft(v);

        static bool Uygun(Shop s) => s.contracted && !s.own && !s.kargo && !s.isletme && !s.mutfak && CityMap.I.IsUnlocked(s.tile);

        public static bool Kapali(Shop s) => s != null && s.kapanisGunu >= 0 && GameClock.I != null && GameClock.I.Day < s.kapanisGunu + KapaliGun;

        public static string Durum(Shop s) => s.kasa >= Zorlaniyor ? Dil.L("Sağlam") : s.kasa >= BatmakUzere ? Dil.L("Zorlanıyor") : Dil.L("Batmak üzere");

        public static bool Zayif(Shop s) => s != null && s.contracted && s.kasa < Zorlaniyor;

        /// <summary>Gece (RivalCompany günlük işlerinin sonunda).</summary>
        public static void Gunluk()
        {
            var map = CityMap.I;
            var clock = GameClock.I;
            if (map == null || clock == null) return;
            int day = clock.Day;

            foreach (var s in map.Shops)
            {
                // Kapanan dükkânın yerine yeni işletme
                if (s.kapanisGunu >= 0 && day >= s.kapanisGunu + KapaliGun)
                {
                    s.kapanisGunu = -1;
                    s.kasa = 60f;
                    s.satisfaction = 60f;
                    s.sadakat = 0f;
                    s.seviye = 0;
                    s.batmaUyarildi = false;
                    s.gunlukOrt = -1f;
                    EventManager.I.Notify(Dil.F("{0} yeni sahibiyle yeniden açıldı. İşletme > Dükkanlar'dan sözleşme yapabilirsin.", s.Name));
                }
                // Destek (komisyon indirimi) süresi doldu
                if (s.destekBitis >= 0 && day >= s.destekBitis)
                {
                    s.commissionBonus += s.destekKomisyon;
                    s.destekKomisyon = 0f;
                    s.destekBitis = -1;
                }
            }

            // Dünkü sipariş (ay sayacının farkı) ve son günlerin ortalaması
            float toplam = 0f;
            int n = 0;
            foreach (var s in map.Shops)
            {
                if (!Uygun(s)) { s.kasaSonAy = -1; continue; }
                int dun = s.kasaSonAy < 0 ? -1 : (s.monthOrders >= s.kasaSonAy ? s.monthOrders - s.kasaSonAy : s.monthOrders);
                s.kasaSonAy = s.monthOrders;
                if (dun < 0) continue;
                s.gunlukOrt = s.gunlukOrt < 0f ? dun : s.gunlukOrt * 0.8f + dun * 0.2f;
                toplam += s.gunlukOrt;
                n++;
            }
            if (n == 0) return;
            float ort = toplam / n;

            foreach (var s in map.Shops)
            {
                if (!Uygun(s) || s.gunlukOrt < 0f || day - s.contractStartDay < IlkGunler) continue;
                float pay = Mathf.Clamp01(s.gunlukOrt / Mathf.Max(1.5f, ort * 0.8f));
                float hedef = 25f + 55f * pay + (s.satisfaction - 50f) * 0.3f
                            + (s.exclusive ? 8f : 0f) - (s.rivalContracted ? 10f : 0f) + (s.destekBitis >= 0 ? 20f : 0f);
                s.kasa = Mathf.Clamp(s.kasa + (hedef - s.kasa) * 0.08f, 0f, 100f);

                if (s.kasa < BatmakUzere && !s.batmaUyarildi) { s.batmaUyarildi = true; Uyar(s); }
                else if (s.kasa >= 40f) s.batmaUyarildi = false;

                if (s.kasa < Kapanis && Random.value < 0.25f) Kapat(s);
            }
        }

        static void Uyar(Shop s)
        {
            var dukkan = s;
            long reklam = GameData.Round10(Mathf.Max(60000f, CrisisManager.AvgDailyIncome() * 1f));
            string neden = Dil.F("senin üzerinden günde ~{0:0.#} sipariş alıyor", s.gunlukOrt) +
                           (s.rivalContracted ? Dil.L(", siparişlerini rakiple de paylaşıyor") : "") +
                           (s.satisfaction < 45f ? Dil.L(", hizmetinden de memnun değil") : "");
            var ev = new GameEvent(Dil.F("{0} zor durumda", s.Name),
                    Dil.F("{0}'ın sahibi aradı: {1}. Kirayı ödeyemiyor; böyle giderse kapanacak. ", s.Name, neden) +
                    Dil.L("Kapanırsa sözleşmen biter ve bu dükkândan sipariş gelmez."));
            if (s.destekBitis < 0)
                ev.Add(Dil.L("Komisyonu 30 gün %5 indir (gelirin azalır, dükkân toparlanır)"), () =>
                {
                    dukkan.destekKomisyon = 0.05f;
                    dukkan.commissionBonus -= 0.05f;
                    dukkan.destekBitis = GameClock.I.Day + 30;
                    dukkan.kasa = Mathf.Min(100f, dukkan.kasa + 5f);
                    dukkan.satisfaction = Mathf.Min(100f, dukkan.satisfaction + 5f);
                });
            ev.Add(Dil.F("Reklamını yap (−{0}; dükkâna daha çok müşteri gelir)", Ft(reklam)), () =>
            {
                if (!EconomyManager.I.TrySpend(reklam, Dil.F("Dükkân reklamı: {0}", dukkan.Name), ExpenseCategory.Reklam))
                {
                    EventManager.I.Notify(Dil.F("Kasa reklam için yetmedi; {0} kendi başının çaresine bakacak.", dukkan.Name));
                    return;
                }
                dukkan.kasa = Mathf.Min(100f, dukkan.kasa + 30f);
                dukkan.satisfaction = Mathf.Min(100f, dukkan.satisfaction + 5f);
            });
            ev.Add(Dil.L("Bir şey yapma (kapanabilir)"), null);
            EventManager.I.Push(ev);
            Telemetry.Add("Dükkân zor durumda");
        }

        static void Kapat(Shop s)
        {
            if (s.destekBitis >= 0) { s.commissionBonus += s.destekKomisyon; s.destekKomisyon = 0f; s.destekBitis = -1; }
            s.contracted = false;
            s.exclusive = false;
            s.oncelikli = false;
            s.rivalMask = 0;
            s.kapanisGunu = GameClock.I.Day;
            s.resignBlockedUntil = GameClock.I.Day + KapaliGun;
            s.batmaUyarildi = false;
            s.kasaSonAy = -1;
            CityMap.I.RefreshColors();
            Telemetry.Add("Dükkân battı");
            EventManager.I.Push(new GameEvent(Dil.F("{0} kapandı", s.Name),
                Dil.F("{0} battı ve kepenk indirdi. Sözleşmen sona erdi; bu dükkândan artık sipariş gelmeyecek. ", s.Name) +
                Dil.F("Yaklaşık {0} gün sonra ({1}) yerine yeni bir işletme açılabilir. ", KapaliGun, GameClock.I.DateOf(s.resignBlockedUntil)) +
                Dil.L("Dükkânlara iyi hizmet ver: az sipariş, gecikme ve rakiple paylaşım onları zayıflatır.")));
        }
    }
}
