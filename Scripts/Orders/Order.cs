using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    public enum CustomerType { Normal, Aceleci, Comert, Zor }
    public enum OrderStatus { Bekliyor, Atandi, Alindi, Teslim, Iptal }
    public enum AddressIssue { Yok, YanlisAdres, EvdeYok }

    /// <summary>Haritadaki bir dükkan ve onunla yapılan sözleşme.</summary>
    public class Shop
    {
        public ShopDef def;
        public Vector2Int tile;
        public Vector2Int door;
        public bool contracted;
        public float commissionBonus;      // olaylarla kazanılan ek komisyon
        public float prepMultiplier = 1f;  // "dükkan geç hazırlıyor" olayı
        public int ordersTotal;
        public int seviye;                 // ortaklık seviyesi (DukkanSeviyesi): sipariş çarpanı, sınırsız
        public SpriteRenderer sr;

        // ---------- Sözleşme ilişkisi ----------
        public float satisfaction = 65f;   // 0–100: geç/soğuk teslimat, iptal ve şikayetler düşürür
        public int contractStartDay;       // sözleşmenin başladığı gün (GameClock.Day)
        public int contractEndDay;         // yenileme günü (6 ayda bir)
        public bool exclusive;             // sadece seninle çalışıyor (rakip yok, daha çok sipariş, daha düşük oran)
        public float sadakat;              // 0–100 dükkan sadakati (DukkanSadakati): zamanla artar, rakibe karşı tutar
        public int rivalMask;              // bu dükkanla çalışan rakip platformlar (bit i = RivalCompany.Rakipler[i])
        /// <summary>En az bir rakip platformla da çalışıyor (siparişler paylaşılır). true atanırsa ve rakip yoksa ilk rakip (TurboDrop) eklenir.</summary>
        public bool rivalContracted
        {
            get => rivalMask != 0;
            set { if (!value) rivalMask = 0; else if (rivalMask == 0) rivalMask = 1; }
        }
        public int monthOrders;            // bu ay teslim edilen sipariş
        public int lastMonthOrders;
        public int negotiateCooldownUntil; // bu güne kadar yeniden pazarlık yapılamaz
        public int resignBlockedUntil;     // ayrıldıktan sonra yeniden sözleşme için bekleme
        public bool lowSatisfactionWarned;
        public float todayLoss;            // (eski) günlük kayıp sınırı
        // Son günlerin hizmet karnesi (her gün %20 unutulur: ~5 günlük hafıza). Memnuniyet buna göre yavaşça değişir.
        public float perfOk, perfLate, perfCold, perfCancel, perfIncident;
        // u171: sıcak yemek karnesi (aynı hafıza): sıcak teslim sayısı ve soğuk gidenlerin sebebi (SicakYemek.Kaydet)
        public float sicakSay, sogukYol, sogukTezgah, sogukHava;
        // Dükkânın batması (DukkanSagligi.cs)
        public float kasa = 70f;           // 0–100 dükkânın mali durumu: 35 altı zorlanıyor, 18 altı batmak üzere, 8 altı kapanabilir
        public float gunlukOrt = -1f;      // senin üzerinden günlük sipariş ortalaması (son günler)
        public int kasaSonAy = -1;         // dünkü ay sayacı (günlük farkı bulmak için; kayda girmez)
        public bool batmaUyarildi;
        public int kapanisGunu = -1;       // battığı gün (-1: açık); KapaliGun sonra yerine yeni işletme açılır
        public int destekBitis = -1;       // komisyon indirimi desteğinin bittiği gün
        public float destekKomisyon;       // destek süresince indirilen komisyon (bitince geri eklenir)
        public bool own;                   // kendi marketin (dark store): komisyon yok, satışın tamamı senin, stok senin
        public bool kargo;                 // kargo deposu (KargoAnlasmasi): siparişleri kargo şirketi verir, sepet yok
        public bool isletme;               // işletme teslimatı ortağı (IsletmeTeslimati); kargo da işaretli (sepetsiz, komisyonsuz)
        public bool mutfak;                // sanal mutfak markası (SanalMutfak): kendi dükkanın, stok yok, malzeme teslimde gider
        // Öncelikli hazırlık anlaşması (Mutfak): dükkan senin siparişlerini sıraya sokmadan hazırlar, karşılığında komisyonundan pay alır
        public bool oncelikli;
        public bool sponsorlu;             // bu gece uygulamada reklamı var (RestoranReklam; kayda girmez, her gece yeniden dağıtılır)
        public int oncelikDegisimGunu = -999;

        public string Name => def.name;
        public float Commission => own ? 1f : Mathf.Max(0.05f, def.commission + commissionBonus - (oncelikli ? Mutfak.OncelikKomisyon : 0f));
    }

    public class Order
    {
        static int nextId = 1;

        /// <summary>Sipariş numarası 0–999 arası döner (999'dan sonra 0'dan devam eder).</summary>
        static int NextId()
        {
            int v = nextId;
            nextId = (nextId + 1) % 1000;
            return v;
        }

        public int id = NextId();
        public Vector2Int markerKare = new Vector2Int(int.MinValue, 0);   // u171: işaretçi yüksekliği son hesaplandığı kare
        public int markerSurum = -1;
        public float markerZ = float.NaN;
        public Shop shop;
        public Vector2Int customerTile;
        public Vector2Int customerDoor;
        public CustomerType customerType;
        public OrderStatus status = OrderStatus.Bekliyor;

        public int basket;            // müşterinin sepet tutarı (dükkana gider)
        public int distance;          // kare cinsinden yol uzunluğu (1 kare = 0,2 km)
        public float weightKg;        // sipariş ağırlığı
        public int commissionIncome;  // sepet × komisyon oranı (bize kalır)
        public int deliveryFee;       // müşteriden alınan teslimat ücreti (bize kalır)
        public int feeBase, feeKm, feeExtra, feeWeather; // teslimat ücretinin dökümü
        public int courierPay;        // atama anında sabitlenen kurye ödemesi
        public int boostPay;          // boost saatindeki ek ödeme (şirketin kârından)
        public int tip;               // bahşiş (kuryeye gider)
        public float rating;

        public float createdAt, readyAt, deadlineAt, deliveredAt;
        public Courier courier;
        public SpriteRenderer marker;

        /// <summary>Bu siparişi reddeden kuryeler (tekrar teklif edilmez).</summary>
        public readonly HashSet<Courier> rejectedBy = new HashSet<Courier>();
        /// <summary>Destek müşteriyi arayıp ek süre aldı mı.</summary>
        public bool supportCalled;

        /// <summary>Adres sorunu: yanlış işaretlenmiş adres ya da müşteri evde yok.</summary>
        public AddressIssue addressIssue;
        public bool issueResolved;
        public bool customerFault;     // gecikme müşterinin hatası: puan düşmez
        public bool keptByCourier;     // müşteriye ulaşılamadı, sipariş kuryede kaldı
        public bool sahte;             // şaka siparişi: adreste kimse yok (Dolandiricilik.cs)
        public int priceDeclines;      // fiyatı beğenmeyip reddeden kurye sayısı
        public bool shopQueue;         // dükkanda sıra vardı
        public bool secondRound;       // uzun bekledi, reddedenlere tekrar (daha esnek) sorulur
        public bool batched;           // başka siparişlerle aynı turda götürüldü (toplu)
        public float pickedAt;         // dükkandan alındığı an (sıcak yemek soğuma süresi)
        public bool deliveredCold;     // sıcak yemek soğuk gitti
        public byte sogukSebep;        // SicakYemek: 1 yol uzun, 2 restoranda bekledi, 3 hava

        /// <summary>Nakit ödeme: müşteri kuryeye nakit öder, kurye parayı şirkete borçlanır.</summary>
        public bool cashPay;
        public int cashGiven;          // müşterinin vereceği banknot (ör. 20 000)
        public int CashAmount => basket + deliveryFee;
        public int CashChange => System.Math.Max(0, cashGiven - CashAmount);

        // ---------- Sipariş içeriği ve adres ----------
        public List<OrderItem> items = new List<OrderItem>();
        public string customerName = "";
        public string customerNote = "";
        public string street = "";
        public int number;           // kapı numarası
        public int floor;            // 0 = zemin kat
        public int floors;           // binanın kat sayısı
        public char block = 'A';
        public int blocks = 1;
        public int flat;             // daire no
        public bool elevator;
        public bool elevatorBroken;

        // ---------- Kurye uygulamasındaki teslimat bilgileri (Wolt gibi) ----------
        public string doorCode;        // bina kapı kodu (müstakil evde yok: null)
        public bool codeMissing;       // binada kod var ama müşteri yazmamış: kurye kapıda arar (+1,5 dk)
        public string intercom = "";   // zil / interkom
        public bool noContact;         // temassız teslimat: kapıya bırakılır (müşteri evde olmasa da teslim edilir)
        public bool dolap;             // paket dolabına teslim (Paket dolapları geliştirmesi): kat, kod, evde yok derdi yok
        public bool robot;             // teslimat robotu götürdü (RobotFilo)
        public bool eczane;            // eczane siparişi: ilaç sertifikalı kurye götürür, kapıda kimlik/PIN (KuryeEgitim.Ilac)
        public int ozelTur = -1;       // özel sipariş türü (OzelSiparisler; -1 yok)
        public int ozelEk;             // özel siparişin ek ücreti (teslimat ücretinin içinde; geç kalınca iade)
        public bool catering;          // kurumsal / catering siparişi: zamanı önceden belli, büyük (KurumsalSiparisler)
        public bool ekspres;           // ekspres teslimat: 30 dk sözü ve ek ücret; geç kalırsa ücret iade edilir (HizmetSeviyeleri)
        public int ekspresUcret;
        public bool planli;            // planlı teslimat: müşteri daha sonraki bir saat aralığını seçti (HizmetSeviyeleri)
        public float holdUntil = -1f;  // bu ana kadar kuryeye atanmaz (planlı teslimat)
        public bool kargo;             // kargo paketi (KargoAnlasmasi): gün içinde, akşama kadar teslim
        public bool isletme;           // işletme teslimatı (IsletmeTeslimati): kargo gibi atanır ama 1,5 saat içinde, süresi daralınca öne alınır
        public bool abone;             // abone siparişi (Abonelik): teslimat ücreti müşteriden alınmadı
        public int aboneUcreti;        // üyenin ödemediği teslimat ücreti (şirket karşıladı; atama kârı hesabında sayılır)
        public string noteTranslation = ""; // not yabancı dildeyse Türkçesi ("Çevir")
        public bool markedLate;        // kurye "gecikme bildir"e bastı: müşteriye haber verildi, söz verilen süre +10 dk
        public bool shopPinged;        // destek dükkanı hızlandırması için aradı
        public float assignedAt = -1f; // kuryeye atandığı an (hata ayıklama: atama bekleme süresi)
        // Gerçekçi iptaller: sipariş oluşurken bazılarına dükkan/müşteri iptali planlanır (0 yok, 1 dükkan, 2 müşteri vazgeçti)
        public int cancelPlan;
        public float cancelAt;
        public string cancelReason = "";

        public string ShortCustomerName
        {
            get
            {
                // "Ruby Walker" → "W. Ruby" (uygulamada soyadının baş harfi + ad)
                var parts = customerName.Split(' ');
                if (parts.Length < 2 || parts[1].Length == 0) return customerName;
                return $"{parts[1][0]}. {parts[0]}";
            }
        }

        public string ItemsText => Menus.Text(items);
        public int ItemCount { get { int n = 0; foreach (var i in items) n += i.qty; return n; } }

        public string AddressText => dolap ? Dil.F("Paket dolabı · {0} No: {1} önü", street, number) :
            Dil.F("{0} No: {1}", street, number) + (blocks > 1 ? Dil.F(", {0} Blok", block) : "") + $", {Addresses.FloorText(floor)}" +
            (flat > 0 ? Dil.F(", Daire {0}", flat) : "");

        public string BuildingText => dolap ? Dil.L("Paket dolabı · kurye pakedi dolaba bırakır, müşteri kodla alır") :
            Dil.F("{0} katlı bina · ", floors) + (floor == 0 ? Dil.L("zemin kat, kapıda teslim") :
            elevator ? (elevatorBroken ? Dil.L("asansör ARIZALI, merdivenle") : Dil.L("asansörlü")) : Dil.L("asansör yok, merdivenle"));

        /// <summary>Adresi binanın kalıcı bilgilerinden kurar (aynı bina her zaman aynı sokak, numara ve kat sayısı).</summary>
        public void SetAddress(Vector2Int tile, Vector2Int door)
        {
            street = Addresses.StreetOf(door);
            number = Addresses.Number(tile, door);
            floors = Addresses.Floors(tile);
            blocks = Addresses.Blocks(tile);
            elevator = Addresses.HasElevator(tile);
            // Zemin kat da olabilir; çok katlı binada yukarı katlar daha olası değil, eşit dağılım
            floor = Random.Range(0, floors);
            block = (char)('A' + Random.Range(0, blocks));
            int perFloor = Addresses.FlatsPerFloor(tile);
            flat = floors > 1 ? floor * perFloor + Random.Range(1, perFloor + 1) : 0;
            elevatorBroken = elevator && Random.value < 0.08f;
            doorCode = Addresses.DoorCode(tile);
            codeMissing = doorCode != null && Random.value < 0.12f;
            intercom = flat > 0 ? flat.ToString() : Dil.L("Kapı zili");
        }

        /// <summary>
        /// Kapıda / katta geçen süre (oyun dakikası): bina girişi, kat çıkışı (asansör ya da merdiven), teslim ve iniş.
        /// Merdiven kat başına ~0,9 dk (çıkış + iniş), dayanıklılık ve ağır paket etkiler; asansör beklemesi 1–2 dk.
        /// </summary>
        public float DoorMinutes(float stamina, bool estimate = false)
        {
            float t = 1f;                                   // kapıda teslim, zil, para üstü
            if (cashPay) t += 0.5f;
            if (codeMissing) t += 1.5f;                     // kapı kodu yazılmamış: müşteriyi arar
            if (noContact) t -= 0.4f;                       // kapıya bırakıp çıkar, müşteriyi beklemez
            if (blocks > 1) t += 0.5f;                      // doğru bloğu bulma
            if (floor == 0) return t;
            if (elevator && !elevatorBroken)
                return t + (estimate ? 1.5f : Random.Range(1f, 2f)) + floor * 0.25f;
            float perFloor = 0.9f / Mathf.Clamp(stamina, 0.6f, 1.3f);
            if (weightKg > 10f) perFloor *= 1.3f;
            return t + floor * perFloor;
        }

        public bool UsesStairs => floor > 0 && (!elevator || elevatorBroken);

        public int CompanyIncome => commissionIncome + deliveryFee;
        /// <summary>Kendi marketinde satılan malın alış maliyeti (stoktan düşer; kârdan çıkarılır).</summary>
        public int stockCost;
        public int Profit => CompanyIncome - courierPay - boostPay - stockCost;
        public float DistanceKm => GameData.Km(distance);
        /// <summary>20 kg ve üstü: sadece arabalı kuryeler alabilir.</summary>
        public bool IsHeavy => weightKg >= GameData.HeavyKg;

        public string CustomerTypeName
        {
            get
            {
                switch (customerType)
                {
                    case CustomerType.Aceleci: return Dil.L("Aceleci müşteri");
                    case CustomerType.Comert: return Dil.L("Cömert müşteri");
                    case CustomerType.Zor: return Dil.L("Zor müşteri");
                    default: return Dil.L("Normal müşteri");
                }
            }
        }
    }
}
