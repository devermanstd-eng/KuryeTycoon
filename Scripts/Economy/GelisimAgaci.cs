using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>Küçük ağaç düğümlerinin etkisi (sıra kayıtla ilgisiz: kayıtta düğüm kimliği tutulur).</summary>
    public enum BonusTip { Komisyon, Siparis, Hiz, Basvuru, Moral, SenYokken }

    /// <summary>Gelişim ağacının bir düğümü: büyük düğüm bir geliştirme (UpgradeKind), küçük düğüm tek seferlik bir bonus.</summary>
    public class AgacDugum
    {
        public string id;
        public bool buyuk;
        public UpgradeKind kind;        // büyük düğüm
        public string ad;               // küçük düğüm: "+%2 komisyon"
        public BonusTip tip;            // küçük düğüm
        public float miktar;            // küçük düğüm (oran; SenYokken'de saat)
        public long bedel;              // küçük düğüm (Ft, tek seferlik)
        public string ust;              // üst düğüm (null: merkeze bağlı, baştan açık)
        public Vector2 konum;           // ağaçtaki yeri (merkez 0,0; +y aşağı)
        public int dal;                 // 0 Operasyon · 1 Kurye · 2 Müşteri ve dükkan · 3 Yeni iş kolları · 4 Ar-Ge · -1 merkez
        public Icons.Kind simge;
        public string arge;             // Ar-Ge düğümü: ArGe.Proje kimliği (u71)
        public bool argeMerkez;         // Ar-Ge laboratuvarı: dalın merkezi, hep sahip (u71)

        /// <summary>Ar-Ge dalının düğümü (laboratuvar ya da proje): küçük bonus değil, kendi kuralları ArGe'de.</summary>
        public bool ArGeDugumu => arge != null || argeMerkez;

        public string Ad => buyuk ? UpgradeManager.Def(kind).name
                          : argeMerkez ? Dil.L("Ar-Ge laboratuvarı")
                          : arge != null ? (ArGe.Bul(arge)?.ad ?? arge) : ad;
    }

    /// <summary>
    /// Gelişim ağacı (incremental oyunlardaki gibi ortadan dışa yayılan ağaç). Merkezde merkez ofis; beş dal: Operasyon,
    /// Kurye, Müşteri ve dükkan, Yeni iş kolları, Ar-Ge. Büyük düğümler mevcut geliştirmeler (seviyeli), aralarındaki küçük düğümler
    /// ucuz, tek seferlik bonuslar. Ar-Ge dalı (u71, eskiden ayrı "Ar-Ge" sekmesi): aşağıda Ar-Ge laboratuvarından çıkan araştırma
    /// projeleri; bedel peşin, oyun günleriyle ilerler, bir proje araştırılırken iki proje sıraya konabilir (kurallar ArGe'de). Bir düğüm ancak üst düğümü alınınca görünür ("?" açılır) ve alınabilir; büyük düğümün
    /// eski kilitleri (bölge, ofis) de geçerli (UpgradeManager.LockReason ağaç kilidini de sorar).
    /// Küçük bonusların toplamı sınırlı tutuldu: komisyon +%8, sipariş +%9, kurye hızı +%4, başvuru +%13, moral +3 puan.
    /// </summary>
    public static class GelisimAgaci
    {
        public const string Merkez = "merkez";
        public const string ArGeLab = "arge";
        static string[] _DalAdlari_d; static int _DalAdlari_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
        public static string[] DalAdlari => Dil.Kur(ref _DalAdlari_d, ref _DalAdlari_s, () => new string[] { Dil.L("Operasyon"), Dil.L("Kurye"), Dil.L("Müşteri ve dükkan"), Dil.L("Yeni iş kolları"), "Ar-Ge" });
        public static readonly Color[] DalRenkleri =
        {
            new Color32(76, 195, 255, 255), new Color32(126, 217, 87, 255), new Color32(255, 180, 84, 255), new Color32(232, 138, 210, 255),
            new Color32(170, 150, 255, 255)
        };

        public static readonly List<AgacDugum> Dugumler = new List<AgacDugum>();
        static readonly Dictionary<string, AgacDugum> sozluk = new Dictionary<string, AgacDugum>();
        static readonly HashSet<string> alinan = new HashSet<string>();

        static AgacDugum B(string id, UpgradeKind k, string ust, float x, float y, int dal, Icons.Kind s) =>
            Ekle(new AgacDugum { id = id, buyuk = true, kind = k, ust = ust, konum = new Vector2(x, y), dal = dal, simge = s });

        static AgacDugum K(string id, string ad, BonusTip t, float m, long bedel, string ust, float x, float y, int dal, Icons.Kind s) =>
            Ekle(new AgacDugum { id = id, ad = ad, tip = t, miktar = m, bedel = bedel, ust = ust, konum = new Vector2(x, y), dal = dal, simge = s });

        static AgacDugum Ekle(AgacDugum d) { Dugumler.Add(d); sozluk[d.id] = d; return d; }

        /// <summary>Ar-Ge proje düğümü (kimliği "arge_" + proje). ust: ağaçtaki çizgisi (projenin ilk ön koşulu ya da laboratuvar).</summary>
        static AgacDugum A(string proje, string ust, float x, float y, Icons.Kind s) =>
            Ekle(new AgacDugum { id = "arge_" + proje, arge = proje, ust = ust, konum = new Vector2(x, y), dal = 4, simge = s });

        static GelisimAgaci()
        {
            Ekle(new AgacDugum { id = Merkez, buyuk = true, kind = UpgradeKind.Ofis, konum = Vector2.zero, dal = -1, simge = Icons.Kind.Upgrades });
            // Operasyon (yukarı)
            B("dispatcher", UpgradeKind.Dispatcher, null, 0, -140, 0, Icons.Kind.Chart);
            B("otomasyon", UpgradeKind.Otomasyon, "dispatcher", -130, -240, 0, Icons.Kind.Settings);
            K("k_senyokken", Dil.L("+2 saat sen yokken"), BonusTip.SenYokken, 2f, 100000, "otomasyon", -250, -320, 0, Icons.Kind.Clock);
            K("k_siparis1", Dil.L("+%3 sipariş"), BonusTip.Siparis, 0.03f, 60000, "dispatcher", 0, -280, 0, Icons.Kind.Orders);
            B("hub", UpgradeKind.Hub, "dispatcher", 130, -240, 0, Icons.Kind.Shops);
            B("robot", UpgradeKind.Robot, "hub", 220, -360, 0, Icons.Kind.Equipment);
            K("k_komisyon1", Dil.L("+%2 komisyon"), BonusTip.Komisyon, 0.02f, 400000, "hub", 80, -380, 0, Icons.Kind.Coins);
            B("platform", UpgradeKind.Platform, null, 200, -110, 0, Icons.Kind.Couriers);
            K("k_basvuru1", Dil.L("+%5 kurye başvurusu"), BonusTip.Basvuru, 0.05f, 60000, "platform", 330, -180, 0, Icons.Kind.Hiring);
            // Kurye (sola)
            B("dinlenme", UpgradeKind.Dinlenme, null, -150, 0, 1, Icons.Kind.Heart);
            B("uygulama", UpgradeKind.Uygulama, "dinlenme", -280, -80, 1, Icons.Kind.Phone);
            K("k_hiz1", Dil.L("+%2 kurye hızı"), BonusTip.Hiz, 0.02f, 80000, "uygulama", -400, -160, 1, Icons.Kind.Bolt);
            B("efilo", UpgradeKind.EFilo, "uygulama", -420, -40, 1, Icons.Kind.Bike);
            B("kargobisiklet", UpgradeKind.KargoBisikleti, "efilo", -560, -90, 1, Icons.Kind.Scooter);
            K("k_hiz2", Dil.L("+%2 kurye hızı"), BonusTip.Hiz, 0.02f, 500000, "efilo", -550, 40, 1, Icons.Kind.Bolt);
            B("akademi", UpgradeKind.Akademi, "dinlenme", -280, 90, 1, Icons.Kind.Star);
            K("k_moral", Dil.L("+3 puan moral"), BonusTip.Moral, 0.03f, 50000, "akademi", -410, 120, 1, Icons.Kind.Smile);
            K("k_basvuru2", Dil.L("+%8 kurye başvurusu"), BonusTip.Basvuru, 0.08f, 150000, "akademi", -350, 210, 1, Icons.Kind.Hiring);
            B("bakim", UpgradeKind.Bakim, "dinlenme", -160, 170, 1, Icons.Kind.Equipment);
            if (Sade.Hijyen) B("hijyen", UpgradeKind.Hijyen, "bakim", -230, 290, 1, Icons.Kind.Basket);
            // Müşteri ve dükkan (sağa)
            B("restoran", UpgradeKind.Restoran, null, 150, 0, 2, Icons.Kind.Shops);
            K("k_komisyon2", Dil.L("+%2 komisyon"), BonusTip.Komisyon, 0.02f, 100000, "restoran", 270, -60, 2, Icons.Kind.Coins);
            B("adres", UpgradeKind.Adres, "restoran", 300, 50, 2, Icons.Kind.Flag);
            B("dolap", UpgradeKind.PaketDolabi, "adres", 450, 20, 2, Icons.Kind.Basket);
            K("k_siparis2", Dil.L("+%3 sipariş"), BonusTip.Siparis, 0.03f, 600000, "dolap", 580, -40, 2, Icons.Kind.Orders);
            K("k_komisyon3", Dil.L("+%2 komisyon"), BonusTip.Komisyon, 0.02f, 200000, "adres", 420, 150, 2, Icons.Kind.Coins);
            B("reklam", UpgradeKind.Reklam, null, 150, 150, 2, Icons.Kind.Campaigns);
            K("k_siparis3", Dil.L("+%3 sipariş"), BonusTip.Siparis, 0.03f, 120000, "reklam", 250, 260, 2, Icons.Kind.Orders);
            // Yeni iş kolları (aşağı)
            B("kargo", UpgradeKind.Kargo, null, 0, 160, 3, Icons.Kind.Car);
            B("isletme", UpgradeKind.Isletme, null, 130, 310, 3, Icons.Kind.Basket);
            K("k_komisyon4", Dil.L("+%2 komisyon"), BonusTip.Komisyon, 0.02f, 300000, "kargo", 0, 290, 3, Icons.Kind.Coins);
            // Ar-Ge (en aşağıda; u71): laboratuvar baştan açık, projeler ön koşul sırasıyla. Çizgi ilk ön koşula gider;
            // birden çok ön koşulu olan projenin (drone, drone filosu) öteki koşulu bilgi kutusunda yazar ve ArGe kuralı uygular.
            Ekle(new AgacDugum { id = ArGeLab, argeMerkez = true, konum = new Vector2(-260, 440), dal = 4, simge = Icons.Kind.Upgrades });
            A("rota", ArGeLab, -90, 520, Icons.Kind.Flag);
            A("termal", ArGeLab, -430, 440, Icons.Kind.Basket);
            A("batarya", ArGeLab, -330, 580, Icons.Kind.Bolt);
            A("talep", "arge_rota", 70, 470, Icons.Kind.Chart);
            A("uygulama2", "arge_rota", -90, 640, Icons.Kind.Phone);
            A("uzaktan", "arge_uygulama2", 70, 640, Icons.Kind.Clock);
            A("fiyat", "arge_talep", 240, 440, Icons.Kind.Coins);
            A("bulut", "arge_talep", 240, 560, Icons.Kind.Settings);
            A("drone", "arge_batarya", -330, 700, Icons.Kind.Scooter);
            A("drone2", "arge_bulut", 400, 560, Icons.Kind.Equipment);
        }

        public static AgacDugum Bul(string id) => id != null && sozluk.TryGetValue(id, out var d) ? d : null;

        /// <summary>Büyük düğümün ağaçtaki karşılığı (yoksa null).</summary>
        public static AgacDugum Bul(UpgradeKind k)
        {
            foreach (var d in Dugumler) if (d.buyuk && d.kind == k) return d;
            return null;
        }

        /// <summary>Düğüm alınmış mı (büyük: en az 1. seviye; merkez her zaman).</summary>
        public static bool Sahip(string id)
        {
            var d = Bul(id);
            if (d == null) return false;
            if (d.id == Merkez || d.argeMerkez) return true;
            if (d.buyuk) return UpgradeManager.I != null && UpgradeManager.I.Level(d.kind) > 0;
            if (d.arge != null) return ArGe.I != null && ArGe.I.Tamam(d.arge);
            return alinan.Contains(id);
        }

        /// <summary>Düğüm görünüyor mu (üst düğümü alınmış ya da merkeze bağlı; Ar-Ge'de üst proje araştırılıyor ya da sıradaysa da).</summary>
        public static bool Acik(AgacDugum d) => d.ust == null || Sahip(d.ust) || ArGeSurer(d.ust);

        /// <summary>Ar-Ge düğümünün projesi araştırılıyor ya da sırada.</summary>
        public static bool ArGeSurer(string id)
        {
            var d = Bul(id);
            if (d == null || d.arge == null || ArGe.I == null) return false;
            return ArGe.I.aktif == d.arge || ArGe.I.Sira.Contains(d.arge);
        }

        /// <summary>UpgradeManager.LockReason için: ilk seviye ancak üst düğüm alınınca.</summary>
        public static string UstKilidi(UpgradeKind k, int hedefSeviye)
        {
            if (hedefSeviye != 1) return "";
            var d = Bul(k);
            if (d == null || d.ust == null || Sahip(d.ust)) return "";
            return Dil.F("önce ağaçta \"{0}\" al", Bul(d.ust).Ad);
        }

        // ------------------------------------------------------------------ küçük düğümler

        public static float Bonus(BonusTip t)
        {
            float s = 0f;
            foreach (var id in alinan)
            {
                var d = Bul(id);
                if (d != null && !d.buyuk && d.tip == t) s += d.miktar;
            }
            return s + ArGe.Bonus(t) + Faturalar.Bonus(t) + UstalikAlbumu.Bonus(t);   // u184: albüm kartları ve sayfaları   // tamamlanan Ar-Ge projeleri ve fatura kartları (u80) da aynı bonuslara eklenir
        }

        /// <summary>Sadece ağacın küçük düğümlerinden gelen bonus (Ar-Ge hariç).</summary>
        public static float AgacBonusu(BonusTip t) => Bonus(t) - ArGe.Bonus(t) - Faturalar.Bonus(t) - UstalikAlbumu.Bonus(t);

        /// <summary>Küçük düğüm neden alınamıyor (boşsa alınabilir; para hariç).</summary>
        public static string KucukEngeli(AgacDugum d)
        {
            if (d == null || d.buyuk) return "";
            if (d.ArGeDugumu) return Dil.L("Ar-Ge projesi");   // küçük bonus değil (ArGe.Engel)
            if (alinan.Contains(d.id)) return Dil.L("alındı");
            if (!Acik(d)) return Dil.F("önce \"{0}\" al", Bul(d.ust).Ad);
            return "";
        }

        public static bool KucukAl(AgacDugum d)
        {
            if (KucukEngeli(d).Length > 0) return false;
            if (!EconomyManager.I.TrySpendYatirim(d.bedel, Dil.F("Gelişim ağacı: {0}", d.ad), ExpenseCategory.Gelistirme)) return false;
            alinan.Add(d.id);
            EventManager.I.Notify(Dil.F("Gelişim ağacı: {0} alındı (kalıcı).", d.ad));
            return true;
        }

        public static int AlinanSayisi => alinan.Count;

        public static void Sifirla() => alinan.Clear();

        public static List<string> Kaydet() => new List<string>(alinan);

        public static void Yukle(List<string> ids)
        {
            alinan.Clear();
            if (ids == null) return;
            foreach (var id in ids) { var d = Bul(id); if (d != null && !d.buyuk && !d.ArGeDugumu) alinan.Add(id); }
        }

        /// <summary>Merkezden düğüme giden yol (efekt: satın alınca ışık bu yoldan akar).</summary>
        public static List<Vector2> Yol(AgacDugum d)
        {
            var yol = new List<Vector2>();
            var x = d;
            int guvenlik = 0;
            while (x != null && guvenlik++ < 20)
            {
                yol.Insert(0, x.konum);
                if (x.id == Merkez) break;
                x = x.ust != null ? Bul(x.ust) : Bul(Merkez);
            }
            return yol;
        }
    }
}
