using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>Tecrübe rozetleri (sıra dosya uyumu için sabit: yenisi sona).</summary>
    public enum Rozet { DakikOdeyici, ErkenKus, KartUstasi, TefecininDostu, SansliZar, VipAgi, AltinDokunus, SaglamTemel, TecrubeZinciri }

    [Serializable]
    public class TecrubeVeri
    {
        public long puan;                // harcanmamış tecrübe puanı
        public long toplamPuan;          // bugüne kadar kazanılan
        public long toplamOdenen;        // bütün döngülerde faturalara ödenen (Ft)
        public int dongu = 1;            // kaçıncı döngü (iflas ya da satışla artar)
        public int iflas;                // iflas sayısı
        public int enIleriFatura;        // bir döngüde ödenen en çok fatura
        public bool ozgurluk;            // bütün faturalar bir kez ödendi (son fatura: vergi dairesi)
        public int zafer;                // u126: kaç döngüde "Kazandın!" (büyük hedefler ya da 365. gün)
        public bool[] rozet = new bool[9];
        public bool markaAktarildi;      // eski marka puanları tecrübeye çevrildi mi
        public bool elleIflas;           // u82: elle iflas ilk zorunlu iflastan sonra açılır (Bills Must Be Paid gibi)
        public List<string> album = new List<string>();   // u184: Ustalık albümünde açılan kartlar (iflasta silinmez)
        public List<string> albumGorulen = new List<string>();   // u189: ödül duvarında asılırken gösterilmiş kartlar (yeni kazanılan sallanarak asılır)
        public bool albumGorulenKuruldu;  // u189: eski kayıtta önceden açılmış kartlar görülmüş sayılır (hepsi birden sallanmasın)
        public List<string> albumTarih = new List<string>();   // kartın kazanıldığı gün ("id=yyyy-AA-gg"; ödül duvarındaki belgede yazar; eski kayıtta yok)
    }

    /// <summary>
    /// Tecrübe (Bills Must Be Paid'deki Legacy Points'in karşılığı): döngüler arası kalıcı ilerleme. Faturalara (ve banka taksitlerine)
    /// ödenen her tam 50 € = 1 tecrübe puanı; cepte kalan para sayılmaz. İflas ya da şirket satışı döngüyü bitirir, kazanılan
    /// puan kalıcı olur. Puanlar kurulum ekranında harcanır: tek seferlik rozetler (aşağıda) ve eski marka geliştirmeleri
    /// (sermaye, tanınırlık, kurye ağı, pazarlık, yönetim, hazır sistemler; artık tecrübe puanıyla, bedeli seviyeyle ikiye katlanır).
    /// u98: her kayıt yuvasının kendi dosyasında durur (tecrube_yuva1.json ...); eskiden bütün yuvalara ortak tecrube.json idi. Otomatik testte kapalı (denge testleri karşılaştırılabilir kalsın).
    /// </summary>
    public static class Tecrube
    {
        /// <summary>Bir tecrübe puanı için faturaya ödenmesi gereken (Ft): 50 €.</summary>
        public const long PuanBasina = 20000;

        static string[] _RozetAdlari_d; static int _RozetAdlari_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
        public static string[] RozetAdlari => Dil.Kur(ref _RozetAdlari_d, ref _RozetAdlari_s, () => new string[] {
            Dil.L("Dakik ödeyici"), Dil.L("Erken kuş"), Dil.L("Kart ustası"), Dil.L("Tefecinin dostu"), Dil.L("Şanslı zar"), Dil.L("VIP ağı"), Dil.L("Altın dokunuş"), Dil.L("Sağlam temel"), Dil.L("Hızlı öğrenen")
        });
        public static readonly long[] RozetBedeli = { 75, 150, 300, 200, 500, 800, 2500, 1200, 5000 };
        static string[] _RozetEtkisi_d; static int _RozetEtkisi_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
        public static string[] RozetEtkisi => Dil.Kur(ref _RozetEtkisi_d, ref _RozetEtkisi_s, () => new string[] {
            Dil.L("faturayı erken ödediğin her gün, döngü boyunca kurye hızı +%1 (en çok +%15)"),
            Dil.L("faturayı her 4 gün erken ödeyişte, döngü boyunca sipariş +%2 (en çok +%20)"),
            Dil.L("fatura ödeyince 3 yerine 4 kart arasından seçersin"),
            Dil.L("tefeci faizi %10 → %5, günlük payı yarıya iner"),
            Dil.L("çift ya da hiç kazanma şansı %50 → %55"),
            Dil.L("özel siparişler %50 daha sık gelir"),
            Dil.L("altın siparişin ikramiyesi iki katı"),
            Dil.L("her döngü kasaya ilk haftanın faturasının 4 katı sermaye ile başlar"),
            Dil.L("kazanılan tecrübe puanı +%25"),
        });

        static TecrubeVeri veri;

        // u98: tecrübe kayıt yuvasına bağlı. Her yuvanın kendi dosyası (tecrube_yuva1.json ...): kendi puanı, rozetleri, döngüsü.
        // Yuva silinse ya da iflasla kaydı gitse de o yuvanın tecrübesi kalır. Eski ortak dosya (tecrube.json / miras.json)
        // ilk açılışta 1. yuvaya aktarılır, kendisi yedek olarak durur.
        static int yuva = -1;
        /// <summary>Şu an etkin tecrübe yuvası (oyun içinde SaveSystem.Slot; kurulumda yeni oyunun yuvası).</summary>
        public static int Yuva => yuva >= 0 ? yuva : SaveSystem.Slot;
        static string YuvaDosyasi(int s) => Path.Combine(Application.persistentDataPath, $"tecrube_yuva{s + 1}.json");
        static string Dosya => YuvaDosyasi(Yuva);
        static string OrtakDosya => Path.Combine(Application.persistentDataPath, "tecrube.json");   // u80–u97: bütün yuvalara ortak
        static string EskiDosya => Path.Combine(Application.persistentDataPath, "miras.json");     // u80'deki adı

        /// <summary>Etkin yuvayı değiştir (veri bir sonraki erişimde o yuvanın dosyasından okunur). Marka da aynı yuvaya geçer.</summary>
        public static void YuvayaGec(int s)
        {
            s = Mathf.Clamp(s, 0, SaveSystem.SlotCount - 1);
            if (yuva == s) return;
            yuva = s;
            veri = null;
            Marka.YuvaDegisti();
        }

        /// <summary>
        /// Bir yuvanın tecrübesini etkin yuvayı değiştirmeden oku (kayıtlar ekranı). Dosyası yoksa null; 1. yuva için eski ortak dosyaya da bakar.
        /// </summary>
        public static TecrubeVeri Oku(int s)
        {
            if (s == Yuva && veri != null) return veri;
            try
            {
                string yol = YuvaDosyasi(s);
                if (!File.Exists(yol)) yol = s == 0 ? (File.Exists(OrtakDosya) ? OrtakDosya : File.Exists(EskiDosya) ? EskiDosya : null) : null;
                return yol != null ? JsonUtility.FromJson<TecrubeVeri>(File.ReadAllText(yol)) : null;
            }
            catch (Exception) { return null; }
        }

        /// <summary>
        /// u98: yuvayı sıfırla (kayıtlar ekranında "Sil"): o yuvanın tecrübesi, rozetleri ve marka geliştirmeleri silinir.
        /// Dosya silinmez, boş veriyle yazılır: 1. yuva eski ortak tecrube.json'u yeniden devralmasın.
        /// </summary>
        public static void YuvayiSifirla(int s)
        {
            if (TestModu.Aktif) return;
            s = Mathf.Clamp(s, 0, SaveSystem.SlotCount - 1);
            try
            {
                Directory.CreateDirectory(Application.persistentDataPath);
                File.WriteAllText(YuvaDosyasi(s), JsonUtility.ToJson(new TecrubeVeri { markaAktarildi = true, dongu = 1 }, true));
                Marka.YuvayiSifirla(s);
            }
            catch (Exception e) { Debug.LogWarning("Yuvanın tecrübesi sıfırlanamadı: " + e.Message); }
            if (s == Yuva) { veri = null; Marka.YuvaDegisti(); }
        }

        /// <summary>Etkin yuvanın tecrübesini ve marka geliştirmelerini başka bir yuvaya kopyala (oyun içinde "başka yuvaya kaydet").</summary>
        public static void YuvayaKopyala(int hedef)
        {
            if (TestModu.Aktif) return;
            hedef = Mathf.Clamp(hedef, 0, SaveSystem.SlotCount - 1);
            if (hedef == Yuva) return;
            try
            {
                Directory.CreateDirectory(Application.persistentDataPath);
                File.WriteAllText(YuvaDosyasi(hedef), JsonUtility.ToJson(Veri, true));
                Marka.YuvayaKopyala(hedef);
            }
            catch (Exception e) { Debug.LogWarning("Tecrübe başka yuvaya kopyalanamadı: " + e.Message); }
        }

        public static TecrubeVeri Veri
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
                    // u98: yuva dosyası yok. 1. yuva eski ortak dosyayı devralır; diğer yuvalar sıfırdan başlar.
                    yol = Yuva == 0 ? (File.Exists(OrtakDosya) ? OrtakDosya : File.Exists(EskiDosya) ? EskiDosya : null) : null;
                    aktarildi = yol != null;
                }
                if (yol != null) veri = JsonUtility.FromJson<TecrubeVeri>(File.ReadAllText(yol));
            }
            catch (Exception e) { Debug.LogWarning("Tecrübe dosyası okunamadı: " + e.Message); }
            if (veri == null) veri = new TecrubeVeri();
            if (veri.rozet == null || veri.rozet.Length < RozetAdlari.Length)
            {
                var r = new bool[RozetAdlari.Length];
                if (veri.rozet != null) Array.Copy(veri.rozet, r, Mathf.Min(veri.rozet.Length, r.Length));
                veri.rozet = r;
            }
            if (veri.dongu < 1) veri.dongu = 1;
            if (veri.iflas > 0) veri.elleIflas = true;
            // Eski marka puanları (şirket satışından) tecrübeye çevrilir: 1 marka puanı = 30 tecrübe puanı (bir kez)
            if (!veri.markaAktarildi)
            {
                veri.markaAktarildi = true;
                int mp = Marka.Veri.puan;
                if (mp > 0)
                {
                    veri.puan += mp * 30L;
                    veri.toplamPuan += mp * 30L;
                    Marka.Veri.puan = 0;
                    Marka.KaydetDisaridan();
                }
                Kaydet();
            }
            if (aktarildi) Kaydet();   // u98: 1. yuvanın kendi dosyası oluşsun
        }

        public static void Kaydet()
        {
            if (TestModu.Aktif) return;   // u83: test oyuncunun tecrübesine dokunmaz
            try
            {
                Directory.CreateDirectory(Application.persistentDataPath);
                File.WriteAllText(Dosya, JsonUtility.ToJson(Veri, true));
            }
            catch (Exception e) { Debug.LogWarning("Tecrübe dosyası yazılamadı: " + e.Message); }
        }

        /// <summary>Tecrübe etkin mi: Klasik oyunda, otomatik test dışında.</summary>
        public static bool Etkin => (!TestModu.Aktif || TestModu.FaturaDahil) && Senaryo.Secili == Senaryo.Tur.Klasik;

        public static bool Var(Rozet r) => Etkin && !TestModu.Aktif && Veri.rozet[(int)r];   // testte rozet yok (ilk döngü gibi)

        /// <summary>
        /// Sıfırdan başlangıç (u83, Bills Must Be Paid'in 1 $'la başlaması gibi): Klasik oyunda kredi yok, kasada cep harçlığı
        /// (zorluğa göre ~20–30 €), ilk kurye oyuncunun kendisi. Faturalar ve fiyatlar bu ölçeğe göre küçük başlar.
        /// </summary>
        public static bool Sifirdan => Etkin;
        public const long CepHarcligi = 10000;                        // 25 € taban (Ft): zorluk çarpanıyla Kolay 30, Normal 16, Zor 14 €
        public const long SermayeSifirdan = 40000;                  // Sermaye geliştirmesi: seviye başına 100 €

        public static bool RozetAl(Rozet r)
        {
            var v = Veri;
            int i = (int)r;
            if (v.rozet[i] || v.puan < RozetBedeli[i]) return false;
            v.puan -= RozetBedeli[i];
            v.rozet[i] = true;
            Kaydet();
            return true;
        }

        // ------------------------------------------------------------------ marka geliştirmeleri (tecrübe puanıyla)

        public static long PerkBedeli(MarkaPerk p) => 30L << Marka.Veri.seviye[(int)p];   // 30, 60, 120, 240, 480

        public static bool PerkAl(MarkaPerk p)
        {
            var m = Marka.Veri;
            int lv = m.seviye[(int)p];
            long bedel = PerkBedeli(p);
            if (lv >= Marka.PerkMaks[(int)p] || Veri.puan < bedel) return false;
            Veri.puan -= bedel;
            m.seviye[(int)p] = lv + 1;
            Kaydet();
            Marka.KaydetDisaridan();
            return true;
        }

        // ------------------------------------------------------------------ puan

        /// <summary>Ödenen fatura tutarından kazanılacak puan (tam 50 €'lar; Hızlı öğrenen rozetiyle +%25).</summary>
        public static long PuanFor(long odenen)
        {
            long p = Math.Max(0L, odenen) / PuanBasina;
            if (Var(Rozet.TecrubeZinciri)) p = p * 5 / 4;
            return p;
        }

        /// <summary>Döngü bitti (iflas ya da satış): bu döngüde faturalara ödenenden puan + ek puan kalıcı olur.</summary>
        public static long DonguyuKapat(long odenen, long ekPuan, int odenenFatura, bool iflas)
        {
            var v = Veri;
            long p = PuanFor(odenen) + Math.Max(0L, ekPuan);
            if (iflas) p = (long)Math.Round(p * UstalikAlbumu.IflasTecrubeCarpani);   // u184: Dipten zirveye kartı +%10
            if (TestModu.Aktif) return p;   // u83: testte kalıcı bir şey değişmez
            v.puan += p;
            v.toplamPuan += p;
            v.toplamOdenen += Math.Max(0L, odenen);
            v.enIleriFatura = Mathf.Max(v.enIleriFatura, odenenFatura);
            v.dongu++;
            if (iflas) v.iflas++;
            if (iflas) v.elleIflas = true;
            Kaydet();
            return p;
        }

        /// <summary>u88: iflastan sonra kurulum ekranı rozet panosunu kendiliğinden açar (bir kez). Kayda girmez.</summary>
        public static bool PanoyuAc;

        /// <summary>
        /// u88 (Bills Must Be Paid'deki "Reset points"): alınmış rozetlerin ve marka geliştirmelerinin bedeli geri verilir, hepsi sıfırlanır.
        /// Döndürdüğü: geri gelen puan.
        /// </summary>
        public static long Sifirla()
        {
            var v = Veri;
            long geri = 0;
            for (int i = 0; i < v.rozet.Length && i < RozetBedeli.Length; i++)
                if (v.rozet[i]) { geri += RozetBedeli[i]; v.rozet[i] = false; }
            var m = Marka.Veri;
            for (int p = 0; p < m.seviye.Length; p++)
            {
                for (int lv = 0; lv < m.seviye[p]; lv++) geri += 30L << lv;
                m.seviye[p] = 0;
            }
            v.puan += geri;
            Kaydet();
            Marka.KaydetDisaridan();
            return geri;
        }

        /// <summary>Harcanmış puan (alınmış rozetler + marka geliştirmeleri): panoda gösterilir.</summary>
        public static long Harcanan
        {
            get
            {
                var v = Veri;
                long h = 0;
                for (int i = 0; i < v.rozet.Length && i < RozetBedeli.Length; i++) if (v.rozet[i]) h += RozetBedeli[i];
                var m = Marka.Veri;
                for (int p = 0; p < m.seviye.Length; p++) for (int lv = 0; lv < m.seviye[p]; lv++) h += 30L << lv;
                return h;
            }
        }

        public static string Ozet =>
            Dil.F("{0} tecrübe puanı · {1}. döngü", Veri.puan, Veri.dongu) + (Veri.enIleriFatura > 0 ? Dil.F(" · en iyi döngü {0} fatura", Veri.enIleriFatura) : "");
    }
}
