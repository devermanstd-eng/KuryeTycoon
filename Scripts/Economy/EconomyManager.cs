using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>Teslimat dışı giderlerin türü (Finans'ta ayrı gösterilir).</summary>
    public enum ExpenseCategory { Kira, Ekipman, Sozlesme, Bolge, Iade, Kaza, Reklam, Diger, Vergi, Maas, Gelistirme, Stok, Isletme }   // yenisi sona

    public class PeriodStats
    {
        static string[] _CategoryNames_d; static int _CategoryNames_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
        public static string[] CategoryNames => Dil.Kur(ref _CategoryNames_d, ref _CategoryNames_s, () => new string[] { Dil.L("Ofis kirası"), Dil.L("Ekipman"), Dil.L("Sözleşmeler"), Dil.L("Yeni bölge"), Dil.L("İade / tazminat"), Dil.L("Kaza desteği"), Dil.L("Reklam"), Dil.L("Diğer"), Dil.L("Vergi ve harçlar"), Dil.L("Personel maaşları"), Dil.L("Geliştirmeler"), Dil.L("Market stoku"),
              Dil.L("İşletme giderleri") });

        public long commission;     // dükkan komisyonları
        public long fees;           // müşteriden alınan teslimat ücretleri
        public long otherIncome;    // kurye kesintileri vb.
        public long courierPay;     // kurye ödemeleri (paket + km + bonus)
        public long boosts;         // boost ödemeleri (kârdan)
        public long rewards;        // haftalık / aylık hedef ödülleri (kârdan)
        public readonly long[] byCategory = new long[13];   // ExpenseCategory sayısı (eski kayıtlar 12: eksik kalem 0)
        public long penalties;      // vergi cezası/faizi (vergiden düşülmez)
        public long payoutsPaid;    // kuryelerin hesabına yatan (hakediş ödemesi)
        public long cashCollected;  // kuryelerden tahsil edilen nakit (offload)
        public int cashOrders;      // nakit ödemeli sipariş sayısı
        public long loanPaid;       // aile borcuna ödenen (gider değil)
        public long depositNet;     // alınan − iade edilen depozito (gelir değil)
        public int deliveries;
        public long sermaye;        // yatırımcıdan alınan sermaye (gelir değil, vergilenmez)
        public long yatirimHarcama; // giderlerin içinde: tek seferlik alımlar (geliştirme, bölge, sözleşme, ağaç, mağaza)

        public long OtherExpenses
        {
            get
            {
                long s = 0;
                foreach (var v in byCategory) s += v;
                return s;
            }
        }

        public long Income => commission + fees + otherIncome;
        public long Expenses => courierPay + boosts + rewards + OtherExpenses;
        /// <summary>Teslimatlardan kalan: komisyon + teslimat ücreti − kurye − boost.</summary>
        public long DeliveryProfit => commission + fees - courierPay - boosts;
        /// <summary>Vergilendirilebilir kâr (giderler düşülmüş, cezalar hariç).</summary>
        public long Profit => Income - Expenses;

        /// <summary>Başka bir dönemin rakamlarını bu döneme ekler (günler → hafta).</summary>
        public void Add(PeriodStats o)
        {
            commission += o.commission; fees += o.fees; otherIncome += o.otherIncome;
            courierPay += o.courierPay; boosts += o.boosts; rewards += o.rewards;
            for (int i = 0; i < byCategory.Length; i++) byCategory[i] += o.byCategory[i];
            penalties += o.penalties; loanPaid += o.loanPaid; depositNet += o.depositNet;
            payoutsPaid += o.payoutsPaid; cashCollected += o.cashCollected; cashOrders += o.cashOrders;
            deliveries += o.deliveries; sermaye += o.sermaye; yatirimHarcama += o.yatirimHarcama;
        }
    }

    /// <summary>
    /// Para, fiyatlandırma, kurye ödemeleri, yıl içindeki sürpriz vergiler ve yıl sonu vergisi.
    ///
    /// Kurye ödemesi = paket başı ücret + km başı ücret × km + ek ücret + bonus
    /// Şirket geliri = sepet × komisyon + teslimat ücreti
    /// Net kâr       = şirket geliri − kurye ödemesi − boost
    /// Teslimat ücreti, en pahalı kuryeye bile verilse min. kâr kalacak şekilde hesaplanır.
    /// </summary>
    public class EconomyManager : MonoBehaviour
    {
        public static EconomyManager I { get; private set; }

        [Header("Kasa")]
        public long money = 300000;
        public long taxDebt;
        /// <summary>Kuryelerden alınan ekipman depozitoları (gelir değil, iade borcu).</summary>
        public long depositsHeld;

        [Header("Fiyatlandırma (müşteriden)")]
        public int baseFee = 590;
        public int feePerKm = 150;
        public int minProfit = 300;
        [Tooltip("Atamada sipariş başı en az bu kadar kâr kalmalı; daha azını bırakan kuryeye atanmaz")]
        public int minAssignProfit = 150;
        [Tooltip("Bu kadar dakika bekleyen siparişte atama için kâr şartı 0'a iner (iptal olmasın)")]
        public float relaxAfterMinutes = 15f;

        /// <summary>Bu sipariş için atamada şart koşulan en düşük kâr.</summary>
        public int RequiredAssignProfit(Order o) =>
            GameClock.I.TotalMinutes - o.createdAt >= relaxAfterMinutes ? 0 : minAssignProfit;

        [Header("Kurye bonusları")]
        public float bonusMultiplier = 1f;
        public int nightBonus = 200;
        public int rushBonus = 100;

        [Header("Vergi")]
        [Range(0f, 0.5f)] public float taxRate = 0.15f;
        [Tooltip("Yıl içinde sürpriz vergi/harç kaç günde bir çıkar (en az–en çok)")]
        public int surpriseMinDays = 6;
        public int surpriseMaxDays = 16;

        [Header("Sabit giderler")]
        public int officeRentPerDay = 4000;

        [Header("Gün sonu raporu")]
        public bool showDailyReport = true;
        public bool showWeeklyReport = true;
        public string LastWeeklyReport = "";
        public string LastWeeklyReportTitle = "";

        // Haftalık rapor için biriken veriler
        PeriodStats week = new PeriodStats();
        int weekStartDay = -1;
        int weekBatched, weekCancelled, weekLost, weekHeavyLost, weekCancelledRejected, weekBusyLost;
        readonly int[] weekCancelByHour = new int[24];
        float repAtWeekStart = -1f;
        long cashAtWeekStart = long.MinValue;
        long lastWeekNet = long.MinValue;
        readonly List<(string date, int deliveries, long net)> weekDays = new List<(string, int, long)>();
        public string LastDailyReport = "";
        public string LastDailyReportTitle = "";

        /// <summary>u171: ilk 14 günden sonra gün sonu raporu pencere açmaz, haber akışına bir satır düşer; satıra tıklayınca bu kart açılır.
        /// (120 günlük bot testinde rapor 98 kez oyunu durdurup pencere açmıştı.) Kayda girmez: yüklemeden sonra Finans > "Dünün raporu".</summary>
        [System.NonSerialized] public GameEvent SonRaporKarti;
        /// <summary>Haber akışındaki rapor satırının başı (dil değişince de tanınsın diye o anki dilde kurulur).</summary>
        public string RaporSatiriBasi => Dil.L("Gün sonu raporu hazır");
        public const int RaporPencereGunu = 14;
        long cashAtLastReport = long.MinValue;

        /// <summary>Oyun başında kasa işaretlerini ayarlar (rapordaki "dünden/hafta başından" farkları için).</summary>
        public void InitCashMarkers()
        {
            cashAtLastReport = money;
            cashAtWeekStart = money;
        }
        public long bankruptcyLimit = -200000;

        [System.NonSerialized] public PeriodStats Year = new PeriodStats();
        [System.NonSerialized] public PeriodStats Today = new PeriodStats();
        [System.NonSerialized] public PeriodStats Yesterday;
        public string LastTaxSummary = "";
        public readonly List<string> Ledger = new List<string>();

        bool bankrupt;

        static string Ft(long v) => GameData.Ft(v);

        void Awake() { I = this; }

        void Start()
        {
            GameClock.I.OnNewDay += OnNewDay;
            GameClock.I.OnNewYear += OnNewYear;
            GameClock.I.OnNewMonth += GeciciVergiZamani;
        }

        // ---------- Kurye ödemeleri ----------

        public int TimeBonus()
        {
            int h = GameClock.I.Hour;
            if (h >= 22 || h < 6) return nightBonus;
            if ((h >= 11 && h < 14) || (h >= 18 && h < 21)) return rushBonus;
            return 0;
        }

        public int CurrentBonus => Mathf.RoundToInt((WeatherSystem.I.WeatherBonus + TimeBonus()) * bonusMultiplier);

        /// <summary>Kurye ücret tarifesi: sabit + km + bonus. Müşteri ücreti ve atama kârlılık kontrolü buna göre yapılır.</summary>
        public int PayFor(VehicleDef v, int tiles) =>
            v.basePay + Mathf.RoundToInt(v.payPerKm * GameData.Km(tiles)) + CurrentBonus;

        /// <summary>
        /// Kuryeye gerçekten ödenen: tarife × kriz kararlarındaki zam (grev anlaşması, yakıt desteği, rakibe karşı zam).
        /// Zam şirketin kârından çıkar; müşteri ücretine ve atama kararına yansımaz (yoksa siparişler pahalanıp kaçıyor, atanamıyordu).
        /// </summary>
        public int CourierPayActual(Courier c, int tiles)
        {
            var v = c.V;
            int bonus = CurrentBonus;
            return Mathf.RoundToInt((PayFor(v, tiles) - bonus) * CrisisManager.PayMultiplier(v)) + bonus;
        }

        /// <summary>Bu kuryeye bu mesafe için şu an ödenecek tutar (boost hariç).</summary>
        public int CourierPay(Courier c, int tiles) => PayFor(c.V, tiles);

        public int ProfitIf(Order o, Courier c) => o.CompanyIncome + o.aboneUcreti - CourierPay(c, o.distance);   // abone ücretini üyelik karşılar

        /// <summary>
        /// Bu ağırlığı taşıyabilen kuryeler arasında en pahalısının bu mesafe için ücreti.
        /// Ekipte taşıyabilen kurye yoksa, taşıyabilecek en ucuz araç tipine göre hesaplanır.
        /// </summary>
        public int MaxCourierPay(int tiles, float weightKg)
        {
            int max = 0;
            foreach (var c in CourierManager.I.Couriers)
                if (c.CanCarry(weightKg) && c.V.Ulasir(tiles)) max = Mathf.Max(max, CourierPay(c, tiles));
            if (max == 0)
            {
                foreach (var v in GameData.Vehicles)
                    if (weightKg <= v.maxWeightKg && v.Ulasir(tiles)) { max = PayFor(v, tiles); break; }
            }
            return max;
        }

        /// <summary>Ekipte bu ağırlığı taşıyabilecek kurye var mı?</summary>
        public static bool AnyoneCanCarry(float weightKg)
        {
            foreach (var c in CourierManager.I.Couriers) if (c.CanCarry(weightKg)) return true;
            return false;
        }

        /// <summary>Ekipte bu ağırlığı taşıyıp bu mesafeye (kare cinsinden yol) gidebilecek kurye var mı (araç menzili).</summary>
        public static bool AnyoneCanReach(float weightKg, int tiles)
        {
            foreach (var c in CourierManager.I.Couriers) if (c.CanCarry(weightKg) && c.V.Ulasir(tiles)) return true;
            return false;
        }

        /// <summary>
        /// Siparişi büyük ihtimalle götürecek kuryenin ücreti: bu ağırlığı taşıyabilen ve şu an müsait
        /// olan en ucuz kurye. Müsait kimse yoksa ekipte taşıyabilen en ucuz kurye; o da yoksa en ucuz uygun araç tipi.
        /// Böylece ekipteki pahalı (arabalı) kurye sadece ağır siparişlerin fiyatını etkiler.
        /// </summary>
        public int ExpectedCourierPay(int tiles, float weightKg)
        {
            int best = int.MaxValue;
            foreach (var c in CourierManager.I.Couriers)
                if (c.CanCarry(weightKg) && c.V.Ulasir(tiles) && c.CanTakeMore) best = Mathf.Min(best, CourierPay(c, tiles));
            if (best == int.MaxValue)
                foreach (var c in CourierManager.I.Couriers)
                    if (c.CanCarry(weightKg) && c.V.Ulasir(tiles)) best = Mathf.Min(best, CourierPay(c, tiles));
            if (best == int.MaxValue)
                foreach (var v in GameData.Vehicles)
                    if (weightKg <= v.maxWeightKg && v.Ulasir(tiles)) best = Mathf.Min(best, PayFor(v, tiles));
            return best == int.MaxValue ? 0 : best;
        }

        /// <summary>Teslimat ücretinin dökümü (sipariş kartında gösterilir).</summary>
        public struct FeeQuote
        {
            public int basePart;   // taban ücret
            public int kmPart;     // km başı × mesafe
            public int weather;    // kötü hava ücreti (yoksa 0)
            public int extra;      // kurye ücretini karşılamak için gereken ek (yoksa 0)
            public int Total => basePart + kmPart + weather + extra;
        }

        /// <summary>
        /// Müşteriden alınacak teslimat ücreti:
        /// taban + km ücreti × km; bu, muhtemel kuryenin ücreti + min. kâr − komisyonu karşılamıyorsa fark "ek" olarak eklenir.
        /// Zararına iş kuralı ayrıca atama anında korunur (kâr bırakmayan kuryeye atanmaz).
        /// </summary>
        public FeeQuote QuoteFee(int commissionIncome, int tiles, float weightKg)
        {
            var q = new FeeQuote
            {
                basePart = baseFee,
                kmPart = Mathf.RoundToInt(feePerKm * GameData.Km(tiles)),
                weather = WeatherSystem.I != null ? WeatherSystem.I.CustomerSurcharge : 0
            };
            int required = ExpectedCourierPay(tiles, weightKg) + minProfit - commissionIncome;
            int normal = q.basePart + q.kmPart + q.weather;
            if (required > normal) q.extra = GameData.CeilTo10(required - normal);
            return q;
        }

        public int QuoteDeliveryFee(int commissionIncome, int tiles, float weightKg) =>
            QuoteFee(commissionIncome, tiles, weightKg).Total;

        public void RegisterDelivery(Order o)
        {
            // Kurye ücreti hemen ödenmez, kuryenin hesabına yazılır (kesim gününde ödenir).
            // u83: kurucu (oyuncu) teslim ettiyse kurye payı ve boost şirkette kalır, nakit doğrudan kasaya girer.
            bool kurucu = o.courier != null && o.courier.kurucu;
            if (o.cashPay && (!Sade.NakitBorcu || kurucu))
            {
                // Sade: nakit doğrudan şirket kasasına sayılır. Müşteriye ulaşılamadıysa para alınamamıştır.
                money += o.keptByCourier ? o.CompanyIncome - o.CashAmount : o.CompanyIncome;
                if (!o.keptByCourier)
                {
                    o.courier.cashOrders++;
                    o.courier.cashTakenTotal += o.CashAmount;
                }
                Today.cashOrders++;
            }
            else if (o.cashPay)
            {
                // Nakit: müşteri parayı kuryeye verdi. Şirket dükkana sepeti kendi cebinden öder,
                // kuryeden nakdi sonra (keep cash / offload) tahsil eder.
                money += o.CompanyIncome - o.CashAmount;
                if (!o.keptByCourier)
                {
                    o.courier.cashHeld += o.CashAmount;
                    o.courier.cashOrders++;
                    o.courier.cashTakenTotal += o.CashAmount;
                }
                Today.cashOrders++;
            }
            else money += o.CompanyIncome;
            foreach (var s in new[] { Year, Today })
            {
                s.commission += o.commissionIncome;
                s.fees += o.deliveryFee;
                if (!kurucu)
                {
                    s.courierPay += o.courierPay;
                    s.boosts += o.boostPay;
                }
                s.deliveries++;
            }
            if (o.courier != null && !kurucu) o.courier.Earn(o.courierPay + o.boostPay);   // robot teslimatında kurye yok
            if (o.boostPay > 0 && !kurucu) CampaignManager.I.RegisterBoostPaid(o.boostPay);

            int profit = o.Profit;
            string boost = o.boostPay > 0 ? Dil.F(", boost {0}", Ft(o.boostPay)) : "";
            Log(Dil.F("#{0} teslim ({1}): gelir {2}, kurye {3}{4}, kâr {5}", o.id, GameData.KmText(o.distance), Ft(o.CompanyIncome), Ft(o.courierPay), boost, Ft(profit)));
            OzelSiparisler.Teslim(o);   // u80: özel sipariş geç kaldıysa ek ücret iadesi
            CheckBankruptcy();
        }

        // ---------- Para hareketleri ----------

        /// <summary>
        /// Serbest kasa: kasadaki paranın kuryelere ait olan kısmı (hesaplarındaki ve yatacak hakedişler) düşülür,
        /// kuryelerin elindeki şirket nakdi eklenir. Yatırım ve harcamalar bu paradan yapılmalı.
        /// </summary>
        public long FreeCash => money - TotalCourierBalances - TotalPendingPayouts + TotalCashHeld;

        /// <summary>İsteğe bağlı harcamalar (geliştirme, ekipman, sözleşme, bölge, reklam): serbest kasa yetmezse yapılmaz.</summary>
        public bool TrySpend(long amount, string label, ExpenseCategory category = ExpenseCategory.Diger)
        {
            if (FreeCash < amount)
            {
                EventManager.I.Notify(Dil.F("Yapılamadı: {0} ({1}). Serbest kasa {2} — kasadaki paranın ", label, Ft(amount), Ft(FreeCash)) +
                                      Dil.F("{0}'ı kuryelerin hakedişi, onlara ödenecek.", Ft(money - FreeCash)));
                return false;
            }
            Spend(amount, label, category);
            return true;
        }

        /// <summary>
        /// Tek seferlik alım (geliştirme seviyesi, bölge, sözleşme, ağaç düğümü, mağaza): gider olarak yazılır ve vergiden düşer,
        /// ama ayrıca işaretlenir; şirket değeri ve "ortalama kâr" göstergesi bunu saymaz (büyük alım değeri çökertmesin).
        /// </summary>
        public bool TrySpendYatirim(long amount, string label, ExpenseCategory category)
        {
            if (!TrySpend(amount, label, category)) return false;
            Year.yatirimHarcama += amount;
            Today.yatirimHarcama += amount;
            GameSounds.Play(Sfx.SatinAl);   // u162: "ka-çing"
            return true;
        }

        /// <summary>Yatırımcıdan alınan sermaye: kasaya girer ama gelir değildir, vergilenmez, kâra yazılmaz.</summary>
        public void AddSermaye(long amount, string label)
        {
            money += amount;
            Year.sermaye += amount;
            Today.sermaye += amount;
            Log(Dil.F("+{0} {1} (sermaye)", Ft(amount), label));
        }

        public void Spend(long amount, string label, ExpenseCategory category = ExpenseCategory.Diger)
        {
            if (biriktir && Faturalar.I != null && amount > 0)
            {
                // u126: kuruluş borcu bittikten sonra gecelik sabit giderler (kira, abonelik, işletme kalemleri) bugünün giderine yazılır
                // (kâr, vergi, raporlar aynı) ama kasadan şimdi çıkmaz: haftalık işletme faturasında birikir (Faturalar.GiderBiriktir)
                Year.byCategory[(int)category] += amount;
                Today.byCategory[(int)category] += amount;
                Log(Dil.F("{0} {1} (işletme faturasına)", Ft(amount), label));
                Faturalar.I.GiderBiriktir(amount, label);
                return;
            }
            money -= amount;
            Year.byCategory[(int)category] += amount;
            Today.byCategory[(int)category] += amount;
            Log($"−{Ft(amount)} {label}");
            CheckBankruptcy();
        }

        /// <summary>Haftalık / aylık hedef ödülü. Kârdan ödenir.</summary>
        /// <summary>Hedef ödülü: gider olarak yazılır, kuryenin hesabına eklenir (kesimde ödenir).</summary>
        public void SpendCampaign(long amount, string label)
        {
            Year.rewards += amount;
            Today.rewards += amount;
            Log($"−{Ft(amount)} {label}");
            CheckBankruptcy();
        }

        // ---------- Ekipman depozitosu (gelir sayılmaz, vergilendirilmez) ----------

        public void CollectDeposit(Courier c)
        {
            if (c.depositPaid) return;
            c.depositPaid = true;
            c.depositDay = GameClock.I.Day;
            c.AddInbox(Dil.F("Ekipman depozitosu {0} hesabından kesildi. Ekipmanı iade edince geri ödenir.", Ft(GameData.DepositAmount)));
            c.balance -= GameData.DepositAmount;          // kuryenin hesabından kesilir
            Today.depositNet += GameData.DepositAmount;
            depositsHeld += GameData.DepositAmount;
            Log(Dil.F("+{0} ekipman depozitosu: {1} (iade borcu)", Ft(GameData.DepositAmount), c.courierName));
            EventManager.I.Notify(Dil.F("{0} {1} kazanca ulaştı, {2} ekipman depozitosu kesildi.", c.courierName, Ft(GameData.DepositThreshold), Ft(GameData.DepositAmount)));
        }

        public void RefundDeposit(Courier c)
        {
            money -= GameData.DepositAmount;
            Today.depositNet -= GameData.DepositAmount;
            depositsHeld -= GameData.DepositAmount;
            Log(Dil.F("−{0} depozito iadesi: {1}", Ft(GameData.DepositAmount), c.courierName));
            CheckBankruptcy();
        }

        /// <summary>Kuryenin kesilmemiş ekipman depozitosunu hesabındaki kazançtan keser (yettiği kadar).</summary>
        public void CollectGearDeposit(Courier c)
        {
            long amt = System.Math.Min(c.depositOwed, c.balance);
            if (amt <= 0) return;
            c.balance -= amt;
            c.depositOwed -= amt;
            c.depositPaidTotal += amt;
            if (c.depositDay < 0) c.depositDay = GameClock.I.Day;
            Today.depositNet += amt;
            depositsHeld += amt;
            Log(Dil.F("+{0} ekipman depozitosu: {1} (iade borcu)", Ft(amt), c.courierName));
            c.AddInbox(Dil.F("Ekipman depozitosu: {0} kazancından kesildi", Ft(amt)) + (c.depositOwed > 0 ? Dil.F(", kalan {0}.", Ft(c.depositOwed)) : Dil.L(". Depozito tamamlandı.")));
        }

        /// <summary>Ekipmanı iade eden kuryeye kesilmiş depozitosu geri ödenir.</summary>
        public void RefundGearDeposit(Courier c)
        {
            long amt = c.depositPaidTotal;
            if (amt <= 0) return;
            money -= amt;
            Today.depositNet -= amt;
            depositsHeld -= amt;
            c.depositPaidTotal = 0;
            Log(Dil.F("−{0} depozito iadesi: {1}", Ft(amt), c.courierName));
        }

        /// <summary>Ekipmanı iade etmeyen kuryenin kesilmiş depozitosu şirkete gelir olarak kalır.</summary>
        public void KeepGearDeposit(Courier c)
        {
            long amt = c.depositPaidTotal;
            if (amt <= 0) return;
            depositsHeld -= amt;
            Year.otherIncome += amt;
            Today.otherIncome += amt;
            c.depositPaidTotal = 0;
            Log(Dil.F("İade edilmeyen ekipman: {0} depozitosu gelire geçti ({1})", c.courierName, Ft(amt)));
        }

        /// <summary>Ekipmanı iade etmeyen kuryenin depozitosu şirkete gelir olarak kalır.</summary>
        public void KeepDeposit(Courier c)
        {
            depositsHeld -= GameData.DepositAmount;
            Year.otherIncome += GameData.DepositAmount;
            Today.otherIncome += GameData.DepositAmount;
            Log(Dil.F("İade edilmeyen ekipman: {0} depozitosu gelire geçti ({1})", c.courierName, Ft(GameData.DepositAmount)));
        }

        // ---------- Kurye hesapları: kesim, erken ödeme, nakit ----------

        public class Payout
        {
            public Courier courier;
            public string courierName;
            public long amount;
            public int payDay;
            public bool early;
        }

        public readonly List<Payout> Payouts = new List<Payout>();

        public long TotalCourierBalances
        {
            get { long s = 0; foreach (var c in CourierManager.I.Couriers) s += c.balance; return s; }
        }
        public long TotalPendingPayouts
        {
            get { long s = 0; foreach (var p in Payouts) s += p.amount; return s; }
        }
        public long TotalCashHeld
        {
            get { long s = 0; foreach (var c in CourierManager.I.Couriers) s += c.cashHeld; return s; }
        }

        /// <summary>Sıradaki hesap kesimi (15'i veya ayın son günü).</summary>
        public string NextCutText
        {
            get
            {
                var clock = GameClock.I;
                int d = clock.Day;
                while (clock.DayOfMonthOf(d) != 15 && !clock.IsLastDayOfMonth(d)) d++;
                return clock.DateOf(d);
            }
        }

        void SchedulePayout(Courier c, long amount, bool early)
        {
            var clock = GameClock.I;
            int days = early ? Random.Range(2, 4) : Random.Range(1, 3);
            Payouts.Add(new Payout { courier = c, courierName = c.courierName, amount = amount, early = early,
                                     payDay = clock.AddBusinessDays(clock.Day, days) });
            c.pendingPayout += amount;
        }

        /// <summary>Ayın 15'i ve son günü gece: hesaplar kesilir, 1–2 iş günü içinde yatar.</summary>
        void CutPayPeriod()
        {
            long total = 0;
            int n = 0;
            foreach (var c in CourierManager.I.Couriers)
            {
                if (c.balance <= 0) continue;
                SchedulePayout(c, c.balance, false);
                PlatformDuyurulari.HesapKesildi(c, c.balance);
                total += c.balance;
                c.balance = 0;
                n++;
            }
            if (n > 0)
            {
                Log(Dil.F("Hesap kesimi: {0} kurye, {1} (1–2 iş günü içinde ödenecek)", n, Ft(total)));
                EventManager.I.Notify(Dil.F("Kurye hesapları kesildi: {0} kurye, toplam {1}. 1–2 iş günü içinde hesaplarına yatacak.", n, Ft(total)));
            }
        }

        public void RequestEarlyPayout(Courier c)
        {
            long amount = (long)(c.balance * Courier.EarlyPayoutShare) / 10 * 10;
            if (amount <= 0) return;
            c.balance -= amount;
            c.earlyPayouts++;
            c.AddInbox(Dil.F("Erken ödeme talebin alındı: {0} (2–3 iş günü).", Ft(amount)));
            c.earlyPayoutTotal += amount;
            SchedulePayout(c, amount, true);
            EventManager.I.Notify(Dil.F("{0} erken ödeme istedi: {1} (hesabının %80'i, 2–3 iş günü içinde).", c.ShortName, Ft(amount)));
        }

        void ProcessPayouts()
        {
            int today = GameClock.I.Day;
            long total = 0;
            int n = 0;
            for (int i = Payouts.Count - 1; i >= 0; i--)
            {
                var p = Payouts[i];
                if (p.payDay > today) continue;
                PayOut(p);
                total += p.amount;
                n++;
                Payouts.RemoveAt(i);
            }
            if (n > 0) EventManager.I.NotifyQuiet(Dil.F("Kuryelerin hesabına {0} yatırıldı ({1} ödeme).", Ft(total), n));
        }

        void PayOut(Payout p)
        {
            money -= p.amount;
            Year.payoutsPaid += p.amount;
            Today.payoutsPaid += p.amount;
            if (p.courier != null) p.courier.OnPaid(p.amount);
            Log(Dil.F("−{0} kurye ödemesi{1}: {2}", Ft(p.amount), (p.early ? Dil.L(" (erken)") : ""), p.courierName));
            CheckBankruptcy();
        }

        /// <summary>Keep cash: kuryedeki nakit, hesabındaki parayla mahsup edilir (kasa değişmez).</summary>
        public void KeepCash(Courier c, long amount)
        {
            c.balance -= amount;
            c.cashHeld -= amount;
            c.keepCashTotal += amount;
            Log(Dil.F("Keep cash: {0} {1} nakdi hesabından mahsup etti", c.courierName, Ft(amount)));
        }

        /// <summary>Offload: kurye nakdi kendi kartıyla şirkete öder.</summary>
        public void Offload(Courier c, long amount)
        {
            if (amount <= 0) return;
            c.cashHeld -= amount;
            c.offloadTotal += amount;
            money += amount;
            Year.cashCollected += amount;
            Today.cashCollected += amount;
            Log(Dil.F("+{0} offload: {1} nakit borcunu ödedi", Ft(amount), c.courierName));
        }

        /// <summary>Ayrılan kurye: nakit mahsup/tahsil, bekleyen ve kalan hakedişler hemen ödenir.</summary>
        public void FinalSettlement(Courier c)
        {
            long net = System.Math.Min(c.cashHeld, System.Math.Max(0L, c.balance));
            if (net > 0) KeepCash(c, net);
            if (c.cashHeld > 0) Offload(c, c.cashHeld);
            for (int i = Payouts.Count - 1; i >= 0; i--)
                if (Payouts[i].courier == c) { PayOut(Payouts[i]); Payouts.RemoveAt(i); }
            if (c.balance > 0)
            {
                PayOut(new Payout { courier = c, courierName = c.courierName, amount = c.balance });
                c.balance = 0;
            }
        }

        // ---------- Kayıt ----------
        // Sadece oyunun durumu ve oyuncunun Ayarlar'dan değiştirdikleri kaydedilir; denge sabitleri
        // (kira, kredi tutarı, iflas sınırı...) koddaki güncel değerden gelir.

        public EconomySave CaptureSave(List<Courier> couriers)
        {
            var s = new EconomySave
            {
                money = money, taxDebt = taxDebt, depositsHeld = depositsHeld,
                baseFee = baseFee, feePerKm = feePerKm, minProfit = minProfit, minAssignProfit = minAssignProfit,
                bonusMultiplier = bonusMultiplier, showDailyReport = showDailyReport, showWeeklyReport = showWeeklyReport,
                lastDailyReport = LastDailyReport, lastDailyReportTitle = LastDailyReportTitle,
                lastWeeklyReport = LastWeeklyReport, lastWeeklyReportTitle = LastWeeklyReportTitle, lastTaxSummary = LastTaxSummary,
                year = SaveSystem.ToSave(Year), today = SaveSystem.ToSave(Today), week = SaveSystem.ToSave(week),
                weekStartDay = weekStartDay, weekBatched = weekBatched, weekCancelled = weekCancelled, weekLost = weekLost,
                weekHeavyLost = weekHeavyLost, weekCancelledRejected = weekCancelledRejected, weekBusyLost = weekBusyLost,
                weekCancelByHour = (int[])weekCancelByHour.Clone(), repAtWeekStart = repAtWeekStart,
                cashAtWeekStart = cashAtWeekStart, lastWeekNet = lastWeekNet, cashAtLastReport = cashAtLastReport,
                nextSurpriseDay = nextSurpriseDay, localTaxPaidThisYear = localTaxPaidThisYear, geciciVergiOdenen = geciciVergiOdenen,
                bankLoanRemaining = bankLoanRemaining, bankLoanDaily = bankLoanDaily, emergencyLoanUsed = emergencyLoanUsed,
                crisisWarned = crisisWarned, bankrupt = bankrupt, daysUnderLimit = daysUnderLimit,
                insurancePlan = insurancePlan, insurancePlanChangeDay = insurancePlanChangeDay, insuranceIncomeTotal = insuranceIncomeTotal
            };
            foreach (var w in weekDays)
            {
                s.weekDayDates.Add(w.date);
                s.weekDayDeliveries.Add(w.deliveries);
                s.weekDayNets.Add(w.net);
            }
            foreach (var p in Payouts)
                s.payouts.Add(new PayoutSave
                {
                    courierIndex = p.courier != null ? couriers.IndexOf(p.courier) : -1,
                    courierName = p.courierName, amount = p.amount, payDay = p.payDay, early = p.early
                });
            for (int i = Mathf.Max(0, Ledger.Count - 100); i < Ledger.Count; i++) s.ledger.Add(Ledger[i]);
            return s;
        }

        /// <summary>Kuryeler geri konduktan sonra çağrılır (bekleyen ödemeler kuryelere bağlanır).</summary>
        public void RestoreSave(EconomySave s, List<Courier> couriers)
        {
            money = s.money; taxDebt = s.taxDebt; depositsHeld = s.depositsHeld;
            baseFee = s.baseFee; feePerKm = s.feePerKm; minProfit = s.minProfit; minAssignProfit = s.minAssignProfit;
            bonusMultiplier = s.bonusMultiplier; showDailyReport = s.showDailyReport; showWeeklyReport = s.showWeeklyReport;
            LastDailyReport = s.lastDailyReport ?? ""; LastDailyReportTitle = s.lastDailyReportTitle ?? "";
            LastWeeklyReport = s.lastWeeklyReport ?? ""; LastWeeklyReportTitle = s.lastWeeklyReportTitle ?? "";
            LastTaxSummary = s.lastTaxSummary ?? "";
            Year = SaveSystem.FromSave(s.year);
            Today = SaveSystem.FromSave(s.today);
            week = SaveSystem.FromSave(s.week);

            weekStartDay = s.weekStartDay; weekBatched = s.weekBatched; weekCancelled = s.weekCancelled; weekLost = s.weekLost;
            weekHeavyLost = s.weekHeavyLost; weekCancelledRejected = s.weekCancelledRejected; weekBusyLost = s.weekBusyLost;
            if (s.weekCancelByHour != null)
                System.Array.Copy(s.weekCancelByHour, weekCancelByHour, Mathf.Min(weekCancelByHour.Length, s.weekCancelByHour.Length));
            repAtWeekStart = s.repAtWeekStart; cashAtWeekStart = s.cashAtWeekStart;
            lastWeekNet = s.lastWeekNet; cashAtLastReport = s.cashAtLastReport;
            weekDays.Clear();
            int n = Mathf.Min(s.weekDayDates.Count, Mathf.Min(s.weekDayDeliveries.Count, s.weekDayNets.Count));
            for (int i = 0; i < n; i++) weekDays.Add((s.weekDayDates[i], s.weekDayDeliveries[i], s.weekDayNets[i]));

            Payouts.Clear();
            foreach (var p in s.payouts)
            {
                var c = p.courierIndex >= 0 && p.courierIndex < couriers.Count ? couriers[p.courierIndex] : null;
                Payouts.Add(new Payout { courier = c, courierName = p.courierName, amount = p.amount, payDay = p.payDay, early = p.early });
            }

            nextSurpriseDay = s.nextSurpriseDay; localTaxPaidThisYear = s.localTaxPaidThisYear; geciciVergiOdenen = s.geciciVergiOdenen;
            bankLoanRemaining = s.bankLoanRemaining; bankLoanDaily = s.bankLoanDaily; emergencyLoanUsed = s.emergencyLoanUsed;
            crisisWarned = s.crisisWarned; bankrupt = s.bankrupt; daysUnderLimit = s.daysUnderLimit;
            insurancePlan = s.insurancePlan; insurancePlanChangeDay = s.insurancePlanChangeDay; insuranceIncomeTotal = s.insuranceIncomeTotal;
            Ledger.Clear();
            if (s.ledger != null) Ledger.AddRange(s.ledger);
        }

        /// <summary>
        /// Kuryenin hesabından kesinti (ör. ekipman payı). Kasaya para girmez ama kuryeye olan borç azalır,
        /// bu yüzden serbest kasa artar; kurye kesintisi olarak gelire yazılır.
        /// </summary>
        public void ChargeCourier(Courier c, long amount, string label)
        {
            if (amount <= 0) return;
            c.balance -= amount;
            Year.otherIncome += amount;
            Today.otherIncome += amount;
            Log(Dil.F("+{0} {1} (kurye hesabından kesildi)", Ft(amount), label));
        }

        // ---------- Sigorta ortaklığı ----------
        // Kuryeler sigortayı isterlerse şirketin anlaşmalı olduğu sigortacı üzerinden yaptırır (zorunlu değil).
        // Şirket her haftalık primden komisyon alır. Plan seçimi: düşük prim → daha çok kurye alır ama komisyon az.

        public class InsurancePlan
        {
            public string name;
            public long premium;          // kuryenin haftalık primi (Ft)
            public float commission;      // şirketin primden payı
            public float buyMultiplier;   // kuryelerin sigorta yaptırma isteği
            public int accidentDaysSaved; // kazada daha kısa iyileşme (gün)
            public string desc;
        }

        static InsurancePlan[] _InsurancePlans_d; static int _InsurancePlans_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
        public static InsurancePlan[] InsurancePlans => Dil.Kur(ref _InsurancePlans_d, ref _InsurancePlans_s, () => new InsurancePlan[] {
            new InsurancePlan { name = Dil.L("Anlaşma yok"), premium = 2500, commission = 0f, buyMultiplier = 1f,
                desc = Dil.L("Kuryeler isterse sigortayı kendileri dışarıdan yaptırır. Şirket bundan kazanmaz.") },
            new InsurancePlan { name = Dil.L("Kalkan Sigorta · Ekonomik"), premium = 1800, commission = 0.10f, buyMultiplier = 1.5f,
                desc = Dil.L("Ucuz prim: daha çok kurye yaptırır, komisyon düşük.") },
            new InsurancePlan { name = Dil.L("Kalkan Sigorta · Standart"), premium = 2500, commission = 0.18f, buyMultiplier = 1.1f,
                desc = Dil.L("Dengeli prim ve komisyon.") },
            new InsurancePlan { name = Dil.L("Kalkan Sigorta · Plus"), premium = 3400, commission = 0.28f, buyMultiplier = 0.65f, accidentDaysSaved = 1,
                desc = Dil.L("Pahalı ama kapsamlı: kazada kurye 1 gün erken döner. Daha az kurye yaptırır, komisyon yüksek.") },
        });

        public int insurancePlan;
        public int insurancePlanChangeDay = -999;
        public long insuranceIncomeToday, insuranceIncomeTotal;
        public InsurancePlan Plan => InsurancePlans[Mathf.Clamp(insurancePlan, 0, InsurancePlans.Length - 1)];
        public bool HasInsurancePartner => insurancePlan > 0;
        public const int InsurancePlanCooldownDays = 30;

        public bool CanChangeInsurancePlan => GameClock.I.Day - insurancePlanChangeDay >= InsurancePlanCooldownDays || insurancePlan == 0;

        public void SetInsurancePlan(int plan)
        {
            if (plan == insurancePlan || !CanChangeInsurancePlan) return;
            insurancePlan = Mathf.Clamp(plan, 0, InsurancePlans.Length - 1);
            insurancePlanChangeDay = GameClock.I.Day;
            int moved = 0;
            foreach (var c in CourierManager.I.Couriers)
            {
                if (!c.insuredViaCompany) continue;
                if (insurancePlan == 0) c.insuredViaCompany = false; // poliçe kuryenin üstünde kalır, artık dışarıdan
                else moved++;
            }
            EventManager.I.Notify(insurancePlan == 0
                ? Dil.L("Sigorta anlaşması bitti. Kuryeler sigortalarını kendi sürdürecek.")
                : Dil.F("Sigorta anlaşması: {0} (haftalık prim {1}, şirket payı %{2:0}).", Plan.name, Ft(Plan.premium), Plan.commission * 100f) +
                  (moved > 0 ? Dil.F(" {0} kuryenin poliçesi yeni plana geçti.", moved) : ""));
        }

        /// <summary>Kurye haftalık primi şirket üzerinden ödedi: komisyon şirkete gelir yazılır.</summary>
        public void CollectInsuranceCommission(Courier c, long premium)
        {
            long amount = GameData.Round10(premium * Plan.commission);
            if (amount <= 0) return;
            money += amount;
            Year.otherIncome += amount;
            Today.otherIncome += amount;
            insuranceIncomeToday += amount;
            insuranceIncomeTotal += amount;
            Log(Dil.F("+{0} sigorta komisyonu: {1}", Ft(amount), c.courierName));
        }

        public int InsuredViaCompanyCount
        {
            get { int n = 0; foreach (var c in CourierManager.I.Couriers) if (c.insured && c.insuredViaCompany) n++; return n; }
        }

        public void AddIncome(long amount, string label)
        {
            money += amount;
            Year.otherIncome += amount;
            Today.otherIncome += amount;
            Log($"+{Ft(amount)} {label}");
        }

        /// <summary>
        /// Kumar (Faturalar: çift ya da hiç): kasa değişir ama gelir / gider sayılmaz. Kâr, rekor gün, şirket değeri ve
        /// ortalama kâr (tefeci sınırı, satış) kumarla şişmesin.
        /// </summary>
        public void KumarHareketi(long delta, string label)
        {
            money += delta;
            Log($"{(delta >= 0 ? "+" : "−")}{Ft(System.Math.Abs(delta))} {label}");
            if (delta < 0) CheckBankruptcy();
        }

        /// <summary>Borç anapara ödemesi: gider değildir, vergiden düşülmez.</summary>
        public void PayLoan(long amount, string label)
        {
            money -= amount;
            Year.loanPaid += amount;
            Today.loanPaid += amount;
            Log($"−{Ft(amount)} {label}");
        }

        bool biriktir;   // u126: OnNewDay'deki sabit giderler haftalık işletme faturasına (Spend)

        /// <summary>u126: daha önce gidere yazılmış (tahakkuk etmiş) bir faturanın ödemesi: yalnız kasadan çıkar, gidere ikinci kez yazılmaz.</summary>
        public void TahakkukOde(long amount, string label)
        {
            money -= amount;
            Log($"−{Ft(amount)} {label}");
            CheckBankruptcy();
        }

        /// <summary>Ceza (vergiden düşülmez).</summary>
        public void SpendPenalty(long amount, string label)
        {
            money -= amount;
            Year.penalties += amount;
            Today.penalties += amount;
            Log(Dil.F("−{0} {1} (ceza)", Ft(amount), label));
            CheckBankruptcy();
        }

        void Log(string s)
        {
            var c = GameClock.I;
            Ledger.Insert(0, $"{c.DayOfMonth} {c.MonthName} {c.Hour:00}:{c.Minute:00}  {s}");
            if (Ledger.Count > 60) Ledger.RemoveAt(Ledger.Count - 1);
        }

        // ---------- Gün / yıl ----------

        void OnNewDay()
        {
            if (GameBootstrap.I == null || !GameBootstrap.I.Started) return;

            // Kuryeler kendi araçlarıyla, serbest çalışır: şirketin günlük gideri ofis kirası + platform sunucu ücreti
            DailyCrisisCheck();
            // Ofis kirası, platform ücreti, yazılım abonelikleri, tesis giderleri ve reklam bütçesi (geliştirmelere göre)
            // u126: kuruluş borcu bittiyse bu sabit giderler kasadan şimdi çıkmaz, haftalık işletme faturasında birikir (Spend)
            biriktir = Faturalar.HaftalikGider;
            if (UpgradeManager.I != null) UpgradeManager.I.ChargeDaily();
            else Spend(officeRentPerDay, Dil.L("Ofis kirası"), ExpenseCategory.Kira);
            // Şirket büyüdükçe artan işletme giderleri (bölge, filo sigortası, yönetim, kurye sosyal katkısı; IsletmeGiderleri.cs)
            IsletmeGiderleri.GunlukKes(this, Today);
            biriktir = false;

            if (taxDebt > 0)
            {
                long interest = (long)Mathf.Ceil(taxDebt * 0.02f);
                taxDebt += interest;
                Year.penalties += interest;
                CompanyProfile.AddReputation(-0.03f);
                EventManager.I.Notify(Dil.F("Ödenmemiş vergi borcu büyüyor: {0} (itibar düştü)", Ft(taxDebt)));
            }

            BuildDailyReport(Today);
            insuranceIncomeToday = 0;
            if (StatsHistory.I != null) StatsHistory.I.Record(Today);   // grafikler ve CSV denge kaydı
            AccumulateWeek(Today);
            if (GameClock.I.DayOfWeek == 0) BuildWeeklyReport(); // Pazar bitti, yeni hafta başlıyor
            Yesterday = Today;
            Today = new PeriodStats();

            // Kurye hesapları: dün 15'i ya da ayın son günüyse kesim; vadesi gelen ödemeler yatar
            var clk = GameClock.I;
            if (clk.DayOfMonthOf(clk.Day - 1) == 15 || clk.IsLastDayOfMonth(clk.Day - 1)) CutPayPeriod();
            ProcessPayouts();

            if (nextSurpriseDay == 0) ScheduleSurprise();
            else if (Sade.SurprizVergi && GameClock.I.CompanyDay >= nextSurpriseDay)
            {
                RollSurpriseTax();
                ScheduleSurprise();
            }
        }

        // ---------- Gün sonu raporu ----------

        static string Signed(long v) => (v >= 0 ? "+" : "−") + GameData.Ft(System.Math.Abs(v));

        /// <summary>Biten günün gelir, gider, kâr ve kasa özetini hazırlar ve gösterir.</summary>
        void BuildDailyReport(PeriodStats s)
        {
            var clock = GameClock.I;
            var om = OrderManager.I;
            var sb = new System.Text.StringBuilder();

            // Teslimatlar
            sb.Append(Dil.F("TESLİMAT: {0} paket", s.deliveries));
            if (om != null)
            {
                var extra = new List<string>();
                if (om.batchedToday > 0) extra.Add(Dil.F("{0} toplu", om.batchedToday));
                if (om.cancelledToday > 0)
                {
                    int none = om.cancelledToday - om.cancelledRejectedToday - om.cancelledDelayToday;
                    var parts = new List<string>();
                    if (none > 0) parts.Add(Dil.F("{0} kurye yok/hepsi meşgul", none));
                    if (om.cancelledDelayToday > 0) parts.Add(Dil.F("{0} müşteri gecikme yüzünden vazgeçti", om.cancelledDelayToday));
                    if (om.cancelledRejectedToday > 0) parts.Add(Dil.F("{0} kuryeler reddetti", om.cancelledRejectedToday));
                    extra.Add(Dil.F("{0} iptal ({1})", om.cancelledToday, string.Join(", ", parts)));
                }
                if (om.cancelledShopToday > 0) extra.Add(Dil.F("{0} sipariş dükkan iptal etti (ürün kalmadı / mutfak kapandı; senin suçun değil)", om.cancelledShopToday));
                if (om.cancelledCustomerToday > 0) extra.Add(Dil.F("{0} müşteri siparişten vazgeçti", om.cancelledCustomerToday));
                if (om.lostToday > 0) extra.Add(Dil.F("{0} müşteri ücret pahalı diye vazgeçti", om.lostToday));
                if (om.yogunKacanToday > 0) extra.Add(Dil.F("{0} müşteri yoğunluk uyarısını görüp sipariş vermedi (dörtte biri uygulamaya 2 yıldız bıraktı)", om.yogunKacanToday));
                if (om.busyLostToday > om.yogunKacanToday) extra.Add(Dil.F("{0} müşteri çevrimiçi kurye yokken \"şu an teslimat yok\" gördü", om.busyLostToday - om.yogunKacanToday));
                if (om.heavyLostToday > 0) extra.Add(Dil.F("{0} taşıyacak kurye yoktu", om.heavyLostToday));
                if (om.menzilLostToday > 0) extra.Add(Dil.F("{0} uzak sipariş menzile giden kurye olmadığı için kaçtı", om.menzilLostToday));
                if (Telemetry.DayCold > 0) extra.Add(SicakYemek.RaporSatiri());
                if (Dolandiricilik.TalepBugun > 0 || Dolandiricilik.SahteBugun > 0) extra.Add(Dolandiricilik.RaporSatiri());
                if (extra.Count > 0) sb.Append(" · " + string.Join(" · ", extra));
            }
            sb.Append('\n');
            if (om != null)
            {
                string hint = CancelHint(om.cancelledByHour, clock.DayOfWeekOf(clock.Day - 1) >= 5);
                if (hint != null) sb.Append(hint + "\n");
                if (om.reputationAtDayStart >= 0f)
                {
                    float dr = CompanyProfile.Reputation - om.reputationAtDayStart;
                    sb.Append(Dil.F("İtibar: {0:0.00}/5 (dünden {1}{2:0.00}) · itibar düştükçe sipariş azalır\n", CompanyProfile.Reputation, (dr >= 0 ? "+" : "−"), Mathf.Abs(dr)));
                }
            }

            // Gelir
            sb.Append(Dil.F("\nGELİR: {0}\n", Ft(s.Income)));
            sb.Append(Dil.F("   Dükkan komisyonları: {0}\n", Ft(s.commission)));
            sb.Append(Dil.F("   Müşteri teslimat ücretleri: {0}\n", Ft(s.fees)));
            if (s.otherIncome > 0) sb.Append(Dil.F("   Diğer (hedef ve kilometre taşı ödülleri, sigorta komisyonu, kuryeden kesintiler): {0}\n", Ft(s.otherIncome)));
            if (insuranceIncomeToday > 0) sb.Append(Dil.F("      bunun {0}'ı sigorta komisyonu ({1} kurye {2} ile sigortalı)\n", Ft(insuranceIncomeToday), InsuredViaCompanyCount, Plan.name));

            // Gider
            sb.Append(Dil.F("\nGİDER: {0}\n", Ft(s.Expenses)));
            sb.Append(Dil.F("   Kurye hakedişleri (hesaplarına yazılan): {0}\n", Ft(s.courierPay)));
            if (s.boosts > 0) sb.Append(Dil.F("   Boost ödemeleri: {0}\n", Ft(s.boosts)));
            if (s.rewards > 0) sb.Append(Dil.F("   Hedef ödülleri: {0}\n", Ft(s.rewards)));
            for (int i = 0; i < s.byCategory.Length; i++)
                if (s.byCategory[i] > 0) sb.Append($"   {PeriodStats.CategoryNames[i]}: {Ft(s.byCategory[i])}\n");
            if (s.penalties > 0) sb.Append(Dil.F("   Cezalar: {0}\n", Ft(s.penalties)));

            // Kâr
            sb.Append(Dil.F("\nTeslimat kârı: {0}", Signed(s.DeliveryProfit)));
            if (s.deliveries > 0) sb.Append(Dil.F(" (paket başı {0})", Ft(s.DeliveryProfit / s.deliveries)));
            sb.Append(Dil.F("\nNET KÂR: {0}\n", Signed(s.Profit - s.penalties)));

            if (s.yatirimHarcama > 0) sb.Append(Dil.F("(Giderlerin {0}'ı tek seferlik yatırım; işletme kârı {1})\n", Ft(s.yatirimHarcama), Signed(s.Profit - s.penalties + s.yatirimHarcama)));

            // Kasa hareketi
            if (s.sermaye > 0) sb.Append(Dil.F("\nYatırımcıdan gelen sermaye: {0} (gelir değil, vergilenmez)", Ft(s.sermaye)));
            if (s.loanPaid > 0) sb.Append(Dil.F("\nKredi taksiti ödenen: {0}", Ft(s.loanPaid)));
            if (s.payoutsPaid > 0) sb.Append(Dil.F("\nKuryelerin hesabına yatan: {0}", Ft(s.payoutsPaid)));
            if (s.cashOrders > 0) sb.Append(Dil.F("\nNakit siparişler: {0}", s.cashOrders) + (s.cashCollected > 0 ? Dil.F(" · kuryelerden tahsil edilen nakit {0}", Ft(s.cashCollected)) : ""));
            if (s.depositNet != 0) sb.Append(Dil.F("\nEkipman depozitosu (kuryeden kesilen − iade): {0}", Signed(s.depositNet)));
            sb.Append(Dil.F("\nKuryelere borç: hesaplarda {0} + yatacak {1}", Ft(TotalCourierBalances), Ft(TotalPendingPayouts)) +
                      (Sade.NakitBorcu || TotalCashHeld > 0 ? Dil.F(" · kuryelerdeki nakit {0}", Ft(TotalCashHeld)) : ""));
            sb.Append(Dil.F("\nSerbest kasa (kurye hakedişleri düşülünce): {0}", Ft(FreeCash)) + (FreeCash < 0 ? Dil.L(" — DİKKAT: kuryelere ödeme yapamayabilirsin!") : ""));
            if (bankLoanRemaining > 0) sb.Append(Dil.F("\nAcil kredi borcu: {0} (günde {1})", Ft(bankLoanRemaining), Ft(bankLoanDaily)));
            bool kasaDegisimVar = cashAtLastReport != long.MinValue;   // u88: gün sonu ekranı için (aşağıda sıfırlanıyor)
            long kasaDegisim = kasaDegisimVar ? money - cashAtLastReport : 0;
            if (cashAtLastReport != long.MinValue)
                sb.Append(Dil.F("\nKasa: {0} (dünden {1})", Ft(money), Signed(money - cashAtLastReport)));
            else
                sb.Append(Dil.F("\nKasa: {0}", Ft(money)));
            cashAtLastReport = money;

            // Günün kuryesi
            var cm = CourierManager.I;
            Courier best = null;
            if (cm != null)
            {
                foreach (var c in cm.Couriers)
                    if (c.deliveriesToday > 0 && (best == null || c.deliveriesToday > best.deliveriesToday)) best = c;
                if (best != null)
                    sb.Append(Dil.F("\n\nGünün kuryesi: {0} — {1} paket, {2} kazandı", best.courierName, best.deliveriesToday, Ft(best.earnedToday)) +
                              (best.tipsToday > 0 ? Dil.F(" ({0} bahşiş)", Ft(best.tipsToday)) : ""));
            }

            // Operasyon sorumlusunun bugün yaptıkları (çağrılınca sayaçları sıfırlanır)
            string ops = OperationsManager.I != null ? OperationsManager.I.TakeDayReport() : null;
            if (ops != null) sb.Append("\n" + ops);

            // Aile borcu hatırlatması
            var loan = FamilyLoan.I;
            if (loan != null && !loan.Finished && !loan.Failed && loan.NextDue != null)
                sb.Append(Dil.F("\nSıradaki taksit: {0} → {1} ({2} gün)", Ft(loan.NextDue.Remaining), loan.NextDue.DueText, loan.DaysUntil(loan.NextDue)));

            LastDailyReportTitle = Dil.F("Gün sonu raporu — {0}", clock.DateOf(clock.Day - 1));
            LastDailyReport = sb.ToString();

            if (showDailyReport)
            {
                var kart = new GameEvent(LastDailyReportTitle, LastDailyReport)
                    .Add(Dil.L("Tamam"), null)
                    .Add(Dil.L("Gün sonu raporlarını kapat (Ayarlar'dan açılabilir)"), () => showDailyReport = false);
                // Kartın üstünde tek bakışta: teslimat, iptal, net kâr, harcanabilir para, itibar
                int iptal = om != null ? om.cancelledToday : 0;
                float oran = s.deliveries + iptal > 0 ? iptal / (float)(s.deliveries + iptal) : 0f;
                long net = s.Profit - s.penalties;
                // u88: tam ekran gün sonu (UiMasa.cs); seçenekler ve özet kutuları aynı kalır
                var gv = new GunSonuVerisi
                {
                    tarih = clock.DateOf(clock.Day - 1),
                    teslimat = s.deliveries, iptal = iptal, iptalOrani = oran,
                    gelir = s.Income, komisyon = s.commission, ucret = s.fees, digerGelir = s.otherIncome,
                    gider = s.Expenses, kuryeHakedis = s.courierPay, net = net,
                    kasa = money, kasaDegisim = kasaDegisim, kasaDegisimVar = kasaDegisimVar, serbest = FreeCash,
                };
                if (om != null && om.reputationAtDayStart >= 0f)
                {
                    gv.itibarVar = true;
                    gv.itibar = CompanyProfile.Reputation;
                    gv.itibarDegisim = CompanyProfile.Reputation - om.reputationAtDayStart;
                }
                if (best != null)
                {
                    gv.gununKuryesi = best.courierName;
                    gv.gununKuryesiPaket = best.deliveriesToday;
                }
                kart.Gorunum("gunsonu", gv);
                kart.Ozet(Dil.L("Teslimat"), s.deliveries.ToString())
                    .Ozet(Dil.L("İptal"), iptal > 0 ? $"{iptal} · %{oran * 100f:0}" : "0", oran > 0.05f ? 2 : oran > 0.02f ? 3 : 1)
                    .Ozet(Dil.L("Net kâr"), Signed(net), net >= 0 ? 1 : 2)
                    .Ozet(Dil.L("Harcanabilir"), Ft(FreeCash), FreeCash < 0 ? 2 : 0);
                if (om != null && om.reputationAtDayStart >= 0f)
                {
                    float dr = CompanyProfile.Reputation - om.reputationAtDayStart;
                    kart.Ozet(Dil.L("İtibar"), $"{CompanyProfile.Reputation:0.00} {(dr > 0.005f ? "▲" : dr < -0.005f ? "▼" : "")}", dr < -0.02f ? 2 : dr > 0.02f ? 1 : 0);
                }
                if (clock.CompanyDay - 1 <= RaporPencereGunu) EventManager.I.Push(kart);
                else
                {
                    // u171: pencere yerine haber akışı (tıkla: aç). Ayrıca Finans > "Dünün raporu".
                    SonRaporKarti = kart;
                    EventManager.I.Notify(Dil.F("{0}: {1} teslimat · net {2} · iptal %{3:0} (tıkla: aç)", RaporSatiriBasi, s.deliveries, Signed(net), oran * 100f));
                }
            }
        }

        /// <summary>İptallerin en yoğun olduğu 3 saatlik dilimi ve o saatlere uygun kurye tipini söyler.</summary>
        static string CancelHint(int[] byHour, bool weekend)
        {
            int total = 0; foreach (var v in byHour) total += v;
            if (total < 3) return null;
            int best = 0, bestSum = -1;
            for (int h = 0; h < 24; h++)
            {
                int sum = byHour[h] + byHour[(h + 1) % 24] + byHour[(h + 2) % 24];
                if (sum > bestSum) { bestSum = sum; best = h; }
            }
            int mid = (best + 1) % 24;
            string who;
            if (weekend) who = Dil.L("hafta sonu kuryesi veya öğrenci");
            else if (mid >= 7 && mid < 14) who = Dil.L("tam zamanlı kurye, emekli veya sabah vardiyalı işçi");
            else if (mid >= 14 && mid < 17) who = Dil.L("tam zamanlı kurye veya akşam vardiyalı işçi");
            else if (mid >= 17 && mid < 23) who = Dil.L("öğrenci veya ofis çalışanı (akşamları çalışırlar)");
            else who = Dil.L("gece çalışan kurye (gece talebi düşük, ücretsiz bırakılabilir)");
            return Dil.F("İptallerin çoğu {0:00}:00–{1:00}:00 arası ({2}/{3}) → bu saatler için {4} işe al.", best, (best + 3) % 24, bestSum, total, who);
        }

        // ---------- Haftalık rapor ----------

        void AccumulateWeek(PeriodStats day)
        {
            var clock = GameClock.I;
            var om = OrderManager.I;
            if (weekStartDay < 0) weekStartDay = clock.Day - 1;
            if (cashAtWeekStart == long.MinValue) cashAtWeekStart = money;
            week.Add(day);
            if (om != null)
            {
                weekBatched += om.batchedToday;
                weekCancelled += om.cancelledToday;
                weekCancelledRejected += om.cancelledRejectedToday;
                weekBusyLost += om.busyLostToday;
                for (int h = 0; h < 24; h++) weekCancelByHour[h] += om.cancelledByHour[h];
                if (repAtWeekStart < 0f) repAtWeekStart = om.reputationAtDayStart >= 0f ? om.reputationAtDayStart : CompanyProfile.Reputation;
                weekLost += om.lostToday;
                weekHeavyLost += om.heavyLostToday + om.menzilLostToday;
            }
            weekDays.Add((clock.DateOf(clock.Day - 1), day.deliveries, day.Profit - day.penalties));
        }

        /// <summary>Biten haftanın (Pazartesi–Pazar) özeti.</summary>
        const string RakipSatiriYeri = "{rakip}";
        GameEvent haftalikKart;

        /// <summary>Rakip haftasını kapatınca çağırır: haftalık rapordaki rakip satırı güncel sayılarla dolar.</summary>
        public void RakipSatiriniYaz(string satir)
        {
            if (string.IsNullOrEmpty(LastWeeklyReport) || !LastWeeklyReport.Contains(RakipSatiriYeri)) return;
            LastWeeklyReport = LastWeeklyReport.Replace(RakipSatiriYeri, satir);
            if (haftalikKart != null && haftalikKart.body != null) haftalikKart.body = haftalikKart.body.Replace(RakipSatiriYeri, satir);
            haftalikKart = null;
        }

        void BuildWeeklyReport()
        {
            var clock = GameClock.I;
            var s = week;
            var sb = new System.Text.StringBuilder();
            int days = Mathf.Max(1, weekDays.Count);
            long net = s.Profit - s.penalties;

            sb.Append(Dil.F("TESLİMAT: {0} paket (günde ortalama {1})", s.deliveries, s.deliveries / days));
            var extra = new List<string>();
            if (weekBatched > 0) extra.Add(Dil.F("{0} toplu", weekBatched));
            if (weekCancelled > 0)
                extra.Add(Dil.F("{0} iptal", weekCancelled) + (weekCancelledRejected > 0 ? Dil.F(" (bunun {0}'i kuryeler reddettiği için)", weekCancelledRejected) : ""));
            if (weekLost > 0) extra.Add(Dil.F("{0} müşteri vazgeçti", weekLost));
            if (weekBusyLost > 0) extra.Add(Dil.F("{0} müşteri yoğunluk yüzünden sipariş vermedi", weekBusyLost));
            if (weekHeavyLost > 0) extra.Add(Dil.F("{0} taşıyacak kurye yoktu", weekHeavyLost));
            if (extra.Count > 0) sb.Append("\n   " + string.Join(" · ", extra));
            string whint = CancelHint(weekCancelByHour, false);
            if (whint != null) sb.Append("\n   " + whint.Replace("İptallerin çoğu", "Hafta boyunca iptallerin çoğu"));
            if (repAtWeekStart >= 0f)
            {
                float dr = CompanyProfile.Reputation - repAtWeekStart;
                sb.Append(Dil.F("\n   İtibar: {0:0.00}/5 (hafta başından {1}{2:0.00})", CompanyProfile.Reputation, (dr >= 0 ? "+" : "−"), Mathf.Abs(dr)));
            }

            sb.Append(Dil.F("\n\nGELİR: {0}  (komisyon {1}, teslimat ücreti {2}", Ft(s.Income), Ft(s.commission), Ft(s.fees)) +
                      (s.otherIncome > 0 ? Dil.F(", diğer {0}", Ft(s.otherIncome)) : "") + ")");

            sb.Append(Dil.F("\nGİDER: {0}\n", Ft(s.Expenses)));
            sb.Append(Dil.F("   Kurye hakedişleri (hesaplarına yazılan): {0}\n", Ft(s.courierPay)));
            if (s.boosts > 0) sb.Append(Dil.F("   Boost ödemeleri: {0}\n", Ft(s.boosts)));
            if (s.rewards > 0) sb.Append(Dil.F("   Hedef ödülleri: {0}\n", Ft(s.rewards)));
            for (int i = 0; i < s.byCategory.Length; i++)
                if (s.byCategory[i] > 0) sb.Append($"   {PeriodStats.CategoryNames[i]}: {Ft(s.byCategory[i])}\n");
            if (s.penalties > 0) sb.Append(Dil.F("   Cezalar: {0}\n", Ft(s.penalties)));

            sb.Append(Dil.F("\nTeslimat kârı: {0}", Signed(s.DeliveryProfit)));
            if (s.deliveries > 0) sb.Append(Dil.F(" (paket başı {0})", Ft(s.DeliveryProfit / s.deliveries)));
            sb.Append(Dil.F("\nNET KÂR: {0}", Signed(net)));
            if (lastWeekNet != long.MinValue) sb.Append(Dil.F(" (geçen hafta {0})", Signed(lastWeekNet)));

            // En iyi / en kötü gün
            if (weekDays.Count > 1)
            {
                var best = weekDays[0]; var worst = weekDays[0];
                foreach (var d in weekDays) { if (d.net > best.net) best = d; if (d.net < worst.net) worst = d; }
                sb.Append(Dil.F("\nEn iyi gün: {0} ({1}, {2} paket)", best.date, Signed(best.net), best.deliveries));
                sb.Append(Dil.F("\nEn kötü gün: {0} ({1}, {2} paket)", worst.date, Signed(worst.net), worst.deliveries));
            }

            if (s.yatirimHarcama > 0) sb.Append(Dil.F("\n\nTek seferlik yatırım harcaması: {0} (işletme kârı {1})", Ft(s.yatirimHarcama), Signed(s.Profit - s.penalties + s.yatirimHarcama)));
            if (s.sermaye > 0) sb.Append(Dil.F("\nYatırımcıdan gelen sermaye: {0} (gelir değil)", Ft(s.sermaye)));
            if (s.loanPaid > 0) sb.Append(Dil.F("\n\nKredi taksiti ödenen: {0}", Ft(s.loanPaid)));
            if (s.payoutsPaid > 0) sb.Append(Dil.F("\nKuryelerin hesabına yatan: {0}", Ft(s.payoutsPaid)));
            if (s.cashOrders > 0) sb.Append(Dil.F("\nNakit siparişler: {0}", s.cashOrders) + (Sade.NakitBorcu || s.cashCollected > 0 ? Dil.F(" · tahsil edilen nakit {0}", Ft(s.cashCollected)) : ""));
            if (s.depositNet != 0) sb.Append(Dil.F("\nEkipman depozitosu (kuryeden kesilen − iade): {0}", Signed(s.depositNet)));
            sb.Append(Dil.F("\nKasa: {0}", Ft(money)));
            if (cashAtWeekStart != long.MinValue) sb.Append(Dil.F(" (hafta başından {0})", Signed(money - cashAtWeekStart)));

            // Haftanın kuryeleri
            var cm = CourierManager.I;
            if (cm != null && cm.Couriers.Count > 0)
            {
                var list = new List<Courier>(cm.Couriers);
                list.Sort((a, b) => b.weekDeliveries.CompareTo(a.weekDeliveries));
                sb.Append(Dil.L("\n\nHaftanın kuryeleri:"));
                for (int i = 0; i < Mathf.Min(3, list.Count); i++)
                {
                    var c = list[i];
                    if (c.weekDeliveries == 0) break;
                    sb.Append(Dil.F("\n   {0}. {1} — {2} paket, {3} kazandı", i + 1, c.courierName, c.weekDeliveries, Ft(c.earnedWeek)));
                }
                int idle = 0;
                foreach (var c in cm.Couriers) if (c.weekDeliveries == 0) idle++;
                if (idle > 0) sb.Append(Dil.F("\n   Bu hafta hiç teslimat yapmayan kurye: {0}", idle));
            }

            var loan = FamilyLoan.I;
            // Rakip haftasını bu rapordan sonra kapatıyor (OnNewDay sırası): satırın yeri tutulur, RivalCompany.Weekly doldurur
            if (RivalCompany.I != null)
                sb.Append("\n\n" + (RivalCompany.I.HaftaKapanisGunu == GameClock.I.Day ? RivalCompany.I.ReportLine : RakipSatiriYeri));
            if (loan != null && !loan.Finished && !loan.Failed && loan.NextDue != null)
                sb.Append(Dil.F("\n\nKredi: kalan {0} · sıradaki taksit {1} → {2} ({3} gün)", Ft(loan.Remaining), Ft(loan.NextDue.Remaining), loan.NextDue.DueText, loan.DaysUntil(loan.NextDue)));

            string first = weekDays.Count > 0 ? weekDays[0].date : clock.DateOf(weekStartDay);
            string last = weekDays.Count > 0 ? weekDays[weekDays.Count - 1].date : clock.DateOf(clock.Day - 1);
            LastWeeklyReportTitle = Dil.F("Haftalık rapor — {0} / {1}", first, last);
            LastWeeklyReport = sb.ToString();

            haftalikKart = null;
            if (showWeeklyReport)
            {
                haftalikKart = new GameEvent(LastWeeklyReportTitle, LastWeeklyReport)
                    .Add(Dil.L("Tamam"), null)
                    .Add(Dil.L("Haftalık raporları kapat (Ayarlar'dan açılabilir)"), () => showWeeklyReport = false);
                float hOran = s.deliveries + weekCancelled > 0 ? weekCancelled / (float)(s.deliveries + weekCancelled) : 0f;
                haftalikKart.Ozet(Dil.L("Teslimat"), s.deliveries.ToString())
                    .Ozet(Dil.L("İptal"), $"%{hOran * 100f:0}", hOran > 0.05f ? 2 : hOran > 0.02f ? 3 : 1)
                    .Ozet(Dil.L("Net kâr"), Signed(net), net >= 0 ? 1 : 2);
                if (cashAtWeekStart != long.MinValue) haftalikKart.Ozet(Dil.L("Kasa"), Signed(money - cashAtWeekStart), money >= cashAtWeekStart ? 1 : 2);
                if (RivalCompany.I != null && RivalCompany.I.myDeliveriesLastWeek + RivalCompany.I.deliveriesLastWeek > 0)
                    haftalikKart.Ozet(Dil.L("Pazar payı"), $"%{RivalCompany.I.MarketShare * 100f:0}");
                EventManager.I.Push(haftalikKart);
            }

            // Yeni hafta için sıfırla
            lastWeekNet = net;
            week = new PeriodStats();
            weekStartDay = clock.Day;
            weekBatched = weekCancelled = weekLost = weekHeavyLost = weekCancelledRejected = weekBusyLost = 0;
            System.Array.Clear(weekCancelByHour, 0, 24);
            repAtWeekStart = CompanyProfile.Reputation;
            cashAtWeekStart = money;
            weekDays.Clear();
        }

        // ---------- Yıl içindeki sürpriz vergiler ve harçlar ----------

        int nextSurpriseDay;
        long localTaxPaidThisYear;

        void ScheduleSurprise()
        {
            nextSurpriseDay = GameClock.I.CompanyDay +
                              Mathf.Max(1, Mathf.RoundToInt(Random.Range(surpriseMinDays, surpriseMaxDays + 1) * Difficulty.SurpriseInterval));
        }

        static long Round1000(float v) => (long)(Mathf.Round(v / 1000f) * 1000f);

        /// <summary>Ertelenen vergi: %10 ceza eklenir, borca yazılır (her gün %2 faiz).</summary>
        void Postpone(long amount)
        {
            long withPenalty = Round1000(amount * 1.1f);
            Year.penalties += withPenalty - amount;
            taxDebt += withPenalty;
        }

        void RollSurpriseTax()
        {
            int couriers = Mathf.Max(1, CourierManager.I.Couriers.Count);
            int roll = Random.Range(0, 100);

            if (roll < 22)
            {
                // Yerel işletme vergisi: yıl başından beri gelirin %2'si (daha önce ödenen düşülür)
                long due = Round1000(Year.Income * 0.02f) - localTaxPaidThisYear;
                if (due < 3000) due = 3000;
                EventManager.I.Push(new GameEvent(Dil.L("Yerel işletme vergisi"),
                        Dil.F("Belediye, yıl başından beri elde ettiğin gelirin %2'si oranında yerel işletme vergisi tahakkuk ettirdi: {0}.", Ft(due)))
                    .Add(Dil.F("Öde (−{0})", Ft(due)), () => { localTaxPaidThisYear += due; PayFee(due, Dil.L("Yerel işletme vergisi")); })
                    .Add(Dil.L("Ertele (+%10 ceza, borca yazılır)"), () => { localTaxPaidThisYear += due; Postpone(due); }));
            }
            else if (roll < 40)
            {
                // KDV farkı: itiraz edilebilir
                long due = Round1000(Mathf.Max(4000f, Year.fees * Random.Range(0.01f, 0.03f)));
                EventManager.I.Push(new GameEvent(Dil.L("KDV farkı"),
                        Dil.F("Vergi dairesi teslimat ücretlerindeki KDV hesabında fark buldu ve {0} ek ödeme istiyor.", Ft(due)))
                    .Add(Dil.F("Öde (−{0})", Ft(due)), () => PayFee(due, Dil.L("KDV farkı")))
                    .Add(Dil.L("İtiraz et (%50 iptal, %50 ise 1,5 katı ödersin)"), () =>
                    {
                        if (Random.value < 0.5f)
                            EventManager.I.Push(new GameEvent(Dil.L("İtiraz kabul edildi"), Dil.L("Vergi dairesi hatalı hesap yaptığını kabul etti. Ödeme iptal.")));
                        else
                        {
                            PayFee(due, Dil.L("KDV farkı"));
                            SpendPenalty(due / 2, Dil.L("KDV itirazı reddedildi"));
                            EventManager.I.Push(new GameEvent(Dil.L("İtiraz reddedildi"), Dil.F("İtirazın reddedildi. {0} + {1} ceza ödendi.", Ft(due), Ft(due / 2))));
                        }
                    }));
            }
            else if (roll < 55)
            {
                // Vergi denetimi
                long fine = Round1000(Mathf.Max(10000f, Mathf.Max(0f, Year.Profit) * 0.05f + couriers * 2000f));
                const int accountant = 15000;
                EventManager.I.Push(new GameEvent(Dil.L("Vergi denetimi!"),
                        Dil.L("Vergi müfettişleri kapıda. Kurye ödemelerini, depozitoları ve faturaları inceleyecekler.\n") +
                        Dil.F("Eksik belge çıkarsa ceza {0} civarında olabilir.", Ft(fine)))
                    .Add(Dil.F("Muhasebeciye danış (−{0}, ceza ihtimali düşer)", Ft(accountant)), () =>
                    {
                        PayFee(accountant, Dil.L("Muhasebeci (denetim)"));
                        AuditResult(fine, 0.2f);
                    })
                    .Add(Dil.L("Kendin hallet"), () => AuditResult(fine, 0.55f)));
            }
            else if (roll < 70)
            {
                long fee = Round1000(Random.Range(12000f, 25000f));
                EventManager.I.Push(new GameEvent(Dil.L("Belediye harcı"),
                        Dil.F("Merkez ofisin tabelası ve işyeri ruhsatı için yıllık belediye harcı geldi: {0}.", Ft(fee)))
                    .Add(Dil.F("Öde (−{0})", Ft(fee)), () => PayFee(fee, Dil.L("Ruhsat ve tabela harcı")))
                    .Add(Dil.L("Ertele (+%10 ceza, borca yazılır)"), () => Postpone(fee)));
            }
            else if (roll < 85)
            {
                long fee = couriers * 1500L;
                PayFee(fee, Dil.L("Kurye iş güvenliği fonu"));
                EventManager.I.Push(new GameEvent(Dil.L("İş güvenliği fonu katkısı"),
                    Dil.F("Platform üzerinden çalışan her kurye için {0} iş güvenliği fonu katkısı otomatik tahsil edildi.\n{1} kurye → {2}", Ft(1500), couriers, Ft(fee))));
            }
            else
            {
                long refund = Round1000(Random.Range(5000f, 20000f));
                money += refund;
                Year.otherIncome += refund;
                Today.otherIncome += refund;
                Log(Dil.F("+{0} vergi iadesi", Ft(refund)));
                EventManager.I.Push(new GameEvent(Dil.L("Vergi iadesi!"),
                    Dil.F("Geçen dönem fazla vergi ödediğin ortaya çıktı. Hesabına {0} iade yattı.", Ft(refund))));
            }
        }

        void AuditResult(long fine, float chance)
        {
            if (Random.value < chance)
            {
                SpendPenalty(fine, Dil.L("Vergi denetimi cezası"));
                CompanyProfile.AddReputation(-0.1f);
                EventManager.I.Push(new GameEvent(Dil.L("Denetim sonucu: ceza"), Dil.F("Eksik belgeler bulundu. {0} ceza ödendi, itibar biraz düştü.", Ft(fine))));
            }
            else
            {
                EventManager.I.Push(new GameEvent(Dil.L("Denetim sonucu: temiz"), Dil.L("Müfettişler her şeyi düzenli buldu. Ceza yok.")));
            }
        }

        void PayFee(long amount, string label) => Spend(amount, label, ExpenseCategory.Vergi);

        // ---------- Kademeli yıl sonu vergisi ----------
        /// <summary>Dilim üst sınırları (Ft; 1 € = 400 Ft): 50 000 €, 200 000 €, 500 000 €.</summary>
        public static readonly long[] TaxBrackets = { 20000000L, 80000000L, 200000000L };
        /// <summary>Dilim oranları: şirket büyüdükçe kârın üst kısmı daha yüksek oranla vergilenir.</summary>
        public static readonly float[] TaxRates = { 0.09f, 0.15f, 0.19f, 0.24f };

        /// <summary>Kârın her dilimi kendi oranıyla vergilenir (sadece dilimi aşan kısım üst oranla).</summary>
        public static long ProgressiveTax(long taxable)
        {
            if (taxable <= 0) return 0;
            double tax = 0; long prev = 0;
            for (int i = 0; i < TaxRates.Length; i++)
            {
                long top = i < TaxBrackets.Length ? TaxBrackets[i] : long.MaxValue;
                if (taxable <= prev) break;
                long part = System.Math.Min(taxable, top) - prev;
                tax += part * (double)TaxRates[i];
                prev = top;
            }
            return (long)System.Math.Round(tax);
        }

        public static float EffectiveTaxRate(long taxable) => taxable <= 0 ? TaxRates[0] : ProgressiveTax(taxable) / (float)taxable;

        /// <summary>Dilim tablosu metni (Finans penceresi).</summary>
        public static string TaxBracketText
        {
            get
            {
                var sb = new System.Text.StringBuilder();
                long prev = 0;
                for (int i = 0; i < TaxRates.Length; i++)
                {
                    if (i < TaxBrackets.Length) sb.Append($"{Ft(prev)} – {Ft(TaxBrackets[i])}: %{TaxRates[i] * 100f:0}\n");
                    else sb.Append(Dil.F("{0} üstü: %{1:0}", Ft(prev), TaxRates[i] * 100f));
                    if (i < TaxBrackets.Length) prev = TaxBrackets[i];
                }
                return sb.ToString();
            }
        }

        // ---------- Geçici vergi (3 ayda bir peşin) ----------
        /// <summary>Bu yıl ödenen (ya da borca yazılan) geçici vergi; yıl sonu vergisinden düşülür.</summary>
        long geciciVergiOdenen;
        public long GeciciVergiOdenen => geciciVergiOdenen;

        /// <summary>Şu an çeyrek kapansa ödenecek geçici vergi: yılbaşından bu yana kârın kademeli vergisi − bu yıl ödenen.</summary>
        public long TahminiGeciciVergi => System.Math.Max(0L, ProgressiveTax(System.Math.Max(0L, Year.Profit)) - geciciVergiOdenen);

        /// <summary>Sıradaki geçici vergi tarihi (31 Mart, 30 Haziran, 30 Eylül; Aralık yıl sonu vergisi).</summary>
        public static string SiradakiVergiTarihi(int ay) => Faturalar.Etkin ? (ay == 12 ? Dil.L("31 Aralık (yıl sonu)") : Dil.L("ay sonu (her ay, fatura olarak)"))
            : ay <= 3 ? Dil.L("31 Mart") : ay <= 6 ? Dil.L("30 Haziran") : ay <= 9 ? Dil.L("30 Eylül") : Dil.L("31 Aralık (yıl sonu)");

        /// <summary>
        /// Çeyrek kapanınca (Nisan, Temmuz, Ekim başı) kademeli vergi peşin istenir: yılbaşından bu yana kârın vergisi − daha önce
        /// ödenen. Böylece vergi yıl sonunu beklemeden kâr marjını daraltır (oyun Mart'ta başlıyor, yıl sonu çok uzak).
        /// </summary>
        void GeciciVergiZamani()
        {
            if (GameBootstrap.I == null || !GameBootstrap.I.Started) return;
            int ay = GameClock.I.Month;
            if (Faturalar.Etkin)
            {
                // u126: Klasik oyunda geçici vergi her ay başı (Ocak hariç: yıl sonu vergisi) ve fatura olarak gelir: 7 gün süre,
                // geç kalana tahsilatçı ve haciz. Tutar aynı formül: yılbaşından bu yana kârın kademeli vergisi − önce istenen.
                // Fatura kesilince "istendi" sayılır (geciciVergiOdenen), ödeme kasadan sonra çıkar.
                if (ay == 1) return;
                long t = TahminiGeciciVergi;
                long yk = System.Math.Max(0L, Year.Profit);
                string onceki = GameClock.I.DateOf(GameClock.I.Day - 1);
                int sp = onceki.IndexOf(' ');
                string donem = sp > 0 ? onceki.Substring(sp + 1).Split(',')[0] : onceki;
                if (t <= 0)
                {
                    EventManager.I.Notify(Dil.F("Geçici vergi ({0}): ödenecek vergi yok (yılbaşından bu yana kâr {1}).", donem, Ft(yk)));
                    return;
                }
                geciciVergiOdenen += t;
                Faturalar.I.VergiFaturasiKes(t, donem,
                    Dil.F("Yılbaşından bu yana vergilendirilebilir kâr {0}, kademeli vergisi {1} ", Ft(yk), Ft(ProgressiveTax(yk))) +
                    Dil.F("(ortalama %{0:0.0}); daha önce istenen {1}. Kötü ay geçirene az, iyi ay geçirene çok. ", EffectiveTaxRate(yk) * 100f, Ft(geciciVergiOdenen - t)) +
                    Dil.L("Geçici vergiler yıl sonu vergisinden düşülür."));
                return;
            }
            if (ay != 4 && ay != 7 && ay != 10) return;
            int ceyrek = (ay - 1) / 3;
            long kar = System.Math.Max(0L, Year.Profit);
            long tax = TahminiGeciciVergi;
            if (tax <= 0)
            {
                EventManager.I.Notify(Dil.F("{0}. çeyrek geçici vergisi: ödenecek vergi yok (yılbaşından bu yana kâr {1}).", ceyrek, Ft(kar)));
                return;
            }
            string metin = Dil.F("Çeyrek kapandı. Yılbaşından bu yana vergilendirilebilir kâr {0}, kademeli vergisi ", Ft(kar)) +
                           Dil.F("{0} (ortalama %{1:0.0}); bu yıl daha önce ödenen geçici vergi {2}.\n\n", Ft(ProgressiveTax(kar)), EffectiveTaxRate(kar) * 100f, Ft(geciciVergiOdenen)) +
                           Dil.L("Geçici vergi yıl sonu vergisinden düşülür: yıl sonunda sadece kalan fark ödenir (fazlası iade edilir).\n\n") +
                           Dil.F("Ana kasanda {0} var.", Ft(money));
            EventManager.I.Push(new GameEvent(Dil.F("{0}. çeyrek geçici vergisi — Vergi Zamanı", ceyrek), metin)
                .Add(Dil.F("Şimdi öde ({0})", Ft(tax)), () => { geciciVergiOdenen += tax; PayTax(tax); })
                .Add(Dil.L("Ertele (+%10 ceza, her gün +%2 faiz, itibar düşer)"), () => { geciciVergiOdenen += tax; Postpone(tax); }));
        }

        void OnNewYear(int endedYear)
        {
            long taxable = System.Math.Max(0L, Year.Profit);
            long yillik = ProgressiveTax(taxable);
            long pesin = geciciVergiOdenen;
            long tax = yillik - pesin;
            LastTaxSummary = Dil.F("{0}. yıl → Gelir {1}, Gider {2}, ", endedYear, Ft(Year.Income), Ft(Year.Expenses)) +
                             Dil.F("Vergilendirilebilir kâr {0}, Kademeli vergi (ortalama %{1:0.0}) {2}", Ft(taxable), EffectiveTaxRate(taxable) * 100f, Ft(yillik)) +
                             (pesin > 0 ? Dil.F(", yıl içinde ödenen geçici vergi {0}, kalan {1}", Ft(pesin), Ft(System.Math.Max(0L, tax))) : "");
            Year = new PeriodStats();
            localTaxPaidThisYear = 0;
            geciciVergiOdenen = 0;
            if (tax < 0)
            {
                // Peşin ödenen yıllık vergiden fazla: fark iade edilir (gelir sayılmaz)
                money += -tax;
                Log(Dil.F("Vergi iadesi: {0}", Ft(-tax)));
                EventManager.I.Push(new GameEvent(Dil.F("{0}. Yıl Sonu", endedYear), Dil.F("Yıl içinde ödediğin geçici vergi yıllık vergiden fazla: {0} iade edildi.\n\n", Ft(-tax)) + LastTaxSummary));
                return;
            }

            if (tax <= 0)
            {
                EventManager.I.Push(new GameEvent(Dil.F("{0}. Yıl Sonu", endedYear),
                    (pesin > 0 ? Dil.L("Yıl içinde ödediğin geçici vergi yıllık vergiyi tam karşıladı, ek vergi yok.") : Dil.L("Bu yıl kâr olmadığı için vergi çıkmadı.")) +
                    "\n\n" + LastTaxSummary));
                return;
            }

            EventManager.I.Push(new GameEvent(Dil.F("{0}. Yıl Sonu — Vergi Zamanı", endedYear),
                    LastTaxSummary + Dil.F("\n\nAna kasanda {0} var.", Ft(money)))
                .Add(Dil.F("Şimdi öde ({0})", Ft(tax)), () => PayTax(tax))
                .Add(Dil.L("Ertele (+%10 ceza, her gün +%2 faiz, itibar düşer)"), () => Postpone(tax)));
        }

        public void PayTax(long amount)
        {
            money -= amount;
            Log(Dil.F("Vergi ödendi: {0}", Ft(amount)));
            EventManager.I.Notify(Dil.F("Vergi ödendi: {0}", Ft(amount)));
            CheckBankruptcy();
        }

        public void PayDebt()
        {
            if (taxDebt <= 0) return;
            long amount = taxDebt;
            taxDebt = 0;
            PayTax(amount);
        }

        // ---------- Kasa krizi, acil kredi ve iflas ----------
        [Header("Kasa krizi")]
        public int graceDays = 3;               // limitin altında kaç gün kalınca iflas
        public long emergencyLoanAmount = 400000;
        public float emergencyLoanInterest = 0.15f;
        public long bankLoanRemaining;          // acil kredi borcu (her gün taksit kesilir)
        public long bankLoanDaily;
        public bool emergencyLoanUsed;
        int daysUnderLimit;
        bool crisisWarned;

        /// <summary>Kasa limitin altına inince hemen iflas olmaz: uyarı gelir, acil kredi seçeneği ve birkaç gün süre verilir.</summary>
        void CheckBankruptcy()
        {
            if (bankrupt || money > bankruptcyLimit || crisisWarned) return;
            crisisWarned = true;
            var ev = new GameEvent(Dil.L("Kasa krizi!"),
                Dil.F("Kasa {0} oldu: ödemeleri karşılayamıyorsun. {1} gün içinde kasayı {2} üstüne çıkaramazsan iflas edersin.\n", Ft(money), graceDays, Ft(bankruptcyLimit)) +
                Dil.F("Kuryelerin hesaplarında {0}, yatacak {1} hakediş var.", Ft(TotalCourierBalances), Ft(TotalPendingPayouts)));
            if (!emergencyLoanUsed)
            {
                long total = (long)(emergencyLoanAmount * (1f + emergencyLoanInterest));
                ev.Add(Dil.F("Acil banka kredisi al (+{0}, 30 günde {1} geri ödenir)", Ft(emergencyLoanAmount), Ft(total)), TakeEmergencyLoan);
            }
            ev.Add(Dil.F("Toparlamaya çalış ({0} gün süre)", graceDays), null);
            EventManager.I.Push(ev);
        }

        void TakeEmergencyLoan()
        {
            emergencyLoanUsed = true;
            money += emergencyLoanAmount;
            bankLoanRemaining = (long)(emergencyLoanAmount * (1f + emergencyLoanInterest));
            bankLoanDaily = GameData.Round10(bankLoanRemaining / 30f);
            Log(Dil.F("+{0} acil banka kredisi", Ft(emergencyLoanAmount)));
            if (money > bankruptcyLimit) { crisisWarned = false; daysUnderLimit = 0; }
        }

        /// <summary>Gece: kredi taksiti ve iflas süresi.</summary>
        void DailyCrisisCheck()
        {
            if (bankLoanRemaining > 0)
            {
                long pay = System.Math.Min(bankLoanDaily, bankLoanRemaining);
                bankLoanRemaining -= pay;
                money -= pay;
                Year.byCategory[(int)ExpenseCategory.Diger] += pay;
                Today.byCategory[(int)ExpenseCategory.Diger] += pay;
                Log(Dil.F("−{0} acil kredi taksiti (kalan {1})", Ft(pay), Ft(bankLoanRemaining)));
            }
            if (bankrupt) return;
            if (money > bankruptcyLimit)
            {
                if (daysUnderLimit > 0) EventManager.I.Notify(Dil.L("Kasa toparlandı, iflas tehlikesi geçti."));
                daysUnderLimit = 0;
                crisisWarned = false;
                return;
            }
            daysUnderLimit++;
            if (!crisisWarned) CheckBankruptcy();
            if (daysUnderLimit < graceDays)
            {
                EventManager.I.Notify(Dil.F("Kasa krizi: {0} gün içinde toparlamazsan iflas.", graceDays - daysUnderLimit));
                return;
            }
            bankrupt = true;
            // u133: oyuncuda iflas akışı (tecrübe, kalır/gider, pano, aynı ayarlarla yeni şirket; ana menüye dönülmez).
            // Eskiden "Yeniden başla" tecrübe vermeden, kaydı silmeden ana menüye atıyordu; "Borçla devam et" de oyuncuya görünüyordu.
            if (!TestModu.Aktif)
            {
                IflasAkisi.Baslat(Dil.F("kasa {0} gün eksi kaldı (borç {1}), toparlanamadın", graceDays, Ft(-money)));
                return;
            }
            EventManager.I.Push(new GameEvent(Dil.L("İflas!"),
                    Dil.F("Şirketin borcu {0} oldu ve {1} gün içinde toparlanamadı. İflas ettin.", Ft(-money), graceDays))
                .Add(Dil.L("Borçla devam et (test)"), () => { bankrupt = false; daysUnderLimit = 0; crisisWarned = false; }));
        }
    }
}
