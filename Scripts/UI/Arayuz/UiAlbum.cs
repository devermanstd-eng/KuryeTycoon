using System;
using System.Collections.Generic;
using System.Globalization;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// u189: Ödül duvarının yerleşimi: Resources/UI/OdulDuvari/yerlesim.txt (Blender betiği Tools/Blender/odul_duvari.py de aynı
    /// tabloyu okur; birim duvar pikseli). Tablo yoksa ya da bir kart tabloda yoksa aynı düzenle (yatay, 2 × 2) kendiliğinden dizilir.
    /// Dokular (sahne.png, odul_&lt;id&gt;.png, bos_&lt;id&gt;.png, levha.png, levha_iz.png) yoksa null döner: arayüz yedek çizime düşer.
    /// u192: "sahne" satırı: sahne.png'nin boyu ve duvar dikdörtgeninin sahnedeki yeri (0–1; y1 orandan). "etiket": ödülün altındaki
    /// ad plakası (yuvaya göre).
    /// "isik" satırı: sayfa lambasının ışık katmanının (isik_&lt;sayfa&gt;.png) sahne.png'deki dikdörtgeni; birimi SAHNE pikseli.
    /// "lamba" satırı: panonun üstündeki floresan armatürün duvardaki yeri (duvar pikseli); arayüz toz tanelerini bunun altına koyar.
    /// </summary>
    static class OdulDuvariYerlesim
    {
        public class Yuva
        {
            public string id, tur, simge;
            public int sayfa;
            public float x, y, g, h;
        }

        public static float W = 2048f, H = 1024f, Civi = 16f;
        /// <summary>u192: tabloda "sahne" satırı var mı (yoksa ya da yerleşim kendiliğinden kurulduysa sahne.png kullanılmaz).</summary>
        public static bool SahneVar;
        public static float SahneG = 2048f, SahneY = 1152f, SahneX0 = 0.13f, SahneY0 = 0.09f, SahneX1 = 0.87f;
        /// <summary>Duvar dikdörtgeninin sahnedeki alt kenarı (oran korunur: genişlik kesrinden).</summary>
        public static float SahneY1 => SahneY0 + (SahneX1 - SahneX0) * (SahneG / SahneY) * (H / W);
        /// <summary>u192: ad plakası yuvaya göre: x = dx, y = yuvanın altından dy, width = ek genişlik, height = yükseklik.</summary>
        public static Rect Etiket = new Rect(-20f, 2f, 40f, 70f);
        public static readonly List<Yuva> Yuvalar = new List<Yuva>();
        public static readonly Dictionary<int, Rect> Basliklar = new Dictionary<int, Rect>();
        public static readonly Dictionary<int, Rect> Levhalar = new Dictionary<int, Rect>();
        /// <summary>Sayfa → lambasının ışık katmanının sahne.png'deki dikdörtgeni (sahne pikseli, sol üstten; tablodaki "isik").</summary>
        public static readonly Dictionary<int, Rect> Isiklar = new Dictionary<int, Rect>();
        /// <summary>Sayfa → panonun üstündeki floresan armatürün duvardaki dikdörtgeni (duvar pikseli; tablodaki "lamba").</summary>
        public static readonly Dictionary<int, Rect> Lambalar = new Dictionary<int, Rect>();
        static bool hazir;
        static readonly Dictionary<string, Texture2D> dokular = new Dictionary<string, Texture2D>();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Sifirla()
        {
            hazir = false;
            dokular.Clear();
            SahneVar = false;
            Etiket = new Rect(-20f, 2f, 40f, 70f);
            Yuvalar.Clear();
            Basliklar.Clear();
            Levhalar.Clear();
            Isiklar.Clear();
            Lambalar.Clear();
        }

        public static Yuva Bul(string id)
        {
            foreach (var y in Yuvalar) if (y.id == id) return y;
            return null;
        }

        /// <summary>Resources/UI/OdulDuvari/&lt;ad&gt;.png (yoksa null; sonuç önbellekte).</summary>
        public static Texture2D Doku(string ad)
        {
            if (dokular.TryGetValue(ad, out var t) && t != null) return t;
            if (dokular.ContainsKey(ad)) return null;
            t = Resources.Load<Texture2D>("UI/OdulDuvari/" + ad);
            dokular[ad] = t;
            return t;
        }

        /// <summary>Bir kez: tabloyu okur; eksikse kendiliğinden yerleşim.</summary>
        public static void Hazirla(List<UstalikAlbumu.Kart> kartlar, int sayfaSayisi)
        {
            if (hazir) return;
            hazir = true;
            bool tamam = TabloOku();
            if (tamam) foreach (var k in kartlar) if (Bul(k.id) == null) { tamam = false; break; }
            if (tamam)
                for (int s = 0; s < sayfaSayisi; s++)
                    if (!Basliklar.ContainsKey(s) || !Levhalar.ContainsKey(s)) { tamam = false; break; }
            if (!tamam)
            {
                Debug.LogWarning("Ödül duvarı: Resources/UI/OdulDuvari/yerlesim.txt yok ya da eksik; ödüller kendiliğinden dizildi.");
                Otomatik(kartlar, sayfaSayisi);
            }
        }

        static bool TabloOku()
        {
            Yuvalar.Clear(); Basliklar.Clear(); Levhalar.Clear(); Isiklar.Clear(); Lambalar.Clear();
            SahneVar = false;
            var ta = Resources.Load<TextAsset>("UI/OdulDuvari/yerlesim");
            if (ta == null) return false;
            var ic = CultureInfo.InvariantCulture;
            try
            {
                foreach (var ham in ta.text.Split('\n'))
                {
                    string satir = ham;
                    int yorum = satir.IndexOf('#');
                    if (yorum >= 0) satir = satir.Substring(0, yorum);
                    var p = satir.Split(new[] { ' ', '\t', '\r' }, StringSplitOptions.RemoveEmptyEntries);
                    if (p.Length == 0) continue;
                    switch (p[0])
                    {
                        case "duvar":
                            W = float.Parse(p[1], ic); H = float.Parse(p[2], ic);
                            break;
                        case "civi":
                            Civi = float.Parse(p[1], ic);
                            break;
                        case "sahne":
                            SahneG = float.Parse(p[1], ic); SahneY = float.Parse(p[2], ic);
                            SahneX0 = float.Parse(p[3], ic); SahneY0 = float.Parse(p[4], ic); SahneX1 = float.Parse(p[5], ic);
                            SahneVar = SahneG > 0f && SahneY > 0f && SahneX1 > SahneX0;
                            break;
                        case "etiket":
                            Etiket = new Rect(float.Parse(p[1], ic), float.Parse(p[2], ic), float.Parse(p[3], ic), float.Parse(p[4], ic));
                            break;
                        case "baslik":
                        case "levha":
                            var r = new Rect(float.Parse(p[2], ic), float.Parse(p[3], ic), float.Parse(p[4], ic), float.Parse(p[5], ic));
                            (p[0] == "baslik" ? Basliklar : Levhalar)[int.Parse(p[1], ic)] = r;
                            break;
                        case "isik":   // sahne pikseli (duvar pikseli değil)
                            Isiklar[int.Parse(p[1], ic)] = new Rect(float.Parse(p[2], ic), float.Parse(p[3], ic), float.Parse(p[4], ic), float.Parse(p[5], ic));
                            break;
                        case "lamba":   // duvar pikseli (y eksi olabilir: armatür duvar dikdörtgeninin üst kenarına taşar)
                            Lambalar[int.Parse(p[1], ic)] = new Rect(float.Parse(p[2], ic), float.Parse(p[3], ic), float.Parse(p[4], ic), float.Parse(p[5], ic));
                            break;
                        case "odul":
                            Yuvalar.Add(new Yuva
                            {
                                id = p[1], sayfa = int.Parse(p[2], ic), tur = p[3], simge = p[4],
                                x = float.Parse(p[5], ic), y = float.Parse(p[6], ic), g = float.Parse(p[7], ic), h = float.Parse(p[8], ic),
                            });
                            break;
                    }
                }
            }
            catch (Exception e)
            {
                Debug.LogWarning("Ödül duvarı yerleşim tablosu okunamadı: " + e.Message);
                return false;
            }
            return Yuvalar.Count > 0 && W > 0f && H > 0f;
        }

        /// <summary>Tablodaki ölçülerle aynı düzen: yatay duvar, sayfa başına 672 px'lik sütun, ödüller 2 × 2 (200 × 260, aralık 60).</summary>
        static void Otomatik(List<UstalikAlbumu.Kart> kartlar, int sayfaSayisi)
        {
            Yuvalar.Clear(); Basliklar.Clear(); Levhalar.Clear(); Isiklar.Clear(); Lambalar.Clear();
            SahneVar = false;   // sahne.png tablodaki yerleşimle çizildi: kendiliğinden dizilince oturmaz
            int n = Mathf.Max(1, sayfaSayisi);
            W = 672f * n + 32f; H = 1024f; Civi = 16f;
            for (int s = 0; s < sayfaSayisi; s++)
            {
                float cx = 352f + 672f * s;
                Basliklar[s] = new Rect(cx - 250f, 70f, 500f, 40f);
                Levhalar[s] = new Rect(cx - 150f, 836f, 300f, 56f);
                var liste = new List<UstalikAlbumu.Kart>();
                foreach (var k in kartlar) if (k.sayfa == s) liste.Add(k);
                for (int i = 0; i < liste.Count && i < 4; i++)
                {
                    int sira = i / 2, sutun = i % 2;
                    bool tekAlt = liste.Count == 3 && i == 2;   // üç ödül: alttaki ortada
                    float x = tekAlt ? cx - 100f : cx - 230f + sutun * 260f;
                    Yuvalar.Add(new Yuva
                    {
                        id = liste[i].id, sayfa = s, tur = s == 0 ? "belge" : s == 1 ? "plaket" : "madalya", simge = "",
                        x = x, y = 130f + sira * 348f, g = 200f, h = 260f,
                    });
                }
            }
            foreach (var k in kartlar)   // grubuna sığmayan kart (olmamalı): sağ alta
                if (Bul(k.id) == null)
                    Yuvalar.Add(new Yuva { id = k.id, sayfa = k.sayfa, tur = "madalya", simge = "", x = W - 230f, y = 700f, g = 200f, h = 260f });
        }
    }


    /// <summary>
    /// u184: Ustalık albümü. u189: bir kurye şirketi ofisinin ödül duvarı, tam ekran ayrı bir ekran (rozet panosu gibi; Hedefler
    /// penceresinde sekme değil). Açılır: ana menüde "Ödül duvarı" düğmesi (en son oynanan yuvanınki), oyunda Esc menüsünde
    /// "Ödül duvarı" düğmesi ve albüm bildirimine tıklayınca (UiBildirim.cs). Geri düğmesi ve Esc kapatır (GameUI.OnGUI).
    /// Üstte başlık ("Ödül duvarı · N. yuva"), açılan kart sayısı ve sayfa ilerlemeleri. Ortada ekrana sığan yatay duvar: koyu ceviz
    /// lambri, üç sayfa grubu yan yana; her grubun üstünde pirinç tablo lambası ve sayfa adı, ortada 2 × 2 ödül, altta pirinç levha.
    /// Faturalar → çerçeveli belge, Operasyon → ahşap zeminde pirinç plaket, Cesaret → çivide asılı kurdeleli madalya
    /// (Blender: Tools/Blender/odul_duvari.py → Resources/UI/OdulDuvari/*.png; yerleşim yerlesim.txt).
    /// Kazanılmamış ödül: boş çivi ve duvarda soluk izi; altında adı ve bu döngüdeki ilerlemesi (UstalikAlbumu.Kart.ilerlemeYazi).
    /// Üstüne gelince koyu, ince çerçeveli bilgi kutusu (ad, koşul, ilerleme, kalıcı bonus). Sayfa tamamlanınca pirinç levha sayfa
    /// bonusunu gösterir (tamamlanmamışken soluk izi). Yeni kazanılmış (henüz görülmemiş) ödül duvar açılınca çiviye iner, sallanır
    /// ve parlar (TecrubeVeri.albumGorulen). PNG'ler yoksa yedek çizim. Duvardaki yazılar duvarla birlikte ölçeklenir.
    /// u192: rozet panosu gibi gerçek bir sahne: sahne.png (karanlık ofis, ceviz lambri ve yeşil sıva bölmeler, pirinç lambalar,
    /// aplikler, bitki, dolap) perdeyi kaplar; duvar katmanı (ödüller, yazılar) aynı dönüşümle sahnedeki duvarın üstüne oturur ve
    /// başlığın altındaki alana sığar (her pencere oranında kartlar tam görünür). Sayfa adları, ödül adları ve bonus yazıları
    /// sahnedeki koyu plakaların üstünde krem yazı. sahne.png yoksa eski görünüm (duvar.png ya da koddan duvar).
    /// Sahne artık lüks ofis değil, yeni oyun ekranındaki garaj ofisinin karşı duvarı: sıvalı duvar ve yağlı boya kuşak, beton
    /// zemin, delikli panolar (her sayfa bir panoda), her panonun üstünde duvarda floresan armatür, koliler, raf. Yerleşim ve PNG
    /// adları aynı; yazı plakaları yine koyu (kara tahta), yazılar krem. Üst başlık sahneliyken koyu şeritte (OdulDuvari.uss).
    /// Sayfa lambaları: sahne.png bütün lambalar sönükken çizilmiştir (serin gün ışığı, loş). Bir sayfada en az bir açık kart
    /// varsa o sayfanın floresanı yanar: isik_&lt;sayfa&gt;.png (lamba yanarken sahnenin o bölgesi; yalnız ışık farkı, kenarları
    /// yumuşak) sahnenin üstüne, ödüllerin ve yazıların altına konur. Yeri tablodaki "isik" satırından (sahne pikseli), sahneyle
    /// aynı ölçek ve kaydırmayla (OdOlcekle). Sönük sayfadaki boş izler hafifçe karartılır (.sonuk). isik_*.png yoksa katman
    /// konmaz, hiçbir şey karartılmaz (eskisi gibi).
    /// Canlılık (OdCanlandir, ekran açıkken her kare; kapalıyken hiçbir şey çalışmaz):
    ///  • Floresan gibi yanma: katmanın saydamlığı koddan. Ekran açılınca yanacak sayfalar sırayla, birkaç hızlı kırpışmayla
    ///    yanar (~0,9 sn; her sayfada çok hafif bir "tıp": Sfx.Ustunde); ekran açıkken yeni yanan sayfa da öyle. Seyrek olarak
    ///    (20–40 sn'de bir) yanan tüplerden biri bir an hafifçe kırpışır.
    ///  • Toz: her panonun önünde, floresanın altında süzülen toz taneleri (kurulum ekranındakiyle aynı kod: UiToz). Yeri
    ///    tablodaki "lamba" satırından; ödüllerin üstünde, yazıların altında. Lamba yanıyorsa çok ve parlak (katmanın
    ///    saydamlığını izler: kırpışmada tozlar da kırpışır), sönükse birkaç soluk tane.
    ///  • Pırıltı: arada bir (6–13 sn) asılı ödüllerden birinin arkasında altın parıltı hafifçe belirip söner.
    /// Oyunda arayüz kökünde (uiKok, UiGuncelle), menüde kurulum belgesinin kökünde (KurulumGuncelle). Görünüm OdulDuvari.uss.
    /// </summary>
    public partial class GameUI
    {
        bool odulDuvariAcik;
        VisualElement odPerde, odDuvar, odBilgi, odSahne, odAlan;
        bool odSahneli;
        Label odBaslik, odOzet, odYardim, odBilgiAd, odBilgiDurum, odBilgiKosul, odBilgiIlerleme, odBilgiBonus;
        readonly List<OdKart> odKartlar = new List<OdKart>();
        readonly List<OdSayfa> odSayfalar = new List<OdSayfa>();
        readonly List<OdIsik> odIsiklar = new List<OdIsik>();   // sayfa lambalarının ışık katmanları (odSahne'nin çocukları)
        readonly List<KeyValuePair<Label, float>> odYazilar = new List<KeyValuePair<Label, float>>();   // yazı → duvar pikselinde boyu
        List<UstalikAlbumu.Kart> odKurulanKartlar;
        OdKart odUzerinde;
        float odSonYenileme = -10f;
        // canlılık (OdCanlandir): toz taneleri, floresanın yanması / seyrek kırpışması, asılı ödülde arada bir pırıltı
        readonly List<OdToz> odTozlar = new List<OdToz>();
        bool odIsikSifirla;            // ekran yeni açıldı: lambalar söner, yanacak olanlar yeniden kırpışarak yanar
        OdIsik odDipIsik;              // şu an bir anlığına kırpışan tüp
        float odDipBas = -99f, odDipSonraki;
        OdKart odPirilti;              // şu an pırıldayan asılı ödül
        float odPiriltiBas, odPiriltiSonraki;
        static readonly System.Random odRastgele = new System.Random();   // yalnız görsel: oyunun rastgele dizisine dokunmaz

        static StyleSheet odStil;
        static Texture2D odParlakDoku, odYedekDuvarDoku;

        class OdKart
        {
            public UstalikAlbumu.Kart k;
            public OdulDuvariYerlesim.Yuva yuva;
            public VisualElement kutu, iz, asili, parilti;
            public Label ad, durum;
            public IVisualElementScheduledItem anim;
            public float animBas;
        }

        class OdSayfa
        {
            public int s;
            public Label baslik, levhaYazi, izYazi;
            public VisualElement levha, levhaIz;
        }

        /// <summary>Sayfa lambasının ışık katmanı: isik_&lt;sayfa&gt;.png, sahnenin üstünde; sayfada açık kart varsa görünür.</summary>
        class OdIsik
        {
            public int s;
            public VisualElement e;
            public Rect r;        // sahne.png'deki yeri (sahne pikseli)
            public bool yanik;
            public float yanmaBas = -1f;   // kırpışarak yanmaya başladığı an (Time.unscaledTime)
            public float seviye;           // şu anki parlaklık (0–1) = katmanın saydamlığı
            public float yazilan = -1f;    // stile en son yazılan değer
            public bool tik;               // yanma sesi çalındı
        }

        /// <summary>Bir sayfanın panosunun önünde süzülen toz taneleri (UiToz).</summary>
        class OdToz
        {
            public int s;
            public VisualElement kap;
            public readonly List<VisualElement> taneler = new List<VisualElement>();
        }

        /// <summary>Ödül duvarını açar (ana menü, Esc menüsü, albüm bildirimi).</summary>
        void OdulDuvariAc()
        {
            odulDuvariAcik = true;
            odSonYenileme = -10f;
            odIsikSifirla = true;   // lambalar her açılışta floresan gibi yeniden yanar
            GameSounds.Play(Sfx.Ac);
        }

        void OdulDuvariKapat()
        {
            if (!odulDuvariAcik) return;
            odulDuvariAcik = false;
            OdBilgiGizle();
            menuIlkKez = true;   // Esc menüsü açıksa düğmedeki "yeni" sayısı tazelensin
            GameSounds.Play(Sfx.Kapat);
        }

        /// <summary>Menü düğmelerinin yazısı: "Ödül duvarı" ve yeni (henüz görülmemiş) ödül varsa sayısı.</summary>
        static string OdulDuvariDugmeYazisi()
        {
            int yeni = UstalikAlbumu.YeniSayisi;
            return yeni > 0 ? Dil.F("Ödül duvarı ({0} yeni)", yeni) : Dil.L("Ödül duvarı");
        }

        /// <summary>Her kare: oyunda UiGuncelle'den (uiKok), menüde KurulumGuncelle'den (kurulum belgesinin kökü).</summary>
        void OdulDuvariYenile(VisualElement kokEleman)
        {
            if (kokEleman == null) return;
            if (odPerde == null || odPerde.parent != kokEleman)
            {
                if (!odulDuvariAcik) return;
                OdPerdeKur(kokEleman);
            }
            U.Goster(odPerde, odulDuvariAcik);
            if (!odulDuvariAcik) return;
            if (kokEleman.IndexOf(odPerde) != kokEleman.childCount - 1) odPerde.BringToFront();
            OdCanlandir();   // her kare: floresan, toz, pırıltı (ekran kapalıyken buraya gelinmez)
            if (Time.unscaledTime - odSonYenileme < 1f) return;
            odSonYenileme = Time.unscaledTime;
            try { OdYenile(); }
            catch (Exception ex)
            {
                Debug.LogError($"Ödül duvarı kurulamadı: {ex.GetType().Name}: {ex.Message}\n{ex.StackTrace}");
                odulDuvariAcik = false;
                U.Goster(odPerde, false);
            }
        }

        // ------------------------------------------------------------------ kurulum

        void OdPerdeKur(VisualElement kokEleman)
        {
            if (odPerde != null) { foreach (var o in odKartlar) o.anim?.Pause(); odPerde.RemoveFromHierarchy(); }
            odKartlar.Clear();
            odSayfalar.Clear();
            odIsiklar.Clear();
            odTozlar.Clear();
            odDipIsik = null;
            odPirilti = null;
            odYazilar.Clear();
            odKurulanKartlar = null;
            odUzerinde = null;

            odPerde = U.El(kokEleman, "od-perde");   // tıklamayı tutar: alttaki arayüz ve harita tıklanmaz
            if (odStil == null) odStil = Resources.Load<StyleSheet>("UI/Arayuz/OdulDuvari");
            if (odStil != null) odPerde.styleSheets.Add(odStil);
            else Debug.LogWarning("Ödül duvarı stili bulunamadı: Resources/UI/Arayuz/OdulDuvari.uss");
            odSahneli = false;
            odSahne = U.Gecirgen(odPerde, "od-sahne");   // u192: en altta; başlık ve duvar üstünde
            U.Goster(odSahne, false);

            var ust = U.Gecirgen(odPerde, "od-ust");
            var geri = U.Dugme(ust, Dil.L("← Geri"), OdulDuvariKapat, "pano-geri", "od-geri");
            geri.tooltip = Dil.L("Geri dön (Esc)");
            var yazilar = U.Gecirgen(ust, "od-ust-yazilar");
            odBaslik = U.Kalin(yazilar, "", "od-baslik");
            odOzet = U.Yazi(yazilar, "", "od-ozet");
            odYardim = U.Yazi(odPerde, "", "od-yardim");

            // Alan yalnız yer tutar (başlığın altında kalan boşluk); duvar perdede mutlak konumlu, OdOlcekle yerleştirir
            odAlan = U.Gecirgen(odPerde, "od-alan");
            odAlan.RegisterCallback<GeometryChangedEvent>(_ => OdOlcekle());
            odPerde.RegisterCallback<GeometryChangedEvent>(_ => OdOlcekle());
            odDuvar = U.El(odPerde, "od-duvar");
            odDuvar.style.visibility = Visibility.Hidden;   // ilk ölçekten önce yanlış yerde görünmesin
            odDuvar.RegisterCallback<PointerLeaveEvent>(_ => OdBilgiGizle());
        }

        void OdYenile()
        {
            var kartlar = UstalikAlbumu.Kartlar;
            var sayfalar = UstalikAlbumu.Sayfalar;
            bool oyunda = GameBootstrap.I != null && GameBootstrap.I.Started;

            U.Metin(odBaslik, Dil.F("Ödül duvarı · {0}. yuva", Tecrube.Yuva + 1));
            var sb = new System.Text.StringBuilder(Dil.F("{0} / {1} kart açıldı.", UstalikAlbumu.AcikSayisi, kartlar.Count));
            for (int s = 0; s < sayfalar.Count; s++)
            {
                int n = 0, a = 0;
                foreach (var k in kartlar) if (k.sayfa == s) { n++; if (UstalikAlbumu.AcikMi(k.id)) a++; }
                sb.Append("   ·   ").Append(sayfalar[s].ad).Append(' ').Append(a).Append('/').Append(n);
            }
            U.Metin(odOzet, sb.ToString());
            U.Metin(odYardim, Dil.L("Albüm kartları oynadıkça kendiliğinden gelmez: her biri tek döngüde zor bir iş ister. Açılan kart iflasta ve satışta silinmez, ") +
                              Dil.L("küçük bir kalıcı bonus verir; bir sayfa tamamlanınca sayfa bonusu da gelir.") +
                              (oyunda && !UstalikAlbumu.Etkin ? " " + Dil.L("Bu oyunda albüm işlemiyor: kartlar yalnız Klasik oyunda (otomatik test dışında) açılır.") : ""));

            // Dil değişince kart listesi yeniden kurulur (Dil.Kur): duvar da yeniden kurulur
            if (!ReferenceEquals(kartlar, odKurulanKartlar)) { OdDuvarKur(kartlar); odKurulanKartlar = kartlar; }

            // Sayfa lambaları: sayfada en az bir açık kart varsa yanar. Yeni yanan (ekran açılınca: hepsi) floresan gibi kırpışarak,
            // sayfalar sırayla; parlaklığı her kare OdCanlandir yazar.
            int yananSira = 0;
            foreach (var i in odIsiklar)
            {
                bool once = i.yanik;
                i.yanik = false;
                foreach (var k in kartlar) if (k.sayfa == i.s && UstalikAlbumu.AcikMi(k.id)) { i.yanik = true; break; }
                if (i.yanik && !once)
                {
                    i.yanmaBas = Time.unscaledTime + 0.35f + 0.28f * yananSira;
                    i.tik = false;
                }
                if (i.yanik) yananSira++;
            }

            foreach (var sg in odSayfalar)
            {
                if (sg.s >= sayfalar.Count) continue;
                int n = 0, a = 0;
                foreach (var k in kartlar) if (k.sayfa == sg.s) { n++; if (UstalikAlbumu.AcikMi(k.id)) a++; }
                bool tamam = UstalikAlbumu.SayfaTamam(sg.s);
                U.Metin(sg.baslik, $"{sayfalar[sg.s].ad} · {a}/{n}");
                U.Goster(sg.levha, tamam);
                U.Goster(sg.levhaIz, !tamam);
                U.Sinif(sg.levhaIz, "sonuk", OdSayfaSonuk(sg.s));
                U.Metin(sg.levhaYazi, Dil.F("Sayfa tamam: {0}.", sayfalar[sg.s].bonusYazi));
                U.Metin(sg.izYazi, Dil.F("Sayfa bonusu: {0}.", sayfalar[sg.s].bonusYazi));
            }

            foreach (var o in odKartlar)
            {
                bool acik = UstalikAlbumu.AcikMi(o.k.id);
                bool animde = o.anim != null;
                U.Goster(o.iz, !acik);
                U.Sinif(o.iz, "sonuk", OdSayfaSonuk(o.k.sayfa));   // lambası sönük sayfada iz (çivi) de loş
                U.Goster(o.asili, acik);
                U.Goster(o.parilti, acik && (animde || o == odPirilti));
                U.Sinif(o.ad, "kazanildi", acik);
                U.Sinif(o.durum, "kazanildi", acik);
                U.Metin(o.durum, acik ? o.k.bonusYazi : OdIlerlemeYazi(o.k));
                if (acik && !animde && !UstalikAlbumu.Gorulmus(o.k.id)) OdAsil(o);
            }
            if (odUzerinde != null) OdBilgiDoldur(odUzerinde);
        }

        /// <summary>Sayfanın lambası sönük mü: ışık katmanı var ve sayfada açık kart yok (katmanı olmayan sayfa sönük sayılmaz).</summary>
        bool OdSayfaSonuk(int s)
        {
            foreach (var i in odIsiklar) if (i.s == s) return !i.yanik;
            return false;
        }

        void OdDuvarKur(List<UstalikAlbumu.Kart> kartlar)
        {
            foreach (var o in odKartlar) o.anim?.Pause();
            odDuvar.Clear();
            odKartlar.Clear();
            odSayfalar.Clear();
            odYazilar.Clear();
            odTozlar.Clear();
            odPirilti = null;
            odUzerinde = null;
            var sayfalar = UstalikAlbumu.Sayfalar;
            OdulDuvariYerlesim.Hazirla(kartlar, sayfalar.Count);
            var yaziKatmani = new List<VisualElement>();   // plakalardaki yazılar: toz tanelerinin üstünde kalır (aşağıda öne alınır)

            // u192: sahne.png varsa oda perdeyi kaplar, duvar katmanı saydam; yoksa eski düz duvar (duvar.png ya da koddan)
            var sahneDoku = OdulDuvariYerlesim.SahneVar ? OdulDuvariYerlesim.Doku("sahne") : null;
            odSahneli = sahneDoku != null;
            U.Sinif(odPerde, "od-sahneli", odSahneli);
            U.Goster(odSahne, odSahneli);
            if (odSahneli)
            {
                odSahne.style.backgroundImage = new StyleBackground(sahneDoku);
                odDuvar.style.backgroundImage = StyleKeyword.Null;
                U.Sinif(odDuvar, "od-duvar-yedek", false);
            }
            else
            {
                var duvarDoku = OdulDuvariYerlesim.Doku("duvar");
                U.Sinif(odDuvar, "od-duvar-yedek", duvarDoku == null);
                OdResim(odDuvar, duvarDoku != null ? duvarDoku : OdYedekDuvar());
            }

            // Sayfa lambalarının ışık katmanları: sahnenin üstünde (odSahne'nin çocukları), başlığın, ödüllerin ve yazıların altında.
            // Sahne gibi perdeyi kaplayan öğenin arka plan resmi: boyu ve yeri OdOlcekle'de, sahneyle aynı ölçek ve kaydırmayla.
            // Doku yoksa (henüz üretilmemiş) katman konmaz.
            foreach (var i in odIsiklar) i.e.RemoveFromHierarchy();
            odIsiklar.Clear();
            odDipIsik = null;
            if (odSahneli)
                foreach (var kv in OdulDuvariYerlesim.Isiklar)
                {
                    if (kv.Value.width <= 0f || kv.Value.height <= 0f) continue;
                    var isikDoku = OdulDuvariYerlesim.Doku("isik_" + kv.Key.ToString(CultureInfo.InvariantCulture));
                    if (isikDoku == null) continue;
                    var e = U.Gecirgen(odSahne, "od-isik");
                    e.style.backgroundImage = new StyleBackground(isikDoku);
                    e.style.backgroundRepeat = new BackgroundRepeat(Repeat.NoRepeat, Repeat.NoRepeat);
                    odIsiklar.Add(new OdIsik { s = kv.Key, e = e, r = kv.Value });
                }

            for (int s = 0; s < sayfalar.Count; s++)
            {
                if (!OdulDuvariYerlesim.Basliklar.TryGetValue(s, out var br) || !OdulDuvariYerlesim.Levhalar.TryGetValue(s, out var lr)) continue;
                var sg = new OdSayfa { s = s };
                sg.baslik = U.Kalin(odDuvar, "", "od-sayfa-baslik");
                OdKonumla(sg.baslik, br.x, br.y, br.width, br.height);
                OdYaziBoyu(sg.baslik, 28f);

                sg.levhaIz = U.Gecirgen(odDuvar, "od-levha", "od-levha-bos");
                OdKonumla(sg.levhaIz, lr.x, lr.y, lr.width, lr.height);
                var izDoku = OdulDuvariYerlesim.Doku("levha_iz");
                if (izDoku != null) OdResim(sg.levhaIz, izDoku); else sg.levhaIz.AddToClassList("od-levha-iz-yedek");
                sg.izYazi = U.Yazi(sg.levhaIz, "", "od-levha-iz-yazi");
                OdYaziBoyu(sg.izYazi, 19f);

                sg.levha = U.Gecirgen(odDuvar, "od-levha");
                OdKonumla(sg.levha, lr.x, lr.y, lr.width, lr.height);
                var levhaDoku = OdulDuvariYerlesim.Doku("levha");
                if (levhaDoku != null) OdResim(sg.levha, levhaDoku); else sg.levha.AddToClassList("od-levha-yedek");
                sg.levhaYazi = U.Kalin(sg.levha, "", "od-levha-yazi");
                OdYaziBoyu(sg.levhaYazi, 19f);
                yaziKatmani.Add(sg.baslik);
                yaziKatmani.Add(sg.levhaIz);
                yaziKatmani.Add(sg.levha);
                odSayfalar.Add(sg);
            }

            foreach (var k in kartlar)
            {
                var yv = OdulDuvariYerlesim.Bul(k.id);
                if (yv == null) continue;
                var o = new OdKart { k = k, yuva = yv };
                o.kutu = U.El(odDuvar, "od-yuva");
                o.kutu.pickingMode = PickingMode.Position;
                OdKonumla(o.kutu, yv.x, yv.y, yv.g, yv.h);

                o.iz = U.Gecirgen(o.kutu, "od-katman", "od-iz");
                var bos = OdulDuvariYerlesim.Doku("bos_" + k.id);
                if (bos != null) OdResim(o.iz, bos); else OdYedekIz(o.iz, yv);

                o.parilti = U.Gecirgen(o.kutu, "od-parilti");
                OdResim(o.parilti, OdParilti());
                U.Goster(o.parilti, false);

                o.asili = U.Gecirgen(o.kutu, "od-katman");
                // Sallanma çivinin etrafında
                o.asili.style.transformOrigin = new TransformOrigin(Length.Percent(50f), Length.Percent(yv.h > 0f ? OdulDuvariYerlesim.Civi / yv.h * 100f : 6f));
                var od = OdulDuvariYerlesim.Doku("odul_" + k.id);
                if (od != null) OdResim(o.asili, od); else OdYedekOdul(o.asili, yv);

                // Ad ve ilerleme: ödülün altındaki koyu ad plakasının üstünde (u192; tablodaki "etiket")
                var et = OdulDuvariYerlesim.Etiket;
                var alt = U.Gecirgen(odDuvar, "od-alt");
                OdKonumla(alt, yv.x + et.x, yv.y + yv.h + et.y, yv.g + et.width, et.height);
                o.ad = U.Kalin(alt, k.ad, "od-ad");
                OdYaziBoyu(o.ad, 20f);
                o.durum = U.Yazi(alt, "", "od-durum");
                OdYaziBoyu(o.durum, 16.5f);
                yaziKatmani.Add(alt);

                var oo = o;
                o.kutu.RegisterCallback<PointerEnterEvent>(_ => OdBilgiGoster(oo));
                o.kutu.RegisterCallback<PointerLeaveEvent>(_ => { if (odUzerinde == oo) OdBilgiGizle(); });
                odKartlar.Add(o);
            }

            // Toz taneleri: her panonun önünde, floresanın altından bonus levhasının altına kadar (tablodaki "lamba" satırı; duvar
            // pikseli). Ödüllerin üstünde, yazıların altında; tıklamayı geçirir. Yalnız sahneliyken (düz duvarda lamba yok).
            if (odSahneli)
                foreach (var kv in OdulDuvariYerlesim.Lambalar)
                {
                    var lr = kv.Value;
                    if (lr.width <= 0f) continue;
                    float alt = OdulDuvariYerlesim.Levhalar.TryGetValue(kv.Key, out var bonus) ? bonus.yMax + 20f : OdulDuvariYerlesim.H * 0.9f;
                    float ust = lr.yMax - 4f;
                    if (alt - ust < 40f) continue;
                    var tz = new OdToz { s = kv.Key, kap = U.Gecirgen(odDuvar, "od-toz") };
                    OdKonumla(tz.kap, lr.x - 10f, ust, lr.width + 20f, alt - ust);
                    UiToz.Kur(tz.kap, tz.taneler, OdTozAdet, "od-toz-tane");
                    odTozlar.Add(tz);
                }
            foreach (var e in yaziKatmani) e.BringToFront();

            // Bilgi kutusu en üstte (son çocuk); yazıları sabit boyda (okunur kalsın)
            odBilgi = U.Gecirgen(odDuvar, "od-bilgi");
            odBilgiAd = U.Kalin(odBilgi, "", "od-bilgi-ad");
            odBilgiDurum = U.Yazi(odBilgi, "", "od-bilgi-yazi", "od-bilgi-durum");
            odBilgiKosul = U.Yazi(odBilgi, "", "od-bilgi-yazi");
            odBilgiIlerleme = U.Yazi(odBilgi, "", "od-bilgi-yazi", "od-bilgi-ilerleme");
            odBilgiBonus = U.Yazi(odBilgi, "", "od-bilgi-yazi", "od-bilgi-bonus");
            U.Goster(odBilgi, false);
            OdOlcekle();
        }

        /// <summary>
        /// Duvar başlığın altındaki alana sığar (oranı tablodan: genişlik / yükseklik); duvardaki yazılar duvarla birlikte büyür, küçülür.
        /// u192: sahne.png varsa (rozet panosundaki RkSahneOlcekle gibi) sahne perdeyi "cover" kaplar; ölçek, duvar dikdörtgeni alana
        /// sığacak kadarla sınırlıdır (kartlar her oranda tam görünür). Sahne ekrandan büyükse kenarda boşluk kalmayacak gibi kaydırılır
        /// (duvar alanın içinde kalarak); küçükse kalan kenar perdenin koyu zemininde. Duvar katmanı aynı dönüşümle sahnedeki duvara oturur.
        /// </summary>
        void OdOlcekle()
        {
            if (odPerde == null || odDuvar == null || odAlan == null) return;
            float pw = odPerde.layout.width, ph = odPerde.layout.height;
            var a = odAlan.layout;   // perdeye göre (alanın kenar boşlukları dahil değil)
            if (float.IsNaN(pw) || float.IsNaN(ph) || float.IsNaN(a.width) || float.IsNaN(a.height) || a.width < 10f || a.height < 10f) return;
            float oran = OdulDuvariYerlesim.W / OdulDuvariYerlesim.H;
            float sol, ust, w;
            if (odSahneli && odSahne != null)
            {
                float sg = OdulDuvariYerlesim.SahneG, sy = OdulDuvariYerlesim.SahneY;
                float x0 = OdulDuvariYerlesim.SahneX0, x1 = OdulDuvariYerlesim.SahneX1;
                float y0 = OdulDuvariYerlesim.SahneY0, y1 = OdulDuvariYerlesim.SahneY1;
                float s = Mathf.Min(Mathf.Max(pw / sg, ph / sy), Mathf.Min(a.width / ((x1 - x0) * sg), a.height / ((y1 - y0) * sy)));
                float dg = sg * s, dy = sy * s;
                float ox = a.x + a.width * 0.5f - (x0 + x1) * 0.5f * dg;
                float oy = a.y + a.height * 0.5f - (y0 + y1) * 0.5f * dy;
                ox = OdKaydir(ox, dg, pw, a.x - x0 * dg, a.xMax - x1 * dg);
                oy = OdKaydir(oy, dy, ph, a.y - y0 * dy, a.yMax - y1 * dy);
                odSahne.style.backgroundRepeat = new BackgroundRepeat(Repeat.NoRepeat, Repeat.NoRepeat);
                odSahne.style.backgroundSize = new BackgroundSize(dg, dy);
                odSahne.style.backgroundPositionX = new BackgroundPosition(BackgroundPositionKeyword.Left, ox);
                odSahne.style.backgroundPositionY = new BackgroundPosition(BackgroundPositionKeyword.Top, oy);
                foreach (var i in odIsiklar)   // ışık katmanları: sahne pikseli × ölçek, sahnenin köşesinden
                {
                    i.e.style.backgroundSize = new BackgroundSize(i.r.width * s, i.r.height * s);
                    i.e.style.backgroundPositionX = new BackgroundPosition(BackgroundPositionKeyword.Left, ox + i.r.x * s);
                    i.e.style.backgroundPositionY = new BackgroundPosition(BackgroundPositionKeyword.Top, oy + i.r.y * s);
                }
                sol = ox + x0 * dg;
                ust = oy + y0 * dy;
                w = (x1 - x0) * dg;
            }
            else
            {
                w = Mathf.Floor(Mathf.Min(a.width, a.height * oran));
                sol = Mathf.Round(a.x + (a.width - w) * 0.5f);
                ust = Mathf.Round(a.y + (a.height - w / oran) * 0.5f);
            }
            float h = w / oran;
            odDuvar.style.left = sol;
            odDuvar.style.top = ust;
            odDuvar.style.width = w;
            odDuvar.style.height = h;
            odDuvar.style.visibility = Visibility.Visible;
            float olc = w / OdulDuvariYerlesim.W;
            foreach (var y in odYazilar)
            {
                float boy = Mathf.Max(9f, Mathf.Round(y.Value * olc * 2f) / 2f);
                if (!(Mathf.Abs(y.Key.resolvedStyle.fontSize - boy) <= 0.1f)) y.Key.style.fontSize = boy;
            }
        }

        /// <summary>Sahne ekrandan büyükse kenarda boşluk kalmasın diye kaydırır; ama duvar [enAz, enCok] içinde (alanda) kalır.</summary>
        static float OdKaydir(float o, float boy, float ekran, float enAz, float enCok)
        {
            if (boy < ekran) return o;
            float alt = Mathf.Max(ekran - boy, enAz), ust = Mathf.Min(0f, enCok);
            return alt > ust ? o : Mathf.Clamp(o, alt, ust);
        }

        void OdYaziBoyu(Label l, float duvarPikseli) => odYazilar.Add(new KeyValuePair<Label, float>(l, duvarPikseli));

        /// <summary>Duvar pikseliyle (tablo birimi) duvarın içinde yüzde konum: duvar hangi boyda olursa olsun yerinde kalır.</summary>
        static void OdKonumla(VisualElement e, float x, float y, float g, float h)
        {
            float dw = OdulDuvariYerlesim.W, dh = OdulDuvariYerlesim.H;
            e.style.position = Position.Absolute;
            e.style.left = Length.Percent(x / dw * 100f);
            e.style.top = Length.Percent(y / dh * 100f);
            e.style.width = Length.Percent(g / dw * 100f);
            e.style.height = Length.Percent(h / dh * 100f);
        }

        /// <summary>Yuvanın içinde, yuva pikseliyle yüzde konum (yedek çizimler).</summary>
        static VisualElement OdYuvaParca(VisualElement ust, OdulDuvariYerlesim.Yuva yv, float x, float y, float g, float h, params string[] siniflar)
        {
            var e = U.Gecirgen(ust, siniflar);
            e.style.position = Position.Absolute;
            e.style.left = Length.Percent(x / yv.g * 100f);
            e.style.top = Length.Percent(y / yv.h * 100f);
            e.style.width = Length.Percent(g / yv.g * 100f);
            e.style.height = Length.Percent(h / yv.h * 100f);
            return e;
        }

        static void OdResim(VisualElement e, Texture2D t)
        {
            e.style.backgroundImage = new StyleBackground(t);
            e.style.backgroundSize = new BackgroundSize(Length.Percent(100), Length.Percent(100));
        }

        /// <summary>Elemanı daire yapar (yarıçap = boyunun yarısı; boyu değişince yeniden).</summary>
        static void OdDaire(VisualElement e)
        {
            e.RegisterCallback<GeometryChangedEvent>(_ =>
            {
                float r = Mathf.Min(e.layout.width, e.layout.height) / 2f;
                if (float.IsNaN(r)) return;
                e.style.borderTopLeftRadius = r; e.style.borderTopRightRadius = r;
                e.style.borderBottomLeftRadius = r; e.style.borderBottomRightRadius = r;
            });
        }

        // ------------------------------------------------------------------ yedek çizim (PNG'ler yokken)

        static Icons.Kind OdSimgeTuru(string s)
        {
            switch (s)
            {
                case "fatura": return Icons.Kind.Finance;
                case "zincir": return Icons.Kind.Wallet;
                case "takvim": return Icons.Kind.Calendar;
                case "buyutec": return Icons.Kind.Orders;
                case "firtina": return Icons.Kind.Storm;
                case "kask": return Icons.Kind.Couriers;
                case "kase": return Icons.Kind.Sun;
                case "aksam": return Icons.Kind.Clock;
                case "grafik": return Icons.Kind.Chart;
                case "ay": return Icons.Kind.Moon;
                case "bayrak": return Icons.Kind.Flag;
                default: return Icons.Kind.Star;
            }
        }

        static void OdYedekCivi(VisualElement ust, OdulDuvariYerlesim.Yuva yv)
        {
            OdYuvaParca(ust, yv, yv.g / 2f - 5f, OdulDuvariYerlesim.Civi - 5f, 10f, 10f, "od-yedek-civi");
        }

        static void OdYedekIz(VisualElement e, OdulDuvariYerlesim.Yuva yv)
        {
            float g = yv.g, h = yv.h, c = OdulDuvariYerlesim.Civi;
            if (yv.tur == "plaket") OdYuvaParca(e, yv, 15f, 8f, g - 30f, h - 20f, "od-yedek-iz", "od-yedek-yuvarlak");
            else if (yv.tur == "madalya")
            {
                OdYuvaParca(e, yv, g / 2f - 30f, c - 4f, 60f, 146f - c, "od-yedek-iz");
                OdDaire(OdYuvaParca(e, yv, g / 2f - 56f, 144f, 112f, 112f, "od-yedek-iz"));
            }
            else OdYuvaParca(e, yv, 12f, 52f, g - 24f, h - 60f, "od-yedek-iz");
            OdYedekCivi(e, yv);
        }

        static void OdYedekOdul(VisualElement e, OdulDuvariYerlesim.Yuva yv)
        {
            float g = yv.g, h = yv.h, c = OdulDuvariYerlesim.Civi;
            var simge = OdSimgeTuru(yv.simge);
            if (yv.tur == "plaket")
            {
                var zemin = OdYuvaParca(e, yv, 15f, 8f, g - 30f, h - 20f, "od-yedek-plaket");
                var pirinc = U.Gecirgen(zemin, "od-yedek-pirinc");
                U.Simge(pirinc, simge, Color.white, 34f);
            }
            else if (yv.tur == "madalya")
            {
                OdYedekCivi(e, yv);
                var kurdele = OdYuvaParca(e, yv, g / 2f - 30f, c - 4f, 60f, 130f, "od-yedek-kurdele");
                U.Gecirgen(kurdele, "od-yedek-kurdele-orta");
                var madalya = OdYuvaParca(e, yv, g / 2f - 56f, 144f, 112f, 112f, "od-yedek-madalya");
                OdDaire(madalya);
                U.Simge(madalya, simge, Color.white, 34f);
            }
            else
            {
                OdYedekCivi(e, yv);
                var cerceve = OdYuvaParca(e, yv, 12f, 52f, g - 24f, h - 60f, "od-yedek-cerceve");
                var kagit = U.Gecirgen(cerceve, "od-yedek-kagit");
                U.Simge(kagit, simge, Color.white, 34f);
                U.Gecirgen(kagit, "od-yedek-satir");
                U.Gecirgen(kagit, "od-yedek-satir", "kisa");
            }
        }

        /// <summary>Duvar.png yoksa: koddan üretilen koyu ceviz lambri (dikey tahtalar, her grubun üstünde lamba ışığı, çıtalar).</summary>
        static Texture2D OdYedekDuvar()
        {
            if (odYedekDuvarDoku != null) return odYedekDuvarDoku;
            const int w = 512, h = 256;
            var t = new Texture2D(w, h, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear };
            var px = new Color32[w * h];
            var koyu = new Color(0.15f, 0.08f, 0.04f);
            var acik = new Color(0.26f, 0.15f, 0.07f);
            float dw = OdulDuvariYerlesim.W, dh = OdulDuvariYerlesim.H;
            for (int yy = 0; yy < h; yy++)
            {
                float duvarY = (h - 1 - yy) / (float)h * dh;   // dokunun satırı alttan; duvar pikseli üstten
                bool cita = duvarY < 18f || duvarY > dh - 44f;
                for (int xx = 0; xx < w; xx++)
                {
                    float duvarX = xx / (float)w * dw;
                    int tahta = (int)(duvarX / 64f);
                    float derz = duvarX % 64f < 3f ? 0.45f : 1f;
                    float damar = Mathf.PerlinNoise(duvarX * 0.45f + tahta * 7.3f, duvarY * 0.012f + tahta * 3.1f);
                    var c = Color.Lerp(koyu, acik, 0.25f + 0.55f * damar + (tahta * 37 % 5) * 0.03f);
                    // Her grubun ortasında (üç sütun) yukarıdan aşağı sönen sıcak ışık havuzu
                    float sutun = duvarX / (dw / 3f);
                    float gx = (sutun - Mathf.Floor(sutun) - 0.5f) * 2f;
                    float gy = Mathf.Clamp01((duvarY - 40f) / (dh * 0.85f));
                    float havuz = Mathf.Exp(-gx * gx * 2.2f) * (1f - gy * 0.8f);
                    float k = cita ? 0.5f : derz * (0.75f + 0.9f * havuz);
                    px[yy * w + xx] = new Color(Mathf.Min(1f, c.r * k * 1.1f), c.g * k, c.b * k * 0.9f, 1f);
                }
            }
            t.SetPixels32(px);
            t.Apply(false, true);
            odYedekDuvarDoku = t;
            return t;
        }

        static Texture2D OdParilti()
        {
            if (odParlakDoku == null) odParlakDoku = YtRadyal(new Color(1f, 0.86f, 0.45f), 0.85f, 0f);
            return odParlakDoku;
        }

        // ------------------------------------------------------------------ ilerleme ve bilgi kutusu

        static string OdIlerlemeYazi(UstalikAlbumu.Kart k)
        {
            // Döngü izleri yalnız oyun sürerken anlamlı (menüde son oyunun izleri kalmış olabilir)
            if (!UstalikAlbumu.Etkin || GameBootstrap.I == null || !GameBootstrap.I.Started) return "";
            string s = null;
            if (k.ilerlemeYazi != null)
            {
                try { s = k.ilerlemeYazi(); } catch { s = null; }
            }
            if (string.IsNullOrEmpty(s) && k.ilerleme != null)
            {
                float v = 0f;
                try { v = Mathf.Clamp01(k.ilerleme()); } catch { }
                if (v > 0f) s = Dil.F("(şimdi %{0:0})", v * 100f);
            }
            return s ?? "";
        }

        void OdBilgiGoster(OdKart o)
        {
            if (odBilgi == null) return;
            odUzerinde = o;
            OdBilgiDoldur(o);
            float dw = odDuvar.layout.width, dh = odDuvar.layout.height;
            if (float.IsNaN(dw) || dw < 2f) return;
            float olc = dw / OdulDuvariYerlesim.W;
            const float Gen = 280f;
            float bx = (o.yuva.x + o.yuva.g + 6f) * olc;
            if (bx + Gen > dw) bx = Mathf.Max(0f, o.yuva.x * olc - Gen - 6f);
            float by = (o.yuva.y + 24f) * olc;
            by = Mathf.Max(0f, Mathf.Min(by, dh - 200f));
            odBilgi.style.left = bx;
            odBilgi.style.top = by;
            U.Goster(odBilgi, true);
            odBilgi.BringToFront();
        }

        void OdBilgiGizle()
        {
            odUzerinde = null;
            if (odBilgi != null) U.Goster(odBilgi, false);
        }

        void OdBilgiDoldur(OdKart o)
        {
            var k = o.k;
            bool acik = UstalikAlbumu.AcikMi(k.id);
            U.Metin(odBilgiAd, k.ad);
            U.Sinif(odBilgiAd, "kazanildi", acik);
            U.Metin(odBilgiDurum, acik ? Dil.L("Kazanıldı: duvarda asılı.") : Dil.L("Henüz kazanılmadı."));
            U.Metin(odBilgiKosul, k.kosul);
            string il = acik ? "" : OdIlerlemeYazi(k);
            U.Goster(odBilgiIlerleme, il.Length > 0);
            U.Metin(odBilgiIlerleme, il);
            U.Metin(odBilgiBonus, acik ? Dil.F("Kalıcı bonus: {0}.", k.bonusYazi) : Dil.F("Bonus: {0}", k.bonusYazi));
        }

        // ------------------------------------------------------------------ canlılık: floresan, toz, pırıltı

        const int OdTozAdet = 24;
        const float OdPiriltiSure = 1.6f;
        // Floresanın yanması: [an, an) aralıklarında parlaklık (starter birkaç kez çakar), sonra 0,35 sn'de tam parlaklığa ısınır
        static readonly float[] odYanmaAn = { 0f, 0.07f, 0.22f, 0.27f, 0.36f, 0.45f, 0.50f };
        static readonly float[] odYanmaSev = { 0.70f, 0.06f, 0.85f, 0.10f, 0.60f, 0.28f };
        /// <summary>Toz, floresanın altındaki ışıkta parlar: panonun ortasında ve üstte parlak, kenarlara ve aşağı doğru söner.</summary>
        static readonly UiToz.Isik odTozIsik = (x, y) =>
            Mathf.Clamp01((1f - Mathf.Abs(x - 0.5f) * 2f) * 1.8f) * Mathf.Lerp(1f, 0.3f, y) * Mathf.Clamp01(y * 14f) * Mathf.Clamp01((1f - y) * 8f);

        /// <summary>Floresan t saniye önce yakıldı: parlaklığı (0–1). Birkaç hızlı kırpışma, sonra sabit. Her sayfanın tüpü biraz farklı hızda.</summary>
        static float OdFloresanYanma(float t, int sayfa)
        {
            if (t < 0f) return 0f;
            t *= 1f + 0.18f * Mathf.Sin(sayfa * 2.4f + 0.7f);
            int son = odYanmaAn.Length - 1;
            if (t >= odYanmaAn[son])
            {
                float u = Mathf.Clamp01((t - odYanmaAn[son]) / 0.35f);
                return Mathf.Lerp(0.8f, 1f, u * u * (3f - 2f * u));
            }
            for (int k = son - 1; k >= 0; k--)
                if (t >= odYanmaAn[k]) return odYanmaSev[k];
            return 0f;
        }

        /// <summary>Seyrek kırpışma: yanan tüp bir an hafifçe kısılır (çarpan; t kırpışmanın başından beri geçen süre).</summary>
        static float OdFloresanDip(float t)
        {
            if (t < 0f || t >= 0.14f) return 1f;
            if (t < 0.05f) return 0.72f;
            return t < 0.09f ? 1f : 0.84f;
        }

        /// <summary>Sayfanın lambasının şu anki parlaklığı (0–1); ışık katmanı yoksa 0 (sahne sönük çizilmiştir).</summary>
        float OdSayfaSeviye(int s)
        {
            foreach (var i in odIsiklar) if (i.s == s) return i.seviye;
            return 0f;
        }

        void OdPiriltiBitir()
        {
            var o = odPirilti;
            odPirilti = null;
            if (o == null || o.anim != null || o.parilti == null) return;   // asılma animasyonu başladıysa parıltı onun
            o.parilti.style.opacity = 0f;
            U.Goster(o.parilti, false);
        }

        /// <summary>
        /// Ekran açıkken her kare (OdulDuvariYenile): floresanların parlaklığı (kırpışarak yanma, sönme, seyrek kırpışma), toz
        /// taneleri ve asılı ödüllerde arada bir pırıltı. Yalnız görsel; ekran kapalıyken çağrılmaz.
        /// </summary>
        void OdCanlandir()
        {
            float simdi = Time.unscaledTime;
            if (odIsikSifirla)
            {
                // Ekran yeni açıldı: bütün lambalar sönük başlar; OdYenile (aynı karede) yanacak olanları sırayla yakar
                odIsikSifirla = false;
                foreach (var i in odIsiklar) { i.yanik = false; i.yanmaBas = -1f; i.seviye = 0f; }
                odSonYenileme = -10f;
                odDipIsik = null;
                odDipSonraki = simdi + 14f + (float)odRastgele.NextDouble() * 14f;
                OdPiriltiBitir();
                odPiriltiSonraki = simdi + 4f + (float)odRastgele.NextDouble() * 4f;
            }

            // Floresanlar
            foreach (var i in odIsiklar)
            {
                float sev;
                if (!i.yanik) sev = Mathf.MoveTowards(i.seviye, 0f, Time.unscaledDeltaTime / 0.12f);
                else
                {
                    float t = simdi - i.yanmaBas;
                    sev = OdFloresanYanma(t, i.s);
                    if (t >= 0f && !i.tik) { i.tik = true; GameSounds.Play(Sfx.Ustunde); }   // starter: çok hafif "tıp"
                    if (i == odDipIsik) sev *= OdFloresanDip(simdi - odDipBas);
                }
                i.seviye = sev;
                if (Mathf.Abs(sev - i.yazilan) > 0.003f) { i.yazilan = sev; i.e.style.opacity = sev; }
            }
            if (simdi >= odDipSonraki)
            {
                // 20–40 sn'de bir: bir süredir yanan tüplerden biri bir an kırpışır
                odDipSonraki = simdi + 20f + (float)odRastgele.NextDouble() * 20f;
                odDipIsik = null;
                int n = 0;
                foreach (var i in odIsiklar) if (i.yanik && simdi - i.yanmaBas > 3f) n++;
                if (n > 0)
                {
                    int sec = odRastgele.Next(n);
                    foreach (var i in odIsiklar)
                    {
                        if (!i.yanik || simdi - i.yanmaBas <= 3f) continue;
                        if (sec-- == 0) { odDipIsik = i; odDipBas = simdi; break; }
                    }
                }
            }

            // Toz: lamba yanıyorsa bütün taneler ve parlak; sönükse üçte biri ve soluk (ortamın loş gün ışığında)
            foreach (var tz in odTozlar)
            {
                float sev = OdSayfaSeviye(tz.s);
                UiToz.Yaz(tz.kap, tz.taneler, simdi, odTozIsik, 0.22f + 0.78f * sev, 101 + tz.s * 37, sev > 0.5f ? tz.taneler.Count : tz.taneler.Count / 3);
            }

            // Pırıltı: asılı (görülmüş, animasyonu bitmiş) ödüllerden birinin arkasında altın parıltı hafifçe belirip söner
            if (odPirilti != null)
            {
                float t = simdi - odPiriltiBas;
                if (t >= OdPiriltiSure || odPirilti.anim != null) OdPiriltiBitir();
                else odPirilti.parilti.style.opacity = 0.34f * Mathf.Sin(t / OdPiriltiSure * Mathf.PI);
            }
            else if (simdi >= odPiriltiSonraki)
            {
                odPiriltiSonraki = simdi + 6f + (float)odRastgele.NextDouble() * 7f;
                int n = 0;
                foreach (var o in odKartlar) if (OdPiriltiOlur(o)) n++;
                if (n > 0)
                {
                    int sec = odRastgele.Next(n);
                    foreach (var o in odKartlar)
                    {
                        if (!OdPiriltiOlur(o)) continue;
                        if (sec-- != 0) continue;
                        odPirilti = o;
                        odPiriltiBas = simdi;
                        o.parilti.style.scale = StyleKeyword.Null;
                        o.parilti.style.opacity = 0f;
                        U.Goster(o.parilti, true);
                        break;
                    }
                }
            }
        }

        /// <summary>Pırıldayabilir: ödül asılı, asılma animasyonu bitmiş (ya da hiç oynamamış) ve sayfasının lambası yanıyor.</summary>
        bool OdPiriltiOlur(OdKart o) =>
            o.parilti != null && o.anim == null && UstalikAlbumu.AcikMi(o.k.id) && UstalikAlbumu.Gorulmus(o.k.id) && OdSayfaSeviye(o.k.sayfa) > 0.9f;

        // ------------------------------------------------------------------ asılma anı

        const float OdAnimDus = 0.35f, OdAnimSon = 3.2f;

        /// <summary>Yeni kazanılmış ödül: yukarıdan çiviye iner, sönerek sallanır, arkasında altın parıltı. Bir kez (görüldü işaretlenir).</summary>
        void OdAsil(OdKart o)
        {
            UstalikAlbumu.GorulduIsaretle(o.k.id);
            o.animBas = Time.unscaledTime;
            U.Goster(o.parilti, true);
            GameSounds.Play(Sfx.Damga);
            o.anim = o.kutu.schedule.Execute(() => OdAnimKare(o)).Every(16);
            OdAnimKare(o);
        }

        static void OdAnimKare(OdKart o)
        {
            float t = Time.unscaledTime - o.animBas;
            if (t >= OdAnimSon)
            {
                o.asili.style.rotate = StyleKeyword.Null;
                o.asili.style.translate = StyleKeyword.Null;
                o.asili.style.opacity = StyleKeyword.Null;
                o.parilti.style.opacity = 0f;
                U.Goster(o.parilti, false);
                o.anim?.Pause();
                o.anim = null;
                return;
            }
            float aci, dy, op;
            if (t < OdAnimDus)
            {
                // Yukarıdan iner, hafif yan yatmış; çiviye oturunca düzelir
                float u = t / OdAnimDus;
                dy = -48f * (1f - u) * (1f - u);
                aci = -10f * (1f - u);
                op = Mathf.Clamp01(u * 1.6f);
            }
            else
            {
                // Sönümlü sallanma (çivinin etrafında)
                float s = t - OdAnimDus;
                aci = 12f * Mathf.Exp(-1.5f * s) * Mathf.Sin(2f * Mathf.PI * 1.15f * s);
                dy = 0f;
                op = 1f;
            }
            o.asili.style.rotate = new Rotate(aci);
            o.asili.style.translate = new Translate(0, dy);
            o.asili.style.opacity = op;
            float p = t < 0.4f ? t / 0.4f : Mathf.Clamp01(1f - (t - 0.4f) / 2.4f);
            o.parilti.style.opacity = p;
            float b = 1f + 0.06f * Mathf.Sin(t * 6f);
            o.parilti.style.scale = new Scale(new Vector3(b, b, 1f));
        }
    }
}
