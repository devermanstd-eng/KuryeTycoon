using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>Sipariş üretme, kuryeye atama (manuel / otomatik), teslimat ve müşteri puanı.</summary>
    public class OrderManager : MonoBehaviour
    {
        public static OrderManager I { get; private set; }

        public readonly List<Order> Pending = new List<Order>();
        public readonly List<Order> Active = new List<Order>();
        public readonly List<Order> History = new List<Order>();

        [Header("Atama")]
        public bool autoAssign = true;
        /// <summary>
        /// u128: yeni oyunda otomatik atama kilitli: ilk siparişleri oyuncu kendi eliyle atar (Siparişler > Ata ya da kurye seç), işi öğrenir.
        /// OtoAtamaTeslim teslimattan ya da OtoAtamaKurye kuryeden (kurucu hariç) sonra açılır, kart sorar. Eski kayıtlar ve testte açık.
        /// </summary>
        public bool otoAtamaKilitli;
        public const int OtoAtamaTeslim = 20, OtoAtamaKurye = 3;

        /// <summary>Kilitliyken: açılma koşulu ilerlemesi (arayüz için).</summary>
        public string OtoAtamaIlerleme
        {
            get
            {
                int t = EconomyManager.I != null ? EconomyManager.I.Year.deliveries : 0;
                return Dil.F("{0} / {1} teslimat ya da {2} / {3} kurye", Mathf.Min(t, OtoAtamaTeslim), OtoAtamaTeslim, Mathf.Min(KuryeSayisiKurucuHaric, OtoAtamaKurye), OtoAtamaKurye);
            }
        }

        static int KuryeSayisiKurucuHaric
        {
            get
            {
                if (CourierManager.I == null) return 0;
                int n = 0;
                foreach (var c in CourierManager.I.Couriers) if (!c.kurucu) n++;
                return n;
            }
        }

        void OtoAtamaKontrol()
        {
            if (!otoAtamaKilitli || EconomyManager.I == null || EventManager.I == null) return;
            if (EconomyManager.I.Year.deliveries < OtoAtamaTeslim && KuryeSayisiKurucuHaric < OtoAtamaKurye) return;
            otoAtamaKilitli = false;
            OtoAtamaKarti();
        }

        /// <summary>"Otomatik atama açıldı" kartı (u138: Deneme menüsü de gösterir; kilidi değiştirmez).</summary>
        public void OtoAtamaKarti()
        {
            if (EventManager.I == null) return;
            EventManager.I.Push(new GameEvent(Dil.L("Otomatik atama açıldı"),
                Dil.L("Siparişleri kuryelere kendin dağıtmayı öğrendin: hangi kurye boşta, hangisi yakın, nakit limiti, araç menzili ve ağırlık.\n") +
                Dil.L("Artık bunu yazılıma bırakabilirsin: otomatik atama her yeni siparişi en uygun kuryeye teklif eder (Siparişler penceresinde ") +
                Dil.L("\"Otomatik atama\" anahtarı; istediğin zaman kapatıp elle dönebilirsin). Akıllı atama (toplu teslimat, yoğunluk) Gelişim'de Dispatcher yazılımıyla gelir."))
                .Ozet(Dil.L("Durum"), Dil.L("kilit açıldı"), 1)
                .Add(Dil.L("Otomatik atamayı aç"), () => autoAssign = true)
                .Add(Dil.L("Şimdilik elle devam"), null));
        }
        public bool prioritizeProfit = false;

        [Header("Talep")]
        [Tooltip("Sözleşmeli dükkan başına, oyun dakikasında ortalama sipariş")]
        public float baseRatePerShop = 0.05f;
        [Tooltip("Kurye bulunamazsa sipariş kaç dakika sonra iptal olur")]
        public float pendingTimeout = 30f;

        public int lostToday;       // ücret pahalı geldiği için vazgeçen müşteri
        public int cancelledToday;  // kurye bulunamadığı için iptal (toplam)
        public int busyLostToday;   // platform "yoğun" ya da "şu an teslimat yok" gösterdiği için sipariş vermeyen müşteri
        public int yogunKacanToday; // bunlardan: kuryeler yetişmediği için "yoğun" görüp vazgeçen (bir kısmı düşük puan bırakır)
        public int alanDaraldiToday;   // yoğunlukta uzak yerine yakından gelen sipariş (teslimat alanı daraldı)
        public int cancelledShopToday;      // dükkan iptal etti (ürün kalmadı, mutfak kapandı, çok yoğun)
        public int cancelledCustomerToday;  // müşteri vazgeçti (fikrini değiştirdi) — şirketin suçu değil
        public int cancelledDelayToday;     // müşteri beklemekten vazgeçti (kurye gecikti) — cancelledToday'e de dahil
        public int cancelledRejectedToday; // bunlardan: kuryeler gördü ama teklifi reddetti
        public readonly int[] cancelledByHour = new int[24];
        public float reputationAtDayStart = -1f;
        public float cancelReputationPenalty = 0.015f;
        [Tooltip("Dükkanın teslimat yarıçapı (kare, kuş uçuşu değil Manhattan). 1 kare ≈ 0,2 km.")]
        public int deliveryRadius = 16;
        [Tooltip("Siparişlerin yüzde kaçı yarıçaptan bağımsız, şehrin herhangi bir açık yerinden gelir (uzak sipariş).")]
        [Range(0f, 1f)] public float farOrderChance = 0.2f;
        public int rejectedToday;   // kuryelerin reddettiği teklif
        public int heavyLostToday;  // taşıyabilecek kurye olmadığı için alınamayan ağır sipariş
        public int menzilLostToday; // ekipte bu mesafeye giden kurye olmadığı için kaçan uzak sipariş (araç menzili)
        bool menzilWarnedToday;
        /// <summary>Menzil yüzünden kaçan siparişte müşterinin uygulamaya 1 yıldız verme olasılığı (Itibar.Iptal ağırlığı).</summary>
        const float MenzilItibarAgirligi = 0.3f;
        public int batchedToday;    // toplu teslimata eklenen sipariş
        bool heavyWarnedToday;

        float spawnAcc;
        float assignTimer;
        Transform markerRoot;

        static string Ft(long v) => GameData.Ft(v);

        void Awake() { I = this; }

        /// <summary>u165: müşteri notu "kapıya bırakın" türündense temassız teslimat. Sözcükler dil tablosundan (§ satırı); notlar çevrilmiş gelir.</summary>
        static bool NotTemassiz(string not)
        {
            if (string.IsNullOrEmpty(not)) return false;
            string m = not.ToLowerInvariant();
            foreach (var x in Dil.Sozcukler("§not-temassız: bırakın|leave it|leave at")) if (m.Contains(x)) return true;
            return false;
        }

        bool eczaneUyarildiBugun;

        public void Init()
        {
            reputationAtDayStart = CompanyProfile.Reputation;
            markerRoot = new GameObject("Müşteriler").transform;
            markerRoot.SetParent(transform, false);
            GameClock.I.OnNewDay += () => { Itibar.YeniGun(); eczaneUyarildiBugun = false; busyLostToday = 0; yogunKacanToday = 0; alanDaraldiToday = 0; cancelledRejectedToday = 0; System.Array.Clear(cancelledByHour, 0, 24); reputationAtDayStart = CompanyProfile.Reputation; lostToday = 0; cancelledToday = 0; cancelledShopToday = 0; cancelledCustomerToday = 0; cancelledDelayToday = 0; rejectedToday = 0; heavyLostToday = 0; heavyWarnedToday = false; menzilLostToday = 0; menzilWarnedToday = false; batchedToday = 0; Dolandiricilik.YeniGun(); };
        }

        /// <summary>
        /// Saate göre talep çarpanı, dükkan türüne göre ayrı:
        /// • Yemek (hafta içi): 10–13 ofisten / home office'ten öğle siparişi zirvesi, 16'dan sonra iş çıkışı, akşam yemeği zirvesi.
        /// • Market (hafta içi): 16–20 iş çıkışı, evde yemek yapacaklar için en yoğun saatler.
        /// • Hafta sonu: sabahlar çok sakin; yemek öğle ve akşam, market öğleden önce/sonra alışveriş.
        /// </summary>
        public static float DemandCurve(ShopDef shop, int h, bool weekend)
        {
            if (shop.isMarket)
            {
                if (weekend)
                {
                    if (h < 8) return 0.02f;
                    if (h < 10) return 0.3f;
                    if (h < 14) return 1.2f;   // hafta sonu alışverişi
                    if (h < 18) return 1.0f;
                    if (h < 21) return 0.9f;
                    return 0.2f;
                }
                if (h < 6) return 0.02f;
                if (h < 8) return 0.2f;
                if (h < 10) return 0.5f;
                if (h < 13) return 0.7f;
                if (h < 16) return 0.6f;
                if (h < 20) return 1.8f;       // iş çıkışı: evde yemek yapacaklar
                if (h < 22) return 0.8f;
                return 0.2f;
            }

            if (weekend)
            {
                if (h < 2) return 0.08f;
                if (h < 8) return 0.02f;
                if (h < 11) return 0.12f;
                if (h < 15) return 1.5f;
                if (h < 18) return 0.9f;
                if (h < 22) return 1.6f;
                return 0.4f;
            }
            if (h < 2) return 0.1f;
            if (h < 6) return 0.03f;
            if (h < 8) return 0.15f;
            if (h < 10) return 0.4f;
            if (h < 13) return 1.8f;           // ofis / home office öğle siparişleri
            if (h < 14) return 1.0f;
            if (h < 16) return 0.6f;
            if (h < 18) return 1.1f;           // iş çıkışı başlıyor
            if (h < 21) return 1.7f;           // akşam yemeği
            if (h < 23) return 0.8f;
            return 0.3f;
        }

        /// <summary>Dükkanın şu anki talep ağırlığı (yoğunluk × saat çarpanı).</summary>
        static float ShopDemand(Shop s) =>
            s.def.weight * CurveNow(s) * RivalShare(s) * CityEvents.ShopFactor(s) * RestoranReklam.TalepCarpani(s) * DukkanSadakati.SiparisCarpani(s) * BolgeMudurleri.TalepCarpani(s)
            * DukkanSeviyesi.TalepCarpani(s) * BolgeMudurleri.HucumCarpani(s);

        /// <summary>Saat çarpanı; dükkan kapalıysa (ya da kapanışa 15 dk kaldıysa) 0. 24 saat açık yerlerde gece de biraz sipariş.</summary>
        static float CurveNow(Shop s)
        {
            if (!ShopHours.AcceptsOrders(s.def)) return 0f;
            return Mathf.Max(DemandCurve(s.def, GameClock.I.Hour, GameClock.I.IsWeekend), ShopHours.NightFloor(s.def));
        }

        /// <summary>Rakip de bu dükkanla çalışıyorsa siparişler paylaşılır; münhasırsa artar.</summary>
        static float RivalShare(Shop s) => RivalCompany.I != null ? RivalCompany.I.ShareFor(s) : 1f;

        /// <summary>Yakınlaşınca müşteri noktaları binanın çatısına oturur (3D binaların içinde kalmasın).</summary>
        void LateUpdate()
        {
            if (City3D.I == null) return;
            LiftMarkers(Pending);
            LiftMarkers(Active);
        }

        static void LiftMarkers(List<Order> list)
        {
            foreach (var o in list)
            {
                if (o.marker == null) continue;
                var tr = o.marker.transform;
                var p = tr.position;
                // u171: yükseklik yalnız işaretçinin karesi değişince (ya da şehir yeniden kurulunca) hesaplanır
                var kare = Vector2Int.RoundToInt(new Vector2(p.x, p.y));
                if (kare == o.markerKare && City3D.TintVersion == o.markerSurum && p.z == o.markerZ) continue;
                o.markerKare = kare; o.markerSurum = City3D.TintVersion;
                p.z = -City3D.I.HeightAt(kare) - 0.03f;
                tr.position = p;
                o.markerZ = tr.position.z;
            }
        }

        void Update()
        {
            long t0 = SimOlcum.Basla();   // u133: geç oyun performans ölçümü
            UpdateIc();
            SimOlcum.Bitir(SimOlcum.Bolum.Siparis, t0);
        }

        void UpdateIc()
        {
            if (GameBootstrap.I == null || !GameBootstrap.I.Started) return;
            float dm = GameClock.I.DeltaMinutes;
            if (dm <= 0f) return;
            SaatAnalizi.Ornekle();   // analitik: saatlik kurye açığı örneği

            // Her sözleşmeli dükkan kendi türüne göre (yemek / market) saatlik talep üretir
            float demand = 0f;
            foreach (var s in CityMap.I.Shops)
                if (s.contracted && CityMap.I.IsUnlocked(s.tile))
                    demand += CurveNow(s) * RivalShare(s) * CityEvents.ShopFactor(s)
                              * (s.own ? s.def.weight / 0.7f : 1f)   // kendi marketin: depo büyüklüğü ve stok talebi değiştirir
                              * DukkanSeviyesi.TalepCarpani(s) * BolgeMudurleri.HucumCarpani(s);   // ortaklık seviyesi ve müdür hücumu toplam siparişi büyütür (u68)

            float rate = baseRatePerShop * demand
                         * (0.55f + 0.15f * CompanyProfile.Reputation) * WeatherSystem.I.DemandFactor * UpgradeManager.I.OrderRateMultiplier
                         * Difficulty.OrderRate * Marka.SiparisCarpani * Marka.SehirSiparisCarpani * (1f + GelisimAgaci.Bonus(BonusTip.Siparis)) * (Abonelik.I != null ? Abonelik.I.SiparisCarpani : 1f) * CityEvents.DemandFactor * CourierMessages.ReviewDemandFactor
                         * CrisisManager.DemandFactor * SezonEtkinlikleri.TalepCarpani
                         * (RivalCompany.I != null ? RivalCompany.I.ServiceDemandFactor : 1f)   // hızlı teslimat pazarı büyütür
                         * YeniPlatform.TalepCarpani;   // u186: yeni platformu kimse tanımıyor: ilk günler talep düşük başlar
            if (!CrisisManager.OrdersBlocked) spawnAcc += rate * dm;   // uygulama çöktüyse yeni sipariş gelmez
            while (spawnAcc >= 1f)
            {
                spawnAcc -= 1f;
                TrySpawn();
            }

            ExpirePending();
            RollCancellations(dm);

            // Otomatik atama OYUN zamanıyla çalışır: her yarım oyun dakikasında bir (yüksek hızda her karede).
            // Eskiden gerçek zamanla 0,25 sn'de bir çalışıyordu: 128× hızda bu ~64 oyun dakikası ediyordu,
            // siparişler hiç atanmadan iptal oluyor, dükkan memnuniyeti çöküyordu.
            if (otoAtamaKilitli) { autoAssign = false; OtoAtamaKontrol(); }
            if (autoAssign)
            {
                assignTimer += dm;
                if (assignTimer >= 0.5f)
                {
                    assignTimer = 0f;
                    long ta = SimOlcum.Basla();
                    AutoAssign();
                    SimOlcum.Bitir(SimOlcum.Bolum.Atama, ta);
                }
            }
        }

        Shop PickShop()
        {
            float total = 0f;
            foreach (var s in CityMap.I.Shops)
                if (s.contracted && CityMap.I.IsUnlocked(s.tile)) total += ShopDemand(s);
            if (total <= 0f) return null;

            float r = Random.value * total;
            foreach (var s in CityMap.I.Shops)
            {
                if (!s.contracted || !CityMap.I.IsUnlocked(s.tile)) continue;
                r -= ShopDemand(s);
                if (r <= 0f) return s;
            }
            return null;
        }

        [Header("Nakit ödeme")]
        [Range(0f, 0.6f)] public float cashChanceFood = 0.12f;
        [Range(0f, 0.6f)] public float cashChanceMarket = 0.25f;

        [Header("Adres sorunları")]
        [Range(0f, 0.2f)] public float wrongAddressChance = 0.025f;
        [Range(0f, 0.2f)] public float notHomeChance = 0.02f;

        AddressIssue RandomAddressIssue()
        {
            float r = Random.value;
            float wrong = wrongAddressChance * UpgradeManager.I.WrongAddressMultiplier;
            float notHome = notHomeChance * UpgradeManager.I.NotHomeMultiplier;
            if (r < wrong) return AddressIssue.YanlisAdres;
            if (r < wrong + notHome) return AddressIssue.EvdeYok;
            return AddressIssue.Yok;
        }

        /// <summary>
        /// Kurye kapıda 10 dk uğraştıktan sonra çağrılır.
        /// Yanlış adres: vardiyadaki destek müşteriyi arayıp doğru adresi bulur (itibar artar);
        /// yoksa kurye kendisi dener. Evde yok: müşteri gelebilir; gelmezse destek arar.
        /// Hepsi başarısızsa sipariş kuryede kalır (çok nadir).
        /// </summary>
        public void ResolveAddressIssue(Order o, Courier c)
        {
            if (o == null) return;
            o.issueResolved = true;
            o.customerFault = true;

            if (o.addressIssue == AddressIssue.YanlisAdres)
            {
                bool solved = SupportManager.I.TryResolveWrongAddress(o);
                if (!solved && Random.value < 0.75f)
                {
                    solved = true;
                    EventManager.I.Notify(Dil.F("{0} müşteriye kendisi ulaştı ve doğru adresi öğrendi (#{1}).", c.ShortName, o.id));
                }
                if (solved)
                {
                    // Doğru adres: yakınlardaki başka bir bina
                    var map = CityMap.I;
                    var realTile = map.RandomCustomerTileNear(o.customerTile, 8);
                    for (int i = 0; i < 10 && CityMap.Manhattan(realTile, o.customerTile) > 8; i++)
                        realTile = map.RandomCustomerTileNear(o.customerTile, 8);
                    var realDoor = map.GetDoor(realTile);
                    int extra = Mathf.Max(1, map.FindPath(o.customerDoor, realDoor).Count - 1);

                    // Ek yol için kuryeye km ücreti (şirket öder)
                    int extraPay = Mathf.RoundToInt(c.V.payPerKm * GameData.Km(extra));
                    o.courierPay += extraPay;
                    o.distance += extra;
                    o.customerTile = realTile;
                    o.SetAddress(realTile, realDoor);
                    if (o.marker != null) o.marker.transform.position = CityMap.ToWorld(realTile);
                    c.RedirectTo(realDoor);
                    return;
                }
            }
            else // Evde yok
            {
                if (!o.sahte && Random.value < 0.7f)   // şaka siparişinde kimse gelmez
                {
                    EventManager.I.NotifyQuiet(Dil.F("#{0} müşterisi birkaç dakika sonra geldi, sipariş teslim edildi.", o.id));
                    c.DeliverHere();
                    return;
                }
                if (!o.sahte && SupportManager.I.TryReachAbsentCustomer(o))
                {
                    c.DeliverHere();
                    return;
                }
            }

            // Hiçbir şekilde ulaşılamadı
            c.KeepOrder();
        }

        /// <summary>
        /// Müşteriye ulaşılamadı: müşteri yine ücreti öder (iade yok), kurye ücretini alır
        /// ve yemek kuryeye kalır. Puan ve itibar etkilenmez.
        /// </summary>
        public void CompleteKept(Order o, Courier c)
        {
            o.status = OrderStatus.Teslim;
            o.keptByCourier = true;
            o.deliveredAt = GameClock.I.TotalMinutes;
            o.rating = 0f;
            EconomyManager.I.RegisterDelivery(o);
            c.morale = Mathf.Min(1f, c.morale + 0.03f); // bedava yemek :)
            if (o.marker != null) Destroy(o.marker.gameObject);
            Active.Remove(o);
            History.Insert(0, o);
            if (History.Count > 50) History.RemoveAt(History.Count - 1);
            CampaignManager.I.OnDelivered(c);
            if (o.sahte) { Dolandiricilik.SahteSonuc(o, c); return; }
            EventManager.I.Notify(Dil.F("#{0} müşterisine hiçbir şekilde ulaşılamadı. Sipariş {1}'da kaldı ", o.id, c.ShortName) +
                                  Dil.L("(müşteri ücreti ödedi, yemek kuryenin oldu)."));
        }

        /// <summary>
        /// Wolt gibi yoğunluk modu: bekleyen sipariş boştaki kuryeleri çok aşarsa uygulama müşteriye
        /// "yoğunluk var, teslimat uzun sürebilir" gösterir; bir kısmı hiç sipariş vermez, vazgeçenlerin dörtte biri uygulamaya
        /// 2 yıldız bırakır (Itibar.Yogunluk). Yoğunlukta teslimat alanı da daralır: uzak sipariş alınmaz, yarıçap ~%25 küçülür
        /// (kısa teslimat = kuryeler daha çabuk boşalır, daha az geç teslim).
        /// </summary>
        public int BusyExcess
        {
            get
            {
                int free = 0;
                foreach (var c in CourierManager.I.Couriers) if (c.Available && c.CanTakeMore) free++;
                return AktifBekleyen - free - 2;
            }
        }
        public bool IsBusy => BusyExcess > 0;

        /// <summary>Şu an kurye bekleyen sipariş (saati gelmemiş planlı siparişler ve kargo paketleri sayılmaz: onlar yoğunluk yaratmaz).</summary>
        public int AktifBekleyen
        {
            get
            {
                float now = GameClock.I != null ? GameClock.I.TotalMinutes : 0f;
                int n = 0;
                foreach (var o in Pending) if (!o.kargo && o.holdUntil <= now) n++;
                return n;
            }
        }

        /// <summary>
        /// Geç teslimatın müşteri puanından götürdüğü: her gecikme en az yarım yıldız, sonra 8 dakikada bir yıldız (en fazla 3,5).
        /// Eskiden late/10 (en fazla 3): 15.11 testinde %32 geç teslimatla itibar 4,58'de kalıyordu. Hesap: %10–15 geç teslimatla
        /// itibar ~4,5–4,7, %35–40 geçle ~3,9–4,0 civarına iner (eskiden ~4,2–4,3).
        /// </summary>
        public static float GecCezasi(float late) => late > 0f ? Mathf.Min(3.5f, 0.5f + late / 8f) : 0f;

        void TrySpawn()
        {
            var shop = PickShop();
            if (shop == null) return;

            // Hiç kurye çevrimiçi değilken (çoğunlukla gece) uygulama "şu an teslimat yok" gösterir: sipariş gelmez,
            // iptal olup itibarı düşürmez. Eskiden gece 24 saat açık dükkanların siparişleri kuryesiz kalıp iptal oluyordu.
            if (CourierManager.I.OnlineCount == 0)
            {
                busyLostToday++;
                return;
            }

            int excess = BusyExcess;
            bool planliyaDondu = false;
            bool yogunKayip = excess > 0 && Random.value < Mathf.Min(0.75f, excess * 0.12f);
            if (yogunKayip && HizmetSeviyeleri.I != null && HizmetSeviyeleri.I.YogunluktaPlanliyaDoner()
                && ShopHours.IsOpenAt(shop.def, GameClock.I.TotalMinutes + 90f))
                planliyaDondu = true;   // "şu an kurye yok, 1–2 saat sonrasına planla" seçeneğini aldı: sipariş kaçmaz
            else if (yogunKayip)
            {
                busyLostToday++;
                yogunKacanToday++;
                Telemetry.Add("Kaçan sipariş: yoğunluk");
                Itibar.Yogunluk();
                OrderHeat.Record(shop.tile, true);   // müşteri henüz belli değil: dükkanın yeri
                return;
            }

            var map = CityMap.I;
            // Çoğu müşteri dükkanın yakınından sipariş verir, ama bazıları şehrin uzak bir yerinden de verebilir
            // (uzak siparişte teslimat ücreti, kurye kazancı ve söz verilen süre mesafeyle birlikte artar).
            // Yoğunlukta teslimat alanı daralır: uzak sipariş yok, yarıçap %25 küçük.
            bool dar = excess > 0;
            bool uzak = Random.value < farOrderChance;
            if (dar && uzak) { alanDaraldiToday++; Telemetry.Add("Sipariş: yoğunlukta uzak yerine yakından"); }
            var custTile = uzak && !dar
                ? map.RandomCustomerTile(shop.tile)
                : map.RandomCustomerTileNear(shop.tile, dar ? Mathf.Max(8, deliveryRadius * 3 / 4) : deliveryRadius);
            // Şehir etkinliği (konser, festival): siparişlerin bir kısmı etkinlik alanının çevresinden gelir
            if (CityEvents.TryEventSpot(out var spot, out int spotRadius))
                custTile = map.RandomCustomerTileNear(spot, spotRadius);
            // Dolandırıcılık: bilinen şaka adresi bazen yine sipariş verir; kara liste açıksa o adresten sipariş alınmaz
            custTile = Dolandiricilik.AdresSec(custTile);
            if (Dolandiricilik.Engelli(custTile)) return;
            var custDoor = map.GetDoor(custTile);
            int dist = Mathf.Max(1, map.FindPath(shop.door, custDoor).Count - 1);

            int basket = GameData.Round10(Random.Range(shop.def.basketMin, shop.def.basketMax));
            basket = GameData.Round10(basket * Muhit.SepetCarpani(custTile));   // u100: zengin muhitte sepet büyük
            // Sepet gerçek ürünlerden oluşur (menüden); tutar ürünlerin toplamı
            var items = Menus.Generate(shop.def, basket);
            basket = Mathf.Max(shop.def.basketMin / 2, Menus.Sum(items));
            // Kendi marketin: ürünler stoktan düşer; stokta olmayanlar sepetten çıkar, sepetin çoğu yoksa sipariş kaçar
            int stockCost = 0;
            if (shop.mutfak) stockCost = Mathf.RoundToInt(basket * SanalMutfak.GidaOrani);   // sanal mutfak: malzeme teslimde gider yazılır
            else if (shop.own && (DarkStore.I == null || !DarkStore.I.TakeOrder(items, ref basket, out stockCost)))
            {
                lostToday++;
                Telemetry.Add("Kaçan sipariş: kendi marketinde stok yok");
                return;
            }
            // Mal raftan düştü: sipariş aşağıda oluşmadan kaçarsa (taşıyacak kurye yok, menzil, pahalı ücret) rafa geri konur
            bool marketStogu = shop.own && !shop.mutfak;

            // Ağırlık: sepet büyüdükçe artar, biraz da rastgelelik
            float t = Mathf.InverseLerp(shop.def.basketMin, shop.def.basketMax, basket);
            float kg = Mathf.Round(Mathf.Lerp(shop.def.kgMin, shop.def.kgMax, t * 0.7f + Random.value * 0.3f) * 10f) / 10f;

            // Eczane: ilaç sertifikalı kurye yoksa uygulama bu eczaneyi "şu an teslimat yok" gösterir (sipariş kaybolur, itibar düşmez)
            if (shop.def.eczane && KuryeEgitim.Sayi(KuryeEgitim.Tur.Ilac, true) == 0)
            {
                heavyLostToday++;
                Telemetry.Add("Kaçan sipariş: ilaç sertifikalı kurye yok");
                OrderHeat.Record(custTile, true);
                if (!eczaneUyarildiBugun)
                {
                    eczaneUyarildiBugun = true;
                    EventManager.I.Notify(Dil.F("{0}'dan sipariş geldi ama çevrimiçi ilaç sertifikalı kurye yok, alınamadı. ", shop.Name) +
                                          Dil.L("Kuryeler > kart > Eğitim: \"İlaç teslimatı sertifikası\"."));
                }
                return;
            }

            // Ekipte bu ağırlığı taşıyabilecek kurye yoksa sipariş kabul edilmez
            if (!EconomyManager.AnyoneCanCarry(kg))
            {
                if (marketStogu) DarkStore.I.SonAlinaniGeriKoy();
                heavyLostToday++;
                OrderHeat.Record(custTile, true);
                if (!heavyWarnedToday)
                {
                    heavyWarnedToday = true;
                    EventManager.I.Notify(kg >= GameData.HeavyKg
                        ? Dil.F("{0}'dan {1} ağır sipariş geldi ama arabalı kuryen yok, alınamadı.", shop.Name, GameData.KgText(kg))
                        : Dil.F("{0}'dan {1} sipariş geldi ama taşıyabilecek kurye yok, alınamadı.", shop.Name, GameData.KgText(kg)));
                }
                return;
            }

            // Menzil: ekipte bu mesafeye giden kurye yoksa sipariş kaçar; müşteri uygulamaya kızar (itibar biraz düşer).
            // Gidebilen kurye varsa ama meşgulse sipariş bekler; çok beklerse müşteri iptal eder (normal iptal kuralı).
            if (!EconomyManager.AnyoneCanReach(kg, dist))
            {
                if (marketStogu) DarkStore.I.SonAlinaniGeriKoy();
                menzilLostToday++;
                Telemetry.Add("Kaçan sipariş: menzile giden kurye yok");
                OrderHeat.Record(custTile, true);
                Itibar.Iptal(MenzilItibarAgirligi);
                if (!menzilWarnedToday)
                {
                    menzilWarnedToday = true;
                    EventManager.I.Notify(Dil.F("{0}'dan {1} uzaklığa sipariş geldi ama bu mesafeye giden kuryen yok ", shop.Name, GameData.KmText(dist)) +
                                          Dil.F("({0} gerekli), kaçtı. İtibar biraz düştü. Menzil: {1}.", GameData.MenzilIcinArac(dist), GameData.MenzilOzeti()));
                }
                return;
            }

            int commission = Mathf.RoundToInt(basket * shop.Commission);
            var quote = EconomyManager.I.QuoteFee(commission, dist, kg);
            int fee = quote.Total;
            // Büyüme: kilometre taşı ve marka çarpanı komisyona ücret hesaplandıktan sonra uygulanır (müşteri ücreti düşmez, kâr artar)
            // Kendi dükkanların (market, sanal mutfak) komisyon almaz, satışın tamamı zaten senin: çarpan sadece komisyona
            if (!shop.own) commission = Mathf.RoundToInt(commission * Buyume.KomisyonCarpani);

            // Pahalı teslimat ücreti = müşteri vazgeçebilir (kötü hava ücretini çoğu müşteri anlayışla karşılar)
            // Ücret ~3,75 € (1500 Ft) iken müşterilerin ~%90'ı sipariş verir, 5 €'da ~%73, 6,25 €'da ~%57
            float accept = Mathf.Clamp(1.4f - (fee - quote.weather * 0.7f) / 3000f, 0.15f, 1f);
            if (RivalCompany.I != null) accept *= RivalCompany.I.PriceSensitivity; // rakip fiyat kırıyorsa
            // Abone: teslimat ücreti ödemediği için pahalı ücret yüzünden vazgeçmez
            bool uye = Abonelik.I != null && Abonelik.I.AboneSiparisiMi();
            if (!uye && Random.value > accept)
            {
                if (marketStogu) DarkStore.I.SonAlinaniGeriKoy();
                lostToday++;
                Telemetry.Add("Kaçan sipariş: teslimat ücreti pahalı");
                Telemetry.Add($"Kaçan sipariş ücreti: {(fee / 500) * 500}+ Ft");
                OrderHeat.Record(custTile, true);
                return;
            }

            float now = GameClock.I.TotalMinutes;
            var o = new Order
            {
                shop = shop,
                customerTile = custTile,
                customerDoor = custDoor,
                customerType = Muhit.MusteriTuru(custTile),   // u100: zengin muhitte cömert müşteri daha çok
                addressIssue = RandomAddressIssue(),
                basket = basket,
                distance = dist,
                weightKg = kg,
                commissionIncome = commission,
                deliveryFee = fee,
                feeBase = quote.basePart,
                feeKm = quote.kmPart,
                feeExtra = quote.extra,
                feeWeather = quote.weather,
                createdAt = now,
                items = items,
                customerName = GameData.RandomName(),
                customerNote = Addresses.RandomNote(),
                stockCost = stockCost
            };
            o.SetAddress(custTile, custDoor);
            Addresses.RandomNote(out var note, out var noteTr);
            o.customerNote = note;
            o.noteTranslation = noteTr;
            if (uye) Abonelik.I.UyeSiparisi(o, quote.basePart + quote.kmPart);   // taban + km ücreti müşteriden alınmaz (en fazla 2,50 €)
            // Nakit ödeme: marketlerde daha sık. Müşteri yuvarlak banknot verir, para üstü hazırlanır.
            if (Random.value < (shop.def.isMarket ? cashChanceMarket : cashChanceFood))
            {
                o.cashPay = true;
                int amt = o.CashAmount;
                int[] steps = { 1000, 5000, 10000, 20000 };
                int step = steps[Random.Range(0, steps.Length)];
                o.cashGiven = (amt + step - 1) / step * step;
                if (o.cashGiven == amt && Random.value < 0.5f) o.cashGiven += 1000;
            }
            // Eczane: kartla ödenir, kapıda kimlik/PIN kontrolüyle teslim (temassız ve dolap yok)
            if (shop.def.eczane)
            {
                o.eczane = true;
                o.cashPay = false;
            }
            // Temassız teslimat: kartla ödenen siparişlerin ~%22'si (not "kapıya bırakın" diyorsa her zaman)
            o.noContact = !o.cashPay && !o.eczane && (Random.value < 0.22f || NotTemassiz(o.customerNote) || NotTemassiz(o.noteTranslation));
            if (o.eczane) { o.customerNote = Dil.L("Kimlik/PIN ile teslim: kapıda bekleyin."); o.noteTranslation = ""; }
            // Paket dolabı: müşteri siparişi mahalledeki dolaptan alır (kat, asansör, kapı kodu, evde yok derdi yok)
            if (!o.cashPay && !o.eczane && UpgradeManager.I != null && Random.value < UpgradeManager.I.DolapOrani)
            {
                o.dolap = true;
                o.noContact = true;
                o.floor = 0;
                o.elevator = true;
                o.elevatorBroken = false;
                o.codeMissing = false;
                o.doorCode = null;
                o.addressIssue = AddressIssue.Yok;
                o.customerNote = Dil.L("Paket dolabına bırakın.");
                o.noteTranslation = "";
            }
            Dolandiricilik.SiparisOlustu(o);   // şaka siparişi mi (adreste kimse yok)
            // Hazırlık: dükkanın hızı × saat yoğunluğu × mutfaktaki sıra (öncelikli hazırlık anlaşması sırayı atlar)
            o.readyAt = now + shop.def.prepMinutes * shop.prepMultiplier * Mutfak.Carpan(shop) * Random.Range(0.8f, 1.3f);
            // Söz verilen süre (uygulamadaki gibi): kurye dükkana giderken yemek hazırlanır (en az ~8 dk yol payı),
            // sonra ortalama ~11 km/saat ile müşteriye, kapıda geçen süre ve pay (aceleci müşteride daha az)
            // Pay: uygulamalar söz verdikleri süreyi siparişlerin ~%80'i zamanında gelecek şekilde verir
            o.deadlineAt = Mathf.Max(o.readyAt, now + 8f) + dist / 0.9f + (o.customerType == CustomerType.Aceleci ? 10f : 18f)
                           + o.DoorMinutes(1f, true); // müşteri katını da hesaba katan tahmini süre
            // Hizmet seviyeleri: planlı teslimat (yoğunlukta kaçacakken ya da müşteri sonraki saati seçti) ya da ekspres
            var hz = HizmetSeviyeleri.I;
            if (hz != null)
            {
                if (planliyaDondu || hz.PlanliSecer(o)) hz.PlanliUygula(o, planliyaDondu);
                else if (hz.EkspresSecer(o, o.readyAt - now)) hz.EkspresUygula(o);
            }
            OzelSiparisler.Uygula(o);   // u80: fatura döngüsünün özel sipariş türleri (acil, VIP, ünlü, altın...)
            o.marker = SpriteFactory.Create(Dil.F("Müşteri #{0}", o.id), markerRoot, true,
                o.ozelTur >= 0 ? OzelSiparisler.Renk : o.IsHeavy ? new Color(0.75f, 0.35f, 1f) : new Color(1f, 0.6f, 0.2f),
                CityMap.ToWorld(custTile), o.IsHeavy ? 0.6f : 0.45f, 15); // 3D binaların üstünde görünsün

            PlanCancellation(o, now);
            Pending.Add(o);
            shop.ordersTotal++;
            OrderHeat.Record(custTile, false);
        }

        void ExpirePending()
        {
            float now = GameClock.I.TotalMinutes;
            for (int i = Pending.Count - 1; i >= 0; i--)
            {
                var o = Pending[i];
                float limit = pendingTimeout + (o.supportCalled ? SupportManager.I.extraWaitMinutes : 0f);
                if (o.catering || o.planli || o.kargo) limit = Mathf.Max(limit, o.deadlineAt - o.createdAt + 10f);   // kurumsal/planlı/kargo: teslim saati geçene kadar bekler
                if (now - o.createdAt < limit) continue;
                if (o.catering && KurumsalSiparisler.I != null) KurumsalSiparisler.I.Kacti(o);
                if (o.kargo)
                {
                    // Kargo paketi gün içinde dağıtılamadı: depoya döner, kargo şirketi ceza keser (itibar etkilenmez)
                    o.status = OrderStatus.Iptal;
                    if (o.marker != null) Destroy(o.marker.gameObject);
                    Pending.RemoveAt(i);
                    if (o.isletme) { if (IsletmeTeslimati.I != null) IsletmeTeslimati.I.Kacti(o); }
                    else if (KargoAnlasmasi.I != null) KargoAnlasmasi.I.Kacti(o);
                    continue;
                }
                if (SupportManager.I.TryCallCustomer(o)) continue; // destek müşteriyi arayıp oyalar
                o.status = OrderStatus.Iptal;
                if (o.marker != null) Destroy(o.marker.gameObject);
                Pending.RemoveAt(i);
                // Kendi marketin: iptal olan siparişin ürünleri rafa geri döner (eskiden stok boşa gidiyordu)
                if (o.shop.own && !o.shop.mutfak && DarkStore.I != null) DarkStore.I.ReturnStock(o.stockCost);
                cancelledToday++;
                cancelledByHour[GameClock.I.Hour]++;
                Telemetry.Add(o.priceDeclines > 0 || o.rejectedBy.Count > 0 ? "İptal: kuryeler kazancı beğenmedi / reddetti" : "İptal: zamanında kurye bulunamadı");
                Telemetry.Add($"İptal dükkan: {o.shop.Name}");
                Telemetry.Add($"İptal saat: {GameClock.I.Hour:00}");
                Telemetry.Line($"İPTAL #{o.id} {o.shop.Name} {GameData.KmText(o.distance)} · red {o.priceDeclines}/{o.rejectedBy.Count} · bekleyen {Pending.Count} · çevrimiçi kurye {CourierManager.I.OnlineCount}");
                OrderHeat.Record(o.customerTile, true);
                MapFx.Cancelled(o);
                if (GoalManager.I != null) GoalManager.I.OnCancelled();
                if (RivalCompany.I != null) RivalCompany.I.OnCancelled(o);
                bool rejected = o.priceDeclines > 0 || o.rejectedBy.Count > 0;
                if (rejected) cancelledRejectedToday++;
                Itibar.Iptal(1f);   // müşteri 1 yıldız vermiş sayılır
                IptalBildir(rejected
                    ? Dil.F("#{0} ({1}) iptal oldu: kuryeler teklifi gördü ama kabul etmedi. İtibar düştü.", o.id, o.shop.Name)
                    : Dil.F("#{0} ({1}) kurye bulunamadığı için iptal oldu. İtibar düştü.", o.id, o.shop.Name));
            }
        }

        // ------------------------------------------------------------------ gerçekçi iptaller
        //
        // Gerçekte siparişlerin ~%1,5–3'ü iptal olur (Otter 2024 verisi):
        //  • Dükkan iptali: ürün kalmamış, mutfak kapandı / çok yoğun. Markette daha sık (stok). Kapanıştan önceki son saatte,
        //    gece geç saatte ve bayram/yılbaşı gibi günlerde belirgin artar.
        //  • Müşteri vazgeçer: siparişi verdikten hemen sonra fikrini değiştirir (az; gece daha sık).
        //  • Müşteri beklemekten vazgeçer: sipariş dükkandan alınmadan beklenenden çok gecikirse (kurye yok / geç geldi).
        // Dükkandan alınmış sipariş iptal edilemez. Dükkana varmış kuryeye boşa gidiş ücreti ödenir.

        void PlanCancellation(Order o, float now)
        {
            if (o.shop.own || o.planli || o.kargo) return; // kendi marketinde stok sistemi zaten eksikleri yönetiyor; planlı saatini kendi seçti
            int hour = GameClock.I.Hour;
            bool night = hour >= 22 || hour < 4;
            bool lastHour = !ShopHours.Is24h(o.shop.def) && !ShopHours.IsOpenAt(o.shop.def, now + 60f);
            float holiday = 1f;
            if (CityEvents.I != null)
            {
                var e = CityEvents.I.ActiveNow;
                if (e != null && (e.title.Contains("Noel") || e.title.Contains(Dil.L("Yılbaşı")))) holiday = 3f;
            }

            float pShop = (o.shop.def.isMarket ? 0.020f : 0.008f) * (lastHour ? 2.5f : 1f) * (night ? 1.5f : 1f) * holiday;
            float pMind = 0.004f * (night ? 2f : 1f);
            float r = Random.value;
            if (r < pShop)
            {
                o.cancelPlan = 1;
                o.cancelAt = now + Random.Range(2f, 10f);
                o.cancelReason = o.shop.def.isMarket
                    ? (Random.value < 0.75f ? Dil.L("ürünlerin çoğu stokta kalmamış") : Dil.L("market çok yoğun, siparişi hazırlayamıyor"))
                    : lastHour ? Dil.L("mutfak kapanmak üzere") : (Random.value < 0.5f ? Dil.L("bir ürün kalmamış") : Dil.L("mutfak çok yoğun"));
            }
            else if (r < pShop + pMind)
            {
                o.cancelPlan = 2;
                o.cancelAt = now + Random.Range(0.5f, 3f);
                o.cancelReason = Dil.L("müşteri fikrini değiştirdi");
            }
        }

        void RollCancellations(float dm)
        {
            float now = GameClock.I.TotalMinutes;
            for (int i = Pending.Count - 1; i >= 0; i--) CheckCancel(Pending[i], now, dm);
            for (int i = Active.Count - 1; i >= 0; i--)
                if (i < Active.Count && Active[i].status == OrderStatus.Atandi) CheckCancel(Active[i], now, dm);
        }

        void CheckCancel(Order o, float now, float dm)
        {
            if (o.catering || o.kargo) return;   // kurumsal sipariş anlaşmalı / kargo paketi: müşteri vazgeçmez, teslim saati geçerse ExpirePending kaçırır
            if (o.cancelPlan > 0 && now >= o.cancelAt) { CancelOrder(o, o.cancelPlan); return; }
            // Beklemekten vazgeçme (gerçekte müşteri, uygulamada gördüğü tahmini varış saatine göre sabreder):
            //  - kurye hâlâ atanmadıysa: 12 dk sonra yavaşça artan ihtimal ("kurye aranıyor" ekranında bekleme)
            //  - kurye atandı ama sipariş henüz alınmadıysa: ancak söz verilen saat GEÇİNCE, daha düşük ihtimal
            //  - sipariş dükkandan alındıysa hiç iptal yok (RollCancellations zaten bakmıyor)
            float over, hazard;
            if (o.courier == null)
            {
                over = now - (Mathf.Max(o.createdAt, o.holdUntil) + 12f);   // planlı: saati gelince aramaya başlanır
                if (over <= 0f) return;
                hazard = Mathf.Min(0.012f, 0.0008f * over);
            }
            else
            {
                over = now - o.deadlineAt;
                if (over <= 0f) return;
                hazard = Mathf.Min(0.008f, 0.0005f * over);
            }
            if (o.customerType == CustomerType.Aceleci) hazard *= 1.5f;
            if (Random.value < 1f - Mathf.Exp(-hazard * dm))
            {
                float waited = now - o.createdAt;
                o.cancelReason = o.courier == null
                    ? Dil.F("{0:0} dk kurye bulunamadı, vazgeçti", waited)
                    : Dil.F("söz verilen saati {0:0} dk geçti, vazgeçti", over);
                CancelOrder(o, 3);
            }
        }

        // İptal bildirimleri gruplanır: saatte bir tanesi akışa düşer, aradakiler sayılıp bir sonrakine eklenir
        float iptalBildirimAni = -1000f;
        int iptalBekleyen;

        void IptalBildir(string metin)
        {
            float now = GameClock.I.TotalMinutes;
            if (now - iptalBildirimAni >= 60f)
            {
                EventManager.I.Notify(metin + (iptalBekleyen > 0 ? Dil.F(" (Son bir saatte {0} iptal daha: Kayıtlar'a bak.)", iptalBekleyen) : ""));
                iptalBildirimAni = now;
                iptalBekleyen = 0;
            }
            else
            {
                iptalBekleyen++;
                EventManager.I.NotifyQuiet(metin);
            }
        }

        /// <summary>1 dükkan, 2 müşteri vazgeçti, 3 müşteri gecikme yüzünden vazgeçti.</summary>
        void CancelOrder(Order o, int reason)
        {
            float now = GameClock.I.TotalMinutes;
            var c = o.courier;
            bool atShop = false;
            if (c != null) atShop = c.AbortTask(o);
            Pending.Remove(o);
            Active.Remove(o);
            o.status = OrderStatus.Iptal;
            if (o.marker != null) Destroy(o.marker.gameObject);
            if (o.shop.own && !o.shop.mutfak && DarkStore.I != null) DarkStore.I.ReturnStock(o.stockCost);
            OrderHeat.Record(o.customerTile, true);
            MapFx.Cancelled(o);

            // Dükkana varıp bekleyen kurye boşa gitmesin: küçük ücret (gerçek uygulamalardaki gibi)
            if (atShop && c != null)
            {
                int comp = Mathf.RoundToInt(c.V.basePay * 0.6f / 10f) * 10;
                EconomyManager.I.SpendCampaign(comp, Dil.F("Boşa gidiş ücreti #{0}: {1}", o.id, c.courierName));
                c.Earn(comp);
            }

            string who = c != null ? $" ({c.ShortName} {(atShop ? Dil.L("dükkanda bekliyordu, boşa gidiş ücreti aldı") : Dil.L("yoldaydı, yeni işe geçti"))})" : "";
            switch (reason)
            {
                case 1:
                    cancelledShopToday++;
                    Telemetry.Add("İptal: dükkan iptal etti");
                    Itibar.Iptal(0.3f);   // müşteri biraz da uygulamaya kızar
                    EventManager.I.Notify(Dil.F("#{0} {1} siparişi iptal etti: {2}.{3}", o.id, o.shop.Name, o.cancelReason, who));
                    break;
                case 2:
                    cancelledCustomerToday++;
                    Telemetry.Add("İptal: müşteri vazgeçti");
                    EventManager.I.Notify(Dil.F("#{0} ({1}) müşteri siparişten vazgeçti.{2}", o.id, o.shop.Name, who));
                    break;
                default:
                    cancelledToday++;
                    cancelledDelayToday++;
                    cancelledByHour[GameClock.I.Hour]++;
                    Telemetry.Add("İptal: müşteri gecikme yüzünden vazgeçti");
                    if (GoalManager.I != null) GoalManager.I.OnCancelled();
                    if (RivalCompany.I != null) RivalCompany.I.OnCancelled(o);
                    Itibar.Iptal(1f);
                    IptalBildir(Dil.F("#{0} ({1}) müşteri iptal etti: {2}. İtibar düştü.{3}", o.id, o.shop.Name, o.cancelReason, who));
                    break;
            }
            Telemetry.Add($"İptal dükkan: {o.shop.Name}");
            Telemetry.Line($"İPTAL ({(reason == 1 ? Dil.L("dükkan") : reason == 2 ? Dil.L("müşteri") : "gecikme")}) #{o.id} {o.shop.Name} · {o.cancelReason} · {now - o.createdAt:0} dk");
        }

        /// <param name="idleSurplus">Bekleyen siparişten fazla boşta kurye varsa true: toplu taşıma yerine boş kurye tercih edilir.</param>
        float EstimateEta(Courier c, Order o, bool idleSurplus)
        {
            float eta = c.EstimateMinutes(o);
            bool batch = c.CanBatch(o);
            if (idleSurplus)
            {
                // Boşta kurye bolken çantası dolu kuryeye ek paket verme: ilk paket gecikir, yemek soğur.
                // Sadece aynı dükkandan ve müşterisi rotası üstündeyse küçük bir ceza ile hâlâ mümkün.
                if (c.OrderCount > 0) eta += batch && c.CustomerNearRoute(o) ? 2f : 8f;
            }
            else
            {
                // Kurye kıtken toplu sipariş avantajlı (aynı/yakın dükkan, yakın müşteri)
                if (batch) eta -= 3f;
                if (batch && c.CustomerNearRoute(o)) eta -= 3f;
            }
            return eta;
        }

        /// <summary>Şu an yeni iş alabilecek boştaki (elinde paket olmayan) çevrimiçi kurye sayısı.</summary>
        public int IdleCourierCount()
        {
            int n = 0;
            foreach (var c in CourierManager.I.Couriers)
                if (c.IsOnline && c.OrderCount == 0 && c.CanTakeMore && c.State == CourierState.Bosta) n++;
            return n;
        }

        /// <summary>
        /// u133 (performans): atanabilir kuryeler (CanTakeMore ve BagYoung) her çağrıda bir kez süzülür; siparişe bağlı değerler
        /// (gelir, gereken kâr) kurye döngüsünün dışında, kurye ücreti çift başına bir kez hesaplanır. Sonuç eskisiyle aynı:
        /// bir çağrı içinde atama kuryenin kapasitesini yalnız azaltır, eski paketi taze yapmaz. Eskiden 128× hızda her karede
        /// bekleyen her sipariş için bütün kuryeler taranıyordu (geç oyunda 350 kurye × 100+ sipariş × 3 tur).
        /// </summary>
        static readonly List<Courier> atamaAdaylari = new List<Courier>();

        void AutoAssign()
        {
            if (Pending.Count == 0) return;
            atamaAdaylari.Clear();
            foreach (var c in CourierManager.I.Couriers)
                if (c.CanTakeMore && c.BagYoung) atamaAdaylari.Add(c);
            if (atamaAdaylari.Count == 0) return;

            float now = GameClock.I.TotalMinutes;
            bool idleSurplus = IdleCourierCount() > AktifBekleyen;
            bool akilli = UpgradeManager.I.SmartDispatch;
            var eco = EconomyManager.I;
            // İki tur: önce ekspres siparişler (30 dk sözü var), sonra diğerleri. Kargo paketleri en sona kalır:
            // boşta kurye yoksa yemek siparişinin önüne geçmez.
            for (int tur = 0; tur < 3; tur++)
            for (int i = 0; i < Pending.Count; i++)
            {
                var o = Pending[i];
                bool acilIsletme = o.isletme && o.deadlineAt - now < IsletmeTeslimati.AcilDk;   // işletme paketi: süresi daralınca öne
                int siparisTuru = o.ekspres ? 0 : o.kargo && !acilIsletme ? 2 : 1;
                if (siparisTuru != tur) continue;
                if (o.holdUntil > now) continue;   // planlı: saati gelmedi
                if (o.kargo && !acilIsletme && !idleSurplus && AktifBekleyen > 0) continue;   // kargo: önce bekleyen yemek/market siparişleri

                // 10 dk'dan uzun bekleyen ve fiyat yüzünden reddedilen sipariş: reddedenlere bir kez daha, daha esnek sorulur
                if (!o.secondRound && o.priceDeclines > 0 && now - o.createdAt > 10f)
                {
                    o.secondRound = true;
                    o.rejectedBy.Clear();
                }

                int gelir = o.CompanyIncome + o.aboneUcreti;          // ProfitIf'in kuryeden bağımsız kısmı
                int gereken = eco.RequiredAssignProfit(o);
                Courier best = null;
                float bestScore = float.MaxValue;
                foreach (var c in atamaAdaylari)
                {
                    if (!c.CanTakeMore || !c.CanCarry(o) || o.rejectedBy.Contains(c)) continue;
                    if (!c.BagYoung) continue;   // çantasında eski paket varsa önce onları bitirsin
                    if (o.cashPay && !c.CanTakeCash(o.CashAmount)) continue; // nakit limiti
                    int ucret = eco.CourierPay(c, o.distance);
                    int profit = gelir - ucret;
                    if (profit < gereken) continue; // zararına / çok az kârlı iş yok
                    float score = EstimateEta(c, o, idleSurplus);
                    if (akilli)
                    {
                        // Akıllı dispatcher: teklifi beğenmesi muhtemel kuryeyi öne alır
                        int courierGets = ucret + CampaignManager.I.BoostAmount(ucret);
                        if (!c.LikesOffer(o, courierGets)) score += 30f;
                        if (prioritizeProfit) score -= profit / 40f;
                    }
                    if (score < bestScore)
                    {
                        bestScore = score;
                        best = c;
                    }
                }
                if (best != null && Assign(o, best)) i--;
            }
        }

        /// <summary>
        /// Siparişi kuryeye teklif eder. Zararına ise reddedilir.
        /// Moralsiz / yorgun kurye teklifi geri çevirebilir.
        /// </summary>
        public bool Assign(Order o, Courier c) => Assign(o, c, false);

        public bool Assign(Order o, Courier c, bool manual)
        {
            if (o.status != OrderStatus.Bekliyor || c == null || !c.CanTakeMore || o.rejectedBy.Contains(c)) return false;
            if (o.cashPay && !c.CanTakeCash(o.CashAmount))
            {
                if (manual) EventManager.I.Notify(Dil.F("#{0} nakit sipariş: {1}'ın nakit limiti dolu ({2} / {3}).", o.id, c.ShortName, GameData.Ft(c.cashHeld), GameData.Ft(Courier.CashLimit)));
                return false;
            }
            if (!c.V.Ulasir(o.distance))
            {
                EventManager.I.Notify(Dil.F("#{0} ({1}) {2}'ın aracının menzili dışında ({3}: {4}); {5} gerekli.", o.id, GameData.KmText(o.distance), c.ShortName, c.V.name, c.V.MenzilYazi, GameData.MenzilIcinArac(o.distance)));
                return false;
            }
            if (!c.CanCarry(o))
            {
                EventManager.I.Notify(Dil.F("#{0} ({1}) {2}'ın aracına fazla ağır.", o.id, GameData.KgText(o.weightKg), c.ShortName));
                return false;
            }

            int pay = EconomyManager.I.CourierPay(c, o.distance);
            int need = EconomyManager.I.RequiredAssignProfit(o);
            if (o.CompanyIncome + o.aboneUcreti - pay < need)   // abone: teslimat ücretini üyelik karşılıyor
            {
                EventManager.I.Notify(o.CompanyIncome - pay < 0
                    ? Dil.F("#{0} {1}'a atanamadı: zararına iş olur ({2}).", o.id, c.ShortName, Ft(o.CompanyIncome - pay))
                    : Dil.F("#{0} {1}'a atanamadı: kâr {2}, en az {3} olmalı.", o.id, c.ShortName, Ft(o.CompanyIncome - pay), Ft(need)));
                return false;
            }
            pay = EconomyManager.I.CourierPayActual(c, o.distance);   // kriz zamları dahil gerçek ödeme (kârdan çıkar)

            // Kurye tahmini kazancı görür; beğenmezse reddeder, sipariş başka kuryeyi bekler
            int boost = CampaignManager.I.BoostAmount(pay);
            if (!c.WillAcceptOffer(o, pay + boost))
            {
                c.NoteOffer(o, pay + boost, false, Dil.F("kazanç düşük (saatlik ~{0})", Ft((long)c.OfferHourly(o, pay + boost))));
                o.rejectedBy.Add(c);
                o.priceDeclines++;
                rejectedToday++;
                if (manual)
                    EventManager.I.Notify(Dil.F("{0} #{1} teklifini beğenmedi: tahmini {2} için ~{3:0} dk ", c.ShortName, o.id, Ft(pay + boost), c.EstimateMinutes(o)) +
                                          Dil.F("(saatlik ~{0}).", Ft((long)c.OfferHourly(o, pay + boost))));
                return false;
            }

            if (Random.value < c.RejectChance)
            {
                c.NoteOffer(o, pay + boost, false, c.fatigue >= 0.75f ? Dil.L("çok yorgun") : Dil.L("morali düşük"));
                o.rejectedBy.Add(c);
                rejectedToday++;
                EventManager.I.Notify(Dil.F("{0} #{1} siparişini reddetti (moral %{2:0}, yorgunluk %{3:0}).", c.ShortName, o.id, c.morale * 100f, c.fatigue * 100f));
                return false;
            }

            c.NoteOffer(o, pay + boost, true, "");
            o.courierPay = pay;
            o.boostPay = CampaignManager.I.BoostAmount(pay); // müşteriye yansımaz, kârdan ödenir
            o.courier = c;
            if (o.assignedAt < 0f) o.assignedAt = GameClock.I.TotalMinutes;
            o.status = OrderStatus.Atandi;
            Pending.Remove(o);
            Active.Add(o);
            if (o.marker != null) o.marker.color = o.IsHeavy ? new Color(0.9f, 0.65f, 1f) : new Color(1f, 0.85f, 0.3f);
            c.Assign(o);
            if (o.batched) batchedToday++;
            return true;
        }

        /// <summary>
        /// Müşteri bazen bahşiş verir. Bahşiş tamamen kuryenin; şirket kasasına girmez.
        /// İhtimal: müşteri tipi, puan, hava, gece ve ağır paket etkiler.
        /// </summary>
        void RollTip(Order o, Courier c, float late)
        {
            float chance;
            switch (o.customerType)
            {
                case CustomerType.Comert: chance = 0.70f; break;
                case CustomerType.Aceleci: chance = late > 0f ? 0f : 0.15f; break;
                case CustomerType.Zor: chance = 0.03f; break;
                default: chance = 0.15f; break;
            }
            if (o.rating < 3f) chance = 0f;
            else if (o.rating >= 4.5f) chance *= 1.5f;

            var w = WeatherSystem.I;
            bool badWeather = w.IsRainy || w.Current == WeatherKind.Karli || w.Current == WeatherKind.Soguk;
            int h = GameClock.I.Hour;
            if (badWeather) chance *= 1.5f;           // "bu havada geldin, sağ ol"
            if (h >= 22 || h < 6) chance *= 1.3f;     // gece teslimatı
            if (o.IsHeavy) chance *= 1.5f;            // ağır paketi kapıya kadar taşıdı
            chance *= Muhit.BahsisSansCarpani(o.customerTile);   // u100: villa muhiti ve ücra ev

            if (Random.value >= Mathf.Min(0.95f, chance)) return;

            float max = o.customerType == CustomerType.Comert ? 1500f : 800f;
            if (o.basket > 15000) max += 500f;
            max += Muhit.BahsisTavanEki(o.customerTile);
            o.tip = Mathf.RoundToInt(Random.Range(200f, max) / 50f) * 50;

            if (o.cashPay)
                c.EarnCashTip(o.tip);                       // nakit bahşiş doğrudan kuryenin cebine
            else
            {
                EconomyManager.I.money += o.tip;           // müşteri uygulamadan ödedi (gelir değil, kuryeye aktarılır)
                c.Earn(o.tip);                             // kuryenin hesabına yazılır, kesimde ödenir
            }
            c.tipsTotal += o.tip;
            c.tipsToday += o.tip;
            c.morale = Mathf.Min(1f, c.morale + (o.tip >= 800 ? 0.02f : 0.01f));
            if (o.tip >= 2000)   // 5 €'dan büyük bahşiş haber akışına düşer; küçükleri gün sonu raporunda
            {
                string why = badWeather ? Dil.L(" (kötü havada geldiği için)") : (o.IsHeavy ? Dil.L(" (ağır paketi kapıya taşıdığı için)") : Muhit.Neden(o.customerTile));
                EventManager.I.Notify(Dil.F("{0} müşteriden {1} bahşiş aldı{2}!", c.ShortName, GameData.Ft(o.tip), why));
            }
        }

        /// <summary>Kurye teslim almayı iptal etti: sipariş tekrar bekleyenlere döner, o kuryeye bir daha teklif edilmez.</summary>
        public void ReturnToPending(Order o, Courier c)
        {
            o.status = OrderStatus.Bekliyor;
            o.courier = null;
            o.courierPay = 0;
            o.boostPay = 0;
            o.rejectedBy.Add(c);
            o.createdAt = GameClock.I.TotalMinutes; // yeni kurye için süre baştan başlar
            o.supportCalled = false;
            Active.Remove(o);
            if (!Pending.Contains(o)) Pending.Insert(0, o);
            if (o.marker != null) o.marker.color = o.ozelTur >= 0 ? OzelSiparisler.Renk : o.IsHeavy ? new Color(0.75f, 0.35f, 1f) : new Color(1f, 0.6f, 0.2f);
        }

        /// <summary>
        /// Teslimat robotunun götürdüğü sipariş (RobotFilo). Kurye yok: kurye ücreti, bahşiş, moral, kurye mesajı yok;
        /// gelir, puan, itibar, hedefler ve harita katmanları normal teslimat gibi işlenir.
        /// </summary>
        public void CompleteByRobot(Order o)
        {
            float now = GameClock.I.TotalMinutes;
            o.status = OrderStatus.Teslim;
            o.deliveredAt = now;
            o.robot = true;
            o.courierPay = 0;
            o.boostPay = 0;
            float late = now - o.deadlineAt;
            Telemetry.Add("Teslim edildi (robot)");
            Telemetry.DayDelivered++;
            Telemetry.DayMinutes += now - o.createdAt;
            if (late > 0f) Telemetry.DayLate++;
            if (late > 15f) Telemetry.DayLate15++;
            float rating = 4.6f;   // robotlar güler yüzlü değil ama dakik ve temiz
            rating -= GecCezasi(late);
            if (o.shop.def.hotFood && now - o.pickedAt > 25f) { rating -= 0.8f; o.deliveredCold = true; Telemetry.DayCold++; }
            if (o.customerType == CustomerType.Zor) rating -= 0.7f;
            if (o.customerType == CustomerType.Aceleci && late > 0f) rating -= 1f;
            if (o.dolap) rating += 0.2f;
            rating -= RestoranReklam.PuanCezasi;   // uygulama reklamla dolu
            if (o.shop.mutfak) rating += SanalMutfak.PuanEki(o.shop);
            o.rating = Mathf.Clamp(rating, 1f, 5f);
            if (o.shop.mutfak && SanalMutfak.I != null) SanalMutfak.I.Teslim(o);
            OrderHeat.RecordDelivery(o.customerTile, now - o.createdAt);
            DukkanKari.Record(o);
            RestoranReklam.SatisKaydet(o);   // reklam bedeli dükkanın satışından
            if (RivalCompany.I != null) RivalCompany.I.OnDelivered(o, late);
            EconomyManager.I.RegisterDelivery(o);
            MapFx.Delivered(o, late);
            Itibar.Puan(o.rating);
            if (o.marker != null) Destroy(o.marker.gameObject);
            Pending.Remove(o);
            Active.Remove(o);
            History.Insert(0, o);
            if (History.Count > 50) History.RemoveAt(History.Count - 1);
            if (GoalManager.I != null) GoalManager.I.OnDelivered(o);
            if (DarkStore.I != null) DarkStore.I.OnDelivered(o);
        }

        /// <summary>
        /// Kurumsal (catering) sipariş: fiyatı ve saati önceden anlaşılmış, müşteri pazarlığı ve vazgeçmesi yok.
        /// KurumsalSiparisler teslim saatinden ~50 dk önce çağırır; sipariş normal bekleyenler listesine girer.
        /// </summary>
        public Order OzelSiparis(Shop shop, Vector2Int custTile, int hedefSepet, float kg, int teslimatUcreti, float hazirAt, float sozAt, string not)
        {
            var map = CityMap.I;
            var custDoor = map.GetDoor(custTile);
            int dist = Mathf.Max(1, map.FindPath(shop.door, custDoor).Count - 1);
            var items = Menus.Generate(shop.def, hedefSepet);
            int basket = Mathf.Max(hedefSepet / 2, Menus.Sum(items));
            float now = GameClock.I.TotalMinutes;
            var o = new Order
            {
                shop = shop,
                customerTile = custTile,
                customerDoor = custDoor,
                customerType = CustomerType.Normal,
                addressIssue = AddressIssue.Yok,
                basket = basket,
                distance = dist,
                weightKg = kg,
                commissionIncome = Mathf.RoundToInt(basket * shop.Commission * Buyume.KomisyonCarpani),
                deliveryFee = teslimatUcreti,
                feeBase = teslimatUcreti,
                createdAt = now,
                items = items,
                customerName = GameData.RandomName(),
                stockCost = 0
            };
            o.SetAddress(custTile, custDoor);
            o.floor = 0;                  // ofis resepsiyonu
            o.elevator = true;
            o.elevatorBroken = false;
            o.codeMissing = false;
            o.customerNote = not;
            o.noteTranslation = "";
            o.catering = true;
            o.readyAt = hazirAt;
            o.deadlineAt = sozAt;
            o.marker = SpriteFactory.Create(Dil.F("Kurumsal #{0}", o.id), markerRoot, true, new Color(1f, 0.85f, 0.3f),
                CityMap.ToWorld(custTile), 0.6f, 15);
            Pending.Add(o);
            shop.ordersTotal++;
            OrderHeat.Record(custTile, false);
            return o;
        }

        /// <summary>
        /// Kargo paketi (KargoAnlasmasi): sepet ve komisyon yok, kargo şirketi mesafeye göre öder. Acelesi yok (akşama kadar),
        /// müşteri vazgeçmez; atamada en sona kalır. Kapı kodu, kat ve evde yok derdi normal siparişteki gibi.
        /// </summary>
        public Order KargoSiparisi(Shop depo, Vector2Int custTile, float kg, float sonAn)
        {
            var map = CityMap.I;
            var custDoor = map.GetDoor(custTile);
            int dist = Mathf.Max(1, map.FindPath(depo.door, custDoor).Count - 1);
            int ucret = KargoAnlasmasi.Ucret(dist);
            float now = GameClock.I.TotalMinutes;
            var o = new Order
            {
                shop = depo,
                customerTile = custTile,
                customerDoor = custDoor,
                customerType = CustomerType.Normal,
                addressIssue = RandomAddressIssue(),
                basket = 0,
                distance = dist,
                weightKg = kg,
                commissionIncome = 0,
                deliveryFee = ucret,
                feeBase = ucret,
                createdAt = now,
                items = new List<OrderItem> { new OrderItem { name = kg >= 8f ? Dil.L("Büyük kargo kolisi") : Dil.L("Kargo paketi"), qty = 1, unitPrice = 0, cat = 'N' } },
                customerName = GameData.RandomName(),
                stockCost = 0
            };
            o.SetAddress(custTile, custDoor);
            o.customerNote = Dil.L("Kargo: imza gerekmez, evde yoksa kapıya bırakın.");
            o.noteTranslation = "";
            o.noContact = Random.value < 0.6f;
            o.kargo = true;
            o.readyAt = now + 2f;
            o.deadlineAt = Mathf.Max(now + 90f, sonAn);
            o.marker = SpriteFactory.Create(Dil.F("Kargo #{0}", o.id), markerRoot, true, new Color(0.75f, 0.58f, 0.36f),
                CityMap.ToWorld(custTile), 0.4f, 15);
            Pending.Add(o);
            depo.ordersTotal++;
            return o;
        }

        /// <summary>
        /// İşletme teslimatı (IsletmeTeslimati): eczane, çiçekçi gibi bir iş ortağının paketi. Sepet ve komisyon yok; işletme sabit ücret
        /// öder. Kargo gibi işaretlenir (atamada yemek siparişinin önüne geçmez, müşteri vazgeçmez, itibarı etkilemez) ama 90 dk içinde
        /// teslim edilmeli; süresi daralınca normal sıraya alınır.
        /// </summary>
        public Order IsletmeSiparisi(Shop ortak, Vector2Int custTile, float kg, string urun, string not)
        {
            var map = CityMap.I;
            var custDoor = map.GetDoor(custTile);
            int dist = Mathf.Max(1, map.FindPath(ortak.door, custDoor).Count - 1);
            int ucret = IsletmeTeslimati.Ucret(dist);
            float now = GameClock.I.TotalMinutes;
            var o = new Order
            {
                shop = ortak,
                customerTile = custTile,
                customerDoor = custDoor,
                customerType = CustomerType.Normal,
                addressIssue = RandomAddressIssue(),
                basket = 0,
                distance = dist,
                weightKg = kg,
                commissionIncome = 0,
                deliveryFee = ucret,
                feeBase = ucret,
                createdAt = now,
                items = new List<OrderItem> { new OrderItem { name = urun, qty = 1, unitPrice = 0, cat = 'N' } },
                customerName = GameData.RandomName(),
                stockCost = 0
            };
            o.SetAddress(custTile, custDoor);
            o.customerNote = not;
            o.noteTranslation = "";
            o.noContact = Random.value < 0.3f;
            o.kargo = true;
            o.isletme = true;
            o.readyAt = now + 4f;
            o.deadlineAt = now + IsletmeTeslimati.TeslimSuresi;
            o.marker = SpriteFactory.Create(Dil.F("İşletme #{0}", o.id), markerRoot, true, ortak.def.color, CityMap.ToWorld(custTile), 0.4f, 15);
            Pending.Add(o);
            ortak.ordersTotal++;
            return o;
        }

        public void CompleteDelivery(Order o, Courier c)
        {
            float now = GameClock.I.TotalMinutes;
            o.status = OrderStatus.Teslim;
            o.deliveredAt = now;

            float late = o.customerFault ? 0f : now - o.deadlineAt; // müşterinin adres hatası gecikmesi sayılmaz
            Telemetry.Add("Teslim edildi");
            // Ortalama süreler: kargo paketi sayılmaz (akşama kadar zamanı var); planlı sipariş saati geldiği andan sayılır
            float basAn = o.planli ? Mathf.Max(o.createdAt, o.holdUntil) : o.createdAt;
            if (!o.kargo)
            {
                Telemetry.DayDelivered++;
                Telemetry.DayMinutes += now - basAn;
                if (o.assignedAt >= basAn) Telemetry.DayAssignWait += o.assignedAt - basAn;   // atanma zamanı yoksa (0) sayılmaz
                if (o.assignedAt >= basAn && o.pickedAt >= o.assignedAt) Telemetry.DayPickupWait += o.pickedAt - o.assignedAt;
            }
            if (late > 0f) Telemetry.DayLate++;
            if (late > 15f) Telemetry.DayLate15++;
            if (late > 0f) Telemetry.Add("Teslim: geç");
            if (late > 15f) Telemetry.Add("Teslim: 15 dk'dan fazla geç");
            if (!o.kargo) Telemetry.Add($"Teslim süresi (dk): {Mathf.Min(120, Mathf.FloorToInt((now - basAn) / 10f) * 10):000}–{Mathf.Min(130, Mathf.FloorToInt((now - basAn) / 10f) * 10 + 10):000}");
            float rating = 5f;
            rating -= GecCezasi(late);
            rating += (c.politeness - 0.75f) * 2f;
            rating += (c.morale - 0.6f) * 0.8f; // mutlu kurye güler yüzlüdür
            if (o.shop.def.hotFood)
            {
                // Sıcak yemek: termal çantayla 30 dk, çantasız 15 dk sıcak kalır (toplu siparişte risk);
                // restoranda kurye beklerken ve soğuk havada daha çabuk soğur (SicakYemek.cs)
                bool soguk = SicakYemek.Soguk(o, c, now, out byte sebep);
                if (soguk)
                {
                    rating -= 0.8f;
                    o.deliveredCold = true;
                    o.sogukSebep = sebep;
                    Telemetry.DayCold++;
                }
                SicakYemek.Kaydet(o, c, soguk, sebep);
            }
            if (o.customerType == CustomerType.Zor) rating -= 0.7f;
            if (o.customerType == CustomerType.Aceleci && late > 0f) rating -= 1f;
            if (c.hygiene < Courier.HygieneLimit) rating -= (Courier.HygieneLimit - c.hygiene) * 3f; // kirli çanta
            if (o.dolap) rating += 0.2f;   // dolaptan istediği saatte aldı
            rating += KuryeOzellik.PuanEki(c);   // güler yüzlü / kestirmeci
            if (o.ekspres && HizmetSeviyeleri.I != null) rating += HizmetSeviyeleri.I.Teslim(o, late);   // ekspres sözü tutuldu mu (geçse ücret iade)
            if (o.planli && late <= 0f) rating += 0.1f;   // tam seçtiği saatte geldi
            if (!o.kargo) rating -= RestoranReklam.PuanCezasi;   // uygulama reklamla dolu: müşteri memnuniyeti biraz düşer
            if (o.shop.mutfak) rating += SanalMutfak.PuanEki(o.shop);   // sanal mutfak: geliştirilmiş menü
            o.rating = Mathf.Clamp(rating, 1f, 5f);
            if (o.shop.mutfak && SanalMutfak.I != null) SanalMutfak.I.Teslim(o);
            if (!o.kargo) OrderHeat.RecordDelivery(o.customerTile, now - basAn);   // harita: teslimat süresi katmanı
            if (o.catering && KurumsalSiparisler.I != null) KurumsalSiparisler.I.Teslim(o, late);
            if (o.isletme) { if (IsletmeTeslimati.I != null) IsletmeTeslimati.I.Teslim(o, late); }
            else if (o.kargo && KargoAnlasmasi.I != null) KargoAnlasmasi.I.Teslim(o, late);
            DukkanKari.Record(o);
            RestoranReklam.SatisKaydet(o);   // reklam bedeli dükkanın satışından                                          // harita: dükkan kârlılığı katmanı

            RollTip(o, c, late);
            if (RivalCompany.I != null) RivalCompany.I.OnDelivered(o, late);
            if (KayitSistemi.I != null) KayitSistemi.I.OnDelivered(c, o.rating);   // kurye puanı, yeni kurye bonusu, tavsiye primi

            EconomyManager.I.RegisterDelivery(o);
            MapFx.Delivered(o, late);   // haritada "+350 Ft" ve teslimat sesi
            Itibar.Puan(o.rating);   // itibar: son 14 günün puan ortalaması
            // Çok kötü puan canını sıkar (iyi puan artık moral eklemez). Eşik 3'ten 2,5'e indi: geç teslim cezası sertleşti, kurye moralini
            // eskisi kadar etkilesin (eskiden 20 dk'dan fazla gecikme, şimdi ~17 dk; yoksa yoğunlukta moral sarmalı başlayabilirdi).
            if (o.rating < 2.5f) c.morale = Mathf.Clamp01(c.morale - 0.01f);

            if (o.marker != null) Destroy(o.marker.gameObject);
            Active.Remove(o);
            History.Insert(0, o);
            if (History.Count > 50) History.RemoveAt(History.Count - 1);

            CampaignManager.I.OnDelivered(c);
            if (GoalManager.I != null) GoalManager.I.OnDelivered(o);
            if (DarkStore.I != null) DarkStore.I.OnDelivered(o);
            if (CourierMessages.I != null) CourierMessages.I.OnDelivered(o, c, late);
            EventManager.I.RollHygieneComplaint(o, c);
            EventManager.I.RollDeliveryIncident(o, c);
        }
    }
}
