using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>Bir krizin ya da kararın haftalarca süren etkisi.</summary>
    [System.Serializable]
    public class CrisisEffect
    {
        public string id;
        public string title;
        public int endDay;                 // bu günün başında biter
        public float pay = 1f;             // tüm kurye ücretleri
        public float payMotor = 1f;        // sadece motor ve araba kuryeleri
        public float demand = 1f;          // sipariş talebi
        public float fatigue = 1f;         // yorulma hızı
        public float online = 1f;          // çevrimiçi olma isteği
        public float moraleDaily;          // her gün moral değişimi
        public bool motorOnly;             // online / moral sadece motor ve araba kuryelerine
        public string offlineReason = "";
    }

    [System.Serializable]
    public class CrisisSave
    {
        public List<CrisisEffect> effects = new List<CrisisEffect>();
        public int nextCrisisDay;
        public int lastStrikeDay = -999, lastOutageDay = -999, lastFuelDay = -999, lastHeatDay = -999;
        public float outageUntil;
        public bool serverUpgraded;
        public bool employees;             // kuryeler çalışan statüsünde
        public int lawStage;               // 0 henüz yok · 1 ertelendi · 2 karar verildi
        public int lawDecisionDay;
        public long lawMonthlyFee;         // serbest çalışan modeli için aylık hukuki uyum gideri
        public bool karma;                 // karma model: tam zamanlı kuryeler çalışan, diğerleri serbest
        public bool lawAnnounced;          // yasa duyurusu yapıldı
    }

    /// <summary>
    /// Krizler ve kalıcı etkili kararlar: kurye grevi, uygulama çökmesi, akaryakıt zammı, sıcak dalgası
    /// ve platform çalışanları yasası. Her krizde bir seçim yapılır; sonucu günlerce/haftalarca sürer
    /// (ücret, talep, yorgunluk, kuryelerin çevrimiçi olma isteği, moral).
    /// Etkiler başka sistemlerden statik özelliklerle okunur (PayMultiplier, DemandFactor, FatigueFactor, OnlineFactor).
    /// </summary>
    public class CrisisManager : MonoBehaviour
    {
        public static CrisisManager I { get; private set; }

        public readonly List<CrisisEffect> Effects = new List<CrisisEffect>();
        int nextCrisisDay;
        int lastStrikeDay = -999, lastOutageDay = -999, lastFuelDay = -999, lastHeatDay = -999;
        float outageUntil;
        public bool serverUpgraded;
        public bool employees;
        public bool karma;                 // karma model (bkz. CalisanMi)
        bool lawAnnounced;
        int lawStage, lawDecisionDay;
        public long lawMonthlyFee;

        /// <summary>Yasanın duyurulduğu ve kararın istendiği şirket günü (en az 12 kurye varsa).</summary>
        public const int YasaDuyuruGunu = 35, YasaGunu = 45, YasaEnAzKurye = 12;
        /// <summary>Günde ortalama bu kadar saatten fazla çevrimiçi olan kurye "tam zamanlı" sayılır (yasa onu çalışan sayar).</summary>
        public const float TamZamanSaat = 6f;

        /// <summary>Bu kurye çalışan statüsünde mi: hepsi çalışan ya da karma modelde çalışan yapılmış.</summary>
        public static bool CalisanMi(Courier c) => I != null && c != null && (I.employees || (I.karma && c.calisan));
        public static bool TamZamanli(Courier c) => c != null && c.ortSaat >= TamZamanSaat;
        public static bool YasaKararVerildi => I != null && I.lawStage == 2;

        public static int TamZamanliSayisi()
        {
            int n = 0;
            if (CourierManager.I != null) foreach (var c in CourierManager.I.Couriers) if (TamZamanli(c)) n++;
            return n;
        }

        public static int CalisanSayisi()
        {
            int n = 0;
            if (CourierManager.I != null) foreach (var c in CourierManager.I.Couriers) if (CalisanMi(c)) n++;
            return n;
        }

        /// <summary>Bir kurye grubunun çalışma saatinin toplamdaki payı (maliyet hakedişle orantılı).</summary>
        static float SaatPayi(System.Func<Courier, bool> grup, out int adet)
        {
            adet = 0;
            float g = 0f, t = 0f;
            if (CourierManager.I == null) return 0f;
            foreach (var c in CourierManager.I.Couriers)
            {
                float h = Mathf.Max(0.5f, c.ortSaat);
                t += h;
                if (grup(c)) { g += h; adet++; }
            }
            return t > 0f ? g / t : 0f;
        }

        /// <summary>Karma model günlük işveren maliyeti: çalışan yapılan grubun hakediş payının %28'i + kişi başı sabit.</summary>
        public static long KarmaGunlukMaliyet(bool teklif)
        {
            float pay = SaatPayi(teklif ? (System.Func<Courier, bool>)TamZamanli : CalisanMi, out int adet);
            var hist = StatsHistory.I != null ? StatsHistory.I.Days : null;
            long odeme = hist != null && hist.Count > 0 ? hist[hist.Count - 1].courierPay : 0;
            return (long)Mathf.Round(odeme * EmployeeCostShare * pay) + EmployeeDailyFixed * adet;
        }

        public static long SerbestAylikUyum(int kurye) => Round1000(Mathf.Max(2000000f, kurye * 30000f));

        /// <summary>Karma modelde serbest kalan kuryeler için aylık uyum gideri (tam serbest modelin %40'ı, serbest payıyla).</summary>
        public static long KarmaAylikUyum(bool teklif)
        {
            int n = CourierManager.I != null ? CourierManager.I.Couriers.Count : 0;
            int calisan = teklif ? TamZamanliSayisi() : CalisanSayisi();
            float serbestPay = n > 0 ? (n - calisan) / (float)n : 0f;
            return Round1000(SerbestAylikUyum(n) * 0.4f * serbestPay);
        }

        /// <summary>Serbest modelde aylık denetim cezası ihtimali: tam zamanlı kuryelerin payı arttıkça yükselir (%6 + pay × %24).</summary>
        public static float SerbestDenetimIhtimali()
        {
            int n = CourierManager.I != null ? CourierManager.I.Couriers.Count : 0;
            return n > 0 ? 0.06f + 0.24f * TamZamanliSayisi() / (float)n : 0.06f;
        }

        /// <summary>Tam zamanlı serbest kurye başına geriye dönük sosyal katkı ve ceza (450 €).</summary>
        public const long KuryeBasiCeza = 180000;

        /// <summary>
        /// Denetim cezası: tam zamanlı çalıştığı hâlde serbest tutulan her kurye için geriye dönük prim ve ceza (kişi başı 450 €),
        /// en az 5 000 € ya da 1,5 günlük ortalama gelir, en fazla da 1,5 günlük gelir (u236; u220'de 3 gündü, <see cref="DenetimTavani"/>).
        /// (24.11 testi: eski ceza ~7 290 € ve %12 ihtimalle serbest model ayda
        /// ~7 900 €'ya geliyordu, karma ~19 600 €; seçim anlamsızdı.)
        /// </summary>
        public static long DenetimCezasi(int serbestTamZamanli = -1)
        {
            if (serbestTamZamanli < 0) serbestTamZamanli = TamZamanliSayisi();
            float ceza = Mathf.Max(Mathf.Max(2000000f, AvgDailyIncome() * 1.5f), serbestTamZamanli * (float)KuryeBasiCeza);
            return Round1000(Mathf.Min(ceza, DenetimTavani()));
        }

        /// <summary>
        /// u220: denetim cezasının tavanı: 3 günlük ortalama gelir (en az 5 000 €). Kişi başı 450 € büyük filoda sınırsız büyüyordu:
        /// 10.12 testinde (u207, 5 şehir × 120 gün) ceza 5 koşunun 3'ünde geldi; 60 kuryede ~27 000 € (günlük gelir ~6 000 €,
        /// serbest kasa −15 000 €'ya düştü, 80 paketi ~20 gün gecikti, 30 günlük ölü dönem), 131 kuryede ~57 000 € (kasa eksiye
        /// düştü).
        /// 12.12 (u236): 3 → 1,5 günlük gelir. Kâr gelirin ancak ~%20–25'i: 3 günlük gelir 10–20 günlük kâr ediyordu. u233 testinde
        /// ceza 5 koşunun 4'ünde ayın 1'inde (93. gün) geldi, 43–60 bin €; bir koşu −35 600 €'ya düşüp iflas etti (97. gün), ikisi
        /// eksiye düştü. Büyük filoda ceza artık tam 1,5 günlük gelir (~20–25 bin €): ciddi ama şirketi batırmaz.
        /// </summary>
        public static long DenetimTavani() => System.Math.Max(2000000L, AvgDailyIncome() * 3L / 2);

        /// <summary>
        /// Çalışan statüsünün işveren maliyeti: kuryelere ödenen hakedişin %28'i (Avrupa'da işveren sosyal katkısı %13
        /// + ücretli izin, hastalık ve sigorta) + kurye başına günde 800 Ft (~2 €; bordro, iş güvenliği eğitimi, ekipman).
        /// Az çalışan kurye az maliyet çıkarır; boşta bekleyen çok kurye yine de pahalıdır.
        /// </summary>
        public const float EmployeeCostShare = 0.28f;
        public const long EmployeeDailyFixed = 800;

        /// <summary>Son günün kurye ödemesine göre çalışan statüsünün günlük maliyeti.</summary>
        public static long EmployeeDailyCost(int courierCount)
        {
            var hist = StatsHistory.I != null ? StatsHistory.I.Days : null;
            long pay = hist != null && hist.Count > 0 ? hist[hist.Count - 1].courierPay : 0;
            return (long)Mathf.Round(pay * EmployeeCostShare) + EmployeeDailyFixed * courierCount;
        }

        static int Day => GameClock.I.Day;
        static string Ft(long v) => GameData.Ft(v);

        void Awake() { I = this; }

        public void Init()
        {
            Effects.Clear();
            nextCrisisDay = Day + Random.Range(12, 20);
            lastStrikeDay = lastOutageDay = lastFuelDay = lastHeatDay = -999;
            outageUntil = 0f;
            serverUpgraded = false;
            employees = false;
            karma = false; lawAnnounced = false;
            lawStage = 0; lawDecisionDay = 0; lawMonthlyFee = 0;
            GameClock.I.OnNewDay -= OnNewDay;
            GameClock.I.OnNewMonth -= OnNewMonth;
            GameClock.I.OnNewDay += OnNewDay;
            GameClock.I.OnNewMonth += OnNewMonth;
        }

        // ================================================================ kayıt

        public CrisisSave CaptureSave() => new CrisisSave
        {
            effects = new List<CrisisEffect>(Effects), nextCrisisDay = nextCrisisDay,
            lastStrikeDay = lastStrikeDay, lastOutageDay = lastOutageDay, lastFuelDay = lastFuelDay, lastHeatDay = lastHeatDay,
            outageUntil = outageUntil, serverUpgraded = serverUpgraded, employees = employees,
            lawStage = lawStage, lawDecisionDay = lawDecisionDay, lawMonthlyFee = lawMonthlyFee,
            karma = karma, lawAnnounced = lawAnnounced
        };

        public void RestoreSave(CrisisSave s)
        {
            if (s == null) return;   // eski kayıt: Init'teki varsayılanlar kalır
            Effects.Clear();
            if (s.effects != null) Effects.AddRange(s.effects);
            nextCrisisDay = s.nextCrisisDay > 0 ? s.nextCrisisDay : Day + 10;
            lastStrikeDay = s.lastStrikeDay; lastOutageDay = s.lastOutageDay; lastFuelDay = s.lastFuelDay; lastHeatDay = s.lastHeatDay;
            outageUntil = s.outageUntil; serverUpgraded = s.serverUpgraded; employees = s.employees;
            lawStage = s.lawStage; lawDecisionDay = s.lawDecisionDay; lawMonthlyFee = s.lawMonthlyFee;
            karma = s.karma; lawAnnounced = s.lawAnnounced || s.lawStage > 0;
        }

        // ================================================================ diğer sistemlerin okuduğu etkiler

        static bool Motorized(VehicleKind k) => k == VehicleKind.Motosiklet || k == VehicleKind.Araba;

        /// <summary>Kurye ücret çarpanı (grev zammı, yakıt desteği, rakibe karşı zam...).</summary>
        public static float PayMultiplier(VehicleDef v)
        {
            if (I == null) return 1f;
            float m = 1f;
            foreach (var e in I.Effects)
            {
                m *= e.pay;
                if (v != null && Motorized(v.kind)) m *= e.payMotor;
            }
            return m;
        }

        public static float DemandFactor
        {
            get { if (I == null) return 1f; float m = 1f; foreach (var e in I.Effects) m *= e.demand; return m; }
        }

        public static float FatigueFactor
        {
            get { if (I == null) return 1f; float m = 1f; foreach (var e in I.Effects) m *= e.fatigue; return m; }
        }

        public static float OnlineFactor(Courier c)
        {
            if (I == null || c == null) return 1f;
            float m = 1f;
            foreach (var e in I.Effects)
                if (!e.motorOnly || Motorized(c.vehicle)) m *= e.online;
            return m;
        }

        public static string OfflineReason(Courier c)
        {
            if (I == null || c == null) return "";
            foreach (var e in I.Effects)
                if (e.online < 1f && (!e.motorOnly || Motorized(c.vehicle)) && !string.IsNullOrEmpty(e.offlineReason)) return e.offlineReason;
            return "";
        }

        /// <summary>Uygulama çöktü: yeni sipariş gelmiyor.</summary>
        public static bool OrdersBlocked => I != null && GameClock.I != null && GameClock.I.TotalMinutes < I.outageUntil;

        public static bool Employees => I != null && I.employees;

        public static float OutageMinutesLeft => I == null ? 0f : Mathf.Max(0f, I.outageUntil - GameClock.I.TotalMinutes);

        /// <summary>Aynı türden etki varsa üst üste binmez: yenisi eskisinin yerine geçer.</summary>
        public void AddEffect(CrisisEffect e, int days)
        {
            e.endDay = Day + Mathf.Max(1, days);
            Effects.RemoveAll(x => x.id == e.id);
            Effects.Add(e);
        }

        public bool HasEffect(string id) => Effects.Exists(x => x.id == id);

        public int DaysLeft(CrisisEffect e) => Mathf.Max(0, e.endDay - Day);

        /// <summary>Üst çubuk ve pencereler için kısa açıklama.</summary>
        public static string EffectText(CrisisEffect e)
        {
            var parts = new List<string>();
            if (!Mathf.Approximately(e.pay, 1f)) parts.Add(Dil.F("kurye ücretleri {0}", Pct(e.pay)));
            if (!Mathf.Approximately(e.payMotor, 1f)) parts.Add(Dil.F("motor/araba ücretleri {0}", Pct(e.payMotor)));
            if (!Mathf.Approximately(e.demand, 1f)) parts.Add(Dil.F("talep {0}", Pct(e.demand)));
            if (!Mathf.Approximately(e.fatigue, 1f)) parts.Add(Dil.F("yorulma {0}", Pct(e.fatigue)));
            if (!Mathf.Approximately(e.online, 1f)) parts.Add(Dil.F("{0}çalışma isteği {1}", (e.motorOnly ? Dil.L("motor/araba kuryelerinin ") : ""), Pct(e.online)));
            if (e.moraleDaily < 0f) parts.Add(Dil.L("moral her gün düşüyor"));
            else if (e.moraleDaily > 0f) parts.Add(Dil.L("moral her gün artıyor"));
            return string.Join(", ", parts);
        }

        static string Pct(float m) => m >= 1f ? $"+%{(m - 1f) * 100f:0}" : $"−%{(1f - m) * 100f:0}";

        // ================================================================ yardımcılar

        /// <summary>Son 7 günün ortalama günlük geliri (kriz maliyetleri şirketin büyüklüğüne göre ölçeklenir).</summary>
        public static long AvgDailyIncome()
        {
            var hist = StatsHistory.I != null ? StatsHistory.I.Days : null;
            if (hist == null || hist.Count == 0) return 400000;
            int n = Mathf.Min(7, hist.Count);
            long sum = 0;
            for (int i = hist.Count - n; i < hist.Count; i++) sum += hist[i].income;
            return System.Math.Max(200000L, sum / n);
        }

        static long Round1000(float v) => (long)Mathf.Round(v / 1000f) * 1000;

        static List<Courier> Couriers => CourierManager.I.Couriers;

        int MotorizedCount()
        {
            int n = 0;
            foreach (var c in Couriers) if (Motorized(c.vehicle)) n++;
            return n;
        }

        static void AddMorale(float delta, bool motorOnly = false)
        {
            foreach (var c in Couriers)
                if (!motorOnly || Motorized(c.vehicle)) c.morale = Mathf.Clamp01(c.morale + delta);
        }

        public float AvgMorale()
        {
            if (Couriers.Count == 0) return 0.7f;
            float s = 0f;
            foreach (var c in Couriers) s += c.morale;
            return s / Couriers.Count;
        }

        // ================================================================ gün / ay

        void OnNewDay()
        {
            if (GameBootstrap.I == null || !GameBootstrap.I.Started) return;

            // Süresi dolan etkiler
            for (int i = Effects.Count - 1; i >= 0; i--)
            {
                if (Day < Effects[i].endDay) continue;
                EventManager.I.Notify(Dil.F("Sona erdi: {0}.", Effects[i].title));
                Effects.RemoveAt(i);
            }
            // Günlük moral etkileri
            foreach (var e in Effects)
                if (e.moraleDaily != 0f) AddMorale(e.moraleDaily, e.motorOnly);

            // Çalışan statüsü: işveren maliyeti ve biraz daha yüksek bağlılık
            if (employees && Couriers.Count > 0)
            {
                EconomyManager.I.Spend(EmployeeDailyCost(Couriers.Count), Dil.F("Kurye çalışan maliyeti ({0} kişi: hakedişin %28'i + kişi başı {1})", Couriers.Count, Ft(EmployeeDailyFixed)), ExpenseCategory.Maas);
                foreach (var c in Couriers) if (c.morale < 0.75f) c.morale = Mathf.Min(0.75f, c.morale + 0.01f);
            }
            else if (karma && Couriers.Count > 0)
            {
                long k = KarmaGunlukMaliyet(false);
                int n = CalisanSayisi();
                if (k > 0) EconomyManager.I.Spend(k, Dil.F("Kurye çalışan maliyeti (karma model, {0} çalışan kurye)", n), ExpenseCategory.Maas);
                foreach (var c in Couriers) if (c.calisan && c.morale < 0.75f) c.morale = Mathf.Min(0.75f, c.morale + 0.01f);
            }

            // Yasa: 35. gün duyurulur, 45. gün karar istenir (en az 12 kurye varsa); ertelendiyse vakti gelince yeniden sorulur
            int sirketGunu = GameClock.I.CompanyDay;
            if (lawStage == 1 && Day >= lawDecisionDay) PlatformLaw();
            else if (lawStage == 0 && !lawAnnounced && sirketGunu >= YasaDuyuruGunu && Couriers.Count >= YasaEnAzKurye) YasaDuyurusu();
            else if (lawStage == 0 && lawAnnounced && sirketGunu >= YasaGunu && Couriers.Count >= YasaEnAzKurye) PlatformLaw();

            if (Day >= nextCrisisDay && GameClock.I.CompanyDay >= 25 && !Anlatici.Mola) RollCrisis();
        }

        void OnNewMonth()
        {
            if (GameBootstrap.I == null || !GameBootstrap.I.Started) return;
            if (lawStage == 2 && karma)
            {
                // Denetim: geçen ay tam zamanlı çalışıp hâlâ serbest olan kurye varsa küçük bir risk; sonra onlar da çalışan olur
                int n = Couriers.Count, aciktaKalan = 0;
                foreach (var c in Couriers) if (!c.calisan && TamZamanli(c)) aciktaKalan++;
                long uyum = KarmaAylikUyum(false);
                if (uyum > 0) EconomyManager.I.Spend(uyum, Dil.L("Platform yasası: serbest kuryeler için hukuki uyum (karma model)"), ExpenseCategory.Vergi);
                if (n > 0 && aciktaKalan > 0 && Random.value < 0.12f * aciktaKalan / n * 3f)
                {
                    long fine = Round1000(Mathf.Min(Mathf.Max(500000f, aciktaKalan * (float)KuryeBasiCeza), DenetimTavani()));
                    EconomyManager.I.Spend(fine, Dil.L("Çalışma denetimi cezası (tam zamanlı serbest kurye)"), ExpenseCategory.Vergi);
                    EventManager.I.Push(new GameEvent(Dil.L("Çalışma denetimi: ceza"),
                        Dil.F("Müfettişler {0} kuryenin bu ay tam zamanlı çalıştığı hâlde serbest kaldığını tespit etti. Ceza: {1}. ", aciktaKalan, Ft(fine)) +
                        Dil.L("Karma modelde tam zamanlı kuryeler her ay başında çalışan statüsüne geçer.")));
                }
                int gecen = 0;
                foreach (var c in Couriers)
                    if (!c.calisan && TamZamanli(c)) { c.calisan = true; c.morale = Mathf.Min(1f, c.morale + 0.05f); gecen++; }
                if (gecen > 0)
                    EventManager.I.Notify(Dil.F("Karma model: {0} kurye tam zamanlı çalıştığı için çalışan statüsüne geçti (toplam {1} çalışan kurye).", gecen, CalisanSayisi()));
            }
            if (lawStage == 2 && !employees && !karma && lawMonthlyFee > 0)
            {
                EconomyManager.I.Spend(lawMonthlyFee, Dil.L("Platform yasası: hukuki uyum ve sözleşme denetimi"), ExpenseCategory.Vergi);
                if (Random.value < SerbestDenetimIhtimali())
                {
                    long fine = DenetimCezasi();
                    EconomyManager.I.Spend(fine, Dil.L("Çalışma denetimi cezası (kurye statüsü)"), ExpenseCategory.Vergi);
                    EventManager.I.Push(new GameEvent(Dil.L("Çalışma denetimi: ceza"),
                        Dil.F("Müfettişler bazı kuryelerin fiilen tam zamanlı çalıştığını tespit etti. Ceza: {0}. ", Ft(fine)) +
                        Dil.L("Kuryeleri çalışan statüsüne alırsan bu risk kalkar.")));
                }
            }
        }

        void RollCrisis()
        {
            nextCrisisDay = Day + Anlatici.KrizAraligi();   // olay anlatıcısına göre (Anlatici.cs)
            Anlatici.BuyukOlay();
            int month = GameClock.I.Month;
            var pool = new List<(System.Action run, float w)>();
            // Grev: en az 90 günde bir ve önceki grev anlaşmasının zammı sürerken değil
            // Grev ancak kuryeler gerçekten mutsuzken (ortalama moral %50'nin altı)
            if (Couriers.Count >= 12 && AvgMorale() < Denge.GrevMoralSiniri && Day - lastStrikeDay >= 90 && !HasEffect("grev_zam") && !HasEffect("grev_uzlasma") && !HasEffect("paket_ucret"))
                pool.Add((new System.Action(Strike), (AvgMorale() < 0.6f ? 2.5f : 1f) * (employees ? 0.3f : karma ? 0.65f : 1f)
                                                  * (UpgradeManager.I != null && UpgradeManager.I.InsuranceProgram ? 0.5f : 1f)));
            if (Day - lastOutageDay >= 40)
                pool.Add((new System.Action(Outage), serverUpgraded ? 0.3f : 1f));
            if (Day - lastFuelDay >= 60 && MotorizedCount() >= 3)
                pool.Add((new System.Action(FuelHike), 1f));
            if (month >= 6 && month <= 8 && Day - lastHeatDay >= 20)
                pool.Add((new System.Action(Heatwave), 2f));
            if (pool.Count == 0) return;

            float total = 0f;
            foreach (var p in pool) total += p.w;
            float r = Random.value * total;
            foreach (var p in pool)
            {
                r -= p.w;
                if (r <= 0f) { p.run(); return; }
            }
            pool[pool.Count - 1].run();
        }

        // ================================================================ krizler

        void Strike()
        {
            lastStrikeDay = Day;
            Telemetry.Add("Kriz: kurye grevi");
            EventManager.I.Push(new GameEvent(Dil.L("Kuryeler grev hazırlığında"),
                    Dil.F("Kurye temsilcileri ücretlere %15 zam istiyor (ortalama moral %{0:0}). ", AvgMorale() * 100f) +
                    Dil.L("Kabul edilmezse bugünden itibaren 2 gün grev yapacaklar: kuryelerin çoğu çevrimdışı kalır, siparişler kaçar."))
                .Add(Dil.L("Kabul et: 6 hafta boyunca ücretler +%15 (moral +12)"), () =>
                {
                    AddEffect(new CrisisEffect { id = "grev_zam", title = Dil.L("Grev anlaşması: ücretler +%15"), pay = 1.15f }, 42);
                    AddMorale(0.12f);
                })
                .Add(Dil.L("Uzlaş: 6 hafta +%7 (bir kısmı yine de 1 gün iş bırakabilir)"), () =>
                {
                    AddEffect(new CrisisEffect { id = "grev_uzlasma", title = Dil.L("Grev uzlaşması: ücretler +%7"), pay = 1.07f }, 42);
                    if (Random.value < 0.4f)
                    {
                        AddEffect(new CrisisEffect { id = "grev_kismi", title = Dil.L("Kısmi iş bırakma"), online = 0.6f, offlineReason = Dil.L("İş bırakma eyleminde") }, 1);
                        EventManager.I.Notify(Dil.L("Kuryelerin bir kısmı uzlaşmayı az bulup bugün iş bıraktı."));
                    }
                    else AddMorale(0.05f);
                })
                .Add(Dil.L("Reddet: 2 gün grev (moral −12, itibar düşer)"), () =>
                {
                    AddEffect(new CrisisEffect { id = "grev", title = Dil.L("Kurye grevi"), online = 0.3f, offlineReason = Dil.L("Grevde") }, 2);
                    AddMorale(-0.12f);
                    CompanyProfile.AddReputation(-0.05f);
                }));
        }

        void Outage()
        {
            lastOutageDay = Day;
            outageUntil = GameClock.I.TotalMinutes + 120f;
            Telemetry.Add("Kriz: uygulama çöktü");
            long coupon = Round1000(AvgDailyIncome() * 0.08f);
            long server = Round1000(Mathf.Max(4000000f, AvgDailyIncome() * 2f));
            var ev = new GameEvent(Dil.L("Uygulama çöktü!"),
                Dil.L("Sunucu arızası: 2 saat boyunca yeni sipariş alınamayacak. Yoldaki siparişler teslim edilmeye devam ediyor. ") +
                Dil.L("Müşteriler sosyal medyada şikayet ediyor."));
            ev.Add(Dil.F("Müşterilere özür kuponu gönder (−{0}, itibar korunur)", Ft(coupon)), () =>
                EconomyManager.I.Spend(coupon, Dil.L("Uygulama çökmesi: özür kuponları"), ExpenseCategory.Reklam));
            ev.Add(Dil.L("Sadece duyuru yap (itibar −0,08)"), () => CompanyProfile.AddReputation(-0.08f));
            if (!serverUpgraded)
                ev.Add(Dil.F("Yedekli sunucuya geç (−{0}, ileride çökme çok seyrek)", Ft(server)), () =>
                {
                    EconomyManager.I.Spend(server, Dil.L("Yedekli sunucu altyapısı"), ExpenseCategory.Gelistirme);
                    serverUpgraded = true;
                    CompanyProfile.AddReputation(-0.04f);
                });
            EventManager.I.Push(ev);
        }

        void FuelHike()
        {
            lastFuelDay = Day;
            Telemetry.Add("Kriz: akaryakıt zammı");
            int n = MotorizedCount();
            long card = Round1000(n * 40000f);
            EventManager.I.Push(new GameEvent(Dil.L("Akaryakıt zammı"),
                    Dil.F("Benzinin litresi bir gecede ~%18 arttı. {0} motor ve araba kuryenin masrafı yükseldi; destek alamazlarsa daha az çalışacaklar. ", n) +
                    Dil.L("Bisiklet ve scooter kuryeleri etkilenmiyor."))
                .Add(Dil.L("Yakıt desteği: motor/araba kurye ücretleri 3 hafta +%12"), () =>
                    AddEffect(new CrisisEffect { id = "yakit_destek", title = Dil.L("Yakıt desteği: motor/araba ücretleri +%12"), payMotor = 1.12f }, 21))
                .Add(Dil.F("Tek seferlik yakıt kartı (−{0}, etkisi yarıya iner)", Ft(card)), () =>
                {
                    EconomyManager.I.Spend(card, Dil.L("Kuryelere yakıt kartı"), ExpenseCategory.Diger);
                    AddMorale(0.05f, true);
                    AddEffect(new CrisisEffect { id = "yakit", title = Dil.L("Akaryakıt zammı (yakıt kartı verildi)"), motorOnly = true,
                                                 online = 0.92f, moraleDaily = -0.01f, offlineReason = Dil.L("Benzin pahalı, bugün az çalışıyor") }, 21);
                })
                .Add(Dil.L("Bir şey yapma (3 hafta: daha az çalışırlar, moral düşer)"), () =>
                    AddEffect(new CrisisEffect { id = "yakit", title = Dil.L("Akaryakıt zammı"), motorOnly = true,
                                                 online = 0.8f, moraleDaily = -0.03f, offlineReason = Dil.L("Benzin pahalı, bugün az çalışıyor") }, 21)));
        }

        void Heatwave()
        {
            lastHeatDay = Day;
            Telemetry.Add("Kriz: sıcak dalgası");
            long kits = Round1000(Couriers.Count * 6000f);
            EventManager.I.Push(new GameEvent(Dil.L("Sıcak dalgası"),
                    Dil.L("5 gün boyunca 35°C üstü bekleniyor. İçecek ve dondurma siparişleri artacak (+%15), ") +
                    Dil.L("açıkta çalışan kuryeler çok daha çabuk yorulacak."))
                .Add(Dil.F("Su ve soğutma paketi dağıt (−{0}, yorulma +%15)", Ft(kits)), () =>
                {
                    EconomyManager.I.Spend(kits, Dil.L("Sıcak dalgası: su ve soğutma paketleri"), ExpenseCategory.Ekipman);
                    AddEffect(new CrisisEffect { id = "sicak", title = Dil.L("Sıcak dalgası (soğutma paketi var)"), demand = 1.15f, fatigue = 1.15f }, 5);
                })
                .Add(Dil.L("Sıcak primi: 5 gün ücretler +%8 (daha çok kurye çıkar)"), () =>
                    AddEffect(new CrisisEffect { id = "sicak", title = Dil.L("Sıcak dalgası (sıcak primi)"), demand = 1.15f, fatigue = 1.3f, online = 1.1f, pay = 1.08f }, 5))
                .Add(Dil.L("Bir şey yapma (yorulma +%50, moral düşer)"), () =>
                    AddEffect(new CrisisEffect { id = "sicak", title = Dil.L("Sıcak dalgası"), demand = 1.15f, fatigue = 1.5f, moraleDaily = -0.02f }, 5)));
        }

        /// <summary>35. gün: yasa 10 gün sonra yürürlüğe giriyor (hazırlanmak için).</summary>
        void YasaDuyurusu()
        {
            lawAnnounced = true;
            Telemetry.Add("Kriz: platform yasası duyurusu");
            int n = Couriers.Count, tam = TamZamanliSayisi();
            EventManager.I.Push(new GameEvent(Dil.L("Platform yasası geliyor"),
                Dil.L("AB'nin platform çalışması direktifi (2024/2831) ülkelerin kendi yasalarına aktarılıyor; ülkedeki düzenleme ") +
                Dil.F("{0} gün sonra yürürlüğe giriyor. Uygulama ve algoritmayla yönetilen kurye, aksi kanıtlanana kadar ", YasaGunu - YasaDuyuruGunu) +
                Dil.L("çalışan sayılacak; algoritmanın nasıl iş dağıttığı da kuryelere açıklanmak zorunda.\n\n") +
                Dil.F("Şu an {0} kuryenden {1}'i günde ortalama {2:0} saatten fazla çevrimiçi: yasa en çok bunları ilgilendiriyor. ", n, tam, TamZamanSaat) +
                Dil.L("Karar günü üç yol olacak: hepsini çalışan yapmak, sadece tam zamanlıları çalışan yapmak (karma model) ya da serbest ") +
                Dil.L("kalıp denetim riskini göze almak.")));
        }

        void PlatformLaw()
        {
            Telemetry.Add("Kriz: platform yasası");
            int n = Couriers.Count;
            int tam = TamZamanliSayisi();
            long daily = EmployeeDailyCost(n);
            long karmaGunluk = KarmaGunlukMaliyet(true);
            long karmaAylik = KarmaAylikUyum(true);
            long monthly = SerbestAylikUyum(n);
            float risk = SerbestDenetimIhtimali();
            long fine = DenetimCezasi();
            long lawyer = Round1000(Mathf.Max(1500000f, AvgDailyIncome() * 0.5f));
            var ev = new GameEvent(Dil.L("Platform Çalışanları Yasası"),
                Dil.L("AB'nin platform çalışması direktifi ülkede yürürlüğe girdi: uygulama ve algoritmayla yönetilen kuryeler ") +
                Dil.L("artık çalışan sayılabilir. Şirketin kurye modelini seçmesi gerekiyor. Bu karar kalıcıdır.\n\n") +
                Dil.F("• Hepsi çalışan: kurye hakedişlerinin %{0:0}'i kadar işveren maliyeti + kurye başına günde {1} ", EmployeeCostShare * 100f, Ft(EmployeeDailyFixed)) +
                Dil.F("(şu an {0} kurye → günde ~{1}). Moral artar, kurye işi zor bırakır, rakip kuryelerini ayartamaz, grev ihtimali düşer.\n", n, Ft(daily)) +
                Dil.F("• Karma model: günde {0:0} saatten fazla çalışan {1} tam zamanlı kurye çalışan olur (günde ~{2}), ", TamZamanSaat, tam, Ft(karmaGunluk)) +
                Dil.F("yarı zamanlılar serbest kalır (ayda {0} uyum gideri). Her ay başında yeni tam zamanlılar da çalışan olur. ", Ft(karmaAylik)) +
                Dil.L("Çalışan kuryeler daha mutlu ve sadık; diğerleri eskisi gibi.\n") +
                Dil.F("• Hepsi serbest: her ay {0} hukuki uyum gideri ve her ay %{1:0} ihtimalle ~{2} denetim cezası ", Ft(monthly), risk * 100f, Ft(fine)) +
                Dil.F("(tam zamanlı kurye çoğaldıkça risk ve ceza artar: serbest tutulan her tam zamanlı kurye için {0} geriye dönük prim ve ceza).", Ft(KuryeBasiCeza)));
            ev.Add(Dil.F("Bütün kuryeleri çalışan statüsüne al (günde ~{0})", Ft(daily)), () =>
            {
                lawStage = 2; employees = true; karma = false;
                AddMorale(0.15f);
                EventManager.I.Notify(Dil.L("Kuryelerin artık çalışan statüsünde. Günlük işveren maliyeti giderlerde 'Personel maaşları' altında."));
            });
            ev.Add(Dil.F("Karma model: {0} tam zamanlı kuryeyi çalışan yap (günde ~{1}, ayda {2} uyum)", tam, Ft(karmaGunluk), Ft(karmaAylik)), () =>
            {
                lawStage = 2; employees = false; karma = true; lawMonthlyFee = 0;
                foreach (var c in Couriers)
                    if (TamZamanli(c)) { c.calisan = true; c.morale = Mathf.Min(1f, c.morale + 0.12f); }
                Telemetry.Add("Platform yasası: karma model");
                EventManager.I.Notify(Dil.F("Karma model: {0} tam zamanlı kurye çalışan statüsüne geçti. Yarı zamanlılar serbest kaldı.", CalisanSayisi()));
            });
            ev.Add(Dil.F("Serbest çalışan kalsın (her ay −{0}, denetim riski %{1:0})", Ft(monthly), risk * 100f), () =>
            {
                lawStage = 2; employees = false; karma = false; lawMonthlyFee = monthly;
                AddMorale(-0.04f);
            });
            if (lawStage == 0)
                ev.Add(Dil.F("Avukat tut, kararı 90 gün ertele (−{0})", Ft(lawyer)), () =>
                {
                    EconomyManager.I.Spend(lawyer, Dil.L("Platform yasası: hukuk danışmanlığı"), ExpenseCategory.Diger);
                    lawStage = 1; lawDecisionDay = Day + 90;
                });
            EventManager.I.Push(ev);
        }

        /// <summary>Hata ayıklama raporu ve Rakip penceresi için.</summary>
        public string StatusText
        {
            get
            {
                var parts = new List<string>();
                foreach (var e in Effects) parts.Add(Dil.F("{0} ({1} gün): {2}", e.title, DaysLeft(e), EffectText(e)));
                if (OrdersBlocked) parts.Add(Dil.F("Uygulama çökmüş: {0:0} dk daha sipariş yok", OutageMinutesLeft));
                parts.Add(employees ? Dil.L("Kurye modeli: çalışan statüsü") :
                          karma ? Dil.F("Kurye modeli: karma ({0} çalışan, {1} serbest)", CalisanSayisi(), Couriers.Count - CalisanSayisi()) :
                          lawStage == 2 ? Dil.F("Kurye modeli: serbest çalışan (aylık uyum {0})", Ft(lawMonthlyFee)) :
                          lawStage == 1 ? Dil.F("Platform yasası ertelendi ({0})", GameClock.I.DateOf(lawDecisionDay)) : Dil.L("Kurye modeli: serbest çalışan"));
                parts.Add(serverUpgraded ? Dil.L("Sunucu: yedekli") : Dil.L("Sunucu: tek"));
                parts.Add(Dil.F("Sonraki kriz en erken: {0}", GameClock.I.DateOf(nextCrisisDay)));
                return string.Join("\n", parts);
            }
        }
    }
}
