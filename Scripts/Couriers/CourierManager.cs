using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>Teklif edilen ekipmanı kim öder.</summary>
    public enum EquipmentPayment { Sirket, YariYariya, Kurye }

    public enum OfferResult { Kabul, Ret, Yapilamadi }

    /// <summary>Kurye adayı (kayıt sürecindeki kişinin özellikleri).</summary>
    [System.Serializable]
    public class CourierCandidate
    {
        public string name;
        public VehicleKind vehicle;
        public bool alsoOwnsBike;      // motorlu araç sahibinin yedekte bisikleti de var
        public VehicleKind dreamVehicle; // parası olursa almak istediği araç
        public Occupation occupation;
        public int scheduleSeed;       // öğrenciyse ders programı
        public float speedSkill, care, politeness, stamina;
        public float tidiness;
        public float pickiness;
        public List<int> ozellikler = new List<int>();   // kalıcı özellikler (KuryeOzellik)
        public int efsane = -1;        // efsane kurye türü (KuryeKariyer), −1 sıradan
        public int level = 1;
        public bool insured;           // kendi parasıyla sigortalı
        public long savings;           // birikimi
        public string note = "";
        public float expiresAt;
    }

    /// <summary>
    /// Başvurular, işe alım / çıkarma (ücretsiz), ekipman,
    /// günlük moral, izin, hastalık, kaza, arıza, araç yükseltme ve sigorta.
    /// Kuryeler serbest çalışır: zam istemez, kendi araçlarını ve sigortalarını kendileri öder.
    /// </summary>
    public class CourierManager : MonoBehaviour
    {
        public static CourierManager I { get; private set; }

        public readonly List<Courier> Couriers = new List<Courier>();
        public readonly List<CourierCandidate> Applications = new List<CourierCandidate>();
        public int maxApplications = 6;

        Transform root;
        bool ready;

        static string Ft(long v) => GameData.Ft(v);

        void Awake() { I = this; }

        public void Init()
        {
            root = new GameObject("Kuryeler").transform;
            root.SetParent(transform, false);
            // Eski "başvuru" sistemi yerine kayıt hunisi (KayitSistemi): insanlar kendileri kaydolur, süreçten geçer
            if (KayitSistemi.I != null) KayitSistemi.I.Init();
            GameClock.I.OnNewDay += OnNewDay;
            GameClock.I.OnNewMonth += () => { foreach (var c in Couriers) c.pickupCancelsThisMonth = 0; };
            ready = true;
        }

        public int OnlineCount
        {
            get
            {
                int n = 0;
                foreach (var c in Couriers) if (c.IsOnline) n++;
                return n;
            }
        }

        void Update()
        {
            if (!ready || GameClock.I == null || GameClock.I.DeltaMinutes <= 0f) return;
            float now = GameClock.I.TotalMinutes;

            for (int i = Applications.Count - 1; i >= 0; i--)
                if (now >= Applications[i].expiresAt) Applications.RemoveAt(i);

        }

        public static string ShortOccupation(Occupation o)
        {
            switch (o)
            {
                case Occupation.OfisCalisani: return Dil.L("ofis çalışanı");
                case Occupation.HaftaSonu: return Dil.L("hafta sonu");
                case Occupation.Ogrenci: return Dil.L("öğrenci");
                case Occupation.Vardiyali: return Dil.L("vardiyalı işçi");
                case Occupation.Emekli: return Dil.L("emekli");
                case Occupation.Ebeveyn: return Dil.L("ebeveyn");
                case Occupation.GeceKuryesi: return Dil.L("gece kuryesi");
                default: return Dil.L("tam zamanlı");
            }
        }


        static Occupation RandomOccupation()
        {
            float r = Random.value;
            // Gerçekte kuryelerin çoğu geçimini bu işten sağlar; öğle yoğunluğunu da onlar karşılar
            if (r < 0.30f) return Occupation.TamZamanli;    // %30
            if (r < 0.42f) return Occupation.OfisCalisani;  // %12
            if (r < 0.60f) return Occupation.Ogrenci;       // %18
            if (r < 0.70f) return Occupation.HaftaSonu;     // %10
            if (r < 0.80f) return Occupation.Vardiyali;     // %10
            if (r < 0.87f) return Occupation.Emekli;        // %7
            if (r < 0.95f) return Occupation.Ebeveyn;       // %8
            return Occupation.GeceKuryesi;                  // %5
        }

        static float InsureChance(VehicleKind v)
        {
            switch (v)
            {
                case VehicleKind.Bisiklet: return 0.35f;
                case VehicleKind.EScooter: return 0.5f;
                case VehicleKind.Motosiklet: return 0.6f;
                default: return 0.75f;
            }
        }

        public CourierCandidate MakeCandidate(VehicleKind v, bool withExpiry)
        {
            float r = Random.value;
            int level = r < 0.70f ? 1 : (r < 0.92f ? 2 : 3);
            float skill = 0.05f * (level - 1);
            var aday = new CourierCandidate
            {
                name = GameData.RandomName(),
                vehicle = v,
                alsoOwnsBike = v != VehicleKind.Bisiklet && Random.value < 0.4f,
                dreamVehicle = RandomDream(v),
                occupation = RandomOccupation(),
                scheduleSeed = Random.Range(1, 1000000),
                level = level,
                insured = Random.value < InsureChance(v),
                savings = Mathf.RoundToInt(Random.Range(0f, 60000f) / 1000f) * 1000,
                speedSkill = Random.Range(0.85f, 1.2f) + skill,
                care = Mathf.Min(1f, Random.Range(0.55f, 0.95f) + skill),
                politeness = Mathf.Min(1f, Random.Range(0.55f, 0.95f) + skill),
                stamina = Random.Range(0.7f, 1.2f) + skill,
                tidiness = Random.Range(0.2f, 1f),
                pickiness = Random.Range(0.05f, 0.85f),
                expiresAt = withExpiry ? GameClock.I.TotalMinutes + 1440f : float.MaxValue
            };
            aday.note = GameData.ApplicationNote(aday.occupation, aday.level);   // söz mesleğe ve tecrübeye uysun
            aday.ozellikler = KuryeOzellik.Rastgele();
            return aday;
        }

        /// <summary>Yarısı aracından memnun; diğerleri parası olursa daha iyi bir araç ister (illa bir üstü değil).</summary>
        static VehicleKind RandomDream(VehicleKind current)
        {
            if (current == VehicleKind.Araba || Random.value < 0.5f) return current;
            return (VehicleKind)Random.Range((int)current + 1, (int)VehicleKind.Araba + 1);
        }

        public VehicleKind RandomVehicle()
        {
            float r = Random.value;
            if (r < 0.45f) return VehicleKind.Bisiklet;
            if (r < 0.65f) return VehicleKind.EScooter;
            if (r < 0.83f) return VehicleKind.Motosiklet;
            return VehicleKind.Araba;
        }

        /// <summary>Başlangıç kuryeleri (tam zamanlı, deneyimsiz).</summary>
        public Courier HireStarter(VehicleKind v)
        {
            var c = MakeCandidate(v, false);
            c.level = 1;
            c.occupation = Occupation.TamZamanli;
            c.pickiness = Random.Range(0.1f, 0.35f); // ilk kuryeler pek seçici değil
            c.note = GameData.ApplicationNote(c.occupation, c.level);
            return Spawn(c);
        }

        public void Hire(CourierCandidate c)
        {
            if (UpgradeManager.I.CourierCapFull)
            {
                EventManager.I.Notify(Dil.F("Kurye hesapları dolu ({0}). {1}", UpgradeManager.I.CourierCap, UpgradeManager.I.CourierCapHint));
                return;
            }
            if (!Applications.Remove(c)) return;
            Spawn(c);
            EventManager.I.Notify(Dil.F("{0} ({1}) ekibe katıldı!", c.name, GameData.Vehicle(c.vehicle).name));
            if (GoalManager.I != null) GoalManager.I.OnHire();
        }

        public void Reject(CourierCandidate c)
        {
            Applications.Remove(c);
        }

        /// <summary>Kayıt sürecini tamamlayan adayın hesabı açılır (KayitSistemi çağırır). Sınır doluysa null.</summary>
        public Courier ActivateRegistrant(CourierCandidate c)
        {
            if (UpgradeManager.I.CourierCapFull) return null;
            var courier = Spawn(c);
            if (GoalManager.I != null) GoalManager.I.OnHire();
            return courier;
        }

        /// <summary>
        /// Sıfırdan başlangıç (u83, Klasik oyun): ilk kurye şirketin kurucusu, yani oyuncu. Kendi bisikletiyle, tam zamanlı, hiç
        /// seçici değil; kazancı şirkette kalır (hakediş yok), ayrılmaz, rakibe geçmez. Ekipmanı kendisinin (depozito yok).
        /// Yeterince kurye olunca "Masaya geç" kartıyla bırakır (Faturalar.MasayaGec).
        /// </summary>
        public Courier HireFounder()
        {
            var c = MakeCandidate(VehicleKind.Bisiklet, false);
            c.name = "Sen";
            c.level = 2;
            c.occupation = Occupation.TamZamanli;
            c.pickiness = 0f;
            c.insured = false;
            c.alsoOwnsBike = false;
            c.dreamVehicle = VehicleKind.Bisiklet;
            c.speedSkill = 1.1f;
            c.care = 0.9f;
            c.politeness = 0.9f;
            c.stamina = 1.15f;
            c.tidiness = 0.9f;
            c.ozellikler = new List<int>();
            c.note = Dil.L("Üç yıl başkasının çantasını taşıdın. Bu sefer çanta senin.");
            var k = Spawn(c, false);
            k.kurucu = true;
            k.morale = 1f;
            return k;
        }

        /// <summary>Kurucu kuryeliği bırakır ("Masaya geç"): elinde paket yoksa hemen, varsa çağıran tekrar dener.</summary>
        public bool KurucuyuCek(Courier c)
        {
            if (c == null || !c.kurucu || c.OrderCount > 0) return false;
            Couriers.Remove(c);
            Courier.KisaAdlarGecersiz();   // u321: kısa ad önbelleği
            Destroy(c.gameObject);
            return true;
        }

        public Courier Kurucu
        {
            get { foreach (var c in Couriers) if (c != null && c.kurucu) return c; return null; }
        }

        Courier Spawn(CourierCandidate c, bool kit = true)
        {
            var go = new GameObject("Kurye " + c.name);
            go.transform.SetParent(root, false);
            var courier = go.AddComponent<Courier>();
            courier.Init(c, CityMap.I.HQDoor);
            if (kit) GiveStarterKit(courier);
            // Kurye akademisi: yeni kurye eğitimle ve bir mentorla başlar
            if (UpgradeManager.I != null && UpgradeManager.I.AkademiMoralEki > 0f)
                courier.morale = Mathf.Min(1f, courier.morale + UpgradeManager.I.AkademiMoralEki * 1.5f);
            Couriers.Add(courier);
            Courier.KisaAdlarGecersiz();   // u321: kısa ad önbelleği
            KuryeKariyer.IseAlindi(courier);   // efsaneyse koleksiyona yazılır
            return courier;
        }

        /// <summary>
        /// Kayıttan yüklenecek kurye: merkez ofiste oluşturulur, başlangıç kiti verilmez ve para kesilmez.
        /// Alanlarını SaveSystem doldurur, sonra Courier.AfterLoad çağrılır.
        /// </summary>
        public Courier SpawnRestored()
        {
            var go = new GameObject("Kurye");
            go.transform.SetParent(root, false);
            var courier = go.AddComponent<Courier>();
            courier.Init(MakeCandidate(VehicleKind.Bisiklet, false), CityMap.I.HQDoor);
            Couriers.Add(courier);
            Courier.KisaAdlarGecersiz();   // u321: kısa ad önbelleği
            return courier;
        }

        /// <summary>
        /// İşe başlayan kurye termal çanta ve tişörtü depozitoyla alır (Wolt'taki gibi): şirket depodan verir ya da satın alır,
        /// bedeli kuryenin ilk kazançlarından depozito olarak kesilir.
        /// </summary>
        void GiveStarterKit(Courier c)
        {
            foreach (var k in GameData.StarterKit) IssueGear(c, k, false);
        }

        // ---------- Depozitolu ekipman ----------
        // Ekipmanı şirket dağıtmaz: kurye ihtiyaç duyunca kendisi ister. Şirket depodan (iade edilenlerden) verir, depoda yoksa
        // satın alır; bedeli depozito olarak kuryenin kazancından kesilir. Kurye ayrılırken ekipmanı iade ederse depozito geri
        // ödenir ve ekipman depoya döner; iade etmezse depozito şirkette kalır.

        /// <summary>İade edilmiş, depoda bekleyen ekipman (tür başına adet).</summary>
        public readonly int[] gearStock = new int[System.Enum.GetValues(typeof(EquipmentKind)).Length];

        public bool IssueGear(Courier c, EquipmentKind k, bool notify = true)
        {
            if (c == null || c.Has(k)) return false;
            var e = GameData.Equip(k);
            long price = PriceOf(k);
            bool fromStock = gearStock[(int)k] > 0;
            if (fromStock) gearStock[(int)k]--;
            else EconomyManager.I.Spend(price, Dil.F("Ekipman alımı: {0} ({1} için)", e.name, c.courierName), ExpenseCategory.Ekipman);
            c.equipment.Add(k);
            c.NoteGear(k);
            if (c.depositGear == null) c.depositGear = new List<EquipmentKind>();
            c.depositGear.Add(k);
            c.equipRefusedUntil.Remove(k);
            if (!Sade.Depozito)
            {
                // Sade: ekipman şirketin malı, depozito kesilmez; kurye ayrılırken geri getirir (HandleLeaving)
                c.AddInbox(Dil.F("{0} teslim aldın ({1}). Şirket ekipmanı: ayrılırken iade etmelisin.", e.name, (fromStock ? Dil.L("depodan") : Dil.L("yeni"))));
                if (notify)
                    EventManager.I.Notify(Dil.F("{0} {1} istedi ve aldı ({2}).", c.ShortName, e.name, (fromStock ? Dil.L("depodan") : Dil.F("şirket satın aldı, {0}", Ft(price)))));
                return true;
            }
            c.depositOwed += price;
            EconomyManager.I.CollectGearDeposit(c);
            c.AddInbox(Dil.F("{0} teslim aldın ({1}). Depozito {2}: ayrılırken iade edersen geri ödenir.", e.name, (fromStock ? Dil.L("depodan") : Dil.L("yeni")), Ft(price)));
            if (notify)
                EventManager.I.Notify(Dil.F("{0} {1} istedi ve aldı ({2}); {3} depozito kazancından kesilecek.", c.ShortName, e.name, (fromStock ? Dil.L("depodan") : Dil.L("şirket satın aldı")), Ft(price)));
            return true;
        }

        /// <summary>Kuryeye ekipmanını almasını hatırlat (ücretsiz): 2 gün boyunca isteme ihtimali artar.</summary>
        public void RemindGear(Courier c, EquipmentKind k, bool notify = true)
        {
            if (c.Has(k)) return;
            c.gearNudgeUntil = GameClock.I.TotalMinutes + 2f * 1440f;
            c.AddInbox(Dil.F("Hatırlatma: {0} almak ister misin? Depozito karşılığı ofisten alabilirsin.", GameData.Equip(k).name));
            if (notify) EventManager.I.Notify(Dil.F("{0}'a {1} hatırlatıldı.", c.ShortName, GameData.Equip(k).name));
        }

        public int RemindAll(EquipmentKind k)
        {
            int n = 0;
            foreach (var c in Couriers)
                if (!c.Has(k) && Usefulness(c, k) >= 0.5f) { RemindGear(c, k, false); n++; }
            EventManager.I.Notify(n > 0 ? Dil.F("{0}: {1} kuryeye hatırlatıldı.", GameData.Equip(k).name, n) : Dil.F("{0}: hatırlatılacak kurye yok.", GameData.Equip(k).name));
            return n;
        }

        static float BaseNeed(EquipmentKind k)
        {
            switch (k)
            {
                case EquipmentKind.TermalCanta: return 0.5f;
                case EquipmentKind.KisMontu: return 0.35f;
                case EquipmentKind.Yagmurluk: return 0.3f;
                case EquipmentKind.YazTisort: return 0.3f;
                case EquipmentKind.Kask: return 0.12f;
                default: return 0.1f;   // powerbank
            }
        }

        /// <summary>Her sabah: kurye eksik ve şu an işine yarayan bir ekipmanı kendisi isteyebilir (günde en fazla bir tane).</summary>
        void DailyGearRequests()
        {
            float now = GameClock.I.TotalMinutes;
            foreach (var c in Couriers)
            {
                if (c.deliveries < 3) continue;   // önce birkaç teslimat yapıp işi tanısın
                bool nudged = now < c.gearNudgeUntil;
                foreach (EquipmentKind k in System.Enum.GetValues(typeof(EquipmentKind)))
                {
                    if (c.Has(k)) continue;
                    float u = Usefulness(c, k);
                    if (u < 0.5f) continue;
                    float p = BaseNeed(k) * u * Mathf.Lerp(0.6f, 1.2f, c.care) * (nudged ? 2f : 1f);
                    if (k == EquipmentKind.Kask) p *= Mathf.Lerp(0.5f, 1.3f, c.care);
                    if (c.balance + c.savings < PriceOf(k)) p *= 0.3f;     // depozitoyu karşılayamayacaksa çekinir
                    if (Random.value < p) { IssueGear(c, k); break; }
                }
            }
        }

        /// <summary>
        /// Ayrılan kurye depozitolu ekipmanı iade ederse kesilmiş depozitosu geri ödenir ve ekipman depoya döner.
        /// İade etmezse kesilmiş depozito şirkette kalır.
        /// </summary>
        void HandleLeaving(Courier c)
        {
            Telemetry.Add("Kurye ayrıldı");
            Telemetry.Line($"KURYE AYRILDI {c.courierName} · moral {c.morale:0.00} · yorgunluk {c.fatigue:0.00}");
            EconomyManager.I.FinalSettlement(c);   // nakit ve hakedişler kapatılır
            c.MigrateGear();
            if (c.depositGear == null || c.depositGear.Count == 0) return;
            string gear = string.Join(", ", c.depositGear.ConvertAll(k => GameData.Equip(k).name));
            // Depozitosu tamamen kesilmiş kurye ekipmanı daha çok iade eder (parasını geri almak ister)
            if (!Sade.Depozito) c.depositOwed = 0;   // sade: kesilecek depozito yok
            bool returns = Random.value < (c.depositOwed <= 0 ? 0.85f : 0.55f);
            long paid = c.depositPaidTotal;
            if (returns)
            {
                foreach (var k in c.depositGear) gearStock[(int)k]++;
                EconomyManager.I.RefundGearDeposit(c);
                EventManager.I.Notify(Dil.F("{0} ekipmanını iade etti ({1})", c.courierName, gear) +
                                      (paid > 0 ? Dil.F("; {0} depozitosu geri ödendi.", GameData.Ft(paid)) : Sade.Depozito ? Dil.L("; depozitosu henüz kesilmemişti.") : ".") + Dil.L(" Ekipman depoya döndü."));
            }
            else
            {
                EconomyManager.I.KeepGearDeposit(c);
                EventManager.I.Notify(Dil.F("{0} ekipmanını iade etmedi ({1}); ", c.courierName, gear) +
                                      (paid > 0 ? Dil.F("{0} depozito şirkette kaldı.", GameData.Ft(paid)) : Sade.Depozito ? Dil.L("depozito kesilmemişti, ekipman kayıp.") : Dil.L("ekipman kayıp.")) +
                                      (c.depositOwed > 0 ? Dil.F(" Kesilemeyen {0} kayıp.", GameData.Ft(c.depositOwed)) : ""));
            }
            c.depositGear.Clear();
            c.depositOwed = 0;
        }

        /// <summary>Kurye hesabını kapatır (eski "işten çıkar").</summary>
        public bool Fire(Courier c) => Fire(c, true);

        public bool Fire(Courier c, bool notify)
        {
            // u162 (paket-dengesi dalından): karar kartı açıkken kurye başka yoldan gitmiş olabilir (ör. hesap paylaşımı kartı;
            // toplu test borç batağı koşusu): listede olmayan kurye ikinci kez çıkarılmaz
            if (c == null || !Couriers.Contains(c)) return false;
            if (c != null && c.kurucu)
            {
                if (notify) EventManager.I.Notify(Dil.L("Kendini işten çıkaramazsın. Yeterince kuryen olunca \"Masaya geç\" teklifi gelir."));
                return false;
            }
            if (c.OrderCount > 0)
            {
                EventManager.I.Notify(Dil.F("{0} elinde paket varken hesabı kapatılamaz.", c.courierName));
                return false;
            }
            if (notify) EventManager.I.Notify(Dil.F("{0} kurye hesabı kapatıldı.", c.courierName));
            HandleLeaving(c);
            Couriers.Remove(c);
            Courier.KisaAdlarGecersiz();   // u321: kısa ad önbelleği
            Destroy(c.gameObject);
            return true;
        }

        // ---------- Ekipman teklifi ----------
        // Kuryeler serbest çalışır: ekipman zorla verilmez, teklif edilir. Kurye kabul ederse şirket ekipmanı alır,
        // ödeme şekline göre kuryenin payı hesabından kesilir. Reddederse bir süre aynı ekipman tekrar sorulamaz.

        [Header("Ekipman teklifi")]
        public EquipmentPayment equipmentPayment = EquipmentPayment.Sirket;
        [Tooltip("Elle yapılan teklif reddedilince aynı ekipmanın tekrar sorulabilmesi için geçmesi gereken gün")]
        public float manualRetryDays = 1f;

        public static float CourierShare(EquipmentPayment p) =>
            p == EquipmentPayment.Sirket ? 0f : (p == EquipmentPayment.YariYariya ? 0.5f : 1f);

        public static string PaymentLabel(EquipmentPayment p) =>
            p == EquipmentPayment.Sirket ? Dil.L("Şirket öder") : (p == EquipmentPayment.YariYariya ? Dil.L("Yarı yarıya") : Dil.L("Kurye öder (hesabından)"));

        /// <summary>İndirimli fiyat (operasyon sorumlusu toplu alımda indirim alabilir).</summary>
        public static long PriceOf(EquipmentKind k, float discount = 0f) =>
            GameData.Round10(GameData.Equip(k).price * (1f - discount));

        /// <summary>Kuryenin hesabından kesilecek pay.</summary>
        public static long CourierCost(EquipmentKind k, EquipmentPayment p, float discount = 0f) =>
            GameData.Round10(PriceOf(k, discount) * CourierShare(p));

        /// <summary>Şirketin cebinden çıkacak kısım.</summary>
        public static long CompanyCost(EquipmentKind k, EquipmentPayment p, float discount = 0f) =>
            PriceOf(k, discount) - CourierCost(k, p, discount);

        /// <summary>Bu ekipman şu an bu kuryenin işine ne kadar yarıyor (0,1–1).</summary>
        public static float Usefulness(Courier c, EquipmentKind k)
        {
            var season = GameClock.I.Season;
            var w = WeatherSystem.I;
            bool exposed = c.V.exposed;
            switch (k)
            {
                case EquipmentKind.KisMontu:
                    if (!exposed) return 0.1f;
                    return season == Season.Kis || w.IsCold ? 1f : (season == Season.Sonbahar ? 0.6f : 0.2f);
                case EquipmentKind.Yagmurluk:
                    if (!exposed) return 0.1f;
                    return season == Season.Ilkbahar || season == Season.Sonbahar || w.IsRainy ? 1f : 0.3f;
                case EquipmentKind.YazTisort:
                    if (!exposed) return 0.1f;
                    return season == Season.Yaz || w.IsHot ? 1f : (season == Season.Ilkbahar ? 0.5f : 0.2f);
                case EquipmentKind.Kask:
                    return exposed ? 1f : 0.1f;
                default:
                    return 1f; // termal çanta ve powerbank her zaman işe yarar
            }
        }

        static bool PartTime(Courier c) => c.occupation == Occupation.Ogrenci || c.occupation == Occupation.HaftaSonu;

        /// <summary>
        /// Kuryenin teklifi kabul etme ihtimali (0–1). Ödeme şekli, mevsim, ne kadar kalmayı düşündüğü,
        /// hesabındaki para, morali ve (kask için) dikkati etkiler. persuasion: operasyon sorumlusunun ikna bonusu.
        /// </summary>
        public float AcceptChance(Courier c, EquipmentKind k, EquipmentPayment pay, float persuasion = 0f, float discount = 0f)
        {
            float share = CourierShare(pay);
            long cost = CourierCost(k, pay, discount);
            if (cost > 0 && c.balance < cost) return 0f;           // hesabında yeterli para yok

            float p = pay == EquipmentPayment.Sirket ? 0.95f : (pay == EquipmentPayment.YariYariya ? 0.75f : 0.45f);
            float u = Usefulness(c, k);
            p *= 1f - (1f - u) * (0.2f + 0.5f * share);             // mevsimi değilse: bedavaya çoğu alır, parayla az kişi
            if (share > 0f)
            {
                if (PartTime(c)) p *= 1f - 0.25f * share;            // uzun kalmayı düşünmeyen parasını harcamak istemez
                if (c.deliveries < 20) p *= 1f - 0.15f * share;      // yeni kurye şirkete henüz güvenmiyor
                if (cost > 0) p *= Mathf.Lerp(0.7f, 1f, Mathf.Clamp01(c.balance / (cost * 4f))); // parası az olan daha az ister
            }
            p *= Mathf.Lerp(0.75f, 1.05f, c.morale);                  // moralsiz kurye şirkete güvenmez
            if (k == EquipmentKind.Kask) p *= Mathf.Lerp(0.6f, 1f, c.care); // dikkatsizler kaskı rahatsız bulur
            return Mathf.Clamp01(p + persuasion);
        }

        /// <summary>Reddetme nedeni (bildirim ve rapor için kısa metin).</summary>
        public static string RefuseReason(Courier c, EquipmentKind k, EquipmentPayment pay)
        {
            long cost = CourierCost(k, pay);
            if (cost > 0 && c.balance < cost) return Dil.L("hesabında yeterli para yok");
            if (Usefulness(c, k) < 0.5f) return c.V.exposed ? Dil.L("şu an gerek görmüyor") : Dil.L("arabayla çalıştığı için gerek görmüyor");
            if (k == EquipmentKind.Kask && c.care < 0.65f) return Dil.L("kaskı rahatsız buluyor");
            if (CourierShare(pay) > 0f && PartTime(c)) return Dil.L("uzun süre çalışmayı düşünmüyor, para harcamak istemiyor");
            if (c.morale < 0.4f) return Dil.L("morali bozuk, şirkete güvenmiyor");
            if (CourierShare(pay) > 0f) return Dil.L("parasını kendine saklamak istiyor");
            return Dil.L("şimdilik istemiyor");
        }

        public bool OnCooldown(Courier c, EquipmentKind k) =>
            c.equipRefusedUntil.TryGetValue(k, out float until) && GameClock.I.TotalMinutes < until;

        /// <summary>Reddedilen teklifin tekrar sorulabilmesine kalan süre (metin).</summary>
        public string CooldownText(Courier c, EquipmentKind k)
        {
            if (!c.equipRefusedUntil.TryGetValue(k, out float until)) return "";
            float h = (until - GameClock.I.TotalMinutes) / 60f;
            return h >= 24f ? Dil.F("{0} gün", Mathf.CeilToInt(h / 24f)) : Dil.F("{0} saat", Mathf.Max(1, Mathf.CeilToInt(h)));
        }

        /// <summary>
        /// Ekipmanı kuryeye teklif eder. Serbest kasa şirketin payına yetmezse teklif yapılmaz.
        /// Kabulde şirket ekipmanı alır, kuryenin payı hesabından kesilir; retteki kurye retryDays gün tekrar sorulamaz.
        /// </summary>
        public OfferResult OfferEquipment(Courier c, EquipmentKind k, bool notify = true, float persuasion = 0f,
                                          float retryDays = -1f, float discount = 0f)
        {
            if (c == null || c.Has(k) || !Couriers.Contains(c) || OnCooldown(c, k)) return OfferResult.Yapilamadi;
            var e = GameData.Equip(k);
            var eco = EconomyManager.I;
            var pay = equipmentPayment;
            long price = PriceOf(k, discount);
            long courierPart = CourierCost(k, pay, discount);
            long companyPart = price - courierPart;

            if (eco.FreeCash < companyPart)
            {
                if (notify) EventManager.I.Notify(Dil.F("Yapılamadı: {0} → {1} (şirket payı {2}). Serbest kasa {3}.", e.name, c.ShortName, Ft(companyPart), Ft(eco.FreeCash)));
                return OfferResult.Yapilamadi;
            }

            if (Random.value >= AcceptChance(c, k, pay, persuasion, discount))
            {
                c.equipRefusedUntil[k] = GameClock.I.TotalMinutes + (retryDays >= 0f ? retryDays : manualRetryDays) * 1440f;
                if (notify) EventManager.I.Notify(Dil.F("{0} {1} teklifini reddetti: {2}.", c.ShortName, e.name, RefuseReason(c, k, pay)));
                return OfferResult.Ret;
            }

            eco.Spend(price, $"{e.name} → {c.courierName}", ExpenseCategory.Ekipman);
            if (courierPart > 0) eco.ChargeCourier(c, courierPart, Dil.F("{0} payı: {1}", e.name, c.courierName));
            c.equipment.Add(k);
            c.NoteGear(k);
            c.AddInbox(courierPart == 0 ? Dil.F("{0} teslim aldın (şirket ödedi).", e.name) : Dil.F("{0} teslim aldın, {1} hesabından kesildi.", e.name, Ft(courierPart)));
            c.equipRefusedUntil.Remove(k);
            c.morale = Mathf.Min(1f, c.morale + (courierPart == 0 ? 0.03f : 0.01f));
            if (notify)
                EventManager.I.Notify(courierPart == 0
                    ? Dil.F("{0} {1} teklifini kabul etti.", c.ShortName, e.name)
                    : Dil.F("{0} {1} teklifini kabul etti, {2} hesabından kesildi.", c.ShortName, e.name, Ft(courierPart)));
            return OfferResult.Kabul;
        }

        // ---------- Hijyen ----------

        /// <summary>Kuryeyi uyar: elindeki paket bitince çantasını kendisi temizler (uyarılmak moralini biraz düşürür).</summary>
        public void RequestCleaning(Courier c, bool notify = true)
        {
            if (c.cleanRequested) return;
            c.cleanRequested = true;
            c.morale = Mathf.Max(0f, c.morale - 0.02f);
            c.AddInbox(Dil.L("Çantan kirli, lütfen temizle. Müşteriler şikayet ediyor."));
            if (notify) EventManager.I.Notify(Dil.F("{0} uyarıldı: paketi bitince çantasını temizleyecek.", c.ShortName));
        }

        /// <summary>Hesabı 1 gün dondur: kurye bugün çevrimiçi olamaz (izinli sayılır), morali düşer.</summary>
        public void SuspendForDay(Courier c)
        {
            c.Suspend(1);
            c.morale = Mathf.Max(0f, c.morale - 0.15f);
            c.AddInbox(Dil.L("Hesabın hijyen şikayetleri yüzünden 1 gün donduruldu. Çantanı temizle."));
            EventManager.I.Notify(Dil.F("{0}'ın hesabı 1 gün donduruldu.", c.ShortName));
        }

        /// <summary>Çantası kirli tüm kuryeleri uyar (ücretsiz).</summary>
        public int WarnAllDirty()
        {
            int n = 0;
            foreach (var c in Couriers)
                if (c.hygiene < Courier.HygieneLimit && !c.cleanRequested) { RequestCleaning(c); n++; }
            return n;
        }

        /// <summary>Yıpranan çantayı yenisiyle değiştir (termal çanta fiyatı).</summary>
        public bool ReplaceBag(Courier c)
        {
            var e = GameData.Equip(EquipmentKind.TermalCanta);
            if (!EconomyManager.I.TrySpend(e.price, Dil.F("Yeni çanta: {0}", c.courierName), ExpenseCategory.Ekipman)) return false;
            c.ReplaceBag();
            EventManager.I.Notify(Dil.F("{0}'a yeni termal çanta verildi.", c.ShortName));
            return true;
        }

        /// <summary>
        /// Eksik olan herkese teklif et. İşine yaramayanlara (ör. arabalı kuryeye mont) ve
        /// yakın zamanda reddedenlere sorulmaz. Sonuç tek bildirimde özetlenir.
        /// </summary>
        public int OfferToAll(EquipmentKind k)
        {
            int accepted = 0, skipped = 0;
            bool noCash = false;
            var refused = new List<string>();
            foreach (var c in Couriers.ToArray())
            {
                if (c.Has(k) || OnCooldown(c, k)) continue;
                if (Usefulness(c, k) < 0.15f) { skipped++; continue; }
                var r = OfferEquipment(c, k, false);
                if (r == OfferResult.Kabul) accepted++;
                else if (r == OfferResult.Ret) refused.Add($"{c.ShortName} ({RefuseReason(c, k, equipmentPayment)})");
                else { noCash = true; break; } // serbest kasa yetmedi: devam etme
            }
            string name = GameData.Equip(k).name;
            string cashNote = noCash ? Dil.F(" Serbest kasa yetmediği için kalanlara sorulamadı ({0}).", Ft(EconomyManager.I.FreeCash)) : "";
            if (accepted == 0 && refused.Count == 0)
                EventManager.I.Notify((skipped > 0 ? Dil.F("{0}: sorulacak kurye yok (arabalılara sorulmaz).", name) : Dil.F("{0}: sorulacak kurye yok.", name)) + cashNote);
            else
                EventManager.I.Notify(Dil.F("{0} teklifi: {1} kurye kabul etti", name, accepted) +
                                      (refused.Count > 0 ? Dil.F(", {0} reddetti — {1}", refused.Count, string.Join(", ", refused)) : "") + "." + cashNote);
            return accepted;
        }

        /// <summary>Aracına göre makul saatlik kazanç çarpanı (arabalı yakıt öder, bisikletli daha azına razı).</summary>
        static float AracBeklentisi(VehicleKind v) =>
            v == VehicleKind.Araba ? 1.25f : v == VehicleKind.Motosiklet ? 1.1f : v == VehicleKind.EScooter ? 0.9f : 0.85f;

        /// <summary>Kuryenin moralinin gideceği yer (0–1).</summary>
        static float MoralHedefi(Courier c, float saat, long kazanc, bool satIdle, Season season, float bonusM)
        {
            float hedef;
            if (saat >= 1f)
            {
                float oran = kazanc / saat / (Denge.BeklenenSaatlikKazanc * AracBeklentisi(c.vehicle));
                hedef = 0.3f + 0.5f * Mathf.Clamp01((oran - 0.4f) / 0.9f);   // beklenenin %100'ü → ~0,63; %130'u → 0,8
            }
            else hedef = Mathf.Lerp(c.morale, 0.6f, 0.3f);   // çalışmadı (izin): kazanç etkisi yok
            hedef += (bonusM - 1f) * 0.15f + Mathf.Min(0.06f, c.equipment.Count * 0.01f);
            hedef -= c.burnout * 0.3f;
            if (satIdle) hedef -= 0.1f;   // çevrimiçi bekledi, iş gelmedi
            if (c.V.exposed && season == Season.Kis && !c.Has(EquipmentKind.KisMontu)) hedef -= 0.12f;
            if (c.V.exposed && season == Season.Yaz && !c.Has(EquipmentKind.YazTisort)) hedef -= 0.06f;
            if (c.fatigue > 0.7f) hedef -= 0.05f;
            if (UpgradeManager.I != null) hedef += UpgradeManager.I.AkademiMoralEki;   // kurye akademisi: kendini değerli hisseder
            hedef += GelisimAgaci.Bonus(BonusTip.Moral);                                // gelişim ağacı: küçük moral bonusu
            return Mathf.Clamp01(hedef);
        }

        // ================================================================== gün sonu

        void OnNewDay()
        {
            if (GameBootstrap.I != null && GameBootstrap.I.Started) DailyGearRequests();
            var clock = GameClock.I;
            var season = clock.Season;
            float bonusM = EconomyManager.I.bonusMultiplier;
            bool monday = clock.DayOfWeek == 0;
            bool monthEnd = clock.IsLastDayOfMonth(clock.Day - 1);
            if (monthEnd) KacakCalisma.AyDenetimi();   // hesap paylaşımı denetimi (KacakCalisma.cs)

            // Nakit kapatma (keep cash / offload) ve erken ödeme istekleri
            foreach (var c in Couriers)
            {
                c.SettleCash(monthEnd);
                c.MaybeEarlyPayout();
            }

            foreach (var c in Couriers.ToArray())
            {
                int worked = c.deliveriesToday;
                bool satIdle = c.onlineMinutesToday > 120f && worked == 0;
                float saat = c.onlineMinutesToday / 60f;
                long kazanc = c.earnedToday;
                c.ortSaat = c.ortSaat <= 0f ? saat : c.ortSaat * 0.8f + saat * 0.2f;   // tam zamanlı mı (platform yasası)
                KacakCalisma.GunSonu(c, clock);   // kaçak çalışma: ipuçları, kimlik kontrolü (gün sıfırlanmadan önce)
                c.NewDay(clock);

                // --- Moral: her gece bir hedefe yaklaşır (Denge.MoralYaklasma) ---
                // Hedef: saatlik kazancı aracına göre makul mü, yorgunluk birikmiş mi, ekipmanı ve bonusu var mı.
                // Eskiden her iyi teslimat moral ekliyordu ve moral 60 gün %100'de kalıyordu.
                float kazancOrani = saat >= 1f ? kazanc / saat / (Denge.BeklenenSaatlikKazanc * AracBeklentisi(c.vehicle)) : 1f;
                float moralHedef = MoralHedefi(c, saat, kazanc, satIdle, season, bonusM) + KuryeOzellik.MoralEki(c, kazancOrani);   // özellikler (sadık, paragöz...)
                c.morale = Mathf.Clamp01(c.morale + (Mathf.Clamp01(moralHedef) - c.morale) * Denge.MoralYaklasma);

                if (c.kurucu) { c.morale = 1f; c.burnout = 0f; }   // u83: kurucu kendi şirketini bırakmaz
                // Çok mutsuz kurye bırakır: moral 0,2'de günde %5, 0,1'de %10
                float birak = (Denge.BirakmaMoralSiniri - c.morale) * Denge.BirakmaOrani * KuryeOzellik.BirakmaCarpani(c)
                              * (UpgradeManager.I != null ? UpgradeManager.I.AkademiAyartmaCarpani : 1f)
                              * (CrisisManager.CalisanMi(c) ? 0.5f : 1f);   // çalışan statüsündeki kurye işini kolay bırakmaz
                if (!c.kurucu && birak > 0f && c.OrderCount == 0 && Random.value < birak)
                {
                    Quit(c);
                    continue;
                }

                // --- Kendi parası: sigorta ve araç ---
                if (monday && c.insured && !c.PayInsurance())
                    EventManager.I.Notify(Dil.F("{0} sigorta primini ödeyemedi, sigortası düştü.", c.courierName));
                var eco = EconomyManager.I;
                if (!c.insured && Random.value < 0.02f * eco.Plan.buyMultiplier && c.TryBuyInsurance())
                    EventManager.I.Notify(c.insuredViaCompany
                        ? Dil.F("{0} anlaşmalı sigortacı üzerinden sigorta yaptırdı ({1}).", c.courierName, eco.Plan.name)
                        : Dil.F("{0} kendine sigorta yaptırdı.", c.courierName));
                // Dışarıdan sigortalı kurye, şirketin anlaşması daha uygunsa Pazartesi geçiş yapabilir
                if (monday && c.insured && !c.insuredViaCompany && eco.HasInsurancePartner &&
                    Random.value < 0.12f * eco.Plan.buyMultiplier * (eco.Plan.premium <= Courier.InsurancePremium ? 1.5f : 0.6f))
                {
                    c.insuredViaCompany = true;
                    c.AddInbox(Dil.F("Sigortanı {0}'ye taşıdın (haftalık {1}).", eco.Plan.name, Ft(eco.Plan.premium)));
                    EventManager.I.Notify(Dil.F("{0} sigortasını anlaşmalı sigortacıya taşıdı.", c.courierName));
                }
                if (c.OrderCount == 0 && Random.value < 0.25f && c.TryBuyDreamVehicle())
                    VehicleUpgraded(c);

                if (c.State == CourierState.Izinli || c.OrderCount > 0) continue;
                if (RollSickness(c, season)) continue;
                if (RollBreakdown(c)) continue;
                RollAccident(c);
            }
        }

        void VehicleUpgraded(Courier c)
        {
            var v = c.V;
            string extra = v.kind == VehicleKind.Araba ? Dil.L(" Artık ağır siparişleri de alabilir.") : "";
            EventManager.I.Notify(Dil.F("Yeni araç: {0} biriktirdiği parayla {1} aldı ({2}). ", c.courierName, v.name, Ft(v.ownPrice)) +
                                  Dil.F("Artık paket başı {0} + {1}/km kazanıyor, aynı anda {2} paket taşıyor.{3}", Ft(v.basePay), Ft(v.payPerKm), v.capacity, extra));
            c.morale = Mathf.Min(1f, c.morale + 0.1f);
        }

        bool RollBreakdown(Courier c)
        {
            if (Random.value >= c.V.breakdownRisk * UpgradeManager.I.BreakdownMultiplier) return false;
            var broken = c.V;
            int days = Random.Range(1, 4);
            int cost = Mathf.RoundToInt(broken.ownPrice * Random.Range(0.03f, 0.08f) / 1000f) * 1000;
            c.BreakDown(days, cost);

            string after = c.State == CourierState.Izinli
                ? Dil.L("Başka aracı olmadığı için tamir bitene kadar çalışamayacak.")
                : Dil.F("Tamir bitene kadar {0} ile çalışacak (kazancı ve taşıma kapasitesi buna göre değişir).", c.V.name);
            EventManager.I.Notify(Dil.F("{0}'ın {1} arızalandı ({2} gün, tamiri {3} kendi cebinden). {4}", c.courierName, broken.name, days, Ft(cost), after));
            return true;
        }

        bool RollSickness(Courier c, Season season)
        {
            // Genel hastalık (soğuk algınlığı, mide, grip dalgası): araç fark etmez. Grip dalgasında 4 katı (GunPlani).
            if (Random.value < GunPlani.GenelHastalik(season))
            {
                int gun = Random.Range(1, 3);
                bool grip = GunPlani.GripVar;
                c.SetOnLeave(gun, Dil.L("hasta"));
                EventManager.I.Notify(Dil.F("{0} {1}, {2} çalışamayacak.", c.courierName, (grip ? Dil.L("grip oldu") : Dil.L("hastalandı")), (gun == 1 ? Dil.L("bugün") : Dil.F("{0} gün", gun))));
                Telemetry.Add(grip ? "Kurye: grip (dalga)" : "Kurye: hastalandı");
                return true;
            }
            if (!c.V.exposed) return false;
            float risk = 0f;
            string cause = "";
            if (season == Season.Kis && !c.Has(EquipmentKind.KisMontu)) { risk = 0.10f; cause = Dil.L("montsuz çalışırken üşüttü"); }
            else if ((season == Season.Ilkbahar || season == Season.Sonbahar) && !c.Has(EquipmentKind.Yagmurluk)) { risk = 0.04f; cause = Dil.L("yağmurda ıslanıp hastalandı"); }
            if (Random.value >= risk) return false;

            c.SetOnLeave(1, "hasta");
            EventManager.I.Notify(Dil.F("{0} {1}, bugün çalışamıyor.", c.courierName, cause));
            return true;
        }

        /// <summary>Rakip şirket kuryeyi ayarttı.</summary>
        public void PoachToRival(Courier c, string rivalName, bool card = true)
        {
            if (c == null || c.kurucu) return;
            if (card) EventManager.I.Push(new GameEvent(Dil.L("Kurye rakibe geçti"),
                Dil.F("{0} ({1}) {2} daha iyi boost teklifini kabul edip oraya geçti. ", c.courierName, ShortOccupation(c.occupation), TurkceEk.In(rivalName)) +
                Dil.L("Morali düşük kuryeler rakibin tekliflerine daha açık.")));
            HandleLeaving(c);
            Couriers.Remove(c);
            Courier.KisaAdlarGecersiz();   // u321: kısa ad önbelleği
            Destroy(c.gameObject);
        }

        /// <summary>
        /// Kurye kendi isteğiyle ayrılır (zor karar olayları). Elinde paket varsa önce onları bitirir:
        /// morali sıfırlanır ve gece büyük ihtimalle ayrılır.
        /// </summary>
        public void Resign(Courier c, string reason)
        {
            if (c == null || !Couriers.Contains(c) || c.kurucu) return;
            if (c.OrderCount > 0)
            {
                c.morale = 0f;
                EventManager.I.Notify(Dil.F("{0} ayrılmaya karar verdi ({1}); elindeki paketleri bitirince bırakacak.", c.courierName, reason));
                return;
            }
            EventManager.I.Notify(Dil.F("{0} ayrıldı: {1}.", c.courierName, reason));
            HandleLeaving(c);
            Couriers.Remove(c);
            Courier.KisaAdlarGecersiz();   // u321: kısa ad önbelleği
            Destroy(c.gameObject);
        }

        void Quit(Courier c)
        {
            EventManager.I.Push(new GameEvent(Dil.L("Kurye ayrıldı"),
                Dil.F("{0} moralinin çok düşük olduğunu söyleyerek seninle çalışmayı bıraktı. ", c.courierName) +
                Dil.L("Yeterince sipariş, mevsime uygun ekipman ve bonuslar moral için önemli.")));
            HandleLeaving(c);
            Couriers.Remove(c);
            Courier.KisaAdlarGecersiz();   // u321: kısa ad önbelleği
            Destroy(c.gameObject);
        }

        /// <summary>
        /// Kaza. Şirket masraf ödemez: sigortalıysa sigorta karşılar,
        /// değilse kurye kendi öder, daha uzun süre çalışamaz ve morali çok düşer.
        /// </summary>
        void RollAccident(Courier c)
        {
            float risk = c.V.accidentRisk;
            var w = WeatherSystem.I;
            if (w.Current == WeatherKind.Karli) risk *= 2f;
            else if (w.IsRainy) risk *= 1.5f;
            bool helmet = c.V.exposed && c.Has(EquipmentKind.Kask);
            if (helmet) risk *= 0.4f;
            if (Random.value >= risk) return;

            int days = helmet ? 1 : 3;
            string helmetText = helmet ? Dil.L("Kask sayesinde hafif atlattı. ") : (c.V.exposed ? Dil.L("Kaskı olmadığı için yaralanması ağır. ") : "");

            if (c.insured)
            {
                if (c.insuredViaCompany) days = Mathf.Max(1, days - EconomyManager.I.Plan.accidentDaysSaved);
                c.SetOnLeave(days, Dil.L("kaza"));
                c.morale = Mathf.Max(0f, c.morale - 0.05f);
                EventManager.I.Notify(Dil.F("{0} kaza geçirdi ({1} gün çalışamayacak). {2}Masrafları sigortası karşıladı.", c.courierName, days, helmetText));
                return;
            }

            days += 2; // sigortasız: tedavi ve tamir daha uzun sürer
            c.SetOnLeave(days, Dil.L("kaza"));
            c.morale = Mathf.Max(0f, c.morale - 0.2f);
            long cost = Mathf.RoundToInt(c.V.ownPrice * 0.06f / 1000f) * 1000 + 10000;
            c.savings = System.Math.Max(0L, c.savings - cost);
            bool buys = Random.value < 0.5f;
            if (buys)
            {
                c.insured = true; // iyileşince sigorta yaptırmaya karar verdi (prim Pazartesi kesilir)
                c.insuredViaCompany = EconomyManager.I.HasInsurancePartner;
            }

            EventManager.I.Notify(Dil.F("{0} kaza geçirdi, {1} gün çalışamayacak. {2}", c.courierName, days, helmetText) +
                Dil.F("Sigortası olmadığı için ~{0} masrafı kendi ödedi, morali çok düştü.", Ft(cost)) +
                (buys ? Dil.L(" Sigorta yaptırmaya karar verdi.") : ""));
        }
    }
}
