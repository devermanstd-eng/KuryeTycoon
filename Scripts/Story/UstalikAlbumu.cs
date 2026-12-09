using System;
using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>Albümün bir döngüdeki izleri (FaturaSave.album): kartların koşulları döngü boyu ve gün boyu sayılır.</summary>
    [Serializable]
    public class AlbumDongu
    {
        // döngü boyu
        public bool tahsilatciYedi, hacizOldu, tefeciKullandi, erkenBozuldu, kasaEksi;
        // gün boyu (yeni günde sıfırlanır)
        public int gunTeslim, gunIptal, gunSoguk, gunSicak, gunEnCokKurye;
        public bool gunFirtina;
        // saat pencereleri (akşam 18–21, gece 22–03); pencere: başladığı şirket günü
        public int aksamPencere = -1, aksamTeslim, aksamIptal;
        public int gecePencere = -1, geceTeslim, geceGec;
    }

    /// <summary>
    /// u184: Ustalık albümü (Bills Must Be Paid'deki madeni para koleksiyonunun karşılığı, ama zor başarılarla). Kartlar oynadıkça
    /// kendiliğinden gelmez: her biri tek döngüde yapılması zor bir iş ister. Açılan kart kalıcıdır (iflasta ve satışta silinmez:
    /// TecrubeVeri.album, yuvanın tecrübe dosyası) ve küçük bir kalıcı bonus verir; bir sayfa tamamlanınca sayfa bonusu da gelir.
    /// Bonuslar küçüktür (her türde toplam en çok ~%7). Yalnız Klasik oyunda, otomatik testte kapalı (denge testleri değişmez).
    /// İzler Faturalar kaydında (FaturaSave.album); kancalar: MapFx (teslim, iptal), Faturalar (tahsilatçı, haciz, tefeci, ödeme,
    /// borç bitti, denetim), Faturalar.YeniGun (gün sonu).
    /// </summary>
    public static class UstalikAlbumu
    {
        public class Kart
        {
            public string id, ad, kosul, bonusYazi;
            public int sayfa;
            public BonusTip tip;
            public float miktar;           // 0: tip bonusu yok (özel bonus: koddaki kancası)
            public Func<float> ilerleme;   // gösterilebilen ilerleme (yoksa null)
        }

        public class Sayfa
        {
            public string ad, bonusYazi;
            public BonusTip tip;
            public float miktar;
        }

        static AlbumDongu d = new AlbumDongu();
        public static AlbumDongu Iz => d;

        /// <summary>Albüm bu oyunda işliyor mu: Klasik oyun, otomatik test dışında.</summary>
        public static bool Etkin => Tecrube.Etkin && !TestModu.Aktif;

        static List<string> Acik
        {
            get
            {
                var v = Tecrube.Veri;
                if (v.album == null) v.album = new List<string>();
                return v.album;
            }
        }

        public static bool Var(string id) => Etkin && Acik.Contains(id);
        public static bool AcikMi(string id) => Acik.Contains(id);   // arayüz: testte de albüm görünsün
        public static int AcikSayisi { get { int n = 0; foreach (var k in Kartlar) if (AcikMi(k.id)) n++; return n; } }

        static string[] _Sayfalar_d; static int _Sayfalar_s;
        static string[] SayfaAdlari => Dil.Kur(ref _Sayfalar_d, ref _Sayfalar_s, () => new[] { Dil.L("Faturalar"), Dil.L("Operasyon"), Dil.L("Cesaret") });

        static List<Sayfa> _SayfaListe_d; static int _SayfaListe_s;
        public static List<Sayfa> Sayfalar => Dil.Kur(ref _SayfaListe_d, ref _SayfaListe_s, () => new List<Sayfa>
        {
            new Sayfa { ad = SayfaAdlari[0], tip = BonusTip.Komisyon, miktar = 0.03f, bonusYazi = Dil.L("komisyon +%3") },
            new Sayfa { ad = SayfaAdlari[1], tip = BonusTip.Siparis, miktar = 0.03f, bonusYazi = Dil.L("sipariş +%3") },
            new Sayfa { ad = SayfaAdlari[2], tip = BonusTip.Hiz, miktar = 0.03f, bonusYazi = Dil.L("kurye hızı +%3") },
        });

        public const long ZirveKasa = 50000L * 400L;   // 50 000 €

        static List<Kart> _Kartlar_d; static int _Kartlar_s;
        public static List<Kart> Kartlar => Dil.Kur(ref _Kartlar_d, ref _Kartlar_s, () => new List<Kart>
        {
            // Faturalar
            new Kart { id = "tahsilatcisiz", sayfa = 0, ad = Dil.L("Tahsilatçısız"),
                       kosul = Dil.L("Kuruluş borcunu hiç tahsilatçı kesintisi ve haciz olmadan bitir."),
                       bonusYazi = Dil.L("haciz cezası −%25") },
            new Kart { id = "tefecisiz", sayfa = 0, ad = Dil.L("Tefecisiz özgürlük"),
                       kosul = Dil.L("Kuruluş borcunu tefeciden hiç borç almadan bitir."),
                       bonusYazi = Dil.L("tefeci faizi −%20") },
            new Kart { id = "erkenci", sayfa = 0, ad = Dil.L("Erkenci"),
                       kosul = Dil.L("Altı kuruluş faturasının hepsini son gününden en az 2 gün önce öde."),
                       bonusYazi = Dil.L("kuruluş faturalarına +1 gün süre") },
            new Kart { id = "denetim", sayfa = 0, ad = Dil.L("Temiz denetim"),
                       kosul = Dil.L("Büyük Denetim'i son gününden önce, tahsilatçısız öde."),
                       tip = BonusTip.Komisyon, miktar = 0.02f, bonusYazi = Dil.L("komisyon +%2") },
            // Operasyon
            new Kart { id = "firtina", sayfa = 1, ad = Dil.L("Fırtınada kusursuz"),
                       kosul = Dil.L("Fırtınalı bir günü en az 80 teslimatla ve hiç iptal olmadan bitir."),
                       tip = BonusTip.Hiz, miktar = 0.03f, bonusYazi = Dil.L("kurye hızı +%3") },
            new Kart { id = "azkisi", sayfa = 1, ad = Dil.L("Az kişiyle çok iş"),
                       kosul = Dil.L("En çok 8 kuryeyle (robotlar dahil) bir günde 150 teslimat yap."),
                       tip = BonusTip.Moral, miktar = 0.03f, bonusYazi = Dil.L("moral +3") },
            new Kart { id = "sicak", sayfa = 1, ad = Dil.L("Sıcak sıcak"),
                       kosul = Dil.L("En az 100 teslimatlı bir günde (en az 20'si sıcak yemek) hiç soğuk yemek gitmesin."),
                       tip = BonusTip.Siparis, miktar = 0.02f, bonusYazi = Dil.L("sipariş +%2") },
            new Kart { id = "aksam", sayfa = 1, ad = Dil.L("Akşam yoğunluğu"),
                       kosul = Dil.L("Bir akşam 18.00–21.00 arasında 60 teslimat yap, o saatlerde hiç sipariş kaçmasın."),
                       tip = BonusTip.Komisyon, miktar = 0.02f, bonusYazi = Dil.L("komisyon +%2"),
                       ilerleme = () => d.aksamIptal > 0 ? 0f : Mathf.Clamp01(d.aksamTeslim / 60f) },
            // Cesaret
            new Kart { id = "dipten", sayfa = 2, ad = Dil.L("Dipten zirveye"),
                       kosul = Dil.L("Kasa eksiye düşsün, aynı döngüde 50 000 €'ya çıksın."),
                       bonusYazi = Dil.L("iflasta tecrübe +%10") },
            new Kart { id = "gece", sayfa = 2, ad = Dil.L("Gece kuşu"),
                       kosul = Dil.L("Bir gece 22.00–03.00 arasında 40 teslimat yap, hiçbiri geç kalmasın."),
                       tip = BonusTip.SenYokken, miktar = 1f, bonusYazi = Dil.L("sen yokken +1 saat"),
                       ilerleme = () => d.geceGec > 0 ? 0f : Mathf.Clamp01(d.geceTeslim / 40f) },
            new Kart { id = "rakip", sayfa = 2, ad = Dil.L("Rakibi ez"),
                       kosul = Dil.L("Bir haftayı %80 pazar payıyla kapat."),
                       tip = BonusTip.Basvuru, miktar = 0.10f, bonusYazi = Dil.L("kurye başvurusu +%10"),
                       ilerleme = () => RivalCompany.I != null && RivalCompany.I.myDeliveriesLastWeek > 0 ? Mathf.Clamp01(RivalCompany.I.MarketShare / 0.80f) : 0f },
        });

        public static Kart Bul(string id) { foreach (var k in Kartlar) if (k.id == id) return k; return null; }

        public static bool SayfaTamam(int s)
        {
            bool var_ = false;
            foreach (var k in Kartlar) { if (k.sayfa != s) continue; var_ = true; if (!AcikMi(k.id)) return false; }
            return var_;
        }

        /// <summary>Albüm bonusu (GelisimAgaci.Bonus'a eklenir): açılan kartların ve tamamlanan sayfaların tip bonusları.</summary>
        public static float Bonus(BonusTip t)
        {
            if (!Etkin) return 0f;
            float s = 0f;
            foreach (var k in Kartlar) if (k.miktar > 0f && k.tip == t && AcikMi(k.id)) s += k.miktar;
            for (int i = 0; i < Sayfalar.Count; i++) if (Sayfalar[i].tip == t && SayfaTamam(i)) s += Sayfalar[i].miktar;
            return s;
        }

        // ------------------------------------------------------------------ açma

        public static void Ac(string id)
        {
            if (!Etkin || AcikMi(id)) return;
            var k = Bul(id);
            if (k == null) return;
            Acik.Add(id);
            Tecrube.Kaydet();
            OyunHissi.Kutla(Dil.F("Albüm kartı: {0}", k.ad), Dil.F("Kalıcı bonus: {0}.", k.bonusYazi), "bil_kupa");
            string ek = "";
            if (SayfaTamam(k.sayfa)) ek = " " + Dil.F("{0} sayfası tamam: {1}.", Sayfalar[k.sayfa].ad, Sayfalar[k.sayfa].bonusYazi);
            if (EventManager.I != null) EventManager.I.Notify(Dil.F("Ustalık albümü ödülü: {0} kartı (kalıcı: {1}).", k.ad, k.bonusYazi) + ek);
            Telemetry.Line($"ALBÜM kart açıldı: {id}");
        }

        // ------------------------------------------------------------------ döngü

        /// <summary>Yeni döngü (yeni şirket) ya da eski kayıt: izler sıfırlanır.</summary>
        public static void Sifirla() { d = new AlbumDongu(); }

        public static AlbumDongu Kaydet() => JsonUtility.FromJson<AlbumDongu>(JsonUtility.ToJson(d));

        public static void Yukle(AlbumDongu s) { d = s ?? new AlbumDongu(); }

        // ------------------------------------------------------------------ kancalar

        static int Gun => GameClock.I != null ? GameClock.I.CompanyDay : 0;
        static int Saat => GameClock.I != null ? GameClock.I.Hour : 12;

        /// <summary>Az kişiyle çok iş için: kuryeler ve teslimat robotları (robot da bir el sayılır).</summary>
        static int KuryeSayisi => (CourierManager.I != null ? CourierManager.I.Couriers.Count : 0) + (RobotFilo.I != null ? RobotFilo.I.Robotlar.Count : 0);

        static void Anlik()
        {
            d.gunEnCokKurye = Mathf.Max(d.gunEnCokKurye, KuryeSayisi);
            if (WeatherSystem.I != null && WeatherSystem.I.Current == WeatherKind.Firtina) d.gunFirtina = true;
            KasaKontrol();
        }

        static void KasaKontrol()
        {
            var e = EconomyManager.I;
            if (e == null) return;
            if (e.money < 0) d.kasaEksi = true;
            else if (d.kasaEksi && e.money >= ZirveKasa) Ac("dipten");
        }

        /// <summary>Saat penceresinin kimliği: başladığı şirket günü (gece 22–03 gece yarısını aşar), pencere dışında −1.</summary>
        static int AksamPenceresi(int saat) => saat >= 18 && saat < 21 ? Gun : -1;
        static int GecePenceresi(int saat) => saat >= 22 ? Gun : saat < 3 ? Gun - 1 : -1;

        static void Pencereler(int saat)
        {
            int a = AksamPenceresi(saat);
            if (a >= 0 && a != d.aksamPencere) { d.aksamPencere = a; d.aksamTeslim = 0; d.aksamIptal = 0; }
            int g = GecePenceresi(saat);
            if (g >= 0 && g != d.gecePencere) { d.gecePencere = g; d.geceTeslim = 0; d.geceGec = 0; }
        }

        /// <summary>MapFx.Delivered: her teslimat (kurye ve robot).</summary>
        public static void Teslim(Order o, float late)
        {
            if (!Etkin || o == null) return;
            Anlik();
            d.gunTeslim++;
            if (o.shop != null && o.shop.def != null && o.shop.def.hotFood)
            {
                d.gunSicak++;
                if (o.deliveredCold) d.gunSoguk++;
            }
            int saat = Saat;
            Pencereler(saat);
            if (AksamPenceresi(saat) >= 0)
            {
                d.aksamTeslim++;
                if (d.aksamIptal == 0 && d.aksamTeslim >= 60) Ac("aksam");
            }
            if (GecePenceresi(saat) >= 0)
            {
                d.geceTeslim++;
                if (late > 0f) d.geceGec++;
                if (d.geceGec == 0 && d.geceTeslim >= 40) Ac("gece");
            }
            if (d.gunEnCokKurye <= 8 && d.gunTeslim >= 150) Ac("azkisi");
        }

        /// <summary>MapFx.Cancelled: iptal ve kaçan sipariş.</summary>
        public static void Iptal(Order o)
        {
            if (!Etkin) return;
            Anlik();
            d.gunIptal++;
            int saat = Saat;
            Pencereler(saat);
            if (AksamPenceresi(saat) >= 0) d.aksamIptal++;
        }

        /// <summary>Faturalar.YeniGun başında: biten günün kartları, sonra gün izleri sıfırlanır.</summary>
        public static void GunBitti()
        {
            if (!Etkin) return;
            Anlik();
            if (d.gunFirtina && d.gunTeslim >= 80 && d.gunIptal == 0) Ac("firtina");
            if (d.gunTeslim >= 100 && d.gunSicak >= 20 && d.gunSoguk == 0) Ac("sicak");
            var r = RivalCompany.I;
            if (r != null && r.myDeliveriesLastWeek > 0 && r.MarketShare >= 0.80f) Ac("rakip");
            d.gunTeslim = d.gunIptal = d.gunSoguk = d.gunSicak = 0;
            d.gunEnCokKurye = KuryeSayisi;
            d.gunFirtina = WeatherSystem.I != null && WeatherSystem.I.Current == WeatherKind.Firtina;
        }

        public static void TahsilatciKesti() { if (Etkin) d.tahsilatciYedi = true; }
        public static void HacizOldu() { if (Etkin) d.hacizOldu = true; }
        public static void TefeciKullanildi() { if (Etkin) d.tefeciKullandi = true; }

        /// <summary>Kuruluş faturası kapandı: en az 2 gün erken ve elle ödenmediyse Erkenci bozulur.</summary>
        public static void KurulusFaturasiKapandi(int erken, bool tahsil)
        {
            if (Etkin && (tahsil || erken < 2)) d.erkenBozuldu = true;
        }

        /// <summary>Kuruluş borcu bitti (Özgürlük).</summary>
        public static void BorcBitti()
        {
            if (!Etkin) return;
            if (!d.tahsilatciYedi && !d.hacizOldu) Ac("tahsilatcisiz");
            if (!d.tefeciKullandi) Ac("tefecisiz");
            if (!d.erkenBozuldu) Ac("erkenci");
        }

        // ------------------------------------------------------------------ özel bonuslar

        /// <summary>Haciz cezasının çarpanı (Tahsilatçısız: −%25).</summary>
        public static float HacizCezaCarpani => Var("tahsilatcisiz") ? 0.75f : 1f;
        /// <summary>Tefeci faizinin çarpanı (Tefecisiz özgürlük: −%20).</summary>
        public static float TefeciFaizCarpani => Var("tefecisiz") ? 0.80f : 1f;
        /// <summary>Kuruluş faturalarına ek süre (Erkenci: +1 gün).</summary>
        public static int EkVade => Var("erkenci") ? 1 : 0;
        /// <summary>İflasta tecrübe çarpanı (Dipten zirveye: +%10).</summary>
        public static float IflasTecrubeCarpani => Var("dipten") ? 1.10f : 1f;

        /// <summary>Geliştirici denemesi: sıradaki kapalı kartı açar (yoksa hepsini kapatır).</summary>
        public static string DenemeSiradaki()
        {
            foreach (var k in Kartlar)
                if (!AcikMi(k.id))
                {
                    if (!Etkin) { Acik.Add(k.id); Tecrube.Kaydet(); return k.ad + " (sessiz: Klasik oyun değil)"; }   // dil:yok (geliştirici)
                    Ac(k.id);
                    return k.ad;
                }
            Acik.Clear();
            Tecrube.Kaydet();
            return "(hepsi kapatıldı)";   // dil:yok (geliştirici)
        }
    }
}
