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

    /// <summary>Sahnede arayüzün içini canlı doldurduğu bir dörtgen (yazilar.json > ekranlar; Tools/Blender/rozet_kutusu.py >
    /// ekran_yaz() yazar). Köşeler sahne.png'de 0–1: sol üst (x0, y0), sağ üst (x1, y1), sağ alt (x2, y2), sol alt (x3, y3).
    /// kod: "telefon" (kilit ekranının tamamı), "tel_tarih", "tel_saat", "tel_kart0".."tel_kart2" (ekrandaki parçalar; ekranın
    /// içinde yerleştirilir), "kimlik_arma" (yaka kartında şirket armasının yeri; r, g, b: oradaki ışık, arma renkleri bununla
    /// çarpılır; 0 = bilinmiyor), "kimlik_renk" (eski sahne: yaka kartında şirket renginin küçük karesi).</summary>
    [Serializable]
    public class RkEkran
    {
        public string kod;
        public float x0, y0, x1, y1, x2, y2, x3, y3;
        public float r, g, b;
    }

    /// <summary>Sahnede şirket rengine boyanan katman (yazilar.json > katmanlar; rozet_kutusu.py > kimlik_katmanlari yazar):
    /// Resources/UI/RozetKutusu/&lt;kod&gt;.png, sahne.png'den kesilmiş saydam, gri tonlu resim (yalnız boyanacak yerler; ışık ve
    /// gölge içinde). renk: 0 = şirketin ana rengi, 1 = ikinci rengi. Yeri sahne.png'de 0–1: sol üst (x0, y0), sağ alt (x1, y1).</summary>
    [Serializable]
    public class RkKatman
    {
        public string kod;
        public int renk;
        public float x0, y0, x1, y1;
    }

    [Serializable]
    public class RkYazilar
    {
        public int surum, genislik, yukseklik;
        public RkYazi[] yazilar; public RkCanli[] canli; public RkEkran[] ekranlar; public RkKatman[] katmanlar;
    }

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

        static RozetKutusuYerlesim yuklu, yukluToon;
        static bool toonArandi;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void YerlesimSifirla() { yuklu = null; yukluToon = null; toonArandi = false; }

        /// <summary>Toon denemesi: toon render'ın yanına yazılan kopya (Resources/UI/RozetKutusuToon/yerlesim.json; betik orijinali
        /// kopyalar, yalnız tema alanı ayrı). Yoksa ya da okunamazsa orijinal yerleşim.</summary>
        public static RozetKutusuYerlesim Al(bool toon)
        {
            if (!toon) return Al();
            if (!toonArandi)
            {
                toonArandi = true;
                var ta = Resources.Load<TextAsset>("UI/RozetKutusuToon/yerlesim");
                if (ta != null)
                {
                    try
                    {
                        var y = JsonUtility.FromJson<RozetKutusuYerlesim>(ta.text);
                        var v = Al();
                        // toon kopya eksik / bozuksa orijinale düş (yarım yerleşimle kurma)
                        if (y != null && y.genislik > 0 && y.yukseklik > 0 && !Bos(y.kutu) && !Bos(y.tepsi) && !Bos(y.cekmece) && y.sahne != null &&
                            y.sahne.genislik > 0 && y.sahne.yukseklik > 0 && y.sahne.y1 > y.sahne.y0 && y.rozetBoy > 0f && y.nesneBoy > 0f && y.etiketBoy != null &&
                            y.etiketBoy.w > 0f && y.levhaKapak != null && y.levhaKapak.w > 0f && y.levhaCekmece != null && y.levhaCekmece.w > 0f &&
                            y.rozetler != null && y.nesneler != null)
                        {
                            y.varsayilan = v.varsayilan;
                            yukluToon = y;
                        }
                    }
                    catch (Exception ex) { Debug.LogWarning("Rozet kutusu: toon yerlesim.json okunamadı, orijinal yerleşim: " + ex.Message); }
                }
            }
            return yukluToon ?? Al();
        }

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
        // toon denemesi (AnaMenuGaraj.ToonEtkin): ayrı klasördeki render'lar, RozetToon.uss, el yazısı, fırça filtresi
        const string RkKlasor = "UI/RozetKutusu/", RkToonKlasor = "UI/RozetKutusuToon/";   // dil:yok
        static StyleSheet rkToonStil;
        static bool rkToonStilArandi, rkToonYaziArandi;
        static RkYazilar rkToonYaziTablo;
        static Texture2D rkToonDaire, rkToonIsin, rkToonTutam;
        /// <summary>Sahnenin render tuvali (fırça filtresi buna takılır; yazı ve düğmelere değil).</summary>
        VisualElement rkSahneEl;
        /// <summary>Pano en son toon görünümüyle mi kuruldu (odakta yakınlaşma yok, canlı katmanlar düz).</summary>
        bool rkToonKurulu;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void RkDokuSifirla()
        {
            rkDokular.Clear(); rkEksikYazildi = false; rkParilti = null; rkYumusak = null; rkTutam = null; rkYaziTablo = null; rkYaziArandi = false;
            rkToonStil = null; rkToonStilArandi = false; rkToonYaziArandi = false; rkToonYaziTablo = null; rkToonDaire = null; rkToonIsin = null; rkToonTutam = null;
            rkKenar = null; rkBulanikKaynak = null; rkCamYansima = null;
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
            // toon denemesi: sahnenin tuvaline fırça filtresi (kendi içinde 6/sn kaynar; toon değilse ya da pano kapalıysa sökülür)
            if (rkSahneEl != null)
            {
                if (panoAcik && rkToonKurulu) FircaFiltre.Uygula(rkSahneEl, Time.unscaledTime);
                else FircaFiltre.Kaldir(rkSahneEl);
            }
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
            sb.Append('|').Append(RkToon ? 't' : 'o').Append(AnaMenuGaraj.Surum);   // toon denemesi: stil değişince pano yeniden kurulur
            var sirket = RkSirket();   // yaka kartı: şirketin renkleri, arması, adı
            sb.Append('|').Append(ColorUtility.ToHtmlStringRGB(sirket.ana)).Append(ColorUtility.ToHtmlStringRGB(sirket.ikincil))
              .Append(ColorUtility.ToHtmlStringRGB(sirket.simgeRenk)).Append(ColorUtility.ToHtmlStringRGBA(sirket.zeminRenk))
              .Append(ColorUtility.ToHtmlStringRGBA(sirket.desenRenk)).Append(sirket.simge).Append('.').Append(sirket.desen).Append('|').Append(sirket.ad);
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
            FircaFiltre.Kaldir(rkSahneEl);
            rkSahneEl = null;
            panoPerde.Clear();
            if (rkStil == null) rkStil = Resources.Load<StyleSheet>("UI/Arayuz/RozetKutusu");
            if (rkStil != null && !panoPerde.styleSheets.Contains(rkStil)) panoPerde.styleSheets.Add(rkStil);
            // toon denemesi: düz kart / düğme (RozetToon.uss, RozetKutusu.uss'ten SONRA eklenir), görseller RozetKutusuToon'dan
            bool toon = RkToon;
            var toonStil = toon ? RkToonStil() : null;
            if (toonStil != null && !panoPerde.styleSheets.Contains(toonStil)) panoPerde.styleSheets.Add(toonStil);
            rkToonKurulu = toon;
            panoPerde.EnableInClassList("rk-toon", toon && toonStil != null);
            panoPerde.RemoveFromClassList("rp-kapak-baslikli");   // u323: aşağıda yeniden karar verilir
            panoPerde.EnableInClassList("rk-duz", toon && toonStil != null);
            panoPerde.EnableInClassList("rk-ustun", toon && toonStil != null);   // rk-duz / rk-ustun: yalnız USS özgüllüğü için
            var v = Tecrube.Veri;
            var m = Marka.Veri;
            var yer = RozetKutusuYerlesim.Al(toon);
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
                rkSahneEl = sahneEl;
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
            if (toon && sahneli && RpKapakBaslik)
            {
                // u323 (Erman: başlıktaki not bloğu "alakasız"): başlık ayrı bir eşya değil, kutunun kapağındaki pirinç levhaya
                // kazınmış; sayı ve açıklama levhanın altında kadifeye yaldız baskı (RozetToon.uss > u323). Üstteki başlık kutusu gizli.
                levha.AddToClassList("rp-kapak-baslik");
                U.Kalin(levha, Dil.F("Rozet panosu · {0}. yuva", Tecrube.Yuva + 1), "rk-levha-yazi");
                var baski = U.Gecirgen(kutuEl, "rp-kapak-baski");
                RkYerlestir(baski, lk.x * kg, (lk.y + lk.h * 0.5f) * ky2 + 20f, kg * 0.86f, 34f);
                U.Kalin(baski, Dil.L("Rozetler") + $"  {rozetAlinan} / {rozetSayi}", "rp-kapak-baski-sayi");
                U.Yazi(baski, Dil.L("Tecrübe puanınla al; rozetler ve geliştirmeler her yeni şirkette seninle kalır."), "rp-kapak-baski-yazi");
                if (IflasAkisi.Son == null) panoPerde.AddToClassList("rp-kapak-baslikli");   // iflas satırı varsa başlık kutusu kalır
            }
            else
            {
                U.Kalin(levha, Dil.L("Rozetler"), "rk-levha-yazi");
                U.Kalin(levha, $"{rozetAlinan} / {rozetSayi}", "rk-levha-sayi");
            }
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
            {
                // u98: yeni şirket bu tecrübenin yuvasına. u323: toon'da düğme lastik damga + ıstampa (UiRozetToonArayuz.cs >
                // RpDamgaKur): tıklanınca damga forma basar, iz düşer, sonra kuruluma geçilir.
                Button gec = null;
                Action gecis = () => { panoAcik = false; panoSifirlaOnay = false; newGameSlot = Tecrube.Yuva; anaEkran = AnaEkran.Kurulum; };
                gec = MasaDugme(alt, Dil.L("Şirketi kurmaya geç"), Dil.F("{0}. döngü", v.dongu), () =>
                {
                    RpKurTikla(gec, gecis);   // damga basar / koçan damgalanır, sonra geçiş (UiRozetToonArayuz.cs)
                }, "vurgu");
            }

            // u276: jeton, sarı etiket (UiRozetToonArayuz.cs). Ana eylemin ("Şirketi kurmaya geç") yeri ve biçimi RpKurSecim'den:
            // fişin koçanı (bilgi fişinin altına), kutunun alt ortasında pirinç levha ya da sağ altta damgalı onay kâğıdı.
            if (toon && toonStil != null) RkToonArayuz(hap, alt, bilgi, sahneli ? kutuEl : null, sahneli ? sahneEl : null, kg, ky2);
            // u367: toon'da "Puanları geri al" anahtarı alt şeritte kahve fincanının üstüne biniyordu: kutunun kapağının üstündeki
            // boş masaya (sahneyle birlikte konumlanır; sığmazsa eski yerine döner). UiRozetToonArayuz.cs > RpAnahtarKapagaKoy
            if (toon && toonStil != null && sahneli && (sifirla.ClassListContains("rp-anahtar-kutu") || sifirla.ClassListContains("rp-sifirla-kutu") || sifirla.ClassListContains("rp-kapak-esya")))
                RpAnahtarKapagaKoy(sifirla, kutuEl, sahneEl, ust, new[] { geri, basliklar }, hap, alt, kg, ky2, yer.kapakUcu);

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
            RkToonYaziUygula(panoPerde, true);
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
        /// <summary>Toon sahnede dönen buhar tutamı (u253: az ve geniş; ilk bu kadarı kullanılır).</summary>
        const int RkToonBuharSayi = 4;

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
            bool toon = rkToonKurulu;
            var doku = new StyleBackground(toon ? RkToonTutam() : RkTutam());   // toon: sert kenarlı, düz buhar

            // kahve: üstünde ince buhar kıvrımları (yüzeydeki parıltı kalktı: sahte duruyordu; parlaklık render'da)
            var kahve = RkCanliNokta(tablo, "kahve", 0.12807f, 0.73393f, 0.03481f);   // dil:yok
            float kx = kahve.x * gen, ky = kahve.y * yuk, kr = kahve.r * gen;
            var buhar = new VisualElement[RkBuharSayi];
            for (int i = 0; i < RkBuharSayi; i++)
            {
                var b = U.Gecirgen(kat, "rk-buhar");
                if (toon) RkYerlestir(b, kx, ky, kr * 0.62f, kr * 1.55f);   // u253: toon kıvrımı geniş
                else RkYerlestir(b, kx, ky, kr * 0.34f, kr * 1.30f);
                b.style.backgroundImage = doku;
                b.style.opacity = 0f;
                buhar[i] = b;
            }

            // telefon: yeni sahnede kilit ekranı (yazilar.json > ekranlar > telefon): gerçek saat, tarih, bildirimler.
            // Eski sahnede (ekranlar yok: telefonda harita) kurye noktasında nabız halkası.
            VisualElement nabiz = null;
            RkKilitEl kilit = null;
            var telefon = RkEkranBul(tablo, "telefon");   // dil:yok
            if (telefon != null) kilit = RkKilitKur(kat, tablo, telefon, gen, yuk);
            else
            {
                var uc = RkCanliNokta(tablo, "kurye_nokta", 0.17078f, 0.31697f, 0.00237f);   // dil:yok
                float nr = Mathf.Max(uc.r * gen * 1.6f, 3.5f);
                nabiz = U.Gecirgen(kat, "rk-canli-nabiz");
                RkYerlestir(nabiz, uc.x * gen, uc.y * yuk, nr * 2f, nr * 2f);
                nabiz.style.opacity = 0f;
            }
            // eski sahne (katmansız yaka kartı): şirket adının önündeki küçük kare oyuncunun şirket renginde. Yeni sahnede kartın
            // bütün renkli yerleri katmanlarla boyanır (RkKimlikKur, yazı katmanında)
            var renkYer = RkEkranBul(tablo, "kimlik_renk");   // dil:yok
            if (renkYer != null)
            {
                var kare = RkEkranKur(kat, renkYer, gen, yuk, 20f, out _, "rk-kimlik-renk");
                if (kare != null) kare.style.backgroundColor = UITheme.Accent;
            }

            // masanın dokununca canlanan eşyaları: telefon bildirimi, kalem, bozuk paralar, kahvenin dalgası (UiRozetMasaCanli.cs)
            var masa = RkMasaKur(kat, tablo, gen, yuk, kahve, kilit, toon);
            rkCanliIs = kat.schedule.Execute(() => { RkCanliKare(buhar, nabiz, kr, kilit, toon); RkMasaKare(masa); }).Every(16);
            rkCanliDurdu = false;
            return kat;
        }

        /// <summary>Canlı katmanın bir karesi (RkCanliKur'un zamanlayıcısından). kr: kahvenin yarıçapı (katmanın tasarım px'i).</summary>
        static void RkCanliKare(VisualElement[] buhar, VisualElement nabiz, float kr, RkKilitEl kilit = null, bool toon = false)
        {
            RkKilitYaz(kilit);   // telefonun saati (dakika değişince)
            RkKilitListeKare(kilit);   // u253: bildirim listesinin geçişi ve "ne zaman" yazıları
            float t = Time.unscaledTime;
            for (int i = 0; i < buhar.Length; i++)
            {
                // ince, uzun kıvrımlar: her birinin ömrü farklı (5.2 – 6.8 sn), başlangıcı altın oranla kaydırılmış.
                // Tepeden bakış: buhar kahvenin üstünden yavaşça süzülür, kıvrılır, incelir ve kaybolur; parlak leke yok.
                if (toon && i >= RkToonBuharSayi) { buhar[i].style.opacity = 0f; continue; }   // toon: az ve geniş tutam
                float sure = toon ? 7.0f + 0.6f * ((i * 37) % 4) : 5.2f + 0.4f * ((i * 37) % 5);
                float p = Mathf.Repeat(t / sure + i * 0.618f, 1f);
                float x0 = kr * 0.40f * Mathf.Sin(i * 2.4f), y0 = kr * 0.22f * Mathf.Cos(i * 2.4f);   // kahvenin yüzeyinde çıkış yeri
                float kivrim = Mathf.Sin(p * 6.5f + i * 1.7f + t * 0.45f);
                float dx = x0 * (1f - 0.4f * p) + kivrim * kr * 0.22f * p + kr * 0.18f * p;   // hafifçe sağa (kapı solda)
                float dy = y0 - kr * (0.05f + 1.20f * p);
                float gir = Mathf.Clamp01(p / 0.25f);
                float a = gir * gir * (3f - 2f * gir) * Mathf.Pow(1f - p, 1.8f) * (toon ? 0.62f : 0.20f);
                // u253: toon'da da opaklık sürekli (eski iki kademe birden belirip kaybolan "patlama" gibiydi); renk düz, kenar keskin
                var b = buhar[i];
                b.style.translate = new Translate(new Length(dx), new Length(dy));
                if (toon) b.style.scale = new Scale(new Vector3(1.05f + 0.55f * p, 0.85f + 0.35f * p, 1f));
                else b.style.scale = new Scale(new Vector3(0.7f + 0.9f * p, 0.8f + 0.5f * p, 1f));
                b.style.rotate = new Rotate(new Angle(kivrim * (toon ? 16f : 28f) * (0.3f + p), AngleUnit.Degree));
                b.style.opacity = a;
            }
            if (nabiz == null) return;   // yeni sahne: telefonda kilit ekranı, nabız yok
            // grafiğin ucu: büyüyüp solan halka
            float q = Mathf.Repeat(t / 1.9f, 1f);
            float ns = 1f + 2.2f * q;
            nabiz.style.scale = new Scale(new Vector3(ns, ns, 1f));
            nabiz.style.opacity = (1f - q) * (1f - q) * 0.9f;
        }

        // ------------------------------------------------------------------ telefonun kilit ekranı ve sahnedeki dörtgenler

        /// <summary>Kilit ekranının canlı yazıları (RkKilitKur kurar, RkKilitYaz dakika değişince günceller).</summary>
        /// <summary>u323: toon rozet panosunda başlık kutunun kapağındaki pirinç levhada (not bloğu yerine).</summary>
        static readonly bool RpKapakBaslik = true;

        /// <summary>u321: kilit ekranındaki kartların simge kutusu: kartın eninde boy ve merkez (render'daki simgeyi örter;
        /// UiRozetMasaCanli.cs'deki inen bildirim de aynısını kullanır).</summary>
        const float RkSimgeKutuEn = 0.17f, RkSimgeMerkezX = 0.108f, RkSimgeMerkezY = 0.48f;

        sealed class RkKilitEl
        {
            public Label saat, tarih; public int sonDk = -1;
            /// <summary>Ekranın iç öğesi ve yerel boyu (masa canlılığı: bildirim kartı buraya iner, telefon titrerken yazılar da sarsılır).</summary>
            public VisualElement ic; public float G, Y;
            /// <summary>u253: kilit ekranındaki bildirim listesi (en yenisi üstte, en çok kart sayısı kadar). Yeni bildirim gelince
            /// listeye girer (RkKilitEkle): kartların yazısı ve simgesi kısa bir geçişle bir aşağı kayar; "ne zaman" yazıları
            /// dakika geçtikçe güncellenir ("şimdi" → "1 dk" → ...).</summary>
            public readonly List<RkBildirimKayit> liste = new List<RkBildirimKayit>();
            public VisualElement[] kIcerik, kSimgeKutu, kSimge;
            public Label[] kUyg, kZaman, kGovde;
            public float gecisBas = -100f; public bool gecisYazildi = true; public int sonZamanDk = -1;
            /// <summary>u314: listenin ilk kartının içeriği ne kadar gizli (0 görünür, 1 gizli). Toon masada yeni bildirim ilk
            /// kartın üstüne iner (UiRozetMasaCanli.cs): o ekranda kaldıkça alttaki ilk kart (önce eski, sonra aynı yeni yazı)
            /// buzlu camın altından görünmesin; bildirim sönerken ilk kart onunla çapraz belirir.</summary>
            public float ilkGizle;
        }

        /// <summary>u253: kilit ekranındaki bir bildirim (uygulama, metin, simge, geldiği an: Time.unscaledTime).</summary>
        sealed class RkBildirimKayit
        {
            public string uyg, metin; public Icons.Kind tur; public float vakit;
        }

        /// <summary>u253: bildirim simgesinin kutu rengi (telefondaki uygulama simgeleri gibi: renkli kare, üstünde beyaz işaret).</summary>
        static Color RkSimgeRengi(Icons.Kind k)
        {
            switch (k)
            {
                case Icons.Kind.Orders: return new Color32(244, 118, 42, 255);    // turuncu (oyunun kendi uygulaması)
                case Icons.Kind.Couriers: return new Color32(66, 128, 226, 255);  // mavi
                case Icons.Kind.Finance: return new Color32(44, 168, 84, 255);    // yeşil
                case Icons.Kind.Coins: return new Color32(32, 160, 150, 255);     // camgöbeği
                case Icons.Kind.Heart: return new Color32(232, 84, 118, 255);     // pembe
                case Icons.Kind.Star: return new Color32(238, 176, 38, 255);      // sarı
                default: return new Color32(140, 96, 214, 255);                  // mor
            }
        }

        /// <summary>u253: bildirim simgesini kutusuyla boyar (kutu rengi + beyaz tek renk işaret).</summary>
        static void RkSimgeBoya(VisualElement kutu, VisualElement simge, Icons.Kind k)
        {
            if (kutu != null) kutu.style.backgroundColor = RkSimgeRengi(k);
            if (simge == null) return;
            simge.style.backgroundImage = new StyleBackground(Icons.Get(k));
            simge.style.unityBackgroundImageTintColor = Color.white;
        }

        /// <summary>u253: kilit ekranının listesine yeni bildirim ekler (en üste; taşan en eski düşer) ve kartların geçişini başlatır.</summary>
        static void RkKilitEkle(RkKilitEl k, string uyg, string metin, Icons.Kind tur)
        {
            if (k == null || k.kUyg == null || k.kUyg.Length == 0) return;
            k.liste.Insert(0, new RkBildirimKayit { uyg = uyg, metin = metin, tur = tur, vakit = Time.unscaledTime });
            while (k.liste.Count > k.kUyg.Length) k.liste.RemoveAt(k.liste.Count - 1);
            k.gecisBas = Time.unscaledTime;
            k.gecisYazildi = false;
        }

        /// <summary>u253: listedeki "ne zaman" yazısı (bir dakikadan az: "şimdi").</summary>
        static string RkZamanMetni(float vakit)
        {
            int dk = Mathf.FloorToInt((Time.unscaledTime - vakit) / 60f);
            if (dk < 1) return Dil.L("şimdi");
            return Dil.F("{0} dk", dk);
        }

        /// <summary>u253: kartlara listeyi yazar (yazı, zaman, simge).</summary>
        static void RkKilitListeYaz(RkKilitEl k)
        {
            if (k.kUyg == null) return;
            for (int i = 0; i < k.kUyg.Length; i++)
            {
                if (k.kUyg[i] == null) continue;
                bool var_ = i < k.liste.Count;
                if (k.kIcerik[i] != null) k.kIcerik[i].style.visibility = var_ ? Visibility.Visible : Visibility.Hidden;
                if (!var_) continue;
                var b = k.liste[i];
                U.Metin(k.kUyg[i], b.uyg);
                U.Metin(k.kZaman[i], RkZamanMetni(b.vakit));
                U.Metin(k.kGovde[i], b.metin);
                RkSimgeBoya(k.kSimgeKutu[i], k.kSimge[i], b.tur);
            }
        }

        /// <summary>u253: kartların geçişi (her kare): 0,16 sn'de eski yazılar söner, sonra yenileri 0,3 sn'de hafifçe yukarıdan
        /// inerek belirir; geçiş yokken dakikada bir "ne zaman" yazılarını yeniler.</summary>
        static void RkKilitListeKare(RkKilitEl k)
        {
            if (k == null || k.kUyg == null) return;
            float t = Time.unscaledTime - k.gecisBas;
            const float sonme = 0.16f, gelme = 0.30f;
            if (t >= 0f && t < sonme + gelme + 0.05f)
            {
                float op, dy = 0f;
                if (t < sonme) op = 1f - t / sonme;
                else
                {
                    if (!k.gecisYazildi) { RkKilitListeYaz(k); k.gecisYazildi = true; }
                    float u = Mathf.Clamp01((t - sonme) / gelme);
                    float e = 1f - (1f - u) * (1f - u) * (1f - u);
                    op = e;
                    dy = -k.Y * 0.012f * (1f - e);
                }
                for (int i = 0; i < k.kIcerik.Length; i++)
                {
                    var c = k.kIcerik[i];
                    if (c == null) continue;
                    c.style.opacity = i == 0 ? op * (1f - k.ilkGizle) : op;
                    c.style.translate = new Translate(0f, dy);
                }
                return;
            }
            if (!k.gecisYazildi) { RkKilitListeYaz(k); k.gecisYazildi = true; }
            int dkSay = Mathf.FloorToInt(Time.unscaledTime / 60f);
            if (dkSay != k.sonZamanDk)
            {
                k.sonZamanDk = dkSay;
                for (int i = 0; i < k.kZaman.Length && i < k.liste.Count; i++)
                    if (k.kZaman[i] != null) U.Metin(k.kZaman[i], RkZamanMetni(k.liste[i].vakit));
            }
            for (int i = 0; i < k.kIcerik.Length; i++)
            {
                float hedef = i == 0 ? 1f - k.ilkGizle : 1f;
                if (k.kIcerik[i] != null && Mathf.Abs(k.kIcerik[i].style.opacity.value - hedef) > 0.001f)
                {
                    k.kIcerik[i].style.opacity = hedef;
                    k.kIcerik[i].style.translate = new Translate(0f, 0f);
                }
            }
        }

        /// <summary>Kilit ekranının yerel genişliği (px). İçerik bu boyda dizilir; dörtgene oturtulurken ölçeklenir (yazılar ~0,5 kat).</summary>
        const float RkKilitGen = 300f;

        /// <summary>yazilar.json > ekranlar'daki dörtgen (yoksa null: eski sahne).</summary>
        static RkEkran RkEkranBul(RkYazilar tablo, string kod)
        {
            if (tablo == null || tablo.ekranlar == null) return null;
            foreach (var e in tablo.ekranlar)
                if (e != null && e.kod == kod) return e;
            return null;
        }

        /// <summary>
        /// Sahnedeki bir dörtgene (yazilar.json > ekranlar) oturan boş öğe kurar ve iç öğesini döndürür. İç öğe yerel
        /// yerelG x yerelY px boyundadır (yerelY dörtgenin en-boy oranından); kat sahnenin tasarım boyunda (gen x yuk).
        /// Yerleştirme kurulum sahnesindeki armalar ve ana menü garajındaki saat gibi: dış > orta > iç üçlüsü (KsEgikYerles:
        /// döndür · ölçekle · döndür), dörtgenin üst kenarı yerel x'e, sol kenarı yerel y'ye gider (eğik / perspektifli de olur).
        /// </summary>
        static VisualElement RkEkranKur(VisualElement kat, RkEkran e, float gen, float yuk, float yerelG, out float yerelY, string icSinif = null)
        {
            yerelY = 0f;
            if (kat == null || e == null) return null;
            float ux = (e.x1 - e.x0) * gen, uy = (e.y1 - e.y0) * yuk, vx = (e.x3 - e.x0) * gen, vy = (e.y3 - e.y0) * yuk;
            float ub = Mathf.Sqrt(ux * ux + uy * uy), vb = Mathf.Sqrt(vx * vx + vy * vy);
            if (ub < 0.5f || vb < 0.5f) return null;
            yerelY = yerelG * vb / ub;
            var dis = U.Gecirgen(kat, "rk-ekran");
            var orta = U.Gecirgen(dis, "rk-ekran-orta");
            var ic = U.Gecirgen(orta, "rk-ekran-ic", icSinif);
            float mx = (e.x0 + e.x1 + e.x2 + e.x3) * 0.25f * gen, my = (e.y0 + e.y1 + e.y2 + e.y3) * 0.25f * yuk;
            KsEgikYerles(dis, orta, ic, mx, my, yerelG, yerelY, ux, uy, vx, vy);
            return ic;
        }

        /// <summary>Bir parçanın (saat, tarih, bildirim kartı) dörtgenini ekranın yerel px'ine çevirir (sol üst ve sağ alt
        /// köşesinden; ekranın üst / sol kenarlarına göre). Parça yoksa ya da ekran bozuksa false.</summary>
        static bool RkEkranIci(RkEkran ekran, RkEkran parca, float gen, float yuk, float yerelG, float yerelY, out Rect r)
        {
            r = default;
            if (ekran == null || parca == null) return false;
            float ux = (ekran.x1 - ekran.x0) * gen, uy = (ekran.y1 - ekran.y0) * yuk, vx = (ekran.x3 - ekran.x0) * gen, vy = (ekran.y3 - ekran.y0) * yuk;
            float det = ux * vy - uy * vx;
            if (Mathf.Abs(det) < 1e-4f) return false;
            float ax = (parca.x0 - ekran.x0) * gen, ay = (parca.y0 - ekran.y0) * yuk, bx = (parca.x2 - ekran.x0) * gen, by = (parca.y2 - ekran.y0) * yuk;
            float a0 = (ax * vy - ay * vx) / det, b0 = (ux * ay - uy * ax) / det, a1 = (bx * vy - by * vx) / det, b1 = (ux * by - uy * bx) / det;
            r = Rect.MinMaxRect(Mathf.Min(a0, a1) * yerelG, Mathf.Min(b0, b1) * yerelY, Mathf.Max(a0, a1) * yerelG, Mathf.Max(b0, b1) * yerelY);
            return r.width > 1f && r.height > 1f;
        }

        static void RkKutuyaKoy(VisualElement e, Rect r)
        {
            e.style.position = Position.Absolute;
            e.style.left = r.xMin;
            e.style.top = r.yMin;
            e.style.width = r.width;
            e.style.height = r.height;
        }

        /// <summary>
        /// Telefonun kilit ekranı. Render'da ekran yazısız: sade degrade duvar kâğıdı, boş bildirim kartları ve simgeleri
        /// (Tools/Blender/rozet_kutusu.py > ms_telefon > kilit_ekrani). Burada üstüne: şirketin renginde iki yumuşak ışıma
        /// (duvar kâğıdı oyuncunun şirketinin havasında), büyük GERÇEK saat ve tarih (bilgisayarın saati; biçim oyunun diline
        /// göre: Dil.Kultur), üç bildirim (rozet panosunun teması: yeni rozet, ödenen fatura, tecrübe puanı; metinler oyunun
        /// diliyle) ve en üstte çapraz, çok hafif cam yansıması. Ekran ve parçaların yeri yazilar.json > ekranlar'dan; ekran
        /// dört köşesinden perspektifli oturtulur (RkEkranKur), parçalar ekranın içinde dizilir (RkEkranIci). Saat RkCanliKare'den
        /// (RkKilitYaz) dakika değişince yenilenir.
        /// </summary>
        RkKilitEl RkKilitKur(VisualElement kat, RkYazilar tablo, RkEkran telefon, float gen, float yuk)
        {
            var ic = RkEkranKur(kat, telefon, gen, yuk, RkKilitGen, out float yerelY, "rk-kilit");
            if (ic == null) return null;
            float G = RkKilitGen, Y = yerelY;
            float kose = G * 0.123f;   // ekranın köşe yarıçapı (rozet_kutusu.py: 0.125 / 1.015)
            ic.style.borderTopLeftRadius = kose;
            ic.style.borderTopRightRadius = kose;
            ic.style.borderBottomLeftRadius = kose;
            ic.style.borderBottomRightRadius = kose;

            // duvar kâğıdı: şirket renginde iki yumuşak ışıma (altta büyük, sağ üstte küçük)
            var leke = new StyleBackground(rkToonKurulu ? RkToonDaire() : RkYumusak());   // toon: yumuşak ışıma yerine düz daireler
            Color renk = RkSirket().ana;
            foreach (var (x, y, w, h, a) in new[] { (-0.45f, 0.42f, 1.9f, 0.85f, 0.62f), (0.25f, -0.22f, 1.1f, 0.6f, 0.38f) })
            {
                var isima = U.Gecirgen(ic, "rk-kilit-renk");
                RkKutuyaKoy(isima, new Rect(x * G, y * Y, w * G, h * Y));
                isima.style.backgroundImage = leke;
                isima.style.unityBackgroundImageTintColor = U.A(renk, a);
            }

            var k = new RkKilitEl { ic = ic, G = G, Y = Y };
            if (RkEkranIci(telefon, RkEkranBul(tablo, "tel_tarih"), gen, yuk, G, Y, out var rt))   // dil:yok
            {
                k.tarih = U.Yazi(ic, "", "rk-kilit-tarih");
                RkKutuyaKoy(k.tarih, rt);
                k.tarih.style.fontSize = rt.height * 0.62f;
            }
            if (RkEkranIci(telefon, RkEkranBul(tablo, "tel_saat"), gen, yuk, G, Y, out var rs))   // dil:yok
            {
                k.saat = U.Kalin(ic, "", "rk-kilit-saat");
                RkKutuyaKoy(k.saat, rs);
                k.saat.style.fontSize = rs.height * 0.90f;
            }
            // u298: durum satırı (wifi çubukları ara sıra değişir, pil şarjda: yeşil ve yıldırımlı; UiRozetKilitDurum.cs)
            if (RkEkranIci(telefon, RkEkranBul(tablo, "tel_durum"), gen, yuk, G, Y, out var rdu))   // dil:yok
                RkKilitDurumKur(ic, rdu);

            // bildirimler: uygulama adı · ne zaman, altında metin. u253: liste canlı (yeni bildirim gelince en üste girer, ötekiler
            // bir aşağı kayar; RkKilitEkle). Kartın solundaki simge de koddan (renkli kare + beyaz işaret): render'daki simgeyi örter,
            // kayan bildirimle birlikte değişir.
            long puan = Tecrube.Veri.puan;
            const string marka = "Order Please";   // dil:yok (marka adı çevrilmez)
            var bildirimler = new[]
            {
                (marka, Dil.L("Yeni rozet açılabilir"), Icons.Kind.Orders, 0f),
                (Dil.L("Faturalar"), Dil.L("Fatura ödendi"), Icons.Kind.Finance, 5f),
                (Dil.L("Tecrübe"), puan > 0 ? Dil.F("{0} harcanabilir puanın var", puan) : Dil.L("Tecrübe puanı kazandın"), Icons.Kind.Star, 12f),
            };
            int n = bildirimler.Length;
            k.kIcerik = new VisualElement[n]; k.kSimgeKutu = new VisualElement[n]; k.kSimge = new VisualElement[n];
            k.kUyg = new Label[n]; k.kZaman = new Label[n]; k.kGovde = new Label[n];
            float simdi = Time.unscaledTime;
            for (int i = 0; i < n; i++)
            {
                if (!RkEkranIci(telefon, RkEkranBul(tablo, "tel_kart" + i), gen, yuk, G, Y, out var rk)) continue;   // dil:yok
                var kart = U.Gecirgen(ic, "rk-kilit-kart");
                RkKutuyaKoy(kart, rk);
                kart.style.paddingLeft = rk.width * 0.215f;   // simgenin sağı (rozet_kutusu.py: 0.035 + 0.13 + 0.03 / kart eni 0.915)
                kart.style.paddingRight = rk.width * 0.045f;
                // simge: render'dakinin yerinde, biraz büyük (altındakini tam örtsün)
                // u321: render'daki simge kartın tam ortasında değil (ölçüldü: merkez enin 0,108'i, boyun 0,48'i; ~0,147 en): kutu onun
                // merkezine ve %15 büyük oturur, render'daki simge kenarından hiç seçilmez (eskiden 0,143 en, boyun ortası: üst sol
                // köşesi taşıyordu)
                float sb = rk.width * RkSimgeKutuEn;
                var kutu = U.Gecirgen(kart, "rk-kilit-simge-kutu");
                kutu.style.position = Position.Absolute;
                kutu.style.left = rk.width * RkSimgeMerkezX - sb * 0.5f;
                kutu.style.top = rk.height * RkSimgeMerkezY - sb * 0.5f;
                kutu.style.width = sb;
                kutu.style.height = sb;
                kutu.style.borderTopLeftRadius = sb * 0.26f; kutu.style.borderTopRightRadius = sb * 0.26f;
                kutu.style.borderBottomLeftRadius = sb * 0.26f; kutu.style.borderBottomRightRadius = sb * 0.26f;
                kutu.style.alignItems = Align.Center;
                kutu.style.justifyContent = Justify.Center;
                var simge = U.Gecirgen(kutu, "rk-kilit-simge");
                simge.style.width = sb * 0.66f;
                simge.style.height = sb * 0.66f;
#if UNITY_2022_2_OR_NEWER
                simge.style.backgroundSize = new BackgroundSize(BackgroundSizeType.Contain);
#endif
                var icerik = U.Gecirgen(kart, "rk-kilit-icerik");
                var ust = U.Gecirgen(icerik, "rk-kilit-ust");
                k.kUyg[i] = U.Kalin(ust, "", "rk-kilit-uyg");
                k.kZaman[i] = U.Yazi(ust, "", "rk-kilit-zaman");
                k.kGovde[i] = U.Yazi(icerik, "", "rk-kilit-govde");
                k.kIcerik[i] = icerik; k.kSimgeKutu[i] = kutu; k.kSimge[i] = simge;
                k.liste.Add(new RkBildirimKayit { uyg = bildirimler[i].Item1, metin = bildirimler[i].Item2, tur = bildirimler[i].Item3,
                                                  vakit = simdi - bildirimler[i].Item4 * 60f });
            }
            // kartlardan biri bulunamadıysa (eski yazilar.json) listede boşluk kalmasın: yalnız kurulan kartlar kadar
            int kurulan = 0;
            for (int i = 0; i < n; i++) if (k.kUyg[i] != null) kurulan++;
            if (kurulan < n)
            {
                k.kIcerik = Array.FindAll(k.kIcerik, e => e != null); k.kSimgeKutu = Array.FindAll(k.kSimgeKutu, e => e != null);
                k.kSimge = Array.FindAll(k.kSimge, e => e != null); k.kUyg = Array.FindAll(k.kUyg, e => e != null);
                k.kZaman = Array.FindAll(k.kZaman, e => e != null); k.kGovde = Array.FindAll(k.kGovde, e => e != null);
                while (k.liste.Count > kurulan) k.liste.RemoveAt(k.liste.Count - 1);
            }
            RkKilitListeYaz(k);

            // cam yansıması: en üstte, çok hafif çapraz parlaklık (yazılar camın altında kalır)
            U.Gecirgen(ic, "rk-kilit-cam").style.backgroundImage = new StyleBackground(RkCamYansima());
            RkKilitYaz(k);
            return k;
        }

        /// <summary>Kilit ekranının saatini ve tarihini yazar (her kare çağrılabilir: dakika değişmediyse dokunmaz).</summary>
        static void RkKilitYaz(RkKilitEl k)
        {
            if (k == null) return;
            var t = DateTime.Now;
            if (t.Minute == k.sonDk) return;
            k.sonDk = t.Minute;
            if (k.saat != null) k.saat.text = RkSaatMetni(t);
            if (k.tarih != null) U.Metin(k.tarih, RkTarihMetni(t));
        }

        /// <summary>Saat, etkin dilin kısa saat biçimiyle ama ÖÖ / ÖS eki olmadan (kilit ekranındaki büyük saat: "21:47", "9:47").</summary>
        static string RkSaatMetni(DateTime t)
        {
            var kultur = Dil.Kultur;
            string kalip = (kultur.DateTimeFormat.ShortTimePattern ?? "").Replace("tt", "").Trim();   // dil:yok
            if (kalip.Length < 3) kalip = "HH:mm";   // dil:yok
            try { return t.ToString(kalip, kultur); }
            catch (FormatException) { return t.ToString("HH:mm", System.Globalization.CultureInfo.InvariantCulture); }   // dil:yok
        }

        /// <summary>Tarih, etkin dille: haftanın günü ve gün / ay ("Cumartesi, 12 Aralık"; "Saturday, December 12"; "12月12日 土曜日").</summary>
        static string RkTarihMetni(DateTime t)
        {
            var kultur = Dil.Kultur;
            string gun = t.ToString("dddd", kultur), ay = t.ToString("M", kultur);   // dil:yok
            bool dogu = Dil.Aktif == Dil.Tur.Nihongo || Dil.Aktif == Dil.Tur.Zhongwen || Dil.Aktif == Dil.Tur.Hangugeo;
            if (dogu) return ay + " " + gun;
            if (gun.Length > 0) gun = char.ToUpper(gun[0], kultur) + gun.Substring(1);
            return gun + ", " + ay;
        }

        static Texture2D rkCamYansima;

        /// <summary>Telefon camındaki çapraz yansıma (koddan, bir kez): sol üstten sağ alta inen geniş, çok hafif bir beyaz
        /// şerit ve yanında ince bir çizgi; kenarları yumuşak. En güçlü yerinde bile %9 opak: ekran sütlü görünmez.</summary>
        static Texture2D RkCamYansima()
        {
            if (rkCamYansima != null) return rkCamYansima;
            const int w = 64, h = 128;
            var doku = new Texture2D(w, h, TextureFormat.RGBA32, false)
            {
                name = "RozetKutusuCamYansima", wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear, hideFlags = HideFlags.DontSave
            };
            var px = new Color32[w * h];
            for (int y = 0; y < h; y++)
                for (int x = 0; x < w; x++)
                {
                    float u = (x + 0.5f) / w, v = (y + 0.5f) / h;        // v: 0 alt, 1 üst
                    float c = u + (1f - v) * 0.9f;                         // çapraz eksen (0 sol üst, 1.9 sağ alt)
                    float genis = Mathf.Clamp01(1f - Mathf.Abs(c - 0.55f) / 0.34f), ince = Mathf.Clamp01(1f - Mathf.Abs(c - 1.12f) / 0.06f);
                    genis = genis * genis * (3f - 2f * genis);
                    ince = ince * ince * (3f - 2f * ince);
                    float a = Mathf.Max(genis * 0.09f, ince * 0.06f) * Mathf.Lerp(0.35f, 1f, v);   // aşağı doğru söner
                    px[y * w + x] = new Color32(255, 255, 255, (byte)(a * 255f));
                }
            doku.SetPixels32(px);
            doku.Apply(false, true);
            return rkCamYansima = doku;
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
            if (RkToonSahne)
            {
                // toon sahne: yazıların, ekranların ve katmanların yeri de onunla birlikte yazılan dosyadan (yoksa orijinali)
                if (!rkToonYaziArandi)
                {
                    rkToonYaziArandi = true;
                    var tt = Resources.Load<TextAsset>(RkToonKlasor + "yazilar");   // dil:yok
                    if (tt != null)
                    {
                        try
                        {
                            var t = JsonUtility.FromJson<RkYazilar>(tt.text);
                            if (t != null && t.yazilar != null && t.genislik > 0 && t.yukseklik > 0) rkToonYaziTablo = t;
                        }
                        catch (Exception ex) { Debug.LogWarning("Rozet kutusu: toon yazilar.json okunamadı, orijinali kullanılıyor: " + ex.Message); }
                    }
                }
                if (rkToonYaziTablo != null) return rkToonYaziTablo;
            }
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
            // yaka kartı şirketin renklerinde: boyanan katmanlar ve arma yazıların ALTINDA (bandın üstüne şirketin adı yazılır)
            bool kartRenkli = RkKimlikKur(kat, tablo, out Color kartIsik);
            var sirket = RkSirket();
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
                if (kartRenkli && y.kod == "kimlik_sirket") renk = RkBantYazisi(sirket.ana, sirket.ikincil) * kartIsik;   // dil:yok
                else if (kartRenkli && y.kod == "kimlik_kurye") renk = RkKagitYazisi(sirket.ana);   // dil:yok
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

        // ------------------------------------------------------------------ yaka kartı: şirketin renkleri, arması, adı

        /// <summary>
        /// Rozet panosunda gösterilen şirket (yaka kartı, telefonun duvar kâğıdı, faturadaki alıcı). Kurulum ekranından açıldıysa
        /// formun o anki seçimi (renkler, arma, ad: KsArmaVerisi; ad boşsa varsayılan ad). Yoksa panosu açılan yuvanın
        /// (Tecrube.Yuva) kaydındaki şirket. Kayıt yoksa (şirket yok) oyunun varsayılanı: turuncu / krem, "Order Please", baş harf
        /// (ana menü garajıyla aynı: AmgVarsayilanAna / AmgVarsayilanIkinci / AmgVarsayilanAd).
        /// </summary>
        ArmaVeri RkSirket()
        {
            ArmaVeri v;
            if (anaEkran == AnaEkran.Kurulum)
            {
                v = KsArmaVerisi();
                if (string.IsNullOrEmpty(v.ad)) v.ad = Dil.L("Swift Courier");
            }
            else
            {
                int y = Tecrube.Yuva;
                var kayitli = PerdeSirketi(y >= 0 && y < slotSaves.Length ? slotSaves[y] : null);
                v = kayitli ?? new ArmaVeri
                {
                    simge = -1, desen = 0, ana = AmgVarsayilanAna, ikincil = AmgVarsayilanIkinci, simgeRenk = AmgVarsayilanIkinci, ad = AmgVarsayilanAd,
                };
            }
            v.ana.a = 1f; v.ikincil.a = 1f; v.simgeRenk.a = 1f;
            return v;
        }

        static float RkParlaklik(Color c) => 0.299f * c.r + 0.587f * c.g + 0.114f * c.b;

        /// <summary>Marka bandının (ana renk) üstündeki şirket adı: ikinci renk; ana renkle arası açılmıyorsa (iki renk yakın tonda)
        /// banda göre beyaz ya da koyu. Tabeladaki gibi biraz kısılır (sahneye otursun).</summary>
        static Color RkBantYazisi(Color ana, Color ikinci)
        {
            float pa = RkParlaklik(ana) * 0.8f, pi = RkParlaklik(ikinci);
            Color c = Mathf.Abs(pa - pi) >= 0.28f ? ikinci : (pa > 0.5f ? new Color(0.09f, 0.10f, 0.12f) : Color.white);
            return U.A(Color.Lerp(c, Color.black, 0.06f), 1f);
        }

        /// <summary>Beyaz kartın üstündeki unvan: şirketin ana rengi; çok açık renk beyazda okunmaz, koyulaştırılır.</summary>
        static Color RkKagitYazisi(Color ana)
        {
            float p = RkParlaklik(ana);
            return U.A(p > 0.45f ? Color.Lerp(ana, Color.black, Mathf.Clamp01((p - 0.45f) / 0.55f) * 0.6f + 0.25f) : ana, 1f);   // sarı gibi açık renkler beyaz kartta okunmuyordu
        }

        /// <summary>
        /// Yaka kartını şirketin renklerine boyar (yeni sahne: yazilar.json > katmanlar). Render'da kartın renkli yerleri nötr gri
        /// (marka bandı, kuryenin montu, ayrıntı çizgisi, kılıfın kenar şeridi: ana renk; bandın altındaki çizgi ve vesikalığın
        /// fonu: ikinci renk); Blender betiği o pikselleri sahne.png'den kesip saydam katmanlara yazar (kimlik_ana.png,
        /// kimlik_ikincil.png). Burada katman sahnenin üstüne aynı yere konur ve şirketin rengiyle ÇARPILIR
        /// (-unity-background-image-tint-color): ışık, gölge ve kılıfın yansıması render'dan, renk oyuncudan (kurulum sahnesi ve
        /// ana menü garajındaki katmanlarla aynı yöntem; KsTon). Bandın solundaki beyaz kareye şirketin arması oturur (UiArma;
        /// dört köşesinden perspektifli: ekranlar > kimlik_arma; renkleri oradaki ışıkla çarpılır, çevresinde ikinci renkte ince
        /// çerçeve). kat: yazı katmanı (sahnenin tasarım boyunda); katmanlar yazılardan önce eklenir, altlarında kalır.
        /// Dönüş: kart boyandı mı (false: eski sahne ya da katman resimleri yok; kart render'daki haliyle kalır). isik: armanın
        /// yerindeki ışık (bandın üstündeki şirket adı da bununla çarpılır).
        /// </summary>
        bool RkKimlikKur(VisualElement kat, RkYazilar tablo, out Color isik)
        {
            isik = Color.white;
            if (kat == null || tablo == null || tablo.katmanlar == null || tablo.katmanlar.Length == 0) return false;
            var sirket = RkSirket();
            float gen = tablo.genislik, yuk = tablo.yukseklik;
            bool boyandi = false;
            foreach (var k in tablo.katmanlar)
            {
                if (k == null || k.x1 <= k.x0 || k.y1 <= k.y0) continue;
                var doku = RkKlasorDoku(RkToonSahne ? RkToonKlasor : RkKlasor, k.kod);   // sahneyle aynı klasörden (sahneden kesilmiş pikseller)
                if (doku == null) continue;
                var el = U.Gecirgen(kat, "rk-katman");
                el.style.left = k.x0 * gen;
                el.style.top = k.y0 * yuk;
                el.style.width = (k.x1 - k.x0) * gen;
                el.style.height = (k.y1 - k.y0) * yuk;
                el.style.backgroundImage = new StyleBackground(doku);
                el.style.unityBackgroundImageTintColor = KsTon(k.renk == 1 ? sirket.ikincil : sirket.ana);
                boyandi = true;
            }
            if (!boyandi) return false;

            var yer = RkEkranBul(tablo, "kimlik_arma");   // dil:yok
            if (yer != null && yer.r + yer.g + yer.b > 0.05f)
                isik = new Color(Mathf.Clamp01(yer.r), Mathf.Clamp01(yer.g), Mathf.Clamp01(yer.b), 1f);
            const float L = 64f;   // armanın yerel boyu (px): harf ve simge bu boyda dizilir, dörtgene oturtulurken ölçeklenir
            var ic = RkEkranKur(kat, yer, gen, yuk, L, out _);
            if (ic != null)
            {
                var arma = UiArma.Kur(ic, "rk-kimlik-arma");
                arma.pickingMode = PickingMode.Ignore;
                var t = sirket;
                t.ana = U.A(sirket.ana * isik, 1f);
                t.ikincil = U.A(sirket.ikincil * isik, 1f);
                t.simgeRenk = U.A(sirket.simgeRenk * isik, 1f);
                // seçilmiş zemin / desen rengi de kartın ışığıyla (otomatikse ışıklı ana / ikincil renkten gelir)
                if (sirket.ZeminSecili) t.zeminRenk = U.A(sirket.zeminRenk * isik, 1f);
                if (sirket.DesenSecili) t.desenRenk = U.A(sirket.desenRenk * isik, 1f);
                UiArma.Boya(arma, t);
                Color cerceve = t.ikincil;
                arma.style.borderLeftColor = cerceve;
                arma.style.borderRightColor = cerceve;
                arma.style.borderTopColor = cerceve;
                arma.style.borderBottomColor = cerceve;
            }
            return true;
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
                case "sirket":
                case "kimlik_sirket":   // yaka kartının bandındaki ad
                    return RkSirket().ad.Trim();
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
                case "kimlik_birim": return Dil.L("Teslimat");
                case "kimlik_gecerlilik": return Dil.L("Geçerlilik") + " 12/28";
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
            if (RkToon)
            {
                var toon = RkKlasorDoku(RkToonKlasor, "sahne");   // dil:yok
                if (toon != null) return toon;
            }
            return RkKlasorDoku(RkKlasor, "sahne");   // dil:yok
        }

        /// <summary>Verilen Resources klasöründeki resim (önbellekli; yoksa null, sessizce).</summary>
        static Texture2D RkKlasorDoku(string klasor, string ad)
        {
            string anahtar = klasor + ad;
            if (rkDokular.TryGetValue(anahtar, out var t)) return t;
            t = Resources.Load<Texture2D>(anahtar);
            rkDokular[anahtar] = t;
            return t;
        }

        // ------------------------------------------------------------------ toon denemesi

        /// <summary>Toon görünüm seçili (tek anahtar: AnaMenuGaraj.ToonEtkin; Kurye Tycoon > Deneme: Fırça efekti > Garaj: toon render).</summary>
        static bool RkToon => AnaMenuGaraj.ToonEtkin;

        /// <summary>Sahne takımı (sahne.png, yazilar.json, kimlik katmanları) toon klasöründen mi: toon seçili VE toon sahne.png var.
        /// Takım bölünmez: katmanlar sahneden kesildiği, yazıların yeri sahneyle birlikte yazıldığı için hep aynı klasörden gelir.</summary>
        static bool RkToonSahne => RkToon && RkKlasorDoku(RkToonKlasor, "sahne") != null;   // dil:yok

        /// <summary>Resources/UI/Arayuz/RozetToon.uss (yoksa null: toon render'lar yine gösterilir, arayüz orijinal görünümde kalır).</summary>
        static StyleSheet RkToonStil()
        {
            if (rkToonStilArandi) return rkToonStil;
            rkToonStilArandi = true;
            rkToonStil = Resources.Load<StyleSheet>("UI/Arayuz/RozetToon");
            if (rkToonStil == null) Debug.LogWarning("Rozet kutusu: toon stili bulunamadı (Resources/UI/Arayuz/RozetToon.uss); arayüz orijinal görünümde.");
            return rkToonStil;
        }

        /// <summary>
        /// Toon görünümde yazılar el yazısı (Comic Relief; ana menüdeki AmToonYaziUygula ile aynı kural): kalın yazılar (Inter SemiBold
        /// satır içi) Comic Relief Bold'a, diğerleri Regular'a. Dilde bu harfler yoksa (Japonca, Çince, Korece, Arapça) dokunulmaz.
        /// Masadaki basılı kâğıtların yazıları (fatura, fiş, yaka kartı: "rk-yz") Inter kalır: baskı yazısı, yerleri ve enleri
        /// Blender'dan milimetrik gelir. kokuAyarla: kökün kendi yazı tipi de ayarlanır (toon değilse temizlenir).
        /// </summary>
        void RkToonYaziUygula(VisualElement kok, bool kokuAyarla)
        {
            if (kok == null) return;
            var normal = rkToonKurulu && panoPerde != null && panoPerde.ClassListContains("rk-toon") ? AnaMenuGorselleri.ToonYazi : null;
            if (normal == null)
            {
                if (kokuAyarla) kok.style.unityFontDefinition = StyleKeyword.Null;
                return;
            }
            var kalin = AnaMenuGorselleri.ToonYaziKalin;
            var interKalin = UITheme.UIFontBold;
            var inter = UITheme.UIFont;
            if (kokuAyarla) kok.style.unityFontDefinition = new StyleFontDefinition(FontDefinition.FromFont(normal));
            kok.Query<TextElement>().ForEach(t =>
            {
                var f = t.style.unityFontDefinition.value.font;
                if (t.ClassListContains("rk-yz"))
                {
                    // basılı yazı: kökten el yazısını miras almasın
                    if (f == null && inter != null) t.style.unityFontDefinition = new StyleFontDefinition(FontDefinition.FromFont(inter));
                    return;
                }
                if (f == null || f == normal || f == kalin) return;   // miras alıyor ya da zaten el yazısı
                t.style.unityFontDefinition = new StyleFontDefinition(FontDefinition.FromFont(interKalin != null && f == interKalin ? kalin : normal));
            });
        }

        static Texture2D RkBeyazDoku(string ad, int w, int h, Func<float, float, float> alfa)
        {
            var t = new Texture2D(w, h, TextureFormat.RGBA32, false)
            {
                name = ad, wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear, hideFlags = HideFlags.DontSave
            };
            var px = new Color32[w * h];
            for (int y = 0; y < h; y++)
                for (int x = 0; x < w; x++)
                    px[y * w + x] = new Color32(255, 255, 255, (byte)(Mathf.Clamp01(alfa((x + 0.5f) / w, (y + 0.5f) / h)) * 255f));
            t.SetPixels32(px);
            t.Apply(false, true);
            return t;
        }

        /// <summary>Toon: sert kenarlı düz beyaz daire (koddan, bir kez; rengi tint ile): puanı yeten rozetin arkasındaki leke ve
        /// kilit ekranının duvar kâğıdı (yumuşak ışımaların yerine).</summary>
        static Texture2D RkToonDaire()
        {
            if (rkToonDaire != null) return rkToonDaire;
            const int n = 128;
            return rkToonDaire = RkBeyazDoku("RozetKutusuToonDaire", n, n, (u, v) =>
            {
                float dx = u * 2f - 1f, dy = v * 2f - 1f;
                return (0.97f - Mathf.Sqrt(dx * dx + dy * dy)) * n * 0.25f;   // ~2 px kenar yumuşatma
            });
        }

        /// <summary>Toon: odaktaki nesnenin arkasında dönen, sert kenarlı ışın demeti (koddan, bir kez): on iki dilim, biri dolu
        /// biri yarı saydam; dışı daire. Rengi USS'ten (tint).</summary>
        static Texture2D RkToonIsin()
        {
            if (rkToonIsin != null) return rkToonIsin;
            const int n = 256;
            return rkToonIsin = RkBeyazDoku("RozetKutusuToonIsin", n, n, (u, v) =>
            {
                float dx = u * 2f - 1f, dy = v * 2f - 1f;
                float r = Mathf.Sqrt(dx * dx + dy * dy);
                float dis = Mathf.Clamp01((0.97f - r) * n * 0.25f);
                float aci = Mathf.Atan2(dy, dx) / (2f * Mathf.PI) * 12f;          // 12 çift dilim
                float dilim = Mathf.Abs(Mathf.Repeat(aci, 1f) - 0.5f) * 2f;        // 0 dilimin ortası, 1 sınırı
                float kenar = Mathf.Clamp01((0.5f - dilim) * r * n * 0.13f + 0.5f); // sınırda ~2 px yumuşatma (yarıçapla orantılı)
                float ic = Mathf.Clamp01((0.30f - r) * n * 0.25f);                 // ortada dolu daire
                return dis * Mathf.Max(ic, Mathf.Lerp(0.42f, 1f, kenar));
            });
        }

        /// <summary>Toon: buhar kıvrımı (u253). Sahnenin cel-shade diliyle: geniş, ucu yuvarlak bir S şerit; gövdesi yarı saydam düz
        /// renk, kenarı ~1 px yumuşatılmış keskin çizgi, sol kenarına yakın ince, daha dolu bir ışık çizgisi (sahnedeki eşyaların
        /// ışık kenarı gibi). Eski toon kıvrımı (ince, sert, iki kademeli opaklık) sahneye uymuyordu.</summary>
        static Texture2D RkToonTutam()
        {
            if (rkToonTutam != null) return rkToonTutam;
            const int w = 64, h = 160;
            return rkToonTutam = RkBeyazDoku("RozetKutusuToonBuhar2", w, h, (u, v) =>
            {
                float merkez = 0.5f + 0.17f * Mathf.Sin(v * 5.2f + 0.4f);
                float uc = Mathf.Clamp01(Mathf.Sin(Mathf.PI * Mathf.Clamp01(v * 1.04f - 0.02f)));   // iki uçta yuvarlak kapanır
                float en = Mathf.Lerp(0.30f, 0.15f, v) * Mathf.Sqrt(uc);
                float d = Mathf.Abs(u - merkez);
                float govde = Mathf.Clamp01((en - d) * w * 0.8f + 0.5f);                          // keskin, ~1 px yumuşak kenar
                float isikMerkez = merkez - en * 0.45f;                                            // sol kenara yakın ışık çizgisi
                float isik = Mathf.Clamp01((en * 0.22f - Mathf.Abs(u - isikMerkez)) * w * 0.8f + 0.5f) * Mathf.Clamp01((uc - 0.35f) * 3f);
                return govde * Mathf.Lerp(0.55f, 1f, isik);
            });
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
            if (RkToon)
            {
                // toon denemesi: önce toon klasörü (aynı dosya adı); o resim henüz üretilmediyse orijinali
                var toon = RkKlasorDoku(RkToonKlasor, ad);
                if (toon != null) return toon;
            }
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
                // u300 / u307: toon'da bilgi kutusu lacivert-yaldız rozet kartı: açık yeşil / altın / mercan
                if (k.alindi) { U.Metin(panoIpucuBedel, k.rozet ? Dil.L("✓ Alındı") : Dil.L("✓ En üst seviye")); U.Renk(panoIpucuBedel, rkToonKurulu ? new Color(0.56f, 0.88f, 0.56f) : KIyiAcik); }
                else
                {
                    U.Metin(panoIpucuBedel, k.alinir ? Dil.F("{0} puan · tıkla, al", k.bedel) : Dil.F("{0} puan · puanın yetmiyor", k.bedel));
                    U.Renk(panoIpucuBedel, rkToonKurulu ? (k.alinir ? new Color(0.98f, 0.82f, 0.42f) : new Color(1.00f, 0.66f, 0.42f)) : (k.alinir ? KHardalAcik : KKotuAcik));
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
            rkOdakIsik.style.backgroundImage = new StyleBackground(rkToonKurulu ? RkToonIsin() : RkParilti());   // toon: düz ışın demeti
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
                // toon: odakta yakınlaşma yok (RozetToon.uss; fırça filtresinin altında yeniden örnekleme resmi titretir)
                float yakinlik = rkToonKurulu && panoPerde.ClassListContains("rk-toon") ? 1f : RkOdakYakinlik;
                a = rkZoomMerkez + (a - rkZoomMerkez) / yakinlik;
                b = rkZoomMerkez + (b - rkZoomMerkez) / yakinlik;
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
            // toon büyük resmin üstüne orijinal (gerçekçi) parlama karesi binmesin: parlak kare de toon klasöründen, yoksa hiç
            if (RkToon && RkKlasorDoku(RkToonKlasor, k.doku + "_buyuk") != null) parlak = RkKlasorDoku(RkToonKlasor, k.doku + "_parlak");   // dil:yok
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
            if (rkToonKurulu)
            {
                // toon: parlama dört düz adımda gelip gider; arkadaki ışın demeti yavaşça döner
                rkOdakParlak.style.opacity = Mathf.Round(dalga * dalga * (3f - 2f * dalga) * 3f) / 3f;
                rkOdakIsik.style.rotate = new Rotate(new Angle(t * 9f, AngleUnit.Degree));
            }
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
            RkToonYaziUygula(rkOdakPanel, false);   // toon: kart her dolduğunda el yazısı
            if (rkToonKurulu) RkToonOdakArayuz(rkOdakPanel);   // u299: termal fiş kart, etiket düğmeler (UiRozetToonArayuz.cs)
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
