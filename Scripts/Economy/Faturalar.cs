using System;
using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>Bir fatura: tutar, veriliş ve son gün (şirket günü).</summary>
    [Serializable]
    public class Fatura
    {
        public int no;
        public string ad;
        public string aciklama;
        public long tutar;
        public long odenen;
        public int verilisGunu;      // şirket günü
        public int sonGun;           // şirket günü: o günün sonuna kadar ödenmeli
        public bool kapandi;
        public bool buyuk;           // büyük fatura (u126: 3. ve 5. kuruluş faturası)
        public bool son;             // son kuruluş faturası (vergi dairesi): ödenince kuruluş borcu biter
        public int tur;              // u126: 0 kuruluş borcu, 1 haftalık işletme faturası, 2 aylık geçici vergi

        public bool Isletme => tur == 1;
        public bool Vergi => tur == 2;

        public long Kalan => Math.Max(0L, tutar - odenen);
    }

    /// <summary>Seçilmiş bir kart: döngü boyu (bitis = 0) ya da bitiş gününe kadar (şirket günü).</summary>
    [Serializable]
    public class AktifKart
    {
        public string id;
        public int bitis;
    }

    [Serializable]
    public class FaturaSave
    {
        public List<Fatura> faturalar = new List<Fatura>();
        public int sonrakiNo = 1;
        public long odenenDongu;
        public int odenenSayi;
        public int erkenGun;
        public List<AktifKart> kartlar = new List<AktifKart>();
        public long tefeciBorc, tefeciAnapara, tefeciKesilen;
        public float tefeciPay;
        public int tefeciAlisGunu, tefeciBekleme;
        public int kumarGunu = -1;
        public int kumarKazanc, kumarKayip;
        public long kumarNet;
        public bool ozgur;
        public float indirim;
        public long tahsilatciKesilen;   // u82
        public bool kurucuMasada;        // u83: kurucu kuryeliği bıraktı ("Masaya geç")
        public bool masaBekliyor;        // u83: kabul edildi, elindeki paketler bitince bırakacak
        public int masaTeklifGunu;       // u83: son teklif günü (reddedilince 5 gün sonra yine)
        // u126: haftalık kuruluş borcu, işletme faturası, aylık vergi, büyük hedefler
        public int surum;                // 0: u126 öncesi (3 günde bir 12 fatura), 1: haftalık 6 fatura
        public int sonrakiIsletmeGunu;
        public int isletmeNo;
        public long biriken;
        public List<string> birikenAd = new List<string>();
        public List<long> birikenTutar = new List<long>();
        public List<string> hedefler = new List<string>();
        public List<string> hedefTarih = new List<string>();
        public long hedefPuan;
        public bool zafer;
    }

    /// <summary>
    /// Faturalar (Bills Must Be Paid'in fatura döngüsü). Klasik oyunda (sıfırdan başlangıç) her 3 günde bir büyüyen bir fatura
    /// gelir (u86): ilk gün küçük bir kurulum harcı, sonra ofis kirası, sigorta, sunucu, ruhsat...; 6.'sı büyük. Tutarlar tablodan
    /// (TabloEuro), 12. fatura vergi dairesinindir (~35. gün) ve ödenince "Özgürlük": fatura biter.
    ///  • Son günü geçen fatura (u82, Bills Must Be Paid gibi): tahsilatçı ertesi geceden başlayarak her gece dünkü kârın
    ///    %20'sini keser, her gün +%5 (en çok %50); kesinti faturaya sayılmaz. 3 gün sonra (u86; önce 7) hâlâ açıksa haciz: kasa yetiyorsa
    ///    %10 cezayla alınır, yetmiyorsa tefeciden borç ya da iflas (döngü biter). Elle iflas ilk zorunlu iflastan sonra açılır.
    ///  • Faturaya (ve banka taksitlerine) ödenen her tam 50 € = 1 tecrübe puanı (Tecrube.cs); cepteki para sayılmaz. İflas ya da şirket
    ///    satışı döngüyü kapatır, puanlar kalıcıdır (kurulum ekranında rozetler ve marka geliştirmeleri).
    ///  • Fatura ödeyince 3 karttan biri seçilir (kalıcı: döngü boyu küçük bonus; geçici: birkaç gün büyük bonus; anlık).
    ///    Ödenen fatura sayısı özel sipariş türlerini açar (OzelSiparisler).
    ///  • Tefeci Vinnie: %10 faizle borç verir; borç sürdükçe her gece dünkü kârın %5–10'unu "payı" diye alır (borçtan düşmez),
    ///    geri ödeyince 5 gün yeniden vermez. Çift ya da hiç: günde bir kez, %50 ihtimalle bahsin iki katı ya da hiç.
    /// Otomatik testte ve Klasik dışı oyunlarda kapalı (denge testleri değişmez).
    /// </summary>
    public class Faturalar : MonoBehaviour
    {
        public static Faturalar I { get; private set; }

        public const int SonFatura = 6;                 // u126: 12 → 6 (haftalık; toplam tutar aynı: 138 025 €). u82: 24 → 12
        public const float GecikmeCezasi = 0.10f;    // hacizde
        public const int HacizGunu = 3;              // son günden sonra haciz (önce tahsilatçı keser); u86: 7 → 3
        public const int Aralik = 7;                 // u126: faturalar haftalık (3 → 7; tutarlar birleşti). u86: 7 → 3
        public const int Vade = 3;                   // u126: kuruluş faturasının ödeme süresi (gün). Haftalık gelip 7 gün süre verince eski
                                                     // tablonun son günleri ~1 hafta geriye kaydı (60 günlük testte ilk iflas 33. gün; hedef ~17–25)
        public const int Surum = 1;                  // FaturaSave.surum
        public const float TahsilatciTaban = 0.20f, TahsilatciArtis = 0.05f, TahsilatciTavan = 0.50f;
        public const string Tefeci = "Vinnie";

        public readonly List<Fatura> Liste = new List<Fatura>();
        int sonrakiNo = 1;
        public long OdenenDongu { get; private set; }
        public int OdenenSayi { get; private set; }
        public int ErkenGun { get; private set; }
        public bool Ozgur { get; private set; }
        float indirim;
        readonly List<AktifKart> kartlar = new List<AktifKart>();
        public IReadOnlyList<AktifKart> Kartlar => kartlar;

        // tefeci
        public long TefeciBorc { get; private set; }
        public long TefeciAnapara { get; private set; }
        public long TefeciKesilen { get; private set; }
        float tefeciPay;
        int tefeciAlisGunu, tefeciBekleme;

        // kumar
        int kumarGunu = -1;
        public int KumarKazanc { get; private set; }
        public int KumarKayip { get; private set; }
        public long KumarNet { get; private set; }

        bool hazir;
        static string Ft(long v) => GameData.Ft(v);
        static int Gun => GameClock.I != null ? GameClock.I.CompanyDay : 0;

        public static bool Etkin => I != null && I.hazir && Tecrube.Etkin;

        /// <summary>u126: kuruluş borcu bitti: işletme giderleri her gece kesilmez, haftalık işletme faturasında birikir (EconomyManager).</summary>
        public static bool HaftalikGider => Etkin && I.Ozgur;

        /// <summary>Ödenen kuruluş faturası sayısı (fatura rotası; işletme ve vergi faturaları sayılmaz).</summary>
        public int BorcOdenen { get { if (Ozgur) return SonFatura; int n = 0; foreach (var f in Liste) if (f.tur == 0 && f.no <= SonFatura && f.kapandi && f.odenen >= f.tutar) n++; return Mathf.Max(n, borcOdenenEski); } }
        int borcOdenenEski;

        void Awake() { I = this; }

        public void Init()
        {
            GameClock.I.OnNewDay += YeniGun;
            hazir = true;
        }

        /// <summary>Yeni oyun: ilk fatura (kurulum harcı) ve Sağlam temel rozeti.</summary>
        public void YeniOyun()
        {
            OzelSiparisler.FaturaOdendi(0, false);   // önceki döngünün açtığı türler sıfırlansın
            BuyukHedefler.Yukle(null, null, 0, false);   // u126: önceki oyunun hedefleri yeni oyuna taşınmasın (statik durum)
            if (!Tecrube.Etkin) return;
            if (Tecrube.Var(Rozet.SaglamTemel))
            {
                long ek = Zorluk(100 * 400.0) * 4;     // u126: eski 2. fatura (100 €) × 4; tablo değişti, bonus aynı kaldı
                EconomyManager.I.AddSermaye(ek, "Sağlam temel (tecrübe)");
            }
            if (TestModu.Aktif && TestModu.BorcBitmis)
            {
                // u127: test "kuruluş borcu bitmiş başla": borç faturaları hiç gelmez, ilk haftadan işletme faturası
                Ozgur = true;
                sonrakiNo = SonFatura + 1;
                sonrakiIsletmeGunu = Gun + Aralik;
                testBorcBitmis = true;
                return;
            }
            FaturaKes();
        }

        bool testBorcBitmis;

        // ------------------------------------------------------------------ tutarlar

        /// <summary>
        /// u126: kuruluş borcu haftalık, 6 fatura. Tutarlar u86 tablosunun (3 günde bir 12 fatura: 25, 100, 300, 800, 1 800, 4 000,
        /// 6 000, 9 000, 13 000, 18 000, 25 000, 60 000 €) iki üç faturalık toplamları: aynı günlerde aynı para ödenir, ilk şirket yine
        /// ~15–22. günde (3.–4. fatura) zorlanır, vergi dairesi 36. günde. Toplam aynı (138 025 €), tecrübe puanı aynı.
        /// u86 notu: katlanarak büyüyen haftalık eğri başta çok küçük, sonda duvar gibiydi; bu tablo eski eğrinin toplamı, o hata yok.
        /// </summary>
        static readonly int[] TabloEuro = { 25, 1200, 5800, 15000, 31000, 85000 };
        static readonly string[] BorcAdlari = { "Kurulum harcı", "Ofis kirası ve depozito", "Sigorta ve sunucu", "Ruhsat ve muhasebe",
                                                "Avukat ve yazılım lisansları", "Vergi dairesi" };
        static readonly string[] BorcAciklama =
        {
            "Şirket tescili ve oda kaydı.",
            "İlk ayın ofis kirası, depozito, elektrik ve internet.",
            "Filo sigortası, uygulama sunucusu ve telefon hatları. Büyük fatura.",
            "Belediye ruhsatı, muhasebeci ve kurye sigorta primleri.",
            "Sözleşme avukatı, yazılım lisansları, trafik cezaları. Büyük fatura.",
            "Kuruluştan bu yana biriken bütün vergi farkları. Bu da ödenince kuruluş borcun biter.",
        };

        static long Zorluk(double t)
        {
            switch (Difficulty.Level)
            {
                case DifficultyLevel.Kolay: t *= 0.8; break;
                case DifficultyLevel.Zor: t *= 1.2; break;
            }
            return t < 400000 ? Math.Max(2000L, (long)Math.Round(t / 2000.0) * 2000L) : (long)Math.Round(t / 4000.0) * 4000L;   // küçükse 5 €'ya, değilse 10 €'ya yuvarla
        }

        public static long TutarFor(int no)
        {
            int i = Mathf.Clamp(no, 1, TabloEuro.Length) - 1;
            return Zorluk(TabloEuro[i] * 400.0);
        }

        static int VerilisGunu(int no) => no <= 1 ? 1 : Aralik * (no - 1) + 1;          // 1, 8, 15, 22, 29, 36
        static int SonGunFor(int no) => no <= 1 ? 2 : VerilisGunu(no) + Vade;      // 11, 18, 25, 32, 39: eski tablonun son günlerine yakın

        void FaturaKes()
        {
            if (Ozgur || sonrakiNo > SonFatura) return;
            int no = sonrakiNo++;
            var f = new Fatura
            {
                no = no,
                tutar = TutarFor(no),
                verilisGunu = Gun,
                sonGun = Mathf.Max(Gun + 1, SonGunFor(no)),
                buyuk = no == 3 || no == 5,
                son = no >= SonFatura,
            };
            int ai = Mathf.Clamp(no, 1, BorcAdlari.Length) - 1;
            f.ad = BorcAdlari[ai];
            f.aciklama = BorcAciklama[ai];
            if (indirim > 0f)
            {
                f.tutar = (long)Math.Round(f.tutar * (1f - indirim) / 400.0) * 400L;
                indirim = 0f;
            }
            Liste.Add(f);
            if (Liste.Count > 40) Liste.RemoveAt(0);

            if (no == 1)
                EventManager.I.Push(new GameEvent("İlk fatura",
                    $"Şirketi kurduğun gün ilk zarf geldi: {f.ad}, {Ft(f.tutar)}. Son gün yarın.\n\n" +
                    $"Bundan sonra her hafta bir fatura gelecek ve büyüyecek ({SonFatura}.'sı vergi dairesi). Her faturayı ödemek için {Vade} günün var; son günü geçirme: " +
                    $"tahsilatçı her gece kazancından keser, {HacizGunu} gün sonra haciz gelir.\n\n" +
                    $"Faturaya ödediğin her 50 € kalıcı 1 tecrübe puanı olur (cepte kalan para sayılmaz). Her ödenen fatura bir kart seçtirir.")
                    .Ozet("Tutar", Ft(f.tutar)).Ozet("Son gün", "yarın", 3)
                    .Gorunum("fatura", f)
                    .Add($"Hemen öde ({Ft(f.tutar)})", () => Ode(f))
                    .Add("Sonra öderim", null));
            else if (f.buyuk || f.son)
                EventManager.I.Push(new GameEvent(f.son ? "Vergi dairesinden mektup" : "Büyük fatura geldi",
                    $"{f.ad}: {Ft(f.tutar)}. {f.aciklama}\n\nSon gün: {f.sonGun - Gun} gün sonra.")
                    .Ozet("Tutar", Ft(f.tutar), 2).Ozet("Süre", $"{f.sonGun - Gun} gün", 3)
                    .Gorunum("fatura", f)
                    .Add("Anladım", null));
            else
                EventManager.I.Notify($"Yeni fatura: {f.ad} {Ft(f.tutar)} · son gün {f.sonGun - Gun} gün sonra.");
        }

        // ------------------------------------------------------------------ u126: işletme faturası ve aylık vergi

        long biriken;
        int sonrakiIsletmeGunu, isletmeNo, digerNo = 100;
        readonly List<string> birikenAd = new List<string>();
        readonly List<long> birikenTutar = new List<long>();

        /// <summary>Borç bittikten sonra her gece kesilen giderler (kira, abonelik, işletme kalemleri) burada birikir (EconomyManager.Spend).</summary>
        public void GiderBiriktir(long tutar, string ad)
        {
            if (tutar <= 0) return;
            biriken += tutar;
            // kalem adı: "İşletme: Filo sigortası" → "Filo sigortası"; reklam bütçesinin seviyesi atılır
            string k = ad.StartsWith("İşletme: ") ? ad.Substring(9) : ad;
            int p = k.IndexOf(" (", StringComparison.Ordinal);
            if (p > 0) k = k.Substring(0, p);
            int i = birikenAd.IndexOf(k);
            if (i < 0) { birikenAd.Add(k); birikenTutar.Add(tutar); }
            else birikenTutar[i] += tutar;
        }

        public long BirikenIsletme => biriken;
        public int SonrakiIsletmeGunu => sonrakiIsletmeGunu;

        void IsletmeFaturasiKes()
        {
            if (biriken <= 0) return;
            isletmeNo++;
            var sb = new System.Text.StringBuilder("Geçen haftanın işletme giderleri (şirket büyüdükçe büyür):");
            for (int i = 0; i < birikenAd.Count; i++)
                if (birikenTutar[i] > 0) sb.Append($"\n• {birikenAd[i]}: {Ft(birikenTutar[i])}");
            var f = new Fatura
            {
                no = ++digerNo, tur = 1, ad = $"İşletme faturası ({isletmeNo}. hafta)", aciklama = sb.ToString(),
                tutar = biriken, verilisGunu = Gun, sonGun = Gun + Aralik,
            };
            biriken = 0; birikenAd.Clear(); birikenTutar.Clear();
            Liste.Add(f);
            if (Liste.Count > 40) Liste.RemoveAt(0);
            EventManager.I.Notify($"Yeni fatura: {f.ad} {Ft(f.tutar)} · son gün {Aralik} gün sonra. Kalemler: Finans > Faturalar.");
        }

        /// <summary>Aylık geçici vergi (EconomyManager.GeciciVergiZamani, Klasik oyunda her ay başı): fatura olarak gelir.</summary>
        public void VergiFaturasiKes(long tutar, string donem, string aciklama)
        {
            if (tutar <= 0) return;
            var f = new Fatura
            {
                no = ++digerNo, tur = 2, ad = $"Geçici vergi ({donem})", aciklama = aciklama,
                tutar = tutar, verilisGunu = Gun, sonGun = Gun + Aralik,
            };
            Liste.Add(f);
            if (Liste.Count > 40) Liste.RemoveAt(0);
            EventManager.I.Push(new GameEvent("Vergi zamanı", $"{f.ad}: {Ft(f.tutar)}.\n\n{aciklama}\n\nSon gün: {Aralik} gün sonra. " +
                    "Geç kalırsan diğer faturalar gibi tahsilatçı ve haciz.")
                .Ozet("Tutar", Ft(f.tutar), 2).Ozet("Süre", $"{Aralik} gün", 3)
                .Gorunum("fatura", f)
                .Add($"Hemen öde ({Ft(f.tutar)})", () => Ode(f))
                .Add("Sonra öderim", null));
        }

        // ------------------------------------------------------------------ sorgular

        public Fatura Siradaki
        {
            get
            {
                Fatura en = null;
                foreach (var f in Liste) if (!f.kapandi && (en == null || f.sonGun < en.sonGun)) en = f;
                return en;
            }
        }

        public int KalanGun(Fatura f) => f.sonGun - Gun;

        public long AcikToplam
        {
            get { long t = 0; foreach (var f in Liste) if (!f.kapandi) t += f.Kalan; return t; }
        }

        /// <summary>Bu döngüde kazanılmış (iflas ya da satışta kalıcı olacak) tecrübe puanı.</summary>
        public long BekleyenTecrube => Tecrube.PuanFor(OdenenDongu) + BuyukHedefler.Puan;

        // ------------------------------------------------------------------ ödeme

        public bool Ode(Fatura f)
        {
            if (f == null || f.kapandi) return false;
            long k = f.Kalan;
            var e = EconomyManager.I;
            if (e.FreeCash < k)
            {
                EventManager.I.Notify($"{f.ad} için serbest kasa yetmiyor ({Ft(k)} gerekiyor, {Ft(e.FreeCash)} var).");
                return false;
            }
            Harca(f, k, false);
            f.odenen += k;
            Kapat(f, k, false);
            return true;
        }

        /// <summary>
        /// u126: faturanın parası kasadan çıkar. Kuruluş faturası gider olarak yazılır (eskisi gibi); işletme faturasının kalemleri
        /// tahakkuk ettiği gece zaten gidere yazıldı (yalnız ödeme); vergi faturası vergi ödemesi (gider değil).
        /// </summary>
        void Harca(Fatura f, long k, bool tahsil)
        {
            var e = EconomyManager.I;
            string etiket = (tahsil ? "Fatura (tahsil): " : "Fatura: ") + f.ad;
            if (f.tur == 1) e.TahakkukOde(k, etiket);
            else if (f.tur == 2) e.PayTax(k);
            else e.Spend(k, etiket, ExpenseCategory.Diger);
        }

        void Kapat(Fatura f, long odenen, bool tahsil)
        {
            f.kapandi = true;
            OdenenDongu += f.tutar;
            OdenenSayi++;
            int erken = Mathf.Max(0, f.sonGun - Gun);
            if (!tahsil) ErkenGun += erken;
            long puan = Tecrube.PuanFor(f.tutar);
            string erkenYazi = erken > 0 && !tahsil ? $" ({erken} gün erken)" : "";
            EventManager.I.Notify($"{f.ad} ödendi{erkenYazi}: {Ft(f.tutar)} · +{puan} tecrübe puanı bekliyor.");
            OzelSiparisler.FaturaOdendi(OdenenSayi);
            if (f.tur != 0) return;                  // u126: işletme ve vergi faturası kart seçtirmez
            if (f.son) { BorcBitti(); return; }
            KartSec();
        }

        /// <summary>Son kuruluş faturası ödendi (ya da geliştirici denemesi): borç biter, haftalık işletme faturası başlar.</summary>
        void BorcBitti()
        {
            {
                Ozgur = true;
                sonrakiIsletmeGunu = Gun + Aralik;
                Tecrube.Veri.ozgurluk = true;
                Tecrube.Kaydet();
                EventManager.I.Push(new GameEvent("Kuruluş borcu bitti!",
                    $"Vergi dairesinin makbuzunu aldığında elin titriyordu. Kurulum harcından vergi dairesine {BorcOdenen} fatura, " +
                    $"toplam {Ft(OdenenDongu)}.\n\nŞirketin artık kimseye kuruluş borcu yok. Bundan sonra gerçek bir işletme gibi: " +
                    $"kira, sigorta, sunucu ve işletme giderleri her gece kesilmez, hafta boyu birikir ve her {Aralik} günde bir İşletme faturası " +
                    "olarak gelir (şirket büyüdükçe büyür). Her ay başında da o ana kadarki kârının geçici vergisi fatura olarak gelir. " +
                    "Geciken faturaya yine tahsilatçı ve haciz.\n\n" +
                    $"Büyük hedefler: {BuyukHedefler.Ozet}. Hepsini tamamla ya da 365. günü batmadan gör: oyunu kazanırsın.\n\n" +
                    $"İstersen iflas ya da satışla döngüyü kapatıp {BekleyenTecrube} tecrübe puanını kalıcı yapabilirsin.")
                    .Ozet("Ödenen", Ft(OdenenDongu), 1).Ozet("Tecrübe", $"+{BekleyenTecrube}", 1)
                    .Add("Devam et", null));
                BuyukHedefler.Kontrol();
            }
        }

        /// <summary>Geliştirici denemesi (editör menüsü): açık ve gelecek kuruluş faturalarını ödenmiş sayar, borç bitti aşamasına geçer.</summary>
        public void DenemeBorcuBitir()
        {
            if (!Etkin || Ozgur) return;
            foreach (var f in Liste) if (f.tur == 0 && !f.kapandi) { f.odenen = f.tutar; f.kapandi = true; }
            sonrakiNo = SonFatura + 1;
            BorcBitti();
        }

        /// <summary>Banka kredisi taksitleri de fatura sayılır (tecrübe puanına girer).</summary>
        public void BankaOdemesi(long tutar)
        {
            if (!Etkin || tutar <= 0) return;
            OdenenDongu += tutar;
        }

        // ------------------------------------------------------------------ gün

        /// <summary>Son günü geçmiş en eski açık fatura (yoksa null).</summary>
        public Fatura Gecikmis
        {
            get
            {
                Fatura en = null;
                foreach (var f in Liste) if (!f.kapandi && f.sonGun < Gun && (en == null || f.sonGun < en.sonGun)) en = f;
                return en;
            }
        }

        /// <summary>
        /// Tahsilatçının bu gece keseceği oran (Bills Must Be Paid: kazancın %20–50'si). Gecikmenin 2. gününden başlar: %20,
        /// her gün +%5, en çok %50. Kesinti ceza: faturaya sayılmaz; fatura ödenince durur.
        /// </summary>
        public float TahsilatciOrani
        {
            get
            {
                var f = Gecikmis;
                if (f == null) return 0f;
                int gec = Gun - f.sonGun;
                return gec < 2 ? 0f : Mathf.Min(TahsilatciTavan, TahsilatciTaban + TahsilatciArtis * (gec - 2));
            }
        }

        /// <summary>Bu gece (yeni gün başında) kesilecek oran: arayüz için.</summary>
        public float TahsilatciBuGece
        {
            get
            {
                var f = Gecikmis;
                if (f == null) return 0f;
                int gec = Gun + 1 - f.sonGun;
                return gec < 2 ? 0f : Mathf.Min(TahsilatciTavan, TahsilatciTaban + TahsilatciArtis * (gec - 2));
            }
        }

        public long TahsilatciKesilen { get; private set; }

        void Tahsilatci_Gece()
        {
            var f = Gecikmis;
            if (f == null) return;
            int gec = Gun - f.sonGun;
            if (gec == 1)
            {
                EventManager.I.Push(new GameEvent("Tahsilatçı kapıda",
                    $"{f.ad} ({Ft(f.Kalan)}) dün ödenmedi. Fatura ödenene kadar tahsilatçı her gece kazancının bir kısmını alacak: " +
                    $"%{TahsilatciTaban * 100f:0}'den başlar, her gün %{TahsilatciArtis * 100f:0} artar (en çok %{TahsilatciTavan * 100f:0}). " +
                    $"Kesilen para faturaya sayılmaz.\n\n{HacizGunu} gün içinde ödenmezse haciz gelir.")
                    .Ozet("Borç", Ft(f.Kalan), 2).Ozet("Haciz", $"{HacizGunu} gün sonra", 3)
                    .Add("Anladım", null));
                return;
            }
            float oran = TahsilatciOrani;
            var dun = EconomyManager.I.Yesterday;
            long net = dun != null ? dun.Profit - dun.penalties : 0;
            if (oran <= 0f || net <= 0) return;
            long kes = (long)(net * oran);
            if (kes <= 0) return;
            EconomyManager.I.SpendPenalty(kes, $"Tahsilatçı ({f.ad})");
            TahsilatciKesilen += kes;
            EventManager.I.Notify($"Tahsilatçı dünkü kazancının %{oran * 100f:0}'ini aldı: {Ft(kes)}. {f.ad} hâlâ açık ({Ft(f.Kalan)}).");
        }

        void YeniGun()
        {
            OzelSiparisler.YeniGun();
            if (!Etkin) return;
            int g = Gun;
            // yeni faturalar
            while (!Ozgur && sonrakiNo <= SonFatura && VerilisGunu(sonrakiNo) <= g) FaturaKes();
            // u126: borç bittikten sonra haftalık işletme faturası
            if (Ozgur)
            {
                if (sonrakiIsletmeGunu <= 0) sonrakiIsletmeGunu = g + Aralik;
                if (g >= sonrakiIsletmeGunu) { IsletmeFaturasiKes(); sonrakiIsletmeGunu = g + Aralik; }
            }
            BuyukHedefler.Kontrol();
            // biten geçici kartlar
            kartlar.RemoveAll(k => k.bitis > 0 && k.bitis < g);
            Tefeci_Gece();
            Tahsilatci_Gece();
            // haciz: son günden HacizGunu gün sonra hâlâ açıksa (her gece en çok bir haciz kartı)
            var gk = Gecikmis;
            if (gk != null && g - gk.sonGun > HacizGunu) Tahsil(gk);
            MasaKontrol();
            HesapKarti();
            // hatırlatma: yarın son gün ve kasa yetmiyor
            var s = Siradaki;
            if (s != null && KalanGun(s) == 0 && EconomyManager.I.FreeCash < s.Kalan)
            {
                var ev = new GameEvent("Bugün son gün",
                    $"{s.ad} ({Ft(s.Kalan)}) bugün ödenmeli. Serbest kasan {Ft(EconomyManager.I.FreeCash)}.\n\n" +
                    $"Gün bitene kadar kazanabilirsin. Gece ödenmemişse tahsilatçı gelir: her gece kazancından %{TahsilatciTaban * 100f:0}–{TahsilatciTavan * 100f:0} keser, " +
                    $"{HacizGunu} gün sonra haciz.");
                long eksik = s.Kalan - EconomyManager.I.FreeCash;
                if (TefeciAcik(eksik))
                    ev.Add($"{Tefeci}'den {Ft(TefeciTeklif(eksik))} borç al", () => { TefecidenAl(TefeciTeklif(eksik)); Ode(s); });
                ev.Add("Gün içinde kazanırım", null);
                EventManager.I.Push(ev);
            }
        }

        void Tahsil(Fatura f)
        {
            var e = EconomyManager.I;
            long ceza = (long)Math.Round(f.Kalan * GecikmeCezasi / 400.0) * 400L;
            if (e.money >= f.Kalan + ceza)
            {
                long k = f.Kalan;
                Harca(f, k, true);
                e.SpendPenalty(ceza, $"Gecikme cezası: {f.ad}");
                f.odenen += k;
                EventManager.I.Notify($"Haciz: {f.ad} için kasadan {Ft(k)} + {Ft(ceza)} gecikme cezası alındı.");
                Kapat(f, k, true);
                return;
            }
            long eksik = f.Kalan + ceza - Math.Max(0L, e.money);
            var ev = new GameEvent("Haciz!",
                $"{f.ad} ({Ft(f.Kalan)}) {HacizGunu} gündür ödenmedi ve kasada yeterli para yok (kasa {Ft(e.money)}, ceza {Ft(ceza)}).\n\n" +
                $"Ya {Tefeci}'den borç alırsın ya da iflas edersin. İflas bu döngüyü bitirir: bu döngüde faturalara ödediğin {Ft(OdenenDongu)} " +
                $"kalıcı {BekleyenTecrube} tecrübe puanı olur ve yeni bir şirketle baştan başlarsın.")
                .Ozet("Eksik", Ft(eksik), 2).Ozet("Tecrübe", $"+{BekleyenTecrube}", 1);
            if (TefeciAcik(eksik))
            {
                long t = TefeciTeklif(eksik);
                ev.Add($"{Tefeci}'den {Ft(t)} borç al ve öde (geri ödeme {Ft(TefeciGeriOdeme(t))})", () =>
                {
                    TefecidenAl(t);
                    long kk = f.Kalan;
                    Harca(f, kk, true);
                    EconomyManager.I.SpendPenalty(ceza, $"Gecikme cezası: {f.ad}");
                    f.odenen += kk;
                    Kapat(f, kk, true);
                });
            }
            ev.Add($"İflas et (+{BekleyenTecrube} tecrübe puanı)", () => IflasEt(true));
            EventManager.I.Push(ev);
        }

        // ------------------------------------------------------------------ iflas ve satış

        /// <summary>Döngüyü iflasla kapatır: tecrübe kalıcı olur, kayıt silinir, kurulum ekranına dönülür.</summary>
        public void IflasEt(bool zorunlu)
        {
            if (TestModu.Aktif) { TestIflas(zorunlu); return; }   // u83: testte kayıt silinmez, oyun sürer
            long p = Tecrube.DonguyuKapat(OdenenDongu, BuyukHedefler.Puan, BorcOdenen, true);
            SaveSystem.DeleteSlot(SaveSystem.Slot);
            EventManager.I.Push(new GameEvent(zorunlu ? "İflas" : "İflas başvurusu",
                $"{CompanyProfile.Name} kapandı. Bu döngüde {OdenenSayi} fatura ödedin, toplam {Ft(OdenenDongu)}.\n\n" +
                $"Kalıcı tecrübe: +{p} puan (toplam {Tecrube.Veri.puan}). Kurulum ekranında rozetlere ve marka geliştirmelerine harca; " +
                "yeni şirket daha güçlü başlar ve bir sonraki döngüde daha çok fatura ödersin.")
                .Ozet("Tecrübe", $"+{p}", 1).Ozet("Döngü", $"{Tecrube.Veri.dongu}.", 0)
                .Gorunum("donusum", new long[] { OdenenSayi, OdenenDongu, p, Tecrube.Veri.puan, Tecrube.Veri.dongu })
                .Add("Yeni döngüye başla", () => { Tecrube.PanoyuAc = true; GameBootstrap.Restart(); }));
        }

        /// <summary>Şirket satışı (Marka.Sat): döngü kapanır, satış puanı da tecrübeye eklenir.</summary>
        public static long SatisIleKapat(int markaPuani)
        {
            if (TestModu.Aktif) return 0;
            var f = I;
            long ek = markaPuani * 30L + BuyukHedefler.Puan;
            return Tecrube.DonguyuKapat(f != null ? f.OdenenDongu : 0, ek, f != null ? f.BorcOdenen : 0, false);
        }

        // ------------------------------------------------------------------ kartlar

        class KartTanim
        {
            public string id, ad, aciklama;
            public BonusTip tip;
            public float miktar;
            public int gun;              // 0: döngü boyu; > 0: gün sayısı; -1: anlık
            public Func<bool> uygun;
            public Action anlik;
        }

        static readonly List<KartTanim> Havuz = new List<KartTanim>
        {
            new KartTanim { id = "k_kom", ad = "Sadık dükkanlar", aciklama = "döngü boyu komisyon +%4", tip = BonusTip.Komisyon, miktar = 0.04f },
            new KartTanim { id = "k_sip", ad = "Ağızdan ağıza", aciklama = "döngü boyu sipariş +%3", tip = BonusTip.Siparis, miktar = 0.03f },
            new KartTanim { id = "k_hiz", ad = "Kestirme yollar", aciklama = "döngü boyu kurye hızı +%3", tip = BonusTip.Hiz, miktar = 0.03f },
            new KartTanim { id = "k_bas", ad = "Kurye forumu", aciklama = "döngü boyu kurye başvurusu +%12", tip = BonusTip.Basvuru, miktar = 0.12f },
            new KartTanim { id = "k_mor", ad = "Pizza partisi", aciklama = "döngü boyu moral +3", tip = BonusTip.Moral, miktar = 0.03f },
            new KartTanim { id = "k_yok", ad = "Uzaktan takip", aciklama = "döngü boyu sen yokken +1 saat", tip = BonusTip.SenYokken, miktar = 1f },
            new KartTanim { id = "g_sip", ad = "Yoğun hafta", aciklama = "3 gün sipariş +%25", tip = BonusTip.Siparis, miktar = 0.25f, gun = 3 },
            new KartTanim { id = "g_hiz", ad = "Rüzgâr arkada", aciklama = "2 gün kurye hızı +%15", tip = BonusTip.Hiz, miktar = 0.15f, gun = 2 },
            new KartTanim { id = "g_kom", ad = "Kampanya ortaklığı", aciklama = "3 gün komisyon +%20", tip = BonusTip.Komisyon, miktar = 0.20f, gun = 3 },
            new KartTanim { id = "a_nakit", ad = "Unutulan alacak", aciklama = "kasaya hemen bir günlük ortalama kâr", gun = -1 },
            new KartTanim { id = "a_ind", ad = "Pazarlık", aciklama = "bir sonraki fatura −%15", gun = -1 },
            new KartTanim { id = "a_tef", ad = "Vinnie'ye iyilik", aciklama = "tefeci borcunun yarısı silinir", gun = -1 },
        };

        static KartTanim Tanim(string id) { foreach (var k in Havuz) if (k.id == id) return k; return null; }

        void KartSec()
        {
            int adet = Tecrube.Var(Rozet.KartUstasi) ? 4 : 3;
            var aday = new List<KartTanim>();
            foreach (var k in Havuz)
                if (k.id != "a_tef" || TefeciBorc > 0) aday.Add(k);
            var ev = new GameEvent("Fatura ödendi: bir kart seç",
                $"Bu döngüde {OdenenSayi}. fatura. Kalıcı kartlar döngü bitene kadar sürer; geçici kartlar birkaç gün güçlüdür.");
            var gorunum = new List<KartGorunumu>();   // u88: "Birini seç" ekranı (UiMasa.cs)
            for (int i = 0; i < adet && aday.Count > 0; i++)
            {
                var k = aday[UnityEngine.Random.Range(0, aday.Count)];
                aday.Remove(k);
                var kk = k;
                ev.Add($"{k.ad}: {k.aciklama}", () => KartUygula(kk));
                gorunum.Add(KartGorunumuFor(k));
            }
            ev.Gorunum("kartsec", gorunum);
            EventManager.I.Push(ev);
        }

        /// <summary>u88: kartın ekrandaki hali: simge, süre ve "şimdi → seçersen" satırı.</summary>
        KartGorunumu KartGorunumuFor(KartTanim k)
        {
            var g = new KartGorunumu { ad = k.ad, aciklama = Buyuk(k.aciklama) };
            g.tur = k.gun < 0 ? 2 : k.gun > 0 ? 1 : 0;
            g.sure = k.gun < 0 ? "Hemen" : k.gun > 0 ? $"{k.gun} gün" : "Döngü boyu";
            switch (k.id)
            {
                case "a_nakit":
                {
                    long v = Math.Max(8000L, Buyume_Ortalama());
                    long kasa = EconomyManager.I != null ? EconomyManager.I.money : 0;
                    g.simge = (int)Icons.Kind.Wallet; g.oncekiAd = "Kasa"; g.once = Ft(kasa); g.sonra = Ft(kasa + v);
                    return g;
                }
                case "a_ind":
                {
                    var s = Siradaki;
                    long t = s != null ? s.tutar : TutarFor(Mathf.Min(SonFatura, sonrakiNo));
                    g.simge = (int)Icons.Kind.Finance; g.oncekiAd = s != null ? s.ad : "Sıradaki fatura";
                    g.once = Ft(t); g.sonra = Ft((long)Math.Round(t * 0.85 / 400.0) * 400L);
                    return g;
                }
                case "a_tef":
                    g.simge = (int)Icons.Kind.Phone; g.oncekiAd = "Tefeci borcu"; g.once = Ft(TefeciBorc); g.sonra = Ft(TefeciBorc / 2);
                    return g;
            }
            float simdi = GelisimAgaci.Bonus(k.tip);
            switch (k.tip)
            {
                case BonusTip.Komisyon: g.simge = (int)Icons.Kind.Coins; g.oncekiAd = "Komisyon"; break;
                case BonusTip.Siparis: g.simge = (int)Icons.Kind.Orders; g.oncekiAd = "Sipariş"; break;
                case BonusTip.Hiz: g.simge = (int)Icons.Kind.Bolt; g.oncekiAd = "Kurye hızı"; break;
                case BonusTip.Basvuru: g.simge = (int)Icons.Kind.Hiring; g.oncekiAd = "Kurye başvurusu"; break;
                case BonusTip.Moral: g.simge = (int)Icons.Kind.Heart; g.oncekiAd = "Moral"; break;
                default: g.simge = (int)Icons.Kind.Clock; g.oncekiAd = "Sen yokken"; break;
            }
            g.once = BonusYazi(k.tip, simdi);
            g.sonra = BonusYazi(k.tip, simdi + k.miktar);
            return g;
        }

        static string BonusYazi(BonusTip t, float v)
        {
            if (t == BonusTip.SenYokken) return $"+{v:0.#} saat";
            if (t == BonusTip.Moral) return $"+{v * 100f:0}";
            return $"+%{v * 100f:0.#}";
        }

        static string Buyuk(string m) => string.IsNullOrEmpty(m) ? m : char.ToUpper(m[0], new System.Globalization.CultureInfo("tr-TR")) + m.Substring(1);

        /// <summary>u88: faturayı kesen kurum (kâğıt faturanın üst satırı). Kayda girmez, adından bulunur.</summary>
        public static string Kurum(Fatura f)
        {
            if (f == null) return "";
            if (f.no == 1) return "Ticaret Sicil Müdürlüğü";
            if (f.son) return "Vergi Dairesi Başkanlığı";
            string a = f.ad ?? "";
            if (a.StartsWith("Ofis kirası") || a.StartsWith("Depo")) return "Ev sahibi · Kaya Gayrimenkul";
            if (a.StartsWith("Elektrik")) return "Şehir Elektrik Dağıtım A.Ş.";
            if (a.Contains("sigorta")) return "Güven Sigorta";
            if (a.Contains("SGK") || a.Contains("sosyal güvenlik")) return "Sosyal Güvenlik Kurumu";
            if (a.Contains("ruhsat") || a.Contains("Ruhsat")) return "Belediye Ruhsat Müdürlüğü";
            if (a.Contains("Trafik")) return "Emniyet Trafik Şube";
            if (a.Contains("Mahkeme") || a.Contains("dava") || a.Contains("avukat")) return "Adliye Vezne Müdürlüğü";
            if (a.Contains("Muhasebeci")) return "Doğru Mali Müşavirlik";
            if (a.Contains("Banka")) return "Şehir Bankası";
            if (a.Contains("Telefon")) return "Hat Mobil İletişim";
            if (a.Contains("sunucu") || a.Contains("Sunucu") || a.Contains("Yazılım")) return "Bulut Bilişim Hizmetleri";
            if (a.Contains("Reklam")) return "Parlak Reklam Ajansı";
            if (a.Contains("Veri")) return "Kişisel Verileri Koruma Kurulu";
            if (a.Contains("Filo")) return "Usta Filo Servis";
            return "Şehir Tahsilat Bürosu";
        }

        void KartUygula(KartTanim k)
        {
            switch (k.id)
            {
                case "a_nakit":
                {
                    long v = Math.Max(8000L, Buyume_Ortalama());
                    EconomyManager.I.AddIncome(v, "Kart: unutulan alacak");
                    return;
                }
                case "a_ind": indirim = 0.15f; IndirimiUygula(); return;
                case "a_tef":
                    TefeciBorc /= 2;
                    EventManager.I.Notify($"{Tefeci}: \"Bu seferlik. Kalan borcun {Ft(TefeciBorc)}.\"");
                    return;
            }
            kartlar.Add(new AktifKart { id = k.id, bitis = k.gun > 0 ? Gun + k.gun - 1 : 0 });
        }

        static long Buyume_Ortalama() => Buyume.OrtalamaNet(7);

        /// <summary>İndirim kartı: açık bir fatura varsa hemen ona, yoksa bir sonrakine.</summary>
        void IndirimiUygula()
        {
            var s = Siradaki;
            if (s == null) return;
            long yeni = (long)Math.Round(s.tutar * (1f - indirim) / 400.0) * 400L;
            if (yeni < s.odenen) return;
            s.tutar = yeni;
            indirim = 0f;
            EventManager.I.Notify($"{s.ad} indirildi: yeni tutar {Ft(s.tutar)}.");
        }

        /// <summary>Kartların ve erken ödeme rozetlerinin bonusu (GelisimAgaci.Bonus'a eklenir).</summary>
        public static float Bonus(BonusTip t)
        {
            var f = I;
            if (f == null || !Etkin) return 0f;
            float s = 0f;
            int g = Gun;
            foreach (var k in f.kartlar)
            {
                if (k.bitis > 0 && k.bitis < g) continue;
                var d = Tanim(k.id);
                if (d != null && d.gun >= 0 && d.tip == t) s += d.miktar;
            }
            if (f.KurucuMasada && t == BonusTip.Siparis) s += MasaSiparis;
            if (f.KurucuMasada && t == BonusTip.Komisyon) s += MasaKomisyon;
            if (t == BonusTip.Hiz && Tecrube.Var(Rozet.DakikOdeyici)) s += Mathf.Min(0.15f, f.ErkenGun * 0.01f);
            if (t == BonusTip.Siparis && Tecrube.Var(Rozet.ErkenKus)) s += Mathf.Min(0.20f, (f.ErkenGun / 4) * 0.02f);
            return s;
        }

        public string KartAdi(AktifKart k) { var d = Tanim(k.id); return d != null ? d.ad : k.id; }
        public string KartAciklama(AktifKart k) { var d = Tanim(k.id); return d != null ? d.aciklama : ""; }

        // ------------------------------------------------------------------ tefeci

        float TefeciFaiz => Tecrube.Var(Rozet.TefecininDostu) ? 0.05f : 0.10f;

        /// <summary>Tefecinin vereceği en çok: 250 € ya da son 7 günün ortalama net kârının 5 katı.</summary>
        public long TefeciSinir => Math.Max(20000L, Buyume_Ortalama() * 5) / 2000 * 2000;   // u83: taban 250 € → 50 €

        public bool TefeciMusait => TefeciBorc <= 0 && Gun >= tefeciBekleme;

        public bool TefeciAcik(long ihtiyac) => Etkin && TefeciMusait && ihtiyac > 0 && TefeciTeklif(ihtiyac) <= TefeciSinir;

        public long TefeciTeklif(long ihtiyac) => Math.Max(8000L, (ihtiyac + 1999) / 2000 * 2000);

        public long TefeciGeriOdeme(long anapara) => (long)Math.Round(anapara * (1f + TefeciFaiz) / 400.0) * 400L;

        public void TefecidenAl(long tutar)
        {
            if (!TefeciMusait || tutar <= 0) return;
            tutar = Math.Min(tutar, TefeciSinir);
            TefeciAnapara = tutar;
            TefeciBorc = TefeciGeriOdeme(tutar);
            tefeciPay = UnityEngine.Random.Range(0.05f, 0.10f) * (Tecrube.Var(Rozet.TefecininDostu) ? 0.5f : 1f);
            tefeciAlisGunu = Gun;
            TefeciKesilen = 0;
            EconomyManager.I.AddSermaye(tutar, $"{Tefeci}'den borç");
            EventManager.I.Notify($"{Tefeci} {Ft(tutar)} verdi. \"Geri ödemen {Ft(TefeciBorc)}. Ödeyene kadar her gece kârından " +
                                  $"%{tefeciPay * 100f:0} benim. Payım borçtan düşmez, anlaştık mı?\"");
        }

        public bool TefeciyeOde()
        {
            if (TefeciBorc <= 0) return false;
            var e = EconomyManager.I;
            if (e.FreeCash < TefeciBorc)
            {
                EventManager.I.Notify($"{Tefeci}'ye ödemek için serbest kasa yetmiyor ({Ft(TefeciBorc)}).");
                return false;
            }
            e.PayLoan(TefeciBorc, $"{Tefeci}'ye borç ödemesi");
            EventManager.I.Notify($"{Tefeci}'nin borcu kapandı. \"İş yapmak güzeldi. 5 gün sonra yine uğra.\"");
            TefeciBorc = 0;
            TefeciAnapara = 0;
            tefeciBekleme = Gun + 5;
            return true;
        }

        public float TefeciPayi => TefeciBorc > 0 ? tefeciPay * (Gun - tefeciAlisGunu > 14 ? 2f : 1f) : 0f;

        void Tefeci_Gece()
        {
            if (TefeciBorc <= 0) return;
            var e = EconomyManager.I;
            var dun = e.Yesterday;
            long net = dun != null ? dun.Profit - dun.penalties : 0;
            if (net <= 0) return;
            long pay = (long)(net * TefeciPayi);
            if (pay <= 0) return;
            e.SpendPenalty(pay, $"{Tefeci}'nin payı");
            TefeciKesilen += pay;
            if (Gun - tefeciAlisGunu == 15)
                EventManager.I.Notify($"{Tefeci} sabırsızlandı: borç iki haftadır duruyor, payı artık %{TefeciPayi * 100f:0}.");
        }

        // ------------------------------------------------------------------ otomatik test (u83, TestModu.FaturaDahil)

        public readonly List<string> TestIflaslar = new List<string>();
        int testMasaGunu = -1, testTefeciAlis, testErkenOdeme, testSonGunOdeme, testGecOdeme;
        long testTefeciToplam;

        /// <summary>Bot yedeği: önümüzdeki <paramref name="gun"/> gün içinde son günü gelen (ve gecikmiş) açık faturalar.</summary>
        public long YaklasanFatura(int gun)
        {
            long t = 0;
            foreach (var f in Liste) if (!f.kapandi && KalanGun(f) <= gun) t += f.Kalan;
            return t;
        }

        /// <summary>
        /// Test botu (saatte bir): oyuncu gibi öder. Serbest kasa faturanın 1,5 katı + 50 €'yu geçince erken, son gün ya da gecikmişse
        /// kasa yettiği anda öder. Son gün akşamı (18:00 sonrası) kasa yetmiyorsa ve tefeci açıksa eksiği borç alıp öder.
        /// Tefeci borcunu kasa rahatlayınca (borç + yaklaşan faturalar + 100 €) kapatır.
        /// </summary>
        public void TestBotu(Action<string, string> eylem)
        {
            var e = EconomyManager.I;
            var s = Siradaki;
            if (s != null)
            {
                int kg = KalanGun(s);
                long free = e.FreeCash;
                bool rahat = free >= s.Kalan * 3 / 2 + 20000;
                if (free >= s.Kalan && (rahat || kg <= 0))
                {
                    long tutar = s.Kalan;
                    string ad = s.ad;
                    if (Ode(s))
                    {
                        if (kg > 0) testErkenOdeme++; else if (kg == 0) testSonGunOdeme++; else testGecOdeme++;
                        eylem("Fatura", $"{ad} ödendi ({Ft(tutar)}, {(kg > 0 ? kg + " gün erken" : kg == 0 ? "son gün" : -kg + " gün gecikmeyle")}) · serbest kasa {Ft(free)}");
                    }
                }
                else if (kg <= 0 && GameClock.I.Hour >= 18 && free < s.Kalan)
                {
                    long eksik = s.Kalan - Math.Max(0L, free);
                    if (TefeciAcik(eksik))
                    {
                        long t = TefeciTeklif(eksik);
                        TefecidenAl(t);
                        testTefeciAlis++; testTefeciToplam += t;
                        string ad = s.ad;
                        long tutar = s.Kalan;
                        if (Ode(s)) { if (kg == 0) testSonGunOdeme++; else testGecOdeme++; }
                        eylem("Fatura", $"Kasa yetmedi: {Tefeci}'den {Ft(t)} borç alındı, {ad} ({Ft(tutar)}) ödendi");
                    }
                }
            }
            if (TefeciBorc > 0 && e.FreeCash >= TefeciBorc + YaklasanFatura(7) + 40000)
            {
                long b = TefeciBorc;
                if (TefeciyeOde()) eylem("Fatura", $"{Tefeci}'nin borcu kapatıldı ({Ft(b)}, bugüne kadar payı {Ft(TefeciKesilen)})");
            }
        }

        void TestIflas(bool zorunlu)
        {
            int no = 0; long acik = 0;
            foreach (var f in Liste) if (!f.kapandi && f.sonGun < Gun) { if (no == 0) no = f.no; acik += f.Kalan; f.kapandi = true; }
            string satir = $"{Gun}. gün: {(zorunlu ? "zorunlu" : "elle")} iflas · {OdenenSayi} fatura ödenmişti ({Ft(OdenenDongu)}, " +
                           $"{BekleyenTecrube} tecrübe puanı) · ödenemeyen {no}. fatura, açık {Ft(acik)} · kasa {Ft(EconomyManager.I.money)}";
            TestIflaslar.Add(satir);
            Telemetry.Add("Fatura: iflas (test)");
            Telemetry.Line("İFLAS (TEST) " + satir);
            EventManager.I.Notify("TEST: iflas edilirdi. " + satir + ". Test sürüyor, açık faturalar silindi.");
        }

        /// <summary>Test özeti (ozet.txt): faturalar, iflaslar, tefeci, tahsilatçı, masaya geçiş.</summary>
        public void TestOzeti(System.Text.StringBuilder sb)
        {
            sb.AppendLine();
            sb.AppendLine("— FATURALAR (sıfırdan başlangıç) —");
            sb.AppendLine($"Ödenen: {OdenenSayi} fatura, {Ft(OdenenDongu)} (tecrübe {BekleyenTecrube}) · erken {testErkenOdeme}, son gün {testSonGunOdeme}, gecikmeli {testGecOdeme}" +
                          (testBorcBitmis ? " · KURULUŞ BORCU BİTMİŞ BAŞLADI (test)" : Ozgur ? " · KURULUŞ BORCU BİTTİ" : ""));
            // u126: işletme ve vergi faturaları, büyük hedefler
            int isN = 0, vgN = 0, isGec = 0; long isT = 0, vgT = 0, isEn = 0;
            foreach (var f in Liste)
            {
                if (f.tur == 1) { isN++; isT += f.tutar; isEn = Math.Max(isEn, f.tutar); if (f.kapandi && f.odenen < f.tutar) isGec++; }
                else if (f.tur == 2) { vgN++; vgT += f.tutar; }
            }
            if (Ozgur)
                sb.AppendLine($"İşletme faturası: {isN} hafta, toplam {Ft(isT)} (en büyüğü {Ft(isEn)}, ödenemeyen {isGec}) · biriken {Ft(biriken)} · " +
                              $"aylık geçici vergi: {vgN} fatura, {Ft(vgT)}");
            var hd = new System.Text.StringBuilder();
            foreach (var h in BuyukHedefler.Liste)
                hd.Append($"{h.ad} {(BuyukHedefler.Tamam(h.id) ? "✓ " + BuyukHedefler.TarihOf(h.id) : "✗ " + (h.ilerleme != null ? h.ilerleme() : ""))}; ");
            sb.AppendLine($"Büyük hedefler {BuyukHedefler.TamamSayisi}/{BuyukHedefler.Liste.Count}: {hd}" + (BuyukHedefler.Zafer ? "· KAZANDIN" : ""));
            sb.AppendLine($"Tahsilatçının kestiği: {Ft(TahsilatciKesilen)} · tefeci: {testTefeciAlis} kez, toplam {Ft(testTefeciToplam)}, payı {Ft(TefeciKesilen)}" +
                          (TefeciBorc > 0 ? $", açık borç {Ft(TefeciBorc)}" : ""));
            sb.AppendLine(KurucuMasada ? $"Kurucu masaya geçti: {(testMasaGunu > 0 ? testMasaGunu + ". gün" : "evet")}" : "Kurucu masaya geçmedi.");
            sb.AppendLine(TestIflaslar.Count == 0 ? "İflas yok." : $"İFLAS ({TestIflaslar.Count}):");
            foreach (var x in TestIflaslar) sb.AppendLine("  " + x);
            sb.AppendLine("Fatura listesi (no · tutar · veriliş → son gün · durum):");
            foreach (var f in Liste)
                sb.AppendLine($"  {f.no,2}. {f.ad,-28} {Ft(f.tutar),12} · {f.verilisGunu} → {f.sonGun} · {(f.odenen >= f.tutar ? "ödendi" : f.kapandi ? "İFLASLA SİLİNDİ" : KalanGun(f) < 0 ? "GECİKMİŞ" : "açık")}");
        }

        // ------------------------------------------------------------------ hesap paketi kartı (u87)

        int sonHesapKartiGunu = -100;

        /// <summary>
        /// Sıfırdan başlangıçta kurye hesapları dolu ve kayıtta hesap bekleyen varsa, sıradaki platform paketi kasadan alınabiliyorsa
        /// bir kart: "Paketi al". 30.11 oyununda oyuncu 18 gün 2 hesapla kaldı (iptal %64–85, itibar 3,5 → 2,1); üst çubuktaki
        /// hatırlatma gelişim ağacını açıyor ama paketin düğümünü bulmak zor. En çok 3 günde bir, ilk 3 paket için.
        /// </summary>
        void HesapKarti()
        {
            var up = UpgradeManager.I;
            var ks = KayitSistemi.I;
            if (up == null || ks == null || !Tecrube.Sifirdan || Gun - sonHesapKartiGunu < 3) return;
            if (!up.CourierCapFull || ks.HesapBekleyen < 2 || up.Level(UpgradeKind.Platform) >= 3) return;
            if (up.LockReason(UpgradeKind.Platform).Length > 0) return;
            long bedel = up.NextCost(UpgradeKind.Platform);
            if (bedel <= 0 || EconomyManager.I.FreeCash < bedel) return;
            sonHesapKartiGunu = Gun;
            int ek = up.PlatformEkHesap;
            EventManager.I.Push(new GameEvent("Kurye hesapların doldu",
                $"{ks.HesapBekleyen} kurye kaydını bitirdi ama hesabı açılamıyor: platform paketinde yer yok. Dün siparişlerin bir kısmı " +
                "kurye bulunamadığı için iptal oldu ve itibarın düştü.\n\n" +
                $"Sıradaki paketle {ek} hesap daha açılır. Faturan da var: parayı nereye harcayacağın senin kararın.")
                .Ozet("Paket", Ft(bedel)).Ozet("Ek hesap", $"+{ek}", 1).Ozet("Bekleyen kurye", ks.HesapBekleyen.ToString(), 3)
                .Add($"Paketi al ({Ft(bedel)})", () =>
                {
                    if (up.Buy(UpgradeKind.Platform)) EventManager.I.Notify($"Platform paketi alındı: {ek} hesap daha. Bekleyen kuryeler hesaplarını açıyor.");
                })
                .Add("Şimdilik bekle", null));
        }

        // ------------------------------------------------------------------ masaya geç (u83)

        /// <summary>Kurucu kuryeliği bırakabilmek için gereken (kurucu dışında) kurye sayısı.</summary>
        public const int MasaKuryeSayisi = 4;
        public const float MasaSiparis = 0.05f, MasaKomisyon = 0.05f;
        public bool KurucuMasada { get; private set; }
        bool masaBekliyor;
        int masaTeklifGunu = -100;

        /// <summary>
        /// Sıfırdan başlangıçta kurucu ilk kuryedir. Kendisi dışında 4 kurye olunca "Masaya geç" teklifi gelir: kabul edersen
        /// kuryeliği bırakırsın (elindeki paketleri bitirince), karşılığında döngü boyu sipariş +%5 ve komisyon +%5
        /// (dükkanlarla pazarlık ve dağıtımla artık sen ilgileniyorsun). Reddedersen 5 gün sonra yine sorulur.
        /// </summary>
        void MasaKontrol()
        {
            var cm = CourierManager.I;
            if (cm == null || KurucuMasada) return;
            var k = cm.Kurucu;
            if (k == null) return;
            if (masaBekliyor)
            {
                if (cm.KurucuyuCek(k)) MasayaGecti();
                return;
            }
            if (cm.Couriers.Count - 1 < MasaKuryeSayisi || Gun - masaTeklifGunu < 5) return;
            masaTeklifGunu = Gun;
            EventManager.I.Push(new GameEvent("Masaya geçme zamanı mı?",
                $"Şirkette senden başka {cm.Couriers.Count - 1} kurye var. Sabah çantayı alırken muhasebeci arkadaşın güldü: " +
                "\"Patron, dükkanlarla pazarlığı kim yapacak, sen yolda olunca?\"\n\n" +
                "Çantayı bırakıp şirketi yönetmeye geçebilirsin. Artık teslimat yapmazsın; karşılığında dükkanlarla daha iyi " +
                $"anlaşır, siparişleri daha iyi dağıtırsın: bu döngü boyunca sipariş +%{MasaSiparis * 100f:0}, komisyon +%{MasaKomisyon * 100f:0}.")
                .Ozet("Sipariş", $"+%{MasaSiparis * 100f:0}", 1).Ozet("Komisyon", $"+%{MasaKomisyon * 100f:0}", 1).Ozet("Teslimat", "artık yok", 3)
                .Add("Masaya geç", () =>
                {
                    if (cm.KurucuyuCek(cm.Kurucu)) MasayaGecti();
                    else
                    {
                        masaBekliyor = true;
                        EventManager.I.Notify("Elindeki paketleri bitirince çantayı bırakacaksın.");
                    }
                })
                .Add("Biraz daha süreyim", () => EventManager.I.Notify("Tamam. Birkaç gün sonra yine konuşuruz.")));
        }

        void MasayaGecti()
        {
            testMasaGunu = Gun;
            masaBekliyor = false;
            KurucuMasada = true;
            EventManager.I.Push(new GameEvent("Çanta duvarda",
                "Bisikletini ofisin önüne bağladın, çantayı duvardaki askıya astın. Bundan sonra paketleri ekibin taşıyacak, " +
                "sen şirketi büyüteceksin.")
                .Ozet("Sipariş", $"+%{MasaSiparis * 100f:0}", 1).Ozet("Komisyon", $"+%{MasaKomisyon * 100f:0}", 1)
                .Add("Başlayalım", null));
        }

        // ------------------------------------------------------------------ kumar

        public bool KumarBugunOynandi => kumarGunu == Gun;
        public float KumarSansi => Tecrube.Var(Rozet.SansliZar) ? 0.55f : 0.5f;

        /// <summary>Çift ya da hiç: günde bir kez, bahis serbest kasadan.</summary>
        public void CiftYaDaHic(long bahis)
        {
            var e = EconomyManager.I;
            if (!Etkin || KumarBugunOynandi || bahis <= 0 || e.FreeCash < bahis) return;
            kumarGunu = Gun;
            bool kazandi = UnityEngine.Random.value < KumarSansi;
            if (kazandi)
            {
                e.KumarHareketi(bahis, "Çift ya da hiç: kazanç");
                KumarKazanc++; KumarNet += bahis;
                EventManager.I.Push(new GameEvent("Çift ya da hiç: kazandın!", $"Para havada döndü... yazı! {Ft(bahis)} kazandın.")
                    .Ozet("Kazanç", "+" + Ft(bahis), 1).Add("Harika", null));
            }
            else
            {
                e.KumarHareketi(-bahis, "Çift ya da hiç: kayıp");
                KumarKayip++; KumarNet -= bahis;
                EventManager.I.Push(new GameEvent("Çift ya da hiç: kaybettin", $"Tura... {Ft(bahis)} gitti. Yarın yine deneyebilirsin.")
                    .Ozet("Kayıp", "−" + Ft(bahis), 2).Add("Olsun", null));
            }
        }

        // ------------------------------------------------------------------ kayıt

        public FaturaSave Kaydet() => new FaturaSave
        {
            faturalar = new List<Fatura>(Liste), sonrakiNo = sonrakiNo, odenenDongu = OdenenDongu, odenenSayi = OdenenSayi,
            erkenGun = ErkenGun, kartlar = new List<AktifKart>(kartlar), tefeciBorc = TefeciBorc, tefeciAnapara = TefeciAnapara,
            tefeciKesilen = TefeciKesilen, tefeciPay = tefeciPay, tefeciAlisGunu = tefeciAlisGunu, tefeciBekleme = tefeciBekleme,
            kumarGunu = kumarGunu, kumarKazanc = KumarKazanc, kumarKayip = KumarKayip, kumarNet = KumarNet, ozgur = Ozgur, indirim = indirim, tahsilatciKesilen = TahsilatciKesilen,
            kurucuMasada = KurucuMasada, masaBekliyor = masaBekliyor, masaTeklifGunu = masaTeklifGunu,
            surum = Surum, sonrakiIsletmeGunu = sonrakiIsletmeGunu, isletmeNo = isletmeNo, biriken = biriken,
            birikenAd = new List<string>(birikenAd), birikenTutar = new List<long>(birikenTutar),
            hedefler = BuyukHedefler.KayitAd(), hedefTarih = BuyukHedefler.KayitTarih(), hedefPuan = BuyukHedefler.Puan, zafer = BuyukHedefler.Zafer,
        };

        /// <summary>Kayıttan. Eski kayıtta (null) fatura döngüsü bugünden başlar: ilk fatura bugün kesilir.</summary>
        public void Yukle(FaturaSave s)
        {
            Liste.Clear(); kartlar.Clear();
            biriken = 0; birikenAd.Clear(); birikenTutar.Clear(); sonrakiIsletmeGunu = 0; isletmeNo = 0; borcOdenenEski = 0; digerNo = 100;
            BuyukHedefler.Yukle(null, null, 0, false);
            if (s == null)
            {
                if (Tecrube.Etkin)
                {
                    // eski kayıt: günüyle orantılı faturadan başla (kesik bir sıçrama olmasın diye en çok 4. fatura)
                    sonrakiNo = Mathf.Clamp((Gun - 2) / Aralik + 2, 2, 4);
                    FaturaKes();
                }
                return;
            }
            if (s.faturalar != null) Liste.AddRange(s.faturalar);
            if (s.kartlar != null) kartlar.AddRange(s.kartlar);
            sonrakiNo = Mathf.Max(1, s.sonrakiNo);
            OdenenDongu = s.odenenDongu; OdenenSayi = s.odenenSayi; ErkenGun = s.erkenGun;
            TefeciBorc = s.tefeciBorc; TefeciAnapara = s.tefeciAnapara; TefeciKesilen = s.tefeciKesilen; tefeciPay = s.tefeciPay;
            tefeciAlisGunu = s.tefeciAlisGunu; tefeciBekleme = s.tefeciBekleme;
            kumarGunu = s.kumarGunu; KumarKazanc = s.kumarKazanc; KumarKayip = s.kumarKayip; KumarNet = s.kumarNet;
            Ozgur = s.ozgur; indirim = s.indirim; TahsilatciKesilen = s.tahsilatciKesilen;
            KurucuMasada = s.kurucuMasada; masaBekliyor = s.masaBekliyor; masaTeklifGunu = s.masaTeklifGunu;
            sonrakiIsletmeGunu = s.sonrakiIsletmeGunu; isletmeNo = s.isletmeNo; biriken = s.biriken;
            if (s.birikenAd != null && s.birikenTutar != null && s.birikenAd.Count == s.birikenTutar.Count)
            { birikenAd.AddRange(s.birikenAd); birikenTutar.AddRange(s.birikenTutar); }
            foreach (var x in Liste) if (x.no > digerNo && x.tur != 0) digerNo = x.no;
            BuyukHedefler.Yukle(s.hedefler, s.hedefTarih, s.hedefPuan, s.zafer);
            if (s.surum < 1 && !Ozgur)
            {
                // u126 öncesi kayıt (3 günde bir 12 fatura): sıradaki fatura haftalık tablodaki karşılığından devam eder.
                // Eski n. fatura → yeni: 1 → 1, 2–4 → 2, 5–6 → 3, 7–8 → 4, 9–10 → 5, 11–12 → 6. Açık eski faturalar olduğu gibi kalır.
                int[] es = { 0, 1, 2, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6 };
                int sonKesilen = Mathf.Clamp(sonrakiNo - 1, 0, 12);
                sonrakiNo = es[sonKesilen] + 1;
                int eskiOdenen = 0;
                foreach (var x in Liste)
                {
                    if (x.kapandi && x.odenen >= x.tutar) eskiOdenen++;
                    x.no += 50;     // eski faturalar yeni rotanın (1–6) dışında: numaraları çakışmasın; açık olanlar yine ödenir
                }
                borcOdenenEski = es[Mathf.Clamp(eskiOdenen, 0, 12)];
            }
            OzelSiparisler.FaturaOdendi(OdenenSayi, false);
        }
    }
}
