using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Bina Atölyesi'nin (Editor/BinaAtolyesi.cs) ürettiği pastel modellerin oyunda kullanımı: Resources/Gorsel/AtolyeAyari.asset.
    /// Atölye prefablarının adında "_atolye_" geçer; mevcut modeller silinmez, bu ayarlar yalnızca hangisinin seçileceğini belirler.
    /// Dosya yoksa varsayılanlar geçerli.
    /// </summary>
    public class AtolyeAyari : ScriptableObject
    {
        public const string Isaret = "_atolye_";
        const string Yol = "Gorsel/AtolyeAyari";

        [Tooltip("Atölye binaları şehirde kullanılsın. Kapalıyken hiçbiri yerleşmez. Açıkken bölge havuzlarına aday olarak girer; " +
                 "bir dükkânın (ör. Burger Queen) atölye binası varsa o dükkân için yalnız atölye binası seçilir.")]
        public bool binalariKullan = true;
        [Tooltip("Şehir yalnız atölye binalarıyla kurulsun: bölge, ev, kamu, sanayi, kule ve blok havuzlarındaki eski modeller " +
                 "(paket binaları, Londra blokları, referans binaları) kullanılmaz; atölye binası olmayan havuz (ör. çiftlik) eskisi gibi. " +
                 "Bölge havuzlarını Tools/Blender/sehir_tasarimlari.py doldurur (Resources/Atolye/Tasarimlar/sehir_paketi.json).")]
        public bool yalnizAtolye = false;
        [Tooltip("Şehrin içi de yumuşak tepeli (nehir vadide, yamaçlar ve tepeler; Arazi.SehirTepe). Kapalıyken şehir düz, tepeler " +
                 "yalnız şehrin dışında.")]
        public bool sehirYukseltisi = true;
        [Tooltip("Atölye ağaçları, çalıları ve sokak donatıları kullanılsın. Açıkken atölye ağacı varsa yalnız onlar dikilir; " +
                 "bir donatı türünün (bank, lamba ...) atölye modeli varsa o türde yalnız o kullanılır.")]
        public bool cevreModelleriniKullan = false;
        [Tooltip("Oyunda da modellerin kendi kalem çizgileri (Pastel_Cizgi) çizilsin. Kapalıyken konturu yalnız ekran geçişi " +
                 "(Mürekkep çizgisi) çizer: çift çizgi olmaz. Ekran geçişi kapalıysa bunu açın.")]
        public bool oyundaKalemCizgisi = true;
        [Header("Oyunda kalem çizgisi (atölye önizlemesi etkilenmez)")]
        [Tooltip("Çizgi kalınlığı, piksel (atölyede 1,15).")]
        [Range(0.4f, 2f)] public float cizgiKalinlik = 0.95f;
        [Tooltip("Bina ana hatlarının koyuluğu, yakında (1: tam).")]
        [Range(0f, 1f)] public float cizgiKoyuluk = 0.85f;
        [Tooltip("Pencere, kapı, kiremit, cam çatı gibi ayrıntı çizgilerinin koyuluğu, yakında.")]
        [Range(0f, 1f)] public float ayrintiKoyuluk = 0.5f;
        [Tooltip("Çizgi rengini açar (0: yüzeyin koyusu; büyüdükçe kalem daha hafif dokunur).")]
        [Range(0f, 1f)] public float cizgiAcik = 0.15f;
        [Tooltip("Bu uzaklığa (kare) kadar çizgi tam; sonra solmaya başlar.")]
        [Range(1f, 60f)] public float cizgiYakin = 9f;
        [Tooltip("Bu uzaklıkta (kare) çizgi en soluk; ayrıntı çizgileri bundan önce tamamen söner.")]
        [Range(2f, 120f)] public float cizgiUzak = 26f;
        [Tooltip("Şehrin zemini pastel görünsün: yol, kaldırım, bordür, şerit, çim ve meydan malzemeleri Bina Atölyesi'nin pastel " +
                 "paletine (Pastel gölgelendiricisi) geçer; organik zeminin dokusu ve çim tutamları da pastel tonlara döner. " +
                 "Yol ağı ve geometri aynı kalır. Kapalıyken eski görünüm.")]
        public bool oyundaPastelZemin = false;
        [Tooltip("Yaşayan şehir (yalnız görsel): figür geçerken kapı kanatları açılır, konut pencerelerinin bir kısmı saate ve havaya göre " +
                 "açılır, kameraya yakın evlerde sakinler sabah çıkar, akşam döner, kuryeyi kapıda karşılar. Kapalıyken hepsi durur.")]
        public bool canliKapiPencere = true;

        [Header("Karikatür tarzı (u98)")]
        [Tooltip("Bina Atölyesi modelleri (binalar, yollar, donatılar: Pastel gölgelendiricisinin çizdiği her şey) karikatür / cel " +
                 "gölgelendirmeyle çizilsin: fırça darbesi ve sulu boya lekesi yok, ışık iki tonlu ve keskin, gölge tonu sıcak-mora " +
                 "kayar, renkler daha doygun; kalem çizgileri koyu mürekkep konturu olur (oyunda kalem çizgisi kapalı olsa da açılır). " +
                 "Kapalıyken boyalı tarz (u77). Atölye önizlemesi de bu ayara uyar.")]
        public bool karikaturTarzi = false;
        [Tooltip("Karikatür tarzında renk doygunluğu çarpanı (1: palet olduğu gibi; pastel palet 1,3 civarında canlanır).")]
        [Range(0.8f, 2f)] public float karikaturDoygunluk = 1.35f;
        [Tooltip("Karikatür tarzında gölge tarafının rengi (aydınlık rengin katı): sıcak kırmızı-mor, koyulaşma ölçüsü.")]
        public Color karikaturGolge = new Color(0.70f, 0.56f, 0.66f, 1f);
        [Tooltip("Karikatür tarzında kontur kalınlığı, piksel.")]
        [Range(0.4f, 3f)] public float karikaturCizgiKalinlik = 0.7f;
        [Tooltip("Karikatür tarzında kontur rengi çarpanı (yüzeyin koyusu bununla çarpılır; küçük = daha koyu mürekkep, " +
                 "1'e yakın = yüzeyin kendi koyu tonu).")]
        [Range(0.1f, 1f)] public float karikaturCizgiKoyuluk = 0.9f;
        [Tooltip("Karikatür tarzında bina ana hatlarının koyuluğu (saydamlık, 1: tam).")]
        [Range(0f, 1f)] public float karikaturAnaHat = 0.5f;
        [Tooltip("Karikatür tarzında pencere, kapı, kiremit gibi ayrıntı çizgilerinin koyuluğu (0: hiç çizilmez).")]
        [Range(0f, 1f)] public float karikaturAyrinti = 0.08f;

        static AtolyeAyari ayar;
        static bool yuklendi;

        static AtolyeAyari Al()
        {
            if (!yuklendi)
            {
                ayar = Resources.Load<AtolyeAyari>(Yol);
                yuklendi = true;
            }
            return ayar;
        }

        /// <summary>Ayar dosyasını yeniden okur (şehir kurulurken).</summary>
        public static void Yenile() { yuklendi = false; }

        public static bool Binalar => Al() == null || Al().binalariKullan;
        public static bool Cevre => Al() != null && Al().cevreModelleriniKullan;
        public static bool YalnizAtolye => Binalar && Al() != null && Al().yalnizAtolye;
        // u150: "is" ile (başvuru karşılaştırması): arka plan iş parçacığında da çağrılabilir (Arazi.Z; Object == null editörde ana iş parçacığı ister)
        public static bool SehirYukseltisi => Al() is AtolyeAyari a && a.sehirYukseltisi;
        /// <summary>Karikatür tarzı açık mı (u98): Pastel cel gölgelendirme + koyu kontur.</summary>
        public static bool Karikatur => Al() != null && Al().karikaturTarzi;
        public static bool OyundaKalemCizgisi => Al() != null && (Al().oyundaKalemCizgisi || Al().karikaturTarzi);

        /// <summary>
        /// Karikatür tarzının global gölgelendirici değerlerini yazar (Pastel.shader: _KuryeKarikatur, _KuryeKarikaturDoygunluk,
        /// _KuryeKarikaturGolge). Yalnız ana iş parçacığından: City3D şehri kurarken, Bina / Sahne Atölyesi açılırken.
        /// </summary>
        public static void KarikaturUygula()
        {
            var a = Al();
            bool acik = a != null && a.karikaturTarzi;
            Shader.SetGlobalFloat("_KuryeKarikatur", acik ? 1f : 0f);
            Shader.SetGlobalFloat("_KuryeKarikaturDoygunluk", a != null ? a.karikaturDoygunluk : 1.35f);
            Shader.SetGlobalColor("_KuryeKarikaturGolge", a != null ? a.karikaturGolge : new Color(0.70f, 0.56f, 0.66f, 1f));
        }

        /// <summary>
        /// Kalem çizgisi malzemesine karikatür konturunu yazar (koyu, düz, titremesiz; uzakta da biraz kalır). Karikatür
        /// kapalıysa dokunmaz. Atölye önizlemesinde de çağrılır (AtolyeKurucu.Malzeme).
        /// </summary>
        public static bool KarikaturCizgiAyarla(Material m)
        {
            var a = Al();
            if (m == null || a == null || !a.karikaturTarzi) return false;
            m.SetFloat("_Kalinlik", a.karikaturCizgiKalinlik);
            m.SetFloat("_Titreme", 0.08f);
            m.SetFloat("_Silinme", 3f);
            m.SetFloat("_CizgiGuc", a.karikaturAnaHat);
            m.SetFloat("_AyrintiGuc", a.karikaturAyrinti);
            m.SetFloat("_Acik", 0f);
            m.SetFloat("_CizgiYakin", 9f);
            m.SetFloat("_CizgiUzak", 30f);
            m.SetFloat("_CizgiUzakAlfa", 0.12f);
            float k = a.karikaturCizgiKoyuluk;
            m.SetColor("_BaseColor", new Color(k, k * 0.92f, k * 0.9f, 1f));      // sıcak koyu kahve mürekkep
            return true;
        }

        /// <summary>Oyunda kalem çizgisi malzemesine yumuşak çizgi ayarlarını yazar (AtolyeKurucu.Malzeme, yalnız oyun çalışırken).</summary>
        public static void CizgiAyarla(Material m)
        {
            var a = Al();
            if (m == null || a == null) return;
            if (KarikaturCizgiAyarla(m)) return;
            m.SetFloat("_Kalinlik", a.cizgiKalinlik);
            m.SetFloat("_CizgiGuc", a.cizgiKoyuluk);
            m.SetFloat("_AyrintiGuc", a.ayrintiKoyuluk);
            m.SetFloat("_Acik", a.cizgiAcik);
            m.SetFloat("_CizgiYakin", a.cizgiYakin);
            m.SetFloat("_CizgiUzak", Mathf.Max(a.cizgiUzak, a.cizgiYakin + 1f));
        }

        public static bool PastelZemin => Al() != null && Al().oyundaPastelZemin;
        public static bool CanliKapiPencere => Al() == null || Al().canliKapiPencere;

        // Zemin malzemesi adının başı → pastel karşılığı (uzun önek önce). Yol parçalarının ve parkların malzemeleri adla eşlenir.
        static readonly string[,] PastelEsleme =
        {
            { "YKaldirim2", "Pastel_Kaldirim_d8d0bf" }, { "YKaldirim", "Pastel_Kaldirim_e6dfd0" }, { "Kaldirim", "Pastel_Kaldirim_e6dfd0" },
            { "YAsfalt", "Pastel_Asfalt_958f9c" }, { "TAsfalt", "Pastel_Asfalt_958f9c" }, { "YolKoyu", "Pastel_Asfalt_878190" },
            { "YolTasi", "Pastel_Meydan_d9cbb6" }, { "TasYol", "Pastel_Meydan_d9cbb6" }, { "TasAvlu", "Pastel_Meydan_cbbba3" }, { "TuglaZemin", "Pastel_Meydan_cbbba3" },
            { "YBordur", "Pastel_Tas_dcd6ca" }, { "YSerit", "Pastel_Silme_fbf7ee" }, { "YBeyaz", "Pastel_Silme_fbf7ee" }, { "Serit", "Pastel_Silme_fbf7ee" },
            { "YCim_koyu", "Pastel_Cim_aed396" }, { "YCim", "Pastel_Cim_bfe0a8" }, { "Cim", "Pastel_Cim_bfe0a8" }, { "YToprak", "Pastel_Toprak_d9c09a" },
        };

        /// <summary>
        /// u269 (yeni görünüm): asfalt sıcak, açık gri. Lavanta gri asfalt karikatür doygunluğunda laciverte dönüyor, uzaktan
        /// bakınca yol ağı haritayı koyu lacivert çizgilerle bölüyordu; yollar artık geri planda kalır, binalar öne çıkar.
        /// </summary>
        static string YeniPaletKarsiligi(string ad)
        {
            if (!AtolyeKurucu.YeniPalet) return ad;
            switch (ad)
            {
                case "Pastel_Asfalt_958f9c": return "Pastel_Asfalt_a49e97";
                case "Pastel_Asfalt_878190": return "Pastel_Asfalt_968f88";
                default: return ad;
            }
        }

        /// <summary>
        /// "Oyunda pastel zemin" açıkken zemin malzemelerini pastel karşılıklarıyla değiştirir (yeni dizi; eşleşme yoksa aynı dizi).
        /// City3D parçanın özgün malzemelerini ilk okurken çağırır: kilit solgunluğu ve gece ışıkları bunun üstüne çalışır.
        /// </summary>
        public static Material[] PastelZeminCevir(Material[] mats)
        {
            if (mats == null || !PastelZemin) return mats;
            Material[] yeni = null;
            for (int i = 0; i < mats.Length; i++)
            {
                var m = mats[i];
                if (m == null) continue;
                string n = m.name;
                if (n.StartsWith("Pastel_")) continue;
                for (int k = 0; k < PastelEsleme.GetLength(0); k++)
                {
                    string onek = PastelEsleme[k, 0];
                    if (!n.StartsWith(onek)) continue;
                    // önekten sonra harf geliyorsa başka malzemedir (ör. "Cimento"): yalnız ad bitişi, '_' ya da boşluk
                    if (n.Length > onek.Length && char.IsLetterOrDigit(n[onek.Length])) continue;
                    if (yeni == null) yeni = (Material[])mats.Clone();
                    yeni[i] = AtolyeKurucu.Malzeme(YeniPaletKarsiligi(PastelEsleme[k, 1]));
                    break;
                }
            }
            return yeni ?? mats;
        }
        public static bool AtolyeMi(string ad) => ad != null && ad.Contains(Isaret);
    }
}
