using UnityEngine;

namespace KuryeTycoon
{
    public enum VehicleKind { Bisiklet, EScooter, Motosiklet, Araba }
    public enum EquipmentKind { KisMontu, Yagmurluk, YazTisort, TermalCanta, Kask, Powerbank }
    public enum Currency { Forint, Euro }

    public class VehicleDef
    {
        public VehicleKind kind;
        public string name;
        public string letter;
        public float tilesPerMinute;   // oyun dakikasında kaç kare gider (1 kare = 0,2 km)
        public int capacity;           // normal moralde aynı anda kaç paket taşır
        public int basePay;            // kuryeye paket başı sabit ödeme (Ft)
        public int payPerKm;           // kuryeye km başı ödeme (Ft) — 175–286 arası
        public bool exposed;           // hava şartlarına açık mı (araba hariç hepsi)
        public float accidentRisk;     // günlük kaza ihtimali
        public float maxWeightKg;      // taşıyabileceği en ağır sipariş (kg)
        public int ownPrice;           // kuryenin kendi cebinden ödediği araç fiyatı (Ft)
        public float breakdownRisk;    // günlük arıza ihtimali
        public float maxKm;            // menzil: tek teslimatta dükkândan müşteriye en uzun yol (km); 0 = sınırsız

        /// <summary>Bu araç bu uzunluktaki teslimatı (kare cinsinden yol) götürebilir mi.</summary>
        public bool Ulasir(int tiles) => maxKm <= 0f || GameData.Km(tiles) <= maxKm + 0.001f;
        public string MenzilYazi => maxKm <= 0f ? Dil.L("sınırsız") : $"{maxKm:0} km";
    }

    public class ShopDef
    {
        public string name;
        public Color color;
        public float prepMinutes;
        public int basketMin, basketMax;
        public float commission;       // sözleşmedeki komisyon oranı (yemek %20–25, market %12–15)
        public float weight;           // sipariş yoğunluğu
        public int contractCost;       // sözleşme imza bedeli (0 = başlangıçta sözleşmeli)
        public int unlockLevel;        // hangi bölgede
        public bool hotFood;
        public bool isMarket;          // market (akşam iş çıkışı talebi), değilse yemek/kafe
        public float kgMin, kgMax;     // sipariş ağırlığı aralığı (sepet büyüdükçe artar)
        public bool eczane;            // eczane: siparişleri ilaç sertifikalı kurye götürür (KuryeEgitim.Ilac)
    }

    public class EquipmentDef
    {
        public EquipmentKind kind;
        public string name;
        public int price;
        public string effect;
    }

    public static class GameData
    {
        /// <summary>Haritada bir kare kaç km.</summary>
        public const float KmPerTile = 0.2f;

        static VehicleDef[] _Vehicles_d; static int _Vehicles_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
        public static VehicleDef[] Vehicles => Dil.Kur(ref _Vehicles_d, ref _Vehicles_s, () => new VehicleDef[] {
            new VehicleDef { kind = VehicleKind.Bisiklet,   name = Dil.L("Bisiklet"),   letter = "B", tilesPerMinute = 1.00f, capacity = 2, basePay = 500, payPerKm = 175, exposed = true,  accidentRisk = 0.010f, maxWeightKg = 20f, ownPrice = 60000, breakdownRisk = 0.002f, maxKm = 5f },
            new VehicleDef { kind = VehicleKind.EScooter,   name = "E-Scooter",  letter = "S", tilesPerMinute = 1.25f, capacity = 2, basePay = 550, payPerKm = 210, exposed = true,  accidentRisk = 0.015f, maxWeightKg = 20f, ownPrice = 180000, breakdownRisk = 0.005f, maxKm = 8f },
            new VehicleDef { kind = VehicleKind.Motosiklet, name = Dil.L("Motosiklet"), letter = "M", tilesPerMinute = 1.80f, capacity = 3, basePay = 600, payPerKm = 245, exposed = true,  accidentRisk = 0.020f, maxWeightKg = 20f, ownPrice = 450000, breakdownRisk = 0.008f, maxKm = 15f },
            new VehicleDef { kind = VehicleKind.Araba,      name = Dil.L("Araba"),      letter = "A", tilesPerMinute = 1.60f, capacity = 4, basePay = 650, payPerKm = 286, exposed = false, accidentRisk = 0.008f, maxWeightKg = 999f, ownPrice = 1200000, breakdownRisk = 0.007f, maxKm = 0f },
        });

        public static VehicleDef Vehicle(VehicleKind k) => Vehicles[(int)k];

        /// <summary>Bu mesafeye giden araçlar: "motosiklet ya da araba" gibi (sipariş kartı ve bildirimler için).</summary>
        public static string MenzilIcinArac(int tiles)
        {
            var adlar = new System.Collections.Generic.List<string>();
            foreach (var v in Vehicles) if (v.Ulasir(tiles)) adlar.Add(v.name.ToLowerInvariant());
            return adlar.Count == 0 ? Dil.L("hiçbir araç") : string.Join(Dil.L(" ya da "), adlar);
        }

        /// <summary>Menzil özeti: "Bisiklet 5 km · E-Scooter 8 km · Motosiklet 15 km · Araba sınırsız".</summary>
        public static string MenzilOzeti()
        {
            var parca = new System.Collections.Generic.List<string>();
            foreach (var v in Vehicles) parca.Add($"{v.name} {v.MenzilYazi}");
            return string.Join(" · ", parca);
        }

        public static readonly ShopDef[] Shops =
        {
            // Bölge 1 — Downtown
            new ShopDef { name = "Burger Queen",  color = new Color(0.95f, 0.45f, 0.15f), prepMinutes = 8,  basketMin = 2500, basketMax = 6000,  commission = 0.22f, weight = 1.2f, contractCost = 0,      unlockLevel = 1, hotFood = true, kgMin = 0.5f, kgMax = 2.5f },   // dil:yok (dükkan adı kimliktir: kayıt ve tablolar bu adla eşleşir)
            new ShopDef { name = "Kebab King",    color = new Color(0.80f, 0.20f, 0.20f), prepMinutes = 6,  basketMin = 1800, basketMax = 4500,  commission = 0.25f, weight = 1.0f, contractCost = 0,      unlockLevel = 1, hotFood = true, kgMin = 0.4f, kgMax = 2f },   // dil:yok (dükkan adı kimliktir: kayıt ve tablolar bu adla eşleşir)
            new ShopDef { name = "Starbocks",     color = new Color(0.10f, 0.55f, 0.35f), prepMinutes = 5,  basketMin = 1500, basketMax = 4000,  commission = 0.20f, weight = 0.8f, contractCost = 20000,  unlockLevel = 1, hotFood = false, kgMin = 0.3f, kgMax = 1.5f },   // dil:yok (dükkan adı kimliktir: kayıt ve tablolar bu adla eşleşir)
            new ShopDef { name = "Sparx Express", color = new Color(0.15f, 0.62f, 0.30f), prepMinutes = 10, basketMin = 3000, basketMax = 15000, commission = 0.15f, weight = 0.7f, contractCost = 30000,  unlockLevel = 1, hotFood = false, isMarket = true, kgMin = 2f, kgMax = 18f },   // dil:yok (dükkan adı kimliktir: kayıt ve tablolar bu adla eşleşir)
            new ShopDef { name = "Tescoff Express",     color = new Color(0.05f, 0.33f, 0.62f), prepMinutes = 5,  basketMin = 3000, basketMax = 12000, commission = 0.15f, weight = 0.6f, contractCost = 25000,  unlockLevel = 1, hotFood = false, isMarket = true, kgMin = 1f, kgMax = 12f },   // dil:yok (dükkan adı kimliktir: kayıt ve tablolar bu adla eşleşir)
            // Bölge 2 — East Side
            new ShopDef { name = "McDanold's",    color = new Color(0.95f, 0.80f, 0.10f), prepMinutes = 7,  basketMin = 2500, basketMax = 6500,  commission = 0.20f, weight = 1.4f, contractCost = 60000,  unlockLevel = 2, hotFood = true, kgMin = 0.5f, kgMax = 2.5f },   // dil:yok (dükkan adı kimliktir: kayıt ve tablolar bu adla eşleşir)
            new ShopDef { name = "Pizza Hat",     color = new Color(0.85f, 0.10f, 0.35f), prepMinutes = 18, basketMin = 3500, basketMax = 9000,  commission = 0.22f, weight = 1.0f, contractCost = 50000,  unlockLevel = 2, hotFood = true, kgMin = 1f, kgMax = 4f },   // dil:yok (dükkan adı kimliktir: kayıt ve tablolar bu adla eşleşir)
            new ShopDef { name = "InterSparx",    color = new Color(0.85f, 0.12f, 0.18f), prepMinutes = 20, basketMin = 8000, basketMax = 45000, commission = 0.12f, weight = 0.8f, contractCost = 70000,  unlockLevel = 2, hotFood = false, isMarket = true, kgMin = 6f, kgMax = 40f },
            // Bölge 3 — Industry & Campus
            new ShopDef { name = "KFG",           color = new Color(0.70f, 0.15f, 0.10f), prepMinutes = 10, basketMin = 3000, basketMax = 7500,  commission = 0.22f, weight = 1.1f, contractCost = 80000,  unlockLevel = 3, hotFood = true, kgMin = 0.7f, kgMax = 3f },
            new ShopDef { name = "Itsoo", color = new Color(0.93f, 0.36f, 0.45f), prepMinutes = 20, basketMin = 5000, basketMax = 15000, commission = 0.25f, weight = 0.7f, contractCost = 100000, unlockLevel = 3, hotFood = false, kgMin = 0.5f, kgMax = 2.5f },   // dil:yok (dükkan adı kimliktir: kayıt ve tablolar bu adla eşleşir)
            // Bölge 4 — West Harbour
            new ShopDef { name = "Fish & Ships",  color = new Color(0.20f, 0.55f, 0.75f), prepMinutes = 15, basketMin = 3500, basketMax = 9000,  commission = 0.22f, weight = 0.9f, contractCost = 120000, unlockLevel = 4, hotFood = true, kgMin = 0.6f, kgMax = 3f },   // dil:yok (dükkan adı kimliktir: kayıt ve tablolar bu adla eşleşir)
            new ShopDef { name = "Greggles",   color = new Color(0.05f, 0.33f, 0.62f), prepMinutes = 5,  basketMin = 1500, basketMax = 4000,  commission = 0.25f, weight = 1.2f, contractCost = 90000,  unlockLevel = 4, hotFood = true, kgMin = 0.3f, kgMax = 1.5f },   // dil:yok (dükkan adı kimliktir: kayıt ve tablolar bu adla eşleşir)
            // Bölge 5 — Green Hill
            new ShopDef { name = "Pret a Munch", color = new Color(0.55f, 0.12f, 0.22f), prepMinutes = 25, basketMin = 6000, basketMax = 20000, commission = 0.25f, weight = 0.6f, contractCost = 160000, unlockLevel = 5, hotFood = true, kgMin = 0.8f, kgMax = 4f },   // dil:yok (dükkan adı kimliktir: kayıt ve tablolar bu adla eşleşir)
            new ShopDef { name = "BioSparx",      color = new Color(0.45f, 0.70f, 0.25f), prepMinutes = 12, basketMin = 4000, basketMax = 20000, commission = 0.14f, weight = 0.6f, contractCost = 140000, unlockLevel = 5, hotFood = false, isMarket = true, kgMin = 2f, kgMax = 20f },
            // 24 saat açık yerler (gece de sipariş gelir). Listenin sonuna eklendi: eski kayıtlarda diğer dükkanların yeri değişmesin.
            new ShopDef { name = "Non-Stop Gyros",  color = new Color(0.90f, 0.35f, 0.25f), prepMinutes = 6, basketMin = 1800, basketMax = 4500,  commission = 0.24f, weight = 0.7f,  contractCost = 35000, unlockLevel = 1, hotFood = true, kgMin = 0.4f, kgMax = 2f },   // dil:yok (dükkan adı kimliktir: kayıt ve tablolar bu adla eşleşir)
            new ShopDef { name = "7-Twelve",    color = new Color(0.00f, 0.52f, 0.32f), prepMinutes = 4, basketMin = 1500, basketMax = 8000,  commission = 0.15f, weight = 0.35f, contractCost = 15000, unlockLevel = 1, hotFood = false, isMarket = true, kgMin = 0.5f, kgMax = 6f },   // dil:yok (dükkan adı kimliktir: kayıt ve tablolar bu adla eşleşir)
            new ShopDef { name = "Corner Shop",   color = new Color(0.55f, 0.45f, 0.80f), prepMinutes = 4, basketMin = 1500, basketMax = 7000,  commission = 0.15f, weight = 0.3f,  contractCost = 15000, unlockLevel = 1, hotFood = false, isMarket = true, kgMin = 0.5f, kgMax = 5f },   // dil:yok (dükkan adı kimliktir: kayıt ve tablolar bu adla eşleşir)
            new ShopDef { name = "Sainsbeary's Local",   color = new Color(0.95f, 0.52f, 0.05f), prepMinutes = 4, basketMin = 1500, basketMax = 8000,  commission = 0.15f, weight = 0.35f, contractCost = 25000, unlockLevel = 2, hotFood = false, isMarket = true, kgMin = 0.5f, kgMax = 6f },   // dil:yok (dükkan adı kimliktir: kayıt ve tablolar bu adla eşleşir)
            new ShopDef { name = "Co-Hop",        color = new Color(0.00f, 0.60f, 0.85f), prepMinutes = 4, basketMin = 1500, basketMax = 7000,  commission = 0.15f, weight = 0.3f,  contractCost = 30000, unlockLevel = 3, hotFood = false, isMarket = true, kgMin = 0.5f, kgMax = 5f },   // dil:yok (dükkan adı kimliktir: kayıt ve tablolar bu adla eşleşir)
            new ShopDef { name = "Morrisun Daily", color = new Color(0.00f, 0.40f, 0.25f), prepMinutes = 4, basketMin = 1500, basketMax = 8000,  commission = 0.15f, weight = 0.35f, contractCost = 35000, unlockLevel = 4, hotFood = false, isMarket = true, kgMin = 0.5f, kgMax = 6f },   // dil:yok (dükkan adı kimliktir: kayıt ve tablolar bu adla eşleşir)
            new ShopDef { name = "Neesa Local",        color = new Color(0.42f, 0.22f, 0.62f), prepMinutes = 4, basketMin = 1500, basketMax = 7000,  commission = 0.15f, weight = 0.3f,  contractCost = 40000, unlockLevel = 5, hotFood = false, isMarket = true, kgMin = 0.5f, kgMax = 5f },   // dil:yok (dükkan adı kimliktir: kayıt ve tablolar bu adla eşleşir)
            // Eczaneler (sona eklendi: eski haritalarda diğer dükkanların yeri değişmesin). Siparişlerini sadece ilaç sertifikalı kurye götürür.
            new ShopDef { name = "Hoots Pharmacy",     color = new Color(0.05f, 0.22f, 0.55f), prepMinutes = 8, basketMin = 2500, basketMax = 14000, commission = 0.14f, weight = 0.3f,  contractCost = 50000,  unlockLevel = 2, hotFood = false, isMarket = true, kgMin = 0.2f, kgMax = 2.5f, eczane = true },   // dil:yok (dükkan adı kimliktir: kayıt ve tablolar bu adla eşleşir)
            new ShopDef { name = "Supadrug",        color = new Color(0.90f, 0.12f, 0.45f), prepMinutes = 8, basketMin = 2500, basketMax = 14000, commission = 0.14f, weight = 0.3f,  contractCost = 80000,  unlockLevel = 3, hotFood = false, isMarket = true, kgMin = 0.2f, kgMax = 2.5f, eczane = true },   // dil:yok (dükkan adı kimliktir: kayıt ve tablolar bu adla eşleşir)
            new ShopDef { name = "Floyds Pharmacy", color = new Color(0.00f, 0.55f, 0.35f), prepMinutes = 6, basketMin = 2500, basketMax = 16000, commission = 0.13f, weight = 0.25f, contractCost = 120000, unlockLevel = 4, hotFood = false, isMarket = true, kgMin = 0.2f, kgMax = 2.5f, eczane = true },   // dil:yok (dükkan adı kimliktir: kayıt ve tablolar bu adla eşleşir)
        };

        static EquipmentDef[] _Equipment_d; static int _Equipment_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
        public static EquipmentDef[] Equipment => Dil.Kur(ref _Equipment_d, ref _Equipment_s, () => new EquipmentDef[] {
            new EquipmentDef { kind = EquipmentKind.KisMontu,    name = Dil.L("Kış Montu"),    price = 9000, effect = Dil.L("Soğukta yavaşlamaz, karda %10 yavaş (montsuz %30). Kışın hastalanmaz (montsuz günde %10) ve morali düşmez. Araba hariç.") },
            new EquipmentDef { kind = EquipmentKind.Yagmurluk,   name = Dil.L("Yağmurluk"),    price = 5000, effect = Dil.L("Yağmurda yavaşlamaz (yoksa %18), paket ıslanmaz (yoksa hasar riski 2 kat), yağmur sezonunda hastalanmaz. Araba hariç.") },
            new EquipmentDef { kind = EquipmentKind.YazTisort,   name = Dil.L("Yaz Tişörtü"),  price = 3000, effect = Dil.L("Sıcakta yavaşlamaz ve 1,5 kat hızlı yorulmaz. Yazın morali düşmez. Araba hariç.") },
            new EquipmentDef { kind = EquipmentKind.TermalCanta, name = Dil.L("Termal Çanta"), price = 7000, effect = Dil.L("Sıcak yemek 30 dk sıcak kalır (çantasız 15 dk, sonra −0,8 yıldız) — toplu siparişte önemli. Hasar riski −%40.") },
            new EquipmentDef { kind = EquipmentKind.Kask,        name = Dil.L("Kask"),         price = 8000, effect = Dil.L("Kaza riski −%60. Kazada 3 gün yerine 1 gün izin.") },
            new EquipmentDef { kind = EquipmentKind.Powerbank,   name = Dil.L("Powerbank"),    price = 4000, effect = Dil.L("Telefon kapanmaz (yoksa teslimatların %5'inde 1 saat çevrimdışı). %20 daha geç yorulur.") },
        });

        public static EquipmentDef Equip(EquipmentKind k) => Equipment[(int)k];

        /// <summary>İşe giren her kuryeye verilen giriş seviyesi şirket ekipmanı.</summary>
        public static readonly EquipmentKind[] StarterKit = { EquipmentKind.TermalCanta, EquipmentKind.YazTisort };

        /// <summary>Kurye toplam bu kadar kazanınca depozito kesilir.</summary>
        public const int DepositThreshold = 30000;
        /// <summary>Ekipman depozitosu (ayrılırken ekipmanı iade ederse geri ödenir).</summary>
        public const int DepositAmount = 20000;

        /// <summary>Her başlangıç kitinin şirkete maliyeti (Ft).</summary>
        public const int StarterKitCost = 5000;

        public static string StarterKitText
        {
            get
            {
                string s = "";
                foreach (var k in StarterKit) s += (s.Length > 0 ? " + " : "") + Equip(k).name;
                return s;
            }
        }

        static string[] _FirstNames_d; static int _FirstNames_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
        static string[] FirstNames => Dil.Kur(ref _FirstNames_d, ref _FirstNames_s, () => new string[] {
            Dil.L("James"), Dil.L("Oliver"), Dil.L("Emma"), Dil.L("Sophie"), Dil.L("Lucas"), Dil.L("Mia"), Dil.L("Noah"), Dil.L("Chloe"),
            Dil.L("Ethan"), Dil.L("Grace"), Dil.L("Liam"), Dil.L("Ella"), Dil.L("Jack"), Dil.L("Ava"), Dil.L("Leo"), Dil.L("Ruby")
        });

        static string[] _LastNames_d; static int _LastNames_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
        static string[] LastNames => Dil.Kur(ref _LastNames_d, ref _LastNames_s, () => new string[] {
            Dil.L("Smith"), Dil.L("Taylor"), Dil.L("Brown"), Dil.L("Wilson"), Dil.L("Evans"), Dil.L("Walker"), Dil.L("Wright"), Dil.L("Hughes"), Dil.L("Green"), Dil.L("Carter")
        });

        /// <summary>Rastgele isim. Kuryeler, başvurular ve destek ekibinde aynı isim iki kez çıkmaz.</summary>
        // ---------- Eski kayıt uyumu (26.11 ve 15.12: isimler değişti) ----------

        static readonly System.Collections.Generic.Dictionary<string, string> EskiDukkanlar = new System.Collections.Generic.Dictionary<string, string>
        {
            { "Szpar Express", "Sparx Express" }, { "InterSzpar", "InterSparx" }, { "BioSzpar", "BioSparx" }, { "Otogar Büfé", "Greggles" },   // dil:yok
            { "ABC Non-Stop", "7-Twelve" }, { "Sarok Kisbolt", "Corner Shop" }, { "Éjjel-Nappali", "Sainsbeary's Local" }, { "Mini ABC", "Co-Hop" },   // dil:yok
            { "Kikötő Non-Stop", "Morrisun Daily" }, { "Falu ABC", "Neesa Local" }, { "Szent István Patika", "Hoots Pharmacy" },   // dil:yok
            { "Belvárosi Patika", "Supadrug" }, { "Kikötő Ügyeletes Patika", "Floyds Pharmacy" }, { "Döner Kral", "Kebab King" },   // dil:yok
            // 15.12 (deneme dalı): sıradan adlar gerçek zincirleri çağrıştıran parodi adlara geçti (renkler de markaya göre)
            { "Market 24", "Tescoff Express" }, { "Mini Mart", "Co-Hop" }, { "Village Store", "Neesa Local" },   // dil:yok
            { "Day & Night Market", "Sainsbeary's Local" }, { "Harbour 24", "Morrisun Daily" }, { "24/7 Corner Store", "7-Twelve" },   // dil:yok
            { "Station Snack Bar", "Greggles" }, { "Villa Gourmet", "Pret a Munch" }, { "Sushi Samurai", "Itsoo" },   // dil:yok
            { "Central Pharmacy", "Hoots Pharmacy" }, { "High Street Pharmacy", "Supadrug" }, { "Harbour Night Pharmacy", "Floyds Pharmacy" },   // dil:yok
        };

        /// <summary>Eski kayıttaki dükkan adını bugünkü ada çevirir (değişmediyse aynısı).</summary>
        public static string GuncelDukkanAdi(string ad) => ad != null && EskiDukkanlar.TryGetValue(ad, out var y) ? y : ad;

        static System.Collections.Generic.Dictionary<string, string> _EskiIsimler_d; static int _EskiIsimler_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
        static System.Collections.Generic.Dictionary<string, string> EskiIsimler => Dil.Kur(ref _EskiIsimler_d, ref _EskiIsimler_s, () => new System.Collections.Generic.Dictionary<string, string>
        {
            { Dil.L("Ahmet"), Dil.L("James") }, { Dil.L("Mehmet"), Dil.L("Oliver") }, { Dil.L("Ayşe"), Dil.L("Emma") }, { Dil.L("Zeynep"), Dil.L("Sophie") }, { Dil.L("Can"), Dil.L("Lucas") }, { Dil.L("Elif"), Dil.L("Mia") },
            { Dil.L("Emre"), Dil.L("Noah") }, { Dil.L("Selin"), Dil.L("Chloe") }, { Dil.L("Bence"), Dil.L("Ethan") }, { Dil.L("Dávid"), Dil.L("Grace") }, { Dil.L("Anna"), Dil.L("Liam") }, { Dil.L("Réka"), Dil.L("Ella") },
            { Dil.L("Márk"), Dil.L("Jack") }, { Dil.L("Lili"), Dil.L("Ava") }, { Dil.L("Tamás"), Dil.L("Leo") }, { Dil.L("Eszter"), Dil.L("Ruby") },
            { Dil.L("Yılmaz"), Dil.L("Smith") }, { Dil.L("Kaya"), Dil.L("Taylor") }, { Dil.L("Demir"), Dil.L("Brown") }, { Dil.L("Şahin"), Dil.L("Wilson") }, { Dil.L("Çelik"), Dil.L("Evans") },
            { Dil.L("Nagy"), Dil.L("Walker") }, { Dil.L("Kovács"), Dil.L("Wright") }, { Dil.L("Tóth"), Dil.L("Hughes") }, { Dil.L("Szabó"), Dil.L("Green") }, { Dil.L("Horváth"), Dil.L("Carter") },
        });

        /// <summary>Eski kayıttaki kişi adının eski isimlerini bugünkü listeden karşılığıyla değiştirir ("Ahmet Yılmaz" → "James Smith").</summary>
        public static string GuncelIsim(string ad)
        {
            if (string.IsNullOrEmpty(ad)) return ad;
            var p = ad.Split(' ');
            for (int i = 0; i < p.Length; i++) if (EskiIsimler.TryGetValue(p[i], out var y)) p[i] = y;
            return string.Join(" ", p);
        }

        public static string RandomName()
        {
            string n = "";
            for (int tries = 0; tries < 60; tries++)
            {
                n = FirstNames[Random.Range(0, FirstNames.Length)] + " " + LastNames[Random.Range(0, LastNames.Length)];
                if (!NameTaken(n)) return n;
            }
            // Bütün kombinasyonlar doluysa baş harfle ayır
            for (char ch = 'A'; ch <= 'Z'; ch++)
                if (!NameTaken(n + " " + ch + ".")) return n + " " + ch + ".";
            return n;
        }

        static bool NameTaken(string n)
        {
            var cm = CourierManager.I;
            if (cm != null)
            {
                foreach (var c in cm.Couriers) if (c.courierName == n) return true;
                foreach (var a in cm.Applications) if (a.name == n) return true;
                if (KayitSistemi.I != null) foreach (var k in KayitSistemi.I.Adaylar) if (k.aday != null && k.aday.name == n) return true;
            }
            var sm = SupportManager.I;
            if (sm != null)
            {
                foreach (var a in sm.Agents) if (a.name == n) return true;
                foreach (var a in sm.Candidates) if (a.name == n) return true;
            }
            return false;
        }

        static string[] _ApplicationNotes_d; static int _ApplicationNotes_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
        static string[] ApplicationNotes => Dil.Kur(ref _ApplicationNotes_d, ref _ApplicationNotes_s, () => new string[] {
            Dil.L("Öğrenciyim, akşamları ve hafta sonları çalışabilirim."),
            Dil.L("Daha önce başka bir kurye şirketinde çalıştım."),
            Dil.L("Şehri avucumun içi gibi bilirim."),
            Dil.L("İlk kuryelik deneyimim olacak ama çok hevesliyim."),
            Dil.L("Yağmurda karda fark etmez, her gün çalışırım."),
            Dil.L("Ek gelir için yarı zamanlı çalışmak istiyorum.")
        });

        public static string RandomNote() => ApplicationNotes[Random.Range(0, ApplicationNotes.Length)];

        /// <summary>
        /// Başvuru sözü adayın mesleğine ve tecrübesine uysun ("Öğrenciyim" diyen tam zamanlı çıkmasın,
        /// "ilk deneyimim" diyen tecrübeli çıkmasın). Yarı yarıya mesleğe özel söz, yoksa genel söz.
        /// </summary>
        public static string ApplicationNote(Occupation o, int level)
        {
            if (Random.value < 0.6f)
                switch (o)
                {
                    case Occupation.Ogrenci: return Dil.L("Öğrenciyim, ders saatlerim dışında ve hafta sonları çalışabilirim.");
                    case Occupation.OfisCalisani: return Dil.L("Gündüz ofisteyim, akşamları ek gelir için kuryelik yapmak istiyorum.");
                    case Occupation.HaftaSonu: return Dil.L("Hafta içi başka işim var, hafta sonları tamamen müsaitim.");
                    case Occupation.Vardiyali: return Dil.L("Fabrikada vardiyalı çalışıyorum, vardiyam dışındaki saatlerde gelebilirim.");
                    case Occupation.Emekli: return Dil.L("Emekliyim, sabahları ve öğlene kadar çalışmak istiyorum.");
                    case Occupation.Ebeveyn: return Dil.L("Çocuklar okuldayken, öğlene kadar çalışabilirim.");
                    case Occupation.GeceKuryesi: return Dil.L("Gece çalışmayı seviyorum, akşamdan sabaha kadar müsaitim.");
                    default: return Dil.L("Yağmurda karda fark etmez, her gün çalışırım.");
                }
            var genel = new System.Collections.Generic.List<string> { Dil.L("Şehri avucumun içi gibi bilirim.") };
            if (level <= 1) genel.Add(Dil.L("İlk kuryelik deneyimim olacak ama çok hevesliyim."));
            else genel.Add(Dil.L("Daha önce başka bir kurye şirketinde çalıştım."));
            if (o != Occupation.TamZamanli && o != Occupation.GeceKuryesi) genel.Add(Dil.L("Ek gelir için yarı zamanlı çalışmak istiyorum."));
            return genel[Random.Range(0, genel.Count)];
        }

        public static float Km(int tiles) => tiles * KmPerTile;

        /// <summary>Bu ağırlık ve üstü "ağır sipariş": sadece arabalı kuryeler alır.</summary>
        public const float HeavyKg = 20f;

        /// <summary>12.5 → "12,5 kg"</summary>
        public static string KgText(float kg) =>
            kg.ToString("0.0", System.Globalization.CultureInfo.InvariantCulture).Replace('.', ',') + " kg";

        public static string CarryText(VehicleDef v) =>
            v.maxWeightKg >= 900f ? Dil.L("ağır siparişler dahil her ağırlık") : Dil.F("{0:0} kg'a kadar", v.maxWeightKg);

        /// <summary>15 kare → "3,0 km"</summary>
        public static string KmText(int tiles) =>
            Km(tiles).ToString("0.0", System.Globalization.CultureInfo.InvariantCulture).Replace('.', ',') + " km";

        // ---------- Para birimi ----------
        // Oyun içeride HER ZAMAN Forint ile hesaplar; para birimi sadece ekranda gösterimi değiştirir,
        // yani oyun dengesi iki seçenekte de aynıdır. Seçim Ayarlar sekmesinden yapılır ve PlayerPrefs'te saklanır.

        /// <summary>Euro gösteriminde kullanılan sabit kur.</summary>
        public const float FtPerEuro = 400f;
        public static Currency DisplayCurrency = Currency.Euro;
        const string CurrencyPrefKey = "KuryeTycoon.ParaBirimi";

        /// <summary>Kayıtlı para birimi tercihini yükler (oyun açılırken GameBootstrap çağırır).</summary>
        /// Oyun artık sadece euro gösterir (iç birimin adı ekranda görünmez); eski "Ft" tercihi yok sayılır.
        public static void LoadCurrency() => DisplayCurrency = Currency.Euro;

        public static void SetCurrency(Currency c)
        {
            DisplayCurrency = c;
            PlayerPrefs.SetInt(CurrencyPrefKey, c == Currency.Euro ? 1 : 0);
            PlayerPrefs.Save();
        }

        /// <summary>
        /// Forint tutarını seçili para biriminde yazar. Adı tarihsel olarak Ft kaldı.
        /// Forint: 5000 → "5 000 Ft". Euro: 500 → "1,25 €", 80000 → "200 €", 1000000 → "2 500 €".
        /// </summary>
        public static string Ft(long v)
        {
            var inv = System.Globalization.CultureInfo.InvariantCulture;
            if (DisplayCurrency == Currency.Euro)
            {
                double eur = System.Math.Round(v / (double)FtPerEuro, 2);
                // Kuruşu olmayan ya da 1 000 €'yu geçen tutarlarda ondalık gösterme
                bool whole = System.Math.Abs(eur) >= 1000 || System.Math.Abs(eur - System.Math.Round(eur)) < 0.005;
                // u165: öbür dillerde o dilin sayı biçimi ve € yeri (English "€1,575", Deutsch "1.575 €", Français "1 575 €"; Dil.Para)
                if (!Dil.Turkce) return Dil.Para(eur, whole);
                return eur.ToString(whole ? "#,0" : "#,0.00", inv).Replace(',', ' ').Replace('.', ',') + " €";
            }
            return v.ToString("#,0", inv).Replace(',', ' ') + " Ft";
        }

        public static int Round10(float v) => Mathf.RoundToInt(v / 10f) * 10;
        public static int CeilTo10(float v) => Mathf.CeilToInt(v / 10f) * 10;
    }
}
