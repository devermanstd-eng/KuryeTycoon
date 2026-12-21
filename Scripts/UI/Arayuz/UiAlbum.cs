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
        static readonly Dictionary<string, Texture2D> toonDokular = new Dictionary<string, Texture2D>();   // toon deneme (UiAlbumToon.cs)

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Sifirla()
        {
            hazir = false;
            dokular.Clear();
            toonDokular.Clear();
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

        /// <summary>Resources/UI/OdulDuvari/&lt;ad&gt;.png (yoksa null; sonuç önbellekte). Toon denemesi açıksa (OdToon.Acik)
        /// önce Resources/UI/OdulDuvariToon/&lt;ad&gt;.png (aynı ad), yoksa orijinali.</summary>
        public static Texture2D Doku(string ad)
        {
            if (OdToon.Acik)
            {
                if (!toonDokular.TryGetValue(ad, out var tt))
                {
                    tt = Resources.Load<Texture2D>("UI/OdulDuvariToon/" + ad);
                    toonDokular[ad] = tt;
                }
                if (tt != null) return tt;
            }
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
    /// Üstüne gelince bilgi kutusu (ad, koşul, ilerleme, kalıcı bonus; u366: pirinç çerçeveli fildişi sergi etiketi). Sayfa tamamlanınca pirinç levha sayfa
    /// bonusunu gösterir (tamamlanmamışken soluk izi). Yeni kazanılmış (henüz görülmemiş) ödülün çivisi duvar açılınca boş durur;
    /// sayfasının lambası yanınca ödül yukarıdan çiviye iner, biraz sallanır, üstünden bir kez ışık süzülür (OdAsil; bir kez:
    /// TecrubeVeri.albumGorulen). PNG'ler yoksa yedek çizim. Duvardaki yazılar duvarla birlikte ölçeklenir.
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
    ///  • Gerisi UiAlbumCanli.cs'te ("Odc"): çalışan ışık anahtarı (oda kararır), ışığın nefesi, ödüllerde kayan parıltı,
    ///    madalyaların sallanması, boş izlerin nefesi, kupada yıldız, örümcek, fare gölgesi, günün saatine göre ton.
    /// Oyunda arayüz kökünde (uiKok, UiGuncelle), menüde kurulum belgesinin kökünde (KurulumGuncelle). Görünüm OdulDuvari.uss.
    /// Odak görünümü (OdOdak*): bir ödüle (açık ya da kilitli) tıklayınca ödül duvardaki yerinden ekranın ortasına uçar ve iri
    /// gösterilir. Duvardaki kırpıntıdan (odul_ / bos_&lt;id&gt;.png) Blender'ın ayrı, keskin yakın çekimine (yakin_&lt;id&gt;.png) geçer;
    /// kilitliyse yakın çekim koyu siluet olur. Ortadayken hafifçe sallanır (asılı olanlar çivinin etrafında) ve arada bir
    /// üstünden parıltı geçer (parlama_&lt;id&gt;_&lt;k&gt;.png sırayla). Arkada ekranın o anki görüntüsü bulanıklaşıp kararır ve ödüle
    /// doğru hafifçe yakınlaşır (ScreenCapture + küçültüp kutu bulanıklığı; olmazsa yalnız kararır). Yanında ayrıntı paneli (u370:
    /// ödülün kendi çerçevesinde: OdOdakCerceve; u371: çerçeve dokulu, Tools/odul_arayuz_gorselleri.py): ad, süs çizgisi, nasıl
    /// kazanılır / kazanıldı, kilitliyse bu döngüdeki ilerleme (çubuk ve yazı), bonus, küçük kapatma ipucu. Boş yere tıklama ya
    /// da Esc (OdulDuvariKapat önce odağı kapatır) ödülü yerine geri uçurur (u371: Kapat düğmesi, durum rozeti ve sayfa satırları
    /// kaldırıldı). Yakın çekim yoksa duvardaki kırpıntı büyütülür.
    /// </summary>
    public partial class GameUI
    {
        bool odulDuvariAcik;
        VisualElement odPerde, odDuvar, odBilgi, odSahne, odAlan;
        bool odSahneli;
        Label odBaslik, odOzet, odYardim, odBilgiAd, odBilgiDurum, odBilgiKosul, odBilgiIlerleme, odBilgiBonus, odBilgiIpucu;
        // odak görünümü (ödüle tıklayınca): uçan ödül, bulanık arka, ayrıntı paneli
        OdKart odOdak;                     // odaktaki ödül (null: odak yok)
        bool odOdakKapaniyor;
        float odOdakBas, odOdakE, odOdakKapanE, odOdakAciYazilan;
        int odOdakParlamaSayisi;
        Rect odOdakBaslangic, odOdakHedef, odOdakYazilan;
        VisualElement odOdakKok, odOdakArka, odOdakKarart, odOdakUcan, odOdakIc, odOdakGolge, odOdakDuvarResim, odOdakYakin, odOdakPanel;
        VisualElement odOdakIlerlemeKutu, odOdakCubuk, odOdakCubukDolu;
        Label odOdakAd, odOdakKosulBaslik, odOdakKosul, odOdakIlerlemeBaslik, odOdakIlerlemeYazi, odOdakBonus, odOdakIpucu;
        readonly List<VisualElement> odOdakParlamalar = new List<VisualElement>();
        Texture2D odOdakBulanik;           // ekranın bulanık kopyası (odak açıkken arka plan; kapanınca silinir)
        static Texture2D odGolgeDoku;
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
            public OdBelgeYazi belge;   // çerçeveli belgenin dile göre yazılan yazıları (UiAlbumBelge.cs); belge değilse null
            public Label ad, durum;
            public IVisualElementScheduledItem anim;
            public float animBas;
            // canlılık: çivinin çevresinde sallanma (UiAlbumSarkac.cs: sarkaç, stile en son yazılan açı), boş izin nefesi
            public OdSarkac sarkac;
            public float aciYazilan, izYazilan = -1f;
            public bool civide;   // asılma animasyonunda çiviye oturdu (sallanmayı sarkaç devraldı)
            // yeni kazanılmış, henüz asılmamış: çivisi boş durur; sayfasının lambası yanınca sırayla asılır (OdAsilBekleyen)
            public bool bekliyor;
            public float bekleBas;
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
            OdOdakBitir();          // önceki açılıştan kalmış odak olmasın
            odulDuvariAcik = true;
            odSonYenileme = -10f;
            odIsikSifirla = true;   // lambalar her açılışta floresan gibi yeniden yanar
            GameSounds.Play(Sfx.Ac);
        }

        /// <summary>Esc ve Geri: odak görünümü (ödülün ya da "?" açıklamasının) açıksa önce o kapanır, değilse duvar kapanır.</summary>
        void OdulDuvariKapat()
        {
            if (!odulDuvariAcik) return;
            if (odYrdAcik) { OdYardimOdakKapat(); return; }
            if (odOdak != null) { OdOdakKapat(); return; }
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
            if (odPerde == null || odPerde.parent != kokEleman || (odulDuvariAcik && odToonKurulan != OdToon.Etkin))
            {
                if (!odulDuvariAcik) return;
                OdPerdeKur(kokEleman);
            }
            U.Goster(odPerde, odulDuvariAcik);
            OdToonFirca(odulDuvariAcik);   // toon denemesi: render tuvaline fırça filtresi (UiAlbumToon.cs); kapalıyken söker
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
            OdOdakBitir();
            if (odPerde != null) { foreach (var o in odKartlar) o.anim?.Pause(); odPerde.RemoveFromHierarchy(); }
            odKartlar.Clear();
            odSayfalar.Clear();
            odIsiklar.Clear();
            odTozlar.Clear();
            odDipIsik = null;
            odPirilti = null;
            odYazilar.Clear();
            odSigler.Clear();     // u372: plakaya sığdırılan yazılar ve renk örtüleri (UiAlbumEtiket.cs)
            odPlakalar.Clear();
            odOlcek = 0f;
            odKurulanKartlar = null;
            odUzerinde = null;
            OdcSifirla();   // canlılık katmanları (UiAlbumCanli.cs) eski perdeyle gitti

            odPerde = U.El(kokEleman, "od-perde");   // tıklamayı tutar: alttaki arayüz ve harita tıklanmaz
            if (odStil == null) odStil = Resources.Load<StyleSheet>("UI/Arayuz/OdulDuvari");
            if (odStil != null) odPerde.styleSheets.Add(odStil);
            else Debug.LogWarning("Ödül duvarı stili bulunamadı: Resources/UI/Arayuz/OdulDuvari.uss");
            OdToonKur();   // toon denemesi (UiAlbumToon.cs): açıksa sınıf, stil; kapalıyken hiçbir şey değişmez
            odSahneli = false;
            odSahne = U.Gecirgen(odPerde, "od-sahne");   // u192: en altta; başlık ve duvar üstünde
            U.Goster(odSahne, false);

            // u371: üst kısım sahnenin içinde duran eşyalar; hepsi yüksek ayrıntılı, 9 dilimli doku (Tools/odul_arayuz_gorselleri.py →
            // Resources/UI/OdulArayuz/; klasik ve toon ayrı; görünüm OdulDuvari.uss / OdulDuvariToon.uss > "üst kısım"). Dokular
            // gölgeleriyle birlikte kutunun dışına taşar: her eşyada ayrı bir doku öğesi (od-*-doku), yazılar onun üstünde.
            //  • Geri: duvardaki çiviye sicimle asılı kraft karton etiket (od-geri-ip: çivi + sicim + kuşgözü). Üstüne gelince
            //    çivinin çevresinde hafifçe sallanır ve kalkar, altındaki gölge (od-geri-golge) uzar, yazı kırmızı kaleme döner.
            //    Yazı ayrı Label (düğmenin kendi yazısı çocuk dokunun altında kalırdı).
            //  • Başlık: duvara iki vidayla tutturulmuş, elle boyanmış eski ahşap tabela (koyu yeşil boya dökülmüş, damar belli;
            //    vidalar dokuda). Özet: tabelanın alt kenarına zımbalı kraft şerit (kurşun kalem yazısı).
            //  • Açıklama: duvara kâğıt bantla yapıştırılmış, sağ alt köşesi kalkık not kâğıdı (ana menünün ipucu notuyla aynı dil).
            // (u366: pirinç anahtar etiketi / ceviz tabela / sergi künyesi; u370: düz USS tabelalar ve kâğıt: ikisi de beğenilmedi.)
            // Ödül kurdelesi teması (OdUstStil = 2; UiAlbumKurdele.cs): yukarıdaki u371 üst kısmının yerine geçer; OdUstStil = 1
            // yapılınca u371 aynen geri gelir.
            var ust = U.Gecirgen(odPerde, "od-ust");
            odSoru = null; odAltBaslik = null;
            // u382 (OdUstStil = 3; UiAlbumUstSahne.cs): üst kısım sahnenin parçası (Blender'da duvara eklenen onur levhası, zincirli
            // Geri plakası, "?" etiketi). Kurdele de kurulur ve YEDEK kalır: sahnedeki nesneler görünürken gizlidir.
            if (OdUstStil >= 2) OdUstKurdeleKur(ust);
            if (OdUstStil == 3) OdUstSahneHazirla(ust);
            if (OdUstStil < 2)
            {
            var geri = U.Dugme(ust, "", OdulDuvariKapat, "pano-geri", "od-geri");
            geri.tooltip = Dil.L("Geri dön (Esc)");
            U.Gecirgen(geri, "od-geri-golge");
            U.Gecirgen(geri, "od-geri-doku");
            U.Gecirgen(geri, "od-geri-ip");
            var geriYazi = U.Kalin(geri, Dil.L("← Geri"), "od-geri-yazi");
            var yazilar = U.Gecirgen(ust, "od-ust-yazilar");
            var tabela = U.Gecirgen(yazilar, "od-tabela");
            U.Gecirgen(tabela, "od-tabela-doku");
            odBaslik = U.Kalin(tabela, "", "od-baslik");
            var etiket = U.Gecirgen(yazilar, "od-etiket");
            U.Gecirgen(etiket, "od-etiket-doku");
            odOzet = U.Yazi(etiket, "", "od-ozet");
            var notKagidi = U.Gecirgen(ust, "od-not");
            U.Gecirgen(notKagidi, "od-not-doku");
            odYardim = U.Yazi(notKagidi, "", "od-yardim");
            U.Gecirgen(notKagidi, "od-bant", "sol");   // kâğıt bant: üst köşelerde, çapraz
            U.Gecirgen(notKagidi, "od-bant", "sag");
            OdElYazisi(geriYazi, odBaslik, odOzet, odYardim);
            }

            // Alan yalnız yer tutar (başlığın altında kalan boşluk); duvar perdede mutlak konumlu, OdOlcekle yerleştirir
            odAlan = U.Gecirgen(odPerde, "od-alan");
            odAlan.RegisterCallback<GeometryChangedEvent>(_ => OdOlcekle());
            odPerde.RegisterCallback<GeometryChangedEvent>(_ => OdOlcekle());
            odDuvar = U.El(odPerde, "od-duvar");
            odDuvar.style.visibility = Visibility.Hidden;   // ilk ölçekten önce yanlış yerde görünmesin
            odDuvar.RegisterCallback<PointerLeaveEvent>(_ => OdBilgiGizle());
            if (OdUstStil >= 2) OdKBelgeKur();   // açıklama metninin kaynağı (ekranda durmaz; "?" odağı okur)
            OdOdakKur();   // en üstte (perdenin son çocuğu): başlığı ve duvarı örter
            if (OdUstStil >= 2) OdYardimOdakKur();   // u389: "?" açıklaması aynı odak katmanında (UiAlbumYardimOdak.cs)
        }

        /// <summary>u371: üst kısmın yazıları elle yazılmış / boyanmış gibi (Comic Relief; ana menünün ipucu notundaki gibi klasik
        /// çizimde de). Toon'da ekranın bütün yazıları zaten el yazısı (OdToonKur > AmToonYaziUygula). Dil Latin / Kiril değilse
        /// (ToonYazi null) dilin kendi yazı tipi kalır. Kalın yazılar (satır içi Inter SemiBold) Comic Relief Bold olur.</summary>
        static void OdElYazisi(params TextElement[] yazilar)
        {
            if (OdToon.Acik) return;
            var normal = AnaMenuGorselleri.ToonYazi;
            var kalin = AnaMenuGorselleri.ToonYaziKalin;
            if (normal == null) return;
            var interKalin = UITheme.UIFontBold;
            foreach (var t in yazilar)
            {
                if (t == null) continue;
                var f = t.style.unityFontDefinition.value.font;
                bool k = f != null && interKalin != null && f == interKalin;
                t.style.unityFontDefinition = new StyleFontDefinition(FontDefinition.FromFont(k && kalin != null ? kalin : normal));
            }
        }

        void OdYenile()
        {
            var kartlar = UstalikAlbumu.Kartlar;
            var sayfalar = UstalikAlbumu.Sayfalar;
            bool oyunda = GameBootstrap.I != null && GameBootstrap.I.Started;

            if (OdUstStil >= 2) OdUstKurdeleYaz(UstalikAlbumu.AcikSayisi, kartlar.Count);
            else
            {
            U.Metin(odBaslik, Dil.F("Ödül duvarı · {0}. yuva", Tecrube.Yuva + 1));
            var sb = new System.Text.StringBuilder(Dil.F("{0} / {1} kart açıldı.", UstalikAlbumu.AcikSayisi, kartlar.Count));
            for (int s = 0; s < sayfalar.Count; s++)
            {
                int n = 0, a = 0;
                foreach (var k in kartlar) if (k.sayfa == s) { n++; if (UstalikAlbumu.AcikMi(k.id)) a++; }
                sb.Append("   ·   ").Append(sayfalar[s].ad).Append(' ').Append(a).Append('/').Append(n);
            }
            U.Metin(odOzet, sb.ToString());
            }
            U.Metin(odYardim, Dil.L("Albüm kartları oynadıkça kendiliğinden gelmez: her biri tek döngüde zor bir iş ister. Açılan kart iflasta ve satışta silinmez, ") +
                              Dil.L("küçük bir kalıcı bonus verir; bir sayfa tamamlanınca sayfa bonusu da gelir.") +
                              (oyunda && !UstalikAlbumu.Etkin ? " " + Dil.L("Bu oyunda albüm işlemiyor: kartlar yalnız Klasik oyunda (otomatik test dışında) açılır.") : ""));
            if (OdUstStil == 3) OdUstSahneYaz();   // u382: aynı metinler sahnedeki levhaya ve Geri plakasına
            OdYardimOdakYaz();                     // u389: açıklama odakta açıksa metni tazelenir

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
                // Yeni kazanılmış (henüz görülmemiş) ödül hemen asılmaz: çivisi boş bekler, sayfasının lambası yanınca asılma
                // animasyonuyla gelir (OdAsilBekleyen, her kare). Görülmüşler (ve eski kayıttakiler) doğrudan asılı durur.
                if (!acik) o.bekliyor = false;
                else if (!animde && !o.bekliyor && !UstalikAlbumu.Gorulmus(o.k.id))
                {
                    o.bekliyor = true;
                    o.bekleBas = Time.unscaledTime;
                }
                bool asili = acik && !o.bekliyor;
                U.Goster(o.iz, !asili || (animde && !o.civide));   // boş çivi ödül oturana kadar görünür
                U.Sinif(o.iz, "sonuk", OdSayfaSonuk(o.k.sayfa));   // lambası sönük sayfada iz (çivi) de loş
                U.Goster(o.asili, asili);
                U.Goster(o.parilti, asili && (animde || o == odPirilti));
                U.Sinif(o.ad, "kazanildi", acik);
                U.Sinif(o.durum, "kazanildi", acik);
                U.Metin(o.durum, acik ? o.k.bonusYazi : OdIlerlemeYazi(o.k));
            }
            OdSigHepsi();   // u372: metin değiştiyse (ilerleme, dil) plakasına yeniden sığdırılır (değişmediyse bir şey yapmaz)
            if (odUzerinde != null) OdBilgiDoldur(odUzerinde);
            if (odOdak != null && !odOdakKapaniyor) OdOdakDoldur(odOdak);   // ilerleme oyun sürerken değişir
        }

        /// <summary>Sayfanın lambası sönük mü: ışık katmanı var ve sayfada açık kart yok (katmanı olmayan sayfa sönük sayılmaz).</summary>
        bool OdSayfaSonuk(int s)
        {
            foreach (var i in odIsiklar) if (i.s == s) return !i.yanik;
            return false;
        }

        void OdDuvarKur(List<UstalikAlbumu.Kart> kartlar)
        {
            OdOdakBitir();   // kartlar yeniden kuruluyor (dil değişti): odaktaki kart artık yok
            foreach (var o in odKartlar) o.anim?.Pause();
            odDuvar.Clear();
            odKartlar.Clear();
            odSayfalar.Clear();
            odYazilar.Clear();
            odSigler.Clear();
            odPlakalar.Clear();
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
            // Canlılık katmanları ve ışık anahtarı (UiAlbumCanli.cs): ışık katmanlarının üstünde, ödüllerin altında
            OdcKur();
            // u372: plakaların renk örtüleri (UiAlbumEtiket.cs > OdEtiketRengi; 0 ise hiçbir şey kurulmaz): başlıkların, ödüllerin
            // ve yazıların altında
            OdPlakaKur(kartlar, sayfalar.Count);

            for (int s = 0; s < sayfalar.Count; s++)
            {
                if (!OdulDuvariYerlesim.Basliklar.TryGetValue(s, out var br) || !OdulDuvariYerlesim.Levhalar.TryGetValue(s, out var lr)) continue;
                var sg = new OdSayfa { s = s };
                sg.baslik = U.Kalin(odDuvar, "", "od-sayfa-baslik");
                OdKonumla(sg.baslik, br.x, br.y, br.width, br.height);
                // u372: yazı boyları OdYaziBoyu yerine OdSigEkle ile: asıl boy aynı (duvar pikseli), ama plakaya sığmıyorsa küçülür
                // (UiAlbumEtiket.cs). Başlık: tek satır, iki vidanın arası.
                OdSigEkle(sg.baslik, sg.baslik, 28f, null, 0f, 1, 0.86f, 0.92f);

                sg.levhaIz = U.Gecirgen(odDuvar, "od-levha", "od-levha-bos");
                OdKonumla(sg.levhaIz, lr.x, lr.y, lr.width, lr.height);
                var izDoku = OdulDuvariYerlesim.Doku("levha_iz");
                if (izDoku != null) OdResim(sg.levhaIz, izDoku); else sg.levhaIz.AddToClassList("od-levha-iz-yedek");
                sg.izYazi = U.Yazi(sg.levhaIz, "", "od-levha-iz-yazi");
                OdSigEkle(sg.levhaIz, sg.izYazi, 19f, null, 0f, 2, 0.90f, 0.92f);   // sayfa bonusu: tek ya da düzgün iki satır, iki vida izinin arası

                sg.levha = U.Gecirgen(odDuvar, "od-levha");
                OdKonumla(sg.levha, lr.x, lr.y, lr.width, lr.height);
                var levhaDoku = OdulDuvariYerlesim.Doku("levha");
                if (levhaDoku != null) OdResim(sg.levha, levhaDoku); else sg.levha.AddToClassList("od-levha-yedek");
                sg.levhaYazi = U.Kalin(sg.levha, "", "od-levha-yazi");
                OdSigEkle(sg.levha, sg.levhaYazi, 19f, null, 0f, 2, 0.90f, 0.86f);   // pirinç levhanın çerçevesinin içinde, iki vidanın arası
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
                o.sarkac = OdcSarkacKur(yv.tur, odKartlar.Count);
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
                // Çerçeveli belge: kâğıdın yazıları render'da yok, dile göre buraya yazılır (belgeler.json varsa: UiAlbumBelge.cs)
                if (od != null && yv.tur == "belge" && OdBelgeDosya.Bul(k.id) != null)
                {
                    o.belge = OdBelgeKur(o.asili);
                    OdBelgeDoldur(o.belge, k);
                }

                // Ad ve ilerleme: ödülün altındaki koyu ad plakasının üstünde (u192; tablodaki "etiket")
                var et = OdulDuvariYerlesim.Etiket;
                var alt = U.Gecirgen(odDuvar, "od-alt");
                OdKonumla(alt, yv.x + et.x, yv.y + yv.h + et.y, yv.g + et.width, et.height);
                o.ad = U.Kalin(alt, k.ad, "od-ad");
                o.durum = U.Yazi(alt, "", "od-durum");
                OdSigEkle(alt, o.ad, 20f, o.durum, 16.5f, 2, 0.985f, 0.96f);   // ad + bonus / ilerleme: ikisi birlikte plakaya sığar
                yaziKatmani.Add(alt);

                var oo = o;
                o.kutu.RegisterCallback<PointerEnterEvent>(ev => { OdBilgiGoster(oo); OdcFareDegdi(oo, ev); });   // asılı ödül farenin geldiği yöne itilir
                o.kutu.RegisterCallback<PointerLeaveEvent>(_ => { if (odUzerinde == oo) OdBilgiGizle(); });
                // Tıklayınca odak görünümü: ödül öne gelir, ayrıntıları yazar (açılış sesi OdOdakAc'ta; genel tık sesi eklenmez)
                o.kutu.RegisterCallback<ClickEvent>(ev =>
                {
                    if (ev.button != 0) return;
                    if (oo.bekliyor) OdAsil(oo);   // asılmayı bekleyen yeni ödül: tıklayınca beklemeden asılır
                    else OdOdakAc(oo);
                    ev.StopPropagation();
                });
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

            // Bilgi kutusu en üstte (son çocuk); yazıları sabit boyda (okunur kalsın). u366: pirinç çerçeveli küçük sergi etiketi
            // (fildişi kart, koyu mürekkep): ad, durum (italik), ince pirinç çizgi, koşul, ilerleme, bonus, ipucu
            odBilgi = U.Gecirgen(odDuvar, "od-bilgi");
            odBilgiAd = U.Kalin(odBilgi, "", "od-bilgi-ad");
            odBilgiDurum = U.Yazi(odBilgi, "", "od-bilgi-yazi", "od-bilgi-durum");
            U.Gecirgen(odBilgi, "od-bilgi-cizgi");
            odBilgiKosul = U.Yazi(odBilgi, "", "od-bilgi-yazi");
            odBilgiIlerleme = U.Yazi(odBilgi, "", "od-bilgi-yazi", "od-bilgi-ilerleme");
            odBilgiBonus = U.Yazi(odBilgi, "", "od-bilgi-yazi", "od-bilgi-bonus");
            odBilgiIpucu = U.Yazi(odBilgi, "", "od-bilgi-yazi", "od-bilgi-ipucu");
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
                float yUst = 0f, yAlt = 0f;
                bool fareSeridi = OdToon.Acik && OdFareSeridi(y0, y1, out yUst, out yAlt);
                if (fareSeridi)   // toon: duvarın tamamı yerine "sayfa başlıkları → farenin yolu" şeridi sığar (aşağıda)
                    s = Mathf.Min(Mathf.Max(pw / sg, ph / sy), Mathf.Min(a.width / ((x1 - x0) * sg), (ph - a.y) / ((yAlt - yUst) * sy)));
                float dg = sg * s, dy = sy * s;
                float ox = a.x + a.width * 0.5f - (x0 + x1) * 0.5f * dg;
                float oy = a.y + a.height * 0.5f - (y0 + y1) * 0.5f * dy;
                ox = OdKaydir(ox, dg, pw, a.x - x0 * dg, a.xMax - x1 * dg);
                oy = fareSeridi ? OdKaydirSerit(dy, ph, a.y, yUst, yAlt) : OdKaydir(oy, dy, ph, a.y - y0 * dy, a.yMax - y1 * dy);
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
                OdcOlcekle(ox, oy, dg, dy);   // canlılık katmanları sahneyle aynı yere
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
            odOlcek = olc;
            OdBelgeDuvarYerles(olc);
            foreach (var y in odYazilar)
            {
                float boy = Mathf.Max(9f, Mathf.Round(y.Value * olc * 2f) / 2f);
                if (!(Mathf.Abs(y.Key.resolvedStyle.fontSize - boy) <= 0.1f)) y.Key.style.fontSize = boy;
            }
            OdSigHepsi();   // u372: plakalardaki yazılar yeni ölçekte plakalarına sığdırılır (UiAlbumEtiket.cs)
        }

        /// <summary>
        /// Toon (OdToon.Acik): ekran 16:9'dan genişse (ör. Unity Game penceresi "Free Aspect") sahne genişliğe göre "cover" serilince
        /// boyu ekrandan taşar; eski hizalama duvarı alanın ortasına koyduğu için sahnenin alt şeridi (süpürgelik, zemin, farenin
        /// koştuğu yol) kesiliyordu. Burada önemli şerit: üstte sayfa başlıklarının biraz üstü (yUst), altta farenin yolunun altı
        /// (yAlt; canli.json > fareOn / fareSol / fareSag, yoksa sabit). İkisi de sahne yüksekliğinin kesri. Yoksa false.
        /// </summary>
        bool OdFareSeridi(float y0, float y1, out float yUst, out float yAlt)
        {
            float duvarY = y1 - y0;
            float baslik = float.MaxValue;
            foreach (var b in OdulDuvariYerlesim.Basliklar.Values) baslik = Mathf.Min(baslik, b.y);
            if (baslik == float.MaxValue) baslik = 70f;
            yUst = y0 + Mathf.Max(0f, baslik - 12f) / OdulDuvariYerlesim.H * duvarY;
            // u382: başlık sahnedeki onur levhasındaysa (UiAlbumUstSahne.cs) levha da şeridin içinde kalır (üstten kırpılmaz)
            if (OdUstSahnede) yUst = Mathf.Min(yUst, Mathf.Max(0f, odUstYer.levha.y0 - 0.014f));
            float fare = 0.842f;   // canli.json yoksa: bugünkü render'da farenin yolunun alt kenarı (fare_on şeridi ~0.785–0.837)
            if (odcYer != null)
            {
                if (odcYer.fareOn != null && odcYer.fareOn.Gecerli) fare = odcYer.fareOn.y1;
                if (odcYer.fareSol != null && odcYer.fareSol.Gecerli) fare = Mathf.Max(fare, odcYer.fareSol.y + 0.012f);
                if (odcYer.fareSag != null && odcYer.fareSag.Gecerli) fare = Mathf.Max(fare, odcYer.fareSag.y + 0.012f);
            }
            yAlt = Mathf.Clamp(Mathf.Max(y1, fare + 0.006f), y1, 1f);   // biraz zemin payı
            return yAlt > yUst + 0.05f;
        }

        /// <summary>Toon şeridi için dikey kaydırma: şerit [alanın üstü, ekranın altı] içinde kalır (alttaki kenar boşluğu da
        /// kullanılır: orası sahne); bunu bozmadan sahne ekranı kaplar (kenarda koyu boşluk yok). İkisi birden olmuyorsa şerit kazanır.</summary>
        static float OdKaydirSerit(float dy, float ph, float alanUst, float yUst, float yAlt)
        {
            float enAz = alanUst - yUst * dy, enCok = ph - yAlt * dy;   // başlıklar alanın altında, fare ekranın içinde
            if (enAz > enCok) enAz = enCok = (enAz + enCok) * 0.5f;
            float o = (alanUst + ph) * 0.5f - (yUst + yAlt) * 0.5f * dy;   // şerit ortada
            if (dy >= ph)
            {
                float lo = Mathf.Max(enAz, ph - dy), hi = Mathf.Min(enCok, 0f);
                if (lo <= hi) return Mathf.Clamp(o, lo, hi);
            }
            return Mathf.Clamp(o, enAz, enCok);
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
            return odParlakDoku;   // yumuşak parıltı (toon'da da; sert halka beğenilmedi, 14.12)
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
            if (odBilgi == null || odOdak != null || odYrdAcik) return;   // odak açıkken bilgi kutusu yok (panel yazıyor)
            odUzerinde = o;
            OdBilgiDoldur(o);
            float dw = odDuvar.layout.width, dh = odDuvar.layout.height;
            if (float.IsNaN(dw) || dw < 2f) return;
            float olc = dw / OdulDuvariYerlesim.W;
            const float Gen = 300f;   // OdulDuvari.uss > .od-bilgi width
            float bx = (o.yuva.x + o.yuva.g + 6f) * olc;
            if (bx + Gen > dw) bx = Mathf.Max(0f, o.yuva.x * olc - Gen - 6f);
            float by = (o.yuva.y + 24f) * olc;
            by = Mathf.Max(0f, Mathf.Min(by, dh - 230f));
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
            if (odBilgiIpucu != null) U.Metin(odBilgiIpucu, Dil.L("Tıkla: yakından bak."));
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
                // asılmayı bekleyen yeni ödüller: göz ekrana alışsın, lambalar yansın, sonra sırayla
                odAsilSonraki = simdi + OdAsilIlkBekleme;
                foreach (var o in odKartlar) if (o.bekliyor) o.bekleBas = simdi;
            }

            // Işık anahtarı (UiAlbumCanli.cs): oda = odanın aydınlığı (kapalıyken 0), lambaCarpan = kapatılırken lambaların sönmesi
            float oda = OdcIsikAdim(simdi, out float lambaCarpan);

            // Floresanlar
            foreach (var i in odIsiklar)
            {
                float sev;
                if (!i.yanik) sev = Mathf.MoveTowards(i.seviye, 0f, Time.unscaledDeltaTime / 0.12f);
                else
                {
                    float t = simdi - i.yanmaBas;
                    sev = OdFloresanYanma(t, i.s);
                    if (t >= 0f && !i.tik && !odcIsikKapali) { i.tik = true; GameSounds.Play(Sfx.Ustunde); }   // starter: çok hafif "tıp"
                    if (i == odDipIsik) sev *= OdFloresanDip(simdi - odDipBas);
                    sev *= lambaCarpan * OdcNefes(simdi, i.s);   // anahtar kapalıysa söner; yanarken ışık hafifçe nefes alır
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
                UiToz.Yaz(tz.kap, tz.taneler, simdi, odTozIsik, (0.22f + 0.78f * sev) * (0.3f + 0.7f * oda), 101 + tz.s * 37, sev > 0.5f ? tz.taneler.Count : tz.taneler.Count / 3);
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

            OdPlakaIsik(oda);           // u372: plakaların renk örtüleri lambayı ve oda ışığını izler (UiAlbumEtiket.cs; örtü yoksa bir şey yapmaz)
            OdAsilBekleyen(simdi);      // yeni kazanılmış ödüller: lambası yanınca sırayla çiviye asılır
            OdcCanlandir(simdi, oda);   // sallanma, kayan parıltı, kupa, örümcek, fare, kedi, karanlık (UiAlbumCanli.cs)
            OdOdakKare();   // odak görünümü (açıksa): uçuş, arka plan, salınım, parıltı
            OdYardimOdakKare();   // "?" açıklamasının odağı (açıksa; UiAlbumYardimOdak.cs)
        }

        /// <summary>Pırıldayabilir: ödül asılı, asılma animasyonu bitmiş (ya da hiç oynamamış) ve sayfasının lambası yanıyor.</summary>
        bool OdPiriltiOlur(OdKart o) =>
            o.parilti != null && o.anim == null && UstalikAlbumu.AcikMi(o.k.id) && UstalikAlbumu.Gorulmus(o.k.id) && OdSayfaSeviye(o.k.sayfa) > 0.9f;

        // ------------------------------------------------------------------ asılma anı

        /// <summary>
        /// Asılma anının süreleri (sn): iniş, çiviye oturma (hafif esneme), animasyonun bütünü (parıltı sönene kadar; sallanma
        /// sarkaçta ondan sonra da sürer). İlk bekleme: ekran açıldıktan sonra ilk ödül asılmadan önce; ara: iki ödül arasında.
        /// </summary>
        const float OdAnimDus = 0.38f, OdAnimOtur = 0.16f, OdAnimSon = 1.7f, OdAsilIlkBekleme = 0.7f, OdAsilAra = 0.55f;
        /// <summary>Asılma parıltısının (ödülün arkasındaki sıcak hale) en yüksek saydamlığı: ölçülü, kısa.</summary>
        const float OdAsilHale = 0.30f;
        float odAsilSonraki;

        /// <summary>Sayfanın lambası (ışık katmanı) var mı: yoksa (düz duvar, eksik render) asılma lambayı beklemez.</summary>
        bool OdSayfaLambaVar(int s)
        {
            foreach (var i in odIsiklar) if (i.s == s) return true;
            return false;
        }

        /// <summary>
        /// OdCanlandir'dan, her kare: asılmayı bekleyen yeni ödüllerden sıradakini asar. Ödül, sayfasının floresanı yanıp
        /// oturduktan sonra gelir (karanlıkta asılan ödül görülmez); oda ışığı anahtardan kapalıysa ya da lamba 3 sn'de
        /// yanmadıysa beklemez. Birden çok yeni ödül varsa aralıklı (soldan sağa, duvardaki sırayla). Odak görünümü açıkken bekler.
        /// </summary>
        void OdAsilBekleyen(float simdi)
        {
            if (simdi < odAsilSonraki || odOdak != null || odYrdAcik) return;
            foreach (var o in odKartlar)
            {
                if (!o.bekliyor || o.anim != null) continue;
                float gecen = simdi - o.bekleBas;
                if (gecen < OdAsilIlkBekleme) continue;
                bool hazir = odcIsikKapali || !OdSayfaLambaVar(o.k.sayfa) || OdSayfaSeviye(o.k.sayfa) > 0.85f || gecen > 3f;
                if (!hazir) continue;
                OdAsil(o);
                odAsilSonraki = simdi + OdAsilAra;
                return;
            }
        }

        /// <summary>
        /// Yeni kazanılmış ödül duvara asılır: yukarıdan hafifçe iner, çiviye oturur (küçük bir esneme ve "tok" sesi), gerçek
        /// sarkaç gibi biraz sallanıp durulur (UiAlbumSarkac.cs), üstünden bir kez ışık süzülür (parlama kareleri:
        /// UiAlbumCanli.cs > OdcParlamaBaslat) ve arkasında kısa, soluk bir sıcaklık belirip söner. Bir kez: görüldü işaretlenir
        /// (TecrubeVeri.albumGorulen: albümün kendisi gibi tecrübe dosyasında, iflasta silinmez; eski kayıtta önceden açılmış
        /// ödüller görülmüş sayılır: UstalikAlbumu.Gorulen).
        /// </summary>
        void OdAsil(OdKart o)
        {
            UstalikAlbumu.GorulduIsaretle(o.k.id);
            o.bekliyor = false;
            o.animBas = Time.unscaledTime;
            o.civide = false;
            o.sarkac?.Sifirla();
            o.aciYazilan = 0f;
            U.Goster(o.asili, true);
            o.parilti.style.scale = StyleKeyword.Null;
            o.parilti.style.opacity = 0f;
            U.Goster(o.parilti, true);
            if (odPirilti == o) odPirilti = null;
            o.anim?.Pause();
            o.anim = o.kutu.schedule.Execute(() => OdAnimKare(o)).Every(16);
            OdAnimKare(o);
        }

        void OdAnimKare(OdKart o)
        {
            float t = Time.unscaledTime - o.animBas;
            if (t >= OdAnimSon)
            {
                // dönmeye dokunulmaz: çiviye oturduğundan beri sarkaç yazıyor (UiAlbumSarkac.cs), durulana kadar sürer
                o.asili.style.translate = StyleKeyword.Null;
                o.asili.style.opacity = StyleKeyword.Null;
                o.parilti.style.opacity = 0f;
                U.Goster(o.parilti, false);
                U.Goster(o.iz, false);
                o.anim?.Pause();
                o.anim = null;
                return;
            }
            float dy, op;
            if (t < OdAnimDus)
            {
                // Yukarıdan iner (yavaşlayarak), hafif yan yatmış; çiviye yaklaşırken düzelir
                float u = t / OdAnimDus;
                float k = 1f - u;
                dy = -OdAsilYukseklik(o) * k * k;
                op = Mathf.Clamp01(u * 2.2f);
                o.asili.style.rotate = new Rotate(new Angle(-7f * k, AngleUnit.Degree));
            }
            else
            {
                // Çiviye oturdu: bundan sonra gerçek sarkaç gibi sallanıp durulur (dönmeyi OdcSarkacAdim yazar)
                if (!o.civide)
                {
                    o.civide = true;
                    o.asili.style.rotate = StyleKeyword.Null;
                    U.Goster(o.iz, false);   // boş çivinin izi artık ödülün arkasında
                    GameSounds.Play(Sfx.Damga);
                    OdcCiviyeOturdu(o);
                    OdcParlamaBaslat(o, Time.unscaledTime + 0.10f, true);   // üstünden bir kez ışık süzülür
                }
                // oturma: askı teli / kurdele ağırlıkla bir an esner (aşağı ~%4), geri gelir
                float v = (t - OdAnimDus) / OdAnimOtur;
                dy = v < 1f ? 0.04f * OdAsilYukseklik(o) * Mathf.Sin(v * Mathf.PI) * (1f - v) : 0f;
                op = 1f;
            }
            o.asili.style.translate = new Translate(0, dy);
            o.asili.style.opacity = op;
            // arkadaki sıcaklık: oturduğu anda belirir (0,18 sn), ~1 sn'de söner; büyüyüp küçülmez, karanlıkta daha da soluk
            float s = t - OdAnimDus;
            float p = s < 0f ? 0f : s < 0.18f ? s / 0.18f : Mathf.Clamp01(1f - (s - 0.18f) / 1.0f);
            o.parilti.style.opacity = OdAsilHale * p * p * (3f - 2f * p) * (odcIsikKapali ? 0.45f : 1f);
        }

        /// <summary>İnişin başladığı yükseklik (piksel): yuvanın ekrandaki boyunun ~%22'si (küçük ekranda da ölçülü; en az 14, en çok 60).</summary>
        static float OdAsilYukseklik(OdKart o)
        {
            float h = o.kutu != null ? o.kutu.resolvedStyle.height : float.NaN;
            return float.IsNaN(h) || h < 4f ? 36f : Mathf.Clamp(h * 0.22f, 14f, 60f);
        }

        // ------------------------------------------------------------------ odak görünümü (ödüle tıklayınca)

        const float OdOdakAcSure = 0.55f, OdOdakKapanSure = 0.38f;
        /// <summary>Parıltı: odak açıldıktan ~1 sn sonra başlar, OdParlamaDonem'de bir OdParlamaGecis sürede ödülün üstünden geçer.</summary>
        const float OdParlamaDonem = 4.2f, OdParlamaGecis = 1.1f;
        const int OdParlamaEnCok = 6;

        /// <summary>Odak katmanı (perdenin son çocuğu; OdPerdeKur): bulanık arka, karartma, uçan ödül, ayrıntı paneli. Gizli başlar.</summary>
        void OdOdakKur()
        {
            odOdak = null;
            odOdakKapaniyor = false;
            odOdakParlamalar.Clear();
            odOdakYazilan = new Rect(-1f, -1f, -1f, -1f);
            odOdakKok = U.Gecirgen(odPerde, "od-odak");
            U.Goster(odOdakKok, false);
            // Arka: ekranın bulanık kopyası; tıklanır (boş yere tıklayınca kapanır)
            odOdakArka = U.El(odOdakKok, "od-odak-arka");
            odOdakArka.RegisterCallback<ClickEvent>(e =>
            {
                if (e.button != 0) return;
                if (odYrdAcik) OdYardimOdakKapat();   // u389: "?" açıklamasının odağı aynı arka planı kullanır
                else OdOdakKapat();
            });
            odOdakKarart = U.Gecirgen(odOdakKok, "od-odak-karart");
            // Uçan ödül: hedef (ortadaki) boyunda; duvardaki yerine ölçek ve kaydırmayla oturur (köşesi sol üst)
            odOdakUcan = U.El(odOdakKok, "od-odak-ucan");   // tıklanır: ödülün üstüne tıklama arkaya geçip odağı kapatmasın
            odOdakUcan.style.transformOrigin = new TransformOrigin(Length.Percent(0f), Length.Percent(0f));
            odOdakUcan.RegisterCallback<PointerMoveEvent>(OdOdakFareItti);   // fare üstünde gezince itilir (UiAlbumSarkac.cs)
            odOdakIc = U.Gecirgen(odOdakUcan, "od-odak-ic");   // salınım bunun üstünde (dönme noktası çivi)
            odOdakGolge = U.Gecirgen(odOdakIc, "od-odak-golge");
            OdResim(odOdakGolge, OdGolgeDoku());
            odOdakDuvarResim = U.Gecirgen(odOdakIc, "od-odak-resim");
            odOdakBelgeDuvar = OdBelgeKur(odOdakIc);   // belgenin yazıları: duvar kırpıntısının üstünde (uçuşun başında)
            odOdakYakin = U.Gecirgen(odOdakIc, "od-odak-resim");
            odOdakBelgeYakin = OdBelgeKur(odOdakIc);   // ve yakın çekimin üstünde (parıltı ikisinin de üstünden geçer)
            U.Goster(odOdakBelgeDuvar.dis, false);
            U.Goster(odOdakBelgeYakin.dis, false);
            for (int i = 0; i < OdParlamaEnCok; i++)
            {
                var p = U.Gecirgen(odOdakIc, "od-odak-resim", "od-odak-parlama");
                U.Goster(p, false);
                odOdakParlamalar.Add(p);
            }

            // Ayrıntı paneli (yazıları OdOdakDoldur yazar: dil değişince de doğru kalsın). u370: soldaki ödülle aynı çerçevede
            // (OdOdakCerceve panele ödülün sınıfını ekler). u371: çerçeve artık yüksek ayrıntılı tek bir 9 dilimli doku
            // (od-odak-doku; Tools/odul_arayuz_gorselleri.py → Resources/UI/OdulArayuz/panel_*.png, klasik ve toon ayrı): belgede
            // damarlı ahşap çerçeve > altın çıta > paspartu > fildişi kâğıt; plakette cilalı ceviz kaide > dört köşesi vidalı
            // fırçalanmış pirinç levha > fildişi kakma, altta pirinç isimlik (od-odak-isimlik: yalnız plakette görünür); madalyada
            // kurdele kumaşı > metal halka > kâğıt. Gölge dokuda: doku öğesi panelin dışına taşar. Yazılar od-odak-kart'ta (kenar
            // boşluğu çerçevenin kalınlığı kadar: USS'te türe göre): ad, süs çizgisi (çizgi ve ortasında elmas), "Nasıl kazanıldı"
            // ve koşul, kilitliyse ilerleme, kalıcı bonus (kenarlı şerit), en altta küçük kapatma ipucu. (u371, Erman: durum
            // rozeti, Kapat düğmesi ve sayfa satırları kaldırıldı; Esc ve boş yere tıklama kapatmaya devam eder.)
            odOdakPanel = U.El(odOdakKok, "od-odak-panel");   // tıklanır: panelin üstüne tıklama arkaya geçip odağı kapatmasın
            U.Gecirgen(odOdakPanel, "od-odak-doku");
            var kart = U.Gecirgen(odOdakPanel, "od-odak-kart");
            odOdakAd = U.Kalin(kart, "", "od-odak-ad");
            var sus = U.Gecirgen(kart, "od-odak-sus");
            U.Gecirgen(sus, "od-odak-sus-cizgi");
            U.Gecirgen(sus, "od-odak-sus-elmas");
            U.Gecirgen(sus, "od-odak-sus-cizgi");
            odOdakKosulBaslik = U.Kalin(kart, "", "od-odak-baslik");
            odOdakKosul = U.Yazi(kart, "", "od-odak-yazi");
            odOdakIlerlemeKutu = U.Gecirgen(kart, "od-odak-ilerleme");
            odOdakIlerlemeBaslik = U.Kalin(odOdakIlerlemeKutu, "", "od-odak-baslik");
            odOdakCubuk = U.Gecirgen(odOdakIlerlemeKutu, "od-odak-cubuk");
            odOdakCubukDolu = U.Gecirgen(odOdakCubuk, "od-odak-cubuk-dolu");
            odOdakIlerlemeYazi = U.Yazi(odOdakIlerlemeKutu, "", "od-odak-yazi", "od-odak-ilerleme-yazi");
            odOdakBonus = U.Kalin(kart, "", "od-odak-bonus");
            odOdakIpucu = U.Yazi(kart, "", "od-odak-ipucu");
            var isimlik = U.Gecirgen(odOdakPanel, "od-odak-isimlik");   // plaketin pirinç isimliği (kaidenin alt payında, ortada)
            U.Gecirgen(isimlik, "od-odak-isimlik-doku");
            U.Kalin(isimlik, "ORDER PLEASE", "od-odak-isimlik-yazi");   // dil:yok (marka adı)
        }

        // u370: yakın görünümdeki panelin çerçevesi, soldaki ödülünkiyle aynı. Belgelerin çerçevesi Blender'da sayfadaki sıraya
        // göre seçilir (odul_duvari.py > CERCEVE_STIL[BELGE_SIRA % 4]: yerleşim tablosundaki "belge" satırlarının sırası); renkleri
        // dokuları aynı sırayla (panel_ceviz + krem paspartu, panel_yaldiz + yeşil, panel_abanoz + lacivert, panel_mese + fildişi;
        // sınıf → doku eşlemesi OdulDuvari.uss'te). Madalyanın
        // kurdelesi simgesine göre (odul_duvari.py > KURDELE; bilinmeyen simge: bayrağınki), "ay" gümüş, gerisi altın.
        static readonly string[] odBelgeCerceveleri = { "od-cer-ceviz", "od-cer-yaldiz", "od-cer-abanoz", "od-cer-mese" };
        static readonly string[] odCerceveSiniflari =
        {
            "od-cer-ceviz", "od-cer-yaldiz", "od-cer-abanoz", "od-cer-mese", "od-cer-plaket", "od-cer-madalya",
            "od-kurdele-grafik", "od-kurdele-ay", "od-kurdele-bayrak",
        };

        /// <summary>Paneli ödülün çerçeve türüne göre sınıflar (OdOdakAc): belge → sırasındaki çerçeve, plaket, madalya + kurdele.</summary>
        void OdOdakCerceve(OdulDuvariYerlesim.Yuva yv)
        {
            if (odOdakPanel == null) return;
            string cer = "od-cer-ceviz", kurdele = null;
            if (yv != null && yv.tur == "plaket") cer = "od-cer-plaket";
            else if (yv != null && yv.tur == "madalya")
            {
                cer = "od-cer-madalya";
                kurdele = yv.simge == "grafik" || yv.simge == "ay" ? "od-kurdele-" + yv.simge : "od-kurdele-bayrak";
            }
            else if (yv != null)
            {
                int sira = 0;   // bu belgeden önceki belge satırları (tablodaki sırayla; Blender'daki BELGE_SIRA)
                foreach (var y in OdulDuvariYerlesim.Yuvalar)
                {
                    if (y == yv || y.id == yv.id) break;
                    if (y.tur == "belge") sira++;
                }
                cer = odBelgeCerceveleri[sira % odBelgeCerceveleri.Length];
            }
            foreach (var s in odCerceveSiniflari) U.Sinif(odOdakPanel, s, s == cer || s == kurdele);
        }

        /// <summary>Ödüle tıklandı: odak görünümünü açar (ödül duvardan ortaya uçar). Başka bir odak açık ya da kapanıyorken bir şey yapmaz.</summary>
        void OdOdakAc(OdKart o)
        {
            if (o == null || o.kutu == null || odOdakKok == null || odDuvar == null || odOdak != null || odYrdAcik) return;
            OdBilgiGizle();
            bool acik = UstalikAlbumu.AcikMi(o.k.id);
            var duvarDoku = OdulDuvariYerlesim.Doku((acik ? "odul_" : "bos_") + o.k.id);
            var yakinDoku = OdulDuvariYerlesim.Doku("yakin_" + o.k.id);
            if (yakinDoku == null) yakinDoku = OdulDuvariYerlesim.Doku("odul_" + o.k.id);   // yakın çekim henüz üretilmemiş: kırpıntı büyür
            odOdak = o;
            odOdakKapaniyor = false;
            odOdakBas = Time.unscaledTime;
            odOdakE = 0f;
            odOdakYazilan = new Rect(-1f, -1f, -1f, -1f);
            OdResimYaz(odOdakDuvarResim, duvarDoku);
            OdResimYaz(odOdakYakin, yakinDoku);
            U.Sinif(odOdakYakin, "kilitli", !acik);   // kilitli: koyu siluet
            OdOdakBelgeAc(o, acik, OdulDuvariYerlesim.Doku("yakin_" + o.k.id) != null);
            odOdakParlamaSayisi = 0;
            for (int i = 0; i < odOdakParlamalar.Count; i++)
            {
                var pd = acik && odOdakParlamaSayisi == i
                    ? OdulDuvariYerlesim.Doku("parlama_" + o.k.id + "_" + i.ToString(CultureInfo.InvariantCulture)) : null;
                OdResimYaz(odOdakParlamalar[i], pd);
                odOdakParlamalar[i].style.opacity = 0f;
                U.Goster(odOdakParlamalar[i], pd != null);
                if (pd != null) odOdakParlamaSayisi = i + 1;
            }
            // Salınım: asılı olanlar (belge, madalya) çivinin etrafında gerçek sarkaç gibi (UiAlbumSarkac.cs); plaket ortasından,
            // yalnız durunca kısa bir titreme
            var yv = o.yuva;
            bool asili = yv.tur != "plaket";
            float civiY = asili && yv.h > 0f ? OdulDuvariYerlesim.Civi / yv.h * 100f : 50f;
            odOdakIc.style.transformOrigin = new TransformOrigin(Length.Percent(50f), Length.Percent(civiY));
            odOdakIc.style.rotate = StyleKeyword.Null;
            odOdakAciYazilan = 0f;
            odOdakIc.style.translate = StyleKeyword.Null;

            OdOdakCerceve(yv);   // u370: panel ödülle aynı çerçevede
            OdOdakDoldur(o);
            U.Goster(odOdakKok, true);
            odOdakKok.BringToFront();
            odOdakArka.style.backgroundImage = StyleKeyword.Null;
            if (OdOdakYer())
            {
                // Arka plan ödüle doğru yakınlaşır
                float pw = odPerde.layout.width, ph = odPerde.layout.height;
                var b = odOdakBaslangic;
                odOdakArka.style.transformOrigin = new TransformOrigin(Length.Percent(b.center.x / pw * 100f), Length.Percent(b.center.y / ph * 100f));
            }
            o.kutu.style.opacity = 0f;   // duvardaki ödül uçarken yerinde görünmesin (kapanınca geri gelir)
            // ortaya uçup durunca eylemsizlikle uçuş yönünde sallanır (uzaktan gelen daha çok)
            float ucus = odPerde != null && odPerde.layout.width > 10f ? (odOdakHedef.center.x - odOdakBaslangic.center.x) / (odPerde.layout.width * 0.3f) : 0f;
            OdOdakSarkacBaslat(o, ucus);
            OdOdakKare();
            StartCoroutine(OdOdakYakala(o));
            GameSounds.Play(Sfx.Ac);
        }

        static void OdResimYaz(VisualElement e, Texture2D t)
        {
            if (t != null) OdResim(e, t);
            else e.style.backgroundImage = StyleKeyword.Null;
        }

        /// <summary>Boş yere tıklama ya da Esc (u371: Kapat düğmesi yok): ödül yerine geri uçar (o anki konumundan).</summary>
        void OdOdakKapat()
        {
            if (odOdak == null || odOdakKapaniyor) return;
            odOdakKapaniyor = true;
            odOdakKapanE = odOdakE;
            odOdakBas = Time.unscaledTime;
            GameSounds.Play(Sfx.Kapat);
        }

        /// <summary>Odağı hemen bitirir (animasyonsuz): duvardaki ödül geri görünür, bulanık kopya silinir.</summary>
        void OdOdakBitir()
        {
            OdYardimOdakBitir();   // "?" açıklaması aynı katmanda: o da kapanır (bulanık kopyayı aşağıdaki satırlar siler)
            var donen = odOdak;
            if (odOdak != null && odOdak.kutu != null) odOdak.kutu.style.opacity = StyleKeyword.Null;
            odOdak = null;
            odOdakKapaniyor = false;
            // duvardaki yerine asıldı: geri uçuşun yönünde hafifçe sallanır
            if (donen != null) OdcYerineAsildi(donen, Mathf.Sign(odOdakBaslangic.center.x - odOdakHedef.center.x));
            if (odOdakKok != null) U.Goster(odOdakKok, false);
            if (odOdakArka != null) odOdakArka.style.backgroundImage = StyleKeyword.Null;
            if (odOdakBulanik != null) { Destroy(odOdakBulanik); odOdakBulanik = null; }
        }

        /// <summary>
        /// Uçan ödülün başlangıcı (duvardaki yuvası) ve hedefi (ortada, yanında panel), perde koordinatında; hedef boyunu ve panelin
        /// yerini yazar (pencere boyu değişince de doğru kalsın diye her kare). Ölçü yoksa false.
        /// </summary>
        bool OdOdakYer()
        {
            var o = odOdak;
            if (o == null || odPerde == null || odDuvar == null) return false;
            float pw = odPerde.layout.width, ph = odPerde.layout.height;
            var dl = odDuvar.layout;
            if (float.IsNaN(pw) || float.IsNaN(ph) || pw < 10f || ph < 10f || float.IsNaN(dl.width) || dl.width < 2f) return false;
            var yv = o.yuva;
            float olc = dl.width / OdulDuvariYerlesim.W;
            odOdakBaslangic = new Rect(dl.x + yv.x * olc, dl.y + yv.y * olc, yv.g * olc, yv.h * olc);
            float panelG = Mathf.Clamp(pw * 0.30f, 340f, 460f);   // u370: çerçeve + paspartu payı (u366: 0.28, 320–430)
            const float Bosluk = 44f, Kenar = 40f;
            float oran = yv.g / Mathf.Max(1f, yv.h);
            float hh = Mathf.Max(120f, Mathf.Min(ph * 0.80f, (pw - panelG - Bosluk - 2f * Kenar) / Mathf.Max(0.05f, oran)));
            float hw = hh * oran;
            float sol = Mathf.Round((pw - (hw + Bosluk + panelG)) * 0.5f);
            odOdakHedef = new Rect(sol, Mathf.Round((ph - hh) * 0.5f), hw, hh);
            var h = odOdakHedef;
            if (Mathf.Abs(odOdakYazilan.x - h.x) > 0.5f || Mathf.Abs(odOdakYazilan.y - h.y) > 0.5f ||
                Mathf.Abs(odOdakYazilan.width - h.width) > 0.5f || Mathf.Abs(odOdakYazilan.height - h.height) > 0.5f)
            {
                odOdakYazilan = h;
                odOdakUcan.style.left = h.x;
                odOdakUcan.style.top = h.y;
                odOdakUcan.style.width = h.width;
                odOdakUcan.style.height = h.height;
                odOdakPanel.style.left = h.xMax + Bosluk;
                odOdakPanel.style.top = ph * 0.5f;
                odOdakPanel.style.width = panelG;
            }
            return true;
        }

        static float OdYumusak(float u) => u * u * u * (u * (6f * u - 15f) + 10f);

        /// <summary>Hedefi biraz aşıp yerine oturan yumuşak geçiş (ease-out-back; %3 kadar taşar).</summary>
        static float OdTasan(float u)
        {
            const float c1 = 1.2f, c3 = c1 + 1f;
            float v = u - 1f;
            return 1f + c3 * v * v * v + c1 * v * v;
        }

        /// <summary>Her kare (OdCanlandir): açılış / kapanış uçuşu, arka planın bulanıklaşıp kararması, panelin gelişi, ortadayken
        /// hafif salınım ve parıltı. Kapanış bitince OdOdakBitir.</summary>
        void OdOdakKare()
        {
            if (odOdak == null) return;
            if (!OdOdakYer()) return;
            float t = Time.unscaledTime - odOdakBas;
            float e, yer;   // e: 0 duvarda, 1 ortada (saydamlıklar); yer: konum ve ölçek (açılışta hafif taşar)
            if (!odOdakKapaniyor)
            {
                float u = Mathf.Clamp01(t / OdOdakAcSure);
                e = OdYumusak(u);
                yer = OdTasan(u);
            }
            else
            {
                float u = Mathf.Clamp01(t / OdOdakKapanSure);
                if (u >= 1f) { OdOdakBitir(); return; }
                e = odOdakKapanE * (1f - OdYumusak(u));
                yer = e;
            }
            odOdakE = e;
            var b = odOdakBaslangic;
            var h = odOdakHedef;
            float k = Mathf.LerpUnclamped(b.width / Mathf.Max(1f, h.width), 1f, yer);
            float tx = Mathf.LerpUnclamped(b.x - h.x, 0f, yer);
            float ty = Mathf.LerpUnclamped(b.y - h.y, 0f, yer) - Mathf.Sin(Mathf.Clamp01(yer) * Mathf.PI) * h.height * 0.04f;   // öne çıkarken hafif yay
            odOdakUcan.style.translate = new Translate(tx, ty);
            odOdakUcan.style.scale = new Scale(new Vector3(k, k, 1f));
            // Duvardaki kırpıntıdan yakın çekime geçiş; gölge ve arka plan
            float cf = Mathf.Clamp01((e - 0.1f) / 0.6f);
            odOdakYakin.style.opacity = cf;
            odOdakDuvarResim.style.opacity = 1f - cf * cf;
            OdOdakBelgeKare(h.width, h.height, cf);
            odOdakGolge.style.opacity = 0.9f * e;
            odOdakArka.style.opacity = e;
            float z = 1f + 0.06f * e;
            odOdakArka.style.scale = new Scale(new Vector3(z, z, 1f));
            odOdakKarart.style.opacity = 0.58f * e;
            float pg = Mathf.Clamp01((e - 0.5f) / 0.5f);
            odOdakPanel.style.opacity = pg;
            odOdakPanel.style.translate = new Translate(new Length((1f - pg) * 28f), Length.Percent(-50f));
            // Ortadayken: gerçek sarkaç (UiAlbumSarkac.cs): durunca uçuş yönünde sallanıp durulur, fare değince / esintide
            // yeniden kıpırdar. Sürekli salınım ve aşağı-yukarı yüzme yok. Kapanırken açı uçuşla birlikte sıfıra iner.
            float tb = t - OdOdakAcSure;
            float bekle = odOdakKapaniyor ? 0f : Mathf.Clamp01(tb / 0.8f);
            float sarkacAci = OdOdakSarkacAdim(Time.unscaledTime) * (odOdakKapaniyor ? Mathf.Clamp01(e / Mathf.Max(0.01f, odOdakKapanE)) : 1f);
            if (Mathf.Abs(sarkacAci - odOdakAciYazilan) > 0.006f || (sarkacAci == 0f && odOdakAciYazilan != 0f))
            {
                odOdakAciYazilan = sarkacAci;
                if (sarkacAci == 0f) odOdakIc.style.rotate = StyleKeyword.Null;
                else odOdakIc.style.rotate = new Rotate(new Angle(sarkacAci, AngleUnit.Degree));
            }
            // Parıltı: kareler sırayla yanıp söner, ışık ödülün üstünden geçiyormuş gibi
            int n = odOdakParlamaSayisi;
            if (n > 0)
            {
                float faz = tb > 0f ? (tb + OdParlamaDonem - 1f) % OdParlamaDonem : -1f;
                float p = faz >= 0f && faz < OdParlamaGecis ? faz / OdParlamaGecis : -1f;
                for (int i = 0; i < n; i++)
                {
                    float w = 0f;
                    if (p >= 0f) w = Mathf.Clamp01(1f - Mathf.Abs(p * (n + 1) - (i + 1)));
                    odOdakParlamalar[i].style.opacity = w * bekle;
                }
            }
        }

        /// <summary>Paneli doldurur (açılışta ve OdYenile'de saniyede bir: ilerleme oyun sürerken değişir).</summary>
        void OdOdakDoldur(OdKart o)
        {
            if (odOdakPanel == null || o == null) return;
            var k = o.k;
            bool acik = UstalikAlbumu.AcikMi(k.id);
            // u371: durum rozeti yok. Kilitli ödül kendini anlatır: solda koyu siluet, "Nasıl kazanılır", ilerleme, soluk bonus
            U.Sinif(odOdakPanel, "kilitli", !acik);
            U.Metin(odOdakAd, k.ad);
            U.Sinif(odOdakAd, "kazanildi", acik);
            U.Metin(odOdakKosulBaslik, acik ? Dil.L("Nasıl kazanıldı") : Dil.L("Nasıl kazanılır"));
            U.Metin(odOdakKosul, k.kosul);
            // İlerleme: yalnız kilitliyken ve oyun sürerken (menüde son oyunun izleri kalmış olabilir)
            string il = acik ? "" : OdIlerlemeYazi(k);
            float v = -1f;
            if (!acik && k.ilerleme != null && UstalikAlbumu.Etkin && GameBootstrap.I != null && GameBootstrap.I.Started)
            {
                try { v = Mathf.Clamp01(k.ilerleme()); } catch { v = -1f; }
            }
            U.Goster(odOdakIlerlemeKutu, !acik && (il.Length > 0 || v >= 0f));
            U.Metin(odOdakIlerlemeBaslik, Dil.L("Bu döngüdeki ilerleme"));
            U.Goster(odOdakCubuk, v >= 0f);
            if (v >= 0f) odOdakCubukDolu.style.width = Length.Percent(v * 100f);
            U.Goster(odOdakIlerlemeYazi, il.Length > 0);
            U.Metin(odOdakIlerlemeYazi, il);
            U.Metin(odOdakBonus, acik ? Dil.F("Kalıcı bonus: {0}.", k.bonusYazi) : Dil.F("Bonus: {0}", k.bonusYazi));
            U.Sinif(odOdakBonus, "kazanildi", acik);
            U.Metin(odOdakIpucu, Dil.L("Kapatmak için boş yere tıkla ya da Esc'ye bas."));
        }

        /// <summary>Karenin sonunda ekranın görüntüsünü alır, küçültüp bulanıklaştırır ve odağın arka planı yapar (alan derinliği
        /// gibi). Odak bu arada kapandıysa bir şey yapmaz. Olmazsa arka yalnız kararır.</summary>
        System.Collections.IEnumerator OdOdakYakala(OdKart hedef)
        {
            yield return new WaitForEndOfFrame();
            if (odOdak != hedef || odOdakKapaniyor || odOdakArka == null) yield break;
            Texture2D ham = null;
            try
            {
                ham = ScreenCapture.CaptureScreenshotAsTexture();
                var bulanik = OdBulaniklastir(ham, 200);
                if (odOdakBulanik != null) Destroy(odOdakBulanik);
                odOdakBulanik = bulanik;
                odOdakArka.style.backgroundImage = new StyleBackground(bulanik);
            }
            catch (Exception ex) { Debug.LogWarning("Ödül duvarı: arka plan bulanıklaştırılamadı (yalnız kararır): " + ex.Message); }
            if (ham != null) Destroy(ham);
        }

        /// <summary>Ekran görüntüsünü ~hedefGen piksel genişliğe küçültür (her hedef pikseli kaynağın bir bloğundan 4 × 4 örnek) ve
        /// üç geçiş ayrık kutu bulanıklığıyla (≈ Gauss) yumuşatır. Büyütülünce çift doğrusal süzgeçle pürüzsüz durur.</summary>
        static Texture2D OdBulaniklastir(Texture2D kaynak, int hedefGen)
        {
            int sw = kaynak.width, sh = kaynak.height;
            int w = Mathf.Clamp(hedefGen, 16, Mathf.Max(16, sw));
            int h = Mathf.Max(9, Mathf.RoundToInt(w * sh / (float)Mathf.Max(1, sw)));
            var px = kaynak.GetPixels32();
            var r = new float[w * h];
            var g = new float[w * h];
            var b = new float[w * h];
            for (int y = 0; y < h; y++)
                for (int x = 0; x < w; x++)
                {
                    float sr = 0f, sg = 0f, sb = 0f;
                    for (int j = 0; j < 4; j++)
                        for (int i = 0; i < 4; i++)
                        {
                            int kx = Mathf.Min(sw - 1, (int)((x + (i + 0.5f) / 4f) * sw / w));
                            int ky = Mathf.Min(sh - 1, (int)((y + (j + 0.5f) / 4f) * sh / h));
                            var c = px[ky * sw + kx];
                            sr += c.r; sg += c.g; sb += c.b;
                        }
                    int n = y * w + x;
                    r[n] = sr / 16f; g[n] = sg / 16f; b[n] = sb / 16f;
                }
            var gecici = new float[w * h];
            for (int gecis = 0; gecis < 3; gecis++)
                foreach (var kanal in new[] { r, g, b })
                {
                    OdKutuBulanik(kanal, gecici, w, h, 3, true);
                    OdKutuBulanik(gecici, kanal, w, h, 3, false);
                }
            var cik = new Color32[w * h];
            for (int n = 0; n < cik.Length; n++)
                cik[n] = new Color32((byte)Mathf.Clamp(Mathf.RoundToInt(r[n]), 0, 255), (byte)Mathf.Clamp(Mathf.RoundToInt(g[n]), 0, 255),
                                     (byte)Mathf.Clamp(Mathf.RoundToInt(b[n]), 0, 255), 255);
            var t = new Texture2D(w, h, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear };
            t.SetPixels32(cik);
            t.Apply(false, true);
            return t;
        }

        /// <summary>Tek yönde kutu bulanıklığı (yarıçap yr; kenarda en yakın piksel tekrarlanır): kaynak → hedef.</summary>
        static void OdKutuBulanik(float[] kaynak, float[] hedef, int w, int h, int yr, bool yatay)
        {
            int uz = yatay ? w : h, sayi = yatay ? h : w;
            float bol = 1f / (2 * yr + 1);
            for (int s = 0; s < sayi; s++)
            {
                int bas = yatay ? s * w : s, adim = yatay ? 1 : w;
                float top = 0f;
                for (int i = -yr; i <= yr; i++) top += kaynak[bas + Mathf.Clamp(i, 0, uz - 1) * adim];
                for (int i = 0; i < uz; i++)
                {
                    hedef[bas + i * adim] = top * bol;
                    top += kaynak[bas + Mathf.Min(i + yr + 1, uz - 1) * adim] - kaynak[bas + Mathf.Max(i - yr, 0) * adim];
                }
            }
        }

        /// <summary>Uçan ödülün arkasındaki yumuşak koyu gölge (ortası koyu, kenara doğru saydam).</summary>
        static Texture2D OdGolgeDoku()
        {
            if (odGolgeDoku == null) odGolgeDoku = YtRadyal(new Color(0f, 0f, 0f), 0.62f, 0f);
            return OdToon.OdakGolge(odGolgeDoku);   // toon: düz lacivert, sert kenarlı (UiAlbumToon.cs)
        }
    }
}
