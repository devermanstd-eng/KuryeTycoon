using System;
using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    [Serializable]
    public class SanalMutfakSave
    {
        public bool acik;
        public int x = -1, y = -1, acilisGunu;
        public List<bool> markaAcik = new List<bool>();
        public List<int> menu = new List<int>();
        public List<float> populerlik = new List<float>();
        public List<int> siparis = new List<int>();
        public long toplamSatis, toplamMalzeme, toplamGider;
        public int toplamSiparis;
    }

    /// <summary>
    /// Sanal mutfak (dark kitchen, Wolt'un ve Deliveroo Editions'ın kendi mutfakları gibi): sadece uygulamada satılan kendi yemek
    /// markaların, tek bir mutfakta pişer. Dark store'un yemek versiyonu.
    ///  • Kurulum 1 600 000 Ft (East Side açıkken, şirketin 10. gününden sonra); ilk marka (Courier Burger) dahil.
    ///    Diğer markalar 500 000 Ft: Bowl &amp; Co (sağlıklı kase), Nonna Pizza, Sweet Box.
    ///  • Komisyon yok: sepetin tamamı senin. Malzeme + ambalaj sepetin %38'i (teslimde gider). Kira + enerji günde 12 000 Ft,
    ///    marka başı aşçı günde 20 000 Ft.
    ///  • Menü geliştirme (2. seviye 300 000, 3. seviye 900 000 Ft): talep ×1,2 / ×1,4, müşteri puanı +0,1 / +0,2.
    ///  • Popülerlik (0,3–1,2): yeni marka 0,6 ile başlar; her gün ağızdan ağıza biraz artar (1,0'a kadar), iyi puan (4,3 üstü)
    ///    yükseltir, kötü puan düşürür. Talep = 0,25 × menü × popülerlik (rakiple paylaşılmaz; ortalama restoran ~1,0 × payın).
    ///    (24.11 120 günlük testi: 0,55 / %32 / 16 000 Ft ile mutfak bütün teslimatın %27'sini alıyordu.)
    ///  • Açık 10:00–23:00 (hafta sonu 24:00). Haritada mutfağın kartında bütün markalar görünür.
    /// </summary>
    public class SanalMutfak : MonoBehaviour
    {
        public static SanalMutfak I { get; private set; }

        public const long KurulumBedeli = 1600000, MarkaBedeli = 500000;
        public static readonly long[] MenuBedeli = { 0, 0, 300000, 900000 };   // seviye 2 ve 3'e çıkmak
        public const long GunlukKira = 12000, AsciGunluk = 20000;
        public const float GidaOrani = 0.38f;     // malzeme + ambalaj
        public const float TemelTalep = 0.25f, EnFazlaPopulerlik = 1.2f;
        public const int GerekliBolge = 2, EnErkenGun = 10;
        static readonly float[] MenuTalep = { 0f, 1f, 1.2f, 1.4f };

        public class MarkaTanim
        {
            public string ad, tur;
            public Color renk;
            public bool sicak;
            public int sepetMin, sepetMax;
            public string[] satirlar;      // kendi menüsü (yoksa kaynak dükkandan)
            public string kaynak; public float fiyat = 1f;
        }

        static MarkaTanim[] _Markalar_d; static int _Markalar_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
        public static MarkaTanim[] Markalar => Dil.Kur(ref _Markalar_d, ref _Markalar_s, () => new MarkaTanim[] {
            new MarkaTanim { ad = Dil.L("Courier Burger"), tur = "burger", renk = new Color(0.95f, 0.55f, 0.2f), sicak = true, sepetMin = 3000, sepetMax = 7500, kaynak = Dil.L("Burger Queen"), fiyat = 0.97f },
            new MarkaTanim { ad = Dil.L("Bowl & Co"), tur = Dil.L("sağlıklı kase"), renk = new Color(0.45f, 0.75f, 0.35f), sicak = true, sepetMin = 3200, sepetMax = 7000, satirlar = new[]
            {
                Dil.L("Tavuklu kinoa kase|3290|A"), Dil.L("Somon poke kase|3990|A"), Dil.L("Falafel humus kase|2990|A"), Dil.L("Teriyaki tofu kase|3190|A"), Dil.L("Biftekli pirinç kase|3790|A"),
                Dil.L("Akdeniz salata kase|2790|A"), Dil.L("Ton balıklı poke|3890|A"), Dil.L("Vegan buddha kase|3090|A"),
                Dil.L("Edamame|990|Y"), Dil.L("Humus ve pide|1190|Y"), Dil.L("Tatlı patates kızartması|1090|Y"), Dil.L("Miso çorba|890|Y"),
                Dil.L("Limonata (ev yapımı)|790|I"), Dil.L("Yeşil smoothie|1290|I"), Dil.L("Kombucha|990|I"), Dil.L("Maden suyu|490|I"),
                Dil.L("Chia puding|990|T"), Dil.L("Meyve kasesi|1190|T")
            }},
            new MarkaTanim { ad = Dil.L("Nonna Pizza"), tur = "pizza", renk = new Color(0.85f, 0.25f, 0.25f), sicak = true, sepetMin = 3500, sepetMax = 9000, kaynak = Dil.L("Pizza Hat"), fiyat = 0.95f },
            new MarkaTanim { ad = Dil.L("Sweet Box"), tur = Dil.L("tatlı ve kahve"), renk = new Color(0.9f, 0.55f, 0.75f), sicak = false, sepetMin = 2200, sepetMax = 5500, satirlar = new[]
            {
                Dil.L("Latte|890|K"), Dil.L("Cappuccino|850|K"), Dil.L("Flat white|990|K"), Dil.L("Buzlu karamel latte|1190|K"), Dil.L("Sıcak çikolata|990|K"), Dil.L("Ev yapımı limonata|790|K"),
                Dil.L("Baca keki (tarçınlı)|1290|T"), Dil.L("Karamelli pasta dilimi|1390|T"), Dil.L("Kat kat pandispanya|1490|T"), Dil.L("San Sebastian cheesecake|1590|T"),
                Dil.L("Tiramisu|1390|T"), Dil.L("Brownie|890|T"), Dil.L("Lotus cheesecake|1490|T"), Dil.L("Baklava (4 dilim)|1690|T"),
                Dil.L("Kurabiye (3)|690|Y"), Dil.L("Kruvasan|590|Y"), Dil.L("Çikolatalı muffin|690|Y"), Dil.L("Makaron (6)|1490|Y")
            }},
        });

        public class MarkaDurum
        {
            public int no;
            public Shop shop;
            public int menu = 1;
            public float populerlik = 0.6f;
            public int siparis, bugunSiparis;
            public long bugunSatis;
            public MarkaTanim T => Markalar[no];
        }

        public readonly List<MarkaDurum> Acik = new List<MarkaDurum>();
        public bool IsOpen => Acik.Count > 0;
        Vector2Int? yer;
        public int acilisGunu;
        public long bugunSatis, bugunMalzeme, dunSatis, dunMalzeme, dunGider;
        public int bugunSiparis, dunSiparis;
        public long toplamSatis, toplamMalzeme, toplamGider;
        public int toplamSiparis;
        // kayıttan gelen ve henüz kurulmamış markalar
        SanalMutfakSave bekleyen;

        void Awake() { I = this; }

        public void Init()
        {
            Acik.Clear();
            yer = null; bekleyen = null;
            bugunSatis = bugunMalzeme = dunSatis = dunMalzeme = dunGider = 0;
            bugunSiparis = dunSiparis = 0;
            toplamSatis = toplamMalzeme = toplamGider = 0; toplamSiparis = 0;
            GameClock.I.OnNewDay -= YeniGun;
            GameClock.I.OnNewDay += YeniGun;
        }

        // ------------------------------------------------------------------ kurallar

        public long GunlukGider => IsOpen ? GunlukKira + AsciGunluk * Acik.Count : 0;

        public string KilitNedeni
        {
            get
            {
                if (CityMap.I == null || GameClock.I == null) return "";
                if (CityMap.I.UnlockLevel < GerekliBolge) return Dil.F("önce \"{0}\" bölgesini aç", CityMap.DistrictNames[GerekliBolge]);
                if (GameClock.I.CompanyDay < EnErkenGun) return Dil.F("şirketin {0}. gününden sonra", EnErkenGun);
                return "";
            }
        }

        public MarkaDurum MarkaOf(Shop s)
        {
            foreach (var m in Acik) if (m.shop == s) return m;
            return null;
        }

        /// <summary>Teslimde müşteri puanına eklenen (geliştirilmiş menü).</summary>
        public static float PuanEki(Shop s)
        {
            var m = I != null ? I.MarkaOf(s) : null;
            return m != null ? 0.1f * (m.menu - 1) : 0f;
        }

        public int SiradakiMarka => Acik.Count < Markalar.Length ? Acik.Count : -1;

        // ------------------------------------------------------------------ eylemler

        public bool Kur()
        {
            if (IsOpen || KilitNedeni.Length > 0) return false;
            if (!EconomyManager.I.TrySpendYatirim(KurulumBedeli, Dil.L("Sanal mutfak kurulumu (mutfak, ekipman, ilk marka)"), ExpenseCategory.Gelistirme)) return false;
            acilisGunu = GameClock.I.Day;
            if (!MarkaKur(0, null, 1, 0.6f, 0)) return false;
            Telemetry.Add("Sanal mutfak: kuruldu");
            EventManager.I.Notify(Dil.F("Sanal mutfak açıldı ({0}): ilk markan {1} uygulamada. ", CityMap.DistrictOf(Acik[0].shop.tile), Markalar[0].ad) +
                                  Dil.L("Komisyon yok, malzeme sepetin %32'si; yeni marka ve menü geliştirme İşletme > Kendi işlerin'de."));
            return true;
        }

        public bool MarkaAc()
        {
            int no = SiradakiMarka;
            if (!IsOpen || no < 0) return false;
            if (!EconomyManager.I.TrySpendYatirim(MarkaBedeli, Dil.F("Sanal mutfak: yeni marka ({0})", Markalar[no].ad), ExpenseCategory.Gelistirme)) return false;
            if (!MarkaKur(no, Acik[0].shop.tile, 1, 0.6f, 0)) return false;
            Telemetry.Add("Sanal mutfak: yeni marka");
            EventManager.I.Notify(Dil.F("Yeni sanal marka: {0} ({1}). Aynı mutfakta pişer; günde {2} aşçı gideri eklendi.", Markalar[no].ad, Markalar[no].tur, GameData.Ft(AsciGunluk)));
            return true;
        }

        public long MenuBedel(MarkaDurum m) => m.menu >= 3 ? 0 : MenuBedeli[m.menu + 1];

        public bool MenuGelistir(MarkaDurum m)
        {
            if (m == null || m.menu >= 3) return false;
            if (!EconomyManager.I.TrySpendYatirim(MenuBedel(m), Dil.F("Sanal mutfak: {0} menü geliştirme", m.T.ad), ExpenseCategory.Gelistirme)) return false;
            m.menu++;
            AgirlikGuncelle(m);
            Telemetry.Add("Sanal mutfak: menü geliştirildi");
            EventManager.I.Notify(Dil.F("{0} menüsü {1}. seviyede: talep ×{2:0.00}, müşteri puanı +{3:0.0}.", m.T.ad, m.menu, MenuTalep[m.menu], 0.1f * (m.menu - 1)));
            return true;
        }

        bool MarkaKur(int no, Vector2Int? konum, int menu, float pop, int siparis)
        {
            var t = Markalar[no];
            if (t.satirlar != null) Menus.RegisterRows(t.ad, t.satirlar, t.fiyat);
            else Menus.Register(t.ad, t.kaynak, t.fiyat);
            ShopHours.Register(t.ad, 10f, 23f, 10f, 24f);
            var def = new ShopDef
            {
                name = t.ad, color = t.renk, prepMinutes = 12, basketMin = t.sepetMin, basketMax = t.sepetMax,
                commission = 0f, weight = 0f, contractCost = 0, unlockLevel = 1, hotFood = t.sicak, isMarket = false,
                kgMin = 0.4f, kgMax = 2.5f
            };
            var s = CityMap.I.AddOwnShop(def, konum ?? yer);
            if (s == null) return false;
            s.mutfak = true;
            yer = s.tile;
            var m = new MarkaDurum { no = no, shop = s, menu = menu, populerlik = pop, siparis = siparis };
            Acik.Add(m);
            AgirlikGuncelle(m);
            return true;
        }

        void AgirlikGuncelle(MarkaDurum m) => m.shop.def.weight = TemelTalep * MenuTalep[Mathf.Clamp(m.menu, 1, 3)] * m.populerlik;

        // ------------------------------------------------------------------ akış

        void Update()
        {
            if (bekleyen == null || GameBootstrap.I == null || !GameBootstrap.I.Started || CityMap.I == null) return;
            // Kayıttan: markaları aynı yere yeniden kur
            var b = bekleyen;
            bekleyen = null;
            if (!b.acik || b.x < 0) return;
            yer = new Vector2Int(b.x, b.y);
            for (int i = 0; i < Markalar.Length && i < b.markaAcik.Count; i++)
            {
                if (!b.markaAcik[i]) continue;
                MarkaKur(i, yer, i < b.menu.Count ? b.menu[i] : 1, i < b.populerlik.Count ? b.populerlik[i] : 0.6f, i < b.siparis.Count ? b.siparis[i] : 0);
            }
        }

        void YeniGun()
        {
            if (GameBootstrap.I == null || !GameBootstrap.I.Started || !IsOpen) return;
            long gider = GunlukGider;
            EconomyManager.I.Spend(gider, Dil.F("Sanal mutfak: kira, enerji ve {0} aşçı", Acik.Count), ExpenseCategory.Kira);
            toplamGider += gider;
            if (bugunSiparis > 0)
                EventManager.I.NotifyQuiet(Dil.F("Sanal mutfak dünkü özet: {0} sipariş, satış {1}, malzeme {2}, ", bugunSiparis, GameData.Ft(bugunSatis), GameData.Ft(bugunMalzeme)) +
                                           Dil.F("gider {0} → {1}.", GameData.Ft(gider), GameData.Ft(bugunSatis - bugunMalzeme - gider)));
            dunSatis = bugunSatis; dunMalzeme = bugunMalzeme; dunSiparis = bugunSiparis; dunGider = gider;
            bugunSatis = bugunMalzeme = 0; bugunSiparis = 0;
            foreach (var m in Acik)
            {
                if (m.populerlik < 1f) m.populerlik = Mathf.Min(1f, m.populerlik + 0.015f);   // ağızdan ağıza
                m.bugunSiparis = 0; m.bugunSatis = 0;
                AgirlikGuncelle(m);
            }
        }

        public void Teslim(Order o)
        {
            var m = MarkaOf(o.shop);
            long malzeme = o.stockCost;
            if (malzeme > 0) EconomyManager.I.Spend(malzeme, Dil.F("Sanal mutfak: malzeme ({0})", o.shop.Name), ExpenseCategory.Stok);
            bugunSatis += o.basket; bugunMalzeme += malzeme; bugunSiparis++;
            toplamSatis += o.basket; toplamMalzeme += malzeme; toplamSiparis++;
            if (m == null) return;
            m.siparis++; m.bugunSiparis++; m.bugunSatis += o.basket;
            m.populerlik = Mathf.Clamp(m.populerlik + (o.rating - 4.3f) * 0.01f, 0.3f, EnFazlaPopulerlik);
            AgirlikGuncelle(m);
        }

        // ------------------------------------------------------------------ kayıt

        public SanalMutfakSave Kaydet()
        {
            var s = new SanalMutfakSave
            {
                acik = IsOpen, x = yer.HasValue ? yer.Value.x : -1, y = yer.HasValue ? yer.Value.y : -1, acilisGunu = acilisGunu,
                toplamSatis = toplamSatis, toplamMalzeme = toplamMalzeme, toplamGider = toplamGider, toplamSiparis = toplamSiparis
            };
            if (bekleyen != null) return bekleyen;   // yüklendi ama henüz kurulmadı
            for (int i = 0; i < Markalar.Length; i++)
            {
                var m = Acik.Find(x => x.no == i);
                s.markaAcik.Add(m != null);
                s.menu.Add(m != null ? m.menu : 1);
                s.populerlik.Add(m != null ? m.populerlik : 0.6f);
                s.siparis.Add(m != null ? m.siparis : 0);
            }
            return s;
        }

        public void Yukle(SanalMutfakSave s)
        {
            if (s == null) return;
            acilisGunu = s.acilisGunu;
            toplamSatis = s.toplamSatis; toplamMalzeme = s.toplamMalzeme; toplamGider = s.toplamGider; toplamSiparis = s.toplamSiparis;
            bekleyen = s;
        }
    }
}
