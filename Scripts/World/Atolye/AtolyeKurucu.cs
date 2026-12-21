using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Bina Atölyesi'nin birleştiricisi (oyun derlemesinde de çalışır; UnityEditor'a bağlı değildir): tasarımdan
    /// (BinaTasarimi: bloklar + arsa süsleri) komşuluk kurallarıyla modüler pastel parçaları seçer ve mesh kurar
    /// (malzemeye göre alt-mesh + kalem çizgileri alt-mesh'i). Oyunda AtolyeUretici, editörde Bina Atölyesi penceresi çağırır.
    ///  • Parçalar ve kullanım türü tablosu: Tools/Blender/pastel_parcalar.py'nin yazdığı Resources/Atolye/pastel_parcalar.json
    ///    (Blender gerekmez). Parça koordinatları model ekseninde (metre, Z yukarı, ön −Y); burada Unity'ye çevrilir
    ///    (x, y, z) → (−x, z, −y).
    ///  • Kurallar pastel_parcalar.py'deki yerlesim() / ic_plan() / _cati() / kenarlar() ile AYNI (karma fonksiyonu dahil):
    ///    birini değiştirince öbürünü de değiştir.
    ///  • Kalem çizgileri: birleşmiş mesh'in sert (iki yüz arası &gt; 25°) ve açık kenarları ince şeritler olarak
    ///    "Pastel_Cizgi" alt-mesh'ine yazılır (KuryeTycoon/PastelCizgi ekranda sabit kalınlığa açar). Aynı düzlemde yan yana
    ///    gelen parçaların ek yerleri çizilmez. Ağaç taçlarının "Pastel_Kabuk" yüzleri de bu alt-mesh'e gider.
    ///  • Malzemeler dosya değildir: "Pastel_&lt;etiket&gt;_&lt;rrggbb&gt;" adıyla çalışırken kurulur ve önbelleğe alınır
    ///    (renk addan; gece ışıkları, mevsim ve kar sistemleri malzemeyi adından tanır).
    ///  • Kütüphane üç dosyadır (10 MB sınırı): pastel_parcalar.json (bina parçaları + tablolar) ile ek dosyalar
    ///    pastel_agac.json ve pastel_cevre.json (<see cref="EkDosyalar"/>); okununca tek listede birleşir.
    ///  • Çevre animasyonu: malzeme adındaki işaret (_Salin_, _Hisir_, _Titrek_, _Saz_, _Dalga_, _Akis_, _Doner_, _Sark_)
    ///    köşenin modunu verir (<see cref="AnimModu"/>). Mod köşe renginin alfasına, yerleşimin sabitleri (taban yüksekliği
    ///    ve faz, bayrak çapası, dönme ekseni) TEXCOORD0.zw'ye yazılır; kalem çizgisi köşeleri de aynı değerleri taşır
    ///    (Resources/Gorsel/CevreAnimasyon.hlsl: yüzey ve çizgi aynı kaymayı hesaplar, çizgi yüzeyden ayrılmaz).
    ///  • Açılan kanatlar (u101, "Yaşayan şehir"): malzeme adında "_Kanat_" olan yüzler kapı / pencere kanadıdır
    ///    (<see cref="AnimKanat"/>); parçanın <see cref="ParcaVeri.kanat"/> alanı hangi köşelerin hangi kanada ait olduğunu ve
    ///    nasıl açıldığını söyler (pastel_parcalar.py: "YAŞAYAN ŞEHİR"). Ayrı nesne yoktur: hareketi köşe gölgelendiricisi
    ///    yapar; kapıları YasayanSehir.KapiAc, pencereleri saat ve hava açar.
    /// </summary>
    public static class AtolyeKurucu
    {
        public const string KutuphaneYol = "Assets/KuryeTycoon/Resources/Atolye/pastel_parcalar.json";
        public const string KutuphaneKaynak = "Atolye/pastel_parcalar";       // Resources yolu (TextAsset)
        // Ağaç / çalı ve çevre parçaları (sokak donatısı, park ve nehir öğeleri) ayrı dosyalarda: tek dosya 10 MB sınırını
        // aşıyordu (pastel_parcalar.py: EK_DOSYA). Ana kütüphane okununca bunlar da okunup parça listelerine eklenir.
        public static readonly string[] EkDosyalar = { "pastel_agac", "pastel_cevre" };
        public const string TasarimKaynak = "Atolye/Tasarimlar";              // Resources klasörü (tasarım JSON'ları)
        public const string CizgiMalzemesi = "Pastel_Cizgi_3a2f3a";
        public const int Apartman = 0, Fachwerk = 1, Tas = 2, Kaide = 3, Merdiven = 4;
        const int CtOto = 0, CtKirma = 1, CtBesik = 2, CtMansart = 3, CtTeras = 4, CtBasamak = 5, CtTestere = 6, CtParapet = 7;
        static readonly string[] TemelTarzAd = { "Boyalı sıva teras (pastel)", "Yarı ahşap (Tudor) ev", "Taş kule", "Taş kaide / teras", "Taş merdiven" };
        /// <summary>Duvar tarzı adları: beş temel tarz + kütüphanedeki Londra üslupları (pastel_parcalar.py: TARZ_AD).</summary>
        public static string[] TarzAd => Kut != null && Kut.tarzAd != null && Kut.tarzAd.Length > 0 ? Kut.tarzAd : TemelTarzAd;
        public static readonly string[] Bolgeler = { "eski", "karma", "kule", "ev", "kampus", "sanayi", "avm", "banliyo", "park", "ciftlik", "villa", "ucra", "c_ev", "c_ahir", "c_ambar", "c_sundurma", "koy" };   // u106: çiftlik avlusu yapıları ve köy evleri

        // ---------------------------------------------------------------- kütüphane (JSON)

        [Serializable] public class AltVeri { public string malzeme; public int[] uc; }
        [Serializable] public class ParcaVeri { public string ad, grup, aciklama, hedef; public bool kucuk; public int sinir; public float[] v; public AltVeri[] alt; public float[] capa; public float[] kanat; }   // sinir: bir iç mekânda en fazla kaç tane (0: varsayılan)
        [Serializable]
        public class TurVeri
        {
            public string ad, etiket, grup, onek, tabela, simge, on, kapi, duvar, cephe, tepe, vurgu, bolge;
            public string yazi;              // u355: "sans" = düz harf takımı (harfs_*), boş = serif
            // türe özgü mimari (v9): boş değilse bina fırçadaki tarzdan bağımsız bu üslupla ve bu renklerle kurulur (TurMimarisi)
            public string uslup, duvarRenk, catiRenk;
            public int tente;
            public string[] aks;
            // iç mekân (zemin kat): kasa hücresinin parçası, öbür hücrelerin parçaları, kapı sütununun dibindeki parça, zemin
            public string icKasa, icArka, zemin;
            public string[] ic;
            public int calisan, kepenk;      // kepenk = 1: dükkân (kepenk, sipariş poşeti, kurye)
            public string[] camYazi;         // u358 (E2): camda yaldız yazı sözcükleri (kapı dışındaki vitrin hücrelerinde sırayla)
            public int bantKat;              // u358 (D6): tabela bandının katı (perakende kutusu: 1)
        }
        [Serializable] public class ZeminTurVeri { public string ad, etiket; }
        /// <summary>
        /// Londra duvar üslubu (pastel_parcalar.py: USLUPLAR; bloğun tarz alanı uslupTaban + sıra). kapi: kapı yüzü ve konutta
        /// her kapiAralik hücrede bir ek kapı; onZemin / zemin: zemin katın ön / öbür yüzleri; onKat1 / kat1: birinci kat;
        /// ust: ikinci kat ve üstü; tavan: sütunun en üst katı; duz: cephe süsünün arkasındaki düz duvar; koseZemin / kose,
        /// kaide, silmeZemin / silme: boşsa konmaz; cati: çatı tarzı "Tarza göre" iken kullanılan tarz.
        /// </summary>
        [Serializable]
        public class UslupVeri
        {
            public string ad, etiket, kapi, duz, kose, koseZemin, kaide, silme, silmeZemin;
            public string[] zemin, onZemin, kat1, onKat1, ust, tavan;
            public int kapiAralik, cati;
        }
        [Serializable]
        public class Kutuphane
        {
            public int surum;
            public string[] tarzAd;          // duvar tarzı adları (temel beş + üsluplar)
            public int uslupTaban = 5;       // bu tarz ve üstü: usluplar[tarz − uslupTaban]
            public UslupVeri[] usluplar;
            public float hucre = 2.8f, kat = 3f;
            // u358 (C1a): yüksek zemin kat (pastel_parcalar.py: ZEMIN_KAT, YUKSEK_ZEMIN_GRUP, YUKSEK_ZEMIN_USLUP; ZeminBoyu)
            public float zeminKat = 3.6f;
            public string[] yuksekZeminGrup, yuksekZeminUslup;
            public int izgara = 5;
            public int icSinir = 6;          // bir iç mekânda aynı mobilyadan en fazla kaç tane (parçada sinir yazmıyorsa)
            public string[] icYedek;         // türün listesi tükenince kullanılan dolgu mobilyaları
            // sahne zemini (Sahne Atölyesi): kademe boyu, dış etek boyu, kaldırım üst kotu, zemin türleri, "sert" türler (istinat duvarı)
            public float kademe = 1.2f, etek = 0.6f, kaldirimZ = 0.12f;
            public ZeminTurVeri[] zeminTur;
            public string[] sertZemin;
            public string[] duvarRenk, catiRenk, vurguRenk, tenteRenk, yaprakRenk, catiTarz;
            public TurVeri[] turler;
            public ParcaVeri[] parcalar, hafifler;
            public ParcaVeri[] uzaklar;      // en uzak görünüm (LOD2): yalnız ağaç ve çalılar
            public int kisRengi = 7;         // bu yaprak rengi önizlemede kışı gösterir (yalnız bilgi; oyunda _PastelKis)
        }

        /// <summary>Ek parça dosyası (pastel_agac.json, pastel_cevre.json): ana kütüphaneyle aynı parça biçimi.</summary>
        [Serializable]
        class CevreKutuphanesi
        {
            public int surum;
            public ParcaVeri[] parcalar, hafifler, uzaklar;
        }

        static string DosyaOku(string dosya, string kaynak)
        {
            string metin = null;
#if UNITY_EDITOR
            // Editörde önce diskten oku: içe aktarma henüz bitmemişken TextAsset eski içeriği verebilir
            try
            {
                string tam = Path.Combine(Application.dataPath, "KuryeTycoon/Resources/Atolye/" + dosya);
                if (File.Exists(tam)) metin = File.ReadAllText(tam);
            }
            catch (Exception) { metin = null; }
#endif
            if (string.IsNullOrEmpty(metin))
            {
                var ta = Resources.Load<TextAsset>(kaynak);
                if (ta != null) metin = ta.text;
            }
            return metin;
        }

        static ParcaVeri[] Birlestir(ParcaVeri[] a, ParcaVeri[] b)
        {
            if (b == null || b.Length == 0) return a;
            if (a == null || a.Length == 0) return b;
            var l = new List<ParcaVeri>(a.Length + b.Length);
            l.AddRange(a); l.AddRange(b);
            return l.ToArray();
        }

        static Kutuphane kut;
        static Dictionary<string, ParcaVeri> parca, hafif, uzak;
        static Dictionary<string, TurVeri> tur;
        static readonly TurVeri BosTur = new TurVeri { ad = "konut", etiket = "Konut", grup = "Konut", onek = "Bolge", bolge = "eski", zemin = "ic_zemin_ahsap" };

        public static Kutuphane Kut
        {
            get
            {
                if (kut == null) Yukle();
                return kut;
            }
        }

        public static float Hucre => Kut != null ? Kut.hucre : 2.8f;
        public static float KatBoyu => Kut != null ? Kut.kat : 3f;
        public static int Izgara => Kut != null ? Kut.izgara : 5;

        /// <summary>Parça kütüphanesini (yeniden) okur. Dosya yoksa, bozuksa ya da eski sürümse false.</summary>
        public static bool Yukle()
        {
            kut = null;
            parca = new Dictionary<string, ParcaVeri>();
            hafif = new Dictionary<string, ParcaVeri>();
            uzak = new Dictionary<string, ParcaVeri>();
            tur = new Dictionary<string, TurVeri>();
            string metin = DosyaOku("pastel_parcalar.json", KutuphaneKaynak);
            if (string.IsNullOrEmpty(metin))
            {
                Debug.LogError("Bina Atölyesi: parça kütüphanesi yok: " + KutuphaneYol + " (python3 Tools/Blender/pastel_parcalar.py --json)");
                return false;
            }
            Kutuphane k;
            try { k = JsonUtility.FromJson<Kutuphane>(metin); }
            catch (Exception ex) { Debug.LogError("Bina Atölyesi: parça kütüphanesi okunamadı: " + ex.Message); return false; }
            if (k == null || k.parcalar == null || k.parcalar.Length == 0 || k.surum < 6 || k.turler == null || k.yaprakRenk == null || k.tenteRenk == null)
            {
                Debug.LogError("Bina Atölyesi: parça kütüphanesi eski ya da eksik (sürüm 6 gerekli). python3 Tools/Blender/pastel_parcalar.py --json");
                return false;
            }
            // Ağaçlar ve çevre parçaları ek dosyalarda (sürüm 6): ana listelere eklenir, geri kalan kod tek kütüphane görür
            foreach (string ek in EkDosyalar)
            {
                string ekMetin = DosyaOku(ek + ".json", "Atolye/" + ek);
                if (string.IsNullOrEmpty(ekMetin))
                {
                    Debug.LogError("Bina Atölyesi: parça dosyası yok: Assets/KuryeTycoon/Resources/Atolye/" + ek + ".json (python3 Tools/Blender/pastel_parcalar.py --json). Ağaçlar / donatılar kurulamaz.");
                    continue;
                }
                try
                {
                    var cv = JsonUtility.FromJson<CevreKutuphanesi>(ekMetin);
                    if (cv != null)
                    {
                        k.parcalar = Birlestir(k.parcalar, cv.parcalar);
                        k.hafifler = Birlestir(k.hafifler, cv.hafifler);
                        k.uzaklar = Birlestir(k.uzaklar, cv.uzaklar);
                    }
                }
                catch (Exception ex) { Debug.LogError("Bina Atölyesi: " + ek + ".json okunamadı: " + ex.Message); }
            }
            foreach (var p in k.parcalar) parca[p.ad] = p;
            if (k.hafifler != null) foreach (var p in k.hafifler) hafif[p.ad] = p;
            if (k.uzaklar != null) foreach (var p in k.uzaklar) uzak[p.ad] = p;
            foreach (var t in k.turler) tur[t.ad] = t;
            kut = k;
            // u144: önbellek imzası: kütüphane değişince binaların önbelleği geçersiz olur (AtolyeOnbellek)
            var imza = new System.Text.StringBuilder(AtolyeOnbellek.Ozet(metin));
            foreach (string ek in EkDosyalar) imza.Append('_').Append(AtolyeOnbellek.Ozet(DosyaOku(ek + ".json", "Atolye/" + ek)));
            KutImza = imza.ToString();
            return true;
        }

        /// <summary>
        /// "#rgb", "#rgba", "#rrggbb", "#rrggbbaa" → renk. Saf C#: binalar arka plan iş parçacığında kurulurken de çalışır (u72).
        /// Başka biçim (ör. renk adı) yalnız ana iş parçacığında ColorUtility'ye sorulur; olmazsa beyaz.
        /// </summary>
        public static Color Renk(string hex)
        {
            if (HexOku(hex, out var c)) return c;
            if (AnaIsParcacigi && ColorUtility.TryParseHtmlString(hex, out var c2)) return c2;
            return Color.white;
        }

        static int anaIsParcacigi = -1;
        /// <summary>Ana iş parçacığında mı (oyun başında kaydedilir; editörde oyun dışında hep evet).</summary>
        public static bool AnaIsParcacigi => anaIsParcacigi < 0 || System.Threading.Thread.CurrentThread.ManagedThreadId == anaIsParcacigi;

        static bool HexOku(string s, out Color32 c)
        {
            c = new Color32(255, 255, 255, 255);
            if (string.IsNullOrEmpty(s) || s[0] != '#') return false;
            int n = s.Length - 1;
            if (n != 3 && n != 4 && n != 6 && n != 8) return false;
            uint v = 0;
            for (int i = 1; i < s.Length; i++)
            {
                char ch = s[i];
                int d = ch >= '0' && ch <= '9' ? ch - '0' : ch >= 'a' && ch <= 'f' ? ch - 'a' + 10 : ch >= 'A' && ch <= 'F' ? ch - 'A' + 10 : -1;
                if (d < 0) return false;
                v = (v << 4) | (uint)d;
            }
            if (n <= 4)
            {
                // kısa biçim: her hane iki kez (#abc = #aabbcc)
                uint a = n == 4 ? v & 15 : 15u;
                uint k = n == 4 ? v >> 4 : v;
                c = new Color32((byte)(((k >> 8) & 15) * 17), (byte)(((k >> 4) & 15) * 17), (byte)((k & 15) * 17), (byte)(a * 17));
            }
            else
            {
                uint a = n == 8 ? v & 255 : 255u;
                uint k = n == 8 ? v >> 8 : v;
                c = new Color32((byte)((k >> 16) & 255), (byte)((k >> 8) & 255), (byte)(k & 255), (byte)a);
            }
            return true;
        }

        public static TurVeri TurBul(BinaTasarimi t)
        {
            if (Kut == null) return BosTur;
            string ad = !string.IsNullOrEmpty(t.tur) ? t.tur : t.dukkan ? "dukkan" : "konut";
            return tur.TryGetValue(ad, out var v) ? v : tur.TryGetValue("konut", out v) ? v : BosTur;
        }

        /// <summary>u144: kütüphanenin imzası (içeriğinin özeti; AtolyeOnbellek anahtarına girer).</summary>
        public static string KutImza = "";

        /// <summary>u144: türü adıyla bulur (önbellekten okunan binalar için; bulunamazsa konut). İş parçacığından okunabilir.</summary>
        public static TurVeri TurAdla(string ad)
        {
            if (Kut == null) return BosTur;
            return ad != null && tur.TryGetValue(ad, out var v) ? v : tur.TryGetValue("konut", out v) ? v : BosTur;
        }

        public static ParcaVeri ParcaBul(string ad) => Kut != null && ad != null && parca.TryGetValue(ad, out var p) ? p : null;

        /// <summary>Prefab adının başı: türün öneki ("Bolge" ise Bolge_&lt;bölge&gt;).</summary>
        public static string Onek(BinaTasarimi t)
        {
            var tv = TurBul(t);
            if (Bos(tv.onek) || tv.onek == "Bolge")
                return "Bolge_" + (Array.IndexOf(Bolgeler, t.bolge) >= 0 ? t.bolge : "eski");
            return tv.onek;
        }

        static bool Bos(string s) => string.IsNullOrEmpty(s);
        static bool Bos(string[] l) => l == null || l.Length == 0;

        /// <summary>Tarzın Londra üslubu (tabloda yoksa null: eski tarzlar). pastel_parcalar.py: uslup.</summary>
        static UslupVeri Uslup(int tarz)
        {
            var kt = Kut;
            if (kt == null || kt.usluplar == null) return null;
            int i = tarz - kt.uslupTaban;
            return i >= 0 && i < kt.usluplar.Length ? kt.usluplar[i] : null;
        }

        /// <summary>
        /// Türün kendi mimarisi varsa (turler[].uslup) bloğun duvar tarzı o üsluba, çatı tarzı "Tarza göre"ye döner: fabrika,
        /// market, hastane, okul ... fırçada hangi tarz seçilmiş olursa olsun kendi binası olur. Taş kaide ve merdiven değişmez.
        /// Blok bir struct: tasarımın kendisi değişmez, yalnız kurulan model. pastel_parcalar.py: tur_mimarisi.
        /// </summary>
        static BinaTasarimi.Blok TurMimarisi(BinaTasarimi.Blok b, TurVeri T)
        {
            var kt = Kut;
            if (T == null || Bos(T.uslup) || b.tarz == Kaide || b.tarz == Merdiven || kt == null || kt.usluplar == null) return b;
            for (int i = 0; i < kt.usluplar.Length; i++)
                if (kt.usluplar[i].ad == T.uslup) { b.tarz = kt.uslupTaban + i; b.ct = 0; return b; }
            return b;
        }

        /// <summary>İçi olan, kapı alabilen gövde tarzı mı (kaide ve merdiven değil). pastel_parcalar.py: govdeli.</summary>
        static bool Govdeli(int tarz) => tarz == Apartman || tarz == Fachwerk || tarz == Tas || Uslup(tarz) != null;

        /// <summary>
        /// u358 (C1a): tasarımın zemin kat yüksekliği (pastel_parcalar.py: zemin_boyu ile AYNI). Zeminde en az iki gövdeli hücre varsa
        /// ve tür yüksek zeminli gruptansa (dükkân, market, simge, kamu) ya da zemindeki bir blok Georgian / Victorian / Londra
        /// üslubundaysa kütüphanenin zeminKat'ı (3,6 m), değilse kat (3 m). Bloklar TurMimarisi uygulanmış.
        /// </summary>
        static float ZeminBoyu(TurVeri T, IEnumerable<BinaTasarimi.Blok> bloklar)
        {
            var kt = Kut;
            float kat = KatBoyu, zk = kt != null && kt.zeminKat > 0f ? kt.zeminKat : 3.6f;
            int n = 0;
            bool uslupVar = false;
            foreach (var b in bloklar)
            {
                if (b.k != 0 || !Govdeli(b.tarz)) continue;
                n++;
                var U = Uslup(b.tarz);
                if (U != null && kt != null && kt.yuksekZeminUslup != null && Array.IndexOf(kt.yuksekZeminUslup, U.ad) >= 0) uslupVar = true;
            }
            if (n < 2) return kat;
            if (kt != null && kt.yuksekZeminGrup != null && T != null && Array.IndexOf(kt.yuksekZeminGrup, T.grup) >= 0) return zk;
            return uslupVar ? zk : kat;
        }

        /// <summary>Tasarım JSON'undan (pastel_parcalar.py --ornekler ya da atölye penceresi) tasarım nesnesi. Bozuksa null.</summary>
        public static BinaTasarimi TasarimOku(string json)
        {
            if (Bos(json)) return null;
            var t = ScriptableObject.CreateInstance<BinaTasarimi>();
            t.hideFlags = HideFlags.HideAndDontSave;
            try { JsonUtility.FromJsonOverwrite(json, t); }
            catch (Exception ex)
            {
                Debug.LogWarning("Bina Atölyesi: tasarım okunamadı: " + ex.Message);
                UnityEngine.Object.DestroyImmediate(t);
                return null;
            }
            if (t.bloklar == null) t.bloklar = new List<BinaTasarimi.Blok>();
            if (t.susler == null) t.susler = new List<BinaTasarimi.Sus>();
            if (t.tur == null) t.tur = "";
            if (t.tabela == null) t.tabela = "";
            if (t.parsel == null) t.parsel = "";
            t.ad = TemizAd(t.ad);
            return t;
        }

        /// <summary>Dosya ve model adı için: küçük harf, rakam ve alt çizgi.</summary>
        public static string TemizAd(string s)
        {
            var sb = new System.Text.StringBuilder();
            foreach (char c in (s ?? "").Trim().ToLowerInvariant())
                sb.Append((c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') ? c : '_');
            return sb.Length == 0 ? "bina" : sb.ToString();
        }

        /// <summary>Oyundaki model adı: &lt;önek&gt;_atolye_&lt;ad&gt; (City3D havuzları ada bakar).</summary>
        public static string ModelAdi(BinaTasarimi t) => Onek(t) + "_atolye_" + TemizAd(t.ad);

        // ---------------------------------------------------------------- kurallar (pastel_parcalar.py: yerlesim)

        // Y, y, a, m: yaprağın dört tonu (orta, koyu, açık sarımsı, gölge yanı); k: taç dış hattı
        // g (v9): taç içinin derin gölgesi (yaprak sürgünlerinin altındaki dolu kütle)
        class Renkler { public string D, d, C, c, K, T, Y, y, a, m, k, g; }

        struct Yer
        {
            public string ad;
            public float cx, cy, z, zs, olcek, aci;
            public int don;
            public Vector2 kay;
            public Renkler r;
            public string grup;      // prefabdaki ayrı çocuk: Govde, Cati, Duvar_On/Sag/Arka/Sol, Ic, Ampul, Poset, Kepenk
            public int cam;          // pencere ışık grubu (0–2): Pastel_Cam_, Pastel_Cam2_, Pastel_Cam3_
        }

        struct Cokgen { public Vector3[] p; public string mat; public Vector3 n; public string grup; }
        struct KutuVeri { public float x0, x1, y0, y1, z0, z1; public string mat; public string grup; }

        public static readonly string[] DuvarGrup = { "Duvar_On", "Duvar_Sag", "Duvar_Arka", "Duvar_Sol" };
        static bool GizliGrup(string g) => g == "Ic" || g == "Ampul" || g == "Poset" || g == "Kepenk";

        /// <summary>Zemin katın iç yerleşimi (pastel_parcalar.py: ic_plan). Hücreler (x, y) ızgara koordinatında.</summary>
        public class IcPlani
        {
            public List<Vector2Int> hucreler = new List<Vector2Int>();
            public HashSet<Vector2Int> gecit = new HashSet<Vector2Int>();
            public Dictionary<Vector2Int, string> mobilya = new Dictionary<Vector2Int, string>();
            public bool kasaVar;
            public Vector2Int kasa, kapi;
            // u101: konut sırasındaki ek kapıların hücreleri ve ana kapının eşik kotu (basamaklı kapılarda > 0; model metresi)
            public List<Vector2Int> ekKapilar = new List<Vector2Int>();
            public float esikZ;
            // u358 (C1a): binanın zemin kat yüksekliği (model metresi; iç mekân tavanı, kepenk kökü bununla ölçeklenir)
            public float zeminKat = 3f;
        }

        static readonly Vector2Int[] Yon = { new Vector2Int(0, -1), new Vector2Int(1, 0), new Vector2Int(0, 1), new Vector2Int(-1, 0) };
        static readonly string[] AptUst = { "duvar_pencere", "duvar_pencere", "duvar_cift", "duvar_kemerli", "duvar_saksi", "duvar_panjur", "duvar_dar", "duvar_balkon", "duvar_duz", "duvar_pencere",
                                            "duvar_alinlik", "duvar_panjur_kapali", "duvar_stor" };
        static readonly string[] DuzVaryantlar = { "duvar_duz_tugla", "duvar_duz_kutu" };
        /// <summary>
        /// Kalem çizgisi (pastel_parcalar.py: EN_KISA, KALIN_BOY, KALIN, INCE): kısa kenar çizilmez; 1,35 m ve uzun kenarlar
        /// (bina köşesi, saçak, mahya, kat çizgisi) × 1,0, ayrıntı kenarları × 0,45 (v6: inceldi). "Pastel_Iz_" malzemeli
        /// yüzeyler (tuğla / arduvaz sırası izi, cam kayıtları, korkuluk çubukları) hiç kontur almaz.
        /// </summary>
        const float EnKisa = 0.13f, KalinBoy = 1.35f, Kalin = 1f, Ince = 0.45f;

        /// <summary>Düz apartman duvarının varyantı (altıda bir tuğla yamalı, altıda bir klimalı / kutulu). pastel_parcalar.py: duz_varyant.</summary>
        static string DuzVaryant(int x, int y, int i, int k, int tohum)
        {
            int v = Sec(Karma(x * 4 + i, y, k, tohum + 61), 6);
            string ad = v < DuzVaryantlar.Length ? DuzVaryantlar[v] : "duvar_duz";
            return parca != null && parca.ContainsKey(ad) ? ad : "duvar_duz";
        }
        static readonly string[] FwUst = { "fachwerk_pencere", "fachwerk_capraz", "fachwerk_saksi", "fachwerk_x", "fachwerk_pencere" };
        static readonly string[] TasUst = { "tas_duvar", "tas_mazgal", "tas_kemerli", "tas_duvar" };
        static readonly HashSet<string> SaksiAlir = new HashSet<string> { "duvar_pencere", "duvar_cift", "duvar_panjur", "duvar_panjur_kapali" };
        static readonly HashSet<string> CatiKarolari = new HashSet<string> { "cati_duz", "cati_egim", "cati_kose", "cati_vadi", "cati_semer" };
        static readonly float[] HKirma = { 0f, 0.85f, 1.7f, 2.55f, 3.4f }, HBesik = { 0f, 1.25f, 2.5f, 3.75f, 5f }, HMansart = { 0f, 2f, 2.45f, 2.9f, 3.35f },
                                  HParapet = { 0f, 1.3f, 1.6f, 1.9f, 2.2f };
        const string Silme = "Pastel_Silme_fbf7ee";

        static uint Karma(int a, int b, int c, int d)
        {
            unchecked
            {
                uint h = (uint)(a * 73856093) ^ (uint)(b * 19349663) ^ (uint)(c * 83492791) ^ ((uint)d * 2654435761u);
                h ^= h >> 13;
                h *= 0x5bd1e995u;
                h ^= h >> 15;
                return h;
            }
        }

        static int Sec(uint h, int n) => (int)(h % (uint)n);
        static int Mod(int v, int n) => ((v % n) + n) % n;
        /// <summary>Tabana yuvarlayan ikiye bölme (Python'daki // 2).</summary>
        static int Yari(int v) => v >= 0 ? v / 2 : -((1 - v) / 2);

        static string Koyu(string hex, float f)
        {
            Color32 c = Renk(hex);
            return "#" + ((int)(c.r * f)).ToString("x2") + ((int)(c.g * f)).ToString("x2") + ((int)(c.b * f)).ToString("x2");
        }

        /// <summary>İki rengin karışımı (t = 0 → h1, 1 → h2). pastel_parcalar.py: karis.</summary>
        static string Karis(string h1, string h2, float t)
        {
            Color32 p = Renk(h1), q = Renk(h2);
            return "#" + ((int)(p.r * (1f - t) + q.r * t)).ToString("x2") + ((int)(p.g * (1f - t) + q.g * t)).ToString("x2") + ((int)(p.b * (1f - t) + q.b * t)).ToString("x2");
        }

        /// <summary>
        /// Yaprak renginden açık (ışık) ve gölge yanı tonları (pastel_parcalar.py: yaprak_tonlari): yeşilde gölge mavimsi,
        /// sonbahar gibi sıcak renkte kızıl (aynı ağaçta sarı-turuncu-kızıl karışır).
        /// </summary>
        static void YaprakTonlari(string yp, out string acik, out string golge, out string derin)
        {
            Color32 c = Renk(yp);
            bool sicak = c.r > c.g;
            acik = Karis(yp, "#f6ecaa", 0.32f);
            golge = sicak ? Karis(Koyu(yp, 0.92f), "#c0503a", 0.42f) : Karis(Koyu(yp, 0.9f), "#5f8fa8", 0.24f);
            derin = sicak ? Karis(Koyu(yp, 0.74f), "#7a3a30", 0.3f) : Karis(Koyu(yp, 0.74f), "#3f6f78", 0.3f);
        }

        /// <summary>Kalem çizgisi rengi: yüzey renginin koyusu, sıcak mor-kahveye kaydırılmış; v6'da daha açık (siyaha yakın değil).</summary>
        static Color32 CizgiRengi(Color32 c)
        {
            return new Color32((byte)(c.r * 0.33f + 0.17f * 255f), (byte)(c.g * 0.33f + 0.14f * 255f), (byte)(c.b * 0.33f + 0.18f * 255f), 255);
        }

        static string CizgiRengiHex(string hex)
        {
            Color32 c = CizgiRengi(Renk(hex));
            return "#" + c.r.ToString("x2") + c.g.ToString("x2") + c.b.ToString("x2");
        }

        // u344: harflerin yazı tipindeki genişliği (büyük harf yüksekliği 7 birim). pastel_parcalar.py: HARF_ADIM, HARF_ARA, HARF_BOSLUK.
        const float HarfAra = 0.9f, HarfBosluk = 2.6f;
        static readonly Dictionary<char, float> HarfAdimTablo = new Dictionary<char, float>
        {
            {'&', 7.73f}, {'\'', 1.37f}, {'-', 2.88f}, {'.', 1.91f}, {'/', 3.62f}, {'0', 6.07f}, {'1', 3.82f}, {'2', 5.26f},
            {'3', 5.58f}, {'4', 5.89f}, {'5', 5.37f}, {'6', 5.61f}, {'7', 5.01f}, {'8', 5.74f}, {'9', 5.61f}, {'A', 7.77f},
            {'B', 6.78f}, {'C', 6.32f}, {'D', 7.6f}, {'E', 6.45f}, {'F', 5.94f}, {'G', 7.48f}, {'H', 8.27f}, {'I', 3.51f},
            {'J', 5.63f}, {'K', 7.6f}, {'L', 6.26f}, {'M', 9.7f}, {'N', 8.23f}, {'O', 7.35f}, {'P', 6.31f}, {'Q', 7.35f},
            {'R', 7.21f}, {'S', 5.45f}, {'T', 6.64f}, {'U', 7.79f}, {'V', 8.12f}, {'W', 10f}, {'X', 8.03f}, {'Y', 7.73f},
            {'Z', 6.25f},
        };

        // u355: düz harf takımı (Montserrat Bold). pastel_parcalar.py: HARF_ADIM_SANS.
        static readonly Dictionary<char, float> HarfAdimSans = new Dictionary<char, float>
        {
            {'&', 6.7f}, {'\'', 1.33f}, {'-', 2.83f}, {'.', 1.95f}, {'/', 4.69f}, {'0', 6.0f}, {'1', 3.02f}, {'2', 5.61f},
            {'3', 5.57f}, {'4', 6.49f}, {'5', 5.57f}, {'6', 5.78f}, {'7', 5.61f}, {'8', 5.89f}, {'9', 5.78f}, {'A', 7.85f},
            {'B', 6.42f}, {'C', 6.68f}, {'D', 7.04f}, {'E', 5.42f}, {'F', 5.29f}, {'G', 6.77f}, {'H', 6.42f}, {'I', 1.62f},
            {'J', 4.81f}, {'K', 6.68f}, {'L', 5.13f}, {'M', 7.89f}, {'N', 6.42f}, {'O', 7.65f}, {'P', 6.07f}, {'Q', 8.01f},
            {'R', 6.2f}, {'S', 5.82f}, {'T', 6.1f}, {'U', 6.34f}, {'V', 7.65f}, {'W', 10f}, {'X', 7.07f}, {'Y', 7.05f},
            {'Z', 6.12f},
        };

        static float HarfAdim(char ch, bool sans = false)
        {
            return (sans ? HarfAdimSans : HarfAdimTablo).TryGetValue(char.ToUpperInvariant(ch), out float a) ? a : HarfBosluk;
        }

        static readonly HashSet<string> YuksekKapi = new HashSet<string> { "gt_kapi", "s_kapi", "rp_giris" };   // u345: pastel_parcalar.py: YUKSEK_KAPI (u358: perakende cam girişi)
        // u358 (E2): saçak harfi (pastel_parcalar.py: SACAK_YAZI): kapı parçası → harflerin saçak ön kenarından uzaklığı, saçak üstü kotu, en geniş satır
        static readonly Dictionary<string, (float oOn, float zUst, float gen)> SacakYazi = new Dictionary<string, (float, float, float)>
        {
            { "ck_giris", (1.3f, 2.48f, 2.3f) },
        };
        // u358 (E2): camda yaldız yazı (pastel_parcalar.py: CAM_YAZI_YUZ): vitrin parçası → cam dış yüzü (kay y = −A + oCam), yazı ortası z, orta camın u'su, en geniş sözcük
        static readonly Dictionary<string, (float oCam, float zOrta, float uOrta, float gen)> CamYaziYuz = new Dictionary<string, (float, float, float, float)>
        {
            { "vitrin", (0.115f, 1.2f, 1.4f, 0.74f) },
            { "pub_cephe", (-0.022f, 1.3f, 1.4f, 0.74f) },
        };
        // u361: saçak alın tahtasına asılı tabela (pastel_parcalar.py: ASILI_TABELA): kapı parçası → bant yerine konan pano parçası,
        // yazının düşey kaydırması (pano ortası 2,66; bantta 2,54), dışa kaydırması (pano ön yüzü o 0,30; bantta 0,13)
        static readonly Dictionary<string, (string pano, float dz, float dOn)> AsiliTabela = new Dictionary<string, (string, float, float)>
        {
            { "kiosk_kapak", ("kiosk_tabela", 0.12f, 0.17f) },
        };
        // u361: alan korkuluğu eşi (pastel_parcalar.py: KORKULUK_EK, korkuluk_ayir): zemin kat parçasının kaldırım korkuluğu ayrı
        // parçadır ("<parça>__korkuluk"); zemin katta aynı yere ölçeksiz konur (korkuluk ~1,05 m sabit, zemin kat 3,6 m olsa da)
        const string KorkulukEk = "__korkuluk";
        /// <summary>u361: oluk parçasının adı (uçların L çatının iç köşesinde olup olmadığına göre). pastel_parcalar.py: oluk_parca.</summary>
        static string OlukParca(bool ic0, bool ic1) => ic0 ? (ic1 ? "oluk_ic_iki" : "oluk_ic") : (ic1 ? "oluk_ic_son" : "oluk");

        // u354 (D2): bina başına üç tente boyundan biri. pastel_parcalar.py: tente_parca.
        static string TenteParca(int tohum)
        {
            string ad = (Karma(tohum, 7, 7, 7) % 3) switch { 0u => "tente", 1u => "tente_kisa", _ => "tente_uzun" };
            return parca != null && parca.ContainsKey(ad) ? ad : "tente";
        }

        static float SatirGenislik(string m, bool sans = false)
        {
            float t = -HarfAra;
            foreach (char ch in m) t += HarfAdim(ch, sans) + HarfAra;
            return t;
        }

        /// <summary>Bant tabela yazısının satırları (satır, piksel boyu, satır ortası z). pastel_parcalar.py: tabela_dizgi.</summary>
        static List<(string, float, float)> TabelaDizgi(string metin, float gen, bool sans = false)
        {
            float px = Mathf.Min(0.038f, gen / Mathf.Max(SatirGenislik(metin, sans), 1f));
            if (px >= 0.024f || metin.IndexOf(' ') < 0) return new List<(string, float, float)> { (metin, px, 2.54f) };
            float orta = metin.Length / 2f;
            int bol = -1;
            for (int i = 0; i < metin.Length; i++)
                if (metin[i] == ' ' && (bol < 0 || Mathf.Abs(i - orta) < Mathf.Abs(bol - orta))) bol = i;
            string a = metin.Substring(0, bol), b = metin.Substring(bol + 1);
            px = Mathf.Min(0.024f, gen / Mathf.Max(Mathf.Max(SatirGenislik(a, sans), SatirGenislik(b, sans)), 1f));
            return new List<(string, float, float)> { (a, px, 2.655f), (b, px, 2.425f) };
        }

        /// <summary>Karakterin harf parçası (boşluk ve bilinmeyenler için null). pastel_parcalar.py: harf_adi.</summary>
        static string HarfAdi(char ch, bool sans = false)
        {
            string on = sans ? "harfs_" : "harf_";     // u355: düz harf takımı
            ch = char.ToUpperInvariant(ch);
            switch (ch)
            {
                case '&': return on + "ve";
                case '\'': return on + "kesme";
                case '-': return on + "tire";
                case '/': return on + "bolu";
                case '.': return on + "nokta";
            }
            if ((ch >= 'A' && ch <= 'Z') || (ch >= '0' && ch <= '9')) return on + char.ToLowerInvariant(ch);
            return null;
        }

        class Durum
        {
            public BinaTasarimi t;
            public TurVeri T;
            public Dictionary<Vector3Int, BinaTasarimi.Blok> blok = new Dictionary<Vector3Int, BinaTasarimi.Blok>();
            public List<Yer> yerler = new List<Yer>();
            public List<Cokgen> cokgenler = new List<Cokgen>();
            public List<KutuVeri> kutular = new List<KutuVeri>();
            public IcPlani plan = new IcPlani();
            public List<Vector2Int> ekKapilar = new List<Vector2Int>();   // u101
            public string kapiParca;                                      // u101: ana kapı yüzüne konan parça
            public string zorlaGrup;
            public float kat = 3f;
            public float zemin = 3f, ozk = 1f;                             // u358 (C1a): zemin kat yüksekliği ve zemin kat parçalarının düşey ölçeği
            public List<BinaTasarimi.Sus> susler;                          // u124: tasarımın süsleri + parsel düzeni

            /// <summary>k. katın taban kotu (zemin kat <see cref="zemin"/> boyunda, üstü kat). pastel_parcalar.py: kat_z.</summary>
            public float KatZ(int k) => k <= 0 ? 0f : zemin + (k - 1) * kat;
            /// <summary>Zemin katta kok yüksekliğindeki noktanın ölçekli kattaki yeri ile asıl yeri arasındaki fark (ölçeklenmeyen parçalar). pastel_parcalar.py: kaldir.</summary>
            public float Kaldir(float kok) => kok * (ozk - 1f);

            public bool Var(int x, int y, int k) => blok.ContainsKey(new Vector3Int(x, y, k));
            public bool Dolu(int x, int y, int k) => blok.TryGetValue(new Vector3Int(x, y, k), out var b) && b.tarz != Merdiven;

            public bool OnAcik(int x, int y)
            {
                return blok.TryGetValue(new Vector3Int(x, y, 0), out var b) && Govdeli(b.tarz) && !Dolu(x, y - 1, 0);
            }

            public Renkler RenkleriAl(int renk, int cati, int yaprak)
            {
                var kt = Kut;
                string dv = !Bos(T.duvarRenk) ? T.duvarRenk : kt.duvarRenk[Mod(renk, kt.duvarRenk.Length)];
                string ct = !Bos(T.catiRenk) ? T.catiRenk : kt.catiRenk[Mod(cati, kt.catiRenk.Length)];
                string vr = !Bos(t.vurgu) ? t.vurgu : !Bos(T.vurgu) ? T.vurgu : kt.vurguRenk[Sec(Karma(t.tohum, renk, cati, 7), kt.vurguRenk.Length)];
                string yp = kt.yaprakRenk[Mod(yaprak, kt.yaprakRenk.Length)];
                YaprakTonlari(yp, out string acik, out string golge, out string derin);
                return new Renkler
                {
                    D = dv, d = Koyu(dv, 0.9f), C = ct, c = Koyu(ct, 0.86f), K = vr, T = kt.tenteRenk[Mod(t.tente, kt.tenteRenk.Length)],
                    Y = yp, y = Koyu(yp, 0.88f), a = acik, m = golge, k = CizgiRengiHex(yp), g = derin,
                };
            }

            public Renkler RenkleriAl(BinaTasarimi.Blok b) => RenkleriAl(b.renk, b.cati, 0);

            /// <summary>grup verilmezse birinci kat ve üstü "Cati" (kamera yaklaşınca kalkan parça), zemin "Govde".</summary>
            public void Koy(string ad, int x, int y, float z, int don, Renkler r, float zs = 1f, float kx = 0f, float ky = 0f, float olcek = 1f, string grup = null)
            {
                float cx = (x - (Izgara - 1) * 0.5f) * Hucre, cy = (y - (Izgara - 1) * 0.5f) * Hucre;
                if (grup == null) grup = zorlaGrup ?? (z >= kat - 0.01f ? "Cati" : "Govde");
                int cam = Sec(Karma(x * 4 + Mod(don, 4), y, Mathf.RoundToInt(z / kat), t.tohum + 41), 3);
                yerler.Add(new Yer
                {
                    ad = ad, cx = cx, cy = cy, z = z, don = Mod(don, 4), zs = zs, kay = new Vector2(kx, ky), r = r, olcek = olcek, aci = 0f,
                    grup = grup, cam = cam,
                });
            }
        }

        /// <summary>
        /// İç yerleşim (pastel_parcalar.py: ic_plan ile AYNI). Mobilyaların hepsi öne (−Y) bakar ve hücrenin arka yarısında
        /// durur: her sıranın ön yarısı yürüme koridorudur. Kapı sütunu boş "geçit"tir; koridorlardan ulaşılamayan hücre kalırsa
        /// önündeki hücre de geçit olur (blok şekli ne olursa olsun kapıdan her hücreye yol açık).
        /// </summary>
        static IcPlani IcPlan(Durum s, bool kapiVar, int kx, int ky)
        {
            var plan = new IcPlani();
            var Z = new List<Vector2Int>();
            foreach (var b in s.blok.Values)
                if (b.k == 0 && Govdeli(b.tarz)) Z.Add(new Vector2Int(b.x, b.y));
            if (!kapiVar || Z.Count == 0) return plan;
            Z.Sort((p, q) => p.x != q.x ? p.x.CompareTo(q.x) : p.y.CompareTo(q.y));
            var zs = new HashSet<Vector2Int>(Z);
            plan.hucreler = Z;
            plan.kapi = new Vector2Int(kx, ky);
            var kolon = new List<Vector2Int>();
            for (int y = ky; zs.Contains(new Vector2Int(kx, y)); y++) kolon.Add(new Vector2Int(kx, y));
            var E = plan.gecit;
            for (int i = 0; i + 1 < kolon.Count; i++) E.Add(kolon[i]);
            while (true)
            {
                var R = Erisim(zs, E, plan.kapi);
                if (R.Count == zs.Count) break;
                bool bulundu = false;
                var ek = new Vector2Int();
                foreach (var u in Z)
                {
                    if (R.Contains(u)) continue;
                    var on = new Vector2Int(u.x, u.y - 1);
                    if (R.Contains(on)) { ek = on; bulundu = true; break; }                       // öndeki hücre geçit olur
                    if (R.Contains(new Vector2Int(u.x, u.y + 1))) { ek = u; bulundu = true; break; }
                }
                if (!bulundu) break;                                                             // yalnız çaprazdan bağlı parça
                E.Add(ek);
            }
            var T = s.T;
            var son = kolon[kolon.Count - 1];
            // Aynı mobilyadan en fazla "sinir" tane: dolunca listedeki sıradakine, o da dolunca yedeklere geçilir
            var say = new Dictionary<string, int>();
            bool Al(string ad)
            {
                int sinir = parca.TryGetValue(ad, out var pv) && pv.sinir > 0 ? pv.sinir : Mathf.Max(1, Kut.icSinir);
                say.TryGetValue(ad, out int n);
                if (n >= sinir) return false;
                say[ad] = n + 1;
                return true;
            }
            if (!Bos(T.icKasa))
            {
                var adaylar = new[] { new Vector2Int(kx + 1, ky), new Vector2Int(kx - 1, ky), son };
                foreach (var c in adaylar)
                    if (zs.Contains(c) && !E.Contains(c))
                    {
                        plan.kasaVar = true;
                        plan.kasa = c;
                        plan.mobilya[c] = T.icKasa;
                        Al(T.icKasa);
                        break;
                    }
            }
            if (!E.Contains(son) && !plan.mobilya.ContainsKey(son) && !Bos(T.icArka) && Al(T.icArka)) plan.mobilya[son] = T.icArka;
            int j = 0;
            if (T.ic != null && T.ic.Length > 0)
            {
                // ön sıradan (sokak tarafı) arkaya, soldan sağa
                var sirali = new List<Vector2Int>(Z);
                sirali.Sort((p, q) => p.y != q.y ? p.y.CompareTo(q.y) : p.x.CompareTo(q.x));
                foreach (var c in sirali)
                {
                    if (E.Contains(c) || plan.mobilya.ContainsKey(c)) continue;
                    string sec = null;
                    for (int d = 0; d < T.ic.Length; d++)
                    {
                        string ad = T.ic[(j + d) % T.ic.Length];
                        if (Al(ad)) { sec = ad; j += d + 1; break; }
                    }
                    if (sec == null && Kut.icYedek != null)
                        foreach (string ad in Kut.icYedek)
                            if (Al(ad)) { sec = ad; break; }
                    if (sec != null) plan.mobilya[c] = sec;
                }
            }
            return plan;
        }

        /// <summary>Kapı hücresinden koridorlarla ulaşılan hücreler: yanlara hep; arkaya yalnız öndeki hücre geçitse.</summary>
        static HashSet<Vector2Int> Erisim(HashSet<Vector2Int> zs, HashSet<Vector2Int> E, Vector2Int bas)
        {
            var R = new HashSet<Vector2Int> { bas };
            var yigin = new Stack<Vector2Int>();
            yigin.Push(bas);
            while (yigin.Count > 0)
            {
                var p = yigin.Pop();
                for (int i = 0; i < 4; i++)
                {
                    Vector2Int q;
                    bool gec;
                    if (i == 0) { q = new Vector2Int(p.x - 1, p.y); gec = true; }
                    else if (i == 1) { q = new Vector2Int(p.x + 1, p.y); gec = true; }
                    else if (i == 2) { q = new Vector2Int(p.x, p.y + 1); gec = E.Contains(p); }
                    else { q = new Vector2Int(p.x, p.y - 1); gec = E.Contains(q); }
                    if (gec && zs.Contains(q) && R.Add(q)) yigin.Push(q);
                }
            }
            return R;
        }

        /// <summary>u124: tasarımın oyunda kullanılan süsleri (kendi süsleri + parsel düzeni). Atölye penceresi "süslere dök" için.</summary>
        public static List<BinaTasarimi.Sus> ParselliSusler(BinaTasarimi t) => t == null || kut == null ? null : Yerlesim(t).susler;

        static Durum Yerlesim(BinaTasarimi t)
        {
            float A = Hucre * 0.5f, KAT = KatBoyu, HUCRE = Hucre;
            var T = TurBul(t);
            var s = new Durum { t = t, T = T, kat = KAT };
            if (t.bloklar != null) foreach (var b in t.bloklar) s.blok[new Vector3Int(b.x, b.y, b.k)] = TurMimarisi(b, T);
            // u358 (C1a): zemin kat yüksekliği (bina başına) ve zemin kat parçalarının düşey ölçeği
            s.zemin = ZeminBoyu(T, s.blok.Values);
            s.ozk = s.zemin / KAT;
            int tohum = t.tohum;
            string metin = (!Bos(t.tabela) ? t.tabela : T.tabela ?? "").ToUpperInvariant();

            // kapı hücresi: sokağa en yakın, zemindeki açık ön yüzlerden biri
            var onYuzler = new List<Vector2Int>();   // (y, x)
            foreach (var b in s.blok.Values)
                if (b.k == 0 && s.OnAcik(b.x, b.y)) onYuzler.Add(new Vector2Int(b.y, b.x));
            onYuzler.Sort((p, q) => p.x != q.x ? p.x.CompareTo(q.x) : p.y.CompareTo(q.y));
            bool kapiVar = false;
            int kapiX = 0, kapiY = 0, kapiUst = 0;
            if (onYuzler.Count > 0)
            {
                int yMin = onYuzler[0].x;
                var adaylar = onYuzler.FindAll(p => p.x == yMin);
                var sec = adaylar[Sec(Karma(tohum, adaylar.Count, 3, 1), adaylar.Count)];
                kapiVar = true;
                kapiX = sec.y; kapiY = sec.x;
                while (s.Dolu(kapiX, kapiY, kapiUst + 1)) kapiUst++;
            }

            var sirali = new List<BinaTasarimi.Blok>(s.blok.Values);
            sirali.Sort((p, q) => p.x != q.x ? p.x.CompareTo(q.x) : p.y != q.y ? p.y.CompareTo(q.y) : p.k.CompareTo(q.k));
            foreach (var b in sirali)
            {
                int x = b.x, y = b.y, k = b.k, tarz = b.tarz;
                var r = s.RenkleriAl(b);
                float z = s.KatZ(k);
                float zsK = k == 0 ? s.ozk : 1f;           // u358 (C1a): zemin kat parçaları düşeyde ölçeklenir
                if (tarz == Merdiven)
                {
                    int don = 0;
                    for (int i = 0; i < 4; i++)
                        if (s.Dolu(x + Yon[i].x, y + Yon[i].y, k)) { don = (i + 2) % 4; break; }
                    s.Koy("tas_merdiven", x, y, z, don, r, zsK);
                    continue;
                }
                bool altBos = k > 0 && !s.Dolu(x, y, k - 1);
                if (altBos) s.Koy("taban", x, y, z, 0, r);
                bool kapiHucresi = kapiVar && kapiX == x && kapiY == y;
                bool sade = !Bos(T.duvar) && tarz == Apartman;
                var U = Uslup(tarz);
                // üst katlar kalkınca kaidenin üstü açık kalmasın
                if (tarz == Kaide && k == 0 && s.Dolu(x, y, 1)) s.Koy("taban", x, y, s.KatZ(1), 0, r, 1f, 0f, 0f, 0.97f, "Govde");
                for (int i = 0; i < 4; i++)
                {
                    if (s.Dolu(x + Yon[i].x, y + Yon[i].y, k)) continue;
                    string dg = (k == 0 && tarz != Kaide) ? DuvarGrup[i] : null;      // zemin kat duvarı: kameraya bakınca iner
                    uint h = Karma(x * 4 + i, y, tohum, 11);                 // sütun boyunca aynı: pencereler üst üste hizalı
                    uint hk = Karma(x * 4 + i, y, tohum + k * 31, 17);
                    bool kapiYuzu = k == 0 && i == 0 && kapiHucresi;
                    bool onZemin = k == 0 && i == 0 && tarz != Kaide;
                    bool cepheYuzu = !Bos(T.cephe) && kapiHucresi && i == 0 && k == kapiUst && k > 0;
                    bool ekKapi = false;
                    string ad;
                    if (tarz == Kaide) ad = "tas_duvar";
                    else if (kapiYuzu) ad = !Bos(T.kapi) ? T.kapi : U != null ? U.kapi : tarz == Tas ? "kapi_kemerli" : "kapi_ahsap";
                    else if (onZemin && !Bos(T.on)) ad = T.on;
                    else if (cepheYuzu) ad = U != null ? U.duz : "duvar_duz";
                    else if (sade) ad = T.duvar;
                    else if (U != null)
                    {
                        // Londra üslubu: kat ve yöne göre liste; konutta kapı sırasında her kapiAralik hücrede bir ek kapı
                        string[] liste;
                        if (k == 0)
                        {
                            ekKapi = i == 0 && T.grup == "Konut" && U.kapiAralik > 0 && kapiVar && y == kapiY && Mod(x - kapiX, U.kapiAralik) == 0;
                            liste = (i == 0 && !Bos(U.onZemin)) ? U.onZemin : U.zemin;
                        }
                        else if (k == 1)
                        {
                            liste = (i == 0 && !Bos(U.onKat1)) ? U.onKat1 : U.kat1;
                            if (Bos(liste)) liste = U.ust;
                        }
                        else if (!s.Dolu(x, y, k + 1)) liste = !Bos(U.tavan) ? U.tavan : U.ust;
                        else liste = U.ust;
                        ad = ekKapi ? U.kapi : Bos(liste) ? U.duz : liste[Sec(h, liste.Length)];
                        // u357 (D4): yan cephelerde her üç akstan biri üst katlarda sağır (köşe binada iki cephe aynı diziyi tekrarlamaz). pastel_parcalar.py ile aynı.
                        if (k >= 1 && (i == 1 || i == 3) && h % 3 == 0 && !ekKapi && U.ad != null && !U.ad.StartsWith("modern", StringComparison.Ordinal) && !U.ad.StartsWith("sera", StringComparison.Ordinal))
                            ad = U.duz;
                    }
                    else if (tarz == Tas) ad = TasUst[Sec(h + (hk % 3 == 0 ? 1u : 0u), TasUst.Length)];
                    else if (tarz == Fachwerk) ad = k == 0 ? (h % 3 != 0 ? "duvar_pencere" : "duvar_duz") : FwUst[Sec(h, FwUst.Length)];
                    else if (k == 0) ad = h % 4 != 0 ? "zemin_pencere" : "duvar_duz";
                    else
                    {
                        ad = AptUst[Sec(h, AptUst.Length)];
                        if (ad == "duvar_balkon" && hk % 2 != 0) ad = "duvar_pencere";
                    }
                    string cizilen = ad;
                    if (ad == "duvar_duz" && tarz == Apartman && Bos(T.duvar) && !cepheYuzu) cizilen = DuzVaryant(x, y, i, k, tohum);
                    s.Koy(cizilen, x, y, z, i, r, zsK, 0f, 0f, 1f, dg);
                    if (k == 0 && parca.ContainsKey(cizilen + KorkulukEk)) s.Koy(cizilen + KorkulukEk, x, y, z, i, r, 1f, 0f, 0f, 1f, dg);   // u361: alan korkuluğu ölçeksiz
                    // u101 (yalnız canlı figürler için bilgi; yerleşimi değiştirmez)
                    if (kapiYuzu) s.kapiParca = cizilen;
                    else if (ekKapi) s.ekKapilar.Add(new Vector2Int(x, y));
                    if (cepheYuzu && tarz != Kaide) s.Koy(T.cephe, x, y, z, i, r);
                    if (SaksiAlir.Contains(ad) && hk % 5 == 0) s.Koy("cicek_kutusu_p", x, y, z + (k == 0 ? s.Kaldir(0.82f) : 0f), i, r, 1f, 0f, 0f, 1f, dg);
                    if (onZemin && T.tente != 0 && (kapiYuzu || !Bos(T.on))) s.Koy(TenteParca(tohum), x, y, z + s.Kaldir(2.3f), i, r, 1f, 0f, 0f, 1f, dg);
                    if (T.kepenk != 0 && onZemin && (kapiYuzu || !Bos(T.on))) s.Koy("kepenk", x, y, z, i, r, zsK, 0f, 0f, 1f, "Kepenk");
                    // Kaide: kapı, dükkân cephesi ve ek kapı yüzlerinde yok (o parçaların kendi eteği var)
                    if (k == 0 && tarz != Kaide && !sade && !kapiYuzu && !(onZemin && !Bos(T.on)) && !ekKapi)
                    {
                        string kd = U != null ? U.kaide : "kaide";
                        if (!Bos(kd)) s.Koy(kd, x, y, z, i, r, zsK, 0f, 0f, 1f, dg);
                    }
                    if (U != null)
                    {
                        string sm = k == 0 ? U.silmeZemin : U.silme;
                        if (!Bos(sm)) s.Koy(sm, x, y, s.KatZ(k + 1), i, r);
                    }
                    else if (tarz == Apartman && Bos(T.duvar)) s.Koy("silme", x, y, s.KatZ(k + 1), i, r);
                    else if (tarz == Fachwerk && k > 0) s.Koy("silme_ahsap", x, y, z, i, r);
                    if (k == 0 && i != 0 && (tarz == Apartman || tarz == Fachwerk) && Bos(T.duvar) && !GercekciMalzeme.Acik)   // u342: yalnız bina
                    {
                        uint a = Karma(x, y, i, tohum + 5) % 14;
                        if (a == 0) s.Koy("fici", x, y, z, i, r, 1f, 0.7f, -A - 0.45f);
                        else if (a == 1) s.Koy("saksi", x, y, z, i, r, 1f, -0.8f, -A - 0.38f);
                        else if (a == 2 && ad == "duvar_duz") s.Koy("sarmasik", x, y, z, i, r, zsK, 0f, 0f, 1f, dg);
                    }
                    if (kapiYuzu && U == null && !GercekciMalzeme.Acik) s.Koy("paspas", x, y, z, i, r, 1f, 0f, -A - 0.75f);
                    if (k == 0 && tarz == Apartman && ad == "zemin_pencere" && Karma(x, y, i, tohum + 9) % 5 == 0)
                        s.Koy("fener", x, y, z + s.Kaldir(2.2f), i, r, 1f, 1.15f, 0f, 1f, dg);
                }
                // köşeler
                for (int i = 0; i < 4; i++)
                {
                    var a = Yon[(i + 3) % 4];
                    var c = Yon[i];
                    bool aBos = !s.Dolu(x + a.x, y + a.y, k), cBos = !s.Dolu(x + c.x, y + c.y, k);
                    if (aBos && cBos)
                    {
                        if (sade) continue;
                        string kose;
                        if (U != null)
                        {
                            kose = k == 0 ? U.koseZemin : U.kose;
                            // u343: Londra üsluplarında da yağmur iniş borusu (pastel_parcalar.py ile aynı kural)
                            if ((U.ad == null || !U.ad.StartsWith("modern")) && Karma(x, y, i, tohum + 73) % 3 == 0 && parca.ContainsKey("inis_borusu"))
                                s.Koy("inis_borusu", x, y, z, i, r, zsK);
                        }
                        else
                        {
                            kose = tarz == Tas || tarz == Kaide ? "kose_tas" : (tarz == Fachwerk && k > 0) ? "kose_ahsap" : "kose_dis";
                            // sütun boyunca aynı: yağmur iniş borusu çatıdan yere iner
                            if (kose == "kose_dis" && Karma(x, y, i, tohum + 71) % 4 == 0 && parca.ContainsKey("kose_boru")) kose = "kose_boru";
                        }
                        if (!Bos(kose)) s.Koy(kose, x, y, z, i, r, zsK);
                    }
                    else if (U == null && !aBos && !cBos && !s.Dolu(x + a.x + c.x, y + a.y + c.y, k))
                        s.Koy("kose_ic", x, y, z, i, r, zsK);
                }
                // altı boş: kemerli geçit
                if (altBos && !s.Var(x, y, k - 1))
                {
                    for (int i = 0; i < 4; i++)
                        if (!s.Dolu(x + Yon[i].x, y + Yon[i].y, k - 1)) s.Koy("kemer", x, y, s.KatZ(k - 1), i, r, k == 1 ? s.ozk : 1f);
                    for (int i = 0; i < 4; i++)
                    {
                        var a = Yon[(i + 3) % 4];
                        var c = Yon[i];
                        if (!s.Dolu(x + a.x, y + a.y, k - 1) && !s.Dolu(x + c.x, y + c.y, k - 1)) s.Koy("kemer_ayak", x, y, s.KatZ(k - 1), i, r, k == 1 ? s.ozk : 1f);
                    }
                }
            }

            // kapı sırası: tabela bandı + yazı + simge, ön dekorlar, çatı parçası
            if (kapiVar)
            {
                var r = s.RenkleriAl(s.blok[new Vector3Int(kapiX, kapiY, 0)]);
                var sira = new List<int> { kapiX };
                for (int x = kapiX - 1; s.OnAcik(x, kapiY); x--) sira.Insert(0, x);
                for (int x = kapiX + 1; s.OnAcik(x, kapiY); x++) sira.Add(x);
                // u345: yüksek portal (gotik kapı, sıva portiko) bant yüksekliğine çıkar: bant kapı hücresini atlar, bant, yazı ve simge
                // iki yandaki parçalardan uzun olana (eşitse sola); tek hücrede bant yok. pastel_parcalar.py: YUKSEK_KAPI.
                var parcalar = new List<List<int>>();
                if (s.kapiParca != null && YuksekKapi.Contains(s.kapiParca))
                {
                    var solP = sira.FindAll(x => x < kapiX);
                    var sagP = sira.FindAll(x => x > kapiX);
                    if (solP.Count > 0) parcalar.Add(solP);
                    if (sagP.Count > 0) parcalar.Add(sagP);
                }
                else parcalar.Add(sira);
                List<int> yaz = null;
                foreach (var p in parcalar) if (yaz == null || p.Count > yaz.Count) yaz = p;
                // u358: bant türün bantKat katında (perakende kutusu: üst katta); zemin katta kat ölçeğiyle birlikte. pastel_parcalar.py ile aynı.
                int bk = T.bantKat;
                float zb = s.KatZ(bk), sb = bk == 0 ? s.ozk : 1f;
                string bg = bk == 0 ? "Duvar_On" : null;
                if (metin.Length > 0 && s.kapiParca != null && SacakYazi.TryGetValue(s.kapiParca, out var sy))
                {
                    // u358 (E2): cam giriş saçağının üstünde ayakta duran düz harfler (bant yok): saçağın ön kenarında, ortalı
                    float px = Mathf.Min(0.026f, sy.gen / Mathf.Max(SatirGenislik(metin, true), 1f));
                    float hx = -A + (HUCRE - SatirGenislik(metin, true) * px) / 2f;
                    foreach (char ch in metin)
                    {
                        string ha = HarfAdi(ch, true);
                        if (ha != null) s.Koy(ha, kapiX, kapiY, sy.zUst * s.ozk, 0, r, 1f, hx, -A - sy.oOn, px, "Duvar_On");
                        hx += (HarfAdim(ch, true) + HarfAra) * px;
                    }
                }
                else if (metin.Length > 0 && yaz != null)
                {
                    // u361: saçağa asılı pano (kiosk): bant yerine pano parçası, yazı panonun ortasında ve ön yüzünde. pastel_parcalar.py ile aynı.
                    (string pano, float dz, float dOn) at = (null, 0f, 0f);
                    bool asili = s.kapiParca != null && AsiliTabela.TryGetValue(s.kapiParca, out at) && parca.ContainsKey(at.pano);
                    if (!asili) at = (null, 0f, 0f);
                    // u344: konsol yalnız bandın iki ucunda (aradakiler harfleri örtüyordu). pastel_parcalar.py: tabela_bant_parca.
                    for (int j = 0; j < yaz.Count; j++)   // yazısız boş bant konmaz
                    {
                        string bant = yaz.Count == 1 ? "tabela_bant" : j == 0 ? "tabela_bant_sol" : j == yaz.Count - 1 ? "tabela_bant_sag" : "tabela_bant_orta";
                        if (!parca.ContainsKey(bant)) bant = "tabela_bant";
                        if (asili) bant = at.pano;
                        s.Koy(bant, yaz[j], kapiY, zb, 0, r, sb, 0f, 0f, 1f, bg);
                    }
                    if (asili) zb += at.dz * sb;
                    float oYazi = 0.13f + at.dOn;
                    int sira0 = yaz[0];
                    float W = yaz.Count * HUCRE;
                    float sol = !Bos(T.simge) ? 0.75f : 0.2f;
                    // u344: orantılı dizgi (gerçek yazı tipi), bantta ortalı; sığmazsa iki satır, sonra küçülür. pastel_parcalar.py ile aynı.
                    bool sans = T.yazi == "sans" && parca.ContainsKey("harfs_a");
                    foreach (var (satir, px, zm) in TabelaDizgi(metin, W - sol - 0.3f, sans))
                    {
                        float hx = -A + sol + (W - sol - 0.2f - SatirGenislik(satir, sans) * px) / 2f;
                        foreach (char ch in satir)
                        {
                            string ha = HarfAdi(ch, sans);
                            if (ha != null) s.Koy(ha, sira0, kapiY, zb + zm * sb - 3.5f * px, 0, r, 1f, hx, -A - oYazi, px, bg);
                            hx += (HarfAdim(ch, sans) + HarfAra) * px;
                        }
                    }
                    if (!Bos(T.simge)) s.Koy(T.simge, sira0, kapiY, zb + 2.54f * (sb - 1f), 0, r, 1f, -A + 0.4f, 0f, 1f, bg);
                }
                // u358 (E2): camda yaldız yazı: türün camYazi sözcükleri kapı dışındaki vitrin hücrelerinin orta camında (sırayla),
                // yaldız serif harflerle ("harfy_*", parça yoksa harf atlanır). pastel_parcalar.py: CAM_YAZI_YUZ ile aynı.
                if (T.camYazi != null && T.camYazi.Length > 0 && !Bos(T.on) && CamYaziYuz.TryGetValue(T.on, out var cy))
                {
                    int j = 0;
                    foreach (int x0 in sira)
                    {
                        if (x0 == kapiX) continue;
                        string soz = T.camYazi[j % T.camYazi.Length] ?? "";
                        j++;
                        float px = Mathf.Min(0.024f, cy.gen / Mathf.Max(SatirGenislik(soz), 1f));
                        float hx = -A + cy.uOrta - SatirGenislik(soz) * px / 2f;
                        foreach (char ch in soz)
                        {
                            string ha = HarfAdi(ch);
                            string hy = ha != null ? "harfy_" + ha.Substring(5) : null;
                            if (hy != null && parca.ContainsKey(hy)) s.Koy(hy, x0, kapiY, cy.zOrta * s.ozk - 3.5f * px, 0, r, 1f, hx, -A + cy.oCam, px, "Duvar_On");
                            hx += (HarfAdim(ch) + HarfAra) * px;
                        }
                    }
                }
                if (T.aks != null && T.aks.Length > 0 && !GercekciMalzeme.Acik)   // u342: dükkân önü eşyaları (kasa, fıçı, masa ...) yok
                {
                    int j = 0;
                    foreach (int x in sira)
                    {
                        if (x == kapiX) continue;
                        string ad = T.aks[j % T.aks.Length];
                        j++;
                        if (!Bos(ad)) s.Koy(ad, x, kapiY, 0f, 0, r, 1f, 0f, -A - 1.05f);
                    }
                }
                if (!Bos(T.tepe)) s.Koy(T.tepe, kapiX, kapiY, s.KatZ(kapiUst + 1), 0, r, 1f, 0f, 0.3f);
            }

            // iç mekân (zemin kat): zemin kaplaması, tavan lambaları, türe göre mobilya
            s.plan = IcPlan(s, kapiVar, kapiX, kapiY);
            s.plan.ekKapilar = s.ekKapilar;
            s.plan.esikZ = KapiEsikZ(s.kapiParca);
            s.plan.zeminKat = s.zemin;
            string zeminAd = !Bos(T.zemin) ? T.zemin : "ic_zemin_ahsap";
            foreach (var h in s.plan.hucreler)
            {
                var r = s.RenkleriAl(s.blok[new Vector3Int(h.x, h.y, 0)]);
                s.Koy(zeminAd, h.x, h.y, 0f, 0, r, 1f, 0f, 0f, 1f, "Ic");
                if (Mod(h.x + h.y, 2) == Mod(s.plan.kapi.x + s.plan.kapi.y, 2)) s.Koy("ic_lamba", h.x, h.y, s.zemin - KAT, 0, r, 1f, 0f, 0f, 1f, "Ampul");   // u358: zemin kat tavanında
                if (s.plan.mobilya.TryGetValue(h, out string mob)) s.Koy(mob, h.x, h.y, 0f, 0, r, 1f, 0f, 0f, 1f, "Ic");
            }
            if (s.plan.kasaVar && T.kepenk != 0)
                s.Koy("ic_poset", s.plan.kasa.x, s.plan.kasa.y, 1.05f, 0, s.RenkleriAl(s.blok[new Vector3Int(s.plan.kasa.x, s.plan.kasa.y, 0)]), 1f, 0.1f, 0.45f, 1f, "Poset");

            // çatılar: her katta üstü açık hücreler; aynı tarz ve çatı tarzından bağlı bölgeler
            var katlar = new SortedSet<int>();
            foreach (var b in s.blok.Values) katlar.Add(b.k);
            foreach (int k in katlar)
            {
                var ust = new Dictionary<Vector2Int, BinaTasarimi.Blok>();
                foreach (var b in s.blok.Values)
                    if (b.k == k && b.tarz != Merdiven && !s.Dolu(b.x, b.y, k + 1)) ust[new Vector2Int(b.x, b.y)] = b;
                var baslar = new List<Vector2Int>(ust.Keys);
                baslar.Sort((p, q) => p.x != q.x ? p.x.CompareTo(q.x) : p.y.CompareTo(q.y));
                var gorulen = new HashSet<Vector2Int>();
                foreach (var bas in baslar)
                {
                    if (!gorulen.Add(bas)) continue;
                    var b0 = ust[bas];
                    var bolge = new List<Vector2Int>();
                    var yigin = new Stack<Vector2Int>();
                    yigin.Push(bas);
                    while (yigin.Count > 0)
                    {
                        var p = yigin.Pop();
                        bolge.Add(p);
                        foreach (var d in Yon)
                        {
                            var q = p + d;
                            if (ust.TryGetValue(q, out var qb) && qb.tarz == b0.tarz && qb.ct == b0.ct && gorulen.Add(q)) yigin.Push(q);
                        }
                    }
                    // kaide / terasın üstü yerinde kalır; öbür çatılar (ve üst katlar) "Cati" grubunda kalkar
                    string cg = b0.tarz == Kaide ? "Govde" : "Cati";
                    s.zorlaGrup = cg;
                    int n0 = s.cokgenler.Count, n1 = s.kutular.Count;
                    Cati(s, bolge, b0, k, !Bos(T.duvar));
                    s.zorlaGrup = null;
                    for (int i = n0; i < s.cokgenler.Count; i++) { var c = s.cokgenler[i]; c.grup = cg; s.cokgenler[i] = c; }
                    for (int i = n1; i < s.kutular.Count; i++) { var c = s.kutular[i]; c.grup = cg; s.kutular[i] = c; }
                }
            }

            // arsa süsleri (serbest yerleşim) + u124 parsel düzeni (arsanın zemini, yolu, çiti, arabası)
            s.susler = ParselDuzeni.Susler(t, kapiVar, kapiX, kapiY);
            // u342 (Erman: "binaların etrafında hiçbir dekor olmasın, sonra ekleyeceğiz"): garaj stilinde yalnız bina. Tasarımın
            // süsleri ve parsel düzeni (arsa zemini, çit, ağaç, bank, kasa, hayvan, araba ...) kurulmaz; binanın parçası olan
            // taş baca kalır. Tasarım dosyalarındaki kayıtlar silinmez (Sahne Atölyesi'nde yeniden konacak).
            if (GercekciMalzeme.Acik && s.susler != null) s.susler = s.susler.FindAll(su => GercekciMalzeme.BinaSusu(su.ad));
            if (s.susler != null)
                foreach (var su in s.susler)
                {
                    if (Bos(su.ad) || !parca.ContainsKey(su.ad)) continue;
                    var r = s.RenkleriAl(0, su.renk, su.renk);
                    if (Bos(T.vurgu)) r.K = Kut.vurguRenk[Mod(su.renk, Kut.vurguRenk.Length)];
                    s.yerler.Add(new Yer
                    {
                        ad = su.ad, cx = su.x, cy = su.y, z = 0f, don = 0, zs = 1f, kay = Vector2.zero, r = r,
                        olcek = su.olcek > 0f ? su.olcek : 1f, aci = su.aci * Mathf.Deg2Rad, grup = "Govde", cam = 0,
                    });
                }
            return s;
        }

        /// <summary>Kapı parçasının eşik kotu: açılan kapı kanadının (menteşeli ya da kayar) en alt köşesi; kanadı yoksa 0.</summary>
        static float KapiEsikZ(string ad)
        {
            if (Bos(ad) || !parca.TryGetValue(ad, out var pv) || pv.kanat == null || pv.v == null) return 0f;
            for (int o = 0; o + KanatBoy <= pv.kanat.Length; o += KanatBoy)
            {
                int tip = Mathf.RoundToInt(pv.kanat[o]);
                if (tip != KanatKapi && tip != KanatKayar) continue;
                int v0 = Mathf.RoundToInt(pv.kanat[o + 1]), v1 = Mathf.RoundToInt(pv.kanat[o + 2]);
                float enAlt = float.MaxValue;
                for (int i = v0; i < v1 && i * 3 + 2 < pv.v.Length; i++) enAlt = Mathf.Min(enAlt, pv.v[i * 3 + 2]);
                return enAlt < float.MaxValue ? Mathf.Max(0f, enAlt) : 0f;
            }
            return 0f;
        }

        static readonly Dictionary<int, (string ad, int don)> CatiDesen = new Dictionary<int, (string, int)>
        {
            // anahtar: h00 + 2·h10 + 4·h11 + 8·h01
            { 0, ("cati_duz", 0) },
            { 4 + 8, ("cati_egim", 0) }, { 1 + 8, ("cati_egim", 1) }, { 1 + 2, ("cati_egim", 2) }, { 2 + 4, ("cati_egim", 3) },
            { 4, ("cati_kose", 0) }, { 8, ("cati_kose", 1) }, { 1, ("cati_kose", 2) }, { 2, ("cati_kose", 3) },
            { 2 + 4 + 8, ("cati_vadi", 0) }, { 1 + 4 + 8, ("cati_vadi", 1) }, { 1 + 2 + 8, ("cati_vadi", 2) }, { 1 + 2 + 4, ("cati_vadi", 3) },
            { 1 + 4, ("cati_semer", 0) }, { 2 + 8, ("cati_semer", 1) },
        };

        static Vector2 Kafes(int px, int py)
        {
            float A = Hucre * 0.5f;
            return new Vector2((px - Izgara) * A, (py - Izgara) * A);
        }

        static void Cati(Durum s, List<Vector2Int> bolge, BinaTasarimi.Blok b0, int k, bool sade)
        {
            float A = Hucre * 0.5f, KAT = KatBoyu;
            float z = s.KatZ(k + 1);                  // u358 (C1a): zemin kat yüksekliğiyle
            int tohum = s.t.tohum, tarz = b0.tarz, ct = b0.ct;
            var kume = new HashSet<Vector2Int>(bolge);
            int xMin = int.MaxValue, xMax = int.MinValue, yMin = int.MaxValue, yMax = int.MinValue;
            foreach (var p in bolge)
            {
                xMin = Mathf.Min(xMin, p.x); xMax = Mathf.Max(xMax, p.x);
                yMin = Mathf.Min(yMin, p.y); yMax = Mathf.Max(yMax, p.y);
            }
            int gen = xMax - xMin + 1, der = yMax - yMin + 1;
            var r = s.RenkleriAl(b0);

            void KenarParcasi(string ad, string koseAd)
            {
                // kenar parçası hücrenin kendi rengini alır (farklı renkli sıra evlerde parapet / saçak eve göre)
                foreach (var p in bolge)
                {
                    var rr = s.blok.TryGetValue(new Vector3Int(p.x, p.y, k), out var hb) ? s.RenkleriAl(hb) : r;
                    for (int i = 0; i < 4; i++)
                        if (!kume.Contains(p + Yon[i])) s.Koy(ad, p.x, p.y, z, i, rr);
                    if (koseAd == null) continue;
                    for (int i = 0; i < 4; i++)
                        if (!kume.Contains(p + Yon[(i + 3) % 4]) && !kume.Contains(p + Yon[i])) s.Koy(koseAd, p.x, p.y, z, i, rr);
                }
            }

            if (tarz == Kaide)
            {
                foreach (var p in bolge)
                {
                    s.Koy("duz_cati", p.x, p.y, z, 0, r);
                    for (int i = 0; i < 4; i++)
                    {
                        var q = p + Yon[i];
                        if (!kume.Contains(q) && !s.Var(q.x, q.y, k) && !s.Dolu(q.x, q.y, k + 1)) s.Koy("korkuluk_demir", p.x, p.y, z, i, r);
                    }
                }
                return;
            }
            if (ct == CtOto)
            {
                if (bolge.Count == 1 && k >= 2)
                {
                    var p = bolge[0];                                  // ince yüksek yığın: kule tepesi
                    if (tarz == Tas)
                    {
                        s.Koy("duz_cati", p.x, p.y, z, 0, r);
                        for (int i = 0; i < 4; i++) s.Koy("dama", p.x, p.y, z, i, r);
                    }
                    else s.Koy(Karma(p.x, p.y, k, tohum) % 4 == 0 ? "kule_kubbe" : "kule_sivri", p.x, p.y, z, 0, r);
                    return;
                }
                if (tarz == Tas)
                {
                    foreach (var p in bolge) s.Koy("duz_cati", p.x, p.y, z, 0, r);
                    KenarParcasi("dama", null);
                    return;
                }
                var U = Uslup(tarz);
                ct = U != null ? U.cati : tarz == Fachwerk ? CtBesik : CtKirma;
                if (ct < CtKirma || ct > CtParapet) ct = CtKirma;       // bozuk tablo: kırma
            }
            if (ct == CtTeras)
            {
                foreach (var p in bolge) s.Koy("duz_cati", p.x, p.y, z, 0, r);
                KenarParcasi("korkuluk", null);
                var Ut = Uslup(tarz);
                bool modern = Ut != null && Ut.ad != null && Ut.ad.StartsWith("modern", StringComparison.Ordinal);      // modern binada (modern, modern_cam, modern_villa … u100) baca yok, klima ünitesi var
                // u348 (B6): her düz çatıda bir çıkış (3 kat ve üstü merdiven / asansör kulesi, altı çatı kapağı) ve ışıklıklar. pastel_parcalar.py ile aynı.
                Vector2Int cikis = bolge[0];
                uint ck = uint.MaxValue;
                foreach (var p in bolge)
                {
                    uint kv = Karma(p.x, p.y, k, tohum + 29);
                    if (kv < ck || (kv == ck && (p.x < cikis.x || (p.x == cikis.x && p.y < cikis.y)))) { ck = kv; cikis = p; }
                }
                bool cikisVar = parca.ContainsKey("cati_kapak");
                if (cikisVar) s.Koy(z >= 3 * KAT - 0.01f ? "cati_merdiven_kulesi" : "cati_kapak", cikis.x, cikis.y, z, 0, r, 1f, -0.7f, 0.55f);
                foreach (var p in bolge)
                {
                    bool bu = cikisVar && p == cikis;
                    if (Karma(p.x, p.y, k, tohum + 21) % (modern ? 3 : 6) == 0 && !bu) s.Koy(modern ? "cati_klima" : "baca_ince", p.x, p.y, z + 0.9f, 0, r, 1f, 0.5f, 0.4f);
                    if (cikisVar && Karma(p.x, p.y, k, tohum + 23) % 4 == 1 && !bu) s.Koy("cati_isiklik", p.x, p.y, z, 0, r, 1f, -0.6f, -0.6f);
                }
                return;
            }
            if (ct == CtTestere)
            {
                foreach (var p in bolge) s.Koy("cati_testere", p.x, p.y, z, 0, r);
                KenarParcasi("sacak", null);
                return;
            }

            // eğimli çatı: yarım hücrelik kafeste dışarıya uzaklık (kırma / mansart: 8 komşu; beşik: mahyaya dik eksen)
            bool besik = ct == CtBesik || ct == CtBasamak;
            int eksen = gen >= der ? 0 : 1;
            float[] H = ct == CtMansart ? HMansart : ct == CtParapet ? HParapet : besik ? HBesik : HKirma;
            var d = new Dictionary<Vector2Int, int>();
            const int Bilinmiyor = -1;
            foreach (var p in bolge)
                for (int i = 0; i < 3; i++)
                    for (int j = 0; j < 3; j++)
                    {
                        var q = new Vector2Int(2 * p.x + i, 2 * p.y + j);
                        if (d.ContainsKey(q)) continue;
                        int cx0 = Yari(q.x - 1), cx1 = Yari(q.x), cy0 = Yari(q.y - 1), cy1 = Yari(q.y);
                        bool k00 = kume.Contains(new Vector2Int(cx0, cy0)), k10 = kume.Contains(new Vector2Int(cx1, cy0));
                        bool k01 = kume.Contains(new Vector2Int(cx0, cy1)), k11 = kume.Contains(new Vector2Int(cx1, cy1));
                        bool sinir;
                        if (besik)
                        {
                            bool once = eksen == 0 ? (k00 || k10) : (k00 || k01);
                            bool sonra = eksen == 0 ? (k01 || k11) : (k10 || k11);
                            sinir = !(once && sonra);
                        }
                        else sinir = !(k00 && k10 && k01 && k11);
                        d[q] = sinir ? 0 : Bilinmiyor;
                    }
            Vector2Int[] komsular = besik
                ? (eksen == 0 ? new[] { new Vector2Int(0, 1), new Vector2Int(0, -1) } : new[] { new Vector2Int(1, 0), new Vector2Int(-1, 0) })
                : new[] { new Vector2Int(1, 0), new Vector2Int(-1, 0), new Vector2Int(0, 1), new Vector2Int(0, -1),
                          new Vector2Int(1, 1), new Vector2Int(1, -1), new Vector2Int(-1, 1), new Vector2Int(-1, -1) };
            var kuyruk = new List<Vector2Int>();
            foreach (var kv in d) if (kv.Value == 0) kuyruk.Add(kv.Key);
            int adim = 0;
            while (kuyruk.Count > 0)
            {
                adim++;
                var yeni = new List<Vector2Int>();
                foreach (var p in kuyruk)
                    foreach (var kk in komsular)
                    {
                        var q = p + kk;
                        if (d.TryGetValue(q, out int dv) && dv == Bilinmiyor) { d[q] = adim; yeni.Add(q); }
                    }
                kuyruk = yeni;
            }
            var anahtarlar = new List<Vector2Int>(d.Keys);
            // parapet arkası: iki kademeden sonra düz kurşun tepe (çapraz kırık çizgileri olmasın)
            int ustSinir = ct == CtParapet ? 2 : 4;
            foreach (var p in anahtarlar) d[p] = Mathf.Clamp(d[p], 0, ustSinir);

            string catiMat = "Pastel_Cati_" + r.C.TrimStart('#');
            foreach (var p in bolge)
                for (int i = 0; i < 2; i++)
                    for (int j = 0; j < 2; j++)
                    {
                        int px = 2 * p.x + i, py = 2 * p.y + j;
                        int h00 = d[new Vector2Int(px, py)], h10 = d[new Vector2Int(px + 1, py)], h11 = d[new Vector2Int(px + 1, py + 1)], h01 = d[new Vector2Int(px, py + 1)];
                        int h0 = Mathf.Min(Mathf.Min(h00, h10), Mathf.Min(h11, h01));
                        int a = h00 - h0, b = h10 - h0, c = h11 - h0, e = h01 - h0;
                        if (a > 1 || b > 1 || c > 1 || e > 1)
                        {
                            // tabloda olmayan (iki basamak birden yükselen) karo: düz iki üçgen
                            Vector2 k0 = Kafes(px, py), k1 = Kafes(px + 1, py), k2 = Kafes(px + 1, py + 1), k3 = Kafes(px, py + 1);
                            var p0 = new Vector3(k0.x, k0.y, z + H[h00]); var p1 = new Vector3(k1.x, k1.y, z + H[h10]);
                            var p2 = new Vector3(k2.x, k2.y, z + H[h11]); var p3 = new Vector3(k3.x, k3.y, z + H[h01]);
                            s.cokgenler.Add(new Cokgen { p = new[] { p0, p1, p2 }, mat = catiMat, n = new Vector3(0f, 0f, 1f) });
                            s.cokgenler.Add(new Cokgen { p = new[] { p0, p2, p3 }, mat = catiMat, n = new Vector3(0f, 0f, 1f) });
                            continue;
                        }
                        var karo = CatiDesen[a + 2 * b + 4 * c + 8 * e];
                        float zs = h0 < 4 ? H[h0 + 1] - H[h0] : 1f;
                        s.Koy(karo.ad, p.x, p.y, z + H[h0], karo.don, r, zs, -A + i * A, -A + j * A);
                    }
            // u348 (B4): mahya kapağı: kafes kenarının iki ucu aynı yükseklikte, iki yanındaki noktalar daha alçaksa. pastel_parcalar.py ile aynı.
            if (parca.ContainsKey("cati_mahya_x"))
                foreach (var pk in anahtarlar)
                {
                    int hp = d[pk];
                    if (hp <= 0) continue;
                    for (int yon = 0; yon < 2; yon++)
                    {
                        var ek = yon == 0 ? new Vector2Int(1, 0) : new Vector2Int(0, 1);
                        var nk = yon == 0 ? new Vector2Int(0, 1) : new Vector2Int(1, 0);
                        var q = pk + ek;
                        if (!d.TryGetValue(q, out int hq) || hq != hp) continue;
                        bool mahya = true;
                        foreach (var v in new[] { pk + nk, pk - nk, q + nk, q - nk })
                            if (!d.TryGetValue(v, out int hv) || hv >= hp) { mahya = false; break; }
                        if (mahya)
                            s.Koy(yon == 0 ? "cati_mahya_x" : "cati_mahya_y", Mathf.FloorToInt(pk.x / 2f), Mathf.FloorToInt(pk.y / 2f), z + H[hp], 0, r, 1f,
                                  -A + Mod(pk.x, 2) * A, -A + Mod(pk.y, 2) * A);
                    }
                }
            if (ct == CtParapet)
            {
                // Londra: saçak yerine parapet; ortak duvar hizalarında sıra baca; ön kenarda mansart pencereleri
                KenarParcasi("parapet", "parapet_kose");
                int a0 = eksen == 0 ? xMin : yMin, a1 = eksen == 0 ? xMax : yMax;       // mahya ekseni boyunca
                int c0 = eksen == 0 ? yMin : xMin, c1 = eksen == 0 ? yMax : xMax;       // mahyaya dik
                int cb = Yari(c0 + c1);
                float kayma = ((c0 + c1) * 0.5f - cb) * Hucre;                          // bölge çift sıra derinse baca mahya çizgisinde
                float ky = eksen == 0 ? kayma : -kayma;
                for (int a = a0; a <= a1; a++)
                {
                    int hx = eksen == 0 ? a : cb, hy = eksen == 0 ? cb : a;
                    if (!kume.Contains(new Vector2Int(hx, hy))) continue;
                    if ((a - a0) % 2 == 0) s.Koy("baca_sira", hx, hy, z, eksen, r, 1f, -A + 0.3f, ky);
                    if (a == a1) s.Koy("baca_sira", hx, hy, z, eksen, r, 1f, A - 0.3f, ky);
                }
                foreach (var p in bolge)
                    if (Karma(p.x, p.y, k, tohum + 21) % 2 == 0 && !kume.Contains(new Vector2Int(p.x, p.y - 1)) && d[new Vector2Int(2 * p.x + 1, 2 * p.y + 1)] >= 1 && !sade)
                        s.Koy("mansart_penceresi", p.x, p.y, z, 0, r, 1f, 0f, -A);
                return;
            }
            KenarParcasi("sacak", "sacak_kose");
            // u358 (A2): yağmur oluğu. Saçak kenarı: dış yüz (komşu dolu değil) ve kenarın üç kafes noktasında çatı yüksekliği 0
            // (alınlıkta orta nokta yüksek: oluk yok). Köşe parçası / uç kapağı / iniş borusuna ağız. pastel_parcalar.py ile aynı kural ve sıra.
            if (parca.ContainsKey("oluk"))
            {
                Vector2Int KenarNoktasi(int x, int y, int i, int q)
                {
                    switch (i)
                    {
                        case 0: return new Vector2Int(2 * x + q, 2 * y);
                        case 1: return new Vector2Int(2 * x + 2, 2 * y + q);
                        case 2: return new Vector2Int(2 * x + 2 - q, 2 * y + 2);
                        default: return new Vector2Int(2 * x, 2 * y + 2 - q);
                    }
                }
                bool SacakKenari(int x, int y, int i)
                {
                    if (!kume.Contains(new Vector2Int(x, y)) || s.Dolu(x + Yon[i].x, y + Yon[i].y, k)) return false;
                    for (int q = 0; q < 3; q++)
                        if (!d.TryGetValue(KenarNoktasi(x, y, i, q), out int dq) || dq != 0) return false;
                    return true;
                }
                // (x, y) hücresinin i köşesinde (k katında) iniş borusu varsa borunun i yüzündeki u'su, yoksa −1 (Yerlesim'deki kuralla aynı)
                float BoruU(int x, int y, int i)
                {
                    var a = Yon[(i + 3) % 4];
                    var c = Yon[i];
                    if (s.Dolu(x + a.x, y + a.y, k) || s.Dolu(x + c.x, y + c.y, k)) return -1f;
                    int tz = s.blok.TryGetValue(new Vector3Int(x, y, k), out var hb) ? hb.tarz : tarz;
                    if (sade && tz == Apartman) return -1f;
                    var Ub = Uslup(tz);
                    if (Ub != null)
                        return (Ub.ad == null || !Ub.ad.StartsWith("modern", StringComparison.Ordinal)) && Karma(x, y, i, tohum + 73) % 3 == 0 && parca.ContainsKey("inis_borusu") ? 0.42f : -1f;
                    if (tz == Tas || tz == Kaide || (tz == Fachwerk && k > 0)) return -1f;
                    return Karma(x, y, i, tohum + 71) % 4 == 0 && parca.ContainsKey("kose_boru") ? 0.6f : -1f;
                }
                // u361: L çatının iç köşesi: oluklar köşede tek iç köşe parçasıyla (oluk_ic_kose) birleşir, o uçta kısalır, uç kapağı yok.
                // i yüzünün u = 0 ucu iç köşede: i köşesinin ötesindeki komşu (Yon[i−1]) dolu, çapraz hücrenin (i+1) yüzü saçak kenarı.
                bool icKoseVar = parca.ContainsKey("oluk_ic_kose") && parca.ContainsKey("oluk_ic_iki");
                bool IcBas(int x, int y, int i)
                {
                    if (!icKoseVar) return false;
                    var a = Yon[(i + 3) % 4];
                    var c = Yon[i];
                    return s.Dolu(x + a.x, y + a.y, k) && SacakKenari(x + a.x + c.x, y + a.y + c.y, (i + 1) % 4);
                }
                // i yüzünün u = HUCRE ucu ((i+1) köşesi) iç köşede: ötesindeki komşu dolu, çapraz hücrenin (i+3) yüzü saçak kenarı
                bool IcSon(int x, int y, int i)
                {
                    if (!icKoseVar) return false;
                    var a = Yon[(i + 1) % 4];
                    var c = Yon[i];
                    return s.Dolu(x + a.x, y + a.y, k) && SacakKenari(x + a.x + c.x, y + a.y + c.y, (i + 3) % 4);
                }
                var sk = new bool[4];
                foreach (var p in bolge)
                {
                    var rr = s.blok.TryGetValue(new Vector3Int(p.x, p.y, k), out var hb) ? s.RenkleriAl(hb) : r;
                    for (int i = 0; i < 4; i++) sk[i] = SacakKenari(p.x, p.y, i);
                    for (int i = 0; i < 4; i++)
                        if (sk[i])
                        {
                            bool ib = IcBas(p.x, p.y, i);
                            s.Koy(OlukParca(ib, IcSon(p.x, p.y, i)), p.x, p.y, z, i, rr);
                            if (ib) s.Koy("oluk_ic_kose", p.x, p.y, z, i, rr);   // iç köşe parçası: u = 0 ucu iç köşede olan yüz koyar
                        }
                    for (int i = 0; i < 4; i++)
                    {
                        int a = (i + 3) % 4;
                        if (sk[a] && sk[i]) s.Koy("oluk_kose", p.x, p.y, z, i, rr);
                        else if (sk[i] && !SacakKenari(p.x + Yon[a].x, p.y + Yon[a].y, i) && !IcBas(p.x, p.y, i)) s.Koy("oluk_son", p.x, p.y, z, i, rr);
                        else if (sk[a] && !SacakKenari(p.x + Yon[i].x, p.y + Yon[i].y, a) && !IcSon(p.x, p.y, a)) s.Koy("oluk_son", p.x, p.y, z, a, rr, 1f, Hucre, 0f);
                        float bu = BoruU(p.x, p.y, i);
                        if (bu >= 0f)
                        {
                            if (sk[i]) s.Koy("oluk_agiz", p.x, p.y, z, i, rr, 1f, bu, 0f);
                            else if (sk[a]) s.Koy(bu < 0.5f ? "oluk_agiz_kose" : "oluk_agiz_kose_b", p.x, p.y, z, i, rr);
                        }
                    }
                }
            }
            // alınlıklar (basamaklı tarzda çatıyı aşan kalın basamaklar)
            string alinMat = tarz == Fachwerk ? "Pastel_Siva_f6f0e2" : "Pastel_Duvar_" + r.D.TrimStart('#');
            foreach (var p in bolge)
                for (int i = 0; i < 4; i++)
                {
                    if (kume.Contains(p + Yon[i])) continue;
                    int dx = Yon[i].x, dy = Yon[i].y;
                    for (int q = 0; q < 2; q++)
                    {
                        Vector2Int u, v;
                        if (i == 0) { u = new Vector2Int(2 * p.x + q, 2 * p.y); v = new Vector2Int(2 * p.x + q + 1, 2 * p.y); }
                        else if (i == 1) { u = new Vector2Int(2 * p.x + 2, 2 * p.y + q); v = new Vector2Int(2 * p.x + 2, 2 * p.y + q + 1); }
                        else if (i == 2) { u = new Vector2Int(2 * p.x + 2 - q, 2 * p.y + 2); v = new Vector2Int(2 * p.x + 1 - q, 2 * p.y + 2); }
                        else { u = new Vector2Int(2 * p.x, 2 * p.y + 2 - q); v = new Vector2Int(2 * p.x, 2 * p.y + 1 - q); }
                        float hu = H[d[u]], hv = H[d[v]];
                        if (hu <= 0f && hv <= 0f) continue;
                        Vector2 pa = Kafes(u.x, u.y), pb = Kafes(v.x, v.y);
                        if (ct == CtBasamak)
                        {
                            float ust = Mathf.Max(hu, hv) + 0.45f;
                            float x0 = Mathf.Min(pa.x, pb.x), x1 = Mathf.Max(pa.x, pb.x), y0 = Mathf.Min(pa.y, pb.y), y1 = Mathf.Max(pa.y, pb.y);
                            if (dx != 0) { if (dx > 0) { x0 = pa.x - 0.28f; x1 = pa.x + 0.02f; } else { x0 = pa.x - 0.02f; x1 = pa.x + 0.28f; } }
                            else { if (dy > 0) { y0 = pa.y - 0.28f; y1 = pa.y + 0.02f; } else { y0 = pa.y - 0.02f; y1 = pa.y + 0.28f; } }
                            s.kutular.Add(new KutuVeri { x0 = x0, x1 = x1, y0 = y0, y1 = y1, z0 = z, z1 = z + ust, mat = alinMat });
                            s.kutular.Add(new KutuVeri { x0 = x0 - 0.05f, x1 = x1 + 0.05f, y0 = y0 - 0.05f, y1 = y1 + 0.05f, z0 = z + ust, z1 = z + ust + 0.09f, mat = Silme });
                        }
                        else
                        {
                            s.cokgenler.Add(new Cokgen
                            {
                                p = new[] { new Vector3(pa.x, pa.y, z), new Vector3(pb.x, pb.y, z), new Vector3(pb.x, pb.y, z + hv), new Vector3(pa.x, pa.y, z + hu) },
                                mat = alinMat, n = new Vector3(dx, dy, 0f),
                            });
                            // Kenar saçağı (u63): alınlığın eğik üst kenarı boyunca çatı 22 cm taşar, altında beyaz saçak tahtası.
                            // Önceden çatı yüzü alınlık duvarının düzleminde bitiyordu: ortak kenar yakında tırtıklı titreşiyor,
                            // alınlık çıplak bir üçgen gibi duruyordu.
                            Vector3 icY = new Vector3(-dx, -dy, 0f) * 0.06f, disY = new Vector3(dx, dy, 0f) * 0.22f;
                            Vector3 ua = new Vector3(pa.x, pa.y, z + hu + 0.05f), ub = new Vector3(pb.x, pb.y, z + hv + 0.05f);
                            Vector3 alt = new Vector3(0f, 0f, -0.16f);
                            s.cokgenler.Add(new Cokgen { p = new[] { ua + icY, ub + icY, ub + disY, ua + disY }, mat = catiMat, n = new Vector3(0f, 0f, 1f) });
                            s.cokgenler.Add(new Cokgen { p = new[] { ua + disY, ub + disY, ub + disY + alt, ua + disY + alt }, mat = Silme, n = new Vector3(dx, dy, 0f) });
                            s.cokgenler.Add(new Cokgen { p = new[] { ua + disY + alt, ub + disY + alt, ub + alt, ua + alt }, mat = Silme, n = new Vector3(0f, 0f, -1f) });
                        }
                    }
                }
            // baca ve çatı penceresi
            foreach (var p in bolge)
            {
                uint hh = Karma(p.x, p.y, k, tohum + 21) % 7;
                int orta = d[new Vector2Int(2 * p.x + 1, 2 * p.y + 1)];
                if (hh == 0) s.Koy("baca", p.x, p.y, z + H[orta], 0, r, 1f, 0.35f, 0.2f);
                else if (hh == 1 && (ct == CtKirma || ct == CtMansart) && !kume.Contains(new Vector2Int(p.x, p.y - 1)) && orta >= 1 && !sade)
                    s.Koy("cati_penceresi", p.x, p.y, z, 0, r, 1f, 0f, -A);
            }
        }

        // ---------------------------------------------------------------- sahne zemini (pastel_parcalar.py: zemin_yerlesim)

        static readonly Renkler SahneRenk = new Renkler
        {
            D = "#f6f0e2", d = "#e3dccb", C = "#c8553f", c = "#ad4835", K = "#3f7d74", T = "#c8553f", Y = "#8fbf7a", y = "#7da86b", a = "#afcd89", m = "#78a47b", k = "#42443d", g = "#5c8263",
        };

        public static float Kademe => Kut != null ? Kut.kademe : 1.2f;
        public static float KaldirimZ => Kut != null ? Kut.kaldirimZ : 0.12f;

        /// <summary>Sahne hücresinin ortası (model ekseni, metre).</summary>
        public static Vector2 SahneMerkezi(int n, int x, int y) => new Vector2((x - (n - 1) * 0.5f) * Hucre, (y - (n - 1) * 0.5f) * Hucre);

        /// <summary>
        /// u359 (C2-b): <paramref name="tur"/> hücrelerinin bağlı alanları (4 komşu). Her hücreye alanın sıralamada ilk hücresi (x, sonra y)
        /// ve sınır kutusu yazılır: { ax, ay, x0, y0, x1, y1 } (alan dışı: null). pastel_parcalar.py: zemin_alanlari ile AYNI.
        /// </summary>
        static int[,][] ZeminAlanlari(string[,] zt, int n, string tur)
        {
            var alan = new int[n, n][];
            var gezildi = new bool[n, n];
            var uye = new List<Vector2Int>();
            var yigin = new Stack<Vector2Int>();
            for (int x = 0; x < n; x++)
                for (int y = 0; y < n; y++)
                {
                    if (zt[x, y] != tur || gezildi[x, y]) continue;
                    uye.Clear(); yigin.Clear();
                    uye.Add(new Vector2Int(x, y)); yigin.Push(new Vector2Int(x, y));
                    gezildi[x, y] = true;
                    while (yigin.Count > 0)
                    {
                        var p = yigin.Pop();
                        for (int i = 0; i < 4; i++)
                        {
                            int qx = p.x + Yon[i].x, qy = p.y + Yon[i].y;
                            if (qx < 0 || qy < 0 || qx >= n || qy >= n || gezildi[qx, qy] || zt[qx, qy] != tur) continue;
                            gezildi[qx, qy] = true;
                            var q = new Vector2Int(qx, qy);
                            uye.Add(q); yigin.Push(q);
                        }
                    }
                    int x0 = x, y0 = y, x1 = x, y1 = y;
                    foreach (var q in uye) { x0 = Mathf.Min(x0, q.x); y0 = Mathf.Min(y0, q.y); x1 = Mathf.Max(x1, q.x); y1 = Mathf.Max(y1, q.y); }
                    var b = new[] { x, y, x0, y0, x1, y1 };
                    foreach (var q in uye) alan[q.x, q.y] = b;
                }
            return alan;
        }

        // u359: tarla ekinleri (pastel_parcalar.py: TARLA_TUR)
        static readonly string[] TarlaTur = { "surum", "bugday", "yesil" };

        /// <summary>
        /// Sahnenin zemin parçaları (pastel_parcalar.py: zemin_yerlesim ile AYNI, karma dahil). Boyanmamış hücre çim, kademe 0.
        /// Yol: komşuya göre şerit / yaya geçidi / T kavşağı ağzında yol ver çizgisi / rögar; yol (ya da otopark) olmayan kenarına
        /// kaldırım şeridi + bordür, kavşak köşesinde yuvarlatılmış bordür. Su: taş kenar (rıhtıma bakan kenarda yok). Rıhtım: suya bakan
        /// kenarda granit harpuşta. Tarla: alan başına yön ve ekin, kenarda çim payı. Otopark: alan başına park düzeni, bordür. Çit:
        /// komşu çite kol. Kademe farkı olan kenara toprak yamaç ya da taş istinat duvarı; sahnenin dış kenarına toprak etek.
        /// </summary>
        static void ZeminYerlesim(SahneTasarimi sh, List<Yer> yerler)
        {
            int n = Mathf.Clamp(sh.n, 1, 64);
            int tohum = sh.tohum;
            var zt = new string[n, n];
            var kad = new int[n, n];
            for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) zt[x, y] = "cim";
            if (sh.zemin != null)
                foreach (var h in sh.zemin)
                {
                    if (h.x < 0 || h.y < 0 || h.x >= n || h.y >= n) continue;
                    zt[h.x, h.y] = Bos(h.t) ? "cim" : h.t;
                    kad[h.x, h.y] = Mathf.Clamp(h.k, 0, 2);
                }
            var sert = new HashSet<string>(Kut.sertZemin ?? new[] { "yol", "kaldirim", "meydan", "su", "otopark", "rihtim" });
            float KADEME = Kut.kademe, ETEK = Kut.etek;
            var tarlaAlan = ZeminAlanlari(zt, n, "tarla");
            var otoparkAlan = ZeminAlanlari(zt, n, "otopark");

            string Tur(int x, int y) => x < 0 || y < 0 || x >= n || y >= n ? null : zt[x, y];
            // kaldırım ve bordür için yol sayılan türler (pastel_parcalar.py: YOL_BAGLANTI): otoparka yoldan girilir
            bool Baglanti(string v) => v == "yol" || v == "otopark";
            bool TamKavsak(int x, int y)
            {
                if (Tur(x, y) != "yol") return false;
                for (int i = 0; i < 4; i++) if (Tur(x + Yon[i].x, y + Yon[i].y) != "yol") return false;
                return true;
            }
            // (x, y)'den i yönünde ana yola dik giriliyor ve karşıda yol bitiyor mu (T kavşağı ağzı)?
            bool YolVer(int x, int y, int i)
            {
                var d = Yon[i];
                var p = Yon[(i + 1) % 4];
                int cx = x + d.x, cy = y + d.y, adim = 0;
                while (adim < 4 && Tur(cx, cy) == "yol" && Tur(cx + p.x, cy + p.y) == "yol" && Tur(cx - p.x, cy - p.y) == "yol")
                {
                    cx += d.x; cy += d.y; adim++;
                }
                return adim > 0 && Tur(cx, cy) != "yol";
            }
            void Koy(string ad, int x, int y, float z, int don = 0, float zs = 1f)
            {
                if (!parca.ContainsKey(ad)) return;
                Vector2 orta = SahneMerkezi(n, x, y);
                yerler.Add(new Yer { ad = ad, cx = orta.x, cy = orta.y, z = z, don = Mod(don, 4), zs = zs, kay = Vector2.zero, r = SahneRenk, olcek = 1f, aci = 0f, grup = "Govde", cam = 0 });
            }

            var yol = new bool[4];
            var bag = new bool[4];
            var su = new bool[4];
            var kom = new string[4];
            var ver = new List<int>(2);
            for (int x = 0; x < n; x++)
                for (int y = 0; y < n; y++)
                {
                    string t = zt[x, y];
                    int k = kad[x, y];
                    float z = k * KADEME;
                    for (int i = 0; i < 4; i++) kom[i] = Tur(x + Yon[i].x, y + Yon[i].y);
                    if (t == "yol")
                    {
                        Koy("z_yol", x, y, z);
                        int c = 0;
                        for (int i = 0; i < 4; i++) { yol[i] = kom[i] == "yol"; bag[i] = Baglanti(kom[i]); if (yol[i]) c++; }
                        bool yatay = yol[1] && yol[3], dikey = yol[0] && yol[2];
                        int eksen = -1;                                  // 0: y ekseni boyunca (ön–arka), 1: x ekseni boyunca
                        if (c == 1) eksen = (yol[0] || yol[2]) ? 0 : 1;
                        else if (yatay != dikey) eksen = yatay ? 1 : 0;
                        if (eksen >= 0)
                        {
                            bool kavsak = false;                         // yol boyunca komşu hücre kavşak içi mi
                            ver.Clear();                                 // T kavşağı ağzı: yol ver çizgisi bu yönlerde
                            for (int jj = 0; jj < 2; jj++)
                            {
                                int i = eksen == 1 ? (jj == 0 ? 1 : 3) : (jj == 0 ? 0 : 2);
                                if (!yol[i]) continue;
                                if (TamKavsak(x + Yon[i].x, y + Yon[i].y)) kavsak = true;
                                // u359: iki şeritli yolun öbür şeridi kavşağa değiyorsa zebra yolun bütün enine
                                for (int ll = 0; ll < 2; ll++)
                                {
                                    int j = eksen == 1 ? (ll == 0 ? 0 : 2) : (ll == 0 ? 1 : 3);
                                    if (yol[j] && TamKavsak(x + Yon[j].x + Yon[i].x, y + Yon[j].y + Yon[i].y)) kavsak = true;
                                }
                                if (YolVer(x, y, i)) ver.Add(i);
                            }
                            bool yan0 = eksen == 1 ? yol[0] : yol[3], yan1 = eksen == 1 ? yol[2] : yol[1];
                            if (ver.Count > 0) foreach (int i in ver) Koy("z_yolver", x, y, z, i);
                            else if (kavsak) Koy("z_gecit", x, y, z, eksen);
                            else if (!yan0 && !yan1) Koy("z_serit", x, y, z, eksen);                 // tek şeritli yol
                            else if (yan1 && !yan0) Koy("z_serit_kenar", x, y, z, eksen == 1 ? 0 : 3);   // iki şerit arası çizgi (bir kez)
                            if (!kavsak && ver.Count == 0 && Karma(x, y, 3, tohum) % 9 == 0) Koy("z_rogar", x, y, z, eksen);
                        }
                        for (int i = 0; i < 4; i++) if (!bag[i]) Koy("z_bordur", x, y, z, i);
                        for (int i = 0; i < 4; i++)
                        {
                            var a = Yon[(i + 3) % 4];
                            var b = Yon[i];
                            bool ya = bag[(i + 3) % 4], yb = bag[i];
                            if (!ya && !yb) Koy("z_bordur_kose", x, y, z, i);
                            else if (ya && !yb) Koy("z_bordur_uc", x, y, z, i);
                            else if (yb && !ya) Koy("z_bordur_son", x, y, z, (i + 3) % 4);
                            else if (!Baglanti(Tur(x + a.x + b.x, y + a.y + b.y))) Koy("z_bordur_kavis", x, y, z, i);   // kavşak köşesi
                        }
                    }
                    else if (t == "kaldirim") Koy("z_kaldirim", x, y, z);
                    else if (t == "meydan") Koy("z_meydan_" + Sec(Karma(x, y, 5, tohum), 2), x, y, z);
                    else if (t == "patika") Koy("z_patika", x, y, z, Sec(Karma(x, y, 6, tohum), 4));
                    else if (t == "su")
                    {
                        Koy("z_su", x, y, z, Sec(Karma(x, y, 7, tohum), 4));
                        for (int i = 0; i < 4; i++) su[i] = kom[i] == "su";
                        for (int i = 0; i < 4; i++) if (!su[i] && kom[i] != "rihtim") Koy("z_su_kenar", x, y, z, i);
                        for (int i = 0; i < 4; i++)
                        {
                            var a = Yon[(i + 3) % 4];
                            var b = Yon[i];
                            // köşe babası: köşenin çevresinde su olmayan bir hücre var ve hepsi rıhtım değil
                            string v0 = kom[(i + 3) % 4], v1 = kom[i], v2 = Tur(x + a.x + b.x, y + a.y + b.y);
                            bool cevre = v0 != "su" || v1 != "su" || v2 != "su";
                            bool rihtimDisi = (v0 != "su" && v0 != "rihtim") || (v1 != "su" && v1 != "rihtim") || (v2 != "su" && v2 != "rihtim");
                            if (cevre && rihtimDisi) Koy("z_su_kose", x, y, z, i);
                        }
                    }
                    else if (t == "rihtim")
                    {
                        Koy("z_rihtim", x, y, z);
                        for (int i = 0; i < 4; i++)
                        {
                            if (kom[i] != "su") continue;
                            int h = Sec(Karma(x, y, 11 + i, tohum), 6);
                            Koy(h == 0 ? "z_rihtim_baba" : h == 1 ? "z_rihtim_halka" : "z_rihtim_kenar", x, y, z, i);
                        }
                    }
                    else if (t == "tarla")
                    {
                        var al = tarlaAlan[x, y];
                        int e = Sec(Karma(al[0], al[1], 9, tohum), 2);           // sıra yönü: 0 y boyunca, 1 x boyunca
                        string ekin = TarlaTur[Sec(Karma(al[0], al[1], 10, tohum), 3)];
                        bool a0 = kom[e] == "tarla", a2 = kom[e + 2] == "tarla";
                        if (a0 && a2) Koy("z_tarla_" + ekin + "_tam", x, y, z, e);
                        else if (a0) Koy("z_tarla_" + ekin + "_uc", x, y, z, e + 2);
                        else if (a2) Koy("z_tarla_" + ekin + "_uc", x, y, z, e);
                        else Koy("z_tarla_" + ekin + "_iki", x, y, z, e);
                        for (int i = 0; i < 4; i++) if (kom[i] != "tarla") Koy("z_tarla_kenar", x, y, z, i);
                    }
                    else if (t == "otopark")
                    {
                        Koy("z_otopark", x, y, z);
                        var al = otoparkAlan[x, y];
                        int w = al[4] - al[2] + 1, hh = al[5] - al[3] + 1;
                        int e = w > hh ? 1 : hh > w ? 0 : Sec(Karma(al[0], al[1], 12, tohum), 2);   // 1: araç yolu x boyunca
                        int s_ = e == 1 ? x - al[2] : y - al[3], r_ = e == 1 ? y - al[3] : x - al[2];
                        int don = e == 1 ? 0 : 1;
                        string rol = null;
                        switch (r_ % 6)
                        {
                            case 0: rol = e == 1 ? "d0" : "d1"; break;
                            case 1: case 4: rol = "i"; break;
                            case 5: rol = e == 1 ? "d1" : "d0"; break;
                        }
                        if (rol != null) Koy("z_otopark_" + rol + "_" + (s_ % 6), x, y, z, don);
                        for (int i = 0; i < 4; i++) if (kom[i] != null && !Baglanti(kom[i])) Koy("z_otopark_bordur", x, y, z, i);
                    }
                    else if (t == "tarh") Koy("z_tarh_" + Sec(Karma(x, y, 8, tohum), 2), x, y, z);
                    else if (t == "cit")
                    {
                        Koy("z_cim_0", x, y, z);
                        Koy("z_cit_orta", x, y, z);
                        for (int i = 0; i < 4; i++) if (kom[i] == "cit") Koy("z_cit_kol", x, y, z, i);
                    }
                    else Koy("z_cim_" + Sec(Karma(x, y, 1, tohum), 3), x, y, z, Sec(Karma(x, y, 2, tohum), 4));
                    // yükselti kenarları ve sahnenin dış eteği
                    for (int i = 0; i < 4; i++)
                    {
                        int qx = x + Yon[i].x, qy = y + Yon[i].y;
                        if (qx < 0 || qy < 0 || qx >= n || qy >= n) Koy("z_etek", x, y, z, i, z + ETEK);
                        else if (kad[qx, qy] < k) Koy(sert.Contains(t) ? "z_istinat" : "z_yamac", x, y, z, i, (k - kad[qx, qy]) * KADEME);
                    }
                }
        }

        /// <summary>Sahnenin zemini + serbest süsleri tek mesh (binalar ayrı kurulur: AtolyeUretici.SahneKur). Kütüphane yoksa null.</summary>
        public static Mesh ZeminKur(SahneTasarimi sh, out List<string> malzemeAdlari)
        {
            malzemeAdlari = new List<string>();
            if (sh == null || Kut == null) return null;
            var gecici = ScriptableObject.CreateInstance<BinaTasarimi>();
            gecici.hideFlags = HideFlags.HideAndDontSave;
            gecici.ad = "sahne";
            gecici.tohum = sh.tohum;
            gecici.tur = "konut";
            if (sh.susler != null) gecici.susler.AddRange(sh.susler);
            var s = Yerlesim(gecici);
            UnityEngine.Object.DestroyImmediate(gecici);
            ZeminYerlesim(sh, s.yerler);
            var gruplar = Topla(s, false, g => "");
            if (!gruplar.TryGetValue("", out var y)) return null;
            return MeshYap(y, TemizAd(sh.ad) + "_zemin", 0f, out malzemeAdlari);
        }

        // ---------------------------------------------------------------- mesh

        static string Renkli(string ad, Renkler r)
        {
            int i = ad.IndexOf("_@", StringComparison.Ordinal);
            if (i < 0) return ad;
            string hex;
            switch (ad.Substring(i + 2))
            {
                case "D": hex = r.D; break;
                case "d": hex = r.d; break;
                case "C": hex = r.C; break;
                case "c": hex = r.c; break;
                case "T": hex = r.T; break;
                case "Y": hex = r.Y; break;
                case "y": hex = r.y; break;
                case "a": hex = r.a ?? r.Y; break;
                case "m": hex = r.m ?? r.y; break;
                case "k": hex = r.k; break;
                case "g": hex = r.g ?? r.y; break;
                default: hex = r.K; break;
            }
            return ad.Substring(0, i + 1) + hex.TrimStart('#');
        }

        /// <summary>u338: garaj stilinde ad rengi gerçek malzeme paletine çekilir (GercekciMalzeme; köşe renkleri de).</summary>
        static Color32 AddanRenk(string ad)
        {
            var ham = AddanRenkHam(ad);
            if (!GercekciMalzeme.Acik || ad.Contains("_Kose_")) return ham;
            Color32 g = GercekciMalzeme.Renk(ad, ham);
            g.a = ham.a;
            return g;
        }

        static Color32 AddanRenkHam(string ad)
        {
            int i = ad.LastIndexOf('_');
            if (i >= 0 && ad.Length - i - 1 >= 6 &&
                int.TryParse(ad.Substring(i + 1, 6), NumberStyles.HexNumber, CultureInfo.InvariantCulture, out int v))
                return new Color32((byte)(v >> 16), (byte)((v >> 8) & 255), (byte)(v & 255), 255);
            return new Color32(255, 255, 255, 255);
        }

        /// <summary>Model ekseninden (metre, Z yukarı, ön −Y) Unity model uzayına (Y yukarı, ön +Z).</summary>
        static Vector3 Unity(float mx, float my, float mz) => new Vector3(-mx, mz, -my);

        class Kenar
        {
            public byte mod;         // çevre animasyonu: kenarı ilk gören yüzün modu ve sabitleri (çizgi yüzeyle birlikte oynar)
            public Vector2 ab;
            public Vector3 a, b;
            public Yuzey sahip;      // çizginin yazılacağı grup: kenarı ilk gören yüzün grubu
            public List<(Vector3 n, Vector3 ic, Color32 renk)> yuzler = new List<(Vector3, Vector3, Color32)>(4);
        }

        static long Nicem(Vector3 p)
        {
            long x = Mathf.RoundToInt(p.x * 200f) + (1 << 20), y = Mathf.RoundToInt(p.y * 200f) + (1 << 20), z = Mathf.RoundToInt(p.z * 200f) + (1 << 20);
            return (x << 42) | (y << 21) | z;
        }

        /// <summary>Bir grubun (prefabdaki bir çocuğun) birikmiş geometrisi: yüzeyler malzemeye göre, kalem çizgileri ayrı.</summary>
        class Yuzey
        {
            public List<Vector3> kose = new List<Vector3>();
            public Dictionary<string, List<int>> alt = new Dictionary<string, List<int>>();
            // çevre animasyonu (yalnız animasyonlu köşesi olan grupta dolar): yüzey köşesi başına mod ve iki sabit;
            // çizgi köşelerinde mod cRenk'in alfasında, sabitler cAb'de
            public List<byte> mod;
            public List<Vector2> ab;
            public List<Vector2> cAb = new List<Vector2>();

            /// <summary>Yüzey köşesine animasyon modu yazar (listeler köşe sayısına kadar sıfırla doldurulur).</summary>
            public void Anim(int i, byte m, Vector2 sabit)
            {
                if (mod == null) { mod = new List<byte>(kose.Count); ab = new List<Vector2>(kose.Count); }
                while (mod.Count <= i) { mod.Add(0); ab.Add(Vector2.zero); }
                if (m > mod[i]) { mod[i] = m; ab[i] = sabit; }
            }

            public byte ModAl(int i) => mod != null && i < mod.Count ? mod[i] : (byte)0;
            public Vector2 AbAl(int i) => ab != null && i < ab.Count ? ab[i] : Vector2.zero;
            // kalem çizgileri alt-mesh'i: köşe, öbür uç (uv1), yan / uç (uv0), renk
            public List<Vector3> cKose = new List<Vector3>(), cDiger = new List<Vector3>();
            public List<Vector2> cUv = new List<Vector2>();
            public List<Color32> cRenk = new List<Color32>();
            public List<int> cUc = new List<int>();

            public List<int> Liste(string mat)
            {
                if (!alt.TryGetValue(mat, out var l)) { alt[mat] = l = new List<int>(); }
                return l;
            }
        }

        /// <summary>Gruplu kurulumun sonucu: grup adı → mesh ve alt-mesh malzeme adları; iç yerleşim planı.</summary>
        public class Kurulum
        {
            public Dictionary<string, Mesh> mesh = new Dictionary<string, Mesh>();
            public Dictionary<string, List<string>> malzeme = new Dictionary<string, List<string>>();
            public IcPlani plan;
            public TurVeri tur;
        }

        /// <summary>Kepenk mesh'inin kökü bu yükseklikte (model metresi): yukarı doğru sarılır.</summary>
        public const float KepenkKok = 2.3f;
        /// <summary>u358 (C1a): binanın kepenk kökü (zemin kat ölçeğiyle: kepenk parçası zemin katla birlikte düşeyde ölçeklenir).</summary>
        public static float KepenkKoku(IcPlani p) => KepenkKok * (p != null && p.zeminKat > 0f ? p.zeminKat / KatBoyu : 1f);

        /// <summary>
        /// Tasarımı tek mesh'e kurar. malzemeAdlari: alt-mesh sırasıyla malzeme adları (sonuncusu kalem çizgileri).
        /// hafifMi: uzak görünüm (ayrıntısız parçalar, yalnız uzun çizgiler; iç mekân yok). Kütüphane yoksa ya da tasarım boşsa null.
        /// icGoster: atölye önizlemesi için çatı / üst katlar ve kepenk atılır, iç mekân eklenir.
        /// </summary>
        public static Mesh Kur(BinaTasarimi t, bool hafifMi, out List<string> malzemeAdlari, bool icGoster = false, bool uzakMi = false)
        {
            malzemeAdlari = new List<string>();
            if (t == null || Kut == null) return null;
            if ((t.bloklar == null || t.bloklar.Count == 0) && (t.susler == null || t.susler.Count == 0)) return null;
            var s = Yerlesim(t);
            Func<string, string> sec;
            if (icGoster && !hafifMi) sec = g => (g == "Cati" || g == "Kepenk") ? null : "";
            else sec = g => GizliGrup(g) ? null : "";
            // uzakMi: en uzak görünüm (LOD2; hafifMi ile birlikte verilir): kütüphanede "uzak" hâli olan parçalar onunla kurulur
            var gruplar = Topla(s, hafifMi, sec, uzakMi);
            if (!gruplar.TryGetValue("", out var y)) return null;
            return MeshYap(y, t.ad + (uzakMi ? "_Uzak" : hafifMi ? "_Hafif" : ""), 0f, out malzemeAdlari);
        }

        /// <summary>
        /// Tasarımı prefabın çocuklarına göre ayrı mesh'lere kurar (yakın görünüm): Govde, Cati, Duvar_On/Sag/Arka/Sol, Ic,
        /// Ampul, Poset, Kepenk. Kalem çizgileri bütün bina üzerinden hesaplanır (gruplar arası ek yerleri çizilmez).
        /// </summary>
        public static Kurulum KurGruplu(BinaTasarimi t)
        {
            if (t == null || Kut == null) return null;
            if ((t.bloklar == null || t.bloklar.Count == 0) && (t.susler == null || t.susler.Count == 0)) return null;
            var s = Yerlesim(t);
            var gruplar = Topla(s, false, g => g);
            var k = new Kurulum { plan = s.plan, tur = s.T };
            foreach (var kv in gruplar)
            {
                var m = MeshYap(kv.Value, t.ad + "_" + kv.Key, kv.Key == "Kepenk" ? KepenkKoku(s.plan) : 0f, out var adlar);
                if (m == null) continue;
                k.mesh[kv.Key] = m;
                k.malzeme[kv.Key] = adlar;
            }
            return k;
        }

        /// <summary>
        /// Bir tasarımın oyun modeli için gereken bütün mesh'lerin ham verisi (u72). <see cref="HamKur"/> arka plan iş parçacığında
        /// çalışabilir: yerleşim bir kez hesaplanır, yakın (gruplu ya da tek), hafif ve uzak görünüm aynı yerleşimden çıkar.
        /// </summary>
        public class HamBina
        {
            public bool gruplu;                         // içi olan bina: grup → mesh (Govde, Cati, Duvar_*, Ic, ...)
            public Dictionary<string, MeshVeri> grup;
            public IcPlani plan;
            public TurVeri tur;
            public MeshVeri tek, hafif, uzak;           // tek: içsiz yakın görünüm (gruplu binada da, u75); hafif: LOD1; uzak: ağaç / çalı LOD2
            public MeshVeri uzakBina;                   // bina LOD2 (u72): bloklardan kutu gövde, cam şeridi, çatı

            /// <summary>u145: kullanılmadan atılırsa yerel belleği bırakır.</summary>
            public void YerelBirak()
            {
                tek?.YerelBirak(); hafif?.YerelBirak(); uzak?.YerelBirak(); uzakBina?.YerelBirak();
                if (grup != null) foreach (var g in grup.Values) g?.YerelBirak();
            }
        }

        /// <summary>
        /// Tasarımın ham mesh verisi (lod: hafif ve uzak görünüm de). Unity nesnesine dokunmaz: kütüphane (<see cref="Kut"/>) ana
        /// iş parçacığında yüklenmiş olmalı. Kütüphane yoksa ya da tasarım boşsa boş sonuç.
        /// </summary>
        public static HamBina HamKur(BinaTasarimi t, bool lod)
        {
            var h = new HamBina();
            if (t == null || kut == null) return h;
            if ((t.bloklar == null || t.bloklar.Count == 0) && (t.susler == null || t.susler.Count == 0)) return h;
            var s = Yerlesim(t);
            Func<string, string> gizle = g => GizliGrup(g) ? null : "";
            if (lod)
            {
                var gruplar = Topla(s, false, g => g);
                var d = new Dictionary<string, MeshVeri>();
                foreach (var kv in gruplar)
                {
                    var v = MeshVeriYap(kv.Value, t.ad + "_" + kv.Key, kv.Key == "Kepenk" ? KepenkKoku(s.plan) : 0f);
                    if (v != null) d[kv.Key] = v;
                }
                if (s.plan != null && s.plan.hucreler.Count > 0 && d.ContainsKey("Cati") && d.ContainsKey("Ic"))
                {
                    h.gruplu = true; h.grup = d; h.plan = s.plan; h.tur = s.T;
                }
            }
            // u75: içi olan (gruplu) binada da tek parça yakın görünüm: şehirde dükkân olmayan kopyalar onu kullanır (çatısı
            // kalkmaz, içi görünmez; parçalı model 6 renderer ve ~110 alt mesh, tek parça 1 renderer ve ~30 alt mesh)
            h.tek = Tekli(Topla(s, false, gizle), t.ad);
            if (!h.gruplu && h.tek == null) return h;
            if (lod)
            {
                h.hafif = Tekli(Topla(s, true, gizle), t.ad + "_Hafif");
                if (!h.gruplu && h.hafif != null && UzakVar(t)) h.uzak = Tekli(Topla(s, true, gizle, true), t.ad + "_Uzak");
                if (h.hafif != null && s.blok.Count > 0) h.uzakBina = UzakBinaVeri(s, t.ad + "_UzakBina");
            }
            // u76: ağaç ve çalılar (tek süslü, uzak görünümü olan tasarımlar): yaprak kümeleri fırça darbeli kartlarla
            if (!h.gruplu && UzakVar(t))
            {
                int tohum = t.ad != null ? t.ad.GetHashCode() : 0;
                YaprakKartla(h.tek, false, tohum);
                YaprakKartla(h.hafif, true, tohum);
                // u79: en uzak görünüm (LOD2, şehir kümelerinde birleşir) de az ve iri kartlı: alçak poligonlu top taç kalmasın
                YaprakKartla(h.uzak, true, tohum, true);
            }
            // u138: birleştirme, normaller ve sınır da burada (arka plan iş parçacığı)
            if (h.grup != null) foreach (var gv in h.grup.Values) Onhazirla(gv);
            Onhazirla(h.tek); Onhazirla(h.hafif); Onhazirla(h.uzak); Onhazirla(h.uzakBina);
            return h;
        }

        // ---------------------------------------------------------------- uzak bina (LOD2, u72)
        // Tam şehirde ekranda 75–90 milyon üçgen vardı: uzaktaki binalar bile "hafif" modelle (şablon başına binlerce üçgen)
        // çiziliyordu. Ekranda küçük kalan bina artık bloklarından kurulan basit modelle çizilir: her açık yüzde bir duvar,
        // her katta bir cam şeridi (gece ışıkları onu yakar), tepede çatı (eğimli tarzlarda alçak kırma). Malzeme adları
        // asıllarıyla aynı kalıbı kullanır (Pastel_Duvar_, Pastel_Cati_, Pastel_Cam_): mevsim, kar, kilit
        // solgunluğu ve gece ışıkları değişmeden çalışır. Kalem çizgisi yok (o boyda görünmüyor).

        const string UzakCamRengi = "bcd6f0";
        const float UzakCatiBoyu = 1.4f;   // eğimli çatının tepe yüksekliği (m); asıl çatılar 1,7–3,4 m

        static string Hex(string renk) => string.IsNullOrEmpty(renk) ? "ffffff" : renk.TrimStart('#');

        /// <summary>Model metresinden (x, y, z yukarı) Unity model uzayına.</summary>
        static Vector3 U(Vector2 p, float z) => Unity(p.x, p.y, z);

        /// <summary>Dörtgen ekler; üçgen sırası verilen dış normale göre çevrilir.</summary>
        static void UzakDortgen(Yuzey yz, string mat, Vector3 a, Vector3 b, Vector3 c, Vector3 d, Vector3 n)
        {
            int i = yz.kose.Count;
            yz.kose.Add(a); yz.kose.Add(b); yz.kose.Add(c); yz.kose.Add(d);
            var l = yz.Liste(mat);
            if (Vector3.Dot(Vector3.Cross(b - a, c - a), n) >= 0f) { l.Add(i); l.Add(i + 1); l.Add(i + 2); l.Add(i); l.Add(i + 2); l.Add(i + 3); }
            else { l.Add(i); l.Add(i + 2); l.Add(i + 1); l.Add(i); l.Add(i + 3); l.Add(i + 2); }
        }

        static void UzakUcgen(Yuzey yz, string mat, Vector3 a, Vector3 b, Vector3 c, Vector3 n)
        {
            int i = yz.kose.Count;
            yz.kose.Add(a); yz.kose.Add(b); yz.kose.Add(c);
            var l = yz.Liste(mat);
            if (Vector3.Dot(Vector3.Cross(b - a, c - a), n) >= 0f) { l.Add(i); l.Add(i + 1); l.Add(i + 2); }
            else { l.Add(i); l.Add(i + 2); l.Add(i + 1); }
        }

        /// <summary>Bina bloklarından uzak görünüm mesh'i (arka planda çalışabilir). Blok yoksa null.</summary>
        static MeshVeri UzakBinaVeri(Durum s, string ad)
        {
            float A = Hucre * 0.5f, KAT = KatBoyu;
            float orta = (Izgara - 1) * 0.5f;
            var yz = new Yuzey();
            var yukari = U(Vector2.zero, 1f) - U(Vector2.zero, 0f);
            foreach (var b in s.blok.Values)
            {
                if (b.tarz == Merdiven) continue;
                var r = s.RenkleriAl(b);
                string duvar = "Pastel_Duvar_" + Hex(r.D), cati = "Pastel_Cati_" + Hex(r.C);
                var m = new Vector2((b.x - orta) * Hucre, (b.y - orta) * Hucre);
                float z0 = s.KatZ(b.k), z1 = s.KatZ(b.k + 1), boy = z1 - z0;      // u358 (C1a): zemin kat yüksekliğiyle
                for (int i = 0; i < 4; i++)
                {
                    if (s.Dolu(b.x + Yon[i].x, b.y + Yon[i].y, b.k)) continue;
                    var d = new Vector2(Yon[i].x, Yon[i].y);
                    var tg = new Vector2(-d.y, d.x);
                    var yuz = m + d * A;
                    var n = U(d, 0f) - U(Vector2.zero, 0f);
                    UzakDortgen(yz, duvar, U(yuz - tg * A, z0), U(yuz + tg * A, z0), U(yuz + tg * A, z1), U(yuz - tg * A, z1), n);
                    if (b.tarz == Kaide) continue;
                    // cam şeridi: katın ortasında, duvardan biraz dışarıda. Tek cam grubu (Pastel_Cam_): bu uzaklıkta pencerelerin
                    // ayrı saatlerde yanması seçilmiyor, üç grup her binaya iki çizim komutu daha ekliyordu
                    string camMat = "Pastel_Cam_" + UzakCamRengi;
                    var cy = yuz + d * 0.03f;
                    float w = A * 0.62f, za = z0 + boy * 0.36f, zb = z0 + boy * 0.74f;
                    UzakDortgen(yz, camMat, U(cy - tg * w, za), U(cy + tg * w, za), U(cy + tg * w, zb), U(cy - tg * w, zb), n);
                }
                if (s.Var(b.x, b.y, b.k + 1)) continue;
                // çatı: düz terasta ve taş kaidede düz; öbür tarzlarda hücre başına alçak kırma
                var p00 = m + new Vector2(-A, -A); var p10 = m + new Vector2(A, -A); var p11 = m + new Vector2(A, A); var p01 = m + new Vector2(-A, A);
                if (b.ct == 4 || b.tarz == Kaide)
                {
                    UzakDortgen(yz, cati, U(p00, z1), U(p10, z1), U(p11, z1), U(p01, z1), yukari);
                    continue;
                }
                var tepe = U(m, z1 + UzakCatiBoyu);
                var kenar = new[] { p00, p10, p11, p01 };
                for (int i = 0; i < 4; i++)
                {
                    var a = kenar[i]; var c = kenar[(i + 1) % 4];
                    var dis = (a + c) * 0.5f - m;
                    var n = (U(dis, 0f) - U(Vector2.zero, 0f)).normalized + yukari;
                    UzakUcgen(yz, cati, U(a, z1), U(c, z1), tepe, n);
                }
            }
            // u124: arsa zemini uzakta da görünsün (hücre başına tek renkli dörtgen; yoksa uzaklaşınca bahçeler, otoparklar kaybolur)
            if (s.susler != null)
                foreach (var su in s.susler)
                {
                    if (su.ad == null || !ParselDuzeni.UzakRenk.TryGetValue(su.ad, out var zm)) continue;
                    var m = new Vector2(su.x, su.y);
                    UzakDortgen(yz, zm, U(m + new Vector2(-A, -A), 0.045f), U(m + new Vector2(A, -A), 0.045f), U(m + new Vector2(A, A), 0.045f),
                                U(m + new Vector2(-A, A), 0.045f), yukari);
                }
            return MeshVeriYap(yz, ad, 0f);
        }

        static MeshVeri Tekli(Dictionary<string, Yuzey> gruplar, string ad) => gruplar.TryGetValue("", out var y) ? MeshVeriYap(y, ad, 0f) : null;

        // ---------------------------------------------------------------- çevre animasyonu
        // Malzeme adındaki işaret → mod (Tools/Blender/pastel_parcalar.py "ANİMASYON İŞARETLERİ"; Resources/Gorsel/CevreAnimasyon.hlsl).
        public const byte AnimYok = 0, AnimSalin = 1, AnimHisir = 2, AnimTitrek = 3, AnimSaz = 4, AnimDalga = 5, AnimAkis = 6, AnimDoner = 7, AnimSark = 8;
        /// <summary>
        /// u101: açılan kapı / pencere kanadı (malzeme adında "_Kanat_"). Köşenin iki sabiti kanadın tipine göre paketlenir
        /// (<see cref="KanatPaket"/>; CevreAnimasyon.hlsl: CA_Kanat aynı paketi açar).
        /// </summary>
        public const byte AnimKanat = 9;
        /// <summary>Parçanın "kanat" dizisinde kanat başına sayı: [tip, v0, v1, a, b, c] (pastel_parcalar.py ile aynı).</summary>
        public const int KanatBoy = 6;
        public const int KanatKapi = 1, KanatPencere = 2, KanatSurgu = 3, KanatKayar = 4, KanatPerde = 5;

        /// <summary>Gölgelendiricinin açtığı paket: değer (±31,5 m) + 32 + 64 × kod. Kodlar: 0 / 1 kapı menteşesi (+ / −),
        /// 2 / 3 pencere menteşesi, 4 giyotin alt kanat, 5 kayar kapı, 6 perde.</summary>
        static float KanatPaket(float deger, int kod) => Mathf.Clamp(deger, -31.5f, 31.5f) + 32f + 64f * kod;

        /// <summary>Köşenin (parçanın köşe dizinindeki sırası) ait olduğu kanat (yoksa −1).</summary>
        static int KanatBul(float[] kanat, int kose)
        {
            for (int o = 0, ki = 0; o + KanatBoy <= kanat.Length; o += KanatBoy, ki++)
                if (kose >= kanat[o + 1] - 0.5f && kose < kanat[o + 2] - 0.5f) return ki;
            return -1;
        }

        /// <summary>Malzeme adındaki animasyon işaretinden köşe modu (işaret yoksa 0).</summary>
        public static byte AnimModu(string mat)
        {
            if (mat == null || mat.Length < 12) return AnimYok;
            if (mat.Contains("_Kanat_")) return AnimKanat;
            if (mat.Contains("_Hisir_")) return AnimHisir;
            if (mat.Contains("_Salin_")) return AnimSalin;
            if (mat.Contains("_Titrek_")) return AnimTitrek;
            if (mat.Contains("_Saz_")) return AnimSaz;
            if (mat.Contains("_Dalga_")) return AnimDalga;
            if (mat.Contains("_Akis_")) return AnimAkis;
            if (mat.Contains("_Doner_")) return AnimDoner;
            if (mat.Contains("_Sark_")) return AnimSark;
            return AnimYok;
        }

        /// <summary>Modun köşe rengi alfası (gölgelendirici: mod = (255 − alfa) / 24).</summary>
        public static byte AnimAlfa(byte mod) => (byte)(255 - 24 * mod);

        /// <summary>Köşe rengi alfasından mod (AtolyeBirlestirici: birleştirirken sabitleri taşımak için).</summary>
        public static byte AlfadanMod(byte alfa) => (byte)((255 - alfa + 12) / 24);

        /// <summary>Yerleşimi gruplara toplar. sec: yerleşim grubu → çıktı grubu (null: atla).</summary>
        /// <summary>Tasarım tek bir ağaç / çalı süsü mü ve kütüphanede en uzak görünümü (LOD2) var mı?</summary>
        public static bool UzakVar(BinaTasarimi t)
        {
            if (t == null || Kut == null || uzak == null || t.susler == null || t.susler.Count != 1) return false;
            if (t.bloklar != null && t.bloklar.Count > 0) return false;
            return !Bos(t.susler[0].ad) && uzak.TryGetValue(t.susler[0].ad, out var u) && u.v != null && u.v.Length > 0;
        }

        static Dictionary<string, Yuzey> Topla(Durum s, bool hafifMi, Func<string, string> sec, bool uzakMi = false)
        {
            float A = Hucre * 0.5f;
            var gruplar = new Dictionary<string, Yuzey>();
            Yuzey Grup(string ad)
            {
                if (!gruplar.TryGetValue(ad, out var g)) gruplar[ad] = g = new Yuzey();
                return g;
            }

            var gecici = new List<Vector3>();
            foreach (var y in s.yerler)
            {
                if (!parca.TryGetValue(y.ad, out var asil)) continue;
                string cikis = sec(y.grup ?? "Govde");
                if (cikis == null) continue;
                ParcaVeri pv = asil;
                if (hafifMi)
                {
                    bool atla = asil.grup == "ayrinti" || asil.grup == "harf" || asil.grup == "simge" || (asil.grup == "cevre" && asil.kucuk);
                    if (atla && y.ad != "tas_merdiven" && y.ad != "baca") continue;
                    if (hafif.TryGetValue(y.ad, out var hv) && hv.v != null && hv.v.Length > 0) pv = hv;
                    if (uzakMi && uzak.TryGetValue(y.ad, out var uv) && uv.v != null && uv.v.Length > 0) pv = uv;
                }
                var yz = Grup(cikis);
                bool karo = CatiKarolari.Contains(y.ad);
                float ca = Mathf.Cos(y.aci), sa = Mathf.Sin(y.aci);
                gecici.Clear();
                // parça ekseninden (ölçeklenmiş, metre) Unity model uzayına: açı, kaydırma, 90°'lik dönüşler, yerleşim kökü
                Vector3 Donustur(float px, float py, float pz)
                {
                    if (y.aci != 0f) { float tx = px * ca - py * sa; py = px * sa + py * ca; px = tx; }
                    if (karo)
                    {
                        px -= A * 0.5f; py -= A * 0.5f;
                        for (int q = 0; q < y.don; q++) { float tx = -py; py = px; px = tx; }
                        px += A * 0.5f + y.kay.x; py += A * 0.5f + y.kay.y;
                    }
                    else
                    {
                        px += y.kay.x; py += y.kay.y;
                        for (int q = 0; q < y.don; q++) { float tx = -py; py = px; px = tx; }
                    }
                    return Unity(y.cx + px, y.cy + py, y.z + pz * y.zs);
                }
                for (int i = 0; i + 2 < pv.v.Length; i += 3)
                    gecici.Add(Donustur(pv.v[i] * y.olcek, pv.v[i + 1] * y.olcek, pv.v[i + 2] * y.olcek));
                int bas = yz.kose.Count;
                yz.kose.AddRange(gecici);
                // çevre animasyonu: yerleşimin sabitleri (model uzayında, bu yerleşimin dönüşümüyle)
                Vector3 kokU = Donustur(0f, 0f, 0f);
                Vector3 capaU = pv.capa != null && pv.capa.Length >= 2 ? Donustur(pv.capa[0] * y.olcek, pv.capa[1] * y.olcek, 0f) : kokU;
                // faz yalnız yerleşimin yerinden (köşe sırasından değil): aynı ağacın yakın / hafif / uzak mesh'leri aynı fazda salınır
                float fazY = (Karma(Mathf.RoundToInt(kokU.x * 37f), Mathf.RoundToInt(kokU.z * 37f), Mathf.RoundToInt(kokU.y * 37f), 11) & 1023) * (6.2832f / 1024f);
                float sarkUst = float.NegativeInfinity;
                foreach (var a in pv.alt)
                    if (AnimModu(a.malzeme) == AnimSark)
                        for (int i = 0; i < a.uc.Length; i++) sarkUst = Mathf.Max(sarkUst, gecici[a.uc[i]].y);
                Vector2 Sabit(byte m)
                {
                    switch (m)
                    {
                        case AnimSalin: case AnimHisir: case AnimSaz: return new Vector2(kokU.y, fazY);
                        case AnimTitrek: return new Vector2(0f, fazY);
                        case AnimDalga: case AnimDoner: return new Vector2(capaU.x, capaU.z);
                        case AnimSark: return new Vector2(sarkUst, 0f);
                        default: return Vector2.zero;
                    }
                }
                // u101 açılan kanatlar: kanat başına iki sabit (yerleşimin dönüşümüyle, Unity model uzayında)
                Vector2[] kanatSabit = null;
                if (pv.kanat != null && pv.kanat.Length >= KanatBoy)
                {
                    kanatSabit = new Vector2[pv.kanat.Length / KanatBoy];
                    for (int ki = 0; ki < kanatSabit.Length; ki++)
                    {
                        int ko = ki * KanatBoy;
                        int tip = Mathf.RoundToInt(pv.kanat[ko]);
                        float ka = pv.kanat[ko + 3], kb = pv.kanat[ko + 4], kc = pv.kanat[ko + 5];
                        // pencerenin rastgele sayısı (0–1): yerleşime ve pencere no'suna bağlı (pastel_parcalar.py: kanat_orani)
                        float rast = (Karma(Mathf.RoundToInt(y.cx * 10f), Mathf.RoundToInt(y.cy * 10f), Mathf.RoundToInt(y.z * 10f) + y.don * 7919,
                                            97 + Mathf.RoundToInt(kc)) & 1023) / 1024f;
                        switch (tip)
                        {
                            case KanatKapi:
                            case KanatPencere:
                            {
                                // menteşe: düşey eksen (x, z); açının işareti koda girer (eksen çevirisi yatay düzlemde dönüş yönünü korur)
                                Vector3 mnt = Donustur(ka * y.olcek, kb * y.olcek, 0f);
                                kanatSabit[ki] = new Vector2(KanatPaket(mnt.x, (tip == KanatKapi ? 0 : 2) + (kc < 0f ? 1 : 0)), mnt.z);
                                break;
                            }
                            case KanatSurgu:
                                kanatSabit[ki] = new Vector2(KanatPaket(ka * y.olcek * y.zs, 4), rast);
                                break;
                            case KanatKayar:
                            {
                                Vector3 kay = Donustur(ka * y.olcek, kb * y.olcek, 0f) - kokU;
                                kanatSabit[ki] = new Vector2(KanatPaket(kay.x, 5), kay.z);
                                break;
                            }
                            case KanatPerde:
                                kanatSabit[ki] = new Vector2(KanatPaket(y.z + ka * y.olcek * y.zs, 6), rast);
                                break;
                            default:
                                kanatSabit[ki] = new Vector2(KanatPaket(0f, 4), 2f);     // bilinmeyen tip: hiç açılmaz
                                break;
                        }
                    }
                }
                foreach (var a in pv.alt)
                {
                    string mat = Renkli(a.malzeme, y.r);
                    byte am = AnimModu(a.malzeme);
                    Vector2 asb = Sabit(am);
                    // pencere camları üç ışık grubuna dağılır (GeceIsiklari her grubu ayrı saatte yakar / söndürür)
                    if (y.cam != 0 && mat.StartsWith("Pastel_Cam_")) mat = "Pastel_Cam" + (y.cam + 1) + "_" + mat.Substring(11);
                    if (mat.StartsWith("Pastel_Kabuk_"))
                    {
                        // ters kabuk: çizgi alt-mesh'ine, açılmayan (uv.x = 0) üçgenler olarak
                        if (hafifMi) continue;
                        Color32 kr = AddanRenk(mat);
                        kr.a = AnimAlfa(am);          // kabuk da yüzeyle birlikte oynar
                        // yaprak döken tacın kabuğu: uv.y = 2 işaretiyle yazılır, kışın PastelCizgi gizler (_PastelKis)
                        var kUv = new Vector2(0f, mat.StartsWith("Pastel_Kabuk_Dok_") ? 2f : 0f);
                        for (int i = 0; i + 2 < a.uc.Length; i += 3)
                        {
                            int cb = yz.cKose.Count;
                            for (int q = 0; q < 3; q++)
                            {
                                Vector3 p = gecici[a.uc[i + q]];
                                yz.cKose.Add(p); yz.cDiger.Add(p); yz.cUv.Add(kUv); yz.cRenk.Add(kr); yz.cAb.Add(asb);
                            }
                            yz.cUc.Add(cb); yz.cUc.Add(cb + 2); yz.cUc.Add(cb + 1);
                        }
                        continue;
                    }
                    var l = yz.Liste(mat);
                    // eksen çevirisi yönü ters çevirir: üçgen sırası da ters
                    for (int i = 0; i + 2 < a.uc.Length; i += 3) { l.Add(bas + a.uc[i]); l.Add(bas + a.uc[i + 2]); l.Add(bas + a.uc[i + 1]); }
                    if (am == AnimKanat)
                    {
                        // kanadı tanımlanmamış köşe (ör. uzak görünüm) yerinde kalır
                        if (kanatSabit != null)
                            for (int i = 0; i < a.uc.Length; i++)
                            {
                                int ki = KanatBul(pv.kanat, a.uc[i]);
                                if (ki >= 0 && ki < kanatSabit.Length) yz.Anim(bas + a.uc[i], am, kanatSabit[ki]);
                            }
                        AnimMalzeme(mat);
                    }
                    else if (am != AnimYok)
                    {
                        for (int i = 0; i < a.uc.Length; i++) yz.Anim(bas + a.uc[i], am, asb);
                        AnimMalzeme(mat);
                    }
                }
            }
            foreach (var c in s.cokgenler)
            {
                string cikis = sec(c.grup ?? "Cati");
                if (cikis == null) continue;
                var yz = Grup(cikis);
                var p = c.p;
                Vector3 nn = Vector3.Cross(p[1] - p[0], p[2] - p[0]);
                bool ters = Vector3.Dot(nn, c.n) < 0f;
                int bas = yz.kose.Count;
                for (int i = 0; i < p.Length; i++)
                {
                    var q = ters ? p[p.Length - 1 - i] : p[i];
                    yz.kose.Add(Unity(q.x, q.y, q.z));
                }
                var l = yz.Liste(c.mat);
                for (int i = 1; i + 1 < p.Length; i++) { l.Add(bas); l.Add(bas + i + 1); l.Add(bas + i); }
            }
            foreach (var k in s.kutular)
            {
                string cikis = sec(k.grup ?? "Cati");
                if (cikis == null) continue;
                var yz = Grup(cikis);
                KutuEkle(yz.kose, yz.Liste(k.mat), k);
            }

            // ---- kalem çizgileri: sert ve açık kenarlar (pastel_parcalar.py: kenarlar), bütün gruplar birlikte
            var grupAdlari = new List<string>(gruplar.Keys);
            grupAdlari.Sort(string.CompareOrdinal);
            var kenarlar = new Dictionary<(long, long), Kenar>();
            foreach (string ga in grupAdlari)
            {
                var yz = gruplar[ga];
                var adlar = new List<string>(yz.alt.Keys);
                adlar.Sort(string.CompareOrdinal);
                foreach (string mat in adlar)
                {
                    if (mat.Contains("_Yazi_") || mat.Contains("_Iz_")) continue;       // yazı ve "iz" yüzeyleri kontur almaz
                    Color32 renk = CizgiRengi(AddanRenk(mat));
                    var l = yz.alt[mat];
                    for (int i = 0; i + 2 < l.Count; i += 3)
                    {
                        Vector3 p0 = yz.kose[l[i]], p1 = yz.kose[l[i + 1]], p2 = yz.kose[l[i + 2]];
                        Vector3 n = Vector3.Cross(p1 - p0, p2 - p0);
                        if (n.sqrMagnitude < 1e-12f) continue;
                        n.Normalize();
                        byte km = yz.ModAl(l[i]);
                        Vector2 kab = yz.AbAl(l[i]);
                        KenarEkle(kenarlar, yz, p0, p1, p2, n, renk, km, kab);
                        KenarEkle(kenarlar, yz, p1, p2, p0, n, renk, km, kab);
                        KenarEkle(kenarlar, yz, p2, p0, p1, n, renk, km, kab);
                    }
                }
            }
            float enKisa = hafifMi ? 0.9f : EnKisa;
            foreach (var ke in kenarlar.Values)
            {
                if ((ke.a - ke.b).sqrMagnitude < enKisa * enKisa) continue;
                var L = ke.yuzler;
                bool ciz = L.Count == 1;
                if (!ciz)
                {
                    bool dikis = false, keskin = false;
                    for (int i = 0; i < L.Count; i++)
                        for (int j = i + 1; j < L.Count; j++)
                        {
                            float dn = Vector3.Dot(L[i].n, L[j].n);
                            if (dn > 0.985f && Vector3.Dot(L[i].ic, L[j].ic) < -0.5f) dikis = true;
                            if (dn < 0.906f) keskin = true;
                        }
                    ciz = keskin && !dikis;
                }
                if (!ciz) continue;
                var yz = ke.sahip;
                int cb = yz.cKose.Count;
                Color32 renk = L[0].renk;
                renk.a = AnimAlfa(ke.mod);
                for (int q = 0; q < 4; q++) yz.cAb.Add(ke.ab);
                // kademeli kalınlık: uv.x'in büyüklüğü şeridin yarı genişliğini ölçekler (PastelCizgi: yana açma = uv.x × kalınlık)
                float kal = hafifMi ? 1f : (ke.a - ke.b).sqrMagnitude >= KalinBoy * KalinBoy ? Kalin : Ince;
                yz.cKose.Add(ke.a); yz.cDiger.Add(ke.b); yz.cUv.Add(new Vector2(-kal, 1f)); yz.cRenk.Add(renk);
                yz.cKose.Add(ke.a); yz.cDiger.Add(ke.b); yz.cUv.Add(new Vector2(kal, 1f)); yz.cRenk.Add(renk);
                yz.cKose.Add(ke.b); yz.cDiger.Add(ke.a); yz.cUv.Add(new Vector2(-kal, -1f)); yz.cRenk.Add(renk);
                yz.cKose.Add(ke.b); yz.cDiger.Add(ke.a); yz.cUv.Add(new Vector2(kal, -1f)); yz.cRenk.Add(renk);
                yz.cUc.Add(cb); yz.cUc.Add(cb + 1); yz.cUc.Add(cb + 2); yz.cUc.Add(cb + 2); yz.cUc.Add(cb + 1); yz.cUc.Add(cb + 3);
            }
            return gruplar;
        }

        /// <summary>
        /// Bir mesh'in ham dizileri: arka plan iş parçacığında hazırlanır (Unity nesnesi yok), ana iş parçacığında
        /// <see cref="MeshOlustur"/> ile Mesh'e dönüşür (u72).
        /// </summary>
        public class MeshVeri
        {
            public string ad;
            public List<Vector3> kose, uv1;
            public List<Color32> renk;
            public List<Vector2> uv0;          // animasyonsuz mesh
            public List<Vector4> uv0a;         // çevre animasyonlu mesh (zw: animasyon sabitleri)
            public List<List<int>> ucgen;      // alt-mesh başına üçgenler (sonuncusu kalem çizgileri, varsa)
            public List<string> malzemeAdlari;
            // u138: arka planda hazırlanan (Onhazirla): köşe normalleri ve sınır; varsa ana iş parçacığı yeniden hesaplamaz
            public List<Vector3> normal;
            public Bounds sinir;
            public bool hazir;
            // u138: GPU'ya tek seferde yüklenecek hazır tamponlar (Onhazirla): iç içe köşe dizisi, indeksler, alt mesh tanımları
            public KoseD2[] tampon2;
            public KoseD4[] tampon4;
            public ushort[] indeks16;
            public int[] indeks32;
            public UnityEngine.Rendering.SubMeshDescriptor[] altlar;
            // u145: önbellekten okunan köşe ve indeks verisi yerel bellekte (çöp toplayıcı görmez; derlenmiş oyunda yükleme
            // sırasında yüzlerce tam GC oluyordu). MeshOlustur kullanır ve bırakır.
            public Unity.Collections.NativeArray<byte> yerelKose, yerelIndeks;
            public int yerelKoseSayisi, yerelIndeksSayisi;
            public bool yerelD4, yerelI32;

            /// <summary>u145: yerel belleği bırakır (kullanılmadan atılan veri için).</summary>
            public void YerelBirak()
            {
                if (yerelKose.IsCreated) yerelKose.Dispose();
                if (yerelIndeks.IsCreated) yerelIndeks.Dispose();
                AtolyeOnbellek.YerelKayitSil(this);   // u158
            }
        }

        // u138: köşe düzeni (Unity sırası: konum, normal, renk, uv0, uv1). Animasyonsuz mesh'te uv0 iki, animasyonluda dört bileşen.
        [System.Runtime.InteropServices.StructLayout(System.Runtime.InteropServices.LayoutKind.Sequential)]
        public struct KoseD2 { public Vector3 p, n; public Color32 c; public Vector2 uv0; public Vector3 uv1; }
        [System.Runtime.InteropServices.StructLayout(System.Runtime.InteropServices.LayoutKind.Sequential)]
        public struct KoseD4 { public Vector3 p, n; public Color32 c; public Vector4 uv0; public Vector3 uv1; }

        static readonly UnityEngine.Rendering.VertexAttributeDescriptor[] Duzen2 =
        {
            new UnityEngine.Rendering.VertexAttributeDescriptor(UnityEngine.Rendering.VertexAttribute.Position, UnityEngine.Rendering.VertexAttributeFormat.Float32, 3),
            new UnityEngine.Rendering.VertexAttributeDescriptor(UnityEngine.Rendering.VertexAttribute.Normal, UnityEngine.Rendering.VertexAttributeFormat.Float32, 3),
            new UnityEngine.Rendering.VertexAttributeDescriptor(UnityEngine.Rendering.VertexAttribute.Color, UnityEngine.Rendering.VertexAttributeFormat.UNorm8, 4),
            new UnityEngine.Rendering.VertexAttributeDescriptor(UnityEngine.Rendering.VertexAttribute.TexCoord0, UnityEngine.Rendering.VertexAttributeFormat.Float32, 2),
            new UnityEngine.Rendering.VertexAttributeDescriptor(UnityEngine.Rendering.VertexAttribute.TexCoord1, UnityEngine.Rendering.VertexAttributeFormat.Float32, 3),
        };
        static readonly UnityEngine.Rendering.VertexAttributeDescriptor[] Duzen4 =
        {
            new UnityEngine.Rendering.VertexAttributeDescriptor(UnityEngine.Rendering.VertexAttribute.Position, UnityEngine.Rendering.VertexAttributeFormat.Float32, 3),
            new UnityEngine.Rendering.VertexAttributeDescriptor(UnityEngine.Rendering.VertexAttribute.Normal, UnityEngine.Rendering.VertexAttributeFormat.Float32, 3),
            new UnityEngine.Rendering.VertexAttributeDescriptor(UnityEngine.Rendering.VertexAttribute.Color, UnityEngine.Rendering.VertexAttributeFormat.UNorm8, 4),
            new UnityEngine.Rendering.VertexAttributeDescriptor(UnityEngine.Rendering.VertexAttribute.TexCoord0, UnityEngine.Rendering.VertexAttributeFormat.Float32, 4),
            new UnityEngine.Rendering.VertexAttributeDescriptor(UnityEngine.Rendering.VertexAttribute.TexCoord1, UnityEngine.Rendering.VertexAttributeFormat.Float32, 3),
        };

        // ---------------------------------------------------------------- boyalı yaprak kartları (u76)
        // Ağacın yaprak yüzeyleri (Pastel_Yaprak_*) yerine aynı yerlere küme küme küçük yaprak kartları dizilir; kartlar
        // KuryeTycoon/BoyaliYaprak ile çizilir (fırça darbeli leke, küresel ışık, mevsim rengi gölgelendiricide). Kümeler ağacın
        // kendi yaprak köşelerinden bulunur (ızgara hücreleri): taçın biçimi ve boyu aynı kalır. Yaprak konturları
        // (Pastel_Kabuk_*, gövdeninki hariç) ve kalem çizgileri kaldırılır (yeni tarzda kontur yok). İğne yapraklılar
        // (Pastel_Igne_*) olduğu gibi kalır. Arka plan iş parçacığında çalışabilir (Unity nesnesine dokunmaz).

        /// <summary>Kart malzemesi adı öneki: AtolyeKurucu.Malzeme bu adla BoyaliYaprak gölgelendiricisini kurar.</summary>
        public const string YaprakKartOnek = "Pastel_YaprakKart_";

        static void YaprakKartla(MeshVeri v, bool hafif, int tohum, bool uzak = false)
        {
            if (v == null || v.malzemeAdlari == null || v.ucgen == null) return;
            var yaprak = new List<int>();
            int enCok = -1, enCokSay = 0;
            bool dok = false, igne = false;
            for (int i = 0; i < v.malzemeAdlari.Count && i < v.ucgen.Count; i++)
            {
                string ad = v.malzemeAdlari[i];
                if (ad == null || !ad.StartsWith("Pastel_Yaprak_")) continue;
                yaprak.Add(i);
                if (ad.Contains("_Dok_")) dok = true;
                if (v.ucgen[i].Count > enCokSay) { enCokSay = v.ucgen[i].Count; enCok = i; }
            }
            // u78: yaprağı olmayan iğne yapraklı (çam, servi) da kartlanır: örnek dioramada sert, koyu koni yok
            if (yaprak.Count == 0)
            {
                for (int i = 0; i < v.malzemeAdlari.Count && i < v.ucgen.Count; i++)
                {
                    string ad = v.malzemeAdlari[i];
                    if (ad == null || !ad.StartsWith("Pastel_Igne_")) continue;
                    yaprak.Add(i);
                    if (v.ucgen[i].Count > enCokSay) { enCokSay = v.ucgen[i].Count; enCok = i; }
                }
                igne = yaprak.Count > 0;
            }
            if (yaprak.Count == 0 || enCok < 0) return;

            // yaprak köşeleri ve sınırları
            var noktalar = new List<Vector3>();
            var gorulen = new HashSet<int>();
            foreach (int i in yaprak)
                foreach (int k in v.ucgen[i])
                    if (k >= 0 && k < v.kose.Count && gorulen.Add(k)) noktalar.Add(v.kose[k]);
            if (noktalar.Count < 4) return;
            Vector3 mn = noktalar[0], mx = noktalar[0];
            foreach (var p in noktalar) { mn = Vector3.Min(mn, p); mx = Vector3.Max(mx, p); }
            var boyut = mx - mn;
            float C = Mathf.Clamp(Mathf.Max(boyut.x, Mathf.Max(boyut.y, boyut.z)) / (uzak ? 2.5f : 4.5f), 0.35f, uzak ? 2.5f : 1.4f);

            // ızgara kümeleri: merkez (ağırlık merkezi) ve yarıçap (köşelerin ortalama uzaklığı)
            var top = new Dictionary<Vector3Int, (Vector3 t, int n)>();
            Vector3Int Hucre(Vector3 p) => new Vector3Int(Mathf.FloorToInt((p.x - mn.x) / C), Mathf.FloorToInt((p.y - mn.y) / C), Mathf.FloorToInt((p.z - mn.z) / C));
            foreach (var p in noktalar)
            {
                var h = Hucre(p);
                top.TryGetValue(h, out var a);
                top[h] = (a.t + p, a.n + 1);
            }
            var uzak2 = new Dictionary<Vector3Int, float>();
            foreach (var p in noktalar)
            {
                var h = Hucre(p);
                var m = top[h].t / top[h].n;
                uzak2.TryGetValue(h, out float d);
                uzak2[h] = d + (p - m).sqrMagnitude;
            }

            if (v.uv0a == null)
            {
                v.uv0a = new List<Vector4>(v.kose.Count);
                if (v.uv0 != null) foreach (var u in v.uv0) v.uv0a.Add(new Vector4(u.x, u.y, 0f, 0f));
                while (v.uv0a.Count < v.kose.Count) v.uv0a.Add(Vector4.zero);
                v.uv0 = null;
            }

            var rng = new System.Random(tohum ^ (hafif ? 0x5bd1e995 : 0x1b873593));
            float R() => (float)rng.NextDouble() * 2f - 1f;
            Vector3 Rasgele()
            {
                Vector3 p;
                do p = new Vector3(R(), R(), R()); while (p.sqrMagnitude > 1f || p.sqrMagnitude < 1e-4f);
                return p;
            }
            var kart = new List<int>();
            var hucreler = new List<Vector3Int>(top.Keys);
            hucreler.Sort((a, b) => a.x != b.x ? a.x.CompareTo(b.x) : a.y != b.y ? a.y.CompareTo(b.y) : a.z.CompareTo(b.z));   // sıra sabit (aynı ağaç her seferinde aynı)
            foreach (var h in hucreler)
            {
                var (t, n) = top[h];
                if (n < (uzak ? 1 : 3)) continue;
                var merkez = t / n;
                float r = Mathf.Clamp(Mathf.Sqrt(uzak2[h] / n) * 1.35f, 0.18f, C * 0.95f);
                float yogun = Mathf.Min(1f, n / 12f);
                // u78: örnek dioramadaki yoğunluk (küme başına ~120 kart, yarıçap ~0,8 m): eskiden 4–6 kat seyrekti, taç iri
                // kart parçalarından oluşuyordu
                int adet = Mathf.Clamp(Mathf.RoundToInt(r * r * (hafif ? 50f : 150f) * Mathf.Lerp(0.6f, 1f, yogun)), hafif ? 10 : 30, hafif ? 60 : 150);
                float kartBoyu = r * (hafif ? 0.62f : 0.42f);
                if (uzak) { r = Mathf.Max(r, C * 0.5f); adet = Mathf.Clamp(Mathf.RoundToInt(r * r * 10f), 6, 18); kartBoyu = r * 0.8f; }
                for (int i = 0; i < adet; i++)
                {
                    var d = Rasgele();
                    if (d.y < -0.4f) d.y *= 0.5f;                                // alt yüz basık
                    float uz = Mathf.Lerp(0.35f, 1f, Mathf.Sqrt((float)rng.NextDouble())) * r;
                    var o = merkez + d.normalized * uz;
                    var normal = (d.normalized + Rasgele() * 0.6f).normalized;
                    var sag = Vector3.Cross(normal, Rasgele()).normalized;
                    var ust = Vector3.Cross(normal, sag).normalized;
                    float s = kartBoyu * (0.7f + (float)rng.NextDouble() * 0.6f) * 0.5f;
                    sag *= s; ust *= s;
                    // renk çeşitlemesi: çoğu ±%10, birkaçı yeşilimsi ya da kurumuş (taç tek renk olmasın)
                    float ton = 0.78f + (float)rng.NextDouble() * 0.16f;
                    float rr = ton, gg = ton, bb = ton;
                    double sans = rng.NextDouble();
                    if (sans < 0.10) { rr *= 0.62f; bb *= 0.55f; }
                    else if (sans < 0.18) { rr *= 0.72f; gg *= 0.62f; bb *= 0.6f; }
                    var renk = new Color32((byte)(rr * 255f), (byte)(gg * 255f), (byte)(bb * 255f), (byte)rng.Next(256));
                    int b0 = v.kose.Count;
                    v.kose.Add(o - sag - ust); v.kose.Add(o + sag - ust); v.kose.Add(o + sag + ust); v.kose.Add(o - sag + ust);
                    v.uv0a.Add(new Vector4(0f, 0f, r, 0f)); v.uv0a.Add(new Vector4(1f, 0f, r, 0f));
                    v.uv0a.Add(new Vector4(1f, 1f, r, 0f)); v.uv0a.Add(new Vector4(0f, 1f, r, 0f));
                    for (int j = 0; j < 4; j++) { v.renk.Add(renk); v.uv1.Add(merkez); }
                    kart.Add(b0); kart.Add(b0 + 1); kart.Add(b0 + 2); kart.Add(b0); kart.Add(b0 + 2); kart.Add(b0 + 3);
                }
            }
            if (kart.Count == 0) return;

            // yaprak yüzeyleri, yaprak konturları ve kalem çizgileri çıkar; kartlar tek alt mesh olarak eklenir
            string renkAd = v.malzemeAdlari[enCok];
            string hex = renkAd.Substring(renkAd.LastIndexOf('_') + 1);
            var yeniUc = new List<List<int>>();
            var yeniAd = new List<string>();
            for (int i = 0; i < v.malzemeAdlari.Count && i < v.ucgen.Count; i++)
            {
                string ad = v.malzemeAdlari[i];
                if (ad.StartsWith("Pastel_Yaprak_") || ad.StartsWith("Pastel_Cizgi") || (ad.StartsWith("Pastel_Kabuk_") && !ad.Contains("_Salin_"))) continue;
                if (igne && ad.StartsWith("Pastel_Igne_")) continue;
                yeniUc.Add(v.ucgen[i]);
                yeniAd.Add(ad);
            }
            yeniUc.Add(kart);
            yeniAd.Add(YaprakKartOnek + (igne ? "Igne_" : dok ? "Dok_" : "") + hex);
            v.ucgen = yeniUc;
            v.malzemeAdlari = yeniAd;
        }

        static void TaniEkle(int once, List<string> adlar)
        {
            lock (kalanEtiket)
            {
                taniMesh++; taniOnce += once; taniSonra += adlar.Count;
                foreach (var ad in adlar)
                {
                    if (ad == null || ad.Contains("_Kose_")) continue;
                    var p = ad.Split('_');
                    string et = p.Length > 1 ? p[0] + "_" + p[1] : ad;
                    if (AnimModu(ad) != AnimYok) et += "(anim)";
                    kalanEtiket.TryGetValue(et, out int c);
                    kalanEtiket[et] = c + 1;
                }
            }
        }

        /// <summary>Grubun mesh'i: önce yüzey köşeleri (beyaz köşe rengi), sonra çizgi köşeleri. yKaydir: kök bu yüksekliğe taşınır.</summary>
        static Mesh MeshYap(Yuzey yz, string ad, float yKaydir, out List<string> malzemeAdlari)
        {
            return MeshOlustur(MeshVeriYap(yz, ad, yKaydir), out malzemeAdlari);
        }

        /// <summary>Ham diziler → Mesh (yalnız ana iş parçacığında). Veri yoksa null.</summary>
        /// <summary>u151: veri önbellekten yerel belleğe okunmuş mu (YerelYaz ile mesh'e yazılabilir).</summary>
        public static bool YerelHazir(MeshVeri v) => v != null && v.hazir && v.altlar != null && v.yerelKose.IsCreated && v.yerelIndeks.IsCreated;

        /// <summary>u151: yerel tamponları verilen (boş ya da ertelenmiş) mesh'e yazar ve yerel belleği bırakır.</summary>
        public static void YerelYaz(Mesh ym, MeshVeri v)
        {
            const UnityEngine.Rendering.MeshUpdateFlags yb = UnityEngine.Rendering.MeshUpdateFlags.DontRecalculateBounds |
                UnityEngine.Rendering.MeshUpdateFlags.DontValidateIndices | UnityEngine.Rendering.MeshUpdateFlags.DontNotifyMeshUsers;
            int kn2 = v.yerelKoseSayisi;
            if (v.yerelD4)
            {
                ym.SetVertexBufferParams(kn2, Duzen4);
                ym.SetVertexBufferData(v.yerelKose.Reinterpret<KoseD4>(1), 0, 0, kn2, 0, yb);
            }
            else
            {
                ym.SetVertexBufferParams(kn2, Duzen2);
                ym.SetVertexBufferData(v.yerelKose.Reinterpret<KoseD2>(1), 0, 0, kn2, 0, yb);
            }
            int ixn = v.yerelIndeksSayisi;
            if (v.yerelI32)
            {
                ym.SetIndexBufferParams(ixn, UnityEngine.Rendering.IndexFormat.UInt32);
                ym.SetIndexBufferData(v.yerelIndeks.Reinterpret<int>(1), 0, 0, ixn, yb);
            }
            else
            {
                ym.SetIndexBufferParams(ixn, UnityEngine.Rendering.IndexFormat.UInt16);
                ym.SetIndexBufferData(v.yerelIndeks.Reinterpret<ushort>(1), 0, 0, ixn, yb);
            }
            ym.subMeshCount = v.altlar.Length;
            for (int i = 0; i < v.altlar.Length; i++) ym.SetSubMesh(i, v.altlar[i], yb);
            ym.bounds = v.sinir;
            v.YerelBirak();
        }

        public static Mesh MeshOlustur(MeshVeri v, out List<string> malzemeAdlari)
        {
            malzemeAdlari = new List<string>();
            if (v == null) return null;
            var sw = System.Diagnostics.Stopwatch.StartNew();
            if (YerelHazir(v))
            {
                // u145: önbellekten yerel belleğe okunmuş tamponlar
                var ym = new Mesh { name = v.ad };
                YerelYaz(ym, v);
                malzemeAdlari = new List<string>(v.malzemeAdlari);
                MeshKurMs += sw.Elapsed.TotalMilliseconds;
                return ym;
            }
            if (v.hazir && v.altlar != null && (v.tampon2 != null || v.tampon4 != null))
            {
                // u138: tamponlar arka planda hazır: tek kopya, doğrulama ve yeniden hesap yok
                var hm = new Mesh { name = v.ad };
                const UnityEngine.Rendering.MeshUpdateFlags bayrak = UnityEngine.Rendering.MeshUpdateFlags.DontRecalculateBounds |
                    UnityEngine.Rendering.MeshUpdateFlags.DontValidateIndices | UnityEngine.Rendering.MeshUpdateFlags.DontNotifyMeshUsers;
                int kn = v.tampon4 != null ? v.tampon4.Length : v.tampon2.Length;   // u144: önbellekten gelende kose listesi yok
                if (v.tampon4 != null) { hm.SetVertexBufferParams(kn, Duzen4); hm.SetVertexBufferData(v.tampon4, 0, 0, kn, 0, bayrak); }
                else { hm.SetVertexBufferParams(kn, Duzen2); hm.SetVertexBufferData(v.tampon2, 0, 0, kn, 0, bayrak); }
                if (v.indeks32 != null)
                {
                    hm.SetIndexBufferParams(v.indeks32.Length, UnityEngine.Rendering.IndexFormat.UInt32);
                    hm.SetIndexBufferData(v.indeks32, 0, 0, v.indeks32.Length, bayrak);
                }
                else
                {
                    hm.SetIndexBufferParams(v.indeks16.Length, UnityEngine.Rendering.IndexFormat.UInt16);
                    hm.SetIndexBufferData(v.indeks16, 0, 0, v.indeks16.Length, bayrak);
                }
                hm.subMeshCount = v.altlar.Length;
                for (int i = 0; i < v.altlar.Length; i++) hm.SetSubMesh(i, v.altlar[i], bayrak);
                hm.bounds = v.sinir;
                malzemeAdlari = new List<string>(v.malzemeAdlari);
                v.tampon2 = null; v.tampon4 = null; v.indeks16 = null; v.indeks32 = null;   // bellek: kopyalandı
                MeshKurMs += sw.Elapsed.TotalMilliseconds;
                return hm;
            }
            if (!v.hazir) RenkBirlestir(v);   // u136: yalnız rengi farklı yüzey malzemeleri tek malzemede (renk köşede)
            var mesh = new Mesh { name = v.ad };
            if (v.kose.Count > 65000) mesh.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32;
            mesh.SetVertices(v.kose);
            mesh.SetColors(v.renk);
            if (v.uv0a != null) mesh.SetUVs(0, v.uv0a); else mesh.SetUVs(0, v.uv0);
            mesh.SetUVs(1, v.uv1);
            mesh.subMeshCount = v.ucgen.Count;
            bool hazir = v.hazir && v.normal != null && v.normal.Count == v.kose.Count;
            for (int i = 0; i < v.ucgen.Count; i++) mesh.SetTriangles(v.ucgen[i], i, !hazir);
            if (hazir)
            {
                // u138: normaller ve sınır arka planda hesaplandı (Onhazirla): şehir kurulurken ana iş parçacığı takılmasın
                mesh.SetNormals(v.normal);
                mesh.bounds = v.sinir;
            }
            else
            {
                mesh.RecalculateNormals();
                mesh.RecalculateBounds();
            }
            malzemeAdlari = new List<string>(v.malzemeAdlari);
            MeshKurMs += sw.Elapsed.TotalMilliseconds;
            return mesh;
        }

        /// <summary>u138: ana iş parçacığında mesh kurmaya giden toplam süre (ms; AtolyeUretici.SureyiYaz yazar ve sıfırlar).</summary>
        public static double MeshKurMs;

        /// <summary>
        /// u138: ana iş parçacığının işini arka plana alır (HamKur'un sonunda): malzeme birleştirme, köşe normalleri (alan ağırlıklı,
        /// RecalculateNormals gibi yalnız aynı köşeyi paylaşan üçgenlerden) ve sınır. Eskiden şehir kurulurken her şablon ana iş
        /// parçacığında ortalama 27 ms tutuyordu (945 şablon, 06.12): ilk iki dakika kare kare takılıyordu.
        /// </summary>
        public static void Onhazirla(MeshVeri v)
        {
            if (v == null || v.hazir || v.kose == null || v.ucgen == null) return;
            RenkBirlestir(v);
            int n = v.kose.Count;
            var nor = new Vector3[n];
            foreach (var liste in v.ucgen)
            {
                if (liste == null) continue;
                for (int i = 0; i + 2 < liste.Count; i += 3)
                {
                    int a = liste[i], b = liste[i + 1], c = liste[i + 2];
                    if ((uint)a >= (uint)n || (uint)b >= (uint)n || (uint)c >= (uint)n) continue;
                    Vector3 pa = v.kose[a];
                    Vector3 f = Vector3.Cross(v.kose[b] - pa, v.kose[c] - pa);
                    nor[a] += f; nor[b] += f; nor[c] += f;
                }
            }
            var normal = new List<Vector3>(n);
            Vector3 min = n > 0 ? v.kose[0] : Vector3.zero, max = min;
            for (int i = 0; i < n; i++)
            {
                var f = nor[i];
                float m = f.magnitude;
                normal.Add(m > 1e-20f ? f / m : Vector3.zero);
                var p = v.kose[i];
                min = Vector3.Min(min, p); max = Vector3.Max(max, p);
            }
            var sinir = new Bounds();
            sinir.SetMinMax(min, max);
            v.normal = normal;
            v.sinir = sinir;
            v.hazir = true;
            TamponHazirla(v);
        }

        /// <summary>u138: köşeleri tek dizide iç içe, indeksleri tek dizide toplar; alt mesh tanımları (sınırlarıyla).</summary>
        static void TamponHazirla(MeshVeri v)
        {
            int n = v.kose.Count;
            if (n == 0 || v.renk == null || v.renk.Count != n || v.uv1 == null || v.uv1.Count != n) return;
            bool d4 = v.uv0a != null;
            if (d4 ? v.uv0a.Count != n : v.uv0 == null || v.uv0.Count != n) return;
            if (d4)
            {
                var t = new KoseD4[n];
                for (int i = 0; i < n; i++) t[i] = new KoseD4 { p = v.kose[i], n = v.normal[i], c = v.renk[i], uv0 = v.uv0a[i], uv1 = v.uv1[i] };
                v.tampon4 = t;
            }
            else
            {
                var t = new KoseD2[n];
                for (int i = 0; i < n; i++) t[i] = new KoseD2 { p = v.kose[i], n = v.normal[i], c = v.renk[i], uv0 = v.uv0[i], uv1 = v.uv1[i] };
                v.tampon2 = t;
            }
            int toplam = 0;
            foreach (var l in v.ucgen) toplam += l != null ? l.Count : 0;
            bool buyuk = n > 65535;
            int[] i32 = buyuk ? new int[toplam] : null;
            ushort[] i16 = buyuk ? null : new ushort[toplam];
            var altlar = new UnityEngine.Rendering.SubMeshDescriptor[v.ucgen.Count];
            int bas = 0;
            for (int s = 0; s < v.ucgen.Count; s++)
            {
                var l = v.ucgen[s];
                int say = l != null ? l.Count : 0;
                int kmin = int.MaxValue, kmax = -1;
                Vector3 bmin = Vector3.zero, bmax = Vector3.zero;
                for (int i = 0; i < say; i++)
                {
                    int k = l[i];
                    if (buyuk) i32[bas + i] = k; else i16[bas + i] = (ushort)k;
                    if (k < kmin) kmin = k;
                    if (k > kmax) kmax = k;
                    var p = v.kose[k];
                    if (i == 0) { bmin = bmax = p; } else { bmin = Vector3.Min(bmin, p); bmax = Vector3.Max(bmax, p); }
                }
                var d = new UnityEngine.Rendering.SubMeshDescriptor(bas, say, MeshTopology.Triangles);
                if (say > 0)
                {
                    d.firstVertex = kmin;
                    d.vertexCount = kmax - kmin + 1;
                    var b = new Bounds(); b.SetMinMax(bmin, bmax);
                    d.bounds = b;
                }
                altlar[s] = d;
                bas += say;
            }
            v.indeks16 = i16; v.indeks32 = i32; v.altlar = altlar;
        }

        // ---------------------------------------------------------------- birleşik malzeme (u136)

        /// <summary>
        /// u136 (performans): atölye binalarında mesh başına ortalama 56 alt mesh vardı; çoğu yalnız rengi farklı "Pastel_Etiket_rrggbb"
        /// malzemeleri. Şehirde ~35 bin çizim çağrısı, ana iş parçacığının ~20 ms'si buydu (Kurye Tycoon > Performans Ölçümü,
        /// 06.12). Burada aynı kar/ıslanma davranışındaki (KirMevsim.cs: SehirMevsim) düz yüzey malzemeleri tek alt mesh'te toplanır:
        /// renk köşe rengine yazılır (sRGB), malzeme "Pastel_&lt;etiket&gt;_Kose_ffffff" (Pastel.shader: _KoseRenk). Kilitli bölge
        /// soluklaşması ve kar gölgelendiricide (_Kilitli, _KarKarisim; City3D). Köşe başka bir malzemeyle paylaşılıyorsa çoğaltılır.
        /// Ayrı kalanlar: kalem çizgisi, cam, vitrin, ışık, yazı (gece ışıkları ada bakar), bitki ve yaprak (mevsim rengi),
        /// animasyonlu ve mevsimle kırpılan yüzeyler, kır malzemeleri. Kapatmak için RenkBirlestirAcik = false.
        /// </summary>
        public static bool RenkBirlestirAcik = true;

        // Tanı (Performans Ölçümü raporu): birleşmeden kalan alt mesh'lerin etiketleri ve mesh başına alt mesh önce/sonra
        static readonly Dictionary<string, int> kalanEtiket = new Dictionary<string, int>();
        static int taniMesh, taniOnce, taniSonra;

        /// <summary>Birleştirmenin özeti: mesh sayısı, ortalama alt mesh önce → sonra, ayrı kalanların en sık 20 etiketi.</summary>
        public static string BirlesmeOzeti()
        {
            var sb = new System.Text.StringBuilder();
            lock (kalanEtiket)
            {
                sb.Append($"Birleşik malzeme (u136): {taniMesh} mesh, ortalama alt mesh {(taniMesh > 0 ? taniOnce / (float)taniMesh : 0):0.0} → {(taniMesh > 0 ? taniSonra / (float)taniMesh : 0):0.0}; ayrı kalan etiketler (alt mesh sayısı): ");
                var l = new List<KeyValuePair<string, int>>(kalanEtiket);
                l.Sort((x, y) => y.Value.CompareTo(x.Value));
                for (int i = 0; i < l.Count && i < 20; i++) sb.Append(i > 0 ? ", " : "").Append(l[i].Key).Append(' ').Append(l[i].Value);
            }
            return sb.ToString();
        }

        /// <summary>Kar/ıslanma grubunun adı: aynı davranıştaki etiketler bu sıradaki ilk etiketle adlanır (malzeme sayısı az kalsın).</summary>
        static readonly string[] KanonikEtiketler = { "Duz", "Cati", "Tas", "Taban", "Yol", "Toprak", "Araba", "PSu", "Tente" };

        /// <summary>Malzemenin gireceği birleşik malzemenin adı; birleşmeyecekse null.</summary>
        public static string BirlesikAd(string ad)
        {
            if (ad == null || !ad.StartsWith("Pastel_") || ad.Contains("_Kose_")) return null;
            // u138: gece ışığı veren camlar, vitrinler ve lambalar kendi gruplarında birleşir (renk köşede). Grup adı gece ışıklarının
            // tanıdığı öneki korur (Pastel_Cam_, Pastel_Cam2_, Pastel_Cam3_, Pastel_Vitrin_, Pastel_Isik_, Pastel_Isik_Sokak);
            // gece kopyası köşe rengini kısar (Pastel.shader: _KoseGuc; GeceIsiklari.Night). Yazı ayrı kalır (gece rengi addan).
            string isikGrup = IsikGrubu(ad);
            if (isikGrup != null) return "Pastel_" + isikGrup + (AnimModu(ad) != AnimYok ? "_Kose_Salin_ffffff" : "_Kose_ffffff");
            if (ad.StartsWith("Pastel_Cizgi") || ad.StartsWith(YaprakKartOnek) || ad.StartsWith("Pastel_Cam") || ad.StartsWith("Pastel_Vitrin") ||
                ad.StartsWith("Pastel_Isik") || ad.StartsWith("Pastel_Yazi") || ad.StartsWith("Pastel_DalKar") ||
                ad.StartsWith("Pastel_Igne")) return null;
            // u136: animasyonlu yüzeyler (kapı ve pencere kanatları, sallanan süsler) de birleşir: animasyonun türü ve sabitleri
            // köşede (renk alfası, uv0.zw); malzeme yalnız _Animasyon'u açar. Ayrı grup: "_Kose_Salin_" (işaret _Animasyon = 1 içindir).
            bool anim = AnimModu(ad) != AnimYok;
            var parca = ad.Split('_');
            if (parca.Length < 3 || parca[1].Length == 0) return null;
            string et = parca[1];
            if (et.StartsWith("Kir")) return null;
            // u358 (C2-a): zemin malzemeleri (asfalt, kaldırım, meydan, toprak, su, yol çizgisi, bordür) kendi gruplarında birleşir:
            // GarajToon döşeme / agrega / su ayarları etikete özgü (GercekciMalzeme.ZeminAyarla), ortak duvar grubunda kaybolurdu.
            if (GercekciMalzeme.KendiGrubu(et)) return "Pastel_" + et + (anim ? "_Kose_Salin_ffffff" : "_Kose_ffffff");
            // u364 (C4-3): yeni şehirde tuğla rengindeki duvarlar kendi grubunda (GercekciMalzeme.Uygula tuğla örgüsünü yalnız Duvar /
            // Tugla etiketinde açar; ortak "Duz" grubunda örgü yoktu, sıvalı duvarlarla aynı grupta olsalar sıvaya da tuğla çizilirdi)
            if ((et == "Duvar" || et == "Tugla") && GercekciMalzeme.BirlesikTugla(ad, AddanRenkHam(ad)))
                return "Pastel_Tugla" + (anim ? "_Kose_Salin_ffffff" : "_Kose_ffffff");
            // u138: bitkiler de birleşir; mevsim rengi gölgelendiricide (Pastel.shader: _KoseMevsim). Üç grup: çim (çim formülü,
            // kar 0,95), ağaç / çalı (0,55), öteki bitkiler ve yapraklar (0,45); kışın dökülen yapraklar ayrı (_Dokum addan).
            string bitki = BitkiGrubu(et, parca);
            if (bitki != null) return "Pastel_" + bitki + (anim0(ad) ? "_Kose_Salin_ffffff" : "_Kose_ffffff");
            if (SehirMevsim.Bitki(et)) return null;
            float kar = SehirMevsim.KarTutar(et);
            bool isl = SehirMevsim.Islanir(et);
            string kan = et;
            foreach (var k in KanonikEtiketler)
                if (Mathf.Approximately(SehirMevsim.KarTutar(k), kar) && SehirMevsim.Islanir(k) == isl) { kan = k; break; }
            return "Pastel_" + kan + (anim ? "_Kose_Salin_ffffff" : "_Kose_ffffff");
        }

        static bool anim0(string ad) => AnimModu(ad) != AnimYok;

        /// <summary>u138: bitki malzemesinin birleşik grubu (Cim, Agac, Yaprak, Yaprak_Dok); bitki değilse null.</summary>
        public static string BitkiGrubu(string et, string[] parca)
        {
            if (!SehirMevsim.Bitki(et)) return null;
            if (et == "Cim" || et == "YCim" || et == "Saha" || et == "YYesil") return "Cim";
            if (et == "Agac" || et == "Cali") return "Agac";
            if (et == "Yaprak" && parca.Length > 3 && parca[2] == "Dok") return "Yaprak_Dok";
            return "Yaprak";
        }

        /// <summary>u138: birleşecek ışık veren malzemenin grubu (Cam, Cam2, Cam3, Vitrin, Isik, Isik_Sokak); değilse null.</summary>
        static string IsikGrubu(string ad)
        {
            var parca = ad.Split('_');
            if (parca.Length < 3) return null;
            switch (parca[1])
            {
                case "Cam": case "Cam2": case "Cam3": case "Vitrin": return parca[1];
                case "Isik": return parca[2] == "Sokak" ? "Isik_Sokak" : "Isik";
                default: return null;
            }
        }

        /// <summary>MeshOlustur'dan: birleşecek alt mesh'leri gruplara toplar, renklerini köşelere yazar (yerinde; ikinci çağrı bir şey yapmaz).</summary>
        static void RenkBirlestir(MeshVeri v)
        {
            if (!RenkBirlestirAcik || v == null || v.ucgen == null || v.malzemeAdlari == null || v.renk == null) return;
            int n = Mathf.Min(v.ucgen.Count, v.malzemeAdlari.Count);
            var hedef = new string[n];
            int birlesen = 0;
            for (int i = 0; i < n; i++) if ((hedef[i] = BirlesikAd(v.malzemeAdlari[i])) != null) birlesen++;
            // u138: tek birleşen malzeme de köşe rengine geçer (ağacın uzak görünümü: gövde + yaprak kartı; kümede ağaç başına ayrı
            // gövde malzemesi kalıyordu, küme başına ~3 çizim çağrısı)
            if (birlesen < 1) { TaniEkle(n, v.malzemeAdlari); return; }

            int ilkSay = v.kose.Count;
            var sahip = new int[ilkSay];
            for (int k = 0; k < ilkSay; k++) sahip[k] = -1;
            // birleşmeyen alt mesh'lerin köşeleri beyaz kalmalı: onlara dokunulmaz (paylaşılan köşe birleşen tarafta çoğaltılır)
            for (int i = 0; i < v.ucgen.Count; i++)
                if (i >= n || hedef[i] == null)
                    foreach (int idx in v.ucgen[i]) sahip[idx] = -2;

            var kopya = new Dictionary<long, int>();
            var yeniUc = new List<List<int>>(v.ucgen.Count);
            var yeniAd = new List<string>(v.ucgen.Count);
            var grup = new Dictionary<string, List<int>>();
            for (int i = 0; i < v.ucgen.Count; i++)
            {
                if (i >= n || hedef[i] == null) { yeniUc.Add(v.ucgen[i]); yeniAd.Add(i < v.malzemeAdlari.Count ? v.malzemeAdlari[i] : ""); continue; }
                Color32 c = AddanRenk(v.malzemeAdlari[i]);
                if (!grup.TryGetValue(hedef[i], out var liste))
                {
                    liste = new List<int>(v.ucgen[i].Count);
                    grup[hedef[i]] = liste;
                    yeniUc.Add(liste);
                    yeniAd.Add(hedef[i]);
                }
                foreach (int idx in v.ucgen[i])
                {
                    int j = idx;
                    if (sahip[idx] == -1)
                    {
                        sahip[idx] = i;
                        var r = v.renk[idx];
                        v.renk[idx] = new Color32(c.r, c.g, c.b, r.a);
                    }
                    else if (sahip[idx] != i)
                    {
                        long anahtar = ((long)idx << 16) | (uint)i;
                        if (!kopya.TryGetValue(anahtar, out j))
                        {
                            j = v.kose.Count;
                            v.kose.Add(v.kose[idx]);
                            var r = v.renk[idx];
                            v.renk.Add(new Color32(c.r, c.g, c.b, r.a));
                            if (v.uv1 != null && idx < v.uv1.Count) v.uv1.Add(v.uv1[idx]);
                            if (v.uv0a != null && idx < v.uv0a.Count) v.uv0a.Add(v.uv0a[idx]);
                            if (v.uv0 != null && idx < v.uv0.Count) v.uv0.Add(v.uv0[idx]);
                            kopya[anahtar] = j;
                        }
                    }
                    liste.Add(j);
                }
            }
            v.ucgen = yeniUc;
            v.malzemeAdlari = yeniAd;
            TaniEkle(n, yeniAd);
        }

        /// <summary>Grubun ham mesh dizileri (Unity nesnesi oluşturmaz; arka planda çalışabilir). Boşsa null.</summary>
        static MeshVeri MeshVeriYap(Yuzey yz, string ad, float yKaydir)
        {
            if (yz.kose.Count == 0 && yz.cKose.Count == 0) return null;
            var adlar = new List<string>(yz.alt.Keys);
            adlar.Sort(string.CompareOrdinal);
            var kaydir = new Vector3(0f, yKaydir, 0f);
            int yuzeySay = yz.kose.Count;
            int toplam = yuzeySay + yz.cKose.Count;
            var kose = new List<Vector3>(toplam);
            var renkler = new List<Color32>(toplam);
            var uv1 = new List<Vector3>(toplam);
            var beyaz = new Color32(255, 255, 255, 255);
            // Çevre animasyonu olan mesh'te uv0 dört bileşenli (zw: animasyon sabitleri), mod köşe renginin alfasında;
            // animasyonsuz mesh'te (binaların çoğu) uv0 iki bileşenli kalır (bellek aynı), alfa hep 255.
            bool anim = yz.mod != null;
            if (!anim)
                for (int i = 0; i < yz.cRenk.Count; i++)
                    if (yz.cRenk[i].a != 255) { anim = true; break; }
            List<Vector2> uv0 = anim ? null : new List<Vector2>(toplam);
            List<Vector4> uv0a = anim ? new List<Vector4>(toplam) : null;
            for (int i = 0; i < yuzeySay; i++)
            {
                Vector3 p = yz.kose[i] - kaydir;
                kose.Add(p); uv1.Add(p);
                if (anim)
                {
                    byte m = yz.ModAl(i);
                    Vector2 sb = yz.AbAl(i);
                    if (m == AnimSalin || m == AnimHisir || m == AnimSaz || m == AnimSark) sb.x -= yKaydir;
                    renkler.Add(new Color32(255, 255, 255, AnimAlfa(m)));
                    uv0a.Add(new Vector4(0f, 0f, sb.x, sb.y));
                }
                else { renkler.Add(beyaz); uv0.Add(Vector2.zero); }
            }
            for (int i = 0; i < yz.cKose.Count; i++)
            {
                kose.Add(yz.cKose[i] - kaydir); renkler.Add(yz.cRenk[i]); uv1.Add(yz.cDiger[i] - kaydir);
                if (anim)
                {
                    Vector2 sb = i < yz.cAb.Count ? yz.cAb[i] : Vector2.zero;
                    byte m = AlfadanMod(yz.cRenk[i].a);
                    if (m == AnimSalin || m == AnimHisir || m == AnimSaz || m == AnimSark) sb.x -= yKaydir;
                    uv0a.Add(new Vector4(yz.cUv[i].x, yz.cUv[i].y, sb.x, sb.y));
                }
                else uv0.Add(yz.cUv[i]);
            }
            var cUc = new List<int>(yz.cUc.Count);
            for (int i = 0; i < yz.cUc.Count; i++) cUc.Add(yz.cUc[i] + yuzeySay);

            var ucgen = new List<List<int>>(adlar.Count + 1);
            for (int i = 0; i < adlar.Count; i++) ucgen.Add(yz.alt[adlar[i]]);
            if (cUc.Count > 0)
            {
                ucgen.Add(cUc);
                adlar.Add(CizgiMalzemesi);
            }
            return new MeshVeri { ad = ad, kose = kose, uv1 = uv1, renk = renkler, uv0 = uv0, uv0a = uv0a, ucgen = ucgen, malzemeAdlari = adlar };
        }

        static void KenarEkle(Dictionary<(long, long), Kenar> kenarlar, Yuzey sahip, Vector3 a, Vector3 b, Vector3 ucuncu, Vector3 n, Color32 renk,
                              byte mod = 0, Vector2 ab = default)
        {
            long ka = Nicem(a), kb = Nicem(b);
            if (ka == kb) return;
            var anahtar = ka < kb ? (ka, kb) : (kb, ka);
            if (!kenarlar.TryGetValue(anahtar, out var ke)) kenarlar[anahtar] = ke = new Kenar { a = a, b = b, sahip = sahip, mod = mod, ab = ab };
            // yüzün içine doğru yön: üçüncü köşenin kenara dik bileşeni
            Vector3 e = (b - a).normalized;
            Vector3 ic = ucuncu - a;
            ic -= e * Vector3.Dot(ic, e);
            ke.yuzler.Add((n, ic.normalized, renk));
        }

        /// <summary>Eksenlere paralel kutu (model ekseninde verilir): altı yüz, dışa bakan.</summary>
        static void KutuEkle(List<Vector3> kose, List<int> uc, KutuVeri k)
        {
            Vector3 P(int i) => Unity((i & 1) != 0 ? k.x1 : k.x0, (i & 2) != 0 ? k.y1 : k.y0, (i & 4) != 0 ? k.z1 : k.z0);
            // her yüz: dört köşe (model ekseninde dışarıdan bakınca saat yönünün tersine)
            int[][] yuz = { new[] { 0, 2, 6, 4 }, new[] { 1, 5, 7, 3 }, new[] { 0, 4, 5, 1 }, new[] { 2, 3, 7, 6 }, new[] { 0, 1, 3, 2 }, new[] { 4, 6, 7, 5 } };
            Vector3[] dis = { Vector3.left, Vector3.right, Vector3.back, Vector3.forward, Vector3.down, Vector3.up };   // model ekseninde: −x, +x, −y, +y, −z, +z
            for (int f = 0; f < 6; f++)
            {
                int bas = kose.Count;
                Vector3 p0 = P(yuz[f][0]), p1 = P(yuz[f][1]), p2 = P(yuz[f][2]), p3 = P(yuz[f][3]);
                kose.Add(p0); kose.Add(p1); kose.Add(p2); kose.Add(p3);
                // Unity'de dışa bakan yön: model yönünün çevrilmişi; üçgen sırası buna göre seçilir (saat yönü = ön yüz)
                Vector3 md = dis[f];
                Vector3 ud = f < 2 ? new Vector3(-md.x, 0f, 0f) : f < 4 ? new Vector3(0f, 0f, -md.z) : new Vector3(0f, md.y, 0f);
                bool duz = Vector3.Dot(Vector3.Cross(p1 - p0, p2 - p0), ud) > 0f;
                if (duz) { uc.Add(bas); uc.Add(bas + 1); uc.Add(bas + 2); uc.Add(bas); uc.Add(bas + 2); uc.Add(bas + 3); }
                else { uc.Add(bas); uc.Add(bas + 2); uc.Add(bas + 1); uc.Add(bas); uc.Add(bas + 3); uc.Add(bas + 2); }
            }
        }

        // ---------------------------------------------------------------- malzemeler

        static readonly Dictionary<string, Material> malzemeOnbellek = new Dictionary<string, Material>();
        static readonly int AnimasyonId = Shader.PropertyToID("_Animasyon");

        /// <summary>
        /// Animasyonlu köşesi olan malzemede köşe animasyonunu açar (Pastel.shader: _Animasyon). Animasyon işaretli malzeme
        /// adları başka hiçbir yerde kullanılmaz (zemin gibi köşe alfası başka anlam taşıyabilecek mesh'ler etkilenmez).
        /// </summary>
        static void AnimMalzeme(string ad)
        {
            // Arka plan iş parçacığında malzemeye dokunulmaz: Malzeme() kurarken _Animasyon'u zaten addan açar
            if (!AnaIsParcacigi) return;
            if (malzemeOnbellek.TryGetValue(ad, out var m) && m != null && m.HasProperty(AnimasyonId)) m.SetFloat(AnimasyonId, 1f);
        }

        /// <summary>Oyun başlarken (alan yeniden yüklenmese de) önbellekler boşalır: yok edilmiş malzemeler kullanılmasın.</summary>
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Sifirla()
        {
            anaIsParcacigi = System.Threading.Thread.CurrentThread.ManagedThreadId;
            malzemeOnbellek.Clear();
            Shader.SetGlobalFloat("_PastelKis", 0f);       // kış önizlemesi / önceki oyundan kalan kış: yapraklar geri gelir
            Shader.SetGlobalVector("_KuryeMevsimW", Vector4.zero);   // u76: yaprak kartları taban renginde (City3D mevsimi yazar)
            Shader.SetGlobalFloat("_KuryeMevsimKis", 0f);
            Shader.SetGlobalFloat("_KuryeKarOrtu", 0f);
            Shader.SetGlobalFloat("_KuryePencere", 0f);    // u101: pencereler ve kapılar kapalı başlar (YasayanSehir yazar)
            Shader.SetGlobalVectorArray("_KuryeKapi", new Vector4[8]);
        }

        /// <summary>
        /// "Pastel_&lt;etiket&gt;_&lt;rrggbb&gt;" adlı malzeme: ilk istekte kurulur, sonra önbellekten gelir (dosyası yoktur).
        /// Pastel gölgelendiricisi, renk addan; "Pastel_Cizgi" → kalem çizgisi gölgelendiricisi.
        /// </summary>
        public static Material Malzeme(string ad)
        {
            if (malzemeOnbellek.TryGetValue(ad, out var m) && m != null) return m;
            if (ad.StartsWith(YaprakKartOnek))
            {
                // u76: boyalı yaprak kartları (renk addan; mevsim rengi gölgelendiricide, _KuryeMevsimW)
                var ysh = Shader.Find("KuryeTycoon/BoyaliYaprak");
                if (ysh != null)
                {
                    m = new Material(ysh) { name = ad };
                    if (!Application.isPlaying) m.hideFlags = HideFlags.HideAndDontSave;
                    m.enableInstancing = true;
                    Color yr = AddanRenk(ad);
                    // u79: iğne yapraklının koyu mavi-gri rengi kartlarda kara-gri leke gibi duruyordu: örnekteki yeşile yaklaşır
                    if (ad.StartsWith(YaprakKartOnek + "Igne_")) yr = Color.Lerp(yr, new Color(0.36f, 0.50f, 0.22f), 0.6f);
                    m.SetColor("_BaseColor", yr);
                    m.SetColor("_Color", yr);
                    m.SetFloat("_Dokum", ad.StartsWith(YaprakKartOnek + "Dok_") ? 1f : 0f);
                    // u78: iğne yapraklı her mevsim yeşil (sonbaharda turuncuya dönmez); kışın üstü karlı
                    m.SetFloat("_SabitRenk", ad.StartsWith(YaprakKartOnek + "Igne_") ? 1f : 0f);
                    // u78: SSAO "AfterOpaque" (dünya birimi 10 m: yarıçap ~0,9 m) taçların içini kara-griye boyuyordu; örnek
                    // diorama (metre ölçeği) bunu yaşamıyor. Kartlar opaklardan sonra çizilir, ortam kapanması onlara uygulanmaz.
                    m.renderQueue = 2550;
                    malzemeOnbellek[ad] = m;
                    return m;
                }
            }
            bool cizgi = ad.StartsWith("Pastel_Cizgi");
            // u338 (C3, Erman: gerçekçi): garaj stilinde malzemeler GarajToon, renkler gerçek malzeme paletine çekilir, tuğla /
            // arduvaz / taş örgüsü; kontur kabuğu çizilmez (_PastelCizgiGizle)
            if (AnaIsParcacigi) GercekciMalzeme.Yenile();
            if (!cizgi && GercekciMalzeme.Acik)
            {
                var gsh = Shader.Find("KuryeTycoon/GarajToon");
                if (gsh != null)
                {
                    m = new Material(gsh) { name = ad };
                    if (!Application.isPlaying) m.hideFlags = HideFlags.HideAndDontSave;
                    m.enableInstancing = true;
                    GercekciMalzeme.Uygula(m, ad, AddanRenkHam(ad));
                    malzemeOnbellek[ad] = m;
                    return m;
                }
            }
            if (cizgi && GercekciMalzeme.Acik) Shader.SetGlobalFloat("_PastelCizgiGizle", 1f);
            var shader = Shader.Find(cizgi ? "KuryeTycoon/PastelCizgi" : "KuryeTycoon/Pastel");
            if (shader == null) shader = Shader.Find(cizgi ? "Universal Render Pipeline/Unlit" : "Universal Render Pipeline/Lit");
            if (shader == null) shader = Shader.Find("Standard");
            m = new Material(shader) { name = ad };
            // Editörde oyun çalışmıyorken (atölye önizlemesi) sahneye kaydedilmesin
            if (!Application.isPlaying) m.hideFlags = HideFlags.HideAndDontSave;
            m.enableInstancing = true;
            if (cizgi)
            {
                if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", Color.white);
                if (Application.isPlaying) AtolyeAyari.CizgiAyarla(m);    // oyunda yumuşak çizgi; atölye önizlemesi güçlü kalır
                else AtolyeAyari.KarikaturCizgiAyarla(m);                 // u98: karikatür tarzı açıksa önizlemede de mürekkep kontur
                malzemeOnbellek[ad] = m;
                return m;
            }
            Color renk = AddanRenk(ad);
            Ayar(m, "_KoseRenk", ad.Contains("_Kose_") ? 1f : 0f);   // u136: birleşik malzeme (renk köşede)
            // u138: birleşik bitki malzemesi: mevsim rengi gölgelendiricide (1 bitki, 2 çim formülü)
            Ayar(m, "_KoseMevsim", ad.StartsWith("Pastel_Cim_Kose_") ? 2f : ad.StartsWith("Pastel_Agac_Kose_") || ad.StartsWith("Pastel_Yaprak_Kose_") || ad.StartsWith("Pastel_Yaprak_Dok_Kose_") ? 1f : 0f);
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", renk);
            if (m.HasProperty("_Color")) m.SetColor("_Color", renk);
            // Görünüm (Pastel.shader varsayılanları)
            // u77 boyalı tarz: gölge belirgin mor, ışık sıcak, fırça darbesi ve sulu boya lekesi güçlü, kalem taraması yok
            Ayar(m, "_GolgeRengi", new Color(0.66f, 0.58f, 0.78f, 1f));
            Ayar(m, "_IsikRengi", new Color(1.08f, 1.02f, 0.93f, 1f));
            Ayar(m, "_KagitOlcek", 26f); Ayar(m, "_KagitGuc", 0.09f); Ayar(m, "_LekeOlcek", 0.9f); Ayar(m, "_LekeGuc", 0.10f);
            Ayar(m, "_TaramaSiklik", 14f); Ayar(m, "_TaramaGuc", 0f); Ayar(m, "_TaramaKalinlik", 0.16f); Ayar(m, "_IsiktaTarama", 0f);
            bool cam = ad.StartsWith("Pastel_Cam") || ad.StartsWith("Pastel_Vitrin");
            Ayar(m, "_Cam", cam ? 1f : 0f);
            // Mevsim kırpması (Pastel.shader: _Dokum): yaprak döken ağaç yaprakları kışın çizilmez, dal karı yalnız kışın çizilir
            Ayar(m, "_Dokum", ad.StartsWith("Pastel_Yaprak_Dok_") ? 1f : ad.StartsWith("Pastel_DalKar_") ? 2f : 0f);
            // Çevre animasyonu (Pastel.shader: _Animasyon): adında animasyon işareti olan malzemelerde açık
            Ayar(m, "_Animasyon", AnimModu(ad) != AnimYok ? 1f : 0f);
            // Gece ışık verenler (GeceIsiklari "Pastel_Cam…", "Pastel_Vitrin_", "Pastel_Isik_", "Pastel_Yazi_" adlarını tanır): gündüz ışıma siyah
            if ((cam || ad.StartsWith("Pastel_Isik") || ad.StartsWith("Pastel_Yazi")) && m.HasProperty("_EmissionColor"))
            {
                m.EnableKeyword("_EMISSION");
                m.SetColor("_EmissionColor", Color.black);
                m.globalIlluminationFlags = MaterialGlobalIlluminationFlags.None;
            }
            malzemeOnbellek[ad] = m;
            return m;
        }

        static void Ayar(Material m, string ad, float v) { if (m.HasProperty(ad)) m.SetFloat(ad, v); }
        static void Ayar(Material m, string ad, Color v) { if (m.HasProperty(ad)) m.SetColor(ad, v); }

        public static Material[] Malzemeler(List<string> adlar)
        {
            var dizi = new Material[adlar.Count];
            for (int i = 0; i < adlar.Count; i++) dizi[i] = Malzeme(adlar[i]);
            return dizi;
        }
    }
}
