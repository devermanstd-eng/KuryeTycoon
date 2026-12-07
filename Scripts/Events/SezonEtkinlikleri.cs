using System;
using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    [Serializable]
    public class SezonSave
    {
        public string aktifId = "";
        public int aktifBas, aktifBit, hedefTeslimat;
        public float kayipSiniri = 0.15f;
        public long basTeslimat;
        public bool hedefli, kampanya, prim, duyuruId;
        public string duyurulanId = "";
        public int duyurulanBas;
        public int tamamlanan, kacirilan;
        public List<string> bitenler = new List<string>();   // "id@başlangıç günü"
    }

    /// <summary>
    /// Sezonluk etkinlikler (oyun takvimiyle): Ramazan, Paskalya, Anneler Günü, kupa finali, yaz turnuvası, Şehir Günü,
    /// okula dönüş, Black Friday haftası, Noel alışverişi (advent), yılbaşı. Teslimat platformlarının gerçekte en yoğun günleri.
    ///  • Talep: her gün belli saatlerde CityEvents'e etkinlik yazar (yemek / market / bütün siparişler çarpanı, bazen meydanda alan).
    ///    İşletme teslimatı ortakları da etkilenir (Anneler Günü çiçekçi ×4, Black Friday elektronik ×3...).
    ///  • Hedef: etkinlik boyunca son 7 günün ortalaması kadar (kısa etkinlikte %5 fazla) teslimat ve iptal + kaçan oranı son 14 günün
    ///    oranından en fazla 6 puan yüksek (%12–25). Tutarsan ödül:
    ///    para (7 gün ort. işletme kârı × gün × 0,4, en az 400 €), itibar +0,05 ve kalıcı komisyon +%1 (en fazla +%10).
    ///    Oyunun ilk haftasında başlayan etkinliğin hedefi yok (sadece talep etkisi).
    ///  • Hazırlık: 3 gün önce kart: etkinlik kampanyası (talep +%12, bedel 0,5 günlük gelir), kurye primi (ilk 7 gün ücret +%8,
    ///    çevrimiçi +%15), ikisi ya da hiçbiri.
    ///  • Gerçek takvim: oyuncu bilgisayarındaki tarih de aynı etkinliğin içindeyse ödül ×1,5 (oyuncuyu o günlerde geri çeker).
    /// </summary>
    public class SezonEtkinlikleri : MonoBehaviour
    {
        public static SezonEtkinlikleri I { get; private set; }

        public class Sezon
        {
            public string id, ad, aciklama;
            public Func<int, int> bas;            // oyun yılı → başlangıcın mutlak günü
            public int gun;
            public float hedefCarpani = 1.15f;
            public Action<int, int> gunluk;        // (mutlak gün, etkinliğin kaçıncı günü 0..)
            public Dictionary<int, float> isletme; // işletme teslimatı ortak türü → paket çarpanı
            public Func<DateTime, bool> gercek;    // gerçek takvimde de şu an mı
        }

        public static readonly List<Sezon> Sezonlar = new List<Sezon>();

        // Durum
        public Sezon Aktif { get; private set; }
        public int aktifBas, aktifBit, hedefTeslimat;
        public float kayipSiniri = 0.15f;   // bu etkinlikte izin verilen iptal + kaçan oranı
        public long basTeslimat;
        public bool hedefli, kampanya, prim;
        Sezon duyurulan;
        int duyurulanBas;
        public int tamamlanan, kacirilan;
        readonly HashSet<string> bitenler = new HashSet<string>();

        public const float KampanyaTalep = 1.12f;

        /// <summary>
        /// İzin verilen iptal + kaçan: son 14 günün oranı + 6 puan (yoğun günde kayıp artar), %12–%25 arası.
        /// (24.11 testi: sabit %8 sınırıyla dört etkinliğin hiçbiri tutmadı; oyunda normal gün zaten ~%13, etkinlik günü %20–40.)
        /// </summary>
        static float KayipSiniriHesapla()
        {
            var h = StatsHistory.I != null ? StatsHistory.I.Days : null;
            if (h == null || h.Count == 0) return 0.15f;
            long t = 0, k = 0;
            for (int i = Mathf.Max(0, h.Count - 14); i < h.Count; i++) { t += h[i].deliveries; k += h[i].cancelled + h[i].lost; }
            float oran = t + k > 0 ? k / (float)(t + k) : 0.1f;
            return Mathf.Clamp(oran + 0.06f, 0.12f, 0.25f);
        }

        void Awake()
        {
            I = this;
            if (Sezonlar.Count == 0) Tanimla();
        }

        public void Init()
        {
            Aktif = null; duyurulan = null;
            hedefli = kampanya = prim = false;
            tamamlanan = kacirilan = 0;
            bitenler.Clear();
            GameClock.I.OnNewDay -= YeniGun;
            GameClock.I.OnNewDay += YeniGun;
            kuruldu = false;   // ilk karede (kayıt yüklendiyse Yukle'den sonra) bugünün etkinlikleri kurulur
        }

        bool kuruldu;

        // ------------------------------------------------------------------ dışarıya açık etkiler

        /// <summary>OrderManager: etkinlik kampanyası talebi.</summary>
        public static float TalepCarpani => I != null && I.Aktif != null && I.kampanya ? KampanyaTalep : 1f;

        /// <summary>Buyume.KomisyonCarpani: tutturulan her etkinlik +%1 (en fazla +%10).</summary>
        public static float KaliciCarpani => I != null ? 1f + 0.01f * Mathf.Min(10, I.tamamlanan) : 1f;

        /// <summary>IsletmeTeslimati: ortak türünün (0 eczane, 1 çiçekçi ...) etkinlikteki paket çarpanı.</summary>
        public static float IsletmeCarpani(int tur)
        {
            if (I == null || I.Aktif == null || I.Aktif.isletme == null) return 1f;
            return I.Aktif.isletme.TryGetValue(tur, out var c) ? c : 1f;
        }

        public bool GercekTakvimde(Sezon s)
        {
            try { return s != null && s.gercek != null && s.gercek(DateTime.Now); }
            catch { return false; }
        }

        public long BugunkuTeslimat => Math.Max(0, Milestones.TotalDeliveries - basTeslimat);
        public int KalanGun => Aktif != null ? Mathf.Max(0, aktifBit - GameClock.I.Day + 1) : 0;

        /// <summary>Hedefler sekmesi için: aktif ya da 7 gün içinde başlayacak etkinlik.</summary>
        public Sezon Yaklasan(out int basGun)
        {
            basGun = 0;
            if (GameClock.I == null) return null;
            int bugun = GameClock.I.Day;
            Sezon en = null;
            foreach (var s in Sezonlar)
                for (int y = GameClock.I.Year; y <= GameClock.I.Year + 1; y++)
                {
                    int b = s.bas(y);
                    if (b > bugun && b - bugun <= 7 && (en == null || b < basGun)) { en = s; basGun = b; }
                }
            return en;
        }

        // ------------------------------------------------------------------ günlük akış

        void YeniGun()
        {
            if (GameBootstrap.I == null || !GameBootstrap.I.Started || !kuruldu) return;
            GunuKur();
        }

        void Update()
        {
            if (GameBootstrap.I == null || !GameBootstrap.I.Started || GameClock.I == null) return;
            if (!kuruldu) { kuruldu = true; GunuKur(); }
            if (Aktif == null || StatsHistory.I == null) return;
            if (GameClock.I.Day <= aktifBit) return;
            // Bitti: son gününün gün sonu kaydı yazılınca değerlendir
            int fark = GameClock.I.Day - GameClock.I.CompanyDay;
            var gunler = StatsHistory.I.Days;
            if (gunler.Count == 0 || gunler[gunler.Count - 1].companyDay + fark < aktifBit) return;
            Bitir(fark);
        }

        void GunuKur()
        {
            var clk = GameClock.I;
            int bugun = clk.Day;
            // Bugün ve yarın için talep etkinlikleri; başlayan etkinliği aç
            foreach (var s in Sezonlar)
                for (int y = clk.Year - 1; y <= clk.Year + 1; y++)
                {
                    int b = s.bas(y);
                    if (b <= 0) continue;
                    for (int k = 0; k <= 1; k++)
                    {
                        int g = bugun + k;
                        if (g >= b && g < b + s.gun) s.gunluk?.Invoke(g, g - b);
                    }
                    if (b == bugun && Aktif == null && !bitenler.Contains(s.id + "@" + b)) Baslat(s, b);
                    if (b - bugun == 3 && duyurulan == null && Aktif == null && clk.CompanyDay + 3 >= 7) Duyur(s, b);
                }
        }

        static long Round1000(float v) => (long)Mathf.Round(v / 1000f) * 1000;

        static float Ort7Teslimat()
        {
            var h = StatsHistory.I != null ? StatsHistory.I.Days : null;
            if (h == null || h.Count == 0) return 0f;
            int n = 0; float t = 0f;
            for (int i = Mathf.Max(0, h.Count - 7); i < h.Count; i++) { t += h[i].deliveries; n++; }
            return n > 0 ? t / n : 0f;
        }

        public static long KampanyaBedeli => Round1000(Mathf.Clamp(CrisisManager.AvgDailyIncome() * 0.5f, 100000f, 4000000f));

        void Duyur(Sezon s, int b)
        {
            duyurulan = s; duyurulanBas = b;
            Telemetry.Add("Sezon: duyuru");
            long bedel = KampanyaBedeli;
            bool gercek = GercekTakvimde(s);
            var ev = new GameEvent(Dil.F("Yaklaşan etkinlik: {0}", s.ad),
                Dil.F("{0} 3 gün sonra başlıyor ({1}, {2} gün). {3}\n\n", s.ad, GameClock.I.DateOf(b), s.gun, s.aciklama) +
                Dil.L("Etkinlik boyunca hedef: son haftanın ortalaması kadar teslimat ve iptal + kaçan siparişin her zamankinden en fazla 6 puan fazla olması. ") +
                Dil.L("Tutarsan para ödülü, itibar ve kalıcı +%1 komisyon.") +
                (gercek ? Dil.L("\n\nGerçek takvimde de şu an bu dönemdesin: ödül ×1,5.") : ""));
            ev.Add(Dil.F("Etkinlik kampanyası yap (−{0}, talep +%12)", GameData.Ft(bedel)), () => Hazirlik(true, false, bedel));
            ev.Add(Dil.L("Kuryelere etkinlik primi (ilk 7 gün ücret +%8, daha çok kurye çevrimiçi)"), () => Hazirlik(false, true, 0));
            ev.Add(Dil.F("İkisi de (−{0} + kurye primi)", GameData.Ft(bedel)), () => Hazirlik(true, true, bedel));
            ev.Add(Dil.L("Hazırlık yapma"), () => Hazirlik(false, false, 0));
            EventManager.I.Push(ev);
        }

        void Hazirlik(bool kamp, bool pr, long bedel)
        {
            if (kamp && !EconomyManager.I.TrySpend(bedel, Dil.F("Etkinlik kampanyası: {0}", duyurulan?.ad), ExpenseCategory.Reklam)) kamp = false;
            kampanya = kamp; prim = pr;
        }

        void Baslat(Sezon s, int b)
        {
            Aktif = s;
            aktifBas = b;
            aktifBit = b + s.gun - 1;
            basTeslimat = Milestones.TotalDeliveries;
            hedefli = GameClock.I.CompanyDay >= 7;
            if (duyurulan != s) { kampanya = false; prim = false; }   // duyurusu yapılmadan başladı (yükleme, ilk hafta)
            duyurulan = null;
            float ort = Ort7Teslimat();
            int gunEtkin = s.gun;
            hedefTeslimat = Mathf.Max(30 * gunEtkin, Mathf.RoundToInt(ort * gunEtkin * s.hedefCarpani));
            kayipSiniri = KayipSiniriHesapla();
            if (prim && CrisisManager.I != null)
                CrisisManager.I.AddEffect(new CrisisEffect { id = "sezon_prim", title = Dil.F("{0}: kurye primi", s.ad), pay = 1.08f, online = 1.15f }, Mathf.Min(7, s.gun));
            Telemetry.Add("Sezon: başladı");
            EventManager.I.Push(new GameEvent(Dil.F("Etkinlik başladı: {0}", s.ad),
                $"{s.aciklama}\n\n" + (hedefli
                    ? Dil.F("Hedef: {0} günde {1} teslimat ve en fazla %{2:0} iptal + kaçan. Hedefler > Haftalık'ta ilerlemesi görünür.", s.gun, hedefTeslimat, kayipSiniri * 100f) +
                      (kampanya ? Dil.L(" Etkinlik kampanyası yayında (talep +%12).") : "") + (prim ? Dil.L(" Kurye primi verildi.") : "")
                    : Dil.L("Şirket yeni kurulduğu için bu etkinliğin hedefi yok; sadece talep değişir."))));
        }

        void Bitir(int fark)
        {
            var s = Aktif;
            bitenler.Add(s.id + "@" + aktifBas);
            long teslim = 0; int kayip = 0;
            foreach (var d in StatsHistory.I.Days)
            {
                int abs = d.companyDay + fark;
                if (abs < aktifBas || abs > aktifBit) continue;
                teslim += d.deliveries;
                kayip += d.cancelled + d.lost;
            }
            float oran = teslim + kayip > 0 ? kayip / (float)(teslim + kayip) : 0f;
            Aktif = null;
            bool kamp = kampanya;
            kampanya = prim = false;
            if (!hedefli) return;
            bool tuttu = teslim >= hedefTeslimat && oran <= kayipSiniri;
            if (tuttu)
            {
                tamamlanan++;
                float carpan = GercekTakvimde(s) ? 1.5f : 1f;
                long odul = Round1000(Mathf.Max(160000f, Buyume.OrtalamaNet(7) * s.gun * 0.4f) * carpan);
                EconomyManager.I.AddIncome(odul, Dil.F("Etkinlik ödülü: {0}", s.ad));
                CompanyProfile.AddReputation(0.05f);
                Telemetry.Add("Sezon: hedef tuttu");
                EventManager.I.Push(new GameEvent(Dil.F("{0}: hedef tuttu!", s.ad),
                    Dil.F("{0} teslimat (hedef {1}), iptal + kaçan %{2:0.#}. Ödül {3}", teslim, hedefTeslimat, oran * 100f, GameData.Ft(odul)) +
                    (carpan > 1f ? Dil.L(" (gerçek takvim ×1,5)") : "") + Dil.F(", itibar +0,05 ve kalıcı komisyon +%1 (toplam +%{0}).", Mathf.Min(10, tamamlanan))));
            }
            else
            {
                kacirilan++;
                Telemetry.Add("Sezon: hedef tutmadı");
                EventManager.I.Notify(Dil.F("{0} bitti: hedef tutmadı ({1}/{2} teslimat, iptal + kaçan %{3:0.#}, sınır %{4:0}).", s.ad, teslim, hedefTeslimat, oran * 100f, kayipSiniri * 100f));
            }
        }

        // ------------------------------------------------------------------ kayıt

        public SezonSave Kaydet()
        {
            var s = new SezonSave
            {
                aktifId = Aktif != null ? Aktif.id : "", aktifBas = aktifBas, aktifBit = aktifBit, hedefTeslimat = hedefTeslimat, kayipSiniri = kayipSiniri,
                basTeslimat = basTeslimat, hedefli = hedefli, kampanya = kampanya, prim = prim,
                duyurulanId = duyurulan != null ? duyurulan.id : "", duyurulanBas = duyurulanBas,
                tamamlanan = tamamlanan, kacirilan = kacirilan
            };
            s.bitenler.AddRange(bitenler);
            return s;
        }

        public void Yukle(SezonSave s)
        {
            if (s == null) return;
            Aktif = Sezonlar.Find(x => x.id == s.aktifId);
            aktifBas = s.aktifBas; aktifBit = s.aktifBit; hedefTeslimat = s.hedefTeslimat; basTeslimat = s.basTeslimat; kayipSiniri = s.kayipSiniri;
            hedefli = s.hedefli; kampanya = s.kampanya; prim = s.prim;
            duyurulan = Sezonlar.Find(x => x.id == s.duyurulanId); duyurulanBas = s.duyurulanBas;
            tamamlanan = s.tamamlanan; kacirilan = s.kacirilan;
            bitenler.Clear();
            if (s.bitenler != null) foreach (var b in s.bitenler) bitenler.Add(b);
        }

        // ------------------------------------------------------------------ tanımlar

        static void Etk(int gun, string ad, float bas, float bit, float yemek = 1f, float market = 1f, float hepsi = 1f, string aciklama = "", bool meydan = false)
        {
            if (CityEvents.I == null) return;
            var e = new CityEvent { title = ad, day = gun, fromHour = bas, toHour = bit, food = yemek, market = market, demand = hepsi, desc = aciklama };
            if (meydan) { e.spotX = CityMap.PlazaCenter.x; e.spotY = CityMap.PlazaCenter.y; e.spotRadius = 6; e.spotShare = 0.3f; }
            CityEvents.I.SezonEkle(e);
        }

        static int Abs(int y, int m, int d) => GameClock.AbsoluteDay(y, m, d);

        /// <summary>Ayın belli bir haftanın günü (0 Pzt … 6 Paz) aralığındaki ilk günü.</summary>
        static int IlkGun(int y, int m, int gun1, int gun2, int haftaGunu)
        {
            for (int d = gun1; d <= gun2; d++)
            {
                int a = Abs(y, m, d);
                if (GameClock.I != null && GameClock.I.DayOfWeekOf(a) == haftaGunu) return a;
            }
            return Abs(y, m, gun1);
        }

        static bool Arada(DateTime t, int m1, int d1, int m2, int d2)
        {
            var a = new DateTime(t.Year, m1, d1); var b = new DateTime(t.Year, m2, d2);
            return t.Date >= a && t.Date <= b;
        }

        static void Tanimla()
        {
            Sezonlar.Add(new Sezon
            {
                id = "ramazan", ad = Dil.L("Ramazan"), gun = 30, hedefCarpani = 1f,
                aciklama = Dil.L("Şehirdeki Müslüman aileler ve üniversitenin uluslararası öğrencileri oruç tutuyor: iftar saatinde döner, pide ve tatlı siparişleri, gece sahur siparişleri artar."),
                bas = y => { int doy = 49 - 11 * (y - 1); while (doy <= 0) doy += GameClock.DaysPerYear; return (y - 1) * GameClock.DaysPerYear + doy; },
                gunluk = (g, i) =>
                {
                    Etk(g, Dil.L("İftar saati"), 18f, 20.5f, yemek: 1.15f, aciklama: Dil.L("Oruç açılıyor: iftar sofrası için yemek siparişleri."));
                    Etk(g, Dil.L("Sahur"), 26.5f, 28.5f, yemek: 1.2f, aciklama: Dil.L("Gece sahur siparişleri."));
                },
                gercek = t => { var bas = new DateTime(2026, 2, 18).AddDays(-10.9 * (t.Year - 2026)); return t.Date >= bas.Date && t.Date < bas.Date.AddDays(30); }
            });
            Sezonlar.Add(new Sezon
            {
                id = "paskalya", ad = Dil.L("Paskalya"), gun = 3, hedefCarpani = 1f,
                aciklama = Dil.L("Şehrin Hristiyan ailelerinde büyük bayram: cumartesi jambon, yumurta ve tatlı alışverişi, pazar aile sofrası, pazartesi tatil ve dışarıdan yemek."),
                bas = y => Abs(y, 4, 4),
                gunluk = (g, i) =>
                {
                    if (i == 0) Etk(g, Dil.L("Paskalya alışverişi"), 8f, 18f, market: 1.35f, aciklama: Dil.L("Jambon, yumurta, paskalya çöreği: market siparişleri çok yüksek."));
                    if (i == 1) Etk(g, Dil.L("Paskalya sofrası"), 11f, 16f, hepsi: 0.8f, aciklama: Dil.L("Aileler sofrada: öğlen sipariş az."));
                    if (i == 2) Etk(g, Dil.L("Paskalya pazartesisi"), 12f, 21f, yemek: 1.25f, aciklama: Dil.L("Resmî tatil, kimse yemek yapmak istemiyor."));
                },
                isletme = new Dictionary<int, float> { { 1, 2.5f } },
                gercek = t => Arada(t, 3, 28, 4, 22) && t.DayOfWeek >= DayOfWeek.Friday || Arada(t, 3, 29, 4, 23) && t.DayOfWeek == DayOfWeek.Monday
            });
            Sezonlar.Add(new Sezon
            {
                id = "anneler", ad = Dil.L("Anneler Günü"), gun = 1, hedefCarpani = 1.05f,
                aciklama = Dil.L("Mayısın ilk pazarı: kahvaltı ve brunch siparişleri, çiçek ve hediye paketleri (işletme teslimatında çiçekçi ×4)."),
                bas = y => IlkGun(y, 5, 1, 7, 6),
                gunluk = (g, i) => Etk(g, Dil.L("Anneler Günü brunch'ı"), 9f, 14f, yemek: 1.3f, aciklama: Dil.L("Annelere kahvaltı ve tatlı.")),
                isletme = new Dictionary<int, float> { { 1, 4f }, { 4, 1.5f } },
                gercek = t => t.Month == 5 && t.Day <= 7 && t.DayOfWeek == DayOfWeek.Sunday
            });
            Sezonlar.Add(new Sezon
            {
                id = "kupafinali", ad = Dil.L("Kupa finali"), gun = 1, hedefCarpani = 1.05f,
                aciklama = Dil.L("Mayıs sonu büyük final akşamı: bütün şehir ekran başında, pizza, burger ve atıştırmalık."),
                bas = y => IlkGun(y, 5, 25, 31, 5),
                gunluk = (g, i) => Etk(g, Dil.L("Kupa finali"), 19.5f, 23.5f, yemek: 1.6f, market: 1.2f, aciklama: Dil.L("Final maçı: başlama düdüğünden önce sipariş yağar.")),
                gercek = t => t.Month == 5 && t.Day >= 25 && t.DayOfWeek == DayOfWeek.Saturday
            });
            Sezonlar.Add(new Sezon
            {
                id = "turnuva", ad = Dil.L("Yaz futbol turnuvası"), gun = 32, hedefCarpani = 1f,
                aciklama = Dil.L("Dünya Kupası / Avrupa Şampiyonası ayı: iki günde bir akşam maçı, milli takımın oynadığı akşamlar çok yoğun."),
                bas = y => Abs(y, 6, 11),
                gunluk = (g, i) =>
                {
                    if (i % 6 == 2) Etk(g, Dil.L("Milli maç"), 19f, 23.5f, yemek: 1.7f, market: 1.25f, aciklama: Dil.L("Milli maç: şehir evde ya da sokakta, sipariş patlıyor."), meydan: true);
                    else if (i % 2 == 0) Etk(g, Dil.L("Turnuva maçı"), 17.5f, 23f, yemek: 1.35f, aciklama: Dil.L("Akşam maçı: pizza ve burger."));
                },
                gercek = t => Arada(t, 6, 11, 7, 12)
            });
            Sezonlar.Add(new Sezon
            {
                id = "szentistvan", ad = Dil.L("Şehir Günü"), gun = 1, hedefCarpani = 1.05f,
                aciklama = Dil.L("20 Ağustos, şehrin kuruluş günü: akşam havai fişek, meydanda kalabalık, sokak yemekleri."),
                bas = y => Abs(y, 8, 20),
                gunluk = (g, i) => Etk(g, Dil.L("Havai fişek akşamı"), 17f, 23.5f, hepsi: 1.25f, aciklama: Dil.L("Meydanda kutlama: çevresinden çok sipariş."), meydan: true),
                gercek = t => t.Month == 8 && t.Day == 20
            });
            Sezonlar.Add(new Sezon
            {
                id = "okul", ad = Dil.L("Okula dönüş"), gun = 7, hedefCarpani = 1f,
                aciklama = Dil.L("Eylülün ilk haftası: okul ve üniversite açılıyor; sabah ve akşam market, kırtasiye ve kitap paketleri."),
                bas = y => Abs(y, 9, 1),
                gunluk = (g, i) =>
                {
                    Etk(g, Dil.L("Okul alışverişi (sabah)"), 7f, 10f, market: 1.2f, aciklama: Dil.L("Okul öncesi kahvaltılık ve atıştırmalık."));
                    Etk(g, Dil.L("Okul alışverişi (akşam)"), 15f, 19f, market: 1.2f, aciklama: Dil.L("Okul dönüşü market."));
                },
                isletme = new Dictionary<int, float> { { 9, 3f }, { 2, 2f } },
                gercek = t => Arada(t, 9, 1, 9, 7)
            });
            Sezonlar.Add(new Sezon
            {
                id = "blackfriday", ad = Dil.L("Black Friday haftası"), gun = 5, hedefCarpani = 1.05f,
                aciklama = Dil.L("Perşembeden Cyber Monday'e indirim haftası: market sepetleri büyük, elektronik ve giyim paketleri (işletme teslimatında ×2–3)."),
                bas = y => IlkGun(y, 11, 23, 29, 4) - 1,
                gunluk = (g, i) =>
                {
                    if (i != 1) Etk(g, Dil.L("Black Friday indirimleri"), 8f, 22f, market: 1.3f, hepsi: 1.05f, aciklama: Dil.L("İndirim haftası: market siparişleri yüksek."));
                },
                isletme = new Dictionary<int, float> { { 3, 3f }, { 4, 2.5f }, { 8, 2f }, { 2, 1.5f } },
                gercek = t => t.Month == 11 && t.Day >= 22 || t.Month == 12 && t.Day <= 2
            });
            Sezonlar.Add(new Sezon
            {
                id = "advent", ad = Dil.L("Noel alışverişi (advent)"), gun = 23, hedefCarpani = 1f,
                aciklama = Dil.L("Aralığın ilk üç haftası: akşamları hediye ve market alışverişi, Noel pazarı. İşletme teslimatında hediye paketleri ×1,6."),
                bas = y => Abs(y, 12, 1),
                gunluk = (g, i) => Etk(g, Dil.L("Noel alışverişi"), 16f, 21f, market: 1.1f, yemek: 1.05f, aciklama: Dil.L("Hediye ve Noel hazırlığı.")),
                isletme = new Dictionary<int, float> { { 1, 1.6f }, { 2, 1.6f }, { 3, 1.6f }, { 4, 1.6f }, { 8, 1.6f } },
                gercek = t => Arada(t, 12, 1, 12, 23)
            });
            Sezonlar.Add(new Sezon
            {
                id = "yilbasi", ad = Dil.L("Yılbaşı"), gun = 2, hedefCarpani = 1.05f,
                aciklama = Dil.L("Yılbaşı gecesi parti hazırlığı ve 1 Ocak öğleden sonrası akşamdan kalma şehir: yılın en yoğun iki günü."),
                bas = y => Abs(y, 12, 31),
                gunluk = null,   // talep etkisi zaten şehir takviminde (CityEvents)
                gercek = t => t.Month == 12 && t.Day == 31 || t.Month == 1 && t.Day == 1
            });
        }
    }
}
