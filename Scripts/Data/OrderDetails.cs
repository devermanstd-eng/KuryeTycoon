using System.Collections.Generic;
using System.Text;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>Siparişteki bir ürün.</summary>
    public struct OrderItem
    {
        public string name;
        public int qty;
        public int unitPrice;
        public char cat;      // menü kategorisi (M menü, A ana yemek, Y yan ürün, I içecek, K kahve, C çorba, T tatlı, E ekstra; marketlerde L sıvı, F kırılgan, N diğer)
        public int Total => qty * unitPrice;
    }

    /// <summary>
    /// Şehrin adres sistemi. Tutarlıdır: aynı bina her zaman aynı sokakta, aynı numarada, aynı kat sayısındadır.
    ///  • Dikey yollar (x = 0, 4, 8 …) "Cadde", yatay yollar (y = 0, 4, 8 …) "Sokak".
    ///  • Bina numarası, kapısının açıldığı yol boyunca konumuna göre (bir taraf tek, karşı taraf çift).
    ///  • Kat sayısı blok türüne ve merkeze uzaklığa göre: kule bloklar 6–12, eski şehir 3–6, çarşı 2–7, kampüs 2–4, bahçeli ev ve sanayi 1–2.
    ///  • 5+ katlı binalarda asansör var; 7+ katlılar iki bloklu (A, B).
    /// </summary>
    public static class Addresses
    {
        static string[] _AvenueNames_d; static int _AvenueNames_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
        static string[] AvenueNames => Dil.Kur(ref _AvenueNames_d, ref _AvenueNames_s, () => new string[] { Dil.L("Oak"), Dil.L("Maple"), Dil.L("Elm"), Dil.L("Willow"), Dil.L("Cedar"), Dil.L("Birch"), Dil.L("Pine"), Dil.L("Chestnut"), Dil.L("Ash"),
              Dil.L("Holly"), Dil.L("Laurel"), Dil.L("Hazel"), Dil.L("Linden") });
        static string[] _StreetNames_d; static int _StreetNames_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
        static string[] StreetNames => Dil.Kur(ref _StreetNames_d, ref _StreetNames_s, () => new string[] { Dil.L("Rose"), Dil.L("Lily"), Dil.L("Daisy"), Dil.L("Primrose"), Dil.L("Violet"), Dil.L("Ivy"), Dil.L("Heather"), Dil.L("Poppy"), Dil.L("Bluebell") });

        public static bool IsAvenue(Vector2Int road) =>
            CityMap.Organik ? SehirPlani.Genis(SehirPlani.YolNo(road.x, road.y))
                            : road.x % CityMap.Block == 0 && road.y % CityMap.Block != 0;

        public static string StreetOf(Vector2Int road)
        {
            if (CityMap.Organik)
            {
                // Organik şehirde her yol çizgisinin kendi adı: geniş olanlar cadde, diğerleri sokak
                int no = Mathf.Max(0, SehirPlani.YolNo(road.x, road.y));
                // Plan sürüm 2: her yolun kendi adı var (High Street, Mews, Close, Crescent …)
                string planAdi = SehirPlani.YolAdi(no);
                if (planAdi != null) return planAdi;
                return SehirPlani.Genis(no) ? AvenueNames[no % AvenueNames.Length] + Dil.L(" Avenue") : StreetNames[no % StreetNames.Length] + Dil.L(" Street");
            }
            if (IsAvenue(road)) return AvenueNames[(road.x / CityMap.Block) % AvenueNames.Length] + Dil.L(" Avenue");
            return StreetNames[(road.y / CityMap.Block) % StreetNames.Length] + Dil.L(" Street");
        }

        /// <summary>Kapı numarası: yol boyunca sıra, yolun bir tarafı tek, diğer tarafı çift.</summary>
        public static int Number(Vector2Int building, Vector2Int door)
        {
            if (IsAvenue(door)) return building.y * 2 + (building.x > door.x ? 2 : 1);
            return building.x * 2 + (building.y > door.y ? 2 : 1);
        }

        static System.Random TileRng(Vector2Int t) => new System.Random(t.x * 73856093 ^ t.y * 19349663 ^ 0x5bd1e995);

        /// <summary>
        /// Kat sayısı: blok türünün aralığında, şehir merkezine (Clock Tower Square) yakınlığa göre.
        /// Merkezde yüksek binalar, dışa doğru boy düşer (referanstaki silüet); küçük rastgele sapma da var.
        /// </summary>
        public static int Floors(Vector2Int t)
        {
            var r = TileRng(t);
            // Şehrin kalbi nehrin iki yakasındaki iç semtler: en yüksek binalar orada, dışa doğru boy düşer
            float d = Vector2.Distance(t, CityMap.Organik ? (Vector2)SehirPlani.Merkez : new Vector2(20f, 14f));
            float merkez = Mathf.Clamp01(1f - d / (CityMap.Organik ? 30f : 20f));    // 1 merkezde, 0 en dışta
            float v = Mathf.Clamp01(merkez * 0.9f + (float)r.NextDouble() * 0.35f - 0.12f);
            int Aralik(int min, int max) => min + Mathf.RoundToInt(v * (max - min));
            switch (CityMap.ZoneOf(t))
            {
                case Zone.HighRise: return Aralik(6, 12);     // 6–12 kule bloklar
                case Zone.OldTown: return Aralik(3, 6);       // 3–6 eski şehir
                case Zone.Houses: return 1 + r.Next(2);       // 1–2 bahçeli ev
                case Zone.Mall: return 2;
                case Zone.Campus: return 2 + r.Next(3);       // 2–4 yurt / fakülte
                case Zone.Warehouse: return 1 + r.Next(2);    // 1–2 depo / atölye
                default: return Aralik(2, 7);                 // 2–7 çarşı
            }
        }

        public static bool HasElevator(Vector2Int t) => Floors(t) >= 5;
        public static int Blocks(Vector2Int t) => Floors(t) >= 7 ? 2 : 1;
        public static int FlatsPerFloor(Vector2Int t) => Floors(t) >= 4 ? 4 : 2;

        public static string FloorText(int floor) => floor == 0 ? Dil.L("Zemin kat") : Dil.F("{0}. kat", floor);

        static string[] _CustomerNotes_d; static int _CustomerNotes_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
        static string[] CustomerNotes => Dil.Kur(ref _CustomerNotes_d, ref _CustomerNotes_s, () => new string[] {
            "", "", "", "", "", "",
            Dil.L("Zili çalmayın, bebek uyuyor."), Dil.L("Kapıya bırakın, lütfen."), Dil.L("Kapıda ödeme yok, kartla ödendi."),
            Dil.L("Arka girişten gelin."), Dil.L("Köpek var, korkmayın."), Dil.L("Gelince arayın, zil bozuk."),
            Dil.L("Interkomda soyadıma basın."), Dil.L("Asansör küçük, dikkat."), Dil.L("Teşekkürler, iyi çalışmalar!")
        });

        public static string RandomNote() => CustomerNotes[Random.Range(0, CustomerNotes.Length)];

        // Yabancı müşterilerin İngilizce notları (kurye uygulamasında "Çevir" ile Türkçesi görünür)
        static string[,] _ForeignNotes_d; static int _ForeignNotes_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
        static string[,] ForeignNotes => Dil.Kur(ref _ForeignNotes_d, ref _ForeignNotes_s, () => new string[,] {
            { Dil.L("The intercom is broken, please call me!"), Dil.L("Kapı zili çalışmıyor, lütfen beni arayın!") },
            { Dil.L("Please leave it at the door."), Dil.L("Lütfen kapının önüne bırakın.") },
            { Dil.L("Ring the bell twice!"), Dil.L("İki kez zile basın!") },
            { Dil.L("The lift is out of order, sorry!"), Dil.L("Asansör çalışmıyor, kusura bakmayın!") },
            { Dil.L("Second staircase in the courtyard."), Dil.L("Avludaki ikinci merdiven girişi.") },
            { Dil.L("There is a dog, but it doesn't bite."), Dil.L("Köpek var ama ısırmaz.") },
            { Dil.L("Call me when you arrive, I'll come down."), Dil.L("Gelince arayın, aşağı inerim.") },
            { Dil.L("The door code is next to the intercom."), Dil.L("Kapı kodu interkomun yanında yazıyor.") },
            { Dil.L("Thank you so much, have a good shift!"), Dil.L("Çok teşekkürler, iyi çalışmalar!") },
        });

        /// <summary>Müşteri notu: çoğu Türkçe, bazıları İngilizce (çevirisiyle).</summary>
        public static void RandomNote(out string note, out string translation)
        {
            translation = "";
            if (Random.value < 0.3f)
            {
                int i = Random.Range(0, ForeignNotes.GetLength(0));
                note = ForeignNotes[i, 0];
                translation = ForeignNotes[i, 1];
                return;
            }
            note = RandomNote();
        }

        /// <summary>Bina kapı kodu: binaya göre hep aynı. Müstakil evde ve küçük binalarda kod yok (null).</summary>
        public static string DoorCode(Vector2Int t)
        {
            if (Floors(t) <= 2) return null;
            var r = TileRng(new Vector2Int(t.x + 101, t.y + 37));
            int n = 1000 + r.Next(9000);
            switch (r.Next(4))
            {
                case 0: return $"{n}";
                case 1: return $"{n % 1000:000}#";
                case 2: return $"K{n}";
                default: return $"*{n}";
            }
        }
    }

}
