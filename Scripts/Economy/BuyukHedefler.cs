using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// u126: büyük hedefler ve oyunun "kazandın" anı (Klasik oyun, fatura döngüsü). Her hedef bir kez, ulaşıldığı gün tecrübe
    /// puanı verir (döngü kapanınca kalıcı olur: iflas ya da satış). Zafer: bütün hedefler tamamlanınca ya da şirket 365. günü
    /// batmadan görünce (hangisi önce gelirse) "Kazandın!" kartı; oyun sürer, istenirse satışla döngü kapatılır.
    ///  • Kuruluş borcu: 6 haftalık fatura (vergi dairesi dahil) ödendi.
    ///  • Büyük Denetim (u184): borçtan 14 gün sonra gelen, son haftanın kazancına göre büyük fatura ödendi.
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

        static List<Hedef> _Liste_d; static int _Liste_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
        public static List<Hedef> Liste => Dil.Kur(ref _Liste_d, ref _Liste_s, () => new List<Hedef>
        {
            new Hedef { id = "borc", ad = Dil.L("Kuruluş borcu"), aciklama = Dil.L("Altı haftalık kuruluş faturasını (vergi dairesi dahil) öde."), puan = 150,
                        tamam = () => Faturalar.I != null && Faturalar.I.Ozgur,
                        ilerleme = () => Faturalar.I != null ? Dil.F("{0} / {1} fatura", Faturalar.I.BorcOdenen, Faturalar.SonFatura) : "" },
            new Hedef { id = "denetim", ad = Dil.L("Büyük Denetim"), aciklama = Dil.F("Kuruluş borcundan {0} gün sonra gelen Büyük Denetim'i öde.", Faturalar.DenetimSonra), puan = 300,
                        tamam = () => Faturalar.I != null && Faturalar.I.DenetimGecti,
                        ilerleme = () => DenetimIlerleme() },
            new Hedef { id = "pazar", ad = Dil.L("Şehrin lideri"), aciklama = Dil.L("Bir haftayı %70 pazar payıyla kapat (geçen haftanın teslimatları)."), puan = 400,
                        tamam = () => Rv != null && Rv.myDeliveriesLastWeek > 0 && Rv.MarketShare >= 0.70f,
                        ilerleme = () => Rv != null ? Dil.F("geçen hafta %{0:0}", Rv.MarketShare * 100f) : "" },
            new Hedef { id = "bolge", ad = Dil.L("Bütün şehir"), aciklama = Dil.L("Şehrin beş bölgesinin hepsini aç."), puan = 250,
                        tamam = () => CityMap.I != null && CityMap.I.UnlockLevel >= CityMap.I.MaxLevel,
                        ilerleme = () => CityMap.I != null ? Dil.F("{0} / {1} bölge", CityMap.I.UnlockLevel, CityMap.I.MaxLevel) : "" },
            new Hedef { id = "rakip", ad = Dil.L("Rakip satın al"), aciklama = Dil.L("Bir rakip platformu satın al (60. günden sonra teklif gelir)."), puan = 300,
                        tamam = () => Rv != null && Rv.Rakipler.Count > 0 && Rv.AktifRakip < Rv.Rakipler.Count,
                        ilerleme = () => Rv != null ? Dil.F("{0} / {1} satın alındı", Rv.Rakipler.Count - Rv.AktifRakip, Rv.Rakipler.Count) : "" },
            new Hedef { id = "filo", ad = Dil.L("Büyük filo"), aciklama = Dil.L("60 kuryelik bir ekibe ulaş."), puan = 200,
                        tamam = () => CourierManager.I != null && CourierManager.I.Couriers.Count >= 60,
                        ilerleme = () => CourierManager.I != null ? Dil.F("{0} / 60 kurye", CourierManager.I.Couriers.Count) : "" },
        });

        /// <summary>u184: Büyük Denetim hedefinin durum yazısı.</summary>
        static string DenetimIlerleme()
        {
            var f = Faturalar.I;
            if (f == null) return "";
            if (!f.Ozgur) return Dil.L("kuruluş borcundan sonra");
            if (f.DenetimGunu > 0) return Dil.F("{0} gün sonra gelir", Mathf.Max(0, f.DenetimGunu - (GameClock.I != null ? GameClock.I.CompanyDay : 0)));
            foreach (var x in f.Liste)
                if (x.tur == 3 && !x.kapandi) return Dil.F("açık: {0} · son gün {1} gün sonra", GameData.Ft(x.Kalan), f.KalanGun(x));
            return "";
        }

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
                    EventManager.I.Push(new GameEvent(Dil.F("Büyük hedef: {0}", h.ad), Dil.F("{0}\n\nTamamlandı: +{1} tecrübe puanı ", h.aciklama, h.puan) +
                                                      Dil.F("(döngü kapanınca kalıcı). Büyük hedefler: {0} / {1}.", TamamSayisi, Liste.Count))
                        .Ozet(Dil.L("Tecrübe"), $"+{h.puan}", 1).Add(Dil.L("Harika"), null));
                else if (EventManager.I != null) EventManager.I.Notify(Dil.F("Büyük hedef: {0} tamamlandı (+{1} tecrübe puanı).", h.ad, h.puan));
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
                EventManager.I.Push(new GameEvent(Dil.L("Kazandın!"),
                    (hepsi ? Dil.F("Bütün büyük hedefler tamam: {0}. ", Ozet) : Dil.F("{0} gün oldu ve {1} hâlâ ayakta. ", ZaferGunu, CompanyProfile.Name)) +
                    Dil.F("Cebinde birkaç euroyla başladığın şirket {0}. günde şehrin sayılı kurye platformlarından biri.\n\n", gun) +
                    Dil.F("Bu döngüde faturalara {0} ödedin; büyük hedefler {1} / {2}. ", (f != null ? GameData.Ft(f.OdenenDongu) : "—"), TamamSayisi, Liste.Count) +
                    Dil.F("Zafer ödülü: +{0} tecrübe puanı.\n\nOyun sürüyor: istediğin kadar büyüt. İstersen şirketi satıp (Şirket > Marka) ", ek) +
                    Dil.F("{0} tecrübe puanını kalıcı yapabilir, yeni bir şirketle baştan başlayabilirsin.", (f != null ? f.BekleyenTecrube : Puan)))
                    .Ozet(Dil.L("Gün"), gun.ToString(), 0).Ozet(Dil.L("Hedefler"), $"{TamamSayisi} / {Liste.Count}", 1).Ozet(Dil.L("Tecrübe"), $"+{ek}", 1)
                    .Add(Dil.L("Devam et"), null));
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
