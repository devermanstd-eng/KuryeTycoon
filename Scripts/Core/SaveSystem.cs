using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace KuryeTycoon
{
    // =====================================================================
    // Kayıt dosyasının veri yapıları (JsonUtility: [Serializable] + public alanlar)
    // =====================================================================

    [System.Serializable]
    public class PeriodStatsSave
    {
        public long commission, fees, otherIncome, courierPay, boosts, rewards, penalties;
        public long payoutsPaid, cashCollected, loanPaid, depositNet;
        public int cashOrders, deliveries;
        public long[] byCategory;
        public long sermaye, yatirimHarcama;
    }

    [System.Serializable]
    public class PayoutSave
    {
        public int courierIndex;       // Couriers listesindeki sıra (−1: ayrılmış kurye)
        public string courierName;
        public long amount;
        public int payDay;
        public bool early;
    }

    [System.Serializable]
    public class EconomySave
    {
        public long money, taxDebt, depositsHeld;
        // Oyuncunun Ayarlar'dan değiştirdikleri
        public int baseFee, feePerKm, minProfit, minAssignProfit;
        public float bonusMultiplier;
        public bool showDailyReport, showWeeklyReport;
        // Raporlar
        public string lastDailyReport, lastDailyReportTitle, lastWeeklyReport, lastWeeklyReportTitle, lastTaxSummary;
        public PeriodStatsSave year, today, week;
        // Haftalık rapor sayaçları
        public int weekStartDay;
        public int weekBatched, weekCancelled, weekLost, weekHeavyLost, weekCancelledRejected, weekBusyLost;
        public int[] weekCancelByHour;
        public float repAtWeekStart;
        public int insurancePlan, insurancePlanChangeDay;
        public long insuranceIncomeTotal;
        public long cashAtWeekStart, lastWeekNet, cashAtLastReport;
        public List<string> weekDayDates = new List<string>();
        public List<int> weekDayDeliveries = new List<int>();
        public List<long> weekDayNets = new List<long>();
        // Kurye ödemeleri, vergi, acil kredi
        public List<PayoutSave> payouts = new List<PayoutSave>();
        public int nextSurpriseDay;
        public long localTaxPaidThisYear;
        public long geciciVergiOdenen;   // bu yıl ödenen geçici vergi (eski kayıtlarda 0)
        public long bankLoanRemaining, bankLoanDaily;
        public bool emergencyLoanUsed, crisisWarned, bankrupt;
        public int daysUnderLimit;
        public List<string> ledger = new List<string>();
    }

    [System.Serializable]
    public class ShopSave
    {
        public string name;
        public bool contracted, exclusive, rivalContracted, lowSatisfactionWarned;
        public int rivalMask;                  // birden çok rakip (eski kayıtlarda 0: rivalContracted'a bakılır)
        public float commissionBonus, prepMultiplier, satisfaction;
        public int ordersTotal, contractStartDay, contractEndDay, monthOrders, lastMonthOrders;
        public int negotiateCooldownUntil, resignBlockedUntil;
        public bool oncelikli;                 // öncelikli hazırlık anlaşması (eski kayıtlarda yok)
        public int oncelikDegisimGunu = -999;
        public float sadakat = -1f;            // dükkan sadakati (eski kayıtlarda -1: sözleşme yaşından tahmin)
        public int seviye;                     // ortaklık seviyesi (DukkanSeviyesi; eski kayıtlarda 0)
        public float kasa = -1f;               // dükkânın mali durumu (DukkanSagligi; eski kayıtlarda -1: 70)
        public float gunlukOrt = -1f;
        public bool batmaUyarildi;
        public int kapanisGunu = -1, destekBitis = -1;
        public float destekKomisyon;
    }

    [System.Serializable]
    public class CourierSave
    {
        public string json;                    // Courier'in bütün açık alanları (JsonUtility)
        public List<int> ownedVehicles = new List<int>();
        public List<int> equipment = new List<int>();
        public List<int> refusedKinds = new List<int>();
        public List<float> refusedUntil = new List<float>();
    }

    [System.Serializable]
    public class RivalSave
    {
        public float reputation;
        public int couriers, deliveriesLastWeek, priceWarDays;
        public int deliveriesThisWeek, myDeliveriesThisWeek, myDeliveriesLastWeek;
        public long money;
        // Aktif rakip (eski kayıtlarda activeVersion = 0)
        public int activeVersion;
        public float aggression, quality, warFactor;
        public int warDistrict, marketingDays, fundingCooldownUntil, fundingRounds;
        public int lastCourierRaidDay = -999;
        public List<float> shareHistory = new List<float>();
        // Birden çok rakip (activeVersion 2)
        public int warOwner;
        public List<Rakip> rakipler = new List<Rakip>();
        public int sonSatisTeklifiGunu = -999; // rakip satın alma teklifi (eski kayıtlarda yok)
        public int satilikRakip = -1, satilikSonGun;   // u132: açık satış teklifi (eski kayıtlarda yok)
        // Önceden duyurulan rakip hamleleri ve pazar payına göre tehdit seviyesi (eski kayıtlarda yok)
        public List<RakipTehdit> tehditler = new List<RakipTehdit>();
        public int tehditSeviyesi;
        // Bölge sadakati: görmezden gelinen fiyat savaşının kalıcı kaybı (eski kayıtlarda yok: hepsi 1)
        public float[] bolgeSadakat;
        public bool savasGormezden;
        public int sonGeriKazanmaGunu = -999;
    }

    [System.Serializable]
    public class LoanSave
    {
        public long principal, totalPaid;
        public long toplam;                    // faiz dahil geri ödenecek (eski kayıtlarda 0: anapara)
        public int trust, deliveriesMilestone;
        public bool finished, failed;
        public List<Installment> schedule = new List<Installment>();
    }

    [System.Serializable]
    public class OpsSave
    {
        public bool hasManager;
        public OpsPerson manager;
        public bool[] offerKinds;
        public int minDeliveries, monthlyBudget;
        public bool replaceWornBags, warnDirtyBags;
        public long spentThisMonth;
    }

    [System.Serializable]
    public class SaveData
    {
        public int version;
        public string savedAt;                 // gerçek tarih/saat
        public string gameDate;                // oyun içi tarih metni
        public int companyDay;

        // Şirket
        public string companyName;
        public Color primary, secondary;
        // Arma (simge -1 = baş harf, desen 0 = düz). armaVar eski kayıtlarda false: alanlar okunmaz, harf / düz / ikincil renk
        // sayılır (JsonUtility eksik alanı 0 bırakır: 0 "ilk simge" ve saydam siyah demek olurdu). Okurken ArmaVeri.Kayittan kullan.
        public bool armaVar;
        public int armaSimge = -1, armaDesen;
        public int armaSekil;   // armanın şekli (UiArma.Sekiller); şekilden önceki kayıtlarda yok: 0 = yuvarlak köşeli kare
        public Color armaRenk;
        // armanın zemin ve desen rengi; alfa 0 (bu alanlardan önceki kayıtlar dahil) = otomatik: ana / ikincil renk
        public Color armaZeminRenk, armaDesenRenk;
        public float reputation;

        // Zaman ve harita
        public float totalMinutes;
        public int startDay;
        public int mapSeed;
        // İki haftalık itibar (eski kayıtlarda yok: itibar olay etkisi olarak devam eder)
        public float[] itibarToplam;
        public int[] itibarAdet;
        public int itibarGun;
        public float itibarOlay;
        public int unlockLevel;
        public List<ShopSave> shops = new List<ShopSave>();
        public int weather;

        // Sistemler
        public EconomySave economy;
        public List<CourierSave> couriers = new List<CourierSave>();
        public int equipmentPayment;
        public int[] gearStock;
        public bool autoAssign, prioritizeProfit;
        public bool otoAtamaKilitli;   // u128 (eski kayıtta yok = açık)
        public string campaignJson;
        public int[] upgradeLevels;
        public List<SupportAgent> support = new List<SupportAgent>();
        public int supportHandledThisMonth;
        public OpsSave ops;
        public RivalSave rival;
        public KayitSave kayit;               // kurye kayıt hunisi (eski kayıtlarda null)
        public GoalSave goals;
        public LoanSave loan;
        public List<DayRecord> history = new List<DayRecord>();
        public List<string> milestoneIds = new List<string>();
        public List<string> milestoneDates = new List<string>();
        public List<string> feed = new List<string>();
        public GuideSave guide;                // rehber adımı ve açılan menüler (eski kayıtlarda yok)
        public int difficulty;                 // DifficultyLevel (eski kayıtlarda 0 = Normal)
        public DarkStoreSave darkStore;        // kendi marketin (eski kayıtlarda yok)
        public CityEventsSave cityEvents;
        public MessagesSave messages;
        public TelemetrySave telemetry;        // hata ayıklama sayaçları (eski kayıtlarda yok)
        public CrisisSave crisis;              // krizler ve kalıcı kararlar (eski kayıtlarda yok)
        public int senaryo;                    // Senaryo.Tur (eski kayıtlarda 0 = Klasik)
        public int senaryoDurum;
        public int gunlukTohum;
        public int anlatici = 1;               // Anlatici.Tur (eski kayıtlarda Klasik)
        public HizmetSave hizmet;              // ekspres ve planlı teslimat (eski kayıtlarda yok)
        public KargoSave kargo;                // kargo deposu ve sayıları (eski kayıtlarda yok)
        public GunPlaniSave gunPlani;          // grip dalgası (eski kayıtlarda yok)
        public int sehirNo;                    // Marka: oyunun şehri (0 = Northbrook; eski kayıtlarda 0)
        public string sehirPlani;              // organik şehir planının kimliği (SehirPlani.Kimlik: sürüm:tohum:boyut; eski kayıtlarda boş)
        public long kayitUtc;                  // kaydın gerçek zamanı (UTC tick): oyun kapalıyken kazanç için
        public List<string> agacBonuslari;     // gelişim ağacında alınan küçük düğümler (eski kayıtlarda yok)
        public AbonelikSave abonelik;          // abonelik (eski kayıtlarda yok)
        public RestoranReklamSave reklam;      // restoran reklamları (eski kayıtlarda yok)
        public YatirimSave yatirim;            // yatırım turları (eski kayıtlarda yok)
        public IsletmeSave isletme;            // işletme teslimatı ortakları (eski kayıtlarda yok)
        public SezonSave sezon;                // sezonluk etkinlikler (eski kayıtlarda yok)
        public SanalMutfakSave mutfak;         // sanal mutfak (eski kayıtlarda yok)
        public ArGeSave arge;                  // Ar-Ge (eski kayıtlarda yok)
        public KutlamaSave kutlama;            // seri ve rekorlar (eski kayıtlarda yok)
        public BolgeSave bolge;                // bölge müdürleri (eski kayıtlarda yok)
        public int[] filoMerkezi;              // bölge başına filo merkezi seviyesi (FiloMerkezi; eski kayıtlarda yok)
        public FaturaSave fatura;              // fatura döngüsü, kartlar, tefeci, kumar (u80; eski kayıtlarda yok)
        public DolandiricilikSave dolandiricilik;   // iade politikası, kara liste, şaka adresleri (eski kayıtlarda yok)
    }

    // =====================================================================

    /// <summary>
    /// Kayıt sistemi (3 kayıt yuvası, JSON). Oyun her gece gün sonundan sonra, açık ya da sırada bekleyen
    /// olay kartı kalmayınca otomatik kaydeder (bekleyen bir karar kayıtla kaybolmasın diye). ESC menüsünden elle de kaydedilir.
    ///
    /// Bilerek kaydedilmeyenler: yoldaki/bekleyen siparişler (yüklemede iptal olur; gece kaydedildiği için genelde 0–2),
    /// kuryelerin yoldaki konumu (hepsi merkez ofiste başlar), iş başvuruları ve aday listeleri (yeniden gelir),
    /// rakibin haritadaki kuryeleri (yeniden oluşur), hava (yeniden belirlenir). Denge sabitleri (kira, sipariş oranı vb.)
    /// kayda yazılmaz: koddaki güncel değerler kullanılır, böylece denge değişiklikleri eski kayıtlara da yansır.
    /// </summary>
    public class SaveSystem : MonoBehaviour
    {
        public static SaveSystem I { get; private set; }

        // 2: yeni şehir planı (Başkent düzeni) ve sadeleştirilmiş kurallar (depozito, nakit borcu, hijyen, habersiz vergi yok)
        public const int Version = 2;

        /// <summary>Kayıt oyunun eski bir sürümünden mi? (Açılır ama dükkan/kurye yerleri ve denge tutmayabilir.)</summary>
        public static bool IsOld(SaveData d) => d != null && d.version < Version;
        [Tooltip("Her gece gün sonundan sonra otomatik kaydet")]
        public bool autoSave = true;

        public string LastSaveText { get; private set; } = "";
        bool autosavePending;

        // ---------- Kayıt yuvaları (3): 1. yuva eski "kayit.json" (eski kayıtlar bozulmasın) ----------
        public const int SlotCount = 3;
        const string SlotKey = "KuryeTycoon.KayitYuvasi";
        static int slotCache = -1;

        /// <summary>Şu an kullanılan yuva (0–2). Oyun bu yuvaya kaydeder, "Kayıtlı oyuna devam et" bu yuvadan yükler.</summary>
        public static int Slot
        {
            get
            {
                if (slotCache < 0) slotCache = Mathf.Clamp(PlayerPrefs.GetInt(SlotKey, 0), 0, SlotCount - 1);
                return slotCache;
            }
            set
            {
                slotCache = Mathf.Clamp(value, 0, SlotCount - 1);
                PlayerPrefs.SetInt(SlotKey, slotCache);
                PlayerPrefs.Save();
                Tecrube.YuvayaGec(slotCache);   // u98: tecrübe ve marka yuvaya bağlı
            }
        }

        // Organik şehrin kayıtları ayrı dosyalarda: kare konumları ızgara şehirle uyuşmaz (eski kayıtlar bozulmasın)
        static string Onek => CityMap.Organik ? "organik_" : "";
        public static string SlotPath(int slot) =>
            Path.Combine(Application.persistentDataPath, Onek + (slot <= 0 ? "kayit.json" : $"kayit_{slot + 1}.json"));
        static string SlotBackupPath(int slot) =>
            Path.Combine(Application.persistentDataPath, Onek + (slot <= 0 ? "kayit_onceki.json" : $"kayit_{slot + 1}_onceki.json"));

        public static string SavePath => SlotPath(Slot);
        static string BackupPath => SlotBackupPath(Slot);

        public static bool SlotHasSave(int slot) => File.Exists(SlotPath(slot));

        /// <summary>Yuvadaki kaydı siler (yedek dosyası da).</summary>
        public static void DeleteSlot(int slot)
        {
            try
            {
                if (File.Exists(SlotPath(slot))) File.Delete(SlotPath(slot));
                if (File.Exists(SlotBackupPath(slot))) File.Delete(SlotBackupPath(slot));
            }
            catch (System.Exception ex) { Debug.LogWarning($"Kayıt silinemedi: {ex.Message}"); }
        }

        /// <summary>İlk boş yuva (hepsi doluysa −1).</summary>
        public static int FirstEmptySlot()
        {
            for (int i = 0; i < SlotCount; i++) if (!SlotHasSave(i)) return i;
            return -1;
        }

        static string Ft(long v) => GameData.Ft(v);

        void Awake() { I = this; }

        /// <summary>Oyun başlarken (yeni ya da yüklenmiş) çağrılır.</summary>
        public void Init()
        {
            GameClock.I.OnNewDay += () => autosavePending = true;
        }

        void Update()
        {
            if (!autosavePending || !autoSave || GameBootstrap.I == null || !GameBootstrap.I.Started) return;
            if (!CanSaveNow) return;
            autosavePending = false;
            Save(true);
        }

        /// <summary>Açık ya da sırada bekleyen olay kartı yoksa kaydedilebilir.</summary>
        public static bool CanSaveNow => EventManager.I != null && EventManager.I.Idle;

        public static bool HasSave => File.Exists(SavePath);

        public static SaveData ReadSave() => ReadSave(Slot);

        public static SaveData ReadSave(int slot)
        {
            try
            {
                if (!SlotHasSave(slot)) return null;
                var d = JsonUtility.FromJson<SaveData>(File.ReadAllText(SlotPath(slot)));
                return d != null && d.economy != null ? d : null;
            }
            catch (System.Exception ex)
            {
                Debug.LogWarning($"Kayıt okunamadı: {ex.Message}");
                return null;
            }
        }

        public static string Summary(SaveData d) =>
            d == null ? "" : Dil.F("{0} · {1}. gün ({2}) · kasa {3} · kaydedildi: {4}", d.companyName, d.companyDay, (d.totalMinutes > 0f ? GameClock.DateTextOf(d.totalMinutes) : d.gameDate), Ft(d.economy.money), d.savedAt);

        public bool Save(bool auto)
        {
            if (TestModu.Aktif)
            {
                // Otomatik test oyuncunun kayıtlarının üstüne yazmasın
                if (!auto && EventManager.I != null) EventManager.I.Notify(Dil.L("Otomatik test sırasında kayıt kapalı."));
                return false;
            }
            if (!CanSaveNow)
            {
                EventManager.I.Notify(Dil.L("Kaydetmek için önce açık kartı kapat."));
                return false;
            }
            try
            {
                string json = JsonUtility.ToJson(Capture(), true);
                Directory.CreateDirectory(Application.persistentDataPath);
                string tmp = SavePath + ".tmp";
                File.WriteAllText(tmp, json);
                if (File.Exists(SavePath)) File.Copy(SavePath, BackupPath, true);
                File.Copy(tmp, SavePath, true);
                File.Delete(tmp);
                LastSaveText = $"{GameClock.I.DateOf(GameClock.I.Day)} {GameClock.I.Hour:00}:{GameClock.I.Minute:00}";
                if (!auto) EventManager.I.Notify(Dil.F("Oyun kaydedildi ({0}. yuva).", Slot + 1));
                return true;
            }
            catch (System.Exception ex)
            {
                Debug.LogError($"Kayıt başarısız: {ex}");
                EventManager.I.Notify(Dil.F("Kayıt başarısız: {0}", ex.Message));
                return false;
            }
        }

        // ================================================================== kaydet

        public static PeriodStatsSave ToSave(PeriodStats s)
        {
            if (s == null) return null;
            return new PeriodStatsSave
            {
                commission = s.commission, fees = s.fees, otherIncome = s.otherIncome, courierPay = s.courierPay,
                boosts = s.boosts, rewards = s.rewards, penalties = s.penalties, payoutsPaid = s.payoutsPaid,
                cashCollected = s.cashCollected, loanPaid = s.loanPaid, depositNet = s.depositNet,
                cashOrders = s.cashOrders, deliveries = s.deliveries,
                byCategory = (long[])s.byCategory.Clone(),
                sermaye = s.sermaye, yatirimHarcama = s.yatirimHarcama
            };
        }

        public static PeriodStats FromSave(PeriodStatsSave d)
        {
            var s = new PeriodStats();
            if (d == null) return s;
            s.commission = d.commission; s.fees = d.fees; s.otherIncome = d.otherIncome; s.courierPay = d.courierPay;
            s.boosts = d.boosts; s.rewards = d.rewards; s.penalties = d.penalties; s.payoutsPaid = d.payoutsPaid;
            s.cashCollected = d.cashCollected; s.loanPaid = d.loanPaid; s.depositNet = d.depositNet;
            s.cashOrders = d.cashOrders; s.deliveries = d.deliveries;
            s.sermaye = d.sermaye; s.yatirimHarcama = d.yatirimHarcama;
            if (d.byCategory != null)
                System.Array.Copy(d.byCategory, s.byCategory, Mathf.Min(d.byCategory.Length, s.byCategory.Length));
            return s;
        }

        /// <summary>Hata ayıklama raporu için kaydın o anki hali (dosyaya yazmaz).</summary>
        public SaveData CaptureForDebug() => Capture();

        SaveData Capture()
        {
            var clock = GameClock.I;
            var cm = CourierManager.I;
            var d = new SaveData
            {
                version = Version,
                savedAt = System.DateTime.Now.ToString("yyyy-MM-dd HH:mm"),   // dil:yok
                gameDate = clock.DateText,
                companyDay = clock.CompanyDay,
                companyName = CompanyProfile.Name,
                primary = CompanyProfile.Primary,
                secondary = CompanyProfile.Secondary,
                armaVar = true,
                armaSimge = CompanyProfile.ArmaSimge,
                armaDesen = CompanyProfile.ArmaDesen,
                armaSekil = CompanyProfile.ArmaSekil,
                armaRenk = CompanyProfile.ArmaRenk,
                armaZeminRenk = CompanyProfile.ArmaZeminRenk,
                armaDesenRenk = CompanyProfile.ArmaDesenRenk,
                reputation = CompanyProfile.Reputation,
                itibarToplam = Itibar.KayitToplam(), itibarAdet = Itibar.KayitAdet(), itibarGun = Itibar.KayitGun, itibarOlay = Itibar.OlayEtkisi,
                senaryo = (int)Senaryo.Secili, senaryoDurum = Senaryo.Durum, gunlukTohum = Senaryo.GunlukTohum, anlatici = (int)Anlatici.Secili,
                totalMinutes = clock.TotalMinutes,
                startDay = clock.StartDay,
                mapSeed = GameBootstrap.I.MapSeed,
                unlockLevel = CityMap.I.UnlockLevel,
                weather = (int)WeatherSystem.I.Current,
                economy = EconomyManager.I.CaptureSave(cm.Couriers),
                equipmentPayment = (int)cm.equipmentPayment,
                gearStock = (int[])cm.gearStock.Clone(),
                autoAssign = OrderManager.I.autoAssign,
                otoAtamaKilitli = OrderManager.I.otoAtamaKilitli,
                prioritizeProfit = OrderManager.I.prioritizeProfit,
                campaignJson = JsonUtility.ToJson(CampaignManager.I),
                upgradeLevels = UpgradeManager.I.CaptureLevels(),
                supportHandledThisMonth = SupportManager.I.handledThisMonth,
                ops = OperationsManager.I.CaptureSave(),
                rival = RivalCompany.I.CaptureSave(),
                kayit = KayitSistemi.I != null ? KayitSistemi.I.CaptureSave() : null,
                goals = GoalManager.I != null ? GoalManager.I.CaptureSave() : null,
                loan = FamilyLoan.I.CaptureSave(),
                guide = Guide.I != null ? Guide.I.CaptureSave() : null,
                difficulty = (int)Difficulty.Level,
                darkStore = DarkStore.I != null ? DarkStore.I.CaptureSave() : null,
                cityEvents = CityEvents.I != null ? CityEvents.I.CaptureSave() : null,
                crisis = CrisisManager.I != null ? CrisisManager.I.CaptureSave() : null,
                messages = CourierMessages.I != null ? CourierMessages.I.CaptureSave() : null,
                telemetry = Telemetry.Capture(),
                hizmet = HizmetSeviyeleri.I != null ? HizmetSeviyeleri.I.Kaydet() : null,
                kargo = KargoAnlasmasi.I != null ? KargoAnlasmasi.I.Kaydet() : null,
                gunPlani = GunPlani.I != null ? GunPlani.I.Kaydet() : null,
                sehirNo = Marka.AktifSehir,
                sehirPlani = CityMap.Organik ? SehirPlani.Kimlik : "",
                kayitUtc = System.DateTime.UtcNow.Ticks,
                agacBonuslari = GelisimAgaci.Kaydet(),
                abonelik = Abonelik.I != null ? Abonelik.I.Kaydet() : null,
                reklam = RestoranReklam.I != null ? RestoranReklam.I.Kaydet() : null,
                yatirim = Yatirim.I != null ? Yatirim.I.Kaydet() : null,
                isletme = IsletmeTeslimati.I != null ? IsletmeTeslimati.I.Kaydet() : null,
                sezon = SezonEtkinlikleri.I != null ? SezonEtkinlikleri.I.Kaydet() : null,
                mutfak = SanalMutfak.I != null ? SanalMutfak.I.Kaydet() : null,
                arge = ArGe.I != null ? ArGe.I.Kaydet() : null,
                kutlama = Kutlama.I != null ? Kutlama.I.Kaydet() : null,
                bolge = BolgeMudurleri.I != null ? BolgeMudurleri.I.Kaydet() : null,
                filoMerkezi = FiloMerkezi.Kaydet(),
                fatura = Faturalar.I != null ? Faturalar.I.Kaydet() : null,
                dolandiricilik = Dolandiricilik.Kaydet()
            };

            foreach (var s in CityMap.I.Shops)
                if (!s.own)   // kendi marketin ayrıca kaydedilir (darkStore)
                d.shops.Add(new ShopSave
                {
                    name = s.def.name, contracted = s.contracted, exclusive = s.exclusive, rivalContracted = s.rivalContracted, rivalMask = s.rivalMask,
                    lowSatisfactionWarned = s.lowSatisfactionWarned, commissionBonus = s.commissionBonus,
                    prepMultiplier = s.prepMultiplier, satisfaction = s.satisfaction, ordersTotal = s.ordersTotal,
                    contractStartDay = s.contractStartDay, contractEndDay = s.contractEndDay, monthOrders = s.monthOrders,
                    lastMonthOrders = s.lastMonthOrders, negotiateCooldownUntil = s.negotiateCooldownUntil,
                    resignBlockedUntil = s.resignBlockedUntil, oncelikli = s.oncelikli, oncelikDegisimGunu = s.oncelikDegisimGunu,
                    sadakat = s.sadakat, seviye = s.seviye,
                    kasa = s.kasa, gunlukOrt = s.gunlukOrt, batmaUyarildi = s.batmaUyarildi, kapanisGunu = s.kapanisGunu,
                    destekBitis = s.destekBitis, destekKomisyon = s.destekKomisyon
                });

            foreach (var c in cm.Couriers)
            {
                var cs = new CourierSave { json = JsonUtility.ToJson(c) };
                foreach (var v in c.ownedVehicles) cs.ownedVehicles.Add((int)v);
                foreach (var k in c.equipment) cs.equipment.Add((int)k);
                foreach (var kv in c.equipRefusedUntil) { cs.refusedKinds.Add((int)kv.Key); cs.refusedUntil.Add(kv.Value); }
                d.couriers.Add(cs);
            }

            d.support.AddRange(SupportManager.I.Agents);
            if (StatsHistory.I != null) d.history.AddRange(StatsHistory.I.Days);
            if (Milestones.I != null)
            {
                d.milestoneIds = Milestones.I.SaveIds();
                d.milestoneDates = Milestones.I.SaveDates();
            }
            var feed = EventManager.I.Feed;
            for (int i = Mathf.Max(0, feed.Count - 30); i < feed.Count; i++) d.feed.Add(feed[i]);
            return d;
        }

        // ================================================================== yükle

        /// <summary>
        /// Harita ve 3D şehir kurulduktan, sistemler Init edildikten sonra GameBootstrap.LoadGame çağırır.
        /// Sıra önemli: önce dükkanlar ve kuryeler, sonra onlara bağlı ekonomi (kurye ödemeleri).
        /// </summary>
        public static void ApplyAfterInit(SaveData d)
        {
            var cm = CourierManager.I;
            Difficulty.Level = (DifficultyLevel)Mathf.Clamp(d.difficulty, 0, 2);

            // Harita: bölge ve dükkan sözleşmeleri
            CityMap.I.RestoreUnlockLevel(d.unlockLevel);
            // Kayıt başka bir şehir planıyla alınmışsa (plan yeniden üretildi): dükkânlar bu haritada tohumla yeniden dağıtılır,
            // kayıttaki depo / market / mutfak yerleri geçersizse en yakın boş dükkân yerine taşınır (CityMap.AddOwnShop);
            // sözleşmeler ada göre eşleşir, kuryeler merkez ofisten başlar. Oyuncuya haber verilir.
            bool planDegisti = CityMap.Organik && (d.sehirPlani ?? "") != SehirPlani.Kimlik;
            if (planDegisti)
            {
                Debug.LogWarning($"Kurye Tycoon: kayıt başka bir şehir planıyla alınmış (kayıt: \"{d.sehirPlani}\", şimdi: \"{SehirPlani.Kimlik}\"). " +
                                 Dil.L("Dükkân ve depo yerleri yeni haritaya göre yeniden yerleşti."));
                if (EventManager.I != null)
                    EventManager.I.Notify(Dil.L("Şehrin haritası yenilendi: dükkânlar ve depoların yeni adreslerine taşındı. Sözleşmelerin, kuryelerin ve kasan aynı."));
            }
            foreach (var ss in d.shops)
            {
                string ad = GameData.GuncelDukkanAdi(ss.name);   // eski kayıt: dükkan adları değişti
                var s = CityMap.I.Shops.Find(x => x.def.name == ad);
                if (s == null) continue;
                s.contracted = ss.contracted; s.exclusive = ss.exclusive; s.rivalMask = ss.rivalMask != 0 ? ss.rivalMask : (ss.rivalContracted ? 1 : 0);
                s.lowSatisfactionWarned = ss.lowSatisfactionWarned; s.commissionBonus = ss.commissionBonus;
                s.prepMultiplier = ss.prepMultiplier; s.satisfaction = ss.satisfaction; s.ordersTotal = ss.ordersTotal;
                s.contractStartDay = ss.contractStartDay; s.contractEndDay = ss.contractEndDay; s.monthOrders = ss.monthOrders;
                s.lastMonthOrders = ss.lastMonthOrders; s.negotiateCooldownUntil = ss.negotiateCooldownUntil;
                s.resignBlockedUntil = ss.resignBlockedUntil;
                s.kasa = ss.kasa < 0f ? 70f : ss.kasa; s.gunlukOrt = ss.gunlukOrt; s.batmaUyarildi = ss.batmaUyarildi;
                s.kapanisGunu = ss.kapanisGunu; s.destekBitis = ss.destekBitis; s.destekKomisyon = ss.destekKomisyon;
                s.oncelikli = ss.oncelikli && s.contracted; s.oncelikDegisimGunu = ss.oncelikDegisimGunu;
                s.sadakat = ss.sadakat >= 0f ? ss.sadakat : DukkanSadakati.EskiKayitTahmini(s, GameClock.I.Day);
                s.seviye = Mathf.Max(0, ss.seviye);
            }
            if (DarkStore.I != null) DarkStore.I.RestoreSave(d.darkStore);
            if (HizmetSeviyeleri.I != null) HizmetSeviyeleri.I.Yukle(d.hizmet);
            if (KargoAnlasmasi.I != null) KargoAnlasmasi.I.Yukle(d.kargo);
            if (GunPlani.I != null) GunPlani.I.Yukle(d.gunPlani);
            GelisimAgaci.Yukle(d.agacBonuslari);
            FiloMerkezi.Yukle(d.filoMerkezi);
            Dolandiricilik.Yukle(d.dolandiricilik);
            if (Abonelik.I != null) Abonelik.I.Yukle(d.abonelik);
            if (RestoranReklam.I != null) RestoranReklam.I.Yukle(d.reklam);
            if (Yatirim.I != null) Yatirim.I.Yukle(d.yatirim);
            if (IsletmeTeslimati.I != null) IsletmeTeslimati.I.Yukle(d.isletme);
            if (SezonEtkinlikleri.I != null) SezonEtkinlikleri.I.Yukle(d.sezon);
            if (SanalMutfak.I != null) SanalMutfak.I.Yukle(d.mutfak);
            if (ArGe.I != null) ArGe.I.Yukle(d.arge, d.kayitUtc);
            if (Faturalar.I != null) Faturalar.I.Yukle(d.fatura);
            CityMap.I.RefreshColors();
            if (d.gearStock != null)
                for (int i = 0; i < cm.gearStock.Length && i < d.gearStock.Length; i++) cm.gearStock[i] = d.gearStock[i];

            // Kuryeler (merkez ofiste başlarlar)
            foreach (var cs in d.couriers)
            {
                var c = cm.SpawnRestored();
                JsonUtility.FromJsonOverwrite(cs.json, c);
                c.ownedVehicles.Clear();
                foreach (int v in cs.ownedVehicles) c.ownedVehicles.Add((VehicleKind)v);
                if (c.ownedVehicles.Count == 0) c.ownedVehicles.Add(c.vehicle);
                c.equipment.Clear();
                foreach (int k in cs.equipment) c.equipment.Add((EquipmentKind)k);
                if (c.depositGear == null) c.depositGear = new List<EquipmentKind>();
                c.MigrateGear();   // eski kayıt: başlangıç kiti depozitosu yeni sisteme
                c.equipRefusedUntil.Clear();
                for (int i = 0; i < cs.refusedKinds.Count && i < cs.refusedUntil.Count; i++)
                    c.equipRefusedUntil[(EquipmentKind)cs.refusedKinds[i]] = cs.refusedUntil[i];
                c.AfterLoad();
            }
            cm.equipmentPayment = (EquipmentPayment)Mathf.Clamp(d.equipmentPayment, 0, 2);

            // Ekonomi (kurye ödemeleri kuryelere bağlanır)
            EconomyManager.I.RestoreSave(d.economy, cm.Couriers);

            // Diğer sistemler
            OrderManager.I.autoAssign = d.autoAssign;
            OrderManager.I.otoAtamaKilitli = d.otoAtamaKilitli;
            OrderManager.I.prioritizeProfit = d.prioritizeProfit;
            if (!string.IsNullOrEmpty(d.campaignJson)) JsonUtility.FromJsonOverwrite(d.campaignJson, CampaignManager.I);
            UpgradeManager.I.RestoreLevels(d.upgradeLevels);
            SupportManager.I.Agents.Clear();
            if (d.support != null) SupportManager.I.Agents.AddRange(d.support);
            foreach (var a in SupportManager.I.Agents) a.name = GameData.GuncelIsim(a.name);
            SupportManager.I.handledThisMonth = d.supportHandledThisMonth;
            if (d.ops != null) OperationsManager.I.RestoreSave(d.ops);
            if (OperationsManager.I.Manager != null) OperationsManager.I.Manager.name = GameData.GuncelIsim(OperationsManager.I.Manager.name);
            foreach (var c in CourierManager.I.Couriers) c.courierName = GameData.GuncelIsim(c.courierName);   // eski kayıt: isimler değişti
            if (d.rival != null) RivalCompany.I.RestoreSave(d.rival);
            if (d.kayit != null && KayitSistemi.I != null) KayitSistemi.I.RestoreSave(d.kayit);
            if (KayitSistemi.I != null) foreach (var k in KayitSistemi.I.Adaylar) if (k.aday != null) k.aday.name = GameData.GuncelIsim(k.aday.name);
            if (d.goals != null && GoalManager.I != null) GoalManager.I.RestoreSave(d.goals);
            WeatherSystem.I.Restore((WeatherKind)d.weather);
            if (StatsHistory.I != null) StatsHistory.I.Restore(d.history);
            if (Kutlama.I != null) Kutlama.I.Yukle(d.kutlama);   // geçmişten sonra: eski kayıtta rekorlar geçmişten çıkar
            if (BolgeMudurleri.I != null) BolgeMudurleri.I.Yukle(d.bolge);
            if (Milestones.I != null) Milestones.I.Restore(d.milestoneIds, d.milestoneDates);
            if (d.feed != null) EventManager.I.Feed.AddRange(d.feed);
            if (Guide.I != null) Guide.I.RestoreSave(d.guide);
            if (CityEvents.I != null) CityEvents.I.RestoreSave(d.cityEvents);
            // Plan değiştiyse (ör. u64 90 × 88 → u65 144 × 134): süren şehir etkinliğinin kayıtlı yeri eski haritanın karesidir
            // (eski meydan / park); yeni haritada rastgele bir sokağa düşmesin diye yeni meydana taşınır.
            if (planDegisti && CityEvents.I != null)
                foreach (var etkinlik in CityEvents.I.Events)
                    if (etkinlik != null && etkinlik.HasSpot) { etkinlik.spotX = CityMap.PlazaCenter.x; etkinlik.spotY = CityMap.PlazaCenter.y; }
            if (CrisisManager.I != null) CrisisManager.I.RestoreSave(d.crisis);
            if (CourierMessages.I != null) CourierMessages.I.RestoreSave(d.messages);
            Telemetry.Restore(d.telemetry);   // null / eski kayıt: rehber yok, menüler şarta göre açılır
        }
    }
}
