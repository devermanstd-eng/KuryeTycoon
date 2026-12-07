using System;
using System.IO;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>Marka puanıyla alınan kalıcı geliştirmeler (sıra dosya uyumu için sabit: yenisi sona).</summary>
    public enum MarkaPerk { Sermaye, Taninirlik, KuryeAgi, Pazarlik, Yonetim, HazirSistemler }

    [Serializable]
    public class MarkaVeri
    {
        public int puan;                 // harcanmamış marka puanı
        public int toplamPuan;           // bugüne kadar kazanılan
        public int satilan;              // satılan şirket sayısı (= kaçıncı şehirde olduğun)
        public long enBuyukSatis;        // en değerli satış (Ft)
        public int[] seviye = new int[6];
        public string sonSirket = "";
    }

    /// <summary>
    /// Prestij (yeniden başlama döngüsü). Şirket büyüyünce satılır; satıştan marka puanı gelir ve oyuncu bir sonraki,
    /// daha büyük şehirde sıfırdan başlar. Marka puanı kalıcı geliştirmelere harcanır; her satılan şirket ayrıca kalıcı
    /// "tecrübe" verir (komisyon geliri +%5). Kayıt yuvalarından bağımsız, bilgisayarda bir dosyada durur (marka.json).
    /// Otomatik testte marka bonusları kapalıdır (sonuçlar karşılaştırılabilir kalsın).
    /// </summary>
    public static class Marka
    {
        static string[] _Sehirler_d; static int _Sehirler_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
        public static string[] Sehirler => Dil.Kur(ref _Sehirler_d, ref _Sehirler_s, () => new string[] { Dil.L("Northbrook"), Dil.L("Silverdale"), Dil.L("Ironhold"), Dil.L("Sunport"), Dil.L("Vineford"), Dil.L("Millbridge"), Dil.L("Kingsport") });
        public static readonly string[] PostaKodlari = { "11400", "21400", "31400", "41400", "51400", "61400", "71400" };
        static string[] _Takimlar_d; static int _Takimlar_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
        public static string[] Takimlar => Dil.Kur(ref _Takimlar_d, ref _Takimlar_s, () => new string[] { Dil.L("Northbrook FC"), Dil.L("Silverdale United"), Dil.L("Ironhold Athletic"), Dil.L("Sunport Rovers"), Dil.L("Vineford Town"), Dil.L("Millbridge City"), Dil.L("Kingsport Stars") });

        static string[] _PerkAdlari_d; static int _PerkAdlari_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
        public static string[] PerkAdlari => Dil.Kur(ref _PerkAdlari_d, ref _PerkAdlari_s, () => new string[] { Dil.L("Sermaye"), Dil.L("Tanınmış marka"), Dil.L("Kurye ağı"), Dil.L("Pazarlık gücü"), Dil.L("Deneyimli yönetim"), Dil.L("Hazır sistemler") });
        public static readonly int[] PerkMaks = { 5, 5, 5, 5, 5, 3 };

        public const long PuanBirimi = 1600000;          // 4 000 €: değer bunun n² katına ulaşınca n puan
        public const int EnErkenSatisGunu = 30;

        static MarkaVeri veri;
        // u98: marka geliştirmeleri ve satılan şirketler de tecrübe gibi kayıt yuvasına bağlı (Tecrube.Yuva): marka_yuva1.json ...
        // Eski ortak marka.json ilk açılışta 1. yuvaya aktarılır, kendisi yedek olarak durur.
        static string YuvaDosyasi(int s) => Path.Combine(Application.persistentDataPath, $"marka_yuva{s + 1}.json");
        static string Dosya => YuvaDosyasi(Tecrube.Yuva);
        static string OrtakDosya => Path.Combine(Application.persistentDataPath, "marka.json");

        /// <summary>Tecrübe yuvası değişti: veri bir sonraki erişimde yeni yuvanın dosyasından okunur.</summary>
        public static void YuvaDegisti() => veri = null;

        /// <summary>Yuvanın marka verisini boşalt (Tecrube.YuvayiSifirla'dan; dosya boş veriyle yazılır).</summary>
        public static void YuvayiSifirla(int s)
        {
            Directory.CreateDirectory(Application.persistentDataPath);
            File.WriteAllText(YuvaDosyasi(s), JsonUtility.ToJson(new MarkaVeri(), true));
        }

        /// <summary>Etkin yuvanın marka verisini başka bir yuvaya kopyala (Tecrube.YuvayaKopyala'dan).</summary>
        public static void YuvayaKopyala(int hedef)
        {
            Directory.CreateDirectory(Application.persistentDataPath);
            File.WriteAllText(YuvaDosyasi(hedef), JsonUtility.ToJson(Veri, true));
        }

        public static MarkaVeri Veri
        {
            get
            {
                if (veri == null) Yukle();
                return veri;
            }
        }

        static void Yukle()
        {
            veri = null;
            bool aktarildi = false;
            try
            {
                string yol = Dosya;
                if (!File.Exists(yol))
                {
                    yol = Tecrube.Yuva == 0 && File.Exists(OrtakDosya) ? OrtakDosya : null;   // u98: 1. yuva eski ortak dosyayı devralır
                    aktarildi = yol != null;
                }
                if (yol != null) veri = JsonUtility.FromJson<MarkaVeri>(File.ReadAllText(yol));
            }
            catch (Exception e) { Debug.LogWarning("Marka dosyası okunamadı: " + e.Message); }
            if (veri == null) veri = new MarkaVeri();
            if (veri.seviye == null || veri.seviye.Length < PerkMaks.Length)
            {
                var s = new int[PerkMaks.Length];
                if (veri.seviye != null) Array.Copy(veri.seviye, s, Mathf.Min(veri.seviye.Length, s.Length));
                veri.seviye = s;
            }
            if (aktarildi && !TestModu.Aktif) Kaydet();   // u98: 1. yuvanın kendi dosyası oluşsun
        }

        public static void KaydetDisaridan() => Kaydet();

        static void Kaydet()
        {
            try
            {
                Directory.CreateDirectory(Application.persistentDataPath);
                File.WriteAllText(Dosya, JsonUtility.ToJson(Veri, true));
            }
            catch (Exception e) { Debug.LogWarning("Marka dosyası yazılamadı: " + e.Message); }
        }

        /// <summary>Bonuslar etkin mi (otomatik testte kapalı).</summary>
        static bool Etkin => !TestModu.Aktif;

        public static int Seviye(MarkaPerk p) => Etkin ? Veri.seviye[(int)p] : 0;

        // ------------------------------------------------------------------ şehir

        /// <summary>Oynanan oyunun şehri (yeni oyunda satılan şirket sayısından, yüklemede kayıttan gelir).</summary>
        public static int AktifSehir;

        public static string SehirAdi => Sehirler[Mathf.Clamp(AktifSehir, 0, Sehirler.Length - 1)];
        public static string PostaKodu => PostaKodlari[Mathf.Clamp(AktifSehir, 0, PostaKodlari.Length - 1)];
        public static string Takim => Takimlar[Mathf.Clamp(AktifSehir, 0, Takimlar.Length - 1)];
        public static int SiradakiSehir => Etkin ? Mathf.Min(Veri.satilan, Sehirler.Length - 1) : 0;

        /// <summary>Büyük şehir: daha çok sipariş (+%8/şehir) ama rakipler daha güçlü başlar.</summary>
        public static float SehirSiparisCarpani => 1f + 0.08f * AktifSehir;

        // ------------------------------------------------------------------ bonuslar

        public static int TecrubeSayisi => Etkin ? Mathf.Min(10, Veri.satilan) : 0;
        /// <summary>Komisyon gelirine kalıcı çarpan: pazarlık gücü ve tecrübe (satılan şirket).</summary>
        public static float GelirCarpani => (1f + 0.08f * Seviye(MarkaPerk.Pazarlik)) * (1f + 0.05f * TecrubeSayisi);
        public static float SiparisCarpani => 1f + 0.08f * Seviye(MarkaPerk.Taninirlik);   // u82: %5 → %8
        public static float BasvuruCarpani => 1f + 0.12f * Seviye(MarkaPerk.KuryeAgi);
        public static float GelistirmeCarpani => 1f - 0.06f * Seviye(MarkaPerk.Yonetim);
        public static long BaslangicEki => SermayeBasina * Seviye(MarkaPerk.Sermaye);
        /// <summary>Sermaye geliştirmesi seviye başına: sıfırdan başlangıçta 100 € (u83), değilse 1 000 € (u82).</summary>
        public static long SermayeBasina => Tecrube.Sifirdan ? Tecrube.SermayeSifirdan : 400000L;
        public static int HazirOtomasyon => Seviye(MarkaPerk.HazirSistemler);

        public static string PerkEtkisi(MarkaPerk p, int lv)
        {
            switch (p)
            {
                case MarkaPerk.Sermaye: return Dil.F("başlangıç kasası +{0}", GameData.Ft(SermayeBasina * lv));
                case MarkaPerk.Taninirlik: return Dil.F("sipariş +%{0}", 8 * lv);
                case MarkaPerk.KuryeAgi: return Dil.F("kurye başvurusu +%{0}", 12 * lv);
                case MarkaPerk.Pazarlik: return Dil.F("komisyon geliri +%{0}", 8 * lv);
                case MarkaPerk.Yonetim: return Dil.F("geliştirme kurulum bedeli −%{0}", 6 * lv);
                default: return lv == 0 ? Dil.L("otomasyon yok") : Dil.F("Otomasyon geliştirmesi {0}. seviyede başlar", lv);
            }
        }

        public static int PerkBedeli(MarkaPerk p) => Veri.seviye[(int)p] + 1;

        public static bool PerkAl(MarkaPerk p)
        {
            var v = Veri;
            int lv = v.seviye[(int)p];
            if (lv >= PerkMaks[(int)p] || v.puan < lv + 1) return false;
            v.puan -= lv + 1;
            v.seviye[(int)p] = lv + 1;
            Kaydet();
            return true;
        }

        // ------------------------------------------------------------------ satış

        /// <summary>
        /// Şirketin değeri: son 7 günün ortalama net kârının 90 katı + serbest kasa + sözleşmeli dükkanlar + açık bölgeler,
        /// eksi kalan kredi (alıcı borcu da devralır).
        /// </summary>
        public static long SirketDegeri
        {
            get
            {
                var e = EconomyManager.I;
                if (e == null) return 0;
                double net = 0; int n = 0;
                var h = StatsHistory.I != null ? StatsHistory.I.Days : null;
                if (h != null) for (int i = Mathf.Max(0, h.Count - 7); i < h.Count; i++) { net += h[i].IsletmeNet; n++; }
                long ort = n > 0 ? (long)(net / n) : 0;
                long d = Math.Max(0L, ort) * 90 + Math.Max(0L, e.FreeCash);
                if (CityMap.I != null)
                {
                    foreach (var s in CityMap.I.Shops) if (s.contracted && !s.own) d += 100000;
                    d += (CityMap.I.UnlockLevel - 1) * 400000L;
                }
                if (FamilyLoan.I != null) d -= FamilyLoan.I.Remaining;
                return Math.Max(0L, d);
            }
        }

        /// <summary>Kurucu payı (yatırım turlarında küçülür). Satış puanı şirket değerinin sana düşen kısmından.</summary>
        public static float Pay => Yatirim.I != null ? Yatirim.I.pay : 1f;
        public static long PayinDegeri => (long)(SirketDegeri * Pay);

        public static int PuanFor(long deger) => deger <= 0 ? 0 : Mathf.FloorToInt(Mathf.Sqrt(deger / (float)PuanBirimi));

        /// <summary>Bir sonraki puan için gereken değer.</summary>
        public static long SonrakiPuanDegeri(int puan) => (long)(puan + 1) * (puan + 1) * PuanBirimi;

        /// <summary>Satış neden yapılamıyor (boşsa yapılabilir).</summary>
        public static string SatisEngeli
        {
            get
            {
                if (TestModu.Aktif) return Dil.L("otomatik testte kapalı");
                if (Senaryo.Secili != Senaryo.Tur.Klasik) return Dil.L("sadece Klasik oyunda");
                var c = GameClock.I;
                if (c != null && c.CompanyDay < EnErkenSatisGunu) return Dil.F("şirket en az {0} günlük olmalı ({1}. gün)", EnErkenSatisGunu, c.CompanyDay);
                if (PuanFor(PayinDegeri) < 1) return Pay < 0.999f ? Dil.F("payının değeri en az {0} olmalı", GameData.Ft(PuanBirimi)) : Dil.F("şirketin değeri en az {0} olmalı", GameData.Ft(PuanBirimi));
                return "";
            }
        }

        /// <summary>
        /// Şirketi satar: satış puanı (×30) ve bu döngüde faturalara ödenenler tecrübe puanı olur (u80: marka puanı tecrübeye katıldı),
        /// bu kayıt yuvası silinir (aynı şirket ikinci kez satılamasın). Dönüş: kazanılan tecrübe puanı.
        /// </summary>
        public static int Sat()
        {
            if (SatisEngeli.Length > 0) return 0;
            long deger = SirketDegeri;
            int p = PuanFor((long)(deger * Pay));
            var v = Veri;
            long tecrube = Faturalar.SatisIleKapat(p);
            v.toplamPuan += p;
            v.satilan++;
            v.enBuyukSatis = Math.Max(v.enBuyukSatis, deger);
            v.sonSirket = $"{CompanyProfile.Name} ({SehirAdi}, {GameData.Ft(deger)})";
            Kaydet();
            SaveSystem.DeleteSlot(SaveSystem.Slot);
            return (int)Math.Max(1L, tecrube);
        }

        /// <summary>Satışta kazanılacak tecrübe puanı (satış puanı × 30 + bu döngüde faturalara ödenen).</summary>
        public static long SatisTecrubesi => PuanFor(PayinDegeri) * 30L + (Faturalar.I != null ? Faturalar.I.BekleyenTecrube : 0);

        public static string Ozet =>
            Dil.F("{0} şirket sattın · komisyon +%{1:0} kalıcı", Veri.satilan, (GelirCarpani - 1f) * 100f);
    }
}
