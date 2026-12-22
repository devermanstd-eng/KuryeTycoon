using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// İflas akışı (u133, Bills Must Be Paid'deki gibi): iflas oyunun sonu değil, döngünün parçası. Ana menüye hiç dönülmez.
    ///  1. İflas özeti (masa ekranı, şehir arkada donar): kaç gün dayandın, ödenen faturalar tek tek, tecrübeye dönüşüm, neden battın.
    ///  2. Ne kalır, ne gider: kalıcı olanlar (tecrübe, rozetler, marka geliştirmeleri, rekorlar) ve sıfırlananlar (kasa, kuryeler...).
    ///  3. Tecrübe panosu (kurulum ekranının üstünde): batma nedenine göre bir öneri.
    ///  4. Yeni şirket: aynı ad, renk ve ayarlarla "Hemen başla" ya da "Adı ve rengi değiştir".
    /// İki iflas yolu da buradan geçer: fatura haczi / elle iflas (Faturalar.IflasEt) ve kasa krizi (EconomyManager: 3 gün eksi kasa).
    /// Eskiden kasa krizi iflası tecrübe vermeden, kaydı silmeden doğrudan ana menüye atıyordu ve oyuncuya "Borçla devam et
    /// (sadece test için)" seçeneği de görünüyordu. Test modunda eski davranış sürer (kayıt silinmez, oyun devam eder).
    /// </summary>
    public static class IflasAkisi
    {
        public class FaturaSatiri
        {
            public string ad;
            public long tutar;
            public bool odendi;
        }

        public class Ozet
        {
            public string sirket, neden;
            public int gun, dongu, odenenSayi, kurye, dukkan, bolge, oncekiEnIyi;
            public long odenen, puan, hedefPuan, toplamPuan, kasa;
            public bool klasik;
            public readonly List<FaturaSatiri> faturalar = new List<FaturaSatiri>();
        }

        /// <summary>Son iflasın özeti: masa ekranı (1–2. adım) ve rozet panosu (3–4. adım) okur. Yeni şirket kurulunca silinir.</summary>
        public static Ozet Son;

        /// <summary>Yeni şirketin "Hemen başla" ile aynı kurulacağı ayarlar (yeniden başlatmada GameUI yeniden kurulur).</summary>
        public static string Ad;
        public static Color Ana, Ikinci;
        public static int ArmaSimge = -1, ArmaDesen, ArmaSekil;
        public static Color ArmaRenk;
        public static Color ArmaZeminRenk, ArmaDesenRenk;   // alfa 0 = otomatik
        public static int Zorluk, Senaryo_, Anlatici_ = 1, Yuva = -1;
        public static bool AyarVar;

        /// <summary>
        /// İflası başlatır. neden: ekranda "Neden battın" satırı; odenemeyen: haczedilen fatura (yoksa null).
        /// Kalıcı tecrübe burada yazılır ve kayıt burada silinir; ekranlar yalnız gösterir.
        /// </summary>
        public static void Baslat(string neden, Fatura odenemeyen = null, bool zorunlu = true)
        {
            var f = Faturalar.I;
            var o = new Ozet
            {
                sirket = CompanyProfile.Name,
                neden = neden,
                gun = GameClock.I != null ? GameClock.I.CompanyDay : 0,
                odenenSayi = f != null ? f.OdenenSayi : 0,
                odenen = f != null ? f.OdenenDongu : 0,
                hedefPuan = BuyukHedefler.Puan,
                kasa = EconomyManager.I != null ? EconomyManager.I.money : 0,
                kurye = CourierManager.I != null ? CourierManager.I.Couriers.Count : 0,
                bolge = CityMap.I != null ? CityMap.I.UnlockLevel : 1,
                oncekiEnIyi = Tecrube.Veri.enIleriFatura,
                klasik = Senaryo.Secili == Senaryo.Tur.Klasik,
            };
            if (CityMap.I != null) foreach (var s in CityMap.I.Shops) if (s.contracted) o.dukkan++;
            if (f != null && Faturalar.Etkin)
                foreach (var x in f.Liste)
                {
                    bool odendi = x.kapandi && x.odenen >= x.tutar;
                    if (odendi || x == odenemeyen || (!x.kapandi && x.verilisGunu <= o.gun))
                        o.faturalar.Add(new FaturaSatiri { ad = x.ad, tutar = x.tutar, odendi = odendi });
                }

            // Tecrübe döngüsü yalnız Klasik oyunda (faturalar orada); diğer türlerde iflas yalnız şirketi kapatır.
            o.puan = o.klasik ? Tecrube.DonguyuKapat(o.odenen, o.hedefPuan, f != null ? f.BorcOdenen : 0, true) : 0;
            o.toplamPuan = Tecrube.Veri.puan;
            o.dongu = Tecrube.Veri.dongu;
            Son = o;

            Ad = CompanyProfile.Name;
            Ana = CompanyProfile.Primary;
            Ikinci = CompanyProfile.Secondary;
            ArmaSimge = CompanyProfile.ArmaSimge;
            ArmaDesen = CompanyProfile.ArmaDesen;
            ArmaSekil = CompanyProfile.ArmaSekil;
            ArmaRenk = CompanyProfile.ArmaRenk;
            ArmaZeminRenk = CompanyProfile.ArmaZeminRenk;
            ArmaDesenRenk = CompanyProfile.ArmaDesenRenk;
            Zorluk = (int)Difficulty.Level;
            Senaryo_ = (int)Senaryo.Secili;
            Anlatici_ = (int)Anlatici.Secili;
            Yuva = SaveSystem.Slot;
            AyarVar = true;

            SaveSystem.DeleteSlot(SaveSystem.Slot);
            if (GameClock.I != null) GameClock.I.Paused = true;

            EventManager.I.Push(new GameEvent(zorunlu ? Dil.L("İflas") : Dil.L("İflas başvurusu"),
                    Dil.F("{0} kapandı. {1} gün dayandın, {2} fatura ödedin ({3}). Kalıcı tecrübe: +{4}.", o.sirket, o.gun, o.odenenSayi, GameData.Ft(o.odenen), o.puan))
                .Gorunum("iflas", o)
                .Add(Dil.L("Yeni şirkete geç"), YeniSirketeGec));
        }

        /// <summary>2. adımın sonu: şehir yeniden kurulur, kurulum ekranı rozet panosuyla açılır (ana menü atlanır).</summary>
        /// <summary>
        /// u154: "Hemen başla" 2. sayfadan (tecrübe puanı yokken pano atlanır): yeniden başlatmadan sonra kurulum ekranı aynı ad, renk
        /// ve ayarlarla yeni şirketi kendisi kurar (UiKurulum). Eskiden oyuncu kurulum ekranında bir kez daha "Şirketi Kur"a basıyordu.
        /// </summary>
        public static bool HemenBasla;

        public static void YeniSirketeGec()
        {
            Tecrube.PanoyuAc = true;
            GameBootstrap.Restart();
        }

        /// <summary>Yeni şirket kurulunca (GameBootstrap.StartGame) akış biter.</summary>
        public static void Bitti()
        {
            Son = null;
            AyarVar = false;
            HemenBasla = false;
        }

        /// <summary>
        /// 3. adımdaki öneri: her iflas nakit yetmezliğinden olduğu için önce parayla ilgili kalıcı geliştirmeler, sonra
        /// puanın yettiği en ucuz rozet. Döndürdüğü: (ad, neden) ya da ad boşsa öneri yok.
        /// </summary>
        public static (string ad, string neden) Oneri()
        {
            var v = Tecrube.Veri;
            var m = Marka.Veri;
            int ser = (int)MarkaPerk.Sermaye;
            if (m.seviye[ser] < Marka.PerkMaks[ser] && v.puan >= Tecrube.PerkBedeli(MarkaPerk.Sermaye))
                return (Marka.PerkAdlari[ser], Dil.L("yeni şirket daha çok parayla başlar; ilk faturalara nefes payı"));
            int st = (int)Rozet.SaglamTemel;
            if (!v.rozet[st] && v.puan >= Tecrube.RozetBedeli[st])
                return (Tecrube.RozetAdlari[st], Tecrube.RozetEtkisi[st]);
            int pz = (int)MarkaPerk.Pazarlik;
            if (m.seviye[pz] < Marka.PerkMaks[pz] && v.puan >= Tecrube.PerkBedeli(MarkaPerk.Pazarlik))
                return (Marka.PerkAdlari[pz], Marka.PerkEtkisi(MarkaPerk.Pazarlik, m.seviye[pz] + 1));
            int dk = (int)Rozet.DakikOdeyici;
            if (!v.rozet[dk] && v.puan >= Tecrube.RozetBedeli[dk])
                return (Tecrube.RozetAdlari[dk], Tecrube.RozetEtkisi[dk]);
            return ("", "");
        }
    }
}
