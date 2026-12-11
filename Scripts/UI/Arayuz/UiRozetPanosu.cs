using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>Rozet kutusu yerleşim tablosundaki dikdörtgen (resme göre 0–1; x sağa, y aşağı).</summary>
    [Serializable]
    public class RkAlan { public float x0, y0, x1, y1; }

    /// <summary>Rozet kutusu yerleşim tablosundaki nokta (merkez) ve isteğe bağlı boy (resme göre 0–1).</summary>
    [Serializable]
    public class RkNokta { public string kod; public float x, y, w, h; }

    /// <summary>u190b: sahne.png (masa ve oda) boyu ve kutu.png çerçevesinin sahnedeki yeri (0–1). x1 genişlik oranından
    /// hesaplanır (resimlerin en-boy oranları), tabloda yalnız bilgi için durur.</summary>
    [Serializable]
    public class RkSahne { public int genislik, yukseklik; public float x0, y0, x1, y1; }

    /// <summary>u199: sahnenin üstüne bindirilen bir yazı (Resources/UI/RozetKutusu/yazilar.json; Tools/Blender/rozet_kutusu.py
    /// yazar). x, y: sahne.png'de 0–1 (hizaya göre sol / orta / sağ nokta, dikeyde orta); boy: harf boyu, sahne yüksekliğinin
    /// oranı; en: en fazla genişlik, sahne genişliğinin oranı (0: sınır yok); aci: derece, saat yönünde; hiza 0 sol, 1 orta,
    /// 2 sağ. kod: çeviri anahtarı (GameUI.RkYaziMetni); metin: çevrilmeyen sabit yazı ("€12.5" ile başlıyorsa para tutarı).</summary>
    [Serializable]
    public class RkYazi { public string kod, metin, renk; public float x, y, boy, aci, alfa, en; public int hiza; public bool kalin; }

    /// <summary>u210: sahnede arayüzün canlandırdığı bir nokta (yazilar.json > canli; Tools/Blender/rozet_kutusu.py > canli()
    /// yazar). kod: "kahve" (fincandaki kahvenin yüzeyi: buhar ve parıltı), "kurye_nokta" (telefondaki haritada kuryenin yeri; eskisi "grafik_ucu", kazanç grafiğinin uç
    /// noktası: nabız). x, y: sahne.png'de 0–1 (merkez); r: yarıçap, sahne genişliğinin oranı.</summary>
    [Serializable]
    public class RkCanli { public string kod; public float x, y, r; }

    [Serializable]
    public class RkYazilar { public int surum, genislik, yukseklik; public RkYazi[] yazilar; public RkCanli[] canli; }

    /// <summary>
    /// u190: rozet kutusunun yerleşimi (Resources/UI/RozetKutusu/yerlesim.json). Tek kaynak: Blender betiği
    /// (Tools/Blender/rozet_kutusu.py) kutuyu bu tabloya göre çizer, UiRozetPanosu.cs rozetleri aynı tabloya göre yuvalara
    /// oturtur. Koordinatlar kutu.png'ye göre 0–1 (sol üst 0,0); boylar resmin genişliğine oranla. Dosya yoksa ya da bozuksa
    /// aşağıdaki varsayılan (json'daki değerlerin aynısı) kullanılır.
    /// </summary>
    [Serializable]
    public class RozetKutusuYerlesim
    {
        public int surum;
        /// <summary>u206: kutunun renk teması (Blender betiği tam kalite üretimde yazar: klasik, lacivert, zumrut, deri, kurye,
        /// bordo, fildisi). Pano "rk-tema-&lt;ad&gt;" sınıfını alır; fiyat hapı ve levha yazısı renkleri RozetKutusu.uss'te.</summary>
        public string tema;
        public int genislik = 1600, yukseklik = 1280;
        public float kapakUcu;
        public RkSahne sahne;
        public RkAlan kutu, tepsi, cekmece;
        public float rozetBoy = 0.088f, nesneBoy = 0.105f,   // u220: nesneBoy 0.085 -> 0.105 (çekmecede küçük kalıyordu)
                      etiketDy = 0.077f, pipDy = 0.066f, nesneEtiketDy = 0.098f;
        public RkNokta etiketBoy, levhaKapak, levhaCekmece;
        public RkNokta[] rozetler, nesneler;

        static RozetKutusuYerlesim yuklu;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void YerlesimSifirla() => yuklu = null;

        public static RozetKutusuYerlesim Al()
        {
            if (yuklu != null) return yuklu;
            var v = Varsayilan();
            RozetKutusuYerlesim y = null;
            var ta = Resources.Load<TextAsset>("UI/RozetKutusu/yerlesim");
            if (ta != null)
            {
                try { y = JsonUtility.FromJson<RozetKutusuYerlesim>(ta.text); }
                catch (Exception ex) { Debug.LogWarning("Rozet kutusu: yerlesim.json okunamadı, varsayılan yerleşim: " + ex.Message); }
            }
            else Debug.LogWarning("Rozet kutusu: Resources/UI/RozetKutusu/yerlesim.json yok, varsayılan yerleşim kullanılıyor.");
            if (y == null) y = v;
            // eksik ya da boş alanları varsayılandan tamamla (JsonUtility eksik sınıfları sıfırla doldurur)
            if (y.genislik <= 0 || y.yukseklik <= 0) { y.genislik = v.genislik; y.yukseklik = v.yukseklik; }
            if (Bos(y.kutu)) y.kutu = v.kutu;
            if (Bos(y.tepsi)) y.tepsi = v.tepsi;
            if (Bos(y.cekmece)) y.cekmece = v.cekmece;
            if (y.sahne == null || y.sahne.genislik <= 0 || y.sahne.yukseklik <= 0 || y.sahne.y1 <= y.sahne.y0) y.sahne = v.sahne;
            if (y.rozetBoy <= 0f) y.rozetBoy = v.rozetBoy;
            if (y.nesneBoy <= 0f) y.nesneBoy = v.nesneBoy;
            if (y.etiketBoy == null || y.etiketBoy.w <= 0f) y.etiketBoy = v.etiketBoy;
            if (y.levhaKapak == null || y.levhaKapak.w <= 0f) y.levhaKapak = v.levhaKapak;
            if (y.levhaCekmece == null || y.levhaCekmece.w <= 0f) y.levhaCekmece = v.levhaCekmece;
            if (y.rozetler == null) y.rozetler = v.rozetler;
            if (y.nesneler == null) y.nesneler = v.nesneler;
            y.varsayilan = v;
            return yuklu = y;
        }

        [NonSerialized] RozetKutusuYerlesim varsayilan;

        static bool Bos(RkAlan a) => a == null || a.x1 <= a.x0 || a.y1 <= a.y0;

        /// <summary>i. rozetin yuvası (tabloda yoksa varsayılandan; o da yoksa tepsiye sıra sıra).</summary>
        public RkNokta Rozet(int i) => Sec(rozetler, varsayilan?.rozetler, i, 0.18f + 0.16f * (i % 5), 0.378f + 0.167f * (i / 5));

        /// <summary>i. marka geliştirmesinin çekmecedeki yeri. u196: bölmeler çekmecenin iç genişliğine eşit dağılır (0.188 +
        /// 0.1248 i); eskiden (0.20 + 0.12 i) iki uçtaki bölme ortadakilerden geniş kalıyor, nesne ortasında durmuyordu.</summary>
        public RkNokta Nesne(int i) => Sec(nesneler, varsayilan?.nesneler, i, 0.188f + 0.1248f * i, 0.775f);

        static RkNokta Sec(RkNokta[] a, RkNokta[] b, int i, float x, float y)
        {
            if (a != null && i < a.Length && a[i] != null) return a[i];
            if (b != null && i < b.Length && b[i] != null) return b[i];
            return new RkNokta { kod = "", x = x, y = y };
        }

        static RkNokta N(string kod, float x, float y, float w = 0f, float h = 0f) => new RkNokta { kod = kod, x = x, y = y, w = w, h = h };

        /// <summary>yerlesim.json ile aynı değerler (dosya yoksa).</summary>
        static RozetKutusuYerlesim Varsayilan() => new RozetKutusuYerlesim
        {
            surum = 2, genislik = 1600, yukseklik = 1280, kapakUcu = 0.012f,
            sahne = new RkSahne { genislik = 1920, yukseklik = 1080, x0 = 0.218f, y0 = 0.17f, x1 = 0.6821f, y1 = 0.83f },
            kutu = new RkAlan { x0 = 0.035f, y0 = 0.245f, x1 = 0.965f, y1 = 0.705f },
            tepsi = new RkAlan { x0 = 0.075f, y0 = 0.285f, x1 = 0.925f, y1 = 0.665f },
            cekmece = new RkAlan { x0 = 0.084f, y0 = 0.700f, x1 = 0.916f, y1 = 0.985f },
            etiketBoy = N("etiket", 0f, 0f, 0.075f, 0.030f),
            levhaKapak = N("kapak", 0.5f, 0.115f, 0.30f, 0.050f),
            levhaCekmece = N("cekmece", 0.5f, 0.685f, 0.26f, 0.026f),
            rozetler = new[]
            {
                N("dakik_odeyici", 0.18f, 0.378f), N("erken_kus", 0.34f, 0.378f), N("kart_ustasi", 0.50f, 0.378f),
                N("tefecinin_dostu", 0.66f, 0.378f), N("sansli_zar", 0.82f, 0.378f), N("vip_agi", 0.26f, 0.545f),
                N("altin_dokunus", 0.42f, 0.545f), N("saglam_temel", 0.58f, 0.545f), N("hizli_ogrenen", 0.74f, 0.545f)
            },
            nesneler = new[]
            {
                N("sermaye", 0.188f, 0.775f), N("taninmis_marka", 0.313f, 0.775f), N("kurye_agi", 0.438f, 0.775f),
                N("pazarlik_gucu", 0.562f, 0.775f), N("deneyimli_yonetim", 0.687f, 0.775f), N("hazir_sistemler", 0.812f, 0.775f)
            }
        };
    }

    /// <summary>
    /// Rozet panosu (u88; u89'da oyunun kendi diliyle yeniden çizildi; u190'da rozet kutusu): kurulum ekranında tam ekran açılan pano.
    /// Ortada Bills Must Be Paid'in Prestige ekranındaki mücevher kutusundan esinli, Blender'da önceden render edilmiş koyu ahşap
    /// bir kutu durur (Tools/Blender/rozet_kutusu.py → Resources/UI/RozetKutusu): açık kapakta pirinç levha, bordo kadife tepside
    /// yuvalara oturmuş emaye kurye rozetleri, altta açık çekmecede marka geliştirmeleri (seviye pip'leriyle). Alınmamışlar karanlık
    /// siluet, altında pirinç plakada bedel; alınmışlar renkli; puanı yetenler hafif parlar. Üstüne gelince koyu, ince çerçeveli
    /// bilgi kutusu (ad, tür / seviye, etki, bedel ya da durum), tıklayınca odak görünümü (u214; eskiden tıklayınca alınırdı).
    /// Yerleşim yerlesim.json'da (Blender betiğiyle ortak).
    /// u210: masa hep canlı (kahvenin buharı ve parıltısı, telefondaki grafiğin nabzı: RkCanliKur).
    /// u214: rozete ya da marka geliştirmesine tıklayınca odak görünümü (ödül duvarındaki gibi): nesne yuvasından kalkıp ekranın
    /// ortasına büyüyerek gelir (Blender'ın büyük yakın çekimi, &lt;ad&gt;_buyuk.png; parlama karesiyle harmanlanır, yavaşça
    /// süzülür), arkada sahne kararır, hafif yakınlaşır ve bulanıklaşır; yanında ayrıntı kartı (tür, ad, seviye, etki, bedel,
    /// elindeki puan) ve satın alma düğmesi (eski tıkla-al mantığı: Tecrube.RozetAl / PerkAl). Kapat düğmesi, boşluğa tıklama
    /// ya da Esc (GameUI.OnGUI > PanoEsc) nesneyi yuvasına geri uçurur. Satın alınca pano yeniden kurulur, odak açık kalır.
    /// PNG'ler yoksa kutu düz şekillerle çizilir (".yedek"). Sağda "Nasıl çalışır?" kartı ve sayılar, altta "Puanları geri al"
    /// (iki tıkla) ve "Şirketi kurmaya geç". İflastan sonra kurulum ekranı panoyu kendiliğinden açar (Tecrube.PanoyuAc).
    /// Kurulum belgesinde (UiKurulum.cs) durur; görünüm Kurye.uss ("pano-" sınıfları) ve RozetKutusu.uss ("rk-" sınıfları).
    /// </summary>
    public partial class GameUI
    {
        bool panoAcik, panoSifirlaOnay;

        /// <summary>u214: odak görünümü için bir yuvanın bilgisi (PanoKur her kurulumda doldurur).</summary>
        sealed class RkKayit
        {
            public string kod, doku, ad, tur, etki;
            public long bedel;
            public bool rozet, alindi, alinir;
            public int seviye, maks;
            public Icons.Kind simge;
            public Func<bool> al;
            public VisualElement yuva;
        }

        readonly Dictionary<string, RkKayit> rkKayitlar = new Dictionary<string, RkKayit>();
        /// <summary>u214: açık odağın kaydı (null: kapalı); pano yeniden kurulunca (satın alma) odak aynı nesneyle yeniden açılır.</summary>
        string rkOdakKod;
        bool rkOdakKapaniyor, rkOdakAlindiAnim;
        float rkOdakAcilis, rkOdakKapanis, rkOdakParlamaAn = -10f;
        Vector2 rkZoomMerkez;
        VisualElement rkSahneKok, rkOdak, rkOdakPerde, rkOdakBulanik, rkOdakIsik, rkOdakNesne, rkOdakYuzer, rkOdakResim, rkOdakParlak, rkOdakPanel;
        IVisualElementScheduledItem rkOdakIs;
        /// <summary>Odakta arkadaki sahnenin yakınlaşması (RozetKutusu.uss > .rk-odak-acik .rk-sahne-kok ile aynı).</summary>
        const float RkOdakYakinlik = 1.05f;
        /// <summary>Uçuş süresi (ms; RozetKutusu.uss > .rk-odak-nesne transition ile aynı).</summary>
        const int RkOdakSure = 460;
        VisualElement panoPerde, panoIpucu, kurTecrube;
        Label panoIpucuAd, panoIpucuTur, panoIpucuEtki, panoIpucuBedel, kurTecrubePuan, kurTecrubeOzet, kurTecrubeMarka;
        string panoImza = "";
        VisualElement rkAlan, rkKutu;
        /// <summary>u210: masadaki canlı katmanın (buhar, parıltı, nabız) kare işi; pano kapalıyken duraklatılır.</summary>
        IVisualElementScheduledItem rkCanliIs;
        bool rkCanliDurdu;

        /// <summary>Kutunun tasarım genişliği (px); yüksekliği resmin oranından. Alan küçükse ölçeklenir.</summary>
        const float RkGenislik = 1200f;
        static StyleSheet rkStil;
        static Texture2D rkParilti, rkYumusak, rkKenar;
        static RenderTexture rkBulanikRT;
        static Texture rkBulanikKaynak;
        static readonly Dictionary<string, Texture2D> rkDokular = new Dictionary<string, Texture2D>();
        static bool rkEksikYazildi;
        static RkYazilar rkYaziTablo;
        static bool rkYaziArandi;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void RkDokuSifirla()
        {
            rkDokular.Clear(); rkEksikYazildi = false; rkParilti = null; rkYumusak = null; rkTutam = null; rkYaziTablo = null; rkYaziArandi = false;
            rkKenar = null; rkBulanikKaynak = null;
            if (rkBulanikRT != null) { rkBulanikRT.Release(); rkBulanikRT = null; }
        }

        /// <summary>Kutu temaları (Tools/Blender/rozet_kutusu.py > TEMALAR ile aynı adlar).</summary>
        static readonly string[] RkTemalar = { "klasik", "lacivert", "zumrut", "deri", "kurye", "bordo", "fildisi" };   // dil:yok

        static readonly Icons.Kind[] RozetSimgeleri =
        {
            Icons.Kind.Clock, Icons.Kind.Sun, Icons.Kind.Flag, Icons.Kind.Phone, Icons.Kind.Coins,
            Icons.Kind.Heart, Icons.Kind.Star, Icons.Kind.Wallet, Icons.Kind.Chart
        };
        static readonly Icons.Kind[] PerkSimgeleri =
        {
            Icons.Kind.Wallet, Icons.Kind.Campaigns, Icons.Kind.Couriers, Icons.Kind.Finance, Icons.Kind.Hiring, Icons.Kind.Settings
        };

        /// <summary>
        /// Kurulum ekranının sol sütunundaki tecrübe kutusu (u90): harcanabilir puan, kısa özet ve panoyu açan düğme.
        /// Bir kez kurulur (KurulumKokKur), değerleri TecrubeKutusuYenile günceller; puan da satış da yoksa gizlenir.
        /// </summary>
        void TecrubeKutusuKur(VisualElement ust)
        {
            kurTecrube = U.El(ust, "kurulum-kutu");
            var bas = U.Gecirgen(kurTecrube, "kurulum-tecrube-bas");
            U.Simge(bas, Icons.Kind.Star, Color.white, 22f);
            U.Kalin(bas, Dil.L("TECRÜBE"), "masa-etiket", "kurulum-tecrube-etiket");
            kurTecrubePuan = U.Kalin(bas, "", "kurulum-tecrube-puan");
            U.Yazi(bas, Dil.L("harcanabilir puan"), "kurulum-tecrube-birim");
            kurTecrubeOzet = U.Yazi(kurTecrube, "", "kurulum-not");
            kurTecrubeMarka = U.Yazi(kurTecrube, "", "kurulum-not");
            KurVurguDugme(kurTecrube, Dil.L("Rozet panosunu aç"), null, () => { panoAcik = true; panoSifirlaOnay = false; }, false,
                          "kurulum-dg", "kurulum-tam");
        }

        /// <summary>KurulumYaz'dan her kare.</summary>
        void TecrubeKutusuYenile()
        {
            if (kurTecrube == null) return;
            var v = Tecrube.Veri;
            bool goster = v.puan > 0 || v.toplamPuan > 0 || Marka.Veri.satilan > 0;
            U.Goster(kurTecrube, goster);
            if (!goster) return;
            U.Metin(kurTecrubePuan, v.puan.ToString());
            U.Metin(kurTecrubeOzet, Dil.F("{0}. döngü · bugüne kadar faturalara {1} ödedin", v.dongu, Ft(v.toplamOdenen)) +
                                    (v.enIleriFatura > 0 ? Dil.F(" · en iyi döngüde {0} fatura", v.enIleriFatura) : "") +
                                    (v.ozgurluk ? Dil.L(" · özgürlüğe ulaştın") : "") + Dil.L(". Faturaya ödenen her 50 € = 1 puan."));
            bool marka = Marka.Veri.satilan > 0;
            U.Goster(kurTecrubeMarka, marka);
            if (marka)
                U.Metin(kurTecrubeMarka, Dil.F("{0} şirket sattın: yeni Klasik oyun {1} şehrinde kurulur; ", Marka.Veri.satilan, Marka.Sehirler[Marka.SiradakiSehir]) +
                                         Dil.F("komisyon geliri kalıcı ×{0:0.00}.", Marka.GelirCarpani));
        }

        /// <summary>KurulumGuncelle'den her kare.</summary>
        void PanoYenile()
        {
            if (kurulumDoc == null || kurulumKok == null) return;
            var root = kurulumDoc.rootVisualElement;
            if (root == null) return;
            if (Tecrube.PanoyuAc)
            {
                Tecrube.PanoyuAc = false;
                if (Tecrube.Veri.puan > 0 && Senaryo.Secili == Senaryo.Tur.Klasik) panoAcik = true;
            }
            if (panoPerde == null || panoPerde.parent == null)
            {
                panoPerde = U.El(root, "pano-perde");
                panoImza = "";
            }
            U.Goster(panoPerde, panoAcik);
            if (!panoAcik && rkOdakKod != null) RkOdakSifirla();   // u214: pano kapandı (Esc, Geri, kurulum): odak da kapanır
            if (rkCanliIs != null && rkCanliDurdu == panoAcik)   // u210: buhar yalnız pano açıkken döner
            {
                rkCanliDurdu = !panoAcik;
                if (panoAcik) rkCanliIs.Resume(); else rkCanliIs.Pause();
            }
            if (!panoAcik) return;

            string imza = PanoImzasi();
            if (imza == panoImza) return;
            panoImza = imza;
            try { PanoKur(); }
            catch (Exception ex)
            {
                Debug.LogError($"Rozet panosu kurulamadı: {ex.GetType().Name}: {ex.Message}\n{ex.StackTrace}");
                panoAcik = false;
                panoPerde.Clear();
            }
        }

        string PanoImzasi()
        {
            var v = Tecrube.Veri;
            var sb = new System.Text.StringBuilder();
            sb.Append(v.puan).Append('|').Append(panoSifirlaOnay);
            foreach (var r in v.rozet) sb.Append(r ? '1' : '0');
            foreach (var s in Marka.Veri.seviye) sb.Append(s);
            sb.Append('|').Append(ColorUtility.ToHtmlStringRGB(UITheme.Accent));   // şirket rengi kurulumda değişebilir
            sb.Append('|').Append((int)Dil.Aktif).Append('|').Append(companyName);   // u199: masadaki yazılar (dil, faturadaki alıcı)
            return sb.ToString();
        }

        void PanoKur()
        {
            rkCanliIs?.Pause();   // u210: eski katmanın kare işi (katman aşağıda Clear ile gider)
            rkCanliIs = null;
            rkCanliDurdu = false;
            rkOdakIs?.Pause();    // u214: odak katmanı da yeniden kurulur (açıksa sonda yeniden açılır)
            rkOdakIs = null;
            rkOdak = null;
            rkKayitlar.Clear();
            panoPerde.Clear();
            if (rkStil == null) rkStil = Resources.Load<StyleSheet>("UI/Arayuz/RozetKutusu");
            if (rkStil != null && !panoPerde.styleSheets.Contains(rkStil)) panoPerde.styleSheets.Add(rkStil);
            var v = Tecrube.Veri;
            var m = Marka.Veri;
            var yer = RozetKutusuYerlesim.Al();
            float kg = RkGenislik, ky2 = RkGenislik * yer.yukseklik / yer.genislik;

            // u190b: sahne.png varsa pano karanlık bir odada, masanın üstündeki kutu: sahne tüm alanı kaplar (cover), kutunun
            // katmanı (rozetler, plakalar) sahnedeki kutunun üstüne oturur. Yoksa eski görünüm (kutu.png ya da düz şekiller).
            var sahneDoku = RkSahneDoku();
            bool sahneli = sahneDoku != null;
            panoPerde.EnableInClassList("rk-sahneli", sahneli);
            panoPerde.EnableInClassList("rk-koyu", sahneli);
            // u206: kutunun teması (yerlesim.json > tema): plakaların üstündeki hap ve yazı renkleri temaya uyar
            string tema = string.IsNullOrEmpty(yer.tema) ? "klasik" : yer.tema.Trim().ToLowerInvariant();   // dil:yok
            foreach (var t in RkTemalar) panoPerde.EnableInClassList("rk-tema-" + t, t == tema);
            VisualElement sahneEl = null, yazilarEl = null, canliEl = null;
            float canliGen = 0f;
            rkSahneKok = null;
            rkOdakBulanik = null;
            if (sahneli)
            {
                // u214: sahnenin bütün katmanları tek kökte: odak görünümünde birlikte yakınlaşır (RkOdakAc)
                rkSahneKok = U.Gecirgen(panoPerde, "rk-sahne-kok");
                sahneEl = U.Gecirgen(rkSahneKok, "rk-sahne");
                sahneEl.style.backgroundImage = new StyleBackground(sahneDoku);
                yazilarEl = RkYazilariKur(rkSahneKok);   // u199: telefon, fatura ve fişteki yazılar oyunun diliyle (sahnenin hemen üstünde)
                canliEl = RkCanliKur(rkSahneKok, yer.sahne, out canliGen);   // u210: kahvenin buharı, telefondaki grafiğin nabzı
                rkKutu = U.Gecirgen(rkSahneKok, "rk-kutu");
                // u214: odakta sahnenin üstüne binen bulanık kopyası (küçültülüp büyütülmüş sahne.png): arka plan "odak dışı" görünür
                rkOdakBulanik = U.Gecirgen(rkSahneKok, "rk-odak-bulanik");
                var bt = RkBulanik(sahneDoku);
                if (bt != null) rkOdakBulanik.style.backgroundImage = new StyleBackground(Background.FromRenderTexture(bt));
            }

            // Üst: başlık ve harcanabilir puan
            var ust = U.Gecirgen(panoPerde, "pano-ust");
            // u90: geri düğmesi (Esc de kapatır: GameUI.OnGUI)
            var geri = U.Dugme(ust, Dil.L("← Geri"), () => { panoAcik = false; panoSifirlaOnay = false; }, "pano-geri");
            geri.tooltip = Dil.L("Geri dön (Esc)");
            var basliklar = U.Gecirgen(ust, "kolon", "pano-baslik-kutu");   // u192: sahnede koyu panel (RozetKutusu.uss)
            U.Kalin(basliklar, Dil.F("Rozet panosu · {0}. yuva", Tecrube.Yuva + 1), "pano-baslik");   // u98: her yuvanın kendi tecrübesi
            U.Yazi(basliklar, Dil.L("Tecrübe puanınla al; rozetler ve geliştirmeler her yeni şirkette seninle kalır."), "pano-baslik-alt");
            // u133: iflastan gelindiyse batma nedeni ve bir öneri (IflasAkisi)
            var iflas = IflasAkisi.Son;
            if (iflas != null)
            {
                var (oneriAd, oneriNeden) = IflasAkisi.Oneri();
                string satir = Dil.F("Seni batıran: {0}.", iflas.neden) + (oneriAd.Length > 0 ? Dil.F(" Önerilen: {0} ({1}).", oneriAd, oneriNeden) : "");
                U.Renk(U.Kalin(basliklar, satir, "pano-baslik-alt"), U.Hardal);
            }
            var hap = U.Gecirgen(ust, "masa-hap", "pano-hap");
            U.Simge(hap, Icons.Kind.Star, Color.white, 22f);
            U.Kalin(hap, v.puan.ToString(), "masa-hap-yazi");
            U.Yazi(hap, Dil.L("harcanabilir puan"), "masa-hap-alt");

            // Orta: rozet kutusu (u190)
            var orta = U.Gecirgen(panoPerde, "pano-orta");
            rkAlan = U.Gecirgen(orta, "rk-alan");   // sahnede yalnız yer tutar (bilgi kartı sağda kalsın)
            if (!sahneli) rkKutu = U.Gecirgen(rkAlan, "rk-kutu");
            rkKutu.style.width = kg;
            rkKutu.style.height = ky2;
            rkKutu.style.visibility = Visibility.Hidden;   // ilk ölçekten önce tam boy görünmesin
            var alan = rkAlan;
            var kutuEl = rkKutu;
            if (sahneli)
            {
                var sEl = sahneEl;
                var sDoku = sahneDoku;
                float ustPay = iflas != null ? RkUstPayIflas : RkUstPay;   // iflas satırı başlığı bir satır uzatır
                var yEl = yazilarEl;
                var cEl = canliEl;
                float cGen = canliGen;
                var bEl = rkOdakBulanik;
                sEl.RegisterCallback<GeometryChangedEvent>(_ =>
                {
                    RkSahneOlcekle(sEl, kutuEl, yer.sahne, sDoku.width, sDoku.height, kg, ky2, ustPay, yEl, cEl, cGen);
                    RkBulanikEsle(sEl, bEl);
                });
            }
            else alan.RegisterCallback<GeometryChangedEvent>(_ => RkOlcekle(alan, kutuEl, kg, ky2));
            kutuEl.schedule.Execute(() => kutuEl.ToggleInClassList("nabiz")).Every(900);

            if (!sahneli)
            {
                var zemin = RkDoku("kutu");
                if (zemin != null) U.Gecirgen(kutuEl, "rk-zemin").style.backgroundImage = new StyleBackground(zemin);
                else RkYedekKutu(kutuEl, yer, kg, ky2);
            }

            int rozetSayi = 0, rozetAlinan = 0;
            foreach (Rozet r in Enum.GetValues(typeof(Rozet)))
            {
                int i = (int)r;
                if (i >= Tecrube.RozetAdlari.Length) continue;
                rozetSayi++;
                if (v.rozet[i]) rozetAlinan++;
            }

            // kapaktaki levha ve çekmece levhası
            var lk = yer.levhaKapak;
            var levha = U.Gecirgen(kutuEl, "rk-levha", "rk-levha-kapak");
            RkYerlestir(levha, lk.x * kg, lk.y * ky2, lk.w * kg, lk.h * ky2);
            U.Kalin(levha, Dil.L("Rozetler"), "rk-levha-yazi");
            U.Kalin(levha, $"{rozetAlinan} / {rozetSayi}", "rk-levha-sayi");
            var lc = yer.levhaCekmece;
            var levha2 = U.Gecirgen(kutuEl, "rk-levha", "rk-levha-cekmece");
            RkYerlestir(levha2, lc.x * kg, lc.y * ky2, lc.w * kg, lc.h * ky2);
            U.Kalin(levha2, Dil.L("Marka geliştirmeleri"), "rk-levha-yazi");

            // tepsi: rozetler
            float ew = yer.etiketBoy.w * kg, eh = yer.etiketBoy.h * ky2;
            foreach (Rozet r in Enum.GetValues(typeof(Rozet)))
            {
                int i = (int)r;
                if (i >= Tecrube.RozetAdlari.Length) continue;
                bool alindi = v.rozet[i];
                long bedel = Tecrube.RozetBedeli[i];
                bool alinir = !alindi && v.puan >= bedel;
                var n = yer.Rozet(i);
                var rr = r;
                RkYuva(kutuEl, new RkKayit
                {
                    kod = "rozet_" + i, doku = "rozet_" + n.kod, simge = RozetSimgeleri[i % RozetSimgeleri.Length], ad = Tecrube.RozetAdlari[i],
                    tur = Dil.L("Tek seferlik, kalıcı. Klasik oyunda etkili."), etki = Tecrube.RozetEtkisi[i], bedel = bedel,
                    rozet = true, alindi = alindi, alinir = alinir, seviye = -1, maks = 1, al = () => Tecrube.RozetAl(rr)
                }, n.x * kg, n.y * ky2, yer.rozetBoy * kg);
                RkEtiket(kutuEl, n.x * kg, (n.y + yer.etiketDy) * ky2, ew, eh, alindi, alinir, bedel);
            }

            // çekmece: marka geliştirmeleri
            foreach (MarkaPerk p in Enum.GetValues(typeof(MarkaPerk)))
            {
                int pi = (int)p;
                int lv = m.seviye[pi], maks = Marka.PerkMaks[pi];
                bool dolu = lv >= maks;
                long bedel = dolu ? 0 : Tecrube.PerkBedeli(p);
                bool alinir = !dolu && v.puan >= bedel;
                var pp = p;
                string etki = dolu ? Marka.PerkEtkisi(p, lv) : (lv > 0 ? Dil.F("Şimdi: {0}\nSonraki: ", Marka.PerkEtkisi(p, lv)) : "") + Marka.PerkEtkisi(p, lv + 1);
                var n = yer.Nesne(pi);
                RkYuva(kutuEl, new RkKayit
                {
                    kod = "nesne_" + pi, doku = "nesne_" + n.kod, simge = PerkSimgeleri[pi % PerkSimgeleri.Length], ad = Marka.PerkAdlari[pi],
                    tur = Dil.F("Seviye {0} / {1}", lv, maks), etki = etki, bedel = bedel, rozet = false, alindi = dolu, alinir = alinir,
                    seviye = lv, maks = maks, al = () => Tecrube.PerkAl(pp)
                }, n.x * kg, n.y * ky2, yer.nesneBoy * kg);
                RkPipler(kutuEl, n.x * kg, (n.y + yer.pipDy) * ky2, lv, maks);
                RkEtiket(kutuEl, n.x * kg, (n.y + yer.nesneEtiketDy) * ky2, ew, eh, dolu, alinir, bedel);
            }

            // Sağ: nasıl çalışır ve sayılar. u196: sahnede kart puan hapının hemen altında, onunla aynı genişlikte durur
            // (RozetKutusu.uss: align-self flex-start); altındaki masa boş kalır: fatura, kalem ve paralar orada görünür.
            var bilgi = U.Gecirgen(orta, "modal-kart", "pano-bilgi");
            U.Kalin(bilgi, Dil.L("Nasıl çalışır?"), "pano-bilgi-baslik");
            U.Yazi(bilgi, Dil.L("Faturaları öde, tecrübe puanı kazan: faturaya ödediğin her 50 € için 1 puan. Puanlar ömür boyu senin; ") +
                          Dil.L("iflas ya da şirket satışıyla döngü bitince kalıcı olur. Burada rozetlere ve marka geliştirmelerine harca: ") +
                          Dil.L("her yeni şirket daha güçlü başlar."), "pano-bilgi-yazi");
            U.Gecirgen(bilgi, "masa-ayrac");
            U.Yazi(bilgi, Dil.L("Rozetler") + ": " + Dil.L("Tek seferlik, kalıcı. Klasik oyunda etkili."), "pano-bilgi-yazi");
            U.Yazi(bilgi, Dil.L("Marka geliştirmeleri") + ": " + Dil.L("Seviyeli, kalıcı; bedeli her seviyede ikiye katlanır."), "pano-bilgi-yazi");
            U.Gecirgen(bilgi, "masa-ayrac");
            PanoSatir(bilgi, Dil.L("Döngü"), $"{v.dongu}.");
            PanoSatir(bilgi, Dil.L("İflas"), v.iflas.ToString());
            PanoSatir(bilgi, Dil.L("Toplam kazanılan"), Dil.F("{0} puan", v.toplamPuan));
            PanoSatir(bilgi, Dil.L("Harcanan"), Dil.F("{0} puan", Tecrube.Harcanan));
            PanoSatir(bilgi, Dil.L("Faturalara ödenen"), Ft(v.toplamOdenen));
            if (v.enIleriFatura > 0) PanoSatir(bilgi, Dil.L("En iyi döngü"), Dil.F("{0} fatura", v.enIleriFatura));

            // Alt: solda geri al (iki tıkla), sağda kuruluma geç
            var alt = U.Gecirgen(panoPerde, "pano-alt");
            long harcanan = Tecrube.Harcanan;
            var sifirla = MasaDugme(alt, panoSifirlaOnay ? Dil.L("Emin misin?") : Dil.L("Puanları geri al"),
                                    panoSifirlaOnay ? Dil.F("+{0} puan geri gelir", harcanan) : Dil.L("rozetler ve geliştirmeler sıfırlanır"),
                                    () =>
                                    {
                                        if (!MasaTikSerbest()) return;
                                        if (!panoSifirlaOnay) { panoSifirlaOnay = true; return; }
                                        panoSifirlaOnay = false;
                                        Tecrube.Sifirla();
                                    }, "ilk", panoSifirlaOnay ? "tehlike" : null);
            sifirla.SetEnabled(harcanan > 0);
            U.Gecirgen(alt, "esnek");
            if (IflasAkisi.Son != null)
            {
                // u133: iflas akışının 4. adımı. Aynı ad, renk ve ayarlarla tek tıkla yeni şirket; ya da kurulum ekranında değiştir.
                MasaDugme(alt, Dil.L("Adı ve rengi değiştir"), Dil.L("kurulum ekranı"), () => { panoAcik = false; panoSifirlaOnay = false; newGameSlot = Tecrube.Yuva; anaEkran = AnaEkran.Kurulum; });
                MasaDugme(alt, Dil.L("Hemen başla"), Dil.F("{0} · {1}. döngü", companyName, v.dongu), () =>
                {
                    if (!MasaTikSerbest()) return;
                    panoAcik = false; panoSifirlaOnay = false; newGameSlot = Tecrube.Yuva;
                    KurulumBasla();
                }, "vurgu");
            }
            else
                MasaDugme(alt, Dil.L("Şirketi kurmaya geç"), Dil.F("{0}. döngü", v.dongu), () => { panoAcik = false; panoSifirlaOnay = false; newGameSlot = Tecrube.Yuva; anaEkran = AnaEkran.Kurulum; }, "vurgu");   // u98: yeni şirket bu tecrübenin yuvasına

            // Bilgi kutusu (üstüne gelince; BMBP tarzı koyu, ince çerçeveli)
            panoIpucu = U.Gecirgen(panoPerde, "rk-ipucu");
            panoIpucuAd = U.Kalin(panoIpucu, "", "rk-ipucu-ad");
            panoIpucuTur = U.Yazi(panoIpucu, "", "rk-ipucu-tur");
            U.Gecirgen(panoIpucu, "rk-ipucu-cizgi");
            panoIpucuEtki = U.Yazi(panoIpucu, "", "rk-ipucu-etki");
            panoIpucuBedel = U.Kalin(panoIpucu, "", "rk-ipucu-bedel");
            U.Goster(panoIpucu, false);

            // u214: odak görünümü (en üstte). Satın almadan sonra pano yeniden kurulduysa aynı nesneyle, uçmadan yeniden açılır.
            RkOdakKatmaniKur();
            if (rkOdakKod != null)
            {
                if (rkOdakKapaniyor || !rkKayitlar.ContainsKey(rkOdakKod)) RkOdakSifirla();
                else RkOdakAc(rkOdakKod, false);
            }
        }

        static void PanoSatir(VisualElement ust, string ad, string deger)
        {
            var s = U.Gecirgen(ust, "pano-satir");
            U.Yazi(s, ad, "pano-satir-ad");
            U.Kalin(s, deger, "pano-satir-deger");
        }

        // ------------------------------------------------------------------ rozet kutusu (u190)

        /// <summary>Kutuyu alana sığdırır (oranı korur, ortalar). Alanın boyu değişince (GeometryChangedEvent).</summary>
        static void RkOlcekle(VisualElement alan, VisualElement kutu, float gen, float yuk)
        {
            if (alan == null || kutu == null) return;
            var r = alan.contentRect;
            if (float.IsNaN(r.width) || float.IsNaN(r.height) || r.width < 1f || r.height < 1f) return;
            float k = Mathf.Min(r.width / gen, r.height / yuk);
            kutu.style.scale = new Scale(new Vector3(k, k, 1f));
            kutu.style.left = (r.width - gen * k) * 0.5f;
            kutu.style.top = (r.height - yuk * k) * 0.5f;
            kutu.style.visibility = Visibility.Visible;
        }

        /// <summary>u192: sahnede kutunun bıraktığı paylar (panel px). Üstte başlık şeridi (pano-ust: 24 + 56), altta kenar payı;
        /// sağda "Nasıl çalışır?" kartı ve üstünde aynı genişlikte puan hapı (304 + pano-orta sağ payı 32 + 24 boşluk); solda en çok 280 (alttaki
        /// "Puanları geri al" düğmesi çekmecenin önünde kalmasın). Kurye.uss'teki pano-ust / pano-orta / pano-bilgi ölçüleriyle eş.</summary>
        const float RkUstPay = 88f, RkUstPayIflas = 104f, RkAltPay = 16f, RkSagPay = 360f, RkSolPayEnCok = 280f;

        /// <summary>
        /// u190b: sahne.png perdeyi kaplar; kutu katmanı aynı dönüşümle sahnedeki kutunun çerçevesine (yerlesim.json > sahne)
        /// yerleşir ve ölçeklenir. u192: kutu artık ekranın tam boyunu doldurmaz: başlık şeridinin altı ile alt kenar payı
        /// arasına ve sağdaki kartın soluna sığar (üstte, altta nefes payı; başlık, düğmeler ve kart kutuya binmez). Sahne
        /// resmi kutunun çevresinde geniş bir masa bıraktığı için bu ölçekte de ekranı kaplar; kaplamazsa (çok geniş / dar
        /// pencere) kaplama öncelikli: ölçek büyür, resim kenara dayanır (koyu boşluk kalmaz).
        /// </summary>
        static void RkSahneOlcekle(VisualElement sahne, VisualElement kutu, RkSahne yer, int dokuG, int dokuY, float gen, float yuk, float ustPay,
                                   VisualElement yazilar = null, VisualElement canli = null, float canliGen = 0f)
        {
            if (sahne == null || kutu == null || yer == null || dokuG <= 0 || dokuY <= 0 || gen <= 0f || yuk <= 0f) return;
            var r = sahne.contentRect;
            if (float.IsNaN(r.width) || float.IsNaN(r.height) || r.width < 1f || r.height < 1f) return;
            float W = r.width, H = r.height;
            float sol = Mathf.Clamp(W * 0.12f, 24f, RkSolPayEnCok), sag = W - RkSagPay;
            if (sag - sol < W * 0.45f) { sol = 24f; sag = Mathf.Max(W - RkSagPay, W * 0.6f); }   // dar pencere
            float ust = Mathf.Min(ustPay, H * 0.2f), alt = Mathf.Min(RkAltPay, H * 0.05f);
            float kh = Mathf.Max(1f, H - ust - alt);               // kutunun ekrandaki yüksekliği
            float kw = kh * gen / yuk;
            if (kw > sag - sol) { kw = Mathf.Max(1f, sag - sol); kh = kw * yuk / gen; }
            float hb = Mathf.Max(0.05f, yer.y1 - yer.y0);
            float s = kh / (hb * dokuY);
            s = Mathf.Max(s, Mathf.Max(W / dokuG, H / dokuY));     // sahne her zaman ekranı kaplasın
            float dg = dokuG * s, dy = dokuY * s;
            kh = hb * dy;
            kw = kh * gen / yuk;
            float ox = (sol + sag) * 0.5f - kw * 0.5f - yer.x0 * dg;
            float oy = (ust + H - alt) * 0.5f - kh * 0.5f - yer.y0 * dy;
            ox = Mathf.Clamp(ox, W - dg, 0f);
            oy = Mathf.Clamp(oy, H - dy, 0f);
            sahne.style.backgroundRepeat = new BackgroundRepeat(Repeat.NoRepeat, Repeat.NoRepeat);
            sahne.style.backgroundSize = new BackgroundSize(dg, dy);
            sahne.style.backgroundPositionX = new BackgroundPosition(BackgroundPositionKeyword.Left, ox);
            sahne.style.backgroundPositionY = new BackgroundPosition(BackgroundPositionKeyword.Top, oy);
            float k = kh / yuk;
            kutu.style.scale = new Scale(new Vector3(k, k, 1f));
            kutu.style.left = ox + yer.x0 * dg;
            kutu.style.top = oy + yer.y0 * dy;
            kutu.style.visibility = Visibility.Visible;
            var yt = yazilar != null ? RkYaziTablosu() : null;
            if (yt != null)
            {
                // u199: yazı katmanı sahnenin tasarım boyunda (yazilar.json > genislik); sahneyle aynı yere, aynı ölçeğe
                float ky = dg / yt.genislik;
                yazilar.style.scale = new Scale(new Vector3(ky, ky, 1f));
                yazilar.style.left = ox;
                yazilar.style.top = oy;
                yazilar.style.visibility = Visibility.Visible;
            }
            if (canli != null && canliGen > 0f)
            {
                // u210: canlı katman da sahnenin tasarım boyunda; sahneyle aynı yere, aynı ölçeğe
                float kc = dg / canliGen;
                canli.style.scale = new Scale(new Vector3(kc, kc, 1f));
                canli.style.left = ox;
                canli.style.top = oy;
                canli.style.visibility = Visibility.Visible;
            }
        }

        // ------------------------------------------------------------------ u210: masadaki canlı katman

        /// <summary>Kahvenin üstünde aynı anda dönen buhar tutamı sayısı.</summary>
        const int RkBuharSayi = 9;

        /// <summary>yazilar.json > canli'daki nokta; dosyada yoksa (u210'dan önce üretilmiş sahne) verilen sabit. Sabitler
        /// bugünkü yerleşimden, Blender betiğinin izdüşümüyle hesaplandı (u214: rozet_kutusu.py > masa_ciz: fincan u 0.150 v 0.718,
        /// telefon u 0.1716 v 0.315; yerlesim.json > sahne). Eşyalar taşınırsa sahne yeniden üretilir, yerler dosyadan gelir.</summary>
        static RkCanli RkCanliNokta(RkYazilar tablo, string kod, float x, float y, float r)
        {
            if (tablo != null && tablo.canli != null)
                foreach (var c in tablo.canli)
                    if (c != null && c.kod == kod && c.r > 0f) return c;
            return new RkCanli { kod = kod, x = x, y = y, r = r };
        }

        /// <summary>
        /// u210: rozet masası hep canlı. Sahne önceden render edilmiş tek resim olduğu için hareket arayüzden bindirilir:
        /// fincandaki kahvenin üstünde hiç durmadan yükselen buhar (yumuşak beyaz tutamlar: yükselir, sağa sola salınır,
        /// büyür, solar; her biri ayrı sürede ve ayrı fazda, döngü göze batmaz), kahvenin yüzeyinde çok hafif gezinen bir
        /// parıltı ve telefondaki kazanç grafiğinin uç noktasında yavaş bir nabız halkası. Katman sahnenin tasarım boyunda
        /// kurulur (yazı katmanı gibi), RkSahneOlcekle sahneyle birlikte taşır ve ölçekler; kutunun ve arayüzün altında
        /// kalır. Yerler yazilar.json > canli'dan (yoksa RkCanliNokta'daki sabitler). Hareket Time.unscaledTime ile, katmanın
        /// kendi zamanlayıcısında (16 ms); yalnız translate / scale / opacity değişir (yerleşim yeniden hesaplanmaz). Pano
        /// kapanınca iş duraklatılır (PanoYenile), pano yeniden kurulunca katmanla birlikte gider.
        /// </summary>
        VisualElement RkCanliKur(VisualElement ust, RkSahne sahne, out float gen)
        {
            var tablo = RkYaziTablosu();
            gen = tablo != null ? tablo.genislik : (sahne != null ? sahne.genislik : 0);
            float yuk = tablo != null ? tablo.yukseklik : (sahne != null ? sahne.yukseklik : 0);
            if (gen <= 0f || yuk <= 0f) { gen = 0f; return null; }
            var kat = U.Gecirgen(ust, "rk-canli");
            kat.style.width = gen;
            kat.style.height = yuk;
            kat.style.visibility = Visibility.Hidden;   // ilk ölçekten önce görünmesin
            var doku = new StyleBackground(RkTutam());

            // kahve: üstünde ince buhar kıvrımları (yüzeydeki parıltı kalktı: sahte duruyordu; parlaklık render'da)
            var kahve = RkCanliNokta(tablo, "kahve", 0.12807f, 0.73393f, 0.03481f);   // dil:yok
            float kx = kahve.x * gen, ky = kahve.y * yuk, kr = kahve.r * gen;
            var buhar = new VisualElement[RkBuharSayi];
            for (int i = 0; i < RkBuharSayi; i++)
            {
                var b = U.Gecirgen(kat, "rk-buhar");
                RkYerlestir(b, kx, ky, kr * 0.34f, kr * 1.30f);
                b.style.backgroundImage = doku;
                b.style.opacity = 0f;
                buhar[i] = b;
            }

            // telefon: haritadaki kurye noktasında nabız halkası (eski: kazanç grafiğinin ucu)
            var uc = RkCanliNokta(tablo, "kurye_nokta", 0.17078f, 0.31697f, 0.00237f);   // dil:yok
            float nr = Mathf.Max(uc.r * gen * 1.6f, 3.5f);
            var nabiz = U.Gecirgen(kat, "rk-canli-nabiz");
            RkYerlestir(nabiz, uc.x * gen, uc.y * yuk, nr * 2f, nr * 2f);
            nabiz.style.opacity = 0f;

            rkCanliIs = kat.schedule.Execute(() => RkCanliKare(buhar, nabiz, kr)).Every(16);
            rkCanliDurdu = false;
            return kat;
        }

        /// <summary>Canlı katmanın bir karesi (RkCanliKur'un zamanlayıcısından). kr: kahvenin yarıçapı (katmanın tasarım px'i).</summary>
        static void RkCanliKare(VisualElement[] buhar, VisualElement nabiz, float kr)
        {
            float t = Time.unscaledTime;
            for (int i = 0; i < buhar.Length; i++)
            {
                // ince, uzun kıvrımlar: her birinin ömrü farklı (5.2 – 6.8 sn), başlangıcı altın oranla kaydırılmış.
                // Tepeden bakış: buhar kahvenin üstünden yavaşça süzülür, kıvrılır, incelir ve kaybolur; parlak leke yok.
                float sure = 5.2f + 0.4f * ((i * 37) % 5);
                float p = Mathf.Repeat(t / sure + i * 0.618f, 1f);
                float x0 = kr * 0.40f * Mathf.Sin(i * 2.4f), y0 = kr * 0.22f * Mathf.Cos(i * 2.4f);   // kahvenin yüzeyinde çıkış yeri
                float kivrim = Mathf.Sin(p * 6.5f + i * 1.7f + t * 0.45f);
                float dx = x0 * (1f - 0.4f * p) + kivrim * kr * 0.22f * p + kr * 0.18f * p;   // hafifçe sağa (kapı solda)
                float dy = y0 - kr * (0.05f + 1.20f * p);
                float gir = Mathf.Clamp01(p / 0.25f);
                float a = gir * gir * (3f - 2f * gir) * Mathf.Pow(1f - p, 1.8f) * 0.20f;
                var b = buhar[i];
                b.style.translate = new Translate(new Length(dx), new Length(dy));
                b.style.scale = new Scale(new Vector3(0.7f + 0.9f * p, 0.8f + 0.5f * p, 1f));
                b.style.rotate = new Rotate(new Angle(kivrim * 28f * (0.3f + p), AngleUnit.Degree));
                b.style.opacity = a;
            }
            // grafiğin ucu: büyüyüp solan halka
            float q = Mathf.Repeat(t / 1.9f, 1f);
            float ns = 1f + 2.2f * q;
            nabiz.style.scale = new Scale(new Vector3(ns, ns, 1f));
            nabiz.style.opacity = (1f - q) * (1f - q) * 0.9f;
        }

        /// <summary>Yumuşak kenarlı beyaz leke (koddan, bir kez): buhar tutamları ve kahvedeki parıltı; rengi USS'ten (tint).</summary>
        static Texture2D RkYumusak()
        {
            if (rkYumusak != null) return rkYumusak;
            const int n = 64;
            var t = new Texture2D(n, n, TextureFormat.RGBA32, false)
            {
                name = "RozetKutusuYumusak", wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear, hideFlags = HideFlags.DontSave
            };
            var px = new Color32[n * n];
            for (int y = 0; y < n; y++)
                for (int x = 0; x < n; x++)
                {
                    float dx = (x + 0.5f) / n * 2f - 1f, dy = (y + 0.5f) / n * 2f - 1f;
                    float a = Mathf.Clamp01(1f - Mathf.Sqrt(dx * dx + dy * dy));
                    a = a * a * (3f - 2f * a);
                    px[y * n + x] = new Color32(255, 255, 255, (byte)(a * a * 255f));
                }
            t.SetPixels32(px);
            t.Apply(false, true);
            return rkYumusak = t;
        }

        static Texture2D rkTutam;

        /// <summary>Buhar kıvrımı dokusu (koddan, bir kez): ince, uzun, ortası hafifçe S kıvrımlı, kenarları çok yumuşak
        /// beyaz şerit (yukarı doğru incelir). Rengi USS'ten (tint).</summary>
        static Texture2D RkTutam()
        {
            if (rkTutam != null) return rkTutam;
            const int w = 32, h = 96;
            var t = new Texture2D(w, h, TextureFormat.RGBA32, false)
            {
                name = "RozetKutusuBuhar", wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear, hideFlags = HideFlags.DontSave
            };
            var px = new Color32[w * h];
            for (int y = 0; y < h; y++)
            {
                float v = (y + 0.5f) / h;                                   // 0 alt (kahve), 1 üst
                float merkez = 0.5f + 0.16f * Mathf.Sin(v * 5.5f);          // S kıvrımı
                float en = Mathf.Lerp(0.20f, 0.07f, v);                     // yukarı doğru incelir
                float boy = Mathf.Sin(Mathf.PI * Mathf.Clamp01(v)) ;        // iki uçta söner
                for (int x = 0; x < w; x++)
                {
                    float u = (x + 0.5f) / w;
                    float d = Mathf.Abs(u - merkez) / en;
                    float a = Mathf.Clamp01(1f - d);
                    a = a * a * (3f - 2f * a) * boy;
                    px[y * w + x] = new Color32(255, 255, 255, (byte)(a * 255f));
                }
            }
            t.SetPixels32(px);
            t.Apply(false, true);
            return rkTutam = t;
        }

        /// <summary>Resources/UI/RozetKutusu/yazilar.json (yoksa null, sessizce: yazısı render'da olan eski sahne).</summary>
        static RkYazilar RkYaziTablosu()
        {
            if (rkYaziArandi) return rkYaziTablo;
            rkYaziArandi = true;
            var ta = Resources.Load<TextAsset>("UI/RozetKutusu/yazilar");
            if (ta == null) return null;
            try
            {
                var t = JsonUtility.FromJson<RkYazilar>(ta.text);
                if (t != null && t.yazilar != null && t.genislik > 0 && t.yukseklik > 0) rkYaziTablo = t;
            }
            catch (Exception ex) { Debug.LogWarning("Rozet kutusu: yazilar.json okunamadı, masadaki yazılar çizilmiyor: " + ex.Message); }
            return rkYaziTablo;
        }

        /// <summary>
        /// u199: masadaki eşyaların (telefon ekranı, fatura, sipariş fişi) yazıları. Render'da yoklar; burada oyunun diliyle
        /// (Dil.L), sahnenin üstüne etiket olarak dizilir. Kamera masaya dik baktığı için yazı yalnız ölçeklenir ve döner:
        /// yer, boy ve açı Blender betiğinin geometriden hesaplayıp yazdığı yazilar.json'dan. Katman sahnenin tasarım boyunda
        /// kurulur, RkSahneOlcekle onu sahneyle birlikte taşır ve ölçekler. Japonca / Çince / Korece / Arapça arayüzün
        /// öbür yazılarıyla aynı yoldan (sistem yazı tipi, Arapçada kendiliğinden sağdan sola). Uzun çeviri "en"e sığmazsa küçülür.
        /// </summary>
        VisualElement RkYazilariKur(VisualElement ust)
        {
            var tablo = RkYaziTablosu();
            if (tablo == null) return null;
            var kat = U.Gecirgen(ust, "rk-yazilar");
            kat.style.width = tablo.genislik;
            kat.style.height = tablo.yukseklik;
            kat.style.visibility = Visibility.Hidden;   // ilk ölçekten önce görünmesin
            foreach (var y in tablo.yazilar)
            {
                if (y == null) continue;
                string metin = RkYaziMetni(y);
                if (string.IsNullOrEmpty(metin)) continue;
                var kok = U.Gecirgen(kat, "rk-yz-kok");
                kok.style.left = y.x * tablo.genislik;
                kok.style.top = y.y * tablo.yukseklik;
                if (Mathf.Abs(y.aci) > 0.01f) kok.style.rotate = new Rotate(new Angle(y.aci, AngleUnit.Degree));
                var l = U.Yazi(kok, "", "rk-yz");
                if (y.kalin) U.Kalinlastir(l);
                U.Metin(l, metin);
                float boyPx = Mathf.Max(1f, y.boy * tablo.yukseklik);
                l.style.fontSize = boyPx;
                var renk = Color.black;
                if (!string.IsNullOrEmpty(y.renk)) ColorUtility.TryParseHtmlString(y.renk, out renk);
                renk.a = y.alfa > 0f ? Mathf.Clamp01(y.alfa) : 1f;
                l.style.color = renk;
                if (y.hiza == 2) l.style.right = 0f; else l.style.left = 0f;
                l.style.translate = new Translate(Length.Percent(y.hiza == 1 ? -50f : 0f), Length.Percent(-50f));
                if (y.en > 0f)
                {
                    float maks = y.en * tablo.genislik;
                    bool kuculdu = false;
                    l.RegisterCallback<GeometryChangedEvent>(e =>
                    {
                        if (kuculdu || e.newRect.width <= maks + 0.5f) return;
                        kuculdu = true;
                        l.style.fontSize = Mathf.Max(1f, boyPx * maks / e.newRect.width);
                    });
                }
            }
            return kat;
        }

        /// <summary>Masadaki bir yazının etkin dildeki metni (yazilar.json > kod). Marka adı, numaralar ve dükkân adları çevrilmez.</summary>
        string RkYaziMetni(RkYazi y)
        {
            var tarih = new DateTime(2026, 3, 12);
            switch (y.kod ?? "")
            {
                // telefon: kurye uygulaması
                case "aktif": return Dil.L("Aktif siparişler");
                case "hazir": return Dil.L("Hazır");
                case "hazirlaniyor": return Dil.L("Hazırlanıyor");
                case "teslim": return Dil.L("Teslim et");
                case "kazanc": return Dil.L("Bugünkü kazanç");
                case "bugun": return Dil.L("Bugün");
                case "hedef": return Dil.L("Hedef");
                case "teslimat": return Dil.L("Teslimat");
                case "tel_varis": return Dil.L("Tahmini varış");
                case "tel_sure": return Dil.F("{0} dk", 8);
                case "tel_musteri": return Dil.L("Müşteri");
                case "tel_km1": return (1.4).ToString("0.0", Dil.Kultur) + " km";   // dil:yok
                case "tel_km2": return (2.1).ToString("0.0", Dil.Kultur) + " km";   // dil:yok
                // fatura (alıcı: oyuncunun şirketi)
                case "hizmet": return Dil.L("Kurye ve teslimat hizmetleri");
                case "fatura": return Dil.L("FATURA");
                case "tarih": return tarih.ToString("d", Dil.Kultur);   // dil:yok
                case "vade": return tarih.AddDays(14).ToString("d", Dil.Kultur);   // dil:yok
                case "vergi_no": return Dil.L("Vergi No") + ": 482 019 3371";
                case "fatura_no": return Dil.L("Fatura No");
                case "tarih_etiket": return Dil.L("Tarih");
                case "son_odeme": return Dil.L("Son ödeme");
                case "birim": return Dil.L("Birim fiyat");
                case "odeme": return Dil.L("Ödeme") + ":";
                case "tesekkur": return Dil.L("Teşekkür ederiz!");
                case "alici": return Dil.L("Alıcı");
                case "sirket": return string.IsNullOrWhiteSpace(companyName) ? Dil.L("Swift Courier") : companyName.Trim();
                case "aciklama": return Dil.L("Açıklama");
                case "adet": return Dil.L("Adet");
                case "tutar": return Dil.L("Tutar");
                case "kalem_kira": return Dil.L("Ofis kirası");
                case "kalem_maas": return Dil.L("Maaş");
                case "kalem_komisyon": return Dil.L("Komisyon");
                case "kalem_vergi": return Dil.L("Vergi");
                case "ara_toplam": return Dil.L("Ara toplam");
                case "kdv": return Dil.L("KDV") + " %20";   // U.Metin yüzdeyi dile göre çevirir ("20%")
                case "toplam": return Dil.L("TOPLAM");
                case "odendi": return Dil.L("ÖDENDİ");
                // sipariş fişi
                case "fis_no": return "#4827 · 19:42";   // dil:yok
                case "fis_ayran": return "1 × " + Dil.L("Ayran");
                case "fis_teslimat": return Dil.L("Teslimat ücreti");
                case "afiyet": return Dil.L("Afiyet olsun!");
                // u214: kurye kimlik kartı
                case "kimlik_kurye": return Dil.L("KURYE");
            }
            string m = y.metin ?? "";
            if (m.Length > 1 && m[0] == '€' &&
                double.TryParse(m.Substring(1), System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out double tutar))
                return Dil.Para(tutar, false);
            return m;
        }

        /// <summary>Resources/UI/RozetKutusu/sahne.png (yoksa null, sessizce: eski görünüm).</summary>
        static Texture2D RkSahneDoku()
        {
            const string ad = "@sahne";
            if (rkDokular.TryGetValue(ad, out var t)) return t;
            t = Resources.Load<Texture2D>("UI/RozetKutusu/sahne");
            rkDokular[ad] = t;
            return t;
        }

        /// <summary>Kutunun içinde (cx, cy) merkezli, g x y boyunda mutlak yerleşim (tasarım px).</summary>
        static void RkYerlestir(VisualElement e, float cx, float cy, float g, float y)
        {
            e.style.position = Position.Absolute;
            e.style.left = cx - g * 0.5f;
            e.style.top = cy - y * 0.5f;
            e.style.width = g;
            e.style.height = y;
        }

        /// <summary>Resources/UI/RozetKutusu/&lt;ad&gt;.png (Blender, rozet_kutusu.py). Yoksa null; eksik görseller bir kez bildirilir
        /// (sessiz: bildirilmez; u214: odağın büyük / parlak kareleri yoksa küçük resim kullanılır, düz görünüme düşülmez).</summary>
        static Texture2D RkDoku(string ad, bool sessiz = false)
        {
            if (string.IsNullOrEmpty(ad)) return null;
            if (rkDokular.TryGetValue(ad, out var t)) return t;
            t = Resources.Load<Texture2D>("UI/RozetKutusu/" + ad);
            if (t == null && !sessiz && !rkEksikYazildi)
            {
                rkEksikYazildi = true;
                Debug.Log("Rozet kutusu: Resources/UI/RozetKutusu/" + ad + ".png yok; düz görünüme düşülüyor. " +
                          "Görselleri Kurye Tycoon > Blender menüsünden (rozet_kutusu.py) üret.");   // dil:yok
            }
            rkDokular[ad] = t;
            return t;
        }

        /// <summary>Puanı yeten rozetin arkasındaki yumuşak altın parıltı (koddan, bir kez).</summary>
        static Texture2D RkParilti()
        {
            if (rkParilti != null) return rkParilti;
            const int n = 64;
            var t = new Texture2D(n, n, TextureFormat.RGBA32, false)
            {
                name = "RozetKutusuParilti", wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear, hideFlags = HideFlags.DontSave
            };
            var px = new Color32[n * n];
            for (int y = 0; y < n; y++)
                for (int x = 0; x < n; x++)
                {
                    float dx = (x + 0.5f) / n * 2f - 1f, dy = (y + 0.5f) / n * 2f - 1f;
                    float a = Mathf.Clamp01(1f - Mathf.Sqrt(dx * dx + dy * dy));
                    a = a * a * (3f - 2f * a);
                    px[y * n + x] = new Color32(255, 212, 110, (byte)(a * 210f));
                }
            t.SetPixels32(px);
            t.Apply(false, true);
            return rkParilti = t;
        }

        /// <summary>kutu.png yoksa: kapak, gövde, kadife tepsi ve çekmece düz şekillerle (yerleşim aynı).</summary>
        static void RkYedekKutu(VisualElement kutu, RozetKutusuYerlesim yer, float kg, float ky2)
        {
            kutu.AddToClassList("yedek");
            void Dik(RkAlan a, float ic, params string[] s)
            {
                var e = U.Gecirgen(kutu, "rk-y");
                foreach (var c in s) e.AddToClassList(c);
                e.style.left = a.x0 * kg + ic;
                e.style.top = a.y0 * ky2 + ic;
                e.style.width = (a.x1 - a.x0) * kg - 2f * ic;
                e.style.height = (a.y1 - a.y0) * ky2 - 2f * ic;
            }
            var ck = yer.cekmece;
            var kapak = new RkAlan { x0 = yer.kutu.x0 + 0.05f, y0 = Mathf.Max(0.005f, yer.kapakUcu), x1 = yer.kutu.x1 - 0.05f, y1 = yer.kutu.y0 + 0.01f };
            Dik(ck, 0f, "rk-y-ahsap");
            Dik(ck, 12f, "rk-y-kadife");
            Dik(kapak, 0f, "rk-y-ahsap");
            Dik(kapak, 18f, "rk-y-kadife");
            Dik(yer.kutu, 0f, "rk-y-ahsap");
            Dik(yer.tepsi, 0f, "rk-y-kadife");
        }

        /// <summary>
        /// Bir yuva: rozet ya da marka nesnesi (PNG; yoksa yuvarlak rozet ve düz simge). Sahip olunmayan karanlık siluet, sahip olunan
        /// renkli, puanı yeten parlar. Üstüne gelince bilgi kutusu. u214: tıklayınca odak görünümü açılır (RkOdakAc); satın alma
        /// odaktaki düğmeyle (aynı mantık: k.al).
        /// </summary>
        void RkYuva(VisualElement ust, RkKayit k, float cx, float cy, float boy)
        {
            var yuva = U.El(ust, "rk-yuva", k.rozet ? "rk-rozet" : "rk-nesne");   // u220: çekmecedeki geliştirmelerin kendi tonu (USS)
            k.yuva = yuva;
            rkKayitlar[k.kod] = k;
            RkYerlestir(yuva, cx, cy, boy, boy);
            bool sahip = k.alindi || k.seviye > 0;
            yuva.AddToClassList(sahip ? "renkli" : "kilitli");
            if (k.alinir) yuva.AddToClassList("alinir");
            if (k.alindi) yuva.AddToClassList("alindi");
            if (k.alinir) U.Gecirgen(yuva, "rk-parilti").style.backgroundImage = new StyleBackground(RkParilti());
            var pin = U.Gecirgen(yuva, "rk-pin");
            var tex = RkDoku(k.doku);
            if (tex != null) pin.style.backgroundImage = new StyleBackground(tex);
            else
            {
                pin.AddToClassList("yedek");
                if (sahip) { U.Zemin(pin, U.A(UITheme.Accent, 0.6f)); MasaKenar(pin, MasaVurgu); }
                U.Simge(pin, k.simge, Color.white, boy * 0.45f);
            }

            yuva.RegisterCallback<PointerEnterEvent>(_ =>
            {
                if (panoIpucu == null || rkOdakKod != null) return;   // odak açıkken bilgi kutusu yok
                U.Metin(panoIpucuAd, k.ad);
                U.Metin(panoIpucuTur, k.tur);
                U.Metin(panoIpucuEtki, Buyut(k.etki));
                if (k.alindi) { U.Metin(panoIpucuBedel, k.rozet ? Dil.L("✓ Alındı") : Dil.L("✓ En üst seviye")); U.Renk(panoIpucuBedel, KIyiAcik); }
                else
                {
                    U.Metin(panoIpucuBedel, k.alinir ? Dil.F("{0} puan · tıkla, al", k.bedel) : Dil.F("{0} puan · puanın yetmiyor", k.bedel));
                    U.Renk(panoIpucuBedel, k.alinir ? KHardalAcik : KKotuAcik);
                }
                var r = yuva.worldBound;
                var p = panoPerde.WorldToLocal(new Vector2(r.center.x, r.yMin));
                panoIpucu.style.left = p.x;
                panoIpucu.style.top = p.y - 6f;
                U.Goster(panoIpucu, true);
            });
            yuva.RegisterCallback<PointerLeaveEvent>(_ => { if (panoIpucu != null) U.Goster(panoIpucu, false); });
            U.Tikla(yuva, () =>
            {
                if (rkOdakKod != null) return;
                RkOdakAc(k.kod, true);
            });
        }

        // ------------------------------------------------------------------ u214: odak görünümü

        /// <summary>Esc (GameUI.OnGUI): önce açık odağı kapatır, odak yoksa panoyu.</summary>
        void PanoEsc()
        {
            if (rkOdakKod != null && !rkOdakKapaniyor && rkOdak != null) { RkOdakKapat(); return; }
            panoAcik = false;
            panoSifirlaOnay = false;
        }

        /// <summary>Odak katmanı (PanoKur'un sonunda; panonun en üstünde, kapalıyken gizli): karartma ve kenar gölgesi (tıklanınca
        /// kapatır), nesnenin arkasındaki altın ışıma, uçan nesne (içinde süzülen kat: büyük resim ve parlama karesi), ayrıntı kartı.</summary>
        void RkOdakKatmaniKur()
        {
            rkOdak = U.Gecirgen(panoPerde, "rk-odak");
            rkOdakPerde = U.El(rkOdak, "rk-odak-perde");
            U.Gecirgen(rkOdakPerde, "rk-odak-kenar").style.backgroundImage = new StyleBackground(RkKenar());
            rkOdakPerde.RegisterCallback<ClickEvent>(e => { if (e.button == 0) RkOdakKapat(); });
            rkOdakIsik = U.Gecirgen(rkOdak, "rk-odak-isik");
            rkOdakIsik.style.backgroundImage = new StyleBackground(RkParilti());
            rkOdakNesne = U.El(rkOdak, "rk-odak-nesne");   // tıklama perdeye geçmesin (nesneye tıklamak kapatmaz)
            rkOdakYuzer = U.Gecirgen(rkOdakNesne, "rk-odak-yuzer");
            rkOdakResim = U.Gecirgen(rkOdakYuzer, "rk-odak-resim");
            rkOdakParlak = U.Gecirgen(rkOdakYuzer, "rk-odak-resim", "rk-odak-parlak");
            rkOdakPanel = U.El(rkOdak, "rk-odak-panel");
            U.Goster(rkOdak, false);
            rkOdak.RegisterCallback<GeometryChangedEvent>(_ => { if (rkOdakKod != null && !rkOdakKapaniyor) RkOdakYerlesim(); });
        }

        /// <summary>Odaktaki nesnenin ekrandaki kutusu (panonun yerel koordinatında) ve kartın yeri: nesne solda, kart sağda,
        /// ikisi birlikte ortada; nesne ekran yüksekliğinin ~%60'ı (büyük resmin piksel boyunu çok aşmaz: net kalsın).</summary>
        Rect RkOdakKutusu(out float panelX, out float panelG)
        {
            var r = panoPerde.contentRect;
            float W = float.IsNaN(r.width) || r.width < 1f ? 1920f : r.width, H = float.IsNaN(r.height) || r.height < 1f ? 1080f : r.height;
            panelG = Mathf.Clamp(W * 0.27f, 300f, 400f);
            float S = Mathf.Min(H * 0.60f, W - panelG - 160f, 700f);
            S = Mathf.Max(S, 160f);
            float bosluk = 40f, toplam = S + bosluk + panelG;
            float x0 = Mathf.Max(24f, (W - toplam) * 0.5f);
            panelX = x0 + S + bosluk;
            return new Rect(x0, H * 0.5f - S * 0.5f, S, S);
        }

        void RkOdakYerlesim()
        {
            if (rkOdak == null) return;
            var k = RkOdakKutusu(out float px, out float pg);
            RkYerlestir(rkOdakNesne, k.center.x, k.center.y, k.width, k.height);
            RkYerlestir(rkOdakIsik, k.center.x, k.center.y, k.width * 1.7f, k.height * 1.7f);
            rkOdakPanel.style.position = Position.Absolute;
            rkOdakPanel.style.left = px;
            rkOdakPanel.style.top = k.center.y;
            rkOdakPanel.style.width = pg;
        }

        /// <summary>Yuvanın ekrandaki kutusu (panonun yerel koordinatında). yakin: sahne odak için yakınlaşmışken ölçülüyor
        /// (kapanışta): yakınlaşma geri alınmış hali (nesne, sahne eski boyuna dönerken yuvanın varacağı yere uçar).</summary>
        Rect RkYuvaKutusu(VisualElement yuva, bool yakin)
        {
            var wb = yuva.worldBound;
            Vector2 a = panoPerde.WorldToLocal(wb.min), b = panoPerde.WorldToLocal(wb.max);
            if (yakin && rkSahneKok != null)
            {
                a = rkZoomMerkez + (a - rkZoomMerkez) / RkOdakYakinlik;
                b = rkZoomMerkez + (b - rkZoomMerkez) / RkOdakYakinlik;
            }
            return Rect.MinMaxRect(a.x, a.y, b.x, b.y);
        }

        /// <summary>Nesneyi (yerinde durdururken) yuvasının üstüne taşır ve küçültür: açılışın başı, kapanışın sonu.</summary>
        void RkOdakYuvaya(Rect yuva)
        {
            var k = RkOdakKutusu(out _, out _);
            if (yuva.width < 1f || k.width < 1f) { rkOdakNesne.style.opacity = 0f; return; }
            var d = yuva.center - k.center;
            float s = yuva.width / k.width;
            rkOdakNesne.style.translate = new Translate(new Length(d.x), new Length(d.y));
            rkOdakNesne.style.scale = new Scale(new Vector3(s, s, 1f));
            rkOdakNesne.style.opacity = 1f;
        }

        void RkOdakYerinde()
        {
            rkOdakNesne.style.translate = new Translate(new Length(0f), new Length(0f));
            rkOdakNesne.style.scale = new Scale(Vector3.one);
            rkOdakNesne.style.opacity = 1f;
        }

        /// <summary>
        /// Odağı aç: kod rkKayitlar'da. anim: nesne yuvasından uçar (tıklama); değilse (satın almadan sonra pano yeniden kurulunca)
        /// hemen yerinde açılır, aldıysa bir parlama ve kabarma oynar. Yuvadaki küçük resim odak boyunca gizlenir (nesne oradan kalktı).
        /// </summary>
        void RkOdakAc(string kod, bool anim)
        {
            if (rkOdak == null || panoPerde == null || !rkKayitlar.TryGetValue(kod, out var k)) return;
            if (anim)
            {
                var yr = RkYuvaKutusu(k.yuva, false);
                rkZoomMerkez = yr.center;
            }
            rkOdakKod = kod;
            rkOdakKapaniyor = false;
            rkOdakAcilis = Time.unscaledTime;
            if (panoIpucu != null) U.Goster(panoIpucu, false);
            foreach (var kk in rkKayitlar.Values) kk.yuva?.EnableInClassList("rk-odak-kaynak", kk == k);
            RkOdakPanelDoldur(k);
            RkOdakYerlesim();
            var buyuk = RkDoku(k.doku + "_buyuk", true) ?? RkDoku(k.doku);
            var parlak = RkDoku(k.doku + "_parlak", true);
            rkOdakResim.style.backgroundImage = buyuk != null ? new StyleBackground(buyuk) : new StyleBackground(StyleKeyword.None);
            rkOdakParlak.style.backgroundImage = parlak != null ? new StyleBackground(parlak) : new StyleBackground(StyleKeyword.None);
            U.Goster(rkOdakParlak, parlak != null);
            rkOdakNesne.EnableInClassList("kilitli", !(k.alindi || k.seviye > 0));
            if (rkSahneKok != null) rkSahneKok.style.transformOrigin = new TransformOrigin(new Length(rkZoomMerkez.x), new Length(rkZoomMerkez.y));
            U.Goster(rkOdak, true);
            rkOdak.AddToClassList("rk-anlik");   // başlangıç değerleri geçişsiz yazılsın
            if (anim)
            {
                rkOdak.RemoveFromClassList("acik");
                panoPerde.RemoveFromClassList("rk-odak-acik");
                RkOdakYuvaya(RkYuvaKutusu(k.yuva, false));
                rkOdak.schedule.Execute(() =>
                {
                    if (rkOdakKod != kod || rkOdakKapaniyor) return;
                    rkOdak.RemoveFromClassList("rk-anlik");
                    rkOdak.AddToClassList("acik");
                    panoPerde.AddToClassList("rk-odak-acik");
                    RkOdakYerinde();
                }).StartingIn(30);
            }
            else
            {
                rkOdak.AddToClassList("acik");
                panoPerde.AddToClassList("rk-odak-acik");
                RkOdakYerinde();
                rkOdak.schedule.Execute(() => rkOdak?.RemoveFromClassList("rk-anlik")).StartingIn(30);
                if (rkOdakAlindiAnim) rkOdakParlamaAn = Time.unscaledTime;
            }
            rkOdakAlindiAnim = false;
            rkOdakIs?.Pause();
            rkOdakIs = rkOdak.schedule.Execute(RkOdakKare).Every(16);
        }

        /// <summary>Odağı kapat: kart solar, sahne eski boyuna döner, nesne yuvasına uçar; sonunda katman gizlenir.</summary>
        void RkOdakKapat()
        {
            if (rkOdak == null || rkOdakKod == null || rkOdakKapaniyor) return;
            rkOdakKapaniyor = true;
            rkOdakKapanis = Time.unscaledTime;
            Rect hedef = rkKayitlar.TryGetValue(rkOdakKod, out var k) && k.yuva != null ? RkYuvaKutusu(k.yuva, true) : default;
            rkOdak.RemoveFromClassList("rk-anlik");
            rkOdak.RemoveFromClassList("acik");
            panoPerde.RemoveFromClassList("rk-odak-acik");
            RkOdakYuvaya(hedef);
            var kod = rkOdakKod;
            rkOdak.schedule.Execute(() =>
            {
                if (!rkOdakKapaniyor || rkOdakKod != kod) return;   // bu arada yeniden açıldı
                RkOdakSifirla();
            }).StartingIn(RkOdakSure);
        }

        /// <summary>Odağı hemen, animasyonsuz kapat (pano kapandı ya da kayıt yok).</summary>
        void RkOdakSifirla()
        {
            rkOdakKod = null;
            rkOdakKapaniyor = false;
            rkOdakAlindiAnim = false;
            rkOdakIs?.Pause();
            rkOdakIs = null;
            foreach (var kk in rkKayitlar.Values) kk.yuva?.RemoveFromClassList("rk-odak-kaynak");
            panoPerde?.RemoveFromClassList("rk-odak-acik");
            if (rkOdak != null)
            {
                rkOdak.RemoveFromClassList("acik");
                U.Goster(rkOdak, false);
            }
        }

        /// <summary>Odağın her karesi: nesne çok yavaş süzülür ve hafifçe döner, parlama karesi gelip gider (ışık rozetin üstünde
        /// gezinir), arkadaki ışıma nefes alır; satın alınca kısa bir parlama ve kabarma.</summary>
        void RkOdakKare()
        {
            if (rkOdak == null || rkOdakKod == null) return;
            float t = Time.unscaledTime - rkOdakAcilis;
            float dy = Mathf.Sin(t * 1.15f) * 5f, aci = Mathf.Sin(t * 0.72f + 0.6f) * 2.2f;
            float p = Mathf.Clamp01((Time.unscaledTime - rkOdakParlamaAn) / 0.9f);
            float kabar = p < 1f ? 1f + 0.10f * Mathf.Sin(p * Mathf.PI) : 1f;
            rkOdakYuzer.style.translate = new Translate(new Length(0f), new Length(dy));
            rkOdakYuzer.style.rotate = new Rotate(new Angle(aci, AngleUnit.Degree));
            rkOdakYuzer.style.scale = new Scale(new Vector3(kabar, kabar, 1f));
            float dalga = 0.5f + 0.5f * Mathf.Sin(t * 0.95f - 1.2f);
            rkOdakParlak.style.opacity = dalga * dalga * (3f - 2f * dalga) * 0.95f;
            float gor = rkOdakKapaniyor ? Mathf.Clamp01(1f - (Time.unscaledTime - rkOdakKapanis) / 0.3f) : Mathf.Clamp01(t / 0.4f);
            float isik = 0.55f + 0.12f * Mathf.Sin(t * 1.6f) + (p < 1f ? 0.45f * (1f - p) : 0f);
            rkOdakIsik.style.opacity = isik * gor;
            float isikS = 1f + 0.04f * Mathf.Sin(t * 1.6f) + (p < 1f ? 0.15f * Mathf.Sin(p * Mathf.PI) : 0f);
            rkOdakIsik.style.scale = new Scale(new Vector3(isikS, isikS, 1f));
        }

        /// <summary>Ayrıntı kartı: tür, ad, alt satır (rozet: tek seferlik; geliştirme: seviye ve pip'ler), etki, bedel ve elindeki
        /// puan (yetmiyorsa ne kadar eksik), satın al / yükselt düğmesi (puan yetmiyorsa kapalı), kapat.</summary>
        void RkOdakPanelDoldur(RkKayit k)
        {
            rkOdakPanel.Clear();
            var v = Tecrube.Veri;
            U.Kalin(rkOdakPanel, k.rozet ? Dil.L("Rozet") : Dil.L("Marka geliştirmesi"), "rk-odak-tur");
            U.Kalin(rkOdakPanel, k.ad, "rk-odak-ad");
            U.Yazi(rkOdakPanel, k.tur, "rk-odak-alt");
            if (!k.rozet && k.maks > 0)
            {
                var pipler = U.Gecirgen(rkOdakPanel, "rk-odak-pipler");
                for (int i = 0; i < k.maks; i++) U.Gecirgen(pipler, "rk-pip", i < k.seviye ? "dolu" : null);
            }
            U.Gecirgen(rkOdakPanel, "rk-odak-cizgi");
            U.Yazi(rkOdakPanel, Buyut(k.etki), "rk-odak-etki");
            U.Gecirgen(rkOdakPanel, "rk-odak-cizgi");
            if (k.alindi)
                U.Renk(U.Kalin(rkOdakPanel, k.rozet ? Dil.L("✓ Alındı") : Dil.L("✓ En üst seviye"), "rk-odak-durum"), KIyiAcik);
            else
            {
                var satir = U.Gecirgen(rkOdakPanel, "rk-odak-bedel");
                U.Simge(satir, Icons.Kind.Star, Color.white, 22f, "rk-odak-yildiz");
                U.Kalin(satir, Dil.F("{0} puan", k.bedel), "rk-odak-bedel-yazi");
                U.Yazi(satir, Dil.F("Elinde: {0} puan", v.puan), "rk-odak-elinde");
                if (!k.alinir)
                    U.Renk(U.Yazi(rkOdakPanel, Dil.F("{0} puan daha gerekli", Math.Max(0L, k.bedel - v.puan)), "rk-odak-eksik"), KKotuAcik);
            }
            var dugmeler = U.Gecirgen(rkOdakPanel, "rk-odak-dugmeler");
            if (!k.alindi)
            {
                string yazi = !k.rozet && k.seviye > 0 ? Dil.F("Yükselt · {0} puan", k.bedel) : Dil.F("Al · {0} puan", k.bedel);
                var al = MasaDugme(dugmeler, yazi, null, () => RkOdakSatinAl(k), "vurgu", "rk-odak-al");
                al.SetEnabled(k.alinir);
            }
            MasaDugme(dugmeler, Dil.L("Kapat (Esc)"), null, RkOdakKapat, "rk-odak-kapat");
        }

        /// <summary>Odaktaki "Al" / "Yükselt": eski tıkla-al mantığı (Tecrube.RozetAl / PerkAl). İmza değişir, pano yeniden
        /// kurulur; odak aynı nesneyle açık kalır ve satın almayı bir parlamayla gösterir.</summary>
        void RkOdakSatinAl(RkKayit k)
        {
            if (k == null || k.alindi || !k.alinir || rkOdakKapaniyor || !MasaTikSerbest()) return;   // çift tık iki seviye almasın
            panoSifirlaOnay = false;
            rkOdakAlindiAnim = true;
            if (!k.al()) { rkOdakAlindiAnim = false; RkSalla(rkOdakPanel); }
        }

        /// <summary>Odak perdesinin kenar gölgesi (koddan, bir kez): ortası saydam, kenarlara doğru koyulaşan siyah.</summary>
        static Texture2D RkKenar()
        {
            if (rkKenar != null) return rkKenar;
            const int n = 64;
            var t = new Texture2D(n, n, TextureFormat.RGBA32, false)
            {
                name = "RozetKutusuKenar", wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear, hideFlags = HideFlags.DontSave
            };
            var px = new Color32[n * n];
            for (int y = 0; y < n; y++)
                for (int x = 0; x < n; x++)
                {
                    float dx = (x + 0.5f) / n * 2f - 1f, dy = (y + 0.5f) / n * 2f - 1f;
                    float a = Mathf.Clamp01((Mathf.Sqrt(dx * dx + dy * dy) - 0.35f) / 1.0f);
                    a = a * a * (3f - 2f * a);
                    px[y * n + x] = new Color32(0, 0, 0, (byte)(a * 235f));
                }
            t.SetPixels32(px);
            t.Apply(false, true);
            return rkKenar = t;
        }

        /// <summary>sahne.png'nin bulanık kopyası (GPU'da yarıya yarıya küçültülür, ~1/10 boyda kalır; ekranda büyütülünce yumuşak):
        /// odakta arka planın "odak dışı" katmanı. Bir kez üretilir.</summary>
        static RenderTexture RkBulanik(Texture2D kaynak)
        {
            if (kaynak == null) return null;
            if (rkBulanikRT != null && rkBulanikKaynak == kaynak && rkBulanikRT.IsCreated()) return rkBulanikRT;
            try
            {
                int hedef = Mathf.Max(64, kaynak.width / 10);
                Texture src = kaynak;
                RenderTexture onceki = null;
                int w = kaynak.width, h = kaynak.height;
                while (w / 2 >= hedef)
                {
                    w /= 2;
                    h = Mathf.Max(1, h / 2);
                    var ara = RenderTexture.GetTemporary(w, h, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
                    ara.filterMode = FilterMode.Bilinear;
                    Graphics.Blit(src, ara);
                    if (onceki != null) RenderTexture.ReleaseTemporary(onceki);
                    onceki = ara;
                    src = ara;
                }
                if (rkBulanikRT != null) rkBulanikRT.Release();
                rkBulanikRT = new RenderTexture(w, h, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB)
                {
                    name = "RozetKutusuBulanik", filterMode = FilterMode.Bilinear, wrapMode = TextureWrapMode.Clamp, hideFlags = HideFlags.DontSave
                };
                rkBulanikRT.Create();
                Graphics.Blit(src, rkBulanikRT);
                if (onceki != null) RenderTexture.ReleaseTemporary(onceki);
                rkBulanikKaynak = kaynak;
                return rkBulanikRT;
            }
            catch (Exception ex)
            {
                Debug.LogWarning("Rozet kutusu: sahnenin bulanık kopyası üretilemedi (odakta bulanıklık yok): " + ex.Message);
                return null;
            }
        }

        /// <summary>Bulanık katman sahneyle aynı yerde, aynı boyda (RkSahneOlcekle'nin sahneye verdiği arka plan ölçüsü).</summary>
        static void RkBulanikEsle(VisualElement sahne, VisualElement bulanik)
        {
            if (sahne == null || bulanik == null) return;
            bulanik.style.backgroundRepeat = sahne.style.backgroundRepeat;
            bulanik.style.backgroundSize = sahne.style.backgroundSize;
            bulanik.style.backgroundPositionX = sahne.style.backgroundPositionX;
            bulanik.style.backgroundPositionY = sahne.style.backgroundPositionY;
        }

        // Bilgi kutusu her temada koyu: yazı renkleri koyu temanın renkleri (U paleti açık temada koyulaşır)
        static readonly Color KIyiAcik = new Color32(132, 204, 118, 255), KHardalAcik = new Color32(242, 196, 84, 255),
                              KKotuAcik = new Color32(238, 110, 88, 255);

        /// <summary>Puanı yetmeyen yuva tıklanınca sağa sola sallanır.</summary>
        static void RkSalla(VisualElement yuva)
        {
            yuva.AddToClassList("salla");
            yuva.schedule.Execute(() => { yuva.RemoveFromClassList("salla"); yuva.AddToClassList("salla2"); }).StartingIn(90);
            yuva.schedule.Execute(() => yuva.RemoveFromClassList("salla2")).StartingIn(180);
        }

        /// <summary>Pirinç plakadaki bedel (★ 300) ya da ✓. u192: yıldız ve sayı plakanın ortasında tek koyu hapta (sarı yıldız
        /// pirinç plakanın üstünde kayboluyordu).</summary>
        static void RkEtiket(VisualElement ust, float cx, float cy, float g, float y, bool alindi, bool alinir, long bedel)
        {
            var e = U.Gecirgen(ust, "rk-etiket");
            RkYerlestir(e, cx, cy, g, y);
            var ic = U.Gecirgen(e, "rk-etiket-ic");
            if (alindi) { e.AddToClassList("tamam"); U.Kalin(ic, "✓", "rk-etiket-yazi"); return; }
            if (!alinir) e.AddToClassList("yetmez");
            U.Simge(ic, Icons.Kind.Star, Color.white, 14f, "rk-etiket-yildiz");
            U.Kalin(ic, bedel.ToString(), "rk-etiket-yazi");
        }

        /// <summary>Marka geliştirmesinin seviye pip'leri (dolu: altın).</summary>
        static void RkPipler(VisualElement ust, float cx, float cy, int dolu, int toplam)
        {
            var s = U.Gecirgen(ust, "rk-pipler");
            RkYerlestir(s, cx, cy, toplam * 15f + 8f, 17f);
            for (int i = 0; i < toplam; i++) U.Gecirgen(s, "rk-pip", i < dolu ? "dolu" : null);
        }

        static string Buyut(string m) => string.IsNullOrEmpty(m) ? m : char.ToUpper(m[0], new System.Globalization.CultureInfo("tr-TR")) + m.Substring(1);
    }
}
