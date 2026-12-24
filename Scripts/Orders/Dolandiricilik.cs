using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    [System.Serializable]
    public class DolandiricilikSave
    {
        public int politika;
        public bool karaListe;
        public float un;
        public List<Vector2Int> adresler = new List<Vector2Int>();
    }

    /// <summary>
    /// Dolandırıcılık ve iade:
    ///  • Teslimattan sonra bazı müşteriler "gelmedi / eksik geldi" deyip iade ister. Bir kısmı haklı (kurye bir şeyi unuttu;
    ///    dikkatsiz kuryede daha sık), bir kısmı yalan söylüyor; oyuncu hangisi olduğunu bilmez.
    ///  • İade politikası (Siparişler ekranı): Esnek (her iadeyi öde; yalan iade ödendikçe "ün" yayılır, talepler artar),
    ///    Kanıt iste (teslimat fotoğrafı: yalanların %80'i reddedilir, haklıların %25'i de reddedilip 1 yıldız verir),
    ///    Sıkı (iade yok: para kaybı yok ama haklı müşteri 1 yıldız, reddedilen dolandırıcı da bazen kötü yorum bırakır).
    ///  • Şaka siparişi: adreste kimse yok (nakitse para ödenmez, kartlıysa çalıntı kart). Kurye boşuna gider (yol parası yine
    ///    ödenir, morali düşer), dükkâna ödeme ve gelir kaybedilir. Aynı adres tekrar sipariş verebilir; kara liste açıksa
    ///    bilinen şaka adreslerinden sipariş alınmaz.
    /// Durum (politika, kara liste, ün, bilinen adresler) kayda girer; sayaçlar günlük.
    /// </summary>
    public static class Dolandiricilik
    {
        static string[] _PolitikaAdlari_d; static int _PolitikaAdlari_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
        public static string[] PolitikaAdlari => Dil.Kur(ref _PolitikaAdlari_d, ref _PolitikaAdlari_s, () => new string[] { Dil.L("Esnek"), Dil.L("Kanıt iste"), Dil.L("Sıkı") });

        public static int Politika;          // 0 esnek · 1 kanıt iste · 2 sıkı
        public static bool KaraListe;
        static float un;
        /// <summary>u127: dolandırıcılar arasındaki ün (0–1,5; ≥ 0,3 iken günlük özette "platformunu konuşuyor" yazar) ve bilinen şaka adresi sayısı.</summary>
        public static float Un => un;
        public static int BilinenAdres => adresler.Count;                      // 0–1,5: yalan iadeler ödendikçe dolandırıcılar arasında yayılır
        static readonly List<Vector2Int> adresler = new List<Vector2Int>();
        static bool tekrarBekliyor;

        public static int TalepBugun, OdenenBugun, ReddedilenBugun, SahteBugun, EngellenenBugun;
        public static long KayipBugun;

        const int EnFazlaAdres = 20;
        static string Ft(long v) => GameData.Ft(v);

        public static string PolitikaAciklama(int p)
        {
            switch (p)
            {
                case 1: return Dil.L("Kanıt iste: kurye teslimat fotoğrafı çeker. Yalan iadelerin çoğu reddedilir; ama haklı müşterilerin bir kısmı da reddedilip kızar (itibar biraz düşer).");
                case 2: return Dil.L("Sıkı: hiç iade yok. Para kaybetmezsin ve dolandırıcılar azalır; ama haklı müşteriler kızar, itibar düşer.");
                default: return Dil.L("Esnek: her iadeyi ödersin. Müşteriler mutlu; ama yalan iadeler ödendikçe söz yayılır ve talepler artar.");
            }
        }

        public static string BugunOzet()
        {
            if (TalepBugun == 0 && SahteBugun == 0 && EngellenenBugun == 0) return Dil.L("Bugün iade talebi ya da şaka siparişi yok.");
            var p = new List<string>();
            if (TalepBugun > 0) p.Add(Dil.F("{0} iade talebi ({1} ödendi, {2} reddedildi)", TalepBugun, OdenenBugun, ReddedilenBugun));
            if (SahteBugun > 0) p.Add(Dil.F("{0} şaka siparişi", SahteBugun));
            if (EngellenenBugun > 0) p.Add(Dil.F("kara liste {0} siparişi engelledi", EngellenenBugun));
            return Dil.L("Bugün: ") + string.Join(" · ", p) + (KayipBugun > 0 ? Dil.F(" · kayıp {0}", Ft(KayipBugun)) : "") +
                   (un >= 0.3f ? Dil.L(" · dolandırıcılar platformunu konuşuyor (iade talepleri arttı)") : "");
        }

        public static string RaporSatiri() =>
            Dil.F("{0} iade talebi ({1} ödendi), {2} şaka siparişi", TalepBugun, OdenenBugun, SahteBugun) + (KayipBugun > 0 ? Dil.F(", kayıp {0}", Ft(KayipBugun)) : "");

        // ================================================================== durum

        public static void Sifirla()
        {
            Politika = 0; KaraListe = false; un = 0f; adresler.Clear(); tekrarBekliyor = false;
            TalepBugun = OdenenBugun = ReddedilenBugun = SahteBugun = EngellenenBugun = 0; KayipBugun = 0;
        }

        public static DolandiricilikSave Kaydet() => new DolandiricilikSave
        {
            politika = Politika, karaListe = KaraListe, un = un, adresler = new List<Vector2Int>(adresler)
        };

        public static void Yukle(DolandiricilikSave s)
        {
            Sifirla();
            if (s == null) return;
            Politika = Mathf.Clamp(s.politika, 0, 2);
            KaraListe = s.karaListe;
            un = Mathf.Clamp(s.un, 0f, 1.5f);
            if (s.adresler != null) adresler.AddRange(s.adresler);
        }

        /// <summary>Gece yarısı (OrderManager): sayaçlar sıfırlanır, ün söner (sıkı politikada daha hızlı).</summary>
        public static void YeniGun()
        {
            TalepBugun = OdenenBugun = ReddedilenBugun = SahteBugun = EngellenenBugun = 0; KayipBugun = 0;
            un *= Politika == 0 ? 0.98f : Politika == 1 ? 0.93f : 0.85f;
        }

        // ================================================================== şaka siparişi

        /// <summary>Sipariş adresi seçilince: bilinen bir şaka adresi bazen yine sipariş verir.</summary>
        public static Vector2Int AdresSec(Vector2Int tile)
        {
            tekrarBekliyor = false;
            // u127: en çok %8 → %2 (adres başına %1,5 → %0,3). 120 günlük faturalı testte 20 bilinen adres bütün siparişlerin %8'ini
            // veriyordu: teslimatların %7,5'i şaka çıktı (1 384), kuryelerin o kadarı boşa gitti, iade kategorisi 29 450 € oldu.
            if (adresler.Count == 0 || Random.value >= Mathf.Min(0.02f, 0.003f * adresler.Count)) return tile;
            tekrarBekliyor = true;
            return adresler[Random.Range(0, adresler.Count)];
        }

        /// <summary>Kara liste açıksa bilinen şaka adreslerinden sipariş alınmaz.</summary>
        public static bool Engelli(Vector2Int tile)
        {
            if (!KaraListe || !adresler.Contains(tile)) return false;
            tekrarBekliyor = false;
            EngellenenBugun++;
            Telemetry.Add("Kaçan sipariş: kara listedeki adres");
            return true;
        }

        /// <summary>Sipariş oluşunca: şaka siparişi mi (adreste kimse yok).</summary>
        public static void SiparisOlustu(Order o)
        {
            bool tekrar = tekrarBekliyor;
            tekrarBekliyor = false;
            if (o == null || o.eczane || o.dolap) return;
            float p = o.cashPay ? 0.006f : 0.002f;   // çoğu nakit; kartlısı çalıntı kartla
            if (!tekrar && Random.value >= p * (1f + un)) return;
            o.sahte = true;
            o.noContact = false;
            o.addressIssue = AddressIssue.EvdeYok;
        }

        /// <summary>Şaka siparişi kuryede kaldı (OrderManager.CompleteKept): kayıp, kurye morali, adres kaydı.</summary>
        public static void SahteSonuc(Order o, Courier c)
        {
            long kayip = GameData.Round10(o.CompanyIncome + o.basket * 0.5f);   // gelir geri alınır, dükkânla yarı yarıya
            EconomyManager.I.Spend(kayip, Dil.F("Şaka siparişi #{0} ({1})", o.id, (o.cashPay ? Dil.L("nakit ödenmedi") : Dil.L("çalıntı kart"))), ExpenseCategory.Iade);
            SahteBugun++;
            KayipBugun += kayip;
            Telemetry.Add("Şaka siparişi");
            c.morale = Mathf.Max(0f, c.morale - 0.05f);
            c.AddInbox(Dil.F("#{0} şaka siparişiymiş, adreste kimse yoktu. Yol paran yine hesabına yazıldı.", o.id));
            bool bilinen = adresler.Contains(o.customerTile);
            if (!bilinen)
            {
                adresler.Add(o.customerTile);
                if (adresler.Count > EnFazlaAdres) adresler.RemoveAt(0);
            }
            // u171: bilinen adresin tekrarı ya da kara liste açıkken (adres kendiliğinden listeye girer) bildirim sessiz;
            // sayısı ve kaybı gün sonu raporunda. 120 günlük testte 180 şaka bildirimi akışı dolduruyordu.
            bool sessiz = bilinen || KaraListe;
            (sessiz ? (System.Action<string>)EventManager.I.NotifyQuiet : EventManager.I.Notify)(Dil.F("#{0} şaka siparişiymiş: adreste kimse yok ({1}). ", o.id, (o.cashPay ? Dil.L("nakit ödenmedi") : Dil.L("kart çalıntı çıktı"))) +
                                  Dil.F("Kayıp {0}, {1} boşuna gitti. ", Ft(kayip), c.ShortName) +
                                  (KaraListe ? Dil.L("Adres kara listeye alındı.") : Dil.L("Siparişler > Kurallar > Kara liste açılırsa bu adres tekrar sipariş veremez.")));
        }

        // ================================================================== iade talebi

        /// <summary>Her teslimattan sonra (EventManager.RollDeliveryIncident): iade talebi gelir mi, politika ne der.</summary>
        public static void Teslimat(Order o, Courier c)
        {
            if (o == null || c == null || o.keptByCourier || o.sahte || o.dolap) return;
            // Soğuk gelen sıcak yemek: müşteri bazen haklı olarak iade ister (SicakYemek.cs)
            if (o.deliveredCold && Random.value < SogukIadeIhtimali) { Talep(o, false, Dil.L("soğuk geldi")); return; }
            float yalanP = 0.010f * (1f + un);
            float hakliP = 0.004f * (1f + (1f - c.care));
            float r = Random.value;
            bool yalan;
            if (r < yalanP) yalan = true;
            else if (r < yalanP + hakliP) yalan = false;
            else return;
            Talep(o, yalan, yalan ? Dil.L("gelmedi") : Dil.L("eksik geldi"));
        }

        public const float SogukIadeIhtimali = 0.15f;

        static void Talep(Order o, bool yalan, string sebep)
        {
            TalepBugun++;
            long tutar = GameData.Round10(Mathf.Max(400f, o.basket * 0.3f));
            bool ode;
            switch (Politika)
            {
                case 1: ode = yalan ? Random.value < 0.2f : Random.value < 0.75f; break;
                case 2: ode = false; break;
                default: ode = true; break;
            }

            if (ode)
            {
                OdenenBugun++;
                KayipBugun += tutar;
                EconomyManager.I.Spend(tutar, Dil.F("İade #{0} (müşteri: \"{1}\")", o.id, sebep), ExpenseCategory.Iade);
                if (yalan) un = Mathf.Min(1.5f, un + (Politika == 0 ? 0.06f : 0.03f));
                Telemetry.Add(yalan ? "İade: yalan talep ödendi" : "İade: haklı talep ödendi");
                EventManager.I.NotifyQuiet(Dil.F("#{0} müşterisi iade istedi (\"{1}\"), {2} ödendi ({3} politika).", o.id, sebep, Ft(tutar), PolitikaAdlari[Politika]));
            }
            else
            {
                ReddedilenBugun++;
                Itibar.Iptal(yalan ? (Politika == 2 ? 0.5f : 0.3f) : 1f);   // haklı müşteri 1 yıldız; dolandırıcı bazen kötü yorum
                Telemetry.Add(yalan ? "İade: yalan talep reddedildi" : "İade: haklı talep reddedildi");
                EventManager.I.NotifyQuiet(Dil.F("#{0} müşterisinin iade talebi (\"{1}\") reddedildi ({2} politika)", o.id, sebep, PolitikaAdlari[Politika]) +
                                           (yalan ? "." : Dil.L("; müşteri haklıydı ve kızdı (itibar düştü).")));
            }
        }
    }
}
