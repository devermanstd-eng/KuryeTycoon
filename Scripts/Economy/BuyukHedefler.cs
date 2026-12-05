using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// u126: büyük hedefler ve oyunun "kazandın" anı (Klasik oyun, fatura döngüsü). Her hedef bir kez, ulaşıldığı gün tecrübe
    /// puanı verir (döngü kapanınca kalıcı olur: iflas ya da satış). Zafer: bütün hedefler tamamlanınca ya da şirket 365. günü
    /// batmadan görünce (hangisi önce gelirse) "Kazandın!" kartı; oyun sürer, istenirse satışla döngü kapatılır.
    ///  • Kuruluş borcu: 6 haftalık fatura (vergi dairesi dahil) ödendi.
    ///  • Şehrin lideri: geçen haftanın teslimatlarına göre pazar payı %70 (rakipler %55'ten sonra sertleşir; satın alma yardım eder).
    ///  • Bütün şehir: 5 bölgenin hepsi açık.
    ///  • Rakip satın al: en az bir rakip platform satın alındı (60. günden sonra teklif gelir).
    ///  • Büyük filo: 60 kurye.
    /// Durum Faturalar kaydında (FaturaSave.hedefler / hedefTarih / hedefPuan / zafer).
    /// </summary>
    public static class BuyukHedefler
    {
        public const int ZaferGunu = 365;

        public class Hedef
        {
            public string id, ad, aciklama;
            public long puan;
            public System.Func<bool> tamam;
            public System.Func<string> ilerleme;
        }

        static RivalCompany Rv => RivalCompany.I;

        public static readonly List<Hedef> Liste = new List<Hedef>
        {
            new Hedef { id = "borc", ad = "Kuruluş borcu", aciklama = "Altı haftalık kuruluş faturasını (vergi dairesi dahil) öde.", puan = 150,
                        tamam = () => Faturalar.I != null && Faturalar.I.Ozgur,
                        ilerleme = () => Faturalar.I != null ? $"{Faturalar.I.BorcOdenen} / {Faturalar.SonFatura} fatura" : "" },
            new Hedef { id = "pazar", ad = "Şehrin lideri", aciklama = "Bir haftayı %70 pazar payıyla kapat (geçen haftanın teslimatları).", puan = 400,
                        tamam = () => Rv != null && Rv.myDeliveriesLastWeek > 0 && Rv.MarketShare >= 0.70f,
                        ilerleme = () => Rv != null ? $"geçen hafta %{Rv.MarketShare * 100f:0}" : "" },
            new Hedef { id = "bolge", ad = "Bütün şehir", aciklama = "Şehrin beş bölgesinin hepsini aç.", puan = 250,
                        tamam = () => CityMap.I != null && CityMap.I.UnlockLevel >= CityMap.I.MaxLevel,
                        ilerleme = () => CityMap.I != null ? $"{CityMap.I.UnlockLevel} / {CityMap.I.MaxLevel} bölge" : "" },
            new Hedef { id = "rakip", ad = "Rakip satın al", aciklama = "Bir rakip platformu satın al (60. günden sonra teklif gelir).", puan = 300,
                        tamam = () => Rv != null && Rv.Rakipler.Count > 0 && Rv.AktifRakip < Rv.Rakipler.Count,
                        ilerleme = () => Rv != null ? $"{Rv.Rakipler.Count - Rv.AktifRakip} / {Rv.Rakipler.Count} satın alındı" : "" },
            new Hedef { id = "filo", ad = "Büyük filo", aciklama = "60 kuryelik bir ekibe ulaş.", puan = 200,
                        tamam = () => CourierManager.I != null && CourierManager.I.Couriers.Count >= 60,
                        ilerleme = () => CourierManager.I != null ? $"{CourierManager.I.Couriers.Count} / 60 kurye" : "" },
        };

        static readonly List<string> tamamlanan = new List<string>();
        static readonly List<string> tarih = new List<string>();
        public static long Puan { get; private set; }
        public static bool Zafer { get; private set; }

        public static bool Tamam(string id) => tamamlanan.Contains(id);
        public static string TarihOf(string id) { int i = tamamlanan.IndexOf(id); return i >= 0 && i < tarih.Count ? tarih[i] : ""; }
        public static int TamamSayisi => tamamlanan.Count;

        public static string Ozet
        {
            get
            {
                var l = new List<string>();
                foreach (var h in Liste) l.Add(h.ad);
                return string.Join(", ", l);
            }
        }

        /// <summary>Her gece (Faturalar.YeniGun) ve borç bitince: yeni tamamlanan hedefler ve zafer.</summary>
        public static void Kontrol()
        {
            if (!Faturalar.Etkin) return;
            foreach (var h in Liste)
            {
                if (Tamam(h.id) || h.tamam == null || !h.tamam()) continue;
                tamamlanan.Add(h.id);
                tarih.Add(GameClock.I != null ? GameClock.I.DateText : "");
                Puan += h.puan;
                if (EventManager.I != null && h.id != "borc")   // borç bitince kendi kartı çıkıyor
                    EventManager.I.Push(new GameEvent($"Büyük hedef: {h.ad}", $"{h.aciklama}\n\nTamamlandı: +{h.puan} tecrübe puanı " +
                                                      $"(döngü kapanınca kalıcı). Büyük hedefler: {TamamSayisi} / {Liste.Count}.")
                        .Ozet("Tecrübe", $"+{h.puan}", 1).Add("Harika", null));
                else if (EventManager.I != null) EventManager.I.Notify($"Büyük hedef: {h.ad} tamamlandı (+{h.puan} tecrübe puanı).");
            }
            int gun = GameClock.I != null ? GameClock.I.CompanyDay : 0;
            if (!Zafer && (TamamSayisi >= Liste.Count || gun >= ZaferGunu))
            {
                Zafer = true;
                bool hepsi = TamamSayisi >= Liste.Count;
                var f = Faturalar.I;
                long ek = hepsi ? 500 : 250;
                Puan += ek;
                if (!TestModu.Aktif) { Tecrube.Veri.zafer++; Tecrube.Kaydet(); }
                EventManager.I.Push(new GameEvent("Kazandın!",
                    (hepsi ? $"Bütün büyük hedefler tamam: {Ozet}. " : $"{ZaferGunu} gün oldu ve {CompanyProfile.Name} hâlâ ayakta. ") +
                    $"Cebinde birkaç euroyla başladığın şirket {gun}. günde şehrin sayılı kurye platformlarından biri.\n\n" +
                    $"Bu döngüde faturalara {(f != null ? GameData.Ft(f.OdenenDongu) : "—")} ödedin; büyük hedefler {TamamSayisi} / {Liste.Count}. " +
                    $"Zafer ödülü: +{ek} tecrübe puanı.\n\nOyun sürüyor: istediğin kadar büyüt. İstersen şirketi satıp (Şirket > Marka) " +
                    $"{(f != null ? f.BekleyenTecrube : Puan)} tecrübe puanını kalıcı yapabilir, yeni bir şirketle baştan başlayabilirsin.")
                    .Ozet("Gün", gun.ToString(), 0).Ozet("Hedefler", $"{TamamSayisi} / {Liste.Count}", 1).Ozet("Tecrübe", $"+{ek}", 1)
                    .Add("Devam et", null));
            }
        }

        /// <summary>Alan yeniden yüklenmeden (Enter Play Mode ayarı) eski oyunun hedefleri kalmasın.</summary>
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi() => Yukle(null, null, 0, false);

        public static List<string> KayitAd() => new List<string>(tamamlanan);
        public static List<string> KayitTarih() => new List<string>(tarih);

        public static void Yukle(List<string> ad, List<string> tr, long puan, bool zafer)
        {
            tamamlanan.Clear(); tarih.Clear();
            if (ad != null) tamamlanan.AddRange(ad);
            if (tr != null) tarih.AddRange(tr);
            while (tarih.Count < tamamlanan.Count) tarih.Add("");
            Puan = puan;
            Zafer = zafer;
        }
    }
}
