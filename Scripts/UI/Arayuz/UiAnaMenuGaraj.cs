using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>Garaj sahnesinde bir dikdörtgen (0–1; x sağa, y aşağı).</summary>
    [Serializable]
    public class AmgAlan
    {
        public float x0, y0, x1, y1;
        public bool Gecerli => x1 > x0 && y1 > y0;
    }

    /// <summary>Şirket rengine boyanan katman: garaj_katman_&lt;kod&gt;.png, renk 0 = ana / 1 = ikincil, garaj.png içindeki yeri (0–1).</summary>
    [Serializable]
    public class AmgKatman { public string kod; public int renk; public float x0, y0, x1, y1; }

    /// <summary>Toon garaj: bir ışık varyantının şirket katmanları bölgesindeki renk oranı (varyant / taban). Katmanlar tabandan
    /// kesildiği için gece yamasının üstünde gündüz parlaklığında kalırdı; boyama rengi bu oranla çarpılır (eski dosyada yok: 1).
    /// doy: şirket renginin o varyanttaki doygunluğu (gece paleti renkleri griye çeker); -1 = 15.12 öncesi dosya: arayüz koda göre
    /// yedek değer kullanır (AmgIsikTonDeger).</summary>
    [Serializable]
    public class AmgIsikTon { public string kod; public float r = 1f, g = 1f, b = 1f; public float doy = -1f; }

    /// <summary>Güneş hüzmesi: alanı (x0..y1), ekseni (ax, ay → bx, by; kepenk aralığından zemine) ve yarı eni (resim genişliğinin oranı).</summary>
    [Serializable]
    public class AmgHuzme { public float x0, y0, x1, y1, ax, ay, bx, by, genislik; }

    /// <summary>
    /// Basılı arma (çantanın önü / yanı, montun göğsü): arayüz son oyunun arma simgesini (ya da şirket harfini) bu dörtgene yazar (kurulumdaki KsArma ile aynı alanlar).
    /// cx, cy merkez; ux, uy merkezden sağ kenar ortasına; vx, vy merkezden alt kenar ortasına (0–1; x genişliğe, y yüksekliğe
    /// göre); r, g, b armanın ışığı (harfin rengi ana renk × bu ışık).
    /// </summary>
    [Serializable]
    public class AmgArma { public string kod; public float cx, cy, ux, uy, vx, vy; public float r = 1f, g = 1f, b = 1f; }

    /// <summary>
    /// u225: kurulum ekranındaki şirket tabelasının garaj sahnesindeki (sağ yan duvar) resim köşeleri: a sol üst, b sağ üst, c sağ alt,
    /// d sol alt (tabelanın önünde durana göre; 0–1). oran: tabelanın eni / boyu; r, g, b levhanın ışığı (yazı renkleri bununla
    /// çarpılır). Tabela eğik durduğu için logo ve ad bu dörtgene perspektifle (homografi) yazılır.
    /// </summary>
    [Serializable]
    public class AmgTabela
    {
        public float ax, ay, bx, by, cx, cy, dx, dy;
        public float oran = 3.78f;
        public float r = 1f, g = 1f, b = 1f;
        public bool Gecerli => (Mathf.Abs(bx - ax) + Mathf.Abs(by - ay)) > 1e-4f && (Mathf.Abs(dx - ax) + Mathf.Abs(dy - ay)) > 1e-4f
                               && (Mathf.Abs(cx - ax) + Mathf.Abs(cy - ay)) > 1e-4f;
    }

    /// <summary>
    /// Duvar saatinin kadranı (sağ yan duvarda; kurulum ekranındaki saat). Render'da ibresizdir; arayüz ibreleri gerçek saate göre
    /// çizer (kurulumdaki gibi: GameUI.AmgSaat*). cx, cy merkez; ux, uy merkezden kadranın sağ kenarına (saat 3); vx, vy alt
    /// kenarına (saat 6) (0–1; x genişliğe, y yüksekliğe göre). Kadran kameraya yan durduğu için resimde elips: ibreler bu
    /// paralelkenara oturtulur. r, g, b kadranın ışığı (ibre renkleri bununla çarpılır). Eski garaj_yerlesim.json'da yok
    /// (geçersiz: ibre çizilmez; o render'da ibreler resmin içindedir).
    /// </summary>
    [Serializable]
    public class AmgSaat
    {
        public float cx, cy, ux, uy, vx, vy;
        public float r = 1f, g = 1f, b = 1f;
        public bool Gecerli => (Mathf.Abs(ux) + Mathf.Abs(uy)) > 1e-5f && (Mathf.Abs(vx) + Mathf.Abs(vy)) > 1e-5f;
    }

    /// <summary>
    /// Sahnenin kamerası (ana_menu_garaj.py: KAM_X, KAM_Y, KAM_Z, KAM_YAW, TW, A_UST): arayüz odadaki bir noktayı (metre) resme
    /// bununla düşürür (UiAnaMenuCanli.cs: zeminde savrulan kar / yaprak, damlalar, lamba ve ekran parıltıları). Eski
    /// garaj_yerlesim.json'da yok: buradaki varsayılanlar o render'ın kamerasıdır.
    /// </summary>
    [Serializable]
    public class AmgKamera { public float x = -1.5f, y = -7f, z = 1.5f, yaw = 22f, tw = 1.25f, ust = 0.22f; }

    /// <summary>
    /// Ana menü garaj sahnesinin yerleşimi (Resources/UI/AnaMenu/garaj_yerlesim.json). Dosyayı Blender betiği
    /// (Tools/Blender/ana_menu_garaj.py) yazar. Yoksa ya da okunamazsa betiğin kamerasından hesaplanmış varsayılanlar kullanılır.
    /// </summary>
    [Serializable]
    public class AnaMenuGarajYerlesim
    {
        public int surum, genislik = 1920, yukseklik = 1080;
        /// <summary>Pencere oranı resimden farklıyken taşan kısmın ne kadarı soldan / üstten kırpılır (0–1).</summary>
        public float hizaX = 0.5f, hizaY = 0.35f;
        public AmgKatman[] katmanlar;
        /// <summary>garaj_floresan.png'nin (floresan sönükken o bölge) yeri.</summary>
        public AmgAlan floresan;
        /// <summary>Floresan tüpün yeri (parıltı).</summary>
        public AmgAlan floresanTup;
        /// <summary>Kepenk aralığı (akşam güneşinin girdiği yer).</summary>
        public AmgAlan kapi;
        public AmgHuzme huzme;
        /// <summary>Çantadaki ve monttaki armalar (simge / harf yazılır); eski garaj_yerlesim.json'da yok (boş: armalar boş kalır).</summary>
        public AmgArma[] armalar;
        /// <summary>Şirket adının kumaşa basıldığı yerler (çanta, mont; kurulumdaki KsYazi); eski garaj_yerlesim.json'da yok (boş: ad yazılmaz).</summary>
        public KsYazi[] yazilar;
        /// <summary>u225: kurulum tabelası (sağ yan duvarda); eski garaj_yerlesim.json'da yok (geçersiz: tabelaya yazı yazılmaz).</summary>
        public AmgTabela tabela;
        /// <summary>Duvar saatinin kadranı (ibreleri arayüz çizer); eski garaj_yerlesim.json'da yok (geçersiz: ibre çizilmez).</summary>
        public AmgSaat saat;
        /// <summary>Duvar takviminin sayfası (render'da boş; gerçek tarihi arayüz çizer: UiAnaMenuTakvim.cs); eski dosyada yok (çizilmez).</summary>
        public AmgTakvim takvim;
        /// <summary>Gün dönemi / hava yamalarının (garaj_isik_&lt;kod&gt;.png) yeri; eski dosyada yok (yamasız: taban).</summary>
        public AmgAlan isik;
        /// <summary>Yazılan varyant kodları (sabah, ogle, ikindi, aksam, gece, yagmur, yagmur_gece, kar, kar_gece).</summary>
        public string[] isikVaryantlar;
        /// <summary>Sahnenin kamerası (eski dosyada yok: varsayılan).</summary>
        public AmgKamera kamera;
        /// <summary>Arayüzün canlı / çevirili yazdığı bölgeler (güç istasyonunun LCD'si, sayaç, tahta başlıkları; UiAnaMenuEsya.cs) ve
        /// kepenk aralığındaki cam ("cam") ile masadaki telefonun ekranı ("telefon"; UiAnaMenuDetay.cs); eski dosyada yok (boş).</summary>
        public AmgEkran[] ekranlar;
        /// <summary>Küçük ışıkların odadaki yeri (akü, şarj aleti, güç istasyonu, çoklu priz, sayaç; UiAnaMenuCanli.cs); eski dosyada yok (boş: eski yerler).</summary>
        public AmgIsikNokta[] isiklar;
        /// <summary>Toon: ışık varyantı başına katman renk oranı (AmgIsikTon); orijinal render'da yok.</summary>
        public AmgIsikTon[] isikTon;

        public static AnaMenuGarajYerlesim Yukle()
        {
            AnaMenuGarajYerlesim y = null;
            var ta = Resources.Load<TextAsset>(AnaMenuGaraj.Onek + "garaj_yerlesim");   // seçili stilin klasöründen (orijinal / toon)
            if (ta != null)
            {
                try { y = JsonUtility.FromJson<AnaMenuGarajYerlesim>(ta.text); }
                catch (Exception ex) { Debug.LogWarning("Ana menü garajı: garaj_yerlesim.json okunamadı, varsayılan yerleşim: " + ex.Message); }   // dil:yok
            }
            if (y == null) y = new AnaMenuGarajYerlesim();
            if (y.katmanlar == null) y.katmanlar = new AmgKatman[0];
            if (y.armalar == null) y.armalar = new AmgArma[0];
            if (y.yazilar == null) y.yazilar = new KsYazi[0];
            if (y.isik == null) y.isik = new AmgAlan();
            if (y.isikVaryantlar == null) y.isikVaryantlar = new string[0];
            if (y.ekranlar == null) y.ekranlar = new AmgEkran[0];
            if (y.isiklar == null) y.isiklar = new AmgIsikNokta[0];
            if (y.kamera == null || y.kamera.tw < 0.01f) y.kamera = new AmgKamera();
            if (y.saat == null) y.saat = new AmgSaat();   // geçersiz (sıfır): ibre çizilmez
            if (y.takvim == null) y.takvim = new AmgTakvim();   // geçersiz (köşeler sıfır): takvim çizilmez
            if (y.floresan == null) y.floresan = new AmgAlan();
            if (y.floresanTup == null || !y.floresanTup.Gecerli) y.floresanTup = new AmgAlan { x0 = 0.428f, y0 = 0.046f, x1 = 0.549f, y1 = 0.066f };
            if (y.kapi == null || !y.kapi.Gecerli) y.kapi = new AmgAlan { x0 = 0.389f, y0 = 0.422f, x1 = 0.585f, y1 = 0.613f };
            if (y.huzme == null || y.huzme.x1 <= y.huzme.x0 || y.huzme.y1 <= y.huzme.y0)
                y.huzme = new AmgHuzme { x0 = 0.064f, y0 = 0.422f, x1 = 0.585f, y1 = 0.952f, ax = 0.492f, ay = 0.513f, bx = 0.426f, by = 0.724f, genislik = 0.088f };
            y.hizaX = Mathf.Clamp01(y.hizaX);
            y.hizaY = Mathf.Clamp01(y.hizaY);
            if (y.genislik <= 0) y.genislik = 1920;
            if (y.yukseklik <= 0) y.yukseklik = 1080;
            return y;
        }
    }

    /// <summary>
    /// Ana menünün garaj arka planı: kurulum ekranı ve ödül duvarıyla aynı garajın kepenkli duvarı, akşam (Blender'da önceden
    /// render edilmiş; Unity'de Kurye Tycoon > Blender > Ana menü garajını üret, Tools/Blender/ana_menu_garaj.py).
    /// İki stil (u246 deneme): orijinal render Resources/UI/AnaMenu/, toon render Resources/UI/AnaMenuToon/ (aynı dosya adları);
    /// hangisi: <see cref="Stil"/> (PlayerPrefs; toon seçili ama üretilmemişse orijinal). Yükleme perdesindeki garaj da bunu izler.
    /// Dosyalar Resources/UI/AnaMenu/: garaj.png (sahne), garaj_bulanik.png (alt ekranlar), garaj_katman_ana / _ikincil.png
    /// (çanta ve montun gövdesi: son oyunun şirket rengine boyanır; bisiklet sabit turuncu), garaj_floresan.png (floresan sönükken; kırpışma), garaj_yerlesim.json.
    /// ŞİMDİLİK ANAHTARI: <see cref="Kullan"/>. false ya da garaj.png yoksa ana menü eski sokak görünümüyle kurulur (statik
    /// arka.png ve ayar açıksa hareketli 3D sahne, AnaMenuKosu.cs). Garaj kullanılırken 3D sokak sahnesi hiç kurulmaz.
    /// </summary>
    public static class AnaMenuGaraj
    {
        /// <summary>true: ana menü garaj arka planıyla (varsayılan). false: eski sokak (statik görsel + hareketli 3D sahne).</summary>
        public static readonly bool Kullan = true;

        /// <summary>Garaj render'ının stili (ayar, kayıt değil): 0 orijinal (Resources/UI/AnaMenu/), 1 toon (Resources/UI/AnaMenuToon/;
        /// Kurye Tycoon > Blender > Ana menü garajını üret (toon deneme)). Editörde Kurye Tycoon > Deneme: Fırça efekti menüsünden.</summary>
        public const string StilAnahtar = "KuryeTycoon.GarajStili";
        const string OrijinalOnek = "UI/AnaMenu/";
        const string ToonOnek = "UI/AnaMenuToon/";

        static string onek = OrijinalOnek;
        static bool toon;
        static int surum;

        /// <summary>Seçili stil (0 orijinal, 1 toon). Değişince önbellekteki garaj dokuları bırakılır ve <see cref="Surum"/> artar:
        /// açık ana menü bir sonraki karede yeni stille baştan kurulur (GameUI.KurulumGuncelle).</summary>
        public static int Stil
        {
            get => Mathf.Clamp(PlayerPrefs.GetInt(StilAnahtar, 0), 0, 1);
            set
            {
                int v = Mathf.Clamp(value, 0, 1);
                if (v == Stil) return;
                PlayerPrefs.SetInt(StilAnahtar, v);
                PlayerPrefs.Save();
                Sifirla();
                surum++;
            }
        }

        /// <summary>Stil her değiştiğinde artar (garajı gösteren ekranlar kurulduklarındaki değerle karşılaştırır).</summary>
        public static int Surum => surum;

        /// <summary>Garaj dosyalarının (garaj, garaj_bulanik, garaj_floresan, garaj_isik_*, garaj_katman_*, garaj_yerlesim) Resources
        /// ön eki: toon seçili VE Resources/UI/AnaMenuToon/garaj varsa o klasör, yoksa orijinal. Logo, arka plan gibi garajla ilgisiz
        /// dosyalar hep orijinal klasördedir (AnaMenuGorselleri).</summary>
        public static string Onek { get { Ara(); return onek; } }

        /// <summary>Şu an toon render gösteriliyor (seçili ve dosyaları var). Fırça filtresi buna göre ayarlanır (UiAnaMenuFirca.cs).</summary>
        public static bool ToonEtkin { get { Ara(); return toon; } }

        /// <summary>Toon render üretilmiş mi (Resources/UI/AnaMenuToon/garaj var mı; editör menüsü bilgi için sorar).</summary>
        public static bool ToonVar => Resources.Load<Texture2D>(ToonOnek + "garaj") != null;

        static bool arandi;
        static Texture2D sahne, bulanik, floresanSonuk;
        static AnaMenuGarajYerlesim yerlesim;
        static readonly Dictionary<string, Texture2D> katmanlar = new Dictionary<string, Texture2D>();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi() { Sifirla(); }

        /// <summary>Önbelleği bırakır (oyun başı ve stil değişimi): dokular bir sonraki istekte seçili stilin klasöründen yüklenir.</summary>
        static void Sifirla()
        {
            arandi = false; sahne = null; bulanik = null; floresanSonuk = null; yerlesim = null;
            onek = OrijinalOnek; toon = false;
            katmanlar.Clear(); isikYamalari.Clear();
            icHaritalar.Clear(); farMaske = null; farMaskeArandi = false;
        }

        static void Ara()
        {
            if (arandi) return;
            arandi = true;
            onek = OrijinalOnek;
            toon = false;
            if (!Kullan) return;
            if (Stil == 1)
            {
                // toon seçili: sahnesi varsa bütün garaj dosyaları o klasörden; yoksa (henüz üretilmedi) sessizce orijinal
                sahne = Resources.Load<Texture2D>(ToonOnek + "garaj");
                if (sahne != null) { onek = ToonOnek; toon = true; }
            }
            if (sahne == null) sahne = Resources.Load<Texture2D>(OrijinalOnek + "garaj");
            if (sahne == null) return;   // henüz render edilmedi: sessizce eski görünüm
            bulanik = Resources.Load<Texture2D>(onek + "garaj_bulanik");
            floresanSonuk = Resources.Load<Texture2D>(onek + "garaj_floresan");
            yerlesim = AnaMenuGarajYerlesim.Yukle();   // onek belli (Yukle, Onek üzerinden okur; arandi = true: yeniden girmez)
        }

        /// <summary>Ana menü garajla kurulacak mı: anahtar açık, garaj.png ve ana menü stili (AnaMenu.uss) var.</summary>
        public static bool Aktif { get { Ara(); return sahne != null && AnaMenuGorselleri.Stil != null; } }
        public static Texture2D Sahne { get { Ara(); return sahne; } }
        /// <summary>Sahnenin bulanık, karartılmış kopyası (Kayıtlı oyunlar ve Ayarlar'ın arka planı). Yoksa null.</summary>
        public static Texture2D Bulanik { get { Ara(); return bulanik; } }
        /// <summary>Floresan sönükken onun yaktığı bölge (yoksa null: kırpışma yalnız parıltıyla).</summary>
        public static Texture2D FloresanSonuk { get { Ara(); return floresanSonuk; } }
        public static AnaMenuGarajYerlesim Yerlesim { get { Ara(); return yerlesim; } }

        static readonly Dictionary<string, Texture2D> isikYamalari = new Dictionary<string, Texture2D>();

        /// <summary>Resources/UI/AnaMenu/garaj_isik_&lt;kod&gt;.png (gün dönemi / hava yaması; yoksa null).</summary>
        public static Texture2D IsikYamasi(string kod)
        {
            if (string.IsNullOrEmpty(kod)) return null;
            if (isikYamalari.TryGetValue(kod, out var t)) return t;
            t = Resources.Load<Texture2D>(Onek + "garaj_isik_" + kod);
            isikYamalari[kod] = t;
            return t;
        }

        static readonly Dictionary<string, Texture2D> icHaritalar = new Dictionary<string, Texture2D>();

        /// <summary>
        /// u400 (kullanıcı: "akşam olunca ortam ışıkları gerçekçi olmuyor"): iç lambaların ışık haritası, garaj_ic_&lt;ad&gt;.png
        /// (ad: "sicak" = lamba havuzları ve haleleri, "koyu" = lambalardan uzak köşeler; beyaz + alfa, rengi arayüz boyar).
        /// Tools/ana_menu_garaj_isik_haritalari.py üretir; yalnız toon klasöründe var (orijinal render'da null: katman kurulmaz).
        /// </summary>
        public static Texture2D IcHarita(string ad)
        {
            if (string.IsNullOrEmpty(ad)) return null;
            if (icHaritalar.TryGetValue(ad, out var t)) return t;
            t = Resources.Load<Texture2D>(Onek + "garaj_ic_" + ad);   // dil:yok
            icHaritalar[ad] = t;
            return t;
        }

        static Texture2D farMaske;
        static bool farMaskeArandi;

        /// <summary>
        /// u400: geçen arabanın far ışığının düşebileceği yer (boş zemin + kepenk aralığı; beyaz + alfa). İki stil de aynı
        /// dosyayı kullanır (aynı kamera): Resources/UI/AnaMenu/garaj_far_maske.png (Tools/ana_menu_garaj_isik_haritalari.py).
        /// Yoksa null: far ışığı çizilmez (eşyaların üstüne boyanmasın).
        /// </summary>
        public static Texture2D FarMaske
        {
            get
            {
                if (!farMaskeArandi) { farMaskeArandi = true; farMaske = Resources.Load<Texture2D>(OrijinalOnek + "garaj_far_maske"); }   // dil:yok
                return farMaske;
            }
        }

        static Texture2D pus;

        /// <summary>Beyaz, kenara doğru sönen yumuşak leke (pus ve şimşek; rengi koddan boyanır). Bir kez üretilir.</summary>
        public static Texture2D Pus
        {
            get
            {
                if (pus != null) return pus;
                const int n = 64;
                pus = new Texture2D(n, n, TextureFormat.RGBA32, false)
                {
                    name = "AnaMenu_pus",   // dil:yok
                    wrapMode = TextureWrapMode.Clamp,
                    filterMode = FilterMode.Bilinear,
                    hideFlags = HideFlags.DontSave,
                };
                var px = new Color32[n * n];
                float r = (n - 1) * 0.5f;
                for (int y = 0; y < n; y++)
                    for (int x = 0; x < n; x++)
                    {
                        float dx = (x - r) / r, dy = (y - r) / r;
                        float a = Mathf.Clamp01(1f - Mathf.Sqrt(dx * dx + dy * dy));
                        a = a * a * (3f - 2f * a);
                        px[y * n + x] = new Color32(255, 255, 255, (byte)Mathf.RoundToInt(a * 255f));
                    }
                pus.SetPixels32(px);
                pus.Apply(false, true);
                return pus;
            }
        }

        /// <summary>Resources/UI/AnaMenu/garaj_katman_&lt;kod&gt;.png (yoksa null: o katman çizilmez).</summary>
        public static Texture2D Katman(string kod)
        {
            if (string.IsNullOrEmpty(kod)) return null;
            if (katmanlar.TryGetValue(kod, out var t)) return t;
            t = Resources.Load<Texture2D>(Onek + "garaj_katman_" + kod);
            katmanlar[kod] = t;
            return t;
        }
    }

    /// <summary>
    /// Ana menünün garaj görünümü (UiAnaMenu.cs çağırır; yalnız <see cref="AnaMenuGaraj.Aktif"/> iken):
    ///  • Sahne ekranı "cover" kaplar (tuval; yeri ve boyu AmgOlcekle'den), şirket rengi katmanları tuvalin içinde yüzdeyle.
    ///  • Canlılık (AmgCanlandir, menü açıkken her ~33 ms): sahnede çok yavaş yakınlaşma; ortadaki floresan menü açılınca
    ///    kırpışarak yanar, sonra arada bir kısa kırpışır (garaj_floresan.png'nin saydamlığı + tüpte serin parıltı); kepenk
    ///    aralığından giren akşam güneşi yavaşça "nefes alır" (bulut geçiyor gibi) ve hüzmede toz taneleri süzülür (UiToz).
    ///  • Menü paneli, ipucu ve son oyun kartı kurulum ekranı / ödül duvarıyla aynı koyu sıcak cam ve pirinç kenarla
    ///    (AnaMenu.uss > "am-garaj"). Düğmeler, işlevleri ve sıraları değişmez.
    /// </summary>
    public partial class GameUI
    {
        /// <summary>Ana menü bu kurulumda garaj arka planıyla kuruldu (AnaMenuKur belirler).</summary>
        bool amGaraj;
        VisualElement amgFiltreKap, amgTuval, amgFlYama, amgFlParilti, amgKapiParilti, amgTozKap;
        /// <summary>Toon: okunması gereken yazıların (çanta / mont yazısı, tabela, saat, takvim, LCD, tahta başlıkları) FİLTRESİZ
        /// tuvali: fırça filtresinin dışında, ekran boyundaki ayrı bir kırpan kapta (amgYaziKap), amgTuval'le aynı yer, boy ve ölçekte
        /// (AmgOlcekle / AmgCanlandir ikisini birlikte yazar). Filtre küçük yazıları dişleyip okunmaz yapıyordu. Klasikte amgTuval'in kendisi.</summary>
        VisualElement amgYaziKap, amgYaziTuval;
        readonly List<VisualElement> amgKatmanEl = new List<VisualElement>();
        readonly List<int> amgKatmanRenk = new List<int>();
        readonly List<VisualElement> amgToz = new List<VisualElement>();
        AnaMenuGarajYerlesim amgYer;
        Texture2D amgDoku;
        Color amgSonAna, amgSonIkinci;
        bool amgBoyandi;
        float amgYanmaBas, amgDipBas = -10f, amgDipSonraki, amgFlYazilan = -1f;
        System.Random amgRastgele;
        UiToz.Isik amgTozIsik;
        /// <summary>Basılı armadaki simge / harf: dış (döndür) > orta (ölçekle) > iç (döndür) > simge (UiArma.KurSimge; kurulumdaki KsArmaEl gibi).</summary>
        class AmgArmaEl { public AmgArma a; public VisualElement dis, orta, ic, simge; }
        readonly List<AmgArmaEl> amgArmalar = new List<AmgArmaEl>();
        /// <summary>Sahneye en son yazılan arma (simge, desen, renkler, ad): değişince tabela logosu ve basılı armalar yeniden boyanır.</summary>
        ArmaVeri amgSonArma;
        /// <summary>Kumaşa basılı şirket adları (çanta, mont; kurulumdaki KsYaziEl ve yöntemleri) ve en son yazılan ad.</summary>
        readonly List<KsYaziEl> amgYazilar = new List<KsYaziEl>();
        string amgYaziAd;
        /// <summary>Kayıt yoksa tabelaya, çantaya ve monta yazılan ad (oyunun adı; armada baş harfi "O", renkler varsayılan turuncu / krem).</summary>
        const string AmgVarsayilanAd = "Order Please";   // dil:yok
        /// <summary>Tabeladaki bir öğe (logo ya da tek harf): dış (döndür) > orta (ölçekle) > iç (döndür; logoda çerçeve) > harf (logoda yerine arma: UiArma.Kur).</summary>
        class AmgKutuEl { public VisualElement dis, orta, ic, arma; public Label harf; }
        AmgKutuEl amgTabLogo;
        readonly List<AmgKutuEl> amgTabHarfler = new List<AmgKutuEl>();
        string amgTabAd;
        float amgDg, amgDy;
        /// <summary>
        /// Duvar saatinin arayüzde çizilen ibreleri (kurulumdaki "saat" gibi: UiKurulumEtkilesim.cs > KeSaatYaz; AnaMenu.uss
        /// "am-saat-"): dış (döndür) > orta (ölçekle) > iç (döndür) > kadran (kare; ibreler kadranın yüzdesiyle) kadranın resimdeki
        /// paralelkenarına oturur (KsEgikYerles). ibre / golge: [0] akrep, [1] yelkovan, [2] saniye. sonSn: en son yazılan saniye.
        /// </summary>
        class AmgSaatEl { public AmgSaat a; public VisualElement dis, orta, ic, kadran; public VisualElement[] ibre, golge; public int sonSn = -1; }
        AmgSaatEl amgSaat;
        /// <summary>Duvar takvimi (gerçek tarih; UiAnaMenuTakvim.cs) ve montta şirket adının altındaki küçük sabit satır (yazilar > mont_alt).</summary>
        AmgTakvimEl amgTakvim;
        readonly List<KsYaziEl> amgAltYazilar = new List<KsYaziEl>();

        // Işık hüzmeleri çok patlıyordu: hüzmedeki toz taneleri azaldı (34 → 22) ve soldu (AmgTozKis), kepenk aralığındaki sıcak
        // parıltı yarıya indi (AmgKapiParilti*; eski değerler 0,10 + 0,16 n ve şimşekte 0,35). Render tarafı: ana_menu_garaj.py.
        const int AmgTozAdet = 22;
        const float AmgTozKis = 0.55f, AmgKapiPariltiTaban = 0.05f, AmgKapiPariltiNefes = 0.08f, AmgKapiPariltiSimsek = 0.22f;
        static readonly Color AmgVarsayilanAna = new Color(0.94f, 0.48f, 0.10f), AmgVarsayilanIkinci = new Color(1f, 0.95f, 0.85f);
        // Floresanın yanması: [an, an) aralıklarında parlaklık (starter birkaç kez çakar), sonra 0,35 sn'de tam parlaklığa ısınır
        static readonly float[] amgYanmaAn = { 0f, 0.08f, 0.20f, 0.26f, 0.40f, 0.47f, 0.56f };
        static readonly float[] amgYanmaSev = { 0.75f, 0.0f, 0.9f, 0.12f, 0.7f, 0.3f };

        static void AmgYuzde(VisualElement e, float x0, float y0, float x1, float y1)
        {
            e.style.left = Length.Percent(x0 * 100f);
            e.style.top = Length.Percent(y0 * 100f);
            e.style.width = Length.Percent((x1 - x0) * 100f);
            e.style.height = Length.Percent((y1 - y0) * 100f);
        }

        /// <summary>Alanı merkezinden genişletip (gx, gy kat) yüzdeyle yerleştirir (parıltılar alanın dışına taşsın).</summary>
        static void AmgYuzdeGenis(VisualElement e, AmgAlan a, float gx, float gy)
        {
            float cx = (a.x0 + a.x1) * 0.5f, cy = (a.y0 + a.y1) * 0.5f;
            float w = (a.x1 - a.x0) * gx * 0.5f, h = (a.y1 - a.y0) * gy * 0.5f;
            AmgYuzde(e, cx - w, cy - h, cx + w, cy + h);
        }

        /// <summary>AnaMenuKur'dan (amGaraj iken): sahne tuvali, katmanlar, floresan yaması ve parıltıları, toz. kok: ana menü kökü.</summary>
        void AmgKur(VisualElement kok)
        {
            amgDoku = AnaMenuGaraj.Sahne;
            amgYer = AnaMenuGaraj.Yerlesim ?? AnaMenuGarajYerlesim.Yukle();
            amgKatmanEl.Clear();
            amgKatmanRenk.Clear();
            amgToz.Clear();
            amgArmalar.Clear();
            amgYazilar.Clear();
            amgAltYazilar.Clear();
            amgTakvim = null;
            amgYaziAd = null;
            amgBoyandi = false;
            amgFlYama = amgFlParilti = amgKapiParilti = amgTozKap = null;
            kok.style.backgroundColor = new Color(0.047f, 0.035f, 0.027f);   // sahne yerleşene kadar garajın loş tonu

            // fırça filtresi ekran boyundaki bu kaba takılır (tuval ekrandan büyük ve kaydırılmış: filtre doğrudan tuvale takılınca
            // altta filtresiz, gece yamasız bir şerit kalıyordu)
            amgFiltreKap = U.Gecirgen(kok, "am-garaj-filtrekap");
            amgFiltreKap.style.position = Position.Absolute;
            amgFiltreKap.style.left = 0; amgFiltreKap.style.top = 0; amgFiltreKap.style.right = 0; amgFiltreKap.style.bottom = 0;
            amgFiltreKap.style.overflow = Overflow.Hidden;
            amgTuval = U.Gecirgen(amgFiltreKap, "am-garaj-tuval");
            amfTakili = false;   // u245: fırça filtresi yeni tuvale yeniden takılır
            amgTuval.style.backgroundImage = new StyleBackground(amgDoku);
            amgYaziKap = null;
            amgYaziTuval = amgTuval;
            if (AnaMenuGaraj.ToonEtkin)
            {
                // toon: yazılar filtre kabının hemen üstündeki ikinci (filtresiz) kapta; tuvalin yerini ve ölçeğini aynen alır
                amgYaziKap = U.Gecirgen(kok, "am-garaj-yazikap");
                amgYaziKap.style.position = Position.Absolute;
                amgYaziKap.style.left = 0; amgYaziKap.style.top = 0; amgYaziKap.style.right = 0; amgYaziKap.style.bottom = 0;
                amgYaziKap.style.overflow = Overflow.Hidden;
                amgYaziTuval = U.Gecirgen(amgYaziKap, "am-garaj-tuval");   // aynı sınıf: konum ve dönüşüm noktası tuvalle aynı (zemin resmi yok)
            }
            AmgIsikKur();   // gün dönemi / hava yamaları (tabanın hemen üstünde, katmanların altında)
            foreach (var k in amgYer.katmanlar)
            {
                if (k == null || k.x1 <= k.x0 || k.y1 <= k.y0) continue;
                var kd = AnaMenuGaraj.Katman(k.kod);
                if (kd == null) continue;
                var e = U.Gecirgen(amgTuval, "am-garaj-katman");
                e.style.backgroundImage = new StyleBackground(kd);
                AmgYuzde(e, k.x0, k.y0, k.x1, k.y1);
                amgKatmanEl.Add(e);
                amgKatmanRenk.Add(k.renk == 1 ? 1 : 0);
            }
            // Şirketin adı çantaya ve monta basılı (yer, perspektif ve yazı boyu KsYaziYerles'te; ad ve renk AmgRenkYaz'da)
            foreach (var a in amgYer.yazilar)
            {
                var k = KsYaziKur(amgYaziTuval, a, "am-garaj-yazi");   // toon: filtresiz kapta (net)
                if (k == null) continue;
                if (AmgMontAltMi(a)) amgAltYazilar.Add(k);   // montta adın altındaki küçük sabit satır (şirket adı yazılmaz)
                else amgYazilar.Add(k);
            }
            KsYaziMetin(amgAltYazilar, AmgMontAltMetin);
            // Çantanın ve montun armalarına armanın simgesi / şirketin harfi (yer ve perspektif AmgArmaYerles'te; simge ve renk AmgRenkYaz'da)
            foreach (var a in amgYer.armalar)
            {
                if (a == null || (Mathf.Abs(a.ux) + Mathf.Abs(a.uy)) < 1e-5f || (Mathf.Abs(a.vx) + Mathf.Abs(a.vy)) < 1e-5f) continue;
                var k = new AmgArmaEl { a = a, dis = U.Gecirgen(amgTuval, "am-garaj-arma") };
                k.orta = U.Gecirgen(k.dis, "am-garaj-arma-orta");
                k.ic = U.Gecirgen(k.orta, "am-garaj-arma-ic");
                k.simge = UiArma.KurSimge(k.ic, "am-garaj-arma-simge");
                k.simge.pickingMode = PickingMode.Ignore;
                amgArmalar.Add(k);
            }
            // u225: kurulumdaki tabela (sağ yan duvar): son oyunun logosu ve adı, perspektifle (AmgTabelaYerles)
            amgTabLogo = null;
            amgTabHarfler.Clear();
            amgTabAd = null;
            if (amgYer.tabela != null && amgYer.tabela.Gecerli)
            {
                // logo: ince ikincil renk çerçeve (iç) içinde tam arma (zemin + desen + simge / harf; UiArma); harf etiketi kullanılmaz
                amgTabLogo = AmgKutuKur("am-garaj-tabela-logo");
                amgTabLogo.harf.RemoveFromHierarchy();
                amgTabLogo.arma = UiArma.Kur(amgTabLogo.ic, "am-garaj-tabela-arma");
                amgTabLogo.arma.pickingMode = PickingMode.Ignore;
            }
            amgSaat = AmgSaatKur(amgYaziTuval, amgYer.saat);   // duvar saatinin ibreleri (gerçek saat; AmgCanlandir'da)
            // Kepenk aralığından giren akşam güneşi: sıcak, yumuşak parıltı (saydamlığı yavaşça değişir)
            amgKapiParilti = U.Gecirgen(amgTuval, "am-garaj-parilti", "kapi");
            amgKapiParilti.style.backgroundImage = new StyleBackground(AnaMenuGorselleri.Parilti);
            AmgYuzdeGenis(amgKapiParilti, amgYer.kapi, 1.5f, 1.7f);
            AmgHavaKur();   // pus, şimşek, kar, savrulanlar, yağmur, içeri savrulanlar
            // Floresan: sönük yama (yanıkken saydam) ve tüpün serin parıltısı
            var sonuk = AnaMenuGaraj.FloresanSonuk;
            if (sonuk != null && amgYer.floresan.Gecerli)
            {
                amgFlYama = U.Gecirgen(amgTuval, "am-garaj-yama");
                amgFlYama.style.backgroundImage = new StyleBackground(sonuk);
                AmgYuzde(amgFlYama, amgYer.floresan.x0, amgYer.floresan.y0, amgYer.floresan.x1, amgYer.floresan.y1);
            }
            // Duvar takvimi (gerçek tarih; UiAnaMenuTakvim.cs). Floresanın sönük yamasından SONRA: yamanın yumuşak sol kenarı takvim
            // sayfasının sağ şeridine biner (render'daki boş kâğıt), altında kalırsa son sütunların rakamları solar.
            amgTakvim = AmgTakvimKur(amgYaziTuval, amgYer.takvim);   // toon: filtresiz kapta (rakamlar net)
            ameDurum = AmeKur(amgYaziTuval, amgYer);   // güç istasyonunun LCD'si, sayaç, tahta başlıkları (UiAnaMenuEsya.cs)
            amgFlParilti = U.Gecirgen(amgTuval, "am-garaj-parilti", "floresan");
            amgFlParilti.style.backgroundImage = new StyleBackground(AnaMenuGorselleri.Parilti);
            AmgYuzdeGenis(amgFlParilti, amgYer.floresanTup, 1.35f, 9f);
            // Hüzmede süzülen toz (kurulum ekranındaki ve ödül duvarındaki kod: UiToz)
            var h = amgYer.huzme;
            amgTozKap = U.Gecirgen(amgTuval, "am-garaj-toz");
            AmgYuzde(amgTozKap, h.x0, h.y0, h.x1, h.y1);
            UiToz.Kur(amgTozKap, amgToz, AmgTozAdet, "am-garaj-toz-tane");
            float oran = amgYer.yukseklik / (float)Mathf.Max(1, amgYer.genislik);
            amgTozIsik = (x, y) =>
            {
                // tanenin resimdeki yeri → hüzmenin eksenine (ab) uzaklık (resim genişliği biriminde)
                float ix = h.x0 + x * (h.x1 - h.x0), iy = h.y0 + y * (h.y1 - h.y0);
                float dx = h.bx - h.ax, dy = (h.by - h.ay) * oran;
                float px = ix - h.ax, py = (iy - h.ay) * oran;
                float l2 = dx * dx + dy * dy;
                float s = l2 > 1e-6f ? Mathf.Clamp01((px * dx + py * dy) / l2) : 0f;
                float ex = px - s * dx, ey = py - s * dy;
                float k = Mathf.Clamp01(1f - Mathf.Sqrt(ex * ex + ey * ey) / Mathf.Max(1e-4f, h.genislik));
                return k * k * Mathf.Lerp(1f, 0.4f, s);   // kepenge yakın parlak, zemine doğru söner
            };

            AmcKur();   // odanın tamamındaki canlılık (UiAnaMenuCanli.cs); tozun üstünde
            AmdKur();   // camda yağmur / kar, telefon bildirimi, geçen arabanın farları (UiAnaMenuDetay.cs)
            AmoKur(kok);   // tıklanabilir eşyalar: teker, zil, mont, çanta, tabela, saat, kepenk (UiAnaMenuEtkilesim.cs)
            AmgIcIsikKur();   // u400: toon akşam / gece iç lambaların sıcak ışığı ve koyu köşeler (eşya katmanları kurulduktan sonra)
            amgRastgele = new System.Random();
            float simdi = Time.unscaledTime;
            amgYanmaBas = simdi + 0.5f;   // menü açılınca floresan kırpışarak yanar
            amgDipBas = -10f;
            amgDipSonraki = amgYanmaBas + 10f + (float)amgRastgele.NextDouble() * 10f;
            amgFlYazilan = -1f;
        }

        /// <summary>Sahneyi ekrana "cover" serer (oran korunur, taşan kısım hizaX / hizaY'ye göre kırpılır). Ekran boyu değişince.</summary>
        void AmgOlcekle()
        {
            if (!amGaraj || amMenu == null || amgTuval == null || amgDoku == null || amgYer == null) return;
            float g = amMenu.layout.width, y = amMenu.layout.height;
            if (float.IsNaN(g) || float.IsNaN(y) || g < 1f || y < 1f) return;
            float dg0 = Mathf.Max(1, amgDoku.width), dy0 = Mathf.Max(1, amgDoku.height);
            float s = Mathf.Max(g / dg0, y / dy0);
            float dg = dg0 * s, dy = dy0 * s;
            amgTuval.style.left = -(dg - g) * amgYer.hizaX;
            amgTuval.style.top = -(dy - y) * amgYer.hizaY;
            amgTuval.style.width = dg;
            amgTuval.style.height = dy;
            if (amgYaziTuval != null && amgYaziTuval != amgTuval)
            {
                amgYaziTuval.style.left = amgTuval.style.left;
                amgYaziTuval.style.top = amgTuval.style.top;
                amgYaziTuval.style.width = dg;
                amgYaziTuval.style.height = dy;
            }
            amgDg = dg;
            amgDy = dy;
            AmgArmaYerles(dg, dy);
            KsYaziYerles(amgYazilar, dg, dy, amgYaziAd);
            KsYaziYerles(amgAltYazilar, dg, dy, AmgMontAltMetin);
            AmgTabelaYerles();
            AmgSaatYerles(amgSaat, dg, dy);
            AmgTakvimYerles(amgTakvim, dg, dy);
            AmeYerles(ameDurum, dg, dy);
            AmcYerles();
            AmdYerles();
            AmoYerles();
        }

        // ------------------------------------------------------------------ duvar saati (ibreleri arayüz çizer; durumsuz: yükleme perdesi de kullanır)

        /// <summary>
        /// Saatin ibrelerini kurar (tuvalde; yeri AmgSaatYerles'te, açıları AmgSaatYaz'da). Yerleşimde saat yoksa (eski render:
        /// ibreler resmin içinde) null. Öğeler kurulumdakiyle aynı: ibrelerin kadrana düşen gölgesi, akrep, yelkovan, saniye
        /// (ucu yuvarlak), göbekler; renkler kadranın ışığıyla çarpılır (garaj loş).
        /// </summary>
        static AmgSaatEl AmgSaatKur(VisualElement tuval, AmgSaat a)
        {
            if (tuval == null || a == null || !a.Gecerli) return null;
            var k = new AmgSaatEl { a = a, dis = U.Gecirgen(tuval, "am-garaj-arma") };
            k.orta = U.Gecirgen(k.dis, "am-garaj-arma-orta");
            k.ic = U.Gecirgen(k.orta, "am-garaj-arma-ic");
            k.kadran = U.Gecirgen(k.ic, "am-saat-kadran");
            var golge = U.Gecirgen(k.kadran, "am-saat-golge");
            k.golge = AmgSaatIbreler(golge);
            k.ibre = AmgSaatIbreler(k.kadran);
            var gobek = U.Gecirgen(k.kadran, "am-saat-gobek");
            var gobekSn = U.Gecirgen(k.kadran, "am-saat-gobek", "saniye");
            Color isik = new Color(Mathf.Clamp01(a.r), Mathf.Clamp01(a.g), Mathf.Clamp01(a.b), 1f);
            Color siyah = new Color(20f / 255f, 21f / 255f, 24f / 255f, 1f) * isik, kirmizi = new Color(200f / 255f, 40f / 255f, 30f / 255f, 1f) * isik;
            siyah.a = 1f;
            kirmizi.a = 1f;
            k.ibre[0].style.backgroundColor = siyah;
            k.ibre[1].style.backgroundColor = siyah;
            k.ibre[2].style.backgroundColor = kirmizi;
            foreach (var c in k.ibre[2].Children()) c.style.backgroundColor = kirmizi;   // saniyenin yuvarlak ucu
            gobek.style.backgroundColor = siyah;
            gobekSn.style.backgroundColor = kirmizi;
            k.dis.style.display = DisplayStyle.None;   // yeri belli olana kadar
            return k;
        }

        /// <summary>Akrep, yelkovan, saniye (ucu yuvarlak; en üstte): kurulumdaki KeIbreler ile aynı sıra.</summary>
        static VisualElement[] AmgSaatIbreler(VisualElement ust)
        {
            var saniye = U.Gecirgen(ust, "am-saat-ibre", "saniye");
            U.Gecirgen(saniye, "am-saat-ucu");
            var dizi = new[] { U.Gecirgen(ust, "am-saat-ibre", "akrep"), U.Gecirgen(ust, "am-saat-ibre", "yelkovan"), saniye };
            saniye.BringToFront();
            return dizi;
        }

        /// <summary>Kadranı (yerel kare L x L px) resimdeki paralelkenarına oturtur (basılı armalar gibi: KsEgikYerles). dg, dy: tuvalin boyu (px).</summary>
        static void AmgSaatYerles(AmgSaatEl k, float dg, float dy)
        {
            if (k == null || dg < 1f || dy < 1f) return;
            var a = k.a;
            float ux = 2f * a.ux * dg, uy = 2f * a.uy * dy, vx = 2f * a.vx * dg, vy = 2f * a.vy * dy;
            float L = Mathf.Max(1f, Mathf.Sqrt(ux * ux + uy * uy));
            KsEgikYerles(k.dis, k.orta, k.ic, a.cx * dg, a.cy * dy, L, L, ux, uy, vx, vy);
            // Garajdaki saat ekranda küçük (~90 px): yüzdelik genişlikler bir pikselin altına düşüp saniye ibresi kayboluyordu.
            // İbrelere en az piksel kalınlığı ver (ortada kalsın diye left de yeniden hesaplanır); ucun yuvarlağı ibreyle büyümesin.
            float[] yuzde = { 2.8f, 2.1f, 0.6f }, enAz = { 3.2f, 2.4f, 1.6f };
            for (int i = 0; i < 3; i++)
            {
                float w = Mathf.Max(yuzde[i] * L / 100f, enAz[i]);
                float sol = 50f - w / L * 50f;
                foreach (var dizi in new[] { k.ibre, k.golge })
                {
                    dizi[i].style.width = new Length(w, LengthUnit.Pixel);
                    dizi[i].style.left = new Length(sol, LengthUnit.Percent);
                }
            }
            float ucCap = Mathf.Max(6f * L / 100f, 4.5f), ucOran = ucCap / Mathf.Max(yuzde[2] * L / 100f, enAz[2]) * 100f;
            foreach (var dizi in new[] { k.ibre, k.golge })
                foreach (var c in dizi[2].Children())
                {
                    c.style.width = new Length(ucOran, LengthUnit.Percent);
                    c.style.left = new Length(50f - ucOran / 2f, LengthUnit.Percent);
                }
            k.dis.style.display = DisplayStyle.Flex;
            AmgSaatYaz(k);
        }

        /// <summary>
        /// İbreleri gerçek saate çevirir (kurulumdaki KeSaatYaz'ın hesabı: yelkovan ve akrep saniyeyle birlikte ilerler, saniye
        /// atar). Her kare çağrılabilir: saniye değişmediyse dokunmaz.
        /// </summary>
        static void AmgSaatYaz(AmgSaatEl k)
        {
            if (k == null) return;
            var t = DateTime.Now;
            if (t.Second == k.sonSn) return;
            k.sonSn = t.Second;
            float dk = t.Minute + t.Second / 60f;
            float yel = dk * 6f, akr = ((t.Hour % 12) + dk / 60f) * 30f, sn = t.Second * 6f;
            float[] acilar = { akr, yel, sn };
            for (int i = 0; i < 3; i++)
            {
                var r = new Rotate(new Angle(acilar[i], AngleUnit.Degree));
                k.ibre[i].style.rotate = r;
                k.golge[i].style.rotate = r;
            }
        }

        /// <summary>Tuvalde perspektifle yerleştirilecek boş öğe (dış > orta > iç > harf); iç'e ek sınıf verilebilir.</summary>
        AmgKutuEl AmgKutuKur(string icSinif = null) => AmgKutuKur(amgYaziTuval ?? amgTuval, icSinif);   // tabela: toon'da filtresiz kapta

        /// <summary>AmgKutuKur'un tuvali dışarıdan alan hâli (yükleme perdesindeki garaj da kullanır: UiYuklemeGaraj.cs).</summary>
        static AmgKutuEl AmgKutuKur(VisualElement tuval, string icSinif)
        {
            var k = new AmgKutuEl { dis = U.Gecirgen(tuval, "am-garaj-arma") };
            k.orta = U.Gecirgen(k.dis, "am-garaj-arma-orta");
            k.ic = U.Gecirgen(k.orta, "am-garaj-arma-ic", icSinif);
            k.harf = U.Kalin(k.ic, "", "am-garaj-arma-harf");
            k.harf.style.whiteSpace = WhiteSpace.NoWrap;
            return k;
        }

        /// <summary>
        /// Birim kareyi (s, t ∈ 0–1; (0,0) a sol üst, (1,0) b, (1,1) c, (0,1) d) tabelanın resimdeki dörtgenine götüren homografi
        /// (0–1 resim koordinatı).
        /// </summary>
        static Vector2 AmgHomografi(AmgTabela T, float s, float t)
        {
            float x0 = T.ax, y0 = T.ay, x1 = T.bx, y1 = T.by, x2 = T.cx, y2 = T.cy, x3 = T.dx, y3 = T.dy;
            float sx = x0 - x1 + x2 - x3, sy = y0 - y1 + y2 - y3;
            float a11, a21, a31, a12, a22, a32, g = 0f, h = 0f;
            if (Mathf.Abs(sx) < 1e-7f && Mathf.Abs(sy) < 1e-7f)
            {
                a11 = x1 - x0; a21 = x3 - x0; a31 = x0;
                a12 = y1 - y0; a22 = y3 - y0; a32 = y0;
            }
            else
            {
                float dx1 = x1 - x2, dx2 = x3 - x2, dy1 = y1 - y2, dy2 = y3 - y2;
                float pay = dx1 * dy2 - dx2 * dy1;
                if (Mathf.Abs(pay) < 1e-9f) pay = 1e-9f;
                g = (sx * dy2 - dx2 * sy) / pay;
                h = (dx1 * sy - sx * dy1) / pay;
                a11 = x1 - x0 + g * x1; a21 = x3 - x0 + h * x3; a31 = x0;
                a12 = y1 - y0 + g * y1; a22 = y3 - y0 + h * y3; a32 = y0;
            }
            float w = g * s + h * t + 1f;
            if (Mathf.Abs(w) < 1e-6f) w = 1e-6f;
            return new Vector2((a11 * s + a21 * t + a31) / w, (a12 * s + a22 * t + a32) / w);
        }

        /// <summary>
        /// Öğeyi tabelanın yüzeyinde (s, t) merkezli, kenarı q (tabela boyu = 1 birim) olan kareye oturtur: karenin resimdeki
        /// paralelkenarı (o noktadaki yerel türev) arma gibi döndür · ölçekle · döndür'e ayrılır. Döner: karenin ekrandaki eni (px).
        /// amgDg, amgDy: tuvalin boyu (px).
        /// </summary>
        static float AmgKutuYerles(AmgKutuEl k, AmgTabela T, float s, float t, float q, float amgDg, float amgDy)
        {
            float W = Mathf.Max(0.5f, T.oran);
            Vector2 p = AmgHomografi(T, s, t);
            Vector2 sol = AmgHomografi(T, s - q * 0.5f / W, t), sag = AmgHomografi(T, s + q * 0.5f / W, t);
            Vector2 ust = AmgHomografi(T, s, t - q * 0.5f), alt = AmgHomografi(T, s, t + q * 0.5f);
            float ux = (sag.x - sol.x) * amgDg, uy = (sag.y - sol.y) * amgDy, vx = (alt.x - ust.x) * amgDg, vy = (alt.y - ust.y) * amgDy;
            float L = Mathf.Max(1f, Mathf.Sqrt(ux * ux + uy * uy));
            float m00 = ux / L, m01 = vx / L, m10 = uy / L, m11 = vy / L;
            float e = (m00 + m11) * 0.5f, f = (m00 - m11) * 0.5f, g = (m10 + m01) * 0.5f, h = (m10 - m01) * 0.5f;
            float qq = Mathf.Sqrt(e * e + h * h), rr = Mathf.Sqrt(f * f + g * g);
            float a1 = Mathf.Atan2(g, f), a2 = Mathf.Atan2(h, e);
            float teta = (a2 + a1) * 0.5f, fi = (a2 - a1) * 0.5f;
            k.dis.style.left = p.x * amgDg - L * 0.5f;
            k.dis.style.top = p.y * amgDy - L * 0.5f;
            k.dis.style.width = L;
            k.dis.style.height = L;
            k.dis.style.rotate = new Rotate(new Angle(teta * Mathf.Rad2Deg, AngleUnit.Degree));
            k.orta.style.scale = new Scale(new Vector3(qq + rr, qq - rr, 1f));
            k.ic.style.rotate = new Rotate(new Angle(fi * Mathf.Rad2Deg, AngleUnit.Degree));
            return L;
        }

        /// <summary>Harfin yaklaşık eni (yazı boyunun oranı; Inter SemiBold'a yakın): dar, geniş, büyük, boşluk, diğer.</summary>
        static float AmgHarfEni(char c)
        {
            if (c == ' ') return 0.28f;
            if ("iIl.,'!|:;jtfr1".IndexOf(c) >= 0) return 0.32f;
            if ("mwMW".IndexOf(c) >= 0) return 0.86f;
            if (char.IsUpper(c) || char.IsDigit(c)) return 0.66f;
            return 0.56f;
        }

        /// <summary>
        /// Tabeladaki logo ve ad (kurulumdaki KsTabelaBoy ile aynı oranlar: iç en 0.84, logo 0.50 boy, ara 0.14 boy, yazı en çok 0.40
        /// boy; uzun ad küçülür): satır ortalanır, her öğe kendi yerindeki perspektife oturtulur.
        /// </summary>
        void AmgTabelaYerles() => AmgTabelaDiz(amgYer?.tabela, amgTabLogo, amgTabHarfler, amgTabAd, amgDg, amgDy);

        /// <summary>AmgTabelaYerles'in işi (durumsuz; yükleme perdesindeki garaj da kullanır): logo ve harfler tabelanın dörtgenine dizilir. amgDg, amgDy: tuvalin boyu (px).</summary>
        static void AmgTabelaDiz(AmgTabela T, AmgKutuEl amgTabLogo, List<AmgKutuEl> amgTabHarfler, string amgTabAd, float amgDg, float amgDy)
        {
            if (T == null || !T.Gecerli || amgTabLogo == null || amgDg < 1f || amgDy < 1f) return;
            float W = Mathf.Max(0.5f, T.oran);
            string ad = amgTabAd ?? "";
            float ic = W * 0.84f, logo = 0.50f, ara = 0.14f;
            float birim = 0f;
            foreach (char c in ad) birim += AmgHarfEni(c);
            float yazi = Mathf.Min(0.40f, (ic - logo - ara) / Mathf.Max(birim, 5f * 0.62f));
            float toplam = logo + (ad.Length > 0 ? ara + birim * yazi : 0f);
            float x = (W - toplam) * 0.5f;
            float L = AmgKutuYerles(amgTabLogo, T, (x + logo * 0.5f) / W, 0.5f, logo, amgDg, amgDy);
            float yay = L * 0.22f;
            amgTabLogo.ic.style.borderTopLeftRadius = yay;
            amgTabLogo.ic.style.borderTopRightRadius = yay;
            amgTabLogo.ic.style.borderBottomLeftRadius = yay;
            amgTabLogo.ic.style.borderBottomRightRadius = yay;
            float cerceve = Mathf.Max(1f, L * 0.05f);   // ince ikincil renk çerçeve (kurulumdaki KsTabelaBoy gibi); arma içini doldurur
            amgTabLogo.ic.style.borderLeftWidth = cerceve;
            amgTabLogo.ic.style.borderRightWidth = cerceve;
            amgTabLogo.ic.style.borderTopWidth = cerceve;
            amgTabLogo.ic.style.borderBottomWidth = cerceve;
            if (amgTabLogo.arma != null)
            {
                amgTabLogo.arma.style.width = L - 2f * cerceve;
                amgTabLogo.arma.style.height = L - 2f * cerceve;
            }
            x += logo + ara;
            const float kare = 1.3f;   // harf kutusunun kenarı / yazı boyu
            for (int i = 0; i < amgTabHarfler.Count && i < ad.Length; i++)
            {
                float en = AmgHarfEni(ad[i]) * yazi;
                float Lh = AmgKutuYerles(amgTabHarfler[i], T, (x + en * 0.5f) / W, 0.5f, yazi * kare, amgDg, amgDy);
                amgTabHarfler[i].harf.style.fontSize = Lh / kare;
                x += en;
            }
        }

        /// <summary>Tabelanın adı değişti: harf öğelerini yeniden kurar ve yerleştirir.</summary>
        void AmgTabelaAdYaz(string ad)
        {
            if (amgTabLogo == null || ad == amgTabAd) return;
            amgTabAd = ad;
            foreach (var k in amgTabHarfler) k.dis.RemoveFromHierarchy();
            amgTabHarfler.Clear();
            foreach (char c in ad)
            {
                var k = AmgKutuKur();
                U.Metin(k.harf, c.ToString());
                amgTabHarfler.Add(k);
            }
            AmgTabelaYerles();
            amgBoyandi = false;   // yeni harflerin rengi de yazılsın
        }

        /// <summary>
        /// Basılı armalardaki simgeyi armanın perspektifine oturtur (kurulumdaki KsArmaYerles ile aynı yöntem: yerel kare L x L px
        /// armanın resimdeki paralelkenarına gider, KsEgikYerles; simge karenin ortasında). dg, dy: tuvalin boyu (px).
        /// </summary>
        void AmgArmaYerles(float dg, float dy)
        {
            foreach (var k in amgArmalar)
            {
                var a = k.a;
                float ux = 2f * a.ux * dg, uy = 2f * a.uy * dy, vx = 2f * a.vx * dg, vy = 2f * a.vy * dy;
                float L = Mathf.Max(1f, Mathf.Sqrt(ux * ux + uy * uy));
                KsEgikYerles(k.dis, k.orta, k.ic, a.cx * dg, a.cy * dy, L, L, ux, uy, vx, vy);
                k.simge.style.width = L * KsArmaSimgeOran;
                k.simge.style.height = L * KsArmaSimgeOran;
            }
        }

        /// <summary>
        /// Son oyunun arması: simge, desen ve simge rengi kayıttan (SaveData.armaSimge / armaDesen / armaRenk; simge rengi boşsa
        /// ikincil renk), renkler ve ad verilenlerden. Kayıt yoksa harf ("O"), düz zemin, ikincil renk.
        /// </summary>
        static ArmaVeri AmgArmaVerisi(SaveData sd, Color ana, Color ikinci, string ad)
        {
            var v = new ArmaVeri { simge = -1, desen = 0, ana = ana, ikincil = ikinci, simgeRenk = ikinci, ad = ad };
            if (sd != null && sd.armaVar)   // eski kayıt (armaVar yok): harf, düz, ikincil renk
            {
                var k = ArmaVeri.Kayittan(sd);
                v.simge = k.simge;
                v.desen = k.desen;
                v.sekil = k.sekil;
                v.simgeRenk = k.simgeRenk;
                v.zeminRenk = k.zeminRenk;
                v.desenRenk = k.desenRenk;
            }
            return v;
        }

        /// <summary>
        /// Çanta ve montun gövdesi (bisiklet artık sabit turuncu: katmanlarda yok): son oyunun şirket renkleri (kayıt yoksa varsayılan turuncu / krem); basılı armalarda armanın
        /// simgesi ya da şirket adının ilk harfi (kayıt yoksa "O"), baskı gibi ana renk × armanın ışığı; çantada ve montta
        /// şirketin adı (ikincil renk × kumaşın ışığı); tabelada tam arma ve ad. Değişince boyar / yazar.
        /// </summary>
        void AmgRenkYaz(int sonYuva)
        {
            var sd = sonYuva >= 0 ? slotSaves[sonYuva] : null;
            // kayıt varsa menü son kaydın havasıyla açılır (sonraki çekilişler rastgele; AnaMenuIsik.cs)
            AnaMenuIsik.KayitHavasi(sd != null ? "y" + sonYuva + "|" + sd.savedAt : null, sd != null ? sd.weather : -1);   // dil:yok
            if (amgKatmanEl.Count == 0 && amgArmalar.Count == 0 && amgYazilar.Count == 0 && amgAltYazilar.Count == 0 && amgTabLogo == null) return;
            Color ana = AmgVarsayilanAna, ikinci = AmgVarsayilanIkinci;
            if (sd != null && sd.primary.a > 0.01f) { ana = sd.primary; ikinci = sd.secondary; }
            string ad = sd != null && !string.IsNullOrEmpty(sd.companyName) ? sd.companyName.Trim() : "";
            if (ad.Length == 0) ad = AmgVarsayilanAd;
            ana.a = 1f; ikinci.a = 1f;
            var arma = AmgArmaVerisi(sd, ana, ikinci, ad);
            AmgTabelaAdYaz(ad);
            if (ad != amgYaziAd)
            {
                amgYaziAd = ad;
                KsYaziMetin(amgYazilar, ad);
            }
            if (amgBoyandi && ana == amgSonAna && ikinci == amgSonIkinci && KsArmaAyni(arma, amgSonArma)) return;
            amgBoyandi = true;
            amgSonAna = ana;
            amgSonIkinci = ikinci;
            amgSonArma = arma;
            AmgSirketBoya(amgKatmanEl, amgKatmanRenk, amgArmalar, amgYazilar, amgYer?.tabela, amgTabLogo, amgTabHarfler, ana, ikinci, arma);
            AmgMontYaziBoya(amgYazilar, amgAltYazilar, ana);
            amgKatTonYazildi = false;   // toon: varyant tonu yeni renge yeniden uygulanır (AmgKatmanTonGuncelle)   // montun göğsündeki yazılar beyaz baskı (UiAnaMenuTakvim.cs)
        }

        /// <summary>
        /// AmgRenkYaz'ın boyama adımı (durumsuz; yükleme perdesindeki garaj da kullanır: UiYuklemeGaraj.cs): katmanlar şirket
        /// rengine, basılı armalar, kumaştaki ad ve tabela (logo çerçevesi, arma, harfler) verilen renklere / armaya boyanır.
        /// </summary>
        static void AmgSirketBoya(List<VisualElement> amgKatmanEl, List<int> amgKatmanRenk, List<AmgArmaEl> amgArmalar, List<KsYaziEl> amgYazilar,
                                  AmgTabela T, AmgKutuEl amgTabLogo, List<AmgKutuEl> amgTabHarfler, Color ana, Color ikinci, ArmaVeri arma)
        {
            // katmanlar: tam siyahta bile gölge / parlama biraz seçilsin (kurulum ekranındaki gibi: KsTon)
            for (int i = 0; i < amgKatmanEl.Count; i++)
                amgKatmanEl[i].style.unityBackgroundImageTintColor = KsTon(amgKatmanRenk[i] == 1 ? ikinci : ana);
            // basılı armalardaki simge / harf: baskı gibi ana renk, armanın ışığıyla (ikincil katman da aynı ışıkla boyanır; kurulumdaki gibi)
            var ton = KsTon(ana);
            foreach (var k in amgArmalar)
                UiArma.BoyaSimge(k.simge, arma, new Color(ton.r * k.a.r, ton.g * k.a.g, ton.b * k.a.b, 0.96f));
            // kumaşa basılı ad: ikincil renk, kumaşın ışığıyla (ana katman da aynı ışıkla boyanır)
            KsYaziBoya(amgYazilar, KsTon(ikinci));
            // tabela: kurulumdaki renkler (ad ve logo çerçevesi ikincil; logo tam arma), levhanın ışığıyla
            if (amgTabLogo != null && T != null)
            {
                Color isik = new Color(T.r, T.g, T.b, 1f);
                Color yazi = Color.Lerp(ikinci, Color.black, 0.10f) * isik;
                yazi.a = 0.96f;
                var t = arma;
                t.ana = U.A(Color.Lerp(ana, Color.black, 0.12f) * isik, 1f);
                t.ikincil = U.A(Color.Lerp(ikinci, Color.black, 0.10f) * isik, 1f);
                t.simgeRenk = U.A(Color.Lerp(arma.simgeRenk, Color.black, 0.10f) * isik, 1f);
                // seçilmiş zemin / desen rengi de levhanın ışığıyla (otomatikse ışıklı ana / ikincil renkten gelir)
                if (arma.ZeminSecili) t.zeminRenk = U.A(Color.Lerp(arma.zeminRenk, Color.black, 0.12f) * isik, 1f);
                if (arma.DesenSecili) t.desenRenk = U.A(Color.Lerp(arma.desenRenk, Color.black, 0.10f) * isik, 1f);
                if (amgTabLogo.arma != null) UiArma.Boya(amgTabLogo.arma, t);
                // şekilli armada (kalkan, rozet...) kare çerçeve ve zemini gizlenir: arma levhada kendi konturuyla durur
                bool sekilli = amgTabLogo.arma != null && UiArma.Sekilli(t);
                Color cerceve = sekilli ? Color.clear : yazi;
                amgTabLogo.ic.style.backgroundColor = sekilli ? Color.clear : UiArma.ZeminRengi(t);   // armanın köşesi çerçeveninkinden yuvarlaksa arada armanın zemini görünsün
                amgTabLogo.ic.style.borderLeftColor = cerceve;
                amgTabLogo.ic.style.borderRightColor = cerceve;
                amgTabLogo.ic.style.borderTopColor = cerceve;
                amgTabLogo.ic.style.borderBottomColor = cerceve;
                foreach (var k in amgTabHarfler) k.harf.style.color = yazi;
            }
        }

        /// <summary>Floresan t saniye önce yakıldı: parlaklığı (0–1). Birkaç hızlı çakma, sonra sabit.</summary>
        static float AmgYanma(float t)
        {
            if (t < 0f) return 0f;
            int son = amgYanmaAn.Length - 1;
            if (t >= amgYanmaAn[son])
            {
                float u = Mathf.Clamp01((t - amgYanmaAn[son]) / 0.35f);
                return Mathf.Lerp(0.85f, 1f, u * u * (3f - 2f * u));
            }
            for (int k = son - 1; k >= 0; k--)
                if (t >= amgYanmaAn[k]) return amgYanmaSev[k];
            return 0f;
        }

        /// <summary>Seyrek kırpışma (çarpan; t kırpışmanın başından beri geçen süre): iki kısa sönme, sonra tam.</summary>
        static float AmgDip(float t)
        {
            if (t < 0f || t >= 0.30f) return 1f;
            if (t < 0.05f) return 0.2f;
            if (t < 0.10f) return 1f;
            if (t < 0.14f) return 0.45f;
            if (t < 0.22f) return 1f;
            return 0.75f;
        }

        /// <summary>Floresanın en yüksek parlaklığı (1 = render'daki tam yanık hâl; 0 = sönük yama).</summary>
        const float AmgFlGuc = 0.5f;

        /// <summary>AnaMenuCanlandir'dan (ana menü görünürken): yakınlaşma, floresan, güneşin nefesi, toz.</summary>
        void AmgCanlandir(float t)
        {
            if (amgTuval == null) return;
            float z = 1.006f + 0.026f * (0.5f - 0.5f * Mathf.Cos(t * (2f * Mathf.PI / 60f)));
            if (FircaFiltre.Acik && !FircaFiltre.OturumdaKapali) z = 1f;   // fırça filtresinde yavaş yakınlaşma yok: yeniden örnekleme resmi yumuşatıp titretiyordu
            amgTuval.style.scale = new Scale(new Vector3(z, z, 1f));
            if (amgYaziTuval != null && amgYaziTuval != amgTuval) amgYaziTuval.style.scale = new Scale(new Vector3(z, z, 1f));
            AmgSaatYaz(amgSaat);   // duvar saati: gerçek saat (saniye değişince)
            AmgTakvimGunKontrol(amgTakvim);   // duvar takvimi: gün değiştiyse yeniden çizilir
            AmeCanlandir(ameDurum, Time.unscaledTime);   // LCD yüzdesi, sayaç, tahta başlıkları (dil)

            float simdi = Time.unscaledTime;
            if (simdi >= amgDipSonraki)
            {
                amgDipBas = simdi;
                amgDipSonraki = simdi + 14f + (float)amgRastgele.NextDouble() * 22f;   // 14–36 sn'de bir
            }
            // u230: floresan çok parlak duruyordu: tam yanıkken bile sönük yamayla yarı yarıya karışır (render'a gerek yok)
            // sürekli hafif titreme (vızıltı): parlaklığın %4'ü kadar, düzensiz
            float fl = AmgFlGuc * AmgYanma(simdi - amgYanmaBas) * AmgDip(simdi - amgDipBas) * (1f - 0.04f * Mathf.PerlinNoise(simdi * 11f, 0.5f));
            if (Mathf.Abs(fl - amgFlYazilan) > 0.004f)
            {
                amgFlYazilan = fl;
                if (amgFlYama != null) amgFlYama.style.opacity = 1f - fl;
                if (amgFlParilti != null) amgFlParilti.style.opacity = 0.18f * fl;
            }

            // akşam güneşi: iki yavaş dalganın toplamı (bulut geçiyor gibi); toz da onunla parlar
            float n = 0.5f + 0.5f * (0.6f * Mathf.Sin(t * (2f * Mathf.PI / 23f)) + 0.4f * Mathf.Sin(t * (2f * Mathf.PI / 9.7f) + 1.3f));
            AmgIsikCanlandir(simdi, n);   // dönem / hava: yama, kapı parıltısının rengi ve gücü, yağmur, kar, rüzgâr, pus
            UiToz.Yaz(amgTozKap, amgToz, simdi, amgTozIsik, (0.55f + 0.45f * n) * amgTozGuc * AmgTozKis, 211, -1, -amgTozKayma);   // rüzgârda sola sürüklenir
            AmgFircaCanlandir(simdi);   // u245 deneme: fırça filtresi (açık / kapalı: Kurye Tycoon > Deneme: Fırça efekti)
            AmoCanlandir(simdi);   // tıklanabilir eşyalar (UiAnaMenuEtkilesim.cs)
        }

        /// <summary>AnaMenuKaldir'dan: elemanlar ekranla birlikte gitti.</summary>
        void AmgSifirla()
        {
            amGaraj = false;
            amgFiltreKap = null;
            amgYaziKap = amgYaziTuval = null;
            amgTuval = amgFlYama = amgFlParilti = amgKapiParilti = amgTozKap = null;
            amgKatmanEl.Clear();
            amgKatmanRenk.Clear();
            amgToz.Clear();
            amgArmalar.Clear();
            amgYazilar.Clear();
            amgAltYazilar.Clear();
            amgYaziAd = null;
            amgTabLogo = null;
            amgTabHarfler.Clear();
            amgTabAd = null;
            amgSaat = null;
            amgTakvim = null;
            amgDg = amgDy = 0f;
            amgYer = null;
            amgDoku = null;
            amgBoyandi = false;
            amgTozIsik = null;
            amgIsikKap = amgYagmurKap = amgDisKap = amgTaneKap = amgSis = amgSimsek = amgIsikOn = null;
            amgIcSicak = amgIcKoyu = null;
            amgIsikEl.Clear();
            amgIsikSev.Clear();
            amgIsikGecici.Clear();
            amgYagmurCizgi.Clear();
            amgDamla.Clear();
            amgKarTane.Clear();
            amgSavrulan.Clear();
            amgHavaAnahtar = -1;
            amgSonCanlandir = 0f;
            OrtamSesleri.AnaMenuHava(0f, 0f);
            AmcSifirla();
            AmdSifirla();
            AmeSifirla();
            AmoSifirla();
        }

        // ------------------------------------------------------------------ gün dönemi (gerçek saat) ve hava (rastgele, oyunun hava türleri)
        // AnaMenuIsik.cs dönemi ve havayı verir (internet yok); burada yamalar (garaj_isik_<kod>.png) arasında geçiş ve arayüz
        // efektleri: yağmur çizgileri ve damlalar, kar taneleri, rüzgârda savrulan yaprak / kâğıt, pus, şimşek, içeri savrulanlar.

        VisualElement amgIsikKap, amgYagmurKap, amgDisKap, amgTaneKap, amgSis, amgSimsek;
        /// <summary>
        /// u400 (kullanıcı: "dışarıda yağmur yağdığında içeride de yağıyor"): yağış kapları eskiden kepenk aralığının DİKDÖRTGEN
        /// sınır kutusuna (yerleşim > kapi) kırpılıyordu; aralık resimde eğik bir dörtgen ve kutu raylarla eşiği de kapsıyor
        /// (sağ altta ~30 piksel zemine / paspasa, yanlarda 9–17 piksel raylara taşıyordu). Artık kaplar camın (yerleşim >
        /// ekranlar > "cam": aralığın gerçek dörtgeni) kutusuna oturur ve her tane dörtgenin eğik üst / alt kenarına göre gizlenir.
        /// amgAcX0..Y1: tane ve yağmur kaplarının yeri (0–1 resim); amgAcIcY0 / Y1: dörtgenin İÇİNE sığan dikdörtgen (pus ve
        /// şimşek lekeleri: kenarı yumuşak olduğu için tek tek kırpılamaz); amgAcUst* / Alt*: üst ve alt kenarın kabın sol / sağ
        /// kenarındaki yüksekliği (kabın boyunun oranı). Yerleşimde cam yoksa (eski dosya) eskisi gibi kapi kutusu.
        /// </summary>
        float amgAcX0, amgAcY0, amgAcX1, amgAcY1, amgAcIcY0, amgAcIcY1, amgAcUstSol, amgAcUstSag, amgAcAltSol = 1f, amgAcAltSag = 1f;
        /// <summary>u400: toon akşam / gece iç ışık katmanları (AmgIcIsikKur) ve yumuşatılmış güçleri.</summary>
        VisualElement amgIcSicak, amgIcKoyu;
        /// <summary>23.12: sıcak harita katmanı kapalı (neden: AmgIcIsikKur). Koyu harita (köşeler) açık.</summary>
        static readonly bool AmgIcSicakAcik = false;
        float amgIcSicakSev, amgIcKoyuSev;
        bool amgIcIlk;
        // 23.12 (kullanıcı: "ışık fazla sarı; ilk hâlindeki ışığın rengi gerçeğe daha yakın"): sıcak katman doygun turuncuydu
        // (1, 0,72, 0,40; güç 0,85 / 1) ve havuzları sarıya boyuyordu. Artık az doygun ılık beyaz ve çok düşük güç (AmgIcIsikYaz):
        // havuz yamadaki rengi ve parlaklığıyla kalır; iyileştirmenin özü havuzun DIŞININ kararması (koyu harita).
        static readonly Color AmgIcSicakRenk = new Color(1f, 0.88f, 0.72f), AmgIcKoyuRenk = new Color(0.03f, 0.04f, 0.11f);
        readonly Dictionary<string, VisualElement> amgIsikEl = new Dictionary<string, VisualElement>();
        readonly Dictionary<VisualElement, float> amgIsikSev = new Dictionary<VisualElement, float>();
        readonly List<VisualElement> amgIsikGecici = new List<VisualElement>();
        VisualElement amgIsikOn;           // en üstteki (hedef) yama; null: taban (yalnız iç lambalar)
        /// <summary>Gösterilen (dönem, hava) çifti: değişince AmgIsikGec.</summary>
        int amgHavaAnahtar = -1;
        AnaMenuIsik.Donem amgDonem;
        WeatherKind amgHava;
        AnaMenuIsik.Gorunum amgGorunum;
        float amgIsikKontrol, amgSonCanlandir;
        bool amgIsikIlk;
        Color amgKapiRenk = new Color(1f, 0.69f, 0.38f), amgKapiRenkHedef = new Color(1f, 0.69f, 0.38f), amgSisRenk = Color.white;
        float amgKapiGuc = 1f, amgKapiGucHedef = 1f, amgTozGuc = 1f, amgTozGucHedef = 1f;
        /// <summary>Yumuşatılmış güçler (0–1): yağmur (0,6 yağmur, 1 fırtına), kar, rüzgâr, pus.</summary>
        float amgYagmurSev, amgKarSev, amgRuzgarSev, amgSisSev;
        /// <summary>Rüzgârın biriktirdiği yol (kar tanelerinin ve hüzmedeki tozun yana kayması; zamanla artar).</summary>
        float amgKarKayma, amgTozKayma;
        float amgEgimYazilan = -1f, amgSimsekBas = -10f, amgSimsekSonraki;
        readonly List<VisualElement> amgYagmurCizgi = new List<VisualElement>(), amgDamla = new List<VisualElement>();
        readonly List<VisualElement> amgKarTane = new List<VisualElement>(), amgSavrulan = new List<VisualElement>();
        const int AmgYagmurCizgiAdet = 46, AmgDamlaAdet = 6, AmgKarAdet = 44, AmgSavrulanAdet = 9;
        static readonly string[] amgSavrulanTur = { "yaprak", "kagit", "yaprak2" };   // dil:yok

        /// <summary>Tekrarlanabilir sözde rastgele (0–1): tanelerin dizilişi zamandan bağımsız.</summary>
        static float AmgKarma(int i, float carpan) => Mathf.Repeat(Mathf.Sin(i * carpan) * 43758.5453f, 1f);

        /// <summary>Yamanın (varyantın) kapı parıltısı rengi, gücü ve hüzmedeki tozun gücü (Blender'daki VARYANT ile uyumlu).</summary>
        static void AmgVaryantAyar(string kod, out Color renk, out float guc, out float toz)
        {
            switch (kod)
            {
                case "sabah": renk = new Color(0.78f, 0.86f, 1f); guc = 0.9f; toz = 0.25f; break;
                case "ogle": renk = new Color(1f, 0.97f, 0.9f); guc = 1f; toz = 0.6f; break;
                case "aksam": renk = new Color(0.45f, 0.55f, 1f); guc = 0.55f; toz = 0.1f; break;
                case "gece": renk = new Color(1f, 0.72f, 0.42f); guc = 0.35f; toz = 0.05f; break;
                case "yagmur": renk = new Color(0.78f, 0.82f, 0.88f); guc = 0.6f; toz = 0f; break;
                case "yagmur_gece": renk = new Color(1f, 0.72f, 0.42f); guc = 0.3f; toz = 0f; break;
                case "kar": renk = new Color(0.84f, 0.91f, 1f); guc = 0.9f; toz = 0f; break;
                case "kar_gece": renk = new Color(1f, 0.82f, 0.62f); guc = 0.4f; toz = 0f; break;
                default: renk = new Color(1f, 0.69f, 0.38f); guc = 1f; toz = 1f; break;   // ikindi (eski render da böyle)
            }
        }

        /// <summary>AmgKur'dan: varyant yamalarının kabı (tuvalin ilk çocuğu: katmanların altında).</summary>
        void AmgIsikKur()
        {
            amgIsikEl.Clear();
            amgIsikSev.Clear();
            amgIsikOn = null;
            amgHavaAnahtar = -1;
            amgIsikKontrol = 0f;
            amgIsikIlk = true;
            amgYagmurSev = amgKarSev = amgRuzgarSev = amgSisSev = 0f;
            amgEgimYazilan = -1f;
            amgSimsekBas = -10f;
            amgSimsekSonraki = 0f;
            amgYagmurCizgi.Clear();
            amgDamla.Clear();
            amgKarTane.Clear();
            amgSavrulan.Clear();
            amgIsikKap = U.Gecirgen(amgTuval, "am-garaj-isik");
            var a = amgYer.isik;
            if (a != null && a.Gecerli) AmgYuzde(amgIsikKap, a.x0, a.y0, a.x1, a.y1);
            else U.Goster(amgIsikKap, false);
        }

        /// <summary>u400: kepenk aralığının gerçek dörtgeni (cam) → kapların yeri ve eğik kenarları (alanların açıklaması yukarıda).</summary>
        void AmgAciklikHesapla()
        {
            var k = amgYer.kapi;
            amgAcX0 = k.x0; amgAcY0 = k.y0; amgAcX1 = k.x1; amgAcY1 = k.y1;
            amgAcIcY0 = k.y0; amgAcIcY1 = k.y1;
            amgAcUstSol = amgAcUstSag = 0f;
            amgAcAltSol = amgAcAltSag = 1f;
            var cam = AmdEkranBul(AmdCamKod);   // a sol üst, b sağ üst, c sağ alt, d sol alt
            if (cam == null) return;
            float x0 = Mathf.Max(cam.ax, cam.dx), x1 = Mathf.Min(cam.bx, cam.cx);
            float y0 = Mathf.Min(cam.ay, cam.by), y1 = Mathf.Max(cam.cy, cam.dy);
            float icY0 = Mathf.Max(cam.ay, cam.by), icY1 = Mathf.Min(cam.cy, cam.dy);
            if (x1 - x0 < 0.01f || icY1 - icY0 < 0.01f) return;
            amgAcX0 = x0; amgAcY0 = y0; amgAcX1 = x1; amgAcY1 = y1;
            amgAcIcY0 = icY0; amgAcIcY1 = icY1;
            float h = y1 - y0;
            amgAcUstSol = (cam.ay - y0) / h; amgAcUstSag = (cam.by - y0) / h;
            amgAcAltSol = (cam.dy - y0) / h; amgAcAltSag = (cam.cy - y0) / h;
        }

        /// <summary>u400: aralığın üst (kepengin alt kenarı) ve alt (eşik) kenarı, kabın fx (0–1) yatay yerinde; kabın boyunun oranı.</summary>
        void AmgAcSinir(float fx, out float ust, out float alt)
        {
            fx = Mathf.Clamp01(fx);
            ust = Mathf.Lerp(amgAcUstSol, amgAcUstSag, fx);
            alt = Mathf.Lerp(amgAcAltSol, amgAcAltSag, fx);
        }

        /// <summary>
        /// AmgKur'dan (kapı parıltısının üstünde): kepenk aralığına kırpılan kaplar: dış kap (pus, şimşek; aralığın içine sığan
        /// dikdörtgen), tane kabı (kar taneleri, savrulan yaprak / kâğıt) ve yağmur kabı (çizgiler, kepenkten düşen damlalar).
        /// u400: üçü de aralığın gerçek dörtgenine göre (AmgAciklikHesapla); hiçbiri odanın içine (duvar, ray, zemin) taşmaz.
        /// </summary>
        void AmgHavaKur()
        {
            AmgAciklikHesapla();
            amgDisKap = U.Gecirgen(amgTuval, "am-garaj-dis");
            AmgYuzde(amgDisKap, amgAcX0, amgAcIcY0, amgAcX1, amgAcIcY1);
            amgSis = U.Gecirgen(amgDisKap, "am-garaj-pus");
            amgSis.style.backgroundImage = new StyleBackground(AnaMenuGaraj.Pus);
            amgSimsek = U.Gecirgen(amgDisKap, "am-garaj-pus", "simsek");
            amgSimsek.style.backgroundImage = new StyleBackground(AnaMenuGaraj.Pus);
            amgTaneKap = U.Gecirgen(amgTuval, "am-garaj-dis");
            AmgYuzde(amgTaneKap, amgAcX0, amgAcY0, amgAcX1, amgAcY1);
            for (int i = 0; i < AmgKarAdet; i++)
            {
                var t = U.Gecirgen(amgTaneKap, "am-garaj-kar-tane");
                float boy = 2f + 2.6f * AmgKarma(i + 1, 3.17f);   // uzaktakiler küçük
                t.style.width = boy;
                t.style.height = boy;
                amgKarTane.Add(t);
            }
            for (int i = 0; i < AmgSavrulanAdet; i++)
                amgSavrulan.Add(U.Gecirgen(amgTaneKap, "am-garaj-savrulan", amgSavrulanTur[i % amgSavrulanTur.Length]));

            amgYagmurKap = U.Gecirgen(amgTuval, "am-garaj-yagmur");
            AmgYuzde(amgYagmurKap, amgAcX0, amgAcY0, amgAcX1, amgAcY1);
            amgYagmurKap.style.opacity = 0f;
            for (int i = 0; i < AmgYagmurCizgiAdet; i++) amgYagmurCizgi.Add(U.Gecirgen(amgYagmurKap, "am-garaj-yagmur-cizgi"));
            for (int i = 0; i < AmgDamlaAdet; i++) amgDamla.Add(U.Gecirgen(amgYagmurKap, "am-garaj-yagmur-damla"));
        }

        /// <summary>
        /// u400 (kullanıcı: "akşam olunca ortam ışıkları tam gerçekçi olmuyor"): toon akşam / gece yamaları bütün odayı tek bir
        /// mor-mavi paletle çiziyor; lambaların aydınlattığı yerler de serin (gecede mavi-beyaz) kalıyor, lambadan uzaklaştıkça
        /// kararma yok. UI Toolkit'te çarpım / ekleme karışımı yok (yalnız alfa), bu yüzden önceden üretilmiş iki harita
        /// (AnaMenuGaraj.IcHarita; Tools/ana_menu_garaj_isik_haritalari.py) düz renkle alfa karışımı olarak üste konur:
        ///  • "koyu": lambalardan UZAK yerler koyu maviye çekilir (alfa karışımında koyu renk = karartma): köşeler koyulaşır.
        ///  • "sicak": lamba havuzları ve çevrelerindeki yumuşak hale sıcak (tungsten) renge çekilir.
        /// İkisi de kepenk aralığına (dışarısı: mavi saat / sokak lambası) dokunmaz. Güçleri döneme göre (AmgIcIsikYaz).
        /// Haritalar yoksa (orijinal render) hiçbir şey kurulmaz. Yazılar (tabela, takvim...) filtresiz tuvalde, bunların üstünde.
        /// AmgKur'un sonunda (AmoKur'dan sonra) çağrılır: eşya katmanları araya girmesin.
        /// </summary>
        void AmgIcIsikKur()
        {
            amgIcSicak = amgIcKoyu = null;
            amgIcSicakSev = amgIcKoyuSev = 0f;
            amgIcIlk = true;
            var koyu = AnaMenuGaraj.IcHarita("koyu");     // dil:yok
            // 23.12 (kullanıcı: "laptopu kapatmama rağmen ışığı duruyor; mont oldukça garip duruyor"): sıcak katman KAPALI.
            // Harita gece yamasının aydınlık piksellerinden çıkıyor: yamadaki AÇIK dizüstünün ekranını, BEYAZ montun ışıklı
            // kabartmalarını ve çantanın tepesini de içeriyor. Katman her şeyin üstünde olduğu için dizüstü kapatılınca ekranın
            // biçimi yerinde hafif aydınlık kalıyor, şirket rengine boyanmış (koyu) montun üstünde de düşük çözünürlüklü, bloklu
            // açık lekeler oluşuyordu. Havuz zaten renklendirilmiyor (güç 0,10 / 0,16 idi): katmanın görünür tek etkisi bu izlerdi.
            var sicak = AmgIcSicakAcik ? AnaMenuGaraj.IcHarita("sicak") : null;   // dil:yok
            // Sıra: şirket katmanlarının, basılı armaların ve tıklanabilir eşya katmanlarının (mont, çanta, tabela: hepsi kapı
            // parıltısından önce eklenir) ÜSTÜNE, kapı parıltısının / hava efektlerinin / lamba parıltılarının ALTINA.
            int yer = amgKapiParilti != null ? amgTuval.IndexOf(amgKapiParilti) : -1;
            if (yer < 0) yer = amgTuval.childCount;
            if (koyu != null)
            {
                amgIcKoyu = U.Gecirgen(null, "am-garaj-ic-isik");
                amgIcKoyu.style.backgroundImage = new StyleBackground(koyu);
                amgIcKoyu.style.unityBackgroundImageTintColor = AmgIcKoyuRenk;
                amgTuval.Insert(yer++, amgIcKoyu);
            }
            if (sicak != null)
            {
                amgIcSicak = U.Gecirgen(null, "am-garaj-ic-isik");
                amgIcSicak.style.backgroundImage = new StyleBackground(sicak);
                amgIcSicak.style.unityBackgroundImageTintColor = AmgIcSicakRenk;
                amgTuval.Insert(yer, amgIcSicak);
            }
        }

        /// <summary>
        /// u400: iç ışık katmanlarının gücü. Gece: koyu az (gece yaması zaten çok karanlık); akşam: koyu tam. Sıcak katman
        /// 23.12'den beri çok hafif (0,10 / 0,16; eskiden 0,85 / 1: havuzları sarıya boyuyordu; AmgIcSicakRenk'in notu); şirket
        /// tabelası sıcak haritanın dışında (betik düşer). Gündüz ve yamasız (taban) görünümde ikisi de kapalı.
        /// Dönem değişince yamalarla aynı sürede (1,6 sn) geçer.
        /// </summary>
        void AmgIcIsikYaz(float dt)
        {
            if (amgIcSicak == null && amgIcKoyu == null) return;
            float hs = 0f, hk = 0f;
            if (amgIsikOn != null)
            {
                if (amgDonem == AnaMenuIsik.Donem.Gece) { hs = 0.16f; hk = 0.35f; }
                else if (amgDonem == AnaMenuIsik.Donem.Aksam) { hs = 0.10f; hk = 1f; }
            }
            float s = amgIcIlk ? hs : Mathf.MoveTowards(amgIcSicakSev, hs, dt / 1.6f);
            float k = amgIcIlk ? hk : Mathf.MoveTowards(amgIcKoyuSev, hk, dt / 1.6f);
            if (amgIcSicak != null && (amgIcIlk || Mathf.Abs(s - amgIcSicakSev) > 1e-4f)) amgIcSicak.style.opacity = s;
            if (amgIcKoyu != null && (amgIcIlk || Mathf.Abs(k - amgIcKoyuSev) > 1e-4f)) amgIcKoyu.style.opacity = k;
            amgIcSicakSev = s;
            amgIcKoyuSev = k;
            amgIcIlk = false;
        }

        /// <summary>Varyantın yaması (yoksa null). Öğe ilk istendiğinde kurulur (doku yalnız gerekince yüklenir).</summary>
        Vector4 amgKatTon = Vector4.one;   // x, y, z: renk oranı; w: doygunluk
        bool amgKatTonYazildi;

        /// <summary>
        /// Toon: yerleşimdeki isikTon kaydının (oran, doygunluk) değeri. 15.12 öncesi render'da (doy yok) oran yalnız çanta / mont
        /// maskesinin altından alınmıştı: orası masa lambasına yakın, gece ortam ~%42'ye inerken katmanlar ~%73'te kalıyor ve şirket
        /// rengi tam doygun (sarı) parlıyordu. O dosyalar için yedek: ortama yaklaştıran çarpan ve doygunluk (gece paletinin
        /// griye çekmesine denk). Yeni render bu ikisini kendisi yazar (ana_menu_garaj.py > toon_yerlesim_ek); orada dokunulmaz.
        /// </summary>
        static Vector4 AmgIsikTonDeger(AmgIsikTon it)
        {
            if (it.doy >= 0f) return new Vector4(it.r, it.g, it.b, Mathf.Clamp01(it.doy));
            float k = 1f, d = 1f;
            switch (it.kod)
            {
                case "aksam": k = 0.83f; d = 0.72f; break;         // dil:yok
                case "gece": k = 0.70f; d = 0.50f; break;          // dil:yok
                case "yagmur_gece": k = 0.70f; d = 0.45f; break;   // dil:yok
                case "kar_gece": k = 0.715f; d = 0.50f; break;     // dil:yok
                case "yagmur": k = 0.94f; d = 0.70f; break;        // dil:yok
                case "kar": k = 0.95f; d = 0.82f; break;           // dil:yok
            }
            return new Vector4(it.r * k, it.g * k, it.b * k, d);
        }

        /// <summary>Toon: rengi varyantın tonuna indirir: önce doygunluk (t.w; parlaklığı koruyarak griye), sonra oranla çarpım.</summary>
        static Color AmgTonla(Color c, Vector4 t)
        {
            float l = 0.2126f * c.r + 0.7152f * c.g + 0.0722f * c.b;
            float w = Mathf.Clamp01(t.w);
            return new Color((l + (c.r - l) * w) * t.x, (l + (c.g - l) * w) * t.y, (l + (c.b - l) * w) * t.z, c.a);
        }

        /// <summary>
        /// Toon garaj: şirket rengine boyanan katmanlar tabandan kesildiği için ışık yamalarının üstünde çizilir; gece yamasının
        /// üstünde gündüz parlaklığında kalmasınlar diye boyama rengi, görünen yamaların (yerleşimdeki isikTon) oranıyla çarpılır.
        /// Yamalar alttan üste, saydamlıklarına göre karışır. Orijinal render'da isikTon yok: hiçbir şey yapmaz.
        /// </summary>
        void AmgKatmanTonGuncelle()
        {
            var tonlar = amgYer?.isikTon;
            if (tonlar == null || tonlar.Length == 0 || amgIsikKap == null || !amgBoyandi) return;
            Vector4 t = Vector4.one;
            for (int i = 0; i < amgIsikKap.childCount; i++)
            {
                var el = amgIsikKap[i];
                if (!amgIsikSev.TryGetValue(el, out var op) || op <= 0f) continue;
                string kod = null;
                foreach (var kv in amgIsikEl) if (kv.Value == el) { kod = kv.Key; break; }
                if (kod == null) continue;
                foreach (var it in tonlar)
                    if (it != null && it.kod == kod) { t = Vector4.Lerp(t, AmgIsikTonDeger(it), Mathf.Clamp01(op)); break; }
            }
            if (amgKatTonYazildi && (t - amgKatTon).sqrMagnitude < 1e-6f) return;
            amgKatTon = t;
            amgKatTonYazildi = true;
            // 15.12: çanta ve mont gece / akşamda sahnenin ışığıyla kararır ve solar (yalnız çarpım değil, doygunluk da: gece
            // paleti sahnedeki renkleri griye çeker, şirket rengi tam doygun kalınca "parlıyordu")
            Color anaT = AmgTonla(KsTon(amgSonAna), t), ikinciT = AmgTonla(KsTon(amgSonIkinci), t);
            for (int i = 0; i < amgKatmanEl.Count; i++)
                amgKatmanEl[i].style.unityBackgroundImageTintColor = amgKatmanRenk[i] == 1 ? ikinciT : anaT;
            // çanta / mont üstündeki basılı armalar ve kumaştaki ad da aynı tonla (tabela duvarda: kendi ışığıyla kalır)
            foreach (var k in amgArmalar)
                UiArma.BoyaSimge(k.simge, amgSonArma, new Color(anaT.r * k.a.r, anaT.g * k.a.g, anaT.b * k.a.b, 0.96f));
            KsYaziBoya(amgYazilar, ikinciT);
            AmgMontYaziBoya(amgYazilar, amgAltYazilar, amgSonAna, new Color(t.x, t.y, t.z, 1f));
            // u314: duvardaki takvim ve beyaz tahtanın başlıkları da (filtresiz yazı tuvalinde, sahnenin ışık yamasının üstünde):
            // akşam / gece kırmızıları gündüz parlaklığında kalıp "parlıyordu"
            if (amgTakvim != null && (amgTakvim.ton - t).sqrMagnitude > 1e-4f)   // geçişte her kare değil, belirgin değişince
            {
                amgTakvim.ton = t;
                amgTakvim.cizilenCizgi = -1f;   // yeniden çizilsin
                AmgTakvimGunKontrol(amgTakvim);
            }
            if (ameDurum != null)
                foreach (var e in ameDurum.ekranlar)
                    if (e != ameDurum.lcd && e != ameDurum.sayac) { e.ton = t; AmeBaslikYaz(e); }
        }

        VisualElement AmgIsikEl(string kod)
        {
            if (string.IsNullOrEmpty(kod) || amgIsikKap == null || amgYer == null || amgYer.isik == null || !amgYer.isik.Gecerli) return null;
            if (amgIsikEl.TryGetValue(kod, out var el)) return el;
            var doku = AnaMenuGaraj.IsikYamasi(kod);
            if (doku == null) { amgIsikEl[kod] = null; return null; }
            el = U.Gecirgen(amgIsikKap, "am-garaj-isik-yama");
            el.style.backgroundImage = new StyleBackground(doku);
            el.style.opacity = 0f;
            amgIsikSev[el] = 0f;
            amgIsikEl[kod] = el;
            return el;
        }

        /// <summary>
        /// Dönem ya da hava değişti: yeni yama en üste çıkar ve belirir (ilk açılışta hemen), alttakiler sonra söner. Yamanın
        /// dosyası yoksa (ör. kar henüz render edilmedi) görünümün yedek yaması; efektlerin hedefleri AmgIsikCanlandir'da izlenir.
        /// </summary>
        void AmgIsikGec(AnaMenuIsik.Gorunum g)
        {
            amgGorunum = g;
            // toon: bulutlu gündüzün kendi yaması var (toon'da sabah yamasının alçak altın güneşi var); yoksa (orijinal render) eskisi gibi
            bool karanlik = amgDonem == AnaMenuIsik.Donem.Aksam || amgDonem == AnaMenuIsik.Donem.Gece;
            var el = amgHava == WeatherKind.Bulutlu && !karanlik ? AmgIsikEl("bulutlu") : null;   // dil:yok
            if (el == null) el = AmgIsikEl(g.yama);
            if (el == null) el = AmgIsikEl(g.yedek);
            bool yamaVar = amgYer.isikVaryantlar != null && amgYer.isikVaryantlar.Length > 0;
            bool yagis = g.yagmur > 0f || g.kar > 0f;
            // hiç yama yokken (eski render: taban ikindi güneşli) parıltı da ikindi gibi; yağışta yine o havanın tonu
            AmgVaryantAyar(yamaVar || yagis ? g.yama : "ikindi", out var renk, out float guc, out float toz);   // dil:yok
            amgKapiRenkHedef = Color.Lerp(renk, g.ton, Mathf.Clamp01(g.tonOran));
            amgKapiGucHedef = guc * g.kapiCarpan;
            amgTozGucHedef = Mathf.Min(1.3f, toz * g.tozCarpan);
            amgIsikOn = el;
            if (el != null)
            {
                el.BringToFront();
                if (amgIsikIlk) { amgIsikSev[el] = 1f; el.style.opacity = 1f; }
            }
            if (amgIsikIlk)
            {
                amgKapiRenk = amgKapiRenkHedef; amgKapiGuc = amgKapiGucHedef; amgTozGuc = amgTozGucHedef;
                amgYagmurSev = g.yagmur; amgKarSev = g.kar; amgRuzgarSev = g.ruzgar; amgSisSev = g.sis;
                amgSisRenk = g.sisRenk;
            }
            amgIsikIlk = false;
        }

        /// <summary>
        /// Dışarıdan gelen ışığın o anki oranı (0,55–1; yamanın saydamlık çarpanı). Gündüz açık havada arada bulut geçer (yavaş,
        /// derin kısılma), bulutluda sürekli dalgalanır, yağmurda ve karda hafifçe oynar, fırtınada daha çok; karanlıkta sokak
        /// lambası ve neon hafifçe titrer, arada kısa cızırtıyla kırpışır.
        /// </summary>
        float AmgIsikNefes(float simdi)
        {
            var g = amgGorunum;
            float yavas = Mathf.PerlinNoise(simdi * 0.06f, 7.1f), orta = Mathf.PerlinNoise(simdi * 0.31f, 2.3f);
            float k;
            if (amgDonem == AnaMenuIsik.Donem.Aksam || amgDonem == AnaMenuIsik.Donem.Gece)
            {
                // u400 (kullanıcı: akşam ortam ışığı gerçekçi değil): toon'da üstteki yamanın ALTINDAKİ taban gündüz paletiyle
                // çizilmiş bütün oda; yama saydamlaştıkça (%7 titreme + %13 "neon cızırtısı") odanın tamamı bir an gündüz
                // rengine doğru düz bir perdeyle açılıyordu (lambalar değil, her yer). Toon'da yalnız çok hafif titreme.
                if (AnaMenuGaraj.ToonEtkin) return 1f - 0.02f * orta;
                k = 1f - 0.07f * orta;
                if (Mathf.PerlinNoise(simdi * 0.9f, 11.7f) > 0.74f) k -= Mathf.Repeat(simdi * 17f, 1f) < 0.5f ? 0.13f : 0.03f;   // neon cızırtısı
            }
            else if (g.yagmur > 0f) k = 1f - (0.12f + 0.16f * g.yagmur) * orta;
            else if (g.kar > 0f) k = 1f - 0.14f * orta;
            else if (amgHava == WeatherKind.Bulutlu) k = 1f - 0.24f * Mathf.Lerp(yavas, orta, 0.4f);
            else k = 1f - 0.34f * Mathf.SmoothStep(0.5f, 0.72f, yavas) - 0.04f * orta;   // geçen bulut
            return Mathf.Clamp(k, 0.55f, 1f);
        }

        /// <summary>Şimşeğin parlaklığı (t: çakmanın başından beri geçen süre): iki çakma, sonra sönüm.</summary>
        static float AmgSimsekSev(float t)
        {
            if (t < 0f || t > 0.7f) return 0f;
            if (t < 0.07f) return 1f;
            if (t < 0.15f) return 0.15f;
            if (t < 0.24f) return 0.8f;
            return 0.8f * Mathf.Clamp01(1f - (t - 0.24f) / 0.46f);
        }

        /// <summary>AmgCanlandir'dan: saniyede bir dönemi / havayı denetler; yama geçişi, kapı parıltısı, hava efektleri ve sesi.</summary>
        void AmgIsikCanlandir(float simdi, float n)
        {
            float dt = amgSonCanlandir > 0f ? Mathf.Clamp(simdi - amgSonCanlandir, 0f, 0.2f) : 0f;
            amgSonCanlandir = simdi;
            if (simdi >= amgIsikKontrol)
            {
                amgIsikKontrol = simdi + 1f;
                var donem = AnaMenuIsik.SimdikiDonem();
                var hava = AnaMenuIsik.SimdikiHava();
                int anahtar = (int)donem * 100 + (int)hava;
                if (anahtar != amgHavaAnahtar)
                {
                    amgHavaAnahtar = anahtar;
                    amgDonem = donem;
                    amgHava = hava;
                    AmgIsikGec(AnaMenuIsik.Coz(donem, hava));
                }
            }
            // yamalar: üstteki belirir (1,6 sn); tamamen görününce alttakiler söner. Üstte yama yoksa hepsi söner (taban).
            bool ustTam = amgIsikOn == null || amgIsikSev.TryGetValue(amgIsikOn, out var us) && us >= 1f;
            amgIsikGecici.Clear();
            amgIsikGecici.AddRange(amgIsikSev.Keys);
            foreach (var el in amgIsikGecici)
            {
                float s = amgIsikSev[el];
                float h = el == amgIsikOn ? 1f : (amgIsikOn == null ? 0f : (ustTam ? 0f : s));
                float y = el == amgIsikOn || amgIsikOn == null ? Mathf.MoveTowards(s, h, dt / 1.6f) : h;
                if (Mathf.Abs(y - s) > 1e-4f) { amgIsikSev[el] = y; el.style.opacity = y; }
            }
            // dışarıdan gelen ışık sabit durmaz: üstteki yamanın saydamlığı oynar (altında yalnız iç lambalı taban var), böylece
            // zemindeki ışık izi, kapı çevresi ve duvarlara vuran ışık birlikte kısılıp açılır (geçen bulut, neon, fırtına)
            if (amgIsikOn != null && amgIsikSev.TryGetValue(amgIsikOn, out var ons)) amgIsikOn.style.opacity = ons * AmgIsikNefes(simdi);
            AmgKatmanTonGuncelle();   // toon: şirket katmanları da gece / akşam tonuna iner
            AmgIcIsikYaz(dt);         // u400: toon akşam / gece: sıcak lamba havuzları, koyu köşeler
            AgNotTonGuncelle();       // sol alttaki ipucu notu da (UiAnaMenuIpucuNot.cs; klasikte de)
            // kapı parıltısı ve toz varyanta ve havaya göre (yumuşak geçiş)
            var g = amgGorunum;
            amgKapiRenk = Color.Lerp(amgKapiRenk, amgKapiRenkHedef, Mathf.Clamp01(dt * 1.2f));
            amgKapiGuc = Mathf.MoveTowards(amgKapiGuc, amgKapiGucHedef, dt * 0.7f);
            amgTozGuc = Mathf.MoveTowards(amgTozGuc, amgTozGucHedef, dt * 0.7f);
            amgYagmurSev = Mathf.MoveTowards(amgYagmurSev, g.yagmur, dt * 0.5f);
            amgKarSev = Mathf.MoveTowards(amgKarSev, g.kar, dt * 0.5f);
            amgRuzgarSev = Mathf.MoveTowards(amgRuzgarSev, g.ruzgar, dt * 0.5f);
            amgSisSev = Mathf.MoveTowards(amgSisSev, g.sis, dt * 0.25f);
            if (g.sis > 0f) amgSisRenk = Color.Lerp(amgSisRenk, g.sisRenk, Mathf.Clamp01(dt * 1.2f));
            // rüzgâr esintilerle dalgalanır (fırtınada kesintisiz); guclu: 0 (hafif) – 1 (fırtına)
            float guclu = Mathf.InverseLerp(0.3f, 1f, amgRuzgarSev);
            float esinti = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.35f, 0.6f, Mathf.PerlinNoise(simdi * 0.13f, 3.7f)));
            esinti = Mathf.Lerp(esinti, 1f, guclu);
            amgKarKayma += dt * amgRuzgarSev * (0.5f + 0.5f * esinti) * 0.22f;
            amgTozKayma += dt * Mathf.Max(0f, amgRuzgarSev - 0.2f) * esinti * 0.08f;
            // şimşek (fırtına): 6–16 sn'de bir
            float simsek = 0f;
            if (g.simsek && amgYagmurSev > 0.8f)
            {
                if (amgSimsekSonraki <= 0f) amgSimsekSonraki = simdi + 3f + (float)amgRastgele.NextDouble() * 5f;
                else if (simdi >= amgSimsekSonraki)
                {
                    amgSimsekBas = simdi;
                    amgSimsekSonraki = simdi + 6f + (float)amgRastgele.NextDouble() * 10f;
                }
            }
            else amgSimsekSonraki = 0f;
            simsek = AmgSimsekSev(simdi - amgSimsekBas);
            if (amgKapiParilti != null)
            {
                amgKapiParilti.style.unityBackgroundImageTintColor = Color.Lerp(amgKapiRenk, new Color(0.85f, 0.9f, 1f), simsek);
                amgKapiParilti.style.opacity = Mathf.Clamp01(amgKapiGuc * (AmgKapiPariltiTaban + AmgKapiPariltiNefes * n) + AmgKapiPariltiSimsek * simsek);
            }
            // ses: yağmur, rüzgâr (kar da hafif rüzgârla); OrtamSesleri kısar / açar
            OrtamSesleri.AnaMenuHava(amgYagmurSev, Mathf.Max(Mathf.Clamp01((amgRuzgarSev - 0.25f) / 0.75f), 0.45f * amgKarSev));

            AmgDisYaz(simdi, n, esinti, simsek);
            AmgYagmurYaz(simdi, guclu);
            AmcCanlandir(simdi, dt, esinti, simsek);   // odanın tamamı: pus, içeri savrulanlar, damlalar, şimşek, iç hayat (UiAnaMenuCanli.cs)
            AmdCanlandir(simdi, dt);   // cam, telefon, farlar (UiAnaMenuDetay.cs)
        }

        /// <summary>Kepenk aralığının içi: pus, şimşek, kar taneleri, rüzgârda savrulan yaprak ve kâğıtlar.</summary>
        void AmgDisYaz(float simdi, float n, float esinti, float simsek)
        {
            if (amgDisKap == null) return;
            if (amgSis != null)
            {
                amgSis.style.unityBackgroundImageTintColor = amgSisRenk;
                amgSis.style.opacity = amgSisSev * (0.85f + 0.15f * n);
            }
            if (amgSimsek != null) amgSimsek.style.opacity = 0.6f * simsek;
            if (amgTaneKap == null) return;
            float w = amgTaneKap.resolvedStyle.width, h0 = amgTaneKap.resolvedStyle.height;
            if (float.IsNaN(w) || float.IsNaN(h0) || w < 2f || h0 < 2f) return;
            // kar: yavaş düşer, salınır, rüzgârla sola kayar; kenardan çıkan öbür kenardan girer
            bool kar = amgKarSev > 0.001f;
            for (int i = 0; i < amgKarTane.Count; i++)
            {
                var t = amgKarTane[i];
                if (!kar) { if (t.style.opacity.value != 0f) t.style.opacity = 0f; continue; }
                float fx = AmgKarma(i + 1, 12.9898f), fy = AmgKarma(i + 1, 78.233f);
                float hiz = 0.10f + 0.12f * fy;
                float y = Mathf.Repeat(fy + simdi * hiz, 1f) * (h0 + 12f) - 6f;
                float x = Mathf.Repeat(fx + 0.025f * Mathf.Sin(simdi * (0.7f + fx) + i) - amgKarKayma * (0.6f + 0.8f * fy), 1f) * (w + 12f) - 6f;
                // u400: aralığın eğik üst / alt kenarının dışında (kepengin ya da eşiğin üstünde) tane görünmez
                AmgAcSinir(x / w, out float kUst, out float kAlt);
                if (y < kUst * h0 || y > kAlt * h0 - 4f) { if (t.style.opacity.value != 0f) t.style.opacity = 0f; continue; }
                t.style.translate = new Translate(x, y);
                t.style.opacity = amgKarSev * (0.45f + 0.5f * fx);
            }
            // savrulanlar: sağdan sola uçar, hafifçe yükselip alçalır, takla atar; rüzgâr arttıkça sayıları artar
            int gorunen = amgRuzgarSev < 0.25f ? 0 : Mathf.CeilToInt(amgSavrulan.Count * Mathf.InverseLerp(0.2f, 0.8f, amgRuzgarSev));
            for (int i = 0; i < amgSavrulan.Count; i++)
            {
                var s = amgSavrulan[i];
                if (i >= gorunen) { if (s.style.opacity.value != 0f) s.style.opacity = 0f; continue; }
                float fx = AmgKarma(i + 3, 12.9898f), fy = AmgKarma(i + 3, 78.233f);
                float per = 3.2f + 4.5f * fx;
                float u = Mathf.Repeat(simdi / per + fy, 1f) / 0.42f;   // dönemin %42'sinde uçar, kalanında görünmez
                if (u >= 1f) { if (s.style.opacity.value != 0f) s.style.opacity = 0f; continue; }
                float x = (1.08f - 1.16f * u) * w;
                float y = h0 * (0.40f + 0.50f * fy) + Mathf.Sin(u * 7f + i) * h0 * 0.07f - u * (1f - u) * h0 * 0.25f;
                AmgAcSinir(x / w, out float sUst, out float sAlt);   // u400: aralığın dışına taşmasın
                if (y < sUst * h0 || y > sAlt * h0 - 8f) { if (s.style.opacity.value != 0f) s.style.opacity = 0f; continue; }
                s.style.translate = new Translate(x, y);
                s.style.rotate = new Rotate(new Angle(simdi * (220f + 260f * fx) + i * 40f, AngleUnit.Degree));
                s.style.opacity = Mathf.Sin(Mathf.PI * u) * esinti * 0.9f;
            }
        }

        /// <summary>Yağmur: kepenk aralığında çizgiler (rüzgârla eğilir, fırtınada sıklaşır) ve kepengin alt kenarından düşen damlalar.</summary>
        void AmgYagmurYaz(float simdi, float guclu)
        {
            if (amgYagmurKap == null) return;
            float gorunur = Mathf.Clamp01(amgYagmurSev / 0.5f);
            amgYagmurKap.style.opacity = gorunur;
            if (gorunur <= 0.001f) return;
            float w = amgYagmurKap.resolvedStyle.width, h0 = amgYagmurKap.resolvedStyle.height;
            if (float.IsNaN(w) || float.IsNaN(h0) || w < 2f || h0 < 2f) return;
            float egim = Mathf.Lerp(0.12f, 0.42f, guclu);
            if (Mathf.Abs(egim - amgEgimYazilan) > 0.004f)
            {
                amgEgimYazilan = egim;
                var don = new Rotate(new Angle(Mathf.Atan(egim) * Mathf.Rad2Deg, AngleUnit.Degree));
                foreach (var c in amgYagmurCizgi) c.style.rotate = don;
            }
            // yağmurda çizgilerin yarısı, fırtınada hepsi
            int cizgi = Mathf.RoundToInt(amgYagmurCizgi.Count * Mathf.Lerp(0.5f, 1f, Mathf.InverseLerp(0.6f, 1f, amgYagmurSev)));
            for (int i = 0; i < amgYagmurCizgi.Count; i++)
            {
                var c = amgYagmurCizgi[i];
                if (i >= cizgi) { if (c.style.opacity.value != 0f) c.style.opacity = 0f; continue; }
                float a = i * 12.9898f, b = i * 78.233f;
                float fx = Mathf.Repeat(Mathf.Sin(a) * 43758.5453f, 1f), fy = Mathf.Repeat(Mathf.Sin(b) * 24634.6345f, 1f);
                float hiz = 1.3f + 0.7f * fy;
                float y = Mathf.Repeat(fy + simdi * hiz, 1f) * (h0 + 40f) - 40f;
                float x = fx * (w * (1f + egim) + 20f) - 10f - (y + 40f) * egim;
                // u400: çizgi (30 piksel) aralığın eğik kenarlarını aşınca gizlenir: kepengin önünde ya da eşikte / zeminde yağmur yok
                AmgAcSinir(x / w, out float cUst, out float cAlt);
                if (y < cUst * h0 - 6f || y + 30f > cAlt * h0 + 6f) { if (c.style.opacity.value != 0f) c.style.opacity = 0f; continue; }
                c.style.translate = new Translate(x, y);
                c.style.opacity = 0.25f + 0.35f * Mathf.Repeat(fx * 7.3f, 1f);
            }
            // kepengin alt kenarından düşen damlalar: kenarda biraz durur, sonra ivmeyle düşer
            for (int i = 0; i < amgDamla.Count; i++)
            {
                float per = 1.6f + 0.9f * Mathf.Repeat(i * 0.618f, 1f);
                float faz = Mathf.Repeat(simdi / per + i * 0.37f, 1f);
                float tau = Mathf.Max(0f, faz - 0.45f) * per;
                float y = 0.5f * 900f * tau * tau;
                var d = amgDamla[i];
                // u400: damla kepengin o noktadaki alt kenarından (eğik) başlar, eşikte biter (zemine inmez)
                float dfx = 0.08f + 0.84f * Mathf.Repeat(i * 0.381f, 1f);
                AmgAcSinir(dfx, out float dUst, out float dAlt);
                float dBoy = (dAlt - dUst) * h0 - 4f;
                d.style.translate = new Translate(w * dfx, dUst * h0 + Mathf.Min(y, dBoy));
                d.style.opacity = faz < 0.45f ? 0.35f + 0.6f * (faz / 0.45f) : (y < dBoy ? 0.9f : 0f);
            }
        }
    }
}
